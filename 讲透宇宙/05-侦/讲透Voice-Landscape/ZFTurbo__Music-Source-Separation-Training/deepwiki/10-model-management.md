<!-- source: DeepWiki mcp.deepwiki.com · repo ZFTurbo/Music-Source-Separation-Training · page 10 Model Management · fetched 2026-12-09 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [train_ddp.py](train_ddp.py)
- [utils/model_utils.py](utils/model_utils.py)
- [utils/settings.py](utils/settings.py)

</details>



This page documents the model management utilities in the Music Source Separation Training system. These functions handle model instantiation, checkpoint loading/saving, device placement, weight compatibility, and the core inference function `demix()`. The model management layer provides the bridge between configuration files and runnable PyTorch models, ensuring weights can be loaded from various sources and deployed across different hardware configurations.

## Overview

Model management encompasses several key responsibilities:

1. **Model Instantiation**: Creating model instances from configuration files using the factory pattern
2. **Device Management**: Placing models on appropriate computation devices (CPU/GPU) with DataParallel support
3. **Checkpoint Operations**: Loading and saving model weights with tolerance for shape mismatches
4. **Inference Execution**: The `demix()` function that performs chunk-based audio separation
5. **LoRA Integration**: Loading and managing Low-Rank Adaptation weights for fine-tuning

```mermaid
flowchart TB
    Config["YAML Config File"] --> LoadConfig["load_config()"]
    LoadConfig --> GetModel["get_model_from_config()"]
    GetModel --> Model["PyTorch Model"]
    
    Checkpoint["Checkpoint File"] --> LoadStart["load_start_checkpoint()"]
    LoadStart --> LoadCompat["load_not_compatible_weights()"]
    LoadCompat --> Model
    
    Model --> InitDevice["initialize_model_and_device()"]
    InitDevice --> DeviceModel["Model on Device"]
    
    DeviceModel --> Demix["demix()"]
    Audio["Input Audio"] --> Demix
    Demix --> Separated["Separated Sources"]
    
    DeviceModel --> SaveWeights["save_weights()"]
    SaveWeights --> OutputCheckpoint["Output Checkpoint"]
```

Sources: [utils/model_utils.py:18-852](), [utils/settings.py:242-375]()

## Model Instantiation

Model instantiation uses a factory pattern to create model instances from YAML configuration files. The system supports 16+ model architectures through a unified interface.

### Factory Pattern Flow

```mermaid
flowchart LR
    ConfigFile["config.yaml"] --> LoadConfig["load_config()"]
    LoadConfig --> ConfigObj["ConfigDict or OmegaConf"]
    
    ConfigObj --> GetModel["get_model_from_config()"]
    ModelType["model_type parameter"] --> GetModel
    
    GetModel --> Import["Dynamic Import"]
    Import --> Instantiate["Model Instantiation"]
    Instantiate --> ModelInstance["nn.Module"]
    
    GetModel --> ReturnTuple["Return (model, config)"]
```

### load_config Function

The `load_config()` function loads configuration files and returns either an `OmegaConf` object (for HTDemucs) or a `ConfigDict` (for other models).

**Signature:**
```python
def load_config(model_type: str, config_path: str) -> Union[ConfigDict, OmegaConf]
```

**Behavior:**
- For `model_type == 'htdemucs'`: Uses `OmegaConf.load()`
- For other models: Parses YAML and wraps in `ConfigDict`
- Raises `FileNotFoundError` if config file doesn't exist
- Raises `ValueError` if config parsing fails

Sources: [utils/settings.py:242-271]()

### get_model_from_config Function

The `get_model_from_config()` function is the central factory that instantiates models based on configuration. It dynamically imports the appropriate model class and constructs it using parameters from the config.

**Signature:**
```python
def get_model_from_config(model_type: str, config_path: str) -> Tuple[nn.Module, Union[ConfigDict, OmegaConf]]
```

**Supported Model Types:**

| Model Type | Class | Module |
|------------|-------|--------|
| `mdx23c` | `TFC_TDF_net` | `models.mdx23c_tfc_tdf_v3` |
| `htdemucs` | `get_model` | `models.demucs4ht` |
| `segm_models` | `Segm_Models_Net` | `models.segm_models` |
| `torchseg` | `Torchseg_Net` | `models.torchseg_models` |
| `mel_band_roformer` | `MelBandRoformer` | `models.bs_roformer` |
| `mel_band_conformer` | `MelBandConformer` | `models.bs_roformer` |
| `bs_roformer` | `BSRoformer` | `models.bs_roformer` |
| `bs_conformer` | `BSConformer` | `models.bs_roformer` |
| `bs_mamba2` | `BSMamba2Model` | `models.bs_mamba2_code.bs_mamba2` |
| `swin_upernet` | `Swin_UperNet_Model` | `models.upernet_swin_transformers` |
| `bandit` | `MultiMaskMultiSourceBandSplitRNNSimple` | `models.bandit.core.model` |
| `bandit_v2` | `Bandit` | `models.bandit_v2.bandit` |
| `scnet` | `SCNet` | `models.scnet` |
| `scnet_unofficial` | `SCNet` | `models.scnet_unofficial` |
| `scnet_tran` | `SCNet_Tran` | `models.scnet.scnet_tran` |
| `apollo` | `BaseModel.apollo` | `models.look2hear.models` |

Sources: [utils/settings.py:274-375]()

## Device Management

Device management handles placement of models on appropriate hardware (CPU, single GPU, or multi-GPU with DataParallel).

### initialize_model_and_device Function

```mermaid
flowchart TD
    Model["nn.Module"] --> CheckCUDA{"CUDA Available?"}
    DeviceIDs["device_ids List"] --> CheckCUDA
    
    CheckCUDA -->|"No"| CPU["device = 'cpu'<br/>model.to(device)"]
    CheckCUDA -->|"Yes"| CheckMulti{"len(device_ids) > 1?"}
    
    CheckMulti -->|"No"| SingleGPU["device = cuda:device_ids[0]<br/>model.to(device)"]
    CheckMulti -->|"Yes"| MultiGPU["device = cuda:device_ids[0]<br/>DataParallel wrap<br/>model.to(device)"]
    
    CPU --> Return["Return (device, model)"]
    SingleGPU --> Return
    MultiGPU --> Return
```

**Signature:**
```python
def initialize_model_and_device(
    model: torch.nn.Module, 
    device_ids: List[int]
) -> Tuple[Union[torch.device, str], torch.nn.Module]
```

**Behavior:**
- If CUDA unavailable: Places model on CPU, prints warning
- If single GPU: Places model on specified device
- If multiple GPUs: Wraps model with `nn.DataParallel` for data-parallel execution
- Returns tuple of (device, model)

Sources: [utils/model_utils.py:171-203]()

## Checkpoint Loading

Checkpoint loading supports both strict and tolerant modes, handling weight compatibility issues when loading from different model versions or architectures.

### load_start_checkpoint Function

The primary entry point for loading checkpoints, with different behavior for training vs inference modes.

```mermaid
flowchart TD
    Args["args.start_check_point"] --> CheckType{"type_ parameter"}
    OldModel["old_model dict"] --> CheckType
    
    CheckType -->|"'train'"| CheckCompat{"args.load_only_<br/>compatible_weights?"}
    CheckCompat -->|"False"| Tolerant["load_not_compatible_weights()<br/>Best-effort matching"]
    CheckCompat -->|"True"| Strict1["torch.load()<br/>model.load_state_dict()"]
    
    CheckType -->|"'valid' or 'inference'"| LoadFile["torch.load(checkpoint)"]
    LoadFile --> CheckKeys{"Checkpoint<br/>structure?"}
    
    CheckKeys -->|"'state' key"| ExtractState["old_model = old_model['state']"]
    CheckKeys -->|"'state_dict' key"| ExtractSD["old_model = old_model['state_dict']"]
    CheckKeys -->|"'model_state_dict' key"| ExtractMSD["old_model = old_model['model_state_dict']"]
    CheckKeys -->|"Direct weights"| UseDirectly["Use old_model as-is"]
    
    ExtractState --> LoadStrict["model.load_state_dict(old_model)"]
    ExtractSD --> LoadStrict
    ExtractMSD --> LoadStrict
    UseDirectly --> LoadStrict
    
    Tolerant --> CheckLoRA{"LoRA checkpoint<br/>provided?"}
    Strict1 --> CheckLoRA
    LoadStrict --> CheckLoRA
    
    CheckLoRA -->|"Yes"| LoadLoRA["load_lora_weights()"]
    CheckLoRA -->|"No"| Done["Complete"]
    LoadLoRA --> Done
```

**Signature:**
```python
def load_start_checkpoint(
    args: argparse.Namespace,
    model: torch.nn.Module,
    old_model: dict,
    type_: str = 'train'
) -> None
```

**Parameters:**
- `args`: Contains `start_check_point`, `model_type`, `lora_checkpoint_loralib`, `load_only_compatible_weights`
- `model`: Target model to receive weights
- `old_model`: Pre-loaded checkpoint dictionary (for training mode)
- `type_`: Loading mode - `'train'` uses tolerant loading, others use strict loading

Sources: [utils/model_utils.py:551-608]()

### load_not_compatible_weights Function

Performs best-effort weight loading, handling shape mismatches through padding or cropping.

```mermaid
flowchart TD
    NewModel["model.state_dict()"] --> ExtractOld["Extract weights from<br/>checkpoint dict"]
    OldModel["old_model checkpoint"] --> ExtractOld
    
    ExtractOld --> Loop["For each parameter<br/>in new_model"]
    
    Loop --> CheckExist{"Parameter name<br/>in old_model?"}
    CheckExist -->|"No"| Skip["Skip (keep random init)"]
    CheckExist -->|"Yes"| CheckShape{"Shapes match?"}
    
    CheckShape -->|"Yes"| DirectCopy["new_model[el] = old_model[el]"]
    CheckShape -->|"No"| CheckNdim{"Same number<br/>of dimensions?"}
    
    CheckNdim -->|"No"| Skip
    CheckNdim -->|"Yes"| PadCrop["Create zero-padded buffer<br/>Copy old weights<br/>Extract new shape region"]
    
    DirectCopy --> Continue["Continue loop"]
    PadCrop --> Continue
    Skip --> Continue
    
    Continue --> MoreParams{"More<br/>parameters?"}
    MoreParams -->|"Yes"| Loop
    MoreParams -->|"No"| LoadState["model.load_state_dict(new_model)"]
```

**Signature:**
```python
def load_not_compatible_weights(
    model: torch.nn.Module, 
    old_model: dict, 
    verbose: bool = False
) -> None
```

**Weight Extraction Keys:**
The function checks for weights in the following order:
1. `old_model['state']` (HTDemucs checkpoints)
2. `old_model['state_dict']` (Apollo checkpoints)
3. `old_model['model_state_dict']` (Full training checkpoints)
4. Direct dictionary (standard state dicts)

**Shape Compatibility Logic:**
- Exact match: Direct copy
- Same ndim, different shape: Zero-pad to max dimensions, then crop to target shape
- Different ndim: Skip (incompatible)

Sources: [utils/model_utils.py:436-504]()

## Checkpoint Saving

Checkpoint saving preserves model state, optimizer/scheduler states, and training metadata for resumption or deployment.

### save_weights Function

Saves a complete training checkpoint including model weights, optimizer state, scheduler state, epoch number, and metrics.

```mermaid
flowchart TD
    Inputs["Model, Optimizer,<br/>Scheduler, Epoch,<br/>Metrics"] --> CheckLoRA{"LoRA Training?"}
    
    CheckLoRA -->|"peft"| SavePeft["model.save_pretrained()<br/>Separate LoRA adapter"]
    CheckLoRA -->|"loralib"| SaveLoraLib["lora.lora_state_dict()<br/>LoRA weights only"]
    CheckLoRA -->|"No"| CheckDDP{"DDP Mode?"}
    
    CheckDDP -->|"Yes"| SaveDDP["checkpoint['model_state_dict']<br/>= model.module.state_dict()"]
    CheckDDP -->|"No"| CheckDP{"DataParallel?"}
    
    CheckDP -->|"Yes"| SaveDP["checkpoint['model_state_dict']<br/>= model.module.state_dict()"]
    CheckDP -->|"No"| SaveStd["checkpoint['model_state_dict']<br/>= model.state_dict()"]
    
    SavePeft --> BuildDict["Build checkpoint dict"]
    SaveLoraLib --> BuildDict
    SaveDDP --> BuildDict
    SaveDP --> BuildDict
    SaveStd --> BuildDict
    
    BuildDict --> AddMeta["Add metadata:<br/>epoch, optimizer, scheduler,<br/>best_metric, all_metrics"]
    AddMeta --> CheckRank{"DDP Rank 0<br/>or Non-DDP?"}
    
    CheckRank -->|"Yes"| SaveFile["torch.save(checkpoint, path)"]
    CheckRank -->|"No"| Skip["Skip (only rank 0 saves)"]
```

**Signature:**
```python
def save_weights(
    store_path: str,
    model: nn.Module,
    device_ids: List[int],
    optimizer: torch.optim.Optimizer,
    epoch: int,
    all_time_all_metrics: dict,
    all_losses: dict,
    best_metric: float,
    args: argparse.Namespace,
    scheduler: Optional[torch.optim.lr_scheduler.ReduceLROnPlateau] = None
) -> None
```

**Checkpoint Structure:**
```python
{
    "epoch": int,
    "optimizer_name": str,
    "optimizer_state_dict": dict,
    "scheduler_state_dict": dict or None,
    "best_metric": float,
    "all_metrics": dict,
    "all_losses": dict,
    "model_state_dict": dict  # or saved separately for LoRA
}
```

Sources: [utils/model_utils.py:739-802]()

### save_last_weights Function

Convenience wrapper for saving the most recent checkpoint with a standardized filename.

**Signature:**
```python
def save_last_weights(
    args: argparse.Namespace,
    model: nn.Module,
    device_ids: List[int],
    optimizer: torch.optim.Optimizer,
    epoch: int,
    all_time_all_metrics: dict,
    all_losses: dict,
    best_metric: float,
    scheduler: Optional[torch.optim.lr_scheduler.ReduceLROnPlateau] = None,
) -> None
```

**Behavior:**
- Constructs filename: `{args.results_path}/last_{args.model_type}.ckpt`
- Delegates to `save_weights()` with this path
- Always represents the latest training state

Sources: [utils/model_utils.py:805-852]()

## The demix Function

The `demix()` function is the core inference routine that performs audio source separation using chunk-based processing with overlapping windows.

### Inference Pipeline Flow

```mermaid
flowchart TD
    Input["Input Audio Tensor<br/>(channels, time)"] --> CheckMode{"model_type?"}
    Config["config: ConfigDict"] --> CheckMode
    
    CheckMode -->|"'htdemucs'"| DemucsMode["mode = 'demucs'<br/>chunk_size from config.training"]
    CheckMode -->|"Other"| GenericMode["mode = 'generic'<br/>chunk_size from config.inference"]
    
    DemucsMode --> InitBuffers["Initialize result and counter tensors"]
    GenericMode --> AddPadding["Pad audio with border reflection"]
    AddPadding --> InitBuffers
    
    InitBuffers --> ChunkLoop["Chunk processing loop"]
    
    ChunkLoop --> ExtractChunk["Extract chunk_size samples<br/>with step = chunk_size // num_overlap"]
    ExtractChunk --> PadChunk["Pad chunk if needed"]
    PadChunk --> BatchCollect["Collect into batch"]
    
    BatchCollect --> CheckBatch{"Batch full or<br/>end of audio?"}
    CheckBatch -->|"No"| ChunkLoop
    CheckBatch -->|"Yes"| ModelForward["model(batch)<br/>with autocast(AMP)"]
    
    ModelForward --> ApplyWindow{"mode == 'generic'?"}
    ApplyWindow -->|"Yes"| WindowMul["Multiply by windowing_array<br/>for fade-in/fade-out"]
    ApplyWindow -->|"No"| Accumulate["Accumulate results"]
    WindowMul --> Accumulate
    
    Accumulate --> UpdateProgress["Update progress bar"]
    UpdateProgress --> MoreChunks{"More chunks?"}
    MoreChunks -->|"Yes"| ChunkLoop
    MoreChunks -->|"No"| Divide["result / counter<br/>Handle NaN values"]
    
    Divide --> RemovePadding{"mode == 'generic'<br/>and padded?"}
    RemovePadding -->|"Yes"| CropBorder["Remove border padding"]
    RemovePadding -->|"No"| BuildDict["Build instrument dict"]
    CropBorder --> BuildDict
    
    BuildDict --> Return["Return Dict[str, np.ndarray]"]
```

**Signature:**
```python
def demix(
    config: ConfigDict,
    model: torch.nn.Module,
    mix: torch.Tensor,
    device: torch.device,
    model_type: str,
    pbar: bool = False
) -> Union[Dict[str, np.ndarray], np.ndarray]
```

**Key Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `config` | `ConfigDict` | Configuration with `audio`, `training`, and `inference` sections |
| `model` | `nn.Module` | Trained separation model in eval mode |
| `mix` | `Tensor` | Input audio of shape `(channels, samples)` |
| `device` | `torch.device` | Computation device (CPU or CUDA) |
| `model_type` | `str` | Model type identifier (affects processing mode) |
| `pbar` | `bool` | Whether to display progress bar |

**Processing Modes:**

1. **Demucs Mode** (`model_type == 'htdemucs'`):
   - Uses `config.training.segment` for chunk size
   - Simpler accumulation without windowing
   - Returns single array if only one instrument

2. **Generic Mode** (all other models):
   - Uses `config.inference.chunk_size`
   - Applies reflection padding at audio boundaries
   - Uses windowing with fade-in/fade-out to reduce artifacts
   - Returns dictionary mapping instrument names to waveforms

**Windowing Strategy:**

```python
fade_size = chunk_size // 10
window = _getWindowingArray(chunk_size, fade_size)
# First chunk: no fade-in
if i - step == 0:
    window[:fade_size] = 1
# Last chunk: no fade-out
elif i >= mix.shape[1]:
    window[-fade_size:] = 1
```

**Batch Processing:**
- Collects chunks up to `config.inference.batch_size`
- Processes batches through model simultaneously
- Enables GPU utilization optimization

**Overlap-Add Reconstruction:**
- `num_overlap` controls chunk overlap (typically 2-4)
- Counter tensor tracks how many times each sample is predicted
- Final result: `result / counter` (weighted average)

Sources: [utils/model_utils.py:18-168](), [utils/model_utils.py:379-411]()

## LoRA Integration

The system supports Low-Rank Adaptation (LoRA) for parameter-efficient fine-tuning using both `loralib` and `peft` implementations.

### LoRA Loading Functions

```mermaid
flowchart TD
    Args["args.train_lora_*"] --> GetLora["get_lora()"]
    Model["Base Model"] --> GetLora
    
    GetLora --> CheckLibrary{"Which LoRA<br/>implementation?"}
    
    CheckLibrary -->|"loralib"| BindLora["bind_lora_to_model()"]
    BindLora --> ReplaceLinear["Replace nn.Linear with<br/>lora.Linear layers"]
    ReplaceLinear --> MarkTrainable["lora.mark_only_lora_as_trainable()"]
    MarkTrainable --> CheckLoraCP1{"lora_checkpoint<br/>provided?"}
    CheckLoraCP1 -->|"Yes"| LoadLoraLib["load_lora_weights()"]
    CheckLoraCP1 -->|"No"| Return["Return model"]
    LoadLoraLib --> Return
    
    CheckLibrary -->|"peft"| CheckPeftCP{"lora_checkpoint<br/>provided?"}
    CheckPeftCP -->|"Yes"| LoadPeft["PeftModel.from_pretrained()"]
    CheckPeftCP -->|"No"| CreatePeft["get_peft_model()"]
    
    LoadPeft --> MarkPeftTrain["Mark LoRA params trainable"]
    CreatePeft --> MarkPeftTrain
    MarkPeftTrain --> Return
```

**get_lora Function:**
```python
def get_lora(
    args: argparse.Namespace, 
    config: ConfigDict, 
    model: nn.Module
) -> nn.Module
```

Determines which LoRA implementation to use based on `args.train_lora_loralib` or `args.train_lora_peft`, applies it to the model, and loads checkpoints if provided.

Sources: [utils/model_utils.py:531-548]()

**bind_lora_to_model Function:**
```python
def bind_lora_to_model(
    config: Dict[str, Any], 
    model: nn.Module
) -> nn.Module
```

Replaces `nn.Linear` layers with `lora.Linear` layers using parameters from `config['lora']`. The function:
1. Iterates through all modules in the model
2. Identifies `nn.Linear` layers
3. Replaces them with `lora.Linear` equivalently
4. Preserves original weights
5. Prints count of replaced layers

**Configuration Example:**
```yaml
lora:
  r: 8  # Rank of LoRA decomposition
  lora_alpha: 16
  lora_dropout: 0.1
```

Sources: [utils/model_utils.py:610-667]()

**load_lora_weights Function:**
```python
def load_lora_weights(
    model: torch.nn.Module, 
    lora_path: str, 
    device: str = 'cpu'
) -> None
```

Loads LoRA adapter weights from a checkpoint file using `strict=False` to only update LoRA parameters.

Sources: [utils/model_utils.py:507-528]()

## Additional Utilities

### Model Information Logging

The `log_model_info()` function provides comprehensive model introspection for debugging and documentation.

**Signature:**
```python
def log_model_info(model: torch.nn.Module, results_path: str = None) -> None
```

**Information Collected:**
- Total parameter count and trainable parameter count
- Memory footprint (parameters + buffers in MB)
- Per-layer parameter counts for all leaf modules
- Model class name and module path
- Timestamp of logging

**Output Format:**
Saves to `{results_path}/model_info.json` with structure:
```json
{
  "timestamp": "2024-01-01T12:00:00",
  "model_class": "MelBandRoformer",
  "model_module": "models.bs_roformer",
  "parameters": {
    "total": 50000000,
    "trainable": 50000000,
    "total_millions": 50.0,
    "trainable_millions": 50.0
  },
  "memory": {
    "parameters_mb": 200.0,
    "buffers_mb": 10.0,
    "total_mb": 210.0
  },
  "layers": [...]
}
```

Sources: [utils/model_utils.py:670-737]()

### Test-Time Augmentation

The `apply_tta()` function improves separation quality by processing augmented versions of the input and averaging results.

**Signature:**
```python
def apply_tta(
    config: ConfigDict,
    model: torch.nn.Module,
    mix: torch.Tensor,
    waveforms_orig: Union[dict[str, np.ndarray], np.ndarray],
    device: torch.device,
    model_type: str
) -> Union[dict[str, np.ndarray], np.ndarray]
```

**Augmentations Applied:**
1. **Channel Reversal**: Process `mix[::-1]`, reverse output channels
2. **Polarity Inversion**: Process `-1.0 * mix`, negate output

**Combination:**
```python
final_output = (original + channel_reversed + polarity_inverted) / 3
```

This typically improves SDR by 0.1-0.3 dB at the cost of 3x inference time.

Sources: [utils/model_utils.py:332-376]()

### Batch Normalization

The `normalize_batch()` function applies mean-variance normalization consistently across paired tensors.

**Signature:**
```python
def normalize_batch(
    x: torch.Tensor, 
    y: torch.Tensor
) -> Tuple[torch.Tensor, torch.Tensor]
```

**Behavior:**
- Computes mean and std from `x`
- Applies `(tensor - mean) / std` to both `x` and `y`
- Returns normalized tensors
- Used when models require standardized inputs

Sources: [utils/model_utils.py:308-329]()

## Common Usage Patterns

### Preparing a Dataset for Training

1. Start with raw audio files
2. Use `moises_to_musdb.py` to convert to MUSDB18 format
3. Optionally use `trim.py` to create shorter versions for testing

### Testing a Trained Model

1. Train model using the main training pipeline
2. Use `valid_to_inference.py` to prepare validation mixtures for inference
3. Run inference on the prepared files
4. Alternatively, use `stream.py` for real-time testing with microphone input

### Demo Applications

The `stream.py` script can be used to create demo applications that showcase model capabilities:

- Live vocal isolation from music
- Real-time instrument separation for educational purposes
- Interactive audio manipulation tools

## Summary

The utility scripts extend the core functionality of the Music Source Separation Training system with tools for dataset preparation, format conversion, and real-time processing. They provide researchers and practitioners with additional capabilities for working with audio data and models, facilitating both the development and deployment phases of music source separation projects.

---

