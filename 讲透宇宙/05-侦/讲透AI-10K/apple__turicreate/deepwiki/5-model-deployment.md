<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · page 5 Model Deployment · fetched 2026-11-19 -->

# Model Deployment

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



This page documents the process of deploying trained Turi Create models for use in applications, with a particular focus on exporting models to Core ML format for deployment on Apple platforms (iOS, macOS, watchOS, and tvOS). This section covers the export mechanisms, model-specific configuration options, and basic integration patterns.

For information about creating models, see the individual toolkit documentation sections. For detailed information about Core ML export options for specific model types, see the respective toolkit subsections like [Core ML Export for Image Classifier](#5.1) and [Apple Platform Integration](#5.2).

## Export Process Overview

All models created with Turi Create can be exported to Core ML format through a standardized process. Each model class implements an `export_coreml()` method that handles the conversion to the appropriate Core ML model type.

```mermaid
flowchart LR
    subgraph "Turi Create Model Training"
        RawData["Raw Data"]
        TCModel["Turi Create Model"]
        Training["model = tc.create(...)"]
        RawData --> Training
        Training --> TCModel
    end
    
    subgraph "Model Export"
        ExportMethod["model.export_coreml()"]
        MLModel[".mlmodel File"]
        TCModel --> ExportMethod
        ExportMethod --> MLModel
    end
    
    subgraph "Apple Platform Deployment"
        XcodeProject["Xcode Project"]
        AppCode["Application Code"]
        MLFramework["Core ML/Vision Framework"]
        AppDeployment["iOS/macOS/watchOS/tvOS App"]
        
        MLModel --> XcodeProject
        XcodeProject --> AppCode
        AppCode --> MLFramework
        MLFramework --> AppDeployment
    end
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:208-255]()

## Supported Model Types

The following Turi Create model types can be exported to Core ML:

| Model Type | Core ML Model Type | Primary Use Case | Export Method |
|------------|-------------------|------------------|---------------|
| Image Classifier | Neural Network Classifier | Classify images into categories | `model.export_coreml(filename)` |
| Image Similarity | Neural Network | Find similar images | `model.export_coreml(filename)` |
| Object Detector | Neural Network | Detect objects in images | `model.export_coreml(filename, include_non_maximum_suppression=True)` |
| One Shot Object Detector | Neural Network | Detect objects with limited examples | `model.export_coreml(filename, include_non_maximum_suppression=True)` |
| Activity Classifier | Neural Network Sequence Classifier | Classify time series data from sensors | `model.export_coreml(filename)` |
| Style Transfer | Neural Network | Apply artistic styles to images | `model.export_coreml(filename)` |
| Drawing Classifier | Neural Network Classifier | Classify hand-drawn sketches | `model.export_coreml(filename)` |
| Sound Classifier | Neural Network Classifier | Classify audio clips | `model.export_coreml(filename)` |

Sources: [README.md:19-38](), [userguide/SUMMARY.md:20-48]()

## Export to Core ML

The export process varies slightly for each model type, but follows a common pattern. Here's the standard export process:

```mermaid
flowchart TD
    subgraph "Core ML Export Process"
        direction LR
        model["Trained Model"]
        export["model.export_coreml(filename)"]
        metadata["Add Metadata"]
        transform["Transform Model Format"]
        mlmodel[".mlmodel File"]
        
        model --> export
        export --> metadata
        metadata --> transform
        transform --> mlmodel
    end
    
    subgraph "Common Metadata Added"
        direction TB
        version["TuriCreate Version"]
        platform["Platform Information"]
        modelType["Model Type"]
        modelParams["Model Parameters"]
        classes["Class Labels (if applicable)"]
        description["Short Description"]
    end
    
    metadata --- Common
    Common --- version
    Common --- platform
    Common --- modelType
    Common --- modelParams
    Common --- classes
    Common --- description
```

Sources: [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/_coreml_utils.py]()

### Basic Export Example

To export any trained model to Core ML format, use the `export_coreml()` method:

```python
# Train a model
model = tc.image_classifier.create(data, target='label')

# Export to Core ML
model.export_coreml('MyClassifier.mlmodel')
```

Sources: [userguide/image_classifier/export-coreml.md:1-10](), [README.md:38-60]()

## Model-Specific Export Options

Different model types have specific options available during export to customize the resulting Core ML model.

### Image Classifier Export

Image classifiers are exported as neural networks that transform an input image into a probability distribution over the classes.

```python
# Export an image classifier
model.export_coreml('MyImageClassifier.mlmodel')
```

Sources: [src/python/turicreate/test/test_image_classifier.py:226-243](), [userguide/image_classifier/export-coreml.md:1-33]()

### Object Detector Export

Object detectors can be exported with or without non-maximum suppression, which filters overlapping bounding boxes.

```python
# Export with non-maximum suppression (default)
model.export_coreml('MyObjectDetector.mlmodel', include_non_maximum_suppression=True)

# Export without non-maximum suppression
model.export_coreml('MyObjectDetector.mlmodel', include_non_maximum_suppression=False)
```

Sources: [src/python/turicreate/test/test_one_shot_object_detector.py:208-254]()

### Activity Classifier Export

Activity classifiers are exported as sequence models that can process time series data.

```python
# Export an activity classifier
model.export_coreml('MyActivityClassifier.mlmodel')
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:483-512](), [userguide/activity_classifier/export_coreml.md]()

### Image Similarity Export

Image similarity models are exported as neural networks that extract features from images for comparison.

```python
# Export an image similarity model
model.export_coreml('MyImageSimilarityModel.mlmodel')
```

Sources: [src/python/turicreate/test/test_image_similarity.py:226-270](), [userguide/image_similarity/export-coreml.md:1-31]()

### Style Transfer Export

Style transfer models are exported as neural networks that transform input images according to learned styles.

```python
# Export a style transfer model
model.export_coreml('MyStyleTransfer.mlmodel')
```

Sources: [userguide/style_transfer/README.md:40](), [userguide/style_transfer/export-coreml.md]()

### One-Shot Object Detector Export

One-shot object detectors have similar export options to regular object detectors.

```python
# Export with confidence threshold and IoU threshold options
model.export_coreml('MyOneShotDetector.mlmodel', 
                   include_non_maximum_suppression=True,
                   confidence_threshold=0.25,
                   iou_threshold=0.45)
```

Sources: [src/python/turicreate/toolkits/one_shot_object_detector/one_shot_object_detector.py:208-255]()

## Core ML Model Structure and Metadata

When a model is exported to Core ML format, the export process adds important metadata to help identify and use the model.

```mermaid
classDiagram
    class CoreMLModel {
        +MLModel model
        +user_defined_metadata dict
        +short_description string
        +predict(input) output
    }
    
    class TuriCreateMetadata {
        +version string
        +type string
        +platform string
        +model_type string
        +feature_column string
        +target_column string
        +classes array
        +training_iterations int
        +model_parameters dict
    }
    
    CoreMLModel --> TuriCreateMetadata : contains
```

Sources: [src/python/turicreate/test/test_activity_classifier.py:488-512](), [src/python/turicreate/test/test_image_classifier.py:226-243](), [src/python/turicreate/test/test_one_shot_object_detector.py:208-237]()

Typical metadata fields include:

- `com.github.apple.turicreate.version`: Turi Create version used
- `com.github.apple.os.platform`: Platform information
- `type`: Model type (e.g., "image_classifier", "object_detector")
- `version`: Model version number
- `classes`: List of class labels for classification models
- `feature`: Name of the feature column used during training
- `include_non_maximum_suppression`: For object detection models
- `max_iterations`: Number of training iterations
- `model`: Base model name (e.g., "resnet-50", "VisionFeaturePrint_Scene")

Sources: [src/python/turicreate/test/test_activity_classifier.py:488-512](), [src/python/turicreate/test/test_image_classifier.py:226-243](), [src/python/turicreate/test/test_one_shot_object_detector.py:208-237]()

## Using Exported Models in Apple Applications

Once exported, Core ML models can be integrated into Apple platform applications. The basic integration process involves:

1. Adding the .mlmodel file to your Xcode project
2. Generating the Swift/Objective-C model interface
3. Loading the model and using it for inference

```mermaid
sequenceDiagram
    participant App as "iOS/macOS App"
    participant Vision as "Vision Framework"
    participant CoreML as "Core ML Framework"
    participant Model as "Your .mlmodel"
    
    App->>CoreML: Load model
    CoreML->>Model: Initialize
    Model-->>CoreML: Model instance
    CoreML-->>App: VNCoreMLModel
    
    App->>Vision: Create VNCoreMLRequest with model
    Vision-->>App: VNCoreMLRequest
    
    App->>Vision: Perform request with image
    Vision->>CoreML: Process image
    CoreML->>Model: Forward pass
    Model-->>CoreML: Results
    CoreML-->>Vision: Processed results
    Vision-->>App: VNResults
```

Sources: [userguide/image_classifier/export-coreml.md:10-32](), [userguide/image_similarity/export-coreml.md:10-31]()

### Example Swift Integration (Image Classifier)

```swift
// Load the model
let model = try VNCoreMLModel(for: MyCustomImageClassifier().model)

// Create a Vision request
let request = VNCoreMLRequest(model: model) { [weak self] request, error in
    self?.processClassifications(for: request, error: error)
}
request.imageCropAndScaleOption = .centerCrop

// Process an image
try? VNImageRequestHandler(cgImage: image).perform([request])
```

Sources: [userguide/image_classifier/export-coreml.md:19-26]()

## GPU Acceleration

On supported platforms, exported models can benefit from GPU acceleration:

### macOS GPU Support

On macOS 10.13 or higher, Core ML models will automatically use the GPU when available.

### iOS GPU Support

On iOS devices with Metal-capable GPUs, Core ML models will automatically use the GPU when available.

### Model-Specific GPU Support

Different model types have varying levels of GPU support based on platform:

| Model | macOS 10.13+ | macOS 10.14+ discrete GPUs | macOS 10.15+ integrated GPUs | Linux |
|-------|--------------|----------------------------|------------------------------|-------|
| Image Classification | ✓ | ✓ | ✓ | ✓ |
| Image Similarity | ✓ | ✓ | ✓ | ✓ |
| Object Detection | | ✓ | ✓ | ✓ |
| One Shot Object Detection | | ✓ | ✓ | ✓ |
| Style Transfer | | ✓ | ✓ | ✓ |
| Activity Classification | | ✓ | ✓ | ✓ |
| Drawing Classification | | | | ✓ |
| Sound Classification | ✓ | ✓ | ✓ | ✓ |

Sources: [README.md:125-141](), [LinuxGPU.md:1-26](), [userguide/image_classifier/advanced-usage.md:68-86]()

### Setting Up GPU Support on Linux

For Linux GPU support with NVIDIA GPUs:

1. Install CUDA and cuDNN
2. Add CUDA library path to LD_LIBRARY_PATH
3. Install tensorflow-gpu instead of tensorflow

```bash
export LD_LIBRARY_PATH=/usr/local/cuda/lib64:$LD_LIBRARY_PATH
pip uninstall -y tensorflow
pip install tensorflow-gpu
```

Sources: [LinuxGPU.md:1-26]()

## Custom Model Export Implementation Details

For developers working on extending Turi Create with new model types, the model export process follows a consistent pattern where each model class implements:

1. An `export_coreml` method that handles model-specific export logic
2. Metadata generation for the CoreML model
3. Any model-specific conversion of parameters and weights

The export process is implemented through the underlying C++ extensions, with Python interfaces provided by the model classes.

```mermaid
flowchart LR
    subgraph "Model Class Hierarchy"
        direction TB
        CustomModel["CustomModel Base Class"]
        ModelType1["ImageClassifier"]
        ModelType2["ObjectDetector"]
        ModelType3["ActivityClassifier"]
        ModelType4["OneShotObjectDetector"]
        ModelType5["StyleTransfer"]
        
        CustomModel --> ModelType1
        CustomModel --> ModelType2
        CustomModel --> ModelType3
        CustomModel --> ModelType4
        CustomModel --> ModelType5
    end
    
    subgraph "Export Implementation"
        direction TB
        ExportMethod["export_coreml()"]
        MetadataGen["_get_tc_version_info()"]
        ShortDesc["_mlmodel_short_description()"]
        CoreMLConvert["export_to_coreml()"]
        
        ExportMethod --> MetadataGen
        ExportMethod --> ShortDesc
        ExportMethod --> CoreMLConvert
    end
    
    ModelType1 --- ExportMethod
    ModelType2 --- ExportMethod
    ModelType3 --- ExportMethod
    ModelType4 --- ExportMethod
    ModelType5 --- ExportMethod
```

Sources: [src/python/turicreate/toolkits/_model.py:195-768](), [src/python/turicreate/toolkits/image_classifier/image_classifier.py:379-392](), [src/python/turicreate/toolkits/activity_classifier/_activity_classifier.py:255-274]()

## Summary

Turi Create provides a streamlined workflow for deploying machine learning models to Apple platforms through Core ML export. Each model type implements the `export_coreml()` method with appropriate options for that specific model type. The exported models contain rich metadata and are ready for integration into iOS, macOS, watchOS, and tvOS applications using the Core ML and Vision frameworks.

For platform-specific integration details and example applications, see the [Apple Platform Integration](#5.2) section.

---

