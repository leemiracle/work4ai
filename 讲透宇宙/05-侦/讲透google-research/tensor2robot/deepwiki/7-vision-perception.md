<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/tensor2robot · page 7 Vision & Perception · fetched 2026-11-24 -->

# Vision & Perception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [layers/film_resnet_model.py](layers/film_resnet_model.py)
- [layers/mdn.py](layers/mdn.py)
- [layers/mdn_test.py](layers/mdn_test.py)
- [layers/resnet.py](layers/resnet.py)
- [layers/resnet_test.py](layers/resnet_test.py)
- [layers/spatial_softmax_test.py](layers/spatial_softmax_test.py)
- [layers/tec_test.py](layers/tec_test.py)
- [layers/vision_layers.py](layers/vision_layers.py)
- [meta_learning/meta_policies.py](meta_learning/meta_policies.py)
- [research/grasp2vec/resnet.py](research/grasp2vec/resnet.py)

</details>



This document covers the vision and perception components of the Tensor2Robot framework, focusing on neural network architectures and layers for processing visual inputs in robotics applications. The system provides sophisticated vision models including ResNet architectures with FiLM conditioning, spatial feature extraction, and probabilistic output decoders.

For information about specific ResNet implementations and vision model architectures, see [ResNet & Vision Models](#7.1). For details on vision processing layers and utilities, see [Vision Layers & Utilities](#7.2). For research applications using these vision components, see [BC-Z](#8.1) and [Grasp2Vec](#8.2).

## Core Vision Architecture

The T2R vision system is built around several key components that work together to process visual inputs for robotic control:

```mermaid
graph TB
    subgraph "Input Processing"
        IMG["Input Images<br/>[batch, H, W, C]"]
        PREP["Image Preprocessing<br/>& Augmentation"]
    end
    
    subgraph "Core Vision Models"
        RESNET["resnet_model()<br/>ResNet with FiLM"]
        FILM_GEN["linear_film_generator()<br/>FiLM Conditioning"]
        EMBED["Conditioning Embedding<br/>Language/Task Context"]
    end
    
    subgraph "Feature Extraction"
        CONV_FEAT["Convolutional Features<br/>[batch, h, w, channels]"]
        SPAT_SOFT["BuildSpatialSoftmax()<br/>Feature Point Extraction"]
        FEAT_PTS["Feature Points<br/>[batch, num_features*2]"]
    end
    
    subgraph "Output Processing"
        VISION_LAYERS["BuildImagesToFeaturesModel()<br/>Vision Feature Processing"]
        MDN["MDNDecoder<br/>Probabilistic Outputs"]
        POSE_MODEL["BuildImageFeaturesToPoseModel()<br/>Pose Regression"]
    end
    
    IMG --> PREP
    PREP --> RESNET
    EMBED --> FILM_GEN
    FILM_GEN --> RESNET
    RESNET --> CONV_FEAT
    CONV_FEAT --> SPAT_SOFT
    SPAT_SOFT --> FEAT_PTS
    FEAT_PTS --> POSE_MODEL
    VISION_LAYERS --> MDN
    CONV_FEAT --> VISION_LAYERS
    
    style RESNET fill:#e1f5fe
    style SPAT_SOFT fill:#fff3e0
    style MDN fill:#f3e5f5
```

**Vision Pipeline Architecture**

Sources: [layers/resnet.py:147-209](), [layers/vision_layers.py:29-159](), [layers/mdn.py:127-168](), [layers/spatial_softmax.py]()

## ResNet with FiLM Conditioning

The core vision model in T2R is based on ResNet architectures enhanced with Feature-wise Linear Modulation (FiLM) for conditional processing:

```mermaid
graph LR
    subgraph "FiLM Generation"
        COND_EMB["Conditioning Embedding<br/>Language/Task Context"]
        FILM_GEN["linear_film_generator()"]
        GAMMA_BETA["Gamma/Beta Parameters<br/>Per Block Layer"]
    end
    
    subgraph "ResNet Processing"
        INPUT_IMG["Input Images"]
        INIT_CONV["Initial Convolution<br/>initial_conv"]
        POOL1["Max Pool<br/>initial_max_pool"]
        
        BLOCK1["Block Layer 1<br/>block_layer1"]
        BLOCK2["Block Layer 2<br/>block_layer2"] 
        BLOCK3["Block Layer 3<br/>block_layer3"]
        BLOCK4["Block Layer 4<br/>block_layer4"]
        
        FINAL_POOL["Global Average Pool<br/>final_reduce_mean"]
        DENSE["Dense Layer<br/>final_dense"]
    end
    
    subgraph "FiLM Application"
        FILM_APP["_apply_film()<br/>(1+gamma)*x + beta"]
    end
    
    COND_EMB --> FILM_GEN
    FILM_GEN --> GAMMA_BETA
    
    INPUT_IMG --> INIT_CONV
    INIT_CONV --> POOL1
    POOL1 --> BLOCK1
    BLOCK1 --> BLOCK2
    BLOCK2 --> BLOCK3
    BLOCK3 --> BLOCK4
    BLOCK4 --> FINAL_POOL
    FINAL_POOL --> DENSE
    
    GAMMA_BETA --> FILM_APP
    FILM_APP --> BLOCK1
    FILM_APP --> BLOCK2
    FILM_APP --> BLOCK3
    FILM_APP --> BLOCK4
    
    style FILM_GEN fill:#fff3e0
    style FILM_APP fill:#e8f5e8
```

**ResNet with FiLM Conditioning Flow**

The `resnet_model()` function creates ResNet architectures with optional FiLM conditioning. The `linear_film_generator()` produces conditioning parameters that modulate feature maps at each block layer through the `_apply_film()` function.

Sources: [layers/resnet.py:97-143](), [layers/resnet.py:147-209](), [layers/film_resnet_model.py:108-116](), [layers/film_resnet_model.py:525-629]()

## Vision Feature Extraction Pipeline

The vision layers provide specialized processing for converting images to actionable features:

```mermaid
graph TB
    subgraph "Image Processing"
        IMG["Input Images<br/>[batch, H, W, C]"]
        CONV_BLOCKS["Convolutional Blocks<br/>filter_size, num_blocks"]
        FILM_COND["FiLM Conditioning<br/>film_output_params"]
    end
    
    subgraph "Feature Extraction"
        FEAT_MAPS["Feature Maps<br/>[batch, h, w, num_output_maps]"]
        SPAT_SOFT["BuildSpatialSoftmax()<br/>spatial_softmax"]
        FEAT_PTS["Feature Points<br/>[batch, num_output_maps*2]"]
    end
    
    subgraph "Pose Regression"
        AUX_INPUT["Auxiliary Input<br/>Robot Configuration"]
        CONCAT["Concatenation"]
        FC_LAYERS["FC Layers<br/>hidden_dim, num_layers"]
        POSE_OUT["Pose Output<br/>[batch, num_outputs]"]
        AUX_OUT["Auxiliary Output<br/>[batch, aux_output_dim]"]
    end
    
    IMG --> CONV_BLOCKS
    FILM_COND --> CONV_BLOCKS
    CONV_BLOCKS --> FEAT_MAPS
    FEAT_MAPS --> SPAT_SOFT
    SPAT_SOFT --> FEAT_PTS
    
    FEAT_PTS --> CONCAT
    AUX_INPUT --> CONCAT
    CONCAT --> FC_LAYERS
    FC_LAYERS --> POSE_OUT
    FEAT_PTS --> AUX_OUT
    
    style SPAT_SOFT fill:#fff3e0
    style FC_LAYERS fill:#e1f5fe
```

**Vision Feature Extraction Architecture**

The `BuildImagesToFeaturesModel()` processes images through convolutional blocks with optional FiLM conditioning, followed by spatial softmax for feature point extraction. The `BuildImageFeaturesToPoseModel()` then regresses from feature points to pose outputs.

Sources: [layers/vision_layers.py:29-159](), [layers/vision_layers.py:276-351](), [layers/spatial_softmax.py]()

## Spatial Softmax and Feature Points

Spatial softmax is a key component that converts convolutional feature maps into spatial attention and feature point coordinates:

| Component | Function | Input Shape | Output Shape |
|-----------|----------|-------------|--------------|
| `BuildSpatialSoftmax()` | Attention mechanism | `[batch, h, w, channels]` | `[batch, channels*2]` |
| Feature Points | Spatial coordinates | Feature maps | `[x1, x2, ..., xN, y1, y2, ..., yN]` |
| Softmax | Attention weights | Feature maps | `[batch, h, w, channels]` |

The spatial softmax layer computes expected feature locations by:
1. Applying softmax over spatial dimensions for each channel
2. Computing weighted average of spatial coordinates
3. Outputting concatenated (x, y) coordinates for each feature channel

Sources: [layers/vision_layers.py:154-156](), [layers/spatial_softmax.py]()

## Mixture Density Networks

For probabilistic outputs, T2R includes MDN (Mixture Density Network) decoders that predict mixture distributions:

```mermaid
graph LR
    subgraph "MDN Components"
        INPUT["Input Features"]
        PARAMS["predict_mdn_params()"]
        ALPHAS["Mixture Weights<br/>alphas"]
        MUS["Component Means<br/>mus"]
        SIGMAS["Component Std Dev<br/>sigmas"]
    end
    
    subgraph "Distribution Construction"
        MIX_DIST["Categorical Distribution<br/>mixture_distribution"]
        COMP_DIST["MultivariateNormalDiag<br/>components_distribution"]
        GM["MixtureSameFamily<br/>Gaussian Mixture"]
    end
    
    subgraph "Output Processing"
        MODE["gaussian_mixture_approximate_mode()"]
        SAMPLE["Distribution Sampling"]
        LOSS["Negative Log Likelihood"]
    end
    
    INPUT --> PARAMS
    PARAMS --> ALPHAS
    PARAMS --> MUS
    PARAMS --> SIGMAS
    
    ALPHAS --> MIX_DIST
    MUS --> COMP_DIST
    SIGMAS --> COMP_DIST
    
    MIX_DIST --> GM
    COMP_DIST --> GM
    
    GM --> MODE
    GM --> SAMPLE
    GM --> LOSS
    
    style GM fill:#f3e5f5
    style MODE fill:#e8f5e8
```

**MDN Architecture and Processing**

The `MDNDecoder` class provides an object-oriented interface for creating mixture density networks. It uses `predict_mdn_params()` to generate distribution parameters and `get_mixture_distribution()` to construct the mixture model.

Sources: [layers/mdn.py:75-115](), [layers/mdn.py:127-168](), [layers/mdn.py:30-73](), [layers/mdn.py:117-125]()

## Integration with Meta-Learning

The vision system integrates closely with meta-learning policies for fast adaptation to new visual tasks:

```mermaid
graph TB
    subgraph "Meta-Learning Policies"
        MAML_CEM["MAMLCEMPolicy"]
        MAML_REG["MAMLRegressionPolicy"]
        SCHEDULED["ScheduledExplorationMAMLRegressionPolicy"]
    end
    
    subgraph "Vision Processing"
        STATE["Visual State<br/>Image Observations"]
        PACK_FEAT["pack_features()"]
        VISION_NET["Vision Network<br/>ResNet + FiLM"]
        FEAT_OUT["Feature Output"]
    end
    
    subgraph "Meta-Learning Integration"
        PREV_EP["Previous Episode Data<br/>Demonstration/Context"]
        ADAPT["adapt() Method"]
        PRED["Predictor.predict()"]
        ACTION["Action Output"]
    end
    
    STATE --> PACK_FEAT
    PREV_EP --> PACK_FEAT
    PACK_FEAT --> VISION_NET
    VISION_NET --> FEAT_OUT
    FEAT_OUT --> PRED
    PRED --> ACTION
    
    PREV_EP --> ADAPT
    ADAPT --> MAML_CEM
    ADAPT --> MAML_REG
    ADAPT --> SCHEDULED
    
    style VISION_NET fill:#e1f5fe
    style ADAPT fill:#fff3e0
```

**Meta-Learning Integration with Vision**

Meta-learning policies like `MAMLCEMPolicy` and `MAMLRegressionPolicy` use vision networks to process visual states. The `pack_features()` method combines current observations with previous episode data for conditioning.

Sources: [meta_learning/meta_policies.py:40-95](), [meta_learning/meta_policies.py:98-133](), [meta_learning/meta_policies.py:167-202]()

## Research Applications

The vision system supports several research applications:

| Application | Vision Components | Key Features |
|-------------|------------------|--------------|
| **Grasp2Vec** | Modified ResNet50 | Spatial features, grasp embeddings |
| **BC-Z** | ResNet + FiLM | Language conditioning, behavior cloning |
| **VRGripper** | Meta-learning vision | Simulation environment, fast adaptation |

The `get_resnet50_spatial()` function in Grasp2Vec provides spatial features before global pooling, while BC-Z uses FiLM conditioning for language-guided manipulation.

Sources: [research/grasp2vec/resnet.py:537-559](), [research/grasp2vec/resnet.py:505-535]()

## Vision Layer Utilities

Additional utilities support the vision pipeline:

- **High-Resolution Processing**: `BuildImagesToFeaturesModelHighRes()` combines features from multiple resolutions
- **FiLM Parameter Generation**: `BuildFILMParams()` creates conditioning parameters from embeddings
- **Bias Transformation**: Learnable bias variables for improved adaptation
- **Normalization Options**: Support for batch norm, layer norm, and custom normalizers

Sources: [layers/vision_layers.py:184-274](), [layers/vision_layers.py:161-182](), [layers/vision_layers.py:324-328]()

---

