<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 2 Observation Processing · fetched 2026-11-13 -->

# Observation Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robomimic/models/base_nets.py](robomimic/models/base_nets.py)
- [robomimic/models/obs_core.py](robomimic/models/obs_core.py)
- [robomimic/utils/obs_utils.py](robomimic/utils/obs_utils.py)

</details>



The observation processing system is the core component in robomimic for handling multi-modal sensor data. It transforms raw observations (images, depth maps, proprioceptive data, scans) into neural network inputs through a registry-based architecture that automatically routes different observation types through appropriate processing pipelines.

## Overview

The system uses a global registry architecture where observation modalities, encoder cores, randomizers, and backbone networks self-register via Python metaclass hooks. This enables configuration-driven observation processing without manual class registration.

**Core Processing Pipeline**

```mermaid
flowchart LR
    A["Raw Observations<br/>(HDF5/Environment)"] --> B["process_obs_dict()"]
    B --> C["Modality Processing<br/>ImageModality, DepthModality, etc."]
    C --> D["Randomizer<br/>CropRandomizer, ColorRandomizer"]
    D --> E["EncoderCore<br/>VisualCore, ScanCore"]
    E --> F["Feature Vector"]
    F --> G["Policy/Value Networks"]
```

**Key Components**

| Component | Purpose | Examples |
|-----------|---------|----------|
| Global Registries | Track available components via `__init_subclass__` hooks | `OBS_MODALITY_CLASSES`, `OBS_ENCODER_CORES`, `OBS_RANDOMIZERS`, `OBS_ENCODER_BACKBONES` |
| Modality Classes | Define type-specific preprocessing | `ImageModality`, `DepthModality`, `ScanModality`, `LowDimModality` |
| Encoder Cores | Combine backbone + pooling for feature extraction | `VisualCore`, `ScanCore` |
| Randomizers | Apply data augmentation during training | `CropRandomizer`, `ColorRandomizer`, `GaussianNoiseRandomizer` |
| Backbone Networks | CNN/Conv1D architectures for encoding | `ResNet18Conv`, `R3MConv`, `MVPConv`, `Conv1dBase` |

Sources: [robomimic/utils/obs_utils.py:1-66](), [robomimic/models/obs_core.py:1-53](), [robomimic/models/base_nets.py:461-480]()

## Global Registry System

The observation system uses global dictionaries populated via `__init_subclass__` metaclass hooks. When a class inheriting from `Modality`, `EncoderCore`, `ConvBase`, or `Randomizer` is defined, it automatically registers itself.

**Global Registry Variables**

```mermaid
graph TB
    subgraph "Global State in obs_utils.py"
        A["OBS_MODALITY_CLASSES<br/>{name: class}"]
        B["OBS_ENCODER_CORES<br/>{name: class}"]
        C["OBS_RANDOMIZERS<br/>{name: class}"]
        D["OBS_ENCODER_BACKBONES<br/>{name: class}"]
        E["OBS_KEYS_TO_MODALITIES<br/>{key: modality}"]
        F["OBS_MODALITIES_TO_KEYS<br/>{modality: [keys]}"]
    end
    
    G["Modality.__init_subclass__"] -.->|registers| A
    H["EncoderCore.__init_subclass__"] -.->|registers| B
    I["Randomizer.__init_subclass__"] -.->|registers| C
    J["ConvBase.__init_subclass__"] -.->|registers| D
    K["initialize_obs_utils_with_obs_specs"] -->|populates| E
    K -->|populates| F
```

**Registration Functions**

| Function | Purpose | Called By |
|----------|---------|-----------|
| `register_obs_key(cls)` | Register modality class | `Modality.__init_subclass__` |
| `register_encoder_core(cls)` | Register encoder core | `EncoderCore.__init_subclass__` |
| `register_randomizer(cls)` | Register randomizer | `Randomizer.__init_subclass__` |
| `register_encoder_backbone(cls)` | Register backbone network | `ConvBase.__init_subclass__` |

Sources: [robomimic/utils/obs_utils.py:34-66](), [robomimic/models/obs_core.py:41-53](), [robomimic/models/obs_core.py:379-391](), [robomimic/models/base_nets.py:468-480]()

## Observation Modality System

Modalities define how raw observations are processed. Each modality class implements `_default_obs_processor` and `_default_obs_unprocessor` methods.

**Modality Class Hierarchy**

```mermaid
classDiagram
    class Modality {
        +name: str
        +_custom_obs_processor
        +_custom_obs_unprocessor
        +__init_subclass__()
        +process_obs(obs)
        +unprocess_obs(obs)
        +_default_obs_processor(obs)*
        +_default_obs_unprocessor(obs)*
    }
    
    Modality <|-- ImageModality
    Modality <|-- DepthModality
    Modality <|-- ScanModality
    Modality <|-- LowDimModality
    
    ImageModality : +name = "rgb"
    ImageModality : +_default_obs_processor()
    DepthModality : +name = "depth"
    ScanModality : +name = "scan"
    LowDimModality : +name = "low_dim"
```

Sources: [robomimic/utils/obs_utils.py:744-878]()

### Initialization Flow

The system must be initialized before training via `initialize_obs_utils_with_config()`, which populates the global registry mappings.

**Initialization Process**

```mermaid
flowchart TD
    A["config = BaseConfig"] --> B["initialize_obs_utils_with_config(config)"]
    
    B --> C["Extract obs_modality_specs<br/>from config.observation.modalities"]
    
    C --> D["initialize_obs_utils_with_obs_specs(specs)"]
    
    D --> E["Build OBS_KEYS_TO_MODALITIES<br/>ObservationKeyToModalityDict"]
    D --> F["Build OBS_MODALITIES_TO_KEYS<br/>dict"]
    
    E -.->|Example| G["'agentview_image' → 'rgb'"]
    E -.->|Example| H["'robot0_eef_pos' → 'low_dim'"]
    F -.->|Example| I["'rgb' → ['agentview_image', ...]"]
    F -.->|Example| J["'low_dim' → ['robot0_eef_pos', ...]"]
    
    B --> K["initialize_default_obs_encoder<br/>(config.observation.encoder)"]
    K --> L["Set DEFAULT_ENCODER_KWARGS"]
```

**Key Functions**

- `initialize_obs_utils_with_config(config)`: Main entry point called by training scripts
- `initialize_obs_utils_with_obs_specs(obs_modality_specs)`: Builds key-to-modality mappings
- `initialize_default_obs_encoder(obs_encoder_config)`: Sets default encoder parameters

Sources: [robomimic/utils/obs_utils.py:224-250](), [robomimic/utils/obs_utils.py:133-209](), [robomimic/utils/obs_utils.py:211-221]()

### Built-in Modality Processors

Each modality implements specific preprocessing via `_default_obs_processor`.

| Modality Class | `name` | Input Shape | Processing | Output Shape |
|----------------|--------|-------------|------------|--------------|
| `ImageModality` | `"rgb"` | `(H, W, 3)` uint8 | Normalize [0,255]→[0,1], swap HWC→CHW via `batch_image_hwc_to_chw()` | `(3, H, W)` float |
| `DepthModality` | `"depth"` | `(H, W, 1)` | Normalize [0,1]→[0,1], swap HWC→CHW | `(1, H, W)` float |
| `ScanModality` | `"scan"` | `(L, C)` | Swap LC→CL via modified `batch_image_hwc_to_chw()` | `(C, L)` |
| `LowDimModality` | `"low_dim"` | `(D,)` | Identity (no-op) | `(D,)` |

**Processing Functions**

- `process_obs(obs, obs_modality=None, obs_key=None)`: Process single observation
- `process_obs_dict(obs_dict)`: Process dictionary of observations
- `unprocess_obs(obs, obs_modality=None, obs_key=None)`: Reverse processing
- `unprocess_obs_dict(obs_dict)`: Reverse processing for dictionary

Sources: [robomimic/utils/obs_utils.py:902-937](), [robomimic/utils/obs_utils.py:939-973](), [robomimic/utils/obs_utils.py:976-1012](), [robomimic/utils/obs_utils.py:1015-1027](), [robomimic/utils/obs_utils.py:324-359](), [robomimic/utils/obs_utils.py:347-359]()

## Encoder Cores

Encoder cores combine backbone networks with optional pooling to extract features from observations. They are registered in `OBS_ENCODER_CORES` via `__init_subclass__`.

### VisualCore

`VisualCore` processes visual observations (RGB, depth) by chaining backbone→pooling→flatten→projection.

**VisualCore Architecture**

```mermaid
flowchart LR
    A["Input<br/>(C, H, W)"] --> B["Backbone<br/>ResNet18Conv, R3MConv, etc."]
    B --> C["Output<br/>(C', H', W')"]
    C --> D["Pool<br/>SpatialSoftmax, SpatialMeanPool"]
    D --> E["Pooled<br/>(C'', H'', W'')"]
    E --> F["Flatten<br/>(optional)"]
    F --> G["Linear<br/>(optional)"]
    G --> H["Feature Vector<br/>(feature_dimension,)"]
```

**Constructor Parameters**

- `input_shape`: Tuple `(C, H, W)` 
- `backbone_class`: String name like `"ResNet18Conv"`, looked up in `OBS_ENCODER_BACKBONES`
- `pool_class`: String name like `"SpatialSoftmax"`, evaluated via `eval()`
- `backbone_kwargs`: Dict passed to backbone constructor
- `pool_kwargs`: Dict passed to pooling constructor
- `flatten`: Boolean, whether to flatten output
- `feature_dimension`: Int, if specified adds linear projection

Sources: [robomimic/models/obs_core.py:61-187]()

### ScanCore

`ScanCore` processes 1D scan data (e.g., lidar) using `Conv1dBase` backbone.

**ScanCore Architecture**

```mermaid
flowchart LR
    A["Input<br/>(C, L)"] --> B["Conv1dBase<br/>Sequential Conv1D layers"]
    B --> C["Output<br/>(C', L')"]
    C --> D["Unsqueeze<br/>→ (C', L', 1)"]
    D --> E["Pool<br/>(optional)"]
    E --> F["Flatten<br/>(optional)"]
    F --> G["Linear<br/>(optional)"]
    G --> H["Feature Vector"]
```

**Constructor Parameters**

- `input_shape`: Tuple `(C, L)` where C=channels, L=length
- `conv_kwargs`: Dict with lists for `out_channels`, `kernel_size`, `stride`
- `conv_activation`: String like `"relu"` or `None`
- `pool_class`: String name of pooling layer
- `pool_kwargs`: Dict for pooling constructor
- `flatten`: Boolean
- `feature_dimension`: Int, optional linear projection size

Sources: [robomimic/models/obs_core.py:240-361]()

## Backbone Networks

Backbone networks are registered in `OBS_ENCODER_BACKBONES` and implement the `ConvBase` interface. They inherit from `Module` and must implement `output_shape()`.

**Available Backbone Classes**

| Class | Type | Input | Output | Notes |
|-------|------|-------|--------|-------|
| `ResNet18Conv` | CNN | `(C, H, W)` | `(512, H/32, W/32)` | Standard ResNet18, optionally pretrained |
| `ResNet50Conv` | CNN | `(C, H, W)` | `(2048, H/32, W/32)` | Deeper ResNet variant |
| `R3MConv` | CNN | `(3, H, W)` | `(512, 1, 1)` or `(2048, 1, 1)` | Pretrained on robotics data, includes preprocessing |
| `MVPConv` | ViT | `(3, H, W)` | `(384)`, `(768)`, or `(1024)` | Vision transformer, returns flat features |
| `ShallowConv` | CNN | `(C, H, W)` | `(32, H/2, W/2)` | Lightweight 4-layer CNN |
| `Conv1dBase` | Conv1D | `(C, L)` | `(C', L')` | Configurable sequential Conv1D layers |

**Registration Mechanism**

All `ConvBase` subclasses automatically register via:

```python
def __init_subclass__(cls, **kwargs):
    ObsUtils.register_encoder_backbone(cls)
```

Sources: [robomimic/models/base_nets.py:461-480](), [robomimic/models/base_nets.py:506-559](), [robomimic/models/base_nets.py:561-616](), [robomimic/models/base_nets.py:749-826](), [robomimic/models/base_nets.py:828-907](), [robomimic/models/base_nets.py:993-1028](), [robomimic/models/base_nets.py:1030-1106]()

## Pooling Networks

Pooling layers reduce spatial dimensions from backbone outputs.

**Pooling Options**

| Class | Input | Output | Behavior |
|-------|-------|--------|----------|
| `SpatialSoftmax` | `(C, H, W)` | `(num_kp, 2)` | Computes spatial softmax, outputs keypoint coordinates |
| `SpatialMeanPool` | `(C, H, W)` | `(C,)` | Average pools across spatial dimensions |

**SpatialSoftmax Details**

Implements the spatial softmax from "Deep Spatial Autoencoders for Visuomotor Learning" (Finn et al.). 

- Creates `num_kp` keypoints via learned Conv2d
- Applies softmax over spatial dimensions
- Computes expected (x, y) coordinates as keypoint locations
- Optionally outputs covariance matrices if `output_variance=True`
- Can add noise during training via `noise_std` parameter

Sources: [robomimic/models/base_nets.py:1113-1246](), [robomimic/models/base_nets.py:1248-1275]()

## Data Randomizers

Randomizers inherit from the `Randomizer` base class and register via `__init_subclass__`. They implement `forward_in()` (applied to raw inputs) and `forward_out()` (applied to encoded features).

**Randomizer Interface**

```mermaid
flowchart TD
    A["Raw Observation"] --> B["forward_in()"]
    B -->|training=True| C["_forward_in()<br/>Apply Augmentation"]
    B -->|training=False| D["_forward_in_eval()<br/>Deterministic Crop"]
    
    C --> E["Encoder Network"]
    D --> E
    E --> F["Encoded Features"]
    
    F --> G["forward_out()"]
    G -->|training=True| H["_forward_out()<br/>Average Across Augmentations"]
    G -->|training=False| I["_forward_out_eval()<br/>Pass-through"]
    
    H --> J["Output Features"]
    I --> J
```

### CropRandomizer

Samples multiple random crops during training, expands batch dimension `[B] → [B*N]`, then averages across crops in `forward_out()`.

**Parameters**
- `input_shape`: Tuple `(C, H, W)`
- `crop_height`, `crop_width`: Crop dimensions
- `num_crops`: Number of random crops per image
- `pos_enc`: If `True`, adds 2 channels encoding crop location

**Training Behavior**
- Calls `sample_random_image_crops()` to generate `num_crops` random crops
- Reshapes from `[B, N, C, CH, CW]` to `[B*N, C, CH, CW]`

**Eval Behavior**  
- Performs center crop via `center_crop()` function

Sources: [robomimic/models/obs_core.py:489-627](), [robomimic/utils/obs_utils.py:674-742]()

### ColorRandomizer

Applies random color jitter transformations using torchvision's functional API.

**Parameters**
- `brightness`, `contrast`, `saturation`, `hue`: Jitter ranges
- `num_samples`: Number of different jitters per image

**Training Behavior**
- Generates random transforms via `get_transform()` which shuffles brightness/contrast/saturation/hue adjustments
- Applies same jitter to entire batch via `get_batch_transform()`
- Expands batch: `[B] → [B*N]`

**Implementation**
- Uses `torchvision.transforms.functional` for adjustments
- Randomizes order of transformations per sample

Sources: [robomimic/models/obs_core.py:629-784]()

### GaussianNoiseRandomizer

Adds Gaussian noise to observations during training.

**Parameters**
- `noise_mean`: Mean of Gaussian distribution
- `noise_std`: Standard deviation
- `limits`: Optional `(min, max)` tuple to clamp output
- `num_samples`: Number of noisy versions per input

**Training Behavior**
- Samples noise: `noise ~ N(noise_mean, noise_std)`
- Adds to input: `out = input + noise`
- Optionally clamps to `limits`

Sources: [robomimic/models/obs_core.py:786-878]()

## Utility Functions

The `obs_utils.py` module provides utility functions for observation processing.

**Key Utility Functions**

| Function | Purpose | Returns |
|----------|---------|---------|
| `process_obs_dict(obs_dict)` | Process all observations in dictionary | Dict with processed observations |
| `normalize_dict(dict, normalization_stats)` | Normalize using mean/std statistics | Modified dict (in-place) |
| `unnormalize_dict(dict, normalization_stats)` | Reverse normalization | Modified dict (in-place) |
| `has_modality(modality, obs_keys)` | Check if modality present in key list | Boolean |
| `get_processed_shape(obs_modality, input_shape)` | Compute output shape after processing | List of int |
| `repeat_and_stack_observation(obs_dict, n)` | Repeat observations n times | Dict with stacked observations |
| `crop_image_from_indices(images, crop_indices, ...)` | Crop images at specified locations | Cropped images |
| `sample_random_image_crops(images, crop_height, ...)` | Sample random crops | Crops and indices |

**Normalization Functions**

Normalization statistics are computed by datasets and stored as `{"offset": array, "scale": array}` per observation key.

- `normalize_dict()`: Applies `(obs - offset) / scale`
- `unnormalize_dict()`: Applies `obs * scale + offset`

Both functions handle arbitrary leading batch dimensions via broadcasting.

Sources: [robomimic/utils/obs_utils.py:347-359](), [robomimic/utils/obs_utils.py:461-544](), [robomimic/utils/obs_utils.py:547-559](), [robomimic/utils/obs_utils.py:446-459](), [robomimic/utils/obs_utils.py:561-582](), [robomimic/utils/obs_utils.py:584-672](), [robomimic/utils/obs_utils.py:674-742]()

## Extending the System

The registry system enables adding custom components without modifying core code.

### Custom Modality

Subclass `Modality` and implement processing methods. Registration is automatic via `__init_subclass__`.

```python
class MyModality(Modality):
    name = "my_modality"  # Must be unique
    
    @classmethod
    def _default_obs_processor(cls, obs):
        # Process raw observation
        return processed_obs
    
    @classmethod  
    def _default_obs_unprocessor(cls, obs):
        # Reverse processing
        return original_obs
```

The modality automatically registers in `OBS_MODALITY_CLASSES` when the class is defined.

Sources: [robomimic/utils/obs_utils.py:744-878]()

### Custom Encoder Core

Subclass `EncoderCore` and implement required methods.

```python
class MyEncoderCore(EncoderCore):
    def __init__(self, input_shape, **kwargs):
        super().__init__(input_shape)
        # Build network
        
    def output_shape(self, input_shape):
        # Compute output shape
        return [output_dim]
        
    def forward(self, inputs):
        # Forward pass
        return features
```

Automatically registers in `OBS_ENCODER_CORES` when defined.

Sources: [robomimic/models/obs_core.py:33-54]()

### Custom Randomizer

Subclass `Randomizer` and implement augmentation logic.

```python
class MyRandomizer(Randomizer):
    def output_shape_in(self, input_shape):
        return input_shape  # or modified shape
        
    def output_shape_out(self, input_shape):
        return input_shape
        
    def _forward_in(self, inputs):
        # Augment inputs (training only)
        return augmented_inputs
        
    def _forward_out(self, inputs):
        # Process encoded features (training only)
        return processed_features
```

Automatically registers in `OBS_RANDOMIZERS` when defined.

Sources: [robomimic/models/obs_core.py:368-487]()

### Custom Backbone

Subclass `ConvBase` from `base_nets.py`.

```python
class MyBackbone(ConvBase):
    def __init__(self, input_channel=3, **kwargs):
        super().__init__()
        # Build CNN
        self.nets = nn.Sequential(...)
        
    def output_shape(self, input_shape):
        # Compute output shape
        return [channels, height, width]
```

Automatically registers in `OBS_ENCODER_BACKBONES` via `ConvBase.__init_subclass__`.

Sources: [robomimic/models/base_nets.py:461-504]()

## Configuration and Initialization

Observation processing can be configured through the robomimic configuration system:

```mermaid
flowchart TD
    A["Config File"] --> B["Config Object"]
    B --> C["initialize_obs_utils_with_config()"]
    C --> D["Modality Mappings"]
    C --> E["Default Encoder Parameters"]
    B --> F["obs_encoder_factory()"]
    D --> F
    E --> F
    F --> G["ObservationEncoder"]
```

### Configuration Example

A typical encoder configuration includes:
- Modality mappings (which observation keys map to which modalities)
- Encoder network specifications (network types, architectures, parameters)
- Randomizer specifications (augmentation types, parameters)

Sources: [robomimic/utils/obs_utils.py:233-258]()

## Summary

The observation processing system in robomimic is a comprehensive framework that:
- Handles various observation modalities consistently
- Provides built-in and extensible processing for different data types
- Supports data augmentation through randomizers
- Enables flexible network architectures for feature extraction
- Can be easily configured and extended

This system forms the foundation for processing raw observations into network-ready inputs across all learning algorithms in robomimic.

---

