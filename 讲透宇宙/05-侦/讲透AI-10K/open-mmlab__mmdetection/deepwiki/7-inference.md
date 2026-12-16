<!-- source: DeepWiki mcp.deepwiki.com · repo open-mmlab/mmdetection · page 7 Inference · fetched 2026-11-19 -->

# Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-l_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_a_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_lvis.py)
- [configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py](configs/glip/lvis/glip_atss_swin-t_bc_fpn_dyhead_pretrain_zeroshot_mini-lvis.py)
- [demo/image_demo.py](demo/image_demo.py)
- [mmdet/apis/__init__.py](mmdet/apis/__init__.py)
- [mmdet/apis/inference.py](mmdet/apis/inference.py)
- [mmdet/evaluation/functional/class_names.py](mmdet/evaluation/functional/class_names.py)
- [mmdet/evaluation/metrics/lvis_metric.py](mmdet/evaluation/metrics/lvis_metric.py)
- [mmdet/models/detectors/base.py](mmdet/models/detectors/base.py)
- [mmdet/models/detectors/cascade_rcnn.py](mmdet/models/detectors/cascade_rcnn.py)
- [mmdet/models/detectors/fast_rcnn.py](mmdet/models/detectors/fast_rcnn.py)
- [mmdet/models/detectors/grid_rcnn.py](mmdet/models/detectors/grid_rcnn.py)
- [mmdet/models/detectors/htc.py](mmdet/models/detectors/htc.py)
- [mmdet/models/detectors/mask_scoring_rcnn.py](mmdet/models/detectors/mask_scoring_rcnn.py)
- [mmdet/models/detectors/reppoints_detector.py](mmdet/models/detectors/reppoints_detector.py)
- [mmdet/models/detectors/rpn.py](mmdet/models/detectors/rpn.py)
- [mmdet/models/detectors/single_stage.py](mmdet/models/detectors/single_stage.py)
- [mmdet/models/detectors/two_stage.py](mmdet/models/detectors/two_stage.py)

</details>



This document describes the inference system in MMDetection, which allows you to perform object detection on images or videos using pre-trained models. Inference refers to the process of applying a trained model to make predictions on new data. For information about training models, see [Training](#6).

## Overview

MMDetection provides a comprehensive and flexible inference system that supports various object detection tasks, including:

- Single-stage and two-stage object detection
- Instance segmentation
- Multi-object tracking
- Text-guided detection (with models like GLIP and Grounding DINO)

The inference system is designed to be easy to use while offering advanced customization options for specific needs.

```mermaid
flowchart LR
    subgraph "Inference Process"
        direction LR
        Input["Input\n(Image/Video)"] --> ModelInit["Model Initialization\ninit_detector()"]
        ModelInit --> Inference["Inference\ninference_detector()"]
        Inference --> Results["Detection Results\nDetDataSample"]
    end
    
    subgraph "Configuration"
        Config["Config File"] --> ModelInit
        Checkpoint["Pre-trained Weights"] --> ModelInit
    end
    
    subgraph "Visualization/Usage"
        Results --> Visualize["Visualize Results"]
        Results --> Save["Save Results"]
        Results --> Process["Post-processing"]
    end
```

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/inference.py:122-196]()
- [demo/image_demo.py:174-189]()

## Inference Architecture

MMDetection inference is built around several key components:

1. **Model Initialization**: Loading model architectures and weights
2. **Test Pipeline**: Transforming input data for model consumption
3. **Inference Engine**: Performing the actual inference
4. **Result Processing**: Converting raw predictions to structured formats

```mermaid
flowchart TD
    subgraph "Model Architecture"
        direction TB
        BaseDetector["BaseDetector"] --> SingleStage["SingleStageDetector"]
        BaseDetector --> TwoStage["TwoStageDetector"]
        SingleStage --> |e.g.| RetinaNet["RetinaNet, YOLO, etc."]
        TwoStage --> |e.g.| FasterRCNN["Faster R-CNN, Mask R-CNN, etc."]
    end
    
    subgraph "Inference Flow"
        direction TB
        Input["Input Image"] --> DataPrep["Data\nPreprocessing"]
        DataPrep --> Extract["Feature\nExtraction"]
        Extract --> HeadInfer["Head\nInference"]
        HeadInfer --> PostProc["Post-\nprocessing"]
        PostProc --> Result["Prediction\nResults"]
    end

    Input -.- DataPrep
    BaseDetector -.- Extract
    SingleStage -.- HeadInfer
    TwoStage -.- HeadInfer
```

Sources:
- [mmdet/models/detectors/base.py:17-156]()
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()

### Inference Components

#### BaseDetector

At the heart of the inference system is the `BaseDetector` class, which provides the foundational infrastructure for all detection models. It defines the common interface for forward pass, prediction, and feature extraction.

Key methods of `BaseDetector`:
- `forward`: The unified entry point that dispatches to appropriate methods
- `predict`: Abstract method implemented by subclasses for prediction with post-processing
- `extract_feat`: Abstract method for feature extraction
- `add_pred_to_datasample`: Adds predictions to data samples

Sources:
- [mmdet/models/detectors/base.py:17-156]()

#### Detector Types

MMDetection supports two main types of detectors:

1. **SingleStageDetector**: Directly predicts object locations and categories from feature maps
   - Examples: RetinaNet, YOLO, RepPoints

2. **TwoStageDetector**: Uses a region proposal network (RPN) to generate regions of interest, followed by a second stage for classification and regression
   - Examples: Faster R-CNN, Mask R-CNN, Cascade R-CNN

Both detector types implement their own version of the `predict` method to handle their specific inference flow.

Sources:
- [mmdet/models/detectors/single_stage.py:13-149]()
- [mmdet/models/detectors/two_stage.py:16-243]()
- [mmdet/models/detectors/cascade_rcnn.py:8-29]()
- [mmdet/models/detectors/mask_scoring_rcnn.py:8-31]()

## Inference API

MMDetection provides several API functions for inference:

### Model Initialization

```python
model = init_detector(config, checkpoint, device='cuda:0')
```

The `init_detector` function initializes a model from a configuration file and optionally loads weights from a checkpoint.

Parameters:
- `config`: Path to the config file or a Config object
- `checkpoint`: Path to the checkpoint file (optional)
- `palette`: Color palette for visualization
- `device`: Device to run inference on (e.g., 'cuda:0', 'cpu')
- `cfg_options`: Options to override config settings

Sources:
- [mmdet/apis/inference.py:26-116]()
- [mmdet/apis/__init__.py:1-9]()

### Basic Inference

```python
results = inference_detector(model, images)
```

The `inference_detector` function performs inference on one or more images.

Parameters:
- `model`: The detector model
- `imgs`: Input image(s) - can be a path string, numpy array, or a list/tuple of these
- `test_pipeline`: Custom test pipeline (optional)
- `text_prompt`: Text prompt for text-guided detection models (optional)
- `custom_entities`: Flag for customizing entity names in text prompts (optional)

Returns:
- `DetDataSample` or list of `DetDataSample` containing detection results

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/apis/__init__.py:1-9]()

### Asynchronous Inference

```python
results = await async_inference_detector(model, images)
```

The `async_inference_detector` function provides asynchronous inference capabilities.

Sources:
- [mmdet/apis/inference.py:200-245]()
- [mmdet/apis/__init__.py:1-9]()

### High-level Inferencer

MMDetection also provides a higher-level `DetInferencer` class for easier inference:

```python
inferencer = DetInferencer(model='rtmdet-s', weights='xxx.pth', device='cuda:0')
inferencer(inputs='demo.jpg', out_dir='outputs')
```

Sources:
- [demo/image_demo.py:174-189]()
- [mmdet/apis/__init__.py:1-9]()

## Inference Workflow

The following diagram illustrates the detailed inference workflow in MMDetection:

```mermaid
sequenceDiagram
    participant User
    participant API as "Inference API"
    participant Model as "Detector Model"
    participant Pipeline as "Test Pipeline"
    participant Backbone
    participant Neck
    participant Head as "Detection Head"
    
    User->>API: init_detector(config, checkpoint)
    API->>Model: build model
    API->>Model: load weights
    User->>API: inference_detector(model, image)
    API->>Pipeline: prepare data
    Pipeline->>Pipeline: transform image
    API->>Model: model.test_step(data)
    Model->>Model: model.predict(inputs, data_samples)
    Model->>Backbone: extract_feat(inputs)
    Backbone->>Neck: forward(features)
    Note over Model: SingleStageDetector path
    Model->>Head: bbox_head.predict(feats, data_samples)
    Note over Model: TwoStageDetector path
    Model->>Head: rpn_head.predict(feats, data_samples)
    Model->>Head: roi_head.predict(feats, proposals, data_samples)
    Model->>Model: add_pred_to_datasample(data_samples, results)
    Model->>API: return data_samples
    API->>User: return detection results
```

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/base.py:58-117]()
- [mmdet/models/detectors/single_stage.py:81-114]()
- [mmdet/models/detectors/two_stage.py:196-243]()

### Data Flow During Inference

```mermaid
flowchart TD
    subgraph "Input Formats"
        ImagePath["Image Path"] 
        NumpyArray["Numpy Array"]
        ImageList["List of Images"]
    end
    
    subgraph "Data Preprocessing"
        TestPipeline["Test Pipeline"]
        LoadImage["Load Image"]
        Resize["Resize"]
        Normalize["Normalize"]
        Pad["Pad"]
        ToTensor["To Tensor"]
        PackDetInputs["Pack Det Inputs"]
    end
    
    subgraph "Model Execution"
        ForwardPass["Forward Pass"]
        FeatureExtraction["Feature Extraction"]
        PredictionHeads["Prediction Heads"]
        PostProcess["Post-processing"]
    end
    
    subgraph "Output Format"
        DetDataSample["DetDataSample"]
        PredInstances["pred_instances:\n- bboxes\n- scores\n- labels\n- masks (optional)"]
    end
    
    ImagePath --> LoadImage
    NumpyArray --> LoadImage
    ImageList --> LoadImage
    
    LoadImage --> Resize --> Normalize --> Pad --> ToTensor --> PackDetInputs
    
    PackDetInputs --> ForwardPass
    ForwardPass --> FeatureExtraction --> PredictionHeads --> PostProcess
    
    PostProcess --> DetDataSample
    DetDataSample --> PredInstances
```

Sources:
- [mmdet/apis/inference.py:122-196]()
- [mmdet/models/detectors/base.py:130-156]()

## Using the Inference API

### Basic Usage Example

```python
from mmdet.apis import init_detector, inference_detector

# Initialize the detector
config = 'configs/faster_rcnn/faster_rcnn_r50_fpn_1x_coco.py'
checkpoint = 'checkpoints/faster_rcnn_r50_fpn_1x_coco_20200130-047c8118.pth'
model = init_detector(config, checkpoint, device='cuda:0')

# Perform inference
img = 'test.jpg'  # or a numpy array
result = inference_detector(model, img)

# Process the results
bboxes = result.pred_instances.bboxes
labels = result.pred_instances.labels
scores = result.pred_instances.scores
```

### Text-guided Detection

For models that support text-guided detection (like GLIP or Grounding DINO):

```python
# Using predefined categories
result = inference_detector(model, img, text_prompt="$: coco")

# Using custom text prompt
result = inference_detector(model, img, text_prompt="a red car in the upper right corner")

# Using custom entity names
result = inference_detector(model, img, text_prompt="car . person . dog .", custom_entities=True)
```

Sources:
- [demo/image_demo.py:10-47]()
- [mmdet/apis/inference.py:122-196]()

## Using DetInferencer

The `DetInferencer` class provides a more user-friendly interface for inference:

```python
from mmdet.apis import DetInferencer

# Initialize the inferencer
inferencer = DetInferencer(
    model='rtmdet-s',  # Model name or config file
    weights='path/to/weights.pth',  # Optional
    device='cuda:0',
    palette='coco'
)

# Perform inference
inferencer(
    inputs='image.jpg',  # Can be a file, directory, or list
    out_dir='outputs',
    pred_score_thr=0.3,  # Score threshold
    show=False,  # Display results
    print_result=True,  # Print results
)
```

Sources:
- [demo/image_demo.py:57-192]()
- [mmdet/apis/__init__.py:1-9]()

## Output Format

The inference results are returned as `DetDataSample` objects, which contain:

- `pred_instances`: Contains prediction results with these attributes:
  - `bboxes`: Bounding boxes with shape (N, 4) in (x1, y1, x2, y2) format
  - `scores`: Classification scores with shape (N,)
  - `labels`: Class labels with shape (N,)
  - `masks`: Instance masks (for instance segmentation) with shape (N, H, W)

Example of parsing predictions:

```python
result = inference_detector(model, img)

# Access prediction results
bboxes = result.pred_instances.bboxes.cpu().numpy()
scores = result.pred_instances.scores.cpu().numpy()
labels = result.pred_instances.labels.cpu().numpy()

# Filter by score threshold
valid_indices = scores > 0.5
filtered_bboxes = bboxes[valid_indices]
filtered_labels = labels[valid_indices]
```

Sources:
- [mmdet/models/detectors/base.py:130-156]()
- [mmdet/apis/inference.py:122-196]()

## Advanced Inference

### Multi-Object Tracking

MMDetection also supports inference for multi-object tracking models:

```python
from mmdet.apis import init_track_model, inference_mot

model = init_track_model(config, checkpoint, device='cuda:0')
result = inference_mot(model, img, frame_id, video_len)
```

Sources:
- [mmdet/apis/inference.py:269-302]()
- [mmdet/apis/inference.py:305-372]()

### Batch Inference

For processing multiple images efficiently:

```python
images = ['img1.jpg', 'img2.jpg', 'img3.jpg']
results = inference_detector(model, images)  # Returns a list of results
```

Sources:
- [mmdet/apis/inference.py:122-196]()

## Performance Considerations

To optimize inference performance:

1. **Batch Processing**: Process multiple images in a batch when possible
2. **Device Selection**: Use GPU for faster inference with `device='cuda:0'`
3. **Input Resolution**: Lower resolution inputs process faster but may reduce detection quality
4. **Score Threshold**: Set appropriate `pred_score_thr` to filter low-confidence detections
5. **Half-precision**: Some models support FP16 inference for faster processing

## Conclusion

MMDetection provides a powerful and flexible inference system for object detection tasks. Through the `init_detector` and `inference_detector` functions, users can easily perform inference with pre-trained models, while advanced options allow for customization of the inference process for specific needs.

For more information on specific model types, see [Models](#4).

---

