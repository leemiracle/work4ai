<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/noisystudent · page 7 EfficientNet Architecture · fetched 2026-11-24 -->

# EfficientNet Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [efficientnet_builder.py](efficientnet_builder.py)
- [efficientnet_model.py](efficientnet_model.py)

</details>



## Purpose and Scope

This document provides technical documentation of the EfficientNet model architecture implementation used in the Noisy Student Training framework. It covers the model's core components, compound scaling strategy, and how different model variants are constructed from a shared base architecture.

For information about training EfficientNet models with Noisy Student, see [Core Concepts](#3). For model variant-specific scaling parameters, see [Model Variants and Scaling](#7.1). For detailed documentation of the MBConv block implementation, see [MBConv Blocks and Architecture](#7.2).

## Architecture Overview

EfficientNet is a family of convolutional neural networks that uses a compound scaling method to uniformly scale network width, depth, and resolution. The implementation in this repository is defined across two primary modules:

- [efficientnet_builder.py]() - Provides model configuration, parameter lookup, and construction logic
- [efficientnet_model.py]() - Implements the core architecture components including blocks and the full model

The architecture follows a mobile-optimized design based on Mobile Inverted Residual Bottleneck (MBConv) blocks with Squeeze-and-Excitation (SE) optimization.

**Sources:** [efficientnet_builder.py:1-214](), [efficientnet_model.py:1-506]()

## Model Variant Configuration System

The codebase supports nine EfficientNet variants (B0 through B7, plus L2), each defined by four scaling parameters. The `efficientnet_params()` function serves as a lookup table that returns the appropriate configuration for each model variant.

```mermaid
graph TB
    subgraph "Model Variant Lookup"
        efficientnet_params["efficientnet_params()"]
        B0["'efficientnet-b0'<br/>Returns: (1.0, 1.0, 224, 0.2)"]
        B1["'efficientnet-b1'<br/>Returns: (1.0, 1.1, 240, 0.2)"]
        B7["'efficientnet-b7'<br/>Returns: (2.0, 3.1, 600, 0.5)"]
        L2["'efficientnet-l2'<br/>Returns: (4.3, 5.3, 800, 0.5)"]
    end
    
    subgraph "Parameter Tuple Structure"
        width["Width Coefficient<br/>Scales channel counts"]
        depth["Depth Coefficient<br/>Scales layer repetitions"]
        resolution["Input Resolution<br/>Image size"]
        dropout["Dropout Rate<br/>Regularization"]
    end
    
    efficientnet_params --> B0
    efficientnet_params --> B1
    efficientnet_params --> B7
    efficientnet_params --> L2
    
    B0 --> width
    B0 --> depth
    B0 --> resolution
    B0 --> dropout
```

**Model Variant Parameters Table**

| Model Variant | Width Coefficient | Depth Coefficient | Resolution | Dropout Rate |
|---------------|-------------------|-------------------|------------|--------------|
| efficientnet-b0 | 1.0 | 1.0 | 224 | 0.2 |
| efficientnet-b1 | 1.0 | 1.1 | 240 | 0.2 |
| efficientnet-b2 | 1.1 | 1.2 | 260 | 0.3 |
| efficientnet-b3 | 1.2 | 1.4 | 300 | 0.3 |
| efficientnet-b4 | 1.4 | 1.8 | 380 | 0.4 |
| efficientnet-b5 | 1.6 | 2.2 | 456 | 0.4 |
| efficientnet-b6 | 1.8 | 2.6 | 528 | 0.5 |
| efficientnet-b7 | 2.0 | 3.1 | 600 | 0.5 |
| efficientnet-l2 | 4.3 | 5.3 | 800 | 0.5 |

**Sources:** [efficientnet_builder.py:31-46]()

## Global and Block Configuration

The architecture uses two named tuples to encapsulate configuration parameters:

### GlobalParams

`GlobalParams` defines model-wide settings that apply to all layers. It is instantiated by the `efficientnet()` function and controls batch normalization, regularization, and scaling behavior.

**Key Fields:**
- `width_coefficient` - Multiplier for channel dimensions
- `depth_coefficient` - Multiplier for layer repetitions
- `stochastic_depth_rate` - Stochastic depth regularization rate (default 0.2)
- `dropout_rate` - Final layer dropout rate
- `batch_norm_momentum` - BatchNorm momentum (default 0.99)
- `batch_norm_epsilon` - BatchNorm epsilon (default 1e-3)
- `relu_fn` - Activation function (default `tf.nn.swish`)
- `num_classes` - Output dimension (default 1000)

**Sources:** [efficientnet_model.py:46-52](), [efficientnet_builder.py:137-148]()

### BlockArgs

`BlockArgs` defines the configuration for individual MBConv blocks. Each block specification is encoded as a string and decoded by the `BlockDecoder` class.

**Key Fields:**
- `kernel_size` - Depthwise convolution kernel size
- `num_repeat` - Number of times to repeat this block
- `input_filters` - Number of input channels
- `output_filters` - Number of output channels
- `expand_ratio` - Expansion ratio for inverted bottleneck
- `se_ratio` - Squeeze-Excitation reduction ratio
- `strides` - Spatial stride [height, width]
- `id_skip` - Whether to use skip connections

**Sources:** [efficientnet_model.py:57-63](), [efficientnet_builder.py:66-75]()

## Block String Encoding

The base architecture is defined using a compact string notation that encodes block parameters. The `BlockDecoder` class parses these strings into `BlockArgs` objects.

**Base Architecture Block Strings:**

| Block String | Decoded Parameters |
|--------------|-------------------|
| `r1_k3_s11_e1_i32_o16_se0.25` | 1 repeat, kernel=3×3, stride=1×1, expand=1, in=32, out=16, SE=0.25 |
| `r2_k3_s22_e6_i16_o24_se0.25` | 2 repeats, kernel=3×3, stride=2×2, expand=6, in=16, out=24, SE=0.25 |
| `r2_k5_s22_e6_i24_o40_se0.25` | 2 repeats, kernel=5×5, stride=2×2, expand=6, in=24, out=40, SE=0.25 |
| `r3_k3_s22_e6_i40_o80_se0.25` | 3 repeats, kernel=3×3, stride=2×2, expand=6, in=40, out=80, SE=0.25 |
| `r3_k5_s11_e6_i80_o112_se0.25` | 3 repeats, kernel=5×5, stride=1×1, expand=6, in=80, out=112, SE=0.25 |
| `r4_k5_s22_e6_i112_o192_se0.25` | 4 repeats, kernel=5×5, stride=2×2, expand=6, in=112, out=192, SE=0.25 |
| `r1_k3_s11_e6_i192_o320_se0.25` | 1 repeat, kernel=3×3, stride=1×1, expand=6, in=192, out=320, SE=0.25 |

For small image datasets (when `FLAGS.small_image_model` is True), blocks 1 and 2 are modified to use stride=1×1 instead of stride=2×2 to avoid excessive downsampling.

**Sources:** [efficientnet_builder.py:128-136](), [efficientnet_builder.py:49-93]()

## Compound Scaling Functions

The architecture applies compound scaling to the base configuration using two key functions:

### round_filters()

Scales the number of filters (channels) based on the width coefficient while ensuring the result is divisible by the depth divisor (default 8).

**Algorithm:**
1. Multiply base filter count by `width_coefficient`
2. Round to nearest multiple of `depth_divisor`
3. Ensure result doesn't decrease by more than 10%

```
new_filters = max(min_depth, int(filters * width + divisor/2) // divisor * divisor)
```

**Sources:** [efficientnet_model.py:119-135]()

### round_repeats()

Scales the number of block repetitions based on the depth coefficient.

**Algorithm:**
```
new_repeats = ceil(depth_coefficient * base_repeats)
```

**Sources:** [efficientnet_model.py:138-143]()

## Model Construction Pipeline

The model building process flows through several stages, from parameter selection to final model instantiation:

```mermaid
graph TD
    subgraph "Entry Point"
        build_model["build_model()<br/>(efficientnet_builder.py)"]
    end
    
    subgraph "Parameter Retrieval"
        get_model_params["get_model_params()"]
        efficientnet_params_fn["efficientnet_params()"]
        efficientnet_fn["efficientnet()"]
    end
    
    subgraph "Configuration Objects"
        blocks_args["blocks_args: List[BlockArgs]<br/>Base block configuration"]
        global_params["global_params: GlobalParams<br/>Model-wide settings"]
    end
    
    subgraph "Model Construction"
        Model_class["Model()<br/>(efficientnet_model.py)"]
        Model_build["Model._build()"]
    end
    
    subgraph "Layer Creation"
        conv_stem["_conv_stem: Conv2D<br/>Initial 3x3 conv, stride 2"]
        blocks["_blocks: List[MBConvBlock]<br/>Scaled MBConv blocks"]
        conv_head["_conv_head: Conv2D<br/>1x1 conv to 1280 channels"]
        fc["_fc: Dense<br/>Final classification layer"]
    end
    
    build_model --> get_model_params
    get_model_params --> efficientnet_params_fn
    get_model_params --> efficientnet_fn
    
    efficientnet_params_fn --> efficientnet_fn
    efficientnet_fn --> blocks_args
    efficientnet_fn --> global_params
    
    blocks_args --> Model_class
    global_params --> Model_class
    
    Model_class --> Model_build
    Model_build --> conv_stem
    Model_build --> blocks
    Model_build --> conv_head
    Model_build --> fc
```

**Sources:** [efficientnet_builder.py:170-213](), [efficientnet_builder.py:153-167](), [efficientnet_model.py:365-444]()

## Architecture Components

### Stem Layer

The stem layer performs initial feature extraction with a single convolutional layer:

- **Type:** 2D Convolution
- **Filters:** `round_filters(32, global_params)` (32 for B0, scaled for larger models)
- **Kernel Size:** 3×3
- **Stride:** 2×2
- **Activation:** Swish (via `relu_fn`)
- **Followed by:** Batch Normalization

**Sources:** [efficientnet_model.py:401-418]()

### MBConv Blocks

The core of the architecture consists of multiple MBConv blocks instantiated from the `MBConvBlock` class. Each block is repeated according to `num_repeat` (scaled by `round_repeats()`), with the first instance handling stride and filter changes.

**Block instantiation logic:**
1. Scale `input_filters` and `output_filters` using `round_filters()`
2. Scale `num_repeat` using `round_repeats()`
3. Create first block with specified stride
4. Create remaining repeats with stride=[1,1] and updated input filters

**Sources:** [efficientnet_model.py:367-392]()

### Head Layer

The head layer transforms spatial features into class logits:

- **Conv Head:** 1×1 convolution to `round_filters(1280, global_params)` channels
- **Global Average Pooling:** Spatial dimensions → single value per channel
- **Dropout:** Optional regularization at rate specified by `global_params.dropout_rate`
- **Dense Layer:** Final classification to `num_classes` outputs

**Sources:** [efficientnet_model.py:420-444](), [efficientnet_model.py:496-504]()

## Model Forward Pass

The `Model.call()` method implements the forward propagation through the network:

```mermaid
graph TD
    input["Input Tensor<br/>(batch, H, W, C)"]
    
    stem_conv["Stem: _conv_stem<br/>Conv2D 3x3, stride 2"]
    stem_bn["Stem: _bn0<br/>BatchNorm + Swish"]
    
    blocks_loop["Blocks: Iterate _blocks"]
    block_call["block.call()<br/>MBConvBlock forward"]
    
    head_conv["Head: _conv_head<br/>Conv2D 1x1"]
    head_bn["Head: _bn1<br/>BatchNorm + Swish"]
    head_pool["Head: _avg_pooling<br/>GlobalAveragePooling2D"]
    head_dropout["Head: _dropout<br/>Optional dropout"]
    head_fc["Head: _fc<br/>Dense layer"]
    
    output["Output Logits<br/>(batch, num_classes)"]
    
    input --> stem_conv
    stem_conv --> stem_bn
    stem_bn --> blocks_loop
    blocks_loop --> block_call
    block_call --> blocks_loop
    blocks_loop --> head_conv
    head_conv --> head_bn
    head_bn --> head_pool
    head_pool --> head_dropout
    head_dropout --> head_fc
    head_fc --> output
```

### Stochastic Depth

During training, stochastic depth is applied to MBConv blocks with linearly increasing drop rates:

```
drop_rate_for_block_i = global_stochastic_depth_rate * (i / total_blocks)
```

This regularization technique randomly drops entire blocks during training, improving model robustness.

**Sources:** [efficientnet_model.py:446-505](), [efficientnet_model.py:476-483]()

## Trainable Layer Control

The architecture supports freezing early layers via the `FLAGS.fix_layer_num` parameter:

- **`fix_layer_num = -1`:** All layers trainable (default)
- **`fix_layer_num = N`:** Layers 0 to N-1 are frozen, layers N onwards are trainable

This is applied during block construction in `_build()` and during forward passes in `call()`.

**Sources:** [efficientnet_model.py:383](), [efficientnet_model.py:410](), [efficientnet_model.py:463](), [efficientnet_model.py:482]()

## Batch Normalization

The architecture uses a custom TPU-optimized batch normalization implementation via `utils.TpuBatchNormalization`. All batch normalization layers are created through the `batchnorm()` factory function, which wraps the utility class.

**Configuration:**
- **Momentum:** 0.99 (from `GlobalParams`)
- **Epsilon:** 1e-3 (from `GlobalParams`)
- **Cross-replica averaging:** Enabled for TPU training

**Sources:** [efficientnet_model.py:68-70](), [efficientnet_builder.py:137-148]()

## Weight Initialization

The model uses custom initialization schemes optimized for efficient training:

### Convolutional Layers

Uses fan-out variance scaling with normal distribution:

```
stddev = sqrt(2.0 / fan_out)
where fan_out = kernel_height * kernel_width * out_filters
```

**Sources:** [efficientnet_model.py:74-95]()

### Dense Layers

Uses uniform distribution based on input dimension:

```
init_range = 1.0 / sqrt(input_dim)
weights ~ Uniform(-init_range, init_range)
```

**Sources:** [efficientnet_model.py:98-116]()

## Model Endpoints

The `Model` class populates an `endpoints` dictionary during the forward pass, providing access to intermediate activations:

**Key Endpoints:**
- `'stem'` - Output of stem layer
- `'block_{i}'` - Output of i-th block
- `'reduction_{j}'` - Output at j-th spatial reduction
- `'block_{i}/expansion_output'` - Intermediate expansion tensor in block i
- `'global_pool'` - Pre-classification pooled features
- `'head'` - Final logits

These endpoints are useful for feature extraction, visualization, and transfer learning.

**Sources:** [efficientnet_model.py:458-504]()

---

