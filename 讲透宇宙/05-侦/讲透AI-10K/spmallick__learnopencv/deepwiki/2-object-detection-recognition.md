<!-- source: DeepWiki mcp.deepwiki.com · repo spmallick/learnopencv · page 2 Object Detection & Recognition · fetched 2026-11-19 -->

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

