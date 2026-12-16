<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 4 Training and Fine-tuning · fetched 2026-11-24 -->

# Training and Fine-tuning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides a comprehensive guide to the training and fine-tuning workflows for ByT5 models. It covers the core infrastructure, command-line interface, configuration system, and key hyperparameters used for both pre-training and fine-tuning. For detailed step-by-step instructions on specific workflows, see [Pre-training Workflow](#4.1) and [Fine-tuning Workflow](#4.2). For information about the model architecture configurations themselves, see [Model Architecture Configurations](#5.2).

---

## Core Infrastructure

ByT5 training and fine-tuning both rely on the same foundational infrastructure provided by the T5 library. The main entry point is `t5.models.mesh_transformer_main`, which orchestrates distributed training on Cloud TPUs.

### Execution Flow

```mermaid
graph TB
    User["User Command"]
    CTPU["ctpu up<br/>TPU Provisioning"]
    MeshMain["t5.models.mesh_transformer_main<br/>Main Training Script"]
    TaskImport["--module_import='byt5.tasks'<br/>Import Task Registry"]
    GinConfig["--gin_file='models/byt5.{size}.gin'<br/>Load Model Architecture"]
    GinParams["--gin_param<br/>Runtime Configuration"]
    
    subgraph "Configuration Inputs"
        TaskMix["MIXTURE_NAME<br/>Task or mixture to train on"]
        SeqLen["sequence_length<br/>Input/target lengths"]
        BatchSize["batch_size<br/>Tokens per batch"]
        LearningRate["learning_rate_schedule"]
        TrainSteps["train_steps<br/>Total training iterations"]
        InitCheckpoint["init_checkpoint<br/>Pre-trained weights (fine-tuning only)"]
    end
    
    subgraph "TPU Infrastructure"
        TPU["Cloud TPU Pod<br/>v3-256, v3-128, etc."]
        ModelDir["model_dir<br/>GCS checkpoint storage"]
        TFDSDir["t5_tfds_data_dir<br/>Dataset cache"]
    end
    
    User --> CTPU
    CTPU --> TPU
    User --> MeshMain
    MeshMain --> TaskImport
    MeshMain --> GinConfig
    MeshMain --> GinParams
    
    GinParams --> TaskMix
    GinParams --> SeqLen
    GinParams --> BatchSize
    GinParams --> LearningRate
    GinParams --> TrainSteps
    GinParams --> InitCheckpoint
    
    MeshMain --> TPU
    MeshMain --> ModelDir
    MeshMain --> TFDSDir
```

**Sources:** [README.md:15-95]()

### Command Structure

All training and fine-tuning commands follow this general structure:

```bash
python -m t5.models.mesh_transformer_main \
  --tpu="${TPU}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="models/byt5.{size}.gin" \
  --gin_param="MIXTURE_NAME = '${TASK}'" \
  --gin_param="utils.run.sequence_length = {...}" \
  --gin_param="utils.run.batch_size = (...)" \
  --gin_param="run.train_steps = ${STEPS}" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

**Sources:** [README.md:41-57](), [README.md:80-95]()

---

## TPU Infrastructure Setup

ByT5 training requires Cloud TPU infrastructure. The `ctpu` command provisions TPU resources:

```bash
ctpu up \
  --name=$TPU \
  --project=$PROJECT \
  --zone=$ZONE \
  --tpu-size=v3-256 \
  --tpu-only \
  --noconf
```

### TPU Topology Configuration

The TPU mesh shape must be specified to match the provisioned hardware:

| TPU Size | Topology Parameter | Typical Use Case |
|----------|-------------------|------------------|
| v3-8 | `v3-8` | Small model development/testing |
| v3-32 | `v3-32` | Small/Base model training |
| v3-128 | `v3-128` | Base/Large model training |
| v3-256 | `v3-256` | Large/XL model training (recommended) |
| v3-512 | `v3-512` | XL/XXL model training |

The topology is configured via gin parameter:

```bash
--gin_param="utils.tpu_mesh_shape.tpu_topology = 'v3-256'"
```

**Sources:** [README.md:36](), [README.md:53](), [README.md:86]()

---

## Configuration System

### Gin Configuration Files

ByT5 uses the Gin configuration framework for specifying model architectures. Five model size variants are available, each defined in a dedicated gin file:

| Model Size | Gin File | Parameters | Typical TPU Size |
|------------|----------|------------|------------------|
| Small | `models/byt5.small.gin` | 300M | v3-32 |
| Base | `models/byt5.base.gin` | 580M | v3-128 |
| Large | `models/byt5.large.gin` | 1.2B | v3-256 |
| XL | `models/byt5.xl.gin` | 3.7B | v3-256/v3-512 |
| XXL | `models/byt5.xxl.gin` | 13B | v3-512+ |

The gin file is loaded using:

```bash
--gin_file="models/byt5.large.gin"
```

For fine-tuning, the operative config from the pre-trained checkpoint is used instead:

```bash
--gin_file="${PRETRAINED_DIR}/operative_config.gin"
```

**Sources:** [README.md:46](), [README.md:85]()

### Runtime Gin Parameters

Key hyperparameters are specified as gin parameters at runtime:

```mermaid
graph LR
    subgraph "Task Configuration"
        MixtureName["MIXTURE_NAME<br/>Selects task/mixture from registry"]
    end
    
    subgraph "Sequence Configuration"
        SeqLength["utils.run.sequence_length<br/>{'inputs': N, 'targets': M}"]
        MaxDecode["Bitransformer.decode.max_decode_length<br/>Maximum output length during inference"]
    end
    
    subgraph "Training Configuration"
        BatchSize["utils.run.batch_size<br/>('tokens_per_batch', N)"]
        LRSchedule["utils.run.learning_rate_schedule<br/>@learning_rate_schedules.rsqrt_no_ramp_down"]
        TrainSteps["run.train_steps<br/>Total training iterations"]
        InitCheckpoint["utils.run.init_checkpoint<br/>Path to pre-trained checkpoint"]
    end
    
    subgraph "Hardware Configuration"
        ModelParallel["utils.tpu_mesh_shape.model_parallelism<br/>Degree of model parallelism"]
        TPUTopology["utils.tpu_mesh_shape.tpu_topology<br/>TPU hardware configuration"]
    end
```

**Sources:** [README.md:47-56](), [README.md:86-94]()

---

## Key Configuration Parameters

### Task and Mixture Selection

The `MIXTURE_NAME` parameter specifies which task or mixture to train on. This must match a registered name in the task registry (see [Task Registry](#3.1)):

```bash
--gin_param="MIXTURE_NAME = 'byt5_mc4'"              # Pre-training
--gin_param="MIXTURE_NAME = 'byt5_xnli_zeroshot'"    # Fine-tuning
```

**Sources:** [README.md:38](), [README.md:47](), [README.md:73](), [README.md:87]()

### Sequence Length Configuration

Sequence lengths specify the maximum number of bytes for inputs and targets. These values are task-specific and determined by dataset analysis (see [Sequence Length Analysis Utilities](#5.1)):

```bash
# Pre-training on mC4
--gin_param="utils.run.sequence_length = {'inputs': 1024, 'targets': 189}"

# Fine-tuning on XNLI
--gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}"
```

The `max_decode_length` parameter limits output generation during evaluation:

```bash
--eval_gin_param="Bitransformer.decode.max_decode_length = 56"
```

**Sources:** [README.md:48](), [README.md:93-94]()

### Batch Size

Batch size is specified as tokens per batch rather than examples per batch, allowing consistent memory usage across variable-length sequences:

```bash
--gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)"
```

A batch size of 1,048,576 tokens (1M tokens) is standard for pre-training and fine-tuning on v3-256 TPUs.

**Sources:** [README.md:49](), [README.md:92]()

### Learning Rate Schedule

The learning rate schedule controls how the learning rate changes during training. For pre-training, the `rsqrt_no_ramp_down` schedule is used:

```bash
--gin_param="utils.run.learning_rate_schedule=@learning_rate_schedules.rsqrt_no_ramp_down"
```

**Sources:** [README.md:50]()

### Training Steps

The `train_steps` parameter specifies the total number of training iterations:

```bash
# Pre-training: 1 million steps
--gin_param="run.train_steps = 1000000"

# Fine-tuning: pre-training steps + fine-tuning steps
--gin_param="utils.run.train_steps=$((PRETRAINED_STEPS+FINETUNE_STEPS))"
```

For fine-tuning, the total is the sum of pre-training steps (1,000,000) and additional fine-tuning steps (varies by task, e.g., 262,144 for XNLI).

**Sources:** [README.md:51](), [README.md:75-76](), [README.md:88]()

### Model Parallelism

Model parallelism distributes the model across multiple TPU cores. For most configurations, model parallelism is set to 1:

```bash
--gin_param="utils.tpu_mesh_shape.model_parallelism = 1"
```

**Sources:** [README.md:52]()

---

## Checkpoint Management

### Pre-trained Checkpoints

Five pre-trained model checkpoints are available in Google Cloud Storage:

| Model Size | Checkpoint Path | Parameters |
|------------|----------------|------------|
| Small | `gs://t5-data/pretrained_models/byt5/small` | 300M |
| Base | `gs://t5-data/pretrained_models/byt5/base` | 580M |
| Large | `gs://t5-data/pretrained_models/byt5/large` | 1.2B |
| XL | `gs://t5-data/pretrained_models/byt5/xl` | 3.7B |
| XXL | `gs://t5-data/pretrained_models/byt5/xxl` | 13B |

**Sources:** [README.md:105-109]()

### Loading Pre-trained Checkpoints

For fine-tuning, specify the checkpoint path using the `init_checkpoint` parameter:

```bash
PRETRAINED_DIR=gs://t5-data/pretrained_models/byt5/large
PRETRAINED_STEPS=1000000

--gin_param="utils.run.init_checkpoint='${PRETRAINED_DIR}/model.ckpt-${PRETRAINED_STEPS}'"
```

The operative config from the pre-trained checkpoint should also be loaded:

```bash
--gin_file="${PRETRAINED_DIR}/operative_config.gin"
```

**Sources:** [README.md:74-75](), [README.md:85](), [README.md:89]()

### Saving Checkpoints

Training checkpoints are automatically saved to the specified `model_dir`:

```bash
--model_dir="${BUCKET}${TASK}"
```

**Sources:** [README.md:39](), [README.md:77]()

---

## Data Storage Configuration

### TFDS Cache Directory

TensorFlow Datasets are cached to avoid repeated downloads:

```bash
--t5_tfds_data_dir="${BUCKET}/t5-tfds"
```

This directory should be in Google Cloud Storage for TPU access.

**Sources:** [README.md:56](), [README.md:90]()

---

## Evaluation Configuration

### Evaluation Mode

For pre-training, perplexity evaluation is used:

```bash
--eval_mode="perplexity_eval"
--eval_gin_param="mesh_eval_dataset_fn.num_eval_examples = 10000"
```

**Sources:** [README.md:54-55]()

---

## Pre-training vs Fine-tuning Comparison

```mermaid
graph TB
    subgraph "Pre-training Characteristics"
        PT1["Task: byt5_mc4<br/>Large multilingual corpus"]
        PT2["Steps: 1,000,000"]
        PT3["Checkpoint: None<br/>Train from scratch"]
        PT4["Config: models/byt5.{size}.gin"]
        PT5["Evaluation: Perplexity"]
    end
    
    subgraph "Fine-tuning Characteristics"
        FT1["Task: Downstream task<br/>e.g., byt5_xnli_zeroshot"]
        FT2["Steps: 1,000,000 + task-specific<br/>e.g., 262,144 for XNLI"]
        FT3["Checkpoint: Pre-trained model<br/>gs://t5-data/pretrained_models/byt5/*"]
        FT4["Config: operative_config.gin<br/>From pre-trained checkpoint"]
        FT5["Evaluation: Task-specific metrics<br/>accuracy, BLEU, F1, etc."]
    end
    
    PT1 --> Comparison["Key Differences"]
    PT2 --> Comparison
    PT3 --> Comparison
    PT4 --> Comparison
    PT5 --> Comparison
    
    FT1 --> Comparison
    FT2 --> Comparison
    FT3 --> Comparison
    FT4 --> Comparison
    FT5 --> Comparison
```

| Aspect | Pre-training | Fine-tuning |
|--------|--------------|-------------|
| **Task** | `byt5_mc4` (multilingual mC4) | Downstream tasks (XNLI, PAWS-X, QA, etc.) |
| **Training Steps** | 1,000,000 from scratch | Variable (e.g., 262,144) added to 1,000,000 |
| **Initial Checkpoint** | None (random initialization) | Pre-trained ByT5 checkpoint |
| **Config Source** | `models/byt5.{size}.gin` | `${PRETRAINED_DIR}/operative_config.gin` |
| **Sequence Lengths** | `{'inputs': 1024, 'targets': 189}` | Task-specific (e.g., `{'inputs': 2048, 'targets': 56}`) |
| **Evaluation** | Perplexity on held-out mC4 | Task-specific metrics |
| **Purpose** | Learn general byte-level representations | Adapt to specific downstream tasks |

**Sources:** [README.md:26-95]()

---

## Workflow References

For detailed step-by-step instructions on specific workflows:

- **Pre-training**: See [Pre-training Workflow](#4.1) for comprehensive guidance on training ByT5 models from scratch on mC4, including TPU setup, hyperparameter selection, and evaluation.

- **Fine-tuning**: See [Fine-tuning Workflow](#4.2) for detailed instructions on adapting pre-trained ByT5 models to downstream tasks, including checkpoint loading and task-specific configurations.

**Sources:** [README.md:15-97]()

---

