<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · extra page Question Answering · fetched 2026-11-24 -->

# Question Answering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [finetune/feature_spec.py](finetune/feature_spec.py)

</details>



## Purpose and Scope

This document details how to fine-tune ELECTRA models for question answering (QA) tasks using the ELECTRA repository. It covers the supported QA datasets, the implementation architecture, the fine-tuning process, and expected performance metrics. For information about fine-tuning ELECTRA on classification tasks, see [Classification Tasks](#3.2.1). For sequence tagging tasks, see [Sequence Tagging](#3.2.3).

## Overview of Question Answering in ELECTRA

The ELECTRA repository supports fine-tuning pre-trained ELECTRA models on extractive question answering tasks, where the model identifies a span of text in a given context that answers a question. Several benchmark datasets are supported, with the primary focus on the SQuAD (Stanford Question Answering Dataset) variants and the MRQA shared task datasets.

### Diagram: Question Answering Workflow

```mermaid
flowchart LR
    subgraph "Input"
        A["Question"] --> C
        B["Context Passage"] --> C
        C["QATask.convert_examples_to_features()"]
    end
    
    C --> D["TFRecord Files"]
    D --> E["run_finetuning.py"]
    
    subgraph "Model Processing"
        E --> F["ELECTRA\nModel"]
        F --> G["Start/End\nPosition Logits"]
    end
    
    G --> H["Answer Extraction\nand Evaluation"]
    H --> I["EM/F1 Metrics"]
    
    J["configure_finetuning.py"] --> E
```

Sources: [README.md:126-140]()

## Supported QA Datasets

ELECTRA supports the following question answering datasets out of the box:

| Dataset | Description | Setup Path |
|---------|-------------|------------|
| SQuAD 1.1 | Stanford Question Answering Dataset v1.1 | `$DATA_DIR/finetuning_data/squadv1/(train\|dev).json` |
| SQuAD 2.0 | Extended version with unanswerable questions | `$DATA_DIR/finetuning_data/squad/(train\|dev).json` |
| MRQA Tasks | Including NewsQA, NaturalQS, TriviaQA, SearchQA | `$DATA_DIR/finetuning_data/(newsqa\|naturalqs\|triviaqa\|searchqa)/(train\|dev).jsonl` |

The repository uses the official evaluation code from the SQuAD authors and the MRQA shared task to compute metrics, ensuring compatibility with standard benchmarks.

Sources: [README.md:130-139]()

## QA Task Architecture

The QA implementation in ELECTRA follows the standard approach for extractive QA, where:

1. The question and context passage are tokenized and fed into the model
2. The model predicts the start and end positions of the answer in the context
3. Evaluation is done using Exact Match (EM) and F1 metrics

### Diagram: QA Task Implementation

```mermaid
classDiagram
    class Task {
        +get_examples()
        +get_scorer()
        +get_prediction_module()
    }
    class QATask {
        +convert_examples_to_features()
        +get_scorer()
        +get_feature_specs()
    }
    class SQuADTask {
        +name
        +examples
        +process_data()
    }
    class MRQATask {
        +name
        +examples
        +process_data()
    }
    
    Task <|-- QATask
    QATask <|-- SQuADTask
    QATask <|-- MRQATask
```

The QA implementation inherits from the base `Task` class and specializes it for question answering needs. The main `QATask` class provides common functionality for all QA datasets, while specific implementations like `SQuADTask` handle dataset-specific formatting and evaluation.

### Input Features

QA tasks require several input features:

```
Shared features:
- input_ids: tokenized question and context
- input_mask: masking for padding tokens
- segment_ids: indicating question vs. context
- task_id: identifies the specific task

QA-specific features:
- start_positions: ground truth start position of answer
- end_positions: ground truth end position of answer
```

Sources: [finetune/feature_spec.py:28-36]()

## Fine-tuning for Question Answering

### Data Processing Flow

Before fine-tuning, QA datasets need to be properly formatted and processed:

```mermaid
flowchart TD
    A["Raw QA Dataset\n(JSON/JSONL)"] --> B["QATask.get_examples()"]
    B --> C["Example Objects"]
    C --> D["QATask.convert_examples_to_features()"]
    D --> E["Feature Objects"]
    E --> F["TFRecord Writer"]
    F --> G["TFRecord Files"]
    G --> H["run_finetuning.py"]
```

### Running QA Fine-tuning

To fine-tune ELECTRA on a QA task, use the following command:

```
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

Where:
- `--data-dir`: Directory containing the data and where the model will be saved
- `--model-name`: Name of the pre-trained ELECTRA model
- `--hparams`: Task configuration (JSON format)

Sources: [README.md:126-140]()

## QA Model Architecture

The QA task uses the pre-trained ELECTRA encoder and adds a simple span prediction head on top:

```mermaid
flowchart TD
    A["Question + Context"] --> B["Tokenizer"]
    B --> C["ELECTRA Encoder"]
    C --> D["Token Representations"]
    D --> E["Start Position Logits"]
    D --> F["End Position Logits"]
    E --> G["Softmax"]
    F --> H["Softmax"]
    G --> I["Start Position"]
    H --> J["End Position"]
    I --> K["Answer Extraction"]
    J --> K
```

The model processes the concatenated question and context, and produces two sets of logits:
1. Start position logits: Scores for each token being the start of the answer
2. End position logits: Scores for each token being the end of the answer

During training, the model minimizes the cross-entropy loss between predicted and ground truth start/end positions. For inference, the model selects the highest-scoring span from the context as the answer.

## Performance and Evaluation

### Metrics

Question answering tasks are evaluated using:

1. **Exact Match (EM)**: Binary measure of whether the predicted answer exactly matches the ground truth
2. **F1 Score**: Harmonic mean of precision and recall at the token level, measuring partial overlap

### Expected Results

Performance of ELECTRA models on QA tasks:

| Model | SQuAD 1.1 (EM) | SQuAD 2.0 (EM) |
|-------|----------------|----------------|
| ELECTRA-Large | 89.7 | 88.1 |
| ELECTRA-Base | 86.8 | 80.5 |
| ELECTRA-Small | 75.8 | 70.1 |

These results are based on the model's performance on the dev set for the respective tasks.

Sources: [README.md:154-162]()

## Best Practices

When fine-tuning ELECTRA for question answering tasks, consider these recommendations:

1. **Model Size**: Larger models generally perform better on QA tasks, with ELECTRA-Large offering state-of-the-art performance
2. **Sequence Length**: QA tasks often require longer contexts, so ensure the `max_seq_length` is adequate for your dataset
3. **Learning Rate**: QA tasks may benefit from slightly lower learning rates, typically in the 1e-5 to 3e-5 range
4. **Batch Size**: Use the largest batch size that fits in your GPU/TPU memory
5. **Training Steps**: QA tasks typically require 2-3 epochs for optimal performance

## Extending to Custom QA Tasks

To implement a custom QA task:

1. Create a new class that inherits from `QATask`
2. Implement the required methods for data processing and evaluation
3. Add the task to the task builder
4. Use the standard fine-tuning script with your new task name

Sources: [README.md:148-150]()

---

