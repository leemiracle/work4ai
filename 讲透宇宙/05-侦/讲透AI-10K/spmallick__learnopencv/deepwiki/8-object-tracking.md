<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 8 Object Tracking · fetched 2026-11-19 -->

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

