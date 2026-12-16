<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 4 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [mmdet/models/dense_heads/__init__.py](mmdet/models/dense_heads/__init__.py)
- [mmdet/models/detectors/__init__.py](mmdet/models/detectors/__init__.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/dino.py](mmdet/models/detectors/dino.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)
- [mmdet/models/layers/__init__.py](mmdet/models/layers/__init__.py)
- [mmdet/models/layers/brick_wrappers.py](mmdet/models/layers/brick_wrappers.py)
- [mmdet/models/layers/transformer/__init__.py](mmdet/models/layers/transformer/__init__.py)
- [mmdet/models/layers/transformer/utils.py](mmdet/models/layers/transformer/utils.py)
- [mmdet/models/utils/__init__.py](mmdet/models/utils/__init__.py)
- [mmdet/models/utils/misc.py](mmdet/models/utils/misc.py)
- [tests/test_models/test_utils/test_model_misc.py](tests/test_models/test_utils/test_model_misc.py)

</details>



This page documents the model architecture system in MMDetection, focusing on the detector class hierarchy, architecture types, and component organization. For information on training and inference workflows, see [Training](#6) and [Inference](#7) pages respectively.

MMDetection provides a flexible framework for implementing various object detection models by organizing them into well-defined hierarchies and standardized components. This page explains how these models are structured, related, and can be customized.

## Model Hierarchy

The MMDetection models are organized in a hierarchical inheritance structure, with three main detector types:

```mermaid
classDiagram
    BaseModel <|-- BaseDetector
    BaseDetector <|-- SingleStageDetector
    BaseDetector <|-- TwoStageDetector
    BaseDetector <|-- DetectionTransformer
    
    SingleStageDetector <|-- RetinaNet
    SingleStageDetector <|-- FCOS
    SingleStageDetector <|-- YOLOX
    
    TwoStageDetector <|-- FasterRCNN
    TwoStageDetector <|-- MaskRCNN
    TwoStageDetector <|-- CascadeRCNN
    
    DetectionTransformer <|-- DETR
    DetectionTransformer <|-- DeformableDETR
    DetectionTransformer <|-- DINO
    
    class BaseDetector {
        +extract_feat()
        +forward()
        +loss()
        +predict()
    }
    
    class SingleStageDetector {
        +backbone
        +neck
        +bbox_head
    }
    
    class TwoStageDetector {
        +backbone
        +neck
        +rpn_head
        +roi_head
    }
    
    class DetectionTransformer {
        +backbone
        +neck
        +encoder
        +decoder
    }
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()</a>
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/__init__.py:1-75]()</a>

## BaseDetector Class

All detectors in MMDetection inherit from the abstract `BaseDetector` class, which defines the common interface and functionality for all detection models.

The `BaseDetector` class inherits from MMEngine's `BaseModel` and provides the following key methods:

```mermaid
flowchart TD
    subgraph "BaseDetector Main Methods"
        A["forward()"] --> B["loss()"]
        A --> C["predict()"]
        A --> D["_forward()"]
        E["extract_feat()"] --> D
    end
```

Key methods:
- `forward()`: Unified entry for both training and inference
- `loss()`: Calculate losses from inputs and data samples
- `predict()`: Predict results with post-processing
- `extract_feat()`: Extract features from images
- `_forward()`: Network forward process without post-processing

The `BaseDetector` class also includes convenience properties to check for the presence of various components:

```python
# Properties for checking components
with_neck: bool             # Whether detector has a neck
with_shared_head: bool      # Whether has shared head in ROI head
with_bbox: bool             # Whether has a bbox head
with_mask: bool             # Whether has a mask head
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()</a>

## Detector Types

### Single-Stage Detectors

Single-stage detectors directly predict object boxes and classes from feature maps without a separate region proposal step. Examples include RetinaNet, YOLO, and FCOS.

```mermaid
flowchart TD
    subgraph "SingleStageDetector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> Head["BBox Head"]
        Head --> Outputs["Detection Results\n(boxes, scores, labels)"]
    end
```

The `SingleStageDetector` class implements:
- `extract_feat`: Extracts features using backbone and neck
- `forward`: Passes inputs through the network
- `loss`: Computes loss using bbox_head
- `predict`: Generates predictions using bbox_head

Example models:
- RetinaNet
- YOLO
- FCOS
- GFL

Sources:
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/__init__.py:1-75]()</a>

### Two-Stage Detectors

Two-stage detectors first generate region proposals and then predict final boxes and classes from these proposals. Examples include Faster R-CNN, Mask R-CNN, and Cascade R-CNN.

```mermaid
flowchart TD
    subgraph "TwoStageDetector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> RPNHead["RPN Head"]
        RPNHead --> Proposals["Region Proposals"]
        Proposals --> ROIHead["ROI Head"]
        ROIHead --> BBoxBranch["BBox Branch"]
        ROIHead --> MaskBranch["Mask Branch (optional)"]
        BBoxBranch --> Boxes["Detection Boxes"]
        MaskBranch --> Masks["Instance Masks"]
    end
```

The `TwoStageDetector` class implements:
- `extract_feat`: Extracts features using backbone and neck
- `forward`: Processes features through RPN and ROI head
- `loss`: Computes both RPN and ROI head losses
- `predict`: Generates proposals through RPN and then final predictions through ROI head

Example models:
- Faster R-CNN
- Mask R-CNN
- Cascade R-CNN
- Grid R-CNN

Sources:
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/cascade_rcnn.py:7-29]()</a>
- [mmdet/models/detectors/fast_rcnn.py:7-29]()</a>
- [mmdet/models/detectors/htc.py:6-16]()</a>

### Transformer-Based Detectors

Transformer-based detectors leverage transformer architectures for object detection. Examples include DETR, Deformable DETR, and DINO.

```mermaid
flowchart TD
    subgraph "Transformer-Based Detector Architecture"
        Input["Input Image"] --> Backbone["Backbone\n(e.g., ResNet)"]
        Backbone --> Neck["Neck\n(e.g., FPN)"]
        Neck --> PosEmbed["Positional Encoding"]
        PosEmbed --> Encoder["Transformer Encoder"]
        Encoder --> Decoder["Transformer Decoder"]
        Queries["Object Queries"] --> Decoder
        Decoder --> Heads["Prediction Heads"]
        Heads --> Outputs["Detection Results\n(boxes, scores, labels)"]
    end
```

Transformer-based detectors typically include:
- Backbone and neck for feature extraction
- Transformer encoder to process image features
- Transformer decoder to process queries and generate predictions
- Object queries that learn to find objects
- Prediction heads for box coordinates and class labels

Example models:
- DETR
- Deformable DETR
- DINO
- ConditionalDETR

Sources:
- [mmdet/models/detectors/__init__.py:1-75]()</a>
- [mmdet/models/detectors/dino.py:16-287]()</a>
- [mmdet/models/layers/transformer/__init__.py:1-41]()</a>

## Model Components

MMDetection models are composed of several key components, each handling a specific part of the detection pipeline:

### 1. Backbone

The backbone is responsible for extracting features from the input image. Common backbones include:
- ResNet
- ResNeXt
- Swin Transformer
- CSPDarknet

### 2. Neck

The neck connects the backbone and heads, typically enhancing features. Common necks include:
- Feature Pyramid Network (FPN)
- Path Aggregation Network (PAN)
- BiFPN

### 3. Heads

Heads are responsible for predicting final outputs from features:

#### Dense Heads (for single-stage detectors)
- AnchorHead
- AnchorFreeHead
- YOLOHead
- RetinaHead

#### ROI Heads (for two-stage detectors)
- StandardRoIHead
- CascadeRoIHead
- MaskRCNNRoIHead

The following table shows common combinations of components:

| Detector Type | Backbones | Necks | Heads |
|---------------|-----------|-------|-------|
| Single-Stage | ResNet, ResNeXt, MobileNet | FPN, PAN | RetinaHead, YOLOHead, FCOSHead |
| Two-Stage | ResNet, ResNeXt, Swin | FPN | StandardRoIHead, CascadeRoIHead |
| Transformer | ResNet, Swin | FPN | DETRHead, DeformableDETRHead |

Sources:
- [mmdet/models/dense_heads/__init__.py:1-72]()</a>
- [mmdet/models/layers/__init__.py:1-65]()</a>

## Model Registration and Building

MMDetection uses a registry system to manage components. Models and components are registered using the `MODELS.register_module()` decorator:

```mermaid
flowchart LR
    subgraph "Model Registration and Building"
        def1["@MODELS.register_module()"] --> class1["class RetinaNet()"]
        def2["@MODELS.register_module()"] --> class2["class FasterRCNN()"]
        config["Model Config Dict"] --> build["MODELS.build(config)"]
        build --> instance["Model Instance"]
    end
```

This mechanism allows easy instantiation of models from configuration files:

1. Component classes are registered with `MODELS.register_module()`
2. Configuration dictionaries specify model type and parameters
3. Models are built with `MODELS.build(config)`

Example of model building in a detector's `__init__` method:

```python
# Building components in TwoStageDetector.__init__
self.backbone = MODELS.build(backbone)
if neck is not None:
    self.neck = MODELS.build(neck)
if rpn_head is not None:
    self.rpn_head = MODELS.build(rpn_head_)
if roi_head is not None:
    self.roi_head = MODELS.build(roi_head)
```

Sources:
- [mmdet/models/detectors/two_stage.py:23-61]()</a>
- [mmdet/models/detectors/single_stage.py:20-37]()</a>

## Detector Implementations

MMDetection includes implementations of numerous detection models. Here are some key implementations categorized by type:

### Single-Stage Detectors
- RetinaNet: One-stage detector with focal loss
- YOLO series: Fast one-stage detectors (v3, X)
- FCOS: Fully convolutional one-stage object detector
- GFL: Generalized focal loss detector

### Two-Stage Detectors
- Faster R-CNN: Classic two-stage detector
- Mask R-CNN: Adds instance segmentation to Faster R-CNN
- Cascade R-CNN: Multi-stage R-CNN with iterative refinement
- HTC (Hybrid Task Cascade): Enhanced cascade for instance segmentation

### Transformer-Based Detectors
- DETR: End-to-end detector with transformers
- Deformable DETR: DETR with deformable attention
- DINO: Enhanced DETR with denoising training
- GroundingDINO: Text-guided object detection

A complete list of implemented models can be found in `mmdet/models/detectors/__init__.py`.

Sources:
- [mmdet/models/detectors/__init__.py:1-75]()</a>
- [mmdet/models/detectors/two_stage.py:15-243]()</a>
- [mmdet/models/detectors/single_stage.py:12-149]()</a>
- [mmdet/models/detectors/dino.py:16-287]()</a>
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py:1-16]()</a>

## Common Detector Behaviors

All detectors in MMDetection share a common workflow pattern despite their architectural differences:

```mermaid
flowchart TD
    Input["Input Images"] --> PreProc["Data Preprocessing"]
    PreProc --> FeatureExt["extract_feat()\nFeature Extraction"]
    
    subgraph "Training Mode"
        FeatureExt --> Loss["loss()\nCompute Losses"]
        Loss --> Backward["Backward Pass"]
    end
    
    subgraph "Inference Mode"
        FeatureExt --> Predict["predict()\nGenerate Predictions"]
        Predict --> PostProc["Post-processing\n(NMS, etc.)"]
    end
    
    PostProc --> Output["Detection Results"]
```

During the forward pass, each detector handles:
1. Feature extraction via backbone and neck
2. Detection head processing (single-stage) or region proposal + ROI processing (two-stage)
3. Loss computation (training) or prediction generation (inference)

Sources:
- [mmdet/models/detectors/base.py:57-97]()</a>
- [mmdet/models/utils/misc.py:130-156]()</a>

## Conclusion

MMDetection's model system provides a well-organized, modular architecture for implementing and using various object detection models. By understanding the class hierarchy and component organization, users can effectively customize existing models or develop new ones.

For implementation details of specific model components, please refer to:
- Base Components: [Base Detector](#4.1)
- Single-Stage Detectors: [Single-Stage Detectors](#4.2)
- Two-Stage Detectors: [Two-Stage Detectors](#4.3)
- Transformer-Based Detectors: [Transformer-Based Detectors](#4.4)
- Model Backbones: [Model Backbones](#4.5)
- Detection Heads: [Detection Heads](#4.6)

---

