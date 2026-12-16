<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/deeplab2 · page 3 Model Architecture · fetched 2026-11-24 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [g3doc/projects/axial_deeplab.md](g3doc/projects/axial_deeplab.md)
- [g3doc/projects/max_deeplab.md](g3doc/projects/max_deeplab.md)
- [g3doc/projects/panoptic_deeplab.md](g3doc/projects/panoptic_deeplab.md)
- [g3doc/setup/getting_started.md](g3doc/setup/getting_started.md)
- [g3doc/setup/kitti_step.md](g3doc/setup/kitti_step.md)
- [g3doc/setup/motchallenge_step.md](g3doc/setup/motchallenge_step.md)

</details>



## Introduction and Purpose

This document provides a comprehensive overview of the various model architectures within the DeepLab2 framework. DeepLab2 offers a collection of state-of-the-art architectures for dense pixel labeling tasks, including semantic segmentation, instance segmentation, panoptic segmentation, and video panoptic segmentation.

We'll cover the architectural design, key components, and evolution of the following models:
- Panoptic-DeepLab: A box-free bottom-up approach for panoptic segmentation
- Axial-DeepLab: Enhancing models with axial self-attention
- MaX-DeepLab: End-to-end architecture with mask transformers
- kMaX-DeepLab: Extension of MaX-DeepLab with k-means cross-attention
- Video models: ViP-DeepLab and Motion-DeepLab

For information about data preprocessing, please refer to [Data Pipeline](#4), and for training and evaluation details, see [Training System](#5) and [Evaluation System](#6) respectively.

## Model Architecture Evolution

DeepLab2 builds upon earlier DeepLab models, with each new architecture introducing innovations while preserving strengths from previous iterations.

### Evolution of DeepLab Architectures

```mermaid
graph LR
    subgraph "Legacy"
        DeepLabV3["DeepLabV3<br>- Semantic Segmentation<br>- ASPP module"]
        DeepLabV3Plus["DeepLabV3+<br>- Encoder-decoder structure<br>- Improved boundary"]
    end

    subgraph "CurrentModels"
        PanopticDeepLab["Panoptic-DeepLab<br>- Box-free bottom-up approach<br>- Instance center heatmap<br>- Center regression"]
        AxialDeepLab["Axial-DeepLab<br>- Axial-attention blocks<br>- Position-sensitive attention"]
        MaXDeepLab["MaX-DeepLab<br>- Mask Transformer<br>- End-to-end approach<br>- Dual-path architecture"]
        KMaXDeepLab["kMaX-DeepLab<br>- k-means cross-attention<br>- Cluster-wise argmax"]
        ViPDeepLab["ViP-DeepLab<br>- Video panoptic segmentation<br>- Stitching algorithm<br>- Depth-aware perception"]
        MotionDeepLab["Motion-DeepLab<br>- Video panoptic segmentation<br>- Tracking approach"]
    end

    DeepLabV3 --> DeepLabV3Plus
    DeepLabV3Plus --> PanopticDeepLab
    PanopticDeepLab --> AxialDeepLab
    AxialDeepLab --> MaXDeepLab
    MaXDeepLab --> KMaXDeepLab
    PanopticDeepLab --> ViPDeepLab
    PanopticDeepLab --> MotionDeepLab
```

Sources: [README.md:81-89](), [g3doc/projects/panoptic_deeplab.md:1-21](), [g3doc/projects/axial_deeplab.md:1-15](), [g3doc/projects/max_deeplab.md:1-8]()

## Common Architectural Components

All DeepLab2 architectures share fundamental building blocks that serve as the foundation for their specific designs.

### Component Structure and Relationships

```mermaid
graph TD
    subgraph "DeepLabModel"
        ModelFactory["model_factory.py<br>build_deeplab_model()"]
        
        subgraph "Backbone"
            ResNet["ResNet variants"]
            MobileNet["MobileNetV3"]
            SWideRNet["SWideRNet"]
            AxialResNet["Axial-ResNet"]
        end
        
        subgraph "FeatureProcessing"
            ASPP["ASPP Module"]
            Decoder["Decoder Modules"]
            AxialAttention["Axial-Attention"]
            Transformer["Transformer Modules"]
        end
        
        subgraph "TaskHeads"
            SemanticHead["Semantic Segmentation Head"]
            InstanceHead["Instance Segmentation Head"]
            MaskHead["Mask Prediction Head"]
            DepthHead["Depth Prediction Head"]
        end
        
        subgraph "PostProcessing"
            PanopticFusion["Panoptic Fusion"]
            MaskTransformer["Mask Transformer"]
        end
    end
    
    ModelFactory --> ResNet
    ModelFactory --> MobileNet
    ModelFactory --> SWideRNet
    ModelFactory --> AxialResNet
    
    ResNet --> ASPP
    MobileNet --> ASPP
    SWideRNet --> ASPP
    AxialResNet --> ASPP
    AxialResNet --> AxialAttention
    AxialResNet --> Transformer
    
    ASPP --> Decoder
    AxialAttention --> Decoder
    Transformer --> Decoder
    
    Decoder --> SemanticHead
    Decoder --> InstanceHead
    Decoder --> MaskHead
    Decoder --> DepthHead
    
    SemanticHead --> PanopticFusion
    InstanceHead --> PanopticFusion
    MaskHead --> MaskTransformer
    
    PanopticFusion --> "Final Output"
    MaskTransformer --> "Final Output"
```

Sources: [g3doc/projects/panoptic_deeplab.md:40-82](), [g3doc/projects/axial_deeplab.md:75-108](), [g3doc/projects/max_deeplab.md:47-75]()

### Key Components

1. **Backbone Networks**:
   - **ResNet variants**: ResNet-50, ResNet-50-Beta (Inception stem), Wide-ResNet-41
   - **MobileNetV3**: Efficient models for deployment on edge devices
   - **SWideRNet**: "Scaling Wide ResNets" with different scaling factors
   - **Axial-attention augmented backbones**: For capturing long-range dependencies

2. **Feature Processing**:
   - **ASPP (Atrous Spatial Pyramid Pooling)**: Multi-scale context through dilated convolutions
   - **Axial-attention blocks**: Factorized self-attention for efficient global context
   - **Transformer modules**: For global memory and mask prediction

3. **Task-Specific Heads**:
   - **Semantic segmentation head**: Per-pixel semantic class prediction
   - **Instance segmentation head**: Center heatmap and offset prediction
   - **Mask prediction head**: Direct mask prediction in transformer-based models
   - **Depth prediction head**: For ViP-DeepLab's depth-aware video panoptic segmentation

4. **Post-Processing**:
   - **Panoptic fusion module**: Combines semantic and instance predictions
   - **Mask transformer**: End-to-end prediction without post-processing heuristics

## Panoptic-DeepLab

Panoptic-DeepLab is a box-free approach for panoptic segmentation, combining semantic segmentation with instance segmentation in a unified architecture.

### Panoptic-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone Network<br>(ResNet/MobileNet/SWideRNet)"]
    Backbone --> ASPP["ASPP Module"]
    ASPP --> Decoder["Decoder Module"]
    
    Decoder --> SemanticHead["Semantic Segmentation Head"]
    Decoder --> InstanceHead["Instance Segmentation Head"]
    
    InstanceHead --> CenterHead["Center Prediction Head"]
    InstanceHead --> OffsetHead["Offset Regression Head"]
    
    SemanticHead --> SemanticMap["Semantic Segmentation Map"]
    CenterHead --> CenterMap["Instance Center Heatmap"]
    OffsetHead --> OffsetMap["Center Regression Field"]
    
    SemanticMap --> PanopticFusion["Panoptic Fusion Module"]
    CenterMap --> PanopticFusion
    OffsetMap --> PanopticFusion
    
    PanopticFusion --> Output["Panoptic Segmentation"]
```

Sources: [g3doc/projects/panoptic_deeplab.md:1-21](), [g3doc/projects/panoptic_deeplab.md:40-82]()

### Key Features

1. **Box-free approach**: Unlike two-stage methods that rely on object detection, Panoptic-DeepLab directly predicts semantic and instance segmentation.

2. **Class-agnostic instance segmentation**: Predicts instance centers and offset vectors to group pixels.

3. **Components**:
   - **Backbone**: Various options (ResNet-50, MobileNetV3, Wide-ResNet-41, SWideRNet) with different output strides (16 or 32).
   - **ASPP module**: Captures multi-scale context through parallel dilated convolutions.
   - **Decoder**: Upsamples and refines features.
   - **Semantic head**: Produces semantic segmentation.
   - **Instance head**: Produces center heatmap and offset field.

4. **Panoptic fusion**: Groups pixels to their closest predicted instance centers and merges with semantic segmentation using a majority-vote scheme.

## Axial-DeepLab

Axial-DeepLab builds upon Panoptic-DeepLab by incorporating axial self-attention modules for more effective long-range context modeling.

### Axial-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["CNN Backbone<br>(First Few Stages)"]
    
    Backbone --> AxialBlocks["Axial-Attention Blocks"]
    AxialBlocks --> HeightAtt["Height-Axis Attention"]
    AxialBlocks --> WidthAtt["Width-Axis Attention"]
    
    HeightAtt --> PositionSensitive["Position-Sensitive Self-Attention"]
    WidthAtt --> PositionSensitive
    
    PositionSensitive --> ASPP["ASPP Module"]
    ASPP --> Decoder["Decoder"]
    
    Decoder --> SemanticHead["Semantic Head"]
    Decoder --> InstanceHead["Instance Head"]
    
    SemanticHead --> SemanticMap["Semantic Map"]
    InstanceHead --> CenterMap["Center Heatmap"]
    InstanceHead --> OffsetMap["Offset Field"]
    
    SemanticMap --> PanopticFusion["Panoptic Fusion"]
    CenterMap --> PanopticFusion
    OffsetMap --> PanopticFusion
    
    PanopticFusion --> Output["Panoptic Segmentation"]
```

Sources: [g3doc/projects/axial_deeplab.md:1-24](), [g3doc/projects/axial_deeplab.md:75-108]()

### Key Features

1. **Axial-attention blocks**: Factorizes 2D self-attention into two 1D self-attentions (height-axis and width-axis) to reduce computational complexity while maintaining global receptive fields.

2. **Position-sensitive self-attention**: Captures long-range interactions with precise positional information.

3. **Hybrid CNN-Transformer design**: Uses CNN layers for initial processing, then stacks axial-attention blocks after stride 16 feature maps for better speed-accuracy trade-off.

4. **Backbone options**: Various configurations including Axial-SWideRNet with different scaling factors and MaX-DeepLab backbones.

## MaX-DeepLab

MaX-DeepLab is a fully end-to-end architecture for panoptic segmentation that uses mask transformers to directly predict class-labeled masks.

### MaX-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone<br>(with Axial-Attention)"]
    
    Backbone --> PixelPath["Pixel Path<br>(CNN Decoder)"]
    Backbone --> MemoryPath["Memory Path<br>(Transformer Memory)"]
    
    PixelPath <--> BidirectionalAttention["Bidirectional Attention<br>(4 Types of Attention)"]
    MemoryPath <--> BidirectionalAttention
    
    PixelPath --> PixelFeatures["Pixel-Space Features"]
    MemoryPath --> MemoryFeatures["Memory Features"]
    
    PixelFeatures --> MaskPrediction["Mask Prediction"]
    MemoryFeatures --> ClassPrediction["Class Prediction"]
    
    MaskPrediction --> PQStyleLoss["PQ-Style Loss"]
    ClassPrediction --> PQStyleLoss
    
    MaskPrediction --> Output["Panoptic Segmentation"]
    ClassPrediction --> Output
```

Sources: [g3doc/projects/max_deeplab.md:1-26](), [g3doc/projects/max_deeplab.md:47-75]()

### Key Features

1. **End-to-end approach**: Eliminates hand-designed post-processing like NMS, box prediction, and thing-stuff merging.

2. **Dual-path architecture**:
   - **Pixel path**: CNN-based for local feature processing
   - **Memory path**: Transformer-based for global instance reasoning
   - **Bidirectional attention**: All 4 types of attention between the two paths

3. **Mask transformer**: Directly predicts a set of class-labeled masks through:
   - Memory-pixel cross-attention
   - Transformer class predictions

4. **PQ-style loss**: Trained end-to-end with a panoptic quality inspired loss function.

5. **Model variants**:
   - **MaX-DeepLab-S**: Uses ResNet-50-beta backbone with axial-attention in last stages
   - **MaX-DeepLab-L**: Uses Wide-ResNet-41 with stacked decoder and axial-attention

## kMaX-DeepLab

kMaX-DeepLab extends MaX-DeepLab with k-means cross-attention to further improve the transformer-based panoptic segmentation.

### kMaX-DeepLab Architecture

```mermaid
graph TD
    Input["Input Image"] --> Backbone["Backbone Network"]
    
    Backbone --> PixelPath["Pixel Path<br>(CNN Features)"]
    Backbone --> MemoryPath["Memory Path<br>(Transformer Memory)"]
    
    PixelPath --> PixelFeatures["Pixel Features"]
    MemoryPath --> Clusters["K Memory Clusters"]
    
    PixelFeatures --> KMeansCrossAttention["K-means Cross-Attention"]
    Clusters --> KMeansCrossAttention
    
    KMeansCrossAttention --> ClusterWiseArgmax["Cluster-wise Argmax"]
    
    ClusterWiseArgmax --> MaskPrediction["Mask Prediction"]
    MemoryPath --> ClassPrediction["Class Prediction"]
    
    MaskPrediction --> Output["Panoptic Segmentation"]
    ClassPrediction --> Output
```

Sources: [README.md:34-36]()

### Key Features

1. **K-means cross-attention**: Improves upon vanilla cross-attention with clustering-inspired mechanism.

2. **Cluster-wise argmax**: More effective mask assignment compared to pixel-wise argmax.

3. **End-to-end training**: Maintains the end-to-end nature of MaX-DeepLab while improving quality.

## Video Panoptic Segmentation Models

DeepLab2 extends panoptic segmentation to video with two specialized architectures: ViP-DeepLab and Motion-DeepLab.

### ViP-DeepLab

ViP-DeepLab combines video panoptic segmentation with depth estimation, enabling depth-aware video perception.

```mermaid
graph TD
    Input["Video Frames"] --> Backbone["Backbone Network"]
    
    Backbone --> TemporalFeatures["Temporal Feature Processing"]
    
    TemporalFeatures --> PanopticBranch["Panoptic Branch<br>(PanopticDeepLab)"]
    TemporalFeatures --> DepthBranch["Depth Branch"]
    
    PanopticBranch --> SemanticHead["Semantic Head"]
    PanopticBranch --> InstanceHead["Instance Head"]
    DepthBranch --> DepthHead["Depth Head"]
    
    SemanticHead --> SemanticOutput["Semantic Maps"]
    InstanceHead --> InstanceOutput["Instance Maps"]
    DepthHead --> DepthOutput["Depth Maps"]
    
    SemanticOutput --> StitchingModule["Stitching Algorithm"]
    InstanceOutput --> StitchingModule
    DepthOutput --> StitchingModule
    
    StitchingModule --> Output["Video Panoptic + Depth"]
```

Sources: [README.md:25-26](), [README.md:41]()

### Motion-DeepLab

Motion-DeepLab specializes in video panoptic segmentation with explicit motion modeling for tracking.

```mermaid
graph TD
    Input["Video Frames"] --> Backbone["Backbone Network"]
    
    Backbone --> FrameFeatures["Per-Frame Features"]
    
    FrameFeatures --> PanopticBranch["Panoptic Branch"]
    FrameFeatures --> MotionBranch["Motion Branch"]
    
    PanopticBranch --> SemanticHead["Semantic Head"]
    PanopticBranch --> InstanceHead["Instance Head"]
    MotionBranch --> MotionHead["Motion Head"]
    
    SemanticHead --> SemanticOutput["Semantic Maps"]
    InstanceHead --> InstanceOutput["Instance Maps"]
    MotionHead --> MotionOutput["Motion Vectors"]
    
    SemanticOutput --> TrackingModule["Tracking Module"]
    InstanceOutput --> TrackingModule
    MotionOutput --> TrackingModule
    
    TrackingModule --> Output["Video Panoptic Segmentation"]
```

Sources: [README.md:87]()

## Model Implementation Architecture

The model architectures in DeepLab2 are implemented through a modular design pattern that allows flexible component selection and model configuration.

```mermaid
graph TD
    subgraph "ModelFactory"
        Factory["model_factory.py<br>build_deeplab_model()"]
    end
    
    subgraph "BaseModels"
        PanopticDeepLabModel["PanopticDeepLabModel"]
        MaXDeepLabModel["MaXDeepLabModel"]
        ViPDeepLabModel["ViPDeepLabModel"]
    end
    
    subgraph "Backbones"
        ResNet["ResNet"]
        MobileNet["MobileNetV3"]
        SWideRNet["SWideRNet"]
        AxialResNet["AxialResNet"]
    end
    
    subgraph "Decoders"
        ASPPModule["ASPPModule"]
        PanopticDecoder["PanopticDecoder"]
        TransformerDecoder["TransformerDecoder"]
    end
    
    subgraph "Heads"
        SemanticHead["SemanticPredictionHead"]
        InstanceHead["InstancePredictionHead"]
        MaskHead["MaskPredictionHead"]
        DepthHead["DepthPredictionHead"]
    end
    
    Factory --> PanopticDeepLabModel
    Factory --> MaXDeepLabModel
    Factory --> ViPDeepLabModel
    
    PanopticDeepLabModel --> ResNet
    PanopticDeepLabModel --> MobileNet
    PanopticDeepLabModel --> SWideRNet
    
    MaXDeepLabModel --> AxialResNet
    ViPDeepLabModel --> ResNet
    ViPDeepLabModel --> SWideRNet
    
    PanopticDeepLabModel --> ASPPModule
    PanopticDeepLabModel --> PanopticDecoder
    
    MaXDeepLabModel --> ASPPModule 
    MaXDeepLabModel --> TransformerDecoder
    
    ViPDeepLabModel --> ASPPModule
    ViPDeepLabModel --> PanopticDecoder
    
    PanopticDeepLabModel --> SemanticHead
    PanopticDeepLabModel --> InstanceHead
    
    MaXDeepLabModel --> MaskHead
    
    ViPDeepLabModel --> SemanticHead
    ViPDeepLabModel --> InstanceHead
    ViPDeepLabModel --> DepthHead
```

Sources: [g3doc/setup/getting_started.md:18-29](), [README.md:81-89]()

## Summary

DeepLab2 provides a comprehensive family of architectures for dense pixel labeling tasks, with each model building upon previous innovations:

1. **Panoptic-DeepLab**: A box-free bottom-up approach combining semantic segmentation with instance center prediction.

2. **Axial-DeepLab**: Enhances Panoptic-DeepLab with efficient axial-attention mechanisms for long-range context.

3. **MaX-DeepLab**: First fully end-to-end approach using mask transformers to directly predict class-labeled masks.

4. **kMaX-DeepLab**: Improves MaX-DeepLab with k-means cross-attention for better mask prediction.

5. **Video Extensions**: ViP-DeepLab and Motion-DeepLab extend capabilities to video with depth awareness and motion tracking.

The modular design allows for flexible component selection based on application requirements and computational constraints. For detailed information about each specific architecture, please refer to their dedicated pages:
- [Panoptic-DeepLab](#3.1)
- [Axial-DeepLab](#3.2)
- [MaX-DeepLab](#3.3)
- [kMaX-DeepLab](#3.4)
- [Video Panoptic Segmentation Models](#3.5)

---

