<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 9 Reference · fetched 2026-11-24 -->

# Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [filter_unlabel.py](filter_unlabel.py)
- [main.py](main.py)

</details>



This page provides technical reference documentation for the Noisy Student Training codebase, including command-line arguments, directory structures, file formats, and shell scripts. Use this section as a quick lookup guide when configuring experiments or debugging issues.

**Scope**: This reference covers the command-line interface, data organization, and script usage. For conceptual explanations of the training algorithm, see [Core Concepts](#3). For workflow tutorials, see [SVHN Workflow](#4) and [ImageNet Workflow](#5).

The reference documentation is organized into three subsections:
- [Command-Line Arguments](#9.1) - Complete flag reference for `main.py`, `filter_unlabel.py`, and `predict_label.py`
- [Directory Structure and File Formats](#9.2) - Expected directory layouts, file naming conventions, and data formats
- [Shell Script Reference](#9.3) - Quick guide to all shell scripts and their purposes

---

## Configuration System Overview

The Noisy Student codebase uses a multi-layered configuration system consisting of command-line flags, shell script wrappers, and JSON configuration files for runtime data exchange.

### Configuration Architecture

```mermaid
graph TB
    subgraph "User Interface Layer"
        USER["User Input"]
        SHELL_SCRIPTS["Shell Scripts<br/>run.sh, train.sh, predict.sh, etc."]
    end
    
    subgraph "Flag Processing Layer"
        MAIN_FLAGS["main.py FLAGS<br/>absl.flags.FLAGS"]
        FILTER_FLAGS["filter_unlabel.py FLAGS<br/>absl.flags.FLAGS"]
        PREDICT_FLAGS["predict_label.py FLAGS<br/>absl.flags.FLAGS"]
    end
    
    subgraph "Runtime Configuration Files"
        FLAGS_JSON["FLAGS.json<br/>Training config snapshot"]
        THRESHOLD_JSON["threshold.json<br/>Per-class confidence cutoffs"]
        PRELIM_STATS["prelim_stats_*.json<br/>Preliminary statistics"]
        INFO_FILES["info-*.txt<br/>Image count metadata"]
    end
    
    subgraph "Execution Modules"
        MODEL_FN["model_fn()<br/>Training/eval logic"]
        FILTER_MAIN["filter_unlabel main()<br/>Filtering logic"]
        PREDICT_RUN["run_prediction()<br/>Prediction logic"]
    end
    
    USER --> SHELL_SCRIPTS
    SHELL_SCRIPTS --> MAIN_FLAGS
    SHELL_SCRIPTS --> FILTER_FLAGS
    SHELL_SCRIPTS --> PREDICT_FLAGS
    
    MAIN_FLAGS --> MODEL_FN
    MAIN_FLAGS --> FLAGS_JSON
    
    FILTER_FLAGS --> FILTER_MAIN
    FILTER_MAIN --> THRESHOLD_JSON
    FILTER_MAIN --> PRELIM_STATS
    
    PREDICT_FLAGS --> PREDICT_RUN
    PREDICT_RUN --> INFO_FILES
    
    THRESHOLD_JSON --> FILTER_MAIN
    PRELIM_STATS --> FILTER_MAIN
    INFO_FILES --> FILTER_MAIN
    
    style MAIN_FLAGS fill:#f9f9f9
    style FILTER_FLAGS fill:#f9f9f9
    style PREDICT_FLAGS fill:#f9f9f9
```

**Sources**: [main.py:40-292](), [filter_unlabel.py:31-95]()

---

## Flag Categories

The command-line flags are organized into functional categories. Understanding these categories helps in configuring experiments efficiently.

### main.py Flag Categories

```mermaid
graph LR
    subgraph "main.py Flags"
        EXPERIMENT["Experiment Flags<br/>--task_name<br/>--model_dir<br/>--mode<br/>--train_steps"]
        
        INFRA["Infrastructure Flags<br/>--use_tpu<br/>--tpu<br/>--num_tpu_cores<br/>--iterations_per_loop"]
        
        MODEL["Model Flags<br/>--model_name<br/>--dropout_rate<br/>--stochastic_depth_rate<br/>--depth_coefficient"]
        
        DATA["Data Flags<br/>--label_data_dir<br/>--unlabel_data_dir<br/>--num_train_images<br/>--input_image_size"]
        
        TRAINING["Training Flags<br/>--base_learning_rate<br/>--weight_decay<br/>--label_smoothing<br/>--train_batch_size"]
        
        NOISY["Noisy Student Flags<br/>--unlabel_ratio<br/>--teacher_model_path<br/>--teacher_softmax_temp<br/>--randaug_mag"]
    end
    
    EXPERIMENT --> model_fn
    INFRA --> TPUEstimator
    MODEL --> efficientnet_builder
    DATA --> data_input
    TRAINING --> utils.build_optimizer
    NOISY --> model_fn
    
    model_fn["model_fn()"]
    TPUEstimator["tf.estimator.tpu.TPUEstimator"]
    efficientnet_builder["efficientnet_builder.build_model()"]
    data_input["data_input.DataInput"]
    utils.build_optimizer["utils.build_optimizer()"]
```

**Sources**: [main.py:44-292]()

### filter_unlabel.py Flag Categories

```mermaid
graph LR
    subgraph "filter_unlabel.py Flags"
        PATH_FLAGS["Path Flags<br/>--input_dir<br/>--prediction_dir<br/>--output_dir<br/>--info_dir"]
        
        SHARD_FLAGS["Sharding Flags<br/>--num_shards<br/>--shard_id<br/>--total_replicas<br/>--task"]
        
        FILTER_FLAGS["Filtering Flags<br/>--num_image<br/>--min_threshold<br/>--max_prob<br/>--only_get_stats"]
        
        FORMAT_FLAGS["Format Flags<br/>--file_prefix<br/>--data_type<br/>--num_label_classes"]
    end
    
    PATH_FLAGS --> get_label_to_image_idx
    SHARD_FLAGS --> get_worker_id_list
    FILTER_FLAGS --> get_threshold
    FORMAT_FLAGS --> input_dataset
    
    get_label_to_image_idx["get_label_to_image_idx()"]
    get_worker_id_list["get_worker_id_list()"]
    get_threshold["get_threshold()"]
    input_dataset["input_dataset()"]
```

**Sources**: [filter_unlabel.py:33-95]()

---

## Common Configuration Patterns

The following table shows typical flag combinations for common use cases:

| Use Case | Key Flags | Example Values | Notes |
|----------|-----------|----------------|-------|
| **SVHN Online Training** | `--mode`<br/>`--unlabel_ratio`<br/>`--teacher_model_name` | `train`<br/>`1.0`<br/>`efficientnet-b0` | Teacher predicts on-the-fly |
| **SVHN Offline Training** | `--mode`<br/>`--unlabel_data_dir`<br/>`--teacher_model_path` | `train`<br/>`gs://bucket/unlabeled`<br/>`None` | Uses pre-filtered data |
| **ImageNet Training** | `--task_name`<br/>`--model_name`<br/>`--train_batch_size`<br/>`--unlabel_ratio` | `imagenet`<br/>`efficientnet-b7`<br/>`2048`<br/>`3.0` | Large-scale training |
| **Distributed Prediction** | `--mode`<br/>`--shard_id`<br/>`--num_shards` | `predict`<br/>`0-127`<br/>`128` | Parallelized across shards |
| **Statistics Collection** | `--only_get_stats`<br/>`--prelim_stats_dir` | `1`<br/>`gs://bucket/stats` | First phase of filtering |
| **Actual Filtering** | `--only_get_stats`<br/>`--num_image`<br/>`--min_threshold` | `0`<br/>`1300`<br/>`0.3` | Second phase of filtering |
| **Model Evaluation** | `--mode`<br/>`--eval_batch_size` | `eval`<br/>`8` | Uses moving average weights |

**Sources**: [main.py:72-76](), [main.py:361-365](), [filter_unlabel.py:80](), [filter_unlabel.py:53]()

---

## Flag Interaction Map

Some flags have dependencies or interactions with other flags. This diagram shows critical relationships:

```mermaid
graph TD
    task_name["--task_name"]
    model_name["--model_name"]
    unlabel_ratio["--unlabel_ratio"]
    teacher_model_name["--teacher_model_name"]
    use_tpu["--use_tpu"]
    train_batch_size["--train_batch_size"]
    only_get_stats["--only_get_stats"]
    shard_id["--shard_id"]
    
    task_name -->|"Sets defaults"| input_image_size["--input_image_size<br/>--num_label_classes<br/>--small_image_model"]
    
    model_name -->|"Determines"| dropout_rate["--dropout_rate<br/>--stochastic_depth_rate"]
    
    unlabel_ratio -->|"Requires"| unlabel_data_dir["--unlabel_data_dir"]
    
    teacher_model_name -->|"Requires"| teacher_model_path["--teacher_model_path"]
    
    use_tpu -->|"Enables"| transpose_input["--transpose_input<br/>--use_bfloat16<br/>--num_shards_per_group"]
    
    train_batch_size -->|"Scales"| base_learning_rate["--base_learning_rate"]
    
    only_get_stats -->|"Controls"| filtering_phase["Filtering Phase<br/>Stats vs Actual"]
    
    shard_id -->|"When 0"| master_job["is_master_job()<br/>Threshold calculation"]
    
    style input_image_size fill:#f9f9f9
    style dropout_rate fill:#f9f9f9
    style unlabel_data_dir fill:#f9f9f9
    style teacher_model_path fill:#f9f9f9
    style transpose_input fill:#f9f9f9
    style base_learning_rate fill:#f9f9f9
    style filtering_phase fill:#f9f9f9
    style master_job fill:#f9f9f9
```

**Sources**: [main.py:680-689](), [main.py:566-568](), [main.py:361-367](), [filter_unlabel.py:357-358]()

---

## Data Path Structure

The codebase expects specific directory structures for different data types. Understanding these conventions is critical for correct configuration.

### Training Data Paths

```mermaid
graph TD
    subgraph "Labeled Data Structure"
        LABEL_ROOT["label_data_dir"]
        LABEL_TRAIN["train-*-of-*<br/>TFRecord files"]
        LABEL_DEV["dev-*-of-*<br/>Validation set"]
        LABEL_TEST["test-*-of-*<br/>Test set (SVHN only)"]
        
        LABEL_ROOT --> LABEL_TRAIN
        LABEL_ROOT --> LABEL_DEV
        LABEL_ROOT --> LABEL_TEST
    end
    
    subgraph "Unlabeled Data Structure"
        UNLABEL_ROOT["unlabel_data_dir"]
        UNLABEL_TRAIN["train-*-of-*<br/>Unlabeled TFRecords"]
        UNLABEL_PROBS["Probability annotations<br/>(optional)"]
        
        UNLABEL_ROOT --> UNLABEL_TRAIN
        UNLABEL_ROOT --> UNLABEL_PROBS
    end
    
    subgraph "Model Checkpoint Structure"
        MODEL_ROOT["model_dir"]
        CKPT_FILES["model.ckpt-*<br/>Checkpoint files"]
        FLAGS_FILE["FLAGS.json<br/>Configuration snapshot"]
        EVENTS["events.out.tfevents.*<br/>TensorBoard logs"]
        
        MODEL_ROOT --> CKPT_FILES
        MODEL_ROOT --> FLAGS_FILE
        MODEL_ROOT --> EVENTS
    end
```

**Sources**: [main.py:49-51](), [main.py:215](), [main.py:54-56]()

### Prediction and Filtering Paths

```mermaid
graph TD
    subgraph "Prediction Output Structure"
        PRED_ROOT["prediction_dir"]
        PRED_FILES["train-pred-*.5d-of-*.5d-*.5d<br/>Prediction TFRecords"]
        INFO_FILES["train-info-*.5d-of-*.5d-*.5d<br/>Metadata files"]
        
        PRED_ROOT --> PRED_FILES
        PRED_ROOT --> INFO_FILES
    end
    
    subgraph "Filtering Input/Output"
        FILTER_IN["input_dir<br/>Original unlabeled data"]
        FILTER_PRED["prediction_dir<br/>Teacher predictions"]
        FILTER_INFO["info_dir<br/>Image count metadata"]
        FILTER_PRELIM["prelim_stats_dir<br/>Preliminary statistics"]
        FILTER_OUT["output_dir"]
        
        FILTER_OUT_DATA["data/train-*-*.5d-of-*.5d<br/>Filtered TFRecords"]
        FILTER_OUT_SAMPLES["samples/<uid>/image_*.jpeg<br/>Sample images"]
        FILTER_OUT_STATS["stats/stats_*.5d_*.json<br/>Final statistics"]
        FILTER_OUT_THRESH["threshold.json<br/>Confidence cutoffs"]
        
        FILTER_IN --> filter_process["Filtering Process"]
        FILTER_PRED --> filter_process
        FILTER_INFO --> filter_process
        FILTER_PRELIM --> filter_process
        
        filter_process --> FILTER_OUT
        FILTER_OUT --> FILTER_OUT_DATA
        FILTER_OUT --> FILTER_OUT_SAMPLES
        FILTER_OUT --> FILTER_OUT_STATS
        FILTER_OUT --> FILTER_OUT_THRESH
    end
```

**Sources**: [filter_unlabel.py:33-41](), [filter_unlabel.py:298-300]()

---

## File Naming Conventions

The codebase uses specific file naming patterns for sharded data and metadata:

### Standard Naming Patterns

| File Type | Pattern | Example | Description |
|-----------|---------|---------|-------------|
| **TFRecord Shard** | `{prefix}-{shard_id}-of-{num_shards}` | `train-00042-of-01024` | Standard TFRecord format |
| **Prediction Output** | `train-pred-%.5d-of-%.5d-%.5d` | `train-pred-00042-of-00128-00003` | shard_id, num_shards, worker_id |
| **Info Metadata** | `train-info-%.5d-of-%.5d-%.5d` | `train-info-00042-of-00128-00003` | Matches prediction pattern |
| **Preliminary Stats** | `prelim_stats_%.5d_%d.json` | `prelim_stats_00042_0.json` | shard_id, task_id |
| **Final Stats** | `stats_%.5d_%d.json` | `stats_00042_0.json` | shard_id, task_id |
| **Checkpoint** | `model.ckpt-{step}` | `model.ckpt-109474` | TensorFlow checkpoint |
| **Sample Images** | `image_{shard}_{task}_{cnt}_{prob:.2f}.jpeg` | `image_42_0_1234_0.87.jpeg` | Filtered samples |

**Sources**: [filter_unlabel.py:108-109](), [filter_unlabel.py:144-146](), [filter_unlabel.py:269-270](), [filter_unlabel.py:405](), [filter_unlabel.py:590]()

---

## JSON Configuration File Formats

The system generates and consumes several JSON files during the filtering and training process.

### FLAGS.json Format

Generated during training to record the exact configuration used:

```json
{
  "task_name": "imagenet",
  "model_name": "efficientnet-b7",
  "train_batch_size": 2048,
  "base_learning_rate": 0.016,
  "unlabel_ratio": 3.0,
  "teacher_model_name": "efficientnet-b7",
  "randaug_mag": 27,
  "train_steps": 109474,
  "...": "all other flags"
}
```

**Sources**: [main.py:695-697]()

### threshold.json Format

Generated by the master job during filtering to specify per-class confidence thresholds:

```json
{
  "n01440764": [0.85, 2547],
  "n01443537": [0.82, 1876],
  "n01484850": [0.78, 2134],
  "...": "threshold and total_image for each class UID"
}
```

The tuple format is `[confidence_threshold, total_images_above_threshold]`.

**Sources**: [filter_unlabel.py:475-477]()

### prelim_stats_*.json Format

Generated by each worker during the first statistics collection phase:

```json
{
  "n01440764": [[0.00, 0], [0.01, 5], [0.02, 12], "..."],
  "n01443537": [[0.00, 0], [0.01, 3], [0.02, 8], "..."],
  "...": "counts at each probability threshold for each class"
}
```

Each entry contains `[probability_threshold, count_at_threshold]` pairs.

**Sources**: [filter_unlabel.py:420-424]()

### info-*.txt Format

JSON file containing metadata about prediction outputs:

```json
{
  "image_num": 12547
}
```

**Sources**: [filter_unlabel.py:147-148]()

---

## Mode-Specific Configurations

Different execution modes require specific flag combinations:

### Training Mode Configuration

```mermaid
graph LR
    subgraph "mode=train"
        TRAIN_REQ["Required Flags"]
        TRAIN_OPT["Optional Flags"]
        
        TRAIN_REQ --> label_data_dir
        TRAIN_REQ --> model_dir
        TRAIN_REQ --> model_name
        
        TRAIN_OPT --> unlabel_data_dir
        TRAIN_OPT --> teacher_model_path
        TRAIN_OPT --> init_model_path
        
        label_data_dir["--label_data_dir"]
        model_dir["--model_dir"]
        model_name["--model_name"]
        unlabel_data_dir["--unlabel_data_dir<br/>(for semi-supervised)"]
        teacher_model_path["--teacher_model_path<br/>(for online prediction)"]
        init_model_path["--init_model_path<br/>(for initialization)"]
    end
    
    subgraph "Execution"
        train_fn["est.train()<br/>TPUEstimator.train()"]
    end
    
    model_dir --> train_fn
    label_data_dir --> train_fn
```

**Sources**: [main.py:782-786]()

### Evaluation Mode Configuration

```mermaid
graph LR
    subgraph "mode=eval"
        EVAL_REQ["Required Flags"]
        
        EVAL_REQ --> label_data_dir_eval
        EVAL_REQ --> model_dir_eval
        EVAL_REQ --> num_eval_images
        
        label_data_dir_eval["--label_data_dir"]
        model_dir_eval["--model_dir<br/>(with checkpoints)"]
        num_eval_images["--num_eval_images<br/>--num_test_images"]
    end
    
    subgraph "Execution"
        eval_fn["est.evaluate()<br/>Uses EMA weights"]
    end
    
    model_dir_eval --> eval_fn
    label_data_dir_eval --> eval_fn
```

**Sources**: [main.py:787-805]()

### Prediction Mode Configuration

```mermaid
graph LR
    subgraph "mode=predict"
        PRED_REQ["Required Flags"]
        
        PRED_REQ --> unlabel_data_dir_pred
        PRED_REQ --> model_dir_pred
        PRED_REQ --> prediction_dir
        
        unlabel_data_dir_pred["--unlabel_data_dir"]
        model_dir_pred["--model_dir<br/>(with checkpoint)"]
        prediction_dir["Implicit in predict_label.py"]
    end
    
    subgraph "Execution"
        pred_fn["run_prediction()<br/>Distributed across shards"]
    end
    
    model_dir_pred --> pred_fn
    unlabel_data_dir_pred --> pred_fn
```

**Sources**: [main.py:806-807]()

---

## Sharding and Parallelization

The filtering and prediction systems use a two-level sharding strategy:

### Sharding Architecture

```mermaid
graph TD
    subgraph "Data Sharding"
        TOTAL_DATA["Total Unlabeled Dataset"]
        
        SHARD_0["Shard 0<br/>--shard_id=0"]
        SHARD_1["Shard 1<br/>--shard_id=1"]
        SHARD_N["Shard 127<br/>--shard_id=127"]
        
        TOTAL_DATA --> SHARD_0
        TOTAL_DATA --> SHARD_1
        TOTAL_DATA --> SHARD_N
    end
    
    subgraph "Worker Replication"
        SHARD_0 --> WORKER_0_0["Worker 0<br/>--task=0"]
        SHARD_0 --> WORKER_0_1["Worker 1<br/>--task=1"]
        SHARD_0 --> WORKER_0_R["Worker R-1<br/>--task=R-1"]
    end
    
    subgraph "Coordination"
        WORKER_0_0 -->|"Write"| PRELIM_0_0["prelim_stats_00000_0.json"]
        WORKER_0_1 -->|"Write"| PRELIM_0_1["prelim_stats_00000_1.json"]
        
        MASTER["Master Job<br/>shard_id=0, task=0"]
        
        PRELIM_0_0 -->|"Aggregate"| MASTER
        PRELIM_0_1 -->|"Aggregate"| MASTER
        
        MASTER -->|"Write"| THRESHOLD["threshold.json"]
        
        THRESHOLD -->|"Read by all"| WORKER_0_0
        THRESHOLD -->|"Read by all"| WORKER_0_1
    end
    
    style MASTER fill:#f9f9f9
    style THRESHOLD fill:#f9f9f9
```

**Sources**: [filter_unlabel.py:357-358](), [filter_unlabel.py:426-442](), [filter_unlabel.py:121-133]()

---

## Critical Flag Defaults

Some flags have defaults that significantly impact behavior:

| Flag | Default | Impact if Changed | Location |
|------|---------|-------------------|----------|
| `--num_shards` | `128` | Controls parallelism level | [filter_unlabel.py:44]() |
| `--num_image` | `1300` | Per-class target for filtering | [filter_unlabel.py:53]() |
| `--unlabel_ratio` | `0` | Disables semi-supervised learning | [main.py:218]() |
| `--teacher_softmax_temp` | `-1` | Uses hard labels instead of soft | [main.py:222-224]() |
| `--randaug_mag` | `27` | Controls augmentation strength | [main.py:256]() |
| `--moving_average_decay` | `0.9999` | EMA for evaluation weights | [main.py:179]() |
| `--label_smoothing` | `0.1` | Smoothing for cross-entropy loss | [main.py:187]() |
| `--use_bfloat16` | `True` | Mixed precision training | [main.py:169-171]() |
| `--transpose_input` | `True` | TPU optimization | [main.py:165]() |
| `--iterations_per_loop` | `1000` | TPU training loop size | [main.py:147-152]() |

**Sources**: [main.py:165-292](), [filter_unlabel.py:44-95]()

---

## Next Steps

For detailed information on specific configuration aspects:
- See [Command-Line Arguments](#9.1) for complete flag documentation
- See [Directory Structure and File Formats](#9.2) for detailed path specifications
- See [Shell Script Reference](#9.3) for script usage patterns

For understanding how to use these configurations in practice:
- See [SVHN Workflow](#4) for small-scale examples
- See [ImageNet Workflow](#5) for large-scale examples
- See [Hyperparameter Configuration](#8.3) for tuning guidance

---

