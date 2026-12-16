<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/ERNIE · page 5 Evaluation · fetched 2026-11-19 -->

# Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [code/eval_tacred.py](code/eval_tacred.py)
- [code/eval_typing.py](code/eval_typing.py)
- [code/score.py](code/score.py)

</details>



This page documents the evaluation system for ERNIE models on downstream knowledge-intensive tasks. The evaluation framework supports both relation classification and entity typing tasks, with specialized metrics and procedures for each task type.

For specific evaluation procedures, see [Relation Classification Evaluation](#5.1) and [Entity Typing Evaluation](#5.2). For information about training these models, see [Training and Fine-tuning](#4).

## Overview

The ERNIE evaluation system provides a comprehensive framework for assessing model performance on knowledge-enhanced natural language understanding tasks. The system supports evaluation of multiple model checkpoints across different datasets, with task-specific metrics and entity-aware input processing.

### Evaluation Architecture

```mermaid
graph TB
    subgraph "Model Checkpoints"
        A["pytorch_model.bin_1"]
        B["pytorch_model.bin_2"] 
        C["pytorch_model.bin_N"]
    end
    
    subgraph "Data Processing"
        D["TacredProcessor<br/>DataProcessor"]
        E["TypingProcessor<br/>DataProcessor"]
        F["convert_examples_to_features"]
    end
    
    subgraph "Entity Resources"
        G["kg_embed/entity2id.txt<br/>Entity ID mappings"]
        H["kg_embed/entity2vec.vec<br/>Entity embeddings"]
    end
    
    subgraph "Model Loading"
        I["BertForSequenceClassification<br/>Relation classification"]
        J["BertForEntityTyping<br/>Entity typing"]
    end
    
    subgraph "Evaluation Execution"
        K["eval_tacred.py<br/>TACRED evaluation"]
        L["eval_typing.py<br/>Entity typing evaluation"]
    end
    
    subgraph "Metrics & Output"
        M["eval_result<br/>P/R/F1 calculation"]
        N["loose_macro/loose_micro<br/>Multi-label metrics"]
        O["score.py<br/>External scoring utility"]
    end
    
    A --> I
    B --> I
    C --> I
    A --> J
    B --> J
    C --> J
    
    D --> F
    E --> F
    G --> F
    H --> F
    
    I --> K
    J --> L
    F --> K
    F --> L
    
    K --> M
    K --> O
    L --> N
    
    style K fill:#e1f5fe
    style L fill:#e1f5fe
    style M fill:#f3e5f5
    style N fill:#f3e5f5
```

**Evaluation System Architecture**: Shows the flow from model checkpoints through data processing to metrics calculation, highlighting the key evaluation scripts and their dependencies.

Sources: [code/eval_tacred.py:1-599](), [code/eval_typing.py:1-576](), [code/score.py:1-111]()

## Core Evaluation Components

### Data Processors

The evaluation system uses task-specific data processors that inherit from the `DataProcessor` base class:

| Component | Purpose | Input Format | Key Methods |
|-----------|---------|-------------|-------------|
| `TacredProcessor` | TACRED relation classification | JSON with text, entities, labels | `get_train_examples`, `get_dev_examples`, `get_test_examples` |
| `TypingProcessor` | Entity typing tasks | JSON with sentences, spans, type labels | `get_train_examples`, `get_dev_examples`, `get_test_examples` |

Both processors implement the `_create_examples` method to convert raw data into `InputExample` objects containing text, entity information, and labels.

Sources: [code/eval_tacred.py:79-137](), [code/eval_typing.py:80-152]()

### Feature Conversion

The `convert_examples_to_features` function transforms examples into model-ready features:

**Entity-Aware Feature Processing**:
```mermaid
graph LR
    subgraph "Input Processing"
        A["InputExample<br/>text_a, text_b, label"]
        B["Entity Mentions<br/>TACRED: h, t entities<br/>Typing: target span"]
    end
    
    subgraph "Entity Integration"
        C["Entity Marking<br/># entity # $ entity $"]
        D["Entity ID Lookup<br/>entity2id.txt"]
        E["Entity Embedding<br/>entity2vec.vec"]
    end
    
    subgraph "Tokenization"
        F["BertTokenizer.tokenize<br/>tokens + entities"]
        G["Token/Entity Alignment<br/>Adjust positions"]
    end
    
    subgraph "Feature Creation"
        H["InputFeatures<br/>input_ids, input_mask<br/>segment_ids, input_ent<br/>ent_mask, label_id"]
    end
    
    A --> C
    B --> C
    C --> F
    D --> H
    E --> H
    F --> G
    G --> H
    
    style C fill:#fff3e0
    style D fill:#fff3e0
    style E fill:#fff3e0
```

**Entity-Aware Feature Processing**: Illustrates how raw text and entity mentions are processed into model features with entity integration.

The feature conversion handles:
- **Entity marking**: Wrapping entities with special tokens (`# entity #`, `$ entity $`)
- **Position adjustment**: Updating entity positions after text modification
- **Entity embedding lookup**: Mapping entity mentions to embedding indices
- **Sequence truncation**: Maintaining entity alignment during length limits

Sources: [code/eval_tacred.py:140-277](), [code/eval_typing.py:155-272]()

### Model Loading and Inference

Both evaluation scripts support loading multiple model checkpoints and evaluating them on development and test sets:

```python
# Example from eval_tacred.py
filenames = os.listdir(args.output_dir)
filenames = [x for x in filenames if "pytorch_model.bin_" in x]

for x, mark in file_mark:
    model_state_dict = torch.load(output_model_file)
    model, _ = BertForSequenceClassification.from_pretrained(
        args.ernie_model, state_dict=model_state_dict, num_labels=len(label_list))
```

The evaluation loop processes batches with entity-enhanced inputs:
- Entity embeddings are loaded from `kg_embed/entity2vec.vec`
- Entity masks control attention to entity positions
- Models receive both token and entity representations

Sources: [code/eval_tacred.py:483-504](), [code/eval_typing.py:454-467]()

## Evaluation Metrics

### Relation Classification Metrics

The `eval_result` function computes standard classification metrics with special handling for the "NA" (no relation) class:

| Metric | Formula | Purpose |
|--------|---------|---------|
| Accuracy | `correct / total` | Overall correctness |
| Micro Precision | `correct_positive / pred_positive` | Precision excluding NA |
| Micro Recall | `correct_positive / gold_positive` | Recall excluding NA |
| Micro F1 | `2 * P * R / (P + R)` | Harmonic mean of P/R |

The evaluation specifically tracks:
- **Correct predictions**: Both gold and predicted labels match
- **Positive predictions**: Non-NA predictions
- **Gold positives**: Non-NA gold labels

Sources: [code/eval_tacred.py:305-336]()

### Entity Typing Metrics

Entity typing uses multi-label evaluation with loose matching:

**Loose Macro F1**: Averages precision/recall per example, then computes F1
**Loose Micro F1**: Computes precision/recall globally across all predictions

```python
def loose_micro(true, pred):
    num_predicted_labels = 0.
    num_true_labels = 0.
    num_correct_labels = 0.
    for true_labels, predicted_labels in zip(true, pred):
        num_predicted_labels += len(predicted_labels)
        num_true_labels += len(true_labels)
        num_correct_labels += len(set(predicted_labels).intersection(set(true_labels)))
```

Sources: [code/eval_typing.py:525-554]()

## Checkpoint Evaluation Workflow

Both evaluation scripts follow a standardized workflow for processing multiple model checkpoints:

```mermaid
graph TD
    subgraph "Initialization"
        A["Load Data Processors<br/>TacredProcessor/TypingProcessor"]
        B["Load Entity Resources<br/>entity2id.txt, entity2vec.vec"]
        C["Prepare Features<br/>convert_examples_to_features"]
    end
    
    subgraph "Checkpoint Processing"
        D["Discover Checkpoints<br/>pytorch_model.bin_*"]
        E["Load Model State<br/>torch.load"]
        F["Initialize Model<br/>BertForSequenceClassification<br/>BertForEntityTyping"]
    end
    
    subgraph "Evaluation Loop"
        G["Run Inference<br/>model.eval()"]
        H["Compute Predictions<br/>np.argmax(logits)"]
        I["Calculate Metrics<br/>eval_result/loose_macro"]
    end
    
    subgraph "Output Generation"
        J["Save Predictions<br/>*_pred_*.txt"]
        K["Save Gold Labels<br/>*_gold_*.txt"] 
        L["Save Results<br/>*_results_*.txt"]
    end
    
    A --> D
    B --> D
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    I --> K
    I --> L
    
    style G fill:#e8f5e8
    style H fill:#e8f5e8
    style I fill:#f3e5f5
```

**Checkpoint Evaluation Workflow**: Shows the systematic process for evaluating multiple model checkpoints on both development and test sets.

Each checkpoint generates separate output files for development and test evaluation, enabling comprehensive performance analysis across training progression.

Sources: [code/eval_tacred.py:483-595](), [code/eval_typing.py:454-572]()

## External Scoring Utilities

The `score.py` utility provides an independent scoring mechanism for relation classification results:

- **Per-relation statistics**: Precision, recall, F1 for each relation type
- **Micro-averaged scores**: Overall performance across all relations
- **Verbose output**: Detailed breakdown by relation type
- **File-based evaluation**: Compares prediction and gold files line-by-line

This utility can be used independently of the main evaluation scripts for additional analysis or validation of results.

Sources: [code/score.py:1-111]()

---

