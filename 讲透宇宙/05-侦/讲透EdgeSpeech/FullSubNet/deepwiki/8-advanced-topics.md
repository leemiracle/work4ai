<!-- source: DeepWiki mcp.deepwiki.com · repo Audio-WestlakeU/FullSubNet · page 8 Advanced Topics · fetched 2026-11-25 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [audio_zen/inferencer/base_inferencer.py](audio_zen/inferencer/base_inferencer.py)
- [audio_zen/model/base_model.py](audio_zen/model/base_model.py)
- [audio_zen/trainer/base_trainer.py](audio_zen/trainer/base_trainer.py)

</details>



## Purpose and Scope

This document provides guidance for advanced users who want to extend or customize the FullSubNet system. It covers the plugin architecture that enables adding custom models, datasets, trainers, loss functions, and evaluation metrics without modifying core framework code.

Topics covered include:
- Dynamic module loading via `initialize_module()`
- Base class extension patterns
- Configuration-driven architecture
- System extension points

For implementing specific custom components, see:
- [Creating Custom Models](#8.2)
- [Creating Custom Datasets](#8.3)
- [Creating Custom Trainers](#8.4)
- [Extension Points](#8.5)

For basic usage without customization, see [Getting Started](#2).

---

## Plugin Architecture Overview

The FullSubNet system uses a **configuration-driven plugin architecture** that separates component specification (TOML files) from component implementation (Python classes). This design enables researchers to experiment with new architectures, datasets, and training procedures by implementing new components and referencing them in configuration files.

### Dynamic Module Loading System

The core mechanism is the `initialize_module()` function, which dynamically imports and instantiates Python classes specified as string paths in TOML configuration files.

**Workflow: Configuration to Instantiation**

```mermaid
graph LR
    TOML["TOML Configuration<br/>train.toml"]
    Parser["toml.load()"]
    Config["Config Dictionary"]
    InitModule["initialize_module()"]
    Import["importlib.import_module()"]
    GetAttr["getattr()"]
    Instance["Instantiated Object"]
    
    TOML --> Parser
    Parser --> Config
    Config --> InitModule
    InitModule --> Import
    Import --> GetAttr
    GetAttr --> Instance
    
    Config -.->|"'path': 'audio_zen.model.fullsubnet.Model'"| InitModule
    Config -.->|"'args': {...}"| InitModule
```

**Sources:** [audio_zen/utils.py]() (referenced in imports), Diagram 5 from system overview

### TOML Configuration Structure

TOML configuration files use five main sections to specify components:

| Section | Purpose | Contains |
|---------|---------|----------|
| `meta` | Experiment settings | `save_dir`, `experiment_name`, `use_amp`, `preloaded_model_path`, `seed` |
| `acoustics` | Shared STFT parameters | `n_fft`, `hop_length`, `win_length`, `sr` |
| `model` | Model architecture | `path`: Python class path<br/>`args`: initialization arguments |
| `dataset` | Data sources | `path`: Dataset class path<br/>`args`: dataset parameters |
| `trainer` | Training loop | `path`: Trainer class path<br/>`train`: epoch settings<br/>`validation`: validation settings |

**Example Model Configuration:**
```toml
[model]
path = "audio_zen.model.fullsubnet.Model"
[model.args]
num_freqs = 257
sb_num_neighbors = 15
fb_num_neighbors = 0
norm_type = "offline_laplace_norm"
```

**Sources:** [audio_zen/trainer/base_trainer.py:10-119](), Diagram 5

---

## Base Classes and Extension Points

The system provides four main base classes that define extension interfaces:

**Base Class Hierarchy**

```mermaid
graph TB
    subgraph "Model Layer"
        BaseModel["BaseModel<br/>━━━━━━━━━━━━━━━<br/>audio_zen.model.base_model<br/>━━━━━━━━━━━━━━━<br/>Methods:<br/>• freq_unfold()<br/>• drop_band()<br/>• norm_wrapper()<br/>• weight_init()<br/>• offline_laplace_norm()<br/>• cumulative_laplace_norm()"]
        
        FullSubNet["FullSubNet<br/>━━━━━━━━━━━━━━━<br/>audio_zen.model.fullsubnet.Model"]
        FastFullSubNet["Fast FullSubNet<br/>━━━━━━━━━━━━━━━<br/>audio_zen.model.fast_fullsubnet.Model"]
        CustomModel["CustomModel<br/>━━━━━━━━━━━━━━━<br/>your_module.YourModel<br/>━━━━━━━━━━━━━━━<br/>User-defined"]
    end
    
    subgraph "Training Layer"
        BaseTrainer["BaseTrainer<br/>━━━━━━━━━━━━━━━<br/>audio_zen.trainer.base_trainer<br/>━━━━━━━━━━━━━━━<br/>Methods:<br/>• __init__(): Setup DDP, AMP, STFT<br/>• train(): Main training loop<br/>• _save_checkpoint()<br/>• _resume_checkpoint()<br/>• _is_best_epoch()<br/>• spec_audio_visualization()<br/>• metrics_visualization()<br/>━━━━━━━━━━━━━━━<br/>Abstract:<br/>• _train_epoch()<br/>• _validation_epoch()"]
        
        RecipeTrainer["Recipe Trainer<br/>━━━━━━━━━━━━━━━<br/>recipes.dns_interspeech_2020<br/>.fullsubnet.trainer.Trainer<br/>━━━━━━━━━━━━━━━<br/>Implements:<br/>• _train_epoch()<br/>• _validation_epoch()"]
        CustomTrainer["CustomTrainer<br/>━━━━━━━━━━━━━━━<br/>your_module.YourTrainer<br/>━━━━━━━━━━━━━━━<br/>User-defined"]
    end
    
    subgraph "Inference Layer"
        BaseInferencer["BaseInferencer<br/>━━━━━━━━━━━━━━━<br/>audio_zen.inferencer.base_inferencer<br/>━━━━━━━━━━━━━━━<br/>Methods:<br/>• __init__(): Load model, dataset<br/>• __call__(): Dispatch to inference type<br/>• _load_model()<br/>• _load_dataloader()<br/>• _unfold()<br/>• _unfold_along_time()"]
        
        RecipeInferencer["Recipe Inferencer<br/>━━━━━━━━━━━━━━━<br/>Implements specific<br/>inference methods"]
        CustomInferencer["CustomInferencer<br/>━━━━━━━━━━━━━━━<br/>User-defined"]
    end
    
    subgraph "Data Layer"
        BaseDataset["BaseDataset<br/>━━━━━━━━━━━━━━━<br/>torch.utils.data.Dataset<br/>━━━━━━━━━━━━━━━<br/>Abstract:<br/>• __getitem__()<br/>• __len__()"]
        
        DNSDataset["DNS Dataset<br/>━━━━━━━━━━━━━━━<br/>audio_zen.dataset.Dataset"]
        CustomDataset["CustomDataset<br/>━━━━━━━━━━━━━━━<br/>User-defined"]
    end
    
    BaseModel --> FullSubNet
    BaseModel --> FastFullSubNet
    BaseModel --> CustomModel
    
    BaseTrainer --> RecipeTrainer
    BaseTrainer --> CustomTrainer
    
    BaseInferencer --> RecipeInferencer
    BaseInferencer --> CustomInferencer
    
    BaseDataset --> DNSDataset
    BaseDataset --> CustomDataset
```

**Sources:** [audio_zen/model/base_model.py:9-11](), [audio_zen/trainer/base_trainer.py:28-31](), [audio_zen/inferencer/base_inferencer.py:17-26]()

---

## BaseModel Utilities

The `BaseModel` class provides utility methods used across all model variants. These methods are available to custom models that inherit from `BaseModel`.

### Frequency Unfolding

The `freq_unfold()` method creates overlapped sub-band units along the frequency axis, which is central to the sub-band processing paradigm:

```mermaid
graph LR
    Input["Input Spectrogram<br/>[B, C, F, T]<br/>Example: [2, 1, 257, 100]"]
    
    Reshape["Reshape<br/>[B*C, 1, F, T]"]
    
    Pad["Reflect Padding<br/>pad_top = num_neighbors<br/>pad_bottom = num_neighbors"]
    
    Unfold["functional.unfold()<br/>kernel_size = (2*num_neighbors+1, T)"]
    
    ReshapeOut["Reshape & Permute<br/>[B, N, C, F_s, T]"]
    
    Output["Sub-band Units<br/>Example: [2, 257, 1, 31, 100]<br/>N=257 units<br/>F_s=31 frequencies per unit"]
    
    Input --> Reshape
    Reshape --> Pad
    Pad --> Unfold
    Unfold --> ReshapeOut
    ReshapeOut --> Output
    
    NumNeighbors["num_neighbors=15<br/>=> F_s = 2*15+1 = 31"]
    NumNeighbors -.-> Unfold
```

**Implementation:** [audio_zen/model/base_model.py:14-46]()

**Sources:** [audio_zen/model/base_model.py:14-46]()

### Drop Band for Computational Efficiency

The `drop_band()` method reduces computational complexity by processing only a subset of frequencies for each sample in a batch:

| Parameter | Description | Example |
|-----------|-------------|---------|
| `num_groups` | Number of frequency groups | `2` or `3` |
| Input shape | `[B, C, F, T]` | `[60, 1, 257, 200]` |
| Output shape | `[B, C, F//num_groups, T]` | `[60, 1, 128, 200]` |

**Mechanism:** For `num_groups=3`:
- Sample indices `[0, 3, 6, ...]` process frequency indices `[0, 3, 6, ...]`
- Sample indices `[1, 4, 7, ...]` process frequency indices `[1, 4, 7, ...]`
- Sample indices `[2, 5, 8, ...]` process frequency indices `[2, 5, 8, ...]`

**Implementation:** [audio_zen/model/base_model.py:254-292]()

**Sources:** [audio_zen/model/base_model.py:254-292]()

### Normalization Methods

The `norm_wrapper()` method provides a factory for selecting normalization strategies:

| Normalization Type | Description | Suitable For |
|-------------------|-------------|--------------|
| `offline_laplace_norm` | Utterance-level mean normalization | Training with full utterances |
| `cumulative_laplace_norm` | Online mean normalization | Streaming/real-time inference |
| `offline_gaussian_norm` | Utterance-level z-score normalization | Training with full utterances |
| `cumulative_layer_norm` | Online z-score normalization | Streaming/real-time inference |
| `forgetting_norm` | Exponential moving average normalization | Adaptive normalization |

**Usage Pattern:**
```python
# In model __init__
self.norm = self.norm_wrapper(norm_type="offline_laplace_norm")

# In model forward
normed_input = self.norm(input)
```

**Implementation:** [audio_zen/model/base_model.py:356-372]()

**Sources:** [audio_zen/model/base_model.py:204-372]()

---

## BaseTrainer Infrastructure

The `BaseTrainer` class implements distributed training infrastructure, leaving epoch-specific logic to recipe trainers.

### Initialization and Setup

**BaseTrainer Configuration Flow**

```mermaid
graph TB
    Init["BaseTrainer.__init__()"]
    
    DDP["Setup DistributedDataParallel<br/>━━━━━━━━━━━━━━━<br/>self.model = DDP(model.cuda(rank),<br/>device_ids=[rank])"]
    
    AMP["Setup Automatic Mixed Precision<br/>━━━━━━━━━━━━━━━<br/>self.use_amp = config['meta']['use_amp']<br/>self.scaler = GradScaler(enabled=self.use_amp)"]
    
    STFT["Setup STFT Functions<br/>━━━━━━━━━━━━━━━<br/>self.torch_stft = partial(stft, ...)<br/>self.torch_istft = partial(istft, ...)<br/>self.librosa_stft = partial(librosa.stft, ...)<br/>self.librosa_istft = partial(librosa.istft, ...)"]
    
    Dirs["Setup Directories<br/>━━━━━━━━━━━━━━━<br/>self.save_dir<br/>self.checkpoints_dir<br/>self.logs_dir"]
    
    Resume["Resume from Checkpoint?<br/>━━━━━━━━━━━━━━━<br/>_resume_checkpoint()<br/>Load epoch, best_score,<br/>optimizer, scaler, model state"]
    
    TB["Initialize TensorBoard<br/>━━━━━━━━━━━━━━━<br/>self.writer = SummaryWriter(self.logs_dir)<br/>Backup config and source code"]
    
    Init --> DDP
    Init --> AMP
    Init --> STFT
    Init --> Dirs
    Init --> Resume
    Resume --> TB
```

**Sources:** [audio_zen/trainer/base_trainer.py:29-136]()

### Training Loop Architecture

The `train()` method orchestrates the training process:

```mermaid
graph TB
    Start["train() Method"]
    
    EpochLoop["for epoch in range(start_epoch, epochs+1)"]
    
    OnlyVal{"only_validation<br/>flag set?"}
    
    ValOnly["Validation Only Mode<br/>━━━━━━━━━━━━━━━<br/>• _set_models_to_eval_mode()<br/>• _validation_epoch(epoch)<br/>• _save_checkpoint() if best<br/>• Skip training"]
    
    RegularTrain["Regular Training<br/>━━━━━━━━━━━━━━━<br/>• _set_models_to_train_mode()<br/>• _train_epoch(epoch)<br/>[Abstract - must implement]"]
    
    SaveCkpt{"epoch %<br/>save_checkpoint_interval<br/>== 0?"}
    
    SaveRegular["_save_checkpoint(epoch)<br/>Save to checkpoints_dir"]
    
    ValidInterval{"epoch %<br/>validation_interval<br/>== 0?"}
    
    RunVal["Validation<br/>━━━━━━━━━━━━━━━<br/>• _set_models_to_eval_mode()<br/>• _validation_epoch(epoch)<br/>[Abstract - must implement]<br/>• Returns metric_score"]
    
    IsBest{"_is_best_epoch()?<br/>━━━━━━━━━━━━━━━<br/>Compare metric_score<br/>with self.best_score"}
    
    SaveBest["_save_checkpoint(epoch,<br/>is_best_epoch=True)<br/>Save as best_model.tar"]
    
    NextEpoch["Continue to next epoch"]
    
    Start --> EpochLoop
    EpochLoop --> OnlyVal
    
    OnlyVal -->|Yes| ValOnly
    OnlyVal -->|No| RegularTrain
    
    ValOnly --> NextEpoch
    
    RegularTrain --> SaveCkpt
    SaveCkpt -->|Yes| SaveRegular
    SaveCkpt -->|No| ValidInterval
    SaveRegular --> ValidInterval
    
    ValidInterval -->|Yes| RunVal
    ValidInterval -->|No| NextEpoch
    
    RunVal --> IsBest
    IsBest -->|Yes| SaveBest
    IsBest -->|No| NextEpoch
    SaveBest --> NextEpoch
    
    NextEpoch --> EpochLoop
```

**Sources:** [audio_zen/trainer/base_trainer.py:372-421]()

### Checkpoint Management

Three types of checkpoints are saved:

| Checkpoint File | Contains | When Saved | Purpose |
|-----------------|----------|------------|---------|
| `latest_model.tar` | Full state dict (epoch, model, optimizer, scaler, best_score) | Every `save_checkpoint_interval` epochs | Resume interrupted training |
| `model_{epoch}.pth` | Model state dict only | Every `save_checkpoint_interval` epochs | Inference or transfer learning |
| `best_model.tar` | Full state dict | When validation metric improves | Best performing model |

**Implementation:** [audio_zen/trainer/base_trainer.py:194-237]()

**Sources:** [audio_zen/trainer/base_trainer.py:157-237]()

### Visualization and Logging

BaseTrainer provides two visualization methods:

**`spec_audio_visualization()`**: Logs audio samples and spectrograms to TensorBoard
- Audio tracks: noisy, enhanced, clean
- Spectrograms: magnitude spectrograms with statistics (mean, std, max, min)

**Implementation:** [audio_zen/trainer/base_trainer.py:277-314]()

**`metrics_visualization()`**: Computes objective metrics in parallel
- Uses `joblib.Parallel` with `n_jobs` workers
- Computes metrics on noisy and enhanced audio
- Returns combined STOI and transformed PESQ score for best model selection

**Implementation:** [audio_zen/trainer/base_trainer.py:316-370]()

**Sources:** [audio_zen/trainer/base_trainer.py:277-370]()

---

## BaseInferencer Infrastructure

The `BaseInferencer` class handles model deployment for inference on test data.

### Initialization and Model Loading

**Inferencer Initialization Flow**

```mermaid
graph LR
    Init["BaseInferencer.__init__()"]
    
    LoadDS["_load_dataloader()<br/>━━━━━━━━━━━━━━━<br/>initialize_module(dataset_config)<br/>DataLoader(batch_size=1)"]
    
    LoadModel["_load_model()<br/>━━━━━━━━━━━━━━━<br/>1. initialize_module(model_config)<br/>2. Load checkpoint<br/>3. Remove 'module.' prefix<br/>4. model.load_state_dict()<br/>5. model.to(device)<br/>6. model.eval()"]
    
    SetupSTFT["Setup STFT/ISTFT<br/>━━━━━━━━━━━━━━━<br/>self.torch_stft<br/>self.torch_istft<br/>self.librosa_stft<br/>self.librosa_istft"]
    
    SetupDirs["Setup Output Directories<br/>━━━━━━━━━━━━━━━<br/>self.enhanced_dir<br/>self.noisy_dir"]
    
    Init --> LoadDS
    Init --> LoadModel
    Init --> SetupSTFT
    Init --> SetupDirs
```

**Sources:** [audio_zen/inferencer/base_inferencer.py:18-69]()

### Dynamic Inference Dispatch

The `__call__()` method uses dynamic dispatch to select the inference method:

```python
inference_type = self.inference_config["type"]  # e.g., "full_band_crm"
enhanced = getattr(self, inference_type)(noisy, inference_args)
```

This pattern allows recipe-specific inferencers to define multiple inference methods (e.g., `full_band_crm`, `sub_band_crm`) and select via configuration.

**Implementation:** [audio_zen/inferencer/base_inferencer.py:163-176]()

**Sources:** [audio_zen/inferencer/base_inferencer.py:163-196]()

---

## Extension Points

The system provides explicit extension mechanisms for adding custom functionality.

### Registered Metrics

The `REGISTERED_METRICS` dictionary in `audio_zen/metrics/__init__.py` maps metric names to functions:

```python
REGISTERED_METRICS = {
    "SI_SDR": SI_SDR,
    "STOI": STOI,
    "WB_PESQ": WB_PESQ,
    "NB_PESQ": NB_PESQ,
    # Add custom metrics here
    "CUSTOM_METRIC": custom_metric_function,
}
```

Custom metrics must have the signature:
```python
def custom_metric(reference: np.ndarray, estimate: np.ndarray, sr: int = 16000) -> float:
    """
    Args:
        reference: Clean reference signal
        estimate: Enhanced signal
        sr: Sample rate
    
    Returns:
        Metric score (float)
    """
    # Implementation
    return score
```

Registered metrics are automatically available in:
- `BaseTrainer.metrics_visualization()` for validation
- `calculate_metrics.py` for batch evaluation

**Sources:** [audio_zen/trainer/base_trainer.py:316-370](), [audio_zen/metrics/]()

### Custom Normalization

Add custom normalization by extending `BaseModel.norm_wrapper()`:

```python
class CustomModel(BaseModel):
    def norm_wrapper(self, norm_type: str):
        if norm_type == "custom_norm":
            return self.custom_norm
        else:
            return super().norm_wrapper(norm_type)
    
    @staticmethod
    def custom_norm(input):
        """
        Args:
            input: [B, C, F, T]
        
        Returns:
            Normalized input [B, C, F, T]
        """
        # Implementation
        return normalized_input
```

**Reference:** [audio_zen/model/base_model.py:356-372]()

**Sources:** [audio_zen/model/base_model.py:356-372]()

### Custom Loss Functions

Loss functions are specified in TOML configuration and passed to trainers:

```toml
[loss_function]
path = "your_module.custom_loss"
[loss_function.args]
reduction = "mean"
```

Custom loss function signature:
```python
def custom_loss(est_complex, ref_complex, **kwargs):
    """
    Args:
        est_complex: Estimated complex spectrogram [B, 2, F, T] (real, imag)
        ref_complex: Reference complex spectrogram [B, 2, F, T]
        **kwargs: Additional loss-specific arguments
    
    Returns:
        Loss tensor (scalar)
    """
    # Implementation
    return loss
```

**Sources:** Recipe-specific trainer implementations, [audio_zen/loss/]()

---

## Configuration-Driven Workflow

**Complete Extension Workflow**

```mermaid
graph TB
    subgraph "1. Implementation Phase"
        Implement["Implement Custom Component<br/>━━━━━━━━━━━━━━━<br/>your_module/custom_model.py<br/>━━━━━━━━━━━━━━━<br/>class CustomModel(BaseModel):<br/>    def __init__(self, custom_arg1, ...):<br/>        super().__init__()<br/>        # Implementation<br/>    <br/>    def forward(self, input):<br/>        # Implementation<br/>        return output"]
    end
    
    subgraph "2. Configuration Phase"
        ConfigTOML["Create/Modify TOML Config<br/>━━━━━━━━━━━━━━━<br/>config/custom_experiment.toml<br/>━━━━━━━━━━━━━━━<br/>[model]<br/>path = 'your_module.custom_model.CustomModel'<br/>[model.args]<br/>custom_arg1 = value1<br/>custom_arg2 = value2"]
    end
    
    subgraph "3. Execution Phase"
        CLI["Command Line<br/>━━━━━━━━━━━━━━━<br/>python train.py<br/>-C config/custom_experiment.toml"]
        
        LoadConfig["Load TOML<br/>toml.load()"]
        
        InitModule["initialize_module()<br/>━━━━━━━━━━━━━━━<br/>1. import_module('your_module.custom_model')<br/>2. getattr(module, 'CustomModel')<br/>3. CustomModel(**args)"]
        
        Trainer["Trainer receives<br/>instantiated CustomModel"]
        
        Train["Training proceeds<br/>with custom component"]
    end
    
    Implement --> ConfigTOML
    ConfigTOML --> CLI
    CLI --> LoadConfig
    LoadConfig --> InitModule
    InitModule --> Trainer
    Trainer --> Train
```

**Sources:** Overall system architecture, [audio_zen/utils.py]() (initialize_module)

---

## Key Principles for Extension

### 1. Inherit from Base Classes

Always inherit from the appropriate base class to leverage existing infrastructure:

| Component Type | Base Class | Key Methods to Implement |
|---------------|------------|--------------------------|
| Model | `BaseModel` | `__init__()`, `forward()` |
| Trainer | `BaseTrainer` | `_train_epoch()`, `_validation_epoch()` |
| Inferencer | `BaseInferencer` | Inference method (e.g., `full_band_crm()`) |
| Dataset | `torch.utils.data.Dataset` | `__getitem__()`, `__len__()` |

### 2. Follow Configuration Conventions

TOML configuration structure:
```toml
[component_type]
path = "module.path.ClassName"
[component_type.args]
arg1 = value1
arg2 = value2
```

### 3. Maintain Shape Conventions

Follow established tensor shape conventions:
- Audio: `[B, T]` or `[B, C, T]` (batch, [channels], time)
- Spectrogram: `[B, C, F, T]` (batch, channels, frequency, time)
- Complex: `[B, 2, F, T]` (batch, [real/imag], frequency, time)
- Sub-band: `[B, N, C, F_s, T]` (batch, num_subbands, channels, subband_freqs, time)

### 4. Use Provided STFT Functions

Access pre-configured STFT functions from base classes:
- `self.torch_stft` / `self.torch_istft` (PyTorch implementation)
- `self.librosa_stft` / `self.librosa_istft` (librosa implementation)

**Example in Trainer:**
```python
# Already configured with n_fft, hop_length, win_length from config["acoustics"]
noisy_complex = self.torch_stft(noisy_audio)
enhanced_audio = self.torch_istft(enhanced_complex, length=original_length)
```

**Sources:** [audio_zen/trainer/base_trainer.py:48-66](), [audio_zen/inferencer/base_inferencer.py:36-61]()

### 5. Handle Distributed Training

BaseTrainer automatically wraps models in `DistributedDataParallel`. When saving/loading:
```python
# Saving
if isinstance(self.model, torch.nn.parallel.DistributedDataParallel):
    state_dict = self.model.module.state_dict()  # Access underlying model
else:
    state_dict = self.model.state_dict()

# Loading - remove 'module.' prefix
state_dict = {key.replace("module.", ""): value for key, value in state_dict.items()}
```

**Sources:** [audio_zen/trainer/base_trainer.py:182-186](), [audio_zen/inferencer/base_inferencer.py:154-156]()

---

## Summary

The FullSubNet extensibility architecture provides:

1. **Dynamic Loading**: `initialize_module()` enables configuration-driven component selection
2. **Base Classes**: `BaseModel`, `BaseTrainer`, `BaseInferencer` provide reusable infrastructure
3. **Extension Points**: `REGISTERED_METRICS`, `norm_wrapper()`, custom loss functions
4. **Configuration**: TOML files separate specification from implementation
5. **Conventions**: Consistent tensor shapes, STFT interfaces, checkpoint formats

This architecture enables rapid experimentation with new models, training strategies, and evaluation metrics while maintaining a consistent framework for distributed training, checkpointing, visualization, and deployment.

For implementation guides, see child pages [8.1](#8.1) through [8.5](#8.5).

**Sources:** [audio_zen/trainer/base_trainer.py](), [audio_zen/inferencer/base_inferencer.py](), [audio_zen/model/base_model.py](), Diagram 5 from system overview

---

