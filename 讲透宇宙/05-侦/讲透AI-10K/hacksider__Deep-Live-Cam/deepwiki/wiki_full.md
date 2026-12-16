# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [media/Download.png](media/Download.png)
- [models/instructions.txt](models/instructions.txt)
- [modules/metadata.py](modules/metadata.py)

</details>



This document provides an introduction to Deep-Live-Cam, a real-time face swapping and enhancement system. It covers the project's purpose, core capabilities, high-level architecture, and ethical framework. 

For detailed information about specific features, see [Features and Capabilities](#1.1). For system specifications, see [System Requirements](#1.2). For ethical guidelines and safety measures, see [Ethical Framework and Responsible Use](#1.3). For installation instructions, see [Installation Guide](#2). For operational details, see [User Guide](#3).

## What is Deep-Live-Cam

Deep-Live-Cam is a real-time face swapping application that enables users to replace faces in images, videos, and live camera feeds using a single source photograph. The application combines deep learning models with optimized processing pipelines to achieve real-time performance across multiple hardware platforms.

The project is identified as `Deep-Live-Cam` version `2.1.5` GitHub Edition, as defined in [modules/metadata.py:1-3]().

**Primary Use Cases:**
- AI-generated media production for the entertainment industry [README.md:17-17]().
- Custom character animation and clothing design [README.md:17-17]().
- Content creation and meme generation [README.md:113-121]().
- Live performance and streaming applications [README.md:105-111]().

Sources: [README.md:1-31](), [modules/metadata.py:1-3]()

## Core Architecture

Deep-Live-Cam employs a modular architecture with distinct layers for user interaction, processing orchestration, and AI model inference. The system entry point is `run.py`, which initializes the application core and determines the execution mode (GUI or headless CLI).

Title: High-Level System Architecture
```mermaid
graph TB
    subgraph EntryPoints["Entry Points"]
        CLI["CLI Mode<br/>run.py --source --target"]
        GUI["GUI Mode<br/>run.py (no args)"]
    end
    
    subgraph CoreLayer["Core Application Layer"]
        Core["modules/core.py<br/>parse_args()<br/>pre_check()<br/>start()<br/>destroy()"]
        Globals["modules.globals<br/>source_path<br/>target_path<br/>execution_providers<br/>frame_processors<br/>many_faces<br/>map_faces"]
    end
    
    subgraph UILayer["User Interface Layer"]
        UI["modules/ui.py<br/>init()<br/>create_root()<br/>create_preview()"]
        WebcamPreview["WebcamPreview<br/>webcam_preview()<br/>VideoCapturer<br/>FPS display"]
    end
    
    subgraph ProcessingPipeline["Processing Pipeline"]
        FrameCore["modules/processors/frame/core.py<br/>load_frame_processor_module()<br/>get_frame_processors_modules()<br/>process_video()<br/>process_image()<br/>multi_process_frame()"]
        
        FaceSwapper["modules/processors/frame/face_swapper.py<br/>swap_face()<br/>process_frame_v2()<br/>process_frame()<br/>process_image()<br/>process_video()"]
        
        FaceEnhancer["modules/processors/frame/face_enhancer.py<br/>enhance_face()<br/>process_frame()<br/>gfpgan-1024.onnx"]
    end
    
    subgraph AnalysisLayer["Face Analysis Layer"]
        FaceAnalyser["modules/face_analyser.py<br/>get_one_face()<br/>get_many_faces()<br/>find_similar_faces()<br/>get_unique_faces_from_target_video()"]
    end
    
    subgraph HardwareAccel["Hardware Acceleration"]
        ExecProviders["Execution Providers<br/>CPUExecutionProvider<br/>CUDAExecutionProvider<br/>CoreMLExecutionProvider<br/>DmlExecutionProvider<br/>OpenVINOExecutionProvider"]
    end
    
    subgraph ExternalDeps["External Dependencies"]
        ONNX["ONNX Runtime<br/>InferenceSession"]
        FFmpeg["FFmpeg<br/>modules/utilities.py<br/>extract_frames()<br/>create_video()<br/>restore_audio()"]
        InsightFace["InsightFace<br/>Face detection<br/>Face recognition"]
    end
    
    CLI --> Core
    GUI --> Core
    Core --> Globals
    Core --> UI
    Core --> FrameCore
    
    UI --> WebcamPreview
    UI --> Globals
    
    FrameCore --> FaceSwapper
    FrameCore --> FaceEnhancer
    
    FaceSwapper --> FaceAnalyser
    FaceEnhancer --> FaceAnalyser
    
    FaceAnalyser --> InsightFace
    
    FaceSwapper --> ONNX
    FaceEnhancer --> ONNX
    FrameCore --> FFmpeg
    
    ONNX --> ExecProviders
```
Sources: [README.md:1-205](), [modules/metadata.py:1-3]()

## Operational Modes

Deep-Live-Cam supports three distinct operational modes, each with different processing characteristics and pipelines: image processing, video processing, and live webcam mode.

Title: Processing Pipeline Data Flow
```mermaid
flowchart TD
    UserInput["User Input<br/>GUI or CLI"]
    
    UserInput --> TypeCheck{Media Type?}
    
    TypeCheck -->|Image| ImagePath["Image Processing"]
    TypeCheck -->|Video| VideoPath["Video Processing"]
    TypeCheck -->|Webcam| LivePath["Live Webcam"]
    
    subgraph ImageProcessing["Image Processing Path"]
        ImgLoad["cv2.imread()<br/>Load image"]
        ImgProcess["process_image()<br/>modules/processors/frame/core.py"]
        ImgSwap["face_swapper.process_frame_v2()<br/>or process_frame()"]
        ImgSave["cv2.imwrite()<br/>Save output"]
        
        ImgLoad --> ImgProcess
        ImgProcess --> ImgSwap
        ImgSwap --> ImgSave
    end
    
    subgraph VideoProcessing["Video Processing Path"]
        VidExtract["extract_frames()<br/>modules/utilities.py<br/>FFmpeg extraction"]
        VidFrames["Temporary frames<br/>*.png in temp dir"]
        VidParallel["multi_process_frame()<br/>ThreadPoolExecutor<br/>modules/processors/frame/core.py"]
        VidCreate["create_video()<br/>modules/utilities.py<br/>FFmpeg h264_nvenc/libx264"]
        VidAudio["restore_audio()<br/>modules/utilities.py<br/>FFmpeg audio merge"]
        
        VidExtract --> VidFrames
        VidFrames --> VidParallel
        VidParallel --> VidCreate
        VidCreate --> VidAudio
    end
    
    subgraph LiveProcessing["Live Webcam Path"]
        LiveCapture["VideoCapturer<br/>modules/video_capture.py<br/>Capture thread"]
        LiveQueue["Frame queue"]
        LiveDetect["Face detection thread<br/>get_one_face()/get_many_faces()"]
        LiveSwap["Processing thread<br/>face_swapper.swap_face()"]
        LiveDisplay["Display thread<br/>UI preview"]
        
        LiveCapture --> LiveQueue
        LiveQueue --> LiveDetect
        LiveDetect --> LiveSwap
        LiveSwap --> LiveDisplay
    end
    
    ImagePath --> ImageProcessing
    VideoPath --> VideoProcessing
    LivePath --> LiveProcessing
```
Sources: [README.md:41-45]()

## Features and Capabilities

Deep-Live-Cam offers real-time face swapping, enhancement, mouth masking, and multi-face mapping capabilities. For detailed information on features, see [Features and Capabilities](#1.1).

Sources: [README.md:79-130]()

## System Requirements

The application runs across multiple operating systems with optional hardware acceleration support via CUDA, CoreML, DirectML, and OpenVINO. For detailed hardware and software specifications, see [System Requirements](#1.2).

Sources: [README.md:137-189]()

## Ethical Framework and Responsible Use

Deep-Live-Cam incorporates strict ethical guidelines and built-in content moderation to prevent misuse. For complete details on restrictions, consent requirements, and safety measures, see [Ethical Framework and Responsible Use](#1.3).

Sources: [README.md:15-31]()

---

# Page: Features and Capabilities

# Features and Capabilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/globals.py](modules/globals.py)

</details>



This page details the core features and capabilities of Deep-Live-Cam, including real-time face swapping, enhancement, mouth masking, face mapping, live webcam processing, and video pipeline options. For installation instructions, see [Installation Guide](#2), and for detailed usage instructions, see [User Guide](#3).

## Core Features Overview

Deep-Live-Cam provides real-time face swapping and video deepfake generation using ONNX runtime execution. The system processes frames through modular processors configured via global state flags [modules/globals.py:26-36]().

| Feature Category | Key Capabilities | Configuration Variables |
|-----------------|------------------|-------------------------|
| **Face Swapping** | Real-time face replacement, single or multiple faces | `many_faces`, `map_faces`, `face_swapper_enabled` [modules/globals.py:31-32](), [modules/globals.py:59]() |
| **Face Enhancement** | Quality improvement via GFPGAN/GPEN models | `fp_ui['face_enhancer']`, `fp_ui['face_enhancer_gpen256']`, `fp_ui['face_enhancer_gpen512']` [modules/globals.py:56]() |
| **Mouth Masking** | Preserve original mouth movements and expressions | `mouth_mask`, `mouth_mask_size`, `mask_feather_ratio` [modules/globals.py:64-69]() |
| **Live Processing** | Real-time webcam face swapping and live view | `webcam_preview_running`, `live_mirror`, `show_fps` [modules/globals.py:42-46]() |
| **Video Processing** | Batch video processing with audio preservation | `keep_fps`, `keep_audio`, `keep_frames` [modules/globals.py:28-30]() |
| **Blending Options** | Advanced compositing techniques and color control | `poisson_blend`, `color_correction`, `opacity`, `sharpness` [modules/globals.py:33-34](), [modules/globals.py:60-61]() |
| **Interpolation** | Temporal smoothing for video output | `enable_interpolation`, `interpolation_weight` [modules/globals.py:72-73]() |

### Feature Processing Pipeline

```mermaid
flowchart TD
    Input["Input<br/>source_path + target_path"] --> TypeCheck{"Processing Mode"}
    
    TypeCheck -->|"Image"| ImageProc["process_image()"]
    TypeCheck -->|"Video"| VideoProc["process_video()"]
    TypeCheck -->|"Webcam"| WebcamProc["webcam_preview"]
    
    ImageProc --> FaceSwap["Face Swapper<br/>inswapper_128_fp16.onnx"]
    VideoProc --> FaceSwap
    WebcamProc --> FaceSwap
    
    FaceSwap --> Enhancement{"Enhancement<br/>Enabled?"}
    Enhancement -->|"Yes"| GFPGAN["GFPGAN/GPEN<br/>gfpgan-1024.onnx"]
    Enhancement -->|"No"| Output["Output"]
    GFPGAN --> Output
    
    Output -->|"Image"| SaveImage["output_path"]
    Output -->|"Video"| SaveVideo["FFmpeg encode<br/>video_encoder"]
    Output -->|"Webcam"| LiveDisplay["Preview window<br/>show_fps"]
    
    subgraph "Frame Processors"
        FaceSwap --> Detection["get_many_faces()"]
        Detection --> Mapping["source_target_map<br/>simple_map"]
        Mapping --> Replacement["swap_face()"]
        Replacement --> MouthMask["paste_back_face_mask()"]
    end
```

Sources: [modules/globals.py:1-76](), [README.md:1-190]()

## Face Swapping Capabilities

The face swapping subsystem uses the `inswapper_128_fp16.onnx` model [README.md:160]() to replace detected target faces with target embeddings derived from `source_path` [modules/globals.py:22]().

### Processing Modes

| Mode | Entry Context | Configuration | Output Target |
|------|---------------|---------------|---------------|
| **Image** | Static processing | Single frame execution | Static image file (`IMAGE_EXTENSIONS`) [modules/globals.py:14]() |
| **Video** | Batch processing | Batch frame loop | Encoded video file (`VIDEO_EXTENSIONS`) [modules/globals.py:15]() |
| **Live / Webcam** | Real-time mode | Multi-threaded camera capture | Live display window (`webcam_preview_running`) [modules/globals.py:45]() |

### Face Swapping Logic Flow

```mermaid
flowchart TD
    Start["Input Frame"] --> Detect["get_many_faces()"]
    
    Detect --> ModeCheck{"Processing Mode"}
    
    ModeCheck -->|"many_faces=True"| AllFaces["Process all detected faces<br/>Default source"]
    ModeCheck -->|"map_faces=True"| MappedFaces["Check source_target_map<br/>or simple_map"]
    ModeCheck -->|"Default"| FirstFace["Process first face only"]
    
    AllFaces --> SwapLogic["swap_face()<br/>ONNX inference"]
    MappedFaces --> SwapLogic
    FirstFace --> SwapLogic
    
    SwapLogic --> Blending["Blend Operations"]
    
    Blending --> PoissonCheck{"poisson_blend?"}
    PoissonCheck -->|"True"| PoissonBlend["Poisson Blending"]
    PoissonCheck -->|"False"| AlphaBlend["Opacity blending<br/>opacity variable"]
    
    PoissonBlend --> ColorCorrect{"color_correction?"}
    AlphaBlend --> ColorCorrect
    
    ColorCorrect -->|"True"| ColorTransfer["Color Correction"]
    ColorCorrect -->|"False"| MouthCheck{"mouth_mask?"}
    ColorTransfer --> MouthCheck
    
    MouthCheck -->|"True"| MouthMask["Mouth Masking"]
    MouthCheck -->|"False"| Sharpness{"sharpness > 0?"}
    
    MouthMask --> Sharpness
    Sharpness -->|"True"| SharpenFilter["Apply Sharpness"]
    Sharpness -->|"False"| Output["Final Frame"]
    SharpenFilter --> Output
```

Sources: [modules/globals.py:18-34](), [modules/globals.py:58-70]()

### Mouth Mask Technology

The mouth mask feature preserves original mouth movements while swapping the remainder of the face. This is controlled by the `mouth_mask` global flag [modules/globals.py:64]().

**Mouth Mask Configuration Variables**:

| Variable | Type | Range | Purpose |
|----------|------|-------|---------|
| `mouth_mask` | bool | True/False | Enable/disable mouth masking [modules/globals.py:64]() |
| `mouth_mask_size` | float | 0.0-100.0 | Mouth mask size (0=off, 100=mouth to chin) [modules/globals.py:69]() |
| `mask_feather_ratio` | int | 1-20 | Feathering denominator for edge smoothing [modules/globals.py:66]() |
| `mask_down_size` | float | 0.0-1.0 | Expansion factor for lower lip mask [modules/globals.py:67]() |
| `mask_size` | float | 0.0-2.0 | Expansion factor for upper lip mask [modules/globals.py:68]() |
| `show_mouth_mask_box` | bool | True/False | Debug visualization toggle [modules/globals.py:65]() |

Sources: [modules/globals.py:63-70]()

### Face Mapping

Face mapping enables specific source-to-target face assignments, critical for multi-person media. The system maintains two mapping structures [modules/globals.py:18-19]():

- **`source_target_map`**: List of detailed mappings for image/video processing with frame-level face data [modules/globals.py:18]().
- **`simple_map`**: Dictionary of embeddings for live/simple mode with lower memory overhead [modules/globals.py:19]().

**Face Mapping Pipeline**:

```mermaid
flowchart TD
    SourceInput["Source Images<br/>source_path"] --> AnalyzeSource["Extract embeddings"]
    TargetInput["Target Media<br/>target_path"] --> AnalyzeTarget["Detect all faces"]
    
    AnalyzeSource --> Embeddings["Face embeddings"]
    AnalyzeTarget --> Clustering["KMeans clustering"]
    
    Clustering --> UniqueCount["Count unique faces"]
    UniqueCount --> UIMapping["Face mapping UI"]
    
    UIMapping --> UserSelect["User assigns mappings"]
    
    UserSelect --> StoreMapping{"Mode?"}
    StoreMapping -->|"Image/Video"| DetailedMap["Store in source_target_map"]
    StoreMapping -->|"Live/Webcam"| SimpleMapStore["Store in simple_map"]
    
    DetailedMap --> ProcessSwap["process_frame()"]
    SimpleMapStore --> ProcessSwap
    
    ProcessSwap --> EmbeddingMatch["Match embeddings"]
    EmbeddingMatch --> SwapSelected["Swap matched faces only"]
```

Sources: [modules/globals.py:17-24](), [README.md:89-95]()

## Face Enhancement System

Deep-Live-Cam integrates multiple face enhancement models as optional frame processors. Enhancement can be enabled independently or combined with face swapping [modules/globals.py:56]().

**Available Enhancement Processors**:

| Processor Module | Model File | Configuration Flag |
|-----------------|------------|-------------------|
| `face_enhancer` | `gfpgan-1024.onnx` [README.md:159]() | `fp_ui['face_enhancer']` [modules/globals.py:56]() |
| `face_enhancer_gpen256` | `GPEN-BFR-256.onnx` | `fp_ui['face_enhancer_gpen256']` [modules/globals.py:56]() |
| `face_enhancer_gpen512` | `GPEN-BFR-512.onnx` | `fp_ui['face_enhancer_gpen512']` [modules/globals.py:56]() |

Sources: [modules/globals.py:55-56](), [README.md:158-161]()

## Blending, Compositing, and Temporal Features

### Color Correction and Blending

- **Color Correction**: When `color_correction=True` [modules/globals.py:34](), the system applies color transfer to match the lighting of the target face.
- **Poisson Blending**: When `poisson_blend=True` [modules/globals.py:33](), seamless cloning is applied for gradient-domain blending.
- **Opacity and Sharpness**: Controlled via `opacity` (0.0-1.0) and `sharpness` (0.0-1.0+) [modules/globals.py:60-61]().

### Temporal Processing Features

- **Frame Interpolation**: Controlled via `enable_interpolation` and `interpolation_weight` [modules/globals.py:72-73]() to reduce jitter and flickering across video frames.

Sources: [modules/globals.py:33-34](), [modules/globals.py:60-61](), [modules/globals.py:71-74]()

## Hardware Acceleration

Deep-Live-Cam supports execution providers through ONNX Runtime [modules/globals.py:50]():
- **CUDAExecutionProvider**: NVIDIA GPU acceleration [README.md:42]()
- **CoreMLExecutionProvider**: Apple Silicon neural engine [README.md:47]()
- **DirectMLExecutionProvider**: Windows DirectX 12 acceleration (synchronized via `dml_lock`) [modules/globals.py:79]()
- **CPUExecutionProvider**: Fallback execution using `execution_threads` [modules/globals.py:51]()

Sources: [modules/globals.py:50-51](), [modules/globals.py:78-79](), [README.md:41-57]()

---

# Page: System Requirements

# System Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/platform_info.py](modules/platform_info.py)
- [modules/ui.json](modules/ui.json)
- [modules/video_capture.py](modules/video_capture.py)
- [requirements.txt](requirements.txt)

</details>



This document specifies the hardware, software, platform compatibility, and dependency requirements for running Deep-Live-Cam. It details how the application detects operating systems and hardware accelerators at runtime using `modules/platform_info.py`, lists the precise dependency constraints from `requirements.txt`, and defines video capture backend configurations in `modules/video_capture.py`.

For installation guides, see [Installation Guide](#2). For execution provider configurations, see [GPU Acceleration Setup](#2.2).

Sources: `modules/platform_info.py:1-9`, `requirements.txt:1-19`

## Platform Support and Accelerator Detection

Deep-Live-Cam executes across Windows, Linux, and macOS platforms. At startup, the module `modules/platform_info.py` evaluates the host environment to determine operating system flags, PyTorch CUDA availability, and active ONNX execution providers.

The following diagram bridges system-level accelerator categories to code entities within `modules/platform_info.py`:

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        OS_Win["Windows Platform"]
        OS_Mac["macOS Apple Silicon"]
        OS_Linux["Linux Platform"]
    end

    subgraph "CodeEntitySpace"
        PlatformInfo["modules/platform_info.py"]
        IS_WIN["IS_WINDOWS: bool\n_platform.system() == 'Windows'"]
        IS_APPLE["IS_APPLE_SILICON: bool\nIS_MACOS and machine() == 'arm64'"]
        Providers["ONNX_PROVIDERS: List[str]\n_detect_onnx_providers()"]
        AccLabel["accelerator_label() -> str"]
        Banner["print_banner() -> None"]
    end

    OS_Win --> PlatformInfo
    OS_Mac --> PlatformInfo
    OS_Linux --> PlatformInfo

    PlatformInfo --> IS_WIN
    PlatformInfo --> IS_APPLE
    PlatformInfo --> Providers
    Providers --> AccLabel
    AccLabel --> Banner
```

Sources: `modules/platform_info.py:12-43`, `modules/platform_info.py:70-91`

The runtime execution providers and their corresponding code flags defined in `modules/platform_info.py` include:
- **CUDA (NVIDIA):** `HAS_CUDA_PROVIDER` checking for `"CUDAExecutionProvider"` [modules/platform_info.py:40]()
- **CoreML (Apple Silicon):** `HAS_COREML_PROVIDER` checking for `"CoreMLExecutionProvider"` [modules/platform_info.py:41]()
- **DirectML (Windows AMD/Intel):** `HAS_DML_PROVIDER` checking for `"DmlExecutionProvider"` [modules/platform_info.py:42]()
- **OpenVINO (Intel Hardware):** `HAS_OPENVINO_PROVIDER` checking for `"OpenVINOExecutionProvider"` with `OPENVINO_PROVIDER_CONFIG` [modules/platform_info.py:43-51]()

Sources: `modules/platform_info.py:38-51`

## Python Dependencies and Package Constraints

The application relies on a strict set of library versions declared in `requirements.txt`. These dependencies cover computer vision, inference engines, graphical interface frameworks, and content moderation utilities.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        CoreInference["Inference Engines"]
        CVUtils["Computer Vision & GUI"]
        Moderation["Safety & Utilities"]
    end

    subgraph "CodeEntitySpace"
        ReqTXT["requirements.txt"]
        OnnxPkg["onnx==1.22.0"]
        OnnxRuntime["onnxruntime-gpu==1.26.0 / onnxruntime==1.28.0"]
        InsightFace["insightface==0.7.3"]
        OpenCV["opencv-python==4.14.0.94"]
        PySide["PySide6>=6.7,<7"]
        NSFW["opennsfw2==0.18.0"]
        NumPy["numpy>=2.0,<3"]
    end

    CoreInference --> ReqTXT
    CVUtils --> ReqTXT
    Moderation --> ReqTXT

    ReqTXT --> OnnxPkg
    ReqTXT --> OnnxRuntime
    ReqTXT --> InsightFace
    ReqTXT --> OpenCV
    ReqTXT --> PySide
    ReqTXT --> NSFW
    ReqTXT --> NumPy
```

Sources: `requirements.txt:1-18`

### Critical Dependency Constraints

| Package Name | Version Constraint | Codebase Role / Reference |
|--------------|-------------------|---------------------------|
| `numpy` | `>=2.0,<3` | Array manipulation for image and frame processing [requirements.txt:1]() |
| `opencv-python` | `==4.14.0.94` | Video capture, decoding, and drawing operations [requirements.txt:3-4]() |
| `onnx` | `==1.22.0` | ONNX graph loading and management [requirements.txt:6]() |
| `insightface` | `==0.7.3` | Face detection and embedding extraction [requirements.txt:7]() |
| `PySide6` | `>=6.7,<7` | Graphical User Interface framework [requirements.txt:9]() |
| `opennsfw2` | `==0.18.0` | NSFW content moderation filtering [requirements.txt:15]() |
| `keras` | `>=3.0.0` | Neural network backend support for moderation [requirements.txt:16]() |

Sources: `requirements.txt:1-18`

## Camera Capture and Hardware Constraints

Real-time webcam and live streaming modes depend on platform-specific video capture mechanisms implemented in `modules/video_capture.py` and helper functions in `modules/platform_info.py`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        CameraHardware["Physical Webcams & DirectShow"]
        FrameStream["Live Video Stream"]
    end

    subgraph "CodeEntitySpace"
        VideoCap["modules/video_capture.py\nVideoCapturer"]
        FilterGraph["pygrabber.dshow_graph.FilterGraph\n(Windows)"]
        CamBackends["modules/platform_info.py\ncamera_backends()"]
        StartCap["VideoCapturer.start()\nOpenCV MSMF / DSHOW"]
        ReadCap["VideoCapturer.read()\n_measure_fps()"]
    end

    CameraHardware --> FilterGraph
    CameraHardware --> CamBackends
    FilterGraph --> VideoCap
    CamBackends --> VideoCap
    VideoCap --> StartCap
    StartCap --> ReadCap
    ReadCap --> FrameStream
```

Sources: `modules/video_capture.py:13-64`, `modules/platform_info.py:54-67`

### Video Capture Implementation Details
- **Windows Camera Enumeration:** Uses `pygrabber.dshow_graph.FilterGraph` to discover input devices and maps them correctly across `cv2.CAP_MSMF`, `cv2.CAP_DSHOW`, and `cv2.CAP_ANY` backends [modules/video_capture.py:9-35, modules/platform_info.py:54-67]().
- **Resolution and FPS Negotiation:** `VideoCapturer.start()` negotiates MJPG codec compression at construction time to prevent USB bandwidth bottlenecks, followed by empirical FPS measurement via `_measure_fps()` to bypass unreliable hardware property reports [modules/video_capture.py:36-107, 135-156]().

Sources: `modules/video_capture.py:1-161`, `modules/platform_info.py:54-67`

---

# Page: Ethical Framework and Responsible Use

# Ethical Framework and Responsible Use

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/capturer.py](modules/capturer.py)
- [modules/predicter.py](modules/predicter.py)

</details>



This document outlines the ethical framework and technical safeguards implemented in Deep-Live-Cam to address the potential misuse of face-swapping and deepfake technology. It covers responsible use guidelines, content filtering mechanisms, and the technical implementation of ethical safeguards.

## Ethical Challenges and Project Response

Deepfake technology enables the creation of synthetic media that can convincingly depict people saying or doing things they never did. Deep-Live-Cam acknowledges these challenges through a multi-layered ethical framework combining policy guidelines with technical enforcement mechanisms.

**Diagram: Ethical Challenges and Technical Safeguards Mapping**

```mermaid
flowchart TB
    subgraph "Identified Risks"
        B["IdentityTheft"]
        C["Misinformation"]
        D["PrivacyViolations"]
        E["ConsentIssues"]
        F["HarmfulContent"]
    end
    
    subgraph "Policy Safeguards - README.md"
        H["ConsentRequirements"]
        J["ClearLabelingRequirements"]
        L["UserAccountability"]
        M["LegalCompliance"]
    end
    
    subgraph "Technical Safeguards"
        I["modules/predicter.py<br/>NSFVDetection"]
        N["MAX_PROBABILITY=0.85<br/>ContentThreshold"]
        O["opennsfw2Model<br/>FrameAnalysis"]
    end
    
    B --> H
    C --> J
    D --> H
    E --> H
    F --> I
    
    I --> N
    I --> O
    
    H --> L
    J --> L
    M --> L
```

Sources: [README.md:15-31](), [modules/predicter.py:23-50]()

## Intended Use Cases

Deep-Live-Cam is designed as a productive tool for the AI-generated media industry with legitimate applications including:

- **Character Animation**: Animating custom characters for entertainment and artistic projects [README.md:17]().
- **Content Creation**: Creating engaging content for creative media production [README.md:17]().
- **Fashion and Design**: Using models for clothing design and virtual try-on applications [README.md:17]().
- **Educational Purposes**: Demonstrating face-swapping technology in academic contexts [README.md:19]().

The developers recognize the potential for misuse and have implemented both policy-based and technical enforcement mechanisms.

Sources: [README.md:17-19]()

## Responsible Use Policy

### User Obligations

All users of Deep-Live-Cam must adhere to the following binding obligations:

| Obligation | Requirement | Source Location |
|------------|-------------|-----------------|
| **Consent** | Obtain explicit permission before using a real person's face | [README.md:21]() |
| **Transparency** | Clearly label any output as a deepfake when sharing online | [README.md:21]() |
| **Legal Compliance** | Adhere to all laws regarding synthetic media in your jurisdiction | [README.md:25]() |
| **Content Restrictions** | Do not process nudity, graphic content, or sensitive material | [README.md:23]() |
| **Accountability** | Users are solely responsible for their use of the software | [README.md:27]() |

These obligations are stated in the project disclaimer [README.md:15-31]() and are considered binding terms of use for all users.

Sources: [README.md:15-31]()

## Technical Safeguards Implementation

Beyond policy guidelines, Deep-Live-Cam implements automated technical enforcement through content filtering. The primary safeguard is an NSFW content detection system that prevents processing of inappropriate media.

### NSFW Content Detection Architecture

The content filtering system automatically blocks processing of nudity, graphic violent content, and sensitive material (e.g., war footage) [README.md:23]().

**Diagram: NSFW Detection Pipeline with Code Entities**

```mermaid
sequenceDiagram
    participant User
    participant CoreModule as "run.py / modules/core.py"
    participant Predicter as "modules/predicter.py"
    participant OpenNSFW2 as "opennsfw2.make_open_nsfw_model()"
    participant FrameProcessors as "Frame Processors"
    
    User->>CoreModule: "Submit source/target media"
    CoreModule->>Predicter: "predict_image(target_path)"
    
    Note over Predicter: "Load model if not cached"
    Predicter->>OpenNSFW2: "Load NSFW detection model"
    OpenNSFW2-->>Predicter: "Model ready"
    
    Note over Predicter: "opennsfw2.preprocess_image()"<br/>"Preprocessing.YAHOO"
    Predicter->>Predicter: "model.predict(views)"
    Predicter->>Predicter: "Compare probability > MAX_PROBABILITY"
    
    alt "probability > 0.85"
        Predicter-->>CoreModule: "Return True (NSFW detected)"
        CoreModule-->>User: "Abort: Content rejected"
    else "probability <= 0.85"
        Predicter-->>CoreModule: "Return False (Safe)"
        CoreModule->>FrameProcessors: "Proceed with processing"
        FrameProcessors-->>User: "Processed output"
    end
```

The detection system operates at three distinct levels within `modules/predicter.py`:

| Detection Level | Function | Frame Interval | Use Case |
|----------------|----------|----------------|----------|
| **Frame-level** | `predict_frame(target_frame)` [modules/predicter.py:28]() | Per frame | Real-time webcam, live processing |
| **Image-level** | `predict_image(target_path)` [modules/predicter.py:44]() | Single image | Source/target image validation |
| **Video-level** | `predict_video(target_path)` [modules/predicter.py:48]() | Every 100 frames | Efficient video pre-validation |

The system enforces `MAX_PROBABILITY = 0.85` [modules/predicter.py:23]() as the rejection threshold.

Sources: [modules/predicter.py:23-50](), [README.md:23]()

### NSFW Detection Code Flow

The `modules/predicter.py` module implements content filtering through the following code flow:

**Diagram: predict_frame() Function Flow**

```mermaid
flowchart TD
    Input["target_frame: Frame"]
    
    ColorCheck{"modules.globals<br/>.color_correction?"}
    ColorConvert["gpu_cvt_color(target_frame,<br/>cv2.COLOR_BGR2RGB)"]
    
    PIL["Image.fromarray(target_frame)"]
    Preprocess["opennsfw2.preprocess_image<br/>(image, Preprocessing.YAHOO)"]
    
    ModelCheck{"global model<br/>is None?"}
    LoadModel["model = opennsfw2<br/>.make_open_nsfw_model()"]
    
    Expand["views = numpy.expand_dims<br/>(image, axis=0)"]
    Predict["_, probability =<br/>model.predict(views)[0]"]
    
    Compare{"probability ><br/>MAX_PROBABILITY<br/>(0.85)?"}
    
    ReturnTrue["return True<br/>(NSFW detected)"]
    ReturnFalse["return False<br/>(Safe)"]
    
    Input --> ColorCheck
    ColorCheck -->|"True"| ColorConvert
    ColorCheck -->|"False"| PIL
    ColorConvert --> PIL
    
    PIL --> Preprocess
    Preprocess --> ModelCheck
    ModelCheck -->|"Yes"| LoadModel
    LoadModel --> Expand
    ModelCheck -->|"No"| Expand
    
    Expand --> Predict
    Predict --> Compare
    Compare -->|"Yes"| ReturnTrue
    Compare -->|"No"| ReturnFalse
```

**Key Implementation Details:**

- **Model Caching**: The model is preloaded once and cached in a global variable `model` [modules/predicter.py:25-37]() to ensure efficiency.
- **Color Space Handling**: If `modules.globals.color_correction` is enabled, the frame is converted to RGB using `gpu_cvt_color` [modules/predicter.py:30-31](). This ensures consistency between capture [modules/capturer.py:14-16]() and analysis.
- **Preprocessing**: Uses the `YAHOO` preprocessing standard via the `opennsfw2` library [modules/predicter.py:34]().
- **Threshold Enforcement**: Hard-coded `MAX_PROBABILITY = 0.85` constant [modules/predicter.py:23]().

Sources: [modules/predicter.py:1-50](), [modules/capturer.py:14-16]()

## Legal Compliance and Enforcement

### Project Commitment to Legal Standards

The Deep-Live-Cam project commits to adhering to legal and ethical guidelines. The developers reserve the right to take the following actions if legally required:

| Action | Condition | Reference |
|--------|-----------|-----------|
| **Project Shutdown** | If legally mandated by authorities | [README.md:25]() |
| **Watermark Addition** | If required for output identification | [README.md:25]() |
| **Additional Safeguards** | In response to emerging legal requirements | [README.md:19]() |

Sources: [README.md:19-25]()

### Multi-Layer Enforcement Framework

The project implements a defense-in-depth approach to ethical enforcement:

**Diagram: Layered Ethical Enforcement Architecture**

```mermaid
flowchart TB
    subgraph "Layer 1: Policy and Documentation"
        Policy["README.md Disclaimer<br/>Lines 15-31"]
        Terms["User Obligations<br/>Consent & Labeling"]
    end
    
    subgraph "Layer 2: Technical Enforcement"
        Predicter["modules/predicter.py<br/>NSFW Detection"]
        Threshold["MAX_PROBABILITY = 0.85<br/>Content Rejection"]
    end
    
    subgraph "Layer 3: User Responsibility"
        Accountability["End-user Responsibility<br/>README.md:27"]
        Legal["Jurisdiction Compliance<br/>README.md:25"]
    end
    
    subgraph "Layer 4: Adaptive Measures"
        Watermark["Future: Watermark Output"]
        Shutdown["Future: Project Shutdown"]
        Enhanced["Future: Enhanced Safeguards"]
    end
    
    Policy --> Terms
    Terms --> Predicter
    Predicter --> Threshold
    Threshold --> Accountability
    Accountability --> Legal
    Legal --> Watermark
    Legal --> Shutdown
    Legal --> Enhanced
```

Sources: [README.md:15-31](), [modules/predicter.py:23]()

## Future Ethical Considerations

As deepfake technology continues to evolve, Deep-Live-Cam acknowledges the need for ongoing ethical evaluation and improvement of safeguards. Future developments may include:

- Enhanced detection mechanisms for deepfake-generated content.
- Improved transparency features such as metadata embedding.
- Automated watermarking of processed frames.

Sources: [README.md:19-25]()

---

# Page: Installation Guide

# Installation Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/ui.json](modules/ui.json)
- [requirements.txt](requirements.txt)

</details>



This guide covers the installation process for Deep-Live-Cam, a real-time face swap and video deepfake application. This document explains both pre-built and manual installation options as well as how to set up GPU acceleration for optimal performance.

## SCOPING: This page has child pages
This is a PARENT page. The following child pages provide granular technical details:
- [Basic Installation](#2.1) — Step-by-step instructions for standard Python environment setup across Windows, Linux, and macOS.
- [GPU Acceleration Setup](#2.2) — Detailed instructions for setting up CUDA, CoreML, DirectML, and OpenVINO execution providers.
- [Model Download and Setup](#2.3) — Explain how to download and configure the required AI models (inswapper, GFPGAN, GPEN).

---

## Installation Options Overview

Deep-Live-Cam offers two main installation methods: pre-built packages for non-technical users and manual installation from source code for more advanced users.

### High-Level Installation Flow
The following diagram maps the installation process to the core components required by the system.

```mermaid
flowchart TD
    Start["InstallationOptions"] --> A{"TechnicalExperience?"}
    A -->|"Basic"| B["PrebuiltInstallation"]
    A -->|"Advanced"| C["ManualInstallation"]
    
    B --> D["DownloadPrebuiltUltimate"]
    B --> E["RunExecutable"]
    
    C --> G["InstallPlatformPrerequisites"]
    C --> H["gitCloneDeepLiveCam"]
    C --> I["DownloadOnnxModelsToModelsDir"]
    C --> J["PipInstallRequirements"]
    C --> K["ConfigureExecutionProviders"]
    
    D --> F["InstallationComplete"]
    E --> F
    K --> F
```
Sources: [README.md:33-39](), [README.md:131-189]()

---

## Pre-built Installation

The pre-built version is available for Windows, Mac Silicon, and CPU users. This version includes exclusive features and is recommended for non-technical users as it simplifies requirement handling. For details, see [Basic Installation](#2.1).

**Steps:**
1. Visit the official quickstart: [deeplivecam.net/index.php/quickstart](https://deeplivecam.net/index.php/quickstart).
2. Download and run the package.

Sources: [README.md:33-40]()

---

## Manual Installation

Manual installation provides control over the environment and is necessary for Linux users or developers.

### Platform Prerequisites
The application relies on specific system-level binaries before the Python environment can be initialized.

| Prerequisite | Recommended Version | File Reference |
|--------------|---------------------|----------------|
| Python | 3.14 (3.11-3.14 supported) | [README.md:144-144]() |
| ffmpeg | Latest (`iex (irm ffmpeg.tc.ht)`) | [README.md:147-147]() |
| VS Runtimes | 2022 (Windows) | [README.md:148-148]() |

Sources: [README.md:142-149]()

### Dependency Mapping
This diagram bridges the natural language setup steps to the specific code entities and requirements files.

```mermaid
graph TD
    subgraph EnvironmentSetup
        VENV["PythonVenvCmd"]
        REQ["requirements.txt"]
    end
    
    subgraph CodeEntitySpace
        ONNX["onnxruntime-gpu / silicon"]
        INSIGHT["insightface==0.7.3"]
        PYSIDE["PySide6>=6.7"]
        NSFW["opennsfw2==0.18.0"]
    end
    
    VENV --> REQ
    REQ --> ONNX
    REQ --> INSIGHT
    REQ --> PYSIDE
    REQ --> NSFW
    
    subgraph ModelAssets
        SWAPPER["inswapper_128_fp16.onnx"]
        ENHANCER["gfpgan-1024.onnx"]
    end
    
    ONNX --> SWAPPER
    INSIGHT --> SWAPPER
```
Sources: [requirements.txt:1-18](), [README.md:157-162]()

---

## GPU Acceleration Setup

To achieve real-time performance, Deep-Live-Cam utilizes different `onnxruntime` execution providers depending on the hardware.

*   **NVIDIA (CUDA):** Uses `onnxruntime-gpu` for hardware acceleration. For details, see [GPU Acceleration Setup](#2.2).
*   **Apple Silicon (CoreML):** Uses `onnxruntime` optimized for ARM64 macOS.
*   **DirectML / OpenVINO:** Supported via appropriate ONNX runtime configurations.

**Example CUDA/GPU Configuration Reference:**
```bash
pip install -r requirements.txt
python run.py --execution-provider cuda
```
Sources: [requirements.txt:12-14](), [README.md:164-181]()

---

## Model Setup

The application requires specific pre-trained models to be placed in the `/models` directory. Without these, the frame processors will fail to initialize.

1.  **Face Swapper:** `inswapper_128_fp16.onnx` [README.md:160-160]()
2.  **Face Enhancer:** `gfpgan-1024.onnx` [README.md:159-159]()

For download links and configuration, see [Model Download and Setup](#2.3).

Sources: [README.md:157-162](), [models/instructions.txt:1-4]()

---

## Troubleshooting & Verification

### Common Fixes
*   **Virtual Environment:** It is highly recommended to use a virtual environment (`venv`) to avoid package conflicts [README.md:166-168]().
*   **GUI Configuration:** The application UI styles are defined in `modules/ui.json`, ensuring consistent appearance across platforms [modules/ui.json:1-158]().

### Verification
Run the application using:
```bash
python run.py
```
If successful, the GUI will launch.

Sources: [README.md:166-181](), [modules/ui.json:1-158]()

---

# Page: Basic Installation

# Basic Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/ui.json](modules/ui.json)
- [requirements.txt](requirements.txt)
- [run-cuda.bat](run-cuda.bat)

</details>



This page provides technical instructions for the standard manual installation of Deep-Live-Cam across Windows, Linux, and macOS. While a pre-built version exists for non-technical users, the manual setup allows for greater environment control, precise dependency management via `requirements.txt`, and access to the latest open-source updates.

## Installation Overview

The installation process transforms a clean Python environment into a functional deepfake suite by resolving complex dependencies including `onnxruntime` or `onnxruntime-gpu` for model execution, `insightface` for facial analysis, and underlying platform multimedia tools.

### Implementation Flow

Diagram: Environment and Startup Flow
```mermaid
flowchart TD
    subgraph EnvironmentSetup["Environment Setup"]
        Python["Python3.14 (Supported 3.11-3.14)"] --> Venv["python -m venv venv"]
        Venv --> Activate["Activate Environment"]
    end

    subgraph DependencyResolution["Dependency Resolution"]
        Activate --> PipReq["pip install -r requirements.txt"]
        PipReq --> NativeDeps["Platform Native Runtimes<br/>(Visual Studio / brew)"]
    end

    subgraph ModelDeployment["Model Deployment"]
        NativeDeps --> Download["Download ONNX Models<br/>(gfpgan-1024.onnx, inswapper_128_fp16.onnx)"]
        Download --> ModelsDir["Place in /models directory"]
    end

    subgraph Execution["Execution Entry Point"]
        ModelsDir --> Run["python run.py"]
        Run --> CoreRun["modules.core.run()"]
    end

    style EnvironmentSetup stroke-dasharray: 5 5
    style DependencyResolution stroke-dasharray: 5 5
```
Sources: [README.md:144-190](), [requirements.txt:1-18]()

## Platform-Specific Prerequisites

Before cloning the repository, each operating system requires specific low-level libraries to handle C++ extensions, compilation, and media encoding.

| Platform | Required Tool / Runtime | Purpose |
| :--- | :--- | :--- |
| **Windows** | Visual Studio 2022 Build Tools Runtimes | Compiling native Python extensions |
| **Windows** | FFmpeg | Video frame extraction and encoding |
| **macOS** | Homebrew (`brew`) | Package management for Python and build tools |
| **Linux** | Python 3.14 Dev headers / python3-venv | Required for building `insightface` and `opencv` |

Sources: [README.md:144-190]()

## Step-by-Step Setup

### 1. Repository Initialization
Clone the source code repository and enter the project directory.
```bash
git clone --depth 1 https://github.com/hacksider/Deep-Live-Cam.git
cd Deep-Live-Cam
```
Sources: [README.md:152-155]()

### 2. Environment and Dependency Installation
Deep-Live-Cam uses `requirements.txt` to manage its dependency tree, which includes `onnxruntime` variants, `insightface`, and `PySide6`.

#### Windows
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```
Sources: [README.md:169-174](), [requirements.txt:1-18]()

#### Linux
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
Sources: [README.md:175-181]()

#### macOS (Apple Silicon)
Apple Silicon (M1 through M5) targets specific builds like `onnxruntime` for `arm64`.
```bash
brew install python@3.14
python3.14 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```
Sources: [README.md:183-190](), [requirements.txt:12-12]()

### 3. Model Download
The system requires pre-trained ONNX weights for face swapping and enhancement. These must be placed in the `models/` directory as specified by model instructions.
- **Inswapper**: `inswapper_128_fp16.onnx`
- **GFPGAN**: `gfpgan-1024.onnx`

Sources: [README.md:158-162](), [models/instructions.txt:1-4]()

## Application Entry Point and DLL Management

When executing `python run.py`, the initialization logic performs critical environment patching before starting the application core. This handles OS-specific library resolution, such as Windows DLL directories and Linux shared object paths.

### DLL Injection Logic

Diagram: Platform DLL Injection Architecture
```mermaid
graph TD
    Start["python run.py Execution"] --> PlatformCheck{"sys_platform Check"}
    
    PlatformCheck -- "win32" --> WinDLL["Scan site-packages/nvidia/bin"]
    WinDLL --> AddDLL["os.add_dll_directory()"]
    
    PlatformCheck -- "linux" --> LinLD["Scan site-packages/nvidia/lib"]
    LinLD --> CDLL["ctypes.CDLL(lib.so, RTLD_GLOBAL)"]
    
    AddDLL --> Banner["modules.platform_info.print_banner()"]
    CDLL --> Banner
    
    Banner --> Core["modules.core.run()"]
```

### Key Initialization Functions and Behaviors
- `os.add_dll_directory()`: Registers paths for `onnxruntime-gpu` dependencies on Windows.
- `ctypes.CDLL()` with `RTLD_GLOBAL`: Makes NVIDIA runtime symbols available globally on Linux environments.
- `modules.core.run()`: Main execution entry point invoked after environment validation.

Sources: [run.py:1-75]()

## Configuration and UI Styles
The application utilizes a JSON configuration file for styling GUI components through `PySide6`, incorporating platform-specific font defaults.

| Platform | Default Font Family | Size |
| :--- | :--- | :--- |
| **Windows** | Corbel | 18 |
| **macOS** | Avenir | 18 |
| **Linux** | Montserrat | 18 |

Sources: [modules/ui.json:138-154](), [requirements.txt:9-9]()

## Verification
To verify the standard installation using CPU fallback, run:
```bash
python run.py
```
For NVIDIA CUDA-enabled environments, execution can be initiated via batch configuration scripts:
```bash
run-cuda.bat
```
Successful initialization prints the platform banner and launches the graphical interface.

Sources: [run-cuda.bat:1](), [README.md:1-190]()

---

# Page: GPU Acceleration Setup

# GPU Acceleration Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [run-cuda.bat](run-cuda.bat)
- [run-directml.bat](run-directml.bat)

</details>



This document provides instructions for setting up GPU acceleration in Deep-Live-Cam to significantly improve face swapping performance. Proper GPU acceleration is critical for achieving real-time processing speeds in live mode and faster rendering for video files.

## Supported Execution Providers

Deep-Live-Cam utilizes the ONNX Runtime to support multiple hardware acceleration backends (execution providers). The system dynamically determines available providers and configures the environment accordingly [modules/core.py:60]().

### Provider Detection Workflow
The following diagram illustrates how the system identifies and selects hardware acceleration backends during initialization.

```mermaid
flowchart TD
    subgraph "Deep-Live-Cam Core"
        START["run.py"] --> PARSE["modules.core.parse_args()"]
    end

    subgraph "Hardware Abstraction"
        PARSE --> SUGGEST["modules.core.suggest_execution_providers()"]
        SUGGEST --> ORT["onnxruntime.get_available_providers()"]
    end

    subgraph "Execution Providers"
        ORT --> CUDA["'CUDAExecutionProvider'\n(NVIDIA GPUs)"]
        ORT --> DML["'DMLExecutionProvider'\n(DirectML - Windows AMD/Intel)"]
        ORT --> CoreML["'CoreMLExecutionProvider'\n(Apple Silicon/Intel)"]
        ORT --> OV["'OpenVINOExecutionProvider'\n(Intel CPUs/iGPUs)"]
        ORT --> ROCM["'ROCMExecutionProvider'\n(AMD GPUs on Linux)"]
        ORT --> CPU["'CPUExecutionProvider'\n(Fallback)"]
    end

    subgraph "System Constraints"
        CUDA -.-> OMP["os.environ['OMP_NUM_THREADS'] = '6'"]
    end
```
Sources: [modules/core.py:4-5](), [modules/core.py:60](), [README.md:191-274]()

## Acceleration Provider Selection

Users can specify the provider via the `--execution-provider` argument [modules/core.py:60]().

| Hardware | Recommended Provider | Argument | Required Dependencies |
|----------|----------------------|----------|-----------------------|
| NVIDIA GPU | CUDA | `cuda` | CUDA Toolkit, cuDNN [README.md:195-196]() |
| AMD GPU (Windows) | DirectML | `dml` | `onnxruntime-directml` [README.md:246-259]() |
| Apple M1/M2/M3 | CoreML | `coreml` | Python, `onnxruntime-silicon` [README.md:156-168]() |
| AMD GPU (Linux) | ROCM | `rocm` | ROCm stack, `onnxruntime-rocm` [README.md:276-289]() |
| Intel CPU/iGPU | OpenVINO | `openvino` | `onnxruntime-openvino` [README.md:261-274]() |

Sources: [modules/core.py:60](), [README.md:195-289]()

## GPU Acceleration Architecture

The following diagram bridges the Natural Language configuration to the internal Code Entities responsible for managing the execution pipeline.

```mermaid
graph TD
    subgraph "CLI / UI Input"
        EP_ARG["--execution-provider"]
        ET_ARG["--execution-threads"]
    end

    subgraph "Global State [modules.globals]"
        G_EP["modules.globals.execution_providers"]
        G_ET["modules.globals.execution_threads"]
    end

    subgraph "Core Logic [modules.core]"
        DECODE["decode_execution_providers()"]
        SUGGEST_EP["suggest_execution_providers()"]
    end

    subgraph "Processing [modules.processors.frame.core]"
        LOAD_PROC["get_frame_processors_modules()"]
        SWAPPER["face_swapper.py"]
        ENHANCER["face_enhancer.py"]
    end

    EP_ARG --> DECODE
    DECODE --> G_EP
    ET_ARG --> G_ET

    G_EP --> LOAD_PROC
    LOAD_PROC --> SWAPPER
    LOAD_PROC --> ENHANCER
    
    SWAPPER --> ORT["onnxruntime.InferenceSession"]
    ENHANCER --> ORT
```
Sources: [modules/core.py:89-90](), [modules/core.py:60-61](), [modules/processors/frame/core.py:29]()

## Hardware-Accelerated Video I/O

Deep-Live-Cam optimizes video encoding and decoding by selecting hardware-specific encoders based on the active execution provider [modules/utilities.py:89-90]().

```mermaid
graph LR
    subgraph "Encoder Selection Logic [modules.utilities.create_video]"
        CHECK_PROV{"Check modules.globals.execution_providers"}
        CUDA_ENC["NVENC (NVIDIA)"]
        DML_ENC["AMF (AMD/Intel)"]
        CPU_ENC["Software (libx264/libx265)"]
    end

    CHECK_PROV -- "CUDAExecutionProvider" --> CUDA_ENC
    CHECK_PROV -- "DmlExecutionProvider" --> DML_ENC
    CHECK_PROV -- "Otherwise" --> CPU_ENC

    CUDA_ENC --> FF_NV["-c:v h264_nvenc / hevc_nvenc"]
    DML_ENC --> FF_AMF["-c:v h264_amf / hevc_amf"]
    CPU_ENC --> FF_SW["-c:v libx264 / libx265"]
```
Sources: [modules/utilities.py:90-130](), [modules/utilities.py:155]()

## Setup Instructions by Provider

### CUDA (NVIDIA GPUs)
Note that the application sets `OMP_NUM_THREADS` to '6' when CUDA is detected to optimize performance [modules/core.py:4-5]().

1.  **Toolkit & Dependencies**: Install the appropriate CUDA Toolkit and cuDNN versions compatible with your PyTorch and ONNX Runtime builds [README.md:196-198]().
2.  **Python Packages**:
    ```bash
    pip install -U torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cu128
    pip uninstall onnxruntime onnxruntime-gpu
    pip install onnxruntime-gpu==1.19.2
    ```
3.  **Run**: `python run.py --execution-provider cuda` or use `run-cuda.bat` [run-cuda.bat:1]().

Sources: [README.md:193-210](), [modules/core.py:4-5](), [run-cuda.bat:1]()

### CoreML (Apple Silicon)
Deep-Live-Cam requires specific versions for macOS stability [README.md:156]().

1.  **Environment**: Use Homebrew to install Python and required Tkinter bindings [README.md:157-160]().
2.  **Dependencies**:
    ```bash
    pip uninstall onnxruntime onnxruntime-silicon
    pip install onnxruntime-silicon==1.16.2
    ```
3.  **Run**: `python run.py --execution-provider coreml` [README.md:228]()

Sources: [README.md:151-169](), [README.md:212-229]()

### DirectML (Windows AMD/Intel)
Recommended for users with non-NVIDIA GPUs on Windows.

1.  **Dependencies**:
    ```bash
    pip uninstall onnxruntime onnxruntime-directml
    pip install onnxruntime-directml==1.15.1
    ```
2.  **Run**: `python run.py --execution-provider dml` or use `run-directml.bat` [run-directml.bat:1]().

Sources: [README.md:246-259](), [run-directml.bat:1]()

## Advanced Configuration

The application provides functions to automatically suggest optimal settings based on hardware detection.

| Function | Logic | Source |
|----------|-------|--------|
| `suggest_execution_threads()` | Returns `8` if a GPU provider is active, else defaults to CPU count | [modules/core.py:61]() |
| `suggest_max_memory()` | Estimates safe RAM usage in GB | [modules/core.py:59]() |
| `decode_execution_providers()` | Maps short names (e.g., 'cpu') to ORT provider strings | [modules/core.py:89]() |

### Memory Management
The `--max-memory` flag [modules/core.py:59]() limits the RAM available to the process. This is particularly important when running high-resolution face enhancement models alongside face swapping [modules/core.py:46]().

Sources: [modules/core.py:59-61](), [modules/core.py:89-90]()

---

# Page: Model Download and Setup

# Model Download and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/model_downloader.py](modules/model_downloader.py)
- [modules/paths.py](modules/paths.py)

</details>



This document explains how to download, manage, and configure the required AI models (including `inswapper`, `GFPGAN`, `GPEN`, and InsightFace packs) that power Deep-Live-Cam's face swapping and enhancement features.

For general installation, see [2.1 Basic Installation](). For GPU configuration, see [2.2 GPU Acceleration Setup]().

---

## Required Models Overview

Deep-Live-Cam utilizes several ONNX-formatted models for face detection, analysis, swapping, and enhancement. The application's automated download manager (`modules/model_downloader.py`) tracks these models and their expected sizes.

| Model File Name | Purpose | Approximate Size | Format |
|-----------------|---------|------------------|--------|
| `inswapper_128_fp16.onnx` | Half-precision face swapping inference | ~278 MB | ONNX | [modules/model_downloader.py:18]() |
| `inswapper_128.onnx` | Full-precision face swapping inference | ~554 MB | ONNX | [modules/model_downloader.py:17]() |
| `gfpgan-1024.onnx` | High-resolution face enhancement | ~366 MB | ONNX | [modules/model_downloader.py:19]() |
| `GPEN-BFR-256.onnx` | Face restoration (256x256) | ~76 MB | ONNX | [modules/model_downloader.py:20]() |
| `GPEN-BFR-512.onnx` | Face restoration (512x512) | ~284 MB | ONNX | [modules/model_downloader.py:21]() |
| `buffalo_l/*` | InsightFace detection & analysis pack | ~340 MB total | ONNX | [modules/model_downloader.py:22-26]() |

**Sources:** [modules/model_downloader.py:16-27](), [models/instructions.txt:1-4]()

---

## Model Downloader Implementation

The model management system is implemented in `modules/model_downloader.py`. It handles remote URL resolution from HuggingFace (`hacksider/deep-live-cam`), thread-safe downloading with `.part` staging files, resume capabilities via HTTP Range headers, and file size validation.

### Key Functions and Classes

- `resolve_url(name: str) -> str`: Constructs the full HuggingFace download URL for a given model path [modules/model_downloader.py:48-49]().
- `local_path(name: str, dest_dir: Optional[str] = None) -> str`: Resolves the absolute filesystem path within `MODELS_DIR` (`modules/paths.py`) [modules/model_downloader.py:52-56](), [modules/paths.py:1-6]().
- `is_present(name: str, dest_dir: Optional[str] = None) -> bool`: Verifies whether a model file exists on disk and is non-empty [modules/model_downloader.py:62-64]().
- `_download(name: str, url: str, target: str, size: Optional[int]) -> bool`: Handles HTTP downloading with progress bars (`tqdm`), chunked writing (`CHUNK_SIZE`), and partial resume logic [modules/model_downloader.py:67-132]().
- `ensure_model(name: str, quiet: bool = False, dest_dir: Optional[str] = None) -> Optional[str]`: Thread-safe wrapper that checks if a model is present and triggers a download if missing [modules/model_downloader.py:135-148]().
- `ensure_insightface_pack(name: str = "buffalo_l") -> bool`: Ensures all component weights for the InsightFace detection pack are present in `~/.insightface/models/` [modules/model_downloader.py:162-178]().

**Sources:** [modules/model_downloader.py:1-178](), [modules/paths.py:1-6]()

---

## Architecture and Data Flow

### System-to-Code Entity Mapping
This diagram maps high-level model configuration concepts to the underlying code entities in `modules/model_downloader.py` and `modules/paths.py`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        M1["Face Swapper Model"]
        M2["Face Enhancer Model"]
        M3["InsightFace Detection Pack"]
    end

    subgraph "Code Entity Space"
        MP["modules/paths.py (MODELS_DIR)"]
        MD["modules/model_downloader.py"]
        MS["MODEL_SIZES (Dict)"]
        EM["ensure_model()"]
        EIP["ensure_insightface_pack()"]
    end

    M1 -.->|Mapped in| MS
    M2 -.->|Mapped in| MS
    M3 -.->|Managed via| EIP

    MP -->|Defines root| MD
    MS -->|Lookup size| EM
    EM -->|Downloads to| MP
    EIP -->|Downloads to| MP
```
**Sources:** [modules/model_downloader.py:16-27](), [modules/model_downloader.py:135-178](), [modules/paths.py:1-6]()

### Model Download and Verification Sequence
When models are requested by execution modules, `ensure_model` coordinates thread-safe validation and fetching.

```mermaid
sequenceDiagram
    participant Caller as Frame Processor
    participant Downloader as modules/model_downloader.py
    participant Disk as models/ Directory
    participant HF as HuggingFace Repo

    Caller->>Downloader: ensure_model("inswapper_128_fp16.onnx")
    Downloader->>Downloader: _lock_for(target)
    Downloader->>Disk: is_present()
    alt File Missing or Corrupt
        Downloader->>HF: HTTP GET with Range Headers
        HF---Downloader: Stream Chunks (.part file)
        Downloader->>Disk: Validate size & rename to target
    else File Verified
        Disk---Downloader: Return valid path
    end
    Downloader---Caller: Return absolute file path
```
**Sources:** [modules/model_downloader.py:41-148]()

---

## Troubleshooting Model Issues

| Issue / Symptom | Root Cause | Code Reference / Resolution |
|-----------------|------------|-----------------------------|
| `Model not found` warning | Missing `.onnx` files in the `models/` directory | Place files manually or let `ensure_model()` fetch them [modules/model_downloader.py:141-145](). |
| Download interrupted or size mismatch | Incomplete download or network timeout | `_download()` deletes mismatched `.part` files and retries [modules/model_downloader.py:118-125](). |
| SSL Certificate verification error (macOS) | Python SSL context restrictions on macOS | `_ssl_context()` provides an unverified context on macOS [modules/model_downloader.py:35-38](). |

**Sources:** [modules/model_downloader.py:35-38](), [modules/model_downloader.py:118-148]()

---

# Page: User Guide

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/ui.py](modules/ui.py)

</details>



Deep-Live-Cam provides real-time face swapping and image/video enhancement capabilities across three primary modes: static image processing, video file processing, and live webcam streaming [README.md:1-12](). This page provides a high-level overview of application workflows, configuration options, and processing pipelines. 

For detailed instructions and deep dives, refer to the child pages:
- **[Getting Started](#3.1)** — Quick start guide covering basic workflow for first-time users
- **[User Interface Overview](#3.2)** — Detailed walkthrough of the GUI components, controls, and workflows [modules/ui.py:1-53]()
- **[Image Processing](#3.3)** — How to process static images with face swapping and enhancement
- **[Video Processing](#3.4)** — Guide to processing video files including frame extraction, encoding options, and audio preservation
- **[Webcam and Live Mode](#3.5)** — Using the real-time webcam face swapping feature with live preview and streaming [modules/ui.py:1018-1359]()
- **[Face Mapping](#3.6)** — How to use face mapping to assign specific source faces to specific target faces [modules/face_analyser.py:57-67]()
- **[Configuration Options](#3.7)** — Comprehensive reference for all configuration flags and their effects [modules/globals.py:1-58]()
- **[Command Line Interface](#3.8)** — Reference for CLI arguments and headless batch processing

---

## Application Modes

The application entry point `run.py` initializes core execution flags and hands off control to the PySide6 user interface system defined in `modules/ui.py` [modules/ui.py:1-9](). Users can switch between static images, video files, and real-time live webcam streams.

```mermaid
graph TB
    Entry["run.py"]
    CoreInit["modules/core.py: setup()"]
    UIInit["modules/ui.py: init()"]
    
    Entry --> CoreInit
    CoreInit --> UIInit
    
    UIInit --> ImageMode["Image Mode"]
    UIInit --> VideoMode["Video Mode"]
    UIInit --> LiveMode["Live Mode"]
    
    ImageMode --> ImageProcess["process_image()"]
    VideoMode --> VideoProcess["process_video()"]
    LiveMode --> WebcamPreview["webcam_preview()"]
```
Sources: [modules/ui.py:1-9]()

For complete setup and initial execution steps, see [Getting Started](#3.1).

---

## Workflow Overview

The standard processing workflow involves selecting a source face image, specifying a target media file or live stream, configuring runtime parameters, and generating output [README.md:73-77](). When face mapping is enabled (`modules.globals.map_faces`), unique faces are extracted via `modules/face_analyser.py` to allow multi-face assignments [modules/face_analyser.py:57-67]().

```mermaid
sequenceDiagram
    participant User
    participant SelectSource["select_source_path()"]
    participant SelectTarget["select_target_path()"]
    participant AnalyzeTarget["analyze_target()"]
    participant StartProcessing["start_processing()"]
    
    User->>SelectSource: "Click Select a face"
    SelectSource->>SelectSource: "Load image & detect face"
    User->>SelectTarget: "Click Select a target"
    SelectTarget->>SelectTarget: "Load media (is_image/is_video)"
    User->>AnalyzeTarget: "Click Start"
    AnalyzeTarget->>StartProcessing: "Execute core.start()"
```
Sources: [modules/ui.py:1-78](), [modules/face_analyser.py:57-67]()

For detailed walkthroughs of individual modes, see [Image Processing](#3.3), [Video Processing](#3.4), and [Webcam and Live Mode](#3.5).

---

## Configuration Options

Global states and processing flags are managed centrally in `modules/globals.py` and synchronized with the PySide6 UI widgets defined in `modules/ui.py` [modules/ui.py:109-213]().

| Option | Global Variable | UI Component | Default | Description |
|--------|----------------|------------|---------|-------------|
| Keep FPS | `modules.globals.keep_fps` | QCheckBox | `True` | Preserve target video frame rate |
| Keep Frames | `modules.globals.keep_frames` | QCheckBox | `False` | Retain extracted temporary frames |
| Keep Audio | `modules.globals.keep_audio` | QCheckBox | `True` | Copy audio track to output video |
| Many Faces | `modules.globals.many_faces` | QCheckBox | `False` | Process all detected faces vs primary face |
| Map Faces | `modules.globals.map_faces` | QCheckBox | `False` | Enable source-target face mapping UI |
| Mouth Mask | `modules.globals.mouth_mask` | QCheckBox | `False` | Enable mouth region preservation |
| Transparency | `modules.globals.opacity` | QSlider | `1.0` | Face swap opacity blend factor |

Sources: [modules/globals.py:1-58](), [modules/ui.py:109-213]()

For a complete reference of all runtime flags, see [Configuration Options](#3.7).

---

## Webcam and Live Mode

Live mode uses a multi-threaded architecture within `modules/ui.py` to decouple frame capture, face analysis, neural network inference, and UI rendering, maintaining low-latency preview performance [modules/ui.py:1018-1359]().

```mermaid
graph TB
    subgraph CaptureThread["_capture_thread_func()"]
        VideoCap["VideoCapturer.read()"]
        CaptureQ["capture_queue"]
        VideoCap --> CaptureQ
    end
    
    subgraph DetectionThread["_detection_thread_func()"]
        LatestFrame["latest_frame_holder"]
        DetectFace["get_one_face() / get_many_faces()"]
        DetectionResult["detection_result dict"]
        
        LatestFrame --> DetectFace
        DetectFace --> DetectionResult
    end
    
    subgraph ProcessingThread["_processing_thread_func()"]
        GetCapture["capture_queue.get()"]
        ReadDetection["Read detection_result"]
        SwapFace["face_swapper.swap_face()"]
        ProcessedQ["processed_queue"]
        
        GetCapture --> ReadDetection
        ReadDetection --> SwapFace
        SwapFace --> ProcessedQ
    end
```
Sources: [modules/ui.py:1018-1359]()

For full details on camera selection and stream configuration, see [Webcam and Live Mode](#3.5).

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [run.py](run.py)

</details>



This page provides a quick start guide for first-time users of Deep-Live-Cam. It covers launching the application, understanding the basic workflow, and completing your first face swap. This assumes you have already completed the installation process described in the installation guide.

For detailed information about the user interface, see [User Interface Overview](#3.2). For specific processing modes, see [Image Processing](#3.3), [Video Processing](#3.4), or [Webcam and Live Mode](#3.5). For command-line automation, see [Command Line Interface](#3.8).

Sources: [README.md:1-5]()

---

## Launching the Application

Deep-Live-Cam can be launched in multiple ways depending on your needs and platform.

### GUI Mode (Default)

The graphical user interface is the recommended mode for interactive use. Launch the application without any command-line arguments to start in GUI mode:

```bash
python run.py
```

This executes the main entry point at `run.py` [run.py:98-99](), which sets up environment variables for DLL/library paths [run.py:8-91]() and then calls `core.run()` [run.py:98-99]() to initialize the application.

Sources: [run.py:1-99]()

### CLI Mode (Headless)

For automation and scripting, Deep-Live-Cam supports headless operation via command-line arguments. Providing a source image path activates CLI mode.

Sources: [run.py:1-99]()

### Entry Points Architecture

```mermaid
graph TD
    subgraph "Entry Point"
        RunPy["run.py"]
    end
    
    subgraph "Initialization"
        EnvSetup["Environment Setup<br/>os.add_dll_directory() / ctypes.CDLL"]
        CoreRun["core.run()"]
    end
    
    subgraph "Mode Dispatch"
        ModeCheck{"Arguments Provided?"}
        GUIMode["GUI Mode<br/>PySide6 Interface"]
        CLIMode["CLI Mode<br/>Headless Processing"]
    end

    RunPy --> EnvSetup
    EnvSetup --> CoreRun
    CoreRun --> ModeCheck
    ModeCheck -->|"No (--source absent)"| GUIMode
    ModeCheck -->|"Yes (--source present)"| CLIMode
```

Sources: [run.py:1-99]()

---

## First Run Experience

When launching Deep-Live-Cam for the first time, the application performs initialization and requires the underlying AI models to be present in the `models/` directory.

### Model Downloads

As documented in `models/instructions.txt`, required ONNX models must be placed in the `models/` directory [models/instructions.txt:1-4]():
- `inswapper_128_fp16.onnx` [README.md:160]()
- `gfpgan-1024.onnx` [README.md:159]()

Sources: [README.md:157-163](), [models/instructions.txt:1-4]()

---

## Basic Workflow Overview

Deep-Live-Cam follows a simple three-step workflow regardless of the processing mode.

### Core Processing Workflow

```mermaid
graph LR
    subgraph "Workflow Steps"
        Step1["1. Select Face<br/>source image"] --> Step2["2. Select Target<br/>camera or media"]
        Step2 --> Step3["3. Process<br/>Start live / process"]
    end
    
    subgraph "Execution"
        Step3 --> Output["Output Media"]
    end
```

As highlighted in the quick start summary, live deepfakes can be achieved in just 3 clicks [README.md:73-77]():
1. Select a face [README.md:75]()
2. Select which camera to use [README.md:76]()
3. Press live! [README.md:77]()

Sources: [README.md:73-77]()

---

## Quick Start Examples

### Example 1: Live Webcam Mode

1. Launch the application: `python run.py` [run.py:1-99]().
2. In the GUI:
   - Select your source face image.
   - Choose your target camera.
   - Press live [README.md:73-77]().

Sources: [README.md:73-77](), [run.py:1-99]()

---

# Page: User Interface Overview

# User Interface Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/ui.json](modules/ui.json)
- [modules/ui.py](modules/ui.py)
- [modules/ui_tooltip.py](modules/ui_tooltip.py)
- [requirements.txt](requirements.txt)

</details>



This document provides a detailed walkthrough of the Deep-Live-Cam graphical user interface (GUI), describing all components, controls, and workflows available to users. The UI is built using **PySide6** (Qt for Python) and provides access to face swapping, enhancement, live preview, and face mapping features.

For information about command-line operation without the UI, see [Command Line Interface](). For details on the underlying UI system architecture, see [User Interface System]().

**Sources:** [modules/ui.py:1-52]()

## Main Window Architecture

The main application window (`MainWindow`) is the primary control center. It utilizes a modern dark stylesheet defined in the `QSS` constant [modules/ui.py:111-213](). The layout is managed via `QVBoxLayout` and `QGridLayout` to ensure responsiveness across different screen resolutions.

```mermaid
graph TB
    subgraph "Main Window (MainWindow)"
        subgraph "Media Selection Group"
            source_label["source_label<br/>QLabel<br/>Source face preview"]
            target_label["target_label<br/>QLabel<br/>Target media preview"]
        end
        
        subgraph "Action Controls"
            select_face["Select a face<br/>QPushButton"]
            random_face["Random<br/>QPushButton"]
            swap_button["Swap<br/>QPushButton"]
            select_target["Select a target<br/>QPushButton"]
        end
        
        subgraph "Processing Toggles"
            keep_fps["keep_fps_checkbox<br/>QCheckBox"]
            keep_frames["keep_frames_checkbox<br/>QCheckBox"]
            keep_audio["keep_audio_checkbox<br/>QCheckBox"]
            many_faces["many_faces_checkbox<br/>QCheckBox"]
            map_faces["map_faces_checkbox<br/>QCheckBox"]
            nsfw_filter["nsfw_filter_checkbox<br/>QCheckBox"]
        end
        
        subgraph "Enhancement & Masking"
            enhancer_dropdown["enhancer_combo<br/>QComboBox"]
            transparency_slider["transparency_slider<br/>QSlider"]
            sharpness_slider["sharpness_slider<br/>QSlider"]
            mouth_mask_slider["mouth_mask_size_slider<br/>QSlider"]
        end
        
        subgraph "Execution Controls"
            camera_combo["camera_combo<br/>QComboBox"]
            start_button["Start<br/>QPushButton"]
            preview_button["Preview<br/>QPushButton"]
            live_button["Live<br/>QPushButton"]
        end
        
        status_label["status_label<br/>QLabel<br/>Status messages"]
    end
    
    select_face --> select_source_path
    random_face --> fetch_random_face
    swap_button --> swap_faces_paths
    select_target --> select_target_path
    start_button --> analyze_target
    preview_button --> toggle_preview
    live_button --> live_mapper_or_webcam
    
    keep_fps -.-> modules.globals.keep_fps
    many_faces -.-> modules.globals.many_faces
    transparency_slider -.-> modules.globals.opacity
    mouth_mask_slider -.-> modules.globals.mouth_mask_size
```

**Sources:** [modules/ui.py:1550]()

## Widget Reference Table

The following table lists primary UI controls and their association with the internal state:

| Widget Variable | Type | Function | Global State Association |
|:---|:---|:---|:---|
| `self.source_label` | `QLabel` | Displays source face image preview | `modules.globals.source_path` |
| `self.target_label` | `QLabel` | Displays target media preview | `modules.globals.target_path` |
| `select_face_btn` | `QPushButton` | Opens file dialog for source face | `modules.globals.source_path` |
| `random_face_btn` | `QPushButton` | Fetches face from thispersondoesnotexist.com | `modules.globals.source_path` |
| `swap_faces_btn` | `QPushButton` | Swaps source and target paths | - |
| `keep_fps_checkbox` | `QCheckBox` | Preserve original video frame rate | `modules.globals.keep_fps` |
| `many_faces_checkbox` | `QCheckBox` | Swap all detected faces | `modules.globals.many_faces` |
| `map_faces_checkbox` | `QCheckBox` | Enable face mapping UI | `modules.globals.map_faces` |
| `nsfw_filter_checkbox` | `QCheckBox` | Enable NSFW content detection | `modules.globals.nsfw_filter` |
| `enhancer_combo` | `QComboBox` | Select face enhancement model | `modules.globals.fp_ui` |
| `transparency_slider` | `QSlider` | Blend between original/swapped (opacity) | `modules.globals.opacity` |
| `mouth_mask_size_slider` | `QSlider` | Control mouth mask size (0-100) | `modules.globals.mouth_mask_size` |
| `camera_combo` | `QComboBox` | Select camera device for live mode | - |
| `start_btn` | `QPushButton` | Begin batch processing | - |
| `preview_btn` | `QPushButton` | Toggle preview window | - |
| `live_btn` | `QPushButton` | Start live webcam mode | - |

**Sources:** [modules/ui.py:1550]()

## State Persistence System

The UI persists user configuration across sessions using a JSON-based state management system. This ensures that checkboxes, sliders, and dropdown selections are restored upon application restart.

```mermaid
flowchart LR
    subgraph "Initialization"
        init["init()<br/>modules/ui.py:113"]
        win_init["MainWindow.__init__()"]
        load_state["load_switch_states()<br/>modules/ui.py:2158"]
        json_file["switch_states.json"]
    end
    
    subgraph "Interaction"
        evt["Widget Event<br/>(toggled/valueChanged)"]
        update_glob["Update modules.globals"]
        save_state["save_switch_states()<br/>modules/ui.py:2128"]
    end
    
    init --> win_init
    win_init --> load_state
    load_state -- "Read" --> json_file
    json_file -.->|Apply| modules.globals
    
    evt --> update_glob
    update_glob --> save_state
    save_state -- "Write" --> json_file
```

The `save_switch_states()` function [modules/ui.py:1550]() serializes:
- Processing flags: `keep_fps`, `keep_audio`, `keep_frames`, `many_faces`, `map_faces`.
- Enhancement settings: `fp_ui` (processor toggles), `mouth_mask_size`, `opacity`, `sharpness`.
- Live mode settings: `live_mirror`, `live_resizable`, `show_fps`.

**Sources:** [modules/ui.py:1550]()

## Preview Window System

The `PreviewWindow` class [modules/ui.py:1550]() provides a real-time visualization of processing parameters on the selected target media. It is managed by the `toggle_preview()` function [modules/ui.py:1550]().

### Preview Behavior
- **Static Images**: Displays a single processed frame.
- **Videos**: Includes a `QSlider` for frame scrubbing. When the slider moves, `update_preview(frame_number)` [modules/ui.py:1550]() is called, which:
    1. Extracts the frame via `get_video_frame()`.
    2. Processes it through active modules in `get_frame_processors_modules()`.
    3. Updates the `preview_label` with the resulting `QPixmap`.

**Sources:** [modules/ui.py:1550](), [modules/ui.py:1550]()

## Face Mapping Popups

When `map_faces` is enabled, the application uses specialized dialogs to associate source faces with target faces detected in the media.

### Standard Mapper Dialog
The `MapperDialog` [modules/ui.py:1550]() is triggered during the `analyze_target` workflow [modules/ui.py:1550](). It identifies unique faces in the target using `get_unique_faces_from_target_image` or `get_unique_faces_from_target_video` [modules/ui.py:1550]().

### Live Mapper Dialog
The `LiveMapperDialog` [modules/ui.py:1550]() allows for dynamic mapping in webcam mode. Users can add blank mapping slots via `add_blank_map()` and assign source/target images to each slot. These mappings are simplified into a `simple_map` for the real-time processing pipeline [modules/ui.py:1550]().

**Sources:** [modules/ui.py:1550](), [modules/ui.py:1550]()

## Live Webcam Preview Architecture

The webcam system uses a high-performance, multi-threaded architecture to decouple capture, processing, and rendering.

```mermaid
graph TB
    subgraph "UI Thread (MainWindow)"
        display_timer["QTimer (16ms)<br/>_display_next_frame()"]
        ui_update["preview_label.setPixmap()"]
    end
    
    subgraph "Worker Threads"
        cap_thread["_capture_thread_func<br/>modules/ui.py:3776"]
        det_thread["_detection_thread_func<br/>modules/ui.py:3806"]
        proc_thread["_processing_thread_func<br/>modules/ui.py:3834"]
    end
    
    subgraph "Communication"
        cap_queue["capture_queue<br/>(Queue maxsize=2)"]
        proc_queue["processed_queue<br/>(Queue maxsize=2)"]
        frame_buffer["latest_frame_holder[0]<br/>(Shared Buffer)"]
    end
    
    cap_thread -->|Raw Frame| cap_queue
    cap_queue --> proc_thread
    proc_thread -->|Update| frame_buffer
    frame_buffer --> det_thread
    det_thread -->|Face Data| proc_thread
    proc_thread -->|Processed Frame| proc_queue
    proc_queue --> display_timer
    display_timer --> ui_update
```

### Threading Logic
- **Capture Thread**: Reads from `VideoCapturer` and pushes to `capture_queue`. It drops frames if the queue is full to ensure low latency [modules/ui.py:1550]().
- **Detection Thread**: Periodically analyzes the latest frame in the buffer to update face embeddings and locations without blocking the main swap loop [modules/ui.py:1550]().
- **Processing Thread**: Pulls raw frames, applies face swapping and enhancement using the latest detection data, and pushes to `processed_queue` [modules/ui.py:1550]().

**Sources:** [modules/ui.py:1550]()

## Camera Selection Logic

Camera detection is platform-dependent to ensure stability.

- **Windows**: Uses `pygrabber.dshow_graph.FilterGraph` to enumerate friendly names of DirectShow devices [modules/ui.py:79-81](), [modules/ui.py:1550]().
- **macOS/Linux**: Probes indices (0-9) using `cv2.VideoCapture` to check for available streams [modules/ui.py:1550]().
- **Safety**: On macOS, specific logic prevents probing invalid indices that might trigger `OBSENSOR` driver crashes [modules/ui.py:1550]().

**Sources:** [modules/ui.py:1550]()

## Tooltip System

A lightweight `ToolTip` class [modules/ui_tooltip.py:6-12]() is used to provide contextual help. It binds to `<Enter>` and `<Leave>` events to show a floating `CTkToplevel` window with descriptive text after a configurable delay [modules/ui_tooltip.py:13-26](). The tooltip positioning logic includes screen-clamping to ensure the window remains visible [modules/ui_tooltip.py:51-62]().

**Sources:** [modules/ui_tooltip.py:1-74]()

---

# Page: Image Processing

# Image Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/core.py](modules/core.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)

</details>



This document describes the workflow for processing static images in Deep-Live-Cam, including source/target selection, face detection, face swapping, enhancement, and output generation. For video processing workflows, see [Video Processing](3.4) [modules/core.py:178-199](). For real-time webcam face swapping, see [Webcam and Live Mode](3.5).

## Overview

Image processing in Deep-Live-Cam is the simplest operational mode, where a source face image is swapped onto one or more faces in a target image. Unlike video processing, there is no frame extraction or temporal processing required. The system loads both images into memory, detects faces, applies the configured frame processors, and saves the result via `modules.core.start()` [modules/core.py:178-199]().

The basic workflow is:
1. User selects a source face image via `modules.ui` [modules/ui.py:650-667]().
2. User selects a target image via `modules.ui` [modules/ui.py:693-715]().
3. Optional: Map specific source faces to specific target faces [modules/ui.py:472]().
4. System applies face swapping (`face_swapper`) and optional enhancement (`face_enhancer`) [modules/core.py:46]() via `modules.processors.frame.core`.
5. Result is saved to the specified output path using `imwrite_unicode` [modules/processors/frame/face_swapper.py:10]().

**Sources:** [modules/core.py:178-199](), [modules/core.py:72-76](), [modules/ui.py:472](), [modules/ui.py:650-715]()

## Image Selection Process

### Source Image Selection

The source image contains the face that will be swapped onto the target. Only image files are accepted as source inputs [modules/utilities.py:16-18]().

```mermaid
graph TD
    SelectSource["ui.select_source_path"] --> FileDialog["ctk.filedialog.askopenfilename"]
    FileDialog --> Validate["utilities.is_image"]
    Validate -->|Valid| StorePath["modules.globals.source_path"]
    Validate -->|Invalid| ClearPath["modules.globals.source_path = None"]
    StorePath --> UpdateDir["RECENT_DIRECTORY_SOURCE = dirname"]
    UpdateDir --> RenderPreview["ui.render_image_preview"]
    RenderPreview --> UpdateUI["source_label.configure"]
    ClearPath --> ClearUI["source_label.configure"]
```
*Figure 1: Source image selection data flow connecting UI actions to `modules.globals` and `modules.utilities`.*

The `select_source_path()` function handles source image selection through the UI:

| Step | Function Call | Global Variable Updated |
|------|---------------|------------------------|
| Open dialog | `ctk.filedialog.askopenfilename()` [modules/ui.py:650]() | - |
| Validate | `is_image(source_path)` [modules/utilities.py:16]() | - |
| Store path | - | `modules.globals.source_path` [modules/core.py:72]() |
| Update directory | - | `RECENT_DIRECTORY_SOURCE` |
| Render preview | `render_image_preview()` [modules/ui.py:650]() | - |
| Update UI | `source_label.configure()` [modules/ui.py:650]() | - |

**Sources:** [modules/ui.py:650-667](), [modules/utilities.py:16-18](), [modules/core.py:72]()

### Target Image Selection

The target image is the image that will be modified. It can be either an image or video file, but for image processing mode, only image files are relevant [modules/utilities.py:16-19]().

```mermaid
graph TD
    SelectTarget["ui.select_target_path"] --> FileDialog["ctk.filedialog.askopenfilename"]
    CheckType{"File type?"}
    FileDialog --> CheckType
    CheckType -->|is_image| ImagePath["Process as image"]
    CheckType -->|is_video| VideoPath["Process as video"]
    CheckType -->|Invalid| InvalidPath["Clear target_path"]
    
    ImagePath --> StoreImage["modules.globals.target_path"]
    StoreImage --> UpdateDirImage["RECENT_DIRECTORY_TARGET"]
    UpdateDirImage --> PreviewImage["ui.render_image_preview"]
    PreviewImage --> UpdateUIImage["target_label.configure"]
    
    VideoPath --> StoreVideo["modules.globals.target_path"]
    StoreVideo --> UpdateDirVideo["RECENT_DIRECTORY_TARGET"]
    UpdateDirVideo --> PreviewVideo["ui.render_video_preview"]
    PreviewVideo --> UpdateUIVideo["target_label.configure"]
    
    InvalidPath --> ClearGlobal["modules.globals.target_path = None"]
    ClearGlobal --> ClearUITarget["target_label.configure"]
```
*Figure 2: Target image and video selection control flow.*

**Sources:** [modules/ui.py:693-715](), [modules/utilities.py:16-19]()

### Swapping Source and Target

Deep-Live-Cam provides a convenience feature to swap the source and target images if both are image files via the UI controller [modules/ui.py:669-691]().

**Sources:** [modules/ui.py:669-691]()

## Processing Workflow

### Core Processing Pipeline

When the user clicks the "Start" button, the system initiates the processing pipeline in `modules.core.start()` [modules/core.py:178-199]().

```mermaid
graph TD
    StartButton["ui.select_output_path"] --> AnalyzeTarget["ui.analyze_target"]
    AnalyzeTarget --> CheckMapFaces{"modules.globals.map_faces"}
    CheckMapFaces -->|False| DirectProcess["core.start"]
    CheckMapFaces -->|True| InitMap["modules.globals.source_target_map = []"]
    InitMap --> CheckTargetType{"is_image or is_video"}
    CheckTargetType -->|Image| GetImageFaces["face_analyser.get_many_faces"]
    CheckTargetType -->|Video| GetVideoFaces["face_analyser.get_many_faces"]
    GetImageFaces --> CheckFaces{"len > 0"}
    GetVideoFaces --> CheckFaces
    CheckFaces -->|Yes| ShowMapper["ui.create_source_target_popup"]
    CheckFaces -->|No| NoFaces["modules.core.update_status"]
    ShowMapper --> UserMaps["User maps source to target"]
    UserMaps --> SubmitMaps["Submit button"]
    SubmitMaps --> ValidateMaps["ui.has_valid_map"]
    ValidateMaps -->|Yes| DirectProcess
    ValidateMaps -->|No| ErrorMsg["Show error"]
    DirectProcess --> SelectOutput["ui.select_output_path"]
    SelectOutput --> CallStart["core.start"]
```
*Figure 3: End-to-end image processing initialization pipeline.*

**Sources:** [modules/ui.py:462-552](), [modules/core.py:178-199]()

### Image Processing Execution

Once the output path is selected, the `start()` function in `modules/core.py` executes the actual processing [modules/core.py:178-199]().

Key observations:
- The target image is **copied** to the output path first via `shutil.copy2()` [modules/core.py:186-187]().
- Each frame processor modifies the output file **in-place** [modules/core.py:192-193]().
- The input path and output path are the same in the `process_image()` call [modules/core.py:193]().
- Resources are released after each processor completes [modules/core.py:194]().

**Sources:** [modules/core.py:178-199]()

## Face Detection and Mapping

### Unique Face Extraction from Images

When `map_faces` is enabled, the system extracts all unique faces from the target image to allow manual source-to-target pairing using `get_many_faces()` [modules/face_analyser.py:14-15]() and `imread_unicode()` [modules/processors/frame/face_swapper.py:10]().

**Sources:** [modules/ui.py:472](), [modules/face_analyser.py:14-15](), [modules/processors/frame/face_swapper.py:10-12]()

### Face Mapping UI for Images

The face mapping popup allows users to assign source faces to specific target faces via `create_source_target_popup()` [modules/ui.py:485-552]() and validated through `has_valid_map()` [modules/ui.py:554-604]().

**Sources:** [modules/ui.py:485-604]()

## Frame Processor Application

### Process Image Method

Each frame processor implements a `process_image()` method that handles image-specific processing. The interface is defined in the frame processor core.

### Face Swapper for Images

The face swapper processor's image handling utilizes the `inswapper_128.onnx` model. It features advanced blending techniques like Poisson blending (`_apply_poisson_blend`) to prevent jitter and "wobble" by deriving the mask from the swap's own affine transform (`_create_elliptical_mask`) [modules/processors/frame/face_swapper.py:33-122]().

| Step | Function/Method | Description |
|------|-----------------|-------------|
| 1. Load source | `get_one_face(imread_unicode(source_path))` [modules/processors/frame/face_swapper.py:10-12]() | Extract single face from source image |
| 2. Load target | `imread_unicode(target_path)` [modules/processors/frame/face_swapper.py:10]() | Load target image |
| 3. Detect target faces | `get_many_faces()` or `get_one_face()` [modules/processors/frame/face_swapper.py:12]() | Based on `many_faces` setting |
| 4. Swap faces | `swap_face()` | Apply inswapper model with affine transformations |
| 5. Post-process | `_apply_poisson_blend` [modules/processors/frame/face_swapper.py:68-122]() | Blends swapped region into original frame |
| 6. Save | `imwrite_unicode(output_path)` [modules/processors/frame/face_swapper.py:10]() | Write result |

**Sources:** [modules/processors/frame/face_swapper.py:10-122]()

### Face Enhancer for Images

The face enhancer uses GFPGAN (via `gfpgan-1024.onnx`) or GPEN models to improve face quality. It operates by aligning faces to a standard FFHQ template before inference and pasting them back with feathered blending [modules/processors/frame/face_enhancer.py:34-204]().

**Sources:** [modules/processors/frame/face_enhancer.py:13-204]()

## Output and Saving

### Output Path Selection

The output path is selected via a file save dialog (`ctk.filedialog.asksaveasfilename`) after processing is initiated [modules/ui.py:717-742]().

**Sources:** [modules/ui.py:717-742]()

### File I/O Operations

Deep-Live-Cam uses specialized I/O functions `imread_unicode` and `imwrite_unicode` to handle Unicode paths properly [modules/processors/frame/face_swapper.py:10](), ensuring compatibility across different operating systems and locales.

**Sources:** [modules/processors/frame/face_swapper.py:10](), [modules/processors/frame/face_enhancer.py:13]()

## Configuration Options for Image Processing

The following global configuration options managed in `modules.globals` and parsed via `modules.core.parse_args()` affect image processing behavior:

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `source_path` | str | None | Path to source face image [modules/core.py:72]() |
| `target_path` | str | None | Path to target image [modules/core.py:73]() |
| `output_path` | str | None | Path for output image [modules/core.py:74]() |
| `frame_processors` | list | `['face_swapper']` | Processors to apply [modules/core.py:75]() |
| `many_faces` | bool | False | Process all faces vs. best face [modules/core.py:80]() |
| `map_faces` | bool | False | Enable face mapping UI [modules/core.py:83]() |
| `nsfw_filter` | bool | False | Filter inappropriate content [modules/core.py:82]() |
| `mouth_mask` | bool | False | Preserve original mouth [modules/core.py:81]() |

**Sources:** [modules/core.py:31-89]()

## Preview Functionality

The preview system allows inspecting results in-memory before saving to disk via `init_preview()` and `update_preview()` [modules/ui.py:804-842]().

**Sources:** [modules/ui.py:804-842](), [modules/core.py:82]()

## Error Handling and Validation

### Pre-flight Checks

Before processing begins, the system performs validation via `pre_start()` and `pre_check()` functions in the respective processor modules [modules/processors/frame/face_swapper.py:68-81](), [modules/processors/frame/face_enhancer.py:46-64]().

**Sources:** [modules/processors/frame/face_swapper.py:68-81](), [modules/processors/frame/face_enhancer.py:46-64]()

### Runtime Error Handling

| Error Type | Handling | User Feedback |
|------------|----------|---------------|
| Model loading failure | Exception raised in enhancer initialization | "Failed to load GFPGAN ONNX model" [modules/processors/frame/face_enhancer.py:107-111]() |
| NSFW content detected | Early return in `modules.core.start()` [modules/core.py:188]() | "Processing ignored!" [modules/core.py:188]() |
| Face alignment failure | Return `(None, None)` | Handled silently by `_align_face` [modules/processors/frame/face_enhancer.py:139-140]() |

**Sources:** [modules/processors/frame/face_enhancer.py:107-111](), [modules/core.py:188](), [modules/processors/frame/face_enhancer.py:139-140]()

## Performance Considerations

### Hardware Acceleration

The `face_enhancer` and `face_swapper` utilize `onnxruntime` sessions with configured execution providers (e.g., CUDA, CoreML). Single-threading configurations are applied via environment variables in `modules.core` when execution providers are specified [modules/core.py:4-5]().

**Sources:** [modules/core.py:4-5](), [modules/processors/frame/face_enhancer.py:67-118]()

---

# Page: Video Processing

# Video Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/core.py](modules/processors/frame/core.py)
- [modules/utilities.py](modules/utilities.py)

</details>



## Purpose and Scope

This page provides a complete guide to video processing in Deep-Live-Cam, covering the workflow from video input through frame extraction, processing, and final video reconstruction. It details the implementation of both the traditional disk-based pipeline and the optimized in-memory processing pipeline.

Sources: `modules/processors/frame/core.py:117-127]`, `modules/utilities.py:64-190`

## Overview

Video processing in Deep-Live-Cam transforms target videos by applying face swapping and enhancement to each frame. The system supports two primary processing modes:
1.  **Disk-Based Pipeline**: Extracts video frames to temporary PNG files, processes them in parallel, and reconstructs the video using FFmpeg.
2.  **In-Memory Pipeline**: Uses FFmpeg pipes to stream raw frames directly through the processing modules, eliminating disk I/O bottlenecks.

The video processing logic is primarily implemented in `modules/processors/frame/core.py:117-238`, with FFmpeg utility functions provided by `modules/utilities.py:19-190`.

Sources: `modules/processors/frame/core.py:117-238`, `modules/utilities.py:19-190`

## Video Processing Pipeline

The complete video processing workflow consists of setup, extraction (or streaming), processing, and reconstruction phases.

### Process Flow Diagram

```mermaid
graph TB
    Input["User Selects Video File"] --> NSFWCheck{"NSFW Filter<br/>Enabled?"}
    
    NSFWCheck -->|"Yes"| NSFWTest["check_and_ignore_nsfw()"]
    NSFWCheck -->|"No"| FaceMapping
    NSFWTest -->|"Inappropriate"| Abort["Abort Processing"]
    NSFWTest -->|"Pass"| FaceMapping
    
    FaceMapping{"map_faces<br/>Enabled?"}
    FaceMapping -->|"Yes"| FaceAnalysis["get_unique_faces_from_target_video()"]
    FaceMapping -->|"No"| PipelineSelect
    FaceAnalysis --> PipelineSelect
    
    PipelineSelect{"Memory Mode?"}
    PipelineSelect -->|"In-Memory"| MemPipeline["process_video_in_memory()"]
    PipelineSelect -->|"Disk-Based"| DiskPipeline["Disk Pipeline<br/>extract_frames()"]

    DiskPipeline --> Extract["Phase 2: Frame Extraction<br/>extract_frames()"]
    Extract --> Process["Phase 3: Frame Processing<br/>multi_process_frame()"]
    Process --> CreateVid["Phase 4: Video Reconstruction<br/>create_video()"]
    
    MemPipeline --> AudioCheck
    CreateVid --> AudioCheck
    
    AudioCheck{"keep_audio<br/>Enabled?"}
    AudioCheck -->|"Yes"| RestoreAudio["Phase 5: Audio Restoration<br/>restore_audio()"]
    AudioCheck -->|"No"| MoveTemp["move_temp()"]
    
    RestoreAudio --> Cleanup
    MoveTemp --> Cleanup
    
    Cleanup["clean_temp()<br/>Delete temporary files"]
    Cleanup --> Complete["Processing Complete"]
```

Sources: `modules/processors/frame/core.py:117-127`, `modules/utilities.py:64-190`

## Optimized In-Memory Processing

The in-memory pipeline `modules/processors/frame/core.py:117-127` is designed to eliminate the disk I/O bottleneck caused by writing and reading thousands of PNG files.

### Mechanism
This pipeline utilizes `subprocess.Popen` to create two FFmpeg pipes:
1.  **Decoder Pipe**: Reads the source video and outputs raw `rgb24` frames to `stdout`.
2.  **Encoder Pipe**: Accepts processed `rgb24` frames from `stdin` and encodes them into the final video container.

### In-Memory Data Flow

```mermaid
graph LR
    Source["Source Video"] --> FFmpegDec["FFmpeg Decoder Pipe<br/>run_ffmpeg()"]
    FFmpegDec --> RawFrame["Raw numpy array<br/>np.frombuffer()"]
    RawFrame --> Processors["get_frame_processors_modules()<br/>process_frame()"]
    Processors --> EncFrame["Processed numpy array"]
    EncFrame --> FFmpegEnc["FFmpeg Encoder Pipe<br/>create_video()"]
    FFmpegEnc --> Output["Temp MP4 File<br/>get_temp_output_path()"]
```

### Implementation Details
- **Processor Execution**: Active frame processors are loaded via `get_frame_processors_modules` and applied sequentially to each frame `modules/processors/frame/core.py:151-155`.
- **Hardware Acceleration**: The encoder pipe automatically detects and uses hardware-accelerated encoders based on the `execution_providers` list in `modules.globals` `modules/utilities.py:90-129`.

Sources: `modules/processors/frame/core.py:117-155`, `modules/utilities.py:19-129`

## Disk-Based Processing

When in-memory processing is not used, the system falls back to a disk-based workflow.

### Frame Extraction
The `extract_frames()` function `modules/utilities.py:64-77` uses FFmpeg to decompose the video into a sequence of PNG images. It uses `-vsync 0` to prevent frame duplication and `-vf format=rgb24` for fast color conversion. The frames are stored in a temporary directory using the pattern `%04d.png` `modules/utilities.py:75`.

### Parallel Processing
Frames are processed in parallel using a `ThreadPoolExecutor` `modules/processors/frame/core.py:84-107`. The system uses a batching strategy to prevent memory overflow:
- **Batch Size**: Calculated based on thread count, capped at 32 frames per batch `modules/processors/frame/core.py:90`.
- **Execution**: The batch of frames is submitted to the executor, and the system waits for the batch to complete before starting the next one `modules/processors/frame/core.py:93-107`.

Sources: `modules/utilities.py:64-77`, `modules/processors/frame/core.py:84-107`

## Video Reconstruction and Encoding

After processing, frames are reassembled. The system dynamically selects the best encoder based on the user's hardware.

### Hardware-Accelerated Encoding
The `create_video()` function `modules/utilities.py:80-189` implements logic to map standard codecs to hardware-specific implementations:

| User Selection | Provider | FFmpeg Encoder | Optimized Settings |
| :--- | :--- | :--- | :--- |
| `libx264` | `CUDAExecutionProvider` | `h264_nvenc` | `-preset p7 -tune hq -rc vbr` |
| `libx265` | `CUDAExecutionProvider` | `hevc_nvenc` | `-preset p7 -tune hq -rc vbr` |
| `libx264` | `DmlExecutionProvider` | `h264_amf` | `-quality quality -rc vbr_latency` |
| `libx265` | `DmlExecutionProvider` | `hevc_amf` | `-quality quality -rc vbr_latency` |

### Fallback Mechanism
If a hardware encoder fails, the system automatically falls back to software encoding using `libx264` or `libx265` with a `medium` preset `modules/utilities.py:173-189`.

### Quality Control
Quality is controlled via the `video_quality` global parameter, which maps to:
- **NVENC**: `-cq` `modules/utilities.py:98`
- **AMF**: `-qp_i` / `-qp_p` `modules/utilities.py:119-120`
- **Software**: `-crf` `modules/utilities.py:135`

Sources: `modules/utilities.py:80-189`

## Audio and Metadata Preservation

### Audio Restoration
If `keep_audio` is enabled, the system uses FFmpeg to mux the audio from the original source into the newly encoded video.

### FPS Detection
The `detect_fps()` function `modules/utilities.py:42-61` uses `ffprobe` to extract the exact frame rate of the target video, ensuring temporal synchronization.

Sources: `modules/utilities.py:42-61`, `modules/utilities.py:80-189`

## Configuration and Threading

### Threading Strategy
The system optimizes performance by adjusting thread counts based on the execution provider. The `multi_process_frame` function distributes frame processing tasks across the specified `execution_threads` `modules/processors/frame/core.py:84-107`.

Sources: `modules/processors/frame/core.py:84-107`, `modules/utilities.py:19-39`

---

# Page: Webcam and Live Mode

# Webcam and Live Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/capturer.py](modules/capturer.py)
- [modules/platform_info.py](modules/platform_info.py)
- [modules/predicter.py](modules/predicter.py)
- [modules/ui.py](modules/ui.py)
- [modules/video_capture.py](modules/video_capture.py)

</details>



## Purpose and Scope

This page provides full technical documentation for the real-time webcam face swapping and live streaming feature in Deep-Live-Cam. It covers the end-to-end architecture of the live processing subsystem—ranging from platform-specific camera enumeration and device initialization via `VideoCapturer` to real-time PySide6 UI preview threading, face analysis pipelines, simple versus multi-face mapping execution modes, and streaming integration.

---

## 1. Overview

Webcam and Live Mode processes continuous video frames from a physical capture device, executes real-time face swapping or enhancement via loaded frame processors, and renders the output to an interactive PySide6 preview window. The resulting stream can be captured externally (e.g., via OBS Studio) for live broadcasting or recording.

Sources: `[modules/ui.py:1550]()`, `[modules/video_capture.py:13-107]()`

---

## 2. Architecture Overview

The live camera processing pipeline bridges camera hardware interfacing with high-performance ONNX execution providers through a multi-threaded execution model.

```mermaid
flowchart TD
    UI_Select["UI: Camera Selection<br/>camera_optionmenu"] --> Click_Live["UI: Click Live Button<br/>webcam_preview()"]
    
    Click_Live --> Check_Map{"modules.globals.map_faces?"}
    
    Check_Map -->|"False"| Check_Source{"modules.globals.source_path<br/>exists?"}
    Check_Source -->|"No"| Error["update_status()<br/>'Please select a source'"]
    Check_Source -->|"Yes"| Create_Preview["create_webcam_preview()<br/>camera_index"]
    
    Check_Map -->|"True"| Popup["create_source_target_popup_for_webcam()<br/>POPUP_LIVE window"]
    Popup --> User_Maps["User configures<br/>source-target mappings"]
    User_Maps --> Submit["on_submit_click()<br/>simplify_maps()"]
    Submit --> Create_Preview
    
    Create_Preview --> Init_Cap["VideoCapturer(device_index)<br/>cap.start()"]
    Init_Cap --> Load_Proc["get_frame_processors_modules()<br/>frame_processors list"]
    Load_Proc --> Loop["Continuous Frame Loop"]
    
    Loop --> Read["cap.read()<br/>ret, frame"]
    Read --> Mirror{"modules.globals.live_mirror?"}
    Mirror -->|"True"| Flip["gpu_flip(frame, 1)"]
    Mirror -->|"False"| Resize_Check
    Flip --> Resize_Check{"modules.globals.live_resizable?"}
    
    Resize_Check -->|"True"| Fit["fit_image_to_size()<br/>PREVIEW dimensions"]
    Resize_Check -->|"False"| Process_Mode
    Fit --> Process_Mode{"modules.globals.map_faces?"}
    
    Process_Mode -->|"False"| Get_Source["get_one_face()<br/>source_image"]
    Get_Source --> Process_Simple["frame_processor.process_frame()<br/>source_image, temp_frame"]
    
    Process_Mode -->|"True"| Process_V2["frame_processor.process_frame_v2()<br/>temp_frame"]
    
    Process_Simple --> FPS_Check
    Process_V2 --> FPS_Check{"modules.globals.show_fps?"}
    
    FPS_Check -->|"True"| Draw_FPS["cv2.putText()<br/>FPS counter"]
    FPS_Check -->|"False"| Display
    Draw_FPS --> Display["preview_label.setPixmap()<br/>_bgr_to_qpixmap"]
    
    Display --> Check_Window{"_WEBCAM_PREVIEW.isVisible()?"}
    Check_Window -->|"No"| Loop
    Check_Window -->|"Yes"| Release["cap.release()<br/>_WEBCAM_PREVIEW.close()"]
```

Sources: `[modules/ui.py:3020-3045]`, `[modules/ui.py:1550]()`, `[modules/video_capture.py:36-107]()`, `[modules/ui.py:69-70]()`

---

## 3. Camera Detection and Selection

### Platform-Specific Detection

Video capture devices are enumerated differently depending on the host operating system:

| Platform | Detection Method | Code Entity / Implementation |
|----------|------------------|------------------------------|
| Windows | `FilterGraph.get_input_devices()` | `pygrabber.dshow_graph.FilterGraph` |
| macOS | `cv2.VideoCapture(i)` (indices 0-2) | OpenCV API with Apple AVFoundation backend |
| Linux | `cv2.VideoCapture(i)` (indices 0-9) | OpenCV API with Video4Linux2 (`V4L2`) backend |

```mermaid
flowchart TD
    Call["get_available_cameras()"] --> Platform{"platform.system()"}
    
    Platform -->|"Windows"| FG["FilterGraph()"]
    FG --> GetDevices["graph.get_input_devices()"]
    GetDevices --> WinCheck{"devices found?"}
    
    WinCheck -->|"Yes"| WinReturn["Return:<br/>camera_indices list<br/>camera_names list"]
    WinCheck -->|"No"| WinFallback["Test cv2.VideoCapture(-1)<br/>cv2.VideoCapture(0)"]
    WinFallback --> WinFBCheck{"cap.isOpened()?"}
    WinFBCheck -->|"Yes"| WinReturn
    WinFBCheck -->|"No"| NoCamera["Return:<br/>[], ['No cameras found']"]
    
    Platform -->|"Darwin"| Mac0["cv2.VideoCapture(0)<br/>'FaceTime Camera'"]
    Mac0 --> Mac12["Test indices 1, 2"]
    Mac12 --> MacCheck{"Any opened?"}
    MacCheck -->|"Yes"| MacReturn["Return:<br/>camera_indices<br/>camera_names"]
    MacCheck -->|"No"| NoCamera
    
    Platform -->|"Linux"| Linux["for i in range(10):<br/>cv2.VideoCapture(i)"]
    Linux --> LinuxCheck{"Any opened?"}
    LinuxCheck -->|"Yes"| LinuxReturn["Return:<br/>camera_indices<br/>camera_names"]
    LinuxCheck -->|"No"| NoCamera
```

Sources: `[modules/ui.py:1550]()`, `[modules/ui.py:1200-1250]()`

### VideoCapturer Initialization

The `VideoCapturer` class (`[modules/video_capture.py:13-160]()`) encapsulates device setup. On Windows, it leverages `MJPG` compression flags via `cv2.VideoWriter_fourcc(*'MJPG')` at construction time to prevent USB bandwidth bottlenecks at higher resolutions.

```mermaid
flowchart LR
    Init["VideoCapturer(device_index)"] --> Start["start(width, height, fps)"]
    
    Start --> PlatformCheck{"platform.system()"}
    
    PlatformCheck -->|"Windows"| WinMethods["Try capture methods:<br/>1. CAP_DSHOW<br/>2. CAP_MSMF<br/>3. CAP_ANY"]
    WinMethods --> WinOpen{"cap.isOpened()?"}
    
    PlatformCheck -->|"Others"| UnixMethod["cv2.VideoCapture(device_index)"]
    UnixMethod --> UnixOpen{"cap.isOpened()?"}
    
    WinOpen -->|"Yes"| Configure
    UnixOpen -->|"Yes"| Configure["cap.set(CAP_PROP_FOURCC, MJPG)<br/>cap.set(CAP_PROP_FRAME_WIDTH, width)<br/>cap.set(CAP_PROP_FRAME_HEIGHT, height)<br/>cap.set(CAP_PROP_FPS, fps)"]
    
    Configure --> Measure["_measure_fps()<br/>Empirical sample"]
    Measure --> SetRunning["self.is_running = True<br/>Return True"]
    
    WinOpen -->|"No"| Failed
    UnixOpen -->|"No"| Failed["cap.release()<br/>Return False"]
```

Default live preview configuration parameters in `create_webcam_preview()`:
- Width: `960` pixels
- Height: `540` pixels
- Target Frame Rate: `60` FPS

Sources: `[modules/video_capture.py:36-107]()`, `[modules/ui.py:1550]()`

---

## 4. Processing Modes

### Simple Mode (Single Source Face)

When `modules.globals.map_faces` is `False`, the system applies a single loaded source face across all detected targets in the video feed.

1. The source path `modules.globals.source_path` is loaded via `imread_unicode()`.
2. `get_one_face()` extracts the primary source embedding and facial landmarks.
3. Each active frame processor receives the static source face and the live frame (`temp_frame`).

```mermaid
flowchart LR
    Source["modules.globals.source_path"] --> Load["imread_unicode()"]
    Load --> Extract["get_one_face()<br/>Returns: face dict"]
    Extract --> Cache["source_image<br/>(cached in loop)"]
    
    Frame["cap.read()"] --> TempFrame["temp_frame"]
    
    Cache --> FP1["frame_processor.process_frame()<br/>source_image, temp_frame"]
    TempFrame --> FP1
    
    FP1 --> Check{"NAME == 'DLC.FACE-ENHANCER'?"}
    Check -->|"Yes"| Enhance["Enhance all faces"]
    Check -->|"No"| Swap["Swap faces"]
    
    Enhance --> Output["Processed frame"]
    Swap --> Output
```

Sources: `[modules/ui.py:1550]()`, `[modules/ui.py:1550]()`

### Face Mapping Mode

When `modules.globals.map_faces` is `True`, custom source-to-target pairs are evaluated.

1. `create_source_target_popup_for_webcam()` initializes the `POPUP_LIVE` configuration window.
2. `add_blank_map()` appends entries to `modules.globals.source_target_map`.
3. `simplify_maps()` translates raw UI maps into an optimized lookup structure (`modules.globals.simple_map`).
4. Processors execute via `process_frame_v2(temp_frame)`, mapping detected faces dynamically.

```mermaid
flowchart TD
    Enable["modules.globals.map_faces = True"] --> ClickLive["Click Live button<br/>webcam_preview()"]
    ClickLive --> CreatePopup["create_source_target_popup_for_webcam()<br/>POPUP_LIVE window"]
    
    CreatePopup --> Display["Display scrollable interface<br/>QScrollArea"]
    
    Display --> AddBtn["User clicks Add button<br/>on_add_click()"]
    AddBtn --> BlankMap["add_blank_map()<br/>Appends to source_target_map"]
    BlankMap --> Refresh["refresh_data(map)<br/>Recreates UI grid"]
    
    Refresh --> SelectS["User clicks 'Select source'<br/>update_webcam_source()"]
    SelectS --> LoadS["imread_unicode(source_path)<br/>get_one_face()"]
    LoadS --> StoreS["map[id]['source'] = {<br/>'cv2': cropped_img,<br/>'face': face_dict<br/>}"]
    
    Refresh --> SelectT["User clicks 'Select target'<br/>update_webcam_target()"]
    SelectT --> LoadT["imread_unicode(target_path)<br/>get_one_face()"]
    LoadT --> StoreT["map[id]['target'] = {<br/>'cv2': cropped_img,<br/>'face': face_dict<br/>}"]
    
    StoreS --> Submit
    StoreT --> Submit["User clicks Submit<br/>on_submit_click()"]
    Submit --> Validate{"has_valid_map()?<br/>Check for valid pairs"}
    
    Validate -->|"No"| Error["update_status()<br/>'At least 1 mapping required'"]
    Validate -->|"Yes"| Simplify["simplify_maps()<br/>Convert to simple_map"]
    Simplify --> StartPreview["create_webcam_preview(camera_index)"]
```

Sources: `[modules/ui.py:1550]()`, `[modules/ui.py:1550]()`, `[modules/face_analyser.py:58-67]()`

---

## 5. Real-Time Processing Loop

The real-time loop coordinates frame acquisition, preprocessing transformations, tensor inference, and Qt display updates.

### Frame Processing Sequence

```mermaid
sequenceDiagram
    participant Loop as "While Loop"
    participant VC as "VideoCapturer<br/>cap"
    participant Globals as "modules.globals"
    participant FP as "Frame Processor<br/>face_swapper/enhancer"
    participant FA as "Face Analyser"
    participant UI as "WebcamPreviewWindow"
    
    Loop->>VC: cap.read()
    VC-->>Loop: ret, frame
    
    alt ret == False
        Loop->>Loop: break
    end
    
    Loop->>Loop: temp_frame = frame.copy()
    
    alt Globals.live_mirror
        Loop->>Loop: temp_frame = gpu_flip(temp_frame, 1)
    end
    
    alt Globals.live_resizable
        Loop->>Loop: temp_frame = fit_image_to_size()
    end
    
    alt not Globals.map_faces
        Loop->>FA: get_one_face(imread_unicode(source_path))
        FA-->>Loop: source_image
        Loop->>FP: process_frame(source_image, temp_frame)
        FP-->>Loop: processed temp_frame
    else Globals.map_faces
        Loop->>FP: process_frame_v2(temp_frame)
        FP-->>Loop: processed temp_frame
    end
    
    Loop->>Loop: Calculate FPS
    
    alt Globals.show_fps
        Loop->>Loop: cv2.putText(temp_frame, f"FPS: {fps:.1f}")
    end
    
    Loop->>UI: preview_label.setPixmap(_bgr_to_qpixmap(temp_frame))
    
    alt _WEBCAM_PREVIEW.isVisible() == False
        Loop->>Loop: break
    end
```

Sources: `[modules/ui.py:1550]()`, `[modules/ui.py:1550]()`, `[modules/processors/frame/core.py:30-40]()`

---

## 6. Configuration Options

Live mode attributes stored in `modules.globals` configure real-time transformations:

| Setting | Global Variable | UI Control Element | Description |
|---|---|---|---|
| Mirror | `modules.globals.live_mirror` | `QCheckBox` | Horizontally flips the frame using `gpu_flip(frame, 1)` |
| Resizable | `modules.globals.live_resizable` | `QCheckBox` | Scales preview dimensions using `fit_image_to_size()` |
| Show FPS | `modules.globals.show_fps` | `QCheckBox` | Overlays instantaneous frame rate counter via `cv2.putText()` |
| Color Correction | `modules.globals.color_correction` | `QCheckBox` | Mitigates blueish color shifts via `gpu_cvt_color()` |

Sources: `[modules/ui.py:1200-1400]()`, `[modules/ui.py:1550]()`, `[modules/capturer.py:13-26]()`

---

## 7. Technical Implementation Details & Troubleshooting

### VideoCapturer Class API

The `VideoCapturer` class defined in `[modules/video_capture.py:13-160]()` provides thread-safe operations for camera streaming:

- `start(width, height, fps)`: Negotiates device parameters across platform backends.
- `read()`: Acquires raw frames and triggers any registered `frame_callback`.
- `_measure_fps(warmup, sample, fallback)`: Calculates empirical frame rates to bypass inaccurate hardware timer reports.

### Streaming Integration

Deep-Live-Cam preview windows can be broadcast through external recording tools:
1. Initialize the live mode session in Deep-Live-Cam.
2. In OBS Studio, add a **Window Capture** source pointing to the application preview window.
3. Toggle `live_mirror` on or off depending on user orientation preferences.

### Troubleshooting

- **No Cameras Found**: Verify that hardware connections are secure and that platform drivers (such as DirectShow on Windows) are correctly enumerated by `FilterGraph` `[modules/video_capture.py:27-35]()`.
- **Bluish Tint**: Enable color correction (`modules.globals.color_correction = True`) to enforce proper RGB matrix conversion via `gpu_cvt_color()` `[modules/capturer.py:13-26]()`.
- **Performance Lag**: Uncheck computationally intensive frame processors (such as face enhancement) or disable `live_resizable` to minimize scaling overhead `[modules/ui.py:1550]()`.

Sources: `[modules/ui.py:1550]()`, `[modules/video_capture.py:13-160]()`, `[modules/capturer.py:13-26]()`

---

# Page: Face Mapping

# Face Mapping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [modules/cluster_analysis.py](modules/cluster_analysis.py)
- [modules/face_analyser.py](modules/face_analyser.py)
- [modules/ui.py](modules/ui.py)

</details>



Face Mapping is a core subsystem in Deep-Live-Cam that enables precise control over which source faces are assigned to specific target faces during batch or live execution. Instead of applying a single source face globally to all detected faces, Face Mapping facilitates one-to-one or many-to-one mappings between source inputs and distinct target face clusters.

Sources: [modules/ui.py:57-66](), [modules/face_analyser.py:11-12]()

## Overview

Face Mapping integrates target frame analysis with clustering and GUI mapping dialogs (`MapperDialog` and `LiveMapperDialog`). Its primary responsibilities include:

1. Extracting unique facial embeddings from target media (images and videos).
2. Grouping recurring faces via `modules/cluster_analysis.py` (`find_cluster_centroids`) [modules/cluster_analysis.py:6-32]().
3. Presenting mapping interfaces where users associate custom source face images with target face identifiers.
4. Routing mapped relationships (`source_target_map` and `simple_map`) to the frame processors [modules/ui.py:54-66]().

Sources: [modules/ui.py:57-66](), [modules/cluster_analysis.py:6-32]()

## Enabling Face Mapping

Face Mapping is activated via the `map_faces` boolean flag stored in global execution state (`modules.globals`). When enabled, processing pipelines invoke detection routines that halt execution briefly to capture target faces and spawn mapping configurations.

```mermaid
flowchart TD
    UI["modules/ui.py"] --> TOGGLE["map_faces Toggle"]
    TOGGLE -->|Updates State| GLOBALS["modules/globals.py"]
    GLOBALS -->|Trigger Target Analysis| ANALYSER["modules/face_analyser.py"]
    ANALYSER --> DIALOG["MapperDialog or LiveMapperDialog"]
```
**Diagram: Face Mapping Activation Flow**

Sources: [modules/ui.py:54-66](), [modules/face_analyser.py:57-67]()

## Face Mapping Workflow

The workflow diverges based on whether the input media is a static image, a video file, or a live webcam feed.

### For Images
1. The user enables the **Map faces** control in the UI [modules/ui.py:57-67]().
2. Upon starting processing, `get_unique_faces_from_target_image` analyses the target image [modules/ui.py:63-63]().
3. `MapperDialog` is displayed, allowing the user to assign source face files to each detected target face box.
4. Submission passes the populated `source_target_map` to the processing pipeline.

### For Videos
1. The user enables the **Map faces** control [modules/ui.py:57-67]().
2. The system executes `get_unique_faces_from_target_video` to extract frames and cluster facial embeddings across the clip [modules/ui.py:64-64]().
3. `MapperDialog` displays representative thumbnails of each unique cluster.
4. The user maps source faces to each cluster centroid.

### For Webcam / Live Mode
1. The user enables **Map faces** and initiates live mode [modules/ui.py:57-67]().
2. `LiveMapperDialog` initializes with blank mappings via `add_blank_map` [modules/ui.py:58-58]().
3. Users assign source images and capture target faces dynamically from the video stream preview.

```mermaid
flowchart TD
    START["User Clicks Start/Live"] --> MAP_CHECK{"map_faces Check"}
    MAP_CHECK -- "True" --> TYPE{"Input Type Selector"}
    TYPE -- "Image" --> IMG_PROC["get_unique_faces_from_target_image"]
    TYPE -- "Video" --> VID_PROC["get_unique_faces_from_target_video"]
    TYPE -- "Webcam" --> LIVE_PROC["add_blank_map"]
    
    IMG_PROC --> DIALOG["MapperDialog"]
    VID_PROC --> DIALOG
    LIVE_PROC --> LIVE_DIALOG["LiveMapperDialog"]
    
    DIALOG --> SUBMIT["Submit source_target_map"]
    LIVE_DIALOG --> SUBMIT
```
**Diagram: Face Mapping Workflow Internal Routing**

Sources: [modules/ui.py:57-67](), [modules/face_analyser.py:58-64]()

## Technical Implementation

### Data Structures and Globals
Mapping configurations are maintained via module-level dictionaries and lists:
* `source_target_map`: List of dictionaries containing detailed mapping pairings (source image paths and target face objects) [modules/ui.py:57-67]().
* `simple_map`: Simplified dictionary mapping representation optimized for fast frame-by-frame lookup and embedding matching [modules/face_analyser.py:66-66]().

### Face Detection and Analysis Pipeline
Face analysis relies on `insightface` wrappers implemented in `modules/face_analyser.py`:
* `_analyse_faces(frame)`: Runs detection (`det_model`), recognition, and conditional landmarks [modules/face_analyser.py:110-141]().
* `detect_many_faces_fast(frame)`: Optimized detection-only pass skipping recognition and landmark models for improved frame throughput [modules/face_analyser.py:181-190]().
* `find_cluster_centroids(embeddings, max_k)`: Uses `scikit-learn` `KMeans` to cluster target embeddings [modules/cluster_analysis.py:6-32]().
* `find_closest_centroid(centroids, normed_face_embedding)`: Computes dot-product similarity between frame face embeddings and cluster centroids [modules/cluster_analysis.py:34-43]().

```mermaid
graph LR
    FRAME["Target Frame modules/ui.py"] --> DETECT["detect_many_faces_fast modules/face_analyser.py"]
    DETECT --> LOOP["Extract Face Embeddings"]
    LOOP --> EMBED["Normed Face Embedding"]
    EMBED --> MATCH["find_closest_centroid modules/cluster_analysis.py"]
    MATCH --> SWAP["Apply Mapped Source Face"]
```
**Diagram: Frame Processing with Mapping Logic**

Sources: [modules/face_analyser.py:110-190](), [modules/cluster_analysis.py:6-43](), [modules/ui.py:57-67]()

### Landmark Management
When features such as mouth masking or face enhancers are active alongside face mapping, 106-point landmarks are required. `_needs_landmark()` checks active feature configurations to decide whether to invoke `ensure_landmarks()` [modules/face_analyser.py:93-104]().

Sources: [modules/face_analyser.py:93-104]()

## Troubleshooting

| Issue | Technical Cause | Solution |
| :--- | :--- | :--- |
| **No faces found during mapping** | `det_model.detect` returned an empty bounding box array | Verify lighting, face angle, and ensure dimensions match `DET_SIZE` (640x640) [modules/face_analyser.py:18-19](). |
| **Incorrect face assignment** | High embedding distance or overlapping cluster centroids | Use distinct source images with clear frontal poses and re-run clustering. |
| **High latency in live mapper** | `_needs_landmark` triggering 106-point landmark model | Disable `mouth_mask` or secondary enhancers if full facial geometry is unnecessary [modules/face_analyser.py:93-104](). |

Sources: [modules/face_analyser.py:18-19](), [modules/face_analyser.py:93-104]()

---

# Page: Configuration Options

# Configuration Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/globals.py](modules/globals.py)
- [modules/ui.py](modules/ui.py)

</details>



This page provides a comprehensive reference for all configuration options available in Deep-Live-Cam. Configuration options control processing behavior, output quality, performance characteristics, and UI appearance. They can be set through the graphical interface, command-line arguments, or by directly modifying the global state.

## Configuration Architecture

Deep-Live-Cam uses a centralized configuration management system where all settings converge in the `modules.globals` module. Configuration can originate from three sources and is persisted across sessions for UI settings.

### Configuration Flow

Title: Configuration Data Flow and State Management
```mermaid
graph TB
    subgraph "Sources"
        CLI["CLI: Command Line Arguments"]
        UI["UI: PySide6 Controls"]
        Def["Defaults: Hardcoded Values"]
    end
    
    subgraph "Central State"
        Globals["modules.globals: Central State Repository"]
    end
    
    subgraph "Consumers"
        Proc["modules.processors.frame.core: Frame Processing"]
        Utils["modules.utilities: FFmpeg/IO Utils"]
        UIMod["modules.ui: UI Rendering"]
    end
    
    subgraph "Persistence"
        Storage["switch_states.json: Persistent UI State"]
    end

    CLI --> Globals
    UI --> Globals
    Def --> Globals
    
    Globals --> Proc
    Globals --> Utils
    Globals --> UIMod
    
    Storage -.->|"load_switch_states()"| UI
    UI -.->|"save_switch_states()"| Storage
```

**Sources:** [modules/globals.py:1-76](), [modules/ui.py:1-1550]()

### Configuration Sources

| Source | Scope | Persistence | Priority |
|--------|-------|-------------|----------|
| **CLI Arguments** | All options except UI-specific | Not persisted | Overrides defaults |
| **UI Controls** | User-facing options | Persisted to `switch_states.json` | Modifiable at runtime |
| **Default Values** | All options | Hardcoded in `modules.globals` | Lowest priority [modules/globals.py:18-74]() |

**Sources:** [modules/globals.py:18-74]()

## Configuration Storage Mechanisms

### Central State: modules.globals

All configuration variables are stored in `modules.globals`. This module serves as the single source of truth for the application state during runtime.

Title: Global State Organization
```mermaid
graph LR
    subgraph "modules.globals"
        Paths["Paths: source_path, target_path, output_path"]
        Processing["Processing: keep_fps, keep_audio, many_faces, etc."]
        FaceProc["FaceProc: opacity, sharpness, mouth_mask_size"]
        Video["Video: video_encoder, video_quality"]
        Live["Live: live_mirror, live_resizable, show_fps"]
        System["System: execution_providers, max_memory"]
        Maps["Maps: source_target_map, simple_map"]
    end
```

**Sources:** [modules/globals.py:18-74]()

### Persistent Storage: switch_states.json

UI toggle states and slider values are persisted to `switch_states.json` in the application root directory. This file is loaded on startup and written whenever a UI control changes.

**Persisted Settings:**
- `keep_fps`, `keep_audio`, `keep_frames` [modules/globals.py:28-30]()
- `many_faces`, `map_faces` [modules/globals.py:31-32]()
- `poisson_blend`, `color_correction`, `nsfw_filter` [modules/globals.py:33-35]()
- `live_mirror`, `live_resizable`, `show_fps` [modules/globals.py:42-46]()
- `fp_ui` (face enhancer selection dict) [modules/globals.py:56]()
- `mouth_mask`, `show_mouth_mask_box`, `mouth_mask_size` [modules/globals.py:64-69]()

**Sources:** [modules/globals.py:28-69]()

## Configuration Categories

### Path Configuration

Paths specify the input source face image, target media, and output destination.

| Variable | Type | Description |
|----------|------|-------------|
| `source_path` | `str \| None` | Path to the source face image used for swapping [modules/globals.py:22]() |
| `target_path` | `str \| None` | Path to target image or video to process [modules/globals.py:23]() |
| `output_path` | `str \| None` | Path where processed output will be saved [modules/globals.py:24]() |

**Sources:** [modules/globals.py:22-24]()

### Processing Options

Core processing behavior flags that control how faces are detected and swapped.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `keep_fps` | `bool` | `True` | Maintain original frame rate in output video [modules/globals.py:28]() |
| `keep_audio` | `bool` | `True` | Preserve audio track from source video [modules/globals.py:29]() |
| `keep_frames` | `bool` | `False` | Retain extracted frames on disk after processing [modules/globals.py:30]() |
| `many_faces` | `bool` | `False` | Process all detected faces, not just the primary one [modules/globals.py:31]() |
| `map_faces` | `bool` | `False` | Enable face mapping mode for specific source-to-target assignments [modules/globals.py:32]() |
| `poisson_blend` | `bool` | `False` | Use Poisson blending for smoother face edge transitions [modules/globals.py:33]() |
| `color_correction` | `bool` | `False` | Apply color correction to fix color casts [modules/globals.py:34]() |
| `nsfw_filter` | `bool` | `False` | Enable NSFW content detection and blocking [modules/globals.py:35]() |

**Sources:** [modules/globals.py:27-35]()

### Face Processing Options

Fine-grained control over face swapping quality and appearance.

| Variable | Type | Default | Range | Description |
|----------|------|---------|-------|-------------|
| `opacity` | `float` | `1.0` | 0.0-1.0 | Blend factor between original and swapped face [modules/globals.py:60]() |
| `sharpness` | `float` | `0.0` | 0.0-5.0 | Sharpness enhancement applied to swapped face [modules/globals.py:61]() |
| `mouth_mask_size` | `float` | `0.0` | 0.0-100.0 | Size of mouth mask area (0=disabled) [modules/globals.py:69]() |
| `mouth_mask` | `bool` | `False` | - | Enable mouth area masking/pasting [modules/globals.py:64]() |
| `enable_interpolation` | `bool` | `True` | - | Enable temporal frame interpolation for smoother video [modules/globals.py:72]() |
| `interpolation_weight` | `float` | `0.0` | 0.0-1.0 | Blend weight for current vs previous frame [modules/globals.py:73]() |

**Sources:** [modules/globals.py:59-73]()

### Face Enhancement Options

Control which face enhancement model is active. These are mutually exclusive selections stored in the `fp_ui` dictionary.

| fp_ui Key | Enhancement Model | Description |
|-----------|-------------------|-------------|
| `face_enhancer` | GFPGAN v1.4 | Standard quality enhancement (1024x1024) [modules/globals.py:56]() |
| `face_enhancer_gpen512` | GPEN-BFR-512 | Higher quality GPEN model (512x512) [modules/globals.py:56]() |
| `face_enhancer_gpen256` | GPEN-BFR-256 | Faster GPEN model (256x256) [modules/globals.py:56]() |

**Sources:** [modules/globals.py:56-56]()

### Video Output Options

Settings that affect video encoding and output quality.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `video_encoder` | `str \| None` | `None` | FFmpeg encoder selection [modules/globals.py:38]() |
| `video_quality` | `int \| None` | `None` | Video quality setting (CRF value) [modules/globals.py:39]() |

**Sources:** [modules/globals.py:37-40]()

### Live Mode Options

Configuration specific to real-time webcam face swapping.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `live_mirror` | `bool` | `False` | Mirror the webcam display horizontally [modules/globals.py:42]() |
| `live_resizable` | `bool` | `True` | Allow live preview window to be resized [modules/globals.py:43]() |
| `show_fps` | `bool` | `False` | Display FPS counter on live preview [modules/globals.py:46]() |
| `webcam_preview_running` | `bool` | `False` | Internal state flag for webcam preview [modules/globals.py:45]() |

**Sources:** [modules/globals.py:41-47]()

### System Configuration

Low-level settings that control hardware acceleration and resource management.

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `execution_providers` | `List[str]` | `[]` | ONNX runtime execution providers [modules/globals.py:50]() |
| `execution_threads` | `int \| None` | `None` | Number of threads for execution [modules/globals.py:51]() |
| `max_memory` | `int \| None` | `None` | Maximum RAM usage in GB [modules/globals.py:49]() |
| `headless` | `bool \| None` | `None` | Run without GUI (CLI mode) [modules/globals.py:52]() |
| `log_level` | `str` | `"error"` | Logging verbosity [modules/globals.py:53]() |

**Sources:** [modules/globals.py:48-54]()

## CLI Logic to Global Mapping

Title: CLI Argument Parsing to Global State Mapping
```mermaid
graph LR
    subgraph "Parser"
        ParserObj["argparse.ArgumentParser"]
    end
    
    subgraph "modules.globals"
        SourceVar["source_path"]
        TargetVar["target_path"]
        FPVar["frame_processors"]
        EPVar["execution_providers"]
        ETVar["execution_threads"]
        FPUIVar["fp_ui (Dict)"]
    end
    
    ParserObj --> SourceVar
    ParserObj --> TargetVar
    ParserObj --> FPVar
    ParserObj --> FPUIVar
    ParserObj --> EPVar
    ParserObj --> ETVar
```

**Sources:** [modules/globals.py:18-76]()

## Configuration Lifecycle

Title: Application Lifecycle and Configuration Loading
```mermaid
sequenceDiagram
    participant Core as "modules.core"
    participant Globals as "modules.globals"
    participant Parser as "argparse"
    
    Core->>Parser: "Define arguments (parse_args)"
    Parser-->>Core: "Return args object"
    Core->>Globals: "Set source_path, target_path, etc."
    Core->>Globals: "Decode execution_providers"
    Core->>Globals: "Update fp_ui from frame-processor arg"
```

**Sources:** [modules/globals.py:18-76]()

## Advanced Options (Internal Only)

Some configuration options are available in `modules.globals` but not exposed through standard controls:

| Variable | Type | Default | Description | Usage |
|----------|------|---------|-------------|-------|
| `mask_feather_ratio` | `int` | `12` | Denominator for mask feathering | Mouth mask blending [modules/globals.py:66]() |
| `mask_down_size` | `float` | `0.1` | Lower lip mask expansion factor | Mouth mask geometry [modules/globals.py:67]() |
| `mask_size` | `float` | `1.0` | Upper lip mask expansion factor | Mouth mask geometry [modules/globals.py:68]() |
| `show_mouth_mask_box` | `bool` | `False` | Visualize mouth mask bounding box | Debugging [modules/globals.py:65]() |
| `dml_lock` | `threading.Lock` | - | Thread synchronization lock for DirectML | Concurrency control [modules/globals.py:79]() |

**Sources:** [modules/globals.py:64-79]()

---

# Page: Command Line Interface

# Command Line Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/core.py](modules/core.py)
- [run.py](run.py)

</details>



This document provides a comprehensive reference for using Deep-Live-Cam in command-line mode for automated batch processing of images and videos. For interactive usage with the graphical interface, see [User Interface Overview](#3.2). For detailed configuration options that apply to both CLI and GUI modes, see [Configuration Options](#3.7).

## Purpose and Activation

The CLI mode enables headless, non-interactive batch processing of face swapping and enhancement tasks. This mode is ideal for automation, scripting, and server environments where a graphical interface is not available or desired.

CLI mode is automatically activated when any of the following arguments are provided: `--source`, `--target`, or `--output`. The presence of these arguments sets `modules.globals.headless` to `True` [modules/core.py:76](), causing the application to bypass the GUI and directly execute the processing pipeline.

Sources: [modules/core.py:40-92](), [modules/core.py:76]()

## Entry Point and Execution Flow

```mermaid
flowchart TD
    RunPy["run.py"]
    ParseArgs["parse_args() [modules/core.py:40]"]
    HeadlessCheck{"modules.globals.headless"}
    
    StartGUI["ui.init()"]
    StartCLI["start() [modules/core.py:192]"]
    
    PreCheck["pre_check()"]
    FrameProcessorCheck["frame_processor.pre_check()"]
    LimitResources["limit_resources()"]
    
    ProcessImage["Process Image [modules/core.py:204]"]
    ProcessVideo["Process Video [modules/core.py:222]"]
    
    RunPy --> ParseArgs
    ParseArgs --> PreCheck
    PreCheck --> FrameProcessorCheck
    FrameProcessorCheck --> LimitResources
    LimitResources --> HeadlessCheck
    
    HeadlessCheck -->|"True (CLI Mode)"| StartCLI
    HeadlessCheck -->|"False (GUI Mode)"| StartGUI
    
    StartCLI --> ProcessImage
    StartCLI --> ProcessVideo
```

**Diagram: CLI Mode Activation and Execution Path**

The execution flow begins with `run.py` [run.py:74-75](), which calls `core.run()`. This invokes `parse_args()` [modules/core.py:40]() to process command-line arguments. After validation checks, the application branches based on the `headless` flag: `True` routes to `start()` [modules/core.py:192]() for immediate processing, `False` initializes the GUI via `ui.init()` [modules/core.py:298]().

Sources: [run.py:74-75](), [modules/core.py:40-92](), [modules/core.py:192-278](), [modules/core.py:287-299]()

## Command-Line Arguments Reference

### Input/Output Arguments

| Argument | Short | Type | Description | Default | Example |
|----------|-------|------|-------------|---------|---------|
| `--source` | `-s` | Path | Source face image for swapping | None | `--source face.jpg` |
| `--target` | `-t` | Path | Target image or video to process | None | `--target video.mp4` |
| `--output` | `-o` | Path | Output file or directory path | Auto-generated | `--output result.mp4` |

The output path is automatically normalized using `normalize_output_path()` [modules/core.py:74]() if not explicitly provided. For images, the output is a single file; for videos, it can be a file path or directory.

Sources: [modules/core.py:43-45](), [modules/core.py:72-74]()

### Frame Processor Arguments

| Argument | Type | Choices | Default | Description |
|----------|------|---------|---------|-------------|
| `--frame-processor` | List | `face_swapper`, `face_enhancer`, `face_enhancer_gpen256`, `face_enhancer_gpen512` | `['face_swapper']` | Pipeline of frame processors to apply |

Multiple processors can be specified and will be executed sequentially:
```bash
python run.py --frame-processor face_swapper face_enhancer
```

The selected enhancers are synchronized to `modules.globals.fp_ui` [modules/core.py:94-95]() for UI state consistency.

Sources: [modules/core.py:46](), [modules/core.py:94-95]()

### Processing Control Flags

| Argument | Type | Default | Description | Global Variable |
|----------|------|---------|-------------|-----------------|
| `--keep-fps` | Flag | `False` | Preserve original video frame rate | `modules.globals.keep_fps` |
| `--keep-audio` | Flag | `True` | Preserve original audio track | `modules.globals.keep_audio` |
| `--keep-frames` | Flag | `False` | Retain temporary extracted frames | `modules.globals.keep_frames` |
| `--many-faces` | Flag | `False` | Process all detected faces in frame | `modules.globals.many_faces` |
| `--map-faces` | Flag | `False` | Enable source-to-target face mapping | `modules.globals.map_faces` |
| `--mouth-mask` | Flag | `False` | Apply mouth region masking | `modules.globals.mouth_mask` |
| `--nsfw-filter` | Flag | `False` | Enable NSFW content filtering | `modules.globals.nsfw_filter` |

Sources: [modules/core.py:47-53](), [modules/core.py:77-83]()

### Video Encoding Arguments

| Argument | Type | Choices | Default | Description |
|----------|------|---------|---------|-------------|
| `--video-encoder` | String | `libx264`, `libx265`, `libvpx-vp9` | `libx264` | FFmpeg video encoder |
| `--video-quality` | Integer | 0-51 | 18 | Encoding quality (lower is better) |

Sources: [modules/core.py:54-55](), [modules/core.py:84-85]()

### System Resource Arguments

| Argument | Type | Default | Description | Range |
|----------|------|---------|-------------|-------|
| `--max-memory` | Integer | Platform-dependent | Maximum RAM in GB | Unlimited |
| `--execution-provider` | List | `['cpu']` | ONNX Runtime execution provider(s) | See choices below |
| `--execution-threads` | Integer | Auto-calculated | Number of processing threads | 1-16 typical |

**Execution Provider Choices:**
- `cpu` - CPU-based processing (universal fallback)
- `cuda` - NVIDIA GPU acceleration (requires CUDA Toolkit)
- `coreml` - Apple Silicon acceleration (macOS only)
- `directml` - DirectML for AMD/Intel GPUs (Windows only)
- `openvino` - Intel OpenVINO optimization

Sources: [modules/core.py:59-61](), [modules/core.py:88-90](), [modules/core.py:124-150]()

### Utility Arguments

| Argument | Short | Description |
|----------|-------|-------------|
| `--lang` | `-l` | UI language (default: `en`) |
| `--version` | `-v` | Display version and exit |

Sources: [modules/core.py:56](), [modules/core.py:62]()

## Argument Processing Architecture

```mermaid
flowchart TB
    subgraph ArgumentParsing["Argument Parsing Layer"]
        ArgParser["argparse.ArgumentParser [modules/core.py:42]"]
        AddArgs["program.add_argument()"]
        ParseCall["program.parse_args()"]
    end
    
    subgraph StateMapping["State Mapping"]
        SourcePath["args.source_path"]
        TargetPath["args.target_path"]
        OutputPath["normalize_output_path()"]
        FrameProc["args.frame_processor"]
        HeadlessFlag["globals.headless = True"]
        ExecProv["decode_execution_providers()"]
    end
    
    subgraph DeprecatedHandling["Deprecated Argument Handling"]
        CheckDeprecated["Check deprecated args"]
        TranslateArgs["Translate to new equivalents"]
    end
    
    ArgParser --> AddArgs
    AddArgs --> ParseCall
    ParseCall --> SourcePath
    ParseCall --> TargetPath
    ParseCall --> OutputPath
    ParseCall --> FrameProc
    ParseCall --> HeadlessFlag
    ParseCall --> ExecProv
    
    ParseCall --> CheckDeprecated
    CheckDeprecated --> TranslateArgs
```

**Diagram: Argument Processing and State Synchronization**

Sources: [modules/core.py:40-113]()

## Deprecated Arguments

| Deprecated | Replacement | Translation Logic |
|------------|-------------|-------------------|
| `-f`, `--face` | `-s`, `--source` | Direct mapping to `source_path` |
| `--cpu-cores` | `--execution-threads` | Direct mapping to `execution_threads` |
| `--gpu-vendor apple` | `--execution-provider coreml` | Maps to CoreML provider |
| `--gpu-vendor nvidia` | `--execution-provider cuda` | Maps to CUDA provider |

Sources: [modules/core.py:65-68](), [modules/core.py:98-115]()

## Execution Provider Decoding

```mermaid
flowchart LR
    subgraph UserInput["User Input"]
        cpu["cpu"]
        cuda["cuda"]
        coreml["coreml"]
    end
    
    subgraph DecodeFunction["decode_execution_providers() [modules/core.py:119]"]
        Match["Match against available providers"]
        Encode["encode_execution_providers()"]
    end
    
    subgraph ONNXProviders["ONNX Runtime Providers"]
        CPUProv["CPUExecutionProvider"]
        CUDAProv["CUDAExecutionProvider"]
        CoreMLProv["CoreMLExecutionProvider"]
    end
    
    cpu --> Match
    cuda --> Match
    coreml --> Match
    
    Match --> Encode
    Encode --> CPUProv
    Encode --> CUDAProv
    Encode --> CoreMLProv
```

**Diagram: Execution Provider Name Resolution**

Sources: [modules/core.py:115-121](), [modules/core.py:89]()

## Integration with Processing Pipeline

```mermaid
flowchart TD
    CLIArgs["CLI Arguments"]
    GlobalsState["modules.globals"]
    PreChecks["pre_check()"]
    ResourceLimit["limit_resources()"]
    StartFunc["start() [modules/core.py:192]"]
    ImageCheck{"is_image()"}
    ImageProc["Process Image"]
    VideoProc["Process Video"]
    
    CLIArgs --> GlobalsState
    GlobalsState --> PreChecks
    PreChecks --> ResourceLimit
    ResourceLimit --> StartFunc
    StartFunc --> ImageCheck
    ImageCheck -->|True| ImageProc
    ImageCheck -->|False| VideoProc
```

**Diagram: CLI Integration with Core Processing Pipeline**

Sources: [modules/core.py:192-278](), [modules/core.py:287-299]()

## Environment Variables

| Variable | Value | Purpose | Set At |
|----------|-------|---------|--------|
| `OMP_NUM_THREADS` | `'6'` | Limits OpenMP threads for CUDA performance | [modules/core.py:5]() |
| `TF_CPP_MIN_LOG_LEVEL` | `'2'` | Suppresses TensorFlow info/warning logs | [modules/core.py:7]() |

Sources: [modules/core.py:4-7]()

---

# Page: Technical Architecture

# Technical Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/core.py](modules/core.py)
- [modules/processors/frame/core.py](modules/processors/frame/core.py)

</details>



## Purpose and Scope

This document provides an in-depth technical overview of Deep-Live-Cam's system architecture, describing how components are organized, how they interact, and the fundamental design patterns employed throughout the codebase. This page serves as the entry point for understanding the technical implementation details.

For detailed information about specific subsystems, refer to the child pages:
- [System Architecture Overview](#4.1)
- [Application Lifecycle and Entry Points](#4.2)
- [Configuration and State Management](#4.3)
- [User Interface System](#4.4)
- [Processing Pipeline Architecture](#4.5)
- [Face Detection and Analysis](#4.6)
- [Face Swapping Implementation](#4.7)
- [Face Enhancement System](#4.8)
- [Face Masking Techniques](#4.9)
- [Video Capture and I/O](#4.10)
- [Hardware Acceleration](#4.11)
- [NSFW Content Filtering](#4.12)
- [Internationalization System](#4.13)

---

## System Architecture Overview

Deep-Live-Cam employs a five-layer architecture designed to support multiple operational modes (image, video, webcam), hardware acceleration backends, and modular processing pipelines.

### Architectural Layers

```mermaid
graph TB
    subgraph Layer1["Entry Layer"]
        run_py["run.py"]
    end
    
    subgraph Layer2["Application Core Layer"]
        parse_args["core.parse_args()"]
        start_fn["core.start()"]
        destroy_fn["core.destroy()"]
        globals_mod["modules.globals"]
        metadata_mod["modules.metadata"]
    end
    
    subgraph Layer3["User Interface Layer"]
        ui_init["modules.ui"]
    end
    
    subgraph Layer4["Processing Pipeline Layer"]
        get_frame_processors["frame.core.get_frame_processors_modules()"]
        process_video["frame.core.process_video_in_memory()"]
        multi_process["frame.core.multi_process_frame()"]
    end
    
    subgraph Layer5["Analysis & Utilities Layer"]
        get_one_face["face_analyser.get_one_face()"]
        extract_frames["utilities.extract_frames()"]
        create_video["utilities.create_video()"]
        restore_audio["utilities.restore_audio()"]
    end
    
    run_py --> parse_args
    parse_args --> globals_mod
    parse_args --> ui_init
    get_frame_processors --> process_video
    process_video --> multi_process
```

**Sources:** [modules/core.py:40-113](), [modules/globals.py:1-73](), [modules/processors/frame/core.py:32-56](), [modules/utilities.py:30]()

---

## Module Organization

The codebase is organized into a `modules` package containing specialized subsystems.

### Core Module Structure

```mermaid
graph LR
    subgraph modules["modules/"]
        core_mod["core.py"]
        globals_mod["globals.py"]
        ui_mod["ui.py"]
        metadata_mod["metadata.py"]
        
        subgraph processors["processors/"]
            subgraph frame_proc["frame/"]
                frame_core["core.py"]
            end
        end
        
        face_analyser_mod["face_analyser.py"]
        utilities_mod["utilities.py"]
    end
    
    core_mod --> globals_mod
    core_mod --> ui_mod
    core_mod --> frame_core
```

**Sources:** [modules/core.py:26-31](), [modules/processors/frame/core.py:1-30]()

### Key Module Responsibilities

| Module | Primary Responsibility | Key Functions/Classes |
|--------|------------------------|----------------------|
| `modules/core.py` | Application lifecycle, CLI parsing, resource management | `parse_args()` [modules/core.py:40](), `suggest_max_memory()` [modules/core.py:59]() |
| `modules/globals.py` | Global state repository, configuration variables | `source_path`, `target_path`, `execution_providers`, `source_target_map`, `fp_ui` |
| `modules/processors/frame/core.py` | Frame processor orchestration | `load_frame_processor_module()` [modules/core.py:32](), `get_frame_processors_modules()` [modules/core.py:48](), `multi_process_frame()` [modules/core.py:84](), `process_video_in_memory()` [modules/core.py:118]() |
| `modules/utilities.py` | FFmpeg operations, file management | `extract_frames()`, `create_video()`, `restore_audio()`, `create_temp()`, `clean_temp()` [modules/core.py:30]() |

**Sources:** [modules/core.py:40-113](), [modules/processors/frame/core.py:32-118](), [modules/utilities.py:30]()

---

## Execution Flow

The application follows a defined execution flow from initialization through processing to cleanup.

### Application Lifecycle Execution Flow

```mermaid
graph TD
    start["Application Start"] --> parse_args_call["core.parse_args()"]
    parse_args_call --> populate_globals["Populate modules.globals"]
    populate_globals --> headless_check{"headless check"}
    headless_check -->|"True"| start_direct["core.start()"]
    headless_check -->|"False"| ui_init["ui init"]
```

**Sources:** [modules/core.py:40-113]()

---

## State Management Architecture

Deep-Live-Cam uses a centralized state management pattern through `modules.globals`, which acts as a single source of truth for all configuration and runtime state.

### Global State Variables

```mermaid
graph TB
    subgraph globals_mod["modules/globals.py"]
        subgraph paths_group["Paths"]
            source_path["source_path"]
            target_path["target_path"]
            output_path["output_path"]
        end
        
        subgraph system_group["System"]
            execution_providers["execution_providers"]
            execution_threads["execution_threads"]
            max_memory["max_memory"]
        end
    end
```

**Sources:** [modules/globals.py:1-73]()

---

## Frame Processor Architecture

Frame processors implement a plugin-like architecture allowing modular addition of processing capabilities. Each processor must implement a standard interface defined in `modules/processors/frame/core.py` including `pre_check`, `pre_start`, `process_frame`, `process_image`, and `process_video` [modules/processors/frame/core.py:17-23]().

**Allowed Processors:**
- `face_swapper`: The primary engine for swapping source faces onto targets [modules/processors/frame/core.py:26]().
- `face_enhancer`: Uses GFPGAN for facial restoration [modules/processors/frame/core.py:27]().
- `face_enhancer_gpen256`: GPEN model variant with 256px resolution [modules/processors/frame/core.py:28]().
- `face_enhancer_gpen512`: GPEN model variant with 512px resolution [modules/processors/frame/core.py:29]().

**Sources:** [modules/processors/frame/core.py:17-30]()

---

## Hardware Acceleration Architecture

The system supports multiple execution providers for hardware acceleration, managed through ONNX Runtime and PyTorch.

### Supported Execution Providers

| Provider | Hardware | Logic Site |
|----------|----------|------------|
| **CUDAExecutionProvider** | NVIDIA GPU | [modules/core.py:4-5]() |
| **ROCMExecutionProvider** | AMD GPU | [modules/core.py:32-34]() |
| **CPUExecutionProvider** | Any CPU | [modules/core.py:60]() |

**Sources:** [modules/core.py:4-5](), [modules/core.py:32-34](), [modules/core.py:60]()

---

## Resource Management

The system implements platform-specific resource management to optimize performance and prevent memory issues.

1. **Thread Optimization**: Sets `OMP_NUM_THREADS` to `6` prior to PyTorch imports when execution providers are detected [modules/core.py:4-5]().
2. **Log Level Minimization**: Reduces TensorFlow log verbosity via `TF_CPP_MIN_LOG_LEVEL` [modules/core.py:7]().
3. **ROCm Handling**: Explicitly deletes torch references when ROCm execution providers are targeted [modules/core.py:32-34]().
4. **Memory Limits**: Users can specify `max_memory` via argument parsing to cap RAM usage [modules/core.py:59]().

**Sources:** [modules/core.py:4-7](), [modules/core.py:32-34](), [modules/core.py:59]()

---

## Temporary File Management

The system uses utility functions for video processing to manage individual frames and cleanup operations.

- **Extraction & Creation**: Frames are managed using `extract_frames()` and `create_video()` [modules/core.py:30]().
- **Cleanup**: Workspace files are handled via `clean_temp()` [modules/core.py:30]().

**Sources:** [modules/core.py:30]()

---

# Page: System Architecture Overview

# System Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [modules/__init__.py](modules/__init__.py)
- [modules/core.py](modules/core.py)
- [modules/typing.py](modules/typing.py)

</details>



This document provides a high-level technical overview of Deep-Live-Cam's architecture, explaining how components are organized and interact. Deep-Live-Cam implements a five-layer architecture with clear separation of concerns, enabling flexible processing of images, videos, and live camera feeds.

## Layered Architecture

Deep-Live-Cam follows a five-layer architectural pattern:

Title: Layered System Architecture
```mermaid
graph TB
    subgraph EntryPoints["Entry Points Layer"]
        CLI["run.py --args<br/>Command Line"]
        GUI["run.py (GUI mode)"]
    end
    
    subgraph AppCore["Application Core Layer"]
        Core["modules/core.py<br/>parse_args()<br/>destroy()"]
        Globals["modules/globals.py<br/>source_path<br/>target_path<br/>execution_providers<br/>map_faces"]
    end
    
    subgraph UILayer["User Interface Layer"]
        UI["modules/ui.py<br/>init()<br/>create_root()<br/>webcam_preview()"]
    end
    
    subgraph ProcessingLayer["Processing Pipeline Layer"]
        FrameCore["modules/processors/frame/core.py<br/>get_frame_processors_modules()<br/>process_video_in_memory()"]
        FaceSwapper["face_swapper.py<br/>swap_face()"]
        FaceEnhancer["face_enhancer.py<br/>enhance_face()"]
    end
    
    subgraph UtilLayer["Analysis and Utilities Layer"]
        FaceAnalyser["modules/face_analyser.py<br/>get_one_face()<br/>get_many_faces()"]
        Utilities["modules/utilities.py<br/>extract_frames()<br/>create_video()<br/>restore_audio()"]
        UnicodeIO["modules/__init__.py<br/>imread_unicode()<br/>imwrite_unicode()"]
    end
    
    CLI --> Core
    GUI --> Core
    
    Core --> Globals
    Core --> UI
    Core --> FrameCore
    
    UI --> Globals
    
    FrameCore --> FaceSwapper
    FrameCore --> FaceEnhancer
    
    FaceSwapper --> Globals
    
    FaceEnhancer --> Globals
    
    FaceAnalyser --> Utilities
    UnicodeIO --> Utilities
```

This architecture provides:
- **Multiple entry points** for different usage scenarios (CLI, GUI) [modules/core.py:40-76]().
- **Centralized state management** through `modules/globals.py` [modules/globals.py:1-77]().
- **Modular processing pipeline** with pluggable frame processors loaded dynamically [modules/core.py:29]().
- **Reusable utility services** for video operations, face analysis, and unicode-aware file I/O `modules/__init__.py` [modules/__init__.py:13-38]().

Sources: [modules/core.py:26-30](), [modules/globals.py:1-77](), [modules/processors/frame/core.py:29](), [modules/__init__.py:13-38]()

## System Layers

### 1. Entry Points Layer

The system provides two primary entry mechanisms:

| Entry Point | Trigger | Description |
|------------|------|-------------|
| Command Line Interface | `run.py` with arguments | Headless processing triggered when `--source`, `--target`, or `--output` flags are detected [modules/core.py:76](). |
| GUI Mode | `run.py` without arguments | Interactive PySide6-based interface. |

The `modules.core.parse_args()` function processes command-line arguments and populates `modules.globals`. It also handles deprecated arguments, translating them to the current schema (e.g., `-f` to `-s`) [modules/core.py:98-114]().

Sources: [modules/core.py:40-114](), [modules/globals.py:49]()

### 2. Application Core Layer

The application core (`modules/core.py`) orchestrates the entire system lifecycle:

**Core Functions**:
- `parse_args()` - Processes command-line arguments and populates `modules.globals` [modules/core.py:40-91]().
- `suggest_max_memory()` - Calculates available RAM to set default memory limits [modules/core.py:59]().
- `decode_execution_providers()` - Maps user input to valid ONNX Runtime execution providers [modules/core.py:89]().
- `destroy()` - Handles SIGINT for graceful shutdown [modules/core.py:41]().

The `modules/globals.py` module serves as the central state repository accessed by all components.

**Key Global State Variables**:
```python
source_path: str | None              # Source face image path [modules/globals.py:19]()
target_path: str | None              # Target image/video path [modules/globals.py:20]()
output_path: str | None              # Output file path [modules/globals.py:21]()
execution_providers: List[str]       # Hardware acceleration backends [modules/globals.py:47]()
frame_processors: List[str]          # Active processors (swapper, enhancer) [modules/globals.py:24]()
map_faces: bool                      # Specific source-to-target mapping [modules/globals.py:29]()
many_faces: bool                     # Process all detected faces [modules/globals.py:28]()
source_target_map: List[Dict]        # Detailed mapping for video/image [modules/globals.py:15]()
simple_map: Dict                     # Simplified mapping for live mode [modules/globals.py:16]()
mouth_mask: bool                     # Enable mouth region masking [modules/globals.py:61]()
```

Sources: [modules/core.py:40-114](), [modules/globals.py:1-77]()

### 3. User Interface Layer

The UI layer (`modules/ui.py`) provides an interactive interface. It directly modifies `modules.globals` based on user interaction and manages the real-time webcam preview state.

**Key UI-related Globals**:
- `webcam_preview_running`: Boolean flag to control the live processing loop [modules/globals.py:42]().
- `fp_ui`: Dictionary of toggles for frame processors like `face_enhancer_gpen256` [modules/globals.py:53]().
- `live_mirror`: Controls if the preview is flipped [modules/globals.py:39]().

Sources: [modules/globals.py:39-43](), [modules/globals.py:53]()

### 4. Processing Pipeline Layer

The processing pipeline is modular. Frame processors are loaded based on the `frame_processor` argument [modules/core.py:46]().

**Key Components**:
- `get_frame_processors_modules()`: Dynamically imports the required processor modules [modules/core.py:29]().
- `process_video_in_memory()`: Handles video processing logic [modules/core.py:29]().
- `face_swapper_enabled`: General toggle for the swapper processor [modules/globals.py:56]().

The system supports advanced blending and enhancement options:
- `poisson_blend`: Smoother face edges [modules/globals.py:30]().
- `opacity` and `sharpness`: Post-processing controls for the swapped face [modules/globals.py:57-58]().
- `mouth_mask`: Specialized masking for the mouth area to preserve facial expressions [modules/globals.py:61-66]().

Sources: [modules/core.py:29, 46](), [modules/globals.py:30, 56-66]()

### 5. Analysis and Utilities Layer

This layer provides foundational services used throughout the system:

**Face Analysis**:
- The system integrates with `insightface` for detection and analysis [modules/core.py:35]().

**Video Operations and File I/O** (`modules/utilities.py`, `modules/__init__.py`):
- `extract_frames()`: Decomposes video into individual frames [modules/utilities.py:30]().
- `create_video()`: Reassembles frames into a video file [modules/utilities.py:30]().
- `restore_audio()`: Transfers audio from the source video to the processed output [modules/utilities.py:30]().
- `detect_fps()`: Identifies the frame rate of target media [modules/utilities.py:30]().
- `imread_unicode()` / `imwrite_unicode()`: Robust image reading and writing supporting non-ASCII paths via NumPy byte streams [modules/__init__.py:13-38]().

**File Handling**:
- `normalize_output_path()`: Ensures output paths are correctly formatted based on source and target [modules/core.py:74]().
- `is_image` / `is_video`: Helper functions to determine media type [modules/core.py:30]().

Sources: [modules/core.py:30, 35, 74](), [modules/utilities.py:30](), [modules/__init__.py:13-38]()

## Module Dependency Graph

The following diagram illustrates how modules depend on each other, showing the central role of `modules/globals.py` and code entity connections:

Title: Core Module Dependencies
```mermaid
graph LR
    subgraph CoreSystem["Core System"]
        Core["modules/core.py<br/>parse_args()<br/>decode_execution_providers()"]
        Globals["modules/globals.py<br/>source_path<br/>execution_providers<br/>mouth_mask"]
        Metadata["modules/metadata.py<br/>name<br/>version"]
    end
    
    subgraph UISystem["UI Layer"]
        UI["modules/ui.py<br/>webcam_preview_running"]
    end
    
    subgraph FrameProc["Frame Processing"]
        FrameCore["modules/processors/frame/core.py<br/>get_frame_processors_modules()"]
    end
    
    subgraph Utils["Utilities and IO"]
        Utilities["modules/utilities.py<br/>extract_frames()<br/>create_video()"]
        UnicodeUtils["modules/__init__.py<br/>imread_unicode()<br/>imwrite_unicode()"]
    end
    
    Core --> Globals
    Core --> Metadata
    Core --> FrameCore
    
    UI --> Globals
    
    FrameCore --> Globals
    FrameCore --> Utilities
    Utilities --> UnicodeUtils
```

Sources: [modules/core.py:26-30](), [modules/globals.py:1-77](), [modules/metadata.py:1-3](), [modules/__init__.py:13-38]()

## Execution Provider Architecture

Deep-Live-Cam utilizes `onnxruntime` and `torch` with various execution providers for hardware acceleration.

**Hardware Acceleration Configuration**

| Provider | Purpose | Logic |
|----------|---------|-------|
| `CUDAExecutionProvider` | NVIDIA GPUs | Optimized by setting `OMP_NUM_THREADS` to '6' [modules/core.py:4-5](). |
| `CoreMLExecutionProvider` | Apple Silicon | Selected via `--execution-provider coreml` [modules/core.py:112](). |
| `ROCMExecutionProvider` | AMD GPUs (Linux) | Triggers deletion of `torch` to avoid conflicts [modules/core.py:32-33](). |
| `DmlExecutionProvider` | Windows GPUs | Uses `dml_lock` for thread safety [modules/globals.py:76](). |

**Resource Management**:
- `max_memory`: Global limit for RAM usage in GB [modules/globals.py:46]().
- `execution_threads`: Controls the number of threads used for processing [modules/globals.py:48]().
- `TF_CPP_MIN_LOG_LEVEL`: Set to '2' to reduce TensorFlow logging noise [modules/core.py:7]().

Sources: [modules/core.py:4-7, 32-33, 112](), [modules/globals.py:46, 48, 76]()

---

# Page: Application Lifecycle and Entry Points

# Application Lifecycle and Entry Points

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/core.py](modules/core.py)
- [modules/processors/frame/face_masking.py](modules/processors/frame/face_masking.py)
- [modules/run.py](modules/run.py)
- [run.py](run.py)

</details>



This document details how the Deep-Live-Cam application starts up, initializes its components, processes user input, and shuts down. It covers the entry scripts, initialization sequence, mode selection (headless CLI vs GUI), resource management, and cleanup procedures.

For information about how configuration is loaded and managed during runtime, see [Configuration and State Management](). For details on the UI system initialization, see [User Interface System](). For the processing pipeline execution, see [Processing Pipeline Architecture]().

## Entry Scripts

The application provides two entry points that both converge to the same initialization logic:

| Entry Script | Location | Purpose |
|--------------|----------|---------|
| `run.py` | Repository root | Primary entry point for users with platform-specific DLL/Library loading [run.py:1-99]() |
| `modules/run.py` | `modules/` directory | Alternative entry point that includes the `tkinter_fix` [modules/run.py:1-9]() |

### Platform-Specific Initialization (`run.py`)

The root `run.py` performs critical environment setup before importing application modules to ensure hardware acceleration libraries (CUDA, cuDNN) are correctly located by the Python interpreter.

1.  **Path Management**: Adds the project root to `PATH` to ensure bundled `ffmpeg` and `ffprobe` are discoverable [run.py:6-8]().
2.  **Windows DLL Registration**: For Python 3.8+, it explicitly calls `os.add_dll_directory()` for NVIDIA CUDA and Torch library directories [run.py:13-32]().
3.  **Linux Library Pre-loading**: Uses `ctypes.CDLL` with `RTLD_GLOBAL` to pre-load NVIDIA shared libraries (`.so` files) from the virtual environment [run.py:63-91]().

```mermaid
graph TB
    Start["Run run.py"] --> Path["Add project root to PATH"]
    Path --> WinCheck{"Platform is win32?"}
    WinCheck -->|Yes| WinDLL["Register CUDA/Torch/OpenVINO DLL directories"]
    WinCheck -->|No| LinuxCheck{"Platform is linux?"}
    LinuxCheck -->|Yes| LinuxSo["Pre-load NVIDIA shared libraries via ctypes"]
    LinuxCheck -->|No| Banner["Print platform info banner"]
    WinDLL --> Banner
    LinuxSo --> Banner
    Banner --> CoreRun["Invoke core.run()"]

    sub5["Code Entities: run.py"]
    style sub5 fill:none,stroke:none
```
Sources: [run.py:1-99]()

## Tkinter Initialization Patch

Before the main application logic runs in the modules entry point, the `tkinter_fix` module applies a critical patch to prevent display-related errors:

```mermaid
graph TB
    Import["Import tkinter_fix"] --> Patch["apply_patch() executes"]
    Patch --> MonkeyPatch["Monkey patch tkinter.Tk.__init__"]
    MonkeyPatch --> InjectProc["Inject ::tk::ScreenChanged proc"]
    InjectProc --> Continue["Proceed to core.run()"]

    sub6["Code Entities: modules/run.py"]
    style sub6 fill:none,stroke:none
```

**Tkinter Patch Sequence**

The patch [modules/run.py:4]() wraps `tkinter.Tk.__init__` to define a missing TCL procedure `::tk::ScreenChanged` that some platforms require. This runs automatically on module import before any GUI components are created.

Sources: [modules/run.py:1-9]()

## Early Environment Configuration

Inside `modules/core.py`, the application sets environment variables that must be established before AI frameworks are loaded:

| Variable | Value | Purpose | Set At |
|----------|-------|---------|--------|
| `OMP_NUM_THREADS` | `'6'` | Optimization for CUDA performance when execution providers are active | [modules/core.py:4-5]() |
| `TF_CPP_MIN_LOG_LEVEL` | `'2'` | Suppress TensorFlow INFO and WARNING logs | [modules/core.py:6-7]() |

The application also manages a `HAS_TORCH` flag to conditionally handle imports and filters warnings for `insightface` and `torchvision` to keep the console clean [modules/core.py:14-38]().

Sources: [modules/core.py:1-38]()

## Main Lifecycle: `core.run()`

The `core.run()` function orchestrates the complete application lifecycle:

```mermaid
stateDiagram-v2
    [*] --> parse_args
    parse_args --> pre_check
    pre_check --> frame_processor_checks
    frame_processor_checks --> limit_resources
    limit_resources --> mode_decision
    
    state mode_decision <<choice>>
    mode_decision --> headless_start: "modules.globals.headless == True"
    mode_decision --> gui_init: "modules.globals.headless == False"
    
    headless_start --> start
    start --> [*]
    
    gui_init --> init_ui: "ui.init()"
    init_ui --> mainloop: "window.mainloop()"
    mainloop --> [*]
    
    pre_check --> [*]: "Validation Failed"
    frame_processor_checks --> [*]: "Processor Check Failed"

    note left of parse_args: modules/core.py
    note right of start: modules/core.py
```

**Core Lifecycle State Machine**

Sources: [modules/core.py:40-299]()

### Detailed Lifecycle Steps

#### 1. Argument Parsing (`parse_args`)

The `parse_args()` function [modules/core.py:40-113]() performs several critical initialization tasks:

```mermaid
graph TB
    Start["parse_args() called"] --> Signal["Register SIGINT handler"]
    Signal --> ArgParser["Create argparse.ArgumentParser"]
    ArgParser --> AddArgs["Add arguments (-s, -t, -o, --frame-processor, etc.)"]
    AddArgs --> Parse["program.parse_args()"]
    Parse --> SetGlobals["Set modules.globals attributes"]
    SetGlobals --> HandleDeprecated["Translate deprecated arguments"]
    HandleDeprecated --> DetermineMode["Set modules.globals.headless"]

    sub7["Code Entities: modules/core.py parse_args()"]
    style sub7 fill:none,stroke:none
```

**Argument Parsing Flow**

Key operations:
- **Signal handler registration** [modules/core.py:41](): Registers `destroy()` for `SIGINT` (CTRL+C).
- **Headless mode detection** [modules/core.py:76](): Set to `True` if any of `source_path`, `target_path`, or `output_path` are provided via CLI.
- **Execution provider decoding** [modules/core.py:89](): Converts user-friendly names to ONNX provider names via `decode_execution_providers()`.

Sources: [modules/core.py:40-113]()

#### 2. System Requirements Check (`pre_check`)

The `pre_check()` function validates minimum system requirements, verifying Python version compatibility and FFmpeg availability [modules/core.py:177-184](). Returns `False` on failure, terminating the application [modules/core.py:289-290]().

Sources: [modules/core.py:177-184](), [modules/core.py:289-290]()

#### 3. Frame Processor Validation

Each selected frame processor's `pre_check()` method is called to ensure models are present [modules/core.py:291-293]().

Sources: [modules/core.py:291-293]()

#### 4. Resource Limiting (`limit_resources`)

The `limit_resources()` function configures memory usage constraints by setting TensorFlow memory growth and capping process working set size based on `modules.globals.max_memory` [modules/core.py:153-169]().

Sources: [modules/core.py:153-169]()

## Mode Selection: Headless vs GUI

The application supports two execution modes determined by the presence of CLI arguments:

```mermaid
graph LR
    CheckArgs{"CLI arguments provided?"} -->|Yes| SetHeadless["modules.globals.headless = True"]
    CheckArgs -->|No| SetGUI["modules.globals.headless = False"]
    SetHeadless --> DirectStart["start() called immediately"]
    SetGUI --> UIInit["ui.init(start, destroy, lang)"]
    UIInit --> MainLoop["window.mainloop()"]

    sub8["Code Entities: modules/core.py run()"]
    style sub8 fill:none,stroke:none
```

**Mode Selection Decision Tree**

Sources: [modules/core.py:76](), [modules/core.py:287-299]()

## Processing Lifecycle: `start()`

The `start()` function implements the main processing pipeline for both images and videos [modules/core.py:192-278]().

### Image Processing Path
For image targets [modules/core.py:204-220]():
1. **NSFW Check**: Validates content if the filter is enabled.
2. **Sequential Processing**: Each frame processor's `process_image()` is called.
3. **Resource Release**: Clears GPU cache.

### Video Processing Path
For video targets [modules/core.py:222-278]():
1. **Extraction**: `extract_frames()` converts video to temporary image files.
2. **Parallel Processing**: `frame_processor.process_video()` processes frames using `ThreadPoolExecutor` [modules/core.py:241]().
3. **Encoding**: `create_video()` assembles processed frames back into a video file.
4. **Finalization**: `restore_audio()` muxes the original audio back into the result.

Sources: [modules/core.py:192-278]()

## Shutdown and Cleanup: `destroy()`

The `destroy()` function handles graceful shutdown by cleaning up temporary directories and exiting the Python interpreter [modules/core.py:281-284]().

```mermaid
graph TB
    Destroy["destroy(to_quit=True) called"] --> CheckTarget{"modules.globals.target_path exists?"}
    CheckTarget -->|Yes| CleanTemp["clean_temp(target_path)"]
    CheckTarget -->|No| CheckQuit{"to_quit parameter?"}
    CleanTemp --> CheckQuit
    CheckQuit -->|True| Quit["sys.exit() / quit()"]
    CheckQuit -->|False| Return["Return"]

    sub9["Code Entities: modules/core.py destroy()"]
    style sub9 fill:none,stroke:none
```

**Shutdown Sequence**

Sources: [modules/core.py:281-284](), [modules/core.py:41]()

## Initialization Sequence Summary

```mermaid
sequenceDiagram
    participant User
    participant run as "run.py"
    participant core as "modules/core.py"
    participant ui as "modules/ui.py"
    participant proc as "processors"
    
    User->>run: Execute script
    run->>run: Setup DLL/Library Paths
    run->>core: core.run()
    core->>core: parse_args()
    core->>core: pre_check()
    core->>core: limit_resources()
    
    alt Headless
        core->>core: start()
        core->>proc: process_video/image()
        core->>core: destroy()
    else GUI
        core->>ui: ui.init(start, destroy)
        ui->>ui: mainloop()
        User->>ui: Click Start
        ui->>core: start()
        User->>ui: Close Window
        ui->>core: destroy()
    end
```

Sources: [run.py:1-99](), [modules/core.py:40-299]()

---

# Page: Configuration and State Management

# Configuration and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/globals.py](modules/globals.py)
- [modules/paths.py](modules/paths.py)

</details>



## Purpose and Scope

This page documents how Deep-Live-Cam manages application configuration and runtime state through a centralized global state module. The system uses `modules.globals` as a shared state repository accessed by all components, with additional mechanisms for UI state persistence, path resolution (`modules.paths`), and face mapping data structures.

For information about the application lifecycle and initialization flow, see [Application Lifecycle and Entry Points](4.2). For UI-specific implementation details, see [User Interface System](4.4).

---

## Global State Repository

### The `modules.globals` Module

The `modules.globals` module [modules/globals.py:1-79]() serves as the central configuration and state repository for the entire application. All subsystems—UI, processors, utilities—access this module directly to read configuration values and runtime state.

**Key Characteristics:**
- Module-level variables (no classes or functions) [modules/globals.py:6-79]()
- Mutable state accessed via direct attribute access [modules/globals.py:18-73]()
- No access control or validation logic within the module itself
- Serves as a shared memory space between all components, protected where necessary by concurrency primitives such as `dml_lock` [modules/globals.py:78-79]()

**Architecture Pattern:**

Title: "Configuration and State Flow"
```mermaid
graph TB
    subgraph "Configuration_Sources"
        CLI["CLIArguments<br/>core.parse_args()"]
        UI["UIInteractions<br/>ui.py callbacks"]
        Persistence["StatePersistence<br/>switch_states.json"]
        Defaults["DefaultValues<br/>modules.globals"]
    end
    
    subgraph "Central_State"
        Globals["modules.globals<br/>GlobalStateRepository"]
        Paths["modules.paths<br/>SharedPathConstants"]
    end
    
    subgraph "State_Consumers"
        Core["modules.core<br/>LifecycleManagement"]
        Processors["FrameProcessors<br/>face_swapper, face_enhancer"]
        FaceAnalyser["modules.face_analyser<br/>FaceDetectionAndMapping"]
        Utilities["modules.utilities<br/>FFmpegOperations"]
        UIComponents["UIComponents<br/>Preview, Switches, Labels"]
    end
    
    CLI --> Globals
    UI --> Globals
    Persistence --> Globals
    Defaults --> Globals
    Paths --> Core
    
    Globals --> Core
    Globals --> Processors
    Globals --> FaceAnalyser
    Globals --> Utilities
    Globals --> UIComponents
```

**Sources:** [modules/globals.py:1-79](), [modules/paths.py:1-6]()

---

## State Categories

The global state is organized into several functional categories:

### File Paths and Extensions

```python
# modules.globals & modules.paths
ROOT_DIR = os.path.dirname(os.path.abspath(__file__))
MODELS_DIR = os.path.join(ROOT_DIR, "models")
IMAGE_EXTENSIONS = (".png", ".jpg", ".jpeg", ".bmp", ".webp")
VIDEO_EXTENSIONS = (".mp4", ".mkv")

source_path: str | None = None      # Source face image
target_path: str | None = None      # Target image/video
output_path: str | None = None      # Output file path
```

Canonical media extensions are defined globally to prevent drift across file dialog checks and input validation [modules/globals.py:9-15](). GIF files are intentionally excluded because OpenCV's `cv2.imread`/`cv2.imwrite` cannot handle them reliably in the supported OpenCV versions [modules/globals.py:10-13]().

**Sources:** [modules/globals.py:6-25](), [modules/paths.py:1-6]()

---

### Processing Options

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `frame_processors` | `List[str]` | `[]` | Pipeline of processors to apply [modules/globals.py:27]() |
| `keep_fps` | `bool` | `True` | Preserve original video FPS [modules/globals.py:28]() |
| `keep_audio` | `bool` | `True` | Preserve original audio track [modules/globals.py:29]() |
| `keep_frames` | `bool` | `False` | Keep temporary frame files [modules/globals.py:30]() |
| `many_faces` | `bool` | `False` | Process all detected faces [modules/globals.py:31]() |
| `map_faces` | `bool` | `False` | Enable face mapping mode [modules/globals.py:32]() |
| `poisson_blend` | `bool` | `False` | Enable Poisson Blending [modules/globals.py:33]() |
| `color_correction` | `bool` | `False` | Enable color correction [modules/globals.py:34]() |
| `nsfw_filter` | `bool` | `False` | Enable NSFW content filtering [modules/globals.py:35]() |

**Sources:** [modules/globals.py:26-36]()

---

### Video Output Configuration

```python
video_encoder: str | None = None    # e.g., 'libx264', 'libx265', 'libvpx-vp9'
video_quality: int | None = None    # CRF value or bitrate
```

These values govern video encoding behavior during post-processing and rendering [modules/globals.py:38-39]().

**Sources:** [modules/globals.py:37-40]()

---

### Live Mode Options

```python
live_mirror: bool = False           # Mirror webcam display
live_resizable: bool = True         # Allow window resizing
camera_input_combobox: Any | None = None
webcam_preview_running: bool = False
show_fps: bool = False              # Display FPS counter
```

These variables control webcam preview behavior and live stream configurations [modules/globals.py:41-47]().

**Sources:** [modules/globals.py:41-47]()

---

### System Configuration

| Variable | Type | Default | Description |
|----------|------|---------|-------------|
| `max_memory` | `int \| None` | `None` | Memory limit parameter [modules/globals.py:49]() |
| `execution_providers` | `List[str]` | `[]` | ONNX Runtime providers [modules/globals.py:50]() |
| `execution_threads` | `int \| None` | `None` | CPU thread count [modules/globals.py:51]() |
| `headless` | `bool \| None` | `None` | Run without GUI [modules/globals.py:52]() |
| `log_level` | `str` | `"error"` | Logging verbosity [modules/globals.py:53]() |

**Execution Provider Decoding:**

The `execution_providers` list stores ONNX Runtime provider names (e.g., `['CUDAExecutionProvider']`). These are decoded from user-friendly command-line arguments via resolution functions [modules/globals.py:50]().

Title: "ExecutionProviderResolution"
```mermaid
graph LR
    UserInput["UserInput: '--execution-provider cuda'"]
    Decode["decode_execution_providers()"]
    GlobalsVar["modules.globals.execution_providers"]
    ONNXValue["['CUDAExecutionProvider']"]
    
    UserInput --> Decode
    Decode --> GlobalsVar
    GlobalsVar --> ONNXValue
```

**Sources:** [modules/globals.py:48-54]()

---

### Face Swapper and Masking Specifics

```python
face_swapper_enabled: bool = True   # General toggle for swapper
opacity: float = 1.0                # Blend factor (0.0-1.0)
sharpness: float = 0.0              # Sharpness enhancement

# Mouth Mask Options
mouth_mask: bool = False              # Enable mouth area masking
show_mouth_mask_box: bool = False     # Visualize mouth mask area
mask_feather_ratio: int = 12          # Feathering calculation denominator
mask_down_size: float = 0.1           # Lower lip expansion factor
mask_size: float = 1.0                # Upper lip expansion factor
mouth_mask_size: float = 0.0          # Mouth mask size (0-100)
```

**Sources:** [modules/globals.py:55-70]()

---

### Frame Interpolation Configuration

```python
enable_interpolation: bool = True     # Toggle temporal smoothing
interpolation_weight: float = 0       # Blend weight for current frame
```

Controls temporal smoothing and frame interpolation parameters [modules/globals.py:71-74]().

**Sources:** [modules/globals.py:71-74]()

---

## Face Mapping State

Two distinct data structures manage face mapping configurations:

**`source_target_map`** (Static Media):
```python
source_target_map: List[Dict[str, Any]] = []
```
Used for image/video processing where specific source faces are paired with specific target faces [modules/globals.py:18]().

**`simple_map`** (Live Mode):
```python
simple_map: Dict[str, Any] = {}
```
Simplified structure containing face embeddings and identifiers for real-time webcam processing [modules/globals.py:19]().

**Sources:** [modules/globals.py:17-20]()

---

## Configuration Flow

### Initialization Sequence

Title: "InitializationSequence"
```mermaid
sequenceDiagram
    participant Main as run.py
    participant Core as modules.core
    participant Globals as modules.globals
    participant UI as modules.ui
    
    Main->>Core: run()
    Core->>Core: parse_args()
    Core->>Globals: Populate from CLI args
    Note over Globals: source_path, target_path<br/>execution_providers, etc.
    
    alt Headless Mode
        Core->>Core: start()
    else GUI Mode
        Core->>UI: init(start, destroy, lang)
        Note over UI: UI logic handles switch_states.json
        Core->>UI: mainloop()
    end
```

**Sources:** [modules/globals.py:1-79]()

---

### Command-Line Argument Parsing

The argument parser populates `modules.globals` parameters directly from command-line options.

**Key Mappings:**

| CLI Argument | Global Variable | Type |
|--------------|-----------------|------|
| `--source` | `source_path` | `str` [modules/globals.py:22]() |
| `--target` | `target_path` | `str` [modules/globals.py:23]() |
| `--output` | `output_path` | `str` [modules/globals.py:24]() |
| `--frame-processor` | `frame_processors` | `List[str]` [modules/globals.py:27]() |
| `--execution-provider` | `execution_providers` | `List[str]` [modules/globals.py:50]() |
| `--max-memory` | `max_memory` | `int` [modules/globals.py:49]() |
| `--execution-threads` | `execution_threads` | `int` [modules/globals.py:51]() |
| `--many-faces` | `many_faces` | `bool` [modules/globals.py:31]() |
| `--map-faces` | `map_faces` | `bool` [modules/globals.py:32]() |
| `--mouth-mask` | `mouth_mask` | `bool` [modules/globals.py:64]() |

**Example:**
```bash
python run.py --source face.jpg --target video.mp4 --execution-provider cuda
```

This sets:
- `modules.globals.source_path = "face.jpg"`
- `modules.globals.target_path = "video.mp4"`
- `modules.globals.execution_providers = ["CUDAExecutionProvider"]`

**Sources:** [modules/globals.py:22-64]()

---

## State Persistence

### JSON File Storage

The application persists UI switch states to `switch_states.json`. This file maintains user preferences across sessions.

**Persisted Variables (Common Examples):**
- `keep_fps` [modules/globals.py:28]()
- `keep_audio` [modules/globals.py:29]()
- `many_faces` [modules/globals.py:31]()
- `map_faces` [modules/globals.py:32]()
- `nsfw_filter` [modules/globals.py:35]()
- `fp_ui` (Processor UI toggles) [modules/globals.py:56]()

**Processor UI Toggles:**
The `fp_ui` dictionary tracks which frame processors are active in the UI [modules/globals.py:56]() and synchronizes with command-line processor selections during startup.

**Sources:** [modules/globals.py:28-56]()

---

## Summary Table: State Variables by Purpose

| Category | Variables | Updated By | Persisted |
|----------|-----------|------------|-----------|
| **File Paths** | `source_path`, `target_path`, `output_path` | CLI, UI Dialogs | No |
| **Processing Flags** | `keep_fps`, `keep_audio`, `many_faces`, `map_faces`, `nsfw_filter` | CLI, UI Switches | Yes |
| **Video Output** | `video_encoder`, `video_quality` | CLI | No |
| **System Config** | `execution_providers`, `max_memory`, `execution_threads`, `headless` | CLI | No |
| **Face Mapping** | `source_target_map`, `simple_map` | Face Analysis | No |
| **Processor UI** | `fp_ui` | CLI, UI Switches | Yes |
| **Interpolation** | `enable_interpolation`, `interpolation_weight` | Defaults | No |

**Sources:** [modules/globals.py:1-79](), [modules/paths.py:1-6]()

---

# Page: User Interface System

# User Interface System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/ui.py](modules/ui.py)
- [modules/ui_tooltip.py](modules/ui_tooltip.py)
- [tkinter_fix.py](tkinter_fix.py)

</details>



## Purpose and Scope

This document details the graphical user interface system in Deep-Live-Cam. The application utilizes a hybrid framework approach, primarily implementing **PySide6** for the main application window, dialogs, and processing control loops, while leveraging **CustomTkinter** utilities for specialized components such as floating tooltips. The user interface system manages runtime parameter synchronization, multi-threaded video camera acquisition, asynchronous face detection, real-time face-swapping previews, and manual target-source face mapping.

Sources: [modules/ui.py:1-9](), [modules/ui_tooltip.py:1-13]()

---

## Architecture Overview

The UI system centers around the `MainWindow` class, which dispatches state changes to `modules.globals` via the `_UIBridge` class and coordinates various standalone preview and mapping windows.

### UI Entity Relationship
The following diagram maps the logical UI subsystems and dialogs to their underlying implementation classes and helper functions.

```mermaid
graph TB
    subgraph "UI Windows (PySide6)"
        MAIN["MainWindow [modules/ui.py]"]
        PREVIEW["PreviewWindow [modules/ui.py]"]
        W_PREVIEW["WebcamPreviewWindow [modules/ui.py]"]
        MAPPER["MapperDialog [modules/ui.py]"]
        L_MAPPER["LiveMapperDialog [modules/ui.py]"]
    end
    
    subgraph "Bridge and State"
        BRIDGE["_UIBridge [modules/ui.py]"]
        GLOBALS["modules.globals"]
        JSON["switch_states.json"]
    end
    
    subgraph "Webcam Subsystem"
        VCAP["VideoCapturer [modules/video_capture.py]"]
        C_THREAD["_capture_thread_func [modules/ui.py]"]
        D_THREAD["_detection_thread_func [modules/ui.py]"]
        P_THREAD["_processing_thread_func [modules/ui.py]"]
    end
    
    MAIN --> BRIDGE
    BRIDGE --> GLOBALS
    GLOBALS <--> JSON
    
    MAIN --> PREVIEW
    MAIN --> W_PREVIEW
    W_PREVIEW --> VCAP
    VCAP --> C_THREAD
    C_THREAD --> P_THREAD
    D_THREAD -.-> |"Shared Results"| P_THREAD
    P_THREAD --> |"Processed Frames"| W_PREVIEW
    
    MAIN --> MAPPER
    MAIN --> L_MAPPER
```

Sources: [modules/ui.py:216-224](), [modules/ui.py:1123-1236](), [modules/ui.py:1334-1375]()

---

## Main Application Window

The `MainWindow` class inherits from `QMainWindow` and acts as the primary configuration panel. It is instantiated during application startup and styled using a global dark QSS theme.

### Component Layout and Parameter Groups
Controls are organized into structured groups using `QGroupBox` instances:

| Group / Parameter | Key Widgets | Functionality |
|-------------------|-------------|----------------|
| **Source and Target** | `QPushButton`, `QLabel` | Select input source media and target files via dialog handlers [modules/ui.py:1550](). |
| **Execution Provider** | `QComboBox` | Select inference hardware (CPU, CUDA, CoreML, etc.) [modules/ui.py:1550](). |
| **Face Enhancer** | `QComboBox` | Choose post-processing enhancers like GFPGAN or GPEN [modules/ui.py:1550](). |
| **Feature Switches** | `QCheckBox` | Toggle processing flags (`keep_fps`, `keep_audio`, `many_faces`, `map_faces`) [modules/ui.py:1550](). |
| **Intensity Sliders** | `QSlider` | Configure blend weights, mask dimensions, and opacity parameters [modules/ui.py:1550](). |

Sources: [modules/ui.py:109-211](), [modules/ui.py:1550]()

### State Synchronization and Persistence
User adjustments are immediately relayed to runtime global variables via `_UIBridge` slots. Persistence is handled by `save_switch_states()`, which serializes state variables to `switch_states.json`.

```mermaid
graph LR
    Widget["QCheckBox or QComboBox"]
    Global["modules.globals variables"]
    Save["save_switch_states() [modules/ui.py:1550]"]
    
    Widget --> |"State Changed"| UpdateGlobal["Update modules.globals"]
    UpdateGlobal --> Save
    Save --> |"Serialize"| File["switch_states.json"]
```

Sources: [modules/ui.py:1550](), [modules/ui.py:1550]()

---

## Multi-Threaded Webcam System

The webcam preview feature implemented within `WebcamPreviewWindow` decouples camera frame capture, face detection, and AI inference processing across distinct background threads to maximize throughput and responsiveness.

### Thread Responsibilities
1. **Capture Thread (`_capture_thread_func`)**:
   - Polls raw BGR frames from `VideoCapturer` [modules/ui.py:1074-1094]().
   - Enqueues frames into a bounded queue (`capture_queue` with `maxsize=2`) [modules/ui.py:1088-1092]().
2. **Detection Thread (`_detection_thread_func`)**:
   - Tracks the latest available frame via `latest_frame_holder` [modules/ui.py:1096-1100]().
   - Executes asynchronous face analysis using `detect_one_face_fast()` or `detect_many_faces_fast()` [modules/ui.py:1110-1118]().
   - Stores coordinates inside a thread-safe `detection_result` dictionary protected by `detection_lock` [modules/ui.py:1107-1121]().
3. **Processing Thread (`_processing_thread_func`)**:
   - Pulls frames from `capture_queue` [modules/ui.py:1130]().
   - Applies active frame processors (such as `face_swapper`) [modules/ui.py:1193-1205]().
   - Reuses cached face bounding boxes from the detection thread to avoid redundant spatial analysis [modules/ui.py:1172-1185]().
   - Pushes output frames to `processed_queue` for rendering [modules/ui.py:1235]().

Sources: [modules/ui.py:1074-1236]()

### Webcam Data Flow Sequence

```mermaid
sequenceDiagram
    participant Cam as VideoCapturer
    participant CapT as _capture_thread_func
    participant ProcT as _processing_thread_func
    participant DetT as _detection_thread_func
    participant UI as update_label (Qt GUI)
    
    loop Real-Time Loop
        Cam->>CapT: Raw BGR Frame
        CapT->>ProcT: capture_queue.put()
        ProcT->>DetT: Update latest_frame_holder
        DetT->>DetT: detect_faces()
        DetT-->>ProcT: Thread-safe detection_result
        ProcT->>ProcT: process_frame()
        ProcT->>UI: processed_queue.put()
        UI->>UI: setPixmap(QPixmap)
    end
```

Sources: [modules/ui.py:1238-1331]()

---

## Face Mapping Interface

The face mapping subsystem provides dedicated dialogs to match specific source identities with individual targets.

### Static Mapping (`MapperDialog`)
When `map_faces` is active for static images or video files:
1. The target is analyzed using `get_unique_faces_from_target_image` or `get_unique_faces_from_target_video` [modules/ui.py:589-605]().
2. `MapperDialog` renders a grid of detected unique target embeddings [modules/ui.py:615]().
3. User associations are registered inside `modules.globals.source_target_map` [modules/ui.py:710-725]().

### Live Mapping (`LiveMapperDialog`)
For live webcams, mapping is managed interactively:
1. Users instantiate blank binding rows via `add_blank_map()` [modules/ui.py:1438-1442]().
2. Source and target face files are linked via `select_source_face` and `select_target_face` [modules/ui.py:1410-1435]().
3. `simplify_maps()` transforms these mappings into execution embeddings utilized by the frame processor [modules/ui.py:1360-1370]().

Sources: [modules/ui.py:589-730](), [modules/ui.py:1334-1474]()

---

## Platform-Specific Implementation

Camera device discovery is adapted to the host operating system inside `get_camera_names()` [modules/ui.py:1012]().

| Operating System | Enumeration Mechanism |
|------------------|-----------------------|
| **Windows** | Queries `pygrabber.dshow_graph.FilterGraph` to retrieve friendly DirectShow device names [modules/ui.py:1016-1025](). |
| **macOS** | Restricts probing to indices `[0, 1]` to bypass framework-level `AVFoundation` panics [modules/ui.py:1048-1051](). |
| **Linux** | Iterates through `/dev/video0` through `/dev/video9` using `cv2.VideoCapture.isOpened()` [modules/ui.py:1054-1065](). |

Sources: [modules/ui.py:77-79](), [modules/ui.py:1012-1071]()

---

## Styling and Utilities

### Custom Dark Theme (QSS)
The application style is governed by the global `QSS` string constant, specifying selectors, borders, border-radii, and hover states for all PySide6 widgets [modules/ui.py:111-213]().

Sources: [modules/ui.py:109-211]()

### Tooltips
The `ToolTip` class located in `modules/ui_tooltip.py` attaches hover event bindings (`<Enter>`, `<Leave>`) to widgets [modules/ui_tooltip.py:20-21](). It spawns a lightweight `CTkToplevel` popup window after a configurable delay and calculates screen boundaries to prevent clipping [modules/ui_tooltip.py:34-62]().

Sources: [modules/ui_tooltip.py:6-74]()

---

# Page: Processing Pipeline Architecture

# Processing Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/__init__.py](modules/processors/__init__.py)
- [modules/processors/frame/__init__.py](modules/processors/frame/__init__.py)
- [modules/processors/frame/core.py](modules/processors/frame/core.py)

</details>



This document details the frame processing pipeline architecture in Deep-Live-Cam, focusing on the frame processor interface contract, dynamic module loading, parallel execution strategies, and in-memory processing paths.

Sources: [modules/processors/frame/core.py:1-157]()

## Frame Processor Interface Contract

All frame processors must adhere to a strict interface contract defined by `FRAME_PROCESSORS_INTERFACE` to ensure seamless integration and dynamic dispatch.

### Required Interface Methods

```mermaid
graph TB
    subgraph "Interface Contract (Code Entity Space)"
        Interface["FRAME_PROCESSORS_INTERFACE"]
        PreCheck["pre_check()"]
        PreStart["pre_start()"]
        ProcessFrame["process_frame()"]
        ProcessImage["process_image()"]
        ProcessVideo["process_video()"]
        
        Interface --> PreCheck
        Interface --> PreStart
        Interface --> ProcessFrame
        Interface --> ProcessImage
        Interface --> ProcessVideo
    end
    
    subgraph "Natural Language Processing Space"
        Val["Environment & Dependency Validation"]
        Init["Model & Resource Initialization"]
        Single["Single Frame Memory Processing"]
        Img["Static Image Pipeline"]
        Vid["Video File Processing Coordination"]
        
        PreCheck -.-> Val
        PreStart -.-> Init
        ProcessFrame -.-> Single
        ProcessImage -.-> Img
        ProcessVideo -.-> Vid
    end
```

**Figure 1: Frame Processor Interface Contract to Code Entities**

The interface contract is defined at [modules/processors/frame/core.py:17-23]() and enforced during module loading at [modules/processors/frame/core.py:38-41]().

Sources: [modules/processors/frame/core.py:17-23](), [modules/processors/frame/core.py:38-41]()

### Allowed Processors Whitelist

To prevent arbitrary code execution, processors must be registered in `ALLOWED_PROCESSORS`.

```mermaid
graph LR
    subgraph "Whitelist Validation"
        Allowed["ALLOWED_PROCESSORS<br/>[modules/processors/frame/core.py:25-30]"]
        LoadFunc["load_frame_processor_module()<br/>[modules/processors/frame/core.py:32-45]"]
        
        Allowed -->|Validates| Swapper["face_swapper"]
        Allowed -->|Validates| Enhancer["face_enhancer"]
        Allowed -->|Validates| GPEN256["face_enhancer_gpen256"]
        Allowed -->|Validates| GPEN512["face_enhancer_gpen512"]
        
        LoadFunc -->|Imports| SwapperMod["modules.processors.frame.face_swapper"]
    end
```

**Figure 2: Allowed Processors Whitelist and Import Mapping**

Sources: [modules/processors/frame/core.py:25-30](), [modules/processors/frame/core.py:32-45]()

## Module Loading and Validation System

The module loading mechanism handles runtime imports, validation of required methods, and UI state synchronization.

### Dynamic Loading and State Synchronization

```mermaid
sequenceDiagram
    participant UI as UI State Manager
    participant Core as get_frame_processors_modules()
    participant Loader as load_frame_processor_module()
    participant StateSync as set_frame_processors_modules_from_ui()

    UI->>Core: Request active processors
    Core->>StateSync: Synchronize with modules.globals.fp_ui
    loop For each UI processor flag
        StateSync->>Loader: load_frame_processor_module(frame_processor)
        Loader->>Loader: Check ALLOWED_PROCESSORS & interface methods
        Loader-->>StateSync: Return module or exit
    end
    StateSync-->>Core: Update FRAME_PROCESSORS_MODULES list
    Core-->>UI: Return active processor modules
```

**Figure 3: Module Loading and UI Synchronization Sequence**

Functions involved in loading and synchronization:
- `load_frame_processor_module`: [modules/processors/frame/core.py:32-45]()
- `get_frame_processors_modules`: [modules/processors/frame/core.py:48-56]()
- `set_frame_processors_modules_from_ui`: [modules/processors/frame/core.py:58-83]()

Sources: [modules/processors/frame/core.py:32-83]()

## Parallel Execution and Processing Strategies

The pipeline provides two main strategies for video and frame processing: disk-based parallel execution and zero-copy in-memory processing.

### Disk-Based Multi-Processing

Disk-based processing uses `multi_process_frame` combined with `ThreadPoolExecutor` and dynamic batching.

```mermaid
graph TB
    subgraph "Execution Pipeline (Code Entities)"
        ProcVid["process_video()<br/>[modules/processors/frame/core.py:110-116]"]
        MultiProc["multi_process_frame()<br/>[modules/processors/frame/core.py:84-108]"]
        Exec["ThreadPoolExecutor<br/>(max_workers=execution_threads)"]
        Batch["Batch Slicing<br/>max(1, min(32, len // max(1, max_workers)))"]
        
        ProcVid --> MultiProc
        MultiProc --> Exec
        Exec --> Batch
    end
```

**Figure 4: Parallel Processing Architecture**

Sources: [modules/processors/frame/core.py:84-116]()

### In-Memory Video Processing (FFmpeg Pipes)

To bypass disk I/O bottlenecks when handling video files, `process_video_in_memory` streams raw frames directly through FFmpeg pipes.

```mermaid
graph LR
    Source["Source Video"] --> Decoder["FFmpeg Decoder Pipe"]
    Decoder --> Memory["Numpy Frame Buffer"]
    Memory --> SeqProc["Sequential Processors<br/>[modules/processors/frame/core.py:151-155]"]
    SeqProc --> Encoder["FFmpeg Encoder Pipe"]
    Encoder --> Output["Temp Output Path"]
```

**Figure 5: In-Memory Processing Pipeline Data Flow**

Key steps in `process_video_in_memory`:
- Source face pre-loading: [modules/processors/frame/core.py:140-149]()
- Processor collection and state reset: [modules/processors/frame/core.py:151-155]()

Sources: [modules/processors/frame/core.py:118-157]()

---

# Page: Face Detection and Analysis

# Face Detection and Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [modules/cluster_analysis.py](modules/cluster_analysis.py)
- [modules/face_analyser.py](modules/face_analyser.py)

</details>



This document describes the face detection and analysis subsystem in Deep-Live-Cam. This module is responsible for identifying faces in images and video frames, extracting facial embeddings, clustering unique individuals across video sequences, and managing face mappings for targeted swapping operations.

For information about how detected faces are used in the face swapping pipeline, see [Face Swapping Implementation](). For details on face mapping UI interactions, see [Face Mapping]().

## Purpose and Scope

The face detection and analysis system provides:

- **Face Detection**: Identifying face locations and extracting facial features from frames using InsightFace (`insightface.app.FaceAnalysis`) [modules/face_analyser.py:36-40]().
- **Embedding Extraction**: Generating normalized embeddings for face comparison and identity recognition (`rec_model.get`) [modules/face_analyser.py:134-135]().
- **Clustering Analysis**: Using `KMeans` via `modules.cluster_analysis` to identify unique individuals in video sequences based on facial embeddings [modules/cluster_analysis.py:2-2]().
- **Hardware Optimization**: Specialized ONNX graph rewrites for Apple Silicon (`modules.onnx_optimize.optimize_for_coreml`) to improve detection performance [modules/face_analyser.py:53-63]().

This system is built on InsightFace's `FaceAnalysis` framework and integrates with the broader processing pipeline through `modules.globals` state management [modules/face_analyser.py:7]().

Sources: [modules/face_analyser.py:7-40](), [modules/cluster_analysis.py:2-2]()

## System Architecture

### Core Components

```mermaid
graph TB
    subgraph "Face Analysis Layer"
        FA["get_face_analyser"]
        AnalyseFaces["_analyse_faces"]
        GetOneFace["get_one_face"]
        GetManyFaces["get_many_faces"]
        FastDetect["detect_one_face_fast"]
        FastDetectMany["detect_many_faces_fast"]
        NeedsLmk["_needs_landmark"]
    end
    
    subgraph "Cluster Analysis Module"
        FindCentroids["find_cluster_centroids"]
        FindClosest["find_closest_centroid"]
    end
    
    subgraph "Global State & Utils"
        Globals["modules.globals"]
        EnsurePack["ensure_insightface_pack"]
        OptCoreML["_optimize_det_model"]
    end
    
    FA --> EnsurePack
    FA --> OptCoreML
    AnalyseFaces --> GetOneFace
    AnalyseFaces --> GetManyFaces
    GetOneFace --> AnalyseFaces
    GetManyFaces --> AnalyseFaces
    FastDetect --> FA
    FastDetectMany --> FA
    NeedsLmk --> Globals
    FindCentroids --> FindClosest
```

Sources: [modules/face_analyser.py:21-190](), [modules/cluster_analysis.py:6-43]()

### Data Flow Through Analysis Pipeline

```mermaid
sequenceDiagram
    participant Caller as "Caller / Pipeline"
    participant FA as "modules.face_analyser"
    participant Det as "det_model.detect"
    participant Rec as "recognition model"
    participant Lmk as "landmark_2d_106 model"
    
    Caller->>FA: get_many_faces(frame)
    FA->>FA: _analyse_faces(frame)
    FA->>Det: detect(frame)
    Det-->>FA: bboxes, kpss
    FA->>FA: _needs_landmark()
    
    alt Needs Landmark is True
        FA->>Rec: rec_model.get(frame, face)
        FA->>Lmk: lmk_model.get(frame, face)
    else Needs Landmark is False
        FA->>Rec: rec_model.get(frame, face)
    end
    
    FA-->>Caller: list of Face objects
```

Sources: [modules/face_analyser.py:110-140](), [modules/face_analyser.py:156-165]()

## InsightFace Integration

### Face Analyser Initialization

The system uses InsightFace's `buffalo_l` model for face detection and analysis [modules/face_analyser.py:34-37](). The analyser is initialized lazily and cached globally via `get_face_analyser()` using a thread-safe singleton lock (`FACE_ANALYSER_LOCK`) [modules/face_analyser.py:15-43]().

```mermaid
graph TB
    Start["get_face_analyser"] --> Check{"FACE_ANALYSER is None"}
    Check -->|Yes| Lock["Acquire FACE_ANALYSER_LOCK"]
    Lock --> Check2{"FACE_ANALYSER is None"}
    Check2 -->|Yes| Ensure["ensure_insightface_pack('buffalo_l')"]
    Ensure --> Prov["build_provider_config"]
    Prov --> Init["insightface.app.FaceAnalysis"]
    Init --> Prep["FACE_ANALYSER.prepare"]
    Prep --> Opt["_optimize_det_model"]
    Opt --> Return["Return FACE_ANALYSER"]
    Check -->|No| Return
    Check2 -->|No| Return
```

**Implementation Details:**
- **Double-Checked Locking**: The lock acquisition at [modules/face_analyser.py:26-28]() ensures safe concurrent initialization.
- **Model Suite**: `buffalo_l` [modules/face_analyser.py:34-34]().
- **Detection Resolution**: `DET_SIZE = (640, 640)` [modules/face_analyser.py:18-18]().
- **Allowed Modules**: Restricted to `['detection', 'recognition', 'landmark_2d_106']` [modules/face_analyser.py:39-39]().

Sources: [modules/face_analyser.py:15-43]()

### Hardware Optimization (CoreML)

On Apple Silicon platforms (`IS_APPLE_SILICON`), `_optimize_det_model()` replaces the detection model's ONNX session with a CoreML-optimized one [modules/face_analyser.py:46-54]().

| Optimization | Description | Benefit |
|--------------|-------------|---------|
| **Shape/Gather Folding** | Folds dynamic Shape→Gather chains into constants based on fixed `det_size` [modules/face_analyser.py:48-52](). | Eliminates CPU↔ANE partition boundaries in RetinaFace FPN upsampling path [modules/face_analyser.py:49-51](). |
| **GPU/ANE Concurrency** | Routes detection to `CPUAndGPU` instead of ANE via `CoreMLExecutionProvider` configuration [modules/face_analyser.py:73-84](). | Allows detection to run concurrently with the swap model on the ANE (~4ms on GPU), overlapping inference calls [modules/face_analyser.py:73-76](). |

Sources: [modules/face_analyser.py:46-91]()

## Face Detection Functions

### Single and Multi-Face Detection

The module exposes standard and fast detection methods:

- `get_one_face(frame, faces)`: Retrieves the leftmost face (`min(faces, key=lambda x: x.bbox[0])`) [modules/face_analyser.py:143-153](). Respects `dml_lock` when DirectML is active [modules/face_analyser.py:145-147]().
- `get_many_faces(frame)`: Retrieves all analysed faces in a frame [modules/face_analyser.py:156-164]().
- `detect_one_face_fast(frame)`: Skips recognition and landmark models, performing detection only to yield a lightweight `Face` object [modules/face_analyser.py:166-179]().
- `detect_many_faces_fast(frame)`: Multi-face variant of fast detection [modules/face_analyser.py:181-190]().

Sources: [modules/face_analyser.py:143-190]()

### Landmark Requirement Logic

The function `_needs_landmark()` evaluates whether 106-point landmarks are required [modules/face_analyser.py:93-104]().
- Evaluates `modules.globals.mouth_mask` [modules/face_analyser.py:99-100]().
- Checks active frame processors in `modules.globals.frame_processors` for any enhancer (`face_enhancer`, `face_enhancer_gpen256`, `face_enhancer_gpen512`) [modules/face_analyser.py:101-103]().

Sources: [modules/face_analyser.py:93-104]()

## Video Face Clustering

### KMeans Clustering Implementation

The `modules.cluster_analysis` module implements video face clustering using `sklearn.cluster.KMeans` [modules/cluster_analysis.py:1-2]().

- `find_cluster_centroids(embeddings, max_k)`: Computes optimal centroids using inertia differencing (elbow method) across range `1` to `max_k` [modules/cluster_analysis.py:6-32]().
- `find_closest_centroid(centroids, normed_face_embedding)`: Computes dot product similarities between centroids and a normalized embedding to return the closest centroid index and vector [modules/cluster_analysis.py:34-43]().

Sources: [modules/cluster_analysis.py:6-43]()

---

# Page: Face Swapping Implementation

# Face Swapping Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)

</details>



## Purpose and Scope

This page documents the face swapping implementation in Deep-Live-Cam, which is the core processing logic that replaces target faces with source faces in images, videos, and live streams. The implementation handles model loading, face swapping execution, post-processing effects, and different mapping strategies for single and multi-face scenarios. It features specialized optimizations for Apple Silicon, CUDA-capable hardware, and a robust Poisson blending system to eliminate "wobble" and jitter.

Sources: [modules/processors/frame/face_swapper.py:1-40](), [modules/processors/frame/face_swapper.py:105-147]()

---

## Architecture Overview

The face swapping system consists of several interconnected components that work together to transform faces in media. It utilizes `insightface` for the core model operations and a custom `gpu_processing` layer for hardware-accelerated image manipulations.

```mermaid
graph TD
    subgraph "ModelLayer"
        InswapperONNX["inswapper_128.onnx"]
        FaceSwapper["FACE_SWAPPER"]
    end
    
    subgraph "CoreProcessing"
        GetFaceSwapper["get_face_swapper"]
        SwapFace["swap_face"]
        ApplyPostProcessing["apply_post_processing"]
    end
    
    subgraph "ProcessingFunctions"
        ProcessFrame["process_frame"]
        ProcessFrameV2["process_frame_v2"]
        ProcessFrames["process_frames"]
        ProcessImage["process_image"]
        ProcessVideo["process_video"]
    end
    
    subgraph "MaskingAndBlending"
        CreateLowerMouthMask["create_lower_mouth_mask"]
        ApplyMouthArea["apply_mouth_area"]
        ApplyPoissonBlend["_apply_poisson_blend"]
        CreateEllipticalMask["_create_elliptical_mask"]
    end
    
    subgraph "GPUAcceleration"
        GPUBlur["gpu_gaussian_blur"]
        GPUSharpen["gpu_sharpen"]
        GPUWeighted["gpu_add_weighted"]
    end
    
    GetFaceSwapper --> FaceSwapper
    FaceSwapper --> InswapperONNX
    
    SwapFace --> GetFaceSwapper
    SwapFace --> CreateLowerMouthMask
    SwapFace --> ApplyPoissonBlend
    
    ProcessFrame --> SwapFace
    ProcessFrameV2 --> SwapFace
    
    ApplyPostProcessing --> GPUSharpen
    ApplyPostProcessing --> GPUWeighted
    
    ApplyPoissonBlend --> CreateEllipticalMask
    ApplyMouthArea --> GPUBlur
```

Sources: [modules/processors/frame/face_swapper.py:25-31](), [modules/processors/frame/face_swapper.py:46-77](), [modules/processors/frame/face_swapper.py:165-240]()

---

## Model Loading and Initialization

### The inswapper Model

The face swapping model is a pre-trained ONNX model (`inswapper_128.onnx`) that performs the actual face replacement. The system supports both FP32 and FP16 variants, preferring FP16 on modern GPUs with Tensor Cores for reduced memory bandwidth and faster inference.

| Component | Description | Type |
|-----------|-------------|------|
| `FACE_SWAPPER` | Global cached model instance | `insightface.model_zoo` model |
| `THREAD_LOCK` | Thread-safety lock for initialization | `threading.Lock` |
| `NAME` | Processor identifier | String: "DLC.FACE-SWAPPER" |

Sources: [modules/processors/frame/face_swapper.py:25-27](), [modules/processors/frame/face_swapper.py:105-147]()

### Model Loading Process

The model loading mechanism handles lazy initialization of `FACE_SWAPPER` with thread safety using `THREAD_LOCK` [modules/processors/frame/face_swapper.py:25-26]().

```mermaid
graph TD
    Start["get_face_swapper"] --> CheckCache{"FACE_SWAPPER exists?"}
    CheckCache -->|No| AcquireLock["Acquire THREAD_LOCK"]
    AcquireLock --> SelectPath{"Select Model Path"}
    
    SelectPath --> AppleCheck{"IS_APPLE_SILICON?"}
    AppleCheck -->|Yes| CoreMLOpt["optimize_for_coreml"]
    AppleCheck -->|No| FPCheck{"Use FP16 if CUDA?"}
    
    CoreMLOpt --> ConfigProvider["Configure Execution Providers"]
    FPCheck --> ConfigProvider
    
    ConfigProvider --> CoreMLConf["CoreMLExecutionProvider"]
    ConfigProvider --> CUDAConf["CUDAExecutionProvider"]
    
    CoreMLConf --> Load["insightface.model_zoo.get_model"]
    CUDAConf --> Load
    
    Load --> ReleaseLock["Release THREAD_LOCK"]
    ReleaseLock --> Return["Return FACE_SWAPPER"]
```

**Key Implementation Details:**
1. **Apple Silicon Optimization**: On Apple Silicon chips, the model is rewritten using `optimize_for_coreml` to replace `Pad(reflect)` operations with `Slice+Concat`, allowing the model to run entirely on the Neural Engine (ANE) [modules/processors/frame/face_swapper.py:105-107]().
2. **CUDA Graph Session**: If using `CUDAExecutionProvider`, the system initializes a CUDA graph session via `_init_cuda_graph_session` for faster subsequent inference [modules/processors/frame/face_swapper.py:135-141]().
3. **CoreML Configuration**: Sets `MLComputeUnits` to `"ALL"` and `SpecializationStrategy` to `"FastPrediction"` for macOS [modules/processors/frame/face_swapper.py:113-124]().

Sources: [modules/processors/frame/face_swapper.py:84-147]()

---

## Core Face Swapping Logic

### The swap_face Function

The `swap_face()` function is the fundamental operation that replaces one face with another in a frame. It handles model inference, type conversions, and optional effects like mouth masking and opacity blending [modules/processors/frame/face_swapper.py:165-240]().

**Processing Pipeline:**
1. **Model Invocation**: Calls `face_swapper.get(temp_frame, target_face, source_face, paste_back=True)`.
2. **Poisson Blending**: If enabled via `modules.globals.seamless_clone`, it invokes `_apply_poisson_blend` [modules/processors/frame/face_swapper.py:68-122]().
3. **Mouth Masking**: If `modules.globals.mouth_mask` is enabled, it calls `create_lower_mouth_mask` and `apply_mouth_area` to preserve the original mouth region [modules/processors/frame/face_swapper.py:623-756]().
4. **Opacity Blending**: Blends the swapped result with the original frame using `gpu_add_weighted` or `cv2.addWeighted` based on `modules.globals.opacity` [modules/processors/frame/face_swapper.py:236-239]().

Sources: [modules/processors/frame/face_swapper.py:165-240](), [modules/processors/frame/face_swapper.py:623-756]()

### Poisson Blending and Wobble Prevention

The implementation uses a Poisson blending approach to solve sub-pixel landmark jitter ("wobble") [modules/processors/frame/face_swapper.py:33-40]().

1. **Affine-Derived Mask**: The blend mask is derived from the swap's own inverse affine matrix (`M`), locking the mask exactly to where the swapped face was placed [modules/processors/frame/face_swapper.py:33-40]().
2. **Elliptical Mask Cache**: A fixed, heavily-blurred elliptical mask (`_create_elliptical_mask`) is created in aligned-face space and cached by size [modules/processors/frame/face_swapper.py:46-65]().
3. **Seamless Clone**: Uses `cv2.seamlessClone` with `cv2.NORMAL_CLONE` to integrate the warped face into the target frame [modules/processors/frame/face_swapper.py:104-118]().

Sources: [modules/processors/frame/face_swapper.py:33-122]()

---

## GPU Acceleration Layer

Deep-Live-Cam uses a specialized `gpu_processing` module that provides drop-in replacements for OpenCV functions using `cv2.cuda.GpuMat` when `OPENCV_CUDA_PROCESSING=1` is set in the environment.

| Function | CPU Fallback | GPU Implementation |
|----------|--------------|--------------------|
| `gpu_gaussian_blur` | `cv2.GaussianBlur` | `cv2.cuda.createGaussianFilter` |
| `gpu_add_weighted` | `cv2.addWeighted` | `cv2.cuda.addWeighted` |
| `gpu_sharpen` | Unsharp mask logic | CUDA Gaussian + CUDA Weighted |
| `gpu_resize` | `cv2.resize` | `cv2.cuda.resize` |

Sources: [modules/gpu_processing.py:1-201]()

---

## Post-Processing Pipeline

### Sharpening and Interpolation

Post-processing refines the final swapped output:
1. **Sharpening**: Uses `gpu_sharpen` on the bounding box of the swapped face via an unsharp mask calculation [modules/gpu_processing.py:146-178]().
2. **Temporal Interpolation**: If `enable_interpolation` is active, it blends the current frame with `PREVIOUS_FRAME_RESULT` using `interpolation_weight` [modules/processors/frame/face_swapper.py:29-31]().

Sources: [modules/processors/frame/face_swapper.py:29-31](), [modules/gpu_processing.py:146-178]()

---

## Mouth Masking System

The mouth masking feature preserves the original mouth region from the target video to maintain lip-sync accuracy [modules/processors/frame/face_swapper.py:623-756]().

### Algorithm Flow

```mermaid
graph TD
    Start["create_lower_mouth_mask"] --> Landmark["Extract 106 Landmarks"]
    Landmark --> Polygon["Build Lower Lip Polygon"]
    Polygon --> Expansion["Expand by mask_down_size"]
    Expansion --> BBox["Calculate Bounding Box"]
    BBox --> Blur["gpu_gaussian_blur"]
    Blur --> Apply["apply_mouth_area"]
    Apply --> Color["apply_color_transfer"]
    Color --> Blend["Alpha Blend ROI"]
```

Sources: [modules/processors/frame/face_swapper.py:623-756](), [modules/processors/frame/face_swapper.py:816-966]()

---

## Face Mapping Strategies

The system supports two distinct face mapping modes for handling source-target face assignments:

### Simple Mode (`map_faces=False`)
- **Logic**: Uses `get_one_face()` or `get_many_faces()` based on the `many_faces` global flag [modules/face_analyser.py:1-50]().
- **Assignment**: Applies a single source face to all detected targets or the primary face.

### Complex Mapping Mode (`map_faces=True`)
- **Live Stream**: Uses `simple_map` and `find_closest_centroid` to match real-time detections to pre-selected target embeddings [modules/cluster_analysis.py:1-43]().
- **Static Media**: Uses `souce_target_map` which contains specific source-target pairs linked by frame paths or face objects [modules/processors/frame/face_swapper.py:310-432]().

Sources: [modules/processors/frame/face_swapper.py:310-432](), [modules/cluster_analysis.py:1-43]()

---

# Page: Face Enhancement System

# Face Enhancement System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/_onnx_enhancer.py](modules/processors/frame/_onnx_enhancer.py)
- [modules/processors/frame/face_enhancer.py](modules/processors/frame/face_enhancer.py)
- [modules/processors/frame/face_enhancer_gpen256.py](modules/processors/frame/face_enhancer_gpen256.py)
- [modules/processors/frame/face_enhancer_gpen512.py](modules/processors/frame/face_enhancer_gpen512.py)

</details>



The Face Enhancement System provides AI-based face restoration and quality improvement capabilities for Deep-Live-Cam. It uses ONNX Runtime to execute pre-trained generative models that enhance facial details, reduce artifacts, and improve overall face quality in processed images and videos. The system supports three different enhancement models with varying quality/performance trade-offs.

For information about face swapping, see [Face Swapping Implementation](#4.7). For details on the frame processor loading and management system, see [Processing Pipeline Architecture](#4.5).

Sources: `[modules/processors/frame/face_enhancer.py:1-27]()`, `[modules/processors/frame/_onnx_enhancer.py:1-5]()`

## Available Enhancement Models

The system provides three separate frame processors for face enhancement, each using a different ONNX model:

| Processor Name | Model File | Input/Output Size | Description |
|----------------|-----------|-------------------|-------------|
| `face_enhancer` | `gfpgan-1024.onnx` | 512x512 input → 1024x1024 output | Original GFPGAN v1.4 model, highest quality |
| `face_enhancer_gpen256` | `GPEN-BFR-256.onnx` | 256x256 | GPEN Blind Face Restoration, fastest processing |
| `face_enhancer_gpen512` | `GPEN-BFR-512.onnx` | 512x512 | GPEN Blind Face Restoration, balanced quality/speed |

All three processors implement the standard frame processor interface and can be enabled/disabled independently through the UI or CLI.

Sources: `[modules/processors/frame/face_enhancer.py:21-26]`, `[modules/processors/frame/face_enhancer_gpen256.py:23-26]`, `[modules/processors/frame/face_enhancer_gpen512.py:23-26]()`

## Architecture Overview

The enhancement system is divided into high-level processor modules (`face_enhancer.py`, `face_enhancer_gpen256.py`, `face_enhancer_gpen512.py`) and shared low-level ONNX utilities (`_onnx_enhancer.py`).

### System Entity Map

```mermaid
graph TB
    subgraph "FrameProcessorLayer"
        FE["face_enhancer.py<br/>(GFPGAN)"]
        FE256["face_enhancer_gpen256.py<br/>(GPEN-256)"]
        FE512["face_enhancer_gpen512.py<br/>(GPEN-512)"]
    end
    
    subgraph "SharedEnhancementUtilities"
        OnnxUtil["_onnx_enhancer.py<br/>create_onnx_session()<br/>enhance_face_onnx()<br/>preprocess_face()<br/>postprocess_face()"]
    end
    
    subgraph "ONNXRuntimeIntegration"
        Session["onnxruntime.InferenceSession"]
        IOBind["run_inference()<br/>(IO Binding for CUDA)"]
        Providers["Execution Providers<br/>build_provider_config()"]
    end
    
    subgraph "FaceDetection"
        Analyser["modules.face_analyser<br/>get_one_face()<br/>get_many_faces()"]
    end
    
    subgraph "ModelFiles"
        GFPGAN["models/gfpgan-1024.onnx"]
        GPEN256["models/GPEN-BFR-256.onnx"]
        GPEN512["models/GPEN-BFR-512.onnx"]
    end
    
    subgraph "ConcurrencyControl"
        Semaphore["THREAD_SEMAPHORE<br/>Limits concurrent ONNX calls"]
        Lock["THREAD_LOCK<br/>Singleton initialization"]
    end
    
    FE --> Analyser
    FE256 --> OnnxUtil
    FE512 --> OnnxUtil
    FE256 --> Analyser
    FE512 --> Analyser
    
    FE --> Session
    OnnxUtil --> Session
    OnnxUtil --> IOBind
    Session --> Providers
    
    FE --> GFPGAN
    FE256 --> GPEN256
    FE512 --> GPEN512
    
    FE --> Semaphore
    FE --> Lock
    OnnxUtil --> Semaphore
    FE256 --> Lock
    FE512 --> Lock
```

Sources: `[modules/processors/frame/face_enhancer.py:21-124]`, `[modules/processors/frame/_onnx_enhancer.py:1-127]`, `[modules/processors/frame/face_enhancer_gpen256.py:23-87]`, `[modules/processors/frame/face_enhancer_gpen512.py:23-87]()`

## GFPGAN Enhancement Pipeline

The GFPGAN pipeline processes faces in a frame using custom alignment via `_align_face()`, ONNX inference session via `get_face_enhancer()`, and `_paste_back()` for feathered blending.

### GFPGAN Execution Flow

```mermaid
flowchart TD
    Input["Input Frame"]
    
    Input --> Detect["get_many_faces(frame)<br/>InsightFace detection"]
    Detect --> CheckFaces{"Faces detected?"}
    CheckFaces -->|No| ReturnOrig["Return original frame"]
    CheckFaces -->|Yes| LoopFaces["For each detected face"]
    
    LoopFaces --> Align["_align_face()<br/>FFHQ_TEMPLATE_512"]
    
    Align --> AlignCheck{"Alignment successful?"}
    AlignCheck -->|No| NextFace["Skip to next face"]
    AlignCheck -->|Yes| Preprocess["Preprocess face<br/>BGR→RGB, normalize"]
    
    Preprocess --> Inference["session.run()<br/>with THREAD_SEMAPHORE"]
    Inference --> Postprocess["Postprocess face<br/>NCHW→HWC, RGB→BGR"]
    
    Postprocess --> Resize["Resize to target output size"]
    Resize --> PasteBack["_paste_back()<br/>Inverse affine + feathered blending"]
    
    PasteBack --> NextFace
    NextFace --> MoreFaces{"More faces?"}
    MoreFaces -->|Yes| LoopFaces
    MoreFaces -->|No| ReturnResult["Return enhanced frame"]
```

Sources: `[modules/processors/frame/face_enhancer.py:127-205]()`

### FFHQ Face Alignment

The GFPGAN enhancer uses a standard 5-point FFHQ template for face alignment (`FFHQ_TEMPLATE_512`), defined in `modules/processors/frame/face_enhancer.py`:

```python
FFHQ_TEMPLATE_512 = np.array(
    [
        [192.98138, 239.94708],
        [318.90277, 240.19366],
        [256.63416, 314.01935],
        [201.26117, 371.41043],
        [313.08905, 371.15118],
    ],
    dtype=np.float32,
)
```

The `_align_face()` function scales this template to the desired output size and calls `cv2.estimateAffinePartial2D` with `cv2.LMEDS`.

Sources: `[modules/processors/frame/face_enhancer.py:35-157]()`

### Feathered Edge Blending

The `_paste_back()` function implements edge blending to ensure seamless integration of the enhanced face back into the source frame by computing a tight bounding box, generating or reusing a cached feathered mask, and applying inverse affine transformation.

Sources: `[modules/processors/frame/face_enhancer.py:172-205]()`

## GPEN Enhancement Pipeline

The GPEN enhancers (`face_enhancer_gpen256.py` and `face_enhancer_gpen512.py`) delegate core operations to `_onnx_enhancer.py`. They operate on single detected faces using `get_one_face()`.

### GPEN Execution Flow

```mermaid
flowchart TD
    Input["Input Frame"]
    
    Input --> GetEnhancer["get_enhancer()<br/>Load ONNX session"]
    GetEnhancer --> Detect["get_one_face(frame)<br/>Detect single face"]
    
    Detect --> CheckFace{"Face detected?"}
    CheckFace -->|No| ReturnOrig["Return original frame"]
    CheckFace -->|Yes| CallEnhance["enhance_face_onnx()<br/>from _onnx_enhancer.py"]
    
    subgraph "EnhanceFaceOnnxInternals"
        GetAffine["_get_face_affine()<br/>Compute M and inv_M"]
        WarpFace["cv2.warpAffine()<br/>Extract aligned face crop"]
        PrepBlob["preprocess_face()<br/>Resize, BGR→RGB, normalize"]
        RunModel["run_inference()<br/>(IO Binding optimization)"]
        PostBlob["postprocess_face()<br/>Denormalize, RGB→BGR"]
        CreateMask["Create feathered mask"]
        WarpBack["Warp enhanced + mask<br/>back to frame coords"]
        Blend["Alpha blend with mask"]
        
        GetAffine --> WarpFace
        WarpFace --> PrepBlob
        PrepBlob --> RunModel
        RunModel --> PostBlob
        PostBlob --> CreateMask
        CreateMask --> WarpBack
        WarpBack --> Blend
    end
    
    CallEnhance --> GetAffine
    Blend --> ReturnResult["Return enhanced frame"]
```

Sources: `[modules/processors/frame/face_enhancer_gpen256.py:74-110]`, `[modules/processors/frame/face_enhancer_gpen512.py:74-110]`, `[modules/processors/frame/_onnx_enhancer.py:1-184]()`

### IO Binding Optimization

The `run_inference()` function in `_onnx_enhancer.py` optimizes CUDA execution provider performance by transferring input tensors directly to GPU memory via `onnxruntime.OrtValue.ortvalue_from_numpy` and binding output memory directly on the device, falling back to `session.run()` if needed.

Sources: `[modules/processors/frame/_onnx_enhancer.py:62-94]()`

## Model Loading and Initialization

### Session Creation and Warmup

Sessions are initialized using `create_onnx_session()` in `_onnx_enhancer.py`. On Apple Silicon devices, graph optimizations are applied via `optimize_for_coreml` to reduce partition boundaries, and provider configs are wrapped via `build_provider_config()`. A warmup pass via `warmup_session()` triggers JIT compilation and provider caching.

Sources: `[modules/processors/frame/_onnx_enhancer.py:25-142]()`

### Automatic Downloads

If model files are missing, `ensure_model()` downloads them during the `pre_check()` phase. For GPEN processors, a mirror URL is also queried if primary download fails.

Sources: `[modules/processors/frame/face_enhancer.py:47-57]`, `[modules/processors/frame/face_enhancer_gpen256.py:37-64]`, `[modules/processors/frame/face_enhancer_gpen512.py:37-64]()`

## Thread Safety and Concurrency

The system uses `THREAD_LOCK` to guard singleton model instantiation and `THREAD_SEMAPHORE` to limit concurrent ONNX inference calls, preventing VRAM exhaustion during multi-face frame processing.

Sources: `[modules/processors/frame/face_enhancer.py:23-24, 76]`, `[modules/processors/frame/_onnx_enhancer.py:9, 21]`, `[modules/processors/frame/face_enhancer_gpen256.py:29, 76]`

## Preprocessing and Normalization

Enhancement models accept NCHW float32 tensors normalized to specific ranges:
- `preprocess_face()` resizes input images, converts BGR to RGB, and normalizes to `[-1, 1]` via `(blob / 255.0 * 2.0 - 1.0)`.
- `postprocess_face()` converts NCHW float outputs back to BGR `uint8` image arrays.

Sources: `[modules/processors/frame/_onnx_enhancer.py:144-162]()`

---

# Page: Face Masking Techniques

# Face Masking Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/face_masking.py](modules/processors/frame/face_masking.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)
- [modules/run.py](modules/run.py)

</details>



This document provides a detailed technical explanation of the face masking algorithms used in Deep-Live-Cam to preserve specific facial features during face swapping operations. Face masking enables selective preservation of the original face's mouth, eyes, eyebrows, or creation of smooth blending boundaries for the entire face region.

For information about the broader face swapping pipeline that uses these masks, see [Face Swapping Implementation](#4.7). For details on face detection and landmark extraction, see [Face Detection and Analysis](#4.6).

## Overview and Purpose

Face masking techniques serve two primary purposes in the Deep-Live-Cam system:

1. **Feature Preservation**: Prevent specific facial features (mouth, eyes, eyebrows) from being replaced during face swapping, maintaining natural movement and expression from the original video.
2. **Seamless Blending**: Create feathered masks that enable smooth transitions between the swapped face region and the surrounding frame, eliminating hard edges and artifacts.

The masking system relies on the 106-landmark face detection model from InsightFace to precisely locate facial features and generate geometrically accurate masks. Two implementations exist in the codebase: integrated functions within `modules/processors/frame/face_swapper.py` (primarily for Poisson blending) and standalone utilities in `modules/processors/frame/face_masking.py`.

Sources: [modules/processors/frame/face_swapper.py:33-122](), [modules/processors/frame/face_masking.py:1-148]()

## Masking Architecture

```mermaid
graph TB
    subgraph "Face Detection Layer"
        InsightFace["InsightFace Detection<br/>106 Landmarks"]
        Face["Face Object<br/>face.landmark_2d_106"]
    end
    
    subgraph "Mask Generation Functions"
        CreateFaceMask["create_face_mask()<br/>Full face coverage<br/>Convex hull + forehead"]
        CreateMouthMask["create_lower_mouth_mask()<br/>Landmarks 52-71<br/>Expansion + chin bias"]
        CreateEyesMask["create_eyes_mask()<br/>Landmarks 33-42, 87-96<br/>Ellipse-based"]
        CreateEyebrowsMask["create_eyebrows_mask()<br/>Landmarks 43-51, 97-105<br/>Curved contours"]
    end
    
    subgraph "Mask Processing"
        Expansion["Landmark Expansion<br/>mouth_mask_size slider<br/>expansion_factor calculation"]
        Feathering["Gaussian Blur Feathering<br/>gpu_gaussian_blur()<br/>Multi-stage blurring"]
        ROIExtraction["ROI & Cutout Extraction<br/>Bounding box calculation<br/>Original frame cutout"]
    end
    
    subgraph "Mask Application"
        ApplyMouthArea["apply_mouth_area()<br/>Blend original mouth"]
        ApplyMaskArea["apply_mask_area()<br/>Generic feature blending"]
        ColorTransfer["apply_color_transfer()<br/>LAB color matching"]
    end
    
    subgraph "Integration Points"
        SwapFace["swap_face()<br/>Main swapping logic"]
        PoissonBlend["_apply_poisson_blend()<br/>cv2.seamlessClone()"]
    end
    
    InsightFace --> Face
    Face --> CreateFaceMask
    Face --> CreateMouthMask
    Face --> CreateEyesMask
    Face --> CreateEyebrowsMask
    
    CreateMouthMask --> Expansion
    CreateEyesMask --> Expansion
    CreateEyebrowsMask --> Expansion
    
    Expansion --> Feathering
    Feathering --> ROIExtraction
    
    ROIExtraction --> ApplyMouthArea
    ROIExtraction --> ApplyMaskArea
    
    ApplyMouthArea --> ColorTransfer
    ApplyMaskArea --> ColorTransfer
    
    CreateFaceMask --> PoissonBlend
    ApplyMouthArea --> SwapFace
```

Sources: [modules/processors/frame/face_swapper.py:68-122](), [modules/processors/frame/face_masking.py:35-506]()

## Landmark System and Feature Mapping

The Deep-Live-Cam masking system uses the InsightFace 106-landmark model to identify facial feature locations. Each landmark represents a specific point on the face, and groups of landmarks define distinct facial features.

### Landmark Index Ranges

| Feature | Landmark Indices | Count | Usage |
|---------|-----------------|-------|-------|
| Face Outline | 0-32 | 33 | Full face mask contour |
| Right Eyebrow | 43-51 | 9 | Eyebrow preservation mask |
| Left Eyebrow | 97-105 | 9 | Eyebrow preservation mask |
| Right Eye | 33-42 | 10 | Eye preservation mask |
| Left Eye | 87-96 | 10 | Eye preservation mask |
| Outer Mouth | 52-71 | 20 | Mouth preservation mask |

The `Face` object from InsightFace exposes landmarks through the `face.landmark_2d_106` attribute, which returns a NumPy array containing `(x, y)` coordinates.

```mermaid
graph LR
    subgraph "Face Object Structure"
        FaceObj["Face<br/>InsightFace detection result"]
        Landmarks["landmark_2d_106<br/>np.ndarray"]
        BBox["bbox<br/>Bounding box coordinates"]
    end
    
    subgraph "Landmark Extraction"
        FaceOutline["Face Outline<br/>landmarks[0:33]"]
        RightEyebrow["Right Eyebrow<br/>landmarks[43:51]"]
        LeftEyebrow["Left Eyebrow<br/>landmarks[97:105]"]
        RightEye["Right Eye<br/>landmarks[33:42]"]
        LeftEye["Left Eye<br/>landmarks[87:96]"]
        OuterMouth["Outer Mouth<br/>landmarks[52:72]"]
    end
    
    FaceObj --> Landmarks
    FaceObj --> BBox
    
    Landmarks --> FaceOutline
    Landmarks --> RightEyebrow
    Landmarks --> LeftEyebrow
    Landmarks --> RightEye
    Landmarks --> LeftEye
    Landmarks --> OuterMouth
```

Sources: [modules/processors/frame/face_masking.py:43-48](), [modules/processors/frame/face_masking.py:86-91]()

## Mouth Masking Implementation

Mouth masking is designed to preserve the original mouth movements and expressions during face swapping. This is critical for maintaining lip-sync accuracy and natural facial animations.

### Mouth Mask Creation Process

The `create_lower_mouth_mask()` function in `modules/processors/frame/face_masking.py` implements a multi-stage algorithm:

1. **Validation**: Checks if `face.landmark_2d_106` exists and contains the required range [modules/processors/frame/face_masking.py:84-89]().
2. **Expansion**: Landmarks 52-71 are expanded based on the `mouth_mask_size` global variable [modules/processors/frame/face_masking.py:91-98]().
3. **ROI Generation**: A bounding box with 10% padding is calculated [modules/processors/frame/face_masking.py:112-120]().
4. **Feathering**: The mask is smoothed using `gpu_gaussian_blur` with a `(15, 15)` kernel [modules/processors/frame/face_masking.py:136]().

Sources: [modules/processors/frame/face_masking.py:75-148]()

### Expansion and Chin Bias

The mouth mask expansion algorithm applies differential scaling to create a natural mask shape that extends downward toward the chin:

1. **Base Expansion Factor**: `expansion_factor = 1 + (mouth_mask_size / 100.0) * 2.5` [modules/processors/frame/face_masking.py:98]().
2. **Chin Bias**: `chin_bias = 1 + (mouth_mask_size / 100.0) * 1.5` [modules/processors/frame/face_masking.py:102]().
3. **Coordinate Transformation**: Points below the center of the mouth are scaled by `expansion_factor * chin_bias`, while points above are scaled only by `expansion_factor` [modules/processors/frame/face_masking.py:103-106]().

Sources: [modules/processors/frame/face_masking.py:97-106]()

## Eye and Eyebrow Masking

### Eye Masking with Ellipses

The `create_eyes_mask()` function generates masks for the left and right eyes using landmark ranges 87-96 and 33-42 respectively [modules/processors/frame/face_masking.py:156-157]().

- **Scaling**: Eye dimensions are adjusted using `modules.globals.eyes_mask_size`.
- **Shape**: Uses `cv2.ellipse()` to draw the mask based on calculated eye centers and dimensions.
- **Feathering**: A Gaussian blur is applied to soften the edges.

Sources: [modules/processors/frame/face_masking.py:150-227]()

### Eyebrow Masking with Curved Contours

The `create_eyebrows_mask()` function uses a curve-fitting approach:

1. **Landmark Extraction**: Uses ranges 97-105 (left) and 43-51 (right) [modules/processors/frame/face_masking.py:236-237]().
2. **Curve Fitting**: Fits a quadratic polynomial (`np.polyfit` with degree 2) through the landmarks to generate a smooth contour.
3. **Tapering**: The curves are tapered at the ends to mimic natural eyebrow shapes.
4. **Multi-Stage Blurring**: The mask is blurred multiple times with decreasing kernel sizes to create a high-quality gradient feather.

Sources: [modules/processors/frame/face_masking.py:229-422]()

## Full Face Masking

The `create_face_mask()` function generates a boundary mask for the entire face, primarily used for smooth integration [modules/processors/frame/face_masking.py:35]().

- **Face Outline**: The system calculates a convex hull of the face outline (landmarks 0-32) [modules/processors/frame/face_masking.py:56-57]().
- **Vectorized Padding**: Points are expanded outward from the face center based on a 5% width padding calculation [modules/processors/frame/face_masking.py:51-65]().
- **Smoothing**: Final edges are softened with `gpu_gaussian_blur` [modules/processors/frame/face_masking.py:71]().

Sources: [modules/processors/frame/face_masking.py:35-73]()

## Color Transfer and Blending

### LAB Color Space Transfer

The `apply_color_transfer()` function matches the source image color to the target using the LAB color space [modules/processors/frame/face_masking.py:7]().

- **Mechanism**: Converts BGR to LAB, calculates mean and standard deviation for both images, and scales the source channels to match the target statistics [modules/processors/frame/face_masking.py:16-29]().
- **Precision**: Uses `float32` for calculations to maintain 8-bit image quality while optimizing performance [modules/processors/frame/face_masking.py:13-14]().

Sources: [modules/processors/frame/face_masking.py:7-33]()

### Mask Application with Feathering

The `apply_mask_area()` function handles the final composition of preserved features:

1. **Color Matching**: Applies `apply_color_transfer` to the feature cutout.
2. **Adaptive Feathering**: Calculates a `feather_amount` based on the bounding box size and `modules.globals.mask_feather_ratio`.
3. **Alpha Blending**: Performs a weighted blend between original and modified regions using the feathered mask.

Sources: [modules/processors/frame/face_masking.py:424-506]()

## Poisson Blending

A specialized blending technique is implemented in `modules/processors/frame/face_swapper.py` to solve temporal "wobble" artifacts.

- **Affine-Locked Mask**: Instead of deriving masks from jittery landmarks, the mask is derived from the swap's own inverse affine transformation (`inv = cv2.invertAffineTransform(affine_matrix)`) [modules/processors/frame/face_swapper.py:87]().
- **Seamless Cloning**: Uses `cv2.seamlessClone()` with the `cv2.NORMAL_CLONE` flag to blend the swapped face region into the original frame [modules/processors/frame/face_swapper.py:117-118]().
- **Caching**: The system caches elliptical masks by size to ensure identical results for identical model input sizes [modules/processors/frame/face_swapper.py:46-65]().

Sources: [modules/processors/frame/face_swapper.py:33-122]()

## GPU Acceleration Integration

The masking system leverages GPU acceleration via the `modules.gpu_processing` module:

- `gpu_gaussian_blur`: Used for mask feathering and smoothing [modules/processors/frame/face_masking.py:71](), [modules/processors/frame/face_masking.py:136]().
- `gpu_resize`: Used for ROI adjustments.

These functions utilize CUDA or other available hardware providers to reduce the per-frame computational load.

Sources: [modules/processors/frame/face_masking.py:5](), [modules/gpu_processing.py:1-100]()

---

# Page: Video Capture and I/O

# Video Capture and I/O

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/capturer.py](modules/capturer.py)
- [modules/platform_info.py](modules/platform_info.py)
- [modules/predicter.py](modules/predicter.py)
- [modules/utilities.py](modules/utilities.py)
- [modules/video_capture.py](modules/video_capture.py)

</details>



## Purpose and Scope

This document describes the video capture and processing infrastructure in Deep-Live-Cam. It covers the systems responsible for extracting frames from video files (`modules/utilities.py:extract_frames`), capturing frames from live camera feeds (`modules/video_capture.py:VideoCapturer`), assembling processed frames back into videos (`modules/utilities.py:create_video`), and managing Unicode path handling.

This page focuses on low-level video I/O operations. For information about how frames are processed after capture, see [Processing Pipeline Architecture](#4.5). For details about face detection within captured frames, see [Face Detection and Analysis](#4.6).

Sources: `modules/utilities.py:1-189](), [modules/capturer.py:1-38](), [modules/video_capture.py:1-160]()

---

## Video Processing Pipeline Overview

Deep-Live-Cam employs a multi-stage pipeline for video processing that involves frame extraction, parallel processing, video reconstruction, and audio restoration. The pipeline differs significantly between file-based video processing and live camera capture.

### File-Based Video Processing Flow (Code Entity Mapping)

Title: File Processing Pipeline Architecture

```mermaid
graph TD
    Input["Video File Input<br/>modules/globals.target_path"]
    Extract["extract_frames()<br/>modules/utilities.py:64"]
    Process["Frame Processing<br/>modules/processors/"]
    DetectFPS["detect_fps()<br/>modules/utilities.py:42"]
    CreateVid["create_video()<br/>modules/utilities.py:80"]
    RunFFmpeg["run_ffmpeg()<br/>modules/utilities.py:19"]
    Output["Output Video"]
    
    Input --> Extract
    Extract --> Process
    Process --> DetectFPS
    DetectFPS --> CreateVid
    CreateVid --> RunFFmpeg
    RunFFmpeg --> Output
    
    style Extract fill:#ffffff
    style CreateVid fill:#ffffff
    style RunFFmpeg fill:#ffffff
```

Sources: `modules/utilities.py:19-189]()

### Live Camera Capture Flow (Code Entity Mapping)

Title: Live Camera Capture Architecture

```mermaid
graph TD
    Init["VideoCapturer<br/>modules/video_capture.py:13"]
    Start["start()<br/>modules/video_capture.py:36"]
    Measure["_measure_fps()<br/>modules/video_capture.py:135"]
    Loop["Continuous Loop"]
    Read["read()<br/>modules/video_capture.py:115"]
    Callback["frame_callback<br/>modules/video_capture.py:123"]
    Release["release()<br/>modules/video_capture.py:128"]
    
    Init --> Start
    Start --> Measure
    Measure --> Loop
    Loop --> Read
    Read --> Callback
    Callback --> Loop
    Loop -.-> Release
    
    style Start fill:#ffffff
    style Read fill:#ffffff
```

Sources: `modules/video_capture.py:13-160]()

---

## FFmpeg Integration

Deep-Live-Cam relies heavily on FFmpeg for video operations. All FFmpeg commands are executed through the `run_ffmpeg()` utility function with standardized parameters.

### FFmpeg Command Construction

The `run_ffmpeg()` function in `modules/utilities.py:19-39]() provides a standardized wrapper for all FFmpeg operations:

```python
def run_ffmpeg(args: List[str]) -> bool:
    commands = [
        "ffmpeg",
        "-hide_banner",
        "-hwaccel", "auto",
        "-hwaccel_output_format", "auto",
        "-threads", str(modules.globals.execution_threads or 0),
        "-loglevel", modules.globals.log_level,
    ]
    commands.extend(args)
```

**Key Features:**
- **Hardware Acceleration:** `-hwaccel auto` and `-hwaccel_output_format auto` enable automatic hardware acceleration when available `[modules/utilities.py:24-25]()`.
- **Multi-threading:** `-threads` is set via `modules.globals.execution_threads`. A value of `0` triggers auto-detection of optimal thread counts `[modules/utilities.py:26]()`.
- **Error Handling:** Returns boolean indicating success/failure and decodes output on failure using `subprocess.check_output` `[modules/utilities.py:31-39]()`.

Sources: `modules/utilities.py:19-39]()

---

## Frame Extraction System

The frame extraction system converts video files into individual PNG images stored in a temporary directory structure (`modules/utilities.py:TEMP_DIRECTORY`) to ensure every frame is consumed reliably during the later encoding phase.

### Extraction Process

The `extract_frames()` function at `modules/utilities.py:64-77]() executes the extraction:

```python
def extract_frames(target_path: str) -> None:
    temp_directory_path = get_temp_directory_path(target_path)
    run_ffmpeg(
        [
            "-i", target_path,
            "-vf", "format=rgb24",
            "-vsync", "0",
            os.path.join(temp_directory_path, "%04d.png"),
        ]
    )
```

**Key Parameters:**
- **Format Conversion:** `-vf format=rgb24` uses a video filter for faster RGB conversion `[modules/utilities.py:73]()`.
- **Sync Control:** `-vsync 0` prevents frame duplication, ensuring a contiguous image sequence `[modules/utilities.py:74]()`.
- **Naming Pattern:** `%04d.png` creates sequentially numbered files that can be consumed by the `%04d.png` input pattern during encoding `[modules/utilities.py:68-75]()`.

Sources: `modules/utilities.py:64-77]()

---

## Video Frame Capture (OpenCV)

The `modules/capturer.py` module provides functions for capturing individual frames from video files using OpenCV's `VideoCapture` API, primarily used for preview and analysis.

### get_video_frame() Implementation

The `get_video_frame()` function at `modules/capturer.py:7-31]() captures a specific frame from a video file:

**Key Features:**
- **MJPEG Format:** Sets `CAP_PROP_FOURCC` to MJPEG to ensure correct color space handling `[modules/capturer.py:11]()`.
- **Conditional RGB Conversion:** Only forces RGB conversion if `modules.globals.color_correction` is enabled `[modules/capturer.py:14-15]()`.
- **GPU Color Conversion:** Uses `gpu_cvt_color` for BGR to RGB conversion when color correction is active to optimize performance `[modules/capturer.py:28]()`.

Sources: `modules/capturer.py:7-38]()

---

## Live Camera Capture System

The `VideoCapturer` class in `modules/video_capture.py:13-160]() manages live camera capture with platform-specific optimizations and empirical FPS validation.

### Platform-Specific Capture Initialization

The `start()` method at `modules/video_capture.py:36-107]() implements platform-specific initialization:

**Windows Capture Strategy:**
On Windows, the system prioritizes `CAP_DSHOW` (DirectShow) to preserve device mapping from `pygrabber.FilterGraph`, with `CAP_MSMF` and `CAP_ANY` as fallbacks `[modules/video_capture.py:40-65]()`. It negotiates MJPG at construction using `cv2.VideoWriter_fourcc(*'MJPG')` to avoid bandwidth-limited YUYV `[modules/video_capture.py:48-54]()`.

**Cross-Platform Backends:**
Helper function `camera_backends()` in `modules/platform_info.py:54-67]() returns an ordered list of `(device_index, cv2_backend)` attempts depending on the host OS.

**FPS Measurement:**
Because `CAP_PROP_FPS` is often unreliable on DirectShow, the system uses `_measure_fps()` (`modules/video_capture.py:135-156]()`) to empirically determine the frame rate by timing a burst of frames `[modules/video_capture.py:98-100]()`.

Sources: `modules/video_capture.py:36-156](), [modules/platform_info.py:54-67]()

---

## Video Creation and Assembly

The `create_video()` function at `modules/utilities.py:80-189]() implements a sophisticated hardware-accelerated encoding pipeline.

### Hardware-Accelerated Encoding

The system detects available execution providers in `modules.globals.execution_providers` to select the optimal hardware encoder:

| Hardware | Encoder (H.264) | Encoder (H.265) | Tuning Options | Logic Source |
|----------|-----------------|-----------------|----------------|--------------|
| NVIDIA (CUDA) | `h264_nvenc` | `hevc_nvenc` | Preset p7, Multipass fullres | `[modules/utilities.py:92-103]()` |
| AMD/Intel (DML) | `h264_amf` | `hevc_amf` | VBR Latency, Quality mode | `[modules/utilities.py:113-123]()` |
| CPU | `libx264` | `libx265` | Preset medium, CRF | `[modules/utilities.py:132-138]()` |

**Fallback Mechanism:**
If hardware encoding fails (e.g., due to unsupported parameters or driver issues), the system automatically falls back to software encoding (`libx264` or `libx265`) with medium presets and CRF-based quality control `[modules/utilities.py:173-189]()`.

Sources: `modules/utilities.py:80-189]()

---

## Unicode and Path Handling

Deep-Live-Cam handles file paths using standard Python `os` and `pathlib` modules, ensuring compatibility across different operating systems. Temporary directories and output paths are derived centrally using utility helpers in `modules/utilities.py`.

Sources: `modules/utilities.py:1-16]()

---

# Page: Hardware Acceleration

# Hardware Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/gpu_processing.py](modules/gpu_processing.py)
- [modules/onnx_optimize.py](modules/onnx_optimize.py)
- [modules/platform_info.py](modules/platform_info.py)
- [modules/video_capture.py](modules/video_capture.py)

</details>



## Purpose and Scope

This document details the hardware acceleration subsystem in Deep-Live-Cam, which routes AI model inference through optimized hardware backends (NVIDIA CUDA, Apple CoreML, Microsoft DirectML, Intel OpenVINO) via ONNX Runtime, and provides a platform-specific image processing and video capture layer.

---

## Platform and Accelerator Detection

System hardware capabilities are queried once at startup in `modules/platform_info.py`. This module defines global boolean flags and detection functions that the rest of the application imports to select execution paths without querying environment states repeatedly.

| Code Entity | Detection Logic | Role / Target |
|:---|:---|:---|
| `IS_APPLE_SILICON` | `_platform.system() == "Darwin" and _platform.machine() == "arm64"` | Triggers Apple Neural Engine (ANE) optimizations [modules/platform_info.py:19]() |
| `HAS_TORCH_CUDA` | `_detect_torch_cuda()` via `torch.cuda.is_available()` | Checks PyTorch NVIDIA GPU support [modules/platform_info.py:22-27]() |
| `ONNX_PROVIDERS` | `_detect_onnx_providers()` via `onnxruntime.get_available_providers()` | Enumerates available ONNX execution backends [modules/platform_info.py:30-35]() |
| `accelerator_label()` | Evaluates `HAS_CUDA_PROVIDER`, `HAS_COREML_PROVIDER`, etc. | Returns a human-readable banner string for console and GUI logs [modules/platform_info.py:70-81]() |

Sources: [modules/platform_info.py:1-44](), [modules/platform_info.py:70-82]()

---

## Execution Provider Architecture

Deep-Live-Cam delegates neural network execution to ONNX Runtime using hardware-specific execution providers. 

### Provider Configuration and Inference Flow

The following diagram maps the logical subsystem flow from global configuration flags down to ONNX Runtime session execution, bridging natural language identifiers to actual code entities.

```mermaid
graph TD
    subgraph "Initialization Space"
        Globals["modules.globals.execution_providers"] --> Build["build_provider_config()"]
    end

    subgraph "Provider Configuration Space"
        Build --> CUDA["CUDAExecutionProvider<br/>(modules/platform_info.py:40)"]
        Build --> CoreML["CoreMLExecutionProvider<br/>(modules/platform_info.py:41)"]
        Build --> OpenVINO["OpenVINOExecutionProvider<br/>(modules/platform_info.py:43)"]
        CoreML --> Opts["OPENVINO_PROVIDER_CONFIG<br/>(modules/platform_info.py:48-51)"]
    end

    subgraph "Session Execution Space"
        CUDA --> Session["onnxruntime.InferenceSession"]
        Opts --> Session
        Session --> Warmup["warmup_session()"]
        Warmup --> Run["run_inference()"]
    end

    subgraph "Memory Optimization Space"
        Run -.-> |"Utilizes"| Bind["IO Binding"]
        Bind -.-> |"Target"| OrtVal["onnxruntime.OrtValue"]
    end
```

Sources: [modules/platform_info.py:40-51](), [modules/globals.py]()

### CUDA IO Binding
When running inference with `CUDAExecutionProvider`, the application uses ONNX Runtime's IO Binding interface. Input tensors are uploaded directly to GPU memory buffers (`onnxruntime.OrtValue`), and output buffers are allocated directly in VRAM, eliminating host-to-device and device-to-host memory copy overhead per frame.

Sources: [modules/platform_info.py:40]()

---

## Apple Silicon Optimization (CoreML)

Apple Silicon execution relies on the CoreML Execution Provider. Because standard ONNX models contain operations and structures that force fallbacks to the CPU or fail on the Apple Neural Engine (ANE), `modules/onnx_optimize.py` implements an automated rewriting pipeline.

### CoreML Graph Optimization Passes

The function `optimize_for_coreml(model_path, input_shape)` processes the ONNX model graph via four specialized transformation passes before caching and loading [modules/onnx_optimize.py:40-53]():

1. **Shape/Gather Constant Folding (`_fold_shape_gather`)**: Evaluates dynamic `Shape` → `Gather` chains when input dimensions are known at load time, baking them into static tensor initializers [modules/onnx_optimize.py:101-108]().
2. **Pad(reflect) Decomposition (`_decompose_reflect_pad`)**: Rewrites reflection padding operations (`Pad(mode=reflect)`, unsupported by CoreML) into equivalent sequences of `Slice` and `Concat` nodes [modules/onnx_optimize.py:12-16]().
3. **Split → Slice Decomposition (`_decompose_split`)**: Converts multi-way `Split` operations into individual `Slice` nodes to prevent graph partitioning [modules/onnx_optimize.py:18-20]().
4. **Scalar Gather Widening (`_rewrite_scalar_gather`)**: Broadens rank-0 index tensors to rank-1 `[1]` with a trailing `Squeeze` to satisfy CoreML builder constraints for style-modulated models like GFPGAN [modules/onnx_optimize.py:22-26]().

Sources: [modules/onnx_optimize.py:1-94]()

---

## GPU-Accelerated Image Processing

The `modules/gpu_processing.py` module exposes drop-in replacements for OpenCV operations utilizing `cv2.cuda.GpuMat`.

### OpenCV CUDA Execution Control
OpenCV CUDA acceleration is disabled by default. At typical webcam resolutions (~960x540), the explicit overhead of uploading matrices to VRAM and downloading them back to host memory outweighs the execution speedup of simple point operations. Heavy AI workloads are instead handled via ONNX Runtime's execution providers. To force-enable OpenCV CUDA processing, the environment variable `OPENCV_CUDA_PROCESSING=1` must be set [modules/gpu_processing.py:31-39]().

| Function Entity | Underlying CUDA Implementation | Fallback Path |
|:---|:---|:---|
| `gpu_gaussian_blur()` | `cv2.cuda.createGaussianFilter()` [modules/gpu_processing.py:103]() | `cv2.GaussianBlur()` [modules/gpu_processing.py:111]() |
| `gpu_add_weighted()` | `cv2.cuda.addWeighted()` [modules/gpu_processing.py:134]() | `cv2.addWeighted()` [modules/gpu_processing.py:139]() |
| `gpu_sharpen()` | `cv2.cuda.createGaussianFilter()` + `cv2.cuda.addWeighted()` [modules/gpu_processing.py:166-170]() | CPU unsharp mask [modules/gpu_processing.py:176-177]() |

### GPU Processing Data Flow

```mermaid
graph LR
    CPU["numpy.ndarray<br/>(Host RAM)"] -->|"gpu_src.upload()"| VRAM_In["cv2.cuda.GpuMat<br/>(VRAM)"]
    VRAM_In --> Op["cv2.cuda Operation<br/>(e.g. addWeighted)"]
    Op --> VRAM_Out["gpu_dst<br/>(VRAM)"]
    VRAM_Out -->|"gpu_dst.download()"| CPU_Result["numpy.ndarray<br/>(Host RAM)"]
```

Sources: [modules/gpu_processing.py:29-50](), [modules/gpu_processing.py:97-139]()

---

## Video Capture Acceleration

The `VideoCapturer` class in `modules/video_capture.py` implements platform-specific capture strategies to ensure optimal ingest throughput and prevent USB bandwidth bottlenecks.

* **Windows DirectShow & MSMF (`VideoCapturer.start`)**: Windows initialization queries `pygrabber.dshow_graph.FilterGraph` to validate device indices [modules/video_capture.py:27-34](). It opens streams using `cv2.CAP_DSHOW` with construction parameters forcing `MJPG` compression (`cv2.VideoWriter_fourcc(*'MJPG')`) at requested dimensions and framerates. This avoids fallback to uncompressed YUYV streams that saturate USB bus bandwidth at high resolutions [modules/video_capture.py:39-59]().
* **Empirical Frame Rate Measurement (`VideoCapturer._measure_fps`)**: Because `cv2.CAP_PROP_FPS` frequently returns inaccurate hardware flags under DirectShow, the capture loop discards an initial warmup burst and empirically times a sample of 30 frames to establish ground-truth capture speeds for adaptive threading [modules/video_capture.py:95-101](), [modules/video_capture.py:135-156]().

Sources: [modules/video_capture.py:13-107](), [modules/video_capture.py:135-157]()

---

# Page: NSFW Content Filtering

# NSFW Content Filtering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/capturer.py](modules/capturer.py)
- [modules/predicter.py](modules/predicter.py)
- [modules/ui.py](modules/ui.py)

</details>



## Purpose and Scope

This document describes the NSFW (Not Safe For Work) content filtering system in Deep-Live-Cam. The filtering mechanism provides ethical safeguards by detecting and preventing the processing of inappropriate media including nudity and graphic content. This implementation integrates the `opennsfw2` library to analyze images and video frames using deep learning models.

The system is designed to intercept content at the earliest possible stage in the processing pipeline to prevent unauthorized generation of sensitive material.

**Sources:** [modules/predicter.py:1-50]()

## Architecture Overview

The NSFW filtering system integrates with the global state and provides specialized prediction functions for different media types. It uses a probability-based classification with a hardcoded threshold to determine if content should be blocked.

### Natural Language to Code Entity Mapping

The following diagram maps high-level filtering concepts to specific code entities within the `modules/predicter.py` and global configuration modules.

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserToggle["User Enable/Disable"]
        SafetyThreshold["Safety Threshold"]
        ImageCheck["Image Analysis"]
        VideoCheck["Video Analysis"]
        LiveCheck["Live Frame Analysis"]
    end

    subgraph "Code Entity Space"
        UserToggle --> G_NSFW["modules.globals.nsfw_filter"]
        SafetyThreshold --> P_MAX["modules.predicter.MAX_PROBABILITY"]
        ImageCheck --> P_IMG["modules.predicter.predict_image()"]
        VideoCheck --> P_VID["modules.predicter.predict_video()"]
        LiveCheck --> P_FRM["modules.predicter.predict_frame()"]
    end

    subgraph "External Dependencies"
        P_IMG --> O_NSFW["opennsfw2"]
        P_VID --> O_NSFW
        P_FRM --> O_NSFW
    end
```

**Sources:** [modules/predicter.py:23-50]()

## OpenNSFW2 Integration

The system leverages `opennsfw2`, which provides a pretrained model for NSFW content detection. The backend configuration dynamically selects an available framework backend (`torch`, `tensorflow`, or `jax`) before Keras and opennsfw2 are imported [modules/predicter.py:9-15](). The model outputs a probability score where higher values indicate a higher likelihood of inappropriate content.

### Model Initialization and Lifecycle

The model is lazily loaded and cached as a global variable within the `predicter` module to optimize performance during batch processing or live streaming.

```mermaid
graph LR
    subgraph "modules/predicter.py"
        ModelVar["model (global)"]
        PredictFn["predict_frame()"]
        InitCheck{"model is None?"}
        MakeModel["opennsfw2.make_open_nsfw_model()"]
        RunInference["model.predict()"]

        PredictFn --> InitCheck
        InitCheck -- "Yes" --> MakeModel
        MakeModel --> ModelVar
        ModelVar --> RunInference
        InitCheck -- "No" --> RunInference
    end
```

**Sources:** [modules/predicter.py:25-41]()

### Technical Constants

The system uses a fixed threshold and frame sampling rate to classify content:

| Constant | Value | File Reference | Purpose |
| :--- | :--- | :--- | :--- |
| `MAX_PROBABILITY` | `0.85` | [modules/predicter.py:23]() | Minimum score required to flag content as NSFW. |
| `frame_interval` | `100` | [modules/predicter.py:49]() | Sampling rate for video analysis (1 frame every 100). |

**Sources:** [modules/predicter.py:23-49]()

## Prediction Logic and Data Flow

The `predicter` module provides three entry points for content moderation.

### 1. Image Prediction
`predict_image(target_path: str)` calls the library directly and compares the resulting score against the threshold [modules/predicter.py:44-45]().

**Sources:** [modules/predicter.py:44-45]()

### 2. Video Prediction
`predict_video(target_path: str)` samples frames at a 100-frame interval using `opennsfw2.predict_video_frames`. It returns `True` if **any** sampled frame exceeds the `MAX_PROBABILITY` [modules/predicter.py:48-50]().

**Sources:** [modules/predicter.py:48-50]()

### 3. Frame Prediction (Live/Real-time)
`predict_frame(target_frame: Frame)` handles individual NumPy arrays, typically from a webcam or video stream.

**Data Flow for Frame Prediction:**
1. **Color Correction:** If `modules.globals.color_correction` is enabled, the frame is converted from BGR to RGB using `modules.gpu_processing.gpu_cvt_color` [modules/predicter.py:29-31]().
2. **Preprocessing:** The frame is converted to a PIL Image and preprocessed using the `YAHOO` strategy [modules/predicter.py:33-34]().
3. **Inference:** The image is expanded for batch processing (`numpy.expand_dims`) and passed to the model [modules/predicter.py:39-40]().

```mermaid
sequenceDiagram
    participant G as modules.globals
    participant P as modules.predicter
    participant GPU as modules.gpu_processing
    participant O as opennsfw2

    P->>G: Check color_correction
    alt color_correction is True
        P->>GPU: gpu_cvt_color(target_frame, COLOR_BGR2RGB)
        GPU-->>P: RGB Frame
    end
    P->>O: preprocess_image(image, YAHOO)
    P->>O: model.predict(views)
    O-->>P: probability
    P-->>P: probability > 0.85
```

**Sources:** [modules/predicter.py:28-41]()

## System Configuration

The NSFW filter is controlled by a global flag that is typically set via the UI or CLI arguments during application initialization.

*   **Global Flag:** `modules.globals.nsfw_filter` (boolean).
*   **Default State:** `False`.

When enabled, the application lifecycle invokes these predictor functions before passing frames to processors like `face_swapper` or `face_enhancer`.

**Sources:** [modules/predicter.py:28-50]()

## Media Handling and Capturer Interaction

The filtering system works in tandem with `modules/capturer.py` to ensure frames are correctly formatted for analysis.

*   **MJPEG Format:** The capturer sets `cv2.CAP_PROP_FOURCC` to `MJPG` to ensure consistent color space handling [modules/capturer.py:10-11]().
*   **Color Space:** If `color_correction` is enabled in `globals.py`, the capturer forces RGB conversion [modules/capturer.py:13-15]().
*   **GPU Acceleration:** When color conversion is required, it utilizes `modules.gpu_processing.gpu_cvt_color` for efficiency [modules/capturer.py:28]().

**Sources:** [modules/capturer.py:7-31]()

---

# Page: Internationalization System

# Internationalization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [locales/de.json](locales/de.json)
- [locales/es.json](locales/es.json)
- [locales/ru.json](locales/ru.json)
- [locales/zh.json](locales/zh.json)
- [modules/gettext.py](modules/gettext.py)

</details>



## Purpose and Scope

The Internationalization System provides multi-language support for Deep-Live-Cam's user interface. It enables the application to display text in different languages by loading translation files at runtime and providing a translation mechanism throughout the codebase. The system supports multiple locales including English (default), Chinese, Russian, Spanish, and German.

This document covers the translation mechanism, file format, and integration patterns.

Sources: [modules/gettext.py:4-26](), [locales/zh.json:1-46]()

---

## System Overview

The internationalization system follows a simple key-value translation model:
- English text serves as both the default language and the translation key.
- Translation files are stored as JSON in the `locales/` directory [modules/gettext.py:15-17]().
- A single `LanguageManager` class handles loading and lookup [modules/gettext.py:4]().
- A translation function `_()` provides transparent access to the loaded dictionary [modules/gettext.py:24-26]().

**Key Design Principles:**
- **Fallback by default**: Missing translations return the English key [modules/gettext.py:26]().
- **Zero configuration for English**: No translation file needed for English (`en`) [modules/gettext.py:12-13]().
- **Minimal API surface**: Single function `_()` for all translations [modules/gettext.py:24]().
- **File-based locales**: Simple JSON files, no compilation step [modules/gettext.py:16-17]().

Sources: [modules/gettext.py:4-26]()

---

## Architecture Components

### Translation Engine and Data Flow

```mermaid
graph TB
    subgraph "Application Entry"
        UI_Init["ui.init()"]
    end
    
    subgraph "Translation Engine [modules/gettext.py]"
        LangMgr["LanguageManager"]
        LoadLang["load_language()"]
        TransFunc["_() lookup"]
    end
    
    subgraph "Translation Storage [locales/]"
        ZhJson["zh.json"]
        RuJson["ru.json"]
        EsJson["es.json"]
        DeJson["de.json"]
    end
    
    subgraph "UI Consumers"
        GlobalUnderscore["Global _ function"]
        UILabels["UI Labels"]
        StatusMsgs["Status Messages"]
    end
    
    UI_Init -->|"Creates instance"| LangMgr
    LangMgr -->|"Calls"| LoadLang
    LoadLang -->|"Reads JSON"| ZhJson
    LoadLang -->|"Reads JSON"| RuJson
    LoadLang -->|"Reads JSON"| EsJson
    LoadLang -->|"Reads JSON"| DeJson
    
    LangMgr -->|"Assigns method"| GlobalUnderscore
    TransFunc -->|"Provides lookup"| GlobalUnderscore
    GlobalUnderscore -->|"Wraps strings"| UILabels
    GlobalUnderscore -->|"Wraps strings"| StatusMsgs
```
Sources: [modules/gettext.py:4-26](), [locales/zh.json:1-46](), [locales/ru.json:1-45](), [locales/es.json:1-46](), [locales/de.json:1-46]()

---

## LanguageManager Class

The `LanguageManager` class in `modules/gettext.py` encapsulates all translation logic [modules/gettext.py:4-26]().

### Class Structure

| Method | Purpose | Parameters | Return Type |
|--------|---------|------------|-------------|
| `__init__` | Initialize manager with default language [modules/gettext.py:5-8]() | `default_language: str` | `None` |
| `load_language` | Load translation file from disk [modules/gettext.py:10-22]() | `language_code: str` | `bool` |
| `_` | Look up translated string [modules/gettext.py:24-26]() | `key: str, default: str` | `str` |

### Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `current_language` | `str` | Currently loaded language code [modules/gettext.py:6]() |
| `translations` | `dict` | Key-value mapping of translations [modules/gettext.py:7]() |

### Implementation Details

**Initialization** [modules/gettext.py:5-8]():
The constructor sets the `current_language`, initializes an empty `translations` dictionary, and calls `load_language`.

**Language Loading** [modules/gettext.py:10-22]():
- English (`"en"`) returns `True` immediately without loading a file [modules/gettext.py:12-13]().
- For other languages, it constructs a path to `locales/{language_code}.json` [modules/gettext.py:15]().
- It opens the file with `utf-8` encoding and parses the JSON content into `self.translations` [modules/gettext.py:16-17]().
- Returns `False` and prints an error if the file is not found [modules/gettext.py:20-22]().

**Translation Lookup** [modules/gettext.py:24-26]():
The `_` method uses `self.translations.get(key)`. If the key is missing, it returns the `default` value (if provided) or the `key` itself.

Sources: [modules/gettext.py:4-26]()

---

## Translation File Format

Translation files are stored in the `locales/` directory with the naming pattern `{language_code}.json`.

### File Structure

Translation files are flat JSON objects mapping English source strings to translated strings:

```json
{
    "English source string": "Translated string",
    "Select a face": "Translated value"
}
```

### Comparative Locales Example

| English Key (Key) | Chinese (`zh.json`) | Russian (`ru.json`) | Spanish (`es.json`) | German (`de.json`) |
|-------------|---------------------|---------------------|--------------------|--------------------|
| `"Source x Target Mapper"` | `"Source x Target Mapper"` | `"Сопоставитель Источник x Цель"` | `"Mapeador de fuente x destino"` | `"Quelle x Ziel Zuordnung"` |
| `"select a source image"` | `"选择一个源图像"` | `"выберите исходное изображение"` | `"Seleccionar imagen fuente"` | `"Wähle ein Quellbild"` |
| `"Preview"` | `"预览"` | `"Предпросмотр"` | `"Vista previa"` | `"Vorschau"` |
| `"Start"` | `"开始"` | `"Старт"` | `"Iniciar"` | `"Starten"` |
| `"Mouth Mask"` | `"口罩"` | `"Маска рта"` | `"Máscara de boca"` | `"Mundmaske"` |

Sources: [locales/zh.json:2-22](), [locales/ru.json:2-21](), [locales/es.json:2-21](), [locales/de.json:2-21]()

---

## Runtime Lookup Process

The following diagram bridges the code entity `LanguageManager` to the natural language space by showing how a raw string becomes a localized UI element.

```mermaid
flowchart TD
    subgraph "Code Entity Space"
        CodeCall["UI Module Call<br/>_('Processing...')"]
        LangMgrLookup["LanguageManager._(key)"]
        TransDict["self.translations<br/>(dict)"]
    end
    
    subgraph "Natural Language Space"
        TargetLang["Target Locale<br/>(e.g., ru.json)"]
        OutputStr["'Обработка...'"]
    end

    CodeCall --> LangMgrLookup
    LangMgrLookup --> TransDict
    TargetLang -.->|"Parsed into"| TransDict
    TransDict -->|"Match Found"| OutputStr
    TransDict -->|"Match Not Found"| CodeCall
```
Sources: [modules/gettext.py:16-26](), [locales/ru.json:25]()

---

## UI Integration and Initialization

The UI module typically initializes the translation system during its startup sequence.

### Localization Sequence

```mermaid
sequenceDiagram
    participant UI as modules.ui
    participant LM as LanguageManager
    participant FS as File System (locales/)
    
    UI->>LM: LanguageManager(default_language='zh')
    LM->>LM: load_language('zh')
    LM->>FS: Open 'locales/zh.json'
    FS-->>LM: JSON Data
    LM->>LM: self.translations = json.load(file)
    Note over UI, LM: Global _ function assigned to LM._
    UI->>LM: _("Processing...")
    LM-->>UI: "处理中..."
```
Sources: [modules/gettext.py:5-26](), [locales/zh.json:25]()

### Fallback Hierarchy

1.  **Primary**: Translated value from the loaded JSON dictionary [modules/gettext.py:26]().
2.  **Secondary**: Explicitly provided `default` parameter in the `_()` call [modules/gettext.py:26]().
3.  **Tertiary**: The original English `key` string [modules/gettext.py:26]().

This ensures the UI always displays meaningful text even when translations are missing or the locale file is corrupted.

Sources: [modules/gettext.py:24-26]()

---

## Current Translation Coverage

The system currently manages translations for approximately 45 unique keys across the application.

### Key Categories

| Category | Examples (English Keys) |
|----------|-------------------------|
| **Action Buttons** | `"Start"`, `"Live"`, `"Destroy"`, `"Add"`, `"Clear"`, `"Submit"` |
| **Status Updates** | `"Processing..."`, `"Processing succeed!"`, `"Getting unique faces"` |
| **Error Messages** | `"Failed to start camera"`, `"Please select a source image first"` |
| **Feature Toggles**| `"Face Enhancer"`, `"Mouth Mask"`, `"Keep audio"`, `"Many faces"` |
| **File Operations**| `"save image output file"`, `"select a target image or video"` |

Sources: [locales/zh.json:1-46](), [locales/ru.json:1-45](), [locales/es.json:1-46](), [locales/de.json:1-46]()

### File Path Reference

| File | Role |
|------|------|
| `modules/gettext.py` | Core translation engine implementation [modules/gettext.py:4]() |
| `locales/zh.json` | Chinese (Simplified) locale data [locales/zh.json:1]() |
| `locales/ru.json` | Russian locale data [locales/ru.json:1]() |
| `locales/es.json` | Spanish locale data [locales/es.json:1]() |
| `locales/de.json` | German locale data [locales/de.json:1]() |

Sources: [modules/gettext.py](), [locales/zh.json](), [locales/ru.json](), [locales/es.json](), [locales/de.json]()

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [pyproject.toml](pyproject.toml)

</details>



This guide provides an overview for developers who want to understand, modify, or extend the Deep-Live-Cam codebase. As a parent page, it introduces core architectural concepts, development workflows, and links out to detailed child pages for specific subsystems.

For details on project directory layout, see [Project Structure](#5.1).  
For setting up your workstation, see [Development Environment Setup](#5.2).  
For APIs of core modules, see [Core Components Reference](#5.3).  
For writing custom processors, see [Frame Processor Development](#5.4).  
For GUI modifications, see [UI Development](#5.5).  
For pre-PR checks and code quality standards, see [Testing and Quality Assurance](#5.6).  
For bug reporting guidelines, see [Bug Reporting](#5.7).

Sources: [CONTRIBUTING.md:1-38](), [pyproject.toml:1-9]()

---

## High-Level Architecture

Deep-Live-Cam uses a modular design centered around global state management, dynamic frame processors, and a PySide6 GUI interface. The system boots via `run.py`, which initializes the application lifecycle through `modules.core.run()` [modules/core.py:287-299]().

### System Component Mapping

This diagram bridges natural language concepts to concrete code entities in the repository.

```mermaid
graph LR
    subgraph "Natural Language Space"
        Entry["Application Entry"]
        Config["Global Configuration"]
        Processing["Frame Processing Pipeline"]
        UnicodeIO["Unicode File I/O"]
    end

    subgraph "Code Entity Space"
        run["run.py"]
        globals["modules/globals.py"]
        core_run["modules.core.run()"]
        proc_core["modules.processors.frame.core"]
        unicode_util["modules.imread_unicode()"]
    end

    Entry --- run
    Config --- globals
    Processing --- core_run
    Processing --- proc_core
    UnicodeIO --- unicode_util
```

Sources: [modules/core.py:287-299](), [modules/globals.py:1-30](), [modules/processors/frame/core.py:1-20](), [modules/__init__.py:13-38]()

### Module Dependency Overview

```mermaid
graph TB
    subgraph "Entry Point"
        runpy["run.py"]
    end
    
    subgraph "Core & State"
        corePy["modules/core.py"]
        globalsPy["modules/globals.py"]
    end
    
    subgraph "Presentation"
        uiPy["modules/ui.py"]
    end
    
    subgraph "Processors"
        frameCorePy["modules/processors/frame/core.py"]
        faceSwapperPy["modules/processors/frame/face_swapper.py"]
    end
    
    runpy --> corePy
    corePy --> globalsPy
    corePy --> uiPy
    corePy --> frameCorePy
    frameCorePy --> faceSwapperPy
```

Sources: [modules/core.py:1-300](), [modules/processors/frame/core.py:1-85]()

---

## Development Workflow and Contribution Standards

### Branching Strategy

To maintain codebase stability, contributions must follow a tiered branching workflow:
*   **`premain`**: All pull requests and changes must target `premain` initially to undergo automated and manual testing [CONTRIBUTING.md:7-11]().
*   **`main`**: The stable production branch. Changes from `premain` are merged here after extensive validation [CONTRIBUTING.md:11-12]().
*   **`experimental`**: Dedicated to large refactors or highly disruptive features requiring community review [CONTRIBUTING.md:12-15]().

Sources: [CONTRIBUTING.md:5-15]()

### Code Quality and Linting

The project enforces deterministic, low-risk linting rules via `ruff` as specified in `pyproject.toml` targeting Python 3.10 [pyproject.toml:1-9](). Developers should run lint checks locally before submitting code.

Sources: [pyproject.toml:1-9]()

---

## Summary of Child Pages

| Section | Child Page Title | Summary |
|---------|------------------|---------|
| 5.1 | [Project Structure](#5.1) | Directory layout, source file organization, and module roles |
| 5.2 | [Development Environment Setup](#5.2) | Installing Python 3.10+, dependencies, and execution providers |
| 5.3 | [Core Components Reference](#5.3) | Reference for `modules.core`, `modules.globals`, and utilities |
| 5.4 | [Frame Processor Development](#5.4) | Implementing custom frame processing logic and plugins |
| 5.5 | [UI Development](#5.5) | PySide6 integration, custom widgets, and state binding |
| 5.6 | [Testing and Quality Assurance](#5.6) | Pre-PR checklist, stability tests, and performance criteria |
| 5.7 | [Bug Reporting](#5.7) | Guidelines and template for filing effective bug reports |

Sources: [CONTRIBUTING.md:1-38](), [pyproject.toml:1-9]()

---

# Page: Project Structure

# Project Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [modules/__init__.py](modules/__init__.py)
- [modules/custom_types.py](modules/custom_types.py)
- [modules/tkinter_fix.py](modules/tkinter_fix.py)
- [modules/typing.py](modules/typing.py)

</details>



## Purpose

This document provides an overview of the Deep-Live-Cam repository organization, module hierarchy, and file purposes. It maps directory structures to their functional roles and documents the relationships between major components.

For detailed component APIs, see page 5.3. For high-level system architecture, see page 4.1.

Sources: `modules/__init__.py:1-39`, `modules/typing.py:1-8`

## Repository Structure

The repository is organized into the following top-level directories:

```
Deep-Live-Cam/
├── run.py                      # Main entry point
├── run-cuda.bat                # CUDA launcher script
├── run-directml.bat            # DirectML launcher script
├── requirements.txt            # Python dependencies
├── modules/                    # Core application code
├── models/                     # AI model files (downloaded separately)
├── locales/                    # Translation files
├── media/                      # Documentation media assets
└── temp/                       # Temporary frame processing directory
```

**Directory Tree with Purpose**

```mermaid
graph TD
    Root["Deep-Live-Cam/"]
    
    Root --> Entry["Entry Points"]
    Entry --> RunPy["run.py"]
    Entry --> RunCuda["run-cuda.bat"]
    Entry --> RunDML["run-directml.bat"]
    
    Root --> Modules["modules/"]
    Modules --> CorePy["core.py"]
    Modules --> GlobalsPy["globals.py"]
    Modules --> UiPy["ui.py"]
    Modules --> Processors["processors/"]
    Modules --> FaceAnalyser["face_analyser.py"]
    Modules --> Utilities["utilities.py"]
    Modules --> Capturer["capturer.py"]
    Modules --> Predicter["predicter.py"]
    Modules --> VideoCapture["video_capture.py"]
    Modules --> ClusterAnalysis["cluster_analysis.py"]
    Modules --> Gettext["gettext.py"]
    Modules --> InitPy["__init__.py"]
    Modules --> TypingPy["typing.py"]
    Modules --> CustomTypesPy["custom_types.py"]
    Modules --> TkinterFix["tkinter_fix.py"]
    
    Processors --> FrameDir["frame/"]
    FrameDir --> FrameCore["core.py"]
    FrameDir --> FaceSwapper["face_swapper.py"]
    FrameDir --> FaceEnhancer["face_enhancer.py"]
    
    Root --> Models["models/"]
    Models --> Inswapper["inswapper_128_fp16.onnx"]
    Models --> GFPGAN["GFPGANv1.4.pth"]
    
    Root --> Locales["locales/"]
    Locales --> LocaleFiles["*.json translation files"]
    
    Root --> Config["Configuration"]
    Config --> SwitchStates["switch_states.json"]
```

Sources: `modules/__init__.py:1-39`, `modules/typing.py:1-8`, `modules/custom_types.py:1-7`, `modules/tkinter_fix.py:1-26`

## Entry Points

### run.py

Main entry point that invokes the core execution logic. It calls `core.run()` which parses arguments, performs pre-checks, and initializes the application in either headless or GUI mode.

### Batch Scripts

**run-cuda.bat**
```
python run.py --execution-provider cuda
```
Launches with CUDA execution provider for NVIDIA GPUs.

**run-directml.bat**
```
python run.py --execution-provider dml
```
Launches with DirectML execution provider for AMD/Intel GPUs on Windows.

Sources: `modules/__init__.py:1-39`

## Configuration and State Files

### switch_states.json

Persists UI toggle states between sessions. Stores user preferences for UI switches and settings to ensure continuity across application restarts.

Sources: `modules/__init__.py:1-39`

## modules/ Directory

The `modules/` directory contains all core application logic organized into Python modules.

**Module Hierarchy and Purpose**

| Module File | Key Functions/Classes | Purpose |
|-------------|----------------------|---------|
| `core.py` | `parse_args()`, `run()`, `start()`, `destroy()` | Application lifecycle management, argument parsing, resource control |
| `globals.py` | Global variables | Shared configuration state accessed across all modules |
| `metadata.py` | `name`, `version` | Application metadata (e.g., "Deep-Live-Cam") |
| `ui.py` | `init()`, `create_root()`, `create_preview()` | GUI implementation using CustomTkinter/PySide6 |
| `face_analyser.py` | `get_one_face()`, `get_many_faces()` | InsightFace integration for face detection and analysis |
| `utilities.py` | `extract_frames()`, `create_video()` | FFmpeg operations and file management utilities |
| `capturer.py` | `get_video_frame()` | Video frame extraction functions |
| `predicter.py` | `predict_frame()` | NSFW content filtering using opennsfw2 |
| `video_capture.py` | `VideoCapturer` class | Camera capture management for live mode |
| `cluster_analysis.py` | `find_cluster_centroids()` | KMeans clustering for face identification |
| `gettext.py` | `LanguageManager` class | Internationalization and translation management |
| `typing.py` | `Face`, `Frame` | Type definitions for static analysis [modules/typing.py:6-7]() |
| `custom_types.py` | `Face`, `Frame` | Alternative type definitions [modules/custom_types.py:6-7]() |
| `tkinter_fix.py` | `apply_patch()` | Monkey patches Tkinter to prevent screen change errors [modules/tkinter_fix.py:4-23]() |
| `__init__.py` | `imread_unicode()`, `imwrite_unicode()` | Unicode-safe image I/O wrappers for OpenCV [modules/__init__.py:13-38]() |

Sources: `modules/__init__.py:13-38`, `modules/typing.py:1-8`, `modules/custom_types.py:1-7`, `modules/tkinter_fix.py:1-26`

### Unicode Support in I/O

The application uses specialized wrappers in `modules/__init__.py` to handle file paths containing non-ASCII characters, which standard OpenCV functions often fail to process correctly on Windows due to ANSI code page limitations [modules/__init__.py:6-12]().

*   `imread_unicode(path, flags)`: Reads an image by loading the file as a bytes array via NumPy (`np.fromfile`) and decoding it in memory (`cv2.imdecode`) [modules/__init__.py:13-20]().
*   `imwrite_unicode(path, img, params)`: Writes an image by encoding it to a buffer and writing the bytes out using NumPy's `tofile()` method [modules/__init__.py:27-38]().

Sources: `modules/__init__.py:6-38`

### modules/processors/frame/

Frame processor implementations follow a plugin architecture.

| Module File | Key Functions | Purpose |
|-------------|--------------|---------|
| `core.py` | `process_video()`, `multi_process_frame()` | Frame processor orchestration and parallel execution |
| `face_swapper.py` | `swap_face()`, `process_frame()` | Face swapping using the inswapper model |
| `face_enhancer.py` | `enhance_face()`, `process_frame()` | Face enhancement using GFPGAN or GPEN models |

Each processor module implements a standard interface including `pre_check()`, `pre_start()`, `process_image()`, and `process_video()`.

Sources: `modules/__init__.py:1-39`

## models/ Directory

The `models/` directory stores AI model weights. These files are typically excluded from version control and must be downloaded separately.

**Required Models**

| Model File | Format | Purpose |
|------------|--------|---------|
| `inswapper_128_fp16.onnx` | ONNX | Face swapping inference model |
| `GFPGANv1.4.pth` | PyTorch | Face restoration and enhancement |

Sources: `modules/__init__.py:1-39`

## locales/ Directory

The `locales/` directory contains JSON translation files for internationalization. Each file is named by language code (e.g., `zh.json` for Chinese). Files are loaded by the `LanguageManager` class in `modules/gettext.py`.

Sources: `modules/__init__.py:1-39`

## Module Import Dependencies

**Core Module Dependency Graph**

```mermaid
graph TD
    RunPy["run.py"] --> CoreRun["modules.core.run()"]
    
    CoreRun --> ParseArgs["core.parse_args()"]
    CoreRun --> PreCheck["core.pre_check()"]
    CoreRun --> UIInit["modules.ui.init()"]
    CoreRun --> CoreStart["core.start()"]
    
    ParseArgs --> Globals["modules.globals"]
    
    CoreStart --> GetProcessors["processors.frame.core.get_frame_processors_modules()"]
    CoreStart --> Utilities["modules.utilities"]
    
    GetProcessors --> FaceSwapper["processors.frame.face_swapper"]
    GetProcessors --> FaceEnhancer["processors.frame.face_enhancer"]
    
    FaceSwapper --> FaceAnalyser["modules.face_analyser"]
    FaceSwapper --> GlobalsRef["modules.globals"]
    FaceSwapper --> Typing["modules.typing"]
    
    FaceEnhancer --> GlobalsRef2["modules.globals"]
    
    FaceAnalyser --> ClusterAnalysis["modules.cluster_analysis"]
    FaceAnalyser --> InitPy["modules.__init__.py"]
    
    UIInit --> Gettext["modules.gettext"]
    UIInit --> Capturer["modules.capturer"]
    UIInit --> Predicter["modules.predicter"]
    UIInit --> VideoCapture["modules.video_capture"]
    UIInit --> TkinterFix["modules.tkinter_fix"]
```

Sources: `modules/typing.py:1-8`, `modules/custom_types.py:1-7`, `modules/__init__.py:1-39`, `modules/tkinter_fix.py:1-26`

## Feature-to-Code Mapping

**Natural Language Features to Implementation**

```mermaid
graph LR
    subgraph Features["User-Facing Features"]
        ImageMode["Image Processing Mode"]
        VideoMode["Video Processing Mode"]
        LiveMode["Webcam Live Mode"]
        FaceSwapping["Face Swapping"]
        FaceEnhancement["Face Enhancement"]
        UnicodePath["Unicode Path Support"]
    end
    
    subgraph Implementation["Code Implementation"]
        StartFunc["core.start()"]
        ProcessImage["frame_processor.process_image()"]
        ProcessVideo["frame_processor.process_video()"]
        
        SwapFace["face_swapper.swap_face()"]
        EnhanceFace["face_enhancer.enhance_face()"]
        
        ImreadUni["modules.imread_unicode()"]
        ImwriteUni["modules.imwrite_unicode()"]
    end
    
    subgraph Models["AI Models"]
        InswapperONNX["models/inswapper_128_fp16.onnx"]
        GFPGANPth["models/GFPGANv1.4.pth"]
    end
    
    ImageMode --> StartFunc
    VideoMode --> StartFunc
    LiveMode --> StartFunc
    
    StartFunc --> ProcessImage
    StartFunc --> ProcessVideo
    
    FaceSwapping --> SwapFace
    SwapFace --> InswapperONNX
    
    FaceEnhancement --> EnhanceFace
    EnhanceFace --> GFPGANPth
    
    UnicodePath --> ImreadUni
    UnicodePath --> ImwriteUni
```

Sources: `modules/__init__.py:13-38`

## Development Workflow

The project structure supports a development workflow where:

1.  **Frame Processors**: New processors can be added to `modules/processors/frame/` by following the established interface.
2.  **UI Extensions**: The GUI can be modified in `modules/ui.py`.
3.  **Global State**: New configuration flags are added to `modules/globals.py`.
4.  **Types**: Common data structures like `Face` and `Frame` are standardized in `modules/typing.py` [modules/typing.py:6-7]() and `modules/custom_types.py` [modules/custom_types.py:6-7]().
5.  **Platform Compatibility**: Low-level fixes like the Tkinter screen change patch are isolated in `modules/tkinter_fix.py` [modules/tkinter_fix.py:4-23]().

Sources: `modules/typing.py:6-7`, `modules/custom_types.py:6-7`, `modules/tkinter_fix.py:1-26`

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitattributes](.gitattributes)
- [.github/dependabot.yml](.github/dependabot.yml)
- [mypi.ini](mypi.ini)
- [pyproject.toml](pyproject.toml)

</details>



## Purpose and Scope

This document provides comprehensive instructions for setting up a development environment for Deep-Live-Cam. It covers repository setup, dependency installation, development workflow, and quality assurance requirements for contributors. This guide focuses on the technical configuration required to modify the codebase, as opposed to simple end-user installation.

For information about the overall project structure and file organization, see **5.1 Project Structure**. For API documentation and component interfaces, see **5.3 Core Components Reference**.

Sources: [pyproject.toml:1-9](), [mypi.ini:1-7]()

---

## Prerequisites

Before setting up the development environment, ensure the following prerequisites are met:

| Requirement | Specification | Notes |
|------------|--------------|-------|
| Python | 3.10 or higher | Required for modern type hinting and async support |
| Git | Latest stable | For repository management |
| FFmpeg | Latest stable | Required for video frame extraction and encoding |
| RAM | 8GB minimum | 16GB+ recommended for development and GPU acceleration |
| Disk Space | 5GB+ free | For models, dependencies, and temporary files |

### Platform-Specific Requirements

**Windows:**
- Visual Studio Build Tools (required for compiling certain Python extensions)
- CUDA Toolkit 11.8+ (for NVIDIA GPU support)

**macOS:**
- Xcode Command Line Tools
- Apple Silicon (M1/M2/M3) for CoreML acceleration

**Linux:**
- Build essentials (`gcc`, `g++`, `make`)
- Development headers for Python and system libraries

Sources: [pyproject.toml:2](), [.gitattributes:1-2]()

---

## Virtual Environment Configuration

### Creating a Virtual Environment

Using Python's built-in `venv` module is required to avoid dependency pollution and manage package versions cleanly.

```bash
# Create virtual environment
python -m venv venv

# Activate on Windows
venv\Scripts\activate

# Activate on macOS/Linux
source venv/bin/activate
```

Sources: [.gitattributes:1-2]()

---

## Dependency Installation and Management

### Package Automation

The repository utilizes Dependabot to maintain python ecosystem dependencies automatically, tracking updates on a weekly schedule via configuration in `.github/dependabot.yml`.

```mermaid
graph TB
    subgraph "Natural_Language_Space"
        DependencyManagement["Dependency_Automation"]
    end

    subgraph "Code_Entity_Space"
        DependabotConfig[".github/dependabot.yml"]
        PipEcosystem["package-ecosystem:pip"]
    end

    DependencyManagement --> DependabotConfig
    DependabotConfig --- PipEcosystem
```

Sources: [.github/dependabot.yml:1-6]()

---

## Static Analysis and Linting

Deep-Live-Cam enforces code quality through strict linting and type checking configurations defined in project settings.

### Ruff Configuration

The project uses `ruff` for fast linting. The configuration targets Python 3.10 and enforces specific deterministic rules to prevent common errors [pyproject.toml:1-9]().

- **Target Version**: `py310` [pyproject.toml:2]()
- **Selected Rules**:
    - `E701`: Multiple statements on one line (colon) [pyproject.toml:9]()
    - `E711/E712`: Comparison to `None` or `True/False` [pyproject.toml:9]()
    - `F401`: Unused imports [pyproject.toml:9]()
    - `F541`: f-string without placeholders [pyproject.toml:9]()

### Mypy Configuration

For static type checking, the `mypi.ini` file defines a strict environment to ensure type safety across all core modules [mypi.ini:1-7]().

- `check_untyped_defs = True`: Checks the body of functions without type annotations [mypi.ini:2]()
- `disallow_untyped_defs = True`: Forces developers to provide type hints for all function signatures [mypi.ini:5]()
- `disallow_any_generics = True`: Prevents the use of generic types without explicit parameters [mypi.ini:3]()
- `ignore_missing_imports = True`: Suppresses errors for libraries without type stubs [mypi.ini:6]()

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        StaticAnalysis["Static_Analysis"]
        TypeChecking["Type_Checking"]
    end

    subgraph "Code_Entity_Space"
        RuffConfig["pyproject.toml"]
        MypyConfig["mypi.ini"]
        RuffLint["tool.ruff.lint"]
    end

    StaticAnalysis --> RuffConfig
    TypeChecking --> MypyConfig
    RuffConfig --- RuffLint
```

Sources: [pyproject.toml:1-9](), [mypi.ini:1-7]()

---

# Page: Core Components Reference

# Core Components Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/core.py](modules/core.py)
- [modules/globals.py](modules/globals.py)
- [modules/metadata.py](modules/metadata.py)
- [modules/utilities.py](modules/utilities.py)

</details>



## Purpose and Scope

This page provides a technical reference for the core modules that form the foundation of Deep-Live-Cam's architecture: `modules.core`, `modules.globals`, `modules.metadata`, `modules.utilities`, and frame processor integrations. These components handle application lifecycle management, global configuration state, media I/O via FFmpeg, and execution coordination.

---

## System Component Overview

The following diagram illustrates how the core components interact with each other and with the rest of the system:

**System Entity Relationship Diagram**
```mermaid
graph TB
    subgraph "Entry Point"
        run_py["run.py"]
    end
    
    subgraph "modules.core"
        parse_args["parse_args()"]
    end
    
    subgraph "modules.globals"
        source_path["source_path"]
        target_path["target_path"]
        frame_processors["frame_processors"]
        execution_providers["execution_providers"]
        source_target_map["source_target_map"]
        simple_map["simple_map"]
    end
    
    subgraph "modules.utilities"
        run_ffmpeg["run_ffmpeg()"]
        extract_frames["extract_frames()"]
        create_video["create_video()"]
    end
    
    subgraph "modules.processors.frame.core"
        get_modules["get_frame_processors_modules()"]
        process_video_in_memory["process_video_in_memory()"]
    end
    
    subgraph "modules.ui"
        ui_init["init()"]
    end
    
    run_py --> parse_args
    parse_args --> source_path
    parse_args --> execution_providers
    
    parse_args --> ui_init
    
    get_modules --> extract_frames
    get_modules --> create_video
    
    extract_frames --> run_ffmpeg
    create_video --> run_ffmpeg
```

**Sources:** [modules/core.py:26-92](), [modules/globals.py:1-79](), [modules/utilities.py:1-189]()

---

## modules.core - Application Lifecycle Manager

The `modules.core` module orchestrates the application startup and configuration parsing. It handles command-line arguments, environment setup for ONNX runtime and PyTorch/CUDA, and signal handling [modules/core.py:1-114]().

### Argument Parsing and Configuration
The `parse_args()` function [modules/core.py:40-70]() uses `argparse` to process CLI arguments and populate `modules.globals` [modules/core.py:72-91](). It also handles deprecated arguments like `-f` and `--face` [modules/core.py:104-107](), as well as legacy CPU core and GPU vendor flags [modules/core.py:108-114]().

**Sources:** [modules/core.py:40-114]()

---

## modules.globals - Global Configuration State

The `modules.globals` module serves as a centralized state repository containing module-level variables shared across the entire application.

### Key Configuration Variables

| Variable | Type | Default | Purpose |
|----------|------|---------|---------|
| `source_path` | `str \| None` | `None` | Path to source face image [modules/globals.py:22]() |
| `target_path` | `str \| None` | `None` | Path to target image/video [modules/globals.py:23]() |
| `frame_processors` | `List[str]` | `[]` | Active processors list [modules/globals.py:27]() |
| `execution_providers` | `List[str]` | `[]` | ONNX Runtime providers list [modules/globals.py:50]() |
| `source_target_map` | `List[Dict]` | `[]` | Detailed face mapping data for image/video [modules/globals.py:18]() |
| `simple_map` | `Dict` | `{}` | Simplified face mapping for live/simple mode [modules/globals.py:19]() |
| `mouth_mask` | `bool` | `False` | Enable mouth area masking/pasting [modules/globals.py:64]() |
| `dml_lock` | `threading.Lock` | `Lock()` | Threading lock for DirectML operations [modules/globals.py:79]() |

**Sources:** [modules/globals.py:1-79]()

---

## modules.utilities - Media and FFmpeg Operations

This module abstracts media handling and external tool execution, specifically wrapping FFmpeg for frame extraction and video creation.

### FFmpeg Integration
The `run_ffmpeg()` function [modules/utilities.py:19-39]() executes FFmpeg commands with hardware acceleration flags (`-hwaccel auto`) [modules/utilities.py:24]() and thread count configuration based on `modules.globals.execution_threads` [modules/utilities.py:26]().

### Hardware-Accelerated Video Encoding
The `create_video()` function [modules/utilities.py:80-189]() implements encoder selection logic depending on the active `execution_providers`:

| Provider | Encoder | Quality Setting |
|----------|---------|-----------------|
| `CUDAExecutionProvider` | `h264_nvenc` / `hevc_nvenc` | `-cq` [modules/utilities.py:98]() |
| `DmlExecutionProvider` | `h264_amf` / `hevc_amf` | `-qp_i` / `-qp_p` [modules/utilities.py:119-120]() |
| CPU (Default) | `libx264` / `libx265` | `-crf` [modules/utilities.py:135]() |

**Sources:** [modules/utilities.py:80-189]()

### Frame Extraction
`extract_frames()` [modules/utilities.py:64-77]() converts target video files into an image sequence (`%04d.png`) within a temporary directory [modules/utilities.py:66-76](), enforcing `format=rgb24` [modules/utilities.py:73]() and `-vsync 0` [modules/utilities.py:74]() to prevent duplicate frames.

**Sources:** [modules/utilities.py:64-77]()

---

## modules.metadata - Application Metadata

The `modules.metadata` module defines basic application identification constants used in version banners and UI titles.

### Constants
- `name`: `'Deep-Live-Cam'` [modules/metadata.py:1]()
- `version`: `'2.1.5'` [modules/metadata.py:2]()
- `edition`: `'GitHub Edition'` [modules/metadata.py:3]()

**Sources:** [modules/metadata.py:1-3]()

---

# Page: Frame Processor Development

# Frame Processor Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/core.py](modules/processors/frame/core.py)
- [modules/processors/frame/face_enhancer_gpen512.py](modules/processors/frame/face_enhancer_gpen512.py)

</details>



This document provides technical guidance for developers creating new frame processors for the Deep-Live-Cam system. Frame processors are modular components that transform video frames, implementing operations such as face swapping, face enhancement, or other image processing tasks.

For information about the overall processing pipeline architecture, see [Processing Pipeline Architecture](#4.5). For details on face-specific processing implementations, see [Face Swapping Implementation](#4.7) and [Face Enhancement System](#4.8).

---

## Frame Processor Interface Specification

All frame processors must implement the `FRAME_PROCESSORS_INTERFACE` contract defined in `modules/processors/frame/core.py` [modules/processors/frame/core.py:17-23](). The interface consists of five required methods:

| Method | Purpose | Required |
|--------|---------|----------|
`pre_check()` | Verify prerequisites and download models | Yes |
`pre_start()` | Validate readiness before processing | Yes |
`process_frame(source_face, temp_frame, detected_faces)` | Process a single frame | Yes |
`process_image(source_path, target_path, output_path)` | Process a static image | Yes |
`process_video(source_path, temp_frame_paths)` | Process video frames | Yes |

Each processor must also define a `NAME` module-level constant for identification in status messages [modules/processors/frame/face_enhancer_gpen512.py:23]().

**Validation and Security**

The core system enforces strict validation through the `ALLOWED_PROCESSORS` whitelist [modules/processors/frame/core.py:25-30]():

```python
ALLOWED_PROCESSORS = {
    'face_swapper',
    'face_enhancer',
    'face_enhancer_gpen256',
    'face_enhancer_gpen512'
}
```

Any processor not in this whitelist will be rejected during loading [modules/processors/frame/core.py:32-35]().

Sources: `modules/processors/frame/core.py:16-44()`, `modules/processors/frame/face_enhancer_gpen512.py:23-27()`

---

## Frame Processor Lifecycle

The lifecycle of a frame processor is managed by `modules.processors.frame.core`. Modules are loaded dynamically based on user selection or UI state.

### Loading Sequence Diagram

```mermaid
sequenceDiagram
    participant UI as "UI / CLI"
    participant Core as "modules.processors.frame.core"
    participant Loader as "load_frame_processor_module()"
    participant Processor as "face_enhancer_gpen512"
    participant Globals as "modules.globals"

    UI->>Core: Request processor 'face_enhancer_gpen512'
    Core->>Loader: load_frame_processor_module('face_enhancer_gpen512')
    Loader->>Loader: Check ALLOWED_PROCESSORS whitelist
    alt Not in whitelist
        Loader-->>Core: Exit with error
    end
    Loader->>Processor: importlib.import_module()
    Loader->>Processor: Validate FRAME_PROCESSORS_INTERFACE
    alt Missing interface method
        Loader-->>Core: Exit with error
    end
    Loader-->>Core: Return processor module
    Core->>Core: Append to FRAME_PROCESSORS_MODULES
    Core->>Globals: Update globals.frame_processors list
    
    Note over UI,Processor: Pre-execution validation
    UI->>Processor: "pre_check()"
    Processor->>Processor: Download models via _obtain_model()
    Processor-->>UI: Return success/failure
    
    UI->>Processor: "pre_start()"
    Processor->>Processor: Validate target path readiness
    Processor-->>UI: Return success/failure
    
    Note over UI,Processor: Processing phase
    UI->>Processor: "process_image()" / "process_video()"
    Processor->>Processor: Execute frame transformations
    Processor-->>UI: Save results
```

Sources: `modules/processors/frame/core.py:32-83()`, `modules/processors/frame/face_enhancer_gpen512.py:56-71()`

**Dynamic Loading and Unloading**

The `set_frame_processors_modules_from_ui()` function enables runtime modification of active processors based on the `modules.globals.fp_ui` dictionary [modules/processors/frame/core.py:58-83]():

1. **Loading**: When `fp_ui[processor_name] == True`, the processor is loaded via `load_frame_processor_module()` and added to `FRAME_PROCESSORS_MODULES` [modules/processors/frame/core.py:62-68]().
2. **Unloading**: When `fp_ui[processor_name] == False`, the processor is removed from the active list [modules/processors/frame/core.py:74-80]().
3. **Synchronization**: Changes to `fp_ui` trigger immediate updates to `modules.globals.frame_processors` [modules/processors/frame/core.py:67-68]().

Sources: `modules/processors/frame/core.py:58-83()`

---

## Creating a New Frame Processor

### Step 1: File Structure and Naming

Create a new Python module in `modules/processors/frame/` with a descriptive name (e.g., `face_enhancer_gpen512.py`). The module name must be added to `ALLOWED_PROCESSORS` in `modules/processors/frame/core.py` [modules/processors/frame/core.py:25-30]().

### Step 2: Implement Required Interface Methods

The following diagram maps logical requirements to code entities in `face_enhancer_gpen512.py`.

```mermaid
graph TD
    Module["face_enhancer_gpen512.py"] --> NAME["NAME = 'DLC.FACE-ENHANCER-GPEN512'"]
    Module --> PreCheck["pre_check() -> bool"]
    Module --> PreStart["pre_start() -> bool"]
    Module --> ProcessFrame["process_frame(source_face, temp_frame, detected_faces) -> Frame"]
    Module --> ProcessImage["process_image(source_path, target_path, output_path) -> None"]
    Module --> ProcessVideo["process_video(source_path, temp_frame_paths) -> None"]
    
    PreCheck --> ModelDownload["_obtain_model() / ensure_model()"]
    PreCheck --> ConditionalDownload["conditional_download()"]
    
    PreStart --> PathValidation["is_image() / is_video()"]
    
    ProcessFrame --> EnhanceLogic["enhance_face(temp_frame, target_face)"]
    ProcessImage --> ImageFileIO["imread_unicode() -> process_frame() -> imwrite_unicode()"]
    ProcessVideo --> DelegateToCore["core.process_video(source_path, temp_frame_paths, process_frames)"]
    
    ProcessVideo --> ProcessFrames["process_frames(source_path, temp_frame_paths, progress)"]
    ProcessFrames --> ProcessFrame
```

Sources: `modules/processors/frame/face_enhancer_gpen512.py:23-147()`, `modules/processors/frame/core.py:17-23()`

### Step 3: Implement `pre_check()`

The `pre_check()` method downloads required models and verifies accessibility [modules/processors/frame/face_enhancer_gpen512.py:56-64]():

```python
def pre_check() -> bool:
    if _obtain_model() is None:
        update_status(
            f"Could not obtain {MODEL_FILE}. Place it in the models folder "
            "manually or check your internet connection.",
            NAME,
        )
        return False
    return True
```

**Key Responsibilities:**
- Obtain model files via `_obtain_model()` and `ensure_model()` [modules/processors/frame/face_enhancer_gpen512.py:37-53]().
- Return `False` if any prerequisite fails.

Sources: `modules/processors/frame/face_enhancer_gpen512.py:37-64()`

### Step 4: Implement `pre_start()`

The `pre_start()` method validates readiness before processing begins [modules/processors/frame/face_enhancer_gpen512.py:67-71]():

```python
def pre_start() -> bool:
    if not is_image(modules.globals.target_path) and not is_video(modules.globals.target_path):
        update_status("Select an image or video for target path.", NAME)
        return False
    return True
```

**Key Responsibilities:**
- Verify target path is a valid image or video.
- Use `update_status()` from `modules.core` for user feedback [modules/processors/frame/face_enhancer_gpen512.py:10]().
- Return `False` to halt processing if requirements not met.

Sources: `modules/processors/frame/face_enhancer_gpen512.py:67-71()`

### Step 5: Implement Processing Functions

Processors must handle frame extraction and transformation logic. 

**process_video(source_path, temp_frame_paths)**

Delegates to core video processing infrastructure [modules/processors/frame/face_enhancer_gpen512.py:145-146]():

```python
def process_video(source_path: str | None, temp_frame_paths: List[str]) -> None:
    modules.processors.frame.core.process_video(source_path, temp_frame_paths, process_frames)
```

Sources: `modules/processors/frame/face_enhancer_gpen512.py:120-146()`, `modules/processors/frame/core.py:110-116()`

---

## Multi-Processing Architecture

The core system provides parallel processing infrastructure through `multi_process_frame()` and `process_video()` [modules/processors/frame/core.py:84-116]():

```mermaid
graph TB
    Input["temp_frame_paths<br/>(List of frame paths)"]
    
    Input --> BatchCalc["Calculate batch_size<br/>max(1, min(32, frames / threads))"]
    
    BatchCalc --> Executor["ThreadPoolExecutor<br/>max_workers = execution_threads"]
    
    Executor --> Loop["For each batch"]
    
    Loop --> Submit["Submit process_frames()<br/>for each path in batch"]
    
    Submit --> Wait["Wait for batch completion<br/>future.result()"]
    
    Wait --> NextBatch{"More<br/>batches?"}
    
    NextBatch -->|Yes| Loop
    NextBatch -->|No| Complete["Processing complete"]
    
    Submit -.->|Error| ErrorHandler["Print error, continue"]
    ErrorHandler -.-> Wait
```

**Batch Processing Strategy**

The system processes frames in batches to manage memory efficiently [modules/processors/frame/core.py:88-108]():

1. **Batch Size Calculation**: `batch_size = max(1, min(32, len(temp_frame_paths) // max(1, max_workers)))` [modules/processors/frame/core.py:90]().
2. **Sequential Batch Execution**: Each batch completes before the next begins, preventing memory overflow [modules/processors/frame/core.py:102-103]().
3. **Parallel Frame Processing**: Within each batch, frames process in parallel using `ThreadPoolExecutor` [modules/processors/frame/core.py:92]().
4. **Error Isolation**: Individual frame failures don't halt overall processing [modules/processors/frame/core.py:106-108]().

Additionally, for high performance without disk bottlenecks, `process_video_in_memory()` processes raw frames via FFmpeg pipes [modules/processors/frame/core.py:118-128]().

Sources: `modules/processors/frame/core.py:84-157()`

---

## Hardware Acceleration Integration

Frame processors should utilize hardware acceleration when available. This is typically managed during the creation of the inference session via `create_onnx_session()` and `warmup_session()` [modules/processors/frame/face_enhancer_gpen512.py:84-85]().

**Platform-Specific Optimizations**

1. **In-Memory Processing**: Prefer `process_video_in_memory` to eliminate disk I/O bottlenecks [modules/processors/frame/core.py:118-128]().
2. **Execution Providers**: The system supports multiple backends including CUDA, CoreML, and DirectML, configured via `modules.globals.execution_providers` [modules/processors/frame/core.py:114]().

Sources: `modules/processors/frame/face_enhancer_gpen512.py:74-87()`, `modules/processors/frame/core.py:114-128()`

---

## Best Practices

### Thread Safety

1. **Thread Locks**: Protect global singletons during initialization using `threading.Lock()` [modules/processors/frame/face_enhancer_gpen512.py:29]() and `get_enhancer()` [modules/processors/frame/face_enhancer_gpen512.py:74-87]().
2. **Model Persistence**: Use global variables (e.g., `ENHANCER`) to store initialized models to avoid reloading per frame [modules/processors/frame/face_enhancer_gpen512.py:28]().

### Interface Compliance

Before submitting a new frame processor, ensure it implements all five methods of the `FRAME_PROCESSORS_INTERFACE` [modules/processors/frame/core.py:17-23]() and is added to the `ALLOWED_PROCESSORS` list [modules/processors/frame/core.py:25-30]().

Sources: `modules/processors/frame/face_enhancer_gpen512.py:28-87()`, `modules/processors/frame/core.py:17-30()`

---

# Page: UI Development

# UI Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/ui.json](modules/ui.json)
- [modules/ui.py](modules/ui.py)
- [modules/ui_tooltip.py](modules/ui_tooltip.py)
- [requirements.txt](requirements.txt)

</details>



This document covers the graphical user interface implementation in Deep-Live-Cam, which utilizes a PySide6-based architecture defined in `modules/ui.py`. It details the modern dark UI, state management, multi-threaded webcam preview system, and face mapping interfaces.

## Overview

The UI system is implemented in [modules/ui.py:1-1550]() using the PySide6 (Qt) framework. The interface provides a modern dark theme and controls for:

- Source and target selection with drag-and-drop support.
- Processing option toggles (`keep_fps`, `keep_audio`, `many_faces`, `map_faces`, etc.).
- Face enhancer selection via dropdown menus.
- Transparency, sharpness, and mouth mask sliders.
- Live webcam preview with a sophisticated multi-threaded processing architecture.
- Face mapping dialogs for both static processing and live modes.
- Integrated status reporting and internationalization via `LanguageManager` [modules/ui.py:68-68].

The UI communicates with the processing backend through `modules.globals`, which serves as the central state repository [modules/ui.py:54-54].

Sources: [modules/ui.py:1-106](), [modules/globals.py:1-77]()

## UI Architecture

### Component Hierarchy

The application uses a standard Qt hierarchy centered around `MainWindow` [modules/ui.py:219-219]. The UI is styled using a comprehensive CSS-like stylesheet (QSS) defined at [modules/ui.py:111-213]().

**Main Window Hierarchy**
```mermaid
graph TB
    MainWindow["MainWindow (QMainWindow)<br/>Main application window"]
    PreviewWindow["PreviewWindow (QMainWindow)<br/>Video preview window"]
    MapperDialog["MapperDialog (QDialog)<br/>Face mapping for image/video"]
    LiveMapperDialog["LiveMapperDialog (QDialog)<br/>Face mapping for webcam"]
    
    MainWindow --> SourceGroup["Source Selection<br/>source_label, select_face_button"]
    MainWindow --> TargetGroup["Target Selection<br/>target_label, select_target_button"]
    MainWindow --> OptionsGroup["Processing Toggles<br/>keep_fps, keep_audio, many_faces<br/>map_faces, poisson_blend, etc."]
    MainWindow --> EnhancerGroup["Enhancer Controls<br/>enhancer_dropdown"]
    MainWindow --> SliderGroup["Slider Controls<br/>opacity_slider<br/>sharpness_slider<br/>mouth_mask_size_slider"]
    MainWindow --> ActionButtons["Action Buttons<br/>start_button, preview_button<br/>live_button, stop_button"]
    MainWindow --> StatusDisplay["status_label"]
    
    PreviewWindow --> PreviewLabel["preview_label<br/>Displays processed frame"]
    PreviewWindow --> PreviewSlider["preview_slider<br/>Video frame selection"]
    
    MapperDialog --> ScrollArea["QScrollArea"]
    ScrollArea --> MappingRows["Mapping Rows<br/>Source selection + Target preview"]
    
    LiveMapperDialog --> LiveScrollArea["QScrollArea"]
    LiveMapperDialog --> LiveMappingRows["Mapping Rows<br/>Manual source/target selection"]
```
Sources: [modules/ui.py:35-52](), [modules/ui.py:111-213](), [modules/ui.py:171-576](), [modules/ui.py:733-750](), [modules/ui.py:1334-1375]()

### Global State and UI Synchronization

The UI uses a bridge pattern (`_UIBridge`) to handle cross-thread communication between the processing logic and the Qt event loop [modules/ui.py:225-225]. The `_UIBridge` class manages signals like `status_signal` to ensure thread-safe UI updates.

**Data Flow and State Management**
```mermaid
graph LR
    UIControls["PySide6 Widgets<br/>CheckBoxes, Sliders, ComboBoxes"]
    GlobalsModule["modules.globals<br/>Central state repository"]
    UIBridge["_UIBridge (QObject)<br/>Qt Signals/Slots"]
    PersistentStorage["switch_states.json<br/>Persisted UI state"]
    
    UIControls -->|"setattr()"| GlobalsModule
    UIControls -->|"save_switch_states()"| PersistentStorage
    PersistentStorage -->|"load_switch_states()"| GlobalsModule
    UIBridge -->|"status_signal"| UIControls
    
    subgraph "State Variables"
        BoolFlags["keep_fps, keep_audio,<br/>many_faces, map_faces,<br/>poisson_blend, etc."]
        FPDict["fp_ui dict<br/>face_enhancer toggles"]
        FloatVars["opacity, sharpness,<br/>mouth_mask_size"]
    end
    
    GlobalsModule --> BoolFlags
    GlobalsModule --> FPDict
    GlobalsModule --> FloatVars
```
Sources: [modules/ui.py:124-169](), [modules/ui.py:216-231](), [modules/globals.py:1-77]()

## Main Window Creation

The main application window is initialized via `init()`, which sets up the `LanguageManager`, loads switch states, and instantiates the `MainWindow` [modules/ui.py:4-5]().

### Key UI Controls and State Mapping

| Control Type | Global Variable | Purpose | Code Reference |
|--------------|----------------|---------|----------------|
| `source_label` | `modules.globals.source_path` | Displays source face image | [modules/ui.py:188-189]() |
| `target_label` | `modules.globals.target_path` | Displays target image/video | [modules/ui.py:191-192]() |
| `keep_fps_checkbox` | `modules.globals.keep_fps` | Preserve original FPS | [modules/ui.py:221-233]() |
| `many_faces_switch` | `modules.globals.many_faces` | Swap all detected faces | [modules/ui.py:263-275]() |
| `map_faces_switch` | `modules.globals.map_faces` | Enable face mapping UI | [modules/ui.py:295-308]() |
| `enhancer_dropdown` | `modules.globals.fp_ui` | Select enhancement model | [modules/ui.py:407-446]() |
| `opacity_slider` | `modules.globals.opacity` | Blend swapped face | [modules/ui.py:449-486]() |
| `sharpness_slider` | `modules.globals.sharpness` | Sharpen output | [modules/ui.py:488-512]() |
| `mouth_mask_size_slider` | `modules.globals.mouth_mask_size` | Mouth mask strength | [modules/ui.py:514-558]() |

Sources: [modules/ui.py:171-576]()

### State Persistence

UI state is saved to `switch_states.json` whenever a control changes and loaded at startup via initialization routines [modules/ui.py:146-169](). This ensures user preferences for enhancers and toggles persist across sessions.

Sources: [modules/ui.py:124-169]()

## Multi-Threaded Webcam Preview

The webcam preview system uses a multi-threaded architecture to maintain a responsive UI while performing heavy AI inference.

### Thread Architecture

```mermaid
graph TB
    Camera["VideoCapturer<br/>Camera hardware"]
    CaptureThread["_capture_thread_func<br/>Capture raw frames"]
    CaptureQueue["capture_queue<br/>Queue size=2"]
    
    DetectionThread["_detection_thread_func<br/>Face detection loop"]
    DetectionShared["latest_frame_holder[0]<br/>detection_result dict"]
    
    ProcessingThread["_processing_thread_func<br/>Swap + Enhancement"]
    ProcessedQueue["processed_queue<br/>Queue size=2"]
    
    DisplayTimer["QTimer<br/>16ms (60 FPS)"]
    PreviewLabel["preview_label<br/>Displays result"]
    
    Camera --> CaptureThread
    CaptureThread -->|"put_nowait()"| CaptureQueue
    CaptureQueue -->|"get()"| ProcessingThread
    
    ProcessingThread -->|"Update"| DetectionShared
    DetectionThread -->|"Analyze"| DetectionShared
    
    ProcessingThread -->|"put_nowait()"| ProcessedQueue
    ProcessedQueue -->|"get_nowait()"| DisplayTimer
    DisplayTimer -->|"setPixmap()"| PreviewLabel
```
Sources: [modules/ui.py:1074-1094](), [modules/ui.py:1096-1121](), [modules/ui.py:1123-1236](), [modules/ui.py:1300-1331]()

### Thread Details

1. **Capture Thread (`_capture_thread_func`)**: Reads raw frames from `VideoCapturer` and pushes them into `capture_queue` [modules/ui.py:1074-1094]().
2. **Detection Thread (`_detection_thread_func`)**: Continuously monitors the `latest_frame_holder` to update face locations asynchronously from the face swapping process [modules/ui.py:1096-1121]().
3. **Processing Thread (`_processing_thread_func`)**: Pulls frames from the capture queue, retrieves the latest detection results, applies the active frame processors (swapper, enhancer), and pushes results to `processed_queue` [modules/ui.py:1123-1236]().
4. **Display Loop**: Triggered periodically by a `QTimer`, it pulls frames from `processed_queue` and updates the UI label [modules/ui.py:1300-1331]().

Sources: [modules/ui.py:1074-1331]()

## Face Mapping UI

### Image/Video Mapping (`MapperDialog`)

Triggered when `map_faces` is enabled and the user starts processing [modules/ui.py:612-730](). It auto-detects unique faces in the target via `get_unique_faces_from_target_image` or `get_unique_faces_from_target_video` and allows the user to assign source images to each target face slot [modules/face_analyser.py:63-64]().

Sources: [modules/ui.py:612-730](), [modules/face_analyser.py:63-64]()

### Webcam Mapping (`LiveMapperDialog`)

Used for live webcam mode (`LiveMapperDialog`) [modules/ui.py:1334-1550](). Unlike the static mapper, it allows users to manually add blank mapping slots and assign both source and target face associations to build a `simple_map` via `simplify_maps` [modules/face_analyser.py:66-66]().

Sources: [modules/ui.py:1334-1550](), [modules/face_analyser.py:66-66]()

## Camera Detection

The application implements platform-specific camera enumeration logic within camera management routines:

- **Windows**: Uses `pygrabber.dshow_graph.FilterGraph` for robust DirectShow device discovery [modules/ui.py:1012-1046]().
- **macOS**: Restricts enumeration to indices `0` and `1` to avoid backend segmentation faults [modules/ui.py:1052-1058]().
- **Linux**: Probes indices `0` through `9` using standard `cv2.VideoCapture` calls [modules/ui.py:1060-1071]().

Sources: [modules/ui.py:1012-1071]()

## Internationalization

The UI supports multi-locale translations via `LanguageManager` [modules/ui.py:68-68]. All display strings are wrapped with the translation helper `_()`, which delegates lookups to `LanguageManager._(text)` [modules/ui.py:228-232]().

Sources: [modules/ui.py:228-232](), [modules/gettext.py:1-20]()

## Adding New UI Controls

Developers looking to add new UI components or configuration parameters can follow these steps:

1. **Define State**: Add the corresponding state variable or tracking flag to `modules/globals.py`.
2. **Instantiate Widget**: Create the widget (e.g., `QCheckBox`, `QSlider`, `QComboBox`) and attach it to the `MainWindow` layout inside `modules/ui.py`.
3. **Connect Signals**: Connect the widget's signals (such as `stateChanged` or `valueChanged`) to a callback handler that updates the global state variable and triggers `save_switch_states()` [modules/ui.py:146-169]().
4. **Wrap Text**: Ensure all user-facing labels pass through the `_()` translation function [modules/ui.py:228-232]().
5. **Tooltips**: Assign tooltips using standard PySide6 mechanisms where helpful.

Sources: [modules/ui.py:124-169](), [modules/ui.py:171-576](), [modules/globals.py:1-77]()

---

# Page: Testing and Quality Assurance

# Testing and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [benchmark_pipeline.py](benchmark_pipeline.py)
- [modules/cluster_analysis.py](modules/cluster_analysis.py)
- [tests/test_core_map_faces_fallback.py](tests/test_core_map_faces_fallback.py)
- [tests/test_face_analyser_get_one_face.py](tests/test_face_analyser_get_one_face.py)

</details>



This page describes the testing strategies, quality requirements, and validation procedures for the Deep-Live-Cam codebase. It covers pre-flight validation checks, manual testing procedures, performance benchmarking, automated unit tests (including cluster analysis and face analyser components), and the comprehensive pre-pull request checklist that ensures code quality and system stability.

For information about setting up a development environment, see section 5.2. For details on the core processing pipeline, see section 4.5.

---

## Testing Philosophy

Deep-Live-Cam employs a primarily manual testing approach focused on real-world usage scenarios, complemented by localized unit tests and static code analysis. The testing strategy emphasizes:
- **Multi-mode validation**: Testing across image processing, video processing, and live webcam modes.
- **Cross-platform verification**: Validating behavior on different execution providers (CPU, CUDA, CoreML, DirectML).
- **Performance benchmarking**: Measuring processing speeds, FPS, and resource usage using specialized scripts.
- **Stability testing**: Extended runtime tests to detect memory leaks, GPU overloading, and crashes.
- **Feature interaction testing**: Validating combinations of features (face mapping, enhancement, masking, and fallback handling).

Sources: [benchmark_pipeline.py:1-5](), [tests/test_core_map_faces_fallback.py:98-135]()

---

## Automated Quality Control

The project utilizes automated linting via GitHub Actions and targeted unit tests to maintain code health.

### Linting and Style
The project uses `ruff` for static analysis and linting. This is enforced via a GitHub Action on every push to the `main` branch and all pull requests [.github/workflows/ruff.yml:1-16]().

### Unit Testing
The project maintains a suite of unit tests focusing on core logic, including `face_analyser` [tests/test_face_analyser_get_one_face.py:58-94]() and `core` video processing / map faces fallback behavior [tests/test_core_map_faces_fallback.py:98-135](). These tests use extensive mocking to isolate logic from heavy AI dependencies.

```mermaid
classDiagram
    class GetOneFaceTests {
        +test_uses_supplied_detected_faces_without_reanalysing_frame()
        +test_supplied_empty_detected_faces_returns_none()
        +test_without_supplied_faces_preserves_existing_detection_path()
    }
    class MapFacesFallbackTests {
        +test_map_faces_disk_fallback_extracts_frames_before_processing()
        +test_non_map_faces_pipe_success_does_not_extract_frames()
    }
    class Face {
        +bbox list
    }
    class face_analyser {
        +get_one_face(frame, detected_faces)
        -_analyse_faces(frame)
    }
    class core {
        +start()
    }
    GetOneFaceTests ..> face_analyser : tests
    GetOneFaceTests ..> Face : mocks
    MapFacesFallbackTests ..> core : tests
```
**Diagram: Unit Test Structure for Face Analysis and Core Fallbacks**

**Key Test Implementations:**
- **Redundancy Validation**: `test_uses_supplied_detected_faces_without_reanalysing_frame` ensures that if faces are already detected and passed to `get_one_face`, the system does not trigger a second analysis pass [tests/test_face_analyser_get_one_face.py:59-69]().
- **Empty Set Handling**: `test_supplied_empty_detected_faces_returns_none` confirms the system handles frames with no detected faces gracefully [tests/test_face_analyser_get_one_face.py:71-79]().
- **Selection Logic**: `test_without_supplied_faces_preserves_existing_detection_path` verifies that the default behavior (finding the left-most face) is preserved when no pre-detected faces are provided [tests/test_face_analyser_get_one_face.py:81-93]().
- **Map Faces Disk Fallback**: `test_map_faces_disk_fallback_extracts_frames_before_processing` validates that when `map_faces` is active and pipe execution is unavailable, frames are extracted to disk prior to video processing [tests/test_core_map_faces_fallback.py:99-122]().

Sources: [.github/workflows/ruff.yml:1-16](), [tests/test_face_analyser_get_one_face.py:1-97](), [tests/test_core_map_faces_fallback.py:98-135]()

---

## Performance Benchmarking Pipeline

A standalone tool, `benchmark_pipeline.py`, is used to measure the performance of the full face swap pipeline without GUI overhead. It simulates the exact data flow used in the live application.

### Pipeline Data Flow
The benchmark tool captures 200 frames and processes them using an optimized detection-skipping logic (analyzing every 3rd frame) to measure effective FPS [benchmark_pipeline.py:110-129]().

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Load AI Models"]
        B["Start Camera"]
        C["Process Frame"]
        D["Calculate FPS"]
    end

    subgraph "Code Entity Space"
        A1["FaceAnalysis(name='buffalo_l')"]
        A2["insightface.model_zoo.get_model('inswapper_128.onnx')"]
        B1["cv2.VideoCapture(0, cv2.CAP_DSHOW)"]
        C1["swap_model.get(frame, cached_face, source_face)"]
        C2["_fast_paste_back(frame, bgr_fake, aimg_dummy, M)"]
        D1["1000 / avg_total"]
    end

    A -- "Initializes" --> A1
    A -- "Initializes" --> A2
    B -- "Opens" --> B1
    C -- "Swaps" --> C1
    C -- "Blends" --> C2
    D -- "Computes" --> D1
```
**Diagram: Benchmark Pipeline Mapping (Logic to Code)**

**Benchmarked Metrics:**
- **queue.get**: Measures camera latency and frame retrieval time [benchmark_pipeline.py:169]().
- **detection (fa.get)**: Measures the cost of the `insightface` detection pass [benchmark_pipeline.py:170]().
- **ONNX swap**: Measures the inference time of the `inswapper_128.onnx` model [benchmark_pipeline.py:172]().
- **_fast_paste_back**: Measures the performance of the in-place blending algorithm [benchmark_pipeline.py:173]().

Sources: [benchmark_pipeline.py:31-43](), [benchmark_pipeline.py:49-56](), [benchmark_pipeline.py:127-154](), [benchmark_pipeline.py:160-181]()

---

## Cluster Analysis and Centroid Validation

For advanced features like unique face clustering in videos [modules/cluster_analysis.py:6-42](), functions such as `find_cluster_centroids` and `find_closest_centroid` require robustness testing against edge cases (empty embeddings, single-sample limits).

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        A["Validate Embeddings"]
        B["Compute KMeans"]
        C["Find Optimal Centroids"]
    end

    subgraph "Code Entity Space"
        A1["find_cluster_centroids(embeddings, max_k)"]
        B1["KMeans(n_clusters=k, random_state=0)"]
        C1["cluster_centroids[diffs.index(max(diffs)) + 1]"]
    end

    A -- "Checks" --> A1
    B -- "Fits" --> B1
    C -- "Extracts" --> C1
```
**Diagram: Cluster Analysis Pipeline**

Sources: [modules/cluster_analysis.py:6-32]()

---

## Quality Assurance Checklist

The project enforces a strict checklist for developers before submitting changes.

### Functionality Verification
- **Enhancer Toggle**: Test swaps with face enhancer enabled and disabled.
- **Face Mapping**: Verify that specific source faces correctly map to intended target faces (including fallback paths verified by `MapFacesFallbackTests`) [tests/test_core_map_faces_fallback.py:99-122]().
- **Camera Accuracy**: Ensure all connected video devices are accurately listed in the UI.

### Stability Requirements
| Requirement | Validation Method |
| :--- | :--- |
| **No GPU Overloading** | Run the application continuously for at least 15 minutes to ensure VRAM does not overflow and the driver does not crash. |
| **Boot Performance** | Verify that changes do not significantly increase the time required for application startup or model initialization. |
| **FPS Stability** | Ensure that real-time processing speed does not degrade over time during a session. |
| **Responsiveness** | Confirm the UI remains interactive (no "Not Responding" states) even during heavy processing. |

### Cross-Platform Validation
- **Windows-Specific**: Verify the cuDNN path fix for `torch` compatibility [benchmark_pipeline.py:9-13]().
- **Hardware Providers**: Ensure the code correctly falls back through `CUDAExecutionProvider`, `CoreMLExecutionProvider`, and `CPUExecutionProvider` based on available hardware [benchmark_pipeline.py:23-28]().

Sources: [.github/workflows/ruff.yml:1-16](), [benchmark_pipeline.py:9-28](), [modules/cluster_analysis.py:6-20](), [tests/test_core_map_faces_fallback.py:98-135](), [tests/test_face_analyser_get_one_face.py:58-94]()

---

# Page: Bug Reporting

# Bug Reporting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/bug_report.md](.github/ISSUE_TEMPLATE/bug_report.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



This document provides comprehensive guidelines for reporting bugs in Deep-Live-Cam. It explains the bug report template structure, required information, and best practices for submitting effective issue reports that can be acted upon quickly.

For information about development workflows and testing procedures, see **5.6 Testing and Quality Assurance**. For setting up a development environment to investigate bugs, see **5.2 Development Environment Setup**.

## Purpose and Scope

Bug reporting in Deep-Live-Cam follows a structured template system designed to ensure all necessary information is collected upfront. The template, located at [.github/ISSUE_TEMPLATE/bug_report.md:1-26](), enforces mandatory requirements that must be met for an issue to be considered valid. Issues that do not follow the template will be closed without notice and considered spam [.github/ISSUE_TEMPLATE/bug_report.md:1]().

This page covers:
- The official bug report template structure
- Required system information
- Mandatory confirmation checklist
- Information that helps developers diagnose issues
- Common mistakes to avoid

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-26]()

## Bug Report Template Structure

The bug report template consists of five primary sections that must be completed when filing an issue.

### Issue Triage Logic Flow
```mermaid
graph TD
    IssueCreation["Issue Creation"] --> TemplateLoad["Load bug_report.md Template"]
    
    TemplateLoad --> Section1["1. Bug Description<br/>(Mandatory)"]
    TemplateLoad --> Section2["2. Screenshots<br/>(If Applicable)"]
    TemplateLoad --> Section3["3. Error Message<br/>(Terminal Output)"]
    TemplateLoad --> Section4["4. Desktop Information<br/>(Mandatory)"]
    TemplateLoad --> Section5["5. Additional Context<br/>(Optional)"]
    
    Section1 --> ValidationCheck{"Template<br/>Followed?"}
    Section2 --> ValidationCheck
    Section3 --> ValidationCheck
    Section4 --> ValidationCheck
    Section5 --> ValidationCheck
    
    ValidationCheck -->|No| CloseIssue["Close Without Notice<br/>Considered Spam"]
    ValidationCheck -->|Yes| CheckConfirmation{"Confirmation<br/>Checklist<br/>Complete?"}
    
    CheckConfirmation -->|No| CloseIssue
    CheckConfirmation -->|Yes| CheckDuplicate{"Duplicate<br/>Issue?"}
    
    CheckDuplicate -->|Yes| CloseIssue
    CheckDuplicate -->|No| CheckPerformance{"Performance<br/>Query?"}
    
    CheckPerformance -->|Yes| CloseIssue
    CheckPerformance -->|No| ValidIssue["Valid Bug Report<br/>Ready for Triage"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-26]()

### Section 1: Bug Description (Mandatory)

The bug description must clearly and concisely explain what the issue is. This section corresponds to [.github/ISSUE_TEMPLATE/bug_report.md:3-4]().

**Required Content:**
- What behavior was expected
- What behavior actually occurred
- Steps to reproduce the issue
- Frequency of occurrence (always/sometimes/rare)

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:3-4]()

### Section 2: Screenshots (If Applicable)

Visual documentation helps diagnose UI-related issues, rendering problems, or unexpected output. This section is defined at [.github/ISSUE_TEMPLATE/bug_report.md:6-7]().

**When to Include Screenshots:**
- UI rendering issues
- Preview window display problems
- Face mapping interface issues
- Unexpected face swap results
- Error dialogs or pop-ups

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:6-7]()

### Section 3: Error Message (Critical)

Terminal error messages provide stack traces and exception information essential for debugging. This section is specified at [.github/ISSUE_TEMPLATE/bug_report.md:9-11]().

**Format:**
```text
<The error message in terminal>
```

**Required Information:**
- Complete stack trace (not truncated)
- Exception type and message
- Relevant log output

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:9-11]()

### Section 4: Desktop Information (Mandatory)

System specifications are critical for reproducing and diagnosing platform-specific issues. This section is defined at [.github/ISSUE_TEMPLATE/bug_report.md:13-17]().

### Hardware and Environment Mapping to Execution Providers
```mermaid
graph LR
    DesktopInfo["Desktop Information"] --> OS["OS<br/>(Windows/Linux/macOS)"]
    DesktopInfo --> Version["Version<br/>(e.g., 22)"]
    DesktopInfo --> GPU["GPU<br/>(Model & Driver)"]
    DesktopInfo --> CPU["CPU<br/>(Model & Cores)"]
    
    OS --> ExecutionProvider["Affects execution_providers"]
    GPU --> ExecutionProvider
    
    ExecutionProvider --> CUDA["CUDAExecutionProvider"]
    ExecutionProvider --> CoreML["CoreMLExecutionProvider"]
    ExecutionProvider --> DirectML["DirectMLExecutionProvider"]
    ExecutionProvider --> CPU_EP["CPUExecutionProvider"]
    
    GPU --> ModelInference["Model Inference Performance"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:13-17]()

#### Required Fields

| Field | Description | Example | Why It Matters |
|-------|-------------|---------|----------------|
| **OS** | Operating system | Windows 11, Ubuntu 22.04, macOS Sonoma | Affects file paths and execution providers |
| **Version** | OS version number | 22H2, 14.1 | Platform-specific API compatibility |
| **GPU** | Graphics card model and driver version | NVIDIA RTX 3080 (Driver 528.33) | Determines hardware acceleration support |
| **CPU** | Processor model and core count | Intel i7-12700K (12 cores) | Impacts threading and processing speed |

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:13-17]()

### Section 5: Additional Context (Optional)

Any supplementary information that may help diagnose the issue. Defined at [.github/ISSUE_TEMPLATE/bug_report.md:19-20]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:19-20]()

## Confirmation Checklist (Mandatory)

The confirmation checklist at [.github/ISSUE_TEMPLATE/bug_report.md:22-25]() contains three mandatory items that must all be checked before submission.

### Checklist Item 1: Template Followed
`- [ ] I have followed the template`
This confirms that all required sections have been completed with meaningful content [.github/ISSUE_TEMPLATE/bug_report.md:23]().

### Checklist Item 2: Not a Performance Query
`- [ ] This is not a query about how to increase performance`
Performance questions should be asked in discussions, not filed as bugs [.github/ISSUE_TEMPLATE/bug_report.md:24]().

### Checklist Item 3: Duplicate Check
`- [ ] I have checked the issues page, and this is not a duplicate`
Before filing, search existing issues (open and closed) for similar problems [.github/ISSUE_TEMPLATE/bug_report.md:25]().

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:22-25]()

## Developer Triage and Stability Standards

When a bug is reported, developers assess it against the stability standards defined in the project's collaboration guidelines [CONTRIBUTING.md:29-38]().

### Stability Requirements for Fixes
Before a bug fix is merged into `main`, it must undergo testing in the `premain` branch [CONTRIBUTING.md:7-11](). The following stability criteria are used to validate fixes:

| Criterion | Requirement | Source |
|-----------|-------------|--------|
| **Realtime FPS** | No drop in real-time frames per second | [CONTRIBUTING.md:31-32]() |
| **Boot Time** | No negative impact on application startup | [CONTRIBUTING.md:33-34]() |
| **GPU Stability** | No overloading/crashes during 15-minute stress test | [CONTRIBUTING.md:35-36]() |
| **Responsiveness** | Application must remain responsive without lag | [CONTRIBUTING.md:37-38]() |

Sources: [CONTRIBUTING.md:7-38]()

## Bug Report Workflow

```mermaid
graph TD
    User["User Encounters Bug"] --> GatherInfo["Gather Information"]
    
    GatherInfo --> SystemInfo["System Information<br/>OS, GPU, CPU"]
    GatherInfo --> ErrorMsg["Error Messages<br/>Terminal Output"]
    GatherInfo --> Reproduction["Reproduction Steps"]
    
    SystemInfo --> SearchExisting["Search Existing Issues"]
    
    SearchExisting --> FoundDuplicate{"Duplicate<br/>Found?"}
    
    FoundDuplicate -->|Yes| CommentExisting["Comment on<br/>Existing Issue"]
    FoundDuplicate -->|No| CreateIssue["Create New Issue<br/>Using Template"]
    
    CreateIssue --> FillSections["Fill All Sections<br/>.github/ISSUE_TEMPLATE/bug_report.md"]
    
    FillSections --> CheckConfirmation["Check All Confirmation<br/>Boxes"]
    
    CheckConfirmation --> SubmitIssue["Submit Issue"]
    
    SubmitIssue --> Validation["Automatic Validation"]
    
    Validation --> ValidIssue{"Valid?"}
    
    ValidIssue -->|No| AutoClose["Auto-Close<br/>Template Not Followed"]
    ValidIssue -->|Yes| Triage["Developer Triage"]
    
    Triage --> Investigation["Investigation & Fix<br/>(premain branch)"]
    Investigation --> QualityCheck["Stability Checklist<br/>CONTRIBUTING.md"]
    QualityCheck --> Resolution["Merge to main"]
```

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-26](), [CONTRIBUTING.md:1-38]()

## Template Enforcement Mechanism

The bug report template is enforced through GitHub's issue template system. When a user clicks "New Issue," they are presented with the template from [.github/ISSUE_TEMPLATE/bug_report.md]().

**Warning at Top of Template:**
```markdown
***[Remove this]The issue would be closed without notice and be 
considered spam if the template is not followed.***
```

This warning at [.github/ISSUE_TEMPLATE/bug_report.md:1]() is removed by users when they fill out the template, serving as an acknowledgment that they have read the requirements.

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-26]()

## File Path Reference

- **Bug Report Template**: [.github/ISSUE_TEMPLATE/bug_report.md:1-26]()
- **Stability Standards**: [CONTRIBUTING.md:29-38]()
- **Branching Strategy**: [CONTRIBUTING.md:5-15]()

Sources: [.github/ISSUE_TEMPLATE/bug_report.md:1-26](), [CONTRIBUTING.md:1-38]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/gpu_processing.py](modules/gpu_processing.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)

</details>





This section covers the sophisticated algorithms, optimization techniques, and advanced processing methods that enable Deep-Live-Cam's high-quality face swapping capabilities. These topics require deeper technical understanding of computer vision, machine learning inference, and numerical optimization.

**Scope**: This page provides an overview of the advanced techniques used in Deep-Live-Cam. For detailed implementation guides of specific algorithms, see the child pages:
- Face Clustering: See [Face Clustering Algorithm](#6.1)
- Mouth Preservation: See [Mouth Masking and Facial Feature Preservation](#6.2)
- Frame Smoothing: See [Temporal Smoothing and Interpolation](#6.3)
- Performance Tuning: See [Performance Optimization](#6.4)
- AI Model Usage: See [Model Integration Patterns](#6.5)

For architectural overview of the processing pipeline, see [Processing Pipeline Architecture](#4.5). For face detection fundamentals, see [Face Detection and Analysis](#4.6).

## Overview of Advanced Processing Systems

Deep-Live-Cam employs several advanced techniques beyond basic face detection and swapping to achieve high-quality, temporally consistent results. These systems work together in the processing pipeline to handle complex scenarios like multiple faces, natural mouth movements, and smooth video output.

### System Flow and Code Entities

The following diagram illustrates how natural language concepts map to specific code entities and data structures within the processing pipeline.

```mermaid
graph TB
    Input["Input Frame"]
    
    subgraph "Advanced Processing Pipeline"
        FaceDetection["Face Detection<br/>get_many_faces() / _analyse_faces()"]
        
        subgraph "Face Clustering System"
            Clustering["KMeans Clustering<br/>find_cluster_centroids()"]
            Matching["Embedding Matching<br/>find_closest_centroid()"]
            MapStorage["modules.globals.source_target_map"]
        end
        
        subgraph "Face Swapping Core"
            SwapLogic["Face Swap<br/>process_frame()"]
            ModelInference["inswapper_128.onnx<br/>FACE_SWAPPER.get()"]
            Poisson["Poisson Blending<br/>_apply_poisson_blend()"]
        end
        
        subgraph "Quality Enhancement"
            MouthMask["Mouth Preservation<br/>create_lower_mouth_mask()<br/>apply_mouth_area()"]
            FaceEnhance["Face Enhancement<br/>face_enhancer (GFPGAN/GPEN)"]
        end
        
        subgraph "Post-Processing"
            Sharpening["Sharpening<br/>gpu_sharpen()"]
            Interpolation["Temporal Smoothing<br/>PREVIOUS_FRAME_RESULT"]
        end
    end
    
    Output["Output Frame"]
    
    Input --> FaceDetection
    FaceDetection --> Clustering
    Clustering --> MapStorage
    MapStorage --> Matching
    Matching --> SwapLogic
    SwapLogic --> ModelInference
    ModelInference --> Poisson
    Poisson --> MouthMask
    MouthMask --> FaceEnhance
    FaceEnhance --> Sharpening
    Sharpening --> Interpolation
    Interpolation --> Output
```

**Sources**: [modules/processors/frame/face_swapper.py:30-43](), [modules/processors/frame/face_swapper.py:68-122](), [modules/face_analyser.py:107-138](), [modules/face_analyser.py:189-203]()

## Face Clustering and Identification

When processing videos with multiple people or live streams, Deep-Live-Cam must identify unique individuals across frames and maintain consistent face swapping. This is accomplished through unsupervised clustering of face embeddings.

### Algorithm Overview

The system uses KMeans clustering on 512-dimensional face embeddings from InsightFace's recognition model. This allows the system to differentiate between "Target A" and "Target B" even as they move or leave the frame.

| Component | Implementation | Purpose |
|-----------|---------------|---------|
| **Embedding Extraction** | `_analyse_faces()` | Detects all faces and extracts normalized embeddings [modules/face_analyser.py:107-138]() |
| **Cluster Analysis** | `find_cluster_centroids()` | Uses KMeans to identify unique individuals [modules/cluster_analysis.py:7-21]() |
| **Face Matching** | `find_closest_centroid()` | Matches detected faces to cluster centroids using cosine similarity [modules/cluster_analysis.py:24-32]() |
| **Mapping State** | `source_target_map` | Global state tracking source-to-target assignments [modules/globals.py:38-38]() |

For details, see [Face Clustering Algorithm](#6.1).

**Sources**: [modules/cluster_analysis.py:7-32](), [modules/face_analyser.py:11-12](), [modules/face_analyser.py:107-138]()

## Mouth Masking and Feature Preservation

A critical challenge in face swapping is preserving natural mouth movements and speech. The mouth masking system selectively retains the original mouth region while swapping the rest of the face, maintaining lip-sync and natural expressions.

### Advanced Blending Techniques

The system utilizes 106-point facial landmarks to isolate the mouth area. This is conditionally enabled by `modules.globals.mouth_mask`. Furthermore, a specialized Poisson blending technique is used to eliminate "wobble" by deriving the blend mask from the swap's own affine transform rather than jittery landmarks [modules/processors/frame/face_swapper.py:33-44]().

- **Mouth Masking**: Isolates the mouth via `create_lower_mouth_mask` using indices like `65, 66, 62` for lip boundaries [modules/processors/frame/face_swapper.py:623-630]().
- **Poisson Blending**: Uses `cv2.seamlessClone` with an eroded elliptical mask to lock the swap region to the target face [modules/processors/frame/face_swapper.py:68-122]().

For details, see [Mouth Masking and Facial Feature Preservation](#6.2).

**Sources**: [modules/processors/frame/face_swapper.py:33-122](), [modules/processors/frame/face_swapper.py:623-630](), [modules/face_analyser.py:90-101]()

## Temporal Smoothing and Interpolation

Video processing requires temporal consistency to avoid flickering and jitter. Deep-Live-Cam implements frame interpolation and state-based smoothing to produce high-quality video output.

### Frame Consistency State

The `PREVIOUS_FRAME_RESULT` variable in `face_swapper.py` acts as a temporal buffer [modules/processors/frame/face_swapper.py:30-31](). When interpolation is active, the system can reference previous results to stabilize the current frame. Additionally, an `_ELLIPTICAL_MASK_CACHE` is maintained to ensure that the masks used for blending do not change sub-pixel positions between frames, preventing jitter [modules/processors/frame/face_swapper.py:41-43]().

```python
# modules/processors/frame/face_swapper.py:30-30
PREVIOUS_FRAME_RESULT = None # Stores the final processed frame from the previous step
```

For details, see [Temporal Smoothing and Interpolation](#6.3).

**Sources**: [modules/processors/frame/face_swapper.py:30-31](), [modules/processors/frame/face_swapper.py:41-65]()

## Performance Optimization

Deep-Live-Cam includes specialized optimizations for different hardware architectures, most notably Apple Silicon and multi-threaded GPU execution via modules like `gpu_processing.py` [modules/gpu_processing.py:3-17]().

### Hardware-Specific Strategies

The codebase implements several low-level optimizations to reduce latency:
- **Apple Silicon (CoreML)**: The `_optimize_det_model` function replaces standard detection models with CoreML-optimized versions, folding dynamic Shape-Gather chains into constants to eliminate CPU-ANE partition boundaries [modules/face_analyser.py:43-89]().
- **Selective Landmark Detection**: `_needs_landmark()` checks if expensive 106-point landmark detection is actually required by the active processors (like mouth masking or face enhancers), skipping it for basic swaps to save ~1ms per face [modules/face_analyser.py:90-101]().
- **Fast Path Detection**: `detect_one_face_fast` skips recognition and landmark models entirely when they are not needed for the current configuration [modules/face_analyser.py:163-175]().
- **GPU-Accelerated Utilities**: Optional OpenCV CUDA operations can be enabled via `OPENCV_CUDA_PROCESSING=1` for GPU-accelerated gaussian blur, resizing, and sharpening [modules/gpu_processing.py:31-49]().

| Optimization | Target | Code Entity |
|--------------|--------|-------------|
| CoreML Optimization | Mac M-Series | `_optimize_det_model` [modules/face_analyser.py:43-89]() |
| Landmark Skipping | All Platforms | `_needs_landmark` [modules/face_analyser.py:90-101]() |
| Fast Detection | All Platforms | `detect_one_face_fast` [modules/face_analyser.py:163-175]() |
| GPU Image Ops | CUDA Devices | `gpu_gaussian_blur`, `gpu_sharpen` [modules/gpu_processing.py:86-179]() |

For details, see [Performance Optimization](#6.4).

**Sources**: [modules/face_analyser.py:43-101](), [modules/face_analyser.py:163-175](), [modules/gpu_processing.py:3-179]()

## Model Integration Patterns

Deep-Live-Cam uses a modular pattern for integrating ONNX models, ensuring thread-safe access and efficient resource allocation across different execution providers.

### Model Loading Lifecycle

Models like `FACE_SWAPPER` and `FACE_ANALYSER` follow a singleton pattern with double-checked locking and `threading.Lock()` to ensure thread safety during initialization [modules/processors/frame/face_swapper.py:25-26]().

```mermaid
graph LR
    subgraph "Inference Initialization"
        Check["Check Singleton<br/>FACE_ANALYSER is None?"]
        Lock["Acquire FACE_ANALYSER_LOCK"]
        Config["build_provider_config()"]
        Load["insightface.app.FaceAnalysis()"]
        Optimize["_optimize_det_model()"]
    end
    
    Check --> Lock
    Lock --> Config
    Config --> Load
    Load --> Optimize
```

For details, see [Model Integration Patterns](#6.5).

**Sources**: [modules/face_analyser.py:15-40](), [modules/processors/frame/face_swapper.py:25-27]()

---

# Page: Face Clustering Algorithm

# Face Clustering Algorithm

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ruff.yml](.github/workflows/ruff.yml)
- [modules/cluster_analysis.py](modules/cluster_analysis.py)
- [modules/face_analyser.py](modules/face_analyser.py)

</details>



## Purpose and Scope

This document details the face clustering algorithm implemented in `modules/cluster_analysis.py` and utilized within `modules/face_analyser.py`. The system applies KMeans clustering on face embeddings extracted from video frames to automatically group detections belonging to the same unique individual. This supports the video face mapping pipeline where specific source faces must be assigned to persistent target identities across varying frames.

For information on how face mapping integrates with the user interface, see [Face Mapping](#3.6). For details regarding underlying face detection and embedding extraction, see [Face Detection and Analysis](#4.6).

Sources: `[modules/cluster_analysis.py:1-43]()`, `[modules/face_analyser.py:110-140]()`

## Algorithm Overview

The face clustering algorithm resolves the identification of unique individuals across a video sequence. When processing a target with identity mapping enabled, the system collects embeddings for all detected faces and partitions them into distinct clusters representing individual actors or subjects.

The operational workflow consists of three primary stages:
1. **Embedding Extraction**: Traversing video frames to obtain 512-dimensional feature vectors via `insightface` recognition models in `[modules/face_analyser.py:110-140]()`.
2. **Cluster Optimization**: Evaluating potential cluster counts via `find_cluster_centroids()` in `[modules/cluster_analysis.py:6-32]()` using the elbow method.
3. **Centroid Assignment**: Matching individual face embeddings to the optimal cluster centroids using `find_closest_centroid()` in `[modules/cluster_analysis.py:34-43]()`.

Sources: `[modules/face_analyser.py:110-140]`, `[modules/cluster_analysis.py:6-43]()`

## KMeans Clustering Implementation

### Core Clustering Function

The core clustering routine is defined by `find_cluster_centroids()` inside `[modules/cluster_analysis.py:6-32]()`. It accepts embedding arrays and evaluates cluster configurations ranging from $1$ up to `max_k`.

```python
def find_cluster_centroids(embeddings, max_k=10) -> Any:
    n_samples = len(embeddings)
    if n_samples == 0:
        raise ValueError("embeddings must not be empty")
    if max_k < 1:
        raise ValueError("max_k must be at least 1")

    max_k = min(max_k, n_samples)
    if max_k == 1:
        kmeans = KMeans(n_clusters=1, random_state=0)
        kmeans.fit(embeddings)
        return kmeans.cluster_centers_

    inertia = []
    cluster_centroids = []
    K = range(1, max_k+1)

    for k in K:
        kmeans = KMeans(n_clusters=k, random_state=0)
        kmeans.fit(embeddings)
        inertia.append(kmeans.inertia_)
        cluster_centroids.append({"k": k, "centroids": kmeans.cluster_centers_})

    diffs = [inertia[i] - inertia[i+1] for i in range(len(inertia)-1)]
    optimal_centroids = cluster_centroids[diffs.index(max(diffs)) + 1]['centroids']

    return optimal_centroids
```

**Parameters:**
| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `embeddings` | list / np.ndarray | Required | 512-dimensional face recognition vectors |
| `max_k` | int | 10 | Upper limit of clusters to test |

Sources: `[modules/cluster_analysis.py:6-32]()`

### Optimal Cluster Selection Flow

The function uses the elbow heuristic by measuring successive drops in `kmeans.inertia_`.

Title: Clustering Decision Flow
```mermaid
graph TD
    Start["Start find_cluster_centroids()"] --> CheckSamples["Validate n_samples and max_k"]
    CheckSamples --> LoopK["Iterate k from 1 to max_k"]
    LoopK --> FitModel["sklearn.cluster.KMeans(n_clusters=k, random_state=0).fit(embeddings)"]
    FitModel --> StoreInertia["Record kmeans.inertia_ and cluster_centers_"]
    StoreInertia --> MoreK{"k <= max_k?"}
    MoreK -->|Yes| LoopK
    MoreK -->|No| CalcDiffs["Compute inertia differences: diffs[i] = inertia[i] - inertia[i+1]"]
    CalcDiffs --> FindElbow["Identify index = max(diffs) + 1"]
    FindElbow --> ReturnCentroids["Return optimal_centroids"]
```
Sources: `[modules/cluster_analysis.py:6-32]()`

## Integration in Video Processing Pipeline

### Video Analysis Workflow

Video frame analysis utilizes `_analyse_faces()` within `[modules/face_analyser.py:110-140]()` to gather facial metadata, feeding downstream clustering functions in `[modules/cluster_analysis.py:6-43]()`.

Title: Processing Pipeline and Entity Mapping
```mermaid
graph TB
    subgraph "Face Analysis modules/face_analyser.py"
        AnalyseFaces["_analyse_faces(frame: Frame)"]
        GetManyFaces["get_many_faces(frame: Frame)"]
        FaceCommon["insightface.app.common.Face"]
    end

    subgraph "Cluster Analysis modules/cluster_analysis.py"
        FindCentroids["find_cluster_centroids(embeddings, max_k)"]
        FindClosest["find_closest_centroid(centroids, normed_face_embedding)"]
    end

    AnalyseFaces -->|Returns Face objects| GetManyFaces
    GetManyFaces -->|Extracts embeddings| FindCentroids
    FindCentroids -->|Provides cluster centers| FindClosest
```
Sources: `[modules/face_analyser.py:110-140]()`, `[modules/cluster_analysis.py:6-43]()`

## Face-to-Cluster Matching

### Centroid Matching Logic

Once cluster centroids are established, incoming frame face embeddings are mapped to the closest group via `find_closest_centroid()` in `[modules/cluster_analysis.py:34-43]`.

```python
def find_closest_centroid(centroids: list, normed_face_embedding) -> list:
    try:
        centroids = np.array(centroids)
        normed_face_embedding = np.array(normed_face_embedding)
        similarities = np.dot(centroids, normed_face_embedding)
        closest_centroid_index = np.argmax(similarities)
        
        return closest_centroid_index, centroids[closest_centroid_index]
    except ValueError:
        return None
```

Title: Similarity Calculation Logic
```mermaid
graph LR
    Input["find_closest_centroid(centroids, normed_face_embedding)"] --> ConvertArray["Convert inputs to np.array"]
    ConvertArray --> DotProduct["Compute dot product similarities: np.dot(centroids, normed_face_embedding)"]
    DotProduct --> ArgMax["Find index via np.argmax(similarities)"]
    ArgMax --> ReturnTuple["Return (closest_centroid_index, centroid)"]
```
Sources: `[modules/cluster_analysis.py:34-43]()`

## Performance and Optimization

### Hardware Execution and Thread Safety
Face analysis operations instantiate resources safely using `FACE_ANALYSER_LOCK` in `[modules/face_analyser.py:15-43]()`. On Apple Silicon systems, detection models are optimized via `_optimize_det_model()` in `[modules/face_analyser.py:46-91]()` to leverage `CPUAndGPU` execution contexts, decoupling analysis latency from heavier swap pipelines.

### Fast Path Alternatives
When full recognition and landmark models are unnecessary, `detect_one_face_fast()` and `detect_many_faces_fast()` in `[modules/face_analyser.py:166-190]()` bypass recognition steps entirely to optimize processing speeds.

Sources: `[modules/face_analyser.py:15-91]`, `[modules/face_analyser.py:166-190]()`

## Limitations and Constraints

1. **Cluster Count Ceiling**: The default parameter `max_k=10` restricts maximum identified unique clusters per sequence `[modules/cluster_analysis.py:6]()`.
2. **Random State Determinism**: `KMeans` is initialized with `random_state=0` to preserve deterministic behavior across repeated executions `[modules/cluster_analysis.py:15]()`.
3. **Embedding Dependency**: Accuracy relies strictly on the underlying feature space produced by the `buffalo_l` insightface model pack `[modules/face_analyser.py:34-40]()`.

Sources: `[modules/cluster_analysis.py:6-15]`, `[modules/face_analyser.py:34-40]()`

---

# Page: Mouth Masking and Facial Feature Preservation

# Mouth Masking and Facial Feature Preservation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/processors/frame/face_masking.py](modules/processors/frame/face_masking.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)
- [modules/run.py](modules/run.py)

</details>



## Purpose and Scope

This page explains the advanced algorithms used to preserve specific facial features during face swapping. The primary focus is on **mouth masking**, which allows the target person's original mouth movements and expressions to be retained in the swapped result, creating more natural-looking outputs particularly for video content where lip-sync is important.

This page covers the landmark-based masking system, polygon expansion algorithms, blending strategies, and integration with the face swapping pipeline. For general face swapping implementation details, see [Face Swapping Implementation](#4.7). For overall processing pipeline architecture, see [Processing Pipeline Architecture](#4.5).

Sources: [modules/processors/frame/face_swapper.py:1-45](), [modules/processors/frame/face_masking.py:1-577]()

---

## Overview of Facial Feature Preservation System

The system provides selective preservation of facial features through a landmark-based masking approach. The core concept is to extract specific regions from the original (target) frame and blend them back onto the swapped face result, creating a hybrid that combines the source face with preserved target features.

**Supported Features:**
- **Mouth/Lips** - Preserves mouth movements, expressions, and lip-sync.
- **Eyes** - Maintains original eye appearance and expressions.
- **Eyebrows** - Retains natural eyebrow shape and position.

**Key Components:**

| Component | Purpose | Location |
|-----------|---------|----------|
| `create_lower_mouth_mask()` | Generates mouth mask and extracts original mouth cutout | [modules/processors/frame/face_masking.py:75-148]() |
| `create_eyes_mask()` | Creates elliptical masks for both eyes | [modules/processors/frame/face_masking.py:150-227]() |
| `create_face_mask()` | Creates full face boundary mask | [modules/processors/frame/face_masking.py:35-73]() |

Sources: [modules/processors/frame/face_masking.py:1-164]()

---

## Mouth Masking System Architecture

### High-Level Workflow

The `face_swapper.py` module orchestrates the masking process. If mouth or facial feature preservation is configured, the original frame's regions are preserved after the model generates the raw swap.

```mermaid
flowchart TD
    SwapFace["swap_face()"]
    CheckMouthMask{"modules.globals.mouth_mask<br/>enabled?"}
    CreateFaceMask["create_face_mask()"]
    CreateMouthMask["create_lower_mouth_mask()"]
    ApplySwap["Face Swapper Model<br/>inswapper.get()"]
    PoissonBlend{"poisson_blend<br/>enabled?"}
    SeamlessClone["cv2.seamlessClone()"]
    OpacityBlend["gpu_add_weighted()"]
    Return["Return Final Frame"]
    
    SwapFace --> ApplySwap
    ApplySwap --> CheckMouthMask
    CheckMouthMask -->|"Yes"| CreateFaceMask
    CreateFaceMask --> CreateMouthMask
    CheckMouthMask -->|"No"| PoissonBlend
    PoissonBlend -->|"Yes"| SeamlessClone
    PoissonBlend -->|"No"| OpacityBlend
    SeamlessClone --> OpacityBlend
    OpacityBlend --> Return
    
    style CreateMouthMask fill:#f9f9f9
    style ApplySwap fill:#f9f9f9
```

**Diagram: Mouth Masking Integration in Face Swap Pipeline**

Sources: [modules/processors/frame/face_swapper.py:1-145](), [modules/processors/frame/face_masking.py:75-148]()

---

### Landmark-Based Mask Creation

The mouth masking system relies on the 106-landmark facial detection model provided by InsightFace. Specifically, it uses landmarks 52-71 which define the outer mouth contour [modules/processors/frame/face_masking.py:85-86]().

```mermaid
graph TB
    subgraph "Face Landmark System"
        Face["Face Object<br/>face.landmark_2d_106"]
        L0_32["Landmarks 0-32<br/>Face Outline"]
        L33_42["Landmarks 33-42<br/>Right Eye"]
        L43_51["Landmarks 43-51<br/>Right Eyebrow"]
        L52_71["Landmarks 52-71<br/>Outer Mouth<br/>(USED FOR MOUTH MASK)"]
        L87_96["Landmarks 87-96<br/>Left Eye"]
        L97_105["Landmarks 97-105<br/>Left Eyebrow"]
    end
    
    subgraph "Mouth Mask Creation Process"
        Extract["Extract Landmarks 52-71"]
        CalcCenter["Calculate Center<br/>np.mean(landmarks)"]
        Expand["Expand Landmarks<br/>based on mouth_mask_size"]
        ChinBias["Apply Chin Bias<br/>extra downward expansion"]
        CalcBBox["Calculate Bounding Box<br/>with padding"]
        CreateROI["Create Mask ROI"]
        DrawPoly["cv2.fillPoly()"]
        BlurMask["gpu_gaussian_blur()<br/>feather edges"]
        ExtractCutout["Extract mouth_cutout<br/>from original frame"]
    end
    
    Face --> L52_71
    L52_71 --> Extract
    Extract --> CalcCenter
    CalcCenter --> Expand
    Expand --> ChinBias
    ChinBias --> CalcBBox
    CalcBBox --> CreateROI
    CreateROI --> DrawPoly
    DrawPoly --> BlurMask
    BlurMask --> ExtractCutout
    
    style L52_71 fill:#f9f9f9
    style Expand fill:#f9f9f9
    style ChinBias fill:#f9f9f9
```

**Diagram: Landmark Extraction and Mouth Mask Creation**

Sources: [modules/processors/frame/face_masking.py:83-148]()

---

### Polygon Expansion Algorithm

The mouth mask size is controlled by the `modules.globals.mouth_mask_size` parameter (range 0-100). The expansion algorithm uses center-based scaling with special handling for chin coverage.

**Expansion Formula:**

```python
# From modules/processors/frame/face_masking.py:97-106
mouth_mask_size = getattr(modules.globals, "mouth_mask_size", 0.0) 
expansion_factor = 1 + (mouth_mask_size / 100.0) * 2.5
chin_bias = 1 + (mouth_mask_size / 100.0) * 1.5

offsets = lower_lip_landmarks - center
scale_y = np.where(offsets[:, 1] > 0, expansion_factor * chin_bias, expansion_factor)
expanded_landmarks[:, 0] = center[0] + offsets[:, 0] * expansion_factor
expanded_landmarks[:, 1] = center[1] + offsets[:, 1] * scale_y
```

**Parameter Effects:**

| `mouth_mask_size` | Coverage | Use Case |
|-------------------|----------|----------|
| 0 | Tight lip outline only | Minimal preservation |
| 50 | Full mouth area | Standard lip-sync |
| 100 | Mouth to chin | Maximum expression preservation |

Sources: [modules/processors/frame/face_masking.py:97-106]()

---

## Color Correction for Masked Areas

When masked areas are applied back onto the swapped face, color correction ensures lighting and tone consistency.

### LAB Color Space Transfer

The `apply_color_transfer()` function matches the color statistics of the masked cutout to the surrounding face region using LAB color space [modules/processors/frame/face_masking.py:7-33]().

**Algorithm:**

```python
# From modules/processors/frame/face_masking.py:16-29
source_lab = cv2.cvtColor(source_f32, cv2.COLOR_BGR2LAB)
target_lab = cv2.cvtColor(target_f32, cv2.COLOR_BGR2LAB)

source_mean, source_std = cv2.meanStdDev(source_lab)
target_mean, target_std = cv2.meanStdDev(target_lab)

result_lab = (source_lab - source_mean) * (target_std / source_std) + target_mean
```

**Why LAB Color Space?**

LAB separates luminance (L) from color information (A, B), allowing independent correction of brightness and color tone. This produces more natural results than RGB-based correction.

**Key Implementation Details:**

- Uses `float32` throughout for sufficient precision [modules/processors/frame/face_masking.py:13-14]().
- Adds `1e-6` to standard deviation to prevent division by zero [modules/processors/frame/face_masking.py:24]().
- Clips final result to valid [0, 255] range [modules/processors/frame/face_masking.py:33]().

Sources: [modules/processors/frame/face_masking.py:7-33]()

---

## Integration with Face Swapping Pipeline

### Poisson Blending and Masking

The `face_swapper.py` implements a Poisson blending path (`_apply_poisson_blend`) to reduce jitter. This path uses an inverse affine transform to lock the mask to the swapped pixels, avoiding the sub-pixel jitter common in raw landmark detection [modules/processors/frame/face_swapper.py:33-40]().

```mermaid
sequenceDiagram
    participant SF as swap_face()
    participant Model as Face Swapper Model
    participant CMM as create_lower_mouth_mask()
    participant Blend as _apply_poisson_blend()
    
    SF->>Model: inswapper.get()
    Model-->>SF: swapped_frame_raw
    
    alt mouth_mask enabled
        SF->>CMM: create_lower_mouth_mask(target_face, original_frame)
        CMM-->>SF: mask, mouth_cutout, box, polygon
    end
    
    alt poisson_blend enabled
        SF->>Blend: _apply_poisson_blend(swapped_frame, original_frame, ...)
        Blend-->>SF: poisson blended frame
    end
```

**Diagram: Mouth Masking Sequence in Face Swap**

Sources: [modules/processors/frame/face_swapper.py:68-122](), [modules/processors/frame/face_masking.py:75-148]()

---

## Performance Considerations

### Computational Optimization

1. **GPU Acceleration**: All blur and resize operations use GPU-accelerated wrappers `gpu_gaussian_blur` and `gpu_resize` when available [modules/processors/frame/face_masking.py:5]().
2. **Vectorized Operations**: NumPy vectorization for landmark calculations and hull padding [modules/processors/frame/face_masking.py:58-65]().
3. **Mask Caching**: An elliptical mask cache is maintained to avoid redundant creation [modules/processors/frame/face_swapper.py:41-43]().

Sources: [modules/processors/frame/face_masking.py:1-74](), [modules/processors/frame/face_swapper.py:41-65]()

---

## Error Handling and Edge Cases

The masking functions include validation and error handling:

### Input Validation

The system checks if required landmarks exist before proceeding with mask generation [modules/processors/frame/face_masking.py:88-89]().

### Boundary Clamping

All calculated coordinates are clamped to frame boundaries to prevent out-of-bounds access:

```python
# From modules/processors/frame/face_masking.py:117-120
min_x = max(0, min_x - padding)
min_y = max(0, min_y - padding)
max_x = min(frame.shape[1], max_x + padding)
max_y = min(frame.shape[0], max_y + padding)
```

Sources: [modules/processors/frame/face_masking.py:88-120]()

---

# Page: Temporal Smoothing and Interpolation

# Temporal Smoothing and Interpolation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/globals.py](modules/globals.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)

</details>



## Purpose and Scope

This document describes the temporal smoothing and interpolation system in Deep-Live-Cam, which reduces flickering and temporal inconsistencies in processed video output. The system implements frame-to-frame blending to create smoother visual transitions when face swapping is applied to video sequences.

For information about the broader face swapping implementation, see [Face Swapping Implementation](#4.7). For details on sharpness enhancement (which is applied alongside interpolation), see [Face Enhancement System](#4.8).

Sources: [modules/processors/frame/face_swapper.py:25-30](), [modules/globals.py:68-74]()

---

## Conceptual Overview

Temporal interpolation addresses a common artifact in frame-by-frame video processing: visual inconsistencies between consecutive frames. When face swapping is applied independently to each frame, slight variations in face detection, alignment, or model inference can cause the swapped face to "flicker" or "jitter" between frames. Temporal smoothing mitigates this by blending each processed frame with the result from the previous frame.

The interpolation operates as a weighted average between two frames:
- **Previous Frame Result**: The fully processed output from the previous frame (`PREVIOUS_FRAME_RESULT`).
- **Current Frame Result**: The newly processed current frame before interpolation.

The blend weight determines the balance between temporal consistency (smoother output) and responsiveness to changes (preserving motion detail).

Sources: [modules/processors/frame/face_swapper.py:25-30](), [modules/globals.py:71-74]()

---

## Implementation Architecture

### Configuration Parameters

The interpolation system is controlled by two global configuration parameters defined in `modules.globals`:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `enable_interpolation` | `bool` | `True` | Master toggle for temporal smoothing feature |
| `interpolation_weight` | `float` | `0` | Blend weight for current frame (range: 0.0-1.0) |

The `interpolation_weight` parameter controls the interpolation behavior:
- **0.0**: Maximum smoothing - output is entirely based on previous frame (no new information).
- **0.5**: Balanced blend - equal contribution from previous and current frames.
- **1.0**: No interpolation - output is entirely the current frame (interpolation disabled).

Sources: [modules/globals.py:71-74]()

### State Management

The interpolation system maintains a single global state variable in `modules/processors/frame/face_swapper.py`:

```python
PREVIOUS_FRAME_RESULT = None  # Stores the final processed frame from the previous step
```

This variable stores the complete processed frame (including all post-processing effects) from the previous invocation. It is used as the reference for blending with the current frame.

Sources: [modules/processors/frame/face_swapper.py:29-30]()

#### State Lifecycle (Code Entity Mapping)

Title: "State Lifecycle of PREVIOUS_FRAME_RESULT"

```mermaid
stateDiagram-v2
    [*] --> Uninitialized: "ModuleLoad"
    Uninitialized --> ResetState: "modules.processors.frame.face_swapper.process_image() or process_video()"
    ResetState --> FirstFrame: "First frame processed"
    FirstFrame --> InterpolatingState: "Subsequent frames with valid PREVIOUS_FRAME_RESULT"
    InterpolatingState --> InterpolatingState: "Continue processing frames via cv2.addWeighted"
    InterpolatingState --> ResetState: "Shape mismatch / New video / enable_interpolation=False"
    ResetState --> FirstFrame: "Resume processing"
    FirstFrame --> [*]: "Processing complete"
    InterpolatingState --> [*]: "Processing complete"
    
    note right of Uninitialized
        "PREVIOUS_FRAME_RESULT = None"
    end note
    
    note right of ResetState
        "PREVIOUS_FRAME_RESULT = None"
        "Called at start of image/video processing"
    end note
    
    note right of FirstFrame
        "PREVIOUS_FRAME_RESULT = current_processed_frame.copy()"
        "No interpolation applied (no previous frame exists)"
    end note
    
    note right of InterpolatingState
        "PREVIOUS_FRAME_RESULT = interpolated_result.copy()"
        "Updated with each processed frame"
    end note
```

Sources: [modules/processors/frame/face_swapper.py:29-30](), [modules/processors/frame/face_swapper.py:543-544](), [modules/processors/frame/face_swapper.py:604-605]()

---

## Post-Processing Pipeline Integration

### Pipeline Flow

Temporal interpolation is applied within the post-processing stage of frame execution. This handles both sharpening and interpolation sequentially.

Title: "Post-Processing Pipeline Flow with Code Entities"

```mermaid
graph TD
    A["modules.processors.frame.face_swapper.process_frame() or process_frame_v2()"] --> B["Face swapping completed"]
    B --> C["apply_post_processing()"]
    
    C --> D{"modules.globals.sharpness > 0.0?"}
    D -->|Yes| E["Apply sharpening to face regions"]
    D -->|No| F["processed_frame = current_frame"]
    E --> F
    
    F --> G{"modules.globals.enable_interpolation = True AND 0 < interpolation_weight < 1?"}
    
    G -->|No| H["final_frame = processed_frame\nUpdate PREVIOUS_FRAME_RESULT"]
    
    G -->|Yes| I{"PREVIOUS_FRAME_RESULT exists AND shapes match?"}
    
    I -->|No| J["First frame or shape change\nfinal_frame = processed_frame\nInitialize PREVIOUS_FRAME_RESULT"]
    
    I -->|Yes| K["Apply temporal interpolation\ncv2.addWeighted() / gpu_add_weighted()"]
    
    K --> L["final_frame = interpolated result\nUpdate PREVIOUS_FRAME_RESULT"]
    
    H --> M["Return final_frame"]
    J --> M
    L --> M
```

Sources: [modules/processors/frame/face_swapper.py:181-268](), [modules/globals.py:61-74]()

### Function Integration Points

The post-processing integration is invoked from two primary locations:

1. **`process_frame()`** - Simple processing mode.
   - Called after face swapping when `map_faces` is `False`. [modules/processors/frame/face_swapper.py:271-307]()

2. **`process_frame_v2()`** - Complex mapping mode.
   - Called after all face swaps are applied when `map_faces` is `True` or for live streams. [modules/processors/frame/face_swapper.py:310-432]()

**Opacity Bypass**: Both functions skip post-processing and reset the interpolation state if `opacity == 0`. [modules/processors/frame/face_swapper.py:276-281](), [modules/processors/frame/face_swapper.py:312-317]()

Sources: [modules/processors/frame/face_swapper.py:271-432]()

---

## Interpolation Algorithm

### Mathematical Formula

The interpolation uses OpenCV's `cv2.addWeighted` function (or its GPU-accelerated equivalent `gpu_add_weighted`) to perform a weighted linear blend:

```
final_frame = PREVIOUS_FRAME_RESULT × (1 - w) + processed_frame × w
```

Where:
- `w` = `interpolation_weight` (from `modules.globals`).
- `PREVIOUS_FRAME_RESULT` = output from previous frame.
- `processed_frame` = current frame after face swapping and sharpening.

Sources: [modules/processors/frame/face_swapper.py:239-246](), [modules/gpu_processing.py:118-140](), [modules/globals.py:71-74]()

### Detailed Execution Flow

Title: "Detailed Execution Flow of Interpolation"

```mermaid
graph TD
    A["Enter apply_post_processing()"] --> B["current_frame after swapping"]
    B --> C["Apply sharpening if enabled"]
    C --> D["processed_frame"]
    
    D --> E{"modules.globals.enable_interpolation and weight valid?"}
    E -->|No| F["final_frame = processed_frame\nPREVIOUS_FRAME_RESULT = processed_frame.copy()"]
    
    E -->|Yes| G{"PREVIOUS_FRAME_RESULT != None?"}
    G -->|No| H["First frame\nfinal_frame = processed_frame\nPREVIOUS_FRAME_RESULT = processed_frame.copy()"]
    
    G -->|Yes| I["Validate shapes and dtypes"]
    I --> J{"Shapes match?"}
    J -->|No| K["Shape changed\nReset interpolation\nPREVIOUS_FRAME_RESULT = processed_frame.copy()"]
    
    J -->|Yes| L["Calculate weighted blend\ncv2.addWeighted()"]
    L --> M["Ensure uint8 output via np.clip()"]
    M --> N["final_frame = interpolated result\nPREVIOUS_FRAME_RESULT = final_frame.copy()"]
    
    F --> O["Return final_frame"]
    H --> O
    K --> O
    N --> O
```

Sources: [modules/processors/frame/face_swapper.py:230-267]()

---

## Technical Considerations

### Frame Validation

The system performs validation checks to ensure correctness:

| Validation | Purpose | Action on Failure |
|------------|---------|-------------------|
| `PREVIOUS_FRAME_RESULT is not None` | Ensure previous frame exists | Skip interpolation, initialize state |
| `PREVIOUS_FRAME_RESULT.shape == processed_frame.shape` | Ensure dimensions match | Reset state, use current frame |
| `PREVIOUS_FRAME_RESULT.dtype == processed_frame.dtype` | Ensure data types match | Reset state, use current frame |

Sources: [modules/processors/frame/face_swapper.py:237-238](), [modules/processors/frame/face_swapper.py:256-258]()

### State Reset Conditions

The `PREVIOUS_FRAME_RESULT` state is reset to `None` in these scenarios:

1. **Start of Image Processing**: In `process_image()`. [modules/processors/frame/face_swapper.py:543-544]()
2. **Start of Video Processing**: In `process_video()`. [modules/processors/frame/face_swapper.py:604-605]()
3. **Opacity Set to Zero**: In `process_frame()` and `process_frame_v2()`. [modules/processors/frame/face_swapper.py:279-280](), [modules/processors/frame/face_swapper.py:315-316]()

Sources: [modules/processors/frame/face_swapper.py:279-280](), [modules/processors/frame/face_swapper.py:315-316](), [modules/processors/frame/face_swapper.py:543-544](), [modules/processors/frame/face_swapper.py:604-605]()

---

## Relationship to Other Systems

Title: "Subsystem Relationships and Configuration Flow"

```mermaid
graph TB
    subgraph "Global Configuration modules/globals.py"
        A["enable_interpolation"]
        B["interpolation_weight"]
        C["sharpness"]
        D["opacity"]
    end
    
    subgraph "Face Swapper Module face_swapper.py"
        E["PREVIOUS_FRAME_RESULT"]
        F["process_frame()"]
        G["process_frame_v2()"]
        I["apply_post_processing()"]
    end
    
    subgraph "Processing Pipeline"
        J["Frame Input"]
        L["Face Swapping Loop"]
        M["Sharpening"]
        N["Interpolation"]
        O["Frame Output"]
    end
    
    A --> I
    B --> I
    C --> I
    D --> F
    D --> G
    
    F --> I
    G --> I
    I --> E
    E --> I
    
    J --> L
    L --> M
    M --> N
    N --> O
    
    I -.implements.-> M
    I -.implements.-> N
```

Sources: [modules/processors/frame/face_swapper.py:181-268](), [modules/globals.py:58-74]()

---

# Page: Performance Optimization

# Performance Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmark_pipeline.py](benchmark_pipeline.py)
- [modules/gpu_processing.py](modules/gpu_processing.py)
- [modules/processors/frame/core.py](modules/processors/frame/core.py)

</details>



## Purpose and Scope

This document covers the resource management and optimization strategies implemented in Deep-Live-Cam to ensure efficient utilization of system resources including memory (RAM and GPU VRAM), CPU threads, and GPU compute resources. The system employs sophisticated techniques for hardware detection, resource limiting, thread pool optimization, and graceful degradation when resources are constrained.

Deep-Live-Cam is specifically optimized for high-performance live mode and batch processing, featuring platform-specific enhancements for NVIDIA GPUs (CUDA), Apple Silicon (CoreML), and other hardware via ONNX Runtime.

---

## Memory Management Architecture

Deep-Live-Cam implements platform-specific memory limiting to prevent system instability when processing large videos or high-resolution images.

### RAM Limiting Strategy

The system provides configurable RAM limits through the `--max-memory` parameter, with platform-specific defaults and enforcement mechanisms.

```mermaid
graph TD
    subgraph "Memory Limit Configuration"
        Args["--max-memory<br/>Command Line Argument"]
        Suggest["suggest_max_memory()"]
        Args --> GlobalsMaxMem["modules.globals.max_memory"]
        Suggest --> GlobalsMaxMem
    end
    
    subgraph "Platform Detection"
        GlobalsMaxMem --> LimitResources["limit_resources()"]
        LimitResources --> PlatformCheck{"platform.system()"}
        PlatformCheck -->|Darwin| MacOS["macOS Implementation"]
        PlatformCheck -->|Windows| Windows["Windows Implementation"]
        PlatformCheck -->|Linux| Linux["Linux Implementation"]
    end
    
    subgraph "Memory Limit Enforcement"
        MacOS --> MacCalc["memory = max_memory * 1024^6"]
        Windows --> WinCalc["memory = max_memory * 1024^3"]
        Linux --> LinuxCalc["memory = max_memory * 1024^3"]
        
        WinCalc --> WinAPI["ctypes.windll.kernel32<br/>SetProcessWorkingSetSize()"]
        LinuxCalc --> UnixAPI["resource.setrlimit()<br/>RLIMIT_DATA"]
    end
    
    subgraph "TensorFlow GPU Configuration"
        LimitResources --> TFConfig["tensorflow.config.experimental<br/>list_physical_devices('GPU')"]
        TFConfig --> MemGrowth["set_memory_growth(gpu, True)"]
    end
```

**Memory Limiting Flow: Configuration to platform-specific enforcement mechanisms**

Sources: [modules/core.py:59-60](), [modules/core.py:139-156]()

The `limit_resources()` function in `modules/core.py` implements three distinct strategies:

| Platform | Memory Calculation | API Used | Purpose |
|----------|-------------------|----------|---------|
| **macOS** | `max_memory * 1024^6` | N/A (advisory) | Different unit scaling for Darwin |
| **Windows** | `max_memory * 1024^3` | `kernel32.SetProcessWorkingSetSize()` | Hard process memory limit |
| **Linux** | `max_memory * 1024^3` | `resource.setrlimit(RLIMIT_DATA)` | Data segment size limit |

### TensorFlow GPU Memory Growth

To prevent TensorFlow from allocating all available GPU memory upfront, the system enables memory growth for all detected GPUs:

```python
gpus = tensorflow.config.experimental.list_physical_devices('GPU')
for gpu in gpus:
    tensorflow.config.experimental.set_memory_growth(gpu, True)
```

This configuration ensures TensorFlow only allocates GPU memory as needed, allowing ONNX Runtime and PyTorch to share GPU resources effectively.

Sources: [modules/core.py:139-156]()

---

## Thread Pool and Synchronization

### Execution Thread Configuration

The system uses configurable thread pools for parallel frame processing, with intelligent defaults based on the execution provider. The `suggest_execution_threads()` function returns provider-specific thread counts [modules/core.py:131-136]():

- **DirectML**: 1 thread (DirectML manages its own threading)
- **ROCM**: 1 thread (ROCMExecutionProvider is single-threaded)
- **Default**: 8 threads (optimal for CUDA, CPU, CoreML)

Sources: [modules/core.py:131-136]()

### OpenMP Thread Limiting

For GPU-accelerated execution, the system limits OpenMP threads to prevent CPU over-subscription. This optimization improves performance by preventing CPU thread competition with GPU operations.

Sources: [modules/core.py:1-5]()

---

## GPU Acceleration Strategies

### OpenCV CUDA Integration

The `modules.gpu_processing` module provides drop-in replacements for standard OpenCV functions like `gpu_gaussian_blur`, `gpu_resize`, and `gpu_add_weighted` [modules/gpu_processing.py:12-17]().

These functions utilize `cv2.cuda.GpuMat` to perform image processing on the GPU. However, this is disabled by default (`OPENCV_CUDA_PROCESSING=0`) because the overhead of uploading and downloading small frames (e.g., webcam resolution) often exceeds the compute savings [modules/gpu_processing.py:31-34]().

```mermaid
graph LR
    subgraph "modules.gpu_processing"
        Input["np.ndarray (CPU)"]
        Check{"CUDA_AVAILABLE?"}
        
        Check -->|Yes| Upload["cv2.cuda.GpuMat.upload(Input)"]
        Upload --> Proc["cv2.cuda.Operation"]
        Proc --> Download["Result = gpu_dst.download()"]
        
        Check -->|No| CPU["cv2.Operation (CPU)"]
    end
```

**GPU Processing: Conditional upload/download logic based on `CUDA_AVAILABLE` flag**

Sources: [modules/gpu_processing.py:29-47](), [modules/gpu_processing.py:97-111]()

---

## Face Swapping Pipeline Optimization

### Fast Paste-Back

The system uses a highly optimized "paste-back" mechanism. Instead of eroding and blurring the warped mask in output coordinates, it utilizes `_fast_paste_back` which is designed for minimal overhead during the blending stage [benchmark_pipeline.py:17]().

| Optimization | Logic | Benefit |
|--------------|-------|---------|
| **In-place Writing** | `_fast_paste_back` writes directly to target frame | Eliminates unnecessary frame copies [benchmark_pipeline.py:139-146]() |
| **Zero-copy Display** | `small[:, :, ::-1]` for BGR→RGB | Avoids memory allocation for color conversion [benchmark_pipeline.py:149-152]() |

Sources: [benchmark_pipeline.py:17](), [benchmark_pipeline.py:136-152]()

### Benchmarking and Bottleneck Analysis

The `benchmark_pipeline.py` utility allows developers to measure the latency of every stage in the 1080p pipeline, from camera acquisition to ONNX inference and post-processing [benchmark_pipeline.py:1-5]().

```mermaid
sequenceDiagram
    participant Cam as capture_thread
    participant Pipe as benchmark_pipeline
    participant ONNX as swap_model
    
    Cam->>Pipe: capture_queue.get()
    Note over Pipe: Start Timer (t0)
    Pipe->>ONNX: swap_model.get(frame, face)
    ONNX-->>Pipe: bgr_fake, M
    Note over Pipe: Record t_onnx
    Pipe->>Pipe: _fast_paste_back(frame, bgr_fake, aimg_dummy, M)
    Note over Pipe: Record t_paste
```

**Pipeline Profiling: Association of code entities to timing stages in `benchmark_pipeline.py`**

Sources: [benchmark_pipeline.py:75-93](), [benchmark_pipeline.py:121-154]()

---

## Resource Lifecycle Management

### GPU Memory Cleanup

The `release_resources()` function is called after processing stages to release cached VRAM back to the OS, which is critical for preventing fragmentation in long-running batch jobs.

```python
def release_resources() -> None:
    if HAS_TORCH and 'CUDAExecutionProvider' in modules.globals.execution_providers:
        torch.cuda.empty_cache()
```

Sources: [modules/core.py:15-18](), [modules/core.py:158-160]()

Sources:
- [modules/core.py:4-5]()
- [modules/core.py:15-18]()
- [modules/core.py:59-60]()
- [modules/core.py:131-136]()
- [modules/core.py:139-156]()
- [modules/core.py:158-160]()
- [modules/gpu_processing.py:12-17]()
- [modules/gpu_processing.py:29-47]()
- [modules/gpu_processing.py:97-111]()
- [benchmark_pipeline.py:1-5]()
- [benchmark_pipeline.py:17]()
- [benchmark_pipeline.py:75-93]()
- [benchmark_pipeline.py:121-154]()
- [benchmark_pipeline.py:136-152]()

---

# Page: Model Integration Patterns

# Model Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [modules/model_downloader.py](modules/model_downloader.py)
- [modules/onnx_optimize.py](modules/onnx_optimize.py)
- [modules/processors/frame/_onnx_enhancer.py](modules/processors/frame/_onnx_enhancer.py)

</details>



## Purpose and Scope

This page documents the best practices and implementation details for integrating AI models into Deep-Live-Cam. It focuses on the standardized patterns for ONNX Runtime (ORT) integration, specialized optimizations for Apple Silicon, and the shared utilities used by enhancement models like GPEN and GFPGAN.

For details on the broader processing pipeline, see [4.5 Processing Pipeline Architecture](). For specific hardware setup, see [2.2 GPU Acceleration Setup]().

---

## Technical Architecture Overview

Deep-Live-Cam primarily utilizes **ONNX Runtime (ORT)** for model inference due to its broad support for hardware execution providers (EPs). The integration architecture is designed to handle multi-threaded frame processing while avoiding VRAM exhaustion.

### Model Integration Flow

The following diagram illustrates how frame processing functions interact with the ONNX integration layer and optimization passes using precise code identifiers.

```mermaid
graph TD
    subgraph "FrameProcessorSpace"
        FP_MOD["modules.processors.frame.face_enhancer"]
        GET_ENH["get_face_enhancer"]
        PROC_F["process_frame"]
    end

    subgraph "ONNXIntegrationLayer"
        ONNX_UTIL["modules.processors.frame._onnx_enhancer"]
        CREATE_SESS["create_onnx_session"]
        RUN_INF["run_inference"]
        OPT_CML["modules.onnx_optimize.optimize_for_coreml"]
    end

    subgraph "HardwareInterface"
        ORT_SESS["onnxruntime.InferenceSession"]
        IO_BIND["io_binding"]
        CML_EP["CoreMLExecutionProvider"]
    end

    FP_MOD -->|Calls| GET_ENH
    GET_ENH -->|Calls| CREATE_SESS
    CREATE_SESS -->|If Apple Silicon| OPT_CML
    PROC_F -->|Calls| RUN_INF
    RUN_INF -->|Uses| IO_BIND
    CREATE_SESS -->|Returns| ORT_SESS
```
**Sources:** [modules/processors/frame/face_enhancer.py:67-118](), [modules/processors/frame/_onnx_enhancer.py:97-126](), [modules/processors/frame/_onnx_enhancer.py:62-94]()

---

## ONNX Session Management

### Optimized Session Creation
The application uses `create_onnx_session()` to instantiate models with specific optimizations based on the host platform [modules/processors/frame/_onnx_enhancer.py:97-126]().

1.  **Graph Optimization**: All sessions are created with `ORT_ENABLE_ALL` to allow ONNX Runtime to perform high-level optimizations such as node fusion [modules/processors/frame/_onnx_enhancer.py:119-122]().
2.  **Warmup**: After session creation, `warmup_session()` executes a dummy inference pass to trigger JIT compilation and provider-specific caching [modules/processors/frame/_onnx_enhancer.py:129-142]().
3.  **Provider Configuration**: The `build_provider_config()` function wraps raw provider strings into optimized configurations, setting `MLProgram` and `AllowLowPrecisionAccumulationOnGPU` for CoreML [modules/processors/frame/_onnx_enhancer.py:25-59]().

### Thread Safety and Concurrency
To prevent VRAM exhaustion during parallel processing of multi-face frames, the integration layer uses a `THREAD_SEMAPHORE` instance initialized based on available CPU count up to a maximum cap of 8 [modules/processors/frame/_onnx_enhancer.py:21-22]().

**Sources:** [modules/processors/frame/_onnx_enhancer.py:21-59](), [modules/processors/frame/_onnx_enhancer.py:97-142]()

---

## Inference Optimization Patterns

### CUDA IO Binding
To minimize the overhead of host-to-device memory copies, the system implements **IO Binding** for CUDA sessions.

```mermaid
graph LR
    subgraph "StandardExecutionPath"
        CPU_IN["InputNumPy"] -->|Copy| GPU_IN_S["GPUVRAM"]
        GPU_IN_S -->|Inference| GPU_OUT_S["GPUVRAM"]
        GPU_OUT_S -->|Copy| CPU_OUT["OutputNumPy"]
    end

    subgraph "IOBindingPath"
        NP_IN["InputNumPy"] -->|DirectBind| ORT_VAL["OrtValueCuda"]
        ORT_VAL -->|In-place| ORT_SESS["run_with_iobinding"]
        ORT_SESS -->|Direct| NP_OUT["OutputNumPy"]
    end
```
**Sources:** [modules/processors/frame/_onnx_enhancer.py:62-94]()

In the `run_inference()` function, if `CUDAExecutionProvider` is active, the system binds input and output buffers directly into GPU memory via `session.run_with_iobinding()` [modules/processors/frame/_onnx_enhancer.py:72-88]().

### Apple Silicon (CoreML) Optimizations
For macOS users on ARM64 (`IS_APPLE_SILICON`), `modules/onnx_optimize.py` performs a series of model rewrites to maximize Neural Engine (ANE) utilization [modules/onnx_optimize.py:1-40]().

| Optimization Pass | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| **Shape/Gather Folding** | Eliminates CPU fallbacks for dynamic shapes | Replaces dynamic `Shape` → `Gather` chains with constant initializers using `onnx.shape_inference` [modules/onnx_optimize.py:101-157]() |
| **Pad Decomposition** | Supports `Pad(reflect)` on ANE | Rewrites reflection padding into explicit `Slice` and `Concat` operations [modules/onnx_optimize.py:12-16]() |
| **Split Decomposition** | Supports `Split` ops | Converts channel-wise `Split` operations into multiple `Slice` nodes [modules/onnx_optimize.py:18-20]() |
| **Scalar Gather Widening** | Prevents ANE rejection of rank-0 indices | Widens scalar indices to `[1]` and adds a `Squeeze` node on the output [modules/onnx_optimize.py:22-26]() |

These optimized models are cached on disk with a `_coreml` suffix [modules/onnx_optimize.py:40-61]().

**Sources:** [modules/onnx_optimize.py:1-94](), [modules/processors/frame/_onnx_enhancer.py:104-116]()

---

## Face Enhancement Integration

Enhancement models like GPEN and GFPGAN follow structured pre-processing and post-processing pipelines.

### Pre/Post-Processing Pipeline
Enhancement inputs are converted to `[1, 3, H, W]` float32 tensors in RGB format, normalized to `[-1, 1]` [modules/processors/frame/_onnx_enhancer.py:144-153]().

1.  **Affine Alignment**: `_get_face_affine()` computes forward and inverse transformation matrices using facial landmark templates [modules/processors/frame/_onnx_enhancer.py:165-176]().
2.  **Preprocessing**: `preprocess_face()` resizes, converts color space from BGR to RGB, normalizes values, and adds the batch dimension [modules/processors/frame/_onnx_enhancer.py:144-153]().
3.  **Postprocessing**: `postprocess_face()` maps network outputs back to `uint8` BGR image arrays [modules/processors/frame/_onnx_enhancer.py:156-162]().

**Sources:** [modules/processors/frame/_onnx_enhancer.py:144-184]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/instructions.txt](models/instructions.txt)
- [modules/face_analyser.py](modules/face_analyser.py)
- [modules/globals.py](modules/globals.py)
- [modules/processors/frame/face_swapper.py](modules/processors/frame/face_swapper.py)

</details>



This glossary provides definitions for codebase-specific terminology, AI/ML concepts, and system identifiers used within the Deep-Live-Cam project. It is intended to assist onboarding engineers in navigating the architectural abstractions and implementation details.

## Core System Terms

### Frame Processor
A modular component responsible for a specific transformation on a video frame or image. The system supports a pipeline of processors defined in `modules.globals.frame_processors` [modules/globals.py:27-27]().
*   **Implementation**: Each processor must implement a standard interface including `pre_check()`, `pre_start()`, and `process_frame()`.
*   **Key Processors**:
    *   `face_swapper`: Replaces target faces with a source face using the `inswapper_128` model [modules/processors/frame/face_swapper.py:25-27]().
    *   `face_enhancer`: Improves facial resolution and clarity using enhancement models.

### Face Mapping
The logic used to determine which source face should be applied to which detected face in a target image/video.
*   **source_target_map**: A detailed list of dictionaries storing the relationship between specific source faces and target face clusters [modules/globals.py:18-18]().
*   **simple_map**: A simplified map (embeddings/faces) used for real-time (Live Mode) lookups [modules/globals.py:19-19]().
*   **many_faces**: A global toggle that, when enabled, processes all detected faces using the default source face [modules/globals.py:31-31]().

### Execution Provider
An abstraction layer provided by ONNX Runtime that allows models to run on different hardware backends (e.g., CUDA, CoreML, DirectML, OpenVINO) [modules/globals.py:50-50](). The system dynamically builds provider configurations based on available hardware [modules/face_analyser.py:29-35]().

Sources: [modules/globals.py:18-50](), [modules/processors/frame/face_swapper.py:25-27](), [modules/face_analyser.py:29-35]()

## AI/ML Terminology

### Embedding (`normed_embedding`)
A high-dimensional vector representation of a face generated by the recognition model. Deep-Live-Cam uses these to perform face clustering and identification via `find_closest_centroid` [modules/face_analyser.py:11-11]().

### Affine Transformation
A geometric transformation used to align detected faces to a standard template before processing and to "paste back" the result into the original frame using an inverse matrix [modules/processors/frame/face_swapper.py:83-87]().

### Landmarks (106-point)
Specific facial coordinates detected by the `landmark_2d_106` model. These are required for features like mouth masking and face enhancement [modules/face_analyser.py:93-103](). To optimize performance, landmarks are skipped in "fast" detection paths unless explicitly required [modules/face_analyser.py:166-179]().

Sources: [modules/face_analyser.py:11-163](), [modules/processors/frame/face_swapper.py:83-87]()

## System Architecture Diagrams

### Entity Mapping: Natural Language to Code
This diagram bridges the gap between conceptual features and their representation in the Python codebase.

**System Concept to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        ["Face Swapping Feature"]
        ["Hardware Acceleration"]
        ["Face Identification"]
        ["CoreML Optimization"]
    end

    subgraph "Code Entity Space"
        ["modules/processors/frame/face_swapper.py"]
        ["modules.globals.execution_providers"]
        ["modules.face_analyser.get_one_face"]
        ["modules.face_analyser._optimize_det_model"]
    end

    ["Face Swapping Feature"] --- ["modules/processors/frame/face_swapper.py"]
    ["Hardware Acceleration"] --- ["modules.globals.execution_providers"]
    ["Face Identification"] --- ["modules.face_analyser.get_one_face"]
    ["CoreML Optimization"] --- ["modules.face_analyser._optimize_det_model"]
```
Sources: [modules/processors/frame/face_swapper.py:27-27](), [modules/globals.py:50-50](), [modules/face_analyser.py:143-143](), [modules/face_analyser.py:46-46]()

### Processing Pipeline Data Flow
This diagram illustrates the frame lifecycle through the analysis and transformation stages.

**Frame Processing Pipeline**
```mermaid
graph LR
    subgraph "Analysis Phase"
        ["get_many_faces"] --> ["_analyse_faces"]
        ["_analyse_faces"] --> ["det_model.detect"]
    end

    subgraph "Transformation Phase"
        ["det_model.detect"] --> ["face_swapper.process_frame"]
        ["face_swapper.process_frame"] --> ["_apply_poisson_blend"]
    end

    subgraph "Optimization Layer"
        ["_apply_poisson_blend"] --> ["gpu_gaussian_blur"]
    end
```
Sources: [modules/face_analyser.py:110-140](), [modules/processors/frame/face_swapper.py:68-70](), [modules/processors/frame/face_swapper.py:63-63]()

## Key File Pointers

| File Path | Purpose |
| :--- | :--- |
| `modules/globals.py` | Central state management and configuration flags [modules/globals.py:1-76](). |
| `modules/face_analyser.py` | Thread-safe initialization of InsightFace models and face detection logic [modules/face_analyser.py:21-43](). |
| `modules/processors/frame/face_swapper.py` | Implementation of the face swap logic including Poisson blending [modules/processors/frame/face_swapper.py:68-77](). |
| `models/instructions.txt` | Instructions and download links for required ONNX models [models/instructions.txt:1-4](). |

Sources: [modules/globals.py:1-76](), [modules/face_analyser.py:21-43](), [modules/processors/frame/face_swapper.py:68-77](), [models/instructions.txt:1-4]()

## Technical Jargon

*   **ANE (Apple Neural Engine)**: Specialized hardware on Apple Silicon. The codebase uses `_optimize_det_model` to ensure models are optimized for execution [modules/face_analyser.py:46-52]().
*   **Poisson Blending**: A technique used to reduce "wobble" by deriving the blend mask from the swap's own affine transform rather than jittery landmarks [modules/processors/frame/face_swapper.py:33-40]().
*   **DML Lock**: A threading lock (`dml_lock`) used specifically for `DmlExecutionProvider` to prevent race conditions during face analysis on DirectML backends [modules/globals.py:79-79](), [modules/face_analyser.py:145-146]().
*   **Temporal Smoothing (Interpolation)**: A method to reduce flickering by blending the current frame with `PREVIOUS_FRAME_RESULT` [modules/processors/frame/face_swapper.py:30-30](), controlled by `interpolation_weight` [modules/globals.py:73-73]().
*   **Mouth Masking**: Isolating the mouth region using landmarks to retain original mouth movements [modules/globals.py:64-69]().

Sources: [modules/face_analyser.py:46-52](), [modules/processors/frame/face_swapper.py:30-40](), [modules/globals.py:64-79](), [modules/face_analyser.py:145-146]()