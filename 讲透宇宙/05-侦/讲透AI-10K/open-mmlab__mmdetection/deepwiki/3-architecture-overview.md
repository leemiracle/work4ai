<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 3 Architecture Overview · fetched 2026-11-19 -->

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py](configs/grounding_dino/grounding_dino_swin-b_pretrain_mixeddata.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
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



This document provides a comprehensive overview of the MMDetection framework's architecture and its core components. MMDetection is a modular object detection toolbox with a flexible design that supports various detection paradigms.

For detailed information about installation, see [Installation and Setup](#2). For specific model implementations, see [Models](#4).

## 1. System Architecture

MMDetection adopts a highly modular architecture designed to support flexibility and extensibility across different object detection paradigms. The framework is organized into several interconnected components that work together during training and inference.

```mermaid
flowchart TD
    subgraph "User Interface Layer"
        CLI["Command Line Interface\n(tools/*.py)"]
        API["Python API\n(mmdet.apis)"]
    end
    
    subgraph "Core Components Layer"
        Detectors["Detectors\n(mmdet.models.detectors)"]
        Registry["Registry System\n(MODELS, DATASETS, etc.)"]
        DataModule["Data Pipeline\n(Datasets & Transforms)"]
    end
    
    subgraph "Model Components Layer"
        Backbone["Backbones\n(ResNet, Swin, etc.)"]
        Neck["Necks\n(FPN, etc.)"]
        Head["Heads\n(Dense/ROI Heads)"]
    end
    
    subgraph "Infrastructure Layer"
        Config["Configuration System"]
        Engine["MMEngine\n(Runner, Hook, etc.)"]
        Utils["Utilities"]
    end
    
    CLI --> Detectors
    API --> Detectors
    
    Detectors --> Backbone
    Detectors --> Neck
    Detectors --> Head
    
    Detectors --> Registry
    DataModule --> Registry
    Backbone --> Registry
    Neck --> Registry
    Head --> Registry
    
    Registry --> Config
    Engine --> Config
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/models/detectors/base.py:1-156]()
- [mmdet/models/detectors/__init__.py:1-75]()

### 1.1 Key Components

The architecture consists of four main layers:

1. **User Interface Layer**: Command-line tools and Python APIs that provide entry points for users to interact with the framework.

2. **Core Components Layer**: Key abstractions including:
   - **Detectors**: Define detection model architectures
   - **Registry System**: Manages component registration
   - **Data Pipeline**: Handles dataset operations and transformations

3. **Model Components Layer**: Building blocks for detection models including:
   - **Backbones**: Feature extraction networks
   - **Necks**: Feature transformation/fusion components
   - **Heads**: Task-specific prediction components

4. **Infrastructure Layer**: Provides the foundation for the framework:
   - **Configuration System**: Configures components via Python dictionaries
   - **MMEngine**: Core training/evaluation engine
   - **Utilities**: Common tools and helper functions

## 2. Detector Hierarchy

MMDetection implements various detection algorithms through a hierarchical class structure, with specialized detector classes inheriting from base classes.

```mermaid
classDiagram
    BaseDetector <|-- SingleStageDetector
    BaseDetector <|-- TwoStageDetector
    BaseDetector <|-- DetectionTransformer
    
    SingleStageDetector <|-- FCOS
    SingleStageDetector <|-- RetinaNet
    SingleStageDetector <|-- YOLOX
    SingleStageDetector <|-- RTMDet
    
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
        #_forward()
    }
    
    class SingleStageDetector {
        -backbone
        -neck
        -bbox_head
        +extract_feat()
        +forward_train()
        +simple_test()
    }
    
    class TwoStageDetector {
        -backbone
        -neck
        -rpn_head
        -roi_head
        +extract_feat()
        +forward_train()
        +simple_test()
    }
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/__init__.py:1-75]()

### 2.1 BaseDetector

`BaseDetector` is the abstract base class for all detectors in MMDetection. It inherits from `BaseModel` in MMEngine and defines the common interface for all detection models:

```
- forward(): Unified entry point for training, inference, or feature extraction
- loss(): Calculate losses from inputs and data samples
- predict(): Generate predictions from inputs with post-processing
- _forward(): Network forward without post-processing (abstract method)
- extract_feat(): Extract features from images (abstract method)
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()

### 2.2 Detector Types

MMDetection supports three main detector paradigms:

1. **Single-Stage Detectors**: Directly predict object locations and categories from feature maps
   - Examples: RetinaNet, YOLO, FCOS, RTMDet
   - Key components: backbone, (optional) neck, and bbox_head

2. **Two-Stage Detectors**: First generate region proposals, then refine and classify them
   - Examples: Faster R-CNN, Mask R-CNN, Cascade R-CNN
   - Key components: backbone, (optional) neck, rpn_head, and roi_head

3. **Transformer-Based Detectors**: Use transformer architectures for detection
   - Examples: DETR, Deformable DETR, DINO
   - Typically use query-based architectures with encoder-decoder transformers

Sources:
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/rpn.py:15-81]()
- [mmdet/models/detectors/dino.py:18-229]()

## 3. Model Components

MMDetection models are composed of modular components that can be combined in various ways to create different detection architectures.

```mermaid
flowchart TD
    subgraph "Detector"
        direction TB
        Input["Input Image"] --> Backbone
        Backbone --> Neck
        Neck --> Head
        Head --> Output["Detection Results"]
        
        subgraph "Single-Stage Path"
            Neck --> DenseHead["Dense Head\n(e.g., RetinaHead)"]
            DenseHead --> Pred["Predictions\n(cls_score, bbox_pred)"]
        end
        
        subgraph "Two-Stage Path"
            Neck --> RPNHead["RPN Head"]
            RPNHead --> Proposals["Region Proposals"]
            Proposals --> ROIHead["ROI Head"]
            ROIHead --> ROIFeatures["ROI Features"]
            ROIFeatures --> BBoxHead["BBox Head"]
            ROIFeatures --> MaskHead["Mask Head (optional)"]
        end
    end
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/dense_heads/__init__.py:1-72]()

### 3.1 Backbones

Backbones are responsible for extracting features from input images. MMDetection supports numerous backbone networks:

- Classic CNN architectures: ResNet, ResNeXt, VGG
- Lightweight networks: MobileNet, ShuffleNet
- Modern architectures: Swin Transformer, HRNet

Backbones generate multi-scale feature maps that capture both low-level and high-level visual patterns.

Sources:
- [mmdet/models/detectors/base.py:126-128]()
- [mmdet/models/detectors/single_stage.py:146-149]()
- [mmdet/models/detectors/two_stage.py:100-113]()

### 3.2 Necks

Necks connect backbones to heads, enhancing features through operations like:

- Feature Pyramid Network (FPN): Creates multi-scale feature representations
- Path Aggregation Network (PAN): Improves information flow between different levels
- BiFPN: Bidirectional feature fusion

Necks help address scale variation by creating more discriminative feature representations across different scales.

Sources:
- [mmdet/models/detectors/single_stage.py:146-149]()
- [mmdet/models/detectors/two_stage.py:100-113]()

### 3.3 Heads

Heads predict object locations, classes, and (optionally) masks from features:

- **Dense Heads**: Process all feature positions for single-stage detectors
  - Examples: RetinaHead, FCOSHead, YOLOXHead

- **RPN Heads**: Generate region proposals for two-stage detectors
  - Example: RPNHead

- **ROI Heads**: Process region proposals for two-stage detectors
  - Components: bbox_head, mask_head (optional)

Sources:
- [mmdet/models/dense_heads/__init__.py:1-72]()
- [mmdet/models/detectors/two_stage.py:138-144]()
- [mmdet/models/detectors/rpn.py:15-81]()

## 4. Registry System

The registry system is a core design pattern in MMDetection that enables dynamic component building from configuration files. It maintains mappings between component names and their implementations.

```mermaid
flowchart TD
    Config["Configuration File"] --> ConfigDict["Config Dictionary"]
    ConfigDict --> Builder["build_from_cfg()"]
    Registry["Registry\n(MODELS, DATASETS, etc.)"] --> Builder
    Builder --> Component["Built Component"]
    
    subgraph "Registry Examples"
        MODELS["MODELS Registry"] --- Backbones["Backbones"]
        MODELS --- Necks["Necks"]
        MODELS --- Heads["Heads"]
        MODELS --- Detectors["Detectors"]
        DATASETS["DATASETS Registry"] --- CocoDataset["CocoDataset"]
        DATASETS --- VOCDataset["VOCDataset"]
        TRANSFORMS["TRANSFORMS Registry"] --- LoadImage["LoadImage"]
        TRANSFORMS --- Resize["Resize"]
    end
```

Sources:
- [mmdet/registry.py]()
- [mmdet/models/detectors/two_stage.py:34-61]()
- [mmdet/models/detectors/single_stage.py:30-35]()
- [mmdet/apis/inference.py:66]()

### 4.1 Registry Types

MMDetection uses several registries to manage different component types:

- `MODELS`: For model components (detectors, backbones, necks, heads)
- `DATASETS`: For dataset classes
- `TRANSFORMS`: For data transformation operations
- `HOOKS`: For training hooks
- `METRICS`: For evaluation metrics

Each registry allows components to be built dynamically from configurations.

Sources:
- [mmdet/apis/inference.py:66]()
- [mmdet/models/detectors/base.py:17]()
- [mmdet/models/detectors/two_stage.py:15]()

### 4.2 Component Registration

Components are registered using decorators:

```python
@MODELS.register_module()
class TwoStageDetector(BaseDetector):
    # Component implementation
```

This registers the class with the MODELS registry, making it accessible by name in configuration files.

Sources:
- [mmdet/models/detectors/two_stage.py:15]()
- [mmdet/models/detectors/single_stage.py:12]()
- [mmdet/models/detectors/rpn.py:14]()

## 5. Data Processing Pipeline

MMDetection uses a flexible data pipeline for loading, transforming, and preparing data for models.

```mermaid
flowchart LR
    RawData["Raw Data\n(Images & Annotations)"] --> Dataset["Dataset Class\n(CocoDataset, etc.)"]
    Dataset --> TransformPipeline["Transform Pipeline"]
    TransformPipeline --> BatchedData["Batched Data"]
    BatchedData --> Model["Detection Model"]
    
    subgraph "Transform Pipeline"
        Loading["Loading Transforms\n(LoadImageFromFile, etc.)"] --> Augmentation["Augmentation Transforms\n(Resize, RandomFlip, etc.)"]
        Augmentation --> Formatting["Formatting Transforms\n(PackDetInputs)"]
    end
```

Sources:
- [mmdet/apis/inference.py:150-186]()
- [mmdet/apis/inference.py:122-196]()

### 5.1 Datasets

Dataset classes manage data loading and annotation parsing:

- `CocoDataset`: For MS COCO format datasets
- `VOCDataset`: For Pascal VOC format datasets
- `CustomDataset`: For custom dataset formats

Datasets provide standardized access to images and annotations.

Sources:
- [mmdet/apis/inference.py:100-102]()

### 5.2 Data Transforms

Transforms process data through a sequence of operations:

1. **Loading Transforms**: Load images and annotations
   - `LoadImageFromFile`, `LoadAnnotations`

2. **Augmentation Transforms**: Apply data augmentation
   - `Resize`, `RandomFlip`, `RandomCrop`, etc.

3. **Formatting Transforms**: Prepare data for model input
   - `PackDetInputs`: Package processed data into standard format

Sources:
- [mmdet/apis/inference.py:150-186]()
- [mmdet/utils/misc.py:89-122]()

### 5.3 Data Structures

MMDetection uses standardized data structures for detections:

- `DetDataSample`: Container for detection data
- `InstanceData`: Storage for instance-level annotations/predictions
  - Contains `bboxes`, `labels`, `masks`, etc.

These structures maintain consistent data organization throughout the pipeline.

Sources:
- [mmdet/apis/inference.py:139-141]()
- [mmdet/models/utils/misc.py:125-197]()
- [mmdet/models/detectors/base.py:130-156]()

## 6. Training and Inference Workflows

MMDetection provides streamlined workflows for model training and inference.

```mermaid
flowchart TD
    subgraph "Training Workflow"
        Config["Configuration"] --> Runner["MMEngine Runner"]
        Runner --> |build| TrainModel["Detection Model"]
        Runner --> |build| TrainDataset["Training Dataset"]
        Runner --> |build| TrainOptimizer["Optimizer"]
        
        TrainDataset --> |data batch| TrainModel
        TrainModel --> |forward| Loss["Loss Computation"]
        Loss --> |backward| TrainOptimizer
        TrainOptimizer --> |update| TrainModel
        TrainModel --> |save| Checkpoint["Model Checkpoint"]
    end
    
    subgraph "Inference Workflow"
        InitModel["init_detector()\n(Load Model)"] --> Input["Input Image"]
        Input --> InferenceDetector["inference_detector()"]
        InferenceDetector --> Predictions["Detection Results"]
    end
    
    Checkpoint --> InitModel
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [mmdet/apis/__init__.py:1-9]()

### 6.1 Training Process

MMDetection uses MMEngine's Runner for training:

1. Configuration file defines model architecture, datasets, and training settings
2. Runner builds model, datasets, and optimization components
3. Training loop processes batches and updates model parameters
4. Hooks monitor progress and save checkpoints

Sources:
- [mmdet/models/detectors/base.py:58-99]()
- [mmdet/models/detectors/single_stage.py:63-79]()
- [mmdet/models/detectors/two_stage.py:146-194]()

### 6.2 Inference Process

Inference is handled through dedicated API functions:

1. `init_detector()`: Initialize a detector from a config file and checkpoint
   - Builds model components and loads weights
   - Sets up model for inference

2. `inference_detector()`: Run inference on images
   - Preprocesses inputs
   - Runs model forward pass
   - Post-processes outputs into detection results

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/single_stage.py:81-114]()
- [mmdet/models/detectors/two_stage.py:196-243]()
- [demo/image_demo.py:174-184]()

### 6.3 The DetInferencer

MMDetection provides a high-level `DetInferencer` class for easy inference:

```python
# Initialize inferencer with model name or config
inferencer = DetInferencer(model='rtmdet-s')

# Run inference on an image
results = inferencer(inputs='demo.jpg')
```

Sources:
- [mmdet/apis/__init__.py:1-9]()
- [demo/image_demo.py:179]()

## Conclusion

MMDetection's architecture is built around modularity and extensibility. The framework:

1. Implements a diverse range of detection algorithms through a unified interface
2. Uses a component-based design that enables mixing and matching various parts
3. Provides a registry system for dynamic component building from configs
4. Supports standardized data processing and transformation
5. Offers streamlined workflows for both training and inference

This architecture allows researchers and developers to easily implement, train, and deploy state-of-the-art object detection models, while maintaining flexibility for customization.

---

