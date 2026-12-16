<!-- source: DeepWiki mcp.deepwiki.com · repo WeChatCV/Wan-Alpha · page 8 Configuration System · fetched 2026-11-12 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- wan/configs/__init__.py
- wan/configs/shared_config.py
- wan/configs/wan_t2v_14B.py

</details>



**Purpose**: This document describes the configuration system used to define model variants, architectural parameters, and runtime settings for the Wan-Alpha video generation pipeline. The configuration system uses the EasyDict library to provide a flexible, dictionary-based approach to managing different model sizes, modes (text-to-video, image-to-video), and supported resolutions.

**Scope**: This page covers the structure and content of configuration objects, how they are organized in the `wan/configs/` directory, and the role of shared vs. model-specific parameters. For information about how these configurations are used during model loading and inference, see [Model Architecture](#7). For distributed execution settings, see [Distributed Computing](#9).

---

## Configuration Architecture

The configuration system follows a three-tier hierarchy: shared parameters common to all models, model-specific architectural definitions, and resolution/size constraints.

**Configuration Hierarchy**

```mermaid
graph TB
    SharedConfig["wan_shared_cfg<br/>(shared_config.py)<br/>Common parameters"]
    
    T2V_14B["t2v_14B<br/>(wan_t2v_14B.py)<br/>14B text-to-video"]
    T2V_1_3B["t2v_1_3B<br/>(wan_t2v_1_3B.py)<br/>1.3B text-to-video"]
    I2V_14B["i2v_14B<br/>(wan_i2v_14B.py)<br/>14B image-to-video"]
    
    T2I_14B["t2i_14B<br/>Derived from t2v_14B<br/>Text-to-image"]
    FLF2V_14B["flf2v_14B<br/>Derived from i2v_14B<br/>First-last-frame-to-video"]
    
    WAN_CONFIGS["WAN_CONFIGS<br/>Dictionary mapping<br/>variant names to configs"]
    SIZE_CONFIGS["SIZE_CONFIGS<br/>Resolution definitions<br/>480x832, 720x1280, etc."]
    SUPPORTED_SIZES["SUPPORTED_SIZES<br/>Maps variants to<br/>allowed resolutions"]
    
    SharedConfig --> T2V_14B
    SharedConfig --> T2V_1_3B
    SharedConfig --> I2V_14B
    
    T2V_14B -.->|"copy.deepcopy()"| T2I_14B
    I2V_14B -.->|"copy.deepcopy()"| FLF2V_14B
    
    T2V_14B --> WAN_CONFIGS
    T2V_1_3B --> WAN_CONFIGS
    I2V_14B --> WAN_CONFIGS
    T2I_14B --> WAN_CONFIGS
    FLF2V_14B --> WAN_CONFIGS
    
    WAN_CONFIGS --> ConfigSystem["Configuration System<br/>Used by generation scripts"]
    SIZE_CONFIGS --> ConfigSystem
    SUPPORTED_SIZES --> ConfigSystem
```

**Sources**: [wan/configs/__init__.py:1-59](), [wan/configs/shared_config.py:1-20](), [wan/configs/wan_t2v_14B.py:1-30]()

---

## WAN_CONFIGS Dictionary

The `WAN_CONFIGS` dictionary provides the primary interface for accessing model configurations by variant name. Each key maps to an EasyDict configuration object containing all parameters needed to instantiate and run that model variant.

**Available Model Variants**

| Variant Key | Configuration Source | Model Type | Parameter Count | Primary Use Case |
|------------|---------------------|------------|----------------|------------------|
| `t2v-14B` | `t2v_14B` | Text-to-Video | 14 billion | High-quality text-to-video generation |
| `t2v-1.3B` | `t2v_1_3B` | Text-to-Video | 1.3 billion | Lightweight text-to-video |
| `i2v-14B` | `i2v_14B` | Image-to-Video | 14 billion | Animate static images |
| `t2i-14B` | `t2i_14B` (derived) | Text-to-Image | 14 billion | Single frame generation |
| `flf2v-14B` | `flf2v_14B` (derived) | First-Last-Frame-to-Video | 14 billion | Interpolate between keyframes |
| `vace-1.3B` | `t2v_1_3B` (alias) | Video Autoencoder | 1.3 billion | VAE-only operations |
| `vace-14B` | `t2v_14B` (alias) | Video Autoencoder | 14 billion | VAE-only operations |

**Configuration Derivation**: Two configurations are derived programmatically using `copy.deepcopy()`:
- `t2i_14B` inherits from `t2v_14B` (identical architecture, different usage pattern)
- `flf2v_14B` inherits from `i2v_14B` with modified negative prompt: `"镜头切换，" + flf2v_14B.sample_neg_prompt`

**Sources**: [wan/configs/__init__.py:7-28]()

**Configuration Access Pattern**

```mermaid
graph LR
    Script["generate_dora_lightx2v.py<br/>or other scripts"]
    
    Import["from wan.configs import WAN_CONFIGS"]
    Lookup["config = WAN_CONFIGS['t2v-14B']"]
    
    Access1["config.t5_checkpoint<br/>'models_t5_umt5-xxl-enc-bf16.pth'"]
    Access2["config.dim<br/>5120"]
    Access3["config.patch_size<br/>(1, 2, 2)"]
    
    Script --> Import
    Import --> Lookup
    Lookup --> Access1
    Lookup --> Access2
    Lookup --> Access3
```

**Sources**: [wan/configs/__init__.py:20-28]()

---

## Resolution and Size Configuration

The configuration system defines supported resolutions through three related dictionaries that work together to validate and configure spatial dimensions.

### SIZE_CONFIGS

Maps human-readable resolution strings to `(height, width)` tuples. These are the canonical resolution definitions used throughout the codebase.

```python
SIZE_CONFIGS = {
    '720*1280': (720, 1280),   # HD landscape
    '1280*720': (1280, 720),   # HD portrait
    '480*832': (480, 832),     # Standard landscape
    '832*480': (832, 480),     # Standard portrait
    '1024*1024': (1024, 1024), # Square (t2i only)
    '960*960': (960, 960),     # Square (t2i only)
    '624*640': (624, 640),     # Non-standard aspect
    '480*320': (480, 320),     # Low resolution
    '256*144': (256, 144),     # Very low resolution
    '640*624': (640, 624),     # Non-standard aspect
}
```

**Sources**: [wan/configs/__init__.py:30-41]()

### MAX_AREA_CONFIGS

Defines maximum pixel area for resolution validation. Only includes resolutions that require area constraints.

```python
MAX_AREA_CONFIGS = {
    '720*1280': 921600,   # 720 * 1280
    '1280*720': 921600,   # 1280 * 720
    '480*832': 399360,    # 480 * 832
    '832*480': 399360,    # 832 * 480
}
```

**Sources**: [wan/configs/__init__.py:43-48]()

### SUPPORTED_SIZES

Maps each model variant to its allowed resolution set. This enforces which resolutions can be used with which models based on training data and memory requirements.

| Model Variant | Supported Resolutions |
|--------------|----------------------|
| `t2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2v-1.3B` | `480*832`, `832*480` |
| `i2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `flf2v-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |
| `t2i-14B` | All resolutions in `SIZE_CONFIGS` |
| `vace-1.3B` | `480*832`, `832*480` |
| `vace-14B` | `720*1280`, `1280*720`, `480*832`, `832*480` |

**Note**: The `t2i-14B` model supports all resolutions defined in `SIZE_CONFIGS`, including square formats like `1024*1024` and `960*960`, which are not supported by video models.

**Sources**: [wan/configs/__init__.py:50-58]()

---

## Shared Configuration Parameters

The `wan_shared_cfg` EasyDict object defines parameters common to all model variants. Individual model configurations inherit these values and can override them if needed.

**Shared Configuration Structure**

```mermaid
graph TB
    SharedCfg["wan_shared_cfg<br/>(EasyDict)"]
    
    T5Group["T5 Text Encoder"]
    T5Model["t5_model: 'umt5_xxl'"]
    T5Dtype["t5_dtype: torch.bfloat16"]
    TextLen["text_len: 512"]
    
    TransformerGroup["Transformer"]
    ParamDtype["param_dtype: torch.bfloat16"]
    
    InferenceGroup["Inference"]
    Timesteps["num_train_timesteps: 1000"]
    FPS["sample_fps: 16"]
    NegPrompt["sample_neg_prompt: Chinese negative text"]
    
    SharedCfg --> T5Group
    T5Group --> T5Model
    T5Group --> T5Dtype
    T5Group --> TextLen
    
    SharedCfg --> TransformerGroup
    TransformerGroup --> ParamDtype
    
    SharedCfg --> InferenceGroup
    InferenceGroup --> Timesteps
    InferenceGroup --> FPS
    InferenceGroup --> NegPrompt
```

**Sources**: [wan/configs/shared_config.py:5-20]()

### T5 Text Encoder Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `t5_model` | `'umt5_xxl'` | Specifies UMT5-XXL as the text encoder architecture |
| `t5_dtype` | `torch.bfloat16` | Data type for T5 model weights and activations |
| `text_len` | `512` | Maximum token length for text prompts |

The T5 configuration is shared across all variants but individual configs specify checkpoint paths and tokenizers.

### Transformer Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `param_dtype` | `torch.bfloat16` | Data type for DiT transformer parameters |

### Inference Configuration

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `num_train_timesteps` | `1000` | Total diffusion steps used during training |
| `sample_fps` | `16` | Frames per second for generated video output |
| `sample_neg_prompt` | Chinese text | Default negative prompt describing undesired visual qualities |

The negative prompt is a comprehensive Chinese-language string listing quality issues to avoid: oversaturated colors, overexposure, static content, blurry details, subtitles, distorted anatomy, fused fingers, cluttered backgrounds, and JPEG artifacts.

**Sources**: [wan/configs/shared_config.py:8-19]()

---

## Model-Specific Configuration: T2V-14B Example

Each model variant configuration extends the shared config with architecture-specific parameters. The `t2v_14B` configuration demonstrates the pattern used for all variants.

**Configuration Composition**

```mermaid
graph TB
    T2V_14B["t2v_14B = EasyDict()<br/>__name__='Config: Wan T2V 14B'"]
    Update["t2v_14B.update(wan_shared_cfg)<br/>Inherits all shared parameters"]
    
    Checkpoints["Checkpoint Paths"]
    T5Ckpt["t5_checkpoint:<br/>'models_t5_umt5-xxl-enc-bf16.pth'"]
    T5Tok["t5_tokenizer:<br/>'google/umt5-xxl'"]
    VAECkpt["vae_checkpoint:<br/>'Wan2.1_VAE.pth'"]
    VAEStride["vae_stride: (4, 8, 8)"]
    
    Architecture["Transformer Architecture"]
    PatchSize["patch_size: (1, 2, 2)"]
    Dim["dim: 5120"]
    FFNDim["ffn_dim: 13824"]
    FreqDim["freq_dim: 256"]
    NumHeads["num_heads: 40"]
    NumLayers["num_layers: 40"]
    WindowSize["window_size: (-1, -1)"]
    QKNorm["qk_norm: True"]
    CrossAttnNorm["cross_attn_norm: True"]
    Eps["eps: 1e-6"]
    
    T2V_14B --> Update
    Update --> Checkpoints
    Update --> Architecture
    
    Checkpoints --> T5Ckpt
    Checkpoints --> T5Tok
    Checkpoints --> VAECkpt
    Checkpoints --> VAEStride
    
    Architecture --> PatchSize
    Architecture --> Dim
    Architecture --> FFNDim
    Architecture --> FreqDim
    Architecture --> NumHeads
    Architecture --> NumLayers
    Architecture --> WindowSize
    Architecture --> QKNorm
    Architecture --> CrossAttnNorm
    Architecture --> Eps
```

**Sources**: [wan/configs/wan_t2v_14B.py:6-30]()

### Checkpoint Configuration

These parameters define the file paths for pretrained model components:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `t5_checkpoint` | `'models_t5_umt5-xxl-enc-bf16.pth'` | T5 text encoder weights file |
| `t5_tokenizer` | `'google/umt5-xxl'` | HuggingFace tokenizer identifier |
| `vae_checkpoint` | `'Wan2.1_VAE.pth'` | VAE decoder weights file |
| `vae_stride` | `(4, 8, 8)` | Temporal and spatial downsampling factors |

The `vae_stride` tuple `(4, 8, 8)` indicates the VAE downsamples by 4x in the temporal dimension and 8x in both spatial dimensions.

### Transformer Architecture Parameters

These define the DiT (Diffusion Transformer) model structure:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `patch_size` | `(1, 2, 2)` | Patch dimensions (temporal, height, width) |
| `dim` | `5120` | Hidden dimension size (embedding dimension) |
| `ffn_dim` | `13824` | Feed-forward network intermediate dimension |
| `freq_dim` | `256` | Frequency embedding dimension for RoPE |
| `num_heads` | `40` | Number of attention heads |
| `num_layers` | `40` | Number of transformer layers |
| `window_size` | `(-1, -1)` | Attention window size (-1 = global attention) |
| `qk_norm` | `True` | Enable query-key normalization |
| `cross_attn_norm` | `True` | Enable normalization in cross-attention |
| `eps` | `1e-6` | Epsilon for numerical stability in layer norm |

The 14B parameter count comes from: 40 layers × (5120 dim × 40 heads + 13824 FFN dim) = approximately 14 billion parameters.

**Sources**: [wan/configs/wan_t2v_14B.py:11-30]()

---

## Configuration Usage in Code

The configuration system is accessed through dictionary lookup and attribute access patterns enabled by EasyDict.

**Typical Usage Pattern**

```python
from wan.configs import WAN_CONFIGS, SIZE_CONFIGS, SUPPORTED_SIZES

# Step 1: Select model configuration
model_variant = 't2v-14B'
config = WAN_CONFIGS[model_variant]

# Step 2: Access configuration parameters
t5_checkpoint_path = config.t5_checkpoint  # 'models_t5_umt5-xxl-enc-bf16.pth'
hidden_dim = config.dim                    # 5120
num_layers = config.num_layers             # 40

# Step 3: Validate resolution support
resolution = '832*480'
if resolution not in SUPPORTED_SIZES[model_variant]:
    raise ValueError(f"{resolution} not supported for {model_variant}")

# Step 4: Get resolution dimensions
height, width = SIZE_CONFIGS[resolution]   # (832, 480)
```

**Sources**: Usage pattern inferred from [wan/configs/__init__.py:20-58]()

### EasyDict Advantages

The configuration system uses `EasyDict` instead of standard dictionaries for several benefits:

1. **Attribute Access**: `config.dim` instead of `config['dim']` provides cleaner syntax
2. **IDE Autocomplete**: Improves developer experience (though not type-safe)
3. **Nested Updates**: Supports deep merging with `.update()` method
4. **Mutability**: Configurations can be modified at runtime if needed

**Example: Configuration Modification**

```python
from wan.configs import WAN_CONFIGS
import copy

# Create a custom configuration variant
custom_config = copy.deepcopy(WAN_CONFIGS['t2v-14B'])
custom_config.num_layers = 30              # Reduce layers
custom_config.sample_neg_prompt += ', text'  # Extend negative prompt
custom_config.__name__ = 'Config: Custom T2V 14B'
```

**Sources**: Pattern demonstrated in [wan/configs/__init__.py:12-18]()

---

## Configuration Initialization

The configuration module sets a global environment variable on import to prevent tokenizer parallelism issues.

```python
os.environ['TOKENIZERS_PARALLELISM'] = 'false'
```

This is set at [wan/configs/__init__.py:5]() before any configuration imports. The setting prevents deadlocks when using HuggingFace tokenizers in multi-process environments (e.g., with PyTorch's DataLoader or distributed training).

**Sources**: [wan/configs/__init__.py:1-5]()

---

## Configuration Validation

The configuration system provides implicit validation through the `SUPPORTED_SIZES` dictionary. Generation scripts should validate user inputs against this mapping before attempting inference.

**Validation Logic**

```mermaid
graph TD
    UserInput["User specifies:<br/>--model_id 't2v-14B'<br/>--size '832*480'"]
    
    CheckModel{"Model ID in<br/>WAN_CONFIGS?"}
    CheckSize{"Size in<br/>SUPPORTED_SIZES[model_id]?"}
    CheckArea{"Area <= <br/>MAX_AREA_CONFIGS?"}
    
    LoadConfig["Load config =<br/>WAN_CONFIGS[model_id]"]
    ParseSize["height, width =<br/>SIZE_CONFIGS[size]"]
    
    Success["Proceed with<br/>generation"]
    Error1["Error: Unknown<br/>model variant"]
    Error2["Error: Unsupported<br/>resolution for model"]
    Error3["Warning: Large<br/>memory usage"]
    
    UserInput --> CheckModel
    CheckModel -->|No| Error1
    CheckModel -->|Yes| CheckSize
    CheckSize -->|No| Error2
    CheckSize -->|Yes| LoadConfig
    LoadConfig --> ParseSize
    ParseSize --> CheckArea
    CheckArea -->|No| Error3
    CheckArea -->|Yes| Success
    Error3 --> Success
```

**Sources**: Validation pattern inferred from [wan/configs/__init__.py:30-58]()

---

## Summary

The Wan-Alpha configuration system provides a clean, hierarchical approach to managing model variants and their parameters:

- **`WAN_CONFIGS`**: Central registry of all model variants accessible by string key
- **`SIZE_CONFIGS`**: Canonical definitions of supported resolutions
- **`SUPPORTED_SIZES`**: Validation mapping between models and resolutions
- **`wan_shared_cfg`**: Common parameters inherited by all variants
- **Model-specific configs**: Architecture and checkpoint parameters unique to each variant
- **EasyDict**: Enables attribute-based access for cleaner code
- **Configuration inheritance**: Uses `copy.deepcopy()` and `.update()` for config derivation

This system enables easy addition of new model variants, resolution support, or parameter adjustments without modifying generation scripts.

**Sources**: [wan/configs/__init__.py:1-59](), [wan/configs/shared_config.py:1-20](), [wan/configs/wan_t2v_14B.py:1-30]()

---

