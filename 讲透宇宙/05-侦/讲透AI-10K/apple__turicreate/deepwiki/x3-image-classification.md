<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Image Classification · fetched 2026-11-19 -->

# Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/python/doc/source/turicreate.toolkits.image_analysis.rst](src/python/doc/source/turicreate.toolkits.image_analysis.rst)
- [src/python/turicreate/test/test_activity_classifier.py](src/python/turicreate/test/test_activity_classifier.py)
- [src/python/turicreate/test/test_image_classifier.py](src/python/turicreate/test/test_image_classifier.py)
- [src/python/turicreate/test/test_image_similarity.py](src/python/turicreate/test/test_image_similarity.py)
- [src/python/turicreate/test/test_one_shot_object_detector.py](src/python/turicreate/test/test_one_shot_object_detector.py)
- [src/python/turicreate/toolkits/_data_zoo.py](src/python/turicreate/toolkits/_data_zoo.py)
- [src/python/turicreate/toolkits/_internal_utils.py](src/python/turicreate/toolkits/_internal_utils.py)
- [src/python/turicreate/toolkits/_model.py](src/python/turicreate/toolkits/_model.py)
- [src/python/turicreate/toolkits/_tf_model.py](src/python/turicreate/toolkits/_tf_model.py)
- [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py](src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py)
- [src/python/turicreate/toolkits/image_analysis/__init__.py](src/python/turicreate/toolkits/image_analysis/__init__.py)
- [src/python/turicreate/toolkits/image_analysis/image_analysis.py](src/python/turicreate/toolkits/image_analysis/image_analysis.py)
- [src/python/turicreate/toolkits/image_classifier/image_classifier.py](src/python/turicreate/toolkits/image_classifier/image_classifier.py)
- [src/python/turicreate/toolkits/image_similarity/image_similarity.py](src/python/turicreate/toolkits/image_similarity/image_similarity.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py](src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_augmentation.py)
- [src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py](src/python/turicreate/toolkits/one_shot_object_detector/util/_error_handling.py)
- [src/toolkits/image_deep_feature_extractor/CMakeLists.txt](src/toolkits/image_deep_feature_extractor/CMakeLists.txt)
- [src/toolkits/image_deep_feature_extractor/class_registrations.cpp](src/toolkits/image_deep_feature_extractor/class_registrations.cpp)
- [src/toolkits/image_deep_feature_extractor/class_registrations.hpp](src/toolkits/image_deep_feature_extractor/class_registrations.hpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.cpp)
- [src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp](src/toolkits/image_deep_feature_extractor/image_deep_feature_extractor_toolkit.hpp)
- [src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.hpp)
- [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm](src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm)

</details>



This document provides a technical overview of the Image Classification toolkit in Turi Create. This toolkit enables you to train models that can classify images based on their visual content. For related functionality, see [Image Similarity](#4.1.3) for finding similar images, [Object Detection](#4.1.1) for detecting and localizing objects within images, and [Drawing Classification](#4.1.4) for classifying hand-drawn sketches.

## Purpose and Capabilities

The Image Classification toolkit creates models that predict categorical labels for images. It uses transfer learning with pre-trained deep neural networks to achieve good performance without requiring large datasets or extensive training time. The resulting models can be:

- Used to make predictions on new images
- Evaluated for classification performance
- Exported to Core ML format for deployment on Apple devices

## Architecture and Components

The Image Classification architecture combines pre-trained feature extraction with a trainable classifier:

```mermaid
graph TD
    subgraph "Image Classification Architecture"
        Images[/"Input Images"/] --> FeatureExtractor["Feature Extractor"]
        Labels[/"Class Labels"/] --> Classifier["Logistic Classifier"]
        FeatureExtractor --> Features["Deep Features"]
        Features --> Classifier
        Classifier --> Model["Image Classifier Model"]
        Model --> Predict["Predictions"]
        Model --> Export["CoreML Export"]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:34-344](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-260]()

### Key Components

1. **Feature Extractor**: Extracts meaningful features from images using a pre-trained deep neural network
2. **Logistic Classifier**: Trains on the extracted features to make predictions
3. **ImageClassifier Model**: Combines the feature extractor and classifier into a single model

The following diagram shows the detailed class structure:

```mermaid
classDiagram
    class ImageClassifier {
        -__proxy__: PythonProxy
        +classifier: LogisticClassifier
        +feature_extractor: FeatureExtractor
        +model: string
        +input_image_shape: tuple
        +predict()
        +classify()
        +evaluate()
        +predict_topk()
        +export_coreml()
    }
    
    class FeatureExtractor {
        +extract_features()
    }
    
    class LogisticClassifier {
        +predict()
        +predict_probability()
        +predict_topk()
    }
    
    ImageClassifier --> FeatureExtractor: uses
    ImageClassifier --> LogisticClassifier: uses
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:363-448](), [src/python/turicreate/toolkits/_model.py:431-505]()

## Creating an Image Classifier

The main entry point is the `create()` function which processes input data, extracts features, and trains a classifier:

```mermaid
sequenceDiagram
    participant User
    participant create as tc.image_classifier.create()
    participant extractor as Feature Extractor
    participant classifier as LogisticClassifier
    
    User->>create: SFrame(images, labels)
    create->>extractor: Extract features from images
    extractor->>create: Return extracted features
    create->>classifier: Train on extracted features
    classifier->>create: Return trained classifier
    create->>User: Return ImageClassifier model
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-361]()

### Feature Extraction Options

The toolkit supports several pre-trained deep learning models for feature extraction:

| Model | Description | Input Shape | Feature Size | File Size | Platform Requirements |
|-------|-------------|-------------|--------------|-----------|------------------------|
| resnet-50 | Deep residual network | (3, 224, 224) | 2048 | ~90MB | All platforms |
| squeezenet_v1.1 | Compact CNN architecture | (3, 227, 227) | 1000 | ~4.7MB | All platforms |
| VisionFeaturePrint_Scene | OS-native feature extractor | (3, 299, 299) | 2048 | ~41KB | macOS 10.14+, iOS 12.0+ |

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:147-163](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:20-24]()

### Internal Implementation Flow

The following diagram shows the detailed flow during model creation:

```mermaid
graph TD
    subgraph "image_classifier.create() flow"
        Create["create()"] --> ValidateInput["Validate input parameters"]
        ValidateInput --> DetectFeature["Determine feature column type"]
        DetectFeature -->|Image type| ExtractFeatures["Extract features using feature_extractor"]
        DetectFeature -->|Already extracted| UseFeatures["Use provided features"]
        ExtractFeatures --> TrainClassifier["Train logistic classifier"]
        UseFeatures --> TrainClassifier
        TrainClassifier --> CreateModel["Create ImageClassifier instance"]
    end
    
    subgraph "Feature extraction implementation"
        ExtractFeatures --> SelectModel["Select pre-trained model"]
        SelectModel --> ProcessBatches["Process images in batches"]
        ProcessBatches --> ReturnFeatures["Return feature vectors"]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:226-360](), [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:384-386]()

## Using the Image Classifier

The ImageClassifier model provides several methods for inference and evaluation:

### Prediction Methods

| Method | Description | Output |
|--------|-------------|--------|
| `predict()` | Predict class labels or probability vectors | SArray |
| `predict_topk()` | Get top-k predictions with probabilities or ranks | SFrame |
| `classify()` | Get both predictions and probabilities | SFrame |
| `evaluate()` | Compute evaluation metrics (accuracy, precision, recall, etc.) | Dict |

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:425-448](), [src/python/turicreate/test/test_image_classifier.py:182-205]()

### Prediction Process

```mermaid
graph LR
    subgraph "Prediction Pipeline"
        Input["Input Image"] --> Resize["Resize to model input shape"]
        Resize --> ExtractFeatures["Extract features"]
        ExtractFeatures --> Classify["Apply logistic classifier"]
        Classify --> Output["Output prediction"]
    end
```

Sources: [src/python/turicreate/test/test_image_classifier.py:246-270]()

## Core ML Export

The model can be exported to Core ML format for deployment on Apple devices:

```mermaid
graph TD
    subgraph "CoreML Export Process"
        ICModel["ImageClassifier Model"] --> Export["export_coreml()"]
        Export --> MLModel["CoreML Model"]
        MLModel --> iOS["iOS/macOS App"]
    end
    
    subgraph "Exported Model Components"
        MLModel --> FeatureExtractor["Neural Network Feature Extractor"]
        MLModel --> Classifier["Classifier Layer"]
        MLModel --> Metadata["Model Metadata"]
    end
```

Sources: [src/python/turicreate/test/test_image_classifier.py:225-244](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:376-392]()

The exported CoreML model includes:
- The feature extraction neural network
- A classifier layer
- Metadata including class names, feature column name, and Turi Create version

## Implementation Details

### Feature Extraction 

The feature extraction process uses pre-trained neural networks to convert images into numerical feature vectors:

```mermaid
graph TD
    subgraph "Feature Extraction Implementation"
        Image["Input Image"] --> Preprocess["Preprocess Image (resize, normalize)"]
        Preprocess --> ForwardPass["Run neural network forward pass"]
        ForwardPass --> ExtractLayer["Extract features from specific layer"]
        ExtractLayer --> FeatureVector["Feature vector"]
    end
```

On macOS, the feature extraction can leverage GPU acceleration through Metal Performance Shaders when available.

Sources: [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:166-376](), [src/python/turicreate/toolkits/image_analysis/image_analysis.py:100-193]()

### ImageClassifier Class Structure

The `ImageClassifier` class is a custom model that inherits from `_CustomModel` and uses the Python proxy pattern to maintain state:

```mermaid
graph TD
    subgraph "ImageClassifier Class Hierarchy"
        CustomModel["_CustomModel"] --> ImageClassifier["ImageClassifier"]
        PythonProxy["PythonProxy"] --> State["Internal State Dictionary"]
        ImageClassifier --> PythonProxy
    end
    
    subgraph "State Contents"
        State --> Classifier["classifier: LogisticClassifier"]
        State --> FeatureExtractor["feature_extractor: FeatureExtractor"]
        State --> Model["model: string"]
        State --> InputShape["input_image_shape: tuple"]
        State --> Classes["classes: list"]
        State --> Other["Other metadata..."]
    end
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:363-423](), [src/python/turicreate/toolkits/_model.py:322-357]()

## Usage Example

Here's a simplified workflow for using the Image Classification toolkit:

1. Create a dataset with images and labels
2. Train a model using `tc.image_classifier.create()`
3. Make predictions with `model.predict()` or `model.classify()`
4. Evaluate model performance with `model.evaluate()`
5. Export the model to Core ML using `model.export_coreml()`

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:207-225](), [src/python/turicreate/test/test_image_classifier.py:326-343]()

## Performance Considerations

- The feature extraction step is computationally intensive but only performed once during training
- Batch size can be adjusted to manage memory usage vs. performance tradeoffs
- Model size varies significantly based on the chosen feature extractor
- VisionFeaturePrint_Scene offers the smallest exported model size but has platform restrictions
- For mobile deployment, SqueezeNet provides a good balance of accuracy and model size

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:199-202](), [src/toolkits/image_deep_feature_extractor/mlmodel_image_feature_extractor.mm:166-194]()

---

