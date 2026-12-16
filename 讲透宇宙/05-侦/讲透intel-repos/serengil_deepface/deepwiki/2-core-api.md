<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 2 Core API · fetched 2026-11-19 -->

# Core API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)

</details>



## Purpose and Scope

This document provides an overview of the DeepFace Core API, which serves as the primary interface for all face recognition and analysis operations. The Core API is implemented in [deepface/DeepFace.py]() and provides a facade layer that exposes high-level functions for face detection, verification, recognition, representation, and demographic analysis.

For detailed information about specific API functions and their parameters, see [DeepFace Module Interface](#2.1). For information about the internal module architecture that powers these functions, see [Module Architecture](#2.2). For database integration features (`register`, `search`, `build_index`), see [Database Integration](#5).

**Sources:** [deepface/DeepFace.py:1-960]()

## API Architecture

The DeepFace Core API follows a **facade pattern** where the main `DeepFace` module acts as a simplified interface to a complex subsystem of specialized modules. Each public function in `DeepFace.py` validates inputs, applies default configurations, and delegates processing to dedicated internal modules.

### Design Philosophy

| Principle | Implementation |
|-----------|---------------|
| **Single Entry Point** | All operations accessible through `deepface.DeepFace` module |
| **Delegation Pattern** | Public functions forward to specialized internal modules |
| **Consistent Interface** | Uniform parameter structure across similar operations |
| **Flexible Input** | Support for file paths, numpy arrays, IO objects, and base64 |
| **Type Safety** | Full type hints with `typing` module annotations |

**Sources:** [deepface/DeepFace.py:1-52]()

### Function-to-Module Delegation

```mermaid
graph TB
    subgraph "Public API Functions<br/>(deepface/DeepFace.py)"
        verify["verify()"]
        find["find()"]
        represent["represent()"]
        analyze["analyze()"]
        stream["stream()"]
        extract_faces["extract_faces()"]
        register["register()"]
        search["search()"]
        build_index["build_index()"]
        build_model["build_model()"]
    end
    
    subgraph "Internal Modules"
        verification["verification module"]
        recognition["recognition module"]
        representation_mod["representation module"]
        demography["demography module"]
        streaming["streaming module"]
        detection["detection module"]
        datastore["datastore module"]
        modeling["modeling module"]
    end
    
    verify -->|"verification.verify()"| verification
    find -->|"recognition.find()"| recognition
    represent -->|"representation.represent()"| representation_mod
    analyze -->|"demography.analyze()"| demography
    stream -->|"streaming.analysis()"| streaming
    extract_faces -->|"detection.extract_faces()"| detection
    register -->|"datastore.register()"| datastore
    search -->|"datastore.search()"| datastore
    build_index -->|"datastore.build_index()"| datastore
    build_model -->|"modeling.build_model()"| modeling
```

**Sources:** [deepface/DeepFace.py:22-32](), [deepface/DeepFace.py:162-175](), [deepface/DeepFace.py:269-278](), [deepface/DeepFace.py:399-417](), [deepface/DeepFace.py:506-520](), [deepface/DeepFace.py:576-588](), [deepface/DeepFace.py:652-662](), [deepface/DeepFace.py:780-794](), [deepface/DeepFace.py:885-902](), [deepface/DeepFace.py:951-960]()

## Public Functions Overview

The Core API provides ten primary public functions, organized by functionality:

### Face Recognition Functions

| Function | Purpose | Return Type | Module |
|----------|---------|-------------|--------|
| `verify()` | 1:1 face verification between two images | `Dict[str, Any]` | `verification` |
| `find()` | 1:N face recognition using file-based database | `List[pd.DataFrame]` | `recognition` |
| `represent()` | Generate face embeddings (numerical vectors) | `List[Dict[str, Any]]` | `representation` |

### Database Integration Functions

| Function | Purpose | Return Type | Module |
|----------|---------|-------------|--------|
| `register()` | Store face embeddings in database | `Dict[str, Any]` | `datastore` |
| `search()` | Query database for matching faces | `List[pd.DataFrame]` | `datastore` |
| `build_index()` | Create ANN index for faster search | `None` | `datastore` |

### Analysis Functions

| Function | Purpose | Return Type | Module |
|----------|---------|-------------|--------|
| `analyze()` | Analyze facial attributes (age, gender, emotion, race) | `List[Dict[str, Any]]` | `demography` |
| `stream()` | Real-time recognition from video streams | `None` | `streaming` |
| `extract_faces()` | Detect and extract faces from images | `List[Dict[str, Any]]` | `detection` |

### Utility Functions

| Function | Purpose | Return Type | Module |
|----------|---------|-------------|--------|
| `build_model()` | Load pre-trained models | `Any` | `modeling` |

**Sources:** [deepface/DeepFace.py:54-960]()

## Core Processing Flow

Each API function follows a standard processing pattern that involves multiple internal modules working in sequence:

```mermaid
flowchart TD
    start["API Function Call<br/>(DeepFace.py)"]
    
    validate["Parameter Validation<br/>and Default Values"]
    
    load["Image Loading<br/>(image_utils)"]
    
    detect["Face Detection<br/>(detection module)"]
    
    align["Face Alignment<br/>(preprocessing)"]
    
    normalize["Normalization<br/>(preprocessing)"]
    
    model_load["Load Model<br/>(modeling module)"]
    
    inference["Model Inference"]
    
    process["Task-Specific Processing<br/>(verification/recognition/demography)"]
    
    result["Return Results"]
    
    start --> validate
    validate --> load
    load --> detect
    detect --> align
    align --> normalize
    normalize --> model_load
    model_load --> inference
    inference --> process
    process --> result
    
    detect -.no face found.-> error["Raise Exception<br/>(if enforce_detection=True)"]
```

**Sources:** [deepface/DeepFace.py:75-960](), Diagram 4 from high-level architecture

## Initialization and Configuration

The module performs critical initialization steps when imported:

### Environment Setup

```python
# Set Keras environment before TensorFlow import
os.environ["TF_USE_LEGACY_KERAS"] = "1"

# Suppress TensorFlow warnings
os.environ["TF_CPP_MIN_LOG_LEVEL"] = "3"
```

**Sources:** [deepface/DeepFace.py:8](), [deepface/DeepFace.py:44]()

### Dependency Validation

The module validates critical dependencies at import time:

1. **Keras Version Check**: Validates TensorFlow and Keras compatibility via `package_utils.validate_for_keras3()`
2. **Folder Initialization**: Creates required directories for model weights via `folder_utils.initialize_folder()`
3. **Logging Configuration**: Suppresses TensorFlow debug output based on version

**Sources:** [deepface/DeepFace.py:41-51]()

### Import Structure

```mermaid
graph TB
    DeepFace["DeepFace Module"]
    
    subgraph "Core Dependencies"
        tf["tensorflow"]
        np["numpy"]
        pd["pandas"]
        lightphe["lightphe<br/>(encryption)"]
        lightdsa["lightdsa<br/>(signatures)"]
    end
    
    subgraph "Package Commons"
        package_utils["package_utils"]
        folder_utils["folder_utils"]
        logger["Logger"]
    end
    
    subgraph "Processing Modules"
        modeling_mod["modeling"]
        representation_mod["representation"]
        verification_mod["verification"]
        recognition_mod["recognition"]
        demography_mod["demography"]
        detection_mod["detection"]
        streaming_mod["streaming"]
        preprocessing_mod["preprocessing"]
        datastore_mod["datastore"]
    end
    
    DeepFace --> tf
    DeepFace --> np
    DeepFace --> pd
    DeepFace --> lightphe
    DeepFace --> lightdsa
    DeepFace --> package_utils
    DeepFace --> folder_utils
    DeepFace --> logger
    DeepFace --> modeling_mod
    DeepFace --> representation_mod
    DeepFace --> verification_mod
    DeepFace --> recognition_mod
    DeepFace --> demography_mod
    DeepFace --> detection_mod
    DeepFace --> streaming_mod
    DeepFace --> preprocessing_mod
    DeepFace --> datastore_mod
```

**Sources:** [deepface/DeepFace.py:1-33]()

## Common Parameter Patterns

Many API functions share common parameters with consistent behavior:

### Image Input Parameters

| Parameter | Type | Description | Supported Formats |
|-----------|------|-------------|-------------------|
| `img_path` / `img` | `Union[str, NDArray, IO[bytes]]` | Input image(s) | File path, numpy array (BGR), file object, base64 encoded string |
| `img1_path`, `img2_path` | Same as above | Image pair for verification | Same as above |

### Model Selection Parameters

| Parameter | Type | Default | Options |
|-----------|------|---------|---------|
| `model_name` | `str` | `"VGG-Face"` | VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, Dlib, ArcFace, SFace, GhostFaceNet, Buffalo_L |
| `detector_backend` | `str` | `"opencv"` | opencv, mtcnn, retinaface, ssd, dlib, mediapipe, yolov8n/m/l, yolov11n/s/m/l, yolov12n/s/m/l, yunet, centerface, skip |
| `distance_metric` | `str` | `"cosine"` | cosine, euclidean, euclidean_l2, angular |

### Processing Control Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enforce_detection` | `bool` | `True` | Raise exception if no face detected |
| `align` | `bool` | `True` | Perform face alignment based on eye positions |
| `expand_percentage` | `int` | `0` | Expand detected facial area by percentage |
| `normalization` | `str` | `"base"` | Preprocessing normalization method |
| `silent` | `bool` | `False` | Suppress log messages |
| `anti_spoofing` | `bool` | `False` | Enable anti-spoofing detection |

**Sources:** [deepface/DeepFace.py:75-960]()

## Function Signatures and Delegation

### Face Verification

```python
def verify(
    img1_path: Union[str, NDArray[Any], IO[bytes], List[float]],
    img2_path: Union[str, NDArray[Any], IO[bytes], List[float]],
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    distance_metric: str = "cosine",
    # ... additional parameters
) -> Dict[str, Any]:
    return verification.verify(...)
```

**Sources:** [deepface/DeepFace.py:75-175]()

### Face Recognition

```python
def find(
    img_path: Union[str, NDArray[Any], IO[bytes]],
    db_path: str,
    model_name: str = "VGG-Face",
    # ... additional parameters
    credentials: Optional[Union[LightDSA, Dict[str, Any]]] = None,
) -> Union[List[pd.DataFrame], List[List[Dict[str, Any]]]]:
    return recognition.find(...)
```

**Sources:** [deepface/DeepFace.py:281-417]()

### Face Representation

```python
def represent(
    img_path: Union[str, NDArray[Any], IO[bytes], Sequence[...]],
    model_name: str = "VGG-Face",
    # ... additional parameters
    cryptosystem: Optional[LightPHE] = None,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    return representation.represent(...)
```

**Sources:** [deepface/DeepFace.py:420-520]()

### Facial Attribute Analysis

```python
def analyze(
    img_path: Union[str, NDArray[Any], IO[bytes], List[...]],
    actions: Union[Tuple[str, ...], List[str]] = ("emotion", "age", "gender", "race"),
    # ... additional parameters
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    return demography.analyze(...)
```

**Sources:** [deepface/DeepFace.py:178-278]()

### Real-time Streaming

```python
def stream(
    db_path: str = "",
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    # ... additional parameters
    time_threshold: int = 5,
    frame_threshold: int = 5,
) -> None:
    streaming.analysis(...)
```

**Sources:** [deepface/DeepFace.py:523-588]()

### Face Extraction

```python
def extract_faces(
    img_path: Union[str, NDArray[Any], IO[bytes], List[...]],
    detector_backend: str = "opencv",
    # ... additional parameters
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]:
    return detection.extract_faces(...)
```

**Sources:** [deepface/DeepFace.py:591-662]()

### Database Operations

```python
def register(
    img: Union[str, NDArray[Any], IO[bytes], List[...]],
    img_name: Optional[str] = None,
    # ... recognition parameters
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
) -> Dict[str, Any]:
    return datastore.register(...)

def search(
    img: Union[str, NDArray[Any], IO[bytes], List[...]],
    # ... recognition parameters
    database_type: str = "postgres",
    search_method: str = "exact",
) -> List[pd.DataFrame]:
    return datastore.search(...)

def build_index(
    model_name: str = "VGG-Face",
    # ... parameters
    database_type: str = "postgres",
    max_neighbors_per_node: int = 32,
) -> None:
    return datastore.build_index(...)
```

**Sources:** [deepface/DeepFace.py:724-794](), [deepface/DeepFace.py:797-902](), [deepface/DeepFace.py:905-960]()

## Model Building Function

The `build_model()` function provides direct access to the model factory:

```python
def build_model(model_name: str, task: str = "facial_recognition") -> Any:
    """
    Build a pre-trained model
    
    Args:
        model_name: Model identifier
        task: "facial_recognition", "facial_attribute", "face_detector", "spoofing"
    
    Returns:
        Built model instance
    """
    return modeling.build_model(task=task, model_name=model_name)
```

This function is useful for:
- Pre-loading models to avoid runtime latency
- Accessing model objects directly for custom operations
- Testing and debugging model behavior

**Sources:** [deepface/DeepFace.py:54-72]()

## CLI Interface

The module provides a command-line interface through the `cli()` function:

```python
def cli() -> None:
    """
    Command line interface function
    """
    import fire
    fire.Fire()
```

This enables command-line usage via the `deepface` command, using the `fire` library to automatically generate CLI commands from the public functions.

**Sources:** [deepface/DeepFace.py:665-671]()

## Deprecated Functions

The module maintains backward compatibility with deprecated functions:

```python
def detectFace(
    img_path: Union[str, NDArray[Any], IO[bytes]],
    target_size: Tuple[int, int] = (224, 224),
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
) -> Union[NDArray[Any], None]:
    logger.warn("Function detectFace is deprecated. Use extract_faces instead.")
    # ... delegates to extract_faces
```

This function is maintained for backward compatibility but logs a deprecation warning. Users should migrate to `extract_faces()`.

**Sources:** [deepface/DeepFace.py:677-721]()

## Error Handling Strategy

The Core API delegates error handling to internal modules, which follow these patterns:

1. **Detection Failures**: When `enforce_detection=True` and no face is detected, modules raise exceptions. When `False`, operations continue with placeholder values.

2. **Invalid Parameters**: Type validation and parameter checking occur in the delegated modules, raising `ValueError` or `TypeError` as appropriate.

3. **Model Loading Failures**: The `modeling` module handles model download failures, cache issues, and loading errors.

4. **Database Errors**: The `datastore` module handles connection failures, query errors, and index building issues.

**Sources:** Based on function signatures in [deepface/DeepFace.py:75-960]()

## Relationship to Other Components

The Core API serves as the integration point between:

- **User Interface Layer**: CLI, REST API, and direct Python imports all use these functions
- **Processing Modules**: Internal modules implement the actual processing logic
- **Model Layer**: The `modeling` module provides access to all neural network models
- **Storage Layer**: The `datastore` module handles persistent storage operations

For details on how these components interact, see:
- REST API implementation: [API Architecture](#7.1)
- Internal module structure: [Module Architecture](#2.2)
- Model management: [Model Management](#6.4)
- Database integration: [Database Abstraction Layer](#5.1)

**Sources:** [deepface/DeepFace.py:1-960](), Diagram 1 from high-level architecture

---

