<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bigbird · page 1 Overview · fetched 2026-11-24 -->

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

