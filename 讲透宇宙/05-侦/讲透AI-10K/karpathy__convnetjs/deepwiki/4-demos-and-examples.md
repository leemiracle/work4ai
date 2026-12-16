<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · page 4 Demos and Examples · fetched 2026-11-19 -->

# Demos and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/cifar10.html](demo/cifar10.html)
- [demo/mnist.html](demo/mnist.html)

</details>



This document provides an overview of the demonstration applications included in ConvNetJS, which showcase the library's capabilities for building and training neural networks directly in the browser. These interactive demos provide practical examples of neural network applications from basic classification tasks to more advanced deep learning techniques.

For information about the core components that power these demos, see [Core Components](#2).

## Demo Overview

ConvNetJS includes a variety of demos that demonstrate different neural network applications and architectures. These demos are implemented as interactive web pages that allow users to observe training in real-time, modify network parameters, and test trained models on custom inputs.

```mermaid
flowchart TD
    subgraph "ConvNetJS Demo Categories"
        imgclass["Image Classification Demos"]
        trainer["Trainer Comparison Demo"]
        vis2d["2D Classification Demo"]
        reg["Regression Demos"]
        auto["Autoencoder Demo"]
        rl["Reinforcement Learning"]
        magicnet["MagicNet Architecture Search"]
    end

    imgclass --> mnist["MNIST Digits"]
    imgclass --> cifar["CIFAR-10 Objects"]
    reg --> reg1d["1D Regression"]
    reg --> imgreg["Image Regression"]
    rl --> dql["Deep Q-Learning"]

    classDef demoNode stroke:#333,stroke-width:1px
    class imgclass,trainer,vis2d,reg,auto,rl,magicnet demoNode
```

Sources: [demo/mnist.html](), [demo/cifar10.html]()

## Image Classification Demos

The image classification demos showcase ConvNetJS's ability to train convolutional neural networks for image recognition tasks. These demos allow users to observe the training process, visualize the network architecture, and test the trained model on custom images.

### MNIST Digit Classification

The MNIST demo trains a convolutional neural network to recognize handwritten digits from the MNIST dataset.

```mermaid
graph TD
    subgraph "MNIST Demo Architecture"
        input["InputLayer
        24x24x1"]
        conv1["ConvLayer
        8 filters, 5x5
        ReLU activation"]
        pool1["PoolLayer
        2x2, stride 2"]
        conv2["ConvLayer
        16 filters, 5x5
        ReLU activation"]
        pool2["PoolLayer
        3x3, stride 3"]
        softmax["SoftmaxLayer
        10 classes"]
    end

    input --> conv1
    conv1 --> pool1
    pool1 --> conv2
    conv2 --> pool2
    pool2 --> softmax
```

Key features of the MNIST demo:
- Uses 28×28 grayscale images of handwritten digits (0-9)
- Performs data augmentation by taking random 24×24 crops
- Network trained with Adadelta optimization (adaptive learning rate)
- Includes real-time loss visualization during training
- Allows testing with user-uploaded images

The demo achieves approximately 99% accuracy with a few minutes of training in most modern browsers.

Sources: [demo/mnist.html:35-48](), [demo/mnist.html:58-69]()

### CIFAR-10 Object Classification

The CIFAR-10 demo trains a deeper convolutional network to classify images from the more challenging CIFAR-10 dataset.

```mermaid
graph TD
    subgraph "CIFAR-10 Demo Architecture"
        input["InputLayer
        32x32x3"]
        conv1["ConvLayer
        16 filters, 5x5
        ReLU activation"]
        pool1["PoolLayer
        2x2, stride 2"]
        conv2["ConvLayer
        20 filters, 5x5
        ReLU activation"]
        pool2["PoolLayer
        2x2, stride 2"]
        conv3["ConvLayer
        20 filters, 5x5
        ReLU activation"]
        pool3["PoolLayer
        2x2, stride 2"]
        softmax["SoftmaxLayer
        10 classes"]
    end

    input --> conv1
    conv1 --> pool1
    pool1 --> conv2
    conv2 --> pool2
    pool2 --> conv3
    conv3 --> pool3
    pool3 --> softmax
```

Key features of the CIFAR-10 demo:
- Works with 32×32 color images across 10 object classes
- Implements data augmentation with random flipping and image shifts
- Uses a deeper network architecture than the MNIST demo
- Includes option to load a pre-trained network (~80% accuracy)
- More challenging dataset with longer training time

The state-of-the-art accuracy on CIFAR-10 is about 90%, with human performance at approximately 94%.

Sources: [demo/cifar10.html:35-50](), [demo/cifar10.html:60-69]()

## Interactive Visualization Demos

### Trainer Comparison Demo

This demo visually compares different optimization algorithms (SGD, SGD+momentum, Adagrad, Adadelta, etc.) on a simple 2D optimization problem, allowing users to observe convergence rates and behavior patterns of different methods.

### 2D Classification Demo

The 2D classification demo provides an interactive visualization of neural networks learning decision boundaries for classification problems in a 2D space.

```mermaid
graph TD
    subgraph "2D Classification Demo Flow"
        input["User Input:
        - Add data points
        - Configure network"]
        training["Real-time Training"]
        viz["Decision Boundary 
        Visualization"]
        update["Update Network
        Parameters"]
    end

    input --> training
    training --> viz
    viz --> update
    update --> training
```

This demo allows users to:
- Create custom datasets by clicking on a 2D canvas
- Configure network depth and width
- Watch decision boundaries evolve during training
- Observe overfitting/underfitting based on network complexity

Sources: Based on JSON table of contents item 4.3

## Regression Demos

### 1D Regression Demo

The 1D regression demo shows how neural networks can learn to fit continuous functions from scattered data points. Users can add data points and observe how the network fits a curve through them.

### Image Regression Demo

The image regression demo demonstrates how neural networks can learn to transform one image into another, learning the mapping between image domains.

Sources: Based on JSON table of contents item 4.4

## Advanced Neural Network Demos

### Autoencoder Demo

The autoencoder demo demonstrates an unsupervised learning technique where the network learns to encode its input into a compressed representation and then decode it back to the original form. This demo specifically implements a denoising autoencoder which learns to remove noise from images.

```mermaid
graph LR
    subgraph "Autoencoder Demo Architecture"
        input["Input Image"]
        noise["Add Noise"]
        encoder["Encoder Layers"]
        bottleneck["Bottleneck Layer
        (Compressed Representation)"]
        decoder["Decoder Layers"]
        output["Reconstructed Image"]
    end

    input --> noise
    noise --> encoder
    encoder --> bottleneck
    bottleneck --> decoder
    decoder --> output
```

Sources: Based on JSON table of contents item 4.5

### MagicNet Demo

The MagicNet demo showcases automated neural network architecture search, where the system automatically tries different network configurations to find optimal hyperparameters for a given task.

## Reinforcement Learning Demo

The Deep Q-Learning demo demonstrates how neural networks can be used for reinforcement learning tasks. It implements a Q-learning algorithm with a neural network as the function approximator to learn optimal policies for simple environments.

```mermaid
graph TD
    subgraph "Deep Q-Learning Demo Flow"
        env["Environment"]
        agent["DQN Agent"]
        net["Neural Network
        (Q-Function)"]
        memory["Experience Replay Buffer"]
    end

    env -->|"state (s)"| agent
    agent -->|"action (a)"| env
    env -->|"reward (r), next state (s')"| agent
    agent -->|"store (s,a,r,s')"| memory
    memory -->|"random batch"| agent
    agent -->|"update"| net
    net -->|"Q-values"| agent
```

Sources: Based on JSON table of contents item 3.2

## Common Demo Features

All ConvNetJS demos share several interactive features that allow users to engage with the neural networks and customize their learning experience:

### Network Configuration and Visualization

```mermaid
graph TD
    subgraph "Demo Common Components"
        config["Network Configuration
        - Architecture
        - Parameters"]
        train["Training Controls
        - Start/Pause
        - Learning Rate
        - Momentum
        - Batch Size
        - Weight Decay"]
        visual["Visualizations
        - Network Structure
        - Loss Graph
        - Predictions"]
        export["Import/Export
        - Save as JSON
        - Load from JSON"]
    end

    config --> train
    train --> visual
    visual --> export
    export --> config
```

Key common features across demos:
1. **Network Configuration**
   - Text area for defining custom network architectures
   - Button to instantiate the defined network

2. **Training Controls**
   - Start/pause training button
   - Controls for adjusting hyperparameters (learning rate, momentum, batch size, weight decay)
   - Real-time statistics display

3. **Visualizations**
   - Loss graph showing training progress
   - Network architecture visualization
   - Prediction visualization on test examples

4. **Import/Export Functionality**
   - Save trained network as JSON
   - Load network from JSON snapshot

5. **Custom Testing**
   - Upload and test custom images (for image-based demos)
   - Interactive input mechanisms (for other demos)

Sources: [demo/mnist.html:71-137](), [demo/cifar10.html:71-138]()

The demos serve as both educational tools for understanding neural networks and as practical examples of how to use the ConvNetJS library for various machine learning tasks. They demonstrate the flexibility and browser-based capabilities of the library without requiring server-side computation.

---

