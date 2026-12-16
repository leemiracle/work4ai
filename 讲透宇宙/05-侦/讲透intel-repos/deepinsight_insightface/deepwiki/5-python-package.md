<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 5 Python Package · fetched 2026-11-19 -->

# Python Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/in_swapper/inswapper_main.py](examples/in_swapper/inswapper_main.py)
- [python-package/README.md](python-package/README.md)
- [python-package/insightface/__init__.py](python-package/insightface/__init__.py)
- [python-package/insightface/app/__init__.py](python-package/insightface/app/__init__.py)
- [python-package/insightface/app/face_analysis.py](python-package/insightface/app/face_analysis.py)
- [python-package/insightface/model_zoo/__init__.py](python-package/insightface/model_zoo/__init__.py)
- [python-package/insightface/model_zoo/inswapper.py](python-package/insightface/model_zoo/inswapper.py)
- [python-package/insightface/model_zoo/model_store.py](python-package/insightface/model_zoo/model_store.py)
- [python-package/insightface/model_zoo/model_zoo.py](python-package/insightface/model_zoo/model_zoo.py)
- [python-package/insightface/utils/__init__.py](python-package/insightface/utils/__init__.py)
- [python-package/insightface/utils/download.py](python-package/insightface/utils/download.py)
- [python-package/insightface/utils/face_align.py](python-package/insightface/utils/face_align.py)
- [python-package/insightface/utils/filesystem.py](python-package/insightface/utils/filesystem.py)
- [python-package/insightface/utils/storage.py](python-package/insightface/utils/storage.py)
- [python-package/pyproject.toml](python-package/pyproject.toml)
- [python-package/setup.py](python-package/setup.py)

</details>



The InsightFace Python Package provides a user-friendly interface to access InsightFace's face analysis capabilities. It offers tools for face detection, recognition, alignment, attribute analysis, and face swapping with a simple API. This page documents the structure, usage, and components of the Python package.

For information about the C++ SDK implementation, see [C++ SDK](#3.3).

## Architecture Overview

The Python package is organized into several modules that work together to provide a complete face analysis solution:

```mermaid
graph TD
    A["insightface Python Package"] --> B["app"]
    A --> C["model_zoo"]
    A --> D["utils"]
    A --> E["data"]
    A --> F["thirdparty"]
    
    B --> B1["FaceAnalysis"]
    B --> B2["MaskRenderer"]
    
    C --> C1["ModelRouter"]
    C --> C2["ArcFaceONNX"]
    C --> C3["RetinaFace"]
    C --> C4["Landmark"]
    C --> C5["Attribute"]
    C --> C6["INSwapper"]
    
    D --> D1["Storage"]
    D --> D2["Download"]
    D --> D3["Face Alignment"]
    
    B1 --> G["get"]
    B1 --> H["prepare"]
    B1 --> I["draw_on"]
    
    C1 --> J["ONNX Models"]
    D1 --> J
```

Sources: [python-package/insightface/__init__.py:14-21](), [python-package/insightface/model_zoo/model_zoo.py:11-18](), [python-package/insightface/app/face_analysis.py:1-22]()

## Installation

### Requirements

The InsightFace package requires several dependencies to function properly:

```
numpy
onnx
onnxruntime
tqdm
requests
matplotlib
Pillow
scipy
scikit-learn
scikit-image
easydict
cython
albumentations
prettytable
```

Sources: [python-package/setup.py:44-59]()

### Installing the Package

You can install the InsightFace Python package using pip:

```
pip install insightface
```

For GPU inference support, you need to install `onnxruntime-gpu` manually:

```
pip install onnxruntime-gpu
```

Sources: [python-package/README.md:11-17]()

## Core Components

### FaceAnalysis App

The `FaceAnalysis` class is the main entry point for users, providing high-level functions for face analysis. It automatically loads and manages multiple models for different tasks.

```mermaid
graph TD
    A["FaceAnalysis"] --> B["prepare"]
    A --> C["get"]
    A --> D["draw_on"]
    
    B["prepare"] --> B1["Set detection threshold"]
    B --> B2["Set detection size"]
    B --> B3["Initialize models"]
    
    C["get"] --> C1["Detect faces"]
    C --> C2["Analyze face attributes"]
    C --> C3["Return Face objects"]
    
    D["draw_on"] --> D1["Draw bounding boxes"]
    D --> D2["Draw keypoints"]
    D --> D3["Add attributes text"]
```

Key methods:
- `prepare(ctx_id, det_thresh, det_size)`: Sets up detection parameters and initializes models
- `get(img, max_num, det_metric)`: Detects and analyzes faces in an image
- `draw_on(img, faces)`: Visualizes detection results on the image

Sources: [python-package/insightface/app/face_analysis.py:23-108]()

### Model Zoo

The `model_zoo` module manages the available models and provides a centralized way to load them. It includes a `ModelRouter` class that identifies and loads appropriate models based on their characteristics.

```mermaid
graph TD
    A["get_model"] --> B["Check if model exists"]
    B -->|"Yes"| C["Load model"]
    B -->|"No"| D["Download model"]
    D --> C
    
    C --> E["Create ModelRouter"]
    E --> F["Identify model type"]
    
    F -->|"Detection model"| G["Return RetinaFace"]
    F -->|"Recognition model"| H["Return ArcFaceONNX"]
    F -->|"Landmark model"| I["Return Landmark"]
    F -->|"Attribute model"| J["Return Attribute"]
    F -->|"Face swapper"| K["Return INSwapper"]
```

The `ModelRouter` class determines the model type based on input and output shapes of the ONNX file. This allows for automatic model selection without requiring explicit type specification.

Sources: [python-package/insightface/model_zoo/model_zoo.py:22-97]()

### Model Auto-Download Mechanism

InsightFace provides an automatic model downloading mechanism that retrieves models from the official repository when needed.

```mermaid
graph TD
    A["ensure_available"] --> B["download"]
    B --> C["Check if model exists"]
    C -->|"Yes"| D["Return model path"]
    C -->|"No"| E["Download from repository"]
    E --> F["Extract zip file"]
    F --> D
    
    G["download_onnx"] --> H["Check if model file exists"]
    H -->|"Yes"| I["Return model file path"]
    H -->|"No"| J["Download model file"]
    J --> I
```

Sources: [python-package/insightface/utils/storage.py:1-52]()

## Available Model Packs

InsightFace provides several pre-trained model packs with different performance characteristics:

| Name | Detection | Recognition | Alignment | Attributes | Size | Auto-Download |
|------|-----------|-------------|-----------|------------|------|---------------|
| **buffalo_l** | SCRFD-10GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 326MB | Yes |
| buffalo_m | SCRFD-2.5GF | ResNet50@WebFace600K | 2d106 & 3d68 | Gender&Age | 313MB | No |
| buffalo_s | SCRFD-500MF | MBF@WebFace600K | 2d106 & 3d68 | Gender&Age | 159MB | No |
| buffalo_sc | SCRFD-500MF | MBF@WebFace600K | - | - | 16MB | No |
| antelopev2 | SCRFD-10GF | ResNet100@Glint360K | 2d106 & 3d68 | Gender&Age | 407MB | No |

The default model pack is `buffalo_l`, which provides a good balance between accuracy and performance.

Sources: [python-package/README.md:69-84](), [python-package/insightface/utils/constant.py:1-3]()

## Basic Usage

Here's a simple example demonstrating how to use the InsightFace Python package for face analysis:

```python
import cv2
import numpy as np
import insightface
from insightface.app import FaceAnalysis
from insightface.data import get_image as ins_get_image

# Initialize the FaceAnalysis application
app = FaceAnalysis(providers=['CUDAExecutionProvider', 'CPUExecutionProvider'])

# Prepare the model
app.prepare(ctx_id=0, det_size=(640, 640))

# Get an image
img = ins_get_image('t1')

# Detect faces
faces = app.get(img)

# Draw the detection results
rimg = app.draw_on(img, faces)

# Save the result
cv2.imwrite("./t1_output.jpg", rimg)
```

Sources: [python-package/README.md:48-63]()

## Face Swapping

Starting from version 0.7, InsightFace added support for face swapping through the `INSwapper` model:

```python
import insightface
from insightface.app import FaceAnalysis
from insightface.data import get_image as ins_get_image

# Initialize face analysis
app = FaceAnalysis(name='buffalo_l')
app.prepare(ctx_id=0, det_size=(640, 640))

# Load the face swapper model
swapper = insightface.model_zoo.get_model('inswapper_128.onnx', download=True, download_zip=True)

# Get an image and detect faces
img = ins_get_image('t1')
faces = app.get(img)

# Select source face (face to be applied to others)
source_face = faces[2]

# Apply face swapping
result = img.copy()
for face in faces:
    result = swapper.get(result, face, source_face, paste_back=True)
```

Sources: [examples/in_swapper/inswapper_main.py:1-34]()

## API Reference

### FaceAnalysis Class

The main interface for face analysis tasks:

```python
FaceAnalysis(name=DEFAULT_MP_NAME, root='~/.insightface', allowed_modules=None, **kwargs)
```

Parameters:
- `name`: Model pack name (default: 'buffalo_l')
- `root`: Root directory for model storage
- `allowed_modules`: List of modules to load (e.g., ['detection', 'recognition'])
- `**kwargs`: Additional parameters passed to model initialization

Methods:
- `prepare(ctx_id, det_thresh=0.5, det_size=(640, 640))`: Prepares models for inference
- `get(img, max_num=0, det_metric='default')`: Detects and analyzes faces in an image
- `draw_on(img, faces)`: Draws detection results on an image

Sources: [python-package/insightface/app/face_analysis.py:23-108]()

### ModelRouter Class

Routes model loading based on ONNX file characteristics:

```python
ModelRouter(onnx_file)
```

Methods:
- `get_model(**kwargs)`: Returns the appropriate model instance based on the ONNX file

Sources: [python-package/insightface/model_zoo/model_zoo.py:35-59]()

## Model Storage and Management

Models are stored in `~/.insightface/models/` by default. When a model is requested but not found locally, the package will attempt to download it automatically from the official repository.

For versions >= 0.3.3, models are downloaded automatically when initializing `FaceAnalysis`. For version 0.3.2, models need to be downloaded manually using the CLI:

```
insightface-cli model.download buffalo_l
```

Custom models can be used by placing them in a directory under `~/.insightface/models/` and specifying the directory name when initializing `FaceAnalysis`.

Sources: [python-package/README.md:102-114](), [python-package/insightface/utils/storage.py:1-52]()

## Version History

Important version changes:

- **0.7.1 (2022-12-14)**: Changed model downloading provider to cloudfront
- **0.7.0 (2022-11-28)**: Added face swapping model and set default ORT provider to CUDA and CPU
- **0.6.0 (2022-01-29)**: Added pose estimation in face-analysis app and changed model download URL
- **Prior to 0.2**: Used MXNet as inference backend
- **0.2 and later**: Uses ONNX Runtime as inference backend

Sources: [python-package/README.md:19-46](), [python-package/insightface/__init__.py:14]()

## Implementation Details

### Model Inference

InsightFace uses ONNX Runtime for model inference, which provides cross-platform compatibility and optimized performance. The package supports both CPU and GPU inference through appropriate ONNX Runtime providers.

The default providers are:
```python
['CUDAExecutionProvider', 'CPUExecutionProvider']
```

This ensures that GPU is used when available, falling back to CPU otherwise.

Sources: [python-package/insightface/model_zoo/model_zoo.py:70-74]()

### Face Alignment

Face alignment is a critical preprocessing step for face recognition. The package includes utilities for aligning faces based on detected keypoints:

```mermaid
graph TD
    A["detect_face"] --> B["extract_keypoints"]
    B --> C["estimate_norm"]
    C --> D["norm_crop"]
    D --> E["aligned_face"]
```

The alignment process transforms the face to a standardized position and orientation, which improves the accuracy of face recognition.

Sources: [python-package/insightface/utils/face_align.py:1-103]()

## Integrations and Applications

InsightFace Python package is used in various applications and services, including:

1. Face recognition systems
2. Face swapping applications
3. Age and gender estimation
4. Face-based authentication
5. Picsi.AI Discord bot for face swapping

The Picsi.AI Discord bot, for example, uses InsightFace's face swapping models to provide face swapping services through Discord.

Sources: [web-demos/swapping_discord/README.md:1-13]()

## Best Practices

1. **GPU Acceleration**: Use GPU acceleration when available for significantly better performance
2. **Detection Size**: Tune the detection size based on your use case. Larger sizes improve accuracy but require more computational resources
3. **Model Selection**: Choose a model pack based on your performance requirements and resource constraints
4. **Face Quality**: For recognition tasks, use high-quality, frontal-view face images without occlusions
5. **Batch Processing**: When processing multiple images, consider implementing batch processing for better efficiency

## Troubleshooting

Common issues and solutions:

1. **Import Error**: Ensure onnxruntime is installed. For GPU support, install onnxruntime-gpu manually
2. **Model Download Failure**: Check internet connection or manually download models from the repository
3. **GPU Not Used**: Verify that CUDA and onnxruntime-gpu are properly installed and compatible
4. **Low Recognition Accuracy**: Ensure proper face alignment and use higher quality images
5. **Memory Issues**: Consider using a smaller model pack or reducing image sizes

---

