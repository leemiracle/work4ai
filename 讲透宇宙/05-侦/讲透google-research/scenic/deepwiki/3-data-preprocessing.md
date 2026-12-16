<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/scenic · page 3 Data Preprocessing · fetched 2026-11-24 -->

# Data Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scenic/common_lib/debug_utils.py](scenic/common_lib/debug_utils.py)
- [scenic/common_lib/tests/test_debug_utils.py](scenic/common_lib/tests/test_debug_utils.py)
- [scenic/dataset_lib/bair_dataset.py](scenic/dataset_lib/bair_dataset.py)
- [scenic/dataset_lib/big_transfer/README.md](scenic/dataset_lib/big_transfer/README.md)
- [scenic/dataset_lib/big_transfer/__init__.py](scenic/dataset_lib/big_transfer/__init__.py)
- [scenic/dataset_lib/big_transfer/bit.py](scenic/dataset_lib/big_transfer/bit.py)
- [scenic/dataset_lib/big_transfer/builder.py](scenic/dataset_lib/big_transfer/builder.py)
- [scenic/dataset_lib/big_transfer/preprocessing/__init__.py](scenic/dataset_lib/big_transfer/preprocessing/__init__.py)
- [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py](scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py)
- [scenic/dataset_lib/big_transfer/preprocessing/ops.py](scenic/dataset_lib/big_transfer/preprocessing/ops.py)
- [scenic/dataset_lib/big_transfer/preprocessing/utils.py](scenic/dataset_lib/big_transfer/preprocessing/utils.py)
- [scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py](scenic/dataset_lib/big_transfer/preprocessing/vtab_ops.py)
- [scenic/dataset_lib/big_transfer/registry.py](scenic/dataset_lib/big_transfer/registry.py)
- [scenic/dataset_lib/dataset_utils.py](scenic/dataset_lib/dataset_utils.py)
- [scenic/dataset_lib/datasets.py](scenic/dataset_lib/datasets.py)
- [scenic/dataset_lib/imagenet_dataset.py](scenic/dataset_lib/imagenet_dataset.py)

</details>



This document describes Scenic's data preprocessing infrastructure, which transforms raw dataset examples into training-ready batches. The preprocessing system supports both image and video data through a flexible, registry-based architecture that allows composable transformations specified via pipeline strings.

For information about the overall dataset system and batch construction, see [Dataset System](#2.2). For specific preprocessing implementations, see [BigTransfer Preprocessing Pipeline](#3.1) and [Video Augmentation](#3.2).

## Overview

Scenic's preprocessing system consists of two main components:

1. **BigTransfer Pipeline System** - A registry-based framework for composing image preprocessing operations using string-based pipeline specifications
2. **Video Augmentation** - Specialized operations that maintain temporal consistency across video frames

The preprocessing pipeline integrates with the dataset loading flow as follows:

```mermaid
graph TB
    TFDS["TensorFlow Datasets<br/>(TFDS)"]
    LoadSplit["get_dataset_tfds()<br/>dataset_utils.py:610"]
    PreprocessFn["preprocess_fn<br/>(user-specified)"]
    Pipeline["make_pipeline()<br/>dataset_utils.py:635"]
    TFToNumpy["tf_to_numpy()<br/>dataset_utils.py:293"]
    MaybePad["maybe_pad_batch()<br/>dataset_utils.py:92"]
    Shard["shard() / shard_jit()<br/>dataset_utils.py:182-243"]
    Iterator["Python Iterator"]
    
    TFDS --> LoadSplit
    LoadSplit --> Pipeline
    PreprocessFn --> Pipeline
    Pipeline --> TFToNumpy
    TFToNumpy --> MaybePad
    MaybePad --> Shard
    Shard --> Iterator
    
    style PreprocessFn fill:#ffcccc
    style Pipeline fill:#ccffcc
```

**Diagram: Data Preprocessing Flow**

The `preprocess_fn` is applied within the TensorFlow data pipeline before batching, allowing efficient data augmentation. After preprocessing, data flows through conversion (`tf_to_numpy`), padding (`maybe_pad_batch`), and sharding (`shard` or `shard_jit`) before reaching the training loop.

Sources: [scenic/dataset_lib/dataset_utils.py:610-725](), [scenic/dataset_lib/dataset_utils.py:293-304](), [scenic/dataset_lib/dataset_utils.py:92-179]()

## Preprocessing Function Construction

### Pipeline String Syntax

The BigTransfer preprocessing system uses a domain-specific language for specifying preprocessing pipelines. A pipeline string consists of operation names separated by pipe characters (`|`), where each operation can optionally take arguments:

```
operation1|operation2(arg1, arg2, key=value)|operation3|...
```

**Example pipeline strings:**

| Pipeline String | Description |
|----------------|-------------|
| `decode\|resize(224)` | Decode JPEG and resize to 224×224 |
| `inception_crop(224)\|flip_lr\|value_range(-1, 1)` | Inception crop, horizontal flip, normalize to [-1, 1] |
| `decode_jpeg_and_inception_crop(224)\|flip_lr\|randaug(2, 10)` | Fused decode+crop, flip, RandAugment with 2 layers and magnitude 10 |

### Pipeline Builder

The pipeline string is parsed and converted into a preprocessing function by `get_preprocess_fn()`:

```mermaid
graph TB
    PipelineStr["Pipeline String<br/>'decode|resize(224)|flip_lr'"]
    Parser["get_preprocess_fn()<br/>builder.py:30"]
    Split["Split by '|'"]
    Lookup["Registry.lookup()<br/>registry.py:182"]
    Ops["List of Operation Functions"]
    ComposeOps["Composed Preprocessing Function"]
    Apply["Apply to tf.data.Dataset"]
    
    PipelineStr --> Parser
    Parser --> Split
    Split --> Lookup
    Lookup --> Ops
    Ops --> ComposeOps
    ComposeOps --> Apply
    
    style Parser fill:#ffcccc
    style Lookup fill:#ccffcc
```

**Diagram: Pipeline String Parsing and Construction**

The builder performs the following steps:

1. **Parse** - Split pipeline string by `|` delimiter [scenic/dataset_lib/big_transfer/builder.py:62-66]()
2. **Lookup** - For each operation name, retrieve the registered function from `Registry._GLOBAL_REGISTRY` [scenic/dataset_lib/big_transfer/registry.py:182-196]()
3. **Compose** - Chain operations into a single preprocessing function [scenic/dataset_lib/big_transfer/builder.py:68-93]()
4. **Validate** - Ensure input is a dictionary with required keys [scenic/dataset_lib/big_transfer/builder.py:71-74]()
5. **Clean** - Remove TPU-incompatible dtypes if requested [scenic/dataset_lib/big_transfer/builder.py:82-90]()

Sources: [scenic/dataset_lib/big_transfer/builder.py:30-96](), [scenic/dataset_lib/big_transfer/registry.py:182-196]()

## Operation Registry

All preprocessing operations are registered in a global registry that maps operation names to their implementation functions. The registry supports lazy evaluation with argument binding.

```mermaid
graph TB
    subgraph "Registry System (registry.py)"
        GlobalReg["_GLOBAL_REGISTRY<br/>{name: (function, type)}"]
        Register["@Registry.register()<br/>decorator"]
        Lookup["Registry.lookup()<br/>with parse_name()"]
    end
    
    subgraph "Operation Definitions (ops.py)"
        ColorOp["@Registry.register<br/>('preprocess_ops.color_distort')"]
        ResizeOp["@Registry.register<br/>('preprocess_ops.resize')"]
        CropOp["@Registry.register<br/>('preprocess_ops.inception_crop')"]
        FlipOp["@Registry.register<br/>('preprocess_ops.flip_lr')"]
        RandAugOp["@Registry.register<br/>('preprocess_ops.randaug')"]
        MoreOps["50+ other operations..."]
    end
    
    ColorOp --> Register
    ResizeOp --> Register
    CropOp --> Register
    FlipOp --> Register
    RandAugOp --> Register
    MoreOps --> Register
    Register --> GlobalReg
    
    Lookup --> GlobalReg
    
    style GlobalReg fill:#ffcccc
    style Register fill:#ccffcc
```

**Diagram: Operation Registry Architecture**

### Registration Pattern

Operations are registered using the `@Registry.register()` decorator:

```python
@Registry.register("preprocess_ops.operation_name", "function")
@utils.InKeyOutKey()
@utils.BatchedImagePreprocessing()
def get_operation(arg1, arg2=default):
    def _operation(image):
        # Transform image
        return transformed_image
    return _operation
```

The registration system supports several item types [scenic/dataset_lib/big_transfer/registry.py:164-179]():
- **"function"** - Returns a callable with partial argument application
- **"object"** - Instantiates a class with provided arguments  
- **"factory"** - Returns a factory function for creating instances
- **"class"** - Returns a class with partial argument binding

Sources: [scenic/dataset_lib/big_transfer/registry.py:151-197](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:35-836]()

## Common Preprocessing Operations

The following table lists frequently used preprocessing operations available in the registry:

| Operation | Arguments | Description | Line Reference |
|-----------|-----------|-------------|----------------|
| `decode` | `channels=3` | Decode JPEG/PNG image | [ops.py:107-118]() |
| `resize` | `resize_size, method, antialias` | Resize to fixed size | [ops.py:159-193]() |
| `resize_small` | `smaller_size, method, antialias` | Resize smaller dimension, preserve aspect ratio | [ops.py:195-227]() |
| `inception_crop` | `resize_size, area_min, area_max` | Random crop with area/aspect ratio constraints | [ops.py:229-272]() |
| `central_crop` | `crop_size` | Center crop to fixed size | [ops.py:412-435]() |
| `random_crop` | `crop_size` | Random spatial crop | [ops.py:390-410]() |
| `flip_lr` | - | Random horizontal flip (50% probability) | [ops.py:461-471]() |
| `flip_ud` | - | Random vertical flip (50% probability) | [ops.py:473-483]() |
| `color_distort` | - | Random brightness, saturation, hue, contrast | [ops.py:35-48]() |
| `value_range` | `vmin, vmax, in_min, in_max` | Normalize values to range | [ops.py:569-603]() |
| `randaug` | `num_layers, magnitude` | RandAugment data augmentation | [ops.py:773-800]() |
| `onehot` | `depth, key, multi` | One-hot encode labels | [ops.py:700-740]() |

### Decorator Utilities

Preprocessing operations use two key decorators to simplify implementation:

**`@utils.InKeyOutKey()`** [scenic/dataset_lib/big_transfer/preprocessing/utils.py:84-119]() - Adds `inkey` and `outkey` parameters to operations, allowing them to read from and write to specific dictionary keys:

```python
@utils.InKeyOutKey()
def get_resize(size):
    def _resize(image):
        return tf.image.resize(image, size)
    return _resize

# Usage: operation reads from data['image'] by default,
# writes to data['image'], but can be configured:
# resize(224, inkey='raw_image', outkey='processed_image')
```

**`@utils.BatchedImagePreprocessing()`** [scenic/dataset_lib/big_transfer/preprocessing/utils.py:59-82]() - Extends operations to handle both single images (HWC) and batched images (BHWC or ...HWC):

```python
@utils.BatchedImagePreprocessing()
def get_operation():
    def _operation(image):
        # Implementation assumes single image
        return transformed_image
    return _operation

# Automatically handles:
# - [H, W, C] -> applies operation directly
# - [B, H, W, C] -> applies operation via tf.map_fn
# - [..., H, W, C] -> reshapes, applies, restores shape
```

Sources: [scenic/dataset_lib/big_transfer/preprocessing/utils.py:24-120](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:35-836]()

## AutoAugment and RandAugment

Scenic supports advanced augmentation strategies from the AutoAugment and RandAugment papers.

### RandAugment

RandAugment applies `N` randomly selected augmentation operations with uniform magnitude `M`:

```mermaid
graph LR
    Input["Input Image"]
    SelectOp1["Randomly Select<br/>Operation 1"]
    ApplyOp1["Apply with<br/>Magnitude M"]
    SelectOp2["Randomly Select<br/>Operation 2"]
    ApplyOp2["Apply with<br/>Magnitude M"]
    SelectOpN["..."]
    Output["Augmented Image"]
    
    Input --> SelectOp1
    SelectOp1 --> ApplyOp1
    ApplyOp1 --> SelectOp2
    SelectOp2 --> ApplyOp2
    ApplyOp2 --> SelectOpN
    SelectOpN --> Output
```

**Diagram: RandAugment Sequential Application**

RandAugment is registered as `preprocess_ops.randaug` and can be used in pipeline strings:

```
# Apply 2 operations with magnitude 10
"decode|resize(224)|randaug(2, 10)|value_range(-1, 1)"
```

The implementation selects from 14 augmentation operations [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:624-660]():
- **Identity** operations: AutoContrast, Equalize, Invert
- **Geometric**: Rotate, ShearX, ShearY, TranslateX, TranslateY
- **Color**: Posterize, Solarize, Color, Contrast, Brightness, Sharpness

Each operation's magnitude is linearly scaled from the input magnitude parameter (typically 0-30) to operation-specific ranges defined in `level_to_arg()` [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:513-552]().

### AutoAugment

AutoAugment uses learned policies, where each policy is a sequence of sub-policies, and each sub-policy contains two operations with associated probabilities and magnitudes. The default policy (`policy_v0()`) contains 25 sub-policies learned on ImageNet [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:43-75]().

Example sub-policy:
```python
[('Equalize', 0.8, 1), ('ShearY', 0.8, 4)]
# 80% probability of Equalize with magnitude 1
# 80% probability of ShearY with magnitude 4
```

Sources: [scenic/dataset_lib/big_transfer/preprocessing/autoaugment.py:1-875](), [scenic/dataset_lib/big_transfer/preprocessing/ops.py:773-800]()

## Integration with Dataset Loading

Preprocessing functions integrate with the dataset loading pipeline through the `preprocess_fn` parameter:

```mermaid
sequenceDiagram
    participant Config as Config File
    participant BitDataset as bit.py:get_dataset()
    participant Builder as builder.py:get_preprocess_fn()
    participant Registry as Registry
    participant Utils as dataset_utils.py
    participant TFDS as tf.data.Dataset
    
    Config->>BitDataset: pp_train='decode|resize(224)|flip_lr'
    BitDataset->>Builder: get_preprocess_fn(pp_train)
    Builder->>Registry: Lookup each operation
    Registry-->>Builder: Return operation functions
    Builder-->>BitDataset: Composed preprocess_fn
    
    BitDataset->>Utils: get_data(preprocess_fn=...)
    Utils->>Utils: get_dataset_tfds()
    Utils->>Utils: make_pipeline(data, preprocess_fn, ...)
    Utils->>TFDS: data.map(preprocess_fn)
    TFDS-->>BitDataset: Preprocessed tf.data.Dataset
```

**Diagram: Preprocessing Integration Sequence**

### BigTransfer Dataset Integration

The `bit` dataset (registered via `@datasets.add_dataset('bit')`) constructs preprocessing functions for training and evaluation splits:

```python
# From scenic/dataset_lib/big_transfer/bit.py:84-92
def pp_fn(x, how):
    pp = builder.get_preprocess_fn(
        how, remove_tpu_dtypes=config.get('remove_tpu_dtypes', True))
    example = pp(x)
    # Convert to scenic format
    return_dict = {'inputs': example['image'], 'label': example['labels']}
    return return_dict
```

The preprocessing pipeline is applied through `dataset_utils.get_data()`:

```python
# From scenic/dataset_lib/big_transfer/bit.py:104-114
train_ds = dataset_utils.get_data(
    dataset=config.dataset,
    split=config.train_split,
    batch_size=batch_size,
    preprocess_fn=functools.partial(pp_fn, how=config.pp_train),
    shuffle_buffer_size=shuffle_buffer_size,
    cache='loaded',
    ignore_errors=True,
    skip_decode=('image',))
```

Sources: [scenic/dataset_lib/big_transfer/bit.py:48-218](), [scenic/dataset_lib/dataset_utils.py:635-725]()

## Typical Preprocessing Pipelines

The following table shows common preprocessing pipeline configurations for different tasks:

| Task | Training Pipeline | Evaluation Pipeline |
|------|------------------|-------------------|
| **ImageNet Classification** | `decode_jpeg_and_inception_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize_small(256)\|central_crop(224)\|value_range(-1, 1)` |
| **Transfer Learning (fine-tune)** | `decode\|inception_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize(224)\|value_range(-1, 1)` |
| **Transfer Learning (linear probe)** | `decode\|resize(224)\|central_crop(224)\|value_range(-1, 1)` | `decode\|resize(224)\|central_crop(224)\|value_range(-1, 1)` |
| **Small Images (CIFAR)** | `decode\|value_range(-1, 1)` | `decode\|value_range(-1, 1)` |
| **RandAugment** | `decode\|resize(224)\|randaug(2, 10)\|random_crop(224)\|flip_lr\|value_range(-1, 1)` | `decode\|resize(224)\|value_range(-1, 1)` |

### Fused Operations for Performance

Several operations support fused execution for improved performance:

- **`decode_jpeg_and_inception_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:274-329]() - Combines JPEG decoding with crop sampling in a single operation
- **`decode_jpeg_and_center_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:331-359]() - Fuses decoding with center cropping
- **`decode_jpeg_and_random_crop`** [scenic/dataset_lib/big_transfer/preprocessing/ops.py:361-388]() - Fuses decoding with random cropping

These operations use `tf.image.extract_jpeg_shape()` to determine crop windows before decoding, then decode only the required region with `tf.image.decode_and_crop_jpeg()`, reducing memory bandwidth and computation.

Sources: [scenic/dataset_lib/big_transfer/preprocessing/ops.py:274-388]()

## Pipeline Execution and Caching

The `make_pipeline()` function in `dataset_utils.py` provides fine-grained control over when preprocessing and caching occur:

```mermaid
graph TB
    Start["tf.data.Dataset"]
    Cache1["cache='loaded'<br/>Cache after loading"]
    Repeat1["repeat(repeats)"]
    Shuffle["shuffle(buffer_size)"]
    Preprocess["map(preprocess_fn)"]
    IgnoreErrors["ignore_errors()"]
    Batch["batch(batch_size)"]
    Cache2["cache='batched'<br/>Cache after batching"]
    Repeat2["repeat(repeats)"]
    Prefetch["prefetch(n)"]
    End["Output Iterator"]
    
    Start --> Cache1
    Cache1 --> Repeat1
    Repeat1 --> Shuffle
    Shuffle --> Preprocess
    Preprocess --> IgnoreErrors
    IgnoreErrors --> Batch
    Batch --> Cache2
    Cache2 --> Repeat2
    Repeat2 --> Prefetch
    Prefetch --> End
    
    style Cache1 fill:#ffcccc
    style Cache2 fill:#ffcccc
    style Preprocess fill:#ccffcc
```

**Diagram: make_pipeline Execution Order with Caching Options**

Key parameters [scenic/dataset_lib/dataset_utils.py:635-686]():

| Parameter | Description | Default |
|-----------|-------------|---------|
| `cache` | When to cache: `'loaded'` (before preprocessing), `'batched'` (after batching), or `False` | `'loaded'` |
| `repeat_after_batching` | Whether to repeat before or after batching | `False` |
| `shuffle_buffer_size` | Size of shuffle buffer (applied before preprocessing) | `None` |
| `prefetch` | Number of batches to prefetch, or `'autotune'` | `2` |
| `ignore_errors` | Skip broken examples (useful for web-scale datasets) | `False` |

**Cache='loaded'** is optimal for deterministic preprocessing (resize, crop to fixed size), as it caches raw loaded data before augmentation is applied. **Cache='batched'** is useful for expensive preprocessing with few unique augmentations.

Sources: [scenic/dataset_lib/dataset_utils.py:635-686]()

## Data Format Conversion

After preprocessing in TensorFlow, data must be converted to NumPy arrays for JAX training:

```mermaid
graph LR
    TFTensor["TensorFlow Tensors<br/>(tf.Tensor)"]
    TFToNumpy["tf_to_numpy()<br/>dataset_utils.py:293"]
    NumpyArray["NumPy Arrays<br/>(np.ndarray)"]
    MaybePad["maybe_pad_batch()<br/>dataset_utils.py:92"]
    Shard["shard()<br/>dataset_utils.py:182"]
    DeviceArray["Sharded Arrays<br/>[n_devices, bs, ...]"]
    
    TFTensor --> TFToNumpy
    TFToNumpy --> NumpyArray
    NumpyArray --> MaybePad
    MaybePad --> Shard
    Shard --> DeviceArray
    
    style TFToNumpy fill:#ffcccc
```

**Diagram: Data Format Conversion Pipeline**

The `tf_to_numpy()` function performs zero-copy conversion using `._numpy()` method [scenic/dataset_lib/dataset_utils.py:293-304]():

```python
def tf_to_numpy(batch):
    """Convert an input batch from tf Tensors to numpy arrays."""
    convert_data = lambda x: x._numpy()  # Zero-copy conversion
    return jax.tree_util.tree_map(convert_data, batch)
```

For the BigTransfer dataset, a specialized version uses `np.asarray(memoryview(x))` for additional memory efficiency [scenic/dataset_lib/big_transfer/bit.py:32-44]().

Sources: [scenic/dataset_lib/dataset_utils.py:293-304](), [scenic/dataset_lib/big_transfer/bit.py:32-44]()

## Example Configuration

A complete dataset configuration using BigTransfer preprocessing:

```python
# From a typical config file
config.dataset_configs = ml_collections.ConfigDict()
config.dataset_configs.dataset = 'imagenet2012'
config.dataset_configs.train_split = 'train'
config.dataset_configs.val_split = 'validation'
config.dataset_configs.num_classes = 1000

# Training preprocessing pipeline
config.dataset_configs.pp_train = (
    'decode_jpeg_and_inception_crop(224)|'
    'flip_lr|'
    'randaug(2, 10)|'
    'value_range(-1, 1)|'
    'onehot(1000, key="labels", key_result="labels")'
)

# Evaluation preprocessing pipeline  
config.dataset_configs.pp_eval = (
    'decode|'
    'resize_small(256)|'
    'central_crop(224)|'
    'value_range(-1, 1)|'
    'onehot(1000, key="labels", key_result="labels")'
)

config.dataset_configs.shuffle_buffer_size = 250_000
config.dataset_configs.prefetch_to_device = 2
```

This configuration results in:
1. Training: Inception-style crop → horizontal flip → RandAugment → normalize → one-hot labels
2. Evaluation: Resize smaller dimension to 256 → center crop 224 → normalize → one-hot labels

Sources: [scenic/dataset_lib/big_transfer/bit.py:48-218](), [scenic/dataset_lib/big_transfer/builder.py:30-96]()

---

