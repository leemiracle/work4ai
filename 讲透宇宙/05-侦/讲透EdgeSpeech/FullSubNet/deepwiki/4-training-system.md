<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 4 Training System · fetched 2026-11-25 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/trainer/base_trainer.py](audio_zen/trainer/base_trainer.py)
- [recipes/dns_interspeech_2020/fullband_baseline/model.py](recipes/dns_interspeech_2020/fullband_baseline/model.py)
- [recipes/dns_interspeech_2020/fullband_baseline/train.toml](recipes/dns_interspeech_2020/fullband_baseline/train.toml)
- [recipes/dns_interspeech_2020/fullband_baseline/trainer.py](recipes/dns_interspeech_2020/fullband_baseline/trainer.py)
- [recipes/dns_interspeech_2020/fullsubnet/train.toml](recipes/dns_interspeech_2020/fullsubnet/train.toml)
- [recipes/dns_interspeech_2020/fullsubnet/trainer.py](recipes/dns_interspeech_2020/fullsubnet/trainer.py)
- [recipes/dns_interspeech_2020/train.py](recipes/dns_interspeech_2020/train.py)

</details>



## Purpose and Scope

The Training System provides the infrastructure for training FullSubNet models and their variants. This page covers the overall architecture, component interactions, and workflow of the training pipeline. The system is designed around a two-tier hierarchy: `BaseTrainer` provides reusable infrastructure for distributed training, checkpointing, logging, and validation orchestration, while recipe-specific `Trainer` classes implement model-specific epoch logic.

For detailed information about specific subsystems, see:
- Configuration file structure and parameters: [Training Configuration](#4.1)
- Complete data flow from dataset to optimization: [Training Pipeline and Data Flow](#4.2)
- Core infrastructure implementation: [BaseTrainer Infrastructure](#4.3)
- Custom training logic: [Recipe-Specific Trainers](#4.4)
- Multi-GPU setup: [Distributed Training](#4.5)
- TensorBoard and checkpoint management: [Monitoring and Logging](#4.6)

**Sources:** [audio_zen/trainer/base_trainer.py:1-427](), [recipes/dns_interspeech_2020/train.py:1-124]()

---

## Two-Tier Training Architecture

```mermaid
graph TB
    subgraph "Entry Point"
        TrainPy["train.py<br/>━━━━━━━━━━━━━━━<br/>• Parses CLI arguments<br/>• Loads TOML config<br/>• Initializes process group<br/>• Creates dataloaders<br/>• Instantiates components"]
    end
    
    subgraph "Base Infrastructure Layer"
        BaseTrainer["BaseTrainer<br/>━━━━━━━━━━━━━━━<br/>audio_zen/trainer/base_trainer.py<br/>━━━━━━━━━━━━━━━<br/>Responsibilities:<br/>• DistributedDataParallel setup<br/>• AMP (GradScaler)<br/>• Checkpoint save/resume<br/>• TensorBoard logging<br/>• Validation orchestration<br/>• Metric computation<br/>• Best model tracking<br/>━━━━━━━━━━━━━━━<br/>Abstract methods:<br/>• _train_epoch()<br/>• _validation_epoch()"]
    end
    
    subgraph "Recipe-Specific Layer"
        FullSubNetTrainer["FullSubNet Trainer<br/>━━━━━━━━━━━━━━━<br/>recipes/.../fullsubnet/trainer.py<br/>━━━━━━━━━━━━━━━<br/>Implements:<br/>• _train_epoch()<br/>  - STFT transform<br/>  - build_complex_ideal_ratio_mask<br/>  - drop_band preprocessing<br/>  - Model forward pass<br/>  - Loss calculation<br/>  - Backprop with AMP<br/>• _validation_epoch()<br/>  - Full reconstruction<br/>  - Metric computation<br/>  - Audio/spec logging"]
        
        BaselineTrainer["Fullband Baseline Trainer<br/>━━━━━━━━━━━━━━━<br/>recipes/.../fullband_baseline/trainer.py<br/>━━━━━━━━━━━━━━━<br/>Implements:<br/>• _train_epoch()<br/>  - Similar to FullSubNet<br/>  - No drop_band<br/>• _validation_epoch()<br/>  - Same structure"]
    end
    
    subgraph "Configuration"
        TrainTOML["train.toml<br/>━━━━━━━━━━━━━━━<br/>Sections:<br/>[meta]<br/>[acoustics]<br/>[model]<br/>[train_dataset]<br/>[validation_dataset]<br/>[optimizer]<br/>[loss_function]<br/>[trainer]"]
    end
    
    subgraph "External Components"
        Model["Model Instance<br/>━━━━━━━━━━━━━━━<br/>Wrapped in DDP"]
        Optimizer["torch.optim.Adam"]
        LossFunc["Loss Function<br/>━━━━━━━━━━━━━━━<br/>audio_zen.loss"]
        TrainDL["Train DataLoader<br/>━━━━━━━━━━━━━━━<br/>with DistributedSampler"]
        ValidDL["Validation DataLoader<br/>━━━━━━━━━━━━━━━<br/>batch_size=1"]
    end
    
    TrainPy -->|"Loads"| TrainTOML
    TrainPy -->|"initialize_module()"| Model
    TrainPy -->|"Creates"| Optimizer
    TrainPy -->|"getattr()"| LossFunc
    TrainPy -->|"initialize_module()"| TrainDL
    TrainPy -->|"initialize_module()"| ValidDL
    
    TrainPy -->|"Instantiates"| FullSubNetTrainer
    TrainPy -->|"Instantiates"| BaselineTrainer
    
    BaseTrainer -->|"Inherited by"| FullSubNetTrainer
    BaseTrainer -->|"Inherited by"| BaselineTrainer
    
    FullSubNetTrainer -->|"Uses"| Model
    FullSubNetTrainer -->|"Uses"| Optimizer
    FullSubNetTrainer -->|"Uses"| LossFunc
    FullSubNetTrainer -->|"Uses"| TrainDL
    FullSubNetTrainer -->|"Uses"| ValidDL
    
    BaselineTrainer -->|"Uses"| Model
    BaselineTrainer -->|"Uses"| Optimizer
    BaselineTrainer -->|"Uses"| LossFunc
```

**Diagram 1: Training System Architecture**

This diagram illustrates the two-tier architecture where `BaseTrainer` provides reusable infrastructure and recipe-specific trainers implement the actual training and validation logic. The `train.py` entry point orchestrates initialization using dynamic module loading from TOML configuration.

**Sources:** [audio_zen/trainer/base_trainer.py:28-137](), [recipes/dns_interspeech_2020/fullsubnet/trainer.py:13-31](), [recipes/dns_interspeech_2020/train.py:20-81]()

---

## Training System Components

### Entry Point: `train.py`

The training process begins with `train.py`, which serves as the command-line interface for all training operations.

**Command-line Interface:**
```bash
torchrun --nproc_per_node=<NUM_GPUS> train.py \
    -C <config.toml> \
    [-R] \              # Resume from checkpoint
    [-V] \              # Validation only (debugging)
    [-P <model.pth>]    # Preload model weights
```

**Key Responsibilities:**

| Responsibility | Implementation | Line Reference |
|----------------|---------------|----------------|
| Argument parsing | `argparse.ArgumentParser` | [recipes/dns_interspeech_2020/train.py:83-103]() |
| Configuration loading | `toml.load()` | [recipes/dns_interspeech_2020/train.py:110-111]() |
| Random seed setting | `torch.manual_seed()`, `np.random.seed()` | [recipes/dns_interspeech_2020/train.py:21-23]() |
| Process group initialization | `torch.distributed.init_process_group()` | [recipes/dns_interspeech_2020/train.py:29]() |
| Dynamic module loading | `initialize_module()` | [recipes/dns_interspeech_2020/train.py:34-65]() |
| Trainer instantiation | `trainer_class(...)` | [recipes/dns_interspeech_2020/train.py:67-78]() |

The `entry()` function [recipes/dns_interspeech_2020/train.py:20-80]() receives a rank (GPU ID), the loaded configuration, and flags for resume/validation-only modes. It uses `initialize_module()` to dynamically instantiate datasets, model, and trainer based on string paths in the configuration file.

**Sources:** [recipes/dns_interspeech_2020/train.py:1-124]()

### BaseTrainer Infrastructure

`BaseTrainer` is an abstract base class providing core training infrastructure. Recipe-specific trainers inherit from it and implement two abstract methods: `_train_epoch()` and `_validation_epoch()`.

**Key Infrastructure Components:**

```mermaid
graph LR
    subgraph "BaseTrainer Initialization"
        Init["__init__()<br/>line 29-137"]
        
        Init -->|"Wraps model"| DDP["DistributedDataParallel<br/>line 32"]
        Init -->|"Creates"| Scaler["GradScaler<br/>for AMP<br/>line 46"]
        Init -->|"Configures"| STFT["STFT/ISTFT<br/>partials<br/>lines 55-66"]
        Init -->|"Sets up"| Dirs["Directories<br/>checkpoints/<br/>logs/<br/>lines 95-96"]
        Init -->|"Creates"| Writer["SummaryWriter<br/>TensorBoard<br/>lines 111-113"]
        Init -->|"Handles"| Resume["Resume checkpoint<br/>_resume_checkpoint()<br/>lines 99-100"]
        Init -->|"Handles"| Preload["Preload model<br/>_preload_model()<br/>lines 105-106"]
    end
```

**Diagram 2: BaseTrainer Initialization Components**

**Core Methods:**

| Method | Purpose | Line Reference |
|--------|---------|----------------|
| `_preload_model()` | Load pretrained weights at experiment start | [audio_zen/trainer/base_trainer.py:138-156]() |
| `_resume_checkpoint()` | Resume from `latest_model.tar` | [audio_zen/trainer/base_trainer.py:157-193]() |
| `_save_checkpoint()` | Save `latest_model.tar`, `model_NNNN.pth`, `best_model.tar` | [audio_zen/trainer/base_trainer.py:194-238]() |
| `_is_best_epoch()` | Check if current score is best | [audio_zen/trainer/base_trainer.py:239-251]() |
| `spec_audio_visualization()` | Log audio and spectrograms to TensorBoard | [audio_zen/trainer/base_trainer.py:277-315]() |
| `metrics_visualization()` | Compute validation metrics in parallel | [audio_zen/trainer/base_trainer.py:316-371]() |
| `train()` | Main training loop orchestrating epochs | [audio_zen/trainer/base_trainer.py:372-421]() |

**Sources:** [audio_zen/trainer/base_trainer.py:28-427]()

### Recipe-Specific Trainers

Recipe-specific trainers inherit from `BaseTrainer` and implement the abstract methods `_train_epoch()` and `_validation_epoch()` with model-specific logic.

**FullSubNet Trainer Implementation:**

```mermaid
graph TB
    subgraph "FullSubNet _train_epoch()"
        TrainBatch["Iterate batches<br/>line 36-40"]
        
        TrainBatch -->|"1. Transfer to GPU"| ToDevice["noisy.to(rank)<br/>clean.to(rank)<br/>lines 43-44"]
        ToDevice -->|"2. Extract features"| STFTOp["torch_stft()<br/>Get mag, phase,<br/>real, imag<br/>lines 46-47"]
        STFTOp -->|"3. Build target"| BuildMask["build_complex_ideal_ratio_mask()<br/>cIRM target<br/>lines 48-50"]
        BuildMask -->|"4. Preprocess"| DropBand["drop_band()<br/>Model-specific<br/>lines 51-54"]
        DropBand -->|"5. Forward pass"| Forward["model(noisy_mag)<br/>with autocast<br/>lines 56-60"]
        Forward -->|"6. Compute loss"| Loss["loss_function(cIRM, cRM)<br/>line 61"]
        Loss -->|"7. Backward"| Backward["scaler.scale().backward()<br/>line 63"]
        Backward -->|"8. Gradient clip"| Clip["clip_grad_norm_<br/>value=10<br/>lines 64-67"]
        Clip -->|"9. Optimizer step"| Step["scaler.step()<br/>scaler.update()<br/>lines 68-69"]
    end
    
    subgraph "FullSubNet _validation_epoch()"
        ValidBatch["Iterate batches<br/>batch_size=1<br/>lines 108-110"]
        
        ValidBatch -->|"1. Extract features"| ValidSTFT["torch_stft()<br/>lines 118-119"]
        ValidSTFT -->|"2. Build target"| ValidMask["build_complex_ideal_ratio_mask()<br/>lines 120-122"]
        ValidMask -->|"3. Forward (no grad)"| ValidForward["model(noisy_mag)<br/>lines 124-126"]
        ValidForward -->|"4. Compute loss"| ValidLoss["loss_function()<br/>line 128"]
        ValidLoss -->|"5. Decompress"| Decompress["decompress_cIRM()<br/>line 130"]
        Decompress -->|"6. Apply mask"| ApplyMask["Complex multiply<br/>lines 132-133"]
        ApplyMask -->|"7. Reconstruct"| ISTFT["torch_istft()<br/>lines 134-138"]
        ISTFT -->|"8. Visualize"| Viz["spec_audio_visualization()<br/>lines 151-154"]
        ISTFT -->|"9. Store for metrics"| Store["Append to lists<br/>lines 156-158"]
    end
    
    Store -->|"After all batches"| CalcMetrics["metrics_visualization()<br/>Parallel PESQ, STOI, SI-SDR<br/>lines 171-179"]
```

**Diagram 3: FullSubNet Trainer Epoch Logic**

The key differences between FullSubNet and Fullband Baseline trainers:

| Aspect | FullSubNet Trainer | Fullband Baseline Trainer |
|--------|-------------------|--------------------------|
| Drop band preprocessing | Yes ([recipes/dns_interspeech_2020/fullsubnet/trainer.py:51-54]()) | No |
| Model input | Magnitude spectrogram with drop_band applied | Magnitude spectrogram only |
| Training logic | Identical otherwise | Identical otherwise |
| Validation logic | Identical | Identical |

**Sources:** [recipes/dns_interspeech_2020/fullsubnet/trainer.py:1-182](), [recipes/dns_interspeech_2020/fullband_baseline/trainer.py:1-177]()

---

## Training Workflow

```mermaid
graph TB
    Start["Start Training<br/>trainer.train()"]
    
    Start -->|"For each epoch"| CheckValOnly{"only_validation<br/>flag?"}
    
    CheckValOnly -->|"Yes (rank==0)"| ValOnly["Run validation only<br/>_validation_epoch()"]
    ValOnly --> CheckBest1{"Is best<br/>epoch?"}
    CheckBest1 -->|"Yes"| SaveBest1["_save_checkpoint()<br/>is_best_epoch=True"]
    CheckBest1 -->|"No"| NextEpoch1["Continue to next epoch"]
    SaveBest1 --> NextEpoch1
    
    CheckValOnly -->|"No"| SetTrain["Set models to train mode<br/>_set_models_to_train_mode()"]
    SetTrain --> TrainEpoch["Execute training epoch<br/>_train_epoch()"]
    
    TrainEpoch --> CheckSaveInterval{"Epoch %<br/>save_checkpoint_interval<br/>== 0?"}
    CheckSaveInterval -->|"Yes (rank==0)"| SaveRegular["_save_checkpoint()<br/>Regular save"]
    CheckSaveInterval -->|"No"| CheckValInterval
    SaveRegular --> CheckValInterval
    
    CheckValInterval{"Epoch %<br/>validation_interval<br/>== 0?"}
    CheckValInterval -->|"Yes (rank==0)"| SetEval["Set models to eval mode<br/>_set_models_to_eval_mode()"]
    SetEval --> RunVal["Execute validation<br/>_validation_epoch()"]
    RunVal --> CheckBest2{"Is best<br/>epoch?"}
    CheckBest2 -->|"Yes"| SaveBest2["_save_checkpoint()<br/>is_best_epoch=True"]
    CheckBest2 -->|"No"| NextEpoch2
    SaveBest2 --> NextEpoch2
    
    CheckValInterval -->|"No"| NextEpoch2["Continue to next epoch"]
    
    NextEpoch1 --> CheckDone{"More<br/>epochs?"}
    NextEpoch2 --> CheckDone
    CheckDone -->|"Yes"| CheckValOnly
    CheckDone -->|"No"| End["Training Complete"]
```

**Diagram 4: Main Training Loop Control Flow**

The main training loop [audio_zen/trainer/base_trainer.py:372-421]() implements the following sequence for each epoch:

1. **Debug Mode Check**: If `only_validation=True` and `rank==0`, skip training and run validation only [audio_zen/trainer/base_trainer.py:380-390]()
2. **Regular Training**: Call `_train_epoch()` to process all training batches [audio_zen/trainer/base_trainer.py:392-395]()
3. **Regular Checkpointing**: Save checkpoint if epoch is multiple of `save_checkpoint_interval` [audio_zen/trainer/base_trainer.py:397-403]()
4. **Regular Validation**: Run validation if epoch is multiple of `validation_interval` [audio_zen/trainer/base_trainer.py:406-417]()
5. **Best Model Tracking**: Save as `best_model.tar` if validation score improves [audio_zen/trainer/base_trainer.py:414-417]()

**Sources:** [audio_zen/trainer/base_trainer.py:372-421]()

---

## Configuration Structure

Training configuration is specified in TOML files with the following sections:

| Section | Purpose | Key Parameters |
|---------|---------|---------------|
| `[meta]` | Experiment metadata | `save_dir`, `seed`, `use_amp`, `cudnn_enable`, `preloaded_model_path` |
| `[acoustics]` | STFT parameters | `n_fft=512`, `hop_length=256`, `win_length=512`, `sr=16000` |
| `[model]` | Model specification | `path="module.Model"`, `args={...}` |
| `[train_dataset]` | Training data | `path`, `args`, `dataloader.batch_size`, `dataloader.num_workers` |
| `[validation_dataset]` | Validation data | `path`, `args`, `dataset_dir_list` |
| `[optimizer]` | Optimizer settings | `lr=0.001`, `beta1=0.9`, `beta2=0.999` |
| `[loss_function]` | Loss function | `name="mse_loss"`, `args` |
| `[trainer]` | Trainer configuration | `path`, `train`, `validation`, `visualization` |

**Example: FullSubNet Training Configuration**

```toml
[meta]
save_dir = "~/Experiments/FullSubNet/"
seed = 0
use_amp = true

[acoustics]
n_fft = 512
hop_length = 256
sr = 16000

[model]
path = "fullsubnet.model.Model"
[model.args]
sb_num_neighbors = 15
fb_num_neighbors = 0
norm_type = "offline_laplace_norm"
num_groups_in_drop_band = 2

[trainer]
path = "trainer.Trainer"
[trainer.train]
epochs = 9999
save_checkpoint_interval = 2
clip_grad_norm_value = 10
[trainer.validation]
validation_interval = 2
save_max_metric_score = true
[trainer.visualization]
metrics = ["WB_PESQ", "NB_PESQ", "STOI", "SI_SDR"]
n_samples = 10
num_workers = 36
```

For detailed parameter descriptions, see [Training Configuration](#4.1).

**Sources:** [recipes/dns_interspeech_2020/fullsubnet/train.toml:1-99](), [recipes/dns_interspeech_2020/fullband_baseline/train.toml:1-94]()

---

## Distributed Training Setup

The training system uses PyTorch's `DistributedDataParallel` (DDP) for multi-GPU training:

**Initialization Sequence:**

1. **Launch with torchrun**: `torchrun --nproc_per_node=N train.py -C config.toml`
2. **Environment variables**: `torchrun` sets `LOCAL_RANK`, `RANK`, `WORLD_SIZE` automatically
3. **Process group**: `torch.distributed.init_process_group(backend="nccl")` [recipes/dns_interspeech_2020/train.py:29]()
4. **Model wrapping**: `DistributedDataParallel(model.cuda(rank), device_ids=[rank])` [audio_zen/trainer/base_trainer.py:32]()
5. **Data sampling**: `DistributedSampler(dataset=train_dataset, rank=rank, shuffle=True)` [recipes/dns_interspeech_2020/train.py:37]()

**Rank-Specific Operations:**

| Operation | All Ranks | Rank 0 Only |
|-----------|-----------|-------------|
| Training (`_train_epoch`) | ✓ | ✓ |
| Gradient computation | ✓ | ✓ |
| Checkpoint saving | ✗ | ✓ |
| TensorBoard logging | ✗ | ✓ |
| Validation | ✗ | ✓ |
| Console output | ✗ | ✓ |

The `self.rank` attribute determines which operations execute. For example:
- Training loop wraps in `tqdm` only for rank 0: `tqdm(...) if self.rank == 0 else ...` [recipes/dns_interspeech_2020/fullsubnet/trainer.py:37-39]()
- Logging: `if self.rank == 0: self.writer.add_scalar(...)` [recipes/dns_interspeech_2020/fullsubnet/trainer.py:73-76]()

For detailed distributed training patterns, see [Distributed Training](#4.5).

**Sources:** [audio_zen/trainer/base_trainer.py:32-38](), [recipes/dns_interspeech_2020/train.py:20-80]()

---

## Automatic Mixed Precision (AMP)

The training system supports automatic mixed precision training to improve speed and reduce memory usage:

**Configuration:**
```toml
[meta]
use_amp = true
```

**Implementation:**

1. **GradScaler initialization**: `self.scaler = GradScaler(enabled=self.use_amp)` [audio_zen/trainer/base_trainer.py:46]()
2. **Forward pass with autocast**:
   ```python
   with autocast(enabled=self.use_amp):
       cRM = self.model(noisy_mag)
       loss = self.loss_function(cIRM, cRM)
   ```
   [recipes/dns_interspeech_2020/fullsubnet/trainer.py:56-61]()
3. **Scaled backward pass**: `self.scaler.scale(loss).backward()` [recipes/dns_interspeech_2020/fullsubnet/trainer.py:63]()
4. **Gradient unscaling before clipping**: `self.scaler.unscale_(self.optimizer)` [recipes/dns_interspeech_2020/fullsubnet/trainer.py:64]()
5. **Optimizer step with scaler**: `self.scaler.step(self.optimizer); self.scaler.update()` [recipes/dns_interspeech_2020/fullsubnet/trainer.py:68-69]()

**Sources:** [audio_zen/trainer/base_trainer.py:44-46](), [recipes/dns_interspeech_2020/fullsubnet/trainer.py:56-69]()

---

## Checkpoint Management

The training system manages three types of checkpoints:

| Checkpoint File | Update Frequency | Contents | Purpose |
|----------------|------------------|----------|---------|
| `latest_model.tar` | Every `save_checkpoint_interval` epochs | Full state: model, optimizer, scaler, epoch, best_score | Resume training |
| `model_NNNN.pth` | Every `save_checkpoint_interval` epochs | Model weights only | Model distribution |
| `best_model.tar` | When validation score improves | Full state | Best model deployment |

**Checkpoint Contents:**
```python
state_dict = {
    "epoch": epoch,
    "best_score": self.best_score,
    "optimizer": self.optimizer.state_dict(),
    "scaler": self.scaler.state_dict(),
    "model": self.model.module.state_dict()  # .module for DDP
}
```
[audio_zen/trainer/base_trainer.py:208-218]()

**Resume Logic:**
1. Load `latest_model.tar` [audio_zen/trainer/base_trainer.py:171]()
2. Restore `start_epoch`, `best_score` [audio_zen/trainer/base_trainer.py:177-178]()
3. Load optimizer and scaler states [audio_zen/trainer/base_trainer.py:179-180]()
4. Load model weights [audio_zen/trainer/base_trainer.py:182-186]()
5. Continue training from `start_epoch + 1` [audio_zen/trainer/base_trainer.py:177]()

**Sources:** [audio_zen/trainer/base_trainer.py:157-238]()

---

## Validation and Metrics

Validation runs periodically (controlled by `validation_interval`) and computes objective quality metrics:

**Validation Workflow:**

1. **Set model to eval mode**: `model.eval()` disables dropout/batchnorm training behavior [audio_zen/trainer/base_trainer.py:274-275]()
2. **Iterate validation dataset**: Process each file with batch_size=1 [recipes/dns_interspeech_2020/fullsubnet/trainer.py:108-110]()
3. **Full audio reconstruction**: Apply STFT → model → mask → ISTFT [recipes/dns_interspeech_2020/fullsubnet/trainer.py:118-138]()
4. **Audio visualization**: Log samples to TensorBoard [recipes/dns_interspeech_2020/fullsubnet/trainer.py:151-154]()
5. **Parallel metric computation**: Use `joblib` to compute metrics across multiple workers [audio_zen/trainer/base_trainer.py:346-363]()
6. **Best model tracking**: Compare score and save if improved [audio_zen/trainer/base_trainer.py:414-417]()

**Metric Computation:**
```python
score_on_enhanced = Parallel(n_jobs=num_workers)(
    delayed(metrics.REGISTERED_METRICS[metric_name])(ref, est)
    for ref, est in zip(clean_list, enhanced_list)
)
```
[audio_zen/trainer/base_trainer.py:350-353]()

**Validation Score Calculation:**
The validation score used for best model selection combines STOI and WB_PESQ:
```python
validation_score = (stoi_mean + transform_pesq_range(wb_pesq_mean)) / 2
```
[audio_zen/trainer/base_trainer.py:370]()

For detailed metric information, see [Evaluation and Metrics](#7).

**Sources:** [audio_zen/trainer/base_trainer.py:316-371](), [recipes/dns_interspeech_2020/fullsubnet/trainer.py:78-181]()

---

## TensorBoard Logging

Training progress is logged to TensorBoard for real-time monitoring:

**Logged Information:**

| Log Type | Tag Pattern | Source Method |
|----------|-------------|---------------|
| Training loss | `Loss/Train` | `_train_epoch()` |
| Validation loss (total) | `Loss/Validation_Total` | `_validation_epoch()` |
| Validation loss (with reverb) | `Loss/With_reverb` | `_validation_epoch()` |
| Validation loss (no reverb) | `Loss/No_reverb` | `_validation_epoch()` |
| Metrics (STOI, PESQ, SI-SDR) | `{mark}_Validation/{metric_name}` | `metrics_visualization()` |
| Audio samples | `{mark}_Speech/{name}_{Noisy/Enhanced/Clean}` | `spec_audio_visualization()` |
| Spectrograms | `{mark}_Spectrogram/{name}` | `spec_audio_visualization()` |
| Configuration | `Configuration` | `__init__()` |

**Initialization:**
```python
self.writer = SummaryWriter(
    self.logs_dir.as_posix(), max_queue=5, flush_secs=30
)
```
[audio_zen/trainer/base_trainer.py:111-113]()

**View Logs:**
```bash
tensorboard --logdir ~/Experiments/FullSubNet/<experiment_name>/logs
```

For detailed logging information, see [Monitoring and Logging](#4.6).

**Sources:** [audio_zen/trainer/base_trainer.py:111-118](), [audio_zen/trainer/base_trainer.py:277-370]()

---

## Directory Structure

The training system creates the following directory structure:

```
~/Experiments/FullSubNet/<experiment_name>/
├── checkpoints/
│   ├── latest_model.tar          # Full checkpoint for resuming
│   ├── best_model.tar            # Best validation score checkpoint
│   ├── model_0001.pth            # Model weights at epoch 1
│   ├── model_0002.pth            # Model weights at epoch 2
│   └── ...
├── logs/                         # TensorBoard logs
│   └── events.out.tfevents...
├── YYYY-MM-DD-HH-MM-SS.toml      # Configuration backup
└── YYYY-MM-DD-HH-MM-SS/          # Source code backup
    └── audio_zen/...
```

**Directory Creation:**
The `prepare_empty_dir()` function [audio_zen/trainer/base_trainer.py:109]() handles directory creation and cleanup based on the `resume` flag.

**Sources:** [audio_zen/trainer/base_trainer.py:91-109]()

---

## Extension Points

The training system can be extended through:

1. **Custom Trainers**: Inherit from `BaseTrainer` and implement `_train_epoch()` and `_validation_epoch()` [audio_zen/trainer/base_trainer.py:422-427]()
2. **Custom Loss Functions**: Register in `audio_zen.loss` module and reference in TOML [recipes/dns_interspeech_2020/train.py:61-63]()
3. **Custom Metrics**: Add to `REGISTERED_METRICS` dictionary [audio_zen/trainer/base_trainer.py:339-341]()
4. **Custom Preprocessing**: Implement in trainer's `_train_epoch()` method (e.g., `drop_band`)

For detailed extension patterns, see [Advanced Topics](#8).

**Sources:** [audio_zen/trainer/base_trainer.py:422-427](), [recipes/dns_interspeech_2020/train.py:61-63]()

---

