<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Object Detection · fetched 2026-11-19 -->

# Object Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ml/neural_net/model_spec.cpp](src/ml/neural_net/model_spec.cpp)
- [src/ml/neural_net/model_spec.hpp](src/ml/neural_net/model_spec.hpp)
- [src/python/turicreate/test/test_object_detector.py](src/python/turicreate/test/test_object_detector.py)
- [src/python/turicreate/toolkits/object_detector/object_detector.py](src/python/turicreate/toolkits/object_detector/object_detector.py)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp](src/toolkits/coreml_export/neural_net_models_exporter.cpp)
- [src/toolkits/coreml_export/neural_net_models_exporter.hpp](src/toolkits/coreml_export/neural_net_models_exporter.hpp)
- [src/toolkits/object_detection/object_detector.cpp](src/toolkits/object_detection/object_detector.cpp)
- [src/toolkits/object_detection/object_detector.hpp](src/toolkits/object_detection/object_detector.hpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp](src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp)
- [src/toolkits/object_detection/od_data_iterator.cpp](src/toolkits/object_detection/od_data_iterator.cpp)
- [src/toolkits/object_detection/od_model_trainer.hpp](src/toolkits/object_detection/od_model_trainer.hpp)
- [src/toolkits/object_detection/od_serialization.cpp](src/toolkits/object_detection/od_serialization.cpp)
- [src/toolkits/object_detection/od_serialization.hpp](src/toolkits/object_detection/od_serialization.hpp)
- [test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx](test/unity/toolkits/coreml_export/test_neural_nets_model_exporter.cxx)
- [test/unity/toolkits/object_detection/CMakeLists.txt](test/unity/toolkits/object_detection/CMakeLists.txt)
- [test/unity/toolkits/object_detection/test_object_detector.cxx](test/unity/toolkits/object_detection/test_object_detector.cxx)

</details>



This document explains the object detection system in Turi Create, which allows users to train models that can locate and classify objects within images. The object detection implementation is based on the darknet-yolo architecture, providing a balance of speed and accuracy suitable for a variety of applications. For other related computer vision tasks, see pages on [Image Classification](#4.1.2) and [One-Shot Object Detection](#4.1.4).

## Overview

The object detection system enables users to:
- Train custom object detectors using labeled images
- Make predictions on new images to identify objects and their locations
- Evaluate model performance using standard metrics like mAP (mean Average Precision)
- Export models to Core ML format for deployment on Apple devices

The system is designed to be accessible to non-experts while maintaining the power and flexibility needed for advanced users.

```mermaid
flowchart TD
    subgraph "Object Detection System"
        OD["object_detector"]
        DO["DarknetYOLO Models"]
        DI["Data Iterator"]
        Eval["Evaluation Tools"]
        Export["CoreML Export"]
    end

    subgraph "Input"
        Images["Image Data"]
        Annotations["Bounding Box Annotations"]
    end

    subgraph "Output"
        Predictions["Bounding Box Predictions"]
        CoreML["CoreML Model"]
        Metrics["Performance Metrics"]
    end

    Images --> DI
    Annotations --> DI
    DI --> OD
    OD --> DO
    DO --> Predictions
    DO --> Eval
    Eval --> Metrics
    OD --> Export
    Export --> CoreML
```

Sources: 
- [src/toolkits/object_detection/object_detector.hpp:29-277](src/toolkits/object_detection/object_detector.hpp:29-277)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:78-103](src/python/turicreate/toolkits/object_detector/object_detector.py:78-103)

## System Architecture

The object detection system follows a layered architecture with clear separation of concerns:

```mermaid
classDiagram
    direction TB
    
    class objectDetector {
        train()
        predict()
        evaluate()
        export_to_coreml()
    }
    
    class DarknetYOLOModelTrainer {
        AsTrainingBatchPublisher()
        AsInferenceBatchPublisher()
        DecodeOutputBatch()
        ExportToCoreML()
    }
    
    class DataIterator {
        next_batch()
        has_next_batch()
        class_labels()
    }
    
    class Checkpoint {
        config()
        weights()
        CreateModelTrainer()
        ExportToCoreML()
    }
    
    class EncodedBatch {
        iteration_id
        encoded_data
        annotations
        image_sizes
    }
    
    objectDetector --> DarknetYOLOModelTrainer : uses
    objectDetector --> DataIterator : uses
    objectDetector --> Checkpoint : maintains
    DarknetYOLOModelTrainer --> EncodedBatch : produces
```

Sources:
- [src/toolkits/object_detection/object_detector.hpp:29-277](src/toolkits/object_detection/object_detector.hpp:29-277)
- [src/toolkits/object_detection/od_model_trainer.hpp:166-181](src/toolkits/object_detection/od_model_trainer.hpp:166-181)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp:127-153](src/toolkits/object_detection/od_darknet_yolo_model_trainer.hpp:127-153)

### Core Components

1. **`object_detector` Class**: The main interface that users interact with, handling training, prediction, evaluation, and model export.

2. **`DarknetYOLOModelTrainer` Class**: Implements the training and inference logic specific to the darknet-yolo architecture.

3. **`data_iterator` Classes**: Handle loading and preprocessing of image data and annotations.

4. **`Checkpoint` Classes**: Store model parameters and configurations for serialization and restoration.

5. **`EncodedBatch`/`TrainingOutputBatch` Classes**: Data structures for passing information between system components.

Sources:
- [src/toolkits/object_detection/object_detector.cpp:105-265](src/toolkits/object_detection/object_detector.cpp:105-265)
- [src/toolkits/object_detection/od_model_trainer.hpp:26-184](src/toolkits/object_detection/od_model_trainer.hpp:26-184)

## Training Pipeline

The training pipeline transforms labeled images into a trained object detection model.

```mermaid
sequenceDiagram
    participant U as User
    participant OD as object_detector
    participant DI as data_iterator
    participant Aug as image_augmenter
    participant MT as ModelTrainer
    participant CM as compute_context

    U->>OD: train(data, annotations, options)
    OD->>OD: init_options(opts)
    OD->>DI: create_iterator(data)
    OD->>CM: create_compute_context()
    OD->>OD: infer_derived_options(context, iterator)
    CM->>Aug: create_augmenter(options)
    OD->>MT: create_trainer(config, mlmodel_path, random_seed)
    OD->>OD: connect_trainer(trainer, iterator, batch_size)
    
    loop Until max_iterations
        OD->>OD: iterate_training()
        DI->>MT: next_batch(batch_size)
        MT->>Aug: prepare_images(batch)
        MT->>MT: train_on_batch(images, annotations)
    end
    
    OD->>OD: finalize_training()
    OD->>OD: update_model_metrics(training_data, validation_data)
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:336-397](src/toolkits/object_detection/object_detector.cpp:336-397)
- [src/toolkits/object_detection/object_detector.cpp:872-961](src/toolkits/object_detection/object_detector.cpp:872-961)

### Key Training Steps

1. **Initialization**:
   - Process user options and set defaults for unspecified parameters
   - Create data iterator for training data
   - Initialize compute context for neural network operations
   - Set up model trainer with pre-trained weights and random initialization for final layers

2. **Training Loop**:
   - Fetch batches of training data
   - Apply image augmentation (random crops, flips, color adjustments)
   - Convert annotations to YOLO format targets
   - Forward pass through the network
   - Calculate loss and update weights
   - Periodically adjust learning rate according to schedule
   - Save model checkpoints

3. **Finalization**:
   - Complete any pending training batches
   - Compute final training and validation metrics
   - Update model state with summary statistics

Sources:
- [src/toolkits/object_detection/object_detector.cpp:872-961](src/toolkits/object_detection/object_detector.cpp:872-961)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:297-366](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:297-366)

## Inference Pipeline

The inference pipeline applies a trained model to new images to detect objects.

```mermaid
flowchart TD
    subgraph "Inference"
        direction TB
        Raw["Raw Images"] --> DataIter["data_iterator"]
        DataIter --> Preprocess["Image Preprocessing"]
        Preprocess --> ModelInference["DarknetYOLO Inference"]
        ModelInference --> RawPredictions["Raw YOLO Predictions"]
        RawPredictions --> Decode["Decode Predictions"]
        Decode --> NMS["Non-Maximum Suppression"]
        NMS --> BBoxes["Bounding Box Predictions"]
    end
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:519-593](src/toolkits/object_detection/object_detector.cpp:519-593)
- [src/toolkits/object_detection/object_detector.cpp:625-684](src/toolkits/object_detection/object_detector.cpp:625-684)

### Prediction Process

1. **Data Preparation**:
   - Load images into a standardized format
   - Resize images to fit network input dimensions
   - Normalize pixel values

2. **Model Inference**:
   - Forward pass through the network
   - Generate raw YOLO format outputs

3. **Post-processing**:
   - Decode YOLO outputs into bounding box coordinates and class confidences
   - Apply confidence threshold to filter weak detections
   - Apply non-maximum suppression to eliminate redundant detections
   - Scale coordinates back to original image dimensions

4. **Result Formatting**:
   - Format results as dictionaries with label, confidence, and coordinates
   - Return as an SArray or list depending on input type

Sources:
- [src/toolkits/object_detection/object_detector.cpp:625-684](src/toolkits/object_detection/object_detector.cpp:625-684)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:368-425](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:368-425)

## Model Evaluation

The system provides built-in evaluation capabilities using standard object detection metrics:

```mermaid
flowchart LR
    Model["Trained Model"] --> Predict["predict()"]
    GT["Ground Truth Annotations"] --> AP["Average Precision Calculator"]
    Predict --> AP
    AP --> mAP["mean Average Precision"]
    AP --> AP50["AP at IoU=0.50"]
    AP --> MAPS["mAP across IoU thresholds"]
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:400-454](src/toolkits/object_detection/object_detector.cpp:400-454)
- [src/toolkits/object_detection/object_detector.cpp:479-517](src/toolkits/object_detection/object_detector.cpp:479-517)

### Evaluation Metrics

- **Average Precision (AP)**: Area under the precision-recall curve for each class
- **AP50**: Average precision at IoU threshold of 0.5 (PASCAL VOC metric)
- **mAP**: Mean average precision across all classes
- **mAP across IoU thresholds**: Average AP calculated over multiple IoU thresholds (0.5, 0.55, ..., 0.95)

The evaluation process:
1. Makes predictions on the evaluation dataset
2. Compares predictions to ground truth annotations
3. Calculates precision and recall at different confidence thresholds
4. Computes area under the precision-recall curve for each class
5. Aggregates metrics across classes and IoU thresholds

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:487-546](src/python/turicreate/toolkits/object_detector/object_detector.py:487-546)

## Core ML Export

The object detection model can be exported to Core ML format for deployment on Apple devices:

```mermaid
flowchart TD
    subgraph "Core ML Export Process"
        CP["Checkpoint"] --> Pipeline["Create Pipeline Spec"]
        Pipeline --> YOLO["Export Darknet YOLO"]
        YOLO --> NMS["Add Non-Maximum Suppression"]
        NMS --> Meta["Add Metadata"]
        Meta --> ML["Core ML Model"]
    end

    subgraph "Core ML Model Structure"
        Input["Image Input"] --> NeuralNetwork["YOLO Neural Network"]
        NeuralNetwork --> RawCoord["Raw Coordinates"]
        NeuralNetwork --> RawConf["Raw Confidence"]
        RawCoord --> NMSModel["Non-Maximum Suppression"]
        RawConf --> NMSModel
        IOU["IoU Threshold (Optional)"] --> NMSModel
        Conf["Confidence Threshold (Optional)"] --> NMSModel
        NMSModel --> Coordinates["Coordinates Output"]
        NMSModel --> Confidence["Confidence Output"]
    end
```

Sources:
- [src/toolkits/object_detection/object_detector.cpp:710-807](src/toolkits/object_detection/object_detector.cpp:710-807)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353](src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353)
- [src/toolkits/object_detection/od_serialization.cpp:152-177](src/toolkits/object_detection/od_serialization.cpp:152-177)

### Export Process

1. **Neural Network Export**:
   - Export the base Darknet-YOLO network as a Core ML neural network model
   - The network accepts an image input and produces raw coordinate and confidence outputs

2. **Non-Maximum Suppression**:
   - Add a Non-Maximum Suppression (NMS) model or layer to filter redundant detections
   - Configure with confidence threshold and IoU threshold parameters

3. **Pipeline Creation**:
   - Combine the neural network and NMS components into a pipeline
   - Define input and output interfaces

4. **Metadata Addition**:
   - Add model metadata including class labels, model type, and parameters
   - Include user-defined custom metadata

The exported Core ML model can be used in iOS and macOS applications, with APIs for both Swift and Objective-C.

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:349-412](src/python/turicreate/toolkits/object_detector/object_detector.py:349-412)
- [src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353](src/toolkits/coreml_export/neural_net_models_exporter.cpp:297-353)

## Darknet-YOLO Implementation

The object detection system uses the Darknet-YOLO architecture, which is a single-stage detector known for its speed and reasonable accuracy.

```mermaid
flowchart TB
    subgraph "Darknet-YOLO Architecture"
        Input["Input Image (3×416×416)"] --> Conv0["Conv Layer 0"]
        Conv0 --> Pool0["Pool Layer 0"]
        Pool0 --> Conv1["Conv Layer 1"]
        Conv1 --> Pool1["Pool Layer 1"]
        Pool1 --> Conv2["Conv Layer 2"]
        Conv2 --> Pool2["Pool Layer 2"]
        Pool2 --> Conv3["Conv Layer 3"]
        Conv3 --> Pool3["Pool Layer 3"]
        Pool3 --> Conv4["Conv Layer 4"]
        Conv4 --> Pool4["Pool Layer 4"]
        Pool4 --> Conv5["Conv Layer 5"]
        Conv5 --> Pool5["Pool Layer 5"]
        Pool5 --> Conv6["Conv Layer 6"]
        Conv6 --> LeakyReLU6["Leaky ReLU 6"]
        LeakyReLU6 --> Conv7["Conv Layer 7"]
        Conv7 --> LeakyReLU7["Leaky ReLU 7"]
        LeakyReLU7 --> Conv8["Conv Layer 8 (Prediction)"]
        Conv8 --> YOLOOutput["YOLO Output (13×13×num_anchors×(5+num_classes))"]
    end
```

Sources:
- [src/toolkits/object_detection/od_serialization.cpp:68-150](src/toolkits/object_detection/od_serialization.cpp:68-150)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258)

### YOLO Architecture Details

1. **Base Network**:
   - Series of convolutional layers with batch normalization and leaky ReLU activations
   - Max pooling layers for spatial downsampling
   - Final feature map with spatial dimensions 13×13 (default)

2. **Prediction Layer**:
   - Final convolutional layer (Conv8) produces predictions
   - Output channels = num_anchor_boxes × (5 + num_classes)
   - 5 represents (x, y, width, height, objectness)
   - Each grid cell predicts multiple bounding boxes using anchor boxes

3. **Anchor Boxes**:
   - Pre-defined aspect ratios and scales (15 anchor boxes by default)
   - Help the network predict objects of different shapes and sizes

4. **Grid-Based Prediction**:
   - Image divided into grid cells (13×13 by default)
   - Each grid cell responsible for detecting objects centered within it
   - Multiple anchor boxes per grid cell allow detecting multiple objects

Sources:
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:40-61](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:40-61)
- [src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258](src/toolkits/object_detection/od_darknet_yolo_model_trainer.cpp:130-258)

## Data Handling

The object detection system includes specialized components for handling image data and annotations.

### Annotation Format

The system accepts annotations in the following format:

```
[
  {
    "label": "dog",
    "coordinates": {
      "x": 223,
      "y": 198,
      "width": 130,
      "height": 230
    }
  },
  {
    "label": "cat",
    "coordinates": {
      "x": 40,
      "y": 73,
      "width": 80,
      "height": 123
    }
  }
]
```

This format represents:
- A list of object instances in the image
- Each object has a class label and bounding box coordinates
- Coordinates specify the center (x, y) and dimensions (width, height) of the box

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:107-114](src/python/turicreate/toolkits/object_detector/object_detector.py:107-114)
- [src/toolkits/object_detection/od_data_iterator.cpp:84-258](src/toolkits/object_detection/od_data_iterator.cpp:84-258)

### Data Iterator

The `data_iterator` class handles:
1. Loading images and annotations from SFrame
2. Validating and standardizing annotation format
3. Converting annotations to normalized coordinates
4. Supporting different coordinate systems (pixel or normalized)
5. Supporting different origin locations (top-left or bottom-left)
6. Supporting different annotation positions (center, top-left, or bottom-left)
7. Batching examples for training or inference

```mermaid
classDiagram
    class data_iterator {
        <<interface>>
        +has_next_batch() bool
        +next_batch(batch_size) vector~labeled_image~
        +class_labels() vector~string~
        +num_instances() size_t
    }
    
    class simple_data_iterator {
        -data: gl_sframe
        -repeat: bool
        -random_order: bool
        -current_row_index: size_t
        +simple_data_iterator(parameters)
    }
    
    class DataIterator {
        -impl: unique_ptr~data_iterator~
        -batch_size: size_t
        -last_iteration_id: int
        +Next() DataBatch
        +HasNext() bool
    }
    
    data_iterator <|-- simple_data_iterator
    data_iterator <-- DataIterator
```

Sources:
- [src/toolkits/object_detection/od_data_iterator.cpp:285-367](src/toolkits/object_detection/od_data_iterator.cpp:285-367)
- [src/toolkits/object_detection/od_model_trainer.hpp:188-213](src/toolkits/object_detection/od_model_trainer.hpp:188-213)

## Key Configuration Parameters

| Parameter | Description | Default Value |
|-----------|-------------|---------------|
| `batch_size` | Number of images per training iteration | Auto-determined based on memory |
| `max_iterations` | Number of training iterations | Auto-determined based on dataset size |
| `grid_height` / `grid_width` | Dimensions of prediction grid | 13×13 |
| `model` | Object detection model architecture | "darknet-yolo" |
| `classes` | List of class labels | Inferred from data |
| `annotation_scale` | Scale of annotations: "pixel" or "normalized" | "pixel" |
| `annotation_origin` | Origin position: "top_left" or "bottom_left" | "top_left" |
| `annotation_position` | Position type: "center", "top_left", or "bottom_left" | "center" |
| `random_seed` | Seed for random weight initialization | Random value |
| `verbose` | Whether to print progress updates | true |

Sources:
- [src/toolkits/object_detection/object_detector.cpp:105-185](src/toolkits/object_detection/object_detector.cpp:105-185)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:126-152](src/python/turicreate/toolkits/object_detector/object_detector.py:126-152)

## Usage

The Python API provides a simple interface to the object detection system:

1. **Creating a model**:
   ```python
   model = turicreate.object_detector.create(data, 
                                           annotations='annotations', 
                                           feature='image')
   ```

2. **Making predictions**:
   ```python
   predictions = model.predict(test_data)
   ```

3. **Evaluating performance**:
   ```python
   metrics = model.evaluate(test_data)
   print('mAP: {:.1%}'.format(metrics['mean_average_precision']))
   ```

4. **Exporting to Core ML**:
   ```python
   model.export_coreml('MyObjectDetector.mlmodel')
   ```

5. **Visualizing predictions**:
   ```python
   test_data['image_pred'] = turicreate.object_detector.util.draw_bounding_boxes(
       test_data['image'], predictions)
   ```

Sources:
- [src/python/turicreate/toolkits/object_detector/object_detector.py:164-175](src/python/turicreate/toolkits/object_detector/object_detector.py:164-175)
- [src/python/turicreate/toolkits/object_detector/object_detector.py:429-476](src/python/turicreate/toolkits/object_detector/object_detector.py:429-476)

---

