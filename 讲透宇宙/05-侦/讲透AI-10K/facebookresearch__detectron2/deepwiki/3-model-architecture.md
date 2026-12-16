<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/detectron2 · page 3 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [detectron2/layers/__init__.py](detectron2/layers/__init__.py)
- [detectron2/layers/wrappers.py](detectron2/layers/wrappers.py)
- [detectron2/modeling/backbone/backbone.py](detectron2/modeling/backbone/backbone.py)
- [detectron2/modeling/backbone/fpn.py](detectron2/modeling/backbone/fpn.py)
- [detectron2/modeling/meta_arch/panoptic_fpn.py](detectron2/modeling/meta_arch/panoptic_fpn.py)
- [detectron2/modeling/meta_arch/rcnn.py](detectron2/modeling/meta_arch/rcnn.py)
- [detectron2/modeling/meta_arch/retinanet.py](detectron2/modeling/meta_arch/retinanet.py)
- [detectron2/modeling/meta_arch/semantic_seg.py](detectron2/modeling/meta_arch/semantic_seg.py)
- [detectron2/modeling/roi_heads/cascade_rcnn.py](detectron2/modeling/roi_heads/cascade_rcnn.py)
- [detectron2/modeling/roi_heads/fast_rcnn.py](detectron2/modeling/roi_heads/fast_rcnn.py)
- [detectron2/modeling/roi_heads/roi_heads.py](detectron2/modeling/roi_heads/roi_heads.py)
- [detectron2/modeling/roi_heads/rotated_fast_rcnn.py](detectron2/modeling/roi_heads/rotated_fast_rcnn.py)
- [projects/TensorMask/tensormask/arch.py](projects/TensorMask/tensormask/arch.py)

</details>



This document covers the high-level model architectures and core components that compose detection models in Detectron2. It focuses on the meta-architectures, their component hierarchies, and the registry system that enables modular model construction.

For information about specific ROI head implementations and their internal workings, see [ROI Heads](#3.2). For details about backbone networks and feature extraction, see the backbone documentation. For training infrastructure and model building, see [Training System](#4).

## Overview

Detectron2's model architecture is built around a modular design where different components can be combined to create various detection models. The architecture follows a hierarchical structure with meta-architectures at the top level that orchestrate lower-level components like backbones, heads, and prediction layers.

## Meta-Architectures

Meta-architectures are the top-level model classes registered in `META_ARCH_REGISTRY` that define complete detection models. Each meta-architecture combines different components to implement specific detection paradigms.

```mermaid
graph TD
    subgraph "META_ARCH_REGISTRY"
        A["GeneralizedRCNN"] 
        B["RetinaNet"]
        C["SemanticSegmentor"] 
        D["PanopticFPN"]
        E["ProposalNetwork"]
    end
    
    subgraph "Core Components"
        F["Backbone"]
        G["ProposalGenerator"] 
        H["ROIHeads"]
        I["SemSegHead"]
        J["RetinaNetHead"]
    end
    
    A --> F
    A --> G  
    A --> H
    B --> F
    B --> J
    C --> F
    C --> I
    D --> F
    D --> G
    D --> H
    D --> I
    E --> F
    E --> G
```

**Meta-Architecture Registry and Components**

Sources: [detectron2/modeling/meta_arch/rcnn.py:24-25](), [detectron2/modeling/meta_arch/retinanet.py:28-29](), [detectron2/modeling/meta_arch/semantic_seg.py:33-34](), [detectron2/modeling/meta_arch/panoptic_fpn.py:20-21]()

### GeneralizedRCNN

`GeneralizedRCNN` implements the two-stage R-CNN family of detectors including Faster R-CNN, Mask R-CNN, and variants. It combines three main components:

1. **Backbone**: Feature extraction network (e.g., ResNet, FPN)
2. **ProposalGenerator**: Generates object proposals (typically RPN)  
3. **ROIHeads**: Processes proposals to make final predictions

```mermaid
graph LR
    A["Input Images"] --> B["preprocess_image()"]
    B --> C["backbone()"]
    C --> D["proposal_generator()"]
    C --> E["roi_heads()"]
    D --> E
    E --> F["_postprocess()"]
    F --> G["Final Predictions"]
    
    subgraph "GeneralizedRCNN Components"
        C
        D  
        E
    end
```

**GeneralizedRCNN Forward Flow**

The forward method handles both training and inference modes, with training requiring ground truth instances and inference supporting optional pre-computed proposals.

Sources: [detectron2/modeling/meta_arch/rcnn.py:25-83](), [detectron2/modeling/meta_arch/rcnn.py:126-176]()

### RetinaNet

`RetinaNet` implements the single-stage detector with focal loss. It extends `DenseDetector` and uses anchor-based prediction across multiple feature pyramid levels.

Key components:
- **Backbone**: Feature pyramid network
- **RetinaNetHead**: Classification and box regression heads
- **AnchorGenerator**: Generates anchors across pyramid levels
- **Focal Loss**: Addresses class imbalance in dense prediction

Sources: [detectron2/modeling/meta_arch/retinanet.py:28-149](), [detectron2/modeling/meta_arch/retinanet.py:311-439]()

### SemanticSegmentor  

`SemanticSegmentor` handles pixel-level semantic segmentation tasks. It consists of:
- **Backbone**: Feature extraction
- **SemSegHead**: Semantic segmentation prediction head (e.g., `SemSegFPNHead`)

Sources: [detectron2/modeling/meta_arch/semantic_seg.py:33-131]()

### PanopticFPN

`PanopticFPN` combines instance and semantic segmentation for panoptic segmentation. It inherits from `GeneralizedRCNN` and adds a semantic segmentation head, then combines outputs using `combine_semantic_and_instance_outputs()`.

Sources: [detectron2/modeling/meta_arch/panoptic_fpn.py:20-88](), [detectron2/modeling/meta_arch/panoptic_fpn.py:184-269]()

## Component Hierarchy

The model architecture follows a clear component hierarchy where higher-level components compose lower-level ones through well-defined interfaces.

```mermaid
graph TD
    subgraph "Meta-Architecture Level"
        A["GeneralizedRCNN<br/>RetinaNet<br/>SemanticSegmentor"]
    end
    
    subgraph "Component Level"  
        B["Backbone<br/>(ResNet, FPN)"]
        C["ProposalGenerator<br/>(RPN)"]
        D["ROIHeads<br/>(StandardROIHeads)"]
        E["AnchorGenerator"]
        F["Matcher"]
    end
    
    subgraph "Head Level"
        G["BoxHead"]
        H["MaskHead"] 
        I["KeypointHead"]
        J["FastRCNNOutputLayers"]
        K["RetinaNetHead"]
    end
    
    subgraph "Layer Level"
        L["ROIPooler"]
        M["Conv2d Layers"]
        N["Linear Layers"]
    end
    
    A --> B
    A --> C
    A --> D
    D --> G
    D --> H
    D --> I
    D --> J
    G --> L
    J --> N
    K --> M
```

**Component Hierarchy and Dependencies**

Sources: [detectron2/modeling/meta_arch/rcnn.py:72-82](), [detectron2/modeling/roi_heads/roi_heads.py:38-43]()

## Registry System

Detectron2 uses a registry pattern to enable modular construction and easy extension of model components. Key registries include:

| Registry | Purpose | Key Components |
|----------|---------|----------------|
| `META_ARCH_REGISTRY` | Top-level model architectures | `GeneralizedRCNN`, `RetinaNet`, `SemanticSegmentor` |
| `ROI_HEADS_REGISTRY` | ROI processing components | `StandardROIHeads`, `Res5ROIHeads`, `CascadeROIHeads` |
| `BACKBONE_REGISTRY` | Feature extraction networks | `build_resnet_backbone`, `build_resnet_fpn_backbone` |
| `SEM_SEG_HEADS_REGISTRY` | Semantic segmentation heads | `SemSegFPNHead` |

```mermaid
graph LR
    A["build_model()"] --> B["META_ARCH_REGISTRY.get()"]
    B --> C["GeneralizedRCNN.from_config()"]
    C --> D["build_backbone()"]
    C --> E["build_roi_heads()"] 
    D --> F["BACKBONE_REGISTRY.get()"]
    E --> G["ROI_HEADS_REGISTRY.get()"]
    
    subgraph "Registry Resolution"
        B
        F
        G
    end
```

**Model Building Through Registries**

Sources: [detectron2/modeling/roi_heads/roi_heads.py:25-33](), [detectron2/modeling/meta_arch/semantic_seg.py:26-30]()

## ROI Heads Architecture

ROI heads process region proposals generated by the proposal generator. The base `ROIHeads` class provides common functionality for proposal matching and sampling.

```mermaid
graph TD
    A["ROIHeads (Base)"] --> B["StandardROIHeads"]
    A --> C["Res5ROIHeads"] 
    A --> D["CascadeROIHeads"]
    A --> E["RROIHeads"]
    
    subgraph "StandardROIHeads Components"
        F["box_pooler"]
        G["box_head"] 
        H["box_predictor"]
        I["mask_pooler"]
        J["mask_head"]
        K["keypoint_pooler"]
        L["keypoint_head"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    B --> J
    B --> K
    B --> L
    
    subgraph "Prediction Layers"
        M["FastRCNNOutputLayers"]
        N["MaskRCNNHead"]
        O["KeypointRCNNHead"]
    end
    
    H --> M
    J --> N
    L --> O
```

**ROI Heads Inheritance and Component Structure**

The `StandardROIHeads` represents the most common implementation where each task (box, mask, keypoint) has independent poolers and heads. `Res5ROIHeads` shares computation between box and mask heads using a ResNet block.

Sources: [detectron2/modeling/roi_heads/roi_heads.py:123-180](), [detectron2/modeling/roi_heads/roi_heads.py:530-599](), [detectron2/modeling/roi_heads/roi_heads.py:342-385]()

## Key Interfaces

### Configurable Interface

Most components implement the `@configurable` decorator pattern for initialization:

```python
@configurable
def __init__(self, *, param1, param2, ...):
    # Component initialization

@classmethod  
def from_config(cls, cfg):
    # Extract parameters from config
    return {"param1": value1, "param2": value2}
```

This pattern enables flexible configuration while maintaining type safety and clear parameter specification.

### Forward Method Contracts

Meta-architectures implement consistent forward method signatures:
- **Training mode**: Returns loss dictionary
- **Inference mode**: Returns prediction instances  
- **Input**: Batched inputs from DatasetMapper
- **Output**: Standardized format for downstream processing

Sources: [detectron2/modeling/meta_arch/rcnn.py:126-176](), [detectron2/modeling/roi_heads/roi_heads.py:304-338]()

## Shape Specifications

Components communicate shape requirements through `ShapeSpec` objects that specify channels, height, width, and stride information. This enables automatic shape compatibility checking and resolution.

```mermaid
graph LR
    A["Backbone.output_shape()"] --> B["ShapeSpec Objects"]
    B --> C["build_roi_heads()"]
    B --> D["build_proposal_generator()"]
    C --> E["ROIPooler(scales=...)"]
    D --> F["AnchorGenerator(...)"]
    
    subgraph "Shape Flow"
        B
        E
        F
    end
```

**Shape Specification Flow**

Sources: [detectron2/modeling/meta_arch/rcnn.py:72-82](), [detectron2/modeling/roi_heads/roi_heads.py:618-632]()

---

