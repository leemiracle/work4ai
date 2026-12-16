<!-- source: DeepWiki mcp.deepwiki.com · repo fchollet/deep-learning-with-python-notebooks · page 3 Computer Vision with Deep Learning · fetched 2026-11-19 -->

# Computer Vision with Deep Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter08_intro-to-dl-for-computer-vision.ipynb](chapter08_intro-to-dl-for-computer-vision.ipynb)
- [chapter09_part01_image-segmentation.ipynb](chapter09_part01_image-segmentation.ipynb)
- [chapter09_part02_modern-convnet-architecture-patterns.ipynb](chapter09_part02_modern-convnet-architecture-patterns.ipynb)

</details>



This document provides a comprehensive overview of the computer vision capabilities within the deep-learning-with-python-notebooks repository. It covers fundamental concepts like convolutional neural networks (CNNs), as well as implementation techniques for image classification, segmentation, and advanced architectural patterns. 

For detailed information about specific topics, see the following related pages:
- For CNN fundamentals, see [Convolutional Neural Networks](#3.1)
- For advanced architectures like ResNet and Xception, see [Modern CNN Architectures](#3.2)
- For pixel-level predictions, see [Image Segmentation](#3.3)
- For understanding model interpretability, see [Interpreting CNN Outputs](#3.4)

## Computer Vision System Architecture

The computer vision components in this repository are organized into a layered architecture that builds from basic concepts to advanced applications.

### Diagram: Computer Vision System Architecture

```mermaid
flowchart TD
  subgraph "Core Computer Vision Components"
    convop["Convolution Operations"]
    pooling["Pooling Layers"]
    activation["Activation Functions"]
    basic_cnn["Basic CNN Implementation"]
  end

  subgraph "Image Processing Pipeline"
    img_load["Image Loading"]
    img_prep["Image Preprocessing"]
    img_aug["Data Augmentation"]
    dataset_api["tf.data.Dataset API"]
  end

  subgraph "Model Architectures"
    basic["Basic CNN"]
    residual["Residual Networks"]
    xception["Xception/Depthwise Networks"]
    pretrained["Pretrained Models (VGG16)"]
  end

  subgraph "Advanced Techniques"
    feat_extract["Feature Extraction"]
    fine_tune["Fine-tuning"]
    segment["Image Segmentation"]
  end

  convop --> basic_cnn
  pooling --> basic_cnn
  activation --> basic_cnn
  
  img_load --> img_prep
  img_prep --> img_aug
  img_aug --> dataset_api
  
  basic_cnn --> basic
  basic --> residual
  residual --> xception
  
  dataset_api --> feat_extract
  pretrained --> feat_extract
  pretrained --> fine_tune
  
  xception --> segment
  
  classDef default fill:#f9f9f9,stroke:#333,stroke-width:1px;
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:27-166](), [chapter09_part01_image-segmentation.ipynb:36-251](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:36-144]()

## Convolutional Neural Networks Fundamentals

Convolutional Neural Networks (CNNs) form the foundation of modern computer vision with deep learning. The repository implements CNNs using TensorFlow and Keras, with examples ranging from basic to advanced architectures.

### Diagram: CNN Building Blocks

```mermaid
flowchart LR
  input["Input (28x28x1)"] --> conv1["Conv2D(32, 3x3)"]
  conv1 --> mp1["MaxPooling2D(2x2)"]
  mp1 --> conv2["Conv2D(64, 3x3)"]
  conv2 --> mp2["MaxPooling2D(2x2)"]
  mp2 --> conv3["Conv2D(128, 3x3)"]
  conv3 --> flat["Flatten()"]
  flat --> out["Dense(10, softmax)"]

  style input fill:#f9f9f9,stroke:#333
  style conv1 fill:#f9f9f9,stroke:#333
  style mp1 fill:#f9f9f9,stroke:#333
  style conv2 fill:#f9f9f9,stroke:#333
  style mp2 fill:#f9f9f9,stroke:#333
  style conv3 fill:#f9f9f9,stroke:#333
  style flat fill:#f9f9f9,stroke:#333
  style out fill:#f9f9f9,stroke:#333
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57]()

### The Convolution Operation

The convolution operation is the core component of CNNs that performs feature extraction by applying filters (kernels) to input images. The repository implements convolution using Keras' `Conv2D` layer.

Key parameters for convolution:
- **filters**: Number of output filters (feature maps)
- **kernel_size**: Size of the convolution window
- **strides**: Step size of the convolution window
- **padding**: "valid" (no padding) or "same" (output has same dimensions)
- **activation**: Activation function applied to the convolution output

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:137-157]()

### The Max-Pooling Operation

Max-pooling reduces the spatial dimensions of feature maps while retaining the most important information. This helps with:
- Reducing computation
- Controlling overfitting
- Creating translation invariance

The repository implements max-pooling using the `MaxPooling2D` layer, typically with a pool size of 2×2 and stride of 2.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:164-202]()

## Computer Vision Model Implementations

The repository contains implementations of several types of CNN architectures for different vision tasks.

| Model Type | Purpose | Key Components | Implementation Example |
|------------|---------|----------------|------------------------|
| Basic CNN | Classification | Conv2D + MaxPooling2D layers | [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57]() |
| CNN with Data Augmentation | Small Dataset Classification | Data augmentation + Dropout | [chapter08_intro-to-dl-for-computer-vision.ipynb:692-706]() |
| Feature Extraction | Transfer Learning | Pretrained VGG16 + Custom Classifier | [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804]() |
| Fine-tuned Model | Transfer Learning | Partial unfreezing of pretrained model | [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136]() |
| Residual Networks | Classification | Skip connections | [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64]() |
| Xception-like | Classification | Depthwise separable convolutions | [chapter09_part02_modern-convnet-architecture-patterns.ipynb:246-272]() |
| Segmentation Network | Pixel-level Classification | Encoder-decoder with transpose convolutions | [chapter09_part01_image-segmentation.ipynb:158-179]() |

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:47-57](), [chapter08_intro-to-dl-for-computer-vision.ipynb:692-706](), [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:246-272](), [chapter09_part01_image-segmentation.ipynb:158-179]()

## Image Processing Pipeline

The repository implements a comprehensive pipeline for processing images for deep learning models.

### Diagram: Image Processing Pipeline

```mermaid
flowchart TD
  raw["Raw Images"] --> load["image_dataset_from_directory()"]
  load --> resize["Resize (180x180)"]
  resize --> norm["Rescaling (1/255)"]
  
  subgraph "Data Augmentation"
    augment_in["Original Image"] --> flip["RandomFlip('horizontal')"]
    flip --> rotate["RandomRotation(0.1)"]
    rotate --> zoom["RandomZoom(0.2)"]
    zoom --> augment_out["Augmented Image"]
  end
  
  norm --> train_test["Train/Test Split"]
  train_test --> train["Training Dataset"]
  train_test --> val["Validation Dataset"]
  train_test --> test["Test Dataset"]
  
  train --> augment_in
  augment_out --> model["CNN Model"]
  val --> model
  
  style raw fill:#f9f9f9,stroke:#333
  style load fill:#f9f9f9,stroke:#333
  style resize fill:#f9f9f9,stroke:#333
  style norm fill:#f9f9f9,stroke:#333
  style train_test fill:#f9f9f9,stroke:#333
  style train fill:#f9f9f9,stroke:#333
  style val fill:#f9f9f9,stroke:#333
  style test fill:#f9f9f9,stroke:#333
  style augment_in fill:#f9f9f9,stroke:#333
  style flip fill:#f9f9f9,stroke:#333
  style rotate fill:#f9f9f9,stroke:#333
  style zoom fill:#f9f9f9,stroke:#333
  style augment_out fill:#f9f9f9,stroke:#333
  style model fill:#f9f9f9,stroke:#333
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:429-443](), [chapter08_intro-to-dl-for-computer-vision.ipynb:639-645]()

### Data Loading

The repository uses the `image_dataset_from_directory` utility to load images from directory structures where each subdirectory represents a class:

```python
train_dataset = image_dataset_from_directory(
    new_base_dir / "train",
    image_size=(180, 180),
    batch_size=32)
```

This creates a `tf.data.Dataset` object that yields batches of images and their corresponding labels.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:429-443]()

### Data Augmentation

To prevent overfitting on small datasets, the repository implements data augmentation using Keras layers:

```python
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.1),
    layers.RandomZoom(0.2),
])
```

This augmentation pipeline randomly flips, rotates, and zooms images during training, effectively increasing the diversity of the training data.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:639-645]()

## Advanced Computer Vision Techniques

### Feature Extraction with Pretrained Models

The repository demonstrates how to use pretrained models like VGG16 for feature extraction:

1. Instantiate the base model without the top classifier:
```python
conv_base = keras.applications.vgg16.VGG16(
    weights="imagenet",
    include_top=False,
    input_shape=(180, 180, 3))
```

2. Freeze the base model weights:
```python
conv_base.trainable = False
```

3. Add a custom classifier on top:
```python
x = layers.Flatten()(conv_base.output)
x = layers.Dense(256)(x)
x = layers.Dropout(0.5)(x)
outputs = layers.Dense(1, activation="sigmoid")(x)
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:801-804](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1009-1011](), [chapter08_intro-to-dl-for-computer-vision.ipynb:1040-1046]()

### Fine-tuning Pretrained Models

The repository demonstrates fine-tuning by selectively unfreezing and retraining the top layers of a pretrained model:

```python
conv_base.trainable = True
for layer in conv_base.layers[:-4]:
    layer.trainable = False
```

This technique allows the model to adapt to new datasets while preserving the general features learned from a larger dataset.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:1134-1136]()

### Image Segmentation

The repository implements semantic segmentation using an encoder-decoder architecture:

```mermaid
flowchart TD
  input["Input Image"] --> down1["Downsampling Path (Encoder)"]
  down1 --> down2["Conv2D + Conv2D + MaxPooling2D..."]
  down2 --> bottleneck["Bottleneck Features"]
  bottleneck --> up1["Upsampling Path (Decoder)"]
  up1 --> up2["Conv2DTranspose..."]
  up2 --> segmap["Segmentation Map"]
  
  style input fill:#f9f9f9,stroke:#333
  style down1 fill:#f9f9f9,stroke:#333
  style down2 fill:#f9f9f9,stroke:#333
  style bottleneck fill:#f9f9f9,stroke:#333
  style up1 fill:#f9f9f9,stroke:#333
  style up2 fill:#f9f9f9,stroke:#333
  style segmap fill:#f9f9f9,stroke:#333
```

The encoder-decoder architecture uses:
- Encoder: Conv2D and MaxPooling2D layers to extract features
- Decoder: Conv2DTranspose layers to upsample and generate segmentation maps

Sources: [chapter09_part01_image-segmentation.ipynb:158-179]()

## Advanced Architectural Patterns

### Residual Connections

Residual connections (skip connections) allow gradients to flow more easily through deep networks by creating shortcuts:

```mermaid
flowchart LR
  input["Input"] --> conv1["Conv2D"]
  conv1 --> conv2["Conv2D"]
  input --> add["Add"]
  conv2 --> add
  add --> output["Output"]
  
  style input fill:#f9f9f9,stroke:#333
  style conv1 fill:#f9f9f9,stroke:#333
  style conv2 fill:#f9f9f9,stroke:#333
  style add fill:#f9f9f9,stroke:#333
  style output fill:#f9f9f9,stroke:#333
```

Implementation:
```python
residual = x
x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
x = layers.Conv2D(filters, 3, activation="relu", padding="same")(x)
if filters != residual.shape[-1]:  # If dimensions change
    residual = layers.Conv2D(filters, 1)(residual)
x = layers.add([x, residual])
```

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:60-64](), [chapter09_part02_modern-convnet-architecture-patterns.ipynb:104-114]()

### Depthwise Separable Convolutions

Depthwise separable convolutions factorize standard convolutions into:
1. A depthwise convolution (applied separately to each input channel)
2. A pointwise convolution (1×1 convolution) that mixes the channels

This drastically reduces parameters and computation while maintaining similar performance.

Implementation in the Xception-like model:
```python
x = layers.SeparableConv2D(size, 3, padding="same", use_bias=False)(x)
```

Sources: [chapter09_part02_modern-convnet-architecture-patterns.ipynb:257-261]()

## Training and Evaluation

The repository implements several approaches to training and evaluating computer vision models:

1. **Basic Training Loop**:
```python
model.compile(loss="binary_crossentropy",
              optimizer="rmsprop",
              metrics=["accuracy"])
history = model.fit(train_dataset, 
                   epochs=30,
                   validation_data=validation_dataset,
                   callbacks=callbacks)
```

2. **Callbacks for Model Checkpointing**:
```python
callbacks = [
    keras.callbacks.ModelCheckpoint(
        filepath="model.keras",
        save_best_only=True,
        monitor="val_loss")
]
```

3. **Performance Visualization**:
```python
plt.plot(epochs, accuracy, label="Training accuracy")
plt.plot(epochs, val_accuracy, label="Validation accuracy")
```

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:543-553](), [chapter08_intro-to-dl-for-computer-vision.ipynb:573-588]()

## Summary of Computer Vision Capabilities

The repository provides a comprehensive set of tools and examples for building computer vision applications with deep learning:

1. **Basic CNN Models**: Introductory examples for image classification
2. **Data Augmentation**: Techniques to improve model generalization with small datasets
3. **Transfer Learning**: Using pretrained models for feature extraction and fine-tuning
4. **Advanced Architectures**: Modern patterns like residual connections and depthwise separable convolutions
5. **Semantic Segmentation**: Pixel-level classification for detailed image understanding

These components can be combined and extended to address a wide range of computer vision tasks beyond the examples in the repository.

Sources: [chapter08_intro-to-dl-for-computer-vision.ipynb:1192-1194]()

---

