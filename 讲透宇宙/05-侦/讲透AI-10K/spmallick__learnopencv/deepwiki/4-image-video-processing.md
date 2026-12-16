<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 4 Image & Video Processing · fetched 2026-11-19 -->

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

