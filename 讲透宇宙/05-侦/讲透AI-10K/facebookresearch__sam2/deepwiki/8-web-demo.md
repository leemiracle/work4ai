<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/sam2 · page 8 Web Demo · fetched 2026-11-19 -->

# Web Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [backend.Dockerfile](backend.Dockerfile)
- [demo/README.md](demo/README.md)
- [demo/frontend/src/demo/DemoConfig.tsx](demo/frontend/src/demo/DemoConfig.tsx)

</details>



The SAM2 Web Demo provides an interactive interface to explore and demonstrate the capabilities of the Segment Anything 2 (SAM2) model for both image and video segmentation tasks. This page covers setup instructions, configuration options, and usage guidance for running the web-based demonstration. For information about the core SAM2 architecture, see [Core Architecture](#3).

## Architecture Overview

The SAM2 Web Demo follows a client-server architecture with a frontend built using React TypeScript and a backend using Flask with GraphQL.

### System Architecture

```mermaid
graph TD
    subgraph "Frontend (React TypeScript)"
        UI["User Interface"]
        ImageUploader["Image/Video Uploader"]
        PromptHandler["Point/Box/Mask Prompts"]
        Visualizer["Result Visualizer"]
        EffectLayers["Effect Layers"]
    end
    
    subgraph "Backend (Flask + GraphQL)"
        API["GraphQL API"]
        ModelLoader["SAM2 Model Loader"]
        Inference["Inference Engine"]
        VideoProcessor["Video Processor (ffmpeg)"]
    end
    
    subgraph "SAM2 Integration"
        ImagePredictor["SAM2ImagePredictor"]
        VideoPredictor["SAM2VideoPredictor"]
        ModelVariants["Model Variants (tiny/small/base_plus/large)"]
    end
    
    UI --> ImageUploader
    UI --> PromptHandler
    UI --> Visualizer
    Visualizer --> EffectLayers
    
    ImageUploader --> API
    PromptHandler --> API
    API --> Visualizer
    
    API --> ModelLoader
    API --> Inference
    API --> VideoProcessor
    
    ModelLoader --> ModelVariants
    Inference --> ImagePredictor
    Inference --> VideoPredictor
    VideoProcessor --> VideoPredictor
```

Sources: [demo/README.md:1-24](), [demo/frontend/src/demo/DemoConfig.tsx:22-32]()

## Deployment Options

The SAM2 Web Demo can be deployed using Docker (simpler but CPU-only) or run locally with hardware acceleration support.

### Deployment Architecture

```mermaid
flowchart TD
    subgraph "Deployment Methods"
        Docker["Docker Deployment"]
        Local["Local Deployment"]
    end
    
    subgraph "Docker Environment"
        DockerCompose["docker compose up --build"]
        Dockerfile["backend.Dockerfile"]
        FrontendContainer["Frontend Container (Port 7262)"]
        BackendContainer["Backend Container (Port 7263)"]
        CPUOnly["CPU Inference Only"]
    end
    
    subgraph "Local Environment"
        CondaEnv["sam2-demo Conda Environment"]
        FrontendDev["Yarn Dev Server"]
        BackendServer["Gunicorn Server"]
        HardwareAccel["Hardware Acceleration"]
        MPS["MPS (macOS)"]
        CUDA["CUDA (NVIDIA)"]
        CPULocal["CPU Fallback"]
    end
    
    Docker --> DockerCompose
    DockerCompose --> Dockerfile
    Dockerfile --> FrontendContainer
    Dockerfile --> BackendContainer
    BackendContainer --> CPUOnly
    
    Local --> CondaEnv
    CondaEnv --> FrontendDev
    CondaEnv --> BackendServer
    BackendServer --> HardwareAccel
    HardwareAccel --> MPS
    HardwareAccel --> CUDA
    HardwareAccel --> CPULocal
```

Sources: [demo/README.md:39-62](), [backend.Dockerfile:1-16]()

## Setup Instructions

### Docker Deployment

The simplest way to run the demo is using Docker Compose:

```bash
docker compose up --build
```

This builds and starts both services, accessible at:
- Frontend: http://localhost:7262
- Backend: http://localhost:7263/graphql

Sources: [demo/README.md:39-54](), [backend.Dockerfile:1-64]()

### Local Deployment

For better performance, especially for video segmentation, running locally with hardware acceleration is recommended.

#### Backend Setup

1. Create and activate a Conda environment:
```bash
conda create --name sam2-demo python=3.10 --yes
conda activate sam2-demo
```

2. Install ffmpeg:
```bash
conda install -c conda-forge ffmpeg
```

3. Install SAM2 demo dependencies:
```bash
pip install -e '.[interactive-demo]'
```

4. Download the SAM2 checkpoints:
```bash
(cd ./checkpoints && ./download_ckpts.sh)
```

5. Start the backend service:
```bash
cd demo/backend/server/
PYTORCH_ENABLE_MPS_FALLBACK=1 \
APP_ROOT="$(pwd)/../../../" \
API_URL=http://localhost:7263 \
MODEL_SIZE=base_plus \
DATA_PATH="$(pwd)/../../data" \
DEFAULT_VIDEO_PATH=gallery/05_default_juggle.mp4 \
gunicorn \
    --worker-class gthread app:app \
    --workers 1 \
    --threads 2 \
    --bind 0.0.0.0:7263 \
    --timeout 60
```

Sources: [demo/README.md:55-118]()

#### Frontend Setup

1. Navigate to the frontend directory:
```bash
cd demo/frontend
```

2. Install dependencies:
```bash
yarn install
```

3. Start the development server:
```bash
yarn dev --port 7262
```

Sources: [demo/README.md:125-147]()

## Configuration Options

### Model Size

The SAM2 Web Demo supports different model sizes through the `MODEL_SIZE` environment variable:

| Model Size | Description | Performance |
|------------|-------------|-------------|
| tiny | Smallest model | Fastest, lower accuracy |
| small | Balanced model | Good speed/accuracy tradeoff |
| base_plus | Default model | Recommended for most uses |
| large | Largest model | Highest accuracy, slowest |

Sources: [backend.Dockerfile:2-2](), [demo/README.md:120-120]()

### Hardware Acceleration

The demo supports different hardware acceleration options:
- MPS (Metal Performance Shaders) for macOS (local setup only)
- CUDA for NVIDIA GPUs (with appropriate base image)
- CPU (fallback option)

Sources: [backend.Dockerfile:1-1](), [demo/README.md:46-48]()

### Key Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| MODEL_SIZE | SAM2 model size | base_plus |
| PYTORCH_ENABLE_MPS_FALLBACK | Enables MPS fallback | 1 |
| SAM2_DEMO_FORCE_CPU_DEVICE | Forces CPU execution | 0 |
| GUNICORN_WORKERS | Number of Gunicorn workers | 1 |
| GUNICORN_THREADS | Threads per worker | 2 |
| APP_ROOT | Application root directory | /opt/sam2 |

Sources: [backend.Dockerfile:6-15](), [demo/README.md:106-118]()

### Frontend Configuration

The frontend configuration includes:
- Demo name: "Segment Anything 2 Demo"
- Object limit: 3 objects maximum
- Default effect layers: Original background, Overlay highlight
- Maximum upload file size: 70MB

Sources: [demo/frontend/src/demo/DemoConfig.tsx:23-44]()

## User Workflow

### Typical Usage Flow

```mermaid
sequenceDiagram
    participant User
    participant Frontend as "Web UI"
    participant Backend as "GraphQL API"
    participant SAM2 as "SAM2 Models"
    
    User->>Frontend: Access demo at localhost:7262
    User->>Frontend: Upload image/video or use gallery
    Frontend->>Backend: Send media
    Backend->>SAM2: Initialize appropriate predictor
    
    alt Image Segmentation Flow
        User->>Frontend: Add point/box/mask prompts
        Frontend->>Backend: Send prompts
        Backend->>SAM2: Process with SAM2ImagePredictor
        SAM2-->>Backend: Return mask predictions
        Backend-->>Frontend: Send mask results
        Frontend-->>User: Display segmentation with effects
    else Video Segmentation Flow
        User->>Frontend: Navigate to keyframe
        User->>Frontend: Add prompts on keyframe
        Frontend->>Backend: Send frame and prompts
        Backend->>SAM2: Initialize SAM2VideoPredictor
        User->>Frontend: Request tracking
        Frontend->>Backend: Send tracking request
        Backend->>SAM2: Propagate masks through video
        SAM2-->>Backend: Return tracking results
        Backend-->>Frontend: Send tracked masks
        Frontend-->>User: Display tracked objects
    end
    
    User->>Frontend: Adjust visualization effects
    User->>Frontend: Download segmented media
```

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-42](), [demo/README.md:1-169]()

## Technical Details and Limitations

### Integration with SAM2

The web demo integrates with key SAM2 components:
- Uses `SAM2ImagePredictor` for image segmentation
- Uses `SAM2VideoPredictor` for video segmentation and tracking
- Supports up to 3 objects simultaneously (`demoObjectLimit`)
- Provides various visualization effects

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-37]()

### Demo Limitations

- **Object Tracking Limit**: Maximum of 3 objects can be tracked simultaneously
- **File Size Limit**: Maximum upload file size is 70MB
- **Performance**: Video processing may be slow on CPU-only systems
- **MPS Memory Issues**: Running on MPS may cause crashes due to memory limitations

Sources: [demo/frontend/src/demo/DemoConfig.tsx:37-44](), [demo/README.md:122-123]()

## Troubleshooting

### Common Issues

1. **MPS Memory Errors**: If experiencing crashes with MPS, try:
   - Setting `SAM2_DEMO_FORCE_CPU_DEVICE=1` to use CPU instead
   - Using a smaller model size (tiny or small)
   - Processing shorter or lower-resolution videos

2. **Docker Performance**: Docker on macOS doesn't support MPS acceleration, resulting in slower performance for video processing. For better performance, run the backend locally with MPS support.

3. **ffmpeg Issues**: Ensure ffmpeg is properly installed, as it's required for video processing.

Sources: [demo/README.md:122-123](), [backend.Dockerfile:18-27]()

---

