<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bert · page 1 BERT Overview · fetched 2026-11-19 -->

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

