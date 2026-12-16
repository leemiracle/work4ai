<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/yolov3 · page 4 Model Architecture · fetched 2026-11-19 -->

# Model Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/stale.yml](.github/workflows/stale.yml)
- [classify/train.py](classify/train.py)
- [models/common.py](models/common.py)
- [models/experimental.py](models/experimental.py)
- [models/yolo.py](models/yolo.py)
- [models/yolov3-spp.yaml](models/yolov3-spp.yaml)
- [models/yolov3-tiny.yaml](models/yolov3-tiny.yaml)
- [models/yolov3.yaml](models/yolov3.yaml)
- [segment/train.py](segment/train.py)
- [utils/activations.py](utils/activations.py)
- [utils/augmentations.py](utils/augmentations.py)
- [utils/callbacks.py](utils/callbacks.py)
- [utils/segment/augmentations.py](utils/segment/augmentations.py)

</details>



This page provides a comprehensive explanation of the YOLOv3 model architecture as implemented in the Ultralytics YOLOv3 repository. It covers the core architectural components, model variants, and the flow of data through the network. For information about model training, see [Training System](#2), and for model export options, see [Model Export](#4.2).

## Overview of YOLOv3 Architecture

YOLOv3 is a one-stage object detection system that divides an image into a grid and predicts bounding boxes and class probabilities directly from full images in a single evaluation. The architecture consists of three main components:

1. **Backbone**: Feature extractor (typically Darknet53) that processes the input image and extracts hierarchical features
2. **Neck**: Feature pyramid network that combines features at different resolutions
3. **Head**: Detection layer that predicts bounding boxes, objectness scores, and class probabilities

```mermaid
flowchart TB
    subgraph "YOLOv3 Architecture"
        input["Input Image"]
        
        subgraph "Backbone (Feature Extraction)"
            darknet["Darknet53"]
        end
        
        subgraph "Neck (Feature Pyramid)"
            fpn["Feature Pyramid Network"]
            route["Route Layers"]
            upsample["Upsampling"]
        end
        
        subgraph "Head (Detection)"
            detect["Detect Layer"]
        end
        
        output["Predictions
        (bounding boxes, objectness scores, class probabilities)"]
    end
    
    input --> darknet
    darknet --> fpn
    fpn --> route
    fpn --> upsample
    route --> detect
    upsample --> detect
    detect --> output
```

Sources:
- [models/yolo.py:44-105]()
- [models/yolov3.yaml:1-52]()

## Backbone: Darknet53

The backbone of YOLOv3 is Darknet53, a 53-layer convolutional neural network designed for feature extraction. It consists of 3×3 and 1×1 convolutional layers with shortcut connections (similar to ResNet).

```mermaid
flowchart TD
    input["Input [N, 3, H, W]"]
    conv1["Conv 3×3/1 - 32 filters"]
    conv2["Conv 3×3/2 - 64 filters"]
    res1["1× Bottleneck Block - 64 filters"]
    conv3["Conv 3×3/2 - 128 filters"]
    res2["2× Bottleneck Block - 128 filters"]
    conv4["Conv 3×3/2 - 256 filters"]
    res3["8× Bottleneck Block - 256 filters"]
    conv5["Conv 3×3/2 - 512 filters"]
    res4["8× Bottleneck Block - 512 filters"]
    conv6["Conv 3×3/2 - 1024 filters"]
    res5["4× Bottleneck Block - 1024 filters"]
    
    p3["Feature Map P3 (stride 8)"]
    p4["Feature Map P4 (stride 16)"]
    p5["Feature Map P5 (stride 32)"]
    
    input --> conv1
    conv1 --> conv2
    conv2 --> res1
    res1 --> conv3
    conv3 --> res2
    res2 --> conv4
    conv4 --> res3 --> p3
    res3 --> conv5
    conv5 --> res4 --> p4
    res4 --> conv6
    conv6 --> res5 --> p5
```

The Darknet53 backbone produces feature maps at three different scales:
- P3: Stride 8 (1/8 of input resolution)
- P4: Stride 16 (1/16 of input resolution)
- P5: Stride 32 (1/32 of input resolution)

These multi-scale features are essential for detecting objects of different sizes.

Sources:
- [models/yolov3.yaml:13-27]()
- [models/common.py:150-167]() (Bottleneck implementation)

### Bottleneck Block

The Bottleneck block is a core component in Darknet53, consisting of:
1. A 1×1 convolutional layer that reduces the number of channels
2. A 3×3 convolutional layer
3. A residual connection (shortcut) when input/output channels match

```mermaid
flowchart LR
    input["Input"]
    conv1["Conv 1×1"]
    conv2["Conv 3×3"]
    add["Add"]
    output["Output"]
    
    input --> conv1
    conv1 --> conv2
    input --"if channels match"--> add
    conv2 --> add
    add --> output
```

Sources:
- [models/common.py:150-167]()

## Neck: Feature Pyramid Network

The neck component of YOLOv3 is a Feature Pyramid Network (FPN) that enriches the feature hierarchy from the backbone. It combines low-resolution, semantically strong features with high-resolution, semantically weak features through lateral connections and upsampling.

```mermaid
flowchart TD
    p3["P3 (stride 8)"]
    p4["P4 (stride 16)"]
    p5["P5 (stride 32)"]
    
    conv1["Conv 1×1"]
    upsample["Upsample"]
    concat1["Concat"]
    
    conv2["Conv 1×1"]
    upsample2["Upsample"]
    concat2["Concat"]
    
    p5_out["P5 (Large Objects)"]
    p4_out["P4 (Medium Objects)"]
    p3_out["P3 (Small Objects)"]
    
    p5 --> p5_out
    p5 --> conv1
    conv1 --> upsample
    upsample --> concat1
    p4 --> concat1
    concat1 --> p4_out
    
    concat1 --> conv2
    conv2 --> upsample2
    upsample2 --> concat2
    p3 --> concat2
    concat2 --> p3_out
```

Key operations in the neck:
1. Processing P5 (stride 32) features for large object detection
2. Upsampling P5 features and concatenating with P4 (stride 16) features for medium object detection
3. Upsampling the concatenated features and concatenating with P3 (stride 8) features for small object detection

Sources:
- [models/yolov3.yaml:30-51]()
- [models/common.py:423-435]() (Concat implementation)

## Head: Detection Layer

The detection head is implemented by the `Detect` class, which converts processed features into predictions. It consists of convolutional layers that predict bounding box coordinates, objectness scores, and class probabilities for each grid cell and anchor.

```mermaid
flowchart LR
    subgraph "Input Feature Maps"
        p3["P3 (Small Objects)"]
        p4["P4 (Medium Objects)"]
        p5["P5 (Large Objects)"]
    end
    
    subgraph "Detection Layer"
        conv1["Conv2d
        (C_in, anchors×(5+classes), 1×1)"]
        reshape["Reshape & Transform"]
        grid["Grid & Anchor Grid"]
    end
    
    subgraph "Output"
        boxes["Bounding Boxes
        (x, y, w, h)"]
        conf["Confidence Scores"]
        cls["Class Probabilities"]
    end
    
    p3 --> conv1
    p4 --> conv1
    p5 --> conv1
    conv1 --> reshape
    reshape --> grid
    grid --> boxes
    grid --> conf
    grid --> cls
```

The detection layer:
1. Uses 1×1 convolutions to predict values for each anchor
2. For each feature map scale, predicts:
   - 2 values for box center coordinates (x, y)
   - 2 values for box dimensions (width, height)
   - 1 objectness score
   - N class probabilities (where N is the number of classes)
3. Transforms predictions from grid-relative to image-relative coordinates during inference

Sources:
- [models/yolo.py:44-105]()

### Anchors and Prediction

YOLOv3 uses anchor boxes (predefined box templates) to predict bounding boxes. For each grid cell at each scale, the model predicts bounding boxes relative to the anchors.

The output processing involves:

```mermaid
flowchart LR
    pred["Raw Predictions"]
    xy["Grid-relative xy"]
    wh["Anchor-relative wh"]
    conf["Confidence Score"]
    cls["Class Probabilities"]
    
    trans_xy["Convert xy to
    image coordinates"]
    trans_wh["Scale wh by
    anchor dimensions"]
    sigmoid["Apply sigmoid"]
    
    boxes["Final Bounding Boxes"]
    
    pred --> xy
    pred --> wh
    pred --> conf
    pred --> cls
    
    xy --> sigmoid --> trans_xy
    wh --> sigmoid --> trans_wh
    conf --> sigmoid
    
    trans_xy --> boxes
    trans_wh --> boxes
```

During inference:
1. Grid-relative xy coordinates are transformed to image coordinates
2. Anchor-relative wh values are scaled by anchor dimensions
3. Sigmoid activation is applied to objectness and class predictions
4. Non-maximum suppression is applied to remove overlapping detections

Sources:
- [models/yolo.py:64-92]()
- [models/yolov3.yaml:7-10]() (Anchor definitions)

## Model Code Structure

The model is constructed using the `parse_model` function, which reads a YAML configuration and builds the network layer by layer.

```mermaid
flowchart TD
    yaml["YAML Configuration"]
    parse["parse_model Function"]
    backbone["Backbone Layers"]
    head["Head Layers"]
    model["Sequential Model"]
    
    yaml --> parse
    parse --> backbone
    parse --> head
    backbone --> model
    head --> model
```

The key classes in the model implementation:

1. **DetectionModel**: Main model class that represents the full YOLOv3 architecture
2. **Detect**: Detection head that processes feature maps and outputs predictions
3. **BaseModel**: Base class with common functionality for all models
4. **Bottleneck**: Implementation of the bottleneck block used in Darknet53

Sources:
- [models/yolo.py:196-304]() (DetectionModel)
- [models/yolo.py:44-105]() (Detect)
- [models/yolo.py:132-193]() (BaseModel)
- [models/yolo.py:345-419]() (parse_model)

## Model Variants

YOLOv3 has three primary variants implemented in the repository:

| Model | Description | Configuration |
| ----- | ----------- | ------------ |
| YOLOv3 | Standard model with Darknet53 backbone | yolov3.yaml |
| YOLOv3-SPP | Adds Spatial Pyramid Pooling for improved feature extraction | yolov3-spp.yaml |
| YOLOv3-Tiny | Lightweight model with fewer layers for faster inference | yolov3-tiny.yaml |

### YOLOv3-SPP

YOLOv3-SPP adds a Spatial Pyramid Pooling (SPP) layer to enhance feature extraction. The SPP layer performs max pooling at different kernel sizes and concatenates the results, capturing context at multiple scales.

```mermaid
flowchart LR
    input["Input Feature Map"]
    
    pool1["MaxPool 5×5"]
    pool2["MaxPool 9×9"]
    pool3["MaxPool 13×13"]
    
    concat["Concatenate"]
    output["Enhanced Features"]
    
    input --> pool1
    input --> pool2
    input --> pool3
    input --> concat
    pool1 --> concat
    pool2 --> concat
    pool3 --> concat
    concat --> output
```

Sources:
- [models/yolov3-spp.yaml:30-52]()
- [models/common.py:273-297]() (SPP implementation)

### YOLOv3-Tiny

YOLOv3-Tiny is a lightweight variant with fewer layers and only two detection scales instead of three:

```mermaid
flowchart TD
    input["Input Image"]
    
    subgraph "Simplified Backbone"
        conv["6× Conv + MaxPool Layers"]
    end
    
    subgraph "Simplified Neck"
        fpn["2-Scale Feature Pyramid"]
    end
    
    subgraph "Detection"
        detect["2-Scale Detection
        (P4, P5 only)"]
    end
    
    output["Predictions"]
    
    input --> conv
    conv --> fpn
    fpn --> detect
    detect --> output
```

YOLOv3-Tiny:
- Uses MaxPool layers instead of strided convolutions
- Has fewer bottleneck blocks
- Uses only 2 detection scales (P4/16 and P5/32)
- Has fewer parameters and faster inference

Sources:
- [models/yolov3-tiny.yaml:1-42]()

## Forward Pass Flow

During a forward pass, data flows through the model components as follows:

1. **Input**: An image of shape `[N, 3, H, W]` is fed to the network
2. **Backbone**: The image is processed by Darknet53 to extract multi-scale features
3. **Neck**: Features are enhanced and combined through the FPN
4. **Head**: The Detect module processes features to produce predictions
5. **Output**: For inference, predictions are transformed from grid-relative to image-relative coordinates

The `forward` method in the `Detect` class performs the final processing:

```mermaid
flowchart TD
    subgraph "Forward Pass"
        input["Input Features"]
        conv["Apply Conv Layers"]
        reshape["Reshape Output"]
        
        subgraph "Training Mode"
            train_out["Return Reshaped Features"]
        end
        
        subgraph "Inference Mode"
            make_grid["Make Grid"]
            transform["Transform Predictions"]
            concat["Concatenate Outputs"]
        end
    end
    
    input --> conv
    conv --> reshape
    
    reshape --> train_out
    reshape --> make_grid
    make_grid --> transform
    transform --> concat
```

Sources:
- [models/yolo.py:64-92]() (Detect.forward)
- [models/yolo.py:244-249]() (DetectionModel.forward)
- [models/yolo.py:135-153]() (BaseModel._forward_once)

## Model Initialization and Configuration

The YOLOv3 model is initialized by parsing a YAML configuration file that defines the network structure. The `DetectionModel` class handles the initialization process:

```mermaid
flowchart TD
    cfg["YAML Configuration"]
    parse["Parse Configuration"]
    model["Create Model"]
    
    strides["Compute Strides"]
    anchors["Setup Anchors"]
    bias["Initialize Biases"]
    
    weights["Initialize Weights"]
    
    ready["Ready for Training/Inference"]
    
    cfg --> parse
    parse --> model
    model --> strides
    strides --> anchors
    anchors --> bias
    bias --> weights
    weights --> ready
```

Key initialization steps:
1. Parse the YAML configuration
2. Create the model layers based on the configuration
3. Compute strides for different feature levels
4. Set up anchors and scale them by stride
5. Initialize biases for optimal detection
6. Initialize weights for all layers

Sources:
- [models/yolo.py:199-242]() (DetectionModel.__init__)
- [models/yolo.py:345-419]() (parse_model)
- [models/yolo.py:293-303]() (_initialize_biases)

## YOLO Detection Principles

YOLOv3 divides an input image into a grid and predicts bounding boxes and class probabilities for each grid cell, using a set of anchor boxes as templates:

```mermaid
flowchart LR
    subgraph "Grid System"
        direction TB
        grid["Image Grid
        (S×S cells)"]
        anchor["Anchors per Cell
        (3 per scale)"]
        pred["Predictions per Cell
        (3 scales × 3 anchors)"]
    end
    
    subgraph "Per-Anchor Predictions"
        direction TB
        box["Bounding Box
        (x, y, w, h)"]
        obj["Objectness Score"]
        cls["Class Probabilities
        (NC classes)"]
    end
    
    grid --> anchor
    anchor --> pred
    pred --> box
    pred --> obj
    pred --> cls
```

For each grid cell at each scale, the model predicts:
- Bounding box coordinates (center x, center y, width, height)
- Objectness score (confidence that a box contains an object)
- Class probabilities (likelihood of each class)

Sources:
- [models/yolo.py:44-63]() (Detect class initialization)
- [models/yolov3.yaml:7-10]() (Anchor definitions)

## Conclusion

YOLOv3 is a versatile object detection architecture that balances speed and accuracy. Its multi-scale prediction approach enables it to detect objects of various sizes efficiently. The modular implementation in the Ultralytics repository allows for easy modifications and extensions to suit different use cases.

The key strengths of the YOLOv3 architecture are:
1. Multi-scale feature extraction through Darknet53
2. Feature pyramid network for enhanced detection at different scales
3. Anchor-based detection system with three scales (P3, P4, P5)
4. Variants to accommodate different speed/accuracy requirements (Standard, SPP, Tiny)

For more details on model variants, refer to [Model Variants](#4.1), and for information on exporting the model, see [Model Export](#4.2).

---

