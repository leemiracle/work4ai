<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 10 API Reference · fetched 2026-11-25 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/acoustics/feature.py](audio_zen/acoustics/feature.py)
- [audio_zen/inferencer/base_inferencer.py](audio_zen/inferencer/base_inferencer.py)
- [audio_zen/model/base_model.py](audio_zen/model/base_model.py)
- [audio_zen/trainer/base_trainer.py](audio_zen/trainer/base_trainer.py)

</details>



This page provides comprehensive API documentation for the FullSubNet codebase's key classes, functions, and modules. It covers the core infrastructure classes (`BaseTrainer`, `BaseInferencer`, `BaseModel`), audio processing functions (STFT/ISTFT, normalization, augmentation), and utility methods.

For high-level system architecture and training/inference workflows, see [System Architecture](#1.3). For guidance on extending these classes, see [Advanced Topics](#8). For usage examples and configuration details, see [Training System](#4) and [Inference System](#5).

---

## Core Infrastructure Classes

### Class Hierarchy Overview

```mermaid
graph TB
    subgraph "Base Infrastructure"
        BaseModel["BaseModel<br/>audio_zen.model.base_model<br/>───────────────<br/>+ freq_unfold()<br/>+ drop_band()<br/>+ norm_wrapper()<br/>+ offline_laplace_norm()<br/>+ cumulative_laplace_norm()<br/>+ weight_init()"]
        
        BaseTrainer["BaseTrainer<br/>audio_zen.trainer.base_trainer<br/>───────────────<br/>+ train()<br/>+ _train_epoch()<br/>+ _validation_epoch()<br/>+ _save_checkpoint()<br/>+ _resume_checkpoint()<br/>+ metrics_visualization()<br/>+ spec_audio_visualization()"]
        
        BaseInferencer["BaseInferencer<br/>audio_zen.inferencer.base_inferencer<br/>───────────────<br/>+ __call__()<br/>+ _load_model()<br/>+ _load_dataloader()<br/>+ _unfold()<br/>+ _unfold_along_time()"]
    end
    
    subgraph "Model Implementations"
        FullSubNet["FullSubNet<br/>Inherits BaseModel"]
        FastFullSubNet["Fast FullSubNet<br/>Inherits BaseModel"]
        ImprovedFullSubNet["Improved FullSubNet<br/>Inherits BaseModel"]
    end
    
    subgraph "Trainer Implementations"
        RecipeTrainer["Recipe-Specific Trainer<br/>Inherits BaseTrainer<br/>───────────────<br/>Implements:<br/>_train_epoch()<br/>_validation_epoch()"]
    end
    
    BaseModel --> FullSubNet
    BaseModel --> FastFullSubNet
    BaseModel --> ImprovedFullSubNet
    BaseTrainer --> RecipeTrainer
```

**Sources:** [audio_zen/model/base_model.py:1-440](), [audio_zen/trainer/base_trainer.py:1-427](), [audio_zen/inferencer/base_inferencer.py:1-202]()

---

## BaseTrainer

The `BaseTrainer` class provides the foundational infrastructure for distributed training, checkpointing, logging, and validation orchestration.

### Constructor

[audio_zen/trainer/base_trainer.py:28-137]()

```python
BaseTrainer(dist, rank, config, resume, only_validation, model, loss_function, optimizer)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `dist` | `torch.distributed` | Distributed training context |
| `rank` | `int` | Process rank for distributed training |
| `config` | `dict` | Configuration dictionary from TOML file |
| `resume` | `bool` | Whether to resume from latest checkpoint |
| `only_validation` | `bool` | Skip training, only run validation |
| `model` | `nn.Module` | Model to train |
| `loss_function` | `callable` | Loss function |
| `optimizer` | `torch.optim.Optimizer` | Optimizer instance |

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `model` | `DistributedDataParallel` | Wrapped model for multi-GPU training |
| `scaler` | `GradScaler` | AMP gradient scaler |
| `torch_stft` | `partial` | Pre-configured STFT function |
| `torch_istft` | `partial` | Pre-configured ISTFT function |
| `checkpoints_dir` | `Path` | Directory for saving checkpoints |
| `writer` | `SummaryWriter` | TensorBoard writer (rank 0 only) |

### Key Methods

#### train()

[audio_zen/trainer/base_trainer.py:372-421]()

Main training loop that orchestrates epoch training, validation, and checkpointing.

```python
def train(self) -> None
```

**Behavior:**
- Iterates from `start_epoch` to `epochs`
- Calls `_train_epoch()` for each epoch
- Periodically runs validation via `_validation_epoch()`
- Saves checkpoints based on `save_checkpoint_interval`
- Only rank 0 performs validation and checkpointing

#### _save_checkpoint()

[audio_zen/trainer/base_trainer.py:194-238]()

```python
def _save_checkpoint(self, epoch: int, is_best_epoch: bool = False) -> None
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `epoch` | `int` | Current epoch number |
| `is_best_epoch` | `bool` | Whether this is the best-performing epoch |

**Saves three types of checkpoints:**
1. `latest_model.tar` - Full checkpoint (overwritten each time)
2. `model_{epoch}.pth` - Model-only checkpoint
3. `best_model.tar` - Best-performing model (if `is_best_epoch=True`)

**Checkpoint contents:**
- `epoch`: Current epoch number
- `best_score`: Best validation metric score
- `optimizer`: Optimizer state dict
- `scaler`: AMP scaler state dict
- `model`: Model state dict (unwrapped from DDP)

#### _resume_checkpoint()

[audio_zen/trainer/base_trainer.py:157-192]()

```python
def _resume_checkpoint(self) -> None
```

Resumes training from `checkpoints_dir/latest_model.tar`. Updates:
- `start_epoch`
- `best_score`
- `optimizer` state
- `scaler` state
- `model` weights

#### metrics_visualization()

[audio_zen/trainer/base_trainer.py:316-370]()

```python
def metrics_visualization(
    self,
    noisy_list: list,
    clean_list: list,
    enhanced_list: list,
    metrics_list: list,
    epoch: int,
    num_workers: int = 10,
    mark: str = ""
) -> float
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `noisy_list` | `list[np.ndarray]` | List of noisy audio waveforms |
| `clean_list` | `list[np.ndarray]` | List of clean reference waveforms |
| `enhanced_list` | `list[np.ndarray]` | List of enhanced audio waveforms |
| `metrics_list` | `list[str]` | List of metric names to compute |
| `epoch` | `int` | Current epoch for logging |
| `num_workers` | `int` | Parallel workers for metric computation |
| `mark` | `str` | Prefix for TensorBoard tags |

**Returns:** `float` - Average of STOI and transformed WB_PESQ (composite metric)

**Requirements:**
- `metrics_list` must include `"STOI"` and `"WB_PESQ"`
- All metrics must be registered in `audio_zen.metrics.REGISTERED_METRICS`

#### spec_audio_visualization()

[audio_zen/trainer/base_trainer.py:277-314]()

```python
def spec_audio_visualization(
    self,
    noisy: np.ndarray,
    enhanced: np.ndarray,
    clean: np.ndarray,
    name: str,
    epoch: int,
    mark: str = ""
) -> None
```

Logs audio samples and their spectrograms to TensorBoard at 16 kHz sample rate.

#### Abstract Methods

Subclasses must implement:

```python
def _train_epoch(self, epoch: int) -> None
def _validation_epoch(self, epoch: int) -> float
```

**Sources:** [audio_zen/trainer/base_trainer.py:28-427]()

---

## BaseInferencer

The `BaseInferencer` class handles model loading, dataset iteration, and output generation for inference.

### Constructor

[audio_zen/inferencer/base_inferencer.py:17-69]()

```python
BaseInferencer(config, checkpoint_path, output_dir)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `dict` | Inference configuration from TOML |
| `checkpoint_path` | `str` or `Path` | Path to model checkpoint (`.tar` file) |
| `output_dir` | `str` or `Path` | Root directory for saving outputs |

**Key Attributes:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `device` | `torch.device` | GPU device for inference |
| `dataloader` | `DataLoader` | Dataset loader (batch_size=1) |
| `model` | `nn.Module` | Loaded model in eval mode |
| `enhanced_dir` | `Path` | Output directory for enhanced audio |
| `noisy_dir` | `Path` | Output directory for noisy audio copies |
| `torch_stft` | `partial` | Pre-configured STFT function |
| `torch_istft` | `partial` | Pre-configured ISTFT function |

### Key Methods

#### __call__()

[audio_zen/inferencer/base_inferencer.py:163-195]()

```python
def __call__(self) -> None
```

Main inference loop that:
1. Iterates over `dataloader`
2. Dispatches to inference method specified by `config["inferencer"]["type"]`
3. Saves enhanced audio to `enhanced_dir` as 16-bit WAV files
4. Saves noisy audio to `noisy_dir` for reference

**Output format:**
- Sample rate: From `config["acoustics"]["sr"]`
- Bit depth: 16-bit integer
- Amplitude scaling: `0.8 * max_amplitude`

#### _load_model()

[audio_zen/inferencer/base_inferencer.py:144-161]()

```python
@staticmethod
def _load_model(model_config, checkpoint_path, device) -> tuple[nn.Module, int]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_config` | `dict` | Model configuration with path and args |
| `checkpoint_path` | `Path` | Path to checkpoint file |
| `device` | `torch.device` | Target device |

**Returns:** `(model, epoch)` tuple

**Behavior:**
- Dynamically initializes model using `initialize_module()`
- Loads checkpoint from disk (CPU map_location)
- Strips `"module."` prefix from keys (for DDP compatibility)
- Sets model to eval mode
- Moves model to target device

#### _load_dataloader()

[audio_zen/inferencer/base_inferencer.py:71-81]()

```python
@staticmethod
def _load_dataloader(dataset_config) -> DataLoader
```

Creates a DataLoader with `batch_size=1` and `num_workers=0` for sequential inference.

#### _unfold()

[audio_zen/inferencer/base_inferencer.py:83-108]()

```python
@staticmethod
def _unfold(input, pad_mode, n_neighbor) -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `input` | `torch.Tensor` | Input tensor [B, C, F, T] |
| `pad_mode` | `str` | Padding mode for `functional.pad` |
| `n_neighbor` | `int` | Number of neighboring frequencies per side |

**Returns:** `torch.Tensor` [B, N, C, F_s, T] where:
- N = number of sub-band units (equal to F)
- F_s = sub-band frequency size (2 * n_neighbor + 1)

**Purpose:** Unfolds spectrogram into overlapped sub-bands along frequency axis.

#### _unfold_along_time()

[audio_zen/inferencer/base_inferencer.py:110-142]()

```python
@staticmethod
def _unfold_along_time(input, context_size) -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `input` | `torch.Tensor` | Input tensor [B, C, F, T] |
| `context_size` | `int` | Number of past frames for context |

**Returns:** `torch.Tensor` [B, N, C, F, chunk_size] where:
- N = number of chunks
- chunk_size = context_size + 1

**Purpose:** Creates overlapping temporal chunks for streaming inference.

**Sources:** [audio_zen/inferencer/base_inferencer.py:17-202]()

---

## BaseModel

The `BaseModel` class provides utility methods for frequency unfolding, normalization, and weight initialization used across all model variants.

### Core Utilities

#### freq_unfold()

[audio_zen/model/base_model.py:13-46]()

```python
@staticmethod
def freq_unfold(input, num_neighbors) -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `input` | `torch.Tensor` | Input spectrogram [B, C, F, T] |
| `num_neighbors` | `int` | Neighbors per side (0 = no unfolding) |

**Returns:** `torch.Tensor` [B, N, C, F_s, T] where:
- N = number of sub-band units (F)
- F_s = 2 * num_neighbors + 1

**Behavior:**
- If `num_neighbors == 0`: returns reshaped input without unfolding
- Pads input with `reflect` mode
- Uses `functional.unfold` to create overlapping sub-bands
- Permutes dimensions for sub-band processing

#### drop_band()

[audio_zen/model/base_model.py:253-292]()

```python
@staticmethod
def drop_band(input, num_groups=2) -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `input` | `torch.Tensor` | Input tensor [B, C, F, T] |
| `num_groups` | `int` | Number of frequency groups (default: 2) |

**Returns:** `torch.Tensor` [B, C, F // num_groups, T]

**Purpose:** Reduces computational complexity by training different samples on different frequency sub-groups.

**Constraints:**
- `batch_size > num_groups`
- If `num_freqs % num_groups != 0`, high frequencies are dropped
- Each group processes interleaved frequencies

**Example:** With `num_groups=3`:
- Group 0: Frequencies 0, 3, 6, 9, ...
- Group 1: Frequencies 1, 4, 7, 10, ...
- Group 2: Frequencies 2, 5, 8, 11, ...

### Normalization Methods

```mermaid
graph LR
    subgraph "Normalization API"
        norm_wrapper["norm_wrapper(norm_type)<br/>Factory method"]
        
        offline_laplace["offline_laplace_norm()<br/>Utterance-level mean<br/>Input: [B,C,F,T]<br/>Output: [B,C,F,T]"]
        
        cumulative_laplace["cumulative_laplace_norm()<br/>Online cumulative mean<br/>Input: [B,C,F,T]<br/>Output: [B,C,F,T]"]
        
        offline_gaussian["offline_gaussian_norm()<br/>Zero-mean unit-variance<br/>Input: [B,C,F,T]<br/>Output: [B,C,F,T]"]
        
        cumulative_layer["cumulative_layer_norm()<br/>Online zero-mean norm<br/>Input: [B,C,F,T]<br/>Output: [B,C,F,T]"]
        
        forgetting["forgetting_norm()<br/>Exponential moving average<br/>Input: [B,C,F,T]<br/>Output: [B,C,F,T]"]
    end
    
    norm_wrapper --> offline_laplace
    norm_wrapper --> cumulative_laplace
    norm_wrapper --> offline_gaussian
    norm_wrapper --> cumulative_layer
    norm_wrapper --> forgetting
```

#### norm_wrapper()

[audio_zen/model/base_model.py:356-372]()

```python
def norm_wrapper(self, norm_type: str) -> callable
```

Factory method that returns the appropriate normalization function based on `norm_type`.

**Supported types:**
- `"offline_laplace_norm"`
- `"cumulative_laplace_norm"`
- `"offline_gaussian_norm"`
- `"cumulative_layer_norm"`
- `"forgetting_norm"`

#### offline_laplace_norm()

[audio_zen/model/base_model.py:203-218]()

```python
@staticmethod
def offline_laplace_norm(input) -> torch.Tensor
```

Normalizes by utterance-level mean:
```
normed = input / (mean(input) + 1e-5)
```

**Use case:** Non-causal normalization for offline processing.

#### cumulative_laplace_norm()

[audio_zen/model/base_model.py:220-251]()

```python
@staticmethod
def cumulative_laplace_norm(input) -> torch.Tensor
```

Normalizes by cumulative mean up to current frame:
```
cumulative_mean[t] = sum(input[:, :, :t+1]) / ((t+1) * F)
normed[t] = input[t] / (cumulative_mean[t] + epsilon)
```

**Use case:** Online/streaming normalization.

#### offline_gaussian_norm()

[audio_zen/model/base_model.py:294-309]()

```python
@staticmethod
def offline_gaussian_norm(input) -> torch.Tensor
```

Standard z-score normalization:
```
normed = (input - mean) / (std + 1e-5)
```

#### cumulative_layer_norm()

[audio_zen/model/base_model.py:311-354]()

```python
@staticmethod
def cumulative_layer_norm(input) -> torch.Tensor
```

Online z-score normalization with cumulative statistics:
```
cumulative_mean[t] = sum(input[:, :, :t+1]) / ((t+1) * F)
cumulative_std[t] = sqrt(cumulative_var[t] + epsilon)
normed[t] = (input[t] - cumulative_mean[t]) / cumulative_std[t]
```

#### forgetting_norm()

[audio_zen/model/base_model.py:102-151]()

```python
@staticmethod
def forgetting_norm(input, sample_length=192) -> torch.Tensor
```

Exponential moving average normalization:
```
alpha = (sample_length - 1) / (sample_length + 1)
mu[t] = alpha * mu[t-1] + (1 - alpha) * mean(input[t])
normed[t] = input[t] / (mu[t] + epsilon)
```

### Weight Initialization

#### weight_init()

[audio_zen/model/base_model.py:374-439]()

```python
def weight_init(self, m) -> None
```

Initializes weights for various layer types:

| Layer Type | Weight Init | Bias Init |
|------------|-------------|-----------|
| Conv1d, ConvTranspose1d | Normal | Normal |
| Conv2d/3d, ConvTranspose2d/3d | Xavier Normal | Normal |
| BatchNorm1d/2d/3d | Normal (mean=1, std=0.02) | Constant (0) |
| Linear | Xavier Normal | Normal |
| LSTM, LSTMCell, GRU, GRUCell | Orthogonal (≥2D params) | Normal |

**Usage:**
```python
model = MyModel()
model.apply(model.weight_init)
```

**Sources:** [audio_zen/model/base_model.py:1-440]()

---

## Audio Processing Functions

### STFT and ISTFT

#### stft()

[audio_zen/acoustics/feature.py:9-50]()

```python
def stft(y, n_fft, hop_length, win_length) -> tuple
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `y` | `torch.Tensor` | Input audio [B, T] or [B, C, T] |
| `n_fft` | `int` | FFT size |
| `hop_length` | `int` | Hop length in samples |
| `win_length` | `int` | Window length in samples |

**Returns:** `(mag, phase, real, imag)` tuple where:
- `mag`: Magnitude [B, F, T] or [B, C, F, T]
- `phase`: Phase [B, F, T] or [B, C, F, T]
- `real`: Real component [B, F, T] or [B, C, F, T]
- `imag`: Imaginary component [B, F, T] or [B, C, F, T]

**Features:**
- Supports both single-channel [B, T] and multi-channel [B, C, T] input
- Uses Hann window
- Returns complex-valued STFT coefficients decomposed into components

#### istft()

[audio_zen/acoustics/feature.py:53-91]()

```python
def istft(features, n_fft, hop_length, win_length, length=None, input_type="complex") -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `features` | `torch.Tensor` or `tuple` | Complex tensor or (real, imag) or (mag, phase) |
| `n_fft` | `int` | FFT size |
| `hop_length` | `int` | Hop length in samples |
| `win_length` | `int` | Window length in samples |
| `length` | `int` or `None` | Expected output length |
| `input_type` | `str` | One of: "complex", "real_imag", "mag_phase" |

**Returns:** `torch.Tensor` [B, T] - Reconstructed waveform

**Supported input types:**

| `input_type` | Expected `features` Format |
|--------------|---------------------------|
| `"complex"` | Single complex tensor [B, F, T] |
| `"real_imag"` | Tuple `(real, imag)` |
| `"mag_phase"` | Tuple `(magnitude, phase)` |

### Feature Extraction

#### mag_phase()

[audio_zen/acoustics/feature.py:94-96]()

```python
def mag_phase(complex_tensor) -> tuple[torch.Tensor, torch.Tensor]
```

Extracts magnitude and phase from complex tensor.

#### norm_amplitude()

[audio_zen/acoustics/feature.py:99-103]()

```python
def norm_amplitude(y, scalar=None, eps=1e-6) -> tuple[np.ndarray, float]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `y` | `np.ndarray` | Input audio |
| `scalar` | `float` or `None` | Normalization scalar (defaults to max amplitude) |
| `eps` | `float` | Small value to prevent division by zero |

**Returns:** `(normalized_audio, scalar)` tuple

#### tailor_dB_FS()

[audio_zen/acoustics/feature.py:106-110]()

```python
def tailor_dB_FS(y, target_dB_FS=-25, eps=1e-6) -> tuple[np.ndarray, float, float]
```

Adjusts audio to target dB Full Scale (dB FS) level.

**Returns:** `(scaled_audio, original_rms, scalar)` tuple

#### is_clipped()

[audio_zen/acoustics/feature.py:113-114]()

```python
def is_clipped(y, clipping_threshold=0.999) -> bool
```

Checks if audio contains clipping (amplitude > threshold).

#### load_wav()

[audio_zen/acoustics/feature.py:117-121]()

```python
def load_wav(file, sr=16000) -> np.ndarray
```

Loads WAV file using librosa. Handles both file paths and preloaded audio tuples.

### Augmentation Functions

#### batch_shuffle_frequency()

[audio_zen/acoustics/feature.py:258-306]()

```python
def batch_shuffle_frequency(tensor, indices=None) -> tuple[torch.Tensor, torch.Tensor]
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `tensor` | `torch.Tensor` | Input spectrogram [B, C, F, T] |
| `indices` | `torch.Tensor` or `None` | Shuffle indices (auto-generated if None) |

**Returns:** `(shuffled_tensor, indices)` tuple where:
- `shuffled_tensor`: [B, C, F, T] with frequencies shuffled
- `indices`: [B, C, F, T] shuffle matrix

**Purpose:** Data augmentation by randomly shuffling frequency bins.

**Example:**
```
Input:  [[1, 1], [2, 2], [3, 3], [4, 4]]
Output: [[3, 3], [4, 4], [2, 2], [1, 1]]
```

#### drop_band()

[audio_zen/acoustics/feature.py:309-345]()

Same as `BaseModel.drop_band()` - see above for details.

#### overlap_cat()

[audio_zen/acoustics/feature.py:184-204]()

```python
def overlap_cat(chunk_list, dim=-1) -> torch.Tensor
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `chunk_list` | `list[torch.Tensor]` | List of tensors to concatenate |
| `dim` | `int` | Dimension along which to concatenate |

**Returns:** Concatenated tensor with 50% overlap blending between chunks.

**Behavior:**
- Splits each chunk into first_half and last_half
- Averages overlapping regions: `(prev_last_half + curr_first_half) / 2`
- Used for streaming inference with overlap-add

#### subsample()

[audio_zen/acoustics/feature.py:152-181]()

```python
def subsample(data, sub_sample_length, start_position=-1, return_start_position=False)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `data` | `np.ndarray` | 1D audio array |
| `sub_sample_length` | `int` | Target length |
| `start_position` | `int` | Start index (-1 for random) |
| `return_start_position` | `bool` | Whether to return start position |

**Returns:** 
- If `return_start_position=False`: Subsampled array
- If `return_start_position=True`: `(subsampled_array, start_position)` tuple

**Behavior:**
- If `len(data) > sub_sample_length`: Extract random or specified segment
- If `len(data) < sub_sample_length`: Zero-pad to target length
- If `len(data) == sub_sample_length`: Return as-is

#### aligned_subsample()

[audio_zen/acoustics/feature.py:124-149]()

```python
def aligned_subsample(data_a, data_b, sub_sample_length) -> tuple[np.ndarray, np.ndarray]
```

Extracts aligned fixed-length segments from two arrays (e.g., noisy and clean speech).

**Requirements:** `data_a.shape[-1] == data_b.shape[-1]`

#### activity_detector()

[audio_zen/acoustics/feature.py:207-255]()

```python
def activity_detector(audio, fs=16000, activity_threshold=0.13, target_level=-25, eps=1e-6) -> float
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `audio` | `np.ndarray` | Input audio |
| `fs` | `int` | Sample rate |
| `activity_threshold` | `float` | Energy threshold |
| `target_level` | `float` | Target dB FS level |
| `eps` | `float` | Small constant |

**Returns:** `float` - Percentage of active frames (0.0 to 1.0)

**Purpose:** Determines speech activity ratio using energy-based detection with smoothing.

**Sources:** [audio_zen/acoustics/feature.py:1-365]()

---

## Neural Network Components

### ChannelWiseLayerNorm

[audio_zen/acoustics/feature.py:348-364]()

```python
class ChannelWiseLayerNorm(nn.LayerNorm)
```

Layer normalization applied along the channel dimension.

**Input shape:** [BS, N, K] where:
- BS = batch size
- N = number of channels
- K = feature dimension

**Behavior:** Transposes input to [BS, K, N], applies layer norm, transposes back.

**Usage:**
```python
norm = ChannelWiseLayerNorm(normalized_shape)
output = norm(input)  # input: [BS, N, K]
```

---

## Data Flow: Training API Usage

```mermaid
graph TB
    subgraph "Configuration"
        TOML["TOML Config File<br/>───────────<br/>model.path<br/>model.args<br/>acoustics.n_fft<br/>acoustics.hop_length<br/>trainer.train.epochs"]
    end
    
    subgraph "Initialization"
        InitModel["initialize_module()<br/>model = Model(**args)"]
        InitOptim["torch.optim.Adam(params)"]
        InitLoss["loss_function"]
        InitTrainer["BaseTrainer(<br/>  config=config,<br/>  model=model,<br/>  optimizer=optimizer,<br/>  loss_function=loss_function<br/>)"]
    end
    
    subgraph "Training Loop"
        Train["trainer.train()"]
        TrainEpoch["_train_epoch(epoch)<br/>───────────<br/>1. Load batch<br/>2. STFT: stft(noisy)<br/>3. Normalize<br/>4. Forward: model(input)<br/>5. Loss: loss_fn(pred, target)<br/>6. Backward: scaler.scale(loss).backward()<br/>7. Clip: clip_grad_norm_()<br/>8. Step: optimizer.step()"]
        
        ValEpoch["_validation_epoch(epoch)<br/>───────────<br/>1. Load validation batch<br/>2. STFT: stft(noisy)<br/>3. Forward: model(input)<br/>4. ISTFT: istft(enhanced_complex)<br/>5. Metrics: metrics_visualization()<br/>6. Save best: _save_checkpoint()"]
    end
    
    subgraph "Outputs"
        Checkpoints["Checkpoints<br/>───────────<br/>latest_model.tar<br/>best_model.tar<br/>model_XXXX.pth"]
        
        TensorBoard["TensorBoard Logs<br/>───────────<br/>Loss curves<br/>Metric scores<br/>Audio samples<br/>Spectrograms"]
    end
    
    TOML --> InitModel
    TOML --> InitOptim
    TOML --> InitLoss
    
    InitModel --> InitTrainer
    InitOptim --> InitTrainer
    InitLoss --> InitTrainer
    
    InitTrainer --> Train
    Train --> TrainEpoch
    Train --> ValEpoch
    
    TrainEpoch --> Checkpoints
    ValEpoch --> Checkpoints
    ValEpoch --> TensorBoard
```

**Sources:** [audio_zen/trainer/base_trainer.py:28-427]()

---

## Data Flow: Inference API Usage

```mermaid
graph TB
    subgraph "Initialization"
        Config["Inference Config<br/>───────────<br/>model.path<br/>model.args<br/>acoustics.n_fft<br/>inferencer.type<br/>inferencer.args"]
        
        Checkpoint["Model Checkpoint<br/>───────────<br/>best_model.tar<br/>or<br/>epoch_XXXX.tar"]
        
        InitInfer["BaseInferencer(<br/>  config=config,<br/>  checkpoint_path=path,<br/>  output_dir=output<br/>)"]
    end
    
    subgraph "Loading"
        LoadModel["_load_model()<br/>───────────<br/>1. initialize_module(model)<br/>2. torch.load(checkpoint)<br/>3. strip 'module.' prefix<br/>4. load_state_dict()<br/>5. model.eval()"]
        
        LoadDataset["_load_dataloader()<br/>───────────<br/>DataLoader(<br/>  batch_size=1,<br/>  num_workers=0<br/>)"]
    end
    
    subgraph "Inference Loop"
        Call["inferencer()<br/>───────────<br/>Iterate over dataloader"]
        
        Process["For each noisy audio:<br/>───────────<br/>1. Load: librosa.load()<br/>2. STFT: torch_stft(noisy)<br/>3. Forward: model(noisy_mag)<br/>4. Apply mask: pred_mask * noisy_complex<br/>5. ISTFT: torch_istft(enhanced_complex)<br/>6. Scale: 0.8 * max_amplitude<br/>7. Save: soundfile.write()"]
    end
    
    subgraph "Outputs"
        Enhanced["Enhanced Audio<br/>───────────<br/>enhanced_XXXX/<br/>  file1.wav<br/>  file2.wav<br/>  ..."]
        
        NoisyCopy["Noisy Audio Copy<br/>───────────<br/>noisy/<br/>  file1.wav<br/>  file2.wav<br/>  ..."]
    end
    
    Config --> InitInfer
    Checkpoint --> InitInfer
    
    InitInfer --> LoadModel
    InitInfer --> LoadDataset
    
    LoadModel --> Call
    LoadDataset --> Call
    
    Call --> Process
    Process --> Enhanced
    Process --> NoisyCopy
```

**Sources:** [audio_zen/inferencer/base_inferencer.py:17-202]()

---

## Method Signature Reference Tables

### BaseTrainer Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__init__` | `dist, rank, config, resume, only_validation, model, loss_function, optimizer` | `None` | Initialize trainer |
| `train` | - | `None` | Main training loop |
| `_train_epoch` | `epoch: int` | `None` | **Abstract** - Implement training epoch |
| `_validation_epoch` | `epoch: int` | `float` | **Abstract** - Implement validation epoch |
| `_save_checkpoint` | `epoch: int, is_best_epoch: bool=False` | `None` | Save model checkpoint |
| `_resume_checkpoint` | - | `None` | Resume from latest checkpoint |
| `_preload_model` | `model_path: Path` | `None` | Load pretrained weights |
| `_is_best_epoch` | `score: float, save_max_metric_score: bool=True` | `bool` | Check if current epoch is best |
| `_set_models_to_train_mode` | - | `None` | Set model to training mode |
| `_set_models_to_eval_mode` | - | `None` | Set model to evaluation mode |
| `spec_audio_visualization` | `noisy, enhanced, clean, name, epoch, mark=""` | `None` | Log audio and spectrograms |
| `metrics_visualization` | `noisy_list, clean_list, enhanced_list, metrics_list, epoch, num_workers=10, mark=""` | `float` | Compute and log metrics |
| `_print_networks` | `models: list` | `None` | Print parameter counts |

### BaseInferencer Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `__init__` | `config, checkpoint_path, output_dir` | `None` | Initialize inferencer |
| `__call__` | - | `None` | Run inference loop |
| `_load_model` | `model_config, checkpoint_path, device` | `(nn.Module, int)` | Load model and epoch |
| `_load_dataloader` | `dataset_config` | `DataLoader` | Create dataloader |
| `_unfold` | `input, pad_mode, n_neighbor` | `torch.Tensor` | Unfold along frequency |
| `_unfold_along_time` | `input, context_size` | `torch.Tensor` | Unfold along time |

### BaseModel Utility Methods

| Method | Parameters | Returns | Purpose |
|--------|-----------|---------|---------|
| `freq_unfold` | `input, num_neighbors` | `torch.Tensor` | Create overlapped sub-bands |
| `drop_band` | `input, num_groups=2` | `torch.Tensor` | Reduce sub-band complexity |
| `norm_wrapper` | `norm_type: str` | `callable` | Get normalization function |
| `offline_laplace_norm` | `input` | `torch.Tensor` | Utterance-level mean norm |
| `cumulative_laplace_norm` | `input` | `torch.Tensor` | Online cumulative mean norm |
| `offline_gaussian_norm` | `input` | `torch.Tensor` | Z-score normalization |
| `cumulative_layer_norm` | `input` | `torch.Tensor` | Online z-score norm |
| `forgetting_norm` | `input, sample_length=192` | `torch.Tensor` | Exponential moving avg norm |
| `weight_init` | `m` | `None` | Initialize layer weights |

### Audio Processing Functions

| Function | Parameters | Returns | Purpose |
|----------|-----------|---------|---------|
| `stft` | `y, n_fft, hop_length, win_length` | `(mag, phase, real, imag)` | Short-time Fourier transform |
| `istft` | `features, n_fft, hop_length, win_length, length, input_type` | `torch.Tensor` | Inverse STFT |
| `mag_phase` | `complex_tensor` | `(mag, phase)` | Extract magnitude and phase |
| `norm_amplitude` | `y, scalar, eps` | `(normalized, scalar)` | Normalize amplitude |
| `tailor_dB_FS` | `y, target_dB_FS, eps` | `(scaled, rms, scalar)` | Adjust to target dB FS |
| `is_clipped` | `y, clipping_threshold` | `bool` | Check for clipping |
| `load_wav` | `file, sr` | `np.ndarray` | Load audio file |
| `subsample` | `data, sub_sample_length, start_position, return_start_position` | `np.ndarray` or `tuple` | Extract fixed-length segment |
| `aligned_subsample` | `data_a, data_b, sub_sample_length` | `(array_a, array_b)` | Extract aligned segments |
| `batch_shuffle_frequency` | `tensor, indices` | `(shuffled, indices)` | Shuffle frequency bins |
| `drop_band` | `input, num_groups` | `torch.Tensor` | Group-wise frequency dropout |
| `overlap_cat` | `chunk_list, dim` | `torch.Tensor` | Overlap-add concatenation |
| `activity_detector` | `audio, fs, activity_threshold, target_level, eps` | `float` | Compute speech activity ratio |

**Sources:** [audio_zen/trainer/base_trainer.py:1-427](), [audio_zen/inferencer/base_inferencer.py:1-202](), [audio_zen/model/base_model.py:1-440](), [audio_zen/acoustics/feature.py:1-365]()

---

## Configuration API

### Key Configuration Sections

The following configuration keys are accessed by the core classes:

#### Meta Section
```toml
[meta]
save_dir = "/path/to/experiments"
experiment_name = "fullsubnet_experiment"
use_amp = true  # Automatic Mixed Precision
cudnn_enable = true
preloaded_model_path = ""  # Optional pretrained weights
seed = 0
```

**Accessed by:**
- `BaseTrainer.__init__`: [audio_zen/trainer/base_trainer.py:40-46](), [audio_zen/trainer/base_trainer.py:90-94](), [audio_zen/trainer/base_trainer.py:105-106]()

#### Acoustics Section
```toml
[acoustics]
n_fft = 512
hop_length = 256
win_length = 512
sr = 16000
```

**Accessed by:**
- `BaseTrainer.__init__`: [audio_zen/trainer/base_trainer.py:48-66]()
- `BaseInferencer.__init__`: [audio_zen/inferencer/base_inferencer.py:36-61]()

#### Trainer Section
```toml
[trainer.train]
epochs = 120
save_checkpoint_interval = 10
clip_grad_norm_value = 10

[trainer.validation]
validation_interval = 1
save_max_metric_score = true  # true for STOI, false for loss

[trainer.visualization]
n_samples = 10
num_workers = 40
metrics = ["STOI", "WB_PESQ", "SI_SDR"]
```

**Accessed by:**
- `BaseTrainer.__init__`: [audio_zen/trainer/base_trainer.py:68-86]()

#### Inferencer Section
```toml
[inferencer]
type = "inference_method_name"  # Method name in inferencer class

[inferencer.args]
# Arguments passed to inference method
n_neighbor = 15
```

**Accessed by:**
- `BaseInferencer.__init__`: [audio_zen/inferencer/base_inferencer.py:27]()
- `BaseInferencer.__call__`: [audio_zen/inferencer/base_inferencer.py:165-170]()

**Sources:** [audio_zen/trainer/base_trainer.py:28-137](), [audio_zen/inferencer/base_inferencer.py:17-69]()

---

