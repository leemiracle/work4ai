<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/models · extra page CenterNet Meta Architecture · fetched 2026-11-19 -->

# CenterNet Meta Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page documents the CenterNet meta architecture implementation in the TensorFlow Object Detection API. CenterNet is an anchor-free object detection approach that represents objects as single points (their centers) and regresses other properties such as size, location offset, and optionally keypoints or masks. For training and evaluation pipeline details, see [Object Detection Training Pipeline](#4.1.2). For other detection architectures, see [Object Detection](#4.1).

---

## Purpose and Scope

This document covers:

- The `CenterNetMetaArch` class and its core detection mechanism
- Feature extractor implementations (ResNet, MobileNet, Hourglass)
- Prediction head construction and output tensor formats
- Target assignment for anchor-free detection
- Configuration via protocol buffers
- Integration with the model builder factory

This page does **not** cover:
- DeepMAC mask prediction extension (documented separately)
- Training loop implementation (see [Object Detection Training Pipeline](#4.1.2))
- Data preprocessing pipelines

---

## Architecture Overview

CenterNet detects objects by identifying their center points in a heatmap, then regressing additional properties at those locations. Unlike anchor-based detectors (Faster R-CNN, SSD), it does not require predefined anchor boxes.

### High-Level Architecture Flow

```mermaid
graph TB
    Input["Input Image<br/>[batch, H, W, 3]"]
    Preprocess["CenterNetFeatureExtractor.preprocess()"]
    Backbone["Feature Extraction<br/>(ResNet/MobileNet/Hourglass)"]
    Features["Feature Maps<br/>[batch, H/4, W/4, C]"]
    
    Input --> Preprocess
    Preprocess --> Backbone
    Backbone --> Features
    
    Features --> CenterHead["Object Center Head<br/>make_prediction_net()"]
    Features --> ScaleHead["Height/Width Head<br/>make_prediction_net()"]
    Features --> OffsetHead["Offset Head<br/>make_prediction_net()"]
    Features --> KeypointHead["Keypoint Heads<br/>(optional)"]
    
    CenterHead --> Heatmap["Object Heatmap<br/>[batch, H/4, W/4, num_classes]"]
    ScaleHead --> Scale["Size Predictions<br/>[batch, H/4, W/4, 2]"]
    OffsetHead --> Offset["Offset Predictions<br/>[batch, H/4, W/4, 2]"]
    KeypointHead --> Keypoints["Keypoint Predictions<br/>(heatmaps + offsets)"]
    
    Heatmap --> PostProcess["top_k_feature_map_locations()<br/>prediction_tensors_to_boxes()"]
    Scale --> PostProcess
    Offset --> PostProcess
    Keypoints --> PostProcess
    
    PostProcess --> Detections["Detection Boxes, Scores,<br/>Classes, Keypoints"]
    
    style Input fill:#f9f9f9
    style Features fill:#e1f5ff
    style Detections fill:#e8f5e9
```

**Key Principle**: Objects are represented as points at their centers in a downsampled heatmap (stride 4). The network predicts:
1. **Object center heatmap**: Classification scores for each class at each spatial location
2. **Local offsets**: Sub-pixel refinement for center locations
3. **Object sizes**: Height and width for bounding boxes
4. **Optional keypoints**: Per-object keypoint locations and heatmaps

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1-50]()

---

## Core Components

### Feature Extractor Base Class

The `CenterNetFeatureExtractor` defines the interface for backbone networks.

```mermaid
classDiagram
    class CenterNetFeatureExtractor {
        +preprocess(inputs)
        +preprocess_reverse(inputs)
        +call(inputs)
        +out_stride: int
        +num_feature_outputs: int
        -_channel_means: tuple
        -_channel_stds: tuple
        -_bgr_ordering: bool
    }
    
    class CenterNetResnetFeatureExtractor {
        -_base_model: ResNet
        -_feature_extractor_model: Model
        +call(inputs)
        +out_stride: 4
        +load_feature_extractor_weights(path)
    }
    
    class CenterNetResnetV1FpnFeatureExtractor {
        -_base_model: ResNet
        -_fpn_features_generator: Model
        +call(inputs)
        +out_stride: 4
    }
    
    class CenterNetHourglassFeatureExtractor {
        -_network: HourglassNetwork
        +call(inputs)
        +out_stride: 4
        +num_feature_outputs: int
    }
    
    class CenterNetMobileNetV2FeatureExtractor {
        -_base_model: MobileNetV2
        -_feature_extractor_model: Model
        +call(inputs)
        +out_stride: 4
    }
    
    class CenterNetMobileNetV2FPNFeatureExtractor {
        -_base_model: MobileNetV2
        -_fpn_model: Model
        +call(inputs)
        +out_stride: 4
    }
    
    CenterNetFeatureExtractor <|-- CenterNetResnetFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetResnetV1FpnFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetHourglassFeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetMobileNetV2FeatureExtractor
    CenterNetFeatureExtractor <|-- CenterNetMobileNetV2FPNFeatureExtractor
```

**Key Methods**:
- `preprocess(inputs)`: Normalizes images using channel means/stds, optionally converts to BGR
- `call(inputs)`: Forward pass through backbone, returns feature map(s)
- `out_stride`: Output stride relative to input (always 4 for CenterNet)
- `num_feature_outputs`: Number of feature maps returned (1 for single-scale, >1 for multi-scale like Hourglass)

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:46-149](), [research/object_detection/models/center_net_resnet_feature_extractor.py:26-86](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:39-135](), [research/object_detection/models/center_net_hourglass_feature_extractor.py:25-64]()

### Feature Extractor Implementations

| Extractor Type | Backbone | Architecture Details | Output Stride | Config Key |
|----------------|----------|---------------------|---------------|------------|
| ResNet V2 | ResNet50/101 V2 | Standard ResNet with transposed convolutions for upsampling | 4 | `resnet_v2_50`, `resnet_v2_101` |
| ResNet V1 FPN | ResNet18/34/50/101 V1 | FPN with top-down pathway, produces single stride-4 output | 4 | `resnet_v1_18_fpn`, `resnet_v1_50_fpn`, etc. |
| MobileNet V2 | MobileNetV2 | Lightweight backbone with depth multiplier support | 4 | `mobilenet_v2` |
| MobileNet V2 FPN | MobileNetV2 | MobileNet with FPN for better multi-scale features | 4 | `mobilenet_v2_fpn` |
| Hourglass | Custom | Hourglass architecture with repeated encoder-decoder modules | 4 | `hourglass_10`, `hourglass_20`, `hourglass_52`, `hourglass_104` |

**Preprocessing**: All extractors apply channel-wise normalization:
```python
normalized = (inputs - channel_means) / channel_stds
```

Sources: [research/object_detection/builders/model_builder.py:149-178](), [research/object_detection/models/center_net_resnet_feature_extractor.py:1-86](), [research/object_detection/models/center_net_resnet_v1_fpn_feature_extractor.py:1-135]()

---

### Prediction Head Construction

Prediction heads convert feature maps into task-specific outputs. The `make_prediction_net()` function creates these heads.

```mermaid
graph TB
    Features["Feature Map<br/>[batch, H/4, W/4, in_channels]"]
    
    Features --> Conv1["Conv2D/SeparableConv2D<br/>filters=num_filters[0]<br/>kernel=kernel_sizes[0]"]
    Conv1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv2D/SeparableConv2D<br/>filters=num_filters[1]<br/>kernel=kernel_sizes[1]"]
    Conv2 --> ReLU2["ReLU"]
    ReLU2 --> ConvDots["..."]
    ConvDots --> FinalConv["Conv2D<br/>filters=num_out_channels<br/>kernel=1x1<br/>bias_init=bias_fill"]
    FinalConv --> Output["Output<br/>[batch, H/4, W/4, num_out_channels]"]
    
    style Features fill:#e1f5ff
    style Output fill:#e8f5e9
```

**Function Signature**: `make_prediction_net(num_out_channels, kernel_sizes, num_filters, bias_fill, use_depthwise, name, unit_height_conv)`

**Parameters**:
- `num_out_channels`: Output depth (e.g., `num_classes` for center heatmap, `2` for offsets/sizes)
- `kernel_sizes`: List of kernel sizes for intermediate layers (default `[3]`)
- `num_filters`: List of filter counts for intermediate layers (default `[256]`)
- `bias_fill`: Initial bias value for final conv (e.g., `-2.19` for center heatmap)
- `use_depthwise`: Use `SeparableConv2D` instead of `Conv2D` for efficiency
- `unit_height_conv`: Use asymmetric kernels `[1, k]` instead of `[k, k]`

**Bias Initialization**: For heatmap heads, `bias_fill=-2.19` initializes predictions with ~10% foreground probability, following Focal Loss recommendations.

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:151-212]()

### Prediction Head Types

The architecture creates multiple prediction heads for different tasks:

| Head Type | Output Channels | Purpose | Configuration Field |
|-----------|----------------|---------|---------------------|
| Object Center | `num_classes` | Per-class center heatmaps | `object_center_params.center_head_params` |
| Height/Width | 2 | Bounding box dimensions | `object_detection_task.scale_head_params` |
| Offset | 2 | Sub-pixel center refinement | `object_detection_task.offset_head_params` |
| Keypoint Heatmap | `num_keypoints` | Per-keypoint heatmaps | `keypoint_estimation_task[].heatmap_head_params` |
| Keypoint Offset | 2 or `2*num_keypoints` | Keypoint sub-pixel offsets | `keypoint_estimation_task[].offset_head_params` |
| Keypoint Regression | `2*num_keypoints` | Direct keypoint coordinates from centers | `keypoint_estimation_task[].regress_head_params` |

Sources: [research/object_detection/protos/center_net.proto:36-49](), [research/object_detection/protos/center_net.proto:52-76](), [research/object_detection/protos/center_net.proto:129-294]()

---

## Target Assignment

CenterNet uses a unique anchor-free target assignment strategy that converts ground truth boxes to heatmap targets.

### Target Generation Process

```mermaid
graph TB
    GTBoxes["Ground Truth Boxes<br/>[ymin, xmin, ymax, xmax]"]
    GTLabels["Ground Truth Labels<br/>[num_gt, num_classes]"]
    
    GTBoxes --> ComputeCenter["Compute Box Centers<br/>cy = (ymin + ymax) / 2<br/>cx = (xmin + xmax) / 2"]
    
    ComputeCenter --> DownscaleCenter["Downscale to Output Space<br/>cy_out = cy / stride<br/>cx_out = cx / stride"]
    
    DownscaleCenter --> GaussianKernel["Generate Gaussian Kernel<br/>G(x,y) = exp(-(dx² + dy²)/(2σ²))<br/>σ = box_size * gaussian_std"]
    
    GaussianKernel --> Heatmap["Object Center Heatmap<br/>[H/4, W/4, num_classes]<br/>Value at (y,x,c) = max(existing, G(x,y))"]
    
    GTBoxes --> ComputeSize["Compute Box Size<br/>h = ymax - ymin<br/>w = xmax - xmin"]
    ComputeSize --> SizeTarget["Height/Width Targets<br/>[H/4, W/4, 2]<br/>Only at center locations"]
    
    DownscaleCenter --> ComputeOffset["Compute Fractional Offset<br/>offset_y = cy_out - floor(cy_out)<br/>offset_x = cx_out - floor(cx_out)"]
    ComputeOffset --> OffsetTarget["Offset Targets<br/>[H/4, W/4, 2]<br/>Only at center locations"]
    
    style Heatmap fill:#e8f5e9
    style SizeTarget fill:#e8f5e9
    style OffsetTarget fill:#e8f5e9
```

### Gaussian Heatmap Generation

The target center heatmap is generated using Gaussian kernels centered at object locations. This allows nearby locations to also contribute to the loss, reducing the penalty for small localization errors.

**Key Parameters**:
- `min_box_overlap_iou`: Boxes with IOU above this threshold don't penalize each other (default: 0.7)
- `gaussian_std`: Standard deviation of Gaussian kernel relative to box size
- Heatmap values are computed as: `max(existing_value, gaussian_value)` to handle overlapping objects

**Target Tensor Shapes** (assuming output stride 4):
- Center heatmap: `[batch, H/4, W/4, num_classes]`
- Size targets: `[batch, H/4, W/4, 2]` (height, width)
- Offset targets: `[batch, H/4, W/4, 2]` (y_offset, x_offset)
- Weights: `[batch, H/4, W/4]` (binary mask indicating valid target locations)

Sources: [research/object_detection/utils/target_assigner_utils.py:44-303]()

### Target Assignment Functions

| Function | Purpose | Input | Output |
|----------|---------|-------|--------|
| `compute_object_center_targets()` | Generate center heatmaps | GT boxes, labels, output shape | Center heatmap, weights |
| `compute_box_scale_targets()` | Generate size targets | GT boxes, output shape | Height/width targets, weights |
| `compute_offset_targets()` | Generate offset targets | GT boxes, output shape | Offset targets, weights |
| `assign_keypoints_to_instances()` | Match keypoints to boxes | GT boxes, keypoints | Keypoint assignments |

Sources: [research/object_detection/utils/target_assigner_utils.py:304-856]()

---

## Prediction and Post-Processing

### Peak Detection and Box Decoding

```mermaid
graph TB
    Heatmap["Object Heatmap<br/>[batch, H/4, W/4, num_classes]"]
    OffsetMap["Offset Map<br/>[batch, H/4, W/4, 2]"]
    SizeMap["Size Map<br/>[batch, H/4, W/4, 2]"]
    
    Heatmap --> MaxPool["Max Pooling<br/>kernel=max_pool_kernel_size<br/>(typically 3x3)"]
    MaxPool --> PeakMask["Peak Mask<br/>peaks = (heatmap == max_pooled)"]
    PeakMask --> TopK["top_k_feature_map_locations()<br/>Extract top k peaks per class"]
    
    TopK --> Scores["Scores<br/>[batch, k]"]
    TopK --> YIndices["Y Indices<br/>[batch, k]"]
    TopK --> XIndices["X Indices<br/>[batch, k]"]
    TopK --> Classes["Class Indices<br/>[batch, k]"]
    
    YIndices --> GatherOps["Gather Offsets & Sizes<br/>at (y, x) locations<br/>tf.gather_nd()"]
    XIndices --> GatherOps
    OffsetMap --> GatherOps
    SizeMap --> GatherOps
    
    GatherOps --> DecodeBoxes["prediction_tensors_to_boxes()<br/>ymin = y + offset_y - h/2<br/>xmin = x + offset_x - w/2<br/>ymax = y + offset_y + h/2<br/>xmax = x + offset_x + w/2"]
    
    DecodeBoxes --> Boxes["Detection Boxes<br/>[batch, k, 4]"]
    
    Boxes --> NormalizeBoxes["Normalize to [0, 1]<br/>Clip to image boundaries"]
    Scores --> CombineOutputs["Combine Outputs"]
    Classes --> CombineOutputs
    NormalizeBoxes --> CombineOutputs
    
    CombineOutputs --> FinalDetections["Final Detections<br/>boxes, scores, classes"]
    
    style FinalDetections fill:#e8f5e9
```

### Key Post-Processing Functions

**`top_k_feature_map_locations(feature_map, max_pool_kernel_size, k, per_channel)`**

Extracts the top-k scoring locations from a feature map using local maxima filtering.

- **Max pooling**: Identifies local peaks by comparing each location with its `max_pool_kernel_size` neighborhood
- **Peak filtering**: Only locations where `|value - max_pooled_value| < PEAK_EPSILON` are considered peaks
- **Top-k selection**: Returns top `k` peaks globally or per-channel
- **Safe k handling**: Automatically handles cases where `k > num_valid_locations` for TPU compatibility

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:260-368]()

**`prediction_tensors_to_boxes(y_indices, x_indices, height_width_predictions, offset_predictions)`**

Converts predicted center locations, sizes, and offsets to bounding boxes.

Box decoding formula:
```
y_center = y_index + y_offset
x_center = x_index + x_offset
ymin = clip(y_center - height/2, 0, output_height)
xmin = clip(x_center - width/2, 0, output_width)
ymax = clip(y_center + height/2, 0, output_height)
xmax = clip(x_center + width/2, 0, output_width)
```

**Important**: Coordinates are in output feature map space (stride 4). They must be converted to normalized coordinates by dividing by output dimensions and multiplying by stride.

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:371-426]()

### Keypoint Post-Processing

For keypoint estimation, CenterNet provides specialized functions:

**`prediction_tensors_to_keypoint_candidates(keypoint_heatmap_predictions, keypoint_heatmap_offsets, ...)`**

Extracts keypoint candidates from per-keypoint heatmaps:
1. Use `top_k_feature_map_locations(per_channel=True)` to get top candidates per keypoint type
2. Gather corresponding offsets at peak locations
3. Refine locations: `keypoint_location = peak_location + offset`
4. Filter candidates by score threshold
5. Return candidate locations, scores, and valid counts

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:465-592]()

---

## Configuration System

CenterNet uses Protocol Buffers for configuration. The configuration is defined in `center_net.proto`.

### Configuration Structure

```mermaid
graph TB
    CenterNet["CenterNet Config"]
    
    CenterNet --> NumClasses["num_classes: int"]
    CenterNet --> FeatureExtractor["feature_extractor:<br/>CenterNetFeatureExtractor"]
    CenterNet --> ImageResizer["image_resizer:<br/>ImageResizer"]
    CenterNet --> UseDepthwise["use_depthwise: bool"]
    CenterNet --> ObjectCenter["object_center_params:<br/>ObjectCenterParams"]
    CenterNet --> ObjectDetection["object_detection_task:<br/>ObjectDetection"]
    CenterNet --> KeypointTasks["keypoint_estimation_task:<br/>repeated KeypointEstimation"]
    CenterNet --> KeypointLabelMap["keypoint_label_map_path:<br/>string"]
    
    ObjectCenter --> CenterLossWeight["object_center_loss_weight"]
    ObjectCenter --> CenterClassLoss["classification_loss"]
    ObjectCenter --> HeatmapBiasInit["heatmap_bias_init"]
    ObjectCenter --> MinBoxOverlap["min_box_overlap_iou"]
    ObjectCenter --> MaxBoxPreds["max_box_predictions"]
    ObjectCenter --> CenterHeadParams["center_head_params:<br/>PredictionHeadParams"]
    ObjectCenter --> PeakKernelSize["peak_max_pool_kernel_size"]
    
    ObjectDetection --> DetLossWeight["task_loss_weight"]
    ObjectDetection --> OffsetLossWeight["offset_loss_weight"]
    ObjectDetection --> ScaleLossWeight["scale_loss_weight"]
    ObjectDetection --> LocalizationLoss["localization_loss"]
    ObjectDetection --> ScaleHeadParams["scale_head_params:<br/>PredictionHeadParams"]
    ObjectDetection --> OffsetHeadParams["offset_head_params:<br/>PredictionHeadParams"]
    
    KeypointTasks --> TaskName["task_name: string"]
    KeypointTasks --> KpClassName["keypoint_class_name: string"]
    KeypointTasks --> KpLoss["loss: Loss"]
    KeypointTasks --> KpHeadParams["heatmap_head_params,<br/>offset_head_params,<br/>regress_head_params"]
    KeypointTasks --> KpPostProcessing["candidate_search_scale,<br/>candidate_ranking_mode,<br/>box_scale, etc."]
    
    style CenterNet fill:#e1f5ff
    style ObjectCenter fill:#fff4e1
    style ObjectDetection fill:#e8f5e9
    style KeypointTasks fill:#fce4ec
```

### PredictionHeadParams

Allows customization of prediction head architecture:

```protobuf
message PredictionHeadParams {
  repeated int32 num_filters = 1;    // e.g., [256, 128] for 2-layer head
  repeated int32 kernel_sizes = 2;   // e.g., [3, 3]
}
```

**Default**: If not specified, heads use a single 3×3 convolution with 256 filters.

### Example Configuration Snippet

```protobuf
center_net {
  num_classes: 90
  feature_extractor {
    type: "resnet_v1_50_fpn"
  }
  image_resizer {
    fixed_shape_resizer {
      height: 512
      width: 512
    }
  }
  object_center_params {
    object_center_loss_weight: 1.0
    heatmap_bias_init: -2.19
    min_box_overlap_iou: 0.7
    max_box_predictions: 100
    classification_loss {
      penalty_reduced_logistic_focal_loss {
        alpha: 2.0
        beta: 4.0
      }
    }
    center_head_params {
      num_filters: [256, 128]
      kernel_sizes: [3, 3]
    }
  }
  object_detection_task {
    task_loss_weight: 1.0
    offset_loss_weight: 1.0
    scale_loss_weight: 0.1
    localization_loss {
      l1_localization_loss {}
    }
  }
}
```

Sources: [research/object_detection/protos/center_net.proto:14-294]()

---

## Model Builder Integration

The `model_builder.build()` function constructs CenterNet models from configuration.

### Factory Pattern for Feature Extractors

```mermaid
graph LR
    Config["center_net.proto<br/>feature_extractor.type"]
    
    Config --> Lookup["CENTER_NET_EXTRACTOR_FUNCTION_MAP<br/>(model_builder.py)"]
    
    Lookup --> ResNetV2["resnet_v2_50<br/>resnet_v2_101"]
    Lookup --> ResNetV1FPN["resnet_v1_18_fpn<br/>resnet_v1_50_fpn<br/>resnet_v1_101_fpn"]
    Lookup --> Hourglass["hourglass_10<br/>hourglass_20<br/>hourglass_52<br/>hourglass_104"]
    Lookup --> MobileNet["mobilenet_v2<br/>mobilenet_v2_fpn"]
    
    ResNetV2 --> ResNetFunc["center_net_resnet_feature_extractor<br/>.resnet_v2_XX()"]
    ResNetV1FPN --> ResNetFPNFunc["center_net_resnet_v1_fpn_feature_extractor<br/>.resnet_v1_XX_fpn()"]
    Hourglass --> HourglassFunc["center_net_hourglass_feature_extractor<br/>.hourglass_XX()"]
    MobileNet --> MobileNetFunc["center_net_mobilenet_v2_feature_extractor<br/>.mobilenet_v2()"]
    
    ResNetFunc --> FeatureExtractor["CenterNetFeatureExtractor<br/>instance"]
    ResNetFPNFunc --> FeatureExtractor
    HourglassFunc --> FeatureExtractor
    MobileNetFunc --> FeatureExtractor
    
    style Config fill:#e1f5ff
    style FeatureExtractor fill:#e8f5e9
```

### Model Construction Flow

The `_build_center_net_model()` function orchestrates model construction:

1. **Feature Extractor**: Instantiated via `CENTER_NET_EXTRACTOR_FUNCTION_MAP[feature_type]`
2. **Object Center Params**: Parsed from config, includes classification loss and heatmap parameters
3. **Object Detection Params**: Contains localization loss and loss weights for offset/scale
4. **Keypoint Tasks**: List of keypoint estimation tasks with per-task configurations
5. **CenterNetMetaArch**: Assembled with all components

**Key Functions**:
- `_build_center_net_feature_extractor(feature_extractor_config)`: Creates feature extractor
- `_build_center_net_model(center_net_config, is_training)`: Builds complete model

Sources: [research/object_detection/builders/model_builder.py:858-1150]()

### Feature Extractor Map (TF2)

| Config String | Factory Function | Feature Extractor Class |
|--------------|------------------|------------------------|
| `resnet_v2_50` | `center_net_resnet_feature_extractor.resnet_v2_50` | `CenterNetResnetFeatureExtractor` |
| `resnet_v2_101` | `center_net_resnet_feature_extractor.resnet_v2_101` | `CenterNetResnetFeatureExtractor` |
| `resnet_v1_18_fpn` | `center_net_resnet_v1_fpn_feature_extractor.resnet_v1_18_fpn` | `CenterNetResnetV1FpnFeatureExtractor` |
| `resnet_v1_50_fpn` | `center_net_resnet_v1_fpn_feature_extractor.resnet_v1_50_fpn` | `CenterNetResnetV1FpnFeatureExtractor` |
| `hourglass_10` | `center_net_hourglass_feature_extractor.hourglass_10` | `CenterNetHourglassFeatureExtractor` |
| `hourglass_52` | `center_net_hourglass_feature_extractor.hourglass_52` | `CenterNetHourglassFeatureExtractor` |
| `mobilenet_v2` | `center_net_mobilenet_v2_feature_extractor.mobilenet_v2` | `CenterNetMobileNetV2FeatureExtractor` |
| `mobilenet_v2_fpn` | `center_net_mobilenet_v2_fpn_feature_extractor.mobilenet_v2_fpn` | `CenterNetMobileNetV2FPNFeatureExtractor` |

Sources: [research/object_detection/builders/model_builder.py:149-178]()

---

## Key Implementation Details

### Coordinate Spaces

CenterNet operates in multiple coordinate spaces that must be carefully tracked:

| Space | Description | Example Shape | Conversion |
|-------|-------------|---------------|------------|
| Input Image | Original input pixels | `[H, W]` | - |
| True Image | After padding/resizing | `[H_true, W_true]` | Tracked via `true_image_shapes` |
| Output Feature Map | After stride-4 backbone | `[H/4, W/4]` | Divide by 4 |
| Normalized | [0, 1] coordinates | `[0-1, 0-1]` | Divide by true image shape |

**Important Conversions**:
- Output to input: `multiply by 4`
- Output to normalized: `divide by (true_shape / 4)` or equivalently `multiply by 4 / true_shape`
- The function `convert_strided_predictions_to_normalized_boxes()` handles these conversions

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1453-1547]()

### TF Lite Compatibility

Several design decisions support TF Lite deployment:

1. **`tf.gather_nd()` instead of `tf.gather(..., batch_dims=1)`**: TF Lite doesn't support `batch_dims > 0`
2. **Combined indices**: Pre-compute batch indices and combine with spatial indices
3. **Safe top-k**: Handle cases where `k > num_elements` by padding with zeros

Example pattern for TF Lite-compatible gathering:
```python
combined_indices = tf.stack([
    _multi_range(batch_size, value_repetitions=num_boxes),
    tf.reshape(y_indices, [-1]),
    tf.reshape(x_indices, [-1])
], axis=1)
gathered_values = tf.gather_nd(tensor, combined_indices)
```

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:395-406](), [research/object_detection/meta_architectures/center_net_meta_arch.py:519-527]()

### Multi-Output Support for Hourglass

The Hourglass architecture produces multiple feature maps (one per hourglass module). CenterNet can leverage this for multi-scale supervision:

- `num_feature_outputs > 1`: Hourglass networks
- Prediction heads applied to all outputs
- Losses computed for each output and summed
- Final predictions come from the last output

Sources: [research/object_detection/models/center_net_hourglass_feature_extractor.py:60-64]()

---

## Summary

The CenterNet meta architecture implements anchor-free object detection through:

1. **Flexible Feature Extraction**: Multiple backbone options (ResNet, MobileNet, Hourglass) via `CenterNetFeatureExtractor` base class
2. **Multi-Head Prediction**: Shared feature maps feed task-specific heads created by `make_prediction_net()`
3. **Gaussian Target Assignment**: Ground truth converted to heatmaps with Gaussian kernels for robust training
4. **Peak-Based Detection**: Post-processing via `top_k_feature_map_locations()` and `prediction_tensors_to_boxes()`
5. **Extensible Configuration**: Protocol buffer definitions enable flexible model specification
6. **Factory-Based Construction**: `model_builder` provides clean integration with training pipelines

**Key Advantages**:
- No anchor boxes or NMS required during training (NMS still used in some post-processing scenarios)
- Single-stage detection with competitive accuracy
- Supports multiple tasks (detection, keypoints, masks via DeepMAC extension)
- TF Lite compatible for mobile deployment

Sources: [research/object_detection/meta_architectures/center_net_meta_arch.py:1-50](), [research/object_detection/builders/model_builder.py:858-1150]()

---

