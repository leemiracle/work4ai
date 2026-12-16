<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/byt5 · page 2 Getting Started · fetched 2026-11-24 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Purpose and Scope

This page provides practical instructions for setting up and running ByT5 models, including installation, accessing pre-trained checkpoints, and executing basic training and fine-tuning workflows. This guide covers the essential steps to reproduce experiments from the ByT5 paper.

For detailed information about the data pipeline system and task definitions, see [Data Pipeline System](#3). For comprehensive training configurations and hyperparameters, see [Training and Fine-tuning](#4). For configuration details, see [Configuration System](#5).

---

## Prerequisites and Installation

### Required Dependencies

ByT5 is built on top of the T5 (Text-to-Text Transfer Transformer) framework. The primary dependency is the `t5` library, which must be installed before using ByT5.

**Installation:**
```bash
pip install t5
```

The T5 library includes:
- `t5.models.mesh_transformer_main`: Main training/fine-tuning script
- `t5.data.preprocessors`: Data preprocessing utilities
- Mesh TensorFlow for distributed training
- Integration with TensorFlow Datasets

### Infrastructure Requirements

ByT5 training and fine-tuning require Google Cloud Platform resources:

| Component | Purpose | Configuration |
|-----------|---------|---------------|
| Cloud TPU | Distributed computation | v3-256 (256 cores) recommended |
| Google Cloud Storage | Model checkpoints and data | Bucket for storing outputs |
| TFDS Data Directory | Cached TensorFlow Datasets | GCS path for dataset caching |

### Execution Command Pattern

All ByT5 operations use the `t5.models.mesh_transformer_main` script with the required flag `--module_import="byt5.tasks"` to import ByT5-specific task definitions from [byt5/tasks.py:1-1500]().

**Sources:** [README.md:15-24]()

---

## Pre-trained Model Checkpoints

ByT5 provides five pre-trained model sizes, all trained on the mC4 multilingual corpus for 1 million steps. These checkpoints are hosted on Google Cloud Storage and can be directly loaded for fine-tuning.

### Available Model Sizes

| Model | Parameters | GCS Path | Console Link |
|-------|------------|----------|--------------|
| **ByT5-Small** | 300M | `gs://t5-data/pretrained_models/byt5/small` | [View](https://console.cloud.google.com/storage/browser/t5-data/pretrained_models/byt5/small/) |
| **ByT5-Base** | 580M | `gs://t5-data/pretrained_models/byt5/base` | [View](https://console.cloud.google.com/storage/browser/t5-data/pretrained_models/byt5/base/) |
| **ByT5-Large** | 1.2B | `gs://t5-data/pretrained_models/byt5/large` | [View](https://console.cloud.google.com/storage/browser/t5-data/pretrained_models/byt5/large/) |
| **ByT5-XL** | 3.7B | `gs://t5-data/pretrained_models/byt5/xl` | [View](https://console.cloud.google.com/storage/browser/t5-data/pretrained_models/byt5/xl/) |
| **ByT5-XXL** | 13B | `gs://t5-data/pretrained_models/byt5/xxl` | [View](https://console.cloud.google.com/storage/browser/t5-data/pretrained_models/byt5/xxl/) |

### Checkpoint Contents

Each checkpoint directory contains:
- `model.ckpt-1000000.*`: Model weights at 1M training steps
- `operative_config.gin`: Gin configuration used during pre-training
- Metadata files for model architecture

**Checkpoint Loading Pattern:**
```python
--gin_param="utils.run.init_checkpoint='gs://t5-data/pretrained_models/byt5/large/model.ckpt-1000000'"
```

**Sources:** [README.md:100-110]()

---

## Execution Workflow Overview

The following diagram illustrates how ByT5 execution flows from user commands through the T5 infrastructure to TPU computation.

**Diagram: ByT5 Execution Architecture**
```mermaid
graph TB
    User["User Command Line"]
    CTPU["ctpu up<br/>TPU Provisioning"]
    TPUInfra["Cloud TPU Infrastructure<br/>v3-256 topology"]
    
    MeshMain["t5.models.mesh_transformer_main<br/>Main Execution Script"]
    ModImport["--module_import='byt5.tasks'<br/>Import Flag"]
    
    TasksPy["byt5/tasks.py<br/>Task Registry Definitions"]
    SigmorphonPy["byt5/sigmorphon.py<br/>SIGMORPHON Tasks"]
    
    GinModel["models/byt5.large.gin<br/>Model Architecture Config"]
    GinParams["--gin_param Flags<br/>Runtime Configuration"]
    
    Checkpoint["gs://t5-data/pretrained_models/<br/>Pre-trained Checkpoints"]
    
    TFDS["TensorFlow Datasets<br/>mC4, XNLI, etc."]
    TFDSCache["--t5_tfds_data_dir<br/>Dataset Cache Location"]
    
    User -->|"Step 1: Provision"| CTPU
    CTPU --> TPUInfra
    
    User -->|"Step 2: Execute"| MeshMain
    MeshMain --> ModImport
    ModImport -->|"imports"| TasksPy
    ModImport -->|"imports"| SigmorphonPy
    
    MeshMain -->|"loads"| GinModel
    MeshMain -->|"applies"| GinParams
    MeshMain -->|"loads (fine-tuning only)"| Checkpoint
    
    TasksPy -->|"requests"| TFDS
    TFDS -->|"caches to"| TFDSCache
    
    MeshMain -->|"executes on"| TPUInfra
```

**Sources:** [README.md:30-95]()

---

## Training from Scratch

Training a ByT5 model from scratch involves pre-training on the mC4 multilingual corpus. This process requires significant computational resources and time (1 million steps).

### Training Command Structure

**Diagram: Training Command Flow**
```mermaid
graph LR
    EnvVars["Environment Variables<br/>PROJECT, ZONE, BUCKET, TPU"]
    CTPU["ctpu up<br/>--tpu-size=v3-256"]
    
    MainScript["python -m t5.models.mesh_transformer_main"]
    
    TPUConfig["TPU Configuration<br/>--tpu, --gcp_project, --tpu_zone"]
    ModelDir["Model Output<br/>--model_dir"]
    GinFile["Architecture Config<br/>--gin_file=models/byt5.large.gin"]
    TaskMixture["Task Selection<br/>MIXTURE_NAME='byt5_mc4'"]
    SeqLength["Sequence Length<br/>inputs:1024, targets:189"]
    BatchSize["Batch Size<br/>tokens_per_batch:1048576"]
    TrainSteps["Training Duration<br/>train_steps=1000000"]
    ModuleImport["Task Import<br/>--module_import='byt5.tasks'"]
    
    EnvVars --> CTPU
    EnvVars --> TPUConfig
    
    MainScript --> TPUConfig
    MainScript --> ModelDir
    MainScript --> GinFile
    MainScript --> TaskMixture
    MainScript --> SeqLength
    MainScript --> BatchSize
    MainScript --> TrainSteps
    MainScript --> ModuleImport
```

### Example: Training ByT5-Large on mC4

```bash
# Step 1: Set environment variables
export PROJECT=yourproject
export ZONE=yourzone
export BUCKET=yourbucket
export TPU=yourtpu

# Step 2: Provision TPU
ctpu up --name=$TPU --project=$PROJECT --zone=$ZONE --tpu-size=v3-256 --tpu-only --noconf

# Step 3: Define task and output directory
TASK=byt5_mc4
MODEL_DIR="${BUCKET}${TASK}"

# Step 4: Execute training
python -m t5.models.mesh_transformer_main \
  --tpu="${TPU}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="models/byt5.large.gin" \
  --gin_param="MIXTURE_NAME = '${TASK}'" \
  --gin_param="utils.run.sequence_length = {'inputs': 1024, 'targets': 189}" \
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.learning_rate_schedule=@learning_rate_schedules.rsqrt_no_ramp_down" \
  --gin_param="run.train_steps = 1000000" \
  --gin_param="utils.tpu_mesh_shape.model_parallelism = 1" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = 'v3-256'" \
  --eval_mode="perplexity_eval" \
  --eval_gin_param="mesh_eval_dataset_fn.num_eval_examples = 10000" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

### Key Training Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `MIXTURE_NAME` | `'byt5_mc4'` | Pre-training task mixture defined in [byt5/tasks.py]() |
| `sequence_length` | `{'inputs': 1024, 'targets': 189}` | Input and target sequence lengths in bytes |
| `batch_size` | `('tokens_per_batch', 1048576)` | ~1M tokens per batch for efficient training |
| `train_steps` | `1000000` | Total training steps (following ByT5 paper) |
| `learning_rate_schedule` | `rsqrt_no_ramp_down` | Square root decay without ramp-down phase |
| `tpu_topology` | `'v3-256'` | 256-core TPU v3 configuration |
| `eval_mode` | `'perplexity_eval'` | Evaluation metric during training |

**Sources:** [README.md:26-58]()

---

## Fine-tuning Pre-trained Models

Fine-tuning adapts a pre-trained ByT5 model to a specific downstream task. This process is faster than training from scratch and leverages the knowledge learned during pre-training.

### Fine-tuning Command Structure

**Diagram: Fine-tuning Parameter Flow**
```mermaid
graph TB
    Pretrained["Pre-trained Checkpoint<br/>gs://t5-data/pretrained_models/byt5/large"]
    PreSteps["PRETRAINED_STEPS=1000000<br/>Checkpoint step count"]
    FineSteps["FINETUNE_STEPS=262144<br/>Additional training steps"]
    TotalSteps["Total Steps<br/>PRETRAINED_STEPS + FINETUNE_STEPS"]
    
    TaskDef["Downstream Task<br/>MIXTURE_NAME='byt5_xnli_zeroshot'"]
    InitCheckpoint["init_checkpoint<br/>Load pre-trained weights"]
    OpConfig["operative_config.gin<br/>From pretrained directory"]
    
    TaskSeqLen["Task-specific Sequence Length<br/>inputs:2048, targets:56"]
    MaxDecode["Max Decode Length<br/>Bitransformer.decode.max_decode_length=56"]
    
    Pretrained --> PreSteps
    PreSteps --> TotalSteps
    FineSteps --> TotalSteps
    
    Pretrained --> InitCheckpoint
    Pretrained --> OpConfig
    
    TaskDef --> TaskSeqLen
    TaskDef --> MaxDecode
    
    InitCheckpoint --> MeshMain["t5.models.mesh_transformer_main"]
    OpConfig --> MeshMain
    TotalSteps --> MeshMain
    TaskSeqLen --> MeshMain
    MaxDecode --> MeshMain
```

### Example: Fine-tuning ByT5-Large on XNLI Zero-shot

```bash
# Step 1: Set environment variables (same as training)
export PROJECT=yourproject
export ZONE=yourzone
export BUCKET=yourbucket
export TPU=yourtpu

# Step 2: Provision TPU
ctpu up --name=$TPU --project=$PROJECT --zone=$ZONE --tpu-size=v3-256 --tpu-only --noconf

# Step 3: Define fine-tuning parameters
TASK=byt5_xnli_zeroshot
PRETRAINED_DIR=gs://t5-data/pretrained_models/byt5/large
PRETRAINED_STEPS=1000000
FINETUNE_STEPS=262144
MODEL_DIR="${BUCKET}${TASK}"

# Step 4: Execute fine-tuning
python -m t5.models.mesh_transformer_main \
  --tpu="${TPU}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${MODEL_DIR}" \
  --gin_file="${PRETRAINED_DIR}/operative_config.gin" \
  --gin_param="utils.tpu_mesh_shape.tpu_topology = 'v3-256'" \
  --gin_param="MIXTURE_NAME = '${TASK}'" \
  --gin_param="utils.run.train_steps=$((PRETRAINED_STEPS+FINETUNE_STEPS))" \
  --gin_param="utils.run.init_checkpoint='${PRETRAINED_DIR}/model.ckpt-${PRETRAINED_STEPS}'" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks" \
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}" \
  --eval_gin_param="Bitransformer.decode.max_decode_length = 56"
```

### Fine-tuning vs Training Differences

| Aspect | Training (Pre-training) | Fine-tuning |
|--------|-------------------------|-------------|
| **Config File** | `models/byt5.large.gin` | `${PRETRAINED_DIR}/operative_config.gin` |
| **Checkpoint Loading** | None (random initialization) | `--gin_param="init_checkpoint='...')"` |
| **Task** | `byt5_mc4` (pre-training mixture) | Downstream task (e.g., `byt5_xnli_zeroshot`) |
| **Training Steps** | `1000000` (absolute) | `1000000 + 262144` (continue from checkpoint) |
| **Sequence Length** | Task-specific (varies) | Task-specific (varies) |
| **Duration** | ~1 week on v3-256 | Hours to days (task-dependent) |

### Key Fine-tuning Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `gin_file` | `${PRETRAINED_DIR}/operative_config.gin` | Load exact architecture from pre-training |
| `init_checkpoint` | `${PRETRAINED_DIR}/model.ckpt-1000000` | Initialize weights from pre-trained model |
| `train_steps` | `PRETRAINED_STEPS + FINETUNE_STEPS` | Continue training beyond checkpoint |
| `MIXTURE_NAME` | `'byt5_xnli_zeroshot'` | Downstream task mixture from [byt5/tasks.py]() |
| `max_decode_length` | Task-specific | Maximum output length during inference |

**Sources:** [README.md:60-97]()

---

## Task and Mixture Selection

ByT5 provides 100+ tasks and 26+ mixtures registered in [byt5/tasks.py](). Tasks are accessed via the `MIXTURE_NAME` gin parameter.

**Diagram: Task Import and Selection Flow**
```mermaid
graph LR
    ModuleImport["--module_import='byt5.tasks'"]
    TasksPy["byt5/tasks.py<br/>seqio.TaskRegistry.add"]
    SigmorphonPy["byt5/sigmorphon.py<br/>seqio.TaskRegistry.add"]
    
    TaskRegistry["seqio.TaskRegistry<br/>100+ individual tasks"]
    MixtureRegistry["seqio.MixtureRegistry<br/>26+ task mixtures"]
    
    MC4["byt5_mc4<br/>Pre-training on 100+ languages"]
    XNLI["byt5_xnli_zeroshot<br/>byt5_xnli_translate_train"]
    PAWS["byt5_pawsx_zeroshot<br/>byt5_pawsx_translate_train"]
    TyDiQA["byt5_tydiqa_zeroshot<br/>byt5_tydiqa_translate_train"]
    
    MixtureName["--gin_param='MIXTURE_NAME=...'"]
    
    ModuleImport --> TasksPy
    ModuleImport --> SigmorphonPy
    
    TasksPy --> TaskRegistry
    SigmorphonPy --> TaskRegistry
    TaskRegistry --> MixtureRegistry
    
    MixtureRegistry --> MC4
    MixtureRegistry --> XNLI
    MixtureRegistry --> PAWS
    MixtureRegistry --> TyDiQA
    
    MC4 --> MixtureName
    XNLI --> MixtureName
    PAWS --> MixtureName
    TyDiQA --> MixtureName
```

### Common Task Patterns

| Task Pattern | Example | Purpose |
|--------------|---------|---------|
| **Pre-training** | `byt5_mc4` | Train on multilingual C4 corpus |
| **Zero-shot** | `byt5_xnli_zeroshot` | Train on English, evaluate on all languages |
| **Translate-train** | `byt5_xnli_translate_train` | Train on English + translated data |
| **Multilingual** | `byt5_tydiqa` | Train and evaluate on all languages |

For a complete list of available tasks and mixtures, see [Task Reference](#7).

**Sources:** [README.md:97](), [byt5/tasks.py:1-1500]()

---

## Quick Start Examples

### Example 1: Fine-tune ByT5-Base on PAWS-X Zero-shot

```bash
export PROJECT=myproject
export ZONE=us-central1-f
export BUCKET=gs://mybucket/
export TPU=byt5-tpu

ctpu up --name=$TPU --project=$PROJECT --zone=$ZONE --tpu-size=v3-8 --tpu-only --noconf

python -m t5.models.mesh_transformer_main \
  --tpu="${TPU}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${BUCKET}/byt5_pawsx_base" \
  --gin_file="gs://t5-data/pretrained_models/byt5/base/operative_config.gin" \
  --gin_param="MIXTURE_NAME = 'byt5_pawsx_zeroshot'" \
  --gin_param="utils.run.train_steps=1131072" \
  --gin_param="utils.run.init_checkpoint='gs://t5-data/pretrained_models/byt5/base/model.ckpt-1000000'" \
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 131072)" \
  --gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

### Example 2: Fine-tune ByT5-Small on TyDiQA

```bash
export PROJECT=myproject
export ZONE=us-central1-f
export BUCKET=gs://mybucket/
export TPU=byt5-tpu

ctpu up --name=$TPU --project=$PROJECT --zone=$ZONE --tpu-size=v3-8 --tpu-only --noconf

python -m t5.models.mesh_transformer_main \
  --tpu="${TPU}" \
  --gcp_project="${PROJECT}" \
  --tpu_zone="${ZONE}" \
  --model_dir="${BUCKET}/byt5_tydiqa_small" \
  --gin_file="gs://t5-data/pretrained_models/byt5/small/operative_config.gin" \
  --gin_param="MIXTURE_NAME = 'byt5_tydiqa_zeroshot'" \
  --gin_param="utils.run.train_steps=1131072" \
  --gin_param="utils.run.init_checkpoint='gs://t5-data/pretrained_models/byt5/small/model.ckpt-1000000'" \
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 131072)" \
  --gin_param="utils.run.sequence_length = {'inputs': 4096, 'targets': 140}" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

**Sources:** [README.md:26-97]()

---

## Command-Line Flags Reference

The `t5.models.mesh_transformer_main` script accepts numerous flags. The most important for ByT5 usage are:

| Flag | Required | Purpose | Example |
|------|----------|---------|---------|
| `--tpu` | Yes | TPU name | `"byt5-tpu"` |
| `--gcp_project` | Yes | GCP project ID | `"my-project"` |
| `--tpu_zone` | Yes | TPU zone | `"us-central1-f"` |
| `--model_dir` | Yes | Output directory | `"gs://bucket/model"` |
| `--gin_file` | Yes | Architecture config | `"models/byt5.large.gin"` |
| `--gin_param` | Yes (multiple) | Runtime parameters | See examples above |
| `--module_import` | Yes | Import ByT5 tasks | `"byt5.tasks"` |
| `--t5_tfds_data_dir` | Yes | TFDS cache directory | `"gs://bucket/tfds"` |
| `--eval_mode` | Optional | Evaluation strategy | `"perplexity_eval"` |
| `--eval_gin_param` | Optional | Eval parameters | `"mesh_eval_dataset_fn.num_eval_examples=10000"` |

### Essential Gin Parameters

| Gin Parameter | Purpose | Training Example | Fine-tuning Example |
|---------------|---------|------------------|---------------------|
| `MIXTURE_NAME` | Select task/mixture | `'byt5_mc4'` | `'byt5_xnli_zeroshot'` |
| `utils.run.train_steps` | Total training steps | `1000000` | `1262144` (1M + 262K) |
| `utils.run.sequence_length` | Input/target lengths | `{'inputs': 1024, 'targets': 189}` | `{'inputs': 2048, 'targets': 56}` |
| `utils.run.batch_size` | Batch size strategy | `('tokens_per_batch', 1048576)` | `('tokens_per_batch', 1048576)` |
| `utils.run.init_checkpoint` | Load weights | N/A (training from scratch) | `'gs://.../model.ckpt-1000000'` |
| `utils.tpu_mesh_shape.tpu_topology` | TPU configuration | `'v3-256'` | `'v3-256'` |
| `Bitransformer.decode.max_decode_length` | Max output length | N/A | Task-specific (e.g., `56`) |

**Sources:** [README.md:41-94]()

---

## Next Steps

After completing the setup and running basic examples:

1. **Explore Available Tasks**: See [Task Reference](#7) for a complete list of 100+ tasks and 26+ mixtures
2. **Understand the Data Pipeline**: Learn how tasks are defined and registered in [Data Pipeline System](#3)
3. **Configure Training**: Explore model architectures and sequence lengths in [Configuration System](#5)
4. **Advanced Training**: Review detailed training workflows in [Training and Fine-tuning](#4)
5. **Evaluation**: Learn about metrics and evaluation strategies in [Evaluation System](#6)

**Sources:** [README.md:1-130]()

---

