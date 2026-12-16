<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/yolov3 · page 3 Inference and Detection · fetched 2026-11-19 -->

# Inference and Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [benchmarks.py](benchmarks.py)
- [classify/predict.py](classify/predict.py)
- [classify/val.py](classify/val.py)
- [detect.py](detect.py)
- [hubconf.py](hubconf.py)
- [segment/predict.py](segment/predict.py)
- [utils/segment/dataloaders.py](utils/segment/dataloaders.py)
- [val.py](val.py)

</details>



## Purpose and Scope

This document describes the inference and detection capabilities of the YOLOv3 framework, focusing on how to use trained models for object detection across various input sources. It covers the detection pipeline, configuration options, and integration with different model formats. For information about training YOLOv3 models, see [Training System](#2), and for model architecture details, see [Model Architecture](#4).

## Inference Pipeline Overview

The YOLOv3 inference pipeline transforms input data (images, videos, streams) into predictions through a series of stages:

```mermaid
flowchart LR
    subgraph "Input Sources"
        image["Images"]
        video["Videos"]
        webcam["Webcams"]
        stream["Streams"]
        screen["Screenshots"]
    end

    subgraph "Preprocessing"
        load["Load Data<br>LoadImages/LoadStreams"]
        resize["Resize & Normalize<br>letterbox()"]
    end

    subgraph "Inference"
        model["Model Forward Pass<br>DetectMultiBackend"]
        nms["Non-Max Suppression<br>non_max_suppression()"]
    end

    subgraph "Postprocessing"
        scale["Scale Boxes<br>scale_boxes()"]
        annotate["Annotate Results<br>Annotator"]
    end

    subgraph "Output"
        visual["Visualizations"]
        textout["Text Results"]
        save["Saved Media"]
    end

    image --> load
    video --> load
    webcam --> load
    stream --> load
    screen --> load
    
    load --> resize
    resize --> model
    model --> nms
    nms --> scale
    scale --> annotate
    annotate --> visual
    annotate --> textout
    annotate --> save
```

Sources: [detect.py:67-286]()

## Running Inference with `detect.py`

The primary entry point for running inference with YOLOv3 is the `detect.py` script, which provides a flexible command-line interface for detection tasks.

### Basic Usage

```
python detect.py --weights yolov3.pt --source path/to/image.jpg
```

The script supports various input sources and model formats, allowing for versatile deployment.

### Supported Input Sources

YOLOv3 can process various input types:

| Source Type | Description | Example Usage |
|-------------|-------------|---------------|
| Images | Single image files | `--source img.jpg` |
| Videos | Video files | `--source vid.mp4` |
| Directories | Folder of images | `--source path/` |
| Webcams | Connected cameras | `--source 0` |
| Screenshots | Screen capture | `--source screen` |
| Streams | RTSP, RTMP, HTTP | `--source rtsp://example.com/stream` |
| YouTube | YouTube links | `--source https://youtu.be/example` |
| Text Files | List of image paths | `--source list.txt` |
| Glob Patterns | Pattern matching | `--source 'path/*.jpg'` |

Sources: [detect.py:3-15]()

### Supported Model Formats

YOLOv3 supports multiple model formats for inference:

| Format | File Extension | Command |
|--------|----------------|---------|
| PyTorch | `.pt` | `--weights yolov3.pt` |
| TorchScript | `.torchscript` | `--weights yolov3.torchscript` |
| ONNX | `.onnx` | `--weights yolov3.onnx` |
| OpenVINO | `_openvino_model` | `--weights yolov3_openvino_model` |
| TensorRT | `.engine` | `--weights yolov3.engine` |
| CoreML | `.mlmodel` | `--weights yolov3.mlmodel` |
| TensorFlow SavedModel | `_saved_model` | `--weights yolov3_saved_model` |
| TensorFlow GraphDef | `.pb` | `--weights yolov3.pb` |
| TensorFlow Lite | `.tflite` | `--weights yolov3.tflite` |
| TensorFlow Edge TPU | `_edgetpu.tflite` | `--weights yolov3_edgetpu.tflite` |
| PaddlePaddle | `_paddle_model` | `--weights yolov3_paddle_model` |

Sources: [detect.py:17-28]()

### Key Configuration Options

The detection script provides numerous configuration options:

```mermaid
graph TD
    subgraph "Detection Options"
        conf["Confidence Threshold<br>--conf-thres"]
        iou["IOU Threshold<br>--iou-thres"]
        classes["Class Filtering<br>--classes"]
        agn["Class-Agnostic NMS<br>--agnostic-nms"]
        max["Maximum Detections<br>--max-det"]
    end

    subgraph "Input Configuration"
        weights["Model Path<br>--weights"]
        source["Input Source<br>--source"]
        img["Inference Size<br>--imgsz"]
        vid["Video Stride<br>--vid-stride"]
    end

    subgraph "Output Configuration"
        project["Save Directory<br>--project"]
        name["Run Name<br>--name"]
        view["Show Results<br>--view-img"]
        save_txt["Save Text<br>--save-txt"]
        save_conf["Save Confidence<br>--save-conf"]
        save_crop["Save Crops<br>--save-crop"]
        hide_labels["Hide Labels<br>--hide-labels"]
        hide_conf["Hide Confidence<br>--hide-conf"]
        line["Line Thickness<br>--line-thickness"]
    end

    subgraph "Hardware Options"
        device["Device Selection<br>--device"]
        half["Half Precision<br>--half"]
        dnn["OpenCV DNN<br>--dnn"]
    end
```

Sources: [detect.py:330-362](), [detect.py:68-96]()

## Detection Process Flow

The following diagram illustrates the internal flow of the detection process:

```mermaid
sequenceDiagram
    participant User
    participant Main as main()
    participant Parser as parse_opt()
    participant Runner as run()
    participant DataLoader as LoadImages/LoadStreams
    participant Model as DetectMultiBackend
    participant NMS as non_max_suppression()
    participant Output as Annotator/save_results

    User->>Main: python detect.py [options]
    Main->>Parser: Parse command-line args
    Parser->>Main: Return options
    Main->>Runner: Execute run(**vars(opt))
    Runner->>+DataLoader: Create dataloader
    DataLoader->>Runner: Return dataset
    Runner->>+Model: Load model & warmup
    
    loop For each batch of images
        Runner->>DataLoader: Get next batch
        DataLoader->>Runner: Return images, paths
        Runner->>Model: Forward pass (inference)
        Model->>Runner: Return predictions
        Runner->>NMS: Apply non_max_suppression
        NMS->>Runner: Return filtered detections
        
        loop For each detection
            Runner->>Runner: Scale bounding boxes
            Runner->>Output: Annotate results
            alt save_txt=True
                Runner->>Output: Save to text file
            end
            alt save_img=True
                Runner->>Output: Save annotated image/video
            end
            alt view_img=True
                Output->>User: Display results
            end
        end
    end
    
    Runner->>User: Print summary statistics
```

Sources: [detect.py:67-286](), [detect.py:366-416]()

## Key Components of the Detection System

### Model Loading with `DetectMultiBackend`

The `DetectMultiBackend` class provides a unified interface for loading models in different formats:

```mermaid
graph TD
    subgraph "DetectMultiBackend"
        load["Initialize Model"]
        pt["PyTorch Models"]
        jit["TorchScript Models"]
        onnx["ONNX Models"]
        xml["OpenVINO Models"]
        engine["TensorRT Engines"]
        coreml["CoreML Models"]
        pb["TensorFlow Models"]
        tflite["TF Lite Models"]
        paddle["PaddlePaddle Models"]
    end

    load --> pt
    load --> jit
    load --> onnx
    load --> xml
    load --> engine
    load --> coreml
    load --> pb
    load --> tflite
    load --> paddle

    pt --> warmup["Model Warmup"]
    jit --> warmup
    onnx --> warmup
    xml --> warmup
    engine --> warmup
    coreml --> warmup
    pb --> warmup
    tflite --> warmup
    paddle --> warmup
    
    warmup --> inference["Unified Inference Interface"]
```

Sources: [detect.py:166-167](), [hubconf.py:62-75]()

### Dataloaders for Different Input Types

YOLOv3 provides specialized dataloader classes to handle different input sources:

| Dataloader | Purpose | Usage |
|------------|---------|-------|
| `LoadImages` | Loads images and videos from files | Used for files, directories, glob patterns |
| `LoadStreams` | Loads from webcams and network streams | Used for webcams, RTSP/HTTP streams |
| `LoadScreenshots` | Captures and loads screenshots | Used for screen capture |

Sources: [detect.py:171-181]()

### Non-Maximum Suppression

The Non-Maximum Suppression (NMS) process filters overlapping detections, keeping only the strongest predictions:

```mermaid
flowchart LR
    subgraph "NMS Process"
        input["Raw Model Predictions"]
        filter1["Filter by Confidence<br>conf_thres"]
        filter2["Filter by Class<br>classes"]
        iou["Apply IoU Threshold<br>iou_thres"]
        agnostic["Optional: Class-Agnostic NMS"]
        max["Limit Detections<br>max_det"]
        output["Filtered Predictions"]
    end

    input --> filter1 --> filter2 --> iou
    iou --> agnostic --> max --> output
```

Sources: [detect.py:199-201]()

### Result Visualization and Output

YOLOv3 provides various output options:

- **Visualization**: Real-time display of detection results
- **Text Output**: Saving detection coordinates and classes to text files 
- **Media Saving**: Saving annotated images and videos
- **Crop Saving**: Saving cropped images of detected objects

Sources: [detect.py:232-245](), [detect.py:256-273]()

## Running Inference with PyTorch Hub

YOLOv3 models can also be accessed through PyTorch Hub for easy integration into other Python applications:

```python
import torch

# Load a pretrained model
model = torch.hub.load('ultralytics/yolov3', 'yolov3s')

# Run inference
results = model('https://ultralytics.com/images/zidane.jpg')

# Display results
results.print()
results.save()
```

Sources: [hubconf.py:3-11](), [hubconf.py:98-124]()

## Specialized Inference Modes

### Segmentation Inference

For instance segmentation, use `segment/predict.py` which provides pixel-level segmentation masks in addition to bounding boxes:

```
python segment/predict.py --weights yolov3s-seg.pt --source path/to/image.jpg
```

Segmentation adds the following capabilities:
- Generation of instance masks for detected objects
- Visualization of masks with different colors
- Export of mask polygons in text format

Sources: [segment/predict.py:1-29](), [segment/predict.py:69-99]()

### Classification Inference

For image classification, use `classify/predict.py`:

```
python classify/predict.py --weights yolov3s-cls.pt --source path/to/image.jpg
```

Classification output provides:
- Top-N class probabilities
- Class labels and confidence scores
- Visualization of results on input images

Sources: [classify/predict.py:1-29](), [classify/predict.py:67-96]()

## Performance Optimization

The detection system provides several options to optimize inference speed and resource usage:

| Option | Description | Command Flag |
|--------|-------------|-------------|
| Device Selection | Run on specific GPU(s) or CPU | `--device 0` or `--device cpu` |
| Half Precision | Use FP16 for faster inference (GPU only) | `--half` |
| Batch Processing | Process multiple images at once | (handled automatically) |
| OpenCV DNN | Use OpenCV's DNN module for ONNX inference | `--dnn` |
| Image Size | Adjust inference size for speed/accuracy tradeoff | `--imgsz 640` |
| Video Stride | Skip frames in video processing | `--vid-stride 2` |

Sources: [detect.py:77-96](), [detect.py:184-185]()

## Benchmarking Inference Performance

YOLOv3 provides a benchmarking script to compare inference speed and accuracy across different model formats:

```
python benchmarks.py --weights yolov3s.pt --img 640
```

The benchmarking system evaluates:
- Model loading time
- Preprocessing speed
- Inference speed
- Postprocessing speed
- Mean Average Precision (mAP)
- Memory usage

Sources: [benchmarks.py:1-28](), [benchmarks.py:52-147]()

## Integration with Validation System

The detection system integrates with the validation system (`val.py`) to evaluate model performance:

```mermaid
flowchart LR
    subgraph "Detection System"
        detect["detect.py"]
        model["DetectMultiBackend"]
        nms["non_max_suppression()"]
    end

    subgraph "Validation System"
        val["val.py"]
        metrics["Metrics Calculation"]
        mAP["mAP Evaluation"]
    end

    detect <--> model
    model <--> nms
    
    detect -.-> val
    model <--> val
    nms <--> val
    val --> metrics
    metrics --> mAP
```

Sources: [val.py:192-487](), [detect.py:166-201]()

## Common Use Cases

Here are some common detection use cases with YOLOv3:

1. **Single image inference**:
   ```
   python detect.py --weights yolov3.pt --source data/images/bus.jpg
   ```

2. **Video processing**:
   ```
   python detect.py --weights yolov3.pt --source data/videos/road.mp4
   ```

3. **Webcam detection**:
   ```
   python detect.py --weights yolov3.pt --source 0 --view-img
   ```

4. **Custom confidence threshold**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --conf-thres 0.5
   ```

5. **Specific class detection**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --classes 0 2 3
   ```

6. **Saving detection results**:
   ```
   python detect.py --weights yolov3.pt --source data/images/ --save-txt --save-conf
   ```

Sources: [detect.py:3-28](), [detect.py:140-150]()

## Summary

YOLOv3's inference and detection system provides a versatile platform for running object detection across various input sources and model formats. The system balances flexibility, performance, and ease of use, enabling applications ranging from real-time detection to batch processing of media files. The modular architecture allows for extensions like segmentation and classification while maintaining a consistent user interface.

---

