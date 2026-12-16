<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PaddleOCR · page 6 Deployment and Inference · fetched 2026-11-19 -->

# Deployment and Inference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tools/infer/predict_cls.py](tools/infer/predict_cls.py)
- [tools/infer/predict_det.py](tools/infer/predict_det.py)
- [tools/infer/predict_rec.py](tools/infer/predict_rec.py)
- [tools/infer/predict_system.py](tools/infer/predict_system.py)
- [tools/infer/utility.py](tools/infer/utility.py)

</details>



This document describes the deployment and inference capabilities of PaddleOCR, covering how models are loaded, executed, and optimized for production environments. The inference system supports multiple deployment options ranging from simple Python scripts to high-performance C++ executables and containerized services.

**Scope**: This page focuses on model inference (prediction) after models have been trained and exported. For information about model training, see page 4. For pipeline-level usage patterns, see page 2. For specific hardware platform configurations, see page 8.

## Deployment Options at a Glance

PaddleOCR supports several deployment paths, providing flexibility across different hardware and software stacks. Starting with version 3.5, a unified inference engine configuration mechanism has been introduced.

| Option | Reference Page | Key Entry Point |
|--------|---------------|-----------------|
| Python Inference | [Python Inference System](#6.1) | `tools/infer/predict_system.py` |
| High-Performance Inference | [High-Performance Inference](#6.2) | `tools/infer/utility.py` |
| C++ Inference | [C++ Inference and Build System](#6.3) | `deploy/cpp_infer/` |
| Service Deployment | [Service Deployment](#6.4) | `paddlex --serve` |
| Parallel / Multi-Device | [Parallel and Multi-Device Inference](#6.5) | `tools/infer/predict_system.py:main` |
| Mobile / Edge | [Mobile and Edge Deployment](#6.6) | `deploy/lite/` |

Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:48-61]()

## 6.1 Python Inference System

The Python inference system provides the foundation for running PaddleOCR models through a unified API. The system consists of predictor classes for individual tasks (detection, recognition, classification) and orchestration classes that combine these components into complete pipelines.

Diagram: Inference System Architecture and Code Entity Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Sys["OCR System Pipeline"]
        NS_Det["Text Detector"]
        NS_Rec["Text Recognizer"]
        NS_Cls["Text Classifier"]
    end
    
    subgraph "CodeEntitySpace"
        CE_Sys["tools/infer/predict_system.py:TextSystem"]
        CE_Det["tools/infer/predict_det.py:TextDetector"]
        CE_Rec["tools/infer/predict_rec.py:TextRecognizer"]
        CE_Cls["tools/infer/predict_cls.py:TextClassifier"]
        CE_Util["tools/infer/utility.py:create_predictor"]
    end
    
    NS_Sys --> CE_Sys
    NS_Det --> CE_Det
    NS_Rec --> CE_Rec
    NS_Cls --> CE_Cls
    
    CE_Sys --> CE_Det
    CE_Sys --> CE_Rec
    CE_Sys --> CE_Cls
    CE_Det --> CE_Util
    CE_Rec --> CE_Util
    CE_Cls --> CE_Util
```
Sources: [tools/infer/predict_det.py:36-153](), [tools/infer/predict_rec.py:39-181](), [tools/infer/predict_system.py:48-61](), [tools/infer/predict_cls.py:38-64](), [tools/infer/utility.py:38-160]()

The `TextSystem` class ([tools/infer/predict_system.py:48-61]()) orchestrates the complete OCR pipeline. Its `__call__` method ([tools/infer/predict_system.py:76-157]()) runs the detector, crops text regions using `get_rotate_crop_image` ([tools/infer/predict_system.py:129]()) or `get_minarea_rect_crop` ([tools/infer/predict_system.py:131]()), optionally executes the angle classifier [tools/infer/predict_cls.py:38](), and runs the text recognizer [tools/infer/predict_rec.py:39]().

For details, see [Python Inference System](#6.1).

Sources: [tools/infer/predict_system.py:48-158](), [tools/infer/predict_det.py:36-153](), [tools/infer/predict_rec.py:39-181](), [tools/infer/predict_cls.py:38-64]()

## 6.2 High-Performance Inference

High-performance inference (HPI) leverages hardware-accelerated backends like TensorRT, OpenVINO, and ONNX Runtime. Command-line parameters initialized in `tools/infer/utility.py:init_args` ([tools/infer/utility.py:38-160]()) control execution flags such as `--use_tensorrt`, `--precision`, and `--enable_mkldnn`.

Diagram: High-Performance and Multi-Device Execution Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NLS_HPI["High-Performance Inference"]
        NLS_MP["Multi-Process Distribution"]
    end
    
    subgraph "CodeEntitySpace"
        CES_UtilArgs["tools/infer/utility.py:init_args"]
        CES_Pred["tools/infer/utility.py:create_predictor"]
        CES_SysMain["tools/infer/predict_system.py:main"]
    end
    
    NLS_HPI --> CES_UtilArgs
    NLS_HPI --> CES_Pred
    NLS_MP --> CES_SysMain
```
Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:185-190]()

For details on TensorRT, dynamic shapes, and CPU MKL-DNN optimization, see [High-Performance Inference](#6.2).

Sources: [tools/infer/utility.py:38-160](), [tools/infer/predict_system.py:185-190]()

## 6.3 C++ Inference and Build System

The C++ deployment path provides standalone executables with minimal dependencies for production environments. It utilizes a CMake-based build system located under `deploy/cpp_infer/` to manage dependencies like Paddle Inference, OpenCV, and MKL.

The build configuration supports GPU (`WITH_GPU`) and MKL (`WITH_MKL`) flags, compiling against the Paddle C++ inference library headers (`paddle_inference_api.h`) to produce the `ppocr` binary.

For details on the C++ build process and executable usage, see [C++ Inference and Build System](#6.3).

Sources: [tools/infer/utility.py:24]()

## 6.4 Service Deployment

PaddleOCR supports service-based deployment for high-stability production requirements. This includes HTTP API services via PaddleX or high-performance serving backends like Triton.

Configuration parameters like `use_pdserving` ([tools/infer/utility.py:135]()) enable specialized inference modes. Service deployment often utilizes Docker containers to ensure environment consistency and multi-language client SDK integration.

For details on Docker deployment and production API patterns, see [Service Deployment](#6.4).

Sources: [tools/infer/utility.py:135]()

## 6.5 Parallel and Multi-Device Inference

PaddleOCR supports parallel inference to increase throughput by distributing tasks across multiple processes or devices.

`tools/infer/predict_system.py` exposes multi-process execution via CLI flags. When `--use_mp=True` ([tools/infer/utility.py:149]()), the `main` entry point divides the `image_file_list` based on the `process_id` and `total_process_num` ([tools/infer/predict_system.py:186-187]()).

For details on task queue management and multi-GPU distribution, see [Parallel and Multi-Device Inference](#6.5).

Sources: [tools/infer/predict_system.py:185-188](), [tools/infer/utility.py:149-151]()

## 6.6 Mobile and Edge Deployment

On-device deployment is supported via Paddle-Lite and ONNX Runtime-based SDKs. Models are converted to specialized formats to optimize for ARM architectures and edge hardware.

Mobile deployment involves specialized orchestration of detection, classification, and recognition models. Optimized mobile variants include `PP-OCRv5_mobile_det` ([tools/infer/predict_det.py:42]()) and `PP-OCRv5_mobile_rec` ([tools/infer/predict_rec.py:45]()), alongside ONNX Runtime Android SDK integrations (`ppocr-android`).

For details on Paddle-Lite integration and mobile pipeline implementation, see [Mobile and Edge Deployment](#6.6).

Sources: [tools/infer/predict_det.py:42](), [tools/infer/predict_rec.py:45-52]()

---

