<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 4 Core Functionality · fetched 2026-11-19 -->

# Core Functionality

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



This page documents the primary face recognition and analysis capabilities exposed by DeepFace. The framework provides four main operational modes through its public API functions, each implemented as a dedicated module. For detailed information about specific functionalities, see the respective subsections on Face Verification (4.1), Face Recognition (4.2), Facial Attribute Analysis (4.3), and Real-time Streaming (4.4).

## Primary API Functions

DeepFace exposes seven public functions through the `DeepFace` module, each delegating to specialized processing modules:

| Function | Implementation Module | Purpose | Return Type |
|----------|----------------------|---------|-------------|
| `verify()` | [deepface/modules/verification.py:27-241]() | 1:1 face verification - compare two face images | `Dict[str, Any]` |
| `find()` | [deepface/modules/recognition.py:31-411]() | 1:N face recognition - search in file-based database | `List[pd.DataFrame]` |
| `register()` | [deepface/modules/datastore.py]() | Store face embeddings in vector database | `Dict[str, Any]` |
| `search()` | [deepface/modules/datastore.py]() | Query face embeddings from vector database | `List[pd.DataFrame]` |
| `represent()` | [deepface/modules/representation.py:23-225]() | Extract facial embeddings as multi-dimensional vectors | `List[Dict[str, Any]]` |
| `analyze()` | [deepface/modules/demography.py:16-243]() | Predict demographic attributes (age, gender, emotion, race) | `List[Dict[str, Any]]` |
| `stream()` | [deepface/modules/streaming.py:28-223]() | Real-time face recognition and analysis from video streams | `None` |

**Note**: `extract_faces()` is a utility function for face detection and is covered in detail in section 3.2.

Sources:
- [deepface/DeepFace.py:75-795]()
- [deepface/modules/verification.py:27-241]()
- [deepface/modules/recognition.py:31-411]()
- [deepface/modules/representation.py:23-225]()
- [deepface/modules/demography.py:16-243]()
- [deepface/modules/streaming.py:28-223]()

## Function Call Flow

**Function delegation from DeepFace API to module implementations**

```mermaid
graph TB
    subgraph DeepFace_API["DeepFace Module (deepface/DeepFace.py)"]
        verify["verify()<br/>lines 75-176"]
        find["find()<br/>lines 281-417"]
        register["register()<br/>lines 724-794"]
        search["search()<br/>lines 797-846"]
        represent["represent()<br/>lines 420-520"]
        analyze["analyze()<br/>lines 178-278"]
        stream["stream()<br/>lines 523-588"]
    end
    
    subgraph Module_Implementations["Module Implementations"]
        verification_verify["verification.verify()<br/>lines 27-241"]
        recognition_find["recognition.find()<br/>lines 31-411"]
        datastore_register["datastore.register()"]
        datastore_search["datastore.search()"]
        representation_represent["representation.represent()<br/>lines 23-225"]
        demography_analyze["demography.analyze()<br/>lines 16-243"]
        streaming_analysis["streaming.analysis()<br/>lines 28-223"]
    end
    
    subgraph Shared_Functions["Shared Utilities"]
        detection["detection.extract_faces()"]
        modeling["modeling.build_model()"]
        find_distance["verification.find_distance()"]
        find_threshold["verification.find_threshold()"]
        preprocessing["preprocessing.normalize_input()"]
    end
    
    verify --> verification_verify
    find --> recognition_find
    register --> datastore_register
    search --> datastore_search
    represent --> representation_represent
    analyze --> demography_analyze
    stream --> streaming_analysis
    
    verification_verify --> detection
    verification_verify --> representation_represent
    verification_verify --> find_distance
    verification_verify --> find_threshold
    
    recognition_find --> detection
    recognition_find --> representation_represent
    recognition_find --> find_distance
    
    datastore_register --> representation_represent
    datastore_search --> representation_represent
    
    representation_represent --> detection
    representation_represent --> modeling
    representation_represent --> preprocessing
    
    demography_analyze --> detection
    demography_analyze --> modeling
    demography_analyze --> preprocessing
    
    streaming_analysis --> find
    streaming_analysis --> analyze
```

Sources:
- [deepface/DeepFace.py:75-795]()
- [deepface/modules/verification.py:27-241]()
- [deepface/modules/recognition.py:31-411]()
- [deepface/modules/representation.py:23-225]()
- [deepface/modules/demography.py:16-243]()
- [deepface/modules/streaming.py:28-223]()
- [deepface/modules/detection.py:47-261]()
- [deepface/modules/modeling.py:98-130]()

## Shared Processing Pipeline

**Common face processing pipeline used across all operations**

All core functions follow a standardized pipeline that progresses through detection, alignment, normalization, and representation stages before performing task-specific operations:

```mermaid
flowchart TD
    Input["Input Image<br/>(str | np.ndarray | IO[bytes])"] --> LoadImage["image_utils.load_image()"]
    LoadImage --> Detection{{"detector_backend<br/>parameter"}}
    
    Detection -->|"opencv"| OpenCV["OpenCv.OpenCvClient.detect_faces()"]
    Detection -->|"retinaface"| RetinaFace["RetinaFace.RetinaFaceClient.detect_faces()"]
    Detection -->|"mtcnn"| MTCNN["MtCnn.MtCnnClient.detect_faces()"]
    Detection -->|"yolov8/11/12"| YOLO["Yolo detectors"]
    Detection -->|"skip"| SkipDetection["Use full image"]
    
    OpenCV --> FacialAreas["List[FacialAreaRegion]<br/>x, y, w, h, confidence<br/>left_eye, right_eye"]
    RetinaFace --> FacialAreas
    MTCNN --> FacialAreas
    YOLO --> FacialAreas
    SkipDetection --> FacialAreas
    
    FacialAreas --> AntiSpoofCheck{{"anti_spoofing<br/>flag"}}
    AntiSpoofCheck -->|"True"| Fasnet["FasNet.Fasnet.analyze()"]
    AntiSpoofCheck -->|"False"| AlignCheck
    Fasnet -->|"is_real=True"| AlignCheck{{"align<br/>flag"}}
    Fasnet -->|"is_real=False"| Reject["Raise SpoofDetected"]
    
    AlignCheck -->|"True"| Alignment["align_img_wrt_eyes()<br/>Rotate based on eye positions"]
    AlignCheck -->|"False"| Resize["preprocessing.resize_image()"]
    Alignment --> Resize
    
    Resize --> Normalize["preprocessing.normalize_input()<br/>base/Facenet/VGGFace/ArcFace"]
    
    Normalize --> ModelTask{{"Task Type"}}
    
    ModelTask -->|"represent/verify/find"| RecognitionModel["FacialRecognition.forward()<br/>VGG-Face, Facenet, ArcFace, etc."]
    ModelTask -->|"analyze"| DemographyModels["Demography.predict()<br/>Age, Gender, Emotion, Race"]
    
    RecognitionModel --> Embeddings["Embedding vectors<br/>(128-4096 dimensions)"]
    DemographyModels --> Predictions["Attribute predictions"]
    
    Embeddings --> TaskLogic{{"Operation"}}
    
    TaskLogic -->|"verify"| CompareDistance["verification.find_distance()<br/>cosine/euclidean/angular"]
    TaskLogic -->|"find"| SearchDB["recognition.find()<br/>Load .pkl, compare distances"]
    TaskLogic -->|"register"| StoreDB["datastore.register()<br/>Store in vector DB"]
    TaskLogic -->|"search"| QueryDB["datastore.search()<br/>Query vector DB"]
    TaskLogic -->|"represent"| ReturnEmbed["Return embeddings"]
    
    CompareDistance --> VerifyResult["verified: bool<br/>distance: float<br/>confidence: float"]
    SearchDB --> FindResult["List[pd.DataFrame]<br/>identity, distance, confidence"]
    StoreDB --> RegisterResult["inserted: int"]
    QueryDB --> SearchResult["List[pd.DataFrame]<br/>identity, distance, confidence"]
    ReturnEmbed --> RepresentResult["List[Dict]<br/>embedding, facial_area"]
    
    Predictions --> AnalyzeResult["List[Dict]<br/>age, gender, emotion, race"]
```

Sources:
- [deepface/modules/detection.py:47-261]()
- [deepface/modules/detection.py:508-539]()
- [deepface/modules/representation.py:23-225]()
- [deepface/modules/verification.py:27-241]()
- [deepface/modules/recognition.py:31-411]()
- [deepface/modules/demography.py:16-243]()
- [deepface/commons/image_utils.py]()
- [deepface/modules/preprocessing.py]()

## Core Module Structure

**Module organization and key function implementations**

```mermaid
classDiagram
    class verification {
        +verify() Dict~str, Any~
        +find_distance() float | ndarray
        +find_cosine_distance() float | ndarray
        +find_euclidean_distance() float | ndarray
        +find_angular_distance() float | ndarray
        +find_threshold() float
        +find_confidence() float
        +l2_normalize() ndarray
        -__extract_faces_and_embeddings()
    }
    
    class recognition {
        +find() List~DataFrame~ | List~List~Dict~~
        +find_batched() List~List~Dict~~
        -__find_bulk_embeddings() List~Dict~
        -__save_representations()
        -__load_representations()
        -__sign_datastore()
        -__verify_signature()
    }
    
    class representation {
        +represent() List~Dict~ | List~List~Dict~~
    }
    
    class demography {
        +analyze() List~Dict~ | List~List~Dict~~
    }
    
    class streaming {
        +analysis() None
        +search_identity() Tuple
        +build_facial_recognition_model()
        +build_demography_models()
        +grab_facial_areas() List~Tuple~
        +extract_facial_areas() List~ndarray~
        +perform_facial_recognition() ndarray
        +perform_demography_analysis() ndarray
    }
    
    class detection {
        +extract_faces() List~Dict~
        +detect_faces() List~DetectedFace~
        +extract_face() DetectedFace
        +align_img_wrt_eyes() Tuple
        +project_facial_area() Tuple
    }
    
    class modeling {
        +build_model() FacialRecognition | Detector | Demography
        cached_models Dict
    }
    
    verification --> representation: "represent()"
    verification --> detection: "extract_faces()"
    verification --> modeling: "build_model()"
    
    recognition --> representation: "represent()"
    recognition --> detection: "extract_faces()"
    recognition --> verification: "find_distance()<br/>find_threshold()<br/>find_confidence()"
    
    representation --> detection: "extract_faces()"
    representation --> modeling: "build_model()"
    
    demography --> detection: "extract_faces()"
    demography --> modeling: "build_model()"
    
    streaming --> recognition: "find()"
    streaming --> demography: "analyze()"
    streaming --> detection: "extract_faces()"
    
    note for recognition "Manages .pkl files with<br/>LightDSA signatures<br/>Returns pandas DataFrames"
    note for verification "Pre-tuned thresholds<br/>from config/threshold.py<br/>Confidence from logistic regression"
```

Sources:
- [deepface/modules/verification.py:27-604]()
- [deepface/modules/recognition.py:31-803]()
- [deepface/modules/representation.py:23-225]()
- [deepface/modules/demography.py:16-243]()
- [deepface/modules/streaming.py:28-655]()
- [deepface/modules/detection.py:47-595]()
- [deepface/modules/modeling.py:98-130]()

## Common Configuration Parameters

All core functions accept a consistent set of configuration parameters that control the face processing pipeline:

### Model Selection Parameters

| Parameter | Type | Default | Options | Implementation |
|-----------|------|---------|---------|----------------|
| `model_name` | `str` | `"VGG-Face"` | VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, Dlib, ArcFace, SFace, GhostFaceNet, Buffalo_L | [deepface/modules/modeling.py:50-62]() |
| `detector_backend` | `str` | `"opencv"` | opencv, retinaface, mtcnn, ssd, dlib, mediapipe, yolov8n/m/l, yolov11n/s/m/l, yolov12n/s/m/l, yunet, fastmtcnn, centerface, skip | [deepface/modules/modeling.py:73-94]() |
| `distance_metric` | `str` | `"cosine"` | cosine, euclidean, euclidean_l2, angular | [deepface/modules/verification.py:433-474]() |

### Face Processing Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enforce_detection` | `bool` | `True` | Raise exception if no face detected. Set to `False` for low-resolution images |
| `align` | `bool` | `True` | Enable face alignment based on eye positions |
| `expand_percentage` | `int` | `0` | Expand detected facial area by percentage |
| `normalization` | `str` | `"base"` | Input normalization: base, raw, Facenet, Facenet2018, VGGFace, VGGFace2, ArcFace |
| `anti_spoofing` | `bool` | `False` | Enable anti-spoofing detection using Fasnet model |

### Distance Metrics Implementation

| Metric | Function | Formula | Use Case |
|--------|----------|---------|----------|
| `cosine` | [verification.find_cosine_distance:296-332]() | `1 - dot(a,b)/(norm(a)*norm(b))` | Default, rotation invariant |
| `euclidean` | [verification.find_euclidean_distance:377-411]() | `sqrt(sum((a-b)^2))` | Direct L2 distance |
| `euclidean_l2` | [verification.find_distance:467-471]() | Euclidean after L2 normalization | Normalized euclidean |
| `angular` | [verification.find_angular_distance:334-374]() | `arccos(cosine_similarity) / pi` | Angular separation |

The `find_distance()` function at [deepface/modules/verification.py:433-474]() supports both single embeddings (1D arrays) and batched embeddings (2D arrays) for efficient processing.

### Pre-tuned Thresholds

The framework includes pre-tuned threshold values for each model-distance metric combination, stored in [deepface/config/threshold.py]() and accessed via `verification.find_threshold()` at [deepface/modules/verification.py:477-499](). These thresholds are optimized based on LFW dataset benchmarks.

Sources:
- [deepface/modules/verification.py:433-604]()
- [deepface/modules/modeling.py:50-94]()
- [deepface/DeepFace.py:75-846]()
- [deepface/modules/detection.py:47-261]()

## Common Inputs and Outputs

All core functions accept various input formats:
- File paths as strings
- NumPy arrays (BGR format)
- File objects opened in binary mode
- Base64 encoded images

The output structure varies by function but generally includes:

- **verify()**: Returns a dictionary with verification result, distance measure, threshold, and facial areas
- **find()**: Returns a list of pandas DataFrames with identity matches and similarity scores
- **represent()**: Returns a list of dictionaries with facial embeddings and detected face information
- **analyze()**: Returns a list of dictionaries with facial attribute predictions
- **extract_faces()**: Returns a list of dictionaries with extracted face images and facial landmarks

Sources:
- [DeepFace.py:84-130]() - verify parameters and return values
- [DeepFace.py:178-257]() - analyze parameters and return values
- [DeepFace.py:286-344]() - find parameters and return values
- [DeepFace.py:392-440]() - represent parameters and return values
- [DeepFace.py:532-577]() - extract_faces parameters and return values

The subsections that follow ([Face Verification](#3.1), [Face Recognition](#3.2), etc.) provide more detailed information about each of these core functions, including usage examples and implementation details.

---

