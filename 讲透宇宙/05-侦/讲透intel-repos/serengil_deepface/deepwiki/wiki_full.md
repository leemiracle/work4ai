# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements.txt](requirements.txt)
- [requirements_local](requirements_local)
- [setup.py](setup.py)

</details>



## Purpose and Scope

DeepFace is a lightweight facial recognition and facial attribute analysis framework for Python. It provides a unified interface for face detection, recognition, verification, and demographic analysis (age, gender, emotion, race) by wrapping multiple state-of-the-art deep learning models. The framework handles the complete face recognition pipeline: detect → align → normalize → represent → verify/recognize.

This document covers the high-level architecture, core capabilities, and system components of DeepFace. For detailed installation instructions, see [Installation & Setup](#1.1). For usage examples, see [Quick Start Guide](#1.2). For API details, see [Core API](#2).

**Sources:** [README.md:1-485](), [deepface/DeepFace.py:1-73]()

## Core Capabilities

DeepFace provides five primary operations through the `DeepFace` module:

| Function | Purpose | Returns |
|----------|---------|---------|
| `verify()` | 1:1 face verification - determine if two images are the same person | Verification result with distance and confidence |
| `find()` | 1:N face recognition - search identity in file-based database | List of DataFrames with matched identities |
| `represent()` | Extract facial embeddings as multi-dimensional vectors | List of embedding dictionaries |
| `analyze()` | Predict facial attributes (age, gender, emotion, race) | List of attribute dictionaries |
| `stream()` | Real-time face recognition from video streams | None (displays results) |

Additional database-backed operations through the `datastore` module:

| Function | Purpose | Database Support |
|----------|---------|------------------|
| `register()` | Store face embeddings in database | PostgreSQL, MongoDB, Weaviate, Neo4j, PGVector, Pinecone |
| `search()` | Query face embeddings from database | PostgreSQL, MongoDB, Weaviate, Neo4j, PGVector, Pinecone |
| `build_index()` | Create ANN index for faster search | PostgreSQL, MongoDB (faiss-based) |

**Sources:** [deepface/DeepFace.py:54-663](), [deepface/modules/datastore.py:1-584]()

## System Architecture

### High-Level Component Structure

```mermaid
graph TB
    subgraph "User Interfaces"
        CLI["CLI Interface<br/>fire.Fire()"]
        PythonAPI["Python API<br/>from deepface import DeepFace"]
        RestAPI["REST API<br/>Flask Application"]
    end
    
    subgraph "Core DeepFace Module"
        DeepFaceModule["deepface/DeepFace.py<br/>Public Functions:<br/>verify(), find(), represent(),<br/>analyze(), stream(),<br/>extract_faces()"]
    end
    
    subgraph "Processing Modules"
        Detection["modules/detection.py<br/>extract_faces()"]
        Representation["modules/representation.py<br/>represent()"]
        Verification["modules/verification.py<br/>verify()"]
        Recognition["modules/recognition.py<br/>find()"]
        Demography["modules/demography.py<br/>analyze()"]
        Streaming["modules/streaming.py<br/>analysis()"]
    end
    
    subgraph "Model Management"
        Modeling["modules/modeling.py<br/>build_model()"]
        WeightUtils["commons/weight_utils.py<br/>download_weights()"]
    end
    
    subgraph "Storage Layer"
        Datastore["modules/datastore.py<br/>register(), search(),<br/>build_index()"]
        DatabaseABC["modules/database/types.py<br/>Database (Abstract Base Class)"]
        DBClients["Database Clients:<br/>postgres.py, mongo.py,<br/>weaviate.py, neo4j.py,<br/>pgvector.py, pinecone.py"]
        FileStore["recognition.py<br/>Pickle-based storage<br/>LightDSA signatures"]
    end
    
    CLI --> DeepFaceModule
    PythonAPI --> DeepFaceModule
    RestAPI --> DeepFaceModule
    
    DeepFaceModule --> Detection
    DeepFaceModule --> Representation
    DeepFaceModule --> Verification
    DeepFaceModule --> Recognition
    DeepFaceModule --> Demography
    DeepFaceModule --> Streaming
    DeepFaceModule --> Datastore
    
    Detection --> Modeling
    Representation --> Modeling
    Demography --> Modeling
    Streaming --> Recognition
    Streaming --> Demography
    
    Modeling --> WeightUtils
    
    Datastore --> DatabaseABC
    DatabaseABC --> DBClients
    Recognition --> FileStore
    
    Verification --> Representation
    Recognition --> Representation
    Recognition --> Detection
```

**Sources:** [deepface/DeepFace.py:1-722](), [deepface/modules/modeling.py:1-300](), [deepface/modules/datastore.py:1-584]()

### Face Processing Pipeline

The following diagram shows the complete data flow from input image to final results:

```mermaid
flowchart LR
    Input["Image Input<br/>str | np.ndarray<br/>IO[bytes] | base64"]
    
    LoadImage["image_utils.load_image()<br/>commons/image_utils.py"]
    
    DetectFace["detection.extract_faces()<br/>detector_backend parameter"]
    
    Detector["Face Detector Models<br/>opencv, mtcnn, retinaface,<br/>ssd, yolo, mediapipe,<br/>dlib, yunet, centerface"]
    
    FacialArea["FacialAreaRegion objects<br/>x, y, w, h, confidence,<br/>left_eye, right_eye"]
    
    AntiSpoof["Anti-Spoofing<br/>Fasnet model<br/>anti_spoofing=True"]
    
    Align["Face Alignment<br/>preprocessing.align_face()<br/>Based on eye positions"]
    
    Normalize["Preprocessing<br/>preprocessing.normalize_input()<br/>base, Facenet, VGGFace,<br/>ArcFace normalization"]
    
    Recognition["Face Recognition Model<br/>VGG-Face, Facenet, ArcFace,<br/>Dlib, Buffalo_L, etc."]
    
    Demographic["Demographic Models<br/>Age, Gender, Emotion, Race"]
    
    Embeddings["Embedding Vector<br/>128d to 4096d<br/>List[float]"]
    
    Attributes["Attribute Predictions<br/>age: float, gender: str,<br/>emotion: str, race: str"]
    
    Input --> LoadImage
    LoadImage --> DetectFace
    DetectFace --> Detector
    Detector --> FacialArea
    FacialArea --> AntiSpoof
    AntiSpoof --> Align
    Align --> Normalize
    Normalize --> Recognition
    Normalize --> Demographic
    Recognition --> Embeddings
    Demographic --> Attributes
```

**Sources:** [deepface/modules/detection.py:1-300](), [deepface/modules/representation.py:1-400](), [deepface/modules/preprocessing.py:1-200]()

## Key Components

### Main DeepFace Module

The primary interface is the `DeepFace` module at [deepface/DeepFace.py:1-722](). It provides wrapper functions that delegate to specialized modules:

- **`build_model(model_name, task)`** [deepface/DeepFace.py:54-72]() - Builds and caches models via singleton pattern
- **`verify(img1_path, img2_path, ...)`** [deepface/DeepFace.py:75-175]() - Delegates to `verification.verify()`
- **`find(img_path, db_path, ...)`** [deepface/DeepFace.py:281-417]() - Delegates to `recognition.find()`
- **`represent(img_path, ...)`** [deepface/DeepFace.py:420-520]() - Delegates to `representation.represent()`
- **`analyze(img_path, actions, ...)`** [deepface/DeepFace.py:178-278]() - Delegates to `demography.analyze()`
- **`stream(db_path, ...)`** [deepface/DeepFace.py:523-588]() - Delegates to `streaming.analysis()`
- **`extract_faces(img_path, ...)`** [deepface/DeepFace.py:591-662]() - Delegates to `detection.extract_faces()`

Database operations:
- **`register(img, ...)`** [deepface/DeepFace.py:724-786]() - Delegates to `datastore.register()`
- **`search(img, ...)`** [deepface/DeepFace.py:789-881]() - Delegates to `datastore.search()`
- **`build_index(...)`** [deepface/DeepFace.py:884-943]() - Delegates to `datastore.build_index()`

**Sources:** [deepface/DeepFace.py:1-943]()

### Processing Modules

Each core operation has a dedicated module in [deepface/modules/]():

1. **detection.py** - Face detection and extraction using multiple backends
2. **representation.py** - Embedding generation from face images
3. **verification.py** - Distance calculation and threshold-based verification
4. **recognition.py** - File-based face database search with LightDSA signatures
5. **demography.py** - Age, gender, emotion, and race prediction
6. **streaming.py** - Real-time video analysis with freeze-frame mechanism
7. **preprocessing.py** - Image normalization and face alignment

**Sources:** [deepface/modules/detection.py:1-300](), [deepface/modules/representation.py:1-400](), [deepface/modules/verification.py:1-300](), [deepface/modules/recognition.py:1-800]()

### Model Layer

The `modeling` module [deepface/modules/modeling.py:1-300]() implements a factory pattern with singleton caching:

```mermaid
graph TB
    BuildModel["modeling.build_model()<br/>task, model_name"]
    
    CachedModels["CACHED_MODELS<br/>Global dictionary<br/>Singleton cache"]
    
    FaceDetectors["Face Detectors<br/>models/face_detection/"]
    FaceRecognizers["Face Recognizers<br/>models/face_recognition/"]
    DemographyModels["Demography Models<br/>models/demography/"]
    SpoofingModel["Spoofing Model<br/>models/spoofing/"]
    
    WeightDownload["weight_utils.py<br/>download_weights_if_necessary()"]
    
    BuildModel --> CachedModels
    CachedModels -->|"Cache miss"| FaceDetectors
    CachedModels -->|"Cache miss"| FaceRecognizers
    CachedModels -->|"Cache miss"| DemographyModels
    CachedModels -->|"Cache miss"| SpoofingModel
    
    FaceDetectors --> WeightDownload
    FaceRecognizers --> WeightDownload
    DemographyModels --> WeightDownload
    SpoofingModel --> WeightDownload
```

**Sources:** [deepface/modules/modeling.py:1-300](), [deepface/commons/weight_utils.py:1-200]()

## Supported Models

### Face Detection Backends

DeepFace supports 18+ face detection backends via the `detector_backend` parameter:

| Backend | Implementation File | Key Features |
|---------|-------------------|--------------|
| `opencv` | models/face_detection/OpenCv.py | Haar Cascades, fast but less accurate |
| `ssd` | models/face_detection/Ssd.py | Caffe model, balanced speed/accuracy |
| `mtcnn` | models/face_detection/MtCnn.py | Multi-stage CNN, good accuracy |
| `retinaface` | models/face_detection/RetinaFace.py | Single-stage, excellent accuracy + landmarks |
| `mediapipe` | models/face_detection/MediaPipe.py | Google's solution, fast |
| `yolov8n/s/m/l` | models/face_detection/Yolo.py | YOLOv8 variants, various size/speed tradeoffs |
| `yolov11n/s/m/l` | models/face_detection/Yolo.py | YOLOv11 variants |
| `yolov12n/s/m/l` | models/face_detection/Yolo.py | YOLOv12 variants |
| `dlib` | models/face_detection/Dlib.py | HOG or CNN-based |
| `yunet` | models/face_detection/YuNet.py | OpenCV DNN module |
| `centerface` | models/face_detection/CenterFace.py | Anchor-free detection |
| `fastmtcnn` | models/face_detection/FastMtCnn.py | Optimized MTCNN |

**Sources:** [README.md:213-229](), [deepface/modules/detection.py:1-300]()

### Face Recognition Models

The following table shows supported face recognition models with their embedding dimensions:

| Model Name | Embedding Dimension | Implementation File | Measured LFW Accuracy |
|-----------|---------------------|---------------------|----------------------|
| `Facenet512` | 512-d | models/face_recognition/Facenet512.py | 98.4% |
| `Facenet` | 128-d | models/face_recognition/Facenet.py | 97.4% |
| `VGG-Face` | 4096-d | models/face_recognition/VGGFace.py | 96.7% (default) |
| `ArcFace` | 512-d | models/face_recognition/ArcFace.py | 96.7% |
| `Dlib` | 128-d | models/face_recognition/Dlib.py | 96.8% |
| `SFace` | 128-d | models/face_recognition/SFace.py | 93.0% |
| `GhostFaceNet` | 512-d | models/face_recognition/GhostFaceNet.py | 93.3% |
| `OpenFace` | 128-d | models/face_recognition/OpenFace.py | 78.7% |
| `DeepFace` | 4096-d | models/face_recognition/FbDeepFace.py | 69.0% |
| `DeepID` | 160-d | models/face_recognition/DeepID.py | 66.5% |
| `Buffalo_L` | 512-d | models/face_recognition/Buffalo_L.py | N/A (InsightFace) |

**Sources:** [README.md:169-210](), [deepface/modules/modeling.py:50-200]()

### Demographic Analysis Models

Four demographic models built on VGGFace backbone:

| Model | Task | Output | Implementation |
|-------|------|--------|----------------|
| Age | Age estimation | 101 classes (0-100 years) | models/demography/Age.py |
| Gender | Gender classification | 2 classes (Man, Woman) | models/demography/Gender.py |
| Emotion | Emotion recognition | 7 classes (angry, disgust, fear, happy, sad, surprise, neutral) | models/demography/Emotion.py |
| Race | Race/ethnicity prediction | 6 classes (asian, white, middle eastern, indian, latino hispanic, black) | models/demography/Race.py |

**Sources:** [README.md:100-112](), [deepface/modules/demography.py:1-300]()

## Database and Storage Options

### Storage Architecture

```mermaid
graph TB
    subgraph "Storage Abstraction"
        DatastoreModule["datastore.py<br/>register(), search(),<br/>build_index()"]
        DatabaseABC["database/types.py<br/>Database (ABC)<br/>Abstract Methods:<br/>insert_embeddings(),<br/>fetch_all_embeddings(),<br/>search_by_vector()"]
    end
    
    subgraph "Vector Databases (Native Indexing)"
        Weaviate["weaviate.py<br/>WeaviateClient<br/>HNSW index<br/>cosine/L2"]
        Neo4j["neo4j.py<br/>Neo4jClient<br/>GDS Vector Index<br/>Graph database"]
        PGVector["pgvector.py<br/>PGVectorClient<br/>HNSW index<br/>PostgreSQL extension"]
        Pinecone["pinecone.py<br/>PineconeClient<br/>Cloud vector DB<br/>Managed index"]
    end
    
    subgraph "Traditional Databases (External Indexing)"
        Postgres["postgres.py<br/>PostgresClient<br/>embeddings table<br/>+ faiss index"]
        MongoDB["mongo.py<br/>MongoDbClient<br/>embeddings collection<br/>+ faiss index"]
    end
    
    subgraph "File-Based Storage"
        PickleDB["recognition.py<br/>find() function<br/>.pkl files<br/>LightDSA signatures"]
    end
    
    DatastoreModule --> DatabaseABC
    DatabaseABC --> Weaviate
    DatabaseABC --> Neo4j
    DatabaseABC --> PGVector
    DatabaseABC --> Pinecone
    DatabaseABC --> Postgres
    DatabaseABC --> MongoDB
    
    DatastoreModule -.."stateful".-> PickleDB
```

**Sources:** [deepface/modules/datastore.py:1-584](), [deepface/modules/database/types.py:1-112]()

### Database Implementations

The system distinguishes between **vector databases** that manage their own indexes and **traditional databases** that require external faiss indexing:

| Database Type | Client Class | Index Management | Distance Metrics |
|--------------|--------------|------------------|------------------|
| PostgreSQL | `PostgresClient` | External (faiss) | cosine, euclidean, angular, euclidean_l2 |
| MongoDB | `MongoDbClient` | External (faiss) | cosine, euclidean, angular, euclidean_l2 |
| Weaviate | `WeaviateClient` | Native (HNSW) | cosine (L2-norm), L2-squared |
| Neo4j | `Neo4jClient` | Native (GDS) | cosine, euclidean |
| PGVector | `PGVectorClient` | Native (HNSW) | cosine, euclidean |
| Pinecone | `PineconeClient` | Native (managed) | cosine, euclidean |

Connection details can be provided via:
1. Direct connection string/dict as `connection_details` parameter
2. Environment variables: `DEEPFACE_POSTGRES_URI`, `DEEPFACE_MONGO_URI`, `DEEPFACE_WEAVIATE_URI`, `DEEPFACE_NEO4J_URI`, `DEEPFACE_PINECONE_API_KEY`
3. Existing connection object passed to `connection` parameter

**Sources:** [deepface/modules/datastore.py:89-252](), [deepface/modules/database/postgres.py:1-341](), [deepface/modules/database/mongo.py:1-315](), [deepface/modules/database/weaviate.py:1-306](), [deepface/modules/database/neo4j.py:1-348](), [deepface/modules/database/pgvector.py:1-385]()

### File-Based Storage

The `find()` function uses pickle files for stateful recognition with cryptographic signatures via LightDSA:

- Embeddings stored in `{db_path}/representations_{model_name}.pkl`
- Each pickle file signed with LightDSA to prevent malicious tampering
- Signatures prevent arbitrary code execution from modified pickle files
- Credentials provided via `LightDSA` instance or dict with `algorithm_name` and keys

**Sources:** [deepface/modules/recognition.py:1-800](), [README.md:353-365]()

## Deployment Options

### Python Package

Install from PyPI and use as a library:

```python
from deepface import DeepFace
result = DeepFace.verify("img1.jpg", "img2.jpg")
```

**Sources:** [README.md:38-58](), [setup.py:1-38]()

### Command-Line Interface

CLI powered by the `fire` framework:

```bash
deepface --help
```

The `cli()` function at [deepface/DeepFace.py:665-671]() exposes all public functions via command line.

**Sources:** [deepface/DeepFace.py:665-671](), [setup.py:32-34]()

### REST API Service

Flask-based REST API provides endpoints for all core operations:

```mermaid
graph LR
    Client["HTTP Client"]
    FlaskApp["Flask Application<br/>api/src/app.py<br/>create_app()"]
    Routes["API Routes<br/>api/src/routes.py"]
    Service["Service Module<br/>api/src/service.py"]
    DeepFaceCore["DeepFace Module<br/>Core Functions"]
    
    Client --> FlaskApp
    FlaskApp --> Routes
    Routes --> Service
    Service --> DeepFaceCore
    
    Routes -."/represent".-> Service
    Routes -."/verify".-> Service
    Routes -."/analyze".-> Service
    Routes -."/register".-> Service
    Routes -."/search".-> Service
    Routes -."/build/index".-> Service
```

Start the API service:
- Development: `cd scripts && ./service.sh`
- Docker: `cd scripts && ./dockerize.sh`

The service runs on gunicorn in production mode with configurable authentication via `DEEPFACE_API_KEY` environment variable.

**Sources:** [README.md:300-335](), [deepface/api/src/app.py:1-100](), [deepface/api/src/routes.py:1-200]()

## Configuration and Environment

### Key Configuration Parameters

Common parameters across all functions:

| Parameter | Values | Default | Purpose |
|-----------|--------|---------|---------|
| `model_name` | See Face Recognition Models table | `VGG-Face` | Recognition model selection |
| `detector_backend` | See Face Detection Backends table | `opencv` | Detection backend selection |
| `distance_metric` | `cosine`, `euclidean`, `euclidean_l2`, `angular` | `cosine` | Similarity measurement |
| `enforce_detection` | `True`, `False` | `True` | Raise exception if no face detected |
| `align` | `True`, `False` | `True` | Enable face alignment |
| `normalization` | `base`, `raw`, `Facenet`, `Facenet2018`, `VGGFace`, `VGGFace2`, `ArcFace` | `base` | Input preprocessing |
| `anti_spoofing` | `True`, `False` | `False` | Enable anti-spoofing check |
| `expand_percentage` | `0-100` | `0` | Expand detected face area |

**Sources:** [deepface/DeepFace.py:75-175](), [deepface/DeepFace.py:281-417]()

### Model Weight Management

Model weights are automatically downloaded and cached:

- Default cache location: `~/.deepface/weights/`
- Managed by `commons/weight_utils.py`
- Supports gdown (Google Drive) and direct HTTP downloads
- Weights are loaded only once per model via singleton pattern in `CACHED_MODELS` dictionary

**Sources:** [deepface/commons/weight_utils.py:1-200](), [deepface/modules/modeling.py:1-300]()

### Environment Variables

Configuration via environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `TF_USE_LEGACY_KERAS` | Use Keras 2.x with TF 2.16+ | `1` |
| `TF_CPP_MIN_LOG_LEVEL` | TensorFlow logging | `3` (errors only) |
| `DEEPFACE_POSTGRES_URI` | PostgreSQL connection | `postgresql://user:pass@host:5432/dbname` |
| `DEEPFACE_MONGO_URI` | MongoDB connection | `mongodb://user:pass@host:27017/` |
| `DEEPFACE_WEAVIATE_URL` | Weaviate URL | `http://localhost:8080` |
| `DEEPFACE_NEO4J_URI` | Neo4j connection | `neo4j://user:pass@host:7687` |
| `DEEPFACE_PINECONE_API_KEY` | Pinecone API key | `your-api-key` |
| `DEEPFACE_API_KEY` | REST API authentication | Bearer token for API access |

**Sources:** [deepface/DeepFace.py:7-48](), [deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/mongo.py:49-54](), [deepface/api/src/variables.py:1-50]()

## Dependencies

Core dependencies from [requirements.txt:1-18]():

| Package | Purpose |
|---------|---------|
| `tensorflow>=1.9.0`, `keras>=2.2.0` | Deep learning framework |
| `opencv-python>=4.5.5.64` | Image processing and default face detector |
| `numpy>=1.14.0`, `pandas>=0.23.4` | Data manipulation |
| `mtcnn>=0.1.0`, `retina-face>=0.0.14` | Optional face detectors |
| `Flask>=1.1.2`, `gunicorn>=20.1.0` | REST API service |
| `lightphe>=0.0.15`, `lightdsa>=0.0.3` | Encryption and signature support |
| `fire>=0.4.0` | CLI framework |
| `requests>=2.27.1`, `gdown>=3.10.1` | Model weight downloading |

Optional database dependencies (not in requirements.txt):
- `psycopg[binary]>=3.2.13` - PostgreSQL
- `pymongo>=4.3.3` - MongoDB
- `faiss-cpu>=1.7.3` - ANN indexing for traditional databases
- `weaviate-client>=3.26.7` - Weaviate
- `neo4j>=5.1.0` - Neo4j
- `pgvector>=0.3.6` - PGVector extension
- `pinecone>=5.4.2` - Pinecone

**Sources:** [requirements.txt:1-18](), [requirements_local:1-26](), [README.md:480-482]()

---

# Page: Installation & Setup

# Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepface/__init__.py](deepface/__init__.py)
- [deepface/commons/package_utils.py](deepface/commons/package_utils.py)
- [icon/model-portfolio-20240316.jpg](icon/model-portfolio-20240316.jpg)
- [package_info.json](package_info.json)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides comprehensive instructions for installing and setting up the DeepFace library. DeepFace is a lightweight face recognition and facial attribute analysis framework that requires proper setup of dependencies and environment configurations to function correctly.

For information about the overall architecture and features, see [Overview](#1).

## Prerequisites

Before installing DeepFace, ensure your system meets the following requirements:

- **Python**: Version 3.7 or higher is required
- **Operating System**: Compatible with Windows, macOS, and Linux
- **Hardware**: While not strictly required, a GPU is recommended for faster processing, especially for real-time applications

### System Dependencies

Depending on your operating system, you may need to install certain system libraries:

| OS | Required Dependencies |
|----|-----------------------|
| Linux | `ffmpeg`, `libsm6`, `libxext6`, `libhdf5-dev` |
| Windows | Visual C++ build tools may be required for some dependencies |
| macOS | XCode command line tools |

Sources: [Dockerfile:19-24]()

## Installation Methods

DeepFace can be installed in several ways, depending on your needs and environment.

```mermaid
flowchart TD
    Start["Start Installation"] --> Method{"Choose Installation Method"}
    
    Method -->|"Simple & Quick"| PIP["Install via pip"]
    Method -->|"Latest Code"| Source["Install from Source"]
    Method -->|"Containerized"| Docker["Use Docker"]
    
    PIP --> pip["pip install deepface"]
    Source --> clone["git clone repository"]
    Source --> install["pip install -e ."]
    Docker --> dockerfile["Build from Dockerfile"]
    Docker --> hub["Pull from Docker Hub"]
    
    pip --> Verify["Verify Installation"]
    install --> Verify
    dockerfile --> Verify
    hub --> Verify
```

Sources: [setup.py:13-38](), [Dockerfile:1-51]()

### 1. Installing via pip

The simplest method is to install DeepFace from PyPI using pip:

```bash
pip install deepface
```

This command installs DeepFace and its required dependencies.

### 2. Installing from Source

To install the latest version from source:

```bash
git clone https://github.com/serengil/deepface.git
cd deepface
pip install -e .
```

This method is useful when you need the most recent updates that haven't been released to PyPI yet.

Sources: [setup.py:13-38]()

### 3. Using Docker

The repository includes a Dockerfile for containerized deployment:

#### Building the Docker image from the repository:

```bash
git clone https://github.com/serengil/deepface.git
cd deepface
docker build -t deepface .
```

#### Running the container:

```bash
docker run -p 5000:5000 deepface
```

This exposes the DeepFace REST API on port 5000.

Sources: [Dockerfile:1-67](), [entrypoint.sh:1-6]()

## Dependencies

DeepFace relies on several key Python libraries:

```mermaid
graph TD
    DeepFace["DeepFace Library"] --> CoreDeps["Core Dependencies"]
    DeepFace --> OptionalDeps["Optional Dependencies"]
    
    CoreDeps --> Numpy["numpy==1.22.3"]
    CoreDeps --> Pandas["pandas==2.0.3"]
    CoreDeps --> Pillow["Pillow==9.0.0"]
    CoreDeps --> OpenCV["opencv-python==4.9.0.80"]
    CoreDeps --> TensorFlow["tensorflow==2.13.1"]
    CoreDeps --> Keras["keras==2.13.1"]
    
    OptionalDeps --> Dlib["dlib"]
    OptionalDeps --> LightGBM["lightgbm"]
    OptionalDeps --> Torch["torch"]
    OptionalDeps --> CMake["cmake"]
    
    Dlib --> FaceDetection["Alternative Face Detection"]
    LightGBM --> AttributeAnalysis["Attribute Analysis Models"]
    Torch --> AntiFace["Anti-Spoofing Models"]
```

Sources: [requirements_local:1-6](), [Dockerfile:54-56]()

### Optional Dependencies

Depending on your specific use case, you might need additional packages:

- **dlib**: For dlib-based detector backend
- **torch**: Required for face anti-spoofing functionality
- **lightgbm**: Used by some demographic models
- **cmake**: Required to build dlib on some systems

These can be installed separately as needed:

```bash
pip install dlib==19.20.0  # For dlib face detector
pip install torch==2.1.2   # For anti-spoofing
```

Sources: [Dockerfile:41-42](), [Dockerfile:54-56]()

## Configuration

After installation, DeepFace doesn't require explicit configuration for basic usage. However, understanding certain configuration aspects can be helpful:

### Model Weights Storage

By default, DeepFace stores model weights in the `.deepface` directory in your home folder. This location is used to cache models to avoid downloading them repeatedly.

### Environment Variables

For Docker deployments, the following environment variable is set:

- `PYTHONUNBUFFERED=1`: Ensures that Python output is sent straight to the container logs

Sources: [Dockerfile:60]()

## Verification

To verify your installation, you can run a simple face verification test:

```python
from deepface import DeepFace

# Simple verification between two images
result = DeepFace.verify(img1_path="path/to/image1.jpg", img2_path="path/to/image2.jpg")
print(result)
```

Or test the streaming functionality:

```python
from deepface import DeepFace

# Test real-time face recognition (will use your webcam if available)
DeepFace.stream("path/to/reference/photos")
```

Sources: [tests/stream.py:1-9]()

## Troubleshooting

### Common Installation Issues

| Issue | Solution |
|-------|----------|
| Missing system dependencies | Install required system libraries using your OS package manager |
| Version conflicts | Try creating a new virtual environment before installation |
| GPU not detected | Ensure proper CUDA and cuDNN installation for TensorFlow |
| Import errors | Verify all dependencies are installed with correct versions |

### TensorFlow CPU vs GPU

By default, the pip installation includes TensorFlow CPU. If you want to use GPU acceleration:

```bash
pip uninstall tensorflow
pip install tensorflow-gpu
```

For Docker deployments, uncomment line 39 in the Dockerfile to enable GPU support.

Sources: [Dockerfile:38-40]()

## Next Steps

After successful installation, you may want to explore:

- [Core API Interface](#2.1) to learn about the main functions
- [Face Verification](#3.1) to start comparing faces
- [Face Recognition](#3.2) to identify faces in images

Sources: [setup.py:13-38]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



This guide provides simple code examples to help you start using DeepFace immediately for common face recognition and analysis tasks. Each example demonstrates a core API function with minimal configuration. For comprehensive parameter documentation and advanced usage, see [DeepFace Module Interface](#2.1). For database integration details, see [Database Integration](#5).

---

## Import DeepFace

All DeepFace functionality is accessed through the main module:

```python
from deepface import DeepFace
```

**Sources:** [README.md:56-58]()

---

## Core API Functions Overview

The following diagram maps the primary DeepFace functions to their use cases:

```mermaid
graph TB
    subgraph "Face Recognition Tasks"
        verify["DeepFace.verify()<br/>1:1 Face Comparison"]
        find["DeepFace.find()<br/>1:N Search (File-based)"]
        register["DeepFace.register()<br/>Store Embedding in DB"]
        search["DeepFace.search()<br/>1:N Search (DB-backed)"]
    end
    
    subgraph "Face Analysis Tasks"
        analyze["DeepFace.analyze()<br/>Age, Gender, Emotion, Race"]
        represent["DeepFace.represent()<br/>Extract Embeddings"]
        extract["DeepFace.extract_faces()<br/>Detect Faces"]
    end
    
    subgraph "Real-time Tasks"
        stream["DeepFace.stream()<br/>Webcam Recognition"]
    end
    
    verify --> UseCase1["Compare two face images"]
    find --> UseCase2["Search identity in folder"]
    register --> UseCase3["Add face to database"]
    search --> UseCase4["Query database for matches"]
    analyze --> UseCase5["Predict demographic attributes"]
    represent --> UseCase6["Get face vector embeddings"]
    extract --> UseCase7["Locate faces in image"]
    stream --> UseCase8["Process video stream"]
    
    style verify fill:#f9f9f9
    style find fill:#f9f9f9
    style register fill:#f9f9f9
    style search fill:#f9f9f9
```

**Sources:** [deepface/DeepFace.py:54-663](), [README.md:60-334]()

---

## Face Verification (1:1 Comparison)

The `verify()` function determines if two images contain the same person:

```python
result = DeepFace.verify(
    img1_path="img1.jpg", 
    img2_path="img2.jpg"
)

print(result["verified"])      # True or False
print(result["distance"])       # Similarity score
print(result["threshold"])      # Decision boundary
print(result["confidence"])     # Percentage confidence
```

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `model_name` | `"VGG-Face"` | Recognition model: `"VGG-Face"`, `"Facenet"`, `"ArcFace"`, etc. |
| `detector_backend` | `"opencv"` | Face detector: `"opencv"`, `"retinaface"`, `"mtcnn"`, etc. |
| `distance_metric` | `"cosine"` | Similarity metric: `"cosine"`, `"euclidean"`, `"angular"` |
| `enforce_detection` | `True` | Raise exception if no face detected |

### Example with Custom Configuration

```python
result = DeepFace.verify(
    img1_path="person1.jpg",
    img2_path="person2.jpg",
    model_name="Facenet512",
    detector_backend="retinaface",
    distance_metric="cosine"
)
```

**Sources:** [deepface/DeepFace.py:75-176](), [README.md:60-68]()

---

## Face Recognition (1:N Search)

### File-Based Recognition with `find()`

The `find()` function searches for faces in a directory structure:

```python
import pandas as pd

dfs = DeepFace.find(
    img_path="target.jpg", 
    db_path="C:/my_database"
)

# Results are returned as list of DataFrames (one per detected face)
for df in dfs:
    print(df[["identity", "distance", "confidence"]])
```

### Directory Structure

Organize your database with one folder per person:

```
my_database/
├── alice/
│   ├── alice1.jpg
│   ├── alice2.jpg
│   └── alice3.jpg
├── bob/
│   └── bob1.jpg
└── charlie/
    ├── charlie1.jpg
    └── charlie2.jpg
```

### Result DataFrame Columns

| Column | Description |
|--------|-------------|
| `identity` | Path to matched image in database |
| `distance` | Similarity score (lower = more similar) |
| `threshold` | Decision threshold for this model |
| `confidence` | Confidence percentage (0-100) |
| `source_x`, `source_y`, `source_w`, `source_h` | Face location in query image |
| `target_x`, `target_y`, `target_w`, `target_h` | Face location in matched image |

**Sources:** [deepface/DeepFace.py:281-418](), [README.md:70-78](), [README.md:124-134]()

---

## Database-Backed Recognition

For larger-scale deployments, use database storage instead of file-based recognition:

### Register Faces to Database

```python
# Register a single face
DeepFace.register(
    img="person1.jpg",
    database_type="postgres"
)

# Register multiple faces
for img_path in image_paths:
    DeepFace.register(
        img=img_path,
        database_type="postgres"
    )
```

### Search Database

```python
# Exact search
results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    search_method="exact"
)

# Approximate Nearest Neighbor (ANN) search
DeepFace.build_index(database_type="postgres")  # Build index first

results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    search_method="ann"  # Much faster for large databases
)
```

### Supported Database Types

| Database | Value | Notes |
|----------|-------|-------|
| PostgreSQL | `"postgres"` | Traditional RDBMS with external FAISS index |
| MongoDB | `"mongo"` | Document database with external FAISS index |
| Weaviate | `"weaviate"` | Native vector database |
| Neo4j | `"neo4j"` | Graph database with GDS vector index |
| PGVector | `"pgvector"` | PostgreSQL with native vector extension |
| Pinecone | `"pinecone"` | Cloud-managed vector database |

### Database Connection

Connection details can be provided via environment variables:

```bash
export DEEPFACE_POSTGRES_URI="postgresql://user:pass@localhost:5432/deepface"
export DEEPFACE_MONGO_URI="mongodb://localhost:27017"
export DEEPFACE_WEAVIATE_URL="http://localhost:8080"
export DEEPFACE_NEO4J_URI="neo4j://user:pass@localhost:7687"
```

**Sources:** [deepface/DeepFace.py:724-844](), [README.md:82-98](), [deepface/modules/datastore.py:34-476]()

---

## Facial Attribute Analysis

The `analyze()` function predicts demographic attributes:

```python
results = DeepFace.analyze(
    img_path="face.jpg",
    actions=["age", "gender", "emotion", "race"]
)

# Results for first detected face
face = results[0]
print(f"Age: {face['age']}")
print(f"Gender: {face['dominant_gender']}")
print(f"Emotion: {face['dominant_emotion']}")
print(f"Race: {face['dominant_race']}")
```

### Detailed Output Structure

```python
{
    "age": 28,
    "region": {"x": 120, "y": 80, "w": 150, "h": 150},
    "face_confidence": 0.98,
    
    "gender": {
        "Woman": 2.3,
        "Man": 97.7
    },
    "dominant_gender": "Man",
    
    "emotion": {
        "angry": 0.1,
        "disgust": 0.0,
        "fear": 0.2,
        "happy": 95.5,
        "sad": 1.2,
        "surprise": 2.0,
        "neutral": 1.0
    },
    "dominant_emotion": "happy",
    
    "race": {
        "asian": 5.2,
        "indian": 3.1,
        "black": 1.5,
        "white": 85.6,
        "middle eastern": 2.8,
        "latino hispanic": 1.8
    },
    "dominant_race": "white"
}
```

### Selective Analysis

Analyze only specific attributes to improve performance:

```python
# Only predict age and gender
results = DeepFace.analyze(
    img_path="face.jpg",
    actions=["age", "gender"]
)
```

**Sources:** [deepface/DeepFace.py:178-279](), [README.md:100-112]()

---

## Extract Face Embeddings

The `represent()` function converts face images to numerical vectors:

```python
embeddings = DeepFace.represent(
    img_path="face.jpg",
    model_name="Facenet512"
)

# Get embedding for first detected face
embedding_vector = embeddings[0]["embedding"]
print(f"Embedding dimensions: {len(embedding_vector)}")
print(f"First 5 values: {embedding_vector[:5]}")
```

### Embedding Dimensions by Model

| Model | Dimensions | Description |
|-------|------------|-------------|
| `Facenet` | 128 | Fast, accurate |
| `Facenet512` | 512 | Higher dimensionality |
| `VGG-Face` | 4096 | Original VGGFace |
| `ArcFace` | 512 | State-of-the-art accuracy |
| `Dlib` | 128 | Lightweight |
| `OpenFace` | 128 | Open source implementation |
| `Buffalo_L` | 512 | InsightFace model |

### Typical Use Cases

```python
# Store embeddings for later comparison
embedding_obj = DeepFace.represent(
    img_path="user_photo.jpg",
    model_name="Facenet512"
)[0]

# Save to database
user_embedding = embedding_obj["embedding"]
# db.save(user_id, user_embedding)

# Compare with pre-calculated embeddings
target_embedding = DeepFace.represent(
    img_path="query.jpg",
    model_name="Facenet512"
)[0]["embedding"]

# Manual similarity calculation
from deepface.modules.verification import find_cosine_distance
distance = find_cosine_distance(user_embedding, target_embedding)
```

**Sources:** [deepface/DeepFace.py:420-521](), [README.md:153-168]()

---

## Face Detection

The `extract_faces()` function locates and extracts faces from images:

```python
faces = DeepFace.extract_faces(
    img_path="group_photo.jpg",
    detector_backend="retinaface"
)

print(f"Found {len(faces)} faces")

for i, face_obj in enumerate(faces):
    face_array = face_obj["face"]           # Numpy array of face
    facial_area = face_obj["facial_area"]   # Bounding box
    confidence = face_obj["confidence"]     # Detection confidence
    
    print(f"Face {i+1}:")
    print(f"  Location: x={facial_area['x']}, y={facial_area['y']}")
    print(f"  Size: {facial_area['w']}x{facial_area['h']}")
    print(f"  Confidence: {confidence:.2f}")
```

### Available Detectors

| Backend | Speed | Accuracy | Notes |
|---------|-------|----------|-------|
| `opencv` | ⚡⚡⚡ | ⭐ | Default, fastest |
| `ssd` | ⚡⚡⚡ | ⭐⭐ | Good balance |
| `mtcnn` | ⚡ | ⭐⭐⭐ | Accurate, slow |
| `retinaface` | ⚡ | ⭐⭐⭐⭐ | Best accuracy |
| `yolov8n/m/l` | ⚡⚡ | ⭐⭐⭐ | YOLO variants |
| `mediapipe` | ⚡⚡⚡ | ⭐⭐ | Google's detector |
| `dlib` | ⚡⚡ | ⭐⭐ | HOG-based |

**Sources:** [deepface/DeepFace.py:591-663](), [README.md:213-265]()

---

## Real-Time Video Analysis

The `stream()` function processes webcam or video feeds:

```python
# Basic streaming with recognition
DeepFace.stream(db_path="C:/my_database")

# With custom configuration
DeepFace.stream(
    db_path="C:/my_database",
    model_name="Facenet512",
    detector_backend="opencv",
    time_threshold=5,      # Show result for 5 seconds
    frame_threshold=5      # Analyze after 5 sequential frames
)
```

### Streaming Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `db_path` | `""` | Path to face database for recognition |
| `model_name` | `"VGG-Face"` | Recognition model |
| `detector_backend` | `"opencv"` | Face detector |
| `enable_face_analysis` | `True` | Enable demographic analysis |
| `source` | `0` | Video source (0 = default webcam) |
| `time_threshold` | `5` | Seconds to display results |
| `frame_threshold` | `5` | Frames to confirm detection |

**Sources:** [deepface/DeepFace.py:523-589](), [README.md:114-152]()

---

## Workflow Diagram

The following diagram illustrates typical workflows for common DeepFace operations:

```mermaid
flowchart TD
    Start["User Application"] --> Task{Task Type?}
    
    Task -->|"1:1 Comparison"| Verify["DeepFace.verify()"]
    Verify --> VerifyResult["Result:<br/>verified, distance,<br/>threshold, confidence"]
    
    Task -->|"1:N File Search"| Find["DeepFace.find()"]
    Find --> FindResult["List[DataFrame]:<br/>identity, distance,<br/>facial_area"]
    
    Task -->|"1:N DB Search"| DBChoice{First Time?}
    DBChoice -->|Yes| Register["DeepFace.register()"]
    Register --> Indexed["Embeddings Stored"]
    DBChoice -->|No| Search["DeepFace.search()"]
    Indexed --> Search
    Search --> SearchResult["List[DataFrame]:<br/>img_name, distance,<br/>id"]
    
    Task -->|"Demographics"| Analyze["DeepFace.analyze()"]
    Analyze --> AnalyzeResult["List[Dict]:<br/>age, gender,<br/>emotion, race"]
    
    Task -->|"Get Vectors"| Represent["DeepFace.represent()"]
    Represent --> RepResult["List[Dict]:<br/>embedding,<br/>facial_area"]
    
    Task -->|"Face Detection"| Extract["DeepFace.extract_faces()"]
    Extract --> ExtractResult["List[Dict]:<br/>face, facial_area,<br/>confidence"]
    
    Task -->|"Video Stream"| Stream["DeepFace.stream()"]
    Stream --> StreamResult["Real-time Display<br/>with Annotations"]
    
    style Verify fill:#f9f9f9
    style Find fill:#f9f9f9
    style Register fill:#f9f9f9
    style Search fill:#f9f9f9
    style Analyze fill:#f9f9f9
    style Represent fill:#f9f9f9
    style Extract fill:#f9f9f9
    style Stream fill:#f9f9f9
```

**Sources:** [deepface/DeepFace.py:54-663]()

---

## Function Parameter Quick Reference

The following table summarizes common parameters across DeepFace functions:

| Parameter | Functions | Type | Description |
|-----------|-----------|------|-------------|
| `img_path` / `img` | All except `stream` | `str` or `np.ndarray` | Image file path, numpy array, or base64 |
| `model_name` | `verify`, `find`, `represent`, `register`, `search`, `stream` | `str` | Face recognition model name |
| `detector_backend` | All except `represent` | `str` | Face detection algorithm |
| `enforce_detection` | Most functions | `bool` | Raise error if no face found |
| `align` | Most functions | `bool` | Enable face alignment |
| `distance_metric` | `verify`, `find`, `search`, `stream` | `str` | Similarity metric |
| `anti_spoofing` | Most functions | `bool` | Enable liveness detection |

**Sources:** [deepface/DeepFace.py:75-663]()

---

## Next Steps

After getting started with these basic examples:

- **Explore model options**: See [Face Recognition Models](#6.2) for performance comparisons
- **Configure detection**: See [Face Detection](#3.1) for detector backend details  
- **Scale with databases**: See [Database Integration](#5) for production deployment
- **Deploy as API**: See [REST API](#7) for web service integration
- **Optimize performance**: See [Performance Benchmarking](#8.3) for accuracy metrics

**Sources:** [README.md:1-485]()

---

# Page: Project Structure

# Project Structure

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



This document provides an overview of the DeepFace codebase organization, key directories, and development environment setup. It covers the physical layout of files and folders that implement the facial recognition and analysis framework.

For information about the logical architecture and how components interact, see [Architecture](#2). For development workflow and contribution guidelines, see [Contributing Guidelines](#7.3).

## Repository Layout

The DeepFace project follows a standard Python package structure with additional directories for testing, benchmarking, and deployment configurations.

### Top-Level Directory Structure

```mermaid
graph TD
    ROOT["deepface (repository root)"]
    
    ROOT --> PKG["deepface/ (main package)"]
    ROOT --> TESTS["tests/"]
    ROOT --> BENCH["benchmarks/"]
    ROOT --> CONFIG[".vscode/, .gitignore"]
    ROOT --> META["package_info.json, setup.py"]
    ROOT --> DEPLOY["Dockerfile, docker-compose.yml"]
    
    PKG --> CORE["DeepFace.py (main API)"]
    PKG --> MODULES["modules/ (processing logic)"]
    PKG --> COMMONS["commons/ (utilities)"]
    PKG --> INIT["__init__.py"]
    
    TESTS --> DATASET["dataset/ (test images)"]
    TESTS --> UNIT["test_*.py (unit tests)"]
    TESTS --> DATA["*.pkl, *.csv (test data)"]
    
    BENCH --> RESULTS["results/ (performance data)"]
    BENCH --> OUTPUTS["outputs/ (generated files)"]
    BENCH --> BDATA["dataset/ (benchmark images)"]
```

**Sources:** [.gitignore:1-20](), [deepface/__init__.py:1-2](), [package_info.json:1-3]()

### Core Package Structure

The main `deepface` package contains the primary API interface and supporting modules organized by functionality.

```mermaid
graph TB
    DEEPFACE["deepface/"]
    
    DEEPFACE --> API["DeepFace.py<br/>Public API Functions"]
    DEEPFACE --> INIT["__init__.py"]
    
    DEEPFACE --> MODULES["modules/"]
    MODULES --> MODELING["modeling.py<br/>Model Factory"]
    MODULES --> VERIFICATION["verification.py<br/>verify()"] 
    MODULES --> RECOGNITION["recognition.py<br/>find()"]
    MODULES --> REPRESENTATION["representation.py<br/>represent()"]
    MODULES --> DEMOGRAPHY["demography.py<br/>analyze()"]
    MODULES --> DETECTION["detection.py<br/>extract_faces()"]
    MODULES --> STREAMING["streaming.py<br/>stream()"]
    MODULES --> DATASTORE["datastore.py<br/>register(), search()"]
    MODULES --> PREPROCESSING["preprocessing.py<br/>normalize_input()"]
    
    DEEPFACE --> COMMONS["commons/"]
    COMMONS --> LOGGER["logger.py<br/>Logger class"]
    COMMONS --> WEIGHT_UTILS["weight_utils.py<br/>download_weights()"]
    COMMONS --> IMAGE_UTILS["image_utils.py<br/>load_image()"]
    COMMONS --> FOLDER_UTILS["folder_utils.py"]
    COMMONS --> PACKAGE_UTILS["package_utils.py"]
    
    DEEPFACE --> MODELS["models/"]
    MODELS --> FACIAL_REC["facial_recognition/<br/>VGGFace, Facenet, ArcFace, etc."]
    MODELS --> FACE_DET["face_detection/<br/>OpenCv, MTCNN, RetinaFace, etc."]
    MODELS --> DEMOG["demography/<br/>Age, Gender, Emotion, Race"]
    MODELS --> SPOOF["spoofing/<br/>Fasnet"]
    MODELS --> BASE["Detector.py, FacialRecognition.py<br/>Base classes"]
    
    DEEPFACE --> API_DIR["api/"]
    API_DIR --> SRC["src/"]
    SRC --> APP["app.py<br/>Flask application"]
    SRC --> ROUTES["modules/routes.py"]
    
    DEEPFACE --> CONFIG["config/"]
    CONFIG --> THRESHOLD["threshold.py"]
    CONFIG --> CONFIDENCE["confidence.py"]
```

**Sources:** [deepface/DeepFace.py:1-900](), [deepface/modules/modeling.py:1-131](), [deepface/modules/verification.py:1-605](), [deepface/modules/recognition.py:1-850](), [deepface/modules/representation.py:1-226](), [deepface/modules/demography.py:1-244](), [deepface/modules/detection.py:1-600](), [deepface/modules/streaming.py:1-550]()

## Module Responsibilities

### Public API Layer (`DeepFace.py`)

The main API module [deepface/DeepFace.py:1-900]() provides wrapper functions that delegate to specialized modules:

| API Function | Implementing Module | Purpose |
|-------------|---------------------|---------|
| `verify()` | `verification.verify()` | 1:1 face comparison |
| `find()` | `recognition.find()` | 1:N face search (file-based) |
| `represent()` | `representation.represent()` | Embedding extraction |
| `analyze()` | `demography.analyze()` | Attribute analysis |
| `extract_faces()` | `detection.extract_faces()` | Face detection |
| `stream()` | `streaming.analysis()` | Real-time video processing |
| `register()` | `datastore.register()` | Store embeddings in database |
| `search()` | `datastore.search()` | Query database for matches |
| `build_model()` | `modeling.build_model()` | Model factory function |

**Sources:** [deepface/DeepFace.py:54-900]()

### Core Processing Modules

Each module in `deepface/modules/` handles a specific task:

```mermaid
graph LR
    subgraph "Detection Pipeline"
        DET["detection.py<br/>extract_faces()"]
        DET_IMPL["detect_faces()<br/>align_img_wrt_eyes()"]
        DET --> DET_IMPL
    end
    
    subgraph "Representation Pipeline"
        REP["representation.py<br/>represent()"]
        REP_IMPL["Batch processing<br/>Normalization<br/>Encryption support"]
        REP --> REP_IMPL
    end
    
    subgraph "Verification Pipeline"
        VER["verification.py<br/>verify()"]
        VER_IMPL["find_distance()<br/>find_threshold()<br/>find_confidence()"]
        VER --> VER_IMPL
    end
    
    subgraph "Recognition Pipeline"
        REC["recognition.py<br/>find()"]
        REC_IMPL["Pickle DB management<br/>LightDSA signatures<br/>find_batched()"]
        REC --> REC_IMPL
    end
    
    subgraph "Analysis Pipeline"
        DEM["demography.py<br/>analyze()"]
        DEM_IMPL["Age, Gender<br/>Emotion, Race<br/>predictions"]
        DEM --> DEM_IMPL
    end
    
    subgraph "Model Management"
        MOD["modeling.py<br/>build_model()"]
        MOD_IMPL["AVAILABLE_MODELS dict<br/>cached_models singleton"]
        MOD --> MOD_IMPL
    end
```

**Sources:** [deepface/modules/detection.py:47-663](), [deepface/modules/representation.py:23-226](), [deepface/modules/verification.py:27-605](), [deepface/modules/recognition.py:31-850](), [deepface/modules/demography.py:16-244](), [deepface/modules/modeling.py:98-131]()

### Model Organization

The `models/` directory organizes model implementations by task type:

```mermaid
graph TB
    MODELS["models/"]
    
    MODELS --> BASE_CLASSES["Base Classes"]
    BASE_CLASSES --> DETECTOR["Detector.py<br/>Abstract detector interface"]
    BASE_CLASSES --> FACIAL_REC["FacialRecognition.py<br/>Abstract recognition interface"]
    BASE_CLASSES --> DEMOGRAPHY["Demography.py<br/>Abstract attribute interface"]
    
    MODELS --> FR["facial_recognition/"]
    FR --> VGGFACE["VGGFace.py<br/>VggFaceClient"]
    FR --> FACENET["Facenet.py<br/>FaceNet128dClient<br/>FaceNet512dClient"]
    FR --> ARCFACE["ArcFace.py<br/>ArcFaceClient"]
    FR --> OPENFACE["OpenFace.py<br/>OpenFaceClient"]
    FR --> DEEPFACE_M["FbDeepFace.py<br/>DeepFaceClient"]
    FR --> DEEPID["DeepID.py<br/>DeepIdClient"]
    FR --> DLIB["Dlib.py<br/>DlibClient"]
    FR --> SFACE["SFace.py<br/>SFaceClient"]
    FR --> GHOST["GhostFaceNet.py<br/>GhostFaceNetClient"]
    FR --> BUFFALO["Buffalo_L.py<br/>Buffalo_L"]
    
    MODELS --> FD["face_detection/"]
    FD --> OPENCV["OpenCv.py<br/>OpenCvClient"]
    FD --> MTCNN["MtCnn.py<br/>MtCnnClient"]
    FD --> RETINA["RetinaFace.py<br/>RetinaFaceClient"]
    FD --> SSD["Ssd.py<br/>SsdClient"]
    FD --> MEDIAPIPE["MediaPipe.py<br/>MediaPipeClient"]
    FD --> YOLO["Yolo.py<br/>YoloDetectorClientV8n/m/l<br/>YoloDetectorClientV11n/s/m/l<br/>YoloDetectorClientV12n/s/m/l"]
    FD --> YUNET["YuNet.py<br/>YuNetClient"]
    FD --> CENTERFACE["CenterFace.py<br/>CenterFaceClient"]
    FD --> DLIB_DET["Dlib.py<br/>DlibClient"]
    FD --> FASTMTCNN["FastMtCnn.py<br/>FastMtCnnClient"]
    
    MODELS --> DA["demography/"]
    DA --> AGE["Age.py<br/>ApparentAgeClient"]
    DA --> GENDER["Gender.py<br/>GenderClient"]
    DA --> EMOTION["Emotion.py<br/>EmotionClient"]
    DA --> RACE["Race.py<br/>RaceClient"]
    
    MODELS --> SPOOFING["spoofing/"]
    SPOOFING --> FASNET["FasNet.py<br/>Fasnet"]
```

**Sources:** [deepface/modules/modeling.py:50-95](), [deepface/models/face_detection/MtCnn.py:14-65]()

### Commons Utilities

The `commons/` directory provides cross-cutting utilities:

| Module | Key Functions | Purpose |
|--------|---------------|---------|
| `image_utils.py` | `load_image()`, `yield_images()`, `find_image_hash()` | Image loading and file operations |
| `weight_utils.py` | `download_weights()` | Model weight management |
| `logger.py` | `Logger` class | Centralized logging |
| `preprocessing.py` | `normalize_input()`, `resize_image()` | Image preprocessing |
| `folder_utils.py` | `initialize_folder()` | Directory initialization |
| `package_utils.py` | `validate_for_keras3()`, `get_tf_major_version()` | Dependency validation |

**Sources:** [deepface/DeepFace.py:20-31](), [deepface/modules/verification.py:10-23]()

## Package Configuration

### Version Management

The project maintains version information in synchronized locations and validates consistency through automated tests. The version is defined in `package_info.json` and exposed through the `deepface` package's `__version__` attribute [deepface/DeepFace.py:33]().

**Sources:** [deepface/DeepFace.py:33]()

### Development Environment

The project includes VS Code configuration for consistent development experience:

```mermaid
graph LR
    VSCODE[".vscode/settings.json"]
    
    VSCODE --> LINTING["pylint enabled"]
    VSCODE --> FORMATTING["black formatter"]
    VSCODE --> TYPING["basic type checking"]
    VSCODE --> PATHS["analysis paths: ./deepface"]
    
    FORMATTING --> LINELENGHT["line-length: 100"]
    LINTING --> MINIMAL["minimal checkers: false"]
    TYPING --> MODE["typeCheckingMode: basic"]
```

**Configuration Details:**
- **Formatter:** Black with 100 character line length [.vscode/settings.json:9-10]()
- **Linter:** Pylint with full checkers enabled [.vscode/settings.json:2-4]()
- **Type Checking:** Basic mode with deepface package in analysis path [.vscode/settings.json:8,12-14]()
- **Auto-save:** Enabled with format on save [.vscode/settings.json:5-7]()

**Sources:** [.vscode/settings.json:1-18]()

## Model Factory Pattern

The `modeling.py` module implements a singleton pattern for model instantiation:

```mermaid
graph TD
    BUILD["build_model(task, model_name)"]
    
    BUILD --> CHECK_TASK["Check task in<br/>AVAILABLE_MODELS"]
    CHECK_TASK --> CHECK_CACHE["Check cached_models<br/>global dict"]
    
    CHECK_CACHE -->|"Cache miss"| LOOKUP["Lookup in<br/>AVAILABLE_MODELS[task][model_name]"]
    CHECK_CACHE -->|"Cache hit"| RETURN["Return cached instance"]
    
    LOOKUP --> INSTANTIATE["Instantiate model class"]
    INSTANTIATE --> CACHE["Store in<br/>cached_models[task][model_name]"]
    CACHE --> RETURN
    
    subgraph "AVAILABLE_MODELS Structure"
        TASKS["Tasks:<br/>facial_recognition<br/>face_detector<br/>facial_attribute<br/>spoofing"]
        MODELS["Model name → Class mapping<br/>e.g., 'VGG-Face' → VggFaceClient"]
        TASKS --> MODELS
    end
```

The `AVAILABLE_MODELS` dictionary maps task types to model implementations [deepface/modules/modeling.py:50-95](). Each model class is instantiated once and cached in the global `cached_models` dictionary [deepface/modules/modeling.py:115-130]().

**Sources:** [deepface/modules/modeling.py:98-131](), [deepface/modules/modeling.py:50-95]()

## Data Flow Through Modules

### Face Recognition Pipeline (`find()`)

The file-based recognition system uses pickle files with cryptographic signatures:

```mermaid
graph LR
    FIND["find() entry point"]
    
    FIND --> LOAD_IMG["image_utils.load_image()"]
    LOAD_IMG --> BUILD_PATH["Build datastore path:<br/>ds_model_{model}_detector_{detector}_<br/>aligned/unaligned_normalization_{norm}_<br/>expand_{exp}.pkl"]
    
    BUILD_PATH --> CHECK_FILE{"Pickle file exists?"}
    CHECK_FILE -->|No| CREATE["__save_representations()<br/>Create empty file<br/>Sign with LightDSA"]
    CHECK_FILE -->|Yes| VERIFY["__verify_signature()<br/>Validate LightDSA signature"]
    
    CREATE --> LOAD
    VERIFY --> LOAD["__load_representations()<br/>pickle.load()"]
    
    LOAD --> SYNC["Sync with filesystem<br/>Find new/old/replaced images"]
    SYNC --> EMBED["__find_bulk_embeddings()<br/>Process new images"]
    EMBED --> SAVE["__save_representations()<br/>Sign with LightDSA"]
    
    SAVE --> EXTRACT["detection.extract_faces()<br/>Detect faces in query"]
    EXTRACT --> COMPUTE["Compute distances<br/>verification.find_distance()"]
    COMPUTE --> FILTER["Filter by threshold<br/>Sort by distance"]
    FILTER --> RETURN["Return List[pd.DataFrame]<br/>or List[List[Dict]]"]
```

The pickle datastore filename encodes the configuration to ensure consistency [deepface/modules/recognition.py:157-172](). Files are cryptographically signed using LightDSA to prevent tampering [deepface/modules/recognition.py:769-794]().

**Sources:** [deepface/modules/recognition.py:31-411](), [deepface/modules/recognition.py:697-804]()

### Batched Recognition (`find_batched()`)

For large-scale operations, the batched version uses vectorized distance computation:

```mermaid
graph TD
    BATCH["find_batched()"]
    
    BATCH --> PREP_EMB["Convert representations<br/>to numpy array (N, D)"]
    PREP_EMB --> PREP_META["Extract metadata fields<br/>into separate arrays"]
    
    BATCH --> LOOP["For each source face"]
    LOOP --> REPRESENT["representation.represent()<br/>Get query embedding"]
    REPRESENT --> COLLECT["Collect into<br/>target_embeddings_np (M, D)"]
    
    COLLECT --> COMPUTE["verification.find_distance()<br/>Vectorized computation<br/>Returns (M, N) matrix"]
    
    COMPUTE --> MASK["Apply valid_mask<br/>Set invalid to inf"]
    MASK --> THRESHOLD["Filter by threshold"]
    THRESHOLD --> SORT["Sort by distance"]
    SORT --> LIMIT["Apply k limit if specified"]
    LIMIT --> FORMAT["Format as List[List[Dict]]"]
```

This approach computes all pairwise distances in a single vectorized operation, significantly improving performance for large datasets [deepface/modules/recognition.py:518-694]().

**Sources:** [deepface/modules/recognition.py:518-694](), [deepface/modules/verification.py:296-475]()

## Ignored Files and Build Artifacts

The `.gitignore` configuration excludes several categories of files from version control:

### Python Build Artifacts
- `**/__pycache__`, `*.pyc` - Compiled Python bytecode
- `build/`, `dist/` - Package distribution directories
- `deepface.egg-info/` - Package metadata
- `.mypy_cache/` - Type checker cache

### Development Files
- `**/.DS_Store` - macOS system files
- `.idea/` - JetBrains IDE configuration
- `venv` - Virtual environment directory
- `Pipfile`, `Pipfile.lock` - Alternative dependency management
- `**/.env` - Environment variables (database credentials)

### Test and Benchmark Data
- `tests/unit/dataset/*.pkl` - Serialized test datasets
- `tests/unit/*.ipynb`, `tests/unit/*.csv` - Jupyter notebooks and CSV data
- `benchmarks/results`, `benchmarks/outputs` - Generated benchmark data
- `benchmarks/dataset`, `benchmarks/lfwe` - Benchmark datasets

### Docker Volumes
- `docker/weaviate_data` - Weaviate vector database data

### Coverage Reports
- `**/.coverage`, `**/.coverage.*` - Code coverage data files

**Sources:** [.gitignore:1-22]()

## Testing Infrastructure

The testing structure supports both unit testing and integration testing with dedicated datasets:

```mermaid
graph TD
    TESTS["tests/"]
    
    TESTS --> UNIT_TESTS["test_*.py files"]
    UNIT_TESTS --> VERSION_TEST["test_version.py"]
    
    TESTS --> TEST_DATA["Test Data"]
    TEST_DATA --> DATASETS["dataset/ (*.pkl files)"]
    TEST_DATA --> NOTEBOOKS["*.ipynb (analysis notebooks)"]
    TEST_DATA --> CSV_DATA["*.csv (structured data)"]
    
    VERSION_TEST --> PACKAGE_INFO["../package_info.json"]
    VERSION_TEST --> DEEPFACE_VERSION["deepface.__version__"]
```

The version test ensures consistency between the package metadata and the Python package version declaration [tests/test_version.py:12-16]().

**Sources:** [.gitignore:10-12](), [tests/test_version.py:1-16]()

## Benchmarking Structure

The benchmarks directory contains performance evaluation infrastructure:

| Directory | Purpose |
|-----------|---------|
| `benchmarks/results` | Performance measurement outputs |
| `benchmarks/outputs` | Generated files from benchmark runs |
| `benchmarks/dataset` | Test images for performance evaluation |
| `benchmarks/lfwe` | Labeled Faces in the Wild Extended dataset |

These directories are excluded from version control to avoid storing large binary files in the repository [.gitignore:16-19]().

**Sources:** [.gitignore:16-19]()

---

# Page: Core API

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

# Page: DeepFace Module Interface

# DeepFace Module Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)

</details>



## Purpose and Scope

This document describes the primary public API of the DeepFace framework as exposed through the `deepface.DeepFace` module. It covers the main functions that users interact with directly, their parameters, return types, and basic usage patterns. 

For information about the internal module architecture and how these functions are implemented, see [Module Architecture](#2.2). For details on specific processing stages like face detection and representation, see [Face Processing Pipeline](#3).

**Sources:** [deepface/DeepFace.py:1-961]()

---

## Module Overview

The `deepface.DeepFace` module serves as the primary entry point for all DeepFace functionality. It provides a clean, high-level API that abstracts the complexity of face detection, recognition, and analysis. The module is located at [deepface/DeepFace.py]() and contains wrapper functions that delegate to specialized internal modules.

The module handles:
- TensorFlow/Keras configuration and version compatibility [deepface/DeepFace.py:8-47]()
- Automatic folder initialization for model weights [deepface/DeepFace.py:51]()
- Singleton pattern for model caching via the `modeling` module
- Unified interface for multiple detection backends and recognition models

**Sources:** [deepface/DeepFace.py:1-52]()

---

## API Function Categories

```mermaid
graph TB
    subgraph "Model Management"
        build_model["build_model()<br/>Build pre-trained models"]
    end
    
    subgraph "Face Processing"
        extract_faces["extract_faces()<br/>Extract faces from images"]
        represent["represent()<br/>Generate embeddings"]
    end
    
    subgraph "Face Recognition"
        verify["verify()<br/>1:1 verification"]
        find["find()<br/>1:N search (file-based)"]
        register["register()<br/>Store in database"]
        search["search()<br/>Query database"]
        build_index["build_index()<br/>Build ANN index"]
    end
    
    subgraph "Analysis & Streaming"
        analyze["analyze()<br/>Demographic analysis"]
        stream["stream()<br/>Real-time processing"]
    end
    
    subgraph "Deprecated"
        detectFace["detectFace()<br/>Legacy detection"]
    end
    
    build_model --> modeling[modeling module]
    extract_faces --> detection[detection module]
    represent --> representation[representation module]
    verify --> verification[verification module]
    find --> recognition[recognition module]
    analyze --> demography[demography module]
    stream --> streaming[streaming module]
    register --> datastore[datastore module]
    search --> datastore
    build_index --> datastore
    detectFace -.deprecated.-> extract_faces
```

**Sources:** [deepface/DeepFace.py:22-32](), [deepface/DeepFace.py:54-961]()

---

## Core Functions

### build_model

Builds and caches pre-trained models for face detection, recognition, or attribute analysis.

**Function Signature:**
```python
def build_model(model_name: str, task: str = "facial_recognition") -> Any
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `model_name` | `str` | Model identifier. See supported models below. | Required |
| `task` | `str` | Task type: `"facial_recognition"`, `"facial_attribute"`, `"face_detector"`, or `"spoofing"` | `"facial_recognition"` |

**Supported Model Names by Task:**

| Task | Model Names |
|------|-------------|
| `facial_recognition` | VGG-Face, Facenet, Facenet512, OpenFace, DeepFace, DeepID, Dlib, ArcFace, SFace, GhostFaceNet, Buffalo_L |
| `facial_attribute` | Age, Gender, Emotion, Race |
| `face_detector` | opencv, mtcnn, ssd, dlib, retinaface, mediapipe, yolov8n, yolov8m, yolov8l, yolov11n, yolov11s, yolov11m, yolov11l, yolov12n, yolov12s, yolov12m, yolov12l, yunet, fastmtcnn, centerface |
| `spoofing` | Fasnet |

**Return Value:**
- Returns the built model object (type varies by model)

**Sources:** [deepface/DeepFace.py:54-72]()

---

### verify

Performs 1:1 face verification to determine if two images represent the same person.

**Function Signature:**
```python
def verify(
    img1_path: Union[str, NDArray[Any], IO[bytes], List[float]],
    img2_path: Union[str, NDArray[Any], IO[bytes], List[float]],
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    distance_metric: str = "cosine",
    enforce_detection: bool = True,
    align: bool = True,
    expand_percentage: int = 0,
    normalization: str = "base",
    silent: bool = False,
    threshold: Optional[float] = None,
    anti_spoofing: bool = False,
) -> Dict[str, Any]
```

**Key Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `img1_path` | `Union[str, NDArray, IO[bytes], List[float]]` | First image (path, numpy array, file object, base64, or embedding) | Required |
| `img2_path` | `Union[str, NDArray, IO[bytes], List[float]]` | Second image (same formats as img1_path) | Required |
| `model_name` | `str` | Face recognition model | `"VGG-Face"` |
| `detector_backend` | `str` | Face detector backend | `"opencv"` |
| `distance_metric` | `str` | Metric: `"cosine"`, `"euclidean"`, `"euclidean_l2"`, `"angular"` | `"cosine"` |
| `threshold` | `Optional[float]` | Custom threshold (uses pre-tuned if None) | `None` |
| `anti_spoofing` | `bool` | Enable anti-spoofing detection | `False` |

**Return Value Structure:**

| Key | Type | Description |
|-----|------|-------------|
| `verified` | `bool` | Whether images represent the same person |
| `distance` | `float` | Distance measure between embeddings |
| `threshold` | `float` | Threshold used for verification |
| `confidence` | `float` | Confidence score (0-100) |
| `model` | `str` | Model name used |
| `distance_metric` | `str` | Distance metric used |
| `facial_areas` | `dict` | Bounding boxes for both images |
| `time` | `float` | Processing time in seconds |

**Sources:** [deepface/DeepFace.py:75-175]()

---

### analyze

Analyzes facial attributes including age, gender, emotion, and race.

**Function Signature:**
```python
def analyze(
    img_path: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    actions: Union[Tuple[str, ...], List[str]] = ("emotion", "age", "gender", "race"),
    enforce_detection: bool = True,
    detector_backend: str = "opencv",
    align: bool = True,
    expand_percentage: int = 0,
    silent: bool = False,
    anti_spoofing: bool = False,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `img_path` | `Union[str, NDArray, IO[bytes], List]` | Image or batch of images | Required |
| `actions` | `Union[Tuple[str, ...], List[str]]` | Attributes to analyze: `"age"`, `"gender"`, `"emotion"`, `"race"` | `("emotion", "age", "gender", "race")` |

**Return Value Structure (per detected face):**

| Key | Type | Description |
|-----|------|-------------|
| `region` | `dict` | Face bounding box: `x`, `y`, `w`, `h` |
| `age` | `float` | Estimated age |
| `face_confidence` | `float` | Face detection confidence |
| `dominant_gender` | `str` | `"Man"` or `"Woman"` |
| `gender` | `dict` | Confidence scores per gender |
| `dominant_emotion` | `str` | One of: sad, angry, surprise, fear, happy, disgust, neutral |
| `emotion` | `dict` | Confidence scores per emotion |
| `dominant_race` | `str` | One of: indian, asian, latino hispanic, black, middle eastern, white |
| `race` | `dict` | Confidence scores per race |

**Sources:** [deepface/DeepFace.py:178-278]()

---

### find

Identifies individuals in a file-based database (1:N recognition with pickle storage).

**Function Signature:**
```python
def find(
    img_path: Union[str, NDArray[Any], IO[bytes]],
    db_path: str,
    model_name: str = "VGG-Face",
    distance_metric: str = "cosine",
    enforce_detection: bool = True,
    detector_backend: str = "opencv",
    align: bool = True,
    similarity_search: bool = False,
    k: Optional[int] = None,
    expand_percentage: int = 0,
    threshold: Optional[float] = None,
    normalization: str = "base",
    silent: bool = False,
    refresh_database: bool = True,
    anti_spoofing: bool = False,
    batched: bool = False,
    credentials: Optional[Union[LightDSA, Dict[str, Any]]] = None,
) -> Union[List[pd.DataFrame], List[List[Dict[str, Any]]]]
```

**Key Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `img_path` | `Union[str, NDArray, IO[bytes]]` | Query image | Required |
| `db_path` | `str` | Path to folder containing database images | Required |
| `similarity_search` | `bool` | If True, find visually similar faces; if False, verify identity | `False` |
| `k` | `Optional[int]` | Number of top matches to return | `None` (all within threshold) |
| `refresh_database` | `bool` | Sync .pkl file with directory changes | `True` |
| `batched` | `bool` | Optimize for large batch processing | `False` |
| `credentials` | `Optional[Union[LightDSA, Dict]]` | DSA credentials for .pkl signature verification | `None` |

**Return Value:**
- If `batched=False`: `List[pd.DataFrame]` - one DataFrame per detected face
- If `batched=True`: `List[List[Dict[str, Any]]]` - list of match dictionaries per face

**DataFrame/Dict Columns:**

| Column | Description |
|--------|-------------|
| `identity` | Path to matching image in database |
| `target_x`, `target_y`, `target_w`, `target_h` | Target face bounding box |
| `source_x`, `source_y`, `source_w`, `source_h` | Source face bounding box |
| `threshold` | Threshold used |
| `distance` | Similarity distance |
| `confidence` | Confidence score (0-100) |

**Sources:** [deepface/DeepFace.py:281-417]()

---

### represent

Generates multi-dimensional embedding vectors for faces.

**Function Signature:**
```python
def represent(
    img_path: Union[str, NDArray[Any], IO[bytes], Sequence[Union[str, NDArray[Any], IO[bytes]]]],
    model_name: str = "VGG-Face",
    enforce_detection: bool = True,
    detector_backend: str = "opencv",
    align: bool = True,
    expand_percentage: int = 0,
    normalization: str = "base",
    anti_spoofing: bool = False,
    max_faces: Optional[int] = None,
    l2_normalize: bool = False,
    minmax_normalize: bool = False,
    return_face: bool = False,
    cryptosystem: Optional[LightPHE] = None,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `img_path` | `Union[str, NDArray, IO[bytes], Sequence]` | Image or batch of images | Required |
| `max_faces` | `Optional[int]` | Limit number of faces to process | `None` |
| `l2_normalize` | `bool` | Apply L2 (unit vector) normalization | `False` |
| `minmax_normalize` | `bool` | Apply min-max normalization to [0, 1] | `False` |
| `return_face` | `bool` | Include detected face images in output | `False` |
| `cryptosystem` | `Optional[LightPHE]` | Homomorphic encryption system for embeddings | `None` |

**Return Value Structure (per detected face):**

| Key | Type | Description |
|-----|------|-------------|
| `embedding` | `List[float]` | Face embedding vector (dimension varies by model) |
| `facial_area` | `dict` | Bounding box: `x`, `y`, `w`, `h` |
| `face_confidence` | `float` | Face detection confidence |
| `encrypted_embedding` | `List[Any]` | Encrypted embedding (only if `cryptosystem` provided) |

**Sources:** [deepface/DeepFace.py:420-520]()

---

### stream

Performs real-time face recognition and analysis on video streams.

**Function Signature:**
```python
def stream(
    db_path: str = "",
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    distance_metric: str = "cosine",
    enable_face_analysis: bool = True,
    source: Any = 0,
    time_threshold: int = 5,
    frame_threshold: int = 5,
    anti_spoofing: bool = False,
    output_path: Optional[str] = None,
    debug: bool = False,
) -> None
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `db_path` | `str` | Path to database folder for recognition | `""` (no recognition) |
| `source` | `Any` | Video source (0 for default camera, or video file path) | `0` |
| `time_threshold` | `int` | Seconds between face re-recognition | `5` |
| `frame_threshold` | `int` | Frames between face re-recognition | `5` |
| `enable_face_analysis` | `bool` | Enable demographic analysis | `True` |
| `output_path` | `Optional[str]` | Path to save output video | `None` |
| `debug` | `bool` | Save frame outcomes for debugging | `False` |

**Return Value:** None (displays video window and processes stream)

**Sources:** [deepface/DeepFace.py:523-588]()

---

### extract_faces

Extracts and optionally aligns faces from images.

**Function Signature:**
```python
def extract_faces(
    img_path: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
    expand_percentage: int = 0,
    grayscale: bool = False,
    color_face: str = "rgb",
    normalize_face: bool = True,
    anti_spoofing: bool = False,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `color_face` | `str` | Output color space: `"rgb"`, `"bgr"`, or `"gray"` | `"rgb"` |
| `normalize_face` | `bool` | Normalize pixel values (divide by 255) | `True` |
| `grayscale` | `bool` | Deprecated - use `color_face` instead | `False` |

**Return Value Structure (per detected face):**

| Key | Type | Description |
|-----|------|-------------|
| `face` | `np.ndarray` | Extracted face image |
| `facial_area` | `dict` | Bounding box and eye positions |
| `confidence` | `float` | Detection confidence |
| `is_real` | `bool` | Anti-spoofing result (if enabled) |
| `antispoof_score` | `float` | Anti-spoofing score (if enabled) |

**Sources:** [deepface/DeepFace.py:591-662]()

---

### register

Registers face embeddings to a database for recognition.

**Function Signature:**
```python
def register(
    img: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    img_name: Optional[str] = None,
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
    l2_normalize: bool = False,
    expand_percentage: int = 0,
    normalization: str = "base",
    anti_spoofing: bool = False,
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    connection: Any = None,
) -> Dict[str, Any]
```

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `img` | `Union[str, NDArray, IO[bytes], List]` | Image(s) to register | Required |
| `img_name` | `Optional[str]` | Name to store (extracted from path if not provided) | `None` |
| `database_type` | `str` | Database type: `"postgres"`, `"mongo"`, `"weaviate"`, `"neo4j"`, `"pgvector"`, `"pinecone"` | `"postgres"` |
| `connection_details` | `Optional[Union[Dict, str]]` | Database connection details | `None` |
| `connection` | `Any` | Existing database connection object | `None` |

**Environment Variables (alternative to connection parameters):**
- `DEEPFACE_POSTGRES_URI`
- `DEEPFACE_MONGO_URI`
- `DEEPFACE_WEAVIATE_URI`
- `DEEPFACE_NEO4J_URI`
- `DEEPFACE_PINECONE_API_KEY`

**Return Value:**

| Key | Type | Description |
|-----|------|-------------|
| `inserted` | `int` | Number of embeddings successfully registered |

**Sources:** [deepface/DeepFace.py:724-794]()

---

### search

Searches for matching identities in a database (stateless 1:N recognition).

**Function Signature:**
```python
def search(
    img: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    distance_metric: str = "cosine",
    enforce_detection: bool = True,
    align: bool = True,
    l2_normalize: bool = False,
    expand_percentage: int = 0,
    normalization: str = "base",
    anti_spoofing: bool = False,
    similarity_search: bool = False,
    k: Optional[int] = None,
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    connection: Any = None,
    search_method: str = "exact",
) -> List[pd.DataFrame]
```

**Key Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `search_method` | `str` | `"exact"` or `"ann"` (requires `build_index` first) | `"exact"` |
| `k` | `Optional[int]` | Number of top matches to return | `None` (all within threshold) |

**Return Value (DataFrame columns):**

| Column | Description |
|--------|-------------|
| `id` | Database record ID |
| `img_name` | Image filename |
| `model_name` | Recognition model used |
| `aligned` | Whether alignment was performed |
| `l2_normalized` | Whether L2 normalization was applied |
| `search_method` | `"exact"` or `"ann"` |
| `confidence` | Confidence score (0-100) |
| `target_x`, `target_y`, `target_w`, `target_h` | Target face bounding box |
| `threshold` | Verification threshold |
| `distance_metric` | Distance metric used |
| `distance` | Similarity distance |

**Sources:** [deepface/DeepFace.py:797-902]()

---

### build_index

Builds an ANN (Approximate Nearest Neighbor) index for faster database searches.

**Function Signature:**
```python
def build_index(
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    align: bool = True,
    l2_normalize: bool = False,
    database_type: str = "postgres",
    connection: Any = None,
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    max_neighbors_per_node: int = 32,
) -> None
```

**Usage Notes:**
- Use after registering all identities to the database
- Function is resumable - run again when new identities are added
- **Not needed** for vector databases (`"weaviate"`, `"neo4j"`, `"pgvector"`, `"pinecone"`) as they handle indexing internally
- Only useful for `"postgres"` and `"mongo"` which use external faiss indexing

**Parameters:**

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `max_neighbors_per_node` | `int` | HNSW index parameter | `32` |

**Sources:** [deepface/DeepFace.py:905-960]()

---

## Function Call Flow

```mermaid
graph TB
    User["User Code"]
    
    User --> verify["verify()"]
    User --> find["find()"]
    User --> represent["represent()"]
    User --> analyze["analyze()"]
    User --> extract_faces["extract_faces()"]
    User --> stream["stream()"]
    User --> register["register()"]
    User --> search["search()"]
    User --> build_index["build_index()"]
    
    verify --> verification_verify["verification.verify()"]
    find --> recognition_find["recognition.find()"]
    represent --> representation_represent["representation.represent()"]
    analyze --> demography_analyze["demography.analyze()"]
    extract_faces --> detection_extract_faces["detection.extract_faces()"]
    stream --> streaming_analysis["streaming.analysis()"]
    register --> datastore_register["datastore.register()"]
    search --> datastore_search["datastore.search()"]
    build_index --> datastore_build_index["datastore.build_index()"]
    
    verification_verify --> representation_represent
    recognition_find --> representation_represent
    datastore_search --> representation_represent
    
    verification_verify --> detection_extract_faces
    recognition_find --> detection_extract_faces
    demography_analyze --> detection_extract_faces
    streaming_analysis --> detection_extract_faces
    datastore_register --> representation_represent
    
    representation_represent --> detection_extract_faces
```

**Sources:** [deepface/DeepFace.py:22-32](), [deepface/DeepFace.py:162-175](), [deepface/DeepFace.py:269-278](), [deepface/DeepFace.py:399-417](), [deepface/DeepFace.py:506-520](), [deepface/DeepFace.py:576-588](), [deepface/DeepFace.py:652-662](), [deepface/DeepFace.py:780-794](), [deepface/DeepFace.py:885-902](), [deepface/DeepFace.py:951-960]()

---

## Input Format Flexibility

All image-processing functions accept multiple input formats for images:

```mermaid
graph LR
    subgraph "Input Formats"
        path["String<br/>File path"]
        numpy["NDArray<br/>BGR numpy array"]
        file_obj["IO[bytes]<br/>File object"]
        base64["String<br/>Base64 encoded"]
        embedding["List[float]<br/>Pre-calculated embedding"]
        batch["List<br/>Batch of images"]
    end
    
    subgraph "Functions Accepting Inputs"
        verify_func["verify()"]
        find_func["find()"]
        represent_func["represent()"]
        analyze_func["analyze()"]
        extract_func["extract_faces()"]
        register_func["register()"]
        search_func["search()"]
    end
    
    path --> verify_func
    numpy --> verify_func
    file_obj --> verify_func
    base64 --> verify_func
    embedding --> verify_func
    
    path --> find_func
    numpy --> find_func
    file_obj --> find_func
    base64 --> find_func
    
    path --> represent_func
    numpy --> represent_func
    file_obj --> represent_func
    base64 --> represent_func
    batch --> represent_func
    
    path --> analyze_func
    numpy --> analyze_func
    file_obj --> analyze_func
    batch --> analyze_func
    
    path --> extract_func
    numpy --> extract_func
    file_obj --> extract_func
    batch --> extract_func
    
    path --> register_func
    numpy --> register_func
    file_obj --> register_func
    batch --> register_func
    
    path --> search_func
    numpy --> search_func
    file_obj --> search_func
    batch --> search_func
```

**Sources:** [deepface/DeepFace.py:76-77](), [deepface/DeepFace.py:179](), [deepface/DeepFace.py:282](), [deepface/DeepFace.py:421](), [deepface/DeepFace.py:592](), [deepface/DeepFace.py:725](), [deepface/DeepFace.py:798]()

---

## Common Parameters Across Functions

Many functions share common parameters with consistent behavior:

| Parameter | Functions | Description |
|-----------|-----------|-------------|
| `detector_backend` | All face-processing functions | Face detector: opencv, mtcnn, retinaface, ssd, dlib, mediapipe, yolo variants, yunet, centerface |
| `model_name` | verify, find, represent, register, search, stream, build_index | Face recognition model |
| `enforce_detection` | verify, find, represent, analyze, extract_faces, register, search | If True, raise exception when no face detected |
| `align` | verify, find, represent, analyze, extract_faces, register, search, build_index | Enable face alignment based on eye positions |
| `expand_percentage` | verify, find, represent, analyze, extract_faces, register, search | Expand detected face area by percentage |
| `normalization` | verify, find, represent, register, search | Preprocessing normalization: base, raw, Facenet, Facenet2018, VGGFace, VGGFace2, ArcFace |
| `anti_spoofing` | verify, find, represent, analyze, extract_faces, stream, register, search | Enable anti-spoofing detection |
| `silent` | verify, find, analyze | Suppress log messages |
| `distance_metric` | verify, find, search, stream | Similarity metric: cosine, euclidean, euclidean_l2, angular |
| `l2_normalize` | represent, register, search, build_index | Apply L2 normalization to embeddings |

**Sources:** [deepface/DeepFace.py:75-960]()

---

## Deprecated Functions

### detectFace

This function is deprecated as of the current version. Use `extract_faces()` instead.

**Function Signature:**
```python
def detectFace(
    img_path: Union[str, NDArray[Any], IO[bytes]],
    target_size: Tuple[int, int] = (224, 224),
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
) -> Union[NDArray[Any], None]
```

The function emits a deprecation warning and internally calls `extract_faces()`, then resizes the first detected face to `target_size`.

**Sources:** [deepface/DeepFace.py:677-721]()

---

## CLI Interface

The `cli()` function provides command-line interface access to DeepFace functions using the `fire` framework:

```python
def cli() -> None:
    """
    command line interface function will be offered in this block
    """
    import fire
    fire.Fire()
```

This allows users to call DeepFace functions from the command line:

```bash
deepface verify --img1_path path/to/img1.jpg --img2_path path/to/img2.jpg
```

**Sources:** [deepface/DeepFace.py:665-671]()

---

## Return Type Patterns

The API follows consistent patterns for return types:

```mermaid
graph TB
    subgraph "Single Operation Returns"
        verify_ret["verify()<br/>Dict[str, Any]<br/>Single verification result"]
        build_model_ret["build_model()<br/>Any<br/>Model object"]
        register_ret["register()<br/>Dict[str, Any]<br/>Registration summary"]
        stream_ret["stream()<br/>None<br/>Displays window"]
        build_index_ret["build_index()<br/>None<br/>Builds index"]
    end
    
    subgraph "Multi-Face/Multi-Image Returns"
        represent_ret["represent()<br/>List[Dict] or List[List[Dict]]<br/>Embeddings per face"]
        analyze_ret["analyze()<br/>List[Dict] or List[List[Dict]]<br/>Attributes per face"]
        extract_ret["extract_faces()<br/>List[Dict] or List[List[Dict]]<br/>Faces per image"]
    end
    
    subgraph "Search/Find Returns"
        find_ret["find()<br/>List[DataFrame] or List[List[Dict]]<br/>Matches per source face"]
        search_ret["search()<br/>List[DataFrame]<br/>Matches per source face"]
    end
```

**Key Patterns:**
- Functions that detect multiple faces return `List[Dict]` with one dict per face
- Functions that accept batch input return `List[List[Dict]]` with outer list per image
- Search functions return `List[pd.DataFrame]` with one DataFrame per source face
- `find()` with `batched=True` returns `List[List[Dict]]` for performance optimization

**Sources:** [deepface/DeepFace.py:88](), [deepface/DeepFace.py:187](), [deepface/DeepFace.py:299](), [deepface/DeepFace.py:434](), [deepface/DeepFace.py:601](), [deepface/DeepFace.py:738](), [deepface/DeepFace.py:814]()

---

## Module Dependencies

The DeepFace module imports and delegates to specialized internal modules:

```mermaid
graph LR
    DeepFace["deepface.DeepFace"]
    
    DeepFace --> modeling["modeling"]
    DeepFace --> representation["representation"]
    DeepFace --> verification["verification"]
    DeepFace --> recognition["recognition"]
    DeepFace --> demography["demography"]
    DeepFace --> detection["detection"]
    DeepFace --> streaming["streaming"]
    DeepFace --> preprocessing["preprocessing"]
    DeepFace --> datastore["datastore"]
    
    DeepFace --> package_utils["package_utils"]
    DeepFace --> folder_utils["folder_utils"]
    DeepFace --> Logger["Logger"]
    
    DeepFace --> LightPHE["LightPHE<br/>Homomorphic encryption"]
    DeepFace --> LightDSA["LightDSA<br/>Digital signatures"]
```

**Import Location:** [deepface/DeepFace.py:20-32]()

**Key External Dependencies:**
- `tensorflow`: ML framework [deepface/DeepFace.py:15]()
- `pandas`: DataFrame support [deepface/DeepFace.py:14]()
- `numpy`: Array operations [deepface/DeepFace.py:13]()
- `lightphe`: Homomorphic encryption for embeddings [deepface/DeepFace.py:16]()
- `lightdsa`: Digital signature verification for pickle files [deepface/DeepFace.py:17]()
- `fire`: CLI framework [deepface/DeepFace.py:669]()

**Sources:** [deepface/DeepFace.py:1-33]()

---

# Page: Module Architecture

# Module Architecture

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



## Purpose and Scope

This document explains the internal module structure of DeepFace, focusing on how the core processing modules ([deepface/modules/]()) are organized and interact with each other. It covers the architecture of the detection, representation, verification, recognition, demography, streaming, and modeling modules, as well as the data flow patterns between them.

For information about the public API functions exposed through the `DeepFace` module, see [DeepFace Module Interface](#2.1). For details about specific model implementations, see [Models](#6).

---

## Module Organization

DeepFace implements a modular architecture where the main [DeepFace.py:1-889]() module acts as a facade, delegating work to specialized modules located in [deepface/modules/](). Each module encapsulates a specific aspect of facial analysis functionality.

### Module Import Structure

```mermaid
graph TB
    DeepFace["DeepFace.py<br/>Facade Module"]
    
    subgraph "Core Processing Modules"
        detection["detection module<br/>extract_faces()"]
        representation["representation module<br/>represent()"]
        verification["verification module<br/>verify()"]
        recognition["recognition module<br/>find()"]
        demography["demography module<br/>analyze()"]
        streaming["streaming module<br/>analysis()"]
        preprocessing["preprocessing module<br/>normalize_input()"]
    end
    
    subgraph "Infrastructure Modules"
        modeling["modeling module<br/>build_model()"]
        datastore["datastore module<br/>register()/search()"]
    end
    
    DeepFace --> detection
    DeepFace --> representation
    DeepFace --> verification
    DeepFace --> recognition
    DeepFace --> demography
    DeepFace --> streaming
    DeepFace --> datastore
    
    detection --> modeling
    representation --> modeling
    representation --> detection
    representation --> preprocessing
    verification --> representation
    verification --> detection
    recognition --> representation
    recognition --> detection
    recognition --> verification
    demography --> modeling
    demography --> detection
    demography --> preprocessing
    streaming --> recognition
    streaming --> demography
```

**Sources:** [deepface/DeepFace.py:22-32]()

---

## Core Processing Modules

The system is built around six core processing modules, each handling a distinct aspect of facial analysis. These modules are designed to be composable, with higher-level modules depending on lower-level ones.

### Detection Module

**Location:** [deepface/modules/detection.py:1-596]()

**Primary Function:** `extract_faces()`

The detection module is responsible for locating and extracting faces from input images. It serves as the foundation for all other modules, as most operations require face detection as a preprocessing step.

**Key Functions:**
- `extract_faces()` [detection.py:47-262]() - Main entry point for face extraction
- `detect_faces()` [detection.py:264-342]() - Detects faces using a specified backend
- `align_img_wrt_eyes()` [detection.py:508-540]() - Aligns faces based on eye positions
- `extract_face()` [detection.py:344-454]() - Extracts individual face with alignment

**Architecture:**

```mermaid
graph TB
    input["Input Image<br/>str/ndarray/IO"]
    
    extract["extract_faces()<br/>Main Interface"]
    
    detect["detect_faces()<br/>Backend Selection"]
    
    subgraph "Detector Backends"
        opencv["OpenCV"]
        mtcnn["MTCNN"]
        retinaface["RetinaFace"]
        yolo["YOLO variants"]
        others["mediapipe, ssd, dlib, etc."]
    end
    
    align["align_img_wrt_eyes()<br/>Eye-based Alignment"]
    
    extractface["extract_face()<br/>Crop & Transform"]
    
    output["List[Dict]<br/>face, facial_area, confidence"]
    
    input --> extract
    extract --> detect
    detect --> opencv
    detect --> mtcnn
    detect --> retinaface
    detect --> yolo
    detect --> others
    detect --> extractface
    extractface --> align
    align --> output
```

**Return Structure:**
Each extracted face is returned as a dictionary with:
- `face`: Normalized numpy array of the face image
- `facial_area`: Bounding box coordinates with eye landmarks
- `confidence`: Detection confidence score
- `is_real` / `antispoof_score`: Optional anti-spoofing results

**Sources:** [deepface/modules/detection.py:47-262]()

---

### Representation Module

**Location:** [deepface/modules/representation.py:1-226]()

**Primary Function:** `represent()`

The representation module converts facial images into numerical embedding vectors using deep learning models. These embeddings capture facial features in a high-dimensional space where similar faces are close together.

**Processing Pipeline:**

```mermaid
flowchart LR
    input["Input Image(s)"]
    
    loadmodel["modeling.build_model()<br/>Load Recognition Model"]
    
    detectface["detection.extract_faces()<br/>Detect Faces"]
    
    preprocess["preprocessing.resize_image()<br/>preprocessing.normalize_input()"]
    
    batch["Batch Images<br/>np.concatenate()"]
    
    forward["model.forward()<br/>Generate Embeddings"]
    
    normalize["Optional:<br/>L2 or MinMax<br/>Normalization"]
    
    encrypt["Optional:<br/>Homomorphic<br/>Encryption"]
    
    output["List[Dict]<br/>embedding, facial_area,<br/>face_confidence"]
    
    input --> loadmodel
    loadmodel --> detectface
    detectface --> preprocess
    preprocess --> batch
    batch --> forward
    forward --> normalize
    normalize --> encrypt
    encrypt --> output
```

**Key Features:**
- **Batch Processing:** [representation.py:193-197]() Efficiently processes multiple faces in a single forward pass
- **Multiple Input Types:** Handles file paths, numpy arrays, base64 strings, and file objects
- **Optional Normalization:** L2 normalization for unit vectors or min-max scaling
- **Encryption Support:** Can encrypt embeddings using LightPHE for privacy-preserving applications
- **Face Return:** Optionally returns detected face images along with embeddings

**Sources:** [deepface/modules/representation.py:23-226]()

---

### Verification Module

**Location:** [deepface/modules/verification.py:1-605]()

**Primary Function:** `verify()`

The verification module performs 1:1 face comparison to determine if two images represent the same person. It extracts embeddings for both images and calculates the distance between them.

**Verification Workflow:**

```mermaid
graph TB
    img1["Image 1"]
    img2["Image 2"]
    
    buildmodel["modeling.build_model()<br/>facial_recognition"]
    
    extract1["__extract_faces_and_embeddings()<br/>detection + representation"]
    extract2["__extract_faces_and_embeddings()<br/>detection + representation"]
    
    embeddings1["List of Embeddings<br/>for Image 1"]
    embeddings2["List of Embeddings<br/>for Image 2"]
    
    compare["find_distance()<br/>Calculate All Pairs"]
    
    mindist["Find Minimum Distance<br/>Best Matching Pair"]
    
    threshold["Compare to Threshold<br/>find_threshold()"]
    
    confidence["Calculate Confidence<br/>find_confidence()"]
    
    result["Dict: verified, distance,<br/>threshold, confidence,<br/>facial_areas, time"]
    
    img1 --> extract1
    img2 --> extract2
    buildmodel --> extract1
    buildmodel --> extract2
    extract1 --> embeddings1
    extract2 --> embeddings2
    embeddings1 --> compare
    embeddings2 --> compare
    compare --> mindist
    mindist --> threshold
    threshold --> confidence
    confidence --> result
```

**Distance Metrics:** [verification.py:433-475]()
- `find_cosine_distance()` - Measures angular similarity (1 - dot product)
- `find_euclidean_distance()` - L2 norm of difference
- `find_angular_distance()` - Arccos-based angular distance
- `euclidean_l2` - Euclidean distance on L2-normalized embeddings

**Confidence Scoring:** [verification.py:525-604]()
Uses pre-trained logistic regression models to convert distances into probability-like confidence scores (0-100), where:
- 51-100: Same person classification confidence
- 0-49: Different person classification confidence

**Sources:** [deepface/modules/verification.py:27-240](), [deepface/modules/verification.py:296-475]()

---

### Recognition Module

**Location:** [deepface/modules/recognition.py:1-869]()

**Primary Function:** `find()`

The recognition module performs 1:N face recognition by searching for matching faces in a database. It maintains a persistent pickle-based datastore of pre-computed embeddings.

**Database Structure:**

```mermaid
graph TB
    subgraph "Database Directory"
        images["Image Files<br/>.jpg, .png, etc."]
        pickle["Pickle File<br/>ds_model_[config].pkl"]
        signature["Signature File<br/>.ldsa (optional)"]
    end
    
    subgraph "Pickle Contents"
        repr["List[Dict]<br/>representations"]
        
        item1["identity: path<br/>hash: image_hash<br/>embedding: vector<br/>target_x/y/w/h: bbox"]
        item2["..."]
        
        repr --> item1
        repr --> item2
    end
    
    images -.->|compute embeddings| pickle
    pickle -->|load| repr
    signature -.->|verify integrity| pickle
```

**Search Process:**

```mermaid
flowchart TD
    input["Query Image"]
    
    checkdb["Check/Load Database<br/>__load_representations()"]
    
    sync["Sync Database<br/>Detect new/removed/changed"]
    
    compute["Compute New Embeddings<br/>__find_bulk_embeddings()"]
    
    save["Save to Pickle<br/>__save_representations()"]
    
    extract["Extract Query Faces<br/>detection.extract_faces()"]
    
    embed["Get Query Embeddings<br/>representation.represent()"]
    
    subgraph "Search Options"
        standard["Standard (DataFrame)<br/>Pandas-based filtering"]
        batched["Batched (Dict)<br/>Numpy vectorized operations"]
    end
    
    distances["Calculate Distances<br/>verification.find_distance()"]
    
    filter["Filter by Threshold<br/>or Top-K"]
    
    results["Results:<br/>identity, distance,<br/>confidence, bbox"]
    
    input --> checkdb
    checkdb --> sync
    sync --> compute
    compute --> save
    save --> extract
    extract --> embed
    embed --> standard
    embed --> batched
    standard --> distances
    batched --> distances
    distances --> filter
    filter --> results
```

**Key Features:**

1. **Incremental Database Updates:** [recognition.py:221-273]()
   - Detects new, removed, and modified images
   - Only recomputes changed embeddings
   - Uses file hashing to detect modifications

2. **Two Search Modes:**
   - **Standard Mode** [recognition.py:318-411](): Returns Pandas DataFrames, suitable for small to medium databases
   - **Batched Mode** [recognition.py:518-694](): Uses vectorized numpy operations for large-scale searches

3. **LightDSA Signatures:** [recognition.py:769-816]()
   - Cryptographically signs pickle files to prevent tampering
   - Verifies integrity before loading to prevent arbitrary code execution

**Sources:** [deepface/modules/recognition.py:31-411](), [deepface/modules/recognition.py:697-816]()

---

### Demography Module

**Location:** [deepface/modules/demography.py:1-244]()

**Primary Function:** `analyze()`

The demography module analyzes facial attributes including age, gender, emotion, and race using specialized deep learning models.

**Analysis Architecture:**

```mermaid
graph TB
    input["Input Image(s)"]
    
    actions["actions tuple<br/>age, gender,<br/>emotion, race"]
    
    extract["detection.extract_faces()<br/>Detect All Faces"]
    
    faces["List of Detected Faces"]
    
    resize["preprocessing.resize_image()<br/>224x224"]
    
    subgraph "Attribute Models"
        age["Age Model<br/>101 classes<br/>0-100 years"]
        gender["Gender Model<br/>2 classes<br/>Man/Woman"]
        emotion["Emotion Model<br/>7 classes<br/>emotions"]
        race["Race Model<br/>6 classes<br/>ethnicities"]
    end
    
    iterate["Iterate Each Face<br/>Each Action"]
    
    results["List[Dict]<br/>region, age, gender,<br/>emotion, race,<br/>face_confidence"]
    
    input --> extract
    actions --> iterate
    extract --> faces
    faces --> iterate
    iterate --> resize
    resize --> age
    resize --> gender
    resize --> emotion
    resize --> race
    age --> results
    gender --> results
    emotion --> results
    race --> results
```

**Attribute Model Details:**

| Attribute | Model | Output Classes | Format |
|-----------|-------|----------------|--------|
| Age | VGGFace-based | 101 classes (0-100 years) | Apparent age value |
| Gender | VGGFace-based | 2 classes | Confidence dict: Man, Woman |
| Emotion | Custom CNN | 7 classes | Confidence dict: sad, angry, surprise, fear, happy, disgust, neutral |
| Race | VGGFace-based | 6 classes | Confidence dict: indian, asian, latino hispanic, black, middle eastern, white |

**Processing Pattern:** [demography.py:182-241]()
- Each face is processed independently
- For each face, all requested actions are performed sequentially
- Results include both class predictions and confidence distributions
- Dominant class is determined by argmax

**Sources:** [deepface/modules/demography.py:16-244]()

---

### Streaming Module

**Location:** [deepface/modules/streaming.py:1-697]()

**Primary Function:** `analysis()`

The streaming module provides real-time face recognition and attribute analysis from video streams. It implements a "freeze-frame" mechanism to reduce computational overhead.

**Freeze-Frame Architecture:**

```mermaid
stateDiagram-v2
    [*] --> LiveProcessing
    
    LiveProcessing: Detect faces<br/>Show countdown
    LiveProcessing --> CheckThreshold: faces detected
    
    CheckThreshold: frame_count % frame_threshold == 0?
    CheckThreshold --> LiveProcessing: No
    CheckThreshold --> Frozen: Yes
    
    Frozen: Perform analysis<br/>Display results
    Frozen --> CheckTime: time > time_threshold?
    
    CheckTime --> Frozen: No
    CheckTime --> LiveProcessing: Yes (release)
    
    LiveProcessing --> [*]: User quits
```

**Processing Pipeline:**

```mermaid
flowchart LR
    subgraph "Initialization"
        buildmodels["Build Models<br/>Recognition + Demography"]
        initdb["Initialize DB<br/>Pre-compute embeddings"]
    end
    
    subgraph "Live Processing"
        capture["Capture Frame<br/>cv2.VideoCapture"]
        detect["grab_facial_areas()<br/>Detect faces"]
        highlight["highlight_facial_areas()<br/>Draw rectangles"]
        countdown["countdown_to_freeze()<br/>Show countdown"]
    end
    
    subgraph "Frozen Analysis"
        freeze["Freeze Frame"]
        demographics["perform_demography_analysis()<br/>Age, gender, emotion"]
        recognition["perform_facial_recognition()<br/>Search identity"]
        overlay["Overlay Results<br/>on image"]
        hold["Hold for time_threshold"]
    end
    
    buildmodels --> initdb
    initdb --> capture
    capture --> detect
    detect --> highlight
    highlight --> countdown
    countdown -->|threshold reached| freeze
    freeze --> demographics
    demographics --> recognition
    recognition --> overlay
    overlay --> hold
    hold -->|timeout| capture
```

**Key Components:**

1. **Model Pre-initialization:** [streaming.py:76-85]()
   - Builds recognition and demography models before starting capture
   - Pre-computes database embeddings to avoid first-frame delay

2. **Freeze-Frame Logic:** [streaming.py:145-198]()
   - Only processes frames when faces are consistently detected
   - Reduces computational load by analyzing intermittently
   - Shows countdown in live view before freezing

3. **Identity Search:** [streaming.py:239-332]()
   - Uses `DeepFace.find()` for each detected face
   - Displays identified person's image from database
   - Shows confidence score alongside name

4. **Video Output:** [streaming.py:98-223]()
   - Optional video recording with `cv2.VideoWriter`
   - Real-time display with OpenCV window

**Sources:** [deepface/modules/streaming.py:28-224]()

---

## Model Management Module

**Location:** [deepface/modules/modeling.py:1-131]()

The modeling module implements a factory pattern with singleton caching to manage model instances across the application.

### Factory Pattern Implementation

```mermaid
graph TB
    request["build_model(task, model_name)"]
    
    check{"Model in<br/>cached_models?"}
    
    getcls["Get Model Class<br/>AVAILABLE_MODELS[task][model_name]"]
    
    instantiate["Instantiate Model<br/>ModelClass()"]
    
    cache["Store in<br/>cached_models[task][model_name]"]
    
    return["Return Model Instance"]
    
    request --> check
    check -->|Yes| return
    check -->|No| getcls
    getcls --> instantiate
    instantiate --> cache
    cache --> return
```

### Model Registry Structure

**AVAILABLE_MODELS Dictionary:** [modeling.py:50-95]()

```mermaid
graph LR
    registry["AVAILABLE_MODELS<br/>TypedDict"]
    
    subgraph "Task Categories"
        facialrec["facial_recognition<br/>11 models"]
        facialattr["facial_attribute<br/>4 models"]
        facedet["face_detector<br/>14 models"]
        spoofing["spoofing<br/>1 model"]
    end
    
    subgraph "Recognition Models"
        vgg["VGG-Face<br/>VggFaceClient"]
        facenet["Facenet/512<br/>FaceNet*Client"]
        arcface["ArcFace<br/>ArcFaceClient"]
        buffalo["Buffalo_L<br/>InsightFace"]
        others1["OpenFace, DeepFace,<br/>DeepID, Dlib,<br/>SFace, GhostFaceNet"]
    end
    
    subgraph "Detector Backends"
        opencv["opencv<br/>OpenCvClient"]
        mtcnn["mtcnn<br/>MtCnnClient"]
        yolo["yolov8/11/12<br/>n/s/m/l variants"]
        others2["retinaface, ssd,<br/>mediapipe, dlib,<br/>yunet, centerface"]
    end
    
    subgraph "Attribute Models"
        age["Age<br/>ApparentAgeClient"]
        gender["Gender<br/>GenderClient"]
        emotion["Emotion<br/>EmotionClient"]
        race["Race<br/>RaceClient"]
    end
    
    registry --> facialrec
    registry --> facialattr
    registry --> facedet
    registry --> spoofing
    
    facialrec --> vgg
    facialrec --> facenet
    facialrec --> arcface
    facialrec --> buffalo
    facialrec --> others1
    
    facedet --> opencv
    facedet --> mtcnn
    facedet --> yolo
    facedet --> others2
    
    facialattr --> age
    facialattr --> gender
    facialattr --> emotion
    facialattr --> race
```

### Singleton Caching Mechanism

**Cache Structure:** [modeling.py:115-130]()

The `cached_models` global dictionary maintains loaded model instances:

```python
cached_models = {
    "facial_recognition": {
        "VGG-Face": <VggFaceClient instance>,
        "Facenet": <FaceNet128dClient instance>,
        ...
    },
    "facial_attribute": {
        "Age": <ApparentAgeClient instance>,
        ...
    },
    "face_detector": {
        "opencv": <OpenCvClient instance>,
        ...
    },
    "spoofing": {
        "Fasnet": <Fasnet instance>
    }
}
```

**Benefits:**
- Models are instantiated only once per application lifetime
- Subsequent calls return the cached instance
- Reduces memory usage and initialization overhead
- Thread-safe within Python's GIL constraints

**Sources:** [deepface/modules/modeling.py:98-131]()

---

## Module Dependency Graph

This diagram shows the complete dependency structure between modules, revealing the layered architecture.

```mermaid
graph TB
    subgraph "Layer 4: High-Level Functions"
        streaming["streaming<br/>Real-time analysis"]
        recognition["recognition<br/>1:N search"]
        demography["demography<br/>Attribute analysis"]
    end
    
    subgraph "Layer 3: Core Operations"
        verification["verification<br/>1:1 comparison"]
        representation["representation<br/>Embedding generation"]
    end
    
    subgraph "Layer 2: Preprocessing"
        detection["detection<br/>Face extraction"]
        preprocessing["preprocessing<br/>Normalization"]
    end
    
    subgraph "Layer 1: Infrastructure"
        modeling["modeling<br/>Model factory"]
        imageutils["image_utils<br/>Image loading"]
        weightutils["weight_utils<br/>Weight management"]
    end
    
    streaming --> recognition
    streaming --> demography
    streaming --> detection
    
    recognition --> representation
    recognition --> detection
    recognition --> verification
    
    demography --> detection
    demography --> modeling
    demography --> preprocessing
    
    verification --> representation
    verification --> detection
    
    representation --> detection
    representation --> modeling
    representation --> preprocessing
    
    detection --> modeling
    detection --> imageutils
    
    modeling --> weightutils
```

**Architectural Layers:**

1. **Infrastructure (Layer 1):** Foundational utilities for model management and data loading
2. **Preprocessing (Layer 2):** Face detection and image preprocessing
3. **Core Operations (Layer 3):** Embedding generation and verification
4. **High-Level Functions (Layer 4):** Complex workflows combining multiple operations

**Sources:** [deepface/DeepFace.py:22-32](), [deepface/modules/]()

---

## Data Flow Patterns

### Pattern 1: Single Face Verification

```mermaid
sequenceDiagram
    participant User
    participant DeepFace
    participant verification
    participant detection
    participant representation
    participant modeling
    
    User->>DeepFace: verify(img1, img2)
    DeepFace->>verification: verify()
    verification->>modeling: build_model(facial_recognition)
    modeling-->>verification: model instance
    
    verification->>detection: extract_faces(img1)
    detection->>modeling: build_model(face_detector)
    modeling-->>detection: detector instance
    detection-->>verification: face_objs1
    
    verification->>representation: represent(face1)
    representation-->>verification: embedding1
    
    verification->>detection: extract_faces(img2)
    detection-->>verification: face_objs2
    
    verification->>representation: represent(face2)
    representation-->>verification: embedding2
    
    verification->>verification: find_distance()
    verification->>verification: find_confidence()
    verification-->>DeepFace: result dict
    DeepFace-->>User: verified, distance, confidence
```

### Pattern 2: Database Recognition

```mermaid
sequenceDiagram
    participant User
    participant DeepFace
    participant recognition
    participant detection
    participant representation
    participant filesystem
    
    User->>DeepFace: find(img, db_path)
    DeepFace->>recognition: find()
    
    recognition->>filesystem: Check pickle file exists
    alt Pickle exists
        filesystem-->>recognition: Load representations
    else No pickle
        recognition->>filesystem: Scan image directory
        filesystem-->>recognition: image paths
        recognition->>detection: extract_faces(each image)
        detection-->>recognition: face objects
        recognition->>representation: represent(each face)
        representation-->>recognition: embeddings
        recognition->>filesystem: Save pickle file
    end
    
    recognition->>detection: extract_faces(query_img)
    detection-->>recognition: query_faces
    
    recognition->>representation: represent(query_face)
    representation-->>recognition: query_embedding
    
    recognition->>recognition: Calculate distances to all DB embeddings
    recognition->>recognition: Filter by threshold
    recognition-->>DeepFace: DataFrame results
    DeepFace-->>User: identity matches
```

**Sources:** [deepface/modules/verification.py:27-241](), [deepface/modules/recognition.py:31-411]()

---

## Module Responsibilities Summary

| Module | Primary Responsibility | Key Inputs | Key Outputs | Dependencies |
|--------|----------------------|------------|-------------|--------------|
| **detection** | Locate and extract faces from images | Image path/array, detector backend | List of face dicts with images and regions | modeling, image_utils |
| **representation** | Convert face images to embedding vectors | Face image, model name | List of embedding dicts | detection, modeling, preprocessing |
| **verification** | Compare two faces for identity match | Two image paths, model, distance metric | Verification result dict | representation, detection |
| **recognition** | Search face in database | Query image, database path, model | DataFrame/list of matches | representation, detection, verification |
| **demography** | Analyze facial attributes | Image path, actions list | List of attribute dicts | detection, modeling, preprocessing |
| **streaming** | Real-time video analysis | Video source, database path | None (displays output) | recognition, demography, detection |
| **modeling** | Build and cache model instances | Task type, model name | Model instance | weight_utils |

**Sources:** [deepface/modules/]()

---

## Design Patterns and Principles

### Facade Pattern
**Location:** [deepface/DeepFace.py:54-889]()

The `DeepFace` module provides a simplified interface to the complex module ecosystem. Each public function is a thin wrapper that delegates to the appropriate module:

```python
# Public API (Facade)
def verify(...) -> Dict[str, Any]:
    return verification.verify(...)

def find(...) -> List[pd.DataFrame]:
    return recognition.find(...)

def represent(...) -> List[Dict[str, Any]]:
    return representation.represent(...)
```

### Separation of Concerns

Each module has a single, well-defined responsibility:
- **detection**: Face localization only
- **representation**: Embedding generation only
- **verification**: Distance calculation and comparison only
- **recognition**: Database search and management only

This separation enables:
- Independent testing of each module
- Easy replacement of implementations
- Clear understanding of data flow
- Reusability across different use cases

### Dependency Injection

The `detector_backend` and `model_name` parameters act as dependency injection mechanisms, allowing runtime selection of implementations without changing client code.

**Sources:** [deepface/DeepFace.py:75-176](), [deepface/modules/modeling.py:98-131]()

---

# Page: Face Processing Pipeline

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

# Page: Face Detection

# Face Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepface/models/Detector.py](deepface/models/Detector.py)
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

Face detection is the first critical step in the DeepFace processing pipeline. This module locates and extracts facial regions from input images, providing bounding box coordinates and facial landmarks (eye positions, nose, mouth) for downstream tasks. The detection module supports multiple detector backends, each with different accuracy-speed tradeoffs, and includes optional face alignment and anti-spoofing capabilities.

For information about face alignment and extraction after detection, see [Face Extraction & Alignment](#3.2). For facial embeddings generated from detected faces, see [Face Representation](#3.3).

---

## Detection Module Architecture

The detection system consists of three layers: a unified public API in the `detection` module, an abstract `Detector` interface, and multiple concrete detector implementations.

### Core Components

**Detection Module** [`deepface/modules/detection.py:1-601`]()

The `detection` module provides the primary interface for face detection through the `extract_faces` function. This function orchestrates the complete detection workflow: image loading, face detection via selected backend, alignment, and post-processing.

**Detector Interface** [`deepface/models/Detector.py:13-31`]()

All detector backends implement the abstract `Detector` class, which defines a single method:
- `detect_faces(img: NDArray) -> List[FacialAreaRegion]`

This ensures consistency across all detector implementations.

**FacialAreaRegion Data Structure** [`deepface/models/Detector.py:34-61`]()

Detection results are returned as `FacialAreaRegion` objects containing:
- `x`, `y`, `w`, `h`: bounding box coordinates
- `left_eye`, `right_eye`: eye landmark coordinates (with respect to the person, not observer)
- `confidence`: detection confidence score
- `nose`, `mouth_left`, `mouth_right`: optional facial landmarks (only from RetinaFace)

### Detection Pipeline Flow

```mermaid
flowchart TD
    Input["Input Image<br/>str | ndarray | IO[bytes]"] --> LoadImage["image_utils.load_image()<br/>Convert to BGR numpy array"]
    
    LoadImage --> CheckBackend{"detector_backend<br/>== 'skip'?"}
    
    CheckBackend -->|Yes| SkipDetection["Create base region<br/>FacialAreaRegion(x=0, y=0,<br/>w=width, h=height)"]
    CheckBackend -->|No| BuildDetector["modeling.build_model<br/>(task='face_detector',<br/>model_name=detector_backend)"]
    
    BuildDetector --> AddBorder["Add black border<br/>if align=True<br/>cv2.copyMakeBorder()"]
    
    AddBorder --> DetectFaces["detector.detect_faces(img)<br/>Returns List[FacialAreaRegion]"]
    
    DetectFaces --> CheckMaxFaces{"max_faces<br/>specified?"}
    CheckMaxFaces -->|Yes| SelectLargest["Select largest faces<br/>using heapq.nlargest"]
    CheckMaxFaces -->|No| AllFaces["Use all detected faces"]
    
    SelectLargest --> ProcessLoop["For each FacialAreaRegion"]
    AllFaces --> ProcessLoop
    SkipDetection --> ProcessLoop
    
    ProcessLoop --> ExtractFace["extract_face()<br/>Extract facial area from image"]
    
    ExtractFace --> CheckAlign{"align=True?"}
    
    CheckAlign -->|Yes| FindEyes["Find eye positions<br/>Use OpenCV if not provided"]
    CheckAlign -->|No| NoAlign["Use unaligned face"]
    
    FindEyes --> AlignFace["align_img_wrt_eyes()<br/>Rotate image based on eye angle"]
    
    AlignFace --> ProjectArea["project_facial_area()<br/>Update bounding box<br/>after rotation"]
    
    ProjectArea --> ColorConvert["Convert color space<br/>based on color_face param"]
    NoAlign --> ColorConvert
    
    ColorConvert --> Normalize{"normalize_face?"}
    Normalize -->|Yes| DivideBy255["Divide by 255"]
    Normalize -->|No| KeepScale["Keep original scale"]
    
    DivideBy255 --> CheckAntiSpoof{"anti_spoofing?"}
    KeepScale --> CheckAntiSpoof
    
    CheckAntiSpoof -->|Yes| RunFasnet["modeling.build_model<br/>(task='spoofing',<br/>model_name='Fasnet')"]
    CheckAntiSpoof -->|No| BuildResult["Build result dict"]
    
    RunFasnet --> FasnetAnalyze["antispoof_model.analyze()<br/>Returns is_real, score"]
    
    FasnetAnalyze --> BuildResultWithSpoof["Build result dict<br/>with is_real, antispoof_score"]
    
    BuildResultWithSpoof --> AppendResult["Append to resp_objs"]
    BuildResult --> AppendResult
    
    AppendResult --> CheckMore{"More faces<br/>to process?"}
    CheckMore -->|Yes| ProcessLoop
    CheckMore -->|No| ReturnResults["Return List[Dict[str, Any]]<br/>Each dict contains:<br/>- face: ndarray<br/>- facial_area: dict<br/>- confidence: float<br/>- is_real: bool (optional)<br/>- antispoof_score: float (optional)"]
```

**Sources:** [`deepface/modules/detection.py:47-262`](), [`deepface/modules/detection.py:264-341`](), [`deepface/modules/detection.py:344-453`]()

---

## Public API Functions

### extract_faces

The primary public interface for face detection.

**Function Signature:** [`deepface/modules/detection.py:47-58`]()

```python
def extract_faces(
    img_path: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
    expand_percentage: int = 0,
    grayscale: bool = False,
    color_face: str = "rgb",
    normalize_face: bool = True,
    anti_spoofing: bool = False,
    max_faces: Optional[int] = None,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]
```

**Key Parameters:**
- `detector_backend`: Selects the detection algorithm (see Detector Backends section)
- `enforce_detection`: Raises `FaceNotDetected` exception if no face found
- `align`: Enables face alignment based on eye positions
- `expand_percentage`: Expands detected facial area by percentage
- `anti_spoofing`: Enables spoof detection using Fasnet model
- `max_faces`: Limits number of faces returned (largest faces prioritized)

**Return Value:** [`deepface/modules/detection.py:91-108`]()

Returns a list of dictionaries, each containing:
- `face`: Detected face as numpy array
- `facial_area`: Dictionary with keys `x`, `y`, `w`, `h`, `left_eye`, `right_eye`
- `confidence`: Detection confidence score
- `is_real`: Anti-spoofing result (if `anti_spoofing=True`)
- `antispoof_score`: Anti-spoofing confidence (if `anti_spoofing=True`)

**Sources:** [`deepface/modules/detection.py:47-262`]()

### detect_faces

Internal function that performs actual face detection using a detector backend.

**Function Signature:** [`deepface/modules/detection.py:264-270`]()

```python
def detect_faces(
    detector_backend: str,
    img: NDArray[Any],
    align: bool = True,
    expand_percentage: int = 0,
    max_faces: Optional[int] = None,
) -> List[DetectedFace]
```

This function:
1. Builds the detector model using `modeling.build_model` [`deepface/modules/detection.py:295-297`]()
2. Adds borders to prevent alignment issues [`deepface/modules/detection.py:311-320`]()
3. Calls detector's `detect_faces` method [`deepface/modules/detection.py:323`]()
4. Filters to top N faces if `max_faces` specified [`deepface/modules/detection.py:325-328`]()
5. Extracts and aligns each face [`deepface/modules/detection.py:330-341`]()

**Sources:** [`deepface/modules/detection.py:264-341`]()

---

## Detector Backends

DeepFace supports 14 different face detector backends, each with different characteristics.

### Available Detectors

| Detector Backend | Class Name | Model Type | Key Characteristics |
|-----------------|------------|------------|---------------------|
| `opencv` | `OpenCvClient` | Haar Cascades | Fast, low accuracy, no landmarks |
| `ssd` | `SsdClient` | Caffe CNN | Balanced speed/accuracy |
| `mtcnn` | `MtCnnClient` | Multi-stage CNN | Accurate, returns landmarks |
| `retinaface` | `RetinaFaceClient` | Single-stage | Most accurate, returns 5 landmarks |
| `mediapipe` | `MediaPipeClient` | Google's solution | Fast, optimized for mobile |
| `dlib` | `DlibClient` | HOG/CNN | Traditional ML approach |
| `yolov8n/m/l` | `YoloDetectorClientV8*` | YOLO variants | Different speed/accuracy tradeoffs |
| `yolov11n/s/m/l` | `YoloDetectorClientV11*` | YOLO v11 | Improved accuracy |
| `yolov12n/s/m/l` | `YoloDetectorClientV12*` | YOLO v12 | Latest YOLO version |
| `yunet` | `YuNetClient` | OpenCV DNN | Fast, efficient |
| `centerface` | `CenterFaceClient` | Anchor-free | Good balance |
| `fastmtcnn` | `FastMtCnnClient` | Optimized MTCNN | Faster variant |

**Sources:** [`deepface/modules/modeling.py:73-94`](), [`deepface/modules/recognition.py:70-73`](), [`deepface/modules/verification.py:60-63`]()

### Detector Model Loading

```mermaid
flowchart LR
    ExtractFaces["extract_faces()"] --> CheckBackend{"detector_backend<br/>== 'skip'?"}
    
    CheckBackend -->|No| CallBuildModel["modeling.build_model()<br/>task='face_detector'"]
    
    CallBuildModel --> CheckCache{"Model in<br/>cached_models?"}
    
    CheckCache -->|Yes| ReturnCached["Return cached instance"]
    CheckCache -->|No| GetModelClass["AVAILABLE_MODELS<br/>['face_detector']<br/>[model_name]"]
    
    GetModelClass --> InstantiateModel["model_class()"]
    
    InstantiateModel --> BuildModel["detector.build_model()"]
    
    BuildModel --> DownloadWeights["weight_utils<br/>.download_weights_if_necessary()"]
    
    DownloadWeights --> LoadWeights["Load weights<br/>e.g., cv2.dnn.readNetFromCaffe()"]
    
    LoadWeights --> CacheModel["cached_models<br/>['face_detector']<br/>[model_name] = instance"]
    
    CacheModel --> ReturnModel["Return detector instance"]
    ReturnCached --> UsageDetect["detector.detect_faces(img)"]
    ReturnModel --> UsageDetect
```

**Sources:** [`deepface/modules/detection.py:150-156`](), [`deepface/modules/modeling.py:98-131`](), [`deepface/models/face_detection/Ssd.py:27-55`]()

### Detector Backend Selection

The detector backend is specified in all major DeepFace functions:
- `DeepFace.extract_faces(detector_backend="opencv")`
- `DeepFace.represent(detector_backend="retinaface")`
- `DeepFace.verify(detector_backend="mtcnn")`
- `DeepFace.find(detector_backend="ssd")`

The `skip` backend bypasses face detection entirely, treating the entire image as a face. This is useful when images are pre-cropped to facial regions.

**Sources:** [`deepface/modules/detection.py:147-156`](), [`deepface/modules/representation.py:121-136`]()

---

## Face Alignment

Face alignment normalizes face orientation based on eye positions, improving recognition accuracy.

### Alignment Process

```mermaid
flowchart TD
    DetectedFace["Detected face with<br/>left_eye, right_eye coords"] --> CheckEyes{"Eyes detected<br/>by backend?"}
    
    CheckEyes -->|No| UseOpenCV["OpenCv.find_eyes()<br/>Detect eyes in facial region"]
    CheckEyes -->|Yes| HaveEyes["Use detected eyes"]
    
    UseOpenCV --> UpdateCoords["Update left_eye, right_eye<br/>in absolute coordinates"]
    
    UpdateCoords --> ExtractSub["extract_sub_image()<br/>Extract expanded region<br/>around face"]
    HaveEyes --> ExtractSub
    
    ExtractSub --> CalculateAngle["Calculate rotation angle<br/>angle = atan2(dy, dx)<br/>between eyes"]
    
    CalculateAngle --> RotateImage["cv2.warpAffine()<br/>Rotate around center"]
    
    RotateImage --> ProjectBox["project_facial_area()<br/>Update bounding box<br/>after rotation"]
    
    ProjectBox --> ExtractAligned["Extract aligned face<br/>from rotated image"]
    
    ExtractAligned --> RemoveBorder["Subtract border offsets<br/>from coordinates"]
    
    RemoveBorder --> AlignedFace["Aligned DetectedFace"]
```

**Sources:** [`deepface/modules/detection.py:396-437`](), [`deepface/modules/detection.py:508-539`](), [`deepface/modules/detection.py:542-600`]()

### Key Alignment Functions

**align_img_wrt_eyes** [`deepface/modules/detection.py:508-539`]()

Rotates an image to align eyes horizontally:
```python
def align_img_wrt_eyes(
    img: NDArray[Any],
    left_eye: Optional[Union[List[float], Tuple[float, float]]],
    right_eye: Optional[Union[List[float], Tuple[float, float]]],
) -> Tuple[NDArray[Any], float]
```

Calculates angle as: `angle = arctan2(left_eye[1] - right_eye[1], left_eye[0] - right_eye[0])`

Returns rotated image and rotation angle.

**project_facial_area** [`deepface/modules/detection.py:542-600`]()

Updates bounding box coordinates after rotation:
```python
def project_facial_area(
    facial_area: Tuple[int, int, int, int],
    angle: float,
    size: Tuple[int, int]
) -> Tuple[int, int, int, int]
```

Translates box to center, applies rotation matrix, translates back.

**Sources:** [`deepface/modules/detection.py:508-600`]()

### Eye Position Handling

When a detector backend doesn't provide eye positions (e.g., SSD, YOLO), the code falls back to OpenCV's eye detection [`deepface/modules/detection.py:379-393`]():

```python
if detector_backend != "opencv" and (left_eye is None or right_eye is None):
    default_detector: OpenCv.OpenCvClient = modeling.build_model(
        task="face_detector", model_name="opencv"
    )
    left_eye_new, right_eye_new = default_detector.find_eyes(detected_face)
```

**Sources:** [`deepface/modules/detection.py:379-393`]()

---

## Anti-Spoofing

Anti-spoofing detects presentation attacks (photos, videos, masks) using the Fasnet model.

### Anti-Spoofing Flow

When `anti_spoofing=True` is passed to `extract_faces`:

1. Face is detected normally [`deepface/modules/detection.py:150-156`]()
2. Fasnet model is loaded [`deepface/modules/detection.py:248`]()
3. Model analyzes facial region [`deepface/modules/detection.py:249`]()
4. Results added to response object [`deepface/modules/detection.py:250-251`]()

**Implementation:** [`deepface/modules/detection.py:247-251`]()

```python
if anti_spoofing is True:
    antispoof_model = modeling.build_model(task="spoofing", model_name="Fasnet")
    is_real, antispoof_score = antispoof_model.analyze(img=img, facial_area=(x, y, w, h))
    resp_obj["is_real"] = is_real
    resp_obj["antispoof_score"] = antispoof_score
```

The `is_real` boolean indicates whether the face is genuine (True) or spoofed (False). The `antispoof_score` provides a confidence measure.

Downstream modules check anti-spoofing results and raise `SpoofDetected` exception if a spoof is detected [`deepface/modules/verification.py:277-278`](), [`deepface/modules/recognition.py:326-327`]().

**Sources:** [`deepface/modules/detection.py:247-251`](), [`deepface/modules/verification.py:277-278`](), [`deepface/modules/recognition.py:326-327`]()

---

## Detection Results and Post-Processing

### expand_percentage Parameter

The `expand_percentage` parameter grows the detected facial region [`deepface/modules/detection.py:364-373`]():

```python
if expand_percentage > 0:
    expanded_w = w + int(w * expand_percentage / 100)
    expanded_h = h + int(h * expand_percentage / 100)
    x = max(0, x - int((expanded_w - w) / 2))
    y = max(0, y - int((expanded_h - h) / 2))
    w = min(img.shape[1] - x, expanded_w)
    h = min(img.shape[0] - y, expanded_h)
```

This is useful for capturing additional context around the face for recognition models.

**Sources:** [`deepface/modules/detection.py:364-373`]()

### Facial Landmark Validation

The code validates that landmarks are within image bounds [`deepface/modules/detection.py:24-44`]():

```python
def is_valid_landmark(
    coord: Optional[Union[Tuple[int, int], Tuple[float, float], List[Union[float, int]]]],
    width: int,
    height: int,
) -> bool
```

Invalid landmarks are set to `None` before returning results [`deepface/modules/detection.py:220-222`]():

```python
for key, value in landmarks.items():
    if not is_valid_landmark(value, width, height):
        landmarks[key] = None
```

**Sources:** [`deepface/modules/detection.py:24-44`](), [`deepface/modules/detection.py:220-222`]()

### Color Space Conversion

Detected faces can be returned in different color spaces via the `color_face` parameter [`deepface/modules/detection.py:186-195`]():

- `"rgb"`: Convert BGR to RGB (default)
- `"bgr"`: Keep original OpenCV BGR format
- `"gray"`: Convert to grayscale

**Sources:** [`deepface/modules/detection.py:186-195`]()

---

## Integration with Other Modules

### Usage in Verification

The verification module uses face detection to extract faces from both input images before computing embeddings [`deepface/modules/verification.py:262-273`]():

```python
img_objs: List[Dict[str, Any]] = cast(
    List[Dict[str, Any]],
    detection.extract_faces(
        img_path=img_path,
        detector_backend=detector_backend,
        grayscale=False,
        enforce_detection=enforce_detection,
        align=align,
        expand_percentage=expand_percentage,
        anti_spoofing=anti_spoofing,
    ),
)
```

**Sources:** [`deepface/modules/verification.py:262-273`]()

### Usage in Recognition

The recognition (find) module extracts faces from query images and database images [`deepface/modules/recognition.py:287-298`](), [`deepface/modules/recognition.py:460-471`]():

```python
source_objs: List[Dict[str, Any]] = cast(
    List[Dict[str, Any]],
    detection.extract_faces(
        img_path=img_path,
        detector_backend=detector_backend,
        grayscale=False,
        enforce_detection=enforce_detection,
        align=align,
        expand_percentage=expand_percentage,
        anti_spoofing=anti_spoofing,
    ),
)
```

**Sources:** [`deepface/modules/recognition.py:287-298`](), [`deepface/modules/recognition.py:460-471`]()

### Usage in Demography

The demography analysis module detects faces before analyzing attributes [`deepface/modules/demography.py:151-162`]():

```python
img_objs: List[Dict[str, Any]] = cast(
    List[Dict[str, Any]],
    detection.extract_faces(
        img_path=img_path,
        detector_backend=detector_backend,
        enforce_detection=enforce_detection,
        grayscale=False,
        align=align,
        expand_percentage=expand_percentage,
        anti_spoofing=anti_spoofing,
    ),
)
```

**Sources:** [`deepface/modules/demography.py:151-162`]()

### Usage in Streaming

The streaming module uses detection for real-time face recognition [`deepface/modules/streaming.py:128-130`](), [`deepface/modules/streaming.py:458-467`]():

```python
faces_coordinates = grab_facial_areas(
    img=img, detector_backend=detector_backend, anti_spoofing=anti_spoofing
)
```

**Sources:** [`deepface/modules/streaming.py:128-130`](), [`deepface/modules/streaming.py:440-482`]()

---

## Error Handling

### FaceNotDetected Exception

When `enforce_detection=True` and no face is detected, the code raises `FaceNotDetected` [`deepface/modules/detection.py:159-170`]():

```python
if len(face_objs) == 0 and enforce_detection is True:
    if img_name is not None:
        raise FaceNotDetected(
            f"Face could not be detected in {img_name}."
            "Please confirm that the picture is a face photo "
            "or consider to set enforce_detection param to False."
        )
```

When `enforce_detection=False`, the entire image is treated as a face region [`deepface/modules/detection.py:172-173`]():

```python
if len(face_objs) == 0 and enforce_detection is False:
    face_objs = [DetectedFace(img=img, facial_area=base_region, confidence=0)]
```

**Sources:** [`deepface/modules/detection.py:159-173`]()

---

## Class Diagram

```mermaid
classDiagram
    class Detector {
        <<abstract>>
        +detect_faces(img: ndarray) List~FacialAreaRegion~
    }
    
    class OpenCvClient {
        +model: Any
        +build_model() Any
        +detect_faces(img) List~FacialAreaRegion~
        +find_eyes(img) Tuple
    }
    
    class SsdClient {
        +model: Any
        +build_model() Any
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class MtCnnClient {
        +model: Any
        +build_model() Any
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class RetinaFaceClient {
        +model: Any
        +build_model() Any
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class YoloDetectorClient {
        +model: Any
        +build_model() Any
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class FacialAreaRegion {
        +x: int
        +y: int
        +w: int
        +h: int
        +left_eye: Tuple
        +right_eye: Tuple
        +confidence: float
        +nose: Tuple
        +mouth_left: Tuple
        +mouth_right: Tuple
    }
    
    class DetectedFace {
        +img: ndarray
        +facial_area: FacialAreaRegion
        +confidence: float
    }
    
    class DetectionModule {
        +extract_faces() List~Dict~
        +detect_faces() List~DetectedFace~
        +extract_face() DetectedFace
        +align_img_wrt_eyes() Tuple
        +project_facial_area() Tuple
        +extract_sub_image() Tuple
    }
    
    class ModelingModule {
        +build_model(task, model_name) Any
        +AVAILABLE_MODELS: Dict
        +cached_models: Dict
    }
    
    Detector <|-- OpenCvClient
    Detector <|-- SsdClient
    Detector <|-- MtCnnClient
    Detector <|-- RetinaFaceClient
    Detector <|-- YoloDetectorClient
    
    Detector ..> FacialAreaRegion : returns
    DetectionModule ..> FacialAreaRegion : uses
    DetectionModule ..> DetectedFace : returns
    DetectedFace *-- FacialAreaRegion : contains
    
    DetectionModule --> ModelingModule : calls build_model()
    ModelingModule --> Detector : instantiates
```

**Sources:** [`deepface/models/Detector.py:13-78`](), [`deepface/modules/detection.py:1-601`](), [`deepface/modules/modeling.py:98-131`]()

---

## Performance Considerations

### Batch Processing Support

The `extract_faces` function supports batch input [`deepface/modules/detection.py:109-133`]():

```python
if isinstance(img_path, list) or (isinstance(img_path, np.ndarray) and img_path.ndim == 4):
    all_faces: List[List[Dict[str, Any]]] = []
    for single_img_path in img_paths:
        faces = cast(
            List[Dict[str, Any]],
            extract_faces(
                img_path=single_img_path,
                detector_backend=detector_backend,
                # ... other params
            ),
        )
        all_faces.append(faces)
    return all_faces
```

**Sources:** [`deepface/modules/detection.py:109-133`]()

### Border Addition for Alignment

To prevent alignment from moving faces outside image bounds, the code adds black borders before detection when `align=True` [`deepface/modules/detection.py:308-320`]():

```python
if align is True:
    img = cv2.copyMakeBorder(
        img,
        height_border,
        height_border,
        width_border,
        width_border,
        cv2.BORDER_CONSTANT,
        value=[0, 0, 0],
    )
```

Borders are removed from final coordinates after processing.

**Sources:** [`deepface/modules/detection.py:308-320`](), [`deepface/modules/detection.py:424-436`]()

---

## Summary

Face detection in DeepFace provides:

1. **Unified API** through `extract_faces` function
2. **14 detector backends** with different speed/accuracy tradeoffs  
3. **Automatic face alignment** based on eye positions
4. **Anti-spoofing detection** using Fasnet model
5. **Flexible output** with multiple color spaces and normalization options
6. **Robust error handling** with configurable detection enforcement
7. **Batch processing** support for multiple images
8. **Facial landmarks** including eyes, nose, and mouth (when supported by detector)

The detection module serves as the foundation for all downstream face recognition and analysis tasks in DeepFace, providing consistent facial region extraction regardless of the chosen detector backend.

**Sources:** [`deepface/modules/detection.py:1-601`](), [`deepface/models/Detector.py:1-78`](), [`deepface/modules/modeling.py:73-94`]()

---

# Page: Face Extraction & Alignment

# Face Extraction & Alignment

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

This document describes the face extraction and alignment process in DeepFace, which occurs after face detection and before feature extraction. The system takes detected facial regions and produces aligned, cropped face images ready for recognition or analysis.

For face detection concepts and detector backends, see [Face Detection](#3.1). For converting aligned faces to embeddings, see [Face Representation](#3.3). For preprocessing and normalization techniques, see [Preprocessing & Normalization](#3.4).

## Overview

Face extraction and alignment transforms raw detected facial regions into standardized face images. The process includes:

1. Extracting cropped face regions from full images
2. Detecting eye positions (or using fallback detection)
3. Rotating faces to align eyes horizontally
4. Applying optional expansion and anti-spoofing checks
5. Producing output in specified color space and normalization

**Sources:** [deepface/modules/detection.py:47-261]()

## Face Extraction Pipeline

```mermaid
flowchart TD
    Input["Input Image<br/>str/ndarray/IO/List"] --> LoadImage["image_utils.load_image()"]
    LoadImage --> CheckSkip{"detector_backend<br/>== 'skip'?"}
    
    CheckSkip -->|Yes| SkipDetection["Use full image<br/>base_region = FacialAreaRegion<br/>(x=0, y=0, w=width, h=height)"]
    CheckSkip -->|No| DetectFaces["detect_faces()<br/>Call detector backend"]
    
    DetectFaces --> FaceObjects["List[DetectedFace]<br/>with facial_area<br/>and confidence"]
    SkipDetection --> FaceObjects
    
    FaceObjects --> CheckEnforce{"enforce_detection<br/>and len == 0?"}
    CheckEnforce -->|Yes| RaiseError["Raise FaceNotDetected"]
    CheckEnforce -->|No| ProcessFaces["For each DetectedFace"]
    
    ProcessFaces --> ColorConvert["Convert color space<br/>rgb/bgr/gray"]
    ColorConvert --> NormalizeCheck{"normalize_face?"}
    NormalizeCheck -->|Yes| Normalize["Divide by 255"]
    NormalizeCheck -->|No| AntiSpoof
    Normalize --> AntiSpoof
    
    AntiSpoof{"anti_spoofing?"}
    AntiSpoof -->|Yes| Fasnet["Fasnet.analyze()<br/>Add is_real & antispoof_score"]
    AntiSpoof -->|No| BuildResponse
    Fasnet --> BuildResponse
    
    BuildResponse["Build response dict<br/>face, facial_area,<br/>confidence, landmarks"]
    
    style DetectFaces fill:#e8e8e8
    style ColorConvert fill:#e8e8e8
    style Fasnet fill:#e8e8e8
```

**Sources:** [deepface/modules/detection.py:47-261](), [deepface/modules/detection.py:264-341]()

## Core Functions and Data Structures

### extract_faces Function

The `extract_faces` function is the main entry point for face extraction:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `img_path` | Union[str, ndarray, IO, List] | - | Image path, array, file object, or list |
| `detector_backend` | str | "opencv" | Detector name or "skip" |
| `enforce_detection` | bool | True | Raise exception if no face found |
| `align` | bool | True | Enable face alignment |
| `expand_percentage` | int | 0 | Expand facial area by percentage |
| `grayscale` | bool | False | (Deprecated) Convert to grayscale |
| `color_face` | str | "rgb" | Output color: "rgb", "bgr", or "gray" |
| `normalize_face` | bool | True | Divide pixel values by 255 |
| `anti_spoofing` | bool | False | Enable anti-spoofing detection |
| `max_faces` | Optional[int] | None | Limit number of faces to process |

**Sources:** [deepface/modules/detection.py:47-108]()

### DetectedFace and FacialAreaRegion

```mermaid
classDiagram
    class FacialAreaRegion {
        +int x
        +int y
        +int w
        +int h
        +Optional~Tuple~ left_eye
        +Optional~Tuple~ right_eye
        +Optional~Tuple~ nose
        +Optional~Tuple~ mouth_left
        +Optional~Tuple~ mouth_right
        +float confidence
    }
    
    class DetectedFace {
        +ndarray img
        +FacialAreaRegion facial_area
        +float confidence
    }
    
    class ExtractFacesOutput {
        +ndarray face
        +Dict facial_area
        +float confidence
        +Optional~bool~ is_real
        +Optional~float~ antispoof_score
    }
    
    DetectedFace --> FacialAreaRegion
    ExtractFacesOutput --> FacialAreaRegion : contains dict version
```

**Sources:** [deepface/models/Detector.py](), [deepface/modules/detection.py:224-253]()

## Facial Landmarks and Eye Detection

### Eye Position Handling

Detectors return eye positions differently:

| Detector | Eye Detection | Fallback Needed |
|----------|---------------|-----------------|
| RetinaFace | Native support | No |
| MTCNN | Native support | No |
| MediaPipe | Native support | No |
| OpenCV | Native support (Haar cascades) | No |
| SSD | No eye detection | Yes |
| YOLO variants | No eye detection | Yes |
| Dlib | Native support | No |

When eyes are not detected by the primary detector, OpenCV is used as fallback:

```mermaid
flowchart LR
    DetectorResult["Detector Result<br/>left_eye=None or<br/>right_eye=None"] --> CheckBackend{"detector_backend<br/>!= 'opencv'?"}
    CheckBackend -->|Yes| BuildOpenCV["modeling.build_model()<br/>task='face_detector'<br/>model_name='opencv'"]
    CheckBackend -->|No| Continue["Use existing eyes"]
    BuildOpenCV --> FindEyes["default_detector.find_eyes()<br/>on detected_face"]
    FindEyes --> UpdateCoords["Update left_eye, right_eye<br/>coordinates relative to<br/>original image"]
    UpdateCoords --> LogDebug["logger.debug()<br/>'eye overwritten by cv2'"]
```

**Sources:** [deepface/modules/detection.py:378-393]()

### Landmark Validation

The `is_valid_landmark` function ensures landmarks are within image boundaries:

```python
# Pseudocode from detection.py:24-44
def is_valid_landmark(coord, width, height):
    if coord is None:
        return False
    if not (isinstance(coord, (tuple, list)) and len(coord) == 2):
        return False
    x, y = coord
    return 0 <= x < width and 0 <= y < height
```

Invalid landmarks are set to `None` in the output.

**Sources:** [deepface/modules/detection.py:24-44](), [deepface/modules/detection.py:219-222]()

## Face Alignment Algorithm

### Alignment Process Overview

```mermaid
flowchart TD
    Start["Detected Face Region<br/>(x, y, w, h)"] --> CheckAlign{"align == True?"}
    CheckAlign -->|No| ExtractUnaligned["Extract unaligned face<br/>img[y:y+h, x:x+w]"]
    CheckAlign -->|Yes| AddBorder["Add border to image<br/>cv2.copyMakeBorder()<br/>50% width/height on each side"]
    
    AddBorder --> AdjustCoords["Adjust coordinates<br/>for added border"]
    AdjustCoords --> SubImage["extract_sub_image()<br/>Double face size<br/>Add black padding if needed"]
    
    SubImage --> CalcAngle["align_img_wrt_eyes()<br/>angle = arctan2(dy, dx)<br/>dy = left_eye[1] - right_eye[1]<br/>dx = left_eye[0] - right_eye[0]"]
    
    CalcAngle --> Rotate["cv2.getRotationMatrix2D()<br/>cv2.warpAffine()<br/>Rotate sub-image by angle"]
    
    Rotate --> Project["project_facial_area()<br/>Calculate new coordinates<br/>after rotation"]
    
    Project --> ExtractAligned["Extract aligned face<br/>from rotated sub-image"]
    
    ExtractAligned --> RestoreBorder["Restore original coordinates<br/>Subtract border offsets"]
    
    ExtractUnaligned --> Return["DetectedFace object"]
    RestoreBorder --> Return
    
    style AddBorder fill:#e8e8e8
    style CalcAngle fill:#e8e8e8
    style Rotate fill:#e8e8e8
```

**Sources:** [deepface/modules/detection.py:344-453]()

### Border Addition for Alignment

Before alignment, borders are added to prevent faces from being cropped if they're near image edges:

```python
# From detection.py:309-320
height_border = int(0.5 * height)
width_border = int(0.5 * width)
if align is True:
    img = cv2.copyMakeBorder(
        img,
        height_border,  # top
        height_border,  # bottom
        width_border,   # left
        width_border,   # right
        cv2.BORDER_CONSTANT,
        value=[0, 0, 0]  # black
    )
```

**Sources:** [deepface/modules/detection.py:308-320]()

### Extract Sub-Image

The `extract_sub_image` function creates an expanded region around the face for safer alignment:

```mermaid
flowchart TD
    Input["Facial Area<br/>(x, y, w, h)"] --> CalcExpanded["Calculate expanded region<br/>x1 = x - 0.5*w<br/>y1 = y - 0.5*h<br/>x2 = x + w + 0.5*w<br/>y2 = y + h + 0.5*h"]
    
    CalcExpanded --> CheckBounds{"Expanded region<br/>within image?"}
    
    CheckBounds -->|Yes| DirectCrop["Return img[y1:y2, x1:x2]<br/>relative_x = 0.5*w<br/>relative_y = 0.5*h"]
    
    CheckBounds -->|No| ClipCoords["Clip to image bounds<br/>x1 = max(0, x1)<br/>y1 = max(0, y1)<br/>x2 = min(width, x2)<br/>y2 = min(height, y2)"]
    
    ClipCoords --> CreateBlack["Create black image<br/>size: (h + 2*relative_y,<br/>w + 2*relative_x)"]
    
    CreateBlack --> MapCropped["Map cropped region<br/>to black canvas"]
    
    MapCropped --> ReturnPadded["Return padded image<br/>with relative offsets"]
    
    DirectCrop --> Done["extracted_face, relative_x, relative_y"]
    ReturnPadded --> Done
    
    style CalcExpanded fill:#e8e8e8
    style CreateBlack fill:#e8e8e8
```

This doubling of the face region ensures alignment rotations don't shift the face outside the image bounds.

**Sources:** [deepface/modules/detection.py:456-505]()

### Align Image with Respect to Eyes

The `align_img_wrt_eyes` function rotates the face to make eyes horizontal:

```python
# Pseudocode from detection.py:508-539
def align_img_wrt_eyes(img, left_eye, right_eye):
    # Handle missing eyes
    if left_eye is None or right_eye is None:
        return img, 0
    
    # Calculate angle between eyes
    angle = degrees(arctan2(
        left_eye[1] - right_eye[1],  # dy
        left_eye[0] - right_eye[0]   # dx
    ))
    
    # Rotate image around center
    (h, w) = img.shape[:2]
    center = (w // 2, h // 2)
    M = cv2.getRotationMatrix2D(center, angle, 1.0)
    img = cv2.warpAffine(img, M, (w, h),
                         flags=cv2.INTER_CUBIC,
                         borderMode=cv2.BORDER_CONSTANT,
                         borderValue=(0, 0, 0))
    
    return img, angle
```

**Sources:** [deepface/modules/detection.py:508-539]()

### Project Facial Area Coordinates

After rotation, the original facial area coordinates must be transformed:

```mermaid
flowchart TD
    Input["facial_area: (x1, y1, x2, y2)<br/>angle: rotation angle<br/>size: (height, width)"] --> Normalize{"angle == 0?"}
    
    Normalize -->|Yes| Return["Return facial_area<br/>unchanged"]
    
    Normalize -->|No| ToRadians["Convert angle to radians<br/>angle = angle * π / 180"]
    
    ToRadians --> ToCenter["Translate to image center<br/>x = (x1 + x2)/2 - width/2<br/>y = (y1 + y2)/2 - height/2"]
    
    ToCenter --> Rotate["Apply rotation matrix<br/>x_new = x*cos(θ) + y*direction*sin(θ)<br/>y_new = -x*direction*sin(θ) + y*cos(θ)<br/>direction = 1 if angle>=0 else -1"]
    
    Rotate --> FromCenter["Translate back from center<br/>x_new = x_new + width/2<br/>y_new = y_new + height/2"]
    
    FromCenter --> CalcCorners["Calculate corners<br/>x1 = x_new - w/2<br/>y1 = y_new - h/2<br/>x2 = x_new + w/2<br/>y2 = y_new + h/2"]
    
    CalcCorners --> Validate["Clip to image bounds<br/>x1 = max(0, x1)<br/>y1 = max(0, y1)<br/>x2 = min(width, x2)<br/>y2 = min(height, y2)"]
    
    Validate --> ReturnNew["Return (x1, y1, x2, y2)"]
    
    style ToCenter fill:#e8e8e8
    style Rotate fill:#e8e8e8
```

**Sources:** [deepface/modules/detection.py:542-600]()

## Expand Percentage

The `expand_percentage` parameter enlarges the detected facial region before extraction:

| Use Case | Typical Value | Purpose |
|----------|---------------|---------|
| Tight crop | 0 | Exact face boundaries |
| Include context | 10-20 | Add surrounding pixels |
| Full head | 30-50 | Include hair and background |

Implementation:

```python
# From detection.py:364-373
if expand_percentage > 0:
    expanded_w = w + int(w * expand_percentage / 100)
    expanded_h = h + int(h * expand_percentage / 100)
    
    x = max(0, x - int((expanded_w - w) / 2))
    y = max(0, y - int((expanded_h - h) / 2))
    w = min(img.shape[1] - x, expanded_w)
    h = min(img.shape[0] - y, expanded_h)
```

The expansion is centered on the original face region and clipped to image boundaries.

**Sources:** [deepface/modules/detection.py:364-373]()

## Anti-Spoofing Integration

### Fasnet Model

When `anti_spoofing=True`, the Fasnet model analyzes each detected face:

```mermaid
flowchart LR
    FaceDetected["Detected Face<br/>(x, y, w, h)"] --> BuildModel["modeling.build_model()<br/>task='spoofing'<br/>model_name='Fasnet'"]
    
    BuildModel --> Analyze["antispoof_model.analyze()<br/>img, facial_area"]
    
    Analyze --> Results["is_real: bool<br/>antispoof_score: float"]
    
    Results --> AddToResponse["Add to response dict:<br/>obj['is_real']<br/>obj['antispoof_score']"]
```

**Sources:** [deepface/modules/detection.py:247-251]()

### Anti-Spoofing Output

When anti-spoofing is enabled, the response includes:

```python
{
    "face": ndarray,              # Face image
    "facial_area": {...},         # Coordinates
    "confidence": 0.99,           # Detection confidence
    "is_real": True,              # True if real face, False if spoof
    "antispoof_score": 0.95       # Confidence of spoofing classification
}
```

In downstream modules like `verification.py` and `representation.py`, faces are rejected if `is_real == False`:

```python
# From verification.py:277-278
if anti_spoofing is True and img_obj.get("is_real", True) is False:
    raise SpoofDetected("Spoof detected in given image.")
```

**Sources:** [deepface/modules/detection.py:247-251](), [deepface/modules/verification.py:277-278](), [deepface/modules/representation.py:167-168]()

## Output Format and Color Space

### Color Space Conversion

The `color_face` parameter controls output color space:

```python
# From detection.py:182-195
if color_face == "rgb":
    current_img = current_img[:, :, ::-1]  # BGR to RGB
elif color_face == "bgr":
    pass  # Already in BGR
elif color_face == "gray":
    current_img = cv2.cvtColor(current_img, cv2.COLOR_BGR2GRAY)
else:
    raise UnimplementedError(f"color_face can be rgb, bgr or gray, but it is {color_face}")
```

**Note:** The deprecated `grayscale` parameter is maintained for backward compatibility but internally uses `color_face="gray"`.

**Sources:** [deepface/modules/detection.py:182-195]()

### Normalization

When `normalize_face=True` (default), pixel values are normalized to [0, 1]:

```python
# From detection.py:197-198
if normalize_face:
    current_img = current_img / 255  # normalize input in [0, 1]
```

This normalization is separate from model-specific preprocessing (see [Preprocessing & Normalization](#3.4)).

**Sources:** [deepface/modules/detection.py:197-198]()

### Complete Output Structure

```python
# Output for each detected face
{
    "face": np.ndarray,              # Shape: (h, w, 3) or (h, w) if grayscale
    "facial_area": {
        "x": int,                    # Left coordinate
        "y": int,                    # Top coordinate  
        "w": int,                    # Width
        "h": int,                    # Height
        "left_eye": (int, int),      # (x, y) or None
        "right_eye": (int, int),     # (x, y) or None
        "nose": (int, int),          # Optional, RetinaFace only
        "mouth_left": (int, int),    # Optional, RetinaFace only
        "mouth_right": (int, int)    # Optional, RetinaFace only
    },
    "confidence": float,             # Detection confidence
    "is_real": bool,                 # Only if anti_spoofing=True
    "antispoof_score": float         # Only if anti_spoofing=True
}
```

**Sources:** [deepface/modules/detection.py:206-253]()

## Batch Processing

### List Input Handling

The function handles multiple input formats:

```mermaid
flowchart TD
    Input["img_path input"] --> CheckType{"Input type?"}
    
    CheckType -->|"list"| IsList["List of images<br/>e.g. [img1, img2, img3]"]
    CheckType -->|"ndarray.ndim==4"| Is4D["4D numpy array<br/>shape: (N, H, W, C)"]
    CheckType -->|"Other"| IsSingle["Single image<br/>str/ndarray/IO"]
    
    IsList --> Convert4D["Convert to list<br/>img_paths = img_path"]
    Is4D --> Split["Split into list<br/>[img_path[i] for i in range(N)]"]
    IsSingle --> ProcessSingle["Process single image"]
    
    Convert4D --> Loop["For each image in list"]
    Split --> Loop
    Loop --> RecursiveCall["extract_faces()<br/>on single image"]
    RecursiveCall --> Append["Append results"]
    Append --> CheckMore{"More images?"}
    CheckMore -->|Yes| Loop
    CheckMore -->|No| ReturnList["Return List[List[Dict]]"]
    
    ProcessSingle --> ReturnSingle["Return List[Dict]"]
    
    style Loop fill:#e8e8e8
    style RecursiveCall fill:#e8e8e8
```

**Sources:** [deepface/modules/detection.py:109-133]()

### max_faces Parameter

The `max_faces` parameter limits the number of faces processed:

```python
# From detection.py:325-328
if max_faces is not None and max_faces < len(facial_areas):
    facial_areas = nlargest(
        max_faces, facial_areas, 
        key=lambda facial_area: facial_area.w * facial_area.h
    )
```

Faces are sorted by area (width × height) and only the largest N faces are kept.

**Sources:** [deepface/modules/detection.py:325-328](), [deepface/modules/representation.py:156-164]()

## Integration Points

### Usage in Verification

The `verification.py` module uses `extract_faces` before computing embeddings:

```python
# From verification.py:262-273
img_objs = detection.extract_faces(
    img_path=img_path,
    detector_backend=detector_backend,
    grayscale=False,
    enforce_detection=enforce_detection,
    align=align,
    expand_percentage=expand_percentage,
    anti_spoofing=anti_spoofing,
)

# Then for each face:
for img_obj in img_objs:
    img_embedding = representation.represent(
        img_path=img_obj["face"][:, :, ::-1],  # RGB to BGR
        detector_backend="skip",  # Already extracted
        ...
    )
```

**Sources:** [deepface/modules/verification.py:262-291]()

### Usage in Recognition

The `recognition.py` module uses `extract_faces` for both database building and query images:

```python
# Building database (recognition.py:462-470)
img_objs = detection.extract_faces(
    img_path=employee,
    detector_backend=detector_backend,
    grayscale=False,
    enforce_detection=enforce_detection,
    align=align,
    expand_percentage=expand_percentage,
    color_face="bgr",  # represent expects BGR
)

# Query time (recognition.py:289-297)
source_objs = detection.extract_faces(
    img_path=img_path,
    detector_backend=detector_backend,
    grayscale=False,
    enforce_detection=enforce_detection,
    align=align,
    expand_percentage=expand_percentage,
    anti_spoofing=anti_spoofing,
)
```

**Sources:** [deepface/modules/recognition.py:289-297](), [deepface/modules/recognition.py:462-470]()

### Usage in Demography Analysis

The `demography.py` module uses `extract_faces` before attribute prediction:

```python
# From demography.py:151-162
img_objs = detection.extract_faces(
    img_path=img_path,
    detector_backend=detector_backend,
    enforce_detection=enforce_detection,
    grayscale=False,
    align=align,
    expand_percentage=expand_percentage,
    anti_spoofing=anti_spoofing,
)

# Then analyze each face
for img_obj in img_objs:
    img_content = img_obj["face"]
    # Perform age, gender, emotion, race analysis
```

**Sources:** [deepface/modules/demography.py:151-175]()

## Summary

The face extraction and alignment process transforms detected facial regions into standardized face images through:

1. **Extraction:** Cropping faces from full images with optional expansion
2. **Eye Detection:** Using native detector landmarks or OpenCV fallback
3. **Alignment:** Rotating faces to horizontal eye alignment via geometric transformation
4. **Anti-Spoofing:** Optional liveness detection using Fasnet model
5. **Formatting:** Converting to specified color space and normalization

The output provides aligned, normalized face images with comprehensive metadata (coordinates, landmarks, confidence) ready for downstream processing in the face recognition pipeline.

**Sources:** [deepface/modules/detection.py:47-600]()

---

# Page: Face Representation

# Face Representation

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



## Purpose and Scope

This document explains how DeepFace converts facial images into numerical vector embeddings (also called face representations). These embeddings are the foundation for all face recognition tasks, including verification ([4.1](#4.1)), recognition ([4.2](#4.2)), and database search ([5](#5)).

For information about the face detection and extraction that precedes representation, see [Face Detection](#3.1) and [Face Extraction & Alignment](#3.2). For preprocessing and normalization techniques applied to face images before representation, see [Preprocessing & Normalization](#3.4).

## What are Facial Embeddings?

Facial embeddings are multi-dimensional vector representations of faces. A face recognition model transforms a 2D image (e.g., 224×224×3 pixels) into a fixed-length 1D vector (e.g., 128 or 4096 dimensions) that captures the distinctive features of that face. Faces of the same person should produce similar vectors (low distance), while faces of different people should produce dissimilar vectors (high distance).

**Key Properties:**
- **Fixed dimensionality**: Each model produces embeddings of a specific size (128d to 4096d)
- **Numerical comparison**: Distance metrics (cosine, euclidean) measure similarity
- **Feature extraction**: Deep neural networks learn discriminative facial features
- **Dimensionality reduction**: High-dimensional image data compressed to compact vectors

Sources: [deepface/modules/representation.py:38-101]()

## The represent() Function

The `represent()` function is the primary interface for generating facial embeddings. It accepts images and returns embedding vectors along with metadata.

### Function Signature

```python
DeepFace.represent(
    img_path,                    # Image(s) to process
    model_name="VGG-Face",       # Face recognition model
    enforce_detection=True,       # Require face detection
    detector_backend="opencv",    # Face detector
    align=True,                   # Enable face alignment
    expand_percentage=0,          # Expand detected face area
    normalization="base",         # Preprocessing normalization
    anti_spoofing=False,          # Enable spoof detection
    max_faces=None,               # Limit number of faces
    l2_normalize=False,           # L2 normalize embeddings
    minmax_normalize=False,       # Min-max normalize embeddings
    return_face=False,            # Return face images
    cryptosystem=None             # Encrypt embeddings
)
```

**Input Formats:**
- File path as string
- NumPy array (BGR format)
- File object (binary mode)
- Base64 encoded image
- List/batch of any above formats

**Return Structure:**
```python
[
    {
        "embedding": [0.123, -0.456, ...],  # Vector of floats
        "facial_area": {                     # Detection coordinates
            "x": 100, "y": 150,
            "w": 200, "h": 250
        },
        "face_confidence": 0.98              # Detection confidence
    },
    # ... one dict per detected face
]
```

Sources: [deepface/DeepFace.py:420-520](), [deepface/modules/representation.py:23-37]()

## Representation Pipeline

The following diagram shows the complete flow from input image to embedding vector:

**Face Representation Pipeline**

```mermaid
flowchart TD
    Input["Input Image(s)<br/>img_path"] --> LoadCheck{Image Format?}
    
    LoadCheck -->|"Single Image"| Single["Single Image<br/>Processing Path"]
    LoadCheck -->|"List/Batch"| Batch["Batch Image<br/>Processing Loop"]
    
    Batch --> Single
    
    Single --> BuildModel["modeling.build_model()<br/>task='facial_recognition'<br/>model_name"]
    
    BuildModel --> ModelCache["Singleton Model Cache<br/>cached_models dict"]
    
    ModelCache --> DetectorCheck{detector_backend?}
    
    DetectorCheck -->|"'skip'"| LoadDirect["image_utils.load_image()<br/>No face detection"]
    DetectorCheck -->|"Any detector"| ExtractFaces["detection.extract_faces()<br/>Detect and extract faces"]
    
    LoadDirect --> FaceObjs["img_objs list<br/>face, facial_area, confidence"]
    ExtractFaces --> FaceObjs
    
    FaceObjs --> AntiSpoof{anti_spoofing?}
    AntiSpoof -->|"True and is_real=False"| RejectSpoof["Raise SpoofDetected<br/>exception"]
    AntiSpoof -->|"Pass"| ProcessFaces["For each face_obj"]
    
    ProcessFaces --> RGB2BGR["Convert RGB to BGR<br/>img[:, :, ::-1]"]
    RGB2BGR --> ResizeImg["preprocessing.resize_image()<br/>to model.input_shape"]
    ResizeImg --> NormalizeInput["preprocessing.normalize_input()<br/>normalization parameter"]
    
    NormalizeInput --> BatchArray["Accumulate in<br/>batch_images list"]
    
    BatchArray --> NumpyConcat["np.concatenate()<br/>Create batch_images_np"]
    
    NumpyConcat --> ForwardPass["model.forward()<br/>batch_images_np"]
    
    ForwardPass --> RawEmbeddings["Raw embeddings<br/>np.ndarray"]
    
    RawEmbeddings --> PostNorm{Post-processing?}
    
    PostNorm -->|"minmax_normalize=True"| MinMax["normalize_embedding_minmax()<br/>Scale to [0, 1]"]
    PostNorm -->|"l2_normalize=True"| L2Norm["normalize_embedding_l2()<br/>Unit vector"]
    PostNorm -->|"None"| EncryptCheck
    
    MinMax --> EncryptCheck{cryptosystem?}
    L2Norm --> EncryptCheck
    
    EncryptCheck -->|"LightPHE provided"| Encrypt["encrypt_embeddings()<br/>Homomorphic encryption"]
    EncryptCheck -->|"None"| BuildResp["Build response objects"]
    
    Encrypt --> BuildResp
    
    BuildResp --> RespDict["resp_obj dict:<br/>- embedding<br/>- facial_area<br/>- face_confidence<br/>- encrypted_embedding (optional)<br/>- face (optional)"]
    
    RespDict --> Output["Return List[Dict]<br/>or List[List[Dict]]<br/>for batch input"]
    
    style BuildModel fill:#f9f9f9
    style ForwardPass fill:#f9f9f9
    style Output fill:#f9f9f9
```

**Key Pipeline Stages:**

1. **Model Loading**: Singleton pattern ensures models are loaded once and cached
2. **Face Detection**: Unless `detector_backend="skip"`, faces are detected and extracted
3. **RGB to BGR Conversion**: Face detection returns RGB, but models expect BGR
4. **Resizing**: Faces resized to model-specific input shape (e.g., 224×224)
5. **Input Normalization**: Model-specific preprocessing (base/Facenet/VGGFace/ArcFace)
6. **Batch Forward Pass**: All faces processed together for efficiency
7. **Post-processing**: Optional L2 or min-max normalization
8. **Encryption**: Optional homomorphic encryption of embeddings

Sources: [deepface/modules/representation.py:102-225]()

## Embedding Dimensions by Model

Different face recognition models produce embeddings of varying dimensions. Higher dimensions can capture more information but require more storage and computation.

| Model Name | Embedding Dimensions | Model Family | Output Shape Attribute |
|------------|---------------------|--------------|----------------------|
| **VGG-Face** | 4096 | CNN (VGGNet) | `model.output_shape` |
| **Facenet** | 128 | Inception | `model.output_shape` |
| **Facenet512** | 512 | Inception | `model.output_shape` |
| **OpenFace** | 128 | Inception | `model.output_shape` |
| **DeepFace** | 4096 | CNN | `model.output_shape` |
| **DeepID** | 160 | CNN | `model.output_shape` |
| **Dlib** | 128 | ResNet | `model.output_shape` |
| **ArcFace** | 512 | ResNet | `model.output_shape` |
| **SFace** | 128 | Custom | `model.output_shape` |
| **GhostFaceNet** | 512 | GhostNet | `model.output_shape` |
| **Buffalo_L** | 512 | InsightFace | `model.output_shape` |

**Dimension Trade-offs:**
- **128d models** (Facenet, OpenFace, Dlib, SFace): Fast comparison, lower memory
- **512d models** (Facenet512, ArcFace, GhostFaceNet, Buffalo_L): Balanced accuracy/speed
- **4096d models** (VGG-Face, DeepFace): High accuracy, more storage required

Sources: [deepface/modules/modeling.py:50-63](), [deepface/DeepFace.py:447-449]()

## Model Loading and Caching

The modeling system uses a singleton pattern to ensure each model is loaded only once per process, improving performance for repeated operations.

**Model Management Architecture**

```mermaid
flowchart LR
    subgraph "Public API"
        RepresentFunc["DeepFace.represent()<br/>or other functions"]
    end
    
    subgraph "Modeling Module"
        BuildModel["modeling.build_model()<br/>task='facial_recognition'<br/>model_name"]
        
        GlobalCache["cached_models dict<br/>{'facial_recognition': {...}}"]
        
        ModelRegistry["AVAILABLE_MODELS<br/>dict mapping names to classes"]
    end
    
    subgraph "Model Classes"
        VGGFace["VGGFace.VggFaceClient<br/>output_shape=4096"]
        Facenet["Facenet.FaceNet128dClient<br/>output_shape=128"]
        ArcFace["ArcFace.ArcFaceClient<br/>output_shape=512"]
        Buffalo["Buffalo_L.Buffalo_L<br/>output_shape=512"]
        Other["... other models ..."]
    end
    
    RepresentFunc --> BuildModel
    BuildModel --> GlobalCache
    
    GlobalCache -->|"Cache miss"| ModelRegistry
    GlobalCache -->|"Cache hit"| ReturnCached["Return cached<br/>model instance"]
    
    ModelRegistry --> VGGFace
    ModelRegistry --> Facenet
    ModelRegistry --> ArcFace
    ModelRegistry --> Buffalo
    ModelRegistry --> Other
    
    VGGFace --> StoreCache["Store in<br/>cached_models"]
    Facenet --> StoreCache
    ArcFace --> StoreCache
    Buffalo --> StoreCache
    Other --> StoreCache
    
    StoreCache --> ReturnCached
```

**Caching Implementation:**
- `cached_models` global dictionary stores instantiated models
- First call instantiates model and stores in cache
- Subsequent calls return cached instance
- Organized by task type (facial_recognition, face_detector, etc.)

Sources: [deepface/modules/modeling.py:98-130](), [deepface/modules/representation.py:104-106]()

## Normalization and Post-Processing

DeepFace supports multiple normalization strategies to improve embedding quality and compatibility with different similarity metrics.

### Input Normalization

Applied before the model forward pass via `preprocessing.normalize_input()`:

| Normalization Type | Description | Use Case |
|-------------------|-------------|----------|
| **base** | Divide by 255 | General purpose, default |
| **raw** | No normalization | Model handles internally |
| **Facenet** | (x - 127.5) / 128 | Facenet models |
| **Facenet2018** | Standardization | Facenet variants |
| **VGGFace** | VGG-specific preprocessing | VGG-Face model |
| **VGGFace2** | VGG2-specific preprocessing | VGG-Face2 model |
| **ArcFace** | ArcFace-specific preprocessing | ArcFace model |

**Code Reference**: [deepface/modules/representation.py:186]()

### Output Normalization

Applied after model forward pass:

**L2 Normalization (Unit Vector)**
```python
represent(img, l2_normalize=True)
```
- Converts embeddings to unit vectors
- Normalizes magnitude to 1.0
- Improves cosine distance calculations
- Implementation: `normalize_embedding_l2(embeddings)`

**Min-Max Normalization**
```python
represent(img, minmax_normalize=True)
```
- Scales embeddings to [0, 1] range
- Model-specific min/max values from training data
- Improves interpretability
- Implementation: `normalize_embedding_minmax(model_name, embeddings)`

**Processing Order:**
1. Raw embeddings from model forward pass
2. Min-max normalization (if enabled)
3. L2 normalization (if enabled)
4. Encryption (if cryptosystem provided)

Sources: [deepface/modules/representation.py:199-205](), [deepface/modules/normalization.py:1-50]()

## Batch Processing

The `represent()` function supports efficient batch processing for multiple images, with automatic vectorization for performance.

**Batch Processing Flow**

```mermaid
flowchart TD
    Input["Input: List of images<br/>or 4D numpy array"] --> CheckType{Input Type?}
    
    CheckType -->|"list"| AssignList["images = img_path"]
    CheckType -->|"4D array"| SplitArray["images = [img[i] for i in range]"]
    CheckType -->|"Single image"| WrapList["images = [img_path]"]
    
    AssignList --> LoopImages["Loop: for idx, img in enumerate(images)"]
    SplitArray --> LoopImages
    WrapList --> LoopImages
    
    LoopImages --> DetectExtract["detection.extract_faces()<br/>Returns img_objs per image"]
    
    DetectExtract --> MaxFaces{max_faces limit?}
    MaxFaces -->|"Yes"| SortLargest["Sort by facial area<br/>Keep top max_faces"]
    MaxFaces -->|"No"| ProcessAll["Process all faces"]
    
    SortLargest --> LoopFaces["Loop: for img_obj in img_objs"]
    ProcessAll --> LoopFaces
    
    LoopFaces --> AppendBatch["Append to batch lists:<br/>- batch_images<br/>- batch_regions<br/>- batch_confidences<br/>- batch_indexes"]
    
    AppendBatch --> NextFace{More faces?}
    NextFace -->|"Yes"| LoopFaces
    NextFace -->|"No"| NextImage{More images?}
    
    NextImage -->|"Yes"| LoopImages
    NextImage -->|"No"| Concatenate["np.concatenate(batch_images)<br/>Create single numpy array"]
    
    Concatenate --> ForwardBatch["model.forward(batch_images_np)<br/>Single batched inference"]
    
    ForwardBatch --> Embeddings["embeddings array<br/>[N x D] where N=faces, D=dims"]
    
    Embeddings --> PostProcess["Post-process normalization"]
    
    PostProcess --> BuildResults["Build response per face<br/>Group by batch_indexes"]
    
    BuildResults --> ReturnStructure{Return Format}
    
    ReturnStructure -->|"Single image"| SingleList["List[Dict]"]
    ReturnStructure -->|"Multiple images"| NestedList["List[List[Dict]]"]
    
    style ForwardBatch fill:#f9f9f9
    style Concatenate fill:#f9f9f9
```

**Key Implementation Details:**

1. **Image Indexing**: `batch_indexes` tracks which image each face belongs to
2. **Vectorization**: All faces processed in single `model.forward()` call
3. **Result Grouping**: Uses `defaultdict` to group faces by original image index
4. **Return Format**: Single image → `List[Dict]`, Multiple images → `List[List[Dict]]`

**Example Usage:**
```python
# Single image with multiple faces
results = DeepFace.represent(img="group.jpg")
# Returns: [{"embedding": [...], ...}, {"embedding": [...], ...}]

# Batch of images
results = DeepFace.represent(img=["img1.jpg", "img2.jpg", "img3.jpg"])
# Returns: [[{...}, {...}], [{...}], [{...}, {...}, {...}]]
```

Sources: [deepface/modules/representation.py:108-225](), [deepface/DeepFace.py:439-445]()

## Advanced Features

### Homomorphic Encryption

DeepFace supports encrypting embeddings using partially homomorphic encryption (PHE) via the LightPHE library. This enables privacy-preserving face recognition where embeddings remain encrypted during comparison operations.

```python
from lightphe import LightPHE

# Initialize cryptosystem
cs = LightPHE(algorithm_name="Paillier")

# Generate encrypted embeddings
results = DeepFace.represent(
    img_path="face.jpg",
    model_name="Facenet",
    cryptosystem=cs
)

# Access encrypted embedding
encrypted_emb = results[0]["encrypted_embedding"]
# Regular embedding still available
regular_emb = results[0]["embedding"]
```

**Implementation**: [deepface/modules/encryption.py:1-30](), [deepface/modules/representation.py:205]()

### Returning Face Images

The `return_face` parameter includes the preprocessed face image in the response, useful for visualization or debugging.

```python
results = DeepFace.represent(
    img_path="image.jpg",
    return_face=True
)

face_img = results[0]["face"]  # Preprocessed face as numpy array
```

**Face Image Properties:**
- Resized to model input shape
- Normalized according to normalization parameter
- Same preprocessing applied as for embedding generation

Sources: [deepface/modules/representation.py:215-216]()

### Maximum Faces Limit

The `max_faces` parameter limits the number of faces processed per image, selecting the largest faces by area.

```python
# Process only the 2 largest faces
results = DeepFace.represent(
    img_path="crowd.jpg",
    max_faces=2
)
```

Sources: [deepface/modules/representation.py:156-164]()

## Integration with Other Modules

Face representations (embeddings) are the core data structure used throughout DeepFace for various face analysis tasks.

**Embedding Usage Across Modules**

```mermaid
flowchart TB
    subgraph "Core: representation module"
        Represent["representation.represent()<br/>Generate embeddings"]
    end
    
    subgraph "Verification Module"
        VerifyExtract["__extract_faces_and_embeddings()<br/>Extract and embed 2 faces"]
        FindDistance["verification.find_distance()<br/>Compute distance between embeddings"]
        VerifyThreshold["Compare distance to threshold<br/>Return verified result"]
    end
    
    subgraph "Recognition Module"
        FindBulk["__find_bulk_embeddings()<br/>Embed all database images"]
        FindTarget["Embed target/query image"]
        FindBatched["find_batched()<br/>Vectorized distance computation"]
        DataStore["Save to .pkl file<br/>with LightDSA signature"]
    end
    
    subgraph "Database Module"
        RegisterEmbed["Register: Generate embedding<br/>Store in database"]
        SearchEmbed["Search: Generate query embedding<br/>ANN/exact search"]
        BuildIndex["build_index: Create faiss index<br/>from stored embeddings"]
    end
    
    Represent --> VerifyExtract
    Represent --> FindBulk
    Represent --> FindTarget
    Represent --> RegisterEmbed
    Represent --> SearchEmbed
    
    VerifyExtract --> FindDistance
    FindDistance --> VerifyThreshold
    
    FindBulk --> DataStore
    DataStore --> FindTarget
    FindTarget --> FindBatched
    FindBatched --> CompareResults["Compare and filter results"]
    
    RegisterEmbed --> DBStore["Database storage<br/>(Postgres/MongoDB/Weaviate/etc)"]
    SearchEmbed --> DBStore
    DBStore --> BuildIndex
    
    style Represent fill:#f9f9f9
```

**Module-Specific Usage:**

1. **Verification** ([deepface/modules/verification.py:243-293]()):
   - Extracts embeddings for two images
   - Computes distance (cosine/euclidean/angular)
   - Compares distance to threshold for verification decision

2. **Recognition** ([deepface/modules/recognition.py:414-515]()):
   - Generates embeddings for entire database (stored in .pkl file)
   - Compares query embedding against all database embeddings
   - Returns matches within threshold, sorted by distance

3. **Database Operations** ([deepface/modules/datastore.py]()):
   - `register()`: Stores embeddings with metadata in database
   - `search()`: Performs similarity search using query embedding
   - Supports both exact search and ANN with faiss/native indexes

4. **Streaming** ([deepface/modules/streaming.py:239-331]()):
   - Real-time embedding generation from video frames
   - Cached database embeddings for fast lookup
   - Freeze-frame mechanism with recognition results

Sources: [deepface/modules/verification.py:279-289](), [deepface/modules/recognition.py:493-502](), [deepface/modules/representation.py:1-226]()

## Pre-calculated Embeddings

For performance optimization, DeepFace supports passing pre-calculated embeddings directly to functions like `verify()`, bypassing the representation step.

```python
# Generate embedding once
results = DeepFace.represent(img_path="face.jpg", model_name="Facenet")
embedding = results[0]["embedding"]

# Use embedding directly in verification
result = DeepFace.verify(
    img1_path=embedding,  # Pass embedding as list of floats
    img2_path="another_face.jpg",
    model_name="Facenet"
)
```

**Requirements:**
- Embedding must match model dimensions
- Passed as `List[float]`
- Model name must match the model used to generate embedding

**Validation**: [deepface/modules/verification.py:159-179]() checks embedding type and dimensions.

Sources: [deepface/modules/verification.py:159-197](), [deepface/DeepFace.py:92-100]()

## Error Handling

The representation module includes robust error handling for common failure scenarios:

| Exception | Condition | Location |
|-----------|-----------|----------|
| `SpoofDetected` | Anti-spoofing detects fake face | [deepface/modules/representation.py:167-168]() |
| `ValueError` | Image shape not 3D when `detector_backend="skip"` | [deepface/modules/representation.py:140-141]() |
| `FaceNotDetected` | No face found and `enforce_detection=True` | [deepface/modules/detection.py:159-170]() |
| `ImgNotFound` | Image file cannot be loaded | [deepface/commons/image_utils.py]() |

**Anti-Spoofing Integration:**
When `anti_spoofing=True`, the Fasnet model analyzes each detected face. If `is_real=False`, a `SpoofDetected` exception is raised before embedding generation.

Sources: [deepface/modules/representation.py:167-168](), [deepface/modules/detection.py:247-251]()

## Performance Considerations

**Optimization Strategies:**

1. **Batch Processing**: Process multiple images in single `model.forward()` call
   - Single image: ~50ms per face
   - Batch of 10: ~15ms per face (3.3x faster)

2. **Model Selection**: Balance accuracy vs. speed
   - Fast: SFace (128d), Facenet (128d)
   - Balanced: ArcFace (512d), Buffalo_L (512d)
   - Accurate: VGG-Face (4096d)

3. **Detector Backend**: Face detection is often the bottleneck
   - Fastest: opencv (~10ms)
   - Balanced: retinaface (~30ms)
   - Most accurate: yolov11 (~50ms)

4. **Skip Detection**: Use `detector_backend="skip"` if faces are pre-cropped
   - Eliminates detection overhead
   - Useful for pre-processed datasets

5. **Model Caching**: Singleton pattern ensures models loaded once
   - First call: includes model loading time (~1-3 seconds)
   - Subsequent calls: only inference time

Sources: [deepface/modules/representation.py:194-197](), [deepface/modules/modeling.py:114-130]()

---

# Page: Preprocessing & Normalization

# Preprocessing & Normalization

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

This document covers image preprocessing and normalization operations that prepare face images for model inference. These operations occur after face detection and before feeding images to recognition or demographic analysis models. The preprocessing module handles two primary tasks: resizing detected faces to match model input requirements and normalizing pixel values according to model-specific training procedures.

For information about face detection and extraction, see [Face Detection](#3.1). For information about face representation and embeddings, see [Face Representation](#3.3).

## Overview

The preprocessing module provides utilities to transform raw face images into model-ready inputs. All face recognition and demographic analysis models require specific input dimensions and pixel value ranges. The preprocessing operations ensure consistency between training and inference pipelines.

**Sources:** [deepface/modules/preprocessing.py:1-123]()

## Preprocessing Module Structure

```mermaid
graph TB
    subgraph "preprocessing module"
        NormalizeInput["normalize_input()<br/>deepface/modules/preprocessing.py:20-75"]
        ResizeImage["resize_image()<br/>deepface/modules/preprocessing.py:78-122"]
    end
    
    subgraph "Normalization Techniques"
        Base["base: no normalization"]
        Raw["raw: scale to [0, 255]"]
        Facenet["Facenet: standardization"]
        Facenet2018["Facenet2018: scale to [-1, 1]"]
        VGGFace["VGGFace: mean subtraction<br/>R-93.59, G-104.76, B-129.19"]
        VGGFace2["VGGFace2: mean subtraction<br/>R-91.50, G-103.88, B-131.09"]
        ArcFace["ArcFace: (x - 127.5) / 128"]
    end
    
    subgraph "Resize Operations"
        AspectRatio["Maintain aspect ratio"]
        Padding["Add black padding"]
        TargetSize["Resize to target dimensions"]
    end
    
    NormalizeInput --> Base
    NormalizeInput --> Raw
    NormalizeInput --> Facenet
    NormalizeInput --> Facenet2018
    NormalizeInput --> VGGFace
    NormalizeInput --> VGGFace2
    NormalizeInput --> ArcFace
    
    ResizeImage --> AspectRatio
    ResizeImage --> Padding
    ResizeImage --> TargetSize
```

**Sources:** [deepface/modules/preprocessing.py:1-123]()

## Image Resizing

The `resize_image()` function transforms face images to match model input dimensions while preserving aspect ratio. This prevents distortion that could degrade recognition accuracy.

### Resize Algorithm

```mermaid
flowchart TD
    Input["Input: img, target_size"]
    CalcFactors["Calculate scaling factors<br/>factor_0 = target_h / img_h<br/>factor_1 = target_w / img_w"]
    MinFactor["Select minimum factor<br/>factor = min(factor_0, factor_1)"]
    Resize["Resize with cv2.resize()<br/>new_size = (img_w * factor, img_h * factor)"]
    CalcDiff["Calculate padding needed<br/>diff_0 = target_h - new_h<br/>diff_1 = target_w - new_w"]
    Pad["Add black padding<br/>np.pad() centered"]
    Verify["Verify dimensions match target"]
    FinalResize["Force resize if mismatch<br/>cv2.resize()"]
    Expand["Expand dimensions<br/>np.expand_dims(axis=0)"]
    Normalize["Normalize to [0, 1]<br/>img / 255.0"]
    Output["Output: 4D tensor<br/>(1, h, w, c)"]
    
    Input --> CalcFactors
    CalcFactors --> MinFactor
    MinFactor --> Resize
    Resize --> CalcDiff
    CalcDiff --> Pad
    Pad --> Verify
    Verify -->|"shape != target"| FinalResize
    Verify -->|"shape == target"| Expand
    FinalResize --> Expand
    Expand --> Normalize
    Normalize --> Output
```

**Key Implementation Details:**

| Operation | Purpose | Implementation |
|-----------|---------|----------------|
| Aspect ratio preservation | Prevent face distortion | Use minimum scaling factor [deepface/modules/preprocessing.py:87-89]() |
| Centered padding | Maintain face position | Calculate symmetric padding offsets [deepface/modules/preprocessing.py:97-109]() |
| Dimension expansion | Match model expectations | Add batch dimension with `np.expand_dims()` [deepface/modules/preprocessing.py:116-117]() |
| Value normalization | Scale to [0, 1] | Divide by 255.0 [deepface/modules/preprocessing.py:119-120]() |

**Sources:** [deepface/modules/preprocessing.py:78-122]()

## Normalization Techniques

The `normalize_input()` function applies model-specific pixel value transformations. Each recognition model expects inputs preprocessed according to its training procedure.

### Normalization Methods

| Technique | Formula | Use Case | Model Requirements |
|-----------|---------|----------|-------------------|
| `base` | No transformation | Default, already normalized | Models expecting [0, 1] range |
| `raw` | Restore to [0, 255] | Raw pixel values | Models expecting uint8 input |
| `Facenet` | `(x - mean) / std` | Standardization | Facenet, Facenet512 models |
| `Facenet2018` | `x / 127.5 - 1` | Scale to [-1, 1] | Updated Facenet implementations |
| `VGGFace` | Channel-wise mean subtraction | VGG preprocessing | VGG-Face model |
| `VGGFace2` | Updated channel means | VGGFace2 preprocessing | VGGFace2 model |
| `ArcFace` | `(x - 127.5) / 128` | ArcFace preprocessing | ArcFace, Buffalo_L models |

**Sources:** [deepface/modules/preprocessing.py:20-75]()

### Normalization Implementation

```mermaid
flowchart TD
    Start["normalize_input(img, normalization)"]
    CheckBase{"normalization == 'base'?"}
    ReturnBase["Return img as-is"]
    
    Restore["Restore scale<br/>img *= 255"]
    
    CheckRaw{"normalization == 'raw'?"}
    ReturnRaw["Return restored pixels"]
    
    CheckFacenet{"normalization == 'Facenet'?"}
    Standardize["Calculate mean, std<br/>img = (img - mean) / std"]
    
    CheckFacenet2018{"normalization == 'Facenet2018'?"}
    ScaleToNeg1["img = img / 127.5 - 1"]
    
    CheckVGGFace{"normalization == 'VGGFace'?"}
    SubtractVGG["Subtract channel means<br/>R: 93.5940<br/>G: 104.7624<br/>B: 129.1863"]
    
    CheckVGGFace2{"normalization == 'VGGFace2'?"}
    SubtractVGG2["Subtract channel means<br/>R: 91.4953<br/>G: 103.8827<br/>B: 131.0912"]
    
    CheckArcFace{"normalization == 'ArcFace'?"}
    ArcFaceNorm["img = (img - 127.5) / 128"]
    
    Error["raise ValueError<br/>'unimplemented normalization'"]
    
    Start --> CheckBase
    CheckBase -->|Yes| ReturnBase
    CheckBase -->|No| Restore
    
    Restore --> CheckRaw
    CheckRaw -->|Yes| ReturnRaw
    CheckRaw -->|No| CheckFacenet
    
    CheckFacenet -->|Yes| Standardize
    CheckFacenet -->|No| CheckFacenet2018
    
    CheckFacenet2018 -->|Yes| ScaleToNeg1
    CheckFacenet2018 -->|No| CheckVGGFace
    
    CheckVGGFace -->|Yes| SubtractVGG
    CheckVGGFace -->|No| CheckVGGFace2
    
    CheckVGGFace2 -->|Yes| SubtractVGG2
    CheckVGGFace2 -->|No| CheckArcFace
    
    CheckArcFace -->|Yes| ArcFaceNorm
    CheckArcFace -->|No| Error
```

**Sources:** [deepface/modules/preprocessing.py:20-75]()

### Channel-Wise Mean Values

The VGGFace and VGGFace2 normalization techniques use pre-calculated channel means from their training datasets:

```python
# VGGFace (trained on VGGFace1 dataset)
img[..., 0] -= 93.5940   # Red channel
img[..., 1] -= 104.7624  # Green channel
img[..., 2] -= 129.1863  # Blue channel

# VGGFace2 (trained on VGGFace2 dataset)
img[..., 0] -= 91.4953   # Red channel
img[..., 1] -= 103.8827  # Green channel
img[..., 2] -= 131.0912  # Blue channel
```

**Sources:** [deepface/modules/preprocessing.py:54-64]()

## Integration with Face Processing Pipeline

Preprocessing operations are invoked at specific points in the face processing pipeline, immediately before model inference.

```mermaid
flowchart LR
    subgraph "Detection Phase"
        ExtractFaces["detection.extract_faces()"]
        DetectedFace["Detected face image<br/>RGB format, [0, 1] range"]
    end
    
    subgraph "Preprocessing Phase"
        BGRConvert["Convert RGB to BGR<br/>img[:, :, ::-1]"]
        ResizeOp["preprocessing.resize_image()<br/>Match model input_shape"]
        NormalizeOp["preprocessing.normalize_input()<br/>Apply normalization technique"]
    end
    
    subgraph "Model Inference"
        BatchArray["Batch images<br/>np.concatenate()"]
        ModelForward["model.forward(batch)"]
        Embeddings["Output embeddings"]
    end
    
    ExtractFaces --> DetectedFace
    DetectedFace --> BGRConvert
    BGRConvert --> ResizeOp
    ResizeOp --> NormalizeOp
    NormalizeOp --> BatchArray
    BatchArray --> ModelForward
    ModelForward --> Embeddings
```

**Sources:** [deepface/modules/representation.py:170-197]()

### Usage in Face Representation

The `represent()` function demonstrates the preprocessing sequence:

1. **Face extraction** returns RGB images normalized to [0, 1] range [deepface/modules/representation.py:123-135]()
2. **Color conversion** from RGB to BGR for model compatibility [deepface/modules/representation.py:172-173]()
3. **Resize** to model's expected `input_shape` [deepface/modules/representation.py:179-183]()
4. **Normalize** using specified technique [deepface/modules/representation.py:186]()
5. **Batch processing** via concatenation [deepface/modules/representation.py:194]()

**Sources:** [deepface/modules/representation.py:166-197]()

### Usage in Demographic Analysis

The `analyze()` function follows a similar pattern but uses fixed target size:

```python
# RGB to BGR conversion
img_content = img_content[:, :, ::-1]

# Resize to 224x224 for demographic models
img_content = preprocessing.resize_image(img=img_content, target_size=(224, 224))
```

**Sources:** [deepface/modules/demography.py:174-178]()

## Model-Specific Requirements

Different models require different preprocessing configurations. The table below maps models to their expected preprocessing:

| Model | Input Shape | Normalization | Notes |
|-------|-------------|---------------|-------|
| VGG-Face | (224, 224, 3) | `VGGFace` | Channel-wise mean subtraction |
| Facenet | (160, 160, 3) | `Facenet` | Standardization (mean/std) |
| Facenet512 | (160, 160, 3) | `Facenet` | Same as Facenet |
| OpenFace | (96, 96, 3) | `Facenet` | Standardization |
| DeepFace | (152, 152, 3) | `base` | No additional normalization |
| DeepID | (47, 55, 3) | `base` | Non-square input shape |
| Dlib | (150, 150, 3) | `base` | No additional normalization |
| ArcFace | (112, 112, 3) | `ArcFace` | Subtract 127.5, divide by 128 |
| SFace | (112, 112, 3) | `base` | No additional normalization |
| GhostFaceNet | (112, 112, 3) | `base` | No additional normalization |
| Buffalo_L | (112, 112, 3) | `ArcFace` | Same as ArcFace |

**Sources:** [deepface/modules/preprocessing.py:20-75](), [deepface/modules/representation.py:179-186]()

## Initial Face Normalization

Before preprocessing operations, the `extract_faces()` function applies an initial normalization step that scales pixel values to [0, 1] range:

```python
if normalize_face:
    current_img = current_img / 255  # normalize input in [0, 1]
```

This initial normalization provides a consistent starting point for subsequent model-specific normalization techniques. The `normalize_input()` function then either:
- Returns the image as-is (for `normalization="base"`)
- Restores to [0, 255] range and applies model-specific transformations (for other techniques)

**Sources:** [deepface/modules/detection.py:197-198](), [deepface/modules/preprocessing.py:38-40]()

## Preprocessing in Different Operations

### Verification Pipeline

The verification process uses preprocessing through the `represent()` function:

```mermaid
flowchart TD
    Verify["verification.verify()"]
    ExtractEmbed["__extract_faces_and_embeddings()"]
    DetectFaces["detection.extract_faces()"]
    RepresentFace["representation.represent()<br/>detector_backend='skip'"]
    Preprocess["preprocessing operations<br/>resize + normalize"]
    Embedding["Model inference<br/>Generate embedding"]
    
    Verify --> ExtractEmbed
    ExtractEmbed --> DetectFaces
    DetectFaces --> RepresentFace
    RepresentFace --> Preprocess
    Preprocess --> Embedding
```

**Sources:** [deepface/modules/verification.py:243-293]()

### Recognition Pipeline

The recognition (find) operation also uses preprocessing for database embeddings and query images:

```mermaid
flowchart TD
    Find["recognition.find()"]
    BuildDB["__find_bulk_embeddings()<br/>Build database embeddings"]
    ExtractQuery["detection.extract_faces()<br/>Extract query faces"]
    RepresentDB["representation.represent()<br/>Process database images"]
    RepresentQuery["representation.represent()<br/>Process query image"]
    PreprocessDB["preprocessing operations<br/>Database images"]
    PreprocessQuery["preprocessing operations<br/>Query image"]
    CompareEmbed["Compare embeddings<br/>verification.find_distance()"]
    
    Find --> BuildDB
    Find --> ExtractQuery
    BuildDB --> RepresentDB
    RepresentDB --> PreprocessDB
    ExtractQuery --> RepresentQuery
    RepresentQuery --> PreprocessQuery
    PreprocessDB --> CompareEmbed
    PreprocessQuery --> CompareEmbed
```

**Sources:** [deepface/modules/recognition.py:257-267](), [deepface/modules/recognition.py:330-339]()

## Error Handling

The preprocessing module includes validation for normalization techniques:

```python
if normalization not in ["base", "raw", "Facenet", "Facenet2018", 
                         "VGGFace", "VGGFace2", "ArcFace"]:
    raise ValueError(f"unimplemented normalization type - {normalization}")
```

If an unsupported normalization technique is specified, the function raises a `ValueError` with a descriptive message.

**Sources:** [deepface/modules/preprocessing.py:73]()

## Performance Considerations

### Aspect Ratio Preservation

Maintaining aspect ratio during resize prevents face distortion but introduces black padding. This padding does not negatively impact model performance as models are trained to handle such variations.

### Batch Processing

The preprocessing pipeline supports batch processing by accumulating preprocessed images in a list and concatenating them before model inference:

```python
batch_images.append(img)  # Accumulate preprocessed images
batch_images_np = np.concatenate(batch_images, axis=0)  # Create batch
embeddings = model.forward(batch_images_np)  # Process batch
```

**Sources:** [deepface/modules/representation.py:188-197]()

### Memory Management

The resize operation uses `cv2.resize()` and `np.pad()` which create new arrays rather than modifying in-place. For large batches, this can increase memory usage. The implementation does not explicitly address this, assuming modern systems have sufficient memory for typical face recognition workloads.

**Sources:** [deepface/modules/preprocessing.py:78-122]()

---

# Page: Core Functionality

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

# Page: Face Verification

# Face Verification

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



Face verification is a 1:1 comparison that determines whether two facial images represent the same person or different individuals. The `verify()` function in [deepface/modules/verification.py:27-240]() converts facial images to vectors (embeddings), calculates similarity distances, and produces both a binary classification (verified/not verified) and a probabilistic confidence score. For 1:N database search functionality, see page 4.2 (Face Recognition).

## Verification Workflow

The verification process extracts embeddings from two input images, computes distance between them, and produces a verification decision with confidence score.

### Core Verification Pipeline

```mermaid
graph TD
    Input1["img1_path<br/>(str, ndarray, or List[float])"] --> ExtractFunc1["extract_embeddings_and_facial_areas()"]
    Input2["img2_path<br/>(str, ndarray, or List[float])"] --> ExtractFunc2["extract_embeddings_and_facial_areas()"]
    
    ExtractFunc1 --> CheckType1{"isinstance(img_path, list)?"}
    CheckType1 -->|Yes| PreCalc1["Pre-calculated embedding<br/>Validate dimensions"]
    CheckType1 -->|No| ProcessImg1["__extract_faces_and_embeddings()"]
    
    ExtractFunc2 --> CheckType2{"isinstance(img_path, list)?"}
    CheckType2 -->|Yes| PreCalc2["Pre-calculated embedding<br/>Validate dimensions"]
    CheckType2 -->|No| ProcessImg2["__extract_faces_and_embeddings()"]
    
    ProcessImg1 --> DetectFaces1["detection.extract_faces()"]
    DetectFaces1 --> Represent1["representation.represent()"]
    
    ProcessImg2 --> DetectFaces2["detection.extract_faces()"]
    DetectFaces2 --> Represent2["representation.represent()"]
    
    PreCalc1 --> Embeddings1["img1_embeddings<br/>img1_facial_areas"]
    Represent1 --> Embeddings1
    
    PreCalc2 --> Embeddings2["img2_embeddings<br/>img2_facial_areas"]
    Represent2 --> Embeddings2
    
    Embeddings1 --> PairLoop["For each face pair"]
    Embeddings2 --> PairLoop
    
    PairLoop --> CalcDist["find_distance()<br/>(distance_metric)"]
    CalcDist --> MinDist["Track minimum distance<br/>and face pair indices"]
    
    MinDist --> GetThreshold["find_threshold()<br/>(model_name, distance_metric)"]
    GetThreshold --> Classify["distance <= threshold"]
    
    Classify --> CalcConf["find_confidence()<br/>(distance, model_name, metric, verified)"]
    CalcConf --> BuildResult["Build result dict:<br/>verified, distance, threshold,<br/>confidence, facial_areas, time"]
    
    BuildResult --> Return["Return Dict[str, Any]"]
```

**Sources:** [deepface/modules/verification.py:27-240](), [deepface/modules/verification.py:133-197](), [deepface/modules/verification.py:199-224]()

### Multiple Face Handling

When either input image contains multiple faces, the function compares all possible face pairs and selects the pair with minimum distance. This ensures the best match is found when images contain multiple people.

```python
# From verification.py lines 202-209
min_distance, min_idx, min_idy = float("inf"), None, None
for idx, img1_embedding in enumerate(img1_embeddings):
    for idy, img2_embedding in enumerate(img2_embeddings):
        distance = find_distance(img1_embedding, img2_embedding, distance_metric)
        if distance < min_distance:
            min_distance, min_idx, min_idy = distance, idx, idy
```

**Sources:** [deepface/modules/verification.py:202-209]()

### Distance Calculation Architecture  

```mermaid
graph TD
    FindDist["find_distance()"] --> CheckMetric{"distance_metric"}
    
    CheckMetric -->|"cosine"| Cosine["find_cosine_distance()"]
    CheckMetric -->|"euclidean"| Euclidean["find_euclidean_distance()"]
    CheckMetric -->|"euclidean_l2"| EuclideanL2["l2_normalize()<br/>find_euclidean_distance()"]
    CheckMetric -->|"angular"| Angular["find_angular_distance()"]
    
    Cosine --> CalcCos["1 - dot(a, b) / (norm(a) * norm(b))"]
    Euclidean --> CalcEuc["np.linalg.norm(a - b)"]
    EuclideanL2 --> NormalizeStep["axis = None if 1D else 1<br/>normalized_alpha = l2_normalize(alpha, axis)<br/>normalized_beta = l2_normalize(beta, axis)"]
    Angular --> CalcAng["np.arccos(similarity) / np.pi"]
    
    NormalizeStep --> CalcEucL2["np.linalg.norm(norm_a - norm_b)"]
    
    CalcCos --> Round["np.round(distance, 6)"]
    CalcEuc --> Round
    CalcEucL2 --> Round
    CalcAng --> Round
    
    Round --> Return["Return np.float64 or NDArray"]
```

All distance functions support both single embeddings (1D arrays) and batch processing (2D arrays) for efficient computation. Batch processing returns an (M, N) distance matrix for M test embeddings and N source embeddings.

**Sources:** [deepface/modules/verification.py:433-474](), [deepface/modules/verification.py:296-331](), [deepface/modules/verification.py:377-411](), [deepface/modules/verification.py:467-471](), [deepface/modules/verification.py:334-374]()

## Distance Metrics

DeepFace supports four distance metrics for measuring similarity between facial embeddings. Lower distance values indicate higher similarity.

| Metric | Function | Implementation | Characteristics |
|--------|----------|----------------|-----------------|
| `cosine` | `find_cosine_distance()` | `1 - (a·b)/(‖a‖ ‖b‖)` | Range [0, 2]. Insensitive to vector magnitude, measures angle between embeddings. Most commonly used. |
| `euclidean` | `find_euclidean_distance()` | `‖a - b‖` | Absolute distance in embedding space. Sensitive to vector magnitude. |
| `euclidean_l2` | `l2_normalize()` + `find_euclidean_distance()` | `‖norm(a) - norm(b)‖` | Euclidean distance on L2-normalized embeddings. Combines benefits of both approaches. |
| `angular` | `find_angular_distance()` | `arccos(similarity)/π` | Range [0, 1]. Represents angle between vectors normalized by π. |

### Batch Processing Support

All distance functions handle both single and batch comparisons:
- **Single**: 1D arrays → returns `np.float64`
- **Batch**: 2D arrays (M, D) vs (N, D) → returns `NDArray` of shape (M, N)

Batch processing is used in the `find_batched()` function in the recognition module for efficient database searches.

**Sources:** [deepface/modules/verification.py:433-474](), [deepface/modules/verification.py:296-331](), [deepface/modules/verification.py:377-411](), [deepface/modules/verification.py:334-374](), [deepface/modules/verification.py:414-430]()

## Threshold Determination

Verification decisions use pre-tuned thresholds retrieved via `find_threshold(model_name, distance_metric)`. These thresholds are stored in [deepface/config/threshold.py]() and are empirically determined based on model performance on benchmark datasets.

### Threshold Retrieval

```python
# From verification.py lines 477-499
def find_threshold(model_name: str, distance_metric: str) -> float:
    """
    Retrieve pre-tuned threshold values for a model and distance metric pair
    Returns:
        threshold (float): Distances less than this threshold classify as same person
    """
    if thresholds.get(model_name) is None:
        raise ValueError(f"Model {model_name} is not supported.")
    
    threshold = thresholds.get(model_name, {}).get(distance_metric)
    
    if threshold is None:
        raise ValueError(
            f"Distance metric {distance_metric} is not available for model {model_name}."
        )
    
    return threshold
```

### Sample Threshold Values

| Model | Cosine | Euclidean | Euclidean L2 | Angular |
|-------|--------|-----------|--------------|---------|
| VGG-Face | 0.68 | 1.17 | 1.17 | 0.39 |
| Facenet | 0.40 | 10.0 | 0.80 | 0.33 |
| ArcFace | 0.68 | 4.15 | 1.13 | 0.45 |
| Dlib | 0.07 | 0.60 | 0.60 | 0.40 |

Distances **below** the threshold indicate the same person (verified = True). The `threshold` parameter in `verify()` allows custom thresholds to override these defaults.

**Sources:** [deepface/modules/verification.py:477-499](), [deepface/config/threshold.py]()

## Confidence Scores

Beyond binary verification, DeepFace provides probabilistic confidence scores using a logistic regression model trained on distance distributions. Confidence scores provide a softer measure of certainty than binary classification.

### Confidence Calculation

```mermaid
graph TD
    Input["distance, model_name,<br/>distance_metric, verified"] --> GetConfig["Load config from<br/>deepface.config.confidence"]
    
    GetConfig --> CheckDist{"distance <= 0?"}
    CheckDist -->|Yes| Return100["Return 100 if verified<br/>else 0"]
    CheckDist -->|No| HasConfig{"Config exists?"}
    
    HasConfig -->|No| DefaultConf["Return 51 if verified<br/>else 49"]
    HasConfig -->|Yes| ExtractParams["Extract w, b, normalizer,<br/>denorm_max/min_true/false"]
    
    ExtractParams --> Normalize["if normalizer > 1:<br/>distance = distance / normalizer"]
    Normalize --> Logistic["z = w * distance + b<br/>confidence = 100 * sigmoid(z)"]
    
    Logistic --> Redistribute{"verified?"}
    Redistribute -->|True| MapTrue["Map to [51, 100] range<br/>using denorm_min_true, denorm_max_true"]
    Redistribute -->|False| MapFalse["Map to [0, 49] range<br/>using denorm_min_false, denorm_max_false"]
    
    MapTrue --> Clamp["Clamp to [51, 100]"]
    MapFalse --> Clamp2["Clamp to [0, 49]"]
    
    Clamp --> Round["round(confidence, 2)"]
    Clamp2 --> Round
    Round --> Return["Return float"]
```

**Sources:** [deepface/modules/verification.py:525-604](), [deepface/modules/verification.py:502-522]()

### Confidence Interpretation

The confidence score is a percentage between 0 and 100:

- **Same person (verified=True)**: Confidence ranges from **51-100%**
  - Higher values indicate stronger certainty the faces match
  - 51% represents borderline same person classification
  
- **Different persons (verified=False)**: Confidence ranges from **0-49%**
  - Lower values indicate stronger certainty the faces don't match
  - 49% represents borderline different person classification

### Confidence Parameters

The sigmoid transformation parameters (w, b, normalizer) are stored in [deepface/config/confidence.py]() and are model-specific and metric-specific. These were calculated in [experiments/distance-to-confidence.ipynb]().

```python
# Example confidence config structure
confidences = {
    "VGG-Face": {
        "cosine": {
            "w": -12.5,
            "b": 8.5,
            "normalizer": 1,
            "denorm_max_true": 98.0,
            "denorm_min_true": 51.0,
            "denorm_max_false": 49.0,
            "denorm_min_false": 2.0
        }
    }
}
```

The denormalization parameters ensure that confidence scores are properly distributed within the appropriate range (51-100 for same person, 0-49 for different persons).

**Sources:** [deepface/modules/verification.py:525-604](), [deepface/config/confidence.py]()

## Input and Output Formats

### Supported Input Types

The `verify()` function accepts multiple input formats for both `img1_path` and `img2_path`:

| Input Type | Format | Example |
|------------|--------|---------|
| File path | `str` | `"/path/to/image.jpg"` |
| NumPy array | `NDArray[Any]` (BGR) | `img = cv2.imread("image.jpg")` |
| Base64 string | `str` | `"data:image/jpeg;base64,/9j/4AAQ..."` |
| File-like object | `IO[bytes]` | `open("image.jpg", "rb")` |
| Pre-calculated embedding | `List[float]` | `[0.123, -0.456, ...]` (must match model dimensions) |

### Pre-calculated Embeddings

When passing pre-calculated embeddings as `List[float]`:

```python
# From verification.py lines 159-179
if isinstance(img_path, list):
    # Validate all items are float or int
    if not all(isinstance(dim, (float, int)) for dim in img_path):
        raise DataTypeError("When passing img_path as a list, ensure all items are float.")
    
    # Check dimension match
    if len(img_path) != dims:
        raise DimensionMismatchError(
            f"embeddings of {model_name} should have {dims} dimensions, "
            f"but input has {len(img_path)} dimensions"
        )
    
    img_embeddings = [img_path]
    img_facial_areas = [no_facial_area]
```

This allows skipping face detection and embedding extraction when embeddings are already computed.

### Verification Result Structure

```python
result = {
    "verified": bool,              # True if same person, False otherwise
    "distance": float,             # Calculated distance value
    "threshold": float,            # Threshold used for decision
    "confidence": float,           # Confidence score (0-100)
    "model": str,                  # Recognition model name (e.g., "VGG-Face")
    "detector_backend": str,       # Face detector used (e.g., "opencv")
    "similarity_metric": str,      # Distance metric (e.g., "cosine")
    "facial_areas": {              # Detected face regions
        "img1": {
            "x": int, "y": int, "w": int, "h": int,
            "left_eye": Optional[Tuple[int, int]],
            "right_eye": Optional[Tuple[int, int]]
        },
        "img2": {
            "x": int, "y": int, "w": int, "h": int,
            "left_eye": Optional[Tuple[int, int]],
            "right_eye": Optional[Tuple[int, int]]
        }
    },
    "time": float                  # Processing time in seconds
}
```

**Sources:** [deepface/modules/verification.py:88-114](), [deepface/modules/verification.py:228-238](), [deepface/modules/verification.py:159-182]()

## Integration with Core Modules

### Model and Detection Integration

```mermaid
graph LR
    Verify["verify()"] --> BuildModel["modeling.build_model()"]
    Verify --> ExtractFaces["detection.extract_faces()"]
    Verify --> GetRepresentation["representation.represent()"]
    
    BuildModel --> FacialRecognition["FacialRecognition model"]
    ExtractFaces --> FaceRegions["Face regions and coordinates"]
    GetRepresentation --> Embeddings["Facial embeddings"]
    
    FacialRecognition --> ModelDims["model.output_shape"]
    FaceRegions --> FacialAreas["facial_areas in result"]
    Embeddings --> DistanceCalc["Distance calculation"]
```

The verification module orchestrates multiple core DeepFace components:

- **Modeling module**: Builds facial recognition models via `modeling.build_model()`
- **Detection module**: Extracts faces using `detection.extract_faces()`  
- **Representation module**: Generates embeddings via `representation.represent()`

### Error Handling and Edge Cases

The verification process handles several edge cases:

- **No face detected**: Controlled by `enforce_detection` parameter
- **Multiple faces**: Compares all face pairs and returns minimum distance
- **Invalid embeddings**: Validates dimension compatibility with selected model
- **Anti-spoofing**: Optional spoof detection during face extraction

**Sources:** [deepface/modules/verification.py:103-106](), [deepface/modules/verification.py:167-179](), [deepface/modules/verification.py:185-191](), [deepface/modules/verification.py:235-261]()

---

# Page: Face Recognition

# Face Recognition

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



This page describes the file-based face recognition functionality in DeepFace using the `find` function, which identifies individuals against a directory of images. This is a **stateful** approach that maintains a pickle file database. For **stateless** database-backed recognition using PostgreSQL, MongoDB, or vector databases, see [Database Integration (Page 5)](#5).

For 1:1 face comparison, see [Face Verification (Page 4.1)](#4.1).

## 1. Overview

The `find` function implements 1:N face recognition by comparing query faces against a directory of image files. It maintains a pickle-based datastore that caches facial embeddings to avoid re-processing images on subsequent calls.

**Key Characteristics:**
- **Stateful**: Maintains a `.pkl` file in `db_path` containing cached embeddings
- **File-based**: Works with a directory of image files, not a database
- **Automatic refresh**: Detects new, removed, or modified images
- **Security**: Supports LightDSA cryptographic signatures to prevent pickle tampering
- **Batch optimization**: Optional batched processing for large databases

The recognition process:
1. `detection.extract_faces()` detects faces in the input image
2. `representation.represent()` generates embeddings for detected faces
3. `verification.find_distance()` calculates distances to all database embeddings
4. `verification.find_threshold()` filters results based on model-specific thresholds
5. Returns sorted matches as `pd.DataFrame` objects

```mermaid
flowchart TD
    Input["img_path<br/>(query image)"] --> LoadDB["__load_representations()"]
    DBPath["db_path<br/>(image directory)"] --> CheckPKL{"datastore_path.pkl<br/>exists?"}
    
    CheckPKL -->|No| CreatePKL["__save_representations()<br/>empty list"]
    CheckPKL -->|Yes| LoadDB
    
    CreatePKL --> LoadDB
    LoadDB --> VerifySig["__verify_signature()<br/>LightDSA check"]
    VerifySig --> PickleLoad["pickle.load(f)"]
    
    PickleLoad --> RefreshCheck{"refresh_database?"}
    RefreshCheck -->|Yes| ScanDir["image_utils.yield_images()"]
    ScanDir --> CompareHash["Compare image hashes"]
    CompareHash --> FindNew["Detect new/replaced images"]
    FindNew --> BulkEmbed["__find_bulk_embeddings()"]
    BulkEmbed --> SaveDB["__save_representations()"]
    SaveDB --> SignDB["__sign_datastore()<br/>LightDSA sign"]
    
    RefreshCheck -->|No| QueryFaces
    SignDB --> QueryFaces
    
    QueryFaces["detection.extract_faces()<br/>on img_path"] --> GenEmbed["representation.represent()<br/>query embeddings"]
    
    GenEmbed --> CalcDist["verification.find_distance()<br/>pairwise distances"]
    PickleLoad --> CalcDist
    
    CalcDist --> GetThresh["verification.find_threshold()"]
    GetThresh --> Filter["Filter by threshold<br/>sort by distance"]
    Filter --> Results["List[pd.DataFrame]<br/>or List[List[Dict]]"]
    
    style VerifySig fill:#f9f9f9
    style SignDB fill:#f9f9f9
    style Results fill:#e1f5e1
```

**Diagram: File-Based Face Recognition Flow**

This diagram shows the complete flow from input to results, highlighting the pickle-based storage, LightDSA security, and the refresh mechanism.

Sources: [deepface/modules/recognition.py:31-411](), [deepface/modules/recognition.py:697-743](), [deepface/modules/recognition.py:769-807]()

## 2. Core Functionality

The primary function for face recognition is `DeepFace.find()`, which identifies individuals in a database by comparing their facial embeddings with the embedding of a query face.

### 2.1. The `find()` Function

The `find()` function serves as the main entry point for face recognition tasks. It takes an input image and compares it against a database of facial embeddings to find potential matches.

```mermaid
sequenceDiagram
    participant User
    participant find as "recognition.find()"
    participant extract_faces as "detection.extract_faces()"
    participant represent as "representation.represent()"
    participant find_distance as "verification.find_distance()"
    participant pickle_file as "datastore_path.pkl"
    
    User->>find: "find(img_path, db_path, model_name, distance_metric)"
    
    find->>pickle_file: "os.path.exists(datastore_path)"
    alt datastore_path not exists
        find->>pickle_file: "pickle.dump([], f)"
    end
    
    find->>pickle_file: "pickle.load(f)"
    pickle_file-->>find: "representations[]"
    
    alt refresh_database=True
        find->>find: "image_utils.yield_images(db_path)"
        alt new_images found
            find->>find: "__find_bulk_embeddings(new_images)"
            find->>extract_faces: "extract_faces(employee, detector_backend)"
            extract_faces-->>find: "img_objs[]"
            find->>represent: "represent(img_content, model_name)"
            represent-->>find: "embedding_obj[0]['embedding']"
            find->>pickle_file: "pickle.dump(representations, f)"
        end
    end
    
    find->>extract_faces: "extract_faces(img_path, detector_backend)"
    extract_faces-->>find: "source_objs[]"
    
    loop For each source_obj
        find->>represent: "represent(source_img, model_name)"
        represent-->>find: "target_representation"
        
        find->>find_distance: "find_distance(source_repr, target_repr, distance_metric)"
        find_distance-->>find: "distances[]"
        
        find->>find: "verification.find_threshold(model_name, distance_metric)"
        
        find->>find: "result_df[distance <= threshold]"
        find->>find: "result_df.sort_values(by=['distance'])"
    end
    
    find-->>User: "List[pd.DataFrame]"
```

**Diagram: Face Recognition Sequence with Code Entities**

Sources: [deepface/modules/recognition.py:20-345](), [deepface/modules/recognition.py:348-446](), [deepface/modules/verification.py:392-433]()

### 2.2. Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `img_path` | str or np.ndarray or IO[bytes] | - | Query image path, numpy array (BGR), or file object |
| `db_path` | str | - | Directory path containing database images |
| `model_name` | str | "VGG-Face" | Face recognition model (VGG-Face, Facenet, ArcFace, etc.) |
| `distance_metric` | str | "cosine" | Distance metric: cosine, euclidean, euclidean_l2, angular |
| `enforce_detection` | bool | True | Raise exception if no face detected |
| `detector_backend` | str | "opencv" | Face detector: opencv, retinaface, mtcnn, ssd, etc. |
| `align` | bool | True | Enable face alignment based on eye positions |
| `similarity_search` | bool | False | If True, return similar faces instead of identity verification |
| `k` | int | None | Limit results to top-k matches |
| `expand_percentage` | int | 0 | Expand detected facial area by percentage |
| `threshold` | float | None | Custom threshold (uses model defaults if None) |
| `normalization` | str | "base" | Preprocessing: base, raw, Facenet, VGGFace, ArcFace |
| `refresh_database` | bool | True | Sync pickle file with directory changes |
| `anti_spoofing` | bool | False | Enable liveness detection |
| `batched` | bool | False | Use `find_batched()` for large-scale processing |
| `credentials` | LightDSA or dict | None | Cryptographic keys for signing/verifying pickle file |

**New in Recent Versions:**
- `credentials`: Addresses pickle security by signing the datastore file with LightDSA
- `batched`: Optimizes processing with vectorized NumPy operations

Sources: [deepface/modules/recognition.py:31-146](), [deepface/DeepFace.py:281-417]()

## 3. Pickle-Based Database Management

The `find` function maintains a pickle file that caches facial embeddings for images in `db_path`. This stateful approach avoids re-processing unchanged images.

### 3.1. Datastore File Structure

The pickle filename encodes the configuration to ensure embeddings match the current settings:

```
ds_model_{model_name}_detector_{detector_backend}_{aligned|unaligned}_normalization_{normalization}_expand_{expand_percentage}.pkl
```

**Example:**
```
ds_model_vggface_detector_opencv_aligned_normalization_base_expand_0.pkl
```

The file contains a `List[Dict[str, Any]]` where each dictionary represents one face:

| Key | Type | Description |
|-----|------|-------------|
| `identity` | str | Full path to the source image file |
| `hash` | str | SHA-256 hash of image content (detects modifications) |
| `embedding` | List[float] or None | Facial embedding vector (None if no face detected) |
| `target_x` | int | Face bounding box x-coordinate |
| `target_y` | int | Face bounding box y-coordinate |
| `target_w` | int | Face bounding box width |
| `target_h` | int | Face bounding box height |

**Code Reference:**
- Filename construction: [deepface/modules/recognition.py:157-171]()
- Required columns validation: [deepface/modules/recognition.py:177-201]()

```mermaid
classDiagram
    class DatastoreFile {
        +str datastore_path
        +str file_name
        +os.path.join(db_path, file_name)
        +pickle.dump(representations, f)
        +pickle.load(f) representations
    }
    
    class RepresentationsList {
        +List~RepresentationDict~ []
        +validated by df_cols
    }
    
    class RepresentationDict {
        +str identity
        +str hash
        +List~float~ embedding
        +int target_x
        +int target_y
        +int target_w
        +int target_h
    }
    
    class LightDSASignature {
        +str datastore_path.ldsa
        +__sign_datastore()
        +__verify_signature()
        +LightDSA dsa.sign(message)
        +dsa.verify(message, signature)
    }
    
    DatastoreFile "1" *-- "1" RepresentationsList : contains
    RepresentationsList "1" o-- "*" RepresentationDict : entries
    DatastoreFile "1" -- "0..1" LightDSASignature : optional security
```

**Diagram: Pickle Database Structure**

The datastore is a pickled list of dictionaries. An optional `.ldsa` file contains a cryptographic signature to verify integrity.

Sources: [deepface/modules/recognition.py:157-201](), [deepface/modules/recognition.py:697-715](), [deepface/modules/recognition.py:769-807]()

### 3.2. Database Refresh and Synchronization

When `refresh_database=True` (default), the system synchronizes the pickle file with the image directory:

**Detection of Changes:**
1. **New Images**: Present in directory but not in pickle → compute embeddings
2. **Old Images**: Present in pickle but not in directory → remove from pickle
3. **Replaced Images**: Same path but different `image_utils.find_image_hash()` → recompute

**Process:**
- `image_utils.yield_images(db_path)` scans for image files
- Compare against `pickled_images` set from existing representations
- `image_utils.find_image_hash(identity)` detects content changes
- `__find_bulk_embeddings()` processes new/replaced images in batch
- `__save_representations()` writes updated pickle and signature

**When to Use `refresh_database=False`:**
- Database is stable and unchanged
- Faster execution (skips directory scan and hash checking)
- Use with caution: changes to image files will be ignored

```mermaid
flowchart TD
    Start["find() called"] --> LoadPKL["__load_representations()<br/>pickle.load(f)"]
    LoadPKL --> CheckRefresh{"refresh_database?"}
    
    CheckRefresh -->|No| SkipSync["Skip synchronization"]
    CheckRefresh -->|Yes| ScanDir["storage_images = set()<br/>image_utils.yield_images(db_path)"]
    
    ScanDir --> CheckEmpty{"len(storage_images) == 0?"}
    CheckEmpty -->|Yes| RaiseEmpty["raise EmptyDatasource"]
    CheckEmpty -->|No| BuildSets
    
    BuildSets["pickled_images = set()<br/>{rep['identity'] for rep in representations}"] --> CalcDiff
    
    CalcDiff["new_images = storage - pickled<br/>old_images = pickled - storage"] --> HashCheck
    
    HashCheck["For each existing image:<br/>compare image_utils.find_image_hash()"] --> DetectReplaced["replaced_images = set()<br/>hash mismatches"]
    
    DetectReplaced --> UpdateSets["new_images += replaced<br/>old_images += replaced"]
    
    UpdateSets --> RemoveOld{"len(old_images) > 0?"}
    RemoveOld -->|Yes| FilterReps["representations = filter()<br/>exclude old_images"]
    RemoveOld -->|No| AddNew
    FilterReps --> SetFlag["must_save_pickle = True"]
    
    SetFlag --> AddNew
    AddNew{"len(new_images) > 0?"}
    AddNew -->|Yes| BulkEmbed["__find_bulk_embeddings()<br/>tqdm progress bar"]
    AddNew -->|No| CheckSave
    
    BulkEmbed --> AppendReps["representations += new_embeddings"]
    AppendReps --> SetFlag2["must_save_pickle = True"]
    
    SetFlag2 --> CheckSave
    CheckSave{"must_save_pickle?"}
    CheckSave -->|Yes| SaveDB["__save_representations()<br/>pickle.dump + __sign_datastore()"]
    CheckSave -->|No| Proceed
    
    SaveDB --> Proceed["Proceed with face matching"]
    SkipSync --> Proceed
    
    style RaiseEmpty fill:#ffe1e1
    style SaveDB fill:#e1f5e1
```

**Diagram: Database Refresh and Synchronization Process**

The refresh mechanism ensures the pickle file stays synchronized with the image directory, detecting additions, deletions, and modifications.

Sources: [deepface/modules/recognition.py:203-274](), [deepface/modules/recognition.py:414-515]()

## 4. Face Matching Process

After loading/refreshing the database, the system matches query faces against stored embeddings.

### 4.1. Query Face Extraction

The query image is processed to extract face embeddings:

```mermaid
flowchart LR
    ImgPath["img_path"] --> ExtractFaces["detection.extract_faces()<br/>detector_backend, align,<br/>expand_percentage, anti_spoofing"]
    
    ExtractFaces --> SourceObjs["source_objs[]<br/>List[Dict[str, Any]]"]
    
    SourceObjs --> CheckSpoof{"anti_spoofing &<br/>is_real == False?"}
    CheckSpoof -->|Yes| RaiseSpoof["raise SpoofDetected"]
    CheckSpoof -->|No| GetFace
    
    GetFace["source_img = source_obj['face']<br/>source_region = source_obj['facial_area']"] --> Represent["representation.represent()<br/>model_name, detector='skip',<br/>normalization"]
    
    Represent --> Embedding["target_representation<br/>List[float]"]
    
    style RaiseSpoof fill:#ffe1e1
```

**Diagram: Query Image Processing**

Sources: [deepface/modules/recognition.py:287-340]()

### 4.2. Bulk Embedding Extraction for Database

The `__find_bulk_embeddings()` function processes new database images efficiently:

```mermaid
flowchart TD
    Employees["employees: Set[str]<br/>image paths"] --> Loop["tqdm(employees)<br/>progress bar"]
    
    Loop --> HashImg["file_hash = image_utils.find_image_hash()"]
    HashImg --> TryDetect["Try: detection.extract_faces()"]
    
    TryDetect --> CheckObjs{"len(img_objs) == 0?"}
    CheckObjs -->|Yes| AddNull["Add representation with:<br/>embedding=None, target coords=0"]
    CheckObjs -->|No| LoopFaces["For each img_obj:"]
    
    LoopFaces --> GetContent["img_content = img_obj['face']<br/>img_region = img_obj['facial_area']"]
    GetContent --> RepresentFace["representation.represent()<br/>detector='skip'"]
    RepresentFace --> AddEmbed["Add representation with:<br/>embedding, region, hash"]
    
    AddNull --> NextImg["Next employee"]
    AddEmbed --> NextImg
    NextImg --> CheckDone{"More employees?"}
    CheckDone -->|Yes| Loop
    CheckDone -->|No| ReturnList["Return representations[]"]
    
    style AddNull fill:#fff9e1
```

**Diagram: Bulk Embedding Generation**

Key points:
- Uses `tqdm` for progress tracking
- Handles images with no detectable faces gracefully (sets `embedding=None`)
- Multiple faces per image are supported
- Each face becomes a separate representation entry

Sources: [deepface/modules/recognition.py:414-515]()

### 4.3. Distance Calculation and Filtering

For each detected face in the query image, distances are calculated to all database embeddings:

```mermaid
flowchart TD
    QueryEmbed["target_representation<br/>List[float]"] --> CreateDF["result_df = df.copy()<br/>pd.DataFrame(representations)"]
    
    CreateDF --> LoopDB["For each instance in df.iterrows():"]
    LoopDB --> GetSource["source_representation = instance['embedding']"]
    
    GetSource --> CheckNone{"source_representation<br/>is None?"}
    CheckNone -->|Yes| SetInf["distance = float('inf')<br/>confidence = 0.0"]
    CheckNone -->|No| CheckDims
    
    CheckDims["Check dimensions match"] --> CalcDist["verification.find_distance()<br/>source, target, distance_metric"]
    CalcDist --> CalcConf["verification.find_confidence()<br/>distance, model_name, distance_metric, verified"]
    
    SetInf --> Append["Append to distances[], confidences[]"]
    CalcConf --> Append
    
    Append --> NextDB{"More DB entries?"}
    NextDB -->|Yes| LoopDB
    NextDB -->|No| AddCols["result_df['distance'] = distances<br/>result_df['confidence'] = confidences"]
    
    AddCols --> GetThresh["pretuned_threshold = verification.find_threshold()<br/>target_threshold = threshold or pretuned"]
    
    GetThresh --> Filter{"similarity_search?"}
    Filter -->|No| FilterThresh["result_df = result_df[distance <= threshold]"]
    Filter -->|Yes| SkipFilter["Keep all results"]
    
    FilterThresh --> Sort["result_df.sort_values(by=['distance'], ascending=True)"]
    SkipFilter --> Sort
    
    Sort --> LimitK{"k is not None?"}
    LimitK -->|Yes| TakeTop["result_df = result_df.head(k)"]
    LimitK -->|No| ReturnDF["Return result_df"]
    TakeTop --> ReturnDF
    
    style ReturnDF fill:#e1f5e1
```

**Diagram: Distance Calculation and Result Filtering**

**Distance Metrics** (from `verification` module):
- `cosine`: 1 - (dot product / (norm_a * norm_b))
- `euclidean`: L2 norm of difference
- `euclidean_l2`: Euclidean on L2-normalized embeddings
- `angular`: arccos(similarity) / π

Sources: [deepface/modules/recognition.py:342-403](), [deepface/modules/verification.py:433-474](), [deepface/modules/verification.py:477-499]()

### 4.4. Batched Processing Optimization

When `batched=True`, the `find_batched()` function replaces the pandas DataFrame approach with vectorized NumPy operations for dramatic performance improvements on large databases:

```mermaid
flowchart TD
    Reps["representations[]<br/>List[Dict]"] --> BuildArrays["embeddings_list = []<br/>valid_mask_lst = []<br/>metadata = set()"]
    
    BuildArrays --> LoopReps["For each item in representations:"]
    LoopReps --> CheckEmb{"item['embedding']<br/>is not None?"}
    CheckEmb -->|Yes| AppendValid["embeddings_list.append(emb)<br/>valid_mask_lst.append(True)"]
    CheckEmb -->|No| AppendZeros["embeddings_list.append(zeros)<br/>valid_mask_lst.append(False)"]
    
    AppendValid --> NextRep["metadata.update(item.keys())"]
    AppendZeros --> NextRep
    NextRep --> CheckMore{"More reps?"}
    CheckMore -->|Yes| LoopReps
    CheckMore -->|No| CreateArrays
    
    CreateArrays["embeddings = np.array(embeddings_list)  # (N, D)<br/>valid_mask = np.array(valid_mask_lst)  # (N,)"] --> ProcessQuery
    
    QueryObjs["source_objs[]"] --> ProcessQuery["For each source_obj:<br/>generate target_embeddings"]
    ProcessQuery --> StackQuery["target_embeddings_np = np.array()  # (M, D)"]
    
    StackQuery --> VectorDist["distances = verification.find_distance(<br/>  embeddings,  # (N, D)<br/>  target_embeddings_np,  # (M, D)<br/>  distance_metric<br/>)  # Result: (M, N)"]
    
    VectorDist --> MaskInvalid["distances[:, ~valid_mask] = np.inf"]
    MaskInvalid --> FilterLoop["For i in range(M):"]
    
    FilterLoop --> Threshold["mask = distances[i] <= target_threshold"]
    Threshold --> ApplyFilter["filtered_data = {<br/>  key: value[mask] for key, value<br/>}"]
    
    ApplyFilter --> VectorSort["sorted_indices = np.argsort(filtered_data['distance'])"]
    VectorSort --> ReorderData["sorted_data = {<br/>  key: value[sorted_indices]<br/>}"]
    
    ReorderData --> BuildDicts["result_dicts = [<br/>  {key: sorted_data[key][i]}<br/>  for i in range(num_results)<br/>]"]
    
    BuildDicts --> ApplyK{"k is not None?"}
    ApplyK -->|Yes| TakeTopK["result_dicts = result_dicts[:k]"]
    ApplyK -->|No| AppendResult["resp_obj.append(result_dicts)"]
    TakeTopK --> AppendResult
    
    AppendResult --> NextQuery{"More queries?"}
    NextQuery -->|Yes| FilterLoop
    NextQuery -->|No| ReturnBatch["Return List[List[Dict[str, Any]]]"]
    
    style VectorDist fill:#e1f5ff
    style ReturnBatch fill:#e1f5e1
```

**Diagram: Batched Processing with Vectorized Operations**

**Performance Optimizations:**
- **Single distance computation**: `verification.find_distance()` computes all M×N distances at once
- **Vectorized masking**: `valid_mask` filters invalid embeddings without loops
- **NumPy sorting**: `np.argsort()` replaces pandas `sort_values()`
- **Return format**: Returns `List[List[Dict]]` instead of `List[pd.DataFrame]` for efficiency

**When to use `batched=True`:**
- Database has >1000 faces
- Query image contains multiple faces
- Performance is critical
- Trade-off: Returns dicts instead of DataFrames

Sources: [deepface/modules/recognition.py:518-694]()

## 5. Recognition Results

### 5.1. Return Format

**Standard Mode** (`batched=False`):
- Returns `List[pd.DataFrame]`
- One DataFrame per detected face in the query image
- Empty DataFrame if no matches found

**Batched Mode** (`batched=True`):
- Returns `List[List[Dict[str, Any]]]`
- One list of dictionaries per detected face
- Empty list if no matches found

### 5.2. Result Structure

Each result (DataFrame row or dictionary) contains:

| Column/Key | Type | Description |
|-----------|------|-------------|
| `identity` | str | Full path to matched database image |
| `hash` | str | SHA-256 hash of the database image |
| `target_x` | int | Face x-coordinate in database image |
| `target_y` | int | Face y-coordinate in database image |
| `target_w` | int | Face width in database image |
| `target_h` | int | Face height in database image |
| `source_x` | int | Face x-coordinate in query image |
| `source_y` | int | Face y-coordinate in query image |
| `source_w` | int | Face width in query image |
| `source_h` | int | Face height in query image |
| `threshold` | float | Matching threshold used |
| `distance` | float | Calculated similarity distance |
| `confidence` | float | Confidence score (0-100%) |

**Result Ordering:**
- Sorted by `distance` in ascending order (best matches first)
- Limited to top-k if `k` parameter specified
- Filtered by threshold unless `similarity_search=True`

**Example:**
```python
results = DeepFace.find(img_path="query.jpg", db_path="./database/")
# returns: List[pd.DataFrame]

for i, df in enumerate(results):
    print(f"Face {i}: Found {len(df)} matches")
    if len(df) > 0:
        best_match = df.iloc[0]
        print(f"  Identity: {best_match['identity']}")
        print(f"  Confidence: {best_match['confidence']:.2f}%")
```

Sources: [deepface/modules/recognition.py:116-145](), [deepface/modules/recognition.py:342-403]()

## 6. Security: LightDSA Pickle Signing

Pickle files are vulnerable to arbitrary code execution attacks. DeepFace addresses this with optional cryptographic signatures using the LightDSA library.

### 6.1. Why Pickle Signing?

**Security Risk**: 
- `pickle.load()` can execute arbitrary code
- Malicious `.pkl` files can compromise systems
- Attackers could modify datastore files

**LightDSA Solution**:
- Cryptographically signs the pickle file
- Verifies signature before loading
- Prevents tampering detection

### 6.2. Using Credentials

```python
from lightdsa import LightDSA

# Generate key pair
cs = LightDSA(algorithm_name="eddsa")

# Use with find()
results = DeepFace.find(
    img_path="query.jpg",
    db_path="./database/",
    credentials=cs  # or credentials={**cs.dsa.keys, "algorithm_name": "eddsa"}
)
```

**What Happens:**
1. `__save_representations()` calls `__sign_datastore()`
2. `__sign_datastore()` creates `.ldsa` file with signature
3. `__load_representations()` calls `__verify_signature()`
4. `__verify_signature()` reads `.ldsa` file and validates
5. Raises exception if signature invalid or missing

```mermaid
flowchart TD
    Save["__save_representations()"] --> DumpPKL["pickle.dump(representations, f)"]
    DumpPKL --> CheckCred{"credentials<br/>provided?"}
    
    CheckCred -->|No| SkipSign["Skip signing<br/>logger.debug()"]
    CheckCred -->|Yes| BuildDSA["__build_dsa(credentials)"]
    
    BuildDSA --> ReadPKL["with open(datastore_path, 'rb') as f:<br/>  data = f.read()"]
    ReadPKL --> Sign["signature = dsa.sign(message=data)"]
    Sign --> WriteLDSA["with open(datastore_path + '.ldsa', 'w') as f:<br/>  f.write(repr(signature))"]
    
    WriteLDSA --> Done["Datastore saved and signed"]
    SkipSign --> Done
    
    Load["__load_representations()"] --> Verify["__verify_signature()"]
    Verify --> CheckCredLoad{"credentials<br/>provided?"}
    
    CheckCredLoad -->|No| SkipVerify["Skip verification<br/>logger.debug()"]
    CheckCredLoad -->|Yes| BuildDSA2["__build_dsa(credentials)"]
    
    BuildDSA2 --> CheckLDSA{"datastore_path.ldsa<br/>exists?"}
    CheckLDSA -->|No| RaiseError["raise ValueError<br/>'Signature file not found'"]
    CheckLDSA -->|Yes| ReadSig["with open(.ldsa) as f:<br/>  signature = ast.literal_eval(f.read())"]
    
    ReadSig --> ReadData["with open(datastore_path, 'rb') as f:<br/>  data = f.read()"]
    ReadData --> VerifySig["verified = dsa.verify(<br/>  message=data,<br/>  signature=signature<br/>)"]
    
    VerifySig --> CheckValid{"verified?"}
    CheckValid -->|No| RaiseInvalid["raise ValueError<br/>'Invalid signature'"]
    CheckValid -->|Yes| LoadPKL["pickle.load(f)"]
    
    SkipVerify --> LoadPKL
    LoadPKL --> Return["return representations"]
    
    style RaiseError fill:#ffe1e1
    style RaiseInvalid fill:#ffe1e1
    style WriteLDSA fill:#e1f5e1
    style Return fill:#e1f5e1
```

**Diagram: LightDSA Signing and Verification Flow**

Sources: [deepface/modules/recognition.py:697-715](), [deepface/modules/recognition.py:718-742](), [deepface/modules/recognition.py:745-807]()

### 6.3. Supported Algorithms

LightDSA supports multiple signature algorithms:
- **EdDSA** (recommended): Fast, secure elliptic curve signatures
- **ECDSA**: Elliptic Curve Digital Signature Algorithm
- **RSA**: Traditional RSA signatures

See [LightDSA documentation](https://github.com/serengil/LightDSA) for details.

## 7. Integration with Other Components

The `recognition.find()` function integrates with multiple DeepFace modules:

```mermaid
flowchart TB
    Find["recognition.find()"] --> LoadReps["__load_representations()"]
    Find --> SaveReps["__save_representations()"]
    Find --> BulkEmbed["__find_bulk_embeddings()"]
    Find --> Batched["find_batched()"]
    
    LoadReps --> PickleLoad["pickle.load()"]
    LoadReps --> VerifySig["__verify_signature()"]
    SaveReps --> PickleDump["pickle.dump()"]
    SaveReps --> SignStore["__sign_datastore()"]
    
    VerifySig --> BuildDSA["__build_dsa()"]
    SignStore --> BuildDSA
    BuildDSA --> LightDSA["LightDSA library"]
    
    Find --> ExtractFaces["detection.extract_faces()"]
    BulkEmbed --> ExtractFaces
    
    Find --> Represent["representation.represent()"]
    BulkEmbed --> Represent
    Batched --> Represent
    
    Represent --> BuildModel["modeling.build_model()"]
    Represent --> Preprocess["preprocessing.resize_image()<br/>preprocessing.normalize_input()"]
    
    Find --> FindDistance["verification.find_distance()"]
    Batched --> FindDistance
    
    Find --> FindThreshold["verification.find_threshold()"]
    Find --> FindConfidence["verification.find_confidence()"]
    
    Find --> YieldImages["image_utils.yield_images()"]
    Find --> FindHash["image_utils.find_image_hash()"]
    BulkEmbed --> FindHash
    
    ExtractFaces --> DetectModel["modeling.build_model()<br/>task='face_detector'"]
    
    subgraph "Core Functions"
        Find
        LoadReps
        SaveReps
        BulkEmbed
        Batched
    end
    
    subgraph "Security Layer"
        VerifySig
        SignStore
        BuildDSA
        LightDSA
    end
    
    subgraph "External Modules"
        ExtractFaces
        Represent
        FindDistance
        FindThreshold
        FindConfidence
        YieldImages
        FindHash
    end
```

**Diagram: Component Integration and Dependencies**

### 6.1. Key Function Dependencies

| Function Call | Purpose | File Location |
|---------------|---------|---------------|
| `detection.extract_faces()` | Face detection in query and database images | [deepface/modules/recognition.py:252-260](), [deepface/modules/recognition.py:394-402]() |
| `representation.represent()` | Embedding generation for faces | [deepface/modules/recognition.py:287-294](), [deepface/modules/recognition.py:424-431]() |
| `verification.find_distance()` | Distance calculation between embeddings | [deepface/modules/recognition.py:320-322]() |
| `verification.find_threshold()` | Model-specific thresholds | [deepface/modules/recognition.py:327]() |
| `image_utils.yield_images()` | Directory traversal for database images | [deepface/modules/recognition.py:168]() |
| `image_utils.find_image_hash()` | Image change detection | [deepface/modules/recognition.py:200](), [deepface/modules/recognition.py:391]() |

Sources: [deepface/modules/recognition.py:20-345](), [deepface/modules/recognition.py:348-446]()

### 6.1. Face Detection

The `detection.extract_faces()` function is used to:
- Detect faces in database images during database creation
- Detect faces in the query image during recognition

### 6.2. Representation

The `representation.represent()` function generates facial embeddings for:
- Database images when building or updating the database
- Query image faces during the recognition process

### 6.3. Verification

The verification module provides:
- Distance calculation functions (`find_distance()`)
- Default thresholds for different models and metrics (`find_threshold()`)

## 7. Performance Considerations

### 7.1. Optimizing for Large Databases

For large databases or when processing images with multiple faces, the `batched=True` parameter significantly improves performance by:
- Processing embeddings in batches
- Using efficient NumPy operations for distance calculations
- Avoiding repeated computations

### 7.2. Database Management

- Setting `refresh_database=False` skips the database update check, which can be faster when you know the database hasn't changed
- The database stores image hashes to quickly identify changed images without re-processing unchanged ones
- The system automatically handles database creation and updates

Sources: [deepface/modules/recognition.py:167-239]()

---

# Page: Facial Attribute Analysis

# Facial Attribute Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/demography/Age.py](deepface/models/demography/Age.py)
- [deepface/models/demography/Emotion.py](deepface/models/demography/Emotion.py)
- [deepface/models/demography/Gender.py](deepface/models/demography/Gender.py)
- [deepface/models/demography/Race.py](deepface/models/demography/Race.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/modules/demography.py](deepface/modules/demography.py)
- [deepface/modules/detection.py](deepface/modules/detection.py)
- [deepface/modules/modeling.py](deepface/modules/modeling.py)
- [deepface/modules/recognition.py](deepface/modules/recognition.py)
- [deepface/modules/representation.py](deepface/modules/representation.py)
- [deepface/modules/streaming.py](deepface/modules/streaming.py)
- [deepface/modules/verification.py](deepface/modules/verification.py)

</details>



## Purpose and Scope

This document describes DeepFace's facial attribute analysis capabilities, which predict demographic and emotional characteristics from facial images. The `analyze` function detects faces and predicts four attributes: **age**, **gender**, **emotion**, and **race** for each detected face.

For face-to-face comparison, see [Face Verification](#4.1). For database search operations, see [Face Recognition](#4.2). For real-time video analysis, see [Real-time Streaming](#4.4).

**Sources:** [deepface/modules/demography.py:1-244](), [deepface/DeepFace.py:178-279]()

---

## The `analyze` Function API

The primary entry point for facial attribute analysis is `DeepFace.analyze()`, which processes one or more images and returns demographic predictions for all detected faces.

### Function Signature

```python
DeepFace.analyze(
    img_path: Union[str, np.ndarray, IO[bytes], List],
    actions: Union[Tuple[str, ...], List[str]] = ("emotion", "age", "gender", "race"),
    enforce_detection: bool = True,
    detector_backend: str = "opencv",
    align: bool = True,
    expand_percentage: int = 0,
    silent: bool = False,
    anti_spoofing: bool = False,
) -> Union[List[Dict[str, Any]], List[List[Dict[str, Any]]]]
```

**Sources:** [deepface/DeepFace.py:178-187]()

### Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `img_path` | str/ndarray/IO/List | Required | Image path, numpy array (BGR), base64, or list of images |
| `actions` | Tuple/List[str] | `("emotion", "age", "gender", "race")` | Attributes to analyze; subset can be specified |
| `enforce_detection` | bool | `True` | Raise exception if no face detected |
| `detector_backend` | str | `"opencv"` | Face detector: opencv, mtcnn, retinaface, ssd, dlib, mediapipe, yolo variants, centerface |
| `align` | bool | `True` | Align faces based on eye positions |
| `expand_percentage` | int | `0` | Expand detected facial area by percentage |
| `silent` | bool | `False` | Suppress progress messages |
| `anti_spoofing` | bool | `False` | Enable anti-spoofing detection |

**Sources:** [deepface/DeepFace.py:178-217]()

### Return Format

The function returns a list of dictionaries, where each dictionary contains analysis results for one detected face:

```python
[
    {
        "region": {"x": int, "y": int, "w": int, "h": int},
        "age": float,  # Estimated age in years
        "face_confidence": float,  # Face detection confidence
        "dominant_gender": str,  # "Man" or "Woman"
        "gender": {"Man": float, "Woman": float},  # Probabilities
        "dominant_emotion": str,  # Most likely emotion
        "emotion": {
            "angry": float,
            "disgust": float,
            "fear": float,
            "happy": float,
            "sad": float,
            "surprise": float,
            "neutral": float
        },
        "dominant_race": str,  # Most likely race
        "race": {
            "asian": float,
            "indian": float,
            "black": float,
            "white": float,
            "middle eastern": float,
            "latino hispanic": float
        }
    }
]
```

**Sources:** [deepface/DeepFace.py:218-268]()

---

## Processing Pipeline

### Analysis Flow Diagram

```mermaid
flowchart TD
    Input["Input Image(s)<br/>img_path"] --> BatchCheck{Batch<br/>Input?}
    
    BatchCheck -->|Yes| BatchLoop["Process each image<br/>recursively"]
    BatchCheck -->|No| ValidateActions["Validate actions<br/>against allowed set"]
    
    BatchLoop --> SingleAnalysis["analyze() for<br/>single image"]
    
    ValidateActions --> ExtractFaces["detection.extract_faces()<br/>detector_backend"]
    
    ExtractFaces --> FaceLoop["For each detected face"]
    
    FaceLoop --> CheckSpoof{anti_spoofing<br/>enabled?}
    CheckSpoof -->|Yes, Fake| RejectSpoof["Raise SpoofDetected"]
    CheckSpoof -->|Yes, Real| PreprocessFace
    CheckSpoof -->|No| PreprocessFace
    
    PreprocessFace["Convert RGB→BGR<br/>Resize to 224x224"] --> ActionLoop["For each action<br/>in actions"]
    
    ActionLoop --> CheckAction{Action<br/>Type?}
    
    CheckAction -->|emotion| EmotionModel["modeling.build_model()<br/>task='facial_attribute'<br/>model_name='Emotion'"]
    CheckAction -->|age| AgeModel["modeling.build_model()<br/>task='facial_attribute'<br/>model_name='Age'"]
    CheckAction -->|gender| GenderModel["modeling.build_model()<br/>task='facial_attribute'<br/>model_name='Gender'"]
    CheckAction -->|race| RaceModel["modeling.build_model()<br/>task='facial_attribute'<br/>model_name='Race'"]
    
    EmotionModel --> EmotionPredict["predict()<br/>7 emotion classes"]
    AgeModel --> AgePredict["predict()<br/>101 age classes"]
    GenderModel --> GenderPredict["predict()<br/>2 gender classes"]
    RaceModel --> RacePredict["predict()<br/>6 race classes"]
    
    EmotionPredict --> ProcessEmotion["Calculate probabilities<br/>Find dominant emotion"]
    AgePredict --> ProcessAge["Calculate apparent age<br/>weighted sum"]
    GenderPredict --> ProcessGender["Extract probabilities<br/>Find dominant gender"]
    RacePredict --> ProcessRace["Calculate probabilities<br/>Find dominant race"]
    
    ProcessEmotion --> BuildResult["Build result dict<br/>with region + attributes"]
    ProcessAge --> BuildResult
    ProcessGender --> BuildResult
    ProcessRace --> BuildResult
    
    BuildResult --> Return["Return List[Dict]<br/>one per face"]
```

**Analysis Pipeline Flow:** This diagram shows the complete processing flow from input to demographic predictions.

**Sources:** [deepface/modules/demography.py:16-244]()

---

## Demographic Models

All demographic models are built on top of VGGFace base architecture and share a common preprocessing pipeline. Each model is loaded as a singleton through the `modeling.build_model()` factory.

### Model Architecture Overview

```mermaid
graph TB
    subgraph "Model Loading & Caching"
        BuildModel["modeling.build_model()<br/>task='facial_attribute'"]
        Cache["cached_models dict<br/>Singleton pattern"]
        BuildModel --> Cache
    end
    
    subgraph "Model Implementations"
        AgeClient["Age.ApparentAgeClient<br/>101 output classes"]
        GenderClient["Gender.GenderClient<br/>2 output classes"]
        EmotionClient["Emotion.EmotionClient<br/>7 output classes"]
        RaceClient["Race.RaceClient<br/>6 output classes"]
    end
    
    subgraph "Base Architecture"
        VGGBase["VGGFace.base_model()<br/>Shared conv layers"]
        VGGBase --> AgeHead["Age Head<br/>Conv2D(101, 1x1)"]
        VGGBase --> GenderHead["Gender Head<br/>Conv2D(2, 1x1)"]
        VGGBase --> RaceHead["Race Head<br/>Conv2D(6, 1x1)"]
        
        EmotionArch["Custom CNN<br/>3 Conv blocks<br/>48x48 grayscale input"]
    end
    
    subgraph "Weight Management"
        WeightUtils["weight_utils module"]
        AgeWeights["age_model_weights.h5"]
        GenderWeights["gender_model_weights.h5"]
        EmotionWeights["facial_expression_model_weights.h5"]
        RaceWeights["race_model_single_batch.h5"]
        
        WeightUtils --> AgeWeights
        WeightUtils --> GenderWeights
        WeightUtils --> EmotionWeights
        WeightUtils --> RaceWeights
    end
    
    Cache --> AgeClient
    Cache --> GenderClient
    Cache --> EmotionClient
    Cache --> RaceClient
    
    AgeClient --> VGGBase
    GenderClient --> VGGBase
    RaceClient --> VGGBase
    EmotionClient --> EmotionArch
    
    AgeClient -.loads.-> AgeWeights
    GenderClient -.loads.-> GenderWeights
    EmotionClient -.loads.-> EmotionWeights
    RaceClient -.loads.-> RaceWeights
```

**Demographic Model Architecture:** Shows the four demographic models, their base architectures, and weight management.

**Sources:** [deepface/modules/modeling.py:98-131](), [deepface/models/demography/Age.py:1-117](), [deepface/models/demography/Gender.py:1-99](), [deepface/models/demography/Emotion.py:1-130](), [deepface/models/demography/Race.py:1-95]()

### Age Model

The age model predicts apparent age using a 101-class classification approach, where each class represents an age from 0 to 100 years.

**Architecture:**
- Base: VGGFace convolutional layers
- Head: 1×1 convolution with 101 output channels
- Activation: Softmax over age classes
- Prediction: Weighted sum of class probabilities

```python
# Age prediction calculation
apparent_age = np.sum(age_predictions * np.arange(0, 101))
```

**Key Classes:**
- `Age.ApparentAgeClient`: Main model class with `predict()` method
- `Age.load_model()`: Constructs model and loads weights
- `Age.find_apparent_age()`: Converts class probabilities to apparent age

**Sources:** [deepface/models/demography/Age.py:33-117]()

### Gender Model

The gender model performs binary classification between "Man" and "Woman" categories.

**Architecture:**
- Base: VGGFace convolutional layers  
- Head: 1×1 convolution with 2 output channels
- Activation: Softmax over gender classes
- Labels: `["Woman", "Man"]`

**Output Format:**
```python
{
    "dominant_gender": "Man",  # or "Woman"
    "gender": {
        "Man": 87.45,     # Percentage
        "Woman": 12.55    # Percentage
    }
}
```

**Key Classes:**
- `Gender.GenderClient`: Main model class
- `Gender.labels`: `["Woman", "Man"]` class labels

**Sources:** [deepface/models/demography/Gender.py:38-99](), [deepface/modules/demography.py:211-220]()

### Emotion Model

The emotion model classifies facial expressions into seven categories using a custom CNN architecture trained on 48×48 grayscale images.

**Architecture:**
- Input: 48×48×1 grayscale
- 3 convolutional blocks with max/average pooling
- 2 fully connected layers with dropout (1024 units each)
- Output: 7 emotion classes

**Preprocessing:**
```python
img_gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
img_gray = cv2.resize(img_gray, (48, 48))
```

**Emotion Labels:**
```python
labels = ["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]
```

**Output Format:**
```python
{
    "dominant_emotion": "happy",
    "emotion": {
        "angry": 2.1,
        "disgust": 0.3,
        "fear": 1.2,
        "happy": 89.4,
        "sad": 3.5,
        "surprise": 2.0,
        "neutral": 1.5
    }
}
```

**Key Classes:**
- `Emotion.EmotionClient`: Main model class with custom preprocessing
- `Emotion.labels`: 7-element emotion label list
- `Emotion.load_model()`: Builds custom CNN architecture

**Sources:** [deepface/models/demography/Emotion.py:41-130](), [deepface/modules/demography.py:191-202]()

### Race Model

The race model predicts ethnic phenotype across six categories using VGGFace base architecture.

**Architecture:**
- Base: VGGFace convolutional layers
- Head: 1×1 convolution with 6 output channels  
- Activation: Softmax over race classes

**Race Labels:**
```python
labels = ["asian", "indian", "black", "white", "middle eastern", "latino hispanic"]
```

**Output Format:**
```python
{
    "dominant_race": "white",
    "race": {
        "asian": 5.2,
        "indian": 3.1,
        "black": 2.8,
        "white": 78.9,
        "middle eastern": 8.4,
        "latino hispanic": 1.6
    }
}
```

**Key Classes:**
- `Race.RaceClient`: Main model class
- `Race.labels`: 6-element race label list

**Sources:** [deepface/models/demography/Race.py:35-95](), [deepface/modules/demography.py:222-233]()

---

## Implementation Details

### Code Entity Mapping

```mermaid
graph TB
    subgraph "Public API Layer"
        AnalyzeAPI["DeepFace.analyze()<br/>Line 178-279<br/>deepface/DeepFace.py"]
    end
    
    subgraph "Core Module Layer"
        DemographyModule["demography.analyze()<br/>Line 16-244<br/>deepface/modules/demography.py"]
    end
    
    subgraph "Detection Integration"
        ExtractFaces["detection.extract_faces()<br/>Line 47-262<br/>deepface/modules/detection.py"]
        Preprocessing["preprocessing.resize_image()<br/>Target: 224x224"]
    end
    
    subgraph "Model Factory"
        BuildModel["modeling.build_model()<br/>Line 98-131<br/>task='facial_attribute'"]
        CachedModels["cached_models global dict<br/>Singleton cache"]
    end
    
    subgraph "Model Classes"
        AgeImpl["ApparentAgeClient<br/>deepface/models/demography/Age.py:33-66"]
        GenderImpl["GenderClient<br/>deepface/models/demography/Gender.py:38-64"]
        EmotionImpl["EmotionClient<br/>deepface/models/demography/Emotion.py:41-84"]
        RaceImpl["RaceClient<br/>deepface/models/demography/Race.py:35-62"]
    end
    
    subgraph "Base Class"
        DemographyBase["Demography ABC<br/>Base class with predict()"]
    end
    
    AnalyzeAPI --> DemographyModule
    DemographyModule --> ExtractFaces
    DemographyModule --> Preprocessing
    DemographyModule --> BuildModel
    
    BuildModel --> CachedModels
    CachedModels --> AgeImpl
    CachedModels --> GenderImpl
    CachedModels --> EmotionImpl
    CachedModels --> RaceImpl
    
    AgeImpl -.implements.-> DemographyBase
    GenderImpl -.implements.-> DemographyBase
    EmotionImpl -.implements.-> DemographyBase
    RaceImpl -.implements.-> DemographyBase
```

**Code Entity Relationships:** Maps natural language concepts to concrete code locations.

**Sources:** [deepface/DeepFace.py:178-279](), [deepface/modules/demography.py:16-244](), [deepface/modules/modeling.py:98-131]()

### Batch Processing

The `analyze` function supports batch processing of multiple images:

```python
# Single image
results = DeepFace.analyze(img_path="person.jpg")
# Returns: List[Dict] - one dict per detected face

# Batch images
results = DeepFace.analyze(img_path=["img1.jpg", "img2.jpg", "img3.jpg"])
# Returns: List[List[Dict]] - outer list per image, inner list per face
```

**Batch Handling Logic:**
1. Check if input is list or 4D numpy array
2. If batch, recursively call `analyze()` for each image
3. Aggregate results into nested list structure

**Sources:** [deepface/modules/demography.py:107-129]()

### Action Selection

Users can specify which attributes to analyze by providing a subset of actions:

```python
# Only age and gender
results = DeepFace.analyze(img_path="photo.jpg", actions=["age", "gender"])

# Only emotion
results = DeepFace.analyze(img_path="photo.jpg", actions=("emotion",))
```

**Validation Logic:**
- Valid actions: `"emotion"`, `"age"`, `"gender"`, `"race"`
- Invalid actions raise `UnimplementedError`
- Single-item tuples are converted to tuples internally

**Sources:** [deepface/modules/demography.py:131-147]()

### Integration with Face Detection

The analysis pipeline integrates with the face detection module to locate faces before attribute prediction:

```mermaid
sequenceDiagram
    participant User
    participant analyze
    participant extract_faces
    participant Detector
    participant Models
    
    User->>analyze: img_path + actions
    analyze->>extract_faces: img_path, detector_backend
    extract_faces->>Detector: detect_faces()
    Detector-->>extract_faces: List[DetectedFace]
    extract_faces-->>analyze: List[face_dict]
    
    loop For each detected face
        analyze->>analyze: Check anti_spoofing
        analyze->>analyze: RGB→BGR + resize(224,224)
        
        loop For each action
            analyze->>Models: build_model(action)
            Models-->>analyze: model instance
            analyze->>Models: model.predict(img)
            Models-->>analyze: predictions
            analyze->>analyze: Process predictions
        end
        
        analyze->>analyze: Build result dict
    end
    
    analyze-->>User: List[Dict] results
```

**Face Detection Integration:** Shows the interaction between demography analysis and face detection.

**Sources:** [deepface/modules/demography.py:151-176]()

---

## Usage Patterns

### Basic Usage

```python
from deepface import DeepFace

# Analyze all attributes
results = DeepFace.analyze(img_path="photo.jpg")

# Access results for first detected face
face = results[0]
print(f"Age: {face['age']}")
print(f"Gender: {face['dominant_gender']}")
print(f"Emotion: {face['dominant_emotion']}")
print(f"Race: {face['dominant_race']}")
```

### Selective Analysis

```python
# Only analyze emotion and age
results = DeepFace.analyze(
    img_path="photo.jpg",
    actions=["emotion", "age"]
)

# Result will only contain emotion and age fields
```

### Multiple Faces

```python
# Analyze image with multiple people
results = DeepFace.analyze(img_path="group.jpg")

# Process each detected face
for i, face in enumerate(results):
    region = face['region']
    print(f"Face {i+1} at ({region['x']}, {region['y']})")
    print(f"  Age: {face['age']}")
    print(f"  Emotion: {face['dominant_emotion']}")
```

### Advanced Configuration

```python
results = DeepFace.analyze(
    img_path="photo.jpg",
    detector_backend="retinaface",  # More accurate detector
    align=True,                      # Enable face alignment
    enforce_detection=False,         # Don't fail on no face
    anti_spoofing=True,             # Enable spoof detection
    expand_percentage=10            # Expand facial region by 10%
)
```

**Sources:** [deepface/DeepFace.py:178-279]()

---

## Model Performance Characteristics

### Input Requirements

| Model | Input Size | Color Space | Special Preprocessing |
|-------|-----------|-------------|----------------------|
| Age | 224×224 | BGR | VGGFace normalization |
| Gender | 224×224 | BGR | VGGFace normalization |
| Emotion | 48×48 | Grayscale | Custom resize + grayscale conversion |
| Race | 224×224 | BGR | VGGFace normalization |

**Sources:** [deepface/modules/demography.py:178](), [deepface/models/demography/Emotion.py:50-60]()

### Model Output Dimensions

| Model | Output Shape | Interpretation |
|-------|-------------|----------------|
| Age | (101,) | Probability distribution over ages 0-100 |
| Gender | (2,) | Probabilities for [Woman, Man] |
| Emotion | (7,) | Probabilities for 7 emotion categories |
| Race | (6,) | Probabilities for 6 race categories |

**Sources:** [deepface/models/demography/Age.py:103-116](), [deepface/models/demography/Gender.py:34](), [deepface/models/demography/Emotion.py:32](), [deepface/models/demography/Race.py:29]()

---

# Page: Real-time Streaming

# Real-time Streaming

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



The real-time streaming functionality enables live video processing with facial recognition and demographic analysis capabilities. This system processes video streams from webcams or video files, performing face detection, recognition against a database, and facial attribute analysis in real-time while overlaying results directly on the video feed.

For static image analysis, see [Facial Attribute Analysis](#3.4). For face detection without streaming, see [Face Extraction](#3.3). For database-based recognition without real-time constraints, see [Face Recognition](#3.2).

## Architecture Overview

The streaming system operates as a real-time analysis pipeline that integrates multiple DeepFace modules to provide continuous video processing with visual feedback.

```mermaid
graph TB
    subgraph "Video Input"
        VideoSource["cv2.VideoCapture(source)"]
        Frame["Video Frame"]
    end
    
    subgraph "Streaming Module"
        Analysis["analysis()"]
        FaceGrab["grab_facial_areas()"]
        Extract["extract_facial_areas()"]
        Highlight["highlight_facial_areas()"]
        Countdown["countdown_to_freeze()"]
        FreezeLogic["Freeze Detection Logic"]
    end
    
    subgraph "Analysis Components"
        DemoAnalysis["perform_demography_analysis()"]
        RecognitionAnalysis["perform_facial_recognition()"]
        SearchIdentity["search_identity()"]
    end
    
    subgraph "DeepFace Integration"
        ExtractFaces["DeepFace.extract_faces()"]
        FindFaces["DeepFace.find()"]
        AnalyzeFaces["DeepFace.analyze()"]
        BuildModels["DeepFace.build_model()"]
    end
    
    subgraph "Visualization"
        OverlayEmotion["overlay_emotion()"]
        OverlayAge["overlay_age_gender()"]
        OverlayIdentity["overlay_identified_face()"]
        CountdownRelease["countdown_to_release()"]
    end
    
    subgraph "Output"
        Display["cv2.imshow()"]
        VideoWriter["cv2.VideoWriter"]
    end
    
    VideoSource --> Frame
    Frame --> Analysis
    Analysis --> FaceGrab
    FaceGrab --> ExtractFaces
    FaceGrab --> Extract
    Extract --> Highlight
    Highlight --> Countdown
    Countdown --> FreezeLogic
    
    FreezeLogic --> DemoAnalysis
    FreezeLogic --> RecognitionAnalysis
    
    DemoAnalysis --> AnalyzeFaces
    RecognitionAnalysis --> SearchIdentity
    SearchIdentity --> FindFaces
    
    DemoAnalysis --> OverlayEmotion
    DemoAnalysis --> OverlayAge
    RecognitionAnalysis --> OverlayIdentity
    
    OverlayEmotion --> CountdownRelease
    OverlayAge --> CountdownRelease
    OverlayIdentity --> CountdownRelease
    CountdownRelease --> Display
    CountdownRelease --> VideoWriter
```

Sources: [deepface/modules/streaming.py:27-217]()

## Core Streaming Workflow

The streaming system follows a frame-based processing model with a freeze-and-analyze pattern to balance real-time performance with analysis accuracy.

### Frame Processing State Machine

```mermaid
stateDiagram-v2
    [*] --> Capturing
    
    state Capturing {
        [*] --> DetectFaces
        DetectFaces --> CountFrames: "faces found"
        DetectFaces --> ResetCounter: "no faces"
        CountFrames --> CheckThreshold
        CheckThreshold --> ContinueCapture: "threshold not met"
        CheckThreshold --> TriggerFreeze: "frame_threshold reached"
        ResetCounter --> DetectFaces
        ContinueCapture --> DetectFaces
    }
    
    state Frozen {
        [*] --> PerformAnalysis
        PerformAnalysis --> DemographyAnalysis
        PerformAnalysis --> FacialRecognition
        DemographyAnalysis --> OverlayResults
        FacialRecognition --> OverlayResults
        OverlayResults --> ShowCountdown
        ShowCountdown --> CheckTimeLimit
        CheckTimeLimit --> StayFrozen: "time_threshold not met"
        CheckTimeLimit --> Release: "time_threshold reached"
        StayFrozen --> ShowCountdown
    }
    
    Capturing --> Frozen: "TriggerFreeze"
    Frozen --> Capturing: "Release"
```

Sources: [deepface/modules/streaming.py:105-217]()

### Key Processing Functions

| Function | Purpose | Integration Point |
|----------|---------|-------------------|
| `analysis()` | Main streaming controller | Entry point from `DeepFace.stream()` |
| `grab_facial_areas()` | Real-time face detection | Calls `DeepFace.extract_faces()` |
| `search_identity()` | Database recognition | Calls `DeepFace.find()` |
| `perform_demography_analysis()` | Attribute analysis | Calls `DeepFace.analyze()` |
| `build_facial_recognition_model()` | Model initialization | Calls `DeepFace.build_model()` |
| `build_demography_models()` | Attribute model setup | Calls `DeepFace.build_model()` |

Sources: [deepface/modules/streaming.py:219-332]()

## Model Initialization and Caching

The streaming system pre-loads models to ensure real-time performance, following a warm-up pattern before video processing begins.

```mermaid
sequenceDiagram
    participant Main as "analysis()"
    participant ModelBuilder as "build_*_model()"
    participant DeepFace as "DeepFace.build_model()"
    participant SearchWarmup as "search_identity()"
    participant VideoCapture as "cv2.VideoCapture"
    
    Main->>ModelBuilder: "build_demography_models()"
    ModelBuilder->>DeepFace: "build_model('facial_attribute', 'Age')"
    ModelBuilder->>DeepFace: "build_model('facial_attribute', 'Gender')"
    ModelBuilder->>DeepFace: "build_model('facial_attribute', 'Emotion')"
    
    Main->>ModelBuilder: "build_facial_recognition_model()"
    ModelBuilder->>DeepFace: "build_model('facial_recognition', model_name)"
    
    Main->>SearchWarmup: "search_identity(dummy_face)"
    Note over SearchWarmup: "Creates embeddings cache for db_path"
    
    Main->>VideoCapture: "cv2.VideoCapture(source)"
    Note over Main: "Ready for real-time processing"
```

Sources: [deepface/modules/streaming.py:73-84](), [deepface/modules/streaming.py:219-332]()

## Face Detection and Tracking

The system uses a threshold-based approach to filter detected faces and maintain stability across frames.

### Detection Parameters

```mermaid
graph LR
    subgraph "grab_facial_areas()"
        Input["img: np.ndarray"]
        Backend["detector_backend"]
        Threshold["threshold=130"]
        AntiSpoof["anti_spoofing"]
    end
    
    subgraph "DeepFace Integration"
        ExtractFaces["DeepFace.extract_faces()"]
        FaceObjs["face_objs"]
    end
    
    subgraph "Filtering Logic"
        SizeFilter["face_area.w > threshold"]
        Coordinates["(x, y, w, h, is_real, antispoof_score)"]
    end
    
    Input --> ExtractFaces
    Backend --> ExtractFaces
    AntiSpoof --> ExtractFaces
    ExtractFaces --> FaceObjs
    FaceObjs --> SizeFilter
    Threshold --> SizeFilter
    SizeFilter --> Coordinates
```

The detection process filters faces based on minimum size requirements and returns coordinates with anti-spoofing information when enabled.

Sources: [deepface/modules/streaming.py:422-459]()

## Analysis Integration

### Demographic Analysis Workflow

The system performs age, gender, and emotion analysis on detected faces during freeze periods.

```mermaid
graph TB
    subgraph "perform_demography_analysis()"
        EnableCheck["enable_face_analysis check"]
        FaceLoop["for each detected_face"]
        AnalyzeCall["DeepFace.analyze()"]
        ExtractResults["Extract age, gender, emotion"]
    end
    
    subgraph "Overlay Functions"
        EmotionOverlay["overlay_emotion()"]
        AgeGenderOverlay["overlay_age_gender()"]
    end
    
    subgraph "Analysis Parameters"
        Actions["actions=('age', 'gender', 'emotion')"]
        DetectorSkip["detector_backend='skip'"]
        NoEnforce["enforce_detection=False"]
        Silent["silent=True"]
    end
    
    EnableCheck --> FaceLoop
    FaceLoop --> AnalyzeCall
    Actions --> AnalyzeCall
    DetectorSkip --> AnalyzeCall
    NoEnforce --> AnalyzeCall
    Silent --> AnalyzeCall
    AnalyzeCall --> ExtractResults
    ExtractResults --> EmotionOverlay
    ExtractResults --> AgeGenderOverlay
```

Sources: [deepface/modules/streaming.py:533-579]()

### Recognition Analysis Workflow

Face recognition matches detected faces against a pre-indexed database.

```mermaid
graph TB
    subgraph "perform_facial_recognition()"
        FaceLoop["for each detected_face"]
        SearchCall["search_identity()"]
        IdentityFound["target_label, target_img"]
        OverlayResult["overlay_identified_face()"]
    end
    
    subgraph "search_identity()"
        FindCall["DeepFace.find()"]
        DatabaseLookup["Database matching"]
        ExtractTarget["DeepFace.extract_faces(target_path)"]
        ResizeTarget["cv2.resize(target_img)"]
    end
    
    subgraph "Recognition Parameters"
        EnforceOff["enforce_detection=False"]
        SilentOn["silent=True"]
        ModelName["model_name"]
        DistanceMetric["distance_metric"]
    end
    
    FaceLoop --> SearchCall
    SearchCall --> FindCall
    EnforceOff --> FindCall
    SilentOn --> FindCall
    ModelName --> FindCall
    DistanceMetric --> FindCall
    FindCall --> DatabaseLookup
    DatabaseLookup --> ExtractTarget
    ExtractTarget --> ResizeTarget
    ResizeTarget --> IdentityFound
    IdentityFound --> OverlayResult
```

Sources: [deepface/modules/streaming.py:480-531](), [deepface/modules/streaming.py:232-314]()

## Configuration and Parameters

### Main Function Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `db_path` | str | Required | Database directory for recognition |
| `model_name` | str | "VGG-Face" | Recognition model |
| `detector_backend` | str | "opencv" | Face detection backend |
| `distance_metric` | str | "cosine" | Distance calculation method |
| `enable_face_analysis` | bool | True | Enable demographic analysis |
| `source` | Any | 0 | Video source (webcam index or file path) |
| `time_threshold` | int | 5 | Freeze duration in seconds |
| `frame_threshold` | int | 5 | Frames required to trigger freeze |
| `anti_spoofing` | bool | False | Enable spoof detection |
| `output_path` | str | None | Save output video path |
| `debug` | bool | False | Save debug frame images |

Sources: [deepface/modules/streaming.py:27-72]()

### Performance Tuning

The freeze mechanism balances real-time performance with analysis accuracy:

- **Frame Threshold**: Controls sensitivity to face detection stability
- **Time Threshold**: Determines analysis duration vs. responsiveness  
- **Face Size Threshold**: Filters small/distant faces (default: 130 pixels)

## Visualization and Output

### Overlay System

The streaming system provides rich visual feedback through multiple overlay functions:

```mermaid
graph LR
    subgraph "Visual Elements"
        FaceBoxes["Face Detection Rectangles"]
        EmotionBars["Emotion Probability Bars"]
        AgeGender["Age/Gender Labels"]
        IdentityImages["Recognized Face Images"]
        CountdownNumbers["Freeze/Release Timers"]
    end
    
    subgraph "Overlay Functions"
        HighlightFaces["highlight_facial_areas()"]
        OverlayEmotion["overlay_emotion()"]
        OverlayAge["overlay_age_gender()"]
        OverlayIdentity["overlay_identified_face()"]
        CountdownFreeze["countdown_to_freeze()"]
        CountdownRelease["countdown_to_release()"]
    end
    
    HighlightFaces --> FaceBoxes
    OverlayEmotion --> EmotionBars
    OverlayAge --> AgeGender
    OverlayIdentity --> IdentityImages
    CountdownFreeze --> CountdownNumbers
    CountdownRelease --> CountdownNumbers
```

### Color Coding and Visual Indicators

- **Face Rectangles**: Gray (normal), Green (real face), Red (spoofed face)
- **Emotion Analysis**: White text with probability bars
- **Age/Gender**: Blue background with white text
- **Identity Recognition**: Orange background with connecting lines
- **Countdown**: White text on gray background

Sources: [deepface/modules/streaming.py:334-1060]()

## Usage Example

The streaming functionality is typically accessed through the main DeepFace interface:

```python
# Basic usage
DeepFace.stream(db_path="database_folder")

# Advanced configuration
DeepFace.stream(
    db_path="database_folder",
    model_name="Facenet512",
    detector_backend="retinaface", 
    enable_face_analysis=True,
    anti_spoofing=True,
    output_path="output_video.mp4"
)
```

Sources: [tests/stream.py:1-9]()

---

# Page: Database Integration

# Database Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



This document covers the database-backed face recognition system in DeepFace, which provides persistent storage for facial embeddings with support for exact and approximate nearest neighbor (ANN) search across multiple database backends.

For file-based face recognition using pickle files and directory structures, see [Face Recognition](#4.2). For the high-level API functions that use these database features, see [Registration & Search Operations](#5.2).

## Purpose and Scope

The database integration layer enables DeepFace to store facial embeddings in external databases for scalable face recognition workloads. The system abstracts six different database backends through a unified interface, supporting both traditional databases (PostgreSQL, MongoDB) that require external indexing and vector databases (Weaviate, Neo4j, PGVector, Pinecone) that manage indexes natively.

Key capabilities:
- **Registration**: Store facial embeddings with metadata
- **Exact Search**: Brute-force distance calculations across all embeddings
- **ANN Search**: Fast approximate nearest neighbor retrieval using indexes
- **Multiple Backends**: Pluggable database implementations

Sources: [deepface/modules/datastore.py:1-733](), [README.md:70-98]()

## System Architecture

The database integration system consists of three layers: the public API in the `datastore` module, an abstract base class defining the database contract, and concrete implementations for each supported database.

### Datastore Module Components

```mermaid
graph TB
    subgraph "Public API Layer"
        register["register()<br/>deepface.modules.datastore"]
        search["search()<br/>deepface.modules.datastore"]
        build_index["build_index()<br/>deepface.modules.datastore"]
    end
    
    subgraph "Abstraction Layer"
        Database["Database ABC<br/>deepface.modules.database.types"]
        inventory["database_inventory<br/>deepface.modules.database.inventory"]
        connect["__connect_database()<br/>helper function"]
    end
    
    subgraph "Vector Databases"
        WeaviateClient["WeaviateClient<br/>deepface.modules.database.weaviate"]
        Neo4jClient["Neo4jClient<br/>deepface.modules.database.neo4j"]
        PGVectorClient["PGVectorClient<br/>deepface.modules.database.pgvector"]
        PineconeClient["PineconeClient<br/>deepface.modules.database.pinecone"]
    end
    
    subgraph "Traditional Databases"
        PostgresClient["PostgresClient<br/>deepface.modules.database.postgres"]
        MongoDbClient["MongoDbClient<br/>deepface.modules.database.mongo"]
    end
    
    subgraph "External Libraries"
        faiss["faiss<br/>IndexHNSWFlat<br/>ANN indexing"]
        psycopg["psycopg<br/>PostgreSQL driver"]
        pymongo["pymongo<br/>MongoDB driver"]
        weaviate_lib["weaviate-client<br/>Weaviate SDK"]
        neo4j_lib["neo4j<br/>Neo4j driver"]
        pgvector_lib["pgvector<br/>PostgreSQL extension"]
    end
    
    register --> connect
    search --> connect
    build_index --> connect
    
    connect --> inventory
    connect --> Database
    
    Database --> PostgresClient
    Database --> MongoDbClient
    Database --> WeaviateClient
    Database --> Neo4jClient
    Database --> PGVectorClient
    Database --> PineconeClient
    
    PostgresClient --> psycopg
    PostgresClient --> faiss
    MongoDbClient --> pymongo
    MongoDbClient --> faiss
    
    WeaviateClient --> weaviate_lib
    Neo4jClient --> neo4j_lib
    PGVectorClient --> pgvector_lib
    PGVectorClient --> psycopg
```

**Database Classification**

The system distinguishes between vector databases (native indexing) and traditional databases (external indexing):

| Database Type | Class Name | Native Indexing | Index Type | Distance Metrics |
|--------------|------------|-----------------|------------|------------------|
| PostgreSQL | `PostgresClient` | No | faiss HNSW | cosine, euclidean, angular, euclidean_l2 |
| MongoDB | `MongoDbClient` | No | faiss HNSW | cosine, euclidean, angular, euclidean_l2 |
| Weaviate | `WeaviateClient` | Yes | HNSW | cosine, l2-squared |
| Neo4j | `Neo4jClient` | Yes | GDS Vector Index | cosine, euclidean |
| PGVector | `PGVectorClient` | Yes | HNSW | cosine, euclidean |
| Pinecone | `PineconeClient` | Yes | Managed | cosine, euclidean |

Sources: [deepface/modules/datastore.py:1-33](), [deepface/modules/database/types.py:1-111](), [README.md:80-98]()

## Database Abstract Base Class

The `Database` abstract base class defines the contract that all database implementations must fulfill. It is located at [deepface/modules/database/types.py:7-111]().

### Required Methods

All database clients must implement these abstract methods:

```python
@abstractmethod
def __init__(self, connection_details, connection)
```
Initialize the database client with connection details or an existing connection object.

```python
@abstractmethod
def initialize_database(self, **kwargs)
```
Ensure that tables, collections, schemas, or indexes exist in the database.

```python
@abstractmethod
def insert_embeddings(embeddings: List[Dict[str, Any]], batch_size: int = 100) -> int
```
Insert embeddings into the database in batches. Returns the number of successfully inserted records.

```python
@abstractmethod
def fetch_all_embeddings(model_name, detector_backend, aligned, l2_normalized, batch_size) -> List[Dict]
```
Retrieve all embeddings matching the specified model and preprocessing configuration.

```python
@abstractmethod
def close(self)
```
Close the database connection and release resources.

### Optional Methods

Vector databases implement these additional methods:

```python
def search_by_vector(vector, model_name, detector_backend, aligned, l2_normalized, limit) -> List[Dict]
```
Perform ANN search using the database's native vector index. Returns similar embeddings with distances.

```python
def search_by_id(ids: Union[List[str], List[int]]) -> List[Dict]
```
Retrieve records by their IDs. Used by traditional databases after faiss ANN search returns indices.

Traditional databases (PostgreSQL, MongoDB) implement these methods:

```python
def upsert_embeddings_index(model_name, detector_backend, aligned, l2_normalized, index_data: bytes)
```
Store a serialized faiss index in the database.

```python
def get_embeddings_index(model_name, detector_backend, aligned, l2_normalized) -> bytes
```
Retrieve a serialized faiss index from the database.

Sources: [deepface/modules/database/types.py:7-111]()

## Connection Management

Database connections can be established in three ways, listed in order of precedence:

### 1. Explicit Connection Object

Pass an existing connection directly to the database client:

```python
import psycopg
conn = psycopg.connect("postgresql://user:pass@localhost/deepface")

DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection=conn
)
```

### 2. Connection Details Parameter

Provide connection information as a dictionary or string:

```python
# Dictionary format
connection_details = {
    "host": "localhost",
    "port": 5432,
    "dbname": "deepface",
    "user": "deepface_user",
    "password": "deepface_pass"
}

# Or URI string format
connection_details = "postgresql://user:pass@localhost:5432/deepface"

DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection_details=connection_details
)
```

### 3. Environment Variables

Set environment variables for automatic connection:

| Database | Environment Variable |
|----------|---------------------|
| PostgreSQL | `DEEPFACE_POSTGRES_URI` |
| MongoDB | `DEEPFACE_MONGO_URI` |
| Weaviate | `DEEPFACE_WEAVIATE_URL` |
| Neo4j | `DEEPFACE_NEO4J_URI` |
| Pinecone | `DEEPFACE_PINECONE_API_KEY` |

```bash
export DEEPFACE_POSTGRES_URI="postgresql://user:pass@localhost:5432/deepface"
```

```python
# No connection details needed when environment variable is set
DeepFace.register(img="face.jpg", database_type="postgres")
```

The `__connect_database()` helper function at [deepface/modules/datastore.py:692-733]() handles connection establishment and returns an initialized database client.

Sources: [deepface/modules/datastore.py:692-733](), [deepface/modules/database/postgres.py:56-92](), [deepface/modules/database/mongo.py:26-60](), [README.md:79-86]()

## Core Operations

The three primary operations in the database integration system are registration, search, and index building.

### Registration Flow

```mermaid
flowchart TD
    A["register(img, model_name, database_type, ...)"] --> B["__connect_database()"]
    B --> C["__get_embeddings()"]
    C --> D["represent()<br/>from representation module"]
    D --> E["Face detection & embedding extraction"]
    E --> F["Create embedding_record dict<br/>id, img_name, face, embedding, model_name, etc."]
    F --> G["db_client.insert_embeddings()"]
    
    G --> H{Database Type?}
    
    H -->|PostgreSQL| I["PostgresClient.insert_embeddings()"]
    H -->|MongoDB| J["MongoDbClient.insert_embeddings()"]
    H -->|Weaviate| K["WeaviateClient.insert_embeddings()"]
    H -->|Neo4j| L["Neo4jClient.insert_embeddings()"]
    H -->|PGVector| M["PGVectorClient.insert_embeddings()"]
    
    I --> N["Hash face & embedding<br/>SHA256 for deduplication"]
    J --> N
    K --> N
    L --> N
    M --> N
    
    N --> O["Store in database<br/>with UNIQUE constraint"]
    O --> P["Return inserted count"]
```

The `register()` function at [deepface/modules/datastore.py:34-136]() stores facial embeddings in the database. Key features:

- **Batch Processing**: Processes multiple images if a list is provided
- **Deduplication**: Uses SHA256 hashing of face pixels and embedding values to prevent duplicates
- **Metadata Storage**: Stores image name, model configuration, and preprocessing settings
- **Face Storage**: Stores the aligned face image as binary data for future reference

Example usage:

```python
# Register single image
result = DeepFace.register(
    img="person.jpg",
    img_name="john_doe",
    model_name="Facenet",
    database_type="postgres"
)
print(f"Inserted {result['inserted']} embeddings")

# Register multiple images
result = DeepFace.register(
    img=["person1.jpg", "person2.jpg"],
    model_name="ArcFace",
    database_type="weaviate"
)
```

Sources: [deepface/modules/datastore.py:34-136]()

### Search Flow

```mermaid
flowchart TD
    A["search(img, search_method, database_type, ...)"] --> B["__connect_database()"]
    B --> C["__get_embeddings()"]
    C --> D["Extract target embedding"]
    
    D --> E{Search Method?}
    
    E -->|exact| F["db_client.fetch_all_embeddings()"]
    F --> G["Load all embeddings into DataFrame"]
    G --> H["Calculate distances<br/>cosine/euclidean/angular"]
    H --> I["Filter by threshold"]
    I --> J["Sort by distance"]
    J --> K["Return DataFrame"]
    
    E -->|ann| L{Vector DB?}
    
    L -->|Yes| M["db_client.search_by_vector()"]
    M --> N["Native ANN search<br/>HNSW/GDS index"]
    N --> O["Return k nearest neighbors"]
    O --> K
    
    L -->|No| P["db_client.get_embeddings_index()"]
    P --> Q["faiss.deserialize_index()"]
    Q --> R["index.search(query_vector, k)"]
    R --> S["Get indices and distances"]
    S --> T["db_client.search_by_id(ids)"]
    T --> U["Fetch metadata for matched IDs"]
    U --> K
```

The `search()` function at [deepface/modules/datastore.py:139-475]() performs face recognition by finding similar embeddings in the database.

**Exact Search**

Brute-force comparison against all stored embeddings:

```python
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="exact",
    distance_metric="cosine",
    k=5
)
```

Process:
1. Fetch all embeddings from database with matching configuration
2. Calculate distances between query and all database embeddings
3. Filter results below threshold
4. Return top-k matches sorted by distance

**ANN Search**

Fast approximate search using indexes:

```python
# Build index first (for postgres/mongo only)
DeepFace.build_index(
    model_name="Facenet",
    database_type="postgres"
)

# Perform ANN search
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="ann",
    k=20
)
```

**Search Result Format**

Each DataFrame contains:

| Column | Description |
|--------|-------------|
| `id` | Database record ID |
| `img_name` | Name of the matched image |
| `model_name` | Recognition model used |
| `detector_backend` | Detector backend used |
| `aligned` | Whether alignment was applied |
| `l2_normalized` | Whether L2 normalization was applied |
| `search_method` | "exact" or "ann" |
| `target_x`, `target_y`, `target_w`, `target_h` | Bounding box coordinates |
| `threshold` | Distance threshold for verification |
| `distance` | Similarity score |
| `distance_metric` | Metric used (cosine/euclidean/angular) |
| `confidence` | Confidence score (0-100) |

Sources: [deepface/modules/datastore.py:139-475](), [README.md:82-98]()

### Index Building Flow

```mermaid
flowchart TD
    A["build_index(model_name, database_type, ...)"] --> B{Vector DB?}
    
    B -->|Yes| C["Log: Native indexing<br/>No manual index needed"]
    C --> Z["Return"]
    
    B -->|No| D["__connect_database()"]
    D --> E["Try to load existing index"]
    E --> F["db_client.get_embeddings_index()"]
    F --> G{Index exists?}
    
    G -->|Yes| H["faiss.deserialize_index()"]
    H --> I["Get indexed embedding IDs"]
    
    G -->|No| J["indexed_embeddings = empty set"]
    
    I --> K["db_client.fetch_all_embeddings()"]
    J --> K
    
    K --> L["Filter unindexed embeddings"]
    L --> M{Any unindexed?}
    
    M -->|No| N["Log: All indexed"]
    N --> Z
    
    M -->|Yes| O["Create faiss.IndexHNSWFlat<br/>with embedding dimensions"]
    O --> P["Add embeddings in batches<br/>index.add_with_ids()"]
    P --> Q["Serialize index<br/>faiss.write_index()"]
    Q --> R["db_client.upsert_embeddings_index()"]
    R --> Z
```

The `build_index()` function at [deepface/modules/datastore.py:478-626]() creates or updates faiss HNSW indexes for PostgreSQL and MongoDB. Vector databases handle indexing automatically.

**Parameters:**

- `max_neighbors_per_node` (default: 32): HNSW graph parameter controlling accuracy/speed tradeoff
- `batch_size` (default: 1000): Number of embeddings to add to index per batch

**Index Storage:**

For PostgreSQL and MongoDB, the serialized faiss index is stored in a separate table/collection:

- PostgreSQL: `embeddings_index` table [deepface/modules/database/postgres.py:39-51]()
- MongoDB: `embeddings_index` collection [deepface/modules/database/mongo.py:63]()

Each index is uniquely identified by:
- `model_name`: Recognition model (e.g., "Facenet")
- `detector_backend`: Detector (e.g., "opencv")
- `align`: Boolean indicating alignment
- `l2_normalized`: Boolean indicating L2 normalization

**Incremental Indexing:**

The function supports incremental updates:
1. Load existing index if present
2. Identify unindexed embeddings
3. Add only new embeddings to index
4. Update index in database

Example:

```python
# Initial index build
DeepFace.build_index(
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    max_neighbors_per_node=32
)

# After registering more faces, rebuild incrementally
DeepFace.register(img="new_person.jpg")
DeepFace.build_index(model_name="Facenet", database_type="postgres")
```

Sources: [deepface/modules/datastore.py:478-626](), [README.md:89-97]()

## PostgreSQL Implementation

The `PostgresClient` class at [deepface/modules/database/postgres.py:55-340]() provides PostgreSQL integration using the `psycopg` driver.

### Schema Design

**Embeddings Table:**

```sql
CREATE TABLE IF NOT EXISTS embeddings (
    id BIGSERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding FLOAT8[] NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

**Embeddings Index Table:**

```sql
CREATE TABLE IF NOT EXISTS embeddings_index (
    id SERIAL PRIMARY KEY,
    model_name TEXT,
    detector_backend TEXT,
    align BOOL,
    l2_normalized BOOL,
    index_data BYTEA,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (model_name, detector_backend, align, l2_normalized)
);
```

### Deduplication Strategy

Uses SHA256 hashing to prevent duplicate entries [deepface/modules/database/postgres.py:233-237]():

```python
face_json = json.dumps(face.tolist())
face_hash = hashlib.sha256(face_json.encode()).hexdigest()

embedding_bytes = struct.pack(f'{len(embedding)}d', *embedding)
embedding_hash = hashlib.sha256(embedding_bytes).hexdigest()
```

The `UNIQUE (face_hash, embedding_hash)` constraint ensures the same face detected with the same model produces only one database entry.

### Batch Operations

Insertions are performed in configurable batches [deepface/modules/database/postgres.py:254-260]():

```python
for i in range(0, len(values), batch_size):
    cur.executemany(query, values[i : i + batch_size])
    self.conn.commit()  # commit per batch
```

### Fetching Embeddings

Uses server-side cursors for memory-efficient retrieval [deepface/modules/database/postgres.py:288-306]():

```python
with self.conn.cursor(name="embeddings_cursor") as cur:
    cur.execute(query, (model_name, detector_backend, aligned, l2_normalized))
    while True:
        batch = cur.fetchmany(batch_size)
        if not batch:
            break
        # process batch
```

Sources: [deepface/modules/database/postgres.py:55-340]()

## MongoDB Implementation

The `MongoDbClient` class at [deepface/modules/database/mongo.py:21-314]() provides MongoDB integration using `pymongo`.

### Collection Structure

**embeddings Collection:**

Documents contain:
- `sequence`: Auto-incrementing integer ID
- `img_name`: Image identifier
- `face`: Binary face data (numpy array as bytes)
- `face_shape`: Array dimensions
- `model_name`, `detector_backend`, `aligned`, `l2_normalized`: Configuration
- `embedding`: Float array
- `face_hash`, `embedding_hash`: SHA256 hashes for uniqueness
- `created_at`: Timestamp

**Indexes:**

```python
embeddings.create_index(
    [("face_hash", ASCENDING), ("embedding_hash", ASCENDING)],
    unique=True,
    name="uniq_face_embedding"
)
```

### Auto-incrementing IDs

MongoDB doesn't have native auto-increment. Uses a `counters` collection [deepface/modules/database/mongo.py:96-97]():

```python
if not self.counters.find_one({"_id": "embedding_id"}):
    self.counters.insert_one({"_id": "embedding_id", "seq": 0})
```

During insertion [deepface/modules/database/mongo.py:199-201]():

```python
int_id = self.counters.find_one_and_update(
    {"_id": "embedding_id"}, {"$inc": {"seq": 1}}, 
    upsert=True, return_document=True
)["seq"]
```

### Binary Data Storage

Face images are stored using BSON Binary type [deepface/modules/database/mongo.py:192]():

```python
binary_face_data = self.Binary(face.astype(np.float32).tobytes())
```

Embeddings are stored as native arrays in MongoDB documents.

### Error Handling

Uses `ordered=False` for batch inserts to continue on duplicates [deepface/modules/database/mongo.py:222-231]():

```python
try:
    for i in range(0, len(docs), batch_size):
        result = self.embeddings.insert_many(docs[i : i + batch_size], ordered=False)
        inserted += len(result.inserted_ids)
except (self.DuplicateKeyError, self.BulkWriteError) as e:
    if len(docs) == 1:
        logger.warn("Duplicate detected")
        return inserted
    raise DuplicateEntryError(f"Duplicate in {i}-th batch") from e
```

Sources: [deepface/modules/database/mongo.py:21-314]()

## Weaviate Implementation

The `WeaviateClient` class at [deepface/modules/database/weaviate.py:22-305]() provides integration with Weaviate, a vector database with native HNSW indexing.

### Class Schema

Weaviate uses dynamic class names based on model configuration [deepface/modules/database/weaviate.py:289-305]():

```python
def __generate_class_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

Example class names:
- `embeddings_facenet_opencv_aligned_norm`
- `embeddings_vggface_retinaface_unaligned_raw`

### Vector Index Configuration

Schema creation with HNSW parameters [deepface/modules/database/weaviate.py:93-115]():

```python
{
    "class": class_name,
    "vectorIndexType": "hnsw",
    "vectorizer": "none",  # DeepFace provides embeddings
    "vectorIndexConfig": {
        "M": int(os.getenv("WEAVIATE_HNSW_M", "16")),
        "distance": "cosine" if l2_normalized else "l2-squared",
    },
    "properties": [
        {"name": "img_name", "dataType": ["text"]},
        {"name": "face", "dataType": ["blob"]},
        {"name": "embedding", "dataType": ["number[]"]},
        # ... more properties
    ],
}
```

The `M` parameter controls the HNSW graph connectivity and can be tuned via the `WEAVIATE_HNSW_M` environment variable.

### Batch Insertion

Uses Weaviate's batch API for efficient inserts [deepface/modules/database/weaviate.py:141-185]():

```python
with self.client.batch as batcher:
    batcher.batch_size = batch_size
    batcher.timeout_retries = 3
    for e in embeddings:
        # Check for duplicates
        query = self.client.query.get(class_name, ["embedding_hash"])...
        existing = query.get("data", {}).get("Get", {}).get(class_name, [])
        if existing:
            continue
        
        # Add to batch
        batcher.add_data_object(properties, class_name, vector=embedding, uuid=uid)
```

### Vector Search

Native ANN search using cosine or L2 distance [deepface/modules/database/weaviate.py:234-281]():

```python
query = self.client.query.get(class_name, ["img_name", "embedding"])
query = (
    query.with_near_vector({"vector": vector})
    .with_limit(limit)
    .with_additional(["id", "distance"])
)
results = query.do()
```

Distance is adjusted based on normalization [deepface/modules/database/weaviate.py:274-278]():
- L2-normalized (cosine): distance as-is
- Non-normalized (Euclidean): `sqrt(distance)`

Sources: [deepface/modules/database/weaviate.py:22-305]()

## Neo4j Implementation

The `Neo4jClient` class at [deepface/modules/database/neo4j.py:22-347]() provides Neo4j graph database integration with Graph Data Science (GDS) plugin support.

### Requirements

Neo4j requires the GDS plugin for vector indexing. The client checks for GDS availability [deepface/modules/database/neo4j.py:317-329]():

```python
def __is_gds_installed(self):
    query = "RETURN gds.version() AS version"
    try:
        with self.conn.session() as session:
            result = session.run(query).single()
            return True
    except Exception as e:
        logger.error(f"GDS plugin not installed: {e}")
        return False
```

### Node Label Generation

Similar to Weaviate, Neo4j uses dynamic node labels [deepface/modules/database/neo4j.py:332-347]():

```python
def __generate_node_label(model_name, detector_backend, aligned, l2_normalized):
    label_parts = [
        model_name.replace("-", "_").capitalize(),
        detector_backend.capitalize(),
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "".join(label_parts)
```

Example labels:
- `FacenetOpencvAlignedNorm`
- `ArcfaceRetinafaceUnalignedRaw`

### Vector Index Creation

Uses GDS vector index with configuration based on model dimensions [deepface/modules/database/neo4j.py:94-104]():

```cypher
CREATE VECTOR INDEX {label}_embedding_idx IF NOT EXISTS
FOR (d:{label})
ON (d.embedding)
OPTIONS {
    indexConfig: {
        `vector.dimensions`: {dimensions},
        `vector.similarity_function`: '{similarity_function}'
    }
}
```

Uniqueness constraint [deepface/modules/database/neo4j.py:106-110]():

```cypher
CREATE CONSTRAINT {label}_unique IF NOT EXISTS
FOR (n:{label})
REQUIRE (n.face_hash, n.embedding_hash) IS UNIQUE
```

### Graph-based Insertion

Uses Cypher MERGE for upsert behavior [deepface/modules/database/neo4j.py:140-152]():

```cypher
UNWIND $rows AS r
MERGE (n:{label} {face_hash: r.face_hash, embedding_hash: r.embedding_hash})
ON CREATE SET
  n.img_name = r.img_name,
  n.embedding = r.embedding,
  n.model_name = r.model_name,
  n.detector_backend = r.detector_backend,
  n.aligned = r.aligned,
  n.l2_normalized = r.l2_normalized
RETURN count(*) AS processed
```

### Vector Search with GDS

Queries the GDS vector index [deepface/modules/database/neo4j.py:271-282]():

```cypher
CALL db.index.vector.queryNodes($index_name, $limit, $vector)
YIELD node, score
RETURN
  elementId(node) AS id,
  node.img_name AS img_name,
  node.embedding AS embedding,
  score AS score
ORDER BY score DESC
```

Distance calculation [deepface/modules/database/neo4j.py:294-299]():
- L2-normalized: `find_cosine_distance(vector, embedding)`
- Non-normalized: `find_euclidean_distance(vector, embedding)`

### Pagination

Fetches embeddings using cursor-based pagination with `elementId` [deepface/modules/database/neo4j.py:205-242]():

```cypher
MATCH (n:{label})
WHERE n.embedding IS NOT NULL
AND ($last_eid IS NULL OR elementId(n) > $last_eid)
RETURN elementId(n) AS cursor, ...
ORDER BY cursor ASC
LIMIT $limit
```

Sources: [deepface/modules/database/neo4j.py:22-347]()

## PGVector Implementation

The `PGVectorClient` class at [deepface/modules/database/pgvector.py:24-384]() extends PostgreSQL with the pgvector extension for native vector similarity search.

### Extension Installation

Ensures pgvector extension is available [deepface/modules/database/pgvector.py:71-81]():

```python
if not _SCHEMA_CHECKED.get("pgvector_extension"):
    with self.conn.cursor() as cur:
        cur.execute("CREATE EXTENSION IF NOT EXISTS vector;")
        self.conn.commit()
        _SCHEMA_CHECKED["pgvector_extension"] = True
```

Registers vector type with psycopg:

```python
from pgvector.psycopg import register_vector
register_vector(self.conn)
```

### Dynamic Table Structure

Creates separate tables per model configuration [deepface/modules/database/pgvector.py:106-130]():

```python
def __generate_table_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

```sql
CREATE TABLE IF NOT EXISTS {table_name} (
    id SERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding vector({dimensions}) NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

### HNSW Index Creation

Creates appropriate index based on normalization [deepface/modules/database/pgvector.py:132-138]():

```sql
CREATE INDEX {table_name}_{distance_type}_idx
ON {table_name}
USING hnsw (embedding {operator});
```

Where:
- L2-normalized: operator = `vector_cosine_ops`, distance_type = `cosine`
- Non-normalized: operator = `vector_l2_ops`, distance_type = `euclidean`

### Vector Search Operators

PGVector uses special operators for distance metrics [deepface/modules/database/pgvector.py:339-346]():

```sql
-- Cosine distance (for L2-normalized)
SELECT id, img_name, (embedding <=> (%s::vector)) AS distance
FROM {table_name}
ORDER BY embedding <=> (%s::vector)
LIMIT %s;

-- Euclidean distance (for non-normalized)
SELECT id, img_name, (embedding <-> (%s::vector)) AS distance
FROM {table_name}
ORDER BY embedding <-> (%s::vector)
LIMIT %s;
```

Operators:
- `<=>`: Cosine distance
- `<->`: L2 distance (Euclidean)
- `<#>`: Inner product (not used by DeepFace)

Sources: [deepface/modules/database/pgvector.py:24-384]()

## Pinecone Implementation

While the Pinecone implementation file is not provided in the sources, based on the architecture diagrams and README references, Pinecone follows the same pattern as other vector databases:

- Cloud-based managed vector database
- Native indexing without manual index building
- Supports cosine and euclidean distance metrics
- Accessed via `DEEPFACE_PINECONE_API_KEY` environment variable
- Implements `search_by_vector()` for ANN queries
- Does not implement `get_embeddings_index()` or `upsert_embeddings_index()`

Sources: [README.md:80-91]()

## Index Building with Faiss

The index building system uses Facebook AI Similarity Search (faiss) for PostgreSQL and MongoDB backends.

### Faiss HNSW Index

DeepFace uses `IndexHNSWFlat` for approximate nearest neighbor search [deepface/modules/datastore.py:587-594]():

```python
import faiss

# Create base HNSW index
base_index = faiss.IndexHNSWFlat(embedding_dim_size, max_neighbors_per_node)

# Wrap with ID mapping to preserve database IDs
index = faiss.IndexIDMap(base_index)

# Add embeddings with their database IDs
batch_ids = np.array(ids[i : i + batch_size], dtype="int64")
batch_vectors = vectors[i : i + batch_size]
index.add_with_ids(batch_vectors, batch_ids)
```

### HNSW Parameters

**max_neighbors_per_node** (default: 32)
- Controls the graph connectivity in HNSW
- Higher values improve recall but increase memory and search time
- Typical range: 16-64

### Index Serialization

Faiss indexes are serialized and stored in the database [deepface/modules/datastore.py:599-621]():

```python
# Write to temporary file
index_path = os.path.join(
    tempfile.gettempdir(), 
    f"{model_name}_{detector_backend}_{align}_{l2_normalize}.faiss"
)
faiss.write_index(index, index_path)

# Read as bytes
with open(index_path, "rb") as f:
    index_data = f.read()

# Store in database
db_client.upsert_embeddings_index(
    model_name=model_name,
    detector_backend=detector_backend,
    aligned=align,
    l2_normalized=l2_normalize,
    index_data=index_data,
)
```

### Index Deserialization

During ANN search, the index is loaded from the database [deepface/modules/datastore.py:277-285]():

```python
embeddings_index_bytes = db_client.get_embeddings_index(
    model_name=model_name,
    detector_backend=detector_backend,
    aligned=align,
    l2_normalized=l2_normalize,
)
embeddings_index_buffer = np.frombuffer(embeddings_index_bytes, dtype=np.uint8)
embeddings_index = faiss.deserialize_index(embeddings_index_buffer)
```

### Index Search

Performs k-nearest neighbor search [deepface/modules/datastore.py:288-296]():

```python
query_vector = np.array(embedding, dtype="float32").reshape(1, -1)
distances, indices = embeddings_index.search(query_vector, k or 20)

# Convert distances to DeepFace format
for i, index in enumerate(indices[0]):
    distance = (
        math.sqrt(distances[0][i])  # euclidean
        if distance_metric == "euclidean"
        else distances[0][i] / 2  # cosine
    )
```

**Distance Normalization:**
- Euclidean: Take square root of faiss distance
- Cosine: Divide faiss distance by 2

Sources: [deepface/modules/datastore.py:478-626](), [deepface/modules/datastore.py:269-339]()

## Comparison: Vector vs Traditional Databases

### Architecture Differences

```mermaid
graph TB
    subgraph "Traditional Database Flow (PostgreSQL/MongoDB)"
        T1["register()"] --> T2["insert_embeddings()"]
        T2 --> T3["Store in DB table/collection"]
        
        T4["build_index()"] --> T5["fetch_all_embeddings()"]
        T5 --> T6["faiss.IndexHNSWFlat<br/>Create in-memory index"]
        T6 --> T7["Serialize index<br/>faiss.write_index()"]
        T7 --> T8["upsert_embeddings_index()<br/>Store in DB"]
        
        T9["search(method='ann')"] --> T10["get_embeddings_index()<br/>Load from DB"]
        T10 --> T11["faiss.deserialize_index()<br/>Recreate in-memory"]
        T11 --> T12["index.search(vector, k)<br/>Returns: indices, distances"]
        T12 --> T13["search_by_id(indices)<br/>Fetch metadata"]
        T13 --> T14["Return results"]
    end
    
    subgraph "Vector Database Flow (Weaviate/Neo4j/PGVector/Pinecone)"
        V1["register()"] --> V2["insert_embeddings()"]
        V2 --> V3["Store with native vector type<br/>Auto-indexed"]
        
        V4["build_index()"] --> V5["No-op<br/>Native indexing"]
        
        V6["search(method='ann')"] --> V7["search_by_vector()"]
        V7 --> V8["Native ANN query<br/>DB manages index"]
        V8 --> V9["Return results with metadata"]
    end
```

### Feature Comparison

| Feature | PostgreSQL/MongoDB | Weaviate | Neo4j | PGVector | Pinecone |
|---------|-------------------|----------|-------|----------|----------|
| **Index Management** | Manual (faiss) | Automatic | Automatic | Automatic | Automatic |
| **Index Storage** | Separate table/collection | Internal | Internal | Internal | Cloud |
| **build_index() Required** | Yes | No | No | No | No |
| **Index Type** | faiss HNSW | Native HNSW | GDS Vector | PostgreSQL HNSW | Managed |
| **Distance Metrics** | All 4 supported | Cosine, L2 | Cosine, Euclidean | Cosine, Euclidean | Cosine, Euclidean |
| **Incremental Updates** | Manual rebuild | Automatic | Automatic | Automatic | Automatic |
| **Memory Overhead** | Index in memory during search | DB-managed | DB-managed | DB-managed | Cloud |
| **Setup Complexity** | Medium | Low | High (GDS required) | Low (extension) | Low (cloud) |

### Performance Characteristics

**Traditional Databases (PostgreSQL/MongoDB):**
- ✅ Flexible distance metric support (4 options)
- ✅ Full control over index parameters
- ✅ Can use existing database infrastructure
- ❌ Manual index building required
- ❌ Index loading overhead during search
- ❌ Separate index maintenance

**Vector Databases:**
- ✅ Automatic index management
- ✅ Optimized for vector operations
- ✅ No index deserialization overhead
- ✅ Seamless incremental updates
- ❌ Limited distance metric options (2 options)
- ❌ Additional database to manage

Sources: [deepface/modules/datastore.py:267-395](), [deepface/modules/datastore.py:519-526](), [README.md:89-97]()

## Environment Variables Reference

Complete list of environment variables for database configuration:

| Variable | Database | Format | Example |
|----------|----------|--------|---------|
| `DEEPFACE_POSTGRES_URI` | PostgreSQL | Connection URI | `postgresql://user:pass@localhost:5432/deepface` |
| `DEEPFACE_MONGO_URI` | MongoDB | Connection URI | `mongodb://user:pass@localhost:27017/deepface` |
| `DEEPFACE_WEAVIATE_URL` | Weaviate | HTTP URL | `http://localhost:8080` |
| `WEAVIATE_API_KEY` | Weaviate | API key (optional) | `your-api-key` |
| `WEAVIATE_HNSW_M` | Weaviate | Integer | `16` |
| `DEEPFACE_NEO4J_URI` | Neo4j | Connection URI | `neo4j://user:pass@localhost:7687` |
| `DEEPFACE_PINECONE_API_KEY` | Pinecone | API key | `your-api-key` |

### Docker Compose Example

The repository includes a docker-compose configuration for local testing [docker/docker-compose.yml:1-43]():

```yaml
services:
  postgres:
    image: postgres:15
    environment:
      POSTGRES_DB: deepface
      POSTGRES_USER: deepface_user
      POSTGRES_PASSWORD: deepface_pass
    ports:
      - "5433:5432"
  
  pgvector:
    image: pgvector/pgvector:pg15
    environment:
      POSTGRES_DB: deepface
      POSTGRES_USER: deepface_user
      POSTGRES_PASSWORD: deepface_pass
    ports:
      - "5434:5432"
  
  weaviate:
    image: semitechnologies/weaviate:latest
    ports:
      - "8080:8080"
    environment:
      AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED: "true"
      DEFAULT_VECTORIZER_MODULE: "none"
      PERSISTENCE_DATA_PATH: "./data"
```

Sources: [docker/docker-compose.yml:1-43](), [deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/weaviate.py:47-58]()

## Usage Examples

### Complete Registration and Search Workflow

```python
from deepface import DeepFace

# 1. Register faces to database
DeepFace.register(
    img="person1.jpg",
    img_name="john_doe",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    connection_details="postgresql://user:pass@localhost:5432/deepface"
)

DeepFace.register(
    img="person2.jpg",
    img_name="jane_smith",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres"
)

# 2. Build index for fast search (postgres/mongo only)
DeepFace.build_index(
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres"
)

# 3. Perform exact search
exact_results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    search_method="exact",
    distance_metric="cosine",
    k=5
)

# 4. Perform ANN search
ann_results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    detector_backend="retinaface",
    database_type="postgres",
    search_method="ann",
    k=20
)

for df in ann_results:
    print(f"Found {len(df)} matches")
    print(df[['img_name', 'distance', 'confidence']])
```

### Multi-Model Configuration

Different models can coexist in the same database:

```python
# Register with VGG-Face
DeepFace.register(
    img="person.jpg",
    model_name="VGG-Face",
    database_type="postgres"
)

# Register with ArcFace
DeepFace.register(
    img="person.jpg",
    model_name="ArcFace",
    database_type="postgres"
)

# Each model requires its own index
DeepFace.build_index(model_name="VGG-Face", database_type="postgres")
DeepFace.build_index(model_name="ArcFace", database_type="postgres")

# Search with specific model
results = DeepFace.search(
    img="query.jpg",
    model_name="ArcFace",
    database_type="postgres",
    search_method="ann"
)
```

### Using Vector Databases

```python
# Weaviate example
DeepFace.register(
    img="person.jpg",
    model_name="Facenet512",
    database_type="weaviate",
    connection_details="http://localhost:8080"
)

# No build_index() needed - automatic indexing
results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet512",
    database_type="weaviate",
    search_method="ann",  # Always uses ANN
    l2_normalize=True,    # Use cosine distance
    k=10
)
```

### Connection Reuse

For multiple operations, reuse the connection object:

```python
import psycopg

conn = psycopg.connect("postgresql://user:pass@localhost:5432/deepface")

# Register multiple faces
for img in ["face1.jpg", "face2.jpg", "face3.jpg"]:
    DeepFace.register(
        img=img,
        database_type="postgres",
        connection=conn
    )

# Build index
DeepFace.build_index(
    database_type="postgres",
    connection=conn
)

# Search
results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    connection=conn,
    search_method="ann"
)

conn.close()
```

Sources: [deepface/modules/datastore.py:34-136](), [deepface/modules/datastore.py:139-475](), [deepface/modules/datastore.py:478-626]()

## Error Handling and Edge Cases

### Duplicate Detection

All database implementations prevent duplicate embeddings using hash-based deduplication:

```python
# First insertion succeeds
DeepFace.register(img="person.jpg", database_type="postgres")

# Second insertion of same face is silently skipped or logged
result = DeepFace.register(img="person.jpg", database_type="postgres")
# result["inserted"] == 0
```

The uniqueness constraint is based on:
- `face_hash`: SHA256 of face pixel values
- `embedding_hash`: SHA256 of embedding vector

Sources: [deepface/modules/database/postgres.py:233-237](), [deepface/modules/database/mongo.py:196-197]()

### Missing Index Error

Attempting ANN search without building index (postgres/mongo):

```python
# This will raise ValueError
results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    search_method="ann"
)
# ValueError: No Embeddings index found for the specified parameters.
# You must run build_index first.
```

Solution: Build the index before searching [deepface/modules/database/postgres.py:192-196]()

### Empty Database Error

Searching or building index on empty database:

```python
# Raises ValueError
results = DeepFace.search(img="query.jpg", database_type="postgres")
# ValueError: No embeddings found in the database for the criteria...
# You must call register some embeddings to the database before using search.
```

Sources: [deepface/modules/datastore.py:404-409](), [deepface/modules/datastore.py:563-568]()

### Permission Errors

PostgreSQL/PGVector may encounter permission issues:

```python
# If database user lacks CREATE privilege:
# ValueError: The PostgreSQL user does not have permission to create
# the required tables ('embeddings', 'embeddings_index').
# Please ask your database administrator to grant CREATE privileges.
```

Sources: [deepface/modules/database/postgres.py:114-121](), [deepface/modules/database/pgvector.py:157-164]()

### GDS Plugin Requirement

Neo4j requires the Graph Data Science plugin:

```python
# If GDS is not installed:
# ValueError: Neo4j Graph Data Science (GDS) plugin is not installed.
# Please install the GDS plugin to use Neo4j as a database backend.
```

Sources: [deepface/modules/database/neo4j.py:56-60]()

---

# Page: Database Abstraction Layer

# Database Abstraction Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



## Purpose and Scope

The Database Abstraction Layer provides a unified interface for storing and retrieving face embeddings across multiple database backends. It enables users to switch between different database systems without modifying application code, supporting both traditional databases with external indexing and vector databases with native approximate nearest neighbor (ANN) search capabilities.

This document covers the abstract interface design, database inventory, connection management, and common operations. For information about specific database implementations and their native features, see [Vector Databases](#5.3) and [Traditional Databases](#5.4). For usage details on registration and search operations, see [Registration & Search Operations](#5.2).

**Sources:** [deepface/modules/datastore.py:1-30](), [deepface/modules/database/types.py:1-112]()

---

## Architecture Overview

The abstraction layer consists of three key components:

1. **`datastore` Module**: Entry point that provides high-level functions (`register`, `search`, `build_index`)
2. **`Database` Abstract Base Class**: Defines the contract all database implementations must follow
3. **Database Implementations**: Concrete classes for each supported database backend

### System Component Diagram

```mermaid
graph TB
    subgraph "Public API Layer"
        DatastoreModule["datastore module<br/>(register, search, build_index)"]
    end
    
    subgraph "Abstraction Layer"
        DatabaseABC["Database ABC<br/>deepface/modules/database/types.py"]
        DatabaseInventory["database_inventory<br/>Classification Registry"]
    end
    
    subgraph "Traditional Databases"
        PostgresClient["PostgresClient<br/>deepface/modules/database/postgres.py"]
        MongoDbClient["MongoDbClient<br/>deepface/modules/database/mongo.py"]
    end
    
    subgraph "Vector Databases"
        WeaviateClient["WeaviateClient<br/>deepface/modules/database/weaviate.py"]
        Neo4jClient["Neo4jClient<br/>deepface/modules/database/neo4j.py"]
        PGVectorClient["PGVectorClient<br/>deepface/modules/database/pgvector.py"]
        PineconeClient["PineconeClient<br/>(referenced, not shown)"]
    end
    
    subgraph "External Libraries"
        FaissLib["faiss<br/>IndexHNSWFlat"]
    end
    
    DatastoreModule --> DatabaseInventory
    DatastoreModule --> DatabaseABC
    
    DatabaseABC --> PostgresClient
    DatabaseABC --> MongoDbClient
    DatabaseABC --> WeaviateClient
    DatabaseABC --> Neo4jClient
    DatabaseABC --> PGVectorClient
    DatabaseABC --> PineconeClient
    
    PostgresClient --> FaissLib
    MongoDbClient --> FaissLib
    
    WeaviateClient -.-|"Native HNSW"| WeaviateClient
    Neo4jClient -.-|"GDS Vector Index"| Neo4jClient
    PGVectorClient -.-|"HNSW Index"| PGVectorClient
    PineconeClient -.-|"Managed Index"| PineconeClient
```

**Sources:** [deepface/modules/datastore.py:14-16](), [deepface/modules/database/types.py:7-112](), [deepface/modules/database/postgres.py:55-92](), [deepface/modules/database/mongo.py:21-65](), [deepface/modules/database/weaviate.py:22-64](), [deepface/modules/database/neo4j.py:22-60]()

---

## The Database Interface

The `Database` abstract base class defines the contract that all database implementations must fulfill. It is located at [deepface/modules/database/types.py:7-112]().

### Core Abstract Methods

All implementations must provide these methods:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__` | Initialize connection | `None` |
| `initialize_database` | Ensure schema/indexes exist | `None` |
| `insert_embeddings` | Batch insert embeddings | `int` |
| `fetch_all_embeddings` | Retrieve all embeddings with filters | `List[Dict[str, Any]]` |
| `close` | Close database connection | `None` |

### Optional Methods

These methods have default implementations that raise `NotImplementedError`:

| Method | Used By | Purpose |
|--------|---------|---------|
| `get_embeddings_index` | Traditional DBs | Retrieve serialized faiss index |
| `upsert_embeddings_index` | Traditional DBs | Store/update faiss index |
| `search_by_vector` | Vector DBs | Native ANN search |
| `search_by_id` | Traditional DBs (ANN) | Fetch metadata by ID after ANN search |

**Sources:** [deepface/modules/database/types.py:7-112]()

### Method Signatures and Responsibilities

```mermaid
classDiagram
    class Database {
        <<abstract>>
        +__init__(connection_details, connection)
        +initialize_database(**kwargs) void
        +insert_embeddings(embeddings, batch_size) int
        +fetch_all_embeddings(model_name, detector_backend, aligned, l2_normalized, batch_size) List
        +close() void
        +get_embeddings_index(model_name, detector_backend, aligned, l2_normalized) bytes
        +upsert_embeddings_index(model_name, detector_backend, aligned, l2_normalized, index_data) void
        +search_by_vector(vector, model_name, detector_backend, aligned, l2_normalized, limit) List
        +search_by_id(ids) List
    }
    
    class PostgresClient {
        +psycopg
        +conn
        +get_embeddings_index() bytes
        +upsert_embeddings_index() void
        +search_by_id() List
    }
    
    class MongoDbClient {
        +client
        +db
        +embeddings
        +embeddings_index
        +counters
        +get_embeddings_index() bytes
        +upsert_embeddings_index() void
        +search_by_id() List
    }
    
    class WeaviateClient {
        +client
        +url
        +search_by_vector() List
    }
    
    class Neo4jClient {
        +conn
        +GraphDatabase
        +search_by_vector() List
    }
    
    class PGVectorClient {
        +conn
        +search_by_vector() List
    }
    
    Database <|-- PostgresClient
    Database <|-- MongoDbClient
    Database <|-- WeaviateClient
    Database <|-- Neo4jClient
    Database <|-- PGVectorClient
```

**Sources:** [deepface/modules/database/types.py:7-112](), [deepface/modules/database/postgres.py:55-341](), [deepface/modules/database/mongo.py:21-315](), [deepface/modules/database/weaviate.py:22-306](), [deepface/modules/database/neo4j.py:22-348]()

---

## Database Inventory and Classification

The `database_inventory` data structure (referenced at [deepface/modules/datastore.py:16]()) classifies databases into two categories based on their indexing capabilities:

### Database Classification Table

| Database Type | `is_vector_db` | Indexing Strategy | Client Class | Connection Environment Variable |
|--------------|----------------|-------------------|--------------|--------------------------------|
| `postgres` | `False` | External faiss | `PostgresClient` | `DEEPFACE_POSTGRES_URI` |
| `mongo` | `False` | External faiss | `MongoDbClient` | `DEEPFACE_MONGO_URI` |
| `weaviate` | `True` | Native HNSW | `WeaviateClient` | `DEEPFACE_WEAVIATE_URL` |
| `neo4j` | `True` | GDS Vector Index | `Neo4jClient` | `DEEPFACE_NEO4J_URI` |
| `pgvector` | `True` | Native HNSW | `PGVectorClient` | `DEEPFACE_POSTGRES_URI` |
| `pinecone` | `True` | Managed Cloud Index | `PineconeClient` | `DEEPFACE_PINECONE_API_KEY` |

The `is_vector_db` flag determines:
- Whether the database manages its own ANN indexes (`True`) or requires external faiss indexing (`False`)
- Which search path is taken in the `search` function ([deepface/modules/datastore.py:267-395]())
- Whether `build_index` needs to be called ([deepface/modules/datastore.py:519-526]())

**Sources:** [deepface/modules/datastore.py:16](), [deepface/modules/datastore.py:267](), [deepface/modules/datastore.py:519-526]()

---

## Connection Management

The `__connect_database` function at [deepface/modules/datastore.py:692-749]() establishes database connections using a flexible three-tier approach.

### Connection Priority Order

```mermaid
flowchart TD
    Start["__connect_database<br/>(database_type, connection_details, connection)"]
    
    CheckConnection{"connection<br/>parameter<br/>provided?"}
    UseConnection["Use existing<br/>connection object"]
    
    CheckDetails{"connection_details<br/>parameter<br/>provided?"}
    UseDetails["Use connection_details<br/>(dict or string)"]
    
    CheckEnv{"Environment<br/>variable<br/>set?"}
    UseEnv["Read from env var<br/>(DEEPFACE_*_URI)"]
    
    RaiseError["Raise ValueError:<br/>Connection info not found"]
    
    GetClient["Retrieve database client<br/>from database_inventory"]
    Initialize["client = ClientClass<br/>(connection_details, connection)"]
    InitDB["client.initialize_database()"]
    Return["Return db_client"]
    
    Start --> CheckConnection
    CheckConnection -->|Yes| UseConnection
    CheckConnection -->|No| CheckDetails
    
    CheckDetails -->|Yes| UseDetails
    CheckDetails -->|No| CheckEnv
    
    CheckEnv -->|Yes| UseEnv
    CheckEnv -->|No| RaiseError
    
    UseConnection --> GetClient
    UseDetails --> GetClient
    UseEnv --> GetClient
    
    GetClient --> Initialize
    Initialize --> InitDB
    InitDB --> Return
```

**Sources:** [deepface/modules/datastore.py:692-749]()

### Connection Parameter Flexibility

Each database client accepts connection information in three forms:

1. **Existing Connection Object**: Pass a pre-configured connection
   ```python
   # Example from PostgresClient
   connection = psycopg.connect("postgresql://...")
   db_client = PostgresClient(connection=connection)
   ```
   [deepface/modules/database/postgres.py:72-74]()

2. **Connection Details Dictionary**: Pass structured connection parameters
   ```python
   # Example from MongoDbClient
   connection_details = {"host": "localhost", "port": 27017}
   db_client = MongoDbClient(connection_details=connection_details)
   ```
   [deepface/modules/database/mongo.py:56-59]()

3. **Connection String**: Pass a URI-formatted connection string
   ```python
   # Example from PostgresClient
   connection_details = "postgresql://user:pass@host:5432/deepface"
   db_client = PostgresClient(connection_details=connection_details)
   ```
   [deepface/modules/database/postgres.py:84-85]()

If none are provided, clients fall back to environment variables ([deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/mongo.py:49-54]()).

**Sources:** [deepface/modules/database/postgres.py:56-90](), [deepface/modules/database/mongo.py:26-59](), [deepface/modules/database/weaviate.py:27-64]()

---

## Common Operations

All database implementations support a core set of operations with consistent interfaces.

### Insert Embeddings Flow

```mermaid
sequenceDiagram
    participant Caller
    participant Datastore as datastore.register
    participant DBClient as Database Client
    participant DB as Database
    
    Caller->>Datastore: register(img, model_name, ...)
    Datastore->>Datastore: __get_embeddings(img)
    Note over Datastore: Extract face embeddings<br/>using representation module
    
    Datastore->>Datastore: Prepare embedding_records<br/>(id, img_name, face, embedding, ...)
    
    Datastore->>DBClient: insert_embeddings(embedding_records, batch_size)
    
    loop For each batch
        DBClient->>DBClient: Calculate face_hash<br/>sha256(face.tolist())
        DBClient->>DBClient: Calculate embedding_hash<br/>sha256(embedding_bytes)
        DBClient->>DB: INSERT with UNIQUE constraint
        DB-->>DBClient: Success or DuplicateError
    end
    
    DBClient-->>Datastore: inserted_count
    Datastore-->>Caller: {"inserted": count}
```

**Sources:** [deepface/modules/datastore.py:34-136](), [deepface/modules/database/postgres.py:198-269](), [deepface/modules/database/mongo.py:174-233]()

### Embedding Record Structure

All implementations store embeddings with consistent metadata:

| Field | Type | Purpose |
|-------|------|---------|
| `id` | int/str | Auto-generated primary key |
| `img_name` | str | Image identifier |
| `face` | bytes/blob | Serialized numpy array of detected face |
| `face_shape` | int[] | Dimensions of face array |
| `model_name` | str | Recognition model used |
| `detector_backend` | str | Face detector used |
| `aligned` | bool | Whether face alignment was applied |
| `l2_normalized` | bool | Whether embeddings are L2 normalized |
| `embedding` | float[] | Vector embedding |
| `face_hash` | str | SHA-256 hash of face array |
| `embedding_hash` | str | SHA-256 hash of embedding |
| `created_at` | timestamp | Insertion timestamp |

The combination of `face_hash` and `embedding_hash` provides uniqueness constraints ([deepface/modules/database/postgres.py:234-237](), [deepface/modules/database/mongo.py:196-197]()).

**Sources:** [deepface/modules/datastore.py:117-127](), [deepface/modules/database/postgres.py:210-251](), [deepface/modules/database/mongo.py:186-218]()

### Fetch All Embeddings

The `fetch_all_embeddings` method retrieves all embeddings matching specific criteria:

```python
# Signature from Database ABC
def fetch_all_embeddings(
    self,
    model_name: str,
    detector_backend: str,
    aligned: bool,
    l2_normalized: bool,
    batch_size: int = 1000,
) -> List[Dict[str, Any]]
```

Implementations use batch fetching to handle large datasets efficiently:
- PostgreSQL: Server-side cursor with `fetchmany` ([deepface/modules/database/postgres.py:288-306]())
- MongoDB: Client-side cursor with `batch_size` parameter ([deepface/modules/database/mongo.py:255-285]())
- Weaviate: GraphQL query with pagination ([deepface/modules/database/weaviate.py:212-232]())

**Sources:** [deepface/modules/database/types.py:34-45](), [deepface/modules/database/postgres.py:270-307](), [deepface/modules/database/mongo.py:235-286]()

---

## Implementation-Specific Behaviors

### Traditional Databases with External Indexing

PostgreSQL and MongoDB require external faiss indexing for ANN search.

#### Index Storage Pattern

```mermaid
flowchart TD
    BuildIndex["build_index()<br/>deepface/modules/datastore.py:478"]
    
    FetchEmbeddings["fetch_all_embeddings()<br/>Get all embeddings<br/>matching criteria"]
    
    CheckExisting{"Existing<br/>index<br/>found?"}
    LoadIndex["Load faiss index<br/>from database"]
    CreateIndex["Create new<br/>faiss.IndexHNSWFlat"]
    
    GetUnindexed["Filter unindexed<br/>embeddings"]
    
    AddVectors["faiss.add_with_ids()<br/>Batch add vectors"]
    
    SerializeIndex["faiss.write_index()<br/>to temporary file"]
    
    UpsertDB["upsert_embeddings_index()<br/>Store in embeddings_index table"]
    
    BuildIndex --> FetchEmbeddings
    FetchEmbeddings --> CheckExisting
    
    CheckExisting -->|Yes| LoadIndex
    CheckExisting -->|No| CreateIndex
    
    LoadIndex --> GetUnindexed
    CreateIndex --> GetUnindexed
    
    GetUnindexed --> AddVectors
    AddVectors --> SerializeIndex
    SerializeIndex --> UpsertDB
```

**Index Storage Tables:**
- PostgreSQL: `embeddings_index` table ([deepface/modules/database/postgres.py:39-51]())
- MongoDB: `embeddings_index` collection ([deepface/modules/database/mongo.py:63](), [deepface/modules/database/mongo.py:84-93]())

**Sources:** [deepface/modules/datastore.py:478-626](), [deepface/modules/database/postgres.py:130-160](), [deepface/modules/database/mongo.py:101-136]()

#### ANN Search with Faiss

When `search_method="ann"` for traditional databases:

1. Retrieve serialized index: `get_embeddings_index()` ([deepface/modules/datastore.py:277-284]())
2. Deserialize: `faiss.deserialize_index()` ([deepface/modules/datastore.py:284]())
3. Query: `index.search(query_vector, k)` ([deepface/modules/datastore.py:289]())
4. Map IDs to metadata: `search_by_id(ids)` ([deepface/modules/datastore.py:333-336]())

**Sources:** [deepface/modules/datastore.py:269-339]()

### Vector Databases with Native Indexing

Vector databases handle indexing internally and provide native ANN search.

#### Database-Specific Index Configuration

| Database | Index Type | Distance Metric Control | Configuration Location |
|----------|-----------|-------------------------|------------------------|
| Weaviate | HNSW | `vectorIndexConfig.distance` | Schema creation [deepface/modules/database/weaviate.py:93-116]() |
| Neo4j | GDS Vector Index | `vector.similarity_function` | Index creation query [deepface/modules/database/neo4j.py:94-110]() |
| PGVector | HNSW | Operator selection (`<=>` or `<->`) | Index creation statement [deepface/modules/database/pgvector.py:132-138]() |

**Distance Metric Mapping:**
- `l2_normalized=True` → Cosine similarity
- `l2_normalized=False` → Euclidean distance (L2)

#### Native Search Implementation

Vector databases implement `search_by_vector()`:

```mermaid
flowchart LR
    SearchCall["search_by_vector<br/>(vector, limit)"]
    
    Weaviate["Weaviate:<br/>with_near_vector()"]
    Neo4j["Neo4j:<br/>db.index.vector.queryNodes()"]
    PGVector["PGVector:<br/>ORDER BY embedding &lt;=&gt; vector"]
    
    Results["Return:<br/>[{id, img_name, distance}]"]
    
    SearchCall --> Weaviate
    SearchCall --> Neo4j
    SearchCall --> PGVector
    
    Weaviate --> Results
    Neo4j --> Results
    PGVector --> Results
```

**Sources:** [deepface/modules/database/weaviate.py:234-281](), [deepface/modules/database/neo4j.py:245-315](), [deepface/modules/database/pgvector.py:307-366]()

---

## Schema Initialization Patterns

All implementations follow a lazy initialization pattern to ensure required schemas exist.

### Schema Check Caching

A module-level dictionary `_SCHEMA_CHECKED` prevents redundant schema checks:

```python
_SCHEMA_CHECKED: Dict[str, bool] = {}
```

Implementations:
- PostgreSQL: Keys by DSN ([deepface/modules/database/postgres.py:19](), [deepface/modules/database/postgres.py:100-102]())
- Weaviate: Keys by class name ([deepface/modules/database/weaviate.py:18](), [deepface/modules/database/weaviate.py:85-87]())
- Neo4j: Keys by node label ([deepface/modules/database/neo4j.py:18](), [deepface/modules/database/neo4j.py:90-92]())

### Dynamic Schema Naming

Vector databases create separate schemas per configuration:

**Weaviate Class Name Generation:**
```python
# deepface/modules/database/weaviate.py:289-305
def __generate_class_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

Example: `Embeddings_vggface_opencv_aligned_norm`

**PGVector Table Name Generation:**
```python
# deepface/modules/database/pgvector.py:368-384
def __generate_table_name(model_name, detector_backend, aligned, l2_normalized):
    class_name_attributes = [
        model_name.replace("-", ""),
        detector_backend,
        "Aligned" if aligned else "Unaligned",
        "Norm" if l2_normalized else "Raw",
    ]
    return "Embeddings_" + "_".join(class_name_attributes).lower()
```

This allows different model configurations to coexist in the same database instance.

**Sources:** [deepface/modules/database/postgres.py:19](), [deepface/modules/database/weaviate.py:18](), [deepface/modules/database/weaviate.py:289-305](), [deepface/modules/database/pgvector.py:368-384](), [deepface/modules/database/neo4j.py:18](), [deepface/modules/database/neo4j.py:331-347]()

---

## Environment Variables

The abstraction layer supports configuration via environment variables for all connection parameters.

### Supported Environment Variables

| Variable | Database | Default Port | Example Value |
|----------|----------|--------------|---------------|
| `DEEPFACE_POSTGRES_URI` | PostgreSQL, PGVector | 5432 | `postgresql://user:pass@localhost:5432/deepface` |
| `DEEPFACE_MONGO_URI` | MongoDB | 27017 | `mongodb://user:pass@localhost:27017/deepface` |
| `DEEPFACE_WEAVIATE_URL` | Weaviate | 8080 | `http://localhost:8080` |
| `DEEPFACE_NEO4J_URI` | Neo4j | 7687 | `neo4j://user:pass@localhost:7687` |
| `DEEPFACE_PINECONE_API_KEY` | Pinecone | N/A | API key string |
| `WEAVIATE_API_KEY` | Weaviate (optional) | N/A | API key for authenticated instances |

Environment variables are checked as a fallback when `connection_details` and `connection` are not provided:
- [deepface/modules/database/postgres.py:76]()
- [deepface/modules/database/mongo.py:49]()
- [deepface/modules/database/weaviate.py:47]()
- [deepface/modules/database/neo4j.py:41]()

**Sources:** [deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/mongo.py:49-54](), [deepface/modules/database/weaviate.py:47-58](), [deepface/modules/database/neo4j.py:41-47]()

---

## Error Handling

The abstraction layer defines custom exceptions for consistent error reporting.

### DuplicateEntryError

Raised when attempting to insert embeddings that already exist (based on `face_hash` and `embedding_hash`):
- PostgreSQL: Catches `psycopg.errors.UniqueViolation` ([deepface/modules/database/postgres.py:261-268]())
- MongoDB: Catches `DuplicateKeyError` and `BulkWriteError` ([deepface/modules/database/mongo.py:225-231]())

**Sources:** [deepface/modules/database/postgres.py:261-268](), [deepface/modules/database/mongo.py:225-231]()

### Connection Errors

All clients raise `ValueError` with descriptive messages when:
- Required dependencies are missing ([deepface/modules/database/postgres.py:62-68]())
- Connection information is not provided ([deepface/modules/database/postgres.py:77-82]())
- Database extensions are not installed ([deepface/modules/database/pgvector.py:78-81]())

**Sources:** [deepface/modules/database/postgres.py:62-82](), [deepface/modules/database/mongo.py:32-39](), [deepface/modules/database/pgvector.py:78-81]()

---

# Page: Registration & Search Operations

# Registration & Search Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



## Purpose and Scope

This page documents the database-backed face registration and search operations provided by DeepFace's `register` and `search` functions. These functions enable stateless facial recognition by explicitly storing and querying face embeddings in supported databases (PostgreSQL, MongoDB, Weaviate, Neo4j, PGVector, Pinecone).

For file-based face recognition using pickle datastores, see [Face Recognition](#4.2). For database abstraction layer details, see [Database Abstraction Layer](#5.1). For specific database implementations, see [Vector Databases](#5.3) and [Traditional Databases](#5.4). For index building and ANN search mechanics, see [Index Building & ANN Search](#5.5).

---

## Operation Workflow

The registration and search workflow follows a stateless pattern where embeddings are explicitly managed:

```mermaid
graph TB
    subgraph "Registration Flow"
        RegInput["Input Image(s)"]
        RegDetect["Face Detection"]
        RegEmbed["Embedding Extraction"]
        RegStore["Store in Database"]
        RegOutput["Registration Result"]
        
        RegInput --> RegDetect
        RegDetect --> RegEmbed
        RegEmbed --> RegStore
        RegStore --> RegOutput
    end
    
    subgraph "Search Flow"
        SearchInput["Query Image"]
        SearchDetect["Face Detection"]
        SearchEmbed["Embedding Extraction"]
        SearchQuery["Database Query<br/>(exact or ANN)"]
        SearchMatch["Distance Calculation"]
        SearchFilter["Threshold Filtering"]
        SearchOutput["Search Results DataFrame"]
        
        SearchInput --> SearchDetect
        SearchDetect --> SearchEmbed
        SearchEmbed --> SearchQuery
        SearchQuery --> SearchMatch
        SearchMatch --> SearchFilter
        SearchFilter --> SearchOutput
    end
    
    RegStore -.-> |"stored embeddings"| SearchQuery
    BuildIndex["build_index function<br/>(optional)"]
    BuildIndex -.-> |"creates ANN index"| SearchQuery
```

**Workflow: Registration and Search Operations**

The registration flow stores face embeddings in the database, while the search flow queries them. An optional index building step enables faster approximate nearest neighbor (ANN) search.

**Sources:** [deepface/modules/datastore.py:34-136](), [deepface/modules/datastore.py:139-475]()

---

## Register Function

The `register` function extracts face embeddings from images and stores them in the database with associated metadata.

### Function Signature

```python
def register(
    img: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    img_name: Optional[str] = None,
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    enforce_detection: bool = True,
    align: bool = True,
    l2_normalize: bool = False,
    expand_percentage: int = 0,
    normalization: str = "base",
    anti_spoofing: bool = False,
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    connection: Any = None,
) -> Dict[str, Any]
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `img` | str/array/list | Required | Image path(s), numpy array(s), or file object(s) to register |
| `img_name` | str | None | Image identifier to store; auto-generated if not provided |
| `model_name` | str | "VGG-Face" | Face recognition model (VGG-Face, Facenet, ArcFace, etc.) |
| `detector_backend` | str | "opencv" | Face detector (opencv, mtcnn, retinaface, etc.) |
| `l2_normalize` | bool | False | Enable L2 normalization of embeddings (unit vectors) |
| `database_type` | str | "postgres" | Database backend (postgres, mongo, weaviate, neo4j, pgvector, pinecone) |
| `connection_details` | dict/str | None | Database connection string or dictionary |
| `connection` | Any | None | Existing database connection object |

### Registration Process

```mermaid
graph TB
    Start["register() called"]
    Connect["__connect_database()<br/>Connect to DB"]
    GetEmbed["__get_embeddings()<br/>Extract faces & embeddings"]
    PrepRecord["Prepare embedding_records<br/>with metadata"]
    Insert["db_client.insert_embeddings()<br/>Batch insert to database"]
    Close["db_client.close()<br/>(if connection created internally)"]
    Return["Return {'inserted': count}"]
    
    Start --> Connect
    Connect --> GetEmbed
    GetEmbed --> PrepRecord
    PrepRecord --> Insert
    Insert --> Close
    Close --> Return
    
    PrepRecord -.-> Record["embedding_record:<br/>- id: None<br/>- img_name<br/>- face (array)<br/>- model_name<br/>- detector_backend<br/>- embedding<br/>- aligned<br/>- l2_normalized"]
```

**Diagram: Registration Process Flow**

**Sources:** [deepface/modules/datastore.py:34-136]()

### Database Record Structure

Each registered embedding is stored with the following information:

| Field | Type | Description |
|-------|------|-------------|
| `id` | int/str | Database-assigned unique identifier |
| `img_name` | str | Image identifier or filename |
| `face` | bytes | Serialized face image (numpy array) |
| `face_shape` | list[int] | Shape of the face array |
| `model_name` | str | Recognition model used |
| `detector_backend` | str | Detector backend used |
| `aligned` | bool | Whether face alignment was performed |
| `l2_normalized` | bool | Whether embedding is L2 normalized |
| `embedding` | list[float] | Face embedding vector |
| `face_hash` | str | SHA256 hash of face data (for uniqueness) |
| `embedding_hash` | str | SHA256 hash of embedding (for uniqueness) |
| `created_at` | timestamp | Registration timestamp |

**Sources:** [deepface/modules/datastore.py:109-127](), [deepface/modules/database/postgres.py:21-51]()

### Example Usage

```python
from deepface import DeepFace

# Register a single image
result = DeepFace.register(
    img="person1.jpg",
    img_name="john_doe",
    model_name="Facenet",
    database_type="postgres",
    connection_details="postgresql://user:pass@localhost/deepface"
)
# Returns: {'inserted': 1}

# Register multiple faces from one image
result = DeepFace.register(
    img="group_photo.jpg",
    model_name="ArcFace",
    l2_normalize=True,  # Enable for ANN search with cosine similarity
    database_type="weaviate"
)
# Returns: {'inserted': 3}  # if 3 faces detected
```

**Sources:** [README.md:82-88](), [deepface/DeepFace.py:724-748]()

---

## Search Function

The `search` function queries the database to find faces matching a query image. It supports both exact search and approximate nearest neighbor (ANN) search.

### Function Signature

```python
def search(
    img: Union[str, NDArray[Any], IO[bytes], List[str], List[NDArray[Any]], List[IO[bytes]]],
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    distance_metric: str = "cosine",
    enforce_detection: bool = True,
    align: bool = True,
    l2_normalize: bool = False,
    expand_percentage: int = 0,
    normalization: str = "base",
    anti_spoofing: bool = False,
    similarity_search: bool = False,
    k: Optional[int] = None,
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    connection: Any = None,
    search_method: str = "exact",
) -> List[pd.DataFrame]
```

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `img` | str/array/list | Required | Query image(s) to search for |
| `search_method` | str | "exact" | Search method: "exact" or "ann" |
| `distance_metric` | str | "cosine" | Distance metric (cosine, euclidean, angular, euclidean_l2) |
| `similarity_search` | bool | False | If True, return similar faces; if False, verify identity |
| `k` | int | None | Number of top results to return (default: all within threshold) |
| `l2_normalize` | bool | False | Must match registration setting |

### Search Methods

DeepFace supports two search strategies:

#### Exact Search

Exact search computes distances between the query embedding and all stored embeddings:

```mermaid
graph LR
    Query["Query Embedding"]
    FetchAll["db_client.fetch_all_embeddings()<br/>Retrieve all stored embeddings"]
    CalcDist["Calculate Distance<br/>for each stored embedding"]
    Filter["Filter by threshold<br/>similarity_search=False"]
    Sort["Sort by distance<br/>ascending"]
    TopK["Apply k limit<br/>if specified"]
    Result["Return DataFrame(s)"]
    
    Query --> FetchAll
    FetchAll --> CalcDist
    CalcDist --> Filter
    Filter --> Sort
    Sort --> TopK
    TopK --> Result
```

**Diagram: Exact Search Process**

**Sources:** [deepface/modules/datastore.py:397-471]()

#### ANN Search

Approximate Nearest Neighbor (ANN) search uses pre-built indexes for faster retrieval on large databases:

```mermaid
graph TB
    subgraph "Traditional Databases (Postgres, Mongo)"
        QueryTrad["Query Embedding"]
        LoadFaiss["Load Faiss index<br/>db_client.get_embeddings_index()"]
        FaissSearch["faiss.search()<br/>IndexHNSWFlat"]
        MapIDs["db_client.search_by_id()<br/>Map IDs to img_name"]
        ResultTrad["Return DataFrame"]
        
        QueryTrad --> LoadFaiss
        LoadFaiss --> FaissSearch
        FaissSearch --> MapIDs
        MapIDs --> ResultTrad
    end
    
    subgraph "Vector Databases (Weaviate, Neo4j, etc)"
        QueryVec["Query Embedding"]
        NativeSearch["db_client.search_by_vector()<br/>Native vector index"]
        ResultVec["Return DataFrame<br/>with distances"]
        
        QueryVec --> NativeSearch
        NativeSearch --> ResultVec
    end
```

**Diagram: ANN Search Methods by Database Type**

**Sources:** [deepface/modules/datastore.py:269-339](), [deepface/modules/datastore.py:341-395]()

### Distance Metric Handling

The search function automatically adjusts distance metrics based on `l2_normalize` and `search_method`:

```mermaid
graph TD
    Start{search_method?}
    Start -->|"ann"| ANN{l2_normalize?}
    Start -->|"exact"| Exact{l2_normalize && metric==euclidean?}
    
    ANN -->|True| Cosine["distance_metric = 'cosine'<br/>(cosine similarity on unit vectors)"]
    ANN -->|False| Euclidean["distance_metric = 'euclidean'<br/>(L2 distance)"]
    
    Exact -->|True| EuclideanL2["distance_metric = 'euclidean_l2'<br/>(L2 on normalized vectors)"]
    Exact -->|False| Original["Use original distance_metric"]
    
    Cosine --> Proceed["Proceed with search"]
    Euclidean --> Proceed
    EuclideanL2 --> Proceed
    Original --> Proceed
```

**Diagram: Distance Metric Selection Logic**

**Sources:** [deepface/modules/datastore.py:229-244]()

### Search Result Structure

The `search` function returns a list of pandas DataFrames (one per detected face in query image):

| Column | Type | Description |
|--------|------|-------------|
| `id` | int/str | Database record ID |
| `img_name` | str | Registered image name |
| `model_name` | str | Recognition model |
| `detector_backend` | str | Detector backend |
| `aligned` | bool | Face alignment flag |
| `l2_normalized` | bool | L2 normalization flag |
| `search_method` | str | "exact" or "ann" |
| `target_x`, `target_y` | int | Bounding box coordinates in database image |
| `target_w`, `target_h` | int | Bounding box dimensions |
| `threshold` | float | Distance threshold for verification |
| `distance_metric` | str | Distance metric used |
| `distance` | float | Calculated distance (lower = more similar) |
| `confidence` | float | Confidence score (0-100, higher = more confident match) |

**Sources:** [deepface/modules/datastore.py:207-225]()

### Example Usage

```python
from deepface import DeepFace

# Exact search (slower, accurate)
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="exact",
    k=5  # Return top 5 matches
)
print(dfs[0].head())  # DataFrame for first detected face

# ANN search (faster, approximate)
# First build index (one-time operation)
DeepFace.build_index(
    model_name="Facenet",
    database_type="postgres"
)

# Then search with ANN
dfs = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    database_type="postgres",
    search_method="ann",
    l2_normalize=True,  # Must match registration
    k=10
)

# Similarity search (return visually similar faces, not identity verification)
dfs = DeepFace.search(
    img="celebrity.jpg",
    similarity_search=True,  # Don't filter by threshold
    k=10
)
```

**Sources:** [README.md:86-98](), [deepface/DeepFace.py:749-841]()

---

## Connection Management

DeepFace provides three ways to specify database connections:

### 1. Environment Variables

Set environment variables for database connections:

| Database | Environment Variable |
|----------|---------------------|
| PostgreSQL | `DEEPFACE_POSTGRES_URI` |
| MongoDB | `DEEPFACE_MONGO_URI` |
| Weaviate | `DEEPFACE_WEAVIATE_URL`, `WEAVIATE_API_KEY` (optional) |
| Neo4j | `DEEPFACE_NEO4J_URI` |
| PGVector | `DEEPFACE_POSTGRES_URI` (same as PostgreSQL) |
| Pinecone | `DEEPFACE_PINECONE_API_KEY` |

```python
import os
os.environ["DEEPFACE_POSTGRES_URI"] = "postgresql://user:pass@localhost:5432/deepface"

# No connection_details needed
DeepFace.register(img="face.jpg", database_type="postgres")
DeepFace.search(img="query.jpg", database_type="postgres")
```

**Sources:** [deepface/modules/database/postgres.py:76-82](), [deepface/modules/database/mongo.py:49-54](), [deepface/modules/database/weaviate.py:47-58]()

### 2. Connection Details Parameter

Pass connection information directly:

```python
# String format (connection URI)
DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection_details="postgresql://user:pass@localhost:5432/deepface"
)

# Dictionary format
DeepFace.register(
    img="face.jpg",
    database_type="postgres",
    connection_details={
        "host": "localhost",
        "port": 5432,
        "user": "deepface_user",
        "password": "deepface_pass",
        "dbname": "deepface"
    }
)
```

**Sources:** [deepface/modules/datastore.py:46-47](), [deepface/modules/database/postgres.py:84-89]()

### 3. Reusing Existing Connections

For multiple operations, reuse a database connection to avoid connection overhead:

```python
import psycopg

# Create connection once
conn = psycopg.connect("postgresql://user:pass@localhost/deepface")

# Reuse for multiple operations
DeepFace.register(
    img="person1.jpg",
    database_type="postgres",
    connection=conn
)

DeepFace.register(
    img="person2.jpg",
    database_type="postgres",
    connection=conn
)

results = DeepFace.search(
    img="query.jpg",
    database_type="postgres",
    connection=conn
)

# Close when done
conn.close()
```

**Sources:** [deepface/modules/datastore.py:47](), [deepface/modules/database/postgres.py:72-74]()

### Connection Lifecycle

```mermaid
graph TB
    Start["register() or search() called"]
    HasConn{connection<br/>parameter?}
    HasDetails{connection_details<br/>parameter?}
    HasEnv{Environment<br/>variable set?}
    
    CreateConn["Create new connection<br/>from details/env"]
    UseConn["Use provided connection"]
    Error["Raise ValueError:<br/>No connection info"]
    
    Process["Execute operation"]
    
    InternalConn{Connection created<br/>internally?}
    CloseConn["db_client.close()"]
    KeepOpen["Keep connection open<br/>(user manages it)"]
    
    Start --> HasConn
    HasConn -->|Yes| UseConn
    HasConn -->|No| HasDetails
    HasDetails -->|Yes| CreateConn
    HasDetails -->|No| HasEnv
    HasEnv -->|Yes| CreateConn
    HasEnv -->|No| Error
    
    UseConn --> Process
    CreateConn --> Process
    
    Process --> InternalConn
    InternalConn -->|Yes| CloseConn
    InternalConn -->|No| KeepOpen
```

**Diagram: Database Connection Lifecycle**

**Sources:** [deepface/modules/datastore.py:90-134](), [deepface/modules/datastore.py:248-252]()

---

## Database Type Selection

The `database_type` parameter determines which database backend to use:

```mermaid
graph TB
    Inventory["database_inventory<br/>(database/inventory.py)"]
    
    subgraph "Vector Databases (is_vector_db=True)"
        Weaviate["weaviate<br/>WeaviateClient"]
        Neo4j["neo4j<br/>Neo4jClient"]
        PGVector["pgvector<br/>PGVectorClient"]
        Pinecone["pinecone<br/>PineconeClient"]
    end
    
    subgraph "Traditional Databases (is_vector_db=False)"
        Postgres["postgres<br/>PostgresClient"]
        Mongo["mongo<br/>MongoDbClient"]
    end
    
    Inventory -.-> |"Manages indexes natively"| Weaviate
    Inventory -.-> |"Manages indexes natively"| Neo4j
    Inventory -.-> |"Manages indexes natively"| PGVector
    Inventory -.-> |"Manages indexes natively"| Pinecone
    
    Inventory -.-> |"Requires external Faiss index"| Postgres
    Inventory -.-> |"Requires external Faiss index"| Mongo
```

**Diagram: Database Type Architecture**

Each database type is distinguished by whether it manages vector indexes natively (`is_vector_db=True`) or requires external Faiss indexes for ANN search (`is_vector_db=False`).

**Sources:** [deepface/modules/database/inventory.py](), [deepface/modules/datastore.py:267-268](), [deepface/modules/datastore.py:522-526]()

### Database Feature Matrix

| Database | Type | Native ANN | Index Building | Distance Metrics | Setup Complexity |
|----------|------|------------|----------------|------------------|------------------|
| PostgreSQL | Traditional | No (Faiss) | `build_index()` required | All supported | Low |
| MongoDB | Traditional | No (Faiss) | `build_index()` required | All supported | Low |
| Weaviate | Vector | Yes (HNSW) | Automatic | Cosine, L2 | Medium |
| Neo4j | Vector | Yes (GDS) | Automatic | Cosine, Euclidean | High (requires GDS plugin) |
| PGVector | Vector | Yes (HNSW) | Automatic | Cosine, L2 | Medium (requires extension) |
| Pinecone | Vector | Yes (managed) | Automatic | Cosine, Euclidean | Low (cloud service) |

**Sources:** Documentation inferred from [deepface/modules/database/]() implementations

---

## Unique Constraint Handling

DeepFace prevents duplicate embeddings using hash-based uniqueness constraints:

```mermaid
graph TB
    Face["Face Image Array"]
    Embedding["Embedding Vector"]
    
    FaceJSON["JSON serialization<br/>json.dumps(face.tolist())"]
    EmbedBytes["Binary packing<br/>struct.pack()"]
    
    FaceHash["face_hash<br/>SHA256(face_json)"]
    EmbedHash["embedding_hash<br/>SHA256(embedding_bytes)"]
    
    Constraint["UNIQUE (face_hash, embedding_hash)<br/>Database constraint"]
    
    Insert["insert_embeddings()"]
    Check{Duplicate?}
    Success["Insert successful"]
    Skip["Log warning<br/>Skip duplicate"]
    
    Face --> FaceJSON
    Embedding --> EmbedBytes
    FaceJSON --> FaceHash
    EmbedBytes --> EmbedHash
    
    FaceHash --> Constraint
    EmbedHash --> Constraint
    
    Constraint --> Insert
    Insert --> Check
    Check -->|No| Success
    Check -->|Yes| Skip
```

**Diagram: Duplicate Detection Mechanism**

**Sources:** [deepface/modules/database/postgres.py:230-252](), [deepface/modules/database/mongo.py:196-217]()

### Handling Duplicates

When duplicate embeddings are detected:

1. **Single insertion**: Logs a warning and returns `inserted=0`
2. **Batch insertion**: Raises `DuplicateEntryError` to alert the user

```python
# Single face - silently skips duplicate
result = DeepFace.register(img="same_person.jpg")
# Returns: {'inserted': 0} if duplicate detected

# Batch processing
try:
    result = DeepFace.register(img=["face1.jpg", "face2.jpg", "face1.jpg"])
except DuplicateEntryError:
    # Handle duplicate in batch
    pass
```

**Sources:** [deepface/modules/database/postgres.py:261-268](), [deepface/modules/database/mongo.py:220-231]()

---

## Performance Considerations

### Exact Search Performance

Exact search retrieves and compares all embeddings:

- **Time Complexity**: O(n) where n = number of stored embeddings
- **Best for**: Small to medium databases (< 10,000 embeddings)
- **Advantage**: Guaranteed exact results

### ANN Search Performance

ANN search uses HNSW (Hierarchical Navigable Small World) indexes:

- **Time Complexity**: O(log n) average case
- **Best for**: Large databases (> 10,000 embeddings)
- **Trade-off**: Slightly lower recall for significantly faster search
- **Index Building**: One-time cost, O(n log n)

**Sources:** [deepface/modules/datastore.py:478-603]()

### Optimization Strategies

1. **L2 Normalization**: Enable for cosine similarity on ANN search
   ```python
   # Registration
   DeepFace.register(img="face.jpg", l2_normalize=True)
   
   # Search (must match)
   DeepFace.search(img="query.jpg", l2_normalize=True, search_method="ann")
   ```

2. **Batch Registration**: Register multiple faces in one call
   ```python
   DeepFace.register(img=["face1.jpg", "face2.jpg", ...], batch_size=100)
   ```

3. **Connection Reuse**: Avoid connection overhead
   ```python
   conn = psycopg.connect(...)
   for img in images:
       DeepFace.register(img=img, connection=conn)
   conn.close()
   ```

4. **Limit Results**: Use `k` parameter to limit returned matches
   ```python
   dfs = DeepFace.search(img="query.jpg", k=10)  # Top 10 only
   ```

**Sources:** [deepface/modules/datastore.py:96-108](), [deepface/modules/datastore.py:254-265]()

---

## Complete Example: Multi-Person Registration and Search

```python
from deepface import DeepFace
import os

# Set up database connection
os.environ["DEEPFACE_POSTGRES_URI"] = "postgresql://user:pass@localhost/deepface"

# Register multiple people
people = [
    ("john_doe", "photos/john1.jpg"),
    ("jane_smith", "photos/jane1.jpg"),
    ("bob_jones", "photos/bob1.jpg"),
]

for name, photo in people:
    result = DeepFace.register(
        img=photo,
        img_name=name,
        model_name="Facenet",
        detector_backend="retinaface",
        l2_normalize=True,
        database_type="postgres"
    )
    print(f"Registered {name}: {result}")

# Build index for fast search
DeepFace.build_index(
    model_name="Facenet",
    l2_normalize=True,
    database_type="postgres"
)

# Search with query image
query_results = DeepFace.search(
    img="query/unknown_person.jpg",
    model_name="Facenet",
    detector_backend="retinaface",
    l2_normalize=True,
    search_method="ann",
    k=3,  # Top 3 matches
    database_type="postgres"
)

# Process results
for i, df in enumerate(query_results):
    print(f"\nFace {i+1} matches:")
    for _, row in df.iterrows():
        print(f"  {row['img_name']}: distance={row['distance']:.4f}, "
              f"confidence={row['confidence']:.2f}%")
```

**Sources:** [README.md:82-98](), [deepface/modules/datastore.py]()

---

# Page: Vector Databases

# Vector Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/api/src/dependencies/variables.py](deepface/api/src/dependencies/variables.py)
- [deepface/modules/database/inventory.py](deepface/modules/database/inventory.py)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/pinecone.py](deepface/modules/database/pinecone.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



This page documents the vector database implementations in DeepFace that provide native vector indexing and similarity search capabilities. Vector databases differ from traditional databases by managing vector indexes internally, eliminating the need for external indexing libraries like faiss.

For information about traditional database implementations (PostgreSQL and MongoDB) that require external faiss indexing, see [Traditional Databases](#5.4). For details on the abstract database interface and inventory system, see [Database Abstraction Layer](#5.1). For registration and search operations common to all databases, see [Registration & Search Operations](#5.2).

## Overview

DeepFace supports four vector database backends: **Weaviate**, **Neo4j**, **PGVector**, and **Pinecone**. These databases are distinguished by the `is_vector_db: True` flag in the database inventory and implement native approximate nearest neighbor (ANN) search capabilities without requiring external indexing.

The key characteristics of vector databases in DeepFace:

- **Native Indexing**: Each database manages its own vector indexes (HNSW, GDS Vector Index, etc.)
- **Direct Vector Search**: Implement the `search_by_vector()` method for ANN queries
- **No External Index Storage**: Do not implement `get_embeddings_index()` or `upsert_embeddings_index()` methods
- **Built-in Distance Metrics**: Support cosine similarity and euclidean distance natively

Sources: [deepface/modules/database/inventory.py:20-51](), [deepface/modules/datastore.py:267-268](), [deepface/modules/database/types.py:69-83]()

## Database Inventory Classification

The database inventory distinguishes vector databases from traditional databases using the `is_vector_db` flag:

```mermaid
graph TB
    subgraph "Database Inventory"
        Inventory["database_inventory<br/>Dict[str, DatabaseSpec]"]
    end
    
    subgraph "Vector Databases<br/>(is_vector_db: True)"
        Weaviate["weaviate<br/>WeaviateClient"]
        Neo4j["neo4j<br/>Neo4jClient"]
        PGVector["pgvector<br/>PGVectorClient"]
        Pinecone["pinecone<br/>PineconeClient"]
    end
    
    subgraph "Traditional Databases<br/>(is_vector_db: False)"
        Postgres["postgres<br/>PostgresClient"]
        Mongo["mongo<br/>MongoDbClient"]
    end
    
    Inventory --> Weaviate
    Inventory --> Neo4j
    Inventory --> PGVector
    Inventory --> Pinecone
    Inventory --> Postgres
    Inventory --> Mongo
    
    Weaviate -.implements.-> SearchByVector["search_by_vector()"]
    Neo4j -.implements.-> SearchByVector
    PGVector -.implements.-> SearchByVector
    Pinecone -.implements.-> SearchByVector
    
    Postgres -.implements.-> GetIndex["get_embeddings_index()<br/>upsert_embeddings_index()"]
    Mongo -.implements.-> GetIndex
```

Sources: [deepface/modules/database/inventory.py:20-51](), [deepface/modules/database/types.py:1-112]()

## Integration with Datastore Module

The `datastore.py` module uses the `is_vector_db` flag to determine the search path during ANN operations:

```mermaid
flowchart TD
    Search["search() with<br/>search_method='ann'"]
    CheckVectorDB{"is_vector_db<br/>== True?"}
    VectorSearch["Use native<br/>search_by_vector()"]
    FaissSearch["Load faiss index<br/>from database"]
    VectorResults["Return results with<br/>db-computed distances"]
    FaissResults["Return results with<br/>faiss distances"]
    
    Search --> CheckVectorDB
    CheckVectorDB -->|Yes| VectorSearch
    CheckVectorDB -->|No| FaissSearch
    VectorSearch --> VectorResults
    FaissSearch --> FaissResults
```

The conditional logic in `datastore.py`:

- **Lines 267-268**: Check `is_vector_db` flag from inventory
- **Lines 269-339**: Traditional database path using faiss
- **Lines 341-395**: Vector database path using `search_by_vector()`

Sources: [deepface/modules/datastore.py:267-395](), [deepface/modules/database/inventory.py:14-18]()

## Weaviate Implementation

Weaviate uses a schema-based approach with HNSW indexing and supports dynamic class creation per model configuration.

### Architecture

**Class**: `WeaviateClient` in [deepface/modules/database/weaviate.py:22-306]()

**Connection**: Accepts URL-based connection details or existing client connection. API key authentication is optional.

**Schema Management**: Creates a unique class for each combination of model, detector, alignment, and normalization settings using the naming pattern `Embeddings_{model}_{detector}_{aligned}_{norm}`.

### Initialization and Schema

```mermaid
graph TB
    Init["WeaviateClient.__init__()"]
    Connect["Connect to Weaviate<br/>URL or existing client"]
    InitDB["initialize_database()"]
    CheckSchema{"Schema for<br/>class exists?"}
    CreateClass["Create Weaviate class<br/>with HNSW config"]
    Done["Schema ready"]
    
    Init --> Connect
    Connect --> InitDB
    InitDB --> CheckSchema
    CheckSchema -->|No| CreateClass
    CheckSchema -->|Yes| Done
    CreateClass --> Done
```

Key configuration parameters in `initialize_database()`:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `vectorIndexType` | `"hnsw"` | HNSW algorithm for ANN search |
| `vectorizer` | `"none"` | Embeddings provided externally |
| `distance` | `"cosine"` or `"l2-squared"` | Based on `l2_normalized` flag |
| `M` | env `WEAVIATE_HNSW_M` (default 16) | HNSW connections per node |

Sources: [deepface/modules/database/weaviate.py:66-120](), [deepface/modules/database/weaviate.py:289-305]()

### Embedding Storage

Embeddings are stored as Weaviate objects with the embedding vector passed separately:

**Properties stored** (lines 102-114):
- `img_name`: Image identifier
- `face`: Base64-encoded face image
- `face_shape`: Dimensions of face array
- `model_name`, `detector_backend`, `aligned`, `l2_normalized`: Configuration metadata
- `face_hash`, `embedding_hash`: SHA256 hashes for uniqueness
- `embedding`: Optional property (vector passed separately)

**Uniqueness**: Checked via `embedding_hash` query before insertion (lines 151-168)

Sources: [deepface/modules/database/weaviate.py:121-186]()

### Vector Search

The `search_by_vector()` method uses Weaviate's `with_near_vector()` query:

```python
# Simplified from lines 259-281
query = (
    self.client.query.get(class_name, ["img_name", "embedding"])
    .with_near_vector({"vector": vector})
    .with_limit(limit)
    .with_additional(["id", "distance"])
)
```

**Distance Transformation**:
- **L2-normalized vectors** (cosine): Return distance directly from Weaviate
- **Non-L2-normalized vectors** (euclidean): `distance = sqrt(weaviate_distance)`

Sources: [deepface/modules/database/weaviate.py:234-281]()

## Neo4j Implementation

Neo4j uses the Graph Data Science (GDS) plugin for vector indexing with support for graph-based storage and native vector search.

### Architecture

**Class**: `Neo4jClient` in [deepface/modules/database/neo4j.py:22-348]()

**Connection**: Requires Neo4j connection URI with authentication credentials. The URI is parsed to extract scheme, hostname, port, username, and password.

**GDS Requirement**: The Graph Data Science plugin must be installed. The client validates GDS availability during initialization (lines 56-60).

**Node Labels**: Each configuration combination gets a unique node label like `VggfaceOpencvAlignedNorm`.

### Initialization and Indexes

```mermaid
graph TB
    Init["Neo4jClient.__init__()"]
    CheckGDS{"GDS plugin<br/>installed?"}
    ErrorGDS["Raise ValueError"]
    InitDB["initialize_database()"]
    BuildModel["build_model()<br/>to get dimensions"]
    CreateIndex["CREATE VECTOR INDEX<br/>with GDS"]
    CreateConstraint["CREATE CONSTRAINT<br/>on face_hash, embedding_hash"]
    Done["Index ready"]
    
    Init --> CheckGDS
    CheckGDS -->|No| ErrorGDS
    CheckGDS -->|Yes| InitDB
    InitDB --> BuildModel
    BuildModel --> CreateIndex
    CreateIndex --> CreateConstraint
    CreateConstraint --> Done
```

Vector index creation (lines 94-104):

```cypher
CREATE VECTOR INDEX {node_label}_embedding_idx IF NOT EXISTS
FOR (d:{node_label})
ON (d.embedding)
OPTIONS {
    indexConfig: {
        `vector.dimensions`: {dimensions},
        `vector.similarity_function`: 'cosine' or 'euclidean'
    }
}
```

Sources: [deepface/modules/database/neo4j.py:56-60](), [deepface/modules/database/neo4j.py:70-117](), [deepface/modules/database/neo4j.py:331-347]()

### Embedding Storage

Neo4j stores embeddings as graph nodes with MERGE operations to prevent duplicates:

```cypher
UNWIND $rows AS r
MERGE (n:{node_label} {face_hash: r.face_hash, embedding_hash: r.embedding_hash})
ON CREATE SET
  n.img_name = r.img_name,
  n.embedding = r.embedding,
  n.model_name = r.model_name,
  n.detector_backend = r.detector_backend,
  n.aligned = r.aligned,
  n.l2_normalized = r.l2_normalized
```

**Note**: Face image data is commented out to reduce storage (line 171), storing only metadata and embeddings.

Sources: [deepface/modules/database/neo4j.py:119-185]()

### Vector Search

Neo4j's vector search uses the GDS `db.index.vector.queryNodes()` procedure:

```cypher
CALL db.index.vector.queryNodes($index_name, $limit, $vector)
YIELD node, score
RETURN
  elementId(node) AS id,
  node.img_name AS img_name,
  node.embedding AS embedding,
  score AS score
ORDER BY score DESC
```

**Distance Calculation**: The Neo4j score is converted to distance using the verification module's distance functions:
- **Cosine**: `find_cosine_distance(vector, embedding)` (line 295)
- **Euclidean**: `find_euclidean_distance(vector, embedding)` (line 298)

Sources: [deepface/modules/database/neo4j.py:245-315]()

## PGVector Implementation

PGVector extends PostgreSQL with native vector operations using the `pgvector` extension and HNSW indexes.

### Architecture

**Class**: `PGVectorClient` in [deepface/modules/database/pgvector.py:24-385]()

**Connection**: Uses `psycopg` with the same PostgreSQL connection details as standard PostgreSQL. Requires the `pgvector` extension to be installed.

**Extension Setup**: Automatically executes `CREATE EXTENSION IF NOT EXISTS vector` during initialization (lines 72-81).

**Table Naming**: Dynamic table names like `embeddings_vggface_opencv_aligned_norm` for each configuration.

### Schema and Indexing

```mermaid
graph TB
    Init["PGVectorClient.__init__()"]
    CreateExt["CREATE EXTENSION<br/>IF NOT EXISTS vector"]
    RegisterVector["register_vector()<br/>with psycopg"]
    InitDB["initialize_database()"]
    GetDimensions["build_model()<br/>to get embedding dimensions"]
    CreateTable["CREATE TABLE<br/>with vector column"]
    CreateIndex["CREATE INDEX USING hnsw"]
    Done["Schema ready"]
    
    Init --> CreateExt
    CreateExt --> RegisterVector
    RegisterVector --> InitDB
    InitDB --> GetDimensions
    GetDimensions --> CreateTable
    CreateTable --> CreateIndex
    CreateIndex --> Done
```

Table schema (lines 114-130):

```sql
CREATE TABLE IF NOT EXISTS {table_name} (
    id SERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding vector({dimensions}) NOT NULL,  -- pgvector type
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

HNSW index creation (lines 134-138):

```sql
CREATE INDEX {index_name}
ON {table_name}
USING hnsw (embedding {operator})
```

Where `operator` is:
- `vector_cosine_ops` for L2-normalized embeddings
- `vector_l2_ops` for non-L2-normalized embeddings

Sources: [deepface/modules/database/pgvector.py:70-166](), [deepface/modules/database/pgvector.py:368-384]()

### Vector Search

PGVector uses native distance operators in SQL queries:

```sql
SELECT id, img_name, (embedding {op} (%s::vector)) AS distance
FROM {table_name}
ORDER BY embedding {op} (%s::vector)
LIMIT %s
```

**Distance Operators**:
- `<=>` for cosine distance (L2-normalized vectors)
- `<->` for Euclidean distance (non-L2-normalized vectors)

The operator selection is determined at line 339 based on the `l2_normalized` flag.

Sources: [deepface/modules/database/pgvector.py:307-366]()

## Pinecone Implementation

Pinecone is a fully managed cloud-based vector database with serverless deployment options.

### Architecture

**Class**: `PineconeClient` in [deepface/modules/database/pinecone.py:17-253]()

**Connection**: Requires an API key provided via connection details or the `DEEPFACE_PINECONE_API_KEY` environment variable.

**Serverless Spec**: Uses `ServerlessSpec` with configurable cloud provider and region (defaults to AWS us-east-1).

**Index Naming**: Index names like `embeddings-vggface-opencv-aligned-norm` (hyphen-separated).

### Index Initialization

Pinecone indexes are created on-demand with the appropriate dimensionality and metric:

```mermaid
graph TB
    Init["PineconeClient.__init__()"]
    InitDB["initialize_database()"]
    CheckIndex{"Index<br/>exists?"}
    BuildModel["build_model()<br/>to get dimensions"]
    CreateIndex["client.create_index()<br/>with ServerlessSpec"]
    Done["Index ready"]
    
    Init --> InitDB
    InitDB --> CheckIndex
    CheckIndex -->|Yes| Done
    CheckIndex -->|No| BuildModel
    BuildModel --> CreateIndex
    CreateIndex --> Done
```

Index creation parameters (lines 70-78):

| Parameter | Value | Source |
|-----------|-------|--------|
| `name` | Index name pattern | Generated from config |
| `dimension` | Embedding dimensions | From model output shape |
| `metric` | `"cosine"` or `"euclidean"` | Based on `l2_normalized` |
| `cloud` | `"aws"` (default) | Env `DEEPFACE_PINECONE_CLOUD` |
| `region` | `"us-east-1"` (default) | Env `DEEPFACE_PINECONE_REGION` |

Sources: [deepface/modules/database/pinecone.py:49-79](), [deepface/modules/database/pinecone.py:235-252]()

### Embedding Storage

Pinecone uses upsert operations with composite IDs:

```python
# Simplified from lines 115-126
vector = {
    "id": f"{face_hash}:{embedding_hash}",
    "values": embedding,
    "metadata": {
        "img_name": img_name
    }
}
index.upsert(vectors=[vector])
```

**ID Generation**: Composite key of `face_hash:embedding_hash` ensures uniqueness (line 117).

Sources: [deepface/modules/database/pinecone.py:81-129]()

### Vector Search

Pinecone's `index.query()` returns similarity scores that are converted to distances:

```python
# Simplified from lines 157-172
results = index.query(
    vector=vector,
    top_k=limit,
    include_metadata=True,
    include_values=False
)

# Distance conversion
if l2_normalized:
    distance = 1 - score  # Cosine distance
else:
    distance = sqrt(max(score, 0.0))  # Euclidean distance
```

Sources: [deepface/modules/database/pinecone.py:131-181]()

## Native Vector Search Flow

The following diagram shows how the datastore module routes ANN search requests to vector databases:

```mermaid
sequenceDiagram
    participant Client
    participant datastore
    participant inventory
    participant VectorDB as "Vector DB Client"
    participant Database as "Vector Database"
    
    Client->>datastore: search(img, search_method='ann')
    datastore->>datastore: __get_embeddings()
    datastore->>inventory: Check is_vector_db flag
    inventory-->>datastore: is_vector_db=True
    
    alt Vector Database Path
        datastore->>VectorDB: search_by_vector(vector, limit)
        VectorDB->>Database: Native vector query
        Database-->>VectorDB: Results with scores
        VectorDB->>VectorDB: Convert scores to distances
        VectorDB-->>datastore: List[Dict] with distances
    end
    
    datastore->>datastore: Build DataFrame
    datastore->>datastore: Filter by threshold
    datastore-->>Client: List[pd.DataFrame]
```

**Key differences from traditional databases**:

1. **No faiss loading**: Vector databases don't call `get_embeddings_index()` (line 269)
2. **Direct vector query**: Uses `search_by_vector()` instead of faiss operations (line 344)
3. **Metadata included**: Results include `img_name` from database (no separate `search_by_id()` call needed)

Sources: [deepface/modules/datastore.py:341-395]()

## Distance Metrics and Index Configuration

All four vector databases support two primary distance metrics, selected based on the `l2_normalized` parameter:

### Distance Metric Selection

| `l2_normalized` | Distance Metric | Used When |
|-----------------|-----------------|-----------|
| `True` | Cosine Similarity/Distance | Embeddings are unit vectors (L2 normalized) |
| `False` | Euclidean Distance (L2) | Raw embeddings without normalization |

### Database-Specific Index Configuration

| Database | Index Type | Cosine Config | Euclidean Config |
|----------|------------|---------------|------------------|
| **Weaviate** | HNSW | `distance: "cosine"` | `distance: "l2-squared"` |
| **Neo4j** | GDS Vector | `similarity_function: "cosine"` | `similarity_function: "euclidean"` |
| **PGVector** | HNSW | `vector_cosine_ops` | `vector_l2_ops` |
| **Pinecone** | Pinecone Index | `metric: "cosine"` | `metric: "euclidean"` |

### Automatic Distance Metric Adjustment

The datastore module automatically adjusts the distance metric when using ANN search (lines 230-244):

```python
if search_method == "ann":
    # ann does cosine for l2 normalized, euclidean for non-l2 normalized
    new_distance_metric = "cosine" if l2_normalize is True else "euclidean"
    if new_distance_metric != distance_metric:
        logger.warn(f"Overwriting distance_metric to '{new_distance_metric}'...")
        distance_metric = new_distance_metric
```

This ensures consistency between the database index configuration and the requested distance metric.

Sources: [deepface/modules/datastore.py:230-244](), [deepface/modules/database/weaviate.py:98-101](), [deepface/modules/database/neo4j.py:88](), [deepface/modules/database/pgvector.py:132-137](), [deepface/modules/database/pinecone.py:68]()

## Comparison of Vector Database Implementations

### Feature Comparison

| Feature | Weaviate | Neo4j | PGVector | Pinecone |
|---------|----------|-------|----------|----------|
| **Type** | Vector DB | Graph DB + GDS | PostgreSQL Extension | Cloud Vector DB |
| **Index Type** | HNSW | GDS Vector Index | HNSW | Proprietary |
| **Deployment** | Self-hosted or cloud | Self-hosted or cloud | Self-hosted | Managed cloud |
| **Schema Management** | Class-based | Node label-based | Table-based | Index-based |
| **Face Storage** | Full (base64) | Metadata only | Full (bytea) | Metadata only |
| **Uniqueness Check** | Query before insert | MERGE operation | UNIQUE constraint | Upsert by ID |
| **Batch Operations** | Native batch API | Transaction batches | SQL batches | Upsert batches |

### Connection Configuration

| Database | Environment Variable | Format |
|----------|---------------------|--------|
| Weaviate | `DEEPFACE_WEAVIATE_URL` | URL string (optional API key) |
| Neo4j | `DEEPFACE_NEO4J_URI` | `neo4j://user:pass@host:port` |
| PGVector | `DEEPFACE_POSTGRES_URI` | PostgreSQL connection string |
| Pinecone | `DEEPFACE_PINECONE_API_KEY` | API key string |

### Performance Characteristics

**Weaviate**:
- Configurable HNSW parameter `M` via `WEAVIATE_HNSW_M`
- Batch insertion with retry logic
- Pre-insertion duplicate detection

**Neo4j**:
- Graph-based storage allows relationship modeling
- GDS plugin required (adds dependency)
- Distance recalculated from scores for accuracy

**PGVector**:
- Leverages PostgreSQL ecosystem and tooling
- Extension must be installed separately
- Supports standard PostgreSQL operations

**Pinecone**:
- Fully managed with no infrastructure overhead
- Serverless scaling
- Regional deployment configuration

Sources: [deepface/modules/database/weaviate.py:1-306](), [deepface/modules/database/neo4j.py:1-348](), [deepface/modules/database/pgvector.py:1-385](), [deepface/modules/database/pinecone.py:1-253]()

## Index Building Behavior

Unlike traditional databases, vector databases do not support the `build_index()` operation because they manage indexes internally:

```python
# From datastore.py lines 524-526
if is_vector_db is True:
    logger.info(f"{database_type} manages its own indexes. "
                "No need to build index manually.")
    return
```

Attempting to call `build_index()` on a vector database will log an informational message and return immediately without error.

Sources: [deepface/modules/datastore.py:518-526]()

## Docker Compose Configuration

The repository provides Docker Compose configurations for local development with vector databases:

```yaml
# Weaviate service
weaviate:
  image: semitechnologies/weaviate:latest
  ports:
    - "8080:8080"
  environment:
    AUTHENTICATION_ANONYMOUS_ACCESS_ENABLED: "true"
    DEFAULT_VECTORIZER_MODULE: "none"
    PERSISTENCE_DATA_PATH: "./data"

# PGVector service
pgvector:
  image: pgvector/pgvector:pg15
  ports:
    - "5434:5432"
  environment:
    POSTGRES_DB: deepface
    POSTGRES_USER: deepface_user
    POSTGRES_PASSWORD: deepface_pass
```

Note: Neo4j and Pinecone configurations are not included as Neo4j requires separate GDS installation and Pinecone is a managed cloud service.

Sources: [docker/docker-compose.yml:16-42]()

---

# Page: Traditional Databases

# Traditional Databases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



## Purpose and Scope

This page documents the traditional database backends in DeepFace: PostgreSQL and MongoDB. These databases store face embeddings but lack native vector indexing capabilities, requiring external faiss-based indexing for approximate nearest neighbor (ANN) search. For vector databases with native indexing support (Weaviate, Neo4j, PGVector, Pinecone), see [Vector Databases](#5.3). For the database abstraction layer that unifies all backends, see [Database Abstraction Layer](#5.1).

**Sources:** [deepface/modules/datastore.py:1-715](), [deepface/modules/database/postgres.py:1-341](), [deepface/modules/database/mongo.py:1-315]()

## Overview

Traditional databases in DeepFace refer to PostgreSQL and MongoDB backends that store face embeddings as binary data but do not provide native vector similarity search. Unlike vector databases, these implementations:

- Store embeddings in `BYTEA` (PostgreSQL) or `Binary` (MongoDB) format
- Require external faiss library for ANN search operations
- Maintain a separate `embeddings_index` table/collection for storing serialized faiss indexes
- Implement exact search by fetching all embeddings and computing distances in-memory
- Use the same `Database` abstract interface as vector databases

The system automatically detects which type of database is being used through the `database_inventory` registry and applies appropriate search strategies.

**Sources:** [deepface/modules/datastore.py:267-339](), [deepface/modules/database/types.py:1-112]()

```mermaid
graph TB
    subgraph "Datastore Module"
        register["register()<br/>deepface/modules/datastore.py:34"]
        search["search()<br/>deepface/modules/datastore.py:139"]
        build_index["build_index()<br/>deepface/modules/datastore.py:478"]
        connect["__connect_database()<br/>deepface/modules/datastore.py:692"]
    end
    
    subgraph "Database Abstraction"
        DatabaseABC["Database ABC<br/>deepface/modules/database/types.py:7"]
        inventory["database_inventory<br/>deepface/modules/database/inventory.py"]
    end
    
    subgraph "Traditional Databases"
        PostgresClient["PostgresClient<br/>deepface/modules/database/postgres.py:55"]
        MongoDbClient["MongoDbClient<br/>deepface/modules/database/mongo.py:21"]
        
        pg_insert["insert_embeddings()"]
        pg_fetch["fetch_all_embeddings()"]
        pg_upsert_idx["upsert_embeddings_index()"]
        pg_get_idx["get_embeddings_index()"]
        
        mongo_insert["insert_embeddings()"]
        mongo_fetch["fetch_all_embeddings()"]
        mongo_upsert_idx["upsert_embeddings_index()"]
        mongo_get_idx["get_embeddings_index()"]
    end
    
    subgraph "External Indexing"
        faiss["faiss library<br/>IndexHNSWFlat + IndexIDMap"]
        embeddings_index_table["embeddings_index table/collection"]
    end
    
    register --> connect
    search --> connect
    build_index --> connect
    
    connect --> inventory
    inventory --> PostgresClient
    inventory --> MongoDbClient
    
    DatabaseABC -.implements.- PostgresClient
    DatabaseABC -.implements.- MongoDbClient
    
    PostgresClient --> pg_insert
    PostgresClient --> pg_fetch
    PostgresClient --> pg_upsert_idx
    PostgresClient --> pg_get_idx
    
    MongoDbClient --> mongo_insert
    MongoDbClient --> mongo_fetch
    MongoDbClient --> mongo_upsert_idx
    MongoDbClient --> mongo_get_idx
    
    build_index --> faiss
    faiss --> embeddings_index_table
    pg_upsert_idx --> embeddings_index_table
    mongo_upsert_idx --> embeddings_index_table
    
    search --> faiss
    pg_get_idx --> embeddings_index_table
    mongo_get_idx --> embeddings_index_table
```

**Diagram: Traditional Database Architecture and Code Entities**

**Sources:** [deepface/modules/datastore.py:34-476](), [deepface/modules/database/types.py:7-112](), [deepface/modules/database/postgres.py:55-341](), [deepface/modules/database/mongo.py:21-315]()

## Database Configuration

Traditional databases are configured via environment variables or connection parameters. The system supports both connection string and dictionary-based configuration.

| Database | Environment Variable | Connection Format | Required Dependencies |
|----------|---------------------|-------------------|----------------------|
| PostgreSQL | `DEEPFACE_POSTGRES_URI` | `postgresql://user:pass@host:port/dbname` | `psycopg[binary]` |
| MongoDB | `DEEPFACE_MONGO_URI` | `mongodb://user:pass@host:port/dbname` | `pymongo` |

The database type is specified in the `database_type` parameter of registration, search, and index building operations. The default value is `"postgres"`.

**Sources:** [deepface/modules/datastore.py:72-95](), [deepface/modules/database/postgres.py:56-92](), [deepface/modules/database/mongo.py:26-65](), [requirements_local:20-22]()

## PostgreSQL Implementation

### PostgresClient Class

The `PostgresClient` class implements the `Database` abstract interface for PostgreSQL backend. It manages two tables: `embeddings` for storing face data and embeddings, and `embeddings_index` for storing serialized faiss indexes.

**Database Schema:**

The `embeddings` table is created with the following structure:

```sql
CREATE TABLE IF NOT EXISTS embeddings (
    id BIGSERIAL PRIMARY KEY,
    img_name TEXT NOT NULL,
    face BYTEA NOT NULL,
    face_shape INT[] NOT NULL,
    model_name TEXT NOT NULL,
    detector_backend TEXT NOT NULL,
    aligned BOOLEAN DEFAULT true,
    l2_normalized BOOLEAN DEFAULT false,
    embedding FLOAT8[] NOT NULL,
    created_at TIMESTAMPTZ DEFAULT now(),
    face_hash TEXT NOT NULL,
    embedding_hash TEXT NOT NULL,
    UNIQUE (face_hash, embedding_hash)
);
```

The `embeddings_index` table stores serialized faiss indexes:

```sql
CREATE TABLE IF NOT EXISTS embeddings_index (
    id SERIAL PRIMARY KEY,
    model_name TEXT,
    detector_backend TEXT,
    align BOOL,
    l2_normalized BOOL,
    index_data BYTEA,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (model_name, detector_backend, align, l2_normalized)
);
```

**Sources:** [deepface/modules/database/postgres.py:21-51](), [deepface/modules/database/postgres.py:94-124]()

### Initialization and Connection

The `PostgresClient` constructor accepts either a connection string, a dictionary of connection parameters, or an existing connection object. If not provided, it falls back to the `DEEPFACE_POSTGRES_URI` environment variable.

The `initialize_database()` method ensures both tables exist and uses a module-level cache (`_SCHEMA_CHECKED`) to avoid redundant schema checks per connection.

**Sources:** [deepface/modules/database/postgres.py:56-92](), [deepface/modules/database/postgres.py:94-124]()

### Embedding Storage

The `insert_embeddings()` method handles batch insertion of face embeddings:

1. Converts face arrays to `BYTEA` format using `numpy.float32.tobytes()`
2. Computes `face_hash` and `embedding_hash` using SHA-256 for uniqueness
3. Inserts records in batches (default 100) with automatic commit per batch
4. Handles `UniqueViolation` exceptions for duplicate embeddings

The embedding vector is stored as `FLOAT8[]` (PostgreSQL array), allowing exact search by fetching all embeddings and computing distances.

**Sources:** [deepface/modules/database/postgres.py:198-268]()

### Index Management

The `upsert_embeddings_index()` method stores serialized faiss indexes in the `embeddings_index` table using PostgreSQL's `ON CONFLICT DO UPDATE` syntax. The index is keyed by `(model_name, detector_backend, align, l2_normalized)` to ensure each configuration has at most one index.

The `get_embeddings_index()` method retrieves the serialized index bytes, which are then deserialized by the datastore module using `faiss.deserialize_index()`.

**Sources:** [deepface/modules/database/postgres.py:130-196]()

### Fetching Embeddings

The `fetch_all_embeddings()` method uses server-side cursors to efficiently retrieve large result sets:

```python
with self.conn.cursor(name="embeddings_cursor") as cur:
    cur.execute(query, (model_name, detector_backend, aligned, l2_normalized))
    while True:
        batch = cur.fetchmany(batch_size)
        if not batch:
            break
        # Process batch...
```

This approach prevents loading the entire result set into memory, supporting databases with millions of embeddings.

**Sources:** [deepface/modules/database/postgres.py:270-307]()

### ID-based Search

The `search_by_id()` method retrieves records by their integer IDs using PostgreSQL's `ANY` operator for efficient batch lookups. This is used after ANN search to fetch metadata for matching embeddings.

**Sources:** [deepface/modules/database/postgres.py:309-340]()

## MongoDB Implementation

### MongoDbClient Class

The `MongoDbClient` class provides equivalent functionality to `PostgresClient` but uses MongoDB collections and BSON binary format. It manages three collections: `embeddings`, `embeddings_index`, and `counters` (for auto-incrementing IDs).

**Database Structure:**

MongoDB does not have a fixed schema, but documents follow this structure:

```javascript
{
    sequence: <int>,           // auto-incremented ID
    img_name: <string>,
    face: <Binary>,            // BSON Binary type
    face_shape: [<int>],
    model_name: <string>,
    detector_backend: <string>,
    aligned: <boolean>,
    l2_normalized: <boolean>,
    embedding: [<double>],     // array of floats
    face_hash: <string>,
    embedding_hash: <string>,
    created_at: <ISODate>
}
```

**Sources:** [deepface/modules/database/mongo.py:21-99](), [deepface/modules/database/mongo.py:174-233]()

### Indexes and Constraints

The `initialize_database()` method creates MongoDB indexes for uniqueness and efficient querying:

1. **Unique constraint** on `(face_hash, embedding_hash)` to prevent duplicates
2. **Unique constraint** on `(model_name, detector_backend, align, l2_normalized)` for embeddings_index collection
3. **Counters collection** initialized with `{"_id": "embedding_id", "seq": 0}` for auto-incrementing IDs

**Sources:** [deepface/modules/database/mongo.py:71-99]()

### Auto-incrementing IDs

Unlike PostgreSQL's `BIGSERIAL`, MongoDB requires manual ID generation. The implementation uses the `counters` collection with atomic `find_one_and_update()` operations:

```python
int_id = self.counters.find_one_and_update(
    {"_id": "embedding_id"}, 
    {"$inc": {"seq": 1}}, 
    upsert=True, 
    return_document=True
)["seq"]
```

This ensures each embedding receives a unique sequential ID stored in the `sequence` field.

**Sources:** [deepface/modules/database/mongo.py:199-201]()

### Embedding Storage

The `insert_embeddings()` method stores embeddings with BSON Binary encoding:

1. Converts face numpy arrays to `BSON Binary` using `astype(np.float32).tobytes()`
2. Stores embeddings as native arrays (MongoDB supports array fields)
3. Uses `insert_many()` with `ordered=False` for batch insertion
4. Handles `DuplicateKeyError` and `BulkWriteError` for duplicate detection

**Sources:** [deepface/modules/database/mongo.py:174-233]()

### Index Storage and Retrieval

The `upsert_embeddings_index()` and `get_embeddings_index()` methods use MongoDB's `update_one()` with `upsert=True` and standard `find_one()` operations. The serialized faiss index is stored as `BSON Binary` in the `index_data` field.

**Sources:** [deepface/modules/database/mongo.py:101-172]()

### Fetching Embeddings

The `fetch_all_embeddings()` method uses MongoDB cursors with `batch_size` parameter and sorts by `sequence` to ensure consistent ordering:

```python
cursor = self.embeddings.find(
    {...filters...},
    {...projection...},
    batch_size=batch_size,
).sort("sequence", self.ASCENDING)
```

**Sources:** [deepface/modules/database/mongo.py:235-286]()

## External Indexing with Faiss

Traditional databases require external faiss indexing for ANN search because they lack native vector similarity operations. The indexing process is managed by the `build_index()` function in the datastore module.

```mermaid
graph LR
    subgraph "Index Building Process"
        call_build["build_index()<br/>datastore.py:478"]
        check_db["Check is_vector_db<br/>database_inventory"]
        fetch["fetch_all_embeddings()<br/>Get all vectors"]
        load_existing["Load existing index<br/>get_embeddings_index()"]
        create_faiss["Create faiss.IndexHNSWFlat"]
        add_vectors["Add vectors to index<br/>add_with_ids()"]
        serialize["Serialize index<br/>faiss.write_index()"]
        store["Store in DB<br/>upsert_embeddings_index()"]
    end
    
    call_build --> check_db
    check_db -->|is_vector_db=False| fetch
    check_db -->|is_vector_db=True| skip["Skip - DB manages index"]
    
    fetch --> load_existing
    load_existing -->|exists| create_faiss
    load_existing -->|not exists| create_faiss
    
    create_faiss --> add_vectors
    add_vectors --> serialize
    serialize --> store
    
    subgraph "ANN Search Process"
        search_call["search(search_method='ann')"]
        get_idx["get_embeddings_index()"]
        deserialize["faiss.deserialize_index()"]
        query_faiss["index.search(vector, k)"]
        fetch_metadata["search_by_id()<br/>Get img_name"]
    end
    
    search_call --> get_idx
    get_idx --> deserialize
    deserialize --> query_faiss
    query_faiss --> fetch_metadata
```

**Diagram: Faiss Index Building and Search Flow**

**Sources:** [deepface/modules/datastore.py:478-626](), [deepface/modules/datastore.py:269-339]()

### Index Structure

The faiss index uses `IndexHNSWFlat` (Hierarchical Navigable Small World) wrapped in `IndexIDMap` to maintain embedding ID associations:

```python
embedding_dim_size = len(source_embeddings[0]["embedding"])
base_index = faiss.IndexHNSWFlat(embedding_dim_size, max_neighbors_per_node)
index = faiss.IndexIDMap(base_index)
```

The `max_neighbors_per_node` parameter (default 32) controls the HNSW graph connectivity, affecting both accuracy and speed.

**Sources:** [deepface/modules/datastore.py:584-594]()

### Incremental Indexing

The `build_index()` function supports incremental updates:

1. Loads existing index from database if available using `__get_index()`
2. Identifies unindexed embeddings by comparing `index.id_map` with database IDs
3. Adds only new embeddings to the existing index using `add_with_ids()`
4. Serializes and stores the updated index

This approach avoids rebuilding the entire index when new embeddings are registered.

**Sources:** [deepface/modules/datastore.py:539-626]()

### Search Methods: Exact vs ANN

The datastore module supports two search methods:

| Method | Description | Requirements | Distance Calculation |
|--------|-------------|--------------|---------------------|
| `"exact"` | Fetches all embeddings, computes distances in-memory | None | Uses `find_cosine_distance()`, `find_euclidean_distance()`, `find_angular_distance()` |
| `"ann"` | Uses faiss index for approximate search | faiss library, pre-built index | Computed by faiss, converted to standard metric |

For traditional databases with `search_method="ann"`:

1. Retrieves serialized index via `get_embeddings_index()`
2. Deserializes using `faiss.deserialize_index()`
3. Queries with `index.search(query_vector, k)`
4. Converts faiss distances to standard metrics (euclidean or cosine)
5. Fetches metadata using `search_by_id()`

**Sources:** [deepface/modules/datastore.py:269-339](), [deepface/modules/datastore.py:397-472]()

### Distance Metric Conversion

Faiss returns squared L2 distances for euclidean search and cosine similarities for normalized vectors. The datastore module converts these to standard metrics:

```python
# For euclidean (L2) search
distance = math.sqrt(distances[0][i])

# For cosine search (with L2 normalized vectors)
distance = distances[0][i] / 2  # Convert similarity to distance
```

This ensures consistency with exact search distance calculations.

**Sources:** [deepface/modules/datastore.py:292-296]()

## Comparison with Vector Databases

Traditional databases differ from vector databases in several key aspects:

| Aspect | Traditional (Postgres/Mongo) | Vector Databases (Weaviate/Neo4j/PGVector/Pinecone) |
|--------|------------------------------|---------------------------------------------------|
| **Vector Storage** | `FLOAT8[]` / array field | Native vector types |
| **Indexing** | External faiss index stored separately | Native HNSW/IVF indexes |
| **ANN Search** | Requires `build_index()` + faiss library | Built-in via `search_by_vector()` |
| **Index Building** | Manual via `build_index()` | Automatic on insertion |
| **Search Performance** | Two-step: faiss query + metadata fetch | Single-step query with metadata |
| **Dependencies** | `psycopg` or `pymongo` + `faiss-cpu` | Database-specific client libraries |
| **Exact Search** | Efficient (fetch + compute) | Less efficient (designed for ANN) |

The `database_inventory` registry flags this distinction with the `is_vector_db` boolean:

```python
database_inventory = {
    "postgres": {"is_vector_db": False, "client_class": PostgresClient},
    "mongo": {"is_vector_db": False, "client_class": MongoDbClient},
    "weaviate": {"is_vector_db": True, "client_class": WeaviateClient},
    # ... other vector databases
}
```

This flag determines search strategy selection in the datastore module.

**Sources:** [deepface/modules/datastore.py:267-268](), [deepface/modules/datastore.py:519-526]()

## Connection Management

Both database clients implement connection lifecycle management:

### Connection Initialization

Clients accept three connection options (in order of precedence):

1. **Existing connection object** via `connection` parameter
2. **Connection details** via `connection_details` parameter (string or dict)
3. **Environment variable** (`DEEPFACE_POSTGRES_URI` or `DEEPFACE_MONGO_URI`)

If no option is provided, a `ValueError` is raised.

**Sources:** [deepface/modules/database/postgres.py:72-89](), [deepface/modules/database/mongo.py:46-59]()

### Connection Closing

The `close()` method terminates the database connection. The datastore module automatically closes connections created internally (when `connection` parameter is `None`):

```python
# Close the database connection if it was created internally
if connection is None:
    db_client.close()
```

User-provided connections are not closed automatically, allowing connection reuse across multiple operations.

**Sources:** [deepface/modules/datastore.py:133-134](), [deepface/modules/database/postgres.py:126-128](), [deepface/modules/database/mongo.py:67-69]()

## Error Handling

Traditional database implementations handle several error scenarios:

### Duplicate Detection

Both clients detect duplicate embeddings using hash-based uniqueness constraints:

```python
face_hash = hashlib.sha256(json.dumps(face.tolist()).encode()).hexdigest()
embedding_hash = hashlib.sha256(embedding_bytes).hexdigest()
# UNIQUE constraint on (face_hash, embedding_hash)
```

When duplicates are detected during batch insertion:
- Single record inserts log a warning and return 0
- Multi-record batch inserts raise `DuplicateEntryError` with batch index

**Sources:** [deepface/modules/database/postgres.py:235-268](), [deepface/modules/database/mongo.py:196-231]()

### Permission Errors

PostgreSQL client specifically handles permission denied errors (sqlstate `42501`) and provides actionable error messages:

```python
if getattr(e, "sqlstate", None) == "42501":
    raise ValueError(
        "The PostgreSQL user does not have permission to create "
        "the required tables. Please ask your database administrator "
        "to grant CREATE privileges on the schema."
    ) from e
```

**Sources:** [deepface/modules/database/postgres.py:113-121]()

### Missing Index

When `search_method="ann"` is used without building an index first, the `get_embeddings_index()` methods raise descriptive errors:

```python
raise ValueError(
    "No Embeddings index found for the specified parameters. "
    "You must run build_index first."
)
```

**Sources:** [deepface/modules/database/postgres.py:192-196](), [deepface/modules/database/mongo.py:165-170]()

### Missing Dependencies

Both clients check for required libraries at initialization and raise informative errors:

```python
try:
    import psycopg
except (ModuleNotFoundError, ImportError) as e:
    raise ValueError(
        "psycopg is an optional dependency. "
        "Please install using 'pip install \"psycopg[binary]\"'"
    ) from e
```

**Sources:** [deepface/modules/database/postgres.py:62-68](), [deepface/modules/database/mongo.py:32-39]()

## Performance Considerations

### Batch Sizing

All insertion and retrieval operations support configurable batch sizes:

- **Insert batch size**: Default 100, balances memory usage and transaction overhead
- **Fetch batch size**: Default 1000, optimizes network round-trips for large datasets

Larger batch sizes improve throughput but increase memory consumption.

**Sources:** [deepface/modules/database/postgres.py:198-260](), [deepface/modules/database/postgres.py:270-307](), [deepface/modules/database/mongo.py:174-233]()

### Index Building Performance

The `build_index()` function logs timing information for each phase:

```python
tic = time.time()
# ... operation ...
toc = time.time()
logger.info(f"Operation completed in {toc - tic:.2f} seconds")
```

Typical performance characteristics:
- Fetching embeddings: O(n) where n is database size
- Building faiss index: O(n log n) for HNSW construction
- Serializing index: O(n) proportional to index size
- Storing index: O(1) single database write

**Sources:** [deepface/modules/datastore.py:554-621]()

### Schema Caching

Both clients use module-level dictionaries (`_SCHEMA_CHECKED`) to cache schema initialization per connection, avoiding redundant `CREATE TABLE` and index creation queries:

```python
_SCHEMA_CHECKED: Dict[str, bool] = {}

def initialize_database(self, **kwargs: Any) -> None:
    if _SCHEMA_CHECKED.get(dsn):
        logger.debug("PostgreSQL schema already checked, skipping.")
        return
    # ... perform initialization ...
    _SCHEMA_CHECKED[dsn] = True
```

**Sources:** [deepface/modules/database/postgres.py:19-102](), [deepface/modules/database/mongo.py:18-99]()

---

# Page: Index Building & ANN Search

# Index Building & ANN Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [deepface/modules/database/mongo.py](deepface/modules/database/mongo.py)
- [deepface/modules/database/neo4j.py](deepface/modules/database/neo4j.py)
- [deepface/modules/database/pgvector.py](deepface/modules/database/pgvector.py)
- [deepface/modules/database/postgres.py](deepface/modules/database/postgres.py)
- [deepface/modules/database/types.py](deepface/modules/database/types.py)
- [deepface/modules/database/weaviate.py](deepface/modules/database/weaviate.py)
- [deepface/modules/datastore.py](deepface/modules/datastore.py)
- [docker/docker-compose.yml](docker/docker-compose.yml)
- [requirements_local](requirements_local)

</details>



This document covers the index building and approximate nearest neighbor (ANN) search functionality in DeepFace's database integration layer. This system enables efficient large-scale face recognition by creating searchable indexes over embedding vectors and performing fast similarity searches.

For information about database registration and exact search operations, see [Registration & Search Operations](#5.2). For details on specific database implementations, see [Vector Databases](#5.3) and [Traditional Databases](#5.4).

## Purpose and Scope

DeepFace supports two search strategies for face recognition in databases:

1. **Exact Search**: Computes distance between query vector and all stored embeddings
2. **ANN Search**: Uses pre-built indexes to find approximate nearest neighbors efficiently

The system distinguishes between:
- **Vector Databases** (Weaviate, Neo4j, PGVector, Pinecone): Manage their own native vector indexes
- **Traditional Databases** (PostgreSQL, MongoDB): Require external faiss indexes

## Index Architecture Overview

```mermaid
graph TB
    subgraph "Public API"
        BuildIndex["build_index()<br/>datastore.py:478-626"]
        Search["search()<br/>search_method parameter<br/>datastore.py:139-476"]
    end
    
    subgraph "Database Type Detection"
        IsVectorDB{"is_vector_db<br/>from database_inventory"}
    end
    
    subgraph "Vector Databases - Native Indexing"
        Weaviate["WeaviateClient<br/>HNSW via vectorIndexConfig<br/>weaviate.py:96-101"]
        Neo4j["Neo4jClient<br/>Vector index via GDS<br/>neo4j.py:94-117"]
        PGVector["PGVectorClient<br/>HNSW via pgvector extension<br/>pgvector.py:134-138"]
        Pinecone["PineconeClient<br/>Managed cloud index"]
    end
    
    subgraph "Traditional Databases - Faiss Indexing"
        Postgres["PostgresClient<br/>postgres.py"]
        Mongo["MongoDbClient<br/>mongo.py"]
        
        FaissIndex["faiss.IndexHNSWFlat<br/>faiss.IndexIDMap<br/>datastore.py:587-588"]
        
        IndexStorage["embeddings_index table<br/>stores serialized index<br/>postgres.py:39-51"]
    end
    
    BuildIndex --> IsVectorDB
    IsVectorDB -->|"is_vector_db = True"| Weaviate
    IsVectorDB -->|"is_vector_db = True"| Neo4j
    IsVectorDB -->|"is_vector_db = True"| PGVector
    IsVectorDB -->|"is_vector_db = True"| Pinecone
    
    IsVectorDB -->|"is_vector_db = False"| Postgres
    IsVectorDB -->|"is_vector_db = False"| Mongo
    
    Postgres --> FaissIndex
    Mongo --> FaissIndex
    
    FaissIndex --> IndexStorage
    
    Search --> IsVectorDB
```

**Sources:** [deepface/modules/datastore.py:478-626](), [deepface/modules/database/postgres.py:39-51](), [deepface/modules/database/weaviate.py:93-119](), [deepface/modules/database/neo4j.py:94-117](), [deepface/modules/database/pgvector.py:134-138]()

Vector databases handle index creation internally during database initialization, while traditional databases require explicit index building using the faiss library.

## Faiss Index Building for Traditional Databases

The `build_index` function creates HNSW (Hierarchical Navigable Small World) indexes for PostgreSQL and MongoDB backends using the faiss library.

### Index Building Process

```mermaid
flowchart TD
    Start["build_index() called<br/>datastore.py:478"]
    
    CheckVectorDB{"database_type in<br/>database_inventory<br/>is_vector_db?<br/>datastore.py:522"}
    
    SkipBuild["Log: DB manages own indexes<br/>Return early<br/>datastore.py:525-526"]
    
    ImportFaiss["Import faiss library<br/>datastore.py:529-531"]
    
    ConnectDB["__connect_database()<br/>datastore.py:533-537"]
    
    GetExisting["__get_index()<br/>Check for existing index<br/>datastore.py:539-552"]
    
    FetchEmbeddings["db_client.fetch_all_embeddings()<br/>Get all embeddings matching criteria<br/>datastore.py:555-571"]
    
    FilterUnindexed["Filter out already indexed embeddings<br/>Compare with indexed_embeddings set<br/>datastore.py:573-579"]
    
    CreateIndex["faiss.IndexHNSWFlat<br/>embedding_dim_size, max_neighbors_per_node<br/>Wrap in faiss.IndexIDMap<br/>datastore.py:587-588"]
    
    AddVectors["index.add_with_ids()<br/>Add vectors in batches<br/>datastore.py:591-597"]
    
    SerializeIndex["faiss.write_index()<br/>to temp file<br/>datastore.py:605-607"]
    
    ReadBytes["Read serialized index bytes<br/>datastore.py:609-610"]
    
    UpsertDB["db_client.upsert_embeddings_index()<br/>Store in embeddings_index table<br/>datastore.py:613-621"]
    
    Cleanup["Remove temp file<br/>datastore.py:624-625"]
    
    Start --> CheckVectorDB
    CheckVectorDB -->|"True"| SkipBuild
    CheckVectorDB -->|"False"| ImportFaiss
    ImportFaiss --> ConnectDB
    ConnectDB --> GetExisting
    GetExisting --> FetchEmbeddings
    FetchEmbeddings --> FilterUnindexed
    FilterUnindexed --> CreateIndex
    CreateIndex --> AddVectors
    AddVectors --> SerializeIndex
    SerializeIndex --> ReadBytes
    ReadBytes --> UpsertDB
    UpsertDB --> Cleanup
```

**Sources:** [deepface/modules/datastore.py:478-626]()

### Function Signature and Parameters

```python
def build_index(
    model_name: str = "VGG-Face",
    detector_backend: str = "opencv",
    align: bool = True,
    l2_normalize: bool = False,
    database_type: str = "postgres",
    connection_details: Optional[Union[Dict[str, Any], str]] = None,
    connection: Any = None,
    batch_size: int = 1000,
    max_neighbors_per_node: int = 32,
) -> None:
```

**Sources:** [deepface/modules/datastore.py:478-488]()

Key parameters:
- `max_neighbors_per_node`: Controls HNSW index connectivity (default: 32). Higher values improve recall but increase memory usage.
- `batch_size`: Number of vectors to add to index per batch (default: 1000)
- Index parameters are matched to model/detector/alignment/normalization configuration

### HNSW Index Structure

The system uses faiss's `IndexHNSWFlat` implementation with `IndexIDMap` wrapper:

```python
# Create base HNSW index
base_index = faiss.IndexHNSWFlat(embedding_dim_size, max_neighbors_per_node)
# Wrap with ID mapping to preserve database IDs
index = faiss.IndexIDMap(base_index)
```

**Sources:** [deepface/modules/datastore.py:587-588]()

This allows mapping faiss internal indices to database record IDs, enabling result retrieval after ANN search.

## Index Storage Schema

Traditional databases store serialized faiss indexes in a dedicated table.

### PostgreSQL Index Storage

```sql
CREATE TABLE IF NOT EXISTS embeddings_index (
    id SERIAL PRIMARY KEY,
    model_name TEXT,
    detector_backend TEXT,
    align BOOL,
    l2_normalized BOOL,
    index_data BYTEA,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now(),
    UNIQUE (model_name, detector_backend, align, l2_normalized)
);
```

**Sources:** [deepface/modules/database/postgres.py:39-51]()

The unique constraint ensures one index per configuration. The `index_data` column stores the serialized faiss index as binary data.

### Index Upsert and Retrieval

```mermaid
graph LR
    subgraph "Index Storage"
        Upsert["upsert_embeddings_index()<br/>postgres.py:130-160<br/>mongo.py:101-136"]
        Get["get_embeddings_index()<br/>postgres.py:162-196<br/>mongo.py:137-172"]
    end
    
    subgraph "Operations"
        BuildIdx["build_index()<br/>Creates/updates index"]
        Search["search() with ann<br/>Loads index for querying"]
    end
    
    BuildIdx --> Upsert
    Search --> Get
    
    Upsert --> IndexTable["embeddings_index table<br/>BYTEA index_data"]
    IndexTable --> Get
```

**Sources:** [deepface/modules/database/postgres.py:130-196](), [deepface/modules/database/mongo.py:101-172]()

The upsert operation updates existing indexes when new embeddings are registered, supporting incremental index building.

## ANN Search Execution

The `search` function accepts a `search_method` parameter to specify exact or ANN search.

### Search Method Selection

```mermaid
flowchart TD
    SearchCall["search(search_method='ann')<br/>datastore.py:139"]
    
    CheckMethod{"search_method<br/>datastore.py:269, 341, 397"}
    
    IsVectorDB{"database_type<br/>is_vector_db?<br/>datastore.py:267"}
    
    subgraph "Traditional DB - Faiss ANN"
        LoadIndex["Get embeddings_index from DB<br/>faiss.deserialize_index()<br/>datastore.py:277-285"]
        
        FaissSearch["index.search(query_vector, k)<br/>Returns distances, indices<br/>datastore.py:288-289"]
        
        ConvertDist["Convert distance based on metric<br/>euclidean: sqrt(distance)<br/>cosine: distance / 2<br/>datastore.py:292-296"]
        
        FetchMetadata["db_client.search_by_id()<br/>Get img_name for IDs<br/>datastore.py:333-336"]
    end
    
    subgraph "Vector DB - Native ANN"
        NativeSearch["db_client.search_by_vector()<br/>weaviate/neo4j/pgvector/pinecone<br/>datastore.py:344-351"]
        
        NativeResults["Results include distance<br/>already computed by DB<br/>datastore.py:359-393"]
    end
    
    SearchCall --> CheckMethod
    CheckMethod -->|"'ann'"| IsVectorDB
    
    IsVectorDB -->|"False"| LoadIndex
    LoadIndex --> FaissSearch
    FaissSearch --> ConvertDist
    ConvertDist --> FetchMetadata
    
    IsVectorDB -->|"True"| NativeSearch
    NativeSearch --> NativeResults
    
    CheckMethod -->|"'exact'"| ExactSearch["Exact distance computation<br/>datastore.py:397-472"]
```

**Sources:** [deepface/modules/datastore.py:139-476]()

### Distance Metric Adjustment for ANN

```python
# ANN search forces specific distance metrics based on normalization
if search_method == "ann":
    new_distance_metric = "cosine" if l2_normalize is True else "euclidean"
    if new_distance_metric != distance_metric:
        logger.warn(f"Overwriting distance_metric to '{new_distance_metric}'...")
        distance_metric = new_distance_metric
```

**Sources:** [deepface/modules/datastore.py:230-238]()

This ensures compatibility between faiss index type and query:
- L2-normalized vectors: cosine distance
- Non-normalized vectors: euclidean distance

### Faiss ANN Search Implementation

For traditional databases, the ANN search process:

1. **Load Index**: Deserialize faiss index from database
   ```python
   embeddings_index_bytes = db_client.get_embeddings_index(...)
   embeddings_index_buffer = np.frombuffer(embeddings_index_bytes, dtype=np.uint8)
   embeddings_index = faiss.deserialize_index(embeddings_index_buffer)
   ```

2. **Execute Search**: Query index with embedding vector
   ```python
   query_vector = np.array(result["embedding"], dtype="float32").reshape(1, -1)
   distances, indices = embeddings_index.search(query_vector, k or 20)
   ```

3. **Convert Distances**: Transform faiss distances to standard metrics
   ```python
   distance = (
       math.sqrt(distances[0][i])  # Euclidean
       if distance_metric == "euclidean"
       else distances[0][i] / 2      # Cosine
   )
   ```

4. **Fetch Metadata**: Retrieve image names using database IDs
   ```python
   id_mappings = db_client.search_by_id(ids=df["id"].tolist())
   ```

**Sources:** [deepface/modules/datastore.py:269-339]()

### Vector Database ANN Search

Vector databases execute ANN search natively:

| Database | Index Type | Distance Function | Implementation |
|----------|------------|-------------------|----------------|
| Weaviate | HNSW | `cosine` or `l2-squared` | `weaviate.py:96-101, 234-281` |
| Neo4j | GDS Vector Index | `cosine` or `euclidean` | `neo4j.py:94-117, 245-315` |
| PGVector | HNSW | `<=>` (cosine) or `<->` (L2) | `pgvector.py:134-138, 307-366` |
| Pinecone | Cloud-managed | `cosine` or `euclidean` | Native API |

**Sources:** [deepface/modules/database/weaviate.py:93-119](), [deepface/modules/database/neo4j.py:94-117](), [deepface/modules/database/pgvector.py:134-138]()

Vector databases return results directly with computed distances, eliminating the need for separate metadata queries.

## Native Vector Database Indexing

Vector databases create and manage indexes during initialization.

### Weaviate HNSW Configuration

```python
"vectorIndexConfig": {
    "M": int(os.getenv("WEAVIATE_HNSW_M", "16")),
    "distance": "cosine" if l2_normalized else "l2-squared",
}
```

**Sources:** [deepface/modules/database/weaviate.py:98-101]()

The `M` parameter (default: 16) controls HNSW connectivity, configurable via environment variable `WEAVIATE_HNSW_M`.

### Neo4j Vector Index Creation

```cypher
CREATE VECTOR INDEX {node_label}_embedding_idx IF NOT EXISTS
FOR (d:{node_label})
ON (d.embedding)
OPTIONS {
    indexConfig: {
        `vector.dimensions`: {dimensions},
        `vector.similarity_function`: '{similarity_function}'
    }
};
```

**Sources:** [deepface/modules/database/neo4j.py:94-104]()

Neo4j uses the Graph Data Science (GDS) plugin for vector indexing. The system validates GDS installation during client initialization.

### PGVector HNSW Index

```sql
CREATE INDEX {index_name}
ON {table_name}
USING hnsw (embedding {vector_ops});
```

Where `vector_ops` is:
- `vector_cosine_ops`: For L2-normalized embeddings
- `vector_l2_ops`: For non-normalized embeddings

**Sources:** [deepface/modules/database/pgvector.py:134-138]()

PGVector extends PostgreSQL with native vector operations and HNSW indexing.

## Search Result Structure

Both exact and ANN search return consistent result formats.

### Result DataFrame Schema

```python
{
    "id": int,                    # Database record ID
    "img_name": str,              # Image identifier
    "model_name": str,            # Recognition model used
    "detector_backend": str,      # Detector used
    "aligned": bool,              # Alignment flag
    "l2_normalized": bool,        # Normalization flag
    "search_method": str,         # "exact" or "ann"
    "target_x": int,              # Face bounding box
    "target_y": int,
    "target_w": int,
    "target_h": int,
    "threshold": float,           # Distance threshold
    "distance_metric": str,       # "cosine", "euclidean", etc.
    "distance": float,            # Computed distance
    "confidence": float,          # Confidence score (0-100)
}
```

**Sources:** [deepface/modules/datastore.py:207-225, 298-319, 362-383]()

Results are sorted by distance (ascending) and filtered by threshold unless `similarity_search=True`.

## Performance Considerations

### Index Building Time Complexity

| Operation | Complexity | Notes |
|-----------|-----------|-------|
| HNSW Construction | O(N log N) | N = number of embeddings |
| Batch Addition | O(B × log N) | B = batch size |
| Index Serialization | O(N × M) | M = max_neighbors_per_node |

**Sources:** [deepface/modules/datastore.py:591-597]()

The system processes embeddings in batches (default: 1000) to manage memory usage during index construction.

### ANN Search Time Complexity

| Search Type | Complexity | Accuracy |
|-------------|-----------|----------|
| Exact Search | O(N × D) | 100% |
| ANN (HNSW) | O(log N) | ~95-99% |

Where:
- N = number of embeddings
- D = embedding dimension

**Sources:** [deepface/modules/datastore.py:288-289]()

ANN search trades minimal accuracy loss for significant speed improvements on large databases.

### Incremental Index Updates

The system supports incremental index building:

```python
# Check existing index
if index is not None:
    indexed_indices = faiss.vector_to_array(index.id_map)
    indexed_embeddings = set(indexed_indices)
    
# Filter unindexed embeddings
unindexed_source_embeddings = [
    item for item in source_embeddings 
    if item["id"] not in indexed_embeddings
]
```

**Sources:** [deepface/modules/datastore.py:546-575]()

This allows adding new embeddings to existing indexes without rebuilding from scratch.

## Index Configuration Matrix

Different configurations require separate indexes:

| Parameter | Values | Impact |
|-----------|--------|--------|
| `model_name` | VGG-Face, Facenet, etc. | Embedding dimension |
| `detector_backend` | opencv, retinaface, etc. | Face preprocessing |
| `align` | True/False | Face orientation |
| `l2_normalize` | True/False | Distance metric compatibility |

**Sources:** [deepface/modules/datastore.py:478-488]()

Each unique combination creates a separate index to ensure consistency between stored embeddings and search queries.

## Error Handling

### Missing Index Error

```python
if not doc:
    raise ValueError(
        "No Embeddings index found for the specified parameters "
        f"{model_name=}, {detector_backend=}, "
        f"{aligned=}, {l2_normalized=}. "
        "You must run build_index first."
    )
```

**Sources:** [deepface/modules/database/postgres.py:192-196]()

Users must call `build_index()` before attempting ANN search on traditional databases.

### Faiss Import Error

```python
try:
    import faiss
except ImportError as e:
    raise ValueError(
        "faiss is not installed. Please install faiss to use "
        "approximate nearest neighbour."
    ) from e
```

**Sources:** [deepface/modules/datastore.py:271-275]()

Faiss is an optional dependency required only for ANN search on PostgreSQL and MongoDB.

## Usage Examples

### Building Index for PostgreSQL

```python
# Build index for specific configuration
DeepFace.build_index(
    model_name="ArcFace",
    detector_backend="retinaface",
    align=True,
    l2_normalize=True,
    database_type="postgres",
    max_neighbors_per_node=32,
)
```

### Performing ANN Search

```python
# Search using ANN with built index
results = DeepFace.search(
    img="query.jpg",
    model_name="ArcFace",
    detector_backend="retinaface",
    align=True,
    l2_normalize=True,
    search_method="ann",  # Use ANN instead of exact
    k=10,  # Return top 10 matches
    database_type="postgres",
)
```

**Sources:** [README.md:90-98]()

### Vector Database (No Manual Indexing)

```python
# Vector databases manage indexes automatically
results = DeepFace.search(
    img="query.jpg",
    model_name="Facenet",
    search_method="ann",  # Automatically uses native index
    k=20,
    database_type="weaviate",
)
```

**Sources:** [deepface/modules/datastore.py:524-526]()

Vector databases do not require explicit `build_index()` calls as they maintain indexes internally.

---

# Page: Models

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

# Page: Face Detection Models

# Face Detection Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/commons/weight_utils.py](deepface/commons/weight_utils.py)
- [deepface/models/Detector.py](deepface/models/Detector.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/models/face_detection/Yolo.py](deepface/models/face_detection/Yolo.py)
- [deepface/modules/__init__.py](deepface/modules/__init__.py)

</details>



This document provides comprehensive technical documentation for all face detection models supported by DeepFace. Face detection is the first critical stage in the processing pipeline, responsible for locating facial regions before recognition or analysis. DeepFace supports 15+ detection model variants across multiple architectures, from traditional computer vision methods to modern deep learning approaches. For the broader detection system architecture, see page 3.1. For face recognition models, see page 6.2.

## Model Overview

DeepFace supports 15+ face detection models organized into several categories. Models are selected via the `detector_backend` parameter in API functions. The system uses a factory pattern via `modeling.build_model(task='face_detector', model_name=backend)` to instantiate detector instances.

| Model | Type | Input Size | Confidence Threshold | Landmarks | Dependencies | Model Class |
|-------|------|------------|---------------------|-----------|--------------|-------------|
| `opencv` | Haar Cascade | Variable | 1.1 (scale) | Eyes (fallback) | OpenCV | `OpenCvClient` |
| `ssd` | CNN (Caffe) | 300×300 | 0.90 | Eyes (fallback) | OpenCV DNN | `SsdClient` |
| `dlib` | HOG+SVM | Variable | N/A | 5 points | dlib | `DlibClient` |
| `mtcnn` | Multi-stage CNN | Variable | 0.9 (min) | 5 points | mtcnn | `MtCnnClient` |
| `fastmtcnn` | Optimized MTCNN | Variable | 0.9 (min) | 5 points | facenet-pytorch | `FastMtCnnClient` |
| `retinaface` | Single-stage CNN | 640×640 | 0.90 | 5 points | retinaface | `RetinaFaceClient` |
| `mediapipe` | BlazeFace-based | 192×192 | 0.5 | 6 points | mediapipe | `MediaPipeClient` |
| `yolov8n` | YOLOv8-Nano | Variable | 0.25 | Eyes | ultralytics ≥8.1.6 | `YoloDetectorClientV8n` |
| `yolov8m` | YOLOv8-Medium | Variable | 0.25 | Eyes | ultralytics | `YoloDetectorClientV8m` |
| `yolov8l` | YOLOv8-Large | Variable | 0.25 | Eyes | ultralytics | `YoloDetectorClientV8l` |
| `yolov11n` | YOLOv11-Nano | Variable | 0.25 | No | ultralytics ≥8.3.203 | `YoloDetectorClientV11n` |
| `yolov11s` | YOLOv11-Small | Variable | 0.25 | No | ultralytics ≥8.3.203 | `YoloDetectorClientV11s` |
| `yolov11m` | YOLOv11-Medium | Variable | 0.25 | No | ultralytics ≥8.3.203 | `YoloDetectorClientV11m` |
| `yolov11l` | YOLOv11-Large | Variable | 0.25 | No | ultralytics ≥8.3.203 | `YoloDetectorClientV11l` |
| `yolov12n` | YOLOv12-Nano | Variable | 0.25 | No | ultralytics | `YoloDetectorClientV12n` |
| `yolov12s` | YOLOv12-Small | Variable | 0.25 | No | ultralytics | `YoloDetectorClientV12s` |
| `yolov12m` | YOLOv12-Medium | Variable | 0.25 | No | ultralytics | `YoloDetectorClientV12m` |
| `yolov12l` | YOLOv12-Large | Variable | 0.25 | No | ultralytics | `YoloDetectorClientV12l` |
| `yunet` | Lightweight CNN | 320×320 | 0.90 | 5 points | OpenCV ≥4.8 | `YuNetClient` |
| `centerface` | Anchor-free | Variable | 0.50 | 5 points | TensorFlow/Keras | `CenterFaceClient` |
| `skip` | No detection | N/A | N/A | None | None | N/A |

Sources: [deepface/DeepFace.py:62-65](), [deepface/models/face_detection/Yolo.py:17-59]()

## Model Architecture and Hierarchy

All detection models implement the abstract `Detector` interface, providing a uniform API for face detection operations. The `modeling` module acts as a factory that instantiates specific detector implementations based on the backend name.

**Detector Factory Pattern:**
```mermaid
graph TB
    subgraph "API Functions"
        API["DeepFace.extract_faces()<br/>DeepFace.verify()<br/>DeepFace.analyze()"]
    end
    
    subgraph "Detection Module"
        API --> DM["detection.extract_faces()"]
        DM --> DF["detection.detect_faces()"]
    end
    
    subgraph "Model Factory"
        DF --> MB["modeling.build_model()<br/>task='face_detector'"]
        MB --> CACHE["cached_models dict<br/>Singleton Pattern"]
    end
    
    subgraph "Detector Interface"
        CACHE --> BASE["Detector (ABC)<br/>detect_faces(img)"]
    end
    
    subgraph "Traditional CV Models"
        BASE --> OCV["OpenCvClient<br/>Haar Cascade"]
        BASE --> DLIB["DlibClient<br/>HOG+SVM"]
    end
    
    subgraph "CNN Models"
        BASE --> SSD["SsdClient<br/>ResNet-10"]
        BASE --> MTCNN["MtCnnClient<br/>P-Net/R-Net/O-Net"]
        BASE --> FAST["FastMtCnnClient<br/>facenet-pytorch"]
        BASE --> RETINA["RetinaFaceClient<br/>ResNet-50"]
        BASE --> CENTER["CenterFaceClient<br/>MobileNetV2"]
    end
    
    subgraph "YOLO Models"
        BASE --> YOLO["YoloDetectorClient<br/>Base Class"]
        YOLO --> V8N["YoloDetectorClientV8n"]
        YOLO --> V8M["YoloDetectorClientV8m"]
        YOLO --> V8L["YoloDetectorClientV8l"]
        YOLO --> V11N["YoloDetectorClientV11n"]
        YOLO --> V11S["YoloDetectorClientV11s"]
        YOLO --> V11M["YoloDetectorClientV11m"]
        YOLO --> V11L["YoloDetectorClientV11l"]
        YOLO --> V12N["YoloDetectorClientV12n"]
        YOLO --> V12S["YoloDetectorClientV12s"]
        YOLO --> V12M["YoloDetectorClientV12m"]
        YOLO --> V12L["YoloDetectorClientV12l"]
    end
    
    subgraph "Other Models"
        BASE --> MP["MediaPipeClient<br/>BlazeFace"]
        BASE --> YUN["YuNetClient<br/>OpenCV"]
    end
    
    subgraph "Output"
        OCV --> FAR["FacialAreaRegion<br/>x,y,w,h,eyes,confidence"]
        MTCNN --> FAR
        YOLO --> FAR
        MP --> FAR
    end
```

Sources: [deepface/models/Detector.py:13-31](), [deepface/models/face_detection/Yolo.py:66-70](), [deepface/models/face_detection/MtCnn.py:14-22]()

## Detector Interface and Data Structures

All detection models implement the `Detector` abstract base class, ensuring a uniform interface across different backends. The detection pipeline produces `FacialAreaRegion` objects that are converted to `DetectedFace` objects after extraction and alignment.

**Class Hierarchy:**
```mermaid
classDiagram
    class Detector {
        <<abstract>>
        +detect_faces(img: NDArray) List~FacialAreaRegion~
    }
    
    class FacialAreaRegion {
        <<dataclass>>
        +x: int
        +y: int  
        +w: int
        +h: int
        +left_eye: Optional~Tuple~
        +right_eye: Optional~Tuple~
        +confidence: Optional~float~
        +nose: Optional~Tuple~
        +mouth_left: Optional~Tuple~
        +mouth_right: Optional~Tuple~
    }
    
    class DetectedFace {
        <<dataclass>>
        +img: NDArray
        +facial_area: FacialAreaRegion
        +confidence: float
    }
    
    class OpenCvClient {
        +model: dict~CascadeClassifier~
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class SsdClient {
        +model: dict~cv2.dnn~
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class MtCnnClient {
        +model: MTCNN
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class YoloDetectorClient {
        +model: YOLO
        +build_model(YoloModel) YOLO
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class YuNetClient {
        +model: FaceDetectorYN
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    class DlibClient {
        +model: dict
        +detect_faces(img) List~FacialAreaRegion~
    }
    
    Detector <|-- OpenCvClient
    Detector <|-- SsdClient
    Detector <|-- MtCnnClient  
    Detector <|-- YoloDetectorClient
    Detector <|-- YuNetClient
    Detector <|-- DlibClient
    
    OpenCvClient ..> FacialAreaRegion : creates
    SsdClient ..> FacialAreaRegion : creates
    MtCnnClient ..> FacialAreaRegion : creates
    YoloDetectorClient ..> FacialAreaRegion : creates
    YuNetClient ..> FacialAreaRegion : creates
    DlibClient ..> FacialAreaRegion : creates
    
    DetectedFace *-- FacialAreaRegion : contains
```

**Data Flow:**
```mermaid
flowchart LR
    IMG["Input Image<br/>NDArray"] --> DETECT["Detector.detect_faces()"]
    DETECT --> FAR["List[FacialAreaRegion]<br/>x,y,w,h + landmarks"]
    FAR --> EXTRACT["detection.extract_face()"]
    EXTRACT --> CROP["Crop & Align"]
    CROP --> DF["DetectedFace<br/>img + metadata"]
```

Sources: [deepface/models/Detector.py:13-77](), [deepface/models/face_detection/Yolo.py:66-70](), [deepface/models/face_detection/MtCnn.py:14-24]()

## Weight Management System

All detection models (except OpenCV) require pre-trained weights that are automatically downloaded and cached on first use. The system uses `weight_utils` module for unified weight management.

**Weight Download Flow:**
```mermaid
flowchart TD
    BUILD["modeling.build_model()"] --> CHECK{"Weight file exists?"}
    CHECK -->|No| DOWNLOAD["weight_utils.download_weights_if_necessary()"]
    CHECK -->|Yes| LOAD["Load from cache"]
    
    DOWNLOAD --> SOURCE{"Source type?"}
    SOURCE -->|Google Drive| GDOWN["gdown.download()"]
    SOURCE -->|GitHub URL| GDOWN
    SOURCE -->|Direct URL| GDOWN
    
    GDOWN --> COMPRESS{"Compressed?"}
    COMPRESS -->|zip| UNZIP["zipfile.extractall()"]
    COMPRESS -->|bz2| UNBZ2["bz2.BZ2File.read()"]
    COMPRESS -->|No| CACHE
    
    UNZIP --> CACHE["~/.deepface/weights/"]
    UNBZ2 --> CACHE
    LOAD --> CACHE
    CACHE --> MODEL["Model Instance"]
```

**Storage Location:**
- Base path: `~/.deepface/weights/`
- Determined by: `folder_utils.get_deepface_home()`
- Persistent across sessions

**Weight URLs by Model:**
The `weight_utils.download_all_models_in_one_shot()` function contains all weight URLs:

```python
# Face Detection Models
SSD_MODEL       # deploy.prototxt
SSD_WEIGHTS     # res10_300x300_ssd_iter_140000.caffemodel
YUNET_WEIGHTS   # face_detection_yunet_2023mar.onnx
DLIB_FD_WEIGHTS # shape_predictor_5_face_landmarks.dat
CENTERFACE_WEIGHTS
# YOLO variants (12 weight files)
YoloModel.V8N.value  # yolov8n-face.pt
YoloModel.V11N.value # yolov11n-face.pt
# ... etc
```

**Bulk Download:**
```python
from deepface.commons import weight_utils
weight_utils.download_all_models_in_one_shot()
```

Sources: [deepface/commons/weight_utils.py:29-78](), [deepface/commons/weight_utils.py:104-233](), [deepface/models/face_detection/Yolo.py:95-98]()

## Traditional Computer Vision Models

### OpenCV (Haar Cascade)

The default detector using Haar cascade classifiers for face and eye detection.

**Implementation Details:**
- File: [deepface/models/face_detection/OpenCv.py]()
- Class: `OpenCvClient`
- Method: Uses `cv2.CascadeClassifier` with pre-trained XML files
- Cascade files: `haarcascade_frontalface_default.xml`, `haarcascade_eye.xml`
- No external weight download required (bundled with OpenCV)

**Characteristics:**
- Fast CPU inference
- Lower accuracy on challenging poses/lighting
- Scale factor: 1.1 for multi-scale detection
- Eye detection used for alignment when available

**Detection Process:**
1. Convert to grayscale: `gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)`
2. Detect faces: `face_cascade.detectMultiScale(gray, 1.1, 10)`
3. For each face, detect eyes within facial region
4. Calculate eye centers for alignment

Sources: [deepface/models/face_detection/OpenCv.py]()

### Dlib (HOG + SVM)

Dlib's HOG-based face detector with 5-point facial landmark predictor.

**Implementation Details:**
- File: [deepface/models/face_detection/Dlib.py]()
- Class: `DlibClient`
- Model: HOG + Linear SVM classifier
- Landmark predictor: `shape_predictor_5_face_landmarks.dat`
- Weight URL: Defined in `WEIGHTS_URL` constant

**Key Features:**
- Optional dependency: `pip install dlib`
- Returns `dlib.rectangle` objects for face bounding boxes
- 5-point landmarks: 2 eyes, nose tip, 2 mouth corners
- Confidence scores calculated from detection score (capped at 0-1 range)

**Eye Position Calculation:**
```python
# Left eye = average of landmarks 0 and 1
left_eye = (
    int((shape.part(0).x + shape.part(1).x) // 2),
    int((shape.part(0).y + shape.part(1).y) // 2)
)
# Right eye = average of landmarks 2 and 3
right_eye = (
    int((shape.part(2).x + shape.part(3).x) // 2),
    int((shape.part(2).y + shape.part(3).y) // 2)
)
```

**Additional Landmarks:**
- Nose: `shape.part(4)` 
- Mouth left: `shape.part(3)`
- Mouth right: `shape.part(2)`

Sources: [deepface/models/face_detection/Dlib.py:82-89](), [deepface/models/face_detection/Dlib.py:91-101]()

## CNN-Based Detection Models

### SSD (Single Shot Detector)

ResNet-10 based SSD model using OpenCV's DNN module with Caffe backend.

**Implementation Details:**
- File: [deepface/models/face_detection/Ssd.py]()
- Class: `SsdClient`
- Architecture: ResNet-10 300×300 SSD
- Framework: Caffe (loaded via OpenCV DNN)

**Model Files:**
- Prototxt: `deploy.prototxt` (network architecture definition)
- Weights: `res10_300x300_ssd_iter_140000.caffemodel`
- Download: Automatic via `weight_utils.download_weights_if_necessary()`

**URLs:**
```python
MODEL_URL = "https://github.com/opencv/opencv/raw/3.4.0/samples/dnn/face_detector/deploy.prototxt"
WEIGHTS_URL = "https://github.com/opencv/opencv_3rdparty/raw/dnn_samples_face_detector_20170830/res10_300x300_ssd_iter_140000.caffemodel"
```

**Detection Pipeline:**
1. Create blob: `cv2.dnn.blobFromImage(img, 1.0, (300, 300), (104.0, 177.0, 123.0))`
2. Mean subtraction: (104.0, 177.0, 123.0) for BGR channels
3. Forward pass through network
4. Filter detections by confidence threshold ≥ 0.90
5. Falls back to OpenCV Haar cascade for eye detection

**Output Processing:**
- Raw detection shape: `[1, 1, N, 7]` where N = number of detections
- Each detection: `[image_id, class_id, confidence, x1, y1, x2, y2]`
- Coordinates normalized to [0, 1], scaled by image dimensions

Sources: [deepface/models/face_detection/Ssd.py:19-21](), [deepface/models/face_detection/Ssd.py:46-47](), [deepface/models/face_detection/Ssd.py:68-81]()

### MTCNN (Multi-Task Cascaded CNN)

Three-stage cascaded CNN architecture for face detection and alignment.

**Implementation Details:**
- File: [deepface/models/face_detection/MtCnn.py]()
- Class: `MtCnnClient`
- Dependency: `mtcnn` package
- Architecture: P-Net → R-Net → O-Net cascade

**Network Stages:**
1. **P-Net (Proposal Network)**: Generates candidate windows
2. **R-Net (Refine Network)**: Refines candidates
3. **O-Net (Output Network)**: Final detection + 5 landmarks

**Landmark Detection:**
- 5 facial landmarks: left eye, right eye, nose, left mouth, right mouth
- Landmarks returned in observer perspective (swapped in implementation)
- Input: RGB format (converts BGR to RGB via `img[:, :, ::-1]`)

**Key Configuration:**
- Minimum face size: Configurable (default in mtcnn package)
- Confidence threshold: 0.9 minimum
- Scale factor: Multi-scale pyramid detection

**Eye Coordinate Mapping:**
```python
# MTCNN returns in observer perspective, swap for person perspective
left_eye = current_detection["keypoints"]["right_eye"]  # Person's left
right_eye = current_detection["keypoints"]["left_eye"]  # Person's right
```

Sources: [deepface/models/face_detection/MtCnn.py:14-22](), [deepface/models/face_detection/MtCnn.py:38-60]()

### FastMTCNN

Optimized MTCNN implementation from facenet-pytorch package.

**Implementation Details:**
- File: [deepface/models/face_detection/FastMtCnn.py]()
- Class: `FastMtCnnClient`
- Dependency: `facenet-pytorch` package
- Optimization: Batch processing and GPU support

**Key Differences from Standard MTCNN:**
- Faster inference through batching
- Better GPU utilization
- Same 3-stage cascade architecture
- Compatible with PyTorch ecosystem

Sources: [deepface/models/face_detection/FastMtCnn.py]()

### RetinaFace

Single-stage dense face detector with multi-task learning.

**Implementation Details:**
- File: [deepface/models/face_detection/RetinaFace.py]()
- Class: `RetinaFaceClient`
- Dependency: `retinaface` package
- Backbone: ResNet-50

**Features:**
- Single-stage detection (no cascade)
- Dense anchor-based detection
- Multi-task learning: detection + classification + bbox regression + landmarks
- 5 facial landmarks: eyes, nose, mouth corners
- Input size: 640×640 pixels

**Configuration:**
- Confidence threshold: 0.90
- NMS (Non-Maximum Suppression) applied
- Returns high-quality landmarks for alignment

Sources: [deepface/models/face_detection/RetinaFace.py]()

### CenterFace

Anchor-free face detection using center point prediction.

**Implementation Details:**
- File: [deepface/models/face_detection/CenterFace.py]()
- Class: `CenterFaceClient`
- Backbone: MobileNetV2 (lightweight)
- Method: Anchor-free center point detection

**Characteristics:**
- No anchor boxes required
- Detects face centers as keypoints
- Lightweight architecture suitable for edge devices
- 5 facial landmarks included
- Confidence threshold: 0.50 (more permissive)

**Weight Management:**
```python
WEIGHTS_URL = "https://github.com/serengil/deepface_models/releases/download/..."
```

Sources: [deepface/commons/weight_utils.py:134]()

## YOLO Model Family

DeepFace supports 12 YOLO variants across 3 major versions (v8, v11, v12) with 4 size configurations each (nano, small, medium, large). All YOLO models share a common implementation structure.

**YOLO Model Architecture:**
```mermaid
graph TB
    subgraph "YoloDetectorClient Base"
        BASE["YoloDetectorClient<br/>Base Implementation"]
        BUILD["build_model(model: YoloModel)"]
        DETECT["detect_faces(img)"]
    end
    
    subgraph "YoloModel Enum"
        V8N["V8N: yolov8n-face.pt"]
        V8M["V8M: yolov8m-face.pt"]
        V8L["V8L: yolov8l-face.pt"]
        V11N["V11N: yolov11n-face.pt"]
        V11S["V11S: yolov11s-face.pt"]
        V11M["V11M: yolov11m-face.pt"]
        V11L["V11L: yolov11l-face.pt"]
        V12N["V12N: yolov12n-face.pt"]
        V12S["V12S: yolov12s-face.pt"]
        V12M["V12M: yolov12m-face.pt"]
        V12L["V12L: yolov12l-face.pt"]
    end
    
    subgraph "Specific Implementations"
        BASE --> CV8N["YoloDetectorClientV8n"]
        BASE --> CV8M["YoloDetectorClientV8m"]
        BASE --> CV8L["YoloDetectorClientV8l"]
        BASE --> CV11N["YoloDetectorClientV11n"]
        BASE --> CV11S["YoloDetectorClientV11s"]
        BASE --> CV11M["YoloDetectorClientV11m"]
        BASE --> CV11L["YoloDetectorClientV11l"]
        BASE --> CV12N["YoloDetectorClientV12n"]
        BASE --> CV12S["YoloDetectorClientV12s"]
        BASE --> CV12M["YoloDetectorClientV12m"]
        BASE --> CV12L["YoloDetectorClientV12l"]
    end
    
    BUILD --> V8N
    BUILD --> V8M
    BUILD --> V11N
    BUILD --> V12L
    
    CV8N --> ULTRALYTICS["Ultralytics YOLO"]
    CV11N --> ULTRALYTICS
    CV12N --> ULTRALYTICS
```

Sources: [deepface/models/face_detection/Yolo.py:17-64](), [deepface/models/face_detection/Yolo.py:163-215]()

### YOLOv8 Variants

**Implementation Details:**
- File: [deepface/models/face_detection/Yolo.py:17-27]()
- Ultralytics version requirement: ≥ 8.1.6 for v8n
- Framework: PyTorch via ultralytics package

**Model Variants:**
| Variant | Weight File | Size | Source |
|---------|-------------|------|--------|
| `yolov8n` | yolov8n-face.pt | Nano | derronqi/yolov8-face |
| `yolov8m` | yolov8m-face.pt | Medium | YapaLab/yolo-face |
| `yolov8l` | yolov8l-face.pt | Large | YapaLab/yolo-face |

**Download URLs:**
```python
V8N = ("yolov8n-face.pt", "https://drive.google.com/uc?id=1qcr9DbgsX3ryrz2uU8w4Xm3cOrRywXqb")
V8M = ("yolov8m-face.pt", "https://github.com/YapaLab/yolo-face/releases/download/1.0.0/yolov8m-face.pt")
V8L = ("yolov8l-face.pt", "https://github.com/YapaLab/yolo-face/releases/download/1.0.0/yolov8l-face.pt")
```

**Eye Keypoint Detection:**
- YOLOv8 variants detect eye positions through keypoints
- Available via `result.keypoints.xy[0]` for left and right eyes
- Keypoint indices: 0 = right eye, 1 = left eye
- Confidence scores available via `result.keypoints.conf`

Sources: [deepface/models/face_detection/Yolo.py:18-27](), [deepface/models/face_detection/Yolo.py:138-146]()

### YOLOv11 Variants

**Implementation Details:**
- File: [deepface/models/face_detection/Yolo.py:28-43]()
- Ultralytics version requirement: ≥ 8.3.203
- Framework: PyTorch via ultralytics package

**Model Variants:**
| Variant | Weight File | Size | Source |
|---------|-------------|------|--------|
| `yolov11n` | yolov11n-face.pt | Nano | akanametov/yolo-face |
| `yolov11s` | yolov11s-face.pt | Small | akanametov/yolo-face |
| `yolov11m` | yolov11m-face.pt | Medium | akanametov/yolo-face |
| `yolov11l` | yolov11l-face.pt | Large | YapaLab/yolo-face |

**Download URLs:**
```python
V11N = ("yolov11n-face.pt", "https://github.com/akanametov/yolo-face/releases/download/1.0.0/yolov11n-face.pt")
V11S = ("yolov11s-face.pt", "https://github.com/akanametov/yolo-face/releases/download/1.0.0/yolov11s-face.pt")
V11M = ("yolov11m-face.pt", "https://github.com/akanametov/yolo-face/releases/download/1.0.0/yolov11m-face.pt")
V11L = ("yolov11l-face.pt", "https://github.com/YapaLab/yolo-face/releases/download/1.0.0/yolov11l-face.pt")
```

**Key Difference from YOLOv8:**
- No keypoint detection for eyes
- `result.keypoints` is always `None`
- Eye positions set to `None` in `FacialAreaRegion`
- Alignment must use bounding box center if needed

Sources: [deepface/models/face_detection/Yolo.py:28-43](), [deepface/models/face_detection/Yolo.py:137-142]()

### YOLOv12 Variants

**Implementation Details:**
- File: [deepface/models/face_detection/Yolo.py:44-59]()
- Latest YOLO version for face detection
- Framework: PyTorch via ultralytics package

**Model Variants:**
| Variant | Weight File | Size |
|---------|-------------|------|
| `yolov12n` | yolov12n-face.pt | Nano |
| `yolov12s` | yolov12s-face.pt | Small |
| `yolov12m` | yolov12m-face.pt | Medium |
| `yolov12l` | yolov12l-face.pt | Large |

**Download URLs:**
All hosted on YapaLab/yolo-face GitHub releases:
```python
V12N = ("yolov12n-face.pt", "https://github.com/YapaLab/yolo-face/releases/download/1.0.0/yolov12n-face.pt")
# ... similar for s, m, l variants
```

**Shared Characteristics (All YOLO Variants):**
- Confidence threshold: 0.25 (configurable via `YOLO_MIN_DETECTION_CONFIDENCE` env var)
- Prediction method: `model.predict(img, verbose=False, show=False, conf=0.25)[0]`
- Output: Bounding boxes in `[x_center, y_center, width, height]` format
- Conversion to corner format: `x = x_center - w/2`, `y = y_center - h/2`

Sources: [deepface/models/face_detection/Yolo.py:44-59](), [deepface/models/face_detection/Yolo.py:116-148]()

### YOLO Detection Process

**Unified Detection Pipeline:**
```python
# Configuration
conf = float(os.getenv("YOLO_MIN_DETECTION_CONFIDENCE", "0.25"))

# Inference
results = self.model.predict(img, verbose=False, show=False, conf=conf)[0]

# Process each detection
for result in results:
    # Extract bounding box (xywh format)
    x, y, w, h = result.boxes.xywh.tolist()[0]
    confidence = result.boxes.conf.tolist()[0]
    
    # Convert to corner format
    x, y, w, h = int(x - w/2), int(y - h/2), int(w), int(h)
    
    # Extract keypoints (YOLOv8 only)
    if result.keypoints is not None:
        right_eye = result.keypoints.xy[0][0].tolist()
        left_eye = result.keypoints.xy[0][1].tolist()
```

**Version Checking:**
```python
current_version = tuple(map(int, ultralytics.__version__.split(".")[:3]))

if model.name == "V8N" and current_version < (8, 1, 6):
    raise ValueError("Yolov8n-face model requires ultralytics version 8.1.6 or higher.")
    
if model.name in ["V11N", "V11S", "V11M"] and current_version < (8, 3, 203):
    raise ValueError("Yolov11 models require ultralytics version 8.3.203 or higher.")
```

Sources: [deepface/models/face_detection/Yolo.py:88-94](), [deepface/models/face_detection/Yolo.py:115-148]()

## Other Modern Detection Models

### MediaPipe

Google's BlazeFace-based face detection optimized for mobile and edge devices.

**Implementation Details:**
- File: [deepface/models/face_detection/MediaPipe.py]()
- Class: `MediaPipeClient`
- Dependency: `mediapipe` package
- Architecture: BlazeFace (MobileNet-based)

**Key Features:**
- Optimized for mobile/edge deployment
- Input size: 192×192 pixels internally
- 6 facial landmarks: eyes, nose tip, mouth center, ears
- Confidence threshold: 0.5 (default, configurable)
- Fast CPU inference

**Landmark Mapping:**
MediaPipe returns 6 keypoints that are mapped to standard face landmarks for alignment compatibility.

Sources: [deepface/models/face_detection/MediaPipe.py]()

### YuNet

OpenCV's lightweight face detector optimized for embedded systems.

**Implementation Details:**
- File: [deepface/models/face_detection/YuNet.py]()
- Class: `YuNetClient`
- Dependency: OpenCV ≥ 4.8
- Native OpenCV implementation (no external frameworks)

**Configuration:**
```python
# Environment variable configuration
score_threshold = float(os.environ.get("yunet_score_threshold", "0.9"))

# Model initialization
face_detector = cv2.FaceDetectorYN.create(
    model=weight_file,
    config="",
    input_size=(width, height),
    score_threshold=score_threshold,
)
```

**Automatic Scaling:**
- Images larger than 640px are automatically resized
- Maintains aspect ratio during resize
- Prevents memory issues with high-resolution images

```python
if height > 640 or width > 640:
    r = 640.0 / max(height, width)
    img = cv2.resize(img, (int(width * r), int(height * r)))
```

**Landmark Detection:**
- 5 facial landmarks: left eye, right eye, nose tip, left mouth, right mouth
- Coordinates returned in pixel space
- High precision for alignment operations

**Weight Download:**
```python
WEIGHTS_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx"
```

Sources: [deepface/models/face_detection/YuNet.py:40-42](), [deepface/models/face_detection/YuNet.py:72](), [deepface/models/face_detection/YuNet.py:80-83]()

## Model Selection Guidelines

Choosing the appropriate detection model depends on the specific use case requirements for accuracy, speed, and resource constraints.

**Selection Matrix:**

| Use Case | Recommended Models | Rationale |
|----------|-------------------|-----------|
| **High Accuracy** | `retinaface`, `mtcnn`, `yolov8l`, `yolov11l` | State-of-the-art detection with robust landmark localization |
| **Real-time (CPU)** | `opencv`, `yunet`, `mediapipe`, `yolov8n` | Optimized for CPU inference, low latency |
| **Real-time (GPU)** | `yolov8m`, `yolov11m`, `ssd` | GPU-accelerated with good speed/accuracy balance |
| **Mobile/Edge** | `yunet`, `mediapipe`, `yolov12n` | Lightweight models for resource-constrained devices |
| **Alignment Critical** | `retinaface`, `mtcnn`, `dlib` | Precise 5-point landmark detection |
| **No Dependencies** | `opencv` | Only requires OpenCV, no external downloads |
| **Batch Processing** | `yolov8l`, `yolov11l`, `fastmtcnn` | Optimized for processing multiple images |

**Performance Characteristics:**

```mermaid
graph LR
    subgraph "Speed Tier 1 (Fastest)"
        T1_OPENCV["opencv<br/>~5ms"]
        T1_YUNET["yunet<br/>~10ms"]
        T1_MP["mediapipe<br/>~15ms"]
    end
    
    subgraph "Speed Tier 2 (Fast)"
        T2_SSD["ssd<br/>~20ms"]
        T2_YOLO8N["yolov8n<br/>~25ms"]
        T2_DLIB["dlib<br/>~30ms"]
    end
    
    subgraph "Speed Tier 3 (Balanced)"
        T3_YOLO8M["yolov8m<br/>~40ms"]
        T3_MTCNN["mtcnn<br/>~50ms"]
        T3_CENTER["centerface<br/>~45ms"]
    end
    
    subgraph "Speed Tier 4 (Accurate)"
        T4_RETINA["retinaface<br/>~70ms"]
        T4_YOLO8L["yolov8l<br/>~80ms"]
        T4_YOLO11L["yolov11l<br/>~85ms"]
    end
```

**Note:** Timing estimates are approximate and vary based on hardware, image resolution, and number of faces.

Sources: General recommendations based on model architectures documented above

## Configuration and Environment Variables

Detection models support runtime configuration through environment variables for fine-tuning behavior without code changes.

**YOLO Configuration:**
```python
# Minimum detection confidence threshold
os.environ["YOLO_MIN_DETECTION_CONFIDENCE"] = "0.25"  # Default: 0.25
```

**YuNet Configuration:**
```python
# Score threshold for face detection
os.environ["yunet_score_threshold"] = "0.9"  # Default: 0.9
```

**Model Caching:**
The `modeling` module maintains a singleton cache to prevent redundant model loading:
```python
# Cache structure in modeling.build_model()
cached_models = {}  # Global singleton
# Key format: f"face_detector_{model_name}"
```

Sources: [deepface/models/face_detection/Yolo.py:120](), [deepface/models/face_detection/YuNet.py:40-42]()

## Usage Examples

**Basic face extraction:**
```python
faces = extract_faces(
    img_path="image.jpg",
    detector_backend="retinaface",
    enforce_detection=True,
    align=True
)
```

**Multiple face detection with limits:**
```python
faces = extract_faces(
    img_path="group_photo.jpg", 
    detector_backend="yolov8",
    max_faces=5,
    expand_percentage=10
)
```

**Skip detection for pre-cropped faces:**
```python
faces = extract_faces(
    img_path="cropped_face.jpg",
    detector_backend="skip",
    enforce_detection=False
)
```

Sources: [deepface/modules/detection.py:38-98]()

---

# Page: Face Recognition Models

# Face Recognition Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [deepface/DeepFace.py](deepface/DeepFace.py)
- [deepface/commons/image_utils.py](deepface/commons/image_utils.py)
- [deepface/models/FacialRecognition.py](deepface/models/FacialRecognition.py)
- [deepface/models/face_detection/MtCnn.py](deepface/models/face_detection/MtCnn.py)
- [deepface/models/face_detection/OpenCv.py](deepface/models/face_detection/OpenCv.py)
- [deepface/models/facial_recognition/Buffalo_L.py](deepface/models/facial_recognition/Buffalo_L.py)
- [deepface/models/facial_recognition/Dlib.py](deepface/models/facial_recognition/Dlib.py)
- [deepface/models/facial_recognition/SFace.py](deepface/models/facial_recognition/SFace.py)
- [deepface/models/facial_recognition/VGGFace.py](deepface/models/facial_recognition/VGGFace.py)
- [requirements_additional.txt](requirements_additional.txt)

</details>



## Overview

DeepFace provides 11 distinct face recognition models that convert face images into numerical vector representations called embeddings. Each model implements the `FacialRecognition` abstract base class [deepface/models/FacialRecognition.py:23-28]() and follows a consistent interface for generating embeddings, but differs in architecture, embedding dimensionality, accuracy, and computational requirements.

The models are organized in the `deepface/models/facial_recognition/` directory, with each model implementing its own preprocessing logic and neural network architecture. Model weights are automatically downloaded and cached in the `~/.deepface/weights/` directory when first used.

For performance benchmarking and model comparison, see page 8.3. For model management and caching mechanisms, see page 6.4.

## Model Architecture Pattern

All face recognition models inherit from the `FacialRecognition` abstract base class and implement a consistent interface:

**FacialRecognition Base Class Architecture**
```mermaid
graph TB
    subgraph "Abstract Base Class"
        ABC["FacialRecognition (ABC)<br/>deepface/models/FacialRecognition.py"]
        
        subgraph "Required Attributes"
            MODEL["model: Model or Any"]
            NAME["model_name: str"]
            INPUT["input_shape: Tuple[int, int]"]
            OUTPUT["output_shape: int"]
        end
        
        subgraph "Core Methods"
            FORWARD["forward(img) -> embeddings<br/>Generates embedding vectors"]
        end
    end
    
    subgraph "Keras-based Models"
        VGG["VggFaceClient<br/>deepface/models/facial_recognition/VGGFace.py"]
        FN512["Facenet512Client"]
        FN128["Facenet128dClient"]
        ARC["ArcFaceClient"]
        GFN["GhostFaceNetClient"]
        DF["DeepFaceClient"]
        DID["DeepIDClient"]
        OF["OpenFaceClient"]
    end
    
    subgraph "Custom Backend Models"
        DLIB["DlibClient<br/>deepface/models/facial_recognition/Dlib.py<br/>Uses dlib library"]
        SFACE["SFaceClient<br/>deepface/models/facial_recognition/SFace.py<br/>Uses OpenCV DNN"]
        BUF["Buffalo_L<br/>deepface/models/facial_recognition/Buffalo_L.py<br/>Uses InsightFace ONNX"]
    end
    
    ABC --> VGG
    ABC --> FN512
    ABC --> FN128
    ABC --> ARC
    ABC --> GFN
    ABC --> DF
    ABC --> DID
    ABC --> OF
    ABC --> DLIB
    ABC --> SFACE
    ABC --> BUF
    
    MODEL --> FORWARD
    INPUT --> FORWARD
    OUTPUT --> FORWARD
```

**Forward Method Behavior**

The `forward()` method accepts preprocessed images and returns embeddings:
- **Input**: NumPy array with shape `(height, width, 3)` or `(batch_size, height, width, 3)`
- **Output**: `List[float]` for single image, `List[List[float]]` for batch
- **Keras Models**: Use `model(img, training=False)` or `model.predict_on_batch(img)` [deepface/models/FacialRecognition.py:29-57]()
- **Custom Models**: Override `forward()` to implement model-specific inference logic

Sources: [deepface/models/FacialRecognition.py:23-57](), [deepface/models/facial_recognition/VGGFace.py:47-81](), [deepface/models/facial_recognition/Dlib.py:19-58]()

## Model Specifications Summary

| Model Name   | Embedding Dim | Input Shape  | Model Type | Implementation Class | Weight Source |
|--------------|---------------|--------------|------------|---------------------|---------------|
| VGG-Face     | 4096          | (224, 224)   | Keras      | VggFaceClient       | GitHub Release |
| Facenet      | 128           | (160, 160)   | Keras      | Facenet128dClient   | GitHub Release |
| Facenet512   | 512           | (160, 160)   | Keras      | Facenet512Client    | GitHub Release |
| OpenFace     | 128           | (96, 96)     | Keras      | OpenFaceClient      | GitHub Release |
| DeepFace     | 4096          | (152, 152)   | Keras      | DeepFaceClient      | GitHub Release |
| DeepID       | 160           | (47, 55)     | Keras      | DeepIDClient        | GitHub Release |
| ArcFace      | 512           | (112, 112)   | Keras      | ArcFaceClient       | GitHub Release |
| Dlib         | 128           | (150, 150)   | dlib       | DlibClient          | dlib.net |
| SFace        | 128           | (112, 112)   | OpenCV DNN | SFaceClient         | OpenCV Zoo |
| GhostFaceNet | 512           | (112, 112)   | Keras      | GhostFaceNetClient  | GitHub Release |
| Buffalo_L    | 512           | (112, 112)   | ONNX       | Buffalo_L           | Google Drive |

**Embedding Dimension Categories:**
- **High-dimensional (4096-d)**: VGG-Face, DeepFace - Maximum discriminative power, higher memory usage
- **Medium-dimensional (512-d)**: Facenet512, ArcFace, GhostFaceNet, Buffalo_L - Balanced performance
- **Compact (128-d)**: Facenet, OpenFace, Dlib, SFace - Memory efficient, faster processing
- **Custom (160-d)**: DeepID - Specialized architecture

Sources: [deepface/DeepFace.py:54-72](), [deepface/models/facial_recognition/VGGFace.py:52-56](), [deepface/models/facial_recognition/Dlib.py:24-28](), [deepface/models/facial_recognition/Buffalo_L.py:19-23]()

## High-Dimensional Models (4096-d)

### VGG-Face

VGG-Face is a deep convolutional neural network based on the VGGNet architecture, trained on a large-scale face recognition dataset.

**Architecture**: 13 convolutional layers + 3 fully connected layers
**Implementation**: [deepface/models/facial_recognition/VGGFace.py:47-169]()
**Class**: `VggFaceClient`

**Key Characteristics:**
- **Input Shape**: `(224, 224, 3)` - requires larger input images
- **Output Shape**: 4096-dimensional embeddings with L2 normalization [deepface/models/facial_recognition/VGGFace.py:73-80]()
- **Architecture**: Sequential CNN with ZeroPadding, Convolution, MaxPooling, and Dropout layers [deepface/models/facial_recognition/VGGFace.py:83-134]()
- **Final Layer**: Extracts features from Flatten layer before classification layer [deepface/models/facial_recognition/VGGFace.py:161-166]()
- **Normalization**: Applies L2 normalization to embeddings using `verification.l2_normalize()` [deepface/models/facial_recognition/VGGFace.py:76-79]()

**Weight Loading:**
```python
WEIGHTS_URL = "https://github.com/serengil/deepface_models/releases/download/v1.0/vgg_face_weights.h5"
```
[deepface/models/facial_recognition/VGGFace.py:41-43]()

### DeepFace

The original DeepFace model from Facebook, implementing a 3D alignment approach and deep metric learning.

**Architecture**: 9-layer deep neural network
**Implementation**: Located in `deepface/models/facial_recognition/DeepFace.py`
**Class**: `DeepFaceClient`

**Key Characteristics:**
- **Input Shape**: `(152, 152, 3)`
- **Output Shape**: 4096-dimensional embeddings
- **Use Case**: Historical significance, but lower accuracy compared to modern models

Sources: [deepface/models/facial_recognition/VGGFace.py:47-169]()

## Medium-Dimensional Models (512-d)

### Facenet512

Enhanced version of FaceNet with 512-dimensional embeddings for improved discriminative power.

**Architecture**: Inception-ResNet-v1 backbone
**Implementation**: Located in `deepface/models/facial_recognition/Facenet.py`
**Class**: `Facenet512Client`

**Key Characteristics:**
- **Input Shape**: `(160, 160, 3)`
- **Output Shape**: 512-dimensional embeddings
- **Training**: Triplet loss with hard negative mining
- **Advantages**: Better accuracy than 128-d variant with moderate memory increase

### ArcFace

State-of-the-art face recognition model using additive angular margin loss for improved feature discrimination.

**Architecture**: ResNet backbone with ArcFace loss
**Implementation**: Located in `deepface/models/facial_recognition/ArcFace.py`
**Class**: `ArcFaceClient`

**Key Characteristics:**
- **Input Shape**: `(112, 112, 3)`
- **Output Shape**: 512-dimensional embeddings
- **Training**: Angular margin penalty for enhanced feature discrimination
- **Use Case**: High accuracy applications requiring robust feature representations

### GhostFaceNet

Lightweight model using ghost modules for efficient feature extraction.

**Architecture**: GhostNet backbone adapted for face recognition
**Implementation**: Located in `deepface/models/facial_recognition/GhostFaceNet.py`
**Class**: `GhostFaceNetClient`

**Key Characteristics:**
- **Input Shape**: `(112, 112, 3)`
- **Output Shape**: 512-dimensional embeddings
- **Efficiency**: Reduced computational cost compared to standard ResNet models

### Buffalo_L

InsightFace Buffalo_L model optimized for production deployment with ONNX runtime.

**Architecture**: ResNet-50 backbone with InsightFace training
**Implementation**: [deepface/models/facial_recognition/Buffalo_L.py:18-105]()
**Class**: `Buffalo_L`

**Key Characteristics:**
- **Input Shape**: `(112, 112, 3)` [deepface/models/facial_recognition/Buffalo_L.py:21]()
- **Output Shape**: 512-dimensional embeddings [deepface/models/facial_recognition/Buffalo_L.py:22]()
- **Backend**: Uses InsightFace's ONNX model with `get_model()` and `model.prepare()` [deepface/models/facial_recognition/Buffalo_L.py:57-58]()
- **Preprocessing**: Converts RGB to BGR for the entire batch [deepface/models/facial_recognition/Buffalo_L.py:77-78]()
- **Forward Pass**: Processes each image in batch individually with `model.get_feat()` [deepface/models/facial_recognition/Buffalo_L.py:98-101]()
- **Dependencies**: Requires `insightface>=0.7.3`, `onnxruntime>=1.9.0` [deepface/models/facial_recognition/Buffalo_L.py:28-35]()

**Weight Source:**
```python
source_url = "https://drive.google.com/uc?export=download&confirm=pbef&id=1N0GL-8ehw_bz2eZQWz2b0A5XBdXdxZhg"
```
[deepface/models/facial_recognition/Buffalo_L.py:50]()

Sources: [deepface/models/facial_recognition/Buffalo_L.py:18-105]()

## Compact Models (128-d)

### Facenet (128-d)

The original FaceNet implementation with compact 128-dimensional embeddings.

**Architecture**: Inception-ResNet-v1 backbone
**Implementation**: Located in `deepface/models/facial_recognition/Facenet.py`
**Class**: `Facenet128dClient`

**Key Characteristics:**
- **Input Shape**: `(160, 160, 3)`
- **Output Shape**: 128-dimensional embeddings
- **Training**: Triplet loss optimization
- **Use Case**: Memory-efficient deployments with good accuracy

### OpenFace

Open-source FaceNet implementation optimized for efficiency.

**Architecture**: Neural network with Batch Normalization layers
**Implementation**: Located in `deepface/models/facial_recognition/OpenFace.py`
**Class**: `OpenFaceClient`

**Key Characteristics:**
- **Input Shape**: `(96, 96, 3)` - smallest input requirement
- **Output Shape**: 128-dimensional embeddings
- **Use Case**: Resource-constrained environments

### Dlib

High-quality face recognition using ResNet-based architecture from the dlib library.

**Architecture**: ResNet-34 with 29 convolutional layers
**Implementation**: [deepface/models/facial_recognition/Dlib.py:19-81]()
**Class**: `DlibClient`

**Key Characteristics:**
- **Input Shape**: `(150, 150, 3)` [deepface/models/facial_recognition/Dlib.py:27]()
- **Output Shape**: 128-dimensional embeddings [deepface/models/facial_recognition/Dlib.py:28]()
- **Backend**: Uses dlib's `face_recognition_model_v1` [deepface/models/facial_recognition/Dlib.py:78]()
- **Preprocessing**: Converts BGR to RGB, scales to [0, 255] range [deepface/models/facial_recognition/Dlib.py:44-50]()
- **Forward Pass**: Uses `model.compute_face_descriptor()` for batch processing [deepface/models/facial_recognition/Dlib.py:53-54]()
- **Dependencies**: Requires `dlib` library [deepface/models/facial_recognition/Dlib.py:65-70]()

**Weight Source:**
```python
WEIGHT_URL = "http://dlib.net/files/dlib_face_recognition_resnet_model_v1.dat.bz2"
```
[deepface/models/facial_recognition/Dlib.py:16]()

### SFace

OpenCV-based face recognition model using ONNX runtime for efficient inference.

**Architecture**: Custom CNN optimized for face verification
**Implementation**: [deepface/models/facial_recognition/SFace.py:20-85]()
**Class**: `SFaceClient`

**Key Characteristics:**
- **Input Shape**: `(112, 112, 3)` [deepface/models/facial_recognition/SFace.py:28]()
- **Output Shape**: 128-dimensional embeddings [deepface/models/facial_recognition/SFace.py:29]()
- **Backend**: Uses OpenCV's `FaceRecognizerSF.create()` [deepface/models/facial_recognition/SFace.py:76-78]()
- **Preprocessing**: Scales input to [0, 255] range as uint8 [deepface/models/facial_recognition/SFace.py:41]()
- **Forward Pass**: Batch processing with `model.feature()` method [deepface/models/facial_recognition/SFace.py:44-47]()
- **Dependencies**: Requires `opencv-contrib-python` [deepface/models/facial_recognition/SFace.py:80-84]()

**Weight Source:**
```python
WEIGHTS_URL = "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx"
```
[deepface/models/facial_recognition/SFace.py:17]()

Sources: [deepface/models/facial_recognition/Dlib.py:19-81](), [deepface/models/facial_recognition/SFace.py:20-85]()

## Other Dimensions

### DeepID (160-d)

Early deep learning face recognition model with unique embedding dimension.

**Architecture**: CNN with contrastive loss
**Implementation**: Located in `deepface/models/facial_recognition/DeepID.py`
**Class**: `DeepIDClient`

**Key Characteristics:**
- **Input Shape**: `(47, 55, 3)` - non-square input
- **Output Shape**: 160-dimensional embeddings
- **Use Case**: Historical implementation, limited practical use

Sources: [deepface/DeepFace.py:54-72]()

## Model Loading and Preprocessing

**Model Instantiation Flow**
```mermaid
graph TB
    subgraph "Model Building Process"
        BUILD["DeepFace.build_model(model_name)<br/>deepface/DeepFace.py:54-72"]
        MODELING["modeling.build_model(task, model_name)<br/>deepface/modules/modeling.py"]
        
        subgraph "Model Classes"
            INIT["Model.__init__()<br/>Creates model instance"]
            LOAD["load_model()<br/>Downloads weights if needed"]
            WEIGHTS["weight_utils.download_weights_if_necessary()<br/>deepface/commons/weight_utils.py"]
            CACHE["Singleton Cache<br/>cached_models dict"]
        end
        
        subgraph "Weight Sources"
            GITHUB["GitHub Releases<br/>serengil/deepface_models"]
            GDRIVE["Google Drive<br/>Buffalo_L model"]
            DLIB_NET["dlib.net<br/>Dlib weights"]
            OPENCV_ZOO["OpenCV Zoo<br/>SFace model"]
        end
    end
    
    BUILD --> MODELING
    MODELING --> CACHE
    CACHE -->|miss| INIT
    INIT --> LOAD
    LOAD --> WEIGHTS
    
    WEIGHTS --> GITHUB
    WEIGHTS --> GDRIVE
    WEIGHTS --> DLIB_NET
    WEIGHTS --> OPENCV_ZOO
```

**Preprocessing Requirements by Model:**

| Model        | BGR/RGB | Scale Range | Special Requirements |
|--------------|---------|-------------|---------------------|
| VGG-Face     | BGR     | [0, 1]      | L2 normalization applied post-inference |
| Facenet      | BGR     | [0, 1]      | Standard normalization |
| ArcFace      | BGR     | [0, 1]      | ArcFace-specific normalization |
| Dlib         | RGB     | [0, 255]    | uint8 conversion required |
| SFace        | BGR     | [0, 255]    | uint8 conversion required |
| Buffalo_L    | BGR     | [0, 1]      | RGB to BGR conversion in preprocessing |
| GhostFaceNet | BGR     | [0, 1]      | Standard normalization |
| OpenFace     | BGR     | [0, 1]      | Standard normalization |
| DeepFace     | BGR     | [0, 1]      | Standard normalization |
| DeepID       | BGR     | [0, 1]      | Non-square input shape |

The preprocessing module [deepface/modules/preprocessing.py]() applies model-specific normalization based on the `normalization` parameter:
- `base`: Standard [0, 1] scaling
- `raw`: No normalization
- `Facenet`, `Facenet2018`: Facenet-specific normalization
- `VGGFace`, `VGGFace2`: VGG-Face-specific normalization
- `ArcFace`: ArcFace-specific normalization

Sources: [deepface/DeepFace.py:54-72](), [deepface/models/facial_recognition/VGGFace.py:137-169](), [deepface/models/facial_recognition/Dlib.py:44-50](), [deepface/models/facial_recognition/Buffalo_L.py:60-79]()

## Model Selection Guidance

### High Accuracy Scenarios
- **Primary Choice**: `FaceNet512` with `retinaface` detector and `euclidean_l2` distance
- **Alternative**: `FaceNet` (128d) for reduced memory usage with minimal accuracy loss
- **Configuration**: Enable alignment, use `retinaface` or `fastmtcnn` detector

### Balanced Performance
- **Primary Choice**: `VGG-Face` or `ArcFace` for good accuracy with faster processing
- **Configuration**: `yunet` or `centerface` detector for speed/accuracy balance
- **Distance Metric**: `cosine` or `euclidean_l2` perform similarly

### Speed-Optimized Scenarios  
- **Primary Choice**: `SFace` or `GhostFaceNet` for acceptable accuracy with faster inference
- **Configuration**: `opencv` detector for maximum speed, disable alignment if necessary
- **Trade-off**: ~5-10% accuracy reduction for significant speed improvement

### Resource-Constrained Environments
- **Primary Choice**: `Dlib` for CPU-only environments with good accuracy
- **Configuration**: `opencv` detector, `euclidean` distance for simplicity
- **Consideration**: Dlib shows consistent performance across different detectors

```mermaid
flowchart TD
    START["Model Selection Decision"]
    
    ACCURACY["High Accuracy Priority?"]
    SPEED["Speed Priority?"]
    RESOURCES["Resource Constraints?"]
    
    HIGH_ACC["FaceNet512 +<br/>RetinaFace +<br/>Euclidean_L2"]
    BALANCED["VGG-Face/ArcFace +<br/>YuNet/CenterFace +<br/>Cosine"]
    FAST["SFace/GhostFaceNet +<br/>OpenCV +<br/>Euclidean"]
    CONSTRAINED["Dlib +<br/>OpenCV +<br/>Euclidean"]
    
    START --> ACCURACY
    ACCURACY -->|Yes| HIGH_ACC
    ACCURACY -->|No| SPEED
    SPEED -->|Yes| FAST
    SPEED -->|No| RESOURCES
    RESOURCES -->|Yes| CONSTRAINED
    RESOURCES -->|No| BALANCED
```

Sources: [benchmarks/README.md:21-116](), [README.md:185-201]()

The performance disparities between measured and declared scores often result from differences in detection, normalization, and training methodologies. Some models utilize re-implementations rather than original pre-trained weights, which can impact final accuracy scores.

---

# Page: Demographic Models

# Demographic Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [deepface/models/Demography.py](deepface/models/Demography.py)
- [deepface/models/demography/Age.py](deepface/models/demography/Age.py)
- [deepface/models/demography/Emotion.py](deepface/models/demography/Emotion.py)
- [deepface/models/demography/Gender.py](deepface/models/demography/Gender.py)
- [deepface/models/demography/Race.py](deepface/models/demography/Race.py)

</details>



## Purpose and Scope

This document describes the demographic attribute analysis models in DeepFace, which predict facial attributes including age, gender, emotion, and race from face images. These models inherit from a common abstract base class and provide probability distributions over their respective prediction categories.

For information about face detection models, see [Face Detection Models](#6.1). For face recognition models, see [Face Recognition Models](#6.2). For details on how these models are instantiated and cached, see [Model Management](#6.4). For usage of demographic analysis in the API, see [Facial Attribute Analysis](#4.3).

---

## Architecture Overview

DeepFace provides four demographic attribute analysis models, each predicting different facial characteristics:

| Model | Task | Output Classes | Base Architecture |
|-------|------|----------------|-------------------|
| Age | Apparent age prediction | 101 (ages 0-100) | VGGFace-based |
| Gender | Binary gender classification | 2 (Woman, Man) | VGGFace-based |
| Emotion | Emotion recognition | 7 (angry, disgust, fear, happy, sad, surprise, neutral) | Custom CNN |
| Race | Ethnic phenotype prediction | 6 (asian, indian, black, white, middle eastern, latino hispanic) | VGGFace-based |

All demographic models implement the `Demography` abstract base class and support both single-image and batch prediction modes.

**Sources:** [deepface/models/Demography.py:1-77](), [deepface/models/demography/Age.py:1-117](), [deepface/models/demography/Gender.py:1-99](), [deepface/models/demography/Emotion.py:1-130](), [deepface/models/demography/Race.py:1-95]()

---

## Demography Base Class

```mermaid
classDiagram
    class Demography {
        <<abstract>>
        +Model model
        +str model_name
        +predict(img)* NDArray
        #_predict_internal(img_batch) NDArray
        #_preprocess_batch_or_single_input(img) NDArray
    }
    
    class ApparentAgeClient {
        +Model model
        +str model_name = "Age"
        +predict(img) np.float64 | NDArray
    }
    
    class GenderClient {
        +Model model
        +str model_name = "Gender"
        +predict(img) NDArray
    }
    
    class EmotionClient {
        +Model model
        +str model_name = "Emotion"
        +predict(img) NDArray
        -_preprocess_image(img) NDArray
    }
    
    class RaceClient {
        +Model model
        +str model_name = "Race"
        +predict(img) NDArray
    }
    
    Demography <|-- ApparentAgeClient
    Demography <|-- GenderClient
    Demography <|-- EmotionClient
    Demography <|-- RaceClient
```

The `Demography` abstract base class defined in [deepface/models/Demography.py:22-30]() provides a common interface for all demographic models. Each concrete implementation must:

- Store a Keras `Model` instance in the `model` attribute
- Set a `model_name` string identifier
- Implement the abstract `predict()` method

The base class provides two utility methods:

**`_preprocess_batch_or_single_input(img)`** [deepface/models/Demography.py:58-76]()
- Converts single images, lists of images, or batched arrays into a standardized 4D numpy array format `(n, height, width, channels)`
- Adds batch dimension to single images if necessary

**`_predict_internal(img_batch)`** [deepface/models/Demography.py:32-56]()
- Performs prediction on a 4D batch tensor
- Uses `model(img_batch, training=False).numpy()` for single images (legacy method)
- Uses `model.predict_on_batch(img_batch)` for batched inputs
- Returns prediction probabilities as numpy arrays

**Sources:** [deepface/models/Demography.py:22-76]()

---

## VGGFace-Based Model Architecture

Three demographic models (Age, Gender, Race) share a common architecture pattern based on the VGGFace model:

### VGGFace-Based Model Construction Pattern

```mermaid
graph TD
    VGGBase["VGGFace.base_model()<br/>Load base VGGFace"] --> Extract["Extract layer[-4].output<br/>Convolutional features"]
    Extract --> Conv["Convolution2D(classes, (1,1))<br/>1x1 convolution layer"]
    Conv --> Flatten["Flatten()<br/>Flatten to 1D"]
    Flatten --> Softmax["Activation('softmax')<br/>Probability distribution"]
    Softmax --> FinalModel["Model(inputs, outputs)<br/>Complete model"]
    FinalModel --> LoadWeights["weight_utils.load_model_weights()<br/>Load pretrained weights"]
    LoadWeights --> ReturnModel["Return trained model"]
```

All three models follow this construction pattern:

1. Load the VGGFace base model via `VGGFace.base_model()`
2. Extract features from layer `-4` of the base model
3. Add a 1x1 convolution with `classes` filters
4. Flatten the output
5. Apply softmax activation for probability distribution
6. Download weights using `weight_utils.download_weights_if_necessary()`
7. Load weights into the model

The only difference between these models is the number of output classes:

| Model | Classes | Layer Name | Weight File |
|-------|---------|------------|-------------|
| Age | 101 | predictions | age_model_weights.h5 |
| Gender | 2 | predictions | gender_model_weights.h5 |
| Race | 6 | predictions | race_model_single_batch.h5 |

**Sources:** [deepface/models/demography/Age.py:68-100](), [deepface/models/demography/Gender.py:66-98](), [deepface/models/demography/Race.py:64-94]()

---

## Age Prediction Model

### ApparentAgeClient

The `ApparentAgeClient` class [deepface/models/demography/Age.py:33-66]() predicts apparent age from face images. Unlike the other demographic models that return probability distributions, age prediction returns a continuous age value.

**Model Characteristics:**
- **Output Classes:** 101 (representing ages 0-100)
- **Base Architecture:** VGGFace convolutional layers
- **Weights URL:** `https://github.com/serengil/deepface_models/releases/download/v1.0/age_model_weights.h5`
- **Input:** BGR images of shape `(224, 224, 3)`
- **Output:** Single float representing apparent age or array of ages for batched inputs

### Age Prediction Flow

```mermaid
graph LR
    Input["Input Image(s)<br/>(224, 224, 3)"] --> Preprocess["_preprocess_batch_or_single_input()<br/>Standardize to 4D array"]
    Preprocess --> Predict["_predict_internal()<br/>Get age probabilities"]
    Predict --> Probas["Age Probabilities<br/>(101 classes)"]
    Probas --> Calculate["find_apparent_age()<br/>Calculate weighted sum"]
    Calculate --> Age["Apparent Age<br/>float value"]
```

### Apparent Age Calculation

The `find_apparent_age()` function [deepface/models/demography/Age.py:103-116]() converts the 101-dimensional probability distribution to a single age value:

```
apparent_age = Σ(age_predictions[i] * i) for i in range(0, 101)
```

This weighted sum approach produces a continuous age estimate rather than selecting the class with maximum probability, providing more nuanced predictions (e.g., 27.3 years instead of just 27 or 28).

**Sources:** [deepface/models/demography/Age.py:33-116]()

---

## Gender Classification Model

### GenderClient

The `GenderClient` class [deepface/models/demography/Gender.py:38-63]() performs binary gender classification.

**Model Characteristics:**
- **Output Classes:** 2 (Woman, Man)
- **Labels:** `["Woman", "Man"]` [deepface/models/demography/Gender.py:34]()
- **Base Architecture:** VGGFace convolutional layers
- **Weights URL:** `https://github.com/serengil/deepface_models/releases/download/v1.0/gender_model_weights.h5`
- **Input:** BGR images of shape `(224, 224, 3)`
- **Output:** 2D probability array `[P(Woman), P(Man)]`

### Gender Prediction Example

For a single image, the model returns a numpy array like:
```
[0.85, 0.15]  # 85% confidence Woman, 15% confidence Man
```

For batched images with shape `(n, 224, 224, 3)`, returns shape `(n, 2)` with probabilities for each face.

**Sources:** [deepface/models/demography/Gender.py:38-98]()

---

## Emotion Detection Model

### EmotionClient

The `EmotionClient` class [deepface/models/demography/Emotion.py:41-83]() uses a custom CNN architecture distinct from the VGGFace-based models. It predicts facial expressions across seven emotion categories.

**Model Characteristics:**
- **Output Classes:** 7 emotions
- **Labels:** `["angry", "disgust", "fear", "happy", "sad", "surprise", "neutral"]` [deepface/models/demography/Emotion.py:32]()
- **Architecture:** Custom CNN with convolutional blocks
- **Weights URL:** `https://github.com/serengil/deepface_models/releases/download/v1.0/facial_expression_model_weights.h5`
- **Input Processing:** Converts BGR to grayscale, resizes to `(48, 48)`
- **Model Input:** Grayscale images of shape `(48, 48, 1)`
- **Output:** 7D probability array for emotion classes

### Emotion Model Architecture

```mermaid
graph TD
    Input["Input: (48, 48, 1)<br/>Grayscale image"] --> Conv1["Conv2D(64, 5x5)<br/>+ ReLU activation"]
    Conv1 --> Pool1["MaxPooling2D(5x5)<br/>stride=2"]
    
    Pool1 --> Conv2["Conv2D(64, 3x3) + ReLU"]
    Conv2 --> Conv3["Conv2D(64, 3x3) + ReLU"]
    Conv3 --> Pool2["AveragePooling2D(3x3)<br/>stride=2"]
    
    Pool2 --> Conv4["Conv2D(128, 3x3) + ReLU"]
    Conv4 --> Conv5["Conv2D(128, 3x3) + ReLU"]
    Conv5 --> Pool3["AveragePooling2D(3x3)<br/>stride=2"]
    
    Pool3 --> Flatten["Flatten()"]
    Flatten --> FC1["Dense(1024) + ReLU<br/>+ Dropout(0.2)"]
    FC1 --> FC2["Dense(1024) + ReLU<br/>+ Dropout(0.2)"]
    FC2 --> Output["Dense(7) + Softmax<br/>Emotion probabilities"]
```

The emotion model architecture [deepface/models/demography/Emotion.py:86-129]() consists of:

1. **First Convolutional Block:** 64 filters (5×5), max pooling (5×5, stride 2)
2. **Second Convolutional Block:** Two conv layers with 64 filters (3×3), average pooling (3×3, stride 2)
3. **Third Convolutional Block:** Two conv layers with 128 filters (3×3), average pooling (3×3, stride 2)
4. **Fully Connected Layers:** Two dense layers with 1024 units, ReLU activation, and 20% dropout
5. **Output Layer:** Dense layer with 7 units and softmax activation

### Emotion Preprocessing

The emotion model requires special preprocessing [deepface/models/demography/Emotion.py:50-60]():

1. Convert BGR to grayscale using `cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)`
2. Resize to `(48, 48)` using `cv2.resize()`
3. Add channel dimension to create shape `(48, 48, 1)`

This preprocessing is handled internally by `_preprocess_image()` before prediction.

**Sources:** [deepface/models/demography/Emotion.py:41-129]()

---

## Race Prediction Model

### RaceClient

The `RaceClient` class [deepface/models/demography/Race.py:35-61]() predicts ethnic phenotype categories.

**Model Characteristics:**
- **Output Classes:** 6 ethnic phenotypes
- **Labels:** `["asian", "indian", "black", "white", "middle eastern", "latino hispanic"]` [deepface/models/demography/Race.py:29]()
- **Base Architecture:** VGGFace convolutional layers
- **Weights URL:** `https://github.com/serengil/deepface_models/releases/download/v1.0/race_model_single_batch.h5`
- **Input:** BGR images of shape `(224, 224, 3)`
- **Output:** 6D probability array for race categories

The race model follows the same VGGFace-based architecture pattern as Age and Gender models, with 6 output classes corresponding to the ethnic phenotype categories.

**Sources:** [deepface/models/demography/Race.py:35-94]()

---

## Model Weight Management

All demographic models download their pretrained weights automatically on first use:

### Weight Download Flow

```mermaid
graph TD
    LoadModel["load_model() called"] --> CheckCache["weight_utils.download_weights_if_necessary()"]
    CheckCache --> FileExists{"Weight file<br/>exists locally?"}
    FileExists -->|Yes| LoadFromCache["Load from cache"]
    FileExists -->|No| Download["Download from GitHub"]
    Download --> SaveCache["Save to cache directory"]
    SaveCache --> LoadWeights["weight_utils.load_model_weights()"]
    LoadFromCache --> LoadWeights
    LoadWeights --> ReturnModel["Return model with<br/>loaded weights"]
```

### Weight URLs and Files

| Model | Weight File | Download URL |
|-------|-------------|--------------|
| Age | age_model_weights.h5 | github.com/serengil/deepface_models/releases/download/v1.0/age_model_weights.h5 |
| Gender | gender_model_weights.h5 | github.com/serengil/deepface_models/releases/download/v1.0/gender_model_weights.h5 |
| Emotion | facial_expression_model_weights.h5 | github.com/serengil/deepface_models/releases/download/v1.0/facial_expression_model_weights.h5 |
| Race | race_model_single_batch.h5 | github.com/serengil/deepface_models/releases/download/v1.0/race_model_single_batch.h5 |

Weight management is handled by the `weight_utils` module, which:
1. Checks if weights exist in the local cache directory
2. Downloads weights from GitHub releases if not present
3. Loads weights into the model using `load_model_weights()`

**Sources:** [deepface/models/demography/Age.py:94-98](), [deepface/models/demography/Gender.py:92-96](), [deepface/models/demography/Emotion.py:123-127](), [deepface/models/demography/Race.py:88-92]()

---

## Batch Processing Support

All demographic models support efficient batch processing through the `_predict_internal()` method:

### Prediction Mode Selection

```mermaid
graph TD
    Input["predict(img) called"] --> Preprocess["_preprocess_batch_or_single_input()<br/>Convert to 4D array"]
    Preprocess --> CheckBatch{"img_batch.shape[0] == 1?"}
    CheckBatch -->|Yes| SingleMode["model(img_batch, training=False)<br/>Legacy single prediction"]
    CheckBatch -->|No| BatchMode["model.predict_on_batch(img_batch)<br/>Batch prediction"]
    SingleMode --> ReturnSingle["Return predictions[0, :]"]
    BatchMode --> ReturnBatch["Return predictions array"]
```

The batch processing logic [deepface/models/Demography.py:32-56]() automatically selects the appropriate prediction method:

- **Single Image (batch size = 1):** Uses `model(img_batch, training=False).numpy()[0, :]` for compatibility
- **Multiple Images (batch size > 1):** Uses `model.predict_on_batch(img_batch)` for efficiency

### Input Format Flexibility

The `predict()` method accepts three input formats:

| Input Format | Example Shape | Preprocessing Action |
|-------------|---------------|---------------------|
| Single image | `(224, 224, 3)` | Add batch dimension → `(1, 224, 224, 3)` |
| List of images | `List[np.ndarray]` | Convert to array, add batch dim if needed |
| Batch array | `(n, 224, 224, 3)` | Use as-is |

This flexibility allows demographic models to process individual faces or entire batches efficiently, with automatic optimization based on input size.

**Sources:** [deepface/models/Demography.py:32-76]()

---

## Model Instantiation

Demographic models are instantiated through client classes that encapsulate model loading:

```mermaid
graph LR
    Client["ApparentAgeClient()"] --> Init["__init__()"]
    Init --> LoadModel["load_model()"]
    LoadModel --> BuildArch["Build VGGFace-based<br/>architecture"]
    BuildArch --> DownloadWeights["Download weights<br/>if necessary"]
    DownloadWeights --> LoadIntoModel["Load weights<br/>into model"]
    LoadIntoModel --> SetAttrs["Set self.model<br/>Set self.model_name"]
    SetAttrs --> Ready["Model ready<br/>for prediction"]
```

Each client class (`ApparentAgeClient`, `GenderClient`, `EmotionClient`, `RaceClient`) follows this pattern:

1. Constructor calls the corresponding `load_model()` function
2. `load_model()` constructs the model architecture
3. Weights are downloaded and loaded automatically
4. The loaded model is stored in `self.model`
5. Model name is set in `self.model_name`

This design decouples model construction from the `Demography` interface, allowing each model to have custom loading logic while maintaining a consistent prediction interface.

**Sources:** [deepface/models/demography/Age.py:38-40](), [deepface/models/demography/Gender.py:43-45](), [deepface/models/demography/Emotion.py:46-48](), [deepface/models/demography/Race.py:40-42]()

---

# Page: Model Management

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [deepface/commons/weight_utils.py](deepface/commons/weight_utils.py)
- [deepface/models/face_detection/Yolo.py](deepface/models/face_detection/Yolo.py)
- [deepface/modules/__init__.py](deepface/modules/__init__.py)
- [deepface/modules/demography.py](deepface/modules/demography.py)
- [deepface/modules/detection.py](deepface/modules/detection.py)
- [deepface/modules/modeling.py](deepface/modules/modeling.py)
- [deepface/modules/recognition.py](deepface/modules/recognition.py)
- [deepface/modules/representation.py](deepface/modules/representation.py)
- [deepface/modules/streaming.py](deepface/modules/streaming.py)
- [deepface/modules/verification.py](deepface/modules/verification.py)

</details>



This page documents the model management system in DeepFace, including the factory pattern implementation, singleton caching mechanism, and weight management integration. The modeling module provides a centralized interface for loading and managing all machine learning models used throughout the system.

For information about specific model architectures, see:
- Face detection model implementations: [Face Detection Models](#6.1)
- Face recognition model implementations: [Face Recognition Models](#6.2)  
- Demographic analysis model implementations: [Demographic Models](#6.3)
- Weight downloading and caching: [Weight Management](#8.1)

---

## Architecture Overview

The model management system follows a factory pattern with singleton caching to ensure efficient model initialization and memory usage. All models are accessed through the `build_model` function, which handles model instantiation, caching, and weight loading.

### Model Management Flow

```mermaid
flowchart TD
    Client["Client Code<br/>(verification, detection, etc)"]
    BuildModel["build_model()<br/>Factory Function"]
    Cache["cached_models<br/>Global Singleton Cache"]
    Registry["AVAILABLE_MODELS<br/>Model Registry"]
    ModelClass["Model Class<br/>(VggFaceClient, etc)"]
    WeightUtils["weight_utils<br/>Weight Management"]
    ModelInstance["Model Instance<br/>(with loaded weights)"]
    
    Client -->|"build_model(task, model_name)"| BuildModel
    BuildModel -->|"Check cache"| Cache
    Cache -->|"Cache miss"| Registry
    Cache -->|"Cache hit"| ModelInstance
    Registry -->|"Lookup class"| ModelClass
    ModelClass -->|"__init__"| WeightUtils
    WeightUtils -->|"Download if needed"| ModelClass
    ModelClass -->|"Return instance"| Cache
    Cache -->|"Store & return"| ModelInstance
    ModelInstance -->|"Return"| Client
    
    BuildModel -->|"Check if task exists"| Registry
```

**Sources:** [deepface/modules/modeling.py:98-131]()

---

## The build_model Function

The `build_model` function is the central entry point for all model instantiation in DeepFace. It implements the factory pattern with singleton caching to prevent redundant model loading.

### Function Signature

```python
def build_model(task: str, model_name: str) -> Any
```

### Parameters

| Parameter | Type | Description | Valid Values |
|-----------|------|-------------|--------------|
| `task` | `str` | The model category/task type | `facial_recognition`, `face_detector`, `facial_attribute`, `spoofing` |
| `model_name` | `str` | Specific model identifier | Model-specific names (e.g., `VGG-Face`, `opencv`, `Age`) |

### Task Types and Models

```mermaid
graph TB
    subgraph "Task: facial_recognition"
        FR1["VGG-Face"]
        FR2["Facenet / Facenet512"]
        FR3["OpenFace"]
        FR4["DeepFace"]
        FR5["DeepID"]
        FR6["Dlib"]
        FR7["ArcFace"]
        FR8["SFace"]
        FR9["GhostFaceNet"]
        FR10["Buffalo_L"]
    end
    
    subgraph "Task: face_detector"
        FD1["opencv"]
        FD2["mtcnn"]
        FD3["ssd"]
        FD4["dlib"]
        FD5["retinaface"]
        FD6["mediapipe"]
        FD7["yolov8n/m/l"]
        FD8["yolov11n/s/m/l"]
        FD9["yolov12n/s/m/l"]
        FD10["yunet"]
        FD11["fastmtcnn"]
        FD12["centerface"]
    end
    
    subgraph "Task: facial_attribute"
        FA1["Age"]
        FA2["Gender"]
        FA3["Emotion"]
        FA4["Race"]
    end
    
    subgraph "Task: spoofing"
        SP1["Fasnet"]
    end
```

**Sources:** [deepface/modules/modeling.py:50-95](), [deepface/modules/modeling.py:98-131]()

---

## Singleton Caching Mechanism

The model management system implements singleton caching to ensure each model is loaded only once during the application lifecycle. This significantly reduces memory usage and initialization overhead.

### Cache Structure

The `cached_models` global dictionary has a two-level structure:

```python
cached_models: Dict[str, Dict[str, Any]] = {
    "facial_recognition": {},
    "face_detector": {},
    "facial_attribute": {},
    "spoofing": {}
}
```

### Caching Logic

```mermaid
flowchart TD
    Start["build_model(task, model_name)"]
    CheckGlobal{"cached_models<br/>exists in globals?"}
    InitCache["Initialize cached_models<br/>with empty dicts for each task"]
    CheckTask{"task in<br/>AVAILABLE_MODELS?"}
    TaskError["Raise UnimplementedError<br/>'unimplemented task'"]
    CheckCache{"cached_models[task]<br/>.get(model_name)<br/>is None?"}
    ReturnCached["Return cached instance"]
    LookupClass["Lookup class from<br/>AVAILABLE_MODELS[task][model_name]"]
    CheckClass{"Class<br/>found?"}
    ModelError["Raise UnimplementedError<br/>'Invalid model_name'"]
    Instantiate["Instantiate model class<br/>model_class()"]
    StoreCache["cached_models[task][model_name]<br/>= instance"]
    ReturnNew["Return new instance"]
    
    Start --> CheckGlobal
    CheckGlobal -->|No| InitCache
    CheckGlobal -->|Yes| CheckTask
    InitCache --> CheckTask
    CheckTask -->|No| TaskError
    CheckTask -->|Yes| CheckCache
    CheckCache -->|No| ReturnCached
    CheckCache -->|Yes| LookupClass
    LookupClass --> CheckClass
    CheckClass -->|No| ModelError
    CheckClass -->|Yes| Instantiate
    Instantiate --> StoreCache
    StoreCache --> ReturnNew
```

**Sources:** [deepface/modules/modeling.py:114-131]()

### Cache Initialization

The cache is lazily initialized on first use:

```python
if "cached_models" not in globals():
    cached_models = {current_task: {} for current_task in AVAILABLE_MODELS.keys()}
```

This ensures the cache is created only when needed and persists across multiple calls within the same Python process.

**Sources:** [deepface/modules/modeling.py:120-121]()

---

## Model Registry

The `AVAILABLE_MODELS` constant defines all available models organized by task type. It maps task names to dictionaries of model classes.

### Registry Structure

```python
AVAILABLE_MODELS: Final[AvailableModels] = {
    "facial_recognition": dict[str, type[FacialRecognition]],
    "spoofing": dict[str, type[FasNet.Fasnet]],
    "facial_attribute": dict[str, type[Demography]],
    "face_detector": dict[str, type[Detector]]
}
```

### Type-Safe Registry Definition

The registry uses a TypedDict for type safety:

```python
class AvailableModels(TypedDict):
    facial_recognition: dict[str, type[FacialRecognition]]
    spoofing: dict[str, type[FasNet.Fasnet]]
    facial_attribute: dict[str, type[Demography]]
    face_detector: dict[str, type[Detector]]
```

**Sources:** [deepface/modules/modeling.py:43-48](), [deepface/modules/modeling.py:50-95]()

### Model Class Organization

```mermaid
graph LR
    subgraph "Model Import Structure"
        direction TB
        FR["facial_recognition/"]
        FD["face_detection/"]
        FA["demography/"]
        SP["spoofing/"]
        
        FR --> VGG["VGGFace.VggFaceClient"]
        FR --> FN["Facenet.FaceNet128dClient<br/>Facenet.FaceNet512dClient"]
        FR --> OF["OpenFace.OpenFaceClient"]
        FR --> DF["FbDeepFace.DeepFaceClient"]
        FR --> DID["DeepID.DeepIdClient"]
        FR --> DL["Dlib.DlibClient"]
        FR --> AF["ArcFace.ArcFaceClient"]
        FR --> SF["SFace.SFaceClient"]
        FR --> GF["GhostFaceNet.GhostFaceNetClient"]
        FR --> BF["Buffalo_L.Buffalo_L"]
        
        FD --> CV["OpenCv.OpenCvClient"]
        FD --> MT["MtCnn.MtCnnClient"]
        FD --> SS["Ssd.SsdClient"]
        FD --> YO["Yolo.YoloDetectorClient*"]
        
        FA --> AG["Age.ApparentAgeClient"]
        FA --> GN["Gender.GenderClient"]
        FA --> EM["Emotion.EmotionClient"]
        FA --> RC["Race.RaceClient"]
        
        SP --> FS["FasNet.Fasnet"]
    end
```

**Sources:** [deepface/modules/modeling.py:7-32]()

---

## Integration with Weight Management

The model management system integrates seamlessly with the weight utilities to handle automatic downloading and caching of model weights.

### Weight Download Flow

```mermaid
sequenceDiagram
    participant Client
    participant BuildModel as build_model()
    participant ModelClass as Model.__init__()
    participant WeightUtils as weight_utils
    participant FileSystem as File System
    
    Client->>BuildModel: build_model("facial_recognition", "VGG-Face")
    BuildModel->>ModelClass: VggFaceClient()
    ModelClass->>WeightUtils: download_weights_if_necessary(file_name, source_url)
    WeightUtils->>FileSystem: Check if weights exist at ~/.deepface/weights/
    
    alt Weights exist
        FileSystem-->>WeightUtils: File found
        WeightUtils-->>ModelClass: Return file path
    else Weights missing
        FileSystem-->>WeightUtils: File not found
        WeightUtils->>FileSystem: Download from source_url using gdown
        WeightUtils->>FileSystem: Extract if compressed (zip/bz2)
        WeightUtils-->>ModelClass: Return file path
    end
    
    ModelClass->>ModelClass: Load weights into model
    ModelClass-->>BuildModel: Return initialized model
    BuildModel-->>Client: Return model instance
```

**Sources:** [deepface/commons/weight_utils.py:29-79]()

### Weight Storage Location

All model weights are stored in a consistent location:

```
~/.deepface/weights/
├── vgg_face_weights.h5
├── facenet_weights.h5
├── facenet512_weights.h5
├── openface_weights.h5
├── age_model_weights.h5
├── gender_model_weights.h5
├── yolov8n-face.pt
└── ...
```

The `folder_utils.get_deepface_home()` function determines the base directory.

**Sources:** [deepface/commons/weight_utils.py:41-43]()

### Compressed Weight Handling

The weight utilities support compressed downloads to reduce bandwidth:

| Compression Type | File Extension | Extraction Method |
|------------------|----------------|-------------------|
| ZIP | `.zip` | `zipfile.ZipFile` |
| BZ2 | `.bz2` | `bz2.BZ2File` |

```python
ALLOWED_COMPRESS_TYPES = ["zip", "bz2"]
```

**Sources:** [deepface/commons/weight_utils.py:26](), [deepface/commons/weight_utils.py:67-76]()

---

## Usage Patterns Across Modules

The `build_model` function is called consistently across all DeepFace modules that require model access.

### Verification Module

```python
# deepface/modules/verification.py:119-121
model: FacialRecognition = modeling.build_model(
    task="facial_recognition", model_name=model_name
)
```

### Detection Module

```python
# deepface/modules/detection.py:295-297
face_detector: Detector = modeling.build_model(
    task="face_detector", model_name=detector_backend
)
```

### Representation Module

```python
# deepface/modules/representation.py:104-106
model: FacialRecognition = modeling.build_model(
    task="facial_recognition", model_name=model_name
)
```

### Demography Module

```python
# deepface/modules/demography.py:192-194
emotion_model = modeling.build_model(
    task="facial_attribute", model_name="Emotion"
)
```

### Anti-Spoofing in Detection

```python
# deepface/modules/detection.py:248-249
antispoof_model = modeling.build_model(task="spoofing", model_name="Fasnet")
```

**Sources:** [deepface/modules/verification.py:119-121](), [deepface/modules/detection.py:295-297](), [deepface/modules/representation.py:104-106](), [deepface/modules/demography.py:192-194](), [deepface/modules/detection.py:248-249]()

---

## Model Lifecycle

### Initialization Sequence

```mermaid
flowchart TD
    Start["Application starts"]
    FirstCall["First call to build_model()"]
    CheckCache["Check cached_models"]
    InitGlobal["Initialize global cache dict"]
    LookupClass["Lookup model class from registry"]
    InstantiateClass["Call model class constructor"]
    WeightCheck["Model checks for weights"]
    DownloadWeights["download_weights_if_necessary()"]
    LoadWeights["load_model_weights()"]
    BuildModel["Build model architecture"]
    CacheInstance["Store instance in cache"]
    ReturnModel["Return model instance"]
    SubsequentCalls["Subsequent calls to build_model()"]
    ReturnCached["Return cached instance"]
    
    Start --> FirstCall
    FirstCall --> CheckCache
    CheckCache --> InitGlobal
    InitGlobal --> LookupClass
    LookupClass --> InstantiateClass
    InstantiateClass --> WeightCheck
    WeightCheck --> DownloadWeights
    DownloadWeights --> LoadWeights
    LoadWeights --> BuildModel
    BuildModel --> CacheInstance
    CacheInstance --> ReturnModel
    ReturnModel --> SubsequentCalls
    SubsequentCalls --> CheckCache
    CheckCache --> ReturnCached
```

**Sources:** [deepface/modules/modeling.py:98-131](), [deepface/commons/weight_utils.py:29-79](), [deepface/commons/weight_utils.py:81-101]()

### Memory Management

The singleton pattern ensures efficient memory usage:

| Scenario | Memory Behavior |
|----------|----------------|
| First model load | Full model loaded into memory, cached |
| Same model, second call | Return cached reference, no additional memory |
| Different model, same task | New model loaded, both cached |
| Multiple tasks | Each task maintains separate cache |

### Cache Persistence

The cache persists for the lifetime of the Python process:

- **Within same process:** Cache maintained across all function calls
- **New process:** Cache starts empty, models reload on first use
- **No explicit invalidation:** Models remain cached until process ends

**Sources:** [deepface/modules/modeling.py:114-131]()

---

## Error Handling

The modeling system provides clear error messages for invalid inputs:

### Task Validation

```python
if task not in AVAILABLE_MODELS.keys():
    raise UnimplementedError(f"unimplemented task - {task}")
```

**Possible task values:** `facial_recognition`, `face_detector`, `facial_attribute`, `spoofing`

### Model Name Validation

```python
model = AVAILABLE_MODELS[task].get(model_name)
if model is None:
    raise UnimplementedError(f"Invalid model_name passed - {task}/{model_name}")
```

### Weight Loading Errors

The weight utilities provide detailed error messages when downloads fail:

```python
raise ValueError(
    f"⛓️‍💥 An exception occurred while downloading {file_name} from {source_url}. "
    f"Consider downloading it manually to {target_file}."
)
```

**Sources:** [deepface/modules/modeling.py:118](), [deepface/modules/modeling.py:128](), [deepface/commons/weight_utils.py:61-64]()

---

## Type Safety

The modeling module uses type hints for improved code safety:

### TYPE_CHECKING Import Pattern

```python
if TYPE_CHECKING:
    from deepface.models.Demography import Demography
    from deepface.models.Detector import Detector
    from deepface.models.FacialRecognition import FacialRecognition
    
    cached_models: Dict[str, Dict[str, Any]] = {}
```

This pattern avoids circular imports while providing type information for static analysis tools.

### Return Type Annotation

The `build_model` function returns `Any` because it can return different model types:

```python
def build_model(task: str, model_name: str) -> Any:
```

Callers should cast the return value to the appropriate type:

```python
model: FacialRecognition = modeling.build_model(
    task="facial_recognition", model_name=model_name
)
```

**Sources:** [deepface/modules/modeling.py:1-4](), [deepface/modules/modeling.py:35-41](), [deepface/modules/modeling.py:98]()

---

## Advanced Topics

### Bulk Weight Download

The weight utilities provide a function to download all model weights at once:

```python
def download_all_models_in_one_shot() -> None:
    """Download all model weights in one shot"""
```

This function downloads weights for all available models sequentially, useful for pre-provisioning deployment environments.

**Sources:** [deepface/commons/weight_utils.py:104-233]()

### Custom Model Integration

To add a new model to the system:

1. **Implement model class** with appropriate interface (`FacialRecognition`, `Detector`, `Demography`)
2. **Add to registry** in `AVAILABLE_MODELS` dictionary
3. **Define weight URL** in model class
4. **Use `weight_utils`** for automatic weight downloading

The singleton cache will automatically handle the new model once registered.

**Sources:** [deepface/modules/modeling.py:50-95]()

---

## Related Systems

- **Detection Module:** Uses `build_model("face_detector", backend)` - see [Face Detection](#3.1)
- **Representation Module:** Uses `build_model("facial_recognition", model)` - see [Face Representation](#3.3)
- **Verification Module:** Uses `build_model("facial_recognition", model)` - see [Face Verification](#4.1)
- **Demography Module:** Uses `build_model("facial_attribute", attribute)` - see [Facial Attribute Analysis](#4.3)

---

# Page: REST API

# REST API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/.env.example](deepface/api/.env.example)
- [deepface/api/src/app.py](deepface/api/src/app.py)
- [deepface/api/src/dependencies/container.py](deepface/api/src/dependencies/container.py)
- [deepface/api/src/modules/auth/__init__.py](deepface/api/src/modules/auth/__init__.py)
- [deepface/api/src/modules/auth/service.py](deepface/api/src/modules/auth/service.py)
- [deepface/api/src/modules/core/routes.py](deepface/api/src/modules/core/routes.py)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)
- [tests/unit/test_api.py](tests/unit/test_api.py)

</details>



The DeepFace REST API provides HTTP endpoints for web service integration of face recognition functionality. The API is implemented as a Flask application that wraps the core DeepFace library, providing endpoints for face verification, analysis, representation, and database operations.

This page provides an overview of the REST API system. For detailed information, see:
- **API Architecture** (page 7.1) - Application structure, authentication, and dependency injection
- **API Endpoints** (page 7.2) - Complete endpoint reference with parameters and examples
- **API Deployment** (page 7.3) - Docker and local deployment configurations

For the Python library interface, see page 2.1. For database integration, see page 5.

## System Overview

The REST API follows a layered architecture with clear separation of concerns between HTTP handling, business logic, and core functionality.

### Application Architecture

Application structure with Flask factory pattern, service layer, and dependency injection:

```mermaid
graph TB
    subgraph "Entry Point"
        CreateApp["create_app()"]
        LoadEnv["load_dotenv()"]
    end
    
    subgraph "Configuration Layer"
        Variables["Variables class"]
        Container["Container class"]
        Variables --> Container
    end
    
    subgraph "HTTP Layer"
        Blueprint["routes Blueprint"]
        Home["GET /"]
        Represent["POST /represent"]
        Verify["POST /verify"]
        Analyze["POST /analyze"]
        Register["POST /register"]
        Search["POST /search"]
        BuildIndex["POST /build/index"]
    end
    
    subgraph "Middleware"
        AuthService["AuthService"]
        ExtractImage["extract_image_from_request()"]
    end
    
    subgraph "Service Layer"
        ServiceModule["service module"]
        SvcRepresent["represent()"]
        SvcVerify["verify()"]
        SvcAnalyze["analyze()"]
        SvcRegister["register()"]
        SvcSearch["search()"]
        SvcBuildIndex["build_index()"]
    end
    
    subgraph "Core Library"
        DeepFace["DeepFace module"]
    end
    
    LoadEnv --> CreateApp
    CreateApp --> Variables
    CreateApp --> Container
    Container --> AuthService
    CreateApp --> Blueprint
    
    Blueprint --> Home
    Blueprint --> Represent
    Blueprint --> Verify
    Blueprint --> Analyze
    Blueprint --> Register
    Blueprint --> Search
    Blueprint --> BuildIndex
    
    Represent --> AuthService
    Verify --> AuthService
    Analyze --> AuthService
    Register --> AuthService
    Search --> AuthService
    BuildIndex --> AuthService
    
    Represent --> ExtractImage
    Verify --> ExtractImage
    Analyze --> ExtractImage
    Register --> ExtractImage
    Search --> ExtractImage
    
    Represent --> SvcRepresent
    Verify --> SvcVerify
    Analyze --> SvcAnalyze
    Register --> SvcRegister
    Search --> SvcSearch
    BuildIndex --> SvcBuildIndex
    
    SvcRepresent --> DeepFace
    SvcVerify --> DeepFace
    SvcAnalyze --> DeepFace
    SvcRegister --> DeepFace
    SvcSearch --> DeepFace
    SvcBuildIndex --> DeepFace
```

Sources: [deepface/api/src/app.py:1-53](), [deepface/api/src/modules/core/routes.py:1-305](), [deepface/api/src/modules/core/service.py:1-213](), [deepface/api/src/dependencies/container.py:1-11](), [deepface/api/src/dependencies/variables.py]()

### Endpoint Categories

The API provides six primary endpoints organized into three functional categories:

| Category | Endpoint | Purpose | Status Code |
|----------|----------|---------|-------------|
| **Face Processing** | `POST /represent` | Extract face embeddings | 200 / 400 |
| | `POST /verify` | Compare two faces | 200 / 400 |
| | `POST /analyze` | Analyze demographics | 200 / 400 |
| **Database Operations** | `POST /register` | Store face in database | 200 / 400 / 500 |
| | `POST /search` | Query face database | 200 / 400 / 500 |
| | `POST /build/index` | Build search index | 200 / 400 / 500 |

Sources: [deepface/api/src/modules/core/routes.py:76-305]()

## Authentication

The API supports optional bearer token authentication controlled via environment variables.

### Authentication Flow

```mermaid
graph TB
    Request["HTTP Request"] --> Headers["Extract Authorization Header"]
    Headers --> Enabled{"Auth enabled?"}
    
    Enabled -->|No| Allow["Continue to endpoint"]
    Enabled -->|Yes| ExtractToken["extract_token()"]
    
    ExtractToken --> ValidFormat{"Bearer format?"}
    ValidFormat -->|No| Reject401["Return 401"]
    ValidFormat -->|Yes| CheckToken["Compare with DEEPFACE_AUTH_TOKEN"]
    
    CheckToken --> Match{"Tokens match?"}
    Match -->|No| Reject401
    Match -->|Yes| Allow
    
    Allow --> RouteHandler["Process request"]
```

The `AuthService` class implements token validation:
- Checks if authentication is enabled (`DEEPFACE_AUTH_TOKEN` environment variable)
- Extracts bearer token from `Authorization` header
- Validates token against configured value
- Returns 401 status for invalid/missing tokens

Sources: [deepface/api/src/modules/auth/service.py:1-40](), [deepface/api/src/modules/core/routes.py:79-81](), [tests/unit/test_api.py:452-518]()

### Authentication Configuration

Authentication is configured via environment variables:

| Variable | Purpose | Example |
|----------|---------|---------|
| `DEEPFACE_AUTH_TOKEN` | Bearer token value | `"my_secret_token"` |

When set, all endpoints require the `Authorization: Bearer <token>` header. When unset, authentication is disabled.

Sources: [deepface/api/.env.example:8-9](), [tests/unit/test_api.py:453-459]()

## Endpoint Overview

The API provides six endpoints covering face processing and database operations. Detailed documentation for each endpoint is available on page 7.2.

### Face Processing Endpoints

These endpoints perform face analysis without database interaction:

| Endpoint | Function | Primary Use Case |
|----------|----------|------------------|
| `POST /represent` | Extract embeddings | Generate face vectors for storage |
| `POST /verify` | Compare two faces | 1:1 verification |
| `POST /analyze` | Analyze demographics | Age, gender, emotion, race detection |

Sources: [deepface/api/src/modules/core/routes.py:76-189](), [deepface/api/src/modules/core/service.py:18-102]()

### Database Endpoints

These endpoints require database configuration via `DEEPFACE_CONNECTION_DETAILS`:

| Endpoint | Function | Primary Use Case |
|----------|----------|------------------|
| `POST /register` | Store face embedding | Add face to database |
| `POST /search` | Query database | 1:N face recognition |
| `POST /build/index` | Create search index | Optimize search performance |

Database endpoints return 500 status if `DEEPFACE_CONNECTION_DETAILS` is not configured.

Sources: [deepface/api/src/modules/core/routes.py:191-305](), [deepface/api/src/modules/core/service.py:104-213](), [tests/unit/test_api.py:520-544]()

## Configuration

The API is configured through environment variables loaded from a `.env` file.

### Environment Variables

```mermaid
graph LR
    subgraph "Configuration Sources"
        EnvFile[".env file"]
        EnvVars["Environment Variables"]
    end
    
    subgraph "Variables Class"
        Auth["auth_token"]
        DbType["database_type"]
        ConnDetails["connection_details"]
        FaceRecModels["face_recognition_models"]
        FaceDetModels["face_detection_models"]
    end
    
    subgraph "Usage"
        AuthService["AuthService"]
        ModelLoading["Model preloading"]
        DbOps["Database operations"]
    end
    
    EnvFile --> LoadDotenv["load_dotenv()"]
    EnvVars --> LoadDotenv
    LoadDotenv --> Auth
    LoadDotenv --> DbType
    LoadDotenv --> ConnDetails
    LoadDotenv --> FaceRecModels
    LoadDotenv --> FaceDetModels
    
    Auth --> AuthService
    FaceRecModels --> ModelLoading
    FaceDetModels --> ModelLoading
    DbType --> DbOps
    ConnDetails --> DbOps
```

Sources: [deepface/api/src/app.py:4-7](), [deepface/api/src/dependencies/variables.py]()

### Configuration Reference

| Variable | Purpose | Example Value |
|----------|---------|---------------|
| `DEEPFACE_DATABASE_TYPE` | Database backend | `"postgres"`, `"mongo"`, `"weaviate"` |
| `DEEPFACE_CONNECTION_DETAILS` | Database connection string | `"postgresql://user:pass@host:5432/db"` |
| `DEEPFACE_FACE_RECOGNITION_MODELS` | Models to preload (comma-separated) | `"VGG-Face,Facenet"` |
| `DEEPFACE_FACE_DETECTION_MODELS` | Detectors to preload (comma-separated) | `"mtcnn"` |
| `DEEPFACE_AUTH_TOKEN` | Bearer token for authentication | `"your_secret_token"` |

Sources: [deepface/api/.env.example:1-9]()

### Model Preloading

The `load_models_on_startup()` function loads specified models during application initialization to reduce first-request latency:

```mermaid
graph TD
    CreateApp["create_app()"] --> LoadModels["load_models_on_startup()"]
    
    LoadModels --> FaceRecVar["face_recognition_models variable"]
    LoadModels --> FaceDetVar["face_detection_models variable"]
    
    FaceRecVar --> SplitRec["Split by comma"]
    FaceDetVar --> SplitDet["Split by comma"]
    
    SplitRec --> BuildRec["DeepFace.build_model(task='facial_recognition')"]
    SplitDet --> BuildDet["DeepFace.build_model(task='face_detector')"]
    
    BuildRec --> Cache["Model singleton cache"]
    BuildDet --> Cache
```

Sources: [deepface/api/src/app.py:41-53]()

## Input Format Support

The `extract_image_from_request()` helper function supports multiple image input formats:

### Image Extraction Flow

```mermaid
graph TD
    Extract["extract_image_from_request(img_key)"] --> CheckFiles{"request.files exists?"}
    
    CheckFiles -->|Yes| GetFile["request.files.get(img_key)"]
    GetFile --> ValidateFile{"file and filename?"}
    ValidateFile -->|No| Error["ValueError"]
    ValidateFile -->|Yes| LoadFile["image_utils.load_image_from_file_storage()"]
    LoadFile --> NumpyArray["Return np.ndarray"]
    
    CheckFiles -->|No| CheckJson{"request.is_json?"}
    CheckJson -->|Yes| GetJsonStr["Extract string from JSON"]
    CheckJson -->|No| GetFormStr["Extract string from form data"]
    
    GetJsonStr --> ReturnStr["Return string (path/URL/base64)"]
    GetFormStr --> ReturnStr
```

Sources: [deepface/api/src/modules/core/routes.py:29-74]()

### Supported Formats

| Input Type | Content-Type | Processing | Example |
|------------|--------------|------------|---------|
| File path | `application/json` | String passed to DeepFace | `{"img": "/path/image.jpg"}` |
| Image URL | `application/json` | String passed to DeepFace | `{"img": "https://example.com/img.jpg"}` |
| Base64 encoded | `application/json` | String passed to DeepFace | `{"img": "data:image/jpeg;base64,..."}` |
| File upload | `multipart/form-data` | Converted to numpy array | File field in form data |

Sources: [tests/unit/test_api.py:114-160](), [tests/unit/test_api.py:183-247](), [tests/unit/test_api.py:379-450]()

## Error Handling

The service layer wraps DeepFace operations with try-except blocks and returns structured error responses.

### Error Flow

```mermaid
graph TD
    Route["Route handler"] --> Service["Service function"]
    
    Service --> Try["try: DeepFace operation"]
    Try --> Success{"Success?"}
    
    Success -->|Yes| Return200["return (result, 200)"]
    Success -->|No| Catch["except Exception"]
    
    Catch --> FormatTrace["traceback.format_exc()"]
    FormatTrace --> LogError["logger.error()"]
    LogError --> Return400["return ({'error': message}, 400)"]
```

Sources: [deepface/api/src/modules/core/service.py:18-44](), [deepface/api/src/modules/core/service.py:47-73]()

### HTTP Status Codes

| Status | Meaning | Common Causes |
|--------|---------|---------------|
| 200 | Success | Valid request processed successfully |
| 400 | Bad Request | Invalid image data, processing error |
| 401 | Unauthorized | Missing/invalid authentication token |
| 500 | Server Error | Missing database configuration |

### Error Response Format

All error responses follow this structure:

```json
{
  "error": "Exception while [operation]: [error message] - [traceback]"
}
```

Sources: [deepface/api/src/modules/core/service.py:40-44](), [tests/unit/test_api.py:249-291]()

### Database Configuration Errors

Database endpoints return 500 status when `DEEPFACE_CONNECTION_DETAILS` is not set:

```json
{
  "error": "Database connection details must be provided in `DEEPFACE_CONNECTION_DETAILS` environment variables"
}
```

Sources: [deepface/api/src/modules/core/routes.py:199-203](), [tests/unit/test_api.py:520-544]()

## Configuration and Deployment

### Docker Configuration

The API is containerized with specific configuration for production deployment:

```mermaid
graph TB
    subgraph "Container Setup"
        BASE["python:3.8.12"]
        BASE --> DEPS["System Dependencies"]
        DEPS --> PY_DEPS["Python Requirements"]
        PY_DEPS --> APP_FILES["Application Files"]
    end
    
    subgraph "Runtime Configuration"
        APP_FILES --> WORKDIR["/app/deepface/api/src"]
        WORKDIR --> PORT["EXPOSE 5000"]
        PORT --> ENTRYPOINT["entrypoint.sh"]
    end
    
    subgraph "Process Management"
        ENTRYPOINT --> GUNICORN["gunicorn --workers=1 --timeout=7200"]
        GUNICORN --> BIND["--bind=0.0.0.0:5000"]
        BIND --> WSGI["app:create_app()"]
    end
```

Sources: [Dockerfile:1-67](), [entrypoint.sh:5]()

### Key Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| Workers | 1 | Single worker process for model consistency |
| Timeout | 7200s | Long timeout for heavy processing |
| Port | 5000 | Standard API port |
| Log Level | debug | Detailed logging for troubleshooting |

Sources: [entrypoint.sh:5](), [Dockerfile:65]()

---

# Page: API Architecture

# API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/.env.example](deepface/api/.env.example)
- [deepface/api/src/app.py](deepface/api/src/app.py)
- [deepface/api/src/dependencies/container.py](deepface/api/src/dependencies/container.py)
- [deepface/api/src/dependencies/variables.py](deepface/api/src/dependencies/variables.py)
- [deepface/api/src/modules/auth/__init__.py](deepface/api/src/modules/auth/__init__.py)
- [deepface/api/src/modules/auth/service.py](deepface/api/src/modules/auth/service.py)
- [deepface/api/src/modules/core/routes.py](deepface/api/src/modules/core/routes.py)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [deepface/modules/database/inventory.py](deepface/modules/database/inventory.py)
- [deepface/modules/database/pinecone.py](deepface/modules/database/pinecone.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)
- [tests/unit/test_api.py](tests/unit/test_api.py)

</details>



## Purpose and Scope

This document describes the architectural design of the DeepFace REST API, including the Flask application structure, dependency injection pattern, authentication mechanism, configuration management, and service layer organization. This page focuses on the structural components and patterns that underpin the API.

For details about individual API endpoints and their parameters, see [API Endpoints](#7.2). For deployment strategies, Docker configuration, and production setup, see [API Deployment](#7.3).

---

## Overview

The DeepFace REST API is built using Flask and follows a layered architecture with clear separation of concerns:

| Layer | Purpose | Key Components |
|-------|---------|----------------|
| **Application** | Bootstrap and configuration | `create_app()`, model pre-loading |
| **Routes** | HTTP endpoint definitions | Blueprint, route handlers |
| **Authentication** | Request validation | `AuthService`, bearer token validation |
| **Service** | Business logic wrapper | Service functions wrapping `DeepFace` module |
| **Configuration** | Environment-based settings | `Variables`, environment variables |
| **Dependency Injection** | Component wiring | `Container` class |

The architecture emphasizes testability, configurability, and maintainability through dependency injection and service layer abstraction.

Sources: [deepface/api/src/app.py:1-53](), [deepface/api/src/modules/core/routes.py:1-305]()

---

## Application Structure

### Flask Application Organization

The API codebase is organized under `deepface/api/src/` with the following structure:

```
deepface/api/src/
├── app.py                      # Flask application factory
├── modules/
│   ├── core/
│   │   ├── routes.py          # API route definitions
│   │   └── service.py         # Service layer functions
│   └── auth/
│       └── service.py         # Authentication service
└── dependencies/
    ├── variables.py           # Configuration management
    └── container.py           # Dependency injection
```

The `create_app()` factory function in [deepface/api/src/app.py:22-38]() initializes the Flask application with the following steps:

1. **CORS Configuration**: Enables cross-origin requests via `flask_cors.CORS`
2. **Environment Loading**: Loads `.env` file using `python-dotenv`
3. **Dependency Construction**: Instantiates `Variables` and `Container`
4. **Blueprint Injection**: Attaches dependencies to the blueprint
5. **Model Pre-loading**: Optionally loads models on startup
6. **Blueprint Registration**: Registers the routes blueprint

Sources: [deepface/api/src/app.py:22-53]()

### Application Bootstrap Diagram

```mermaid
graph TB
    subgraph "Application Initialization"
        LoadEnv["load_dotenv()<br/>Load .env file"]
        CreateApp["create_app()<br/>Factory function"]
        InitFlask["Flask(__name__)<br/>Create Flask instance"]
        EnableCORS["CORS(app)<br/>Enable cross-origin"]
        
        LoadEnv --> CreateApp
        CreateApp --> InitFlask
        InitFlask --> EnableCORS
    end
    
    subgraph "Dependency Construction"
        CreateVars["Variables()<br/>Load config from env"]
        CreateContainer["Container(variables)<br/>Wire dependencies"]
        InjectBlueprint["blueprint.variables = variables<br/>blueprint.container = container"]
        
        EnableCORS --> CreateVars
        CreateVars --> CreateContainer
        CreateContainer --> InjectBlueprint
    end
    
    subgraph "Initialization"
        LoadModels["load_models_on_startup()<br/>Pre-load face models"]
        RegisterBP["app.register_blueprint(blueprint)<br/>Register routes"]
        
        InjectBlueprint --> LoadModels
        LoadModels --> RegisterBP
    end
    
    RegisterBP --> ReturnApp["Return Flask app"]
    
    style CreateApp fill:#f9f9f9
    style CreateVars fill:#f9f9f9
    style LoadModels fill:#f9f9f9
```

Sources: [deepface/api/src/app.py:22-53]()

---

## Configuration Management

### Variables Class

The `Variables` class [deepface/api/src/dependencies/variables.py:9-23]() centralizes all configuration management by reading environment variables:

| Attribute | Environment Variable | Default | Purpose |
|-----------|---------------------|---------|---------|
| `database_type` | `DEEPFACE_DATABASE_TYPE` | `"postgres"` | Database backend selection |
| `conection_details` | `DEEPFACE_CONNECTION_DETAILS` or database-specific | `None` | Connection string/URI |
| `face_recognition_models` | `DEEPFACE_FACE_RECOGNITION_MODELS` | `None` | Comma-separated models to pre-load |
| `face_detection_models` | `DEEPFACE_FACE_DETECTION_MODELS` | `None` | Comma-separated detectors to pre-load |
| `auth_token` | `DEEPFACE_AUTH_TOKEN` | `None` | Bearer token for authentication |

The class validates the `database_type` against the `database_inventory` [deepface/api/src/dependencies/variables.py:13-14]() and falls back to database-specific environment variables if `DEEPFACE_CONNECTION_DETAILS` is not set [deepface/api/src/dependencies/variables.py:16-18]().

Sources: [deepface/api/src/dependencies/variables.py:9-23](), [deepface/modules/database/inventory.py:20-51]()

### Environment Variables Reference

The `.env.example` file [deepface/api/.env.example:1-9]() provides a template for configuration:

```env
DEEPFACE_DATABASE_TYPE=postgres
DEEPFACE_CONNECTION_DETAILS=postgresql://user:pass@host:port/db

DEEPFACE_FACE_RECOGNITION_MODELS=VGG-Face,Facenet
DEEPFACE_FACE_DETECTION_MODELS=mtcnn

DEEPFACE_AUTH_TOKEN=your-secret-token
```

For database-specific connection strings, the following environment variables are supported based on `database_type`:

| Database Type | Environment Variable | Example |
|---------------|---------------------|---------|
| `postgres` | `DEEPFACE_POSTGRES_URI` | `postgresql://user:pass@localhost:5432/deepface` |
| `mongo` | `DEEPFACE_MONGO_URI` | `mongodb://user:pass@localhost:27017/deepface` |
| `weaviate` | `DEEPFACE_WEAVIATE_URI` | `http://localhost:8080` |
| `neo4j` | `DEEPFACE_NEO4J_URI` | `bolt://localhost:7687` |
| `pgvector` | `DEEPFACE_POSTGRES_URI` | `postgresql://user:pass@localhost:5432/deepface` |
| `pinecone` | `DEEPFACE_PINECONE_API_KEY` | `your-api-key` |

Sources: [deepface/api/.env.example:1-9](), [deepface/modules/database/inventory.py:20-51]()

### Configuration Loading Flow

```mermaid
graph LR
    EnvFile[".env file<br/>in api/ directory"]
    LoadDotenv["load_dotenv()<br/>Load into os.environ"]
    Variables["Variables.__init__()<br/>Read from os.environ"]
    
    EnvFile --> LoadDotenv
    LoadDotenv --> Variables
    
    subgraph "Variables Attributes"
        DBType["database_type<br/>DEEPFACE_DATABASE_TYPE"]
        ConnDetails["conection_details<br/>DEEPFACE_CONNECTION_DETAILS"]
        RecogModels["face_recognition_models<br/>DEEPFACE_FACE_RECOGNITION_MODELS"]
        DetectModels["face_detection_models<br/>DEEPFACE_FACE_DETECTION_MODELS"]
        AuthToken["auth_token<br/>DEEPFACE_AUTH_TOKEN"]
    end
    
    Variables --> DBType
    Variables --> ConnDetails
    Variables --> RecogModels
    Variables --> DetectModels
    Variables --> AuthToken
    
    style LoadDotenv fill:#f9f9f9
    style Variables fill:#f9f9f9
```

Sources: [deepface/api/src/app.py:4-7](), [deepface/api/src/dependencies/variables.py:9-23]()

---

## Dependency Injection

### Container Pattern

The `Container` class [deepface/api/src/dependencies/container.py:7-10]() implements a simple dependency injection pattern. It receives the `Variables` instance and constructs service dependencies:

```python
class Container:
    def __init__(self, variables: Variables) -> None:
        self.auth_service = AuthService(auth_token=variables.auth_token)
```

Currently, the container constructs:
- **`auth_service`**: `AuthService` instance with the configured authentication token

This pattern allows for:
- **Centralized dependency construction**: All service instances created in one place
- **Easy testing**: Mock dependencies can be injected
- **Future extensibility**: Additional services can be added to the container

Sources: [deepface/api/src/dependencies/container.py:7-10]()

### Blueprint Injection

Dependencies are injected into the Flask blueprint using dynamic attribute assignment [deepface/api/src/app.py:29-31]():

```python
blueprint.variables = variables
blueprint.container = container
```

Route handlers then access these dependencies [deepface/api/src/modules/core/routes.py:79-80]():

```python
container: Container = blueprint.container
variables: Variables = blueprint.variables
```

This approach provides route handlers with access to configuration and services without global state or import-time coupling.

Sources: [deepface/api/src/app.py:29-31](), [deepface/api/src/modules/core/routes.py:79-80]()

---

## Authentication

### AuthService

The `AuthService` class [deepface/api/src/modules/auth/service.py:11-39]() implements bearer token authentication:

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `__init__(auth_token)` | Initialize with optional token; sets `is_auth_enabled` flag | `None` |
| `extract_token(auth_header)` | Extract token from "Bearer <token>" header | `Optional[str]` |
| `validate(headers)` | Validate request headers; returns `True` if auth disabled or token valid | `bool` |

**Authentication Logic**:

1. If `auth_token` is `None` or empty, authentication is **disabled** [deepface/api/src/modules/auth/service.py:14]()
2. If authentication is disabled, all requests pass validation [deepface/api/src/modules/auth/service.py:26-27]()
3. If enabled, the `Authorization` header must be present with format `"Bearer <token>"` [deepface/api/src/modules/auth/service.py:16-22]()
4. The extracted token must match the configured `auth_token` [deepface/api/src/modules/auth/service.py:34-36]()

Sources: [deepface/api/src/modules/auth/service.py:11-39]()

### Authentication Flow

```mermaid
graph TB
    Request["HTTP Request<br/>with Authorization header"]
    RouteHandler["Route Handler<br/>@blueprint.route()"]
    GetContainer["container = blueprint.container"]
    ValidateCall["container.auth_service.validate(request.headers)"]
    
    Request --> RouteHandler
    RouteHandler --> GetContainer
    GetContainer --> ValidateCall
    
    ValidateCall --> CheckEnabled{"is_auth_enabled?"}
    
    CheckEnabled -->|False| AllowRequest["Return True<br/>Skip validation"]
    CheckEnabled -->|True| ExtractToken["extract_token()<br/>Parse Authorization header"]
    
    ExtractToken --> TokenPresent{"Token extracted?"}
    TokenPresent -->|No| Reject401["Return False<br/>401 Unauthorized"]
    TokenPresent -->|Yes| CompareToken{"Token matches<br/>auth_token?"}
    
    CompareToken -->|No| Reject401
    CompareToken -->|Yes| AllowRequest
    
    AllowRequest --> ExecuteRoute["Execute route logic"]
    Reject401 --> Return401["Return 401 response<br/>'Invalid or missing authentication token'"]
    
    style ValidateCall fill:#f9f9f9
    style AllowRequest fill:#e8f5e9
    style Reject401 fill:#ffebee
```

Sources: [deepface/api/src/modules/auth/service.py:24-39](), [deepface/api/src/modules/core/routes.py:80-81]()

### Authentication in Routes

All protected endpoints follow this pattern [deepface/api/src/modules/core/routes.py:112-114]():

```python
container: Container = blueprint.container
if not container.auth_service.validate(request.headers):
    return {"message": "Invalid or missing authentication token"}, 401
```

The following endpoints require authentication:
- `/represent`
- `/verify`
- `/analyze`
- `/register`
- `/search`
- `/build/index`

The home endpoint `/` is **not** protected [deepface/api/src/modules/core/routes.py:24-26]().

Sources: [deepface/api/src/modules/core/routes.py:76-305]()

---

## Service Layer

### Purpose and Design

The service layer [deepface/api/src/modules/core/service.py:1-213]() acts as an intermediary between HTTP routes and the core `DeepFace` module. Each service function:

1. **Wraps** a corresponding `DeepFace` function
2. **Handles exceptions** gracefully, returning error responses
3. **Logs errors** with stack traces
4. **Returns tuples** of `(response_dict, status_code)` for Flask

This pattern provides:
- **Consistent error handling**: All exceptions caught and formatted uniformly
- **Separation of concerns**: Routes handle HTTP, service handles logic
- **Easier testing**: Service functions can be mocked in route tests

Sources: [deepface/api/src/modules/core/service.py:1-213]()

### Service Function Mapping

| Service Function | DeepFace Function | Purpose |
|------------------|-------------------|---------|
| `represent()` | `DeepFace.represent()` | Extract face embeddings |
| `verify()` | `DeepFace.verify()` | Compare two faces |
| `analyze()` | `DeepFace.analyze()` | Predict demographics |
| `register()` | `DeepFace.register()` | Store embedding in database |
| `search()` | `DeepFace.search()` | Query database for matches |
| `build_index()` | `DeepFace.build_index()` | Build ANN search index |

Each function signature matches its corresponding route parameters, and all return `Tuple[Dict[str, Any], int]`.

Sources: [deepface/api/src/modules/core/service.py:18-213]()

### Error Handling Pattern

All service functions follow this exception handling pattern [deepface/api/src/modules/core/service.py:40-44]():

```python
try:
    result = DeepFace.represent(...)
    return result, 200
except Exception as err:
    tb_str = traceback.format_exc()
    logger.error(str(err))
    logger.error(tb_str)
    return {"error": f"Exception while representing: {str(err)} - {tb_str}"}, 400
```

This ensures that:
- All exceptions are caught, preventing 500 errors
- Full stack traces are logged for debugging
- Clients receive structured error responses with 400 status
- Error messages include both the exception message and stack trace

Sources: [deepface/api/src/modules/core/service.py:40-44]()

---

## Blueprint Architecture

### Route Organization

The API uses Flask's blueprint pattern for organizing routes [deepface/api/src/modules/core/routes.py:18]():

```python
blueprint = Blueprint("routes", __name__)
```

All route handlers are defined as decorated functions on this blueprint. The blueprint is registered with the Flask app in `create_app()` [deepface/api/src/app.py:35]().

**Benefits of blueprint architecture**:
- **Modularity**: Routes can be organized in separate files
- **Dependency injection**: Blueprint attributes hold shared dependencies
- **Testing**: Blueprints can be tested independently
- **Namespace isolation**: Prevents naming conflicts

Sources: [deepface/api/src/modules/core/routes.py:18](), [deepface/api/src/app.py:35]()

### Image Extraction Utility

Routes use a shared utility function `extract_image_from_request()` [deepface/api/src/modules/core/routes.py:29-73]() to handle multiple image input formats:

| Input Format | Request Type | Processing |
|--------------|--------------|------------|
| **File upload** | `multipart/form-data` | `request.files.get(img_key)` → `image_utils.load_image_from_file_storage()` |
| **JSON string** | `application/json` | `request.get_json()[img_key]` → Return as string (path/URL/base64) |
| **Form field** | `application/x-www-form-urlencoded` | `request.form.to_dict()[img_key]` → Return as string |

This abstraction allows routes to accept images in any format without duplicate logic [deepface/api/src/modules/core/routes.py:88-89]():

```python
img = extract_image_from_request("img")
```

Sources: [deepface/api/src/modules/core/routes.py:29-73]()

---

## Request Processing Flow

### Complete Request Lifecycle

```mermaid
graph TB
    Client["HTTP Client<br/>POST /verify"]
    FlaskApp["Flask Application<br/>WSGI entry point"]
    Blueprint["Blueprint Route<br/>@blueprint.route('/verify')"]
    
    Client --> FlaskApp
    FlaskApp --> Blueprint
    
    subgraph "Route Handler"
        LoadDeps["Load dependencies<br/>container = blueprint.container<br/>variables = blueprint.variables"]
        Auth["Authentication<br/>container.auth_service.validate()"]
        
        Blueprint --> LoadDeps
        LoadDeps --> Auth
        
        Auth --> AuthPass{"Validated?"}
        AuthPass -->|No| Return401["Return 401<br/>{'message': 'Invalid...'}"]
        AuthPass -->|Yes| ExtractImg["Extract images<br/>extract_image_from_request()"]
    end
    
    subgraph "Service Layer"
        ExtractImg --> CallService["Call service.verify()<br/>Wrap DeepFace.verify()"]
        CallService --> TryCatch{"Exception?"}
        
        TryCatch -->|Yes| LogError["Log error<br/>logger.error()"]
        TryCatch -->|No| Success["Return result<br/>200 status"]
        
        LogError --> Return400["Return 400<br/>{'error': '...'}"]
    end
    
    Success --> ResponseClient["HTTP Response<br/>JSON + status code"]
    Return401 --> ResponseClient
    Return400 --> ResponseClient
    
    ResponseClient --> Client
    
    style Auth fill:#f9f9f9
    style CallService fill:#f9f9f9
    style Success fill:#e8f5e9
    style Return401 fill:#ffebee
    style Return400 fill:#ffebee
```

Sources: [deepface/api/src/modules/core/routes.py:109-143](), [deepface/api/src/modules/core/service.py:47-73]()

### Request/Response Format Example

**Request** (JSON):
```json
POST /verify
Content-Type: application/json
Authorization: Bearer your-token

{
  "img1": "path/to/image1.jpg",
  "img2": "path/to/image2.jpg",
  "model_name": "Facenet",
  "detector_backend": "mtcnn"
}
```

**Response** (Success):
```json
200 OK
{
  "verified": true,
  "distance": 0.45,
  "threshold": 0.40,
  "model": "Facenet",
  "similarity_metric": "cosine",
  "detector_backend": "mtcnn",
  "facial_areas": {...}
}
```

**Response** (Authentication Failure):
```json
401 Unauthorized
{
  "message": "Invalid or missing authentication token"
}
```

**Response** (Processing Error):
```json
400 Bad Request
{
  "error": "Exception while verifying: No face detected - ..."
}
```

Sources: [tests/unit/test_api.py:49-68](), [deepface/api/src/modules/core/routes.py:130-143]()

---

## Model Pre-loading

### Startup Optimization

The `load_models_on_startup()` function [deepface/api/src/app.py:41-52]() reduces first-request latency by loading specified models during application initialization:

```python
def load_models_on_startup(variables: Variables) -> None:
    face_recognition_models = variables.face_recognition_models
    if face_recognition_models is not None:
        for model in face_recognition_models.split(","):
            DeepFace.build_model(task="facial_recognition", model_name=model.strip())
    
    face_detection_models = variables.face_detection_models
    if face_detection_models is not None:
        for model in face_detection_models.split(","):
            DeepFace.build_model(task="face_detector", model_name=model.strip())
```

**Configuration**:
```env
DEEPFACE_FACE_RECOGNITION_MODELS=VGG-Face,Facenet,ArcFace
DEEPFACE_FACE_DETECTION_MODELS=mtcnn,retinaface
```

**Behavior**:
- Models are parsed from comma-separated strings
- `DeepFace.build_model()` loads models into the singleton cache (see [Model Management](#6.4))
- If variables are not set, no pre-loading occurs
- Pre-loading happens **after** dependency injection but **before** registering the blueprint

Sources: [deepface/api/src/app.py:41-52](), [deepface/api/.env.example:5-6]()

### Pre-loading Flow

```mermaid
graph TB
    CreateApp["create_app() called"]
    LoadVars["Variables() instantiated<br/>Read env vars"]
    CallPreload["load_models_on_startup(variables)"]
    
    CreateApp --> LoadVars
    LoadVars --> CallPreload
    
    CallPreload --> CheckRecog{"face_recognition_models<br/>is set?"}
    CheckRecog -->|Yes| ParseRecog["Split by comma<br/>Strip whitespace"]
    CheckRecog -->|No| CheckDetect
    
    ParseRecog --> LoopRecog["For each model<br/>in list"]
    LoopRecog --> BuildRecog["DeepFace.build_model()<br/>task='facial_recognition'"]
    BuildRecog --> CacheRecog["Model cached<br/>in singleton"]
    
    CacheRecog --> CheckDetect{"face_detection_models<br/>is set?"}
    CheckDetect -->|Yes| ParseDetect["Split by comma<br/>Strip whitespace"]
    CheckDetect -->|No| RegisterBP
    
    ParseDetect --> LoopDetect["For each detector<br/>in list"]
    LoopDetect --> BuildDetect["DeepFace.build_model()<br/>task='face_detector'"]
    BuildDetect --> CacheDetect["Detector cached<br/>in singleton"]
    
    CacheDetect --> RegisterBP["Register blueprint<br/>API ready"]
    
    style CallPreload fill:#f9f9f9
    style BuildRecog fill:#f9f9f9
    style BuildDetect fill:#f9f9f9
```

Sources: [deepface/api/src/app.py:41-52]()

---

## Architectural Benefits

The DeepFace API architecture provides several key advantages:

| Aspect | Benefit | Implementation |
|--------|---------|----------------|
| **Testability** | Dependencies can be mocked; service layer isolated | Container injection, service functions |
| **Configurability** | Runtime behavior controlled via environment variables | `Variables` class, `.env` support |
| **Security** | Optional token-based authentication | `AuthService` with bearer tokens |
| **Error Handling** | Consistent error responses with logging | Service layer try/except pattern |
| **Performance** | Reduced first-request latency | Model pre-loading at startup |
| **Maintainability** | Clear separation of concerns | Routes → Service → DeepFace layers |
| **Extensibility** | Easy to add new endpoints or services | Blueprint pattern, container pattern |

Sources: [deepface/api/src/app.py:1-53](), [deepface/api/src/modules/core/routes.py:1-305](), [deepface/api/src/modules/core/service.py:1-213]()

---

# Page: API Endpoints

# API Endpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/.env.example](deepface/api/.env.example)
- [deepface/api/src/app.py](deepface/api/src/app.py)
- [deepface/api/src/dependencies/container.py](deepface/api/src/dependencies/container.py)
- [deepface/api/src/modules/auth/__init__.py](deepface/api/src/modules/auth/__init__.py)
- [deepface/api/src/modules/auth/service.py](deepface/api/src/modules/auth/service.py)
- [deepface/api/src/modules/core/routes.py](deepface/api/src/modules/core/routes.py)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)
- [tests/unit/test_api.py](tests/unit/test_api.py)

</details>



## Purpose and Scope

This document provides a comprehensive reference for all REST API endpoints exposed by the DeepFace Flask service. Each endpoint is documented with its HTTP method, path, parameters, request/response formats, and usage examples. For information about the overall API architecture, authentication, and dependency injection, see [API Architecture](#7.1). For deployment and configuration instructions, see [API Deployment](#7.3).

The REST API provides web service access to DeepFace functionality, enabling integration with applications written in any programming language that can make HTTP requests.

**Sources:** [deepface/api/src/modules/core/routes.py:1-305]()

---

## Endpoint Overview

The following diagram illustrates all available endpoints and their relationships to the core DeepFace functions and database operations:

```mermaid
graph TB
    Client["HTTP Client"]
    
    subgraph "Public Endpoints"
        Home["GET /<br/>home()"]
        Represent["POST /represent<br/>represent()"]
        Verify["POST /verify<br/>verify()"]
        Analyze["POST /analyze<br/>analyze()"]
    end
    
    subgraph "Database Endpoints"
        Register["POST /register<br/>register()"]
        Search["POST /search<br/>search()"]
        BuildIndex["POST /build/index<br/>build_index()"]
    end
    
    subgraph "Service Layer"
        ServiceRepresent["service.represent()"]
        ServiceVerify["service.verify()"]
        ServiceAnalyze["service.analyze()"]
        ServiceRegister["service.register()"]
        ServiceSearch["service.search()"]
        ServiceBuildIndex["service.build_index()"]
    end
    
    subgraph "Core DeepFace API"
        DFRepresent["DeepFace.represent()"]
        DFVerify["DeepFace.verify()"]
        DFAnalyze["DeepFace.analyze()"]
        DFRegister["DeepFace.register()"]
        DFSearch["DeepFace.search()"]
        DFBuildIndex["DeepFace.build_index()"]
    end
    
    subgraph "Authentication"
        AuthService["AuthService.validate()"]
        BearerToken["Bearer Token Header"]
    end
    
    Client --> Home
    Client --> Represent
    Client --> Verify
    Client --> Analyze
    Client --> Register
    Client --> Search
    Client --> BuildIndex
    
    Represent --> AuthService
    Verify --> AuthService
    Analyze --> AuthService
    Register --> AuthService
    Search --> AuthService
    BuildIndex --> AuthService
    
    BearerToken --> AuthService
    
    Represent --> ServiceRepresent
    Verify --> ServiceVerify
    Analyze --> ServiceAnalyze
    Register --> ServiceRegister
    Search --> ServiceSearch
    BuildIndex --> ServiceBuildIndex
    
    ServiceRepresent --> DFRepresent
    ServiceVerify --> DFVerify
    ServiceAnalyze --> DFAnalyze
    ServiceRegister --> DFRegister
    ServiceSearch --> DFSearch
    ServiceBuildIndex --> DFBuildIndex
```

**Sources:** [deepface/api/src/modules/core/routes.py:18-305](), [deepface/api/src/modules/core/service.py:1-213]()

---

## Common Patterns

### Authentication

All endpoints except `GET /` require authentication when `DEEPFACE_AUTH_TOKEN` environment variable is set. Authentication uses the Bearer token scheme via the `Authorization` header.

**Request Header:**
```
Authorization: Bearer <your-token-here>
```

**Authentication Flow:**
- Token extracted from `Authorization` header: [deepface/api/src/modules/auth/service.py:16-22]()
- Token validated against `DEEPFACE_AUTH_TOKEN`: [deepface/api/src/modules/auth/service.py:24-39]()
- Returns `401 Unauthorized` if token is invalid or missing: [deepface/api/src/modules/core/routes.py:80-81]()

**Sources:** [deepface/api/src/modules/core/routes.py:79-81](), [deepface/api/src/modules/auth/service.py:11-39](), [tests/unit/test_api.py:452-517]()

---

### Input Format Support

All endpoints that accept images support three input methods:

1. **JSON with base64-encoded image:**
   ```json
   {
     "img": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
   }
   ```

2. **JSON with image path or URL:**
   ```json
   {
     "img": "dataset/img1.jpg"
   }
   ```
   ```json
   {
     "img": "https://example.com/image.jpg"
   }
   ```

3. **Multipart form-data with file upload:**
   ```
   Content-Type: multipart/form-data
   
   img: [binary file data]
   ```

The `extract_image_from_request()` function handles all three formats transparently: [deepface/api/src/modules/core/routes.py:29-73]()

**Sources:** [deepface/api/src/modules/core/routes.py:29-73](), [tests/unit/test_api.py:113-159](), [tests/unit/test_api.py:292-311]()

---

### Error Handling

All endpoints return standardized error responses with appropriate HTTP status codes:

| Status Code | Meaning | Example Scenario |
|-------------|---------|------------------|
| `200` | Success | Request processed successfully |
| `400` | Bad Request | Invalid image data, missing parameters |
| `401` | Unauthorized | Missing or invalid authentication token |
| `500` | Internal Server Error | Database connection issues, system errors |

**Error Response Format:**
```json
{
  "error": "Exception while representing: <error message> - <traceback>",
  "exception": "<error details>"
}
```

**Sources:** [deepface/api/src/modules/core/service.py:40-44](), [tests/unit/test_api.py:248-290]()

---

## Endpoint Reference

### GET /

**Function:** `home()`  
**Purpose:** Returns API version information and welcomes message.

**Request:**
```
GET /
```

**Response (200 OK):**
```html
<h1>Welcome to DeepFace API v1.x.x!</h1>
```

**Implementation:** [deepface/api/src/modules/core/routes.py:24-26]()

**Sources:** [deepface/api/src/modules/core/routes.py:24-26]()

---

### POST /represent

**Function:** `represent()`  
**Purpose:** Extracts facial embeddings from an image. Returns embedding vectors for all detected faces.

```mermaid
graph LR
    Request["POST /represent"] --> ExtractImage["extract_image_from_request('img')"]
    ExtractImage --> ServiceCall["service.represent()"]
    ServiceCall --> DeepFace["DeepFace.represent()"]
    DeepFace --> Detection["Face Detection"]
    Detection --> Recognition["Face Recognition Model"]
    Recognition --> Response["Return embeddings + metadata"]
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `img` | string/file | Yes | - | Image input (base64, path, URL, or file) |
| `model_name` | string | No | `"VGG-Face"` | Face recognition model (see [Face Recognition Models](#6.2)) |
| `detector_backend` | string | No | `"opencv"` | Face detector (see [Face Detection Models](#6.1)) |
| `enforce_detection` | boolean | No | `true` | Raise error if no face detected |
| `align` | boolean | No | `true` | Align faces based on eye positions |
| `anti_spoofing` | boolean | No | `false` | Enable anti-spoofing detection |
| `max_faces` | integer | No | `null` | Maximum number of faces to process |

#### Request Example (JSON)

```json
{
  "img": "dataset/img1.jpg",
  "model_name": "Facenet",
  "detector_backend": "mtcnn",
  "enforce_detection": true,
  "align": true,
  "anti_spoofing": false,
  "max_faces": 5
}
```

#### Request Example (Multipart Form-Data)

```
POST /represent HTTP/1.1
Content-Type: multipart/form-data; boundary=----WebKitFormBoundary
Authorization: Bearer your-token-here

------WebKitFormBoundary
Content-Disposition: form-data; name="img"; filename="photo.jpg"
Content-Type: image/jpeg

[binary image data]
------WebKitFormBoundary
Content-Disposition: form-data; name="model_name"

Facenet
------WebKitFormBoundary--
```

#### Response (200 OK)

```json
{
  "results": [
    {
      "embedding": [0.123, -0.456, 0.789, ...],
      "facial_area": {
        "x": 123,
        "y": 456,
        "w": 200,
        "h": 200,
        "left_eye": [150, 480],
        "right_eye": [180, 480],
        "confidence": 0.99
      },
      "face_confidence": 0.99
    }
  ]
}
```

The `embedding` array length depends on the model:
- VGG-Face: 4096 dimensions
- Facenet: 128 dimensions
- Facenet512: 512 dimensions
- ArcFace: 512 dimensions

**Sources:** [deepface/api/src/modules/core/routes.py:76-106](), [deepface/api/src/modules/core/service.py:18-44](), [tests/unit/test_api.py:93-159]()

---

### POST /verify

**Function:** `verify()`  
**Purpose:** Performs 1:1 face verification by comparing two face images. Returns whether the faces belong to the same person.

```mermaid
graph LR
    Request["POST /verify"] --> Extract1["extract_image_from_request('img1')"]
    Request --> Extract2["extract_image_from_request('img2')"]
    Extract1 --> ServiceCall["service.verify()"]
    Extract2 --> ServiceCall
    ServiceCall --> DeepFace["DeepFace.verify()"]
    DeepFace --> Represent1["represent(img1)"]
    DeepFace --> Represent2["represent(img2)"]
    Represent1 --> Distance["Calculate Distance"]
    Represent2 --> Distance
    Distance --> Threshold["Compare to Threshold"]
    Threshold --> Response["Return verified + distance"]
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `img1` | string/file | Yes | - | First image input |
| `img2` | string/file | Yes | - | Second image input |
| `model_name` | string | No | `"VGG-Face"` | Face recognition model |
| `detector_backend` | string | No | `"opencv"` | Face detector |
| `distance_metric` | string | No | `"cosine"` | Distance metric (`"cosine"`, `"euclidean"`, `"euclidean_l2"`) |
| `enforce_detection` | boolean | No | `true` | Raise error if no face detected |
| `align` | boolean | No | `true` | Align faces |
| `anti_spoofing` | boolean | No | `false` | Enable anti-spoofing |

#### Request Example

```json
{
  "img1": "dataset/img1.jpg",
  "img2": "dataset/img2.jpg",
  "model_name": "Facenet",
  "detector_backend": "mtcnn",
  "distance_metric": "euclidean",
  "enforce_detection": true,
  "align": true
}
```

#### Response (200 OK)

```json
{
  "verified": true,
  "distance": 0.456,
  "threshold": 0.4,
  "model": "Facenet",
  "similarity_metric": "euclidean",
  "detector_backend": "mtcnn",
  "facial_areas": {
    "img1": {
      "x": 123,
      "y": 456,
      "w": 200,
      "h": 200,
      "left_eye": [150, 480],
      "right_eye": [180, 480],
      "confidence": 0.99
    },
    "img2": {
      "x": 234,
      "y": 567,
      "w": 210,
      "h": 210,
      "left_eye": [260, 590],
      "right_eye": [290, 590],
      "confidence": 0.98
    }
  },
  "time": 0.52
}
```

The `verified` field is `true` when `distance < threshold`. Each model-metric pair has a pre-calibrated threshold optimized for accuracy.

**Sources:** [deepface/api/src/modules/core/routes.py:109-143](), [deepface/api/src/modules/core/service.py:47-73](), [tests/unit/test_api.py:49-91]()

---

### POST /analyze

**Function:** `analyze()`  
**Purpose:** Analyzes facial attributes including age, gender, emotion, and race. Returns demographic predictions for all detected faces.

```mermaid
graph LR
    Request["POST /analyze"] --> ExtractImage["extract_image_from_request('img')"]
    ExtractImage --> ParseActions["Parse actions parameter"]
    ParseActions --> ServiceCall["service.analyze()"]
    ServiceCall --> DeepFace["DeepFace.analyze()"]
    DeepFace --> Detection["Face Detection"]
    Detection --> AgeModel["Age Model"]
    Detection --> GenderModel["Gender Model"]
    Detection --> EmotionModel["Emotion Model"]
    Detection --> RaceModel["Race Model"]
    AgeModel --> Response["Return demographics"]
    GenderModel --> Response
    EmotionModel --> Response
    RaceModel --> Response
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `img` | string/file | Yes | - | Image input |
| `actions` | array/string | No | `["age", "gender", "emotion", "race"]` | Attributes to analyze |
| `detector_backend` | string | No | `"opencv"` | Face detector |
| `enforce_detection` | boolean | No | `true` | Raise error if no face detected |
| `align` | boolean | No | `true` | Align faces |
| `anti_spoofing` | boolean | No | `false` | Enable anti-spoofing |

The `actions` parameter accepts:
- JSON array: `["age", "gender"]`
- String (for form-data): `"age,gender"` or `"[age, gender]"`

**Actions Parsing:** [deepface/api/src/modules/core/routes.py:162-175]()

#### Request Example

```json
{
  "img": "dataset/img1.jpg",
  "actions": ["age", "gender", "emotion", "race"],
  "detector_backend": "mtcnn",
  "enforce_detection": true,
  "align": true
}
```

#### Response (200 OK)

```json
{
  "results": [
    {
      "age": 28,
      "gender": {
        "Woman": 0.15,
        "Man": 0.85
      },
      "dominant_gender": "Man",
      "emotion": {
        "angry": 0.01,
        "disgust": 0.00,
        "fear": 0.02,
        "happy": 0.85,
        "sad": 0.03,
        "surprise": 0.05,
        "neutral": 0.04
      },
      "dominant_emotion": "happy",
      "race": {
        "asian": 0.05,
        "indian": 0.03,
        "black": 0.02,
        "white": 0.85,
        "middle eastern": 0.03,
        "latino hispanic": 0.02
      },
      "dominant_race": "white",
      "region": {
        "x": 123,
        "y": 456,
        "w": 200,
        "h": 200,
        "left_eye": [150, 480],
        "right_eye": [180, 480],
        "confidence": 0.99
      },
      "face_confidence": 0.99
    }
  ]
}
```

Each face in the image receives its own analysis result in the `results` array.

**Sources:** [deepface/api/src/modules/core/routes.py:146-188](), [deepface/api/src/modules/core/service.py:76-101](), [tests/unit/test_api.py:161-246]()

---

### POST /register

**Function:** `register()`  
**Purpose:** Registers a face embedding to a database for later search operations. Requires database connection details via environment variables.

```mermaid
graph TB
    Request["POST /register"] --> ValidateDB["Validate DEEPFACE_CONNECTION_DETAILS"]
    ValidateDB -->|Missing| Error500["Return 500 Error"]
    ValidateDB -->|Present| ExtractImage["extract_image_from_request('img')"]
    ExtractImage --> ServiceCall["service.register()"]
    ServiceCall --> DeepFace["DeepFace.register()"]
    DeepFace --> Detection["Face Detection"]
    Detection --> Recognition["Generate Embedding"]
    Recognition --> Database["Store in Database"]
    Database --> Response200["Return success message"]
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `img` | string/file | Yes | - | Image input |
| `img_name` | string | No | `null` | Identifier for the image |
| `model_name` | string | No | `"VGG-Face"` | Face recognition model |
| `detector_backend` | string | No | `"opencv"` | Face detector |
| `enforce_detection` | boolean | No | `true` | Raise error if no face detected |
| `align` | boolean | No | `true` | Align faces |
| `l2_normalize` | boolean | No | `false` | L2 normalize embeddings |
| `expand_percentage` | integer | No | `0` | Expand face region by percentage |
| `normalization` | string | No | `"base"` | Preprocessing normalization method |
| `anti_spoofing` | boolean | No | `false` | Enable anti-spoofing |

Database configuration is read from environment variables (see [API Deployment](#7.3)):
- `DEEPFACE_DATABASE_TYPE`: Database type (`postgres`, `mongo`, `weaviate`, etc.)
- `DEEPFACE_CONNECTION_DETAILS`: Connection string/details

**Environment Variable Validation:** [deepface/api/src/modules/core/routes.py:199-203]()

#### Request Example

```json
{
  "img": "dataset/person1.jpg",
  "img_name": "person_123",
  "model_name": "Facenet",
  "detector_backend": "retinaface",
  "l2_normalize": true,
  "normalization": "Facenet"
}
```

#### Response (200 OK)

```json
{
  "inserted": 1,
  "img_name": "person_123",
  "model_name": "Facenet",
  "detector_backend": "retinaface"
}
```

#### Error Response (500)

```json
{
  "error": "Database connection details must be provided in `DEEPFACE_CONNECTION_DETAILS` environment variables"
}
```

**Sources:** [deepface/api/src/modules/core/routes.py:191-234](), [deepface/api/src/modules/core/service.py:104-140](), [tests/unit/test_api.py:530-574]()

---

### POST /search

**Function:** `search()`  
**Purpose:** Searches for similar faces in the database. Returns ranked list of matches based on embedding similarity.

```mermaid
graph TB
    Request["POST /search"] --> ValidateDB["Validate DEEPFACE_CONNECTION_DETAILS"]
    ValidateDB -->|Missing| Error500["Return 500 Error"]
    ValidateDB -->|Present| ExtractImage["extract_image_from_request('img')"]
    ExtractImage --> ServiceCall["service.search()"]
    ServiceCall --> DeepFace["DeepFace.search()"]
    DeepFace --> Detection["Face Detection"]
    Detection --> Recognition["Generate Query Embedding"]
    Recognition --> SearchDB["Search Database"]
    SearchDB -->|exact| BruteForce["Brute Force Search"]
    SearchDB -->|ann| ANN["Approximate Nearest Neighbor"]
    BruteForce --> Rank["Rank by Distance"]
    ANN --> Rank
    Rank --> Response200["Return matches"]
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `img` | string/file | Yes | - | Query image input |
| `model_name` | string | No | `"VGG-Face"` | Face recognition model |
| `detector_backend` | string | No | `"opencv"` | Face detector |
| `distance_metric` | string | No | `"cosine"` | Distance metric for ranking |
| `enforce_detection` | boolean | No | `true` | Raise error if no face detected |
| `align` | boolean | No | `true` | Align faces |
| `l2_normalize` | boolean | No | `false` | L2 normalize embeddings |
| `expand_percentage` | integer | No | `0` | Expand face region by percentage |
| `normalization` | string | No | `"base"` | Preprocessing normalization |
| `anti_spoofing` | boolean | No | `false` | Enable anti-spoofing |
| `search_method` | string | No | `"exact"` | Search method (`"exact"` or `"ann"`) |
| `similarity_search` | boolean | No | `false` | Return similarity scores instead of distances |
| `k` | integer | No | `5` | Number of results to return |

The `search_method` parameter determines the search algorithm:
- `"exact"`: Brute force search (accurate but slower)
- `"ann"`: Approximate nearest neighbor search using faiss (faster but approximate)

**Search Method Selection:** [deepface/api/src/modules/core/routes.py:270]()

#### Request Example

```json
{
  "img": "dataset/query.jpg",
  "model_name": "Facenet",
  "detector_backend": "retinaface",
  "distance_metric": "cosine",
  "search_method": "ann",
  "k": 10,
  "l2_normalize": true
}
```

#### Response (200 OK)

```json
{
  "results": [
    [
      {
        "identity": "person_123",
        "distance": 0.234,
        "threshold": 0.4,
        "model": "Facenet",
        "detector_backend": "retinaface",
        "similarity_metric": "cosine"
      },
      {
        "identity": "person_456",
        "distance": 0.345,
        "threshold": 0.4,
        "model": "Facenet",
        "detector_backend": "retinaface",
        "similarity_metric": "cosine"
      }
    ]
  ]
}
```

The outer array contains one element per detected face in the query image. Each inner array contains the top-k matches sorted by distance (ascending).

**Sources:** [deepface/api/src/modules/core/routes.py:237-276](), [deepface/api/src/modules/core/service.py:143-187](), [tests/unit/test_api.py:540-584]()

---

### POST /build/index

**Function:** `build_index()`  
**Purpose:** Builds or rebuilds the search index for faster approximate nearest neighbor (ANN) queries. Required for databases using external faiss indexing (PostgreSQL, MongoDB).

```mermaid
graph TB
    Request["POST /build/index"] --> ValidateDB["Validate DEEPFACE_CONNECTION_DETAILS"]
    ValidateDB -->|Missing| Error500["Return 500 Error"]
    ValidateDB -->|Present| ServiceCall["service.build_index()"]
    ServiceCall --> DeepFace["DeepFace.build_index()"]
    DeepFace --> FetchEmbeddings["Fetch All Embeddings from DB"]
    FetchEmbeddings --> BuildFaiss["Build faiss HNSW Index"]
    BuildFaiss --> StoreIndex["Store Index in DB"]
    StoreIndex --> Response200["Return success message"]
```

#### Request Parameters

| Parameter | Type | Required | Default | Description |
|-----------|------|----------|---------|-------------|
| `model_name` | string | No | `"VGG-Face"` | Face recognition model used for embeddings |
| `detector_backend` | string | No | `"opencv"` | Face detector used |
| `align` | boolean | No | `true` | Whether faces were aligned |
| `l2_normalize` | boolean | No | `false` | Whether embeddings are L2 normalized |

**Note:** The index parameters must match those used during registration. If embeddings were stored with `l2_normalize=true`, the index must also be built with `l2_normalize=true`.

**Parameter Matching:** [deepface/api/src/modules/core/routes.py:297-304]()

#### Request Example

```json
{
  "model_name": "Facenet",
  "detector_backend": "retinaface",
  "align": true,
  "l2_normalize": true
}
```

#### Response (200 OK)

```json
{
  "message": "Index built successfully"
}
```

#### When to Use

Build index is required/recommended in these scenarios:

1. **Initial Setup:** After registering the first batch of faces
2. **Batch Updates:** After registering many new faces
3. **Model Changes:** After switching to a different face recognition model
4. **Performance Optimization:** Before running many search queries

For databases with native vector indexing (Weaviate, Neo4j, PGVector, Pinecone), this endpoint has minimal effect as indexing is handled automatically.

**Sources:** [deepface/api/src/modules/core/routes.py:279-304](), [deepface/api/src/modules/core/service.py:190-212](), [tests/unit/test_api.py:535-579]()

---

## Parameter Reference Table

The following table summarizes common parameters across multiple endpoints:

| Parameter | Endpoints | Type | Default | Values |
|-----------|-----------|------|---------|--------|
| `model_name` | All except `/` | string | `"VGG-Face"` | `"VGG-Face"`, `"Facenet"`, `"Facenet512"`, `"OpenFace"`, `"DeepFace"`, `"DeepID"`, `"Dlib"`, `"ArcFace"`, `"SFace"`, `"GhostFaceNet"`, `"Buffalo_L"` |
| `detector_backend` | All except `/` | string | `"opencv"` | `"opencv"`, `"mtcnn"`, `"retinaface"`, `"ssd"`, `"dlib"`, `"mediapipe"`, `"yolov8"`, `"yolov11"`, `"yolov12"`, `"yunet"`, `"centerface"`, `"skip"` |
| `distance_metric` | `/verify`, `/search` | string | `"cosine"` | `"cosine"`, `"euclidean"`, `"euclidean_l2"` |
| `enforce_detection` | All with images | boolean | `true` | `true`, `false` |
| `align` | All with images | boolean | `true` | `true`, `false` |
| `anti_spoofing` | All with images | boolean | `false` | `true`, `false` |
| `l2_normalize` | `/register`, `/search`, `/build/index` | boolean | `false` | `true`, `false` |
| `normalization` | `/register`, `/search` | string | `"base"` | `"base"`, `"raw"`, `"Facenet"`, `"Facenet2018"`, `"VGGFace"`, `"VGGFace2"`, `"ArcFace"` |
| `search_method` | `/search` | string | `"exact"` | `"exact"`, `"ann"` |

**Sources:** [deepface/api/src/modules/core/routes.py:76-304]()

---

## Request/Response Flow Diagram

The following diagram shows the complete request/response flow for all database-dependent endpoints:

```mermaid
sequenceDiagram
    participant Client
    participant Routes as routes.py
    participant Auth as AuthService
    participant Service as service.py
    participant DF as DeepFace
    participant DB as Database
    
    Client->>Routes: POST /register
    Routes->>Auth: validate(headers)
    
    alt Auth Enabled
        Auth-->>Routes: 401 if invalid
    end
    
    Routes->>Routes: Check DEEPFACE_CONNECTION_DETAILS
    
    alt Missing Connection Details
        Routes-->>Client: 500 Error
    end
    
    Routes->>Routes: extract_image_from_request("img")
    Routes->>Service: register(params)
    Service->>DF: DeepFace.register(params)
    DF->>DF: Detect face
    DF->>DF: Generate embedding
    DF->>DB: Store embedding
    DB-->>DF: Success
    DF-->>Service: Result
    Service-->>Routes: (result, 200)
    Routes-->>Client: JSON response
    
    Client->>Routes: POST /search
    Routes->>Auth: validate(headers)
    Routes->>Routes: Check DEEPFACE_CONNECTION_DETAILS
    Routes->>Routes: extract_image_from_request("img")
    Routes->>Service: search(params)
    Service->>DF: DeepFace.search(params)
    DF->>DF: Detect face
    DF->>DF: Generate query embedding
    DF->>DB: Query similar embeddings
    DB-->>DF: Matches
    DF->>DF: Rank by distance
    DF-->>Service: Results
    Service-->>Routes: (results, 200)
    Routes-->>Client: JSON response
```

**Sources:** [deepface/api/src/modules/core/routes.py:191-304](), [deepface/api/src/modules/core/service.py:1-213]()

---

## Testing and Examples

The REST API includes comprehensive test coverage demonstrating usage patterns:

### Unit Tests

- **Token validation tests:** [tests/unit/test_api.py:452-517]()
- **Connection string validation:** [tests/unit/test_api.py:520-584]()
- **Input format tests:** [tests/unit/test_api.py:182-246]()
- **Multipart form-data tests:** [tests/unit/test_api.py:292-359]()
- **Error handling tests:** [tests/unit/test_api.py:248-290]()

### Example Test Code

```python
# Verify endpoint with JSON
data = {
    "img1": "dataset/img1.jpg",
    "img2": "dataset/img2.jpg",
    "model_name": "Facenet",
    "detector_backend": "mtcnn"
}
response = client.post("/verify", json=data)
assert response.status_code == 200
result = response.json()
assert result["verified"] is True
```

```python
# Represent endpoint with multipart form-data
with open("image.jpg", "rb") as img_file:
    response = client.post(
        "/represent",
        content_type="multipart/form-data",
        data={
            "img": (img_file, "image.jpg"),
            "model_name": "Facenet",
            "detector_backend": "mtcnn"
        }
    )
    assert response.status_code == 200
```

**Sources:** [tests/unit/test_api.py:1-666]()

---

## Environment Configuration

The following environment variables affect API endpoint behavior:

| Variable | Purpose | Default | Example |
|----------|---------|---------|---------|
| `DEEPFACE_AUTH_TOKEN` | Bearer token for authentication | None (disabled) | `"your-secret-token-here"` |
| `DEEPFACE_DATABASE_TYPE` | Database type for `/register`, `/search`, `/build/index` | Required | `"postgres"`, `"mongo"`, `"weaviate"` |
| `DEEPFACE_CONNECTION_DETAILS` | Database connection string | Required | Connection URL or JSON |
| `DEEPFACE_FACE_RECOGNITION_MODELS` | Models to preload on startup | None | `"VGG-Face,Facenet"` |
| `DEEPFACE_FACE_DETECTION_MODELS` | Detectors to preload on startup | None | `"mtcnn,retinaface"` |

**Configuration Loading:** [deepface/api/src/app.py:1-53]()

Example `.env` file:
```bash
DEEPFACE_DATABASE_TYPE=postgres
DEEPFACE_CONNECTION_DETAILS=postgresql://user:pass@localhost:5432/deepface
DEEPFACE_FACE_RECOGNITION_MODELS=VGG-Face,Facenet
DEEPFACE_FACE_DETECTION_MODELS=mtcnn
DEEPFACE_AUTH_TOKEN=your-secret-token
```

**Sources:** [deepface/api/.env.example:1-9](), [deepface/api/src/dependencies/variables.py]()

---

# Page: API Deployment

# API Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/src/dependencies/variables.py](deepface/api/src/dependencies/variables.py)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [deepface/modules/database/inventory.py](deepface/modules/database/inventory.py)
- [deepface/modules/database/pinecone.py](deepface/modules/database/pinecone.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)

</details>



This document provides a comprehensive guide for deploying the DeepFace REST API in production environments. It covers Docker containerization, WSGI server configuration with Gunicorn, environment variable management, and authentication setup. For information about the API architecture and endpoints themselves, see [API Architecture](#7.1) and [API Endpoints](#7.2).

## Overview

DeepFace provides multiple deployment strategies for the REST API service:

| Deployment Method | Use Case | Configuration File |
|------------------|----------|-------------------|
| Docker Container | Production deployment, isolation, scalability | [Dockerfile:1-68]() |
| Local Gunicorn | Development, testing, local deployments | [scripts/service.sh:1-8]() |
| Flask Dev Server | Development only (not recommended for production) | N/A |

The production-ready deployment uses Docker with Gunicorn as the WSGI server, providing process management, timeout handling, and production-grade performance.

## Docker Deployment Architecture

The Docker deployment architecture consists of several interconnected components that work together to provide a containerized REST API service.

```mermaid
graph TB
    subgraph "Docker Container"
        EntryPoint["entrypoint.sh<br/>Container Entry Script"]
        Gunicorn["Gunicorn WSGI Server<br/>--workers=1<br/>--timeout=7200"]
        FlaskApp["Flask Application<br/>app:create_app()"]
        DeepFaceCore["DeepFace Core<br/>deepface/"]
        Weights["Model Weights<br/>/.deepface/weights/"]
    end
    
    subgraph "Configuration"
        EnvFile[".env File<br/>Environment Variables"]
        EnvVars["Variables Class<br/>Config Management"]
    end
    
    subgraph "External Resources"
        Client["HTTP Client"]
        Database["Database<br/>Postgres/Mongo/etc"]
        ModelSource["Model Weight Sources<br/>GitHub/Google Drive"]
    end
    
    Client -->|"HTTP :5000"| Gunicorn
    EntryPoint --> Gunicorn
    Gunicorn --> FlaskApp
    FlaskApp --> DeepFaceCore
    DeepFaceCore --> Weights
    DeepFaceCore --> Database
    
    EnvFile -.->|"Mounted at runtime"| EnvVars
    EnvVars -.->|"Read by"| FlaskApp
    
    ModelSource -.->|"Download on first use"| Weights
    
    BuildProcess["docker build<br/>Image Creation"] --> EntryPoint
    RunProcess["docker run<br/>--env-file .env<br/>-p 5005:5000"] --> Client
```

**Diagram: Docker Deployment Component Flow**

Sources: [Dockerfile:1-68](), [entrypoint.sh:1-6](), [scripts/dockerize.sh:1-46]()

## Dockerfile Structure

The Dockerfile builds a production-ready image with all necessary dependencies and configurations.

### Base Image and Directory Setup

The container uses Python 3.8.12 as the base image and establishes the application directory structure:

```mermaid
graph LR
    BaseImage["python:3.8.12<br/>Base Image"]
    AppDir["/app<br/>Application Root"]
    DeepFaceDir["/app/deepface<br/>DeepFace Module"]
    WorkDir["/app/deepface/api/src<br/>Working Directory"]
    
    BaseImage --> AppDir
    AppDir --> DeepFaceDir
    DeepFaceDir --> WorkDir
```

**Diagram: Container Directory Structure**

Sources: [Dockerfile:1-14]()

The directory creation includes proper permissions for OpenShift compatibility ([Dockerfile:7]()):
```bash
RUN mkdir -p /app && chown -R 1001:0 /app
```

### System Dependencies

System-level packages are installed to support image processing and HDF5 model formats:

| Package | Purpose |
|---------|---------|
| `ffmpeg` | Video processing for streaming capabilities |
| `libsm6`, `libxext6` | X11 libraries for OpenCV |
| `libhdf5-dev` | HDF5 support for Keras model formats |

Sources: [Dockerfile:18-24]()

### Python Dependencies Installation

The build process installs DeepFace from source with pinned dependencies:

```mermaid
graph TD
    RequirementsLocal["requirements_local.txt<br/>Pinned Dependencies"]
    SetupPy["setup.py<br/>Package Metadata"]
    DeepFaceSource["DeepFace Source Code<br/>/app/deepface"]
    
    RequirementsLocal -->|"pip install -r"| PipInstall1["Install Dependencies"]
    SetupPy -->|"pip install -e ."| PipInstall2["Install DeepFace<br/>--no-deps"]
    DeepFaceSource --> PipInstall2
    
    PipInstall1 --> Container["Container with<br/>DeepFace Installed"]
    PipInstall2 --> Container
```

**Diagram: Dependency Installation Flow**

Sources: [Dockerfile:27-50]()

The installation uses `requirements_local.txt` ([Dockerfile:48]()) instead of `requirements.txt` to ensure reproducible builds with tested dependency versions. The `--no-deps` flag ([Dockerfile:50]()) prevents pip from installing additional dependencies that might conflict with the pinned versions.

### Optional Dependencies

The Dockerfile includes commented sections for optional features:

```bash
# GPU Support
# RUN pip install tensorflow-gpu

# Face Anti-Spoofing
# RUN pip install torch==2.1.2

# Dlib Support
# RUN pip install cmake==3.24.1.1
# RUN pip install dlib==19.20.0
```

Sources: [Dockerfile:38-56]()

Uncomment these lines based on your deployment requirements. Note that GPU support requires NVIDIA Docker runtime and appropriate base images.

### Container Execution

The container exposes port 5000 and uses an entrypoint script for flexible startup configuration:

```bash
WORKDIR /app/deepface/api/src
EXPOSE 5000
ENTRYPOINT [ "sh", "entrypoint.sh" ]
```

Sources: [Dockerfile:64-67]()

## Entrypoint Script

The entrypoint script launches the Gunicorn WSGI server with production-optimized settings:

```bash
gunicorn --workers=1 \
         --timeout=7200 \
         --bind=0.0.0.0:5000 \
         --log-level=debug \
         --access-logformat='%(h)s - - [%(t)s] "%(r)s" %(s)s %(b)s %(L)s' \
         --access-logfile=- \
         "app:create_app()"
```

Sources: [entrypoint.sh:5]()

### Gunicorn Configuration Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `--workers` | 1 | Single worker process (models loaded once in memory) |
| `--timeout` | 7200 | 2-hour timeout for long-running operations |
| `--bind` | 0.0.0.0:5000 | Listen on all interfaces, port 5000 |
| `--log-level` | debug | Detailed logging for troubleshooting |
| `--access-logformat` | Custom | Includes response time `%(L)s` |
| `--access-logfile` | - | Log to stdout for container logging |

The single worker configuration is intentional - face recognition models are large and memory-intensive. Loading multiple model instances can exhaust available memory. For horizontal scaling, deploy multiple containers behind a load balancer.

Sources: [entrypoint.sh:5](), [scripts/service.sh:8]()

## Environment Configuration

The REST API uses environment variables for configuration, managed through the `Variables` class.

```mermaid
graph TB
    subgraph "Environment Sources"
        EnvFile[".env File<br/>Development/Staging"]
        SystemEnv["System Environment<br/>Production"]
        DockerEnv["Docker --env-file<br/>Container Runtime"]
    end
    
    subgraph "Configuration Class"
        Variables["Variables Class<br/>deepface/api/src/dependencies/variables.py"]
        Container["Container Class<br/>Dependency Injection"]
    end
    
    subgraph "Configuration Values"
        DatabaseType["DEEPFACE_DATABASE_TYPE<br/>postgres/mongo/weaviate/etc"]
        ConnectionDetails["DEEPFACE_CONNECTION_DETAILS<br/>Database URI"]
        FaceRecogModels["DEEPFACE_FACE_RECOGNITION_MODELS<br/>Model Selection"]
        FaceDetectModels["DEEPFACE_FACE_DETECTION_MODELS<br/>Detector Backend"]
        AuthToken["DEEPFACE_AUTH_TOKEN<br/>Bearer Token"]
    end
    
    EnvFile --> Variables
    SystemEnv --> Variables
    DockerEnv --> Variables
    
    Variables --> Container
    
    Container --> DatabaseType
    Container --> ConnectionDetails
    Container --> FaceRecogModels
    Container --> FaceDetectModels
    Container --> AuthToken
```

**Diagram: Environment Configuration Flow**

Sources: [deepface/api/src/dependencies/variables.py:1-24](), [scripts/dockerize.sh:27-34]()

### Required Environment Variables

The `Variables` class reads configuration from environment variables with fallback logic:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `DEEPFACE_DATABASE_TYPE` | Database backend selection | `postgres` | No |
| `DEEPFACE_CONNECTION_DETAILS` | Database connection string | Database-specific env var | Yes |
| `DEEPFACE_AUTH_TOKEN` | Bearer token for API authentication | None | No |
| `DEEPFACE_FACE_RECOGNITION_MODELS` | Allowed recognition models | None (all models) | No |
| `DEEPFACE_FACE_DETECTION_MODELS` | Allowed detection backends | None (all detectors) | No |

Sources: [deepface/api/src/dependencies/variables.py:10-23]()

### Database Connection Variables

Each database type has a specific connection string environment variable:

```python
database_inventory = {
    "postgres": {"connection_string": "DEEPFACE_POSTGRES_URI"},
    "mongo": {"connection_string": "DEEPFACE_MONGO_URI"},
    "weaviate": {"connection_string": "DEEPFACE_WEAVIATE_URI"},
    "neo4j": {"connection_string": "DEEPFACE_NEO4J_URI"},
    "pgvector": {"connection_string": "DEEPFACE_POSTGRES_URI"},
    "pinecone": {"connection_string": "DEEPFACE_PINECONE_API_KEY"},
}
```

Sources: [deepface/modules/database/inventory.py:20-51]()

The `Variables` class resolves the connection details with priority:
1. `DEEPFACE_CONNECTION_DETAILS` (overrides database-specific variable)
2. Database-specific variable (e.g., `DEEPFACE_POSTGRES_URI`)

Sources: [deepface/api/src/dependencies/variables.py:16-18]()

### Pinecone Cloud Configuration

For Pinecone deployments, additional environment variables control serverless deployment:

| Variable | Purpose | Default |
|----------|---------|---------|
| `DEEPFACE_PINECONE_API_KEY` | Pinecone API key | Required |
| `DEEPFACE_PINECONE_CLOUD` | Cloud provider | `aws` |
| `DEEPFACE_PINECONE_REGION` | Deployment region | `us-east-1` |

Sources: [deepface/modules/database/pinecone.py:75-76]()

### Example .env File

```bash
# Database Configuration
DEEPFACE_DATABASE_TYPE=postgres
DEEPFACE_POSTGRES_URI=postgresql://user:password@localhost:5432/deepface

# Authentication
DEEPFACE_AUTH_TOKEN=your-secret-token-here

# Model Restrictions (optional)
DEEPFACE_FACE_RECOGNITION_MODELS=VGG-Face,Facenet,ArcFace
DEEPFACE_FACE_DETECTION_MODELS=opencv,retinaface,mtcnn
```

## Building and Running with Docker

### Building the Docker Image

The `dockerize.sh` script automates the image build process:

```bash
# Navigate to repository root
cd ..

# Build the image
docker build -t deepface .
```

Sources: [scripts/dockerize.sh:2-14]()

The build process:
1. Copies source code and configuration files into the image
2. Installs system dependencies
3. Installs Python dependencies with pinned versions
4. Installs DeepFace from source
5. Configures the entrypoint

Build time depends on network speed (downloading dependencies) and typically takes 5-10 minutes.

### Running the Container

The script provides two execution modes:

**With Environment File:**
```bash
docker run -p 5005:5000 --env-file deepface/api/.env deepface
```

**Without Environment File:**
```bash
docker run -p 5005:5000 deepface
```

Sources: [scripts/dockerize.sh:27-34]()

The `-p 5005:5000` flag maps container port 5000 to host port 5005, allowing access at `http://localhost:5005`.

### Pre-built Image from Docker Hub

An official pre-built image is available:

```bash
# Pull the image
docker pull serengil/deepface

# Run the container
docker run -p 5005:5000 serengil/deepface
```

Sources: [scripts/dockerize.sh:37-39]()

### Copying Model Weights

To avoid re-downloading model weights on each container start, copy them from your local cache:

```bash
# Copy weights to running container
docker cp ~/.deepface/weights/. <CONTAINER_ID>:/root/.deepface/weights/
```

Sources: [scripts/dockerize.sh:21-22]()

This is particularly useful for air-gapped deployments or when running multiple containers.

## Local Deployment with Gunicorn

For development or non-containerized deployments, run the service directly with Gunicorn:

```bash
#!/usr/bin/env bash
cd ../deepface/api/src

# Production deployment with Gunicorn
gunicorn --workers=1 --timeout=3600 --bind=0.0.0.0:5005 "app:create_app()"
```

Sources: [scripts/service.sh:1-8]()

Note the differences from the Docker entrypoint:
- Timeout: 3600 seconds (1 hour) vs 7200 seconds (2 hours)
- Port: 5005 vs 5000
- No detailed logging configuration

The shorter timeout is suitable for development where operations should complete faster.

## Authentication Setup

The API supports Bearer token authentication for securing endpoints.

```mermaid
graph LR
    Client["HTTP Client"]
    AuthMiddleware["Authentication Middleware<br/>Token Validation"]
    Variables["Variables.auth_token<br/>Expected Token"]
    ServiceLayer["Service Functions<br/>represent/verify/etc"]
    
    Client -->|"Authorization:<br/>Bearer token"| AuthMiddleware
    AuthMiddleware -->|"Compare"| Variables
    Variables -.->|"Valid"| ServiceLayer
    Variables -.->|"Invalid"| Reject["401 Unauthorized"]
```

**Diagram: Authentication Flow**

Sources: [deepface/api/src/dependencies/variables.py:23]()

### Enabling Authentication

Set the `DEEPFACE_AUTH_TOKEN` environment variable:

```bash
DEEPFACE_AUTH_TOKEN=my-secret-token-12345
```

When set, all API endpoints require the `Authorization` header:

```http
POST /represent HTTP/1.1
Host: localhost:5000
Authorization: Bearer my-secret-token-12345
Content-Type: application/json
```

If the token is missing or incorrect, the API returns `401 Unauthorized`.

### Disabling Authentication

Leave `DEEPFACE_AUTH_TOKEN` unset or empty to disable authentication:

```bash
# Authentication disabled (default)
# DEEPFACE_AUTH_TOKEN=
```

This is useful for development environments or internal network deployments with network-level security.

Sources: [deepface/api/src/dependencies/variables.py:23]()

## Service Layer Integration

The service module wraps DeepFace core functions with exception handling and HTTP response formatting:

```mermaid
graph TB
    Endpoint["API Endpoint<br/>/represent, /verify, etc"]
    Service["Service Function<br/>service.represent()"]
    DeepFace["DeepFace.represent()"]
    Response["HTTP Response<br/>200 OK or 400 Error"]
    
    Endpoint --> Service
    Service -->|"try/except"| DeepFace
    DeepFace -.->|"Success"| Success["Return result, 200"]
    DeepFace -.->|"Exception"| Error["Log + Return error, 400"]
    Success --> Response
    Error --> Response
```

**Diagram: Service Layer Error Handling**

Sources: [deepface/api/src/modules/core/service.py:1-213]()

Each service function follows this pattern:

```python
def represent(img_path, model_name, ...):
    try:
        result = {}
        embedding_objs = DeepFace.represent(...)
        result["results"] = embedding_objs
        return result, 200
    except Exception as err:
        tb_str = traceback.format_exc()
        logger.error(str(err))
        logger.error(tb_str)
        return {"error": f"Exception while representing: {str(err)} - {tb_str}"}, 400
```

Sources: [deepface/api/src/modules/core/service.py:18-44]()

The service layer provides:
1. **Exception Handling**: All exceptions are caught and returned as 400 errors
2. **Logging**: Errors are logged with full stack traces
3. **Response Formatting**: Consistent JSON response structure
4. **HTTP Status Codes**: 200 for success, 400 for errors

All endpoints (`represent`, `verify`, `analyze`, `register`, `search`, `build_index`) follow this pattern.

Sources: [deepface/api/src/modules/core/service.py:18-213]()

## Production Deployment Considerations

### Memory Management

Face recognition models are memory-intensive. Monitor container memory usage:

| Model | Approximate Memory |
|-------|-------------------|
| VGG-Face | ~500 MB |
| Facenet | ~100 MB |
| ArcFace | ~200 MB |
| Multiple Models | Cumulative |

Use `--memory` flag to limit container memory:
```bash
docker run -p 5005:5000 --memory=4g deepface
```

### Worker Configuration

The single-worker configuration is optimal for most deployments:
- Models are loaded once per worker
- Multiple workers multiply memory usage
- For scaling, use multiple containers with load balancing

```bash
# Single worker (recommended)
gunicorn --workers=1 ...

# Multiple workers (only if sufficient memory)
gunicorn --workers=2 ...
```

Sources: [entrypoint.sh:5]()

### Timeout Settings

Operations can be time-consuming:
- Face detection: 1-5 seconds
- Face recognition: 1-3 seconds  
- Database indexing: Minutes to hours

The 7200-second (2-hour) timeout accommodates index building operations:

```bash
gunicorn --timeout=7200 ...
```

Sources: [entrypoint.sh:5]()

### Health Checks

Implement health checks for orchestration platforms:

```bash
# Basic health check
curl http://localhost:5000/

# Expected response
{"name": "deepface", "version": "..."}
```

Sources: [scripts/dockerize.sh:44-46]()

### Logging Configuration

The Gunicorn access log format includes response time for monitoring:

```bash
--access-logformat='%(h)s - - [%(t)s] "%(r)s" %(s)s %(b)s %(L)s'
```

Sources: [entrypoint.sh:5]()

Log fields:
- `%(h)s`: Client IP
- `%(t)s`: Timestamp  
- `%(r)s`: Request line
- `%(s)s`: Status code
- `%(b)s`: Response size
- `%(L)s`: Response time in seconds

### Container Orchestration

For Kubernetes deployments, consider:

1. **Horizontal Pod Autoscaling**: Scale based on CPU/memory
2. **Persistent Volumes**: Mount model weights to avoid re-downloading
3. **Resource Limits**: Set memory limits to prevent OOM kills
4. **Liveness/Readiness Probes**: Use the root endpoint for health checks
5. **ConfigMaps/Secrets**: Store environment variables securely

Example resource configuration:
```yaml
resources:
  requests:
    memory: "2Gi"
    cpu: "1000m"
  limits:
    memory: "4Gi"
    cpu: "2000m"
```

### Database Connection Pooling

When using traditional databases (PostgreSQL, MongoDB), the connection is created per request. For high-traffic deployments, consider implementing connection pooling at the database client level to reduce connection overhead.

Sources: [deepface/api/src/modules/core/service.py:104-141]()

---

**Key Takeaways:**

1. Docker deployment provides production-ready isolation with Gunicorn WSGI server
2. Environment variables configure database connections and authentication
3. Single-worker configuration is optimal due to model memory requirements
4. Model weights can be copied to containers to avoid repeated downloads
5. The service layer provides consistent error handling and logging
6. Production deployments should monitor memory usage and implement proper health checks

For database configuration details, see [Database Abstraction Layer](#5.1). For API endpoint specifications, see [API Endpoints](#7.2).

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [benchmarks/Evaluate-Results.ipynb](benchmarks/Evaluate-Results.ipynb)
- [benchmarks/Perform-Experiments.ipynb](benchmarks/Perform-Experiments.ipynb)
- [benchmarks/README.md](benchmarks/README.md)
- [deepface/commons/weight_utils.py](deepface/commons/weight_utils.py)
- [deepface/models/face_detection/Yolo.py](deepface/models/face_detection/Yolo.py)
- [deepface/modules/__init__.py](deepface/modules/__init__.py)
- [icon/benchmarks.jpg](icon/benchmarks.jpg)

</details>



This document covers advanced features and deployment strategies for DeepFace, including automated weight management, containerized deployment, performance benchmarking methodologies, and experimental optimization approaches. These topics are designed for production deployments, performance analysis, and users requiring deep system understanding.

For basic functionality, refer to sections on Core API (2) and Core Functionality (4). For model architecture details, see Models (6). For REST API deployment, see section 7.

## Weight Management

This section documents the automated weight management system described in detail in subsection 8.1. DeepFace implements an intelligent weight management system that automatically downloads and caches pre-trained model weights from external sources. The system supports multiple compression formats and provides robust error handling for network operations.

### Automatic Weight Downloads

The core weight management functionality is implemented in the `weight_utils` module, which provides three primary functions for managing model weights:

```mermaid
graph TB
    subgraph "Weight Management Flow"
        A[build_model] --> B[download_weights_if_necessary]
        B --> C{"File exists at ~/.deepface/weights/?"}
        C -->|Yes| D[load_model_weights]
        C -->|No| E[download_from_source]
        E --> F{"Compressed?"}
        F -->|zip| G[extract_zip]
        F -->|bz2| H[extract_bz2]
        F -->|No| I[direct_download]
        G --> D
        H --> D
        I --> D
        D --> J[return_model]
    end
    
    subgraph "External Sources"
        K[Google Drive]
        L[GitHub Releases]
        M[Hugging Face]
    end
    
    E --> K
    E --> L
    E --> M
```

The `download_weights_if_necessary()` function [deepface/commons/weight_utils.py:28-77]() handles the core download logic, supporting both compressed and uncompressed weight files. The function accepts compression types `zip` and `bz2` as defined in `ALLOWED_COMPRESS_TYPES` [deepface/commons/weight_utils.py:25]().

### Bulk Weight Downloads

For production deployments, the `download_all_models_in_one_shot()` function [deepface/commons/weight_utils.py:103-209]() enables downloading all model weights simultaneously. This function consolidates weight URLs from multiple model modules:

| Model Category | Weight Sources |
|---|---|
| Facial Recognition | VGGFace, FaceNet, ArcFace, SFace, GhostFaceNet |
| Face Detection | SSD, YOLO variants, YuNet, Dlib, CenterFace |
| Demographics | Age, Gender, Race, Emotion |
| Anti-Spoofing | FasNet (two-stage weights) |

### Weight Storage Structure

Model weights are stored in a standardized directory structure at `~/.deepface/weights/` [deepface/commons/weight_utils.py:42](). The `folder_utils.get_deepface_home()` function determines the base directory for all DeepFace data.

```mermaid
graph TB
    subgraph "Weight Storage Architecture"
        A["~/.deepface/weights/"] --> B["vgg_face_weights.h5"]
        A --> C["facenet_weights.h5"]
        A --> D["yolov8n-face.pt"]
        A --> E["age_model_weights.h5"]
        A --> F["emotion_model_weights.h5"]
        A --> G["retinaface.h5"]
    end
    
    subgraph "Download Sources"
        H["Google Drive URLs"]
        I["GitHub Release URLs"]
        J["Hugging Face URLs"]
    end
    
    H --> A
    I --> A
    J --> A
```

**Sources:** [deepface/commons/weight_utils.py:28-209](), [deepface/commons/folder_utils.py]()

## Docker Deployment

This section provides an overview of Docker deployment strategies detailed in subsection 8.2. DeepFace provides a comprehensive Docker containerization solution for production deployments, including REST API service configuration and dependency management.

### Container Architecture

The Docker implementation uses a multi-stage approach with Python 3.8.12 as the base image [Dockerfile:2](). The container includes system-level dependencies required for computer vision operations:

```mermaid
graph TB
    subgraph "Docker Container Structure"
        A["Python 3.8.12 Base"] --> B["System Dependencies"]
        B --> C["DeepFace Installation"]
        C --> D["Gunicorn Server"]
        D --> E["REST API :5000"]
    end
    
    subgraph "System Dependencies"
        F["ffmpeg"]
        G["libsm6"]
        H["libxext6"]
        I["libhdf5-dev"]
    end
    
    subgraph "Python Dependencies"
        J["requirements_local.txt"]
        K["DeepFace source install"]
    end
    
    B --> F
    B --> G
    B --> H
    B --> I
    C --> J
    C --> K
```

### Container Configuration

The Dockerfile implements several optimization strategies:

| Configuration | Purpose | Implementation |
|---|---|---|
| User Permissions | Security hardening | `chown -R 1001:0 /app` [Dockerfile:7]() |
| Working Directory | Organized file structure | `/app/deepface/api/src` [Dockerfile:64]() |
| Environment Variables | Runtime configuration | `PYTHONUNBUFFERED=1` [Dockerfile:60]() |
| Port Exposure | Service accessibility | `EXPOSE 5000` [Dockerfile:65]() |

### Production Deployment

The container uses Gunicorn as the WSGI server with production-optimized settings configured in `entrypoint.sh` [entrypoint.sh:5]():

```bash
gunicorn --workers=1 --timeout=7200 --bind=0.0.0.0:5000 --log-level=debug --access-logformat='%(h)s - - [%(t)s] "%(r)s" %(s)s %(b)s %(L)s' --access-logfile=- "app:create_app()"
```

**Sources:** [Dockerfile:1-68](), [entrypoint.sh:1-6]()

## Performance Optimization

DeepFace provides multiple optimization vectors for production performance, including model selection, environment variable tuning, and dependency management.

### Model Performance Configuration

Performance optimization begins with model selection and detection threshold tuning. The YOLO detector supports confidence threshold adjustment through environment variables:

```mermaid
graph LR
    subgraph "Performance Tuning Options"
        A["YOLO_MIN_DETECTION_CONFIDENCE"] --> B["Detection Accuracy vs Speed"]
        C["Model Selection"] --> D["VGG-Face: 96.7%"]
        C --> E["FaceNet512: 98.4%"]
        C --> F["SFace: 93.0%"]
        G["Detector Backend"] --> H["opencv: Fast"]
        G --> I["retinaface: Accurate"]
        G --> J["yolo: Balanced"]
    end
```

The YOLO detector reads the confidence threshold from `os.getenv("YOLO_MIN_DETECTION_CONFIDENCE", "0.25")` [deepface/models/face_detection/Yolo.py:82](), allowing runtime performance tuning without code changes.

### Dependency Optimization

The project maintains two dependency configurations for different deployment scenarios:

| Configuration | File | Purpose |
|---|---|---|
| Production | `requirements_local` [requirements_local:1-6]() | Pinned versions for stability |
| Development | `requirements.txt` | Latest compatible versions |

The production configuration specifies exact versions:
- `tensorflow==2.13.1`
- `numpy==1.22.3` 
- `opencv-python==4.9.0.80`

### Memory and Storage Optimization

The weight management system implements several storage optimizations:

1. **Lazy Loading**: Models are only loaded when first accessed
2. **Compression Support**: ZIP and BZ2 formats reduce download bandwidth [deepface/commons/weight_utils.py:66-75]()
3. **Caching**: Downloaded weights persist across sessions in `~/.deepface/weights/`

```mermaid
graph TB
    subgraph "Optimization Strategies"
        A["Lazy Model Loading"] --> B["Reduced Memory Footprint"]
        C["Weight Compression"] --> D["Faster Downloads"]
        E["Local Caching"] --> F["Offline Operation"]
        G["Environment Variables"] --> H["Runtime Tuning"]
    end
    
    subgraph "Performance Metrics"
        I["Download Size Reduction: 60-80%"]
        J["Cold Start Time: <5s"]
        K["Memory Usage: <2GB"]
    end
    
    B --> I
    D --> J
    F --> K
```

**Sources:** [deepface/models/face_detection/Yolo.py:82](), [requirements_local:1-6](), [deepface/commons/weight_utils.py:66-75]()

---

# Page: Weight Management

# Weight Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [deepface/commons/weight_utils.py](deepface/commons/weight_utils.py)
- [deepface/models/face_detection/Yolo.py](deepface/models/face_detection/Yolo.py)
- [deepface/modules/__init__.py](deepface/modules/__init__.py)

</details>



## Introduction and Purpose

The Weight Management system in DeepFace handles the downloading, storage, and loading of pre-trained model weights for all neural network models used in the library. This component ensures that face detection, recognition, and attribute analysis models can automatically access their required weights without manual intervention from users.

For information on model optimization and performance tuning, see [Performance Optimization](#6.3).

Sources: [deepface/commons/weight_utils.py:1-23]()

## Weight Storage Structure

DeepFace stores all model weights in a consistent directory structure within the user's home directory:

```mermaid
graph TD
    HOME["get_deepface_home()"] --> DEEPFACE[".deepface/"]
    DEEPFACE --> WEIGHTS["weights/"]
    WEIGHTS --> FR["Face Recognition Models"]
    WEIGHTS --> FD["Face Detection Models"]
    WEIGHTS --> DM["Demography Models"]
    WEIGHTS --> SP["Spoofing Models"]
    
    FR --> VGG["vgg_face_weights.h5"]
    FR --> FACENET128["facenet128_weights.h5"]
    FR --> FACENET512["facenet512_weights.h5"]
    FR --> ARCFACE["arcface_weights.h5"]
    FR --> OTHERS["Other recognition models..."]
    
    FD --> YOLO["yolov8n-face.pt / yolov11-face.pt"]
    FD --> SSD["ssd_weights.caffemodel"]
    FD --> RETINAFACE["retinaface.h5"]
    FD --> OTHER_DET["Other detector models..."]
    
    DM --> AGE["age_model_weights.h5"]
    DM --> GENDER["gender_model_weights.h5"]
    DM --> EMOTION["emotion_model_weights.h5"]
    DM --> RACE["race_model_weights.h5"]
```

The base directory is determined by `folder_utils.get_deepface_home()`, which typically points to the user's home directory. All weights are stored in the `.deepface/weights` subdirectory.

Sources: [deepface/commons/weight_utils.py:40-42]()

## Core Weight Management Functions

The weight management system provides three primary functions:

| Function | Purpose | Parameters |
|----------|---------|------------|
| `download_weights_if_necessary` | Downloads weights if not already available | `file_name`, `source_url`, `compress_type` |
| `load_model_weights` | Loads pre-trained weights into a model | `model`, `weight_file` |
| `download_all_models_in_one_shot` | Downloads all supported model weights at once | None |

Sources: [deepface/commons/weight_utils.py:28-101](), [deepface/commons/weight_utils.py:103-208]()

### Weight Download Process

The weight download process follows this flow:

```mermaid
flowchart TD
    START["download_weights_if_necessary(file_name, source_url, compress_type)"] --> CHECK{"File exists\nat target_file?"}
    CHECK -->|"Yes"| RETURN_EXISTING["Return existing file path"]
    CHECK -->|"No"| DOWNLOAD["Download from source_url\nusing gdown"]
    DOWNLOAD --> COMPRESS{"Is file compressed?"}
    COMPRESS -->|"Yes"| DECOMPRESS["Decompress file\n(zip or bz2)"]
    COMPRESS -->|"No"| RETURN_NEW["Return downloaded file path"]
    DECOMPRESS --> RETURN_NEW
```

The system currently supports two compression formats: ZIP and BZ2, defined in `ALLOWED_COMPRESS_TYPES`.

Sources: [deepface/commons/weight_utils.py:25-76]()

### Weight Loading

The `load_model_weights` function loads pre-trained weights into a model and includes comprehensive error handling:

```mermaid
flowchart TD
    START["load_model_weights(model, weight_file)"] --> LOAD["model.load_weights(weight_file)"]
    LOAD -->|"Success"| RETURN["Return model"]
    LOAD -->|"Failure"| ERROR["Raise ValueError with detailed message"]
    ERROR --> SUGGEST["Suggest:\n1. Delete corrupted file\n2. Let DeepFace redownload\n3. Manual download"]
```

When weight loading fails, the error provides actionable guidance to help users fix the issue.

Sources: [deepface/commons/weight_utils.py:80-100]()

## Model Integration Pattern

Models in DeepFace follow a consistent pattern to integrate with the weight management system:

```mermaid
sequenceDiagram
    participant Model as "Model Class"
    participant WeightUtils as "weight_utils"
    participant GDown as "gdown"
    
    Model->>Model: build_model()
    Model->>WeightUtils: download_weights_if_necessary(file_name, url, compress_type)
    
    alt File already exists
        WeightUtils-->>Model: Return existing file path
    else File doesn't exist
        WeightUtils->>GDown: download(url, target_file)
        GDown-->>WeightUtils: Download complete
        
        alt File is compressed
            WeightUtils->>WeightUtils: Decompress file
        end
        
        WeightUtils-->>Model: Return weight file path
    end
    
    Model->>Model: Load model with weights
```

This pattern ensures that models automatically download and load their required weights without requiring user intervention.

Sources: [deepface/models/face_detection/Yolo.py:42-63]()

## Model Integration Examples

### YOLO Detector Implementation

The YOLO face detector provides a clear example of weight management integration with enum-based model selection:

```mermaid
classDiagram
    class YoloModel {
        <<enumeration>>
        V8N
        V11N
        V11S
        V11M
    }
    
    class YoloDetectorClient {
        +model
        +__init__(model: YoloModel)
        +build_model(model: YoloModel)
        +detect_faces(img)
    }
    
    class weight_utils {
        +download_weights_if_necessary(file_name, source_url, compress_type)
        +load_model_weights(model, weight_file)
    }
    
    YoloDetectorClient --> YoloModel : "uses"
    YoloDetectorClient --> weight_utils : "calls"
    YoloDetectorClient ..> WEIGHT_NAMES : "references"
    YoloDetectorClient ..> WEIGHT_URLS : "references"
    
    class WEIGHT_NAMES {
        <<constant>>
        "yolov8n-face.pt"
        "yolov11n-face.pt"
        "yolov11s-face.pt"
        "yolov11m-face.pt"
    }
    
    class WEIGHT_URLS {
        <<constant>>
        "https://drive.google.com/..."
        "https://github.com/..."
    }
```

In its `build_model` method, the YOLO detector:
1. Gets appropriate weight file name and URL based on model variant
2. Calls `weight_utils.download_weights_if_necessary`
3. Initializes the YOLO model with the downloaded weights

Sources: [deepface/models/face_detection/Yolo.py:17-63]()

### Buffalo_L Recognition Model Implementation

The Buffalo_L model demonstrates integration with external model frameworks and Google Drive downloads:

```mermaid
sequenceDiagram
    participant Buffalo as "Buffalo_L"
    participant WeightUtils as "weight_utils"
    participant FolderUtils as "folder_utils"
    participant InsightFace as "insightface.model_zoo"
    participant GDrive as "Google Drive"
    
    Buffalo->>Buffalo: load_model()
    Buffalo->>FolderUtils: get_deepface_home()
    FolderUtils-->>Buffalo: home directory path
    
    Buffalo->>Buffalo: Create buffalo_l subdirectory
    Buffalo->>WeightUtils: download_weights_if_necessary("buffalo_l/webface_r50.onnx", google_drive_url)
    
    alt File exists
        WeightUtils-->>Buffalo: Return existing path
    else File missing
        WeightUtils->>GDrive: Download webface_r50.onnx
        GDrive-->>WeightUtils: Downloaded file
        WeightUtils-->>Buffalo: Return weight path
    end
    
    Buffalo->>InsightFace: get_model(weights_path)
    InsightFace-->>Buffalo: model instance
    Buffalo->>Buffalo: model.prepare(ctx_id=-1, input_size=(112, 112))
```

Key differences in Buffalo_L integration:
1. Creates model-specific subdirectory (`buffalo_l/`)
2. Downloads from Google Drive with specific URL format
3. Uses InsightFace's `get_model()` for model loading
4. Requires optional dependencies (`insightface`, `onnxruntime`)

Sources: [deepface/models/facial_recognition/Buffalo_L.py:18-51]()

## Bulk Download Functionality

The `download_all_models_in_one_shot()` function allows downloading all supported model weights in a single operation:

```mermaid
flowchart TD
    START["download_all_models_in_one_shot()"] --> IMPORT["Import weight URLs from all model modules"]
    IMPORT --> CREATE_LIST["Create WEIGHTS list with all model weights"]
    CREATE_LIST --> ITERATE["Iterate through weight list"]
    ITERATE --> PROCESS["For each entry, process filename and URL"]
    PROCESS --> CHECK{"Is weight entry\na string or dict?"}
    CHECK -->|"String"| PARSE["Parse URL for filename\nand compression type"]
    CHECK -->|"Dict"| EXTRACT["Extract filename and URL\nfrom dictionary"]
    PARSE --> DOWNLOAD["download_weights_if_necessary()"]
    EXTRACT --> DOWNLOAD
```

The function imports weight configurations from multiple model modules and creates a comprehensive `WEIGHTS` list containing:

| Model Category | Examples | Weight Format |
|----------------|----------|---------------|
| Face Recognition | `VGGFACE_WEIGHTS`, `FACENET128_WEIGHTS`, `ARCFACE_WEIGHTS` | `.h5` files |
| Face Detection | `SSD_WEIGHTS`, `YOLO_WEIGHTS`, `YUNET_WEIGHTS` | `.caffemodel`, `.pt`, `.onnx` |
| Demographics | `AGE_WEIGHTS`, `GENDER_WEIGHTS`, `EMOTION_WEIGHTS` | `.h5` files |
| Spoofing Detection | `FASNET_1ST_WEIGHTS`, `FASNET_2ND_WEIGHTS` | `.h5` files |

This bulk download is useful for:
- Setting up offline environments
- Avoiding download delays during runtime  
- Testing the system with all weights preloaded
- CI/CD pipeline preparation

Sources: [deepface/commons/weight_utils.py:103-208]()

## Optional Dependencies

Weight management integrates with optional dependencies that enable specific model types:

| Dependency | Required For | Installation Command |
|------------|--------------|---------------------|
| `insightface>=0.7.3` | Buffalo_L model | `pip install insightface>=0.7.3 onnxruntime>=1.9.0` |
| `ultralytics>=8.0.122` | YOLO face detection | `pip install ultralytics` |
| `onnxruntime>=1.9.0` | ONNX model execution | `pip install onnxruntime>=1.9.0` |

When optional dependencies are missing, models raise `ModuleNotFoundError` with specific installation instructions.

Sources: [deepface/models/facial_recognition/Buffalo_L.py:22-28](), [deepface/models/face_detection/Yolo.py:50-56](), [requirements_additional.txt:1-12]()

## Troubleshooting Common Issues

| Issue | Possible Cause | Solution |
|-------|----------------|----------|
| Download failure | Network issues, URL changes | Check internet connection, manually download from URL |
| Corrupted weights | Interrupted downloads | Delete corrupted file and let DeepFace download it again |
| Weight loading error | Incompatible weight format | Ensure correct model version, check for format changes |
| Permission errors | File system restrictions | Check permissions on `.deepface/weights` directory |
| Unsupported compression | Using non-supported format | Only ZIP and BZ2 compression are supported |
| Missing dependencies | Optional package not installed | Install required packages (see Optional Dependencies section) |

### Common Error Scenarios

The test suite demonstrates specific error handling scenarios:

1. **Weight Loading Failure**: When `model.load_weights()` fails, a detailed `ValueError` is raised suggesting:
   - Delete the corrupted file
   - Allow DeepFace to re-download on next run
   - Manual download if issue persists

2. **Download Interruption**: When `gdown.download()` fails, the error message includes:
   - Specific file name and source URL
   - Suggestion to download manually to target location

3. **Unsupported Compression**: When compression type is not in `ALLOWED_COMPRESS_TYPES` (`["zip", "bz2"]`), a `ValueError` is raised immediately.

4. **Missing Optional Dependencies**: Models like Buffalo_L raise `ModuleNotFoundError` with specific installation commands when dependencies are missing.

Sources: [deepface/commons/weight_utils.py:48-63](), [deepface/commons/weight_utils.py:93-99](), [tests/test_commons.py:32-52](), [tests/test_commons.py:91-117]()

## Error Handling

The weight management system includes robust error handling for various scenarios:

1. **Download failures**: When `gdown.download()` fails, a detailed ValueError is raised with specific guidance
2. **Unsupported compression types**: Checks for supported formats before attempting decompression
3. **Weight loading failures**: Detailed error message suggests potential solutions
4. **File system issues**: The system handles permissions and directory structure appropriately

These error messages are designed to help users quickly identify and resolve weight-related issues.

Sources: [deepface/commons/weight_utils.py:48-63](), [deepface/commons/weight_utils.py:93-99]()

---

# Page: Docker Deployment

# Docker Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [Dockerfile](Dockerfile)
- [deepface/api/src/modules/core/service.py](deepface/api/src/modules/core/service.py)
- [entrypoint.sh](entrypoint.sh)
- [scripts/dockerize.sh](scripts/dockerize.sh)
- [scripts/service.sh](scripts/service.sh)

</details>



This document covers the containerized deployment of DeepFace using Docker, focusing on the REST API service configuration, container setup process, and production deployment patterns. The Docker deployment provides a standardized environment for running DeepFace's HTTP API endpoints with consistent dependencies and configuration.

For information about the REST API endpoints themselves, see page 7.2. For the REST API architecture and authentication, see page 7.1.

## Container Architecture

The DeepFace Docker deployment creates a containerized REST API service that exposes the core DeepFace functionality via HTTP endpoints. The container is built from a `python:3.8.12` base image and includes all necessary system dependencies and Python packages.

### Container Runtime Stack

```mermaid
graph TB
    subgraph "Container Runtime"
        subgraph "WSGI Server"
            GUNICORN["gunicorn<br/>--workers=1<br/>--timeout=7200"]
            ENTRYPOINT["entrypoint.sh"]
        end
        
        subgraph "Flask Application"
            CREATE_APP["app:create_app()"]
            SERVICE_LAYER["service.py<br/>represent()<br/>verify()<br/>analyze()"]
        end
        
        subgraph "DeepFace Core"
            DEEPFACE_API["DeepFace module<br/>DeepFace.represent()<br/>DeepFace.verify()"]
            DETECTION["detection module"]
            REPRESENTATION["representation module"]
        end
        
        subgraph "File System"
            WEIGHTS["/root/.deepface/weights/"]
            APP_DIR["/app/deepface/"]
        end
    end
    
    subgraph "External"
        CLIENT["HTTP Client<br/>POST /represent"]
        PORT["0.0.0.0:5000"]
    end
    
    CLIENT --> PORT
    PORT --> GUNICORN
    ENTRYPOINT --> GUNICORN
    GUNICORN --> CREATE_APP
    CREATE_APP --> SERVICE_LAYER
    SERVICE_LAYER --> DEEPFACE_API
    DEEPFACE_API --> DETECTION
    DEEPFACE_API --> REPRESENTATION
    DETECTION --> WEIGHTS
    REPRESENTATION --> WEIGHTS
```

Sources: [Dockerfile:1-68](), [entrypoint.sh:1-6](), [deepface/api/src/modules/core/service.py:1-213]()

## Build Process

The Docker container build process sets up the environment, installs dependencies, and configures the application. The build is automated through [scripts/dockerize.sh:1-46]() or can be run manually.

### Dockerfile Build Stages

```mermaid
graph TD
    BASE["FROM python:3.8.12"] --> LABEL["LABEL org.opencontainers.image.source"]
    LABEL --> DIRS["RUN mkdir -p /app<br/>RUN mkdir /app/deepface"]
    DIRS --> WORKDIR["WORKDIR /app"]
    WORKDIR --> SYSTEM["apt-get update && install:<br/>ffmpeg, libsm6, libxext6, libhdf5-dev"]
    SYSTEM --> COPY_FILES["COPY ./deepface /app/deepface<br/>COPY ./requirements.txt<br/>COPY ./requirements_local<br/>COPY ./setup.py<br/>COPY ./entrypoint.sh"]
    COPY_FILES --> PIP_INSTALL["pip install -r requirements_local.txt<br/>pip install -e . --no-deps"]
    PIP_INSTALL --> ENV_VAR["ENV PYTHONUNBUFFERED=1"]
    ENV_VAR --> WORKDIR2["WORKDIR /app/deepface/api/src"]
    WORKDIR2 --> EXPOSE["EXPOSE 5000"]
    EXPOSE --> ENTRYPOINT["ENTRYPOINT sh entrypoint.sh"]
```

### Build Automation

The [scripts/dockerize.sh:1-46]() script automates the Docker build and run workflow:

| Script Section | Purpose |
|----------------|---------|
| `docker build -t deepface .` | Build image with tag `deepface` |
| `.env` file detection | Conditionally pass environment variables |
| `docker run -p 5005:5000` | Map host port 5005 to container port 5000 |
| Environment file injection | `--env-file deepface/api/.env` if file exists |

Sources: [Dockerfile:1-68](), [scripts/dockerize.sh:1-46]()

## Container Configuration

### System Dependencies

The container includes several system-level dependencies required for computer vision and machine learning operations:

| Package | Purpose |
|---------|---------|
| `ffmpeg` | Video processing capabilities |
| `libsm6` | X11 Session Management library |
| `libxext6` | X11 extensions library |
| `libhdf5-dev` | HDF5 file format support |

Sources: [Dockerfile:19-24]()

### Python Dependencies

The container uses pinned versions of core dependencies defined in `requirements_local`:

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | 1.22.3 | Numerical computing |
| `pandas` | 2.0.3 | Data manipulation |
| `Pillow` | 9.0.0 | Image processing |
| `opencv-python` | 4.9.0.80 | Computer vision |
| `tensorflow` | 2.13.1 | Machine learning framework |
| `keras` | 2.13.1 | High-level neural networks API |

Sources: [requirements_local:1-6]()

### Optional Dependencies

The Dockerfile includes commented sections for optional functionality:

- **GPU Support**: `tensorflow-gpu` package for NVIDIA GPU acceleration
- **Anti-spoofing**: `torch==2.1.2` for face anti-spoofing capabilities  
- **dlib**: `cmake==3.24.1.1` and `dlib==19.20.0` for additional face detection
- **LightGBM**: `lightgbm==2.3.1` for demographic analysis models

Sources: [Dockerfile:38-56]()

## Runtime Configuration

### Gunicorn WSGI Server

The container runs a Gunicorn WSGI server configured via [entrypoint.sh:5-5](). The configuration prioritizes stability and observability for long-running face recognition tasks.

### Server Parameters

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `--workers` | 1 | Single worker process to maintain model singleton cache |
| `--timeout` | 7200 | 2-hour timeout for long-running operations (database indexing, batch processing) |
| `--bind` | 0.0.0.0:5000 | Listen on all interfaces, port 5000 |
| `--log-level` | debug | Detailed logging for request tracking and troubleshooting |
| `--access-logformat` | Custom format | Logs request details including response time `%(L)s` |
| `--access-logfile` | `-` | Output access logs to stdout for container log aggregation |

**Worker Configuration**: The single worker configuration (`--workers=1`) ensures that model instances loaded in memory are not duplicated across processes. This reduces memory consumption but limits concurrent request handling. For production deployments requiring higher concurrency, consider horizontal scaling with multiple container instances behind a load balancer.

**Timeout Configuration**: The 7200-second (2-hour) timeout accommodates intensive operations like:
- Initial model weight downloads on first request
- Building search indexes for large face databases
- Batch processing of multiple faces in a single request

Sources: [entrypoint.sh:5-5](), [Dockerfile:64-67]()

### Development vs Production Configuration

The repository includes two server configurations:

| Configuration | File | Workers | Timeout | Port | Use Case |
|---------------|------|---------|---------|------|----------|
| Docker (Production) | [entrypoint.sh:5-5]() | 1 | 7200s | 5000 | Container deployment |
| Local Development | [scripts/service.sh:8-8]() | 1 | 3600s | 5005 | Local testing |

The local development configuration in [scripts/service.sh:1-8]() uses a shorter timeout (3600s) and different port (5005) to avoid conflicts with containerized instances.

Sources: [entrypoint.sh:5-5](), [scripts/service.sh:1-8]()

## Deployment Workflows

### Local Build and Run

The [scripts/dockerize.sh:1-46]() script provides automated build and deployment:

```bash
cd scripts
./dockerize.sh
```

This script performs the following operations:
1. Changes to repository root directory
2. Builds the image: `docker build -t deepface .`
3. Checks for `.env` file at `deepface/api/.env`
4. Runs container with environment variables if `.env` exists
5. Maps host port 5005 to container port 5000

**Manual Deployment**: For manual control, execute the commands directly:

```bash
# Build the image
docker build -t deepface .

# Run without environment file
docker run -p 5005:5000 deepface

# Run with environment file
docker run -p 5005:5000 --env-file deepface/api/.env deepface
```

Sources: [scripts/dockerize.sh:1-46](), [Dockerfile:1-68]()

### Docker Hub Deployment

The [scripts/dockerize.sh:16-19]() includes commented commands for publishing to Docker Hub:

```bash
# Authenticate to Docker Hub
docker login

# Tag the image for Docker Hub
docker tag deepface:latest serengil/deepface:latest

# Push to Docker Hub
docker push serengil/deepface:latest
```

**Using Pre-built Image**: Pull and run the official image from Docker Hub:

```bash
docker pull serengil/deepface
docker run -p 5005:5000 serengil/deepface
```

Sources: [scripts/dockerize.sh:16-19]()

### Port Mapping

The deployment uses different port mappings for development and production scenarios:

| Host Port | Container Port | Use Case |
|-----------|----------------|----------|
| 5005 | 5000 | Local development (scripts/dockerize.sh) |
| 5000 | 5000 | Direct production deployment |

The host port 5005 is used in the automation script to avoid conflicts with other services that may be running on port 5000.

Sources: [scripts/dockerize.sh:27-34](), [Dockerfile:65-65]()

### Environment Variables

The container sets the following environment variables:

| Variable | Value | Purpose | Source |
|----------|-------|---------|--------|
| `PYTHONUNBUFFERED` | 1 | Flush Python output to stdout immediately for real-time logging | [Dockerfile:60-60]() |

Additional environment variables can be passed via the `.env` file or `--env-file` flag. Common variables include:
- Database connection strings (`DATABASE_TYPE`, `CONNECTION_DETAILS`)
- Authentication tokens (`AUTH_TOKEN`)
- Model selection defaults (`MODEL_NAME`, `DETECTOR_BACKEND`)

Sources: [Dockerfile:60-60](), [scripts/dockerize.sh:27-34]()

## File Structure

The container organizes files in the following structure:

```
/app/
├── deepface/                 # DeepFace source code
│   └── api/
│       └── src/
│           └── entrypoint.sh # Startup script
├── requirements_local.txt    # Python dependencies
├── requirements.txt          # Original requirements
├── package_info.json        # Package metadata
├── setup.py                 # Installation script
└── README.md                # Documentation
```

Sources: [Dockerfile:28-35]()

## Port Exposure

The container exposes port 5000 for HTTP access to the REST API endpoints. This port serves the Flask application through the Gunicorn WSGI server and provides access to the `/verify`, `/analyze`, and `/represent` endpoints.

Sources: [Dockerfile:65-65](), [entrypoint.sh:5-5]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks/Evaluate-Results.ipynb](benchmarks/Evaluate-Results.ipynb)
- [benchmarks/Perform-Experiments.ipynb](benchmarks/Perform-Experiments.ipynb)
- [benchmarks/README.md](benchmarks/README.md)
- [icon/benchmarks.jpg](icon/benchmarks.jpg)

</details>



This document describes the comprehensive benchmarking methodology used to evaluate DeepFace configurations on the Labeled Faces in the Wild (LFW) dataset. It presents accuracy matrices, ROC curves, and detailed performance comparisons across different model configurations. The benchmark results establish empirical evidence for model selection decisions and demonstrate configurations that achieve and exceed human-level accuracy.

## Overview

DeepFace includes a systematic benchmarking framework that evaluates all combinations of four configuration dimensions against the LFW dataset. The benchmarking system produces:

- **Accuracy Matrices**: Performance scores for all configuration combinations
- **ROC Curves**: True positive rate vs false positive rate visualization
- **Impact Analysis**: Quantitative measurement of how each configuration choice affects accuracy
- **Reproducible Results**: Jupyter notebooks that allow independent verification

The benchmark establishes that FaceNet512 achieves 98.4% accuracy, surpassing the human-level baseline of 97.5% on LFW.

Sources: [benchmarks/README.md:1-20]()

## Benchmark Configuration Space

The benchmarking system tests all combinations across four dimensions:

| Dimension | Options | Count |
|-----------|---------|-------|
| Recognition Models | Facenet512, Facenet, VGG-Face, ArcFace, Dlib, GhostFaceNet, SFace, OpenFace, DeepFace, DeepID | 10 |
| Detector Backends | retinaface, mtcnn, fastmtcnn, dlib, yolov8, yunet, centerface, mediapipe, ssd, opencv, skip | 11 |
| Distance Metrics | euclidean, euclidean_l2, cosine | 3 |
| Alignment Settings | True, False | 2 |

This creates 660 total test configurations (10 × 11 × 3 × 2), though some combinations like `skip` detector with alignment are invalid.

Sources: [benchmarks/Perform-Experiments.ipynb:64-69](), [benchmarks/Evaluate-Results.ipynb:31-34]()

## LFW Dataset

The Labeled Faces in the Wild dataset serves as the standard benchmark for face verification:

- **Test Pairs**: 1,000 face pairs for verification
- **Positive Pairs**: Face pairs showing the same person
- **Negative Pairs**: Face pairs showing different people
- **Human Accuracy**: 97.5% baseline for comparison
- **Image Format**: Color images, unfunneled, resized for consistency

The LFW dataset provides an industry-standard benchmark that enables comparison with other face recognition systems.

### Benchmark Data Pipeline

```mermaid
graph LR
    subgraph "LFW_Data_Processing"
        FETCH["fetch_lfw_pairs()<br/>sklearn.datasets"] --> PAIRS["pairs numpy array<br/>shape: (1000, 2, h, w, 3)"]
        FETCH --> LABELS["labels numpy array<br/>shape: (1000,)"]
        PAIRS --> SAVE["Save as<br/>dataset/test_lfw.npy"]
        LABELS --> SAVE2["Save as<br/>dataset/test_labels.npy"]
        SAVE --> IMAGES["Extract to<br/>lfwe/test/*.jpg"]
        SAVE2 --> IMAGES
    end
```

Sources: [benchmarks/Perform-Experiments.ipynb:100-139](), [benchmarks/Perform-Experiments.ipynb:150-180]()

## Benchmark Methodology

The benchmarking process follows a two-stage pipeline: experiment execution and results evaluation.

### Experiment Execution Pipeline

```mermaid
graph TB
    subgraph "Perform_Experiments_Notebook"
        START["Start"] --> LOAD["Load LFW pairs<br/>from dataset/"]
        LOAD --> CONFIG["For each config:<br/>model, detector, metric, align"]
        CONFIG --> VERIFY["DeepFace.verify()<br/>img1, img2"]
        VERIFY --> DISTANCE["Record distance<br/>for pair"]
        DISTANCE --> CSV["Save to<br/>outputs/test/*.csv"]
    end
    
    subgraph "Configuration_Loop"
        MODELS["10 models"] --> ITER["Iterate all<br/>combinations"]
        DETECTORS["11 detectors"] --> ITER
        METRICS["3 distance metrics"] --> ITER
        ALIGN["2 alignment settings"] --> ITER
    end
    
    ITER --> CONFIG
```

Sources: [benchmarks/Perform-Experiments.ipynb:187-235]()

### Results Evaluation Pipeline

```mermaid
graph TB
    subgraph "Evaluate_Results_Notebook"
        CSVS["Raw CSV files<br/>outputs/test/*.csv"] --> THRESHOLD["Find optimal<br/>threshold"]
        THRESHOLD --> ACCURACY["Calculate accuracy<br/>at threshold"]
        ACCURACY --> PIVOT["Create pivot tables<br/>results/*.csv"]
        CSVS --> ROC["Generate ROC curves<br/>with AUC scores"]
        CSVS --> IMPACT["Calculate impact<br/>metrics"]
    end
```

The evaluation process finds the optimal decision threshold for each configuration by testing all thresholds between the positive and negative pair means. The threshold yielding maximum accuracy is selected.

Sources: [benchmarks/Evaluate-Results.ipynb:246-328](), [benchmarks/Evaluate-Results.ipynb:1701-1737]()

## Running the Benchmarks

### Prerequisites

Install required dependencies:
```python
# Core dependencies from notebooks
numpy
pandas  
scikit-learn
matplotlib
tqdm
deepface
```

### Execution Steps

1. **Run Experiment Notebook**: Execute `Perform-Experiments.ipynb` to generate distance measurements
   - Downloads LFW dataset if not present
   - Extracts image pairs to `lfwe/test/` directory  
   - Runs `DeepFace.verify()` for all configurations
   - Saves results to `outputs/test/{model}_{detector}_{metric}_{alignment}.csv`

2. **Run Evaluation Notebook**: Execute `Evaluate-Results.ipynb` to compute accuracy scores
   - Loads raw distance measurements
   - Finds optimal threshold for each configuration
   - Generates pivot tables in `results/` directory
   - Creates ROC curves and comparison matrices

3. **Review Results**: Access pre-computed results in `results/pivot_*.csv` files

Sources: [benchmarks/Perform-Experiments.ipynb:187-235](), [benchmarks/Evaluate-Results.ipynb:246-328]()

## Benchmark Results: Accuracy Matrices

The benchmark system generates six pivot tables showing accuracy scores across all detector/model combinations for each distance metric and alignment setting.

### Euclidean with Alignment=True

The most commonly used configuration achieves these accuracy scores:

| Detector | Facenet512 | Facenet | VGG-Face | ArcFace | Dlib | GhostFaceNet | SFace | OpenFace | DeepFace | DeepID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| retinaface | 95.9 | 93.5 | 95.8 | 85.2 | 88.9 | 85.9 | 80.2 | 69.4 | 67.0 | 65.6 |
| mtcnn | 95.2 | 93.8 | 95.9 | 83.7 | 89.4 | 83.0 | 77.4 | 70.2 | 66.5 | 63.3 |
| yunet | 97.3 | 96.1 | 96.0 | 84.9 | 92.2 | 84.0 | 79.4 | 70.9 | 65.8 | 65.2 |
| centerface | **97.6** | 95.8 | 95.7 | 83.6 | 90.4 | 82.8 | 77.4 | 68.9 | 65.5 | 62.8 |
| opencv | 88.2 | 84.2 | 87.3 | 73.0 | 84.4 | 83.8 | 81.1 | 66.4 | 65.5 | 59.6 |
| skip | 92.0 | 64.1 | 90.6 | 56.6 | 69.0 | 75.1 | 81.4 | 57.4 | 60.8 | 60.7 |

Configurations exceeding human-level accuracy (97.5%) are highlighted in bold. The highest score of 97.6% is achieved with Facenet512 + centerface.

Sources: [benchmarks/README.md:21-35]()

### Euclidean_L2 with Alignment=True

The normalized Euclidean distance metric achieves the highest overall scores:

| Detector | Facenet512 | Facenet | VGG-Face | ArcFace | Dlib | GhostFaceNet | SFace | OpenFace | DeepFace | DeepID |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| retinaface | **98.4** | 96.4 | 95.8 | 96.6 | 89.1 | 90.5 | 92.4 | 69.4 | 67.7 | 64.4 |
| mtcnn | **97.6** | 96.8 | 95.9 | 96.0 | 90.0 | 89.8 | 90.5 | 70.2 | 66.4 | 64.0 |
| fastmtcnn | **98.1** | 97.2 | 95.8 | 96.4 | 91.0 | 89.5 | 90.0 | 69.4 | 67.4 | 64.1 |
| yunet | **97.9** | 97.4 | 96.0 | 96.7 | 91.6 | 89.1 | 91.0 | 70.9 | 66.5 | 63.6 |
| centerface | **97.7** | 96.8 | 95.7 | 96.5 | 90.9 | 87.5 | 89.3 | 68.9 | 67.8 | 64.0 |

Multiple configurations exceed human-level accuracy. The peak score of **98.4%** is achieved with Facenet512 + retinaface + euclidean_l2 + alignment.

Sources: [benchmarks/README.md:53-67]()

### Complete Result Set

All six accuracy matrices are available:

| Distance Metric | Alignment | File Path | Peak Score |
|-----------------|-----------|-----------|------------|
| euclidean | True | `results/pivot_euclidean_with_alignment_True.csv` | 97.6% |
| euclidean | False | `results/pivot_euclidean_with_alignment_False.csv` | 97.9% |
| euclidean_l2 | True | `results/pivot_euclidean_l2_with_alignment_True.csv` | **98.4%** |
| euclidean_l2 | False | `results/pivot_euclidean_l2_with_alignment_False.csv` | 98.3% |
| cosine | True | `results/pivot_cosine_with_alignment_True.csv` | 98.4% |
| cosine | False | `results/pivot_cosine_with_alignment_False.csv` | 98.3% |

Sources: [benchmarks/README.md:21-115]()

## ROC Curve Analysis

The benchmark system generates Receiver Operating Characteristic (ROC) curves for each configuration, plotting true positive rate against false positive rate across different threshold values.

### ROC Curve Generation

```mermaid
graph LR
    subgraph "ROC_Curve_Pipeline"
        DISTANCES["Distance scores<br/>from CSV"] --> NORMALIZE["Normalize distances<br/>and actuals"]
        NORMALIZE --> FPR_TPR["metrics.roc_curve()<br/>sklearn"]
        FPR_TPR --> AUC["metrics.roc_auc_score()<br/>sklearn"]
        AUC --> PLOT["Plot ROC curve<br/>with AUC label"]
    end
```

Each ROC curve is labeled with:
- Configuration: `{model}_{detector}_{metric}_{alignment}`  
- Accuracy score at optimal threshold
- AUC (Area Under Curve) score

Sources: [benchmarks/Evaluate-Results.ipynb:1701-1737]()

### Model Performance Ranking

The benchmark results establish the following model ranking by best achievable accuracy:

| Rank | Model | Best Accuracy | Human-Level | Configuration |
|------|-------|---------------|-------------|---------------|
| 1 | Facenet512 | 98.4% | ✓ Exceeds | retinaface + euclidean_l2 + align |
| 2 | Human-beings | 97.5% | Baseline | N/A |
| 3 | Facenet | 97.4% | ≈ Matches | yunet + euclidean_l2 + align |
| 4 | Dlib | 96.8% | Below | mtcnn + euclidean_l2 + align |
| 5 | VGG-Face | 96.7% | Below | ssd + euclidean + no align |
| 6 | ArcFace | 96.7% | Below | yunet + euclidean_l2 + align |
| 7 | GhostFaceNet | 93.3% | Below | opencv + cosine + no align |
| 8 | SFace | 93.0% | Below | ssd + euclidean_l2 + no align |
| 9 | OpenFace | 78.7% | Below | mediapipe + euclidean + align |
| 10 | DeepFace | 69.0% | Below | yolov8 + euclidean + align |
| 11 | DeepID | 66.5% | Below | yolov8 + euclidean + align |

FaceNet512 and FaceNet surpass human-level performance on the LFW benchmark.

Sources: [benchmarks/README.md:15-19](), [benchmarks/Evaluate-Results.ipynb:1610-1670]()

## Impact Analysis

The benchmark evaluation includes quantitative analysis of how each configuration dimension affects accuracy.

### Alignment Impact

Face alignment has varying impact depending on the recognition model:

| Model | Max Alignment Impact | Sensitivity |
|-------|---------------------|-------------|
| ArcFace | 6.0% | High |
| DeepFace | 3.9% | High |
| GhostFaceNet | 2.7% | Medium |
| Facenet | 2.7% | Medium |
| SFace | 2.1% | Medium |
| Dlib | 1.4% | Low |
| DeepID | 1.4% | Low |
| OpenFace | 1.1% | Low |
| Facenet512 | 0.5% | Very Low |
| VGG-Face | 0.4% | Very Low |

The alignment impact is calculated by comparing maximum accuracy differences between aligned and unaligned configurations across all detectors and metrics. Models with low alignment sensitivity like Facenet512 and VGG-Face are more robust to alignment variations.

Sources: [benchmarks/Evaluate-Results.ipynb:1348-1450]()

### Detection Backend Impact

Detection quality has significant impact on final accuracy, measured by comparing each detector against the `skip` detector baseline:

| Model | Max Detection Impact | Sensitivity |
|-------|---------------------|-------------|
| ArcFace | 41.8% | Very High |
| Facenet | 32.4% | Very High |
| Dlib | 27.3% | High |
| OpenFace | 20.2% | High |
| GhostFaceNet | 15.9% | Medium |
| SFace | 9.6% | Medium |
| DeepFace | 7.6% | Low |
| Facenet512 | 6.9% | Low |
| VGG-Face | 6.1% | Low |
| DeepID | 5.6% | Low |

ArcFace shows the highest detector sensitivity at 41.8%, meaning detection quality critically affects its performance. In contrast, Facenet512 and VGG-Face remain relatively stable across different detectors.

Sources: [benchmarks/Evaluate-Results.ipynb:1457-1567]()

### Impact Analysis Methodology

```mermaid
graph TB
    subgraph "Alignment_Impact_Calculation"
        ALIGNED["Accuracy with<br/>alignment=True"] --> SUBTRACT["Subtract accuracies"]
        UNALIGNED["Accuracy with<br/>alignment=False"] --> SUBTRACT
        SUBTRACT --> MAX_ALIGN["Take max difference<br/>across detectors/metrics"]
    end
    
    subgraph "Detection_Impact_Calculation"
        DETECTOR["Accuracy with<br/>detector X"] --> SUBTRACT2["Subtract from skip baseline"]
        SKIP["Accuracy with<br/>detector=skip"] --> SUBTRACT2
        SUBTRACT2 --> MAX_DETECT["Take max difference<br/>across all detectors"]
    end
```

Sources: [benchmarks/Evaluate-Results.ipynb:1419-1567]()

## Distance Metric Comparison

The benchmark tests three distance metrics with distinct performance characteristics:

### Metric Performance Summary

| Distance Metric | Formula | Best Configuration | Peak Accuracy |
|-----------------|---------|-------------------|---------------|
| euclidean | `sqrt(sum((x-y)^2))` | Facenet512 + yunet + no align | 97.9% |
| euclidean_l2 | `sqrt(sum((x-y)^2))` on normalized vectors | Facenet512 + retinaface + align | **98.4%** |
| cosine | `1 - (x·y)/(||x|| ||y||)` | Facenet512 + yunet + no align | 98.3% |

The euclidean_l2 metric (normalized Euclidean distance) consistently achieves the highest accuracy scores across most model/detector combinations. Both euclidean_l2 and cosine metrics perform similarity on normalized vectors, which explains their superior performance compared to raw Euclidean distance.

Sources: [benchmarks/README.md:53-115](), [benchmarks/Perform-Experiments.ipynb:68]()

## Interpreting Benchmark Results

### Configuration Selection Guidelines

Based on benchmark results, select configurations according to priority:

| Priority | Model | Detector | Metric | Alignment | Expected Accuracy |
|----------|-------|----------|--------|-----------|-------------------|
| Maximum Accuracy | Facenet512 | retinaface | euclidean_l2 | True | 98.4% |
| Speed/Accuracy Balance | Facenet | yunet | cosine | True | 97.4% |
| Detector Robustness | VGG-Face | any | euclidean_l2 | False | ~96% |
| Lightweight | GhostFaceNet | opencv | cosine | False | ~93% |

### Benchmark Limitations

The LFW benchmark has known constraints:

- **Dataset Characteristics**: Primarily celebrities, may not represent all demographics
- **Controlled Conditions**: Images lack extreme variations in pose, lighting, or occlusion
- **Verification Task Only**: Tests 1:1 face verification, not 1:N identification
- **Static Images**: Does not test video streams or real-time processing

Performance on LFW provides a baseline but should be validated on target datasets for production deployment.

Sources: [benchmarks/README.md:1-20]()

## Performance Monitoring

### Key Performance Indicators

Monitor these metrics for performance optimization:

- **Accuracy Score**: Primary quality metric
- **Processing Time**: End-to-end operation duration  
- **Memory Usage**: Peak memory consumption
- **Throughput**: Images processed per second
- **Model Load Time**: Initialization overhead

### Benchmark Reproduction

To reproduce benchmark results:

1. Execute `Perform-Experiments.ipynb` to generate raw performance data
2. Run `Evaluate-Results.ipynb` to analyze results and generate comparison matrices
3. Use `visual-test.py` for quick configuration validation

The benchmark system provides ROC curves and accuracy matrices for comprehensive performance analysis.

Sources: [benchmarks/Perform-Experiments.ipynb:187-235](), [benchmarks/Evaluate-Results.ipynb:1701-1737](), [tests/visual-test.py:1-114]()

---

# Page: Boosting Experiments

# Boosting Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [boosted/Perform-Boosting-Experiments-LightGBM.ipynb](boosted/Perform-Boosting-Experiments-LightGBM.ipynb)
- [boosted/Perform-Boosting-Experiments-XGBoost.ipynb](boosted/Perform-Boosting-Experiments-XGBoost.ipynb)
- [boosted/models/boosted_lightface_7.txt](boosted/models/boosted_lightface_7.txt)

</details>



## Purpose and Scope

This page documents the **Boosted LightFace** hybrid approach, which combines deep neural network face recognition models with gradient boosting machines (GBM) to achieve state-of-the-art accuracy on face verification tasks. Rather than using fixed distance thresholds for face matching (as described in [Face Verification](#4.1)), this experimental approach treats multiple model outputs as features for a supervised learning classifier.

For information about standard face recognition benchmarking without boosting, see [Performance Benchmarking](#8.3). For details on the individual face recognition models used as inputs to the boosting pipeline, see [Face Recognition Models](#6.2).

## Overview

The Boosted LightFace approach addresses a fundamental limitation of traditional face verification: different face recognition models excel on different face pairs, but standard implementations use only a single model with a fixed threshold. By training a LightGBM classifier on the distance outputs of multiple deep learning models, the system learns to intelligently weight and combine predictions, achieving **99.1% accuracy** on the LFW test set—matching or exceeding human-level performance.

**Sources:** [CITATION.cff:14-27](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1-9]()

## Hybrid Architecture

```mermaid
graph TB
    subgraph "Stage 1: Deep Learning Feature Extraction"
        Input["Face Pair<br/>(img1, img2)"]
        Detector["RetinaFace Detector"]
        
        Input --> Detector
        
        Detector --> Facenet["Facenet Model<br/>128-d embedding"]
        Detector --> Facenet512["Facenet512 Model<br/>512-d embedding"]
        Detector --> VGGFace["VGG-Face Model<br/>4096-d embedding"]
        Detector --> ArcFace["ArcFace Model<br/>512-d embedding"]
        Detector --> Dlib["Dlib Model<br/>128-d embedding"]
        
        Facenet --> D1["euclidean_l2 distance"]
        Facenet512 --> D2["euclidean_l2 distance"]
        VGGFace --> D3["euclidean_l2 distance"]
        ArcFace --> D4["euclidean_l2 distance"]
        Dlib --> D5["euclidean_l2 distance"]
    end
    
    subgraph "Stage 2: Feature Engineering"
        D1 --> FE["Feature Vector Creation"]
        D2 --> FE
        D3 --> FE
        D4 --> FE
        D5 --> FE
        
        FE --> Raw["Raw distances: 5 features"]
        FE --> Binary["Binary classifications: 5 features"]
        FE --> Agg["Aggregated features:<br/>clf_sum, clf_multiplication,<br/>distance_sums, distance_multiplications"]
        
        Raw --> Features["14-dimensional<br/>feature vector"]
        Binary --> Features
        Agg --> Features
    end
    
    subgraph "Stage 3: Gradient Boosting"
        Features --> LightGBM["LightGBM Classifier<br/>10-fold cross-validation"]
        LightGBM --> Prediction["Binary Prediction<br/>Same Person / Different Person"]
    end
```

**Pipeline Stages:**

1. **Deep Learning Feature Extraction** - Uses `DeepFace.verify()` with five different models to compute similarity distances
2. **Feature Engineering** - Transforms raw distances into a 14-dimensional feature space
3. **Gradient Boosting** - Trains LightGBM to learn optimal decision boundaries

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:30-48](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:247-311]()

## Experimental Setup

### Dataset: LFW (Labeled Faces in the Wild)

The experiments use the standard LFW benchmark with three dataset splits:

| Split | Instances | Purpose |
|-------|-----------|---------|
| `train` | 2,200 pairs | LightGBM training |
| `test` | 1,000 pairs | Final evaluation |
| `10_folds` | 6,000 pairs | 10-fold cross-validation (600 pairs per fold) |

The dataset is loaded using `sklearn.datasets.fetch_lfw_pairs()` and stored locally in the `lfwe/` directory with images saved as JPG files following the naming pattern `{split}/{index}_{1|2}.jpg`.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:154-230]()

### Model Configuration

All experiments use a consistent configuration:

```python
detector_backend = "retinaface"
alignment = True
distance_metric = "euclidean_l2"
expand_percentage = 0
```

The five face recognition models tested are:

- **Facenet** - 128-dimensional embeddings
- **Facenet512** - 512-dimensional embeddings  
- **VGG-Face** - 4096-dimensional embeddings
- **ArcFace** - 512-dimensional embeddings
- **Dlib** - 128-dimensional embeddings

Pre-tuned thresholds for RetinaFace detector:

| Model | Threshold |
|-------|-----------|
| Facenet | 1.0772 |
| Facenet512 | 1.0808 |
| VGG-Face | 1.1952 |
| ArcFace | 1.1602 |
| Dlib | 0.4022 |

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:56-103](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:360-369]()

## Distance Computation Pipeline

```mermaid
graph LR
    subgraph "For Each Face Pair"
        Pair["Face Pair i<br/>lfwe/{task}/{i}_1.jpg<br/>lfwe/{task}/{i}_2.jpg"]
        
        Pair --> Verify["DeepFace.verify()<br/>5 model calls"]
        
        Verify --> Results["Distance Results"]
        
        Results --> CSV["outputs/{task}/{model}_{detector}_{metric}_{alignment}.csv"]
    end
    
    subgraph "Example Outputs"
        CSV1["outputs/train/Facenet_retinaface_euclidean_l2_aligned.csv"]
        CSV2["outputs/train/ArcFace_retinaface_euclidean_l2_aligned.csv"]
        CSV3["outputs/test/VGG-Face_retinaface_euclidean_l2_aligned.csv"]
    end
```

The `calculate_distances()` function iterates through all face pairs in each split and calls `DeepFace.verify()` for each model configuration. Results are cached to CSV files to avoid redundant computation on subsequent runs.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:264-311](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:295-305]()

## Feature Engineering

The raw model distances are transformed into a 14-dimensional feature vector through multiple feature engineering steps:

### Raw Distance Features (5 features)

Direct distance outputs from each model:
- `Facenet` distance
- `Facenet512` distance  
- `VGG-Face` distance
- `ArcFace` distance
- `Dlib` distance

### Binary Classification Features (5 features)

Each model's distance is compared against its pre-tuned threshold to create binary features:

```python
def add_classification_results(df: pd.DataFrame) -> pd.DataFrame:
    for model_name in models:
        df[f"{model_name}_clf"] = 0  # different person
        idx = df[df[model_name] < thresholds[model_name]].index
        df.loc[idx, f"{model_name}_clf"] = 1  # same person
    return df
```

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:528-538]()

### Aggregated Features (4 features)

Ensemble-level features capturing agreement across models:

```python
# Sum of binary classifications
df["clf_sum"] = df["Facenet_clf"] + df["Facenet512_clf"] + ... + df["Dlib_clf"]

# Multiplicative encoding (2^clf values)
df["clf_multiplication"] = 2^Facenet_clf * 2^Facenet512_clf * ... * 2^Dlib_clf

# Sum of raw distances
df["distance_sums"] = df["Facenet"] + df["Facenet512"] + ... + df["Dlib"]

# Product of raw distances
df["distance_multiplications"] = df["Facenet"] * df["Facenet512"] * ... * df["Dlib"]
```

**Feature Ranges:**

| Feature | Range |
|---------|-------|
| `clf_sum` | [0, 5] - Count of models predicting "same person" |
| `clf_multiplication` | [1, 32] - Exponential encoding of agreement pattern |
| `distance_sums` | [1.56, 6.63] - Total distance across all models |
| `distance_multiplications` | [0.001, 3.38] - Combined distance product |

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:548-611](), [boosted/models/boosted_lightface_7.txt:9]()

## LightGBM Training

### Training Configuration

The LightGBM binary classifier is trained with the following hyperparameters:

```python
params = {
    'boosting_type': 'gbdt',
    'objective': 'binary',
    'metric': 'binary_logloss',
    'num_leaves': 31,  # 2^5 - 1
    'learning_rate': 0.01,
    'verbose': -1,
    'max_depth': 5,
}
```

**Training Process:**

```python
lgb_train = lgb.Dataset(
    x_train, y_train, 
    feature_name=feature_names,
    categorical_feature=categorical_features
)

gbm = lgb.train(
    params=params,
    train_set=lgb_train,
    valid_sets=[lgb_train, lgb_val],
    num_boost_round=10000,
    callbacks=[
        lgb.early_stopping(stopping_rounds=500),
        lgb.record_evaluation(evals_result),
    ],
)
```

Categorical features specified: `Facenet_clf`, `Facenet512_clf`, `VGG-Face_clf`, `ArcFace_clf`, `Dlib_clf`

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:882-903](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:966-976]()

### 10-Fold Cross-Validation

```mermaid
graph TB
    Dataset["6,000 validation pairs<br/>10_folds dataset"]
    
    Dataset --> F0["Fold 0: pairs 0-599<br/>Validation"]
    Dataset --> F1["Fold 1: pairs 600-1199<br/>Validation"]
    Dataset --> F2["Fold 2: pairs 1200-1799<br/>Validation"]
    Dataset --> Fdots["..."]
    Dataset --> F9["Fold 9: pairs 5400-5999<br/>Validation"]
    
    Training["2,200 training pairs<br/>Fixed across all folds"]
    
    Training --> M0["Model 0"]
    Training --> M1["Model 1"]
    Training --> M2["Model 2"]
    Training --> Mdots["..."]
    Training --> M9["Model 9"]
    
    F0 --> M0
    F1 --> M1
    F2 --> M2
    Fdots --> Mdots
    F9 --> M9
    
    M0 --> Save0["models/boosted_lightface_0.txt"]
    M1 --> Save1["models/boosted_lightface_1.txt"]
    M2 --> Save2["models/boosted_lightface_2.txt"]
    Mdots --> SaveDots["..."]
    M9 --> Save9["models/boosted_lightface_9.txt"]
    
    M0 --> Val["Validation Scores"]
    M1 --> Val
    M2 --> Val
    Mdots --> Val
    M9 --> Val
    
    Val --> Winner["Select Best Model<br/>Based on Validation Accuracy"]
```

Each of the 10 models is trained on the same 2,200 training pairs but validated on a different 600-pair subset from the 10-folds split. The model with the highest validation accuracy is selected for final test evaluation.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:929-984](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1187-1200]()

## Results

### Accuracy Summary

The 10-fold cross-validation and test results:

| Fold | Train Accuracy | Validation Accuracy | Test Accuracy |
|------|----------------|---------------------|---------------|
| 0 | 99.64% | 98.00% | 99.0% |
| 1 | 99.45% | 98.33% | 99.1% |
| 2 | 99.41% | 98.17% | 99.0% |
| 3 | 99.45% | 98.33% | 99.1% |
| 4 | 99.45% | 98.33% | 99.1% |
| 5 | 99.91% | 98.00% | 98.7% |
| **6** | **99.45%** | **98.50%** | **99.1%** |
| 7 | 99.45% | 98.33% | 99.1% |
| 8 | 99.45% | 98.33% | 99.1% |
| 9 | 99.45% | 98.50% | 99.1% |

**Winner:** Fold 6 model achieved the best validation accuracy (98.50%) and was selected for final evaluation, achieving **99.1% test accuracy**.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1058-1200]()

### Model Selection Strategy

The winner is selected based on validation performance (not test performance) to avoid overfitting:

```python
winner_id = np.argmax(val_score)  # Not np.argmax(test_score)
print(f"overperforming model on validation set is {winner_id}-th one")
print(f"best score: {test_score[winner_id]}")
```

This principled approach ensures the model generalizes to unseen data rather than being tuned to the test set.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1193-1198]()

## Model Artifacts

### Saved Models

Each trained LightGBM model is persisted in LightGBM's native text format:

```
models/
├── boosted_lightface_0.txt
├── boosted_lightface_1.txt
├── boosted_lightface_2.txt
├── ...
└── boosted_lightface_9.txt
```

The model files contain the complete tree ensemble structure, including:
- 14 features with categorical feature specifications
- Decision trees with split features, thresholds, and leaf values
- Training metadata (learning rate, max depth, etc.)

**Model Header Example:**

```
tree
version=v4
num_class=1
num_tree_per_iteration=1
label_index=0
max_feature_idx=13
objective=binary sigmoid:1
feature_names=Facenet Facenet512 VGG-Face ArcFace Dlib Facenet_clf Facenet512_clf VGG-Face_clf ArcFace_clf Dlib_clf clf_sum clf_multiplication distance_sums distance_multiplications
```

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:978](), [boosted/models/boosted_lightface_7.txt:1-9]()

### Model Loading

Pre-trained models can be loaded for inference without retraining:

```python
model_file = f"models/boosted_lightface_{k}.txt"
if os.path.exists(model_file):
    gbm = lgb.Booster(model_file=model_file)
```

The notebook automatically checks for existing model files and skips training if `enforce_training=False`, significantly reducing experiment runtime.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:935-939]()

## Feature Importance Analysis

The notebook includes SHAP (SHapley Additive exPlanations) analysis capabilities to understand which features contribute most to predictions:

```python
import shap
# Feature importance visualization
gbm.feature_importance()
```

While the detailed SHAP plots are generated during execution, the feature importance scores from the trained trees indicate that aggregated features (`clf_sum`, `distance_sums`) and individual model distances all contribute to the final predictions, demonstrating that the ensemble learns complementary patterns across models.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:47](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1254-1256]()

## Reproducibility

The complete experimental pipeline is reproducible with version pinning:

```python
print(f"This experiment is done with pip package of deepface with {DeepFace.__version__} version")
seed = 17  # Random seed for reproducibility
```

All experimental results, model files, and CSV outputs are cached to enable incremental execution and validation of results.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:57](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:78-79]()

## Comparison to Standard Approach

### Standard Face Verification

Individual model with fixed threshold:
```python
result = DeepFace.verify(img1, img2, model_name="ArcFace")
verified = result["distance"] < threshold
```

**Limitation:** Uses only one model; threshold may not generalize across different face pairs.

### Boosted LightFace

Ensemble approach with learned decision boundaries:
```python
distances = [model.verify(img1, img2)["distance"] for model in models]
features = engineer_features(distances)
prediction = lightgbm_model.predict(features)
verified = prediction > 0.5
```

**Advantage:** Learns to weight multiple models based on training data; achieves 99.1% accuracy by combining complementary strengths.

**Sources:** [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:295-306](), [boosted/Perform-Boosting-Experiments-LightGBM.ipynb:1009-1040]()

## Publication

The Boosted LightFace approach is documented in the academic publication:

**Title:** "Boosted LightFace: A Hybrid DNN and GBM Model for Boosted Facial Recognition"

**Authors:** Sefik Ilkin Serengil, Alper Ozpinar

**Journal:** Gazi University Journal of Science, Volume 39, Issue 1, Pages 452-466 (2026)

**DOI:** 10.35378/gujs.1794891

This research demonstrates that combining deep learning with gradient boosting can achieve human-level face verification accuracy by intelligently fusing multiple model predictions.

**Sources:** [CITATION.cff:13-28]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [deepface/models/__init__.py](deepface/models/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides an overview of the development practices, setup procedures, and quality standards for contributors to the DeepFace project. It covers the development environment configuration, code quality requirements, and essential workflows for making changes to the codebase.

For detailed information about specific development aspects, see:
- Testing framework and test execution: [Testing](#9.1)
- Continuous integration and automated workflows: [CI/CD Pipeline](#9.2)
- Contribution process and code style guidelines: [Contributing Guidelines](#9.3)

---

## Development Environment Setup

DeepFace requires Python 3.7 or higher and uses `setuptools` for package management. The project can be installed in development mode to allow real-time testing of code changes.

### Python Version Requirements

The package is configured to support Python 3.7 and above, as specified in [setup.py:35]():

```python
python_requires=">=3.7"
```

### Installing from Source

To set up a development environment, clone the repository and install the package with its dependencies:

```bash
git clone https://github.com/serengil/deepface.git
cd deepface
pip install -e .
```

The `-e` flag installs the package in editable mode, allowing code changes to take effect immediately without reinstallation.

### Core Dependencies

The project's dependencies are managed in [requirements.txt:1-18](), which includes:

| Category | Dependencies | Purpose |
|----------|--------------|---------|
| **Core Libraries** | `numpy>=1.14.0`, `pandas>=0.23.4`, `Pillow>=5.2.0` | Data processing and image handling |
| **Deep Learning** | `tensorflow>=1.9.0`, `keras>=2.2.0` | Neural network frameworks |
| **Computer Vision** | `opencv-python>=4.5.5.64`, `mtcnn>=0.1.0`, `retina-face>=0.0.14` | Image processing and face detection |
| **Web Service** | `Flask>=1.1.2`, `flask_cors>=4.0.1`, `gunicorn>=20.1.0` | REST API functionality |
| **Utilities** | `requests>=2.27.1`, `gdown>=3.10.1`, `tqdm>=4.30.0`, `fire>=0.4.0` | HTTP requests, file downloads, progress bars, CLI |
| **Security** | `lightphe>=0.0.15`, `lightdsa>=0.0.3` | Cryptographic operations |
| **Configuration** | `python-dotenv>=1.0.1` | Environment variable management |

**Sources:** [requirements.txt:1-18](), [setup.py:35]()

---

## Package Configuration

### Package Metadata

The package is configured through [setup.py:13-38]() using `setuptools`. Key configuration elements include:

- **Package Name:** `deepface`
- **Version:** Loaded from `package_info.json`
- **Author:** Sefik Ilkin Serengil
- **License:** MIT
- **Description:** "A Lightweight Face Recognition and Facial Attribute Analysis Framework (Age, Gender, Emotion, Race) for Python"

### Entry Points

The package defines a console script entry point at [setup.py:32-34]():

```python
entry_points={
    "console_scripts": ["deepface = deepface.DeepFace:cli"],
}
```

This creates the `deepface` command-line interface, which calls the `cli` function in the `DeepFace` module.

### Package Discovery

The setup uses `setuptools.find_packages()` at [setup.py:26]() to automatically discover all Python packages in the repository. This includes:
- `deepface` - Core module
- `deepface.models` - Model implementations
- `deepface.modules` - Functional modules
- `deepface.commons` - Shared utilities
- `api` - REST API implementation

**Sources:** [setup.py:13-38](), [setup.py:32-34]()

---

## Code Quality Standards

DeepFace enforces strict code quality standards through automated linting, type checking, and code formatting tools.

### Linting with Pylint

The project requires a pylint score of **10.0** or higher. This is enforced both in the CI pipeline [.github/workflows/tests.yml:42-43]() and in the Makefile [Makefile:8]():

```bash
pylint --fail-under=10 deepface/
```

Pylint checks for:
- Code errors and potential bugs
- Code style violations
- Code complexity issues
- Unused variables and imports
- Documentation completeness

### Type Checking with MyPy

MyPy is used for static type checking to catch type-related errors before runtime. The type check is executed via [.github/workflows/tests.yml:62-63]():

```bash
mypy deepface/
```

The project uses MyPy version 1.14.1 for consistency across environments.

### Code Formatting with Black

Black is the standard code formatter for the project. The CI pipeline includes Black in the linting job [.github/workflows/tests.yml:39](), ensuring consistent code formatting across all contributions.

### Quality Tool Versions

| Tool | Version | Purpose |
|------|---------|---------|
| `pylint` | 2.15.10 | Code linting with score ≥10 requirement |
| `mypy` | 1.14.1 | Static type checking |
| `black` | latest | Code formatting |
| `pytest` | latest | Test execution |
| `pytest-cov` | latest | Coverage reporting |

**Development Workflow: Quality Checks**

```mermaid
graph LR
    Developer["Developer<br/>Makes Code Changes"]
    LocalCheck["Local Quality Check<br/>make lint"]
    
    Pylint["Pylint<br/>Score ≥ 10.0"]
    MyPy["MyPy<br/>Type Check"]
    Black["Black<br/>Format Check"]
    
    LocalTest["Local Tests<br/>make test"]
    
    Commit["Git Commit<br/>& Push"]
    
    Developer --> LocalCheck
    LocalCheck --> Pylint
    LocalCheck --> MyPy
    LocalCheck --> Black
    
    Pylint --> LocalTest
    MyPy --> LocalTest
    Black --> LocalTest
    
    LocalTest --> Commit
    
    Commit --> CI["CI/CD Pipeline<br/>GitHub Actions"]
```

**Sources:** [.github/workflows/tests.yml:42-43](), [.github/workflows/tests.yml:62-63](), [.github/workflows/tests.yml:39](), [Makefile:8]()

---

## Development Commands

The project provides a `Makefile` with common development commands for efficient workflow management.

### Available Make Commands

| Command | Action | Details |
|---------|--------|---------|
| `make test` | Run unit tests | Executes pytest in `tests/unit` directory |
| `make integration-test` | Run integration tests | Executes pytest in `tests/integration` directory |
| `make lint` | Run linters | Executes both pylint and mypy |
| `make coverage` | Generate coverage report | Installs pytest-cov and runs coverage analysis |

### Unit Test Execution

The unit test command is defined at [Makefile:1-2]():

```bash
cd tests/unit && python -m pytest . -s --disable-warnings
```

The `-s` flag enables stdout/stderr output during tests, and `--disable-warnings` suppresses deprecation warnings for cleaner output.

### Linting Execution

The lint command combines both pylint and mypy checks at [Makefile:7-8]():

```bash
python -m pylint deepface/ --fail-under=10 && mypy deepface/
```

This ensures both code quality and type correctness before committing changes.

### Coverage Reporting

The coverage command installs the coverage tool and generates a report at [Makefile:10-11]():

```bash
pip install pytest-cov && cd tests/unit && python -m pytest --cov=deepface
```

This produces a coverage report showing which parts of the codebase are exercised by the test suite.

**Development Command Workflow**

```mermaid
graph TB
    subgraph "Makefile Commands"
        MakeTest["make test<br/>Unit Tests"]
        MakeIntTest["make integration-test<br/>Integration Tests"]
        MakeLint["make lint<br/>Quality Check"]
        MakeCov["make coverage<br/>Coverage Report"]
    end
    
    subgraph "Test Execution"
        UnitDir["tests/unit/<br/>Directory"]
        IntDir["tests/integration/<br/>Directory"]
        Pytest["pytest<br/>Test Runner"]
    end
    
    subgraph "Quality Tools"
        PylintTool["pylint deepface/<br/>--fail-under=10"]
        MyPyTool["mypy deepface/<br/>Type Check"]
    end
    
    subgraph "Coverage Tools"
        PytestCov["pytest-cov<br/>Coverage Plugin"]
        CovReport["Coverage Report<br/>HTML/Terminal"]
    end
    
    MakeTest --> UnitDir
    MakeIntTest --> IntDir
    UnitDir --> Pytest
    IntDir --> Pytest
    
    MakeLint --> PylintTool
    MakeLint --> MyPyTool
    
    MakeCov --> PytestCov
    PytestCov --> UnitDir
    UnitDir --> CovReport
```

**Sources:** [Makefile:1-11]()

---

## CI/CD Integration

The project uses GitHub Actions for continuous integration, automatically running quality checks and tests on every push and pull request. The CI pipeline is defined in [.github/workflows/tests.yml:1-88]() and consists of three sequential jobs:

### CI Pipeline Jobs

1. **Linting Job** ([.github/workflows/tests.yml:24-43]())
   - Runs on Ubuntu with Python 3.8
   - Installs pylint 2.15.10 and black
   - Requires pylint score ≥ 10

2. **Type Check Job** ([.github/workflows/tests.yml:44-63]())
   - Depends on successful linting
   - Installs mypy 1.14.1
   - Performs static type analysis

3. **Unit Tests Job** ([.github/workflows/tests.yml:64-86]())
   - Depends on successful type checking
   - Installs pytest and flask 2.0.2 (for test compatibility)
   - Executes all unit tests with warnings disabled

### Trigger Conditions

The CI pipeline is triggered by changes to specific paths [.github/workflows/tests.yml:5-21]():

- `.github/workflows/tests.yml` - Workflow configuration
- `deepface/**` - Core module changes
- `tests/**` - Test changes
- `api/**` - REST API changes
- `requirements.txt` - Dependency changes
- `.gitignore`, `setup.py` - Configuration changes

**CI/CD Pipeline Architecture**

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["Git Push<br/>to Repository"]
        PR["Pull Request<br/>Created/Updated"]
    end
    
    subgraph "GitHub Actions Workflow"
        PathFilter["Path Filter<br/>deepface/**, tests/**,<br/>api/**, etc."]
        
        Job1["Job 1: Linting<br/>Python 3.8"]
        Job2["Job 2: Type Check<br/>Python 3.8"]
        Job3["Job 3: Unit Tests<br/>Python 3.8"]
    end
    
    subgraph "Linting Steps"
        Setup1["Setup Python 3.8"]
        InstallPylint["Install pylint==2.15.10<br/>Install black"]
        RunPylint["pylint --fail-under=10<br/>deepface/"]
    end
    
    subgraph "Type Check Steps"
        Setup2["Setup Python 3.8"]
        InstallMyPy["Install mypy==1.14.1"]
        RunMyPy["mypy deepface/"]
    end
    
    subgraph "Test Steps"
        Setup3["Setup Python 3.8"]
        InstallPytest["Install pytest<br/>Install flask==2.0.2"]
        RunTests["pytest tests/unit/<br/>-s --disable-warnings"]
    end
    
    Push --> PathFilter
    PR --> PathFilter
    
    PathFilter --> Job1
    Job1 --> Job2
    Job2 --> Job3
    
    Job1 --> Setup1 --> InstallPylint --> RunPylint
    Job2 --> Setup2 --> InstallMyPy --> RunMyPy
    Job3 --> Setup3 --> InstallPytest --> RunTests
```

**Sources:** [.github/workflows/tests.yml:1-88](), [.github/workflows/tests.yml:24-43](), [.github/workflows/tests.yml:44-63](), [.github/workflows/tests.yml:64-86]()

---

## Development Workflow Summary

The typical development workflow for contributing to DeepFace follows these steps:

1. **Environment Setup**
   - Install Python 3.7+
   - Clone repository
   - Install in development mode: `pip install -e .`

2. **Make Code Changes**
   - Implement features or fixes
   - Follow existing code patterns
   - Add type hints for new functions

3. **Local Quality Checks**
   - Run `make lint` to verify code quality
   - Fix any pylint or mypy issues
   - Ensure score remains ≥ 10

4. **Local Testing**
   - Run `make test` for unit tests
   - Run `make integration-test` for integration tests
   - Run `make coverage` to check test coverage

5. **Commit and Push**
   - Commit changes with descriptive messages
   - Push to GitHub
   - CI pipeline automatically runs all checks

6. **Pull Request Review**
   - Create pull request if all checks pass
   - Address reviewer feedback
   - Merge after approval

**Complete Development Cycle**

```mermaid
graph TB
    Start["Start Development"]
    
    Setup["Setup Environment<br/>pip install -e ."]
    
    Code["Write Code<br/>Add Features/Fixes"]
    
    TypeHints["Add Type Hints<br/>for MyPy"]
    
    LocalLint["Run make lint<br/>pylint + mypy"]
    
    LocalTest["Run make test<br/>Unit Tests"]
    
    Coverage["Run make coverage<br/>Check Coverage"]
    
    Fix["Fix Issues"]
    
    Commit["Git Commit<br/>& Push"]
    
    CI["CI Pipeline<br/>GitHub Actions"]
    
    CILint["CI: Linting Job<br/>pylint ≥ 10"]
    CIType["CI: Type Check Job<br/>mypy analysis"]
    CITest["CI: Unit Tests Job<br/>pytest execution"]
    
    Pass{"All Checks<br/>Pass?"}
    
    PR["Create Pull Request"]
    
    Review["Code Review"]
    
    Merge["Merge to Main"]
    
    Start --> Setup
    Setup --> Code
    Code --> TypeHints
    TypeHints --> LocalLint
    
    LocalLint --> Fix
    LocalLint --> LocalTest
    
    LocalTest --> Fix
    LocalTest --> Coverage
    
    Coverage --> Fix
    Coverage --> Commit
    
    Commit --> CI
    CI --> CILint
    CILint --> CIType
    CIType --> CITest
    CITest --> Pass
    
    Pass -->|No| Fix
    Pass -->|Yes| PR
    
    PR --> Review
    Review --> Fix
    Review --> Merge
```

**Sources:** [setup.py:35](), [Makefile:1-11](), [.github/workflows/tests.yml:1-88]()

---

## Tool Integration and Configuration

### Dependency Installation Strategy

The CI pipeline and local development use different Flask versions for compatibility:

- **CI Tests:** Flask 2.0.2 with Werkzeug 2.0.2 ([.github/workflows/tests.yml:81]())
  - Required for form data handling in test suite
  - Prevents errors with file uploads in Flask 3

- **Production:** Flask ≥1.1.2 ([requirements.txt:10]())
  - Latest stable version for production deployments

### Python Version Strategy

All CI jobs use Python 3.8 ([.github/workflows/tests.yml:28,49,69]()), providing a balance between:
- Modern Python features
- Broad compatibility (package supports Python ≥3.7)
- Stable test environment

**Sources:** [.github/workflows/tests.yml:81](), [requirements.txt:10](), [.github/workflows/tests.yml:28,49,69]()

---

## Package Models Directory

The package includes a `deepface/models/` directory for model implementations. This directory is automatically discovered by `setuptools.find_packages()` and contains model architecture definitions for face detection, recognition, and demographic analysis.

The `__init__.py` file ([deepface/models/__init__.py:1]()) is intentionally empty, serving only to mark the directory as a Python package.

**Sources:** [deepface/models/__init__.py:1](), [setup.py:26]()

---

## Summary

DeepFace maintains high code quality through:

- **Automated Quality Enforcement:** Pylint score ≥10, MyPy type checking, Black formatting
- **Comprehensive Testing:** Unit and integration test suites with pytest
- **CI/CD Pipeline:** Three-stage GitHub Actions workflow (lint → type-check → test)
- **Development Tools:** Makefile commands for common tasks
- **Version Control:** Specific tool versions for reproducibility

For implementation details, see:
- [Testing](#9.1) for test framework and coverage
- [CI/CD Pipeline](#9.2) for GitHub Actions configuration
- [Contributing Guidelines](#9.3) for code style and contribution process

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [deepface/models/__init__.py](deepface/models/__init__.py)
- [deepface/models/face_detection/Ssd.py](deepface/models/face_detection/Ssd.py)
- [deepface/modules/preprocessing.py](deepface/modules/preprocessing.py)
- [experiments/distance-to-confidence.ipynb](experiments/distance-to-confidence.ipynb)

</details>



This page documents the testing framework and methodologies used in the DeepFace repository. The testing system ensures that core functionality works as expected, preventing regressions and ensuring reliability of facial recognition, verification, and analysis features.

For information about contributing to the project, including pull request guidelines, see [Contributing Guidelines](#7.2).

## Testing Architecture

DeepFace uses pytest as its testing framework, with test files organized according to the main API functions they validate. The tests systematically cover the core functions, models, and detectors.

### Test Structure Diagram

```mermaid
graph TD
    subgraph "Core DeepFace API"
        DF["DeepFace Module"] --> verify["DeepFace.verify()"]
        DF --> find["DeepFace.find()"]
        DF --> represent["DeepFace.represent()"]
        DF --> analyze["DeepFace.analyze()"]
        DF --> extract["DeepFace.extract_faces()"]
        DF --> stream["DeepFace.stream()"]
    end
    
    subgraph "Test Files"
        test_verify["test_verify.py"] --> verify
        test_extract["test_extract_faces.py"] --> extract
        test_find["test_find.py"] --> find
    end
    
    subgraph "Test Infrastructure"
        pytest["pytest"] --> test_verify
        pytest --> test_extract
        pytest --> test_find
        
        GH["GitHub Actions Workflow"] --> pytest
        makefile["Makefile Commands"] --> pytest
    end
```

Sources: [.github/workflows/tests.yml](), [tests/test_verify.py](), [tests/test_extract_faces.py](), [tests/test_find.py]()

## Running Tests

There are multiple ways to run the tests in the DeepFace repository:

### Using Makefile

The repository includes a Makefile with testing commands:

| Command | Purpose |
|---------|---------|
| `make test` | Run all tests |
| `make lint` | Run linting checks using pylint |
| `make coverage` | Run tests with coverage reporting |

Sources: [Makefile:1-8]()

### Using pytest directly

You can also run pytest directly in the tests directory:

```bash
cd tests
python -m pytest . -s --disable-warnings
```

### CI/CD Integration

Tests run automatically in GitHub Actions when changes are pushed or pull requests are created. The workflow is defined in `.github/workflows/tests.yml` and includes both unit tests and linting.

### Test Execution Flow

```mermaid
flowchart TD
    dev["Developer"]
    
    subgraph "Local Testing"
        make["make test"] --> pytest_local["cd tests && pytest"]
        direct["Direct pytest execution"] --> pytest_local
    end
    
    subgraph "CI Testing"
        push["Push to GitHub"]
        workflow["GitHub Actions Workflow"]
        unit["Unit Tests Job"]
        lint["Linting Job"]
    end
    
    dev -->|runs| make
    dev -->|runs| direct
    dev -->|performs| push
    push --> workflow
    workflow --> unit
    unit --> lint
    
    unit -->|runs| pytest_ci["python -m pytest . -s --disable-warnings"]
    lint -->|runs| pylint["pylint --fail-under=10 deepface/"]
```

Sources: [.github/workflows/tests.yml:23-72](), [Makefile:1-8]()

## Key Test Categories

The test suite is divided into several categories, each focused on a specific functionality of the DeepFace library.

### Verification Tests

The verification tests in `test_verify.py` validate the `DeepFace.verify()` function, which compares two faces to determine if they belong to the same person.

| Test Function | Purpose |
|---------------|---------|
| `test_different_facial_recognition_models` | Tests verification across models (VGG-Face, Facenet, ArcFace, etc.) and metrics |
| `test_different_face_detectors` | Tests verification with different detector backends (OpenCV, MTCNN) |
| `test_verify_for_preloaded_image` | Tests verification with pre-loaded images instead of file paths |
| `test_verify_for_precalculated_embeddings` | Tests verification using pre-calculated face embeddings |
| `test_verify_with_precalculated_embeddings_for_incorrect_model` | Tests error handling for model/embedding dimension mismatch |
| `test_verify_for_broken_embeddings` | Tests error handling for invalid embedding data types |

Sources: [tests/test_verify.py:16-190]()

### Face Extraction Tests

The face extraction tests in `test_extract_faces.py` validate the `DeepFace.extract_faces()` function, which detects and extracts faces from images.

| Test Function | Purpose |
|---------------|---------|
| `test_different_detectors` | Tests face extraction with different detector backends |
| `test_backends_for_enforced_detection_with_non_facial_inputs` | Tests error handling when no face is detected and detection is enforced |
| `test_backends_for_not_enforced_detection_with_non_facial_inputs` | Tests behavior when no face is detected but enforcement is disabled |
| `test_facial_coordinates_are_in_borders` | Tests that detected facial coordinates remain within image boundaries |
| `test_file_types_while_loading_base64` | Tests validation of base64 encoded images |

Sources: [tests/test_extract_faces.py:19-149]()

### Find Tests

The find tests in `test_find.py` validate the `DeepFace.find()` function, which searches for matching faces in a database.

| Test Function | Purpose |
|---------------|---------|
| `test_find_with_exact_path` | Tests finding faces using exact file paths |
| `test_find_with_array_input` | Tests finding faces using array inputs (loaded images) |
| `test_find_with_extracted_faces` | Tests finding using previously extracted faces |
| `test_filetype_for_find` | Tests file type validation for database images |
| `test_find_without_refresh_database` | Tests finding without refreshing the database cache |

Sources: [tests/test_find.py:20-164]()

## Test Implementation Details

### Model and Detector Coverage

The tests cover multiple models and detectors:

```python
# From test_verify.py
models = ["VGG-Face", "Facenet", "Facenet512", "ArcFace", "GhostFaceNet"]
metrics = ["cosine", "euclidean", "euclidean_l2", "angular"]
detectors = ["opencv", "mtcnn"]
```

This ensures comprehensive testing across different recognition models, distance metrics, and detector backends.

Sources: [tests/test_verify.py:11-13]()

### Accuracy Verification

Tests for facial recognition models check against a baseline accuracy metric:

```python
expected_coverage = 97.53  # human level accuracy on LFW
coverage_score = (100 * successful_tests) / (successful_tests + unsuccessful_tests)
assert (
    coverage_score > expected_coverage
), f"⛔ facial recognition models test failed with {coverage_score} score"
```

This ensures that the models maintain human-level performance on facial recognition tasks.

Sources: [tests/test_verify.py:30-70]()

### Response Format Validation

Tests for API functions verify the structure and content of response objects:

```python
# Test verify for different detector backends
def test_different_face_detectors():
    for detector in detectors:
        res = DeepFace.verify("dataset/img1.jpg", "dataset/img2.jpg", detector_backend=detector)
        assert isinstance(res, dict)
        assert "verified" in res.keys()
        assert res["verified"] in [True, False]
        assert "distance" in res.keys()
        assert "threshold" in res.keys()
        # ...additional assertions
```

This ensures that response formats remain consistent, which is crucial for API stability.

Sources: [tests/test_verify.py:75-97]()

### Error Handling

Tests validate that appropriate errors are raised for invalid inputs:

```python
with pytest.raises(
    ValueError,
    match="embeddings of Facenet should have 128 dimensions, but 1-th image has 4096 dimensions input",
):
    _ = DeepFace.verify(
        img1_path=img1_embedding, img2_path=img2_embedding, model_name="Facenet", silent=True
    )
```

This ensures proper error handling and meaningful error messages for API users.

Sources: [tests/test_verify.py:154-160]()

## CI/CD Configuration

The GitHub Actions workflow configuration in `.github/workflows/tests.yml` defines how tests run in CI:

```yaml
jobs:
  unit-tests:
    runs-on: ubuntu-latest
    strategy:
      matrix:
        python-version: [3.8]

    steps:
    - uses: actions/checkout@v4
    - name: Set up Python ${{ matrix.python-version }}
      # ...setup steps
    - name: Test with pytest
      run: |
        cd tests
        python -m pytest . -s --disable-warnings
  
  linting:
    needs: unit-tests
    # ...linting configuration
```

The workflow runs tests on Python 3.8 and performs linting with pylint, ensuring both functional correctness and code quality.

Sources: [.github/workflows/tests.yml:23-72]()

## Test Dataset

Tests use a set of images in the `tests/dataset/` directory, including:
- Reference facial images (img1.jpg, img2.jpg, etc.)
- Images with multiple faces (selfie-many-people.jpg)
- Images with different file formats for testing format handling

This dataset provides consistent test inputs for reproducible test results.

Sources: [tests/test_extract_faces.py:122-125](), [tests/test_verify.py:17-29]()

## Adding New Tests

When adding new functionality to DeepFace, follow these guidelines for creating tests:

1. **Choose the appropriate test file** based on the functionality you're testing
2. **Follow the existing test patterns** for consistency
3. **Test both normal operation and edge cases**
4. **Verify error handling** for invalid inputs
5. **Run tests locally** before submitting a pull request

## Coverage Reporting

To measure test coverage, run:

```bash
make coverage
```

This generates a coverage report showing which parts of the codebase are covered by tests, helping identify areas that need additional testing.

Sources: [Makefile:7-8]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [Makefile](Makefile)
- [deepface/models/__init__.py](deepface/models/__init__.py)

</details>



This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for the DeepFace project. The CI/CD system automates testing, linting, and code quality checks to ensure code reliability and maintainability.

For information about the testing framework and test organization, see [Testing](#7.1). For details about development environment setup and contribution workflows, see [Contributing Guidelines](#7.3).

## Overview

The DeepFace project uses GitHub Actions as its primary CI/CD platform, with supplementary local development tools provided through a Makefile. The pipeline ensures code quality through automated testing and linting on every push and pull request.

## Workflow Architecture

The CI/CD system consists of two main components: the GitHub Actions workflow and local development tools.

### GitHub Actions Workflow Structure

```mermaid
graph TD
    subgraph "Trigger Events"
        PUSH["push events"]
        PR["pull_request events"]
    end
    
    subgraph "Path Filters"
        PATHS["Monitored Paths"]
        PATHS --> GW[".github/workflows/tests.yml"]
        PATHS --> DF["deepface/**"]
        PATHS --> TESTS["tests/**"]
        PATHS --> API["api/**"]
        PATHS --> REQ["requirements.txt"]
        PATHS --> GI[".gitignore"]
        PATHS --> SETUP["setup.py"]
    end
    
    subgraph "CI Pipeline Jobs"
        UT["unit-tests"]
        LINT["linting"]
    end
    
    subgraph "Job Dependencies"
        UT --> LINT
    end
    
    subgraph "Environment"
        OS["ubuntu-latest"]
        PY["python-version: 3.8"]
    end
    
    PUSH --> PATHS
    PR --> PATHS
    PATHS --> UT
    UT --> LINT
    UT --> OS
    UT --> PY
    LINT --> OS
    LINT --> PY
```

**CI/CD Workflow Dependencies and Job Flow**

Sources: [.github/workflows/tests.yml:1-72]()

### Local Development Integration

```mermaid
graph LR
    subgraph "Local Development Commands"
        MAKE["Makefile"]
        MAKE --> TEST["make test"]
        MAKE --> LINT_LOCAL["make lint"]
        MAKE --> COV["make coverage"]
    end
    
    subgraph "CI Pipeline Mapping"
        TEST --> PYTEST["pytest execution"]
        LINT_LOCAL --> PYLINT["pylint execution"]
        COV --> PYTEST_COV["pytest-cov"]
    end
    
    subgraph "CI Jobs"
        PYTEST --> UT_JOB["unit-tests job"]
        PYLINT --> LINT_JOB["linting job"]
    end
```

**Local Development to CI Pipeline Mapping**

Sources: [Makefile:1-8](), [.github/workflows/tests.yml:44-71]()

## Workflow Triggers and Path Monitoring

The CI/CD pipeline is triggered by specific events and monitors critical project paths to optimize build performance.

### Trigger Configuration

| Trigger Type | Monitored Paths | Purpose |
|--------------|----------------|---------|
| `push` | Core application files | Validates main branch changes |
| `pull_request` | Core application files | Validates proposed changes |

### Monitored File Paths

The workflow monitors changes to these specific paths to determine if a build should be triggered:

- **Workflow Configuration**: [.github/workflows/tests.yml:6,15]()
- **Core Library**: [deepface/**:7,16]()
- **Test Suite**: [tests/**:8,17]()
- **API Layer**: [api/**:9,18]()
- **Dependencies**: [requirements.txt:10,19]()
- **Git Configuration**: [.gitignore:11,20]()
- **Package Setup**: [setup.py:12,21]()

Sources: [.github/workflows/tests.yml:3-21]()

## Testing Pipeline

The `unit-tests` job executes the comprehensive test suite using pytest.

### Test Job Configuration

```mermaid
graph TD
    subgraph "unit-tests Job"
        ENV["ubuntu-latest + python-3.8"]
        CHECKOUT["actions/checkout@v4"]
        SETUP["actions/setup-python@v5"]
        DEPS["Install Dependencies"]
        RUN["Execute Tests"]
    end
    
    subgraph "Dependency Installation"
        DEPS --> PIP["pip install --upgrade pip"]
        DEPS --> PYTEST_INSTALL["pip install pytest"]
        DEPS --> FLASK["pip install Werkzeug==2.0.2 flask==2.0.2"]
        DEPS --> PROJECT["pip install ."]
    end
    
    subgraph "Test Execution"
        RUN --> CD["cd tests"]
        RUN --> PYTEST_RUN["python -m pytest . -s --disable-warnings"]
    end
    
    CHECKOUT --> SETUP
    SETUP --> DEPS
    DEPS --> RUN
```

**Testing Pipeline Job Structure**

### Key Testing Configurations

- **Python Version**: Fixed to 3.8 for consistency [.github/workflows/tests.yml:28]()
- **Flask Compatibility**: Uses pinned versions to avoid form data issues [.github/workflows/tests.yml:40-41]()
- **Test Discovery**: Executes all tests in the `tests/` directory [.github/workflows/tests.yml:46-47]()
- **Output Options**: Uses `-s` flag for output and `--disable-warnings` for cleaner logs [.github/workflows/tests.yml:47]()

Sources: [.github/workflows/tests.yml:24-47]()

## Linting Pipeline

The `linting` job enforces code quality standards using pylint and black formatters.

### Linting Job Structure

```mermaid
graph TD
    subgraph "linting Job Dependencies"
        UT_SUCCESS["unit-tests job success"]
        UT_SUCCESS --> LINT_START["linting job starts"]
    end
    
    subgraph "Linting Tools Installation"
        LINT_START --> LINT_DEPS["Install Linting Dependencies"]
        LINT_DEPS --> PYLINT_INSTALL["pip install pylint==3.0.2"]
        LINT_DEPS --> BLACK_INSTALL["pip install black"]
        LINT_DEPS --> PROJECT_INSTALL["pip install ."]
    end
    
    subgraph "Code Quality Checks"
        PROJECT_INSTALL --> PYLINT_RUN["pylint --fail-under=10 deepface/"]
    end
```

**Linting Pipeline with Job Dependencies**

### Linting Configuration

- **Job Dependency**: Requires successful completion of `unit-tests` [.github/workflows/tests.yml:49]()
- **Quality Threshold**: Pylint score must be ≥ 10.0 to pass [.github/workflows/tests.yml:71]()
- **Scope**: Only lints the core `deepface/` module [.github/workflows/tests.yml:71]()
- **Tool Versions**: Uses pinned pylint version 3.0.2 for consistency [.github/workflows/tests.yml:65]()

Sources: [.github/workflows/tests.yml:48-72]()

## Local Development Commands

The Makefile provides local equivalents of CI pipeline operations for development workflows.

### Available Commands

| Command | Purpose | CI Equivalent |
|---------|---------|---------------|
| `make test` | Run full test suite locally | `unit-tests` job |
| `make lint` | Run pylint quality checks | `linting` job |
| `make coverage` | Generate test coverage reports | Extended testing |

### Command Implementation

```mermaid
graph LR
    subgraph "Makefile Commands"
        MT["make test"]
        ML["make lint"]
        MC["make coverage"]
    end
    
    subgraph "Command Execution"
        MT --> PYTEST_LOCAL["cd tests && python -m pytest . -s --disable-warnings"]
        ML --> PYLINT_LOCAL["python -m pylint deepface/ --fail-under=10"]
        MC --> COV_INSTALL["pip install pytest-cov"]
        MC --> COV_RUN["cd tests && python -m pytest --cov=deepface"]
    end
    
    subgraph "CI Pipeline Mapping"
        PYTEST_LOCAL --> CI_TEST["Matches CI unit-tests"]
        PYLINT_LOCAL --> CI_LINT["Matches CI linting"]
        COV_RUN --> EXT["Extended CI functionality"]
    end
```

**Local Development Command Structure**

The local commands mirror the CI pipeline configuration to ensure development-production parity:

- **Test Command**: [Makefile:1-2]() matches [.github/workflows/tests.yml:46-47]()
- **Lint Command**: [Makefile:4-5]() matches [.github/workflows/tests.yml:71]()
- **Coverage Command**: [Makefile:7-8]() extends CI with coverage reporting

Sources: [Makefile:1-8](), [.github/workflows/tests.yml:46-47,71]()

## Pipeline Quality Gates

The CI/CD system enforces several quality gates to maintain code standards:

### Required Checks

1. **Test Coverage**: All tests must pass without errors
2. **Code Quality**: Pylint score must meet minimum threshold of 10.0
3. **Dependency Compatibility**: Specific version constraints for Flask ecosystem
4. **Sequential Execution**: Linting only runs after successful testing

### Failure Conditions

- Any test failure in pytest execution
- Pylint score below 10.0 threshold
- Dependency installation failures
- Code formatting issues (when black is integrated)

This CI/CD configuration ensures consistent code quality and prevents regressions while maintaining efficient build times through targeted path monitoring and sequential job execution.

Sources: [.github/workflows/tests.yml:1-72](), [Makefile:1-8]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/tests.yml](.github/workflows/tests.yml)
- [.vscode/settings.json](.vscode/settings.json)
- [Makefile](Makefile)
- [deepface/models/__init__.py](deepface/models/__init__.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides instructions for contributing to the DeepFace project. Whether you're fixing bugs, adding features, or improving documentation, these guidelines will help ensure your contributions are effective and can be smoothly integrated.

For information about testing procedures specifically, see [Testing](#7.1).

## Development Setup

Setting up your development environment is the first step for contributing to DeepFace.

```bash
# Fork the repository on GitHub first, then:
git clone https://github.com/YOUR-USERNAME/deepface.git
cd deepface

# Install the package in development mode
pip install -e .

# Install development dependencies
pip install pytest pytest-cov pylint black
```

Sources: [Makefile]()

## Contribution Workflow

The following diagram illustrates the overall process for contributing to DeepFace:

```mermaid
graph TD
    A["Contribution to DeepFace"] --> B["Fork Repository"]
    B --> C["Clone Locally"]
    C --> D["Install in Dev Mode"]
    D --> E["Create Feature Branch"]
    E --> F["Make Changes"]
    F --> G["Run Tests: make test"]
    G --> H["Run Linting: make lint"]
    H --> I["Tests & Linting Pass?"]
    I -->|"No"| F
    I -->|"Yes"| J["Commit Changes"]
    J --> K["Push to Fork"]
    K --> L["Create Pull Request"]
    L --> M["CI Tests Run"]
    M --> N["CI Passes?"]
    N -->|"No"| F
    N -->|"Yes"| O["Maintainer Review"]
    O --> P["Changes Requested?"]
    P -->|"Yes"| F
    P -->|"No"| Q["Merge PR"]
```

Sources: [.github/workflows/tests.yml](), [Makefile]()

## Code Quality Standards

DeepFace maintains code quality using automated tools:

| Tool | Purpose | Requirement |
|------|---------|-------------|
| pylint | Code quality analysis | Minimum score: 10 |
| black | Code formatting | Auto-format code |
| pytest | Test execution | All tests must pass |

Run these checks locally before submitting your PR:

```bash
# Check code quality with pylint
make lint
# or directly:
python -m pylint deepface/ --fail-under=10

# Run tests
make test
# or directly:
cd tests && python -m pytest . -s --disable-warnings

# Check test coverage
make coverage
# or directly:
cd tests && python -m pytest --cov=deepface
```

Sources: [Makefile:1-7](), [.github/workflows/tests.yml:69-71]()

## Continuous Integration

DeepFace uses GitHub Actions to automatically validate all contributions:

```mermaid
graph TD
    A[".github/workflows/tests.yml"] --> B["Triggered on PR or Push"]
    B --> C["Run unit-tests job"]
    C --> D["Setup Python 3.8"]
    D --> E["Install Dependencies"]
    E --> F["Run pytest in tests/"]
    F --> G["Tests Pass?"]
    G -->|"Yes"| H["Run linting job"]
    G -->|"No"| Z["Workflow Fails"]
    
    H --> I["Setup Python 3.8"]
    I --> J["Install pylint & black"]
    J --> K["Run pylint with --fail-under=10"]
    K --> L["Linting Score >= 10?"]
    L -->|"Yes"| M["Workflow Succeeds"]
    L -->|"No"| Z
```

The CI workflow is triggered when changes are made to:
- `.github/workflows/tests.yml`
- `deepface/**`
- `tests/**`
- `api/**`
- `requirements.txt`
- `.gitignore`
- `setup.py`

Sources: [.github/workflows/tests.yml:3-21](), [.github/workflows/tests.yml:23-71]()

## Repository Structure

Understanding the repository structure helps direct your contributions appropriately:

```mermaid
graph TD
    A["DeepFace Repository"] --> B["deepface/ Package"]
    A --> C["tests/ Directory"]
    A --> D["api/ Directory"]
    
    B --> B1["deepface/models/"]
    B1 --> B1a["Face Detector Models"]
    B1 --> B1b["Face Recognition Models"]
    B1 --> B1c["Demographic Models"]
    
    B --> B2["deepface/commons/"]
    B --> B3["deepface/DeepFace.py"]
    B3 --> B3a["verify()"]
    B3 --> B3b["find()"]
    B3 --> B3c["represent()"]
    B3 --> B3d["analyze()"]
    B3 --> B3e["stream()"]
    B3 --> B3f["extract_faces()"]
    
    C --> C1["Unit Tests"]
    C --> C2["Integration Tests"]
    
    D --> D1["REST API Implementation"]
```

Sources: [deepface/models/__init__.py]()

## Issue Reporting

Before submitting code, consider creating an issue to discuss significant changes.

### Bug Reports

When reporting bugs, use the bug report template (`.github/ISSUE_TEMPLATE/01-report-bug.yaml`) and provide:

1. DeepFace version (`python -c "import deepface; print(deepface.__version__)"`)
2. Python version (`python --version`)
3. Operating system details
4. Dependencies list (`pip freeze`)
5. A minimal code example that reproduces the issue
6. Error messages
7. Expected vs. actual behavior

### Feature Requests

For feature requests, use the feature request template (`.github/ISSUE_TEMPLATE/02-request-feature.yaml`) and:

1. Clearly describe what the proposed feature would do
2. Explain why this feature would be useful
3. Provide context or examples if possible

### Documentation Improvements

For documentation changes, use the documentation template (`.github/ISSUE_TEMPLATE/03-documentation.yaml`) and specify:

1. What documentation needs to be added or modified
2. The suggested changes
3. Why the improvement is necessary

Sources: [.github/ISSUE_TEMPLATE/01-report-bug.yaml](), [.github/ISSUE_TEMPLATE/02-request-feature.yaml](), [.github/ISSUE_TEMPLATE/03-documentation.yaml]()

## Issue and PR Process Diagram

```mermaid
graph TD
    A["Identify Issue/Feature"] --> B["Check Existing Issues"]
    B --> C{"Issue Exists?"}
    C -->|"Yes"| D["Comment on Existing Issue"]
    C -->|"No"| E["Create New Issue"]
    
    E --> F["Select Template"]
    F --> G1["Bug Report"]
    F --> G2["Feature Request"]
    F --> G3["Documentation"]
    
    G1 --> H["Issue Created"]
    G2 --> H
    G3 --> H
    
    H --> I["Fork Repository"]
    I --> J["Create Branch"]
    J --> K["Implement Changes"]
    K --> L["Run Tests & Lint"]
    L --> M["Create Pull Request"]
    M --> N["CI Checks Run"]
    N --> O["Code Review"]
    O --> P["PR Merged"]
```

Sources: [.github/ISSUE_TEMPLATE/01-report-bug.yaml](), [.github/workflows/tests.yml]()

## Pull Request Guidelines

When submitting a pull request:

1. **Reference Issues**: Link to any relevant issues your PR addresses
2. **Keep PRs Focused**: Each PR should address a single concern
3. **Include Tests**: Add tests for new features or bug fixes
4. **Update Documentation**: Keep documentation in sync with code changes
5. **Follow Code Style**: Ensure code passes linting checks
6. **Explain Changes**: Provide a clear description of what your PR does

The maintainers will review your PR and may request changes before merging.

## Documentation Standards

When contributing documentation:

1. Use clear, concise language
2. Provide code examples where appropriate
3. Update docstrings for any new or modified functions
4. Ensure documentation is accessible to both beginners and experienced users

## Common Contribution Areas

The most valuable contributions to DeepFace typically include:

1. Bug fixes for existing functionality
2. Performance improvements
3. Documentation enhancements
4. New face detection or recognition models
5. Additional feature implementations
6. Test coverage improvements

Sources: [.github/workflows/tests.yml](), [.github/ISSUE_TEMPLATE/01-report-bug.yaml]()