<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Activity Classification · fetched 2026-11-19 -->

# Activity Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-format](.clang-format)
- [src/core/util/std/is_detected.hpp](src/core/util/std/is_detected.hpp)
- [src/ml/neural_net/CoreImageImage.hpp](src/ml/neural_net/CoreImageImage.hpp)
- [src/ml/neural_net/Image.hpp](src/ml/neural_net/Image.hpp)
- [src/ml/neural_net/Image_Portable.cpp](src/ml/neural_net/Image_Portable.cpp)
- [src/toolkits/activity_classification/ac_data_iterator.cpp](src/toolkits/activity_classification/ac_data_iterator.cpp)
- [src/toolkits/activity_classification/ac_data_iterator.hpp](src/toolkits/activity_classification/ac_data_iterator.hpp)
- [src/toolkits/activity_classification/activity_classifier.cpp](src/toolkits/activity_classification/activity_classifier.cpp)
- [src/toolkits/activity_classification/activity_classifier.hpp](src/toolkits/activity_classification/activity_classifier.hpp)
- [src/toolkits/activity_classification/class_registrations.cpp](src/toolkits/activity_classification/class_registrations.cpp)
- [src/toolkits/drawing_classifier/CMakeLists.txt](src/toolkits/drawing_classifier/CMakeLists.txt)
- [src/toolkits/drawing_classifier/class_registrations.cpp](src/toolkits/drawing_classifier/class_registrations.cpp)
- [src/toolkits/drawing_classifier/class_registrations.hpp](src/toolkits/drawing_classifier/class_registrations.hpp)
- [test/unity/toolkits/CMakeLists.txt](test/unity/toolkits/CMakeLists.txt)
- [test/unity/toolkits/activity_classifier/CMakeLists.txt](test/unity/toolkits/activity_classifier/CMakeLists.txt)
- [test/unity/toolkits/activity_classifier/test_activity_classifier.cxx](test/unity/toolkits/activity_classifier/test_activity_classifier.cxx)
- [test/unity/toolkits/coreml_export/CMakeLists.txt](test/unity/toolkits/coreml_export/CMakeLists.txt)

</details>



This document describes the Activity Classification toolkit in Turi Create, which allows classification of time series data from sensors into different activities or behaviors. This toolkit is particularly useful for applications like fitness tracking, gesture recognition, and human activity monitoring. For details on other machine learning capabilities, see [Machine Learning Toolkits](#4).

## Purpose and Overview

The Activity Classification system is designed to process time-series data organized in sessions (e.g., data from a single user during a continuous recording period). It uses a neural network architecture combining convolutional layers and LSTM (Long Short-Term Memory) layers to classify segments of sensor data into predefined activity categories.

Key capabilities include:
- Processing sensor data streams organized in sessions
- Automatic feature learning from raw sensor data
- Classification of activities with temporal context
- Export to CoreML for on-device inference on Apple platforms

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:20-307](), [src/toolkits/activity_classification/activity_classifier.cpp:26-754]()

## System Architecture

The Activity Classification toolkit is part of Turi Create's machine learning toolkits, specifically focused on time series analysis:

```mermaid
graph TD
    subgraph "Turi Create Framework"
        DataStructures["Data Structures (SFrame/SArray)"]
        ComputeBackends["Compute Backends"]
        MLToolkits["ML Toolkits"]
        CoreMLExport["CoreML Export"]
    end
    
    subgraph "ML Toolkits"
        CV["Computer Vision"]
        TimeSeries["Time Series"]
        Audio["Audio Analysis"]
        NeuralNet["Neural Networks"]
    end
    
    subgraph "Time Series"
        AC["activity_classifier"]
    end
    
    DataStructures --> MLToolkits
    ComputeBackends --> MLToolkits
    MLToolkits --> CoreMLExport
    MLToolkits --> CV
    MLToolkits --> TimeSeries
    MLToolkits --> Audio
    MLToolkits --> NeuralNet
    TimeSeries --> AC
```

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:21-22](), [src/toolkits/activity_classification/activity_classifier.cpp:25-43]()

### Core Components

The Activity Classification system consists of these core components:

```mermaid
classDiagram
    class ml_model_base
    class activity_classifier {
        -model_spec* nn_spec_
        -compute_context* training_compute_context_
        -model_backend* training_model_
        -data_iterator* training_data_iterator_
        -data_iterator* validation_data_iterator_
        +train(data, target, session_id, validation_data, opts)
        +predict(data, output_type)
        +classify(data, output_frequency)
        +predict_topk(data, output_type, k, output_frequency)
        +evaluate(data, metric)
        +export_to_coreml(filename, description, user_defined)
    }
    class data_iterator {
        <<interface>>
        +batch next_batch(batch_size)
        +bool has_next_batch()
        +void reset()
    }
    class simple_data_iterator {
        -preprocessed_data data_
        -size_t num_samples_per_prediction_
        -size_t num_predictions_per_chunk_
        +batch next_batch(batch_size)
    }
    
    ml_model_base <|-- activity_classifier
    data_iterator <|.. simple_data_iterator
    activity_classifier --> data_iterator : uses
```

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:21-305](), [src/toolkits/activity_classification/ac_data_iterator.hpp:24-209]()

## Data Processing Pipeline

The Activity Classification system processes time series data through a multi-stage pipeline:

```mermaid
flowchart LR
    RawData["Raw Sensor Data\n(SFrame)"] --> DataPrep["Data Preparation\n_activity_classifier_prepare_data()"]
    DataPrep --> DataIterator["data_iterator\nOrganizes data into batches"]
    DataIterator --> FeatureProcessing["Feature Processing\nReshape and normalize"]
    FeatureProcessing --> NeuralNet["Neural Network\nConv + LSTM + FC layers"]
    NeuralNet --> Prediction["Prediction\nActivity classes"]
```

### Data Organization

The system organizes data into a hierarchical structure:

| Level | Description | Example |
|-------|-------------|---------|
| Session | A continuous recording from one source | One user's workout |
| Chunk | A fixed-size segment from a session | 20 prediction windows |
| Prediction Window | The time unit for making predictions | 100 time steps |
| Sample | Individual sensor readings | Accelerometer X,Y,Z values |

Sources: [src/toolkits/activity_classification/ac_data_iterator.cpp:129-282](), [src/toolkits/activity_classification/ac_data_iterator.hpp:20-243]()

### Data Iterator

The `data_iterator` interface and `simple_data_iterator` implementation handle:

1. Preprocessing raw data to organize it by sessions
2. Chunking sessions into fixed-size windows
3. Providing batches of data for training and inference
4. Managing data augmentation during training

Key parameters:
- `prediction_window`: Number of time steps for each prediction
- `predictions_in_chunk`: Number of prediction windows in each chunk
- `batch_size`: Number of chunks processed in each training step

Sources: [src/toolkits/activity_classification/ac_data_iterator.hpp:24-161](), [src/toolkits/activity_classification/ac_data_iterator.cpp:452-683]()

## Model Architecture

The Activity Classification system uses a neural network architecture combining convolutional and recurrent layers:

```mermaid
flowchart TD
    Input["Input\nShape: (batch, features, 1, prediction_window*predictions_in_chunk)"]
    Reshape["Reshape Layer"]
    Conv1["Conv Layer\n64 filters, 5x1 kernel"]
    Pooling["Max Pooling\n2x1 kernel"]
    LSTM["LSTM Layer\n200 units"]
    FC1["Fully Connected\n128 units"]
    FC2["Output Layer\nnum_classes units"]
    
    Input --> Reshape
    Reshape --> Conv1
    Conv1 --> Pooling
    Pooling --> LSTM
    LSTM --> FC1
    FC1 --> FC2
```

Key architectural parameters:
- `NUM_CONV_FILTERS`: 64 (number of convolutional filters)
- `LSTM_HIDDEN_SIZE`: 200 (size of LSTM hidden state)
- `FULLY_CONNECTED_HIDDEN_SIZE`: 128 (size of fully connected layer)

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:50-54](), [src/toolkits/activity_classification/activity_classifier.cpp:913-990]()

## Training Process

The training process follows these steps:

```mermaid
flowchart TD
    Init["Initialize Model\ninit_model()"]
    PrepData["Prepare Data\ncreate_iterator()"]
    TrainLoop["Training Loop\niterate_training()"]
    Validate["Validation\ncompute_validation_metrics()"]
    Evaluate["Evaluation\nevaluate()"]
    Finalize["Finalize Training\nfinalize_training()"]
    
    Init --> PrepData
    PrepData --> TrainLoop
    TrainLoop --> Validate
    Validate --> TrainLoop
    TrainLoop --> Evaluate
    Evaluate --> Finalize
```

### Training API

The main training method is `train()`, which takes:
- `data`: SFrame containing the time series data
- `target_column_name`: Column containing activity labels
- `session_id_column_name`: Column containing session identifiers
- `validation_data`: Data for validation during training
- `opts`: Training options

Training options include:
- `prediction_window`: Time steps per prediction
- `batch_size`: Number of chunks per training step
- `max_iterations`: Maximum number of training epochs
- `random_seed`: Seed for weight initialization

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:333-362](), [src/toolkits/activity_classification/activity_classifier.hpp:43-45]()

## Inference and Prediction

The Activity Classification system provides multiple methods for inference:

### Prediction Methods

| Method | Description | Return Value |
|--------|-------------|--------------|
| `predict` | Basic prediction method | SArray of class labels or probability vectors |
| `predict_per_window` | Predictions for each window | SFrame with window-level predictions |
| `classify` | Returns both class and probability | SFrame with class labels and probabilities |
| `predict_topk` | Top-k predictions | SFrame with top-k classes and probabilities/ranks |

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:416-701](), [src/toolkits/activity_classification/activity_classifier.hpp:46-54]()

### Inference Pipeline

```mermaid
flowchart LR
    InputData["Input Data\n(SFrame)"] --> CreateIterator["Create Iterator\ncreate_iterator()"]
    CreateIterator --> PerformInference["Perform Inference\nperform_inference()"]
    PerformInference --> ProcessResults["Process Results\nFormat output based on method"]
    ProcessResults --> ReturnOutput["Return Output\n(SArray/SFrame)"]
```

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:416-498]()

## CoreML Export

The Activity Classification system can export trained models to CoreML format for deployment on Apple devices:

```mermaid
flowchart LR
    TuriModel["Activity Classifier\nnn_spec_"] --> ExportMethod["export_to_coreml()\nexport_activity_classifier_model()"]
    ExportMethod --> CoreMLModel["CoreML Model\n.mlmodel file"]
    CoreMLModel --> AppleDevices["iOS/macOS\nApplications"]
```

### Export Process

The `export_to_coreml` method:
1. Converts the model architecture to CoreML format
2. Transfers trained weights to the CoreML model
3. Adds metadata about features, classes, and parameters
4. Saves the model to a file (optional)

Key metadata included in the exported model:
- Feature column names
- Activity class labels
- Prediction window size
- Session identifier column name

Sources: [src/toolkits/activity_classification/activity_classifier.cpp:717-754](), [src/toolkits/activity_classification/activity_classifier.hpp:52-54]()

## Example Usage Flow

The typical workflow for using the Activity Classification system:

1. Prepare time series data in an SFrame with feature columns, session ID, and target labels
2. Split data into training and validation sets
3. Train the model with appropriate hyperparameters
4. Evaluate model performance
5. Use the model for predictions
6. Export to CoreML for mobile deployment

Sources: [src/toolkits/activity_classification/activity_classifier.hpp:66-238]()

---

