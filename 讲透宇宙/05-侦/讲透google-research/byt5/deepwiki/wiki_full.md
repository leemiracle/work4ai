# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to the ByT5 repository, a tokenizer-free extension of the mT5 (multilingual T5) model that operates directly on UTF-8 bytes. It explains the key innovation, repository structure, and how the major system components interact to enable pre-training and fine-tuning of byte-level sequence-to-sequence models.

For detailed information about specific subsystems:
- Data pipeline and task definitions: see [Data Pipeline System](#3)
- Training and fine-tuning procedures: see [Training and Fine-tuning](#4)
- Configuration management: see [Configuration System](#5)
- Evaluation metrics: see [Evaluation System](#6)
- Complete task catalog: see [Task Reference](#7)

## What is ByT5?

ByT5 is a tokenizer-free pre-trained language model that processes text directly as UTF-8 byte sequences, eliminating the need for subword tokenization used by models like BERT, XLM-R, T5, and GPT-3. This approach offers several advantages:

| Aspect | Traditional Models | ByT5 |
|--------|-------------------|------|
| **Text Processing** | Subword tokenization (SentencePiece, BPE, etc.) | Direct UTF-8 byte sequences |
| **Vocabulary** | 32K-100K+ tokens | 259 fixed byte IDs (0-255 + 3 special tokens) |
| **Preprocessing** | Language-specific tokenizers | Universal byte encoding |
| **Robustness** | Sensitive to tokenization errors | Handles noisy text, spelling variations |
| **System Complexity** | Requires tokenizer training/management | No tokenization needed |

The key innovation is implemented through the `ByteVocabulary` class in the T5 library, which ByT5 uses for both inputs and targets via `DEFAULT_BYTE_OUTPUT_FEATURES` [byt5/tasks.py:43-46]().

**Sources:** [README.md:1-11](), [byt5/tasks.py:43-46]()

## Repository Structure

The ByT5 repository is organized into the following functional areas:

```
byt5/
├── tasks.py              # Core data pipeline: 100+ task and 26+ mixture definitions
├── sigmorphon.py         # SIGMORPHON 2020 shared task integration
├── metrics.py            # Custom evaluation metrics (CER, BLEU-1, ROUGE)
├── tasks_test.py         # Validation tests for task registry
├── metrics_test.py       # Validation tests for metrics
├── get_length_stats.py   # Dataset analysis for sequence lengths
├── compute_target_length.py  # Target length calculation utility
└── models/
    ├── byt5.small.gin    # Model architecture configs (5 sizes)
    ├── byt5.base.gin
    ├── byt5.large.gin
    ├── byt5.xl.gin
    └── byt5.xxl.gin
```

The repository depends on the T5 library's `t5.models.mesh_transformer_main` module for training orchestration and execution on Google Cloud TPUs.

**Sources:** [byt5/tasks.py:1-15](), [README.md:13-24]()

## System Architecture

### High-Level Component Diagram

```mermaid
graph TB
    subgraph User["User Interface"]
        CLI["Command Line<br/>t5.models.mesh_transformer_main"]
        Config["Gin Configuration Files<br/>models/*.gin"]
    end
    
    subgraph DataPipeline["Data Pipeline System"]
        Tasks["byt5.tasks.py<br/>100+ TaskRegistry entries<br/>26+ MixtureRegistry entries"]
        Sigmorphon["byt5.sigmorphon.py<br/>SIGMORPHON 2020 tasks"]
        ByteVocab["t5.data.ByteVocabulary<br/>Fixed 259-token vocabulary"]
        Preprocessors["DEFAULT_PREPROCESSORS<br/>tokenize, cache, append_eos"]
    end
    
    subgraph Datasets["Data Sources"]
        MC4["TensorFlow Datasets<br/>mC4, XNLI, PAWS, TyDiQA, etc."]
    end
    
    subgraph Training["Training Infrastructure"]
        MainScript["t5.models.mesh_transformer_main<br/>Training orchestration"]
        TPU["Google Cloud TPU<br/>v3-256, v3-512, etc."]
        Checkpoints["Pre-trained Checkpoints<br/>gs://t5-data/pretrained_models/byt5/*"]
    end
    
    subgraph Evaluation["Evaluation System"]
        Metrics["byt5.metrics<br/>CER, BLEU-1, ROUGE"]
        T5Metrics["t5.evaluation.metrics<br/>accuracy, squad, bleu"]
    end
    
    CLI -->|"--module_import=byt5.tasks"| Tasks
    CLI -->|"--gin_file=models/*.gin"| Config
    CLI -->|executes| MainScript
    
    Tasks -->|registers tasks from| MC4
    Sigmorphon -->|registers to| Tasks
    Tasks -->|uses| ByteVocab
    Tasks -->|applies| Preprocessors
    
    MainScript -->|loads| Checkpoints
    MainScript -->|trains on| TPU
    MainScript -->|evaluates with| Metrics
    MainScript -->|evaluates with| T5Metrics
    
    Config -->|configures| MainScript
```

**Sources:** [byt5/tasks.py:1-666](), [README.md:30-95]()

## Core Components

### Data Pipeline System

The data pipeline is the most critical component of the ByT5 system, implemented primarily in `byt5/tasks.py`. It provides:

**Task Registry Pattern:**

```mermaid
graph LR
    RawData["Raw Dataset<br/>e.g., XNLI from TFDS"] --> Preprocessor["Task Preprocessor<br/>preprocessors.process_xnli"]
    Preprocessor --> DefaultPreproc["DEFAULT_PREPROCESSORS<br/>Line 37-41"]
    DefaultPreproc --> ByteFeatures["DEFAULT_BYTE_OUTPUT_FEATURES<br/>Line 43-46"]
    ByteFeatures --> TaskReg["seqio.TaskRegistry.add<br/>byt5_xnli_train"]
    TaskReg --> MixReg["seqio.MixtureRegistry.add<br/>byt5_xnli_zeroshot"]
    
    ByteFeatures -.-> ByteVocab["t5.data.ByteVocabulary<br/>259 fixed tokens"]
```

**Key Data Structures:**

| Component | Code Entity | Purpose |
|-----------|-------------|---------|
| Default Preprocessors | `DEFAULT_PREPROCESSORS` [byt5/tasks.py:37-41]() | Standard pipeline: tokenize → cache → append_eos |
| Byte Features | `DEFAULT_BYTE_OUTPUT_FEATURES` [byt5/tasks.py:43-46]() | Input/target features using `ByteVocabulary` |
| Task Registration | `seqio.TaskRegistry.add()` | Registers individual tasks (100+ tasks) |
| Mixture Registration | `seqio.MixtureRegistry.add()` | Composes tasks into mixtures (26+ mixtures) |

**Task Categories:**

The data pipeline registers tasks across multiple NLP domains:

- **Pre-training:** `byt5_mc4` mixture covering 100+ languages [byt5/tasks.py:57-83]()
- **Natural Language Inference:** XNLI (15 languages), PAWS-X (7 languages) [byt5/tasks.py:86-240]()
- **Question Answering:** TyDiQA, SQuAD, XQuAD, MLQA [byt5/tasks.py:242-436]()
- **Text Generation:** WikiLingua summarization [byt5/tasks.py:438-468]()
- **Benchmark Tasks:** SuperGLUE, GLUE [byt5/tasks.py:470-567]()
- **Translation:** WMT language pairs [byt5/tasks.py:569-600]()
- **Named Entity Recognition:** WikiAnn (40 languages) [byt5/tasks.py:602-646]()
- **Morphological Tasks:** SIGMORPHON 2020 (see [SIGMORPHON Tasks](#3.2))

**Sources:** [byt5/tasks.py:15-666]()

### Training Infrastructure

Training is orchestrated by the T5 library's `mesh_transformer_main` module, which integrates with Google Cloud TPUs:

```mermaid
graph TB
    User["User"] -->|"python -m t5.models.mesh_transformer_main"| CLI["mesh_transformer_main<br/>Command Line Interface"]
    
    CLI -->|"--module_import='byt5.tasks'"| Import["Import byt5.tasks<br/>Registers all tasks/mixtures"]
    CLI -->|"--gin_file='models/byt5.large.gin'"| GinConfig["Gin Configuration<br/>Model architecture"]
    CLI -->|"--gin_param='MIXTURE_NAME=byt5_mc4'"| TaskSelect["Task/Mixture Selection"]
    CLI -->|"--tpu=yourtpu"| TPUConn["TPU Connection<br/>v3-256, v3-512"]
    
    Import --> TaskReg["seqio.TaskRegistry<br/>seqio.MixtureRegistry"]
    GinConfig --> ModelSpec["Model Specification<br/>layers, dims, heads"]
    TaskSelect --> TaskReg
    
    TaskReg --> DataPipe["Data Pipeline<br/>tf.data.Dataset"]
    ModelSpec --> Model["ByT5 Model<br/>Encoder-Decoder Transformer"]
    TPUConn --> Execution["Training Execution<br/>Gradient computation"]
    
    DataPipe --> Execution
    Model --> Execution
    
    Execution -->|saves| Checkpoint["Model Checkpoint<br/>gs://bucket/path/model.ckpt-*"]
```

**Configuration Parameters:**

Training behavior is controlled via Gin parameters:

| Parameter | Example Value | Purpose |
|-----------|--------------|---------|
| `MIXTURE_NAME` | `'byt5_mc4'` | Selects task/mixture for training |
| `utils.run.sequence_length` | `{'inputs': 1024, 'targets': 189}` | Max sequence lengths |
| `utils.run.batch_size` | `('tokens_per_batch', 1048576)` | Batch size specification |
| `utils.run.train_steps` | `1000000` | Total training steps |
| `utils.run.init_checkpoint` | `'gs://.../model.ckpt-1000000'` | Pre-trained checkpoint path |
| `utils.tpu_mesh_shape.tpu_topology` | `'v3-256'` | TPU configuration |

**Sources:** [README.md:30-95]()

### Model Configurations

Five pre-trained model sizes are available, each with a corresponding Gin configuration file:

| Model | Parameters | Config File | Checkpoint Location |
|-------|-----------|-------------|-------------------|
| ByT5-Small | 300M | `models/byt5.small.gin` | `gs://t5-data/pretrained_models/byt5/small` |
| ByT5-Base | 580M | `models/byt5.base.gin` | `gs://t5-data/pretrained_models/byt5/base` |
| ByT5-Large | 1.2B | `models/byt5.large.gin` | `gs://t5-data/pretrained_models/byt5/large` |
| ByT5-XL | 3.7B | `models/byt5.xl.gin` | `gs://t5-data/pretrained_models/byt5/xl` |
| ByT5-XXL | 13B | `models/byt5.xxl.gin` | `gs://t5-data/pretrained_models/byt5/xxl` |

**Sources:** [README.md:100-109]()

### Evaluation System

Two custom metrics are implemented in `byt5/metrics.py` to evaluate model performance:

| Metric | Function | Use Case |
|--------|----------|----------|
| Character Error Rate | `byt5_metrics.character_error_rate()` | SIGMORPHON G2P tasks |
| BLEU-1 | `byt5_metrics.bleu_1()` | Translation/generation quality |
| ROUGE | `byt5_metrics.rouge()` | Summarization tasks |

These complement the standard T5 metrics (`metrics.accuracy`, `metrics.squad`, `metrics.bleu`) used throughout the task definitions.

**Sources:** [byt5/tasks.py:18]()

## Key Workflows

### Pre-training Workflow

Pre-training trains a ByT5 model from scratch on the multilingual C4 (mC4) corpus:

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as mesh_transformer_main
    participant T as byt5.tasks
    participant D as TensorFlow Datasets
    participant TPU as Cloud TPU
    participant S as Cloud Storage
    
    U->>CLI: --module_import="byt5.tasks"<br/>--gin_file="models/byt5.large.gin"<br/>--gin_param="MIXTURE_NAME='byt5_mc4'"
    CLI->>T: Import task definitions
    T->>CLI: Register byt5_mc4 mixture<br/>(100+ language tasks)
    CLI->>D: Request mC4 data
    D->>CLI: Return batched examples
    
    loop 1,000,000 training steps
        CLI->>TPU: Execute training batch
        TPU->>CLI: Return gradients
        CLI->>CLI: Update model weights
    end
    
    CLI->>S: Save checkpoint<br/>model.ckpt-1000000
```

**Key Parameters for Pre-training:**
- Task: `byt5_mc4` (mixture of 100+ mC4 language tasks) [byt5/tasks.py:82-83]()
- Sequence lengths: `{'inputs': 1024, 'targets': 189}`
- Training steps: 1,000,000
- Batch size: 1,048,576 tokens per batch
- Pre-processing: Span corruption with mean noise span length of 20 [byt5/tasks.py:32]()

**Sources:** [README.md:30-58](), [byt5/tasks.py:57-83]()

### Fine-tuning Workflow

Fine-tuning adapts a pre-trained ByT5 model to a downstream task:

```mermaid
sequenceDiagram
    participant U as User
    participant CLI as mesh_transformer_main
    participant T as byt5.tasks
    participant S as Cloud Storage
    participant D as TensorFlow Datasets
    participant TPU as Cloud TPU
    
    U->>CLI: --init_checkpoint=gs://.../model.ckpt-1000000<br/>--gin_param="MIXTURE_NAME='byt5_xnli_zeroshot'"
    CLI->>S: Load pre-trained checkpoint
    S->>CLI: Return model weights
    CLI->>T: Get byt5_xnli_zeroshot mixture
    T->>CLI: Return task composition<br/>(MNLI train + XNLI eval)
    CLI->>D: Request XNLI data
    D->>CLI: Return batched examples
    
    loop 262,144 fine-tuning steps
        CLI->>TPU: Execute fine-tuning batch
        TPU->>CLI: Return gradients
        CLI->>CLI: Update model weights
    end
    
    CLI->>S: Save fine-tuned model
```

**Key Parameters for Fine-tuning:**
- Initialization: Pre-trained checkpoint (e.g., `gs://t5-data/pretrained_models/byt5/large/model.ckpt-1000000`)
- Task examples: `byt5_xnli_zeroshot` mixture [byt5/tasks.py:140-142]()
- Sequence lengths: Task-specific (e.g., XNLI: `{'inputs': 2048, 'targets': 56}`)
- Training steps: Pre-train steps + fine-tune steps (e.g., 1,000,000 + 262,144)

**Sources:** [README.md:60-95](), [byt5/tasks.py:86-149]()

## Cross-lingual Evaluation Strategies

ByT5 supports three evaluation strategies for multilingual tasks, implemented through mixture composition:

| Strategy | Training Data | Evaluation Data | Example Mixture |
|----------|--------------|-----------------|-----------------|
| **Zero-shot** | English only | All languages | `byt5_xnli_zeroshot` [byt5/tasks.py:140-142]() |
| **Translate-train** | English + machine-translated data | All languages | `byt5_xnli_translate_train` [byt5/tasks.py:143-149]() |
| **Multilingual** | All languages | All languages | `byt5_ner_multilingual` [byt5/tasks.py:642-646]() |

These strategies are implemented by composing different task variants into mixtures. For example:
- Zero-shot XNLI: trains on `byt5_xnli_train` (MNLI English), evaluates on `byt5_xnli_dev_test.{lang}` for all languages
- Translate-train XNLI: adds `byt5_xnli_translate_train.{lang}` tasks to include translated training data

**Sources:** [byt5/tasks.py:86-149](), [byt5/tasks.py:217-240](), [byt5/tasks.py:636-646]()

## Testing and Validation

The repository includes comprehensive testing infrastructure to ensure correctness:

| Test Suite | Module | Purpose |
|------------|--------|---------|
| Task Registry Tests | `byt5.tasks_test` | Validates that all tasks/mixtures can be instantiated and produce valid datasets |
| Metrics Tests | `byt5.metrics_test` | Validates correctness of CER, BLEU-1, and ROUGE implementations |

These tests verify that:
1. All registered tasks can be retrieved from `seqio.TaskRegistry`
2. Tasks can generate valid `tf.data.Dataset` objects
3. Dataset examples can be iterated
4. Metrics produce correct scores for known inputs

**Sources:** [byt5/tasks.py:15]()

## Summary

The ByT5 repository provides a complete system for training and fine-tuning tokenizer-free byte-level language models. The architecture centers on:

1. **Byte-level processing** via `t5.data.ByteVocabulary` (259 fixed tokens)
2. **Modular data pipeline** in `byt5/tasks.py` (100+ tasks, 26+ mixtures)
3. **Cloud TPU training** orchestrated by `t5.models.mesh_transformer_main`
4. **Flexible evaluation** supporting zero-shot, translate-train, and multilingual strategies
5. **Pre-trained checkpoints** available in five model sizes (Small to XXL)

For implementation details, see the specialized pages covering each subsystem.

**Sources:** [README.md:1-130](), [byt5/tasks.py:1-666]()

---

# Page: Getting Started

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

# Page: Data Pipeline System

# Data Pipeline System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document provides comprehensive technical documentation of the ByT5 data pipeline architecture, which is the most critical component of the repository (importance: 11.91). The data pipeline defines and registers 100+ tasks and 26+ mixtures across multiple NLP benchmarks, enabling both pre-training and fine-tuning workflows.

The pipeline consists of task definitions in [byt5/tasks.py]() and [byt5/sigmorphon.py](), which register tasks into `seqio.TaskRegistry` and compose them into `seqio.MixtureRegistry` for training and evaluation.

For detailed information about individual task registries, see [Task Registry (tasks.py)](#3.1). For SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For preprocessing details, see [Preprocessing and Data Flow](#3.4). For evaluation strategies, see [Cross-lingual Evaluation Strategies](#3.5).

## Architecture Overview

The data pipeline implements a two-tier registry pattern that separates individual task definitions from their composition into training/evaluation mixtures.

**Data Pipeline Architecture**

```mermaid
graph TB
    subgraph DataSources["Data Sources"]
        MC4["mC4<br/>100+ languages"]
        TFDS["TensorFlow Datasets<br/>XNLI, PAWS-X, TyDiQA<br/>SQuAD, XQuAD, MLQA<br/>WikiAnn, WMT, etc."]
        SigmorphonData["SIGMORPHON Data<br/>Text files"]
    end
    
    subgraph TaskDefinition["Task Definition Layer"]
        TaskPreproc["Task-specific Preprocessors<br/>process_mnli, process_xnli<br/>xquad, wikiann, etc."]
        DefaultPreproc["DEFAULT_PREPROCESSORS<br/>tokenize, cache, append_eos"]
        OutputFeats["DEFAULT_BYTE_OUTPUT_FEATURES<br/>ByteVocabulary"]
    end
    
    subgraph Registry["Registry System"]
        TaskReg["seqio.TaskRegistry<br/>Individual task storage"]
        MixReg["seqio.MixtureRegistry<br/>Task composition"]
    end
    
    subgraph Execution["Execution Layer"]
        Dataset["tf.data.Dataset<br/>Training batches"]
        Main["mesh_transformer_main<br/>Training orchestration"]
    end
    
    MC4 --> TaskPreproc
    TFDS --> TaskPreproc
    SigmorphonData --> TaskPreproc
    
    TaskPreproc --> DefaultPreproc
    DefaultPreproc --> OutputFeats
    OutputFeats --> TaskReg
    
    TaskReg --> MixReg
    MixReg --> Dataset
    Dataset --> Main
```

**Sources:** [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

## Core Registry Components

The pipeline uses two primary registry systems from the SeqIO library:

### seqio.TaskRegistry

`TaskRegistry` stores individual task definitions. Tasks are registered via `seqio.TaskRegistry.add()` with the following components:

| Component | Description | Example |
|-----------|-------------|---------|
| Task Name | Unique identifier | `"byt5_xnli_train"`, `"byt5_mc4.en"` |
| Data Source | TFDS or file-based source | `seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0")` |
| Preprocessors | List of preprocessing functions | `[preprocessors.process_mnli, *DEFAULT_PREPROCESSORS]` |
| Output Features | Vocabulary specification | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| Metric Functions | Evaluation metrics | `[metrics.accuracy]`, `[metrics.squad]` |
| Post-process Function | Output transformation | `t5.data.postprocessors.qa` |

**Sources:** [byt5/tasks.py:58-80](), [byt5/tasks.py:95-103]()

### seqio.MixtureRegistry

`MixtureRegistry` composes multiple tasks into training/evaluation mixtures. Mixtures are registered via `seqio.MixtureRegistry.add()`:

```python
seqio.MixtureRegistry.add(
    "byt5_xnli_zeroshot",
    ["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] + [...],
    default_rate=1.0
)
```

The `default_rate` parameter controls task weighting. The pipeline uses two rate strategies:
- `default_rate=1.0` - Equal weighting across all tasks [byt5/tasks.py:142]()
- `default_rate=DEFAULT_MIX_RATE` - Temperature-based proportional mixing [byt5/tasks.py:34-35]()

**Sources:** [byt5/tasks.py:83](), [byt5/tasks.py:142](), [byt5/tasks.py:222]()

## Task Registration Pattern

All tasks follow a standardized registration pattern implemented in [byt5/tasks.py]():

**Task Registration Flow**

```mermaid
flowchart TD
    Start["Task Registration Call<br/>seqio.TaskRegistry.add()"]
    
    Name["Task Name<br/>'byt5_xnli_train'"]
    Source["Data Source<br/>TfdsDataSource or TextLineDataSource"]
    Preproc["Preprocessors<br/>Task-specific + DEFAULT_PREPROCESSORS"]
    Features["Output Features<br/>DEFAULT_BYTE_OUTPUT_FEATURES"]
    Metrics["Metric Functions<br/>accuracy, bleu, squad, etc."]
    Postproc["Post-process Function<br/>Optional transformation"]
    
    Registry["seqio.TaskRegistry<br/>Internal storage"]
    
    Start --> Name
    Start --> Source
    Start --> Preproc
    Start --> Features
    Start --> Metrics
    Start --> Postproc
    
    Name --> Registry
    Source --> Registry
    Preproc --> Registry
    Features --> Registry
    Metrics --> Registry
    Postproc --> Registry
```

**Sources:** [byt5/tasks.py:95-103](), [byt5/tasks.py:246-256]()

### Pre-training Task Example

mC4 pre-training tasks demonstrate the basic registration pattern:

```python
seqio.TaskRegistry.add(
    "byt5_mc4.{}".format(lang.replace("-", "_")),
    source=seqio.TfdsDataSource(
        tfds_name="c4/multilingual:3.0.1",
        splits={"train": lang, "validation": f"{lang}-validation"}
    ),
    preprocessors=[
        functools.partial(t5.data.preprocessors.rekey, ...),
        seqio.preprocessors.tokenize,
        seqio.CacheDatasetPlaceholder(),
        functools.partial(t5.data.preprocessors.span_corruption, 
                         mean_noise_span_length=20),
        seqio.preprocessors.append_eos_after_trim,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[]
)
```

**Sources:** [byt5/tasks.py:58-80]()

### Fine-tuning Task Example

XNLI tasks demonstrate the fine-tuning registration pattern with evaluation metrics:

```python
seqio.TaskRegistry.add(
    "byt5_xnli_train",
    source=seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0", splits=["train"]),
    preprocessors=[
        preprocessors.process_mnli,
        *DEFAULT_PREPROCESSORS,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy]
)
```

**Sources:** [byt5/tasks.py:95-103]()

## Preprocessing Pipeline

The preprocessing pipeline transforms raw text into byte-level sequences suitable for model training. All tasks apply `DEFAULT_PREPROCESSORS` after task-specific preprocessing.

### DEFAULT_PREPROCESSORS

Defined at [byt5/tasks.py:37-41]():

```python
DEFAULT_PREPROCESSORS = [
    seqio.preprocessors.tokenize,
    seqio.CacheDatasetPlaceholder(),
    seqio.preprocessors.append_eos_after_trim,
]
```

| Preprocessor | Purpose |
|--------------|---------|
| `seqio.preprocessors.tokenize` | Converts text to byte sequences using `ByteVocabulary` |
| `seqio.CacheDatasetPlaceholder()` | Marks cache point for dataset caching |
| `seqio.preprocessors.append_eos_after_trim` | Adds EOS token after sequence trimming |

**Sources:** [byt5/tasks.py:37-41]()

### Task-specific Preprocessors

Task-specific preprocessors format data before the default pipeline:

| Task Category | Preprocessor Function | File Location |
|---------------|----------------------|---------------|
| MNLI (XNLI training) | `preprocessors.process_mnli` | multilingual_t5 |
| XNLI | `preprocessors.process_xnli` | multilingual_t5 |
| PAWS-X | `t5.data.preprocessors.glue` | t5 |
| QA (SQuAD, XQuAD, TyDiQA) | `preprocessors.xquad` | multilingual_t5 |
| WikiAnn NER | `preprocessors.wikiann` | multilingual_t5 |
| WMT Translation | `t5.data.preprocessors.translate` | t5 |
| SIGMORPHON | `preprocessors.preprocess_tsv` | t5 |

**Sources:** [byt5/tasks.py:99](), [byt5/tasks.py:111](), [byt5/tasks.py:251](), [byt5/tasks.py:617](), [byt5/sigmorphon.py:44-49]()

### Preprocessing Data Flow

**Preprocessing Pipeline Flow**

```mermaid
flowchart LR
    Raw["Raw Text<br/>from TFDS or files"]
    TaskSpec["Task-specific<br/>Preprocessor<br/>Format inputs/targets"]
    Tokenize["seqio.preprocessors.tokenize<br/>Convert to bytes via ByteVocabulary"]
    Cache["CacheDatasetPlaceholder<br/>Mark cache point"]
    EOS["append_eos_after_trim<br/>Add EOS token"]
    Output["Training Batch<br/>byte sequences"]
    
    Raw --> TaskSpec
    TaskSpec --> Tokenize
    Tokenize --> Cache
    Cache --> EOS
    EOS --> Output
```

**Sources:** [byt5/tasks.py:37-41](), [byt5/tasks.py:98-101]()

## Output Features and ByteVocabulary

The core innovation of ByT5 is byte-level processing without traditional tokenization. This is implemented through `DEFAULT_BYTE_OUTPUT_FEATURES`.

### DEFAULT_BYTE_OUTPUT_FEATURES

Defined at [byt5/tasks.py:43-46]():

```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

`t5.data.ByteVocabulary()` directly encodes UTF-8 bytes with:
- Vocabulary size: 259 tokens (256 bytes + 3 special tokens)
- No subword tokenization
- No learned vocabulary
- Direct byte-to-id mapping

**Sources:** [byt5/tasks.py:43-46]()

### Feature Map for Multi-Model Support

The codebase supports both ByT5 (byte-level) and mT5 (SentencePiece) models through `FEATURE_MAP`:

```python
FEATURE_MAP = {
    "byt5": DEFAULT_BYTE_OUTPUT_FEATURES,
    "mt5": DEFAULT_MT5_OUTPUT_FEATURES,
}
```

This enables dual registration for tasks like WikiLingua and SIGMORPHON, allowing comparison between byte-level and subword models.

**Sources:** [byt5/tasks.py:48-51](), [byt5/sigmorphon.py:31-34]()

## Task Categories

The pipeline registers tasks across multiple NLP benchmark categories:

### Pre-training Tasks (mC4)

**Task Pattern:** `byt5_mc4.{lang}`

- 100+ language-specific tasks registered via loop [byt5/tasks.py:57-80]()
- Source: `c4/multilingual:3.0.1` TFDS dataset
- Preprocessing: Span corruption with `mean_noise_span_length=20`
- Mixture: `byt5_mc4` combines all languages [byt5/tasks.py:83]()

**Sources:** [byt5/tasks.py:53-83]()

### Natural Language Inference (XNLI, PAWS-X)

**XNLI Tasks:**
- Training: `byt5_xnli_train` - MNLI English training data [byt5/tasks.py:95-103]()
- Dev/Test: `byt5_xnli_dev_test.{lang}` - 15 languages [byt5/tasks.py:104-115]()
- Translate-train: `byt5_xnli_translate_train.{lang}` - 14 non-English languages [byt5/tasks.py:118-128]()

**PAWS-X Tasks:**
- Training: `byt5_paws` - English training data [byt5/tasks.py:166-173]()
- Dev/Test: `byt5_pawsx_dev_test.{lang}` - Multiple languages [byt5/tasks.py:176-184]()
- Translate-train: `byt5_pawsx_translate_train.{lang}` [byt5/tasks.py:198-205]()

**Sources:** [byt5/tasks.py:86-240]()

### Question Answering (TyDiQA, SQuAD, XQuAD, MLQA)

**TyDiQA Tasks:**
- Training: `byt5_tydiqa_train_dev` - All languages combined [byt5/tasks.py:246-256]()
- Zero-shot training: `byt5_tydiqa_train.en` - English only [byt5/tasks.py:281-293]()
- Dev splits: `byt5_tydiqa_dev.{lang}` - 9 languages [byt5/tasks.py:258-270]()
- Translate-train: `byt5_tydiqa_translate_train.{lang}` [byt5/tasks.py:307-318]()

**XQuAD Tasks:**
- Training: `byt5_squad_train_dev` - English SQuAD [byt5/tasks.py:329-339]()
- Translate-train/dev: `byt5_xquad_translate_train_dev.{lang}` [byt5/tasks.py:342-357]()
- Test: `byt5_xquad_test.{lang}` [byt5/tasks.py:359-370]()

**MLQA Tasks:**
- Dev/Test: `byt5_mlqa_dev_test.{lang}` - 7 languages [byt5/tasks.py:408-420]()

**Sources:** [byt5/tasks.py:242-436]()

### Named Entity Recognition (WikiAnn)

**Task Pattern:** `byt5_ner_train.{lang}` and `byt5_ner_eval.{lang}`

- 40 languages registered [byt5/tasks.py:604-633]()
- Source: `wikiann/{lang}:1.0.0` TFDS dataset
- Preprocessor: `preprocessors.wikiann`
- Metric: `mt5_metrics.span_f1`

**Sources:** [byt5/tasks.py:602-646]()

### Translation (WMT)

**Task Pattern:** `byt5_wmt{prefix}_{lang_pair}_v003`

- Multiple WMT dataset versions and language pairs [byt5/tasks.py:569-600]()
- Preprocessor: `t5.data.preprocessors.translate`
- Metric: `metrics.bleu`

**Sources:** [byt5/tasks.py:569-600]()

### English Benchmarks (SuperGLUE, GLUE)

**SuperGLUE Tasks:**
- Pattern: `byt5_super_glue_{task}_v102` [byt5/tasks.py:470-544]()
- Special handling for WSC with separate train/eval tasks
- Mixture: `byt5_super_glue_v102_proportional` [byt5/tasks.py:542-544]()

**GLUE Tasks:**
- Pattern: `byt5_glue_{task}_v002` [byt5/tasks.py:547-567]()
- Mixture: `byt5_glue_v002_proportional` [byt5/tasks.py:562-567]()

**Sources:** [byt5/tasks.py:470-567]()

### SIGMORPHON Tasks

Defined in [byt5/sigmorphon.py]():

**Task 1: Grapheme-to-Phoneme Conversion**
- Pattern: `byt5_sigmorphon_2020_task1.{lang}`
- 15 languages [byt5/sigmorphon.py:94-119]()
- Metrics: Word Error Rate (WER) and Label Error Rate (LER)

**Task 0: Morphological Inflection**
- Pattern: `byt5_sigmorphon_2020_task0.{lang}`
- 90 languages (45 surprise + 45 development) [byt5/sigmorphon.py:170-274]()
- Metrics: Accuracy and edit distance

**Sources:** [byt5/sigmorphon.py:36-274]()

## Mixture Composition

Mixtures combine tasks for multi-task training and evaluation. The pipeline implements three primary mixture patterns:

### Pre-training Mixture

**mC4 Pre-training:**

```python
mc4 = ["byt5_mc4.{}".format(lang.replace("-", "_")) for lang in MC4_LANGS]
seqio.MixtureRegistry.add("byt5_mc4", mc4, default_rate=DEFAULT_MIX_RATE)
```

- All 100+ mC4 languages combined
- Temperature-based proportional mixing (`DEFAULT_MIX_RATE`)
- Temperature: `1.0 / 0.3 = 3.33` [byt5/tasks.py:33]()

**Sources:** [byt5/tasks.py:82-83](), [byt5/tasks.py:33-35]()

### Zero-shot Evaluation Mixtures

Zero-shot mixtures train on English data and evaluate on multilingual data:

**XNLI Zero-shot Example:**

```python
xnli_zeroshot = (
    ["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] +
    ["byt5_xnli_dev_test.{}".format(lang) for lang in XNLI_LANGS]
)
seqio.MixtureRegistry.add("byt5_xnli_zeroshot", xnli_zeroshot, default_rate=1.0)
```

**Pattern:**
1. English training task(s)
2. All-languages evaluation task
3. Per-language evaluation tasks

**Other Zero-shot Mixtures:**
- `byt5_pawsx_zeroshot` [byt5/tasks.py:222]()
- `byt5_tydiqa_zeroshot` [byt5/tasks.py:296-299]()
- `byt5_xquad_zeroshot` [byt5/tasks.py:388-391]()
- `byt5_mlqa_zeroshot` [byt5/tasks.py:424-425]()
- `byt5_ner_zeroshot` [byt5/tasks.py:636-639]()

**Sources:** [byt5/tasks.py:140-142](), [byt5/tasks.py:222](), [byt5/tasks.py:296-299]()

### Translate-train Mixtures

Translate-train mixtures combine English data with machine-translated training data:

**XNLI Translate-train Example:**

```python
xnli_translate_train = xnli_zeroshot + [
    "byt5_xnli_translate_train.{}".format(lang)
    for lang in XNLI_LANGS
    if lang != "en"
]
seqio.MixtureRegistry.add(
    "byt5_xnli_translate_train", xnli_translate_train, default_rate=1.0
)
```

**Pattern:**
1. All zero-shot tasks (English training + all evaluations)
2. Machine-translated training data for non-English languages

**Other Translate-train Mixtures:**
- `byt5_pawsx_translate_train` [byt5/tasks.py:224-230]()
- `byt5_tydiqa_translate_train` [byt5/tasks.py:320-326]()
- `byt5_xquad_translate_train` [byt5/tasks.py:398-403]()
- `byt5_mlqa_translate_train` [byt5/tasks.py:428-435]()

**Sources:** [byt5/tasks.py:143-149](), [byt5/tasks.py:224-230]()

### Multilingual Mixtures

Multilingual mixtures train and evaluate on all available languages:

**NER Multilingual Example:**

```python
seqio.MixtureRegistry.add(
    "byt5_ner_multilingual",
    ["byt5_ner_train.{}".format(lang) for lang in NER_LANGS] +
    ["byt5_ner_eval.{}".format(lang) for lang in NER_LANGS],
    default_rate=1.0
)
```

**Pattern:**
1. Training tasks for all languages
2. Evaluation tasks for all languages

**Sources:** [byt5/tasks.py:642-646]()

## Mixture Composition Diagram

**Mixture Composition Patterns**

```mermaid
graph TD
    subgraph ZeroShot["Zero-Shot Pattern"]
        ZS_Train["English Training Task<br/>byt5_xnli_train"]
        ZS_AllEval["All-Languages Eval<br/>byt5_xnli_dev_test.all_langs"]
        ZS_PerLang["Per-Language Eval<br/>byt5_xnli_dev_test.{lang}"]
        ZS_Mix["Zero-Shot Mixture<br/>byt5_xnli_zeroshot"]
        
        ZS_Train --> ZS_Mix
        ZS_AllEval --> ZS_Mix
        ZS_PerLang --> ZS_Mix
    end
    
    subgraph TransTrain["Translate-Train Pattern"]
        TT_ZS["All Zero-Shot Tasks"]
        TT_Trans["Translated Training<br/>byt5_xnli_translate_train.{lang}"]
        TT_Mix["Translate-Train Mixture<br/>byt5_xnli_translate_train"]
        
        TT_ZS --> TT_Mix
        TT_Trans --> TT_Mix
    end
    
    subgraph Multi["Multilingual Pattern"]
        M_AllTrain["All Language Training<br/>byt5_ner_train.{lang}"]
        M_AllEval["All Language Eval<br/>byt5_ner_eval.{lang}"]
        M_Mix["Multilingual Mixture<br/>byt5_ner_multilingual"]
        
        M_AllTrain --> M_Mix
        M_AllEval --> M_Mix
    end
```

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:642-646]()

## Cross-lingual Evaluation Strategy Summary

The data pipeline implements three distinct strategies for cross-lingual evaluation:

| Strategy | Training Data | Evaluation Data | Use Case | Example Mixtures |
|----------|---------------|-----------------|----------|------------------|
| **Zero-shot** | English only | All target languages | Evaluate cross-lingual transfer without target language training | `byt5_xnli_zeroshot`<br/>`byt5_pawsx_zeroshot`<br/>`byt5_tydiqa_zeroshot`<br/>`byt5_ner_zeroshot` |
| **Translate-train** | English + machine-translated data | All target languages | Leverage machine translation for training data augmentation | `byt5_xnli_translate_train`<br/>`byt5_pawsx_translate_train`<br/>`byt5_tydiqa_translate_train` |
| **Multilingual** | All languages | All languages | Full multilingual training and evaluation | `byt5_ner_multilingual` |

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:224-230](), [byt5/tasks.py:642-646]()

## Task and Mixture Count Summary

The data pipeline registers a comprehensive set of tasks and mixtures:

### Task Counts by Category

| Category | Task Pattern | Approximate Count | Registry Calls |
|----------|--------------|-------------------|----------------|
| mC4 Pre-training | `byt5_mc4.{lang}` | 100+ | [byt5/tasks.py:57-80]() |
| XNLI | `byt5_xnli_*` | 17 | [byt5/tasks.py:95-139]() |
| PAWS-X | `byt5_pawsx_*` | 9 | [byt5/tasks.py:166-215]() |
| TyDiQA | `byt5_tydiqa_*` | 11 | [byt5/tasks.py:246-274](), [byt5/tasks.py:281-326]() |
| SQuAD/XQuAD/MLQA | `byt5_{squad,xquad,mlqa}_*` | 20+ | [byt5/tasks.py:329-435]() |
| WikiAnn NER | `byt5_ner_*` | 80 | [byt5/tasks.py:611-633]() |
| WMT Translation | `byt5_wmt*` | 10+ | [byt5/tasks.py:569-600]() |
| SuperGLUE | `byt5_super_glue_*` | 11 | [byt5/tasks.py:470-544]() |
| GLUE | `byt5_glue_*` | 9 | [byt5/tasks.py:547-567]() |
| WikiLingua | `byt5_wikilingua.*` | 4 | [byt5/tasks.py:448-468]() |
| SIGMORPHON Task 1 | `byt5_sigmorphon_2020_task1.*` | 15 | [byt5/sigmorphon.py:102-119]() |
| SIGMORPHON Task 0 | `byt5_sigmorphon_2020_task0.*` | 90+ | [byt5/sigmorphon.py:242-273]() |

### Mixture Count

Approximately **26+ mixtures** registered across:
- Pre-training: 1 mixture (`byt5_mc4`)
- Zero-shot: 5 mixtures
- Translate-train: 4 mixtures
- Multilingual: 2 mixtures
- Benchmark collections: 4 mixtures (SuperGLUE, GLUE proportional, WikiLingua, SIGMORPHON)
- Task-specific: 10+ mixtures (TyDiQA, XQuAD, MLQA, etc.)

**Sources:** [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

## Integration with Training

The data pipeline integrates with the training system through module imports:

**Training Integration Pattern:**

```mermaid
flowchart LR
    CLI["Command Line<br/>--module_import='byt5.tasks'<br/>--gin_param='MIXTURE_NAME=...'"]
    Main["mesh_transformer_main<br/>Main training script"]
    Import["Import byt5.tasks<br/>Import byt5.sigmorphon"]
    Registry["Task/Mixture Registries<br/>Populated with all tasks"]
    Lookup["Lookup by MIXTURE_NAME<br/>seqio.get_mixture_or_task()"]
    Dataset["tf.data.Dataset<br/>Training batches"]
    
    CLI --> Main
    Main --> Import
    Import --> Registry
    Registry --> Lookup
    Lookup --> Dataset
```

**Usage Example:**

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --module_import="byt5.sigmorphon" \
  --gin_param="MIXTURE_NAME = 'byt5_xnli_zeroshot'"
```

The `--module_import` flag executes the task registration code, populating the registries. The `MIXTURE_NAME` gin parameter specifies which mixture to use for training/evaluation.

**Sources:** [byt5/tasks.py:1-665](), Diagram 3 from high-level architecture

## Data Source Types

The pipeline uses three primary data source types:

### seqio.TfdsDataSource

Used for TensorFlow Datasets (TFDS) integration:

```python
source=seqio.TfdsDataSource(
    tfds_name="xnli:1.1.0",
    splits=["validation", "test"]
)
```

**Used by:** Most tasks including XNLI, PAWS-X, TyDiQA, SQuAD, WikiAnn, WMT [byt5/tasks.py:107-108]()

### seqio.TextLineDataSource

Used for TSV/text file data:

```python
source=seqio.TextLineDataSource(
    split_to_filepattern={
        'train': f'{data_dir}/train/{lang}_train.tsv',
        'validation': f'{data_dir}/dev/{lang}_dev.tsv',
        'test': f'{data_dir}/test/{lang}_test.tsv'
    }
)
```

**Used by:** SIGMORPHON tasks [byt5/sigmorphon.py:106-110]()

### seqio.FunctionDataSource

Used for custom dataset generation:

```python
source=seqio.FunctionDataSource(
    dataset_fn=utils.xquad_all_langs_dataset_fn,
    splits=["test"]
)
```

**Used by:** All-languages aggregation tasks [byt5/tasks.py:375-376](), [byt5/tasks.py:209-211]()

**Sources:** [byt5/tasks.py:107-108](), [byt5/sigmorphon.py:106-110](), [byt5/tasks.py:375-376]()

---

# Page: Task Registry (tasks.py)

# Task Registry (tasks.py)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document provides comprehensive documentation for [byt5/tasks.py](byt5/tasks.py:1-666)(), the core data pipeline component with the highest importance score (11.91) in the ByT5 repository. This file defines and registers over 100 individual tasks and 26+ task mixtures that enable pre-training and fine-tuning of ByT5 models across diverse NLP benchmarks.

The task registry handles:
- Task definitions with dataset sources, preprocessors, and metrics
- Mixture composition for training and evaluation
- Cross-lingual evaluation strategies (zero-shot, translate-train, multilingual)
- Byte-level feature configuration for tokenizer-free processing

For information about SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For details on preprocessing and data flow, see [Preprocessing and Data Flow](#3.4). For evaluation strategies across tasks, see [Cross-lingual Evaluation Strategies](#3.5).

**Sources:** [byt5/tasks.py:1-666]()

## Core Registry Architecture

### Task and Mixture Registry System

The ByT5 task system uses the `seqio` library to implement a two-tier registration pattern. Tasks are registered individually in `TaskRegistry`, then composed into mixtures in `MixtureRegistry`.

**Diagram: Registry Architecture**

```mermaid
graph TB
    subgraph "Data Sources"
        TFDS["TensorFlow Datasets<br/>(TFDS)"]
        FnSource["seqio.FunctionDataSource"]
    end
    
    subgraph "Task Definition Components"
        Source["source<br/>(TfdsDataSource or FunctionDataSource)"]
        Preproc["preprocessors<br/>(list of functions)"]
        Features["output_features<br/>(DEFAULT_BYTE_OUTPUT_FEATURES)"]
        Metrics["metric_fns<br/>(accuracy, squad, bleu, etc.)"]
        Postproc["postprocess_fn<br/>(optional)"]
    end
    
    subgraph "Registration Layer"
        TaskReg["seqio.TaskRegistry.add()"]
        MixReg["seqio.MixtureRegistry.add()"]
    end
    
    subgraph "Task Storage"
        IndivTasks["Individual Tasks<br/>100+ tasks<br/>(e.g., byt5_xnli_train)"]
        Mixtures["Task Mixtures<br/>26+ mixtures<br/>(e.g., byt5_xnli_zeroshot)"]
    end
    
    TFDS --> Source
    FnSource --> Source
    
    Source --> TaskReg
    Preproc --> TaskReg
    Features --> TaskReg
    Metrics --> TaskReg
    Postproc --> TaskReg
    
    TaskReg --> IndivTasks
    IndivTasks --> MixReg
    MixReg --> Mixtures
```

**Sources:** [byt5/tasks.py:58-83](), [byt5/tasks.py:95-149]()

### Core Constants and Defaults

The file defines several critical constants that standardize task configuration across all registered tasks.

**Table: Core Constants**

| Constant | Value | Purpose | Line Reference |
|----------|-------|---------|----------------|
| `MEAN_NOISE_SPAN_LENGTH` | `20` | Controls span corruption for pre-training | [byt5/tasks.py:32]() |
| `DEFAULT_TEMPERATURE` | `1.0 / 0.3` (~3.33) | Temperature for mixture sampling | [byt5/tasks.py:33]() |
| `DEFAULT_MIX_RATE` | `rate_num_examples` with temperature | Proportional mixture rate function | [byt5/tasks.py:34-35]() |
| `DEFAULT_PREPROCESSORS` | `[tokenize, CacheDatasetPlaceholder, append_eos_after_trim]` | Standard preprocessing pipeline | [byt5/tasks.py:37-41]() |
| `DEFAULT_BYTE_OUTPUT_FEATURES` | `ByteVocabulary` for inputs/targets | Byte-level feature specification | [byt5/tasks.py:43-46]() |

**Sources:** [byt5/tasks.py:32-46]()

### Output Features Configuration

The `DEFAULT_BYTE_OUTPUT_FEATURES` dictionary defines the vocabulary and features for both inputs and targets, using `ByteVocabulary` to enable tokenizer-free processing.

```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

The file also defines `FEATURE_MAP` to support both ByT5 (byte-level) and mT5 (subword-level) configurations:

```python
FEATURE_MAP = {
    "byt5": DEFAULT_BYTE_OUTPUT_FEATURES,
    "mt5": DEFAULT_MT5_OUTPUT_FEATURES,
}
```

**Sources:** [byt5/tasks.py:43-51]()

## Task Registration Pattern

### Standard Task Registration Structure

All tasks follow a consistent registration pattern using `seqio.TaskRegistry.add()`. Here's the general structure:

**Diagram: Task Registration Pattern**

```mermaid
graph LR
    TaskName["Task Name<br/>(string identifier)"]
    Source["source parameter<br/>(TfdsDataSource)"]
    Preproc["preprocessors parameter<br/>(list of functions)"]
    Output["output_features parameter<br/>(DEFAULT_BYTE_OUTPUT_FEATURES)"]
    Metrics["metric_fns parameter<br/>(list of metric functions)"]
    Postproc["postprocess_fn parameter<br/>(optional)"]
    
    TaskName --> RegCall["seqio.TaskRegistry.add()"]
    Source --> RegCall
    Preproc --> RegCall
    Output --> RegCall
    Metrics --> RegCall
    Postproc --> RegCall
    
    RegCall --> Registry["Task stored in<br/>seqio.TaskRegistry"]
```

**Example: XNLI Training Task**

[byt5/tasks.py:95-103]() demonstrates the pattern:

```python
seqio.TaskRegistry.add(
    "byt5_xnli_train",
    source=seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0", splits=["train"]),
    preprocessors=[
        preprocessors.process_mnli,
        *DEFAULT_PREPROCESSORS,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy])
```

**Sources:** [byt5/tasks.py:95-103]()

### Preprocessor Composition

Tasks compose task-specific preprocessors with `DEFAULT_PREPROCESSORS` using the spread operator. The standard flow is:

1. **Task-specific preprocessor** (e.g., `process_mnli`, `xquad`, `wikiann`)
2. **`tokenize`** - Converts text to byte IDs using `ByteVocabulary`
3. **`CacheDatasetPlaceholder`** - Marks caching point
4. **`append_eos_after_trim`** - Adds end-of-sequence token after trimming

**Sources:** [byt5/tasks.py:37-41](), [byt5/tasks.py:98-101]()

## Pre-training Tasks

### mC4 Language Tasks

The pre-training corpus consists of mC4 (multilingual Common Crawl) covering 100+ languages. Each language gets an individual task with span corruption preprocessing.

**Diagram: mC4 Task Generation Pattern**

```mermaid
graph TB
    MC4Langs["MC4_LANGS<br/>(tfds.text.c4.MC4_LANGUAGES)"]
    
    subgraph "For Each Language"
        TaskName["Task: byt5_mc4.{lang}"]
        Source["TfdsDataSource<br/>c4/multilingual:3.0.1"]
        Rekey["rekey preprocessor<br/>(inputs=None, targets=text)"]
        Tokenize["tokenize<br/>(ByteVocabulary)"]
        Cache["CacheDatasetPlaceholder"]
        SpanCorrupt["span_corruption<br/>(mean_noise_span_length=20)"]
        AppendEOS["append_eos_after_trim"]
    end
    
    MixtureReg["seqio.MixtureRegistry.add<br/>('byt5_mc4', all_tasks)"]
    
    MC4Langs --> TaskName
    TaskName --> Source
    Source --> Rekey
    Rekey --> Tokenize
    Tokenize --> Cache
    Cache --> SpanCorrupt
    SpanCorrupt --> AppendEOS
    AppendEOS --> TaskReg["seqio.TaskRegistry"]
    
    TaskReg --> MixtureReg
```

**Key Implementation Details:**

- **Language codes:** Hyphens in language codes are replaced with underscores (e.g., `zh-CN` → `byt5_mc4.zh_CN`)
- **Data splits:** Training split uses language code directly; validation uses `{lang}-validation` suffix
- **Span corruption:** Denoising objective with mean noise span length of 20 bytes
- **No metrics:** Pre-training tasks use `metric_fns=[]` since evaluation happens on downstream tasks

**Sources:** [byt5/tasks.py:53-83]()

### mC4 Mixture

All individual mC4 language tasks are composed into the `byt5_mc4` mixture using proportional sampling based on dataset size with temperature scaling.

```python
mc4 = ["byt5_mc4.{}".format(lang.replace("-", "_")) for lang in MC4_LANGS]
seqio.MixtureRegistry.add("byt5_mc4", mc4, default_rate=DEFAULT_MIX_RATE)
```

**Sources:** [byt5/tasks.py:82-83]()

## Fine-tuning Task Categories

### Natural Language Inference (NLI)

#### XNLI Tasks

XNLI evaluates cross-lingual natural language inference across 15 languages. The system implements both zero-shot and translate-train strategies.

**Diagram: XNLI Task Structure**

```mermaid
graph TB
    subgraph "Training Tasks"
        TrainEN["byt5_xnli_train<br/>(English MNLI)"]
        TransTrain["byt5_xnli_translate_train.{lang}<br/>(14 languages, machine-translated)"]
    end
    
    subgraph "Evaluation Tasks"
        DevTest["byt5_xnli_dev_test.{lang}<br/>(15 languages)"]
        AllLangs["byt5_xnli_dev_test.all_langs<br/>(all languages combined)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_xnli_zeroshot<br/>(English train + multilingual eval)"]
        TransTrainMix["byt5_xnli_translate_train<br/>(English + translated train + multilingual eval)"]
    end
    
    TrainEN --> ZeroShot
    DevTest --> ZeroShot
    AllLangs --> ZeroShot
    
    TrainEN --> TransTrainMix
    TransTrain --> TransTrainMix
    DevTest --> TransTrainMix
    AllLangs --> TransTrainMix
```

**XNLI Languages:** `ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh`

**Task Details:**

- **`byt5_xnli_train`**: English MNLI training data from `multi_nli:1.1.0` ([byt5/tasks.py:95-103]())
- **`byt5_xnli_dev_test.{lang}`**: XNLI validation/test splits from `xnli:1.1.0` ([byt5/tasks.py:105-115]())
- **`byt5_xnli_translate_train.{lang}`**: Machine-translated training data from `xtreme_xnli:1.1.0` ([byt5/tasks.py:118-128]())
- **Preprocessor:** `preprocessors.process_xnli` with language filtering
- **Metric:** `metrics.accuracy`
- **Postprocessor:** None (classification task)

**Sources:** [byt5/tasks.py:86-149]()

#### PAWS-X Tasks

PAWS-X evaluates paraphrase identification across 7 languages.

**PAWS-X Languages:** Referenced from `utils.PAWSX_LANGS`

**Task Components:**

- **`byt5_paws`**: English training from `paws_x_wiki/en:1.0.0` ([byt5/tasks.py:166-173]())
- **`byt5_pawsx_dev_test.{lang}`**: Validation/test splits per language ([byt5/tasks.py:176-184]())
- **`byt5_pawsx_translate_train_original.{lang}`**: Machine translations from PAWS-X paper ([byt5/tasks.py:187-194]())
- **`byt5_pawsx_translate_train.{lang}`**: Machine translations from XTREME paper ([byt5/tasks.py:198-205]())
- **Preprocessor:** `t5.data.preprocessors.glue` with label names `["different_meaning", "paraphrase"]`
- **Postprocessor:** `t5.data.postprocessors.string_label_to_class_id`
- **Metric:** `metrics.accuracy`

**Mixtures:**

- **`byt5_pawsx_zeroshot`**: English training + multilingual evaluation ([byt5/tasks.py:218-222]())
- **`byt5_pawsx_translate_train`**: English + XTREME translations + multilingual evaluation ([byt5/tasks.py:224-230]())
- **`byt5_pawsx_translate_train_original`**: Uses PAWS-X paper translations ([byt5/tasks.py:232-239]())

**Sources:** [byt5/tasks.py:151-240]()

### Question Answering (QA)

#### TyDiQA GoldP Tasks

TyDiQA evaluates extractive QA across 9 typologically diverse languages using gold passage settings.

**TyDiQA Languages:** `ar, bn, en, fi, id, ko, ru, sw, te`

**Diagram: TyDiQA Task Organization**

```mermaid
graph TB
    subgraph "Data Sources"
        TFDS["tydi_qa/goldp:2.1.0"]
    end
    
    subgraph "Training Tasks"
        TrainDev["byt5_tydiqa_train_dev<br/>(all languages train+validation)"]
        TrainEN["byt5_tydiqa_train.en<br/>(English only train)"]
        TransTrain["byt5_tydiqa_translate_train.{lang}<br/>(8 languages, translated)"]
    end
    
    subgraph "Evaluation Tasks"
        DevLang["byt5_tydiqa_dev.{lang}<br/>(9 languages validation)"]
    end
    
    subgraph "Mixtures"
        Full["byt5_tydiqa<br/>(multilingual train+dev)"]
        ZeroShot["byt5_tydiqa_zeroshot<br/>(English train + multilingual eval)"]
        TransTrainMix["byt5_tydiqa_translate_train<br/>(English + translated train + multilingual eval)"]
    end
    
    TFDS --> TrainDev
    TFDS --> TrainEN
    TFDS --> TransTrain
    TFDS --> DevLang
    
    TrainDev --> Full
    DevLang --> Full
    
    TrainEN --> ZeroShot
    DevLang --> ZeroShot
    
    TrainEN --> TransTrainMix
    TransTrain --> TransTrainMix
    DevLang --> TransTrainMix
```

**Task Details:**

- **Preprocessor:** `preprocessors.xquad` (reused for TyDiQA format)
- **Postprocessor:** `t5.data.postprocessors.qa`
- **Metric:** `metrics.squad` (F1 and exact match)
- **English-only training:** Uses `preprocessors.filter_tydiqa_by_language` filter ([byt5/tasks.py:288]())
- **Translate-train splits:** TFDS provides `translate-train-{lang}` splits ([byt5/tasks.py:311]())

**Sources:** [byt5/tasks.py:242-327]()

#### SQuAD Tasks

English SQuAD provides the foundation for zero-shot cross-lingual QA evaluation.

**Task:** `byt5_squad_train_dev` from `squad/v1.1:3.0.0` ([byt5/tasks.py:329-339]())

**Sources:** [byt5/tasks.py:328-339]()

#### XQuAD Tasks

XQuAD extends SQuAD to 11 languages with machine-translated training data and human-translated test data.

**XQuAD Languages:** Referenced from `utils.XQUAD_LANGS_TRAIN_DEV` and `utils.XQUAD_LANGS_TEST`

**Task Types:**

- **`byt5_xquad_translate_train_dev.{lang}`**: Machine-translated train/dev splits ([byt5/tasks.py:343-357]())
- **`byt5_xquad_test.{lang}`**: Human-translated test splits ([byt5/tasks.py:359-370]())
- **`byt5_xquad_test.all_langs`**: Aggregated test data via `utils.xquad_all_langs_dataset_fn` ([byt5/tasks.py:373-383]())

**Mixtures:**

- **`byt5_xquad_zeroshot`**: SQuAD train/dev + XQuAD test ([byt5/tasks.py:386-391]())
- **`byt5_xquad_translate_train`**: Includes English SQuAD + translated train/dev + test ([byt5/tasks.py:398-403]())

**Sources:** [byt5/tasks.py:341-403]()

#### MLQA Tasks

MLQA evaluates QA across 7 languages with cross-lingual test sets.

**MLQA Languages:** `ar, de, en, es, hi, vi, zh`

**Task:** `byt5_mlqa_dev_test.{lang}` from `mlqa/{lang}:1.0.0` ([byt5/tasks.py:409-420]())

**Unique Features:**

- **Language-specific metrics:** Uses `mt5_metrics.mlqa` with `lang` parameter ([byt5/tasks.py:420]())
- **Cross-lingual evaluation:** Test sets include cross-lingual question-context pairs

**Mixtures:**

- **`byt5_mlqa_zeroshot`**: SQuAD training + MLQA multilingual evaluation ([byt5/tasks.py:423-425]())
- **`byt5_mlqa_translate_train`**: Uses XQuAD translated data for training ([byt5/tasks.py:428-435]())

**Sources:** [byt5/tasks.py:405-436]()

### Summarization Tasks

#### WikiLingua

WikiLingua provides cross-lingual summarization from GEM dataset for 4 languages.

**WikiLingua Languages:** `es, ru, tr, vi`

**Notable Features:**

- **Dual model support:** Tasks registered for both `byt5` and `mt5` models using `FEATURE_MAP` ([byt5/tasks.py:448-462]())
- **Data leakage warning:** Comment notes English target summaries appear across language training sets ([byt5/tasks.py:441-445]())
- **Preprocessor:** `t5.data.preprocessors.rekey` mapping `source` → `inputs`, `target` → `targets`
- **Metrics:** `metrics.rouge`

**Sources:** [byt5/tasks.py:438-468]()

#### GEM-XSum

English summarization task from GEM dataset.

**Task:** `byt5_gem_xsum` from `gem/xsum:1.0.1` ([byt5/tasks.py:653-664]())

**Configuration:**

- **Preprocessor:** `t5.data.preprocessors.summarize` with `article_key="document"`, `summary_key="target"`
- **Metrics:** `metrics.bleu` and `metrics.rouge` (rouge1, rouge2, rougeL, rougeLsum)

**Sources:** [byt5/tasks.py:648-664]()

### Classification Benchmarks

#### SuperGLUE Tasks

SuperGLUE tasks are registered dynamically from TFDS builder configs.

**Diagram: SuperGLUE Task Generation**

```mermaid
graph LR
    Builders["tfds.text.super_glue.SuperGlue.builder_configs"]
    
    subgraph "Task Processing"
        Skip["Skip WSC variants<br/>(custom implementation below)"]
        AXBRekey["Special rekey for AXB<br/>(premise/hypothesis mapping)"]
        Standard["Standard GLUE preprocessor<br/>(other tasks)"]
    end
    
    TaskReg["seqio.TaskRegistry.add<br/>(byt5_super_glue_{name}_v102)"]
    
    Builders --> Skip
    Builders --> AXBRekey
    Builders --> Standard
    
    AXBRekey --> TaskReg
    Standard --> TaskReg
```

**Special Cases:**

- **WSC (Winograd Schema Challenge):** Custom simplified implementation ([byt5/tasks.py:513-536]())
  - **`byt5_super_glue_wsc_v102_simple_train`**: Training with correct referents only
  - **`byt5_super_glue_wsc_v102_simple_eval`**: Evaluation with all referents
- **AXB:** Requires key remapping from `sentence1/sentence2` to `premise/hypothesis` ([byt5/tasks.py:476-485]())
- **AXG:** Test-only split ([byt5/tasks.py:494]())

**DPR (Definite Pronoun Resolution):**

- **Task:** `byt5_dpr_v001_simple` from `definite_pronoun_resolution:1.1.0` ([byt5/tasks.py:502-510]())
- **Preprocessor:** `t5.data.preprocessors.definite_pronoun_resolution_simple`

**Mixture:**

- **`byt5_super_glue_v102_proportional`**: Proportionally weighted mixture of all SuperGLUE tasks ([byt5/tasks.py:538-544]())

**Sources:** [byt5/tasks.py:470-544]()

#### GLUE Tasks

GLUE tasks follow similar dynamic registration pattern.

**Mixture:** `byt5_glue_v002_proportional` with proportional weighting ([byt5/tasks.py:562-567]())

**Sources:** [byt5/tasks.py:547-567]()

### Translation Tasks (WMT)

WMT translation tasks are generated from TFDS builder configs for various language pairs.

**Task Generation Pattern:**

```python
for prefix, b, tfds_version in t5.data.tasks.b_configs:
  seqio.TaskRegistry.add(
      "byt5_wmt%s_%s%s_v003" % (prefix, b.language_pair[1], b.language_pair[0]),
      source=seqio.TfdsDataSource(tfds_name="wmt%s_translate/%s:%s" %
                                  (prefix, b.name, tfds_version)),
      preprocessors=[
          functools.partial(
              t5.data.preprocessors.translate,
              source_language=b.language_pair[1],
              target_language=b.language_pair[0],
          ),
          *DEFAULT_PREPROCESSORS,
      ],
      metric_fns=[metrics.bleu],
      output_features=DEFAULT_BYTE_OUTPUT_FEATURES)
```

**Special Case: T2T English-German**

- **Task:** `byt5_wmt_t2t_ende_v003` from `wmt_t2t_translate/de-en:1.0.0` ([byt5/tasks.py:587-600]())

**Sources:** [byt5/tasks.py:569-600]()

### Named Entity Recognition (NER)

WikiAnn NER tasks cover 40 languages with separate training and evaluation tasks.

**NER Languages:** `af, ar, bg, bn, de, el, en, es, et, eu, fa, fi, fr, he, hi, hu, id, it, ja, jv, ka, kk, ko, ml, mr, ms, my, nl, pt, ru, sw, ta, te, th, tl, tr, ur, vi, yo, zh`

**Diagram: NER Task Structure**

```mermaid
graph TB
    subgraph "Per-Language Tasks"
        Train["byt5_ner_train.{lang}<br/>(train split)"]
        Eval["byt5_ner_eval.{lang}<br/>(validation + test splits)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_ner_zeroshot<br/>(English train + all languages eval)"]
        Multi["byt5_ner_multilingual<br/>(all languages train + all languages eval)"]
    end
    
    Train --> Multi
    Eval --> Multi
    
    Train -- "English only" --> ZeroShot
    Eval -- "all languages" --> ZeroShot
```

**Configuration:**

- **Preprocessor:** `preprocessors.wikiann`
- **Metric:** `mt5_metrics.span_f1`
- **TFDS:** `wikiann/{lang}:1.0.0`

**Sources:** [byt5/tasks.py:602-646]()

## Mixture Composition Patterns

### Rate Functions

Mixtures use different rate functions to control sampling:

**Table: Mixture Rate Functions**

| Rate Type | Function | Use Case | Example |
|-----------|----------|----------|---------|
| `DEFAULT_MIX_RATE` | `rate_num_examples(temperature=3.33)` | Pre-training, proportional to dataset size | `byt5_mc4` |
| `default_rate=1.0` | Equal weighting per task | Fine-tuning mixtures | `byt5_xnli_zeroshot` |
| Proportional weights | Task-specific weights from weight mapping | SuperGLUE/GLUE | `byt5_super_glue_v102_proportional` |

**Sources:** [byt5/tasks.py:34-35](), [byt5/tasks.py:142]()

### Mixture Organization Strategy

Mixtures are organized by evaluation strategy:

**Diagram: Mixture Composition Patterns**

```mermaid
graph TB
    subgraph "Training Tasks"
        ENTrain["English Training Task"]
        TransTrain["Translated Training Tasks"]
        MultiTrain["Multilingual Training Tasks"]
    end
    
    subgraph "Evaluation Tasks"
        ENEval["English Evaluation"]
        MultiEval["Multilingual Evaluation"]
        PerLang["Per-Language Evaluation"]
        AllLangs["All-Languages Combined Evaluation"]
    end
    
    subgraph "Mixture Types"
        ZeroShot["Zero-Shot Mixture<br/>(English train only)"]
        TransTrainMix["Translate-Train Mixture<br/>(English + translated)"]
        MultiMix["Multilingual Mixture<br/>(all languages)"]
    end
    
    ENTrain --> ZeroShot
    MultiEval --> ZeroShot
    PerLang --> ZeroShot
    AllLangs --> ZeroShot
    
    ENTrain --> TransTrainMix
    TransTrain --> TransTrainMix
    MultiEval --> TransTrainMix
    PerLang --> TransTrainMix
    AllLangs --> TransTrainMix
    
    MultiTrain --> MultiMix
    MultiEval --> MultiMix
    PerLang --> MultiMix
```

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:218-230](), [byt5/tasks.py:636-646]()

## Cross-lingual Evaluation Strategies

The task registry implements three primary cross-lingual evaluation strategies across multiple benchmarks.

### Strategy Comparison Table

| Strategy | Training Data | Evaluation Data | Task Examples |
|----------|---------------|-----------------|---------------|
| **Zero-Shot** | English only | All languages | `byt5_xnli_zeroshot`, `byt5_pawsx_zeroshot`, `byt5_tydiqa_zeroshot`, `byt5_xquad_zeroshot`, `byt5_mlqa_zeroshot`, `byt5_ner_zeroshot` |
| **Translate-Train** | English + machine-translated | All languages | `byt5_xnli_translate_train`, `byt5_pawsx_translate_train`, `byt5_tydiqa_translate_train`, `byt5_xquad_translate_train`, `byt5_mlqa_translate_train` |
| **Multilingual** | All languages | All languages | `byt5_tydiqa`, `byt5_ner_multilingual` |

### Strategy Implementation Patterns

**Zero-Shot Pattern:**

```python
# Example: XNLI Zero-Shot
xnli_zeroshot = (
    ["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] +
    ["byt5_xnli_dev_test.{}".format(lang) for lang in XNLI_LANGS]
)
seqio.MixtureRegistry.add("byt5_xnli_zeroshot", xnli_zeroshot, default_rate=1.0)
```

**Translate-Train Pattern:**

```python
# Example: XNLI Translate-Train
xnli_translate_train = xnli_zeroshot + [
    "byt5_xnli_translate_train.{}".format(lang)
    for lang in XNLI_LANGS if lang != "en"
]
seqio.MixtureRegistry.add("byt5_xnli_translate_train", xnli_translate_train, default_rate=1.0)
```

**Multilingual Pattern:**

```python
# Example: NER Multilingual
seqio.MixtureRegistry.add(
    "byt5_ner_multilingual",
    ["byt5_ner_train.{}".format(lang) for lang in NER_LANGS] +
    ["byt5_ner_eval.{}".format(lang) for lang in NER_LANGS],
    default_rate=1.0)
```

**Sources:** [byt5/tasks.py:140-149](), [byt5/tasks.py:224-230](), [byt5/tasks.py:642-646]()

## Task Naming Conventions

All tasks and mixtures follow consistent naming conventions for easy identification.

**Table: Naming Patterns**

| Pattern | Format | Example | Purpose |
|---------|--------|---------|---------|
| Pre-training | `byt5_mc4.{lang}` | `byt5_mc4.en`, `byt5_mc4.zh_CN` | mC4 language-specific task |
| Training task | `byt5_{benchmark}_train` | `byt5_xnli_train` | English training data |
| Training task (lang-specific) | `byt5_{benchmark}_train.{lang}` | `byt5_tydiqa_train.en` | Language-filtered training |
| Evaluation task | `byt5_{benchmark}_dev_test.{lang}` | `byt5_xnli_dev_test.ar` | Per-language evaluation |
| All-languages eval | `byt5_{benchmark}_dev_test.all_langs` | `byt5_xnli_dev_test.all_langs` | Combined multilingual eval |
| Translate-train | `byt5_{benchmark}_translate_train.{lang}` | `byt5_xnli_translate_train.de` | Machine-translated training |
| Combined task | `byt5_{benchmark}_train_dev` | `byt5_squad_train_dev` | Training + validation combined |
| Zero-shot mixture | `byt5_{benchmark}_zeroshot` | `byt5_xnli_zeroshot` | Zero-shot evaluation mixture |
| Translate-train mixture | `byt5_{benchmark}_translate_train` | `byt5_xnli_translate_train` | Translate-train mixture |
| Multilingual mixture | `byt5_{benchmark}_multilingual` | `byt5_ner_multilingual` | Multilingual training mixture |
| Pre-training mixture | `byt5_mc4` | `byt5_mc4` | All mC4 languages |

**Sources:** [byt5/tasks.py:58-646]()

## Summary: Complete Task and Mixture Registry

### Registered Tasks by Category

**Table: Task Count by Category**

| Category | Task Count | Languages | Example Tasks |
|----------|------------|-----------|---------------|
| **Pre-training (mC4)** | 100+ | 100+ | `byt5_mc4.en`, `byt5_mc4.de`, `byt5_mc4.zh_CN` |
| **XNLI** | 32 | 15 | `byt5_xnli_train`, `byt5_xnli_dev_test.{lang}`, `byt5_xnli_translate_train.{lang}` |
| **PAWS-X** | 22 | 7 | `byt5_paws`, `byt5_pawsx_dev_test.{lang}`, `byt5_pawsx_translate_train.{lang}` |
| **TyDiQA** | 20 | 9 | `byt5_tydiqa_train_dev`, `byt5_tydiqa_dev.{lang}`, `byt5_tydiqa_translate_train.{lang}` |
| **XQuAD** | 24 | 11 | `byt5_xquad_translate_train_dev.{lang}`, `byt5_xquad_test.{lang}` |
| **MLQA** | 7 | 7 | `byt5_mlqa_dev_test.{lang}` |
| **NER (WikiAnn)** | 80 | 40 | `byt5_ner_train.{lang}`, `byt5_ner_eval.{lang}` |
| **SuperGLUE** | 11 | 1 (English) | `byt5_super_glue_*_v102`, `byt5_dpr_v001_simple` |
| **GLUE** | 9 | 1 (English) | `byt5_glue_*_v002` |
| **WMT** | ~40 | Multiple pairs | `byt5_wmt*_*_v003` |
| **WikiLingua** | 4 | 4 | `byt5_wikilingua.{lang}` |
| **GEM-XSum** | 1 | 1 (English) | `byt5_gem_xsum` |
| **SQuAD** | 1 | 1 (English) | `byt5_squad_train_dev` |

### Registered Mixtures

**Table: Complete Mixture Registry**

| Mixture Name | Purpose | Component Tasks |
|--------------|---------|-----------------|
| `byt5_mc4` | Pre-training | All 100+ mC4 language tasks |
| `byt5_xnli_zeroshot` | XNLI zero-shot evaluation | English train + all language eval |
| `byt5_xnli_translate_train` | XNLI translate-train | English + translated train + all language eval |
| `byt5_pawsx_zeroshot` | PAWS-X zero-shot | English train + all language eval |
| `byt5_pawsx_translate_train` | PAWS-X translate-train (XTREME) | English + translated train + all language eval |
| `byt5_pawsx_translate_train_original` | PAWS-X translate-train (original paper) | All language translated train + eval |
| `byt5_tydiqa` | TyDiQA multilingual | All language train + dev |
| `byt5_tydiqa_zeroshot` | TyDiQA zero-shot | English train + all language eval |
| `byt5_tydiqa_translate_train` | TyDiQA translate-train | English + translated train + all language eval |
| `byt5_xquad_zeroshot` | XQuAD zero-shot | SQuAD train/dev + XQuAD test |
| `byt5_xquad_translate_train` | XQuAD translate-train | SQuAD + translated train/dev + test |
| `byt5_mlqa_zeroshot` | MLQA zero-shot | SQuAD train/dev + MLQA eval |
| `byt5_mlqa_translate_train` | MLQA translate-train | SQuAD + XQuAD translated + MLQA eval |
| `byt5_wikilingua` | WikiLingua summarization | 4 language summarization tasks |
| `byt5_super_glue_v102_proportional` | SuperGLUE benchmark | All SuperGLUE tasks (proportional) |
| `byt5_glue_v002_proportional` | GLUE benchmark | All GLUE tasks (proportional) |
| `byt5_ner_zeroshot` | NER zero-shot | English train + all language eval |
| `byt5_ner_multilingual` | NER multilingual | All language train + eval |

**Sources:** [byt5/tasks.py:83](), [byt5/tasks.py:142](), [byt5/tasks.py:149](), [byt5/tasks.py:222](), [byt5/tasks.py:230](), [byt5/tasks.py:237](), [byt5/tasks.py:274](), [byt5/tasks.py:299](), [byt5/tasks.py:326](), [byt5/tasks.py:391](), [byt5/tasks.py:403](), [byt5/tasks.py:425](), [byt5/tasks.py:435](), [byt5/tasks.py:468](), [byt5/tasks.py:544](), [byt5/tasks.py:567](), [byt5/tasks.py:639](), [byt5/tasks.py:646]()

---

# Page: SIGMORPHON Tasks

# SIGMORPHON Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)

</details>



## Purpose and Scope

This document describes the SIGMORPHON 2020 shared task integration in the ByT5 codebase. The module [byt5/sigmorphon.py]() registers tasks for two SIGMORPHON 2020 shared tasks:

1. **Task 1**: Multilingual Grapheme-to-Phoneme (G2P) Conversion covering 15 languages
2. **Task 0**: Typologically Diverse Morphological Inflection covering 90 languages (45 surprise + 45 development languages)

These tasks enable evaluation of ByT5's byte-level processing on character-level morphological and phonological transformations across 105 total languages. For general task registration and the broader data pipeline, see [Task Registry (tasks.py)](#3.1). For task validation, see [Task Testing and Validation](#3.3).

**Sources**: [byt5/sigmorphon.py:1-274]()

---

## System Architecture

The SIGMORPHON integration follows a consistent pattern for both tasks: data loading from TSV files, language-specific preprocessing, registration to `seqio.TaskRegistry`, and composition into mixtures via `t5.data.MixtureRegistry`.

### High-Level Task Structure

```mermaid
graph TD
    subgraph "SIGMORPHON 2020 Tasks"
        Task1["Task 1: G2P Conversion<br/>15 languages"]
        Task0["Task 0: Morphological Inflection<br/>90 languages"]
    end
    
    subgraph "Data Sources"
        Task1Data["TextLineDataSource<br/>train/dev/test TSV files"]
        Task0Data["TextLineDataSource<br/>train/dev/test TSV files"]
    end
    
    subgraph "Preprocessing"
        Task1Preproc["get_2020_task1_preprocessor()<br/>language prefix + input"]
        Task0Preproc["get_2020_task0_preprocessor()<br/>language + lemma + features"]
        DefaultPreproc["DEFAULT_PREPROCESSORS"]
    end
    
    subgraph "Output Features"
        ByteFeatures["DEFAULT_BYTE_OUTPUT_FEATURES"]
        MT5Features["DEFAULT_MT5_OUTPUT_FEATURES"]
    end
    
    subgraph "Registry System"
        TaskReg["seqio.TaskRegistry"]
        MixReg["t5.data.MixtureRegistry"]
    end
    
    subgraph "Evaluation"
        Task1Metrics["metrics_task1_2020()<br/>WER + LER"]
        Task0Metrics["metrics_task0_2020()<br/>Accuracy + Distance"]
    end
    
    Task1 --> Task1Data
    Task0 --> Task0Data
    
    Task1Data --> Task1Preproc
    Task0Data --> Task0Preproc
    
    Task1Preproc --> DefaultPreproc
    Task0Preproc --> DefaultPreproc
    
    DefaultPreproc --> ByteFeatures
    DefaultPreproc --> MT5Features
    
    ByteFeatures --> TaskReg
    MT5Features --> TaskReg
    
    TaskReg --> MixReg
    
    TaskReg --> Task1Metrics
    TaskReg --> Task0Metrics
```

**Sources**: [byt5/sigmorphon.py:36-274]()

---

## Task 1: Grapheme-to-Phoneme Conversion

Task 1 implements the SIGMORPHON 2020 Shared Task 1, which focuses on converting written text (graphemes) to phonetic representations (phonemes). This is a sequence-to-sequence transformation task.

### Language Coverage

Task 1 covers 15 languages defined in [byt5/sigmorphon.py:94-97]():

| Language Code | Language Name | Language Code | Language Name |
|--------------|---------------|--------------|---------------|
| `arm` | Armenian | `bul` | Bulgarian |
| `fre` | French | `geo` | Georgian |
| `hin` | Hindi | `hun` | Hungarian |
| `ice` | Icelandic | `kor` | Korean |
| `lit` | Lithuanian | `gre` | Greek |
| `ady` | Adyghe | `dut` | Dutch |
| `jpn` | Japanese | `rum` | Romanian |
| `vie` | Vietnamese | | |

**Sources**: [byt5/sigmorphon.py:94-97]()

### Data Format and Preprocessing

#### Input Format

Each data file is a TSV (tab-separated values) file with 2 fields per line:
- **Field 0**: Grapheme sequence (written form)
- **Field 1**: Phoneme sequence (pronunciation)

#### Preprocessing Pipeline

The preprocessing function `get_2020_task1_preprocessor()` at [byt5/sigmorphon.py:42-49]() creates a language-specific preprocessor:

```mermaid
graph LR
    RawTSV["Raw TSV Line<br/>'hello\tˈhɛloʊ'"]
    Preprocess["preprocess_tsv<br/>inputs_format: ' {lang} {0}'<br/>targets_format: '{1}'"]
    InputSeq["Input: ' arm hello'"]
    TargetSeq["Target: 'ˈhɛloʊ'"]
    ByteToken["ByteVocabulary<br/>tokenization"]
    Features["Output features<br/>with EOS"]
    
    RawTSV --> Preprocess
    Preprocess --> InputSeq
    Preprocess --> TargetSeq
    InputSeq --> ByteToken
    TargetSeq --> ByteToken
    ByteToken --> Features
```

The preprocessor:
1. Applies `preprocessors.preprocess_tsv` with language prefix (e.g., `' arm '`) prepended to the grapheme input
2. Uses the phoneme sequence as the target output
3. Chains with `DEFAULT_PREPROCESSORS` for byte tokenization

**Sources**: [byt5/sigmorphon.py:42-49]()

### Task Registration

Tasks are registered for both `byt5` and `mt5` prefixes at [byt5/sigmorphon.py:102-113]():

```mermaid
graph TD
    DataSource["seqio.TextLineDataSource<br/>train: {lang}_train.tsv<br/>validation: {lang}_dev.tsv<br/>test: {lang}_test.tsv"]
    Preprocessor["get_2020_task1_preprocessor(lang)<br/>+ DEFAULT_PREPROCESSORS"]
    Features["FEATURE_MAP[prefix]<br/>byt5 or mt5 features"]
    Metrics["metrics_task1_2020"]
    
    TaskName["Task Name Format:<br/>{prefix}_sigmorphon_2020_task1.{lang}<br/>Example: byt5_sigmorphon_2020_task1.arm"]
    
    DataSource --> TaskName
    Preprocessor --> TaskName
    Features --> TaskName
    Metrics --> TaskName
    
    TaskName --> Registry["seqio.TaskRegistry"]
```

Each task is registered with:
- **Task name**: `{prefix}_sigmorphon_2020_task1.{lang}` (e.g., `byt5_sigmorphon_2020_task1.arm`)
- **Data source**: `seqio.TextLineDataSource` pointing to train/dev/test TSV files
- **Preprocessors**: Language-specific preprocessor + default byte-level preprocessors
- **Output features**: Either `DEFAULT_BYTE_OUTPUT_FEATURES` or `DEFAULT_MT5_OUTPUT_FEATURES`
- **Metrics**: `metrics_task1_2020` function

**Sources**: [byt5/sigmorphon.py:100-113]()

### Evaluation Metrics

The evaluation function `metrics_task1_2020()` at [byt5/sigmorphon.py:52-91]() computes two metrics:

#### Word Error Rate (WER)

Percentage of predictions that do not exactly match the target:

```
WER = incorrect_predictions / total_predictions
```

#### Label Error Rate (LER)

Average edit distance normalized by target length:

```
LER = 100 × (total_edit_distance / total_target_length)
```

#### Edit Distance Computation

The edit distance implementation at [byt5/sigmorphon.py:55-72]() uses dynamic programming:

```mermaid
graph TD
    Input["Inputs: gold, hypo<br/>Character sequences"]
    InitTable["Initialize table[len+1][len+1]"]
    FillTable["Fill table using DP:<br/>table[i][j] = min(<br/>  table[i-1][j] + 1,<br/>  table[i][j-1] + 1,<br/>  table[i-1][j-1] + match_cost<br/>)"]
    Result["Return: table[-1][-1]"]
    
    Input --> InitTable
    InitTable --> FillTable
    FillTable --> Result
```

**Sources**: [byt5/sigmorphon.py:52-91]()

### Mixture Registration

All Task 1 languages are combined into a mixture at [byt5/sigmorphon.py:115-119]():

```
Mixture name: {prefix}_sigmorphon_2020_task1
Tasks: All 15 language tasks with equal weight (default_rate=1.0)
```

**Sources**: [byt5/sigmorphon.py:115-119]()

---

## Task 0: Morphological Inflection

Task 0 implements the SIGMORPHON 2020 Shared Task 0, which generates inflected word forms from a lemma and morphological features (e.g., converting "run" + "past tense" → "ran").

### Language Coverage

Task 0 covers 90 languages divided into two categories:

#### Surprise Languages (45 languages)

Defined at [byt5/sigmorphon.py:170-194](), organized by language family:

| Family | Count | Example Languages |
|--------|-------|-------------------|
| Romance | 8 | `frm`, `fur`, `cat`, `ast`, `xno`, `vec`, `lld`, `glg` |
| Turkic | 9 | `kir`, `bak`, `uzb`, `tuk`, `kaz`, `kjh`, `crh`, `aze`, `uig` |
| Uralic | 5 | `kpv`, `olo`, `lud`, `udm`, `vro` |
| Indo-Aryan | 4 | `urd`, `hin`, `ben`, `san` |
| Afro-Asiatic | 4 | `mlt`, `syc`, `orm` |
| Germanic | 3 | `gsw`, `nno`, `gml` |
| Iranian | 3 | `pus`, `fas`, `tgk` |
| Dravidian | 2 | `kan`, `tel` |
| Other | 7 | `dje`, `bod`, `cre`, `sna`, `ood`, `dak`, `evn`, `mwf` |

#### Development Languages (45 languages)

Defined at [byt5/sigmorphon.py:195-231](), organized by family:

| Family | Count | Example Languages |
|--------|-------|-------------------|
| Germanic | 10 | `swe`, `ang`, `frr`, `dan`, `gmh`, `nob`, `isl`, `nld`, `eng`, `deu` |
| Oto-Manguean | 10 | `azg`, `ctp`, `otm`, `ote`, `cpa`, `cly`, `czn`, `pei`, `zpv`, `xty` |
| Uralic | 13 | `vep`, `vot`, `fin`, `mdf`, `mhr`, `krl`, `izh`, `sme`, `est`, `liv`, `myv` |
| Niger-Congo | 9 | `lin`, `nya`, `gaa`, `zul`, `kon`, `lug`, `sot`, `swa`, `aka` |
| Austronesian | 5 | `mlg`, `mao`, `ceb`, `tgl`, `hil` |

**Sources**: [byt5/sigmorphon.py:170-231]()

### Data Format and Preprocessing

#### Input Format

Each data file is a TSV file with 3 fields per line:
- **Field 0**: Lemma (base form)
- **Field 1**: Inflected form (target output)
- **Field 2**: Morphological features (e.g., "V;PST;1;SG")

#### Preprocessing Pipeline

The preprocessing function `get_2020_task0_preprocessor()` at [byt5/sigmorphon.py:127-134]() creates a language-specific preprocessor:

```mermaid
graph LR
    RawTSV["Raw TSV Line<br/>'run\tran\tV;PST'"]
    Preprocess["preprocess_tsv<br/>inputs_format: '{lang} {0} form={2}'<br/>targets_format: '{1}'"]
    InputSeq["Input: 'eng run form=V;PST'"]
    TargetSeq["Target: 'ran'"]
    ByteToken["ByteVocabulary<br/>tokenization"]
    Features["Output features<br/>with EOS"]
    
    RawTSV --> Preprocess
    Preprocess --> InputSeq
    Preprocess --> TargetSeq
    InputSeq --> ByteToken
    TargetSeq --> ByteToken
    ByteToken --> Features
```

The preprocessor:
1. Applies `preprocessors.preprocess_tsv` with format: `{language} {lemma} form={features}`
2. Uses the inflected form as the target output
3. Chains with `DEFAULT_PREPROCESSORS` for byte tokenization

**Sources**: [byt5/sigmorphon.py:127-134]()

### Task Registration

Tasks are registered for each language at [byt5/sigmorphon.py:242-256]():

```mermaid
graph TD
    PathPrefix["Language Path Prefix<br/>e.g., 'SURPRISE-LANGUAGES/Romance/cat'"]
    ExtractLang["Extract language code<br/>e.g., 'cat'"]
    DataSource["seqio.TextLineDataSource<br/>train: {path_prefix}.trn<br/>validation: {path_prefix}.dev<br/>test: GOLD-TEST/{lang}.tst"]
    Preprocessor["get_2020_task0_preprocessor(lang)<br/>+ DEFAULT_PREPROCESSORS"]
    Features["FEATURE_MAP[prefix]"]
    Metrics["metrics_task0_2020"]
    
    TaskName["Task Name:<br/>{prefix}_sigmorphon_2020_task0.{lang}<br/>Example: byt5_sigmorphon_2020_task0.cat"]
    
    PathPrefix --> ExtractLang
    ExtractLang --> DataSource
    DataSource --> TaskName
    Preprocessor --> TaskName
    Features --> TaskName
    Metrics --> TaskName
    
    TaskName --> Registry["seqio.TaskRegistry"]
```

Each task is registered with:
- **Task name**: `{prefix}_sigmorphon_2020_task0.{lang}` (e.g., `byt5_sigmorphon_2020_task0.cat`)
- **Data source**: `seqio.TextLineDataSource` with file paths determined by language path prefix
- **Preprocessors**: Language-specific preprocessor + default byte-level preprocessors
- **Output features**: Either `DEFAULT_BYTE_OUTPUT_FEATURES` or `DEFAULT_MT5_OUTPUT_FEATURES`
- **Metrics**: `metrics_task0_2020` function

**Sources**: [byt5/sigmorphon.py:242-256]()

### Additional Combined Task

An additional task combining all languages is registered at [byt5/sigmorphon.py:258-267]():

```
Task name: {prefix}_sigmorphon_2020_task0.all
Data: Combined test.tsv and validation.tsv files
```

**Sources**: [byt5/sigmorphon.py:258-267]()

### Evaluation Metrics

The evaluation function `metrics_task0_2020()` at [byt5/sigmorphon.py:137-167]() computes two metrics:

#### Accuracy

Percentage of exact matches between prediction and target:

```
Accuracy = (exact_matches / total_predictions) × 100
```

#### Average Edit Distance

Mean Levenshtein distance between predictions and targets:

```
Distance = total_levenshtein_distance / total_predictions
```

#### Levenshtein Distance Computation

The distance implementation at [byt5/sigmorphon.py:140-156]() uses a 2D dynamic programming matrix:

```mermaid
graph TD
    Input["Inputs: str1, str2<br/>Character sequences"]
    InitMatrix["Initialize m[len(str2)+1][len(str1)+1]"]
    FillBorders["Fill borders:<br/>m[x][0] = x<br/>m[0][y] = y"]
    FillMatrix["Fill matrix using DP:<br/>m[x][y] = min(<br/>  m[x-1][y] + 1,<br/>  m[x][y-1] + 1,<br/>  m[x-1][y-1] + dg<br/>)<br/>where dg = 0 if match, 1 if not"]
    Result["Return: m[len(str2)][len(str1)]"]
    
    Input --> InitMatrix
    InitMatrix --> FillBorders
    FillBorders --> FillMatrix
    FillMatrix --> Result
```

**Sources**: [byt5/sigmorphon.py:137-167]()

### Mixture Registration

All Task 0 languages are combined into a mixture at [byt5/sigmorphon.py:269-273]():

```
Mixture name: {prefix}_sigmorphon_2020_task0
Tasks: All 90 language tasks with equal weight (default_rate=1.0)
```

**Sources**: [byt5/sigmorphon.py:269-273]()

---

## Common Infrastructure

### Configuration Variable

The `SIGMORPHON_DIR` variable at [byt5/sigmorphon.py:29]() must be set to the directory containing downloaded SIGMORPHON 2020 data:

```python
SIGMORPHON_DIR = None  # Must be set to data directory
```

Expected directory structure:
```
{SIGMORPHON_DIR}/
├── 2020/
│   ├── task1/
│   │   └── data/
│   │       ├── train/
│   │       ├── dev/
│   │       └── test/
│   └── task0-data/
│       ├── DEVELOPMENT-LANGUAGES/
│       ├── SURPRISE-LANGUAGES/
│       └── GOLD-TEST/
```

**Sources**: [byt5/sigmorphon.py:27-29](), [byt5/sigmorphon.py:100](), [byt5/sigmorphon.py:234]()

### Output Feature Mapping

The `FEATURE_MAP` at [byt5/sigmorphon.py:31-34]() maps model prefixes to their respective output features:

| Prefix | Output Features |
|--------|----------------|
| `byt5` | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| `mt5` | `DEFAULT_MT5_OUTPUT_FEATURES` |

This allows tasks to be registered for both ByT5 (byte-level) and mT5 (SentencePiece tokenization) models.

**Sources**: [byt5/sigmorphon.py:19-20](), [byt5/sigmorphon.py:31-34]()

### Task Naming Convention

All tasks follow a consistent naming pattern:

```
{prefix}_sigmorphon_{year}_{task}.{lang}

Examples:
- byt5_sigmorphon_2020_task1.arm
- byt5_sigmorphon_2020_task0.cat
- mt5_sigmorphon_2020_task1.fre
```

Mixtures follow:

```
{prefix}_sigmorphon_{year}_{task}

Examples:
- byt5_sigmorphon_2020_task1
- byt5_sigmorphon_2020_task0
```

**Sources**: [byt5/sigmorphon.py:104-113](), [byt5/sigmorphon.py:250-256]()

---

## Task Registration Flow

The following diagram shows the complete flow from raw data to registered tasks:

```mermaid
sequenceDiagram
    participant DataDir as SIGMORPHON_DIR
    participant Module as sigmorphon.py
    participant Preproc as Preprocessor Functions
    participant TaskReg as seqio.TaskRegistry
    participant MixReg as t5.data.MixtureRegistry
    
    Note over Module: Module Import Time
    
    Module->>DataDir: Construct file paths
    
    loop For each language in Task 1
        Module->>Preproc: get_2020_task1_preprocessor(lang)
        Preproc-->>Module: Language-specific preprocessor
        Module->>TaskReg: TaskRegistry.add()<br/>Task: {prefix}_sigmorphon_2020_task1.{lang}<br/>Source: TextLineDataSource<br/>Preprocessors: [task_preproc, DEFAULT_PREPROCESSORS]<br/>Metrics: metrics_task1_2020
    end
    
    Module->>MixReg: MixtureRegistry.add()<br/>Mixture: {prefix}_sigmorphon_2020_task1<br/>Tasks: All 15 Task 1 languages
    
    loop For each language in Task 0
        Module->>Preproc: get_2020_task0_preprocessor(lang)
        Preproc-->>Module: Language-specific preprocessor
        Module->>TaskReg: TaskRegistry.add()<br/>Task: {prefix}_sigmorphon_2020_task0.{lang}<br/>Source: TextLineDataSource<br/>Preprocessors: [task_preproc, DEFAULT_PREPROCESSORS]<br/>Metrics: metrics_task0_2020
    end
    
    Module->>TaskReg: TaskRegistry.add()<br/>Task: {prefix}_sigmorphon_2020_task0.all
    
    Module->>MixReg: MixtureRegistry.add()<br/>Mixture: {prefix}_sigmorphon_2020_task0<br/>Tasks: All 90 Task 0 languages
    
    Note over TaskReg,MixReg: Tasks and mixtures now available<br/>for training/evaluation
```

**Sources**: [byt5/sigmorphon.py:102-119](), [byt5/sigmorphon.py:242-273]()

---

## Summary

The SIGMORPHON integration provides 105 language-specific tasks across two morphological/phonological domains:

| Metric | Task 1 (G2P) | Task 0 (Morphological) |
|--------|--------------|------------------------|
| **Languages** | 15 | 90 |
| **Task Type** | Grapheme-to-Phoneme | Morphological Inflection |
| **Input Fields** | 2 (grapheme, phoneme) | 3 (lemma, inflection, features) |
| **Metrics** | WER, LER | Accuracy, Distance |
| **Mixture Name** | `{prefix}_sigmorphon_2020_task1` | `{prefix}_sigmorphon_2020_task0` |

Both tasks leverage ByT5's byte-level processing to handle character-level transformations without tokenization, making them ideal benchmarks for evaluating byte-level models on morphology-rich and phonologically diverse languages.

**Sources**: [byt5/sigmorphon.py:1-274]()

---

# Page: Task Testing and Validation

# Task Testing and Validation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks_test.py](byt5/tasks_test.py)

</details>



## Purpose and Scope

This document covers the testing infrastructure that validates the ByT5 data pipeline, ensuring all registered tasks and mixtures can be successfully instantiated and produce valid datasets. The test suite in `tasks_test.py` provides comprehensive validation of 24 individual tasks and 26 task mixtures registered in the `TaskRegistry` and `MixtureRegistry`.

For information about the task definitions themselves, see [Task Registry (tasks.py)](#3.1). For information about SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For information about the data preprocessing pipeline, see [Preprocessing and Data Flow](#3.4).

Sources: [byt5/tasks_test.py:1-112]()

## Testing Architecture

The testing system validates the entire data pipeline by ensuring that tasks can be retrieved from registries and produce iterable datasets. The test suite acts as a smoke test that catches configuration errors, missing dependencies, or malformed preprocessors before they reach production training workflows.

### System Integration

```mermaid
graph TB
    subgraph TestSuite["tasks_test.py Test Suite"]
        TasksTest["TasksTest<br/>(parameterized.TestCase)"]
        TestTask["test_task()<br/>Validates 24 tasks"]
        TestMixture["test_mixture()<br/>Validates 26 mixtures"]
    end
    
    subgraph Dependencies["Imported Modules"]
        BytT5Tasks["byt5.tasks"]
        BytT5Sigmorphon["byt5.sigmorphon"]
    end
    
    subgraph Registries["SeqIO Registry System"]
        TaskRegistry["TaskRegistry<br/>(t5.data.TaskRegistry)"]
        MixtureRegistry["MixtureRegistry<br/>(t5.data.MixtureRegistry)"]
    end
    
    subgraph TestData["Test Configuration"]
        TasksList["_TASKS<br/>24 task names"]
        MixturesList["_MIXTURES<br/>26 mixture names"]
        SeqLength["_SEQUENCE_LENGTH<br/>{inputs: 128, targets: 128}"]
    end
    
    TasksTest --> TestTask
    TasksTest --> TestMixture
    
    BytT5Tasks --> TaskRegistry
    BytT5Tasks --> MixtureRegistry
    BytT5Sigmorphon --> TaskRegistry
    
    TestTask --> TasksList
    TestTask --> SeqLength
    TestTask --> TaskRegistry
    
    TestMixture --> MixturesList
    TestMixture --> SeqLength
    TestMixture --> MixtureRegistry
```

**Diagram: Test Suite Architecture - Maps test classes to code entities and registry interactions**

Sources: [byt5/tasks_test.py:17-29](), [byt5/tasks_test.py:88-108]()

## Test Suite Structure

The test suite is implemented in the `TasksTest` class, which extends `parameterized.TestCase` to enable running identical tests across multiple task and mixture names.

### Core Test Class

The `TasksTest` class [byt5/tasks_test.py:88]() provides two parameterized test methods:

| Method | Purpose | Parameters | Tested Count |
|--------|---------|------------|--------------|
| `test_task()` | Validates individual tasks | Task name from `_TASKS` | 24 tasks |
| `test_mixture()` | Validates task mixtures | Mixture name from `_MIXTURES` | 26 mixtures |

### Test Execution Flow

```mermaid
sequenceDiagram
    participant Test as "TasksTest"
    participant Registry as "TaskRegistry<br/>or MixtureRegistry"
    participant Task as "Task/Mixture<br/>Object"
    participant Dataset as "tf.data.Dataset"
    
    rect rgb(250, 250, 250)
        Note over Test,Dataset: Test Task Flow
        Test->>Registry: TaskRegistry.get(name)
        Registry->>Task: Return task object
        Test->>Task: Determine split<br/>(train or validation)
        Test->>Task: task.get_dataset(<br/>_SEQUENCE_LENGTH, split)
        Task->>Dataset: Return tf.data.Dataset
        Test->>Dataset: Iterate first example
        Dataset->>Test: Yield data dict
        Test->>Test: Log and validate
    end
    
    rect rgb(245, 245, 245)
        Note over Test,Dataset: Test Mixture Flow
        Test->>Registry: MixtureRegistry.get(name)
        Registry->>Task: Return mixture object
        Test->>Task: mixture.get_dataset(<br/>_SEQUENCE_LENGTH, 'train')
        Task->>Dataset: Return tf.data.Dataset
        Test->>Dataset: Iterate first example
        Dataset->>Test: Yield data dict
        Test->>Test: Log and validate
    end
```

**Diagram: Test Execution Flow - Shows the sequence of operations for validating tasks and mixtures**

Sources: [byt5/tasks_test.py:90-108]()

## TaskRegistry Validation

The `test_task()` method [byt5/tasks_test.py:91-98]() validates individual tasks through the following steps:

1. **Task Retrieval**: Calls `TaskRegistry.get(name)` to retrieve the task object
2. **Split Selection**: Determines whether to use 'train' or 'validation' split based on available splits
3. **Dataset Generation**: Calls `task.get_dataset(_SEQUENCE_LENGTH, split)` with fixed sequence lengths
4. **Dataset Iteration**: Iterates the first example to ensure the dataset pipeline executes successfully

### Implementation Details

```python
# Validation logic from test_task method
task = TaskRegistry.get(name)
split = 'train' if 'train' in task.splits else 'validation'
ds = task.get_dataset(_SEQUENCE_LENGTH, split)
for d in ds:
    logging.info(d)
    break
```

The test uses `_SEQUENCE_LENGTH = {'inputs': 128, 'targets': 128}` [byt5/tasks_test.py:30]() as a standardized sequence length configuration. This ensures consistent testing across all tasks regardless of their production sequence length requirements.

### What Task Validation Checks

| Validation Aspect | What It Verifies |
|-------------------|------------------|
| Registry presence | Task is successfully registered and retrievable |
| Split availability | Task defines at least one valid split (train or validation) |
| Dataset generation | Preprocessors execute without errors |
| Data iteration | At least one example can be produced and iterated |
| Data format | Output matches expected byte-level feature format |

Sources: [byt5/tasks_test.py:91-98]()

## MixtureRegistry Validation

The `test_mixture()` method [byt5/tasks_test.py:101-107]() validates task mixtures through a similar but simpler workflow:

1. **Mixture Retrieval**: Calls `MixtureRegistry.get(name)` to retrieve the mixture object
2. **Dataset Generation**: Calls `mixture.get_dataset(_SEQUENCE_LENGTH, 'train')` with fixed 'train' split
3. **Dataset Iteration**: Iterates the first example to verify the mixture pipeline works

### Implementation Details

```python
# Validation logic from test_mixture method
mixture = MixtureRegistry.get(name)
ds = mixture.get_dataset(_SEQUENCE_LENGTH, 'train')
for d in ds:
    logging.info(d)
    break
```

### What Mixture Validation Checks

| Validation Aspect | What It Verifies |
|-------------------|------------------|
| Registry presence | Mixture is successfully registered and retrievable |
| Task composition | All component tasks are available and functional |
| Sampling rates | Mixture proportions are properly configured |
| Data iteration | Mixed dataset produces at least one example |
| Cross-task consistency | Byte-level features are consistent across component tasks |

Sources: [byt5/tasks_test.py:101-107]()

## Task Coverage

The test suite validates 24 individual tasks covering multiple NLP domains. The `_TASKS` list [byt5/tasks_test.py:32-56]() defines all tested tasks:

### Tested Tasks by Category

| Category | Task Names | Count |
|----------|------------|-------|
| **Pre-training** | `byt5_mc4.en`, `byt5_wiki.en`, `char_t5_mc4.en` | 3 |
| **SuperGLUE** | `byt5_super_glue_boolq_v102`, `byt5_super_glue_cb_v102`, `byt5_super_glue_copa_v102`, `byt5_super_glue_multirc_v102`, `byt5_super_glue_record_v102`, `byt5_super_glue_rte_v102`, `byt5_super_glue_wic_v102`, `byt5_super_glue_wsc_v102_simple_eval`, `byt5_super_glue_wsc_v102_simple_train` | 9 |
| **Translation** | `byt5_wmt15_enfr_v003`, `byt5_wmt16_enro_v003`, `byt5_wmt_t2t_ende_v003` | 3 |
| **Transliteration (ByT5)** | `byt5_dakshina_single_word_translit_indic2latin.bn`, `byt5_dakshina_word_translit_latin2indic_lang_prefix.bn` | 2 |
| **Transliteration (mT5)** | `mt5_dakshina_single_word_translit_indic2latin.bn`, `mt5_dakshina_word_translit_latin2indic_lang_prefix.bn` | 2 |
| **Morphology (ByT5)** | `byt5_sigmorphon_2020_task1.ar` | 1 |
| **Morphology (mT5)** | `mt5_sigmorphon_2020_task0.dje` | 1 |
| **QA** | `byt5_tweetqa` | 1 |
| **Summarization** | `byt5_gem_xsum` | 1 |

### Task Naming Patterns

The task names follow consistent patterns:
- **Prefix**: `byt5_` or `mt5_` indicates the model family
- **Dataset**: Identifies the source dataset (e.g., `mc4`, `super_glue`, `wmt`)
- **Language**: Specific language codes are appended where applicable (e.g., `.en`, `.ar`, `.bn`)

Sources: [byt5/tasks_test.py:32-56]()

## Mixture Coverage

The test suite validates 26 task mixtures representing different cross-lingual evaluation strategies. The `_MIXTURES` list [byt5/tasks_test.py:58-85]() defines all tested mixtures:

### Tested Mixtures by Category

| Category | Mixture Names | Count |
|----------|---------------|-------|
| **XNLI** | `byt5_xnli_zeroshot`, `byt5_xnli_translate_train` | 2 |
| **PAWS-X** | `byt5_pawsx_zeroshot`, `byt5_pawsx_translate_train` | 2 |
| **XQuAD** | `byt5_xquad_zeroshot`, `byt5_xquad_translate_train` | 2 |
| **MLQA** | `byt5_mlqa_zeroshot`, `byt5_mlqa_translate_train` | 2 |
| **TyDiQA** | `byt5_tydiqa`, `byt5_tydiqa_zeroshot`, `byt5_tydiqa_translate_train` | 3 |
| **NER** | `byt5_ner_zeroshot`, `byt5_ner_multilingual` | 2 |
| **GLUE** | `byt5_glue_v002_proportional` | 1 |
| **SuperGLUE** | `byt5_super_glue_v102_proportional` | 1 |
| **SIGMORPHON (ByT5)** | `byt5_sigmorphon_2020_task0`, `byt5_sigmorphon_2020_task1` | 2 |
| **SIGMORPHON (mT5)** | `mt5_sigmorphon_2020_task0`, `mt5_sigmorphon_2020_task1` | 2 |
| **Dakshina (ByT5)** | `byt5_dak_wrdtrnslit_ind2lat`, `byt5_dak_wrdtrnslit_lat2ind`, `byt5_dak_wrdtrnslit_lat2ind_lp` | 3 |
| **Dakshina (mT5)** | `mt5_dak_wrdtrnslit_ind2lat`, `mt5_dak_wrdtrnslit_lat2ind`, `mt5_dak_wrdtrnslit_lat2ind_lp` | 3 |
| **Summarization** | `byt5_wikilingua` | 1 |

### Cross-lingual Strategy Validation

```mermaid
graph TB
    subgraph ZeroShot["Zero-Shot Mixtures"]
        XNLIZS["byt5_xnli_zeroshot"]
        PAWSZS["byt5_pawsx_zeroshot"]
        MLQAZS["byt5_mlqa_zeroshot"]
        XQUADZS["byt5_xquad_zeroshot"]
        TYQAZS["byt5_tydiqa_zeroshot"]
        NERZS["byt5_ner_zeroshot"]
    end
    
    subgraph TransTrain["Translate-Train Mixtures"]
        XNLITT["byt5_xnli_translate_train"]
        PAWSTT["byt5_pawsx_translate_train"]
        MLQATT["byt5_mlqa_translate_train"]
        XQUADTT["byt5_xquad_translate_train"]
        TYQATT["byt5_tydiqa_translate_train"]
    end
    
    subgraph Multilingual["Multilingual Mixtures"]
        TYQA["byt5_tydiqa"]
        NERML["byt5_ner_multilingual"]
        WIKILINGUA["byt5_wikilingua"]
    end
    
    subgraph ProportionalMix["Proportional Mixtures"]
        GLUE["byt5_glue_v002_proportional"]
        SGLUE["byt5_super_glue_v102_proportional"]
    end
```

**Diagram: Mixture Organization by Cross-lingual Strategy - Maps mixture names to evaluation patterns**

Sources: [byt5/tasks_test.py:58-85]()

## Testing Methodology

### Parameterized Testing Pattern

The test suite uses `absltest.parameterized.TestCase` to enable efficient testing across multiple tasks and mixtures. Each test method receives a single parameter (the task or mixture name) and executes the same validation logic.

```python
# Parameterized test decoration pattern
@parameterized.parameters(((name,) for name in _TASKS))
def test_task(self, name):
    # Test implementation
```

This pattern ensures:
- **Isolation**: Each task/mixture is tested independently
- **Clarity**: Test failures clearly identify which task/mixture failed
- **Efficiency**: Single test implementation validates all items
- **Maintainability**: Adding new tasks requires only updating the list

Sources: [byt5/tasks_test.py:90-91](), [byt5/tasks_test.py:100-101]()

### TensorFlow Configuration

The test suite configures TensorFlow to disable v2 behavior while enabling eager execution [byt5/tasks_test.py:25-26]():

```python
tf.disable_v2_behavior()
tf.enable_eager_execution()
```

This configuration ensures compatibility with the T5/SeqIO library's dataset pipeline while enabling eager mode for easier debugging.

### Module Import Side Effects

The test suite relies on module import side effects to populate the registries:

```python
import byt5.sigmorphon  # pylint:disable=unused-import
import byt5.tasks  # pylint:disable=unused-import
```

These imports trigger the `TaskRegistry.add()` and `MixtureRegistry.add()` calls defined in the imported modules. The `pylint:disable=unused-import` comment acknowledges that the imports are used for their side effects rather than accessing module members directly.

Sources: [byt5/tasks_test.py:20-21]()

## Running Tests

### Basic Test Execution

To run the entire test suite:

```bash
python -m byt5.tasks_test
```

### Running Specific Test Cases

To run tests for a specific task:

```bash
python -m byt5.tasks_test TasksTest.test_task_byt5_xnli_zeroshot
```

To run tests for a specific mixture:

```bash
python -m byt5.tasks_test TasksTest.test_mixture_byt5_xnli_zeroshot
```

### Test Output

The test suite uses `logging.info()` to output diagnostic information:
- Task name and selected split
- First example from the generated dataset

This output helps diagnose issues when tests fail and provides visibility into the data pipeline execution.

Sources: [byt5/tasks_test.py:94-98](), [byt5/tasks_test.py:103-107]()

## Validation Failure Scenarios

### Common Failure Modes

| Failure Type | Symptom | Likely Cause |
|--------------|---------|--------------|
| **Registry KeyError** | Task/mixture name not found | Task definition not imported or typo in name |
| **Split Error** | Neither 'train' nor 'validation' available | Task splits incorrectly configured |
| **Dataset Error** | `get_dataset()` raises exception | Preprocessor error, TFDS download failure, or feature mismatch |
| **Iteration Error** | First example iteration fails | Malformed data, incorrect byte encoding, or sequence length issues |
| **Import Error** | Module import fails | Missing dependency or syntax error in task definitions |

### Debugging Failed Tests

When a test fails:

1. **Check the logged output** to see which task/mixture failed
2. **Verify registry presence** by checking if the task is defined in [byt5/tasks.py]() or [byt5/sigmorphon.py]()
3. **Inspect preprocessors** for the failed task to ensure they handle the data correctly
4. **Validate sequence lengths** by confirming the task can accommodate `{'inputs': 128, 'targets': 128}`
5. **Check TFDS availability** if the failure occurs during dataset generation

Sources: [byt5/tasks_test.py:91-107]()

## Test Suite Maintenance

### Adding New Tasks to Tests

To add a new task to the test suite:

1. Add the task name to the `_TASKS` list [byt5/tasks_test.py:32-56]()
2. Ensure the task is properly registered in [byt5/tasks.py]() or [byt5/sigmorphon.py]()
3. Run the test suite to verify the new task passes

### Adding New Mixtures to Tests

To add a new mixture to the test suite:

1. Add the mixture name to the `_MIXTURES` list [byt5/tasks_test.py:58-85]()
2. Ensure the mixture is properly registered in [byt5/tasks.py]()
3. Verify all component tasks are available
4. Run the test suite to verify the new mixture passes

### Best Practices

- **Test representative examples**: Include at least one task from each major category
- **Test both families**: Include both ByT5 and mT5 tasks where applicable
- **Test all strategies**: Include zero-shot, translate-train, and multilingual mixtures
- **Keep lists sorted**: Maintain alphabetical ordering for readability
- **Document special cases**: Add comments for tasks with unique requirements

Sources: [byt5/tasks_test.py:32-85]()

---

# Page: Preprocessing and Data Flow

# Preprocessing and Data Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document details the byte-level preprocessing pipeline that transforms raw text into training-ready batches for ByT5 models. It covers the tokenization process using `ByteVocabulary`, the role of preprocessors, output features, and the complete data flow from raw datasets to model inputs.

For information about task registration and mixtures, see [Task Registry (tasks.py)](#3.1). For evaluation strategies, see [Cross-lingual Evaluation Strategies](#3.5).

## Overview

ByT5's preprocessing pipeline is fundamentally different from traditional transformer models because it operates directly on UTF-8 bytes rather than subword tokens. This eliminates the need for a learned vocabulary and tokenizer, making the model truly language-agnostic. The preprocessing system is built around three core components:

1. **ByteVocabulary**: Converts text to UTF-8 byte sequences
2. **DEFAULT_PREPROCESSORS**: Standard preprocessing stages applied to all tasks
3. **Task-specific preprocessors**: Format data according to task requirements

Sources: [byt5/tasks.py:1-666]()

## ByteVocabulary: The Core Innovation

### What is ByteVocabulary?

`ByteVocabulary` is defined in the T5 library and converts UTF-8 text directly into byte sequences. Unlike traditional tokenizers that learn subword vocabularies from training data, `ByteVocabulary` uses a fixed vocabulary of 256 UTF-8 byte values plus 3 special tokens (PAD=0, EOS=1, UNK=2), for a total vocabulary size of 259.

```mermaid
graph LR
    subgraph "Traditional Tokenization"
        Text1["Raw Text:<br/>'Hello 世界'"]
        SPM["SentencePiece<br/>Tokenizer"]
        Tokens1["Subword Tokens:<br/>[123, 456, 789]"]
        Text1 --> SPM
        SPM --> Tokens1
    end
    
    subgraph "ByT5 ByteVocabulary"
        Text2["Raw Text:<br/>'Hello 世界'"]
        ByteConv["UTF-8 Byte<br/>Conversion"]
        Bytes["Byte Sequence:<br/>[72, 101, 108, 108, 111, 32, 228, 184, 150, 231, 149, 140]"]
        Text2 --> ByteConv
        ByteConv --> Bytes
    end
```

### Implementation in Code

The `ByteVocabulary` is instantiated in the output features definition:

[byt5/tasks.py:43-46]()
```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

This dictionary defines how both input and target sequences should be encoded. The same `ByteVocabulary` is used for both, ensuring consistency across the encoder-decoder architecture.

Sources: [byt5/tasks.py:43-46]()

## Preprocessing Pipeline Architecture

### DEFAULT_PREPROCESSORS

The standard preprocessing pipeline is defined by `DEFAULT_PREPROCESSORS`, which applies three operations in sequence:

[byt5/tasks.py:37-41]()
```python
DEFAULT_PREPROCESSORS = [
    seqio.preprocessors.tokenize,
    seqio.CacheDatasetPlaceholder(),
    seqio.preprocessors.append_eos_after_trim,
]
```

```mermaid
flowchart TD
    Input["Formatted<br/>tf.data.Dataset"]
    Tokenize["seqio.preprocessors.tokenize"]
    Cache["seqio.CacheDatasetPlaceholder()"]
    AppendEOS["seqio.preprocessors.append_eos_after_trim"]
    Output["Preprocessed<br/>Dataset"]
    
    Input --> Tokenize
    Tokenize --> Cache
    Cache --> AppendEOS
    AppendEOS --> Output
    
    Tokenize -.-> ByteVocab["Uses ByteVocabulary<br/>from output_features"]
    AppendEOS -.-> EOS["Adds EOS token (ID=1)<br/>after trimming to max length"]
```

Sources: [byt5/tasks.py:37-41]()

### Preprocessor Stages Explained

| Preprocessor | Purpose | Implementation |
|--------------|---------|----------------|
| `seqio.preprocessors.tokenize` | Converts text strings to byte sequences using the vocabulary specified in `output_features` | Uses `ByteVocabulary.encode()` on "inputs" and "targets" fields |
| `seqio.CacheDatasetPlaceholder()` | Marks the point where dataset caching should occur during training | Replaced at runtime with actual caching logic; improves training efficiency |
| `seqio.preprocessors.append_eos_after_trim` | Trims sequences to maximum length, then appends EOS token (ID=1) | Ensures all sequences end with EOS without exceeding length limits |

Sources: [byt5/tasks.py:37-41]()

## Task-Specific Preprocessors

Before applying `DEFAULT_PREPROCESSORS`, each task applies task-specific formatting. These preprocessors transform the raw dataset into a standardized format with "inputs" and "targets" fields.

### Common Task-Specific Preprocessors

```mermaid
graph TB
    subgraph "XNLI Tasks"
        XNLI_Raw["Raw XNLI Dataset<br/>{premise, hypothesis, label}"]
        ProcessMNLI["preprocessors.process_mnli"]
        ProcessXNLI["preprocessors.process_xnli"]
        XNLI_Formatted["Formatted:<br/>{inputs, targets}"]
        
        XNLI_Raw --> ProcessMNLI
        XNLI_Raw --> ProcessXNLI
        ProcessMNLI --> XNLI_Formatted
        ProcessXNLI --> XNLI_Formatted
    end
    
    subgraph "QA Tasks"
        QA_Raw["Raw QA Dataset<br/>{context, question, answers}"]
        ProcessXQuAD["preprocessors.xquad"]
        QA_Formatted["Formatted:<br/>{inputs, targets}"]
        
        QA_Raw --> ProcessXQuAD
        ProcessXQuAD --> QA_Formatted
    end
    
    subgraph "NER Tasks"
        NER_Raw["Raw WikiAnn Dataset<br/>{tokens, ner_tags}"]
        ProcessWikiAnn["preprocessors.wikiann"]
        NER_Formatted["Formatted:<br/>{inputs, targets}"]
        
        NER_Raw --> ProcessWikiAnn
        ProcessWikiAnn --> NER_Formatted
    end
    
    subgraph "Translation Tasks"
        WMT_Raw["Raw WMT Dataset<br/>{source_lang, target_lang}"]
        ProcessTranslate["t5.data.preprocessors.translate"]
        WMT_Formatted["Formatted:<br/>{inputs, targets}"]
        
        WMT_Raw --> ProcessTranslate
        ProcessTranslate --> WMT_Formatted
    end
```

Sources: [byt5/tasks.py:95-666]()

### Task Preprocessor Examples

| Task | Preprocessor Function | Input Format | Output Format |
|------|----------------------|--------------|---------------|
| XNLI | `preprocessors.process_xnli` | `{premise, hypothesis, label}` | `inputs: "xnli: premise: <text> hypothesis: <text>"` |
| PAWS-X | `t5.data.preprocessors.glue` | `{sentence1, sentence2, label}` | `inputs: "paws sentence1: <text> sentence2: <text>"` |
| TyDiQA/XQuAD | `preprocessors.xquad` | `{context, question, answers}` | `inputs: "question: <q> context: <c>"` |
| WikiAnn NER | `preprocessors.wikiann` | `{tokens, ner_tags}` | `inputs: "<sentence>"`, `targets: "<tagged>"` |
| WMT Translation | `t5.data.preprocessors.translate` | `{source, target}` | `inputs: "translate <lang1> to <lang2>: <text>"` |

Sources: [byt5/tasks.py:95-666]()

## Complete Task Preprocessing Examples

### Example 1: XNLI Zero-Shot Task

The XNLI training task demonstrates a complete preprocessing pipeline:

[byt5/tasks.py:95-103]()
```python
seqio.TaskRegistry.add(
    "byt5_xnli_train",
    source=seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0", splits=["train"]),
    preprocessors=[
        preprocessors.process_mnli,  # Task-specific formatting
        *DEFAULT_PREPROCESSORS,       # Standard byte-level processing
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy])
```

```mermaid
sequenceDiagram
    participant TFDS as TensorFlow Datasets
    participant TaskPrep as preprocessors.process_mnli
    participant Tokenize as seqio.preprocessors.tokenize
    participant Cache as CacheDatasetPlaceholder
    participant EOS as append_eos_after_trim
    participant Output as Training Dataset
    
    TFDS->>TaskPrep: {premise, hypothesis, label}
    TaskPrep->>Tokenize: {inputs: "mnli premise: ... hypothesis: ...", targets: "entailment"}
    Tokenize->>Cache: {inputs: [72,101,...], targets: [101,110,...]}
    Note over Tokenize: ByteVocabulary.encode()
    Cache->>EOS: Cached byte sequences
    EOS->>Output: {inputs: [...,1], targets: [...,1]}
    Note over EOS: Appended EOS token
```

Sources: [byt5/tasks.py:95-103]()

### Example 2: mC4 Pre-training Task

The mC4 task includes additional preprocessing for span corruption:

[byt5/tasks.py:57-80]()
```python
seqio.TaskRegistry.add(
    "byt5_mc4.{}".format(lang.replace("-", "_")),
    source=seqio.TfdsDataSource(
        tfds_name="c4/multilingual:3.0.1",
        splits={"train": lang, "validation": f"{lang}-validation"}),
    preprocessors=[
        functools.partial(
            t5.data.preprocessors.rekey,
            key_map={"inputs": None, "targets": "text"}),
        seqio.preprocessors.tokenize,
        seqio.CacheDatasetPlaceholder(),
        functools.partial(t5.data.preprocessors.span_corruption,
                          mean_noise_span_length=MEAN_NOISE_SPAN_LENGTH),
        seqio.preprocessors.append_eos_after_trim,
    ],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[])
```

```mermaid
flowchart TD
    Source["TFDS Source<br/>mC4 Text"]
    Rekey["t5.data.preprocessors.rekey<br/>targets = text field"]
    Tokenize["seqio.preprocessors.tokenize<br/>ByteVocabulary"]
    Cache["CacheDatasetPlaceholder"]
    SpanCorrupt["t5.data.preprocessors.span_corruption<br/>mean_noise_span_length=20"]
    AppendEOS["append_eos_after_trim"]
    Output["Pre-training Dataset"]
    
    Source --> Rekey
    Rekey --> Tokenize
    Tokenize --> Cache
    Cache --> SpanCorrupt
    SpanCorrupt --> AppendEOS
    AppendEOS --> Output
    
    SpanCorrupt -.-> Note["Creates inputs by masking spans<br/>Creates targets with original spans"]
```

Key difference: mC4 uses `span_corruption` to create self-supervised training pairs by masking random spans of the text.

Sources: [byt5/tasks.py:57-80](), [byt5/tasks.py:32]()

### Example 3: SIGMORPHON G2P Task

SIGMORPHON tasks use TSV preprocessing:

[byt5/sigmorphon.py:104-113]()
```python
seqio.TaskRegistry.add(
    f'{prefix}_sigmorphon_{year}_{task}.{lang}',
    source=seqio.TextLineDataSource(
        split_to_filepattern={
            'train': f'{data_dir}/train/{lang}_train.tsv',
            'validation': f'{data_dir}/dev/{lang}_dev.tsv',
            'test': f'{data_dir}/test/{lang}_test.tsv'}),
    preprocessors=get_2020_task1_preprocessor(lang) + DEFAULT_PREPROCESSORS,
    output_features=output_features,
    metric_fns=[metrics_task1_2020])
```

The task-specific preprocessor formats TSV data:

[byt5/sigmorphon.py:42-49]()
```python
def get_2020_task1_preprocessor(language):
  return [
      functools.partial(
          preprocessors.preprocess_tsv,
          inputs_format=f' {language} ' + '{0}',
          targets_format='{1}',
          num_fields=2),
  ]
```

Sources: [byt5/sigmorphon.py:42-49](), [byt5/sigmorphon.py:104-113]()

## Output Features and Feature Maps

### DEFAULT_BYTE_OUTPUT_FEATURES

The output features dictionary specifies how inputs and targets should be encoded:

[byt5/tasks.py:43-46]()
```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

Each `t5.data.Feature` object wraps a vocabulary and provides encoding/decoding functionality. The `ByteVocabulary()` handles:
- **Encoding**: Text → UTF-8 bytes → Integer IDs (3-258, with 0=PAD, 1=EOS, 2=UNK)
- **Decoding**: Integer IDs → UTF-8 bytes → Text

Sources: [byt5/tasks.py:43-46]()

### FEATURE_MAP: Supporting Multiple Model Types

The codebase supports both ByT5 (byte-level) and mT5 (token-level) models through a feature map:

[byt5/tasks.py:48-51]()
```python
FEATURE_MAP = {
    "byt5": DEFAULT_BYTE_OUTPUT_FEATURES,
    "mt5": DEFAULT_MT5_OUTPUT_FEATURES,
}
```

This enables dual task registration. For example, WikiLingua tasks are registered for both models:

[byt5/tasks.py:448-462]()
```python
for model, features in FEATURE_MAP.items():
  for lang in WIKILINGUA_LANGS:
    seqio.TaskRegistry.add(
        "{model}_wikilingua.{lang}".format(model=model, lang=lang),
        source=seqio.TfdsDataSource(...),
        preprocessors=[...],
        output_features=features,  # Uses appropriate vocabulary
        metric_fns=[metrics.rouge])
```

This creates tasks like `byt5_wikilingua.es` (byte-level) and `mt5_wikilingua.es` (token-level).

Sources: [byt5/tasks.py:48-51](), [byt5/tasks.py:448-462]()

## Complete Data Flow Diagram

```mermaid
flowchart TB
    subgraph "Data Sources"
        TFDS["TensorFlow Datasets<br/>(TFDS)"]
        TextLine["Text Line Files<br/>(TSV, TXT)"]
        Function["Function-based<br/>Data Sources"]
    end
    
    subgraph "Source Layer"
        TfdsSource["seqio.TfdsDataSource"]
        TextLineSource["seqio.TextLineDataSource"]
        FunctionSource["seqio.FunctionDataSource"]
    end
    
    subgraph "Task-Specific Preprocessing"
        ProcessXNLI["preprocessors.process_xnli"]
        ProcessXQuAD["preprocessors.xquad"]
        ProcessWikiAnn["preprocessors.wikiann"]
        ProcessTranslate["t5.data.preprocessors.translate"]
        PreprocessTSV["preprocessors.preprocess_tsv"]
        Rekey["t5.data.preprocessors.rekey"]
    end
    
    subgraph "DEFAULT_PREPROCESSORS Pipeline"
        Tokenize["seqio.preprocessors.tokenize<br/>(applies ByteVocabulary)"]
        Cache["seqio.CacheDatasetPlaceholder()"]
        AppendEOS["seqio.preprocessors.append_eos_after_trim"]
    end
    
    subgraph "Output Configuration"
        OutputFeatures["DEFAULT_BYTE_OUTPUT_FEATURES<br/>{inputs: ByteVocabulary,<br/>targets: ByteVocabulary}"]
    end
    
    subgraph "Task Registry"
        TaskReg["seqio.TaskRegistry.add<br/>(source, preprocessors,<br/>output_features, metric_fns)"]
    end
    
    subgraph "Training Pipeline"
        Dataset["tf.data.Dataset<br/>(batched byte sequences)"]
        Model["ByT5 Model<br/>(Encoder-Decoder)"]
    end
    
    TFDS --> TfdsSource
    TextLine --> TextLineSource
    Function --> FunctionSource
    
    TfdsSource --> ProcessXNLI
    TfdsSource --> ProcessXQuAD
    TfdsSource --> ProcessWikiAnn
    TfdsSource --> ProcessTranslate
    TextLineSource --> PreprocessTSV
    TfdsSource --> Rekey
    
    ProcessXNLI --> Tokenize
    ProcessXQuAD --> Tokenize
    ProcessWikiAnn --> Tokenize
    ProcessTranslate --> Tokenize
    PreprocessTSV --> Tokenize
    Rekey --> Tokenize
    
    Tokenize --> Cache
    Cache --> AppendEOS
    
    AppendEOS --> TaskReg
    OutputFeatures -.->|"defines vocabulary"| Tokenize
    OutputFeatures --> TaskReg
    
    TaskReg --> Dataset
    Dataset --> Model
```

Sources: [byt5/tasks.py:37-666](), [byt5/sigmorphon.py:1-274]()

## Sequence Length Handling

### Trimming and EOS Appending

The `append_eos_after_trim` preprocessor ensures sequences fit within maximum length constraints while preserving the EOS token:

1. **Trim**: Sequences are trimmed to `max_length - 1` to leave room for EOS
2. **Append EOS**: The EOS token (ID=1) is appended to the trimmed sequence

This guarantees that:
- No sequence exceeds the maximum length defined in the task configuration
- All sequences have a proper termination token for the model
- The trimming happens before EOS appending, not after

For information about how maximum lengths are determined, see [Sequence Length Configurations](#5.3).

Sources: [byt5/tasks.py:37-41]()

## Integration with Task Registration

### Task Registration Pattern

Every task follows a consistent registration pattern that integrates preprocessing:

```mermaid
classDiagram
    class TaskRegistration {
        +task_name: str
        +source: DataSource
        +preprocessors: List[Callable]
        +output_features: Dict
        +metric_fns: List[Callable]
        +postprocess_fn: Callable
    }
    
    class DataSource {
        <<interface>>
        +splits: Dict[str, str]
        +get_dataset(split)
    }
    
    class Preprocessors {
        +task_specific()
        +DEFAULT_PREPROCESSORS
    }
    
    class OutputFeatures {
        +inputs: Feature(ByteVocabulary)
        +targets: Feature(ByteVocabulary)
    }
    
    TaskRegistration --> DataSource
    TaskRegistration --> Preprocessors
    TaskRegistration --> OutputFeatures
    
    Preprocessors --> "1..*" Preprocessor
    OutputFeatures --> "2" Feature
    Feature --> "1" ByteVocabulary
```

### Concrete Example: TyDiQA Task

[byt5/tasks.py:246-256]()
```python
seqio.TaskRegistry.add(
    "byt5_tydiqa_train_dev",
    source=seqio.TfdsDataSource(
        tfds_name="tydi_qa/goldp:2.1.0", 
        splits=["train", "validation"]),
    preprocessors=[
        preprocessors.xquad,          # Task-specific: format QA data
        *DEFAULT_PREPROCESSORS,       # Standard: tokenize, cache, append_eos
    ],
    postprocess_fn=t5.data.postprocessors.qa,
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.squad])
```

**Registration components:**
- **source**: Where the data comes from (TFDS dataset)
- **preprocessors**: List of functions applied in order
- **output_features**: Vocabulary specification for encoding
- **postprocess_fn**: Post-processes model outputs (e.g., extracts answer spans)
- **metric_fns**: Evaluation metrics (e.g., SQuAD F1)

Sources: [byt5/tasks.py:246-256]()

## Byte-Level Considerations

### Why Byte-Level Preprocessing Matters

Operating on bytes instead of tokens has several implications for preprocessing:

| Aspect | Token-Based (mT5) | Byte-Based (ByT5) |
|--------|-------------------|-------------------|
| **Vocabulary Size** | 250,000+ | 259 (256 bytes + 3 special) |
| **Sequence Length** | Shorter (50-512 tokens) | Longer (300-2048 bytes) |
| **OOV Handling** | Unknown token fallback | No OOV possible |
| **Language Support** | Requires language-specific vocab | Universal (all UTF-8) |
| **Preprocessing** | Tokenization required | Direct byte conversion |

### Sequence Length Implications

Because byte sequences are longer than token sequences for the same text, ByT5 requires careful sequence length configuration:

- **English text**: ~1.2 bytes per character on average
- **Chinese text**: ~3 bytes per character (UTF-8 encoding)
- **Example**: "Hello" → 5 characters → 5 bytes, but "你好" → 2 characters → 6 bytes

This is why ByT5 typically uses longer sequence lengths than token-based models. For details on how these lengths are determined, see [Sequence Length Analysis Utilities](#5.1).

Sources: [byt5/tasks.py:43-46]()

## Caching Strategy

### CacheDatasetPlaceholder

The `seqio.CacheDatasetPlaceholder()` in `DEFAULT_PREPROCESSORS` marks where dataset caching should occur:

[byt5/tasks.py:37-41]()
```python
DEFAULT_PREPROCESSORS = [
    seqio.preprocessors.tokenize,
    seqio.CacheDatasetPlaceholder(),  # Cache point
    seqio.preprocessors.append_eos_after_trim,
]
```

**Purpose**: Tokenization is the most expensive operation (converting text to bytes), so caching after tokenization avoids recomputing it for every epoch.

**Placement logic**:
- **Before cache**: Task-specific formatting and tokenization
- **After cache**: Lightweight operations like EOS appending

This optimization significantly speeds up training by avoiding redundant UTF-8 byte conversions.

Sources: [byt5/tasks.py:37-41]()

## Summary: Key Preprocessing Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `DEFAULT_PREPROCESSORS` | [byt5/tasks.py:37-41]() | Standard preprocessing pipeline for all tasks |
| `DEFAULT_BYTE_OUTPUT_FEATURES` | [byt5/tasks.py:43-46]() | Defines ByteVocabulary for inputs and targets |
| `FEATURE_MAP` | [byt5/tasks.py:48-51]() | Maps model types to appropriate vocabularies |
| `ByteVocabulary` | `t5.data.ByteVocabulary` | Converts text ↔ UTF-8 bytes ↔ integer IDs |
| Task-specific preprocessors | [byt5/tasks.py:95-666]() | Format data for specific tasks (XNLI, QA, NER, etc.) |
| `seqio.preprocessors.tokenize` | SeqIO library | Applies vocabulary encoding to text fields |
| `seqio.preprocessors.append_eos_after_trim` | SeqIO library | Trims sequences and adds EOS token |

Sources: [byt5/tasks.py:37-666]()

---

# Page: Cross-lingual Evaluation Strategies

# Cross-lingual Evaluation Strategies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document explains the three primary cross-lingual evaluation strategies implemented in the ByT5 data pipeline for assessing multilingual model capabilities. These strategies—zero-shot transfer, translate-train, and multilingual training—determine how models are trained and evaluated across languages.

For details on how tasks are registered and composed, see [Task Registry (tasks.py)](#3.1). For information on the preprocessing pipeline, see [Preprocessing and Data Flow](#3.4).

---

## Overview of Evaluation Strategies

The ByT5 repository implements three distinct cross-lingual evaluation patterns, each serving different research objectives and practical constraints:

| Strategy | Training Data | Evaluation Data | Use Case |
|----------|--------------|-----------------|----------|
| **Zero-shot** | English only | All target languages | Measure pure cross-lingual transfer without target language training data |
| **Translate-train** | English + machine-translated data | All target languages | Leverage machine translation to augment training with synthetic multilingual examples |
| **Multilingual** | All languages | All target languages | Maximum training signal from all available languages |

---

## Strategy 1: Zero-shot Transfer

### Concept

Zero-shot transfer trains models exclusively on English data, then evaluates on multiple target languages without any training examples in those languages. This measures the model's ability to transfer linguistic understanding across languages.

### Implementation Pattern

**Diagram: Zero-shot Task Composition**

```mermaid
graph TB
    subgraph "Training Tasks"
        EnTrain["English Training Task<br/>e.g., byt5_xnli_train<br/>or byt5_squad_train_dev"]
    end
    
    subgraph "Evaluation Tasks"
        LangEval1["Language 1 Evaluation<br/>e.g., byt5_xnli_dev_test.ar"]
        LangEval2["Language 2 Evaluation<br/>e.g., byt5_xnli_dev_test.de"]
        LangEvalN["Language N Evaluation<br/>e.g., byt5_xnli_dev_test.zh"]
        AllLangs["All Languages Evaluation<br/>e.g., byt5_xnli_dev_test.all_langs"]
    end
    
    subgraph "Mixture Registry"
        ZeroshotMix["Zero-shot Mixture<br/>e.g., byt5_xnli_zeroshot<br/>seqio.MixtureRegistry.add()"]
    end
    
    EnTrain --> ZeroshotMix
    LangEval1 --> ZeroshotMix
    LangEval2 --> ZeroshotMix
    LangEvalN --> ZeroshotMix
    AllLangs --> ZeroshotMix
```

Sources: [byt5/tasks.py:86-149]()

### Examples from Code

#### XNLI Zero-shot

```python
# Training: English MNLI only
seqio.TaskRegistry.add(
    "byt5_xnli_train",
    source=seqio.TfdsDataSource(tfds_name="multi_nli:1.1.0", splits=["train"]),
    preprocessors=[preprocessors.process_mnli, *DEFAULT_PREPROCESSORS],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy])

# Evaluation: Each target language
for lang in XNLI_LANGS:  # ["ar", "bg", "de", "el", "en", "es", ...]
    seqio.TaskRegistry.add(
        "byt5_xnli_dev_test.{}".format(lang),
        source=seqio.TfdsDataSource(tfds_name="xnli:1.1.0", splits=["validation", "test"]),
        preprocessors=[
            functools.partial(preprocessors.process_xnli, target_languages=[lang]),
            *DEFAULT_PREPROCESSORS],
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[metrics.accuracy])

# Mixture composition
xnli_zeroshot = (["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] +
                 ["byt5_xnli_dev_test.{}".format(lang) for lang in XNLI_LANGS])
seqio.MixtureRegistry.add("byt5_xnli_zeroshot", xnli_zeroshot, default_rate=1.0)
```

Sources: [byt5/tasks.py:95-142]()

#### TyDiQA Zero-shot

```python
# Training: English TyDiQA data only
seqio.TaskRegistry.add(
    "byt5_tydiqa_train.en",
    source=seqio.TfdsDataSource(tfds_name="tydi_qa/goldp:2.1.0", splits=["train"]),
    preprocessors=[
        preprocessors.xquad,
        functools.partial(preprocessors.filter_tydiqa_by_language, lang="english"),
        *DEFAULT_PREPROCESSORS],
    postprocess_fn=t5.data.postprocessors.qa,
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.squad])

# Mixture with multilingual evaluation
tydiqa_zeroshot = (["byt5_tydiqa_train.en"] +
                   ["byt5_tydiqa_dev.{}".format(lang) for lang in TYDIQA_LANGS])
seqio.MixtureRegistry.add("byt5_tydiqa_zeroshot", tydiqa_zeroshot, default_rate=1.0)
```

Sources: [byt5/tasks.py:281-299]()

#### XQuAD and MLQA Zero-shot

Both use English SQuAD for training with multilingual evaluation:

```python
# Training on English SQuAD
seqio.TaskRegistry.add(
    "byt5_squad_train_dev",
    source=seqio.TfdsDataSource(tfds_name="squad/v1.1:3.0.0", splits=["train", "validation"]),
    preprocessors=[preprocessors.xquad, *DEFAULT_PREPROCESSORS],
    postprocess_fn=t5.data.postprocessors.qa,
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.squad])

# XQuAD zero-shot mixture
xquad_zeroshot = (["byt5_squad_train_dev", "byt5_xquad_test.all_langs"] + xquad_test)
seqio.MixtureRegistry.add("byt5_xquad_zeroshot", xquad_zeroshot, default_rate=1.0)

# MLQA zero-shot mixture
mlqa_zeroshot = ["byt5_squad_train_dev"] + mlqa_dev_test
seqio.MixtureRegistry.add("byt5_mlqa_zeroshot", mlqa_zeroshot, default_rate=1.0)
```

Sources: [byt5/tasks.py:329-425]()

#### WikiAnn NER Zero-shot

```python
# Zero-shot: English training only
seqio.MixtureRegistry.add(
    "byt5_ner_zeroshot", 
    ["byt5_ner_train.{}".format("en")] +
    ["byt5_ner_eval.{}".format(lang) for lang in NER_LANGS],  # 40 languages
    default_rate=1.0)
```

Sources: [byt5/tasks.py:636-639]()

---

## Strategy 2: Translate-train

### Concept

Translate-train augments English training data with machine-translated versions in target languages. This provides the model with synthetic examples in multiple languages while still maintaining high-quality English source data.

### Implementation Pattern

**Diagram: Translate-train Task Composition**

```mermaid
graph TB
    subgraph "Training Tasks"
        EnTrain["English Training Task<br/>e.g., byt5_xnli_train"]
        TransTrain1["Translated Training L1<br/>e.g., byt5_xnli_translate_train.ar"]
        TransTrain2["Translated Training L2<br/>e.g., byt5_xnli_translate_train.de"]
        TransTrainN["Translated Training LN<br/>e.g., byt5_xnli_translate_train.zh"]
    end
    
    subgraph "Evaluation Tasks"
        LangEval1["Language 1 Evaluation"]
        LangEval2["Language 2 Evaluation"]
        LangEvalN["Language N Evaluation"]
        AllLangs["All Languages Evaluation"]
    end
    
    subgraph "Mixture Registry"
        TransMix["Translate-train Mixture<br/>e.g., byt5_xnli_translate_train<br/>seqio.MixtureRegistry.add()"]
    end
    
    EnTrain --> TransMix
    TransTrain1 --> TransMix
    TransTrain2 --> TransMix
    TransTrainN --> TransMix
    LangEval1 --> TransMix
    LangEval2 --> TransMix
    LangEvalN --> TransMix
    AllLangs --> TransMix
```

Sources: [byt5/tasks.py:143-149]()

### Machine Translation Sources

The codebase uses two primary sources of machine-translated data:

| Dataset | Translation Source | TFDS Name | Languages |
|---------|-------------------|-----------|-----------|
| XNLI | XTREME paper | `xtreme_xnli:1.1.0` | 14 non-English |
| PAWS-X (XTREME) | XTREME paper | `xtreme_pawsx/{lang}:1.0.0` | 6 non-English |
| PAWS-X (Original) | PAWS-X paper | `paws_x_wiki/{lang}:1.0.0` | All languages |
| TyDiQA | Built-in dataset | `tydi_qa/goldp:2.1.0` (translate-train split) | 8 non-English |
| XQuAD | Built-in dataset | `xquad/{lang}:3.0.0` (translate-train/dev splits) | Multiple |

### Examples from Code

#### XNLI Translate-train

```python
# Translated training data for each non-English language
for lang in XNLI_LANGS:
    if lang == "en":
        continue
    seqio.TaskRegistry.add(
        "byt5_xnli_translate_train.{}".format(lang),
        source=seqio.TfdsDataSource(tfds_name="xtreme_xnli:1.1.0", splits=["train"]),
        preprocessors=[
            functools.partial(preprocessors.process_xnli, target_languages=[lang]),
            *DEFAULT_PREPROCESSORS],
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[metrics.accuracy])

# Mixture includes English + translated + evaluation
xnli_translate_train = xnli_zeroshot + [
    "byt5_xnli_translate_train.{}".format(lang)
    for lang in XNLI_LANGS if lang != "en"]
seqio.MixtureRegistry.add("byt5_xnli_translate_train", xnli_translate_train, default_rate=1.0)
```

Sources: [byt5/tasks.py:118-149]()

#### PAWS-X Translate-train (Two Variants)

The codebase provides two translate-train variants for PAWS-X:

```python
# Variant 1: XTREME translations
for lang in utils.PAWSX_LANGS:
    if lang != "en":
        seqio.TaskRegistry.add(
            "byt5_pawsx_translate_train.{}".format(lang),
            source=seqio.TfdsDataSource(
                tfds_name="xtreme_pawsx/{}:1.0.0".format(lang), splits=["train"]),
            preprocessors=text_preprocessor + DEFAULT_PREPROCESSORS,
            output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
            postprocess_fn=postprocess_fn,
            metric_fns=[metrics.accuracy])

# Variant 2: Original PAWS-X paper translations
seqio.TaskRegistry.add(
    "byt5_pawsx_translate_train_original.{}".format(lang),
    source=seqio.TfdsDataSource(
        tfds_name="paws_x_wiki/{}:1.0.0".format(lang), splits=["train"]),
    preprocessors=text_preprocessor + DEFAULT_PREPROCESSORS,
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    postprocess_fn=postprocess_fn,
    metric_fns=[metrics.accuracy])
```

Sources: [byt5/tasks.py:186-239]()

#### TyDiQA Translate-train

```python
# Translated training data for each non-English language
for lang in TYDIQA_LANGS:
    if lang == "en":
        continue
    seqio.TaskRegistry.add(
        "byt5_tydiqa_translate_train.{}".format(lang),
        source=seqio.TfdsDataSource(
            tfds_name="tydi_qa/goldp:2.1.0",
            splits={"train": "translate-train-{}".format(lang)}),
        preprocessors=[preprocessors.xquad, *DEFAULT_PREPROCESSORS],
        postprocess_fn=t5.data.postprocessors.qa,
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[metrics.squad])

# Mixture composition
tydiqa_translate_train = (
    ["byt5_tydiqa_train.en"]
    + [f"byt5_tydiqa_translate_train.{lang}" for lang in TYDIQA_LANGS if lang != "en"]
    + [f"byt5_tydiqa_dev.{lang}" for lang in TYDIQA_LANGS])
seqio.MixtureRegistry.add("byt5_tydiqa_translate_train", tydiqa_translate_train, default_rate=1.0)
```

Sources: [byt5/tasks.py:303-326]()

#### XQuAD and MLQA Translate-train

Both use XQuAD's translated SQuAD data:

```python
# XQuAD provides translate-train and translate-dev splits
for lang in utils.XQUAD_LANGS_TRAIN_DEV:
    seqio.TaskRegistry.add(
        "byt5_xquad_translate_train_dev.{}".format(lang),
        source=seqio.TfdsDataSource(
            tfds_name="xquad/{}:3.0.0".format(lang),
            splits={"train": "translate-train", "validation": "translate-dev"}),
        preprocessors=[preprocessors.xquad, *DEFAULT_PREPROCESSORS],
        postprocess_fn=t5.data.postprocessors.qa,
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[metrics.squad])

# XQuAD translate-train includes English SQuAD
xquad_translate_train = [
    "byt5_xquad_translate_train_dev.{}".format(lang)
    for lang in utils.XQUAD_LANGS_TRAIN_DEV
] + ["byt5_squad_train_dev"] + ["byt5_xquad_test.all_langs"] + xquad_test

# MLQA uses same XQuAD translated data (excluding English)
mlqa_translate_train = [
    "byt5_xquad_translate_train_dev.{}".format(lang)
    for lang in MLQA_LANGS if lang != "en"
] + ["byt5_squad_train_dev"] + mlqa_dev_test
```

Sources: [byt5/tasks.py:342-435]()

---

## Strategy 3: Multilingual Training

### Concept

Multilingual training uses all available training data across all languages. This maximizes the training signal but requires native training data in each target language.

### Implementation Pattern

**Diagram: Multilingual Task Composition**

```mermaid
graph TB
    subgraph "Training Tasks"
        Train1["Language 1 Training<br/>e.g., byt5_ner_train.ar"]
        Train2["Language 2 Training<br/>e.g., byt5_ner_train.de"]
        TrainN["Language N Training<br/>e.g., byt5_ner_train.zh"]
    end
    
    subgraph "Evaluation Tasks"
        Eval1["Language 1 Evaluation<br/>e.g., byt5_ner_eval.ar"]
        Eval2["Language 2 Evaluation<br/>e.g., byt5_ner_eval.de"]
        EvalN["Language N Evaluation<br/>e.g., byt5_ner_eval.zh"]
    end
    
    subgraph "Mixture Registry"
        MultiMix["Multilingual Mixture<br/>e.g., byt5_ner_multilingual<br/>seqio.MixtureRegistry.add()"]
    end
    
    Train1 --> MultiMix
    Train2 --> MultiMix
    TrainN --> MultiMix
    Eval1 --> MultiMix
    Eval2 --> MultiMix
    EvalN --> MultiMix
```

Sources: [byt5/tasks.py:641-646]()

### Examples from Code

#### TyDiQA Multilingual

```python
# Training on all languages together
seqio.TaskRegistry.add(
    "byt5_tydiqa_train_dev",
    source=seqio.TfdsDataSource(
        tfds_name="tydi_qa/goldp:2.1.0", splits=["train", "validation"]),
    preprocessors=[preprocessors.xquad, *DEFAULT_PREPROCESSORS],
    postprocess_fn=t5.data.postprocessors.qa,
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.squad])

# Mixture includes training and per-language evaluation
tydiqa = (["byt5_tydiqa_train_dev"] +
          ["byt5_tydiqa_dev.{}".format(lang) for lang in TYDIQA_LANGS])
seqio.MixtureRegistry.add("byt5_tydiqa", tydiqa, default_rate=1.0)
```

Sources: [byt5/tasks.py:246-274]()

#### WikiAnn NER Multilingual

```python
# Training task for each language
for lang in NER_LANGS:  # 40 languages
    seqio.TaskRegistry.add(
        "byt5_ner_train.{}".format(lang),
        source=seqio.TfdsDataSource(
            tfds_name="wikiann/{}:1.0.0".format(lang), splits=["train"]),
        preprocessors=[preprocessors.wikiann, *DEFAULT_PREPROCESSORS],
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[mt5_metrics.span_f1])
    
    # Evaluation task for each language
    seqio.TaskRegistry.add(
        "byt5_ner_eval.{}".format(lang),
        source=seqio.TfdsDataSource(
            tfds_name="wikiann/{}:1.0.0".format(lang), splits=["validation", "test"]),
        preprocessors=[preprocessors.wikiann, *DEFAULT_PREPROCESSORS],
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[mt5_metrics.span_f1])

# Multilingual mixture: train and eval on all 40 languages
seqio.MixtureRegistry.add(
    "byt5_ner_multilingual",
    ["byt5_ner_train.{}".format(lang) for lang in NER_LANGS] +
    ["byt5_ner_eval.{}".format(lang) for lang in NER_LANGS],
    default_rate=1.0)
```

Sources: [byt5/tasks.py:611-646]()

---

## Cross-lingual Strategy Summary by Task

**Diagram: Strategy Coverage Across Tasks**

```mermaid
graph LR
    subgraph "Tasks"
        XNLI["XNLI<br/>15 languages"]
        PAWSX["PAWS-X<br/>7 languages"]
        TyDiQA["TyDiQA<br/>9 languages"]
        XQuAD["XQuAD<br/>11 languages"]
        MLQA["MLQA<br/>7 languages"]
        NER["WikiAnn NER<br/>40 languages"]
    end
    
    subgraph "Strategies"
        ZS["Zero-shot"]
        TT["Translate-train"]
        ML["Multilingual"]
    end
    
    XNLI --> ZS
    XNLI --> TT
    
    PAWSX --> ZS
    PAWSX --> TT
    
    TyDiQA --> ZS
    TyDiQA --> TT
    TyDiQA --> ML
    
    XQuAD --> ZS
    XQuAD --> TT
    
    MLQA --> ZS
    MLQA --> TT
    
    NER --> ZS
    NER --> ML
```

Sources: [byt5/tasks.py:86-646]()

### Strategy Availability Table

| Task | Languages | Zero-shot | Translate-train | Multilingual |
|------|-----------|-----------|-----------------|--------------|
| **XNLI** | 15 | `byt5_xnli_zeroshot` | `byt5_xnli_translate_train` | ❌ |
| **PAWS-X** | 7 | `byt5_pawsx_zeroshot` | `byt5_pawsx_translate_train` | ❌ |
| **TyDiQA** | 9 | `byt5_tydiqa_zeroshot` | `byt5_tydiqa_translate_train` | `byt5_tydiqa` |
| **XQuAD** | 11 | `byt5_xquad_zeroshot` | `byt5_xquad_translate_train` | ❌ |
| **MLQA** | 7 | `byt5_mlqa_zeroshot` | `byt5_mlqa_translate_train` | ❌ |
| **WikiAnn NER** | 40 | `byt5_ner_zeroshot` | ❌ | `byt5_ner_multilingual` |

---

## Language Coverage

**Language Distribution Across Strategies**

```mermaid
graph TB
    subgraph "XNLI_LANGS[15 Languages]"
        XNLIList["ar, bg, de, el, en, es,<br/>fr, hi, ru, sw, th, tr,<br/>ur, vi, zh"]
    end
    
    subgraph "TYDIQA_LANGS[9 Languages]"
        TyDiList["ar, bn, en, fi, id,<br/>ko, ru, sw, te"]
    end
    
    subgraph "MLQA_LANGS[7 Languages]"
        MLQAList["ar, de, en, es,<br/>hi, vi, zh"]
    end
    
    subgraph "NER_LANGS[40 Languages]"
        NERList["af, ar, bg, bn, de, el, en, es,<br/>et, eu, fa, fi, fr, he, hi, hu,<br/>id, it, ja, jv, ka, kk, ko, ml,<br/>mr, ms, my, nl, pt, ru, sw, ta,<br/>te, th, tl, tr, ur, vi, yo, zh"]
    end
```

Sources: [byt5/tasks.py:90-609]()

### Language Constants Defined in Code

```python
# XNLI covers 15 languages
XNLI_LANGS = [
    "ar", "bg", "de", "el", "en", "es", "fr", "hi", "ru", "sw", "th", "tr",
    "ur", "vi", "zh"
]

# TyDiQA covers 9 languages
TYDIQA_LANGS = ["ar", "bn", "en", "fi", "id", "ko", "ru", "sw", "te"]

# MLQA covers 7 languages
MLQA_LANGS = ["ar", "de", "en", "es", "hi", "vi", "zh"]

# WikiAnn NER covers 40 languages
NER_LANGS = [
    "af", "ar", "bg", "bn", "de", "el", "en", "es", "et", "eu", "fa", "fi",
    "fr", "he", "hi", "hu", "id", "it", "ja", "jv", "ka", "kk", "ko", "ml",
    "mr", "ms", "my", "nl", "pt", "ru", "sw", "ta", "te", "th", "tl", "tr",
    "ur", "vi", "yo", "zh"
]
```

Sources: [byt5/tasks.py:90-609]()

---

## Evaluation Task Pattern

All cross-lingual evaluation follows a consistent pattern where each target language has its own evaluation task, plus an aggregate task that combines all languages.

**Diagram: Evaluation Task Architecture**

```mermaid
graph TB
    subgraph "Per-Language Evaluation Tasks"
        EvalL1["byt5_{task}_dev_test.lang1<br/>or byt5_{task}_eval.lang1"]
        EvalL2["byt5_{task}_dev_test.lang2<br/>or byt5_{task}_eval.lang2"]
        EvalLN["byt5_{task}_dev_test.langN<br/>or byt5_{task}_eval.langN"]
    end
    
    subgraph "Aggregate Evaluation"
        AllLangs["byt5_{task}_dev_test.all_langs<br/>Combines all language data"]
    end
    
    subgraph "Data Sources"
        TFDS1["TensorFlow Datasets<br/>splits: validation, test"]
        TFDS2["TensorFlow Datasets<br/>splits: validation, test"]
        FuncDS["FunctionDataSource<br/>utils.*_all_langs_dataset_fn"]
    end
    
    TFDS1 --> EvalL1
    TFDS1 --> EvalL2
    TFDS2 --> EvalLN
    FuncDS --> AllLangs
```

Sources: [byt5/tasks.py:104-383]()

### Example: XNLI Evaluation Tasks

```python
# Individual language evaluation tasks
for lang in XNLI_LANGS:
    seqio.TaskRegistry.add(
        "byt5_xnli_dev_test.{}".format(lang),
        source=seqio.TfdsDataSource(
            tfds_name="xnli:1.1.0", splits=["validation", "test"]),
        preprocessors=[
            functools.partial(preprocessors.process_xnli, target_languages=[lang]),
            *DEFAULT_PREPROCESSORS],
        output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
        metric_fns=[metrics.accuracy])

# Aggregate task for all languages
seqio.TaskRegistry.add(
    "byt5_xnli_dev_test.all_langs",
    source=seqio.TfdsDataSource(
        tfds_name="xnli:1.1.0", splits=["validation", "test"]),
    preprocessors=[
        functools.partial(preprocessors.process_xnli, target_languages=XNLI_LANGS),
        *DEFAULT_PREPROCESSORS],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[metrics.accuracy])
```

Sources: [byt5/tasks.py:104-139]()

---

## Mixture Composition with `default_rate`

All cross-lingual mixtures use `default_rate=1.0`, which applies equal weighting to all component tasks based on their example counts, controlled by temperature.

```python
# Default mixing configuration
DEFAULT_TEMPERATURE = 1.0 / 0.3  # ~3.33
DEFAULT_MIX_RATE = functools.partial(
    t5.data.rate_num_examples, temperature=DEFAULT_TEMPERATURE)

# Mixture registration uses default_rate=1.0
seqio.MixtureRegistry.add("byt5_xnli_zeroshot", xnli_zeroshot, default_rate=1.0)
seqio.MixtureRegistry.add("byt5_tydiqa_translate_train", tydiqa_translate_train, default_rate=1.0)
seqio.MixtureRegistry.add("byt5_ner_multilingual", ner_multilingual, default_rate=1.0)
```

Sources: [byt5/tasks.py:32-35](), [byt5/tasks.py:142-646]()

This equal weighting ensures that during training, the model sees examples from each task proportionally to the number of examples in that task, temperature-adjusted to balance data from different sources.

---

## Training and Evaluation Workflow

**Diagram: Cross-lingual Training Flow**

```mermaid
sequenceDiagram
    participant User
    participant Main as mesh_transformer_main
    participant Mix as MixtureRegistry
    participant Tasks as TaskRegistry
    participant Data as TensorFlow Datasets
    participant Model as ByT5 Model
    
    rect rgb(250, 250, 250)
        Note over User,Model: Zero-shot Training
        User->>Main: --gin_param="MIXTURE_NAME='byt5_xnli_zeroshot'"
        Main->>Mix: Retrieve byt5_xnli_zeroshot
        Mix->>Tasks: Get byt5_xnli_train
        Mix->>Tasks: Get byt5_xnli_dev_test.*
        Tasks->>Data: Load MNLI English train
        Tasks->>Data: Load XNLI multilingual dev/test
        Data->>Model: Training batches (English only)
        Data->>Model: Evaluation batches (15 languages)
    end
    
    rect rgb(250, 250, 250)
        Note over User,Model: Translate-train Training
        User->>Main: --gin_param="MIXTURE_NAME='byt5_xnli_translate_train'"
        Main->>Mix: Retrieve byt5_xnli_translate_train
        Mix->>Tasks: Get byt5_xnli_train (English)
        Mix->>Tasks: Get byt5_xnli_translate_train.* (14 langs)
        Mix->>Tasks: Get byt5_xnli_dev_test.*
        Tasks->>Data: Load MNLI English + XTREME translations
        Tasks->>Data: Load XNLI multilingual dev/test
        Data->>Model: Training batches (15 languages)
        Data->>Model: Evaluation batches (15 languages)
    end
```

Sources: [byt5/tasks.py:86-149]()

---

## Key Implementation Details

### Preprocessor Functions

Each task type uses specific preprocessors to format data:

| Task Type | Preprocessor | Purpose |
|-----------|--------------|---------|
| XNLI (train) | `preprocessors.process_mnli` | Format English MNLI data |
| XNLI (eval) | `preprocessors.process_xnli` | Format XNLI data with language filtering |
| QA tasks | `preprocessors.xquad` | Format question-answering data |
| NER tasks | `preprocessors.wikiann` | Format named entity recognition data |
| PAWS-X | `t5.data.preprocessors.glue` | Format paraphrase detection data |

Sources: [byt5/tasks.py:99-630]()

### Postprocessor Functions

Question answering and classification tasks require postprocessing:

```python
# QA tasks use qa postprocessor
postprocess_fn=t5.data.postprocessors.qa

# PAWS-X uses string label to class ID conversion
postprocess_fn=functools.partial(
    t5.data.postprocessors.string_label_to_class_id,
    label_classes=["different_meaning", "paraphrase"])
```

Sources: [byt5/tasks.py:162-369]()

### Metric Functions

Different tasks use appropriate evaluation metrics:

```python
# Classification tasks
metric_fns=[metrics.accuracy]

# Question answering tasks
metric_fns=[metrics.squad]

# NER tasks
metric_fns=[mt5_metrics.span_f1]

# MLQA requires language-specific metrics
metric_fns=[functools.partial(mt5_metrics.mlqa, lang=lang)]
```

Sources: [byt5/tasks.py:103-633]()

---

## Usage Examples

### Fine-tuning with Zero-shot Strategy

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_xnli_zeroshot'" \
  --init_checkpoint="gs://t5-data/pretrained_models/byt5/byt5-large/model.ckpt-1000000" \
  --mode="train"
```

### Fine-tuning with Translate-train Strategy

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_tydiqa_translate_train'" \
  --init_checkpoint="gs://t5-data/pretrained_models/byt5/byt5-base/model.ckpt-1000000" \
  --mode="train"
```

### Fine-tuning with Multilingual Strategy

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_ner_multilingual'" \
  --init_checkpoint="gs://t5-data/pretrained_models/byt5/byt5-small/model.ckpt-1000000" \
  --mode="train"
```

---

## Summary

The ByT5 repository implements three complementary cross-lingual evaluation strategies:

1. **Zero-shot transfer** trains on English only and evaluates on multiple languages, measuring pure cross-lingual transfer capability
2. **Translate-train** augments English training with machine-translated data in target languages, providing multilingual training signal from synthetic examples
3. **Multilingual training** uses native training data from all languages, maximizing training signal but requiring more data resources

These strategies are implemented as mixtures in `seqio.MixtureRegistry`, composed from individual tasks in `seqio.TaskRegistry`. The modular design allows researchers to easily compare different cross-lingual transfer approaches on the same benchmark tasks.

Sources: [byt5/tasks.py:86-646]()

---

# Page: Training and Fine-tuning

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

# Page: Pre-training Workflow

# Pre-training Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This page provides a step-by-step guide for pre-training ByT5 models from scratch on the mC4 dataset. Pre-training is the initial unsupervised learning phase where the model learns byte-level representations across 100+ languages using a span corruption objective.

For information about fine-tuning pre-trained ByT5 models on downstream tasks, see [Fine-tuning Workflow](#4.2). For details about the mC4 task definitions themselves, see [Task Registry](#3.1).

---

## Overview

Pre-training in ByT5 consists of training an encoder-decoder transformer model from random initialization on the mC4 (multilingual Common Crawl) dataset. Unlike subword-based models, ByT5 operates directly on UTF-8 bytes without tokenization. The model learns to reconstruct corrupted text spans, developing robust multilingual representations that transfer to downstream tasks.

**Key Characteristics:**
- **Dataset**: mC4 covering 100+ languages
- **Objective**: Span corruption (denoising autoencoder)
- **Duration**: 1,000,000 training steps
- **Infrastructure**: Cloud TPU v3-256 pods
- **Output**: Pre-trained checkpoint suitable for fine-tuning

Sources: [README.md:1-58](), [byt5/tasks.py:55-83]()

---

## Pre-training Workflow Architecture

```mermaid
flowchart TD
    User["User / Researcher"]
    
    subgraph "Infrastructure Setup"
        CTPU["ctpu up command<br/>--tpu-size=v3-256"]
        TPU["Cloud TPU Pod<br/>v3-256 (256 cores)"]
    end
    
    subgraph "Configuration Layer"
        GinModel["Model Architecture Config<br/>models/byt5.large.gin"]
        GinParams["Runtime Parameters<br/>MIXTURE_NAME='byt5_mc4'<br/>sequence_length<br/>batch_size<br/>train_steps"]
    end
    
    subgraph "Task Definition Layer"
        ModuleImport["--module_import='byt5.tasks'"]
        TaskRegistry["seqio.TaskRegistry<br/>byt5_mc4.* tasks"]
        MixtureRegistry["seqio.MixtureRegistry<br/>byt5_mc4 mixture"]
    end
    
    subgraph "Data Pipeline"
        MC4Data["TensorFlow Datasets<br/>c4/multilingual:3.0.1"]
        SpanCorrupt["Span Corruption<br/>t5.data.preprocessors.span_corruption<br/>mean_noise_span_length=20"]
        ByteVocab["ByteVocabulary<br/>DEFAULT_BYTE_OUTPUT_FEATURES"]
    end
    
    subgraph "Training Execution"
        MainScript["t5.models.mesh_transformer_main"]
        TrainingLoop["Training Loop<br/>1M steps<br/>tokens_per_batch=1048576"]
        Checkpoint["Model Checkpoint<br/>model.ckpt-1000000"]
    end
    
    User --> CTPU
    CTPU --> TPU
    User --> MainScript
    
    MainScript --> GinModel
    MainScript --> GinParams
    MainScript --> ModuleImport
    
    ModuleImport --> TaskRegistry
    TaskRegistry --> MixtureRegistry
    
    MixtureRegistry --> MC4Data
    MC4Data --> SpanCorrupt
    SpanCorrupt --> ByteVocab
    
    ByteVocab --> TrainingLoop
    GinModel --> TrainingLoop
    GinParams --> TrainingLoop
    TPU --> TrainingLoop
    
    TrainingLoop --> Checkpoint
```

**Diagram: Complete Pre-training Workflow**

This diagram shows the end-to-end flow from infrastructure provisioning through training execution to checkpoint creation. The workflow is orchestrated by `mesh_transformer_main` which integrates configuration, task definitions, and the data pipeline on TPU hardware.

Sources: [README.md:30-58](), [byt5/tasks.py:55-83]()

---

## Infrastructure Setup

### TPU Provisioning

Pre-training ByT5 requires Cloud TPU infrastructure. The standard configuration uses a TPU v3-256 pod (256 cores) for efficient distributed training.

**Provisioning Command:**

```bash
export PROJECT=yourproject
export ZONE=yourzone
export TPU=yourtpu

ctpu up --name=$TPU \
  --project=$PROJECT \
  --zone=$ZONE \
  --tpu-size=v3-256 \
  --tpu-only \
  --noconf
```

**Key Parameters:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--tpu-size` | `v3-256` | TPU pod configuration (256 cores) |
| `--tpu-only` | flag | Skip VM creation (use existing) |
| `--noconf` | flag | Skip interactive confirmation |

The `ctpu` command provisions the TPU hardware that will execute the training computation. Once provisioned, the TPU name is referenced in the training command via the `--tpu` flag.

Sources: [README.md:30-36]()

---

## Pre-training Data Pipeline

### mC4 Task Registration

The mC4 dataset forms the foundation of ByT5 pre-training. Task registration occurs in `byt5/tasks.py` where individual language tasks are created and combined into a mixture.

```mermaid
graph TB
    MC4_LANGS["MC4_LANGS<br/>tfds.text.c4.MC4_LANGUAGES<br/>100+ language codes"]
    
    subgraph "Task Registration Loop"
        TaskLoop["for lang in MC4_LANGS"]
        TaskAdd["seqio.TaskRegistry.add<br/>'byt5_mc4.{lang}'"]
    end
    
    subgraph "Data Source"
        TFDS["TfdsDataSource<br/>tfds_name='c4/multilingual:3.0.1'<br/>splits: train, validation"]
    end
    
    subgraph "Preprocessors"
        Rekey["rekey<br/>inputs=None, targets=text"]
        Tokenize["tokenize<br/>ByteVocabulary"]
        Cache["CacheDatasetPlaceholder"]
        SpanCorruption["span_corruption<br/>mean_noise_span_length=20"]
        AppendEOS["append_eos_after_trim"]
    end
    
    subgraph "Output"
        Features["DEFAULT_BYTE_OUTPUT_FEATURES<br/>inputs: ByteVocabulary<br/>targets: ByteVocabulary"]
        Mix["MixtureRegistry.add<br/>'byt5_mc4'<br/>default_rate=DEFAULT_MIX_RATE"]
    end
    
    MC4_LANGS --> TaskLoop
    TaskLoop --> TaskAdd
    TaskAdd --> TFDS
    TFDS --> Rekey
    Rekey --> Tokenize
    Tokenize --> Cache
    Cache --> SpanCorruption
    SpanCorruption --> AppendEOS
    AppendEOS --> Features
    Features --> TaskAdd
    TaskAdd --> Mix
```

**Diagram: mC4 Task Registration Pipeline**

Sources: [byt5/tasks.py:53-83]()

**Task Registration Details:**

Each language in the mC4 dataset is registered as a separate task with the naming pattern `byt5_mc4.{lang}`. The registration happens at [byt5/tasks.py:57-80]():

1. **Data Source**: `TfdsDataSource` loads from `c4/multilingual:3.0.1`
2. **Splits**: Training and validation splits are language-specific
3. **Preprocessors**: Applied in sequence to transform raw text
4. **Output Features**: `DEFAULT_BYTE_OUTPUT_FEATURES` defined at [byt5/tasks.py:43-46]()

The mixture `byt5_mc4` combines all language-specific tasks at [byt5/tasks.py:83]() using `DEFAULT_MIX_RATE` with temperature-based sampling.

### Span Corruption Objective

Pre-training uses the span corruption denoising objective, where contiguous spans of bytes are replaced with sentinel tokens and the model must reconstruct them.

**Configuration:**

```python
MEAN_NOISE_SPAN_LENGTH = 20  # Average span length to corrupt
```

The span corruption preprocessor is applied at [byt5/tasks.py:75-76]():

```python
functools.partial(t5.data.preprocessors.span_corruption,
                  mean_noise_span_length=MEAN_NOISE_SPAN_LENGTH)
```

This preprocessor:
- Identifies random spans of bytes (average length: 20 bytes)
- Replaces them with sentinel tokens
- Creates input/target pairs where inputs contain sentinels and targets contain original spans

Sources: [byt5/tasks.py:32](), [byt5/tasks.py:75-76]()

---

## Model Configuration

### Architecture Selection

ByT5 provides five pre-configured model sizes. For pre-training, specify the architecture via the `--gin_file` parameter.

| Model Size | Parameters | Gin File | Typical Use Case |
|------------|------------|----------|------------------|
| Small | 300M | `models/byt5.small.gin` | Experimentation |
| Base | 580M | `models/byt5.base.gin` | Baseline comparisons |
| Large | 1.2B | `models/byt5.large.gin` | **Standard pre-training** |
| XL | 3.7B | `models/byt5.xl.gin` | High-capacity models |
| XXL | 13B | `models/byt5.xxl.gin` | Maximum performance |

For details on architectural parameters (layer counts, hidden dimensions, etc.), see [Model Architecture Configurations](#5.2).

Sources: [README.md:100-109]()

### Sequence Length Configuration

Pre-training uses specific sequence lengths optimized for the mC4 dataset:

```python
sequence_length = {'inputs': 1024, 'targets': 189}
```

**Rationale:**

| Parameter | Value | Explanation |
|-----------|-------|-------------|
| `inputs` | 1024 bytes | Maximum input length including corrupted spans and sentinels |
| `targets` | 189 bytes | Maximum target length for reconstructing corrupted spans |

The target length (189) is significantly shorter than input length because only the corrupted spans need reconstruction, not the entire input sequence. These values were determined through analysis of the mC4 dataset statistics.

For methodology on computing optimal sequence lengths, see [Sequence Length Analysis Utilities](#5.1).

Sources: [README.md:48]()

---

## Training Execution

### Command Structure

Pre-training is executed via `t5.models.mesh_transformer_main`, the central training script that orchestrates all components.

```mermaid
graph LR
    subgraph "Command Line Arguments"
        TPU_Args["--tpu<br/>--gcp_project<br/>--tpu_zone"]
        Path_Args["--model_dir<br/>--t5_tfds_data_dir"]
        Config_Args["--gin_file<br/>--gin_param (multiple)"]
        Module_Args["--module_import"]
        Eval_Args["--eval_mode<br/>--eval_gin_param"]
    end
    
    subgraph "mesh_transformer_main"
        ArgParser["Argument Parser"]
        GinConfig["Gin Configuration System"]
        TaskImport["Task Registry Import"]
        TrainingOrchestrator["Training Orchestrator"]
    end
    
    subgraph "Outputs"
        ModelDir["Model Directory<br/>Checkpoints<br/>Event logs<br/>operative_config.gin"]
    end
    
    TPU_Args --> ArgParser
    Path_Args --> ArgParser
    Config_Args --> ArgParser
    Module_Args --> ArgParser
    Eval_Args --> ArgParser
    
    ArgParser --> GinConfig
    ArgParser --> TaskImport
    GinConfig --> TrainingOrchestrator
    TaskImport --> TrainingOrchestrator
    
    TrainingOrchestrator --> ModelDir
```

**Diagram: Training Command Structure**

Sources: [README.md:41-58]()

### Key Parameters

#### Essential Gin Parameters

The following `--gin_param` arguments configure the training run:

**Task Configuration:**
```bash
--gin_param="MIXTURE_NAME = 'byt5_mc4'"
```
Specifies which task mixture to train on. For pre-training, always use `byt5_mc4`.

**Sequence Configuration:**
```bash
--gin_param="utils.run.sequence_length = {'inputs': 1024, 'targets': 189}"
```
Sets maximum byte lengths for input and target sequences.

**Batch Configuration:**
```bash
--gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)"
```
Configures batch size using token-based batching. `1048576 = 2^20` tokens per batch ensures efficient TPU utilization.

**Learning Rate:**
```bash
--gin_param="utils.run.learning_rate_schedule=@learning_rate_schedules.rsqrt_no_ramp_down"
```
Uses inverse square root learning rate schedule without ramp-down phase.

**Training Duration:**
```bash
--gin_param="run.train_steps = 1000000"
```
Total training steps. Pre-training runs for 1 million steps.

**TPU Topology:**
```bash
--gin_param="utils.tpu_mesh_shape.model_parallelism = 1"
--gin_param="utils.tpu_mesh_shape.tpu_topology = 'v3-256'"
```
Configures TPU mesh shape and model parallelism strategy.

Sources: [README.md:47-53]()

#### Evaluation Configuration

Evaluation runs periodically during training to monitor perplexity on validation data:

```bash
--eval_mode="perplexity_eval"
--eval_gin_param="mesh_eval_dataset_fn.num_eval_examples = 10000"
```

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--eval_mode` | `perplexity_eval` | Compute perplexity on validation split |
| `num_eval_examples` | 10000 | Number of examples to evaluate |

Sources: [README.md:54-55]()

---

## Complete Pre-training Example

Below is the complete command for pre-training ByT5-Large on mC4, as specified in the repository documentation.

### Environment Setup

```bash
export PROJECT=yourproject
export ZONE=yourzone
export BUCKET=yourbucket
export TPU=yourtpu
```

### TPU Provisioning

```bash
ctpu up --name=$TPU \
  --project=$PROJECT \
  --zone=$ZONE \
  --tpu-size=v3-256 \
  --tpu-only \
  --noconf
```

### Training Command

```bash
TASK=byt5_mc4
MODEL_DIR="${BUCKET}${TASK}"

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

### Expected Outputs

The training command produces the following artifacts in `${MODEL_DIR}`:

| File/Directory | Description |
|----------------|-------------|
| `model.ckpt-*` | Model checkpoint files at regular intervals |
| `model.ckpt-1000000` | Final pre-trained checkpoint |
| `operative_config.gin` | Complete configuration used for training |
| `events.out.tfevents.*` | TensorBoard event logs |
| `checkpoint` | Checkpoint management file |

The final checkpoint `model.ckpt-1000000` can be used for fine-tuning on downstream tasks (see [Fine-tuning Workflow](#4.2)).

Sources: [README.md:26-58]()

---

## Data Flow Summary

The following diagram traces byte-level data from raw mC4 text through the pre-training pipeline to model outputs:

```mermaid
flowchart TD
    RawText["Raw mC4 Text<br/>(UTF-8 encoded)"]
    
    subgraph "Task Loading"
        TaskGet["seqio.TaskRegistry.get<br/>'byt5_mc4'"]
        MixGet["seqio.MixtureRegistry.get<br/>'byt5_mc4'"]
    end
    
    subgraph "Preprocessing Pipeline"
        Rekey["rekey<br/>targets = text field"]
        ByteTok["tokenize<br/>ByteVocabulary<br/>(0-255 byte values + 3 special)"]
        Cache["CacheDatasetPlaceholder"]
        Corrupt["span_corruption<br/>Replace spans with sentinels"]
        Trim["append_eos_after_trim<br/>Add EOS token"]
    end
    
    subgraph "Batch Formation"
        Features["output_features<br/>inputs: ByteVocabulary<br/>targets: ByteVocabulary"]
        Batch["tf.data.Dataset<br/>tokens_per_batch=1048576"]
    end
    
    subgraph "Model Training"
        Encoder["ByT5 Encoder<br/>Process corrupted input"]
        Decoder["ByT5 Decoder<br/>Reconstruct spans"]
        Loss["Cross-entropy Loss<br/>Compare to targets"]
    end
    
    RawText --> TaskGet
    TaskGet --> MixGet
    MixGet --> Rekey
    Rekey --> ByteTok
    ByteTok --> Cache
    Cache --> Corrupt
    Corrupt --> Trim
    Trim --> Features
    Features --> Batch
    
    Batch --> Encoder
    Encoder --> Decoder
    Decoder --> Loss
```

**Diagram: Byte-Level Data Flow in Pre-training**

This diagram shows how raw text is converted to byte-level representations, processed through the span corruption objective, and fed to the encoder-decoder model for training.

Sources: [byt5/tasks.py:57-80](), [byt5/tasks.py:37-46]()

---

## Monitoring and Checkpointing

### Training Progress

Monitor training progress using TensorBoard:

```bash
tensorboard --logdir=${MODEL_DIR}
```

Key metrics to observe:
- **Training loss**: Should decrease steadily
- **Perplexity**: Evaluated every checkpoint on validation data
- **Learning rate**: Follows rsqrt schedule
- **Steps/second**: Training throughput

### Checkpoint Strategy

Checkpoints are saved at regular intervals (typically every 1,000-5,000 steps). The checkpoint frequency is controlled by gin configuration. Each checkpoint contains:

- Model weights (encoder and decoder parameters)
- Optimizer state
- Global step counter

The final checkpoint at step 1,000,000 represents the fully pre-trained model ready for fine-tuning.

Sources: [README.md:41-58]()

---

## Summary

Pre-training workflow consists of:

1. **Infrastructure**: Provision TPU v3-256 pod using `ctpu`
2. **Configuration**: Select model size (gin file) and set training parameters
3. **Task Definition**: Import `byt5.tasks` module to register mC4 mixture
4. **Execution**: Run `mesh_transformer_main` with appropriate gin parameters
5. **Output**: Pre-trained checkpoint at `model.ckpt-1000000`

The key innovation is byte-level processing via `ByteVocabulary` with span corruption objective applied to mC4 data across 100+ languages. The resulting checkpoint can be fine-tuned on any downstream task (see [Fine-tuning Workflow](#4.2)).

For other model sizes (Small, Base, XL, XXL), follow the same workflow but adjust:
- The `--gin_file` parameter to the appropriate model configuration
- TPU topology if using different hardware
- Batch size to match available memory

Sources: [README.md:1-58](), [byt5/tasks.py:55-83]()

---

# Page: Fine-tuning Workflow

# Fine-tuning Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This document describes the workflow for fine-tuning pre-trained ByT5 models on downstream tasks. It covers checkpoint loading, task selection, configuration parameters, and provides examples for common fine-tuning scenarios.

For information about pre-training ByT5 models from scratch on mC4, see [Pre-training Workflow](#4.1). For details about the available tasks and mixtures, see [Task Registry](#3.1). For sequence length analysis and configuration, see [Sequence Length Configurations](#5.3).

## Overview

Fine-tuning adapts a pre-trained ByT5 model to a specific downstream task by continuing training on task-specific data. The workflow involves:

1. Loading a pre-trained checkpoint from Google Cloud Storage
2. Selecting a task or mixture to fine-tune on
3. Configuring task-specific sequence lengths
4. Running training for a specified number of additional steps
5. Evaluating on task-specific metrics

All fine-tuning uses the same `t5.models.mesh_transformer_main` script as pre-training, but with different configuration parameters.

**Sources:** [README.md:60-95]()

## Command Structure

### Basic Fine-tuning Command

The fine-tuning command follows this structure:

```bash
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
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}" \
  --eval_gin_param="Bitransformer.decode.max_decode_length = 56" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

### Key Parameters

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `--tpu` | TPU name for distributed training | `"yourtpu"` |
| `--gcp_project` | Google Cloud project ID | `"yourproject"` |
| `--tpu_zone` | TPU availability zone | `"us-central1-b"` |
| `--model_dir` | Directory to save fine-tuned model | `"gs://bucket/task"` |
| `--gin_file` | Configuration file from pre-trained model | `"${PRETRAINED_DIR}/operative_config.gin"` |
| `--gin_param` | Override configuration parameters | See below |
| `--t5_tfds_data_dir` | TensorFlow Datasets cache directory | `"gs://bucket/t5-tfds"` |
| `--module_import` | Import ByT5 task definitions | `"byt5.tasks"` |

**Sources:** [README.md:80-95]()

## Checkpoint Initialization

### Pre-trained Checkpoints

ByT5 provides five pre-trained model sizes available in Google Cloud Storage:

| Model Size | Parameters | Checkpoint Path |
|------------|------------|-----------------|
| Small | 300M | `gs://t5-data/pretrained_models/byt5/small` |
| Base | 580M | `gs://t5-data/pretrained_models/byt5/base` |
| Large | 1.2B | `gs://t5-data/pretrained_models/byt5/large` |
| XL | 3.7B | `gs://t5-data/pretrained_models/byt5/xl` |
| XXL | 13B | `gs://t5-data/pretrained_models/byt5/xxl` |

Each checkpoint directory contains:
- `model.ckpt-1000000.*` - Model weights at 1M training steps
- `operative_config.gin` - Model architecture configuration

### Loading Configuration and Weights

```mermaid
flowchart TD
    User["User Command"]
    GCS["Google Cloud Storage<br/>gs://t5-data/pretrained_models/byt5/*"]
    OpConfig["operative_config.gin<br/>Model Architecture"]
    Checkpoint["model.ckpt-XXXXXXX<br/>Pre-trained Weights"]
    MainScript["mesh_transformer_main"]
    Model["ByT5 Model Instance"]
    Training["Fine-tuning Training Loop"]
    
    User -->|"--gin_file=PRETRAINED_DIR/operative_config.gin"| GCS
    User -->|"--gin_param=init_checkpoint=..."| GCS
    
    GCS --> OpConfig
    GCS --> Checkpoint
    
    OpConfig -->|"Defines architecture"| MainScript
    Checkpoint -->|"Initializes weights"| MainScript
    
    MainScript --> Model
    Model --> Training
    
    Training -->|"Updates weights"| Model
```

**Checkpoint Initialization Process:**

1. **Load Architecture:** The `--gin_file` parameter loads `operative_config.gin` from the pre-trained checkpoint directory, which defines the model architecture (layer counts, dimensions, etc.)

2. **Load Weights:** The `init_checkpoint` gin parameter points to the specific checkpoint file to initialize weights from:
   ```bash
   --gin_param="utils.run.init_checkpoint='${PRETRAINED_DIR}/model.ckpt-${PRETRAINED_STEPS}'"
   ```

3. **Continue Training:** The `train_steps` parameter specifies the total number of steps, including both pre-training and fine-tuning:
   ```bash
   --gin_param="utils.run.train_steps=$((PRETRAINED_STEPS+FINETUNE_STEPS))"
   ```

**Sources:** [README.md:74-89](), [README.md:100-109]()

## Task Selection

### MIXTURE_NAME Parameter

The `MIXTURE_NAME` gin parameter selects which task or mixture to fine-tune on. This must match a registered task or mixture name from [byt5/tasks.py]().

```bash
--gin_param="MIXTURE_NAME = 'byt5_xnli_zeroshot'"
```

### Available Task Categories

```mermaid
graph TB
    subgraph "Natural Language Inference"
        XNLI["byt5_xnli_zeroshot<br/>byt5_xnli_translate_train"]
        PAWS["byt5_pawsx_zeroshot<br/>byt5_pawsx_translate_train"]
    end
    
    subgraph "Question Answering"
        TyDiQA["byt5_tydiqa<br/>byt5_tydiqa_zeroshot<br/>byt5_tydiqa_translate_train"]
        SQuAD["byt5_squad_train_dev"]
        XQuAD["byt5_xquad_zeroshot<br/>byt5_xquad_translate_train"]
        MLQA["byt5_mlqa_zeroshot<br/>byt5_mlqa_translate_train"]
    end
    
    subgraph "Named Entity Recognition"
        NER["byt5_ner_zeroshot<br/>byt5_ner_multilingual"]
    end
    
    subgraph "Summarization"
        XSum["byt5_gem_xsum"]
        WikiLingua["byt5_wikilingua"]
    end
    
    subgraph "English Benchmarks"
        SuperGLUE["byt5_super_glue_v102_proportional"]
        GLUE["byt5_glue_v002_proportional"]
    end
    
    subgraph "Translation"
        WMT["byt5_wmt*_*_v003<br/>Multiple language pairs"]
    end
```

### Task Registration in Code

All tasks are registered in [byt5/tasks.py]() using `seqio.TaskRegistry.add()` and composed into mixtures using `seqio.MixtureRegistry.add()`:

| Task Type | Registration Lines | Key Components |
|-----------|-------------------|----------------|
| XNLI | [95-149]() | `byt5_xnli_train`, `byt5_xnli_dev_test.*`, mixtures |
| PAWS-X | [166-240]() | `byt5_paws`, `byt5_pawsx_dev_test.*`, mixtures |
| TyDiQA | [246-327]() | `byt5_tydiqa_train_dev`, `byt5_tydiqa_dev.*`, mixtures |
| SQuAD | [329-339]() | `byt5_squad_train_dev` |
| XQuAD | [342-403]() | `byt5_xquad_translate_train_dev.*`, `byt5_xquad_test.*`, mixtures |
| MLQA | [408-435]() | `byt5_mlqa_dev_test.*`, mixtures |
| WikiLingua | [448-468]() | `byt5_wikilingua.*` per language |
| SuperGLUE | [471-544]() | `byt5_super_glue_*_v102` variants |
| GLUE | [548-567]() | `byt5_glue_*_v002` variants |
| WMT | [570-600]() | `byt5_wmt*_*_v003` translation pairs |
| WikiAnn NER | [611-646]() | `byt5_ner_train.*`, `byt5_ner_eval.*`, mixtures |
| XSum | [653-664]() | `byt5_gem_xsum` |

**Sources:** [byt5/tasks.py:86-664]()

## Sequence Length Configuration

### Why Sequence Lengths Matter for ByT5

Since ByT5 operates on UTF-8 bytes rather than subword tokens, sequences are significantly longer than in token-based models. A single English word like "hello" becomes 5 bytes, and multilingual text can require even more bytes per character.

### Setting Input and Target Lengths

```bash
--gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}"
```

The `sequence_length` parameter specifies:
- **inputs:** Maximum length for input sequences (in bytes)
- **targets:** Maximum length for target sequences (in bytes)

### Setting Maximum Decode Length

```bash
--eval_gin_param="Bitransformer.decode.max_decode_length = 56"
```

The `max_decode_length` parameter controls the maximum generation length during evaluation. This should typically match or slightly exceed the targets length.

### Task-Specific Length Requirements

```mermaid
flowchart LR
    TaskType["Task Type"]
    
    NLI["Natural Language Inference<br/>XNLI, PAWS-X<br/>inputs: 1024-2048<br/>targets: 40-56"]
    QA["Question Answering<br/>SQuAD, XQuAD, TyDiQA<br/>inputs: 2048-4096<br/>targets: 189-600"]
    NER["Named Entity Recognition<br/>WikiAnn<br/>inputs: 1024<br/>targets: 2048"]
    Sum["Summarization<br/>XSum, WikiLingua<br/>inputs: 2048-4096<br/>targets: 512-1024"]
    Trans["Translation<br/>WMT<br/>inputs: 512<br/>targets: 512"]
    
    TaskType --> NLI
    TaskType --> QA
    TaskType --> NER
    TaskType --> Sum
    TaskType --> Trans
```

Different task types have different sequence length requirements:

| Task Category | Typical Input Length | Typical Target Length | Reason |
|--------------|---------------------|---------------------|---------|
| NLI | 1024-2048 | 40-56 | Short premise/hypothesis pairs, single-label output |
| QA | 2048-4096 | 189-600 | Long context passages, variable-length answers |
| NER | 1024 | 2048 | Sentences with entity tags, output can be longer |
| Summarization | 2048-4096 | 512-1024 | Long documents, substantial summaries |
| Translation | 512 | 512 | Sentence-level translation |

**Sources:** [README.md:48-49](), [README.md:93-94]()

## Training Steps Calculation

### Total Steps Formula

```
total_steps = pretrained_steps + finetune_steps
```

Where:
- `pretrained_steps`: Number of steps the checkpoint was pre-trained for (typically 1,000,000)
- `finetune_steps`: Additional steps to fine-tune for (task-dependent)

### Setting Training Steps

```bash
PRETRAINED_STEPS=1000000
FINETUNE_STEPS=262144
--gin_param="utils.run.train_steps=$((PRETRAINED_STEPS+FINETUNE_STEPS))"
```

This results in `train_steps=1262144`, meaning the model will train from step 1,000,001 to 1,262,144.

### Typical Fine-tuning Durations

Different tasks require different amounts of fine-tuning:

| Task Type | Typical Fine-tuning Steps | Notes |
|-----------|---------------------------|-------|
| XNLI | 262,144 | Classification task, converges relatively quickly |
| PAWS-X | 200,000-300,000 | Similar to XNLI |
| Question Answering | 262,144-524,288 | More complex, may need longer training |
| NER | 200,000-400,000 | Depends on language and data size |
| SuperGLUE/GLUE | 100,000-300,000 | Varies by sub-task |

**Sources:** [README.md:75-76]()

## Evaluation Configuration

### Evaluation Modes

Fine-tuning typically uses standard evaluation rather than perplexity evaluation (which is used in pre-training):

```bash
# Pre-training uses:
--eval_mode="perplexity_eval"

# Fine-tuning uses default evaluation (task-specific metrics)
# No --eval_mode parameter needed
```

### Task-Specific Metrics

```mermaid
graph TB
    TaskDef["Task Definition in tasks.py"]
    MetricFns["metric_fns parameter"]
    
    TaskDef --> MetricFns
    
    MetricFns --> Accuracy["metrics.accuracy<br/>Used for: XNLI, PAWS-X,<br/>SuperGLUE, GLUE"]
    MetricFns --> SQuAD["metrics.squad<br/>Used for: SQuAD, XQuAD,<br/>TyDiQA"]
    MetricFns --> BLEU["metrics.bleu<br/>Used for: WMT translation"]
    MetricFns --> SpanF1["mt5_metrics.span_f1<br/>Used for: WikiAnn NER"]
    MetricFns --> ROUGE["metrics.rouge<br/>Used for: XSum, WikiLingua"]
    MetricFns --> MLQA["mt5_metrics.mlqa<br/>Used for: MLQA"]
```

Each task in [byt5/tasks.py]() specifies its evaluation metrics via the `metric_fns` parameter:

| Metric Function | Tasks | Purpose |
|-----------------|-------|---------|
| `metrics.accuracy` | XNLI, PAWS-X, SuperGLUE, GLUE | Classification accuracy |
| `metrics.squad` | SQuAD, XQuAD, TyDiQA | Exact match and F1 for QA |
| `mt5_metrics.mlqa` | MLQA | Language-specific QA metrics |
| `mt5_metrics.span_f1` | WikiAnn NER | Token-level span F1 |
| `metrics.bleu` | WMT | Translation quality |
| `metrics.rouge` | XSum, WikiLingua | Summarization quality |

**Sources:** [byt5/tasks.py:103](), [byt5/tasks.py:256](), [byt5/tasks.py:420](), [byt5/tasks.py:583](), [byt5/tasks.py:621](), [byt5/tasks.py:663]()

## Example Fine-tuning Workflows

### Example 1: XNLI Zero-Shot Fine-tuning

This example fine-tunes ByT5-Large on English MNLI data and evaluates on multilingual XNLI:

```bash
export PROJECT=yourproject
export ZONE=yourzone
export BUCKET=gs://yourbucket
export TPU=yourtpu

# Provision TPU
ctpu up --name=$TPU --project=$PROJECT --zone=$ZONE --tpu-size=v3-256 --tpu-only --noconf

# Configuration
TASK=byt5_xnli_zeroshot
PRETRAINED_DIR=gs://t5-data/pretrained_models/byt5/large
PRETRAINED_STEPS=1000000
FINETUNE_STEPS=262144
MODEL_DIR="${BUCKET}/${TASK}"

# Run fine-tuning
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
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.sequence_length = {'inputs': 2048, 'targets': 56}" \
  --eval_gin_param="Bitransformer.decode.max_decode_length = 56" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

**Mixture Composition:**

The `byt5_xnli_zeroshot` mixture includes:
- Training: `byt5_xnli_train` (English MNLI)
- Evaluation: `byt5_xnli_dev_test.all_langs` and per-language tasks for ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh

**Sources:** [README.md:62-95](), [byt5/tasks.py:140-142]()

### Example 2: TyDiQA Question Answering

```bash
# Configuration
TASK=byt5_tydiqa_zeroshot
PRETRAINED_DIR=gs://t5-data/pretrained_models/byt5/large
PRETRAINED_STEPS=1000000
FINETUNE_STEPS=262144
MODEL_DIR="${BUCKET}/${TASK}"

# Run fine-tuning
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
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.sequence_length = {'inputs': 4096, 'targets': 189}" \
  --eval_gin_param="Bitransformer.decode.max_decode_length = 189" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

**Key Differences from XNLI:**
- Longer input sequences (4096 vs 2048) for question+context
- Longer target sequences (189 vs 56) for answers
- Uses `metrics.squad` for evaluation instead of `metrics.accuracy`

**Mixture Composition:**

The `byt5_tydiqa_zeroshot` mixture includes:
- Training: `byt5_tydiqa_train.en` (English-only TyDiQA)
- Evaluation: Per-language tasks for ar, bn, en, fi, id, ko, ru, sw, te

**Sources:** [byt5/tasks.py:296-299]()

### Example 3: WikiAnn NER Zero-Shot

```bash
# Configuration
TASK=byt5_ner_zeroshot
PRETRAINED_DIR=gs://t5-data/pretrained_models/byt5/base
PRETRAINED_STEPS=1000000
FINETUNE_STEPS=300000
MODEL_DIR="${BUCKET}/${TASK}"

# Run fine-tuning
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
  --gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)" \
  --gin_param="utils.run.sequence_length = {'inputs': 1024, 'targets': 2048}" \
  --eval_gin_param="Bitransformer.decode.max_decode_length = 2048" \
  --t5_tfds_data_dir="${BUCKET}/t5-tfds" \
  --module_import="byt5.tasks"
```

**Key Differences:**
- Target sequence longer than input (2048 vs 1024) to accommodate entity tags
- Uses ByT5-Base instead of Large for efficiency
- Uses `mt5_metrics.span_f1` for evaluation
- Zero-shot: trains only on English, evaluates on 40 languages

**Mixture Composition:**

The `byt5_ner_zeroshot` mixture includes:
- Training: `byt5_ner_train.en` (English-only)
- Evaluation: `byt5_ner_eval.*` for 40 languages

**Sources:** [byt5/tasks.py:636-639]()

## Fine-tuning Workflow Diagram

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant TPU as "Cloud TPU"
    participant Storage as "Google Cloud Storage"
    participant Main as "mesh_transformer_main"
    participant Tasks as "byt5.tasks Module"
    participant Model as "ByT5 Model"
    participant Eval as "Evaluation System"
    
    User->>CLI: ctpu up --tpu-size=v3-256
    CLI->>TPU: Provision TPU
    
    User->>Main: Fine-tuning command with:<br/>--module_import="byt5.tasks"<br/>--gin_file=PRETRAINED_DIR/operative_config.gin<br/>--gin_param=init_checkpoint=...<br/>--gin_param=MIXTURE_NAME=...
    
    Main->>Storage: Load operative_config.gin
    Storage-->>Main: Model architecture config
    
    Main->>Storage: Load pre-trained checkpoint
    Storage-->>Main: Model weights (1M steps)
    
    Main->>Tasks: Import task registry
    Tasks-->>Main: Register 100+ tasks, 26+ mixtures
    
    Main->>Tasks: Request MIXTURE_NAME data
    Tasks-->>Main: Task/mixture definition
    
    Main->>Model: Initialize with config + checkpoint
    
    loop Fine-tuning Steps (e.g., 262K)
        Main->>TPU: Execute training batch
        TPU-->>Main: Compute gradients
        Main->>Model: Update weights
        
        alt Evaluation Checkpoint
            Main->>Eval: Run evaluation
            Eval->>Tasks: Request eval data
            Tasks-->>Eval: Evaluation examples
            Eval->>Model: Generate predictions
            Model-->>Eval: Predictions
            Eval->>Eval: Compute task metrics
            Eval-->>Main: Evaluation results
            Main->>Storage: Log metrics
        end
    end
    
    Main->>Storage: Save fine-tuned checkpoint
    Main->>User: Training complete
```

**Sources:** [README.md:60-95]()

## Common Configuration Patterns

### Batch Size Configuration

For fine-tuning on v3-256 TPUs with ByT5-Large:

```bash
--gin_param="utils.run.batch_size = ('tokens_per_batch', 1048576)"
```

This specifies a batch size of 1,048,576 tokens (1M tokens), which is automatically distributed across the TPU cores.

### Model Parallelism

For larger models (XL, XXL), model parallelism may be required:

```bash
--gin_param="utils.tpu_mesh_shape.model_parallelism = 8"
--gin_param="utils.tpu_mesh_shape.tpu_topology = 'v3-256'"
```

### Learning Rate Schedule

Fine-tuning typically uses the same learning rate schedule as pre-training (configured in the loaded `operative_config.gin`). To override:

```bash
--gin_param="utils.run.learning_rate_schedule=@learning_rate_schedules.constant"
--gin_param="constant.learning_rate = 0.0001"
```

**Sources:** [README.md:49](), [README.md:52-53](), [README.md:92]()

## Task-Specific Preprocessors

### Preprocessor Pipeline

Each task in [byt5/tasks.py]() specifies a preprocessing pipeline:

```mermaid
flowchart LR
    Raw["Raw Dataset<br/>TFDS"]
    TaskPreproc["Task-Specific Preprocessor<br/>e.g., process_xnli, xquad"]
    Tokenize["seqio.preprocessors.tokenize<br/>ByteVocabulary"]
    Cache["seqio.CacheDatasetPlaceholder"]
    AppendEOS["seqio.preprocessors.append_eos_after_trim"]
    Output["Output Features<br/>DEFAULT_BYTE_OUTPUT_FEATURES"]
    
    Raw --> TaskPreproc
    TaskPreproc --> Tokenize
    Tokenize --> Cache
    Cache --> AppendEOS
    AppendEOS --> Output
```

### Common Task Preprocessors

| Task Type | Preprocessor Function | Purpose |
|-----------|---------------------|---------|
| XNLI | `preprocessors.process_xnli` | Format premise/hypothesis pairs |
| PAWS-X | `t5.data.preprocessors.glue` | Format sentence pairs for paraphrase detection |
| Question Answering | `preprocessors.xquad` | Format question+context, extract answers |
| NER | `preprocessors.wikiann` | Format text with entity tags |
| MNLI | `preprocessors.process_mnli` | Format NLI triplets |
| Translation | `t5.data.preprocessors.translate` | Format source→target pairs |

### DEFAULT_PREPROCESSORS

All tasks use `DEFAULT_PREPROCESSORS` defined in [byt5/tasks.py:37-41]():

```python
DEFAULT_PREPROCESSORS = [
    seqio.preprocessors.tokenize,           # Convert to bytes
    seqio.CacheDatasetPlaceholder(),         # Cache for efficiency
    seqio.preprocessors.append_eos_after_trim,  # Add EOS token
]
```

**Sources:** [byt5/tasks.py:37-41](), [byt5/tasks.py:99-102](), [byt5/tasks.py:251-255](), [byt5/tasks.py:617-620]()

## Troubleshooting Common Issues

### Out of Memory Errors

If you encounter OOM errors during fine-tuning:

1. **Reduce batch size:**
   ```bash
   --gin_param="utils.run.batch_size = ('tokens_per_batch', 524288)"  # Half the tokens
   ```

2. **Reduce sequence length:**
   ```bash
   --gin_param="utils.run.sequence_length = {'inputs': 1024, 'targets': 28}"
   ```

3. **Use model parallelism (for XL/XXL models):**
   ```bash
   --gin_param="utils.tpu_mesh_shape.model_parallelism = 8"
   ```

### Checkpoint Not Found

If the checkpoint cannot be loaded:

1. **Verify checkpoint path:** Ensure the path is correct and accessible
2. **Check checkpoint step:** Verify the checkpoint exists at the specified step number
3. **Use full path:** Include the complete `.ckpt-XXXXXX` suffix

### Task Not Found

If you get a "Task not found" error:

1. **Verify module import:** Ensure `--module_import="byt5.tasks"` is included
2. **Check task name:** Verify the mixture name exists in [byt5/tasks.py]()
3. **Check spelling:** Task names are case-sensitive and must match exactly

### Evaluation Metrics Not Computed

If evaluation metrics are not appearing:

1. **Check metric_fns:** Verify the task has appropriate metric functions defined
2. **Verify eval data:** Ensure evaluation splits exist for the task
3. **Check eval frequency:** Evaluation may only run at specific checkpoint intervals

**Sources:** [README.md:80-95]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/gin/models/byt5.base.gin](byt5/gin/models/byt5.base.gin)
- [byt5/gin/sequence_lengths/README.md](byt5/gin/sequence_lengths/README.md)

</details>



## Purpose and Scope

This document provides an overview of the Gin-based configuration system used throughout the ByT5 repository. The configuration system controls two primary aspects of model training and evaluation:

1. **Model architecture parameters** (layer counts, dimensions, attention heads)
2. **Sequence length parameters** (input lengths, target lengths, max decode lengths)

For detailed information about analyzing datasets to determine sequence lengths, see [Sequence Length Analysis Utilities](#5.1). For specifications of the five model size variants, see [Model Architecture Configurations](#5.2). For per-task sequence length settings, see [Sequence Length Configurations](#5.3).

**Sources:** Table of contents structure, high-level architecture diagrams

## Configuration Framework

ByT5 uses the Gin configuration framework to manage hyperparameters and model settings. Gin allows for hierarchical configuration files that can include other files and override specific parameters via command-line flags.

### Key Characteristics

| Aspect | Description |
|--------|-------------|
| **Format** | `.gin` files containing parameter assignments |
| **Composition** | Configurations can include other configurations using `include` statements |
| **Override Mechanism** | Command-line parameters via `--gin_file` and `--gin_param` flags |
| **Scope** | Global parameters accessible throughout the codebase |
| **Modularity** | Separate files for model architecture vs. sequence lengths |

**Sources:** [byt5/gin/models/byt5.base.gin:1](), high-level architecture diagrams

## Configuration File Organization

```mermaid
graph TB
    subgraph "byt5/gin/"
        subgraph "models/"
            T5Base["t5.1.1.base.gin<br/>(upstream T5 config)"]
            Byt5Small["byt5.small.gin"]
            Byt5Base["byt5.base.gin"]
            Byt5Large["byt5.large.gin"]
            Byt5XL["byt5.xl.gin"]
            Byt5XXL["byt5.xxl.gin"]
        end
        
        subgraph "sequence_lengths/"
            SeqReadme["README.md<br/>(methodology)"]
            XNLIGin["xnli.gin"]
            TyDiQAGin["tydiqa.gin"]
            PAWSGin["paws.gin"]
            OtherTaskGins["...other task configs..."]
        end
    end
    
    subgraph "Usage"
        MainScript["mesh_transformer_main"]
        GinFileFlag["--gin_file flag"]
        GinParamFlag["--gin_param flag"]
    end
    
    Byt5Base -->|includes| T5Base
    Byt5Small -->|includes| T5Base
    Byt5Large -->|includes| T5Base
    Byt5XL -->|includes| T5Base
    Byt5XXL -->|includes| T5Base
    
    MainScript --> GinFileFlag
    MainScript --> GinParamFlag
    
    GinFileFlag --> Byt5Base
    GinFileFlag --> XNLIGin
    
    SeqReadme -.->|documents methodology| XNLIGin
    SeqReadme -.->|documents methodology| TyDiQAGin
```
**Diagram: Configuration File Structure and Dependencies**

The configuration system is organized into two main directories:

- **`byt5/gin/models/`**: Contains model architecture configurations for five size variants
- **`byt5/gin/sequence_lengths/`**: Contains per-task sequence length configurations

**Sources:** [byt5/gin/models/byt5.base.gin:1](), [byt5/gin/sequence_lengths/README.md:1-21](), high-level architecture diagram 4

## Configuration Loading and Resolution

```mermaid
sequenceDiagram
    participant User
    participant CLI["Command Line"]
    participant Main["mesh_transformer_main"]
    participant GinConfig["Gin Configuration System"]
    participant ModelFile["byt5.base.gin"]
    participant T5File["t5.1.1.base.gin"]
    participant SeqLenFile["xnli.gin"]
    
    User->>CLI: Execute training command
    CLI->>Main: --gin_file="models/byt5.base.gin"<br/>--gin_file="sequence_lengths/xnli.gin"<br/>--gin_param="learning_rate=0.001"
    
    Main->>GinConfig: Initialize
    GinConfig->>ModelFile: Load model config
    ModelFile->>T5File: include 't5.1.1.base.gin'
    T5File->>GinConfig: Register base T5 parameters
    ModelFile->>GinConfig: Override with ByT5 parameters<br/>(encoder layers, decoder layers, d_model, d_ff)
    
    GinConfig->>SeqLenFile: Load sequence length config
    SeqLenFile->>GinConfig: Register task-specific lengths<br/>(inputs, targets, max_decode_length)
    
    GinConfig->>GinConfig: Apply command-line overrides<br/>(learning_rate=0.001)
    
    GinConfig->>Main: Return resolved configuration
    Main->>Main: Use configuration for training
```
**Diagram: Configuration Resolution Process**

The configuration loading follows this sequence:

1. **Base Configuration Loading**: The specified model configuration file (e.g., `byt5.base.gin`) is loaded first
2. **Include Resolution**: Any `include` directives load parent configurations (e.g., `t5.1.1.base.gin`)
3. **Parameter Overrides**: Model-specific parameters override base parameters
4. **Sequence Length Loading**: Task-specific sequence length files are loaded
5. **Command-line Overrides**: Parameters specified via `--gin_param` take highest precedence

**Sources:** [byt5/gin/models/byt5.base.gin:1](), high-level architecture diagram 1 and 3

## Model Architecture Configuration

Model architecture configurations define the transformer structure. Each size variant inherits from the base T5 configuration and overrides specific architectural parameters.

### Example: ByT5 Base Configuration

[byt5/gin/models/byt5.base.gin:1-8]()

```
include 'models/t5.1.1.base.gin'

# 582M params
encoder/transformer.make_layer_stack.num_layers = 18
decoder/transformer.make_layer_stack.num_layers = 6
d_model=1536
d_ff=3968
```

### Key Parameters

| Parameter | Description | Example Value (Base) |
|-----------|-------------|---------------------|
| `encoder/transformer.make_layer_stack.num_layers` | Number of encoder layers | 18 |
| `decoder/transformer.make_layer_stack.num_layers` | Number of decoder layers | 6 |
| `d_model` | Model dimension | 1536 |
| `d_ff` | Feed-forward dimension | 3968 |

The architecture follows an encoder-decoder transformer pattern with ByT5-specific layer distributions. See [Model Architecture Configurations](#5.2) for detailed specifications of all five size variants.

**Sources:** [byt5/gin/models/byt5.base.gin:1-8]()

## Sequence Length Configuration

Sequence length configurations specify the maximum lengths for inputs, targets, and decoding for each task. These values are determined through empirical analysis of dataset statistics.

### Configuration Methodology

The sequence length configuration follows a three-parameter approach documented in [byt5/gin/sequence_lengths/README.md:1-21]():

```mermaid
graph LR
    subgraph "Analysis Phase"
        RawData["Dataset<br/>(train/dev/test)"]
        GetStats["get_length_stats.py"]
        ComputeTarget["compute_target_length.py"]
    end
    
    subgraph "Calculation"
        P99["99th percentile length"]
        InputCalc["Input Length =<br/>1.1 × 99th percentile<br/>(rounded to power of 2)"]
        TargetCalc["Target Length =<br/>max packed length<br/>(100 samples)"]
        DecodeCalc["Max Decode Length =<br/>max dev/test target length"]
    end
    
    subgraph "Configuration File"
        GinFile["task.gin"]
        InputsParam["inputs length"]
        TargetsParam["targets length"]
        MaxDecodeParam["max_decode_length"]
    end
    
    RawData --> GetStats
    RawData --> ComputeTarget
    
    GetStats --> P99
    P99 --> InputCalc
    ComputeTarget --> TargetCalc
    RawData --> DecodeCalc
    
    InputCalc --> InputsParam
    TargetCalc --> TargetsParam
    DecodeCalc --> MaxDecodeParam
    
    InputsParam --> GinFile
    TargetsParam --> GinFile
    MaxDecodeParam --> GinFile
```
**Diagram: Sequence Length Configuration Determination Process**

### Configuration Rules

1. **Input Length** ([byt5/gin/sequence_lengths/README.md:3-8]()):
   - Set to a power of two
   - Larger than 1.1 × 99th percentile sequence length across train/dev/test
   - Exception: QA tasks (XQuAD, TyDiQA, MLQA) use 4096, as longer lengths don't improve performance

2. **Target Length** ([byt5/gin/sequence_lengths/README.md:12-14]()):
   - Affected by sequence packing
   - Determined by sampling 100 packed examples from train/valid/test
   - Set to the maximum packed target length observed

3. **Max Decode Length** ([byt5/gin/sequence_lengths/README.md:18-19]()):
   - Set to cover the maximum target length in dev/test sets
   - Ensures accurate metrics display on TensorBoard

See [Sequence Length Analysis Utilities](#5.1) for details on the analysis scripts and [Sequence Length Configurations](#5.3) for specific per-task settings.

**Sources:** [byt5/gin/sequence_lengths/README.md:1-21]()

## Usage in Training

Configurations are loaded during training execution through command-line flags:

```bash
# Pre-training example
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_file="models/byt5.large.gin" \
  --gin_param="MIXTURE_NAME='byt5_mc4'" \
  ...

# Fine-tuning example with sequence lengths
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_file="models/byt5.base.gin" \
  --gin_file="sequence_lengths/xnli.gin" \
  --gin_param="MIXTURE_NAME='byt5_xnli_zeroshot'" \
  --init_checkpoint="gs://t5-data/pretrained_models/byt5/base/model.ckpt-1000000" \
  ...
```

### Configuration Loading Order

| Order | Configuration Type | Example | Purpose |
|-------|-------------------|---------|---------|
| 1 | Model Architecture | `--gin_file="models/byt5.base.gin"` | Define transformer structure |
| 2 | Sequence Lengths (optional) | `--gin_file="sequence_lengths/xnli.gin"` | Set task-specific lengths |
| 3 | Runtime Overrides | `--gin_param="learning_rate=0.001"` | Override specific parameters |

Multiple `--gin_file` flags can be specified, and they are processed in order. Later files and `--gin_param` flags override earlier settings.

**Sources:** High-level architecture diagram 3, training workflow diagram

## Configuration Parameters Reference

### Model Parameters

Defined in `byt5/gin/models/*.gin` files:

- `encoder/transformer.make_layer_stack.num_layers`: Encoder layer count
- `decoder/transformer.make_layer_stack.num_layers`: Decoder layer count  
- `d_model`: Model hidden dimension
- `d_ff`: Feed-forward network dimension
- `num_heads`: Number of attention heads

### Sequence Length Parameters

Defined in `byt5/gin/sequence_lengths/*.gin` files:

- `inputs`: Maximum input sequence length
- `targets`: Maximum target sequence length  
- `max_decode_length`: Maximum length for beam search decoding

### Training Parameters

Can be overridden via `--gin_param`:

- `MIXTURE_NAME`: Task or mixture to train/fine-tune on
- `learning_rate`: Learning rate for optimization
- `train_steps`: Total number of training steps
- `batch_size`: Training batch size

**Sources:** [byt5/gin/models/byt5.base.gin:1-8](), [byt5/gin/sequence_lengths/README.md:1-21]()

## Configuration Best Practices

1. **Always specify model architecture**: Use one of the five predefined model configs (small, base, large, xl, xxl)

2. **Include sequence length configs for fine-tuning**: Task-specific sequence lengths optimize memory usage and performance

3. **Verify power-of-two input lengths**: Most efficient for TPU execution

4. **Use command-line overrides sparingly**: Prefer creating new `.gin` files for reproducible configurations

5. **Check compatibility**: Ensure sequence length configs match the task specified in `MIXTURE_NAME`

**Sources:** [byt5/gin/sequence_lengths/README.md:1-21](), high-level architecture diagrams

---

# Page: Sequence Length Analysis Utilities

# Sequence Length Analysis Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/compute_target_length.py](byt5/compute_target_length.py)
- [byt5/get_length_stats.py](byt5/get_length_stats.py)

</details>



## Purpose and Scope

This document describes the two utility scripts that analyze dataset statistics to determine optimal sequence length configurations for ByT5 training and fine-tuning. These utilities compute input lengths, target lengths, and maximum decode lengths by examining actual dataset examples.

For information about how the computed sequence lengths are used in model configurations, see [Sequence Length Configurations](#5.3). For details on model architecture parameters, see [Model Architecture Configurations](#5.2).

**Sources:** [byt5/get_length_stats.py:1-95](), [byt5/compute_target_length.py:1-97]()

---

## Overview

The ByT5 repository provides two analysis utilities that examine dataset characteristics to inform sequence length decisions:

| Utility | File | Importance | Purpose |
|---------|------|------------|---------|
| Length Statistics | `get_length_stats.py` | 8.00 | Computes 99th percentile input/target lengths for determining truncation points |
| Target Length Calculator | `compute_target_length.py` | 8.14 | Determines maximum target length when examples are packed at specified input length |

Both utilities operate on registered tasks and mixtures from the ByT5 data pipeline (see [Task Registry](#3.1)) and produce statistics that are manually incorporated into per-task Gin configuration files.

**Sources:** [byt5/get_length_stats.py:1-95](), [byt5/compute_target_length.py:1-97]()

---

## Architecture and Workflow

### Utility Usage Workflow

```mermaid
flowchart TB
    subgraph "Input Data"
        Task["Registered Task/Mixture<br/>(TaskRegistry or MixtureRegistry)"]
        Split["Dataset Split<br/>(train, validation, test)"]
    end
    
    subgraph "Analysis Utilities"
        GetStats["get_length_stats.py<br/>--task_or_mixture<br/>--split<br/>--num_samples"]
        ComputeTarget["compute_target_length.py<br/>--task_or_mixture<br/>--input_length<br/>--num_sample_examples"]
    end
    
    subgraph "Output Statistics"
        InputStats["Input Length Statistics<br/>• Min/Max lengths<br/>• 99th percentile<br/>• Recommended: 1.1 × 99th %ile"]
        TargetStats["Target Length Statistics<br/>• Max packed target length<br/>• Per-split maximums<br/>• Overall maximum"]
        MaxDecode["Max Decode Length<br/>(from dev/test splits)"]
    end
    
    subgraph "Configuration Files"
        GinConfig["Task-specific .gin file<br/>e.g., xnli.gin, tydiqa.gin<br/>Contains sequence_length params"]
    end
    
    Task --> GetStats
    Split --> GetStats
    Task --> ComputeTarget
    
    GetStats --> InputStats
    ComputeTarget --> TargetStats
    GetStats --> MaxDecode
    
    InputStats -.->|"Manual incorporation"| GinConfig
    TargetStats -.->|"Manual incorporation"| GinConfig
    MaxDecode -.->|"Manual incorporation"| GinConfig
```

**Diagram: Sequence Length Analysis Workflow** - Shows how utilities analyze registered tasks to produce statistics that inform configuration files.

**Sources:** [byt5/get_length_stats.py:50-88](), [byt5/compute_target_length.py:52-83]()

---

## get_length_stats.py

### Purpose

The `get_length_stats.py` utility computes length statistics for both inputs and targets across a dataset split. Its primary output is a recommended input length calculated as **1.1 × 99th percentile**, which provides a safe truncation point that captures most examples while avoiding extreme outliers that could cause out-of-memory errors.

**Sources:** [byt5/get_length_stats.py:15-20]()

### Command-Line Interface

```mermaid
flowchart LR
    subgraph "FLAGS"
        TaskMix["--task_or_mixture<br/>(required)<br/>Name of task or mixture"]
        Split["--split<br/>default: 'train'<br/>train | validation | test"]
        UseCached["--use_cached<br/>default: True<br/>Use cached dataset"]
        NumSamples["--num_samples<br/>default: None<br/>Sample size (None = all)"]
    end
    
    subgraph "Function Call"
        GetStats["get_stats()<br/>task_or_mixture, split"]
    end
    
    subgraph "Registry Lookup"
        TaskReg["TaskRegistry.get()"]
        MixReg["MixtureRegistry.get()"]
    end
    
    TaskMix --> GetStats
    Split --> GetStats
    UseCached --> GetStats
    NumSamples --> GetStats
    
    GetStats --> TaskReg
    GetStats --> MixReg
```

**Diagram: get_length_stats.py Command-Line Structure** - Shows the flags and function flow.

**Sources:** [byt5/get_length_stats.py:31-37](), [byt5/get_length_stats.py:50-64]()

### Implementation Details

#### Registry Lookup and Dataset Retrieval

The utility first resolves the task or mixture name through the SeqIO registry system:

[byt5/get_length_stats.py:58-69]()

```python
if task_or_mixture in t5.data.seqio.TaskRegistry.names():
    data = t5.data.seqio.TaskRegistry.get(task_or_mixture)
elif task_or_mixture in t5.data.seqio.MixtureRegistry.names():
    data = t5.data.seqio.MixtureRegistry.get(task_or_mixture)
else:
    raise ValueError(f"{task_or_mixture} {split} is not registered.")
```

The dataset is retrieved with maximum sequence lengths (`MAX_LENGH = int(10e8)` defined at [byt5/get_length_stats.py:39]()) to avoid any truncation during analysis.

**Sources:** [byt5/get_length_stats.py:39-69]()

#### Length Computation Algorithm

```mermaid
flowchart TD
    Dataset["tf.data.Dataset<br/>(untruncated)"]
    Sample["Optional: take(num_samples)"]
    Iterate["Iterate as NumPy"]
    
    subgraph "Per Example"
        ExtractInput["len(ex['inputs'])"]
        ExtractTarget["len(ex['targets'])"]
    end
    
    subgraph "Statistics"
        Sort["Sort lengths"]
        Compute99["99th percentile:<br/>lengths[len * 99 // 100]"]
        Recommend["1.1 × 99th percentile"]
    end
    
    Dataset --> Sample
    Sample --> Iterate
    Iterate --> ExtractInput
    Iterate --> ExtractTarget
    
    ExtractInput --> Sort
    ExtractTarget --> Sort
    Sort --> Compute99
    Compute99 --> Recommend
```

**Diagram: Length Statistics Computation Flow** - Shows how lengths are extracted and processed.

The core computation iterates through examples and tracks lengths:

[byt5/get_length_stats.py:74-78]()

```python
input_lengths, target_lengths = [], []
for ex in ds:
    input_lengths.append(len(ex["inputs"]))
    target_lengths.append(len(ex["targets"]))
recommend_input_length = 1.1 * get_perc_99_len(input_lengths)
```

The `get_perc_99_len()` function implements 99th percentile calculation:

[byt5/get_length_stats.py:42-47]()

```python
def get_perc_99_len(input_length):
  """Get 99 percentile sequence length."""
  lengths = sorted(input_length)
  perc_99 = len(input_length) * 99 // 100
  perc_99_len = lengths[perc_99]
  return perc_99_len
```

**Sources:** [byt5/get_length_stats.py:42-47](), [byt5/get_length_stats.py:74-86]()

#### Output Format

The utility prints comprehensive statistics to stdout:

[byt5/get_length_stats.py:80-87]()

```python
output = (f"Total # of examples in {split}: {len(input_lengths)}\n"
          f"Min input length: {min(input_lengths)}\n"
          f"Max input length: {max(input_lengths)}\n"
          f"1.1 * 99 percertile of length: {recommend_input_length}\n"
          f"Min target length: {min(target_lengths)}\n"
          f"Max target length: {max(target_lengths)}\n")
```

**Example Output:**
```
Get length statistics for byt5_xnli_dev_test.en train...
Total # of examples in train: 392702
Min input length: 28
Max input length: 2146
1.1 * 99 percertile of length: 714.4
Min target length: 9
Max target length: 17
```

**Sources:** [byt5/get_length_stats.py:80-87]()

### Usage Examples

**Analyze XNLI training set:**
```bash
python -m byt5.get_length_stats \
  --task_or_mixture=byt5_xnli_dev_test.en \
  --split=train \
  --use_cached=True
```

**Sample 1000 examples from TyDiQA:**
```bash
python -m byt5.get_length_stats \
  --task_or_mixture=byt5_tydiqa_train_dev \
  --split=validation \
  --num_samples=1000
```

**Analyze a mixture:**
```bash
python -m byt5.get_length_stats \
  --task_or_mixture=byt5_xnli_zeroshot \
  --split=train
```

**Sources:** [byt5/get_length_stats.py:31-37](), [byt5/get_length_stats.py:50-88]()

---

## compute_target_length.py

### Purpose

The `compute_target_length.py` utility determines the maximum target sequence length when examples are packed together at a specified input length. This is critical because packing multiple examples into a single sequence can significantly increase the target length beyond what individual examples would suggest. The utility's warning is explicit: "Use a target length much longer than you'd expect given the number of packed examples for the specified input length. Model will not learn well if target lengths are too small."

**Sources:** [byt5/compute_target_length.py:15-21]()

### Command-Line Interface

```mermaid
flowchart LR
    subgraph "FLAGS"
        TaskMix["--task_or_mixture<br/>(required)<br/>Task or mixture name"]
        InputLen["--input_length<br/>(required)<br/>Fixed input length"]
        NumSamples["--num_sample_examples<br/>default: 100<br/>Examples to analyze"]
        Vocab["--vocab<br/>(required)<br/>'mt5' or 'byt5'"]
        Splits["--splits<br/>default: 'train,dev,test'<br/>Comma-separated list"]
    end
    
    subgraph "Function Call"
        ComputeTarget["compute_target_length()<br/>task_or_mixture,<br/>input_len,<br/>num_sample_examples,<br/>vocab"]
    end
    
    subgraph "Vocabulary Lookup"
        ByteVocab["DEFAULT_BYTE_OUTPUT_FEATURES<br/>(from byt5.tasks)"]
        MT5Vocab["DEFAULT_OUTPUT_FEATURES<br/>(from mt5.tasks)"]
    end
    
    TaskMix --> ComputeTarget
    InputLen --> ComputeTarget
    NumSamples --> ComputeTarget
    Vocab --> ComputeTarget
    Splits --> ComputeTarget
    
    Vocab --> ByteVocab
    Vocab --> MT5Vocab
```

**Diagram: compute_target_length.py Command-Line Structure** - Shows flags and vocabulary selection.

**Sources:** [byt5/compute_target_length.py:33-40](), [byt5/compute_target_length.py:42-49]()

### Implementation Details

#### Vocabulary Configuration

The utility supports both ByT5 and mT5 vocabularies through a lookup table:

[byt5/compute_target_length.py:42-44]()

```python
VOCABS = {"byt5": byt5_tasks.DEFAULT_BYTE_OUTPUT_FEATURES,
          "mt5": mt5_tasks.DEFAULT_OUTPUT_FEATURES}
```

Split names are mapped to TensorFlow Datasets constants:

[byt5/compute_target_length.py:46-49]()

```python
SPLITS = {"train": tfds.Split.TRAIN,
          "dev": tfds.Split.VALIDATION,
          "test": tfds.Split.TEST}
```

**Sources:** [byt5/compute_target_length.py:42-49]()

#### Packed Dataset Analysis

```mermaid
flowchart TD
    TaskName["Task or Mixture Name"]
    
    subgraph "Per Split Analysis"
        CreateDS["mesh_train_dataset_fn()<br/>input_length=specified<br/>target_length=512 (dummy)"]
        Sample["take(num_sample_examples)"]
        Iterate["as_numpy_iterator()"]
        
        subgraph "Per Example"
            FindSegment["np.argmin(targets_segmentation)"]
            Explanation["First 0 in segmentation<br/>= packed target length"]
        end
        
        MaxLen["max(all_lengths)"]
    end
    
    AllSplits["Aggregate across splits"]
    OverallMax["Overall maximum"]
    
    TaskName --> CreateDS
    CreateDS --> Sample
    Sample --> Iterate
    Iterate --> FindSegment
    FindSegment --> Explanation
    Explanation --> MaxLen
    MaxLen --> AllSplits
    AllSplits --> OverallMax
```

**Diagram: Packed Target Length Calculation** - Shows how maximum packed target lengths are computed.

The core algorithm uses `mesh_train_dataset_fn()` to create a packed dataset:

[byt5/compute_target_length.py:66-71]()

```python
dummy_target_len = 512
ds = mesh_transformer.mesh_train_dataset_fn(
    task_or_mixture,
    sequence_length={"inputs": input_len, "targets": dummy_target_len},
    vocabulary=vocab,
    dataset_split=SPLITS[split])
```

The actual packed length is determined by finding the first `0` in the `targets_segmentation` tensor, which marks the end of actual data in the packed sequence:

[byt5/compute_target_length.py:74-76]()

```python
lengths = ([np.argmin(ex["targets_segmentation"])
            for ex in ds.as_numpy_iterator()])
target_lengths.append(np.max(lengths))
```

**Packing Mechanism:** When T5 packs multiple examples into a single training sequence, it uses segmentation tensors to mark boundaries. The `targets_segmentation` tensor contains `1` values for actual target tokens and `0` for padding. The position of the first `0` (found via `np.argmin()`) indicates the total length of all packed target sequences.

**Sources:** [byt5/compute_target_length.py:52-76]()

#### Output Format

The utility prints per-split and overall maximum target lengths:

[byt5/compute_target_length.py:78-82]()

```python
splits = FLAGS.splits + ["all"]
target_lengths = target_lengths + [np.max(target_lengths)]
for split, max_len in zip(splits, target_lengths):
  print(f"Max target length for {split} is: {max_len} .")
```

**Example Output:**
```
Max target length for train is: 189 .
Max target length for dev is: 172 .
Max target length for test is: 168 .
Max target length for all is: 189 .
```

**Sources:** [byt5/compute_target_length.py:78-82]()

### Usage Examples

**Compute target length for XNLI with 1024 input length:**
```bash
python -m byt5.compute_target_length \
  --task_or_mixture=byt5_xnli_dev_test.en \
  --input_length=1024 \
  --vocab=byt5 \
  --splits=train,dev,test \
  --num_sample_examples=100
```

**Analyze mT5 task:**
```bash
python -m byt5.compute_target_length \
  --task_or_mixture=mt5_xnli_train \
  --input_length=512 \
  --vocab=mt5 \
  --num_sample_examples=200
```

**Single split analysis:**
```bash
python -m byt5.compute_target_length \
  --task_or_mixture=byt5_tydiqa_train_dev \
  --input_length=2048 \
  --vocab=byt5 \
  --splits=train
```

**Sources:** [byt5/compute_target_length.py:33-40](), [byt5/compute_target_length.py:52-83]()

---

## Configuration Integration Workflow

### End-to-End Process

```mermaid
flowchart TB
    subgraph "Step 1: Analyze Input Lengths"
        AnalyzeInput["Run get_length_stats.py<br/>on train/dev/test splits"]
        InputRec["Recommended input length:<br/>1.1 × 99th percentile"]
    end
    
    subgraph "Step 2: Compute Target Lengths"
        ComputeTgt["Run compute_target_length.py<br/>with chosen input_length"]
        TgtMax["Max packed target length"]
    end
    
    subgraph "Step 3: Determine Max Decode"
        MaxDecodeCalc["Max target length from<br/>dev/test splits<br/>(from get_length_stats.py)"]
    end
    
    subgraph "Step 4: Create Configuration"
        GinFile["Create/update .gin file<br/>e.g., xnli.gin"]
        SeqLenParam["Set sequence_length param:<br/>{'inputs': input_len,<br/> 'targets': target_len}"]
        DecodeParam["Set max_decode_length param"]
    end
    
    subgraph "Step 5: Training"
        LoadConfig["mesh_transformer_main<br/>loads .gin file"]
        TrainModel["Training uses<br/>configured lengths"]
    end
    
    AnalyzeInput --> InputRec
    InputRec --> ComputeTgt
    ComputeTgt --> TgtMax
    AnalyzeInput --> MaxDecodeCalc
    
    InputRec --> GinFile
    TgtMax --> SeqLenParam
    MaxDecodeCalc --> DecodeParam
    
    GinFile --> SeqLenParam
    GinFile --> DecodeParam
    
    SeqLenParam --> LoadConfig
    DecodeParam --> LoadConfig
    LoadConfig --> TrainModel
```

**Diagram: Complete Configuration Workflow** - Shows the full process from analysis to training.

**Sources:** [byt5/get_length_stats.py:78-86](), [byt5/compute_target_length.py:52-83]()

### Configuration Decision Table

| Configuration Parameter | Source Utility | Calculation Method | Purpose |
|------------------------|----------------|-------------------|---------|
| Input Length | `get_length_stats.py` | `1.1 × 99th percentile` | Truncation point for input sequences |
| Target Length | `compute_target_length.py` | `max(packed_lengths)` | Maximum target length with packing |
| Max Decode Length | `get_length_stats.py` | `max(dev_target_lengths, test_target_lengths)` | Generation limit during evaluation |

**Example Configuration Generation:**

Given these analysis results:
- Input 99th percentile: 650 bytes → Recommended: **714 bytes** (1.1 × 650)
- Packed target max: **189 bytes**
- Dev/test max target: **172 bytes**

The resulting Gin configuration would be:
```gin
# Example task configuration
sequence_length = {'inputs': 714, 'targets': 189}
max_decode_length = 172
```

**Sources:** [byt5/get_length_stats.py:78-86](), [byt5/compute_target_length.py:78-82]()

---

## Design Rationale

### Why 1.1 × 99th Percentile?

The `1.1` multiplier on the 99th percentile serves two purposes:

1. **Coverage vs. Memory Trade-off:** The 99th percentile already excludes the longest 1% of examples, preventing extreme outliers from forcing unnecessarily large sequence lengths. The additional 10% buffer (1.1×) provides headroom to capture examples slightly beyond the 99th percentile without dramatically increasing memory requirements.

2. **OOM Prevention:** As noted in [byt5/get_length_stats.py:17-18](), truncating to this length helps avoid out-of-memory errors during training, especially on TPUs with fixed memory budgets.

**Sources:** [byt5/get_length_stats.py:17-18](), [byt5/get_length_stats.py:78]()

### Why Sample-Based Target Length?

The `compute_target_length.py` utility defaults to analyzing only 100 examples ([byt5/compute_target_length.py:36-37]()). This is sufficient because:

1. **Packing Variability:** The packing algorithm deterministically groups examples based on their lengths. Sampling 100 examples provides a representative view of worst-case packing scenarios.

2. **Computational Efficiency:** Analyzing the full dataset would be unnecessarily expensive since the maximum packed length typically appears in the first few hundred examples.

3. **Safety Margin:** The warning in [byt5/compute_target_length.py:17-19]() emphasizes choosing a "much longer" target length than expected, providing built-in safety margin.

**Sources:** [byt5/compute_target_length.py:17-21](), [byt5/compute_target_length.py:36-37]()

### Separate Dev/Test Max Decode Length

The maximum decode length is computed separately from training target length because:

1. **No Packing at Inference:** During evaluation, examples are processed individually without packing, so the relevant statistic is the longest individual example in dev/test sets.

2. **Generation Quality:** Setting `max_decode_length` too short would truncate model outputs prematurely, artificially lowering evaluation metrics.

**Sources:** [byt5/get_length_stats.py:74-86]()

---

## Limitations and Considerations

### Vocabulary-Specific Analysis

Both utilities are vocabulary-aware—byte-level tokenization (ByT5) produces different length distributions than subword tokenization (mT5). Always specify the correct `--vocab` parameter matching your intended model:

- ByT5: Longer sequences due to UTF-8 byte representation
- mT5: Shorter sequences due to subword compression

**Sources:** [byt5/compute_target_length.py:42-44]()

### Manual Configuration Transfer

The utilities output statistics to stdout; **there is no automatic configuration file generation**. Developers must manually:

1. Run the utilities
2. Review the printed statistics
3. Update or create Gin configuration files with appropriate values
4. Commit configuration changes to the repository

**Sources:** [byt5/get_length_stats.py:80-87](), [byt5/compute_target_length.py:78-82]()

### Cached vs. Uncached Analysis

The `--use_cached` flag in `get_length_stats.py` ([byt5/get_length_stats.py:34]()) controls whether to use SeqIO's cached preprocessed data. Cached data is faster but may not reflect recent changes to preprocessing functions. For new tasks or updated preprocessors, set `--use_cached=False` to ensure accurate statistics.

**Sources:** [byt5/get_length_stats.py:34](), [byt5/get_length_stats.py:68]()

---

## Summary

The sequence length analysis utilities form a critical part of the ByT5 configuration pipeline:

| Utility | Key Function | Primary Output |
|---------|--------------|----------------|
| `get_length_stats.py` | `get_stats()` | Recommended input length: `1.1 × 99th percentile` |
| `compute_target_length.py` | `compute_target_length()` | Maximum packed target length from sample |

These utilities must be run manually for each task, with results incorporated into task-specific Gin configuration files that are loaded during training and fine-tuning. The analysis ensures that sequence lengths are optimized for both memory efficiency and model performance, preventing out-of-memory errors while avoiding unnecessary truncation of examples.

**Sources:** [byt5/get_length_stats.py:1-95](), [byt5/compute_target_length.py:1-97]()

---

# Page: Model Architecture Configurations

# Model Architecture Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/gin/models/byt5.base.gin](byt5/gin/models/byt5.base.gin)
- [byt5/gin/models/byt5.large.gin](byt5/gin/models/byt5.large.gin)
- [byt5/gin/models/byt5.small.gin](byt5/gin/models/byt5.small.gin)
- [byt5/gin/models/byt5.xl.gin](byt5/gin/models/byt5.xl.gin)
- [byt5/gin/models/byt5.xxl.gin](byt5/gin/models/byt5.xxl.gin)

</details>



## Purpose and Scope

This document details the five model size variants of ByT5 (Small, Base, Large, XL, XXL) and their architectural parameters. Each variant is defined through a Gin configuration file that specifies the number of encoder/decoder layers and model dimensions. These configurations inherit from corresponding T5 1.1 base configurations and override specific parameters to create the ByT5 architecture.

For information about sequence length configurations used with these models, see [Sequence Length Configurations](#5.3). For guidance on selecting configurations during training and fine-tuning, see [Pre-training Workflow](#4.1) and [Fine-tuning Workflow](#4.2).

## Configuration File Structure

All ByT5 model configurations follow a consistent pattern: they include a corresponding T5 1.1 base configuration file and override four key parameters to define the ByT5 architecture. The configuration files are located in [`byt5/gin/models/`]().

```mermaid
graph TB
    subgraph "T5 1.1 Base Configurations"
        T5Small["t5.1.1.small.gin"]
        T5Base["t5.1.1.base.gin"]
        T5Large["t5.1.1.large.gin"]
        T5XL["t5.1.1.xl.gin"]
        T5XXL["t5.1.1.xxl.gin"]
    end
    
    subgraph "ByT5 Configurations"
        ByT5Small["byt5.small.gin<br/>300M params"]
        ByT5Base["byt5.base.gin<br/>582M params"]
        ByT5Large["byt5.large.gin<br/>1.23B params"]
        ByT5XL["byt5.xl.gin<br/>3.74B params"]
        ByT5XXL["byt5.xxl.gin<br/>12.9B params"]
    end
    
    T5Small -->|"include"| ByT5Small
    T5Base -->|"include"| ByT5Base
    T5Large -->|"include"| ByT5Large
    T5XL -->|"include"| ByT5XL
    T5XXL -->|"include"| ByT5XXL
    
    ByT5Small -->|"overrides"| Params1["encoder num_layers<br/>decoder num_layers<br/>d_model<br/>d_ff"]
    ByT5Base -->|"overrides"| Params2["encoder num_layers<br/>decoder num_layers<br/>d_model<br/>d_ff"]
    ByT5Large -->|"overrides"| Params3["encoder num_layers<br/>decoder num_layers<br/>d_model<br/>d_ff"]
    ByT5XL -->|"overrides"| Params4["encoder num_layers<br/>decoder num_layers<br/>d_model<br/>d_ff"]
    ByT5XXL -->|"overrides"| Params5["encoder num_layers<br/>decoder num_layers<br/>d_model<br/>d_ff"]
```

**Diagram: Configuration Inheritance Structure**

Each ByT5 configuration uses the `include` directive to inherit from a T5 1.1 base configuration, then overrides specific architectural parameters.

Sources: [byt5/gin/models/byt5.small.gin:1](), [byt5/gin/models/byt5.base.gin:1](), [byt5/gin/models/byt5.large.gin:1](), [byt5/gin/models/byt5.xl.gin:1](), [byt5/gin/models/byt5.xxl.gin:1]()

## Model Variants Overview

ByT5 provides five model sizes ranging from 300 million to 12.9 billion parameters:

| Model | Total Parameters | Encoder Layers | Decoder Layers | Model Dimension (`d_model`) | Feed-Forward Dimension (`d_ff`) | Configuration File |
|-------|-----------------|----------------|----------------|----------------------------|--------------------------------|-------------------|
| Small | 300M | 12 | 4 | 1472 | 3584 | `byt5.small.gin` |
| Base | 582M | 18 | 6 | 1536 | 3968 | `byt5.base.gin` |
| Large | 1.23B | 36 | 12 | 1536 | 3840 | `byt5.large.gin` |
| XL | 3.74B | 36 | 12 | 2560 | 6720 | `byt5.xl.gin` |
| XXL | 12.9B | 36 | 12 | 4672 | 12352 | `byt5.xxl.gin` |

Sources: [byt5/gin/models/byt5.small.gin:3-7](), [byt5/gin/models/byt5.base.gin:3-7](), [byt5/gin/models/byt5.large.gin:3-7](), [byt5/gin/models/byt5.xl.gin:3-7](), [byt5/gin/models/byt5.xxl.gin:3-7]()

## Architectural Parameters

Each model variant is defined by four key parameters that control the transformer architecture:

### encoder/transformer.make_layer_stack.num_layers

Specifies the number of transformer layers in the encoder. This parameter is scoped to the encoder using Gin's scoping mechanism (`encoder/`).

- **Small**: 12 layers
- **Base**: 18 layers
- **Large, XL, XXL**: 36 layers

Sources: [byt5/gin/models/byt5.small.gin:4](), [byt5/gin/models/byt5.base.gin:4](), [byt5/gin/models/byt5.large.gin:4](), [byt5/gin/models/byt5.xl.gin:4](), [byt5/gin/models/byt5.xxl.gin:4]()

### decoder/transformer.make_layer_stack.num_layers

Specifies the number of transformer layers in the decoder. This parameter is scoped to the decoder using Gin's scoping mechanism (`decoder/`).

- **Small**: 4 layers
- **Base**: 6 layers
- **Large, XL, XXL**: 12 layers

Sources: [byt5/gin/models/byt5.small.gin:5](), [byt5/gin/models/byt5.base.gin:5](), [byt5/gin/models/byt5.large.gin:5](), [byt5/gin/models/byt5.xl.gin:5](), [byt5/gin/models/byt5.xxl.gin:5]()

### d_model

Defines the hidden size (dimensionality) of the model's representations. This affects the size of embeddings, attention outputs, and layer outputs throughout the model.

- **Small**: 1472
- **Base**: 1536
- **Large**: 1536
- **XL**: 2560
- **XXL**: 4672

Sources: [byt5/gin/models/byt5.small.gin:6](), [byt5/gin/models/byt5.base.gin:6](), [byt5/gin/models/byt5.large.gin:6](), [byt5/gin/models/byt5.xl.gin:6](), [byt5/gin/models/byt5.xxl.gin:6]()

### d_ff

Defines the inner dimension of the feed-forward network (FFN) within each transformer layer. The FFN expands the representation to this dimension before projecting back to `d_model`.

- **Small**: 3584
- **Base**: 3968
- **Large**: 3840
- **XL**: 6720
- **XXL**: 12352

Sources: [byt5/gin/models/byt5.small.gin:7](), [byt5/gin/models/byt5.base.gin:7](), [byt5/gin/models/byt5.large.gin:7](), [byt5/gin/models/byt5.xl.gin:7](), [byt5/gin/models/byt5.xxl.gin:7]()

## Architecture Scaling Strategy

```mermaid
graph LR
    subgraph "Scaling Dimensions"
        Depth["Depth Scaling<br/>encoder/decoder layers"]
        Width["Width Scaling<br/>d_model dimension"]
        FFN["FFN Scaling<br/>d_ff dimension"]
    end
    
    subgraph "Small to Base"
        S1["12→18 encoder layers<br/>4→6 decoder layers"]
        S2["1472→1536 d_model"]
        S3["3584→3968 d_ff"]
    end
    
    subgraph "Base to Large"
        L1["18→36 encoder layers<br/>6→12 decoder layers"]
        L2["1536→1536 d_model<br/>no change"]
        L3["3968→3840 d_ff<br/>slight decrease"]
    end
    
    subgraph "Large to XL"
        X1["36→36 encoder layers<br/>12→12 decoder layers<br/>no change"]
        X2["1536→2560 d_model"]
        X3["3840→6720 d_ff"]
    end
    
    subgraph "XL to XXL"
        XX1["36→36 encoder layers<br/>12→12 decoder layers<br/>no change"]
        XX2["2560→4672 d_model"]
        XX3["6720→12352 d_ff"]
    end
    
    Depth --> S1
    Width --> S2
    FFN --> S3
    
    Depth --> L1
    Width --> L2
    FFN --> L3
    
    Depth --> X1
    Width --> X2
    FFN --> X3
    
    Depth --> XX1
    Width --> XX2
    FFN --> XX3
```

**Diagram: Model Scaling Strategy Across Variants**

The scaling strategy varies across model sizes:
- **Small to Base**: Increases both depth (layers) and width (dimensions)
- **Base to Large**: Primarily increases depth, keeps width relatively constant
- **Large to XL and XL to XXL**: Keeps depth constant, increases width significantly

Sources: All configuration files [byt5/gin/models/byt5.*.gin]()

## Encoder-Decoder Architecture

```mermaid
graph TB
    subgraph "ByT5 Model Architecture"
        Input["Input Bytes<br/>UTF-8 encoded"]
        
        subgraph "Encoder Stack"
            EncEmbed["Embedding Layer<br/>d_model dimensions"]
            EncLayers["encoder/transformer.make_layer_stack<br/>num_layers parameter"]
            EncFFN["Feed-Forward Networks<br/>d_ff dimensions"]
        end
        
        subgraph "Decoder Stack"
            DecEmbed["Embedding Layer<br/>d_model dimensions"]
            DecLayers["decoder/transformer.make_layer_stack<br/>num_layers parameter"]
            DecFFN["Feed-Forward Networks<br/>d_ff dimensions"]
            DecAttn["Cross-Attention<br/>to encoder outputs"]
        end
        
        Output["Output Bytes<br/>UTF-8 encoded"]
    end
    
    Input --> EncEmbed
    EncEmbed --> EncLayers
    EncLayers --> EncFFN
    
    EncFFN --> DecAttn
    DecEmbed --> DecLayers
    DecLayers --> DecFFN
    DecAttn --> DecFFN
    DecFFN --> Output
```

**Diagram: Encoder-Decoder Structure with Configuration Parameters**

The ByT5 architecture consists of separate encoder and decoder stacks. The encoder processes input bytes through `num_layers` transformer layers, while the decoder generates output bytes through its own set of layers with cross-attention to encoder outputs. Both stacks share the same `d_model` and `d_ff` dimensions.

Sources: [byt5/gin/models/byt5.small.gin:4-7](), [byt5/gin/models/byt5.base.gin:4-7](), [byt5/gin/models/byt5.large.gin:4-7](), [byt5/gin/models/byt5.xl.gin:4-7](), [byt5/gin/models/byt5.xxl.gin:4-7]()

## Configuration Parameter Relationships

The four architectural parameters have specific relationships that affect model capacity and performance:

### Encoder-to-Decoder Layer Ratio

All ByT5 models maintain a 3:1 ratio between encoder and decoder layers:

- **Small**: 12:4 = 3:1
- **Base**: 18:6 = 3:1
- **Large, XL, XXL**: 36:12 = 3:1

This ratio reflects the typical usage pattern where the encoder processes complex input sequences while the decoder generates outputs with guidance from encoder representations.

### Feed-Forward Expansion Ratio

The ratio of `d_ff` to `d_model` varies across models:

| Model | d_model | d_ff | Expansion Ratio |
|-------|---------|------|----------------|
| Small | 1472 | 3584 | 2.43× |
| Base | 1536 | 3968 | 2.58× |
| Large | 1536 | 3840 | 2.50× |
| XL | 2560 | 6720 | 2.63× |
| XXL | 4672 | 12352 | 2.64× |

The expansion ratio remains roughly between 2.4× and 2.6× across all model sizes, indicating a consistent architectural design principle.

Sources: [byt5/gin/models/byt5.small.gin:6-7](), [byt5/gin/models/byt5.base.gin:6-7](), [byt5/gin/models/byt5.large.gin:6-7](), [byt5/gin/models/byt5.xl.gin:6-7](), [byt5/gin/models/byt5.xxl.gin:6-7]()

## Usage in Training

These configuration files are loaded during training and fine-tuning using the `--gin_file` command-line argument. For example:

```bash
# Training with Base model
python -m t5.models.mesh_transformer_main \
  --gin_file="byt5/gin/models/byt5.base.gin" \
  --gin_file="byt5/gin/sequence_lengths/xnli.gin" \
  ...

# Training with XL model
python -m t5.models.mesh_transformer_main \
  --gin_file="byt5/gin/models/byt5.xl.gin" \
  --gin_file="byt5/gin/sequence_lengths/tydiqa.gin" \
  ...
```

Multiple Gin files can be specified, with later files overriding earlier ones. The model configuration is typically specified first, followed by task-specific sequence length configurations.

Sources: Context from training workflows (see [Pre-training Workflow](#4.1) and [Fine-tuning Workflow](#4.2))

## Pre-trained Checkpoint Locations

Pre-trained checkpoints for each model size are available in Google Cloud Storage:

```
gs://t5-data/pretrained_models/byt5/small/
gs://t5-data/pretrained_models/byt5/base/
gs://t5-data/pretrained_models/byt5/large/
gs://t5-data/pretrained_models/byt5/xl/
gs://t5-data/pretrained_models/byt5/xxl/
```

These checkpoints are pre-trained on the mC4 corpus and can be used for fine-tuning on downstream tasks. For checkpoint loading instructions, see [Fine-tuning Workflow](#4.2).

Sources: Context from system architecture diagrams

## Model Selection Guidelines

Choosing the appropriate model size involves trade-offs between performance, computational resources, and training time:

| Model | Recommended Use Case | TPU Requirements |
|-------|---------------------|------------------|
| Small | Quick experimentation, resource-constrained environments | Single TPU v3-8 |
| Base | Standard fine-tuning tasks, moderate resources | TPU v3-32 or v3-64 |
| Large | High-quality results on complex tasks | TPU v3-128 or v3-256 |
| XL | State-of-the-art performance on benchmarks | TPU v3-256 or larger |
| XXL | Maximum performance, research applications | TPU v3-512 or larger |

Larger models generally achieve better performance but require significantly more computational resources and longer training times. For most fine-tuning applications, the Base or Large models provide a good balance between quality and efficiency.

Sources: Inferred from parameter counts [byt5/gin/models/byt5.*.gin:3]() and system architecture context

---

# Page: Sequence Length Configurations

# Sequence Length Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/gin/sequence_lengths/README.md](byt5/gin/sequence_lengths/README.md)
- [byt5/gin/sequence_lengths/tydiqa.gin](byt5/gin/sequence_lengths/tydiqa.gin)
- [byt5/gin/sequence_lengths/xnli.gin](byt5/gin/sequence_lengths/xnli.gin)

</details>



## Purpose and Scope

This page documents the per-task sequence length configuration files that define input lengths, target lengths, and maximum decode lengths for each task in the ByT5 system. These configurations are generated based on dataset statistics and are stored as Gin configuration files in [byt5/gin/sequence_lengths/](). 

For information about the utilities that analyze datasets to determine these values, see [Sequence Length Analysis Utilities](#5.1). For information about model architecture configurations, see [Model Architecture Configurations](#5.2).

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20]()

## Overview

Sequence length configurations define three critical parameters for each task:

| Parameter | Purpose | Configured Via |
|-----------|---------|----------------|
| `inputs` | Maximum number of bytes in the input sequence | `utils.run.sequence_length['inputs']` |
| `targets` | Maximum number of bytes in the target sequence | `utils.run.sequence_length['targets']` |
| Max Decode Length | Maximum length for generation during evaluation | Task-specific metric configuration |

These configurations are task-specific because different benchmarks have vastly different sequence length distributions. For example, natural language inference tasks (XNLI) have short inputs (~2048 bytes) while question answering tasks (TyDiQA) require much longer contexts (4096 bytes).

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20](), [byt5/gin/sequence_lengths/xnli.gin:1-3](), [byt5/gin/sequence_lengths/tydiqa.gin:1-3]()

## Configuration Methodology

The following diagram illustrates how sequence length configurations are determined:

### Diagram: Sequence Length Configuration Process

```mermaid
flowchart TD
    subgraph Analysis["Analysis Phase (Section 5.1)"]
        RawDataset["Raw Dataset<br/>train/dev/test splits"]
        GetStats["get_length_stats.py"]
        ComputeTarget["compute_target_length.py"]
        
        RawDataset -->|"analyze all splits"| GetStats
        RawDataset -->|"sample 100 examples"| ComputeTarget
    end
    
    subgraph Calculations["Statistical Calculations"]
        P99["99th Percentile Length<br/>from train/dev/test"]
        Safety["Apply 1.1x Safety Factor"]
        RoundUp["Round Up to Power of 2"]
        
        MaxPacked["Max Packed Target Length<br/>from 100 samples"]
        MaxDevTest["Max Target Length<br/>from dev/test"]
        
        GetStats --> P99
        P99 --> Safety
        Safety --> RoundUp
        
        ComputeTarget --> MaxPacked
        RawDataset --> MaxDevTest
    end
    
    subgraph Output["Configuration Output"]
        InputsParam["utils.run.sequence_length<br/>{'inputs': 2048}"]
        TargetsParam["utils.run.sequence_length<br/>{'targets': 56}"]
        MaxDecode["max_decode_length<br/>in task metrics"]
        
        RoundUp --> InputsParam
        MaxPacked --> TargetsParam
        MaxDevTest --> MaxDecode
    end
    
    subgraph GinFiles["Gin Configuration Files"]
        TaskGin["byt5/gin/sequence_lengths/<br/>{task_name}.gin"]
        
        InputsParam --> TaskGin
        TargetsParam --> TaskGin
    end
```

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20]()

### Input Length Determination

Input lengths are calculated using the following algorithm:

1. Calculate the 99th percentile sequence length across all train, dev, and test splits
2. Multiply by 1.1 to provide a safety margin (accommodates 99% of examples with buffer)
3. Round up to the nearest power of 2 for efficient memory allocation

```
input_length = round_to_power_of_2(1.1 × percentile_99(train ∪ dev ∪ test))
```

**Exception for QA Tasks:** Question answering tasks (XQuAD, TyDiQA, MLQA) use a fixed input length of 4096 bytes. Although `1.1 × 99th percentile` exceeds 4096 for these tasks, empirical testing showed no performance improvement beyond 4096 bytes.

**Sources:** [byt5/gin/sequence_lengths/README.md:3-8]()

### Target Length Determination

Target lengths account for sequence packing, which combines multiple examples into a single training batch. The process:

1. Sample 100 packed examples from each of train, valid, and test splits
2. Measure the target length of each packed example
3. Take the maximum observed packed target length across all 300 samples

This ensures that target lengths accommodate the worst-case packing scenario during training.

**Sources:** [byt5/gin/sequence_lengths/README.md:12-16]()

### Max Decode Length Configuration

The maximum decode length is set to cover the longest target sequence observed in the dev and test sets. This ensures accurate metric calculation on TensorBoard during evaluation, as no predictions will be truncated prematurely.

**Sources:** [byt5/gin/sequence_lengths/README.md:18-19]()

## Configuration File Format

Sequence length configuration files are Gin files located in [byt5/gin/sequence_lengths/](). Each file configures a single task or set of related tasks.

### Diagram: Gin Configuration File Structure

```mermaid
classDiagram
    class GinConfigFile {
        +string filename
        +dict sequence_length
    }
    
    class SequenceLengthDict {
        +int inputs
        +int targets
    }
    
    class MeshTransformerMain {
        +load_gin_config()
        +run_training()
    }
    
    class UtilsRun {
        +dict sequence_length
    }
    
    GinConfigFile --> SequenceLengthDict : "defines"
    SequenceLengthDict --> UtilsRun : "sets via<br/>utils.run.sequence_length"
    MeshTransformerMain --> GinConfigFile : "loads via<br/>--gin_file flag"
    MeshTransformerMain --> UtilsRun : "uses during<br/>dataset creation"
```

**Sources:** [byt5/gin/sequence_lengths/xnli.gin:1-3](), [byt5/gin/sequence_lengths/tydiqa.gin:1-3]()

### File Naming Convention

Configuration files follow the pattern `{task_name}.gin` where `task_name` corresponds to the task or mixture name used in training commands.

Examples:
- `xnli.gin` - Configuration for XNLI tasks
- `tydiqa.gin` - Configuration for TyDiQA tasks
- `paws.gin` - Configuration for PAWS-X tasks

## Configuration Examples

The following table shows representative sequence length configurations across different task categories:

| Task Category | Example Task | Inputs | Targets | Rationale |
|---------------|-------------|--------|---------|-----------|
| Natural Language Inference | XNLI | 2048 | 56 | Short premise/hypothesis pairs with single-token labels |
| Question Answering | TyDiQA | 4096 | 512 | Long context passages with extractive answers |
| Question Answering | XQuAD | 4096 | varies | Similar to TyDiQA, requires long context |
| Paraphrase Detection | PAWS-X | ~2048 | ~8 | Short sentence pairs with binary labels |

**Sources:** [byt5/gin/sequence_lengths/xnli.gin:1-3](), [byt5/gin/sequence_lengths/tydiqa.gin:1-3]()

### Example: XNLI Configuration

The XNLI configuration file demonstrates a typical setup for a natural language inference task:

```gin
# -*-Python-*-
utils.run.sequence_length = {'inputs': 2048, 'targets': 56}
```

- **Inputs (2048 bytes):** Accommodates premise and hypothesis texts formatted with task-specific prefixes
- **Targets (56 bytes):** Covers the label text (e.g., "entailment", "contradiction", "neutral") with packing overhead

**Sources:** [byt5/gin/sequence_lengths/xnli.gin:1-3]()

### Example: TyDiQA Configuration

The TyDiQA configuration shows settings for extractive question answering:

```gin
# -*-Python-*-
utils.run.sequence_length = {'inputs': 4096, 'targets': 512}
```

- **Inputs (4096 bytes):** Fixed length for long context passages despite higher 99th percentile (empirically optimal)
- **Targets (512 bytes):** Accommodates extractive answers which can be lengthy spans from the passage

**Sources:** [byt5/gin/sequence_lengths/tydiqa.gin:1-3]()

## Relationship to Training Pipeline

The following diagram shows how sequence length configurations integrate with the training workflow:

### Diagram: Sequence Length Configuration Integration

```mermaid
sequenceDiagram
    participant User
    participant CLI as "Command Line"
    participant Main as "mesh_transformer_main"
    participant Gin as "Gin Configuration System"
    participant Tasks as "byt5.tasks"
    participant Dataset as "tf.data.Dataset"
    
    User->>CLI: "--gin_file=byt5/gin/sequence_lengths/xnli.gin"
    CLI->>Main: Launch training
    Main->>Gin: Load xnli.gin
    
    rect rgb(240, 240, 240)
        Note over Gin: Parse Configuration
        Gin->>Gin: utils.run.sequence_length =<br/>{'inputs': 2048, 'targets': 56}
    end
    
    Main->>Tasks: Import task definitions
    Tasks->>Main: Return task registry
    
    Main->>Dataset: Create dataset with sequence_length
    
    rect rgb(240, 240, 240)
        Note over Dataset: Apply Sequence Constraints
        Dataset->>Dataset: Truncate inputs to 2048 bytes
        Dataset->>Dataset: Truncate targets to 56 bytes
        Dataset->>Dataset: Pad to fixed length
    end
    
    Dataset->>Main: Return batched examples
    Main->>Main: Execute training step
```

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20]()

### Loading Multiple Configurations

During training, users can load multiple Gin configuration files to combine model architecture settings with task-specific sequence lengths:

```bash
--gin_file="models/byt5.large.gin" \
--gin_file="byt5/gin/sequence_lengths/xnli.gin"
```

The Gin system merges these configurations, with later files overriding earlier settings for the same parameters.

## Sequence Length Configuration Files

The [byt5/gin/sequence_lengths/]() directory contains configuration files for all supported tasks. These files are organized by task name and can be referenced in training commands using the `--gin_file` flag.

Common configuration files include:
- XNLI tasks: `xnli.gin`
- TyDiQA tasks: `tydiqa.gin`
- XQuAD tasks: `xquad.gin`
- MLQA tasks: `mlqa.gin`
- PAWS-X tasks: `paws.gin`
- SuperGLUE tasks: `superglue_{task}.gin`
- WMT translation tasks: `wmt_{language_pair}.gin`

Each file follows the format shown in the examples above, defining the `utils.run.sequence_length` dictionary with task-appropriate values.

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20]()

## Best Practices

When configuring sequence lengths for new tasks:

1. **Always analyze dataset statistics first** - Use `get_length_stats.py` and `compute_target_length.py` rather than guessing (see [Sequence Length Analysis Utilities](#5.1))

2. **Use powers of 2 for input lengths** - Enables efficient memory allocation and tensor operations (e.g., 1024, 2048, 4096)

3. **Account for task-specific formatting** - Input lengths must include task prompts, prefixes, and any delimiter tokens

4. **Consider packing overhead** - Target lengths must accommodate the worst-case packed example, not just single examples

5. **Validate with empirical testing** - If performance plateaus before reaching theoretical optimal length (as with QA tasks at 4096), use the empirically optimal value

6. **Ensure max decode length coverage** - Set max decode length to at least the maximum target length in dev/test sets for accurate evaluation metrics

**Sources:** [byt5/gin/sequence_lengths/README.md:1-20]()

---

# Page: Evaluation System

# Evaluation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/metrics.py](byt5/metrics.py)
- [byt5/metrics_test.py](byt5/metrics_test.py)

</details>



## Purpose and Scope

This document provides an overview of the evaluation system used to assess ByT5 model performance on downstream tasks. The evaluation system consists of custom metric implementations for byte-level model evaluation and a comprehensive testing infrastructure to ensure metric correctness.

This page covers the overall evaluation architecture and how metrics integrate with the task registry. For detailed documentation of individual metric implementations, see [Metrics Implementation](#6.1). For information about metric validation and testing, see [Metrics Testing](#6.2). For information about how tasks use these metrics, see [Task Registry](#3.1).

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

## Overview

The evaluation system provides three primary metrics optimized for character-level and byte-level text generation:

| Metric | Function | Use Case | Normalization |
|--------|----------|----------|---------------|
| **CER** | `cer()` | Grapheme-to-phoneme, morphological inflection | None |
| **BLEU-1** | `bleu1()` | Question answering (TweetQA) | Text normalization |
| **ROUGE** | `rouge()` | Summarization, question answering | Text normalization |

These metrics are registered with tasks in the task registry and are automatically computed during evaluation. The evaluation system is distinct from standard T5 metrics in that it provides byte-level and character-level evaluations suitable for tokenizer-free models.

**Sources:** [byt5/metrics.py:15-123]()

## System Architecture

The following diagram shows how the evaluation system integrates with the broader ByT5 architecture:

**Evaluation System Integration Architecture**

```mermaid
graph TB
    subgraph "Task Registration Layer"
        TaskRegistry["seqio.TaskRegistry"]
        Tasks["byt5/tasks.py<br/>Task definitions"]
        Sigmorphon["byt5/sigmorphon.py<br/>SIGMORPHON tasks"]
    end
    
    subgraph "Evaluation System"
        MetricsModule["byt5/metrics.py"]
        CER["cer()<br/>Character Error Rate"]
        BLEU1["bleu1()<br/>BLEU-1 with normalization"]
        ROUGE["rouge()<br/>ROUGE with normalization"]
        NormalizeText["_normalize_text()<br/>Text preprocessing"]
    end
    
    subgraph "Testing Infrastructure"
        MetricsTest["byt5/metrics_test.py"]
        CERTest["test_edit_distance()"]
        BLEU1Test["test_bleu1_full_match()<br/>test_bleu1_no_full_match()"]
        ROUGETest["test_rouge_full_match()<br/>test_rouge_no_match()"]
        NormTest["test_normalize_text()"]
    end
    
    subgraph "External Dependencies"
        NLTK["nltk.edit_distance<br/>nltk.translate.bleu_score"]
        T5Metrics["t5.evaluation.metrics.rouge"]
    end
    
    Tasks -->|"registers with<br/>metric_fns parameter"| TaskRegistry
    Sigmorphon -->|"registers with<br/>metric_fns parameter"| TaskRegistry
    
    TaskRegistry -->|"calls during evaluation"| MetricsModule
    
    MetricsModule --> CER
    MetricsModule --> BLEU1
    MetricsModule --> ROUGE
    
    BLEU1 --> NormalizeText
    ROUGE --> NormalizeText
    
    CER --> NLTK
    BLEU1 --> NLTK
    ROUGE --> T5Metrics
    
    MetricsTest --> CERTest
    MetricsTest --> BLEU1Test
    MetricsTest --> ROUGETest
    MetricsTest --> NormTest
    
    CERTest -.->|"validates"| CER
    BLEU1Test -.->|"validates"| BLEU1
    ROUGETest -.->|"validates"| ROUGE
    NormTest -.->|"validates"| NormalizeText
```

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

## Metric Function Signatures

All evaluation metrics in the ByT5 system follow a consistent signature pattern:

**Metric Function Interface**

```mermaid
graph LR
    Input["targets: list[str]<br/>predictions: list[str]"]
    Function["Metric Function<br/>cer() / bleu1() / rouge()"]
    Output["dict[str, float]<br/>{'metric_name': value}"]
    
    Input --> Function
    Function --> Output
```

Each metric function accepts two arguments:
- `targets`: List of reference strings (ground truth)
- `predictions`: List of model-generated strings

Each function returns a dictionary with metric names as keys and scores as values. This allows multiple related metrics to be returned from a single function call (e.g., `rouge()` returns `rouge1`, `rouge2`, and `rougeLsum`).

**Sources:** [byt5/metrics.py:26-123]()

## Character Error Rate (CER)

The Character Error Rate metric is the primary evaluation metric for character-level generation tasks such as grapheme-to-phoneme conversion and morphological inflection.

### Computation Method

CER is calculated as:

```
CER = (Total Edit Distance) / (Total Target Characters)
```

Where edit distance is computed using the Levenshtein distance algorithm via `nltk.edit_distance()`. The metric aggregates across all examples in the evaluation set.

### Implementation Flow

**CER Calculation Flow**

```mermaid
flowchart TD
    Start["cer(targets, predictions)"]
    Init["Initialize:<br/>total_characters = 0<br/>total_edit_distance = 0"]
    Loop["For each target, prediction pair"]
    EditDist["Compute edit distance:<br/>nltk.edit_distance(target, prediction)"]
    Accumulate["Accumulate:<br/>total_edit_distance += distance<br/>total_characters += len(target)"]
    Check{"More pairs?"}
    Compute["CER = total_edit_distance / total_characters"]
    Return["Return {'cer': float(CER)}"]
    
    Start --> Init
    Init --> Loop
    Loop --> EditDist
    EditDist --> Accumulate
    Accumulate --> Check
    Check -->|"Yes"| Loop
    Check -->|"No"| Compute
    Compute --> Return
```

**Sources:** [byt5/metrics.py:26-56]()

## BLEU-1 with Normalization

The BLEU-1 metric is used specifically for the TweetQA task, with special text normalization adapted from the TweetQA paper.

### Normalization Pipeline

The `_normalize_text()` function performs the following transformations:

| Step | Operation | Example |
|------|-----------|---------|
| 1. Lowercase | Convert to lowercase | `"THIS"` → `"this"` |
| 2. Remove Punctuation | Strip all punctuation | `"string!"` → `"string"` |
| 3. Remove Articles | Remove "a", "an", "the" | `"a string"` → `"string"` |
| 4. Fix Whitespace | Collapse multiple spaces | `"this  is"` → `"this is"` |

**Text Normalization Process**

```mermaid
flowchart LR
    Input["Raw text:<br/>'THIS is a string!'"]
    Lower["Lowercase:<br/>'this is a string!'"]
    Punct["Remove punctuation:<br/>'this is a string'"]
    Articles["Remove articles:<br/>'this is string'"]
    Space["Fix whitespace:<br/>'this is string'"]
    Output["Normalized text"]
    
    Input --> Lower
    Lower --> Punct
    Punct --> Articles
    Articles --> Space
    Space --> Output
```

After normalization, BLEU-1 is computed using `nltk.translate.bleu_score.sentence_bleu()` with weights set to `(1, 0, 0, 0)` to count only unigrams.

**Sources:** [byt5/metrics.py:58-106]()

## ROUGE Metrics

The ROUGE metrics (`rouge1`, `rouge2`, `rougeLsum`) are used for summarization and some question-answering tasks. The implementation applies the same text normalization as BLEU-1, then delegates to T5's standard ROUGE implementation.

### Delegation to T5 Metrics

```mermaid
graph LR
    Input["targets, predictions"]
    Normalize["Apply _normalize_text()<br/>to all inputs"]
    T5Rouge["t5.evaluation.metrics.rouge()"]
    Output["{'rouge1': float,<br/>'rouge2': float,<br/>'rougeLsum': float}"]
    
    Input --> Normalize
    Normalize --> T5Rouge
    T5Rouge --> Output
```

The normalization ensures consistent evaluation by removing superficial differences (capitalization, punctuation, articles) that should not affect semantic equivalence.

**Sources:** [byt5/metrics.py:109-123]()

## Integration with Task Registry

Metrics are registered with tasks through the `metric_fns` parameter in task registration. The following table shows typical metric assignments:

| Task Type | Metric Function | Example Tasks |
|-----------|----------------|---------------|
| Grapheme-to-Phoneme | `[metrics.cer]` | SIGMORPHON G2P tasks |
| Morphological Inflection | `[metrics.cer]` | SIGMORPHON inflection tasks |
| Question Answering (TweetQA) | `[metrics.bleu1]` | TweetQA task |
| Summarization | `[metrics.rouge]` | XSum, CNN/DailyMail |
| Question Answering (Other) | `[t5_metrics.squad]` | SQuAD, XQuAD, MLQA |
| Natural Language Inference | `[t5_metrics.accuracy]` | XNLI, PAWS-X |

**Task-Metric Registration Pattern**

```mermaid
graph TB
    TaskDef["Task Definition in tasks.py"]
    MetricParam["metric_fns parameter"]
    MetricsList["List of metric functions"]
    CERFunc["metrics.cer"]
    BLEU1Func["metrics.bleu1"]
    ROUGEFunc["metrics.rouge"]
    T5Metrics["t5_metrics.accuracy<br/>t5_metrics.squad<br/>etc."]
    
    TaskDef --> MetricParam
    MetricParam --> MetricsList
    MetricsList --> CERFunc
    MetricsList --> BLEU1Func
    MetricsList --> ROUGEFunc
    MetricsList --> T5Metrics
    
    SeqIO["seqio.TaskRegistry.add()"]
    Evaluation["Automatic evaluation<br/>during training/fine-tuning"]
    
    MetricsList --> SeqIO
    SeqIO --> Evaluation
```

When a task is evaluated, the task registry automatically applies the registered metric functions to the model predictions and target outputs.

**Sources:** [byt5/metrics.py:1-123]()

## Testing Infrastructure

The evaluation system includes comprehensive unit tests to validate metric correctness. Each metric has dedicated test cases covering edge cases and normalization behavior.

### Test Coverage Matrix

| Metric | Test Functions | Coverage |
|--------|---------------|----------|
| **CER** | `test_edit_distance()` | Multi-example aggregation, edit distance calculation |
| **BLEU-1** | `test_bleu1_full_match()`<br/>`test_bleu1_no_full_match()` | Normalization effects, full matches, partial matches |
| **ROUGE** | `test_rouge_full_match()`<br/>`test_rouge_no_match()` | Normalization effects, full matches, empty predictions |
| **Normalization** | `test_normalize_text()` | Lowercase, punctuation removal, article removal, whitespace |

### Test Execution Flow

**Metrics Test Suite Architecture**

```mermaid
graph TB
    TestSuite["MetricsTest class<br/>(absltest.TestCase)"]
    
    subgraph "CER Tests"
        EditDistTest["test_edit_distance()"]
        EditDistLogic["Validates:<br/>7 edits / 10 chars = 0.7"]
    end
    
    subgraph "BLEU-1 Tests"
        FullMatch["test_bleu1_full_match()"]
        NoFullMatch["test_bleu1_no_full_match()"]
        BLEU1Logic["Validates:<br/>Normalization → 100.0<br/>Partial match → 75.0"]
    end
    
    subgraph "ROUGE Tests"
        RougeMatch["test_rouge_full_match()"]
        RougeNoMatch["test_rouge_no_match()"]
        RougeLogic["Validates:<br/>All metrics → 100<br/>Empty pred → 0.0"]
    end
    
    subgraph "Normalization Tests"
        NormTest["test_normalize_text()"]
        NormLogic["Validates:<br/>All transformations"]
    end
    
    TestSuite --> EditDistTest
    TestSuite --> FullMatch
    TestSuite --> NoFullMatch
    TestSuite --> RougeMatch
    TestSuite --> RougeNoMatch
    TestSuite --> NormTest
    
    EditDistTest --> EditDistLogic
    FullMatch --> BLEU1Logic
    NoFullMatch --> BLEU1Logic
    RougeMatch --> RougeLogic
    RougeNoMatch --> RougeLogic
    NormTest --> NormLogic
```

**Sources:** [byt5/metrics_test.py:1-76]()

## Execution Context

Metrics are executed in two primary contexts:

1. **During Training/Fine-tuning**: Metrics are computed on validation/test sets at evaluation steps specified by the training configuration
2. **Standalone Evaluation**: Metrics can be computed on saved predictions using the task registry evaluation infrastructure

The metrics are designed to handle batch evaluation efficiently, processing lists of predictions and targets rather than individual examples.

**Sources:** [byt5/metrics.py:1-123]()

## Summary

The ByT5 evaluation system provides three specialized metrics for byte-level model evaluation:

- **CER**: Character-level accuracy for generation tasks without normalization
- **BLEU-1**: Normalized unigram precision for question answering
- **ROUGE**: Normalized recall-oriented scoring for summarization

All metrics follow a consistent interface pattern and are integrated with the task registry through the `metric_fns` parameter. The testing infrastructure ensures metric correctness through comprehensive unit tests covering edge cases and normalization behavior.

For implementation details and code examples, see [Metrics Implementation](#6.1). For test case specifications, see [Metrics Testing](#6.2).

**Sources:** [byt5/metrics.py:1-123](), [byt5/metrics_test.py:1-76]()

---

# Page: Metrics Implementation

# Metrics Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/metrics.py](byt5/metrics.py)

</details>



## Purpose and Scope

This document provides detailed technical documentation of the evaluation metrics implemented in the ByT5 repository. The metrics system consists of three primary metric functions—Character Error Rate (CER), BLEU-1, and ROUGE—that are used to evaluate model performance across various tasks, particularly those involving morphological inflection, grapheme-to-phoneme conversion, and question answering.

For information about how these metrics are tested and validated, see [Metrics Testing](#6.2). For information about how metrics are integrated into task definitions, see [Task Registry (tasks.py)](#3.1).

**Sources:** [byt5/metrics.py:1-123]()

---

## Overview

The metrics system is implemented in a single module that provides three metric functions, each designed for specific evaluation scenarios:

| Metric | Function | Primary Use Case | Return Value |
|--------|----------|------------------|--------------|
| Character Error Rate | `cer()` | Morphological inflection, G2P conversion | `{'cer': float}` |
| BLEU-1 | `bleu1()` | Question answering (TweetQA) | `{'bleu1': float}` |
| ROUGE | `rouge()` | Summarization, question answering | `{'rouge1': float, 'rouge2': float, 'rougeLsum': float}` |

All metrics operate on lists of target strings and prediction strings, computing aggregate scores across the entire evaluation set.

**Sources:** [byt5/metrics.py:15-123]()

---

## Metrics in the Evaluation Pipeline

```mermaid
graph TB
    subgraph "Task Definition"
        TaskReg["seqio.TaskRegistry.add()<br/>task registration"]
        MetricParam["metric_fns parameter<br/>specifies evaluation metrics"]
    end
    
    subgraph "Model Inference"
        Model["ByT5 Model"]
        Predictions["predictions: List[str]"]
        Targets["targets: List[str]"]
    end
    
    subgraph "Metrics Module (byt5/metrics.py)"
        CER["cer(targets, predictions)"]
        BLEU1["bleu1(targets, predictions)"]
        ROUGE["rouge(targets, predictions)"]
        Normalize["_normalize_text(text)"]
    end
    
    subgraph "Output"
        CERResult["{'cer': float}"]
        BLEU1Result["{'bleu1': float}"]
        ROUGEResult["{'rouge1': float,<br/>'rouge2': float,<br/>'rougeLsum': float}"]
    end
    
    TaskReg -->|defines| MetricParam
    Model -->|generates| Predictions
    Model -->|compared to| Targets
    
    Predictions -->|input| CER
    Targets -->|input| CER
    Predictions -->|input| BLEU1
    Targets -->|input| BLEU1
    Predictions -->|input| ROUGE
    Targets -->|input| ROUGE
    
    BLEU1 -->|uses| Normalize
    ROUGE -->|uses| Normalize
    
    CER -->|returns| CERResult
    BLEU1 -->|returns| BLEU1Result
    ROUGE -->|returns| ROUGEResult
```

**Diagram: Metrics Integration in Task Evaluation**

The metrics are registered as part of task definitions through the `metric_fns` parameter. During evaluation, model predictions are compared against target references using the specified metric functions.

**Sources:** [byt5/metrics.py:26-122]()

---

## Character Error Rate (CER)

### Implementation

The `cer()` function computes the Character Error Rate, which measures the accuracy of character-level predictions. It is particularly suited for tasks where individual character accuracy is critical, such as morphological inflection and grapheme-to-phoneme conversion.

**Function Signature:**
```python
def cer(targets, predictions)
```

**Location:** [byt5/metrics.py:26-55]()

### Calculation Method

```mermaid
graph LR
    subgraph "Input"
        T["targets: List[str]<br/>e.g., ['abc', 'aa']"]
        P["predictions: List[str]<br/>e.g., ['abd', 'a']"]
    end
    
    subgraph "Processing Loop"
        Pair["For each (target, prediction) pair"]
        EditDist["nltk.edit_distance(target, prediction)"]
        AccumEdit["total_edit_distance += edit_dist"]
        AccumLen["total_characters += len(target)"]
    end
    
    subgraph "Calculation"
        Divide["CER = total_edit_distance / total_characters"]
    end
    
    subgraph "Output"
        Result["{'cer': 0.4}"]
    end
    
    T --> Pair
    P --> Pair
    Pair --> EditDist
    EditDist --> AccumEdit
    Pair --> AccumLen
    AccumEdit --> Divide
    AccumLen --> Divide
    Divide --> Result
```

**Diagram: CER Calculation Flow**

### Algorithm Details

The CER calculation uses the following process:

1. **Levenshtein Distance Computation**: For each (target, prediction) pair, compute the minimum edit distance using `nltk.edit_distance()`. This function calculates the minimum number of single-character edits (insertions, deletions, substitutions) required to transform the prediction into the target.

2. **Accumulation**: Sum the edit distances across all pairs and sum the lengths of all target strings.

3. **Normalization**: Divide the total edit distance by the total number of characters in all targets.

**Example Calculation:**
- Targets: `["abc", "aa"]`
- Predictions: `["abd", "a"]`
- Edit distance for "abc" → "abd": 1 (substitution of 'c' to 'd')
- Edit distance for "aa" → "a": 1 (deletion of one 'a')
- Total edit distance: 1 + 1 = 2
- Total characters in targets: 3 + 2 = 5
- CER: 2 / 5 = 0.4

**Implementation Details:**
- Uses NLTK's `edit_distance()` function for Levenshtein distance computation [byt5/metrics.py:52]()
- Returns a dictionary with key `'cer'` [byt5/metrics.py:55]()
- No text normalization is applied (preserves exact character-level comparison)

**Sources:** [byt5/metrics.py:26-55]()

---

## BLEU-1 Metric

### Implementation

The `bleu1()` function computes BLEU-1 scores with text normalization. It is specifically adapted from the TweetQA evaluation methodology to ensure consistency with the original TweetQA paper's evaluation protocol.

**Function Signature:**
```python
def bleu1(targets, predictions)
```

**Location:** [byt5/metrics.py:82-106]()

### Calculation Process

```mermaid
graph TB
    subgraph "Input Processing"
        Input["targets: List[str]<br/>predictions: List[str]"]
        Loop["For each (target, prediction) pair"]
    end
    
    subgraph "Text Normalization"
        NormTarget["_normalize_text(target)"]
        NormPred["_normalize_text(prediction)"]
        Lower["Convert to lowercase"]
        RemovePunc["Remove punctuation"]
        RemoveArticles["Remove articles (a, an, the)"]
        FixWhitespace["Fix whitespace"]
    end
    
    subgraph "BLEU-1 Scoring"
        Tokenize["Split into words"]
        SentenceBLEU["sentence_bleu()<br/>weights=(1, 0, 0, 0)"]
        Scale["score * 100"]
        Accumulate["Append to bleu_scores list"]
    end
    
    subgraph "Aggregation"
        Mean["np.mean(bleu_scores)"]
        Result["{'bleu1': float}"]
    end
    
    Input --> Loop
    Loop --> NormTarget
    Loop --> NormPred
    NormTarget --> Lower
    Lower --> RemovePunc
    RemovePunc --> RemoveArticles
    RemoveArticles --> FixWhitespace
    NormPred --> Lower
    
    FixWhitespace --> Tokenize
    Tokenize --> SentenceBLEU
    SentenceBLEU --> Scale
    Scale --> Accumulate
    Accumulate --> Mean
    Mean --> Result
```

**Diagram: BLEU-1 Calculation Pipeline**

### Algorithm Details

1. **Text Normalization**: Both targets and predictions are normalized using `_normalize_text()` (see Text Normalization section below).

2. **Tokenization**: Normalized strings are split into word tokens using whitespace splitting [byt5/metrics.py:102]().

3. **BLEU-1 Computation**: Uses NLTK's `sentence_bleu()` function with weights set to `(1, 0, 0, 0)`, which counts only unigrams (1-grams) [byt5/metrics.py:101-102](). This produces the BLEU-1 variant.

4. **Scaling**: Raw BLEU score is multiplied by 100 to convert to percentage [byt5/metrics.py:102]().

5. **Aggregation**: Individual BLEU-1 scores are averaged across all examples using `np.mean()` [byt5/metrics.py:106]().

**Key Implementation Notes:**
- The function is specifically designed for TweetQA compatibility [byt5/metrics.py:85-86]()
- Returns scores on a 0-100 scale (not 0-1)
- Each example is scored individually, then averaged

**Sources:** [byt5/metrics.py:82-106]()

---

## ROUGE Metrics

### Implementation

The `rouge()` function provides ROUGE (Recall-Oriented Understudy for Gisting Evaluation) metrics for evaluating summarization and question answering tasks. It wraps the T5 implementation while adding ByT5's text normalization.

**Function Signature:**
```python
def rouge(targets, predictions)
```

**Location:** [byt5/metrics.py:109-122]()

### Calculation Method

```mermaid
graph LR
    subgraph "Input"
        Targets["targets: List[str]"]
        Predictions["predictions: List[str]"]
    end
    
    subgraph "Normalization"
        NormTargets["[_normalize_text(x) for x in targets]"]
        NormPreds["[_normalize_text(x) for x in predictions]"]
    end
    
    subgraph "T5 Metrics Module"
        T5ROUGE["t5_metrics.rouge(targets, predictions)"]
    end
    
    subgraph "Output"
        Result["{'rouge1': float,<br/>'rouge2': float,<br/>'rougeLsum': float}"]
    end
    
    Targets --> NormTargets
    Predictions --> NormPreds
    NormTargets --> T5ROUGE
    NormPreds --> T5ROUGE
    T5ROUGE --> Result
```

**Diagram: ROUGE Metric Computation Flow**

### Algorithm Details

1. **Text Normalization**: All targets and predictions are normalized using `_normalize_text()` via list comprehension [byt5/metrics.py:119-120]().

2. **Delegation to T5**: The normalized texts are passed to `t5_metrics.rouge()` [byt5/metrics.py:122](), which handles the actual ROUGE computation.

3. **Return Values**: Returns a dictionary containing three ROUGE variants:
   - `rouge1`: ROUGE-1 (unigram overlap)
   - `rouge2`: ROUGE-2 (bigram overlap)
   - `rougeLsum`: ROUGE-L with summary-level aggregation

**Implementation Notes:**
- This is a thin wrapper around T5's existing ROUGE implementation
- The main contribution is adding consistent text normalization
- Used for tasks requiring content overlap evaluation (summarization, QA)

**Sources:** [byt5/metrics.py:109-122]()

---

## Text Normalization

### Implementation

The `_normalize_text()` helper function performs consistent text normalization across BLEU-1 and ROUGE metrics. This normalization is critical for fair evaluation, especially in informal text domains like TweetQA.

**Function Signature:**
```python
def _normalize_text(text)
```

**Location:** [byt5/metrics.py:58-79]()

### Normalization Pipeline

```mermaid
graph TB
    Input["Input: text string"]
    
    Step1["Step 1: Convert to lowercase<br/>text.lower()"]
    Step2["Step 2: Remove punctuation<br/>Remove chars in string.punctuation"]
    Step3["Step 3: Remove articles<br/>Remove 'a', 'an', 'the' via regex"]
    Step4["Step 4: Fix whitespace<br/>Split and rejoin to normalize spaces"]
    
    Output["Output: normalized string"]
    
    Input --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    Step4 --> Output
```

**Diagram: Text Normalization Steps**

### Normalization Steps

1. **Lowercase Conversion** [byt5/metrics.py:68]()
   - Converts all characters to lowercase using `text.lower()`
   - Ensures case-insensitive comparison

2. **Punctuation Removal** [byt5/metrics.py:71]()
   - Removes all characters present in `string.punctuation`
   - Uses a list comprehension to filter characters

3. **Article Removal** [byt5/metrics.py:74]()
   - Uses regex pattern `r'\b(a|an|the)\b'` to match articles as complete words
   - Replaces articles with spaces to avoid creating concatenated words

4. **Whitespace Normalization** [byt5/metrics.py:77]()
   - Splits text on whitespace and rejoins with single spaces
   - Removes leading/trailing whitespace and collapses multiple spaces

**Example:**
```
Input:  "The quick-brown FOX jumps!!"
Step 1: "the quick-brown fox jumps!!"
Step 2: "the quickbrown fox jumps"
Step 3: " quickbrown fox jumps"
Step 4: "quickbrown fox jumps"
```

**Usage:**
- Called by `bleu1()` for both targets and predictions [byt5/metrics.py:96-97]()
- Called by `rouge()` via list comprehension [byt5/metrics.py:119-120]()
- Not used by `cer()` (character-level metrics require exact strings)

**Sources:** [byt5/metrics.py:58-79]()

---

## Metric-to-Task Mapping

The following table shows how metrics are mapped to specific task categories in the ByT5 system:

| Metric | Tasks | Rationale |
|--------|-------|-----------|
| `cer` | SIGMORPHON G2P<br/>SIGMORPHON Morphological Inflection | Character-level accuracy critical for morphological tasks |
| `bleu1` | TweetQA | Matches original TweetQA paper evaluation protocol |
| `rouge` | Summarization tasks<br/>Question answering tasks | Standard metric for content overlap evaluation |
| T5 metrics | XNLI, PAWS-X, SQuAD, etc. | Most tasks use standard T5 metrics (accuracy, F1, etc.) |

```mermaid
graph TB
    subgraph "ByT5 Metrics Module"
        CERFunc["cer()"]
        BLEU1Func["bleu1()"]
        ROUGEFunc["rouge()"]
    end
    
    subgraph "Task Categories"
        Morphological["SIGMORPHON Tasks<br/>G2P, Inflection"]
        TweetQA["TweetQA"]
        Summarization["Summarization Tasks"]
        Other["Other Tasks<br/>(XNLI, PAWS-X, SQuAD, etc.)"]
    end
    
    subgraph "External Dependencies"
        NLTK["nltk.edit_distance<br/>nltk.translate.bleu_score"]
        T5Metrics["t5.evaluation.metrics"]
    end
    
    CERFunc -->|evaluates| Morphological
    BLEU1Func -->|evaluates| TweetQA
    ROUGEFunc -->|evaluates| Summarization
    T5Metrics -->|evaluates| Other
    
    CERFunc -->|uses| NLTK
    BLEU1Func -->|uses| NLTK
    ROUGEFunc -->|uses| T5Metrics
```

**Diagram: Metric Functions and Task Assignments**

**Sources:** [byt5/metrics.py:1-123]()

---

## Dependencies and Imports

The metrics module has the following dependencies:

| Module | Purpose | Usage |
|--------|---------|-------|
| `re` | Regular expressions | Article removal in text normalization [byt5/metrics.py:17]() |
| `string` | String constants | Accessing `string.punctuation` for normalization [byt5/metrics.py:18]() |
| `nltk` | Natural Language Toolkit | Edit distance calculation [byt5/metrics.py:20]() |
| `nltk.translate.bleu_score` | BLEU scoring | `sentence_bleu()` function [byt5/metrics.py:21]() |
| `numpy` | Numerical operations | Mean calculation for BLEU-1 [byt5/metrics.py:22]() |
| `t5.evaluation.metrics` | T5 metrics | ROUGE implementation [byt5/metrics.py:23]() |

**Key External Function Calls:**
- `nltk.edit_distance()` - Computes Levenshtein distance [byt5/metrics.py:52]()
- `sentence_bleu()` - Computes BLEU score with configurable n-gram weights [byt5/metrics.py:101]()
- `t5_metrics.rouge()` - Computes ROUGE-1, ROUGE-2, and ROUGE-Lsum [byt5/metrics.py:122]()

**Sources:** [byt5/metrics.py:17-23]()

---

## Usage in Task Definitions

Metrics are integrated into task definitions through the `metric_fns` parameter when registering tasks with `seqio.TaskRegistry.add()`. Here's how the metrics module is typically used:

**Example Task Registration Pattern:**
```python
# Import metrics
from byt5 import metrics

# Register task with CER metric
seqio.TaskRegistry.add(
    "sigmorphon_task",
    source=...,
    preprocessors=...,
    output_features=...,
    metric_fns=[metrics.cer]  # CER for character-level evaluation
)

# Register task with BLEU-1 metric
seqio.TaskRegistry.add(
    "tweetqa_task",
    source=...,
    preprocessors=...,
    output_features=...,
    metric_fns=[metrics.bleu1]  # BLEU-1 for TweetQA compatibility
)

# Register task with ROUGE metrics
seqio.TaskRegistry.add(
    "summarization_task",
    source=...,
    preprocessors=...,
    output_features=...,
    metric_fns=[metrics.rouge]  # ROUGE for summarization
)
```

For detailed information about how these metrics are used in actual task registrations, see [Task Registry (tasks.py)](#3.1) and [SIGMORPHON Tasks](#3.2).

**Sources:** [byt5/metrics.py:1-123]()

---

## Return Value Format

All metric functions return dictionaries with metric names as keys and float values as scores:

| Function | Return Type | Example |
|----------|-------------|---------|
| `cer()` | `Dict[str, float]` | `{'cer': 0.4}` |
| `bleu1()` | `Dict[str, float]` | `{'bleu1': 75.5}` |
| `rouge()` | `Dict[str, float]` | `{'rouge1': 0.45, 'rouge2': 0.23, 'rougeLsum': 0.42}` |

This dictionary format is compatible with the SeqIO evaluation framework, which aggregates metrics across batches and reports final evaluation scores.

**Sources:** [byt5/metrics.py:55,106,122]()

---

# Page: Metrics Testing

# Metrics Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/metrics_test.py](byt5/metrics_test.py)

</details>



## Purpose and Scope

This page documents the test suite in [byt5/metrics_test.py]() that validates the correctness of the evaluation metrics used throughout the ByT5 system. The test suite ensures that Character Error Rate (CER), BLEU-1, and ROUGE metrics compute accurate scores and that text normalization functions correctly. 

For details about the metric implementations themselves, see [Metrics Implementation](#6.1).

**Sources:** [byt5/metrics_test.py:1-76]()

---

## Test Suite Architecture

The metrics test suite is built on the `absltest` framework and provides comprehensive validation of all metric functions exposed by the `byt5.metrics` module. The test class `MetricsTest` inherits from `absltest.TestCase` and contains six test methods that cover different aspects of metric computation.

```mermaid
graph TB
    subgraph "Test Framework"
        TestClass["MetricsTest<br/>(absltest.TestCase)"]
    end
    
    subgraph "Test Methods"
        TestCER["test_edit_distance()"]
        TestNorm["test_normalize_text()"]
        TestBleu1Full["test_bleu1_full_match()"]
        TestBleu1Partial["test_bleu1_no_full_match()"]
        TestRougeMatch["test_rouge_full_match()"]
        TestRougeNo["test_rouge_no_match()"]
    end
    
    subgraph "Metrics Under Test"
        CERFunc["metrics.cer()"]
        NormFunc["metrics._normalize_text()"]
        Bleu1Func["metrics.bleu1()"]
        RougeFunc["metrics.rouge()"]
    end
    
    TestClass --> TestCER
    TestClass --> TestNorm
    TestClass --> TestBleu1Full
    TestClass --> TestBleu1Partial
    TestClass --> TestRougeMatch
    TestClass --> TestRougeNo
    
    TestCER --> CERFunc
    TestNorm --> NormFunc
    TestBleu1Full --> Bleu1Func
    TestBleu1Partial --> Bleu1Func
    TestRougeMatch --> RougeFunc
    TestRougeNo --> RougeFunc
```

**Diagram: Test Suite Structure - Mapping Test Methods to Metric Functions**

**Sources:** [byt5/metrics_test.py:21-75]()

---

## Character Error Rate Testing

The `test_edit_distance` method validates the Character Error Rate (CER) calculation by testing the `metrics.cer()` function with three prediction-target pairs. The test verifies that edit distances are computed correctly and normalized by the total number of target characters.

### Test Case Details

The test uses the following inputs:

| Prediction | Target | Edit Operations | Target Length |
|------------|--------|----------------|---------------|
| `"abde"` | `"abcd"` | 2 (substitute d→e, insert e) | 4 |
| `"bbbb"` | `"aaaa"` | 4 (substitute all characters) | 4 |
| `"a"` | `"ab"` | 1 (delete b) | 2 |

**Expected Result:** CER = 7 edits / 10 total target characters = 0.7

```mermaid
sequenceDiagram
    participant Test as test_edit_distance
    participant CER as metrics.cer()
    participant EditDist as Edit Distance Algorithm
    
    Test->>CER: predictions=["abde", "bbbb", "a"]<br/>targets=["abcd", "aaaa", "ab"]
    
    CER->>EditDist: Compare "abde" vs "abcd"
    EditDist-->>CER: 2 edits, length 4
    
    CER->>EditDist: Compare "bbbb" vs "aaaa"
    EditDist-->>CER: 4 edits, length 4
    
    CER->>EditDist: Compare "a" vs "ab"
    EditDist-->>CER: 1 edit, length 2
    
    CER->>CER: Compute: (2+4+1)/(4+4+2) = 7/10 = 0.7
    CER-->>Test: {"cer": 0.7}
    
    Test->>Test: assertDictEqual(result, {"cer": 0.7})
```

**Diagram: CER Test Data Flow**

**Sources:** [byt5/metrics_test.py:23-32]()

---

## Text Normalization Testing

The `test_normalize_text` method validates the internal `_normalize_text()` function, which is used by both BLEU-1 and ROUGE metrics to preprocess text before scoring. This ensures consistent comparison by removing case sensitivity, extra whitespace, and punctuation.

### Normalization Operations

The test input `" THIS is a   string!"` undergoes the following transformations:

1. **Lowercase conversion:** `" this is a   string!"`
2. **Punctuation removal:** `" this is a   string"`
3. **Extra whitespace normalization:** `"this is a string"`
4. **Article removal:** `"this is string"` (removes "a")

**Expected Result:** `"this is string"`

```python
# Test invocation at byt5/metrics_test.py:35
output = metrics._normalize_text(" THIS is a   string!")
expected = "this is string"
```

**Sources:** [byt5/metrics_test.py:34-37]()

---

## BLEU-1 Testing

Two test methods validate BLEU-1 scoring under different matching conditions. BLEU-1 measures unigram precision between predictions and targets after normalization.

### Full Match Testing

The `test_bleu1_full_match` method tests cases where predictions match targets after normalization, despite superficial differences in formatting.

**Test Inputs:**

| Target | Prediction | After Normalization |
|--------|------------|-------------------|
| `"this is a string"` | `"this is a string"` | Both: `"this is string"` |
| `"this is a string"` | `"THIS is a string"` | Both: `"this is string"` |
| `"this is a string"` | `"this is a string!"` | Both: `"this is string"` |
| `"this is a string"` | `"this is string"` | Both: `"this is string"` |

All four pairs normalize to identical strings, resulting in perfect unigram overlap.

**Expected Result:** `{"bleu1": 100.0}`

**Sources:** [byt5/metrics_test.py:39-48]()

### Partial Match Testing

The `test_bleu1_no_full_match` method tests a case with imperfect unigram overlap.

**Test Inputs:**
- Target: `"this is a string"` → Normalized: `"this is string"` (3 unigrams)
- Prediction: `"this is not a string"` → Normalized: `"this is not string"` (4 unigrams)

**Unigram Analysis:**
- Matching unigrams: `"this"`, `"is"`, `"string"` (3 matches)
- Total prediction unigrams: 4
- Precision: 3/4 = 0.75 = 75.0%

**Expected Result:** `{"bleu1": 75.0}`

**Sources:** [byt5/metrics_test.py:50-55]()

---

## ROUGE Testing

Two test methods validate ROUGE scoring, which measures recall-oriented overlap using unigrams (ROUGE-1), bigrams (ROUGE-2), and longest common subsequence (ROUGE-Lsum).

### Full Match Testing

The `test_rouge_full_match` method uses the same test inputs as BLEU-1 full match testing. Since all predictions normalize to match their targets exactly, all ROUGE metrics return perfect scores.

**Expected Result:** `{"rouge1": 100, "rouge2": 100, "rougeLsum": 100}`

```mermaid
graph LR
    subgraph "Input Pairs"
        P1["Pair 1:<br/>target: 'this is a string'<br/>pred: 'this is a string'"]
        P2["Pair 2:<br/>target: 'this is a string'<br/>pred: 'THIS is a string'"]
        P3["Pair 3:<br/>target: 'this is a string'<br/>pred: 'this is a string!'"]
        P4["Pair 4:<br/>target: 'this is a string'<br/>pred: 'this is string'"]
    end
    
    subgraph "Normalization"
        Norm["_normalize_text()<br/>→ 'this is string'"]
    end
    
    subgraph "ROUGE Computation"
        R1["ROUGE-1<br/>Unigram Overlap"]
        R2["ROUGE-2<br/>Bigram Overlap"]
        RL["ROUGE-Lsum<br/>LCS-based"]
    end
    
    subgraph "Result"
        Result["{'rouge1': 100,<br/>'rouge2': 100,<br/>'rougeLsum': 100}"]
    end
    
    P1 --> Norm
    P2 --> Norm
    P3 --> Norm
    P4 --> Norm
    
    Norm --> R1
    Norm --> R2
    Norm --> RL
    
    R1 --> Result
    R2 --> Result
    RL --> Result
```

**Diagram: ROUGE Full Match Test Flow**

**Sources:** [byt5/metrics_test.py:57-64]()

### No Match Testing

The `test_rouge_no_match` method validates behavior when predictions are empty strings, resulting in zero overlap with the target.

**Test Inputs:**
- Target: `"this is a string"` (repeated)
- Predictions: `""`, `""` (empty strings)

Since empty predictions have no unigrams, bigrams, or subsequences to match, all ROUGE metrics return 0.0.

**Expected Result:** `{"rouge1": 0.0, "rouge2": 0.0, "rougeLsum": 0.0}`

**Sources:** [byt5/metrics_test.py:66-71]()

---

## Test Coverage Summary

The test suite provides comprehensive validation across all metric functions and edge cases:

| Test Method | Metric Function | Aspect Tested | Lines |
|-------------|----------------|---------------|-------|
| `test_edit_distance` | `metrics.cer()` | Edit distance calculation and normalization | [23-32]() |
| `test_normalize_text` | `metrics._normalize_text()` | Text preprocessing correctness | [34-37]() |
| `test_bleu1_full_match` | `metrics.bleu1()` | Perfect match after normalization | [39-48]() |
| `test_bleu1_no_full_match` | `metrics.bleu1()` | Partial unigram overlap | [50-55]() |
| `test_rouge_full_match` | `metrics.rouge()` | Perfect match across all ROUGE variants | [57-64]() |
| `test_rouge_no_match` | `metrics.rouge()` | Empty prediction handling | [66-71]() |

**Sources:** [byt5/metrics_test.py:1-76]()

---

## Test Execution

The test suite can be executed using the standard `absltest` runner:

```bash
python -m byt5.metrics_test
```

All tests use `self.assertDictEqual()` to verify that metric functions return dictionaries with expected keys and exact numeric values, ensuring both correctness and API stability.

**Sources:** [byt5/metrics_test.py:74-75]()

---

# Page: Task Reference

# Task Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/sigmorphon.py](byt5/sigmorphon.py)
- [byt5/tasks.py](byt5/tasks.py)

</details>



This page provides a comprehensive reference of all tasks and mixtures registered in the ByT5 codebase. Tasks are organized by category (pre-training, NLI, QA, summarization, NER, etc.) with their configurations, datasets, preprocessors, and evaluation metrics.

For detailed information about how tasks are defined and registered, see [Task Registry (tasks.py)](#3.1). For information about SIGMORPHON-specific tasks, see [SIGMORPHON Tasks](#3.2). For the three cross-lingual evaluation patterns (zero-shot, translate-train, multilingual), see [Cross-lingual Evaluation Strategies](#3.5).

## Task Registry Architecture

The task registry system uses two key components from SeqIO: `seqio.TaskRegistry` for individual tasks and `seqio.MixtureRegistry` for task compositions.

**Diagram: Task Registry System**

```mermaid
graph TB
    subgraph "Task Registration"
        TaskAdd["seqio.TaskRegistry.add()"]
        MixAdd["seqio.MixtureRegistry.add()"]
    end
    
    subgraph "Task Components"
        Source["source<br/>(TfdsDataSource or TextLineDataSource)"]
        Preproc["preprocessors<br/>(list of functions)"]
        OutputFeat["output_features<br/>(DEFAULT_BYTE_OUTPUT_FEATURES)"]
        Metrics["metric_fns<br/>(accuracy, squad, bleu, etc.)"]
    end
    
    subgraph "Registry Storage"
        TaskReg["TaskRegistry<br/>(100+ tasks)"]
        MixReg["MixtureRegistry<br/>(26+ mixtures)"]
    end
    
    Source --> TaskAdd
    Preproc --> TaskAdd
    OutputFeat --> TaskAdd
    Metrics --> TaskAdd
    
    TaskAdd --> TaskReg
    TaskReg --> MixAdd
    MixAdd --> MixReg
```

Sources: [byt5/tasks.py:24-46]()

## Task Naming Convention

All ByT5 tasks follow the naming pattern: `byt5_{category}_{subcategory}.{language_code}`

**Task Naming Examples:**

| Task Pattern | Example | Description |
|--------------|---------|-------------|
| `byt5_mc4.{lang}` | `byt5_mc4.en` | mC4 pre-training task for a specific language |
| `byt5_xnli_train` | `byt5_xnli_train` | XNLI training on English MNLI |
| `byt5_xnli_dev_test.{lang}` | `byt5_xnli_dev_test.ar` | XNLI evaluation for a specific language |
| `byt5_xnli_translate_train.{lang}` | `byt5_xnli_translate_train.ar` | XNLI translate-train data for a language |
| `byt5_tydiqa_train_dev` | `byt5_tydiqa_train_dev` | TyDiQA training and dev (all languages) |
| `byt5_tydiqa_dev.{lang}` | `byt5_tydiqa_dev.en` | TyDiQA evaluation for a specific language |

Sources: [byt5/tasks.py:55-665]()

## Default Configuration

All tasks share common configuration elements defined in [byt5/tasks.py:37-46]():

**DEFAULT_PREPROCESSORS:**
1. `seqio.preprocessors.tokenize` - Applies ByteVocabulary tokenization
2. `seqio.CacheDatasetPlaceholder()` - Placeholder for dataset caching
3. `seqio.preprocessors.append_eos_after_trim` - Adds end-of-sequence token

**DEFAULT_BYTE_OUTPUT_FEATURES:**
- `inputs`: Uses `t5.data.ByteVocabulary()`
- `targets`: Uses `t5.data.ByteVocabulary()`

Sources: [byt5/tasks.py:37-46]()

## Pre-training Tasks

### mC4 Tasks

The mC4 (multilingual C4) corpus provides pre-training data for 100+ languages. Each language is registered as an individual task, and all languages are combined into the `byt5_mc4` mixture.

**Diagram: mC4 Task Registration Flow**

```mermaid
graph LR
    subgraph "Source Data"
        MC4["c4/multilingual:3.0.1<br/>(TFDS dataset)"]
    end
    
    subgraph "Language-Specific Tasks"
        MC4En["byt5_mc4.en"]
        MC4Es["byt5_mc4.es"]
        MC4Zh["byt5_mc4.zh"]
        MC4Other["... (100+ languages)"]
    end
    
    subgraph "Mixture"
        MC4Mix["byt5_mc4<br/>(MixtureRegistry)"]
    end
    
    MC4 --> MC4En
    MC4 --> MC4Es
    MC4 --> MC4Zh
    MC4 --> MC4Other
    
    MC4En --> MC4Mix
    MC4Es --> MC4Mix
    MC4Zh --> MC4Mix
    MC4Other --> MC4Mix
```

**mC4 Task Configuration:**

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TfdsDataSource(tfds_name="c4/multilingual:3.0.1")` |
| **Splits** | `train`: language code, `validation`: `{lang}-validation` |
| **Preprocessors** | 1. `t5.data.preprocessors.rekey` (maps text to targets)<br/>2. `tokenize`<br/>3. `CacheDatasetPlaceholder`<br/>4. `span_corruption` (mean_noise_span_length=20)<br/>5. `append_eos_after_trim` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | None (pre-training) |
| **Languages** | 100+ languages from `tfds.text.c4.MC4_LANGUAGES` |

**Mixture:**
- `byt5_mc4`: All 100+ mC4 language tasks with `DEFAULT_MIX_RATE` (temperature=1.0/0.3)

Sources: [byt5/tasks.py:53-83]()

## Natural Language Inference (NLI) Tasks

### XNLI Tasks

XNLI (Cross-lingual Natural Language Inference) tasks evaluate cross-lingual understanding through textual entailment classification.

**XNLI Task Structure:**

| Task Name | Dataset | Purpose | Languages |
|-----------|---------|---------|-----------|
| `byt5_xnli_train` | MultiNLI train | Training on English MNLI | en |
| `byt5_xnli_dev_test.{lang}` | XNLI validation/test | Eval per language | 15 languages |
| `byt5_xnli_dev_test.all_langs` | XNLI validation/test | Eval all languages combined | 15 languages |
| `byt5_xnli_translate_train.{lang}` | XTREME XNLI train | Translate-train data | 14 languages (no en) |

**XNLI Languages:**
`ar, bg, de, el, en, es, fr, hi, ru, sw, th, tr, ur, vi, zh`

**XNLI Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.process_mnli` (for train)<br/>`preprocessors.process_xnli` (for dev/test)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.accuracy` |

**XNLI Mixtures:**

1. **`byt5_xnli_zeroshot`**: Zero-shot evaluation (English training only)
   - Training: `byt5_xnli_train`
   - Evaluation: `byt5_xnli_dev_test.all_langs` + per-language tasks

2. **`byt5_xnli_translate_train`**: Translate-train evaluation (English + translated training)
   - Training: `byt5_xnli_train` + `byt5_xnli_translate_train.{lang}` (14 languages)
   - Evaluation: Same as zero-shot

Sources: [byt5/tasks.py:86-149]()

### PAWS-X Tasks

PAWS-X (Paraphrase Adversaries from Word Scrambling - Cross-lingual) evaluates paraphrase identification across languages.

**PAWS-X Task Structure:**

| Task Name | Dataset | Purpose | Languages |
|-----------|---------|---------|-----------|
| `byt5_paws` | paws_x_wiki/en | English training | en |
| `byt5_pawsx_dev_test.{lang}` | paws_x_wiki/{lang} | Eval per language | 7 languages |
| `byt5_pawsx_dev_test.all_langs` | Combined dataset | Eval all languages | 7 languages |
| `byt5_pawsx_translate_train.{lang}` | xtreme_pawsx/{lang} | XTREME translations | 6 languages (no en) |
| `byt5_pawsx_translate_train_original.{lang}` | paws_x_wiki/{lang} | Original translations | 7 languages |

**PAWS-X Languages:**
Defined in `utils.PAWSX_LANGS` (7 languages)

**PAWS-X Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.glue` (benchmark_name="paws")<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.string_label_to_class_id` |
| **Metrics** | `metrics.accuracy` |
| **Label Names** | `["different_meaning", "paraphrase"]` |

**PAWS-X Mixtures:**

1. **`byt5_pawsx_zeroshot`**: Zero-shot evaluation
2. **`byt5_pawsx_translate_train`**: Translate-train with XTREME translations
3. **`byt5_pawsx_translate_train_original`**: Translate-train with original translations

Sources: [byt5/tasks.py:151-240]()

## Question Answering (QA) Tasks

### TyDiQA GoldP Tasks

TyDiQA (Typologically Diverse Question Answering) provides extractive QA data in 9 typologically diverse languages.

**Diagram: TyDiQA Task Organization**

```mermaid
graph TB
    subgraph "TyDiQA Source"
        Source["tydi_qa/goldp:2.1.0"]
    end
    
    subgraph "Training Tasks"
        TrainAll["byt5_tydiqa_train_dev<br/>(all languages)"]
        TrainEn["byt5_tydiqa_train.en<br/>(English only)"]
        TransTrain["byt5_tydiqa_translate_train.{lang}<br/>(8 languages)"]
    end
    
    subgraph "Evaluation Tasks"
        DevLang["byt5_tydiqa_dev.{lang}<br/>(9 languages)"]
    end
    
    subgraph "Mixtures"
        Mix1["byt5_tydiqa<br/>(multilingual)"]
        Mix2["byt5_tydiqa_zeroshot<br/>(zero-shot)"]
        Mix3["byt5_tydiqa_translate_train<br/>(translate-train)"]
    end
    
    Source --> TrainAll
    Source --> TrainEn
    Source --> TransTrain
    Source --> DevLang
    
    TrainAll --> Mix1
    TrainEn --> Mix2
    TrainEn --> Mix3
    TransTrain --> Mix3
    DevLang --> Mix1
    DevLang --> Mix2
    DevLang --> Mix3
```

**TyDiQA Languages:**
`ar, bn, en, fi, id, ko, ru, sw, te`

**TyDiQA Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad`<br/>+ `DEFAULT_PREPROCESSORS`<br/>+ `filter_tydiqa_by_language` (for English-only) |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

**TyDiQA Mixtures:**

1. **`byt5_tydiqa`**: Multilingual training and evaluation
2. **`byt5_tydiqa_zeroshot`**: English-only training, multilingual evaluation
3. **`byt5_tydiqa_translate_train`**: English + translate-train, multilingual evaluation

Sources: [byt5/tasks.py:242-327]()

### SQuAD Tasks

Stanford Question Answering Dataset (SQuAD) v1.1 provides English extractive QA data.

**SQuAD Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_squad_train_dev` | squad/v1.1:3.0.0 | train, validation |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

Sources: [byt5/tasks.py:329-339]()

### XQuAD Tasks

XQuAD (Cross-lingual Question Answering Dataset) provides extractive QA evaluation data in 11 languages.

**XQuAD Task Structure:**

| Task Name | Dataset | Splits | Languages |
|-----------|---------|--------|-----------|
| `byt5_xquad_translate_train_dev.{lang}` | xquad/{lang}:3.0.0 | translate-train, translate-dev | `XQUAD_LANGS_TRAIN_DEV` |
| `byt5_xquad_test.{lang}` | xquad/{lang}:3.0.0 | test | `XQUAD_LANGS_TEST` |
| `byt5_xquad_test.all_langs` | Combined dataset | test | All XQuAD languages |

**XQuAD Languages:**
- Training/Dev: Defined in `utils.XQUAD_LANGS_TRAIN_DEV`
- Test: Defined in `utils.XQUAD_LANGS_TEST`

**XQuAD Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `metrics.squad` |

**XQuAD Mixtures:**

1. **`byt5_xquad_zeroshot`**: SQuAD training, XQuAD evaluation
2. **`byt5_xquad_translate_train`**: SQuAD + XQuAD translate-train, XQuAD evaluation

Sources: [byt5/tasks.py:341-404]()

### MLQA Tasks

MLQA (Multilingual Question Answering) provides extractive QA evaluation in 7 languages.

**MLQA Languages:**
`ar, de, en, es, hi, vi, zh`

**MLQA Task Structure:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_mlqa_dev_test.{lang}` | mlqa/{lang}:1.0.0 | validation, test |

**MLQA Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.xquad` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.postprocessors.qa` |
| **Metrics** | `mt5_metrics.mlqa` (language-specific) |

**MLQA Mixtures:**

1. **`byt5_mlqa_zeroshot`**: SQuAD training, MLQA evaluation
2. **`byt5_mlqa_translate_train`**: SQuAD + XQuAD translate-train, MLQA evaluation

Sources: [byt5/tasks.py:405-436]()

## Summarization Tasks

### WikiLingua Tasks

WikiLingua provides cross-lingual article summarization data in 4 languages.

**WikiLingua Languages:**
`es, ru, tr, vi`

**WikiLingua Configuration:**

| Task Name | Dataset | Languages |
|-----------|---------|-----------|
| `byt5_wikilingua.{lang}` | gem/wiki_lingua_{lang}_en:1.0.1 | 4 languages |
| `mt5_wikilingua.{lang}` | gem/wiki_lingua_{lang}_en:1.0.1 | 4 languages (with MT5 features) |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.rekey` (source→inputs, target→targets)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics.rouge` |

**WikiLingua Mixtures:**
- `byt5_wikilingua`: All 4 ByT5 WikiLingua tasks
- `mt5_wikilingua`: All 4 MT5 WikiLingua tasks

**Note:** Data leakage issue documented in [byt5/tasks.py:441-445]() - multitask training not recommended until resolved.

Sources: [byt5/tasks.py:438-468]()

### GEM-XSum Task

GEM-XSum provides English news article summarization.

**GEM-XSum Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_gem_xsum` | gem/xsum:1.0.1 | Standard splits |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.preprocessors.summarize`<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.bleu`, `metrics.rouge` (rouge1, rouge2, rougeL, rougeLsum) |

Sources: [byt5/tasks.py:648-665]()

## English Benchmark Tasks

### SuperGLUE Tasks

SuperGLUE provides a collection of English language understanding tasks.

**SuperGLUE Task Naming:**
`byt5_super_glue_{task_name}_v102`

**SuperGLUE Tasks Registered:**

All tasks from `tfds.text.super_glue.SuperGlue.builder_configs` except WSC (which has a custom implementation).

**Special Tasks:**

| Task Name | Description | Special Handling |
|-----------|-------------|------------------|
| `byt5_super_glue_wsc_v102_simple_train` | WSC training | `wsc_simple` preprocessor with `correct_referent_only=True` |
| `byt5_super_glue_wsc_v102_simple_eval` | WSC evaluation | `wsc_simple` preprocessor with `correct_referent_only=False` |
| `byt5_dpr_v001_simple` | Definite Pronoun Resolution | Custom preprocessor |

**SuperGLUE Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | Task-specific GLUE text preprocessor + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | Task-specific GLUE postprocessor |
| **Metrics** | Task-specific SuperGLUE metrics |

**SuperGLUE Mixture:**
- `byt5_super_glue_v102_proportional`: All SuperGLUE tasks with proportional mixing weights

Sources: [byt5/tasks.py:470-545]()

### GLUE Tasks

GLUE (General Language Understanding Evaluation) provides another set of English language understanding tasks.

**GLUE Task Naming:**
`byt5_glue_{task_name}_v002`

**GLUE Tasks Registered:**

All tasks from `tfds.text.glue.Glue.builder_configs`

**GLUE Configuration:**

| Component | Value |
|-----------|-------|
| **Preprocessors** | `t5.data.glue_utils.get_glue_text_preprocessor` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Postprocessor** | `t5.data.glue_utils.get_glue_postprocess_fn` |
| **Metrics** | `t5.data.glue_utils.get_glue_metric` |

**GLUE Mixture:**
- `byt5_glue_v002_proportional`: All GLUE tasks with proportional mixing weights

Sources: [byt5/tasks.py:547-568]()

## Translation Tasks

### WMT Tasks

WMT (Workshop on Machine Translation) provides translation benchmarks for multiple language pairs.

**WMT Task Naming:**
`byt5_wmt{prefix}_{target_lang}{source_lang}_v003`

Example: `byt5_wmt19_deen_v003` for German→English translation

**WMT Configuration:**

| Component | Value |
|-----------|-------|
| **Source** | Various WMT datasets from TFDS |
| **Preprocessors** | `t5.data.preprocessors.translate` (with language pair specification)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `metrics.bleu` |

**Special Task:**
- `byt5_wmt_t2t_ende_v003`: WMT T2T German↔English translation

**WMT Language Pairs:**
All configurations from `t5.data.tasks.b_configs` covering multiple WMT years and language pairs.

Sources: [byt5/tasks.py:569-601]()

## Named Entity Recognition Tasks

### WikiAnn NER Tasks

WikiAnn provides multilingual Named Entity Recognition data for 40 languages.

**Diagram: WikiAnn NER Task Structure**

```mermaid
graph LR
    subgraph "Training Tasks"
        TrainLang["byt5_ner_train.{lang}<br/>(40 languages)"]
    end
    
    subgraph "Evaluation Tasks"
        EvalLang["byt5_ner_eval.{lang}<br/>(40 languages)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_ner_zeroshot<br/>(English train only)"]
        Multi["byt5_ner_multilingual<br/>(all languages)"]
    end
    
    TrainLang --> ZeroShot
    TrainLang --> Multi
    EvalLang --> ZeroShot
    EvalLang --> Multi
```

**WikiAnn NER Languages (40 total):**
```
af, ar, bg, bn, de, el, en, es, et, eu, fa, fi, fr, he, hi, hu, id, it, ja, jv, 
ka, kk, ko, ml, mr, ms, my, nl, pt, ru, sw, ta, te, th, tl, tr, ur, vi, yo, zh
```

**WikiAnn NER Configuration:**

| Task Name | Dataset | Splits |
|-----------|---------|--------|
| `byt5_ner_train.{lang}` | wikiann/{lang}:1.0.0 | train |
| `byt5_ner_eval.{lang}` | wikiann/{lang}:1.0.0 | validation, test |

| Component | Value |
|-----------|-------|
| **Preprocessors** | `preprocessors.wikiann` + `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` |
| **Metrics** | `mt5_metrics.span_f1` |

**WikiAnn NER Mixtures:**

1. **`byt5_ner_zeroshot`**: English training only, all 40 languages evaluation
2. **`byt5_ner_multilingual`**: All 40 languages training and evaluation

Sources: [byt5/tasks.py:602-647]()

## SIGMORPHON 2020 Tasks

SIGMORPHON 2020 shared tasks provide morphological and phonological processing benchmarks. These tasks require downloading data from the SIGMORPHON website and setting the `SIGMORPHON_DIR` path.

### Task 1: Grapheme-to-Phoneme Conversion

Multilingual grapheme-to-phoneme (G2P) conversion for 15 languages.

**Task 1 Languages:**
```
arm, bul, fre, geo, hin, hun, ice, kor, lit, gre, ady, dut, jpn, rum, vie
```

**Task 1 Configuration:**

| Task Name | Format |
|-----------|--------|
| `byt5_sigmorphon_2020_task1.{lang}` | ByT5 version |
| `mt5_sigmorphon_2020_task1.{lang}` | MT5 version |

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TextLineDataSource` with TSV files |
| **File Pattern** | `{data_dir}/train/{lang}_train.tsv` (train)<br/>`{data_dir}/dev/{lang}_dev.tsv` (validation)<br/>`{data_dir}/test/{lang}_test.tsv` (test) |
| **Preprocessors** | `preprocessors.preprocess_tsv` (inputs_format=` {lang} {0}`, targets_format=`{1}`)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics_task1_2020` (WER and LER) |

**Task 1 Preprocessing:**
- Input format: ` {language} {grapheme_sequence}`
- Target format: `{phoneme_sequence}`

**Task 1 Metrics:**
- **WER** (Word Error Rate): Percentage of incorrectly predicted words
- **LER** (Label Error Rate): Edit distance normalized by gold sequence length (× 100)

**Task 1 Mixture:**
- `byt5_sigmorphon_2020_task1`: All 15 language tasks
- `mt5_sigmorphon_2020_task1`: All 15 language tasks (MT5 version)

Sources: [byt5/sigmorphon.py:36-119]()

### Task 0: Morphological Inflection

Typologically diverse morphological inflection for 90 languages (45 development + 45 surprise languages).

**Task 0 Configuration:**

| Task Name | Format |
|-----------|--------|
| `byt5_sigmorphon_2020_task0.{lang}` | ByT5 version (90 languages) |
| `mt5_sigmorphon_2020_task0.{lang}` | MT5 version (90 languages) |
| `byt5_sigmorphon_2020_task0.all` | Combined test/validation |
| `mt5_sigmorphon_2020_task0.all` | Combined test/validation (MT5) |

| Component | Value |
|-----------|-------|
| **Source** | `seqio.TextLineDataSource` with TSV files |
| **File Pattern** | Development: `DEVELOPMENT-LANGUAGES/{family}/{lang}.{split}`<br/>Surprise: `SURPRISE-LANGUAGES/{family}/{lang}.{split}` |
| **Preprocessors** | `preprocessors.preprocess_tsv` (inputs_format=`{lang} {0} form={2}`, targets_format=`{1}`)<br/>+ `DEFAULT_PREPROCESSORS` |
| **Output Features** | `DEFAULT_BYTE_OUTPUT_FEATURES` (byt5) or `DEFAULT_MT5_OUTPUT_FEATURES` (mt5) |
| **Metrics** | `metrics_task0_2020` (accuracy and Levenshtein distance) |

**Task 0 Preprocessing:**
- Input format: `{language} {lemma} form={morphological_features}`
- Target format: `{inflected_form}`

**Task 0 Metrics:**
- **Accuracy**: Percentage of exact matches (× 100)
- **Distance**: Average Levenshtein distance between prediction and gold

**Task 0 Language Families:**

**Development Languages (45):**
- Germanic: `swe, ang, frr, nob, dan, gmh, isl, nld, eng, deu`
- Oto-Manguean: `azg, ctp, otm, ote, cpa, cly, czn, pei, zpv, xty`
- Uralic: `vep, vot, fin, mdf, mhr, krl, izh, sme, est, liv, myv`
- Niger-Congo: `lin, nya, gaa, zul, kon, lug, sot, swa, aka`
- Austronesian: `mlg, mao, ceb, tgl, hil`

**Surprise Languages (45):**
- Afro-Asiatic: `mlt, syc, orm`
- Germanic: `gsw, nno, gml`
- Nilo-Saharan: `dje`
- Romance: `frm, fur, cat, ast, xno, vec, lld, glg`
- Indo-Aryan: `urd, hin, ben, san`
- Uralic: `kpv, olo, lud, udm, vro`
- Sino-Tibetan: `bod`
- Algic: `cre`
- Turkic: `kir, bak, uzb, tuk, kaz, kjh, crh, aze, uig`
- Iranian: `pus, fas, tgk`
- Dravidian: `kan, tel`
- Uto-Aztecan: `ood`
- Siouan: `dak`
- Tungusic: `evn`
- Australian: `mwf`

**Task 0 Mixture:**
- `byt5_sigmorphon_2020_task0`: All 90 language tasks
- `mt5_sigmorphon_2020_task0`: All 90 language tasks (MT5 version)

Sources: [byt5/sigmorphon.py:121-274]()

## Mixture Summary

**Diagram: Complete Mixture Registry**

```mermaid
graph TB
    subgraph "Pre-training"
        MC4Mix["byt5_mc4<br/>(100+ languages)"]
    end
    
    subgraph "NLI Mixtures"
        XNLIZero["byt5_xnli_zeroshot"]
        XNLITrans["byt5_xnli_translate_train"]
        PAWSZero["byt5_pawsx_zeroshot"]
        PAWSTrans["byt5_pawsx_translate_train"]
        PAWSTransOrig["byt5_pawsx_translate_train_original"]
    end
    
    subgraph "QA Mixtures"
        TyDi["byt5_tydiqa"]
        TyDiZero["byt5_tydiqa_zeroshot"]
        TyDiTrans["byt5_tydiqa_translate_train"]
        XQuADZero["byt5_xquad_zeroshot"]
        XQuADTrans["byt5_xquad_translate_train"]
        MLQAZero["byt5_mlqa_zeroshot"]
        MLQATrans["byt5_mlqa_translate_train"]
    end
    
    subgraph "Other Mixtures"
        Wiki["byt5_wikilingua"]
        SGLUE["byt5_super_glue_v102_proportional"]
        GLUE["byt5_glue_v002_proportional"]
        NERZero["byt5_ner_zeroshot"]
        NERMulti["byt5_ner_multilingual"]
        SigTask0["byt5_sigmorphon_2020_task0"]
        SigTask1["byt5_sigmorphon_2020_task1"]
    end
```

**Total Registered Mixtures: 26+**

| Mixture Name | Tasks | Default Rate |
|--------------|-------|--------------|
| `byt5_mc4` | 100+ mC4 language tasks | `DEFAULT_MIX_RATE` |
| `byt5_xnli_zeroshot` | XNLI training + evaluation | 1.0 |
| `byt5_xnli_translate_train` | XNLI + translate-train | 1.0 |
| `byt5_pawsx_zeroshot` | PAWS + PAWS-X evaluation | 1.0 |
| `byt5_pawsx_translate_train` | PAWS + translate-train | 1.0 |
| `byt5_pawsx_translate_train_original` | PAWS + original translations | 1.0 |
| `byt5_tydiqa` | TyDiQA multilingual | 1.0 |
| `byt5_tydiqa_zeroshot` | TyDiQA zero-shot | 1.0 |
| `byt5_tydiqa_translate_train` | TyDiQA translate-train | 1.0 |
| `byt5_xquad_zeroshot` | XQuAD zero-shot | 1.0 |
| `byt5_xquad_translate_train` | XQuAD translate-train | 1.0 |
| `byt5_mlqa_zeroshot` | MLQA zero-shot | 1.0 |
| `byt5_mlqa_translate_train` | MLQA translate-train | 1.0 |
| `byt5_wikilingua` / `mt5_wikilingua` | WikiLingua (4 langs) | 1.0 |
| `byt5_super_glue_v102_proportional` | SuperGLUE tasks | Proportional |
| `byt5_glue_v002_proportional` | GLUE tasks | Proportional |
| `byt5_ner_zeroshot` | NER zero-shot | 1.0 |
| `byt5_ner_multilingual` | NER multilingual | 1.0 |
| `byt5_sigmorphon_2020_task0` | SIGMORPHON Task 0 (90 langs) | 1.0 |
| `byt5_sigmorphon_2020_task1` | SIGMORPHON Task 1 (15 langs) | 1.0 |

Sources: [byt5/tasks.py:83-665](), [byt5/sigmorphon.py:116-273]()

## Task Count Summary

**Total Tasks Registered: 100+**

| Category | Individual Tasks | Mixtures |
|----------|------------------|----------|
| **Pre-training** | 100+ (mC4 languages) | 1 |
| **XNLI** | 32 (train + dev/test) | 2 |
| **PAWS-X** | 23 (train + eval + translate) | 3 |
| **TyDiQA** | 19 (train + eval + translate) | 3 |
| **SQuAD** | 1 | - |
| **XQuAD** | 13+ (translate-train + test) | 2 |
| **MLQA** | 7 (eval only) | 2 |
| **WikiLingua** | 8 (4 byt5 + 4 mt5) | 2 |
| **SuperGLUE** | 10+ | 1 |
| **GLUE** | 9+ | 1 |
| **WMT** | 20+ (various language pairs) | - |
| **WikiAnn NER** | 80 (40 train + 40 eval) | 2 |
| **GEM-XSum** | 1 | - |
| **SIGMORPHON Task 0** | 182 (90 byt5 + 90 mt5 + 2 combined) | 2 |
| **SIGMORPHON Task 1** | 30 (15 byt5 + 15 mt5) | 2 |

Sources: [byt5/tasks.py:1-665](), [byt5/sigmorphon.py:1-274]()

---

# Page: Pre-training Tasks

# Pre-training Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This page documents the pre-training tasks in the ByT5 repository, specifically the mC4 (multilingual Common Crawl) tasks that form the foundation of ByT5's unsupervised pre-training. Pre-training uses a span corruption objective across 100+ languages.

For information about fine-tuning tasks, see:
- Natural Language Inference tasks: [7.2](#7.2)
- Question Answering tasks: [7.3](#7.3)
- Other task categories (SuperGLUE, GLUE, WMT, NER, summarization): [7.4](#7.4)

For details about the broader data pipeline architecture, see [Data Pipeline System](#3).

---

## Overview

The ByT5 pre-training system registers individual tasks for each language in the mC4 dataset, then composes them into a single mixture for joint multilingual pre-training. The key innovation is that all text is processed at the byte level without tokenization, using `ByteVocabulary`.

### Key Components

| Component | Description | Code Reference |
|-----------|-------------|----------------|
| **Language Coverage** | 100+ languages from mC4 | [byt5/tasks.py:53]() |
| **Task Registration** | One task per language: `byt5_mc4.{lang}` | [byt5/tasks.py:58-80]() |
| **Mixture** | Single mixture combining all languages: `byt5_mc4` | [byt5/tasks.py:83]() |
| **Pre-training Objective** | Span corruption with mean noise span length of 20 | [byt5/tasks.py:32](), [byt5/tasks.py:75-76]() |
| **Mixing Strategy** | Temperature-based sampling (temperature = 3.33) | [byt5/tasks.py:33-35]() |

**Sources:** [byt5/tasks.py:32-83]()

---

## Data Source and Task Registration

### mC4 Dataset Structure

The pre-training tasks use the `c4/multilingual:3.0.1` dataset from TensorFlow Datasets. Each language has dedicated train and validation splits.

```mermaid
graph TB
    subgraph "TensorFlow Datasets"
        TFDS["c4/multilingual:3.0.1"]
    end
    
    subgraph "Language Splits"
        TrainSplit["Train: {lang}"]
        ValSplit["Validation: {lang}-validation"]
    end
    
    subgraph "Task Registration"
        TaskLoop["for lang in MC4_LANGS"]
        TaskReg["seqio.TaskRegistry.add"]
        TaskName["byt5_mc4.{lang}"]
    end
    
    subgraph "Configuration"
        MC4Langs["MC4_LANGS = tfds.text.c4.MC4_LANGUAGES"]
        Source["seqio.TfdsDataSource"]
    end
    
    MC4Langs --> TaskLoop
    TaskLoop --> TaskReg
    TFDS --> Source
    Source --> TaskReg
    TrainSplit --> Source
    ValSplit --> Source
    TaskReg --> TaskName
```

**Diagram: Task Registration Flow for mC4 Languages**

### Task Registration Pattern

Each language follows an identical registration pattern:

```python
# Pattern: byt5/tasks.py:58-80
seqio.TaskRegistry.add(
    "byt5_mc4.{lang}",  # Task name with underscores replacing hyphens
    source=seqio.TfdsDataSource(
        tfds_name="c4/multilingual:3.0.1",
        splits={
            "train": lang,
            "validation": f"{lang}-validation"
        }
    ),
    preprocessors=[...],
    output_features=DEFAULT_BYTE_OUTPUT_FEATURES,
    metric_fns=[]
)
```

**Language Normalization:** Language codes with hyphens (e.g., `zh-Latn`) are converted to underscores in task names (e.g., `byt5_mc4.zh_Latn`) at [byt5/tasks.py:59]().

**Sources:** [byt5/tasks.py:53-80]()

---

## Preprocessing Pipeline

The preprocessing pipeline for mC4 tasks differs from fine-tuning tasks because pre-training is unsupervised. The pipeline applies span corruption to create a denoising objective.

### Preprocessing Steps

```mermaid
flowchart TD
    Input["Raw Text from mC4"]
    
    Rekey["t5.data.preprocessors.rekey"]
    RekeyDesc["Discard 'inputs'<br/>Map 'text' → 'targets'"]
    
    Tokenize["seqio.preprocessors.tokenize"]
    TokenizeDesc["Convert to bytes<br/>using ByteVocabulary"]
    
    Cache["seqio.CacheDatasetPlaceholder"]
    
    Span["t5.data.preprocessors.span_corruption"]
    SpanDesc["Create corrupted 'inputs'<br/>from 'targets'<br/>MEAN_NOISE_SPAN_LENGTH=20"]
    
    EOS["seqio.preprocessors.append_eos_after_trim"]
    
    Output["Training Examples<br/>{inputs: corrupted, targets: original}"]
    
    Input --> Rekey
    Rekey --> RekeyDesc
    RekeyDesc --> Tokenize
    Tokenize --> TokenizeDesc
    TokenizeDesc --> Cache
    Cache --> Span
    Span --> SpanDesc
    SpanDesc --> EOS
    EOS --> Output
```

**Diagram: Pre-training Preprocessing Pipeline**

### Step-by-Step Breakdown

| Step | Function | Purpose | Line Reference |
|------|----------|---------|----------------|
| 1. **Rekey** | `t5.data.preprocessors.rekey` | Maps raw `text` field to `targets`, discards `inputs` | [byt5/tasks.py:67-72]() |
| 2. **Tokenize** | `seqio.preprocessors.tokenize` | Converts text to UTF-8 bytes using `ByteVocabulary` | [byt5/tasks.py:73]() |
| 3. **Cache** | `seqio.CacheDatasetPlaceholder` | Marks dataset for caching after expensive operations | [byt5/tasks.py:74]() |
| 4. **Span Corruption** | `t5.data.preprocessors.span_corruption` | Creates denoising task with mean noise span length of 20 bytes | [byt5/tasks.py:75-76]() |
| 5. **Append EOS** | `seqio.preprocessors.append_eos_after_trim` | Adds end-of-sequence token after trimming to length | [byt5/tasks.py:77]() |

**Span Corruption:** The constant `MEAN_NOISE_SPAN_LENGTH = 20` ([byt5/tasks.py:32]()) controls the average length of corrupted spans. This is applied at the byte level, meaning approximately 20 consecutive bytes are replaced with sentinel tokens.

**Sources:** [byt5/tasks.py:32](), [byt5/tasks.py:66-78]()

---

## Output Features

All pre-training tasks use byte-level vocabulary for both inputs and targets, defined in `DEFAULT_BYTE_OUTPUT_FEATURES`.

```mermaid
graph LR
    subgraph "Output Feature Configuration"
        DefaultFeatures["DEFAULT_BYTE_OUTPUT_FEATURES"]
        InputsFeature["inputs: ByteVocabulary"]
        TargetsFeature["targets: ByteVocabulary"]
    end
    
    subgraph "ByteVocabulary Properties"
        Vocab["t5.data.ByteVocabulary()"]
        Size["Vocabulary Size: 259"]
        Range["0-255: UTF-8 bytes<br/>256: PAD<br/>257: EOS<br/>258: UNK"]
    end
    
    DefaultFeatures --> InputsFeature
    DefaultFeatures --> TargetsFeature
    InputsFeature --> Vocab
    TargetsFeature --> Vocab
    Vocab --> Size
    Vocab --> Range
```

**Diagram: Byte-Level Output Features**

The configuration is defined at [byt5/tasks.py:43-46]():

```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

**No Metrics:** Pre-training tasks have `metric_fns=[]` ([byt5/tasks.py:80]()) because evaluation is not performed on the unsupervised pre-training data. Metrics are only used during fine-tuning on supervised tasks.

**Sources:** [byt5/tasks.py:43-46](), [byt5/tasks.py:79-80]()

---

## Mixture Composition

All individual language tasks are combined into a single mixture called `byt5_mc4` for joint multilingual pre-training.

### Mixture Registration

```mermaid
graph TB
    subgraph "Individual Tasks"
        T1["byt5_mc4.af"]
        T2["byt5_mc4.ar"]
        T3["byt5_mc4.zh"]
        Tdots["..."]
        Tn["byt5_mc4.zu"]
    end
    
    subgraph "Task List Construction"
        List["mc4 = [byt5_mc4.{lang} for lang in MC4_LANGS]"]
        Count["100+ language tasks"]
    end
    
    subgraph "Mixture Registry"
        MixReg["seqio.MixtureRegistry.add"]
        MixName["byt5_mc4"]
        Rate["default_rate=DEFAULT_MIX_RATE"]
    end
    
    subgraph "Sampling Strategy"
        DefaultRate["DEFAULT_MIX_RATE"]
        TempFunc["t5.data.rate_num_examples"]
        Temp["temperature=3.33"]
    end
    
    T1 --> List
    T2 --> List
    T3 --> List
    Tdots --> List
    Tn --> List
    
    List --> Count
    Count --> MixReg
    
    MixReg --> MixName
    Rate --> MixReg
    
    DefaultRate --> Rate
    DefaultRate --> TempFunc
    TempFunc --> Temp
```

**Diagram: Mixture Composition and Sampling Strategy**

### Code Implementation

The mixture is created at [byt5/tasks.py:82-83]():

```python
mc4 = ["byt5_mc4.{}".format(lang.replace("-", "_")) for lang in MC4_LANGS]
seqio.MixtureRegistry.add("byt5_mc4", mc4, default_rate=DEFAULT_MIX_RATE)
```

**Sources:** [byt5/tasks.py:82-83]()

---

## Sampling Strategy

### Temperature-Based Mixing

The mixture uses temperature-based sampling to balance examples across languages with different dataset sizes.

**Configuration:**

| Parameter | Value | Location |
|-----------|-------|----------|
| `DEFAULT_TEMPERATURE` | `1.0 / 0.3 = 3.33` | [byt5/tasks.py:33]() |
| `DEFAULT_MIX_RATE` | `rate_num_examples(temperature=3.33)` | [byt5/tasks.py:34-35]() |

The sampling rate is computed using `t5.data.rate_num_examples` with the specified temperature, which adjusts the probability of sampling from each language based on its dataset size.

### Sampling Formula

For a language task `i` with `N_i` examples:

```
sampling_rate_i ∝ (N_i)^(1/temperature)
sampling_rate_i ∝ (N_i)^(1/3.33)
sampling_rate_i ∝ (N_i)^0.3
```

**Effect:** This sub-linear scaling (exponent 0.3) up-samples low-resource languages relative to high-resource languages, preventing the model from being dominated by the largest datasets while still maintaining some correlation with dataset size.

**Sources:** [byt5/tasks.py:32-35]()

---

## Usage in Training

### Command-Line Example

To pre-train a ByT5 model on the mC4 mixture:

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_file="models/byt5.large.gin" \
  --gin_param="MIXTURE_NAME='byt5_mc4'" \
  --gin_param="BATCH_SIZE=256" \
  --model_dir="gs://your-bucket/byt5-pretrain" \
  --train_steps=1000000
```

**Key Parameters:**
- `--module_import="byt5.tasks"`: Imports the task registry from [byt5/tasks.py]()
- `MIXTURE_NAME='byt5_mc4'`: Specifies the pre-training mixture
- Task-specific sequence lengths are configured in separate `.gin` files (see [Sequence Length Configurations](#5.3))

**Sources:** Architecture reference from repository documentation

---

## Complete Task Registration Example

Below is the complete code structure for a single language task (example: Arabic):

```python
# Simplified from byt5/tasks.py:58-80
seqio.TaskRegistry.add(
    "byt5_mc4.ar",
    source=seqio.TfdsDataSource(
        tfds_name="c4/multilingual:3.0.1",
        splits={
            "train": "ar",
            "validation": "ar-validation"
        }
    ),
    preprocessors=[
        # Step 1: Rekey fields
        functools.partial(
            t5.data.preprocessors.rekey,
            key_map={
                "inputs": None,      # Discard inputs
                "targets": "text"    # Use text as targets
            }
        ),
        # Step 2: Tokenize with ByteVocabulary
        seqio.preprocessors.tokenize,
        # Step 3: Cache placeholder
        seqio.CacheDatasetPlaceholder(),
        # Step 4: Span corruption (creates denoising task)
        functools.partial(
            t5.data.preprocessors.span_corruption,
            mean_noise_span_length=20
        ),
        # Step 5: Append EOS after trimming
        seqio.preprocessors.append_eos_after_trim,
    ],
    output_features={
        "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
        "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
    },
    metric_fns=[]  # No evaluation metrics for pre-training
)
```

**Sources:** [byt5/tasks.py:58-80]()

---

## Summary Table

| Aspect | Configuration |
|--------|---------------|
| **Task Name Pattern** | `byt5_mc4.{lang}` (underscores replace hyphens) |
| **Number of Tasks** | 100+ (one per mC4 language) |
| **Mixture Name** | `byt5_mc4` |
| **Data Source** | `c4/multilingual:3.0.1` |
| **Pre-training Objective** | Span corruption denoising |
| **Mean Noise Span Length** | 20 bytes |
| **Vocabulary** | `ByteVocabulary` (259 tokens) |
| **Mixing Temperature** | 3.33 |
| **Evaluation Metrics** | None (unsupervised) |

**Sources:** [byt5/tasks.py:32-83]()

---

# Page: Natural Language Inference Tasks

# Natural Language Inference Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This page documents the Natural Language Inference (NLI) tasks registered in the ByT5 repository. NLI tasks involve determining whether a hypothesis is entailed by, contradicts, or is neutral to a given premise. The ByT5 implementation includes two primary NLI benchmarks:

- **XNLI**: Cross-lingual Natural Language Inference dataset covering 15 languages
- **PAWS-X**: Paraphrase Adversaries from Word Scrambling, covering multiple languages

For other task categories, see [Pre-training Tasks](#7.1), [Question Answering Tasks](#7.3), and [Other Task Categories](#7.4). For information about how tasks are registered and composed into mixtures, see [Task Registry](#3.1). For cross-lingual evaluation patterns, see [Cross-lingual Evaluation Strategies](#3.5).

---

## Overview

Natural Language Inference tasks in ByT5 follow consistent patterns across both XNLI and PAWS-X benchmarks:

| Aspect | XNLI | PAWS-X |
|--------|------|--------|
| **Languages** | 15 languages | 7 languages (en, de, es, fr, ja, ko, zh) |
| **Training Source** | MNLI (English) | PAWS (English) |
| **Evaluation Datasets** | XNLI dev/test splits | PAWS-X dev/test splits |
| **Task Type** | 3-way classification (entailment/neutral/contradiction) | Binary classification (paraphrase/different) |
| **Evaluation Metric** | Accuracy | Accuracy |
| **Zero-shot Pattern** | English training → multilingual evaluation | English training → multilingual evaluation |
| **Translate-train Pattern** | English + translated training data | English + translated training data |

Sources: [byt5/tasks.py:86-239]()

---

## XNLI Task Structure

### Task Registration Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        MNLI["multi_nli:1.1.0<br/>English training"]
        XNLI_DS["xnli:1.1.0<br/>Multilingual dev/test"]
        XTREME["xtreme_xnli:1.1.0<br/>Translated training"]
    end
    
    subgraph "Individual Tasks"
        TrainTask["byt5_xnli_train<br/>preprocessors.process_mnli"]
        DevTest["byt5_xnli_dev_test.{lang}<br/>15 language variants"]
        DevTestAll["byt5_xnli_dev_test.all_langs<br/>Combined evaluation"]
        TransTrain["byt5_xnli_translate_train.{lang}<br/>14 variants (no English)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_xnli_zeroshot<br/>16 tasks total"]
        TransTrainMix["byt5_xnli_translate_train<br/>30 tasks total"]
    end
    
    subgraph "Processing Pipeline"
        Preproc["preprocessors.process_xnli<br/>Format premise/hypothesis"]
        ByteToken["DEFAULT_PREPROCESSORS<br/>tokenize → ByteVocabulary"]
        Features["DEFAULT_BYTE_OUTPUT_FEATURES"]
    end
    
    MNLI --> TrainTask
    XNLI_DS --> DevTest
    XNLI_DS --> DevTestAll
    XTREME --> TransTrain
    
    TrainTask --> Preproc
    DevTest --> Preproc
    DevTestAll --> Preproc
    TransTrain --> Preproc
    
    Preproc --> ByteToken
    ByteToken --> Features
    
    TrainTask --> ZeroShot
    DevTest --> ZeroShot
    DevTestAll --> ZeroShot
    
    TrainTask --> TransTrainMix
    DevTest --> TransTrainMix
    DevTestAll --> TransTrainMix
    TransTrain --> TransTrainMix
    
    Features --> Metric["metrics.accuracy"]
```

Sources: [byt5/tasks.py:86-149]()

### XNLI Languages

The XNLI benchmark covers 15 languages defined at [byt5/tasks.py:90-93]():

```python
XNLI_LANGS = [
    "ar", "bg", "de", "el", "en", "es", "fr", "hi", "ru", "sw", "th", "tr",
    "ur", "vi", "zh"
]
```

### Individual XNLI Tasks

#### Training Task

**`byt5_xnli_train`** ([byt5/tasks.py:95-103]()):
- **Data Source**: `multi_nli:1.1.0` (English MNLI training split)
- **Preprocessor**: `preprocessors.process_mnli` - formats MultiNLI data into premise/hypothesis pairs
- **Splits**: `["train"]`
- **Metric**: `metrics.accuracy`

#### Evaluation Tasks

**`byt5_xnli_dev_test.{lang}`** ([byt5/tasks.py:104-115]()):
- **Data Source**: `xnli:1.1.0` 
- **Preprocessor**: `preprocessors.process_xnli` with `target_languages=[lang]` filter
- **Splits**: `["validation", "test"]`
- **Registered for**: All 15 XNLI languages
- **Metric**: `metrics.accuracy`

**`byt5_xnli_dev_test.all_langs`** ([byt5/tasks.py:129-139]()):
- **Data Source**: `xnli:1.1.0`
- **Preprocessor**: `preprocessors.process_xnli` with all XNLI languages
- **Splits**: `["validation", "test"]`
- **Purpose**: Combined evaluation across all languages
- **Metric**: `metrics.accuracy`

#### Translate-Train Tasks

**`byt5_xnli_translate_train.{lang}`** ([byt5/tasks.py:118-128]()):
- **Data Source**: `xtreme_xnli:1.1.0`
- **Preprocessor**: `preprocessors.process_xnli` with `target_languages=[lang]` filter
- **Splits**: `["train"]`
- **Registered for**: All XNLI languages except English (14 variants)
- **Purpose**: Machine-translated English training data for each target language
- **Metric**: `metrics.accuracy`

Sources: [byt5/tasks.py:95-139]()

### XNLI Mixtures

#### Zero-Shot Mixture

**`byt5_xnli_zeroshot`** ([byt5/tasks.py:140-142]()):

Composition:
```python
xnli_zeroshot = (["byt5_xnli_train", "byt5_xnli_dev_test.all_langs"] +
                 ["byt5_xnli_dev_test.{}".format(lang) for lang in XNLI_LANGS])
```

Total tasks: 17 (1 training + 1 combined eval + 15 language-specific evals)

**Strategy**: Train only on English MNLI data, evaluate on all 15 XNLI languages. This tests the model's ability to generalize across languages without seeing target language training data.

#### Translate-Train Mixture

**`byt5_xnli_translate_train`** ([byt5/tasks.py:143-149]()):

Composition:
```python
xnli_translate_train = xnli_zeroshot + [
    "byt5_xnli_translate_train.{}".format(lang)
    for lang in XNLI_LANGS
    if lang != "en"
]
```

Total tasks: 31 (17 from zero-shot + 14 translate-train tasks)

**Strategy**: Train on English MNLI plus machine-translated training data for all non-English languages, then evaluate on all languages. This provides the model with target language training data.

Sources: [byt5/tasks.py:140-149]()

---

## PAWS-X Task Structure

### Task Registration Architecture

```mermaid
graph TB
    subgraph "Data Sources"
        PAWS["paws_x_wiki/en:1.0.0<br/>English training"]
        PAWSX_DS["paws_x_wiki/{lang}:1.0.0<br/>Language-specific dev/test"]
        XTREME_PAWS["xtreme_pawsx/{lang}:1.0.0<br/>XTREME translations"]
        AllLangs["utils.pawsx_all_langs_dataset_fn<br/>Combined dataset"]
    end
    
    subgraph "Individual Tasks"
        TrainTask["byt5_paws<br/>English training only"]
        DevTest["byt5_pawsx_dev_test.{lang}<br/>7 language variants"]
        DevTestAll["byt5_pawsx_dev_test.all_langs<br/>Combined evaluation"]
        TransTrainOrig["byt5_pawsx_translate_train_original.{lang}<br/>7 variants"]
        TransTrain["byt5_pawsx_translate_train.{lang}<br/>6 variants (no English)"]
    end
    
    subgraph "Mixtures"
        ZeroShot["byt5_pawsx_zeroshot<br/>9 tasks total"]
        TransTrainMix["byt5_pawsx_translate_train<br/>15 tasks total"]
        TransTrainOrigMix["byt5_pawsx_translate_train_original<br/>15 tasks total"]
    end
    
    subgraph "Processing"
        GluePreproc["t5.data.preprocessors.glue<br/>benchmark_name='paws'<br/>label_names=['different_meaning', 'paraphrase']"]
        DefaultPreproc["DEFAULT_PREPROCESSORS<br/>tokenize → ByteVocabulary"]
        PostProc["string_label_to_class_id<br/>label_classes=['different_meaning', 'paraphrase']"]
    end
    
    PAWS --> TrainTask
    PAWSX_DS --> DevTest
    PAWSX_DS --> TransTrainOrig
    AllLangs --> DevTestAll
    XTREME_PAWS --> TransTrain
    
    TrainTask --> GluePreproc
    DevTest --> GluePreproc
    TransTrainOrig --> GluePreproc
    TransTrain --> GluePreproc
    DevTestAll --> GluePreproc
    
    GluePreproc --> DefaultPreproc
    DefaultPreproc --> PostProc
    
    TrainTask --> ZeroShot
    DevTest --> ZeroShot
    DevTestAll --> ZeroShot
    
    TrainTask --> TransTrainMix
    DevTest --> TransTrainMix
    DevTestAll --> TransTrainMix
    TransTrain --> TransTrainMix
    
    TransTrainOrig --> TransTrainOrigMix
    DevTest --> TransTrainOrigMix
    DevTestAll --> TransTrainOrigMix
    
    PostProc --> Metric["metrics.accuracy"]
```

Sources: [byt5/tasks.py:151-239]()

### PAWS-X Languages

PAWS-X languages are defined in `multilingual_t5.utils.PAWSX_LANGS` (referenced at [byt5/tasks.py:175]()):
- English (en)
- German (de)
- Spanish (es)
- French (fr)
- Japanese (ja)
- Korean (ko)
- Chinese (zh)

Total: 7 languages

### PAWS-X Label Configuration

PAWS-X uses binary classification ([byt5/tasks.py:152-164]()):

```python
label_names = ["different_meaning", "paraphrase"]
text_preprocessor = [
    functools.partial(
        t5.data.preprocessors.glue,
        benchmark_name="paws",
        label_names=label_names,
        feature_names=["sentence1", "sentence2"],
        id_key=None)
]

postprocess_fn = functools.partial(
        t5.data.postprocessors.string_label_to_class_id,
        label_classes=label_names)
```

Sources: [byt5/tasks.py:152-164]()

### Individual PAWS-X Tasks

#### Training Task

**`byt5_paws`** ([byt5/tasks.py:166-173]()):
- **Data Source**: `paws_x_wiki/en:1.0.0` (English PAWS training split)
- **Splits**: `["train"]`
- **Preprocessor**: GLUE-style preprocessing for paraphrase detection
- **Postprocessor**: `string_label_to_class_id`
- **Metric**: `metrics.accuracy`

#### Evaluation Tasks

**`byt5_pawsx_dev_test.{lang}`** ([byt5/tasks.py:175-184]()):
- **Data Source**: `paws_x_wiki/{lang}:1.0.0`
- **Splits**: `["validation", "test"]`
- **Registered for**: All 7 PAWS-X languages
- **Preprocessor**: Same GLUE-style preprocessing
- **Metric**: `metrics.accuracy`

**`byt5_pawsx_dev_test.all_langs`** ([byt5/tasks.py:207-215]()):
- **Data Source**: `utils.pawsx_all_langs_dataset_fn` (custom function)
- **Splits**: `["validation", "test"]`
- **Purpose**: Combined evaluation across all languages
- **Metric**: `metrics.accuracy`

#### Translate-Train Tasks (PAWS-X Original)

**`byt5_pawsx_translate_train_original.{lang}`** ([byt5/tasks.py:187-194]()):
- **Data Source**: `paws_x_wiki/{lang}:1.0.0`
- **Splits**: `["train"]`
- **Registered for**: All 7 PAWS-X languages
- **Purpose**: Uses machine translations provided by the PAWS-X paper
- **Metric**: `metrics.accuracy`

#### Translate-Train Tasks (XTREME)

**`byt5_pawsx_translate_train.{lang}`** ([byt5/tasks.py:196-205]()):
- **Data Source**: `xtreme_pawsx/{lang}:1.0.0`
- **Splits**: `["train"]`
- **Registered for**: All PAWS-X languages except English (6 variants)
- **Purpose**: Uses machine translations provided by the XTREME paper
- **Metric**: `metrics.accuracy`

Sources: [byt5/tasks.py:166-215]()

### PAWS-X Mixtures

#### Zero-Shot Mixture

**`byt5_pawsx_zeroshot`** ([byt5/tasks.py:217-222]()):

Composition:
```python
pawsx_eval = [
    "byt5_pawsx_dev_test.{}".format(lang) for lang in utils.PAWSX_LANGS
] + ["byt5_pawsx_dev_test.all_langs"]
pawsx = ["byt5_paws"] +  pawsx_eval
```

Total tasks: 9 (1 training + 7 language-specific evals + 1 combined eval)

**Strategy**: Train only on English PAWS data, evaluate on all 7 PAWS-X languages.

#### Translate-Train Mixture (XTREME)

**`byt5_pawsx_translate_train`** ([byt5/tasks.py:224-230]()):

Composition:
```python
pawsx_translate_train = ["byt5_paws"] + [
    "byt5_pawsx_translate_train.{}".format(lang)
    for lang in utils.PAWSX_LANGS
    if lang != "en"
] + pawsx_eval
```

Total tasks: 15 (1 English training + 6 translate-train tasks + 8 eval tasks)

**Strategy**: Train on English PAWS plus XTREME-provided translations for non-English languages.

#### Translate-Train Mixture (Original)

**`byt5_pawsx_translate_train_original`** ([byt5/tasks.py:232-239]()):

Composition:
```python
pawsx_translate_train_original = [
    "byt5_pawsx_translate_train_original.{}".format(lang)
    for lang in utils.PAWSX_LANGS
] + pawsx_eval
```

Total tasks: 15 (7 translate-train tasks + 8 eval tasks)

**Strategy**: Train on PAWS-X paper's original translations for all languages.

**Note**: There appears to be a bug in the implementation at [byt5/tasks.py:238]() where `pawsx_translate_train` is registered instead of `pawsx_translate_train_original`.

Sources: [byt5/tasks.py:217-239]()

---

## Data Flow and Processing

### NLI Task Processing Pipeline

```mermaid
flowchart TD
    subgraph "Raw Data"
        RawPremise["Raw Premise Text"]
        RawHypothesis["Raw Hypothesis Text"]
        RawLabel["Raw Label"]
    end
    
    subgraph "Task-Specific Preprocessing"
        XNLI_Proc["preprocessors.process_xnli<br/>or<br/>preprocessors.process_mnli"]
        PAWS_Proc["t5.data.preprocessors.glue<br/>benchmark_name='paws'"]
    end
    
    subgraph "Text Formatting"
        XNLIFormat["Format: 'xnli: premise: {premise} hypothesis: {hypothesis}'<br/>Target: label text"]
        PAWSFormat["Format: 'paws sentence1: {s1} sentence2: {s2}'<br/>Target: label text"]
    end
    
    subgraph "DEFAULT_PREPROCESSORS"
        Tokenize["seqio.preprocessors.tokenize<br/>→ ByteVocabulary"]
        Cache["seqio.CacheDatasetPlaceholder"]
        AppendEOS["seqio.preprocessors.append_eos_after_trim"]
    end
    
    subgraph "Output"
        Features["DEFAULT_BYTE_OUTPUT_FEATURES<br/>inputs: ByteVocabulary<br/>targets: ByteVocabulary"]
        Dataset["tf.data.Dataset<br/>byte-level sequences"]
    end
    
    subgraph "Postprocessing & Evaluation"
        PostProc["Postprocessor<br/>(PAWS only: string_label_to_class_id)"]
        Metric["metrics.accuracy"]
    end
    
    RawPremise --> XNLI_Proc
    RawHypothesis --> XNLI_Proc
    RawLabel --> XNLI_Proc
    
    RawPremise --> PAWS_Proc
    RawHypothesis --> PAWS_Proc
    RawLabel --> PAWS_Proc
    
    XNLI_Proc --> XNLIFormat
    PAWS_Proc --> PAWSFormat
    
    XNLIFormat --> Tokenize
    PAWSFormat --> Tokenize
    
    Tokenize --> Cache
    Cache --> AppendEOS
    AppendEOS --> Features
    Features --> Dataset
    
    Dataset --> PostProc
    PostProc --> Metric
```

Sources: [byt5/tasks.py:37-46](), [byt5/tasks.py:98-103](), [byt5/tasks.py:152-164]()

### Preprocessing Details

Both XNLI and PAWS-X tasks use the standard ByT5 preprocessing pipeline defined in `DEFAULT_PREPROCESSORS` ([byt5/tasks.py:37-41]()):

1. **`seqio.preprocessors.tokenize`**: Converts text to UTF-8 bytes using `ByteVocabulary`
2. **`seqio.CacheDatasetPlaceholder()`**: Marks location for dataset caching
3. **`seqio.preprocessors.append_eos_after_trim`**: Trims to max length and appends end-of-sequence token

The output features are defined in `DEFAULT_BYTE_OUTPUT_FEATURES` ([byt5/tasks.py:43-46]()):

```python
DEFAULT_BYTE_OUTPUT_FEATURES = {
    "inputs": t5.data.Feature(vocabulary=t5.data.ByteVocabulary()),
    "targets": t5.data.Feature(vocabulary=t5.data.ByteVocabulary())
}
```

Sources: [byt5/tasks.py:37-46]()

---

## Cross-lingual Evaluation Patterns

### Zero-Shot Pattern

Both XNLI and PAWS-X implement zero-shot cross-lingual evaluation:

| Mixture | Training Data | Evaluation Data | Purpose |
|---------|---------------|-----------------|---------|
| `byt5_xnli_zeroshot` | English MNLI only | All 15 XNLI languages | Test language transfer without target language training |
| `byt5_pawsx_zeroshot` | English PAWS only | All 7 PAWS-X languages | Test language transfer without target language training |

This pattern tests the model's ability to perform NLI in languages it was not explicitly trained on, relying on byte-level representations and multilingual pre-training.

### Translate-Train Pattern

Translate-train mixtures include translated training data:

| Mixture | Training Data | Translation Source | Languages |
|---------|---------------|-------------------|-----------|
| `byt5_xnli_translate_train` | English + translated MNLI | XTREME paper | 15 languages |
| `byt5_pawsx_translate_train` | English + translated PAWS | XTREME paper | 7 languages |
| `byt5_pawsx_translate_train_original` | Translated PAWS | PAWS-X paper | 7 languages |

The translate-train approach provides the model with target language examples during training, typically improving performance but reducing the purity of the cross-lingual transfer test.

Sources: [byt5/tasks.py:140-149](), [byt5/tasks.py:217-239]()

---

## Configuration and Usage

### Task Mixture Rates

All NLI mixtures use `default_rate=1.0` ([byt5/tasks.py:142](), [byt5/tasks.py:222]()), meaning tasks within each mixture are sampled uniformly (with equal probability).

### Accessing Tasks

Tasks and mixtures can be accessed via `seqio.TaskRegistry` and `seqio.MixtureRegistry`:

```python
# Get individual task
xnli_train = seqio.TaskRegistry.get("byt5_xnli_train")

# Get mixture
xnli_zeroshot_mix = seqio.MixtureRegistry.get("byt5_xnli_zeroshot")

# Get dataset
dataset = xnli_train.get_dataset(
    sequence_length={"inputs": 1024, "targets": 189},
    split="train"
)
```

### Fine-tuning Example

To fine-tune a ByT5 model on XNLI zero-shot:

```bash
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_xnli_zeroshot'" \
  --gin_file="models/byt5.large.gin" \
  --gin_file="sequence_lengths/xnli.gin" \
  --init_checkpoint="gs://t5-data/pretrained_models/byt5/large/model.ckpt-1000000"
```

For detailed fine-tuning instructions, see [Fine-tuning Workflow](#4.2).

Sources: [byt5/tasks.py:140-149]()

---

## Task Summary Tables

### XNLI Task Overview

| Task Name | Data Source | Splits | Languages | Purpose |
|-----------|-------------|--------|-----------|---------|
| `byt5_xnli_train` | `multi_nli:1.1.0` | train | en | Training on English MNLI |
| `byt5_xnli_dev_test.{lang}` | `xnli:1.1.0` | validation, test | 15 | Language-specific evaluation |
| `byt5_xnli_dev_test.all_langs` | `xnli:1.1.0` | validation, test | 15 | Combined evaluation |
| `byt5_xnli_translate_train.{lang}` | `xtreme_xnli:1.1.0` | train | 14 (no en) | Translated training data |

**Mixtures:**
- `byt5_xnli_zeroshot`: 17 tasks (1 train + 16 eval)
- `byt5_xnli_translate_train`: 31 tasks (1 English train + 14 translated train + 16 eval)

### PAWS-X Task Overview

| Task Name | Data Source | Splits | Languages | Purpose |
|-----------|-------------|--------|-----------|---------|
| `byt5_paws` | `paws_x_wiki/en:1.0.0` | train | en | Training on English PAWS |
| `byt5_pawsx_dev_test.{lang}` | `paws_x_wiki/{lang}:1.0.0` | validation, test | 7 | Language-specific evaluation |
| `byt5_pawsx_dev_test.all_langs` | Custom function | validation, test | 7 | Combined evaluation |
| `byt5_pawsx_translate_train_original.{lang}` | `paws_x_wiki/{lang}:1.0.0` | train | 7 | PAWS-X paper translations |
| `byt5_pawsx_translate_train.{lang}` | `xtreme_pawsx/{lang}:1.0.0` | train | 6 (no en) | XTREME translations |

**Mixtures:**
- `byt5_pawsx_zeroshot`: 9 tasks (1 train + 8 eval)
- `byt5_pawsx_translate_train`: 15 tasks (1 English train + 6 translated train + 8 eval)
- `byt5_pawsx_translate_train_original`: 15 tasks (7 translated train + 8 eval)

Sources: [byt5/tasks.py:86-239]()

---

## Related Documentation

- For information about task registration mechanics and the registry system, see [Task Registry (tasks.py)](#3.1)
- For details on the preprocessing pipeline and byte-level tokenization, see [Preprocessing and Data Flow](#3.4)
- For cross-lingual evaluation strategies applied across all task types, see [Cross-lingual Evaluation Strategies](#3.5)
- For Question Answering tasks (TyDiQA, SQuAD, XQuAD, MLQA), see [Question Answering Tasks](#7.3)
- For pre-training on mC4, see [Pre-training Tasks](#7.1)
- For evaluation metrics implementation, see [Metrics Implementation](#6.1)

---

# Page: Question Answering Tasks

# Question Answering Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



This document provides a comprehensive reference for the Question Answering (QA) tasks registered in the ByT5 repository. These tasks cover four major cross-lingual QA benchmarks: TyDiQA GoldP, SQuAD, XQuAD, and MLQA. Each benchmark includes multiple task variants that support different cross-lingual evaluation strategies (zero-shot, translate-train, and multilingual).

For information about other task categories such as Natural Language Inference or Named Entity Recognition, see [Other Task Categories](#7.4). For details on the overall task registration system and preprocessing pipeline, see [Task Registry](#3.1) and [Preprocessing and Data Flow](#3.4).

## Overview

All QA tasks in ByT5 follow a consistent pattern:
- **Dataset Source**: TensorFlow Datasets (TFDS) accessed via `seqio.TfdsDataSource`
- **Preprocessor**: `preprocessors.xquad` for formatting context-question-answer triples
- **Postprocessor**: `t5.data.postprocessors.qa` for extracting answer spans
- **Output Features**: `DEFAULT_BYTE_OUTPUT_FEATURES` using `ByteVocabulary`
- **Metrics**: Primarily `metrics.squad` (F1 and exact match), with MLQA using language-specific variants

The tasks are organized into individual task registrations and composed into mixtures that implement specific evaluation strategies.

**Sources**: [byt5/tasks.py:242-435]()

## Task Architecture

The following diagram illustrates how QA tasks are structured and composed into evaluation mixtures:

```mermaid
graph TB
    subgraph "Dataset Sources"
        TyDiQA["TyDiQA GoldP<br/>tfds: tydi_qa/goldp:2.1.0<br/>9 languages"]
        SQuAD["SQuAD v1.1<br/>tfds: squad/v1.1:3.0.0<br/>English only"]
        XQuAD["XQuAD<br/>tfds: xquad/{lang}:3.0.0<br/>11 languages"]
        MLQA["MLQA<br/>tfds: mlqa/{lang}:1.0.0<br/>7 languages"]
    end
    
    subgraph "Preprocessing Pipeline"
        XQuADPrep["preprocessors.xquad<br/>Format: context + question → answer"]
        DefaultPrep["DEFAULT_PREPROCESSORS<br/>tokenize + cache + append_eos"]
        ByteFeatures["DEFAULT_BYTE_OUTPUT_FEATURES<br/>ByteVocabulary"]
    end
    
    subgraph "Task Registry"
        TyDiQATrain["byt5_tydiqa_train_dev"]
        TyDiQADev["byt5_tydiqa_dev.{lang}<br/>9 languages"]
        TyDiQAZero["byt5_tydiqa_train.en"]
        TyDiQATrans["byt5_tydiqa_translate_train.{lang}<br/>8 languages"]
        
        SQuADTask["byt5_squad_train_dev"]
        
        XQuADTrain["byt5_xquad_translate_train_dev.{lang}<br/>8 languages"]
        XQuADTest["byt5_xquad_test.{lang}<br/>11 languages"]
        XQuADAll["byt5_xquad_test.all_langs"]
        
        MLQADev["byt5_mlqa_dev_test.{lang}<br/>7 languages"]
    end
    
    subgraph "Evaluation Mixtures"
        TyDiQAMix["byt5_tydiqa"]
        TyDiQAZeroMix["byt5_tydiqa_zeroshot"]
        TyDiQATransMix["byt5_tydiqa_translate_train"]
        
        XQuADZeroMix["byt5_xquad_zeroshot"]
        XQuADTransMix["byt5_xquad_translate_train"]
        
        MLQAZeroMix["byt5_mlqa_zeroshot"]
        MLQATransMix["byt5_mlqa_translate_train"]
    end
    
    TyDiQA --> XQuADPrep
    SQuAD --> XQuADPrep
    XQuAD --> XQuADPrep
    MLQA --> XQuADPrep
    
    XQuADPrep --> DefaultPrep
    DefaultPrep --> ByteFeatures
    
    ByteFeatures --> TyDiQATrain
    ByteFeatures --> TyDiQADev
    ByteFeatures --> TyDiQAZero
    ByteFeatures --> TyDiQATrans
    ByteFeatures --> SQuADTask
    ByteFeatures --> XQuADTrain
    ByteFeatures --> XQuADTest
    ByteFeatures --> XQuADAll
    ByteFeatures --> MLQADev
    
    TyDiQATrain --> TyDiQAMix
    TyDiQADev --> TyDiQAMix
    TyDiQADev --> TyDiQAZeroMix
    TyDiQADev --> TyDiQATransMix
    
    TyDiQAZero --> TyDiQAZeroMix
    TyDiQAZero --> TyDiQATransMix
    TyDiQATrans --> TyDiQATransMix
    
    SQuADTask --> XQuADZeroMix
    SQuADTask --> XQuADTransMix
    SQuADTask --> MLQAZeroMix
    SQuADTask --> MLQATransMix
    
    XQuADTest --> XQuADZeroMix
    XQuADTest --> XQuADTransMix
    XQuADAll --> XQuADZeroMix
    XQuADAll --> XQuADTransMix
    
    XQuADTrain --> XQuADTransMix
    XQuADTrain --> MLQATransMix
    
    MLQADev --> MLQAZeroMix
    MLQADev --> MLQATransMix
```

**Sources**: [byt5/tasks.py:242-435]()

## TyDiQA GoldP Tasks

TyDiQA (Typologically Diverse Question Answering) GoldP is a multilingual extractive QA benchmark covering 9 languages. The ByT5 repository implements three evaluation strategies for TyDiQA.

### Base TyDiQA Task

The base task trains and evaluates on all available TyDiQA data across all languages.

| Task Name | Data Source | Splits | Languages |
|-----------|-------------|--------|-----------|
| `byt5_tydiqa_train_dev` | `tydi_qa/goldp:2.1.0` | train, validation | all 9 languages |
| `byt5_tydiqa_dev.{lang}` | `tydi_qa/goldp:2.1.0` | validation-{lang} | ar, bn, en, fi, id, ko, ru, sw, te |

**Mixture**: `byt5_tydiqa` (lines [272-274]())
- Combines training and all language-specific dev tasks
- Default rate: 1.0

**Sources**: [byt5/tasks.py:246-274]()

### Zero-Shot TyDiQA

The zero-shot configuration matches the XTREME benchmark setup, where training occurs only on English TyDiQA data, with evaluation on all 9 languages.

| Task Name | Data Source | Splits | Filter |
|-----------|-------------|--------|--------|
| `byt5_tydiqa_train.en` | `tydi_qa/goldp:2.1.0` | train | English examples only via `preprocessors.filter_tydiqa_by_language` |

**Mixture**: `byt5_tydiqa_zeroshot` (lines [296-299]())
- Training: `byt5_tydiqa_train.en`
- Evaluation: `byt5_tydiqa_dev.{lang}` for all 9 languages
- Default rate: 1.0

**Sources**: [byt5/tasks.py:281-299]()

### Translate-Train TyDiQA

The translate-train configuration augments English training data with machine-translated training data for each target language.

| Task Name | Data Source | Splits | Languages |
|-----------|-------------|--------|-----------|
| `byt5_tydiqa_translate_train.{lang}` | `tydi_qa/goldp:2.1.0` | translate-train-{lang} | ar, bn, fi, id, ko, ru, sw, te (8 non-English) |

**Mixture**: `byt5_tydiqa_translate_train` (lines [320-326]())
- Training: `byt5_tydiqa_train.en` + `byt5_tydiqa_translate_train.{lang}` for 8 non-English languages
- Evaluation: `byt5_tydiqa_dev.{lang}` for all 9 languages
- Default rate: 1.0

**Sources**: [byt5/tasks.py:303-326]()

## SQuAD Tasks

Stanford Question Answering Dataset (SQuAD) v1.1 provides English-only extractive QA data. It serves as the primary training data for zero-shot cross-lingual evaluation.

| Task Name | Data Source | Splits | Usage |
|-----------|-------------|--------|-------|
| `byt5_squad_train_dev` | `squad/v1.1:3.0.0` | train, validation | Training data for XQuAD and MLQA zero-shot mixtures |

The task uses:
- Preprocessor: `preprocessors.xquad` (same as multilingual QA tasks)
- Postprocessor: `t5.data.postprocessors.qa`
- Metric: `metrics.squad` (F1 and exact match)

**Sources**: [byt5/tasks.py:329-339]()

## XQuAD Tasks

XQuAD (Cross-lingual Question Answering Dataset) extends SQuAD to 11 languages by translating the SQuAD dev set. It includes both test data and machine-translated training data.

### XQuAD Translate-Train Data

Machine-translated training and dev data for 8 languages:

| Task Name | Data Source | Splits | Languages |
|-----------|-------------|--------|-----------|
| `byt5_xquad_translate_train_dev.{lang}` | `xquad/{lang}:3.0.0` | translate-train, translate-dev | ar, de, el, hi, ru, th, tr, vi |

Languages are defined in `utils.XQUAD_LANGS_TRAIN_DEV`.

**Sources**: [byt5/tasks.py:342-357]()

### XQuAD Test Data

Test sets for 11 languages with an additional combined test set:

| Task Name | Data Source | Splits | Languages |
|-----------|-------------|--------|-----------|
| `byt5_xquad_test.{lang}` | `xquad/{lang}:3.0.0` | test | ar, de, el, en, es, hi, ru, th, tr, vi, zh |
| `byt5_xquad_test.all_langs` | `utils.xquad_all_langs_dataset_fn` | test | Combined dataset of all languages |

Languages are defined in `utils.XQUAD_LANGS_TEST`.

**Sources**: [byt5/tasks.py:359-383]()

### XQuAD Evaluation Mixtures

**Zero-Shot Mixture** (`byt5_xquad_zeroshot`, lines [385-391]()):
- Training: `byt5_squad_train_dev` (English SQuAD only)
- Evaluation: `byt5_xquad_test.all_langs` + per-language test tasks
- Default rate: 1.0

**Translate-Train Mixture** (`byt5_xquad_translate_train`, lines [398-403]()):
- Training: `byt5_squad_train_dev` + `byt5_xquad_translate_train_dev.{lang}` for 8 languages
- Evaluation: `byt5_xquad_test.all_langs` + per-language test tasks
- Default rate: 1.0
- Note: This follows the FILTER baseline which includes English data, unlike some XTREME baselines

**Sources**: [byt5/tasks.py:385-403]()

## MLQA Tasks

MLQA (Multilingual Question Answering) provides parallel QA data in 7 languages with cross-lingual evaluation capabilities.

### MLQA Dev and Test Tasks

| Task Name | Data Source | Splits | Languages | Metric |
|-----------|-------------|--------|-----------|--------|
| `byt5_mlqa_dev_test.{lang}` | `mlqa/{lang}:1.0.0` | validation, test | ar, de, en, es, hi, vi, zh | `mt5_metrics.mlqa` (language-specific) |

Unlike other QA tasks, MLQA uses language-specific metric functions via `functools.partial(mt5_metrics.mlqa, lang=lang)`. This accounts for language-specific tokenization differences when computing F1 and exact match scores.

**Sources**: [byt5/tasks.py:408-420]()

### MLQA Evaluation Mixtures

**Zero-Shot Mixture** (`byt5_mlqa_zeroshot`, lines [422-425]()):
- Training: `byt5_squad_train_dev` (English SQuAD only)
- Evaluation: `byt5_mlqa_dev_test.{lang}` for all 7 languages
- Default rate: 1.0

**Translate-Train Mixture** (`byt5_mlqa_translate_train`, lines [427-435]()):
- Training: `byt5_squad_train_dev` + `byt5_xquad_translate_train_dev.{lang}` for 6 non-English languages
- Evaluation: `byt5_mlqa_dev_test.{lang}` for all 7 languages
- Default rate: 1.0
- Note: Uses XQuAD translated training data, as MLQA does not provide its own translated training splits

**Sources**: [byt5/tasks.py:427-435]()

## Preprocessing and Postprocessing Pipeline

All QA tasks share a common processing pipeline that converts raw examples into the appropriate format for byte-level sequence-to-sequence modeling.

```mermaid
flowchart TD
    Raw["Raw QA Example<br/>{context, question, answers}"]
    
    XQuADPrep["preprocessors.xquad<br/>Format to T5 QA format"]
    
    Tokenize["seqio.preprocessors.tokenize<br/>ByteVocabulary.encode()"]
    
    Cache["seqio.CacheDatasetPlaceholder()<br/>Mark for dataset caching"]
    
    AppendEOS["seqio.preprocessors.append_eos_after_trim<br/>Trim to max length + add EOS"]
    
    Features["Output Features<br/>inputs: ByteVocabulary<br/>targets: ByteVocabulary"]
    
    Postprocess["t5.data.postprocessors.qa<br/>Extract answer span"]
    
    Metrics["Evaluation Metrics<br/>metrics.squad: F1 + EM<br/>OR mt5_metrics.mlqa"]
    
    Raw --> XQuADPrep
    XQuADPrep --> Tokenize
    Tokenize --> Cache
    Cache --> AppendEOS
    AppendEOS --> Features
    Features --> Postprocess
    Postprocess --> Metrics
```

### Preprocessing Details

1. **`preprocessors.xquad`** (lines [251, 265, 286, 313, 334, 352, 365, 378, 415]()): 
   - Formats context, question, and answer into T5's QA format
   - Input: `"question: {question} context: {context}"`
   - Target: `"{answer_text}"`

2. **`DEFAULT_PREPROCESSORS`** (lines [37-41]()):
   - `seqio.preprocessors.tokenize`: Converts text to byte IDs using `ByteVocabulary`
   - `seqio.CacheDatasetPlaceholder()`: Marks where dataset caching should occur
   - `seqio.preprocessors.append_eos_after_trim`: Trims sequences to max length and appends EOS token

3. **`DEFAULT_BYTE_OUTPUT_FEATURES`** (lines [43-46]()):
   - Both inputs and targets use `t5.data.ByteVocabulary()` (no tokenization, direct UTF-8 byte encoding)

### Postprocessing and Metrics

- **Postprocessor**: `t5.data.postprocessors.qa` (lines [254, 268, 291, 316, 337, 355, 368, 381, 418]())
  - Extracts the predicted answer span from the model output
  - Compares against gold answer spans

- **Metrics**:
  - `metrics.squad` (lines [256, 270, 293, 318, 339, 357, 370, 383]()): Standard SQuAD metrics (F1 score and exact match)
  - `mt5_metrics.mlqa` (line [420]()): Language-specific MLQA metrics that handle different tokenization rules

**Sources**: [byt5/tasks.py:37-46](), [byt5/tasks.py:242-435]()

## Evaluation Strategies Summary

The table below summarizes the three main cross-lingual evaluation strategies implemented across QA tasks:

| Strategy | Training Data | Evaluation Data | Mixtures |
|----------|---------------|-----------------|----------|
| **Zero-Shot** | English only (SQuAD or TyDiQA-en) | All target languages | `byt5_xquad_zeroshot`<br/>`byt5_mlqa_zeroshot`<br/>`byt5_tydiqa_zeroshot` |
| **Translate-Train** | English + machine-translated data for each target language | All target languages | `byt5_xquad_translate_train`<br/>`byt5_mlqa_translate_train`<br/>`byt5_tydiqa_translate_train` |
| **Multilingual** | All languages combined | All languages | `byt5_tydiqa` |

For more details on cross-lingual evaluation patterns and their theoretical motivations, see [Cross-lingual Evaluation Strategies](#3.5).

**Sources**: [byt5/tasks.py:242-435]()

## Language Coverage

The following table summarizes language coverage across all QA benchmarks:

| Language | Code | TyDiQA | SQuAD | XQuAD | MLQA |
|----------|------|--------|-------|-------|------|
| Arabic | ar | ✓ | | ✓ | ✓ |
| Bengali | bn | ✓ | | | |
| German | de | | | ✓ | ✓ |
| Greek | el | | | ✓ | |
| English | en | ✓ | ✓ | ✓ | ✓ |
| Spanish | es | | | ✓ | ✓ |
| Finnish | fi | ✓ | | | |
| Hindi | hi | | | ✓ | ✓ |
| Indonesian | id | ✓ | | | |
| Korean | ko | ✓ | | | |
| Russian | ru | ✓ | | ✓ | |
| Swahili | sw | ✓ | | | |
| Telugu | te | ✓ | | | |
| Thai | th | | | ✓ | |
| Turkish | tr | | | ✓ | |
| Vietnamese | vi | | | ✓ | ✓ |
| Chinese | zh | | | ✓ | ✓ |
| **Total** | | **9** | **1** | **11** | **7** |

**Sources**: [byt5/tasks.py:245](), [byt5/tasks.py:280](), [byt5/tasks.py:406]()

## Task Usage Examples

To fine-tune a ByT5 model on QA tasks, specify the appropriate mixture name via the `MIXTURE_NAME` gin parameter:

```bash
# Zero-shot XQuAD (train on English SQuAD, evaluate on 11 languages)
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_xquad_zeroshot'" \
  --gin_file="byt5/byt5.base.gin" \
  ...

# Multilingual TyDiQA (train and evaluate on all 9 languages)
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_tydiqa'" \
  --gin_file="byt5/byt5.base.gin" \
  ...

# Translate-train MLQA (English + translated data)
python -m t5.models.mesh_transformer_main \
  --module_import="byt5.tasks" \
  --gin_param="MIXTURE_NAME='byt5_mlqa_translate_train'" \
  --gin_file="byt5/byt5.base.gin" \
  ...
```

For complete fine-tuning instructions including checkpoint loading and TPU configuration, see [Fine-tuning Workflow](#4.2).

**Sources**: [byt5/tasks.py:142](), [byt5/tasks.py:222](), [byt5/tasks.py:274](), [byt5/tasks.py:299](), [byt5/tasks.py:326](), [byt5/tasks.py:391](), [byt5/tasks.py:403](), [byt5/tasks.py:425](), [byt5/tasks.py:435]()

---

# Page: Other Task Categories

# Other Task Categories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [byt5/tasks.py](byt5/tasks.py)

</details>



## Purpose and Scope

This page documents the remaining task categories in the ByT5 repository that are not covered in pre-training ([7.1](#7.1)), natural language inference ([7.2](#7.2)), or question answering ([7.3](#7.3)) sections. These include:

- **SuperGLUE** and **GLUE** benchmark tasks for English language understanding
- **WMT** translation tasks for various language pairs
- **WikiAnn** named entity recognition tasks across 40 languages
- **Summarization** tasks including WikiLingua and GEM-XSum

All tasks follow the same byte-level processing pipeline described in [3.4](#3.4) and use the `DEFAULT_BYTE_OUTPUT_FEATURES` defined in [byt5/tasks.py:43-46]().

---

## SuperGLUE Tasks

SuperGLUE is a benchmark for evaluating English language understanding systems across diverse natural language understanding tasks. ByT5 implements all SuperGLUE tasks using byte-level processing.

### Task Registration

The SuperGLUE tasks are automatically registered by iterating over all `builder_configs` from TensorFlow Datasets, with special handling for certain tasks:

**Task Registration Flow:**
```mermaid
graph TD
    TFDS["tfds.text.super_glue.SuperGlue<br/>builder_configs"]
    
    Iterator["Iterate over configs<br/>[byt5/tasks.py:471-474]()"]
    
    WSCCheck{"Is WSC task?"}
    AXBCheck{"Is AXB task?"}
    
    StandardPreproc["Standard Text Preprocessor<br/>get_glue_text_preprocessor"]
    AXBPreproc["AXB Rekey Preprocessor<br/>sentence1→premise, sentence2→hypothesis"]
    
    DefaultPreproc["DEFAULT_PREPROCESSORS<br/>tokenize, cache, append_eos"]
    
    TaskReg["seqio.TaskRegistry.add<br/>byt5_super_glue_*_v102"]
    
    TFDS --> Iterator
    Iterator --> WSCCheck
    WSCCheck -->|Yes| CustomWSC["Custom WSC handling<br/>See below"]
    WSCCheck -->|No| AXBCheck
    AXBCheck -->|Yes| AXBPreproc
    AXBCheck -->|No| StandardPreproc
    AXBPreproc --> DefaultPreproc
    StandardPreproc --> DefaultPreproc
    DefaultPreproc --> TaskReg
```

Sources: [byt5/tasks.py:470-498]()

### Special Task Implementations

#### Winograd Schema Challenge (WSC)

WSC requires special preprocessing and is split into separate training and evaluation tasks:

| Task Name | Split | Preprocessor | Correct Referent Only | Metric |
|-----------|-------|--------------|----------------------|---------|
| `byt5_super_glue_wsc_v102_simple_train` | train | `wsc_simple` | True | None |
| `byt5_super_glue_wsc_v102_simple_eval` | validation, test | `wsc_simple` | False | accuracy |

Sources: [byt5/tasks.py:513-536]()

#### Definite Pronoun Resolution (DPR)

An additional pronoun resolution task is registered separately:

```python
# Task: byt5_dpr_v001_simple
# Source: definite_pronoun_resolution:1.1.0
# Preprocessor: definite_pronoun_resolution_simple
# Metric: accuracy
```

Sources: [byt5/tasks.py:502-510]()

### SuperGLUE Tasks Table

| Task Name | TFDS Dataset | Metric | Test-Only |
|-----------|--------------|--------|-----------|
| `byt5_super_glue_boolq_v102` | super_glue/boolq:1.0.2 | accuracy | No |
| `byt5_super_glue_cb_v102` | super_glue/cb:1.0.2 | mean_3class_f1, accuracy | No |
| `byt5_super_glue_copa_v102` | super_glue/copa:1.0.2 | accuracy | No |
| `byt5_super_glue_multirc_v102` | super_glue/multirc:1.0.2 | multirc_f1_over_all_answers | No |
| `byt5_super_glue_record_v102` | super_glue/record:1.0.2 | squad | No |
| `byt5_super_glue_rte_v102` | super_glue/rte:1.0.2 | accuracy | No |
| `byt5_super_glue_wic_v102` | super_glue/wic:1.0.2 | accuracy | No |
| `byt5_super_glue_axb_v102` | super_glue/axb:1.0.2 | Various | Yes |
| `byt5_super_glue_axg_v102` | super_glue/axg:1.0.2 | Various | Yes |

Sources: [byt5/tasks.py:470-498]()

### SuperGLUE Mixture

A proportional mixture combining all SuperGLUE tasks is registered:

```python
# Mixture: byt5_super_glue_v102_proportional
# Tasks: All byt5_super_glue_* tasks
# Mixing strategy: Proportional to original T5 weights
```

Sources: [byt5/tasks.py:538-544]()

---

## GLUE Tasks

GLUE (General Language Understanding Evaluation) is another English language understanding benchmark. All GLUE tasks follow a consistent registration pattern.

### Task Registration Pattern

```mermaid
graph LR
    TFDS["tfds.text.glue.Glue<br/>builder_configs"]
    
    Preproc["get_glue_text_preprocessor(b)<br/>[byt5/tasks.py:555]()"]
    
    Default["DEFAULT_PREPROCESSORS<br/>tokenize, cache, append_eos"]
    
    Features["DEFAULT_BYTE_OUTPUT_FEATURES<br/>ByteVocabulary"]
    
    Metrics["Task-specific metrics<br/>get_glue_metric(b.name)"]
    
    Registry["seqio.TaskRegistry.add<br/>byt5_glue_*_v002"]
    
    TFDS --> Preproc
    Preproc --> Default
    Default --> Features
    Features --> Registry
    Metrics --> Registry
```

Sources: [byt5/tasks.py:547-560]()

### GLUE Tasks Table

| Task Name | TFDS Dataset | Metric | Description |
|-----------|--------------|--------|-------------|
| `byt5_glue_cola_v002` | glue/cola:1.0.0 | matthews_corrcoef | Linguistic acceptability |
| `byt5_glue_sst2_v002` | glue/sst2:1.0.0 | accuracy | Sentiment analysis |
| `byt5_glue_mrpc_v002` | glue/mrpc:1.0.0 | f1, accuracy | Paraphrase detection |
| `byt5_glue_qqp_v002` | glue/qqp:1.0.0 | f1, accuracy | Question paraphrase |
| `byt5_glue_stsb_v002` | glue/stsb:1.0.0 | pearson, spearman | Semantic similarity |
| `byt5_glue_mnli_v002` | glue/mnli:1.0.0 | accuracy | Natural language inference |
| `byt5_glue_qnli_v002` | glue/qnli:1.0.0 | accuracy | Question NLI |
| `byt5_glue_rte_v002` | glue/rte:1.0.0 | accuracy | Textual entailment |
| `byt5_glue_wnli_v002` | glue/wnli:1.0.0 | accuracy | Winograd NLI |
| `byt5_glue_ax_v002` | glue/ax:1.0.0 | Various | Diagnostic test set |

Sources: [byt5/tasks.py:547-567]()

### GLUE Mixture

```python
# Mixture: byt5_glue_v002_proportional
# Tasks: All byt5_glue_* tasks
# Mixing strategy: Proportional to original GLUE weights
```

Sources: [byt5/tasks.py:562-567]()

---

## WMT Translation Tasks

The WMT (Workshop on Machine Translation) tasks provide translation benchmarks for various language pairs. ByT5 implements translation tasks in both directions for each language pair.

### Task Registration Architecture

```mermaid
graph TB
    T5Configs["t5.data.tasks.b_configs<br/>WMT task configurations"]
    
    Loop["Iterate (prefix, builder_config, version)<br/>[byt5/tasks.py:570]()"]
    
    TaskName["Task name:<br/>byt5_wmt{prefix}_{target}{source}_v003"]
    
    Source["TFDS Source:<br/>wmt{prefix}_translate/{name}:{version}"]
    
    Preproc["translate preprocessor<br/>source_language, target_language"]
    
    Default["DEFAULT_PREPROCESSORS"]
    
    Features["DEFAULT_BYTE_OUTPUT_FEATURES"]
    
    Metric["metrics.bleu"]
    
    Registry["seqio.TaskRegistry.add"]
    
    T5Configs --> Loop
    Loop --> TaskName
    Loop --> Source
    Loop --> Preproc
    Preproc --> Default
    Default --> Features
    Source --> Registry
    Features --> Registry
    Metric --> Registry
```

Sources: [byt5/tasks.py:569-584]()

### WMT Translation Tasks

The tasks are generated from T5's base configuration, which includes multiple WMT years and language pairs. Each language pair has tasks in both directions:

**Example Tasks:**
- `byt5_wmt19_deen_v003`: German→English translation
- `byt5_wmt19_ende_v003`: English→German translation
- `byt5_wmt14_fren_v003`: French→English translation
- `byt5_wmt14_enfr_v003`: English→French translation

### Special Case: T2T English-German

A special tensor2tensor (T2T) variant is registered for English-German:

```python
# Task: byt5_wmt_t2t_ende_v003
# Source: wmt_t2t_translate/de-en:1.0.0
# Direction: English→German
# Preprocessor: translate with language pair (en, de)
# Metric: BLEU
```

Sources: [byt5/tasks.py:586-600]()

### Translation Data Flow

```mermaid
sequenceDiagram
    participant TFDS as "TFDS WMT Dataset"
    participant Preproc as "translate preprocessor"
    participant Tokenize as "ByteVocabulary tokenize"
    participant Model as "ByT5 Model"
    participant BLEU as "BLEU metric"
    
    TFDS->>Preproc: Raw translation pairs
    Note over Preproc: Format: "{source_lang}: {text} {target_lang}:"
    Preproc->>Tokenize: Formatted text
    Tokenize->>Model: UTF-8 byte sequences
    Model->>BLEU: Generated translations
    BLEU->>BLEU: Compute BLEU score
```

Sources: [byt5/tasks.py:569-600]()

---

## WikiAnn Named Entity Recognition Tasks

WikiAnn provides named entity recognition (NER) datasets across 40 languages. ByT5 implements both zero-shot and multilingual evaluation strategies.

### Supported Languages

The following 40 languages are supported:

```python
NER_LANGS = [
    "af", "ar", "bg", "bn", "de", "el", "en", "es", "et", "eu", "fa", "fi",
    "fr", "he", "hi", "hu", "id", "it", "ja", "jv", "ka", "kk", "ko", "ml",
    "mr", "ms", "my", "nl", "pt", "ru", "sw", "ta", "te", "th", "tl", "tr",
    "ur", "vi", "yo", "zh"
]
```

Sources: [byt5/tasks.py:604-609]()

### Task Structure

For each language, two tasks are registered:

| Task Pattern | Split | Purpose | Metric |
|--------------|-------|---------|--------|
| `byt5_ner_train.{lang}` | train | Training data | span_f1 |
| `byt5_ner_eval.{lang}` | validation, test | Evaluation data | span_f1 |

Sources: [byt5/tasks.py:611-633]()

### NER Task Registration

```mermaid
graph TD
    Languages["NER_LANGS<br/>40 languages"]
    
    TrainTask["byt5_ner_train.{lang}<br/>[byt5/tasks.py:612-621]()"]
    EvalTask["byt5_ner_eval.{lang}<br/>[byt5/tasks.py:623-633]()"]
    
    TFDS["wikiann/{lang}:1.0.0"]
    
    WikiannPreproc["preprocessors.wikiann<br/>Format NER annotations"]
    
    DefaultPreproc["DEFAULT_PREPROCESSORS"]
    
    SpanF1["mt5_metrics.span_f1<br/>Entity span F1 score"]
    
    Languages --> TrainTask
    Languages --> EvalTask
    
    TrainTask --> TFDS
    EvalTask --> TFDS
    
    TFDS --> WikiannPreproc
    WikiannPreproc --> DefaultPreproc
    DefaultPreproc --> SpanF1
```

Sources: [byt5/tasks.py:611-633]()

### NER Evaluation Mixtures

Two evaluation strategies are provided:

#### Zero-Shot Mixture

Train on English only, evaluate on all 40 languages:

```python
# Mixture: byt5_ner_zeroshot
# Training: byt5_ner_train.en
# Evaluation: byt5_ner_eval.{lang} for all 40 languages
# Rate: 1.0 (uniform)
```

Sources: [byt5/tasks.py:635-639]()

#### Multilingual Mixture

Train and evaluate on all 40 languages:

```python
# Mixture: byt5_ner_multilingual
# Training: byt5_ner_train.{lang} for all 40 languages
# Evaluation: byt5_ner_eval.{lang} for all 40 languages
# Rate: 1.0 (uniform)
```

Sources: [byt5/tasks.py:641-646]()

### NER Evaluation Strategies Comparison

```mermaid
graph LR
    subgraph "Zero-Shot Strategy"
        ENTrain["Train: English only<br/>byt5_ner_train.en"]
        AllEval1["Eval: 40 languages<br/>byt5_ner_eval.*"]
        ENTrain --> AllEval1
    end
    
    subgraph "Multilingual Strategy"
        AllTrain["Train: 40 languages<br/>byt5_ner_train.*"]
        AllEval2["Eval: 40 languages<br/>byt5_ner_eval.*"]
        AllTrain --> AllEval2
    end
```

Sources: [byt5/tasks.py:635-646]()

---

## Summarization Tasks

ByT5 includes two summarization benchmarks: WikiLingua (multilingual) and GEM-XSum (English).

### WikiLingua Tasks

WikiLingua provides article summarization datasets for 4 languages, converting non-English articles to English summaries.

#### Supported Languages and Configuration

```python
WIKILINGUA_LANGS = ["es", "ru", "tr", "vi"]
```

**Important Note:** The WikiLingua dataset from GEM has known data leakage issues where English target summaries in one language's test set may appear in another language's training set. Multi-task training is not recommended until this is resolved.

Sources: [byt5/tasks.py:438-446]()

#### Multi-Model Support

WikiLingua tasks are registered for both ByT5 and mT5 vocabularies:

```mermaid
graph TD
    FeatureMap["FEATURE_MAP<br/>byt5 → ByteVocabulary<br/>mt5 → SentencePiece"]
    
    Models["Models: byt5, mt5"]
    
    Langs["Languages: es, ru, tr, vi"]
    
    TaskLoop["Register tasks:<br/>{model}_wikilingua.{lang}"]
    
    TFDS["gem/wiki_lingua_{lang}_en:1.0.1"]
    
    Rekey["Rekey preprocessor<br/>inputs←source, targets←target"]
    
    DefaultPreproc["DEFAULT_PREPROCESSORS"]
    
    ROUGE["metrics.rouge"]
    
    MixReg["MixtureRegistry:<br/>{model}_wikilingua"]
    
    FeatureMap --> TaskLoop
    Models --> TaskLoop
    Langs --> TaskLoop
    
    TaskLoop --> TFDS
    TFDS --> Rekey
    Rekey --> DefaultPreproc
    DefaultPreproc --> ROUGE
    ROUGE --> MixReg
```

Sources: [byt5/tasks.py:448-468]()

#### WikiLingua Tasks Table

| Model | Task Name | Language | TFDS Dataset | Metrics |
|-------|-----------|----------|--------------|---------|
| byt5 | `byt5_wikilingua.es` | Spanish | gem/wiki_lingua_es_en:1.0.1 | ROUGE |
| byt5 | `byt5_wikilingua.ru` | Russian | gem/wiki_lingua_ru_en:1.0.1 | ROUGE |
| byt5 | `byt5_wikilingua.tr` | Turkish | gem/wiki_lingua_tr_en:1.0.1 | ROUGE |
| byt5 | `byt5_wikilingua.vi` | Vietnamese | gem/wiki_lingua_vi_en:1.0.1 | ROUGE |
| mt5 | `mt5_wikilingua.{lang}` | Same 4 languages | Same datasets | ROUGE |

Sources: [byt5/tasks.py:448-468]()

#### WikiLingua Mixture

```python
# Mixtures: byt5_wikilingua, mt5_wikilingua
# Tasks: All {model}_wikilingua.{lang} tasks
# Rate: 1.0 (uniform)
```

Sources: [byt5/tasks.py:464-468]()

### GEM-XSum Tasks

GEM-XSum provides English news article summarization based on the XSum dataset.

#### Task Configuration

```python
# Task: byt5_gem_xsum
# Source: gem/xsum:1.0.1
# Preprocessor: summarize (article_key="document", summary_key="target")
# Metrics: BLEU, ROUGE (rouge1, rouge2, rougeL, rougeLsum)
# Output Features: DEFAULT_BYTE_OUTPUT_FEATURES
```

Sources: [byt5/tasks.py:648-664]()

#### ROUGE Metric Configuration

The GEM-XSum task uses a custom ROUGE configuration that reports multiple scores:

```python
_rouge_fn = functools.partial(
    metrics.rouge,
    score_keys=["rouge1", "rouge2", "rougeL", "rougeLsum"])
```

Sources: [byt5/tasks.py:649-651]()

### Summarization Data Flow

```mermaid
sequenceDiagram
    participant TFDS as "TFDS Dataset"
    participant Rekey as "Rekey Preprocessor"
    participant Summarize as "Summarize Preprocessor"
    participant ByteTok as "ByteVocabulary"
    participant Model as "ByT5 Model"
    participant Metrics as "ROUGE/BLEU Metrics"
    
    alt WikiLingua
        TFDS->>Rekey: source, target fields
        Rekey->>ByteTok: inputs, targets
    else GEM-XSum
        TFDS->>Summarize: document, target fields
        Summarize->>ByteTok: inputs, targets
    end
    
    ByteTok->>Model: UTF-8 byte sequences
    Model->>Metrics: Generated summaries
    Metrics->>Metrics: Compute ROUGE/BLEU scores
```

Sources: [byt5/tasks.py:448-664]()

---

## Task Category Summary

The following table summarizes all task categories covered in this section:

| Category | # Tasks | Languages | Key Mixtures | Primary Metrics |
|----------|---------|-----------|--------------|-----------------|
| SuperGLUE | 9 core + 2 special | English | `byt5_super_glue_v102_proportional` | accuracy, F1, etc. |
| GLUE | 10 | English | `byt5_glue_v002_proportional` | accuracy, F1, correlation |
| WMT Translation | ~20+ pairs | Various | None | BLEU |
| WikiAnn NER | 80 (40×2) | 40 languages | `byt5_ner_zeroshot`, `byt5_ner_multilingual` | span_f1 |
| WikiLingua | 4 per model | es, ru, tr, vi | `byt5_wikilingua`, `mt5_wikilingua` | ROUGE |
| GEM-XSum | 1 | English | None | BLEU, ROUGE |

**Total tasks in this section:** 100+ individual tasks across all categories

Sources: [byt5/tasks.py:470-664]()

### Cross-Category Patterns

All tasks in this section follow these common patterns:

1. **Byte-Level Processing**: All ByT5 tasks use `DEFAULT_BYTE_OUTPUT_FEATURES` with `ByteVocabulary`
2. **Preprocessing Pipeline**: Task-specific preprocessor → `DEFAULT_PREPROCESSORS` → output features
3. **TFDS Integration**: All tasks use `seqio.TfdsDataSource` for data loading
4. **Mixture Support**: Related tasks are often combined into evaluation mixtures
5. **Multi-Model Support**: WikiLingua demonstrates dual support for ByT5 and mT5 vocabularies

Sources: [byt5/tasks.py:37-46](), [byt5/tasks.py:48-51]()

---

# Page: Contributing and License

# Contributing and License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document describes the process for contributing code, documentation, or other improvements to the ByT5 repository, as well as the licensing terms under which the project is distributed. For information about setting up the development environment and running the code, see [Getting Started](#2). For information about the testing infrastructure used to validate contributions, see [Task Testing and Validation](#3.3) and [Metrics Testing](#6.2).

---

## Contribution Process

The ByT5 project accepts contributions from the community following Google's standard open source contribution workflow. All contributions must comply with specific legal and technical requirements.

### Contributor License Agreement

All contributions require a signed Contributor License Agreement (CLA). This agreement grants the project permission to use and redistribute your contributions while you retain copyright ownership. The CLA process is managed through Google's centralized system.

| **Aspect** | **Details** |
|------------|-------------|
| **CLA Platform** | https://cla.developers.google.com/ |
| **Frequency** | One-time submission (applies across Google projects) |
| **Scope** | Individual or employer-authorized contributions |
| **Copyright** | Contributor retains copyright ownership |

The CLA is required for all contribution types, including code, documentation, bug reports with patches, and configuration files. If you have previously submitted a CLA for any Google open source project, it typically applies to ByT5 as well.

**Sources:** [CONTRIBUTING.md:1-16]()

### Contribution Workflow

```mermaid
flowchart TD
    Contributor["Contributor"]
    Fork["Fork Repository<br/>github.com/google-research/byt5"]
    CLA["Sign CLA<br/>cla.developers.google.com"]
    Changes["Make Changes<br/>• Code modifications<br/>• Add tests<br/>• Update documentation"]
    Tests["Run Tests<br/>tasks_test.py<br/>metrics_test.py"]
    PR["Create Pull Request<br/>GitHub PR"]
    Review["Code Review<br/>Project maintainers"]
    Guidelines["Follow Guidelines<br/>Google Open Source<br/>Community Guidelines"]
    Merge["Merge to Main"]
    
    Contributor --> Fork
    Contributor --> CLA
    Fork --> Changes
    Changes --> Tests
    Tests --> PR
    CLA --> PR
    Guidelines --> PR
    PR --> Review
    Review -->|Approved| Merge
    Review -->|Changes Requested| Changes
```

**Diagram: Contribution Workflow from Initial Fork to Merge**

**Sources:** [CONTRIBUTING.md:1-29]()

### Code Review Process

All submissions, including those from project members, undergo mandatory code review via GitHub pull requests. The review process ensures code quality, adherence to project standards, and compatibility with existing systems.

| **Review Stage** | **Requirements** |
|------------------|------------------|
| **Automated Testing** | All tests in [tasks_test.py]() and [metrics_test.py]() must pass |
| **Manual Review** | At least one project maintainer approval required |
| **Documentation** | Changes affecting user-facing functionality require documentation updates |
| **Style Compliance** | Code must follow existing patterns (e.g., task registration in [byt5/tasks.py]()) |

The project uses GitHub's pull request system for code reviews. Contributors should consult [GitHub's pull request documentation](https://help.github.com/articles/about-pull-requests/) for technical guidance on the PR workflow.

**Sources:** [CONTRIBUTING.md:18-23]()

### Community Guidelines

The ByT5 project adheres to [Google's Open Source Community Guidelines](https://opensource.google/conduct/), which establish standards for respectful and productive collaboration. Key principles include:

- **Respectful Communication**: Treat all community members with respect
- **Constructive Feedback**: Provide actionable, helpful code review comments
- **Inclusive Environment**: Welcome contributors of all backgrounds and experience levels
- **Focus on Technical Merit**: Evaluate contributions based on technical quality

**Sources:** [CONTRIBUTING.md:25-28]()

---

## License Terms

The ByT5 repository is distributed under the Apache License 2.0, a permissive open source license that allows broad usage rights with minimal restrictions.

### License Overview

```mermaid
graph TB
    subgraph "Apache 2.0 License Structure"
        License["Apache License 2.0"]
        Copyright["Copyright License<br/>Section 2"]
        Patent["Patent License<br/>Section 3"]
        Redistribution["Redistribution Terms<br/>Section 4"]
        Submission["Contribution Submission<br/>Section 5"]
    end
    
    subgraph "Key Permissions"
        Use["Use"]
        Modify["Modify"]
        Distribute["Distribute"]
        Sublicense["Sublicense"]
        Commercial["Commercial Use"]
    end
    
    subgraph "Key Requirements"
        Notice["Include License Notice"]
        Changes["State Changes"]
        Attribution["Preserve Attribution"]
    end
    
    License --> Copyright
    License --> Patent
    License --> Redistribution
    License --> Submission
    
    Copyright --> Use
    Copyright --> Modify
    Copyright --> Distribute
    Copyright --> Sublicense
    Copyright --> Commercial
    
    Redistribution --> Notice
    Redistribution --> Changes
    Redistribution --> Attribution
```

**Diagram: Apache 2.0 License Structure and Key Terms**

**Sources:** [LICENSE:1-203]()

### Grant of Rights

The Apache License 2.0 grants the following rights to users:

| **Right Type** | **Scope** | **Reference** |
|----------------|-----------|---------------|
| **Copyright License** | Reproduce, prepare derivative works, display, perform, sublicense, distribute | [LICENSE:67-72]() |
| **Patent License** | Make, use, offer to sell, sell, import, transfer | [LICENSE:74-88]() |
| **Geographic Scope** | Worldwide | [LICENSE:68]() |
| **Duration** | Perpetual | [LICENSE:68]() |
| **Cost** | No charge, royalty-free | [LICENSE:69]() |

### Redistribution Requirements

When redistributing ByT5 or derivative works, the following requirements apply:

1. **Include License Copy**: Provide a copy of the Apache License 2.0 to recipients ([LICENSE:95-96]())
2. **State Modifications**: Mark modified files with prominent notices indicating changes ([LICENSE:98-99]())
3. **Preserve Notices**: Retain copyright, patent, trademark, and attribution notices from the original work ([LICENSE:101-105]())
4. **No Trademark Use**: The license does not grant rights to use Google's trademarks ([LICENSE:139-142]())

**Sources:** [LICENSE:90-130]()

### Contribution Terms

Any contribution submitted to the ByT5 project is automatically governed by the Apache License 2.0 terms unless explicitly stated otherwise. This means:

- Contributors grant the same broad usage rights they receive
- No additional terms or conditions apply by default
- The contribution becomes part of the larger work under Apache 2.0

This automatic licensing simplifies the contribution process by establishing clear, uniform terms for all contributions.

**Sources:** [LICENSE:131-137]()

### Patent Grant and Termination

The license includes a patent grant with a defensive termination clause. If you initiate patent litigation alleging that ByT5 or any contribution infringes patents, your patent license terminates automatically as of the litigation filing date. This clause protects the project from patent trolling while preserving patent rights for good-faith users.

**Sources:** [LICENSE:74-88]()

### Disclaimer of Warranty

The ByT5 project is provided "AS IS" without warranties of any kind, including warranties of merchantability, fitness for a particular purpose, or non-infringement. Users assume all risks associated with using or redistributing the work.

**Sources:** [LICENSE:144-152]()

### Limitation of Liability

Contributors are not liable for damages arising from the use or inability to use ByT5, including:

- Loss of goodwill
- Work stoppage
- Computer failure or malfunction
- Commercial damages or losses

This limitation applies unless required by applicable law or agreed to in writing.

**Sources:** [LICENSE:154-164]()

---

## File References

The contribution and license information for ByT5 is documented in two primary files:

```mermaid
graph LR
    subgraph "Repository Root"
        CONTRIBUTING["CONTRIBUTING.md<br/>Contribution Guidelines"]
        LICENSE["LICENSE<br/>Apache 2.0 Full Text"]
    end
    
    subgraph "External Systems"
        CLA["CLA System<br/>cla.developers.google.com"]
        GitHub["GitHub Pull Requests<br/>Code Review Platform"]
        Guidelines["Community Guidelines<br/>opensource.google/conduct/"]
    end
    
    subgraph "Testing Infrastructure"
        TasksTest["tasks_test.py<br/>Validates task registry"]
        MetricsTest["metrics_test.py<br/>Validates metrics"]
    end
    
    CONTRIBUTING -->|References| CLA
    CONTRIBUTING -->|References| GitHub
    CONTRIBUTING -->|References| Guidelines
    CONTRIBUTING -.->|Requires passing| TasksTest
    CONTRIBUTING -.->|Requires passing| MetricsTest
    LICENSE -->|Governs| CONTRIBUTING
```

**Diagram: Relationship Between Contribution and License Documentation**

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()

---

## Practical Guidance for Contributors

### Making Your First Contribution

For first-time contributors to the ByT5 project, follow this checklist:

1. **Sign the CLA** at https://cla.developers.google.com/ before submitting any code
2. **Fork the repository** at https://github.com/google-research/byt5
3. **Choose a contribution area**:
   - Add new task definitions to [byt5/tasks.py]()
   - Improve evaluation metrics in [byt5/metrics.py]()
   - Add test coverage in [byt5/tasks_test.py]() or [byt5/metrics_test.py]()
   - Update documentation or configuration files
4. **Run existing tests** to ensure your environment is configured correctly:
   ```bash
   python -m byt5.tasks_test
   python -m byt5.metrics_test
   ```
5. **Add tests for new functionality** following patterns in [byt5/tasks_test.py:1-236]()
6. **Submit a pull request** with a clear description of your changes

### Common Contribution Types

| **Contribution Type** | **Files to Modify** | **Required Tests** |
|-----------------------|---------------------|-------------------|
| **New Task Definition** | [byt5/tasks.py]() | Add test to [tasks_test.py]() following pattern at [tasks_test.py:60-77]() |
| **New Metric** | [byt5/metrics.py]() | Add test to [metrics_test.py]() following pattern at [metrics_test.py:26-33]() |
| **SIGMORPHON Task** | [byt5/sigmorphon.py]() | Add test to [tasks_test.py]() following pattern at [tasks_test.py:191-197]() |
| **Configuration Update** | `byt5/models/*.gin` or `byt5/tasks/*.gin` | Validate with existing training/fine-tuning workflow |
| **Documentation** | `*.md` files or docstrings | N/A |

**Sources:** [byt5/tasks.py](), [byt5/tasks_test.py](), [byt5/metrics.py](), [byt5/metrics_test.py]()

---

## Summary

The ByT5 project operates under clear contribution and licensing terms:

- **Contributions**: All submissions require a signed CLA and undergo GitHub pull request review
- **License**: Apache 2.0 provides broad usage rights with minimal requirements
- **Community**: Google's Open Source Community Guidelines govern interactions
- **Testing**: All code changes must pass [tasks_test.py]() and [metrics_test.py]() validation

These frameworks ensure the project remains open, collaborative, and legally compliant while maintaining high code quality standards.

**Sources:** [CONTRIBUTING.md:1-29](), [LICENSE:1-203]()