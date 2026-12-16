<!-- source: DeepWiki mcp.deepwiki.com · repo serengil/deepface · page 1 Overview · fetched 2026-11-19 -->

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

