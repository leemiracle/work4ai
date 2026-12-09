<!-- source: DeepWiki mcp.deepwiki.com · repo MoonInTheRiver/DiffSinger · page 6 Training and Configuration · fetched 2026-12-09 -->

# Training and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README-TTS-pndm.md](docs/README-TTS-pndm.md)
- [usr/configs/lj_ds_pndm.yaml](usr/configs/lj_ds_pndm.yaml)
- [usr/configs/midi/cascade/opencs/ds60_rel.yaml](usr/configs/midi/cascade/opencs/ds60_rel.yaml)
- [utils/pl_utils.py](utils/pl_utils.py)

</details>



This document provides a comprehensive guide to the training and configuration system in DiffSinger. It covers how to prepare data, configure and run training for both Singing Voice Synthesis (SVS) and Text-to-Speech (TTS) models, and customize the training process for different use cases.

For information about using trained models for inference, please see [Inference and Interfaces](#5).

## Training System Architecture

DiffSinger uses a PyTorch Lightning-based training framework implemented through a custom `BaseTrainer` class. The training system orchestrates the interaction between data processing, model configuration, and optimization processes.

**Training System Components**

```mermaid
graph TD
    subgraph "Command Line Interface"
        RunScript["tasks/run.py"]
        ConfigFile["usr/configs/*.yaml"]
        RunScript -- "reads" --> ConfigFile
    end
    
    subgraph "Training System"
        Task["Task Classes<br>(DiffSingerTask, DiffSpeechTask)"]
        Trainer["utils.pl_utils.BaseTrainer"]
        Model["Model Classes<br>(DiffSinger, DiffSpeech)"]
        Optimizer["Optimizers<br>(Adam, AdamW)"]
        LRScheduler["Learning Rate Schedulers"]
        
        RunScript -- "instantiates" --> Task
        Task -- "build_model()" --> Model
        Task -- "configures" --> Trainer
        Trainer -- "fit(task)" --> Task
        Task -- "configure_optimizers()" --> Optimizer
        Task -- "configure_optimizers()" --> LRScheduler
        Optimizer -- "updates" --> Model
        LRScheduler -- "adjusts" --> Optimizer
    end
    
    subgraph "Data Pipeline"
        DataBinarizer["Binarizers<br>(LJSpeechBinarizer, OpencpopBinarizer)"]
        Dataset["IndexedDataset"]
        DataLoader["DataLoader"]
        
        DataBinarizer -- "creates" --> Dataset
        Dataset -- "feeds" --> DataLoader
        DataLoader -- "provides batches" --> Trainer
    end
    
    subgraph "Checkpointing"
        CheckpointCallback["LatestModelCheckpoint"]
        Checkpoints["Model Checkpoints<br>(*.ckpt files)"]
        
        Trainer -- "uses" --> CheckpointCallback
        CheckpointCallback -- "saves" --> Checkpoints
        Checkpoints -- "restores" --> Model
    end
```

Sources: [utils/pl_utils.py]()

## Data Preparation

Before training, you must prepare your dataset in a format that DiffSinger can use. The repository supports several datasets with specific preparation procedures.

### LJSpeech Dataset (for TTS)

To prepare the LJSpeech dataset for TTS training:

1. Download and extract the LJSpeech dataset:
   ```bash
   ln -s /path/to/LJSpeech-1.1/ data/raw/
   ```

2. Download and extract the ground-truth duration data:
   ```bash
   tar -xvf mfa_outputs.tar
   mv mfa_outputs data/processed/ljspeech/
   ```

3. Binarize the dataset:
   ```bash
   export PYTHONPATH=.
   CUDA_VISIBLE_DEVICES=0 python data_gen/tts/bin/binarize.py --config configs/tts/lj/fs2.yaml
   ```

This will create binary data files in `data/binary/ljspeech` for training.

### Opencpop Dataset (for SVS)

For singing voice synthesis training with the Opencpop dataset:

1. Obtain the Opencpop dataset and place it in the appropriate location.

2. Binarize the dataset using the OpencpopBinarizer:
   ```bash
   export PYTHONPATH=.
   python data_gen/singing/binarize.py --config configs/singing/opencpop.yaml
   ```

The binary data will be generated in the location specified by `binary_data_dir` in your config file.

Sources: [docs/README-TTS-pndm.md:8-22]()

## Configuration System

DiffSinger uses a hierarchical YAML-based configuration system that allows for modular configuration through inheritance.

**Configuration Hierarchy**

```mermaid
graph TD
    subgraph "Configuration Inheritance"
        BaseConfigs["Base Configs<br>(General Settings)"]
        DatasetConfigs["Dataset Configs<br>(Dataset-specific)"]
        ModelConfigs["Model Configs<br>(Architecture-specific)"]
        DiffusionConfigs["Diffusion Configs<br>(Diffusion Process)"]
        UserConfigs["User Experiment Configs"]
        
        BaseConfigs --> DatasetConfigs
        DatasetConfigs --> ModelConfigs
        ModelConfigs --> DiffusionConfigs
        DiffusionConfigs --> UserConfigs
    end
    
    subgraph "Config Parameter Categories"
        DataParams["Data Parameters<br>binary_data_dir, binarizer_cls"]
        ModelParams["Model Parameters<br>hidden_size, predictor_layers"]
        DiffusionParams["Diffusion Parameters<br>timesteps, K_step, gaussian_start"]
        TrainingParams["Training Parameters<br>max_updates, max_tokens"]
        LossParams["Loss Parameters<br>lambda_f0, lambda_uv"]
        
        UserConfigs --> DataParams
        UserConfigs --> ModelParams
        UserConfigs --> DiffusionParams
        UserConfigs --> TrainingParams
        UserConfigs --> LossParams
    end
```

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

### Configuration Inheritance

A configuration file can inherit from one or more base configurations using the `base_config` field:

```yaml
base_config:
  - ./lj_ds_beta6.yaml
```

This allows you to create modular configurations while reducing duplication. The system merges configurations in order, with later entries overriding earlier ones.

### Key Configuration Parameters

Here are some important configuration parameters by category:

#### Data Configuration
- `binary_data_dir`: Path to the binary dataset
- `binarizer_cls`: Class for data binarization

#### Model Configuration
- `hidden_size`: Hidden dimension size
- `predictor_layers`: Number of layers in predictors
- `rel_pos`: Whether to use relative positional encoding

#### Diffusion Configuration
- `gaussian_start`: Whether to start from Gaussian noise
- `timesteps`: Number of diffusion steps
- `K_step`: Number of sampling steps
- `max_beta`: Maximum noise level
- `pndm_speedup`: PNDM acceleration factor

#### Training Configuration
- `max_updates`: Maximum training updates
- `max_tokens`: Maximum tokens per batch
- `fs2_ckpt`: Path to pretrained FastSpeech2 checkpoint

#### Loss Weights
- `lambda_f0`: Weight for F0 loss
- `lambda_uv`: Weight for voiced/unvoiced loss
- `lambda_ph_dur`: Weight for phoneme duration loss

### Example Configurations

#### TTS with PNDM Acceleration

```yaml
base_config:
  - ./lj_ds_beta6.yaml

fs2_ckpt: ''
gaussian_start: True
max_beta: 0.02
timesteps: 1000
K_step: 1000
pndm_speedup: 10

pitch_type: frame
use_pitch_embed: false   # using diffusion to model pitch curve
lambda_f0: 0.
lambda_uv: 0.

max_updates: 320000
```

#### SVS with MIDI Input

```yaml
base_config:
  - usr/configs/popcs_ds_beta6.yaml
  - usr/configs/midi/cascade/opencs/opencpop_statis.yaml

binarizer_cls: data_gen.singing.binarize.OpencpopBinarizer
binary_data_dir: 'data/binary/opencpop-midi-dp'

use_midi: true
use_gt_f0: false
use_gt_dur: false
lambda_f0: 1.0
lambda_uv: 1.0
lambda_ph_dur: 1.0
lambda_sent_dur: 1.0
lambda_word_dur: 1.0

task_cls: usr.diffsinger_task.DiffSingerMIDITask
fs2_ckpt: 'checkpoints/0302_opencpop_fs_midi/model_ckpt_steps_160000.ckpt'

K_step: 60
max_updates: 160000
gaussian_start: false
```

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Training Process

DiffSinger's training process is orchestrated by the `BaseTrainer` class in conjunction with specific task implementations.

**Training Workflow**

```mermaid
sequenceDiagram
    participant User
    participant RunScript as tasks/run.py
    participant Task as DiffSingerTask
    participant Trainer as BaseTrainer
    participant Model
    participant DataLoader
    participant Checkpoint
    
    User->>RunScript: python tasks/run.py --config config.yaml
    RunScript->>Task: Initialize task
    Task->>Model: build_model()
    Task->>DataLoader: train_dataloader()
    Task->>Trainer: Configure trainer
    Trainer->>Task: fit(task)
    
    loop For each epoch
        Trainer->>DataLoader: Get batch
        DataLoader-->>Trainer: Return batch
        Trainer->>Model: training_step(batch)
        Model-->>Trainer: Return {loss, metrics}
        Trainer->>Model: backward(loss)
        Trainer->>Model: optimizer_step()
        
        alt Validation interval reached
            Trainer->>DataLoader: Get validation batch
            Trainer->>Model: validation_step(batch)
            Model-->>Trainer: Return metrics
            Trainer->>Checkpoint: Maybe save checkpoint
        end
    end
```

Sources: [utils/pl_utils.py:1404-1461](), [utils/pl_utils.py:1527-1618]()

### Starting Training

To start a training job, use the `tasks/run.py` script with the appropriate configuration:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1 --reset
```

Key command-line arguments:
- `--config`: Path to the configuration file
- `--exp_name`: Name of the experiment (for logging and checkpoints)
- `--reset`: Start training from scratch (ignore existing checkpoints)

### Monitoring Training Progress

Training progress is displayed in the console with tqdm progress bars. Metrics are logged at intervals specified by `log_save_interval` and `row_log_interval` in the trainer configuration.

### Checkpointing and Resuming

The system automatically saves checkpoints during training. To resume from the latest checkpoint, omit the `--reset` flag:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1
```

Sources: [docs/README-TTS-pndm.md:28-32](), [utils/pl_utils.py:375-442]()

## Common Training Scenarios

### Text-to-Speech with PNDM

Training a DiffSpeech TTS model with PNDM acceleration:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/lj_ds_pndm.yaml --exp_name ds_pndm_lj_1 --reset
```

Key configuration aspects:
- Uses LJSpeech dataset
- Applies PNDM acceleration (`pndm_speedup: 10`)
- Uses 1000 diffusion steps with 1000 sampling steps
- Uses diffusion to model pitch curve (`use_pitch_embed: false`)

### SVS with MIDI Input (Cascade Model)

Training a DiffSinger SVS model with MIDI input:

```bash
CUDA_VISIBLE_DEVICES=0 python tasks/run.py --config usr/configs/midi/cascade/opencs/ds60_rel.yaml --exp_name ds60_midi_1 --reset
```

Key configuration aspects:
- Uses Opencpop dataset
- Uses MIDI input (`use_midi: true`) instead of ground truth F0
- Starts from a pretrained FastSpeech2 model
- Uses 60 diffusion steps for faster training/inference
- Uses dedicated task class for MIDI processing

Sources: [docs/README-TTS-pndm.md:28-32](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Advanced Configuration Options

### Gradient Accumulation

Gradient accumulation allows training with larger effective batch sizes by accumulating gradients over multiple batches:

```yaml
accumulate_grad_batches: 4  # Accumulate over 4 batches
```

You can also specify a schedule to change accumulation throughout training:

```yaml
accumulate_grad_batches:
  1: 4    # Use factor 4 from epoch 1
  100: 2  # Use factor 2 from epoch 100
```

Sources: [utils/pl_utils.py:348-372]()

### Distributed Training

For multi-GPU training, the system supports both DataParallel (DP) and DistributedDataParallel (DDP) backends:

```bash
CUDA_VISIBLE_DEVICES=0,1,2,3 python tasks/run.py --config config.yaml --exp_name exp_name --distributed_backend ddp
```

The system automatically selects the appropriate distributed backend based on the available GPUs and configuration.

Sources: [utils/pl_utils.py:914-935](), [utils/pl_utils.py:938-994]()

### Learning Rate Scheduling

Learning rate scheduling is configured through the task's `configure_optimizers` method. The system supports various schedulers including step, exponential, and custom schedulers.

### Customizing Loss Functions

You can customize the weighting of different loss components through the configuration:

```yaml
lambda_f0: 1.0      # F0 (pitch) loss weight
lambda_uv: 1.0      # Voiced/unvoiced loss weight
lambda_ph_dur: 1.0  # Phoneme duration loss weight
```

Adjusting these weights allows you to prioritize different aspects of the model's performance.

Sources: [usr/configs/midi/cascade/opencs/ds60_rel.yaml:12-17]()

## Configuration Reference Table

| Parameter | Description | Example Value | Used In |
|-----------|-------------|--------------|---------|
| `gaussian_start` | Start diffusion from Gaussian noise | `True` | Diffusion setup |
| `timesteps` | Number of diffusion steps | `1000` | Diffusion setup |
| `K_step` | Number of sampling steps | `1000` | Diffusion sampling |
| `pndm_speedup` | PNDM acceleration factor | `10` | PNDM acceleration |
| `max_beta` | Maximum noise level | `0.02` | Diffusion schedule |
| `use_midi` | Use MIDI input | `true` | SVS MIDI training |
| `use_gt_f0` | Use ground truth F0 | `false` | SVS F0 modeling |
| `use_gt_dur` | Use ground truth durations | `false` | SVS duration modeling |
| `fs2_ckpt` | FastSpeech2 checkpoint path | `'checkpoints/...'` | Model initialization |
| `max_updates` | Maximum training updates | `320000` | Training duration |
| `rel_pos` | Use relative positional encoding | `true` | Model architecture |
| `predictor_layers` | Layers in predictor networks | `5` | Model architecture |
| `lambda_f0` | F0 loss weight | `1.0` | Loss calculation |
| `lambda_uv` | Voiced/unvoiced loss weight | `1.0` | Loss calculation |

Sources: [usr/configs/lj_ds_pndm.yaml](), [usr/configs/midi/cascade/opencs/ds60_rel.yaml]()

## Training Hardware Requirements

Training DiffSinger models requires significant computational resources. Recommended hardware specifications:

- GPU: NVIDIA GPU with at least 16GB VRAM (e.g., RTX 3090, V100, A100)
- Memory: 32GB+ RAM
- Storage: Fast SSD with at least 100GB free space for datasets and checkpoints

Training times vary depending on the dataset size, model complexity, and hardware:
- TTS models: 2-5 days on a single high-end GPU
- SVS models: 3-7 days on a single high-end GPU

Multi-GPU training can significantly reduce training time and is recommended for larger models.