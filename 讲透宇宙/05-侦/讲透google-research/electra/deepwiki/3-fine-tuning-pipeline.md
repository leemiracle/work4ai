<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · page 3 Fine-tuning Pipeline · fetched 2026-11-24 -->

# Fine-tuning Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [configure_finetuning.py](configure_finetuning.py)

</details>



The Fine-tuning Pipeline in ELECTRA provides a comprehensive framework for adapting pre-trained ELECTRA models to downstream NLP tasks. This document explains the architecture, workflow, and components involved in fine-tuning ELECTRA models on tasks such as text classification, question answering, and sequence tagging. For information about pre-training ELECTRA models, see [Pre-training Pipeline](#2).

## Overview

The fine-tuning pipeline allows you to take a pre-trained ELECTRA model and adapt it to specific downstream tasks with minimal effort. It provides abstractions for working with different task types, configuration management, and evaluation protocols. The pipeline supports running multiple fine-tuning trials with different random seeds and offers extensive customization of hyperparameters.

## Architecture

The fine-tuning pipeline consists of several key components that work together to fine-tune ELECTRA models on downstream tasks.

```mermaid
flowchart TD
    A["run_finetuning.py"] --> B["configure_finetuning.py"]
    A --> C["task_builder.py"]
    C --> D["task.py"]
    D --> E["ClassificationTask"]
    D --> F["QATask"]
    D --> G["TaggingTask"]
    A --> H["model/modeling.py"]
    B --> I["FinetuningConfig"]
    C --> J["get_tasks()"]
    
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
```

Sources: [README.md:91-151](). [configure_finetuning.py:16-172]().

## Fine-tuning Workflow

The following diagram illustrates the workflow of the fine-tuning process from start to finish:

```mermaid
flowchart TD
    A["Pre-trained ELECTRA Model"] --> B["run_finetuning.py"]
    B --> C["Create FinetuningConfig"]
    C --> D["Create Task Instances"]
    D --> E["Load and Process Task Data"]
    E --> F["Define Model and Optimizer"]
    F --> G["Train Model"]
    G --> H["Evaluate Model"]
    H --> I["Save Model and Results"]
    
    C -.-> C1["Task-specific configs"]
    D -.-> D1["Classification/QA/Tagging"]
    E -.-> E1["TFRecord files"]
    G -.-> G1["Training loop with gradient updates"]
    H -.-> H1["Task-specific evaluation metrics"]
    I -.-> I1["Model weights and output files"]
```

Sources: [README.md:91-107]().

## Configuration System

The fine-tuning pipeline uses a comprehensive configuration system to manage hyperparameters and settings. The core of this system is the `FinetuningConfig` class defined in [configure_finetuning.py:27-172]().

### Configuration Categories

```mermaid
flowchart TD
    A["FinetuningConfig"] --> B["General Settings"]
    A --> C["Model Settings"]
    A --> D["Training Settings"]
    A --> E["Sizing Settings"]
    A --> F["Task-Specific Settings"]
    A --> G["File Paths"]
    
    B --> B1["debug, do_train, do_eval, num_trials"]
    C --> C1["model_size, task_names, vocab_size"]
    D --> D1["learning_rate, num_train_epochs, warmup_proportion"]
    E --> E1["max_seq_length, train_batch_size, eval_batch_size"]
    F --> F1["QA settings, classification settings"]
    G --> G1["model_dir, data_dir, results_txt"]
```

The configuration system follows a hierarchical approach:

1. Default settings for all models
2. Model size-specific overrides (small, base, large)
3. Task-specific overrides
4. User-provided overrides via command line arguments

Key hyperparameters include:

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `model_size` | Size of the ELECTRA model (small, base, large) | "small" |
| `task_names` | List of tasks to fine-tune on | ["chunk"] |
| `learning_rate` | Learning rate for fine-tuning | 1e-4 (5e-5 for large) |
| `num_train_epochs` | Number of training epochs | 3.0 (task-dependent) |
| `max_seq_length` | Maximum sequence length | 128 (512 for QA tasks) |
| `train_batch_size` | Batch size for training | 32 |

Sources: [configure_finetuning.py:27-172](), [README.md:99-107]().

## Task Framework

The task framework provides abstractions for different types of NLP tasks. All tasks inherit from a base `Task` class and implement task-specific logic for data processing, loss computation, and evaluation.

```mermaid
flowchart TD
    A["Task (Abstract Base Class)"] --> B["ClassificationTask"]
    A --> C["QATask"]
    A --> D["TaggingTask"]
    
    B --> B1["GLUE Tasks"]
    B1 --> B11["CoLA, SST, MRPC, STS, QQP, MNLI, QNLI, RTE"]
    
    C --> C1["SQuAD Tasks"]
    C1 --> C11["SQuAD 1.1, SQuAD 2.0"]
    C --> C2["MRQA Tasks"]
    C2 --> C21["NewsQA, NaturalQS, TriviaQA, SearchQA"]
    
    D --> D1["Chunking"]
```

Each task is responsible for:
- Processing raw task data into TFRecord format
- Creating input functions for training and evaluation
- Defining task-specific loss functions
- Implementing evaluation metrics
- Formatting and saving predictions

Sources: [README.md:148-150]().

## Command Line to Execution Flow

This diagram shows how a command line invocation flows through the codebase to execute the fine-tuning process:

```mermaid
flowchart TD
    A["Command: python3 run_finetuning.py\n--data-dir $DATA_DIR\n--model-name electra_base\n--hparams '{\"task_names\": [\"mnli\"]}'"] --> B["run_finetuning.py:main()"]
    
    B --> C["Parse Arguments"]
    C --> D["Load FinetuningConfig"]
    D --> E["FinetuningConfig.__init__()"]
    
    B --> F["task_builder.get_tasks()"]
    F --> G["Create Task Instances"]
    
    B --> H["Create Model"]
    H --> I["model/modeling.py:BertModel"]
    
    B --> J["Train/Evaluate"]
    J --> K["model_fns.train_fn / eval_fn"]
    K --> L["Task.get_loss() / evaluate()"]
```

Sources: [README.md:91-107]().

## Supported Tasks

The fine-tuning pipeline supports three main categories of tasks:

### Classification Tasks

Classification tasks involve predicting a label for an input text or pair of texts. ELECTRA supports the entire GLUE benchmark suite, including:

- Single-sentence tasks (CoLA, SST-2)
- Sentence-pair tasks (MNLI, QQP, MRPC, STS-B, RTE, QNLI)

Example command to fine-tune on MNLI:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["mnli"]}'
```

Sources: [README.md:114-125]().

### Question Answering Tasks

Question answering involves finding an answer span within a context passage. ELECTRA supports:

- SQuAD 1.1 and 2.0
- MRQA shared task datasets (NewsQA, NaturalQS, TriviaQA, SearchQA)

QA tasks use special configuration settings such as:
- `max_seq_length = 512`
- `doc_stride = 128` (stride when splitting long documents)
- `max_query_length = 64` (max tokens in question)
- `n_best_size = 20` (number of predictions to keep per example)

Example command to fine-tune on SQuAD:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

Sources: [README.md:126-140](), [configure_finetuning.py:79-92]().

### Sequence Tagging Tasks

Sequence tagging involves assigning a label to each token in a sequence. ELECTRA supports:

- Text chunking (CoNLL 2000 shared task)

Example command to fine-tune on chunking:
```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["chunk"]}'
```

Sources: [README.md:142-146]().

## Data Processing Pipeline

The following diagram shows how data flows through the fine-tuning pipeline:

```mermaid
flowchart TD
    A["Raw Task Data"] --> B["Task.process_raw_data()"]
    B --> C["Convert to TFRecord format"]
    C --> D["feature_spec.FeatureSpec"]
    D --> E["Task.input_fn()"]
    E --> F["tf.data.Dataset"]
    F --> G["Batched data"]
    G --> H["Model forward pass"]
    H --> I["Task-specific loss"]
    H --> J["Model predictions"]
    J --> K["Task.evaluate()"]
    K --> L["Task-specific metrics"]
```

Key components in the data processing pipeline:
- Task-specific data processors that convert raw data into examples
- Feature specifications that define how examples are encoded for the model
- Input functions that create TensorFlow datasets from processed examples
- Task-specific evaluation functions that compute relevant metrics

Sources: [README.md:148-150]().

## Adding Custom Tasks

To add a new task to the fine-tuning pipeline:

1. Implement a new task class that inherits from one of the base task classes:
   - `ClassificationTask` for classification tasks
   - `QATask` for question answering tasks
   - `TaggingTask` for sequence tagging tasks

2. Add your task to `finetune/task_builder.py` to make it available to the pipeline

3. Use `run_finetuning.py` as normal with your new task name in the `task_names` list

Example structure for a custom classification task:
```python
class MyCustomTask(ClassificationTask):
    def __init__(self, config):
        super(MyCustomTask, self).__init__(config)
        # Task-specific initialization
    
    def get_examples(self, split):
        # Process task-specific data
        
    def get_labels(self):
        # Return the list of labels
        
    def get_metric_fn(self):
        # Return a function that computes task-specific metrics
```

Sources: [README.md:148-150]().

## Performance Results

The table below shows the expected performance of ELECTRA models on various fine-tuning tasks:

| Model | CoLA | SST | MRPC | STS | QQP | MNLI | QNLI | RTE | SQuAD 1.1 | SQuAD 2.0 |
|-------|------|-----|------|-----|-----|------|------|-----|-----------|-----------|
| ELECTRA-Large | 69.1 | 96.9 | 90.8 | 92.6 | 92.4 | 90.9 | 95.0 | 88.0 | 89.7 | 88.1 |
| ELECTRA-Base | 67.7 | 95.1 | 89.5 | 91.2 | 91.5 | 88.8 | 93.2 | 82.7 | 86.8 | 80.5 |
| ELECTRA-Small | 57.0 | 91.2 | 88.0 | 87.5 | 89.0 | 81.3 | 88.4 | 66.7 | 75.8 | 70.1 |

*Note: Metrics are MCC for CoLA, Spearman correlation for STS, and accuracy for other GLUE tasks. SQuAD metrics are Exact Match (EM).*

Sources: [README.md:154-162]().

## Common Use Cases

### Fine-tuning on a GLUE Task

```bash
# Download and process GLUE data
# Run fine-tuning
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"]}'
```

### Fine-tuning on SQuAD

```bash
# Download SQuAD data
# Run fine-tuning
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["squad"]}'
```

### Running Multiple Trials

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"], "num_trials": 5}'
```

### Evaluating a Fine-tuned Model

```bash
python3 run_finetuning.py --data-dir $DATA_DIR --model-name electra_base --hparams '{"model_size": "base", "task_names": ["cola"], "do_train": false, "do_eval": true, "init_checkpoint": "$DATA_DIR/models/electra_base/finetuning_models/cola_model_1"}'
```

Sources: [README.md:91-107](), [README.md:114-146]().

## Conclusion

The ELECTRA fine-tuning pipeline provides a flexible and robust framework for adapting pre-trained ELECTRA models to a wide range of downstream NLP tasks. The modular design makes it easy to add new tasks and customize the fine-tuning process to meet specific requirements. The pipeline includes comprehensive support for common task types and provides sensible defaults while allowing for extensive customization.

---

