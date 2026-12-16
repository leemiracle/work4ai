<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/electra · page 2 Pre-training Pipeline · fetched 2026-11-24 -->

# Pre-training Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [build_pretraining_dataset.py](build_pretraining_dataset.py)
- [run_pretraining.py](run_pretraining.py)

</details>



This document describes the end-to-end pipeline for pre-training ELECTRA models in the repository. It covers the process from raw text preparation to model training using the generator-discriminator framework that defines ELECTRA. For information about fine-tuning pre-trained models on downstream tasks, see [Fine-tuning Pipeline](#3).

## Overview of the Pre-training Pipeline

The ELECTRA pre-training pipeline consists of two main stages:

1. **Data Processing**: Converting raw text into TFRecord format suitable for efficient training
2. **Model Training**: Pre-training the ELECTRA model using the generator-discriminator approach

The pipeline implements the novel Replaced Token Detection (RTD) approach where a small generator network creates plausible replacements for masked tokens, and a discriminator network learns to distinguish between original and replaced tokens.

### Pipeline Workflow

```mermaid
flowchart TD
    A["Raw Text Files"] -->|"build_pretraining_dataset.py"| B["TFRecord Files"]
    C["OpenWebText Corpus"] -->|"build_openwebtext_pretraining_dataset.py"| B
    B -->|"run_pretraining.py"| D["Pre-trained ELECTRA Model"]
    
    E["configure_pretraining.py"] --> B
    E --> D
    
    subgraph "Data Processing Phase"
        A
        C
        B
        E
    end
    
    subgraph "Model Training Phase"
        D
    end
```

Sources: [build_pretraining_dataset.py:16-17](), [run_pretraining.py:16-17]()

## Data Processing

The first stage of the pipeline converts raw text into a format suitable for efficient pre-training. This involves tokenizing the text, creating masked language model examples, and storing them in TFRecord files.

### Data Processing Architecture

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["ExampleBuilder"]
    B --> C["ExampleWriter"]
    C --> D["TFRecord Files"]
    
    E["FullTokenizer"] --> B
    
    F["configure_pretraining.PretrainingConfig"] --> G["build_pretraining_dataset.py"]
    G --> H["write_examples()"]
    H --> I["multiprocessing.Process"]
    I --> C
    
    subgraph "Raw Text Processing"
        J["Tokenize Text"]
        K["Create Text Segments"]
        L["Apply Masking"]
        M["Build Training Examples"]
    end
    
    B --> J --> K --> L --> M
```

Sources: [build_pretraining_dataset.py:34-114](), [build_pretraining_dataset.py:117-157]()

### Example Building

The `ExampleBuilder` class takes tokenized text and creates pre-training examples by:

1. Processing text line by line and accumulating tokens until reaching target length
2. Splitting accumulated tokens into first and second segments (similar to BERT's next sentence prediction)
3. Adding special tokens (`[CLS]`, `[SEP]`) and creating attention masks
4. Converting to TensorFlow examples with input IDs, input masks, and segment IDs

Key parameters that control example building:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `max_seq_length` | Number of tokens per example | 128 |
| `do_lower_case` | Whether to lowercase input text | True |
| `blanks_separate_docs` | Whether blank lines mark document boundaries | True |
| `strip_accents` | Whether to strip accents from characters | True |

Sources: [build_pretraining_dataset.py:34-114]()

### Parallel Processing

To efficiently process large text corpora, the pipeline supports parallel processing:

1. The input corpus directory is scanned for text files
2. Files are distributed among multiple processes
3. Each process runs the `write_examples` function independently
4. Examples are written to TFRecord shards

```mermaid
flowchart TD
    A["Raw Text Files"] --> B["File Distribution"]
    
    B --> C["Process 0"]
    B --> D["Process 1"]
    B --> E["Process N"]
    
    C --> F["TFRecord Shard 0"]
    D --> G["TFRecord Shard 1"]
    E --> H["TFRecord Shard N"]
    
    I["Command Line Arguments"] --> J["build_pretraining_dataset.main()"]
    J --> K["num_processes Parameter"]
    K --> B
```

Sources: [build_pretraining_dataset.py:160-194](), [build_pretraining_dataset.py:231-240]()

## Pre-training Configuration

The pre-training process is controlled by the `PretrainingConfig` class, which defines hyperparameters and settings for both data processing and model training.

### Configuration Parameters

Key configuration parameters include:

| Category | Parameters | Description |
|----------|------------|-------------|
| Model Architecture | `model_size`, `model_hparam_overrides` | Control transformer size and structure |
| Training Objective | `electra_objective`, `electric_objective` | Define training approach (ELECTRA, Electric, or MLM) |
| Generator Settings | `generator_hidden_size`, `generator_layers` | Control size of generator network |
| Training Parameters | `learning_rate`, `num_train_steps`, `train_batch_size` | Control training process |
| Data Settings | `pretrain_tfrecords`, `vocab_file`, `vocab_size` | Define input data sources |
| Hardware Settings | `use_tpu`, `num_tpu_cores` | Configure hardware acceleration |

Sources: [run_pretraining.py:40-43]()

### Configuration System

```mermaid
flowchart TD
    A["Command Line Arguments"] --> B["run_pretraining.main()"]
    B --> C["configure_pretraining.PretrainingConfig"]
    
    D["--data-dir"] --> C
    E["--model-name"] --> C
    F["--hparams JSON"] --> C
    
    C --> G["Model Hyperparameters"]
    C --> H["Data Paths"]
    C --> I["Training Settings"]
    
    G --> J["PretrainingModel"]
    H --> K["pretrain_data.get_input_fn()"]
    I --> L["optimization.create_optimizer()"]
    
    J --> M["Model Training"]
    K --> M
    L --> M
```

Sources: [run_pretraining.py:450-465]()

## ELECTRA Pre-training Process

The ELECTRA pre-training process implements a generator-discriminator framework where:

1. The generator learns to replace masked tokens
2. The discriminator learns to identify original vs. replaced tokens

### Generator-Discriminator Architecture

```mermaid
flowchart TD
    A["Masked Input"] --> B["Generator"]
    B --> C["Token Replacements"]
    C --> D["Fake Input"]
    D --> E["Discriminator"]
    
    F["PretrainingModel"] --> G["Generator Model"]
    F --> H["Discriminator Model"]
    
    G --> B
    H --> E
    
    I["MLM Loss"] --> G
    J["RTD Loss"] --> H
    
    K["Original Input"] --> L["Comparison"]
    D --> L
    L --> M["Is-Replaced Labels"]
    M --> E
    
    N["unmasked_inputs"] --> O["pretrain_helpers.mask()"]
    O --> A
```

Sources: [run_pretraining.py:37-163]()

### Token Masking and Replacement

The token masking and replacement process involves:

1. Masking tokens in the input (similar to BERT)
2. Generating replacements for masked tokens using the generator
3. Creating "fake" examples by replacing masked tokens with generator predictions
4. Training the discriminator to classify each token as "original" or "replaced"

```mermaid
sequenceDiagram
    participant O as Original Input
    participant M as Masked Input
    participant G as Generator
    participant F as Fake Input
    participant D as Discriminator
    
    O->>M: Apply Masking (mask_prob)
    M->>G: Feed masked tokens
    G->>F: Replace masked tokens
    F->>D: Feed with token-level labels
    Note over D: Learn to classify<br/>original vs. replaced
```

Sources: [run_pretraining.py:220-241]()

### Model Variants and Objectives

The pre-training pipeline supports multiple training objectives:

| Objective | Description | Configuration |
|-----------|-------------|---------------|
| ELECTRA | Generator creates replacements, discriminator identifies them | `"electra_objective": true` |
| Electric | Energy-based variant of ELECTRA | `"electric_objective": true` |
| MLM (BERT) | Standard masked language modeling | Both objectives set to false |

It also supports different generator configurations:

| Generator Type | Description | Configuration |
|----------------|-------------|---------------|
| Small Generator | Smaller than discriminator | `"generator_hidden_size"` < 1.0 |
| Shared Generator | Same size as discriminator | `"untied_generator": false` |
| Two-Tower | Bidirectional generator | `"two_tower_generator": true` |

Sources: [run_pretraining.py:56-93]()

## Running Pre-training

The pre-training pipeline can be run using the `run_pretraining.py` script with appropriate arguments:

```
python3 run_pretraining.py --data-dir DATA_DIR --model-name MODEL_NAME [--hparams HPARAMS]
```

Where:
- `DATA_DIR`: Directory containing pre-training data and where model weights will be saved
- `MODEL_NAME`: Name for the model being trained
- `HPARAMS`: JSON string or path to JSON file with hyperparameters

### Training Workflow

```mermaid
flowchart TD
    A["run_pretraining.py"] --> B["train_or_eval()"]
    B --> C["model_fn_builder()"]
    C --> D["TPUEstimator"]
    
    E["pretrain_data.get_input_fn()"] --> D
    
    D --> F["PretrainingModel"]
    F --> G["Generator & Discriminator"]
    
    H["optimization.create_optimizer()"] --> I["Training Loop"]
    I --> J["Save Checkpoints"]
    
    K["Evaluation Metrics"] --> L["Masked LM Accuracy"]
    K --> M["Discriminator Accuracy"]
    K --> N["Discriminator AUC"]
```

Sources: [run_pretraining.py:392-436]()

### Training Models of Different Sizes

The pre-training pipeline supports multiple model sizes through configuration parameters:

| Model Size | Hidden Size | Layers | Parameters | Configuration |
|------------|-------------|--------|------------|---------------|
| Small | 256 | 12 | 14M | `"model_size": "small"` |
| Base | 768 | 12 | 110M | `"model_size": "base"` |
| Large | 1024 | 24 | 335M | `"model_size": "large"` |

Example command for pre-training a small model:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name electra_small_owt --hparams '{"model_size": "small"}'
```

For debugging or quick experimentation, you can use:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name debug --hparams '{"debug": true}'
```

Sources: [README.md:70-85]()

## Performance Monitoring and Evaluation

During pre-training, the pipeline tracks various metrics:

| Metric | Description |
|--------|-------------|
| `masked_lm_accuracy` | Accuracy of the generator on masked tokens |
| `sampled_masked_lm_accuracy` | Accuracy of sampled tokens on masked positions |
| `disc_accuracy` | Accuracy of the discriminator |
| `disc_auc` | Area under ROC curve for discriminator predictions |
| `disc_precision` | Precision of discriminator |
| `disc_recall` | Recall of discriminator |

You can evaluate a pre-trained model without further training using:

```
python3 run_pretraining.py --data-dir $DATA_DIR --model-name MODEL_NAME --hparams '{"do_train": false, "do_eval": true}'
```

This will compute and output the evaluation metrics for the model.

Sources: [run_pretraining.py:131-162](), [run_pretraining.py:429-436]()

---

