# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb](Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb)
- [Building MobileViT from Scratch in Keras 3/README.md](Building MobileViT from Scratch in Keras 3/README.md)
- [Install-OpenCV-5-on-Linux/README.md](Install-OpenCV-5-on-Linux/README.md)
- [Install-OpenCV-5-on-Linux/configure-opencv5.sh](Install-OpenCV-5-on-Linux/configure-opencv5.sh)
- [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt](Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt)
- [Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp](Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp)
- [Install-OpenCV-5-on-Linux/verify-opencv5.sh](Install-OpenCV-5-on-Linux/verify-opencv5.sh)
- [Install-OpenCV-5-on-Linux/verify_python.py](Install-OpenCV-5-on-Linux/verify_python.py)
- [Install-OpenCV-Windows-exe/README.md](Install-OpenCV-Windows-exe/README.md)
- [InstallScripts/README.md](InstallScripts/README.md)
- [README.md](README.md)
- [tracking/CMakeLists.txt](tracking/CMakeLists.txt)
- [tracking/README.md](tracking/README.md)
- [tracking/download_models.py](tracking/download_models.py)
- [tracking/models/.gitignore](tracking/models/.gitignore)
- [tracking/models/README.md](tracking/models/README.md)
- [tracking/render_tracker_comparison.py](tracking/render_tracker_comparison.py)
- [tracking/tests/test_download_models.py](tracking/tests/test_download_models.py)
- [tracking/tests/test_render_tracker_comparison.py](tracking/tests/test_render_tracker_comparison.py)
- [tracking/tests/test_tracker.py](tracking/tests/test_tracker.py)
- [tracking/tracker.cpp](tracking/tracker.cpp)
- [tracking/tracker.py](tracking/tracker.py)

</details>



This document provides an introduction to the **LearnOpenCV** repository, a comprehensive collection of production-ready code examples, implementations, and tutorials for Computer Vision, Deep Learning, and AI research. The repository directly supports articles published on the [LearnOpenCV.com](https://www.LearnOpenCV.com) blog, offering practical implementations of advanced computer vision concepts.

Sources: [README.md:1-4](), [README.md:13-17]()

## Purpose and Scope

The LearnOpenCV repository is maintained by [BigVision.AI](https://bigvision.ai/) to help developers and organizations design, build, and optimize AI solutions. It aims to:

1.  **Bridge Theory and Practice**: Provide source code for techniques discussed in LearnOpenCV.com articles.
2.  **Demonstrate Framework Parity**: Offer implementations in both **C++** and **Python** for many fundamental and advanced tasks [tracking/README.md:9-10]().
3.  **Cover Modern AI**: Feature tutorials on Large Language Models (LLMs), Vision-Language Models (VLMs), and Generative AI alongside classic computer vision [README.md:188-210]().
4.  **Deployment Excellence**: Show how to optimize models for edge devices and high-performance inference using tools like TensorRT and ONNX.

Sources: [README.md:13-27](), [tracking/README.md:9-13]()

## Repository Structure

The repository is organized by topic-specific directories. Each directory typically corresponds to a single blog post and contains the necessary scripts, configuration files, and documentation to reproduce the results.

### Project Organization Overview

```mermaid
graph TD
    root["LearnOpenCV Repository"]
    subgraph "Individual Project Directories"
        tracking["/tracking"]
        yolo26["/opencv5-yolo26-football-cpp"]
        mobilevit["/Building MobileViT from Scratch in Keras 3"]
        install["/Install-OpenCV-5-on-Linux"]
    end
    
    root --> tracking
    root --> yolo26
    root --> mobilevit
    root --> install
    
    subgraph "Typical Directory Contents"
        py_code["*.py (Python Implementation)"]
        cpp_code["*.cpp (C++ Implementation)"]
        cmake["CMakeLists.txt (Build System)"]
        reqs["requirements.txt (Dependencies)"]
        download["download_models.py (Data Utilities)"]
    end
    
    tracking --> py_code
    tracking --> cpp_code
    tracking --> cmake
    tracking --> download
```

Sources: [README.md:31-65](), [tracking/tracker.py:1-41](), [tracking/tracker.cpp:1-13](), [tracking/CMakeLists.txt:1-10]()

### Core Components and Tooling

Many projects in the repository share common patterns for model management and environment verification:

*   **Model Downloaders**: Scripts like `download_models.py` in the `tracking/` directory use `urllib` to fetch pinned ONNX models and verify them via SHA-256 checksums before use [tracking/download_models.py:19-74]().
*   **Installation Scripts**: The `InstallScripts/` and `Install-OpenCV-5-on-Linux/` directories provide shell scripts to automate the setup of OpenCV environments across various Linux distributions and Windows [InstallScripts/README.md:1-42]().
*   **Cross-Language Support**: Tutorials often provide a `tracker.py` and a `tracker.cpp` to demonstrate the same logic across the Python and C++ APIs [tracking/tracker.py:1](), [tracking/tracker.cpp:189]().

Sources: [tracking/download_models.py:77-178](), [InstallScripts/README.md:7-42](), [tracking/README.md:9-10]()

## Technical Framework Overview

The repository demonstrates the integration of various libraries across the AI stack. The following diagram maps specific code entities to their roles in the system.

```mermaid
flowchart TD
    subgraph "Vision & Learning Frameworks"
        cv2["cv2 (OpenCV Python)"]
        cvptr["cv::Ptr (OpenCV C++ Smart Pointers)"]
        keras["Keras 3 (Multi-backend)"]
        torch["PyTorch"]
    end

    subgraph "Entity Mapping"
        tracker_py["tracker.py :: create_tracker()"]
        tracker_cpp["tracker.cpp :: createTracker()"]
        mobilevit_model["Keras3_MobileVIT_v1.ipynb :: ConvLayer"]
        verify_sh["verify-opencv5.sh"]
    end

    cv2 --> tracker_py
    cvptr --> tracker_cpp
    keras --> mobilevit_model
    verify_sh -- "Checks" --> cv2
    
    tracker_py -- "Uses" --> dnn_backend["cv2.dnn.DNN_BACKEND_OPENCV"]
    tracker_cpp -- "Uses" --> dnn_backend_cpp["cv::dnn::DNN_BACKEND_OPENCV"]
```

Sources: [tracking/tracker.py:130-162](), [tracking/tracker.cpp:80-142](), [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb:119-165](), [Install-OpenCV-5-on-Linux/verify-opencv5.sh:5-8]()

## Navigation and Setup

To begin exploring the repository, it is recommended to follow the specific installation guides for your operating system.

*   **Getting Started & OpenCV Installation**: Detailed instructions for setting up your environment, including specialized scripts for OpenCV 5 and CUDA support. For details, see [Getting Started & OpenCV Installation](#1.1).
*   **Repository Structure & Tooling**: A deep dive into how the tutorials are organized, including the use of CMake for C++ projects and `requirements.txt` for Python. For details, see [Repository Structure & Tooling](#1.2).

Sources: [Install-OpenCV-5-on-Linux/README.md:1-9](), [tracking/README.md:15-22](), [InstallScripts/README.md:7-42]()

## Key Technologies Demonstrated

| Category | Implementation Examples | Source Pointers |
| :--- | :--- | :--- |
| **Object Tracking** | MIL, KCF, CSRT, DaSiamRPN, NanoTrack, VitTrack | [tracking/tracker.py:19-38]() |
| **Deep Learning** | MobileViT v1 in Keras 3 (TensorFlow/Torch/Jax backends) | [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb:27-35]() |
| **Object Detection** | YOLO26 in C++ with OpenCV 5 | [README.md:34]() |
| **Environment** | Automated OpenCV 5 Linux verification and configuration | [Install-OpenCV-5-on-Linux/README.md:3-6]() |

Sources: [tracking/tracker.py:19-38](), [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb:27-35](), [Install-OpenCV-5-on-Linux/README.md:3-6]()

---

# Page: Getting Started & OpenCV Installation

# Getting Started & OpenCV Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Install-OpenCV-5-on-Linux/README.md](Install-OpenCV-5-on-Linux/README.md)
- [Install-OpenCV-5-on-Linux/configure-opencv5.sh](Install-OpenCV-5-on-Linux/configure-opencv5.sh)
- [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt](Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt)
- [Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp](Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp)
- [Install-OpenCV-5-on-Linux/verify-opencv5.sh](Install-OpenCV-5-on-Linux/verify-opencv5.sh)
- [Install-OpenCV-5-on-Linux/verify_python.py](Install-OpenCV-5-on-Linux/verify_python.py)
- [Install-OpenCV-Windows-exe/README.md](Install-OpenCV-Windows-exe/README.md)
- [InstallScripts/README.md](InstallScripts/README.md)
- [InstallScripts/Windows-3/installOpenCV.bat](InstallScripts/Windows-3/installOpenCV.bat)
- [InstallScripts/Windows-3/main.py](InstallScripts/Windows-3/main.py)
- [InstallScripts/Windows-3/modifyBatchScripy.py](InstallScripts/Windows-3/modifyBatchScripy.py)
- [InstallScripts/Windows-4/installOpenCV.bat](InstallScripts/Windows-4/installOpenCV.bat)
- [InstallScripts/Windows-4/main.py](InstallScripts/Windows-4/main.py)
- [InstallScripts/Windows-4/modifyBatchScripy.py](InstallScripts/Windows-4/modifyBatchScripy.py)
- [OpenCV-dnn-gpu-support-Linux/CMakeLists.txt](OpenCV-dnn-gpu-support-Linux/CMakeLists.txt)
- [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp](OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp)
- [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py](OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py)
- [OpenCV-dnn-gpu-support-Linux/README.md](OpenCV-dnn-gpu-support-Linux/README.md)
- [OpenCV-dnn-gpu-support-Linux/getModels.sh](OpenCV-dnn-gpu-support-Linux/getModels.sh)
- [OpenCV-dnn-gpu-support-Linux/pose/coco/pose_deploy_linevec.prototxt](OpenCV-dnn-gpu-support-Linux/pose/coco/pose_deploy_linevec.prototxt)
- [OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec.prototxt](OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec.prototxt)
- [OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec_faster_4_stages.prototxt](OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec_faster_4_stages.prototxt)

</details>



This document provides a detailed guide to installing and setting up OpenCV across various environments (Linux, Windows, macOS, and Raspberry Pi). It covers automated build scripts, GPU acceleration support, and verification procedures for OpenCV 3, 4, and the latest OpenCV 5.

## Overview

The LearnOpenCV repository provides comprehensive automation for setting up OpenCV. These tools manage the lifecycle of an installation: from environment creation and dependency resolution to source compilation and post-install verification.

### System Compatibility Matrix

| Operating System | Supported OpenCV Versions | Installation Method |
|------------------|---------------------------|---------------------|
| **Linux (Ubuntu/CentOS/RHEL)** | 3.4.x, 4.x, 5.0.0 | Bash Scripts / CMake |
| **Windows** | 3.4.x, 4.x, 4.5.x | Batch Scripts / Pre-compiled EXE |
| **macOS** | 3.4.x, 4.x | Bash Scripts / Homebrew |
| **Raspberry Pi** | 3.4.x, 4.x | Bash Scripts |

Sources: [InstallScripts/README.md:11-42](), [Install-OpenCV-5-on-Linux/README.md:1-7]()

## Linux Installation & Verification (OpenCV 5.0.0)

The repository includes a dedicated toolset for OpenCV 5 on Linux, focusing on two primary profiles: `desktop-cpu` and `headless-cuda`.

### Configuration and Build Flow

The `configure-opencv5.sh` script automates the generation of Ninja-based CMake configurations. It enforces strict path validation and dependency checks before execution.

```mermaid
graph TD
    subgraph "Configuration Logic (configure-opencv5.sh)"
        start["Start Script"] --> check_env["Check CMake >= 3.18 & Ninja"]
        check_env --> validate_paths["Validate Absolute Paths<br>(--source, --prefix)"]
        validate_paths --> commit_verify["Verify Git Commits<br>(40738fb1 & 755e5067)"]
        commit_verify --> profile_switch{"Profile?"}
        profile_switch -- "desktop-cpu" --> cpu_flags["Set WITH_GTK=ON<br>WITH_CUDA=OFF"]
        profile_switch -- "headless-cuda" --> gpu_flags["Set WITH_CUDA=ON<br>WITH_CUDNN=ON"]
        cpu_flags --> cmake_gen["Generate build/build.ninja"]
        gpu_flags --> cmake_gen
    end

    subgraph "Build Entities"
        cmake_gen --> opencv_core["opencv/CMakeLists.txt"]
        cmake_gen --> contrib_mod["opencv_contrib/modules"]
    end
```

Sources: [Install-OpenCV-5-on-Linux/configure-opencv5.sh:6-17](), [Install-OpenCV-5-on-Linux/configure-opencv5.sh:147-160](), [Install-OpenCV-5-on-Linux/configure-opencv5.sh:201-230]()

### Verification Procedures

The `verify-opencv5.sh` utility performs post-installation "smoke tests" to ensure the library is functional.

*   **Wheel Verification**: Checks the `5.0.0.93` revision and performs in-memory PNG I/O [Install-OpenCV-5-on-Linux/README.md:21-41]().
*   **Source Verification**: Compiles a C++17 test program (`cpp-smoke/main.cpp`) and validates linked libraries using `ldd` and `pkg-config` [Install-OpenCV-5-on-Linux/README.md:42-70]().
*   **CUDA Verification**: Executes CUDA color-conversion kernels in both Python and C++ to ensure GPU hardware access [Install-OpenCV-5-on-Linux/README.md:55-68]().

## Windows Installation

Windows users can choose between pre-compiled installers for rapid setup or automated build scripts for customization.

### Pre-compiled Executables
Pre-compiled `.exe` files are available for Visual Studio 14, 15, and 16, covering OpenCV versions 4.1.0 through 4.5.1 [Install-OpenCV-Windows-exe/README.md:11-18]().

### Automated Build Scripts
The repository utilizes a Python-to-Batch generation pipeline to handle complex Windows pathing and Conda environment setups.

```mermaid
flowchart LR
    subgraph "Script Generation"
        main["main.py"] -- "Reads" --> template["installOpenCV.bat"]
        main -- "Generates" --> modified["installOpenCV_modified.bat"]
        modify["modifyBatchScripy.py"] -- "Cleans Paths" --> final["finalScript.bat"]
    end

    subgraph "Execution (installOpenCV.bat)"
        conda["conda create py36"] --> git_clone["git clone opencv & contrib"]
        git_clone --> cmake_win["cmake -G 'Visual Studio 15 2017 Win64'"]
        cmake_win --> compile["cmake --build . --config Release"]
        compile --> copy_pyd["Copy cv2.pyd to site-packages"]
    end
    
    modified --> conda
```

Sources: [InstallScripts/Windows-4/main.py:4-32](), [InstallScripts/Windows-4/installOpenCV.bat:14-16](), [InstallScripts/Windows-4/installOpenCV.bat:50-55]()

## GPU Support & DNN Module

For high-performance inference, OpenCV must be compiled with CUDA and cuDNN support. The repository demonstrates this via the `OpenPose` implementation.

### Key Configuration for GPU Inference
When using the DNN module, the backend and target must be explicitly set to leverage NVIDIA hardware:
*   `net.setPreferableBackend(cv::dnn::DNN_BACKEND_CUDA)` [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp:94]()
*   `net.setPreferableTarget(cv::dnn::DNN_TARGET_CUDA)` [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp:95]()

### Linux GPU Setup
The `OpenCV-dnn-gpu-support-Linux` directory provides scripts to download required Caffe models (COCO/MPI) and run GPU-accelerated video processing [OpenCV-dnn-gpu-support-Linux/README.md:8-31]().

## Directory Structure & Tooling

The installation process creates a standardized workspace:

```mermaid
graph TD
    root["opencv-{version}"] --> install_dir["Installation/ (Binaries & Headers)"]
    root --> src_dir["opencv/ (Source Code)"]
    root --> contrib_dir["opencv_contrib/ (Extra Modules)"]
    src_dir --> build_dir["build/ (Object Files & Cache)"]
    
    subgraph "Python Integration"
        install_dir --> pyd["cv2.pyd / cv2.so"]
        pyd -.-> site_packages["Conda/Venv site-packages"]
    end
```

Sources: [InstallScripts/Windows-4/installOpenCV.bat:6-8](), [InstallScripts/Windows-4/installOpenCV.bat:55](), [Install-OpenCV-5-on-Linux/configure-opencv5.sh:162-165]()

## Verification Checklist

After running any installation script, verify the environment using the following steps:

1.  **Version Check**: 
    ```python
    import cv2
    print(cv2.__version__)
    ```
2.  **Hardware Check**:
    ```python
    print(cv2.cuda.getCudaEnabledDeviceCount()) # Should be > 0 for GPU builds
    ```
3.  **Module Check**: Verify that `opencv_contrib` modules (like `saliency` or `aruco`) are importable if compiled.

Sources: [Install-OpenCV-5-on-Linux/verify_python.py:1-10](), [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py:28-31]()

---

# Page: Repository Structure & Tooling

# Repository Structure & Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FPS/CMakeLists.txt](FPS/CMakeLists.txt)
- [FPS/README.md](FPS/README.md)
- [FPS/frame_rate.cpp](FPS/frame_rate.cpp)
- [FPS/frame_rate.py](FPS/frame_rate.py)
- [FPS/requirements.txt](FPS/requirements.txt)
- [FPS/tests/compare_implementations.py](FPS/tests/compare_implementations.py)
- [FPS/tests/test_frame_rate.py](FPS/tests/test_frame_rate.py)
- [FPS/tests/video_fixture.py](FPS/tests/video_fixture.py)
- [Holes/README.md](Holes/README.md)
- [SnakeGame/.gitignore](SnakeGame/.gitignore)
- [SnakeGame/README.md](SnakeGame/README.md)
- [SnakeGame/readme-images/snake-game-opencv-featured-2026.jpg](SnakeGame/readme-images/snake-game-opencv-featured-2026.jpg)
- [SnakeGame/requirements.txt](SnakeGame/requirements.txt)
- [SnakeGame/snake.py](SnakeGame/snake.py)
- [SnakeGame/tests/test_snake.py](SnakeGame/tests/test_snake.py)
- [VideoReadWriteDisplay/README.md](VideoReadWriteDisplay/README.md)
- [downloadOpenImages/README.md](downloadOpenImages/README.md)
- [downloadOpenImages/downloadOI.py](downloadOpenImages/downloadOI.py)

</details>



The `learnopencv` repository is a comprehensive collection of tutorials covering computer vision and deep learning. To ensure consistency across hundreds of diverse projects, the repository employs a standardized directory structure, cross-language parity between Python and C++, and a suite of shared utilities for performance measurement and data acquisition.

## Directory Organization

Each tutorial is contained within its own self-contained directory. This modularity allows for independent dependency management and build configurations.

### Standard Layout
A typical tutorial directory (e.g., `Holes/`) follows this pattern:
*   **Source Code**: Parity between `[tutorial].py` and `[tutorial].cpp` [Holes/README.md:68-75]().
*   **Build Logic**: A `CMakeLists.txt` for C++ compilation [Holes/README.md:69]().
*   **Dependencies**: A `requirements.txt` file for Python environments [SnakeGame/requirements.txt:1-2]().
*   **Documentation**: A `README.md` explaining usage, compatibility, and execution steps [VideoReadWriteDisplay/README.md:1-8]().
*   **Tests**: A `tests/` subdirectory containing `unittest` or `pytest` suites [SnakeGame/README.md:52-53]().

### Data Flow and Execution
Most projects are designed to be "headless-by-default," meaning they can run in environments without a GUI (like CI/CD runners or remote servers) while providing an optional `--display` flag for local visualization [VideoReadWriteDisplay/README.md:7-16]().

## Common Tooling & Patterns

### Python and C++ Parity
The repository emphasizes cross-language support. C++ implementations typically use C++17 standards and CMake 3.16+ [FPS/README.md:9-10](). Python implementations target Python 3.9+ and leverage NumPy for efficient array operations [FPS/README.md:8-12]().

### FPS Measurement Utility
The `FPS/` directory provides a reference implementation for measuring performance. It distinguishes between two types of metrics:
1.  **Reported FPS**: Using `cv::CAP_PROP_FPS`, which queries the backend metadata [FPS/frame_rate.py:70-71]().
2.  **Timed Throughput**: A manual calculation where `VideoCapture.read()` is timed using a monotonic clock (`time.perf_counter` in Python or `std::chrono::steady_clock` in C++) [FPS/frame_rate.py:81-145](), [FPS/frame_rate.cpp:243-268]().

**FPS Calculation Logic**
| Component | Implementation Detail | Source |
| :--- | :--- | :--- |
| **Warm-up** | Discards initial frames to reach decoder steady state | [FPS/frame_rate.py:104-110]() |
| **Clock** | Monotonic `perf_counter` to avoid system time shifts | [FPS/frame_rate.py:113]() |
| **Formula** | `frames_read / elapsed_time` | [FPS/frame_rate.py:139]() |

### Data Acquisition Scripts
For tutorials involving large datasets, the repository includes specialized downloaders. The `downloadOpenImages` utility uses `awscli` and `multiprocessing` to fetch specific classes from the Open Images V4 dataset [downloadOpenImages/downloadOI.py:9-18](). It parses `class-descriptions-boxable.csv` to map human-readable names to OpenImages IDs [downloadOpenImages/downloadOI.py:35-37]().

## System Architecture Diagrams

### Repository Entity Mapping
This diagram bridges the organizational concepts to the specific files and classes used in the repository.

```mermaid
graph TD
    subgraph "Repository Structure"
        Root["/"]
        TutorialDir["Tutorial Directory (e.g., /FPS)"]
        TestsDir["/tests"]
    end

    subgraph "Code Entities"
        PyScript["frame_rate.py"]
        CppScript["frame_rate.cpp"]
        OptionsClass["Options (C++) / argparse (Py)"]
        MeasureFunc["measure_fps() / Measurement struct"]
    end

    Root --> TutorialDir
    TutorialDir --> PyScript
    TutorialDir --> CppScript
    TutorialDir --> TestsDir
    
    PyScript -.-> OptionsClass
    CppScript -.-> OptionsClass
    PyScript -.-> MeasureFunc
    CppScript -.-> MeasureFunc
```
**Sources:** [FPS/README.md:18-30](), [FPS/frame_rate.cpp:37-58](), [FPS/frame_rate.py:30-39]()

### Video Processing Data Flow
The standard pipeline for video-based tutorials involves a measurement loop that handles both local files and camera streams.

```mermaid
sequenceDiagram
    participant CLI as "argparse / Options"
    participant VC as "cv::VideoCapture"
    participant Loop as "Measurement Loop"
    participant Out as "stdout / JSON / Display"

    CLI->>VC: open(source) [parse_video_source]
    VC->>VC: get(CAP_PROP_FPS)
    Note over Loop: Optional Warm-up Frames
    loop for N frames
        VC->>Loop: read()
        Loop->>Loop: Process Frame
    end
    Loop->>Out: timed_fps calculation
```
**Sources:** [FPS/frame_rate.py:42-59](), [FPS/frame_rate.py:81-145](), [VideoReadWriteDisplay/README.md:7-8]()

## Testing Frameworks

The repository uses a multi-layered testing strategy to ensure reliability across OpenCV versions (4.x and 5.x):
*   **Python Unittests**: Located in `tests/` folders, these use `unittest` or `pytest` to validate engine logic independently of the UI [SnakeGame/tests/test_snake.py:25-78]().
*   **CTest**: C++ tests are integrated into CMake, allowing for automated regression testing of compiled binaries [VideoReadWriteDisplay/README.md:30-35]().
*   **Deterministic Validation**: Many scripts include a `--validate` flag that runs a fixed-seed or fixed-frame test to check for internal consistency [SnakeGame/snake.py:181-207](), [FPS/frame_rate.py:149-154]().

**Sources:** [SnakeGame/README.md:52-53](), [FPS/README.md:133-156](), [Holes/README.md:55-63]()

---

# Page: Object Detection & Recognition

# Object Detection & Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ConvexHull/README.md](ConvexHull/README.md)
- [ConvexHull/example.cpp](ConvexHull/example.cpp)
- [ConvexHull/example.py](ConvexHull/example.py)
- [ConvexHull/sample.jpg](ConvexHull/sample.jpg)
- [Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb](Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb)
- [Custom-Object-Detection-Training-using-YOLOv5/README.md](Custom-Object-Detection-Training-using-YOLOv5/README.md)
- [Deep-Learning-with-OpenCV-DNN-Module/README.md](Deep-Learning-with-OpenCV-DNN-Module/README.md)
- [Fine-Tuning-YOLOv7/README.md](Fine-Tuning-YOLOv7/README.md)
- [Fine-Tuning-YOLOv7/jupyter_notebook/yolov7_pothole_detection.ipynb](Fine-Tuning-YOLOv7/jupyter_notebook/yolov7_pothole_detection.ipynb)
- [Fine-Tuning-YOLOv7/media/pothole-gif-1.gif](Fine-Tuning-YOLOv7/media/pothole-gif-1.gif)
- [Inference_RF-DETR_YOLO26_RT-DETR/readme.md](Inference_RF-DETR_YOLO26_RT-DETR/readme.md)
- [Intro-to-Generative-Adversarial-Network/.ipynb_checkpoints/readme-checkpoint.md](Intro-to-Generative-Adversarial-Network/.ipynb_checkpoints/readme-checkpoint.md)
- [MultiObjectTracker/README.md](MultiObjectTracker/README.md)
- [ObjectDetection-YOLO/CMakeLists.txt](ObjectDetection-YOLO/CMakeLists.txt)
- [ObjectDetection-YOLO/LICENSE](ObjectDetection-YOLO/LICENSE)
- [ObjectDetection-YOLO/README.md](ObjectDetection-YOLO/README.md)
- [ObjectDetection-YOLO/bird.jpg](ObjectDetection-YOLO/bird.jpg)
- [ObjectDetection-YOLO/coco.names](ObjectDetection-YOLO/coco.names)
- [ObjectDetection-YOLO/getModels.sh](ObjectDetection-YOLO/getModels.sh)
- [ObjectDetection-YOLO/object_detection_yolo.py](ObjectDetection-YOLO/object_detection_yolo.py)
- [ObjectDetection-YOLO/run.mp4](ObjectDetection-YOLO/run.mp4)
- [ObjectDetection-YOLO/yolov3.cfg](ObjectDetection-YOLO/yolov3.cfg)
- [SVM-using-Python/README.md](SVM-using-Python/README.md)

</details>



This page provides a high-level overview of the object detection and recognition technologies demonstrated in the LearnOpenCV repository. It covers the evolution of detection architectures, evaluation metrics, and practical workflows for training and inference.

## Overview of Detection Technologies

Object detection extends image classification by not only identifying objects but also localizing them within an image using bounding boxes. The repository features a wide range of architectures, from classic one-stage detectors like YOLO to modern Transformer-based models like RT-DETR.

### Architectural Evolution
The repository demonstrates the shift from CNN-based architectures to Transformer-based detectors, highlighting the trade-offs between latency and accuracy.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Y3["object_detection_yolo.py"]
        Y5["Custom_Object_Detection_using_YOLOv5.ipynb"]
        RT["Inference_(RT_DETR,_YOLO26,_RF_DETR).ipynb"]
    end

    subgraph "Natural Language Space"
        direction TB
        CNN["CNN-Based (YOLOv3/v5)"]
        TR["Transformer-Based (RT-DETR/RF-DETR)"]
        Hybrid["Hybrid Architectures (YOLO26)"]
    end

    Y3 --- CNN
    Y5 --- CNN
    RT --- TR
    RT --- Hybrid
```
Sources: [ObjectDetection-YOLO/object_detection_yolo.py:1-40](), [Inference_RF-DETR_YOLO26_RT-DETR/readme.md:1-13]()

## YOLO Object Detection
The YOLO (You Only Look Once) family is the primary focus for real-time applications in the repository. It covers legacy versions like YOLOv3 implemented via the OpenCV DNN module, up to cutting-edge variants like YOLO26.

*   **OpenCV DNN Implementation**: Uses `cv::dnn::readNetFromDarknet` in C++ or `cv.dnn.readNetFromDarknet` in Python to load `.cfg` and `.weights` files [[ObjectDetection-YOLO/object_detection_yolo.py:33-36]()].
*   **Hardware Support**: Implementations support switching between `DNN_TARGET_CPU` and `DNN_TARGET_CUDA` for GPU acceleration [[ObjectDetection-YOLO/object_detection_yolo.py:38-45]()].

For details, see [YOLO Object Detection](#2.1).

Sources: [ObjectDetection-YOLO/README.md:1-50](), [ObjectDetection-YOLO/object_detection_yolo.py:33-45]()

## Custom Object Detection Training
Beyond using pre-trained models, the repository provides end-to-end workflows for fine-tuning models on domain-specific data, such as vehicle or pothole detection.

| Feature | YOLOv5 Training | YOLOv7 Fine-Tuning |
| :--- | :--- | :--- |
| **Dataset Format** | YOLO (Normalized `xywh`) | YOLO (Normalized `xywh`) |
| **Key Script/Notebook** | `Custom_Object_Detection_using_YOLOv5.ipynb` | `yolov7_pothole_detection.ipynb` |
| **Advanced Features** | Layer freezing (first 15 blocks) | Multi-resolution training |
| **Framework** | PyTorch / Ultralytics | PyTorch |

For details, see [Custom Object Detection Training](#2.2).

Sources: [Custom-Object-Detection-Training-using-YOLOv5/README.md:11-15](), [Fine-Tuning-YOLOv7/README.md:16-20]()

## Evaluation Metrics & IoU
To quantify the performance of detectors, the repository implements fundamental metrics, most notably Intersection over Union (IoU). IoU is the standard for determining if a predicted bounding box matches a ground truth.

*   **Logic**: Calculated as the area of intersection divided by the area of union.
*   **Post-processing**: The `postprocess` function typically uses `cv.dnn.NMSBoxes` to eliminate redundant overlapping boxes based on confidence and IoU thresholds [[ObjectDetection-YOLO/object_detection_yolo.py:73-100]()].

For details, see [IoU in Object Detection](#2.3).

Sources: [ObjectDetection-YOLO/object_detection_yolo.py:73-100]()

## Specialized Detectors & ALPR
The repository demonstrates specialized pipelines that combine detection with other tasks, such as Optical Character Recognition (OCR) for License Plate Recognition or geometric analysis for shape detection.

### Automatic License Plate Recognition (ALPR)
A multi-stage pipeline using YOLO for plate localization followed by OCR engines (like Tesseract or EasyOCR) for character extraction.
For details, see [License Plate Recognition](#2.4).

### Shape & Contour Analysis
Traditional computer vision techniques are used for detecting geometric properties. For example, `cv::convexHull` is used to find the smallest convex set containing a detected contour [[ConvexHull/example.cpp:71-74]()].

```mermaid
flowchart LR
    subgraph "Detection Pipeline"
        IMG["Input Image"] --> BLUR["cv::blur"]
        BLUR --> THRESH["cv::threshold"]
        THRESH --> CONT["cv::findContours"]
        CONT --> HULL["cv::convexHull"]
    end
```
Sources: [ConvexHull/example.cpp:52-74](), [ALPR/License_plate_detection_YOLOv4.ipynb]()

For details on advanced architectures like Mask R-CNN, Faster R-CNN, and the latest Transformer-based models (RT-DETR), see [Specialized Detectors & Architectures](#2.5).

---

# Page: YOLO Object Detection

# YOLO Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ConvexHull/README.md](ConvexHull/README.md)
- [ConvexHull/example.cpp](ConvexHull/example.cpp)
- [ConvexHull/example.py](ConvexHull/example.py)
- [ConvexHull/sample.jpg](ConvexHull/sample.jpg)
- [Inference_RF-DETR_YOLO26_RT-DETR/Inference_(RT_DETR,_YOLO26,_RF_DETR).ipynb](Inference_RF-DETR_YOLO26_RT-DETR/Inference_(RT_DETR,_YOLO26,_RF_DETR).ipynb)
- [Inference_RF-DETR_YOLO26_RT-DETR/cat.png](Inference_RF-DETR_YOLO26_RT-DETR/cat.png)
- [Inference_RF-DETR_YOLO26_RT-DETR/crowd.png](Inference_RF-DETR_YOLO26_RT-DETR/crowd.png)
- [Inference_RF-DETR_YOLO26_RT-DETR/human.png](Inference_RF-DETR_YOLO26_RT-DETR/human.png)
- [Inference_RF-DETR_YOLO26_RT-DETR/readme.md](Inference_RF-DETR_YOLO26_RT-DETR/readme.md)
- [MultiObjectTracker/README.md](MultiObjectTracker/README.md)
- [ObjectDetection-YOLO/CMakeLists.txt](ObjectDetection-YOLO/CMakeLists.txt)
- [ObjectDetection-YOLO/LICENSE](ObjectDetection-YOLO/LICENSE)
- [ObjectDetection-YOLO/README.md](ObjectDetection-YOLO/README.md)
- [ObjectDetection-YOLO/bird.jpg](ObjectDetection-YOLO/bird.jpg)
- [ObjectDetection-YOLO/coco.names](ObjectDetection-YOLO/coco.names)
- [ObjectDetection-YOLO/getModels.sh](ObjectDetection-YOLO/getModels.sh)
- [ObjectDetection-YOLO/object_detection_yolo.py](ObjectDetection-YOLO/object_detection_yolo.py)
- [ObjectDetection-YOLO/run.mp4](ObjectDetection-YOLO/run.mp4)
- [ObjectDetection-YOLO/yolov3.cfg](ObjectDetection-YOLO/yolov3.cfg)
- [SVM-using-Python/README.md](SVM-using-Python/README.md)
- [YOLO26-instance-segmentation/YOLO26_Segmentation.ipynb](YOLO26-instance-segmentation/YOLO26_Segmentation.ipynb)
- [YOLO26-instance-segmentation/readme.md](YOLO26-instance-segmentation/readme.md)
- [YOLO26_Keypoint_Estimation/readme.md](YOLO26_Keypoint_Estimation/readme.md)
- [opencv5-yolo26-football-cpp/CMakeLists.txt](opencv5-yolo26-football-cpp/CMakeLists.txt)
- [opencv5-yolo26-football-cpp/README.md](opencv5-yolo26-football-cpp/README.md)
- [opencv5-yolo26-football-cpp/build_opencv5.sh](opencv5-yolo26-football-cpp/build_opencv5.sh)
- [opencv5-yolo26-football-cpp/reproduce.sh](opencv5-yolo26-football-cpp/reproduce.sh)
- [opencv5-yolo26-football-cpp/scripts/export_variants.py](opencv5-yolo26-football-cpp/scripts/export_variants.py)
- [opencv5-yolo26-football-cpp/scripts/export_yolo26_onnx.py](opencv5-yolo26-football-cpp/scripts/export_yolo26_onnx.py)
- [opencv5-yolo26-football-cpp/src/benchmark_engines.cpp](opencv5-yolo26-football-cpp/src/benchmark_engines.cpp)
- [opencv5-yolo26-football-cpp/src/detect_image.cpp](opencv5-yolo26-football-cpp/src/detect_image.cpp)
- [opencv5-yolo26-football-cpp/src/detect_pose.cpp](opencv5-yolo26-football-cpp/src/detect_pose.cpp)
- [opencv5-yolo26-football-cpp/src/detect_seg.cpp](opencv5-yolo26-football-cpp/src/detect_seg.cpp)
- [opencv5-yolo26-football-cpp/src/detect_teams.cpp](opencv5-yolo26-football-cpp/src/detect_teams.cpp)

</details>



This page provides a comprehensive guide to the YOLO (You Only Look Once) object detection implementations in the LearnOpenCV repository. It covers the legacy YOLOv3 implementation using OpenCV's DNN module as well as modern implementations of YOLO26 for detection, pose estimation, and instance segmentation.

## 1. YOLO Overview

YOLO is a real-time object detection system that processes images in a single pass. The repository provides implementations ranging from the classic YOLOv3 to the state-of-the-art YOLO26.

### Key Features of YOLO26
YOLO26 introduced several architectural improvements demonstrated in the repository:
- **NMS-free Inference**: End-to-end detection without the need for post-process Non-Maximum Suppression tuning [YOLO26-instance-segmentation/YOLO26_Segmentation.ipynb:14-14]().
- **Residual Log-Likelihood Estimation (RLE)**: Used for more accurate keypoint localization in pose estimation [YOLO26_Keypoint_Estimation/readme.md:12-12]().
- **Optimized Edge Deployment**: Designed for high-speed inference on constrained hardware [Inference_RF-DETR_YOLO26_RT-DETR/readme.md:13-13]().

Sources: [YOLO26-instance-segmentation/YOLO26_Segmentation.ipynb:1-18](), [YOLO26_Keypoint_Estimation/readme.md:1-17](), [Inference_RF-DETR_YOLO26_RT-DETR/readme.md:1-13]()

## 2. System Architecture

The repository bridges high-level frameworks (Ultralytics) with low-level inference engines (OpenCV DNN).

### Code to Entity Mapping: Inference Pipelines
The following diagram maps the high-level tasks to specific C++ and Python entities within the codebase.

```mermaid
graph TD
    subgraph "Python (Ultralytics/PyTorch)"
        Y26_SEG["YOLO26_Segmentation.ipynb"]
        Y26_POSE["YOLO26_Keypoint_Estimation.ipynb"]
        RF_BENCH["Inference_(RT_DETR,_YOLO26,_RF_DETR).ipynb"]
    end

    subgraph "C++ (OpenCV 5 DNN)"
        Y26_CORE_H["yolo26_dnn.hpp"]
        Y26_CORE_C["yolo26_dnn.cpp"]
        DET_IMG["detect_image.cpp"]
        DET_POSE["detect_pose.cpp"]
        DET_SEG["detect_seg.cpp"]
        DET_TEAMS["detect_teams.cpp"]
    end

    Y26_CORE_H --> Y26_CORE_C
    DET_IMG --> Y26_CORE_H
    DET_POSE --> Y26_CORE_H
    DET_SEG --> Y26_CORE_H
    DET_TEAMS --> Y26_CORE_H

    subgraph "Legacy (Darknet)"
        Y3_PY["object_detection_yolo.py"]
        Y3_CPP["object_detection_yolo.cpp"]
    end
```
Sources: [opencv5-yolo26-football-cpp/README.md:66-78](), [ObjectDetection-YOLO/README.md:19-50](), [YOLO26-instance-segmentation/readme.md:9-15]()

## 3. Implementation Details

### 3.1 YOLOv3 with OpenCV DNN
The legacy implementation uses `cv::dnn::readNetFromDarknet` to load `.cfg` and `.weights` files [ObjectDetection-YOLO/object_detection_yolo.py:36-36](). It requires a manual post-processing step involving `cv::dnn::NMSBoxes` to filter overlapping detections [ObjectDetection-YOLO/object_detection_yolo.py:100-100]().

### 3.2 YOLO26 with OpenCV 5 (C++)
The modern C++ implementation uses a shared core `yolo26_dnn.cpp` which handles:
- **Letterboxing**: Maintaining aspect ratios during input resizing [opencv5-yolo26-football-cpp/README.md:69-69]().
- **NMS-free Parsing**: Direct extraction of boxes from the `[1, 300, 6]` output tensor [opencv5-yolo26-football-cpp/README.md:165-167]().
- **Pose/Seg Parsing**: Handling `[1, 300, 57]` for pose (17 keypoints) and `[1, 300, 38]` for segmentation [opencv5-yolo26-football-cpp/src/detect_pose.cpp:5-6]().

### 3.3 Model Comparison
The repository includes a benchmarking suite to compare YOLO26 against Transformer-based models like RT-DETR and RF-DETR [Inference_RF-DETR_YOLO26_RT-DETR/readme.md:4-7]().

| Model | Architecture | Post-Processing | Deployment Target |
|---|---|---|---|
| **YOLOv3** | CNN (Darknet) | Manual NMS | General CPU/GPU |
| **YOLO26** | CNN (Ultralytics) | NMS-Free | Edge/Mobile |
| **RT-DETR** | Transformer | NMS-Free | High-end GPU |

Sources: [Inference_RF-DETR_YOLO26_RT-DETR/readme.md:27-31](), [opencv5-yolo26-football-cpp/README.md:165-167](), [ObjectDetection-YOLO/object_detection_yolo.py:72-108]()

## 4. Usage Instructions

### 4.1 Setup and Model Export
Modern YOLO models often require exporting from PyTorch to ONNX for optimized inference.
1. **Install Dependencies**: `pip install ultralytics` [YOLO26_Keypoint_Estimation/readme.md:49-49]().
2. **Export to ONNX**: Use provided scripts like `export_yolo26_onnx.py` to generate static-shape ONNX files [opencv5-yolo26-football-cpp/README.md:83-83]().

### 4.2 Running Inference (Python)
```python
# YOLO26 Instance Segmentation
from ultralytics import YOLO
model = YOLO("yolo26n-seg.pt")
results = model.predict(source="data/input/image.jpg", conf=0.25)
```
Sources: [YOLO26-instance-segmentation/YOLO26_Segmentation.ipynb:127-152]()

### 4.3 Running Inference (C++)
The C++ demos are built using CMake and Ninja [opencv5-yolo26-football-cpp/README.md:115-121]().
```bash
# Object detection on image
build/detect_image --model models/yolo26n_640.onnx --source assets/images/team.jpg
```
Sources: [opencv5-yolo26-football-cpp/README.md:138-140]()

## 5. Inference Data Flow

The following sequence diagram illustrates the data flow for a YOLO26 Pose estimation task in C++.

```mermaid
sequenceDiagram
    participant CLI as "cli.hpp"
    participant Main as "detect_pose.cpp"
    participant Core as "yolo26_dnn.cpp (y26::)"
    participant DNN as "cv::dnn::Net"

    Main->>CLI: Parse --model, --source, --imgsz
    Main->>Core: build_net(model, engine)
    Core->>DNN: readNet(model)
    
    loop Frame Processing
        Main->>Core: detect_pose(net, frame, imgsz, conf)
        Core->>Core: letterbox(frame)
        Core->>DNN: forward()
        DNN-->>Core: Tensor [1, 300, 57]
        Core-->>Main: std::vector<Pose>
        Main->>Core: draw_pose(frame, poses)
    end
```
Sources: [opencv5-yolo26-football-cpp/src/detect_pose.cpp:18-61](), [opencv5-yolo26-football-cpp/README.md:69-70]()

## 6. Advanced Applications

### 6.1 Team Splitting
The `detect_teams.cpp` demo extends YOLO26 detection by using K-Means clustering on player shirt colors to distinguish between two teams in football footage [opencv5-yolo26-football-cpp/README.md:74-74]().

### 6.2 Keypoint Estimation
YOLO26-pose models detect 17 COCO keypoints. The implementation allows adjusting `kpt-conf` (keypoint confidence threshold) to filter unreliable skeleton joints [opencv5-yolo26-football-cpp/src/detect_pose.cpp:25-25]().

Sources: [opencv5-yolo26-football-cpp/README.md:74-76](), [YOLO26_Keypoint_Estimation/readme.md:16-16]()

---

# Page: Custom Object Detection Training

# Custom Object Detection Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb](Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb)
- [Custom-Object-Detection-Training-using-YOLOv5/README.md](Custom-Object-Detection-Training-using-YOLOv5/README.md)
- [Deep-Learning-with-OpenCV-DNN-Module/README.md](Deep-Learning-with-OpenCV-DNN-Module/README.md)
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/README.md](Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/README.md)
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/create_annotations_final.py](Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/create_annotations_final.py)
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py](Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py)
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/grounding_dino_finetune_utils.py](Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/grounding_dino_finetune_utils.py)
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/test_fine_tuned_grounding_dino.py](Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/test_fine_tuned_grounding_dino.py)
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb](Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb)
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_Construction_PPE.ipynb](Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_Construction_PPE.ipynb)
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/readme.md](Fine-Tuning-YOLO26-Models-Custom-Dataset/readme.md)
- [Fine-Tuning-YOLOv7/README.md](Fine-Tuning-YOLOv7/README.md)
- [Fine-Tuning-YOLOv7/jupyter_notebook/yolov7_pothole_detection.ipynb](Fine-Tuning-YOLOv7/jupyter_notebook/yolov7_pothole_detection.ipynb)
- [Fine-Tuning-YOLOv7/media/pothole-gif-1.gif](Fine-Tuning-YOLOv7/media/pothole-gif-1.gif)
- [Intro-to-Generative-Adversarial-Network/.ipynb_checkpoints/readme-checkpoint.md](Intro-to-Generative-Adversarial-Network/.ipynb_checkpoints/readme-checkpoint.md)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/DataGenerator.ipynb](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/DataGenerator.ipynb)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/ExpConfigs.zip](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/ExpConfigs.zip)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/bird-and-drone.png](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/bird-and-drone.png)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/dozens-of-drones-swarm.jpg](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/dozens-of-drones-swarm.jpg)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/drone-vs-birds.jpg](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/drone-vs-birds.jpg)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/eagle-capturing-drone.png](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/Media/eagle-capturing-drone.png)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/README.md](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/README.md)
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb](YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb)
- [YOLOv3-Training-Snowman-Detector/README.md](YOLOv3-Training-Snowman-Detector/README.md)
- [YOLOv3-Training-Snowman-Detector/getDataFromOpenImages_snowman.py](YOLOv3-Training-Snowman-Detector/getDataFromOpenImages_snowman.py)
- [YOLOv3-Training-Snowman-Detector/plotTrainLoss.py](YOLOv3-Training-Snowman-Detector/plotTrainLoss.py)
- [YoloR-paper-explanation-analysis/Local_Setup_and_Run_Instructions.ipynb](YoloR-paper-explanation-analysis/Local_Setup_and_Run_Instructions.ipynb)
- [YoloR-paper-explanation-analysis/README.md](YoloR-paper-explanation-analysis/README.md)
- [YoloR-paper-explanation-analysis/YoloR_Inference_Colab.ipynb](YoloR-paper-explanation-analysis/YoloR_Inference_Colab.ipynb)
- [YoloR-paper-explanation-analysis/assests/horses.jpg](YoloR-paper-explanation-analysis/assests/horses.jpg)
- [YoloR-paper-explanation-analysis/assests/test_video.mp4](YoloR-paper-explanation-analysis/assests/test_video.mp4)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/config.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/config.py)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/datasets.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/datasets.py)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/detect.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/detect.py)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/detect_video.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/detect_video.py)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/experimental.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/experimental.py)
- [YoloR-paper-explanation-analysis/updated_yolor_repo_files/yolo.py](YoloR-paper-explanation-analysis/updated_yolor_repo_files/yolo.py)

</details>



This page covers the process of training custom object detection models using modern architectures in the LearnOpenCV repository. It details workflows for **YOLOv5**, **YOLOv7**, **YOLOX**, **YOLO26**, and **Grounding DINO**, allowing for detection of specialized classes like safety gear, drones, sign language, and potholes.

## Overview

The repository provides end-to-end pipelines for fine-tuning state-of-the-art detectors on custom datasets. Fine-tuning allows a pre-trained model (typically trained on COCO's 80 classes) to learn new, specialized concepts [Fine-Tuning-YOLO26-Models-Custom-Dataset/readme.md:10-18]().

### Supported Architectures & Use Cases

| Model | Primary Use Case Example | Key Features |
| :--- | :--- | :--- |
| **YOLO26** | PPE Detection & ASL Recognition | Part of the YOLOv8 family; ultra-fast fine-tuning [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_Construction_PPE.ipynb:97-104]() |
| **YOLOX** | Drone Detection | Anchor-free architecture; requires VOC/COCO format patches [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb:9-21]() |
| **Grounding DINO** | Face Mask Detection | Open-vocabulary (text-prompt based) fine-tuning [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/README.md:1-6]() |
| **YOLOv7** | Pothole Detection | Supports multi-resolution training and Tiny variants [Fine-Tuning-YOLOv7/README.md:7-20]() |
| **YOLOv5** | Vehicle Detection | Industry standard for transfer learning and layer freezing [Custom-Object-Detection-Training-using-YOLOv5/README.md:11-16]() |

## Custom Training Workflow

The general workflow for adapting these models involves dataset acquisition (often via Roboflow), configuration of hyperparameters, and iterative evaluation.

### Data Flow: From Natural Language to Code Entities

The following diagram maps the logical training steps to specific code entities and files used in the repository.

```mermaid
graph TD
    subgraph "Dataset Preparation"
        A["Roboflow API"] -->|"Download"| B["data.yaml"]
        B -->|"Class Names"| C["NAMES dict"]
        D["CSV Annotations"] -->|"Grounding DINO"| E["read_dataset()"]
    end

    subgraph "Training & Fine-Tuning"
        F["Pre-trained Weights (.pt/.pth)"] --> G["load_model()"]
        G --> H["train() / train.py"]
        H -->|"Layer Freezing"| I["--freeze parameter"]
        H -->|"Multi-Scale"| J["--multi-scale flag"]
    end

    subgraph "Evaluation & Inference"
        H --> K["Best Weights"]
        K --> L["predict() / detect.py"]
        L --> M["apply_nms_per_phrase()"]
        M --> N["annotate()"]
    end

    style A stroke-dasharray: 5 5
```

Sources:
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb:122-127]()
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py:63-81]()
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/test_fine_tuned_grounding_dino.py:16-40]()
- [Custom-Object-Detection-Training-using-YOLOv5/README.md:11-16]()

## YOLO26 Fine-Tuning

YOLO26 is utilized for tasks requiring high speed and accessibility, such as recognizing American Sign Language (ASL) or construction site safety gear [Fine-Tuning-YOLO26-Models-Custom-Dataset/readme.md:1-5]().

### Configuration & Setup
Training is typically managed via the `ultralytics` framework. Key parameters include:
* `MODEL_WEIGHTS`: Starting point (e.g., `yolo26n.pt`) [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb:65]().
* `IMGSZ`: Input image resolution (e.g., 416 for ASL, 640 for PPE) [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb:71]().
* `EPOCHS`: Standard training length is 100 epochs [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_Construction_PPE.ipynb:102]().

### Implementation Example (PPE Detection)
The model is taught to detect `Hardhat`, `Safety Vest`, and `NO-Hardhat` classes to automate safety compliance [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_Construction_PPE.ipynb:22-25]().

Sources:
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/readme.md]()
- [Fine-Tuning-YOLO26-Models-Custom-Dataset/Fine_Tune_YOLO26_ASL_SignLanguage.ipynb]()

## YOLOX Custom Training

YOLOX requires specific environment patching to handle custom datasets in VOC format without broadcasting errors [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/README.md:15-18]().

### Customizing Classes
Unlike YOLOv5/v8, YOLOX requires manual modification of class definition files before compilation:
1. Modify `yolox/data/datasets/voc_classes.py` [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb:134-139]().
2. Modify `yolox/data/datasets/coco_classes.py` [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb:149-154]().

### Training Command
Training is initiated using the `tools/train.py` script (via the `pip install -e .` installation) [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/README.md:37-42]().

Sources:
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/README.md]()
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb]()

## Grounding DINO Fine-Tuning

Grounding DINO is a Vision-Language Model (VLM) that performs open-vocabulary detection. The repository provides a custom training utility to work with the public API [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/README.md:48-50]().

### Training Pipeline Logic
The fine-tuning process maps text prompts to visual bounding boxes.

```mermaid
sequenceDiagram
    participant D as Dataset (CSV)
    participant U as grounding_dino_finetune_utils
    participant M as Model (Swin-T)
    participant O as Optimizer (Adam)

    D->>U: load_image()
    U->>M: train_image(image, caption, boxes)
    M->>M: Forward Pass (Text + Image)
    M->>O: Calculate Loss & backward()
    O->>M: Update Weights
    M->>U: torch.save(checkpoint)
```

Sources:
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py:81-118]()
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/grounding_dino_finetune_utils.py]()

### Inference with NMS
During inference, a specialized Non-Maximum Suppression (NMS) function `apply_nms_per_phrase` is used to filter overlapping boxes for each unique text prompt [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/test_fine_tuned_grounding_dino.py:16-40]().

Sources:
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/test_fine_tuned_grounding_dino.py]()

## YOLOv5 and YOLOv7 Experiments

### YOLOv5 Layer Freezing
To preserve low-level feature extraction while adapting to new objects, the repository demonstrates freezing the first 15 blocks of a YOLOv5 medium model [Custom-Object-Detection-Training-using-YOLOv5/README.md:11-16]().

### YOLOv7 Multi-Resolution Training
YOLOv7 experiments include "multi-resolution" training, where the model is trained on varying image sizes to improve robustness across different scales [Fine-Tuning-YOLOv7/README.md:16-20]().

Sources:
- [Custom-Object-Detection-Training-using-YOLOv5/README.md]()
- [Fine-Tuning-YOLOv7/README.md]()

## Summary of Dataset Formats

| Format | Used By | File Type | Coordinates |
| :--- | :--- | :--- | :--- |
| **YOLO** | YOLOv5, v7, YOLO26 | `.txt` | Normalized `[class, x_center, y_center, width, height]` [Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb:166-173]() |
| **VOC** | YOLOX | `.xml` | Absolute `[xmin, ymin, xmax, ymax]` [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb:107-109]() |
| **CSV** | Grounding DINO | `.csv` | Absolute `[bbox_x1, bbox_y1, bbox_x2, bbox_y2]` [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py:63-78]() |

Sources:
- [Custom-Object-Detection-Training-using-YOLOv5/Custom_Object_Detection_using_YOLOv5.ipynb]()
- [Fine-Tuning-Grounding-DINO-Open-Vocabulary-Object-Detection/fine_tune_grounding_dino.py]()
- [YOLOX-Object-Detection-Paper-Explanation-and-Custom-Training/YOLOX_training_on_custom_drone_dataset.ipynb]()

---

# Page: IoU in Object Detection

# IoU in Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3D-LiDAR-Object-Detection/requirements.txt](3D-LiDAR-Object-Detection/requirements.txt)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md](A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb](A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt](A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt)
- [Efficient-image-loading/requirements.txt](Efficient-image-loading/requirements.txt)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md)
- [Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py](Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py)
- [Intro-to-Generative-Adversarial-Network/readme.md](Intro-to-Generative-Adversarial-Network/readme.md)
- [Intro-to-Generative-Adversarial-Network/requirements.txt](Intro-to-Generative-Adversarial-Network/requirements.txt)
- [Non-Maximum-Suppression/README.md](Non-Maximum-Suppression/README.md)
- [Non-Maximum-Suppression/after_nms.jpg](Non-Maximum-Suppression/after_nms.jpg)
- [Non-Maximum-Suppression/before_nms.jpg](Non-Maximum-Suppression/before_nms.jpg)
- [Non-Maximum-Suppression/labels.txt](Non-Maximum-Suppression/labels.txt)
- [Non-Maximum-Suppression/nms_pytorch.ipynb](Non-Maximum-Suppression/nms_pytorch.ipynb)
- [Non-Maximum-Suppression/result.jpg](Non-Maximum-Suppression/result.jpg)
- [Non-Maximum-Suppression/sample.jpg](Non-Maximum-Suppression/sample.jpg)
- [Optical-Character-Recognition-using-PaddleOCR/readme.md](Optical-Character-Recognition-using-PaddleOCR/readme.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt)
- [Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md](Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md)
- [centernet-with-tf-hub/README.md](centernet-with-tf-hub/README.md)
- [centernet-with-tf-hub/requirements.txt](centernet-with-tf-hub/requirements.txt)
- [gpu_arch_and_CUDA/README.md](gpu_arch_and_CUDA/README.md)
- [gpu_arch_and_CUDA/cuda_matmul.cu](gpu_arch_and_CUDA/cuda_matmul.cu)
- [video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb](video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb)
- [video-classification-and-human-activity-recognition/README.md](video-classification-and-human-activity-recognition/README.md)
- [video-classification-and-human-activity-recognition/requirements.txt](video-classification-and-human-activity-recognition/requirements.txt)
- [zoom-gestures/README.md](zoom-gestures/README.md)

</details>



Intersection over Union (IoU) is a fundamental evaluation metric used in object detection systems to quantify the accuracy of predicted bounding boxes compared to ground truth annotations. This document explains the concept of IoU, its mathematical formulation, implementation methods in the repository, and its role in object detection evaluation pipelines and post-processing techniques like Non-Maximum Suppression (NMS).

For information about complete object detection systems that utilize IoU, see [YOLO Object Detection]() and [Custom Object Detection Training]().

## Definition and Mathematical Formulation

IoU measures the overlap between two bounding boxes by calculating the ratio of their intersection area to their union area. The formula is defined as:

```
IoU = Area of Intersection / Area of Union
```

### IoU Visualization

```mermaid
graph TD
    subgraph "IoU_Calculation_Components"
        Box1["Ground Truth Box (x1, y1, x2, y2)"]
        Box2["Predicted Box (x1, y1, x2, y2)"]
        Intersection["Intersection Area"]
        Union["Union Area"]
        Formula["IoU = Intersection_Area / Union_Area"]
    end
    
    Box1 -->|"contributes to"| Intersection
    Box2 -->|"contributes to"| Intersection
    Box1 -->|"contributes to"| Union
    Box2 -->|"contributes to"| Union
    Intersection -->|"numerator"| Formula
    Union -->|"denominator"| Formula
```

IoU values range from 0 to 1:
- **0**: No overlap between boxes.
- **1**: Perfect overlap (identical boxes).
- **Common thresholds**: 0.5 (acceptable), 0.75 (good), 0.9 (excellent).

Sources: [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:1-12]()

## Implementation Methods

The repository provides implementation approaches for IoU calculation using **NumPy** and **PyTorch**.

### NumPy Implementation

The NumPy implementation calculates IoU through a sequence of array operations, determining the coordinates of the intersection rectangle and calculating areas accordingly.

```mermaid
flowchart TD
    Input["Input: Ground Truth and Predicted Boxes"] -->|"step 1"| IntersectionCoords["Calculate Intersection Coordinates:
    ix1 = np.maximum(box1_x1, box2_x1)
    iy1 = np.maximum(box1_y1, box2_y1)
    ix2 = np.minimum(box1_x2, box2_x2)
    iy2 = np.minimum(box1_y2, box2_y2)"]
    IntersectionCoords -->|"step 2"| IntersectionDims["Calculate Intersection Dimensions:
    width = max(0, ix2 - ix1 + 1)
    height = max(0, iy2 - iy1 + 1)"]
    IntersectionDims -->|"step 3"| IntersectionArea["Calculate Intersection Area:
    area_intersection = width * height"]
    IntersectionArea -->|"step 4"| BoxAreas["Calculate Individual Box Areas:
    area_box1 = (box1_x2 - box1_x1 + 1) * (box1_y2 - box1_y1 + 1)
    area_box2 = (box2_x2 - box2_x1 + 1) * (box2_y2 - box2_y1 + 1)"]
    BoxAreas -->|"step 5"| UnionArea["Calculate Union Area:
    area_union = area_box1 + area_box2 - area_intersection"]
    UnionArea -->|"step 6"| IoU["Calculate IoU:
    iou = area_intersection / area_union"]
```

The core logic is found in the `get_iou()` function within the NumPy notebook:

```python
def get_iou(ground_truth, pred):
    # coordinates of the area of intersection
    ix1 = np.maximum(ground_truth[0], pred[0])
    iy1 = np.maximum(ground_truth[1], pred[1])
    ix2 = np.minimum(ground_truth[2], pred[2])
    iy2 = np.minimum(ground_truth[3], pred[3])
    
    # Intersection height and width
    i_height = np.maximum(iy2 - iy1 + 1, np.array(0.))
    i_width = np.maximum(ix2 - ix1 + 1, np.array(0.))
    
    area_of_intersection = i_height * i_width
    
    # Ground Truth dimensions
    gt_height = ground_truth[3] - ground_truth[1] + 1
    gt_width = ground_truth[2] - ground_truth[0] + 1
    
    # Prediction dimensions
    pd_height = pred[3] - pred[1] + 1
    pd_width = pred[2] - pred[0] + 1
    
    area_of_union = gt_height * gt_width + pd_height * pd_width - area_of_intersection
    
    iou = area_of_intersection / area_of_union
    
    return iou
```

Sources: [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb:58-84](), [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:16-17]()

### PyTorch Implementation

The repository demonstrates two PyTorch approaches for IoU calculation.

#### 1. Using PyTorch's Built-in Function
`torchvision.ops` provides an optimized `box_iou` function that is highly recommended for production pipelines.

```python
from torchvision import ops
# ground_truth_bbox and prediction_bbox are tensors
iou = ops.box_iou(ground_truth_bbox, prediction_bbox)
```

#### 2. Manual Implementation with PyTorch Tensors
The manual implementation mirrors the NumPy version but utilizes `torch.max`, `torch.min`, and `torch.tensor` for gradient-compatible operations.

```python
def get_iou(ground_truth, pred):
    # coordinates of the area of intersection
    ix1 = torch.max(ground_truth[0][0], pred[0][0])
    iy1 = torch.max(ground_truth[0][1], pred[0][1])
    ix2 = torch.min(ground_truth[0][2], pred[0][2])
    iy2 = torch.min(ground_truth[0][3], pred[0][3])
    
    # Intersection height and width
    i_height = torch.max(iy2 - iy1 + 1, torch.tensor(0.))
    i_width = torch.max(ix2 - ix1 + 1, torch.tensor(0.))
    
    area_of_intersection = i_height * i_width
    
    # Calculation for Area of Union follows...
    # ...
    return area_of_intersection / area_of_union
```

Sources: [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb:187-212](), [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:17-19]()

## Non-Maximum Suppression (NMS)

IoU is a prerequisite for **Non-Maximum Suppression (NMS)**, a vital post-processing step in object detection used to filter redundant overlapping boxes.

### NMS Logic in Code Space

The NMS implementation in the repository uses IoU to decide which overlapping boxes to suppress based on a confidence threshold.

```mermaid
graph TD
    Start["Start NMS"] --> Sort["Sort detections by Score (confidence)"]
    Sort --> PickBest["Pick detection with Highest Score"]
    PickBest --> CalcIoU["Calculate IoU of 'Best' with all other detections"]
    CalcIoU --> Filter["Remove detections where IoU > iou_threshold"]
    Filter --> Remaining{"Any boxes left?"}
    Remaining -- "Yes" --> PickBest
    Remaining -- "No" --> End["Return Filtered Detections"]

    subgraph Code_Entities
        nms_pytorch_ipynb["Non-Maximum-Suppression/nms_pytorch.ipynb"]
        ops_box_iou["torchvision.ops.box_iou"]
    end
    CalcIoU -.-> ops_box_iou
```

Sources: [Non-Maximum-Suppression/README.md:2-8](), [Non-Maximum-Suppression/nms_pytorch.ipynb]()

## IoU in Evaluation Metrics

IoU serves as the primary criterion to determine if a prediction is a **True Positive (TP)**, **False Positive (FP)**, or **False Negative (FN)**.

| Metric | Role of IoU |
| :--- | :--- |
| **Precision** | A detection is TP if $IoU \ge Threshold$; otherwise, it is FP. |
| **Recall** | Measures the ability to find all ground truth boxes with $IoU \ge Threshold$. |
| **mAP@0.5** | Mean Average Precision calculated at a fixed IoU threshold of 0.5. |
| **mAP@[.5:.95]** | Mean AP averaged over IoU thresholds ranging from 0.5 to 0.95 with a 0.05 step. |

Sources: [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:1-12](), [centernet-with-tf-hub/README.md:3-4]()

## Summary of Results

The repository provides example coordinates to validate implementations:
- **Ground Truth**: `[1202, 123, 1650, 868]`
- **Prediction**: `[1162.0001, 92.0021, 1619.9832, 694.0033]`
- **Calculated IoU**: `~0.644` across both NumPy and PyTorch implementations.

Sources: [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb:38-40](), [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb:99-101]()

---

# Page: License Plate Recognition

# License Plate Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ALPR/License_plate_detection_YOLOv4.ipynb](ALPR/License_plate_detection_YOLOv4.ipynb)
- [ALPR/OCR_comparison.ipynb](ALPR/OCR_comparison.ipynb)
- [ALPR/README.md](ALPR/README.md)

</details>



This document describes the Automatic License Plate Recognition (ALPR) implementation in the `learnopencv` repository. The system employs a two-stage pipeline: license plate detection using **YOLOv4** and character recognition using **PaddleOCR**. It also incorporates object tracking via **DeepSORT** for video processing.

## System Overview

The ALPR pipeline consists of detecting the vehicle's license plate, tracking it across frames (in video), and extracting the alphanumeric characters using specialized OCR algorithms.

```mermaid
flowchart TD
    subgraph "ALPR Inference Pipeline"
        A["Input Image/Video"] --> B["YOLOv4 License Plate Detector"]
        B --> C["DeepSORT Tracker (Video Only)"]
        C --> D["Detected Plate Cropping"]
        D --> E["PaddleOCR Engine"]
        E --> F["Text Post-processing"]
        F --> G["Final License Plate String"]
    end
```

Sources: [ALPR/README.md:1-5](), [ALPR/ALPR_inference.ipynb:14-14]()

## License Plate Detection (YOLOv4)

The detection stage uses the YOLOv4 architecture implemented via the **Darknet** framework [ALPR/License_plate_detection_YOLOv4.ipynb:30-50](). The model is trained on the **Google Open Images** dataset [ALPR/License_plate_detection_YOLOv4.ipynb:113-117]().

### Detection Pipeline
1.  **Darknet Initialization**: The system clones and builds the Darknet repository with `OPENCV=1` and `GPU=1` flags for optimized inference [ALPR/License_plate_detection_YOLOv4.ipynb:50-73]().
2.  **Inference**: The `darknet.py` module is used to load the pre-trained weights and configuration to perform detection on input frames [ALPR/License_plate_detection_YOLOv4.ipynb:89-92]().

```mermaid
flowchart LR
    subgraph "Detection Code Flow"
        direction LR
        Image["Input Frame"] --> Load["darknet.load_network"]
        Load --> Detect["darknet.detect_image"]
        Detect --> BBox["Bounding Box Coordinates"]
    end
```

Sources: [ALPR/License_plate_detection_YOLOv4.ipynb:50-92]()

## OCR and Text Recognition

After the license plate region is extracted, it is passed to the **PaddleOCR** engine. The repository provides a comparison of different PaddleOCR algorithms to determine the best performance for text extraction.

### OCR Comparison
The system evaluates three specific algorithms from the PaddleOCR suite:
*   **pp-ocr**: Standard mobile-ready OCR.
*   **pp-ocr(server)**: A more robust model intended for server-side processing.
*   **SRN (Semantic Reasoning Network)**: Specialized for complex text layouts.

Sources: [ALPR/OCR_comparison.ipynb:18-18]()

### OCR Implementation
The implementation uses `paddlepaddle-gpu` for accelerated text recognition [ALPR/OCR_comparison.ipynb:80-80](). The `disp` function in the comparison notebook demonstrates how images and ground truth annotations are processed for evaluation [ALPR/OCR_comparison.ipynb:131-166]().

```mermaid
sequenceDiagram
    participant P as Plate Image
    participant D as Preprocessing
    participant O as PaddleOCR Engine
    participant R as Recognition Result

    P->>D: Resize/Normalize
    D->>O: Send to Model (pp-ocr/SRN)
    O->>R: Return Character Probabilities
    R->>R: Levenshtein Distance Evaluation
```

Sources: [ALPR/OCR_comparison.ipynb:91-91](), [ALPR/OCR_comparison.ipynb:131-166]()

## Code Entity Space Mapping

The following diagram maps the high-level ALPR components to the specific Jupyter Notebooks and libraries used in the implementation.

```mermaid
graph TD
    subgraph "ALPR_inference.ipynb (Orchestrator)"
        DET["YOLOv4 Detection"] --- DN["darknet.py / libdarknet.so"]
        TRK["Tracking"] --- DS["DeepSORT"]
        OCR["Text Extraction"] --- PD["PaddleOCR"]
    end

    subgraph "Training & Evaluation"
        Train["License_plate_detection_YOLOv4.ipynb"]
        Comp["OCR_comparison.ipynb"]
    end

    Train --> |Produces| DET
    Comp --> |Optimizes| OCR
```

Sources: [ALPR/README.md:12-19](), [ALPR/ALPR_inference.ipynb:14-16]()

## Notebook Functionality

The ALPR implementation is split across three primary notebooks:

| Notebook | Purpose | Key Libraries |
| :--- | :--- | :--- |
| `ALPR_inference.ipynb` | End-to-end pipeline for images/videos. | YOLOv4, DeepSORT, PaddleOCR |
| `License_plate_detection_YOLOv4.ipynb` | Training and evaluating the plate detector. | Darknet, OpenCV |
| `OCR_comparison.ipynb` | Benchmarking OCR algorithms (pp-ocr vs SRN). | PaddlePaddle, Levenshtein |

Sources: [ALPR/README.md:11-19]()

## Data Requirements
*   **Detection Dataset**: Google Open Images (placed in `./darknet/data/obj`) [ALPR/License_plate_detection_YOLOv4.ipynb:113-117]().
*   **OCR Dataset**: IC15 test dataset for benchmarking recognition accuracy [ALPR/OCR_comparison.ipynb:173-173]().

Sources: [ALPR/License_plate_detection_YOLOv4.ipynb:113-117](), [ALPR/OCR_comparison.ipynb:173-173]()

---

# Page: Specialized Detectors & Architectures

# Specialized Detectors & Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgeGender/AgeGender.cpp](AgeGender/AgeGender.cpp)
- [AgeGender/AgeGender.py](AgeGender/AgeGender.py)
- [AgeGender/CMakeLists.txt](AgeGender/CMakeLists.txt)
- [AgeGender/README.md](AgeGender/README.md)
- [AgeGender/age_deploy.prototxt](AgeGender/age_deploy.prototxt)
- [AgeGender/gender_deploy.prototxt](AgeGender/gender_deploy.prototxt)
- [AgeGender/images/ajit_doval.jpg](AgeGender/images/ajit_doval.jpg)
- [AgeGender/images/amanda_bynes.jpg](AgeGender/images/amanda_bynes.jpg)
- [AgeGender/images/couple1.jpg](AgeGender/images/couple1.jpg)
- [AgeGender/images/eddie.jpg](AgeGender/images/eddie.jpg)
- [AgeGender/images/fanning.jpg](AgeGender/images/fanning.jpg)
- [AgeGender/images/hoffman.jpg](AgeGender/images/hoffman.jpg)
- [AgeGender/images/jolie.jpg](AgeGender/images/jolie.jpg)
- [AgeGender/images/murphy.jpg](AgeGender/images/murphy.jpg)
- [AgeGender/images/narendra_modi.jpg](AgeGender/images/narendra_modi.jpg)
- [AgeGender/opencv_face_detector.pbtxt](AgeGender/opencv_face_detector.pbtxt)
- [AgeGender/opencv_face_detector_uint8.pb](AgeGender/opencv_face_detector_uint8.pb)
- [AgeGender/sample1.jpg](AgeGender/sample1.jpg)
- [Mask-RCNN/CMakeLists.txt](Mask-RCNN/CMakeLists.txt)
- [Mask-RCNN/README.md](Mask-RCNN/README.md)
- [Mask-RCNN/cars.jpg](Mask-RCNN/cars.jpg)
- [Mask-RCNN/cars.mp4](Mask-RCNN/cars.mp4)
- [Mask-RCNN/colors.txt](Mask-RCNN/colors.txt)
- [Mask-RCNN/mask_rcnn.cpp](Mask-RCNN/mask_rcnn.cpp)
- [Mask-RCNN/mask_rcnn.out](Mask-RCNN/mask_rcnn.out)
- [Mask-RCNN/mask_rcnn.py](Mask-RCNN/mask_rcnn.py)
- [Mask-RCNN/mask_rcnn_inception_v2_coco_2018_01_28.pbtxt](Mask-RCNN/mask_rcnn_inception_v2_coco_2018_01_28.pbtxt)
- [Mask-RCNN/mscoco_labels.names](Mask-RCNN/mscoco_labels.names)
- [Plastic-Waste-Detection-with-Deep-Learning/Image_Web_Scraper.ipynb](Plastic-Waste-Detection-with-Deep-Learning/Image_Web_Scraper.ipynb)
- [Plastic-Waste-Detection-with-Deep-Learning/Model_Trainer.ipynb](Plastic-Waste-Detection-with-Deep-Learning/Model_Trainer.ipynb)
- [Plastic-Waste-Detection-with-Deep-Learning/README.md](Plastic-Waste-Detection-with-Deep-Learning/README.md)
- [Plastic-Waste-Detection-with-Deep-Learning/images/demo.gif](Plastic-Waste-Detection-with-Deep-Learning/images/demo.gif)
- [Plastic-Waste-Detection-with-Deep-Learning/images/detection.png](Plastic-Waste-Detection-with-Deep-Learning/images/detection.png)
- [Plastic-Waste-Detection-with-Deep-Learning/images/video.PNG](Plastic-Waste-Detection-with-Deep-Learning/images/video.PNG)
- [PyTorch-faster-RCNN/README.md](PyTorch-faster-RCNN/README.md)
- [RF_DETR_Segmentation_Demo/readme.md](RF_DETR_Segmentation_Demo/readme.md)

</details>



This section covers specialized object detection and segmentation architectures implemented within the LearnOpenCV repository. These implementations range from classic two-stage detectors like Faster R-CNN and Mask R-CNN to modern real-time transformer-based models like RF-DETR, as well as domain-specific applications such as age and gender classification.

## Mask R-CNN: Instance Segmentation

Mask R-CNN extends the Faster R-CNN architecture by adding a branch for predicting segmentation masks on each Region of Interest (RoI), in parallel with the existing branch for classification and bounding box regression. The repository provides both C++ and Python implementations using the OpenCV `dnn` module with models trained on the MS COCO dataset [Mask-RCNN/mask_rcnn.cpp:1-4](), [Mask-RCNN/mask_rcnn.py:1-4]().

### Implementation Logic
The pipeline involves loading a TensorFlow frozen inference graph and a text graph configuration [Mask-RCNN/mask_rcnn.py:102-106](). The model produces two outputs: `detection_out_final` (bounding boxes and classes) and `detection_masks` (pixel-level masks) [Mask-RCNN/mask_rcnn.py:172]().

*   **Pre-processing**: Frames are converted into 4D blobs using `cv.dnn.blobFromImage` [Mask-RCNN/mask_rcnn.py:166]().
*   **Post-processing**: The `postprocess` function iterates through detections, filters by `confThreshold`, and extracts the specific class mask [Mask-RCNN/mask_rcnn.py:59-93]().
*   **Visualization**: The `drawBox` function resizes the predicted mask to the bounding box dimensions and overlays it on the original frame with a specific color [Mask-RCNN/mask_rcnn.py:25-57]().

### Mask R-CNN Data Flow
```mermaid
graph TD
    A["Input Image/Video"] --> B["cv::dnn::blobFromImage"]
    B --> C["Net::forward(['detection_out_final', 'detection_masks'])"]
    C --> D["postprocess()"]
    D --> E["Filter by confThreshold (0.5)"]
    E --> F["Extract Bounding Box (left, top, right, bottom)"]
    E --> G["Extract Class Mask (NxCxHxW)"]
    F & G --> H["drawBox()"]
    H --> I["cv::resize(mask) to BBox size"]
    I --> J["Apply maskThreshold (0.3)"]
    J --> K["Overlay Color & Draw Contours"]
    K --> L["Output Result"]
```
**Sources:** [Mask-RCNN/mask_rcnn.py:15-172](), [Mask-RCNN/mask_rcnn.cpp:28-163]()

---

## RF-DETR: Real-Time Detection & Segmentation

RF-DETR (Roboflow DETR) represents the state-of-the-art in real-time instance segmentation. It utilizes a non-hierarchical DINOv2 ViT backbone and a lightweight segmentation head inspired by MaskDINO [RF_DETR_Segmentation_Demo/readme.md:13-16]().

### Model Variants
The repository supports multiple scales of RF-DETR, allowing users to trade off latency for accuracy [RF_DETR_Segmentation_Demo/readme.md:28-36]():

| Model | Class Name | Params (M) | Latency (ms) |
| :--- | :--- | :--- | :--- |
| Nano | `RFDETRSegNano` | 33.6 | 3.4 |
| Small | `RFDETRSegSmall` | 33.7 | 4.4 |
| Large | `RFDETRSegLarge` | 36.2 | 8.8 |
| 2XLarge | `RFDETRSeg2XLarge` | 38.6 | 21.8 |

**Sources:** [RF_DETR_Segmentation_Demo/readme.md:28-36]()

---

## Age and Gender Classification

The age and gender classification system uses a multi-stage pipeline: first detecting faces, then passing the cropped face regions into specialized classification networks [AgeGender/AgeGender.py:87-107]().

### System Architecture
The implementation relies on three distinct models:
1.  **Face Detector**: A Caffe-based or TensorFlow-based detector to locate faces [AgeGender/AgeGender.cpp:53-54]().
2.  **Age Net**: Classifies the face into one of 8 age brackets (e.g., 0-2, 4-6, 25-32) [AgeGender/AgeGender.py:47]().
3.  **Gender Net**: Classifies the face as "Male" or "Female" [AgeGender/AgeGender.py:48]().

### Code-to-System Mapping
The following diagram maps the high-level logic to the primary functions and variables in `AgeGender.cpp` and `AgeGender.py`.

```mermaid
graph LR
    subgraph "Face Detection Stage"
        FaceNet["faceNet (cv::dnn::Net)"]
        GetBox["getFaceBox()"]
    end

    subgraph "Classification Stage"
        AgeNet["ageNet (cv::dnn::Net)"]
        GenNet["genderNet (cv::dnn::Net)"]
        Blob["cv::dnn::blobFromImage(face, ...)"]
    end

    Input["Input Frame"] --> GetBox
    FaceNet --> GetBox
    GetBox --> BBoxes["bboxes (vector<int>)"]
    BBoxes --> Crop["Crop ROI with padding (20px)"]
    Crop --> Blob
    Blob --> AgeNet
    Blob --> GenNet
    AgeNet --> AgePred["agePreds (argmax)"]
    GenNet --> GenPred["genderPreds (argmax)"]
    AgePred & GenPred --> Output["cv::putText(label)"]
```
**Sources:** [AgeGender/AgeGender.cpp:12-187](), [AgeGender/AgeGender.py:7-113]()

---

## Faster R-CNN Object Detection

Faster R-CNN is a two-stage detector consisting of a Region Proposal Network (RPN) and a Fast R-CNN detector. The repository includes a PyTorch-based implementation for high-accuracy object detection [PyTorch-faster-RCNN/README.md:1-4]().

### Key Components
*   **RPN**: Generates object proposals.
*   **ROI Pooling**: Extracts features for each proposal.
*   **Classifier**: Predicts the final class and refines the bounding box.

**Sources:** [PyTorch-faster-RCNN/README.md:1-9]()

---

## Specialized Applications: Plastic Waste Detection

The repository demonstrates the application of deep learning detectors to environmental challenges, specifically plastic waste detection [Plastic-Waste-Detection-with-Deep-Learning/README.md:1-3](). This implementation covers the entire lifecycle:
*   **Data Acquisition**: Web scraping and annotation tools [Plastic-Waste-Detection-with-Deep-Learning/README.md:20-21]().
*   **Training**: Notebooks for training custom detectors on waste datasets [Plastic-Waste-Detection-with-Deep-Learning/README.md:23-24]().

**Sources:** [Plastic-Waste-Detection-with-Deep-Learning/README.md:1-27]()

## Summary of Detection Architectures

| Architecture | Primary Use Case | Library Backend |
| :--- | :--- | :--- |
| **Mask R-CNN** | Instance Segmentation | OpenCV DNN (TensorFlow) |
| **Faster R-CNN** | High-Accuracy Detection | PyTorch |
| **RF-DETR** | Real-Time Segmentation | `rfdetr` / PyTorch |
| **Age/Gender** | Attribute Classification | OpenCV DNN (Caffe) |

**Sources:** [Mask-RCNN/mask_rcnn.py:106](), [RF_DETR_Segmentation_Demo/readme.md:49](), [AgeGender/AgeGender.cpp:96-98]()

---

# Page: Human Pose & Motion Analysis

# Human Pose & Motion Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HandPose/CMakeLists.txt](HandPose/CMakeLists.txt)
- [HandPose/README.md](HandPose/README.md)
- [HandPose/asl.mp4](HandPose/asl.mp4)
- [HandPose/front-back.jpg](HandPose/front-back.jpg)
- [HandPose/getModels.sh](HandPose/getModels.sh)
- [HandPose/hand.jpg](HandPose/hand.jpg)
- [HandPose/hand/pose_deploy.prototxt](HandPose/hand/pose_deploy.prototxt)
- [HandPose/handPose-Notebook.ipynb](HandPose/handPose-Notebook.ipynb)
- [HandPose/handPoseImage.cpp](HandPose/handPoseImage.cpp)
- [HandPose/handPoseImage.py](HandPose/handPoseImage.py)
- [HandPose/handPoseVideo.cpp](HandPose/handPoseVideo.cpp)
- [HandPose/handPoseVideo.py](HandPose/handPoseVideo.py)
- [HandPose/right-frontal.jpg](HandPose/right-frontal.jpg)
- [OpenPose-Multi-Person/.gitignore](OpenPose-Multi-Person/.gitignore)
- [OpenPose-Multi-Person/CMakeLists.txt](OpenPose-Multi-Person/CMakeLists.txt)
- [OpenPose-Multi-Person/getModels.sh](OpenPose-Multi-Person/getModels.sh)
- [OpenPose-Multi-Person/group.jpg](OpenPose-Multi-Person/group.jpg)
- [OpenPose-Multi-Person/multi-person-openpose.cpp](OpenPose-Multi-Person/multi-person-openpose.cpp)
- [OpenPose-Multi-Person/multi-person-openpose.ipynb](OpenPose-Multi-Person/multi-person-openpose.ipynb)
- [OpenPose-Multi-Person/multi-person-openpose.py](OpenPose-Multi-Person/multi-person-openpose.py)
- [OpenPose-Multi-Person/pose-estimation-paf-equation.png](OpenPose-Multi-Person/pose-estimation-paf-equation.png)
- [OpenPose-Multi-Person/pose/coco/pose_deploy_linevec.prototxt](OpenPose-Multi-Person/pose/coco/pose_deploy_linevec.prototxt)
- [PyTorch-Keypoint-RCNN/README.md](PyTorch-Keypoint-RCNN/README.md)
- [PyTorch-Keypoint-RCNN/output/keypoints-img.jpg](PyTorch-Keypoint-RCNN/output/keypoints-img.jpg)
- [PyTorch-Keypoint-RCNN/output/skeleton-img.jpg](PyTorch-Keypoint-RCNN/output/skeleton-img.jpg)
- [PyTorch-Keypoint-RCNN/requirements.txt](PyTorch-Keypoint-RCNN/requirements.txt)
- [PyTorch-Keypoint-RCNN/run_pose_estimation.ipynb](PyTorch-Keypoint-RCNN/run_pose_estimation.ipynb)
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py](PyTorch-Keypoint-RCNN/run_pose_estimation.py)

</details>



This document provides a technical overview of the human pose and motion analysis systems implemented in the LearnOpenCV repository. It covers pose estimation frameworks, hand keypoint detection, multi-person pose detection, posture analysis, and human activity recognition. For information about specific object detection techniques, see [Object Detection & Recognition](#2).

## Purpose and Scope

Human pose estimation is the computer vision task of localizing key anatomical joints (keypoints) on human bodies in images or video frames. The LearnOpenCV repository implements several approaches to human pose analysis:

1.  **Keypoint detection** for full body pose estimation.
2.  **Specialized hand keypoint detection** for gesture analysis.
3.  **Multi-person pose detection** using Part Affinity Fields (PAF).
4.  **Posture analysis** for ergonomic applications.
5.  **Human activity recognition** in video sequences.

These implementations serve as educational resources demonstrating how to integrate state-of-the-art pose estimation models into practical applications.

## Pose Estimation Architectures

The repository includes several key pose estimation architectures, each with different strengths and use cases.

**High-Level Pose Estimation Workflow**
```mermaid
flowchart TD
    subgraph "Pose Estimation Approaches"
        direction TB
        TopDown["Top-Down Approach"] --> DetectPerson["1. Detect Person Bounding Boxes"]
        DetectPerson --> CropRegion["2. Crop Person Regions"]
        CropRegion --> EstimatePose["3. Estimate Pose per Region"]
        
        BottomUp["Bottom-Up Approach"] --> DetectKeypoints["1. Detect All Keypoints"]
        DetectKeypoints --> PAF["2. Compute Part Affinity Fields"]
        PAF --> AssignPersons["3. Group Keypoints by Person"]
        
        Single["Single-Stage Approach"] --> DirectRegression["Direct Regression of All\nKeypoints in One Pass"]
    end

    subgraph "Code Implementations"
        direction TB
        KeypointRCNN["run_keypoint_rcnn.py\n(PyTorch)"] -.-> TopDown
        OpenPose["multi-person-openpose.py\n(Multi-Person)"] -.-> BottomUp
        MediaPipe["MediaPipe Pose\n(Posture Analysis)"] -.-> Single
        HandPose["handPoseImage.py\n(Specialized)"] -.-> TopDown
    end
```
Sources: [PyTorch-Keypoint-RCNN/README.md:14-24](), [OpenPose-Multi-Person/multi-person-openpose.py:171-180](), [HandPose/handPoseImage.py:6-10]()

## Keypoint Representation and Terminology

Various keypoint schemas are used across the implementations:

**Anatomical Keypoint Schemas**
```mermaid
flowchart TD
    subgraph "Human Body Keypoint Schemas"
        COCO["keypointsMapping (18 Keypoints)"] --> Nose["'Nose'"]
        COCO --> Eyes["'L-Eye', 'R-Eye'"]
        COCO --> Ears["'L-Ear', 'R-Ear'"]
        COCO --> Shoulders["'L-Sho', 'R-Sho'"]
        COCO --> Elbows["'L-Elb', 'R-Elb'"]
        COCO --> Wrists["'L-Wr', 'R-Wr'"]
        COCO --> Hips["'L-Hip', 'R-Hip'"]
        COCO --> Knees["'L-Knee', 'R-Knee'"]
        COCO --> Ankles["'L-Ank', 'R-Ank'"]
        
        HandSchema["nPoints (22 Keypoints)"] --> Wrist["Wrist (Point 0)"]
        HandSchema --> Thumb["Thumb (Points 1-4)"]
        HandSchema --> IndexFinger["Index (Points 5-8)"]
        HandSchema --> MiddleFinger["Middle (Points 9-12)"]
        HandSchema --> RingFinger["Ring (Points 13-16)"]
        HandSchema --> LittleFinger["Little (Points 17-20)"]
    end
```
Sources: [OpenPose-Multi-Person/multi-person-openpose.py:21-21](), [HandPose/handPoseImage.py:8-9](), [PyTorch-Keypoint-RCNN/run_pose_estimation.py:17-18]()

## Keypoint RCNN for Pose Estimation (#3.1)

PyTorch's Keypoint RCNN implementation uses a Region-based Convolutional Neural Network with a dedicated keypoint head. It utilizes the `keypointrcnn_resnet50_fpn` class [PyTorch-Keypoint-RCNN/run_pose_estimation.py:11-11]() for inference.

Key features:
- **Pre-trained Backbone**: Uses ResNet-50 with Feature Pyramid Network (FPN) [PyTorch-Keypoint-RCNN/run_pose_estimation.py:11-11]().
- **COCO Schema**: Detects 17 standard keypoints [PyTorch-Keypoint-RCNN/run_pose_estimation.py:17-18]().
- **Visualization**: Functions like `draw_skeleton_per_person` [PyTorch-Keypoint-RCNN/run_pose_estimation.py:101-133]() map keypoints to limbs using a defined hierarchy [PyTorch-Keypoint-RCNN/run_pose_estimation.py:74-93]().

For details, see [Keypoint RCNN for Pose Estimation](#3.1).

## Hand Pose Detection (#3.2)

The HandPose implementation provides specialized detection of hand keypoints using a pre-trained Caffe model (`pose_iter_102000.caffemodel`) through OpenCV's DNN module [HandPose/handPoseImage.py:7-10]().

- **Model**: Loads via `cv2.dnn.readNetFromCaffe` [HandPose/handPoseImage.py:10-10]().
- **Pairs**: Defines 20 `POSE_PAIRS` to represent the skeletal structure of the hand [HandPose/handPoseImage.py:9-9]().
- **Processing**: Supports both static images [HandPose/handPoseImage.py:12-12]() and video streams [HandPose/handPoseVideo.py:14-15]().

For details, see [Hand Pose Detection](#3.2).

## OpenPose for Multi-Person Detection (#3.3)

OpenPose provides a bottom-up approach for multi-person pose estimation, utilizing Part Affinity Fields (PAFs) to associate detected keypoints with specific individuals.

- **Pipeline**:
    1.  `getKeypoints()`: Extracts local maxima from confidence maps using `cv2.findContours` [OpenPose-Multi-Person/multi-person-openpose.py:40-58]().
    2.  `getValidPairs()`: Uses PAF scores and dot products to validate connections between joints [OpenPose-Multi-Person/multi-person-openpose.py:62-131]().
    3.  `getPersonwiseKeypoints()`: Groups validated limbs into individual person skeletons [OpenPose-Multi-Person/multi-person-openpose.py:137-168]().
- **Parity**: Implementations are provided in both Python [OpenPose-Multi-Person/multi-person-openpose.py]() and C++ [OpenPose-Multi-Person/multi-person-openpose.cpp]().

For details, see [OpenPose for Multi-Person Detection](#3.3).

## Posture Analysis with MediaPipe (#3.4)

The posture analysis system leverages MediaPipe Pose for detecting key anatomical landmarks to assess human posture in real-time.

- **Landmarks**: Uses the standard 33 body landmarks provided by the MediaPipe BlazePose model.
- **Analysis**: Calculates angles (e.g., neck-to-shoulder) to determine if a user is slouching or maintaining proper ergonomics.
- **Applications**: Real-time video processing with visual alerts for poor posture.

For details, see [Posture Analysis with MediaPipe](#3.4).

## Video Classification & Activity Recognition (#3.5)

This system extends pose analysis to understand human activities over time sequences using deep learning architectures.

- **Temporal Modeling**: Uses LSTM-based models or 3D CNNs to capture motion patterns across video frames.
- **Datasets**: Often trained on the UCF50 or similar activity recognition datasets.
- **Inference**: Combines spatial features (from individual frames) and temporal features (across frames) to classify actions like "walking" or "running".

For details, see [Video Classification & Activity Recognition](#3.5).

## Comparison of Pose Estimation Methods

| Method | Framework | Approach | Primary Use Case |
| :--- | :--- | :--- | :--- |
| **Keypoint RCNN** | PyTorch | Top-down | High-accuracy single/few person pose [PyTorch-Keypoint-RCNN/run_pose_estimation.py:11-13]() |
| **OpenPose** | OpenCV DNN | Bottom-up | Crowded scenes with multiple persons [OpenPose-Multi-Person/multi-person-openpose.py:62-62]() |
| **HandPose** | OpenCV DNN | Specialized | Detailed finger/hand tracking [HandPose/handPoseImage.py:8-10]() |
| **MediaPipe** | MediaPipe | Single-stage | Real-time mobile/web posture analysis |

Sources: [PyTorch-Keypoint-RCNN/README.md](), [OpenPose-Multi-Person/multi-person-openpose.py](), [HandPose/handPoseImage.py]()

---

# Page: Keypoint RCNN for Pose Estimation

# Keypoint RCNN for Pose Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PyTorch-Keypoint-RCNN/README.md](PyTorch-Keypoint-RCNN/README.md)
- [PyTorch-Keypoint-RCNN/output/keypoints-img.jpg](PyTorch-Keypoint-RCNN/output/keypoints-img.jpg)
- [PyTorch-Keypoint-RCNN/output/skeleton-img.jpg](PyTorch-Keypoint-RCNN/output/skeleton-img.jpg)
- [PyTorch-Keypoint-RCNN/requirements.txt](PyTorch-Keypoint-RCNN/requirements.txt)
- [PyTorch-Keypoint-RCNN/run_pose_estimation.ipynb](PyTorch-Keypoint-RCNN/run_pose_estimation.ipynb)
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py](PyTorch-Keypoint-RCNN/run_pose_estimation.py)

</details>



This document details the implementation of human pose estimation using PyTorch's Keypoint RCNN model in the LearnOpenCV repository. The system detects human figures in images, identifies their body keypoints (joints), and visualizes these keypoints as a skeletal representation.

For related human pose estimation approaches, see:
- [Hand Pose Detection](#3.2)
- [OpenPose for Multi-Person Detection](#3.3)
- [Posture Analysis with MediaPipe](#3.4)

## System Architecture

The pose estimation pipeline transitions from raw image data to a structured dictionary of tensors containing spatial coordinates and confidence scores.

**Data Flow: Image to Pose Tensors**
```mermaid
graph TD
    Input["cv2.imread()"] --> Pre["T.ToTensor()"]
    Pre --> Model["keypointrcnn_resnet50_fpn"]
    Model --> Dict["Output Dictionary"]
    
    subgraph "Tensor Entities"
    Dict --> B["boxes: [N, 4]"]
    Dict --> S["scores: [N]"]
    Dict --> K["keypoints: [N, 17, 3]"]
    Dict --> KS["keypoints_scores: [N, 17]"]
    end
    
    K --> DrawK["draw_keypoints_per_person()"]
    KS --> DrawK
    S --> DrawK
    
    K --> DrawS["draw_skeleton_per_person()"]
    KS --> DrawS
    S --> DrawS
```

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:10-38]()
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:137-142]()

The implementation uses PyTorch's pre-trained Keypoint RCNN model with a ResNet-50 backbone and Feature Pyramid Network (FPN). The model is configured in evaluation mode for inference.

## Model Configuration

The Keypoint RCNN model is initialized with pre-trained weights from the COCO dataset using the `torchvision` library:

```python
model = torchvision.models.detection.keypointrcnn_resnet50_fpn(pretrained=True)
model.eval()
```

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:10-13]()

## Keypoints and Skeleton Structure

### Keypoint Definitions

The implementation defines 17 keypoints for human pose, mapping indices to specific body parts:

| Index | Keypoint | Description |
|-------|----------|-------------|
| 0 | nose | Center of the nose |
| 1 | left_eye | Left eye |
| 2 | right_eye | Right eye |
| 3 | left_ear | Left ear |
| 4 | right_ear | Right ear |
| 5 | left_shoulder | Left shoulder joint |
| 6 | right_shoulder | Right shoulder joint |
| 7 | left_elbow | Left elbow joint |
| 8 | right_elbow | Right elbow joint |
| 9 | left_wrist | Left wrist joint |
| 10 | right_wrist | Right wrist joint |
| 11 | left_hip | Left hip joint |
| 12 | right_hip | Right hip joint |
| 13 | left_knee | Left knee joint |
| 14 | right_knee | Right knee joint |
| 15 | left_ankle | Left ankle joint |
| 16 | right_ankle | Right ankle joint |

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:17-18]()

### Skeleton Structure (Limbs)

The skeleton is formed by connecting related keypoints with lines, defined in the `get_limbs_from_keypoints()` function. This function creates a list of pairs where each pair contains the indices of the connected keypoints.

**Code Entity Mapping: Limbs to Indices**
```mermaid
graph LR
    subgraph "get_limbs_from_keypoints()"
        L1["Limb 1"] --- N["nose (0)"]
        L1 --- RE["right_eye (2)"]
        L2["Limb 2"] --- RE
        L2 --- REar["right_ear (4)"]
        L3["Limb 5"] --- RS["right_shoulder (6)"]
        L3 --- RElb["right_elbow (8)"]
        L4["Limb 6"] --- RElb
        L4 --- RW["right_wrist (10)"]
    end
```

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:74-93]()

## Detailed Processing Pipeline

The inference script `run_pose_estimation.py` follows a sequential flow from image loading to visualization export.

**Execution Flow**
```mermaid
graph TB
    subgraph "Image Loading [run_pose_estimation.py:27-33]"
        img["cv2.imread('./images/image_1.jpg')"]
        transform["T.Compose([T.ToTensor()])"]
        tensor["img_tensor = transform(img)"]
    end
    
    subgraph "Model Inference [run_pose_estimation.py:10-37]"
        model["keypointrcnn_resnet50_fpn"]
        eval["model.eval()"]
        output["output = model([img_tensor])[0]"]
    end
    
    subgraph "Visualization [run_pose_estimation.py:137-142]"
        draw_k["draw_keypoints_per_person()"]
        draw_s["draw_skeleton_per_person()"]
        write_k["cv2.imwrite('output/keypoints-img.jpg')"]
        write_s["cv2.imwrite('output/skeleton-img.jpg')"]
    end
    
    img --> transform --> tensor --> output
    output --> draw_k --> write_k
    output --> draw_s --> write_s
```

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:27-37]()
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:137-142]()

## Visualization Functions

### Drawing Keypoints

The `draw_keypoints_per_person()` function iterates through every person detected by the model. It filters detections based on a `conf_threshold` (default 0.9) and individual keypoint scores based on a `keypoint_threshold` (default 2).

- **Coloring**: Uses `matplotlib.pyplot.get_cmap('rainbow')` to assign distinct colors based on `person_id`.
- **Drawing**: Utilizes `cv2.circle` with a radius of 30 to mark joints.

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:42-68]()

### Drawing Skeleton

The `draw_skeleton_per_person()` function visualizes the connectivity between joints. It calculates a `limb_score` as the minimum score of the two keypoints forming the limb.

- **Logic**: For each limb defined in `limbs`, it retrieves the coordinates from the `keypoints` tensor and draws a line if the `limb_score` exceeds the threshold.
- **Drawing**: Utilizes `cv2.line` with a thickness of 25.

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:101-133]()

## Model Output Structure

The Keypoint RCNN model returns a list of dictionaries. For a single image input, the first element `output` contains:

| Key | Type | Description |
|-----|------|-------------|
| `boxes` | Tensor | [N, 4] Bounding boxes (x1, y1, x2, y2) |
| `labels` | Tensor | [N] Class labels (1 for human) |
| `scores` | Tensor | [N] Confidence score for each person detection |
| `keypoints` | Tensor | [N, 17, 3] (x, y, visibility) for 17 keypoints |
| `keypoints_scores` | Tensor | [N, 17] Confidence score for each keypoint |

Sources:
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:37]()
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:137-141]()

## Usage Guide

### Dependencies

The environment requires PyTorch, Torchvision, and OpenCV.

```text
torch
torchvision
opencv-contrib-python
numpy
matplotlib
```

Sources:
- [PyTorch-Keypoint-RCNN/requirements.txt:1-5]()

### Execution

To run the inference script:
```bash
python run_pose_estimation.py
```
This script processes the default image at `./images/image_1.jpg` and saves the results to the `output/` directory.

Sources:
- [PyTorch-Keypoint-RCNN/README.md:28-31]()
- [PyTorch-Keypoint-RCNN/run_pose_estimation.py:28-29]()

---

# Page: Hand Pose Detection

# Hand Pose Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [HandPose/CMakeLists.txt](HandPose/CMakeLists.txt)
- [HandPose/README.md](HandPose/README.md)
- [HandPose/asl.mp4](HandPose/asl.mp4)
- [HandPose/front-back.jpg](HandPose/front-back.jpg)
- [HandPose/getModels.sh](HandPose/getModels.sh)
- [HandPose/hand.jpg](HandPose/hand.jpg)
- [HandPose/hand/pose_deploy.prototxt](HandPose/hand/pose_deploy.prototxt)
- [HandPose/handPose-Notebook.ipynb](HandPose/handPose-Notebook.ipynb)
- [HandPose/handPoseImage.cpp](HandPose/handPoseImage.cpp)
- [HandPose/handPoseImage.py](HandPose/handPoseImage.py)
- [HandPose/handPoseVideo.cpp](HandPose/handPoseVideo.cpp)
- [HandPose/handPoseVideo.py](HandPose/handPoseVideo.py)
- [HandPose/right-frontal.jpg](HandPose/right-frontal.jpg)

</details>



## Purpose and Scope

This document describes the Hand Pose Detection system implemented in the LearnOpenCV repository. The system detects and visualizes keypoints on human hands in both images and video streams using deep learning techniques. It identifies 22 keypoints (numbered 0-21) on a hand and connects them to create a skeletal representation.

For full body pose estimation, refer to [Keypoint RCNN for Pose Estimation](3.1), and for multi-person detection, see [OpenPose for Multi-Person Detection](3.3).

## System Overview

The Hand Pose Detection system uses a pre-trained Caffe model loaded through OpenCV's Deep Neural Network (DNN) module. The implementation is available in both Python and C++, supporting both images and video processing.

### Processing Pipeline

```mermaid
graph TD
    A["Input Image/Video"] --> B["cv2.dnn.blobFromImage (Preprocessing)"]
    B --> C["net.forward() (Inference)"]
    C --> D["probMap (Probability Maps)"]
    D --> E["cv2.minMaxLoc (Keypoint Extraction)"]
    E --> F["POSE_PAIRS (Skeleton Construction)"]
    F --> G["cv2.imshow / cv2.VideoWriter"]
```

Sources: [HandPose/handPoseImage.py:20-59](), [HandPose/handPoseVideo.py:39-76]()

### Hand Keypoint Structure

The 22 keypoints and their connections form a hand skeleton according to the `POSE_PAIRS` definition:

```mermaid
graph TD
    Base["Base (0)"] --> Thumb1["Thumb1 (1)"]
    Thumb1 --> Thumb2["Thumb2 (2)"]
    Thumb2 --> Thumb3["Thumb3 (3)"]
    Thumb3 --> Thumb4["Thumb4 (4)"]
    
    Base --> Index1["Index1 (5)"]
    Index1 --> Index2["Index2 (6)"]
    Index2 --> Index3["Index3 (7)"]
    Index3 --> Index4["Index4 (8)"]
    
    Base --> Middle1["Middle1 (9)"]
    Middle1 --> Middle2["Middle2 (10)"]
    Middle2 --> Middle3["Middle3 (11)"]
    Middle3 --> Middle4["Middle4 (12)"]
    
    Base --> Ring1["Ring1 (13)"]
    Ring1 --> Ring2["Ring2 (14)"]
    Ring2 --> Ring3["Ring3 (15)"]
    Ring3 --> Ring4["Ring4 (16)"]
    
    Base --> Pinky1["Pinky1 (17)"]
    Pinky1 --> Pinky2["Pinky2 (18)"]
    Pinky2 --> Pinky3["Pinky3 (19)"]
    Pinky3 --> Pinky4["Pinky4 (20)"]
```

Sources: [HandPose/handPoseImage.py:9](), [HandPose/handPoseVideo.py:9](), [HandPose/handPoseImage.cpp:11-18](), [HandPose/handPoseVideo.cpp:11-17]()

## Components

### Required Model Files

The system requires two model files:

- `pose_deploy.prototxt`: Defines the Caffe model architecture [HandPose/hand/pose_deploy.prototxt:1-5]()
- `pose_iter_102000.caffemodel`: Contains the pre-trained weights [HandPose/handPoseImage.py:7]()

These files can be downloaded automatically using the provided `getModels.sh` script.

Sources: [HandPose/getModels.sh:3-9]()

### Implementation Files

| File | Purpose |
|------|---------|
| `handPoseImage.py` | Python implementation for static image processing |
| `handPoseVideo.py` | Python implementation for video stream processing |
| `handPoseImage.cpp` | C++ implementation for static image processing |
| `handPoseVideo.cpp` | C++ implementation for video stream processing |

### System Architecture

```mermaid
graph TD
    subgraph "Input Source Entity"
        IMG["imread('right-frontal.jpg')"]
        VID["VideoCapture('asl.mp4')"]
    end

    subgraph "Inference Engine"
        NET["cv2.dnn.readNetFromCaffe"]
        PROTO["pose_deploy.prototxt"]
        WEIGHTS["pose_iter_102000.caffemodel"]
    end

    IMG --> NET
    VID --> NET
    PROTO --> NET
    WEIGHTS --> NET

    subgraph "Post-Processing Logic"
        PMAP["probMap = output[0, i, :, :]"]
        MML["cv2.minMaxLoc"]
        DRAWSK["cv2.line(frame, points[partA], points[partB])"]
    end

    NET --> PMAP
    PMAP --> MML
    MML --> DRAWSK
```

Sources: [HandPose/handPoseImage.py:6-60](), [HandPose/handPoseVideo.py:6-82](), [HandPose/handPoseImage.cpp:20-101](), [HandPose/handPoseVideo.cpp:19-105]()

## Implementation Details

### Model Loading and Setup

The system loads the pre-trained Caffe model using the `cv2.dnn.readNetFromCaffe` function:

```python
# File paths to model definition and weights
protoFile = "hand/pose_deploy.prototxt"
weightsFile = "hand/pose_iter_102000.caffemodel"

# Load the model
net = cv2.dnn.readNetFromCaffe(protoFile, weightsFile)
```

Sources: [HandPose/handPoseImage.py:6-10](), [HandPose/handPoseVideo.py:6-28](), [HandPose/handPoseImage.cpp:20-51](), [HandPose/handPoseVideo.cpp:19-47]()

### Image Preprocessing

The input image is preprocessed into a blob for the neural network. The `inHeight` is fixed at 368, and `inWidth` is calculated to maintain the aspect ratio while being a multiple of 8:

```python
# Calculate aspect ratio and determine input dimensions
aspect_ratio = frameWidth/frameHeight
inHeight = 368
inWidth = int(((aspect_ratio*inHeight)*8)//8)

# Create input blob from image
inpBlob = cv2.dnn.blobFromImage(frame, 1.0 / 255, (inWidth, inHeight), (0, 0, 0), swapRB=False, crop=False)
net.setInput(inpBlob)
```

Sources: [HandPose/handPoseImage.py:22-26](), [HandPose/handPoseVideo.py:23-42](), [HandPose/handPoseImage.cpp:44-55](), [HandPose/handPoseVideo.cpp:39-58]()

### Neural Network Inference and Keypoint Detection

The model performs a forward pass to produce confidence maps. Each map is resized back to the original frame size to extract the global maximum:

```python
# Forward pass through the network
output = net.forward()

# Process each keypoint (nPoints = 22)
for i in range(nPoints):
    # Get probability map for the current keypoint
    probMap = output[0, i, :, :]
    probMap = cv2.resize(probMap, (frameWidth, frameHeight))
    
    # Find global maxima of the probability map
    minVal, prob, minLoc, point = cv2.minMaxLoc(probMap)
    
    # If confidence is high enough, add the point
    if prob > threshold:
        points.append((int(point[0]), int(point[1])))
    else:
        points.append(None)
```

Sources: [HandPose/handPoseImage.py:28-49](), [HandPose/handPoseVideo.py:44-66](), [HandPose/handPoseImage.cpp:57-80](), [HandPose/handPoseVideo.cpp:60-83]()

### Skeleton Visualization

The detected keypoints are connected to form a hand skeleton using the `POSE_PAIRS` array:

```python
# Draw skeleton by connecting keypoints according to POSE_PAIRS
for pair in POSE_PAIRS:
    partA = pair[0]
    partB = pair[1]
    
    if points[partA] and points[partB]:
        cv2.line(frame, points[partA], points[partB], (0, 255, 255), 2)
        cv2.circle(frame, points[partA], 8, (0, 0, 255), thickness=-1)
        cv2.circle(frame, points[partB], 8, (0, 0, 255), thickness=-1)
```

Sources: [HandPose/handPoseImage.py:52-59](), [HandPose/handPoseVideo.py:69-76](), [HandPose/handPoseImage.cpp:82-96](), [HandPose/handPoseVideo.cpp:85-99]()

## Usage

### Prerequisites

1. OpenCV library with DNN module support.
2. Downloaded model files (via `getModels.sh`).

### Running the Examples

#### Python

```bash
# For static image processing
python handPoseImage.py

# For video processing
python handPoseVideo.py
```

#### C++

```bash
# Compile the code
cmake .
make

# For static image processing
./handPoseImage

# For video processing
./handPoseVideo
```

Sources: [HandPose/README.md:12-27]()

## Confidence Thresholds

The system uses confidence thresholds to filter out noise in the probability maps:

- **Image Implementation**: Default threshold is `0.1` [HandPose/handPoseImage.py:18]().
- **Video Implementation**: Default threshold is `0.2` [HandPose/handPoseVideo.py:11]().
- **C++ Implementation**: Default threshold is `0.01` [HandPose/handPoseImage.cpp:37](), [HandPose/handPoseVideo.cpp:26]().

## Performance Considerations

The system includes timing measurements to track inference performance using `time.time()` in Python and `cv::getTickCount()` in C++:

```python
t = time.time()
output = net.forward()
print("time taken by network : {:.3f}".format(time.time() - t))
```

Sources: [HandPose/handPoseImage.py:20-29](), [HandPose/handPoseVideo.py:32-46](), [HandPose/handPoseImage.cpp:50-98](), [HandPose/handPoseVideo.cpp:52-102]()

For optimal performance:
1. Ensure the input source resolution is balanced with `inHeight` (368).
2. For video, `cv2.VideoWriter` is used to save results to `output.avi` [HandPose/handPoseVideo.py:26-92]().

---

# Page: OpenPose for Multi-Person Detection

# OpenPose for Multi-Person Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [OpenPose-Multi-Person/.gitignore](OpenPose-Multi-Person/.gitignore)
- [OpenPose-Multi-Person/CMakeLists.txt](OpenPose-Multi-Person/CMakeLists.txt)
- [OpenPose-Multi-Person/getModels.sh](OpenPose-Multi-Person/getModels.sh)
- [OpenPose-Multi-Person/group.jpg](OpenPose-Multi-Person/group.jpg)
- [OpenPose-Multi-Person/multi-person-openpose.cpp](OpenPose-Multi-Person/multi-person-openpose.cpp)
- [OpenPose-Multi-Person/multi-person-openpose.ipynb](OpenPose-Multi-Person/multi-person-openpose.ipynb)
- [OpenPose-Multi-Person/multi-person-openpose.py](OpenPose-Multi-Person/multi-person-openpose.py)
- [OpenPose-Multi-Person/pose-estimation-paf-equation.png](OpenPose-Multi-Person/pose-estimation-paf-equation.png)
- [OpenPose-Multi-Person/pose/coco/pose_deploy_linevec.prototxt](OpenPose-Multi-Person/pose/coco/pose_deploy_linevec.prototxt)
- [OpenPose/CMakeLists.txt](OpenPose/CMakeLists.txt)
- [OpenPose/OpenPoseImage.cpp](OpenPose/OpenPoseImage.cpp)
- [OpenPose/OpenPoseImage.py](OpenPose/OpenPoseImage.py)
- [OpenPose/OpenPoseVideo.cpp](OpenPose/OpenPoseVideo.cpp)
- [OpenPose/OpenPoseVideo.py](OpenPose/OpenPoseVideo.py)
- [OpenPose/OpenPose_Notebook.ipynb](OpenPose/OpenPose_Notebook.ipynb)
- [OpenPose/getModels.sh](OpenPose/getModels.sh)

</details>



This documentation provides a detailed explanation of the OpenPose implementation for multi-person pose detection in the LearnOpenCV repository. This system detects multiple people in images or videos and identifies their body keypoints (such as joints and facial features), allowing for precise human pose estimation.

## Overview

OpenPose uses a bottom-up approach for pose detection. Instead of first detecting people and then finding their keypoints (top-down), OpenPose detects all keypoints in an image and then associates them to form complete skeletons for each person. This makes it particularly efficient for scenes with multiple people.

### Natural Language to Code Entity Space: System Overview
The following diagram maps high-level detection steps to specific functions and data structures within the implementation.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        Input["Input Image/Video"]
        Infer["Model Inference"]
        FindKP["Keypoint Localization"]
        Connect["Limb Association (PAF)"]
        Group["Person Assembly"]
    end

    subgraph "Code Entity Space"
        image1["image1 (cv2.imread)"]
        net["cv2.dnn.readNetFromCaffe"]
        getKeypoints["getKeypoints() function"]
        getValidPairs["getValidPairs() function"]
        getPersonwiseKeypoints["getPersonwiseKeypoints() function"]
        POSE_PAIRS["POSE_PAIRS constant"]
        mapIdx["mapIdx constant"]
    end

    Input --> image1
    image1 --> net
    net --> getKeypoints
    getKeypoints --> getValidPairs
    getValidPairs -.-> mapIdx
    getValidPairs -.-> POSE_PAIRS
    getValidPairs --> getPersonwiseKeypoints
```
Sources: [OpenPose-Multi-Person/multi-person-openpose.py:15-168](), [OpenPose-Multi-Person/multi-person-openpose.cpp:104-313]()

## Key Components

### 1. Model Architecture and Files

The implementation primarily uses a pre-trained Caffe model (COCO or MPI) with two main files:
- `pose_deploy_linevec.prototxt`: Network architecture definition [OpenPose-Multi-Person/multi-person-openpose.py:17]()
- `pose_iter_440000.caffemodel`: Pre-trained weights [OpenPose-Multi-Person/multi-person-openpose.py:18]()

These files are downloaded using `getModels.sh`, which fetches the weights from remote storage [OpenPose-Multi-Person/getModels.sh:1-7]().

### 2. Keypoint Representation

The COCO model detects 18 keypoints for each person, mapped in `keypointsMapping` [OpenPose-Multi-Person/multi-person-openpose.py:21]().

| Index | Keypoint      | Index | Keypoint      |
|-------|---------------|-------|---------------|
| 0     | Nose          | 9     | Right Knee    |
| 1     | Neck          | 10    | Right Ankle   |
| 2     | Right Shoulder| 11    | Left Hip      |
| 3     | Right Elbow   | 12    | Left Knee     |
| 4     | Right Wrist   | 13    | Left Ankle    |
| 5     | Left Shoulder | 14    | Right Eye     |
| 6     | Left Elbow    | 15    | Left Eye      |
| 7     | Left Wrist    | 16    | Right Ear     |
| 8     | Right Hip     | 17    | Left Ear      |

Connections between keypoints are defined by the `POSE_PAIRS` array [OpenPose-Multi-Person/multi-person-openpose.py:23-26](). The `mapIdx` array links these pairs to specific Part Affinity Field (PAF) channels in the network output [OpenPose-Multi-Person/multi-person-openpose.py:30-33]().

Sources: [OpenPose-Multi-Person/multi-person-openpose.py:20-33](), [OpenPose-Multi-Person/multi-person-openpose.cpp:81-102]()

## Implementation Details

### 1. Model Initialization

The system loads a pre-trained Caffe model and configures the `cv2.dnn` backend. Users can specify the execution `device` (CPU or GPU) via command line arguments [OpenPose-Multi-Person/multi-person-openpose.py:7-11]().

```python
net = cv2.dnn.readNetFromCaffe(protoFile, weightsFile)

if args.device == "cpu":
    net.setPreferableBackend(cv2.dnn.DNN_TARGET_CPU)
elif args.device == "gpu":
    net.setPreferableBackend(cv2.dnn.DNN_BACKEND_CUDA)
    net.setPreferableTarget(cv2.dnn.DNN_TARGET_CUDA)
```
Sources: [OpenPose-Multi-Person/multi-person-openpose.py:187-192](), [OpenPose-Multi-Person/multi-person-openpose.cpp:336-352]()

### 2. Keypoint Detection (Non-Maximum Suppression)

The `getKeypoints` function (Python) or `getKeyPoints` (C++) processes confidence maps to locate keypoints using blob detection and `cv2.minMaxLoc` [OpenPose-Multi-Person/multi-person-openpose.py:40-58]().

```mermaid
graph TD
    subgraph "getKeypoints Workflow"
        probMap["probMap (Output Channel)"] --> Gaussian["cv2.GaussianBlur"]
        Gaussian --> Threshold["cv2.threshold (Binary Mask)"]
        Threshold --> Contours["cv2.findContours"]
        Contours --> Loop["For each contour"]
        Loop --> Poly["cv2.fillConvexPoly (Blob Mask)"]
        Poly --> MaxLoc["cv2.minMaxLoc (Find Peak)"]
        MaxLoc --> Result["KeyPoint(maxLoc, prob)"]
    end
```
Sources: [OpenPose-Multi-Person/multi-person-openpose.py:40-58](), [OpenPose-Multi-Person/multi-person-openpose.cpp:104-128]()

### 3. Keypoint Association (PAF)

The `getValidPairs` function uses Part Affinity Fields to determine which keypoints belong to the same limb [OpenPose-Multi-Person/multi-person-openpose.py:62-131](). It calculates a score based on the dot product between the PAF vector and the vector joining two candidate keypoints [OpenPose-Multi-Person/multi-person-openpose.ipynb:91-103]().

Key logic in `getValidPairs`:
1. Iterate through `mapIdx` to get PAF maps for each limb [OpenPose-Multi-Person/multi-person-openpose.py:69-72]().
2. For candidate pairs `candA` and `candB`, calculate the distance vector `d_ij` [OpenPose-Multi-Person/multi-person-openpose.py:96]().
3. Sample points using `np.linspace` between joints [OpenPose-Multi-Person/multi-person-openpose.py:103-104]().
4. Perform `np.dot` between interpolated PAF values and `d_ij` [OpenPose-Multi-Person/multi-person-openpose.py:111]().
5. Filter based on `paf_score_th` (0.1) and `conf_th` (0.7) [OpenPose-Multi-Person/multi-person-openpose.py:66-67]().

Sources: [OpenPose-Multi-Person/multi-person-openpose.py:62-131](), [OpenPose-Multi-Person/multi-person-openpose.cpp:172-273]()

### 4. Person Assembly

The `getPersonwiseKeypoints` function aggregates valid limb pairs into individual human instances [OpenPose-Multi-Person/multi-person-openpose.py:137-168]().

```python
def getPersonwiseKeypoints(valid_pairs, invalid_pairs):
    personwiseKeypoints = -1 * np.ones((0, 19)) # 18 points + 1 total score
    for k in range(len(mapIdx)):
        if k not in invalid_pairs:
            # logic to check if partA exists in personwiseKeypoints
            # if found, update person; else create new person entry
```
Sources: [OpenPose-Multi-Person/multi-person-openpose.py:137-168](), [OpenPose-Multi-Person/multi-person-openpose.cpp:275-313]()

## Usage Examples

### Python CLI
The Python implementation allows specifying the input image and device [OpenPose-Multi-Person/multi-person-openpose.py:7-11]().
```bash
python multi-person-openpose.py --image_file group.jpg --device cpu
```

### C++ Build and Run
The C++ version uses CMake and requires OpenCV [OpenPose-Multi-Person/CMakeLists.txt:1-18]().
```bash
cmake .
make
./multi-person-openpose
```

## Comparison with MediaPipe
While this page focuses on the multi-person Caffe implementation, the repository also contains a MediaPipe-based single-person estimator in the `OpenPose/` directory (e.g., `OpenPoseImage.py` [OpenPose/OpenPoseImage.py:1-124]()). Note that the Caffe-based multi-person notebook is considered legacy historical material [OpenPose/OpenPose_Notebook.ipynb:7-10]().

Sources: [OpenPose/OpenPoseImage.py:1-124](), [OpenPose/OpenPose_Notebook.ipynb:1-111]()

---

# Page: Posture Analysis with MediaPipe

# Posture Analysis with MediaPipe

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Introduction-to-MediaPipe/MediaPipe-sample-solutions.ipynb](Introduction-to-MediaPipe/MediaPipe-sample-solutions.ipynb)
- [Introduction-to-MediaPipe/hand.jpg](Introduction-to-MediaPipe/hand.jpg)
- [Introduction-to-MediaPipe/person-full-body.jpg](Introduction-to-MediaPipe/person-full-body.jpg)
- [Introduction-to-MediaPipe/readme.md](Introduction-to-MediaPipe/readme.md)
- [Introduction-to-MediaPipe/requirements.txt](Introduction-to-MediaPipe/requirements.txt)
- [Posture-analysis-system-using-MediaPipe-Pose/README.md](Posture-analysis-system-using-MediaPipe-Pose/README.md)
- [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis.ipynb](Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis.ipynb)
- [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py](Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py)
- [Posture-analysis-system-using-MediaPipe-Pose/input.mp4](Posture-analysis-system-using-MediaPipe-Pose/input.mp4)
- [Posture-analysis-system-using-MediaPipe-Pose/output.mp4](Posture-analysis-system-using-MediaPipe-Pose/output.mp4)
- [Posture-analysis-system-using-MediaPipe-Pose/requirements.txt](Posture-analysis-system-using-MediaPipe-Pose/requirements.txt)

</details>



## Purpose and Scope

This document provides a technical overview of the posture analysis system implemented using MediaPipe's pose estimation capabilities. The system analyzes human body posture in video input, specifically tracking neck and torso inclination to determine posture quality and provide visual feedback. It can detect poor posture and track duration, with the ability to send alerts when bad posture is maintained for extended periods.

For information about other human analysis technologies like hand pose detection, see [Hand Pose Detection](#3.2), or for multi-person pose estimation, see [OpenPose for Multi-Person Detection](#3.3).

## System Architecture

The posture analysis system integrates MediaPipe's pose estimation solution with custom angle calculation logic to evaluate posture quality from video input.

```mermaid
flowchart TD
    subgraph "Input"
        videoInput["Video Input Source"]
    end

    subgraph "Image Processing"
        bgr2rgb["cv2.cvtColor(image, cv2.COLOR_BGR2RGB)"]
        rgb2bgr["cv2.cvtColor(image, cv2.COLOR_RGB2BGR)"]
    end

    subgraph "MediaPipe"
        poseDetection["pose.process(image)"]
    end

    subgraph "Landmark Processing"
        coordExtraction["Landmark Coordinate Extraction"]
        alignmentCheck["findDistance(l_shldr, r_shldr)"]
        angleCalculation["findAngle()"]
    end

    subgraph "Posture Analysis"
        thresholdComparison["Threshold Comparison"]
        stateTracking["Posture State Tracking"]
        timeCalculation["Duration Calculation"]
    end

    subgraph "Output"
        visualFeedback["cv2.putText / cv2.line"]
        alertSystem["sendWarning()"]
    end

    videoInput --> bgr2rgb
    bgr2rgb --> poseDetection
    poseDetection --> rgb2bgr
    rgb2bgr --> coordExtraction
    coordExtraction --> alignmentCheck
    coordExtraction --> angleCalculation
    angleCalculation --> thresholdComparison
    thresholdComparison --> stateTracking
    stateTracking --> timeCalculation
    timeCalculation --> visualFeedback
    timeCalculation --> alertSystem
```

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:69-191](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:81-87]()

## Key Components

### MediaPipe Pose Integration

The system utilizes MediaPipe's pose estimation to detect body landmarks. The pose solution is initialized with default parameters for video input processing.

```mermaid
flowchart LR
    subgraph "MediaPipe Components"
        mpPose["mp.solutions.pose"]
        poseInstance["mp_pose.Pose()"]
        poseProcess["pose.process()"]
        landmarks["keypoints.pose_landmarks"]
    end

    subgraph "Landmark Types"
        leftShoulder["mp_pose.PoseLandmark.LEFT_SHOULDER"]
        rightShoulder["mp_pose.PoseLandmark.RIGHT_SHOULDER"]
        leftEar["mp_pose.PoseLandmark.LEFT_EAR"]
        leftHip["mp_pose.PoseLandmark.LEFT_HIP"]
    end

    mpPose --> poseInstance
    poseInstance --> poseProcess
    poseProcess --> landmarks
    landmarks --> leftShoulder
    landmarks --> rightShoulder
    landmarks --> leftEar
    landmarks --> leftHip
```

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:49-50](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:83-91]()

### Core Mathematical Functions

The system relies on two key mathematical functions for posture evaluation:

| Function | Purpose | Implementation |
|----------|---------|----------------|
| `findDistance(x1, y1, x2, y2)` | Calculates Euclidean distance between two points | Uses distance formula: √[(x2-x1)² + (y2-y1)²] |
| `findAngle(x1, y1, x2, y2)` | Calculates angle between a line and vertical axis | Uses vector dot product to find the angle |

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:8-18]()

### Posture Assessment Logic

The system uses the following inclination angles to assess posture quality:

| Angle Type | Calculation | Good Posture Threshold |
|------------|-------------|------------------------|
| Neck Inclination | Angle between shoulder-to-ear line and vertical axis | < 40 degrees |
| Torso Inclination | Angle between hip-to-shoulder line and vertical axis | < 10 degrees |

The system determines posture quality by comparing calculated angles to these thresholds. Both conditions must be met for the posture to be classified as "good".

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:119-120](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:142-169]()

## Angle Calculation Methodology

The system calculates angles between body segments and the vertical axis to determine posture quality.

```mermaid
flowchart TD
    subgraph "Landmarks"
        ear["LEFT_EAR (l_ear_x, l_ear_y)"]
        shoulder["LEFT_SHOULDER (l_shldr_x, l_shldr_y)"]
        hip["LEFT_HIP (l_hip_x, l_hip_y)"]
        verticalReference["Vertical Reference (x1, 0)"]
    end

    subgraph "Angle Calculations"
        neckAngle["neck_inclination = findAngle(l_shldr_x, l_shldr_y, l_ear_x, l_ear_y)"]
        torsoAngle["torso_inclination = findAngle(l_hip_x, l_hip_y, l_shldr_x, l_shldr_y)"]
    end

    ear --> neckAngle
    shoulder --> neckAngle
    shoulder --> torsoAngle
    hip --> torsoAngle
    verticalReference --> neckAngle
    verticalReference --> torsoAngle
```

The angle calculation uses the following formula:
θ = arccos((y2-y1)×(-y1) / (√((x2-x1)²+(y2-y1)²) × y1))

where (x1, y1) is the pivot point (shoulder for neck inclination, hip for torso inclination) and (x2, y2) is the other point of the line (ear for neck inclination, shoulder for torso inclination).

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:14-18](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis.ipynb:111-129](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:119-120]()

## Camera Alignment Check

The system incorporates a camera alignment check to ensure the subject is properly positioned in side-view for accurate posture analysis:

1. It calculates the distance between left and right shoulders using `findDistance(l_shldr_x, l_shldr_y, r_shldr_x, r_shldr_y)`.
2. If this distance `offset` is less than 100 pixels, the camera is considered properly aligned.
3. Visual feedback is provided using `cv2.putText` to help users adjust camera position.

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:108-116]()

## Posture Tracking and Feedback

### State Tracking

The system maintains counters `good_frames` and `bad_frames` for frames with good and bad posture, which are used to calculate the duration spent in each posture state:

```mermaid
stateDiagram-v2
    [*] --> "Initialize Counters"
    
    state "Initialize Counters" as init {
        good_frames = 0
        bad_frames = 0
    }
    
    init --> "Process Frame"
    
    state "Process Frame" as process {
        [*] --> "Calculate Angles"
        "Calculate Angles" --> "Evaluate Posture"
        "Evaluate Posture" --> "Update Counters"
        "Update Counters" --> "Calculate Time"
        "Calculate Time" --> "Check Alert Threshold"
    }
    
    process --> "Good Posture" : neck < 40° AND torso < 10°
    process --> "Bad Posture" : otherwise
    
    state "Good Posture" as good {
        bad_frames = 0
        good_frames += 1
    }
    
    state "Bad Posture" as bad {
        good_frames = 0
        bad_frames += 1
    }
    
    good --> process
    bad --> process
    
    process --> "Send Alert" : bad_time > 180s
    "Send Alert" --> process
```

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:33-34](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:142-169](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:171-184]()

### Visual Feedback

The system provides comprehensive visual feedback:

1. Color-coded lines (`cv2.line`) to represent posture quality (green for good, red for bad).
2. Numeric display (`cv2.putText`) of calculated `neck_inclination` and `torso_inclination` angles.
3. Time counters `good_time` and `bad_time` showing duration in current posture state.
4. Camera alignment status indicator.

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:136-178]()

## Alert System

The system includes a placeholder alert function `sendWarning()` that can be customized to send notifications when bad posture is maintained for an extended period (default threshold is 180 seconds):

```python
def sendWarning(x):
    pass
```

This function can be modified to implement various alert methods such as:
- Desktop notifications
- Sound alerts
- Integration with external notification services
- Telegram bot notifications (as suggested in the notebook)

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:27-28](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:183-184](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis.ipynb:149-152]()

## Implementation Details

### Required Dependencies

The system has minimal dependencies:
- `mediapipe` (version 0.8.9.1 or compatible)
- `opencv-python`

Sources: [Posture-analysis-system-using-MediaPipe-Pose/requirements.txt:1-2]()

### Usage

The system can process video files or live webcam input:

```python
# For webcam input replace file name with 0
file_name = 'input.mp4'  # Or 0 for webcam
cap = cv2.VideoCapture(file_name)
```

The processed output video is saved using `cv2.VideoWriter` as 'output.mp4'.

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:56-57](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:67]()

## Configuration Parameters

The system uses several constants that can be adjusted for different scenarios:

| Parameter | Default Value | Purpose |
|-----------|---------------|---------|
| Neck Inclination Threshold | 40 degrees | Maximum angle for good neck posture |
| Torso Inclination Threshold | 10 degrees | Maximum angle for good torso posture |
| Camera Alignment Threshold | 100 pixels | Maximum shoulder distance for proper alignment |
| Bad Posture Alert Threshold | 180 seconds | Time spent in bad posture before sending alert |

Sources: [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:113](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:142](), [Posture-analysis-system-using-MediaPipe-Pose/human_posture_analysis_video.py:183]()

## Limitations and Considerations

1. The system is optimized for side-view analysis and requires proper camera alignment.
2. Accuracy depends on MediaPipe's pose estimation quality.
3. Threshold values for good/bad posture are based on general guidelines and may need adjustment for specific individuals.
4. Processing performance depends on hardware capabilities.
5. The system currently only analyzes neck and torso posture, not other aspects like shoulder or lower back alignment.

---

# Page: Video Classification & Activity Recognition

# Video Classification & Activity Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3D-LiDAR-Object-Detection/requirements.txt](3D-LiDAR-Object-Detection/requirements.txt)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md](A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb](A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt](A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt)
- [Efficient-image-loading/requirements.txt](Efficient-image-loading/requirements.txt)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md](Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/app.py](Human-Action-Recognition-Using-Detectron2-And-Lstm/app.py)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/human_action_classification.ipynb](Human-Action-Recognition-Using-Detectron2-And-Lstm/human_action_classification.ipynb)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/images/val_acc.png](Human-Action-Recognition-Using-Detectron2-And-Lstm/images/val_acc.png)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/images/val_loss.png](Human-Action-Recognition-Using-Detectron2-And-Lstm/images/val_loss.png)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/lstm_train.ipynb](Human-Action-Recognition-Using-Detectron2-And-Lstm/lstm_train.ipynb)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/models/saved_model.ckpt](Human-Action-Recognition-Using-Detectron2-And-Lstm/models/saved_model.ckpt)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/requirements.txt](Human-Action-Recognition-Using-Detectron2-And-Lstm/requirements.txt)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/sample_video.mp4](Human-Action-Recognition-Using-Detectron2-And-Lstm/sample_video.mp4)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/src/__init__.py](Human-Action-Recognition-Using-Detectron2-And-Lstm/src/__init__.py)
- [Human-Action-Recognition-Using-Detectron2-And-Lstm/src/lstm.py](Human-Action-Recognition-Using-Detectron2-And-Lstm/src/lstm.py)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md)
- [Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py](Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py)
- [Intro-to-Generative-Adversarial-Network/readme.md](Intro-to-Generative-Adversarial-Network/readme.md)
- [Intro-to-Generative-Adversarial-Network/requirements.txt](Intro-to-Generative-Adversarial-Network/requirements.txt)
- [Optical-Character-Recognition-using-PaddleOCR/readme.md](Optical-Character-Recognition-using-PaddleOCR/readme.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt)
- [Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md](Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md)
- [centernet-with-tf-hub/README.md](centernet-with-tf-hub/README.md)
- [centernet-with-tf-hub/requirements.txt](centernet-with-tf-hub/requirements.txt)
- [gpu_arch_and_CUDA/README.md](gpu_arch_and_CUDA/README.md)
- [gpu_arch_and_CUDA/cuda_matmul.cu](gpu_arch_and_CUDA/cuda_matmul.cu)
- [video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb](video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb)
- [video-classification-and-human-activity-recognition/README.md](video-classification-and-human-activity-recognition/README.md)
- [video-classification-and-human-activity-recognition/requirements.txt](video-classification-and-human-activity-recognition/requirements.txt)
- [zoom-gestures/README.md](zoom-gestures/README.md)

</details>



## Purpose and Scope

This document covers the implementation and usage of video classification and human activity recognition within the LearnOpenCV repository. It explains how to classify videos based on their content and recognize specific human activities in video sequences using two primary methodologies: standard deep learning classifiers on the UCF50 dataset and a specialized pipeline combining **Detectron2** pose estimation with **LSTM** (Long Short-Term Memory) networks.

For related technologies focusing on human pose estimation, see [Keypoint RCNN for Pose Estimation]() and [OpenPose for Multi-Person Detection]().

Sources: [video-classification-and-human-activity-recognition/README.md:2-4](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:2-10]()

## System Overview

Video classification extends beyond traditional image classification by incorporating temporal information across multiple frames. The repository demonstrates two distinct architectural approaches:

1.  **Direct Video Classification**: Using CNN backbones to extract spatial features and temporal layers to classify activities from the UCF50 dataset.
2.  **Pose-Based Action Recognition**: Using **Detectron2** to extract 2D human keypoints and an **LSTM** model to classify actions based on the movement of these keypoints over time.

### Pose-Based Activity Recognition Architecture

```mermaid
flowchart TD
    subgraph "Input_Processing"
        video["Video Source"]
        frames["cv2.VideoCapture"]
    end
    
    subgraph "Feature_Extraction_Detectron2"
        det2["Detectron2 Model"]
        kp_ext["Keypoint Extraction (17 points)"]
    end
    
    subgraph "Temporal_Classification_LSTM"
        lstm_model["LSTM (src/lstm.py)"]
        seq_proc["Sequence Processing"]
        action_pred["Action Classification"]
    end
    
    video --> frames
    frames --> det2
    det2 --> kp_ext
    kp_ext --> seq_proc
    seq_proc --> lstm_model
    lstm_model --> action_pred
```

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:8-12](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/src/lstm.py:1-10]()

## Technology Stack

The implementation relies on several key technologies for video processing and classification:

| Component | Technology | Purpose |
|-----------|------------|---------|
| Deep Learning Framework | **PyTorch** & **PyTorch Lightning** | Model training and inference for LSTM and Detectron2 |
| Pose Estimation | **Detectron2** | Extracting 17 human keypoints per frame |
| Temporal Modeling | **LSTM** | Classifying sequences of keypoints into actions |
| Video Processing | **OpenCV** | Loading, processing, and manipulating video frames |
| Web Interface | **Flask** | Providing a UI for video upload and result visualization |

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/requirements.txt:3-12](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:31-33]()

## Implementation Details

### LSTM Model and Training
The LSTM model is designed to classify human actions into six categories: `JUMPING`, `JUMPING_JACKS`, `BOXING`, `WAVING_2HANDS`, `WAVING_1HAND`, and `CLAPPING_HANDS`. 

The training process utilizes **PyTorch Lightning** to simplify the pipeline. The dataset used is retrofitted from OpenPose format (18+ keypoints) to the **Detectron2** format (17 keypoints) to ensure compatibility during inference.

```mermaid
flowchart LR
    subgraph "Data_Flow"
        raw_data["Raw Pose Dataset"]
        retrofit["Map to 17 Keypoints"]
        train_nb["lstm_train.ipynb"]
        ckpt["models/saved_model.ckpt"]
        
        raw_data --> retrofit
        retrofit --> train_nb
        train_nb --> ckpt
    end

    subgraph "Inference_Entities"
        app["app.py (Flask)"]
        lstm_class["ActionPredictor (src/lstm.py)"]
        
        ckpt --> lstm_class
        lstm_class --> app
    end
```

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:19-33](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/src/lstm.py:1-10](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/app.py:1-20]()

### Application Pipeline (`app.py`)
The application provides a web interface where users can upload video snippets. The backend processes the video frame-by-frame:
1.  **Detectron2** performs pose estimation on each frame.
2.  The resulting 17 keypoints are fed into the **LSTM** model defined in `src/lstm.py`.
3.  The model outputs the predicted action, which is then overlaid on the video using OpenCV.

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:44-54](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/app.py:1-20]()

## Setup and Usage

### Environment Setup
Tested with Python 3.12.x. Note that **Detectron2** is a separate installation and is not included in the standard `requirements.txt`.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
# Install Detectron2 separately according to official instructions
```

Sources: [video-classification-and-human-activity-recognition/README.md:16-25](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:14-15]()

### Execution
The repository provides Jupyter notebooks for different stages:
*   `human_action_classification.ipynb`: Main notebook to run the full application pipeline.
*   `lstm_train.ipynb`: Used for retraining the LSTM model with custom datasets.
*   `Introduction_to_Video_Classification_&_Human_Activity_Recognition.ipynb`: General guide for UCF50 dataset classification.

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:55-60](), [video-classification-and-human-activity-recognition/README.md:14-15]()

## Performance Considerations

1.  **Hardware Requirements**: A GPU is highly recommended for running the Detectron2 and LSTM inference pipeline smoothly.
2.  **Input Constraints**: The current pose-based model is optimized for videos containing a single person performing one of the six supported actions.
3.  **Temporal Context**: The LSTM requires a sequence of consecutive frames to establish the motion pattern; short or heavily edited clips may reduce accuracy.

Sources: [Human-Action-Recognition-Using-Detectron2-And-Lstm/README.md:46-51](), [Human-Action-Recognition-Using-Detectron2-And-Lstm/images/val_loss.png:1-1]()

---

# Page: Image & Video Processing

# Image & Video Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colorization/.gitignore](Colorization/.gitignore)
- [Colorization/ASSET_ATTRIBUTION.md](Colorization/ASSET_ATTRIBUTION.md)
- [Colorization/CMakeLists.txt](Colorization/CMakeLists.txt)
- [Colorization/README.md](Colorization/README.md)
- [Colorization/colorization.hpp](Colorization/colorization.hpp)
- [Colorization/colorization.py](Colorization/colorization.py)
- [Colorization/colorizeImage.cpp](Colorization/colorizeImage.cpp)
- [Colorization/colorizeImage.py](Colorization/colorizeImage.py)
- [Colorization/colorizeVideo.cpp](Colorization/colorizeVideo.cpp)
- [Colorization/colorizeVideo.py](Colorization/colorizeVideo.py)
- [Colorization/export_onnx.py](Colorization/export_onnx.py)
- [Colorization/getModels.sh](Colorization/getModels.sh)
- [Moving-Object-Detection-with-OpenCV/README.md](Moving-Object-Detection-with-OpenCV/README.md)
- [Moving-Object-Detection-with-OpenCV/readme_images/gradio_gif.gif](Moving-Object-Detection-with-OpenCV/readme_images/gradio_gif.gif)
- [VideoStabilization/.gitignore](VideoStabilization/.gitignore)
- [VideoStabilization/CMakeLists.txt](VideoStabilization/CMakeLists.txt)
- [VideoStabilization/README.md](VideoStabilization/README.md)
- [VideoStabilization/requirements.txt](VideoStabilization/requirements.txt)
- [VideoStabilization/tests/check_collision_guard.cmake](VideoStabilization/tests/check_collision_guard.cmake)
- [VideoStabilization/tests/test_video_stabilization.py](VideoStabilization/tests/test_video_stabilization.py)
- [VideoStabilization/video-stabilization-opencv-4-14-5.jpg](VideoStabilization/video-stabilization-opencv-4-14-5.jpg)
- [VideoStabilization/video.mp4](VideoStabilization/video.mp4)
- [VideoStabilization/video_stabilization.cpp](VideoStabilization/video_stabilization.cpp)
- [VideoStabilization/video_stabilization.py](VideoStabilization/video_stabilization.py)

</details>



This page documents the fundamental image and video processing techniques implemented in the LearnOpenCV repository. It covers core computer vision operations including moving object detection, image segmentation, colorization, alignment, calibration, and geometric transformations. For object detection and tracking implementations, see [Object Detection & Recognition](#2), and for human pose analysis, see [Human Pose & Motion Analysis](#3).

## Core Components Overview

The image and video processing capabilities in the repository are organized into several key components that provide essential functionality for manipulating visual data. These components form the foundation for many higher-level computer vision applications.

### Image & Video Processing Architecture

```mermaid
flowchart TD
    subgraph "Image & Video Processing"
        direction TB
        vidProc["Video Processing"]
        imgProc["Image Processing"]
        geomTrans["Geometric Transformations"]
        colorization["Colorization"]
        
        vidProc --- movingObjDet["Moving Object Detection"]
        vidProc --- vidStab["Video Stabilization"]
        
        imgProc --- imgSeg["Image Segmentation"]
        imgProc --- imgAlign["Image Alignment"]
        imgProc --- camCal["Camera Calibration"]
        
        geomTrans --- houghTrans["Hough Transform"]
        geomTrans --- contourAnal["Contour Analysis"]
        
        colorization --- imageColor["Image Colorization"]
        colorization --- videoColor["Video Colorization"]
    end
```

Sources:
- [Moving-Object-Detection-with-OpenCV/README.md:1-5]()
- [Colorization/colorizeImage.py:1-12]()
- [Colorization/colorizeVideo.py:1-12]()
- [VideoStabilization/README.md:1-9]()

## Moving Object Detection

Moving object detection identifies and tracks objects that are in motion within a video stream. The implementation uses background subtraction techniques in OpenCV to isolate moving elements from the static background. The repository provides a standard pipeline and a Gradio-based web interface for testing.

For details, see [Moving Object Detection](#4.1).

Sources:
- [Moving-Object-Detection-with-OpenCV/README.md:1-31]()

## Image Segmentation with PyTorch

Image segmentation divides an image into multiple segments, classifying each pixel into a specific category. The implementation leverages PyTorch and `torchvision` models to perform semantic and instance segmentation.

### Segmentation Model Pipeline

```mermaid
flowchart TD
    "Input Image" --> "torchvision.transforms"
    "torchvision.transforms" --> "Deep Learning Model"
    subgraph "Supported Architectures"
        "FCN-ResNet101"
        "DeepLabV3"
        "Mask R-CNN"
    end
    "Deep Learning Model" --> "Class Map / Mask"
    "Class Map / Mask" --> "Overlay Result"
```

For details, see [Image Segmentation with PyTorch](#4.2).

## Image and Video Colorization

Colorization adds color to grayscale content using a deep learning approach. The implementation uses an ONNX export of the ECCV 2016 model, allowing it to run efficiently via the OpenCV `dnn` module without legacy Caffe dependencies [Colorization/README.md:9-14]().

### Colorization Pipeline Entities

```mermaid
flowchart LR
    subgraph "colorization.py / colorization.hpp"
        load["load_network()"]
        proc["colorize_frame()"]
        val["validate_output()"]
    end
    
    input["Grayscale Frame"] --> load
    load --> proc
    proc --> output["Colorized BGR Frame"]
    output --> val
```

The process involves converting input to CIE Lab color space, using the L channel for inference, and merging predicted `a` and `b` channels back with the original L channel [Colorization/README.md:73-78]().

For details, see [Image Colorization](#4.3).

Sources:
- [Colorization/README.md:73-82]()
- [Colorization/colorizeImage.py:56-65]()
- [Colorization/colorizeVideo.py:79-95]()

## Image Alignment and Camera Calibration

### Image Alignment
Image alignment (registration) geometrically aligns images of the same scene. The repository implements feature-based methods using ORB descriptors and RANSAC-based homography estimation.

### Camera Calibration
Camera calibration estimates intrinsic parameters (camera matrix) and extrinsic parameters (rotation/translation) to correct for lens distortion. This is essential for tasks like stereo vision and 3D reconstruction.

For details, see [Image Alignment & Camera Calibration](#4.4).

## Hough Transform Applications

The Hough Transform is used for feature extraction to detect geometric shapes. The repository includes implementations for detecting lines and circles, featuring interactive parameter tuning.

For details, see [Hough Transform Applications](#4.5).

## Video Stabilization & Optical Flow

Video stabilization removes high-frequency camera shake while preserving intentional motion. The implementation uses a two-pass approach:
1. **Motion Estimation**: Tracking point features between adjacent frames using `cv2.calcOpticalFlowPyrLK` [VideoStabilization/video_stabilization.py:156-158]().
2. **Trajectory Smoothing**: Applying a moving average to the accumulated camera path via `smooth_trajectory` [VideoStabilization/video_stabilization.py:62-74]().

```mermaid
flowchart TD
    "Input Video" --> "estimate_transforms()"
    "estimate_transforms()" --> "Accumulate Trajectory"
    "Accumulate Trajectory" --> "smooth_trajectory()"
    "smooth_trajectory()" --> "Calculate Correction"
    "Calculate Correction" --> "cv2.warpAffine()"
    "cv2.warpAffine()" --> "Stabilized Video"
```

For details, see [Video Stabilization & Optical Flow](#4.6).

Sources:
- [VideoStabilization/README.md:7-9]()
- [VideoStabilization/video_stabilization.py:39-74]()
- [VideoStabilization/video_stabilization.py:112-160]()

## Contour Detection & Shape Analysis

Contour analysis involves identifying the boundaries of objects within an image. The repository provides reference implementations for finding, filtering, and analyzing contours using OpenCV's `findContours` and related shape descriptors like Hu Moments.

For details, see [Contour Detection & Shape Analysis](#4.7).

## Summary of Components

| Component | Primary Function | Key Entities |
|-----------|------------------|--------------|
| **Moving Object Detection** | Detects motion in video | `main.py`, `app.py` |
| **Image Colorization** | Grayscale to Color conversion | `colorize_frame`, `load_network` |
| **Video Stabilization** | Removes camera shake | `smooth_trajectory`, `moving_average` |
| **Hough Transform** | Shape detection (lines/circles) | `hough_lines`, `hough_circles` |
| **Image Alignment** | Aligns images via features | `align.py`, `align.cpp` |

Sources:
- [Colorization/colorizeImage.py:12]()
- [VideoStabilization/video_stabilization.py:39-62]()
- [Moving-Object-Detection-with-OpenCV/README.md:23-31]()

---

# Page: Moving Object Detection

# Moving Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Moving-Object-Detection-with-OpenCV/README.md](Moving-Object-Detection-with-OpenCV/README.md)
- [Moving-Object-Detection-with-OpenCV/readme_images/gradio_gif.gif](Moving-Object-Detection-with-OpenCV/readme_images/gradio_gif.gif)
- [Optical-Flow-in-OpenCV/.gitignore](Optical-Flow-in-OpenCV/.gitignore)
- [Optical-Flow-in-OpenCV/README.md](Optical-Flow-in-OpenCV/README.md)
- [Optical-Flow-in-OpenCV/algorithms/CMakeLists.txt](Optical-Flow-in-OpenCV/algorithms/CMakeLists.txt)
- [Optical-Flow-in-OpenCV/algorithms/__init__.py](Optical-Flow-in-OpenCV/algorithms/__init__.py)
- [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.cpp](Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.cpp)
- [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py](Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py)
- [Optical-Flow-in-OpenCV/algorithms/lucas-kanade.cpp](Optical-Flow-in-OpenCV/algorithms/lucas-kanade.cpp)
- [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py](Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py)
- [Optical-Flow-in-OpenCV/algorithms/main.cpp](Optical-Flow-in-OpenCV/algorithms/main.cpp)
- [Optical-Flow-in-OpenCV/algorithms/optical_flow.hpp](Optical-Flow-in-OpenCV/algorithms/optical_flow.hpp)
- [Optical-Flow-in-OpenCV/demo.py](Optical-Flow-in-OpenCV/demo.py)
- [Optical-Flow-in-OpenCV/requirements.txt](Optical-Flow-in-OpenCV/requirements.txt)

</details>



## Purpose and Scope

This document explains the Moving Object Detection system implementation within the LearnOpenCV repository. It covers how to detect moving objects in video streams using OpenCV, focusing on the implementation in the `Moving-Object-Detection-with-OpenCV` directory. The system provides both a Python script for direct inference and a Gradio web application for interactive use.

For related implementations such as object tracking over time or motion vector analysis, see [Video Stabilization & Optical Flow](#4.6), [Object Tracking](#8), and [Multi-Object Tracking](#8.2).

Sources: [Moving-Object-Detection-with-OpenCV/README.md:1-5]()

## System Overview

Moving object detection identifies and isolates objects that move between consecutive frames in a video sequence. The implementation uses background subtraction and frame differencing techniques available in OpenCV to differentiate moving elements from the static background.

### High-Level Architecture

```mermaid
graph TD
    subgraph "Moving Object Detection System"
        video["Video Source"] --> main["main.py\nDetection Pipeline"]
        main --> results["Detection Results\n(Processed Video)"]
        
        video --> app["app.py\nGradio Web Interface"]
        app --> webresults["Interactive Web UI\nfor Detection"]
    end
```

Sources: [Moving-Object-Detection-with-OpenCV/README.md:19-31]()

### Detection Pipeline

The pipeline follows a standard computer vision workflow for motion analysis:

```mermaid
flowchart LR
    subgraph "Moving Object Detection Pipeline"
        A["Video Input"] --> B["Frame \nExtraction"]
        B --> C["Background \nSubtraction"]
        C --> D["Noise \nRemoval"]
        D --> E["Contour \nDetection"]
        E --> F["Object \nIdentification"]
        F --> G["Visualization"]
    end
```

Sources: [Moving-Object-Detection-with-OpenCV/README.md:3-5]()

## Implementation Details

The system is implemented in Python using OpenCV's background subtraction algorithms. While the specific implementation details are contained in `main.py` and `app.py`, the most common approach in the LearnOpenCV tutorials involves the following components:

### Background Subtraction Methods

The core of moving object detection uses one of OpenCV's background subtraction algorithms or motion analysis techniques:

| Method | Description | Typical OpenCV Class/Function |
|--------|-------------|----------------------|
| **MOG2** | Gaussian Mixture-based background/foreground segmentation | `cv2.createBackgroundSubtractorMOG2()` |
| **KNN** | K-nearest neighbors-based background/foreground segmentation | `cv2.createBackgroundSubtractorKNN()` |
| **Sparse Optical Flow** | Tracking specific feature points (Shi-Tomasi) across frames | `cv2.calcOpticalFlowPyrLK()` [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:66-78]() |
| **Dense Optical Flow** | Calculating motion vectors for every pixel | `cv2.calcOpticalFlowFarneback()` [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:49-60]() |

### Motion Analysis via Optical Flow

In addition to simple background subtraction, the repository demonstrates motion detection via Optical Flow in the `Optical-Flow-in-OpenCV` directory. This identifies motion by calculating the displacement of pixels between frames.

*   **Sparse Lucas-Kanade**: Uses `cv2.goodFeaturesToTrack` to find strong corners [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:42-48]() and tracks them using `cv2.calcOpticalFlowPyrLK` [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:66-78]().
*   **Dense Flow**: Computes motion for all pixels, often visualized using HSV color mapping where Hue represents direction and Value represents magnitude [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:22-36]().

Sources: [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:66-78](), [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:22-36]()

## User Interface

The system provides two primary interfaces for users:

### Command-Line Interface

The primary implementation is exposed through a Python script that processes video and displays detection results:

```mermaid
sequenceDiagram
    participant User
    participant MainScript as "main.py"
    participant OpenCV as "OpenCV Library"
    
    User->>MainScript: Execute with "python main.py"
    MainScript->>OpenCV: Initialize detection pipeline
    MainScript->>OpenCV: Process video frames
    OpenCV-->>MainScript: Return detection results
    MainScript-->>User: Display processed video with detections
```

Sources: [Moving-Object-Detection-with-OpenCV/README.md:19-24]()

### Gradio Web Application

For a more interactive experience, the system includes a Gradio-based web application in `app.py`:

```mermaid
sequenceDiagram
    participant User
    participant GradioApp as "app.py (Gradio App)"
    participant Detection as "Detection Pipeline"
    
    User->>GradioApp: Execute with "python app.py"
    GradioApp->>User: Serve web interface
    User->>GradioApp: Upload/select video
    GradioApp->>Detection: Process video
    Detection-->>GradioApp: Return detection results
    GradioApp-->>User: Display processed video with detections
```

The Gradio app provides a user-friendly interface where users can upload videos or use their webcam for real-time detection, visualized through an interactive GIF-based preview [Moving-Object-Detection-with-OpenCV/README.md:9]().

Sources: [Moving-Object-Detection-with-OpenCV/README.md:26-31](), [Moving-Object-Detection-with-OpenCV/README.md:9]()

## Setup and Usage

### Environment Setup

To set up the environment for running the moving object detection system, install the dependencies listed in `requirements.txt`:

```shell script
pip install -r requirements.txt
```

Sources: [Moving-Object-Detection-with-OpenCV/README.md:11-17]()

### Running the Detection

1.  **Main Inference**: To run the detection pipeline locally and view inference results:
    ```shell script
    python main.py
    ```
    Sources: [Moving-Object-Detection-with-OpenCV/README.md:19-24]()

2.  **Web Application**: To launch the Gradio web interface:
    ```shell script
    python app.py
    ```
    Sources: [Moving-Object-Detection-with-OpenCV/README.md:26-31]()

3.  **Optical Flow Comparison**: To run advanced motion detection using optical flow (e.g., Farnebäck algorithm):
    ```bash
    python demo.py --algorithm farneback --video videos/people.mp4
    ```
    Sources: [Optical-Flow-in-OpenCV/demo.py:37-43]()

## Integration with LearnOpenCV Repository

The Moving Object Detection system is a core component of the Image & Video Processing section. It demonstrates fundamental computer vision techniques that serve as a prerequisite for tracking and activity recognition.

```mermaid
graph TD
    subgraph "LearnOpenCV Repository Integration"
        imgproc["Image & Video Processing (#4)"]
        objdet["Object Detection & Recognition (#2)"]
        tracking["Object Tracking (#8)"]
        
        imgproc --> movdet["Moving Object Detection (#4.1)"]
        movdet -.-> tracking
        objdet -.-> tracking
    end
```

The system identifies which objects in a scene are dynamic, providing the foundation for [Object Tracking](#8) and [Video Classification & Activity Recognition](#3.5).

Sources: [Moving-Object-Detection-with-OpenCV/README.md:3-5]()

---

# Page: Image Segmentation with PyTorch

# Image Segmentation with PyTorch

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 Weighted Boxes Fusion.ipynb](Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 Weighted Boxes Fusion.ipynb)
- [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 large Fine-tuning.ipynb](Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 large Fine-tuning.ipynb)
- [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 medium Fine-tuning.ipynb](Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 medium Fine-tuning.ipynb)
- [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 small Fine-tuning.ipynb](Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 small Fine-tuning.ipynb)
- [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/README.md](Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/README.md)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Custom_training_deeplabv3_mbv3.ipynb](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Custom_training_deeplabv3_mbv3.ipynb)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Document_extraction.ipynb](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Document_extraction.ipynb)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/PROCEDURE.md](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/PROCEDURE.md)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/README.md](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/README.md)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app_images/app_demo.png](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app_images/app_demo.png)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/create_dataset.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/create_dataset.py)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/download_google_images.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/download_google_images.py)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/generate_doc_set.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/generate_doc_set.py)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/resizer.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/resizer.py)
- [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/split_dataset.py](Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/split_dataset.py)
- [PyTorch-Segmentation-torchvision/intro-seg.ipynb](PyTorch-Segmentation-torchvision/intro-seg.ipynb)
- [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/README.md](Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/README.md)
- [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb](Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb)
- [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_resnet50v2.ipynb](Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_resnet50v2.ipynb)

</details>



## Purpose and Scope
This document provides a technical guide to implementing image segmentation using PyTorch and `torchvision` models. Image segmentation is the process of assigning a class label to every pixel in an image, effectively partitioning the image into meaningful regions. Unlike image classification which provides a single label per image, or object detection which identifies bounding boxes, segmentation produces pixel-wise predictions.

The document covers technical implementation details for semantic segmentation using models like **FCN**, **DeepLabV3**, and **Mask R-CNN**, including custom document segmentation pipelines and KerasCV-based alternatives.

## Segmentation Fundamentals

Image segmentation divides an image into multiple segments where each pixel is assigned a specific class label. The repository demonstrates these concepts through various implementations:

```mermaid
graph TD
    A["Image Segmentation Types"] --> B["Semantic Segmentation"]
    A --> C["Instance Segmentation"]
    A --> D["Panoptic Segmentation"]
    
    B --> B1["Labels each pixel by class<br/>without differentiating instances"]
    C --> C1["Identifies each instance of each object<br/>separately with unique IDs"]
    D --> D1["Combines semantic and instance<br/>segmentation approaches"]
```

### Common Evaluation Metrics
Implementations in the repository utilize several metrics to evaluate model performance:

| Metric | Description | Implementation Detail |
|--------|-------------|---------|
| **IoU (Jaccard Index)** | Intersection over Union for each class | Used in `Document Scanner` combo loss [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/README.md:8-8]() |
| **Pixel Accuracy** | Percentage of correctly classified pixels | Standard for `torchvision` models [PyTorch-Segmentation-torchvision/intro-seg.ipynb:1-1]() |
| **Dice Coefficient** | F1 score for segmentation | Often used in medical imaging and custom pipelines |

## PyTorch & KerasCV Segmentation Models

The repository provides implementations for several state-of-the-art architectures using both PyTorch and KerasCV.

### Torchvision Models (PyTorch)
PyTorch's `torchvision.models.segmentation` module provides pre-trained weights for various backbones:

*   **DeepLabV3**: Available with `resnet50`, `resnet101`, and `mobilenet_v3_large` backbones [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Document_extraction.ipynb:25-26]().
*   **FCN**: Fully Convolutional Networks available with ResNet backbones.

### KerasCV Models (TensorFlow Backend)
For users preferring the Keras ecosystem, the repository includes DeepLabV3+ implementations:
*   **DeepLabV3+ with EfficientNetV2_S**: [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:7-7]().
*   **DeepLabV3+ with ResNet50_v2**: [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_resnet50v2.ipynb:7-7]().

### Model Selection Trade-offs

| Model | Backbone | Speed | Use Case | Source |
|-------|----------|-------|----------|--------|
| DeepLabV3 | MobileNetV3 | Fast | Mobile/Edge Deployment | [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:19-21]() |
| DeepLabV3 | ResNet50 | Medium | High Accuracy Document Scanning | [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:23-24]() |
| DeepLabV3+ | EfficientNetV2 | Medium | General Semantic Segmentation | [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:189-194]() |

**Sources:** [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:18-33](), [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:187-196]()

## Implementation Pipeline: Document Scanner

A practical application of semantic segmentation is the Document Scanner, which uses DeepLabV3 to identify document boundaries and extract them via perspective transforms.

### Data Flow and Code Entity Mapping
The following diagram maps the natural language steps of the scanning process to specific functions in `app.py` and `Document_extraction.ipynb`.

```mermaid
flowchart LR
    subgraph "Preprocessing"
        A["Raw Image"] --> B["image_preprocess_transforms"]
        B --> C["cv2.resize (IMAGE_SIZE)"]
    end

    subgraph "Inference"
        C --> D["trained_model forward pass"]
        D --> E["torch.argmax (Mask Generation)"]
    end

    subgraph "Post-processing"
        E --> F["cv2.findContours (Boundary)"]
        F --> G["order_points / find_dest"]
        G --> H["cv2.getPerspectiveTransform"]
        H --> I["cv2.warpPerspective"]
    end

    I --> J["Final Scanned Document"]
```
**Sources:** [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:36-189](), [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/Document_extraction.ipynb:114-187]()

### Core Components

1.  **Model Loading**: The `load_model` function initializes the architecture and loads `.pth` checkpoints [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:18-33]().
2.  **Point Ordering**: The `order_points` function ensures coordinates are consistently arranged as (top-left, top-right, bottom-right, bottom-left) for the perspective transform [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:46-63]().
3.  **Perspective Correction**: `find_dest` calculates the maximum width and height to create a rectified output image [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:66-80]().
4.  **Padding Management**: If document corners extend beyond image boundaries, the `scan` function applies padding to ensure a clean extraction [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:137-179]().

## Training and Dataset Preparation

### Custom Dataset Generation
For tasks like document segmentation, synthetic datasets are often used. The repository includes scripts for:
*   **Dataset Generation**: `generate_doc_set.py` for creating synthetic document images.
*   **Resizing**: `resizer.py` for standardizing input dimensions.
*   **Splitting**: `split_dataset.py` for training/validation partitioning.

### Training Loop Entities
The training process involves configuring a `DatasetConfig` and `TrainingConfig` class to manage hyperparameters.

```mermaid
classDiagram
    class DatasetConfig {
        +IMAGE_SIZE
        +BATCH_SIZE
        +NUM_CLASSES
        +BRIGHTNESS_FACTOR
    }
    class TrainingConfig {
        +MODEL_NAME
        +EPOCHS
        +LEARNING_RATE
        +CKPT_DIR
    }
    DatasetConfig <.. TrainingPipeline
    TrainingConfig <.. TrainingPipeline
```
**Sources:** [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:165-196](), [Comparing-KerasCV-YOLOv8-Models-on-the-Global-Wheat-Data-2020/KerasCV YOLOv8 medium Fine-tuning.ipynb:199-238]()

## Performance Optimization

1.  **Backend Selection**: The `system_config` function is used across notebooks to set seeds, enable CUDA, and manage GPU memory growth [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:79-89]().
2.  **Inference Speed**: Using `torch.no_grad()` during inference prevents unnecessary gradient calculation, significantly reducing memory overhead [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:99-100]().
3.  **Garbage Collection**: Manual calls to `gc.collect()` and `del` are used in the inference pipeline to manage high-resolution image tensors [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:102-103]().

**Sources:** [Document-Scanner-Custom-Semantic-Segmentation-using-PyTorch-DeepLabV3/app.py:1-204](), [Semantic-Segmentation-using-KerasCV-with-DeepLabv3-Plus/Segmenation_deeplabv3_plus_effnet_v2_s.ipynb:1-150]()

---

# Page: Image Colorization

# Image Colorization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colorization/.gitignore](Colorization/.gitignore)
- [Colorization/ASSET_ATTRIBUTION.md](Colorization/ASSET_ATTRIBUTION.md)
- [Colorization/CMakeLists.txt](Colorization/CMakeLists.txt)
- [Colorization/README.md](Colorization/README.md)
- [Colorization/colorization.hpp](Colorization/colorization.hpp)
- [Colorization/colorization.py](Colorization/colorization.py)
- [Colorization/colorizeImage.cpp](Colorization/colorizeImage.cpp)
- [Colorization/colorizeImage.py](Colorization/colorizeImage.py)
- [Colorization/colorizeVideo.cpp](Colorization/colorizeVideo.cpp)
- [Colorization/colorizeVideo.py](Colorization/colorizeVideo.py)
- [Colorization/export_onnx.py](Colorization/export_onnx.py)
- [Colorization/getModels.sh](Colorization/getModels.sh)

</details>



## Purpose and Scope

This document describes the Image Colorization system in the LearnOpenCV repository, which enables the automatic colorization of grayscale images and videos using deep learning. The implementation utilizes the ECCV 2016 model by Richard Zhang et al., processed via the OpenCV DNN module using an ONNX inference pipeline [Colorization/README.md:1-15](). The system processes inputs in the CIE Lab color space, predicting chroma channels ($a, b$) from the lightness channel ($L$) [Colorization/README.md:73-81]().

## System Overview

The system has been updated to use a verified ONNX export of the original ECCV 2016 model, ensuring compatibility with OpenCV 4.14.0 and OpenCV 5.0.0 [Colorization/README.md:9-14](). It eliminates the need for legacy Caffe parsers and manual layer surgery involving `pts_in_hull.npy` [Colorization/README.md:12-14]().

### Architecture Diagram

```mermaid
flowchart TB
    subgraph "Input"
        grayscale["Grayscale Image/Video"]
    end
    
    subgraph "Preprocessing"
        convert["cv::cvtColor (BGR2Lab)"]
        extract["cv::extractChannel (L)"]
        resize["cv::resize (256x256)"]
        blob["cv::dnn::blobFromImage"]
    end
    
    subgraph "Neural Network (ONNX)"
        onnx["colorization_eccv16.onnx"]
        inference["network.forward()"]
    end
    
    subgraph "Postprocessing"
        ab["Predicted a,b channels"]
        upscale["cv::resize (Original Size)"]
        merge["cv::merge (L, a, b)"]
        convert_back["cv::cvtColor (Lab2BGR)"]
        clip["Clip & Convert to CV_8UC3"]
    end
    
    subgraph "Output"
        colored["Colorized Result"]
    end
    
    grayscale --> convert
    convert --> extract
    extract --> resize
    resize --> blob
    blob --> inference
    
    onnx --> inference
    
    inference --> ab
    ab --> upscale
    upscale --> merge
    extract ---> merge
    merge --> convert_back
    convert_back --> clip
    clip --> colored
```

Sources: [Colorization/colorization.hpp:29-81](), [Colorization/colorization.py:30-60](), [Colorization/README.md:73-81]()

### Code Entity Space Mapping

The following diagram maps high-level system components to specific code entities in the implementation.

```mermaid
graph TD
    subgraph "Core Logic (Shared)"
        colorization_hpp["colorization.hpp"]
        colorization_py["colorization.py"]
        colorize_frame["colorize_frame / colorization::colorizeFrame"]
        load_network["load_network / colorization::loadNetwork"]
    end
    
    subgraph "Application Entry Points"
        py_img["colorizeImage.py"]
        py_vid["colorizeVideo.py"]
        cpp_img["colorizeImage.cpp"]
        cpp_vid["colorizeVideo.cpp"]
    end
    
    subgraph "Model Management"
        get_models["getModels.sh"]
        export_onnx["export_onnx.py"]
        onnx_file["models/colorization_eccv16.onnx"]
    end
    
    py_img --> colorize_frame
    py_vid --> colorize_frame
    cpp_img --> colorize_frame
    cpp_vid --> colorize_frame
    
    colorize_frame --> onnx_file
    get_models --> onnx_file
    export_onnx --> onnx_file
```

Sources: [Colorization/colorization.hpp:14-146](), [Colorization/colorization.py:11-79](), [Colorization/colorizeImage.py:12-12](), [Colorization/colorizeImage.cpp:4-4]()

## Installation

The system requires downloading the ONNX model asset, which is hosted as a versioned GitHub Release to keep the repository size small [Colorization/ASSET_ATTRIBUTION.md:22-23]().

1. Run the setup script to download and verify the model:
   ```bash
   chmod +x getModels.sh
   ./getModels.sh
   ```
   The script verifies the SHA-256 checksum `a1680679b609ca4d107edb83b8ac89c283cc474ce0a81edd6f01db85910e8201` before installation [Colorization/getModels.sh:8-22]().

Sources: [Colorization/getModels.sh:1-23](), [Colorization/README.md:23-34]()

## Usage

### Image Colorization

Both Python and C++ versions support grayscale image input and provide a validation mode to check output dimensions and chroma quality [Colorization/README.md:80-82]().

**Python:**
```bash
python colorizeImage.py --input input.png --output output.png --validate
```
Sources: [Colorization/colorizeImage.py:15-47](), [Colorization/README.md:56-56]()

**C++:**
```bash
./build/colorize_image --input input.png --output output.png --validate
```
Sources: [Colorization/colorizeImage.cpp:15-66](), [Colorization/README.md:69-69]()

### Video Colorization

Video processing is performed frame-by-frame. The output is saved using the `MJPG` codec [Colorization/colorizeVideo.py:71-71](), [Colorization/colorizeVideo.cpp:44-44]().

**Python:**
```bash
python colorizeVideo.py --input video.mp4 --max-frames 10 --validate
```
Sources: [Colorization/colorizeVideo.py:15-53](), [Colorization/README.md:57-57]()

**C++:**
```bash
./build/colorize_video --input video.mp4 --max-frames 10 --validate
```
Sources: [Colorization/colorizeVideo.cpp:15-101](), [Colorization/README.md:70-70]()

## Implementation Details

### CIE Lab Processing Pipeline

The system uses the CIE Lab color space because it separates lightness ($L$) from color information ($a, b$).

1. **Normalization**: Input BGR is converted to float32 and scaled to $[0, 1]$ [Colorization/colorization.py:37-37](), [Colorization/colorization.hpp:38-38]().
2. **Channel Extraction**: The $L$ channel is extracted to serve as the model input [Colorization/colorization.py:39-39](), [Colorization/colorization.hpp:43-43]().
3. **Resizing**: The $L$ channel is resized to $256 \times 256$ for the network [Colorization/colorization.py:41-41](), [Colorization/colorization.hpp:46-52]().
4. **Inference**: The model outputs two channels representing predicted $a$ and $b$ [Colorization/colorization.py:43-49](), [Colorization/colorization.hpp:54-64]().
5. **Reconstruction**: Predicted $a, b$ are upscaled to original dimensions and merged with the original $L$ channel [Colorization/colorization.py:50-55](), [Colorization/colorization.hpp:65-71]().

Sources: [Colorization/colorization.py:30-60](), [Colorization/colorization.hpp:29-81]()

### Validation and Quality Scoring

The `validate_output` (Python) and `validateOutput` (C++) functions ensure the result is numerically sound:
- **Dimension Check**: Output must match input resolution [Colorization/colorization.py:69-72]().
- **Chroma Score**: Calculates the mean magnitude of the predicted $a, b$ channels. A score $\le 1.0$ triggers a warning/error, indicating the image remained largely grayscale [Colorization/colorization.py:59-78](), [Colorization/colorization.hpp:77-94]().

Sources: [Colorization/colorization.py:63-79](), [Colorization/colorization.hpp:83-94]()

### Model Configuration

The ONNX model is loaded with the following OpenCV DNN settings:
- **Backend**: `cv::dnn::DNN_BACKEND_OPENCV` [Colorization/colorization.hpp:24-24]().
- **Target**: `cv::dnn::DNN_TARGET_CPU` [Colorization/colorization.hpp:25-25]().

Sources: [Colorization/colorization.hpp:16-27](), [Colorization/colorization.py:16-27]()

## Algorithm Details

The ECCV 2016 model treats colorization as a multinomial classification task. The $a, b$ color space is quantized into 313 bins. The network predicts a probability distribution over these bins for every pixel, which is then collapsed into a final color value [Colorization/ASSET_ATTRIBUTION.md:3-15]().

| Parameter | Value |
|-----------|-------|
| Input Size | 256 x 256 |
| Input Channels | 1 (L) |
| Output Channels | 2 (a, b) |
| Model Format | ONNX (Opset 13) |

Sources: [Colorization/export_onnx.py:43-55](), [Colorization/colorization.py:13-13](), [Colorization/ASSET_ATTRIBUTION.md:12-15]()

## Asset Attribution

- **Original Authors**: Richard Zhang, Phillip Isola, and Alexei A. Efros [Colorization/ASSET_ATTRIBUTION.md:3-4]().
- **Paper**: *Colorful Image Colorization*, ECCV 2016 [Colorization/ASSET_ATTRIBUTION.md:8-8]().
- **License**: BSD-style license [Colorization/ASSET_ATTRIBUTION.md:38-43]().

Sources: [Colorization/ASSET_ATTRIBUTION.md:1-44]()

---

# Page: Image Alignment & Camera Calibration

# Image Alignment & Camera Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CameraCalibration/CMakeLists.txt](CameraCalibration/CMakeLists.txt)
- [CameraCalibration/README.md](CameraCalibration/README.md)
- [CameraCalibration/calibration_utils.hpp](CameraCalibration/calibration_utils.hpp)
- [CameraCalibration/calibration_utils.py](CameraCalibration/calibration_utils.py)
- [CameraCalibration/cameraCalibration.cpp](CameraCalibration/cameraCalibration.cpp)
- [CameraCalibration/cameraCalibration.py](CameraCalibration/cameraCalibration.py)
- [CameraCalibration/cameraCalibrationWithUndistortion.cpp](CameraCalibration/cameraCalibrationWithUndistortion.cpp)
- [CameraCalibration/cameraCalibrationWithUndistortion.py](CameraCalibration/cameraCalibrationWithUndistortion.py)
- [CameraCalibration/requirements.txt](CameraCalibration/requirements.txt)
- [CameraCalibration/tests/assert_cli_failure.cmake](CameraCalibration/tests/assert_cli_failure.cmake)
- [CameraCalibration/tests/run_undistortion_cli.cmake](CameraCalibration/tests/run_undistortion_cli.cmake)
- [CenterofBlob/README.md](CenterofBlob/README.md)
- [Depth-Perception-Using-Stereo-Camera/README.md](Depth-Perception-Using-Stereo-Camera/README.md)
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt](Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp](Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp)
- [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py](Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py)
- [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py](Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py)
- [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py](Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py)
- [Depth-Perception-Using-Stereo-Camera/python/requirements.txt](Depth-Perception-Using-Stereo-Camera/python/requirements.txt)
- [Disparity-Estimation-Using-Deep-Learning/000274_left.png](Disparity-Estimation-Using-Deep-Learning/000274_left.png)
- [Disparity-Estimation-Using-Deep-Learning/000274_right.png](Disparity-Estimation-Using-Deep-Learning/000274_right.png)
- [Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb](Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb)
- [Disparity-Estimation-Using-Deep-Learning/README.md](Disparity-Estimation-Using-Deep-Learning/README.md)
- [Disparity-Estimation-Using-Deep-Learning/pretrained_model_KITTI2012.tar raw=true](Disparity-Estimation-Using-Deep-Learning/pretrained_model_KITTI2012.tar raw=true)
- [Disparity-Estimation-Using-Deep-Learning/requirements.txt](Disparity-Estimation-Using-Deep-Learning/requirements.txt)
- [GOTURN/README.md](GOTURN/README.md)
- [GOTURN/goturn.prototxt](GOTURN/goturn.prototxt)
- [GOTURN/goturnTracker.cpp](GOTURN/goturnTracker.cpp)
- [GOTURN/goturnTracker.py](GOTURN/goturnTracker.py)
- [ImageAlignment-FeatureBased/CMakeLists.txt](ImageAlignment-FeatureBased/CMakeLists.txt)
- [ImageAlignment-FeatureBased/README.md](ImageAlignment-FeatureBased/README.md)
- [ImageAlignment-FeatureBased/align.cpp](ImageAlignment-FeatureBased/align.cpp)
- [ImageAlignment-FeatureBased/align.py](ImageAlignment-FeatureBased/align.py)
- [ImageAlignment-FeatureBased/form.jpg](ImageAlignment-FeatureBased/form.jpg)
- [ImageAlignment-FeatureBased/requirements.txt](ImageAlignment-FeatureBased/requirements.txt)
- [ImageAlignment-FeatureBased/scanned-form.jpg](ImageAlignment-FeatureBased/scanned-form.jpg)
- [ImageAlignment-FeatureBased/tests/check_cpp_cli.cmake](ImageAlignment-FeatureBased/tests/check_cpp_cli.cmake)
- [ImageAlignment-FeatureBased/tests/test_alignment.py](ImageAlignment-FeatureBased/tests/test_alignment.py)
- [UnderstandingLensDistortion/CMakeLists.txt](UnderstandingLensDistortion/CMakeLists.txt)
- [UnderstandingLensDistortion/README.md](UnderstandingLensDistortion/README.md)
- [UnderstandingLensDistortion/Undistort.cpp](UnderstandingLensDistortion/Undistort.cpp)
- [UnderstandingLensDistortion/Undistort.py](UnderstandingLensDistortion/Undistort.py)

</details>



## Purpose and Scope

This document covers the implementation of image alignment and camera calibration techniques in the LearnOpenCV repository. These fundamental computer vision operations serve as building blocks for more complex applications such as panorama stitching, augmented reality, document scanning, and 3D reconstruction.

The page focuses on:
- Feature-based image alignment using ORB.
- Camera calibration using checkerboard patterns to estimate intrinsic and extrinsic parameters.
- Lens distortion correction and image undistortion.
- Stereo vision, disparity estimation, and depth perception.

## Overview of Image Alignment and Camera Calibration

### System Components and Code Entities

The following diagram bridges the high-level computer vision concepts to the specific files and modules used in the codebase.

```mermaid
graph TD
    subgraph "Computer Vision Techniques"
        IA["Image Alignment"] 
        CC["Camera Calibration"]
        SV["Stereo Vision"]
    end
    
    IA --> FBA["Feature-Based Alignment"]
    FBA --> ORBD["cv::ORB"]
    FBA --> BFM["cv::BFMatcher"]
    
    CC --> CBD["Checkerboard Detection"]
    CC --> ICM["Intrinsic Matrix"]
    CC --> DC["Distortion Coefficients"]
    CC --> IU["Undistortion"]
    
    SV --> DE["Disparity Estimation"]
    SV --> DP["Depth Perception"]
    
    subgraph "Code Entities"
        ORBD --- align_cpp["align.cpp"]
        ORBD --- align_py["align.py"]
        CBD --- calib_hpp["calibration_utils.hpp"]
        CBD --- calib_py["calibration_utils.py"]
        IU --- undist_cpp["cameraCalibrationWithUndistortion.cpp"]
        DE --- stereo_cpp["stereo_depth.cpp"]
    end
```

Sources: [ImageAlignment-FeatureBased/align.cpp:70-81](), [CameraCalibration/calibration_utils.hpp:1-20](), [Depth-Perception-Using-Stereo-Camera/README.md:7-11]()

## Image Alignment

Image alignment (or registration) is the process of transforming different sets of data into one coordinate system. The repository primarily focuses on feature-based alignment.

### Feature-Based Image Alignment Pipeline

The implementation uses ORB (Oriented FAST and Rotated BRIEF) to find correspondences between a sensed image and a reference image.

```mermaid
flowchart LR
    subgraph "alignImagesImpl / _align_images_impl"
        direction LR
        A["Grayscale Conversion"] --> B["ORB Feature Detection"]
        B --> C["BFMatcher (Hamming)"]
        C --> D["Match Filtering (Top 15%)"]
        D --> E["findHomography (RANSAC)"]
        E --> F["warpPerspective"]
    end
```

Sources: [ImageAlignment-FeatureBased/align.cpp:50-148](), [ImageAlignment-FeatureBased/align.py:47-114]()

#### Key Implementation Details

| Component | Code Entity | Detail |
| :--- | :--- | :--- |
| **Feature Detector** | `cv::ORB::create(kMaxFeatures)` | Defaults to 500 features. [ImageAlignment-FeatureBased/align.cpp:70]() |
| **Matcher** | `cv::BFMatcher::create(cv::NORM_HAMMING)` | Uses Hamming distance for binary descriptors. [ImageAlignment-FeatureBased/align.cpp:79-81]() |
| **Filtering** | `kGoodMatchPercent` | Retains the top 15% of matches based on distance. [ImageAlignment-FeatureBased/align.cpp:29]() |
| **Transformation** | `cv::findHomography` | Uses RANSAC to be robust against outliers. [ImageAlignment-FeatureBased/align.cpp:131-132]() |
| **Warping** | `cv::warpPerspective` | Applies the 3x3 homography matrix to the input image. [ImageAlignment-FeatureBased/align.cpp:140]() |

Sources: [ImageAlignment-FeatureBased/align.cpp:28-140](), [ImageAlignment-FeatureBased/align.py:12-114]()

## Camera Calibration

Camera calibration is the process of estimating the parameters of a lens and image sensor. These parameters are required to correct lens distortion and to measure the size of objects in world units.

### Calibration Workflow

The calibration logic is shared across scripts via `calibration_utils.hpp` (C++) and `calibration_utils.py` (Python).

```mermaid
flowchart TD
    subgraph "tutorial::calibrate_images"
        A["Load Image Glob"] --> B["findChessboardCorners"]
        B -- "Success" --> C["cornerSubPix Refinement"]
        C --> D["Accumulate objpoints & imgpoints"]
        D --> E["cv::calibrateCamera"]
        E --> F["Return CalibrationResult"]
    end
```

Sources: [CameraCalibration/cameraCalibration.cpp:89-92](), [CameraCalibration/calibration_utils.hpp:1-30]()

#### Parameters and Invariants
The calibration process produces an intrinsic camera matrix and distortion coefficients. For the bundled dataset, the expected results are:
- **Image Size**: 640x480. [CameraCalibration/README.md:159]()
- **RMS Error**: Approximately 0.26 pixels. [CameraCalibration/README.md:160]()
- **Camera Matrix**: Includes focal lengths ($f_x, f_y$) and optical center ($c_x, c_y$). [CameraCalibration/README.md:162-168]()

### Undistortion Methods
The codebase demonstrates two ways to remove lens distortion using the calibrated parameters:
1. **Direct Undistortion**: Using `cv::undistort`. [CameraCalibration/README.md:134]()
2. **Remapping**: Using `cv::initUndistortRectifyMap` followed by `cv::remap`. This is more efficient for video processing as the map is computed once. [CameraCalibration/README.md:135]()

Sources: [CameraCalibration/cameraCalibrationWithUndistortion.cpp:117-123](), [CameraCalibration/README.md:132-136]()

## Stereo Vision & Depth Estimation

The repository extends calibration concepts to stereo camera systems to perceive depth.

### Disparity to Depth Pipeline
Stereo vision relies on the "disparity" (pixel difference) between images taken by two horizontally offset cameras.

```mermaid
graph LR
    subgraph "Stereo Depth Workflow"
        L["Left Image"] --> Rect["Rectification Maps"]
        R["Right Image"] --> Rect
        Rect --> BM["StereoBM (Block Matching)"]
        BM --> Disp["Disparity Map"]
        Disp --> DMap["Depth Map"]
    end
    subgraph "Logic Entities"
        Rect --- stereo_cpp["stereo_depth.cpp"]
        BM --- params_gui["disparity_params_gui.py"]
        DMap --- calib_depth["disparity2depth_calib.py"]
    end
```

Sources: [Depth-Perception-Using-Stereo-Camera/README.md:7-11](), [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40]()

#### Key Stereo Functions
- **`cv::StereoBM`**: Computes disparity using block matching. [Depth-Perception-Using-Stereo-Camera/README.md:7]()
- **Disparity-to-Depth Model**: Implements the relationship `depth = scale / (disparity - minDisparity) + offset`. [Depth-Perception-Using-Stereo-Camera/README.md:68]()
- **Obstacle Avoidance**: Uses depth maps to identify nearby objects in the camera's field of view. [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py:1-20]()

Sources: [Depth-Perception-Using-Stereo-Camera/README.md:7-77]()

## Code Organization

The modules are organized to support both Python and C++ with identical numerical results.

| Directory | Primary Responsibility | Key Files |
| :--- | :--- | :--- |
| `ImageAlignment-FeatureBased/` | ORB-based image registration | `align.cpp`, `align.py` |
| `CameraCalibration/` | Intrinsic/Extrinsic calibration | `cameraCalibration.cpp`, `calibration_utils.hpp` |
| `Depth-Perception-Using-Stereo-Camera/` | Stereo rectification and depth | `stereo_depth.cpp`, `disparity2depth_calib.py` |
| `UnderstandingLensDistortion/` | Visualizing radial/tangential distortion | `Undistort.cpp`, `Undistort.py` |

Sources: [ImageAlignment-FeatureBased/README.md:138-150](), [CameraCalibration/README.md:181-215](), [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:33-43]()

---

# Page: Hough Transform Applications

# Hough Transform Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Hough-Transform/CMakeLists.txt](Hough-Transform/CMakeLists.txt)
- [Hough-Transform/README.md](Hough-Transform/README.md)
- [Hough-Transform/hough_circles.cpp](Hough-Transform/hough_circles.cpp)
- [Hough-Transform/hough_circles.py](Hough-Transform/hough_circles.py)
- [Hough-Transform/hough_lines.cpp](Hough-Transform/hough_lines.cpp)
- [Hough-Transform/hough_lines.py](Hough-Transform/hough_lines.py)

</details>



This document describes the implementation and applications of the Hough Transform techniques in the LearnOpenCV repository for shape detection in images. This page focuses specifically on line and circle detection methods, their underlying algorithms, parameters, and practical usage examples.

## Introduction to Hough Transform

The Hough Transform is a feature extraction technique used in computer vision to detect geometric shapes that can be represented mathematically. The implementation in this repository focuses on two primary applications:

1.  **Hough Line Transform**: For detecting straight lines, specifically using the Probabilistic Hough Transform (`HoughLinesP`).
2.  **Hough Circle Transform**: For detecting circular shapes using the gradient-based method (`HoughCircles`).

Both methods are implemented with parity in C++ and Python, sharing identical preprocessing steps and parameters [Hough-Transform/README.md:1-12]().

```mermaid
graph TD
    subgraph "Preprocessing"
        A["Input Image"] --> B["Grayscale Conversion"]
        B --> C["Blurring"]
    end
    
    subgraph "Line Pipeline"
        C --> D["Canny Edges"]
        D --> E["cv::HoughLinesP"]
        E --> F["Line Segments"]
    end
    
    subgraph "Circle Pipeline"
        C --> G["cv::HoughCircles"]
        G --> H["Circles (x, y, r)"]
    end
    
    F --> I["Visualization & Validation"]
    H --> I
```
Sources: [Hough-Transform/README.md:5-12](), [Hough-Transform/hough_lines.py:113-121](), [Hough-Transform/hough_circles.py:109-117]()

## Hough Line Transform

The Hough Line Transform detects straight lines in images by converting the problem from image space to parameter space using $(\rho, \theta)$ coordinates.

### Implementation Details
The repository implements the Probabilistic Hough Line Transform, which is more efficient as it analyzes a subset of edge points to detect finite line segments [Hough-Transform/README.md:10-10]().

1.  **Preprocessing**: Images are converted to grayscale and smoothed using a Gaussian blur before applying Canny edge detection [Hough-Transform/README.md:9-9]().
2.  **Detection**: The `hough::detectLines` (C++) and `detect_lines` (Python) functions encapsulate the logic for generating the edge map and running the transform [Hough-Transform/hough_lines.cpp:163-163](), [Hough-Transform/hough_lines.py:50-55]().
3.  **Validation**: The system includes a validation suite that generates synthetic images with known horizontal and diagonal lines to ensure the detector recovers correct semantic geometry [Hough-Transform/hough_lines.cpp:146-167](), [Hough-Transform/hough_lines.py:44-59]().

### Key Parameters for Lines
The CLI and functions expose several critical parameters for tuning detection:

| Parameter | Code Variable | Description | Default |
| :--- | :--- | :--- | :--- |
| Accumulator Threshold | `houghThreshold` | Minimum number of votes in parameter space | 50 |
| Min Line Length | `minimumLineLength` | Minimum length of a line segment to be accepted | 40 |
| Max Line Gap | `maximumLineGap` | Maximum allowed gap between points on the same line | 25 |
| Canny Low | `cannyLow` | Lower threshold for Canny edge detector | 50 |
| Canny High | `cannyHigh` | Upper threshold for Canny edge detector | 150 |

Sources: [Hough-Transform/hough_lines.cpp:33-37](), [Hough-Transform/hough_lines.py:93-97](), [Hough-Transform/README.md:73-77]()

## Hough Circle Transform

The Hough Circle Transform detects circular shapes using the `HOUGH_GRADIENT` method, which utilizes the local gradient of edge pixels.

### Implementation Details
1.  **Preprocessing**: Unlike the line detector, the circle detector uses a median blur to reduce noise while preserving edges before the transform [Hough-Transform/README.md:11-11]().
2.  **Detection**: The implementation uses `cv::HoughCircles` which internally calculates image gradients [Hough-Transform/hough_circles.py:109-117]().
3.  **Output**: Detections are returned as a vector/array of `(x, y, radius)` values [Hough-Transform/hough_circles.cpp:150-153]().

### Key Parameters for Circles
| Parameter | Code Variable | Description | Default |
| :--- | :--- | :--- | :--- |
| DP | `dp` | Inverse ratio of the accumulator resolution | 1.2 |
| Min Distance | `min_distance` | Minimum distance between the centers of detected circles | image_height / 4 |
| Param1 | `param1` | Upper Canny threshold for internal edge detection | 120.0 |
| Param2 | `param2` | Accumulator threshold for center detection | 30.0 |
| Radius Bounds | `min_radius`, `max_radius` | Range of circle sizes to search for | 25 - 55 |

Sources: [Hough-Transform/hough_circles.cpp:42-47](), [Hough-Transform/hough_circles.py:87-92](), [Hough-Transform/README.md:79-85]()

## System Architecture

The project is organized into modular utilities and specialized entry points for lines and circles, maintaining strict parity between C++ and Python versions.

```mermaid
graph LR
    subgraph "Python Logic"
        PY_L["hough_lines.py"] --> PY_U["hough_utils.py"]
        PY_C["hough_circles.py"] --> PY_U
    end

    subgraph "C++ Logic"
        CPP_L["hough_lines.cpp"] --> CPP_H["hough_common.hpp"]
        CPP_C["hough_circles.cpp"] --> CPP_H
    end

    subgraph "Validation & Testing"
        PY_TEST["tests/test_hough.py"]
        CPP_TEST["CTest / build/hough_lines --validate"]
    end
```
Sources: [Hough-Transform/README.md:105-122](), [Hough-Transform/CMakeLists.txt:33-52]()

## Usage Instructions

### Python Usage
Detect line segments on the default `lanes.jpg`:
```bash
python3 hough_lines.py --output-dir outputs
```

Detect circles on `brown-eyes.jpg`:
```bash
python3 hough_circles.py --output-dir outputs
```
Sources: [Hough-Transform/README.md:31-47]()

### C++ Usage
The C++ implementation uses CMake for building and provides a similar CLI:
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --config Release

./build/hough_lines --validate
./build/hough_circles --validate
```
Sources: [Hough-Transform/README.md:55-68](), [Hough-Transform/CMakeLists.txt:1-31]()

## Validation Suite
The repository includes a rigorous validation system that checks for semantic accuracy rather than just execution [Hough-Transform/README.md:87-91]().

- **Synthetic Tests**: Generates 256x256 images with mathematically precise lines or circles and verifies the transform recovers them within a 4-pixel tolerance [Hough-Transform/hough_lines.cpp:146-167](), [Hough-Transform/hough_circles.py:26-45]().
- **Regression Tests**: Checks for empty detections, invalid parameters, and missing inputs [Hough-Transform/README.md:102-103]().
- **CI/CD Integration**: Python tests use `unittest` [Hough-Transform/README.md:95-95](), while C++ tests are integrated into `ctest` [Hough-Transform/CMakeLists.txt:33-52]().

Sources: [Hough-Transform/hough_lines.cpp:146-182](), [Hough-Transform/hough_circles.py:23-76](), [Hough-Transform/README.md:87-103]()

---

# Page: Video Stabilization & Optical Flow

# Video Stabilization & Optical Flow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Optical-Flow-in-OpenCV/.gitignore](Optical-Flow-in-OpenCV/.gitignore)
- [Optical-Flow-in-OpenCV/README.md](Optical-Flow-in-OpenCV/README.md)
- [Optical-Flow-in-OpenCV/algorithms/CMakeLists.txt](Optical-Flow-in-OpenCV/algorithms/CMakeLists.txt)
- [Optical-Flow-in-OpenCV/algorithms/__init__.py](Optical-Flow-in-OpenCV/algorithms/__init__.py)
- [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.cpp](Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.cpp)
- [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py](Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py)
- [Optical-Flow-in-OpenCV/algorithms/lucas-kanade.cpp](Optical-Flow-in-OpenCV/algorithms/lucas-kanade.cpp)
- [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py](Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py)
- [Optical-Flow-in-OpenCV/algorithms/main.cpp](Optical-Flow-in-OpenCV/algorithms/main.cpp)
- [Optical-Flow-in-OpenCV/algorithms/optical_flow.hpp](Optical-Flow-in-OpenCV/algorithms/optical_flow.hpp)
- [Optical-Flow-in-OpenCV/demo.py](Optical-Flow-in-OpenCV/demo.py)
- [Optical-Flow-in-OpenCV/requirements.txt](Optical-Flow-in-OpenCV/requirements.txt)
- [VideoStabilization/.gitignore](VideoStabilization/.gitignore)
- [VideoStabilization/CMakeLists.txt](VideoStabilization/CMakeLists.txt)
- [VideoStabilization/README.md](VideoStabilization/README.md)
- [VideoStabilization/requirements.txt](VideoStabilization/requirements.txt)
- [VideoStabilization/tests/check_collision_guard.cmake](VideoStabilization/tests/check_collision_guard.cmake)
- [VideoStabilization/tests/test_video_stabilization.py](VideoStabilization/tests/test_video_stabilization.py)
- [VideoStabilization/video-stabilization-opencv-4-14-5.jpg](VideoStabilization/video-stabilization-opencv-4-14-5.jpg)
- [VideoStabilization/video.mp4](VideoStabilization/video.mp4)
- [VideoStabilization/video_stabilization.cpp](VideoStabilization/video_stabilization.cpp)
- [VideoStabilization/video_stabilization.py](VideoStabilization/video_stabilization.py)

</details>



This section details the implementation of video stabilization using point feature matching and the application of various optical flow algorithms. The repository provides a two-pass stabilization pipeline that estimates camera motion to remove high-frequency jitter, alongside demonstrations of sparse and dense optical flow methods.

## Video Stabilization

The video stabilization pipeline follows a two-pass approach. In the first pass, it estimates the motion between adjacent frames. In the second pass, it smooths this motion trajectory and warps the frames to produce a stabilized output [VideoStabilization/video_stabilization.py:7-9]().

### Motion Estimation Pipeline

The system uses sparse feature tracking to estimate partial-affine camera motion (translation and rotation) between frame pairs [VideoStabilization/video_stabilization.py:112-115]().

1.  **Feature Detection**: Shi-Tomasi corners are detected in the previous frame using `cv2.goodFeaturesToTrack` [VideoStabilization/video_stabilization.py:141-147]().
2.  **Point Tracking**: The detected corners are tracked into the current frame using Pyramidal Lucas-Kanade optical flow via `cv2.calcOpticalFlowPyrLK` [VideoStabilization/video_stabilization.py:156-163]().
3.  **Affine Estimation**: A partial-affine model is estimated from the point correspondences using `cv2.estimateAffinePartial2D` [VideoStabilization/video_stabilization.py:175-180]().
4.  **Decomposition**: The 2x3 affine matrix is decomposed into $dx$, $dy$, and $da$ (angle) [VideoStabilization/video_stabilization.py:192-196]().

### Trajectory Smoothing

The raw motion estimates are accumulated into a trajectory. A moving average filter is then applied to each component ($x$, $y$, and $angle$) independently to remove jitter while retaining intentional camera movement [VideoStabilization/video_stabilization.py:62-74]().

*   **Moving Average**: Implemented using `np.convolve` with a box kernel, utilizing edge padding to maintain output length [VideoStabilization/video_stabilization.py:39-59]().
*   **Smoothing Radius**: A default radius of 50 frames (creating a 101-frame window) is used to balance stabilization and lag [VideoStabilization/video_stabilization.py:36]().

### Video Stabilization Data Flow

The following diagram maps the natural language steps to the specific code entities in `video_stabilization.py`.

```mermaid
graph TD
    subgraph "Pass 1: Motion Estimation"
        A["VideoCapture"] --> B["estimate_transforms()"]
        B --> C["cv2.goodFeaturesToTrack()"]
        C --> D["cv2.calcOpticalFlowPyrLK()"]
        D --> E["cv2.estimateAffinePartial2D()"]
    end

    subgraph "Pass 2: Smoothing & Warping"
        E --> F["smooth_trajectory()"]
        F --> G["moving_average()"]
        G --> H["cv2.warpAffine()"]
        H --> I["fix_border()"]
        I --> J["VideoWriter"]
    end
```
**Sources:** [VideoStabilization/video_stabilization.py:39-196](), [VideoStabilization/video_stabilization.cpp:70-82]()

## Optical Flow

The repository implements four primary optical flow algorithms, categorized into sparse and dense methods. These implementations are available in both Python and C++ [Optical-Flow-in-OpenCV/README.md:12-17]().

### Algorithm Implementations

| Name | Method | OpenCV Function / Class |
|---|---|---|
| `lucaskanade` | Sparse Pyramidal Lucas–Kanade | `cv2.calcOpticalFlowPyrLK` |
| `lucaskanade_dense` | Dense grid via Sparse-to-Dense | `cv2.optflow.calcOpticalFlowSparseToDense` |
| `farneback` | Dense Farnebäck Flow | `cv2.calcOpticalFlowFarneback` |
| `rlof` | Dense Robust Local Optical Flow | `cv2.optflow.calcOpticalFlowDenseRLOF` |

**Sources:** [Optical-Flow-in-OpenCV/README.md:12-17](), [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:39-81]()

### Sparse Optical Flow (`lucaskanade`)
The sparse implementation tracks a limited set of points (up to 100 Shi-Tomasi corners) across frames. It visualizes motion by drawing colored trails and circles at the feature locations [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:42-58]().

### Dense Optical Flow
Dense methods calculate a flow vector for every pixel. The `calculate_dense_flow` function acts as a dispatcher for the various dense algorithms [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:39-43]().

*   **Farneback**: Requires grayscale input and computes flow based on polynomial expansion [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:46-60]().
*   **RLOF**: A more robust method that can operate directly on BGR images [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:75-80]().
*   **Visualization**: The `flow_to_bgr` function converts the 2-channel flow field (x, y) into an HSV representation, where Hue represents direction and Value represents magnitude [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:22-36]().

### Optical Flow System Architecture

This diagram illustrates the relationship between the `demo.py` entry point and the algorithm-specific modules.

```mermaid
graph LR
    [demo.py] -- "algorithm='lucaskanade'" --> [run_lucas_kanade]
    [demo.py] -- "algorithm='farneback'|'rlof'" --> [run_dense_optical_flow]
    
    subgraph "lucas_kanade.py"
        [run_lucas_kanade] --> LK_OP["cv2.calcOpticalFlowPyrLK"]
    end
    
    subgraph "dense_optical_flow.py"
        [run_dense_optical_flow] --> [calculate_dense_flow]
        [calculate_dense_flow] --> FB["cv2.calcOpticalFlowFarneback"]
        [calculate_dense_flow] --> RLOF["cv2.optflow.calcOpticalFlowDenseRLOF"]
        [run_dense_optical_flow] --> [flow_to_bgr]
    end
```
**Sources:** [Optical-Flow-in-OpenCV/demo.py:66-72](), [Optical-Flow-in-OpenCV/algorithms/dense_optical_flow.py:39-81](), [Optical-Flow-in-OpenCV/algorithms/lucas_kanade.py:66-78]()

## Implementation Details

### C++ vs Python Parity
Both the Video Stabilization and Optical Flow projects maintain strict parity between C++ and Python implementations.
*   In C++, the `Options` struct handles CLI arguments [VideoStabilization/video_stabilization.cpp:52-68]().
*   In Python, `argparse` is used for the same purpose [VideoStabilization/video_stabilization.py:21]().
*   Both versions include a `--validate` flag that performs semantic checks, such as ensuring motion is finite and nonzero [VideoStabilization/README.md:63-71]().

### Compatibility Handling
The codebase supports both OpenCV 4.x and 5.x. Because OpenCV 5 relocated certain functions, the C++ code uses preprocessor gates:
*   `estimateAffinePartial2D` is moved from `calib3d` to `geometry` [VideoStabilization/video_stabilization.cpp:26-33]().
*   `goodFeaturesToTrack` is moved from `imgproc` to `features` [VideoStabilization/video_stabilization.cpp:28]().

**Sources:** [VideoStabilization/README.md:21-48](), [VideoStabilization/video_stabilization.cpp:26-33]()

---

# Page: Contour Detection & Shape Analysis

# Contour Detection & Shape Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BlobDetector/blob.cpp](BlobDetector/blob.cpp)
- [BlobDetector/blob.jpg](BlobDetector/blob.jpg)
- [BlobDetector/blob.py](BlobDetector/blob.py)
- [Contour-Detection-using-OpenCV/README.md](Contour-Detection-using-OpenCV/README.md)
- [Contour-Detection-using-OpenCV/cpp/channel_experiments/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/channel_experiments/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/channel_experiments/channel_experiments.cpp](Contour-Detection-using-OpenCV/cpp/channel_experiments/channel_experiments.cpp)
- [Contour-Detection-using-OpenCV/cpp/contour_approximations/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/contour_approximations/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/contour_approximations/contour_approx.cpp](Contour-Detection-using-OpenCV/cpp/contour_approximations/contour_approx.cpp)
- [Contour-Detection-using-OpenCV/cpp/contour_extraction/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/contour_extraction/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/contour_extraction/contour_extraction.cpp](Contour-Detection-using-OpenCV/cpp/contour_extraction/contour_extraction.cpp)
- [Contour-Detection-using-OpenCV/python/channel_experiments/channel_experiments.py](Contour-Detection-using-OpenCV/python/channel_experiments/channel_experiments.py)
- [Contour-Detection-using-OpenCV/python/contour_approximations/contour_approx.py](Contour-Detection-using-OpenCV/python/contour_approximations/contour_approx.py)
- [Contour-Detection-using-OpenCV/python/contour_extraction/contour_extraction.py](Contour-Detection-using-OpenCV/python/contour_extraction/contour_extraction.py)
- [Contour-Detection-using-OpenCV/python/requirements.txt](Contour-Detection-using-OpenCV/python/requirements.txt)
- [ConvexHull/README.md](ConvexHull/README.md)
- [ConvexHull/example.cpp](ConvexHull/example.cpp)
- [ConvexHull/example.py](ConvexHull/example.py)
- [ConvexHull/sample.jpg](ConvexHull/sample.jpg)
- [HuMoments/CMakeLists.txt](HuMoments/CMakeLists.txt)
- [HuMoments/HuMoments.cpp](HuMoments/HuMoments.cpp)
- [HuMoments/HuMoments.py](HuMoments/HuMoments.py)
- [HuMoments/README.md](HuMoments/README.md)
- [HuMoments/images/K0.png](HuMoments/images/K0.png)
- [HuMoments/images/S0.png](HuMoments/images/S0.png)
- [HuMoments/images/S1.png](HuMoments/images/S1.png)
- [HuMoments/images/S2.png](HuMoments/images/S2.png)
- [HuMoments/images/S3.png](HuMoments/images/S3.png)
- [HuMoments/images/S4.png](HuMoments/images/S4.png)
- [HuMoments/images/S5.png](HuMoments/images/S5.png)
- [HuMoments/shapeMatcher.cpp](HuMoments/shapeMatcher.cpp)
- [HuMoments/shapeMatcher.py](HuMoments/shapeMatcher.py)
- [MultiObjectTracker/README.md](MultiObjectTracker/README.md)
- [ObjectDetection-YOLO/CMakeLists.txt](ObjectDetection-YOLO/CMakeLists.txt)
- [ObjectDetection-YOLO/LICENSE](ObjectDetection-YOLO/LICENSE)
- [ObjectDetection-YOLO/README.md](ObjectDetection-YOLO/README.md)
- [ObjectDetection-YOLO/bird.jpg](ObjectDetection-YOLO/bird.jpg)
- [ObjectDetection-YOLO/coco.names](ObjectDetection-YOLO/coco.names)
- [ObjectDetection-YOLO/getModels.sh](ObjectDetection-YOLO/getModels.sh)
- [ObjectDetection-YOLO/object_detection_yolo.py](ObjectDetection-YOLO/object_detection_yolo.py)
- [ObjectDetection-YOLO/run.mp4](ObjectDetection-YOLO/run.mp4)
- [ObjectDetection-YOLO/yolov3.cfg](ObjectDetection-YOLO/yolov3.cfg)
- [QRCode-OpenCV/qrcode-learnopencv.jpg](QRCode-OpenCV/qrcode-learnopencv.jpg)
- [SVM-using-Python/README.md](SVM-using-Python/README.md)
- [Threshold/threshold.cpp](Threshold/threshold.cpp)
- [Threshold/threshold.png](Threshold/threshold.png)
- [Threshold/threshold.py](Threshold/threshold.py)

</details>



This page provides a technical reference for contour detection, shape analysis, and blob detection implementations within the LearnOpenCV repository. It covers the core OpenCV functions for extracting boundaries, approximating shapes, calculating convex hulls, and using Hu Moments for shape matching.

## Overview of Contour Detection

Contour detection is a fundamental technique for object shape analysis and recognition. In OpenCV, contours are represented as a vector of points defining the boundary of an object. The repository provides implementations for extracting these boundaries from binary images using various retrieval modes and approximation methods.

### Core Extraction Pipeline
The standard workflow for contour detection involves converting an image to grayscale, applying thresholding to create a binary image, and then invoking `cv::findContours` (C++) or `cv.findContours` (Python).

### Data Flow for Contour Extraction

```mermaid
graph TD
    subgraph "Input Processing"
        A["Input Image"] --> B["cv::imread (IMREAD_GRAYSCALE)"]
        B --> C["cv::threshold"]
    end

    subgraph "Contour Engine"
        C --> D["cv::findContours"]
        D --> E["Contours (vector of points)"]
        D --> F["Hierarchy (optional)"]
    end

    subgraph "Analysis & Visualization"
        E --> G["cv::drawContours"]
        E --> H["Shape Analysis (Hu Moments/Convex Hull)"]
    end
```
**Sources:** [Contour-Detection-using-OpenCV/cpp/contour_extraction/contour_extraction.cpp:1-25](), [Contour-Detection-using-OpenCV/python/contour_extraction/contour_extraction.py:1-36](), [Threshold/threshold.cpp:17-21]()

## Implementation Details

### Retrieval Modes and Hierarchy
The repository demonstrates different retrieval modes that define how contours are nested:
*   `cv::RETR_LIST`: Retrieves all contours without establishing hierarchical relationships.
*   `cv::RETR_EXTERNAL`: Retrieves only the outermost contours.
*   `cv::RETR_CCOMP`: Retrieves all contours and organizes them into a two-level hierarchy.
*   `cv::RETR_TREE`: Retrieves all contours and reconstructs a full hierarchy of nested contours.

**Performance Note:** OpenCV 4.14+ and OpenCV 5 utilize the parallel **TRUCO** implementation. This fast path is triggered for 8-bit single-channel inputs when using `cv::RETR_LIST` and no hierarchy is requested [Contour-Detection-using-OpenCV/README.md:98-112]().

### Contour Approximation Methods
To reduce the number of points in a contour, OpenCV provides approximation flags:
*   `cv::CHAIN_APPROX_NONE`: Stores all contour points.
*   `cv::CHAIN_APPROX_SIMPLE`: Compresses horizontal, vertical, and diagonal segments, leaving only their end points.

**Sources:** [Contour-Detection-using-OpenCV/README.md:105-109](), [Contour-Detection-using-OpenCV/cpp/contour_approximations/contour_approx.cpp:1-22]()

## Shape Analysis Techniques

### Convex Hull
The Convex Hull is the smallest convex polygon that encloses a set of points (a contour). The implementation uses `cv::convexHull` to compute these boundaries for complex or concave shapes.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `cv::findContours` | Extracts initial point set | [ConvexHull/example.cpp:10-12]() |
| `cv::convexHull` | Computes the convex boundary | [ConvexHull/example.py:25-30]() |
| `--threshold` | Configurable parameter for binary conversion | [ConvexHull/README.md:32-39]() |

**Sources:** [ConvexHull/README.md:1-12](), [ConvexHull/example.cpp:43-52]()

### Hu Moments and Shape Matching
Hu Moments are seven invariant descriptors that are insensitive to translation, scale, and rotation. They are used to compare the similarity between two shapes.

*   **Calculation**: `cv::HuMoments` computes the seven invariants from image moments.
*   **Matching**: `cv::matchShapes` compares two contours or images based on their Hu Moments.

```mermaid
graph LR
    subgraph "Code Entity Space"
        M["cv::moments"]
        H["cv::HuMoments"]
        S["cv::matchShapes"]
    end

    subgraph "Logic Space"
        L1["Calculate Spatial Moments"]
        L2["Derive 7 Invariant Values"]
        L3["Compute Similarity Score"]
    end

    M --- L1
    H --- L2
    S --- L3
```
**Sources:** [HuMoments/README.md:5-9](), [HuMoments/HuMoments.py:30-38](), [HuMoments/shapeMatcher.py:39-51]()

## SimpleBlobDetector Implementation

For detecting circular or blob-like objects, the repository utilizes the `cv::SimpleBlobDetector` class. This detector filters blobs based on physical properties such as area, circularity, convexity, and inertia.

### Configuration Parameters
The detector is configured via `cv::SimpleBlobDetector::Params`:
*   `filterByArea`: Filters based on `minArea` and `maxArea` [BlobDetector/blob.cpp:75-77]().
*   `filterByCircularity`: Measures how close to a circle the blob is (1.0 is a perfect circle) [BlobDetector/blob.py:33-35]().
*   `filterByConvexity`: Ratio of the area of the blob to the area of its convex hull [BlobDetector/blob.cpp:83-85]().
*   `filterByInertiaRatio`: Measures the elongation of the shape [BlobDetector/blob.py:41-43]().

### Execution Example
The detection is performed using the `detect` method, which returns a sequence of `cv::KeyPoint` objects. These are visualized using `cv::drawKeypoints` with the `DRAW_RICH_KEYPOINTS` flag to show the size of each blob.

**Sources:** [BlobDetector/blob.cpp:64-92](), [BlobDetector/blob.py:17-45](), [BlobDetector/blob.py:67-77]()

## Thresholding Techniques
Before contour detection can occur, images must often be segmented via thresholding. The repository demonstrates several `cv::threshold` types:

*   `cv::THRESH_BINARY`: Standard binary thresholding [Threshold/threshold.py:12]().
*   `cv::THRESH_BINARY_INV`: Inverted binary thresholding [Threshold/threshold.cpp:33]().
*   `cv::THRESH_TRUNC`: Truncates intensity values above the threshold [Threshold/threshold.py:28]().
*   `cv::THRESH_TOZERO`: Sets values below the threshold to zero [Threshold/threshold.cpp:41]().

**Sources:** [Threshold/threshold.py:1-38](), [Threshold/threshold.cpp:1-47]()

---

# Page: Deep Learning Models & Architectures

# Deep Learning Models & Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Colormap/colormap.cpp](Colormap/colormap.cpp)
- [EigenFace/EigenFace.cpp](EigenFace/EigenFace.cpp)
- [EigenFace/EigenFace.ipynb](EigenFace/EigenFace.ipynb)
- [EigenFace/EigenFace.py](EigenFace/EigenFace.py)
- [EigenFace/flowchart-eigen-face.jpg](EigenFace/flowchart-eigen-face.jpg)
- [Homography/homography.cpp](Homography/homography.cpp)
- [Homography/homography2.cpp](Homography/homography2.cpp)
- [Homography/perspective-correction.cpp](Homography/perspective-correction.cpp)
- [Homography/virtual-billboard.cpp](Homography/virtual-billboard.cpp)
- [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb](Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb)
- [Keras-Implement-Simple-CNN/README.md](Keras-Implement-Simple-CNN/README.md)
- [Understanding-CNNs/Understanding-CNNs.ipynb](Understanding-CNNs/Understanding-CNNs.ipynb)

</details>



## Purpose and Scope

This page provides an overview of deep learning model architectures and implementations in the LearnOpenCV repository. It serves as a central hub for understanding how various neural network structures—ranging from fundamental Convolutional Neural Networks (CNNs) to specialized medical imaging and face recognition models—are constructed and utilized. For information about specific object detection implementations like YOLO, see [Object Detection & Recognition](#2), and for pose estimation techniques, see [Human Pose & Motion Analysis](#3).

## Overview of Deep Learning Models

The repository contains a diverse collection of deep learning implementations that bridge the gap between academic theory and production-ready code. These models demonstrate the use of popular frameworks such as Keras, TensorFlow, and PyTorch, as well as traditional machine learning integrations with OpenCV.

```mermaid
graph TD
    subgraph "Model Architectures in LearnOpenCV"
        DL["Deep Learning Models"]
        CNN["Convolutional Neural Networks"]
        FACE["Face Recognition & Analysis"]
        MED["Medical Imaging"]
        CLASS["Specialized Classification"]
    end

    DL --> CNN
    DL --> FACE
    DL --> MED
    DL --> CLASS

    subgraph "Code Entities"
        CNN --- KSC["Keras-Implement-Simple-CNN"]
        FACE --- EF["EigenFace/EigenFace.py"]
        MED --- MRN["MRNet-Single-Model"]
        CLASS --- DIG["digits-classification/train_digits.py"]
    end

    subgraph "Core Components"
        KSC --> Sequential["tf.keras.Sequential"]
        EF --> PCA["cv2.PCACompute"]
        MRN --- AlexNet["AlexNet Backbone"]
        DIG --- SVM["cv2.ml.SVM_create"]
    end
```

Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:41-53](), [EigenFace/EigenFace.py:118-118](), [Understanding-CNNs/Understanding-CNNs.ipynb:11-13]()

## Convolutional Neural Networks (CNNs)

CNNs are the primary architecture for image-related tasks in the repository. The educational content focuses on why CNNs are superior to Multi-Layer Perceptrons (MLPs) for images, specifically citing **translation invariance** and **parameter sharing** [Understanding-CNNs/Understanding-CNNs.ipynb:49-52]().

### CNN Architecture Components
A typical CNN implementation in the repository follows a structured pipeline:
1. **Feature Extractor (Backbone)**: A series of convolutional blocks (e.g., `Conv2D`, `MaxPooling2D`) that extract spatial hierarchies [Understanding-CNNs/Understanding-CNNs.ipynb:61-69]().
2. **Classifier (Head)**: Fully connected layers (`Dense`) that map extracted features to class probabilities [Understanding-CNNs/Understanding-CNNs.ipynb:63-65]().

For details, see [Understanding CNNs](#5.1).

### Implementation with Keras
The repository provides a complete workflow for training a CNN on the CIFAR-10 dataset using `tf.keras.layers.Conv2D`, `MaxPooling2D`, and `Dropout` to prevent overfitting [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]().

```mermaid
flowchart LR
    subgraph "Keras CNN Pipeline"
        direction LR
        A["Input: 32x32x3"] --> B["Conv2D + ReLU"]
        B --> C["MaxPooling2D"]
        C --> D["Dropout"]
        D --> E["Flatten"]
        E --> F["Dense (Softmax)"]
    end
```

Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:11-14](), [Keras-Implement-Simple-CNN/README.md:1-5]()

For details, see [Keras CNN for CIFAR Classification](#5.2).

## Face Recognition with EigenFace

The repository implements face recognition using the **EigenFace** algorithm, which applies Principal Component Analysis (PCA) to facial images [EigenFace/EigenFace.ipynb:10-15]().

### Mathematical Representation
A new face $F$ is represented as the average face $F_m$ plus a weighted sum of EigenFaces $F_i$:
$F = F_{m} + \sum \alpha_{i}F_{i}$ [EigenFace/EigenFace.ipynb:19-26]().

### Implementation Details
The Python implementation uses `cv2.PCACompute` to extract eigenvectors from a data matrix of flattened images [EigenFace/EigenFace.py:113-118](). The C++ version utilizes the `cv::PCA` class with `PCA::DATA_AS_ROW` [EigenFace/EigenFace.cpp:175-175]().

| Step | Function/Method | File Reference |
| :--- | :--- | :--- |
| Read Images | `readImages(path)` | [EigenFace/EigenFace.py:9-41]() |
| Data Matrix | `createDataMatrix(images)` | [EigenFace/EigenFace.py:44-65]() |
| PCA Compute | `cv2.PCACompute` | [EigenFace/EigenFace.py:118-118]() |
| Reconstruction | `createNewFace()` | [EigenFace/EigenFace.py:68-87]() |

For details, see [EigenFace for Face Recognition](#5.7).

## Medical Imaging: MRNet

The repository includes implementations for medical diagnosis, specifically the **MRNet** model for detecting ACL tears and other abnormalities in knee MRI scans. This architecture typically leverages transfer learning with an AlexNet backbone to extract features from multiple MRI planes (Axial, Coronal, Sagittal).

For details, see [MRNet for Medical Imaging](#5.6).

## Specialized Classification Tasks

### Digits Classification
A hybrid approach is demonstrated for handwritten digit classification, combining traditional computer vision features with machine learning. It uses **HOG (Histogram of Oriented Gradients)** feature extraction followed by an **SVM (Support Vector Machine)** classifier [digits-classification/train_digits.py:78-95]().

For details, see [Digits Classification](#5.4).

### Character & ImageNet Classification
- **Character Classification**: Focuses on LeNet-style architectures for recognizing text and synthetic characters. For details, see [Character Classification](#5.3).
- **ImageNet Models**: Demonstrates the use of pre-trained state-of-the-art models (ResNet, VGG, MobileNet) available in Keras. For details, see [ImageNet Models with Keras](#5.5).

## Summary of Child Pages

- [Understanding CNNs](#5.1) — Theoretical and visual guide to CNN components.
- [Keras CNN for CIFAR Classification](#5.2) — Practical implementation on the CIFAR-10 dataset.
- [Character Classification](#5.3) — Models for OCR and character recognition.
- [Digits Classification](#5.4) — Handwritten digit recognition using HOG and SVM.
- [ImageNet Models with Keras](#5.5) — Utilizing pre-trained industry-standard models.
- [MRNet for Medical Imaging](#5.6) — Deep learning for MRI diagnostic analysis.
- [EigenFace for Face Recognition](#5.7) — PCA-based facial analysis and reconstruction.

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb](), [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb](), [EigenFace/EigenFace.py](), [EigenFace/EigenFace.cpp]()

---

# Page: Understanding CNNs

# Understanding CNNs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BatchNormalization/README.md](BatchNormalization/README.md)
- [CharClassification/README.md](CharClassification/README.md)
- [ImageMetrics/README.md](ImageMetrics/README.md)
- [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb](Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb)
- [Keras-Implement-Simple-CNN/README.md](Keras-Implement-Simple-CNN/README.md)
- [Understanding-CNNs/Understanding-CNNs.ipynb](Understanding-CNNs/Understanding-CNNs.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive overview of Convolutional Neural Networks (CNNs), explaining their architecture, components, operations, and advantages for image processing tasks. It serves as a foundational resource for understanding how CNNs work and why they are more effective than traditional neural networks for image-related tasks. This material focuses on the conceptual understanding of CNNs and their implementation in Keras for datasets like CIFAR-10.

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb:9-13](), [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:9-14]()

## 1. Motivation for CNNs

### 1.1 Limitations of MLPs for Image Data

Traditional Multilayer Perceptrons (MLPs) face significant challenges when processing image data:

1.  **Lack of Translation Invariance**: MLPs respond differently to the same object when it appears in different positions within an image, making recognition inconsistent [Understanding-CNNs/Understanding-CNNs.ipynb:38-41]().
2.  **Parameter Explosion**: For even modest-sized images, MLPs require an enormous number of parameters. A color image of size 224×224×3 would require 150,528 input neurons. With just three modest hidden layers, this can exceed 300 billion trainable parameters [Understanding-CNNs/Understanding-CNNs.ipynb:44-47]().
3.  **Overfitting Tendency**: The excessive number of parameters makes MLPs highly prone to memorizing training data rather than generalizing [Understanding-CNNs/Understanding-CNNs.ipynb:44-47]().

### 1.2 Advantages of CNNs

CNNs address these limitations through specialized design:

1.  **Parameter Sharing**: The same weights (kernels) are used to process different parts of the input image, significantly reducing the total number of trainable parameters [Understanding-CNNs/Understanding-CNNs.ipynb:49-52]().
2.  **Translation Invariance**: CNNs can detect feature patterns regardless of their position as the kernel moves across the image [Understanding-CNNs/Understanding-CNNs.ipynb:49-52]().
3.  **Hierarchical Feature Learning**: CNNs naturally learn features at increasing levels of abstraction through their layered structure.

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb:34-52]()

## 2. CNN Architecture Components

At a high level, CNN architectures consist of two main components:
1.  **Feature Extractor** (backbone/body): A series of **convolutional blocks** that progressively extract meaningful features from the input image [Understanding-CNNs/Understanding-CNNs.ipynb:63-65]().
2.  **Classifier** (head): Transforms the extracted features into class predictions in the final output layer [Understanding-CNNs/Understanding-CNNs.ipynb:63-65]().

### Architecture Data Flow Diagram

```mermaid
flowchart LR
    subgraph "CNN System Architecture"
        direction LR
        input["Input Image\n(e.g. 224x224x3)"] --> ConvBlock["Convolutional Blocks\n(Feature Extractor)"]
        
        subgraph ConvBlock["Feature Extractor"]
            direction TB
            c1["Conv2D Layer"] --> p1["MaxPooling2D"]
            p1 --> c2["Conv2D Layer"]
            c2 --> p2["MaxPooling2D"]
        end
        
        ConvBlock --> Classifier["Classifier Head"]
        
        subgraph Classifier["Classifier Head"]
            direction TB
            f1["Flatten"] --> d1["Dense (ReLU)"]
            d1 --> dr["Dropout"]
            dr --> d2["Dense (Softmax)"]
        end
        
        Classifier --> output["Class Probabilities"]
    end

    %% Mapping to Keras Entities
    linkStyle 0 stroke-width:2px;
    classDef kerasEntity fill:#f9f,stroke:#333,stroke-width:2px;
    class c1,p1,c2,p2,f1,d1,dr,d2 kerasEntity;
```

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb:61-69](), [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-51]()

## 3. Implementation with Keras

The repository demonstrates CNN implementation using the `tensorflow.keras` API, specifically for the CIFAR-10 dataset [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:46-53]().

### 3.1 Key Keras Layers
*   `Conv2D`: Performs the convolution operation to extract features [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]().
*   `MaxPooling2D`: Reduces spatial dimensions (H, W) while keeping depth constant [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]().
*   `Dropout`: A regularization technique to mitigate overfitting by randomly setting input units to 0 during training [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:12-12]().
*   `Flatten`: Converts multi-dimensional feature maps into a 1D vector for the dense layers [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]().
*   `Dense`: Standard fully connected neural network layer [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]().

### 3.2 CIFAR-10 Classification Workflow
The implementation follows a standard pipeline:
1.  **Data Loading**: Using `cifar10.load_data()` to get 60,000 32x32 color images [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:78-82]().
2.  **Preprocessing**: Normalizing pixel values and converting labels using `to_categorical` [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:51-51]().
3.  **Model Definition**: Utilizing the `Sequential` class to stack layers [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:47-47]().

Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:41-53](), [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:113-117]()

## 4. Convolutional Blocks and Pooling

### 4.1 The Convolution Operation
A small filter (kernel) slides across the input. At each position, it performs element-wise multiplication and sums the result to create an activation map [Understanding-CNNs/Understanding-CNNs.ipynb:100-112]().

### 4.2 Max Pooling
Pooling layers reduce the spatial dimensions of feature maps. `MaxPooling2D` slides a window (typically 2x2) and takes the maximum value, which:
*   Reduces the number of parameters.
*   Makes features robust to small variations in position.
*   Helps prevent overfitting.

```mermaid
flowchart TD
    subgraph "Keras Data Flow"
        input["X_train (32, 32, 3)"] --> conv["Conv2D (3x3 kernels)"]
        conv --> pool["MaxPooling2D (2x2)"]
        pool --> drop["Dropout (Rate: 0.25)"]
        drop --> flat["Flatten"]
        flat --> fc["Dense (128 units)"]
        fc --> out["Dense (10 units, Softmax)"]
    end
    
    %% Entity Search mapping
    subgraph "Code Entities"
        c_code["Conv2D"]
        p_code["MaxPooling2D"]
        d_code["Dropout"]
        f_code["Flatten"]
    end
    
    conv -.-> c_code
    pool -.-> p_code
    drop -.-> d_code
    flat -.-> f_code
```

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb:216-227](), [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48]()

## 5. Advanced Techniques

### 5.1 Batch Normalization
Implemented to improve the speed, performance, and stability of deep neural networks. It normalizes the inputs to a layer for each mini-batch, allowing for higher learning rates and reducing sensitivity to initialization [BatchNormalization/README.md:1-5]().

### 5.2 Image Quality Assessment
The repository also includes tools for No-Reference Image Quality Assessment using `QualityBRISQUE` from OpenCV Contrib, which can be used to evaluate the input quality before feeding it into a CNN [ImageMetrics/README.md:5-9]().

Sources: [BatchNormalization/README.md:1-5](), [ImageMetrics/README.md:15-19]()

## 6. Key CNN Concepts Summary

| Component | Purpose | Keras Class |
| :--- | :--- | :--- |
| **Convolution** | Feature extraction via learned kernels | `Conv2D` |
| **Downsampling** | Reduce spatial size & computation | `MaxPooling2D` |
| **Regularization** | Prevent overfitting by dropping units | `Dropout` |
| **Vectorization** | Bridge between Conv and Dense layers | `Flatten` |
| **Classification** | Final decision making | `Dense` |
| **Normalization** | Stabilize and speed up training | `BatchNormalization` |

Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:48-48](), [BatchNormalization/README.md:1-5]()

---

# Page: Keras CNN for CIFAR Classification

# Keras CNN for CIFAR Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Bag-Of-Tricks-For-Image-Classification/README.md](Bag-Of-Tricks-For-Image-Classification/README.md)
- [Bag-Of-Tricks-For-Image-Classification/bag-of-tricks-colab.ipynb](Bag-Of-Tricks-For-Image-Classification/bag-of-tricks-colab.ipynb)
- [Bag-Of-Tricks-For-Image-Classification/main.py](Bag-Of-Tricks-For-Image-Classification/main.py)
- [Bag-Of-Tricks-For-Image-Classification/model/augmentations.py](Bag-Of-Tricks-For-Image-Classification/model/augmentations.py)
- [Bag-Of-Tricks-For-Image-Classification/model/losses.py](Bag-Of-Tricks-For-Image-Classification/model/losses.py)
- [Bag-Of-Tricks-For-Image-Classification/model/model.py](Bag-Of-Tricks-For-Image-Classification/model/model.py)
- [Bag-Of-Tricks-For-Image-Classification/requirements.txt](Bag-Of-Tricks-For-Image-Classification/requirements.txt)
- [Bag-Of-Tricks-For-Image-Classification/split_food-101.py](Bag-Of-Tricks-For-Image-Classification/split_food-101.py)
- [Bag-Of-Tricks-For-Image-Classification/utils/args.py](Bag-Of-Tricks-For-Image-Classification/utils/args.py)
- [EfficientNet/EfficientNet_ResNet50.ipynb](EfficientNet/EfficientNet_ResNet50.ipynb)
- [EfficientNet/README.md](EfficientNet/README.md)
- [Keras-ImageNet-Models/README.md](Keras-ImageNet-Models/README.md)
- [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb](Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb)
- [Keras-Implement-Simple-CNN/README.md](Keras-Implement-Simple-CNN/README.md)
- [UI-cvui/README.md](UI-cvui/README.md)
- [Understanding-CNNs/Understanding-CNNs.ipynb](Understanding-CNNs/Understanding-CNNs.ipynb)

</details>



This document provides a technical overview of implementing Convolutional Neural Networks (CNNs) in Keras for image classification on the CIFAR-10 dataset. CNNs are specifically designed to process image data by leveraging operations that extract spatial features while maintaining translation invariance [Understanding-CNNs/Understanding-CNNs.ipynb:49-50]().

## 1. Motivation for CNNs over MLPs

While Multilayer Perceptrons (MLPs) can be used for simple image tasks, they face significant limitations with complex color datasets like CIFAR:
*   **Translation Invariance**: MLPs respond differently if the main content of an image is shifted, leading to unreliable results [Understanding-CNNs/Understanding-CNNs.ipynb:38-39]().
*   **Parameter Explosion**: MLPs use a single neuron for every input pixel. For a standard color image (e.g., 224x224x3), even a modest MLP would exceed 300 billion parameters, making it prone to overfitting [Understanding-CNNs/Understanding-CNNs.ipynb:44-45]().
*   **Parameter Sharing**: CNNs solve this by using the same weights (kernels) across different parts of the image, significantly reducing the total number of trainable parameters [Understanding-CNNs/Understanding-CNNs.ipynb:50-50]().

Sources: [Understanding-CNNs/Understanding-CNNs.ipynb:34-53]()

## 2. Dataset and Configuration

### 2.1 CIFAR-10 Dataset
The CIFAR-10 dataset consists of 60,000 32x32 color images across 10 classes (airplane, automobile, bird, cat, deer, dog, frog, horse, ship, truck) [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:76-82]().

| Dataset Split | Samples | Shape |
| :--- | :--- | :--- |
| Training Set | 50,000 | (50000, 32, 32, 3) |
| Test Set | 10,000 | (10000, 32, 32, 3) |

Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:102-117]()

### 2.2 Preprocessing
Images are normalized to a range of [0, 1] by dividing pixel values by 255.0 [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:216-217](). Labels are converted to one-hot encoded vectors using `to_categorical` [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:51-51]().

## 3. System Architecture and Data Flow

The architecture follows a standard CNN pattern: an upstream **feature extractor** (backbone) followed by a downstream **classifier** (head) [Understanding-CNNs/Understanding-CNNs.ipynb:63-63]().

### 3.1 Entity Relationship Diagram
This diagram bridges the natural language components to the Keras classes used in the implementation.

```mermaid
graph TD
    subgraph "Keras Entity Space"
        Sequential["tf.keras.Sequential"]
        Conv2D["tf.keras.layers.Conv2D"]
        MaxPool["tf.keras.layers.MaxPooling2D"]
        Dropout["tf.keras.layers.Dropout"]
        Flatten["tf.keras.layers.Flatten"]
        Dense["tf.keras.layers.Dense"]
    end

    subgraph "Logical Architecture"
        Backbone["Feature Extractor (Backbone)"]
        Head["Classifier (Head)"]
    end

    Sequential --> Backbone
    Sequential --> Head

    Backbone --> Conv2D
    Backbone --> MaxPool
    Backbone --> Dropout

    Head --> Flatten
    Head --> Dense
    Head --> Dropout
```
Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:46-53](), [Understanding-CNNs/Understanding-CNNs.ipynb:63-65]()

### 3.2 Model Implementation Details
The implementation uses a `Sequential` model containing two convolutional blocks [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:404-432]().

```mermaid
flowchart TD
    Input["Input: 32x32x3"] --> C1["Conv2D (32 filters, 3x3)"]
    C1 --> C2["Conv2D (32 filters, 3x3)"]
    C2 --> P1["MaxPooling2D (2x2)"]
    P1 --> D1["Dropout (0.25)"]
    
    D1 --> C3["Conv2D (64 filters, 3x3)"]
    C3 --> C4["Conv2D (64 filters, 3x3)"]
    C4 --> P2["MaxPooling2D (2x2)"]
    P2 --> D2["Dropout (0.25)"]
    
    D2 --> Flat["Flatten"]
    Flat --> Dense1["Dense (512, ReLU)"]
    Dense1 --> D3["Dropout (0.5)"]
    D3 --> Out["Dense (10, Softmax)"]
```
Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:404-432]()

## 4. Advanced Architectures and Transfer Learning

Beyond simple CNNs, the repository demonstrates the use of State-of-the-Art models for image classification.

### 4.1 VGG-16
VGG-16 consists of five convolutional blocks. As data passes through, spatial dimensions are reduced while the number of channels (depth) is increased [Understanding-CNNs/Understanding-CNNs.ipynb:65-69]().

### 4.2 EfficientNet
The repository includes implementations for `EfficientNetB0` through `EfficientNetB3` [EfficientNet/EfficientNet_ResNet50.ipynb:92-97](). These models are often used with pre-trained `weights='imagenet'` for transfer learning [EfficientNet/EfficientNet_ResNet50.ipynb:125-125]().

### 4.3 Training Tricks (PyTorch Lightning)
For production-grade classification, the `LitFood101` module [Bag-Of-Tricks-For-Image-Classification/model/model.py:27-27]() demonstrates several "tricks":
*   **Label Smoothing**: Implemented via `LabelSmoothingLoss` [Bag-Of-Tricks-For-Image-Classification/model/model.py:45-47]().
*   **Mixup Augmentation**: Implemented in `mixup_batch` to combine image pairs and their labels [Bag-Of-Tricks-For-Image-Classification/model/model.py:160-176]().
*   **Knowledge Distillation**: Uses a teacher model (e.g., ResNet50) to train a smaller student model (e.g., ResNet18) [Bag-Of-Tricks-For-Image-Classification/main.py:37-42]().
*   **Cosine Annealing**: A learning rate scheduler that follows a cosine curve [Bag-Of-Tricks-For-Image-Classification/model/model.py:109-112]().

## 5. Model Evaluation and Prediction

Models are compiled using `Adam` optimizer and `categorical_crossentropy` loss [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:448-451]().

### 5.1 Training Workflow
The training process involves a `validation_split` to monitor for overfitting during the `fit` process [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:528-534]().

```mermaid
sequenceDiagram
    participant Data as CIFAR-10 Data
    participant Model as Keras CNN Model
    participant Opt as Adam Optimizer
    participant Metric as Accuracy/Loss

    Data->>Model: Batch of 32x32x3 images
    Model->>Metric: Calculate Loss (CrossEntropy)
    Metric->>Opt: Backpropagate Gradients
    Opt->>Model: Update Weights
    Model->>Metric: Evaluate on Validation Split
```
Sources: [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:448-534]()

### 5.2 Prediction
Predictions return a probability distribution via the `Softmax` layer. The final class is determined using `np.argmax` on the prediction array [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb:696-704]().

Sources:
- [Understanding-CNNs/Understanding-CNNs.ipynb]()
- [Keras-Implement-Simple-CNN/Keras-Implement-Simple-CNN.ipynb]()
- [EfficientNet/EfficientNet_ResNet50.ipynb]()
- [Bag-Of-Tricks-For-Image-Classification/model/model.py]()
- [Bag-Of-Tricks-For-Image-Classification/main.py]()

---

# Page: Character Classification

# Character Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BatchNormalization/README.md](BatchNormalization/README.md)
- [CharClassification/README.md](CharClassification/README.md)
- [ImageMetrics/README.md](ImageMetrics/README.md)
- [digits-classification/common.py](digits-classification/common.py)
- [digits-classification/digits.png](digits-classification/digits.png)
- [digits-classification/train_digits.cpp](digits-classification/train_digits.cpp)
- [digits-classification/train_digits.py](digits-classification/train_digits.py)
- [tracking/videos/chaplin.mp4](tracking/videos/chaplin.mp4)

</details>



## Purpose and Scope

This document details the character classification systems in the LearnOpenCV repository. It covers deep learning approaches using synthetic datasets and modified LeNet architectures, as well as classical machine learning approaches using HOG features and SVMs. The page also details image quality metrics for evaluation and batch normalization techniques used to stabilize training.

For general information about CNN architectures, see [Understanding CNNs](5.1). For digit-specific classification systems, see [Digits Classification](5.4).

## System Overview

The repository provides two primary paths for character and digit classification:
1.  **Deep Learning Path**: Uses a synthetic dataset and a modified LeNet CNN [CharClassification/README.md:1-30]().
2.  **Classical ML Path**: Uses HOG (Histogram of Oriented Gradients) features and SVM (Support Vector Machine) for handwritten digits [digits-classification/train_digits.py:78-133]().

### Character Classification Workflow (Deep Learning)

```mermaid
flowchart LR
    subgraph "Synthetic Data Generation"
        bg["Background Images"]
        fonts["Font Library"]
        crop["Background Cropping"]
        text["Text Rendering"]
        aug["Image Augmentation"]
    end
    
    subgraph "Model Training"
        data["Training Dataset"]
        lenet["Modified LeNet CNN"]
        train["Training Process"]
        model["Trained Model"]
    end
    
    subgraph "Prediction"
        img["Input Image"]
        pred["Character Prediction"]
        out["Output Class"]
    end
    
    bg --> crop
    fonts --> text
    crop --> text
    text --> aug
    aug --> data
    data --> train
    lenet --> train
    train --> model
    img --> pred
    model --> pred
    pred --> out
```
Sources: [CharClassification/README.md:1-36]()

## Synthetic Dataset Generation

The system uses `generate-images.py` to create a large training dataset without manual labeling. This approach provides complete control over character variations and backgrounds [CharClassification/README.md:20-24]().

### Dataset Generation Process
1.  **Background Processing**: The script generates `light_background_crops` and `dark_background_crops` (32x32 pixels) [CharClassification/README.md:24-24]().
2.  **Character Rendering**: Randomly selected fonts from Google Fonts are used to render text onto backgrounds [CharClassification/README.md:16-24]().
3.  **Augmentation**: Artifacts such as blur, noise, and distortion are added to improve model robustness [CharClassification/README.md:24-24]().

**Data Split Configuration**:
*   **Training**: `OUTPUT_DIR = 'train/'`, `NUM_IMAGES_PER_CLASS = 800` [CharClassification/README.md:24-24]().
*   **Testing**: `OUTPUT_DIR = 'test/'`, `NUM_IMAGES_PER_CLASS = 200` [CharClassification/README.md:24-24]().

Sources: [CharClassification/README.md:10-24]()

## Digit Classification (HOG + SVM)

For specific handwritten digit classification (0-9), the repository implements a pipeline using OpenCV's `ml` module and `HOGDescriptor`.

### Implementation Entities

| Function/Class | Role | Source |
| :--- | :--- | :--- |
| `deskew()` | Corrects the tilt of digits using image moments to improve HOG feature consistency. | [digits-classification/train_digits.py:28-35]() |
| `cv2.HOGDescriptor` | Extracts local shape information. Default `winSize` is (20,20). | [digits-classification/train_digits.py:78-94]() |
| `svmInit()` | Configures a `cv2.ml.SVM` with RBF kernel and specific C/Gamma parameters. | [digits-classification/train_digits.py:37-44]() |
| `svmTrain()` | Trains the model using `cv2.ml.ROW_SAMPLE`. | [digits-classification/train_digits.py:46-48]() |

### HOG-SVM Data Flow

```mermaid
graph TD
    A["digits.png (5000 digits)"] --> B["split2d() / load_digits()"]
    B --> C["deskew() using cv2.moments"]
    C --> D["HOGDescriptor.compute()"]
    D --> E["svmTrain() with RBF Kernel"]
    E --> F["svmPredict() & Accuracy Calculation"]
    F --> G["mosaic() for Visualization"]
```
Sources: [digits-classification/train_digits.py:101-141](), [digits-classification/train_digits.cpp:174-217]()

## Image Metrics for Evaluation

Evaluation of classification performance often requires assessing the quality of input images. The repository includes a `QualityBRISQUE` implementation for No-Reference Image Quality Assessment (IQA) [ImageMetrics/README.md:5-9]().

*   **Metric**: BRISQUE (Blind/Referenceless Image Spatial Quality Evaluator).
*   **OpenCV Module**: `cv::quality::QualityBRISQUE` [ImageMetrics/README.md:7-9]().
*   **Interpretation**: Lower scores generally indicate fewer natural-image distortions [ImageMetrics/README.md:8-9]().
*   **Implementation**: Python script `brisquequality.py` and C++ `brisquequality.cpp` [ImageMetrics/README.md:47-75]().

Sources: [ImageMetrics/README.md:1-19]()

## Batch Normalization

To improve the training speed and stability of deep character classification models, Batch Normalization is employed.

*   **Function**: Normalizes the activations of the previous layer at each batch, maintaining the mean activation close to 0 and the activation standard deviation close to 1 [BatchNormalization/README.md:1-5]().
*   **Benefits**: Reduces internal covariate shift and allows for higher learning rates.

Sources: [BatchNormalization/README.md:1-7]()

## Usage Instructions

### Deep Learning Pipeline
1.  **Generate Data**: `python3 generate-images.py` [CharClassification/README.md:22-22]().
2.  **Train**: `python3 train_model.py` [CharClassification/README.md:30-30]().
3.  **Predict**: `python3 make_predictions.py <image_path>` [CharClassification/README.md:36-36]().

### Classical Digit Pipeline
1.  **C++ Build**: Use CMake to compile `train_digits.cpp` [digits-classification/train_digits.cpp:1-5]().
2.  **Python Execution**: `python digits-classification/train_digits.py` [digits-classification/train_digits.py:1-5]().

### Image Quality Assessment
1.  **Python**: `python ImageMetrics/Python/brisquequality.py <image_path>` [ImageMetrics/README.md:47-49]().
2.  **C++**: `./ImageMetrics/C++/build/brisquequality <image_path>` [ImageMetrics/README.md:74-76]().

Sources: [CharClassification/README.md:10-36](), [ImageMetrics/README.md:47-76]()

---

# Page: Digits Classification

# Digits Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [digits-classification/common.py](digits-classification/common.py)
- [digits-classification/digits.png](digits-classification/digits.png)
- [digits-classification/train_digits.cpp](digits-classification/train_digits.cpp)
- [digits-classification/train_digits.py](digits-classification/train_digits.py)
- [tracking/videos/chaplin.mp4](tracking/videos/chaplin.mp4)

</details>



## Purpose and Scope

This document describes the Digits Classification system, which implements handwritten digit recognition using machine learning techniques. The system trains and evaluates a Support Vector Machine (SVM) classifier with Histogram of Oriented Gradients (HOG) features to recognize handwritten digits (0-9). The implementation is available in both C++ and Python, with identical functionality and approach, utilizing the OpenCV Machine Learning (`ml`) module.

Sources: [digits-classification/train_digits.cpp:1-9](), [digits-classification/train_digits.py:1-9]()

## System Architecture

The Digits Classification system follows a standard machine learning pipeline for image classification:

```mermaid
flowchart LR
    A["Input: digits.png"] --> B["Data Splitting"]
    B --> C1["Training Data (90%)"]
    B --> C2["Test Data (10%)"]
    C1 --> D1["deskew()"]
    C2 --> D2["deskew()"]
    D1 --> E1["HOGDescriptor::compute()"]
    D2 --> E2["HOGDescriptor::compute()"]
    E1 --> F["SVM::train()"]
    F --> G["Trained SVM Model"]
    E2 --> H["SVM::predict()"]
    G --> H
    H --> I["SVMevaluate()"]
```

The system processes a single input image (`digits.png`) containing 5000 digit samples, splits them for training and testing, preprocesses them using deskewing, extracts HOG features, trains an SVM model, and evaluates its performance.

Sources: [digits-classification/train_digits.cpp:174-216](), [digits-classification/train_digits.py:99-140]()

## Components and Entities

The following diagram bridges the natural language concepts to the specific code entities used in the implementation.

```mermaid
flowchart TD
    subgraph Preprocessing["Preprocessing Space"]
        DS["Deskewing Logic"] -- "implemented by" --> deskew_func["deskew()"]
    end

    subgraph FeatureExtraction["Feature Space"]
        HOG_desc["HOG Features"] -- "managed by" --> HOG_class["cv::HOGDescriptor"]
        HOG_calc["Feature Calculation"] -- "calls" --> HOG_compute["hog.compute()"]
    end

    subgraph ML_Space["Machine Learning Space"]
        SVM_logic["SVM Classifier"] -- "instance of" --> SVM_ptr["cv::ml::SVM"]
        SVM_init["Model Setup"] -- "handled by" --> svmInit_func["svmInit()"]
        SVM_train["Model Training"] -- "handled by" --> svmTrain_func["svmTrain()"]
        SVM_predict["Inference"] -- "handled by" --> svmPredict_func["svmPredict()"]
    end

    deskew_func --> HOG_compute
    HOG_compute --> svmTrain_func
    svmTrain_func --> svmPredict_func
```

Sources: [digits-classification/train_digits.cpp:15-26](), [digits-classification/train_digits.cpp:82-95](), [digits-classification/train_digits.cpp:139-160](), [digits-classification/train_digits.py:28-52]()

### Dataset Handling

The system uses a single image file `digits.png` which contains 5000 handwritten digits arranged in a grid of 50 rows and 100 columns.

- **Digit Dimensions**: Each digit is `SZ = 20` pixels. [digits-classification/train_digits.cpp:12]()
- **Class Organization**: There are 10 classes (0-9), with 500 examples per class. [digits-classification/train_digits.py:8]()
- **Data Splitting**: 
    - In C++, the first 90% of columns are used for training, and the remaining 10% for testing. [digits-classification/train_digits.cpp:37-44]()
    - In Python, the data is shuffled using `np.random.RandomState` before splitting. [digits-classification/train_digits.py:107-109]()

Sources: [digits-classification/train_digits.cpp:28-65](), [digits-classification/train_digits.py:22-26]()

### Preprocessing: Deskewing

Deskewing corrects the orientation of handwritten digits by using image moments to align them vertically.

| Step | Operation | Code Reference |
| :--- | :--- | :--- |
| 1 | Calculate Image Moments | `moments(img)` [digits-classification/train_digits.cpp:16]() |
| 2 | Compute Skew | `m.mu11/m.mu02` [digits-classification/train_digits.cpp:20]() |
| 3 | Define Transform | `Mat warpMat = (Mat_<float>(2,3) << 1, skew, -0.5*SZ*skew, 0, 1, 0)` [digits-classification/train_digits.cpp:21]() |
| 4 | Apply Affine Warp | `warpAffine(...)` with `WARP_INVERSE_MAP` [digits-classification/train_digits.cpp:23]() |

Sources: [digits-classification/train_digits.cpp:15-26](), [digits-classification/train_digits.py:28-35]()

### Feature Extraction: HOG

Histogram of Oriented Gradients (HOG) captures the structural shape of the digits. The `HOGDescriptor` is configured with specific spatial parameters:

- **Window Size**: 20x20 [digits-classification/train_digits.cpp:83]()
- **Block Size**: 8x8 [digits-classification/train_digits.cpp:84]()
- **Block Stride**: 4x4 [digits-classification/train_digits.cpp:85]()
- **Cell Size**: 8x8 [digits-classification/train_digits.cpp:86]()
- **Bins**: 9 orientations [digits-classification/train_digits.cpp:87]()

The feature vectors are computed using `hog.compute()` and then flattened into a training matrix `trainMat` of type `CV_32FC1`.

Sources: [digits-classification/train_digits.cpp:82-111](), [digits-classification/train_digits.cpp:113-127](), [digits-classification/train_digits.py:78-94]()

### Classification: SVM

The classification is performed by `cv::ml::SVM`. 

- **Kernel**: `SVM::RBF` (Radial Basis Function). [digits-classification/train_digits.cpp:144]()
- **Type**: `SVM::C_SVC` (C-Support Vector Classification). [digits-classification/train_digits.cpp:145]()
- **Hyperparameters**: Initialized with `C = 12.5` and `gamma = 0.5`. [digits-classification/train_digits.cpp:198]()
- **Persistence**: The C++ implementation saves the trained model to `results/eyeGlassClassifierModel.yml`. [digits-classification/train_digits.cpp:154]()

Sources: [digits-classification/train_digits.cpp:139-160](), [digits-classification/train_digits.py:37-52]()

## Implementation Details

### Data Flow and Transformation

The following diagram illustrates the transformation of data from raw pixels to prediction results.

```mermaid
flowchart TD
    IMG["Mat img (digits.png)"] -- "loadTrainTestLabel()" --> CELLS["vector<Mat> trainCells"]
    CELLS -- "CreateDeskewedTrainTest()" --> DESKEW["vector<Mat> deskewedTrainCells"]
    DESKEW -- "hog.compute()" --> HOG_VEC["vector<vector<float>> trainHOG"]
    HOG_VEC -- "ConvertVectortoMatrix()" --> MAT["Mat trainMat (CV_32FC1)"]
    MAT -- "svm->train()" --> MODEL["Ptr<SVM> model"]
    MODEL -- "svm->predict()" --> RESP["Mat testResponse"]
```

Sources: [digits-classification/train_digits.cpp:176-207](), [digits-classification/train_digits.py:103-136]()

### Accuracy Evaluation

The accuracy is calculated by comparing predicted responses against ground truth labels.
- In C++, `SVMevaluate` iterates through `testResponse` rows and increments a counter for matches. [digits-classification/train_digits.cpp:162-171]()
- In Python, `svmEvaluate` uses NumPy vectorization `(labels == predictions).mean()` and generates a 10x10 confusion matrix. [digits-classification/train_digits.py:53-63]()

### Visualization (Python)

The Python implementation provides a visual summary using the `mosaic` function from `common.py`.
- Misclassified digits are identified by checking `predictions == labels`. [digits-classification/train_digits.py:65]()
- Incorrectly predicted images are highlighted by zeroing out the blue and green channels (`img[...,:2] = 0`), leaving only red. [digits-classification/train_digits.py:68]()
- The final result is saved as `digits-classification.jpg`. [digits-classification/train_digits.py:138]()

Sources: [digits-classification/train_digits.py:64-71](), [digits-classification/common.py:211-225]()

## Usage

### C++ Execution
The C++ implementation requires the `digits.png` file to be present in the working directory. It outputs the SVM parameters and the final accuracy percentage to the console.
Sources: [digits-classification/train_digits.cpp:11](), [digits-classification/train_digits.cpp:212-215]()

### Python Execution
The Python script utilizes `common.py` for utility functions. It displays a visual window titled "Vis" showing the classification results.
Sources: [digits-classification/train_digits.py:11](), [digits-classification/train_digits.py:139]()

---

# Page: ImageNet Models with Keras

# ImageNet Models with Keras

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Image-Classification-in-PyTorch/README.md](Image-Classification-in-PyTorch/README.md)
- [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb](Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb)
- [Inference-for-PyTorch-Models/ONNX-Caffe2/PyTorch_Inference.ipynb](Inference-for-PyTorch-Models/ONNX-Caffe2/PyTorch_Inference.ipynb)
- [Inference-for-PyTorch-Models/ONNX-Caffe2/PyTorch_to_ONNX_for_Inference.ipynb](Inference-for-PyTorch-Models/ONNX-Caffe2/PyTorch_to_ONNX_for_Inference.ipynb)
- [Inference-for-PyTorch-Models/ONNX-Caffe2/README.md](Inference-for-PyTorch-Models/ONNX-Caffe2/README.md)
- [Inference-for-PyTorch-Models/ONNX-Caffe2/environment.yml](Inference-for-PyTorch-Models/ONNX-Caffe2/environment.yml)
- [Inference-for-PyTorch-Models/ONNX-Caffe2/giraffe.jpg](Inference-for-PyTorch-Models/ONNX-Caffe2/giraffe.jpg)
- [Keras-ImageNet-Models/README.md](Keras-ImageNet-Models/README.md)
- [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb](Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb)
- [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning_colab.ipynb](Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning_colab.ipynb)
- [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/README.md](Medical_Multi-label_Classification_with_PyTorch_&_Lightning/README.md)
- [PyTorch-Multi-Label-Image-Classification/README.md](PyTorch-Multi-Label-Image-Classification/README.md)
- [PyTorch-Multi-Label-Image-Classification/dataset.py](PyTorch-Multi-Label-Image-Classification/dataset.py)
- [PyTorch-Multi-Label-Image-Classification/export_to_triton.py](PyTorch-Multi-Label-Image-Classification/export_to_triton.py)
- [PyTorch-Multi-Label-Image-Classification/model.py](PyTorch-Multi-Label-Image-Classification/model.py)
- [PyTorch-Multi-Label-Image-Classification/requirements.txt](PyTorch-Multi-Label-Image-Classification/requirements.txt)
- [PyTorch-Multi-Label-Image-Classification/split_data.py](PyTorch-Multi-Label-Image-Classification/split_data.py)
- [PyTorch-Multi-Label-Image-Classification/test.py](PyTorch-Multi-Label-Image-Classification/test.py)
- [PyTorch-Multi-Label-Image-Classification/train.py](PyTorch-Multi-Label-Image-Classification/train.py)
- [UI-cvui/README.md](UI-cvui/README.md)

</details>



This document provides a comprehensive guide to using pre-trained ImageNet models with Keras in TensorFlow. It explains how to load, preprocess images for, and make predictions with popular CNN architectures that have been pre-trained on the ImageNet dataset. Additionally, it covers advanced topics such as transfer learning for specialized datasets and multi-label classification using multi-output heads.

## Introduction to Pre-trained ImageNet Models

Pre-trained ImageNet models are deep convolutional neural networks that have been trained on the ImageNet dataset, which contains over 14 million images across 1,000 categories. These models can be used for image classification tasks directly or as feature extractors for transfer learning. Keras provides easy access to several state-of-the-art ImageNet-trained models.

```mermaid
flowchart TD
    A["ImageNet Dataset"]
    B["Pre-trained Models"]
    C["Image Classification"]
    D["Transfer Learning"]
    
    A -->|"trained on"| B
    B -->|"used for"| C
    B -->|"feature extraction for"| D
    
    subgraph "Available Models"
        VGG["VGG16"]
        RES["ResNet50"]
        MOB["MobileNet"]
        INC["InceptionV3"]
        EFF["EfficientNetV2"]
    end
    
    B --- VGG
    B --- RES
    B --- MOB
    B --- INC
    B --- EFF
```

Sources: [Keras-ImageNet-Models/README.md:1-3](), [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb:58-60]()

## Available Models in Keras

Keras provides several pre-trained ImageNet models through the `tensorflow.keras.applications` module. Each model has specific architecture, size, accuracy, and speed characteristics:

| Model | Top-5 Accuracy | Parameters | Size | Relative Speed |
|-------|---------------|------------|------|---------------|
| VGG16 | 90.1% | 138M | ~528MB | Slow |
| ResNet50 | 92.1% | 25.6M | ~98MB | Medium |
| MobileNet | 89.5% | 4.2M | ~16MB | Fast |
| InceptionV3 | 93.7% | 23.9M | ~92MB | Medium |
| EfficientNetV2-S | - | ~21M | - | Optimized |

```mermaid
graph TB
    subgraph "Model Comparison"
        direction TB
        A["Parameter Size"]
        B["Accuracy"]
        C["Inference Speed"]
        
        A --> D["VGG16 (138M)"]
        A --> E["ResNet50 (25.6M)"]
        A --> F["InceptionV3 (23.9M)"]
        A --> G["MobileNet (4.2M)"]
        
        B --> H["InceptionV3 (93.7%)"]
        B --> I["ResNet50 (92.1%)"]
        B --> J["VGG16 (90.1%)"]
        B --> K["MobileNet (89.5%)"]
        
        C --> L["MobileNet (Fastest)"]
        C --> M["ResNet50/InceptionV3"]
        C --> N["VGG16 (Slowest)"]
    end
```

Sources: [Keras-ImageNet-Models/README.md:1-3](), [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb:64-66]()

## Transfer Learning Implementation

Transfer learning involves taking a pre-trained model and adapting it to a new, often smaller, dataset. This is typically done by freezing the early layers (which capture general features like edges) and replacing the final classification head.

### Example: Fine-tuning ResNet50
The following logic demonstrates how to modify a `resnet50` model for a 10-class problem like Caltech-10:

1. **Load Base Model**: Initialize `models.resnet50(pretrained=True)` [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:141-141]().
2. **Freeze Weights**: Set `param.requires_grad = False` for all layers [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:154-155]().
3. **Replace Head**: Extract `in_features` from the final `fc` layer and append a new `nn.Sequential` block containing `Linear`, `ReLU`, `Dropout`, and a final `Linear` layer matching `num_classes` [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:167-175]().

```mermaid
graph LR
    subgraph "Base Model (Frozen)"
        A["Input Layer"] --> B["Convolutional Blocks"]
        B --> C["Feature Map"]
    end
    subgraph "Custom Head (Trainable)"
        C --> D["Linear (256)"]
        D --> E["ReLU/Dropout"]
        E --> F["Linear (num_classes)"]
        F --> G["LogSoftmax"]
    end
```

Sources: [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:140-181]()

## Multi-Label and Multi-Output Classification

For complex tasks where an image may contain multiple attributes (e.g., color, gender, and article type in fashion), models can be structured with multiple output heads.

### Multi-Output Architecture
The `MultiOutputModel` class demonstrates how to split a shared backbone into distinct branches:
* **Backbone**: A shared feature extractor (e.g., ResNet or EfficientNet).
* **Heads**: Individual linear layers for each attribute, such as `color`, `gender`, and `article` [PyTorch-Multi-Label-Image-Classification/README.md:9-11]().
* **Loss**: The total loss is a summation of individual losses from each head [PyTorch-Multi-Label-Image-Classification/train.py:101-102]().

```mermaid
flowchart TD
    IMG["Input Image"] --> BACK["Shared Backbone"]
    BACK --> H1["Color Head"]
    BACK --> H2["Gender Head"]
    BACK --> H3["Article Head"]
    H1 --> O1["Color Prediction"]
    H2 --> O2["Gender Prediction"]
    H3 --> O3["Article Prediction"]
```

Sources: [PyTorch-Multi-Label-Image-Classification/README.md:9-11](), [PyTorch-Multi-Label-Image-Classification/train.py:63-66]()

## Model Deployment and Inference

Once trained, models can be exported for production environments using formats like ONNX or deployed via specialized servers.

### ONNX and Triton Inference
Models can be exported to the **Open Neural Network Exchange (ONNX)** format to be served by the **Triton Inference Server** [PyTorch-Multi-Label-Image-Classification/README.md:13-21]().
* **Export**: Using `export_to_triton.py` to generate a `model.onnx` and a `config.pbtxt` [PyTorch-Multi-Label-Image-Classification/README.md:16-35]().
* **Caffe2 Backend**: Alternatively, ONNX models can be executed using the Caffe2 backend for inference [Inference-for-PyTorch-Models/ONNX-Caffe2/README.md:7-7]().

### Gradio for Medical Diagnostics
For medical multi-label classification (e.g., protein atlas diagnostics), a `Gradio` application can be used to provide a web interface for model inference [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/README.md:18-20]().

```mermaid
sequenceDiagram
    participant User
    participant Gradio_UI
    participant EfficientNet_Model
    User->>Gradio_UI: Upload Medical Image
    Gradio_UI->>EfficientNet_Model: Preprocessed Tensor
    EfficientNet_Model->>Gradio_UI: Multi-label Probabilities
    Gradio_UI->>User: Display Diagnostics
```

Sources: [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/README.md:18-20](), [Inference-for-PyTorch-Models/ONNX-Caffe2/README.md:29-30]()

## Best Practices and Considerations

1. **Data Augmentation**: Use `transforms.RandomResizedCrop`, `RandomRotation`, and `ColorJitter` during training to improve generalization [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:38-45](), [PyTorch-Multi-Label-Image-Classification/train.py:42-49]().
2. **Normalization**: Always normalize input images using ImageNet mean `[0.485, 0.456, 0.406]` and standard deviation `[0.229, 0.224, 0.225]` [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:44-45]().
3. **Framework Choice**: Use `pytorch-lightning` to reduce boilerplate for checkpoints, distributed training, and mixed-precision handling [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb:52-59]().
4. **Learning Rate Monitoring**: Utilize schedulers and monitor validation accuracy to prevent overfitting [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb:60-60]().

Sources: [Image-Classification-in-PyTorch/image_classification_using_transfer_learning_in_pytorch.ipynb:37-61](), [Medical_Multi-label_Classification_with_PyTorch_&_Lightning/HPA_PT_lightning.ipynb:46-60]()

---

# Page: MRNet for Medical Imaging

# MRNet for Medical Imaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MRNet-Single-Model/.gitignore](MRNet-Single-Model/.gitignore)
- [MRNet-Single-Model/LICENSE](MRNet-Single-Model/LICENSE)
- [MRNet-Single-Model/README.md](MRNet-Single-Model/README.md)
- [MRNet-Single-Model/config.py](MRNet-Single-Model/config.py)
- [MRNet-Single-Model/content/logo.jpg](MRNet-Single-Model/content/logo.jpg)
- [MRNet-Single-Model/content/model.png](MRNet-Single-Model/content/model.png)
- [MRNet-Single-Model/content/mri_scan.png](MRNet-Single-Model/content/mri_scan.png)
- [MRNet-Single-Model/dataset/__init__.py](MRNet-Single-Model/dataset/__init__.py)
- [MRNet-Single-Model/dataset/dataset.py](MRNet-Single-Model/dataset/dataset.py)
- [MRNet-Single-Model/images/readme.md](MRNet-Single-Model/images/readme.md)
- [MRNet-Single-Model/models/MRnet.py](MRNet-Single-Model/models/MRnet.py)
- [MRNet-Single-Model/models/__init__.py](MRNet-Single-Model/models/__init__.py)
- [MRNet-Single-Model/requirements.txt](MRNet-Single-Model/requirements.txt)
- [MRnet-MultiTask-Approach/.gitignore](MRnet-MultiTask-Approach/.gitignore)
- [MRnet-MultiTask-Approach/LICENSE](MRnet-MultiTask-Approach/LICENSE)
- [MRnet-MultiTask-Approach/README.md](MRnet-MultiTask-Approach/README.md)
- [MRnet-MultiTask-Approach/config.py](MRnet-MultiTask-Approach/config.py)
- [MRnet-MultiTask-Approach/content/logo.jpg](MRnet-MultiTask-Approach/content/logo.jpg)
- [MRnet-MultiTask-Approach/content/model.png](MRnet-MultiTask-Approach/content/model.png)
- [MRnet-MultiTask-Approach/content/mri_scan.png](MRnet-MultiTask-Approach/content/mri_scan.png)
- [MRnet-MultiTask-Approach/dataset/__init__.py](MRnet-MultiTask-Approach/dataset/__init__.py)
- [MRnet-MultiTask-Approach/dataset/dataset.py](MRnet-MultiTask-Approach/dataset/dataset.py)
- [MRnet-MultiTask-Approach/models/MRnet.py](MRnet-MultiTask-Approach/models/MRnet.py)
- [MRnet-MultiTask-Approach/models/__init__.py](MRnet-MultiTask-Approach/models/__init__.py)

</details>



## Purpose and Scope

This document describes the MRNet system for knee MRI classification implemented in the LearnOpenCV repository. The system is designed to address the Stanford MRNet Challenge by classifying knee MRIs for three specific tasks: abnormal findings, ACL tears, and meniscus tears. This page covers both the **single-model** implementation and the **multi-task** approach for knee MRI analysis.

Sources: [MRNet-Single-Model/README.md:1-17](), [MRnet-MultiTask-Approach/README.md:1-10]()

## System Overview

MRNet is an MRI classification system designed to analyze knee MRIs across three anatomical planes: axial, coronal, and sagittal. Each MRI study contains multiple 2D slices for each plane, with a variable number of slices per plane. The system processes these variable-sized inputs and makes binary classifications for three possible conditions.

The repository provides two primary architectural strategies:
1.  **Single-Model Approach**: Trains three separate models, one for each disease (ACL, Abnormal, Meniscus) [MRNet-Single-Model/README.md:109]().
2.  **Multi-Task Approach**: Uses hard parameter sharing to leverage shared information across all three diseases simultaneously [MRnet-MultiTask-Approach/README.md:85-89]().

```mermaid
flowchart TD
    subgraph "Input"
        input["MRI Study\n(Variable Slices per Plane)"]
    end
    
    subgraph "Data Processing"
        dataset["MRData Class"]
        preprocess["Preprocessing & Augmentation"]
        input --> dataset --> preprocess
    end
    
    subgraph "Feature Extraction"
        axial["AlexNet (Axial)"]
        coronal["AlexNet (Coronal)"]
        sagittal["AlexNet (Sagittal)"]
        
        preprocess --> axial
        preprocess --> coronal
        preprocess --> sagittal
        
        pool_ax["Adaptive Avg Pooling"]
        pool_cor["Adaptive Avg Pooling"]
        pool_sag["Adaptive Avg Pooling"]
        
        axial --> pool_ax
        coronal --> pool_cor
        sagittal --> pool_sag
        
        max_pool["Max Pooling Across Slices"]
        
        pool_ax --> max_pool
        pool_cor --> max_pool
        pool_sag --> max_pool
        
        concat["Feature Concatenation"]
        max_pool --> concat
    end
    
    subgraph "Classification"
        fc["Fully Connected Layer"]
        output["Classification Result"]
        
        concat --> fc --> output
    end
```

Sources: [MRNet-Single-Model/README.md:80-117](), [MRNet-Single-Model/models/MRnet.py:1-38](), [MRnet-MultiTask-Approach/models/MRnet.py:6-25]()

## Dataset Structure and Handling

### MRI Data Organization

The MRNet dataset consists of knee MRI studies organized in the following structure. Data is stored in `.npy` format for images and `.csv` for labels.

```
images/
    train/
        axial/
        sagittal/
        coronal/
    val/
        axial/
        sagittal/
        coronal/
    train-abnormal.csv
    train-acl.csv
    train-meniscus.csv
    valid-abnormal.csv
    valid-acl.csv
    valid-meniscus.csv
```

Sources: [MRNet-Single-Model/README.md:38-54](), [MRNet-Single-Model/images/readme.md:1-20]()

### Data Class Implementation

The `MRData` class is responsible for loading and preprocessing MRI data. It handles variable slice counts by loading all slices for a specific patient ID across the three planes.

```mermaid
classDiagram
    class MRData {
        +planes: list ['axial', 'coronal', 'sagittal']
        +diseases: list ['abnormal', 'acl', 'meniscus']
        +records: dict/DataFrame
        +image_path: dict
        +transform: function
        +paths: dict
        +labels: list/dict
        +weights: Tensor
        +__len__() int
        +__getitem__(index) tuple
        +_resize_image(image) Tensor
    }
    
    class load_data {
        <<function>>
        +task: string
        -returns train_loader, val_loader, train_weights, val_weights
    }
    
    MRData --> load_data: instantiated by
```

**Key Dataset Differences:**
- **Single-Model**: The `MRData` class loads labels for a specific `task` (e.g., 'acl') [MRNet-Single-Model/dataset/dataset.py:20-39]().
- **Multi-Task**: The `MRData` class loads labels for all three `diseases` simultaneously and returns a vector of three ground truths [MRnet-MultiTask-Approach/dataset/dataset.py:31-48]().

Sources: [MRNet-Single-Model/dataset/dataset.py:16-112](), [MRnet-MultiTask-Approach/dataset/dataset.py:16-110]()

## Model Architectures

The core architecture uses pre-trained AlexNet backbones to process the variable number of slices.

### Single-Model vs Multi-Task Comparison

| Feature | Single-Model (`MRNet-Single-Model`) | Multi-Task (`MRnet-MultiTask-Approach`) |
| :--- | :--- | :--- |
| **Backbone** | 3x AlexNet `.features` [MRNet-Single-Model/models/MRnet.py:20-22]() | 3x AlexNet `.features` [MRnet-MultiTask-Approach/models/MRnet.py:15-17]() |
| **Linear Layer** | `nn.Linear(3*256, 1)` [MRNet-Single-Model/models/MRnet.py:36]() | `nn.Linear(3*256, 3)` [MRnet-MultiTask-Approach/models/MRnet.py:24]() |
| **Output** | Binary probability for one task | Vector of 3 probabilities (Abnormal, ACL, Meniscus) |
| **Sharing** | None (Independent models) | Hard Parameter Sharing in feature extractors |

### Forward Pass Logic

The forward pass is designed to handle the `batch_size=1` constraint where the "batch" dimension actually represents the number of slices for a single patient.

1.  **Squeeze**: Removes the batch dimension: `torch.squeeze(img, dim=0)` [MRNet-Single-Model/models/MRnet.py:47]().
2.  **Feature Extraction**: Passes slices through `axial`, `coronal`, and `saggital` backbones [MRNet-Single-Model/models/MRnet.py:51-53]().
3.  **Spatial Reduction**: `AdaptiveAvgPool2d(1)` reduces each slice feature map to a vector [MRNet-Single-Model/models/MRnet.py:57-59]().
4.  **Slice Integration**: `torch.max(image, dim=0)` selects the most prominent features across all slices in a plane [MRNet-Single-Model/models/MRnet.py:65-67]().
5.  **Concatenation**: Joins the three plane vectors into a single 768-length vector [MRNet-Single-Model/models/MRnet.py:71]().

```mermaid
sequenceDiagram
    participant Input as "Input Tensors [1, Slices, 3, 224, 224]"
    participant Backbone as "AlexNet Features"
    participant Pool as "AdaptiveAvgPool2d"
    participant MaxPool as "Max Pooling (Dim 0)"
    participant FC as "Linear Head"
    
    Input->>Backbone: Squeeze batch dim
    Backbone->>Pool: Extract [Slices, 256, 6, 6]
    Pool->>MaxPool: Reduce to [Slices, 256]
    MaxPool->>FC: Max across slices [1, 256] per plane
    FC->>FC: Concat 3 planes [1, 768]
    FC-->>Output: Prediction (1 or 3 outputs)
```

Sources: [MRNet-Single-Model/models/MRnet.py:39-77](), [MRnet-MultiTask-Approach/models/MRnet.py:27-52]()

## Training and Configuration

### Hyperparameters

Parameters are managed via `config.py` in both implementations.

| Parameter | Description | Single-Model Default | Multi-Task Default |
| :--- | :--- | :--- | :--- |
| `lr` | Learning rate | 1e-5 | 1e-5 |
| `batch_size` | Patient-level batch size | 1 | 1 |
| `task` | Target disease | 'abnormal' | 'combined' |
| `weight_decay`| Regularization | 0.01 | 0.01 |

Sources: [MRNet-Single-Model/config.py:1-13](), [MRnet-MultiTask-Approach/config.py:1-13]()

### Preprocessing and Augmentation

The `_resize_image` function ensures consistency:
- **Center Crop**: Removes padding to reach `INPUT_DIM` (224) [MRNet-Single-Model/dataset/dataset.py:121-123]().
- **Normalization**: Uses fixed `MEAN` (58.09) and `STDDEV` (49.73) [MRNet-Single-Model/dataset/dataset.py:127]().
- **Augmentation**: Includes `RandomRotate(25)`, `RandomTranslate`, and `RandomFlip` [MRNet-Single-Model/dataset/dataset.py:144-157]().

Sources: [MRNet-Single-Model/dataset/dataset.py:114-157](), [MRnet-MultiTask-Approach/dataset/dataset.py:112-139]()

## Installation and Execution

### Setup Environment
1.  Clone the repository.
2.  Create environment: `conda create -n mrnet python=3.7` [MRNet-Single-Model/README.md:27]().
3.  Install dependencies: `pip install -r requirements.txt`.
4.  Download dataset and place in `images/` directory [MRNet-Single-Model/README.md:37-54]().

### Training
- **Single-Model**: Set `task` in `config.py` to 'acl', 'abnormal', or 'meniscus', then run `python train.py` [MRNet-Single-Model/README.md:64-66]().
- **Multi-Task**: Ensure `task` is 'combined' in `config.py`, then run `python train.py` [MRnet-MultiTask-Approach/README.md:46-48]().

### Monitoring
Logs are stored in the `runs/` directory and can be viewed via TensorBoard:
`tensorboard --logdir runs/` [MRNet-Single-Model/README.md:71]().

Sources: [MRNet-Single-Model/README.md:22-79](), [MRnet-MultiTask-Approach/README.md:22-49]()

---

# Page: EigenFace for Face Recognition

# EigenFace for Face Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AlphaBlending/README.md](AlphaBlending/README.md)
- [Colormap/colormap.cpp](Colormap/colormap.cpp)
- [EigenFace/EigenFace.cpp](EigenFace/EigenFace.cpp)
- [EigenFace/EigenFace.ipynb](EigenFace/EigenFace.ipynb)
- [EigenFace/EigenFace.py](EigenFace/EigenFace.py)
- [EigenFace/README.md](EigenFace/README.md)
- [EigenFace/flowchart-eigen-face.jpg](EigenFace/flowchart-eigen-face.jpg)
- [Homography/homography.cpp](Homography/homography.cpp)
- [Homography/homography2.cpp](Homography/homography2.cpp)
- [Homography/perspective-correction.cpp](Homography/perspective-correction.cpp)
- [Homography/virtual-billboard.cpp](Homography/virtual-billboard.cpp)

</details>



## Purpose and Scope

This document describes the EigenFace algorithm implementation for face recognition in the LearnOpenCV repository. EigenFace is a classical face recognition technique that uses Principal Component Analysis (PCA) to reduce the dimensionality of face images and extract key features. This implementation provides both Python and C++ versions of the algorithm along with an interactive interface for visualizing eigenfaces and generating new faces.

## Introduction to EigenFaces

EigenFaces are a set of eigenvectors derived from the covariance matrix of the probability distribution of high-dimensional face images. In simpler terms, they are the principal components of a face image dataset, representing the most significant variations in the dataset.

The fundamental idea behind EigenFaces is that any face image can be represented as a weighted sum of a small number of eigenfaces plus the average face:

$ F = F_{m} + \sum \limits _{i=1} ^{n} \alpha_{i}F_{i} $

Where:
- $ F $ is a new face.
- $ F_{m} $ is the mean or the average face.
- $ F_{i} $ is an EigenFace.
- $ \alpha_{i} $ are scalar multipliers (weights).

Sources: [EigenFace/EigenFace.ipynb:8-28](), [EigenFace/EigenFace.py:68-86]()

## Implementation Overview

The EigenFace implementation in this repository consists of:

1. Reading and preprocessing face images.
2. Creating a data matrix from the face dataset.
3. Computing principal components (eigenfaces) using PCA.
4. Providing an interactive interface to visualize eigenfaces and generate new faces.

### System Architecture and Code Entity Mapping

The following diagram bridges the natural language concepts of the EigenFace pipeline to the specific functions and variables found in the codebase.

**Pipeline to Code Entity Mapping**
```mermaid
flowchart TD
    subgraph "Data Loading"
        A["Load Images"] -- "readImages()" --> B["images (List/Vector)"]
        B -- "cv2.flip()" --> B
    end

    subgraph "Feature Extraction"
        B -- "createDataMatrix()" --> C["data (Matrix)"]
        C -- "cv2.PCACompute() / PCA pca()" --> D["mean & eigenVectors"]
    end

    subgraph "Representation"
        D -- "reshape()" --> E["averageFace (Mat)"]
        D -- "reshape()" --> F["eigenFaces (List/Vector)"]
    end

    subgraph "Interaction"
        G["Trackbars"] -- "cv2.getTrackbarPos()" --> H["sliderValues"]
        H -- "createNewFace()" --> I["Result Image"]
    end
```
Sources: [EigenFace/EigenFace.py:9-167](), [EigenFace/EigenFace.cpp:27-216]()

## Key Components

### Image Reading and Preprocessing

The implementation begins by reading face images from a directory. Each image is:
- Converted to floating-point format using `np.float32(im)/255.0` or `convertTo(CV_32FC3)`.
- Added to the image list.
- Flipped horizontally using `cv2.flip(im, 1)` to create a mirror image, doubling the dataset size and ensuring symmetry.

Sources: [EigenFace/EigenFace.py:9-41](), [EigenFace/EigenFace.cpp:27-84]()

### Data Matrix Creation

The implementation creates a data matrix where each row represents one face image flattened into a vector. For a dataset with $N$ images of dimensions $h \times w \times 3$ (color images), the resulting data matrix has dimensions $N \times (h \times w \times 3)$.

**Data Matrix Flow**
```mermaid
flowchart LR
    subgraph "createDataMatrix Function"
        IM["images[i]"] -- "flatten() / reshape(1,1)" --> ROW["Row Vector"]
        ROW -- "copyTo(data.row(i))" --> DM["data Matrix"]
    end
```
Sources: [EigenFace/EigenFace.py:44-65](), [EigenFace/EigenFace.cpp:88-117]()

### PCA Computation

PCA is performed on the data matrix to extract the eigenfaces. In Python, this uses `cv2.PCACompute` [EigenFace/EigenFace.py:118-118](). In C++, it utilizes the `PCA` class [EigenFace/EigenFace.cpp:175-175]().

Sources: [EigenFace/EigenFace.py:116-132](), [EigenFace/EigenFace.cpp:173-189]()

### Face Generation

The implementation provides an interactive interface to generate new faces by adjusting weights through sliders. Because OpenCV sliders do not support negative values, the weight is calculated as `weight = sliderValue - MAX_SLIDER_VALUE / 2` [EigenFace/EigenFace.py:80-80]().

**Interactive Generation Logic**
```mermaid
flowchart TD
    subgraph "createNewFace Logic"
        A["averageFace"] --> B["Loop NUM_EIGEN_FACES"]
        B --> C["Get sliderValues[i]"]
        C --> D["Calculate weight"]
        D --> E["output = output + eigenFaces[i] * weight"]
        E --> F["cv2.resize(output, 2x)"]
        F --> G["cv2.imshow('Result')"]
    end
```
Sources: [EigenFace/EigenFace.py:68-86](), [EigenFace/EigenFace.cpp:121-139]()

## Technical Implementation Details

### Parameters

The implementation uses several key parameters defined as constants or variables:

| Parameter | Description | Default Value | Python Citation | C++ Citation |
|-----------|-------------|---------------|-----------------|--------------|
| `NUM_EIGEN_FACES` | Number of eigenfaces to compute | 10 | [EigenFace/EigenFace.py:98]() | [EigenFace/EigenFace.cpp:16]() |
| `MAX_SLIDER_VALUE` | Maximum value for weight sliders | 255 | [EigenFace/EigenFace.py:101]() | [EigenFace/EigenFace.cpp:15]() |
| `dirName` | Directory containing face images | "images" | [EigenFace/EigenFace.py:104]() | [EigenFace/EigenFace.cpp:161]() |

### Interactive Interface

The implementation provides an interactive interface with three windows:
1. **Result**: Displays the generated face, upscaled by a factor of 2 [EigenFace/EigenFace.py:85-86]().
2. **Average**: Shows the `averageFace`. Clicking this window triggers `resetSliderValues` via `setMouseCallback` [EigenFace/EigenFace.py:158-158]().
3. **Trackbars**: Contains sliders to adjust `eigenFace` weights [EigenFace/EigenFace.py:147-155]().

## Running the Code

### Execution

To run the Python implementation:
```bash
python EigenFace.py
```
To run the C++ implementation, compile with OpenCV and execute:
```bash
g++ -o eigenface EigenFace.cpp `pkg-config --cflags --libs opencv4`
./eigenface
```

Sources: [EigenFace/README.md:1-17](), [EigenFace/EigenFace.py:160-167]()

## Limitations and Considerations

While EigenFaces was groundbreaking, it has notable limitations:
1. **Sensitivity to lighting**: Sensitive to variations in lighting conditions.
2. **Pose variations**: Struggles with significant pose changes.
3. **Facial expressions**: Different expressions from the same person can lead to misclassification.

Modern systems in the repository, such as those mentioned in section 2.5 and 9.1, often use deep learning approaches (e.g., ArcFace) for better robustness.

Sources: [EigenFace/EigenFace.ipynb:1-329](), [EigenFace/EigenFace.py:1-167]()

---

# Page: Generative Models

# Generative Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Autoencoder-in-TensorFlow/AE_Cartoon_TensorFlow.ipynb](Autoencoder-in-TensorFlow/AE_Cartoon_TensorFlow.ipynb)
- [Autoencoder-in-TensorFlow/Autoencoder_FashionMnist_TensorFlow.ipynb](Autoencoder-in-TensorFlow/Autoencoder_FashionMnist_TensorFlow.ipynb)
- [Autoencoder-in-TensorFlow/readme.md](Autoencoder-in-TensorFlow/readme.md)
- [Autoencoder-in-TensorFlow/requirements.txt](Autoencoder-in-TensorFlow/requirements.txt)
- [Conditional-GAN-PyTorch-TensorFlow/readme.md](Conditional-GAN-PyTorch-TensorFlow/readme.md)
- [Conditional-GAN-PyTorch-TensorFlow/requirements.txt](Conditional-GAN-PyTorch-TensorFlow/requirements.txt)
- [Deep-Convolutional-GAN/PyTorch/DCGAN_Anime_Pytorch.ipynb](Deep-Convolutional-GAN/PyTorch/DCGAN_Anime_Pytorch.ipynb)
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py](Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py)
- [Deep-Convolutional-GAN/TensorFlow/DCGAN_Anime_Tensorflow.ipynb](Deep-Convolutional-GAN/TensorFlow/DCGAN_Anime_Tensorflow.ipynb)
- [Deep-Convolutional-GAN/TensorFlow/dcgan_anime_tesnorflow.py](Deep-Convolutional-GAN/TensorFlow/dcgan_anime_tesnorflow.py)
- [Deep-Convolutional-GAN/readme.md](Deep-Convolutional-GAN/readme.md)
- [Deep-Convolutional-GAN/requirements.txt](Deep-Convolutional-GAN/requirements.txt)
- [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb](Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb)
- [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb](Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb)
- [Guide-to-training-DDPMs-from-Scratch/README.md](Guide-to-training-DDPMs-from-Scratch/README.md)
- [Guide-to-training-DDPMs-from-Scratch/images/flower_inference_1.png](Guide-to-training-DDPMs-from-Scratch/images/flower_inference_1.png)
- [Guide-to-training-DDPMs-from-Scratch/images/flowers.gif](Guide-to-training-DDPMs-from-Scratch/images/flowers.gif)

</details>



This page documents the generative models implemented in the LearnOpenCV repository. These models focus on generating new data samples that resemble training data, ranging from classic adversarial networks and autoencoders to modern diffusion-based approaches.

## Overview of Generative Models

Generative models learn to capture the underlying distribution of training data to create new, similar examples. The repository implements several architectural families:

1.  **Generative Adversarial Networks (GANs)**: Competing networks (Generator and Discriminator) used for image synthesis and translation.
2.  **Diffusion Models**: Iterative denoising processes for high-fidelity image generation.
3.  **Autoencoders**: Compression-based models used for reconstruction and feature learning.
4.  **Neural Style Transfer**: Optimization techniques to apply artistic styles to content images or video streams.

Sources: [Deep-Convolutional-GAN/readme.md:1-10](), [Guide-to-training-DDPMs-from-Scratch/README.md:1-5](), [Autoencoder-in-TensorFlow/readme.md:1-10]()

---

## 6.1 Deep Convolutional GANs (DCGAN) & Conditional GANs

GANs consist of a `Generator` that creates fake data and a `Discriminator` that attempts to distinguish it from real data. The repository provides implementations for generating anime faces and fashion items.

### DCGAN Architecture
The DCGAN implementation uses transposed convolutions in the `Generator` to upsample latent noise into images, while the `Discriminator` uses standard convolutions for classification.

```mermaid
graph TD
    subgraph "Generator Class [dcgan_anime_pytorch.py]"
        Z["latent_dim (100)"] --> G_Block1["nn.ConvTranspose2d"]
        G_Block1 --> G_ReLU["nn.ReLU"]
        G_ReLU --> G_Output["nn.Tanh Output (3, 64, 64)"]
    end
    
    subgraph "Discriminator Class [dcgan_anime_pytorch.py]"
        Input["Image (3, 64, 64)"] --> D_Block1["nn.Conv2d"]
        D_Block1 --> D_LReLU["nn.LeakyReLU"]
        D_LReLU --> D_Output["nn.Sigmoid (Real/Fake)"]
    end

    G_Output -.-> Input
    D_Output --> BCELoss["nn.BCELoss"]
```

### Key Implementations
*   **Anime Face Generation**: Implemented in PyTorch [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:59-123]() and TensorFlow [Deep-Convolutional-GAN/TensorFlow/dcgan_anime_tesnorflow.py]().
*   **Conditional GANs (cGAN)**: Extends GANs by conditioning the generation on labels (e.g., specific clothing types in Fashion-MNIST). Implemented for Fashion-MNIST and Rock-Paper-Scissors [Conditional-GAN-PyTorch-TensorFlow/readme.md:8-30]().

For details, see [Deep Convolutional GANs](#6.1).

Sources: [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:59-123](), [Deep-Convolutional-GAN/readme.md:21-31](), [Conditional-GAN-PyTorch-TensorFlow/readme.md:19-30]()

---

## 6.2 Style Transfer for Video Conferencing

This implementation focuses on real-time neural style transfer for applications like Zoom or Teams. It utilizes a `StyleNetwork` to transform input video frames into stylized artistic outputs.

### StyleNetwork Architecture
The model uses an encoder-decoder structure with residual blocks to maintain content while applying style.

| Component | Role | Code Entity |
|:---|:---|:---|
| **Encoder** | Feature Extraction | `Conv2d` layers |
| **Transformer** | Style Application | `ResnetBlock` |
| **Decoder** | Image Reconstruction | `ConvTranspose2d` |

For details, see [Style Transfer for Video Conferencing](#6.2).

Sources: [style-transfer-zoom/stylenet.py:17-79](), [style-transfer-zoom/README.md:15-40]()

---

## 6.3 Diffusion Models

Diffusion models generate images by learning to reverse a process that gradually adds Gaussian noise to data. The repository covers Denoising Diffusion Probabilistic Models (DDPM) and Denoising Diffusion Implicit Models (DDIM).

### DDPM Implementation Logic
The core of the diffusion model is a `UNet` that predicts the noise added to an image at a specific time step `t`.

```mermaid
graph LR
    subgraph "UNet Model [Generating_MNIST_using_DDPMs.ipynb]"
        Input["Noisy Image + Time t"] --> PosEmb["SinusoidalPositionEmbeddings"]
        PosEmb --> Down["DownSample Blocks"]
        Down --> Mid["ResnetBlock + AttentionBlock"]
        Mid --> Up["UpSample Blocks"]
        Up --> Output["Predicted Noise"]
    end
```

### Datasets and Notebooks
*   **MNIST Generation**: Training DDPM from scratch to generate handwritten digits [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:63-180]().
*   **Flower Generation**: Generating high-resolution floral images [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb:58-190]().

For details, see [Diffusion Models](#6.3).

Sources: [Guide-to-training-DDPMs-from-Scratch/README.md:1-10](), [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:90-180]()

---

## 6.4 Autoencoders in TensorFlow

Autoencoders are used for unsupervised learning of efficient data codings. The repository provides a beginner's guide using TensorFlow 2.

*   **Architectures**: Simple dense autoencoders and Convolutional Autoencoders.
*   **Datasets**: Fashion-MNIST for basic reconstruction and a Cartoon dataset for more complex image features [Autoencoder-in-TensorFlow/readme.md:1-10]().
*   **Applications**: Image denoising, dimensionality reduction, and generative sampling.

Sources: [Autoencoder-in-TensorFlow/readme.md:1-20](), [Autoencoder-in-TensorFlow/Autoencoder_FashionMnist_TensorFlow.ipynb]()

---

# Page: Deep Convolutional GANs

# Deep Convolutional GANs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Autoencoder-in-TensorFlow/AE_Cartoon_TensorFlow.ipynb](Autoencoder-in-TensorFlow/AE_Cartoon_TensorFlow.ipynb)
- [Autoencoder-in-TensorFlow/Autoencoder_FashionMnist_TensorFlow.ipynb](Autoencoder-in-TensorFlow/Autoencoder_FashionMnist_TensorFlow.ipynb)
- [Autoencoder-in-TensorFlow/readme.md](Autoencoder-in-TensorFlow/readme.md)
- [Autoencoder-in-TensorFlow/requirements.txt](Autoencoder-in-TensorFlow/requirements.txt)
- [Conditional-GAN-PyTorch-TensorFlow/readme.md](Conditional-GAN-PyTorch-TensorFlow/readme.md)
- [Conditional-GAN-PyTorch-TensorFlow/requirements.txt](Conditional-GAN-PyTorch-TensorFlow/requirements.txt)
- [Deep-Convolutional-GAN/PyTorch/DCGAN_Anime_Pytorch.ipynb](Deep-Convolutional-GAN/PyTorch/DCGAN_Anime_Pytorch.ipynb)
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py](Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py)
- [Deep-Convolutional-GAN/TensorFlow/DCGAN_Anime_Tensorflow.ipynb](Deep-Convolutional-GAN/TensorFlow/DCGAN_Anime_Tensorflow.ipynb)
- [Deep-Convolutional-GAN/TensorFlow/dcgan_anime_tesnorflow.py](Deep-Convolutional-GAN/TensorFlow/dcgan_anime_tesnorflow.py)
- [Deep-Convolutional-GAN/readme.md](Deep-Convolutional-GAN/readme.md)
- [Deep-Convolutional-GAN/requirements.txt](Deep-Convolutional-GAN/requirements.txt)
- [Image-to-Image-Translation-with-GAN/PyTorch/.ipynb_checkpoints/pix2pix_pytorch-checkpoint.ipynb](Image-to-Image-Translation-with-GAN/PyTorch/.ipynb_checkpoints/pix2pix_pytorch-checkpoint.ipynb)
- [Image-to-Image-Translation-with-GAN/PyTorch/.ipynb_checkpoints/pix2pix_pytorch-checkpoint.py](Image-to-Image-Translation-with-GAN/PyTorch/.ipynb_checkpoints/pix2pix_pytorch-checkpoint.py)
- [Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.ipynb](Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.ipynb)
- [Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.py](Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.py)
- [Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow-multi_gpu-checkpoint.py](Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow-multi_gpu-checkpoint.py)
- [Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow-single_gpu-checkpoint.py](Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow-single_gpu-checkpoint.py)
- [Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow_single_gpu-checkpoint.ipynb](Image-to-Image-Translation-with-GAN/TensorFlow/.ipynb_checkpoints/pix2pix-tensorflow_single_gpu-checkpoint.ipynb)
- [Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow-multi_gpu.py](Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow-multi_gpu.py)
- [Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow-single_gpu.py](Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow-single_gpu.py)
- [Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow_single_gpu.ipynb](Image-to-Image-Translation-with-GAN/TensorFlow/pix2pix-tensorflow_single_gpu.ipynb)
- [Image-to-Image-Translation-with-GAN/readme.md](Image-to-Image-Translation-with-GAN/readme.md)
- [Image-to-Image-Translation-with-GAN/requirements.txt](Image-to-Image-Translation-with-GAN/requirements.txt)
- [Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/VAE_Cartoon_TensorFlow-checkpoint.ipynb](Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/VAE_Cartoon_TensorFlow-checkpoint.ipynb)
- [Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/VAE_FashionMnist_TensorFlow-checkpoint.ipynb](Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/VAE_FashionMnist_TensorFlow-checkpoint.ipynb)
- [Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/readme-checkpoint.md](Variational-Autoencoder-TensorFlow/.ipynb_checkpoints/readme-checkpoint.md)
- [Variational-Autoencoder-TensorFlow/VAE_Cartoon_TensorFlow.ipynb](Variational-Autoencoder-TensorFlow/VAE_Cartoon_TensorFlow.ipynb)
- [Variational-Autoencoder-TensorFlow/VAE_FashionMnist_TensorFlow.ipynb](Variational-Autoencoder-TensorFlow/VAE_FashionMnist_TensorFlow.ipynb)
- [Variational-Autoencoder-TensorFlow/readme.md](Variational-Autoencoder-TensorFlow/readme.md)
- [Variational-Autoencoder-TensorFlow/requirements.txt](Variational-Autoencoder-TensorFlow/requirements.txt)

</details>



This document provides a comprehensive overview of Deep Convolutional Generative Adversarial Networks (DCGANs) as implemented in the LearnOpenCV repository. The page focuses on the implementation details, architecture, and training methodology of DCGANs for generating anime face images, with implementations in both PyTorch and TensorFlow frameworks, as well as extensions for conditional GANs and image-to-image translation.

## 1. Introduction to DCGANs

DCGANs are an extension of Generative Adversarial Networks (GANs) that use convolutional layers in both the generator and discriminator networks. A DCGAN consists of two neural networks that compete against each other:
- The **Generator** creates images from random noise.
- The **Discriminator** differentiates between real images and generator-created images.

The repository demonstrates these concepts using the [Anime Faces dataset](https://github.com/bchao1/Anime-Face-Dataset) [Deep-Convolutional-GAN/readme.md:10-10]().

```mermaid
flowchart LR
    subgraph "DCGAN Data Flow"
        Z["Random Noise (latent_dim=100)"] -- "Input" --> G["Generator Class"]
        G -- "generated_image" --> D["Discriminator Class"]
        Real["Real Images (train_loader)"] -- "Input" --> D
        D -- "Sigmoid Output" --> Loss["adversarial_loss (BCELoss)"]
    end
```

Sources:
- [Deep-Convolutional-GAN/readme.md:1-10]()
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:47-131]()

## 2. DCGAN Architecture

The DCGAN architecture follows specific design principles to ensure training stability and image quality.

### 2.1. Generator Architecture
The generator transforms a random noise vector (latent space) into a synthetic image. In the PyTorch implementation, the `Generator` class [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:59-87]() uses a series of `nn.ConvTranspose2d` layers:

| Layer | Type | Output Channels | Kernel | Stride | Padding | Activation |
|-------|------|-----------------|--------|--------|---------|------------|
| Block 1 | ConvTranspose2d | 512 | 4 | 1 | 0 | ReLU |
| Block 2 | ConvTranspose2d | 256 | 4 | 2 | 1 | ReLU |
| Block 3 | ConvTranspose2d | 128 | 4 | 2 | 1 | ReLU |
| Block 4 | ConvTranspose2d | 64 | 4 | 2 | 1 | ReLU |
| Block 5 | ConvTranspose2d | 3 | 4 | 2 | 1 | Tanh |

### 2.2. Discriminator Architecture
The discriminator is a binary classifier implemented in the `Discriminator` class [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:95-123](). It uses `nn.Conv2d` layers with `nn.LeakyReLU` (slope 0.2) and a final `nn.Sigmoid` activation [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:101-116]().

```mermaid
flowchart TD
    subgraph "PyTorch Entity Mapping"
        G_Class["Generator (nn.Module)"] --- G_Main["self.main (nn.Sequential)"]
        D_Class["Discriminator (nn.Module)"] --- D_Main["self.main (nn.Sequential)"]
        G_Main --- G_Layers["nn.ConvTranspose2d"]
        D_Main --- D_Layers["nn.Conv2d"]
        Opt_G["G_optimizer (optim.Adam)"]
        Opt_D["D_optimizer (optim.Adam)"]
    end
```

Sources:
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:59-123]()
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:147-148]()

## 3. Training Methodology

### 3.1. Loss and Optimization
The implementation uses Binary Cross Entropy (`nn.BCELoss`) for both networks [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:131-131](). 
- **Learning Rate**: 0.0002 [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:146-146]().
- **Optimizer**: Adam with `betas=(0.5, 0.999)` [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:147-148]().

### 3.2. Training Loop
The training loop alternates between updating the discriminator and the generator:
1. **Discriminator Update**: Calculates `D_real_loss` on real images and `D_fake_loss` on images from `generator(noise_vector)` [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:166-181]().
2. **Generator Update**: Calculates `G_loss` by passing generated images through the discriminator and comparing against `real_target` [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:188-193]().

Sources:
- [Deep-Convolutional-GAN/PyTorch/dcgan_anime_pytorch.py:152-205]()

## 4. Extended GAN Variants

The repository also includes advanced GAN architectures for specific tasks.

### 4.1. Conditional GAN (cGAN)
Conditional GANs extend the standard GAN by conditioning both the generator and discriminator on additional information, such as class labels. This allows for targeted image generation (e.g., generating a specific type of clothing from Fashion-MNIST) [Conditional-GAN-PyTorch-TensorFlow/readme.md:1-8]().

### 4.2. Image-to-Image Translation (Pix2Pix)
The Pix2Pix implementation performs paired image translation (e.g., edges to shoes) [Image-to-Image-Translation-with-GAN/readme.md:1-9]().
- **Generator**: Uses a `UnetGenerator` architecture [Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.py:172-194]().
- **Data Augmentation**: Includes `random_jittering_mirroring` and `random_crop` to improve robustness [Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.py:45-72]().

```mermaid
flowchart TD
    subgraph "Pix2Pix Pipeline"
        Input["Input Image (Edge)"] --> G_Pix["UnetGenerator"]
        G_Pix --> Fake["Generated Image (Shoe)"]
        Fake --> D_Pix["Discriminator"]
        Target["Ground Truth (Shoe)"] --> D_Pix
        D_Pix --> Loss_Pix["GAN Loss + L1 Loss"]
    end
```

Sources:
- [Conditional-GAN-PyTorch-TensorFlow/readme.md:1-30]()
- [Image-to-Image-Translation-with-GAN/readme.md:1-35]()
- [Image-to-Image-Translation-with-GAN/PyTorch/pix2pix_pytorch.py:172-194]()

## 5. Directory Structure and Setup

The code is organized into `PyTorch` and `TensorFlow` subdirectories for each GAN type.

| Path | Description |
|------|-------------|
| `Deep-Convolutional-GAN/PyTorch/` | DCGAN anime generation in PyTorch [Deep-Convolutional-GAN/readme.md:25-27]() |
| `Deep-Convolutional-GAN/TensorFlow/` | DCGAN anime generation in TensorFlow [Deep-Convolutional-GAN/readme.md:28-30]() |
| `Conditional-GAN-PyTorch-TensorFlow/` | cGAN implementations for Fashion-MNIST and Rock-Paper-Scissors [Conditional-GAN-PyTorch-TensorFlow/readme.md:21-30]() |
| `Image-to-Image-Translation-with-GAN/` | Pix2Pix implementations for Edges2Shoes [Image-to-Image-Translation-with-GAN/readme.md:22-35]() |

### Installation
The projects require Python 3.12.x and specific versions of `torch` (2.8.0) and `tensorflow` (2.16.1) [Deep-Convolutional-GAN/requirements.txt:1-4]().

Sources:
- [Deep-Convolutional-GAN/readme.md:21-31]()
- [Deep-Convolutional-GAN/requirements.txt:1-9]()
- [Conditional-GAN-PyTorch-TensorFlow/readme.md:21-30]()

---

# Page: Style Transfer for Video Conferencing

# Style Transfer for Video Conferencing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [style-transfer-zoom/README.md](style-transfer-zoom/README.md)
- [style-transfer-zoom/config.py](style-transfer-zoom/config.py)
- [style-transfer-zoom/dataset.py](style-transfer-zoom/dataset.py)
- [style-transfer-zoom/env.yml](style-transfer-zoom/env.yml)
- [style-transfer-zoom/kanagawa.jpg](style-transfer-zoom/kanagawa.jpg)
- [style-transfer-zoom/livedemo.py](style-transfer-zoom/livedemo.py)
- [style-transfer-zoom/livedemo_macwin.py](style-transfer-zoom/livedemo_macwin.py)
- [style-transfer-zoom/models/resnet.pth](style-transfer-zoom/models/resnet.pth)
- [style-transfer-zoom/models/style_7.pth](style-transfer-zoom/models/style_7.pth)
- [style-transfer-zoom/precompute_targets.py](style-transfer-zoom/precompute_targets.py)
- [style-transfer-zoom/stylenet.py](style-transfer-zoom/stylenet.py)
- [style-transfer-zoom/train.sh](style-transfer-zoom/train.sh)

</details>



## Purpose and Scope

This document explains the neural style transfer system for real-time video conferencing applications within the LearnOpenCV repository. The system captures webcam input, applies an artistic style to the video feed in real-time, and outputs to a virtual camera that can be selected in video conferencing applications such as Zoom, Skype, or Microsoft Teams. The implementation focuses on performance optimization using a custom ResNet-based architecture and efficient data flow to maintain high frame rates during live calls.

For information about other generative models like GANs, see [Deep Convolutional GANs](#6.1).

## System Overview

The style transfer video conferencing system transforms regular webcam video input into artistic renderings in real-time using neural networks. The system consists of three main phases:

1.  **Training a feature extraction network**: A ResNet18 model is trained to provide perceptual features for loss computation [style-transfer-zoom/README.md:14-28]().
2.  **Training a custom StyleNet**: A specialized encoder-decoder network is optimized to transfer a specific artistic style from a target image to content images [style-transfer-zoom/README.md:35-45]().
3.  **Real-time inference**: A live script captures webcam input, processes it through the trained StyleNet, and outputs the result to a virtual camera [style-transfer-zoom/README.md:47-64]().

### High-Level Architecture

```mermaid
flowchart TD
    subgraph "Training Phase"
        resnet["resnet18 (Loss Network)"]
        stylenet_train["stylenet.py (Training)"]
        style_img["STYLE_TARGET (config.py)"]
    end

    subgraph "Real-time Inference"
        webcam["cv2.VideoCapture"]
        style_model["StyleNetwork (Inference)"]
        virtual_cam["pyvirtualcam / ffmpeg"]
    end

    resnet --> stylenet_train
    style_img --> stylenet_train
    stylenet_train --> style_model
    webcam --> style_model
    style_model --> virtual_cam
    virtual_cam --> conf["Video Conferencing App\n(Zoom/Skype/Teams)"]
```

Sources: [style-transfer-zoom/README.md:4-63](), [style-transfer-zoom/config.py:12-13](), [style-transfer-zoom/livedemo.py:17-22]()

## System Components

### Component Interactions

```mermaid
flowchart TD
    subgraph "Data Preparation"
        imgpath["IMGPATH_FILE (config.py)"]
        dataset["DataManager (dataset.py)"]
        target["SOFT_TARGET_PATH (config.py)"]
    end

    subgraph "Training Modules"
        loss_net["resnet_forward (Loss Network)"]
        style_net["StyleNetwork (stylenet.py)"]
        trainer["StyleTrainer (stylenet.py)"]
    end

    subgraph "Inference Components"
        webcam["cv2.VideoCapture"]
        model["StyleNetwork.eval()"]
        preprocess["T.Normalize"]
        virtual_cam["vcam.send() / zoom.stdin.write()"]
    end

    imgpath --> dataset
    target --> dataset
    dataset --> trainer
    loss_net --> trainer
    style_net --> trainer

    trainer --> model
    webcam --> preprocess
    preprocess --> model
    model --> virtual_cam
```

Sources: [style-transfer-zoom/config.py:1-14](), [style-transfer-zoom/dataset.py:58-81](), [style-transfer-zoom/stylenet.py:170-194](), [style-transfer-zoom/livedemo_macwin.py:27-51]()

## StyleNetwork Architecture

The `StyleNetwork` class in `stylenet.py` implements a custom encoder-decoder neural network with skip connections and depthwise separable convolutions for efficiency [style-transfer-zoom/stylenet.py:17-112]().

### Network Structure

```mermaid
flowchart LR
    subgraph "Encoder Path"
        input["Input (3 channels)"]
        layer1["layer1 (Conv 9x9, s2)"]
        layer2["layer2 (Conv 3x3, s2)"]
        layer3["layer3 (Conv 3x3, s2)"]
        layer4["layer4 (Conv 3x3, s2)"]
    end

    subgraph "Skip Connections"
        conn1["connector1 (DS Conv)"]
        conn2["connector2 (DS Conv)"]
        conn3["connector3 (DS Conv)"]
    end

    subgraph "Decoder Path"
        layer5["layer5 (Deconv 3x3, s2)"]
        layer6["layer6 (Deconv 3x3, s2)"] 
        layer7["layer7 (Deconv 3x3, s2)"]
        layer8["layer8 (ConvTranspose 3x3)"]
        out["activation (Sigmoid)"]
    end

    input --> layer1
    layer1 --> layer2
    layer2 --> layer3
    layer3 --> layer4

    layer4 --> conn1
    layer3 --> conn2
    layer2 --> conn3

    layer4 --> cat1["torch.cat"]
    conn1 --> cat1
    cat1 --> layer5

    layer5 --> cat2["torch.cat"]
    conn2 --> cat2
    cat2 --> layer6

    layer6 --> cat3["torch.cat"]
    conn3 --> cat3
    cat3 --> layer7

    layer7 --> layer8
    layer8 --> out
```

The network uses an encoder-decoder architecture with the following key components:

1.  **Encoder Pathway**: Four `get_conv_module` blocks progressively reducing spatial dimensions [style-transfer-zoom/stylenet.py:84-90]().
2.  **Depthwise Separable Connectors**: Efficient `get_depthwise_separable_module` blocks that process features for skip connections [style-transfer-zoom/stylenet.py:66-80]().
3.  **Decoder Pathway**: Three `get_deconv_module` blocks and a final `ConvTranspose2d` layer [style-transfer-zoom/stylenet.py:36-42]().
4.  **Skip Connections**: Feature concatenation between corresponding encoder and decoder levels using `torch.cat` [style-transfer-zoom/stylenet.py:96-104]().
5.  **Sigmoid Activation**: Final activation to ensure output pixel values are in the range [0,1] [style-transfer-zoom/stylenet.py:110]().

Sources: [style-transfer-zoom/stylenet.py:17-112]()

## Loss Functions

The style transfer model uses three distinct loss classes defined in `stylenet.py`:

| Loss Type | Purpose | Implementation |
| :--- | :--- | :--- |
| `ContentLoss` | Preserves structural content from the input image | MSE between feature maps [style-transfer-zoom/stylenet.py:145-155]() |
| `StyleLoss` | Transfers artistic style from target image | Gram matrix difference [style-transfer-zoom/stylenet.py:114-143]() |
| `TotalVariationLoss` | Encourages spatial smoothness and reduces noise | Pixel-wise horizontal/vertical difference [style-transfer-zoom/stylenet.py:157-167]() |

The `StyleTrainer` computes a weighted sum of these losses:
`loss = 1000*feature_loss + style_loss_weight*style_loss + 0.02*tvloss` [style-transfer-zoom/stylenet.py:234]().

Sources: [style-transfer-zoom/stylenet.py:114-167](), [style-transfer-zoom/stylenet.py:234]()

## Inference Pipeline

The inference scripts (`livedemo.py` and `livedemo_macwin.py`) implement a high-performance loop for real-time processing.

### Live Demo Implementation

```mermaid
flowchart LR
    subgraph "Initialization"
        load_model["StyleNetwork(path)"]
        setup_webcam["cv2.VideoCapture"]
        setup_virtual["pyvirtualcam.Camera"]
    end
    
    subgraph "Processing Loop"
        read["src.read()"]
        preprocess["T.Normalize"]
        inference["net(tensor_in)"]
        postprocess["(255*out).astype(np.uint8)"]
        output["vcam.send()"]
    end
    
    load_model --> inference
    setup_webcam --> read
    read --> preprocess
    preprocess --> inference
    inference --> postprocess
    postprocess --> output
    output --> read
```

The system supports different virtual camera interfaces:
*   **Windows/Mac**: Uses `pyvirtualcam` to interface directly with the virtual camera driver [style-transfer-zoom/livedemo_macwin.py:27-49]().
*   **Linux**: Uses a `subprocess` to pipe raw RGB frames into `ffmpeg`, which then writes to a `v4l2` loopback device [style-transfer-zoom/livedemo.py:19-22](), [style-transfer-zoom/livedemo.py:49]().

Sources: [style-transfer-zoom/livedemo.py:1-58](), [style-transfer-zoom/livedemo_macwin.py:1-59]()

## Dataset Handling

The `DataManager` class in `dataset.py` manages the ImageNet dataset splits and soft targets [style-transfer-zoom/dataset.py:58-121]().

### DataManager Logic

*   **Initialization**: Reads image paths from a text file and loads precomputed soft targets from a `.npy` file [style-transfer-zoom/dataset.py:88-92]().
*   **ImageNetData**: A `Dataset` subclass that applies random transforms including `RandomAffine`, `RandomHorizontalFlip`, and `GaussianBlur` to make the network resilient to webcam artifacts [style-transfer-zoom/dataset.py:25-40]().
*   **DataLoaders**: Returns PyTorch `DataLoader` objects for training and validation with configurable batch sizes and worker counts [style-transfer-zoom/dataset.py:105-120]().

Sources: [style-transfer-zoom/dataset.py:10-121](), [style-transfer-zoom/config.py:1-10]()

## Usage Guide

### Environment Setup
The project environment is defined in `env.yml`, including `pytorch`, `torchvision`, `opencv`, and `pyvirtualcam` [style-transfer-zoom/env.yml:51-58](). Setup can be performed using:
`conda env create -f env.yml` [style-transfer-zoom/README.md:10]().

### Training Pipeline
1.  **Precompute Targets**: Generate soft targets using a large ResNet152 model for knowledge distillation [style-transfer-zoom/precompute_targets.py:18-45]().
2.  **Train ResNet**: Train the smaller ResNet18 loss network using `train_resnet.py` [style-transfer-zoom/README.md:27]().
3.  **Train StyleNet**: Train the actual style transfer network using `stylenet.py` [style-transfer-zoom/README.md:44]().

### Key Configuration Parameters
Configuration is centralized in `config.py` [style-transfer-zoom/config.py:1-14]():

| Parameter | Purpose |
| :--- | :--- |
| `SIZE` | Resolution for training and inference [480, 640] [style-transfer-zoom/config.py:3]() |
| `LOSS_NET_PATH` | Path to the trained ResNet18 model used for perceptual loss [style-transfer-zoom/config.py:12]() |
| `STYLE_TARGET` | Path to the image providing the target artistic style [style-transfer-zoom/config.py:13]() |
| `LR` | Learning rate for the Adam optimizer [style-transfer-zoom/config.py:10]() |

Sources: [style-transfer-zoom/config.py:1-14](), [style-transfer-zoom/README.md:14-45]()

---

# Page: Diffusion Models

# Diffusion Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb](Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb)
- [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb](Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb)
- [Guide-to-training-DDPMs-from-Scratch/README.md](Guide-to-training-DDPMs-from-Scratch/README.md)
- [Guide-to-training-DDPMs-from-Scratch/images/flower_inference_1.png](Guide-to-training-DDPMs-from-Scratch/images/flower_inference_1.png)
- [Guide-to-training-DDPMs-from-Scratch/images/flowers.gif](Guide-to-training-DDPMs-from-Scratch/images/flowers.gif)

</details>



This page provides a technical guide to implementing and training **Denoising Diffusion Probabilistic Models (DDPMs)** and **Denoising Diffusion Implicit Models (DDIM)** from scratch. The implementations focus on image generation using the MNIST and Oxford Flowers datasets.

## System Overview

Diffusion models generate data by learning to reverse a gradual noising process. The implementation in this repository follows the standard DDPM framework, utilizing a **UNet** architecture with **Sinusoidal Position Embeddings** to predict the noise added to an image at a specific timestep $t$.

### Data Flow and Code Entities

The following diagram maps the mathematical diffusion process to the specific classes and functions implemented in the codebase.

**Diffusion Pipeline: Code-to-Logic Mapping**

```mermaid
graph TD
    subgraph "Forward Process (Noising)"
        A["Input Image (x0)"] --> B["diffuse_forward"]
        C["Timestep (t)"] --> B
        B --> D["Noisy Image (xt)"]
    end

    subgraph "Reverse Process (Denoising)"
        D --> E["UNet Model"]
        C --> F["SinusoidalPositionEmbeddings"]
        F --> E
        E --> G["Predicted Noise (ε_θ)"]
    end

    subgraph "Sampling (Generation)"
        H["Pure Noise (xT)"] --> I["ddpm_sampling_step / ddim_sampling_step"]
        G --> I
        I --> J["Generated Image (x0)"]
    end

    style E stroke-width:2px
    style B stroke-dasharray: 5 5
```
**Sources:** [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:90-112](), [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:355-385](), [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:550-600]()

---

## Model Architecture: The UNet

The core of the diffusion model is a UNet that predicts the noise added to the input. It consists of several specialized modules:

### 1. Sinusoidal Position Embeddings
Since the model must produce different outputs based on the noise level (timestep $t$), the `SinusoidalPositionEmbeddings` class encodes the scalar $t$ into a high-dimensional vector space.
*   **Implementation:** It uses sine and cosine functions of varying frequencies [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:90-112]().
*   **Integration:** The embedding is processed through `nn.Linear` layers and a `nn.SiLU` activation before being injected into each `ResnetBlock` [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:104-109]().

### 2. ResnetBlock
The primary building block of the UNet.
*   **Time Injection:** Timestep embeddings are added to the feature maps after the first convolution [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:167-168]().
*   **Components:** Includes `nn.GroupNorm`, `nn.SiLU` activation, and optional `AttentionBlock` [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:132-159]().

### 3. AttentionBlock
Used at lower resolutions within the UNet to capture global dependencies.
*   **Mechanism:** Implements Multi-head Self-Attention (`nn.MultiheadAttention`) with 4 heads [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:115-130]().

**UNet Internal Structure**

```mermaid
graph LR
    subgraph "UNet Architecture"
        direction TB
        IN["Input: Noisy Image (xt)"] --> ENC["Encoder (DownSample)"]
        T["Timestep (t)"] --> EMB["SinusoidalPositionEmbeddings"]
        EMB --> RB1["ResnetBlock"]
        ENC --> RB1
        RB1 --> BOT["Bottleneck (Attention)"]
        BOT --> DEC["Decoder (UpSample)"]
        DEC --> OUT["Output: Predicted Noise"]
    end

    subgraph "ResnetBlock Detail"
        direction LR
        X["Feature Map"] --> C1["Conv 3x3"]
        TE["Time Embedding"] --> ADD["Addition"]
        C1 --> ADD
        ADD --> C2["Conv 3x3"]
        C2 --> RES["Residual Connection"]
    end
```
**Sources:** [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:132-180](), [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:242-300]()

---

## Training Process

The training objective is to minimize the Mean Squared Error (MSE) between the actual noise added to an image and the noise predicted by the UNet.

### Forward Diffusion
The function `diffuse_forward` implements the variance-preserving noising process:
$q(x_t | x_0) = \mathcal{N}(x_t; \sqrt{\bar{\alpha}_t}x_0, (1 - \bar{\alpha}_t)I)$
*   **Code Reference:** It calculates the noisy image `xt` using pre-computed `sqrt_alpha_bar` and `sqrt_one_minus_alpha_bar` [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:370-385]().

### Training Loop
The `train_one_epoch` function handles the optimization:
1.  **Sample Noise:** Generate random Gaussian noise $\epsilon$.
2.  **Noise Image:** Use `diffuse_forward` to create $x_t$.
3.  **Predict:** Pass $x_t$ and $t$ to the UNet to get $\epsilon_\theta$.
4.  **Loss:** Compute `F.mse_loss(epsilon, predicted_noise)`.
5.  **Step:** Update weights using `Adam` or `AdamW` optimizer [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:630-670]().

**Sources:** [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:355-385](), [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:630-670]()

---

## Inference and Sampling

Two sampling methods are provided to generate images from pure noise.

### DDPM Sampling
Standard stochastic sampling where the model iteratively removes noise over $T$ steps (e.g., $T=1000$).
*   **Logic:** Uses the `ddpm_sampling_step` function to calculate the mean and variance of the previous step $x_{t-1}$ [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:550-580]().

### DDIM Sampling
A deterministic alternative that allows for faster sampling by skipping timesteps.
*   **Logic:** Implemented in `ddim_sampling_step`, it leverages a non-Markovian approach to sample in fewer iterations (e.g., 50 steps instead of 1000) while maintaining high visual quality [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb:580-610]().

| Feature | DDPM | DDIM |
| :--- | :--- | :--- |
| **Process** | Stochastic (Markovian) | Deterministic (Non-Markovian) |
| **Step Count** | High (Full $T$) | Low (Subsampled) |
| **Speed** | Slower | Faster |

**Sources:** [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:550-600](), [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb:580-610]()

---

## Datasets and Configuration

The repository provides specialized notebooks for two distinct datasets:

1.  **MNIST:** Focuses on $28 \times 28$ grayscale digits. The UNet typically uses smaller channel dimensions (e.g., 32 or 64) [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:2-50]().
2.  **Oxford Flowers:** Focuses on $64 \times 64$ RGB images. Requires a deeper UNet and higher computational resources [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb:2-50]().

### Key Hyperparameters
*   **Timesteps ($T$):** Usually set to 1000 [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:355]().
*   **Beta Schedule:** Linear schedule from $10^{-4}$ to $0.02$ [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:360]().

**Sources:** [Guide-to-training-DDPMs-from-Scratch/Generating_MNIST_using_DDPMs.ipynb:355-370](), [Guide-to-training-DDPMs-from-Scratch/Generating_flowers_using_DDPMs.ipynb:355-370]()

---

# Page: Model Optimization & Deployment

# Model Optimization & Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PyTorch-ONNX-TensorRT/README.md](PyTorch-ONNX-TensorRT/README.md)
- [PyTorch-ONNX-TensorRT/imagenet_classes.txt](PyTorch-ONNX-TensorRT/imagenet_classes.txt)
- [PyTorch-ONNX-TensorRT/pytorch_model.py](PyTorch-ONNX-TensorRT/pytorch_model.py)
- [PyTorch-ONNX-TensorRT/resnet50.onnx](PyTorch-ONNX-TensorRT/resnet50.onnx)
- [PyTorch-ONNX-TensorRT/trt_inference.py](PyTorch-ONNX-TensorRT/trt_inference.py)
- [PyTorch-ONNX-TensorRT/turkish_coffee.jpg](PyTorch-ONNX-TensorRT/turkish_coffee.jpg)
- [industrial_cv_TensorRT_python/README.md](industrial_cv_TensorRT_python/README.md)
- [industrial_cv_TensorRT_python/TensorRT GPU, DLA, int8 inference.png](industrial_cv_TensorRT_python/TensorRT GPU, DLA, int8 inference.png)
- [industrial_cv_TensorRT_python/cache.ich](industrial_cv_TensorRT_python/cache.ich)
- [industrial_cv_TensorRT_python/pytrt.py](industrial_cv_TensorRT_python/pytrt.py)
- [industrial_cv_TensorRT_python/segcolors.py](industrial_cv_TensorRT_python/segcolors.py)
- [industrial_cv_TensorRT_python/segmodel_to_onnx.py](industrial_cv_TensorRT_python/segmodel_to_onnx.py)

</details>



## Purpose and Scope

This page covers high-level techniques and tools for optimizing deep learning models and deploying them in production environments. The focus is on converting models between frameworks, improving inference speed through hardware-specific acceleration, and reducing model size via quantization. This includes converting PyTorch models to ONNX and TensorRT, as well as industrial-grade deployment strategies for Jetson and edge platforms.

For detailed implementation guides, see the following child pages:
- [PyTorch to ONNX to TensorRT Conversion](#7.1) — High-performance inference optimization.
- [OpenCV Installation & Setup](#7.2) — Environment configuration for DNN modules.
- [Edge & Mobile Deployment](#7.3) — Targeting Arduino, Raspberry Pi, and OAK-D.

Sources: [PyTorch-ONNX-TensorRT/README.md:1-27](), [industrial_cv_TensorRT_python/README.md:1-66]()

## Model Conversion Workflows

### PyTorch to ONNX to TensorRT

The repository demonstrates a robust pipeline for accelerating PyTorch models by using ONNX as an intermediate exchange format before building a hardware-optimized engine with NVIDIA TensorRT.

```mermaid
flowchart LR
    subgraph "Development"
        A["PyTorch Model<br/>(resnet50)"]
    end
    
    subgraph "Exchange"
        B["ONNX Format<br/>(resnet50.onnx)"]
    end
    
    subgraph "Production"
        C["TensorRT Engine<br/>(.trt / .engine)"]
    end

    A -->|"torch.onnx.export()"| B
    B -->|"trt.Builder"| C
    C -->|"trt.Runtime"| D["Optimized Inference"]
```

This workflow is implemented in `pytorch_model.py` for the export phase [PyTorch-ONNX-TensorRT/pytorch_model.py:63-71]() and `trt_inference.py` for the engine build and execution phase [PyTorch-ONNX-TensorRT/trt_inference.py:14-39]().

Sources: [PyTorch-ONNX-TensorRT/pytorch_model.py:63-78](), [PyTorch-ONNX-TensorRT/trt_inference.py:9-11]()

## Industrial Inference Pipelines

For industrial applications, deployment often requires targeting specific hardware components like the **Deep Learning Accelerator (DLA)** found on NVIDIA Jetson devices. The `TRTSegmentor` class provides a production-ready wrapper for managing these complexities.

### System Architecture: TRTSegmentor

The following diagram maps the high-level deployment components to the specific code entities used in the industrial pipeline.

```mermaid
flowchart TD
    subgraph "industrial_cv_TensorRT_python/pytrt.py"
        direction TB
        A["TRTSegmentor Class"] --> B["parse_or_load()"]
        B --> C["trt.Builder"]
        B --> D["trt.Runtime"]
        A --> E["allocate_buffers()"]
        A --> F["infer_async()"]
        
        subgraph "Hardware Targets"
            G["trt.DeviceType.GPU"]
            H["trt.DeviceType.DLA"]
        end
        
        C --> G
        C --> H
    end
    
    subgraph "Optimization Flags"
        I["FP16 Precision"]
        J["INT8 Calibration"]
    end
    
    A --- I
    A --- J
```

Key features of the industrial implementation include:
- **DLA Support**: Ability to offload inference to DLA cores to free up the GPU [industrial_cv_TensorRT_python/pytrt.py:44-49]().
- **Asynchronous Execution**: Using `execute_async_v2` and `cuda.Stream` for non-blocking inference [industrial_cv_TensorRT_python/pytrt.py:82-94]().
- **Precision Switching**: Support for FP32, FP16, and INT8 (with entropy calibration) [industrial_cv_TensorRT_python/pytrt.py:40-42]().

Sources: [industrial_cv_TensorRT_python/pytrt.py:12-58](), [industrial_cv_TensorRT_python/pytrt.py:183-191]()

## Performance & Optimization Techniques

When deploying to production, balancing throughput (FPS) and accuracy is critical. The repository provides tools to benchmark these tradeoffs.

| Optimization | Method | Target Hardware | Code Reference |
| :--- | :--- | :--- | :--- |
| **Quantization** | FP16 / INT8 | NVIDIA GPU / DLA | [industrial_cv_TensorRT_python/pytrt.py:41]() |
| **Layer Fusion** | TensorRT Builder | GPU | [PyTorch-ONNX-TensorRT/trt_inference.py:36]() |
| **Workspace Tuning** | `max_workspace_size` | GPU Memory | [PyTorch-ONNX-TensorRT/trt_inference.py:21]() |
| **Preprocessing** | Albumentations / CV2 | CPU/GPU | [PyTorch-ONNX-TensorRT/pytorch_model.py:19-30]() |

For details on how to perform INT8 calibration using datasets like MS COCO, see [PyTorch to ONNX to TensorRT Conversion](#7.1).

Sources: [industrial_cv_TensorRT_python/README.md:55-66](), [PyTorch-ONNX-TensorRT/trt_inference.py:20-26]()

## OpenCV Setup for Deployment

A successful deployment starts with a correctly configured environment. The repository includes automated scripts to build OpenCV with specific backends required for optimized inference.

- **CUDA Backend**: Required for `cv2.dnn` to utilize NVIDIA GPUs.
- **OpenVINO**: Required for optimization on Intel hardware.
- **Python Integration**: Setting up virtual environments and dependencies.

For installation scripts and environment configuration, see [OpenCV Installation & Setup](#7.2).

Sources: [PyTorch-ONNX-TensorRT/README.md:8-13](), [industrial_cv_TensorRT_python/README.md:8-27]()

## Summary of Deployment Options

| Platform | Recommended Framework | Primary Optimization |
| :--- | :--- | :--- |
| **Server/Workstation** | TensorRT / ONNX Runtime | TensorRT Engines (FP16) |
| **NVIDIA Jetson** | TensorRT | DLA Offloading / INT8 |
| **Intel CPU** | OpenVINO | Quantization / Graph Pruning |
| **Edge (Arduino/Pi)** | TinyML / TFLite | Integer Quantization |

For more information on edge-specific constraints and mobile implementations, see [Edge & Mobile Deployment](#7.3).

Sources: [industrial_cv_TensorRT_python/README.md:55-66](), [PyTorch-ONNX-TensorRT/README.md:15-23]()

---

# Page: PyTorch to ONNX to TensorRT Conversion

# PyTorch to ONNX to TensorRT Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PyTorch-ONNX-TensorRT/README.md](PyTorch-ONNX-TensorRT/README.md)
- [PyTorch-ONNX-TensorRT/imagenet_classes.txt](PyTorch-ONNX-TensorRT/imagenet_classes.txt)
- [PyTorch-ONNX-TensorRT/pytorch_model.py](PyTorch-ONNX-TensorRT/pytorch_model.py)
- [PyTorch-ONNX-TensorRT/resnet50.onnx](PyTorch-ONNX-TensorRT/resnet50.onnx)
- [PyTorch-ONNX-TensorRT/trt_inference.py](PyTorch-ONNX-TensorRT/trt_inference.py)
- [PyTorch-ONNX-TensorRT/turkish_coffee.jpg](PyTorch-ONNX-TensorRT/turkish_coffee.jpg)
- [PyTorch-to-TensorFlow-Model-Conversion/FullyConvolutionalResnet18.py](PyTorch-to-TensorFlow-Model-Conversion/FullyConvolutionalResnet18.py)
- [PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py](PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py)
- [PyTorch-to-TensorFlow-Model-Conversion/README.md](PyTorch-to-TensorFlow-Model-Conversion/README.md)
- [PyTorch-to-TensorFlow-Model-Conversion/camel.jpg](PyTorch-to-TensorFlow-Model-Conversion/camel.jpg)
- [PyTorch-to-TensorFlow-Model-Conversion/imagenet_classes.txt](PyTorch-to-TensorFlow-Model-Conversion/imagenet_classes.txt)
- [PyTorch-to-TensorFlow-Model-Conversion/requirements.txt](PyTorch-to-TensorFlow-Model-Conversion/requirements.txt)
- [industrial_cv_TensorRT_cpp/CMakeLists.txt](industrial_cv_TensorRT_cpp/CMakeLists.txt)
- [industrial_cv_TensorRT_cpp/README.md](industrial_cv_TensorRT_cpp/README.md)
- [industrial_cv_TensorRT_cpp/inferutils.cpp](industrial_cv_TensorRT_cpp/inferutils.cpp)
- [industrial_cv_TensorRT_cpp/inferutils.h](industrial_cv_TensorRT_cpp/inferutils.h)
- [industrial_cv_TensorRT_cpp/sample.cpp](industrial_cv_TensorRT_cpp/sample.cpp)
- [industrial_cv_TensorRT_python/README.md](industrial_cv_TensorRT_python/README.md)
- [industrial_cv_TensorRT_python/TensorRT GPU, DLA, int8 inference.png](industrial_cv_TensorRT_python/TensorRT GPU, DLA, int8 inference.png)
- [industrial_cv_TensorRT_python/cache.ich](industrial_cv_TensorRT_python/cache.ich)
- [industrial_cv_TensorRT_python/pytrt.py](industrial_cv_TensorRT_python/pytrt.py)
- [industrial_cv_TensorRT_python/segcolors.py](industrial_cv_TensorRT_python/segcolors.py)
- [industrial_cv_TensorRT_python/segmodel_to_onnx.py](industrial_cv_TensorRT_python/segmodel_to_onnx.py)

</details>



## Purpose and Scope

This document provides a technical guide for converting PyTorch models to ONNX format and then to TensorRT for optimized inference performance. The conversion process enables significant speedups when deploying deep learning models in production environments by leveraging hardware-specific optimizations available through TensorRT. This guide covers Python-based workflows and industrial-grade C++ implementations for embedded systems like NVIDIA Jetson.

Sources: [PyTorch-ONNX-TensorRT/README.md:1-3](), [industrial_cv_TensorRT_python/README.md:1-3]()

## Conversion Flow Overview

### Conversion Pipeline Diagram

```mermaid
flowchart LR
    subgraph "PyTorch_Space"
        pytorch_model["FullyConvolutionalResnet18"]
        preprocessing["preprocess_image()"]
        inference1["model.forward()"]
    end
    
    subgraph "ONNX_Space"
        onnx_export["torch.onnx.export()"]
        onnx_model["resnet50.onnx"]
        onnx_check["onnx.checker.check_model()"]
    end
    
    subgraph "TensorRT_Space"
        trt_parser["trt.OnnxParser"]
        trt_engine["ICudaEngine"]
        trt_inference["context.execute_async()"]
    end
    
    pytorch_model --> preprocessing
    preprocessing --> inference1
    pytorch_model --> onnx_export
    onnx_export --> onnx_model
    onnx_model --> onnx_check
    onnx_model --> trt_parser
    trt_parser --> trt_engine
    trt_engine --> trt_inference
```

The conversion process follows three main stages:
1. **PyTorch Model**: Start with a trained PyTorch model, such as `resnet50` [PyTorch-ONNX-TensorRT/pytorch_model.py:56]() or a custom `FullyConvolutionalResnet18` [PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py:10]().
2. **ONNX Conversion**: Export the model using `torch.onnx.export()` [PyTorch-ONNX-TensorRT/pytorch_model.py:64-71]().
3. **TensorRT Optimization**: Convert the ONNX model to a TensorRT engine optimized for the target hardware (GPU or DLA) [industrial_cv_TensorRT_python/README.md:58-62]().

Sources: [PyTorch-ONNX-TensorRT/pytorch_model.py:52-72](), [PyTorch-ONNX-TensorRT/trt_inference.py:14-39](), [industrial_cv_TensorRT_python/README.md:32-66]()

## Prerequisites

### Environment Setup
For Python-based conversion and inference, the following requirements are specified:
* **Python**: 3.12.x [PyTorch-ONNX-TensorRT/README.md:9]()
* **Core Libraries**: `torch`, `torchvision`, `onnx`, `tensorrt`, `pycuda` [PyTorch-ONNX-TensorRT/README.md:11-23]()
* **NVIDIA Stack**: CUDA 10.0+, cuDNN, and TensorRT (min 6.0.1.5) [PyTorch-ONNX-TensorRT/README.md:16-20]()

For NVIDIA Jetson (e.g., AGX Xavier), JetPack 4.6 (rev 3) is the recommended environment, providing TensorRT 8.0.1.6 and compatible drivers [industrial_cv_TensorRT_python/README.md:9-22]().

Sources: [PyTorch-ONNX-TensorRT/README.md:7-25](), [industrial_cv_TensorRT_python/README.md:8-30]()

## PyTorch to ONNX Conversion

### Exporting the Model
The `torch.onnx.export` function generates a static graph of the PyTorch model. It requires a dummy input tensor to trace the execution path.

```python
torch.onnx.export(
    model,              # PyTorch model instance
    input_tensor,       # Dummy input of correct shape
    onnx_file_path,     # Destination path (e.g., "resnet50.onnx")
    input_names=["input"],
    output_names=["output"],
    export_params=True
)
```

### Model Customization for Export
In some cases, PyTorch layers like `AdaptiveAvgPool2d` are replaced with standard `AvgPool2d` to ensure compatibility across different inference backends [PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py:28](). Custom architectures like `FullyConvolutionalResnet18` may also add a final `Conv2d` layer to replace a fully connected layer for spatial classification maps [PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py:31-37]().

Sources: [PyTorch-ONNX-TensorRT/pytorch_model.py:63-71](), [PyTorch-to-TensorFlow-Model-Conversion/PyTorchFullyConvolutionalResnet18.py:10-60]()

## TensorRT Optimization (Python API)

### Engine Building Process
The `build_engine` function initializes the TensorRT builder and parses the ONNX file into a TensorRT network.

```mermaid
flowchart TD
    subgraph "Engine_Builder_Logic"
        logger["trt.Logger(TRT_LOGGER)"]
        builder["trt.Builder"]
        network["builder.create_network()"]
        parser["trt.OnnxParser"]
    end

    subgraph "Optimization_Config"
        workspace["max_workspace_size = 1 << 30"]
        fp16_check{"platform_has_fast_fp16?"}
        set_fp16["builder.fp16_mode = True"]
    end

    logger --> builder
    builder --> network
    network --> parser
    parser --> workspace
    workspace --> fp16_check
    fp16_check -- Yes --> set_fp16
    set_fp16 --> build["builder.build_cuda_engine(network)"]
```

Key optimization parameters include:
* **Max Workspace Size**: Memory (e.g., 1GB) allocated for tactic selection [PyTorch-ONNX-TensorRT/trt_inference.py:21]().
* **Precision**: Enabling `fp16_mode` if supported by the hardware [PyTorch-ONNX-TensorRT/trt_inference.py:25-26]().
* **Device Targeting**: Inference can be targeted to the `gpu` or specialized `dla` (Deep Learning Accelerator) cores [industrial_cv_TensorRT_python/README.md:58-62]().

Sources: [PyTorch-ONNX-TensorRT/trt_inference.py:14-39](), [industrial_cv_TensorRT_python/README.md:55-66]()

## Industrial C++ Deployment

For high-performance industrial applications, the C++ API is used to minimize overhead. The workflow involves:
1. Generating the ONNX model via Python (`segmodel_to_onnx.py`) [industrial_cv_TensorRT_cpp/README.md:18]().
2. Compiling the C++ inference code using CMake [industrial_cv_TensorRT_cpp/README.md:63]().
3. Running the executable `trt_test` with the generated ONNX file [industrial_cv_TensorRT_cpp/README.md:65]().

On Jetson devices, it is recommended to maximize the GPU frequency before running benchmarks:
`echo 1377000000 > /sys/devices/gpu.0/devfreq/17000000.gv11b/min_freq` [industrial_cv_TensorRT_cpp/README.md:49]().

Sources: [industrial_cv_TensorRT_cpp/README.md:33-67]()

## Running Inference

### Memory Management and Execution
TensorRT requires explicit management of GPU memory. The following sequence is typical in `trt_inference.py`:

1. **Allocation**: Use `cuda.mem_alloc` for device buffers and `cuda.pagelocked_empty` for host output buffers [PyTorch-ONNX-TensorRT/trt_inference.py:50-54]().
2. **Data Transfer**: Copy preprocessed image data from host to device using `cuda.memcpy_htod_async` [PyTorch-ONNX-TensorRT/trt_inference.py:63]().
3. **Execution**: Invoke `context.execute_async` to run inference on the GPU [PyTorch-ONNX-TensorRT/trt_inference.py:66]().
4. **Synchronization**: Copy results back to host (`memcpy_dtoh_async`) and wait for the stream to finish (`stream.synchronize()`) [PyTorch-ONNX-TensorRT/trt_inference.py:67-68]().

### Performance Benchmarking
Inference can be executed with different precisions and hardware backends to compare throughput (FPS):
* **FP32 GPU**: Baseline performance [industrial_cv_TensorRT_python/README.md:58]().
* **FP16 GPU/DLA**: Significant speedup on compatible hardware [industrial_cv_TensorRT_python/README.md:59-61]().
* **INT8**: Highest throughput, requires calibration data (e.g., MS COCO validation set) [industrial_cv_TensorRT_python/README.md:49-53, 60-62]().

Sources: [PyTorch-ONNX-TensorRT/trt_inference.py:42-72](), [industrial_cv_TensorRT_python/README.md:49-66]()

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| `OnnxParser` fails | Unsupported ONNX ops | Check TensorRT version; use simpler layer alternatives [industrial_cv_TensorRT_python/README.md:21-22]() |
| Low FPS on Jetson | Power scaling | Ramp up GPU frequency manually [industrial_cv_TensorRT_cpp/README.md:49]() |
| Precision mismatch | Missing calibration | Ensure MS COCO data is used for INT8 calibration [industrial_cv_TensorRT_python/README.md:49-52]() |

Sources: [industrial_cv_TensorRT_cpp/README.md:46-52](), [industrial_cv_TensorRT_python/README.md:49-53]()

---

# Page: OpenCV Installation & Setup

# OpenCV Installation & Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DNN-OpenCV-Classification-with-Java/DnnOpenCV.java](DNN-OpenCV-Classification-with-Java/DnnOpenCV.java)
- [DNN-OpenCV-Classification-with-Java/Mobilenetv2ToOnnx.py](DNN-OpenCV-Classification-with-Java/Mobilenetv2ToOnnx.py)
- [DNN-OpenCV-Classification-with-Java/README.md](DNN-OpenCV-Classification-with-Java/README.md)
- [DNN-OpenCV-Classification-with-Java/imagenet_classes.txt](DNN-OpenCV-Classification-with-Java/imagenet_classes.txt)
- [DNN-OpenCV-Classification-with-Java/images/coffee.jpg](DNN-OpenCV-Classification-with-Java/images/coffee.jpg)
- [DNN-OpenCV-Classification-with-Java/images/red-ceramic-mug.jpg](DNN-OpenCV-Classification-with-Java/images/red-ceramic-mug.jpg)
- [DNN-OpenCV-Classification-with-Java/requirements.txt](DNN-OpenCV-Classification-with-Java/requirements.txt)
- [FaceMorph/donald_trump.jpg](FaceMorph/donald_trump.jpg)
- [FaceMorph/donald_trump.jpg.txt](FaceMorph/donald_trump.jpg.txt)
- [FaceMorph/faceMorph.cpp](FaceMorph/faceMorph.cpp)
- [FaceMorph/faceMorph.py](FaceMorph/faceMorph.py)
- [FaceMorph/hillary_clinton.jpg.txt](FaceMorph/hillary_clinton.jpg.txt)
- [FaceMorph/ted_cruz.jpg.txt](FaceMorph/ted_cruz.jpg.txt)
- [FaceMorph/tri.txt](FaceMorph/tri.txt)
- [Install-OpenCV-5-on-Linux/README.md](Install-OpenCV-5-on-Linux/README.md)
- [Install-OpenCV-5-on-Linux/configure-opencv5.sh](Install-OpenCV-5-on-Linux/configure-opencv5.sh)
- [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt](Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt)
- [Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp](Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp)
- [Install-OpenCV-5-on-Linux/verify-opencv5.sh](Install-OpenCV-5-on-Linux/verify-opencv5.sh)
- [Install-OpenCV-5-on-Linux/verify_python.py](Install-OpenCV-5-on-Linux/verify_python.py)
- [InstallScripts/README.md](InstallScripts/README.md)
- [OpenCV-dnn-gpu-support-Linux/CMakeLists.txt](OpenCV-dnn-gpu-support-Linux/CMakeLists.txt)
- [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp](OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp)
- [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py](OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py)
- [OpenCV-dnn-gpu-support-Linux/README.md](OpenCV-dnn-gpu-support-Linux/README.md)
- [OpenCV-dnn-gpu-support-Linux/getModels.sh](OpenCV-dnn-gpu-support-Linux/getModels.sh)
- [OpenCV-dnn-gpu-support-Linux/pose/coco/pose_deploy_linevec.prototxt](OpenCV-dnn-gpu-support-Linux/pose/coco/pose_deploy_linevec.prototxt)
- [OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec.prototxt](OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec.prototxt)
- [OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec_faster_4_stages.prototxt](OpenCV-dnn-gpu-support-Linux/pose/mpi/pose_deploy_linevec_faster_4_stages.prototxt)
- [OpenVINO-OpenCV/CMakeLists.txt](OpenVINO-OpenCV/CMakeLists.txt)
- [OpenVINO-OpenCV/README.md](OpenVINO-OpenCV/README.md)
- [OpenVINO-OpenCV/image-classification.cpp](OpenVINO-OpenCV/image-classification.cpp)
- [OpenVINO-OpenCV/image-classification.py](OpenVINO-OpenCV/image-classification.py)

</details>



This document provides detailed instructions for installing and setting up OpenCV in various environments, including Linux (Ubuntu, CentOS, Red Hat), Windows, macOS, and Raspberry Pi. It covers specialized configurations such as **GPU support via CUDA**, **OpenVINO integration**, and **Java/DNN module setup**.

## Overview

The LearnOpenCV repository provides a collection of automated shell scripts and manual configuration guides to handle the complexities of building OpenCV from source or using pre-built wheels.

### Key Installation Capabilities
*   **Multi-Platform Support**: Scripts for Ubuntu (16.04/18.04), CentOS 7, Red Hat, macOS, and Raspberry Pi [InstallScripts/README.md:15-40]().
*   **GPU Acceleration**: Configuration for NVIDIA GPUs using the CUDA backend for the DNN module [OpenCV-dnn-gpu-support-Linux/README.md:2-4]().
*   **Inference Engines**: Integration with Intel OpenVINO for optimized CPU inference [OpenVINO-OpenCV/README.md:1-3]().
*   **Language Bindings**: Setup for Python, C++, and Java [DNN-OpenCV-Classification-with-Java/README.md:43-66]().

---

## OpenCV 5.0 Installation (Linux)

The repository includes specialized tools for the upcoming OpenCV 5.0 release on Linux, focusing on verified source builds and Python wheels [Install-OpenCV-5-on-Linux/README.md:1-5]().

### Configuration Profiles
Two primary profiles are supported for source installations:
1.  **Desktop CPU**: Includes GUI support (GTK3), FFmpeg, and GStreamer [Install-OpenCV-5-on-Linux/README.md:44-54]().
2.  **Headless CUDA**: Optimized for server environments with NVIDIA GPU support [Install-OpenCV-5-on-Linux/README.md:55-68]().

### Verification Workflow
The `verify-opencv5.sh` script validates the installation by performing smoke tests in both Python and C++ [Install-OpenCV-5-on-Linux/README.md:5-6]().

```mermaid
graph TD
    subgraph "Verification Pipeline (verify-opencv5.sh)"
        A["Input Parameters"] --> B{"Mode Check"}
        B -- "Wheel" --> C["Check PEP 508 Metadata"]
        B -- "Source" --> D["Check pkg-config & ldd"]
        C --> E["Python Smoke Test"]
        D --> F["C++17 Smoke Test"]
        E --> G["Write Evidence Directory"]
        F --> G
    end
    
    subgraph "Code Entities"
        E --- py_check["verify_python.py"]
        F --- cpp_check["cpp-smoke/main.cpp"]
    end
```
Sources: [Install-OpenCV-5-on-Linux/verify-opencv5.sh:9-14](), [Install-OpenCV-5-on-Linux/verify-opencv5.sh:124-127](), [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt:10-15]()

---

## GPU Support with CUDA

To leverage NVIDIA GPUs for deep learning inference, OpenCV must be built with `WITH_CUDA=ON` and `OPENCV_DNN_CUDA=ON` [Install-OpenCV-5-on-Linux/configure-opencv5.sh:230-250]().

### DNN Module Configuration
In code, the backend and target must be explicitly set to utilize the GPU:

| Language | Function/Method | Target/Backend Constants |
| :--- | :--- | :--- |
| **C++** | `net.setPreferableBackend()` | `DNN_BACKEND_CUDA` [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp:94-95]() |
| **C++** | `net.setPreferableTarget()` | `DNN_TARGET_CUDA` [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp:96]() |
| **Python** | `cv2.dnn.Net.setPreferableBackend` | `cv2.dnn.DNN_BACKEND_CUDA` [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.py:30-31]() |

Sources: [OpenCV-dnn-gpu-support-Linux/OpenPoseVideo.cpp:86-97](), [OpenCV-dnn-gpu-support-Linux/README.md:28-31]()

---

## OpenVINO Integration

Intel's OpenVINO toolkit can be used as a backend for the OpenCV DNN module to accelerate inference on Intel CPUs, GPUs, and VPUs [OpenVINO-OpenCV/README.md:1-3]().

### Implementation (C++)
To use the Inference Engine backend, configure the `cv::dnn::Net` object as follows:
```cpp
dnn::Net net = readNetFromCaffe(prototxt, model);
net.setPreferableBackend(DNN_BACKEND_INFERENCE_ENGINE);
net.setPreferableTarget(DNN_TARGET_CPU);
```
Sources: [OpenVINO-OpenCV/image-classification.cpp:38-40]()

---

## OpenCV Java Setup

Setting up OpenCV for Java requires building from source with the `BUILD_SHARED_LIBRARY=OFF` and `ANT_EXECUTABLE` flags to generate the necessary `.jar` and native library files [DNN-OpenCV-Classification-with-Java/README.md:100-112]().

### Build Artifacts
A successful Java build produces:
1.  `bin/opencv-430.jar`: The Java interface [DNN-OpenCV-Classification-with-Java/README.md:131]().
2.  `lib/libopencv_java430.so`: The native shared library [DNN-OpenCV-Classification-with-Java/README.md:132]().

### Data Flow in Java DNN
The following diagram maps the Java classes to the inference data flow:

```mermaid
flowchart LR
    img["Input Image"] --> read["Imgcodecs.imread()"]
    read --> proc["Imgproc.resize()"]
    proc --> blob["Dnn.blobFromImage()"]
    blob --> net["Net.setInput()"]
    net --> forward["Net.forward()"]
    forward --> result["Core.minMaxLoc()"]
    
    subgraph "Java Entities"
        DnnOpenCV["DnnOpenCV.java"]
        Net["org.opencv.dnn.Net"]
        Dnn["org.opencv.dnn.Dnn"]
    end
```
Sources: [DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:59-84](), [DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:116-126]()

---

## Platform-Specific Scripts

The repository provides shell scripts to automate the installation of dependencies and the build process:

| Platform | Script File | Key Dependencies |
| :--- | :--- | :--- |
| **Ubuntu 18.04** | `installOpenCV-4-on-Ubuntu-18-04.sh` | `libgtk-3-dev`, `libavcodec-dev` [InstallScripts/README.md:20]() |
| **CentOS 7** | `installOpenCV-4-on-centos.sh` | `cmake`, `gcc-c++` [InstallScripts/README.md:30]() |
| **macOS** | `installOpenCV-4-macos.sh` | `brew`, `python3` [InstallScripts/README.md:33-35]() |
| **Raspberry Pi** | `installOpenCV-4-raspberry-pi.sh` | `libatlas-base-dev` [InstallScripts/README.md:38]() |

Sources: [InstallScripts/README.md:11-42](), [DNN-OpenCV-Classification-with-Java/README.md:47-66]()

---

## Troubleshooting & Verification

### Common Environment Variables
*   `OpenCV_DIR`: Used in `CMakeLists.txt` to locate the OpenCV installation if not in standard system paths [OpenVINO-OpenCV/README.md:11-15]().
*   `LD_LIBRARY_PATH`: Often needs to include the path to `libopencv_java.so` or CUDA libraries [DNN-OpenCV-Classification-with-Java/README.md:138-141]().

### Verification Steps
1.  **Python**: `import cv2; print(cv2.getBuildInformation())` [Install-OpenCV-5-on-Linux/README.md:21-31]().
2.  **C++**: Compile the `cpp-smoke` project provided in the repository [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt:1-24]().
3.  **GPU**: Check if `cv2.cuda.getDeviceCount()` returns > 0 [Install-OpenCV-5-on-Linux/README.md:68]().

Sources: [Install-OpenCV-5-on-Linux/README.md:42-70](), [OpenVINO-OpenCV/README.md:9-16]()

---

# Page: Edge & Mobile Deployment

# Edge & Mobile Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DNN-OpenCV-Classification-with-Java/DnnOpenCV.java](DNN-OpenCV-Classification-with-Java/DnnOpenCV.java)
- [DNN-OpenCV-Classification-with-Java/Mobilenetv2ToOnnx.py](DNN-OpenCV-Classification-with-Java/Mobilenetv2ToOnnx.py)
- [DNN-OpenCV-Classification-with-Java/README.md](DNN-OpenCV-Classification-with-Java/README.md)
- [DNN-OpenCV-Classification-with-Java/imagenet_classes.txt](DNN-OpenCV-Classification-with-Java/imagenet_classes.txt)
- [DNN-OpenCV-Classification-with-Java/images/coffee.jpg](DNN-OpenCV-Classification-with-Java/images/coffee.jpg)
- [DNN-OpenCV-Classification-with-Java/images/red-ceramic-mug.jpg](DNN-OpenCV-Classification-with-Java/images/red-ceramic-mug.jpg)
- [DNN-OpenCV-Classification-with-Java/requirements.txt](DNN-OpenCV-Classification-with-Java/requirements.txt)
- [Install-OpenCV-5-on-Linux/README.md](Install-OpenCV-5-on-Linux/README.md)
- [Install-OpenCV-5-on-Linux/configure-opencv5.sh](Install-OpenCV-5-on-Linux/configure-opencv5.sh)
- [Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt](Install-OpenCV-5-on-Linux/cpp-smoke/CMakeLists.txt)
- [Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp](Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp)
- [Install-OpenCV-5-on-Linux/verify-opencv5.sh](Install-OpenCV-5-on-Linux/verify-opencv5.sh)
- [Install-OpenCV-5-on-Linux/verify_python.py](Install-OpenCV-5-on-Linux/verify_python.py)
- [InstallScripts/README.md](InstallScripts/README.md)

</details>



Edge and mobile deployment involves optimizing and porting computer vision models to resource-constrained environments. This includes mobile platforms (Android via Java), single-board computers (Raspberry Pi), and high-performance edge accelerators like OAK-D. The repository provides specific implementation paths for Java-based DNN inference and automated installation scripts for edge Linux environments.

## Mobile & Java Deployment

The repository demonstrates how to deploy deep learning models using the OpenCV Java API. This is critical for Android development where the native C++ logic is often wrapped in Java/Kotlin.

### OpenCV Java Environment Setup
To enable Java support, OpenCV must be compiled from source with specific CMake flags. Key dependencies include the Java Development Kit (JDK) and Apache Ant `[DNN-OpenCV-Classification-with-Java/README.md:60-66]()`.

**Build Configuration:**
The `cmake` command must include the path to the Ant executable and, optionally, specific Java JNI headers:
* `-D ANT_EXECUTABLE=/usr/bin/ant` `[DNN-OpenCV-Classification-with-Java/README.md:107-107]()`
* `-D BUILD_SHARED_LIBRARY=OFF` `[DNN-OpenCV-Classification-with-Java/README.md:108-108]()`

Successful compilation produces `opencv-430.jar` and the native library `libopencv_java430.so` `[DNN-OpenCV-Classification-with-Java/README.md:130-132]()`.

### Java DNN Inference Pipeline
The implementation in `DnnOpenCV.java` follows a standard deep learning inference flow using the `org.opencv.dnn` package.

**Model Loading:**
Models are loaded from ONNX format using `Dnn.readNetFromONNX()` `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:119-119]()`.

**Data Flow & Preprocessing:**
1. **Image Read**: Loading via `Imgcodecs.imread()` `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:59-59]()`.
2. **Resizing**: Adjusting to 256x256 before cropping `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:65-65]()`.
3. **Center Crop**: Manual implementation to extract the center `TARGET_IMG_WIDTH` x `TARGET_IMG_HEIGHT` `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:45-55]()`.
4. **Blob Creation**: Using `Dnn.blobFromImage()` with ImageNet mean `(0.485, 0.456, 0.406)` and swapRB enabled `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:77-84]()`.
5. **Normalization**: Dividing by standard deviation `(0.229, 0.224, 0.225)` using `Core.divide()` `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:87-87]()`.

**Execution:**
The `Net.forward()` method executes the inference, returning a `Mat` containing class probabilities `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:126-126]()`. The predicted class is determined by finding the index of the maximum value via `Core.minMaxLoc()` `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:104-104]()`.

**Java DNN Data Flow Diagram**
This diagram maps the Java class methods to the underlying OpenCV entities.

```mermaid
graph TD
    subgraph "DnnOpenCV.java"
        A["main()"] --> B["getPreprocessedImage()"]
        B --> C["Dnn.blobFromImage()"]
        C --> D["Core.divide(blob, STD)"]
        D --> E["Net.setInput(inputBlob)"]
        E --> F["Net.forward()"]
        F --> G["getPredictedClass()"]
        G --> H["Core.minMaxLoc()"]
    end

    subgraph "Native OpenCV Entities"
        C -.-> n1["cv::dnn::blobFromImage"]
        F -.-> n2["cv::dnn::Net::forward"]
        H -.-> n3["cv::minMaxLoc"]
    end
```
Sources: `[DNN-OpenCV-Classification-with-Java/DnnOpenCV.java:23-140]()`, `[DNN-OpenCV-Classification-with-Java/README.md:175-186]()`

## Edge Linux Deployment (Raspberry Pi & Others)

Deploying to edge devices like the Raspberry Pi requires specialized installation scripts to handle architecture-specific optimizations and limited resources.

### Automated Installation
The repository provides shell scripts to automate the installation of OpenCV 3 and 4 on various edge and server platforms:
* **Raspberry Pi**: `installOpenCV-4-raspberry-pi.sh` and `installOpenCV-3-raspberry-pi.sh` `[InstallScripts/README.md:37-40]()`.
* **General Linux**: Scripts for Ubuntu, CentOS, and Red Hat are provided to ensure consistent environments `[InstallScripts/README.md:15-31]()`.

### Verification Tools
For newer deployments (OpenCV 5.0.0), the `Install-OpenCV-5-on-Linux` directory contains tools to verify that an edge installation is functional.

| Script | Purpose | Key Checks |
| :--- | :--- | :--- |
| `verify-opencv5.sh` | Validates wheel or source builds | Version check, SIFT detection, BRIEF extraction `[Install-OpenCV-5-on-Linux/verify-opencv5.sh:9-14]()` |
| `configure-opencv5.sh` | Reproduces tested CMake configs | `desktop-cpu` or `headless-cuda` profiles `[Install-OpenCV-5-on-Linux/configure-opencv5.sh:9-14]()` |

**Edge Verification Workflow**
This diagram illustrates how the verification scripts interact with the system environment.

```mermaid
graph LR
    subgraph "Verification Environment"
        V["verify-opencv5.sh"] --> P["verify_python.py"]
        V --> CS["cpp-smoke/main.cpp"]
    end

    subgraph "System Entities"
        P --> CV2["cv2.getBuildInformation()"]
        P --> CUDA["cv2.cuda.getCudaEnabledDeviceCount()"]
        CS --> LIB["OpenCV_LIBS (find_package)"]
    end

    subgraph "Checks"
        CV2 --> C1["GTK3/FFMPEG/GStreamer"]
        CUDA --> C2["GPU Upload/Download"]
        LIB --> C3["C++17 Compatibility"]
    end
```
Sources: `[Install-OpenCV-5-on-Linux/README.md:1-10]()`, `[Install-OpenCV-5-on-Linux/verify-opencv5.sh:43-61]()`, `[Install-OpenCV-5-on-Linux/cpp-smoke/main.cpp:19-101]()`

## Headless & CUDA Optimization

For edge devices with NVIDIA GPUs (like Jetson or edge servers), the repository details a `headless-cuda` profile.

### Configuration Parameters
The `configure-opencv5.sh` script enforces strict requirements for CUDA-enabled edge builds:
* **CMake 3.18+**: Required for modern CUDA support `[Install-OpenCV-5-on-Linux/configure-opencv5.sh:44-46]()`.
* **ArchitectureAgreement**: Requires matching `cuda-arch-cmake` (e.g., 61) and `cuda-arch-opencv` (e.g., 6.1) `[Install-OpenCV-5-on-Linux/README.md:109-111]()`.
* **Optimization Flags**: Disables heavy UI components like `WITH_GTK` and `WITH_QT` in favor of headless operation `[Install-OpenCV-5-on-Linux/configure-opencv5.sh:201-229]()`.

### Runtime Validation
The `verify_python.py` script performs a "smoke test" to ensure the GPU is actually utilized:
1. **Device Count**: Calls `cv2.cuda.getCudaEnabledDeviceCount()` `[Install-OpenCV-5-on-Linux/verify_python.py:147-147]()`.
2. **GpuMat Operations**: Uploads a `numpy` array to `cv2.cuda_GpuMat`, performs `cv2.cuda.cvtColor`, and downloads the result to verify parity with CPU operations `[Install-OpenCV-5-on-Linux/verify_python.py:156-166]()`.

Sources: `[Install-OpenCV-5-on-Linux/configure-opencv5.sh:12-14]()`, `[Install-OpenCV-5-on-Linux/verify_python.py:146-168]()`

---

# Page: Object Tracking

# Object Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb](Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb)
- [Building MobileViT from Scratch in Keras 3/README.md](Building MobileViT from Scratch in Keras 3/README.md)
- [CameraCalibration/CMakeLists.txt](CameraCalibration/CMakeLists.txt)
- [CameraCalibration/README.md](CameraCalibration/README.md)
- [CameraCalibration/calibration_utils.hpp](CameraCalibration/calibration_utils.hpp)
- [CameraCalibration/calibration_utils.py](CameraCalibration/calibration_utils.py)
- [CameraCalibration/cameraCalibration.cpp](CameraCalibration/cameraCalibration.cpp)
- [CameraCalibration/cameraCalibration.py](CameraCalibration/cameraCalibration.py)
- [CameraCalibration/cameraCalibrationWithUndistortion.cpp](CameraCalibration/cameraCalibrationWithUndistortion.cpp)
- [CameraCalibration/cameraCalibrationWithUndistortion.py](CameraCalibration/cameraCalibrationWithUndistortion.py)
- [CameraCalibration/requirements.txt](CameraCalibration/requirements.txt)
- [CameraCalibration/tests/assert_cli_failure.cmake](CameraCalibration/tests/assert_cli_failure.cmake)
- [CameraCalibration/tests/run_undistortion_cli.cmake](CameraCalibration/tests/run_undistortion_cli.cmake)
- [CenterofBlob/README.md](CenterofBlob/README.md)
- [GOTURN/README.md](GOTURN/README.md)
- [GOTURN/goturn.prototxt](GOTURN/goturn.prototxt)
- [GOTURN/goturnTracker.cpp](GOTURN/goturnTracker.cpp)
- [GOTURN/goturnTracker.py](GOTURN/goturnTracker.py)
- [README.md](README.md)
- [tracking/CMakeLists.txt](tracking/CMakeLists.txt)
- [tracking/README.md](tracking/README.md)
- [tracking/download_models.py](tracking/download_models.py)
- [tracking/models/.gitignore](tracking/models/.gitignore)
- [tracking/models/README.md](tracking/models/README.md)
- [tracking/render_tracker_comparison.py](tracking/render_tracker_comparison.py)
- [tracking/tests/test_download_models.py](tracking/tests/test_download_models.py)
- [tracking/tests/test_render_tracker_comparison.py](tracking/tests/test_render_tracker_comparison.py)
- [tracking/tests/test_tracker.py](tracking/tests/test_tracker.py)
- [tracking/tracker.cpp](tracking/tracker.cpp)
- [tracking/tracker.py](tracking/tracker.py)

</details>



Object tracking is a fundamental computer vision task that involves locating and following objects of interest across consecutive video frames. Unlike object detection, which identifies objects in each frame independently, tracking maintains object identity over time, enabling applications such as surveillance, autonomous driving, and activity recognition.

This page provides a high-level overview of the tracking implementations in the repository, ranging from classic correlation filters to modern deep-learning-based regression networks.

## Overview of Tracking Technologies

The repository demonstrates two primary categories of tracking:
1.  **Single-Object Tracking (SOT):** Focuses on following a single target initialized by a bounding box.
2.  **Multi-Object Tracking (MOT):** Tracks multiple identities simultaneously, often using a "tracking-by-detection" paradigm.

### System Architecture: API to Code Entity Mapping

The following diagram maps the logical tracking components to the specific classes and functions used in the `tracking/` module.

```mermaid
flowchart TD
    subgraph "OpenCV Tracking API"
        API["cv::Tracker / cv2.Tracker"]
        
        subgraph "Classic Trackers"
            MIL["cv::TrackerMIL"]
            CSRT["cv::TrackerCSRT"]
            KCF["cv::TrackerKCF"]
        end
        
        subgraph "DNN Trackers"
            DASIAM["cv::TrackerDaSiamRPN"]
            NANO["cv::TrackerNano"]
            VIT["cv::TrackerVit"]
        end
    end

    subgraph "Code Implementation"
        PY_CREATE["create_tracker() in tracking/tracker.py"]
        CPP_CREATE["createTracker() in tracking/tracker.cpp"]
        
        PY_CREATE -.-> MIL
        PY_CREATE -.-> DASIAM
        CPP_CREATE -.-> CSRT
        CPP_CREATE -.-> VIT
    end
```
Sources: [tracking/tracker.py:19-41](), [tracking/tracker.cpp:80-142]()

## Single-Object Tracking (SOT)

The modern OpenCV tracking API provides a unified interface for both classic and neural-network-backed trackers. Users initialize a tracker with a specific region of interest (ROI) and update it sequentially.

*   **Classic Trackers:** The repository covers `MIL` (Multiple Instance Learning), `KCF` (Kernelized Correlation Filters), and `CSRT` (Discriminative Correlation Filter with Channel and Spatial Reliability). These are lightweight and do not require external weights [tracking/tracker.py:19-19]().
*   **DNN-Based Trackers:** Modern implementations like `DaSiamRPN`, `NanoTrack v2`, and `VitTrack` (Vision Transformer) use ONNX models for higher robustness against occlusions and scale changes [tracking/tracker.py:21-32]().

For detailed implementation and model setup, see **[GOTURN Tracker](#8.1)** and the **[Multi-Object Tracking](#8.2)** child pages.

### Initialization Workflow

```mermaid
sequenceDiagram
    participant User
    participant Script as tracker.py / object_tracker
    participant Tracker as cv::Tracker Instance

    User->>Script: Provide --bbox x,y,w,h or --select-roi
    Script->>Tracker: createTracker(name)
    Script->>Tracker: init(first_frame, bbox)
    
    loop Every Frame
        Script->>Tracker: update(current_frame)
        Tracker-->>Script: return success, new_bbox
        Script->>User: Display/Save Result
    end
```
Sources: [tracking/tracker.py:130-162](), [tracking/tracker.cpp:80-142](), [tracking/README.md:60-85]()

## Deep Learning Trackers

Deep learning trackers utilize pre-trained models to regress the object's position. The repository provides a dedicated utility, `download_models.py`, to fetch the necessary ONNX and Caffe files for these algorithms.

| Tracker | Required Files | Code Entity |
| :--- | :--- | :--- |
| **GOTURN** | `goturn.caffemodel`, `goturn.prototxt` | `cv2.TrackerGOTURN_create` |
| **DaSiamRPN** | `dasiamrpn_model.onnx`, `kernel_cls1`, `kernel_r1` | `cv::TrackerDaSiamRPN` |
| **NanoTrack** | `nanotrack_backbone_sim.onnx`, `nanotrack_head_sim.onnx` | `cv::TrackerNano` |
| **VitTrack** | `object_tracking_vittrack_2023sep.onnx` | `cv::TrackerVit` |

Sources: [tracking/tracker.py:21-38](), [GOTURN/README.md:8-12](), [tracking/README.md:52-58]()

For details on the Caffe-based regression network, see **[GOTURN Tracker](#8.1)**.

## Multi-Object Tracking (MOT)

Multi-object tracking extends SOT by managing multiple identities and handling entries/exits from the scene. The repository demonstrates integration with advanced frameworks such as:
*   **DeepSORT:** Combining Kalman Filters with deep learning descriptors for re-identification.
*   **YOLO Integration:** Using YOLOv8 and YOLO26 for detection-led tracking [README.md:33-34]().
*   **Roboflow Trackers:** Utilizing standardized tracking pipelines for production use.

For details, see **[Multi-Object Tracking](#8.2)**.

## Comparison and Benchmarking

The repository includes a comparison utility, `render_tracker_comparison.py`, which allows users to run multiple trackers (e.g., MIL, DASIAMRPN, NANO, VIT) simultaneously on the same video source to evaluate their stability and speed [tracking/render_tracker_comparison.py:88-120]().

Sources: [tracking/README.md:86-120]()

---

# Page: GOTURN Tracker

# GOTURN Tracker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CameraCalibration/CMakeLists.txt](CameraCalibration/CMakeLists.txt)
- [CameraCalibration/README.md](CameraCalibration/README.md)
- [CameraCalibration/calibration_utils.hpp](CameraCalibration/calibration_utils.hpp)
- [CameraCalibration/calibration_utils.py](CameraCalibration/calibration_utils.py)
- [CameraCalibration/cameraCalibration.cpp](CameraCalibration/cameraCalibration.cpp)
- [CameraCalibration/cameraCalibration.py](CameraCalibration/cameraCalibration.py)
- [CameraCalibration/cameraCalibrationWithUndistortion.cpp](CameraCalibration/cameraCalibrationWithUndistortion.cpp)
- [CameraCalibration/cameraCalibrationWithUndistortion.py](CameraCalibration/cameraCalibrationWithUndistortion.py)
- [CameraCalibration/requirements.txt](CameraCalibration/requirements.txt)
- [CameraCalibration/tests/assert_cli_failure.cmake](CameraCalibration/tests/assert_cli_failure.cmake)
- [CameraCalibration/tests/run_undistortion_cli.cmake](CameraCalibration/tests/run_undistortion_cli.cmake)
- [CenterofBlob/README.md](CenterofBlob/README.md)
- [GOTURN/README.md](GOTURN/README.md)
- [GOTURN/goturn.prototxt](GOTURN/goturn.prototxt)
- [GOTURN/goturnTracker.cpp](GOTURN/goturnTracker.cpp)
- [GOTURN/goturnTracker.py](GOTURN/goturnTracker.py)

</details>



## Purpose and Scope

This document describes the GOTURN (Generic Object Tracking Using Regression Networks) tracker implementation in the LearnOpenCV repository. It covers the setup and implementation of the GOTURN algorithm for single-object tracking in videos using a Caffe-based regression network. This implementation is provided for both Python and C++ using the OpenCV Tracking API.

## Overview

GOTURN is a deep learning-based object tracking algorithm that treats tracking as a regression problem. It uses a Siamese-style convolutional neural network to compare a target object in a previous frame with a search region in the current frame to predict the object's new bounding box. Unlike traditional trackers that require online learning, GOTURN is trained offline and performs simple forward passes during inference, enabling high-speed tracking.

### System Mapping: Conceptual to Code Entities

The following diagram bridges the conceptual tracking workflow with the specific code entities found in the repository.

**Tracking Workflow Mapping**
```mermaid
graph LR
    subgraph "Natural Language Space"
        direction TB
        A["Initialize Tracker"]
        B["Load Video"]
        C["Define Target"]
        D["Update State"]
        E["Draw Result"]
    end

    subgraph "Code Entity Space (C++/Python)"
        direction TB
        A1["cv::TrackerGOTURN::create() / cv2.TrackerGOTURN_create()"]
        B1["cv::VideoCapture / cv2.VideoCapture"]
        C1["cv::Rect2d / bbox tuple"]
        D1["tracker->update() / tracker.update()"]
        E1["cv::rectangle() / cv2.rectangle()"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
```
Sources: [GOTURN/goturnTracker.cpp:17-60](), [GOTURN/goturnTracker.py:16-62]()

## Model Setup and Requirements

The GOTURN tracker relies on a pre-trained Caffe model consisting of two files. These must be present in the execution directory.

1.  **`goturn.prototxt`**: Defines the Siamese network architecture, including the dual-input branches (`data1` and `data2`) and the regression layers.
2.  **`goturn.caffemodel`**: Contains the weights learned during offline training.

### Model Acquisition
The repository provides instructions for downloading these files from a Dropbox mirror or the official `opencv_extra` repository. On Linux, split zip files from the official source must be merged using `cat` before extraction.

Sources: [GOTURN/README.md:8-51](), [GOTURN/goturn.prototxt:1-14]()

## Implementation Details

The implementation leverages the `cv::Tracker` abstraction, allowing for a standardized tracking loop.

### GOTURN Data Flow
The following diagram illustrates the internal data flow of the GOTURN regression network as defined in the model configuration.

**GOTURN Network Data Flow**
```mermaid
flowchart TD
    subgraph "Input Processing"
        data1["'data1' (Prev Frame Crop)"]
        data2["'data2' (Curr Frame Search)"]
    end

    subgraph "Feature Extraction (Siamese Branches)"
        subgraph "Branch 1"
            conv11["'conv11'"] --> pool11["'pool11'"] --> norm11["'norm11'"]
            norm11 --> conv15["... 'conv15'"] --> pool15["'pool15'"]
        end
        subgraph "Branch 2"
            conv21["'conv21'"] --> pool21["'pool21'"] --> norm21["'norm21'"]
            norm21 --> conv25["... 'conv25'"] --> pool25["'pool25'"]
        end
    end

    subgraph "Regression Head"
        concat["'concat' Layer"]
        fc6["'fc6' (Fully Connected)"]
        fc7["'fc7'"]
        fc8["'fc8' (Output)"]
    end

    data1 --> conv11
    data2 --> conv21
    pool15 --> concat
    pool25 --> concat
    concat --> fc6 --> fc7 --> fc8
    fc8 --> bbox["Predicted Bounding Box"]
```
Sources: [GOTURN/goturn.prototxt:3-587]()

### Core Components and Logic

| Component | C++ Entity | Python Entity | Description |
| :--- | :--- | :--- | :--- |
| **Tracker Creation** | `TrackerGOTURN::create()` | `cv2.TrackerGOTURN_create()` | Instantiates the tracker object. |
| **Initialization** | `tracker->init(frame, bbox)` | `tracker.init(frame, bbox)` | Sets the initial frame and target ROI. |
| **Update** | `tracker->update(frame, bbox)` | `tracker.update(frame)` | Performs inference to find the object in the new frame. |
| **Bounding Box** | `Rect2d bbox(287, 23, 86, 320)` | `bbox = (276, 23, 86, 320)` | Stores `(x, y, width, height)`. |

Sources: [GOTURN/goturnTracker.cpp:17-52](), [GOTURN/goturnTracker.py:16-52]()

## Execution Guide

### Python Implementation
The script `goturnTracker.py` includes a safety check to ensure model files exist before proceeding with the `cv2.VideoCapture` and tracking loop.

```python
# Model check
if not (os.path.isfile('goturn.caffemodel') and os.path.isfile('goturn.prototxt')):
    sys.exit()
```
Sources: [GOTURN/goturnTracker.py:6-13]()

### C++ Implementation
The C++ version uses `Ptr<Tracker>` for memory management and provides real-time FPS feedback using `getTickCount()` and `getTickFrequency()`.

```cpp
// Initialize tracker with first frame and bounding box
tracker->init(frame, bbox);
// Update the tracking result
bool ok = tracker->update(frame, bbox);
```
Sources: [GOTURN/goturnTracker.cpp:44-52]()

### Compilation
The C++ code can be compiled using `g++` and `pkg-config`:
```bash
g++ goturnTracker.cpp -o goturnTracker `pkg-config opencv --cflags --libs`
```
Sources: [GOTURN/README.md:61]()

## Performance and Troubleshooting

*   **FPS Calculation**: Both implementations calculate FPS by measuring the time delta around the `update()` call.
*   **Tracking Failure**: If `update()` returns `false`, the system displays a "Tracking failure detected" message on the frame.
*   **ROI Selection**: While the code provides hardcoded coordinates for `chaplin.mp4`, users can uncomment `selectROI` to interactively select a target.

Sources: [GOTURN/goturnTracker.cpp:41-65](), [GOTURN/goturnTracker.py:37-65]()

---

# Page: Multi-Object Tracking

# Multi-Object Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3D-LiDAR-Object-Detection/requirements.txt](3D-LiDAR-Object-Detection/requirements.txt)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md](A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb](A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt](A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt)
- [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb](Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb)
- [Building MobileViT from Scratch in Keras 3/README.md](Building MobileViT from Scratch in Keras 3/README.md)
- [ConvexHull/README.md](ConvexHull/README.md)
- [ConvexHull/example.cpp](ConvexHull/example.cpp)
- [ConvexHull/example.py](ConvexHull/example.py)
- [ConvexHull/sample.jpg](ConvexHull/sample.jpg)
- [Efficient-image-loading/requirements.txt](Efficient-image-loading/requirements.txt)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md)
- [Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py](Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py)
- [Intro-to-Generative-Adversarial-Network/readme.md](Intro-to-Generative-Adversarial-Network/readme.md)
- [Intro-to-Generative-Adversarial-Network/requirements.txt](Intro-to-Generative-Adversarial-Network/requirements.txt)
- [MultiObjectTracker/README.md](MultiObjectTracker/README.md)
- [ObjectDetection-YOLO/CMakeLists.txt](ObjectDetection-YOLO/CMakeLists.txt)
- [ObjectDetection-YOLO/LICENSE](ObjectDetection-YOLO/LICENSE)
- [ObjectDetection-YOLO/README.md](ObjectDetection-YOLO/README.md)
- [ObjectDetection-YOLO/bird.jpg](ObjectDetection-YOLO/bird.jpg)
- [ObjectDetection-YOLO/coco.names](ObjectDetection-YOLO/coco.names)
- [ObjectDetection-YOLO/getModels.sh](ObjectDetection-YOLO/getModels.sh)
- [ObjectDetection-YOLO/object_detection_yolo.py](ObjectDetection-YOLO/object_detection_yolo.py)
- [ObjectDetection-YOLO/run.mp4](ObjectDetection-YOLO/run.mp4)
- [ObjectDetection-YOLO/yolov3.cfg](ObjectDetection-YOLO/yolov3.cfg)
- [Optical-Character-Recognition-using-PaddleOCR/readme.md](Optical-Character-Recognition-using-PaddleOCR/readme.md)
- [README.md](README.md)
- [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb](Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb)
- [Roboflow_Trackers_Demo/readme.md](Roboflow_Trackers_Demo/readme.md)
- [SVM-using-Python/README.md](SVM-using-Python/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt)
- [Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md](Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md)
- [centernet-with-tf-hub/README.md](centernet-with-tf-hub/README.md)
- [centernet-with-tf-hub/requirements.txt](centernet-with-tf-hub/requirements.txt)
- [gpu_arch_and_CUDA/README.md](gpu_arch_and_CUDA/README.md)
- [gpu_arch_and_CUDA/cuda_matmul.cu](gpu_arch_and_CUDA/cuda_matmul.cu)
- [tracking/CMakeLists.txt](tracking/CMakeLists.txt)
- [tracking/README.md](tracking/README.md)
- [tracking/download_models.py](tracking/download_models.py)
- [tracking/models/.gitignore](tracking/models/.gitignore)
- [tracking/models/README.md](tracking/models/README.md)
- [tracking/render_tracker_comparison.py](tracking/render_tracker_comparison.py)
- [tracking/tests/test_download_models.py](tracking/tests/test_download_models.py)
- [tracking/tests/test_render_tracker_comparison.py](tracking/tests/test_render_tracker_comparison.py)
- [tracking/tests/test_tracker.py](tracking/tests/test_tracker.py)
- [tracking/tracker.cpp](tracking/tracker.cpp)
- [tracking/tracker.py](tracking/tracker.py)
- [video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb](video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb)
- [video-classification-and-human-activity-recognition/README.md](video-classification-and-human-activity-recognition/README.md)
- [video-classification-and-human-activity-recognition/requirements.txt](video-classification-and-human-activity-recognition/requirements.txt)
- [zoom-gestures/README.md](zoom-gestures/README.md)

</details>



## Purpose and Scope

This document explains how to implement multi-object tracking (MOT) systems using OpenCV and modern tracking libraries. Multi-object tracking extends beyond single-object tracking (see [GOTURN Tracker](#8.1)) by tracking multiple objects simultaneously while preserving their identities across video frames. This includes handling challenges like occlusions, objects entering and exiting the scene, and ID management using algorithms like **DeepSORT**, **ByteTrack**, and the unified OpenCV tracking API.

Sources: [tracking/tracker.py:1-42](), [tracking/tracker.cpp:1-142](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:8-17]()

## Approaches to Multi-Object Tracking

There are several approaches to implementing multi-object tracking, each with different trade-offs:

| Approach | Description | Pros | Cons |
|----------|-------------|------|------|
| **Multiple Single-Object Trackers** | Use a separate tracker instance for each object via `cv::Tracker` or `cv2.Tracker`. | Simple implementation; uses existing OpenCV trackers like CSRT/KCF. | No interaction between trackers; prone to ID switching; high CPU cost per track. |
| **Detection + Association (SORT/DeepSORT)** | Detect objects in each frame, then associate detections with existing tracks using Kalman filters and Hungarian matching. | Robust to drift; handles new objects entering the scene. | Requires external object detector (e.g., YOLO); more complex data association logic. |
| **Roboflow Trackers (ByteTrack/SORT)** | High-level API for advanced MOT algorithms that integrate seamlessly with inference models. | Handles moving cameras with motion compensation; supports segmentation masks. | Requires additional dependencies like `inference` and `trackers`. |

Sources: [tracking/tracker.py:18-41](), [tracking/tracker.cpp:80-142](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:8-17](), [ObjectDetection-YOLO/README.md:1-21]()

## Multi-Object Tracking Architecture

### Unified Tracker Creation Pipeline
OpenCV provides a unified API for both classic and deep-learning-based trackers. The implementation must handle model-backed trackers (DaSiamRPN, NanoTrack, VitTrack) which require external ONNX files.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests 'NANO'"]
        B["User requests 'CSRT'"]
    end

    subgraph "Code Entity Space: tracking/tracker.py"
        A --> C["create_tracker(name='NANO')"]
        B --> D["create_tracker(name='CSRT')"]
        
        C --> E["_create_model_tracker()"]
        E --> F["cv2.TrackerNano_create(params)"]
        
        D --> G["cv2.legacy.TrackerCSRT_create()"]
    end

    subgraph "Code Entity Space: tracking/tracker.cpp"
        C -.-> H["createTracker('NANO')"]
        H --> I["cv::TrackerNano::create(parameters)"]
        
        D -.-> J["createTracker('CSRT')"]
        J --> K["cv::TrackerCSRT::create()"]
    end
```
Sources: [tracking/tracker.py:74-162](), [tracking/tracker.cpp:79-142]()

### Multi-Object Tracking Pipeline (Roboflow ByteTrack)
The modern MOT pipeline uses a detection model (like RF-DETR) followed by a tracker that maintains trajectories.

```mermaid
flowchart TD
    A["Input Frame"] --> B["model.infer() - RF-DETR"]
    B --> C["sv.Detections.from_inference()"]
    C --> D["tracker.update_with_detections()"]
    D --> E["Annotators - Box/Label/Trace"]
    E --> F["Target Video/Display"]
    F --> G["Next Frame"]
    G --> A
    
    subgraph "Track Association"
        D1["ByteTrack Algorithm"]
        D2["Motion Compensation"]
        D3["ID Assignment"]
    end
```
Sources: [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:129-216]()

## Implementation Details

### Model-Backed Tracker Initialization
Deep learning trackers in OpenCV require specific parameter objects to link to ONNX model files.

| Tracker Name | Model Files | Parameter Class |
|--------------|-------------|-----------------|
| **DaSiamRPN** | `dasiamrpn_model.onnx`, `dasiamrpn_kernel_cls1.onnx`, `dasiamrpn_kernel_r1.onnx` | `cv2.TrackerDaSiamRPN_Params` |
| **NanoTrack** | `nanotrack_backbone_sim.onnx`, `nanotrack_head_sim.onnx` | `cv2.TrackerNano_Params` |
| **VitTrack** | `object_tracking_vittrack_2023sep.onnx` | `cv2.TrackerVit_Params` |

Sources: [tracking/tracker.py:21-38](), [tracking/tracker.cpp:95-137](), [tracking/download_models.py:37-56]()

### Tracking-by-Detection Logic (Python API)
Using the `trackers` library with `supervision` for visualization:
1. **Initialize**: Load the model and tracker [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:149-155]().
2. **Inference**: Detect objects in the frame [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:213-214]().
3. **Update**: Pass detections to `tracker.update_with_detections()` to get tracked objects with consistent IDs [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:215-216]().
4. **Annotate**: Use `sv.TraceAnnotator` to draw historical trajectories [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:189-193]().

### Classic Tracker Capability Check
In C++, trackers like CSRT and KCF are often part of the `opencv_contrib` modules. The codebase uses preprocessor checks to handle their presence:
[tracking/tracker.cpp:7-13]()
```cpp
#if __has_include(<opencv2/tracking.hpp>)
#include <opencv2/tracking.hpp>
#define LEARNOPENCV_HAS_CONTRIB_TRACKING 1
#endif
```

## Advanced MOT Algorithms

### ByteTrack
ByteTrack improves on standard tracking by associating almost every detection box instead of only high-score ones. This reduces ID switches caused by occlusion.
Sources: [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:10-15](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:129-137]()

### DeepSORT
DeepSORT (Simple Online and Realtime Tracking with a Deep Association Metric) integrates appearance descriptors extracted from a Re-Identification (Re-ID) network to associate detections across frames, even after long periods of occlusion.
Sources: [Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md:1-12]()

## Tracker Selection Guide

| Tracker | Speed | Backend | Best For |
|---------|-------|---------|----------|
| **MIL** | Moderate | CPU | Baseline; available in all OpenCV builds [tracking/tracker.py:153-162](). |
| **KCF/CSRT** | Fast/Slow | CPU | Classic visual tracking without neural networks [tracking/tracker.py:19](). |
| **NanoTrack** | Very Fast | DNN/ONNX | Real-time tracking on edge devices [tracking/tracker.py:27-30](). |
| **VitTrack** | Moderate | DNN/ONNX | Stability on full-body targets [tracking/README.md:79-82](). |
| **ByteTrack** | Fast | GPU/Inference | Complex scenes with multiple overlapping objects [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:129-137](). |

Sources: [tracking/tracker.py:18-42](), [tracking/README.md:25-34](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:149-155]()

## Performance Optimization

1. **GPU Acceleration**: Use `device='gpu'` for YOLO-based detection to reduce latency [ObjectDetection-YOLO/README.md:37-47]().
2. **Confidence Thresholding**: Filter low-confidence detections (e.g., `CONFIDENCE_THRESHOLD = 0.2`) before passing to the tracker to reduce false tracks [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:205-214]().
3. **Non-Maximum Suppression (NMS)**: Use NMS to remove redundant overlapping bounding boxes [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:12](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:214]().

Sources: [ObjectDetection-YOLO/README.md:37-47](), [Roboflow_Trackers_Demo/Roboflow_Trackers.ipynb:205-214](), [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md:12]()

---

# Page: Face Analysis & Biometrics

# Face Analysis & Biometrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FaceAverage/CMakeLists.txt](FaceAverage/CMakeLists.txt)
- [FaceAverage/README.md](FaceAverage/README.md)
- [FaceAverage/faceAverage.cpp](FaceAverage/faceAverage.cpp)
- [FaceAverage/faceAverage.py](FaceAverage/faceAverage.py)
- [FaceAverage/readme-images/average-face-opencv-2026.jpg](FaceAverage/readme-images/average-face-opencv-2026.jpg)
- [FaceAverage/requirements.txt](FaceAverage/requirements.txt)
- [FaceAverage/test_face_average.py](FaceAverage/test_face_average.py)
- [FaceDetectionComparison/CMakeLists.txt](FaceDetectionComparison/CMakeLists.txt)
- [FaceDetectionComparison/face_detection_dlib_hog.cpp](FaceDetectionComparison/face_detection_dlib_hog.cpp)
- [FaceDetectionComparison/face_detection_dlib_hog.py](FaceDetectionComparison/face_detection_dlib_hog.py)
- [FaceDetectionComparison/face_detection_dlib_mmod.cpp](FaceDetectionComparison/face_detection_dlib_mmod.cpp)
- [FaceDetectionComparison/face_detection_dlib_mmod.py](FaceDetectionComparison/face_detection_dlib_mmod.py)
- [FaceDetectionComparison/face_detection_opencv_dnn.cpp](FaceDetectionComparison/face_detection_opencv_dnn.cpp)
- [FaceDetectionComparison/face_detection_opencv_dnn.py](FaceDetectionComparison/face_detection_opencv_dnn.py)
- [FaceDetectionComparison/face_detection_opencv_haar.cpp](FaceDetectionComparison/face_detection_opencv_haar.cpp)
- [FaceDetectionComparison/face_detection_opencv_haar.py](FaceDetectionComparison/face_detection_opencv_haar.py)
- [FaceDetectionComparison/run-all.cpp](FaceDetectionComparison/run-all.cpp)
- [FaceDetectionComparison/run-all.py](FaceDetectionComparison/run-all.py)
- [HeadPose/CMakeLists.txt](HeadPose/CMakeLists.txt)
- [HeadPose/README.md](HeadPose/README.md)
- [HeadPose/headPose.cpp](HeadPose/headPose.cpp)
- [HeadPose/headPose.jpg](HeadPose/headPose.jpg)
- [HeadPose/headPose.py](HeadPose/headPose.py)
- [ImageAlignment/README.md](ImageAlignment/README.md)

</details>



This section provides a high-level overview of face-related computer vision implementations in the LearnOpenCV repository. These modules cover the full pipeline of facial analysis—from locating faces in a frame to advanced geometric manipulations like averaging, morphing, and 3D orientation estimation.

The implementations are provided in both Python and C++, utilizing various backends including OpenCV's DNN module, `dlib`, and traditional computer vision algorithms like Delaunay triangulation and Perspective-n-Point (PnP).

## System Architecture: Face Analysis Pipelines

The following diagram illustrates how different components in the codebase interact to perform facial analysis tasks, mapping high-level concepts to specific code entities.

### Facial Analysis Workflow
```mermaid
graph TD
    subgraph "Detection Layer"
        Input["Input Image/Video"] --> YN["YuNetDetector (C++)"]
        Input --> YNP["face_detection_opencv_dnn.py"]
        Input --> HD["HaarDetector"]
    end

    subgraph "Geometry & Alignment"
        YN --> LM["68-Point Landmarks"]
        LM --> ST["similarity_transform()"]
        ST --> DT["calculate_delaunay_triangles()"]
    end

    subgraph "Applications"
        DT --> AF["create_average_face()"]
        LM --> HP["solvePnP (Head Pose)"]
    end

    AF --> Out1["average-face.jpg"]
    HP --> Out2["head-pose-result.jpg"]
```
**Sources:** [FaceDetectionComparison/face_detection_opencv_dnn.cpp:171-184](), [FaceAverage/faceAverage.py:144-194](), [HeadPose/headPose.py:68-89]()

## Face Detection Methods
The repository provides a comprehensive comparison of face detection technologies. While historical methods like Haar Cascades and dlib HOG are included for educational context, the primary focus is on modern, high-performance detectors.

*   **YuNet:** A fast and accurate CNN-based face detector optimized for edge devices, implemented via the OpenCV DNN module [FaceDetectionComparison/face_detection_opencv_dnn.cpp:21-38]().
*   **Historical Baselines:** Implementations for Haar Cascades [FaceDetectionComparison/face_detection_opencv_haar.py:14-23]() and dlib's HOG/MMOD detectors [FaceDetectionComparison/face_detection_dlib_mmod.py:15-49]() are provided for benchmarking.

For details, see [Face Detection Methods](#9.1).

## Face Averaging & Morphing
This module demonstrates how to combine multiple facial images into a single "average" face or transition between two faces. The process relies heavily on facial landmarks and geometric warping.

*   **Alignment:** Faces are normalized using eye-corner landmarks and a similarity transform [FaceAverage/faceAverage.cpp:104-127]().
*   **Triangulation:** Delaunay triangulation is performed on the mean landmark set to create a mesh [FaceAverage/faceAverage.py:72-99]().
*   **Warping:** Each face is warped triangle-by-triangle using piece-wise affine transforms to match the average geometry [FaceAverage/faceAverage.py:109-142]().

For details, see [Face Averaging & Morphing](#9.2).

## Head Pose Estimation
Head pose estimation determines the 3D orientation of a human head relative to the camera. This is achieved by mapping 2D facial landmarks to a generic 3D head model.

### Pose Estimation Data Flow
```mermaid
graph LR
    "IMAGE_POINTS (2D)" --> "cv2.solvePnP()"
    "MODEL_POINTS (3D)" --> "cv2.solvePnP()"
    "Camera Matrix" --> "cv2.solvePnP()"
    "cv2.solvePnP()" --> "rotation_vector"
    "cv2.solvePnP()" --> "translation_vector"
    "rotation_vector" --> "cv2.Rodrigues()"
    "cv2.Rodrigues()" --> "Euler Angles (Degrees)"
```
**Sources:** [HeadPose/headPose.py:17-39](), [HeadPose/headPose.py:52-65](), [HeadPose/headPose.py:74-80]()

The implementation uses the `solvePnP` (Perspective-n-Point) algorithm [HeadPose/headPose.py:74-80]() to calculate rotation and translation vectors, which are then converted into Euler angles (Pitch, Yaw, Roll) for human-readable metrics [HeadPose/headPose.py:138-154]().

For details, see [Head Pose Estimation](#9.3).

## Key Files Summary

| Feature | Primary Python File | Primary C++ File | Key Function/Class |
| :--- | :--- | :--- | :--- |
| **Detection** | `face_detection_opencv_dnn.py` | `face_detection_opencv_dnn.cpp` | `YuNetDetector` |
| **Averaging** | `faceAverage.py` | `faceAverage.cpp` | `create_average_face` |
| **Pose** | `headPose.py` | `headPose.cpp` | `estimate_pose` |
| **Alignment** | `image_alignment.py` | `image_alignment.cpp` | `cv::estimateAffinePartial2D` |

**Sources:** [FaceDetectionComparison/face_detection_opencv_dnn.cpp:171-184](), [FaceAverage/faceAverage.py:144-149](), [HeadPose/headPose.py:68-71](), [FaceAverage/faceAverage.cpp:121-122]()

---

# Page: Face Detection Methods

# Face Detection Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AgeGender/CMakeLists.txt](AgeGender/CMakeLists.txt)
- [AgeGender/README.md](AgeGender/README.md)
- [AgeGender/age_deploy.prototxt](AgeGender/age_deploy.prototxt)
- [AgeGender/gender_deploy.prototxt](AgeGender/gender_deploy.prototxt)
- [AgeGender/opencv_face_detector.pbtxt](AgeGender/opencv_face_detector.pbtxt)
- [AgeGender/opencv_face_detector_uint8.pb](AgeGender/opencv_face_detector_uint8.pb)
- [FaceDetectionComparison/CMakeLists.txt](FaceDetectionComparison/CMakeLists.txt)
- [FaceDetectionComparison/face_detection_dlib_hog.cpp](FaceDetectionComparison/face_detection_dlib_hog.cpp)
- [FaceDetectionComparison/face_detection_dlib_hog.py](FaceDetectionComparison/face_detection_dlib_hog.py)
- [FaceDetectionComparison/face_detection_dlib_mmod.cpp](FaceDetectionComparison/face_detection_dlib_mmod.cpp)
- [FaceDetectionComparison/face_detection_dlib_mmod.py](FaceDetectionComparison/face_detection_dlib_mmod.py)
- [FaceDetectionComparison/face_detection_opencv_dnn.cpp](FaceDetectionComparison/face_detection_opencv_dnn.cpp)
- [FaceDetectionComparison/face_detection_opencv_dnn.py](FaceDetectionComparison/face_detection_opencv_dnn.py)
- [FaceDetectionComparison/face_detection_opencv_haar.cpp](FaceDetectionComparison/face_detection_opencv_haar.cpp)
- [FaceDetectionComparison/face_detection_opencv_haar.py](FaceDetectionComparison/face_detection_opencv_haar.py)
- [FaceDetectionComparison/run-all.cpp](FaceDetectionComparison/run-all.cpp)
- [FaceDetectionComparison/run-all.py](FaceDetectionComparison/run-all.py)

</details>



This page provides a technical comparison of face detection approaches implemented in the `learnopencv` repository. It covers modern deep learning methods like **YuNet** via the OpenCV DNN module, as well as historical baselines including **Haar Cascades**, **dlib HOG**, and **dlib MMOD**.

## Overview of Methods

The repository demonstrates several face detection techniques, categorized by their underlying architecture and library requirements:

| Method | Library | Backend | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **YuNet** | OpenCV DNN | CNN (ONNX) | Fast, accurate, supports CPU/CUDA. |
| **Haar Cascades** | OpenCV | Adaboost | Historical baseline; fast but prone to false positives. |
| **HOG + SVM** | dlib | HOG Features | Robust for frontal faces; moderate speed. |
| **MMOD** | dlib | CNN | High accuracy; requires GPU for real-time performance. |

### System Architecture: Detection Pipeline
The following diagram illustrates the data flow from an input source (image or video) through the different detector implementations to the final annotated output.

**Face Detection Data Flow**
```mermaid
graph TD
    subgraph "Input Source"
        A["Input File (video/image)"]
    end

    subgraph "Detection Engines"
        B["YuNetDetector"]
        C["HaarDetector"]
        D["DlibHogDetector"]
    end

    subgraph "Processing Logic"
        E["detect(frame)"]
        F["draw_detections()"]
        G["validate_detections()"]
    end

    subgraph "Output"
        H["Annotated Image/Video"]
    end

    A --> B & C & D
    B & C & D --> E
    E --> G
    G --> F
    F --> H
```
**Sources:** [FaceDetectionComparison/run-all.py:85-107](), [FaceDetectionComparison/face_detection_opencv_dnn.cpp:169-184]()

---

## YuNet (OpenCV DNN)

YuNet is the primary recommended detector in the repository. It is implemented using the `cv::FaceDetectorYN` API in C++ and Python.

### Implementation Details
The detector is encapsulated in the `YuNetDetector` class, which handles model loading and inference.
*   **Model:** `face_detection_yunet_2026may.onnx` [FaceDetectionComparison/face_detection_opencv_dnn.cpp:24-27]()
*   **Parameters:**
    *   `score_threshold`: Minimum confidence for a detection (default: 0.7) [FaceDetectionComparison/face_detection_opencv_dnn.py:51]()
    *   `nms_threshold`: Non-Maximum Suppression IoU threshold (default: 0.3) [FaceDetectionComparison/face_detection_opencv_dnn.py:52]()
    *   `top_k`: Maximum number of boxes retained before NMS [FaceDetectionComparison/face_detection_opencv_dnn.py:53]()

### Code Entity Mapping
This diagram maps the natural language components of the YuNet pipeline to their specific code entities in both C++ and Python.

**YuNet Code Mapping**
```mermaid
graph LR
    subgraph "Logic"
        L1["Detection Inference"]
        L2["Visual Rendering"]
        L3["Result Validation"]
    end

    subgraph "Python Entities"
        P1["YuNetDetector.detect()"]
        P2["draw_detections()"]
        P3["validate_detections()"]
    end

    subgraph "C++ Entities"
        C1["YuNetDetector::detect()"]
        C2["learnopencv::face::draw()"]
        C3["learnopencv::face::validate()"]
    end

    L1 --- P1 & C1
    L2 --- P2 & C2
    L3 --- P3 & C3
```
**Sources:** [FaceDetectionComparison/face_detection_opencv_dnn.py:12-19](), [FaceDetectionComparison/face_detection_opencv_dnn.cpp:178-184]()

---

## Historical & Optional Baselines

The repository maintains historical detectors for benchmarking purposes. These are often conditionally compiled or executed based on the presence of legacy libraries.

### Haar Cascades
Uses the `cv::CascadeClassifier` with the `haarcascade_frontalface_default.xml` model.
*   **C++ Implementation:** `HaarDetector` class [FaceDetectionComparison/face_detection_opencv_haar.cpp:96]()
*   **Availability:** In OpenCV 5+, `CascadeClassifier` has moved out of the core `objdetect` API, so these targets are disabled for newer builds [FaceDetectionComparison/CMakeLists.txt:57-67]().

### dlib HOG and MMOD
*   **HOG:** Implemented via `DlibHogDetector`. It is a lightweight alternative for frontal face detection [FaceDetectionComparison/face_detection_dlib_hog.py:10-19]().
*   **MMOD:** A CNN-based detector (`mmod_human_face_detector.dat`) that provides higher robustness against occlusions and varied poses but at a significant computational cost [FaceDetectionComparison/face_detection_dlib_mmod.py:60-62]().

---

## Benchmarking & Comparison

The `run-all.py` (Python) and `run-all` (C++) utilities allow for side-by-side comparison of these methods by concatenating the output panels horizontally.

### Execution
Users can specify a subset of detectors to compare using the `--detectors` flag:
```bash
python run-all.py --input video.mp4 --detectors yunet,haar,hog --display
```
[FaceDetectionComparison/run-all.py:42-45]()

### Output Validation
The system includes a validation suite that ensures:
1.  **Geometry Consistency:** Output dimensions match the input (or the sum of panels) [FaceDetectionComparison/run-all.py:101-106]().
2.  **Frame Integrity:** Video writers preserve the exact frame count and frame rate of the source [FaceDetectionComparison/face_detection_opencv_dnn.py:79-102]().
3.  **Stability:** Stable output invariants are checked when the `--validate` flag is used [FaceDetectionComparison/face_detection_opencv_dnn.cpp:114]().

---

## Related Applications: Age & Gender Classification

Face detection serves as the first stage for higher-level analysis, such as Age and Gender classification.
*   **Models:** The repository uses Caffe models (`age_net.caffemodel`, `gender_net.caffemodel`) for these tasks [AgeGender/README.md:10-12]().
*   **Workflow:** 
    1.  Detect face using a DNN-based detector.
    2.  Pass the cropped face ROI to the Age/Gender networks.
    3.  Output classification results overlaid on the original frame.
[AgeGender/README.md:1-5]()

**Sources:**
* `FaceDetectionComparison/face_detection_opencv_dnn.cpp`
* `FaceDetectionComparison/face_detection_opencv_dnn.py`
* `FaceDetectionComparison/run-all.py`
* `FaceDetectionComparison/run-all.cpp`
* `FaceDetectionComparison/CMakeLists.txt`
* `FaceDetectionComparison/face_detection_dlib_mmod.py`
* `AgeGender/README.md`

---

# Page: Face Averaging & Morphing

# Face Averaging & Morphing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [BlobDetector/README.md](BlobDetector/README.md)
- [Colormap/README.md](Colormap/README.md)
- [Delaunay/.gitignore](Delaunay/.gitignore)
- [Delaunay/CMakeLists.txt](Delaunay/CMakeLists.txt)
- [Delaunay/README.md](Delaunay/README.md)
- [Delaunay/delaunay.cpp](Delaunay/delaunay.cpp)
- [Delaunay/delaunay.py](Delaunay/delaunay.py)
- [Delaunay/obama.jpg](Delaunay/obama.jpg)
- [Delaunay/obama.txt](Delaunay/obama.txt)
- [Delaunay/requirements.txt](Delaunay/requirements.txt)
- [Delaunay/tests/check_cpp_failures.cmake](Delaunay/tests/check_cpp_failures.cmake)
- [Delaunay/tests/check_cpp_regression.cmake](Delaunay/tests/check_cpp_regression.cmake)
- [Delaunay/tests/test_delaunay.py](Delaunay/tests/test_delaunay.py)
- [FaceAverage/CMakeLists.txt](FaceAverage/CMakeLists.txt)
- [FaceAverage/README.md](FaceAverage/README.md)
- [FaceAverage/faceAverage.cpp](FaceAverage/faceAverage.cpp)
- [FaceAverage/faceAverage.py](FaceAverage/faceAverage.py)
- [FaceAverage/readme-images/average-face-opencv-2026.jpg](FaceAverage/readme-images/average-face-opencv-2026.jpg)
- [FaceAverage/requirements.txt](FaceAverage/requirements.txt)
- [FaceAverage/test_face_average.py](FaceAverage/test_face_average.py)
- [FaceMorph/README.md](FaceMorph/README.md)
- [FaceSwap/README.md](FaceSwap/README.md)
- [FaceSwap/donald_trump.jpg](FaceSwap/donald_trump.jpg)
- [FaceSwap/donald_trump.jpg.txt](FaceSwap/donald_trump.jpg.txt)
- [FaceSwap/faceSwap.cpp](FaceSwap/faceSwap.cpp)
- [FaceSwap/faceSwap.py](FaceSwap/faceSwap.py)
- [FaceSwap/hillary_clinton.jpg](FaceSwap/hillary_clinton.jpg)
- [FaceSwap/hillary_clinton.jpg.txt](FaceSwap/hillary_clinton.jpg.txt)
- [FaceSwap/ted_cruz.jpg.txt](FaceSwap/ted_cruz.jpg.txt)
- [FacialAttractiveness/README.md](FacialAttractiveness/README.md)
- [HeadPose/CMakeLists.txt](HeadPose/CMakeLists.txt)
- [HeadPose/README.md](HeadPose/README.md)
- [HeadPose/headPose.cpp](HeadPose/headPose.cpp)
- [HeadPose/headPose.jpg](HeadPose/headPose.jpg)
- [HeadPose/headPose.py](HeadPose/headPose.py)
- [Homography/README.md](Homography/README.md)
- [ImageAlignment/README.md](ImageAlignment/README.md)

</details>



The LearnOpenCV repository provides a comprehensive suite of tools for facial geometry manipulation, focusing on **Face Averaging**, **Face Morphing**, and **Face Swapping**. These techniques rely on Delaunay triangulation and piece-wise affine warping to transform facial features between different geometries while maintaining structural integrity.

## Core Concepts: Delaunay & Voronoi

At the heart of these facial transformations is the `cv::Subdiv2D` class, which manages planar subdivisions.

### Delaunay Triangulation
Delaunay triangulation for a set of points is a triangulation such that no point is inside the circumcircle of any triangle. In the context of face analysis, facial landmarks (typically 68 points) are used as vertices to create a mesh that represents the face's topology `[Delaunay/delaunay.py:72-99]()`.

### Voronoi Diagrams
The Voronoi diagram is the dual of the Delaunay triangulation. Each Voronoi cell contains all points closer to its corresponding site than to any other site `[Delaunay/README.md:5-6]()`.

### Data Flow: Triangulation and Rendering
The following diagram illustrates the process of taking an image and landmark set to generate geometric subdivisions.

**System Data Flow: Image to Geometric Subdivision**
```mermaid
graph TD
    subgraph "Input Space"
        IMG["Image (e.g., obama.jpg)"]
        PTS["Points (e.g., obama.txt)"]
    end

    subgraph "Code Entity Space"
        LDR["load_points()"]
        SUB["cv::Subdiv2D"]
        TRI["calculate_delaunay_triangles()"]
        VOR["subdiv.getVoronoiFacetList()"]
    end

    subgraph "Output Space"
        DPNG["delaunay.png"]
        VPNG["voronoi.png"]
    end

    PTS --> LDR
    LDR --> SUB
    SUB --> TRI
    SUB --> VOR
    TRI --> DPNG
    VOR --> VPNG
    IMG --> DPNG
```
**Sources:** `[Delaunay/delaunay.py:84-158]()`, `[Delaunay/delaunay.cpp:129-168]()`

---

## Face Averaging

Face averaging involves creating a "mean" face from a dataset of multiple portraits. The implementation follows these steps:

1.  **Normalization**: Portraits are aligned using eye-corner landmarks (indices 36 and 45) to a standard coordinate system using a similarity transform `[FaceAverage/faceAverage.py:153-178]()`.
2.  **Mean Geometry**: The 68 landmark points are averaged across all input faces to create `average_points` `[FaceAverage/faceAverage.py:169-176]()`.
3.  **Triangulation**: A Delaunay triangulation is calculated on these mean landmarks `[FaceAverage/faceAverage.py:180]()`.
4.  **Warping**: Each individual face is warped triangle-by-triangle to match the mean geometry using `warp_triangle` `[FaceAverage/faceAverage.py:182-193]()`.
5.  **Blending**: The warped images are averaged to produce the final output `[FaceAverage/faceAverage.py:194]()`.

### Key Functions
| Function | Description |
| :--- | :--- |
| `similarity_transform` | Estimates an affine transform using eye points via `cv::estimateAffinePartial2D` `[FaceAverage/faceAverage.cpp:104-127]()`. |
| `calculateDelaunayTriangles` | Generates a mesh from landmarks within a bounding `cv::Rect` `[FaceAverage/faceAverage.cpp:129-168]()`. |
| `warpTriangle` | Performs piece-wise affine warping using `cv::getAffineTransform` and `cv::warpAffine` `[FaceAverage/faceAverage.py:109-142]()`. |

**Sources:** `[FaceAverage/faceAverage.py:38-64]()`, `[FaceAverage/faceAverage.cpp:176-215]()`, `[FaceAverage/README.md:13-16]()`

---

## Face Swapping

Face swapping involves replacing the face in a destination image with a face from a source image. The pipeline ensures the new face fits the destination's geometry and blends seamlessly.

### Implementation Pipeline
1.  **Landmark Detection**: 68 points are loaded for both source (`ted_cruz.jpg`) and destination (`donald_trump.jpg`) `[FaceSwap/faceSwap.py:160-162]()`.
2.  **Convex Hull**: The algorithm finds the convex hull of the destination landmarks to define the swap boundary `[FaceSwap/faceSwap.py:168]()`.
3.  **Triangulation**: Delaunay triangles are calculated based on the convex hull points `[FaceSwap/faceSwap.py:180]()`.
4.  **Warping**: Each triangle from the source face is warped to the destination triangle using `applyAffineTransform` `[FaceSwap/faceSwap.py:186-195]()`.
5.  **Seamless Cloning**: The warped source face is blended into the destination image using `cv::seamlessClone` to handle lighting and skin tone differences `[FaceSwap/faceSwap.py:209-211]()`.

**Face Swap Entity Association**
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        SWAP["Face Swap"]
        WARP["Affine Warping"]
        BLEND["Seamless Blending"]
    end

    subgraph "Code Entities (faceSwap.py)"
        FS_MAIN["__main__"]
        WT["warpTriangle()"]
        AAT["applyAffineTransform()"]
        SC["cv2.seamlessClone"]
    end

    SWAP -- "implemented by" --> FS_MAIN
    WARP -- "calculated in" --> AAT
    AAT -- "used by" --> WT
    BLEND -- "calls" --> SC
```
**Sources:** `[FaceSwap/faceSwap.py:40-48]()`, `[FaceSwap/faceSwap.py:106-141]()`, `[FaceSwap/faceSwap.py:209-211]()`

---

## Technical Requirements & Compatibility

The implementations are provided in both Python and C++ with high parity.

*   **OpenCV Version**: Supports OpenCV 4.x and 5.x. Note that in OpenCV 5, `cv::Subdiv2D` moved from `imgproc` to the `geometry` module `[Delaunay/README.md:50-52]()`.
*   **Dependencies**: Requires `numpy` for Python implementations `[FaceAverage/requirements.txt]()`.
*   **Data Format**: Landmarks are stored in `.txt` files with one `x y` pair per line, corresponding to the standard 68-point facial landmark format `[Delaunay/README.md:159-160]()`.

### Project Structure
*   **FaceAverage/**: Contains `faceAverage.cpp` and `faceAverage.py` for generating mean faces `[FaceAverage/README.md:49-57]()`.
*   **FaceSwap/**: Contains `faceSwap.cpp` and `faceSwap.py` for face replacement `[FaceSwap/README.md]()`.
*   **Delaunay/**: Core geometry utilities for triangulation and Voronoi rendering `[Delaunay/README.md:188-202]()`.

**Sources:** `[Delaunay/README.md:38-46]()`, `[FaceAverage/README.md:19-22]()`

---

# Page: Head Pose Estimation

# Head Pose Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [FaceAverage/CMakeLists.txt](FaceAverage/CMakeLists.txt)
- [FaceAverage/README.md](FaceAverage/README.md)
- [FaceAverage/faceAverage.cpp](FaceAverage/faceAverage.cpp)
- [FaceAverage/faceAverage.py](FaceAverage/faceAverage.py)
- [FaceAverage/readme-images/average-face-opencv-2026.jpg](FaceAverage/readme-images/average-face-opencv-2026.jpg)
- [FaceAverage/requirements.txt](FaceAverage/requirements.txt)
- [FaceAverage/test_face_average.py](FaceAverage/test_face_average.py)
- [HeadPose/CMakeLists.txt](HeadPose/CMakeLists.txt)
- [HeadPose/README.md](HeadPose/README.md)
- [HeadPose/headPose.cpp](HeadPose/headPose.cpp)
- [HeadPose/headPose.jpg](HeadPose/headPose.jpg)
- [HeadPose/headPose.py](HeadPose/headPose.py)
- [ImageAlignment/README.md](ImageAlignment/README.md)

</details>



Head pose estimation is the process of predicting the orientation of a human head in 3D space relative to a camera. This implementation utilizes the Perspective-n-Point (PnP) algorithm to map 2D facial landmarks to a generic 3D head model, resulting in a rotation vector and translation vector that describe the head's pose [HeadPose/headPose.py:2-3](), [HeadPose/headPose.cpp:80-82]().

## System Overview

The system architecture bridges 2D image coordinates (facial landmarks) and 3D world coordinates (head model) using a calibrated camera model.

### 2D to 3D Mapping Logic
The core of the estimation relies on two sets of points:
1.  **`MODEL_POINTS`**: A set of 3D coordinates representing fixed features on a generic human head (nose tip, chin, eye corners, mouth corners) [HeadPose/headPose.py:29-39](), [HeadPose/headPose.cpp:63-67]().
2.  **`IMAGE_POINTS`**: The corresponding 2D coordinates of these features extracted from the input image [HeadPose/headPose.py:17-27](), [HeadPose/headPose.cpp:59-62]().

### Technical Workflow
The following diagram illustrates the data flow from the input image to the final pose visualization.

**Head Pose Estimation Pipeline**
```mermaid
graph TD
    subgraph "Input Space"
        A["Input Image"] --> B["IMAGE_POINTS (2D)"]
    end

    subgraph "Geometric Space"
        C["MODEL_POINTS (3D)"] --> D["cv::solvePnP"]
        B --> D
        E["Camera Matrix (K)"] --> D
        F["Distortion Coeffs"] --> D
    end

    subgraph "Output Space"
        D --> G["Rotation Vector (rvec)"]
        D --> H["Translation Vector (tvec)"]
        G --> I["Rodrigues Transform"]
        I --> J["Euler Angles (Degrees)"]
        G --> K["cv::projectPoints"]
        H --> K
        K --> L["3D Axis Visualization"]
    end
```
**Sources:** [HeadPose/headPose.py:68-90](), [HeadPose/headPose.cpp:80-108]()

## Implementation Details

### Perspective-n-Point (PnP) Algorithm
The system uses `cv::solvePnP` with the `cv::SOLVEPNP_ITERATIVE` flag to find the pose that minimizes the reprojection error [HeadPose/headPose.py:74-80](), [HeadPose/headPose.cpp:80-82](). The reprojection error is calculated as the Root Mean Square Error (RMSE) between the original `IMAGE_POINTS` and the `MODEL_POINTS` projected back onto the 2D plane using the estimated pose [HeadPose/headPose.py:84-88](), [HeadPose/headPose.cpp:87-95]().

### Camera Modeling
In the absence of specific camera calibration data, the system approximates the camera matrix using the image dimensions. The focal length is typically set equal to the image width, and the optical center is assumed to be at the image center [HeadPose/headPose.py:42-49](), [HeadPose/headPose.cpp:69-76]().

| Parameter | Code Entity | Calculation / Value |
| :--- | :--- | :--- |
| **Focal Length** | `focal` | `image.cols` (default) |
| **Optical Center** | `center` | `(width/2, height/2)` |
| **Distortion** | `distortion` | `zeros(4, 1)` (assumed ideal lens) |

**Sources:** [HeadPose/headPose.py:42-49](), [HeadPose/headPose.cpp:69-77]()

### Euler Angle Conversion
While `solvePnP` returns a Rodrigues rotation vector, human-readable orientation is often expressed in Euler angles (Pitch, Yaw, Roll). The function `rotation_vector_to_euler_degrees` performs this conversion by first transforming the rotation vector into a 3x3 matrix via `cv::Rodrigues` and then extracting the XYZ angles [HeadPose/headPose.py:52-65]().

## Entity Mapping

The following diagram maps the mathematical concepts of pose estimation to specific entities within the `HeadPose` implementation.

**Natural Language to Code Entity Map**
```mermaid
graph LR
    subgraph "Mathematical Concept"
        direction "Intrinsic Matrix"
        projection "Projection"
        rotation "Rotation"
    end

    subgraph "Python Entities (headPose.py)"
        direction --> camera_matrix_for["camera_matrix_for()"]
        projection --> estimate_pose["estimate_pose()"]
        rotation --> rotation_vector_to_euler_degrees["rotation_vector_to_euler_degrees()"]
    end

    subgraph "C++ Entities (headPose.cpp)"
        direction --> cam_mat_init["cv::Mat camera_matrix"]
        projection --> solvePnP_call["cv::solvePnP()"]
        rotation --> draw_pose_cpp["cv::line() (nose axis)"]
    end
```
**Sources:** [HeadPose/headPose.py:42-90](), [HeadPose/headPose.cpp:51-108]()

## Related Techniques: Face Averaging
While head pose estimation focuses on a single instance, the repository also includes `FaceAverage`, which utilizes 68-point landmarks and Delaunay triangulation to blend multiple faces into a single average representation [FaceAverage/faceAverage.py:144-194]().

### Delaunay Triangulation in Face Analysis
In `faceAverage.py`, the `calculate_delaunay_triangles` function is used to create a mesh over the face landmarks, allowing for piece-wise affine warping [FaceAverage/faceAverage.py:72-99](). This is critical for aligning faces with different poses before averaging.

**Sources:** [FaceAverage/faceAverage.py:72-99](), [FaceAverage/faceAverage.cpp:129-168]()

## Execution and Requirements
The implementation is provided in both Python and C++ with parity in logic.

### Dependencies
- **Python**: NumPy, OpenCV 4.10+ or 5.x [HeadPose/README.md:19]().
- **C++**: CMake 3.16+, C++17 compiler, OpenCV 4.x or 5.x [HeadPose/README.md:20]().

### Running the Estimation
- **Python**: `python headPose.py --input headPose.jpg` [HeadPose/README.md:26]().
- **C++**: `./build/head_pose --input headPose.jpg` [HeadPose/README.md:36]().

**Sources:** [HeadPose/README.md:17-40](), [HeadPose/CMakeLists.txt:1-17]()

---

# Page: 3D Vision & Reconstruction

# 3D Vision & Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Depth-Perception-Using-Stereo-Camera/README.md](Depth-Perception-Using-Stereo-Camera/README.md)
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt](Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp](Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp)
- [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py](Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py)
- [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py](Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py)
- [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py](Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py)
- [Depth-Perception-Using-Stereo-Camera/python/requirements.txt](Depth-Perception-Using-Stereo-Camera/python/requirements.txt)
- [Monocular SLAM for Robotics implementation in python/.gitignore](Monocular SLAM for Robotics implementation in python/.gitignore)
- [Monocular SLAM for Robotics implementation in python/README.md](Monocular SLAM for Robotics implementation in python/README.md)
- [Monocular SLAM for Robotics implementation in python/display.py](Monocular SLAM for Robotics implementation in python/display.py)
- [Monocular SLAM for Robotics implementation in python/extractor.py](Monocular SLAM for Robotics implementation in python/extractor.py)
- [Monocular SLAM for Robotics implementation in python/main.py](Monocular SLAM for Robotics implementation in python/main.py)
- [Monocular SLAM for Robotics implementation in python/pointmap.py](Monocular SLAM for Robotics implementation in python/pointmap.py)
- [Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg](Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg)
- [Monocular SLAM for Robotics implementation in python/utils.py](Monocular SLAM for Robotics implementation in python/utils.py)
- [UnderstandingLensDistortion/CMakeLists.txt](UnderstandingLensDistortion/CMakeLists.txt)
- [UnderstandingLensDistortion/README.md](UnderstandingLensDistortion/README.md)
- [UnderstandingLensDistortion/Undistort.cpp](UnderstandingLensDistortion/Undistort.cpp)
- [UnderstandingLensDistortion/Undistort.py](UnderstandingLensDistortion/Undistort.py)

</details>



This section provides a high-level overview of 3D computer vision and reconstruction techniques implemented within the LearnOpenCV repository. It covers methods for perceiving depth, building 3D maps, and rendering realistic 3D scenes. Each sub-topic is introduced briefly, with links to dedicated child pages for in-depth technical details and code examples.

## 3D Gaussian Splatting

3D Gaussian Splatting is a novel technique for real-time radiance field rendering, offering high-quality 3D scene representation and fast rendering speeds. This approach utilizes 3D Gaussians as primitives to model scenes, which can then be efficiently rasterized. The repository explores CUDA-accelerated implementations, including the `gsplat` library, and extends the concept to 2D Gaussian Splatting and object insertion.

For details, see [3D Gaussian Splatting](#10.1).

## Stereo Vision & Depth Estimation

Stereo vision is a fundamental technique for inferring depth information from multiple camera views, typically a stereo pair. This section covers the process of rectifying stereo images, estimating disparity maps, and converting disparity into real-world depth measurements. Implementations include traditional methods like OpenCV's `StereoBM` [Depth-Perception-Using-Stereo-Camera/README.md:7-8]() and deep learning approaches such as PSMNet and STTR. The repository also demonstrates applications in Advanced Driver-Assistance Systems (ADAS) and techniques for correcting lens distortion, which is crucial for accurate stereo measurements.

The C++ implementation for stereo depth estimation uses `CMakeLists.txt` to define executables like `disparity_params_gui`, `disparity2depth_calib`, `obstacle_avoidance`, and `stereo_depth_cli` [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40](). These tools facilitate parameter tuning, depth model calibration, and obstacle detection.

### Stereo Depth Estimation Workflow
```mermaid
graph TD
    A["Input: Left & Right Camera Feeds"] --> B("Rectify Stereo Pair (cv::remap)")
    B --> C("Compute Disparity Map (cv::StereoBM)")
    C --> D("Calibrate Disparity-to-Depth Model")
    D --> E("Estimate Depth & Visualize Obstacles")
    E --> F["Output: Depth Map, Obstacle Visualization"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style F fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#f9f,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [Depth-Perception-Using-Stereo-Camera/README.md:7-8]()
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40]()

### C++ Stereo Depth Components
```mermaid
graph TD
    subgraph "C++ Stereo Depth Module"
        stereo_depth_lib["stereo_depth.cpp (Library)"]
        disparity_params_gui_exe["disparity_params_gui.cpp (Executable)"]
        disparity2depth_calib_exe["disparity2depth_calib.cpp (Executable)"]
        obstacle_avoidance_exe["obstacle_avoidance.cpp (Executable)"]
        stereo_depth_cli_exe["stereo_depth_cli.cpp (Executable)"]
    end

    stereo_depth_lib -- "Links to" --> disparity_params_gui_exe
    stereo_depth_lib -- "Links to" --> disparity2depth_calib_exe
    stereo_depth_lib -- "Links to" --> obstacle_avoidance_exe
    stereo_depth_lib -- "Links to" --> stereo_depth_cli_exe

    disparity2depth_calib_exe -- "Uses" --> loadConfig("learnopencv::stereo::loadConfig")
    disparity2depth_calib_exe -- "Uses" --> loadRectificationMaps("learnopencv::stereo::loadRectificationMaps")
    disparity2depth_calib_exe -- "Uses" --> createMatcher("learnopencv::stereo::createMatcher")
    disparity2depth_calib_exe -- "Uses" --> rectifyPair("learnopencv::stereo::rectifyPair")
    disparity2depth_calib_exe -- "Uses" --> computeDisparity("learnopencv::stereo::computeDisparity")
    disparity2depth_calib_exe -- "Uses" --> disparityVisualization("learnopencv::stereo::disparityVisualization")
    disparity2depth_calib_exe -- "Uses" --> fitDepthModel("learnopencv::stereo::fitDepthModel")

    disparity2depth_calib_exe -- "Interacts with" --> OpenCV_VideoCapture["cv::VideoCapture"]
    disparity2depth_calib_exe -- "Interacts with" --> OpenCV_GUI["cv::namedWindow, cv::setMouseCallback, cv::imshow, cv::waitKey"]

    classDef exeStyle fill:#f9f,stroke:#333,stroke-width:2px;
    class disparity_params_gui_exe,disparity2depth_calib_exe,obstacle_avoidance_exe,stereo_depth_cli_exe exeStyle
    classDef libStyle fill:#ace,stroke:#333,stroke-width:2px;
    class stereo_depth_lib libStyle
```
The `disparity2depth_calib.cpp` executable [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:120]() demonstrates the calibration process. It uses `learnopencv::stereo::loadConfig` to load stereo parameters, `learnopencv::stereo::loadRectificationMaps` for rectification maps, and `learnopencv::stereo::createMatcher` to set up the disparity computation [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:123-127](). The `onMouse` callback function [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:94-116]() allows users to interactively sample disparity values for depth calibration.

For details, see [Stereo Vision & Depth Estimation](#10.2).

Sources:
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:36-40]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:94-116]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:120]()
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:123-127]()

## Monocular SLAM & Robotics

Simultaneous Localization and Mapping (SLAM) is a crucial capability for autonomous systems, allowing them to build a map of an unknown environment while simultaneously tracking their own location within it. This section focuses on monocular SLAM, which uses a single camera as its primary sensor. The implementation leverages feature extraction (e.g., ORB descriptors), two-view pose recovery, and sparse triangulation to construct a 3D point cloud map and estimate camera trajectory. The `pointmap.py` module [Monocular SLAM for Robotics implementation in python/pointmap.py:1-2]() handles map storage and visualization, including rendering top-down trajectories and saving PLY point clouds [Monocular SLAM for Robotics implementation in python/pointmap.py:43-121](). The `main.py` script orchestrates the SLAM pipeline, processing video frames, extracting features using `extractor.py` [Monocular SLAM for Robotics implementation in python/extractor.py:1-2](), and updating the map and camera pose [Monocular SLAM for Robotics implementation in python/main.py:161-185]().

The repository also includes examples of autonomous vehicle path following using PID control and integration with ROS2, demonstrating practical applications of SLAM in robotics.

### Monocular SLAM Pipeline
```mermaid
graph TD
    A["Video Input (main.py)"] --> B{Frame Processing Loop}
    B --> C["Extract Features (extractor.py)"]
    C --> D{Match Features Between Frames}
    D --> E["Estimate Relative Pose (extractor.py)"]
    E --> F["Update Global Pose (main.py)"]
    F --> G["Triangulate 3D Points (main.py)"]
    G --> H["Add Points to Map (pointmap.py)"]
    H --> I["Render Trajectory & Point Cloud (pointmap.py)"]
    I --> J["Output: Trajectory Image, Feature Tracks Image, PLY Point Cloud"]

    style A fill:#ace,stroke:#333,stroke-width:2px
    style J fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
```
Sources:
- [Monocular SLAM for Robotics implementation in python/main.py:161-185]()
- [Monocular SLAM for Robotics implementation in python/pointmap.py:1-2]()
- [Monocular SLAM for Robotics implementation in python/pointmap.py:43-121]()
- [Monocular SLAM for Robotics implementation in python/extractor.py:1-2]()

For details, see [Monocular SLAM & Robotics](#10.3).

---

# Page: 3D Gaussian Splatting

# 3D Gaussian Splatting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb](Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb)
- [Building MobileViT from Scratch in Keras 3/README.md](Building MobileViT from Scratch in Keras 3/README.md)
- [README.md](README.md)
- [tracking/CMakeLists.txt](tracking/CMakeLists.txt)
- [tracking/README.md](tracking/README.md)
- [tracking/download_models.py](tracking/download_models.py)
- [tracking/models/.gitignore](tracking/models/.gitignore)
- [tracking/models/README.md](tracking/models/README.md)
- [tracking/render_tracker_comparison.py](tracking/render_tracker_comparison.py)
- [tracking/tests/test_download_models.py](tracking/tests/test_download_models.py)
- [tracking/tests/test_render_tracker_comparison.py](tracking/tests/test_render_tracker_comparison.py)
- [tracking/tests/test_tracker.py](tracking/tests/test_tracker.py)
- [tracking/tracker.cpp](tracking/tracker.cpp)
- [tracking/tracker.py](tracking/tracker.py)

</details>



This page details the implementation of 3D Gaussian Splatting within the LearnOpenCV repository. The primary focus is on CUDA-accelerated rasterization of 3D Gaussians for real-time radiance field rendering, including the `gsplat` library, 2D Gaussian Splatting, and object insertion techniques.

## Purpose and Scope

The purpose of this page is to provide a comprehensive technical overview of 3D Gaussian Splatting as implemented or discussed within the LearnOpenCV project. This includes explaining the core concepts, detailing the software components involved, and outlining how these techniques contribute to real-time radiance field rendering and object insertion. While the provided code snippets primarily relate to object tracking, the context of 3D Gaussian Splatting implies a focus on rendering and scene manipulation.

## Core Concepts of 3D Gaussian Splatting

3D Gaussian Splatting is a novel technique for representing and rendering 3D scenes. Unlike traditional mesh-based or voxel-based representations, it uses a collection of 3D Gaussians, each defined by its position, covariance matrix, and color (or spherical harmonics coefficients for more complex lighting). These Gaussians are then projected onto the 2D image plane and rendered using a differentiable rasterizer. This approach allows for high-quality, real-time rendering of complex scenes, often outperforming traditional methods in terms of speed and visual fidelity.

The core idea is to represent a scene as a set of anisotropic 3D Gaussians. Each Gaussian is characterized by:
*   **Position (mean)**: A 3D point $(x, y, z)$ representing the center of the Gaussian.
*   **Covariance Matrix**: A $3 \times 3$ matrix defining the shape and orientation of the Gaussian in 3D space. This can be decomposed into a scaling matrix and a rotation matrix.
*   **Color (opacity and spherical harmonics)**: The color and transparency properties of the Gaussian. For more advanced lighting, spherical harmonics coefficients are used to capture view-dependent effects.

During rendering, these 3D Gaussians are projected onto the 2D image plane, resulting in 2D Gaussians. A differentiable rasterizer then blends these 2D Gaussians to produce the final image. The differentiability of the rendering process is crucial for optimizing the Gaussian parameters using gradient-based methods, typically from multi-view images.

## CUDA-Accelerated Rasterization

The real-time performance of 3D Gaussian Splatting heavily relies on efficient rasterization. This is typically achieved using CUDA-accelerated implementations. The rasterizer sorts the Gaussians by depth and then blends them in a front-to-back or back-to-front order. This process is highly parallelizable, making GPUs (especially NVIDIA GPUs with CUDA) ideal for this task.

The `gsplat` library is a prominent example of a CUDA-accelerated rasterizer for 3D Gaussian Splatting. It provides the necessary primitives for projecting 3D Gaussians to 2D, sorting them, and blending them efficiently on the GPU.

## 2D Gaussian Splatting

While 3D Gaussian Splatting operates in 3D space and projects to 2D for rendering, the concept of "2D Gaussian Splatting" can refer to techniques that directly operate on 2D images using Gaussian kernels for tasks like image reconstruction, denoising, or artistic effects. In the context of 3D Gaussian Splatting, the 2D Gaussians are the result of projecting the 3D Gaussians onto the camera plane. The rasterizer then processes these 2D Gaussians.

## Object Insertion Techniques

One of the powerful applications of 3D Gaussian Splatting is the ability to easily insert new objects into an existing radiance field. Since the scene is represented by a collection of discrete Gaussians, new objects can be represented by their own set of Gaussians and then simply added to the existing scene's Gaussian set. This allows for seamless integration of new elements, as the rendering process naturally blends the new Gaussians with the existing ones.

The process typically involves:
1.  **Representing the new object as 3D Gaussians**: This can be done by scanning the object, converting a mesh to Gaussians, or even generating Gaussians from a few images of the object.
2.  **Integrating into the scene**: The Gaussians of the new object are added to the scene's existing Gaussian set. Their positions and properties are then optimized (or simply placed) within the scene's coordinate system.
3.  **Rendering**: The combined set of Gaussians (scene + object) is then rendered using the CUDA-accelerated rasterizer.

## Codebase Relevance

While the provided file contents do not directly implement 3D Gaussian Splatting, the `tracking` directory and its associated files demonstrate the use of advanced computer vision techniques, including DNN-based models and CUDA acceleration, which are relevant to the underlying infrastructure and principles that would support a 3D Gaussian Splatting implementation.

For instance, the `tracker.py` and `tracker.cpp` files [tracking/tracker.py:1-13]() [tracking/tracker.cpp:1-24]() showcase how to integrate deep learning models (like DaSiamRPN, NanoTrack, VitTrack) with OpenCV's DNN module for real-time processing. These trackers often rely on efficient computation, similar to the demands of Gaussian Splatting. The `download_models.py` script [tracking/download_models.py:1-193]() highlights the management of external model files, which would be crucial for any pre-trained Gaussian Splatting models or related assets.

The `CMakeLists.txt` [tracking/CMakeLists.txt:1-91]() demonstrates how to configure a C++ project with OpenCV, including optional components like `tracking` and `dnn`, which are foundational for high-performance computer vision applications.

### System Architecture for Real-time Rendering (Conceptual)

The following diagram illustrates a conceptual system architecture for a real-time 3D Gaussian Splatting renderer, drawing parallels to the high-performance requirements seen in the `tracking` module.

```mermaid
graph TD
    subgraph "Offline Processing"
        A[Input Multi-view Images] --> B(Gaussian Reconstruction)
        B --> C{3D Gaussian Set}
    end

    subgraph "Real-time Rendering Pipeline"
        C --> D[Camera Pose]
        D --> E(3D to 2D Projection)
        E --> F(Depth Sorting)
        F --> G(CUDA Rasterizer)
        G --> H[Rendered Image]
    end

    subgraph "Object Insertion (Optional)"
        I[New Object Data] --> J(Object Gaussian Conversion)
        J --> K{Object Gaussian Set}
        K --> L(Merge Gaussians)
        C -- "Existing Scene" --> L
        L --> C
    end

    subgraph "Codebase Analogies"
        M["`tracker.py` / `tracker.cpp`"] -- "Real-time Processing" --> G
        N["`download_models.py`"] -- "Model Management" --> B
        O["`CMakeLists.txt`"] -- "Build Configuration" --> G
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#f9f,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#bbf,stroke:#333,stroke-width:2px
    style G fill:#bbf,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#f9f,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
    style K fill:#f9f,stroke:#333,stroke-width:2px
    style L fill:#bbf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
    style N fill:#ccf,stroke:#333,stroke-width:2px
    style O fill:#ccf,stroke:#333,stroke-width:2px
```
**Diagram: Conceptual 3D Gaussian Splatting Pipeline with Codebase Analogies**
Sources: [tracking/tracker.py:1-13](), [tracking/tracker.cpp:1-24](), [tracking/download_models.py:1-193](), [tracking/CMakeLists.txt:1-91]()

This diagram illustrates the flow from input images to a rendered scene using 3D Gaussian Splatting. The "Codebase Analogies" section connects the high-level concepts to the types of functionalities found in the provided `tracking` module, emphasizing the shared need for efficient processing and model management.

## Key Components and Data Flow

A typical 3D Gaussian Splatting implementation involves several stages:

1.  **Gaussian Representation**: The scene is stored as a collection of 3D Gaussians. Each Gaussian is a data structure containing its 3D position, 3D covariance matrix (often stored as a scale vector and a quaternion for rotation), opacity, and color (e.g., RGB or spherical harmonics coefficients).

2.  **Projection**: For each frame, the 3D Gaussians are projected onto the 2D image plane based on the current camera pose. This involves transforming the 3D mean and covariance into a 2D mean and covariance.

3.  **Frustum Culling**: Gaussians outside the camera's view frustum are discarded to reduce computational load.

4.  **Depth Sorting**: The projected 2D Gaussians are sorted by their depth relative to the camera. This is crucial for correct blending. This step is often implemented using a parallel sorting algorithm on the GPU.

5.  **Rasterization**: The sorted 2D Gaussians are then rendered onto the image plane. This involves:
    *   **Tile-based processing**: The screen is divided into tiles, and Gaussians are assigned to tiles they overlap.
    *   **Per-pixel blending**: Within each tile, Gaussians are blended using an alpha-compositing equation (front-to-back or back-to-front). The opacity of each Gaussian determines its contribution to the final pixel color.

6.  **Optimization (Offline)**: The parameters of the Gaussians (position, scale, rotation, opacity, color) are typically optimized using a differentiable renderer and gradient descent, minimizing the difference between rendered images and ground-truth multi-view images. This is an iterative process that refines the scene representation.

### Data Flow Diagram

```mermaid
graph LR
    subgraph "Gaussian Data Structure"
        G[("Gaussian Parameters")]
        G -- "Position (x,y,z)" --> P1[Float3]
        G -- "Scale (sx,sy,sz)" --> P2[Float3]
        G -- "Rotation (qx,qy,qz,qw)" --> P3[Float4]
        G -- "Opacity (alpha)" --> P4[Float1]
        G -- "Color (R,G,B or SH Coeffs)" --> P5[Float3/FloatN]
    end

    subgraph "Rendering Pipeline"
        A[Camera Pose] --> B(Project 3D Gaussians to 2D)
        G --> B
        B --> C(Frustum Culling)
        C --> D(Depth Sort 2D Gaussians)
        D --> E(CUDA Rasterizer)
        E --> F[Rendered Image Buffer]
    end

    subgraph "Optimization Loop (Offline)"
        F --> H(Loss Calculation)
        H --> I(Backpropagation)
        I --> J(Update Gaussian Parameters)
        J --> G
    end

    style G fill:#f9f,stroke:#333,stroke-width:2px
    style P1 fill:#bbf,stroke:#333,stroke-width:2px
    style P2 fill:#bbf,stroke:#333,stroke-width:2px
    style P3 fill:#bbf,stroke:#333,stroke-width:2px
    style P4 fill:#bbf,stroke:#333,stroke-width:2px
    style P5 fill:#bbf,stroke:#333,stroke-width:2px
    style A fill:#bbf,stroke:#333,stroke-width:2px
    style B fill:#bbf,stroke:#333,stroke-width:2px
    style C fill:#bbf,stroke:#333,stroke-width:2px
    style D fill:#bbf,stroke:#333,stroke-width:2px
    style E fill:#bbf,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#bbf,stroke:#333,stroke-width:2px
    style I fill:#bbf,stroke:#333,stroke-width:2px
    style J fill:#bbf,stroke:#333,stroke-width:2px
```
**Diagram: 3D Gaussian Splatting Data Flow**
Sources: N/A (Conceptual Diagram)

## Related Code Entities

While direct 3D Gaussian Splatting code is not present in the provided snippets, the `tracking` module offers insights into how similar high-performance, DNN-backed operations are structured.

### Python Implementation Considerations

The `tracker.py` script [tracking/tracker.py:1-13]() demonstrates Python's role in orchestrating computer vision tasks. For 3D Gaussian Splatting, Python would typically be used for:
*   **High-level control**: Managing the rendering pipeline, loading Gaussian data, setting camera parameters.
*   **Integration with deep learning frameworks**: If the Gaussian parameters are optimized using PyTorch or TensorFlow, Python would handle the training loop.
*   **`gsplat` library interaction**: The `gsplat` library, being Python-friendly, would be called from Python to perform the CUDA-accelerated rasterization.

Key functions in `tracker.py` that illustrate relevant patterns:
*   `create_tracker(name: str, models_dir: Path) -> Any`: This function [tracking/tracker.py:130-163]() dynamically creates tracker objects, handling different types (classic vs. model-backed) and their specific parameter requirements. A similar pattern would be used to initialize a Gaussian Splatting renderer, potentially loading different Gaussian sets or configurations.
*   `_create_model_tracker(name: str, models_dir: Path) -> Any`: This helper function [tracking/tracker.py:74-128]() validates model files and configures the DNN backend. For Gaussian Splatting, this would be analogous to loading pre-trained Gaussian parameters or configuring the CUDA device.

### C++ Implementation Considerations

The `tracker.cpp` file [tracking/tracker.cpp:1-24]() provides a C++ perspective, which is often preferred for performance-critical components. For 3D Gaussian Splatting, the CUDA rasterizer itself would likely be implemented in C++/CUDA, with Python bindings for high-level access.

Relevant patterns from `tracker.cpp`:
*   `createTracker(const std::string& requestedName, const fs::path& modelsDir) -> cv::Ptr<cv::Tracker>`: This function [tracking/tracker.cpp:80-142]() demonstrates how to instantiate different tracker types, including those that load external ONNX models. This highlights the C++ interface for managing external assets and configuring specialized processing units (like the DNN backend for CPU).
*   `requireModels(...)`: This helper function [tracking/tracker.cpp:49-77]() ensures that all necessary model files are present before attempting to load them, preventing runtime errors. This is a critical practice for any system relying on external data, including Gaussian parameters.

### Model Management

The `download_models.py` script [tracking/download_models.py:1-193]() is essential for managing external model files. In a 3D Gaussian Splatting context, this script would be adapted to download pre-trained Gaussian sets or related assets (e.g., spherical harmonics lookup tables). The script's robust verification (SHA-256 checksums and file sizes) [tracking/download_models.py:77-84]() ensures data integrity, which is vital for reproducible results.

The `MODEL_GROUPS` dictionary [tracking/download_models.py:21-74]() defines the URLs and expected hashes for various models. A similar structure would be used to manage different 3D Gaussian scene representations.

### Build System Integration

The `CMakeLists.txt` file [tracking/CMakeLists.txt:1-91]() shows how to configure a C++ project to use OpenCV and its modules. For a 3D Gaussian Splatting project, CMake would be used to:
*   Link against CUDA libraries.
*   Compile CUDA kernels (`.cu` files).
*   Integrate with Python bindings (e.g., Pybind11) if a hybrid Python/C++ approach is taken.
*   Manage dependencies on libraries like `gsplat`.

The `find_package(OpenCV REQUIRED ...)` command [tracking/CMakeLists.txt:8-11]() is a good example of how external dependencies are handled.

Sources: [tracking/tracker.py:1-13](), [tracking/tracker.py:74-128](), [tracking/tracker.py:130-163](), [tracking/tracker.cpp:1-24](), [tracking/tracker.cpp:49-77](), [tracking/tracker.cpp:80-142](), [tracking/download_models.py:1-193](), [tracking/download_models.py:21-74](), [tracking/download_models.py:77-84](), [tracking/CMakeLists.txt:1-91](), [tracking/CMakeLists.txt:8-11]()

---

# Page: Stereo Vision & Depth Estimation

# Stereo Vision & Depth Estimation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Depth-Perception-Using-Stereo-Camera/README.md](Depth-Perception-Using-Stereo-Camera/README.md)
- [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt](Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp](Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp)
- [Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp](Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp)
- [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py](Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py)
- [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py](Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py)
- [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py](Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py)
- [Depth-Perception-Using-Stereo-Camera/python/requirements.txt](Depth-Perception-Using-Stereo-Camera/python/requirements.txt)
- [Disparity-Estimation-Using-Deep-Learning/000274_left.png](Disparity-Estimation-Using-Deep-Learning/000274_left.png)
- [Disparity-Estimation-Using-Deep-Learning/000274_right.png](Disparity-Estimation-Using-Deep-Learning/000274_right.png)
- [Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb](Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb)
- [Disparity-Estimation-Using-Deep-Learning/README.md](Disparity-Estimation-Using-Deep-Learning/README.md)
- [Disparity-Estimation-Using-Deep-Learning/pretrained_model_KITTI2012.tar raw=true](Disparity-Estimation-Using-Deep-Learning/pretrained_model_KITTI2012.tar raw=true)
- [Disparity-Estimation-Using-Deep-Learning/requirements.txt](Disparity-Estimation-Using-Deep-Learning/requirements.txt)
- [UnderstandingLensDistortion/CMakeLists.txt](UnderstandingLensDistortion/CMakeLists.txt)
- [UnderstandingLensDistortion/README.md](UnderstandingLensDistortion/README.md)
- [UnderstandingLensDistortion/Undistort.cpp](UnderstandingLensDistortion/Undistort.cpp)
- [UnderstandingLensDistortion/Undistort.py](UnderstandingLensDistortion/Undistort.py)

</details>



This page details the implementation of stereo vision techniques for depth perception, including traditional methods using OpenCV's `StereoBM`, advanced disparity estimation with deep learning models like PSMNet, and applications such as ADAS (Advanced Driver-Assistance Systems) obstacle avoidance. It also covers essential camera calibration and lens distortion correction.

## Stereo Depth Perception with OpenCV

Depth perception using stereo cameras involves several key steps: rectifying stereo images, estimating disparity, and converting disparity to real-world depth. The `Depth-Perception-Using-Stereo-Camera` directory provides C++ and Python implementations for these tasks, leveraging OpenCV's `StereoBM` algorithm.

### Workflow Overview

The general workflow for stereo depth perception includes:
1.  **Rectification**: Correcting lens distortions and aligning the stereo image pair so that corresponding points lie on the same horizontal scanline. This simplifies the disparity search to a 1D problem.
2.  **Disparity Estimation**: Calculating the horizontal difference in position of corresponding points between the rectified left and right images. This difference, known as disparity, is inversely proportional to depth.
3.  **Depth Calculation**: Converting the estimated disparity map into a depth map using camera intrinsic and extrinsic parameters.
4.  **Obstacle Avoidance (ADAS)**: Utilizing the depth map to identify and highlight obstacles within a specified range.

### Core Components and Data Flow

The `stereo_depth` library (implemented in `Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp` and `Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py`) encapsulates the core functionalities.

#### Configuration and Maps

The system relies on configuration files for `StereoBM` parameters and rectification maps.
*   `StereoBMConfig`: This structure/class holds parameters for the `StereoBM` algorithm, such as `numDisparities`, `blockSize`, `preFilterType`, etc. [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.hpp:30-46]()
*   `RectificationMaps`: Stores the `cv::Mat` objects (`leftX`, `leftY`, `rightX`, `rightY`) used by `cv::remap` for image rectification. [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.hpp:48-53]()

These configurations and maps are loaded using `loadConfig()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:100-110]() and `loadRectificationMaps()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:112-122]().

#### Rectification

The `rectifyPair()` function takes raw left and right grayscale images and applies the loaded rectification maps to produce aligned images.
*   C++: `learnopencv::stereo::rectifyPair()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:140-147]()
*   Python: `stereo_depth.rectify_pair()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:72-74]()

#### Disparity Computation

The `computeDisparity()` function uses the rectified images and the `StereoBMConfig` to calculate the disparity map.
*   C++: `learnopencv::stereo::computeDisparity()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:150-157]()
*   Python: `stereo_depth.compute_disparity()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:75-77]()

#### Depth Conversion

The `disparityToDepth()` function converts the disparity map into a depth map. The conversion formula is `depth = scale / (disparity - minDisparity) + offset`.
*   C++: `learnopencv::stereo::disparityToDepth()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:160-167]()
*   Python: `stereo_depth.disparity_to_depth()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:78]()

#### Disparity Visualization

For debugging and visualization, `disparityVisualization()` converts the raw disparity map into a visually interpretable image.
*   C++: `learnopencv::stereo::disparityVisualization()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:170-177]()
*   Python: `stereo_depth.disparity_visualization()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:78]()

### Applications

#### Headless Image-Pair Workflow

For processing static image pairs, the `stereo_depth_cli` executable (C++) or `python/stereo_depth.py` script can be used. It takes paths to left and right images and outputs rectified images, disparity, and depth visualizations.
Sources: [Depth-Perception-Using-Stereo-Camera/README.md:30-39]()

#### Tuning StereoBM Parameters (GUI)

The `disparity_params_gui` tool (C++: `disparity_params_gui.cpp`, Python: `disparity_params_gui.py`) provides a graphical user interface to interactively tune the `StereoBM` parameters. This allows users to observe the effect of parameter changes on the disparity map in real-time.
*   The `createControls()` function [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp:85-104]() (C++) or `_create_trackbars()` [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py:32-49]() (Python) sets up OpenCV trackbars for each `StereoBMConfig` parameter.
*   The `configFromControls()` function [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp:106-133]() (C++) or `_config_from_trackbars()` [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py:52-69]() (Python) reads the current trackbar positions to update the `StereoBMConfig`.
Sources: [Depth-Perception-Using-Stereo-Camera/README.md:60-62](), [Depth-Perception-Using-Stereo-Camera/cpp/disparity_params_gui.cpp](), [Depth-Perception-Using-Stereo-Camera/python/disparity_params_gui.py]()

#### Depth Model Calibration

The `disparity2depth_calib` tool (C++: `disparity2depth_calib.cpp`, Python: `disparity2depth_calib.py`) helps calibrate the disparity-to-depth model. Users interactively click on points in the disparity map corresponding to known real-world depths. The tool then fits a linear model to determine the `depth_scale` and `depth_offset` parameters.
*   The `onMouse()` callback [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp:94-116]() (C++) or `on_mouse()` [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py:67-87]() (Python) records disparity values and target depths.
*   `fitDepthModel()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:180-190]() (C++) or `fit_depth_model()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:80]() (Python) performs the linear regression.
Sources: [Depth-Perception-Using-Stereo-Camera/README.md:65-67](), [Depth-Perception-Using-Stereo-Camera/cpp/disparity2depth_calib.cpp](), [Depth-Perception-Using-Stereo-Camera/python/disparity2depth_calib.py]()

#### Obstacle Avoidance (ADAS)

The `obstacle_avoidance` tool (C++: `obstacle_avoidance.cpp`, Python: `obstacle_avoidance.py`) demonstrates a basic ADAS application. It uses the depth map to detect and highlight obstacles within a specified safe distance.
*   `findLargestObstacle()` [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp:193-210]() (C++) or `find_largest_obstacle()` [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py:81]() (Python) identifies the largest contiguous region of pixels within the unsafe depth range.
Sources: [Depth-Perception-Using-Stereo-Camera/README.md:70-72](), [Depth-Perception-Using-Stereo-Camera/cpp/obstacle_avoidance.cpp](), [Depth-Perception-Using-Stereo-Camera/python/obstacle_avoidance.py]()

### Diagram: Stereo Depth Perception Data Flow

```mermaid
graph TD
    subgraph "Input"
        A[Left Camera Feed] --> B(Left Grayscale Image)
        C[Right Camera Feed] --> D(Right Grayscale Image)
    end

    subgraph "Rectification"
        B --> E{Rectify Pair}
        D --> E
        E -- "Rectification Maps" --> F(Left Rectified Image)
        E -- "Rectification Maps" --> G(Right Rectified Image)
    end

    subgraph "Disparity Estimation"
        F --> H{Compute Disparity}
        G --> H
        H -- "StereoBM Config" --> I(Disparity Map)
    end

    subgraph "Depth Calculation"
        I --> J{Disparity to Depth}
        J -- "Depth Model Params" --> K(Depth Map)
    end

    subgraph "Application: Obstacle Avoidance"
        K --> L{Find Largest Obstacle}
        L -- "Min/Max Depth, Min Area" --> M(Obstacle Bounding Box & Depth)
        M --> N[Annotated Left Rectified Image]
    end

    subgraph "Output"
        I --> O[Disparity Visualization]
        N --> P[Display/Save Output]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
    style K fill:#fff,stroke:#333,stroke-width:1px
    style M fill:#fff,stroke:#333,stroke-width:1px
    style N fill:#fff,stroke:#333,stroke-width:1px
    style O fill:#fff,stroke:#333,stroke-width:1px
    style P fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Depth-Perception-Using-Stereo-Camera/cpp/stereo_depth.cpp](), [Depth-Perception-Using-Stereo-Camera/python/stereo_depth.py]()

### CMake Build System

The C++ implementations use CMake for building. The `CMakeLists.txt` file [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt]() defines the project structure, dependencies, and executables.

*   `find_package(OpenCV REQUIRED)`: Locates the OpenCV library. [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:7]()
*   `add_library(stereo_depth STATIC stereo_depth.cpp)`: Creates a static library for core stereo depth functions. [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:24]()
*   `add_executable(...)`: Defines executables like `disparity_params_gui`, `disparity2depth_calib`, `obstacle_avoidance`, and `stereo_depth_cli`. [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:33-41]()
*   `target_link_libraries(...)`: Links executables to the `stereo_depth` library and OpenCV components. [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:27](), [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:42]()
*   `BUILD_TESTING`: Enables building and running tests if set to `ON`. [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt:45-49]()

Sources: [Depth-Perception-Using-Stereo-Camera/cpp/CMakeLists.txt]()

## Disparity Estimation Using Deep Learning

Beyond traditional methods, deep learning models can achieve high accuracy in disparity estimation. The `Disparity-Estimation-Using-Deep-Learning` directory provides an example using the PSMNet (Pyramid Stereo Matching Network) model.

### PSMNet Implementation

The provided Colab notebook `PSMNet_Test_Example.ipynb` demonstrates how to use a pre-trained PSMNet model for disparity estimation.
*   **Model**: The PSMNet model is a deep convolutional neural network designed for stereo matching. It leverages spatial pyramid pooling to aggregate context information at different scales.
*   **Pre-trained Weights**: The example uses pre-trained weights, typically stored in a `.tar` file (e.g., `pretrained_model_KITTI2012.tar`). [Disparity-Estimation-Using-Deep-Learning/pretrained_model_KITTI2012.tar]()
*   **Input**: Takes a rectified stereo image pair (left and right images). For example, `000274_left.png` and `000274_right.png` are provided. [Disparity-Estimation-Using-Deep-Learning/000274_left.png](), [Disparity-Estimation-Using-Deep-Learning/000274_right.png]()
*   **Output**: Generates a disparity map.

The Colab notebook provides an interactive environment to experiment with the PSMNet model.
Sources: [Disparity-Estimation-Using-Deep-Learning/README.md:3-9](), [Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb]()

### Diagram: Deep Learning Disparity Estimation

```mermaid
graph TD
    subgraph "Input"
        A[Left Image] --> B(Pre-processing)
        C[Right Image] --> D(Pre-processing)
    end

    subgraph "PSMNet Model"
        B --> E(Feature Extraction - Left)
        D --> F(Feature Extraction - Right)
        E --> G(Cost Volume Construction)
        F --> G
        G --> H(3D CNN for Regularization)
        H --> I(Disparity Regression)
    end

    subgraph "Output"
        I --> J[Disparity Map]
    end

    style A fill:#ace,stroke:#333,stroke-width:2px
    style C fill:#ace,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:1px
    style D fill:#fff,stroke:#333,stroke-width:1px
    style E fill:#fff,stroke:#333,stroke-width:1px
    style F fill:#fff,stroke:#333,stroke-width:1px
    style G fill:#fff,stroke:#333,stroke-width:1px
    style H fill:#fff,stroke:#333,stroke-width:1px
    style I fill:#fff,stroke:#333,stroke-width:1px
    style J fill:#ace,stroke:#333,stroke-width:2px
```
Sources: [Disparity-Estimation-Using-Deep-Learning/PSMNet_Test_Example.ipynb]()

## Lens Distortion Correction

Before accurate stereo matching can occur, lens distortions in the camera images must be corrected. This process, known as camera calibration, determines the intrinsic and extrinsic parameters of the camera, including distortion coefficients.

The `UnderstandingLensDistortion` directory provides code for calibrating a camera and correcting lens distortion.

### Calibration Process

1.  **Checkerboard Detection**: Images of a checkerboard pattern are captured from various angles. The `cv::findChessboardCorners()` function is used to detect the corners of the checkerboard in each image.
2.  **Camera Calibration**: Using the detected 2D image points and known 3D world points of the checkerboard, `cv::calibrateCamera()` calculates the camera matrix, distortion coefficients, rotation vectors, and translation vectors.
3.  **Reprojection Error**: The calibration process also reports the reprojection error, which indicates how well the estimated parameters project the 3D world points back onto the 2D image plane. A lower error signifies better calibration.

### Undistortion

Once the camera matrix and distortion coefficients are known, images can be undistorted.
*   `cv::undistort()`: Applies the distortion correction directly. [UnderstandingLensDistortion/Undistort.cpp]()
*   `cv::initUndistortRectifyMap()` and `cv::remap()`: Precomputes a mapping for faster undistortion, especially useful for video streams. [UnderstandingLensDistortion/Undistort.cpp]()

The `Undistort.py` and `Undistort.cpp` scripts demonstrate these processes, saving corrected images and calibration parameters.
Sources: [UnderstandingLensDistortion/README.md:5-9](), [UnderstandingLensDistortion/Undistort.py](), [UnderstandingLensDistortion/Undistort.cpp]()

### CMake Build System for Lens Distortion

The `UnderstandingLensDistortion/CMakeLists.txt` file defines the build process for the lens distortion correction tools.
*   `add_library(lens_calibration lens_calibration.cpp)`: Creates a library for calibration functions. [UnderstandingLensDistortion/CMakeLists.txt:25]()
*   `add_executable(Undistort Undistort.cpp)`: Creates the executable for undistortion. [UnderstandingLensDistortion/CMakeLists.txt:34]()
*   `BUILD_TESTING`: Enables tests for calibration stability and numerical agreement between direct and remap correction paths. [UnderstandingLensDistortion/CMakeLists.txt:40-53]()

Sources: [UnderstandingLensDistortion/CMakeLists.txt]()

---

# Page: Monocular SLAM & Robotics

# Monocular SLAM & Robotics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Monocular SLAM for Robotics implementation in python/.gitignore](Monocular SLAM for Robotics implementation in python/.gitignore)
- [Monocular SLAM for Robotics implementation in python/README.md](Monocular SLAM for Robotics implementation in python/README.md)
- [Monocular SLAM for Robotics implementation in python/display.py](Monocular SLAM for Robotics implementation in python/display.py)
- [Monocular SLAM for Robotics implementation in python/extractor.py](Monocular SLAM for Robotics implementation in python/extractor.py)
- [Monocular SLAM for Robotics implementation in python/main.py](Monocular SLAM for Robotics implementation in python/main.py)
- [Monocular SLAM for Robotics implementation in python/pointmap.py](Monocular SLAM for Robotics implementation in python/pointmap.py)
- [Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg](Monocular SLAM for Robotics implementation in python/readme-images/monocular-slam-opencv-featured-2026.jpg)
- [Monocular SLAM for Robotics implementation in python/utils.py](Monocular SLAM for Robotics implementation in python/utils.py)

</details>



The Monocular Simultaneous Localization and Mapping (SLAM) implementation provides an educational front-end for visual odometry and sparse mapping. It focuses on recovering camera poses and 3D scene structures from a single moving camera using feature-based methods, geometric triangulation, and real-time visualization [Monocular SLAM for Robotics implementation in python/README.md:1-11]().

## System Overview

The pipeline processes video frames to estimate the camera's trajectory and generate a sparse 3D point cloud. The 2026 implementation leverages OpenCV directly for pose recovery and triangulation, removing legacy dependencies like Pangolin or g2o [Monocular SLAM for Robotics implementation in python/README.md:13-15]().

### Core Components
*   **Feature Extraction**: Uses Shi-Tomasi corners and ORB descriptors [Monocular SLAM for Robotics implementation in python/extractor.py:35-36]().
*   **Pose Estimation**: Recovers relative motion between frames using the Essential Matrix [Monocular SLAM for Robotics implementation in python/extractor.py:132-151]().
*   **Map Management**: Stores frames and triangulated 3D world points [Monocular SLAM for Robotics implementation in python/pointmap.py:15-19]().
*   **Visualization**: Generates top-down 2D trajectories and 3D PLY point clouds [Monocular SLAM for Robotics implementation in python/pointmap.py:42-121]().

### Data Flow Diagram
This diagram illustrates the transformation of raw video data into a 3D map and trajectory through the system's functional entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Video["Input Video Stream"]
        Features["Visual Features"]
        Pose["Camera Motion"]
        Map3D["3D World Map"]
    end

    subgraph "Code Entity Space"
        main["main.run()"]
        FrameClass["extractor.Frame"]
        extract["extractor.extract_features()"]
        match["extractor.match_frames()"]
        triangulate["main.triangulate()"]
        MapClass["pointmap.Map"]
        savePLY["Map.save_ply()"]
    end

    Video --> main
    main --> FrameClass
    FrameClass --> extract
    extract --> match
    match --> Pose
    Pose --> triangulate
    triangulate --> MapClass
    MapClass --> Map3D
    MapClass --> savePLY
```
**Sources:** [Monocular SLAM for Robotics implementation in python/main.py:127-218](), [Monocular SLAM for Robotics implementation in python/extractor.py:68-82](), [Monocular SLAM for Robotics implementation in python/pointmap.py:15-32]().

## Feature Extraction and Matching

The system represents each video frame as a `Frame` object. Upon initialization, it detects up to 2500 Shi-Tomasi corners using `cv2.goodFeaturesToTrack` and computes ORB descriptors for these locations [Monocular SLAM for Robotics implementation in python/extractor.py:35-64]().

Pixel coordinates are converted to normalized camera coordinates using the inverse intrinsic matrix [Monocular SLAM for Robotics implementation in python/extractor.py:78-81](). Matching is performed via a Brute-Force matcher (`cv2.BFMatcher`) with Hamming distance, followed by a ratio test (0.75) and a geometric distance check to filter outliers [Monocular SLAM for Robotics implementation in python/extractor.py:99-118]().

**Sources:** [Monocular SLAM for Robotics implementation in python/extractor.py:20-24](), [Monocular SLAM for Robotics implementation in python/extractor.py:35-64](), [Monocular SLAM for Robotics implementation in python/extractor.py:93-120]().

## Pose Recovery and Triangulation

The system estimates the camera's trajectory by calculating the relative transform between the current and previous frames.

| Step | Function / Method | Description |
| :--- | :--- | :--- |
| **Essential Matrix** | `cv2.findEssentialMat` | Estimates the geometric relationship between two views using RANSAC [Monocular SLAM for Robotics implementation in python/extractor.py:132-140](). |
| **Pose Recovery** | `cv2.recoverPose` | Decomposes the Essential Matrix into Rotation (R) and Translation (t) [Monocular SLAM for Robotics implementation in python/extractor.py:144-151](). |
| **Triangulation** | `cv2.triangulatePoints` | Computes 3D coordinates for matched features using the estimated poses [Monocular SLAM for Robotics implementation in python/main.py:54-59](). |
| **Validation** | `main.triangulate` | Filters points that are not in front of both cameras or have invalid scales [Monocular SLAM for Robotics implementation in python/main.py:60-68](). |

**Sources:** [Monocular SLAM for Robotics implementation in python/extractor.py:132-163](), [Monocular SLAM for Robotics implementation in python/main.py:46-69]().

## Map and Visualization

The `Map` class acts as the central repository for SLAM outputs.

### Point Cloud Generation
World points are stored as a list of NumPy arrays [Monocular SLAM for Robotics implementation in python/pointmap.py:19](). The `save_ply` method exports these points into a portable ASCII PLY format, which includes a header defining the vertex count and coordinate properties (x, y, z) [Monocular SLAM for Robotics implementation in python/pointmap.py:101-121]().

### Trajectory Rendering
The `render_top_down` method creates a 2D visualization of the robot's path:
1.  It extracts camera centers by inverting the world-to-camera poses [Monocular SLAM for Robotics implementation in python/pointmap.py:33-40]().
2.  It projects the X and Z coordinates into a square BGR canvas [Monocular SLAM for Robotics implementation in python/pointmap.py:42-68]().
3.  It draws the path using `cv2.polylines` and individual camera positions with `cv2.circle` [Monocular SLAM for Robotics implementation in python/pointmap.py:77-87]().

### Implementation Class Diagram
This diagram maps the primary classes and their internal state to the SLAM logic.

```mermaid
classDiagram
    class Frame {
        +int frame_id
        +np.ndarray image
        +np.ndarray intrinsics
        +np.ndarray pose
        +np.ndarray points
        +np.ndarray descriptors
        +__post_init__()
    }
    class Map {
        +list frames
        +list points
        +add_frame(frame)
        +add_points(world_points)
        +camera_centers()
        +render_top_down()
        +save_ply(path)
    }
    class MatchResult {
        +np.ndarray current_indices
        +np.ndarray previous_indices
        +np.ndarray relative_pose
    }
    class Display {
        +int width
        +int height
        +show(image)
        +close()
    }

    Frame "1" --* "1" Map : stored in
    MatchResult ..> Frame : references
    Map ..> Frame : calculates centers from
```
**Sources:** [Monocular SLAM for Robotics implementation in python/extractor.py:68-82](), [Monocular SLAM for Robotics implementation in python/extractor.py:85-91](), [Monocular SLAM for Robotics implementation in python/pointmap.py:15-40](), [Monocular SLAM for Robotics implementation in python/display.py:9-29]().

## Execution and Validation

The entry point is `main.py`, which supports both interactive display and headless validation [Monocular SLAM for Robotics implementation in python/README.md:33-59]().

The `validate_map` function ensures the integrity of the SLAM process by checking:
*   That at least one two-view pose update occurred [Monocular SLAM for Robotics implementation in python/main.py:113-114]().
*   A minimum number of triangulated points (default 8) exists [Monocular SLAM for Robotics implementation in python/main.py:115-119]().
*   All camera poses are finite 4x4 homogeneous matrices [Monocular SLAM for Robotics implementation in python/main.py:120-124]().

**Sources:** [Monocular SLAM for Robotics implementation in python/main.py:106-126](), [Monocular SLAM for Robotics implementation in python/main.py:127-150]().

---

# Page: Large Language & Vision-Language Models

# Large Language & Vision-Language Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md](MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt](MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt)
- [Moondream-Cloud-API/readme.md](Moondream-Cloud-API/readme.md)

</details>



This page provides a high-level overview of the Large Language Model (LLM) and Vision-Language Model (VLM) tutorials available in the LearnOpenCV repository. These tutorials cover various aspects, including model inference, fine-tuning, Retrieval-Augmented Generation (RAG) pipelines, and agentic AI applications. The goal is to equip users with the knowledge to implement and deploy these advanced AI models for diverse computer vision and natural language processing tasks.

For detailed information on specific topics, please refer to the child pages linked below.

## Vision-Language Model Inference

This section introduces tutorials focused on performing inference with Vision-Language Models (VLMs) for image and video understanding tasks. These tutorials demonstrate how to utilize various VLM architectures, such as MiniCPM-o, Moondream, LLaVA, and Qwen3-VL, to extract insights from visual data. It also covers applications like object detection using VLMs.

For details, see [Vision-Language Model Inference](#11.1).

### MiniCPM-o 4.5 for Real-Time Video Understanding

The repository includes a tutorial on MiniCPM-o 4.5, a 9B omni-modal model capable of processing video and audio streams and generating speech in real-time. This tutorial explores its full-duplex streaming capabilities across various real-world scenarios, such as live sports commentary, behavioral narration, cooking narration, real-time question answering, and voice cloning. The core streaming pipeline involves several steps, including `strip_video_audio`, `get_video_frame_audio_segments`, `build_audio_chunks_qa`, `run_mode`, `generate_duplex_video`, and `overlay_user_questions` [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:42-51]().

#### MiniCPM-o Streaming Pipeline
```mermaid
graph TD
    A["Source Video + Audio"] --> B["strip_video_audio()"]
    B --> C["Silent Video"]
    B --> D["get_video_frame_audio_segments()"]
    D --> E["Video Frames"]
    D --> F["Audio Segments"]
    F --> G{"Q&A Only?"}
    G -- "Yes" --> H["build_audio_chunks_qa()"]
    G -- "No" --> I["Original Audio Chunks"]
    H --> J["Injected Audio Chunks"]
    J --> K["run_mode()"]
    I --> K
    E --> K["run_mode()"]
    K --> L["MiniCPM-o 4.5 Model"]
    L --> M["Generated Speech"]
    C --> N["generate_duplex_video()"]
    M --> N
    N --> O["Final Output Video"]
    O --> P{"Overlay Questions?"}
    P -- "Yes" --> Q["overlay_user_questions()"]
    Q --> R["Final Video with Overlays"]
    P -- "No" --> R
```
Sources:
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:42-51]()

### Moondream Cloud API for Grounded Vision Skills

Another tutorial demonstrates the Moondream Cloud API, showcasing how to unlock five grounded vision skills using a single image. These skills include `caption` (generating descriptions), `query` (structured information extraction), `detect` (bounding box detection), `point` (fine-grained location identification), and `segment` (precise mask generation) [Moondream-Cloud-API/readme.md:9-13](). The tutorial uses the `Moondream3.ipynb` notebook to illustrate these capabilities [Moondream-Cloud-API/readme.md:7]().

#### Moondream Cloud API Workflow
```mermaid
graph TD
    A["Input Image"] --> B["Moondream Cloud API"]
    B -- "API Key" --> C["Moondream Console"]
    B --> D["caption()"]
    B --> E["query()"]
    B --> F["detect()"]
    B --> G["point()"]
    B --> H["segment()"]
    D --> I["Short/Normal/Long Descriptions"]
    E --> J["Structured JSON Output"]
    F --> K["Bounding Boxes"]
    G --> L["Fine-grained Locations"]
    H --> M["Precise Masks"]
```
Sources:
- [Moondream-Cloud-API/readme.md:9-13]()

## RAG & Agentic AI Pipelines

This section covers tutorials on building Retrieval-Augmented Generation (RAG) pipelines and agentic AI applications. These tutorials leverage frameworks like LangChain and LangGraph, integrate with vector databases, and explore multimodal RAG with models such as ColPali and Gemini for document and video analysis.

For details, see [RAG & Agentic AI Pipelines](#11.2).

---

# Page: Vision-Language Model Inference

# Vision-Language Model Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/ReadMe.md](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/ReadMe.md)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/requirements.txt](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/requirements.txt)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md](MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt](MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt)
- [Moondream-Cloud-API/readme.md](Moondream-Cloud-API/readme.md)

</details>



This page details the implementation and usage of various Vision-Language Models (VLMs) for image and video understanding tasks within the LearnOpenCV repository. It covers models such as MiniCPM-o, Moondream, LLaVA, and Qwen3-VL, demonstrating their application in scenarios ranging from real-time video commentary to GUI automation and object detection.

## MiniCPM-o 4.5 for Full-Duplex Real-Time Video Understanding

The `MiniCPM-o-4.5-Real-Time-Video-Understanding` directory contains resources for exploring MiniCPM-o 4.5, a 9B omni-modal model designed for processing video and audio streams and generating speech in real time [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:1-7](). This model supports full-duplex streaming capabilities, allowing for interactive and dynamic understanding of multimedia content.

### Experiments and Use Cases

The provided notebook, `minicpm_o_full_duplex_video_qa.ipynb`, demonstrates several streaming experiments:
*   **Live Sports Commentary**: The model generates real-time commentary for a football penalty clip, speaking only when significant events occur [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:17-19]().
*   **Behavioral Narration**: It observes a retail surveillance video and describes ongoing actions, evaluating its ability to identify prolonged behavioral patterns [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:21-23]().
*   **Cooking Narration**: The model follows a cooking video, using both visual and audio streams to generate synchronized spoken descriptions [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:25-27]().
*   **Real-Time Question Answering**: Pre-recorded questions are injected into the audio stream, and the model answers them using the available visual and audio context [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:29-32]().
*   **Voice Cloning**: The model performs zero-shot voice cloning by conditioning speech generation on different reference voice clips [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:34-36]().

### Streaming Pipeline

All experiments follow a consistent streaming pipeline, involving several key functions:

| Step | Function                         | Description                                                                                             |
| :--- | :------------------------------- | :------------------------------------------------------------------------------------------------------ |
| 1    | `strip_video_audio`              | Creates a silent copy of the source video to be combined with generated speech.                         |
| 2    | `get_video_frame_audio_segments` | Splits the source video into one-second video frames and audio segments.                                |
| 3    | `build_audio_chunks_qa`          | (Q&A only) Injects pre-recorded question audio into the streaming audio at specified timestamps.        |
| 4    | `run_mode`                       | Streams video and audio chunks through MiniCPM-o 4.5 using its full-duplex interface.                   |
| 5    | `generate_duplex_video`          | Combines the generated speech with the silent video to produce the final output.                        |
| 6    | `overlay_user_questions`         | (Optional) Overlays injected question text onto the output video for visualization.                     |

[MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:43-51]()

The model used is `openbmb/MiniCPM-o-4_5` from Hugging Face, loaded in offline mode [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:58-63]().

#### MiniCPM-o Streaming Pipeline Diagram

```mermaid
graph TD
    A[Source Video] --> B{strip_video_audio};
    B --> C[Silent Video];
    A --> D{get_video_frame_audio_segments};
    D --> E[Video Frames & Audio Segments];
    E --> F{build_audio_chunks_qa};
    F --> G[Audio Chunks (with optional Q&A)];
    C & G --> H{run_mode};
    H --> I[MiniCPM-o 4.5 Model];
    I --> J[Generated Speech];
    J & C --> K{generate_duplex_video};
    K --> L[Final Output Video];
    L --> M{overlay_user_questions};
    M --> N[Output Video with Questions];
```
**Diagram 1: MiniCPM-o Streaming Pipeline**

Sources:
* [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:43-51]()

### Setup and Requirements

To run the MiniCPM-o experiments, the following are required:
*   NVIDIA GPU with CUDA support.
*   Python 3.10.
*   `ffmpeg` (installed separately and on system PATH).
*   Conda or a virtual environment.
*   Jupyter Notebook/JupyterLab.

The environment can be set up using `conda` and `pip` commands, followed by downloading the model from Hugging Face [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:131-148]().

Sources:
* [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:103-108]()
* [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:131-148]()

## Moondream Cloud API for Grounded Vision Skills

The `Moondream-Cloud-API` directory focuses on using the Moondream Cloud API to unlock five grounded vision skills on a single image [Moondream-Cloud-API/readme.md:1-7](). This approach leverages a cloud-based VLM for various image understanding tasks.

### Vision Skills

The `Moondream3.ipynb` notebook demonstrates the following skills:
*   **`caption`**: Generates short, normal, and long descriptions of an image [Moondream-Cloud-API/readme.md:9-10]().
*   **`query`**: Provides structured, left-to-right costume breakdown in JSON format [Moondream-Cloud-API/readme.md:11-12]().
*   **`detect`**: Identifies bounding boxes for specified objects like `person`, `fairy wings`, and `tiara` [Moondream-Cloud-API/readme.md:13-14]().
*   **`point`**: Locates fine-grained positions for objects such as `raised hand` and `superman logo` [Moondream-Cloud-API/readme.md:15-16]().
*   **`segment`**: Creates a precise mask for a specific object, reusing a `detect` box as a spatial reference [Moondream-Cloud-API/readme.md:17-18]().

### Installation and Usage

Dependencies can be installed via `pip` [Moondream-Cloud-API/readme.md:19-21](). A Moondream Cloud API key is required, which should be set as an environment variable [Moondream-Cloud-API/readme.md:24-31](). The notebook can then be launched using `jupyter notebook Moondream3.ipynb` [Moondream-Cloud-API/readme.md:36-39]().

Sources:
* [Moondream-Cloud-API/readme.md:1-18]()
* [Moondream-Cloud-API/readme.md:19-21]()
* [Moondream-Cloud-API/readme.md:24-31]()
* [Moondream-Cloud-API/readme.md:36-39]()

## Local VLM Agents for GUI Automation with Moondream3 and Gemini

The `Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini` directory explores the use of local VLM agents for GUI automation. This involves integrating Moondream3 and Gemini models to interpret screen content and execute actions.

### Core Components

The `openAgent.py` script orchestrates the GUI automation process, utilizing several key functions:
*   `read_text_from_image_gemini(client, query)`: Captures a screenshot, converts it to bytes, and sends it to the Gemini 2.5 Flash model for text extraction based on a given query [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:26-73]().
*   `get_action_plan(client, prompt)`: Generates a JSON action plan from a user instruction using the Gemini 2.5 Flash model. This plan consists of a sequence of actions to be performed [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:75-140](). The system prompt defines the available actions and their arguments, including `read_text_from_image_gemini`, `locate_object_moondream`, `click`, `type_text`, and `launch_app` [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:77-92]().
*   `substitute_vars(arg_value)`: Replaces placeholders in action arguments with actual values, including outputs from previous actions like `read_text_from_image_gemini` [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:142-169]().
*   `execute_actions(action_plan)`: Iterates through the generated action plan, substitutes variables, and executes each action using functions defined in `actions.py` [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:171-182]().

### Available Actions

The `actions.py` file defines a set of GUI automation functions:
*   `scroll(amount)`: Scrolls the mouse wheel [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:18-19]().
*   `move_mouse(x, y, duration)`: Moves the mouse cursor to specified coordinates [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:22-23]().
*   `click(x, y, button)`: Performs a mouse click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:26-27]().
*   `double_click(x, y)`: Performs a double-click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:30-31]().
*   `right_click(x, y)`: Performs a right-click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:34-35]().
*   `drag_and_drop(x1, y1, x2, y2, duration)`: Drags an item from one position to another [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:38-41]().
*   `press_key(key)`: Presses a single keyboard key [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:44-45]().
*   `hotkey(*keys)`: Presses a combination of keys (e.g., Ctrl+C) [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:48-49]().
*   `type_text(text)`: Types a given string of text [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:52-53]().
*   `clear_field()`: Clears the currently active text field [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:56-58]().
*   `launch_app(path)`: Launches an application, supporting predefined paths and a search fallback [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:61-110]().
*   `sleep(seconds)`: Pauses execution for a specified duration [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:122-124]().

The `Moondream3-Preview-Model-fp16.ipynb` notebook demonstrates loading and inspecting the Moondream3 model, which is a `HfMoondream` model with a vision and text component [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb:68-157]().

#### GUI Automation Data Flow

```mermaid
graph TD
    A[User Instruction] --> B{get_action_plan};
    B --> C[Gemini 2.5 Flash Model];
    C --> D[JSON Action Plan];
    D --> E{execute_actions};
    E --> F{substitute_vars};
    F --> G[Action Arguments];
    G --> H{Action Functions (e.g., click, type_text)};
    H --> I[GUI Interaction];
    E --> J[Action Outputs];
    J --> F;
    subgraph "VLM Integration"
        K[Screen Capture] --> L{read_text_from_image_gemini};
        L --> C;
        K --> M{locate_object_moondream};
        M --> H;
    end
```
**Diagram 2: GUI Automation Data Flow with Moondream3 and Gemini**

Sources:
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:26-182]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:18-124]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb:68-157]()

Sources:
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:26-73]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:75-140]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:77-92]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:142-169]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:171-182]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:18-19]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:22-23]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:26-27]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:30-31]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:34-35]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:38-41]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:44-45]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:48-49]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:52-53]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:56-58]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:61-110]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:122-124]()
* [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb:68-157]()

---

# Page: RAG & Agentic AI Pipelines

# RAG & Agentic AI Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/Moondream3-Preview-Model-fp16.ipynb)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/ReadMe.md](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/ReadMe.md)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py)
- [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/requirements.txt](Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/requirements.txt)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md](MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md)
- [MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt](MiniCPM-o-4.5-Real-Time-Video-Understanding/requirements.txt)

</details>



This page details the implementation of Retrieval-Augmented Generation (RAG) and agentic AI pipelines within the LearnOpenCV repository. It covers the use of frameworks like LangChain and LangGraph, integration with vector databases, and multimodal RAG applications for document and video analysis using models such as ColPali, Gemini, and MiniCPM-o.

## Multimodal RAG for Video Understanding with MiniCPM-o 4.5

The repository includes an example of a multimodal RAG pipeline focused on real-time video understanding using the MiniCPM-o 4.5 model. This model is a 9B omni-modal model capable of processing video and audio streams and generating speech in real time [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:1-7](). The implementation demonstrates how to use this model for tasks like live sports commentary, behavioral narration, cooking narration, real-time question answering, and voice cloning [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:17-35]().

### Streaming Pipeline Overview

The video understanding pipeline involves several steps to process video and audio, feed them to the MiniCPM-o 4.5 model, and generate a final output video with synthesized speech.

```mermaid
graph TD
    A[Source Video] --> B{strip_video_audio};
    B --> C[Silent Video];
    B --> D[Original Audio];
    D --> E{get_video_frame_audio_segments};
    C --> E;
    E --> F[Video Frames & Audio Segments];
    F --> G{build_audio_chunks_qa};
    G -- Optional Q&A --> H[Audio Chunks with Injected Questions];
    H --> I{run_mode};
    F -- No Q&A --> I;
    I -- MiniCPM-o 4.5 --> J[Generated Speech];
    J --> K{generate_duplex_video};
    C --> K;
    K --> L[Output Video with Generated Speech];
    L --> M{overlay_user_questions};
    M -- Optional --> N[Final Output Video];
```
**Diagram: MiniCPM-o 4.5 Streaming Pipeline**

The core functions involved in this pipeline are:
*   `strip_video_audio`: Creates a silent copy of the source video and extracts the original audio [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:45]().
*   `get_video_frame_audio_segments`: Splits the source video into one-second video frames and audio segments [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:46]().
*   `build_audio_chunks_qa`: (Used for Q&A experiments) Injects pre-recorded question audio into the streaming audio at specified timestamps [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:47]().
*   `run_mode`: Streams video and audio chunks through the MiniCPM-o 4.5 model using its full-duplex interface [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:48]().
*   `generate_duplex_video`: Combines the model's generated speech with the silent video to produce the final output [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:49]().
*   `overlay_user_questions`: (Optional) Overlays injected question text onto the output video for visualization [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:50]().

The model used is `openbmb/MiniCPM-o-4_5` from Hugging Face, loaded in offline mode [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:60-62, 153-154]().

Sources:
*   [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:1-7]()
*   [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:17-35]()
*   [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:45-50]()
*   [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:60-62]()
*   [MiniCPM-o-4.5-Real-Time-Video-Understanding/readme.md:153-154]()

## Agentic AI for GUI Automation with Moondream3 and Gemini

The repository also features an agentic AI system for GUI automation, leveraging Moondream3 and Gemini models. This system allows an AI agent to interpret user instructions and execute a series of actions to automate GUI tasks.

### Agent Architecture

The agent operates by first generating an action plan based on a user prompt and then executing these actions. The core components are:
*   **Gemini 2.5 Flash**: Used for generating action plans and reading text from images [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:27, 76]().
*   **Moondream3**: Used for locating objects on the screen [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:188]().
*   **`pyautogui`**: For simulating mouse and keyboard interactions [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:19]().
*   **`actions.py`**: Defines a set of atomic GUI interaction functions [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:1-126]().
*   **`openAgent.py`**: Orchestrates the agent's behavior, including plan generation and execution [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:1-250]().

```mermaid
graph TD
    A[User Instruction] --> B{get_action_plan};
    B -- Gemini 2.5 Flash --> C[JSON Action Plan];
    C --> D{execute_actions};
    D -- Action: read_text_from_image_gemini --> E[Screen Capture];
    E -- Gemini 2.5 Flash --> F[Extracted Text];
    D -- Action: locate_object_moondream --> E;
    E -- Moondream3 --> G[Object Coordinates];
    D -- Action: click/type_text/launch_app etc. --> H[GUI Interaction];
    F --> I[action_outputs];
    G --> I;
    I --> D;
    H --> J[Updated GUI State];
```
**Diagram: GUI Automation Agent Flow**

### Action Plan Generation

The `get_action_plan` function in `openAgent.py` is responsible for converting a natural language instruction into a structured JSON action plan [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:75-140](). It uses Gemini 2.5 Flash with a detailed system prompt that outlines the available actions and their schemas.

The available actions include:
*   `read_text_from_image_gemini(client, query)`: Captures the screen and uses Gemini to read text based on a query [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:26-73]().
*   `locate_object_moondream(target_obj, model)`: Locates a target object on the screen using Moondream3.
*   `click(x=None, y=None, button="left")`: Simulates a mouse click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:26]().
*   `double_click(x=None, y=None)`: Simulates a double-click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:30]().
*   `right_click(x=None, y=None)`: Simulates a right-click [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:34]().
*   `move_mouse(x, y, duration=0.2)`: Moves the mouse cursor [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:22]().
*   `press_key(key)`: Presses a single key [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:44]().
*   `hotkey(*keys)`: Presses a combination of keys [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:48]().
*   `type_text(text)`: Types a given text [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:52]().
*   `clear_field()`: Clears a text field [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:56]().
*   `launch_app(path)`: Launches an application, supporting predefined paths and fallback search [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:60-110]().
*   `sleep(seconds=None)`: Pauses execution for a specified duration [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:122-125]().
*   `scroll(amount)`: Scrolls the mouse wheel [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:18]().

The system prompt emphasizes starting with screen capture and analysis, and includes specific instructions for common application interactions like chat apps [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:99-102](). It also defines placeholders like `<OUTPUT_FROM_read_text_from_image_gemini>` for dynamic substitution of action outputs [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:104-106]().

### Action Execution

The `execute_actions` function iterates through the generated action plan and calls the corresponding functions [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:171-250](). It includes a `substitute_vars` function to handle dynamic placeholders in action arguments, allowing outputs from previous actions to be used in subsequent ones [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:142-169]().

Predefined application paths are stored in `predefined_paths` for quick access [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:18-23]().

Sources:
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:27]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:76]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:188]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:19]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:1-126]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:1-250]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:75-140]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:26-73]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:26]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:30]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:34]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:22]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:44]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:48]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:52]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:56]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:60-110]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:122-125]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/actions.py:18]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:99-102]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:104-106]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:171-250]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:142-169]()
*   [Local-VLM-Agents-in-Action-GUI-Automation-with-Moondream3-and-Gemini/openAgent.py:18-23]()

---

# Page: QR Code & Barcode Scanning

# QR Code & Barcode Scanning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QRCode-OpenCV/.gitignore](QRCode-OpenCV/.gitignore)
- [QRCode-OpenCV/CMakeLists.txt](QRCode-OpenCV/CMakeLists.txt)
- [QRCode-OpenCV/README.md](QRCode-OpenCV/README.md)
- [QRCode-OpenCV/qrCodeOpencv.cpp](QRCode-OpenCV/qrCodeOpencv.cpp)
- [QRCode-OpenCV/qrCodeOpencv.py](QRCode-OpenCV/qrCodeOpencv.py)
- [QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg](QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg)
- [QRCode-OpenCV/requirements-zbar.txt](QRCode-OpenCV/requirements-zbar.txt)
- [QRCode-OpenCV/requirements.txt](QRCode-OpenCV/requirements.txt)
- [QRCode-OpenCV/tests/test_qr_code.py](QRCode-OpenCV/tests/test_qr_code.py)
- [QRCode-OpenCV/zbar-opencv-comparison.py](QRCode-OpenCV/zbar-opencv-comparison.py)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt](WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/README.md](WeChat-QRCode-Scanner-OpenCV/Cpp/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp](WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp)
- [WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py](WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py)
- [WeChat-QRCode-Scanner-OpenCV/Python/README.md](WeChat-QRCode-Scanner-OpenCV/Python/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb](WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb)
- [WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4](WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4)
- [WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt](WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt)
- [WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/README.md](WeChat-QRCode-Scanner-OpenCV/README.md)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp](barcode-QRcodeScanner/barcode-QRcodeScanner.cpp)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.py](barcode-QRcodeScanner/barcode-QRcodeScanner.py)
- [barcode-QRcodeScanner/zbar-test.jpg](barcode-QRcodeScanner/zbar-test.jpg)

</details>



This section provides an overview of QR code and barcode detection and decoding implementations within the LearnOpenCV repository. It covers various approaches, including OpenCV's native `QRCodeDetector`, the WeChat QR scanner, and comparisons with the ZBar library. The goal is to demonstrate different techniques for handling these common visual codes in computer vision applications.

## OpenCV QR Code Detection

This sub-section details the use of OpenCV's built-in `cv::QRCodeDetector` (C++) and `cv2.QRCodeDetector` (Python) for detecting, decoding, and rectifying QR codes. It includes examples of how to extract the data, identify the four corners of the QR code, and obtain a straightened binary image of the code. The implementation also features regression testing and a comparison with the ZBar library to highlight performance and accuracy differences.

For details, see [OpenCV QR Code Detection](#12.1).

### QR Code Detection Process

The core process involves initializing a `QRCodeDetector` object and then calling its `detectAndDecode` or `detectAndDecodeMulti` method. These methods return the decoded data, the corner points of the detected QR code, and a rectified image of the QR code.

```cpp
// C++ example
cv::QRCodeDetector detector;
cv::Mat points;
cv::Mat straight_code;
const std::string data = detector.detectAndDecode(image, points, straight_code);
```
[QRCode-OpenCV/qrCodeOpencv.cpp:73-79]()

```python
# Python example
detector = cv2.QRCodeDetector()
data, points, straight_code = detector.detectAndDecode(image)
```
[QRCode-OpenCV/qrCodeOpencv.py:42-44]()

The detected corners are then used to draw a bounding box around the QR code on the original image, and the `straight_code` provides a normalized view of the QR code's content.

### QR Code Detection Workflow

```mermaid
graph TD
    A["Input Image (e.g., qrcode-learnopencv.jpg)"] --> B{Initialize QRCodeDetector};
    B --> C{Call detectAndDecode()};
    C --> D{Output: Decoded Data};
    C --> E{Output: Corner Points};
    C --> F{Output: Rectified QR Code Image};
    E --> G{Draw Bounding Box on Original Image};
    G --> H["Annotated Image (qr-code-annotated.png)"];
    F --> I["Rectified Image (qr-code-rectified.png)"];
    H --> J{Display/Save Results};
    I --> J;
    J --> K{Validation (optional)};
```
Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:73-79]()
- [QRCode-OpenCV/qrCodeOpencv.py:42-44]()
- [QRCode-OpenCV/qrCodeOpencv.cpp:140-152]()
- [QRCode-OpenCV/qrCodeOpencv.py:100-107]()

## WeChat & Barcode Scanners

This sub-section explores the integration of the WeChat QR code scanner, available as part of the OpenCV contrib module, for robust QR code detection. It also covers the use of the ZBar library for general barcode and QR code scanning, providing a comparative analysis with OpenCV's native capabilities. This section highlights the advantages and use cases for each approach, particularly for production environments where diverse barcode types might be encountered.

For details, see [WeChat & Barcode Scanners](#12.2).

### WeChat QR Code Scanner

The WeChat QR code scanner is integrated into OpenCV's `wechat_qrcode` module. It offers an alternative, often more robust, method for QR code detection, especially in challenging conditions. The implementation typically involves loading pre-trained models.

```cpp
// C++ example for WeChat QR Code Scanner
cv::wechat_qrcode::WeChatQRCode detector("detect.prototxt", "detect.caffemodel", "sr.prototxt", "sr.caffemodel");
std::vector<std::string> decoded_info = detector.detectAndDecode(image);
```
Sources:
- [WeChat-QRCode-Scanner-OpenCV/README.md:9]() (for model files)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp]() (conceptual usage)

### Barcode Detection with OpenCV

OpenCV also provides a `barcode` module for detecting and decoding various retail barcode types, such as EAN-8, EAN-13, UPC-A, and UPC-E. This functionality is distinct from QR code detection and is useful for applications requiring general barcode scanning.

```python
# Python example for BarcodeDetector
detector = cv2.barcode.BarcodeDetector()
detected, decoded_info, decoded_types, points = detector.detectAndDecodeWithType(image)
```
[barcode-QRcodeScanner/barcode-QRcodeScanner.py:78-80]()

### Scanner Comparison

```mermaid
graph TD
    A["Input Image"] --> B{QR Code Detection};
    B --> B1["OpenCV QRCodeDetector (cv::QRCodeDetector)"]
    B --> B2["WeChat QR Code Scanner (cv::wechat_qrcode::WeChatQRCode)"]
    B --> B3["ZBar Library (pyzbar)"]

    A --> C{Barcode Detection};
    C --> C1["OpenCV BarcodeDetector (cv::barcode::BarcodeDetector)"]
    C --> C2["ZBar Library (pyzbar)"]

    B1 --> D{Decoded QR Data};
    B2 --> D;
    B3 --> D;

    C1 --> E{Decoded Barcode Data};
    C2 --> E;

    D --> F["Output: QR Code Information"];
    E --> G["Output: Barcode Information"];

    F --> H{Comparison & Validation};
    G --> H;
```
Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:73]()
- [QRCode-OpenCV/qrCodeOpencv.py:40]()
- [WeChat-QRCode-Scanner-OpenCV/README.md:9]()
- [barcode-QRcodeScanner/barcode-QRcodeScanner.py:78]()
- [QRCode-OpenCV/zbar-opencv-comparison.py:56]()
- [QRCode-OpenCV/zbar-opencv-comparison.py:63]()

---

# Page: OpenCV QR Code Detection

# OpenCV QR Code Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [QRCode-OpenCV/.gitignore](QRCode-OpenCV/.gitignore)
- [QRCode-OpenCV/CMakeLists.txt](QRCode-OpenCV/CMakeLists.txt)
- [QRCode-OpenCV/README.md](QRCode-OpenCV/README.md)
- [QRCode-OpenCV/qrCodeOpencv.cpp](QRCode-OpenCV/qrCodeOpencv.cpp)
- [QRCode-OpenCV/qrCodeOpencv.py](QRCode-OpenCV/qrCodeOpencv.py)
- [QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg](QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg)
- [QRCode-OpenCV/requirements-zbar.txt](QRCode-OpenCV/requirements-zbar.txt)
- [QRCode-OpenCV/requirements.txt](QRCode-OpenCV/requirements.txt)
- [QRCode-OpenCV/tests/test_qr_code.py](QRCode-OpenCV/tests/test_qr_code.py)
- [QRCode-OpenCV/zbar-opencv-comparison.py](QRCode-OpenCV/zbar-opencv-comparison.py)

</details>



This page provides a detailed reference implementation for detecting, decoding, and rectifying QR codes using OpenCV's `cv::QRCodeDetector` in both C++ and Python. It covers the core functionality, data flow, and includes a comparison with the ZBar library, along with regression testing procedures.

## Overview

The `cv::QRCodeDetector` class in OpenCV offers a robust solution for QR code detection and decoding. This implementation demonstrates its usage, including extracting the decoded data, identifying the four corner points of the QR code, and generating a rectified (straightened) image of the code. The codebase provides parallel implementations in C++ and Python, ensuring consistency and broad applicability.

Sources:
- [QRCode-OpenCV/README.md:9-10]()

## Core Functionality

The primary goal of this implementation is to:
1.  **Detect** QR codes within an input image.
2.  **Decode** the embedded data from the detected QR code.
3.  **Identify Corners**: Pinpoint the four corner coordinates of the detected QR code.
4.  **Rectify**: Generate a straightened, binary image of the QR code for better readability or further processing.

### Data Structures

The `DetectionResult` struct/dataclass encapsulates the output of the QR code detection process.

```mermaid
classDiagram
    class DetectionResult {
        +string data
        +vector~cv.Point2f~ corners
        +cv.Mat rectified
        +double elapsed_seconds
    }
```
*   `data`: A string containing the decoded payload of the QR code.
*   `corners`: A vector of `cv::Point2f` (C++) or `np.ndarray` (Python) representing the four corner points of the detected QR code in the original image.
*   `rectified`: A `cv::Mat` (C++) or `np.ndarray` (Python) containing the straightened, binary image of the QR code.
*   `elapsed_seconds`: The time taken for the detection and decoding process.

Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:29-34]()
- [QRCode-OpenCV/qrCodeOpencv.py:19-25]()

### Detection and Decoding Process

The `detect_qr_code` function is central to the QR code processing. It utilizes `cv::QRCodeDetector` to perform the detection and decoding.

```mermaid
graph TD
    A[Input Image] --> B{cv::QRCodeDetector::detectAndDecode};
    B --> C{Decoded Data};
    B --> D{Corner Points};
    B --> E{Rectified Image};
    C & D & E --> F[DetectionResult];
```

The `cv::QRCodeDetector` class is initialized, and its `detectAndDecode` method is called with the input image. This method returns the decoded string, the corner points, and the rectified image.

In C++, the `points` output from `detectAndDecode` is a `cv::Mat` which is then flattened and converted into a `std::vector<cv::Point2f>` for easier handling [QRCode-OpenCV/qrCodeOpencv.cpp:83-87](). In Python, `points` is directly converted to a NumPy array [QRCode-OpenCV/qrCodeOpencv.py:48-49]().

Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:73-93]()
- [QRCode-OpenCV/qrCodeOpencv.py:38-54]()

### Visualizing Results

The `draw_corners` function takes the original image and the detected corner points to draw a quadrilateral around the QR code. This helps visualize the detected region.

```mermaid
graph TD
    A[Original Image] --> B{draw_corners};
    C[Corner Points] --> B;
    B --> D[Annotated Image];
```

The `cv::polylines` function is used to draw the quadrilateral on a copy of the input image.

Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:95-116]()
- [QRCode-OpenCV/qrCodeOpencv.py:57-66]()

## Implementation Details

### C++ Implementation

The C++ implementation is found in `qrCodeOpencv.cpp`.
It uses standard OpenCV headers for image processing and object detection:
*   `opencv2/core.hpp`
*   `opencv2/highgui.hpp`
*   `opencv2/imgcodecs.hpp`
*   `opencv2/imgproc.hpp`
*   `opencv2/objdetect.hpp`

The `main` function parses command-line arguments, calls `run` to execute the QR code detection, and handles exceptions [QRCode-OpenCV/qrCodeOpencv.cpp:179-186]().

The `run` function orchestrates the process:
1.  Reads the input image using `read_image` [QRCode-OpenCV/qrCodeOpencv.cpp:135]().
2.  Calls `detect_qr_code` to get the `DetectionResult` [QRCode-OpenCV/qrCodeOpencv.cpp:136]().
3.  Annotates the image with detected corners using `draw_corners` [QRCode-OpenCV/qrCodeOpencv.cpp:137]().
4.  Saves the annotated and rectified images to the specified output directory [QRCode-OpenCV/qrCodeOpencv.cpp:140-152]().
5.  Prints detection details to the console [QRCode-OpenCV/qrCodeOpencv.cpp:154-159]().
6.  Optionally validates the result against expected values if `--validate` is provided [QRCode-OpenCV/qrCodeOpencv.cpp:161-164]().
7.  Optionally displays the annotated and rectified images in GUI windows if `--no-display` is not set [QRCode-OpenCV/qrCodeOpencv.cpp:166-173]().

Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:3-8]()
- [QRCode-OpenCV/qrCodeOpencv.cpp:134-175]()

### Python Implementation

The Python implementation is in `qrCodeOpencv.py`. It leverages `numpy` for array manipulation and `cv2` for OpenCV functionalities.

The `main` function parses arguments using `argparse` and calls the `run` function, handling potential errors [QRCode-OpenCV/qrCodeOpencv.py:160-167]().

The `run` function mirrors the C++ logic:
1.  Reads the input image using `read_image` [QRCode-OpenCV/qrCodeOpencv.py:95]().
2.  Calls `detect_qr_code` to get the `DetectionResult` [QRCode-OpenCV/qrCodeOpencv.py:96]().
3.  Annotates the image with detected corners using `draw_corners` [QRCode-OpenCV/qrCodeOpencv.py:97]().
4.  Saves the annotated and rectified images [QRCode-OpenCV/qrCodeOpencv.py:99-108]().
5.  Prints detection details [QRCode-OpenCV/qrCodeOpencv.py:109-113]().
6.  Optionally validates the result [QRCode-OpenCV/qrCodeOpencv.py:115-117]().
7.  Optionally displays images [QRCode-OpenCV/qrCodeOpencv.py:119-124]().

Sources:
- [QRCode-OpenCV/qrCodeOpencv.py:5-11]()
- [QRCode-OpenCV/qrCodeOpencv.py:93-126]()

### Command-Line Arguments

Both C++ and Python implementations support similar command-line arguments:
*   `--input IMAGE`: Specifies the path to the input image. Default is `qrcode-learnopencv.jpg`.
*   `--output-dir DIR`: Specifies the directory to save output images. Default is `outputs`.
*   `--no-display`: Prevents GUI windows from opening, useful for headless environments.
*   `--validate`: Enables validation checks against a known payload and corner count.

Sources:
- [QRCode-OpenCV/qrCodeOpencv.cpp:36-40]()
- [QRCode-OpenCV/qrCodeOpencv.py:135-155]()

## ZBar Comparison

An optional Python script `zbar-opencv-comparison.py` is provided to compare the performance and results of OpenCV's `QRCodeDetector` with the `pyzbar` library (which wraps the native ZBar library).

```mermaid
graph TD
    A[Input Image] --> B{pyzbar.decode};
    A --> C{cv2.QRCodeDetector.detectAndDecode};
    B --> D[ZBar Decoded Data];
    B --> E[ZBar Corner Points];
    C --> F[OpenCV Decoded Data];
    C --> G[OpenCV Corner Points];
    E & G --> H{Annotate Image};
    D & F & H --> I[Comparison Output Image];
```

This script:
1.  Loads the `pyzbar` library dynamically [QRCode-OpenCV/zbar-opencv-comparison.py:17-25]().
2.  Decodes the image using both `pyzbar.decode` and `cv2.QRCodeDetector().detectAndDecode` [QRCode-OpenCV/zbar-opencv-comparison.py:55-63]().
3.  Annotates the image with polygons from both detectors, using different colors for distinction (blue for ZBar, green for OpenCV) [QRCode-OpenCV/zbar-opencv-comparison.py:65-85]().
4.  Adds text overlays showing the decoded data from each library [QRCode-OpenCV/zbar-opencv-comparison.py:87-106]().
5.  Saves the comparison image and optionally displays it [QRCode-OpenCV/zbar-opencv-comparison.py:108-128]().
6.  Includes a validation step to ensure both libraries decode the expected payload [QRCode-OpenCV/zbar-opencv-comparison.py:117-122]().

Sources:
- [QRCode-OpenCV/zbar-opencv-comparison.py:1-3]()
- [QRCode-OpenCV/zbar-opencv-comparison.py:51-131]()

## Regression Testing

The project includes regression tests to ensure the correctness and stability of the QR code detection.

### Python Tests

Python tests are located in `tests/test_qr_code.py`. They use the `unittest` framework.
*   `test_bundled_qr_code`: Verifies that the default bundled QR code image is correctly detected, decoded, and produces the expected output files. It checks the decoded data and the presence of annotated and rectified images [QRCode-OpenCV/tests/test_qr_code.py:21-61]().
*   `test_missing_input_fails_cleanly`: Ensures that the application handles missing input files gracefully and reports an error [QRCode-OpenCV/tests/test_qr_code.py:63-81]().
*   `test_optional_zbar_comparison`: If `pyzbar` is installed, this test runs the comparison script and validates its output [QRCode-OpenCV/tests/test_qr_code.py:83-113]().

These tests run the main scripts as subprocesses, capturing their output and checking return codes and console messages.

Sources:
- [QRCode-OpenCV/tests/test_qr_code.py:1-117]()

### CTest Integration

The C++ project integrates with CTest for automated testing. The `CMakeLists.txt` defines a test named `qr_code_regression`.

```cmake
add_test(
  NAME qr_code_regression
  COMMAND qrCodeOpencv
    --no-display
    --validate
    --output-dir "${CMAKE_CURRENT_BINARY_DIR}/test-output"
)
set_tests_properties(
  qr_code_regression
  PROPERTIES PASS_REGULAR_EXPRESSION "VALIDATION PASSED"
)
```
This test executes the `qrCodeOpencv` executable with `--no-display` and `--validate` flags. It expects the output to contain "VALIDATION PASSED" to consider the test successful.

Sources:
- [QRCode-OpenCV/CMakeLists.txt:33-44]()

## Dependencies and Setup

### Python

*   **Python**: 3.10+
*   **OpenCV**: 4.14.0 or 5.0.0 (`opencv-python>=4.14,<6`) [QRCode-OpenCV/requirements.txt:2]()
*   **NumPy**: (`numpy>=1.26,<3`) [QRCode-OpenCV/requirements.txt:1]()

For ZBar comparison:
*   **pyzbar**: (`pyzbar>=0.1.9,<1`) [QRCode-OpenCV/requirements-zbar.txt:2]()
*   Native ZBar library (system-dependent installation).

Installation steps:
```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
# For ZBar comparison:
python -m pip install -r requirements-zbar.txt
```

Sources:
- [QRCode-OpenCV/README.md:14-17]()
- [QRCode-OpenCV/README.md:31-33]()
- [QRCode-OpenCV/requirements.txt:1-2]()
- [QRCode-OpenCV/requirements-zbar.txt:1-2]()

### C++

*   **CMake**: 3.16+
*   **C++**: 17
*   **OpenCV**: 4.14.0 or 5.0.0 (components: `core`, `highgui`, `imgcodecs`, `imgproc`, `objdetect`) [QRCode-OpenCV/CMakeLists.txt:9-11]()

Build steps:
```bash
cmake -S . -B build -DCMAKE_BUILD_TYPE=Release
cmake --build build --parallel
./build/qrCodeOpencv --no-display --validate
```
For non-standard OpenCV installations, specify `OpenCV_DIR` during CMake configuration [QRCode-OpenCV/README.md:47-49]().

Sources:
- [QRCode-OpenCV/README.md:16-17]()
- [QRCode-OpenCV/README.md:40-42]()
- [QRCode-OpenCV/CMakeLists.txt:1-16]()

---

# Page: WeChat & Barcode Scanners

# WeChat & Barcode Scanners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt](WeChat-QRCode-Scanner-OpenCV/Cpp/CMakeLists.txt)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/README.md](WeChat-QRCode-Scanner-OpenCV/Cpp/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Cpp/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp](WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp)
- [WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py](WeChat-QRCode-Scanner-OpenCV/Python/QRCode-comparision.py)
- [WeChat-QRCode-Scanner-OpenCV/Python/README.md](WeChat-QRCode-Scanner-OpenCV/Python/README.md)
- [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb](WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb)
- [WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4](WeChat-QRCode-Scanner-OpenCV/Python/qRcode-sample.mp4)
- [WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt](WeChat-QRCode-Scanner-OpenCV/Python/requirements.txt)
- [WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg](WeChat-QRCode-Scanner-OpenCV/Python/sample-qrcode.jpg)
- [WeChat-QRCode-Scanner-OpenCV/README.md](WeChat-QRCode-Scanner-OpenCV/README.md)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp](barcode-QRcodeScanner/barcode-QRcodeScanner.cpp)
- [barcode-QRcodeScanner/barcode-QRcodeScanner.py](barcode-QRcodeScanner/barcode-QRcodeScanner.py)
- [barcode-QRcodeScanner/zbar-test.jpg](barcode-QRcodeScanner/zbar-test.jpg)

</details>



This page details the integration of the WeChat QR code scanner with OpenCV's `contrib` module and provides a comparison with ZBar-based barcode and QR code scanning. The purpose is to offer comprehensive solutions for QR and barcode detection and decoding, suitable for both experimental and production environments.

## WeChat QR Code Scanner

The WeChat QR code scanner is a CNN-based, high-performance, and lightweight library for QR code detection and decoding. It was contributed by the WeChat CV Team and released with OpenCV 4.5.2. This scanner is known for its robustness in various conditions, including zoomed, blurred, occluded, darkened, and rotated QR codes.

### Implementation Details

The WeChat QR code scanner leverages deep learning models for its functionality. It requires four model files: two for detection (`detect.prototxt`, `detect.caffemodel`) and two for super-resolution (`sr.prototxt`, `sr.caffemodel`). These models can be downloaded from the `WeChatCV/opencv_3rdparty` GitHub repository [WeChat-QRCode-Scanner-OpenCV/README.md:9-9]().

#### C++ Implementation

The C++ implementation uses the `cv::wechat_qrcode::WeChatQRCode` class.
The `wechatQRcodeReader.cpp` [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp]() demonstrates how to instantiate the detector and use it to detect and decode QR codes from an image.

**Key Functions:**
*   `cv::wechat_qrcode::WeChatQRCode::WeChatQRCode()`: Constructor to initialize the detector with paths to the model files [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp:29-33]().
*   `cv::wechat_qrcode::WeChatQRCode::detectAndDecode()`: Detects and decodes QR codes in an input image, returning decoded strings and bounding box points [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp:43-43]().

**Example Usage (C++):**
```cpp
// Instantiate WeChat QR Code detector.
Ptr<wechat_qrcode::WeChatQRCode> detector;
detector = makePtr<wechat_qrcode::WeChatQRCode>("../model/detect.prototxt", 
"../model/detect.caffemodel",
"../model/sr.prototxt", 
"../model/sr.caffemodel");

// Read image.
Mat img;
img = imread("sample-qrcode.jpg");

vector<Mat> points;
// Detect and decode.
auto res = detector->detectAndDecode(img, points);
```
Sources: [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp:28-43]()

#### Python Implementation

The Python implementation mirrors the C++ version, utilizing `cv2.wechat_qrcode_WeChatQRCode`. The `WeChat-qrcode-scanner.ipynb` [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb]() notebook provides an interactive example.

**Key Functions:**
*   `cv2.wechat_qrcode_WeChatQRCode()`: Initializes the detector with model paths [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:32-35]().
*   `detector.detectAndDecode()`: Performs detection and decoding, returning a list of decoded strings and bounding box points [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:39-39]().

**Example Usage (Python):**
```python
detector = cv2.wechat_qrcode_WeChatQRCode("../model/detect.prototxt",
    "../model/detect.caffemodel",
    "../model/sr.prototxt",
    "../model/sr.caffemodel")

img = cv2.imread('sample-qrcode.jpg')

res, points = detector.detectAndDecode(img)
```
Sources: [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:113-116](), [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:134-134](), [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:156-157]()

### WeChat QR Code Scanner Data Flow

The following diagram illustrates the data flow for the WeChat QR Code Scanner.

```mermaid
graph TD
    A[Input Image] --> B{Load Image};
    B --> C[cv::wechat_qrcode::WeChatQRCode Detector];
    C -- "detect.prototxt" --> D[CNN Model (Detection)];
    C -- "detect.caffemodel" --> D;
    C -- "sr.prototxt" --> E[CNN Model (Super-Resolution)];
    C -- "sr.caffemodel" --> E;
    C --> F{detectAndDecode()};
    F --> G[Decoded Data (Strings)];
    F --> H[Bounding Box Points (Mat/numpy.ndarray)];
    G --> I[Output Decoded Text];
    H --> J[Annotate Image];
    J --> K[Display/Save Annotated Image];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#f9f,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#f9f,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#f9f,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
```
**Diagram: WeChat QR Code Scanner Data Flow**
Sources: [WeChat-QRCode-Scanner-OpenCV/Cpp/wechatQRcodeReader.cpp:29-43](), [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:113-116](), [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:156-157]()

## Barcode and QR Code Scanning with OpenCV

This section covers the use of native OpenCV detectors for both QR codes and various retail barcodes (EAN-8, EAN-13, UPC-A, UPC-E). This approach is demonstrated in `barcode-QRcodeScanner.py` [barcode-QRcodeScanner/barcode-QRcodeScanner.py]() and `barcode-QRcodeScanner.cpp` [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp]().

### Core Components

Both Python and C++ implementations share a similar structure:
1.  **`CodeResult` Structure/Class**: A data structure to hold the decoded information, including `code_type`, `data`, and `points` (bounding box coordinates) [barcode-QRcodeScanner/barcode-QRcodeScanner.py:18-22](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:16-20]().
2.  **`_normalise_polygons` / `polygonsFromMat`**: Utility functions to convert the raw point data returned by OpenCV detectors into a consistent format (list of polygons) [barcode-QRcodeScanner/barcode-QRcodeScanner.py:25-32](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:22-37]().
3.  **`decode_qr_codes` / `decodeQrCodes`**: Functions to detect and decode QR codes using `cv2.QRCodeDetector` [barcode-QRcodeScanner/barcode-QRcodeScanner.py:35-56](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:39-65](). It attempts `detectAndDecodeMulti` first, then falls back to `detectAndDecode` for single codes.
4.  **`decode_barcodes` / `decodeBarcodes`**: Functions to detect and decode barcodes using `cv2.barcode.BarcodeDetector` [barcode-QRcodeScanner/barcode-QRcodeScanner.py:72-90](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:67-90](). This requires OpenCV 4.8+ or an `opencv-contrib-python` build that includes the barcode module [barcode-QRcodeScanner/barcode-QRcodeScanner.py:66-69]().
5.  **`annotate_codes` / `annotateCodes`**: Draws the detected bounding boxes and decoded text onto a copy of the input image [barcode-QRcodeScanner/barcode-QRcodeScanner.py:93-112](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:93-122]().

### Python Implementation

The `barcode-QRcodeScanner.py` script provides command-line arguments to control scanning behavior, output, and display options [barcode-QRcodeScanner/barcode-QRcodeScanner.py:127-151]().

**Key Functions:**
*   `scan_image()`: Orchestrates the decoding process, calling `decode_qr_codes()` and `decode_barcodes()` based on user arguments [barcode-QRcodeScanner/barcode-QRcodeScanner.py:115-123]().
*   `main()`: Parses arguments, loads the image, calls `scan_image()`, prints results, annotates the image, and optionally displays it [barcode-QRcodeScanner/barcode-QRcodeScanner.py:154-195]().

**Example Usage (Python):**
```python
# Decode QR codes
results = decode_qr_codes(image)

# Decode barcodes
results.extend(decode_barcodes(image))

# Annotate and display
annotated_image = annotate_codes(image, results)
cv2.imshow("Decoded codes", annotated_image)
```
Sources: [barcode-QRcodeScanner/barcode-QRcodeScanner.py:120-122](), [barcode-QRcodeScanner/barcode-QRcodeScanner.py:178-179](), [barcode-QRcodeScanner/barcode-QRcodeScanner.py:188-189]()

### C++ Implementation

The `barcode-QRcodeScanner.cpp` program offers similar functionality and command-line options to its Python counterpart [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:132-156]().

**Key Functions:**
*   `main()`: Handles argument parsing, image loading, calls `decodeQrCodes()` and `decodeBarcodes()`, prints results, annotates, and displays/saves the image [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:131-210]().

**Example Usage (C++):**
```cpp
// Decode QR codes
std::vector<CodeResult> results = decodeQrCodes(image);

// Decode barcodes
auto barcode_results = decodeBarcodes(image);
results.insert(results.end(), barcode_results.begin(), barcode_results.end());

// Annotate and display
cv::Mat annotated = annotateCodes(image, results);
cv::imshow("Decoded codes", annotated);
```
Sources: [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:176-184](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:192-192]()

### OpenCV Barcode and QR Code Scanner Data Flow

The following diagram illustrates the data flow for the OpenCV Barcode and QR Code Scanner.

```mermaid
graph TD
    A[Input Image] --> B{Load Image};
    B --> C{Scan QR Codes?};
    C -- Yes --> D[cv::QRCodeDetector];
    D --> E{detectAndDecodeMulti()};
    E --> F{detectAndDecode()};
    F --> G[QR Code Results];
    C -- No --> H[Skip QR Scan];

    B --> I{Scan Barcodes?};
    I -- Yes --> J[cv::barcode::BarcodeDetector];
    J --> K{detectAndDecodeWithType()};
    K --> L[Barcode Results];
    I -- No --> M[Skip Barcode Scan];

    G --> N[Combine Results];
    L --> N;
    N --> O[CodeResult List];
    O --> P{annotateCodes()};
    P --> Q[Annotated Image];
    Q --> R[Display/Save Annotated Image];

    style A fill:#ace,stroke:#333,stroke-width:2px;
    style B fill:#f9f,stroke:#333,stroke-width:2px;
    style C fill:#ace,stroke:#333,stroke-width:2px;
    style D fill:#f9f,stroke:#333,stroke-width:2px;
    style E fill:#ace,stroke:#333,stroke-width:2px;
    style F fill:#ace,stroke:#333,stroke-width:2px;
    style G fill:#f9f,stroke:#333,stroke-width:2px;
    style H fill:#ace,stroke:#333,stroke-width:2px;
    style I fill:#ace,stroke:#333,stroke-width:2px;
    style J fill:#f9f,stroke:#333,stroke-width:2px;
    style K fill:#ace,stroke:#333,stroke-width:2px;
    style L fill:#f9f,stroke:#333,stroke-width:2px;
    style M fill:#ace,stroke:#333,stroke-width:2px;
    style N fill:#f9f,stroke:#333,stroke-width:2px;
    style O fill:#ace,stroke:#333,stroke-width:2px;
    style P fill:#f9f,stroke:#333,stroke-width:2px;
    style Q fill:#ace,stroke:#333,stroke-width:2px;
    style R fill:#f9f,stroke:#333,stroke-width:2px;
```
**Diagram: OpenCV Barcode and QR Code Scanner Data Flow**
Sources: [barcode-QRcodeScanner/barcode-QRcodeScanner.py:115-123](), [barcode-QRcodeScanner/barcode-QRcodeScanner.py:35-56](), [barcode-QRcodeScanner/barcode-QRcodeScanner.py:72-90](), [barcode-QRcodeScanner/barcode-QRcodeScanner.py:93-112](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:176-184](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:39-65](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:67-90](), [barcode-QRcodeScanner/barcode-QRcodeScanner.cpp:93-122]()

## Comparison and Use Cases

The WeChat QR code scanner is particularly effective for challenging scenarios where QR codes might be degraded or difficult to detect by traditional methods due to its CNN-based approach. It excels in conditions like blur, occlusion, and rotation [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:190-195]().

For general-purpose barcode and QR code scanning, the native OpenCV `QRCodeDetector` and `barcode::BarcodeDetector` offer a robust solution. The `barcode-QRcodeScanner` examples provide a unified interface for both, making them suitable for applications requiring detection of multiple code types.

For production environments, the choice between WeChat's scanner and the native OpenCV detectors depends on the specific requirements:
*   **WeChat QR Code Scanner**: Ideal for applications demanding high accuracy and robustness in suboptimal image conditions, especially for QR codes.
*   **OpenCV Native Detectors**: Suitable for broader barcode support and scenarios where performance and ease of integration with standard OpenCV builds are priorities.

Sources: [WeChat-QRCode-Scanner-OpenCV/Python/WeChat-qrcode-scanner.ipynb:190-195]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [3D-LiDAR-Object-Detection/requirements.txt](3D-LiDAR-Object-Detection/requirements.txt)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md](A-Deep-Dive-into-Tensorflow-Model-Optimization/README.md)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb](A-Deep-Dive-into-Tensorflow-Model-Optimization/TensorFlow_Model_Optimization_Deeper_Dive_into_Model_Optimization.ipynb)
- [A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt](A-Deep-Dive-into-Tensorflow-Model-Optimization/requirements.txt)
- [Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb](Building MobileViT from Scratch in Keras 3/Keras3_MobileVIT_v1.ipynb)
- [Building MobileViT from Scratch in Keras 3/README.md](Building MobileViT from Scratch in Keras 3/README.md)
- [CameraCalibration/CMakeLists.txt](CameraCalibration/CMakeLists.txt)
- [CameraCalibration/README.md](CameraCalibration/README.md)
- [CameraCalibration/calibration_utils.hpp](CameraCalibration/calibration_utils.hpp)
- [CameraCalibration/calibration_utils.py](CameraCalibration/calibration_utils.py)
- [CameraCalibration/cameraCalibration.cpp](CameraCalibration/cameraCalibration.cpp)
- [CameraCalibration/cameraCalibration.py](CameraCalibration/cameraCalibration.py)
- [CameraCalibration/cameraCalibrationWithUndistortion.cpp](CameraCalibration/cameraCalibrationWithUndistortion.cpp)
- [CameraCalibration/cameraCalibrationWithUndistortion.py](CameraCalibration/cameraCalibrationWithUndistortion.py)
- [CameraCalibration/requirements.txt](CameraCalibration/requirements.txt)
- [CameraCalibration/tests/assert_cli_failure.cmake](CameraCalibration/tests/assert_cli_failure.cmake)
- [CameraCalibration/tests/run_undistortion_cli.cmake](CameraCalibration/tests/run_undistortion_cli.cmake)
- [CenterofBlob/README.md](CenterofBlob/README.md)
- [Colorization/.gitignore](Colorization/.gitignore)
- [Colorization/ASSET_ATTRIBUTION.md](Colorization/ASSET_ATTRIBUTION.md)
- [Colorization/CMakeLists.txt](Colorization/CMakeLists.txt)
- [Colorization/README.md](Colorization/README.md)
- [Colorization/colorization.hpp](Colorization/colorization.hpp)
- [Colorization/colorization.py](Colorization/colorization.py)
- [Colorization/colorizeImage.cpp](Colorization/colorizeImage.cpp)
- [Colorization/colorizeImage.py](Colorization/colorizeImage.py)
- [Colorization/colorizeVideo.cpp](Colorization/colorizeVideo.cpp)
- [Colorization/colorizeVideo.py](Colorization/colorizeVideo.py)
- [Colorization/export_onnx.py](Colorization/export_onnx.py)
- [Colorization/getModels.sh](Colorization/getModels.sh)
- [Contour-Detection-using-OpenCV/README.md](Contour-Detection-using-OpenCV/README.md)
- [Contour-Detection-using-OpenCV/cpp/channel_experiments/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/channel_experiments/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/channel_experiments/channel_experiments.cpp](Contour-Detection-using-OpenCV/cpp/channel_experiments/channel_experiments.cpp)
- [Contour-Detection-using-OpenCV/cpp/contour_approximations/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/contour_approximations/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/contour_approximations/contour_approx.cpp](Contour-Detection-using-OpenCV/cpp/contour_approximations/contour_approx.cpp)
- [Contour-Detection-using-OpenCV/cpp/contour_extraction/CMakeLists.txt](Contour-Detection-using-OpenCV/cpp/contour_extraction/CMakeLists.txt)
- [Contour-Detection-using-OpenCV/cpp/contour_extraction/contour_extraction.cpp](Contour-Detection-using-OpenCV/cpp/contour_extraction/contour_extraction.cpp)
- [Contour-Detection-using-OpenCV/python/channel_experiments/channel_experiments.py](Contour-Detection-using-OpenCV/python/channel_experiments/channel_experiments.py)
- [Contour-Detection-using-OpenCV/python/contour_approximations/contour_approx.py](Contour-Detection-using-OpenCV/python/contour_approximations/contour_approx.py)
- [Contour-Detection-using-OpenCV/python/contour_extraction/contour_extraction.py](Contour-Detection-using-OpenCV/python/contour_extraction/contour_extraction.py)
- [Contour-Detection-using-OpenCV/python/requirements.txt](Contour-Detection-using-OpenCV/python/requirements.txt)
- [ConvexHull/README.md](ConvexHull/README.md)
- [ConvexHull/example.cpp](ConvexHull/example.cpp)
- [ConvexHull/example.py](ConvexHull/example.py)
- [ConvexHull/sample.jpg](ConvexHull/sample.jpg)
- [Efficient-image-loading/requirements.txt](Efficient-image-loading/requirements.txt)
- [FaceAverage/CMakeLists.txt](FaceAverage/CMakeLists.txt)
- [FaceAverage/README.md](FaceAverage/README.md)
- [FaceAverage/faceAverage.cpp](FaceAverage/faceAverage.cpp)
- [FaceAverage/faceAverage.py](FaceAverage/faceAverage.py)
- [FaceAverage/readme-images/average-face-opencv-2026.jpg](FaceAverage/readme-images/average-face-opencv-2026.jpg)
- [FaceAverage/requirements.txt](FaceAverage/requirements.txt)
- [FaceAverage/test_face_average.py](FaceAverage/test_face_average.py)
- [GOTURN/README.md](GOTURN/README.md)
- [GOTURN/goturn.prototxt](GOTURN/goturn.prototxt)
- [GOTURN/goturnTracker.cpp](GOTURN/goturnTracker.cpp)
- [GOTURN/goturnTracker.py](GOTURN/goturnTracker.py)
- [HeadPose/CMakeLists.txt](HeadPose/CMakeLists.txt)
- [HeadPose/README.md](HeadPose/README.md)
- [HeadPose/headPose.cpp](HeadPose/headPose.cpp)
- [HeadPose/headPose.jpg](HeadPose/headPose.jpg)
- [HeadPose/headPose.py](HeadPose/headPose.py)
- [ImageAlignment/README.md](ImageAlignment/README.md)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_NumPy.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/IoU_PyTorch.ipynb)
- [Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md](Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md)
- [Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py](Intro-to-Generative-Adversarial-Network/Pytorch/gan_pytorch_fashion_mnist.py)
- [Intro-to-Generative-Adversarial-Network/readme.md](Intro-to-Generative-Adversarial-Network/readme.md)
- [Intro-to-Generative-Adversarial-Network/requirements.txt](Intro-to-Generative-Adversarial-Network/requirements.txt)
- [MultiObjectTracker/README.md](MultiObjectTracker/README.md)
- [ObjectDetection-YOLO/CMakeLists.txt](ObjectDetection-YOLO/CMakeLists.txt)
- [ObjectDetection-YOLO/LICENSE](ObjectDetection-YOLO/LICENSE)
- [ObjectDetection-YOLO/README.md](ObjectDetection-YOLO/README.md)
- [ObjectDetection-YOLO/bird.jpg](ObjectDetection-YOLO/bird.jpg)
- [ObjectDetection-YOLO/coco.names](ObjectDetection-YOLO/coco.names)
- [ObjectDetection-YOLO/getModels.sh](ObjectDetection-YOLO/getModels.sh)
- [ObjectDetection-YOLO/object_detection_yolo.py](ObjectDetection-YOLO/object_detection_yolo.py)
- [ObjectDetection-YOLO/run.mp4](ObjectDetection-YOLO/run.mp4)
- [ObjectDetection-YOLO/yolov3.cfg](ObjectDetection-YOLO/yolov3.cfg)
- [Optical-Character-Recognition-using-PaddleOCR/readme.md](Optical-Character-Recognition-using-PaddleOCR/readme.md)
- [PyTorch-Segmentation-torchvision/intro-seg.ipynb](PyTorch-Segmentation-torchvision/intro-seg.ipynb)
- [QRCode-OpenCV/.gitignore](QRCode-OpenCV/.gitignore)
- [QRCode-OpenCV/CMakeLists.txt](QRCode-OpenCV/CMakeLists.txt)
- [QRCode-OpenCV/README.md](QRCode-OpenCV/README.md)
- [QRCode-OpenCV/qrCodeOpencv.cpp](QRCode-OpenCV/qrCodeOpencv.cpp)
- [QRCode-OpenCV/qrCodeOpencv.py](QRCode-OpenCV/qrCodeOpencv.py)
- [QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg](QRCode-OpenCV/readme-images/qr-code-scanner-opencv-featured-2026.jpg)
- [QRCode-OpenCV/requirements-zbar.txt](QRCode-OpenCV/requirements-zbar.txt)
- [QRCode-OpenCV/requirements.txt](QRCode-OpenCV/requirements.txt)
- [QRCode-OpenCV/tests/test_qr_code.py](QRCode-OpenCV/tests/test_qr_code.py)
- [QRCode-OpenCV/zbar-opencv-comparison.py](QRCode-OpenCV/zbar-opencv-comparison.py)
- [README.md](README.md)
- [SVM-using-Python/README.md](SVM-using-Python/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/README.md)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/TensorFlow_Lite_Model_Optimization_for_On_Device_Machine_Learning.ipynb)
- [TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt](TensorFlow-Lite-Model-Optimization-for-On-Device-MachineLearning/requirements.txt)
- [Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md](Understanding-Multiple-Object-Tracking-using-DeepSORT/README.md)
- [VideoStabilization/.gitignore](VideoStabilization/.gitignore)
- [VideoStabilization/CMakeLists.txt](VideoStabilization/CMakeLists.txt)
- [VideoStabilization/README.md](VideoStabilization/README.md)
- [VideoStabilization/requirements.txt](VideoStabilization/requirements.txt)
- [VideoStabilization/tests/check_collision_guard.cmake](VideoStabilization/tests/check_collision_guard.cmake)
- [VideoStabilization/tests/test_video_stabilization.py](VideoStabilization/tests/test_video_stabilization.py)
- [VideoStabilization/video-stabilization-opencv-4-14-5.jpg](VideoStabilization/video-stabilization-opencv-4-14-5.jpg)
- [VideoStabilization/video.mp4](VideoStabilization/video.mp4)
- [VideoStabilization/video_stabilization.cpp](VideoStabilization/video_stabilization.cpp)
- [VideoStabilization/video_stabilization.py](VideoStabilization/video_stabilization.py)
- [centernet-with-tf-hub/README.md](centernet-with-tf-hub/README.md)
- [centernet-with-tf-hub/requirements.txt](centernet-with-tf-hub/requirements.txt)
- [gpu_arch_and_CUDA/README.md](gpu_arch_and_CUDA/README.md)
- [gpu_arch_and_CUDA/cuda_matmul.cu](gpu_arch_and_CUDA/cuda_matmul.cu)
- [tracking/CMakeLists.txt](tracking/CMakeLists.txt)
- [tracking/README.md](tracking/README.md)
- [tracking/download_models.py](tracking/download_models.py)
- [tracking/models/.gitignore](tracking/models/.gitignore)
- [tracking/models/README.md](tracking/models/README.md)
- [tracking/render_tracker_comparison.py](tracking/render_tracker_comparison.py)
- [tracking/tests/test_download_models.py](tracking/tests/test_download_models.py)
- [tracking/tests/test_render_tracker_comparison.py](tracking/tests/test_render_tracker_comparison.py)
- [tracking/tests/test_tracker.py](tracking/tests/test_tracker.py)
- [tracking/tracker.cpp](tracking/tracker.cpp)
- [tracking/tracker.py](tracking/tracker.py)
- [video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb](video-classification-and-human-activity-recognition/Introduction_to_Video_Classification_&_Human_Activity_Recognition (1).ipynb)
- [video-classification-and-human-activity-recognition/README.md](video-classification-and-human-activity-recognition/README.md)
- [video-classification-and-human-activity-recognition/requirements.txt](video-classification-and-human-activity-recognition/requirements.txt)
- [zoom-gestures/README.md](zoom-gestures/README.md)

</details>



This glossary provides detailed definitions and explanations of codebase-specific terms, jargon, abbreviations, and domain concepts essential for onboarding engineers working with the LearnOpenCV repository. Each term highlights relevant code pointers to guide readers to specific implementations or key functions/classes within the repository. The explanations emphasize architectural insights, data flow, and major class or function roles, supported by mermaid diagrams that bridge the natural language domain concepts and their code representations.

---

## 1. Affine Transform

**Definition:**  
An affine transform is a 2D geometric transformation that preserves points, straight lines, and planes. It combines translation, rotation, scaling, and shearing.

**Context in LearnOpenCV:**  
Affine transforms are used frequently in video stabilization to model inter-frame camera motion. For example, the `estimateAffinePartial2D` function computes partial affine transforms (translation, rotation, scaling but no shear).

**Key Implementation:**  
- In the Video Stabilization tutorial (`VideoStabilization/video_stabilization.py`), partial affine transforms are estimated between consecutive frames to compute camera motion.  
- Function `estimate_transforms()` reads frames, extracts Shi-Tomasi corners (`cv2.goodFeaturesToTrack`), tracks them with Lucas-Kanade optical flow (`cv2.calcOpticalFlowPyrLK`), and estimates affine transform matrices ([VideoStabilization/video_stabilization.py:112-159]()).

---

## 2. Bounding Box (`bbox`)

**Definition:**  
A bounding box is a rectangle defined by four coordinates `(x, y, width, height)` that tightly encloses an object of interest in an image or video frame.

**Relevance:**  
Widely used in object detection and tracking to specify the location and size of detected objects.

**Code References:**

- In the tracker module (`tracking/tracker.py`), bounding boxes serve as initial input for single-object tracking.  
- Parsing and validation of bounding box coordinates is done in `parse_bbox()` and `_checked_bbox()` ([tracking/tracker.py:165-216]()).

---

## 3. DeepSORT

**Definition:**  
DeepSORT is a popular multi-object tracking algorithm combining appearance feature extraction via deep learning with the SORT tracking framework.

**Usage in LearnOpenCV:**  
Featured in Multi-Object Tracking tutorials where DeepSORT improves tracking accuracy by associating embeddings with detected objects.

**Code References:**  
The repository contains implementations and integration examples that use DeepSORT for tracking. While exact file paths are not shown here, engineers can search for `DeepSORT` usage related to `MultiObjectTracker` or `Understanding-Multiple-Object-Tracking-using-DeepSORT`.

---

## 4. DNN Module (OpenCV Deep Neural Network)

**Definition:**  
The OpenCV DNN module allows loading and running deep learning models from frameworks like TensorFlow, PyTorch (via ONNX), and Caffe.

**Relevance:**  
Used across the repository for inference in detection, classification, tracking, segmentation, and pose estimation.

**Important Notes:**

- Model-backed trackers such as DaSiamRPN, NanoTrack, and VIT require the DNN module.  
- Parameters classes for these trackers specify model file paths ([tracking/tracker.py:21-140]()).  
- The trackers explicitly set `dnn.DNN_BACKEND_OPENCV` and `dnn.DNN_TARGET_CPU` for consistent inference ([tracking/tracker.py:118-127]()).

---

## 5. Intersection over Union (IoU)

**Definition:**  
IoU is a metric to quantify the overlap between two bounding boxes. It is the ratio of the area of the intersection divided by the area of the union of the boxes.

**Importance:**  
Used for evaluation in object detection and segmentation tasks.

**Code References:**

- Implementations for IoU using both NumPy and PyTorch are contained in the `Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation` directory.  
- Core calculation logic is found in notebook-style implementations ([Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation]()).

---

## 6. Moving Average Smoothing (for Video Stabilization)

**Definition:**  
A moving average filter smooths a sequence by averaging values within a fixed-size sliding window. This reduces high-frequency noise like jitter in video motion.

**Example:**  
In the Video Stabilization tutorial, camera trajectory parameters (translation and rotation) are smoothed independently using a defined radius.

**Core Functions:**  
- `moving_average(curve: np.ndarray, radius: int) -> np.ndarray`: Computes edge-padded moving average ([VideoStabilization/video_stabilization.py:39-59]()).  
- `smooth_trajectory(trajectory: np.ndarray, radius: int) -> np.ndarray`: Applies `moving_average` on each component of trajectory ([VideoStabilization/video_stabilization.py:62-74]()).

---

## 7. OpenCV QRCodeDetector

**Definition:**  
A class in OpenCV to detect, decode, and rectify QR codes in images.

**Usage in LearnOpenCV:**  
The QRCode-OpenCV tutorial demonstrates its usage in C++ and Python with parity.

**Key Points:**

- Detects quadrilateral corners of QR codes and rectifies them for decoding.  
- Includes comparison scripts with the ZBar library for QR/barcode detection.  
- Supports validation and output of annotated images ([QRCode-OpenCV/qrCodeOpencv.py and qrCodeOpencv.cpp]()).

---

## 8. Shi-Tomasi Corner Detection

**Definition:**  
An algorithm to find good features (corners) to track within an image.

**Role:**  
Vital for tracking-based video stabilization and motion estimation.

**Code Details:**  
- Used to find reliable features between consecutive frames for optical flow tracking ([VideoStabilization/video_stabilization.py:140-147]()).  
- Calls OpenCV's `cv2.goodFeaturesToTrack`.

---

## 9. Tracker APIs (OpenCV Single-Object Trackers)

**Overview:**  
OpenCV provides multiple single-object tracker algorithms.

**Classic Trackers:**  
- MIL, CSRT, KCF: Classic tracking algorithms that don't require external models ([tracking/tracker.py:19, 130-160]()).  

**Model-backed Trackers:**  
- DASIAMRPN, NANO, VIT: Neural network-based trackers requiring ONNX model files ([tracking/tracker.py:21-140]()).

**Creation and Initialization:**  
- `create_tracker(name: str, models_dir: Path) -> Any`: Creates and configures a tracker instance, handling model verification and backend setup ([tracking/tracker.py:130-162]()).  

---

## 10. Video Stabilization Pipeline

**Description:**  
The process to reduce camera shake in videos by analyzing inter-frame motion, smoothing it, and applying corrective affine transformations.

**Stages:**

- Load video frames ([VideoStabilization/video_stabilization.py:112-133]()).  
- Detect good features using Shi-Tomasi.  
- Estimate affine transforms for each adjacent frame pair.  
- Accumulate transforms to form the trajectory.  
- Smooth trajectory using moving average.  
- Calculate correction transforms and warp each frame.  
- Optionally crop and scale to hide black borders (`fix_border`) ([VideoStabilization/video_stabilization.py:77-89]()).

---

## 11. YOLO (You Only Look Once)

**Definition:**  
A family of real-time object detection architectures.

**OpenCV Implementation in LearnOpenCV:**  
- The repository contains code for YOLOv3 through YOLO26 object detection, supporting CPU and GPU backends.  
- Python and C++ examples demonstrate inference pipelines including non-maximum suppression for filtering overlapping bounding boxes ([ObjectDetection-YOLO/object_detection_yolo.py]()).

---

## Mermaid Diagrams

### Diagram 1: Natural Language to Code - Video Stabilization Pipeline

```mermaid
flowchart TD
    NL1["Natural Language: Input Video Frames"]
    NL2["Feature Detection (Shi-Tomasi)"]
    NL3["Optical Flow (Lucas-Kanade)"]
    NL4["Affine Transform Estimation"]
    NL5["Trajectory Smoothing (Moving Average)"]
    NL6["Frame Warping & Border Fix"]

    CE1["Code: VideoCapture.read()"]
    CE2["cv2.goodFeaturesToTrack()"]
    CE3["cv2.calcOpticalFlowPyrLK()"]
    CE4["cv2.estimateAffinePartial2D()"]
    CE5["moving_average() in video_stabilization.py"]
    CE6["cv2.warpAffine() + fix_border()"]

    NL1 --> NL2 --> NL3 --> NL4 --> NL5 --> NL6
    CE1 --> CE2 --> CE3 --> CE4 --> CE5 --> CE6
```
Sources: `VideoStabilization/video_stabilization.py:111-158, 39-74, 77-89`()

---

### Diagram 2: Natural Language to Code - Single Object Tracker Selection and Creation

```mermaid
flowchart TD
    NL["Natural Language: Choose Tracker by Name"]
    STEP1["Normalize Tracker Name"]
    STEP2["Check if Classic or Model-Backed"]
    STEP3["Verify Model Files if Needed"]
    STEP4["Create Tracker Instance"]
    STEP5["Configure DNN Backend for Model Trackers"]

    CE1["Function: _normalized_tracker_name()"]
    CE2["Constants: CLASSIC_TRACKER_NAMES, MODEL_TRACKER_FILES"]
    CE3["Function: _create_model_tracker()"]
    CE4["Function: _tracker_creator()"]
    CE5["Function: create_tracker()"]

    NL --> STEP1 --> STEP2 --> STEP3 --> STEP5 --> STEP4
    STEP1 --> CE1
    STEP2 --> CE2
    STEP3 --> CE3
    STEP4 --> CE4
    STEP1 --> CE5
```
Sources: `tracking/tracker.py:44-143`()

---

## Glossary Table Summary

| Term                      | Description                                                                                              | Example Location(s)                                      |
|---------------------------|----------------------------------------------------------------------------------------------------------|----------------------------------------------------------|
| Affine Transform          | 2D transform preserving lines, estimated per frame for motion compensation                              | VideoStabilization/video_stabilization.py:112-159        |
| Bounding Box (bbox)       | Rectangle specifying object location (x, y, width, height)                                             | tracking/tracker.py:165-216                               |
| DeepSORT                  | Multi-object tracker combining deep features and SORT algorithm                                        | MultiObjectTracker directories                             |
| DNN Module (OpenCV)       | Deep neural network inference backend                                                                  | tracking/tracker.py:21-140                                |
| Intersection over Union   | Metric for bounding box overlap (intersection/union)                                                   | Intersection-over-Union-IoU-in-Object-Detection directory |
| Moving Average            | Smoothing filter used on camera motion trajectories                                                    | VideoStabilization/video_stabilization.py:39-74          |
| QRCodeDetector            | OpenCV class for QR code detection and rectification                                                   | QRCode-OpenCV/qrCodeOpencv.*                              |
| Shi-Tomasi Corner Detection| Feature detection method for tracking                                                                | VideoStabilization/video_stabilization.py:140-147        |
| Tracker API               | OpenCV's single-object tracker interfaces including classic and model-backed trackers                  | tracking/tracker.py:19-160                                |
| Video Stabilization       | Pipeline to reduce video shake using affine transforms and smoothing                                   | VideoStabilization/video_stabilization.py                  |
| YOLO (You Only Look Once) | Real-time deep learning object detection architecture                                                  | ObjectDetection-YOLO/object_detection_yolo.py             |

---

This glossary aims to bridge your understanding from conceptual domain knowledge to concrete code implementations within the LearnOpenCV repository. For further exploration, please refer to the specific file sections indicated.

---

Sources:  
- `VideoStabilization/video_stabilization.py:1-160`  
- `tracking/tracker.py:1-180`  
- `Intersection-over-Union-IoU-in-Object-Detection-and-Segmentation/README.md`  
- `QRCode-OpenCV/qrCodeOpencv.py` and `qrCodeOpencv.cpp`  
- `ObjectDetection-YOLO/object_detection_yolo.py`