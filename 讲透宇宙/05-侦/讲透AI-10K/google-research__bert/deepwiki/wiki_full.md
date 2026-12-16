# Page: BERT Overview

# BERT Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of BERT (Bidirectional Encoder Representations from Transformers), a pre-trained language representation model implemented in this repository. It covers the high-level architecture, key components, workflows, and general usage patterns. This page serves as a foundation for understanding the BERT codebase structure and functionality.

For specific details about the model architecture, see [Core Model Architecture](#2). For information about text processing, see [Text Processing and Tokenization](#3). For fine-tuning BERT for specific tasks, see [Fine-tuning BERT](#4).

Sources: [README.md:181-307]()

## What is BERT?

BERT is a method for pre-training language representations that provides state-of-the-art results across a wide array of Natural Language Processing (NLP) tasks. Key characteristics include:

- **Bidirectional**: Unlike previous models that looked at text sequences either left-to-right or right-to-left, BERT considers the entire context in both directions simultaneously.
- **Unsupervised**: Pre-trained using only plain text without labels (Wikipedia + BookCorpus).
- **Transformer-based**: Built on the Transformer architecture, specifically the encoder portion.
- **Contextual**: Generates representations that capture the meaning of words based on their context.

BERT introduces two pre-training tasks:
1. **Masked Language Modeling (MLM)**: Randomly masks 15% of the tokens in each sequence and trains the model to predict these masked tokens.
2. **Next Sentence Prediction (NSP)**: Trains the model to predict whether two segments follow each other in the original text.

```mermaid
flowchart TD
    A["Input Text"] --> B["Tokenization"]
    B --> C["Create Input Features\n(token_ids, segment_ids, mask)"]
    C --> D["BERT Transformer Encoder"]
    D --> E["Pre-training Tasks"]
    D --> F["Fine-tuning Tasks"]
    
    E --> E1["Masked Language Modeling"]
    E --> E2["Next Sentence Prediction"]
    
    F --> F1["Classification\n(run_classifier.py)"]
    F --> F2["Question Answering\n(run_squad.py)"]
    F --> F3["Feature Extraction\n(extract_features.py)"]
```

*Diagram: BERT Basic Workflow*

Sources: [README.md:181-307]()

## BERT Architecture and Components

BERT consists of several interconnected components that work together to process text and generate contextual representations.

```mermaid
graph TD
    A["BERT System"] --> B["Core Components"]
    A --> C["Usage Workflows"]
    A --> D["Data Processing"]
    
    B --> B1["BertModel\n(modeling.py)"]
    B --> B2["Tokenizers\n(tokenization.py)"]
    B --> B3["Optimizers\n(optimization.py)"]

    C --> C1["Fine-tuning\n(run_classifier.py, run_squad.py)"]
    C --> C2["Pre-training\n(run_pretraining.py)"]
    C --> C3["Feature Extraction\n(extract_features.py)"]
    
    D --> D1["Text Preprocessing"]
    D --> D2["Training Data Generation\n(create_pretraining_data.py)"]
```

*Diagram: BERT System Architecture Components*

The BERT model is available in different sizes:

| Model | Layers | Hidden Size | Attention Heads | Parameters |
|-------|--------|-------------|-----------------|------------|
| BERT-Base | 12 | 768 | 12 | 110M |
| BERT-Large | 24 | 1024 | 16 | 340M |
| BERT-Small | 4 | 512 | 8 | - |
| BERT-Medium | 8 | 512 | 8 | - |
| BERT-Mini | 4 | 256 | 4 | - |
| BERT-Tiny | 2 | 128 | 2 | - |

Sources: [README.md:308-338](), [README.md:3-21]()

## Model Architecture

The core BERT model is implemented in `modeling.py` and follows the Transformer encoder architecture.

```mermaid
graph TD
    A["Input Tensors"] --> B["Embedding Layer"]
    B --> C["Transformer Encoder Stack"]
    C --> D["Output Representations"]
    
    subgraph "BertModel Class"
        B --> B1["Token Embeddings"]
        B --> B2["Position Embeddings"]
        B --> B3["Segment Embeddings"]
        B1 --> B4["Embedding Sum"]
        B2 --> B4
        B3 --> B4
        B4 --> B5["Layer Normalization"]
        B5 --> B6["Dropout"]
        
        C --> C1["Transformer Layer 1"]
        C1 --> C2["..."]
        C2 --> C3["Transformer Layer N"]
        
        subgraph "TransformerLayer"
            T1["Self Attention"] --> T2["Add & Normalize"]
            T2 --> T3["Feed Forward"]
            T3 --> T4["Add & Normalize"]
        end
        
        D --> D1["Sequence Output\n(all token representations)"]
        D --> D2["Pooled Output\n(CLS token representation)"]
    end
```

*Diagram: BERT Model Architecture*

The model processes inputs in the following manner:
1. Convert input tokens to embedding vectors
2. Add position and segment embeddings
3. Process through multiple transformer layers
4. Output contextual representations for each token and a pooled representation for the entire sequence

Sources: [README.md:222-267]()

## BERT Processing Pipeline

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenization\n(tokenization.py)"]
    B --> C["Feature Creation"]
    C --> D["BERT Model\n(modeling.py)"]
    D --> E{Task Type}
    E -->|"Classification"| F["Classification Head\n(run_classifier.py)"]
    E -->|"Question Answering"| G["QA Head\n(run_squad.py)"]
    E -->|"Feature Extraction"| H["Feature Output\n(extract_features.py)"]
    E -->|"Pre-training"| I["MLM & NSP Heads\n(run_pretraining.py)"]
```

*Diagram: BERT Processing Pipeline*

Sources: [README.md:777-818]()

## Tokenization System

Tokenization in BERT is a critical preprocessing step that converts raw text into tokens that can be processed by the model. The tokenization process is implemented in `tokenization.py`.

```mermaid
flowchart TD
    A["Input Text"] --> B["FullTokenizer"]
    B --> C["BasicTokenizer"]
    B --> D["WordpieceTokenizer"]
    
    C --> C1["Text Normalization"]
    C1 --> C2["Punctuation Splitting"]
    C2 --> C3["Tokenize by Whitespace"]
    
    C3 --> D
    D --> D1["Split Words into WordPieces"]
    D1 --> E["Final Token List"]
    
    E --> F["Convert Tokens to IDs"]
    F --> G["Create Input Features"]
    
    G --> G1["input_ids"]
    G --> G2["input_mask"]
    G --> G3["segment_ids"]
```

*Diagram: BERT Tokenization Process*

The tokenization process includes:
1. Basic tokenization (whitespace, punctuation)
2. WordPiece tokenization (splitting words into subword units)
3. Special token addition ([CLS], [SEP])
4. Converting tokens to IDs using a vocabulary file

For languages like Chinese, character-based tokenization is used instead of WordPiece tokenization.

Sources: [README.md:777-818]()

## BERT Workflow

BERT has two main stages: pre-training and fine-tuning.

```mermaid
graph TD
    A["Pre-training Data Creation\n(create_pretraining_data.py)"] --> B["Pre-training\n(run_pretraining.py)"]
    B --> C["Pre-trained Model\n(bert_model.ckpt)"]
    
    C --> D1["Fine-tune for Classification\n(run_classifier.py)"]
    C --> D2["Fine-tune for QA\n(run_squad.py)"]
    C --> D3["Extract Features\n(extract_features.py)"]
    C --> D4["TF-Hub Integration\n(run_classifier_with_tfhub.py)"]
    
    D1 --> E1["Classification Models\n(MRPC, SST-2, etc.)"]
    D2 --> E2["Question Answering Models\n(SQuAD)"]
    D3 --> E3["Feature Vectors"]
    D4 --> E4["TF-Hub Applications"]
```

*Diagram: BERT Lifecycle and Workflow*

Sources: [README.md:289-302]()

## Pre-training BERT

The pre-training process involves:

1. **Creating pre-training data** (`create_pretraining_data.py`):
   - Processes raw text (one sentence per line, empty line between documents)
   - Applies the MLM and NSP tasks
   - Generates TFRecord files for training

2. **Pre-training** (`run_pretraining.py`):
   - Trains the model on masked language modeling and next sentence prediction
   - Uses a large corpus (Wikipedia + BookCorpus)
   - Typically requires significant computational resources (TPUs recommended)

Pre-training is computationally expensive (approximately 4 days on 4-16 Cloud TPUs for the original models), but is a one-time process. Most users will use the provided pre-trained checkpoints rather than pre-training from scratch.

Sources: [README.md:876-994]()

## Fine-tuning BERT

Fine-tuning adapts the pre-trained BERT model to specific downstream tasks. The repository provides implementations for:

1. **Classification tasks** (`run_classifier.py`):
   - Single sentence classification (e.g., sentiment analysis)
   - Sentence pair classification (e.g., natural language inference)
   - Uses the pooled output ([CLS] token representation)

2. **Question answering** (`run_squad.py`):
   - Trains BERT to identify answer spans within a context passage
   - Uses the SQuAD dataset
   - Works with both SQuAD v1.1 and v2.0

3. **Feature extraction** (`extract_features.py`):
   - Extracts contextual word embeddings from BERT
   - Useful for creating input features for custom NLP tasks

Fine-tuning is relatively inexpensive compared to pre-training, typically requiring only a few hours on a GPU or less on a TPU.

Sources: [README.md:374-476](), [README.md:501-587]()

## Available Pre-trained Models

The repository provides several pre-trained BERT models:

1. **Base models**:
   - BERT-Base, Uncased
   - BERT-Base, Cased
   - BERT-Large, Uncased
   - BERT-Large, Cased

2. **Multilingual models**:
   - BERT-Base, Multilingual Cased
   - BERT-Base, Chinese

3. **Whole Word Masking variants**:
   - BERT-Large, Uncased (Whole Word Masking)
   - BERT-Large, Cased (Whole Word Masking)

4. **Smaller BERT models**:
   - Various configurations with different layer counts and hidden sizes

Each pre-trained model includes:
- A TensorFlow checkpoint (`bert_model.ckpt`)
- A vocabulary file (`vocab.txt`)
- A configuration file (`bert_config.json`)

Sources: [README.md:324-372](), [README.md:73-117]()

## Hardware Considerations

BERT models, especially BERT-Large, can be memory-intensive:

- **TPUs**: All results in the original paper were fine-tuned on Cloud TPUs (64GB RAM)
- **GPUs**: Fine-tuning with BERT-Base works on GPUs with 12GB+ RAM
- **CPU**: All code works on CPU but is significantly slower

The maximum batch size that can be used depends on the model size, sequence length, and available memory:

| System | Seq Length | Max Batch Size (on 12GB GPU) |
|--------|------------|------------------------------|
| BERT-Base | 128 | 32 |
| BERT-Base | 384 | 12 |
| BERT-Base | 512 | 6 |
| BERT-Large | 128 | 6 |
| BERT-Large | 384 | 0 (OOM) |

For large-scale pre-training, TPUs are recommended for cost-effectiveness.

Sources: [README.md:667-709]()

## Conclusion

BERT represents a significant advancement in NLP, providing a flexible foundation for a wide range of language understanding tasks. The repository provides tools for using pre-trained models, fine-tuning for specific tasks, extracting features, and even pre-training custom models.

For more specific information about individual components and workflows, please refer to the dedicated wiki pages for each subsystem.

Sources: [README.md:181-211]()

---

# Page: Core Model Architecture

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

# Page: Text Processing and Tokenization

# Text Processing and Tokenization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tokenization.py](tokenization.py)
- [tokenization_test.py](tokenization_test.py)

</details>



This document describes the tokenization process used by BERT (Bidirectional Encoder Representations from Transformers). Tokenization is a critical preprocessing step that converts raw text into tokens that can be processed by the BERT model. This page explains the tokenization classes, their functionality, and the complete tokenization pipeline implemented in the codebase.

For information about the core model architecture, see [Core Model Architecture](#2). For multilingual text handling, see [Working with Chinese and Multilingual Text](#3.1).

## 1. Tokenization Overview

BERT uses a sophisticated tokenization approach that combines whitespace tokenization, punctuation splitting, and WordPiece tokenization. The complete pipeline converts raw text into token IDs that can be fed directly into the BERT model.

```mermaid
flowchart TD
    A["Raw Text"] --> B["FullTokenizer.tokenize()"]
    B --> C["Text -> Basic Tokens"]
    C --> D["Basic Tokens -> WordPiece Tokens"]
    D --> E["WordPiece Tokens -> Token IDs"]
    
    subgraph "BasicTokenizer"
        C --> C1["Convert to Unicode"]
        C1 --> C2["Clean Text"]
        C2 --> C3["Tokenize Chinese Chars"]
        C3 --> C4["Whitespace Tokenizing"]
        C4 --> C5["Lowercase + Strip Accents (if configured)"]
        C5 --> C6["Split on Punctuation"]
    end
    
    subgraph "WordpieceTokenizer"
        D --> D1["Greedy Longest-Match-First Algorithm"]
        D1 --> D2["Split into Subwords"]
        D2 --> D3["Add '##' Prefix to Subword Continuations"]
    end
```

Sources: [tokenization.py:161-182](). [tokenization.py:185-297](). [tokenization.py:300-359]().

## 2. Tokenization Classes

BERT's tokenization system consists of three main classes, each with specific responsibilities in the tokenization pipeline.

### 2.1 FullTokenizer

The `FullTokenizer` class serves as the main entry point for tokenization in BERT. It coordinates the complete tokenization process by combining the `BasicTokenizer` and `WordpieceTokenizer` classes.

```mermaid
classDiagram
    class FullTokenizer {
        +vocab: dictionary
        +inv_vocab: dictionary
        +basic_tokenizer: BasicTokenizer
        +wordpiece_tokenizer: WordpieceTokenizer
        +tokenize(text): list
        +convert_tokens_to_ids(tokens): list
        +convert_ids_to_tokens(ids): list
    }
    
    FullTokenizer --> BasicTokenizer: uses
    FullTokenizer --> WordpieceTokenizer: uses
```

The `FullTokenizer` is initialized with a vocabulary file and a boolean indicating whether to lowercase the input text. It provides three main methods:

- `tokenize(text)`: Converts raw text into a list of WordPiece tokens
- `convert_tokens_to_ids(tokens)`: Maps tokens to their corresponding IDs in the vocabulary
- `convert_ids_to_tokens(ids)`: Maps IDs back to their corresponding tokens

Sources: [tokenization.py:161-182]().

### 2.2 BasicTokenizer

The `BasicTokenizer` handles the initial processing and segmentation of text. It performs cleaning, whitespace tokenization, lowercasing (if configured), accent stripping, and punctuation splitting.

```mermaid
flowchart TD
    A["Input Text"] --> B["convert_to_unicode()"]
    B --> C["_clean_text()"]
    C --> D["_tokenize_chinese_chars()"]
    D --> E["whitespace_tokenize()"]
    E --> F{"do_lower_case?"}
    F -->|"Yes"| G["lowercase text"]
    G --> H["_run_strip_accents()"]
    F -->|"No"| I["keep original case"]
    H --> J["_run_split_on_punc()"]
    I --> J
    J --> K["whitespace_tokenize() again"]
    K --> L["Basic Tokens"]
```

The `BasicTokenizer` is initialized with a boolean parameter `do_lower_case` which determines whether to convert all text to lowercase and remove accent markers.

Sources: [tokenization.py:185-297]().

### 2.3 WordpieceTokenizer

The `WordpieceTokenizer` class handles subword tokenization, breaking words that don't appear in the vocabulary into smaller subword units that do.

```mermaid
flowchart TD
    A["Input Token"] --> B["Check Length"]
    B -->|"Too Long"| C["Output [UNK]"]
    B -->|"OK Length"| D["Initialize start=0"]
    D --> E["While start < len(chars)"]
    E --> F["Set end = len(chars)"]
    F --> G["Try substring from start to end"]
    G -->|"Found in Vocab"| H["Add to output"]
    G -->|"Not in Vocab"| I["Decrement end"]
    I --> G
    H --> J["Set start = end"]
    J --> E
    E -->|"Complete"| K["Return tokens"]
    G -->|"No match found"| L["Output [UNK]"]
```

The `WordpieceTokenizer` is initialized with:
- A vocabulary dictionary
- An unknown token (default: "[UNK]")
- A maximum word length parameter (default: 200 characters)

It uses a greedy longest-match-first algorithm to tokenize words into subword units. Subword continuations are prefixed with "##" to mark them as parts of a word rather than beginning of a word.

Sources: [tokenization.py:300-359]().

## 3. Tokenization Process Step by Step

Here's a detailed walkthrough of how text is processed by the BERT tokenization system:

### 3.1 Text Preprocessing

Before tokenization, the text undergoes several preprocessing steps:

1. **Unicode Conversion**: All text is converted to Unicode using the `convert_to_unicode()` function
2. **Text Cleaning**: Invalid and control characters are removed with `_clean_text()`
3. **Chinese Character Handling**: Spaces are added around Chinese characters with `_tokenize_chinese_chars()`

These preprocessing steps ensure consistent handling of text regardless of its original encoding or script.

Sources: [tokenization.py:77-118](). [tokenization.py:196-208](). [tokenization.py:251-262](). [tokenization.py:286-297]().

### 3.2 Basic Tokenization

After preprocessing, the text is tokenized through these steps:

1. **Whitespace Tokenization**: Text is split on whitespace
2. **Case Processing**: If `do_lower_case=True`, text is lowercased and accents are stripped
3. **Punctuation Splitting**: Punctuation characters are separated from other characters
4. **Final Whitespace Cleanup**: Another whitespace tokenization to ensure clean tokens

This produces a list of basic tokens that serve as input to the WordPiece tokenizer.

```
Example:
"Hello, how are you?" → ["hello", ",", "how", "are", "you", "?"]
```

Sources: [tokenization.py:209-218](). [tokenization.py:220-229](). [tokenization.py:231-249]().

### 3.3 WordPiece Tokenization

The basic tokens are further processed by the WordPiece tokenizer:

1. Each basic token is analyzed to determine if it exists in the vocabulary
2. If not, it's broken down into subword units using a greedy longest-match-first algorithm
3. Subword units that don't start a word are prefixed with "##"
4. If a token cannot be broken down into known subwords, it's replaced with "[UNK]"

```
Example:
"unaffable" → ["un", "##aff", "##able"]
```

This process allows BERT to handle out-of-vocabulary words by breaking them into known subword units.

Sources: [tokenization.py:308-359]().

### 3.4 Converting Tokens to IDs

The final step converts tokens to their corresponding vocabulary IDs:

1. Each token is looked up in the vocabulary dictionary
2. The corresponding integer ID is retrieved
3. The sequence of IDs is used as input to the BERT model

```
Example:
["un", "##aff", "##able"] → [7, 4, 5] (hypothetical IDs)
```

Sources: [tokenization.py:136-149](). [tokenization.py:178-180]().

## 4. Utility Functions

BERT's tokenization system includes several utility functions for text handling and character classification.

### 4.1 Text Handling Functions

| Function | Purpose |
|----------|---------|
| `convert_to_unicode(text)` | Converts text to Unicode, assuming UTF-8 input |
| `printable_text(text)` | Encodes text suitable for printing or logging |
| `load_vocab(vocab_file)` | Loads vocabulary from a file into an OrderedDict |
| `whitespace_tokenize(text)` | Performs basic whitespace cleaning and splitting |

Sources: [tokenization.py:77-158]().

### 4.2 Character Classification Functions

BERT uses specific functions to classify characters during tokenization:

```mermaid
flowchart TD
    A["Character"] --> B["_is_whitespace(char)"]
    A --> C["_is_control(char)"]
    A --> D["_is_punctuation(char)"]
    A --> E["_is_chinese_char(cp)"]
    
    B -->|"True"| B1["Spaces, tabs, newlines, Unicode Zs category"]
    C -->|"True"| C1["Control chars (except tab, newline, return)"]
    D -->|"True"| D1["Punctuation & symbols from ASCII and Unicode"]
    E -->|"True"| E1["CJK Unicode block characters"]
```

These functions determine how each character is treated during tokenization:
- Whitespace characters divide tokens
- Control characters are removed during cleaning
- Punctuation characters are separated into their own tokens
- Chinese characters receive special handling with spaces added around them

Sources: [tokenization.py:251-284](). [tokenization.py:362-399]().

## 5. Vocabulary Management

BERT uses a predefined vocabulary for tokenization, which is loaded from a vocabulary file during initialization of the `FullTokenizer`.

### 5.1 Vocabulary Structure

The vocabulary is stored as an ordered dictionary mapping tokens to their IDs:
- Special tokens like `[UNK]`, `[CLS]`, `[SEP]` appear at the beginning
- Whole words and common subwords follow
- Subword continuations (prefixed with "##") are included throughout

### 5.2 Vocabulary Loading and Usage

The vocabulary is loaded with the `load_vocab()` function and stored as both a direct mapping (tokens → IDs) and an inverse mapping (IDs → tokens) for bidirectional conversion.

```mermaid
flowchart LR
    A["Vocabulary File"] --> B["load_vocab()"]
    B --> C["vocab (tokens → IDs)"]
    C --> D["inv_vocab (IDs → tokens)"]
    
    E["Tokens"] --> F["convert_tokens_to_ids()"]
    F --> G["Token IDs"]
    
    H["Token IDs"] --> I["convert_ids_to_tokens()"]
    I --> J["Tokens"]
```

Sources: [tokenization.py:121-149](). [tokenization.py:164-167]().

## 6. Case Handling and Model Compatibility

BERT models are pre-trained with specific case handling configurations. The `do_lower_case` parameter must match the pre-trained model being used:

- **Uncased models**: Use `do_lower_case=True`
- **Cased models**: Use `do_lower_case=False`

The `validate_case_matches_checkpoint()` function helps ensure that the tokenization configuration matches the model being used, preventing issues where case mismatches would harm performance.

Sources: [tokenization.py:28-75]().

## 7. Summary

BERT's tokenization system converts raw text into tokens and then into IDs that can be processed by the model. The process involves:

1. Preprocessing text to ensure consistent handling
2. Basic tokenization to split on whitespace and punctuation
3. WordPiece tokenization to handle vocabulary coverage
4. Converting tokens to their corresponding vocabulary IDs

This tokenization approach enables BERT to handle a wide range of languages and text styles while maintaining a manageable vocabulary size.

Sources: [tokenization.py:161-182](). [tokenization.py:185-297](). [tokenization.py:300-359]().

---

# Page: Working with Chinese and Multilingual Text

# Working with Chinese and Multilingual Text

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multilingual.md](multilingual.md)
- [tokenization.py](tokenization.py)

</details>



## Purpose and Scope

This document explains how BERT handles tokenization and processing for Chinese and other non-English languages. It covers the special tokenization procedures for Chinese characters, details about the available multilingual models, and guidance for working with various languages in BERT. For information about the general tokenization process, see [Text Processing and Tokenization](#3). For details about multilingual models and their capabilities, see [Multilingual BERT Models](#7).

## Available Multilingual Models

BERT provides two main multilingual models plus a dedicated Chinese model:

1. **BERT-Base, Multilingual Cased (Recommended)**
   - 104 languages
   - 12-layer, 768-hidden, 12-heads, 110M parameters
   - Preserves case information
   - Includes improved normalization for non-Latin alphabets

2. **BERT-Base, Multilingual Uncased (Original)**
   - 102 languages
   - 12-layer, 768-hidden, 12-heads, 110M parameters
   - All text lowercased

3. **BERT-Base, Chinese**
   - Supports Chinese Simplified and Traditional
   - 12-layer, 768-hidden, 12-heads, 110M parameters
   - Specialized for Chinese text processing

When using the multilingual cased model, ensure you pass `--do_lower_case=false` to maintain proper case information.

Sources: [multilingual.md:3-19]()

## Chinese Text Tokenization Process

### How BERT Handles Chinese Characters

Unlike languages that use whitespace as word boundaries, Chinese text doesn't naturally contain spaces between words. BERT uses a special tokenization approach for Chinese:

1. Chinese characters (and Japanese Kanji and Korean Hanja in the CJK Unicode range) receive special treatment
2. Spaces are added around each CJK character before applying WordPiece tokenization
3. This effectively results in character-level tokenization for Chinese text

This special handling is implemented in the `_tokenize_chinese_chars` and `_is_chinese_char` methods in `BasicTokenizer`.

```mermaid
flowchart LR
    A["Chinese Input Text<br>'你好世界'"] --> B["BasicTokenizer<br>_tokenize_chinese_chars"]
    B --> C["Spaced Text<br>' 你 好 世 界 '"]
    C --> D["WordPiece Tokenizer"]
    D --> E["Final Tokens<br>'你', '好', '世', '界'"]

    subgraph "CJK Character Detection"
        F["_is_chinese_char<br>Unicode Range Check"] --> G["CJK Unified Ideographs<br>Other CJK Blocks"]
    end
```

Sources: [tokenization.py:251-284](), [multilingual.md:177-184]()

### CJK Unicode Range Detection

BERT identifies Chinese characters by checking if a codepoint falls within specific Unicode ranges that contain CJK (Chinese, Japanese, Korean) ideographs. The function `_is_chinese_char` performs this check.

The CJK Unicode ranges checked are:
- 0x4E00-0x9FFF: CJK Unified Ideographs
- 0x3400-0x4DBF: CJK Unified Ideographs Extension A
- 0x20000-0x2A6DF: CJK Unified Ideographs Extension B
- 0x2A700-0x2B73F: CJK Unified Ideographs Extension C
- 0x2B740-0x2B81F: CJK Unified Ideographs Extension D
- 0x2B820-0x2CEAF: CJK Unified Ideographs Extension E
- 0xF900-0xFAFF: CJK Compatibility Ideographs
- 0x2F800-0x2FA1F: CJK Compatibility Ideographs Supplement

Note that modern Korean Hangul, Japanese Hiragana, and Katakana are not included in these ranges and are processed like other languages using whitespace tokenization.

Sources: [tokenization.py:264-284]()

## Tokenization Pipeline for Multilingual Text

The following diagram illustrates the complete tokenization pipeline for both Chinese and other languages in BERT:

```mermaid
flowchart TD
    A["Input Text"] --> B["FullTokenizer.tokenize"]
    B --> C["BasicTokenizer.tokenize"]
    C --> D["convert_to_unicode"]
    D --> E["_clean_text"]
    E --> F["_tokenize_chinese_chars"]
    
    F --> G{"Is text Chinese?"}
    G -->|"Yes"| H["Add spaces around<br>CJK characters"]
    G -->|"No"| I["No special processing"]
    
    H --> J["whitespace_tokenize"]
    I --> J
    
    J --> K{"do_lower_case?"}
    K -->|"Yes"| L["Lowercase text"]
    K -->|"No"| M["Keep original case"]
    
    L --> N["_run_strip_accents"]
    L --> O["_run_split_on_punc"]
    M --> O
    
    O --> P["Final whitespace tokenize"]
    P --> Q["BasicTokenizer output"]
    
    Q --> R["WordpieceTokenizer.tokenize"]
    R --> S["Final tokens"]
```

Sources: [tokenization.py:161-185](), [tokenization.py:196-218]()

## Handling Multilingual Text Processing

### Tokenization for Non-Chinese Languages

For languages other than Chinese, BERT applies the following processing steps:

1. **Convert to Unicode** - Ensures text is in Unicode format
2. **Text Cleaning** - Removes invalid characters and normalizes whitespace
3. **Whitespace Tokenization** - Splits on whitespace
4. **Lowercasing and Accent Removal** (optional, based on `do_lower_case` setting)
5. **Punctuation Splitting** - Makes each punctuation mark its own token
6. **WordPiece Tokenization** - Splits words into wordpieces using the vocabulary

The tokenizer behaves differently based on the `do_lower_case` parameter, which should match the model type (cased or uncased).

Sources: [tokenization.py:185-218](), [multilingual.md:186-192]()

### Model Selection and Language Matching

When selecting a model, ensure the casing configuration matches your model:

| Model Type | do_lower_case |
|------------|---------------|
| Uncased models | True |
| Cased models | False |

The `validate_case_matches_checkpoint` function in the code verifies this match:

```
Uncased models:
- uncased_L-24_H-1024_A-16
- uncased_L-12_H-768_A-12
- multilingual_L-12_H-768_A-12
- chinese_L-12_H-768_A-12

Cased models:
- cased_L-12_H-768_A-12
- cased_L-24_H-1024_A-16
- multi_cased_L-12_H-768_A-12
```

Sources: [tokenization.py:28-75]()

## Performance Considerations

### Language-Specific vs. Multilingual Models

Performance comparisons show that language-specific models generally outperform multilingual models for high-resource languages:

| System | Chinese Performance |
|--------|---------------------|
| XNLI Baseline | 67.0 |
| BERT Multilingual Model | 74.2 |
| BERT Chinese-only Model | 77.2 |

For English and Chinese, the single-language models perform about 3% better than the multilingual models. This suggests that if your application focuses solely on Chinese or English, you may get better results using the language-specific model rather than the multilingual one.

Sources: [multilingual.md:76-87]()

### Data Sampling for Multilingual Models

To handle the imbalance between high-resource languages (like English) and low-resource languages, BERT uses exponentially smoothed weighting during pre-training:

```mermaid
flowchart LR
    A["Wikipedia Data<br>All Languages"] --> B["Calculate Raw<br>Language Probabilities"]
    B --> C["Apply Exponential<br>Smoothing (S=0.7)"]
    C --> D["Re-normalize<br>Probabilities"]
    D --> E["Sample Training Data<br>Using New Distribution"]
    E --> F["WordPiece Vocabulary<br>Creation (110k tokens)"]
```

This approach:
- Undersamples high-resource languages (like English)
- Oversamples low-resource languages (like Icelandic)
- Applies the same weighting for vocabulary creation
- Does not add language markers to tokens

Sources: [multilingual.md:145-167](), [multilingual.md:172-175]()

## Practical Usage

### Using Multilingual Models

The multilingual models require no special API changes compared to English models. To use them:

1. Download the appropriate model checkpoint
2. Set the `do_lower_case` parameter correctly (false for cased models)
3. Use the same tokenization and fine-tuning code as English models

Example command for fine-tuning on Chinese data:

```
export BERT_BASE_DIR=/path/to/bert/chinese_L-12_H-768_A-12
export XNLI_DIR=/path/to/xnli

python run_classifier.py \
  --task_name=XNLI \
  --do_train=true \
  --do_eval=true \
  --data_dir=$XNLI_DIR \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=5e-5 \
  --num_train_epochs=2.0 \
  --output_dir=/tmp/xnli_output/
```

Sources: [multilingual.md:91-141]()

### Cross-lingual Transfer Learning

BERT's multilingual models support cross-lingual transfer learning, where you train on one language and evaluate on another:

| Approach | Description |
|----------|-------------|
| Translate Train | Training data translated to target language |
| Translate Test | Test data translated to source language |
| Zero Shot | Train in one language, directly test in another |

The "Zero Shot" approach is particularly valuable as it requires no machine translation but still achieves strong results across languages.

Sources: [multilingual.md:26-66]()

## Supported Languages

The multilingual models support over 100 languages, including all major world languages. The full list includes languages from Afrikaans to Yoruba, covering a diverse range of language families and scripts.

Notable languages include:
- Chinese (Simplified and Traditional)
- Arabic
- Hindi
- Japanese
- Korean
- Russian
- Spanish
- French
- German

The newer Multilingual Cased model also adds Thai and Mongolian, which were not in the original release.

Sources: [multilingual.md:194-304]()

---

# Page: Fine-tuning BERT

# Fine-tuning BERT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [optimization.py](optimization.py)

</details>



This document provides comprehensive guidance on fine-tuning pre-trained BERT models for specific downstream tasks. Fine-tuning is the process of taking a pre-trained BERT model and adapting it to a specific NLP task with relatively minimal additional training. For information about the pre-training process itself, see [Pre-training BERT](#6).

## Understanding BERT Fine-tuning

Fine-tuning is the second stage in BERT's two-stage framework. While pre-training is computationally expensive (taking several days on multiple TPUs), fine-tuning is relatively inexpensive, typically requiring only a few hours on a single GPU or even less on a TPU.

The key advantage of BERT is that the same pre-trained model can be fine-tuned for a wide variety of NLP tasks with minimal task-specific architectural modifications.

```mermaid
flowchart TD
    A["Pre-trained BERT Model<br>bert_model.ckpt"] --> B["Fine-tuning Process"]
    B --> C1["Classification<br>run_classifier.py"]
    B --> C2["Question Answering<br>run_squad.py"]
    B --> C3["Feature Extraction<br>extract_features.py"]
    B --> C4["TensorFlow Hub<br>run_classifier_with_tfhub.py"]
    
    C1 --> D1["Sentiment Analysis<br>Text Classification<br>etc."]
    C2 --> D2["SQuAD<br>Reading Comprehension"]
    C3 --> D3["Custom NLP<br>Applications"]
    C4 --> D4["Transfer Learning<br>Applications"]
```

Sources: [README.md:287-307](), [README.md:374-389]()

## Fine-tuning Process Overview

The fine-tuning process involves the following steps:

1. **Select a pre-trained BERT model**: Choose from available base or large models
2. **Prepare task-specific data**: Format data appropriately for the task
3. **Configure fine-tuning parameters**: Set batch sizes, learning rates, etc.
4. **Run the fine-tuning script**: Use the appropriate script for your task
5. **Evaluate the fine-tuned model**: Test on validation/test data

During fine-tuning, BERT's weights are adjusted through backpropagation based on labeled examples from your specific task. This process adapts the general language understanding capabilities of BERT to your particular domain or application.

```mermaid
flowchart LR
    A["Task-specific Data"] --> B["Data Processing"]
    B --> C["Feature Creation"]
    D["Pre-trained BERT Model<br>bert_model.ckpt"] --> E["Fine-tuning Process"]
    C --> E
    E --> F["Task-specific Model"]
    F --> G["Prediction/Inference"]
    
    subgraph "Fine-tuning Hyperparameters"
        H1["Learning Rate"]
        H2["Batch Size"]
        H3["Number of Epochs"]
        H4["Max Sequence Length"]
    end
    
    H1 --> E
    H2 --> E
    H3 --> E
    H4 --> E
```

Sources: [README.md:374-389](), [README.md:389-416]()

## Hardware Considerations

Fine-tuning resource requirements vary depending on model size and task complexity:

| Model | Sequence Length | Max Batch Size (12GB GPU) |
|-------|----------------|---------------------------|
| BERT-Base | 64 | 64 |
| BERT-Base | 128 | 32 |
| BERT-Base | 256 | 16 |
| BERT-Base | 384 | 12 |
| BERT-Base | 512 | 6 |
| BERT-Large | 64 | 12 |
| BERT-Large | 128 | 6 |
| BERT-Large | 256 | 2 |
| BERT-Large | 320 | 1 |
| BERT-Large | 384 | 0 (OOM) |
| BERT-Large | 512 | 0 (OOM) |

The examples in this document primarily target a GPU environment, but you can run fine-tuning on Cloud TPUs for faster training with larger batch sizes by adding appropriate flags.

Sources: [README.md:665-729](), [README.md:389-416]()

## Fine-tuning for Classification Tasks

BERT can be fine-tuned for various classification tasks, including sentiment analysis, textual entailment, and more. The `run_classifier.py` script handles the fine-tuning process for these tasks.

### Step-by-Step Guide for Classification Fine-tuning

1. **Download a pre-trained BERT model**:
   - Select from available models (Base/Large, Cased/Uncased)
   - Uncompress to a directory (referred to as `$BERT_BASE_DIR`)

2. **Prepare your classification dataset**:
   - Data should be in TSV format with appropriate columns
   - For most tasks, the GLUE benchmark format is followed

3. **Run the fine-tuning**:

```
python run_classifier.py \
  --task_name=TASK_NAME \
  --do_train=true \
  --do_eval=true \
  --data_dir=$DATA_DIR \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=2e-5 \
  --num_train_epochs=3.0 \
  --output_dir=/tmp/output_dir/
```

4. **Use the fine-tuned model for prediction**:
   - Add `--do_predict=true` to generate predictions for new data

```mermaid
flowchart TD
    A["Input Text"] --> B["Tokenization<br>tokenization.py"]
    B --> C["Create Features<br>InputExample/InputFeatures"]
    C --> D["BERT Model<br>modeling.py"]
    D --> E["Classification Head<br>Dense Layer"]
    E --> F["Task Prediction"]
    
    subgraph "Classification Fine-tuning Pipeline<br>run_classifier.py"
        B
        C
        D
        E
    end
    
    G["Pre-trained Weights<br>bert_model.ckpt"] --> D
    H["Task-specific Data<br>(e.g., MRPC)"] --> C
```

Sources: [README.md:423-499]()

## Fine-tuning for Question Answering

BERT achieves state-of-the-art results on question answering tasks like SQuAD. The `run_squad.py` script handles the fine-tuning process for these tasks.

### Step-by-Step Guide for SQuAD Fine-tuning

1. **Download the SQuAD dataset**:
   - train-v1.1.json or train-v2.0.json (depending on version)
   - dev-v1.1.json or dev-v2.0.json
   - evaluation script

2. **Run the fine-tuning**:

```
python run_squad.py \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --do_train=True \
  --train_file=$SQUAD_DIR/train-v1.1.json \
  --do_predict=True \
  --predict_file=$SQUAD_DIR/dev-v1.1.json \
  --train_batch_size=12 \
  --learning_rate=3e-5 \
  --num_train_epochs=2.0 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --output_dir=/tmp/squad_output/
```

3. **Evaluate the results**:
   - Use the appropriate evaluation script for SQuAD v1.1 or v2.0

```mermaid
flowchart TD
    A["Question + Context Text"] --> B["Tokenization<br>tokenization.py"]
    B --> C["Create Features<br>Special handling for QA"]
    C --> D["BERT Model<br>modeling.py"]
    D --> E["Span Prediction Heads<br>Start/End Position"]
    E --> F["Answer Extraction"]
    
    subgraph "SQuAD Fine-tuning Pipeline<br>run_squad.py"
        B
        C
        D
        E
    end
    
    G["Pre-trained Weights<br>bert_model.ckpt"] --> D
    H["SQuAD Data<br>train-v1.1.json"] --> C
    
    I["doc_stride"] --> C
    J["max_seq_length"] --> C
    K["max_query_length"] --> C
```

Sources: [README.md:500-587](), [README.md:593-664]()

## Optimization Process for Fine-tuning

BERT uses a specially designed optimizer for fine-tuning. The `optimization.py` file implements the `AdamWeightDecayOptimizer`, which provides appropriate weight decay and learning rate control.

Key components of the optimization process:

1. **Learning rate schedule**:
   - Linear warmup for the first `num_warmup_steps`
   - Linear decay afterward

2. **Weight decay**:
   - Proper L2 weight decay that doesn't interact with Adam's momentum
   - Excludes certain parameters from weight decay (LayerNorm, bias)

3. **Gradient clipping**:
   - Clips gradients by global norm to prevent exploding gradients

```mermaid
flowchart TD
    A["Loss Calculation"] --> B["compute_gradients()"]
    B --> C["clip_by_global_norm()<br>clip_norm=1.0"]
    C --> D["AdamWeightDecayOptimizer<br>apply_gradients()"]
    D --> E["Update Model Parameters"]
    
    subgraph "Learning Rate Control"
        F["init_lr"] --> G["Warmup<br>global_step/num_warmup_steps * init_lr"]
        F --> H["Decay<br>polynomial_decay()"]
        G --> I["Conditional Selection<br>is_warmup ? warmup_lr : decay_lr"]
        H --> I
    end
    
    I --> D
    
    J["Weight Decay<br>Selective Application"] --> D
```

Sources: [optimization.py:25-175]()

## Hyperparameter Recommendations

Based on the examples in the repository, here are recommended hyperparameters for different tasks:

### Classification Tasks (e.g., MRPC)
- Learning rate: 2e-5 to 5e-5
- Batch size: 16, 32
- Epochs: 2, 3, 4
- Max sequence length: 128 (adjust based on task)

### Question Answering (SQuAD)
- Learning rate: 3e-5 to 5e-5
- Batch size: 12 (GPU), 24 (TPU)
- Epochs: 2, 3
- Max sequence length: 384
- Document stride: 128

For the smaller BERT models referenced in the repository (BERT-Tiny, BERT-Mini, etc.), more extensive hyperparameter tuning is recommended:
- Batch sizes: 8, 16, 32, 64, 128
- Learning rates: 3e-4, 1e-4, 5e-5, 3e-5

Sources: [README.md:32-36](), [README.md:423-452](), [README.md:526-541]()

## Out-of-Memory Issues

If you encounter memory issues during fine-tuning, consider these approaches:

1. **Reduce max sequence length**: Using shorter sequences can significantly reduce memory usage
2. **Reduce batch size**: This directly impacts memory consumption
3. **Use BERT-Base instead of BERT-Large**: The smaller model requires less memory
4. **Gradient accumulation**: Accumulate gradients over multiple smaller batches before updating weights (not implemented in the original repo)

Memory issues are particularly problematic when using BERT-Large on GPUs with 12-16GB of RAM.

Sources: [README.md:665-729]()

## Using BERT with TensorFlow Hub

For a simpler fine-tuning approach, you can use pre-trained BERT models from TensorFlow Hub. The repository includes an example script `run_classifier_with_tfhub.py` that demonstrates this approach.

Benefits of using TensorFlow Hub:
- No need to download and manage checkpoint files
- Simpler code for incorporating BERT
- Easier integration with existing TensorFlow pipelines

See the TensorFlow Hub section in the repository and the Colab notebook example for more details on this approach.

Sources: [README.md:119-124](), [README.md:1031-1041]()

## Conclusion

Fine-tuning BERT allows you to adapt a powerful pre-trained language model to your specific task with minimal computational resources. By following the guidelines in this document, you can effectively fine-tune BERT for classification, question answering, and other NLP tasks.

For more specific details about classification tasks, refer to [Classification Tasks](#4.1), and for question answering, see [Question Answering](#4.2).

---

# Page: Classification Tasks

# Classification Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_classifier.py](run_classifier.py)

</details>



## Purpose and Scope

This document explains how to fine-tune BERT models for text classification tasks using the `run_classifier.py` script. Classification tasks involve assigning predefined categories to text, such as sentiment analysis, topic classification, or natural language inference. For information about question answering tasks, see [Question Answering](#4.2), and for feature extraction, see [Feature Extraction](#5).

## Classification Overview

BERT can be fine-tuned for various classification tasks with minimal task-specific architectural modifications. The fine-tuning process takes a pre-trained BERT model and adapts it to perform specific classification tasks by adding a simple classification layer on top of the base model.

```mermaid
flowchart TD
    A["Pre-trained BERT Model"] --> B["Fine-tuning"]
    B --> C["Classification Model"]
    
    subgraph "Fine-tuning Process"
        B
    end
    
    subgraph "Task-specific Components"
        D["DataProcessor"] --> E["Input Examples"]
        E --> F["Feature Conversion"]
        F --> G["Task-specific Head"]
    end
    
    C --- G
```

Sources: [run_classifier.py:574-616](), [README.md:425-439]()

## Classification Pipeline

The classification pipeline consists of several key stages that transform raw text into classification predictions:

```mermaid
flowchart LR
    A["Raw Text"] --> B["DataProcessor"]
    B --> C["InputExample"]
    C --> D["Feature Conversion"]
    D --> E["InputFeatures"]
    E --> F["TFRecord Format"]
    F --> G["BERT Model"]
    G --> H["Classification Layer"]
    H --> I["Predictions"]
    
    subgraph "run_classifier.py"
        B
        C["InputExample\n(guid, text_a, text_b, label)"]
        D["convert_single_example()"]
        E["InputFeatures\n(input_ids, input_mask, segment_ids, label_id)"]
        F
        H["create_model()"]
    end
    
    subgraph "modeling.py"
        G["BertModel"]
    end
```

Sources: [run_classifier.py:127-174](), [run_classifier.py:377-476](), [run_classifier.py:574-616]()

## Input Data Processing

### Data Processors

The `DataProcessor` class serves as the base class for task-specific data processors. Each processor defines how to read examples for training, evaluation, and prediction:

```mermaid
classDiagram
    class DataProcessor {
        +get_train_examples(data_dir)
        +get_dev_examples(data_dir)
        +get_test_examples(data_dir)
        +get_labels()
        +_read_tsv(input_file, quotechar)
    }
    
    DataProcessor <|-- XnliProcessor
    DataProcessor <|-- MnliProcessor
    DataProcessor <|-- MrpcProcessor
    DataProcessor <|-- ColaProcessor
    
    class XnliProcessor {
        +language
        +get_train_examples()
        +get_dev_examples()
        +get_labels()
    }
    
    class MnliProcessor {
        +get_train_examples()
        +get_dev_examples()
        +get_test_examples()
        +get_labels()
        -_create_examples()
    }
    
    class MrpcProcessor {
        +get_train_examples()
        +get_dev_examples()
        +get_test_examples()
        +get_labels()
        -_create_examples()
    }
    
    class ColaProcessor {
        +get_train_examples()
        +get_dev_examples()
        +get_test_examples()
        +get_labels()
        -_create_examples()
    }
```

Sources: [run_classifier.py:177-374]()

### Input Example Format

Each processor creates `InputExample` objects from the raw data:

```
InputExample:
- guid: Unique identifier for the example
- text_a: First text sequence
- text_b: Second text sequence (optional for sentence-pair tasks)
- label: Classification label
```

Sources: [run_classifier.py:127-145]()

### Feature Conversion

Examples are converted to features through tokenization and numeric encoding:

1. Tokenize text_a and text_b (if present)
2. Truncate sequences to max_seq_length
3. Add special tokens ([CLS], [SEP])
4. Convert tokens to IDs
5. Create input masks and segment IDs
6. Convert labels to IDs

Sources: [run_classifier.py:377-476](), [run_classifier.py:557-571]()

## Classification Model Architecture

The classification architecture consists of the base BERT model followed by a simple classification layer:

```mermaid
flowchart TD
    A["Input Tokens"] --> B["BERT Model"]
    B --> C["Pooled Output\n(First Token/[CLS])"]
    C --> D["Dropout (0.1)"]
    D --> E["Classification Layer\n(Linear + Softmax)"]
    E --> F["Probabilities"]
    
    subgraph "Classification Head Implementation"
        C
        D
        E["output_weights (W) * output_layer + output_bias"]
        F
    end
```

Sources: [run_classifier.py:574-616]()

## Supported Classification Tasks

The codebase includes pre-defined processors for several classification tasks:

| Processor | Task | Description | Labels |
|-----------|------|-------------|--------|
| MrpcProcessor | Microsoft Research Paraphrase Corpus | Sentence pair classification for paraphrase detection | "0" (not paraphrase), "1" (paraphrase) |
| MnliProcessor | Multi-Genre NLI | Natural language inference across genres | "contradiction", "entailment", "neutral" |
| XnliProcessor | Cross-lingual NLI | Natural language inference across languages | "contradiction", "entailment", "neutral" |
| ColaProcessor | Corpus of Linguistic Acceptability | Grammatical acceptability classification | "0" (unacceptable), "1" (acceptable) |

Sources: [run_classifier.py:207-374](), [README.md:425-476]()

## Fine-tuning Process

### Command Line Parameters

Key parameters for fine-tuning a classification model:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `task_name` | Name of the classification task | Required |
| `data_dir` | Directory containing the task data | Required |
| `bert_config_file` | BERT model configuration file | Required |
| `vocab_file` | Vocabulary file for tokenization | Required |
| `output_dir` | Directory for output files | Required |
| `init_checkpoint` | Initial checkpoint from pre-trained model | Optional |
| `max_seq_length` | Maximum sequence length | 128 |
| `train_batch_size` | Batch size for training | 32 |
| `learning_rate` | Learning rate | 5e-5 |
| `num_train_epochs` | Number of training epochs | 3.0 |
| `warmup_proportion` | Proportion of training for learning rate warmup | 0.1 |

Sources: [run_classifier.py:33-124](), [README.md:432-452]()

### Execution Flow

The main execution flow for classification fine-tuning:

```mermaid
flowchart TD
    A["Start"] --> B["Load Configuration"]
    B --> C["Initialize Tokenizer"]
    C --> D["Create Processor for Task"]
    D --> E["Get Label List"]
    E --> F["Load Training Examples"]
    F --> G["Convert Examples to Features"]
    G --> H["Build Model Function"]
    H --> I["Create Estimator"]
    I --> J["Train Model"]
    J --> K["Evaluate Model"]
    K --> L["Generate Predictions"]
    
    subgraph "Main Function"
        A
        B["Create BertConfig"]
        C
        D["Initialize task-specific processor"]
        E
        F
    end
    
    subgraph "Data Processing"
        G["file_based_convert_examples_to_features()"]
    end
    
    subgraph "Model Creation and Training"
        H["model_fn_builder()"]
        I["TPUEstimator"]
        J
    end
    
    subgraph "Evaluation & Prediction"
        K
        L
    end
```

Sources: [run_classifier.py:783-973]()

## Example Usage

### MRPC Example

To fine-tune BERT on the Microsoft Research Paraphrase Corpus (MRPC):

```bash
export BERT_BASE_DIR=/path/to/bert/uncased_L-12_H-768_A-12
export GLUE_DIR=/path/to/glue

python run_classifier.py \
  --task_name=MRPC \
  --do_train=true \
  --do_eval=true \
  --data_dir=$GLUE_DIR/MRPC \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=2e-5 \
  --num_train_epochs=3.0 \
  --output_dir=/tmp/mrpc_output/
```

Expected output:
```
***** Eval results *****
  eval_accuracy = 0.845588
  eval_loss = 0.505248
  global_step = 343
  loss = 0.505248
```

Sources: [README.md:436-463]()

### Using a Fine-tuned Model for Prediction

To use a fine-tuned model for inference:

```bash
python run_classifier.py \
  --task_name=MRPC \
  --do_predict=true \
  --data_dir=$GLUE_DIR/MRPC \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$TRAINED_CLASSIFIER \
  --max_seq_length=128 \
  --output_dir=/tmp/mrpc_output/
```

The predictions will be saved to `test_results.tsv` in the output directory, with each line containing the class probabilities for a test example.

Sources: [README.md:477-499]()

## Implementing Custom Classification Tasks

To implement a custom classification task:

1. Create a new processor class that inherits from `DataProcessor`
2. Implement the required methods:
   - `get_train_examples()`
   - `get_dev_examples()`
   - `get_test_examples()`
   - `get_labels()`
3. Register the processor in the `processors` dictionary in the main function

Example implementation pattern:

```python
class CustomProcessor(DataProcessor):
    def get_train_examples(self, data_dir):
        return self._create_examples(self._read_tsv(os.path.join(data_dir, "train.tsv")), "train")
    
    def get_dev_examples(self, data_dir):
        return self._create_examples(self._read_tsv(os.path.join(data_dir, "dev.tsv")), "dev")
    
    def get_test_examples(self, data_dir):
        return self._create_examples(self._read_tsv(os.path.join(data_dir, "test.tsv")), "test")
    
    def get_labels(self):
        return ["label1", "label2", ...]
    
    def _create_examples(self, lines, set_type):
        examples = []
        for (i, line) in enumerate(lines):
            # Skip header if present
            if i == 0:
                continue
            # Convert line to InputExample
            examples.append(InputExample(...))
        return examples
```

Sources: [run_classifier.py:177-374](), [run_classifier.py:786-791]()

## Performance Considerations

When fine-tuning BERT for classification tasks, consider these factors that affect performance:

1. **Sequence Length**: Longer sequences require more memory. Consider using a shorter `max_seq_length` if memory is constrained.
2. **Batch Size**: Reduce batch size if encountering memory issues, but this may affect convergence.
3. **Model Size**: Consider using smaller BERT variants (BERT-Base instead of BERT-Large) for faster training and lower memory requirements.
4. **Hyperparameters**: The learning rate and number of epochs can significantly impact classification performance.

| Model Size | Sequence Length | Max Batch Size (12GB GPU) |
|------------|----------------|--------------------------|
| BERT-Base  | 64             | 64                       |
| BERT-Base  | 128            | 32                       |
| BERT-Base  | 256            | 16                       |
| BERT-Base  | 512            | 6                        |
| BERT-Large | 64             | 12                       |
| BERT-Large | 128            | 6                        |
| BERT-Large | 256            | 2                        |
| BERT-Large | 512            | 0 (OOM)                  |

Sources: [README.md:666-709]()

---

# Page: Question Answering

# Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_squad.py](run_squad.py)

</details>



This document explains how the BERT system is adapted for question answering (QA) tasks. It covers the data processing pipeline, model architecture, training methodology, and prediction workflow implemented in the BERT repository for tackling extractive question answering, particularly on the Stanford Question Answering Dataset (SQuAD). For information about fine-tuning BERT for classification tasks, see [Classification Tasks](#4.1).

## 1. Overview of Question Answering with BERT

BERT excels at extractive question answering tasks, where the model extracts answer spans directly from a given context paragraph. This is different from generative QA, where answers are generated from scratch. In BERT's approach, the model predicts the start and end positions of the answer within the context text.

The primary benchmark for this task is the Stanford Question Answering Dataset (SQuAD), which comes in two versions:

- **SQuAD v1.1**: Contains questions where answers are always present in the context
- **SQuAD v2.0**: More challenging version that includes questions that cannot be answered based on the provided context

BERT achieved state-of-the-art results on SQuAD, with minimal task-specific architectural modifications, demonstrating the model's effectiveness at contextual understanding.

Sources: [README.md:500-559](), [run_squad.py:15-16]()

## 2. QA System Architecture

The question answering system takes a question and a context paragraph as input and outputs the most likely answer span from the context. Here's the high-level workflow:

```mermaid
flowchart LR
    subgraph "Input"
        A["Question Text"] 
        B["Context Paragraph"]
    end
    
    subgraph "Processing"
        C["Tokenization"]
        D["Feature Creation"]
        E["BERT Encoder"]
        F["QA Span Prediction Layer"]
    end
    
    subgraph "Output"
        G["Answer Text"]
        H["Confidence Score"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    F --> H
```

The system performs the following key operations:
1. Tokenizes the question and context paragraph
2. Creates special input features with proper segmentation and positional information
3. Passes these through the BERT encoder to get contextual embeddings
4. Uses a simple span prediction layer to determine the most likely answer span
5. Post-processes the predicted span to generate the final answer text

Sources: [run_squad.py:227-307](), [run_squad.py:550-587](), [README.md:500-510]()

## 3. Data Processing Pipeline

### 3.1 SQuAD Data Format

SQuAD data is provided in a JSON format with paragraphs containing context text and associated questions. Each question has one or more answers (in training data), with character-level span annotations.

The `read_squad_examples` function parses this data into `SquadExample` objects that contain:
- Question text
- Document tokens (tokenized context)
- Original answer text
- Start and end positions
- Impossibility flag (for SQuAD 2.0)

### 3.2 Example to Feature Conversion

```mermaid
flowchart TD
    A["SquadExample"] --> B["Tokenize Question"]
    A --> C["Tokenize Document"]
    B --> D["Create Input Sequence"]
    C --> D
    D --> E["`
    [CLS] question tokens [SEP] 
    context tokens [SEP]`"]
    E --> F["Convert to InputFeatures"]
    F --> G["Create TF Records"]
    
    subgraph "Processing Long Documents"
        H["Calculate max tokens available"]
        I["Apply sliding window with doc_stride"]
        J["Create multiple features per example"]
    end
    
    C --> H
    H --> I
    I --> J
    J --> E
```

The conversion pipeline handles several complexities:

1. **Document Chunking**: Long contexts are split into overlapping chunks using a sliding window approach with `doc_stride` parameter to ensure all parts of the document can be processed despite length limitations.

2. **Token Mapping**: The system maintains mappings between original word tokens and WordPiece tokens to reconstruct answers.

3. **Max Context Tracking**: For tokens that appear in multiple chunks, a "max context" score determines which chunk is most relevant for that token.

4. **Label Adjustment**: For training, answer span positions are adjusted to account for the addition of question tokens and special tokens.

Sources: [run_squad.py:227-307](), [run_squad.py:308-474](), [run_squad.py:513-547]()

## 4. QA Model Architecture

BERT's question answering architecture adds a simple span prediction layer on top of the pre-trained model:

```mermaid
flowchart TD
    A["Input IDs"] --> C["BERT Model"]
    B["Segment IDs"] --> C
    D["Input Mask"] --> C
    C --> E["Sequence Output<br>(Final Hidden States)"]
    E --> F["Span Prediction Layer<br>(Linear Layer)"]
    F --> G1["Start Position Logits"]
    F --> G2["End Position Logits"]
    
    subgraph "QA Head Details"
        F
        G1
        G2
    end
```

Key components:

1. **BERT Encoder**: The standard BERT model that produces contextual token representations.

2. **Span Prediction Layer**: A simple linear layer with output dimension of 2 (for start and end position) applied to each token position in the final hidden states.

3. **Output Processing**: The model outputs two sets of logits:
   - Start position logits indicating the likelihood of each token being the start of an answer
   - End position logits indicating the likelihood of each token being the end of an answer

This minimalist design is notable for its simplicity compared to more complex QA architectures, yet achieves superior performance due to BERT's contextual understanding.

Sources: [run_squad.py:550-587](), [README.md:500-510]()

## 5. Training Process

### 5.1 Training Data Preparation

For training, the system:
1. Reads SQuAD examples from the training file
2. Converts examples to input features, applying document stride for long contexts
3. Writes features to TFRecord files for efficient training

### 5.2 Loss Function and Optimization

The model computes two losses:
1. **Start position loss**: Cross-entropy loss between predicted start logits and the true start position
2. **End position loss**: Cross-entropy loss between predicted end logits and the true end position

The total loss is the average of these two losses:

```
total_loss = (start_loss + end_loss) / 2.0
```

The optimization uses the BERT standard Adam Weight Decay Optimizer with linear learning rate warmup and decay.

### 5.3 Key Hyperparameters

| Parameter | Default/Recommended | Description |
|-----------|---------------------|-------------|
| max_seq_length | 384 | Maximum total input sequence length |
| doc_stride | 128 | Stride between chunks when splitting long documents |
| max_query_length | 64 | Maximum number of tokens for the question |
| train_batch_size | 12 (GPU), 24 (TPU) | Batch size during training |
| learning_rate | 3e-5 | Initial learning rate for Adam |
| num_train_epochs | 2.0 | Number of training epochs |
| warmup_proportion | 0.1 | Proportion of training steps for learning rate warmup |

Sources: [run_squad.py:636-683](), [run_squad.py:1157-1215](), [README.md:526-541](), [README.md:563-579]()

## 6. Prediction and Post-processing

The prediction pipeline involves several sophisticated steps:

```mermaid
flowchart TD
    A["Model Prediction<br>(Start/End Logits)"] --> B["Get n-best start/end indices"]
    B --> C["Generate all valid start/end combinations"]
    C --> D["Filter invalid spans<br>(length, position, etc.)"]
    D --> E["Extract text for each span"]
    E --> F["Post-process extracted text"]
    F --> G["Calculate confidence scores"]
    
    subgraph "SQuAD 2.0 Handling"
        H["Evaluate null answer score"]
        I["Compare with threshold"]
        J["Determine if question is answerable"]
    end
    
    G --> H
    H --> I
    I --> J
```

### 6.1 Core Prediction Process

1. The model generates start and end logits for each token position
2. The system identifies the n-best start and end indices
3. For each valid start-end combination:
   - Extract the corresponding token span
   - Convert WordPiece tokens back to normal text
   - Apply text normalization and alignment
4. Rank predictions by the sum of start and end logits
5. Return the highest-scoring span as the answer

### 6.2 SQuAD 2.0 Handling

For SQuAD 2.0, the system:
1. Calculates a special score for the "no answer" case
2. Compares this score with the best answer span score
3. If the null score exceeds the best span score by a threshold, predicts "no answer"
4. The threshold (`null_score_diff_threshold`) can be tuned on the development set

### 6.3 Answer Text Extraction

The system employs a complex alignment algorithm to:
1. Project predicted token spans back to the original text
2. Handle WordPiece tokenization artifacts
3. Produce clean, readable answers

Sources: [run_squad.py:741-925](), [run_squad.py:927-1020](), [README.md:627-644]()

## 7. Performance and Benchmarks

BERT achieves impressive results on SQuAD benchmarks:

### 7.1 SQuAD v1.1

| Model | Test EM (Exact Match) | Test F1 |
|-------|------------------------|---------|
| BERT-Base | 80.8% | 88.5% |
| BERT-Large | 84.1% | 90.9% |
| BERT-Large (single model) | 85.1% | 91.8% |
| BERT-Large (ensemble) | 87.4% | 93.2% |

### 7.2 SQuAD v2.0

BERT-based systems achieved state-of-the-art results on SQuAD 2.0 as well, with the key innovation being the ability to determine when questions are unanswerable.

### 7.3 Hardware Considerations

- BERT-Base can be fine-tuned on a single GPU with 12-16GB RAM
- BERT-Large fine-tuning typically requires a TPU or multi-GPU setup
- For optimal performance with limited resources, consider using smaller batch sizes and sequence lengths

Sources: [README.md:192-202](), [README.md:526-558](), [README.md:563-587]()

## 8. Running Question Answering Tasks

### 8.1 Basic Usage

To fine-tune BERT for SQuAD v1.1, use the following command:

```bash
python run_squad.py \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --do_train=True \
  --train_file=$SQUAD_DIR/train-v1.1.json \
  --do_predict=True \
  --predict_file=$SQUAD_DIR/dev-v1.1.json \
  --train_batch_size=12 \
  --learning_rate=3e-5 \
  --num_train_epochs=2.0 \
  --max_seq_length=384 \
  --doc_stride=128 \
  --output_dir=/tmp/squad_base/
```

### 8.2 SQuAD 2.0 Usage

For SQuAD 2.0, add the `--version_2_with_negative=True` flag and run a threshold optimization step after prediction:

```bash
python $SQUAD_DIR/evaluate-v2.0.py $SQUAD_DIR/dev-v2.0.json \
./squad/predictions.json --na-prob-file ./squad/null_odds.json
```

Then run prediction again with the optimized threshold:

```bash
python run_squad.py \
  # ... same arguments as before ... \
  --version_2_with_negative=True \
  --null_score_diff_threshold=$THRESH
```

Sources: [README.md:526-558](), [README.md:595-664]()

## 9. Conclusion

BERT's approach to question answering represents a major advancement in extractive QA systems. By leveraging the rich contextual understanding of the pre-trained model, BERT achieves remarkable performance with minimal task-specific architectural changes. The implementation in the `run_squad.py` script provides a complete pipeline from data processing to model training and prediction, supporting both SQuAD v1.1 and the more challenging SQuAD v2.0 with unanswerable questions.

This exemplifies BERT's ability to adapt to complex NLP tasks with limited task-specific engineering, highlighting the power of transfer learning from pre-trained language models.

---

# Page: Using BERT with TensorFlow Hub

# Using BERT with TensorFlow Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_classifier_with_tfhub.py](run_classifier_with_tfhub.py)

</details>



## Purpose and Scope

This page explains how to use pre-trained BERT models from TensorFlow Hub for fine-tuning on downstream classification tasks. This approach offers a convenient way to access BERT models without having to download and manage checkpoints manually. For general fine-tuning information, see [Fine-tuning BERT](#4), and for specific classification tasks using downloaded checkpoints, see [Classification Tasks](#4.1).

## Introduction to BERT with TensorFlow Hub

TensorFlow Hub (TF-Hub) is a repository of pre-trained machine learning models that can be reused with minimal code changes. BERT models in TF-Hub are packaged as modules that contain pre-trained weights, vocabulary files, and configuration information. Using BERT from TF-Hub simplifies the fine-tuning process by abstracting away model loading and checkpoint management.

```mermaid
flowchart LR
    A["Raw Text Data"] --> B["TF-Hub BERT Module"]
    B --> C["Fine-tuning Process"]
    C --> D["Task-Specific Model"]
    
    subgraph "TF-Hub BERT Module"
        E["Pre-trained Weights"]
        F["Tokenization Info"]
        G["Model Configuration"]
    end
```

Sources: [run_classifier_with_tfhub.py:42-51](). [run_classifier_with_tfhub.py:146-155]()

## BERT Modules in TensorFlow Hub

BERT modules on TF-Hub expose several signatures for different use cases:

| Signature | Description | Usage |
|-----------|-------------|-------|
| `"tokens"` | Processes tokenized text inputs | Main interface for model fine-tuning |
| `"tokenization_info"` | Provides vocabulary file path and casing information | Used to create a tokenizer |

Each BERT module includes:
1. The pre-trained BERT model weights
2. The vocabulary file used during pre-training
3. Configuration about casing (lowercase vs. case-sensitive)

Sources: [run_classifier_with_tfhub.py:42-51](). [run_classifier_with_tfhub.py:146-155]()

## Workflow for Fine-tuning BERT from TF-Hub

The process of fine-tuning a BERT model from TF-Hub involves the following steps:

```mermaid
flowchart TD
    A["Specify TF-Hub Module URL"] --> B["Create Tokenizer from Module"]
    B --> C["Prepare Training Data"]
    C --> D["Build Model with TF-Hub Module"]
    D --> E["Fine-tune Model"]
    E --> F["Evaluate and Predict"]
    
    subgraph "Key Functions"
        B1["create_tokenizer_from_hub_module()"]
        D1["create_model()"]
        D2["model_fn_builder()"]
    end
    
    B -.-> B1
    D -.-> D1
    D -.-> D2
```

Sources: [run_classifier_with_tfhub.py:146-155](). [run_classifier_with_tfhub.py:37-84](). [run_classifier_with_tfhub.py:87-143]()

## Key Components for TF-Hub Integration

### Creating a Tokenizer from a TF-Hub Module

The `create_tokenizer_from_hub_module` function extracts tokenization information directly from the TF-Hub module:

```mermaid
flowchart LR
    A["TF-Hub BERT Module"] --> B["tokenization_info Signature"]
    B --> C["Extract vocab_file Path"]
    B --> D["Extract do_lower_case Flag"]
    C --> E["FullTokenizer"]
    D --> E
    E --> F["Ready-to-use Tokenizer"]
```

The function creates a TensorFlow session to query the module for its vocabulary file path and casing information, then initializes a `FullTokenizer` with these parameters.

Sources: [run_classifier_with_tfhub.py:146-155]()

### Creating a Classification Model with TF-Hub BERT

The `create_model` function handles the integration with the TF-Hub module:

```mermaid
flowchart TD
    A["Input Tensors<br>(input_ids, input_mask, segment_ids)"] --> B["TF-Hub BERT Module"]
    B --> C["BERT Outputs<br>(as_dict=True)"]
    C --> D["pooled_output"]
    D --> E["Classification Layer<br>(Dense + Softmax)"]
    E --> F["Predictions"]
    
    subgraph "Loss Calculation"
        G["Cross-entropy Loss"]
    end
    
    E --> G
```

Key aspects of model creation:
- The BERT module is loaded with `hub.Module()` and made trainable
- Inputs are provided as a dictionary to the module's "tokens" signature
- The pooled output (representing the [CLS] token) is used for classification
- A simple classification head (linear layer + softmax) is added on top

Sources: [run_classifier_with_tfhub.py:37-84]()

## Implementation Details

### Model Function Builder

The `model_fn_builder` creates a model function compatible with TensorFlow's Estimator API:

```mermaid
flowchart TD
    A["model_fn_builder()"] --> B["model_fn()"]
    B --> C{"Mode?"}
    C -->|"TRAIN"| D["Create Training Spec"]
    C -->|"EVAL"| E["Create Evaluation Spec"]
    C -->|"PREDICT"| F["Create Prediction Spec"]
    
    D --> G["TPUEstimatorSpec"]
    E --> G
    F --> G
```

This function handles:
- Different execution modes (training, evaluation, prediction)
- Loss calculation
- Metrics computation for evaluation
- Optimization setup during training

Sources: [run_classifier_with_tfhub.py:87-143]()

### Fine-tuning Process

The main function orchestrates the fine-tuning workflow:

1. Loads and processes data for the specified task (COLA, MNLI, MRPC)
2. Creates a tokenizer from the TF-Hub module
3. Sets up TPU configuration if required
4. Builds the model function with the TF-Hub module handle
5. Creates a TPUEstimator with the model function
6. Runs training, evaluation, and prediction as requested

Sources: [run_classifier_with_tfhub.py:158-306]()

## Using the TF-Hub Fine-tuning Script

### Required Arguments

The script requires several command-line arguments:

| Argument | Description |
|----------|-------------|
| `--bert_hub_module_handle` | URL or path to the BERT TF-Hub module |
| `--data_dir` | Directory containing task data |
| `--task_name` | Name of the task (cola, mnli, mrpc) |
| `--output_dir` | Directory to save model outputs |

Sources: [run_classifier_with_tfhub.py:32-34](). [run_classifier_with_tfhub.py:310-313]()

### Data Flow Architecture

The data flow during fine-tuning with a TF-Hub BERT module is illustrated below:

```mermaid
flowchart LR
    A["Task Examples"] --> B["Feature Conversion"]
    B --> C["TF Records / Input Pipeline"]
    C --> D["Estimator Input Function"]
    D --> E["TPUEstimator"]
    
    subgraph "TF-Hub BERT Integration"
        F["TF-Hub Module"]
        G["Tokenizer from Module"]
        H["Model Function with Module"]
    end
    
    G --> B
    F --> H
    H --> E
```

Sources: [run_classifier_with_tfhub.py:226-238](). [run_classifier_with_tfhub.py:240-272]()

## Comparison with Standard BERT Fine-tuning

Using BERT from TF-Hub differs from the standard approach in several ways:

| Aspect | Standard BERT | TF-Hub BERT |
|--------|---------------|-------------|
| Model Loading | Loads from checkpoint files | Loads from TF-Hub module |
| Tokenizer Setup | Requires separate vocab file | Extracts vocab from module |
| Architecture | Explicitly defined in code | Encapsulated in module |
| Model Code | Requires full BERT implementation | Reuses module implementation |

Sources: [run_classifier_with_tfhub.py:37-84](). [run_classifier_with_tfhub.py:146-155]()

## Example TF-Hub Modules

Some example BERT modules available on TensorFlow Hub:

| Module | Description |
|--------|-------------|
| `https://tfhub.dev/google/bert_uncased_L-12_H-768_A-12/1` | BERT Base Uncased |
| `https://tfhub.dev/google/bert_cased_L-12_H-768_A-12/1` | BERT Base Cased |
| `https://tfhub.dev/google/bert_uncased_L-24_H-1024_A-16/1` | BERT Large Uncased |
| `https://tfhub.dev/google/bert_cased_L-24_H-1024_A-16/1` | BERT Large Cased |
| `https://tfhub.dev/google/bert_multi_cased_L-12_H-768_A-12/1` | Multilingual BERT |

For multilingual BERT models, see [Multilingual BERT Models](#7).

## Technical Considerations

- The integration only uses the BERT module for the encoder portion; the classification head is still defined in the script
- Pre-trained weights can be updated during fine-tuning by setting `trainable=True` in the module initialization
- Only training for classification tasks is supported in this implementation
- When specifying module handles, ensure you use the correct version number

Sources: [run_classifier_with_tfhub.py:42-43](). [run_classifier_with_tfhub.py:161-165]()

---

# Page: Feature Extraction

# Feature Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [extract_features.py](extract_features.py)

</details>



## Purpose and Scope

This document details how to extract contextual token embeddings from pre-trained BERT models. Feature extraction provides a way to generate rich, context-aware token representations without fine-tuning the entire model, which is useful for downstream applications where:
- You want to use BERT as a feature generator rather than fine-tuning
- You have memory constraints that prevent full model fine-tuning
- You need fixed representations for tokens in context

For information about fine-tuning BERT for specific tasks, see [Fine-tuning BERT](#4).

Sources: [README.md:731-763](), [extract_features.py:15-16]()

## Overview of Feature Extraction

Feature extraction is an important usage workflow in the BERT system that allows you to leverage the power of BERT's contextual representations without task-specific fine-tuning.

```mermaid
flowchart LR
    A["Raw Text"] --> B["Tokenization"]
    B --> C["Convert to Features"]
    C --> D["BERT Model"]
    D --> E["Extract Hidden Layers"]
    E --> F["Output JSON"]
    
    subgraph "extract_features.py"
        B
        C
        D
        E
        F
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

When running feature extraction, BERT processes the input text through its transformer encoder stack and outputs vector representations from specified layers. Unlike fine-tuning, where the model parameters are updated for a specific task, feature extraction simply uses the pre-trained model as-is to generate representations.

Sources: [README.md:731-740](), [extract_features.py:147-207]()

## Using the Feature Extraction Script

The primary tool for feature extraction is the `extract_features.py` script, which processes text input and produces token-level embeddings from the specified BERT model layers.

### Basic Usage

```
python extract_features.py \
  --input_file=/path/to/input.txt \
  --output_file=/path/to/output.jsonl \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --layers=-1,-2,-3,-4 \
  --max_seq_length=128 \
  --batch_size=8
```

This command extracts features from the last four layers of the BERT model for each token in the input text.

Sources: [README.md:739-757](), [extract_features.py:343-411]()

### Input Format

The input file should contain one sentence or sentence pair per line. For sentence pairs (such as for question answering or entailment tasks), separate the sentences with the `|||` delimiter:

```
Who was Jim Henson ? ||| Jim Henson was a puppeteer
```

For single sentences, simply place one per line without any delimiter.

Sources: [README.md:743-746](), [extract_features.py:319-340]()

## Feature Extraction Process

The feature extraction process involves several steps, from text input to obtaining the final embeddings.

```mermaid
flowchart TD
    A["Input Text"] --> B["read_examples()"]
    B --> C["InputExample Objects"]
    C --> D["convert_examples_to_features()"]
    D --> E["InputFeatures Objects"]
    E --> F["input_fn_builder()"]
    F --> G["TensorFlow Dataset"]
    G --> H["model_fn_builder()"]
    H --> I["BertModel"]
    I --> J["get_all_encoder_layers()"]
    J --> K["Selected Layer Outputs"]
    K --> L["JSON Output"]
    
    subgraph "Data Processing"
        B
        C
        D
        E
    end
    
    subgraph "Model Inference"
        F
        G
        H
        I
        J
        K
    end
    
    subgraph "Output Generation"
        L
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style G fill:#f9f9f9,stroke:#333
    style H fill:#f9f9f9,stroke:#333
    style I fill:#f9f9f9,stroke:#333
    style J fill:#f9f9f9,stroke:#333
    style K fill:#f9f9f9,stroke:#333
    style L fill:#f9f9f9,stroke:#333
```

### 1. Input Processing

The script first reads the input text using `read_examples()` to create `InputExample` objects, which contain:
- A unique ID
- Text A (first sentence)
- Text B (optional second sentence)

```python
class InputExample(object):
  def __init__(self, unique_id, text_a, text_b):
    self.unique_id = unique_id
    self.text_a = text_a
    self.text_b = text_b
```

Sources: [extract_features.py:81-86](), [extract_features.py:319-340]()

### 2. Feature Conversion

The `convert_examples_to_features()` function transforms the examples into BERT-compatible features:
- Tokenizes text using the BERT tokenizer
- Adds special tokens ([CLS], [SEP])
- Truncates sequences to fit maximum length
- Generates input_ids, input_mask, and input_type_ids

```python
class InputFeatures(object):
  def __init__(self, unique_id, tokens, input_ids, input_mask, input_type_ids):
    self.unique_id = unique_id
    self.tokens = tokens
    self.input_ids = input_ids
    self.input_mask = input_mask
    self.input_type_ids = input_type_ids
```

Sources: [extract_features.py:89-97](), [extract_features.py:210-299]()

### 3. Model Inference

The script then:
- Builds a TensorFlow input function using `input_fn_builder()`
- Creates a BERT model using `model_fn_builder()`
- Runs inference to get hidden layer activations
- Extracts the specified layers (by default, the last 4 layers)

Sources: [extract_features.py:100-145](), [extract_features.py:147-207]()

### 4. Output Generation

Finally, the script formats the results into a JSON structure and writes to the output file.

Sources: [extract_features.py:387-410]()

## Output Structure

The output is a JSONL file (one JSON object per line) with the following structure:

```mermaid
classDiagram
    class OutputJSON {
        int linex_index
        Feature[] features
    }
    
    class Feature {
        string token
        Layer[] layers
    }
    
    class Layer {
        int index
        float[] values
    }
    
    OutputJSON "1" --> "*" Feature
    Feature "1" --> "*" Layer
```

Each line in the output file corresponds to one input line and contains:
- A `linex_index` (the unique ID of the input)
- A `features` array with entries for each token in the input

For each token, the output includes:
- The token text
- An array of layer data, each containing:
  - The layer index
  - An array of embedding values (the vector representation)

Here's an example of the output format:

```json
{
  "linex_index": 0,
  "features": [
    {
      "token": "[CLS]",
      "layers": [
        {"index": -1, "values": [0.123, 0.456, ...]},
        {"index": -2, "values": [0.234, 0.567, ...]}
      ]
    },
    {
      "token": "who",
      "layers": [
        {"index": -1, "values": [0.345, 0.678, ...]},
        {"index": -2, "values": [0.456, 0.789, ...]}
      ]
    }
    // ... and so on for each token
  ]
}
```

Sources: [extract_features.py:386-410](), [README.md:760-766]()

## Important Parameters

The `extract_features.py` script accepts several parameters to customize the feature extraction process:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--input_file` | Path to input text file | (Required) |
| `--output_file` | Path to output JSON file | (Required) |
| `--layers` | Comma-separated list of layer indices to extract | `-1,-2,-3,-4` |
| `--max_seq_length` | Maximum sequence length | `128` |
| `--batch_size` | Batch size for predictions | `32` |
| `--vocab_file` | Path to BERT vocabulary file | (Required) |
| `--bert_config_file` | Path to BERT config file | (Required) |
| `--init_checkpoint` | Path to BERT model checkpoint | (Required) |
| `--do_lower_case` | Whether to lowercase input text | `True` |

The `--layers` parameter is particularly important as it determines which transformer layers are extracted. Layer indices are relative to the output end, with `-1` referring to the final hidden layer of the transformer.

Sources: [extract_features.py:30-78](), [README.md:754-757]()

## Practical Considerations

### Memory Usage

The output JSON files can be quite large, especially when extracting from multiple layers. By default, the output is about 15KB per input token. For long sequences or large datasets, carefully consider storage requirements.

### Alignment with Original Text

If you need to maintain alignment between original and tokenized words (for projecting labels), you should implement token mapping as shown in the Tokenization section of the README.

### Typical Use Cases

Common applications for BERT feature extraction include:
1. Creating input features for custom models
2. Analyzing token representations for linguistic research
3. Building visualization tools for contextual embeddings
4. Dimension reduction and clustering of word representations

Sources: [README.md:764-770](), [README.md:779-868]()

## Example Applications

Here are some ways BERT feature extraction can be used in downstream applications:

```mermaid
flowchart LR
    A["BERT Feature Extraction"] --> B["Word Sense Disambiguation"]
    A --> C["Named Entity Recognition"]
    A --> D["Text Clustering"]
    A --> E["Semantic Search"]
    A --> F["Custom NLP Pipelines"]
    
    B --> B1["Use embeddings to identify\nmeaning in context"]
    C --> C1["Use token embeddings as\nfeatures for NER models"]
    D --> D1["Cluster documents using\n[CLS] token embeddings"]
    E --> E1["Create semantic indexes\nfrom token embeddings"]
    F --> F1["Integrate with other\nNLP components"]
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
    style B1 fill:#f9f9f9,stroke:#333
    style C1 fill:#f9f9f9,stroke:#333
    style D1 fill:#f9f9f9,stroke:#333
    style E1 fill:#f9f9f9,stroke:#333
    style F1 fill:#f9f9f9,stroke:#333
```

Sources: [README.md:731-740]()

## Conclusion

Feature extraction is a powerful way to leverage BERT's pre-trained representations without task-specific fine-tuning. It provides a flexible middle ground between using static word embeddings (like Word2Vec or GloVe) and full model fine-tuning, allowing you to benefit from BERT's contextual awareness while maintaining computational efficiency.

Sources: [README.md:731-740](), [extract_features.py:15-16]()

---

# Page: Pre-training BERT

# Pre-training BERT

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [run_pretraining.py](run_pretraining.py)

</details>



This document provides a comprehensive guide to pre-training BERT (Bidirectional Encoder Representations from Transformers) models. It covers the pre-training process, data preparation, implementation details, and best practices. For information about fine-tuning a pre-trained BERT model, see [Fine-tuning BERT](#4).

## 1. Introduction to Pre-training BERT

Pre-training is the first stage in BERT's two-stage approach. This phase trains the model on unlabeled text to learn general language representations before fine-tuning on specific downstream tasks. Pre-training is computationally expensive but only needs to be performed once for each language, after which the model can be fine-tuned for various tasks with minimal computational resources.

BERT uses an unsupervised pre-training approach with two objectives:
1. Masked Language Modeling (MLM)
2. Next Sentence Prediction (NSP)

```mermaid
flowchart LR
    A["Raw Text Corpus"] --> B["Create Pre-training Data"]
    B --> C["Pre-training"]
    C --> D["Pre-trained BERT Model"]
    D --> E1["Fine-tune for Classification"]
    D --> E2["Fine-tune for Question Answering"]
    D --> E3["Extract Features"]
    
    subgraph "Pre-training Phase"
        B
        C
    end
    
    subgraph "Fine-tuning Phase"
        E1
        E2
        E3
    end
```

**Diagram: BERT Two-Stage Workflow**

Sources: [README.md:289-307]()

## 2. Pre-training Tasks

BERT is pre-trained on two unsupervised tasks simultaneously to develop bidirectional language understanding.

### 2.1 Masked Language Modeling (MLM)

In MLM, approximately 15% of tokens in the input sequence are masked, and the model is trained to predict these masked tokens based on their context. This approach forces the model to develop bidirectional representations.

```mermaid
flowchart LR
    A["Input Text"] --> B["Tokenizer"]
    B --> C["Mask 15% of Tokens"]
    C --> D["BERT Model"]
    D --> E["Predict Masked Tokens"]
    
    subgraph "Example"
        F["Input: the man went to the [MASK] . he bought a [MASK] of milk."]
        G["Predict: [MASK1] = store; [MASK2] = gallon"]
    end
```

**Diagram: Masked Language Modeling Process**

Sources: [README.md:258-266](), [run_pretraining.py:240-282]()

### 2.2 Next Sentence Prediction (NSP)

For NSP, the model is trained on pairs of sentences and learns to predict whether the second sentence follows the first in the original text or is randomly sampled. This task helps the model understand relationships between sentences.

```mermaid
flowchart LR
    A["Sentence Pairs"] --> B["BERT Model"]
    B --> C["Predict Relationship"]
    C --> D1["IsNextSentence"]
    C --> D2["NotNextSentence"]
    
    subgraph "Example: IsNextSentence"
        E1["Sentence A: the man went to the store ."]
        E2["Sentence B: he bought a gallon of milk ."]
    end
    
    subgraph "Example: NotNextSentence"
        F1["Sentence A: the man went to the store ."]
        F2["Sentence B: penguins are flightless ."]
    end
```

**Diagram: Next Sentence Prediction Process**

Sources: [README.md:268-283](), [run_pretraining.py:285-305]()

## 3. Pre-training Data Preparation

Creating quality pre-training data is crucial for effective BERT models. The `create_pretraining_data.py` script handles this process.

### 3.1 Input Data Format

The input for pre-training should be a plain text file with:
- One sentence per line
- Document boundaries marked by empty lines
- High-quality text, ideally with proper sentence segmentation

### 3.2 Data Generation Process

```mermaid
flowchart TD
    A["Plain Text Corpus"] --> B["Sentence Segmentation"]
    B --> C["create_pretraining_data.py"]
    C --> D["TFRecord Files"]
    D --> E["run_pretraining.py"]
    
    subgraph "Data Creation Parameters"
        F["max_seq_length"]
        G["masked_lm_prob"]
        H["max_predictions_per_seq"]
        I["random_seed"]
        J["dupe_factor"]
    end
    
    F --> C
    G --> C
    H --> C
    I --> C
    J --> C
```

**Diagram: Pre-training Data Generation Workflow**

Sources: [README.md:884-918]()

The data generation process involves:
1. Sentence segmentation using an NLP toolkit like spaCy
2. Creating sequence pairs with the specified maximum length
3. Applying token masking for the MLM task
4. Creating sentence pairs for the NSP task
5. Serializing the examples into TFRecord format

The key parameters for data generation include:

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| max_seq_length | Maximum length of input sequences | 128-512 |
| masked_lm_prob | Fraction of tokens to mask | 0.15 |
| max_predictions_per_seq | Maximum predictions per sequence | ~0.15 × max_seq_length |
| dupe_factor | Number of times to duplicate the input data with different masks | 5-10 |
| random_seed | Seed for reproducibility | Any integer |

Sources: [README.md:902-917]()

## 4. Pre-training Implementation

The pre-training process is implemented in `run_pretraining.py`. This script sets up the BERT model and training pipeline for both the MLM and NSP tasks.

### 4.1 Model Architecture

```mermaid
flowchart TD
    A["Input Sequences"] --> B["BERT Model"]
    B --> C1["MLM Head"]
    B --> C2["NSP Head"]
    C1 --> D1["Masked Token Predictions"]
    C2 --> D2["Next Sentence Predictions"]
    
    subgraph "BERT Core"
        E1["Embedding Layer"]
        E2["Transformer Encoder Stack"]
        E1 --> E2
    end
    
    subgraph "MLM Components"
        F1["get_masked_lm_output()"]
        F2["gather_indexes()"]
        F3["Transform Layer"]
        F4["Output Layer"]
    end
    
    subgraph "NSP Components"
        G1["get_next_sentence_output()"]
        G2["Pooled Output"]
        G3["Classification Layer"]
    end
```

**Diagram: BERT Pre-training Architecture**

Sources: [run_pretraining.py:109-237](), [run_pretraining.py:240-282](), [run_pretraining.py:285-305]()

### 4.2 Training Process

The pre-training process follows these steps:

1. Parse input TFRecord files containing pre-processed examples
2. Create the model and optimizer
3. Train the model to predict masked tokens and next sentences
4. Evaluate the model's performance
5. Save checkpoints for later fine-tuning

Key components of the implementation include:

| Component | Function | Purpose |
|-----------|----------|---------|
| model_fn_builder | [run_pretraining.py:109-237]() | Creates the model function for TPUEstimator |
| get_masked_lm_output | [run_pretraining.py:240-282]() | Implements the MLM task |
| get_next_sentence_output | [run_pretraining.py:285-305]() | Implements the NSP task |
| input_fn_builder | [run_pretraining.py:324-388]() | Creates input pipeline for training data |

Sources: [run_pretraining.py:406-486]()

### 4.3 Training Configuration

The pre-training script supports numerous configuration options:

```mermaid
flowchart LR
    A["run_pretraining.py"] --> B["Required Parameters"]
    A --> C["Optional Parameters"]
    
    subgraph "Required Parameters"
        B1["bert_config_file"]
        B2["input_file"]
        B3["output_dir"]
    end
    
    subgraph "Optional Parameters"
        C1["init_checkpoint"]
        C2["max_seq_length"]
        C3["learning_rate"]
        C4["num_train_steps"]
        C5["num_warmup_steps"]
        C6["train_batch_size"]
    end
```

**Diagram: Pre-training Configuration Parameters**

Sources: [run_pretraining.py:30-106]()

Example training command:

```bash
python run_pretraining.py \
  --input_file=/tmp/tf_examples.tfrecord \
  --output_dir=/tmp/pretraining_output \
  --do_train=True \
  --do_eval=True \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --train_batch_size=32 \
  --max_seq_length=128 \
  --max_predictions_per_seq=20 \
  --num_train_steps=1000000 \
  --num_warmup_steps=10000 \
  --learning_rate=1e-4
```

Sources: [README.md:928-942]()

## 5. Hardware Requirements and Performance

Pre-training BERT is computationally intensive. The original BERT models were trained on multiple TPUs for several days.

### 5.1 Computational Requirements

| Model | Size | Parameters | Training Time | Hardware |
|-------|------|------------|--------------|----------|
| BERT-Base | 12-layer, 768-hidden, 12-heads | 110M | ~4 days | 4-16 Cloud TPUs |
| BERT-Large | 24-layer, 1024-hidden, 16-heads | 340M | ~4 days | 16 Cloud TPUs |

Sources: [README.md:291-295]()

### 5.2 Optimization Strategies

To optimize pre-training performance and resource usage:

1. **Two-phase training**: Train with shorter sequences (128 tokens) for most steps, then train with longer sequences (512 tokens) for fewer steps
2. **Use Cloud TPUs**: TPUs provide significant speedup over GPUs for BERT pre-training
3. **Batch size optimization**: Use the largest batch size that fits in memory
4. **Preemptible TPUs**: For cost savings, consider using preemptible Cloud TPUs
5. **Learning rate scheduling**: Use warmup steps followed by linear decay

Sources: [README.md:976-993]()

## 6. Tips and Best Practices

### 6.1 Pre-training Recommendations

1. **Data quality matters**: Use high-quality text corpora
2. **Domain-specific pre-training**: For specialized tasks, consider additional pre-training on domain-specific corpora
3. **Learning rate adjustment**: When starting from an existing checkpoint, use a smaller learning rate (e.g., 2e-5 instead of 1e-4)
4. **Vocabulary size**: If using a custom vocabulary, ensure you update the `vocab_size` in `bert_config.json`
5. **Sequence length strategy**: Train first on shorter sequences, then on longer sequences to learn positional embeddings efficiently

Sources: [README.md:962-986]()

### 6.2 Common Pre-training Datasets

While the original pre-training datasets aren't fully available, similar resources include:

| Dataset | Description | Size | Availability |
|---------|-------------|------|-------------|
| Wikipedia | Encyclopedia articles | ~3B words | Public dumps available |
| Project Gutenberg | Public domain books | ~200M words | Publicly available |
| Common Crawl | Web crawl data | Very large | Publicly available, requires filtering |

Sources: [README.md:996-1013]()

## 7. Conclusion

Pre-training BERT is a computationally intensive but crucial first step in creating powerful language models. While most users will leverage existing pre-trained models, understanding the pre-training process provides insights into BERT's capabilities and limitations.

For most applications, using existing pre-trained models and fine-tuning them for specific tasks is more practical than pre-training from scratch. For information about fine-tuning, see [Fine-tuning BERT](#4).

---

# Page: Creating Pre-training Data

# Creating Pre-training Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [create_pretraining_data.py](create_pretraining_data.py)

</details>



This document details the process of creating and formatting data for pre-training BERT models. It focuses on how to prepare text corpora and generate the specific format required for BERT's two pre-training tasks: Masked Language Modeling (MLM) and Next Sentence Prediction (NSP). For information about running the pre-training process, see [Pre-training BERT](#6).

## Input Data Requirements

BERT pre-training requires properly formatted text input files. The `create_pretraining_data.py` script processes these raw text files into TFRecord files that the pre-training scripts can consume.

### Input File Format

The input file should follow these formatting rules:

1. One sentence per line (these should be actual sentences, not arbitrary spans of text)
2. Blank lines between documents
3. Text should be pre-tokenized according to your language needs

```
This is the first sentence of document 1.
This is the second sentence of document 1.

This is the first sentence of document 2.
This is the second sentence of document 2.
This is the third sentence of document 2.
```

Document boundaries are important because the Next Sentence Prediction task should not span across different documents.

Sources: [create_pretraining_data.py:185-190]()

## Data Processing Pipeline

The creation of BERT pre-training data follows a multi-stage pipeline that transforms raw text into structured training examples.

### Pipeline Overview

```mermaid
flowchart LR
    A["Raw Text Files"] --> B["Tokenization"]
    B --> C["Document Segmentation"]
    C --> D["Create Training Instances"]
    D --> E1["Sentence Pair Formation"]
    D --> E2["Token Masking"]
    E1 --> F["TFRecord Creation"]
    E2 --> F
    F --> G["Output TFRecord Files"]
    
    subgraph "create_training_instances"
        C
        D
        E1
        E2
    end
    
    subgraph "write_instance_to_example_files"
        F
    end
```

Sources: [create_pretraining_data.py:179-220](), [create_pretraining_data.py:96-166]()

### Key Components

The data creation process involves several key components that work together to transform raw text into training data:

```mermaid
flowchart TD
    A["Input Files"] --> B["FullTokenizer"]
    B --> C["create_training_instances"]
    C --> D["create_instances_from_document"]
    D --> E["truncate_seq_pair"]
    D --> F["create_masked_lm_predictions"]
    F --> G["TrainingInstance"]
    E --> G
    G --> H["write_instance_to_example_files"]
    H --> I["TFRecord Output Files"]
```

Sources: [create_pretraining_data.py:68-93](), [create_pretraining_data.py:179-220](), [create_pretraining_data.py:223-335](), [create_pretraining_data.py:342-415](), [create_pretraining_data.py:96-166]()

## Pre-training Tasks

BERT uses two pre-training tasks for which the script generates appropriate training data:

### Masked Language Modeling (MLM)

In MLM, the script randomly masks tokens in the input, and the model must predict these masked tokens. The masking process follows these rules:

- Approximately 15% of tokens are selected for potential replacement (controlled by `masked_lm_prob`)
- Of these selected tokens:
  - 80% are replaced with the special token `[MASK]`
  - 10% are replaced with a random word from the vocabulary
  - 10% remain unchanged

This mixed approach prevents the model from knowing which tokens it needs to predict during fine-tuning (when `[MASK]` isn't used) and provides a more robust learning signal.

```mermaid
flowchart TD
    A["Input Tokens"] --> B["Select ~15% Tokens"]
    B --> C{"For Each Selected Token"}
    C -->|"80% of time"| D["Replace with [MASK]"]
    C -->|"10% of time"| E["Replace with Random Word"]
    C -->|"10% of time"| F["Keep Original Token"]
    D --> G["Create Training Instance"]
    E --> G
    F --> G
```

Sources: [create_pretraining_data.py:342-415]()

#### Whole Word Masking

The script supports an option called "Whole Word Masking." When enabled, entire words are masked instead of individual WordPiece tokens. This helps the model learn better word-level representations.

For example, with regular masking, "playing" might be tokenized as "play" and "##ing" and only one piece might be masked. With whole word masking, both pieces would be masked together.

Sources: [create_pretraining_data.py:350-363]()

### Next Sentence Prediction (NSP)

In NSP, the model must predict whether two sentences are consecutive in the original text. The script creates sentence pairs where:

- 50% of the time, sentence B is the actual next sentence (labeled as `is_random_next=False`)
- 50% of the time, sentence B is a random sentence from a different document (labeled as `is_random_next=True`)

This task helps the model understand the relationship between sentences, which is useful for many downstream tasks like question answering.

```mermaid
flowchart TD
    A["Document Sentences"] --> B{"Random Selection (50/50)"}
    B -->|"50% of time"| C["Take Actual Next Sentence"]
    B -->|"50% of time"| D["Select Random Sentence from Different Document"]
    C --> E["Create Sentence Pair with is_random_next=False"]
    D --> F["Create Sentence Pair with is_random_next=True"]
    E --> G["Add [CLS], [SEP] tokens and segment IDs"]
    F --> G
```

Sources: [create_pretraining_data.py:270-298]()

## Training Instance Structure

Each training instance created by the script represents a sentence pair with masked tokens for both pre-training tasks.

```mermaid
classDiagram
    class TrainingInstance {
        tokens
        segment_ids
        is_random_next
        masked_lm_positions
        masked_lm_labels
    }
```

Example of a training instance:
```
tokens: [CLS] this is a sample [MASK] . [SEP] the next [MASK] follows . [SEP]
segment_ids: 0 0 0 0 0 0 0 0 1 1 1 1 1 1
is_random_next: False
masked_lm_positions: 4 9
masked_lm_labels: sentence sentence
```

The tokens are a combination of the two sentences with special tokens:
- `[CLS]` at the beginning
- `[SEP]` after the first sentence and at the end of the second sentence
- Masked tokens for the MLM task

The segment IDs help the model distinguish between the first sentence (0) and the second sentence (1).

Sources: [create_pretraining_data.py:68-93](), [create_pretraining_data.py:304-320]()

## TFRecord Output Format

The script converts training instances into TensorFlow Example protos and writes them to TFRecord files. Each Example contains these features:

| Feature Name | Type | Description |
|--------------|------|-------------|
| `input_ids` | int64 | Token IDs with masked tokens |
| `input_mask` | int64 | Mask with 1 for real tokens and 0 for padding |
| `segment_ids` | int64 | 0 for first sentence, 1 for second sentence |
| `masked_lm_positions` | int64 | Positions of masked tokens |
| `masked_lm_ids` | int64 | Original token IDs at masked positions |
| `masked_lm_weights` | float | Weights for masked token predictions (1.0 for real predictions) |
| `next_sentence_labels` | int64 | 1 for random next sentence, 0 for actual next sentence |

Sources: [create_pretraining_data.py:132-139]()

## Configuration Parameters

The script provides several configurable parameters to control the data creation process:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `max_seq_length` | 128 | Maximum sequence length |
| `dupe_factor` | 10 | Number of times to duplicate input data with different masks |
| `short_seq_prob` | 0.1 | Probability of creating sequences shorter than max length |
| `masked_lm_prob` | 0.15 | Fraction of tokens to mask for the MLM task |
| `max_predictions_per_seq` | 20 | Maximum number of masked tokens per sequence |
| `random_seed` | 12345 | Random seed for reproducibility |
| `do_whole_word_mask` | False | Whether to mask entire words rather than individual tokens |

These parameters let you control how the data is processed and how much variety you want in your training examples.

Sources: [create_pretraining_data.py:30-65]()

## Usage

### Command Line Interface

```bash
python create_pretraining_data.py \
  --input_file=/path/to/input.txt \
  --output_file=/path/to/output.tfrecord \
  --vocab_file=/path/to/vocab.txt \
  --do_lower_case=True \
  --max_seq_length=128 \
  --max_predictions_per_seq=20 \
  --masked_lm_prob=0.15 \
  --random_seed=12345 \
  --dupe_factor=10
```

You can provide multiple input files by using comma-separated paths or wildcards:
```
--input_file=/path/to/corpus1.txt,/path/to/corpus2.txt
--input_file=/path/to/corpus*.txt
```

Similarly, you can output to multiple TFRecord files by providing comma-separated paths:
```
--output_file=/path/to/output1.tfrecord,/path/to/output2.tfrecord
```

Sources: [create_pretraining_data.py:436-469]()

## Tips for Large Datasets

When working with large text corpora for pre-training:

1. Break your corpus into multiple input files for better parallelization
2. Generate multiple output files to avoid very large individual files
3. Consider setting up a data pipeline with multiple workers running the script in parallel
4. Use a higher `dupe_factor` to create more diverse training examples from the same input text
5. Adjust `max_seq_length` based on your downstream task requirements

By following these steps, you can efficiently create pre-training data for BERT models, which can then be used with the pre-training script described in [Pre-training BERT](#6).

---

# Page: Optimization Techniques

# Optimization Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [optimization.py](optimization.py)
- [optimization_test.py](optimization_test.py)

</details>



This document describes the optimization techniques used in BERT training and fine-tuning. It focuses on the learning rate scheduling strategies, custom optimizers, and gradient manipulation methods implemented in the codebase. For information about creating pre-training data, see [Creating Pre-training Data](#6.1).

## Overview

The BERT model uses specialized optimization techniques to achieve effective and stable training. These techniques include a custom weight decay implementation, learning rate scheduling with warmup, and gradient clipping. The core optimization functionality is implemented in the `optimization.py` file.

```mermaid
flowchart TD
    A["Loss Function"] --> B["create_optimizer()"]
    B --> C["Learning Rate\nScheduling"]
    C --> D["AdamWeightDecayOptimizer"]
    D --> E["Gradient Clipping"]
    E --> F["Training Operation"]
    
    subgraph "Learning Rate Control"
        C --> C1["Linear Warmup"]
        C --> C2["Polynomial Decay"]
    end
    
    subgraph "Gradient Processing"
        E --> E1["tf.clip_by_global_norm"]
    end
    
    subgraph "Weight Update"
        D --> D1["Adam Update"]
        D --> D2["Weight Decay"]
    end
```

Sources: [optimization.py:25-84]()

## Learning Rate Scheduling

BERT implements a two-phase learning rate scheduling strategy: linear warmup followed by linear decay.

### Linear Warmup

During the initial training steps, the learning rate gradually increases from 0 to the specified initial learning rate. This "warmup" phase helps stabilize training by preventing large updates to the model when parameters are randomly initialized.

The warmup calculation:
```
warmup_percent_done = global_step / warmup_steps
warmup_learning_rate = init_lr * warmup_percent_done
```

### Linear Decay

After the warmup phase, the learning rate linearly decays from the initial value to 0 by the end of training. This gradual reduction in learning rate helps the model converge to a better optimum.

```mermaid
graph LR
    subgraph "Learning Rate Schedule"
        A["Initial Steps"] -->|"Linear Increase"| B["Peak Learning Rate"]
        B -->|"Linear Decay"| C["Final Steps"]
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
```

The implementation uses TensorFlow's polynomial decay with power=1.0 (making it linear):

```python
learning_rate = tf.train.polynomial_decay(
    learning_rate,
    global_step,
    num_train_steps,
    end_learning_rate=0.0,
    power=1.0,
    cycle=False)
```

Sources: [optimization.py:31-38](), [optimization.py:40-54]()

## AdamWeightDecayOptimizer

BERT uses a custom implementation of the Adam optimizer that includes weight decay. This is different from standard L2 regularization as implemented in most deep learning frameworks.

### Key Characteristics

1. **Correct Weight Decay**: Implements weight decay that doesn't interact with the Adam momentum parameters (m and v)
2. **Selective Application**: Allows excluding certain parameters (like biases and LayerNorm) from weight decay
3. **Configurable Parameters**: Offers standard Adam hyperparameters (beta_1, beta_2, epsilon)

```mermaid
flowchart TD
    A["Parameter Update Loop"] --> B{"For each parameter"}
    B --> C["Standard Adam Update\nCalculation"]
    C --> D{"Should apply\nweight decay?"}
    D -->|"Yes"| E["Add weight decay:\nupdate += decay_rate * param"]
    D -->|"No"| F["Skip weight decay"]
    E --> G["Apply learning rate\nand update parameter"]
    F --> G
    G --> H["Update momentum\nvariables (m, v)"]
    
    subgraph "Weight Decay Decision"
        I["Parameter name"] --> J{"In exclusion list?"}
        J -->|"Yes"| K["Don't apply\nweight decay"]
        J -->|"No"| L["Apply weight decay"]
        L --> M{"weight_decay_rate > 0?"}
        M -->|"Yes"| N["Use weight decay"]
        M -->|"No"| O["Skip weight decay"]
    end
```

Sources: [optimization.py:87-174]()

### Implementation Details

The AdamWeightDecayOptimizer maintains first and second moment estimates (m and v) for each parameter and applies the standard Adam update:

1. Update momentum parameters:
   ```
   next_m = beta_1 * m + (1 - beta_1) * grad
   next_v = beta_2 * v + (1 - beta_2) * grad^2
   ```

2. Calculate update direction:
   ```
   update = next_m / (sqrt(next_v) + epsilon)
   ```

3. Apply weight decay (if applicable):
   ```
   update += weight_decay_rate * param
   ```

4. Apply learning rate and update parameter:
   ```
   next_param = param - learning_rate * update
   ```

Weight decay is only applied to parameters whose names don't match patterns in `exclude_from_weight_decay`. By default, "LayerNorm", "layer_norm", and "bias" parameters are excluded.

Sources: [optimization.py:108-157](), [optimization.py:159-167]()

## Gradient Clipping

BERT applies gradient clipping to prevent exploding gradients. The implementation uses a global norm clipper with a threshold of 1.0:

```python
(grads, _) = tf.clip_by_global_norm(grads, clip_norm=1.0)
```

This means that if the global norm of the gradient vector exceeds 1.0, all gradients are scaled down proportionally to make the global norm equal to 1.0.

Sources: [optimization.py:70-74]()

## Practical Usage

The `create_optimizer` function integrates all these techniques into a single training operation. It:

1. Sets up the learning rate schedule with warmup and decay
2. Creates the AdamWeightDecayOptimizer
3. Applies gradient clipping
4. Creates and returns the training operation

Default hyperparameters:
- Weight decay rate: 0.01
- Beta_1: 0.9
- Beta_2: 0.999
- Epsilon: 1e-6

```mermaid
graph TD
    A["create_optimizer()"] --> B["Set initial\nlearning rate"]
    B --> C["Configure learning\nrate schedule"]
    C --> D["Create\nAdamWeightDecayOptimizer"]
    D --> E["Apply TPU optimization\nif needed"]
    E --> F["Compute gradients"]
    F --> G["Apply gradient\nclipping"]
    G --> H["Apply gradients\nto parameters"]
    H --> I["Update global step"]
    I --> J["Return train_op"]
```

Sources: [optimization.py:25-84]()

## Recommendations for Fine-tuning

When fine-tuning BERT models for downstream tasks, the following optimization settings are recommended:

1. Use AdamWeightDecayOptimizer as implemented in `optimization.py`
2. Include a warmup phase (typically 10% of training steps)
3. Apply learning rate decay
4. Maintain the default hyperparameters (weight decay rate, betas, epsilon)
5. Keep gradient clipping with clip_norm=1.0

The comment in the code specifically notes:

> "It is recommended that you use this optimizer for fine tuning, since this is how the model was trained (note that the Adam m/v variables are NOT loaded from init_checkpoint.)"

Sources: [optimization.py:56-65]()

## Example Usage

To create an optimizer for BERT training or fine-tuning:

```python
train_op = optimization.create_optimizer(
    loss=loss,
    init_lr=2e-5,             # Initial learning rate
    num_train_steps=10000,    # Total number of training steps
    num_warmup_steps=1000,    # Number of warmup steps (e.g., 10% of total)
    use_tpu=False             # Whether to use TPU
)
```

This creates a complete training operation that can be run in a TensorFlow session to update model weights.

Sources: [optimization.py:25-26](), [optimization_test.py:36-37]()

---

# Page: Multilingual BERT Models

# Multilingual BERT Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multilingual.md](multilingual.md)

</details>



## Purpose and Scope

This document describes the multilingual BERT models available in the BERT repository, their capabilities, and how to use them for multilingual NLP tasks. It covers model variants, supported languages, tokenization details, fine-tuning processes, and performance characteristics. For information about general BERT architecture and functionality, see [BERT Overview](#1).

## Available Multilingual Models

BERT provides two primary multilingual models and a specialized Chinese model:

| Model | Description | Parameters | Languages |
|-------|-------------|------------|-----------|
| BERT-Base, Multilingual Cased (Recommended) | Preserves case and accent markers | 110M | 104 languages |
| BERT-Base, Multilingual Uncased (Original) | Lowercases text and removes accent markers | 110M | 102 languages |
| BERT-Base, Chinese | Optimized for Chinese text | 110M | Chinese (Simplified and Traditional) |

The Multilingual Cased model is recommended for most use cases, especially for languages with non-Latin alphabets. It addresses normalization issues present in many languages that were not properly handled in the original Uncased model.

### Key Model Characteristics

```mermaid
flowchart TD
    A["BERT-Base Multilingual Models"]
    A --> B["Multilingual Cased<br>(Recommended)"]
    A --> C["Multilingual Uncased<br>(Original)"]
    
    B --> D["104 languages<br>Case preserved<br>Accent markers preserved"]
    C --> E["102 languages<br>Lowercase text<br>No accent markers"]
    
    F["Special Features"]
    F --> G["Shared WordPiece Vocabulary<br>(110k tokens)"]
    F --> H["Language-balanced Training<br>(Smoothed sampling)"]
    F --> I["Zero-shot Cross-lingual<br>Transfer Capability"]
```

Sources: [multilingual.md:1-13](), [README.md:356-364]()

### Model Download Links

The multilingual models can be downloaded from the following links:

- [BERT-Base, Multilingual Cased](https://storage.googleapis.com/bert_models/2018_11_23/multi_cased_L-12_H-768_A-12.zip) (Recommended)
- [BERT-Base, Multilingual Uncased](https://storage.googleapis.com/bert_models/2018_11_03/multilingual_L-12_H-768_A-12.zip) (Original, not recommended)
- [BERT-Base, Chinese](https://storage.googleapis.com/bert_models/2018_11_03/chinese_L-12_H-768_A-12.zip)

Each download includes:
- TensorFlow checkpoint files (`bert_model.ckpt`)
- Vocabulary file (`vocab.txt`)
- Configuration file (`bert_config.json`)

Sources: [README.md:356-364](), [multilingual.md:1-13]()

## Languages Support

The multilingual models support the top 100 languages with the largest Wikipedias. The Multilingual Cased model additionally supports Thai and Mongolian, which were not included in the original Uncased model.

Key language groups include:
- Germanic: English, German, Dutch, Swedish, etc.
- Romance: Spanish, French, Italian, Portuguese, etc.
- Slavic: Russian, Polish, Czech, Bulgarian, etc.
- Indo-Aryan: Hindi, Bengali, Punjabi, etc.
- East Asian: Chinese, Japanese, Korean
- Middle Eastern: Arabic, Hebrew, Persian, etc.
- And many others across different language families

For the complete list of 104 supported languages, see the detailed list in the source documentation.

Sources: [multilingual.md:194-304]()

## Technical Implementation

### Multilingual Tokenization Process

```mermaid
flowchart TD
    A["Input Text"] --> B["Language Detection"]
    B --> C{"Language Type?"}
    
    C -->|"CJK Languages<br>(Chinese, Japanese Kanji, Korean Hanja)"| D["Add spaces around each character"]
    C -->|"Other Languages"| E["Standard Processing"]
    
    D --> F["WordPiece Tokenization"]
    E --> G["Optional: Lowercase + Remove Accents"]
    G --> H["Punctuation Splitting"]
    H --> I["Whitespace Tokenization"]
    I --> F
    
    F --> J["Convert to Token IDs"]
    J --> K["BERT Model Input"]
```

BERT's multilingual tokenization has special handling for different language groups:

1. For most languages:
   - Lowercase text and remove accent markers (in Uncased model only)
   - Split on punctuation
   - Apply whitespace tokenization
   - Apply WordPiece tokenization

2. For Chinese, Japanese Kanji, and Korean Hanja:
   - Add spaces around every character in the CJK Unicode range
   - Apply WordPiece tokenization (effectively character-level tokenization)
   - Note: This doesn't include Hangul Korean or Katakana/Hiragana Japanese, which are processed like other languages

The tokenizer is implemented in `tokenization.py` with modified `BasicTokenizer` to support multilingual processing.

Sources: [multilingual.md:170-192](), [README.md:173-175]()

### Data Sampling and Training

To address the imbalance between high-resource languages (like English) and low-resource languages (like Icelandic), BERT uses exponentially smoothed weighting:

1. The training data consists of Wikipedia dumps for each language
2. The natural probability of a language P(L) is adjusted using:
   - P'(L) = P(L)^S, where S = 0.7
   - Then renormalize so all P'(L) sum to 1
3. This upweights low-resource languages and downweights high-resource languages
4. The same weighting is applied to the WordPiece vocabulary creation

For example, if English would naturally be sampled 1000x more than Icelandic based on data size, after smoothing it's only sampled 100x more.

Sources: [multilingual.md:145-168]()

## Usage Guide

### Basic Usage of Multilingual Models

Using the multilingual models requires no special API changes compared to English BERT. The only important difference is that for the Cased model, you should specify `do_lower_case=False`:

```python
# For Multilingual Cased model
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=False)

# For Multilingual Uncased model
tokenizer = tokenization.FullTokenizer(
    vocab_file=vocab_file, do_lower_case=True)
```

Sources: [multilingual.md:15-19](), [multilingual.md:90-94]()

### Fine-tuning on Multilingual Tasks

```mermaid
flowchart LR
    A["Pre-trained<br>Multilingual BERT"] --> B["Fine-tuning Data<br>(Target Language)"]
    A --> C["Fine-tuning Data<br>(English/Other Languages)"]
    
    B --> D["Language-specific<br>Fine-tuning"]
    C --> E["Cross-lingual<br>Zero-shot Transfer"]
    
    D --> F["Model for<br>Target Language Tasks"]
    E --> G["Multilingual<br>Zero-shot Model"]
    
    subgraph "Usage Scenarios"
        H["Direct Use in<br>Target Language"]
        I["Train in One Language<br>Test in Another"]
    end
    
    F --> H
    G --> I
```

BERT multilingual models support two main approaches:

1. **Direct fine-tuning** in the target language:
   - Fine-tune directly on data in your target language
   - Best performance when sufficient training data is available

2. **Zero-shot cross-lingual transfer**:
   - Fine-tune in one language (typically English)
   - Evaluate/use in another language without any training data in that language
   - Useful for low-resource languages with limited labeled data

For an example fine-tuning script using the XNLI multilingual dataset, see the following template:

```shell
export BERT_BASE_DIR=/path/to/bert/multi_cased_L-12_H-768_A-12
export XNLI_DIR=/path/to/xnli

python run_classifier.py \
  --task_name=XNLI \
  --do_train=true \
  --do_eval=true \
  --data_dir=$XNLI_DIR \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --train_batch_size=32 \
  --learning_rate=5e-5 \
  --num_train_epochs=2.0 \
  --output_dir=/tmp/xnli_output/
```

Sources: [multilingual.md:90-141]()

## Performance and Benchmarks

### Multilingual vs. Single-Language Models

When comparing performance, single-language models generally outperform multilingual models on their specific language. For example:

| System | English Accuracy | Chinese Accuracy |
|--------|-----------------|------------------|
| BERT Multilingual Model | 81.4% | 74.2% |
| BERT Language-specific Model | 84.2% | 77.2% |
| Difference | -2.8% | -3.0% |

This suggests that for high-resource languages, if maximum performance is required, training a single-language model may be beneficial. However, the multilingual models provide good performance across many languages with a single model.

Sources: [multilingual.md:76-87]()

### Cross-lingual Transfer Results

The table below shows XNLI benchmark results for various approaches:

| System | English | Chinese | Spanish | German | Arabic | Urdu |
|--------|---------|---------|---------|--------|--------|------|
| BERT - Translate Train Cased | 81.9% | 76.6% | 77.8% | 75.9% | 70.7% | 61.6% |
| BERT - Translate Train Uncased | 81.4% | 74.2% | 77.3% | 75.2% | 70.5% | 61.7% |
| BERT - Zero Shot Uncased | 81.4% | 63.8% | 74.3% | 70.5% | 62.1% | 58.3% |

Results show that:
1. The Cased model generally outperforms the Uncased model
2. Zero-shot transfer works well for related languages (English→Spanish) but less well for distant languages (English→Chinese)
3. The performance gap between training in the target language and zero-shot transfer increases with language distance

Sources: [multilingual.md:26-67]()

## Best Practices and Recommendations

1. **Model Selection**:
   - Use the Multilingual Cased model for most multilingual applications
   - Set `do_lower_case=False` when using the Cased model
   - For Chinese-only applications, use the dedicated Chinese model

2. **Performance Optimization**:
   - For high-resource languages, consider additional pre-training steps from the multilingual model on your language
   - For languages not in the top 104, consider adapting a model of a related language

3. **Fine-tuning Approaches**:
   - Direct fine-tuning: When you have sufficient labeled data in the target language
   - Translate-train: Translate English training data to the target language
   - Zero-shot: Fine-tune on English, apply to other languages

4. **Data Balance**:
   - For multilingual applications, balance your training data across languages
   - Consider oversampling low-resource languages similar to BERT's training approach

5. **Tokenization**:
   - Be aware of the special handling for CJK languages in the tokenizer
   - For languages with important accent markers, the Cased model will preserve these distinctions

Sources: [multilingual.md:15-19](), [multilingual.md:73-75]()

## Related Resources

- For more information on the BERT model architecture, see [Core Model Architecture](#2)
- For text processing and tokenization details, see [Text Processing and Tokenization](#3)
- For fine-tuning BERT on specific tasks, see [Fine-tuning BERT](#4)
- For working specifically with Chinese text, see [Working with Chinese and Multilingual Text](#3.1)

---

# Page: System Requirements and Installation

# System Requirements and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This document outlines the system requirements for running BERT (Bidirectional Encoder Representations from Transformers) and provides detailed installation instructions. It covers hardware requirements, software dependencies, and configuration guidelines for different deployment scenarios. For information about the BERT model architecture, see [Core Model Architecture](#2), and for information about pre-training BERT, see [Pre-training BERT](#6).

## System Requirements

### Hardware Requirements

BERT has different hardware requirements depending on the model size and the task you're performing. The following diagram illustrates the relationship between BERT models and hardware requirements:

```mermaid
flowchart TD
    A["Hardware Requirements"]
    
    A --> B["CPU"]
    A --> C["GPU"]
    A --> D["Cloud TPU"]
    
    B --> B1["All BERT models<br>Lower performance<br>Suitable for inference"]
    
    C --> C1["BERT-Base Models"]
    C --> C2["BERT-Large Models<br>(Limited capabilities)"]
    
    C1 --> C11["Min 12GB RAM<br>Fine-tuning & Feature Extraction"]
    C2 --> C21["Min 16GB RAM<br>Small batch sizes only"]
    
    D --> D1["BERT-Large Models"]
    D1 --> D11["64GB RAM<br>Full fine-tuning<br>Pre-training"]
    
    style B1 stroke-width:1px
    style C11 stroke-width:1px
    style C21 stroke-width:1px
    style D11 stroke-width:1px
```

The following table shows the maximum batch sizes for different BERT models and sequence lengths on a single Titan X GPU (12GB RAM):

| Model | Sequence Length | Max Batch Size |
|-------|----------------|----------------|
| BERT-Base | 64 | 64 |
| BERT-Base | 128 | 32 |
| BERT-Base | 256 | 16 |
| BERT-Base | 320 | 14 |
| BERT-Base | 384 | 12 |
| BERT-Base | 512 | 6 |
| BERT-Large | 64 | 12 |
| BERT-Large | 128 | 6 |
| BERT-Large | 256 | 2 |
| BERT-Large | 320 | 1 |
| BERT-Large | 384 | 0 (OOM) |
| BERT-Large | 512 | 0 (OOM) |

Sources: [README.md:692-708]()

### Software Requirements

BERT has the following software dependencies:

```mermaid
flowchart LR
    A["BERT Software<br>Dependencies"]
    
    A --> B["Core Requirements"]
    A --> C["Optional Components"]
    
    B --> B1["TensorFlow 1.11.0"]
    B --> B2["Python 2.x/3.x"]
    
    C --> C1["Cloud TPU API<br>(for TPU usage)"]
    C --> C2["TensorFlow Hub<br>(for hub modules)"]
    
    style B1 stroke-width:1px
    style B2 stroke-width:1px
```

- **TensorFlow**: The codebase was tested with TensorFlow 1.11.0
- **Python**: Compatible with both Python 2 and Python 3 (more thoroughly tested with Python 2)
- **Cloud TPU API**: Required only if using Cloud TPUs
- **TensorFlow Hub**: Required only if using the TF Hub integration

Sources: [README.md:384-386]()

## Installation Steps

### Setting up the Environment

Follow these steps to set up BERT on your system:

```mermaid
flowchart TD
    A["BERT Installation Process"]
    
    A --> B["1. Clone Repository"]
    B --> C["2. Set Up Python Environment"]
    C --> D["3. Install Dependencies"]
    D --> E["4. Download Pre-trained Models"]
    E --> F["5. Verify Installation"]
    
    B --> B1["git clone https://github.com/google-research/bert.git"]
    C --> C1["Create virtual environment<br>Install Python"]
    D --> D1["pip install tensorflow==1.11.0"]
    E --> E1["Download model files<br>from Google Storage"]
    F --> F1["Run simple inference test"]
    
    style B1 stroke-width:1px
    style C1 stroke-width:1px
    style D1 stroke-width:1px
    style E1 stroke-width:1px
    style F1 stroke-width:1px
```

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/google-research/bert.git
   cd bert
   ```

2. **Set Up Python Environment**:
   It's recommended to use a virtual environment:
   ```bash
   # For Python 3
   python3 -m venv bert-env
   source bert-env/bin/activate

   # For Python 2
   virtualenv bert-env
   source bert-env/bin/activate
   ```

3. **Install Dependencies**:
   ```bash
   pip install tensorflow==1.11.0
   ```

4. **Download Pre-trained Models**:
   Download the pre-trained BERT model of your choice. The models are available as .zip files that contain:
   - TensorFlow checkpoint (`bert_model.ckpt`)
   - Vocabulary file (`vocab.txt`)
   - Configuration file (`bert_config.json`)

   Common model options include:

   | Model | Description | Size |
   |-------|-------------|------|
   | [BERT-Base, Uncased](https://storage.googleapis.com/bert_models/2018_10_18/uncased_L-12_H-768_A-12.zip) | 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Large, Uncased](https://storage.googleapis.com/bert_models/2018_10_18/uncased_L-24_H-1024_A-16.zip) | 24-layer, 1024-hidden, 16-heads | 340M parameters |
   | [BERT-Base, Cased](https://storage.googleapis.com/bert_models/2018_10_18/cased_L-12_H-768_A-12.zip) | 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Large, Cased](https://storage.googleapis.com/bert_models/2018_10_18/cased_L-24_H-1024_A-16.zip) | 24-layer, 1024-hidden, 16-heads | 340M parameters |
   | [BERT-Base, Multilingual Cased](https://storage.googleapis.com/bert_models/2018_11_23/multi_cased_L-12_H-768_A-12.zip) | 104 languages, 12-layer, 768-hidden, 12-heads | 110M parameters |
   | [BERT-Base, Chinese](https://storage.googleapis.com/bert_models/2018_11_03/chinese_L-12_H-768_A-12.zip) | Chinese Simplified and Traditional, 12-layer, 768-hidden, 12-heads | 110M parameters |

   After downloading, extract the files to a directory of your choice.

Sources: [README.md:344-365]()

## Configuration for Different Environments

### Running on CPU/GPU

By default, BERT will use available GPUs for training and inference. No special configuration is required for GPU usage if you have properly installed TensorFlow with GPU support.

### Running on Cloud TPUs

To use Cloud TPUs with BERT, add the following flags to your command:

```bash
--use_tpu=True \
--tpu_name=$TPU_NAME
```

When using Cloud TPUs, you'll need to store the pre-trained models and output directories on Google Cloud Storage:

```bash
--output_dir=gs://some_bucket/my_output_dir/
```

Pre-trained models can be found in Google Cloud Storage at `gs://bert_models/2018_10_18/`.

Sources: [README.md:391-422]()

## Memory Considerations and Optimization

### Memory Usage Factors

The primary factors affecting memory usage in BERT are:

```mermaid
flowchart TD
    A["Memory Usage<br>Factors"]
    
    A --> B["max_seq_length"]
    A --> C["train_batch_size"]
    A --> D["Model Type"]
    A --> E["Optimizer"]
    
    B --> B1["Shorter sequences<br>use less memory"]
    C --> C1["Smaller batches<br>use less memory"]
    D --> D1["BERT-Base vs BERT-Large"]
    E --> E1["Adam requires more<br>memory than others"]
    
    style B1 stroke-width:1px
    style C1 stroke-width:1px
    style D1 stroke-width:1px
    style E1 stroke-width:1px
```

1. **`max_seq_length`**: Shorter sequence lengths significantly reduce memory usage
2. **`train_batch_size`**: Memory usage is directly proportional to batch size
3. **Model type**: BERT-Large requires more memory than BERT-Base
4. **Optimizer**: The Adam optimizer used by default requires additional memory for momentum vectors

Sources: [README.md:673-689]()

### Handling Out-of-Memory Issues

If you encounter out-of-memory issues, try these solutions:

1. **Reduce sequence length**: Use the smallest `max_seq_length` that works for your task
2. **Reduce batch size**: Lower the `train_batch_size` parameter
3. **Use BERT-Base instead of BERT-Large**: For many tasks, BERT-Base provides good results
4. **Consider feature extraction**: Instead of fine-tuning the full model, use BERT as a feature extractor

Sources: [README.md:667-729]()

## Verification and Testing

After installation, you can verify your setup by running a simple classification example on the MRPC dataset:

```bash
export BERT_BASE_DIR=/path/to/bert/uncased_L-12_H-768_A-12
export GLUE_DIR=/path/to/glue

python run_classifier.py \
  --task_name=MRPC \
  --do_eval=true \
  --data_dir=$GLUE_DIR/MRPC \
  --vocab_file=$BERT_BASE_DIR/vocab.txt \
  --bert_config_file=$BERT_BASE_DIR/bert_config.json \
  --init_checkpoint=$BERT_BASE_DIR/bert_model.ckpt \
  --max_seq_length=128 \
  --output_dir=/tmp/mrpc_output/
```

If the evaluation runs successfully, your installation is working correctly.

Sources: [README.md:432-462]()

## Troubleshooting

### Common Issues

1. **TensorFlow version incompatibility**: Ensure you're using TensorFlow 1.11.0
2. **Out-of-memory errors**: Reduce batch size or sequence length
3. **CUDA/GPU issues**: Make sure your CUDA and cuDNN versions are compatible with TensorFlow 1.11.0
4. **Cloud TPU access**: Verify your GCP permissions and TPU availability

### GPU Memory Errors

If you see out-of-memory errors when using a GPU, especially with BERT-Large models, consider:

1. Using Cloud TPUs if possible
2. Extracting features instead of fine-tuning
3. Using gradient accumulation (not implemented in the current release)
4. Gradient checkpointing (not implemented in the current release)

Sources: [README.md:712-729]()

## Next Steps

After successful installation, you can:

1. Fine-tune BERT for classification tasks - see [Fine-tuning BERT](#4)
2. Use BERT for question answering with SQuAD - see [Question Answering](#4.2)
3. Extract features from BERT - see [Feature Extraction](#5)
4. Pre-train BERT on your own corpus - see [Pre-training BERT](#6)

Sources: [README.md:374-389](), [README.md:731-763]()