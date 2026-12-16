<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 7 Pre-trained Models · fetched 2026-11-17 -->

# Pre-trained Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/links/model/vision/googlenet.py](chainer/links/model/vision/googlenet.py)
- [chainer/links/model/vision/resnet.py](chainer/links/model/vision/resnet.py)
- [chainer/links/model/vision/vgg.py](chainer/links/model/vision/vgg.py)
- [chainer/utils/imgproc.py](chainer/utils/imgproc.py)
- [examples/imagenet/resnet50.py](examples/imagenet/resnet50.py)
- [examples/imagenet/resnext50.py](examples/imagenet/resnext50.py)
- [tests/chainer_tests/links_tests/model_tests/test_vision.py](tests/chainer_tests/links_tests/model_tests/test_vision.py)

</details>



This page provides a comprehensive overview of the pre-trained neural network models available in Chainer for computer vision tasks. These models have been trained on the ImageNet dataset and can be used for inference, feature extraction, and fine-tuning.

## Available Pre-trained Models

Chainer offers several state-of-the-art pre-trained convolutional neural network models:

| Model Family | Variants | Description |
|-------------|----------|-------------|
| ResNet | 50, 101, 152 layers | Deep residual networks with skip connections |
| VGG | 16, 19 layers | Very deep convolutional networks with small filters |
| GoogLeNet | Single variant | Inception-v1 architecture with parallel convolutional paths |

### Model Implementation Hierarchy

```mermaid
graph TD
    subgraph "Base Class"
        Link["link.Chain"]
    end
    
    subgraph "Model Base Classes"
        ResNetLayers["ResNetLayers"] --> Link
        VGGLayers["VGGLayers"] --> Link
        GoogLeNet["GoogLeNet"] --> Link
    end
    
    subgraph "Concrete Model Implementations"
        ResNet50["ResNet50Layers"] --> ResNetLayers
        ResNet101["ResNet101Layers"] --> ResNetLayers
        ResNet152["ResNet152Layers"] --> ResNetLayers
        VGG16["VGG16Layers"] --> VGGLayers
        VGG19["VGG19Layers"] --> VGGLayers
    end
```

Sources: [chainer/links/model/vision/resnet.py:36-477](), [chainer/links/model/vision/vgg.py:34-408](), [chainer/links/model/vision/googlenet.py:38-421]()

## Model Architecture Details

### ResNet Models

Chainer provides three variants of ResNet with different depths:

1. **ResNet50Layers**: 50-layer model with 25,557,096 parameters
2. **ResNet101Layers**: 101-layer model with 44,549,224 parameters
3. **ResNet152Layers**: 152-layer model with 60,192,872 parameters

The ResNet models are implemented as a hierarchy of building blocks:

```mermaid
graph TD
    subgraph "ResNet Components"
        ResNetLayers["ResNetLayers"] --> BuildingBlock["BuildingBlock"]
        BuildingBlock --> BottleneckA["BottleneckA (downsampling)"]
        BuildingBlock --> BottleneckB["BottleneckB (identity)"]
    end
    
    subgraph "Network Structure"
        Input["Input Image"] --> Conv1["conv1: 7x7 Conv, 64"]
        Conv1 --> BN1["bn1: BatchNorm"]
        BN1 --> Pool1["pool1: 3x3 MaxPool, /2"]
        Pool1 --> Res2["res2: BuildingBlock 64→256"]
        Res2 --> Res3["res3: BuildingBlock 256→512"]
        Res3 --> Res4["res4: BuildingBlock 512→1024"]
        Res4 --> Res5["res5: BuildingBlock 1024→2048"]
        Res5 --> Pool5["pool5: Global AvgPool"]
        Pool5 --> FC6["fc6: FC 2048→1000"]
        FC6 --> Prob["prob: Softmax"]
    end
```

Sources: [chainer/links/model/vision/resnet.py:112-119](), [chainer/links/model/vision/resnet.py:529-666]()

### VGG Models

VGG models use a series of 3×3 convolutional layers followed by max pooling:

1. **VGG16Layers**: 16-layer model (13 convolutional, 3 fully-connected)
2. **VGG19Layers**: 19-layer model (16 convolutional, 3 fully-connected)

### GoogLeNet

GoogLeNet (Inception-v1) uses Inception modules with parallel convolutions of different filter sizes.

## Common Model Interface

All pre-trained models share a common interface for using them:

```mermaid
graph LR
    subgraph "Model Methods"
        forward["forward(x, layers)"]
        extract["extract(images, layers)"]
        predict["predict(images, oversample)"]
    end
    
    subgraph "Input Processing"
        prepare["prepare(image, size)"]
    end
    
    subgraph "Workflow"
        Image["Input Images"] --> prepare
        prepare --> ProcessedImg["Processed Tensors"]
        ProcessedImg --> extract
        ProcessedImg --> predict
        extract --> Features["Feature Maps"]
        predict --> Probabilities["Class Probabilities"]
    end
```

Sources: [chainer/links/model/vision/resnet.py:170-294](), [chainer/links/model/vision/vgg.py:162-288](), [chainer/links/model/vision/googlenet.py:186-324]()

## Loading Pre-trained Models

All model classes accept a `pretrained_model` parameter with the following options:

1. `'auto'`: Automatically downloads and converts the caffemodel
2. Path to a `.npz` file: Loads weights from the specified file
3. `None`: Initializes with random weights using the default initializer

Example for ResNet50:

```python
# Auto-download and use pre-trained weights
model = resnet.ResNet50Layers(pretrained_model='auto')

# Load from a specific file
model = resnet.ResNet50Layers(pretrained_model='/path/to/resnet50.npz')

# Initialize with random weights
model = resnet.ResNet50Layers(pretrained_model=None)
```

Sources: [chainer/links/model/vision/resnet.py:354-358](), [chainer/links/model/vision/vgg.py:333-334](), [chainer/links/model/vision/googlenet.py:92-133]()

## Feature Extraction

All models provide an `extract` method to extract features from specified layers:

```python
# Extract features from the 'pool5' layer of a ResNet model
features = model.extract([image], layers=['pool5'])

# Extract features from multiple layers of a VGG model
features = model.extract([image], layers=['conv4_1', 'fc6'])
```

The `extract` method automatically prepares images (resizing, normalization, channel conversion) before feature extraction.

Sources: [chainer/links/model/vision/resnet.py:209-262](), [chainer/links/model/vision/vgg.py:203-255](), [chainer/links/model/vision/googlenet.py:239-291]()

## Image Preparation

Before passing images to the models, they must be preprocessed using the model-specific `prepare` function:

```python
from chainer.links.model.vision import resnet
from PIL import Image

# Load an image
img = Image.open('image.jpg')

# Prepare for ResNet (resizes to 224x224, converts RGB to BGR, subtracts mean)
x = resnet.prepare(img)
```

Each model family has its own `prepare` function with specific preprocessing steps:

| Model | Preparation Details |
|-------|---------------------|
| ResNet | Resize to 224×224, RGB to BGR, subtract [103.063, 115.903, 123.152] |
| VGG | Resize to 224×224, RGB to BGR, subtract [103.939, 116.779, 123.68] |
| GoogLeNet | Resize to 224×224, RGB to BGR, subtract [104.0, 117.0, 123.0] |

Sources: [chainer/links/model/vision/resnet.py:480-526](), [chainer/links/model/vision/vgg.py:440-482](), [chainer/links/model/vision/googlenet.py:327-368]()

## Image Classification

To classify images, use the `predict` method:

```python
# Predict class probabilities for a single image
probabilities = model.predict([image])

# Predict with oversampling (10 crops: center, corners, and mirrors)
probabilities = model.predict([image], oversample=True)
```

The `predict` method returns a variable containing class probabilities for the 1000 ImageNet classes.

When `oversample=True`, the model computes predictions on 10 different crops of the image (center, corners, and their mirrors) and averages the results. This improves accuracy but increases computation time.

Sources: [chainer/links/model/vision/resnet.py:263-294](), [chainer/utils/imgproc.py:4-31]()

## Available Layers for Feature Extraction

Each model exposes an `available_layers` property that lists all accessible layer names:

```python
# Get available layers
layer_names = model.available_layers
```

Common useful layers for feature extraction:

| Model | Feature Extraction Layers |
|-------|---------------------------|
| ResNet | 'res2', 'res3', 'res4', 'res5', 'pool5' |
| VGG | 'conv1_1' through 'conv5_3', 'fc6', 'fc7' |
| GoogLeNet | 'inception_3a' through 'inception_5b', 'pool5' |

Sources: [chainer/links/model/vision/resnet.py:141-143](), [chainer/links/model/vision/vgg.py:143-145](), [chainer/links/model/vision/googlenet.py:165-167]()

## Converting Caffe Models to NPZ Format

All model classes provide a `convert_caffemodel_to_npz` class method to convert Caffe models to Chainer-compatible format:

```python
from chainer.links.model.vision import resnet

# Convert a ResNet50 caffemodel to npz
resnet.ResNet50Layers.convert_caffemodel_to_npz(
    'ResNet-50-model.caffemodel',
    'resnet50.npz'
)
```

Sources: [chainer/links/model/vision/resnet.py:146-168](), [chainer/links/model/vision/vgg.py:147-161](), [chainer/links/model/vision/googlenet.py:169-184]()

## Fine-tuning Pre-trained Models

Pre-trained models can be fine-tuned for new tasks by:

1. Loading a pre-trained model
2. Extracting features or modifying the model for your specific task
3. Training with a reduced learning rate

Example workflow for fine-tuning:

```python
# 1. Load pre-trained model
model = resnet.ResNet50Layers(pretrained_model='auto')

# 2. Extract features for your dataset
with chainer.using_config('train', False):
    with chainer.using_config('enable_backprop', False):
        features = model.extract(images, layers=['pool5'])

# 3. Use these features with a new classifier or 
# create a new model based on the pre-trained one
```

## Model Performance Comparison

| Model | Parameters | Top-5 ImageNet Accuracy |
|-------|------------|------------------------|
| ResNet50 | 25.6M | 92.0% |
| ResNet101 | 44.5M | 93.3% |
| ResNet152 | 60.2M | 94.1% |
| VGG16 | 138M | 90.1% |
| VGG19 | 144M | 90.9% |
| GoogLeNet | 6.8M | 89.9% |

ResNet50 often provides the best balance between accuracy and computational efficiency for many applications.

Sources: [chainer/links/model/vision/resnet.py:297-353](), [chainer/links/model/vision/resnet.py:361-419](), [chainer/links/model/vision/resnet.py:421-477]()

---

