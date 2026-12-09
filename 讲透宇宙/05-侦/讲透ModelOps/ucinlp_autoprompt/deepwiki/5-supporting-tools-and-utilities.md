<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 5 Supporting Tools and Utilities · fetched 2026-11-28 -->

# Supporting Tools and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [autoprompt/finetune.py](autoprompt/finetune.py)
- [autoprompt/label_search.py](autoprompt/label_search.py)
- [autoprompt/run_linear_probe.py](autoprompt/run_linear_probe.py)

</details>



This document covers the additional tools provided in the AutoPrompt codebase for supporting tasks beyond the core trigger creation algorithm. These utilities enable traditional model evaluation methods and automated label discovery to complement the gradient-guided prompt generation approach.

The tools documented here include automated label token search, traditional model finetuning, and linear probe evaluation. For information about the core AutoPrompt trigger creation algorithm, see [Core AutoPrompt Algorithm](#4). For data processing utilities that support these tools, see [Data Processing Infrastructure](#3).

## Overview

The AutoPrompt codebase includes three main supporting utilities that provide alternative approaches to model training and evaluation:

| Tool | Purpose | Primary Use Case |
|------|---------|------------------|
| `label_search.py` | Automated label token discovery | Finding optimal label words for classification tasks |
| `finetune.py` | Traditional model finetuning | Baseline comparison with full parameter updates |
| `run_linear_probe.py` | Linear probe evaluation | Frozen representation evaluation |

These tools share common infrastructure with the main AutoPrompt system while providing complementary functionality for comprehensive model evaluation.

## Tool Architecture Overview

```mermaid
graph TB
    subgraph "Supporting Tools Layer"
        LS["label_search.py<br/>Automated Label Discovery"]
        FT["finetune.py<br/>Traditional Finetuning"]
        LP["run_linear_probe.py<br/>Linear Probe Evaluation"]
    end
    
    subgraph "Shared Infrastructure"
        UTILS["autoprompt.utils<br/>Data Loading & Processing"]
        COLLATOR["Collator<br/>Batch Processing"]
        DATASETS["Dataset Loaders<br/>load_classification_dataset"]
    end
    
    subgraph "Model Interface"
        HF_SEQ["AutoModelForSequenceClassification<br/>Finetuning Interface"]
        HF_LM["AutoModelWithLMHead<br/>Masked LM Interface"]
        POPSICLE["AutoPopsicle<br/>Linear Probe Interface"]
    end
    
    subgraph "Optimization Components"
        ADAMW["AdamW<br/>Finetuning Optimizer"]
        ADAM["Adam<br/>Linear Classifier Optimizer"]
        SCHEDULER["LambdaLR<br/>Learning Rate Scheduling"]
    end
    
    LS --> UTILS
    FT --> UTILS
    LP --> UTILS
    
    LS --> HF_LM
    FT --> HF_SEQ
    LP --> POPSICLE
    
    FT --> ADAMW
    FT --> SCHEDULER
    LP --> ADAM
    LS --> ADAM
    
    UTILS --> COLLATOR
    UTILS --> DATASETS
```

Sources: [autoprompt/label_search.py:1-166](), [autoprompt/finetune.py:1-204](), [autoprompt/run_linear_probe.py:1-152]()

## Label Search Architecture

The label search tool implements a gradient-based approach to discover optimal label tokens by training a linear classifier over masked language model embeddings.

```mermaid
graph TD
    subgraph "Input Processing"
        TRAIN_DATA["Training Dataset<br/>load_trigger_dataset"]
        TEMPLATE["Template String<br/>TriggerTemplatizer"]
        LABEL_MAP["Label Mapping<br/>JSON Configuration"]
    end
    
    subgraph "Model Components"
        LM["Language Model<br/>AutoModelWithLMHead"]
        FINAL_EMB["Final Embeddings<br/>get_final_embeddings"]
        WORD_EMB["Word Embeddings<br/>get_word_embeddings"]
        STORAGE["OutputStorage<br/>Embedding Capture"]
    end
    
    subgraph "Training Loop"
        PROJECTION["Linear Projection<br/>torch.nn.Linear"]
        OPTIMIZER["Adam Optimizer<br/>lr=3e-4"]
        LOSS["CrossEntropy Loss<br/>F.cross_entropy"]
    end
    
    subgraph "Token Discovery"
        SCORES["Similarity Scores<br/>torch.matmul + softmax"]
        TOPK["Top-K Selection<br/>row.topk(k)"]
        DECODE["Token Decoding<br/>convert_ids_to_tokens"]
    end
    
    TRAIN_DATA --> TEMPLATE
    TEMPLATE --> LM
    LABEL_MAP --> TEMPLATE
    
    LM --> FINAL_EMB
    LM --> WORD_EMB
    FINAL_EMB --> STORAGE
    
    STORAGE --> PROJECTION
    PROJECTION --> OPTIMIZER
    PROJECTION --> LOSS
    
    PROJECTION --> SCORES
    WORD_EMB --> SCORES
    SCORES --> TOPK
    TOPK --> DECODE
```

Sources: [autoprompt/label_search.py:57-135](), [autoprompt/label_search.py:39-54]()

## Finetuning and Linear Probe Workflow

```mermaid
graph LR
    subgraph "Data Preparation"
        TRAIN["Training Data<br/>load_classification_dataset"]
        DEV["Development Data<br/>Validation Set"]
        TEST["Test Data<br/>Final Evaluation"]
    end
    
    subgraph "Model Initialization"
        CONFIG["AutoConfig<br/>num_labels configuration"]
        SEQ_MODEL["AutoModelForSequenceClassification<br/>Traditional Finetuning"]
        PROBE_MODEL["AutoPopsicle<br/>Linear Probe Only"]
    end
    
    subgraph "Training Process"
        FULL_OPT["AdamW<br/>Full Parameter Optimization"]
        LINEAR_OPT["Adam<br/>Classifier Only Optimization"]
        SCHEDULER["Learning Rate Scheduler<br/>Linear Warmup + Decay"]
    end
    
    subgraph "Evaluation Pipeline"
        ACCURACY["Accuracy Calculation<br/>(preds == labels).sum()"]
        CHECKPOINT["Model Checkpointing<br/>save_pretrained"]
        TESTING["Final Test Evaluation<br/>Best Model Performance"]
    end
    
    TRAIN --> CONFIG
    DEV --> CONFIG
    TEST --> CONFIG
    
    CONFIG --> SEQ_MODEL
    CONFIG --> PROBE_MODEL
    
    SEQ_MODEL --> FULL_OPT
    PROBE_MODEL --> LINEAR_OPT
    FULL_OPT --> SCHEDULER
    
    FULL_OPT --> ACCURACY
    LINEAR_OPT --> ACCURACY
    ACCURACY --> CHECKPOINT
    CHECKPOINT --> TESTING
```

Sources: [autoprompt/finetune.py:55-174](), [autoprompt/run_linear_probe.py:23-123]()

## Command-Line Interface Specifications

### Label Search Parameters

The `label_search.py` tool accepts the following command-line arguments:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--train` | Path | Required | Training data file path |
| `--template` | str | Required | Prompt template string |
| `--label-map` | str | Required | JSON object defining label mappings |
| `--initial-trigger` | str | None | Optional manual trigger initialization |
| `--label-field` | str | 'label' | Name of the label field in data |
| `--lr` | float | 3e-4 | Learning rate for projection training |
| `--k` | int | 50 | Number of top label tokens to display |
| `--bsz` | int | 32 | Training batch size |
| `--iters` | int | 10 | Number of training iterations |
| `--model-name` | str | 'bert-base-cased' | HuggingFace model identifier |
| `--seed` | int | 0 | Random seed for reproducibility |

Sources: [autoprompt/label_search.py:138-165]()

### Finetuning Parameters

The `finetune.py` script provides comprehensive finetuning configuration:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `--model-name` | str | Required | HuggingFace model identifier |
| `--train/dev/test` | Path | Required | Dataset file paths |
| `--field-a/field-b` | str | Required/None | Input text field names |
| `--label-field` | str | 'label' | Label field name |
| `--num-labels` | int | 2 | Number of classification labels |
| `--bsz` | int | 32 | Training batch size |
| `--epochs` | int | 3 | Number of training epochs |
| `--lr` | float | 2e-5 | Learning rate |
| `--bias-correction` | bool | False | Enable Adam bias correction |
| `--ckpt-dir` | Path | 'ckpt/' | Checkpoint directory |

Sources: [autoprompt/finetune.py:176-203]()

## Model Interface Integration

The supporting tools integrate with different HuggingFace model interfaces depending on their specific requirements:

```mermaid
graph TB
    subgraph "HuggingFace Model Types"
        LM_HEAD["AutoModelWithLMHead<br/>Masked Language Modeling"]
        SEQ_CLASS["AutoModelForSequenceClassification<br/>Classification Tasks"]
        POPSICLE["AutoPopsicle<br/>Linear Probe Interface"]
    end
    
    subgraph "Model-Specific Components"
        BERT_PRED["BertForMaskedLM<br/>cls.predictions.transform"]
        ROBERTA_PRED["RobertaForMaskedLM<br/>lm_head.layer_norm"]
        CLASSIFIER["Classification Head<br/>Linear Layer"]
    end
    
    subgraph "Usage Patterns"
        LABEL_SEARCH["Label Search<br/>Embedding Analysis"]
        FINETUNING["Traditional Finetuning<br/>Full Parameter Updates"]
        LINEAR_PROBE["Linear Probe<br/>Frozen Representations"]
    end
    
    LM_HEAD --> BERT_PRED
    LM_HEAD --> ROBERTA_PRED
    SEQ_CLASS --> CLASSIFIER
    POPSICLE --> CLASSIFIER
    
    LM_HEAD --> LABEL_SEARCH
    SEQ_CLASS --> FINETUNING
    POPSICLE --> LINEAR_PROBE
```

Sources: [autoprompt/label_search.py:39-54](), [autoprompt/finetune.py:59-62](), [autoprompt/run_linear_probe.py:26-29]()

## Training Loop Implementations

### Label Search Training Loop

The label search algorithm implements an iterative training process that optimizes a linear projection to identify semantically appropriate label tokens:

1. **Initialization**: Creates a linear projection from hidden size to number of labels [autoprompt/label_search.py:80-81]()
2. **Forward Pass**: Processes training data through the language model with fixed trigger tokens [autoprompt/label_search.py:118-122]()
3. **Embedding Extraction**: Captures embeddings at predict positions using `OutputStorage` [autoprompt/label_search.py:121-122]()
4. **Projection Training**: Updates projection weights using cross-entropy loss [autoprompt/label_search.py:123-127]()
5. **Token Discovery**: Computes similarity scores and extracts top-k candidates [autoprompt/label_search.py:129-134]()

### Finetuning Training Loop

The traditional finetuning approach follows standard GLUE task training patterns:

1. **Model Setup**: Initializes `AutoModelForSequenceClassification` with task-specific number of labels [autoprompt/finetune.py:59-62]()
2. **Optimizer Configuration**: Uses `AdamW` with configurable bias correction and weight decay [autoprompt/finetune.py:98-103]()
3. **Learning Rate Scheduling**: Implements linear warmup followed by linear decay [autoprompt/finetune.py:106-109]()
4. **Training Loop**: Full parameter updates with gradient accumulation and validation [autoprompt/finetune.py:119-156]()
5. **Checkpointing**: Saves best performing model based on development set accuracy [autoprompt/finetune.py:152-156]()

### Linear Probe Training Loop

The linear probe evaluation freezes the base model and only trains the classification head:

1. **Model Freezing**: Sets model to eval mode to prevent base parameter updates [autoprompt/run_linear_probe.py:70]()
2. **Classifier-Only Optimization**: Uses `Adam` optimizer on classifier parameters only [autoprompt/run_linear_probe.py:58]()
3. **Frozen Forward Pass**: Computes representations without gradient updates to base model [autoprompt/run_linear_probe.py:77]()
4. **Linear Classification**: Updates only the final linear layer for task-specific predictions [autoprompt/run_linear_probe.py:77-82]()

Sources: [autoprompt/label_search.py:109-135](), [autoprompt/finetune.py:119-156](), [autoprompt/run_linear_probe.py:68-82]()

---

