<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/bigbird · page 5 Getting Started · fetched 2026-11-24 -->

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

