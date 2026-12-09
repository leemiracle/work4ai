<!-- source: DeepWiki mcp.deepwiki.com · repo modelscope/modelscope · page 6 Computer Vision · fetched 2026-11-28 -->

# Computer Vision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [docs/source/develop.md](docs/source/develop.md)
- [docs/source/develop_cn.md](docs/source/develop_cn.md)
- [modelscope/metainfo.py](modelscope/metainfo.py)
- [modelscope/models/cv/__init__.py](modelscope/models/cv/__init__.py)
- [modelscope/models/cv/robust_image_classification/__init__.py](modelscope/models/cv/robust_image_classification/__init__.py)
- [modelscope/models/cv/robust_image_classification/easyrobust_model.py](modelscope/models/cv/robust_image_classification/easyrobust_model.py)
- [modelscope/models/nlp/__init__.py](modelscope/models/nlp/__init__.py)
- [modelscope/outputs/outputs.py](modelscope/outputs/outputs.py)
- [modelscope/pipeline_inputs.py](modelscope/pipeline_inputs.py)
- [modelscope/pipelines/builder.py](modelscope/pipelines/builder.py)
- [modelscope/pipelines/cv/__init__.py](modelscope/pipelines/cv/__init__.py)
- [modelscope/pipelines/cv/image_matting_pipeline.py](modelscope/pipelines/cv/image_matting_pipeline.py)
- [modelscope/pipelines/nlp/__init__.py](modelscope/pipelines/nlp/__init__.py)
- [modelscope/preprocessors/__init__.py](modelscope/preprocessors/__init__.py)
- [modelscope/preprocessors/nlp/__init__.py](modelscope/preprocessors/nlp/__init__.py)
- [modelscope/utils/constant.py](modelscope/utils/constant.py)
- [modelscope/utils/cv/image_utils.py](modelscope/utils/cv/image_utils.py)
- [requirements/cv.txt](requirements/cv.txt)
- [tests/pipelines/test_image_matting.py](tests/pipelines/test_image_matting.py)
- [tests/pipelines/test_text_classification.py](tests/pipelines/test_text_classification.py)
- [tests/preprocessors/test_image.py](tests/preprocessors/test_image.py)
- [tests/run_config.yaml](tests/run_config.yaml)

</details>



This document provides a comprehensive guide to Computer Vision (CV) capabilities in ModelScope, covering task definitions, pipeline architectures, and implementation patterns for image and video processing tasks. For detailed information about specific image processing pipelines, see [Image Processing Pipelines](#6.1). For general pipeline concepts and the unified interface, see [Pipeline System](#2.2).

## Overview

ModelScope's Computer Vision module provides a unified interface for over 100 CV tasks spanning image classification, object detection, segmentation, image enhancement, video processing, and 3D reconstruction. All CV tasks are accessible through the same `pipeline()` interface while supporting task-specific models, preprocessors, and output formats.

The CV system is organized around the `Fields.cv` designation and integrates with ModelScope's core components through standardized task definitions, model loading, and preprocessing pipelines.

## CV Task Organization

ModelScope organizes CV tasks into logical categories defined in the `CVTasks` class, providing a comprehensive taxonomy for computer vision applications.

### Task Categories Diagram

```mermaid
graph TB
    subgraph "Core CV Tasks"
        ICls["image_classification"]
        IOD["image_object_detection"] 
        ISeg["image_segmentation"]
        FD["face_detection"]
        HD["human_detection"]
    end
    
    subgraph "OCR and Document"
        OcrDet["ocr_detection"]
        OcrRec["ocr_recognition"]
        TabRec["table_recognition"]
        LicPlate["license_plate_detection"]
    end
    
    subgraph "Image Enhancement"
        ISR["image_super_resolution"]
        IDenoise["image_denoising"]
        IColor["image_colorization"]
        IInpaint["image_inpainting"]
        IMatting["portrait_matting"]
    end
    
    subgraph "Human Analysis"
        FaceKP["face_2d_keypoints"]
        BodyKP["body_2d_keypoints"]
        FaceRec["face_recognition"]
        PedAttr["pedestrian_attribute_recognition"]
    end
    
    subgraph "Video Processing"
        VidOD["video_object_detection"]
        VidSeg["video_object_segmentation"]
        VidStab["video_stabilization"]
        VidSR["video_super_resolution"]
    end
    
    subgraph "3D and Advanced"
        Depth["image_depth_estimation"]
        Nerf["nerf_recon_acc"]
        Human3D["human_reconstruction"]
        Motion["motion_generation"]
    end
    
    Fields.cv --> ICls
    Fields.cv --> IOD
    Fields.cv --> ISeg
    Fields.cv --> FD
    Fields.cv --> HD
    Fields.cv --> OcrDet
    Fields.cv --> OcrRec
    Fields.cv --> TabRec
    Fields.cv --> LicPlate
    Fields.cv --> ISR
    Fields.cv --> IDenoise
    Fields.cv --> IColor
    Fields.cv --> IInpaint
    Fields.cv --> IMatting
    Fields.cv --> FaceKP
    Fields.cv --> BodyKP
    Fields.cv --> FaceRec
    Fields.cv --> PedAttr
    Fields.cv --> VidOD
    Fields.cv --> VidSeg
    Fields.cv --> VidStab
    Fields.cv --> VidSR
    Fields.cv --> Depth
    Fields.cv --> Nerf
    Fields.cv --> Human3D
    Fields.cv --> Motion
```

Sources: [modelscope/utils/constant.py:20-193](), [modelscope/metainfo.py:14-139]()

## CV Pipeline Architecture

CV pipelines in ModelScope follow a standardized three-stage processing pattern: preprocess → forward → postprocess, with task-specific implementations registered through the `PIPELINES` registry.

### CV Pipeline Flow Diagram

```mermaid
graph TD
    subgraph "Pipeline Entry"
        PipelineFunc["pipeline()"]
        TaskName["task='image-classification'"]
        ModelInput["model='damo/cv_resnet50_...'"]
    end
    
    subgraph "Pipeline Resolution"
        TaskLookup["Tasks.image_classification"]
        PipelineReg["PIPELINES.register_module()"]
        DefaultModel["DEFAULT_MODEL_FOR_PIPELINE"]
    end
    
    subgraph "Pipeline Components"
        LoadImage["LoadImage.convert_to_ndarray()"]
        CVPreprocessor["ImageClassificationPreprocessor"]
        CVModel["ResNet50/ViT/EfficientNet"]
        OutputFormat["OutputKeys.SCORES, OutputKeys.LABELS"]
    end
    
    subgraph "Execution Flow"
        Preprocess["preprocess(input)"]
        Forward["forward(preprocessed)"]
        Postprocess["postprocess(outputs)"]
    end
    
    PipelineFunc --> TaskLookup
    TaskName --> TaskLookup
    ModelInput --> DefaultModel
    TaskLookup --> PipelineReg
    
    PipelineReg --> LoadImage
    PipelineReg --> CVPreprocessor
    PipelineReg --> CVModel
    
    LoadImage --> Preprocess
    CVPreprocessor --> Preprocess
    Preprocess --> Forward
    CVModel --> Forward
    Forward --> Postprocess
    Postprocess --> OutputFormat
```

Sources: [modelscope/pipelines/builder.py:72-218](), [modelscope/pipelines/cv/__init__.py:1-327](), [modelscope/metainfo.py:630-1140]()

## Key Components

### Models and Backbones

CV models in ModelScope are defined in the `Models` class and registered with specific tasks. The system supports various architectures including ResNet, ViT, YOLO, and specialized models for different CV tasks.

Common model types include:
- **Classification models**: `classification_model`, `easyrobust_model`, `tinynas_classification`
- **Detection models**: `detection`, `realtime_object_detection`, `scrfd`, `retinaface`  
- **Segmentation models**: `cascade_mask_rcnn_swin`, `maskdino_swin`
- **Image enhancement**: `nafnet`, `rrdb`, `gpen`
- **Face analysis**: `arcface`, `mogface`, `mtcnn`

### Preprocessors

CV preprocessors handle image loading, normalization, and task-specific transformations. Key preprocessor types:

- `LoadImage`: Universal image loading and format conversion
- `ImageClassificationMmcvPreprocessor`: Classification-specific preprocessing  
- `ImageInstanceSegmentationPreprocessor`: Segmentation preprocessing
- `ImageRestorationPreprocessor`: Enhancement task preprocessing

### Input Types

CV tasks primarily accept `InputType.IMAGE` inputs, with some tasks supporting additional parameters:

| Task Category | Input Format | Example |
|---------------|--------------|---------|
| Basic Vision | `InputType.IMAGE` | Single image file/array |
| Image Enhancement | `{'img': IMAGE, 'mask': IMAGE}` | Image + mask for inpainting |
| Face Fusion | `{'template': IMAGE, 'user': IMAGE}` | Two images for fusion |
| Style Transfer | `{'content': IMAGE, 'style': IMAGE}` | Content + style images |

Sources: [modelscope/pipeline_inputs.py:94-328]()

### Output Formats

CV pipelines produce standardized outputs defined in `OutputKeys`, enabling consistent result handling across different tasks:

| Task Type | Output Keys | Description |
|-----------|-------------|-------------|
| Classification | `SCORES`, `LABELS` | Confidence scores and class labels |
| Detection | `BOXES`, `SCORES`, `LABELS` | Bounding boxes with confidence |
| Segmentation | `MASKS`, `SCORES`, `LABELS` | Segmentation masks |
| Keypoints | `KEYPOINTS`, `BOXES`, `SCORES` | 2D/3D keypoint coordinates |
| Enhancement | `OUTPUT_IMG` | Enhanced/processed image |
| Matting | `OUTPUT_IMG` | Alpha matte or RGBA image |

Sources: [modelscope/outputs/outputs.py:446-1094]()

## Task-to-Pipeline Mapping

ModelScope maintains a mapping between CV tasks and their default pipeline implementations through the `DEFAULT_MODEL_FOR_PIPELINE` dictionary, enabling automatic model selection and pipeline instantiation.

### Example Task Mappings

```mermaid
graph LR
    subgraph "Task Registration"
        ICTask["Tasks.image_classification"]
        IMTask["Tasks.portrait_matting"] 
        FDTask["Tasks.face_detection"]
        ODTask["Tasks.image_object_detection"]
    end
    
    subgraph "Pipeline Mapping"
        ICPipe["Pipelines.image_classification"]
        IMPipe["Pipelines.portrait_matting"]
        FDPipe["Pipelines.mog_face_detection"]
        ODPipe["Pipelines.object_detection"]
    end
    
    subgraph "Default Models"
        ICModel["'damo/cv_resnet50_...'"]
        IMModel["'damo/cv_unet_image-matting'"]
        FDModel["'damo/cv_resnet101_face-detection_...'"]
        ODModel["'damo/cv_vit_object-detection_coco'"]
    end
    
    ICTask --> ICPipe
    IMTask --> IMPipe  
    FDTask --> FDPipe
    ODTask --> ODPipe
    
    ICPipe --> ICModel
    IMPipe --> IMModel
    FDPipe --> FDModel
    ODPipe --> ODModel
```

Sources: [modelscope/metainfo.py:630-1140]()

## Usage Examples

### Basic Image Classification

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks

# Using default model
classifier = pipeline(Tasks.image_classification)
result = classifier('path/to/image.jpg')
# Returns: {'scores': [0.9, 0.1, ...], 'labels': ['dog', 'cat', ...]}

# Using specific model
classifier = pipeline(
    Tasks.image_classification, 
    model='damo/cv_resnet50_image-classification_ImageNet'
)
```

### Image Matting Pipeline

```python
from modelscope.pipelines import pipeline
from modelscope.utils.constant import Tasks
from modelscope.outputs import OutputKeys

matting_pipeline = pipeline(Tasks.portrait_matting)
result = matting_pipeline('portrait.jpg')
alpha_matte = result[OutputKeys.OUTPUT_IMG]  # RGBA image with alpha channel
```

### Object Detection with Custom Preprocessing

```python
from modelscope.pipelines import pipeline  
from modelscope.utils.constant import Tasks

detector = pipeline(
    Tasks.image_object_detection,
    model='damo/cv_vit_object-detection_coco'
)

result = detector('street_scene.jpg')
boxes = result[OutputKeys.BOXES]      # [[x1,y1,x2,y2], ...]
scores = result[OutputKeys.SCORES]    # [0.95, 0.87, ...]  
labels = result[OutputKeys.LABELS]    # ['person', 'car', ...]
```

Sources: [tests/pipelines/test_image_matting.py:14-65](), [modelscope/pipelines/cv/image_matting_pipeline.py:24-69]()

## Integration with Core Framework

CV pipelines integrate seamlessly with ModelScope's core framework components:

- **Registry System**: CV pipelines register with `PIPELINES` using task-specific decorators
- **Model Loading**: Automatic model download and caching through `Model.from_pretrained()`
- **Device Management**: GPU/CPU placement handled automatically by the framework
- **Preprocessing**: Unified preprocessing interface with task-specific implementations
- **Hub Integration**: Direct model loading from ModelScope Hub with revision control

The CV module leverages the framework's plugin system for extending functionality and supports both local and remote model execution through the unified pipeline interface.

Sources: [modelscope/pipelines/builder.py:25-55](), [modelscope/pipelines/cv/__init__.py:129-327](), [modelscope/metainfo.py:1-262]()

---

