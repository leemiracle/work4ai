<!-- source: DeepWiki mcp.deepwiki.com · repo nnsvs/nnsvs · page 4 Training · fetched 2026-12-09 -->

# Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/changelog.rst](docs/changelog.rst)
- [docs/how_to_choose_model.rst](docs/how_to_choose_model.rst)
- [docs/index.rst](docs/index.rst)
- [docs/modules/gen.rst](docs/modules/gen.rst)
- [docs/modules/io.rst](docs/modules/io.rst)
- [docs/modules/svs.rst](docs/modules/svs.rst)
- [docs/overview.rst](docs/overview.rst)
- [docs/recipes.rst](docs/recipes.rst)
- [docs/tips.rst](docs/tips.rst)
- [docs/train_postfilters.rst](docs/train_postfilters.rst)
- [docs/train_usfgan.rst](docs/train_usfgan.rst)
- [docs/train_vocoders.rst](docs/train_vocoders.rst)
- [docs/update_guide.rst](docs/update_guide.rst)
- [nnsvs/base.py](nnsvs/base.py)
- [nnsvs/bin/generate.py](nnsvs/bin/generate.py)
- [nnsvs/bin/synthesis.py](nnsvs/bin/synthesis.py)
- [nnsvs/bin/train.py](nnsvs/bin/train.py)
- [nnsvs/gen.py](nnsvs/gen.py)
- [nnsvs/mdn.py](nnsvs/mdn.py)
- [nnsvs/model.py](nnsvs/model.py)
- [nnsvs/multistream.py](nnsvs/multistream.py)
- [nnsvs/train_util.py](nnsvs/train_util.py)
- [nnsvs/version.py](nnsvs/version.py)
- [tests/test_mdn.py](tests/test_mdn.py)

</details>



## Purpose and Scope

This page documents the training infrastructure in NNSVS, covering the complete workflow from data loading to model checkpointing. It explains how models are trained, how losses are computed for different prediction types, and how the configuration system works.

For information about:
- Model architectures and their implementations, see [Core Architecture](#2)
- Data preprocessing and feature extraction, see [Data Pipeline](#3)
- Using trained models for synthesis, see [Synthesis and Generation](#5)
- Running complete training workflows, see [Recipe System](#6)

## Training Workflow

```mermaid
graph TB
    subgraph "Configuration"
        HydraConfig["Hydra Config<br/>config.yaml"]
        ModelConfig["Model Config<br/>model/*.yaml"]
        DataConfig["Data Config<br/>data/*.yaml"]
        TrainConfig["Train Config<br/>train/*.yaml"]
    end
    
    subgraph "Setup Phase"
        LoadConfig["Load Configuration<br/>setup()"]
        InitModel["Instantiate Model<br/>hydra.utils.instantiate()"]
        InitOptim["Initialize Optimizer<br/>optim.Adam, etc."]
        InitScheduler["Initialize LR Scheduler<br/>ExponentialLR, etc."]
        LoadScalers["Load Scalers<br/>joblib.load()"]
    end
    
    subgraph "Data Loading"
        Dataset["Dataset<br/>train_util.Dataset"]
        BatchSampler["Batch Sampler<br/>batch_by_size()"]
        DataLoader["DataLoader<br/>collate_fn"]
        Batches["Batches<br/>(x, y, lengths)"]
    end
    
    subgraph "Training Loop"
        Epoch["For Each Epoch"]
        TrainPhase["Training Phase"]
        DevPhase["Dev Phase"]
        Forward["Forward Pass<br/>model(x, lengths)"]
        ComputeLoss["Compute Loss<br/>by PredictionType"]
        Backward["Backward Pass<br/>loss.backward()"]
        OptimStep["Optimizer Step<br/>optimizer.step()"]
        SchedulerStep["Scheduler Step<br/>lr_scheduler.step()"]
    end
    
    subgraph "Monitoring"
        TensorBoard["TensorBoard<br/>SummaryWriter"]
        MLflow["MLflow<br/>mlflow.log_metric()"]
        Metrics["Compute Metrics<br/>RMSE, MCD"]
    end
    
    subgraph "Checkpointing"
        SaveBest["Save Best Model<br/>best_loss.pth"]
        SaveInterval["Save Interval<br/>epoch*.pth"]
        SaveLatest["Save Latest<br/>latest.pth"]
    end
    
    HydraConfig --> LoadConfig
    ModelConfig --> LoadConfig
    DataConfig --> LoadConfig
    TrainConfig --> LoadConfig
    
    LoadConfig --> InitModel
    LoadConfig --> InitOptim
    LoadConfig --> InitScheduler
    LoadConfig --> LoadScalers
    
    LoadConfig --> Dataset
    Dataset --> BatchSampler
    BatchSampler --> DataLoader
    DataLoader --> Batches
    
    InitModel --> Epoch
    InitOptim --> Epoch
    InitScheduler --> Epoch
    Batches --> Epoch
    
    Epoch --> TrainPhase
    Epoch --> DevPhase
    TrainPhase --> Forward
    DevPhase --> Forward
    Forward --> ComputeLoss
    ComputeLoss --> Backward
    Backward --> OptimStep
    OptimStep --> Metrics
    
    Metrics --> TensorBoard
    Metrics --> MLflow
    
    Epoch --> SchedulerStep
    DevPhase --> SaveBest
    Epoch --> SaveInterval
    Epoch --> SaveLatest
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/bin/train.py:138-260]()

## Configuration with Hydra

NNSVS uses [Hydra](https://hydra.cc/) for hierarchical configuration management. Configurations are organized into separate YAML files for modularity and composability.

### Configuration Structure

```mermaid
graph TB
    ConfigYAML["config.yaml<br/>Recipe-level config"]
    
    subgraph "Model Configs"
        TimelagModel["timelag/model/<br/>timelag_mdn.yaml"]
        DurationModel["duration/model/<br/>duration_mdn.yaml"]
        AcousticModel["acoustic/model/<br/>acoustic_resf0.yaml"]
    end
    
    subgraph "Data Configs"
        TimelagData["timelag/data/<br/>myconfig.yaml"]
        DurationData["duration/data/<br/>myconfig.yaml"]
        AcousticData["acoustic/data/<br/>myconfig.yaml"]
    end
    
    subgraph "Train Configs"
        TimelagTrain["timelag/train/<br/>myconfig.yaml"]
        DurationTrain["duration/train/<br/>myconfig.yaml"]
        AcousticTrain["acoustic/train/<br/>myconfig.yaml"]
    end
    
    ConfigYAML --> TimelagModel
    ConfigYAML --> DurationModel
    ConfigYAML --> AcousticModel
    
    ConfigYAML --> TimelagData
    ConfigYAML --> DurationData
    ConfigYAML --> AcousticData
    
    ConfigYAML --> TimelagTrain
    ConfigYAML --> DurationTrain
    ConfigYAML --> AcousticTrain
```

### Key Configuration Parameters

| Parameter | Location | Description |
|-----------|----------|-------------|
| `_target_` | model/*.yaml | Fully qualified class name for instantiation |
| `nepochs` | train/*.yaml | Number of training epochs |
| `max_train_steps` | train/*.yaml | Maximum training steps (-1 for epoch-based) |
| `batch_size` | data/*.yaml | Fixed batch size (if batch_max_frames = 0) |
| `batch_max_frames` | data/*.yaml | Dynamic batch size by max frames |
| `feats_criterion` | train/*.yaml | Loss function: "mse" or "l1" |
| `use_amp` | train/*.yaml | Enable mixed precision training |
| `checkpoint_epoch_interval` | train/*.yaml | Interval for saving checkpoints |

### Model Instantiation

Models are instantiated using Hydra's `instantiate` function based on the `_target_` specification:

```yaml
# Example model config
netG:
  _target_: nnsvs.model.MDNv2
  in_dim: 300
  hidden_dim: 256
  out_dim: 3
  num_layers: 3
  dropout: 0.5
  num_gaussians: 8
  dim_wise: True
```

This configuration is loaded and the model is created via:
```python
model = hydra.utils.instantiate(config.model.netG)
```

**Sources:** [nnsvs/train_util.py:704](), [nnsvs/bin/train.py:263-264]()

## Data Loading and Batching

### Dataset Class

The `Dataset` class handles loading of input-output feature pairs from disk with optional caching:

```mermaid
graph LR
    Files["Feature Files<br/>*-feats.npy"]
    Dataset["Dataset<br/>__getitem__()"]
    Cache["In-Memory Cache<br/>Manager.list()"]
    Batch["Batched Data<br/>(x, y, lengths)"]
    
    Files --> Dataset
    Dataset --> Cache
    Cache --> Dataset
    Dataset --> Batch
```

**Key Features:**
- Lazy loading from `.npy` files
- Optional multiprocessing-safe caching via `Manager`
- Length-based sorting for efficient packing
- Filtering of long sequences to avoid OOM

**Sources:** [nnsvs/train_util.py:222-283]()

### Dynamic Batching

NNSVS supports dynamic batching via `batch_by_size()` to maximize GPU utilization while avoiding memory overflow:

```mermaid
graph TB
    Indices["Sorted Indices<br/>by sequence length"]
    NumTokens["num_tokens_fn<br/>Get sequence length"]
    BatchBySize["batch_by_size()"]
    Batches["Variable-size Batches<br/>Max tokens constraint"]
    
    Indices --> BatchBySize
    NumTokens --> BatchBySize
    BatchBySize --> Batches
    
    MaxTokens["max_tokens<br/>Max frames per batch"]
    MaxSentences["max_sentences<br/>Max sequences per batch"]
    
    MaxTokens --> BatchBySize
    MaxSentences --> BatchBySize
```

**Algorithm:**
1. Sort sequences by length
2. Group sequences until `max_tokens` or `max_sentences` is reached
3. Ensure batch size is multiple of `required_batch_size_multiple` (for DDP)

**Sources:** [nnsvs/train_util.py:162-219]()

### Collate Functions

| Function | Purpose | Features |
|----------|---------|----------|
| `collate_fn_default` | Standard padding | Pads to max length in batch |
| `collate_fn_random_segments` | Fixed-length segments | Random cropping for memory efficiency |

**Sources:** [nnsvs/train_util.py:303-396]()

## Training Loop and Loss Computation

### Main Training Loop

The training loop is implemented in `train_loop()` and follows this structure:

```mermaid
graph TB
    StartEpoch["Start Epoch Loop"]
    PhaseLoop["For phase in train/dev"]
    SetEpoch["Set Sampler Epoch<br/>(for DDP)"]
    BatchLoop["For batch in DataLoader"]
    
    SortLengths["Sort by lengths<br/>(for PackedSequence)"]
    ToDevice["Move to device"]
    TrainStep["train_step()"]
    
    LogMetrics["Log metrics<br/>TensorBoard/MLflow"]
    SaveBest["Save if best dev loss"]
    SaveInterval["Save at interval"]
    LRStep["lr_scheduler.step()"]
    
    StartEpoch --> PhaseLoop
    PhaseLoop --> SetEpoch
    SetEpoch --> BatchLoop
    BatchLoop --> SortLengths
    SortLengths --> ToDevice
    ToDevice --> TrainStep
    TrainStep --> LogMetrics
    
    PhaseLoop --> SaveBest
    PhaseLoop --> LRStep
    StartEpoch --> SaveInterval
```

**Sources:** [nnsvs/bin/train.py:138-260]()

### Loss Computation by Prediction Type

Different model types require different loss functions, determined by `model.prediction_type()`:

```mermaid
graph TB
    PredType{PredictionType}
    
    Deterministic["DETERMINISTIC<br/>MSE or L1 Loss"]
    Probabilistic["PROBABILISTIC<br/>MDN Loss"]
    Multistream["MULTISTREAM_HYBRID<br/>Per-stream Losses"]
    Diffusion["DIFFUSION<br/>Noise Reconstruction"]
    
    PredType -->|"==DETERMINISTIC"| Deterministic
    PredType -->|"==PROBABILISTIC"| Probabilistic
    PredType -->|"==MULTISTREAM_HYBRID"| Multistream
    PredType -->|"==DIFFUSION"| Diffusion
    
    Deterministic --> MSE["MSELoss or L1Loss"]
    Probabilistic --> MDNLoss["mdn_loss()<br/>Negative log-likelihood"]
    Multistream --> StreamWise["Stream-wise losses<br/>with weights"]
    
    MSE --> Mask["Apply mask<br/>for padding"]
    MDNLoss --> Mask
    StreamWise --> Mask
    
    Mask --> FinalLoss["Final Loss"]
```

#### Deterministic Loss

For deterministic models (FFN, LSTM, etc.):

```python
# MSE or L1 loss
criterion = nn.MSELoss(reduction='none') if feats_criterion == 'mse' else nn.L1Loss(reduction='none')
loss = criterion(pred_out_feats.masked_select(mask), out_feats.masked_select(mask)).mean()
```

**Sources:** [nnsvs/bin/train.py:63-68](), [nnsvs/bin/train.py:114-117]()

#### Probabilistic Loss (MDN)

For MDN-based models:

```python
# MDN outputs: (log_pi, log_sigma, mu)
pi, sigma, mu = pred_out_feats
loss = mdn_loss(pi, sigma, mu, out_feats, reduce=False)
loss = loss.masked_select(mask).mean()
```

The `mdn_loss` computes negative log-likelihood:

$$\mathcal{L} = -\log \sum_{k=1}^{K} \pi_k \mathcal{N}(y | \mu_k, \sigma_k^2)$$

**Sources:** [nnsvs/bin/train.py:91-98](), [nnsvs/mdn.py:78-154]()

#### Stream-wise Loss

For multi-stream models with `stream_wise_loss=True`:

```python
# Split features into streams
streams = split_streams(out_feats, stream_sizes)
pred_streams = split_streams(pred_out_feats, stream_sizes)

# Weighted sum of per-stream losses
loss = 0
for pred_stream, stream, weight in zip(pred_streams, streams, stream_weights):
    loss += weight * criterion(pred_stream.masked_select(mask), stream.masked_select(mask)).mean()
```

**Sources:** [nnsvs/bin/train.py:100-112]()

## Optimization

### Optimizers and Schedulers

NNSVS supports any PyTorch optimizer and learning rate scheduler via configuration:

```yaml
# Example optimizer config
optim:
  optimizer:
    name: Adam
    params:
      lr: 0.001
      betas: [0.9, 0.999]
      weight_decay: 0.0
  lr_scheduler:
    name: ExponentialLR
    params:
      gamma: 0.999
```

Instantiation is handled by `_instantiate_optim()`:

**Sources:** [nnsvs/train_util.py:617-626]()

### Gradient Clipping

Gradient clipping is applied for training stability (when using GAN-based models):

```python
# In train_postfilter.py
grad_norm = torch.nn.utils.clip_grad_norm_(netG.parameters(), clip_norm=1.0)
```

**Sources:** Referenced in training documentation, implemented in GAN training scripts

### Mixed Precision Training

When `use_amp=True`, training uses automatic mixed precision (AMP) via `GradScaler`:

```mermaid
graph LR
    Forward["Forward Pass<br/>with autocast()"]
    ComputeLoss["Compute Loss<br/>with autocast()"]
    ScaleLoss["grad_scaler.scale(loss)"]
    Backward["Backward Pass"]
    UnscaleGrad["grad_scaler.step(optimizer)"]
    UpdateScale["grad_scaler.update()"]
    
    Forward --> ComputeLoss
    ComputeLoss --> ScaleLoss
    ScaleLoss --> Backward
    Backward --> UnscaleGrad
    UnscaleGrad --> UpdateScale
```

**Benefits:**
- Reduced memory usage (~50%)
- Faster training on supported GPUs (Volta, Turing, Ampere)
- Maintained numerical stability via loss scaling

**Sources:** [nnsvs/train_util.py:697-701](), [nnsvs/bin/train.py:84-117]()

## Setup Functions

Two main setup functions prepare the training environment:

| Function | Purpose | Models |
|----------|---------|--------|
| `setup()` | Standard model training | Timelag, Duration, Acoustic |
| `setup_gan()` | GAN-based training | Post-filters (Generator + Discriminator) |

### Setup Process

```mermaid
graph TB
    Config["Configuration"]
    
    Logger["Initialize Logger<br/>getLogger()"]
    Seed["Set Random Seed<br/>init_seed()"]
    Device["Set Device<br/>CPU/CUDA"]
    
    InstModel["Instantiate Model<br/>hydra.utils.instantiate()"]
    InstOptim["Create Optimizer"]
    InstSched["Create LR Scheduler"]
    
    LoadData["Get Data Loaders<br/>get_data_loaders()"]
    LoadScalers["Load Scalers<br/>joblib.load()"]
    
    Resume["Resume from Checkpoint<br/>_resume()"]
    
    InitWriter["Initialize Writer<br/>TensorBoard or MLflow"]
    
    Config --> Logger
    Config --> Seed
    Config --> Device
    Config --> InstModel
    Config --> InstOptim
    Config --> InstSched
    Config --> LoadData
    Config --> LoadScalers
    Config --> Resume
    Config --> InitWriter
```

**Sources:** [nnsvs/train_util.py:656-785](), [nnsvs/train_util.py:788-912]()

## Monitoring and Logging

### TensorBoard Integration

When `config.mlflow.enabled=False`, training uses TensorBoard for monitoring:

```python
writer = SummaryWriter(log_dir)
writer.add_scalar('Loss/train', loss, step)
writer.add_scalar('RMSE/dev', rmse, epoch)
```

**Logged Metrics:**
- Training/dev loss per step and epoch
- Objective metrics (RMSE, MCD) per epoch
- Spectrograms (for acoustic models)
- Audio samples (for acoustic models)
- F0 and aperiodicity visualizations

**Sources:** [nnsvs/train_util.py:754](), [nnsvs/bin/train.py:206-236]()

### MLflow Integration

When `config.mlflow.enabled=True`, MLflow replaces TensorBoard:

```python
mlflow.set_experiment(config.mlflow.experiment)
mlflow.log_params(config)
mlflow.log_metric('train_loss', loss, step=epoch)
mlflow.log_artifacts(out_dir)
```

**Sources:** [nnsvs/train_util.py:745-750](), [nnsvs/bin/train.py:298-316]()

### Checkpoint Management

Checkpoints are saved with the following strategy:

| Checkpoint | Condition | Filename |
|------------|-----------|----------|
| Best model | Dev loss < best_dev_loss | `best_loss.pth` |
| Interval | epoch % checkpoint_epoch_interval == 0 | `epoch{:04d}.pth` |
| Latest | Every epoch | `latest.pth` |

Each checkpoint contains:
- `state_dict`: Model parameters
- `optimizer_state`: Optimizer state
- `lr_scheduler_state`: LR scheduler state

**Sources:** [nnsvs/train_util.py:559-605]()

## Model-Specific Training Scripts

NNSVS provides specialized training scripts for different model types:

```mermaid
graph TB
    TrainPy["train.py<br/>Standard Models"]
    TrainAcoustic["train_acoustic.py<br/>Acoustic Models"]
    TrainPostfilter["train_postfilter.py<br/>GAN Post-filters"]
    
    subgraph "train.py supports"
        Timelag["Timelag Models<br/>MDN, VariancePredictor"]
        Duration["Duration Models<br/>MDN, VariancePredictor"]
    end
    
    subgraph "train_acoustic.py supports"
        SingleStream["Single-stream<br/>Conv1dResnet, LSTM"]
        MultiStream["Multi-stream<br/>NPSS, ResF0 models"]
        DiffusionModel["Diffusion<br/>GaussianDiffusion"]
    end
    
    subgraph "train_postfilter.py supports"
        GenDisc["Generator-Discriminator<br/>Conv2dPostFilter + Conv2dD"]
    end
    
    TrainPy --> Timelag
    TrainPy --> Duration
    TrainAcoustic --> SingleStream
    TrainAcoustic --> MultiStream
    TrainAcoustic --> DiffusionModel
    TrainPostfilter --> GenDisc
```

### Key Differences

| Script | Loss Computation | Special Features |
|--------|------------------|------------------|
| `train.py` | Single loss function | Simple, used for timelag/duration |
| `train_acoustic.py` | Supports pitch regularization | Multi-stream support, residual F0 |
| `train_postfilter.py` | Generator + Discriminator + FM losses | Adversarial training, feature matching |

**Sources:** [nnsvs/bin/train.py:1-343](), Train acoustic and postfilter scripts mentioned in documentation

## Resume Training

Training can be resumed from a checkpoint:

```yaml
# In train config
resume:
  checkpoint: /path/to/checkpoint.pth
  load_optimizer: true
```

The `_resume()` function:
1. Loads model state dict
2. Optionally loads optimizer and scheduler states
3. Handles shape mismatches (for fine-tuning)
4. Logs skipped parameters

**Sources:** [nnsvs/train_util.py:629-654]()

## Distributed Training

NNSVS supports distributed data parallel (DDP) training:

```yaml
# Enable DDP
train:
  use_ddp: true
```

When enabled:
1. Initializes process group with `dist.init_process_group('nccl')`
2. Wraps model with `DistributedDataParallel`
3. Uses `DistributedSampler` for data loading
4. Splits batches across ranks in dynamic batching

**Sources:** [nnsvs/bin/train.py:272-277](), [nnsvs/train_util.py:463-482]()

---

