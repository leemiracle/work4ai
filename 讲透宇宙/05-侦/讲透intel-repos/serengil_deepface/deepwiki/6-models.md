<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 6 Models · fetched 2026-11-19 -->

# Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/modules/demography.py](deepface/modules/demography.py)
- [deepface/modules/detection.py](deepface/modules/detection.py)
- [deepface/modules/modeling.py](deepface/modules/modeling.py)
- [deepface/modules/recognition.py](deepface/modules/recognition.py)
- [deepface/modules/representation.py](deepface/modules/representation.py)
- [deepface/modules/streaming.py](deepface/modules/streaming.py)
- [deepface/modules/verification.py](deepface/modules/verification.py)

</details>



DeepFace provides a comprehensive model ecosystem supporting face detection, facial recognition, demographic analysis, and anti-spoofing. This page documents the model architecture, management system, and available model types across all tasks.

For detailed information on specific model categories, see:
- **Face Detection Models** (Section 6.1) - 9+ detector backends including OpenCV, MTCNN, RetinaFace, YOLO variants
- **Face Recognition Models** (Section 6.2) - 11 recognition models with varying embedding dimensions
- **Demographic Models** (Section 6.3) - Age, gender, emotion, and race prediction models
- **Model Management** (Section 6.4) - Factory pattern, singleton caching, and weight utilities

## Model Task Types

DeepFace organizes models by task type through the `AVAILABLE_MODELS` registry in the `modeling` module. Each task has distinct base classes and model implementations.

**Title:** Model Task Organization in AVAILABLE_MODELS Registry

```mermaid
graph TB
    subgraph "AVAILABLE_MODELS Registry"
        FR["facial_recognition<br/>Dict[str, FacialRecognition]"]
        FA["facial_attribute<br/>Dict[str, Demography]"]
        FD["face_detector<br/>Dict[str, Detector]"]
        SP["spoofing<br/>Dict[str, Fasnet]"]
    end
    
    subgraph "Face Detection Models"
        OpenCV["opencv: OpenCvClient"]
        MTCNN["mtcnn: MtCnnClient"]
        Retina["retinaface: RetinaFaceClient"]
        SSD["ssd: SsdClient"]
        YOLO8n["yolov8n: YoloDetectorClientV8n"]
        YOLO11n["yolov11n: YoloDetectorClientV11n"]
        YOLO12n["yolov12n: YoloDetectorClientV12n"]
        MediaP["mediapipe: MediaPipeClient"]
        YuNet["yunet: YuNetClient"]
        Center["centerface: CenterFaceClient"]
    end
    
    subgraph "Face Recognition Models"
        VGG["VGG-Face: VggFaceClient"]
        FN["Facenet: FaceNet128dClient"]
        FN512["Facenet512: FaceNet512dClient"]
        ArcF["ArcFace: ArcFaceClient"]
        Buf["Buffalo_L: Buffalo_L"]
        DLib["Dlib: DlibClient"]
        SFace["SFace: SFaceClient"]
        Ghost["GhostFaceNet: GhostFaceNetClient"]
    end
    
    subgraph "Demographic Models"
        Age["Age: ApparentAgeClient"]
        Gender["Gender: GenderClient"]
        Emotion["Emotion: EmotionClient"]
        Race["Race: RaceClient"]
    end
    
    subgraph "Anti-Spoofing"
        Fasnet["Fasnet: Fasnet"]
    end
    
    FD --> OpenCV
    FD --> MTCNN
    FD --> Retina
    FD --> SSD
    FD --> YOLO8n
    FD --> YOLO11n
    FD --> YOLO12n
    FD --> MediaP
    FD --> YuNet
    FD --> Center
    
    FR --> VGG
    FR --> FN
    FR --> FN512
    FR --> ArcF
    FR --> Buf
    FR --> DLib
    FR --> SFace
    FR --> Ghost
    
    FA --> Age
    FA --> Gender
    FA --> Emotion
    FA --> Race
    
    SP --> Fasnet
```

**Sources:** [deepface/modules/modeling.py:50-95]()

## Base Class Architecture

Each model type implements a task-specific base class that defines common interfaces and behavior patterns.

**Title:** Model Base Class Hierarchy

```mermaid
classDiagram
    class Detector {
        <<abstract>>
        +detect_faces(img: ndarray) List~FacialAreaRegion~
    }
    
    class FacialRecognition {
        <<abstract>>
        +input_shape: tuple
        +output_shape: int
        +model_name: str
        +forward(img: ndarray) List~float~
    }
    
    class Demography {
        <<abstract>>
        +predict(img: ndarray) ndarray
    }
    
    class Fasnet {
        +analyze(img: ndarray, facial_area: tuple) tuple
    }
    
    class OpenCvClient {
        +model: CascadeClassifier
        +detect_faces(img) List~FacialAreaRegion~
        +find_eyes(img) tuple
    }
    
    class MtCnnClient {
        +model: MTCNN
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class VggFaceClient {
        +input_shape: (224, 224)
        +output_shape: 4096
        +model: Sequential
        +forward(img) List~float~
    }
    
    class ArcFaceClient {
        +input_shape: (112, 112)
        +output_shape: 512
        +model: Model
        +forward(img) List~float~
    }
    
    class ApparentAgeClient {
        +model: Sequential
        +predict(img) ndarray
    }
    
    class EmotionClient {
        +model: Sequential
        +predict(img) ndarray
        +labels: List~str~
    }
    
    Detector <|-- OpenCvClient
    Detector <|-- MtCnnClient
    FacialRecognition <|-- VggFaceClient
    FacialRecognition <|-- ArcFaceClient
    Demography <|-- ApparentAgeClient
    Demography <|-- EmotionClient
```

**Sources:** [deepface/models/Detector.py](), [deepface/models/FacialRecognition.py](), [deepface/models/Demography.py](), [deepface/models/spoofing/FasNet.py]()

## Model Inventory

DeepFace supports 20+ models across different tasks. The table below summarizes key characteristics of each model.

### Face Detection Models

| Model | Backend Type | Eye Detection | Additional Landmarks | Source |
|-------|--------------|---------------|---------------------|---------|
| opencv | Haar Cascade | Yes | No | OpenCV built-in |
| mtcnn | Multi-stage CNN | Yes | Nose, mouth corners | MTCNN library |
| retinaface | Single-stage | Yes | Nose, mouth corners | RetinaFace paper |
| ssd | Caffe | No | No | OpenCV DNN |
| yolov8n/m/l | YOLO v8 | No | No | Ultralytics |
| yolov11n/s/m/l | YOLO v11 | No | No | Ultralytics |
| yolov12n/s/m/l | YOLO v12 | No | No | Ultralytics |
| mediapipe | Google | Yes | Additional points | MediaPipe |
| dlib | HOG/CNN | Yes | 68 landmarks | dlib library |
| yunet | OpenCV | Yes | No | OpenCV Zoo |
| centerface | Anchor-free | Yes | No | CenterFace paper |

**Sources:** [deepface/modules/modeling.py:73-94](), [deepface/DeepFace.py:62-66]()

### Face Recognition Models

| Model | Input Shape | Embedding Dims | Framework | Accuracy (LFW) |
|-------|-------------|----------------|-----------|----------------|
| VGG-Face | 224×224 | 4096 | Keras/TF | 98.95% |
| Facenet | 160×160 | 128 | Keras/TF | 99.20% |
| Facenet512 | 160×160 | 512 | Keras/TF | 99.65% |
| OpenFace | 96×96 | 128 | Keras/TF | 93.80% |
| DeepFace | 152×152 | 4096 | Keras/TF | 97.35% |
| DeepID | 47×55 | 160 | Keras/TF | 97.45% |
| Dlib | 150×150 | 128 | dlib C++ | 99.38% |
| ArcFace | 112×112 | 512 | Keras/TF | 99.41% |
| SFace | 112×112 | 128 | ONNX/OpenCV | 99.50% |
| GhostFaceNet | 112×112 | 512 | Keras/TF | 99.73% |
| Buffalo_L | 112×112 | 512 | ONNX/InsightFace | - |

**Sources:** [deepface/modules/modeling.py:51-63](), [deepface/DeepFace.py:59-60]()

### Demographic Models

| Model | Task | Output Classes | Architecture Base | Input Size |
|-------|------|----------------|-------------------|------------|
| Age | Regression | Continuous (0-100) | VGG-Face | 224×224 |
| Gender | Classification | 2 (Man, Woman) | VGG-Face | 224×224 |
| Emotion | Classification | 7 emotions | Custom CNN | 224×224 |
| Race | Classification | 6 races | VGG-Face | 224×224 |

**Sources:** [deepface/modules/modeling.py:67-72](), [deepface/DeepFace.py:61]()

### Anti-Spoofing Model

| Model | Purpose | Output | Architecture |
|-------|---------|--------|--------------|
| Fasnet | Liveness Detection | (is_real, score) | Custom CNN |

**Sources:** [deepface/modules/modeling.py:64-66](), [deepface/DeepFace.py:66]()

## Model Factory Pattern

DeepFace uses a centralized factory pattern through the `modeling.build_model()` function. This function implements singleton caching to prevent redundant model loading and ensures consistent model instances across the application.

**Title:** Model Factory and Singleton Cache Flow

```mermaid
flowchart TB
    API["DeepFace.build_model()<br/>task, model_name"]
    API --> Factory["modeling.build_model()<br/>task, model_name"]
    
    Factory --> CheckTask{"task in<br/>AVAILABLE_MODELS?"}
    CheckTask -->|No| Error1["UnimplementedError:<br/>unimplemented task"]
    CheckTask -->|Yes| CheckCache{"model in<br/>cached_models[task]?"}
    
    CheckCache -->|Yes| ReturnCached["Return cached<br/>model instance"]
    CheckCache -->|No| CheckModel{"model_name in<br/>AVAILABLE_MODELS[task]?"}
    
    CheckModel -->|No| Error2["UnimplementedError:<br/>Invalid model_name"]
    CheckModel -->|Yes| Instantiate["Instantiate:<br/>model_class()"]
    
    Instantiate --> LoadWeights["Load model weights<br/>via weight_utils"]
    LoadWeights --> Cache["Store in<br/>cached_models[task][model_name]"]
    Cache --> ReturnNew["Return new<br/>model instance"]
    
    ReturnCached --> End["Model ready<br/>for inference"]
    ReturnNew --> End
```

**Sources:** [deepface/modules/modeling.py:98-131](), [deepface/DeepFace.py:54-72]()

The `cached_models` global dictionary is structured as:

```python
cached_models = {
    "facial_recognition": {
        "VGG-Face": <VggFaceClient instance>,
        "Facenet": <FaceNet128dClient instance>,
        ...
    },
    "face_detector": {
        "opencv": <OpenCvClient instance>,
        "retinaface": <RetinaFaceClient instance>,
        ...
    },
    "facial_attribute": {
        "Age": <ApparentAgeClient instance>,
        ...
    },
    "spoofing": {
        "Fasnet": <Fasnet instance>
    }
}
```

**Sources:** [deepface/modules/modeling.py:115-121]()

## Weight Management

All recognition models use the centralized weight management system through `weight_utils.download_weights_if_necessary()`. Models specify source URLs for their pre-trained weights:

- **GitHub Releases**: VGG-Face weights hosted on `github.com/serengil/deepface_models`
- **Google Drive**: Buffalo_L weights with direct download links
- **External Sources**: SFace from OpenCV Zoo, Dlib from official dlib repository

Weight files are cached in the user's home directory under `~/.deepface/weights/` to avoid repeated downloads.

**Sources:** [deepface/models/facial_recognition/VGGFace.py:41-48](), [deepface/models/facial_recognition/Buffalo_L.py:41-44](), [deepface/models/facial_recognition/SFace.py:60-62](), [deepface/models/facial_recognition/Dlib.py:71-75]()

## Batch Processing Support

Models implement varying levels of batch processing capabilities:

- **Buffalo_L**: Full batch support with explicit batch dimension handling in `preprocess()` and `forward()` methods
- **SFace**: Batch processing through iteration over batch dimension
- **Dlib**: Batch processing with framework-specific `compute_face_descriptor()` 
- **VGG-Face**: Inherits batch support from base `FacialRecognition` class

**Sources:** [deepface/models/facial_recognition/Buffalo_L.py:64-95](), [deepface/models/facial_recognition/SFace.py:42-46](), [deepface/models/facial_recognition/Dlib.py:52-53]()

---

