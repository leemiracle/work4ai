<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 4 Convolutional Neural Networks · fetched 2026-11-19 -->

# Convolutional Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_convolutional-modern/alexnet.md](chapter_convolutional-modern/alexnet.md)
- [chapter_convolutional-modern/batch-norm.md](chapter_convolutional-modern/batch-norm.md)
- [chapter_convolutional-modern/cnn-design.md](chapter_convolutional-modern/cnn-design.md)
- [chapter_convolutional-modern/densenet.md](chapter_convolutional-modern/densenet.md)
- [chapter_convolutional-modern/googlenet.md](chapter_convolutional-modern/googlenet.md)
- [chapter_convolutional-modern/index.md](chapter_convolutional-modern/index.md)
- [chapter_convolutional-modern/nin.md](chapter_convolutional-modern/nin.md)
- [chapter_convolutional-modern/resnet.md](chapter_convolutional-modern/resnet.md)
- [chapter_convolutional-modern/vgg.md](chapter_convolutional-modern/vgg.md)
- [chapter_convolutional-neural-networks/channels.md](chapter_convolutional-neural-networks/channels.md)
- [chapter_convolutional-neural-networks/conv-layer.md](chapter_convolutional-neural-networks/conv-layer.md)
- [chapter_convolutional-neural-networks/index.md](chapter_convolutional-neural-networks/index.md)
- [chapter_convolutional-neural-networks/lenet.md](chapter_convolutional-neural-networks/lenet.md)
- [chapter_convolutional-neural-networks/padding-and-strides.md](chapter_convolutional-neural-networks/padding-and-strides.md)
- [chapter_convolutional-neural-networks/pooling.md](chapter_convolutional-neural-networks/pooling.md)
- [chapter_convolutional-neural-networks/why-conv.md](chapter_convolutional-neural-networks/why-conv.md)

</details>



This page documents the Convolutional Neural Network (CNN) architectures and implementations in the D2L.ai codebase. CNNs are a specialized family of neural networks designed for processing grid-like data, particularly images. They use spatial locality and parameter sharing to efficiently learn hierarchical feature representations.

This page covers both fundamental CNN concepts and the implementation of classic and modern CNN architectures in the D2L.ai framework. For more specific information about individual modern CNN architecture variants, see [Modern Convolutional Neural Networks](#8).

## CNN Architecture Fundamentals

CNNs differ from standard multilayer perceptrons by explicitly accounting for the spatial structure of input data. Their key architectural elements are:

```mermaid
graph TD
    Input["Input Image"] --> |"sliding window"| ConvLayer["Convolutional Layer"]
    ConvLayer --> |"apply non-linearity"| Activation["Activation Function"]
    Activation --> |"downsample"| Pooling["Pooling Layer"]
    Pooling --> |"hierarchical processing"| NextConv["Next Conv Layer"]
    NextConv --> |"eventually"| Flatten["Flatten Layer"]
    Flatten --> |"classification"| FC["Fully Connected Layers"]
    FC --> Output["Output (Class Probabilities)"]
```

### Convolutional Layers

The fundamental building block of CNNs is the convolutional layer. Rather than connecting each input to every neuron (as in fully connected networks), convolutional layers apply a sliding kernel across the input, computing weighted sums at each location. This implements:

1. **Local connectivity**: Each neuron only connects to a small region of the input
2. **Parameter sharing**: The same weights are applied at different positions
3. **Translation invariance**: Features can be detected regardless of their position

In the D2L codebase, the basic 2D cross-correlation operation (commonly called convolution in deep learning) is implemented as:

[chapter_convolutional-neural-networks/conv-layer.md:123-133]()

Sources: 
- chapter_convolutional-neural-networks/conv-layer.md
- chapter_convolutional-neural-networks/why-conv.md

### Channels, Padding, and Stride

CNNs process data with multiple channels (like RGB in images) and produce feature maps with multiple channels:

- **Input channels**: Different aspects of input data (e.g., RGB color channels)
- **Output channels**: Different learned features at each layer
- **Padding**: Added border pixels to control output dimensions 
- **Stride**: Step size when sliding the convolution kernel

Multiple channels enable CNNs to learn diverse features at each layer:

```mermaid
graph LR
    subgraph "Input Image (3 channels)"
        I1["Red Channel"]
        I2["Green Channel"]
        I3["Blue Channel"]
    end
    
    subgraph "Convolutional Layer"
        K1["Kernel 1"]
        K2["Kernel 2"]
        K3["Kernel n"]
    end
    
    subgraph "Feature Maps"
        F1["Feature Map 1"]
        F2["Feature Map 2"] 
        F3["Feature Map n"]
    end
    
    I1 --> K1
    I2 --> K1
    I3 --> K1
    
    I1 --> K2
    I2 --> K2
    I3 --> K2
    
    I1 --> K3
    I2 --> K3
    I3 --> K3
    
    K1 --> F1
    K2 --> F2
    K3 --> F3
```

Implementation of multi-channel convolution:

[chapter_convolutional-neural-networks/channels.md:94-96]()

Sources:
- chapter_convolutional-neural-networks/channels.md
- chapter_convolutional-neural-networks/padding-and-strides.md

### Pooling Layers

Pooling layers reduce the spatial dimensions of feature maps by:
- Summarizing regions using operations like maximum (max-pooling) or average (avg-pooling)
- Increasing the receptive field of subsequent layers
- Adding position invariance
- Reducing computation and parameters

A basic max-pooling implementation:

[chapter_convolutional-neural-networks/pooling.md:283-297]()

Sources:
- chapter_convolutional-neural-networks/pooling.md

## LeNet: The First Successful CNN

LeNet-5, developed by Yann LeCun, was one of the first successful CNN architectures for digit recognition. Despite its age, it contains the essential components present in modern CNNs.

```mermaid
graph LR
    Input["Input Image\n(1x28x28)"] --> Conv1["Conv Layer 1\n(6 filters, 5x5)"]
    Conv1 --> Pool1["Avg Pooling\n(2x2, stride 2)"]
    Pool1 --> Conv2["Conv Layer 2\n(16 filters, 5x5)"]
    Conv2 --> Pool2["Avg Pooling\n(2x2, stride 2)"]
    Pool2 --> Flatten["Flatten"]
    Flatten --> FC1["Fully Connected\n(120 units)"]
    FC1 --> FC2["Fully Connected\n(84 units)"]
    FC2 --> Output["Output Layer\n(10 classes)"]
```

The LeNet architecture implemented in the D2L.ai codebase:

[chapter_convolutional-neural-networks/lenet.md:132-170]()

LeNet consists of two main components:
1. **Convolutional encoder**: Two convolutional layers with pooling
2. **Dense block**: Three fully connected layers for classification

Sources:
- chapter_convolutional-neural-networks/lenet.md

## Modern CNN Architectures

The D2L.ai codebase implements several influential modern CNN architectures that evolved from LeNet, each introducing important innovations:

```mermaid
flowchart LR
    LeNet["LeNet (1998)\n5 layers\nsimple structure"] --> AlexNet["AlexNet (2012)\n8 layers\nReLU, dropout"]
    AlexNet --> |"systematizing blocks"| VGG["VGG (2014)\n16-19 layers\n3x3 conv blocks"]
    AlexNet --> |"1x1 convolutions"| NiN["NiN (2013)\nNetwork in Network\n1x1 convolutions"]
    VGG & NiN --> |"multi-branch"| GoogLeNet["GoogLeNet (2014)\nInception blocks\nparallel paths"]
    VGG --> |"skip connections"| ResNet["ResNet (2015)\nResidual blocks\nvery deep networks"]
    ResNet --> |"dense connections"| DenseNet["DenseNet (2017)\nDense blocks\nfeature reuse"]
```

### Class Inheritance Structure

All CNN implementations in D2L.ai inherit from the base `Classifier` class:

```mermaid
classDiagram
    class Classifier {
        +save_hyperparameters()
        +forward(X)
        +loss(Y_hat, Y)
        +configure_optimizers()
        +validation_step()
        +training_step()
        +layer_summary()
    }
    
    class LeNet {
        +net: Sequential
    }
    
    class AlexNet {
        +net: Sequential
    }
    
    class VGG {
        +arch: tuple
        +b1()
        +block(num_convs, num_channels)
    }
    
    class NiN {
        +net: Sequential
    }
    
    class GoogLeNet {
        +b1()...b5()
        +inception_block()
    }
    
    class ResNet {
        +arch: tuple
        +b1()
        +block(num_residuals, num_channels)
    }
    
    class DenseNet {
        +arch: tuple
        +transition_block()
        +dense_block()
    }
    
    Classifier <|-- LeNet
    Classifier <|-- AlexNet
    Classifier <|-- VGG
    Classifier <|-- NiN
    Classifier <|-- GoogLeNet
    Classifier <|-- ResNet
    Classifier <|-- DenseNet
```

### AlexNet

AlexNet was the breakthrough architecture that won the 2012 ImageNet competition. Key features:
- Deeper network (8 layers)
- ReLU activation functions
- Dropout regularization
- Data augmentation

Implementation:

[chapter_convolutional-modern/alexnet.md:345-357]()

Sources:
- chapter_convolutional-modern/alexnet.md

### VGG Networks

VGG networks introduced the concept of using blocks of repeated convolutional layers:
- Stacked 3×3 convolutions (better than a single larger convolution)
- Systematic doubling of channels when spatial dimensions are halved
- Very regular structure

The VGG block:

[chapter_convolutional-modern/vgg.md:110-116]()

Sources:
- chapter_convolutional-modern/vgg.md

### Network in Network (NiN)

NiN introduced two important innovations:
- 1×1 convolutions for increased nonlinearity across channels
- Global average pooling instead of fully connected layers for classification

The NiN block:

[chapter_convolutional-modern/nin.md:96-101]()

Sources:
- chapter_convolutional-modern/nin.md

### GoogLeNet and Inception

GoogLeNet introduced the Inception block, which processes inputs through multiple parallel paths with different filter sizes:

```mermaid
graph TD
    Input["Input"] --> Branch1["1x1 Conv"]
    Input --> Path2["1x1 Conv"] --> Branch2["3x3 Conv"]
    Input --> Path3["1x1 Conv"] --> Branch3["5x5 Conv"]
    Input --> Pool["3x3 Max Pool"] --> Branch4["1x1 Conv"]
    
    Branch1 & Branch2 & Branch3 & Branch4 --> Concat["Concatenate"]
    Concat --> Output["Output"]
```

Implementation of the Inception block:

[chapter_convolutional-modern/googlenet.md:103-124]()

Sources:
- chapter_convolutional-modern/googlenet.md

### ResNet and Residual Blocks

ResNet introduced residual connections (skip connections) that help train very deep networks:

```mermaid
graph LR
    X["Input x"] --> Conv1["Conv Layer"]
    Conv1 --> Activation["ReLU"]
    Activation --> Conv2["Conv Layer"]
    Conv2 --> Add(("+"))
    X --> |"Identity Shortcut"| Add
    Add --> ReLU["ReLU"] --> Out["Output"]
```

The residual block implementation:

[chapter_convolutional-modern/resnet.md:158-179]()

Sources:
- chapter_convolutional-modern/resnet.md

### DenseNet

DenseNet extends the concept of skip connections by connecting each layer to every other layer in a feed-forward fashion:

```mermaid
graph LR
    X["Input"] --> Conv1["Conv Block 1"]
    X --> |"Direct connection"| Concat1([Concat])
    Conv1 --> Concat1
    
    Concat1 --> Conv2["Conv Block 2"]
    X --> |"Direct connection"| Concat2([Concat])
    Conv1 --> |"Direct connection"| Concat2
    Conv2 --> Concat2
    
    Concat2 --> Conv3["Conv Block 3"]
    X --> |"Direct connection"| Concat3([Concat])
    Conv1 --> |"Direct connection"| Concat3
    Conv2 --> |"Direct connection"| Concat3
    Conv3 --> Concat3
    
    Concat3 --> Output["Output"]
```

Implementation of a DenseBlock:

[chapter_convolutional-modern/densenet.md:162-175]()

Sources:
- chapter_convolutional-modern/densenet.md

## Advanced Techniques

### Batch Normalization

Batch normalization accelerates training by normalizing the inputs of each layer:

```mermaid
graph LR
    X["Input"] --> |"μ, σ²"| Normalize["Normalize\n(x-μ)/√(σ²+ε)"]
    Normalize --> Scale["Scale & Shift\nγx + β"]
    Scale --> Out["Output"]
```

Implementation:

[chapter_convolutional-modern/batch-norm.md:277-335]()

Sources:
- chapter_convolutional-modern/batch-norm.md

### CNN Design Patterns

The D2L.ai codebase also covers patterns for designing effective CNN architectures, including:

1. **Stem-Body-Head design**: Initial processing, feature extraction, and final classification
2. **Stage-based processing**: Progressive feature extraction with decreasing spatial resolution
3. **Multi-branch processing**: Parallel paths processing input at different scales
4. **RegNet design space**: Systematic exploration of network design principles

```mermaid
graph TD
    subgraph "Network Structure"
        Stem["Stem\n(Initial Processing)"]
        Body["Body\n(Feature Extraction)"]
        Head["Head\n(Classification)"]
        
        Stem --> Body
        Body --> Head
    end
    
    subgraph "Body Structure"
        Stage1["Stage 1\n(High Resolution)"]
        Stage2["Stage 2\n(Medium Resolution)"]
        Stage3["Stage 3\n(Low Resolution)"]
        Stage4["Stage 4\n(Lowest Resolution)"]
        
        Stage1 --> Stage2
        Stage2 --> Stage3
        Stage3 --> Stage4
    end
    
    subgraph "Design Parameters"
        depth["Depth (di)"]
        width["Width (ci)"]
        groups["Groups (gi)"]
        bottleneck["Bottleneck Ratio (bi)"]
    end
```

Sources:
- chapter_convolutional-modern/cnn-design.md

## Training and Usage Patterns

CNN models in D2L.ai are trained using the `Trainer` class with data provided by classes like `FashionMNIST`. A typical training workflow:

```python
# Create the model
model = LeNet(lr=0.1)

# Create the trainer
trainer = d2l.Trainer(max_epochs=10, num_gpus=1)

# Create the dataset
data = d2l.FashionMNIST(batch_size=128)

# Train the model
trainer.fit(model, data)
```

Example training code for LeNet:

[chapter_convolutional-neural-networks/lenet.md:319-326]()

Sources:
- chapter_convolutional-neural-networks/lenet.md

## Summary

The D2L.ai codebase provides comprehensive implementations of convolutional neural networks, from the fundamental building blocks to advanced architectures. Key aspects include:

1. **CNN fundamentals**: Convolution operations, padding, strides, channels, and pooling
2. **Classic architecture**: LeNet
3. **Modern architectures**: AlexNet, VGG, NiN, GoogLeNet, ResNet, and DenseNet
4. **Advanced techniques**: Batch normalization and design patterns

These implementations serve as educational tools to understand CNN concepts and as practical components for building computer vision applications.

Sources:
- chapter_convolutional-neural-networks/index.md
- chapter_convolutional-modern/index.md

---

