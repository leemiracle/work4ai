<!-- source: DeepWiki mcp.deepwiki.com · repo hacksider/Deep-Live-Cam · page 1 Overview · fetched 2026-11-19 -->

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

