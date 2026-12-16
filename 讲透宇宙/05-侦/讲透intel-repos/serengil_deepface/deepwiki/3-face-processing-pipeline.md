<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 3 Face Processing Pipeline · fetched 2026-11-19 -->

# Face Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepface/models/face_detection/Ssd.py](deepface/models/face_detection/Ssd.py)
- [deepface/modules/demography.py](deepface/modules/demography.py)
- [deepface/modules/detection.py](deepface/modules/detection.py)
- [deepface/modules/modeling.py](deepface/modules/modeling.py)
- [deepface/modules/preprocessing.py](deepface/modules/preprocessing.py)
- [deepface/modules/recognition.py](deepface/modules/recognition.py)
- [deepface/modules/representation.py](deepface/modules/representation.py)
- [deepface/modules/streaming.py](deepface/modules/streaming.py)
- [deepface/modules/verification.py](deepface/modules/verification.py)
- [experiments/distance-to-confidence.ipynb](experiments/distance-to-confidence.ipynb)

</details>



## Purpose and Scope

This document describes the complete face processing pipeline in DeepFace, covering the data flow from raw image input through face detection, alignment, preprocessing, and model inference to final outputs. The pipeline is the backbone of all face recognition and analysis operations in the framework.

For details on specific pipeline stages, see:
- Face detection backends and algorithms: [Face Detection](#3.1)
- Alignment algorithms and anti-spoofing: [Face Extraction & Alignment](#3.2)
- Embedding generation and model inference: [Face Representation](#3.3)
- Normalization strategies: [Preprocessing & Normalization](#3.4)

For information about end-to-end operations that use this pipeline, see [Core Functionality](#4).

## Pipeline Overview

The face processing pipeline is a multi-stage transformation that converts raw image inputs into structured outputs suitable for face recognition, verification, and analysis tasks. The pipeline is modular and configurable, allowing different detector backends, recognition models, and normalization strategies to be combined based on accuracy and performance requirements.

**Pipeline Flow**

```mermaid
flowchart TD
    Input["Input<br/>str | np.ndarray | IO[bytes] | List"]
    
    Load["image_utils.load_image()<br/>Convert to BGR numpy array"]
    
    Detection["detection.extract_faces()<br/>Face Detection Stage"]
    
    DetectorModel["Detector Model<br/>detector_backend parameter"]
    
    FaceObjects["List[Dict[str, Any]]<br/>face, facial_area, confidence"]
    
    AntiSpoof{"anti_spoofing<br/>enabled?"}
    
    FasnetCheck["modeling.build_model<br/>task='spoofing'<br/>Fasnet.analyze()"]
    
    Align{"align<br/>parameter?"}
    
    AlignTransform["detection.align_img_wrt_eyes()<br/>Rotate based on eye positions"]
    
    Preprocess["preprocessing.resize_image()<br/>preprocessing.normalize_input()<br/>Model-specific normalization"]
    
    TaskBranch{"Task Type"}
    
    Represent["representation.represent()<br/>Generate embeddings"]
    
    Analyze["demography.analyze()<br/>Predict attributes"]
    
    Verify["verification.verify()<br/>Compare faces"]
    
    Recognize["recognition.find()<br/>Search database"]
    
    RecogModel["FacialRecognition Model<br/>model_name parameter"]
    
    DemoModels["Demography Models<br/>Age, Gender, Emotion, Race"]
    
    Embeddings["Embedding Vector<br/>List[float]"]
    
    Attributes["Demographic Attributes<br/>age, gender, emotion, race"]
    
    VerifyResult["Verification Result<br/>verified, distance, confidence"]
    
    SearchResults["Search Results<br/>DataFrame with matches"]
    
    Input --> Load
    Load --> Detection
    Detection --> DetectorModel
    DetectorModel --> FaceObjects
    FaceObjects --> AntiSpoof
    AntiSpoof -->|Yes| FasnetCheck
    AntiSpoof -->|No| Align
    FasnetCheck -->|Real| Align
    FasnetCheck -->|Fake| SpoofError["Raise SpoofDetected"]
    Align -->|Yes| AlignTransform
    Align -->|No| Preprocess
    AlignTransform --> Preprocess
    Preprocess --> TaskBranch
    TaskBranch -->|represent| Represent
    TaskBranch -->|analyze| Analyze
    TaskBranch -->|verify| Verify
    TaskBranch -->|find| Recognize
    Represent --> RecogModel
    RecogModel --> Embeddings
    Analyze --> DemoModels
    DemoModels --> Attributes
    Verify --> Represent
    Recognize --> Represent
    Embeddings --> VerifyResult
    Embeddings --> SearchResults
```

Sources: [deepface/modules/detection.py:47-262](), [deepface/modules/representation.py:23-226](), [deepface/modules/demography.py:16-244](), [deepface/modules/verification.py:27-240](), [deepface/modules/recognition.py:31-411]()

## Pipeline Stages

### 1. Image Loading

The pipeline begins by loading and normalizing input images from various formats. The `image_utils.load_image()` function handles:

- File paths (string)
- NumPy arrays (BGR format)
- Base64 encoded strings
- File-like objects (`IO[bytes]`)
- Batch inputs (lists or 4D arrays)

All inputs are converted to BGR NumPy arrays with shape `(height, width, 3)` for processing. The function returns a tuple of `(img, img_name)` where `img_name` is used for error messages.

**Supported Input Types**

| Input Type | Description | Example |
|------------|-------------|---------|
| `str` | File path | `"/path/to/image.jpg"` |
| `NDArray[Any]` | NumPy array (BGR) | `img.shape = (480, 640, 3)` |
| `IO[bytes]` | File object | `open("img.jpg", "rb")` |
| `List` | Batch processing | `[img1, img2, img3]` |

Sources: [deepface/modules/detection.py:138-143](), [deepface/modules/representation.py:109-114]()

### 2. Face Detection and Extraction

Face detection locates facial regions in the input image using a configurable detector backend. The `detection.extract_faces()` function orchestrates this stage, producing a list of detected face objects.

**Detection Process:**

1. **Detector Selection**: The `detector_backend` parameter determines which model to use (opencv, mtcnn, retinaface, yolo variants, etc.)
2. **Border Addition**: If alignment is enabled, black borders are added around the image to prevent aligned faces from being cropped outside image boundaries
3. **Face Detection**: The detector model identifies facial regions and confidence scores
4. **Eye Detection Fallback**: If the primary detector doesn't provide eye coordinates (e.g., SSD, YOLO), OpenCV's detector is used as fallback
5. **Max Faces Filtering**: If `max_faces` parameter is set, only the largest N faces are retained

The output is a list of dictionaries, each containing:
- `face`: Cropped and optionally aligned face image as NumPy array
- `facial_area`: Dictionary with `x`, `y`, `w`, `h`, `left_eye`, `right_eye`
- `confidence`: Detection confidence score (0-1)
- `is_real`: Anti-spoofing result (only if `anti_spoofing=True`)
- `antispoof_score`: Spoofing detection score (only if `anti_spoofing=True`)

Sources: [deepface/modules/detection.py:47-262](), [deepface/modules/detection.py:264-342]()

### 3. Face Alignment

When `align=True`, detected faces are rotated to align the eyes horizontally. This normalization improves recognition accuracy by standardizing face orientation.

**Alignment Algorithm:**

1. Calculate rotation angle from eye positions: `angle = arctan2(left_eye.y - right_eye.y, left_eye.x - right_eye.x)`
2. Extract sub-image with margins around facial area to ensure rotation doesn't crop the face
3. Rotate sub-image using `cv2.getRotationMatrix2D()` with the calculated angle
4. Project the original facial area coordinates onto the rotated image
5. Extract the aligned face from the rotated sub-image

The alignment process is detailed in [Face Extraction & Alignment](#3.2).

Sources: [deepface/modules/detection.py:395-453](), [deepface/modules/detection.py:508-540](), [deepface/modules/detection.py:542-600]()

### 4. Anti-Spoofing (Optional)

If `anti_spoofing=True`, the Fasnet model analyzes whether detected faces are real or spoofed (e.g., photographs, videos, masks). The spoofing detection happens after face extraction but before further processing.

The model returns:
- `is_real`: Boolean indicating if the face is authentic
- `antispoof_score`: Confidence score for the prediction

If a spoof is detected and processing continues (in some contexts), the `SpoofDetected` exception is raised.

Sources: [deepface/modules/detection.py:247-251](), [deepface/modules/representation.py:167-168](), [deepface/modules/verification.py:277-278]()

### 5. Preprocessing and Normalization

Before feeding face images to recognition or analysis models, they undergo preprocessing to match model input requirements.

**Preprocessing Steps:**

1. **Color Space Conversion**: RGB to BGR conversion (or vice versa) as needed
2. **Resizing**: `preprocessing.resize_image()` resizes faces to model-specific input dimensions while maintaining aspect ratio by adding black padding
3. **Normalization**: `preprocessing.normalize_input()` applies model-specific normalization strategies

**Normalization Strategies**

| Strategy | Formula | Used By |
|----------|---------|---------|
| `base` | No normalization | Default |
| `raw` | `img * 255` | Raw pixel values |
| `Facenet` | `(img - mean) / std` | Facenet models |
| `Facenet2018` | `img / 127.5 - 1` | Facenet 2018 |
| `VGGFace` | Mean subtraction per channel | VGG-Face |
| `VGGFace2` | Mean subtraction per channel | VGG-Face v2 |
| `ArcFace` | `(img - 127.5) / 128` | ArcFace |

Sources: [deepface/modules/preprocessing.py:20-76](), [deepface/modules/preprocessing.py:78-123](), [deepface/modules/representation.py:179-186]()

### 6. Model Inference

The final stage applies machine learning models to preprocessed face images to extract features or predict attributes.

**For Face Recognition (`represent` function):**
- Batch processes all detected faces through the recognition model
- Model selected via `model_name` parameter (VGG-Face, Facenet, ArcFace, etc.)
- Returns embeddings: fixed-dimensional vectors (128d to 4096d depending on model)
- Supports optional L2 normalization and min-max normalization
- Can encrypt embeddings using homomorphic encryption (LightPHE)

**For Facial Analysis (`analyze` function):**
- Processes each face through demographic attribute models
- Supports age, gender, emotion, and race prediction
- Each attribute has a dedicated model built on VGGFace architecture (except Emotion)
- Returns probability distributions over attribute classes

Sources: [deepface/modules/representation.py:23-226](), [deepface/modules/demography.py:16-244]()

## Data Structures in the Pipeline

**Key Data Structures**

```mermaid
graph LR
    subgraph "Input Stage"
        InputType["Union[str, NDArray, IO, List]"]
    end
    
    subgraph "After Image Loading"
        LoadedImage["Tuple[NDArray[BGR], str]<br/>img: (H, W, 3)<br/>img_name: str"]
    end
    
    subgraph "After Face Detection"
        FaceObj["List[Dict[str, Any]]<br/>{<br/>  face: NDArray (RGB)<br/>  facial_area: Dict<br/>  confidence: float<br/>  is_real?: bool<br/>  antispoof_score?: float<br/>}"]
        
        FacialArea["facial_area Dict<br/>{<br/>  x: int<br/>  y: int<br/>  w: int<br/>  h: int<br/>  left_eye: Tuple[int, int]<br/>  right_eye: Tuple[int, int]<br/>  nose?: Tuple[int, int]<br/>  mouth_left?: Tuple[int, int]<br/>  mouth_right?: Tuple[int, int]<br/>}"]
    end
    
    subgraph "After Preprocessing"
        PreprocessedBatch["NDArray[np.float32]<br/>shape: (N, H, W, 3)<br/>normalized and resized"]
    end
    
    subgraph "After Model Inference"
        RepResult["List[Dict[str, Any]]<br/>{<br/>  embedding: List[float]<br/>  facial_area: Dict<br/>  face_confidence: float<br/>  encrypted_embedding?: List<br/>}"]
        
        DemoResult["List[Dict[str, Any]]<br/>{<br/>  region: Dict<br/>  face_confidence: float<br/>  age?: int<br/>  gender?: Dict[str, float]<br/>  dominant_gender?: str<br/>  emotion?: Dict[str, float]<br/>  dominant_emotion?: str<br/>  race?: Dict[str, float]<br/>  dominant_race?: str<br/>}"]
    end
    
    InputType --> LoadedImage
    LoadedImage --> FaceObj
    FaceObj --> FacialArea
    FaceObj --> PreprocessedBatch
    PreprocessedBatch --> RepResult
    PreprocessedBatch --> DemoResult
```

Sources: [deepface/modules/detection.py:90-108](), [deepface/modules/representation.py:85-101](), [deepface/modules/demography.py:57-105]()

## Configuration and Pipeline Flexibility

The pipeline is highly configurable through function parameters that control behavior at each stage. This allows users to optimize for different accuracy/speed tradeoffs and use cases.

**Key Configuration Parameters**

| Parameter | Stage | Options | Default | Impact |
|-----------|-------|---------|---------|--------|
| `detector_backend` | Detection | opencv, mtcnn, retinaface, ssd, dlib, mediapipe, yolo variants, yunet, centerface, skip | opencv | Detection accuracy and speed |
| `model_name` | Recognition | VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, Dlib, ArcFace, SFace, GhostFaceNet, Buffalo_L | VGG-Face | Embedding dimensions and accuracy |
| `align` | Alignment | True, False | True | Face orientation normalization |
| `normalization` | Preprocessing | base, raw, Facenet, Facenet2018, VGGFace, VGGFace2, ArcFace | base | Model-specific input normalization |
| `enforce_detection` | Detection | True, False | True | Handling of images without faces |
| `expand_percentage` | Detection | 0-100 | 0 | Facial region expansion |
| `anti_spoofing` | Detection | True, False | False | Spoof detection overhead |
| `max_faces` | Detection | int, None | None | Limit number of detected faces |
| `distance_metric` | Verification | cosine, euclidean, euclidean_l2, angular | cosine | Similarity measurement |

**Pipeline Variants by Task**

```mermaid
graph TD
    Pipeline["Face Processing Pipeline"]
    
    VerifyPath["verify() Path"]
    FindPath["find() Path"]
    RepresentPath["represent() Path"]
    AnalyzePath["analyze() Path"]
    StreamPath["stream.analysis() Path"]
    
    SharedStages["Shared Stages:<br/>1. Image Loading<br/>2. Face Detection<br/>3. Alignment<br/>4. Preprocessing"]
    
    VerifyInference["Inference:<br/>- Extract embeddings (2x)<br/>- Calculate distance<br/>- Compare to threshold"]
    
    FindInference["Inference:<br/>- Extract query embedding<br/>- Load DB embeddings<br/>- Calculate distances<br/>- Filter by threshold"]
    
    RepresentInference["Inference:<br/>- Batch embeddings<br/>- Optional L2/minmax norm<br/>- Optional encryption"]
    
    AnalyzeInference["Inference:<br/>- Age prediction<br/>- Gender prediction<br/>- Emotion prediction<br/>- Race prediction"]
    
    StreamInference["Inference:<br/>- Real-time detection<br/>- Recognition from DB<br/>- Optional demography<br/>- Freeze mechanism"]
    
    Pipeline --> VerifyPath
    Pipeline --> FindPath
    Pipeline --> RepresentPath
    Pipeline --> AnalyzePath
    Pipeline --> StreamPath
    
    VerifyPath --> SharedStages
    FindPath --> SharedStages
    RepresentPath --> SharedStages
    AnalyzePath --> SharedStages
    StreamPath --> SharedStages
    
    SharedStages --> VerifyInference
    SharedStages --> FindInference
    SharedStages --> RepresentInference
    SharedStages --> AnalyzeInference
    SharedStages --> StreamInference
```

Sources: [deepface/modules/verification.py:27-240](), [deepface/modules/recognition.py:31-411](), [deepface/modules/representation.py:23-226](), [deepface/modules/demography.py:16-244](), [deepface/modules/streaming.py:28-224]()

## Pipeline Execution Patterns

### Single Image Processing

For single image inputs, the pipeline processes one image through all stages sequentially. This is the most common pattern for API calls and interactive applications.

```python
# Example flow in verification.verify()
# 1. Load both images
# 2. Extract faces from each (may find multiple faces)
# 3. Generate embeddings for all detected faces
# 4. Find face pair with minimum distance
# 5. Compare distance to threshold
```

Sources: [deepface/modules/verification.py:117-240]()

### Batch Processing

When a list of images or a 4D NumPy array is provided, the pipeline processes all images efficiently by batching operations where possible.

**Batch Optimization in `represent()`:**
1. Detect faces in all images separately (detection is not batched)
2. Collect all detected faces into a single batch
3. Batch preprocess all faces together
4. Single forward pass through the recognition model with batch input
5. Split results back to per-image structure

This reduces model loading overhead and leverages GPU parallelism.

Sources: [deepface/modules/representation.py:109-225](), [deepface/modules/demography.py:107-129]()

### Database Recognition

The `recognition.find()` function implements a specialized pipeline for searching faces in a file-based database:

1. Build or load database representations (embeddings + metadata) from pickle file
2. Track file changes to incrementally update the database
3. Process query image through standard pipeline to get embeddings
4. Compare query embeddings against all database embeddings
5. Filter results by threshold and optionally limit to top-k matches

The database is stored as a pickle file with LightDSA cryptographic signatures to prevent tampering.

Sources: [deepface/modules/recognition.py:148-411]()

### Real-Time Streaming

The streaming module implements a specialized pipeline for video analysis with a "freeze" mechanism:

1. Capture frames from video source
2. Detect faces in each frame (lightweight detection)
3. When N consecutive frames have faces, "freeze" the frame
4. Process frozen frame through full pipeline (recognition + analysis)
5. Display results for T seconds before releasing freeze

This approach balances real-time performance with accurate analysis by avoiding redundant processing of similar frames.

Sources: [deepface/modules/streaming.py:118-224]()

## Error Handling in the Pipeline

The pipeline raises specific exceptions at various stages to provide clear error messages:

| Exception | Stage | Condition |
|-----------|-------|-----------|
| `ImgNotFound` | Image Loading | Invalid image path or unloadable image |
| `FaceNotDetected` | Detection | No face found when `enforce_detection=True` |
| `SpoofDetected` | Anti-Spoofing | Fake face detected when `anti_spoofing=True` |
| `DimensionMismatchError` | Verification | Embeddings have mismatched dimensions |
| `DataTypeError` | Input Validation | Invalid input data type |
| `InvalidEmbeddingsShapeError` | Distance Calculation | Embedding shapes incompatible for comparison |

When `enforce_detection=False`, the pipeline continues with the full image as the "face" when no face is detected, setting confidence to 0 and facial area to the entire image bounds.

Sources: [deepface/modules/detection.py:159-173](), [deepface/modules/verification.py:277-278](), [deepface/modules/recognition.py:326-328]()

## Module Responsibilities

The pipeline is implemented across multiple modules with clear separation of concerns:

**Module Responsibility Matrix**

| Module | Primary Responsibility | Key Functions | Dependencies |
|--------|----------------------|---------------|--------------|
| `detection.py` | Face detection and extraction | `extract_faces()`, `detect_faces()`, `align_img_wrt_eyes()` | modeling, image_utils, preprocessing |
| `representation.py` | Embedding generation | `represent()` | modeling, detection, preprocessing, normalization |
| `preprocessing.py` | Image normalization and resizing | `normalize_input()`, `resize_image()` | None (standalone) |
| `verification.py` | Distance calculation and comparison | `verify()`, `find_distance()`, `find_threshold()` | representation, detection, modeling |
| `recognition.py` | Database search | `find()`, `find_batched()` | representation, detection, verification |
| `demography.py` | Attribute analysis | `analyze()` | modeling, detection, preprocessing |
| `modeling.py` | Model management and caching | `build_model()` | All model classes |

Sources: [deepface/modules/detection.py:1-17](), [deepface/modules/representation.py:1-20](), [deepface/modules/preprocessing.py:1-11](), [deepface/modules/verification.py:1-24](), [deepface/modules/recognition.py:1-28](), [deepface/modules/demography.py:1-13](), [deepface/modules/modeling.py:1-131]()

---

