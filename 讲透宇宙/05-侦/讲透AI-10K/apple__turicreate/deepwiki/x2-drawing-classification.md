<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Drawing Classification · fetched 2026-11-19 -->

# Drawing Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/turicreate/test/test_audio_functionality.py](src/python/turicreate/test/test_audio_functionality.py)
- [src/python/turicreate/test/test_drawing_classifier.py](src/python/turicreate/test/test_drawing_classifier.py)
- [src/python/turicreate/toolkits/_image_feature_extractor.py](src/python/turicreate/toolkits/_image_feature_extractor.py)
- [src/python/turicreate/toolkits/_tf_utils.py](src/python/turicreate/toolkits/_tf_utils.py)
- [src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py](src/python/turicreate/toolkits/activity_classifier/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py)
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py](src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py)
- [src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py](src/python/turicreate/toolkits/object_detector/_tf_image_augmenter.py)
- [src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py](src/python/turicreate/toolkits/object_detector/_tf_model_architecture.py)
- [src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py](src/python/turicreate/toolkits/sound_classifier/_audio_feature_extractor.py)
- [src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/_tf_sound_classifier.py)
- [src/python/turicreate/toolkits/sound_classifier/sound_classifier.py](src/python/turicreate/toolkits/sound_classifier/sound_classifier.py)
- [src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py](src/python/turicreate/toolkits/style_transfer/_tf_model_architecture.py)
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp](src/toolkits/drawing_classifier/dc_data_iterator.cpp)
- [src/toolkits/drawing_classifier/dc_data_iterator.hpp](src/toolkits/drawing_classifier/dc_data_iterator.hpp)
- [src/toolkits/drawing_classifier/drawing_classifier.cpp](src/toolkits/drawing_classifier/drawing_classifier.cpp)
- [src/toolkits/drawing_classifier/drawing_classifier.hpp](src/toolkits/drawing_classifier/drawing_classifier.hpp)
- [test/unity/toolkits/drawing_classifier/CMakeLists.txt](test/unity/toolkits/drawing_classifier/CMakeLists.txt)
- [test/unity/toolkits/drawing_classifier/dc_data_utils.hpp](test/unity/toolkits/drawing_classifier/dc_data_utils.hpp)
- [test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp](test/unity/toolkits/drawing_classifier/dc_mock_interface.hpp)
- [test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx](test/unity/toolkits/drawing_classifier/test_dc_data_iterator.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx](test/unity/toolkits/drawing_classifier/test_dc_evaluation.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx](test/unity/toolkits/drawing_classifier/test_dc_prediction.cxx)
- [test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx](test/unity/toolkits/drawing_classifier/test_dc_serialization.cxx)
- [test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx](test/unity/toolkits/drawing_classifier/test_drawing_classifier.cxx)

</details>



This document describes the Drawing Classification system in Turi Create, which provides functionality for training models that can recognize hand-drawn sketches. The system supports both bitmap-based and stroke-based drawing inputs and can be used to classify drawings into different categories.

## Overview

Drawing Classification is a specialized machine learning task for recognizing hand-drawn sketches. The system provides an end-to-end pipeline from data preprocessing to model training, evaluation, and deployment. It uses a convolutional neural network architecture optimized for processing drawing inputs.

### Key Features

- Supports both bitmap-based drawings (images) and stroke-based drawings (vector)
- Pre-trained models available through warm start options
- Exports to Core ML for deployment on Apple platforms
- Easy-to-use Python API for training and inference

## System Architecture

### Model Architecture

The Drawing Classifier uses a convolutional neural network architecture as shown below:

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        Input["Input Drawing (28x28x1)"] --> Conv1["drawing_conv0 (Conv 3x3, 16 filters)"]
        Conv1 --> Relu1["drawing_relu0 (ReLU)"]
        Relu1 --> Pool1["drawing_pool0 (MaxPool 2x2)"]
        
        Pool1 --> Conv2["drawing_conv1 (Conv 3x3, 32 filters)"]
        Conv2 --> Relu2["drawing_relu1 (ReLU)"]
        Relu2 --> Pool2["drawing_pool1 (MaxPool 2x2)"]
        
        Pool2 --> Conv3["drawing_conv2 (Conv 3x3, 64 filters)"]
        Conv3 --> Relu3["drawing_relu2 (ReLU)"]
        Relu3 --> Pool3["drawing_pool2 (MaxPool 2x2)"]
        
        Pool3 --> Flatten["drawing_flatten0"]
        Flatten --> Dense1["drawing_dense0 (128 units)"]
        Dense1 --> Relu4["drawing_dense0_relu (ReLU)"]
        Relu4 --> Dense2["drawing_dense1 (num_classes units)"]
        Dense2 --> Softmax["Softmax"]
    end
```

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:104-240](). This architecture is defined in the `init_model` method.

### System Components

The Drawing Classification system consists of several interacting components:

```mermaid
graph TD
    subgraph "Python API Layer"
        PythonAPI["DrawingClassifier Python Class"]
    end
    
    subgraph "C++ Implementation"
        CPPModel["drawing_classifier C++ Class"]
        DataIterator["data_iterator"]
        ModelSpec["model_spec"]
    end
    
    subgraph "TensorFlow Backend"
        TFModel["DrawingClassifierTensorFlowModel"]
        GPU["GPU Policy"]
        TFSession["TensorFlow Session"]
    end
    
    PythonAPI --> CPPModel
    CPPModel --> DataIterator
    CPPModel --> ModelSpec
    CPPModel --> TFModel
    TFModel --> GPU
    TFModel --> TFSession
```

Sources: 
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:207-446]()
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:23-97]()
- [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266]()

## Data Handling

### Input Formats

The Drawing Classifier supports two types of input:

1. **Bitmap-based drawings**: Grayscale images of any size (will be resized to 28x28)
2. **Stroke-based drawings**: Vector representations of drawings in a specific format:
   - List of strokes
   - Each stroke is a list of points in drawing order
   - Each point is a dictionary with "x" and "y" coordinates

### Data Preprocessing

For stroke-based input, the system converts the vector representation to a bitmap using the `draw_strokes` utility function. All images are then resized to 28x28 pixels with 1 channel (grayscale) and normalized to the range [0, 1].

```mermaid
graph LR
    subgraph "Data Preprocessing"
        StrokeBased["Stroke-based Drawing\n(Vector Format)"] --> ConvertToBitmap["draw_strokes()"]
        ConvertToBitmap --> Bitmap["Bitmap\n(28x28 Grayscale)"]
        BitmapInput["Bitmap-based Drawing\n(Image)"] --> Resize["Resize to 28x28"]
        Resize --> Bitmap
        Bitmap --> Normalize["Normalize (0-1)"]
        Normalize --> ProcessedData["Processed Data"]
    end
```

Sources: 
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp:30-38]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:305-307]()

## Training Process

### Training Loop

The training process follows this sequence:

```mermaid
sequenceDiagram
    participant User
    participant DrawingClassifier
    participant DataIterator
    participant TFModel as "TensorFlow Model"
    
    User->>DrawingClassifier: create(data, target, feature)
    DrawingClassifier->>DataIterator: Create and initialize data
    DrawingClassifier->>TFModel: Initialize model
    
    loop For max_iterations
        DrawingClassifier->>DataIterator: Get next batch
        DataIterator-->>DrawingClassifier: Batch of drawings and labels
        DrawingClassifier->>TFModel: train(batch)
        TFModel-->>DrawingClassifier: Loss and outputs
        DrawingClassifier->>DrawingClassifier: Update metrics
    end
    
    User->>DrawingClassifier: Model trained for use
```

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:517-625]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:56-204]()

### Key Parameters

The Drawing Classifier accepts several important training parameters:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `batch_size` | 256 | Number of drawings per training step |
| `max_iterations` | 500 | Maximum number of epochs over the data |
| `random_seed` | None | Seed for reproducible results |
| `warm_start` | "auto" | Pre-trained model to start from |
| `verbose` | True | Whether to print progress updates |

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:243-277]()

### Warm Start Options

The Drawing Classifier supports warm starting from pre-trained models:

- `"auto"`: Uses `quickdraw_245_v0`
- `"quickdraw_245_v0"`: Model trained on 245 of the 345 classes from Quick, Draw! dataset
- `None`: No warm start (train from scratch)

Sources: [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:100-109]()

## Inference and Prediction

### Prediction Types

The model supports different output formats through the `output_type` parameter:

- `"class"`: Returns the predicted class label
- `"probability"`: Returns the probability of the true class (binary classification only)
- `"probability_vector"`: Returns probability for each class

```mermaid
graph TD
    Model["Drawing Classifier Model"] --> Input["Input Drawing"]
    Input --> Inference["Forward Pass"]
    Inference --> RawOutput["Raw Output (Logits)"]
    RawOutput --> Softmax["Softmax"]
    Softmax --> ProbVector["Probability Vector"]
    
    ProbVector --> |output_type="probability_vector"| ProbVectorOut["Class Probabilities"]
    ProbVector --> |output_type="class"| ArgMax["Argmax"]
    ArgMax --> ClassLabel["Class Label"]
    ProbVector --> |output_type="probability" & binary| BinProb["Probability of True Class"]
```

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:808-860]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:277-340]()

### Top-K Predictions

For multi-class problems, you can get top-K predictions using the `predict_topk` method:

```python
top_predictions = model.predict_topk(data, k=3, output_type="probability")
```

This returns an SFrame with columns:
- `id`: Index of the example
- `class`: Class label
- `probability` or `rank`: Probability or rank of the prediction

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:862-946]()

## Model Evaluation

The Drawing Classifier provides comprehensive evaluation metrics:

- Accuracy
- Precision
- Recall
- F1 score
- Confusion matrix
- ROC curve

```python
results = model.evaluate(test_data)
```

The evaluation results include both class-level metrics and overall model performance.

Sources: [src/toolkits/drawing_classifier/drawing_classifier.cpp:948-967]()

## Export to Core ML

The model can be exported to Core ML format for deployment on Apple platforms:

```python
model.export_coreml("MyDrawingClassifier.mlmodel")
```

The exported model contains:
- Model metadata (version, creation info)
- Neural network architecture
- Class labels
- Training parameters

Sources: 
- [src/toolkits/drawing_classifier/drawing_classifier.cpp:968-1023]()
- [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:256-275]()

## Implementation Details

### TensorFlow Implementation

The model's neural network is implemented using TensorFlow. The `DrawingClassifierTensorFlowModel` class handles:

1. Building the network architecture
2. Managing training and inference
3. Converting between TensorFlow and Core ML weight formats

Sources: [src/python/turicreate/toolkits/drawing_classifier/_tf_drawing_classifier.py:22-266]()

### Data Iterator

The data iterator provides batches of processed data for training and inference:

1. Converts input drawings to the standard format (28x28 grayscale)
2. Manages shuffling and batching
3. Handles class label encoding/decoding

Sources: 
- [src/toolkits/drawing_classifier/dc_data_iterator.cpp:21-175]()
- [src/toolkits/drawing_classifier/dc_data_iterator.hpp:18-342]()

## Usage Examples

### Basic Training Example

```python
import turicreate as tc

# Load data
data = tc.SFrame('drawing_data.sframe')

# Create model
model = tc.drawing_classifier.create(data, 
                                    target='label', 
                                    feature='drawing',
                                    max_iterations=200)

# Make predictions
predictions = model.predict(test_data)

# Export to Core ML
model.export_coreml('DrawingClassifier.mlmodel')
```

### Working with Stroke-Based Drawings

```python
# Stroke-based drawing example
stroke_drawing = [
    # First stroke
    [{'x': 10, 'y': 20}, {'x': 15, 'y': 25}, {'x': 20, 'y': 30}],
    # Second stroke
    [{'x': 30, 'y': 40}, {'x': 35, 'y': 45}]
]

# Convert to bitmap for visualization
bitmap = tc.drawing_classifier.util.draw_strokes(stroke_drawing)
```

Sources: [src/python/turicreate/toolkits/drawing_classifier/drawing_classifier.py:138-204]()

## Conclusion

The Drawing Classification system in Turi Create provides a comprehensive solution for recognizing hand-drawn sketches. It supports both bitmap and stroke-based inputs, offers pre-trained models for quick start, and provides easy export to Core ML for deployment on Apple platforms.

---

