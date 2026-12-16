<!-- source: DeepWiki mcp.deepwiki.com · repo apple/turicreate · extra page Style Transfer · fetched 2026-11-19 -->

# Style Transfer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/ml/neural_net/combine_iterator.hpp](src/ml/neural_net/combine_iterator.hpp)
- [src/python/turicreate/test/test_style_transfer.py](src/python/turicreate/test/test_style_transfer.py)
- [src/python/turicreate/toolkits/style_transfer/style_transfer.py](src/python/turicreate/toolkits/style_transfer/style_transfer.py)
- [src/toolkits/style_transfer/CMakeLists.txt](src/toolkits/style_transfer/CMakeLists.txt)
- [src/toolkits/style_transfer/st_model_trainer.cpp](src/toolkits/style_transfer/st_model_trainer.cpp)
- [src/toolkits/style_transfer/st_model_trainer.hpp](src/toolkits/style_transfer/st_model_trainer.hpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.cpp](src/toolkits/style_transfer/st_resnet16_model_trainer.cpp)
- [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp](src/toolkits/style_transfer/st_resnet16_model_trainer.hpp)
- [src/toolkits/style_transfer/style_transfer.cpp](src/toolkits/style_transfer/style_transfer.cpp)
- [src/toolkits/style_transfer/style_transfer.hpp](src/toolkits/style_transfer/style_transfer.hpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.cpp](src/toolkits/style_transfer/style_transfer_data_iterator.cpp)
- [src/toolkits/style_transfer/style_transfer_data_iterator.hpp](src/toolkits/style_transfer/style_transfer_data_iterator.hpp)

</details>



This document describes the Style Transfer module in Turi Create, which enables users to apply artistic styles to images using neural networks. The implementation uses a ResNet-16 based architecture that transforms content images according to reference style images. The system allows for training on multiple styles and applying them to arbitrary content images.

## System Overview

The Style Transfer module consists of several interconnected components that handle everything from data preparation to model training and inference.

```mermaid
graph TD
    subgraph "User Interface"
        PythonAPI["Python API"]
    end
    
    subgraph "Core Components"
        StyleTransfer["style_transfer class"]
        DataIterator["style_transfer_data_iterator"]
        ModelTrainer["ModelTrainer"]
        Checkpoint["Checkpoint"]
    end
    
    subgraph "Neural Network"
        ComputeContext["compute_context"]
        ModelBackend["model_backend"]
        ResNet16["ResNet-16 Architecture"]
        VGG16["VGG-16 (feature extraction)"]
    end
    
    PythonAPI --> StyleTransfer
    StyleTransfer --> DataIterator
    StyleTransfer --> ModelTrainer
    StyleTransfer --> Checkpoint
    ModelTrainer --> ComputeContext
    ComputeContext --> ModelBackend
    ModelBackend --> ResNet16
    ModelBackend --> VGG16
```

Sources: [src/toolkits/style_transfer/style_transfer.hpp:36-230](), [src/toolkits/style_transfer/style_transfer.cpp:8-39]()

## Data Flow and Processing

The style transfer system processes data through several stages, from raw images to stylized outputs.

```mermaid
flowchart LR
    subgraph "Input"
        ContentImages["Content Images"]
        StyleImages["Style Images"]
    end
    
    subgraph "Processing"
        Iterator["Data Iterator"]
        Batching["Batch Preparation"]
        Encoding["Feature Encoding"]
    end
    
    subgraph "Model"
        Training["Training"]
        Inference["Inference"]
        Checkpoint["Checkpointing"]
    end
    
    subgraph "Output"
        StylizedImages["Stylized Images"]
        CoreMLModel["CoreML Model"]
    end
    
    ContentImages --> Iterator
    StyleImages --> Iterator
    Iterator --> Batching
    Batching --> Encoding
    Encoding --> Training
    Encoding --> Inference
    Training --> Checkpoint
    Inference --> StylizedImages
    Checkpoint --> CoreMLModel
```

Sources: [src/toolkits/style_transfer/style_transfer_data_iterator.cpp:39-114](), [src/toolkits/style_transfer/style_transfer.cpp:150-254]()

## Key Components

### Style Transfer Class

The `style_transfer` class is the central component that manages the entire style transfer process. It handles model initialization, training, inference, and serialization.

```mermaid
classDiagram
    class style_transfer {
        +init_options(opts)
        +train(style, content, opts)
        +iterate_training()
        +stylize(images, style, opts)
        +get_styles(style_index)
        +export_to_coreml(filename, ...)
        -read_checkpoint()
        -create_compute_context()
        -create_iterator()
    }
    
    class ml_model_base {
        +save_impl()
        +load_version()
    }
    
    ml_model_base <|-- style_transfer
```

The class provides methods for:
- Training on style and content images
- Applying learned styles to new content images
- Managing model checkpoints
- Exporting to CoreML format

Sources: [src/toolkits/style_transfer/style_transfer.hpp:36-230](), [src/toolkits/style_transfer/style_transfer.cpp:283-866]()

### Data Iterator

The `style_transfer_data_iterator` handles loading, preprocessing, and batching of images for training and inference.

```mermaid
classDiagram
    class data_iterator {
        <<interface>>
        +has_next_batch()
        +next_batch(batch_size)
        +reset()
    }
    
    class style_transfer_data_iterator {
        -m_style_images
        -m_content_images
        -m_repeat
        -m_shuffle
        -m_mode
        +has_next_batch()
        +next_batch(batch_size)
        +reset()
    }
    
    class st_example {
        +content_image
        +style_image
        +style_index
    }
    
    data_iterator <|-- style_transfer_data_iterator
    style_transfer_data_iterator --> st_example
```

Key features include:
- Support for both training and inference modes
- Optional shuffling of data for better training
- Handling of repeated iterations over data

Sources: [src/toolkits/style_transfer/style_transfer_data_iterator.hpp:18-93](), [src/toolkits/style_transfer/style_transfer_data_iterator.cpp:17-114]()

### Model Trainer

The model trainer manages the neural network operations, delegating to the appropriate compute context and backend.

```mermaid
classDiagram
    class ModelTrainer {
        <<abstract>>
        +config()
        +SupportsLossComponents()
        +AsTrainingBatchPublisher()
        +AsInferenceBatchPublisher()
        +AsCheckpointPublisher()
        #CreateTrainingBackend()
        #CreateInferenceBackend()
    }
    
    class ResNet16ModelTrainer {
        +SupportsLossComponents()
        +AsCheckpointPublisher()
        #CreateTrainingBackend()
        #CreateInferenceBackend()
    }
    
    ModelTrainer <|-- ResNet16ModelTrainer
```

The trainer handles:
- Batch processing for training and inference
- Loss calculation and reporting
- Model checkpointing

Sources: [src/toolkits/style_transfer/st_model_trainer.hpp:198-245](), [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:34-69]()

### Checkpoint System

The checkpoint system manages model state for saving, loading, and exporting.

```mermaid
classDiagram
    class Checkpoint {
        <<abstract>>
        +config()
        +weights()
        +CreateModelTrainer()
        +ExportToCoreML()
    }
    
    class ResNet16Checkpoint {
        +CreateModelTrainer()
        +ExportToCoreML()
    }
    
    Checkpoint <|-- ResNet16Checkpoint
```

Checkpoints enable:
- Saving and loading models during and after training
- Exporting models to CoreML format
- Resuming training from a previous state

Sources: [src/toolkits/style_transfer/st_model_trainer.hpp:166-195](), [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:19-32]()

## Training Process

The training process combines content and style images to learn the style transformation.

```mermaid
sequenceDiagram
    participant User
    participant ST as style_transfer
    participant DI as data_iterator
    participant MT as ModelTrainer
    participant NN as Neural Network
    
    User->>ST: train(style, content, opts)
    ST->>ST: init_training()
    ST->>DI: create_iterator()
    ST->>ST: create_checkpoint()
    ST->>MT: connect_trainer()
    
    loop Until max_iterations
        ST->>MT: iterate_training()
        MT->>DI: next_batch()
        DI-->>MT: batch
        MT->>NN: train(batch)
        NN-->>MT: loss
        MT-->>ST: progress
    end
    
    ST->>ST: finalize_training()
    ST-->>User: trained model
```

Key aspects of training:
- Content and style images are processed in batches
- The model learns to transform content images to match style characteristics
- Training progress is tracked through loss metrics

Sources: [src/toolkits/style_transfer/style_transfer.cpp:699-913](), [src/toolkits/style_transfer/st_model_trainer.cpp:112-139]()

## Inference (Stylization)

The inference process applies learned styles to new content images.

```mermaid
sequenceDiagram
    participant User
    participant ST as style_transfer
    participant DI as data_iterator
    participant MT as ModelTrainer
    participant NN as Neural Network
    
    User->>ST: stylize(images, style_idx)
    ST->>ST: perform_predict()
    ST->>DI: create_iterator()
    ST->>MT: AsInferenceBatchPublisher()
    
    loop For each batch
        MT->>DI: next_batch()
        DI-->>MT: batch
        MT->>NN: predict(batch)
        NN-->>MT: stylized images
        MT-->>ST: processed results
    end
    
    ST-->>User: stylized images
```

Inference features:
- Support for applying single or multiple styles
- Maintaining the original image dimensions
- Batch processing for efficiency

Sources: [src/toolkits/style_transfer/style_transfer.cpp:545-680](), [src/toolkits/style_transfer/st_model_trainer.cpp:141-162]()

## Configuration Parameters

The style transfer model has several configurable parameters:

| Parameter | Description | Default | 
|-----------|-------------|---------|
| `batch_size` | Number of images per training iteration | 1 |
| `max_iterations` | Maximum training iterations | Auto-calculated based on styles |
| `image_width` | Width of input images during training | 256 |
| `image_height` | Height of input images during training | 256 |
| `num_styles` | Number of styles in the model | Count of style images |
| `model` | Neural network architecture | "resnet-16" |
| `content_feature` | Name of the content image column | "image" |
| `style_feature` | Name of the style image column | "image" |

Additional advanced parameters control training details such as learning rate, loss weights, and augmentation options.

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:45-233](), [src/toolkits/style_transfer/style_transfer.cpp:283-325]()

## CoreML Export

The style transfer model can be exported to CoreML format for deployment on iOS and macOS applications.

```mermaid
flowchart LR
    subgraph "Style Transfer Model"
        ModelWeights["Model Weights"]
        Config["Configuration"]
    end
    
    subgraph "CoreML Export"
        ExportFunc["export_to_coreml()"]
        ModelSpec["model_spec"]
        MLModel["MLModelWrapper"]
    end
    
    subgraph "Deployment"
        CoreMLModel["CoreML Model (.mlmodel)"]
        AppleDevices["iOS/macOS Applications"]
    end
    
    ModelWeights --> ExportFunc
    Config --> ExportFunc
    ExportFunc --> ModelSpec
    ModelSpec --> MLModel
    MLModel --> CoreMLModel
    CoreMLModel --> AppleDevices
```

The exported model:
- Takes a content image and style index as input
- Produces a stylized image as output
- Can support flexible input image dimensions
- Includes metadata about the model configuration

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:288-325](), [src/toolkits/style_transfer/style_transfer.cpp:915-957]()

## Compute Context and Backend

The style transfer system can leverage different compute backends depending on the platform.

```mermaid
graph TD
    StyleTransfer["style_transfer"] --> CreateContext["create_compute_context()"]
    
    CreateContext --> CheckMPS{"Has MPS?"}
    CheckMPS -->|Yes| MPS["MPS Compute Context"]
    CheckMPS -->|No| TF["TensorFlow Compute Context"]
    
    MPS --> MPSBackend["MPS Model Backend"]
    TF --> TFBackend["TensorFlow Model Backend"]
    
    MPSBackend --> ModelOps["Model Operations"]
    TFBackend --> ModelOps
```

Key features:
- Automatic selection of the best available backend
- MPS (Metal Performance Shaders) on macOS with capable hardware
- TensorFlow as a fallback on other platforms

Sources: [src/toolkits/style_transfer/style_transfer.cpp:394-408]()

## Python Interface

The Python API provides a user-friendly interface to the style transfer functionality.

```mermaid
classDiagram
    class StyleTransfer {
        +export_coreml(filename, image_shape)
        +stylize(images, style)
        +get_styles(style)
        +__str__()
        +__repr__()
    }
    
    class create {
        <<function>>
    }
    
    create --> StyleTransfer
```

The Python interface enables:
- Easy model creation with custom parameters
- Stylizing images with one or multiple styles
- Accessing the style images used for training
- Exporting models to CoreML format

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:246-516]()

## Usage Examples

### Creating a Model

```python
# Load datasets
content_dataset = turicreate.image_analysis.load_images('content_images/')
style_dataset = turicreate.image_analysis.load_images('style_images/')

# Train a style transfer model
model = turicreate.style_transfer.create(
    style_dataset, 
    content_dataset,
    max_iterations=10000,
    batch_size=4
)
```

### Stylizing Images

```python
# Apply a single style
stylized_image = model.stylize(content_image, style=0)

# Apply multiple styles
stylized_images = model.stylize(content_image, style=[0, 1, 2])

# Apply all styles to an image collection
stylized_collection = model.stylize(image_collection)
```

### Exporting to CoreML

```python
# Export with fixed input size
model.export_coreml('StyleTransfer.mlmodel')

# Export with flexible input size
model.export_coreml('StyleTransfer.mlmodel', include_flexible_shape=True)
```

Sources: [src/python/turicreate/toolkits/style_transfer/style_transfer.py:107-123](), [src/python/turicreate/toolkits/style_transfer/style_transfer.py:327-448]()

## Model Architecture

The default style transfer model uses a ResNet-16 architecture:

```mermaid
graph TD
    Input["Input Content Image"] --> Conv0["Encoder Conv0"]
    Conv0 --> Conv1["Encoder Conv1"]
    Conv1 --> Conv2["Encoder Conv2"]
    
    Conv2 --> Res0["Residual Block 0"]
    Res0 --> Res1["Residual Block 1"]
    Res1 --> Res2["Residual Block 2"]
    Res2 --> Res3["Residual Block 3"]
    Res3 --> Res4["Residual Block 4"]
    
    StyleIdx["Style Index"] --> Res0
    StyleIdx --> Res1
    StyleIdx --> Res2
    StyleIdx --> Res3
    StyleIdx --> Res4
    
    Res4 --> DeConv3["Decoder Conv3"]
    DeConv3 --> DeConv4["Decoder Conv4"]
    DeConv4 --> Conv5["Output Conv5"]
    
    Conv5 --> Output["Stylized Output Image"]
```

The architecture consists of:
- Encoder layers that extract features from the content image
- Residual blocks that transform the features based on the selected style
- Decoder layers that generate the stylized output image

During training, a VGG-16 network is used as a reference to compute content and style loss components.

Sources: [src/toolkits/style_transfer/st_resnet16_model_trainer.hpp:34-69](), [src/toolkits/style_transfer/st_resnet16_model_trainer.cpp:23-110]()

## Summary

The Style Transfer module in Turi Create provides a powerful yet easy-to-use solution for applying artistic styles to images. Its key features include:

- Training on multiple styles in a single model
- Applying styles to new content images efficiently
- Exporting models for deployment on Apple devices
- Automatic hardware acceleration when available

The implementation combines a ResNet-based neural network architecture with an intuitive Python API to make neural style transfer accessible to developers without deep learning expertise.

---

