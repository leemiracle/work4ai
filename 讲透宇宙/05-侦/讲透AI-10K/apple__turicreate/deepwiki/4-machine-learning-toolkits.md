<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · page 4 Machine Learning Toolkits · fetched 2026-11-19 -->

# Machine Learning Toolkits

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [LinuxGPU.md](LinuxGPU.md)
- [README.md](README.md)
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
- [userguide/README.md](userguide/README.md)
- [userguide/SUMMARY.md](userguide/SUMMARY.md)
- [userguide/image_classifier/advanced-usage.md](userguide/image_classifier/advanced-usage.md)
- [userguide/image_classifier/export-coreml.md](userguide/image_classifier/export-coreml.md)
- [userguide/image_similarity/export-coreml.md](userguide/image_similarity/export-coreml.md)
- [userguide/style_transfer/README.md](userguide/style_transfer/README.md)
- [userguide/style_transfer/how-it-works.md](userguide/style_transfer/how-it-works.md)
- [userguide/style_transfer/images/stylized_sframe.png](userguide/style_transfer/images/stylized_sframe.png)

</details>



This page provides an overview of the machine learning toolkits available in Turi Create. The toolkits provide high-level interfaces for solving specific machine learning tasks, abstracting away much of the complexity involved in model selection, feature engineering, and hyperparameter tuning.

For information about system architecture and design, see [System Architecture](#2). For details on the build system, see [Build System](#3).

## Toolkit Architecture

The machine learning toolkits in Turi Create follow a common architectural pattern. Each toolkit provides a `create()` function to create a model, and each model has methods for making predictions, evaluating performance, and exporting to Core ML.

```mermaid
classDiagram
    class Model {
        +_native_name()
        +save(location)
        +summary()
        +__repr__()
    }
    
    class CustomModel {
        +_get_version()
        +_get_native_state()
        +_native_name()
        +_load_version()
        +save(location)
        +summary()
    }
    
    class ImageClassifier {
        +predict()
        +classify()
        +predict_topk()
        +evaluate()
        +export_coreml()
    }
    
    class ActivityClassifier {
        +predict()
        +classify()
        +predict_topk()
        +evaluate()
        +export_coreml()
    }
    
    class ObjectDetector {
        +predict()
        +evaluate()
        +export_coreml()
    }
    
    class ImageSimilarity {
        +query()
        +similarity_graph()
        +export_coreml()
    }
    
    class StyleTransfer {
        +stylize()
        +export_coreml()
    }
    
    Model <|-- CustomModel
    CustomModel <|-- ImageClassifier
    CustomModel <|-- ActivityClassifier
    CustomModel <|-- ObjectDetector
    CustomModel <|-- ImageSimilarity
    CustomModel <|-- StyleTransfer
```

Sources: [src/python/turicreate/toolkits/_model.py:304-505](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:362-420](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:213-255](). [src/python/turicreate/toolkits/image_similarity/image_similarity.py:209-250]().

## Toolkit Categories

Turi Create provides toolkits for a variety of machine learning tasks. These can be grouped by the type of data they process and the tasks they solve.

### Computer Vision Toolkits

```mermaid
graph TD
    subgraph "Computer Vision Toolkits"
        ImgClass["Image Classifier<br>(image_classifier)"]
        ImgSim["Image Similarity<br>(image_similarity)"]
        ObjDet["Object Detector<br>(object_detector)"]
        OneShotObjDet["One-Shot Object Detector<br>(one_shot_object_detector)"]
        StyleTrans["Style Transfer<br>(style_transfer)"]
        DrawClass["Drawing Classifier<br>(drawing_classifier)"]
    end
    
    ImgClass -->|"Uses"| FeatureExtraction["Feature Extraction<br>(ResNet, SqueezeNet, VisionFeaturePrint)"]
    ImgSim -->|"Uses"| FeatureExtraction
    ObjDet -->|"Uses"| YOLO["YOLO Model<br>(darknet-yolo)"]
    OneShotObjDet -->|"Augments data"| SyntheticGen["Synthetic Data Generation"]
    OneShotObjDet -->|"Uses"| ObjDet
    StyleTrans -->|"Uses"| NeuralStyleTransfer["Neural Style Transfer"]
    DrawClass -->|"Uses"| FeatureExtraction
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/image_similarity/image_similarity.py:25-151](). [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-95](). [userguide/style_transfer/README.md:1-159]().

### Audio and Sensor Toolkits

```mermaid
graph TD
    subgraph "Audio and Sensor Toolkits"
        SoundClass["Sound Classifier<br>(sound_classifier)"]
        ActivityClass["Activity Classifier<br>(activity_classifier)"]
    end
    
    SoundClass -->|"Uses"| AudioFeatures["Audio Feature Extraction"]
    ActivityClass -->|"Uses"| LSTM["LSTM Neural Network"]
    ActivityClass -->|"Processes"| SensorData["Sensor Time Series<br>(Accelerometer, Gyroscope)"]
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:23-145](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201]().

### Text and Structured Data Toolkits

```mermaid
graph TD
    subgraph "Text and Structured Data Toolkits"
        TextClass["Text Classifier<br>(text_classifier)"]
        Recommender["Recommender<br>(recommender)"]
        ClassifierKit["General Classifiers<br>(logistic_classifier, etc.)"]
        RegressionKit["Regression Models<br>(linear_regression, etc.)"]
        ClusterKit["Clustering<br>(kmeans, dbscan)"]
    end
    
    TextClass -->|"Uses"| NLP["Text Feature Extraction"]
    ClassifierKit -->|"Supports"| MultipleMethods["Multiple Methods<br>(SVM, Random Forest, etc.)"]
    RegressionKit -->|"Supports"| RegressionMethods["Multiple Methods<br>(Linear, Boosted Trees, etc.)"]
```

Sources: [userguide/SUMMARY.md:1-77](). [userguide/README.md:60-69]().

## Common Toolkit Interface

Most toolkits follow a common pattern for model creation, prediction, and evaluation:

```mermaid
sequenceDiagram
    participant User
    participant Toolkit as "Toolkit Module"
    participant Model as "Model Object"
    participant CoreML as "Core ML Export"
    
    User->>Toolkit: create(dataset, parameters)
    Note over Toolkit: Process input data
    Note over Toolkit: Extract features
    Note over Toolkit: Train model
    Toolkit-->>User: model
    
    User->>Model: predict(new_data)
    Model-->>User: predictions
    
    User->>Model: evaluate(test_data)
    Model-->>User: evaluation metrics
    
    User->>Model: export_coreml('model.mlmodel')
    Model->>CoreML: Export model to Core ML format
    CoreML-->>User: Core ML model file
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201](). [userguide/image_classifier/export-coreml.md:1-33]().

## Toolkit Listing and Features

Below is a comprehensive list of the ML toolkits in Turi Create, with their key features and capabilities:

| Toolkit | Primary Class | Task | Input Data Type | GPU Support | Core ML Export |
|---------|---------------|------|----------------|-------------|----------------|
| Image Classifier | `ImageClassifier` | Classify images into categories | Images | Yes | Yes |
| Object Detector | `ObjectDetector` | Detect and locate objects in images | Images with annotations | Yes | Yes |
| One-Shot Object Detector | `OneShotObjectDetector` | Detect objects with minimal training examples | Single example image | Yes | Yes |
| Image Similarity | `ImageSimilarityModel` | Find similar images | Images | Yes | Yes |
| Style Transfer | `StyleTransfer` | Apply artistic styles to images | Content and style images | Yes | Yes |
| Drawing Classifier | `DrawingClassifier` | Classify hand-drawn sketches | Stroke or bitmap drawings | Yes | Yes |
| Activity Classifier | `ActivityClassifier` | Classify activities from sensor data | Time series data | Yes | Yes |
| Sound Classifier | `SoundClassifier` | Classify audio clips | Audio data | Yes | Yes |
| Text Classifier | `TextClassifier` | Classify text | Text data | No | Yes |
| Recommender | Various recommender models | Recommend items to users | User-item interaction data | No | Yes |
| Classifiers | Various classifier models | General classification | Tabular data | No | Yes |
| Regression | Various regression models | Predict numeric values | Tabular data | No | Yes |
| Clustering | Various clustering models | Group similar items | Tabular data | No | No |

Sources: [README.md:22-38](). [userguide/README.md:60-69](). [LinuxGPU.md:1-27]().

## Toolkit Creation Pattern

Most toolkits follow a common pattern for model creation. Here's a typical example:

```python
# For image classification
model = tc.image_classifier.create(data, target='label')

# For activity classification
model = tc.activity_classifier.create(data, session_id='session_id', target='activity')

# For object detection
model = tc.object_detector.create(data, annotations='annotations', feature='image')

# For one-shot object detection
model = tc.one_shot_object_detector.create(image, 'target_label')
```

Sources: [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201](). [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:23-95]().

## Feature Extraction and Transfer Learning

Many of the visual toolkits use pre-trained neural networks for feature extraction. This technique, known as transfer learning, allows for high-quality models with less training data.

```mermaid
flowchart TD
    subgraph "Feature Extraction Process"
        Input["Input Data<br>(Images)"]
        PretrainedModel["Pre-trained Model<br>(ResNet-50, SqueezeNet, VisionFeaturePrint)"]
        Features["Extracted Features"]
        CustomModel["Custom Model<br>(Classifier, Similarity, etc.)"]
        Output["Output<br>(Predictions)"]
    end
    
    Input -->|"Preprocess"| PretrainedModel
    PretrainedModel -->|"Extract Features"| Features
    Features -->|"Train"| CustomModel
    CustomModel -->|"Predict"| Output
```

Sources: [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-261](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:243-295]().

## GPU Acceleration

Turi Create supports GPU acceleration for many of its toolkits, which can significantly speed up model training.

```mermaid
graph TD
    subgraph "GPU Support Matrix"
        GPU["GPU Acceleration"]
        
        subgraph "macOS"
            MacOS["macOS 10.13+"]
            MacOS10_14["macOS 10.14+ discrete GPUs<br>macOS 10.15+ integrated GPUs"]
        end
        
        subgraph "Linux"
            Linux["Linux NVIDIA GPUs"]
        end
    end
    
    GPU --- MacOS
    GPU --- MacOS10_14
    GPU --- Linux
    
    MacOS -->|"Supports"| ImgClass["Image Classification"]
    MacOS -->|"Supports"| ImgSim["Image Similarity"]
    MacOS -->|"Supports"| SoundClass["Sound Classification"]
    
    MacOS10_14 -->|"Supports"| ActClass["Activity Classification"]
    MacOS10_14 -->|"Supports"| ObjDet["Object Detection"]
    MacOS10_14 -->|"Supports"| OneShotObjDet["One Shot Object Detection"]
    MacOS10_14 -->|"Supports"| StyleTrans["Style Transfer"]
    
    Linux -->|"Supports"| ActClass
    Linux -->|"Supports"| DrawClass["Drawing Classification"]
    Linux -->|"Supports"| ImgClass
    Linux -->|"Supports"| ImgSim
    Linux -->|"Supports"| ObjDet
    Linux -->|"Supports"| OneShotObjDet
    Linux -->|"Supports"| SoundClass
    Linux -->|"Supports"| StyleTrans
```

Sources: [README.md:125-141](). [LinuxGPU.md:1-27](). [userguide/image_classifier/advanced-usage.md:68-86]().

## Core ML Integration

A key feature of Turi Create is its ability to export models to Core ML format for use in iOS, macOS, watchOS, and tvOS applications.

```mermaid
flowchart LR
    subgraph "Core ML Export Process"
        TuriModel["Turi Create Model"]
        ExportMethod["export_coreml() Method"]
        CoreMLModel["Core ML Model (.mlmodel)"]
        XcodeIntegration["Xcode Integration"]
        iOSApp["iOS/macOS Application"]
    end
    
    TuriModel -->|"Call"| ExportMethod
    ExportMethod -->|"Generate"| CoreMLModel
    CoreMLModel -->|"Import into"| XcodeIntegration
    XcodeIntegration -->|"Use in"| iOSApp
```

Sources: [userguide/image_classifier/export-coreml.md:1-33](). [userguide/image_similarity/export-coreml.md:1-33](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-275]().

## Data Handling and Preprocessing

Turi Create toolkits handle various forms of data preprocessing automatically, including feature extraction from images, audio, and text.

```mermaid
flowchart TD
    subgraph "Data Handling"
        Input["Input Data<br>(Various Formats)"]
        
        subgraph "Data Structures"
            SFrame["SFrame<br>(Tabular Data)"]
            SArray["SArray<br>(Column Data)"]
            Image["Image<br>(Image Data)"]
        end
        
        FeatureExtraction["Feature Extraction<br>(get_deep_features)"]
        ModelReady["Model-Ready Features"]
    end
    
    Input -->|"Load into"| SFrame
    SFrame -->|"Extract column"| SArray
    SArray -->|"Process"| FeatureExtraction
    FeatureExtraction -->|"Generate"| ModelReady
    ModelReady -->|"Used by"| Models["ML Models"]
```

Sources: [src/python/turicreate/toolkits/image_analysis/image_analysis.py:196-261](). [src/python/turicreate/toolkits/_internal_utils.py:95-124]().

## Advanced Toolkit Usage

Many toolkits provide advanced options for finer control over model creation and prediction:

```mermaid
flowchart TD
    subgraph "Advanced Usage Examples"
        ImgClassAdv["Image Classifier Advanced Usage"]
        GPUConfig["GPU Configuration"]
        CustomFeatures["Custom Feature Extraction"]
        Annotation["Data Annotation Tools"]
    end
    
    ImgClassAdv -->|"Includes"| ModelOptions["Model Options<br>(model='resnet-50'/'squeezenet_v1.1')"]
    ImgClassAdv -->|"Includes"| GPUConfig
    GPUConfig -->|"Configure with"| GPUSettings["tc.config.set_num_gpus()"]
    ImgClassAdv -->|"Includes"| Annotation
    Annotation -->|"Use"| AnnotationTool["tc.image_classifier.annotate()"]
```

Sources: [userguide/image_classifier/advanced-usage.md:1-86](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226]().

## Implementation Details

The ML toolkits are implemented using a combination of Python, C++, and TensorFlow. The high-level interfaces are in Python, while performance-critical components are implemented in C++ or TensorFlow.

```mermaid
flowchart TD
    subgraph "Implementation Stack"
        PythonAPI["Python API Layer"]
        CppBackend["C++ Backend"]
        TensorFlow["TensorFlow Models"]
        GPUAcceleration["GPU Acceleration Layer"]
    end
    
    PythonAPI -->|"Calls"| CppBackend
    PythonAPI -->|"Uses"| TensorFlow
    CppBackend -->|"Utilizes"| GPUAcceleration
    TensorFlow -->|"Utilizes"| GPUAcceleration
```

Sources: [src/python/turicreate/toolkits/_tf_model.py:14-96](). [src/python/turicreate/toolkits/image_classifier/image_classifier.py:36-226](). [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:27-201]().

## Model Saving and Loading

All models created with Turi Create toolkits can be saved and loaded using common methods:

```python
# Save a model
model.save('my_model')

# Load a model
loaded_model = tc.load_model('my_model')
```

Sources: [src/python/turicreate/toolkits/_model.py:506-526](). [src/python/turicreate/toolkits/_model.py:33-166]().

## Further Resources

For more detailed information on specific toolkits, refer to the following resources:

- [Computer Vision](#4.1) - More details on image classification, object detection, and other vision toolkits
- [Time Series Analysis](#4.2) - Information on activity classification and other time series toolkits
- [Audio Analysis](#4.3) - Documentation for sound classification toolkit
- [Core ML Export](#5.1) - Details on exporting models to Core ML format
- [API Documentation](https://apple.github.io/turicreate/docs/api/) - Complete API documentation for all toolkits

Sources: [userguide/SUMMARY.md:1-77](). [userguide/README.md:1-93]().

---

