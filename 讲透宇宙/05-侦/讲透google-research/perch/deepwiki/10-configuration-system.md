<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/perch · page 10 Configuration System · fetched 2026-11-24 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chirp/configs/baselines/logistic_regression_train_and_valid.py](chirp/configs/baselines/logistic_regression_train_and_valid.py)
- [chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py](chirp/configs/baselines/logistic_regression_train_and_valid_ablation.py)
- [chirp/configs/baselines/presets.py](chirp/configs/baselines/presets.py)
- [chirp/configs/baselines/svm_train_and_valid.py](chirp/configs/baselines/svm_train_and_valid.py)
- [chirp/configs/separator.py](chirp/configs/separator.py)
- [chirp/export_utils.py](chirp/export_utils.py)

</details>



The Configuration System in Perch provides a structured framework for managing experiment parameters, model configurations, and training settings across different model types and research workflows. This system uses `ml_collections.ConfigDict` as its foundation and provides presets, utilities, and modular configuration building blocks for reproducible experiments.

For information about model training workflows, see [Model Training](#5). For details on baseline model configurations, see [Baseline Configurations](#10.1). For model export configuration, see [Model Export and Deployment](#10.2).

## Architecture Overview

The configuration system is built around a hierarchical structure that separates concerns between different aspects of machine learning experiments:

### Configuration Hierarchy

```mermaid
graph TD
    BaseConfig["get_base_config()"] --> InitConfig["get_base_init_config()"]
    BaseConfig --> TrainConfig["get_base_train_config()"]
    BaseConfig --> EvalConfig["get_base_eval_config()"]
    BaseConfig --> DatasetConfig["Dataset Configurations"]
    
    InitConfig --> ModelConfig["model_config"]
    InitConfig --> OptimizerConfig["optimizer"]
    InitConfig --> LearningRate["learning_rate"]
    
    TrainConfig --> TrainSteps["num_train_steps"]
    TrainConfig --> LoggingConfig["log_every_steps"]
    TrainConfig --> CheckpointConfig["checkpoint_every_steps"]
    
    EvalConfig --> EvalSteps["eval_steps_per_checkpoint"]
    EvalConfig --> LossConfig["loss_max_snr"]
    
    DatasetConfig --> TrainPipeline["get_supervised_train_pipeline()"]
    DatasetConfig --> EvalPipeline["get_supervised_eval_pipeline()"]
    
    ModelConfig --> FrontendConfig["frontend"]
    ModelConfig --> EncoderConfig["encoder"]
    ModelConfig --> ArchConfig["architecture_params"]
```

Sources: [chirp/configs/baselines/presets.py:46-84](), [chirp/configs/baselines/presets.py:113-135](), [chirp/configs/baselines/presets.py:137-146]()

## Core Configuration Components

### ConfigDict Foundation

The system uses `ml_collections.config_dict.ConfigDict` as the primary configuration container, which provides:

- **Immutable Configuration**: Prevents accidental modification during runtime
- **Field References**: Links between configuration values using `config.get_ref()`
- **Type Safety**: Ensures configuration values maintain expected types
- **Serialization**: JSON-compatible serialization for experiment tracking

### Configuration Utilities

The `config_utils` module provides key utilities for delayed instantiation:

| Utility | Purpose | Example Usage |
|---------|---------|---------------|
| `callable_config` | Creates callable configurations for functions/classes | `_c('pipeline.Pipeline', ops=[...])` |
| `object_config` | Creates object configurations for static objects | `_o('optax.sigmoid_binary_cross_entropy')` |
| `either` | Conditional configuration selection | `_c('config_utils.either', object_a=..., return_a=condition)` |

```mermaid
graph LR
    ConfigUtils["config_utils"] --> CallableConfig["callable_config (_c)"]
    ConfigUtils --> ObjectConfig["object_config (_o)"]
    ConfigUtils --> EitherConfig["either()"]
    
    CallableConfig --> PipelineOps["Pipeline Operations"]
    CallableConfig --> ModelClasses["Model Classes"]
    CallableConfig --> OptimizersConfig["Optimizers"]
    
    ObjectConfig --> LossFunctions["Loss Functions"]
    ObjectConfig --> StaticValues["Static Values"]
    
    EitherConfig --> ConditionalLogic["Conditional Logic"]
    EitherConfig --> FeatureToggles["Feature Toggles"]
```

Sources: [chirp/configs/baselines/presets.py:21-22](), [chirp/configs/separator.py:18-22]()

## Base Configuration Structure

### Common Parameters

The base configuration established by `get_base_config()` defines system-wide defaults:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| `sample_rate_hz` | 32,000 | Audio sampling rate |
| `train_window_size_s` | 5 | Training window duration |
| `eval_window_size_s` | 5 | Evaluation window duration |
| `frame_rate_hz` | 100 | Spectrogram frame rate |
| `num_channels` | 160 | Mel spectrogram channels |
| `batch_size` | 256 | Training batch size |
| `num_train_steps` | 1,000,000 | Total training steps |
| `target_class_list` | 'xenocanto' | Target taxonomy |

### Field References

The system uses `FieldReference` to create dependencies between configuration values:

```python
# From presets.py
frontend_stride = config.get_ref('sample_rate_hz') // config.get_ref('frame_rate_hz')
```

This ensures that derived values automatically update when base values change.

Sources: [chirp/configs/baselines/presets.py:57-76]()

## Pipeline Configuration System

### Data Pipeline Architecture

The configuration system defines complex data processing pipelines through modular operations:

```mermaid
graph TD
    PipelineConfig["Pipeline Configuration"] --> FilterOps["Filtering Operations"]
    PipelineConfig --> ShuffleOps["Shuffle Operations"]
    PipelineConfig --> SliceOps["Slicing Operations"]
    PipelineConfig --> AugmentOps["Augmentation Operations"]
    PipelineConfig --> BatchOps["Batching Operations"]
    
    FilterOps --> FilterByFeature["FilterByFeature"]
    ShuffleOps --> ShuffleBuffer["Shuffle(buffer_size=512)"]
    SliceOps --> RandomSlice["RandomSlice"]
    SliceOps --> FixedSlice["Slice(window_size, start)"]
    SliceOps --> StridedWindows["ExtractStridedWindows"]
    AugmentOps --> MixAudio["MixAudio"]
    AugmentOps --> RandomNormalize["RandomNormalizeAudio"]
    AugmentOps --> MelSpectrogram["MelSpectrogram"]
    BatchOps --> BatchConfig["Batch(batch_size, split_across_devices)"]
```

### Pipeline Operation Configuration

Pipeline operations are configured through `_get_pipeline_ops()` with parameters controlling:

- **Filtering**: Dataset filtering by features or complements
- **Shuffling**: Buffer-based shuffling for training
- **Slicing**: Random, fixed, or strided window extraction
- **Augmentation**: Audio mixing, normalization, and spectral features
- **Batching**: Device-aware batching with optional remainder handling

Sources: [chirp/configs/baselines/presets.py:233-349]()

## Model Configuration Patterns

### Taxonomy Model Configuration

The system supports complex model configurations with nested structures:

```mermaid
graph TD
    ModelConfig["model_config"] --> Frontend["frontend"]
    ModelConfig --> Encoder["encoder"]
    ModelConfig --> Architecture["architecture_params"]
    
    Frontend --> MelSpectrogram["MelSpectrogram"]
    Frontend --> PCENScaling["PCENScalingConfig"]
    Frontend --> LearnedFrontend["LearnedFrontend"]
    
    Encoder --> EfficientNet["EfficientNet"]
    Encoder --> Conformer["Conformer"]
    Encoder --> HandcraftedFeatures["HandcraftedFeatures"]
    
    Architecture --> NumChannels["num_channels"]
    Architecture --> KernelSize["kernel_size"]
    Architecture --> Stride["stride"]
```

### Separation Model Configuration

Specialized configurations for source separation models include:

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| `mask_generator` | `SoundstreamUNet` | Generates separation masks |
| `bank_transform` | `LearnedFrontend` | Audio-to-feature transform |
| `unbank_transform` | `InverseLearnedFrontend` | Feature-to-audio transform |
| `num_mask_channels` | 4 | Number of separation channels |
| `classify_bottleneck` | True | Classification bottleneck |

Sources: [chirp/configs/separator.py:69-93](), [chirp/configs/separator.py:94-112]()

## Hyperparameter Sweep Configuration

### Sweep Definition

Configuration files include `get_hyper()` functions that define hyperparameter sweeps:

```python
def get_hyper(hyper):
    return hyper.product([
        hyper.sweep('config.init_config.learning_rate', 
                   hyper.discrete([1e-05, 3.16e-4, 1e-2, 3.16e-1, 1e1])),
        hyper.sweep('config.random_augmentations', 
                   hyper.discrete([False, True])),
        hyper.sweep('config.cosine_alpha', 
                   hyper.discrete([1.0, 0.0])),
    ])
```

### Sweep Operations

| Operation | Purpose | Example |
|-----------|---------|---------|
| `hyper.discrete()` | Discrete value selection | `hyper.discrete([True, False])` |
| `hyper.sweep()` | Parameter sweep definition | `hyper.sweep('path.to.param', values)` |
| `hyper.product()` | Cartesian product of sweeps | `hyper.product([sweep1, sweep2])` |

Sources: [chirp/configs/baselines/svm_train_and_valid.py:68-85](), [chirp/configs/baselines/logistic_regression_train_and_valid.py:64-81]()

## Export Configuration

### Model Export Settings

The configuration system includes export settings for model deployment:

```mermaid
graph TD
    ExportConfig["export_config"] --> FrameSize["frame_size"]
    ExportConfig --> InputShape["input_shape"]
    ExportConfig --> TrainSteps["num_train_steps"]
    
    FrameSize --> AudioLength["32000 samples"]
    InputShape --> WindowSize["eval_window_size_s * sample_rate_hz"]
    TrainSteps --> CheckpointRef["Reference to training steps"]
    
    ExportConfig --> SavedModel["TensorFlow SavedModel"]
    ExportConfig --> TFLite["TensorFlow Lite"]
    
    SavedModel --> Jax2TfWrapper["Jax2TfModelWrapper"]
    TFLite --> OptimizationConfig["Optimization Settings"]
```

### Export Utilities

The `Jax2TfModelWrapper` class handles JAX to TensorFlow conversion:

- **Polymorphic Shapes**: Variable input dimensions using coordinate identifiers
- **XLA Compilation**: Optional XLA optimization for performance
- **Variable Management**: Automatic TensorFlow variable creation from JAX parameters
- **Format Support**: Both SavedModel and TFLite export formats

Sources: [chirp/export_utils.py:27-86](), [chirp/configs/baselines/presets.py:77-81]()

## Configuration Instantiation

### Dynamic Loading

The configuration system supports dynamic instantiation of configured objects:

```python
# Callable configuration example
frontend_config = _c('frontend.MelSpectrogram',
                    features=160,
                    stride=320,
                    kernel_size=1024,
                    sample_rate=32000)

# Object configuration example  
loss_fn = _o('optax.sigmoid_binary_cross_entropy')
```

### Conditional Configuration

The `either` utility enables conditional configuration selection:

```python
normalize_op = _c('config_utils.either',
                 object_a=_c('pipeline.RandomNormalizeAudio', 
                            min_gain=0.15, max_gain=0.25),
                 object_b=_c('pipeline.NormalizeAudio', target_gain=0.2),
                 return_a=config.get_ref('random_augmentations'))
```

This pattern allows configurations to adapt based on runtime conditions or feature flags.

Sources: [chirp/configs/baselines/presets.py:298-305](), [chirp/configs/baselines/presets.py:326-340]()

---

