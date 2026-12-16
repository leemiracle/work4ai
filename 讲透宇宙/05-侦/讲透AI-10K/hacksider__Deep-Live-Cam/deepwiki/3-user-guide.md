<!-- source: DeepWiki mcp.deepwiki.com · repo hacksider/Deep-Live-Cam · page 3 User Guide · fetched 2026-11-19 -->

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

