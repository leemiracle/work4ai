<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · page 4 Computer Vision Models · fetched 2026-11-19 -->

# Computer Vision Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [official/README.md](official/README.md)
- [research/object_detection/builders/model_builder.py](research/object_detection/builders/model_builder.py)
- [research/object_detection/builders/model_builder_tf2_test.py](research/object_detection/builders/model_builder_tf2_test.py)
- [research/object_detection/core/region_similarity_calculator.py](research/object_detection/core/region_similarity_calculator.py)
- [research/object_detection/core/region_similarity_calculator_test.py](research/object_detection/core/region_similarity_calculator_test.py)
- [research/object_detection/core/target_assigner.py](research/object_detection/core/target_assigner.py)
- [research/object_detection/core/target_assigner_test.py](research/object_detection/core/target_assigner_test.py)
- [research/object_detection/meta_architectures/center_net_meta_arch.py](research/object_detection/meta_architectures/center_net_meta_arch.py)
- [research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py](research/object_detection/meta_architectures/center_net_meta_arch_tf2_test.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch.py](research/object_detection/meta_architectures/deepmac_meta_arch.py)
- [research/object_detection/meta_architectures/deepmac_meta_arch_test.py](research/object_detection/meta_architectures/deepmac_meta_arch_test.py)
- [research/object_detection/models/center_net_hourglass_feature_extractor.py](research/object_detection/models/center_net_hourglass_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_feature_extractor.py](research/object_detection/models/center_net_resnet_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_feature_extractor_tf2_test.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py)
- [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py](research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor_tf2_test.py)
- [research/object_detection/packages/tf2/setup.py](research/object_detection/packages/tf2/setup.py)
- [research/object_detection/protos/center_net.proto](research/object_detection/protos/center_net.proto)
- [research/object_detection/utils/target_assigner_utils.py](research/object_detection/utils/target_assigner_utils.py)
- [research/object_detection/utils/target_assigner_utils_test.py](research/object_detection/utils/target_assigner_utils_test.py)

</details>



This page provides an overview of computer vision model implementations in the TensorFlow Models repository, including object detection, instance segmentation, semantic segmentation, panoptic segmentation, image classification, and video classification models. These models are organized into two main branches: research implementations in `research/object_detection/` and production-ready implementations in `official/vision/`.

For detailed information about specific model types, see:
- Object detection frameworks and models: [Object Detection](#4.1)
- Semantic segmentation models: [Semantic Segmentation](#4.2)
- Panoptic segmentation architectures: [Panoptic Segmentation](#4.3)

For NLP models, see [Natural Language Processing Models](#3). For recommendation models, see [Recommendation Systems](#5).

## Repository Organization

The computer vision models are divided between two main directories with different purposes and maintenance approaches:

**Research Models** (`research/object_detection/`): Implements cutting-edge object detection architectures from research papers. The primary focus is the Object Detection API which provides a flexible framework for training and deploying detection models. The CenterNet meta architecture has the highest importance score (160.20) in this branch.

**Official Models** (`official/vision/`): Contains production-ready, well-tested implementations optimized for performance. These models are maintained by the TensorFlow team with regular updates and are designed for production deployment. This branch has an importance score of 120.42.

Sources: [official/README.md:44-73](), Diagram 5 from context

## Available Models by Task

### Image Classification Models

The official models repository provides several state-of-the-art image classification architectures:

| Model | Paper Reference | Location |
|-------|----------------|----------|
| ResNet | [Deep Residual Learning](https://arxiv.org/abs/1512.03385) | `official/vision/` |
| ResNet-RS | [Revisiting ResNets](https://arxiv.org/abs/2103.07579) | `official/vision/` |
| EfficientNet | [Rethinking Model Scaling](https://arxiv.org/abs/1905.11946) | `official/vision/` |
| Vision Transformer (ViT) | [An Image is Worth 16x16 Words](https://arxiv.org/abs/2010.11929) | `official/vision/` |

Sources: [official/README.md:46-53]()

### Object Detection and Instance Segmentation Models

Object detection models predict bounding boxes and class labels for objects in images, while instance segmentation models additionally predict pixel-level masks for each detected object.

| Model | Paper Reference | Implementation Branch |
|-------|----------------|----------------------|
| RetinaNet | [Focal Loss for Dense Object Detection](https://arxiv.org/abs/1708.02002) | Official |
| Mask R-CNN | [Mask R-CNN](https://arxiv.org/abs/1703.06870) | Official |
| YOLOv7 | [Trainable bag-of-freebies](https://arxiv.org/abs/2207.02696) | Official (projects/yolo) |
| SpineNet | [Learning Scale-Permuted Backbone](https://arxiv.org/abs/1912.05027) | Official |
| Cascade RCNN-RS | [Simple Training Strategies](https://arxiv.org/abs/2107.00057) | Official |
| CenterNet | [Objects as Points](https://arxiv.org/abs/1904.07850) | Research |
| Faster R-CNN | Various backbones | Research |
| SSD | Various backbones | Research |

The research branch focuses on CenterNet and related architectures. For detailed information about object detection frameworks, see [Object Detection](#4.1).

Sources: [official/README.md:55-63](), Diagram 5 from context

### Video Classification Models

| Model | Paper Reference | Location |
|-------|----------------|----------|
| MoViNets | [Mobile Video Networks](https://arxiv.org/abs/2103.11511) | `official/projects/movinet/` |

Sources: [official/README.md:65-69]()

## Research Object Detection Framework Architecture

The research object detection framework uses a flexible meta-architecture pattern that separates feature extraction, anchor generation, target assignment, and loss computation into composable components.

```mermaid
graph TB
    subgraph "Model Builder Factory"
        ModelBuilder["model_builder.py<br/>build()"]
        ModelBuilder --> BuildSSD["_build_ssd_model()"]
        ModelBuilder --> BuildFasterRCNN["_build_faster_rcnn_model()"]
        ModelBuilder --> BuildCenterNet["CenterNet builder"]
    end
    
    subgraph "Meta Architectures"
        SSDMetaArch["ssd_meta_arch.SSDMetaArch"]
        FasterRCNNMetaArch["faster_rcnn_meta_arch.FasterRCNNMetaArch"]
        CenterNetMetaArch["center_net_meta_arch.CenterNetMetaArch"]
        DeepMACMetaArch["deepmac_meta_arch.DeepMACMetaArch"]
        
        CenterNetMetaArch --> DeepMACMetaArch
    end
    
    subgraph "Feature Extractors"
        CenterNetFE["CenterNetFeatureExtractor<br/>Abstract Base"]
        CenterNetFE --> ResNetFE["CenterNetResnetFeatureExtractor"]
        CenterNetFE --> HourglassFE["CenterNetHourglassFeatureExtractor"]
        CenterNetFE --> MobileNetFE["CenterNetMobileNetV2FeatureExtractor"]
        CenterNetFE --> ResNetFPNFE["CenterNetResnetV1FpnFeatureExtractor"]
    end
    
    subgraph "Core Components"
        TargetAssigner["target_assigner.TargetAssigner"]
        RegionSimilarity["region_similarity_calculator<br/>IouSimilarity"]
        Matcher["Matcher<br/>ArgMaxMatcher"]
        BoxCoder["BoxCoder"]
        
        TargetAssigner --> RegionSimilarity
        TargetAssigner --> Matcher
        TargetAssigner --> BoxCoder
    end
    
    BuildSSD --> SSDMetaArch
    BuildFasterRCNN --> FasterRCNNMetaArch
    BuildCenterNet --> CenterNetMetaArch
    
    SSDMetaArch -.uses.-> TargetAssigner
    FasterRCNNMetaArch -.uses.-> TargetAssigner
    
    CenterNetMetaArch --> CenterNetFE
    
    style ModelBuilder fill:#f9f9f9
    style CenterNetMetaArch fill:#f9f9f9
    style TargetAssigner fill:#f9f9f9
```

**Key Components:**

- **`model_builder.py`**: Factory module that constructs detection models from protocol buffer configurations. The `build()` function dispatches to model-specific builders based on the config type.

- **Meta Architectures**: Abstract base classes defining the training and inference interface. Each meta-architecture implements `predict()`, `loss()`, and `postprocess()` methods.

- **Feature Extractors**: Convolutional backbones that transform input images into feature maps. The `CenterNetFeatureExtractor` base class defines the interface with `preprocess()`, `call()`, and properties like `out_stride`.

- **Target Assigner**: Assigns ground truth labels and boxes to anchors/predictions during training. Uses similarity calculators and matchers to determine positive/negative examples.

Sources: [research/object_detection/builders/model_builder.py:16-274](), [research/object_detection/meta_architectures/center_net_meta_arch.py:46-149](), [research/object_detection/core/target_assigner.py:67-99]()

## CenterNet Model Architecture

CenterNet is a keypoint-based object detection approach that represents objects as points (their centers) rather than bounding boxes. It is the primary focus of the research object detection branch.

```mermaid
graph TB
    subgraph "CenterNet Meta Architecture"
        CenterNetModel["center_net_meta_arch.CenterNetMetaArch"]
        
        CenterNetModel --> FeatureExtraction["Feature Extraction<br/>Backbone Network"]
        CenterNetModel --> PredictionHeads["Prediction Heads"]
        CenterNetModel --> Postprocessing["Postprocessing"]
    end
    
    subgraph "Feature Extractors (out_stride=4)"
        ResNetV2["resnet_v2_50/101<br/>center_net_resnet_feature_extractor"]
        ResNetV1FPN["resnet_v1_18/34/50/101_fpn<br/>center_net_resnet_v1_fpn_feature_extractor"]
        Hourglass["hourglass_10/20/32/52/104<br/>center_net_hourglass_feature_extractor"]
        MobileNetV2["mobilenet_v2<br/>center_net_mobilenet_v2_feature_extractor"]
        MobileNetV2FPN["mobilenet_v2_fpn<br/>center_net_mobilenet_v2_fpn_feature_extractor"]
    end
    
    subgraph "Prediction Heads (make_prediction_net)"
        CenterHeatmap["Object Center Heatmap<br/>class scores"]
        BoxOffset["Box Offset<br/>y, x offsets"]
        BoxSize["Box Height/Width<br/>h, w predictions"]
        KeypointHeatmap["Keypoint Heatmap<br/>(optional)"]
        KeypointOffset["Keypoint Offset<br/>(optional)"]
        KeypointRegression["Keypoint Regression<br/>(optional)"]
    end
    
    subgraph "Postprocessing Functions"
        TopK["top_k_feature_map_locations()<br/>Extract peak locations"]
        PredToBoxes["prediction_tensors_to_boxes()<br/>Convert to bounding boxes"]
        PredToKpts["prediction_tensors_to_keypoint_candidates()<br/>Convert to keypoints"]
    end
    
    FeatureExtraction --> ResNetV2
    FeatureExtraction --> ResNetV1FPN
    FeatureExtraction --> Hourglass
    FeatureExtraction --> MobileNetV2
    FeatureExtraction --> MobileNetV2FPN
    
    PredictionHeads --> CenterHeatmap
    PredictionHeads --> BoxOffset
    PredictionHeads --> BoxSize
    PredictionHeads --> KeypointHeatmap
    PredictionHeads --> KeypointOffset
    PredictionHeads --> KeypointRegression
    
    Postprocessing --> TopK
    Postprocessing --> PredToBoxes
    Postprocessing --> PredToKpts
    
    style CenterNetModel fill:#f9f9f9
```

**Architecture Details:**

**Feature Extractors** all produce feature maps with an output stride of 4 (i.e., output resolution is 1/4 of input resolution). The `CenterNetFeatureExtractor` base class defines:
- `preprocess()`: Normalizes images using channel means and standard deviations
- `call()`: Applies the backbone network
- `out_stride` property: Returns the output stride (always 4)
- `num_feature_outputs` property: Number of feature maps returned

**Prediction Heads** are constructed using `make_prediction_net()` which creates a sequence of convolutional layers followed by a 1x1 conv to produce the desired output channels. Key parameters:
- `num_out_channels`: Number of output channels
- `kernel_sizes`: List of kernel sizes for intermediate convolutions
- `num_filters`: List of filter counts for intermediate convolutions
- `bias_fill`: Optional bias initialization (e.g., -2.19 for focal loss)
- `use_depthwise`: Whether to use depthwise separable convolutions

**Postprocessing** extracts detections from heatmaps:
- `top_k_feature_map_locations()`: Finds top-k peak locations in heatmaps using max pooling to suppress nearby peaks
- `prediction_tensors_to_boxes()`: Combines y/x indices, offsets, and height/width predictions to form bounding boxes
- `prediction_tensors_to_keypoint_candidates()`: Extracts keypoint locations from keypoint heatmaps and offsets

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:46-213](), [research/object_detection/meta_architectures/center_net_meta_arch.py:260-369](), [research/object_detection/meta_architectures/center_net_meta_arch.py:371-427]()

## Feature Extractor Implementations

CenterNet supports multiple backbone architectures through a consistent interface. All feature extractors inherit from `CenterNetFeatureExtractor` and produce feature maps at stride 4.

### ResNet Backbones

**ResNet V2** (`center_net_resnet_feature_extractor.py`):
- Supports ResNet-50 and ResNet-101 variants
- Uses ResNetV2 architecture with pre-activation
- Adds upsampling layers to achieve stride 4 output
- No FPN, direct upsampling from conv5 features

**ResNet V1 + FPN** (`center_net_resnet_v1_fpn_feature_extractor.py`):
- Supports ResNet-18, ResNet-34, ResNet-50, ResNet-101
- Uses Feature Pyramid Network (FPN) architecture
- Builds top-down feature maps by merging upsampled features with skip connections
- Feature map sizes: [h/4, w/4, 64], [h/8, w/8, 128], [h/16, w/16, 256], [h/32, w/32, 256]
- Final output is h/4, w/4 with strong semantic and localization information

Sources: [research/object_detection/models/center_net_resnet_feature_extractor.py:26-48](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:39-75]()

### Hourglass Network

**Hourglass** (`center_net_hourglass_feature_extractor.py`):
- Implements the Hourglass architecture from "Stacked Hourglass Networks"
- Variants: hourglass-10, 20, 32, 52, 104 (numbers indicate depth)
- Uses repeated downsample-upsample modules with skip connections
- Each hourglass produces a feature map that can be used for multi-scale prediction
- Native stride 4 output without additional upsampling

Sources: [research/object_detection/models/center_net_hourglass_feature_extractor.py:25-64]()

### MobileNet Backbones

**MobileNet V2** (`center_net_mobilenet_v2_feature_extractor.py`):
- Lightweight architecture for mobile deployment
- Uses MobileNetV2 with inverted residual blocks
- Adds upsampling layers to achieve stride 4

**MobileNet V2 + FPN** (`center_net_mobilenet_v2_fpn_feature_extractor.py`):
- Combines MobileNetV2 with FPN for better multi-scale features
- Skip layers: 'block_2_add', 'block_5_add', 'block_9_add', 'out_relu'
- Top-down pathway merges features with progressively more channels: 64→32→24
- Optional depthwise separable convolutions for FPN layers
- Configurable upsampling interpolation (nearest or bilinear)

Sources: [research/object_detection/models/center_net_mobilenet_v2_feature_extractor.py:27-48](), [research/object_detection/models/center_net_mobilenet_v2_fpn_feature_extractor.py:33-118]()

## Model Builder and Configuration

The `model_builder` module provides a factory pattern for constructing detection models from protocol buffer configurations. This enables configuration-driven model construction without code changes.

### Feature Extractor Maps

The builder maintains mappings from string identifiers to feature extractor classes/functions:

**CenterNet Extractors** (`CENTER_NET_EXTRACTOR_FUNCTION_MAP`):
```
'resnet_v2_50', 'resnet_v2_101'
'resnet_v1_18_fpn', 'resnet_v1_34_fpn', 'resnet_v1_50_fpn', 'resnet_v1_101_fpn'
'hourglass_10', 'hourglass_20', 'hourglass_32', 'hourglass_52', 'hourglass_104'
'mobilenet_v2', 'mobilenet_v2_fpn', 'mobilenet_v2_fpn_sep_conv'
```

**SSD Keras Extractors** (`SSD_KERAS_FEATURE_EXTRACTOR_CLASS_MAP`):
```
'ssd_mobilenet_v1_keras', 'ssd_mobilenet_v1_fpn_keras'
'ssd_mobilenet_v2_keras', 'ssd_mobilenet_v2_fpn_keras'
'ssd_resnet50_v1_fpn_keras', 'ssd_resnet101_v1_fpn_keras', 'ssd_resnet152_v1_fpn_keras'
'ssd_efficientnet-b0/1/2/3/4/5/6/7_bifpn_keras'
```

**Faster R-CNN Keras Extractors** (`FASTER_RCNN_KERAS_FEATURE_EXTRACTOR_CLASS_MAP`):
```
'faster_rcnn_resnet50_keras', 'faster_rcnn_resnet101_keras', 'faster_rcnn_resnet152_keras'
'faster_rcnn_inception_resnet_v2_keras'
'faster_rcnn_resnet50/101/152_fpn_keras'
```

Sources: [research/object_detection/builders/model_builder.py:149-184]()

### Building Models

The main entry point is `build()` which dispatches based on model type:

```python
# From model_builder.py
def build(model_config, is_training, add_summaries=True):
    # Dispatches to:
    # - _build_ssd_model() for SSD
    # - _build_faster_rcnn_model() for Faster R-CNN / Mask R-CNN
    # - CenterNet construction (various paths)
```

Each builder function:
1. Extracts configuration parameters from the proto
2. Constructs the feature extractor
3. Builds prediction heads (box predictors)
4. Configures losses and matchers
5. Creates the meta-architecture instance

Sources: [research/object_detection/builders/model_builder.py:266-274](), [research/object_detection/builders/model_builder.py:396-496](), [research/object_detection/builders/model_builder.py:597-773]()

## Target Assignment for Object Detection

Target assignment is the process of matching ground truth annotations to anchors or predictions during training. The `TargetAssigner` class implements this using a configurable pipeline.

```mermaid
graph LR
    subgraph "Target Assignment Pipeline"
        Anchors["Anchors<br/>BoxList"]
        GTBoxes["Ground Truth Boxes<br/>BoxList"]
        
        Anchors --> Similarity["RegionSimilarityCalculator<br/>compute pairwise similarity"]
        GTBoxes --> Similarity
        
        Similarity --> MatchMatrix["Similarity Matrix<br/>[N_anchors, M_gt]"]
        MatchMatrix --> Matcher["Matcher<br/>assign anchors to GT"]
        Matcher --> Matches["Match Results<br/>matched/unmatched/ignored"]
        
        Matches --> ClsTargets["assign_classification_targets()"]
        Matches --> RegTargets["assign_regression_targets()"]
        Matches --> ClsWeights["assign_classification_weights()"]
        Matches --> RegWeights["assign_regression_weights()"]
        
        GTBoxes --> BoxCoder["BoxCoder<br/>encode GT boxes"]
        Anchors --> BoxCoder
        BoxCoder --> RegTargets
    end
    
    subgraph "Similarity Calculators"
        IouSim["IouSimilarity"]
        IoaSim["IoaSimilarity"]
        NegSqDist["NegSqDistSimilarity"]
        ThresholdedIou["ThresholdedIouSimilarity"]
    end
    
    subgraph "Matchers"
        ArgMaxMatcher["ArgMaxMatcher<br/>greedy best match"]
        HungarianMatcher["HungarianMatcher<br/>optimal assignment"]
    end
    
    Similarity -.implements.-> IouSim
    Similarity -.implements.-> IoaSim
    Similarity -.implements.-> NegSqDist
    Similarity -.implements.-> ThresholdedIou
    
    Matcher -.implements.-> ArgMaxMatcher
    Matcher -.implements.-> HungarianMatcher
    
    style Similarity fill:#f9f9f9
    style Matcher fill:#f9f9f9
    style BoxCoder fill:#f9f9f9
```

**Target Assignment Process:**

1. **Compute Similarity**: `RegionSimilarityCalculator.compare()` computes pairwise similarity between anchors and ground truth boxes
   - `IouSimilarity`: Intersection over Union
   - `IoaSimilarity`: Intersection over Area
   - `NegSqDistSimilarity`: Negative squared distance
   - `ThresholdedIouSimilarity`: IOU with score threshold

2. **Match Anchors to Ground Truth**: `Matcher.match()` assigns each anchor to a ground truth box or marks it as background/ignored
   - `ArgMaxMatcher`: Greedy assignment using threshold-based rules
   - `HungarianMatcher`: Optimal bipartite matching

3. **Encode Targets**: `BoxCoder.encode()` transforms ground truth boxes into training targets relative to anchors
   - `FasterRcnnBoxCoder`: Used by Faster R-CNN (parameterized by scale factors)
   - `MeanStddevBoxCoder`: Generic encoder with mean/stddev normalization
   - `KeypointBoxCoder`: Encodes boxes with keypoints

4. **Assign Weights**: Determines which anchors contribute to loss
   - Positive matches (matched to GT): weight 1.0
   - Negative matches (background): weight controlled by `negative_class_weight`
   - Ignored matches (ambiguous): weight 0.0

Sources: [research/object_detection/core/target_assigner.py:67-230](), [research/object_detection/core/region_similarity_calculator.py:35-61](), [research/object_detection/core/region_similarity_calculator.py:63-80]()

## DeepMAC: Deep Mask Heads for CenterNet

DeepMAC (Deep Mask heads above CenterNet) extends CenterNet with instance segmentation capabilities by adding a mask prediction network on top of the object detection predictions.

**Architecture Components:**

1. **Instance Embeddings**: Per-detection feature vectors extracted from the CenterNet backbone
2. **Pixel Embeddings**: Dense spatial feature maps from the backbone
3. **Mask Network**: A neural network (Hourglass, ResNet, or fully connected) that combines instance and pixel embeddings to predict masks
4. **Weak Supervision**: Optional training with box-level or point-level annotations instead of full masks

**Key Classes:**

- `DeepMACMetaArch`: Extends `CenterNetMetaArch` to add mask prediction
- `DeepMACParams`: Configuration dataclass containing all DeepMAC-specific parameters
- `_get_deepmac_network_by_type()`: Factory for creating mask networks (hourglass10/20/32/52/100, resnet variants, fully connected)

**Loss Components:**

- **Deep Mask Estimation Loss**: Supervised loss when mask annotations are available
- **Box Consistency Loss**: Weak supervision ensuring masks are consistent with predicted boxes
- **Feature Consistency Loss**: Self-supervised loss encouraging similar features to have similar mask predictions
- **Augmented Self-Supervision Loss**: Self-supervised loss using augmented views of the same image
- **Pointly Supervised Loss**: Weak supervision using point annotations instead of full masks

Sources: [research/object_detection/meta_architectures/deepmac_meta_arch.py:1-93](), [research/object_detection/meta_architectures/deepmac_meta_arch.py:131-168]()

## Integration with Core Training Framework

Computer vision models in the `official/vision/` directory integrate with the core training framework described in [Core Training Framework](#2).

**Key Integration Points:**

1. **Task Interface**: Vision models implement `BaseTask` with task-specific `build_model()`, `build_losses()`, and `build_metrics()` methods

2. **Input Pipeline**: Use `InputReader` to construct `tf.data.Dataset` pipelines with preprocessing and augmentation

3. **Configuration**: Vision model configurations extend `TaskConfig` and `ModelConfig` for type-safe configuration management

4. **Training Loop**: Leverage `orbit.Controller` and `StandardTrainer` for distributed training across GPUs/TPUs

5. **Model Export**: Vision models can be exported to SavedModel format for deployment using the standard export interface

The research object detection models have a separate training infrastructure in `model_lib_v2.py` that provides similar functionality but is specialized for detection workflows. See [Object Detection Training Pipeline](#4.1.2) for details.

Sources: [official/README.md:44-73](), Diagram 2 and Diagram 3 from context

---

