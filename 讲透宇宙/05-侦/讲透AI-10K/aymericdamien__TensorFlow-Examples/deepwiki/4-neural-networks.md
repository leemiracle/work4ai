<!-- source: DeepWiki mcp.deepwiki.com · repo aymericdamien/TensorFlow-Examples · page 4 Neural Networks · fetched 2026-11-19 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [tensorflow_v2/README.md](tensorflow_v2/README.md)
- [tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb](tensorflow_v2/notebooks/2_BasicModels/gradient_boosted_trees.ipynb)
- [tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb](tensorflow_v2/notebooks/2_BasicModels/word2vec.ipynb)
- [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb](tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb)

</details>



This page provides an overview of the neural network implementations included in the TensorFlow-Examples repository. It covers both the fundamental concepts of neural networks and how they are implemented using TensorFlow 2.0 and TensorFlow 1.0.

For information about basic machine learning models like Linear Regression, Logistic Regression, and Word2Vec, see [Basic Models](#3).

Sources: [README.md:25-38]()

## Overview of Neural Networks

Neural networks are computational models inspired by the human brain's structure and function. They consist of interconnected nodes (neurons) organized in layers that can learn patterns from data. The TensorFlow-Examples repository demonstrates several types of neural networks through practical implementations.

The neural networks in this repository are organized into two main categories:

1. **Supervised Learning** - Models trained on labeled data to predict outputs
   - Multilayer Perceptron (MLP)
   - Convolutional Neural Networks (CNN)
   - Recurrent Neural Networks (RNN)

2. **Unsupervised Learning** - Models that learn patterns without labeled data
   - Autoencoders
   - Generative Adversarial Networks (GAN)

```mermaid
graph TD
    NeuralNetworks["Neural Networks"] --> Supervised["Supervised Learning"]
    NeuralNetworks --> Unsupervised["Unsupervised Learning"]
    
    Supervised --> MLP["Multilayer Perceptron (MLP)"]
    Supervised --> CNN["Convolutional Neural Networks (CNN)"]
    Supervised --> RNN["Recurrent Neural Networks (RNN)"]
    
    RNN --> StandardRNN["Standard RNN"]
    RNN --> BiRNN["Bidirectional RNN"]
    RNN --> DynamicRNN["Dynamic RNN"]
    
    Unsupervised --> Autoencoder["Autoencoders"]
    Unsupervised --> GAN["Generative Adversarial Networks"]
    
    GAN --> DCGAN["Deep Convolutional GAN (DCGAN)"]
```

Sources: [README.md:25-38]()

## Implementation Approaches

The repository provides multiple implementation approaches for each neural network type:

1. **High-level API Implementation** - Using TensorFlow's Keras `layers` and `model` API for a clean, concise implementation
2. **Low-level Implementation** - Using core TensorFlow operations for more control and transparency

This dual approach helps users understand both the conceptual structure of the networks and the underlying mathematical operations.

```mermaid
graph LR
    NeuralNet["Neural Network Implementation"] --> HighLevel["High-level API\n(layers, model)"]
    NeuralNet --> LowLevel["Low-level\n(raw implementation)"]
    
    HighLevel --> KerasLayers["tf.keras.layers"]
    HighLevel --> KerasModel["tf.keras.Model"]
    
    LowLevel --> CoreOps["TensorFlow Core Operations"]
    LowLevel --> CustomGradients["Manual Gradient Computation"]
```

Sources: [README.md:28-31]()

## Supervised Neural Networks

### Multilayer Perceptron (MLP)

The Multilayer Perceptron is the fundamental neural network architecture consisting of an input layer, one or more hidden layers, and an output layer. The repository includes MLP implementations for classifying the MNIST digits dataset.

For more details, see [Multilayer Perceptron](#4.1).

```mermaid
graph LR
    Input["Input Layer\n(784 neurons)"] --> Hidden["Hidden Layer(s)\n(Dense Layers)"]
    Hidden --> Output["Output Layer\n(10 neurons)"]
    
    classDef layer stroke-width:2px;
    class Input,Hidden,Output layer;
```

Sources: [README.md:28-29]()

### Convolutional Neural Networks (CNN)

Convolutional Neural Networks are specialized for processing grid-like data such as images. They use convolutional layers to automatically learn spatial hierarchies of features. The repository demonstrates CNN implementations for image classification tasks.

For more details, see [Convolutional Neural Networks](#4.2).

```mermaid
graph LR
    Input["Input\n(Image)"] --> Conv1["Convolutional\nLayers"]
    Conv1 --> Pool1["Pooling\nLayers"]
    Pool1 --> Conv2["More Conv\nLayers"]
    Conv2 --> Pool2["More Pooling"]
    Pool2 --> Flat["Flatten"]
    Flat --> FC["Fully Connected\nLayers"]
    FC --> Output["Output\n(Classification)"]
```

Sources: [README.md:30-31]()

### Recurrent Neural Networks (RNN)

Recurrent Neural Networks are designed for sequential data processing, with connections that form directed cycles to maintain memory of previous inputs. The repository includes several RNN variants:

1. **Standard RNN/LSTM** - For basic sequence processing
2. **Bidirectional RNN** - Processing sequences from both directions
3. **Dynamic RNN** - Handling sequences of variable length

For more details, see [Recurrent Neural Networks](#4.3).

```mermaid
graph LR
    subgraph "RNN Cell Structure"
        Input["Input"] --> Cell["RNN/LSTM Cell"]
        Cell --> Output["Output"]
        Cell -->|"State"| Cell
    end
```

Sources: [README.md:32-34]()

## Unsupervised Neural Networks

### Autoencoders

Autoencoders are neural networks trained to reproduce their input at the output layer. They consist of an encoder that compresses the input and a decoder that reconstructs it. This forces the network to learn efficient representations of the data.

For more details, see [Autoencoders](#4.4).

```mermaid
graph LR
    Input["Input"] --> Encoder["Encoder\n(Compression)"]
    Encoder --> Bottleneck["Bottleneck\n(Latent Space)"]
    Bottleneck --> Decoder["Decoder\n(Reconstruction)"]
    Decoder --> Output["Output\n(Reconstruction)"]
    
    classDef component stroke-width:2px;
    class Input,Encoder,Bottleneck,Decoder,Output component;
```

Sources: [README.md:37]()

### Generative Adversarial Networks (GANs)

Generative Adversarial Networks consist of two competing neural networks: a generator that creates synthetic data and a discriminator that evaluates the data's authenticity. The repository includes a DCGAN implementation that generates synthetic images.

For more details, see [Generative Adversarial Networks](#4.5).

```mermaid
graph TD
    Noise["Random Noise"] --> Generator["Generator Network"]
    Generator --> FakeImages["Generated Images"]
    RealImages["Real Images"] --> Discriminator["Discriminator Network"]
    FakeImages --> Discriminator
    Discriminator --> RealOrFake["Real/Fake Classification"]
    
    Discriminator -->|"Feedback"| Generator
```

Sources: [README.md:38]()

## Common Datasets

The neural network examples primarily use the MNIST dataset of handwritten digits, consisting of 60,000 training images and 10,000 testing images of size 28x28 pixels. Some examples also use the CIFAR-10 dataset of 60,000 32x32 color images in 10 classes.

```mermaid
graph LR
    NeuralNetworks["Neural Network Models"] --> MNIST["MNIST Dataset"]
    NeuralNetworks --> CIFAR["CIFAR-10 Dataset"]
    
    MNIST --> MLP
    MNIST --> CNN
    MNIST --> RNN
    MNIST --> Autoencoder
    MNIST --> DCGAN
    
    CIFAR --> MultiGPU["Multi-GPU CNN Training"]
    
    classDef dataset fill:#f9f9f9,stroke-width:2px;
    classDef model stroke-width:1px;
    
    class MNIST,CIFAR dataset;
    class MLP,CNN,RNN,Autoencoder,DCGAN,MultiGPU model;
```

Sources: [README.md:57-61](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:26-33]()

## Implementation Patterns

The neural network implementations in the repository follow consistent patterns:

| Component | High-level API | Low-level Implementation |
|-----------|----------------|--------------------------|
| Model Definition | `tf.keras.Model` subclass | Custom forward pass functions |
| Layers | `tf.keras.layers` modules | Manual weight variables and operations |
| Loss Functions | Built-in losses (`categorical_crossentropy`) | Custom loss calculations |
| Optimization | `tf.keras.optimizers` | Custom gradient calculation and application |
| Training Loop | `model.fit()` | Manual batch processing and weight updates |

Sources: [README.md:28-38]()

## Hardware Optimization

The repository includes examples of using multiple GPUs to train neural networks more efficiently. The multi-GPU training approach uses data parallelism, where:

1. The training data is split across multiple GPUs
2. Each GPU computes forward and backward passes on its portion of data
3. Gradients from all GPUs are aggregated and averaged
4. Model weights are updated with the averaged gradients

```mermaid
graph TD
    Data["Training Data"] --> Split["Split Data"]
    
    Split --> GPU1["GPU 1\nData Batch 1"]
    Split --> GPU2["GPU 2\nData Batch 2"]
    Split --> GPU3["GPU 3\nData Batch 3"]
    Split --> GPU4["GPU 4\nData Batch 4"]
    
    GPU1 --> Gradients1["Gradients 1"]
    GPU2 --> Gradients2["Gradients 2"]
    GPU3 --> Gradients3["Gradients 3"]
    GPU4 --> Gradients4["Gradients 4"]
    
    Gradients1 --> Average["Average Gradients (CPU)"]
    Gradients2 --> Average
    Gradients3 --> Average
    Gradients4 --> Average
    
    Average --> Update["Update Model Weights"]
    Update -->|"Updated Weights"| GPU1
    Update -->|"Updated Weights"| GPU2
    Update -->|"Updated Weights"| GPU3
    Update -->|"Updated Weights"| GPU4
```

Sources: [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:18-26](), [tensorflow_v2/notebooks/6_Hardware/multigpu_training.ipynb:227-264]()

## Code Structure and API Usage

The neural network implementations in the repository demonstrate the evolution of TensorFlow APIs and best practices:

```mermaid
graph TD
    TF["TensorFlow"] --> TFv1["TensorFlow v1.x"]
    TF --> TFv2["TensorFlow v2.x"]
    
    TFv1 --> SessionAPI["Session API"]
    TFv1 --> v1Layers["tf.layers"]
    TFv1 --> v1Estimator["tf.estimator"]
    
    TFv2 --> EagerExecution["Eager Execution"]
    TFv2 --> KerasAPI["Keras API"]
    TFv2 --> v2Layers["tf.keras.layers"]
    
    SessionAPI -->|"Used in"| LowLevelImpl["Low-level Implementations"]
    v1Layers -->|"Used in"| HighLevelImpl["High-level Implementations"]
    EagerExecution -->|"Default in"| TFv2Examples["TF 2.0 Examples"]
    KerasAPI -->|"Primary API in"| TFv2Examples
```

Sources: [README.md:7](), [README.md:28-38]()

The consistent pattern across neural network examples is:

1. Define model architecture (layers and connections)
2. Specify loss function and optimizer
3. Implement training loop with batch processing
4. Evaluate model performance

The examples are structured to demonstrate both fundamental concepts and practical implementation techniques, serving as a valuable resource for learning TensorFlow and neural network development.

---

