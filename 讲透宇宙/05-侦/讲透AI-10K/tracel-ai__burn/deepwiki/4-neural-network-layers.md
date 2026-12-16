<!-- source: DeepWiki mcp.deepwiki.com · repo tracel-ai/burn · page 4 Neural Network Layers · fetched 2026-11-19 -->

# Neural Network Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [burn-book/src/building-blocks/module.md](burn-book/src/building-blocks/module.md)
- [crates/burn-backend-tests/tests/tensor/float/activation/mod.rs](crates/burn-backend-tests/tests/tensor/float/activation/mod.rs)
- [crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs](crates/burn-backend-tests/tests/tensor/float/activation/threshold.rs)
- [crates/burn-nn/Cargo.toml](crates/burn-nn/Cargo.toml)
- [crates/burn-nn/src/activation/activation_wrapper.rs](crates/burn-nn/src/activation/activation_wrapper.rs)
- [crates/burn-nn/src/activation/mod.rs](crates/burn-nn/src/activation/mod.rs)
- [crates/burn-nn/src/activation/threshold.rs](crates/burn-nn/src/activation/threshold.rs)
- [crates/burn-nn/src/initializer.rs](crates/burn-nn/src/initializer.rs)
- [crates/burn-nn/src/lib.rs](crates/burn-nn/src/lib.rs)
- [crates/burn-nn/src/loss/mod.rs](crates/burn-nn/src/loss/mod.rs)
- [crates/burn-nn/src/modules/identity.rs](crates/burn-nn/src/modules/identity.rs)
- [crates/burn-nn/src/modules/mod.rs](crates/burn-nn/src/modules/mod.rs)
- [crates/burn-nn/src/modules/norm/normalization_wrapper.rs](crates/burn-nn/src/modules/norm/normalization_wrapper.rs)
- [crates/burn-tensor/src/tensor/activation/base.rs](crates/burn-tensor/src/tensor/activation/base.rs)
- [crates/burn/tests/initializer_memory.rs](crates/burn/tests/initializer_memory.rs)

</details>





## Purpose and Scope

This document covers the neural network layer components available in Burn's `burn-nn` crate [crates/burn-nn/src/lib.rs:1-20](). It explains the module system for composing layers, the configuration pattern for initializing them, and the comprehensive set of built-in layers including linear transformations, normalization, convolutions, pooling, recurrent networks, transformers, and loss functions [crates/burn-nn/src/modules/mod.rs:1-49]().

As a parent overview, this page introduces high-level concepts and links to detailed child pages:
- For activation function architecture and the `ActivationConfig`/`Activation` enum system, see [Activation Functions](#4.1).
- For backend-level operations that power convolution, pooling, unfold/fold, multi-head attention, cross-attention, and interpolation layers, see [Convolution, Pooling, and Attention](#4.2).
- For normalization layers (`BatchNorm`, `LayerNorm`, `GroupNorm`, `RMSNorm`, `InstanceNorm`, `LocalResponseNorm`), embedding layers, positional encoding, dropout, pixel shuffle, and transformer building blocks, see [Normalization, Embedding, and Positional Encoding](#4.3).
- For objective functions (`CrossEntropy`, `MSE`, `Huber`, `BinaryCrossEntropy`, `LpLoss`, `CTC`, `RNNT`) and recurrent modules (`LSTM`, `GRU`), see [Loss Functions](#4.4).

For information about the general Module system including the `Module` derive macro, parameter management with `Param<Tensor>`, and visitor/mapper patterns, see [Module System](#2.4).

Sources: [crates/burn-nn/src/lib.rs:1-20](), [crates/burn-nn/src/modules/mod.rs:1-49]().

## Module System for Neural Network Layers

Neural network layers in Burn are implemented using the `Module` derive macro, which transforms structs into containers of parameters and submodules [burn-book/src/building-blocks/module.md:3-31](), allowing flexible forward pass methods.

### Module Derive and Parameter Management

Parameters are typically stored as `Param<Tensor<D>>` to be trainable with unique IDs. Non-trainable tensors can be stored with disabled gradients or as plain `Tensor<D>` for constant values. This enables flexible parameter management within layers, e.g., weights and biases, learned embeddings, or fixed constants [crates/burn-nn/src/modules/norm/group.rs:45-58]().

Sources: [burn-book/src/building-blocks/module.md:3-167](), [crates/burn-nn/src/modules/norm/group.rs:45-58]().

### Layer Initialization and Composition Workflow

Layer configurations use the `Config` derive macro to declare hyperparameters and provide the `init` method for instantiating layers on devices with parameters initialized accordingly [crates/burn-nn/src/modules/norm/group.rs:16-30](). For example, `GroupNormConfig` specifies group count and epsilon, creating a `GroupNorm` module with optional affine parameters [crates/burn-nn/src/modules/norm/group.rs:77-104](). This modular approach supports easy layer composition into larger modules, such as transformer blocks and feedforward networks.

Title: Layer Initialization and Composition Flow
```mermaid
graph TB
    subgraph "User_Code"
        UserCode["GroupNormConfig"]
    end

    subgraph "Initialization"
        InitMethod["init(device)"]
        Initializer["Initializer::Ones / Zeros"]
        ModuleInstance["GroupNorm"]
    end

    subgraph "Module_Internals"
        Weights["gamma: Param<Tensor<1>>"]
        Bias["beta: Option<Param<Tensor<1>>>"]
        Forward["forward<const D: usize>"]
    end

    subgraph "Higher_Level_Composition"
        ParentModule["PositionWiseFeedForward"]
        Child1["LinearConfig::init"]
        Child2["Gelu"]
        Child3["LinearConfig::init"]
    end

    UserCode --> InitMethod
    InitMethod --> Initializer
    Initializer --> ModuleInstance

    ModuleInstance --> Weights
    ModuleInstance --> Bias
    ModuleInstance --> Forward

    ParentModule --> Child1
    ParentModule --> Child2
    ParentModule --> Child3
```

Sources: [burn-book/src/building-blocks/module.md:3-167](), [crates/burn-nn/src/modules/norm/group.rs:16-104]().

### Forward Pass Pattern

Forward passes are implemented as regular methods on modules, rather than trait implementations, allowing flexible input shapes and additional arguments [crates/burn-nn/src/modules/norm/group.rs:119-134](). For example, `GroupNorm::forward` takes a generic rank tensor and computes normalization per group of channels, honoring affine parameters if present [crates/burn-nn/src/modules/norm/group.rs:119-134]().

Sources: [crates/burn-nn/src/modules/norm/group.rs:119-134]().

## Built-in Neural Network Layers

Burn's built-in layers are organized into modules by functionality and accessed via the `burn_nn::modules` namespace [crates/burn-nn/src/modules/mod.rs:1-49]().

### General Layers

Common foundational layers include:

| Burn Layer       | Module Path            | Description                                     |
|------------------|------------------------|------------------------------------------------|
| `Linear`         | `linear::Linear`       | Fully connected linear transformation module   |
| `Embedding`      | `embedding::Embedding` | Token/feature lookup embedding table            |
| `Dropout`        | `dropout::Dropout`     | Regularization by zeroing activations           |
| `Identity`       | `identity::Identity`   | Pass-through layer (no operation)               |
| `CosineSimilarity` | `cosine_similarity::CosineSimilarity`  | Computes pairwise cosine similarity between vectors |
| `PairwiseDistance` | `pairwise_distance::PairwiseDistance`  | Computes L_p distance between input vector pairs [crates/burn-nn/src/modules/pairwise_distance.rs:30-44]() |
| `PixelShuffle`   | `pixel_shuffle::PixelShuffle`        | Rearranges tensor to upscale spatial resolution [crates/burn-nn/src/modules/pixel_shuffle.rs:24-34]() |
| `RNN`            | `rnn::Rnn`             | Recurrent network layers including LSTM and GRU |

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/modules/pairwise_distance.rs:30-44](), [crates/burn-nn/src/modules/pixel_shuffle.rs:24-34]().

### Normalization Layers

Normalization layers are bundled under the `norm` module providing various normalization techniques [crates/burn-nn/src/modules/norm/mod.rs:1-50]():

- **BatchNorm**: Normalization over a mini-batch of samples [crates/burn-nn/src/modules/norm/batch.rs]().
- **LayerNorm**: Normalization across feature dimensions of each sample [crates/burn-nn/src/modules/norm/layer.rs:31-51]().
- **GroupNorm**: Normalization by dividing channels into groups [crates/burn-nn/src/modules/norm/group.rs:32-58]().
- **InstanceNorm**: Normalization per individual sample [crates/burn-nn/src/modules/norm/instance.rs]().
- **RmsNorm**: Root Mean Square normalization over features [crates/burn-nn/src/modules/norm/rms.rs:42-61]().
- **LocalResponseNorm**: Local response normalization across neighborhoods of channels [crates/burn-nn/src/modules/norm/local_response.rs:44-67]().

These layers share a common interface using the `Module` macro and can be swapped via the `Normalization` wrapper enum [crates/burn-nn/src/modules/norm/normalization_wrapper.rs:139-160](). Initialization configs support parameters like epsilon and affine flags [crates/burn-nn/src/modules/norm/group.rs:16-30](), [crates/burn-nn/src/modules/norm/layer.rs:18-29](). For details, see [Normalization, Embedding, and Positional Encoding](#4.3).

Title: Normalization Module Hierarchy
```mermaid
graph LR
    subgraph "Normalization_Enum_System"
        NormalizationConfig["NormalizationConfig"]
        Normalization["Normalization"]
        BatchNorm["BatchNorm"]
        GroupNorm["GroupNorm"]
        InstanceNorm["InstanceNorm"]
        LayerNorm["LayerNorm"]
        RmsNorm["RmsNorm"]
        LocalResponseNorm["LocalResponseNorm"]
    end
    
    NormalizationConfig --> Normalization
    Normalization --> BatchNorm
    Normalization --> GroupNorm
    Normalization --> InstanceNorm
    Normalization --> LayerNorm
    Normalization --> RmsNorm
    Normalization --> LocalResponseNorm
```

Sources: [crates/burn-nn/src/modules/norm/mod.rs:1-50](), [crates/burn-nn/src/modules/norm/group.rs:16-58](), [crates/burn-nn/src/modules/norm/layer.rs:18-51](), [crates/burn-nn/src/modules/norm/rms.rs:14-61](), [crates/burn-nn/src/modules/norm/local_response.rs:9-67](), [crates/burn-nn/src/modules/norm/normalization_wrapper.rs:139-160]().

### Convolution, Pooling, and Interpolation Layers

Spatial feature extraction layers include a variety of convolution and pooling modules:

- **Convolution Modules**: Support for 1D, 2D, 3D convolutions, including regular, deformable, and transposed convolutions [crates/burn-nn/src/modules/conv/]().
- **Pooling Modules**: Max/average pooling layers for downsampling [crates/burn-nn/src/modules/pool/]().
- **Interpolation Modules**: Upsampling via nearest, bilinear, bicubic strategies [crates/burn-nn/src/modules/interpolate/]().
- **Unfold and Fold layers**: Facilitating sliding windows extraction and reconstruction [crates/burn-nn/src/modules/fold/](), [crates/burn-nn/src/modules/unfold/]().

For in-depth explanations, refer to [Convolution, Pooling, and Attention](#4.2).

Sources: [crates/burn-nn/src/modules/mod.rs:7-18]().

### Loss Functions and Recurrent Layers

Burn provides a suite of loss functions to support supervised learning objectives:

| Loss Category   | Examples                                |
|-----------------|---------------------------------------|
| Regression      | `MSELoss`, `HuberLoss`, `LpLoss`      |
| Classification  | `CrossEntropyLoss`, `BinaryCrossEntropyLoss` |
| Sequence        | `CTCLoss`, `RNNTLoss`                  |
| Ranking         | Margin and distance losses            |

Recurrent layers such as LSTM and GRU are implemented as submodules in the recurrent module folder (`rnn`) and are commonly used in sequence modeling tasks [crates/burn-nn/src/modules/rnn/]().

For details, see [Loss Functions](#4.4).

Sources: [crates/burn-nn/src/lib.rs:1-20](), [crates/burn-nn/src/modules/mod.rs:29]().

### Activation Functions

Activation functions are encapsulated in a dedicated module supporting runtime selection using the `ActivationConfig` and `Activation` enum system [crates/burn-nn/src/activation/activation_wrapper.rs:15-180](). Core activations include `ReLU`, `GELU`, `PReLU`, and others.

For a detailed description, see [Activation Functions](#4.1).

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/activation/activation_wrapper.rs:15-180]().

---

## Summary Diagrams: Neural Network Layers to Code Entities

Title: Mapping Neural Network Concepts to burn-nn Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        LinearConcept["Linear Transformation"]
        EmbeddingConcept["Embedding Lookup"]
        ConvPoolConcept["Convolutions and Pooling"]
        NormConcept["Normalization"]
        ActivationConcept["Activation Functions"]
        LossConcept["Loss Functions"]
    end

    subgraph "CodeEntitySpace"
        LinearStruct["burn_nn::modules::linear::Linear"]
        EmbeddingStruct["burn_nn::modules::embedding::Embedding"]
        ConvModule["burn_nn::modules::conv"]
        PoolModule["burn_nn::modules::pool"]
        NormModule["burn_nn::modules::norm::LayerNorm"]
        GroupNormStruct["burn_nn::modules::norm::GroupNorm"]
        RmsNormStruct["burn_nn::modules::norm::RmsNorm"]
        ActivationModule["burn_nn::modules::activation"]
        LossModule["burn_nn::loss"]
    end

    LinearConcept --> LinearStruct
    EmbeddingConcept --> EmbeddingStruct
    ConvPoolConcept --> ConvModule
    ConvPoolConcept --> PoolModule
    NormConcept --> NormModule
    NormConcept --> GroupNormStruct
    NormConcept --> RmsNormStruct
    ActivationConcept --> ActivationModule
    LossConcept --> LossModule
```

Title: Mapping Layer Components to Backend Module Operations
```mermaid
graph TD
    subgraph "LayerAPI"
        ConvLayer["burn_nn::modules::conv::Conv2d"]
        AttnLayer["burn_nn::modules::transformer::MultiHeadAttention"]
        NormLayer["burn_nn::modules::norm::BatchNorm"]
    end

    subgraph "BackendOps"
        ModuleOpsTrait["burn_backend::ops::ModuleOps"]
        Conv2dOp["ModuleOps::conv2d"]
        AttentionOp["ModuleOps::attention_with_logsumexp"]
        BatchNormOp["ModuleOps::batch_norm_train"]
    end

    ConvLayer --> ModuleOpsTrait
    AttnLayer --> ModuleOpsTrait
    NormLayer --> ModuleOpsTrait

    ModuleOpsTrait --> Conv2dOp
    ModuleOpsTrait --> AttentionOp
    ModuleOpsTrait --> BatchNormOp
```

Sources: [crates/burn-nn/src/modules/mod.rs:1-49](), [crates/burn-nn/src/modules/norm/group.rs:32-58]()

---

