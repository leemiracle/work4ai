<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/albert · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [albert_glue_fine_tuning_tutorial.ipynb](albert_glue_fine_tuning_tutorial.ipynb)

</details>



This document provides a technical overview of the ALBERT (A Lite BERT) repository, which implements parameter-efficient variants of the BERT language model architecture. ALBERT reduces parameter count while maintaining or improving performance through techniques like parameter sharing and embedding factorization. This page explains the repository structure, key components, and how they interact.

For specific installation instructions, see [Installation and Requirements](#1.1).

## Repository Purpose

The ALBERT repository provides implementations for:

1. Pre-training ALBERT models on masked language modeling and sentence order prediction tasks
2. Fine-tuning pre-trained models on downstream tasks (GLUE, SQuAD, RACE)
3. Exporting models for deployment (TF-Hub, checkpoints)
4. Configuration and customization of model architecture

Sources: [README.md:47-51](), [README.md:52-56]()

## System Architecture

ALBERT is organized into four primary subsystems with supporting components:

```mermaid
flowchart TD
    subgraph "Core Architecture"
        ModelingSystem["Modeling System (modeling.py)"]
        ConfigSystem["Configuration System"]
    end
    
    subgraph "Training Systems"
        PreTrainingSystem["Pre-training System"]
        FineTuningSystem["Fine-tuning Systems"]
    end
    
    subgraph "Supporting Components"
        TokenizationSystem["Tokenization System (tokenization.py)"]
        OptimizationSystem["Optimization System"]
    end
    
    subgraph "Export System"
        ExportSystem["Model Export System"]
    end
    
    ModelingSystem --- PreTrainingSystem
    ModelingSystem --- FineTuningSystem
    ConfigSystem --- ModelingSystem
    TokenizationSystem --- PreTrainingSystem
    TokenizationSystem --- FineTuningSystem
    OptimizationSystem --- PreTrainingSystem
    OptimizationSystem --- FineTuningSystem
    PreTrainingSystem --> ExportSystem
    FineTuningSystem --> ExportSystem
```

Sources: [README.md:48-51](), [README.md:126-148](), [README.md:150-186](), [README.md:203-269](), [README.md:276-306]()

## Core Model Architecture

The ALBERT model implements three primary parameter-reduction techniques compared to BERT:

1. **Factorized embedding parameterization**: Separates the size of the embedding layer from the size of the hidden layers
2. **Cross-layer parameter sharing**: Shares parameters across transformer layers
3. **Sentence order prediction (SOP)**: Replaces BERT's next sentence prediction with a more challenging sentence order prediction task

```mermaid
flowchart TD
    subgraph "ALBERT Model Architecture"
        Config["AlbertConfig"]
        Model["AlbertModel"]
        
        subgraph "Embedding Layers"
            FactorizedEmbed["Factorized Embedding Layer"]
            PositionEmbed["Position Embedding"]
            SegmentEmbed["Segment Embedding"]
        end
        
        subgraph "Encoder Layers"
            SharedEncoder["Shared Transformer Encoder"]
            Attention["Self-Attention Mechanism"]
            FFN["Feed-Forward Network"]
        end
        
        subgraph "Task Heads"
            MLMHead["Masked LM Head"]
            SOPHead["Sentence Order Prediction Head"]
        end
    end
    
    Config --> Model
    Model --> FactorizedEmbed
    Model --> SharedEncoder
    FactorizedEmbed --> SharedEncoder
    PositionEmbed --> FactorizedEmbed
    SegmentEmbed --> FactorizedEmbed
    SharedEncoder --> Attention
    SharedEncoder --> FFN
    SharedEncoder --> MLMHead
    SharedEncoder --> SOPHead
```

The key architectural difference from BERT is that ALBERT significantly reduces parameter count while maintaining model expressiveness through parameter sharing and embedding factorization.

Sources: [README.md:47-51]()

## Training Pipeline

The training pipeline consists of two main phases: pre-training and fine-tuning.

### Pre-training

Pre-training uses the `run_pretraining.py` script with two self-supervised tasks:
- **Masked Language Modeling (MLM)**: Predicting masked tokens in a sequence
- **Sentence Order Prediction (SOP)**: Determining if two segments are in the correct order

```mermaid
flowchart LR
    RawText["Raw Text Corpus"] --> DataGen["create_pretraining_data.py"]
    DataGen --> TFRecords["TFRecord Files"]
    TFRecords --> RunPretraining["run_pretraining.py"]
    Config["AlbertConfig"] --> RunPretraining
    Tokenizer["FullTokenizer"] --> DataGen
    Optimizer["LAMB/AdamW Optimizer"] --> RunPretraining
    RunPretraining --> PretrainedModel["Pre-trained Model Checkpoint"]
```

Sources: [README.md:126-148]()

### Fine-tuning

Fine-tuning adapts pre-trained models to downstream tasks through task-specific scripts:

```mermaid
flowchart TD
    PretrainedModel["Pre-trained Model Checkpoint"] --> GLUEFinetuning["run_classifier.py"]
    PretrainedModel --> SQuADFinetuning["run_squad_v1.py/run_squad_v2.py"]
    PretrainedModel --> RACEFinetuning["run_race.py"]
    
    GLUEFinetuning --> GLUEClassifiers["GLUE Task Classifiers"]
    SQuADFinetuning --> QAModel["Question Answering Model"]
    RACEFinetuning --> MCModel["Multiple Choice Model"]
```

Sources: [README.md:150-186](), [README.md:203-269](), [README.md:276-299]()

## Tokenization System

The tokenization system handles text preprocessing for both pre-training and fine-tuning:

```mermaid
flowchart LR
    subgraph "Tokenization System"
        FullTokenizer["FullTokenizer"]
        BasicTokenizer["BasicTokenizer"]
        WordpieceTokenizer["WordpieceTokenizer"]
        SPMTokenizer["SentencePieceTokenizer"]
    end
    
    FullTokenizer --> BasicTokenizer
    FullTokenizer --> WordpieceTokenizer
    FullTokenizer --> SPMTokenizer
    
    BasicTokenizer --> TextCleaning["Text Cleaning"]
    WordpieceTokenizer --> Subwords["Subword Tokenization"]
    SPMTokenizer --> SPMModel["SentencePiece Model"]
    
    RawText["Raw Text"] --> FullTokenizer
    FullTokenizer --> ProcessedTokens["Processed Tokens"]
    ProcessedTokens --> InputIds["Input IDs"]
    ProcessedTokens --> InputMask["Input Mask"]  
    ProcessedTokens --> SegmentIds["Segment IDs"]
```

ALBERT supports both WordPiece tokenization and SentencePiece tokenization for handling subword units.

Sources: [README.md:307-319]()

## Model Configuration and Sizes

ALBERT comes in multiple configurations, each with different parameter counts:

| Model | Parameters | Parameter Reduction Techniques |
|-------|------------|--------------------------------|
| Base  | 12M | Factorized embedding, shared parameters |
| Large | 18M | Factorized embedding, shared parameters |
| XLarge | 60M | Factorized embedding, shared parameters |
| XXLarge | 235M | Factorized embedding, shared parameters |

All models are available as downloadable checkpoints or through TF-Hub modules.

Sources: [README.md:92-121](), [README.md:24-28]()

## Export System

The export system provides mechanisms to export trained models:

```mermaid
flowchart TD
    PretrainedModel["Pre-trained/Fine-tuned Model"] --> TFHubExport["export_to_tfhub.py"]
    PretrainedModel --> CheckpointExport["export_checkpoints.py"]
    
    TFHubExport --> TFHubModule["TF-Hub Module"]
    CheckpointExport --> SavedModel["SavedModel/Checkpoints"]
    
    TFHubModule --> TokensSignature["tokens Signature"]
    TFHubModule --> MLMSignature["mlm Signature"]
    TFHubModule --> SOPSignature["sop Signature"]
```

Exported models can be loaded via TF-Hub or directly from checkpoints for inference or further fine-tuning.

Sources: [README.md:92-121]()

## Usage Example

Using a pre-trained ALBERT model from TF-Hub:

```python
albert_module = hub.Module("https://tfhub.dev/google/albert_base/1", 
                         trainable=True)
albert_inputs = dict(
    input_ids=input_ids,
    input_mask=input_mask,
    segment_ids=segment_ids)
albert_outputs = albert_module(
    inputs=albert_inputs,
    signature="tokens",
    as_dict=True)

# Access the pooled output for classification tasks
output_layer = albert_outputs["pooled_output"]
```

Sources: [README.md:101-121]()

## Task Support

ALBERT supports multiple NLP tasks:

| Task Category | Specific Tasks | Script |
|---------------|---------------|--------|
| GLUE Classification | MNLI, QQP, QNLI, SST-2, CoLA, STS-B, MRPC, RTE | run_classifier.py |
| Question Answering | SQuAD v1.1, SQuAD v2.0 | run_squad_v1.py, run_squad_v2.py |
| Reading Comprehension | RACE | run_race.py |

Sources: [README.md:65-90](), [README.md:150-186](), [README.md:203-269](), [README.md:276-299]()

For detailed instructions on pre-training, fine-tuning, and working with specific tasks, see the task-specific pages in this wiki.

---

