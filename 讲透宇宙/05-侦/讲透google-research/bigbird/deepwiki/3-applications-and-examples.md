<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bigbird · page 3 Applications and Examples · fetched 2026-11-24 -->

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

