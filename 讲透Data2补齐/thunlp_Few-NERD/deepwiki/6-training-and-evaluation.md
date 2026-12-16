<!-- source: DeepWiki mcp.deepwiki.com · repo thunlp/Few-NERD · page 6 Training and Evaluation · fetched 2026-11-22 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [run_supervised.py](run_supervised.py)
- [train_demo.py](train_demo.py)
- [util/metric.py](util/metric.py)

</details>



This page documents the training and evaluation procedures for the Few-NERD system, covering both few-shot learning and supervised training approaches. The system provides two main training pathways: few-shot learning via episodic training for N-way K-shot scenarios, and traditional supervised learning for standard NER tasks.

For information about the specific model architectures used during training, see [Models](#5). For details about data preparation and episode sampling, see [Data Management](#3).

## Training Workflow Overview

The Few-NERD system supports two distinct training workflows that share common evaluation infrastructure but differ in their data handling and learning approaches.

### Training Pipeline Architecture

```mermaid
graph TB
    subgraph "Few-shot Training Path"
        TRAIN_DEMO["train_demo.py:main()"]
        FSNF["FewShotNERFramework"]
        EPISODE_LOADER["get_loader() with N-way K-shot"]
        FS_MODELS["Proto/NNShot/StructShot Models"]
    end
    
    subgraph "Supervised Training Path"
        RUN_SUP["run_supervised.py:main()"]
        BERT_MODEL["BertForTokenClassification"]
        STANDARD_LOADER["load_and_cache_examples()"]
        SUP_TRAIN["train() function"]
    end
    
    subgraph "Shared Evaluation"
        METRICS["Metrics class"]
        ENTITY_EVAL["metrics_by_entity()"]
        ERROR_ANALYSIS["Type error analysis"]
    end
    
    subgraph "Data Sources"
        RAW_DATA["Raw text files (train.txt, dev.txt, test.txt)"]
        EPISODE_DATA["Pre-sampled episodes (train_N_K.jsonl)"]
    end
    
    RAW_DATA --> EPISODE_LOADER
    EPISODE_DATA --> EPISODE_LOADER
    RAW_DATA --> STANDARD_LOADER
    
    TRAIN_DEMO --> FSNF
    EPISODE_LOADER --> FSNF
    FSNF --> FS_MODELS
    
    RUN_SUP --> SUP_TRAIN
    STANDARD_LOADER --> SUP_TRAIN
    SUP_TRAIN --> BERT_MODEL
    
    FS_MODELS --> METRICS
    BERT_MODEL --> METRICS
    METRICS --> ENTITY_EVAL
    METRICS --> ERROR_ANALYSIS
```

Sources: [train_demo.py:24-186](), [run_supervised.py:307-519](), [util/metric.py:1-146]()

## Few-shot Training

Few-shot training is orchestrated by the `train_demo.py` script, which implements episodic training for N-way K-shot scenarios. The training process uses the `FewShotNERFramework` to coordinate model training, validation, and testing.

### Command Line Configuration

The training script accepts extensive command-line arguments to configure the few-shot learning setup:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `--mode` | `inter` | Training mode: `inter`, `intra`, or `supervised` |
| `--N` | `2` | N-way: number of entity classes per episode |
| `--K` | `2` | K-shot: number of support examples per class |
| `--Q` | `3` | Number of query examples per class |
| `--model` | `proto` | Model type: `proto`, `nnshot`, or `structshot` |
| `--batch_size` | `4` | Batch size for training |
| `--train_iter` | `600` | Number of training iterations |
| `--lr` | `1e-4` | Learning rate |

Sources: [train_demo.py:25-87]()

### Model Selection and Initialization

The training script supports three model architectures, each with specific initialization requirements:

```mermaid
graph TB
    subgraph "Model Selection Logic"
        MODEL_ARG["--model argument"]
        PROTO_CHECK["model == 'proto'"]
        NN_CHECK["model == 'nnshot'"]
        STRUCT_CHECK["model == 'structshot'"]
    end
    
    subgraph "Model Instantiation"
        PROTO_INIT["Proto(word_encoder, dot=opt.dot)"]
        NN_INIT["NNShot(word_encoder, dot=opt.dot)"]
        STRUCT_INIT["NNShot + viterbi=True"]
    end
    
    subgraph "Framework Configuration"
        STANDARD_FRAMEWORK["FewShotNERFramework(train_loader, val_loader, test_loader)"]
        VITERBI_FRAMEWORK["FewShotNERFramework(..., viterbi=True, tau=opt.tau)"]
    end
    
    MODEL_ARG --> PROTO_CHECK
    MODEL_ARG --> NN_CHECK
    MODEL_ARG --> STRUCT_CHECK
    
    PROTO_CHECK --> PROTO_INIT
    NN_CHECK --> NN_INIT
    STRUCT_CHECK --> STRUCT_INIT
    
    PROTO_INIT --> STANDARD_FRAMEWORK
    NN_INIT --> STANDARD_FRAMEWORK
    STRUCT_INIT --> VITERBI_FRAMEWORK
```

Sources: [train_demo.py:141-154]()

### Training Execution Flow

The training process follows a structured workflow managed by the `FewShotNERFramework`:

```mermaid
graph TB
    subgraph "Training Preparation"
        SEED_SET["set_seed(opt.seed)"]
        ENCODER_INIT["BERTWordEncoder(pretrain_ckpt)"]
        DATA_LOAD["get_loader() for train/val/test"]
        MODEL_INIT["Model initialization"]
    end
    
    subgraph "Training Loop"
        FRAMEWORK_TRAIN["framework.train()"]
        VAL_STEP["Validation every val_step"]
        CHECKPOINT_SAVE["Save checkpoint"]
        WARMUP["Warmup: 10% of train_iter"]
    end
    
    subgraph "Final Evaluation"
        FRAMEWORK_EVAL["framework.eval()"]
        METRICS_CALC["precision, recall, f1"]
        ERROR_ANALYSIS["fp, fn, within, outer"]
    end
    
    SEED_SET --> ENCODER_INIT
    ENCODER_INIT --> DATA_LOAD
    DATA_LOAD --> MODEL_INIT
    MODEL_INIT --> FRAMEWORK_TRAIN
    
    FRAMEWORK_TRAIN --> VAL_STEP
    VAL_STEP --> CHECKPOINT_SAVE
    CHECKPOINT_SAVE --> FRAMEWORK_EVAL
    
    FRAMEWORK_EVAL --> METRICS_CALC
    METRICS_CALC --> ERROR_ANALYSIS
```

Sources: [train_demo.py:102-183]()

## Supervised Training

Supervised training uses the `run_supervised.py` script, which implements traditional NER training with BERT-based models. This approach follows standard supervised learning practices rather than episodic training.

### Supervised Training Configuration

The supervised training script requires different parameters focused on traditional training settings:

| Parameter | Description |
|-----------|-------------|
| `--data_dir` | Directory containing train.txt, dev.txt, test.txt |
| `--model_type` | Model type (typically "bert") |
| `--model_name_or_path` | Pre-trained model path or name |
| `--output_dir` | Output directory for checkpoints |
| `--num_train_epochs` | Number of training epochs |
| `--per_gpu_train_batch_size` | Batch size per GPU |
| `--learning_rate` | Learning rate for AdamW optimizer |

Sources: [run_supervised.py:310-388]()

### Supervised Training Pipeline

```mermaid
graph TB
    subgraph "Data Processing"
        READ_EXAMPLES["read_examples_from_file()"]
        CONVERT_FEATURES["convert_examples_to_features()"]
        TENSOR_DATASET["TensorDataset creation"]
        CACHE_FEATURES["Cached features file"]
    end
    
    subgraph "Model Setup"
        BERT_CONFIG["BertConfig.from_pretrained()"]
        BERT_MODEL["BertForTokenClassification"]
        OPTIMIZER["AdamW optimizer"]
        SCHEDULER["Linear warmup scheduler"]
    end
    
    subgraph "Training Loop"
        TRAIN_FUNC["train() function"]
        FORWARD_PASS["model(**inputs)"]
        LOSS_CALC["CrossEntropyLoss"]
        BACKWARD_PASS["loss.backward()"]
        EVAL_DURING["evaluate() during training"]
    end
    
    READ_EXAMPLES --> CONVERT_FEATURES
    CONVERT_FEATURES --> TENSOR_DATASET
    TENSOR_DATASET --> CACHE_FEATURES
    
    BERT_CONFIG --> BERT_MODEL
    BERT_MODEL --> OPTIMIZER
    OPTIMIZER --> SCHEDULER
    
    SCHEDULER --> TRAIN_FUNC
    TRAIN_FUNC --> FORWARD_PASS
    FORWARD_PASS --> LOSS_CALC
    LOSS_CALC --> BACKWARD_PASS
    BACKWARD_PASS --> EVAL_DURING
```

Sources: [run_supervised.py:59-191](), [run_supervised.py:262-304]()

### Model Training and Checkpointing

The supervised training function implements standard PyTorch training patterns with checkpoint management:

```mermaid
graph TB
    subgraph "Training Configuration"
        BATCH_SIZE["args.train_batch_size"]
        TOTAL_STEPS["t_total calculation"]
        GRAD_ACCUM["gradient_accumulation_steps"]
        FP16_SETUP["Mixed precision with apex"]
    end
    
    subgraph "Training Execution"
        EPOCH_LOOP["for epoch in range(num_train_epochs)"]
        BATCH_LOOP["for batch in train_dataloader"]
        LOSS_BACKWARD["loss.backward()"]
        OPTIMIZER_STEP["optimizer.step()"]
        SCHEDULER_STEP["scheduler.step()"]
    end
    
    subgraph "Checkpoint Management"
        BEST_METRIC["Track best F1 score"]
        SAVE_BEST["Save checkpoint-best"]
        SAVE_STEPS["Save every save_steps"]
        EVAL_STEPS["Evaluate every logging_steps"]
    end
    
    BATCH_SIZE --> TOTAL_STEPS
    TOTAL_STEPS --> GRAD_ACCUM
    GRAD_ACCUM --> FP16_SETUP
    
    FP16_SETUP --> EPOCH_LOOP
    EPOCH_LOOP --> BATCH_LOOP
    BATCH_LOOP --> LOSS_BACKWARD
    LOSS_BACKWARD --> OPTIMIZER_STEP
    OPTIMIZER_STEP --> SCHEDULER_STEP
    
    SCHEDULER_STEP --> BEST_METRIC
    BEST_METRIC --> SAVE_BEST
    SAVE_BEST --> SAVE_STEPS
    SAVE_STEPS --> EVAL_STEPS
```

Sources: [run_supervised.py:112-190]()

## Evaluation Metrics

Both training approaches use entity-level evaluation metrics implemented in the `Metrics` class. The evaluation system provides comprehensive analysis including error categorization for fine-grained understanding of model performance.

### Entity-Level Metrics Computation

The `Metrics` class implements entity-level precision, recall, and F1 calculation:

```mermaid
graph TB
    subgraph "Span Detection"
        GET_SPANS["__get_class_span_dict__()"]
        CLASS_SPANS["Extract entity spans by class"]
        SPAN_POSITIONS["(start_pos, end_pos) tuples"]
    end
    
    subgraph "Count Calculation"
        PRED_CNT["__get_cnt__(pred_spans)"]
        LABEL_CNT["__get_cnt__(label_spans)"]
        CORRECT_CNT["__get_intersect_by_entity__()"]
    end
    
    subgraph "Metrics Calculation"
        PRECISION["correct_cnt / (pred_cnt + 1e-8)"]
        RECALL["correct_cnt / (label_cnt + 1e-8)"]
        F1["2 * precision * recall / (precision + recall)"]
    end
    
    GET_SPANS --> CLASS_SPANS
    CLASS_SPANS --> SPAN_POSITIONS
    
    SPAN_POSITIONS --> PRED_CNT
    SPAN_POSITIONS --> LABEL_CNT
    SPAN_POSITIONS --> CORRECT_CNT
    
    PRED_CNT --> PRECISION
    LABEL_CNT --> RECALL
    CORRECT_CNT --> PRECISION
    CORRECT_CNT --> RECALL
    
    PRECISION --> F1
    RECALL --> F1
```

Sources: [util/metric.py:10-49](), [util/metric.py:132-144]()

### Error Analysis Categories

The evaluation system provides detailed error analysis with four categories of prediction errors:

| Error Type | Description | Method |
|------------|-------------|---------|
| False Positive (fp) | Predicted entities that don't exist | Counted in overall metrics |
| False Negative (fn) | Missed entities that should be predicted | Counted in overall metrics |
| Within-type Error | Correct span and coarse type, wrong fine-grained type | `__get_wrong_within_span__()` |
| Outer-type Error | Correct span, wrong coarse type | `__get_wrong_outer_span__()` |

Sources: [util/metric.py:81-107]()

### Evaluation Integration

Both training systems integrate evaluation through different mechanisms but produce comparable metrics:

```mermaid
graph TB
    subgraph "Few-shot Evaluation"
        FS_EVAL["framework.eval()"]
        FS_ITER["test_iter iterations"]
        FS_METRICS["Return precision, recall, f1, fp, fn, within, outer"]
    end
    
    subgraph "Supervised Evaluation"
        SUP_EVAL["evaluate() function"]
        SUP_BATCH["Batch-wise evaluation"]
        SUP_METRICS["metrics_by_entity()"]
        SUP_SEQEVAL["seqeval compatibility"]
    end
    
    subgraph "Shared Metric Logic"
        ENTITY_SPANS["Entity span extraction"]
        COUNT_METRICS["Count correct/predicted/gold"]
        FINAL_SCORES["Precision/Recall/F1 calculation"]
    end
    
    FS_EVAL --> FS_ITER
    FS_ITER --> FS_METRICS
    
    SUP_EVAL --> SUP_BATCH
    SUP_BATCH --> SUP_METRICS
    SUP_METRICS --> SUP_SEQEVAL
    
    FS_METRICS --> ENTITY_SPANS
    SUP_SEQEVAL --> ENTITY_SPANS
    ENTITY_SPANS --> COUNT_METRICS
    COUNT_METRICS --> FINAL_SCORES
```

Sources: [train_demo.py:181-183](), [run_supervised.py:193-259](), [util/metric.py:132-144]()

---

