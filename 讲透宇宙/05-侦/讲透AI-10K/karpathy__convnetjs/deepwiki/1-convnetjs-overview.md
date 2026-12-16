<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · page 1 ConvNetJS Overview · fetched 2026-11-19 -->

# ConvNetJS Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)

</details>



## Purpose and Scope

This document provides a high-level overview of ConvNetJS, a JavaScript library that implements neural networks for training directly in web browsers. It covers the library's core capabilities, architecture, and key components. For detailed information about specific components, please refer to their respective dedicated pages.

For detailed information about the core data structure, see [Vol: The Data Structure](#2.1).
For information about the neural network implementation, see [Net: Neural Network Implementation](#2.2).
For details on training algorithms, see [Trainers and Optimization](#2.4).

Sources: [Readme.md:1-12]()

## What is ConvNetJS?

ConvNetJS is a pure JavaScript implementation of deep learning models that runs entirely in the browser. It allows developers to define, train, and deploy neural networks without server-side dependencies. The library was created to make neural networks more accessible, providing an educational tool for understanding deep learning concepts through interactive browser-based demonstrations.

Key features include:
- Neural network modules (fully connected layers, non-linearities)
- Classification (SVM/Softmax) and regression (L2) cost functions
- Convolutional networks for image processing
- Reinforcement learning capabilities via Deep Q Learning

The library enables both simple feed-forward networks and more complex architectures like convolutional neural networks (CNNs).

Sources: [Readme.md:2-11]()

## System Architecture

ConvNetJS is built around three fundamental components that work together to implement neural networks.

```mermaid
graph TD
    subgraph "Core Components"
        Vol["Vol (Volume)"]
        Net["Net"]
        Trainer["Trainer"]
        Layer["Layer"]
    end
    
    subgraph "Layer Types"
        InputLayer["InputLayer"]
        ConvLayer["ConvLayer"]
        PoolLayer["PoolLayer"]
        ReluLayer["ReluLayer"]
        FCLayer["FullyConnLayer"]
        SoftmaxLayer["SoftmaxLayer"]
        RegressionLayer["RegressionLayer"]
    end
    
    Vol --"Provides data structure for"--> Net
    Vol --"Stores weights/gradients"--> Layer
    Net --"Manages"--> Layer
    Layer --"Types include"--> InputLayer
    Layer --"Types include"--> ConvLayer
    Layer --"Types include"--> PoolLayer
    Layer --"Types include"--> ReluLayer
    Layer --"Types include"--> FCLayer
    Layer --"Types include"--> SoftmaxLayer
    Layer --"Types include"--> RegressionLayer
    
    Trainer --"Optimizes"--> Net
    Trainer --"Updates"--> Vol
    
    InputLayer --"Defines input dimensions"--> Net
    SoftmaxLayer --"Provides classification output"--> Net
    RegressionLayer --"Provides regression output"--> Net
```

Title: Core Components and Their Relationships

Sources: [Readme.md:30-60]()

### Core Components

1. **Vol (Volume)**: The fundamental data structure that holds weights, biases, activations, and gradients. It serves as a unified container for all numeric data in the system.

2. **Net**: The neural network class that manages the architecture, forward passes (predictions), and backward passes (gradient computation).

3. **Layer**: The abstract interface for all layer types, which implement specific neural network operations.

4. **Trainer**: Implements optimization algorithms (like SGD, Adagrad, etc.) to train the neural network by updating weights based on computed gradients.

Sources: [Readme.md:42-59]()

## Data Flow Through the System

The following diagram illustrates how data flows through ConvNetJS during training and inference:

```mermaid
flowchart LR
    Input["Input Data"]
    VolObj["Vol Object"]
    Forward["Forward Pass (net.forward)"]
    Loss["Loss Calculation"]
    Backward["Backward Pass"]
    Update["Parameter Update (trainer.train)"]
    Output["Output Prediction"]
    
    Input --> VolObj
    VolObj --> Forward
    Forward --> Output
    Forward --> Loss
    Loss --> Backward
    Backward --> Update
    Update --> VolObj
```

Title: Data Flow in Training and Inference

Sources: [Readme.md:45-59]()

During training:
1. Input data is converted to a `Vol` object
2. The network performs a forward pass to calculate predictions
3. Loss is computed based on the prediction and target
4. A backward pass computes gradients
5. The trainer updates parameters using the computed gradients

During inference, only steps 1-2 are performed to generate predictions.

## Network Definition and Configuration

In ConvNetJS, neural networks are defined as a sequence of layers with specific configurations. The library uses a layer-by-layer approach where each layer is defined as a JavaScript object with properties specifying its type and parameters.

```mermaid
graph TD
    LayerDefs["layer_defs Array"] --> NetCreation["new convnetjs.Net()"]
    NetCreation --> MakeLayers["net.makeLayers()"]
    MakeLayers --> NetworkReady["Network Ready for Training/Inference"]
    
    subgraph "Layer Definition Examples"
        Input["Input Layer: {type:'input', out_sx:1, out_sy:1, out_depth:2}"]
        FC["Fully Connected: {type:'fc', num_neurons:20, activation:'relu'}"]
        Conv["Convolutional: {type:'conv', sx:5, filters:16, stride:1, pad:2, activation:'relu'}"]
        Pool["Pooling: {type:'pool', sx:2, stride:2}"]
        Output["Output: {type:'softmax', num_classes:10}"]
    end
    
    Input --> LayerDefs
    FC --> LayerDefs
    Conv --> LayerDefs
    Pool --> LayerDefs
    Output --> LayerDefs
```

Title: Network Definition Process

Sources: [Readme.md:30-44](), [Readme.md:64-86]()

## Layer Types

ConvNetJS supports various layer types to build different neural network architectures:

| Layer Type | Description | Configuration Parameters |
|------------|-------------|--------------------------|
| `input` | Defines input dimensions | `out_sx`, `out_sy`, `out_depth` |
| `fc` | Fully connected layer | `num_neurons`, `activation` |
| `conv` | Convolutional layer | `sx` (filter size), `filters`, `stride`, `pad`, `activation` |
| `pool` | Pooling layer | `sx` (pool size), `stride` |
| `relu` | ReLU activation | - |
| `sigmoid` | Sigmoid activation | - |
| `tanh` | Tanh activation | - |
| `softmax` | Classification output | `num_classes` |
| `regression` | Regression output | - |

Sources: [Readme.md:32-40](), [Readme.md:65-83]()

## Simple Usage Example

Below is a minimal example of creating and training a 2-layer neural network with ConvNetJS:

1. Define network layers:
```javascript
var layer_defs = [];
layer_defs.push({type:'input', out_sx:1, out_sy:1, out_depth:2});
layer_defs.push({type:'fc', num_neurons:20, activation:'relu'});
layer_defs.push({type:'softmax', num_classes:10});
```

2. Create network instance:
```javascript
var net = new convnetjs.Net();
net.makeLayers(layer_defs);
```

3. Forward pass (inference):
```javascript
var x = new convnetjs.Vol([0.3, -0.5]);
var prob = net.forward(x);
```

4. Training:
```javascript
var trainer = new convnetjs.SGDTrainer(net, {learning_rate:0.01, l2_decay:0.001});
trainer.train(x, 0);  // Train with input x, target class 0
```

Sources: [Readme.md:30-59]()

## Convolutional Neural Networks

ConvNetJS excels at implementing convolutional neural networks (CNNs) for image processing:

```mermaid
graph TD
    subgraph "CNN Architecture Example"
        Input["Input: 32x32x3"]
        Conv1["Conv: 5x5 filters, 16 filters"]
        Pool1["Pool: 2x2"]
        Conv2["Conv: 5x5 filters, 20 filters"]
        Pool2["Pool: 2x2"]
        Conv3["Conv: 5x5 filters, 20 filters"]
        Pool3["Pool: 2x2"]
        Output["Softmax: 10 classes"]
    end
    
    Input --> Conv1
    Conv1 --> Pool1
    Pool1 --> Conv2
    Conv2 --> Pool2
    Pool2 --> Conv3
    Conv3 --> Pool3
    Pool3 --> Output
    
    subgraph "Feature Dimensions"
        Input_dim["32x32x3"]
        Conv1_dim["32x32x16"]
        Pool1_dim["16x16x16"]
        Conv2_dim["16x16x20"]
        Pool2_dim["8x8x20"]
        Conv3_dim["8x8x20"]
        Pool3_dim["4x4x20"]
        Output_dim["1x1x10"]
    end
    
    Input --> Input_dim
    Conv1 --> Conv1_dim
    Pool1 --> Pool1_dim
    Conv2 --> Conv2_dim
    Pool2 --> Pool2_dim
    Conv3 --> Conv3_dim
    Pool3 --> Pool3_dim
    Output --> Output_dim
```

Title: Example CNN Architecture in ConvNetJS

Sources: [Readme.md:64-91]()

## Demos and Applications

ConvNetJS includes several interactive web demos showcasing its capabilities:

- Image Classification: MNIST digits and CIFAR-10 datasets
- 2D Classification: Interactive visualization of decision boundaries
- 1D Regression: Simple function approximation
- Autoencoder: Training on MNIST digits
- Reinforcement Learning: Deep Q Learning demos
- Image Regression: Learning to regenerate images
- Trainer Comparison: Visual comparison of optimization algorithms

For more information on these demos, see [Demos and Examples](#4).

Sources: [Readme.md:15-23]()

## Integration and Usage

ConvNetJS can be used:

1. **In-browser**: By including the library via script tag:
   ```html
   <script src="convnet.js"></script>
   ```

2. **Node.js**: As an npm package:
   ```javascript
   var convnetjs = require("convnetjs");
   ```

For detailed documentation on specific components and their APIs, refer to the respective sections in this wiki.

Sources: [Readme.md:112-115]()

---

