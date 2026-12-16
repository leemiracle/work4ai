<!-- source: DeepWiki mcp.deepwiki.com · repo charent/ChatLM-mini-Chinese · page 1 Overview · fetched 2026-11-26 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)

</details>



This document provides a technical overview of the ChatLM-mini-Chinese repository, a system for training and deploying a small Chinese dialogue model with 0.2B parameters. The repository implements a complete pipeline from data processing through model training to deployment, enabling both training and inference on consumer-grade hardware with limited resources.

For information about specific components like training procedures, see [System Architecture](#2) and [Model Training](#5).

## Purpose and Scope

ChatLM-mini-Chinese is designed to create an efficient, small-scale language model for Chinese dialogue that:

1. Can be trained on consumer hardware (minimum 4GB VRAM)
2. Requires minimal resources for inference (as low as 512MB VRAM)
3. Provides reasonable performance for Chinese dialogue tasks
4. Implements the complete lifecycle from data preparation to deployment

The repository includes implementations for:
- Data cleaning, deduplication, and tokenization
- Custom tokenizer training optimized for Chinese
- Text-to-Text pretraining with a modified T5 architecture
- Supervised fine-tuning (SFT) with instruction data
- Direct preference optimization (DPO) for alignment
- Inference systems with CLI and API interfaces

Sources: [README.md:10-33]()

## High-Level Architecture

The system is composed of several interconnected components that form a complete training and inference pipeline:

```mermaid
graph TB
    subgraph "Data Processing"
        RawData["Raw Text Data"] --> DataCleaning["Data Cleaning"]
        DataCleaning --> Deduplication["DropDatasetDuplicate"]
        Deduplication --> ParquetData["Parquet Files"]
    end
    
    subgraph "Tokenizer System"
        TextCorpus["Text Corpus"] --> TokenizerTraining["train_tokenizer.py"]
        TokenizerTraining --> Tokenizer["PreTrainedTokenizerFast"]
    end
    
    subgraph "Training System"
        ParquetData --> Pretraining["ChatTrainer"]
        Tokenizer --> Pretraining
        Pretraining --> PretrainedModel["T5ForConditionalGeneration"]
        PretrainedModel --> SFT["Seq2SeqTrainer"]
        SFT --> SFTModel["SFT Model"]
        SFTModel --> DPO["DPOTrainer"]
        DPO --> FinalModel["Final Model"]
    end
    
    subgraph "Inference System"
        FinalModel --> TextToTextModel["TextToTextModel"]
        TextToTextModel --> ChatBot["ChatBot"]
        ChatBot --> CLIDemo["cli_demo.py"]
        ChatBot --> APIDemo["api_demo.py"]
    end
    
    subgraph "Configuration System"
        TrainConfig["TrainConfig"] --> Pretraining
        SFTconfig["SFTconfig"] --> SFT
        DpoConfig["DpoConfig"] --> DPO
        InferConfig["InferConfig"] --> ChatBot
    end
```

Sources: [README.md:16-32]()

## Key Components

### Data Processing System

The data processing system prepares training data from multiple sources, applying cleaning, normalization, deduplication, and format conversion.

Key components:
- `DropDatasetDuplicate`: Implements MinHash-based document deduplication to prevent memorization
- `utils/raw_data_process.py`: Handles data cleaning and formatting 
- Parquet format: Used for efficient storage and streaming of large datasets

The system processes data from diverse sources including:
- Community Q&A datasets (webtext2019zh)
- Encyclopedia Q&A (baike_qa2019)
- Medical dialogue data
- Knowledge platform content (Zhihu-KOL)
- Instruction datasets (BELLE)
- Wikipedia articles

Sources: [README.md:89-101]()

### Tokenizer System

The tokenizer system creates and trains a custom tokenizer optimized for Chinese text:

```mermaid
flowchart LR
    subgraph "Tokenizer Training Process"
        RawCorpus["Text Corpus (.txt)"] --> WordFreq["Multi-process Word\nFrequency Statistics"]
        WordFreq --> TokenMerge["BPE-like Token Merging"]
        TokenMerge --> Tokenizer["PreTrainedTokenizerFast\n(29,298 tokens)"]
    end
```

Key features:
- Support for both character-level and byte-level tokenization
- Multi-process word frequency analysis for large corpora
- BPE-like token merging algorithm
- Integration with Hugging Face's `PreTrainedTokenizerFast`

Sources: [README.md:241-266](), [README.md:125-125]()

### Model Architecture

The model is based on the T5 (Text-to-Text Transfer Transformer) architecture with specific modifications:

| Parameter | Value | Notes |
|-----------|-------|-------|
| Encoder layers | 10 | Reduced from 12 in T5-base |
| Decoder layers | 10 | Reduced from 12 in T5-base |
| Vocabulary size | 29,298 | Primarily Chinese characters |
| Total parameters | ~0.2B | With shared weights ~210M |

Sources: [README.md:102-106]()

### Training System

The training system implements a three-stage pipeline:

```mermaid
flowchart LR
    subgraph "Training Pipeline"
        PreData["Parquet Datasets\n(9.3M examples)"] --> Pretraining["Pre-training\n(ChatTrainer/train.py)"]
        Pretraining --> PreModel["Base T5 Model"]
        
        SFTData["Instruction Data\n(BELLE, 1.37M examples)"] --> FineTuning["Supervised Fine-Tuning\n(SFTconfig/sft_train.py)"]
        PreModel --> FineTuning
        FineTuning --> SFTModel["SFT Model"]
        
        DPOData["Preference Pairs\n(80K examples)"] --> DPOTraining["Direct Preference Optimization\n(DpoConfig/dpo_train.py)"]
        SFTModel --> DPOTraining
        DPOTraining --> FinalModel["Final Model"]
    end
```

Key components:
- `ChatTrainer`: Custom trainer supporting:
  - Checkpointing and resuming from any position
  - Dynamic learning rates
  - Distributed training via `accelerate`
  - Mixed precision training
- `MyDataset` and `ParquetDataset`: Dataset implementations with dynamic sequence length
- Integration with Hugging Face's `transformers`, `accelerate`, `trl`, and `peft`

Pre-training characteristics:
- Text-to-Text approach (not masked prediction)
- Dynamic learning rate (1e-4 to 5e-3)
- Streaming data loading for efficient memory usage

SFT characteristics:
- Instruction fine-tuning with BELLE datasets
- Low learning rate (1e-7 to 5e-5)
- Freezes embedding and encoder layers

DPO characteristics:
- Uses preference pairs (chosen/rejected responses)
- Beta parameter for alignment strength
- Support for LoRA adapters

Sources: [README.md:16-32](), [README.md:124-136]()

### Inference System

The inference system handles model loading, text generation, and user interaction:

```mermaid
graph TB
    subgraph "Model Loading"
        HFHub["HuggingFace Hub"] -->|"AutoModelForSeq2SeqLM.from_pretrained"| LoadedModel["TextToTextModel"]
        ModelScope["ModelScope"] -->|"snapshot_download"| LocalFiles["Local Model Files"]
        LocalFiles -->|"from_pretrained"| LoadedModel
    end
    
    subgraph "Text Generation"
        LoadedModel --> ChatBot["ChatBot"]
        ChatBot --> StreamChat["stream_chat()"]
        ChatBot --> Chat["chat()"]
        
        StreamChat --> GreedySearch["Greedy Search"]
        Chat --> BeamSearch["Beam Search"]
        Chat --> Sampling["Sampling"]
        Chat --> Contrastive["Contrastive Search"]
    end
    
    subgraph "User Interfaces"
        ChatBot --> CLIDemo["cli_demo.py"]
        ChatBot --> APIService["api_demo.py (FastAPI)"]
    end
```

Key components:
- `TextToTextModel`: Core model implementation
- `ChatBot`: High-level interface with:
  - `chat`: Complete response generation
  - `stream_chat`: Token-by-token streaming
- Generation methods:
  - Greedy search (fastest, default for streaming)
  - Beam search (higher quality)
  - Sampling (more diverse outputs)
  - Contrastive search

Sources: [README.md:143-178](), [README.md:383-414]()

## Hardware Requirements

The system is designed to be resource-efficient:

| Stage | CPU | RAM | GPU | Storage |
|-------|-----|-----|-----|---------|
| Pre-training | Multi-core | 16GB+ | 4GB VRAM (minimum) | Dataset-dependent |
| SFT & DPO | Modern CPU | 8GB+ | 8GB VRAM (recommended) | ~20GB |
| Inference | Any modern CPU | 4GB+ | 512MB VRAM (minimum) | ~1GB |

The repository includes optimizations for efficient training and inference:
- Stream-based data loading to minimize memory usage
- Mixed precision training (fp16/bf16)
- Dynamic sequence length to save GPU memory
- Support for single-GPU and multi-GPU training

Sources: [README.md:113-124](), [README.md:13-13]()

## Configuration System

The configuration system provides a structured way to manage parameters for different components:

```mermaid
classDiagram
    class TrainConfig {
        +train_file: str
        +tokenizer_dir: str
        +batch_size_per_gpu: int
        +learn_rate: float
        +mixed_precision: str
    }
    
    class SFTconfig {
        +finetune_from_ckp_file: str
        +sft_train_file: str
    }
    
    class DpoConfig {
        +sft_model_file: str
        +dpo_train_file: str
        +beta: float
    }
    
    class InferConfig {
        +model_dir: str
        +max_seq_len: int
    }
    
    TrainConfig --> ChatTrainer: configures
    SFTconfig --> Seq2SeqTrainer: configures
    DpoConfig --> DPOTrainer: configures
    InferConfig --> ChatBot: configures
```

These configuration classes control various aspects of the system, from model architecture to training parameters and inference settings.

Sources: [README.md:282-295](), [README.md:310-328](), [README.md:334-340](), [README.md:363-367]()

## Downstream Task Fine-tuning

The system supports fine-tuning for specific downstream tasks while maintaining dialogue capabilities. An example implementation for triplet information extraction is provided:

| Model | F1 Score | Precision | Recall |
|-------|----------|-----------|--------|
| ChatLM-mini with fine-tuning | 0.74 | 0.75 | 0.73 |
| ChatLM-mini without pre-training | 0.51 | 0.53 | 0.49 |
| Traditional deep learning | 0.80 | 0.79 | 80.1 |

This demonstrates the value of pre-training even when adapting the model to specific tasks.

Sources: [README.md:416-441]()

## Evaluation Results

The model has been evaluated on Chinese benchmarks including C-Eval:

| Category | Correct | Question Count | Accuracy |
|----------|---------|----------------|----------|
| Humanities | 63 | 257 | 24.51% |
| Other | 89 | 384 | 23.18% |
| STEM | 89 | 430 | 20.70% |
| Social Science | 72 | 275 | 26.18% |

These baseline scores reflect the limitations of the small model size and focused training data.

Sources: [README.md:443-452]()

## Getting Started

To use the repository:

1. Clone the repository and install dependencies
2. Download pre-trained model weights or train your own
3. Run the CLI demo or API service

For detailed instructions, see:
- [Installation and Dependencies](#8)
- [Model Training](#5) 
- [Inference and Deployment](#6)

Sources: [README.md:192-223](), [README.md:384-414]()

---

