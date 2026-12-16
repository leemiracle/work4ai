<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/big_vision · extra page MLP-Mixer · fetched 2026-11-24 -->

# MLP-Mixer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [big_vision/configs/mlp_mixer_i1k.py](big_vision/configs/mlp_mixer_i1k.py)
- [big_vision/models/mlp_mixer.py](big_vision/models/mlp_mixer.py)
- [big_vision/optax_test.py](big_vision/optax_test.py)
- [big_vision/requirements.txt](big_vision/requirements.txt)

</details>



This page documents the MLP-Mixer model architecture and its implementation in the Big Vision repository. MLP-Mixer is an all-MLP approach for computer vision that eschews both convolutions and attention mechanisms in favor of per-location and cross-location MLPs. For information about other model architectures like Vision Transformer (ViT), see [Vision Transformer (ViT)](#2.2.1).

## 1. Overview

MLP-Mixer is a simple yet effective architecture for image classification that relies entirely on multi-layer perceptrons (MLPs) for mixing spatial and channel information. Unlike convolutional neural networks (CNNs) which use local receptive fields, or Vision Transformers which use self-attention, MLP-Mixer splits the mixing operation into two components that operate on different dimensions of the data: one for mixing spatial (token) information and one for mixing feature (channel) information.

**MLP-Mixer Architecture Overview**

```mermaid
flowchart TD
    subgraph "MLP-Mixer"
        Input["Input Image"] --> PatchEmbed["Patch Embedding\n(Conv2D)"]
        PatchEmbed --> Tokens["Token Sequence\nRearrange patches"]
        Tokens --> MixerBlock1["Mixer Block 1"]
        MixerBlock1 --> MixerBlock2["Mixer Block 2"]
        MixerBlock2 --> MixerBlockN["Mixer Block N"]
        MixerBlockN --> LN["Layer Norm"]
        LN --> GAP["Global Average Pooling"]
        GAP --> Head["Classification Head\n(Optional)"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:58-84]()

## 2. Architecture Components

### 2.1. Core Building Blocks

MLP-Mixer consists of several key components that work together:

**MLP Block**

The basic building block is a simple multi-layer perceptron with two dense layers and a GELU activation function:

```mermaid
flowchart LR
    subgraph "MlpBlock"
        Input["Input"] --> Dense1["Dense(mlp_dim)"]
        Dense1 --> GELU["GELU Activation"]
        GELU --> Dense2["Dense(output_dim)"]
        Dense2 --> Output["Output"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:30-37]()

**Mixer Block**

The Mixer Block combines token mixing (processing across spatial dimensions) and channel mixing (processing feature dimensions) operations:

```mermaid
flowchart TD
    subgraph "MixerBlock"
        Input["Input Tokens"] --> LN1["Layer Norm"]
        LN1 --> Transpose1["Transpose(1,2)"]
        Transpose1 --> TokenMLP["MlpBlock\n(Token Mixing)"]
        TokenMLP --> Transpose2["Transpose(1,2)"]
        Transpose2 --> SD1["Stochastic Depth"]
        SD1 --> Add1["+"]
        Input --> Add1
        Add1 --> LN2["Layer Norm"]
        LN2 --> ChannelMLP["MlpBlock\n(Channel Mixing)"]
        ChannelMLP --> SD2["Stochastic Depth"]
        SD2 --> Add2["+"]
        Add1 --> Add2
        Add2 --> Output["Output Tokens"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:40-55]()

### 2.2. Full Architecture

The complete MLP-Mixer model has the following structure:

```mermaid
classDiagram
    class MlpMixer {
        patch_size: Tuple[int, int]
        num_classes: Optional[int]
        num_blocks: int
        hidden_dim: int
        tokens_mlp_dim: int
        channels_mlp_dim: int
        stoch_depth: float
        __call__(image, train=False)
    }
    
    class MixerBlock {
        tokens_mlp_dim: int
        channels_mlp_dim: int
        drop_p: float
        __call__(x, train=False)
    }
    
    class MlpBlock {
        mlp_dim: int
        __call__(x)
    }
    
    MlpMixer --> MixerBlock : uses
    MixerBlock --> MlpBlock : uses for token_mixing
    MixerBlock --> MlpBlock : uses for channel_mixing
```

Sources: [big_vision/models/mlp_mixer.py:30-84]()

### 2.3. Implementation Details

- **Patch Embedding**: The model first splits the input image into patches and linearly projects them to create token embeddings. This is implemented as a convolutional layer with kernel and stride sizes equal to the patch size.
- **Token Processing**: Rearranges the patches into a sequence of tokens.
- **Mixer Blocks**: A sequence of MixerBlocks processes the tokens.
- **Stochastic Depth**: Implements the stochastic depth regularization technique, where layers are randomly skipped during training with increasing probability with depth.
- **Global Average Pooling**: Averages all tokens to create a final representation.
- **Classification Head**: An optional linear layer for classification tasks.

Sources: [big_vision/models/mlp_mixer.py:58-84]()

## 3. Model Variants

MLP-Mixer comes in several variants with different capacity levels:

| Variant | Hidden Dimension | Number of Blocks | Channels MLP Dimension | Tokens MLP Dimension |
|---------|------------------|------------------|------------------------|----------------------|
| S/16    | 512              | 8                | 2048                   | 256                  |
| B/16    | 768              | 12               | 3072                   | 384                  |
| L/16    | 1024             | 24               | 4096                   | 512                  |
| H/16    | 1280             | 32               | 5120                   | 640                  |

The number after the slash (e.g., "/16") indicates the patch size. For example, B/16 is the base model with 16×16 patches.

Sources: [big_vision/models/mlp_mixer.py:87-122]()

## 4. Model Factory and Instantiation

The codebase provides a factory function `Model()` that makes it easy to create MLP-Mixer variants. It accepts a variant string like "B/16" and automatically configures the appropriate hyperparameters:

```mermaid
flowchart LR
    subgraph "Model Factory Function"
        Input["Model(variant='B/16')"] --> ParseVariant["Parse 'B/16' into\nmodel_size='B' and patch='16'"]
        ParseVariant --> LookupConfig["Look up config values\nfor model_size"]
        LookupConfig --> CreateModel["Create MlpMixer\nwith appropriate parameters"]
        CreateModel --> ReturnModel["Return configured model"]
    end
```

Sources: [big_vision/models/mlp_mixer.py:87-124]()

## 5. Checkpoint Loading

The repository includes functionality to load pre-trained MLP-Mixer checkpoints, with support for canonical paper checkpoints:

- B-i1k/16: Mixer-B-16 trained on ImageNet-1k
- L-i1k/16: Mixer-L-16 trained on ImageNet-1k
- B-i21k/16: Mixer-B-16 trained on ImageNet-21k
- L-i21k/16: Mixer-L-16 trained on ImageNet-21k

The loading process handles conversion of checkpoint formats and supports partial loading with the `dont_load` parameter.

Sources: [big_vision/models/mlp_mixer.py:127-169]()

## 6. Configuration Example

The repository includes a ready-to-use configuration for training MLP-Mixer-B/16 on the ImageNet-1k dataset:

```mermaid
flowchart TD
    subgraph "MLP-Mixer Training Configuration"
        Config["mlp_mixer_i1k.py"] --> ModelConfig["Model Configuration\n- variant: B/16\n- stoch_depth: 0.1"]
        Config --> DataConfig["Data Configuration\n- dataset: imagenet2012\n- batch_size: 4096"]
        Config --> PreprocessingConfig["Preprocessing Pipeline\n- decode_jpeg_and_inception_crop(224)\n- flip_lr\n- randaug(2,15)\n- value_range(-1, 1)"]
        Config --> OptimizationConfig["Optimization\n- optax_name: scale_by_adam\n- lr: 0.001\n- wd: 1e-4\n- grad_clip_norm: 1.0"]
        Config --> ScheduleConfig["Schedule\n- linear decay\n- warmup_steps: 10,000"]
        Config --> EvalConfig["Evaluation\n- on train, validation, imagenet_v2"]
    end
```

With this configuration, MLP-Mixer-B/16 achieves 76.3% top-1 accuracy on ImageNet-1k validation set when trained for 300 epochs on TPU v3-128.

Sources: [big_vision/configs/mlp_mixer_i1k.py:15-120]()

## 7. Usage

To train MLP-Mixer using the provided configuration:

```
big_vision.train \
    --config big_vision/configs/mlp_mixer_i1k.py \
    --workdir gs://[your_bucket]/big_vision/experiment_name
```

For a shorter training run (60 epochs), you can use the `mode=gpu8` parameter, which is expected to achieve around 70.5% accuracy.

Sources: [big_vision/configs/mlp_mixer_i1k.py:15-120]()

---

