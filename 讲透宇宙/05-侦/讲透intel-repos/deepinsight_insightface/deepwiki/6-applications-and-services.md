<!-- source: DeepWiki mcp.deepwiki.com · repo deepinsight/insightface · page 6 Applications and Services · fetched 2026-11-19 -->

# Applications and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [detection/scrfd/README.md](detection/scrfd/README.md)
- [web-demos/README.md](web-demos/README.md)
- [web-demos/swapping_discord/README.md](web-demos/swapping_discord/README.md)

</details>



This page documents the applications and services built using InsightFace, including web demonstrations, Discord bots, mobile applications, and third-party integrations. These applications serve as practical implementations of the core face analysis algorithms and provide user-friendly interfaces for face detection, recognition, and swapping capabilities.

For information about the underlying algorithms and models, see [Face Recognition Methods](#2). For details about the Python package APIs, see [Python Package](#5).

## Overview

InsightFace applications and services are designed to make face analysis capabilities accessible to end users through various interfaces. The main categories include web-based demonstrations, Discord bot services, mobile applications, and third-party platform integrations.

```mermaid
graph TB
    subgraph "User Interfaces"
        WEB["Web Demos<br/>demo.insightface.ai"]
        DISCORD["Picsi.AI Discord Bot<br/>Face Swapping Service"]
        MOBILE["Mobile Applications<br/>Android/iOS Demos"]
        THIRD["Third-party Integrations<br/>TensorRT, ONNX, etc."]
    end
    
    subgraph "Core Services"
        DETECTION["Face Detection Service<br/>SCRFD Models"]
        RECOGNITION["Face Recognition Service<br/>ArcFace Models"]
        SWAPPING["Face Swapping Service<br/>INSwapper Models"]
        ALIGNMENT["Face Alignment Service<br/>Landmark Detection"]
    end
    
    subgraph "Infrastructure"
        MODELS["Model Zoo<br/>Pre-trained Models"]
        API["REST APIs<br/>HTTP Endpoints"]
        QUEUE["Queue System<br/>Request Management"]
    end
    
    WEB --> DETECTION
    WEB --> RECOGNITION
    WEB --> SWAPPING
    
    DISCORD --> SWAPPING
    DISCORD --> ALIGNMENT
    DISCORD --> QUEUE
    
    MOBILE --> DETECTION
    MOBILE --> RECOGNITION
    
    THIRD --> MODELS
    THIRD --> API
    
    DETECTION --> MODELS
    RECOGNITION --> MODELS
    SWAPPING --> MODELS
    ALIGNMENT --> MODELS
```

**Sources:** [README.md:56-57](), [web-demos/README.md:1-19](), [web-demos/swapping_discord/README.md:1-234]()

## Web Demonstrations

InsightFace provides several web-based demonstrations accessible through `demo.insightface.ai` that showcase different face analysis capabilities. These demos serve as public showcases and testing interfaces for the core algorithms.

### Available Web Services

The web demonstration platform includes three main services:

| Service | URL | Functionality |
|---------|-----|---------------|
| Face Localization | `http://demo.insightface.ai:7007/` | Face detection and landmark localization |
| Face Recognition | `http://demo.insightface.ai:7008/` | Identity matching and verification |
| Face Swapping | `http://demo.insightface.ai:7009/` | Real-time face replacement |

```mermaid
graph LR
    subgraph "Web Demo Architecture"
        USER["User Browser"]
        FRONTEND["Frontend Interface<br/>HTML/JavaScript"]
        BACKEND["Backend Services<br/>HTTP API"]
        MODELS["Model Inference<br/>ONNX/PyTorch"]
    end
    
    subgraph "Service Endpoints"
        DETECT_API["Face Detection API<br/>:7007"]
        RECOG_API["Face Recognition API<br/>:7008"]
        SWAP_API["Face Swapping API<br/>:7009"]
    end
    
    USER --> FRONTEND
    FRONTEND --> BACKEND
    BACKEND --> DETECT_API
    BACKEND --> RECOG_API
    BACKEND --> SWAP_API
    
    DETECT_API --> MODELS
    RECOG_API --> MODELS
    SWAP_API --> MODELS
```

**Sources:** [README.md:56](), [web-demos/README.md:14-18]()

## Picsi.AI Discord Bot

The Picsi.AI Discord Bot represents the most advanced face swapping service in the InsightFace ecosystem. It integrates the latest `inswapper_cyn` and `inswapper_dax` models and provides a comprehensive set of Discord slash commands for face manipulation.

### Bot Command Structure

The Discord bot implements a command-based interface using Discord's slash command system:

```mermaid
graph TB
    subgraph "Discord Bot Commands"
        SAVEID["/saveid<br/>Upload and register ID"]
        SETID["/setid<br/>Set default identity"]
        LISTID["/listid<br/>List registered IDs"]
        DELID["/delid<br/>Delete specific ID"]
        DELALL["/delall<br/>Delete all IDs"]
        SWAPID["/swapid<br/>Perform face swap"]
    end
    
    subgraph "Context Menu Actions"
        INSWAPPER["Apps/INSwapper<br/>Context menu swap"]
    end
    
    subgraph "Advanced Features"
        HIFIDELITY["HiFidelity Mode<br/>-f flag"]
        SHARPEN["Sharpen Option<br/>-s flag"]
        OLDIFY["Oldification<br/>--oldify flag"]
        MIXING["ID Mixing<br/>+ operator"]
    end
    
    SAVEID --> SETID
    SETID --> SWAPID
    SETID --> INSWAPPER
    SWAPID --> HIFIDELITY
    SWAPID --> SHARPEN
    SWAPID --> OLDIFY
    SWAPID --> MIXING
    
    LISTID --> DELID
    DELID --> DELALL
```

**Sources:** [web-demos/swapping_discord/README.md:122-158](), [web-demos/swapping_discord/README.md:17-25]()

### Service Architecture

The Discord bot implements a queue-based processing system to handle concurrent requests:

```mermaid
graph TB
    subgraph "Discord Bot Service"
        DISCORD_API["Discord API<br/>Slash Commands"]
        COMMAND_PARSER["Command Parser<br/>Argument Processing"]
        QUEUE_MANAGER["Queue Manager<br/>Request Batching"]
        INFERENCE_ENGINE["Inference Engine<br/>Model Processing"]
    end
    
    subgraph "Storage Systems"
        ID_STORAGE["ID Storage<br/>User Face Features"]
        MODEL_CACHE["Model Cache<br/>inswapper_cyn/dax"]
        TEMP_STORAGE["Temporary Storage<br/>Processing Images"]
    end
    
    subgraph "Processing Pipeline"
        FACE_DETECTION["Face Detection<br/>Input Validation"]
        FEATURE_EXTRACTION["Feature Extraction<br/>ID Encoding"]
        FACE_SWAPPING["Face Swapping<br/>Image Generation"]
        POST_PROCESSING["Post-processing<br/>Enhancement"]
    end
    
    DISCORD_API --> COMMAND_PARSER
    COMMAND_PARSER --> QUEUE_MANAGER
    QUEUE_MANAGER --> INFERENCE_ENGINE
    
    INFERENCE_ENGINE --> FACE_DETECTION
    FACE_DETECTION --> FEATURE_EXTRACTION
    FEATURE_EXTRACTION --> FACE_SWAPPING
    FACE_SWAPPING --> POST_PROCESSING
    
    ID_STORAGE --> FEATURE_EXTRACTION
    MODEL_CACHE --> FACE_SWAPPING
    TEMP_STORAGE --> POST_PROCESSING
```

**Sources:** [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

## Mobile and Platform Demonstrations

InsightFace provides demonstrations across multiple platforms and deployment scenarios, showcasing the versatility of the face analysis algorithms.

### Platform Coverage

The following table shows the supported platforms and their corresponding implementations:

| Platform | Implementation | Key Features |
|----------|---------------|--------------|
| Android | ncnn-android-scrfd | SCRFD face detection |
| iOS | Mobile deployment | Cross-platform SDK |
| ONNX Runtime | C++ implementation | High performance inference |
| TensorRT | GPU acceleration | NVIDIA GPU optimization |
| MNN | Mobile neural network | Lightweight deployment |
| NCNN | Mobile framework | ARM optimization |

```mermaid
graph LR
    subgraph "Mobile Platforms"
        ANDROID["Android Apps<br/>ncnn-android-scrfd"]
        IOS["iOS Apps<br/>Cross-platform SDK"]
    end
    
    subgraph "Inference Frameworks"
        ONNX["ONNX Runtime<br/>scrfd.cpp"]
        TENSORRT["TensorRT<br/>GPU Acceleration"]
        MNN["MNN Framework<br/>mnn_scrfd.cpp"]
        NCNN["NCNN Framework<br/>ncnn_scrfd.cpp"]
    end
    
    subgraph "Core Models"
        SCRFD_MODEL["SCRFD Models<br/>Face Detection"]
        ARCFACE_MODEL["ArcFace Models<br/>Face Recognition"]
        INSWAPPER_MODEL["INSwapper Models<br/>Face Swapping"]
    end
    
    ANDROID --> SCRFD_MODEL
    IOS --> ARCFACE_MODEL
    ONNX --> SCRFD_MODEL
    TENSORRT --> ARCFACE_MODEL
    MNN --> SCRFD_MODEL
    NCNN --> SCRFD_MODEL
    
    SCRFD_MODEL --> INSWAPPER_MODEL
    ARCFACE_MODEL --> INSWAPPER_MODEL
```

**Sources:** [detection/scrfd/README.md:176-183](), [README.md:152-159]()

## Third-Party Integrations

InsightFace has been integrated into numerous third-party platforms and services, demonstrating the broad adoption of the algorithms.

### Integration Categories

The integrations span multiple frameworks and use cases:

```mermaid
graph TB
    subgraph "Deep Learning Frameworks"
        TENSORFLOW["TensorFlow<br/>InsightFace_TF"]
        PYTORCH["PyTorch<br/>InsightFace_Pytorch"]
        CAFFE["Caffe<br/>arcface-caffe"]
        ONEFLOW["OneFlow<br/>Native Support"]
    end
    
    subgraph "Inference Engines"
        ONNX_RUNTIME["ONNXRuntime<br/>C++/Go/Python"]
        TENSORRT_INT["TensorRT<br/>InsightFace-REST"]
        MNN_INT["MNN<br/>lite.ai.toolkit"]
        TNN_INT["TNN<br/>Mobile Inference"]
    end
    
    subgraph "Cloud Services"
        MODELSCOPE["ModelScope<br/>Alibaba Cloud"]
        HUGGINGFACE["Hugging Face<br/>Spaces Demo"]
        CODALAB["CodaLab<br/>Challenge Platform"]
    end
    
    subgraph "Commercial Applications"
        REST_API["REST APIs<br/>HTTP Services"]
        MOBILE_SDK["Mobile SDKs<br/>Production Apps"]
        EDGE_DEVICES["Edge Devices<br/>IoT Applications"]
    end
    
    TENSORFLOW --> ONNX_RUNTIME
    PYTORCH --> TENSORRT_INT
    CAFFE --> MNN_INT
    ONEFLOW --> TNN_INT
    
    ONNX_RUNTIME --> MODELSCOPE
    TENSORRT_INT --> HUGGINGFACE
    MNN_INT --> CODALAB
    
    MODELSCOPE --> REST_API
    HUGGINGFACE --> MOBILE_SDK
    CODALAB --> EDGE_DEVICES
```

**Sources:** [README.md:144-159](), [detection/scrfd/README.md:5](), [detection/scrfd/README.md:181-183]()

## Service Deployment and Management

The InsightFace applications implement robust deployment and management systems to handle production workloads.

### Deployment Architecture

```mermaid
graph TB
    subgraph "Load Balancing"
        NGINX["NGINX<br/>Reverse Proxy"]
        LOAD_BALANCER["Load Balancer<br/>Request Distribution"]
    end
    
    subgraph "Application Servers"
        WEB_SERVER_1["Web Server 1<br/>demo.insightface.ai:7007"]
        WEB_SERVER_2["Web Server 2<br/>demo.insightface.ai:7008"]
        WEB_SERVER_3["Web Server 3<br/>demo.insightface.ai:7009"]
        DISCORD_BOT["Discord Bot<br/>Picsi.AI Service"]
    end
    
    subgraph "Processing Backend"
        QUEUE_SYSTEM["Queue System<br/>Request Management"]
        WORKER_POOL["Worker Pool<br/>Model Inference"]
        CACHE_LAYER["Cache Layer<br/>Model/Result Caching"]
    end
    
    subgraph "Storage"
        MODEL_STORAGE["Model Storage<br/>Pre-trained Weights"]
        USER_DATA["User Data<br/>Discord IDs/Features"]
        TEMP_FILES["Temporary Files<br/>Processing Results"]
    end
    
    NGINX --> LOAD_BALANCER
    LOAD_BALANCER --> WEB_SERVER_1
    LOAD_BALANCER --> WEB_SERVER_2
    LOAD_BALANCER --> WEB_SERVER_3
    LOAD_BALANCER --> DISCORD_BOT
    
    WEB_SERVER_1 --> QUEUE_SYSTEM
    WEB_SERVER_2 --> QUEUE_SYSTEM
    WEB_SERVER_3 --> QUEUE_SYSTEM
    DISCORD_BOT --> QUEUE_SYSTEM
    
    QUEUE_SYSTEM --> WORKER_POOL
    WORKER_POOL --> CACHE_LAYER
    
    WORKER_POOL --> MODEL_STORAGE
    DISCORD_BOT --> USER_DATA
    CACHE_LAYER --> TEMP_FILES
```

**Sources:** [web-demos/swapping_discord/README.md:74-76](), [web-demos/swapping_discord/README.md:202-204]()

## Usage Statistics and Limitations

The applications implement various usage controls and limitations to manage resource consumption and ensure fair access.

### Service Limitations

| Service | Daily Limit | Per-Request Limit | Special Features |
|---------|-------------|-------------------|------------------|
| Discord Bot | 50 commands/user | 2 commands/image | Pro members: 75 GIF frames |
| Web Demos | Unlimited | Rate limited | Public access |
| Mobile Apps | Device dependent | Memory constrained | Offline capable |

### Processing Constraints

```mermaid
graph LR
    subgraph "Input Constraints"
        IMAGE_SIZE["Image Size<br/>Max 2048px"]
        FILE_SIZE["File Size<br/>Max 10MB GIF"]
        FRAME_COUNT["Frame Count<br/>Max 75 frames"]
        ID_LIMIT["ID Storage<br/>Max 20 IDs/user"]
    end
    
    subgraph "Processing Limits"
        QUEUE_SIZE["Queue Size<br/>Request Batching"]
        TIMEOUT["Timeout<br/>Processing Deadline"]
        MEMORY_USAGE["Memory Usage<br/>GPU/CPU Limits"]
        CONCURRENCY["Concurrency<br/>Parallel Processing"]
    end
    
    subgraph "Output Constraints"
        RESOLUTION["Output Resolution<br/>Dynamic Resizing"]
        QUALITY["Output Quality<br/>Compression Balance"]
        FORMAT["Output Format<br/>PNG/JPEG/GIF"]
    end
    
    IMAGE_SIZE --> QUEUE_SIZE
    FILE_SIZE --> TIMEOUT
    FRAME_COUNT --> MEMORY_USAGE
    ID_LIMIT --> CONCURRENCY
    
    QUEUE_SIZE --> RESOLUTION
    TIMEOUT --> QUALITY
    MEMORY_USAGE --> FORMAT
    CONCURRENCY --> RESOLUTION
```

**Sources:** [web-demos/swapping_discord/README.md:81-84](), [web-demos/swapping_discord/README.md:228-230](), [web-demos/swapping_discord/README.md:28-33]()

---

