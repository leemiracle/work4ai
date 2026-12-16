<!-- source: DeepWiki mcp.deepwiki.com · repo OAID/Tengine · page 5 Examples · fetched 2026-11-17 -->

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/tm_crnn.cpp](examples/tm_crnn.cpp)
- [examples/tm_efficientdet.c](examples/tm_efficientdet.c)
- [examples/tm_yolov3.cpp](examples/tm_yolov3.cpp)
- [examples/tm_yolov3_tiny.cpp](examples/tm_yolov3_tiny.cpp)
- [examples/tm_yolov3_tiny_uint8.cpp](examples/tm_yolov3_tiny_uint8.cpp)
- [examples/tm_yolov3_uint8.cpp](examples/tm_yolov3_uint8.cpp)
- [examples/tm_yolov4.cpp](examples/tm_yolov4.cpp)
- [examples/tm_yolov4_tiny.cpp](examples/tm_yolov4_tiny.cpp)
- [examples/tm_yolov4_tiny_timvx.cpp](examples/tm_yolov4_tiny_timvx.cpp)
- [examples/tm_yolov4_tiny_uint8.cpp](examples/tm_yolov4_tiny_uint8.cpp)
- [examples/tm_yolov4_uint8.cpp](examples/tm_yolov4_uint8.cpp)
- [source/device/tim-vx/op/timvx_mish.cc](source/device/tim-vx/op/timvx_mish.cc)
- [source/device/tim-vx/op/timvx_slice.cc](source/device/tim-vx/op/timvx_slice.cc)

</details>



This page provides an overview of the example applications included in the Tengine framework. These examples demonstrate how to use Tengine's API for various computer vision and deep learning tasks on different hardware backends.

## Purpose and Scope

The Tengine examples serve multiple purposes:
- Demonstrate the correct API usage for building Tengine applications
- Provide ready-to-use implementations for common deep learning tasks
- Show how to leverage different hardware backends (CPU, GPU, NPU)
- Illustrate techniques for optimized inference (FP32, INT8, UINT8 quantization)

For information about model conversion tools, see [Model Conversion](#3). For quantization techniques, see [Quantization](#4).

## Example Categories Overview

The Tengine framework includes examples for various AI tasks, organized into the following categories:

```mermaid
flowchart TD
    A["Tengine Examples"] --> B["Classification"]
    A --> C["Object Detection"]
    A --> D["Face Analysis"]
    A --> E["Pose Estimation"]
    A --> F["OCR/Text Recognition"]
    A --> G["Segmentation"]
    A --> H["Hardware-specific Examples"]
    
    C --> C1["YOLO Family"]
    C --> C2["MobileNet SSD"]
    C --> C3["EfficientDet"]
    C --> C4["NanoDet"]
    
    D --> D1["RetinaFace"]
    D --> D2["UltraFace"]
    D --> D3["Landmark"]
    D --> D4["MobileFaceNet"]
    
    H --> H1["TIM-VX (NPU)"]
    H --> H2["TensorRT (NVIDIA)"]
    H --> H3["ACL (ARM)"]
    H --> H4["Vulkan"]
    H --> H5["OpenCL"]
```

Sources: [examples/CMakeLists.txt:21-101](). [examples/CMakeLists.txt:108-164]()

## Common Example Workflow

All examples follow a similar workflow pattern for inference, with minor variations based on the specific task and model architecture.

```mermaid
sequenceDiagram
    participant App as "Example Application"
    participant API as "Tengine API"
    participant Graph as "Inference Graph"
    participant Backend as "Hardware Backend"
    
    App->>App: Parse command line arguments
    App->>API: init_tengine()
    Note over App,API: Initialize the framework
    
    App->>API: create_graph(model_file)
    Note over App,API: Load model from .tmfile
    
    App->>API: get_graph_input_tensor(graph, 0, 0)
    App->>API: set_tensor_shape(input_tensor, dims, 4)
    App->>API: set_tensor_buffer(input_tensor, input_data, size)
    Note over App,API: Prepare input tensor
    
    App->>App: Preprocess image data
    Note over App: Convert image to the required format
    
    App->>API: prerun_graph_multithread(graph, options)
    Note over API,Graph: Set up execution resources
    
    App->>API: run_graph(graph, 1)
    API->>Graph: Execute model inference
    Graph->>Backend: Dispatch operations
    Backend->>Graph: Return results
    
    App->>API: get_graph_output_tensor(graph, idx, 0)
    Note over App,API: Retrieve output tensor
    
    App->>App: Postprocess results
    Note over App: Task-specific processing (NMS, etc.)
    
    App->>App: Visualize or output results
    
    App->>API: postrun_graph(graph)
    App->>API: destroy_graph(graph)
    App->>API: release_tengine()
    Note over App,API: Clean up resources
```

Sources: [examples/tm_yolov4_tiny.cpp:298-503](), [examples/tm_classification.c:116-270]()

## Key Example Applications

### Classification Examples

Classification examples demonstrate how to identify the main subject in an image using pre-trained networks like ResNet, MobileNet, and others.

| Example File | Description | Precision Variants |
|--------------|-------------|-------------------|
| tm_classification.c | Basic image classification | FP32 |
| tm_classification_int8.c | Quantized classification | INT8 |
| tm_classification_uint8.c | Quantized classification | UINT8 |
| tm_classification_fp16.c | Half-precision classification | FP16 |
| cpp_tm_classification.cpp | C++ API example | FP32 |

Sources: [examples/CMakeLists.txt:52-59](), [examples/CMakeLists.txt:104-105]()

### Object Detection Examples

Object detection examples show how to detect and localize multiple objects in an image with bounding boxes.

#### YOLO Family

The YOLO (You Only Look Once) family models are popular for real-time object detection.

| Example File | Model Variant | Precision | Hardware-specific Versions |
|--------------|---------------|-----------|---------------------------|
| tm_yolov3.cpp | YOLOv3 | FP32 | OpenCL |
| tm_yolov3_tiny.cpp | YOLOv3-Tiny | FP32, INT8, UINT8 | OpenDLA, TIM-VX |
| tm_yolov4.cpp | YOLOv4 | FP32, UINT8 | - |
| tm_yolov4_tiny.cpp | YOLOv4-Tiny | FP32, UINT8 | TIM-VX |
| tm_yolov5.cpp | YOLOv5 | FP32 | TIM-VX |
| tm_yolox.cpp | YOLOX | FP32, INT8 | OpenDLA, TIM-VX |

Below is a common workflow used in YOLO examples:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess\nResize to 416x416\nNormalize"]
    B --> C["Run Inference\nYOLO Network"]
    C --> D["Feature Maps\n(multiple scales)"]
    D --> E["Generate Proposals\nfrom Feature Maps"]
    E --> F["Apply NMS\n(Non-Maximum Suppression)"]
    F --> G["Draw Bounding Boxes\nwith Class Labels"]
    
    subgraph "Generate_Proposals"
        E1["For each grid cell"] --> E2["For each anchor"]
        E2 --> E3["Calculate confidence scores"]
        E3 --> E4["Filter by threshold"]
        E4 --> E5["Decode box coordinates"]
    end
    
    subgraph "NMS"
        F1["Sort boxes by confidence"] --> F2["Keep highest score box"]
        F2 --> F3["Remove overlapping boxes\nwith IoU > threshold"]
        F3 --> F4["Repeat until no boxes left"]
    end
```

Sources: [examples/tm_yolov4_tiny.cpp:137-296](), [examples/tm_yolov3.cpp:136-297]()

#### Other Object Detectors

| Example File | Model | Features |
|--------------|-------|----------|
| tm_efficientdet.c | EfficientDet | Balanced accuracy/speed |
| tm_mobilenet_ssd.c | MobileNet SSD | Lightweight CNN-based detector |
| tm_nanodet_m.cpp | NanoDet | Lightweight anchor-free detector |
| tm_picodet.cpp | PicoDet | Mobile-friendly detector |

Sources: [examples/tm_efficientdet.c:138-246](), [examples/CMakeLists.txt:59-70]()

### Segmentation Examples

Segmentation examples demonstrate pixel-level classification for tasks like semantic segmentation and instance segmentation.

| Example File | Model | Task Type |
|--------------|-------|-----------|
| tm_unet.cpp | UNet | Medical image segmentation |
| tm_segformer.cpp | SegFormer | Semantic segmentation |
| tm_seghuman.cpp | Human segmentation | Portrait segmentation |
| tm_solov2.cpp | SOLOv2 | Instance segmentation |
| tm_yolact.cpp | YOLACT | Instance segmentation |

Sources: [examples/CMakeLists.txt:147-148](), [examples/CMakeLists.txt:155-157]()

### Face Analysis Examples

Examples for face detection, recognition, and facial landmark detection.

| Example File | Description |
|--------------|-------------|
| tm_retinaface.cpp | Face detection with RetinaFace |
| tm_landmark.cpp | Facial landmark detection |
| tm_ultraface.cpp | Lightweight face detection |
| tm_mobilefacenet.cpp | Face recognition with MobileFaceNet |
| tm_scrfd.cpp | Face detection with SCRFD |

Sources: [examples/CMakeLists.txt:64-68](), [examples/CMakeLists.txt:154]()

### Pose Estimation Examples

Examples demonstrating human pose and hand pose estimation.

| Example File | Model | Description |
|--------------|-------|-------------|
| tm_openpose.cpp | OpenPose | Multi-person pose estimation |
| tm_alphapose.cpp | AlphaPose | Top-down pose estimation |
| tm_hrnet.cpp | HRNet | High-resolution network for pose |
| tm_movenet.cpp | MoveNet | Single-person pose tracking |
| tm_handpose.cpp | HandPose | Hand keypoint detection |

Sources: [examples/CMakeLists.txt:130-161]()

### OCR and Text Recognition Examples

Examples for optical character recognition and text detection.

| Example File | Description |
|--------------|-------------|
| tm_crnn.cpp | Convolutional Recurrent Neural Network for text recognition |

Example workflow for CRNN text recognition:

```mermaid
flowchart LR
    A["Input Image"] --> B["Preprocess\nResize to 32x277"]
    B --> C["CRNN Inference"]
    C --> D["Output Tensor\n70x5530 scores"]
    D --> E["Process_CRNN_Result\nDecoding"]
    E --> F["Character Sequence"]
    
    subgraph "CRNN_Architecture"
        C1["Convolutional\nFeature Extraction"] --> C2["Recurrent Network\n(BiLSTM)"]
        C2 --> C3["Transcription\nLayer (CTC)"]
    end
```

Sources: [examples/tm_crnn.cpp:92-136]()

## Hardware Backend Examples

Tengine supports various hardware backends for accelerated inference. Each backend has specific examples demonstrating its usage.

| Backend | Example Files | Hardware Target |
|---------|---------------|-----------------|
| TIM-VX | tm_classification_timvx.c, tm_yolov5s_timvx.cpp | VeriSilicon NPUs |
| TensorRT | tm_classification_trt.cpp, tm_scrfd_trt_fp16.cpp | NVIDIA GPUs |
| ACL | tm_classification_acl.c, tm_mobilenet_ssd_acl.c | ARM Compute Library |
| CUDA | tm_classification_cuda.cpp | NVIDIA GPUs |
| Vulkan | tm_classification_vulkan.c | Cross-platform GPUs |
| OpenDLA | tm_classification_opendla.c | NVIDIA Jetson Xavier |

The backend-specific examples follow the same general workflow but include backend-specific initialization code:

```mermaid
flowchart TD
    A["Initialize Tengine"] --> B["Create Specific Backend Context"]
    B --> C["Set Context Device"]
    C --> D["Create Graph with Backend Context"]
    D --> E["Standard Inference Pipeline"]
    
    subgraph "Backend_Context_Creation"
        B1["TIM-VX: create_context('timvx', 1)"] 
        B2["TensorRT: create_context('tensorrt', 1)"]
        B3["ACL: create_context('acl', 1)"]
        B4["CUDA: create_context('cuda', 1)"]
        B5["Vulkan: create_context('vulkan', 1)"]
    end
```

Sources: [examples/tm_yolov4_tiny_timvx.cpp:376-401](), [examples/CMakeLists.txt:74-101]()

## Quantization Examples

Tengine provides examples with different quantization precision to demonstrate the trade-offs between performance and accuracy.

| Precision | Example | Description |
|-----------|---------|-------------|
| FP32 | tm_classification.c | Full precision floating point |
| FP16 | tm_classification_fp16.c | Half precision floating point (ARM-specific) |
| INT8 | tm_classification_int8.c | 8-bit integer quantization |
| UINT8 | tm_classification_uint8.c | Unsigned 8-bit integer quantization |

The quantized examples include additional steps for data preparation:

```mermaid
flowchart TD
    A["Input Image"] --> B["Preprocess Image"]
    B --> C["Quantize Input Data"]
    C --> D["Run Inference"]
    D --> E["Dequantize Output Data"]
    E --> F["Post-process Results"]
    
    subgraph "Quantization_Process"
        C1["Get Quantization Parameters\n(scale, zero_point)"] --> C2["Apply Quantization Formula:\nuint8 = round(fp32/scale) + zero_point"]
        C2 --> C3["Clip to Range [0,255]"]
    end
    
    subgraph "Dequantization_Process"
        E1["Get Quantization Parameters\nfor Output Tensor"] --> E2["Apply Dequantization Formula:\nfp32 = (uint8 - zero_point) * scale"]
    end
```

Sources: [examples/tm_yolov4_tiny_uint8.cpp:137-175](), [examples/tm_yolov4_tiny_uint8.cpp:450-487]()

## Running Examples

All examples follow a similar command-line interface:

```
./tm_<model_name> -m <model_file> -i <image_file> [-r repeat_count] [-t thread_count]
```

Additional options may exist for specific examples. The examples are built using CMake and can be enabled or disabled based on dependencies.

Sources: [examples/tm_yolov4_tiny.cpp:290-306](), [examples/tm_crnn.cpp:138-142]()

## Example Code Structure

The typical structure of a Tengine example includes the following components:

1. **Header and include files** - Common headers and Tengine API
2. **Utility structures and functions** - Task-specific helper functions
3. **Input data preparation** - Image loading and preprocessing
4. **Tengine initialization and model loading**
5. **Input tensor setup**
6. **Model execution**
7. **Output processing** - Task-specific post-processing
8. **Visualization** - Display or save results
9. **Resource cleanup**

This structure can be seen across all examples, with variations specific to the task and model being demonstrated.

Sources: [examples/tm_yolov4_tiny.cpp:298-504](), [examples/tm_efficientdet.c:297-334]()

---

