# Page: ConvNetJS Overview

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

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [src/convnet_net.js](src/convnet_net.js)

</details>



This page provides an overview of the main building blocks of ConvNetJS: the Vol data structure, the Net class, the layer system, and the trainer implementations. These components form the foundation of the library and enable its neural network capabilities. For a general introduction to the library, see [ConvNetJS Overview](#1).

## System Architecture

The following diagram illustrates the core components of ConvNetJS and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Vol["Vol (Data Structure)"]
        Net["Net (Neural Network)"]
        Layers["Layers (Various Types)"]
        Trainer["Trainer (Optimization)"]
    end
    
    Vol -->|"provides data container for"| Net
    Vol -->|"stores weights, gradients, and activations"| Layers
    Net -->|"manages collection of"| Layers
    Trainer -->|"updates parameters in"| Net
    Trainer -->|"processes gradients from"| Layers
    Layers -->|"compute gradients stored in"| Vol
    
    subgraph "Data Flow"
        Input["Input Data"] -->|"wrapped in"| Vol
        Vol -->|"forward pass"| Net
        Net -->|"backward pass"| Gradients["Gradients"]
        Gradients -->|"optimization"| Trainer
    end
```

Sources: [Readme.md:4-9](), [src/convnet_net.js:6-10]()

## Vol: The Data Structure

Vol is the fundamental data structure in ConvNetJS. It serves as a multi-dimensional array container that holds:
- Input data
- Network weights
- Activation values
- Gradients for backpropagation

The Vol object provides methods for manipulating these values and is passed between layers during both forward and backward passes.

```mermaid
graph LR
    subgraph "Vol Structure"
        w["w: raw values array"]
        dw["dw: gradients array"]
        sx["sx: x dimension"]
        sy["sy: y dimension"]
        depth["depth: z dimension"]
    end
```

For detailed information about Vol, see [Vol: The Data Structure](#2.1).

Sources: [Readme.md:46-50](), [src/convnet_net.js:3]()

## Net: Neural Network Implementation

The Net class is responsible for managing the neural network as a whole. It:
- Creates and organizes layers based on user definitions
- Handles forward propagation through the network
- Manages backpropagation of gradients
- Provides interfaces for training and prediction

```javascript
// Example from README showing Net usage
var net = new convnetjs.Net();
net.makeLayers(layer_defs);
var prob = net.forward(x);  // forward pass
```

Net maintains an ordered array of layers and ensures proper data flow between them.

For detailed information about Net, see [Net: Neural Network Implementation](#2.2).

Sources: [src/convnet_net.js:6-10](), [src/convnet_net.js:101-111](), [Readme.md:42-43]()

## Layer Types

Layers are the building blocks of neural networks in ConvNetJS. The library implements various layer types that fall into several categories:

```mermaid
classDiagram
    class "Abstract Layer" {
        +forward(Vol input)
        +backward(Vol gradient)
        +getParamsAndGrads()
    }
    
    "Abstract Layer" <|-- "Input Layer"
    "Abstract Layer" <|-- "Dot Product Layers"
    "Abstract Layer" <|-- "Pooling Layers"
    "Abstract Layer" <|-- "Nonlinearity Layers"
    "Abstract Layer" <|-- "Loss Layers"
    
    "Dot Product Layers" <|-- "ConvLayer"
    "Dot Product Layers" <|-- "FullyConnLayer"
    
    "Pooling Layers" <|-- "PoolLayer"
    
    "Nonlinearity Layers" <|-- "ReluLayer"
    "Nonlinearity Layers" <|-- "SigmoidLayer"
    "Nonlinearity Layers" <|-- "TanhLayer"
    "Nonlinearity Layers" <|-- "MaxoutLayer"
    
    "Loss Layers" <|-- "SoftmaxLayer"
    "Loss Layers" <|-- "RegressionLayer"
    "Loss Layers" <|-- "SVMLayer"
```

Each layer follows a common interface with forward and backward methods. The Net class instantiates the appropriate layer types when creating a network.

For detailed information about layer types, see [Layer Types](#2.3).

Sources: [src/convnet_net.js:82-97](), [Readme.md:6-8]()

## Layer Configuration

Layers are defined through configuration objects that specify their properties:

| Layer Type | Key Properties | Purpose |
|------------|---------------|---------|
| input | out_sx, out_sy, out_depth | Defines input dimensions |
| conv | sx, filters, stride, pad | Convolutional operations |
| pool | sx, stride | Pooling operations |
| fc | num_neurons | Fully connected layer |
| softmax | num_classes | Classification output |
| regression | num_neurons | Regression output |
| relu, sigmoid, tanh | - | Activation functions |
| dropout | drop_prob | Regularization |

The Net class includes an automatic "desugar" process that expands layer definitions to include activation functions and dropout layers when specified.

Sources: [src/convnet_net.js:15-69](), [Readme.md:30-40](), [Readme.md:64-83]()

## Trainers and Optimization

Trainers are responsible for updating the network parameters based on computed gradients. ConvNetJS implements several optimization algorithms:

```mermaid
graph TD
    subgraph "Trainer System"
        SGD["SGDTrainer"]
        SGDM["Momentum Trainer"]
        Adam["AdamTrainer"]
        Adagrad["AdagradTrainer"]
    end
    
    Net["Neural Network"] -->|"computes gradients"| Gradients
    Gradients -->|"processed by"| Trainer["Trainer"]
    Trainer -->|"updates"| Parameters["Network Parameters"]
    Parameters -->|"stored in"| Vol
    
    Trainer --> SGD
    Trainer --> SGDM
    Trainer --> Adam
    Trainer --> Adagrad
```

Trainers take a network instance and a set of options (like learning rate and regularization parameters), then provide methods for training the network on data points.

For detailed information about trainers, see [Trainers and Optimization](#2.4).

Sources: [Readme.md:52-59](), [src/convnet_net.js:129-139]()

## Data Flow Through the System

The following diagram illustrates how data flows through ConvNetJS during training:

```mermaid
flowchart LR
    subgraph "Training Process"
        direction LR
        Input["Input Data"] -->|"wrapped in"| InputVol["Vol (Input)"]
        InputVol -->|"forward()"| Net["Neural Network"]
        Net -->|"produces"| Output["Output Vol"]
        Output -->|"compared with"| Target["Target Value"]
        Target -->|"backward()"| Gradients["Gradients"]
        Gradients -->|"getParamsAndGrads()"| ParamsGrads["Parameters & Gradients"]
        ParamsGrads -->|"train()"| Trainer["Trainer"]
        Trainer -->|"updates"| Parameters["Network Parameters"]
    end
```

1. Input data is wrapped in a Vol object
2. The Net performs forward propagation through all layers
3. The output is compared with the target to compute loss
4. Gradients are backpropagated through the network
5. The trainer updates network parameters based on the gradients

Sources: [src/convnet_net.js:101-128](), [Readme.md:45-59]()

## Component Interaction Example

This example demonstrates how the core components work together:

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Net as "Net"
    participant Vol as "Vol"
    participant Layers as "Layers"
    participant Trainer as "Trainer"
    
    App->>Net: makeLayers(layer_defs)
    Note over Net: Creates layer structure
    Net->>Layers: new Layer(def)
    Note over Layers: Layers initialize with weights in Vol objects
    
    App->>Vol: new Vol([data])
    Note over Vol: Creates input volume
    App->>Net: forward(vol)
    Net->>Layers: forward(vol)
    Note over Layers: Each layer performs computation and passes to next
    Layers->>Vol: Creates output Vol
    
    App->>Net: backward(target)
    Net->>Layers: backward()
    Note over Layers: Compute gradients
    Layers->>Vol: Store gradients in dw
    
    App->>Trainer: train(x, target)
    Trainer->>Net: forward(x)
    Trainer->>Net: backward(target)
    Trainer->>Net: getParamsAndGrads()
    Note over Trainer: Updates weights based on gradients
```

This diagram shows the typical workflow of creating a network, performing forward passes for prediction, computing gradients via backward passes, and using a trainer to update the network parameters.

Sources: [Readme.md:30-60](), [src/convnet_net.js:101-139]()

---

# Page: Vol: The Data Structure

# Vol: The Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [src/convnet_vol.js](src/convnet_vol.js)

</details>



## Purpose and Overview

This document provides a detailed explanation of the `Vol` class, the fundamental data structure that powers ConvNetJS. Understanding `Vol` is essential for working with neural networks in this library, as it provides the foundation for storing and manipulating input data, weight parameters, activations, and gradients.

For information about neural network implementation using this data structure, see [Net: Neural Network Implementation](#2.2).

Sources: [src/convnet_vol.js:4-11](), [Readme.md:46-50]()

## Core Concept

The `Vol` class represents a 3D volume of numbers, characterized by width (sx), height (sy), and depth. It serves as the universal container for all numerical data flowing through the neural network, including:

- Input data
- Network weights
- Layer activations
- Gradients for backpropagation

```mermaid
graph TD
    subgraph "Vol Usage in ConvNetJS"
        I["Input Data"] --> V["Vol"]
        V --> W["Weights"]
        V --> A["Activations"]
        V --> G["Gradients"]
    end
```

Sources: [src/convnet_vol.js:4-10]()

## Internal Structure

The `Vol` class maintains two primary arrays:

- `.w`: Stores the actual values (weights, activations, or inputs)
- `.dw`: Stores gradients with respect to the values during backpropagation

Both arrays are flat, one-dimensional arrays that represent 3D data through index calculations.

```mermaid
classDiagram
    class Vol {
        +number sx
        +number sy
        +number depth
        +Float64Array w
        +Float64Array dw
        +get(x, y, d)
        +set(x, y, d, v)
        +add(x, y, d, v)
        +get_grad(x, y, d)
        +set_grad(x, y, d, v)
        +add_grad(x, y, d, v)
        +cloneAndZero()
        +clone()
        +addFrom(V)
        +addFromScaled(V, a)
        +setConst(a)
        +toJSON()
        +fromJSON(json)
    }
```

Sources: [src/convnet_vol.js:11-47](), [src/convnet_vol.js:49-108]()

## Data Representation

The `Vol` class uses a clever indexing scheme to represent 3D data in a flat array. The position (x, y, d) in the 3D volume is mapped to a 1D index in the underlying arrays using:

```
index = ((sx * y) + x) * depth + d
```

Where:
- x: Position along width (0 to sx-1)
- y: Position along height (0 to sy-1)
- d: Position along depth (0 to depth-1)
- sx: Width of the volume
- depth: Depth of the volume

```mermaid
graph TD
    subgraph "3D to 1D Mapping"
        A["3D Coordinates (x, y, d)"] --> B["Mapping Function: ((sx * y) + x) * depth + d"]
        B --> C["1D Index in Arrays (w and dw)"]
    end
```

Sources: [src/convnet_vol.js:50-73]()

## Creating Vol Instances

There are two primary ways to initialize a `Vol` object:

### 1. From 1D Array

When provided with a 1D array, `Vol` creates a volume with dimensions 1×1×N, where N is the length of the array.

```javascript
// Creates a Vol with dimensions 1×1×2, containing values [0.3, -0.5]
var x = new convnetjs.Vol([0.3, -0.5]); 
```

### 2. From Dimensions

When provided with dimensions (sx, sy, depth), `Vol` creates a volume of that size. An optional fourth parameter can specify a constant value to fill the volume with; otherwise, it's filled with small random values.

```javascript
// Creates a 32×32×3 volume with random values
var inputVol = new convnetjs.Vol(32, 32, 3); 

// Creates a 5×5×20 volume filled with zeros
var filterVol = new convnetjs.Vol(5, 5, 20, 0.0);
```

### Initialization Strategy

When no constant value is provided, `Vol` uses a smart weight initialization strategy to normalize the variance of the output, scaling random values by:

```
scale = Math.sqrt(1.0/(sx*sy*depth))
```

This normalization is crucial for effective training, ensuring that neurons with many incoming connections don't have outputs with excessively large variance.

Sources: [src/convnet_vol.js:11-47](), [Readme.md:46]()

## Core Operations

### Value Access and Manipulation

The `Vol` class provides methods to access and modify values at specific coordinates:

- `get(x, y, d)`: Returns the value at position (x,y,d)
- `set(x, y, d, v)`: Sets the value at position (x,y,d) to v
- `add(x, y, d, v)`: Adds v to the value at position (x,y,d)

### Gradient Operations

Similar methods exist for working with gradients:

- `get_grad(x, y, d)`: Returns the gradient at position (x,y,d)
- `set_grad(x, y, d, v)`: Sets the gradient at position (x,y,d) to v
- `add_grad(x, y, d, v)`: Adds v to the gradient at position (x,y,d)

### Utility Methods

The `Vol` class also provides several utility methods:

- `cloneAndZero()`: Creates a new volume with the same dimensions but filled with zeros
- `clone()`: Creates an exact copy of the volume
- `addFrom(V)`: Adds values from another volume V
- `addFromScaled(V, a)`: Adds values from another volume V, scaled by factor a
- `setConst(a)`: Sets all values in the volume to constant a

Sources: [src/convnet_vol.js:49-84]()

## Integration with Neural Networks

In the context of neural networks, `Vol` instances are used in several key ways:

```mermaid
flowchart LR
    subgraph "Vol in Neural Network Pipeline"
        I["Input Data"] --> V["Vol Instance"]
        V --> N["Network Forward Pass"]
        N --> O["Output Vol (Probabilities)"]
        O --> L["Loss Calculation"]
        L --> B["Backpropagation"]
        B --> G["Gradient Updates in Vol.dw"]
    end
```

1. **Input Representation**: Raw input data is wrapped in a `Vol` instance before being fed to the network.
   ```javascript
   var x = new convnetjs.Vol([0.3, -0.5]); // Create input Vol
   var prob = net.forward(x); // Pass to network
   ```

2. **Weight Storage**: All learnable parameters in the network are stored as `Vol` instances.

3. **Activation Storage**: Each layer's activations are stored in `Vol` instances.

4. **Gradient Accumulation**: During backpropagation, gradients are accumulated in the `.dw` field of each relevant `Vol`.

5. **Probability Output**: The network's output (often class probabilities) is returned as a `Vol` instance.
   ```javascript
   var prob = net.forward(x);
   console.log('probability that x is class 0: ' + prob.w[0]);
   ```

Sources: [Readme.md:45-60]()

## Serialization Support

The `Vol` class provides methods for serialization and deserialization:

- `toJSON()`: Converts the `Vol` instance to a JSON-compatible object
- `fromJSON(json)`: Restores a `Vol` instance from a JSON object

This allows for saving and loading trained models.

```javascript
// Serialize a Vol instance
var json = someVol.toJSON();

// Later, recreate the Vol
var newVol = new convnetjs.Vol(1, 1, 1); // Create placeholder
newVol.fromJSON(json); // Restore data
```

The JSON representation includes dimensions (sx, sy, depth) and the values array (w), but not gradients (dw) to save space.

Sources: [src/convnet_vol.js:85-107]()

## Relationship to Other Core Components

The `Vol` class is one of the three core components of ConvNetJS, alongside the `Net` and `Trainer` classes.

```mermaid
graph TD
    subgraph "ConvNetJS Core Components"
        V["Vol"] -->|"data container"| N["Net"]
        N -->|"computes gradients"| G["Gradients in Vol.dw"]
        G -->|"used by"| T["Trainer"]
        T -->|"updates"| W["Weights in Vol.w"]
    end
```

- `Vol` provides the data structure for storing all numerical data
- `Net` operates on `Vol` instances, performing forward and backward passes
- `Trainer` uses the gradients in `Vol.dw` to update the weights in `Vol.w`

Sources: [Readme.md:45-60]()

## Performance Considerations

The `Vol` class uses typed arrays (via the `global.zeros()` utility) for better performance compared to regular JavaScript arrays. This allows for efficient numerical operations on large volumes of data, which is crucial for neural network training.

Sources: [src/convnet_vol.js:19-21](), [src/convnet_vol.js:31-32]()

---

# Page: Net: Neural Network Implementation

# Net: Neural Network Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [src/convnet_net.js](src/convnet_net.js)

</details>



## 1. Purpose and Overview

This document provides a detailed explanation of the `Net` class in ConvNetJS, which serves as the central component for neural network management. The `Net` class is responsible for creating, organizing, and executing operations on neural network architectures by managing layers and their interactions. For information about the fundamental data structure used by the network, see [Vol: The Data Structure](#2.1), and for details about training algorithms, see [Trainers and Optimization](#2.4).

```mermaid
graph TD
    subgraph "Net Class Position in Architecture"
        Vol["Vol (Data Container)"] -->|"provides data to"| Net
        Net["Net (Layer Management)"] -->|"uses"| Layers["Layer Types"]
        Net -->|"provides gradients to"| Trainer["Trainer (Optimization)"]
        Trainer -->|"updates weights in"| Net
    end
```

Sources: [src/convnet_net.js:6-11](https://github.com/karpathy/convnetjs/blob/master/src/convnet_net.js#L6-L11)

## 2. Core Functionality

The `Net` class maintains an array of layer objects and handles data flow between them. Its core responsibility is coordinating forward and backward passes, which are essential for both inference and training processes.

```mermaid
flowchart LR
    subgraph "Net Core Functionality"
        direction TB
        input["Input Data (Vol)"] -->|"forward()"| layers["Layer Pipeline"] 
        layers -->|"getPrediction()"| output["Prediction/Output"]
        target["Target Values"] -->|"backward()"| layers
        layers -->|"getParamsAndGrads()"| gradients["Parameters & Gradients"]
    end
```

Sources: [src/convnet_net.js:12-139](https://github.com/karpathy/convnetjs/blob/master/src/convnet_net.js#L12-L139)

## 3. Detailed Implementation

### 3.1 Constructor

The `Net` constructor is minimalist, simply initializing an empty array to store network layers.

```javascript
var Net = function(options) {
  this.layers = [];
}
```

Sources: [src/convnet_net.js:8-10]()

### 3.2 Layer Management

#### 3.2.1 Network Creation

The `makeLayers` method is responsible for constructing the neural network from layer definitions. It accepts an array of layer definition objects and transforms them into actual layer instances.

```mermaid
flowchart TD
    subgraph "makeLayers Method Flow"
        start["Layer Definitions"] -->|"validate"| check["Check requirements"]
        check -->|"process"| desugar["Desugar definitions"]
        desugar -->|"create"| layers["Create layer objects"]
        layers -->|"connect"| connect["Connect layers"]
        connect --> finish["Complete network"]
    end

    subgraph "Layer Definition Example"
        layerDef["Layer Definition Object:
        {type: 'conv', 
         sx: 5, 
         filters: 16, 
         stride: 1,
         activation: 'relu'}"]
    end
```

Key aspects of `makeLayers`:

1. **Validation**: Ensures at least one input layer and one loss layer are provided
2. **Desugar**: Automatically adds activation and dropout layers based on specifications
3. **Layer Creation**: Instantiates appropriate layer classes for each definition
4. **Layer Connection**: Connects layers by setting input dimensions based on previous layer's output

Sources: [src/convnet_net.js:15-99]()

#### 3.2.2 Layer Types Supported

The `Net` class can manage a variety of layer types including:

| Layer Type | Purpose | Class Name |
|------------|---------|------------|
| Input | Handles input data | `InputLayer` |
| Fully Connected | Regular neural network layer | `FullyConnLayer` |
| Convolutional | Applies convolutions for feature extraction | `ConvLayer` |
| Pooling | Reduces spatial dimensions | `PoolLayer` |
| Activation | Applies non-linear functions (ReLU, Sigmoid, Tanh) | `ReluLayer`, `SigmoidLayer`, `TanhLayer` |
| Normalization | Local response normalization | `LocalResponseNormalizationLayer` |
| Dropout | Regularization technique | `DropoutLayer` |
| Loss | Output layers (Softmax, Regression, SVM) | `SoftmaxLayer`, `RegressionLayer`, `SVMLayer` |
| Maxout | Implements maxout activation | `MaxoutLayer` |

Sources: [src/convnet_net.js:82-97]()

### 3.3 Forward and Backward Propagation

#### 3.3.1 Forward Propagation

The `forward` method propagates input data through the network layers sequentially, supporting both training and prediction modes.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant N as "Net"
    participant L0 as "Layer[0] (Input)"
    participant L1 as "Layer[1]"
    participant Ln as "Layer[n] (Output)"
    
    C->>N: forward(inputVol, is_training)
    N->>L0: forward(inputVol, is_training)
    L0->>N: activation
    N->>L1: forward(activation, is_training)
    L1->>N: activation
    Note over N,L1: Process continues through all layers
    N->>Ln: forward(activation, is_training)
    Ln->>N: final_activation
    N->>C: return final_activation
```

Sources: [src/convnet_net.js:101-111]()

#### 3.3.2 Backward Propagation

The `backward` method computes gradients with respect to all parameters by propagating errors backward through the network.

```mermaid
sequenceDiagram
    participant C as "Client Code"
    participant N as "Net"
    participant Ln as "Layer[n] (Loss)"
    participant Ln1 as "Layer[n-1]"
    participant L0 as "Layer[0] (Input)"
    
    C->>N: backward(targetValues)
    N->>Ln: backward(targetValues)
    Ln->>N: loss
    N->>Ln1: backward()
    Note over N,Ln1: Process continues backward through all layers
    N->>L0: backward()
    N->>C: return loss
```

Sources: [src/convnet_net.js:120-128]()

### 3.4 Parameter Management

The `getParamsAndGrads` method collects parameters and their respective gradients from all network layers, which is essential for optimization algorithms during training.

Sources: [src/convnet_net.js:129-139]()

### 3.5 Prediction Extraction

The `getPrediction` method provides a convenience function for obtaining the class prediction from a softmax output layer.

```javascript
getPrediction: function() {
  // Finds the index of the highest probability in the output
  var S = this.layers[this.layers.length-1];
  // Ensure the last layer is softmax
  assert(S.layer_type === 'softmax', 'getPrediction assumes softmax as last layer!');
  
  // Find the maximum value and its index
  var p = S.out_act.w;
  var maxv = p[0];
  var maxi = 0;
  for(var i=1;i<p.length;i++) {
    if(p[i] > maxv) { maxv = p[i]; maxi = i;}
  }
  return maxi;
}
```

Sources: [src/convnet_net.js:140-153]()

### 3.6 Serialization

The `Net` class provides serialization capabilities through `toJSON` and `fromJSON` methods, allowing networks to be saved and loaded.

```mermaid
flowchart LR
    subgraph "Serialization Process"
        net["Net Object"] -->|"toJSON()"| json["JSON Object"]
        json -->|"fromJSON()"| netRestore["Restored Net Object"]
    end
```

The serialization process:
1. Converts each layer to its JSON representation
2. Combines them into a network-level JSON object
3. Can reconstruct the network from the JSON representation

Sources: [src/convnet_net.js:154-184]()

## 4. Usage Examples

### 4.1 Creating a Simple Neural Network

```javascript
// Define network architecture
var layer_defs = [];
// Input layer (2 dimensions)
layer_defs.push({type:'input', out_sx:1, out_sy:1, out_depth:2});
// Hidden layer with ReLU activation
layer_defs.push({type:'fc', num_neurons:20, activation:'relu'});
// Output layer (10 classes)
layer_defs.push({type:'softmax', num_classes:10});

// Create the network
var net = new convnetjs.Net();
net.makeLayers(layer_defs);
```

### 4.2 Forward and Backward Pass Example

```javascript
// Forward pass (prediction)
var x = new convnetjs.Vol([0.3, -0.5]);  // Input data
var prob = net.forward(x);                // Returns output activations

// Access prediction
var predicted_class = net.getPrediction();

// Compute loss and backprop (training)
var target_class = 3;
var loss = net.backward(target_class);    // Computes gradients

// Get parameters and gradients for optimizer
var params_and_grads = net.getParamsAndGrads();
```

Sources: [Readme.md:30-60]()

## 5. Key Implementation Details

### 5.1 Automatic Layer Expansion ("Desugar")

The `desugar` function inside `makeLayers` handles several important features:

1. **Automatic FC Layers**: Adds fully connected layers before softmax/regression layers
2. **Activation Layers**: Automatically inserts activation layers based on the `activation` property
3. **Dropout Integration**: Adds dropout layers when a `drop_prob` is specified
4. **Bias Initialization**: Sets appropriate bias initialization values for different activations

This simplifies network definition by allowing users to specify high-level properties without explicitly defining every layer.

Sources: [src/convnet_net.js:22-68]()

### 5.2 Layer Connectivity

The network ensures proper connectivity by automatically setting the input dimensions of each layer based on the output dimensions of the previous layer:

```javascript
if(i>0) {
  var prev = this.layers[i-1];
  def.in_sx = prev.out_sx;
  def.in_sy = prev.out_sy;
  def.in_depth = prev.out_depth;
}
```

Sources: [src/convnet_net.js:75-80]()

## 6. Summary

The `Net` class serves as the backbone of ConvNetJS, providing a flexible framework for defining, training, and using neural networks directly in JavaScript. Its key features include:

1. Simple API for network definition
2. Automatic handling of layer connections
3. Forward and backward propagation implementation
4. Parameter and gradient management
5. Serialization support

The class is designed to be user-friendly while still supporting complex neural network architectures, with a focus on browser-based execution.

Sources: [src/convnet_net.js:1-188]()

---

# Page: Layer Types

# Layer Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_input.js](src/convnet_layers_input.js)
- [src/convnet_net.js](src/convnet_net.js)
- [src/convnet_util.js](src/convnet_util.js)

</details>



This document provides an overview of the various layer types available in ConvNetJS. Layers are the fundamental building blocks of neural networks in this library. Each layer has a specific function in the neural network architecture, transforming inputs through a series of operations to produce outputs. For detailed information about specific layer categories, please refer to the dedicated pages on [Input and Utility Layers](#2.3.1), [Convolutional and Fully Connected Layers](#2.3.2), [Activation and Pooling Layers](#2.3.3), and [Loss Layers](#2.3.4).

## Layer Hierarchy

ConvNetJS implements various types of neural network layers that follow a common interface but perform different operations. These layers can be categorized into five main groups based on their functionality.

```mermaid
graph TD
    L["Layer"] --> IL["InputLayer"]
    L --> DPL["Dot Product Layers"]
    L --> PL["Pooling Layers"]
    L --> NL["Nonlinearity Layers"]
    L --> LL["Loss Layers"]
    L --> UL["Utility Layers"]
    
    DPL --> CL["ConvLayer"]
    DPL --> FCL["FullyConnLayer"]
    
    PL --> PooL["PoolLayer"]
    PL --> LRNL["LocalResponseNormalizationLayer"]
    
    NL --> RL["ReluLayer"]
    NL --> SL["SigmoidLayer"]
    NL --> TL["TanhLayer"]
    NL --> ML["MaxoutLayer"]
    
    LL --> SoftL["SoftmaxLayer"]
    LL --> RegL["RegressionLayer"]
    LL --> SVML["SVMLayer"]
    
    UL --> DL["DropoutLayer"]
```

Sources: [src/convnet_net.js:82-96]()

## Layer Interface

All layers in ConvNetJS implement a common interface with methods for forward and backward propagation, parameter management, and serialization.

```mermaid
classDiagram
    class "Layer" {
        +in_act: Vol
        +out_act: Vol
        +layer_type: String
        +forward(Vol, is_training): Vol
        +backward(y): Number
        +getParamsAndGrads(): Array
        +toJSON(): Object
        +fromJSON(json): void
    }
```

Sources: [src/convnet_layers_input.js:20-44]()

## Layer Instantiation

When creating a neural network, the `Net` class instantiates different layer types based on the layer definitions provided by the user. The following diagram illustrates this process:

```mermaid
flowchart LR
    LD["Layer Definitions"] --> |"makeLayers()"| DC["Desugar Definitions"]
    DC --> |"Add implicit layers"| CL["Create Layers"]
    CL --> |"Instantiate by type"| NL["Network Layers"]
    NL --> |"Connect layers"| NN["Neural Network"]
```

Sources: [src/convnet_net.js:15-98]()

## Layer Categories

### 1. Input Layers

The `InputLayer` is the entry point for data into the neural network. It simply passes the input data through without modification.

```javascript
// Example definition
{type: 'input', out_depth: 3, out_sx: 32, out_sy: 32}
```

Sources: [src/convnet_layers_input.js:7-44]()

### 2. Dot Product Layers

Dot product layers perform matrix multiplications on their inputs:

- **ConvLayer**: Implements convolutional operations with spatial weight sharing.
- **FullyConnLayer**: Implements traditional fully connected neural network layers.

These layers contain learnable weight parameters that get updated during training.

Sources: [src/convnet_net.js:83-89]()

### 3. Pooling Layers

Pooling layers reduce the spatial dimensions of their inputs:

- **PoolLayer**: Performs downsampling operations (max pooling, average pooling).
- **LocalResponseNormalizationLayer**: Normalizes activations across feature maps.

Sources: [src/convnet_net.js:84-90]()

### 4. Nonlinearity Layers

Nonlinearity (activation) layers apply element-wise non-linear functions to their inputs:

- **ReluLayer**: Applies Rectified Linear Unit function (max(0, x)).
- **SigmoidLayer**: Applies sigmoid function (1/(1+e^-x)).
- **TanhLayer**: Applies hyperbolic tangent function.
- **MaxoutLayer**: Implements maxout activation function.

Sources: [src/convnet_net.js:91-94]()

### 5. Loss Layers

Loss layers compute the error between predictions and targets:

- **SoftmaxLayer**: For multi-class classification (outputs class probabilities).
- **RegressionLayer**: For regression problems (outputs continuous values).
- **SVMLayer**: Support Vector Machine loss for classification.

Sources: [src/convnet_net.js:87-95]()

### 6. Utility Layers

Utility layers provide additional functionality:

- **DropoutLayer**: Implements dropout regularization by randomly setting activations to zero during training.

Sources: [src/convnet_net.js:85]()

## Layer Definition Syntax

When defining a neural network in ConvNetJS, layers are specified as JavaScript objects with properties that determine their behavior. The library also provides automatic layer creation features that simplify network definition.

### Automatic Layer Creation

ConvNetJS includes several convenience features that automatically add layers based on configurations:

1. **Automatic FC layers**: When defining softmax, svm, or regression layers, fully connected layers are automatically added.
2. **Activation layers**: When specifying an `activation` property, the corresponding activation layer is automatically added.
3. **Dropout layers**: When specifying a `drop_prob` property, a dropout layer is automatically added.

```mermaid
flowchart TD
    UD["User Definition"] --> |"desugar()"| PD["Processed Definition"]
    
    subgraph "Layer Definition Processing"
        CS["Check for softmax/svm"] --> |"Add FC layer"| AF["Add FC layer"]
        AF --> |"Check for activation"| AA["Add activation"]
        AA --> |"Check for dropout"| AD["Add dropout"]
    end
    
    PD --> |"Layer creation"| FN["Final Network"]
```

Sources: [src/convnet_net.js:22-68]()

## Data Flow Through Layers

During forward and backward propagation, data flows through the layers as follows:

```mermaid
flowchart LR
    I["Input Data"] --> |"forward()"| L1["Layer 1"]
    L1 --> |"forward()"| L2["Layer 2"]
    L2 --> |"forward()"| L3["..."]
    L3 --> |"forward()"| LN["Layer N"]
    LN --> |"backward(y)"| GL["Gradient & Loss"]
    GL --> |"backward()"| BL3["Layer N-1"]
    BL3 --> |"backward()"| BL2["..."]
    BL2 --> |"backward()"| BL1["Layer 1"]
```

Sources: [src/convnet_net.js:104-128]()

## Layer Implementation in the Network

The `Net` class manages layers and coordinates the flow of data between them. When a network is created, layers are instantiated based on their type specifications and connected in sequence:

```javascript
// Example from makeLayers method
switch(def.type) {
  case 'fc': this.layers.push(new global.FullyConnLayer(def)); break;
  case 'conv': this.layers.push(new global.ConvLayer(def)); break;
  case 'pool': this.layers.push(new global.PoolLayer(def)); break;
  case 'relu': this.layers.push(new global.ReluLayer(def)); break;
  // ... other layer types
}
```

During forward propagation, the `Net.forward()` method passes data through each layer sequentially:

```javascript
forward: function(V, is_training) {
  if(typeof(is_training) === 'undefined') is_training = false;
  var act = this.layers[0].forward(V, is_training);
  for(var i=1;i<this.layers.length;i++) {
    act = this.layers[i].forward(act, is_training);
  }
  return act;
}
```

During backward propagation, the `Net.backward()` method computes gradients in reverse order:

```javascript
backward: function(y) {
  var N = this.layers.length;
  var loss = this.layers[N-1].backward(y); // last layer assumed to be loss layer
  for(var i=N-2;i>=0;i--) { // first layer assumed input
    this.layers[i].backward();
  }
  return loss;
}
```

Sources: [src/convnet_net.js:82-96](), [src/convnet_net.js:104-111](), [src/convnet_net.js:121-128]()

## Summary

ConvNetJS provides a diverse set of layer types that can be combined to create various neural network architectures. Each layer performs a specific function in the network, from processing inputs to computing loss. The layers follow a common interface, making it easy to extend the library with new layer types.

For detailed information about specific layer categories, see the dedicated pages on [Input and Utility Layers](#2.3.1), [Convolutional and Fully Connected Layers](#2.3.2), [Activation and Pooling Layers](#2.3.3), and [Loss Layers](#2.3.4).

---

# Page: Input and Utility Layers

# Input and Utility Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_input.js](src/convnet_layers_input.js)
- [src/convnet_util.js](src/convnet_util.js)

</details>



This document covers the essential input mechanisms and utility functions used throughout the ConvNetJS library. While input layers serve as the entry point for data into neural networks, utility functions provide critical support operations for all layer types. For information about other layer types like convolutional and fully connected layers, see [Convolutional and Fully Connected Layers](#2.3.2).

## 1. Input Layers

The `InputLayer` is the first layer in any neural network built with ConvNetJS, serving as the entry point for data into the network.

```mermaid
classDiagram
    class "InputLayer" {
        +out_depth: Number
        +out_sx: Number
        +out_sy: Number
        +layer_type: String
        +forward(V, is_training)
        +backward()
        +getParamsAndGrads()
        +toJSON()
        +fromJSON(json)
    }
    
    note for "InputLayer" "The input layer is simply a pass-through\nlayer that defines the dimensions\nof the input data. It performs no\ntransformations on the input volume."
```

Sources: [src/convnet_layers_input.js:7-44]()

### 1.1 Configuration Options

The `InputLayer` accepts the following configuration parameters through its constructor:

| Parameter | Aliases | Type | Default | Description |
|-----------|---------|------|---------|-------------|
| `out_depth` | `depth` | Number | 0 | Required. The depth (number of channels) of the input volume |
| `out_sx` | `sx`, `width` | Number | 1 | Optional. The width of the input volume |
| `out_sy` | `sy`, `height` | Number | 1 | Optional. The height of the input volume |

Sources: [src/convnet_layers_input.js:8-15]()

### 1.2 Input Layer Methods

The `InputLayer` implements several methods that align with the common layer interface in ConvNetJS:

1. **forward(V, is_training)** - Passes the input volume directly to the output
   ```javascript
   // Simply passes the input through without modification
   this.in_act = V;
   this.out_act = V;
   return this.out_act;
   ```

2. **backward()** - Empty implementation as input layers don't have parameters to update

3. **getParamsAndGrads()** - Returns an empty array since input layers have no trainable parameters

4. **toJSON() / fromJSON(json)** - Serialization methods for saving and loading the layer configuration

Sources: [src/convnet_layers_input.js:21-43]()

### 1.3 Data Flow Through Input Layer

```mermaid
flowchart LR
    subgraph "InputLayer"
        direction LR
        V["Input Volume (Vol)"] --> |"identity function"| Out["Output Volume (same Vol)"]
    end
    
    In["External Data"] --> V
    Out --> NextLayer["Next Layer in Network"]
    
    style In fill:white
    style NextLayer fill:white
```

Sources: [src/convnet_layers_input.js:21-25]()

## 2. Utility Functions

ConvNetJS includes a comprehensive set of utility functions that support the operation of all layer types. These utilities handle various common operations needed by neural networks.

```mermaid
flowchart TD
    subgraph "convnet_util.js"
        direction TB
        Random["Random Number\nUtilities"] 
        Array["Array\nUtilities"]
        Param["Parameter\nHandling"]
        Error["Error\nHandling"]
    end
    
    Random --> |"used by"| Layers["Neural Network Layers"]
    Array --> |"used by"| Layers
    Param --> |"used by"| Layers
    Error --> |"used by"| Layers
    
    style Layers fill:white
```

Sources: [src/convnet_util.js:4-135]()

### 2.1 Random Number Utilities

The library provides several functions for generating random numbers, which are essential for weight initialization and stochastic operations:

| Function | Signature | Description |
|----------|-----------|-------------|
| `gaussRandom()` | `gaussRandom()` | Generates a random sample from a Gaussian distribution with mean 0 and variance 1 using the Box-Muller transform |
| `randf()` | `randf(a, b)` | Returns a random float in the range [a, b] |
| `randi()` | `randi(a, b)` | Returns a random integer in the range [a, b] |
| `randn()` | `randn(mu, std)` | Returns a random number from a Gaussian distribution with mean `mu` and standard deviation `std` |

Sources: [src/convnet_util.js:4-23]()

### 2.2 Array Utilities

Array utilities provide essential functionality for handling numerical data:

| Function | Signature | Description |
|----------|-----------|-------------|
| `zeros()` | `zeros(n)` | Creates an array of zeros with length n (uses Float64Array if supported) |
| `arrContains()` | `arrContains(arr, elt)` | Checks if array `arr` contains element `elt` |
| `arrUnique()` | `arrUnique(arr)` | Returns a new array with duplicate elements removed |
| `maxmin()` | `maxmin(w)` | Returns an object with the maximum and minimum values and their indices in array `w` |
| `randperm()` | `randperm(n)` | Creates a random permutation of numbers from 0 to n-1 |
| `weightedSample()` | `weightedSample(lst, probs)` | Samples from list `lst` according to probabilities in `probs` |

Sources: [src/convnet_util.js:25-95]()

### 2.3 Parameter Handling

The `getopt` function provides a convenient way to handle default parameter values:

```javascript
// Usage example
var depth = getopt(opt, ['out_depth', 'depth'], 0);
```

This function checks if the specified field exists in the options object and returns its value if present, otherwise returns the default value. It can also check multiple field names for the same parameter, useful for handling alternative parameter names.

Sources: [src/convnet_util.js:98-113]()

### 2.4 Error Handling

The library includes an `assert` function for validation and error checking:

```javascript
// Usage example
assert(depth > 0, "Input depth must be a positive number");
```

This function throws an error with the specified message if the condition evaluates to false.

Sources: [src/convnet_util.js:115-123]()

## 3. Integration with Neural Network Architecture

```mermaid
flowchart LR
    subgraph "Neural Network Data Flow"
        direction LR
        Input["Input Data"] --> InputLayer["InputLayer"]
        InputLayer --> |"forward pass"| NextLayer["Subsequent Layers"]
        NextLayer --> |"backward pass"| InputLayer
        
        Utils["Utility Functions"] -.-> |"support"| InputLayer
        Utils -.-> |"support"| NextLayer
    end
```

Sources: [src/convnet_layers_input.js:21-26](), [src/convnet_util.js:4-135]()

### 3.1 Relationship to Vol Data Structure

The `InputLayer` works directly with the `Vol` data structure, which is the fundamental data container in ConvNetJS. The layer accepts a `Vol` instance as input during the forward pass and passes it through unchanged. For more information about the `Vol` class, see [Vol: The Data Structure](#2.1).

```mermaid
classDiagram
    class "Vol" {
        +w: Array
        +dw: Array
        +sx: Number
        +sy: Number
        +depth: Number
    }
    
    class "InputLayer" {
        +out_depth: Number
        +out_sx: Number
        +out_sy: Number
        +layer_type: String
        +in_act: Vol
        +out_act: Vol
    }
    
    "Vol" <-- "InputLayer" : uses as input/output
```

Sources: [src/convnet_layers_input.js:21-24]()

### 3.2 Input Layer in Network Construction

When constructing a neural network with ConvNetJS, the `InputLayer` is typically the first layer specified. Its dimensions determine what input data the network can accept. For example, for image data, you would specify the width, height, and number of channels (typically 3 for RGB images or 1 for grayscale).

Here's how you would typically configure an `InputLayer`:

```javascript
// For a 32x32 RGB image
var layer = new InputLayer({
    out_sx: 32,   // width
    out_sy: 32,   // height
    out_depth: 3  // RGB channels
});
```

Sources: [src/convnet_layers_input.js:7-18]()

## Summary

The `InputLayer` and utility functions form the foundation of neural networks in ConvNetJS:

- The `InputLayer` defines the input dimensions and serves as the entry point for data
- Utility functions provide essential operations for random number generation, array manipulation, parameter handling, and error checking
- Together, they support the construction and operation of complex neural network architectures

These components are designed to be simple but effective, providing the necessary building blocks for more complex layer types and network configurations that we'll explore in subsequent sections of the documentation.

---

# Page: Convolutional and Fully Connected Layers

# Convolutional and Fully Connected Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_dotproducts.js](src/convnet_layers_dotproducts.js)

</details>



## Purpose and Scope

This document covers the implementation of ConvLayer (convolutional layer) and FullyConnLayer (fully connected layer) in ConvNetJS. These layers form the primary computational building blocks of neural networks as they perform dot products between inputs and weights, albeit with different connectivity patterns and weight sharing schemes. Both layers are implemented in the same file due to their similar mathematical foundations.

For information about activation and pooling operations that typically follow these layers, see [Activation and Pooling Layers](#2.3.3). For information about the data structure used by these layers, see [Vol: The Data Structure](#2.1).

Sources: [src/convnet_layers_dotproducts.js:5-10]()

## Layer Hierarchy

```mermaid
graph TD
    Layer["Layer Interface"] --> DP["Dot Product Layers"]
    DP --> ConvLayer["ConvLayer (Convolutional)"]
    DP --> FullyConnLayer["FullyConnLayer (Fully Connected)"]
    
    ConvLayer --"Forward Pass"--> OutputConv["Convoluted Output (Feature Maps)"]
    FullyConnLayer --"Forward Pass"--> OutputFC["Vector Output"]
    
    ConvLayer --"Uses"--> Vol1["Vol: Stores Filters 
    and Biases"]
    FullyConnLayer --"Uses"--> Vol2["Vol: Stores Weights
    and Biases"]
```

Sources: [src/convnet_layers_dotproducts.js:7-10](), [src/convnet_layers_dotproducts.js:11-171](), [src/convnet_layers_dotproducts.js:173-270]()

## Convolutional Layer (ConvLayer)

The ConvLayer implements 2D convolution operations with configurable filter size, stride, and padding. It applies a set of learnable filters to its input, producing an output volume of feature maps.

### Parameters and Properties

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| filters | Number | Yes | Number of filters (output depth) |
| sx | Number | Yes | Width of each filter |
| in_depth | Number | Yes | Depth of input volume |
| in_sx | Number | Yes | Width of input volume |
| in_sy | Number | Yes | Height of input volume |
| sy | Number | No | Height of each filter (defaults to sx) |
| stride | Number | No | Step size for sliding filter (defaults to 1) |
| pad | Number | No | Zero padding around input borders (defaults to 0) |
| l1_decay_mul | Number | No | L1 regularization multiplier (defaults to 0) |
| l2_decay_mul | Number | No | L2 regularization multiplier (defaults to 1) |

Sources: [src/convnet_layers_dotproducts.js:11-40]()

### Convolution Operation

```mermaid
graph TD
    subgraph "ConvLayer Structure"
        Input["Input Volume (in_sx × in_sy × in_depth)"]
        Filters["Filters (out_depth filters of 
        size sx × sy × in_depth)"]
        Biases["Biases (1 × 1 × out_depth)"]
        Output["Output Volume 
        (out_sx × out_sy × out_depth)"]
    end
    
    Input --> Convolution["Convolution Operation"]
    Filters --> Convolution
    Convolution --> BiasAddition["Add Bias"]
    Biases --> BiasAddition
    BiasAddition --> Output
    
    subgraph "Dimensions"
        Calc["out_sx = floor((in_sx + 2*pad - sx)/stride + 1)
        out_sy = floor((in_sy + 2*pad - sy)/stride + 1)"]
    end
```

Sources: [src/convnet_layers_dotproducts.js:32-33](), [src/convnet_layers_dotproducts.js:43-82]()

### Implementation Details

1. **Initialization**:
   - Creates an array of filter volumes: `this.filters` (each is a Vol of size sx × sy × in_depth)
   - Creates a bias volume: `this.biases` (a Vol of size 1 × 1 × out_depth)

2. **Forward Pass**:
   - Iterates through each spatial position in the output volume
   - For each position, computes the convolution by sliding the filter over the input
   - Adds the bias term for each filter
   - Stores results in the output volume

3. **Backward Pass**:
   - Computes gradients of the loss with respect to filters and biases
   - Computes gradients of the loss with respect to the input volume for backpropagation

Sources: [src/convnet_layers_dotproducts.js:37-40](), [src/convnet_layers_dotproducts.js:43-82](), [src/convnet_layers_dotproducts.js:83-121]()

## Fully Connected Layer (FullyConnLayer)

The FullyConnLayer implements a traditional fully connected neural network layer where each output neuron is connected to every input neuron. It's equivalent to a ConvLayer with filters that cover the entire input volume.

### Parameters and Properties

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| num_neurons or filters | Number | Yes | Number of output neurons |
| in_sx | Number | Yes | Width of input volume |
| in_sy | Number | Yes | Height of input volume |
| in_depth | Number | Yes | Depth of input volume |
| l1_decay_mul | Number | No | L1 regularization multiplier (defaults to 0) |
| l2_decay_mul | Number | No | L2 regularization multiplier (defaults to 1) |
| bias_pref | Number | No | Initial bias value (defaults to 0) |

Sources: [src/convnet_layers_dotproducts.js:173-194]()

### Fully Connected Operation

```mermaid
graph TD
    subgraph "FullyConnLayer Structure"
        Input["Input Volume (Flattened to 1D Array)"]
        Weights["Weights (array of out_depth filters,
        each of size 1 × 1 × num_inputs)"]
        Biases["Biases (1 × 1 × out_depth)"]
        Output["Output Volume (1 × 1 × out_depth)"]
    end
    
    Input --> DotProduct["Dot Product Operations"]
    Weights --> DotProduct
    DotProduct --> BiasAddition["Add Bias"]
    Biases --> BiasAddition
    BiasAddition --> Output
    
    subgraph "Details"
        Calc["num_inputs = in_sx * in_sy * in_depth
        out_sx = 1, out_sy = 1"]
    end
```

Sources: [src/convnet_layers_dotproducts.js:184-188](), [src/convnet_layers_dotproducts.js:198-213]()

### Implementation Details

1. **Initialization**:
   - Computes total number of inputs: `this.num_inputs` (in_sx * in_sy * in_depth)
   - Creates an array of weight volumes: `this.filters` (each is a Vol of size 1 × 1 × num_inputs)
   - Creates a bias volume: `this.biases` (a Vol of size 1 × 1 × out_depth)

2. **Forward Pass**:
   - For each output neuron, computes the dot product between its weight vector and the flattened input
   - Adds the bias term for each output neuron
   - Stores results in the output volume (size 1 × 1 × out_depth)

3. **Backward Pass**:
   - Computes gradients of the loss with respect to weights and biases
   - Computes gradients of the loss with respect to the input volume for backpropagation

Sources: [src/convnet_layers_dotproducts.js:192-194](), [src/convnet_layers_dotproducts.js:198-213](), [src/convnet_layers_dotproducts.js:214-228]()

## Common Methods and Patterns

Both ConvLayer and FullyConnLayer share similar interfaces and methods:

### Parameter and Gradient Management

Both layers implement `getParamsAndGrads()` which returns an array of parameter/gradient pairs for the optimization algorithms. This includes:
- Parameters and gradients for all filters/weights
- Parameters and gradients for biases (with regularization disabled)

Sources: [src/convnet_layers_dotproducts.js:122-129](), [src/convnet_layers_dotproducts.js:229-236]()

### Serialization

Both layers implement `toJSON()` and `fromJSON()` methods to support saving and loading models:

1. **toJSON()**:
   - Serializes all layer configuration parameters
   - Serializes all filters/weights and biases

2. **fromJSON()**:
   - Reconstructs the layer from a serialized state
   - Restores all filters/weights and biases

Sources: [src/convnet_layers_dotproducts.js:130-170](), [src/convnet_layers_dotproducts.js:237-269]()

## Performance Considerations

Both layers contain optimization techniques to improve performance:

1. **ConvLayer**:
   - Uses bitwise operations (`|0`) for integer calculations
   - Directly accesses Vol's internal array (`w` property) to avoid function call overhead
   - Contains optimized convolution code that achieves 2x speedup over previous implementations

2. **FullyConnLayer**:
   - Directly accesses Vol's internal array (`w` property) for efficiency
   - Pre-computes the total number of inputs to avoid repeated calculations

Sources: [src/convnet_layers_dotproducts.js:44-71](), [src/convnet_layers_dotproducts.js:202-208]()

## Integration with ConvNetJS

These layers form the computational core of most neural networks in ConvNetJS. They are typically:

1. Created and configured when defining a neural network architecture
2. Connected to input layers, activation layers, and loss layers
3. Optimized during training using gradients computed in the backward pass

For usage in the context of a complete neural network, see [Net: Neural Network Implementation](#2.2).

---

# Page: Activation and Pooling Layers

# Activation and Pooling Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_nonlinearities.js](src/convnet_layers_nonlinearities.js)
- [src/convnet_layers_pool.js](src/convnet_layers_pool.js)

</details>



## Purpose and Scope

This document details the activation (nonlinearity) layers and pooling operations available in ConvNetJS. Activation functions introduce non-linearity into neural networks, allowing them to learn complex patterns, while pooling operations reduce spatial dimensions and provide translation invariance. These components are essential building blocks that work alongside the convolutional and fully connected layers covered in [Convolutional and Fully Connected Layers](#2.3.2).

## Activation Layers

Activation layers apply element-wise nonlinear transformations to their inputs. ConvNetJS implements four common activation functions: ReLU, Sigmoid, Tanh, and Maxout.

```mermaid
flowchart LR
    subgraph "Common Layer Interface"
        forward["forward(V, is_training)"]
        backward["backward()"]
        getParams["getParamsAndGrads()"]
        toJSON["toJSON()"]
        fromJSON["fromJSON(json)"]
    end
    
    subgraph "Activation Layers"
        ReluLayer["ReluLayer"]
        SigmoidLayer["SigmoidLayer"]
        TanhLayer["TanhLayer"]
        MaxoutLayer["MaxoutLayer"]
    end
    
    ReluLayer --> forward
    ReluLayer --> backward
    ReluLayer --> getParams
    ReluLayer --> toJSON
    ReluLayer --> fromJSON
    
    SigmoidLayer --> forward
    SigmoidLayer --> backward
    SigmoidLayer --> getParams
    SigmoidLayer --> toJSON
    SigmoidLayer --> fromJSON
    
    TanhLayer --> forward
    TanhLayer --> backward
    TanhLayer --> getParams
    TanhLayer --> toJSON
    TanhLayer --> fromJSON
    
    MaxoutLayer --> forward
    MaxoutLayer --> backward
    MaxoutLayer --> getParams
    MaxoutLayer --> toJSON
    MaxoutLayer --> fromJSON
```

Sources: [src/convnet_layers_nonlinearities.js:1-290]()

### ReLU Layer

The Rectified Linear Unit (ReLU) implements the nonlinearity `f(x) = max(0, x)`, which outputs the input for all positive values and zero for all negative values.

#### Implementation Details

- **Forward Pass**: Clones the input volume and applies the threshold function to each element
- **Backward Pass**: Gradients only flow through units that were active (positive) in the forward pass
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "ReluLayer"
        in["Input x"] --> operation["max(0,x)"] --> out["Output"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> condition{"x > 0?"}
        condition -->|"Yes"| pass["Pass Gradient"]
        condition -->|"No"| zero["Zero Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:5-56]()

### Sigmoid Layer

The Sigmoid layer implements the nonlinearity `f(x) = 1/(1+e^(-x))`, which squashes the input into the range (0,1).

#### Implementation Details

- **Forward Pass**: Applies the sigmoid function to each element of the input volume
- **Backward Pass**: Computes the derivative as `v * (1 - v)` where `v` is the output of the sigmoid
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "SigmoidLayer"
        in["Input x"] --> operation["1/(1+e^(-x))"] --> out["Output [0,1]"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> scale["Scale by v*(1-v)"] --> grad_out["Output Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:58-110]()

### Tanh Layer

The Tanh layer implements the hyperbolic tangent nonlinearity `f(x) = (e^(2x) - 1)/(e^(2x) + 1)`, which squashes the input into the range (-1,1).

#### Implementation Details

- **Forward Pass**: Applies the tanh function to each element of the input volume
- **Backward Pass**: Computes the derivative as `(1 - v^2)` where `v` is the output of the tanh
- **Parameters**: None (parameter-free layer)

```mermaid
flowchart LR
    subgraph "TanhLayer"
        in["Input x"] --> operation["tanh(x)"] --> out["Output [-1,1]"]
    end
    
    subgraph "Gradient Flow"
        grad_in["Input Gradient"] --> scale["Scale by (1-v^2)"] --> grad_out["Output Gradient"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:228-283]()

### Maxout Layer

The Maxout layer implements a more complex nonlinearity that takes groups of neurons and outputs the maximum value within each group. This allows the network to learn a piecewise linear approximation of any convex function.

#### Implementation Details

- **Forward Pass**: Divides input units into groups of size `group_size` and outputs the maximum value within each group
- **Backward Pass**: Gradient only flows through the unit that had the maximum value in each group
- **Configuration**: Requires specifying `group_size` (default 2)
- **Output Size**: The output depth is reduced by a factor of `group_size`

```mermaid
flowchart TD
    subgraph "MaxoutLayer"
        in["Input Features"] --> groups["Group into blocks of size group_size"]
        groups --> max["Take maximum within each group"]
        max --> out["Output Features (reduced depth)"]
    end
    
    subgraph "Memory Management"
        switches["Store indices of max values"]
        switches --> backward["Use during backward pass"]
    end
```

Sources: [src/convnet_layers_nonlinearities.js:112-226]()

## Pooling Layer

The Pooling layer reduces the spatial dimensions (width and height) of the input volume. ConvNetJS implements max pooling, which takes the maximum value in each pooling window.

### Implementation Details

- **Forward Pass**: Slides a window of size `sx × sy` over the input volume and takes the maximum value within each window
- **Backward Pass**: Gradient only flows through the unit that had the maximum value in each pooling window
- **Configuration**:
  - `sx`, `sy`: Filter size (default: `sy = sx`)
  - `stride`: Step size for sliding the window (default: 2)
  - `pad`: Zero-padding around the input volume (default: 0)

```mermaid
flowchart TD
    subgraph "PoolLayer Configuration"
        sx["sx: Filter width"]
        sy["sy: Filter height"]
        stride["stride: Step size"]
        pad["pad: Zero padding"]
    end
    
    subgraph "Forward Process"
        input["Input Volume"] --> slide["Slide window across volume"]
        slide --> max["Take maximum in each window"]
        max --> output["Output Volume (reduced size)"]
    end
    
    subgraph "Size Calculation"
        calc["out_sx = floor((in_sx + pad*2 - sx)/stride + 1)"]
    end
    
    subgraph "Backward Process"
        switches["Track position (switchx, switchy) of max values"]
        grad["Route gradients only to max positions"]
    end
```

Sources: [src/convnet_layers_pool.js:1-126]()

## Common Layer Interface

All activation and pooling layers share a common interface that makes them compatible with the `Net` class in ConvNetJS.

### Key Methods

| Method | Description |
|--------|-------------|
| `forward(V, is_training)` | Processes input volume `V` and returns the layer's output |
| `backward()` | Computes gradients with respect to the input volume |
| `getParamsAndGrads()` | Returns layer parameters and gradients (empty for activation/pooling) |
| `toJSON()` | Serializes layer configuration to JSON |
| `fromJSON(json)` | Deserializes layer configuration from JSON |

### Layer Dimensions

All layers maintain their spatial dimensions through these properties:
- `out_sx`: Output width
- `out_sy`: Output height  
- `out_depth`: Output depth (channels)

```mermaid
flowchart TD
    subgraph "Layer Lifecycle"
        creation["1. Layer Creation/Configuration"]
        forward["2. Forward Pass (Inference/Training)"]
        backward["3. Backward Pass (Training Only)"]
        params["4. Parameter Updates (via Trainer)"]
        serialization["5. Serialization/Deserialization"]
    end
    
    creation --> forward
    forward --> backward
    backward --> params
    params --> forward
    
    creation --> serialization
    serialization --> creation
```

Sources: [src/convnet_layers_nonlinearities.js:1-290](), [src/convnet_layers_pool.js:1-126]()

## Implementation Notes

### Activation Layers

- All activation functions operate element-wise on the input volume
- None have learnable parameters (return empty array from `getParamsAndGrads()`)
- ReLU is generally the most computationally efficient activation function
- Forward and backward operations preserve the spatial dimensions of the input

### Pooling Layer

- Primarily uses max pooling rather than average pooling
- Tracks the positions of maximum values to properly route gradients during backpropagation
- Reduces spatial dimensions while preserving depth
- Helps provide translation invariance and reduces computation in subsequent layers

Sources: [src/convnet_layers_pool.js:30-92](), [src/convnet_layers_nonlinearities.js:17-56]()

---

# Page: Loss Layers

# Loss Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/deepqlearn.js](build/deepqlearn.js)
- [src/convnet_layers_loss.js](src/convnet_layers_loss.js)

</details>



This document describes the loss layers in the ConvNetJS library, which serve as the final layers of neural networks and are responsible for calculating the loss (error) during training. Loss layers are fundamental in defining the objective function that the neural network optimizes and determining the type of problem being solved (classification or regression).

As noted in the code comments, loss layers are the layers that "can initiate a backward() pass" in the network, making them essential for the training process. For information about other layer types, see [Layer Types](#2.3).

## Overview of Loss Layers in ConvNetJS

Loss layers in ConvNetJS serve three critical functions:

1. Define the objective function that the neural network optimizes during training
2. Initiate the backward propagation of gradients through the network
3. Determine the type of problem the network is solving (classification vs regression)

The library implements three types of loss layers:

| Layer Type | Purpose | Loss Function |
|------------|---------|---------------|
| SoftmaxLayer | Multi-class classification | Cross-entropy loss |
| RegressionLayer | Regression (continuous outputs) | L2 loss (squared error) |
| SVMLayer | Classification with margins | Hinge loss |

```mermaid
graph TD
    subgraph "ConvNetJS Loss Layer System"
        Layer["Abstract Layer"] --> Loss["Loss Layers"]
        Loss --> Softmax["SoftmaxLayer"]
        Loss --> Regression["RegressionLayer"]
        Loss --> SVM["SVMLayer"]
        
        Net["Neural Network"] --> |"ends with"| Loss
        Loss --> |"initiates"| BackProp["Backward Propagation"]
    end
```

Sources: [src/convnet_layers_loss.js:5-9]()

## Loss Layer Position in Architecture

Loss layers must be the final layer in a neural network, as they connect the network's output to the training objective. They receive the output from previous layers, compare it to the expected target values, and calculate the loss that drives the learning process.

```mermaid
graph LR
    subgraph "Neural Network Architecture"
        Input["InputLayer"] --> Hidden["Hidden Layers<br/>(Dot Product, Nonlinearity, etc.)"]
        Hidden --> Output["Final Hidden Layer"]
        Output --> Loss["Loss Layer<br/>(Softmax, Regression, or SVM)"]
        Loss --> |"calculates"| Error["Loss Value"]
        Loss --> |"initiates"| Backprop["Backward Pass"]
        Backprop --> |"updates"| Params["Network Parameters"]
    end
```

Sources: [src/convnet_layers_loss.js:5-9]()

## SoftmaxLayer Implementation

The `SoftmaxLayer` implements softmax activation followed by cross-entropy loss, which is the standard choice for multi-class classification problems.

### Key Operations:

1. **Forward Pass**:
   - Takes a volume of raw scores (logits) as input
   - Computes the softmax function: `p_i = exp(x_i) / sum(exp(x_j))`
   - Normalizes the results to represent a probability distribution (sum to 1)

2. **Backward Pass**:
   - Calculates gradient as the difference between the one-hot encoded target and predicted probabilities
   - Computes the cross-entropy loss: `-log(p_y)` where `p_y` is the predicted probability of the correct class

### Implementation Details:

The softmax computation uses a numerical stability trick by subtracting the maximum value before exponentiation to prevent overflow:

```mermaid
flowchart TD
    subgraph "SoftmaxLayer Forward Pass"
        A["Input Volume<br/>(raw scores)"] --> B["Find maximum score"]
        B --> C["Compute exponents<br/>exp(score - max_score)"]
        C --> D["Sum all exponents"]
        D --> E["Normalize: divide each<br/>exponent by sum"]
        E --> F["Output Volume<br/>(probabilities)"]
    end
```

The backward pass computes gradients and loss for training:

```mermaid
flowchart TD
    subgraph "SoftmaxLayer Backward Pass"
        A["Target class label y"] --> B["Set indicator = 1.0 for target,<br/>0.0 for other classes"]
        P["Predicted probabilities<br/>from forward pass"] --> C["Compute gradient:<br/>-(indicator - probability)"]
        C --> D["Set gradients in input Volume"]
        B --> C
        P --> E["Compute loss:<br/>-log(probability of correct class)"]
    end
```

Sources: [src/convnet_layers_loss.js:14-91]()

## RegressionLayer Implementation

The `RegressionLayer` implements L2 (squared error) regression for predicting continuous values.

### Key Operations:

1. **Forward Pass**:
   - Acts as an identity function, passing the input volume directly as output

2. **Backward Pass**:
   - Computes the difference between predicted and target values
   - Calculates the L2 loss: `0.5 * sum((x_i - y_i)^2)`
   - Sets the gradients as the differences between predictions and targets

### Flexible Target Specification:

The `RegressionLayer` accepts targets in three formats:
1. **Array**: A complete array of target values for all outputs
2. **Number**: A single target value, assuming only one output
3. **Struct**: `{dim: i, val: x}` to specify a target only for dimension `i`

```mermaid
flowchart TD
    subgraph "RegressionLayer Backward Pass"
        Input["Input: predictions x<br/>and targets y"] --> Check["Check target format"]
        Check --> |"Array"| Array["Process all dimensions:<br/>For each i: dx_i = x_i - y_i<br/>loss += 0.5*(x_i - y_i)^2"]
        Check --> |"Number"| Number["Process single output:<br/>dx_0 = x_0 - y<br/>loss = 0.5*(x_0 - y)^2"]
        Check --> |"Struct {dim,val}"| Struct["Process specified dimension:<br/>dx_dim = x_dim - val<br/>loss = 0.5*(x_dim - val)^2"]
        Array --> Output["Return loss<br/>Set gradients in input Volume"]
        Number --> Output
        Struct --> Output
    end
```

Sources: [src/convnet_layers_loss.js:96-164]()

## SVMLayer Implementation

The `SVMLayer` implements a Support Vector Machine-like hinge loss for classification tasks with a margin constraint.

### Key Operations:

1. **Forward Pass**:
   - Acts as an identity function, passing the input volume directly as output

2. **Backward Pass**:
   - Implements a structured margin loss
   - Enforces that the score of the correct class should be higher than scores of incorrect classes by at least a margin (default 1.0)
   - Accumulates loss when this constraint is violated

### Implementation Details:

The SVM loss is calculated as:

```
For each class i ≠ y:
  If score_i > score_y - margin:
    loss += score_i - score_y + margin
    gradient for class i: +1
    gradient for class y: -1
```

```mermaid
flowchart TD
    subgraph "SVMLayer Backward Pass"
        A["Input: raw scores x<br/>and target class y"] --> B["Get score of correct class: yscore = x[y]"]
        B --> C["Set margin = 1.0"]
        C --> D["For each class i ≠ y:<br/>Calculate ydiff = -yscore + x[i] + margin"]
        D --> E["If ydiff > 0 (margin violated):<br/>Add gradient +1 to class i<br/>Add gradient -1 to class y<br/>Add ydiff to loss"]
        E --> F["Return total loss<br/>Set gradients in input Volume"]
    end
```

Sources: [src/convnet_layers_loss.js:166-227]()

## Loss Layers in Training Flow

Loss layers play a pivotal role in the training process of neural networks in ConvNetJS. They form the bridge between forward propagation (prediction) and backward propagation (learning).

```mermaid
flowchart LR
    subgraph "Neural Network Training Flow"
        Data["Input Data"] --> Net["Neural Network<br/>Forward Pass"]
        Net --> Loss["Loss Layer<br/>(Softmax/Regression/SVM)"]
        Loss --> |"1. Calculate Loss"| LossVal["Loss Value"]
        Loss --> |"2. Initialize Gradients"| Backward["Backward Propagation"]
        Backward --> Params["Parameter Updates<br/>via Trainer"]
        Params --> |"Next iteration"| Net
    end
```

Sources: [src/convnet_layers_loss.js:5-9]()

## Common Features of Loss Layers

All three loss layer types share several common implementation features:

1. **Configuration**: They all take similar initialization parameters and compute output dimensions based on input dimensions
2. **No Trainable Parameters**: Unlike other layers like convolutional or fully connected layers, loss layers don't have weights or biases to train
3. **JSON Serialization**: They implement `toJSON` and `fromJSON` methods for saving and loading networks
4. **Interface**: They all follow the standard layer interface with `forward` and `backward` methods

```mermaid
classDiagram
    class Layer {
        +forward(Vol, is_training)
        +backward(target)
        +getParamsAndGrads()
        +toJSON()
        +fromJSON(json)
    }
    class SoftmaxLayer {
        +num_inputs
        +out_depth
        +out_sx
        +out_sy
        +layer_type
        +es
        +forward(Vol, is_training)
        +backward(y)
        +getParamsAndGrads()
    }
    class RegressionLayer {
        +num_inputs
        +out_depth
        +out_sx
        +out_sy
        +layer_type
        +forward(Vol, is_training)
        +backward(y)
        +getParamsAndGrads()
    }
    class SVMLayer {
        +num_inputs
        +out_depth
        +out_sx
        +out_sy
        +layer_type
        +forward(Vol, is_training)
        +backward(y)
        +getParamsAndGrads()
    }
    
    Layer <|-- SoftmaxLayer
    Layer <|-- RegressionLayer
    Layer <|-- SVMLayer
```

Sources: [src/convnet_layers_loss.js:14-227]()

## Usage in Deep Q-Learning

Loss layers, particularly the `RegressionLayer`, are also utilized in the Deep Q-Learning implementation in ConvNetJS. In reinforcement learning, the network is trained to predict Q-values (action values) with a regression objective.

```mermaid
flowchart TD
    subgraph "Deep Q-Learning Loss System"
        Experience["Experience<br/>(state, action, reward, next_state)"] --> QL["Q-Learning Update"]
        QL --> |"Calculate target:<br/>r + γ·max Q(s',a')"| Target["Target Value"]
        Target --> |"Train with"| Regression["Regression Layer<br/>L2 Loss"]
        Regression --> |"Update"| QNetwork["Q-Value Network"]
    end
```

Sources: [build/deepqlearn.js:252-254]()

## Conclusion

Loss layers are a critical component of the ConvNetJS library, defining the objective function that neural networks optimize during training. The library provides three types of loss layers to support different tasks:

1. **SoftmaxLayer** for multi-class classification
2. **RegressionLayer** for regression problems
3. **SVMLayer** for margin-based classification

These layers must be the final layer in a neural network architecture and are responsible for initiating the backward propagation process that enables learning. Understanding these loss layers is essential for effectively using ConvNetJS for different machine learning tasks.

For more information about other layer types in ConvNetJS, refer to [Layer Types](#2.3).

---

# Page: Trainers and Optimization

# Trainers and Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Readme.md](Readme.md)
- [demo/js/trainers.js](demo/js/trainers.js)
- [src/convnet_trainers.js](src/convnet_trainers.js)

</details>



This document provides detailed information about the training and optimization mechanisms in ConvNetJS. It covers the Trainer class implementation, supported optimization algorithms, training process flow, and regularization techniques. For information about the neural network architecture and layer definitions, see [Net: Neural Network Implementation](#2.2).

## Overview

The ConvNetJS library provides a robust training system through its `Trainer` class which handles the optimization of neural network parameters. This class implements various gradient-based optimization methods including SGD, Adam, Adagrad, and others to efficiently train neural networks in a browser environment.

```mermaid
flowchart LR
    subgraph "Training System"
        Vol["Vol: Data Container"] -->|"inputs, parameters, gradients"| Net["Net: Neural Network"]
        Net -->|"forward/backward pass"| Trainer["Trainer: Optimization"]
        Trainer -->|"parameter updates"| Net
    end
    
    subgraph "Optimization Methods"
        Trainer --> SGD["SGD"]
        Trainer --> SGDM["SGD+Momentum"]
        Trainer --> Adam["Adam"]
        Trainer --> Adagrad["Adagrad"]
        Trainer --> Windowgrad["Windowgrad"]
        Trainer --> Adadelta["Adadelta"]
        Trainer --> Nesterov["Nesterov Momentum"]
    end
```

Sources: [src/convnet_trainers.js:1-155](), [Readme.md:1-155]()

## The Trainer Class

The `Trainer` class serves as the central component for optimizing neural networks in ConvNetJS. It manages the training process, handles parameter updates, and supports multiple optimization algorithms.

### Initialization and Configuration

The Trainer is initialized with a neural network instance and a configuration object:

```mermaid
classDiagram
    class Trainer {
        +net: Net
        +learning_rate: Number
        +l1_decay: Number
        +l2_decay: Number
        +batch_size: Number
        +method: String
        +momentum: Number
        +beta1: Number
        +beta2: Number
        +ro: Number
        +eps: Number
        +k: Number
        +gsum: Array
        +xsum: Array
        +regression: Boolean
        +train(x, y): Object
    }
```

Key configuration parameters include:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `learning_rate` | 0.01 | Step size for gradient descent |
| `l1_decay` | 0.0 | L1 regularization strength |
| `l2_decay` | 0.0 | L2 regularization strength |
| `batch_size` | 1 | Number of examples per gradient update |
| `method` | 'sgd' | Optimization algorithm to use |
| `momentum` | 0.9 | Momentum coefficient (for methods that use momentum) |
| `beta1` | 0.9 | First moment decay rate (for Adam) |
| `beta2` | 0.999 | Second moment decay rate (for Adam) |
| `ro` | 0.95 | Decay rate for Adadelta/Windowgrad |
| `eps` | 1e-8 | Small constant for numerical stability |

Sources: [src/convnet_trainers.js:5-31]()

### Training Process

The `train` method is the core function that orchestrates the training process:

```mermaid
flowchart TB
    Start["Start Training"] --> Forward["Forward Pass"]
    Forward -->|"produces predictions"| Backward["Backward Pass"]
    Backward -->|"computes gradients"| BatchCheck["Check Batch Size"]
    BatchCheck -->|"k % batch_size == 0"| GetParams["Get Params and Grads"]
    GetParams --> InitAccumulators["Initialize Accumulators"]
    InitAccumulators --> UpdateLoop["Parameter Update Loop"]
    UpdateLoop -->|"for each parameter"| ApplyMethod["Apply Optimization Method"]
    ApplyMethod --> ZeroGrad["Zero Out Gradients"]
    ZeroGrad --> End["Return Loss Statistics"]
    BatchCheck -->|"k % batch_size != 0"| End
```

When the `train` method is called:

1. The neural network performs a forward pass to produce predictions
2. A backward pass computes the gradients of the loss with respect to parameters
3. When the batch size is reached, parameters are updated using the chosen optimization method
4. Loss statistics are returned, including time measurements and regularization losses

Sources: [src/convnet_trainers.js:33-150]()

## Optimization Methods

ConvNetJS implements several gradient-based optimization algorithms to accommodate different training scenarios. Each method offers specific advantages in terms of convergence speed, stability, or ability to escape local minima.

### Stochastic Gradient Descent (SGD)

The most basic optimization method, SGD updates parameters in the direction of the negative gradient:

```
p[j] += -learning_rate * gradient[j]
```

SGD with momentum adds a velocity term to accelerate updates in consistent directions:

```
velocity = momentum * velocity - learning_rate * gradient
parameters += velocity
```

Sources: [src/convnet_trainers.js:125-136]()

### Adam Optimizer

Adam (Adaptive Moment Estimation) combines ideas from RMSProp and momentum methods, maintaining both first-order (mean) and second-order (variance) moments of the gradients:

```mermaid
flowchart TB
    Grad["Gradient Input"] --> FirstMoment["Update First Moment (Mean)"]
    Grad --> SecondMoment["Update Second Moment (Variance)"]
    FirstMoment --> BiasCorrectionM["Bias Correction First Moment"]
    SecondMoment --> BiasCorrectionV["Bias Correction Second Moment"]
    BiasCorrectionM --> Combine["Combine Moments"]
    BiasCorrectionV --> Combine
    Combine --> Update["Update Parameters"]
```

Adam is particularly effective for problems with noisy gradients or sparse gradients.

Sources: [src/convnet_trainers.js:95-102]()

### Adagrad and Windowgrad

Adagrad adapts the learning rate for each parameter based on its historical gradients:

```
sum_squared_grad += gradient^2
parameters += -learning_rate * gradient / sqrt(sum_squared_grad + epsilon)
```

Windowgrad is a variant of Adagrad that uses a moving window of squared gradients rather than accumulating over the entire training history:

```
sum_squared_grad = ro * sum_squared_grad + (1-ro) * gradient^2
parameters += -learning_rate * gradient / sqrt(sum_squared_grad + epsilon)
```

Sources: [src/convnet_trainers.js:103-114]()

### Adadelta

Adadelta is an extension of Adagrad that seeks to reduce its aggressive, monotonically decreasing learning rate:

```
grad_square = ro * grad_square + (1-ro) * gradient^2
delta = sqrt((delta_square + epsilon)/(grad_square + epsilon)) * gradient
delta_square = ro * delta_square + (1-ro) * delta^2
parameters += delta
```

Sources: [src/convnet_trainers.js:115-119]()

### Nesterov Momentum

Nesterov momentum is a variant of the momentum method that computes the gradient after applying the current velocity:

```
delta = momentum * velocity
velocity = momentum * velocity + learning_rate * gradient
delta = delta - (1 + momentum) * velocity
parameters += delta
```

Sources: [src/convnet_trainers.js:120-124]()

## Regularization

ConvNetJS Trainer supports two forms of regularization to prevent overfitting:

1. **L1 Regularization**: Encourages sparse weights by adding a penalty proportional to the absolute value of weights.
2. **L2 Regularization**: Prevents weights from growing too large by adding a penalty proportional to the square of weights.

Both regularization types can be applied with different strengths to different parameter groups using the `l1_decay_mul` and `l2_decay_mul` modifiers.

```mermaid
flowchart LR
    subgraph "Regularization"
        Loss["Cost Function Loss"] --> TotalLoss["Total Loss"]
        L1["L1 Penalty:\nl1_decay * |w|"] --> TotalLoss
        L2["L2 Penalty:\nl2_decay * w²/2"] --> TotalLoss
    end
    
    TotalLoss -->|"compute gradients"| Gradient["Parameter Gradients"]
    Gradient -->|"apply updates"| Parameters["Network Parameters"]
```

Sources: [src/convnet_trainers.js:80-89]()

## Usage Example

A typical usage pattern for the Trainer class involves:

1. Creating a neural network instance
2. Configuring a trainer with desired optimization settings
3. Repeatedly calling the train method with training examples

Here's a simplified example from the Readme:

```javascript
// Create a neural network
var net = new convnetjs.Net();
net.makeLayers(layer_defs);

// Create a trainer with SGD and specific hyperparameters
var trainer = new convnetjs.SGDTrainer(net, {
  learning_rate: 0.01, 
  l2_decay: 0.001
});

// Train the network on a single example
trainer.train(x, 0);  // train with x as input and 0 as target class
```

Sources: [Readme.md:52-59]()

## Performance Comparison

ConvNetJS includes a trainer comparison demo that visualizes the performance of different optimization methods on the MNIST dataset. The demo tracks:

1. Loss over time
2. Training accuracy
3. Test accuracy

This comparison helps users select the most appropriate optimization method for their specific problem.

```mermaid
flowchart TD
    Setup["Setup Networks"] --> TrainerConfig["Configure Trainers"]
    TrainerConfig --> TrainingLoop["Training Loop"]
    TrainingLoop --> Performance["Measure Performance"]
    Performance --> Visualization["Visualize Results"]
    
    subgraph "Trainer Configurations"
        SGD["SGD"]
        SGDM["SGD+Momentum"]
        Adam["Adam"]
        Adagrad["Adagrad"]
        Windowgrad["Windowgrad"]
        Adadelta["Adadelta"]
        Nesterov["Nesterov"]
    end
```

Sources: [demo/js/trainers.js:1-209]()

## Practical Considerations

When working with the Trainer system, consider the following:

1. **Method Selection**: Different optimization methods work better for different problems:
   - SGD with momentum is often a good default choice
   - Adam often converges faster but may generalize slightly worse
   - Adadelta requires less hyperparameter tuning

2. **Batch Size**: Larger batch sizes provide more stable gradient estimates but update parameters less frequently:
   - Small batch sizes (1-32) offer more frequent updates
   - Larger batch sizes reduce variance in gradients

3. **Learning Rate**: The most important hyperparameter to tune:
   - Too high: training may diverge
   - Too low: training may be too slow or get stuck in local minima

4. **Regularization**: Use L1/L2 decay to prevent overfitting, especially with small datasets

Sources: [src/convnet_trainers.js:1-155](), [demo/js/trainers.js:1-209]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/deepqlearn.js](build/deepqlearn.js)
- [src/convnet_layers_loss.js](src/convnet_layers_loss.js)
- [src/convnet_magicnet.js](src/convnet_magicnet.js)

</details>



## Purpose and Scope

This document covers the higher-level abstractions built on top of the core ConvNetJS components. These advanced features provide automated neural network architecture search and reinforcement learning capabilities. For information about the core components of ConvNetJS (Vol, Net, Layers, Trainers), see [Core Components](#2).

ConvNetJS includes two main advanced features:
1. **MagicNet**: Automated neural network architecture search and ensemble learning
2. **Brain**: Deep Q-Learning implementation for reinforcement learning

Both of these features build upon the foundational elements of ConvNetJS but provide higher-level abstractions to address more complex tasks.

## MagicNet: Automated Architecture Search

MagicNet automates the process of neural network architecture selection and hyperparameter tuning. It employs a search-based approach to find optimal network configurations for a given dataset, removing the need for manual architecture design.

### How MagicNet Works

MagicNet creates multiple candidate neural networks with different architectures and hyperparameters, evaluates them through cross-validation, and builds an ensemble of the best-performing models for prediction.

```mermaid
flowchart TD
    subgraph "MagicNet Workflow"
        input["Input Data & Labels"] --> folds["Create K Cross-Validation Folds"]
        folds --> candidates["Sample Candidate Networks"]
        candidates --> evaluation["Evaluate Candidates on Folds"]
        evaluation --> selection["Select Best Performers"]
        selection --> ensemble["Create Ensemble for Prediction"]
        ensemble --> output["Final Predictions"]
    end
    
    subgraph "Core Components Used"
        net["Net"] --> candidates
        trainer["Trainer"] --> evaluation
        vol["Vol"] --> input
    end
    
    subgraph "Key MagicNet Methods"
        sampleFolds["sampleFolds()"] --> folds
        sampleCandidates["sampleCandidates()"] --> candidates
        step["step()"] --> evaluation
        predict["predict()"] --> output
    end
```

Sources: [src/convnet_magicnet.js:15-321]()

### Key Components of MagicNet

1. **Fold Management**: MagicNet splits data into training and validation sets to enable cross-validation.
2. **Candidate Generation**: Automatically creates neural networks with varying architectures and hyperparameters.
3. **Network Evaluation**: Tests each candidate network on validation data.
4. **Ensemble Learning**: Uses the top-performing networks to make predictions through model averaging.

#### MagicNet Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `train_ratio` | Proportion of data used for training | 0.7 |
| `num_folds` | Number of cross-validation folds | 10 |
| `num_candidates` | Number of candidate networks to evaluate | 50 |
| `num_epochs` | Number of training epochs per fold | 50 |
| `ensemble_size` | Number of top models to use for prediction | 10 |

Sources: [src/convnet_magicnet.js:23-53]()

### Network Sampling Process

MagicNet creates candidate networks by sampling:

1. **Network Architecture**: Randomly selects the number of hidden layers (0-3) and neurons per layer
2. **Activation Functions**: Samples from tanh, maxout, and ReLU
3. **Training Hyperparameters**: Batch size, learning rate, L2 regularization, and optimization method

```mermaid
flowchart LR
    subgraph "Candidate Network Generation"
        arch["Architecture Sampling"] --> layers["Layer Definition"]
        layers --> net["Net Creation"]
        param["Parameter Sampling"] --> trainer["Trainer Definition"]
        trainer --> cand["Candidate"]
    end
    
    subgraph "Parameter Ranges"
        bs["Batch Size: batch_size_min to batch_size_max"]
        lr["Learning Rate: 10^learning_rate_min to 10^learning_rate_max"]
        l2["L2 Decay: 10^l2_decay_min to 10^l2_decay_max"]
        mom["Momentum: momentum_min to momentum_max"]
        neurons["Neurons: neurons_min to neurons_max"]
    end
    
    bs --> param
    lr --> param
    l2 --> param
    mom --> param
    neurons --> arch
```

Sources: [src/convnet_magicnet.js:86-134]()

### Cross-Validation and Ensemble Learning

MagicNet evaluates each candidate network across all folds and records performance. The best-performing networks are kept for ensemble prediction, where their outputs are averaged to produce the final result.

When making predictions, MagicNet:
1. Forward-propagates the input through each network in the ensemble
2. Averages the output predictions
3. Returns the class with the highest average probability (for classification)

Sources: [src/convnet_magicnet.js:235-286]()

## Brain: Deep Q-Learning

The Brain class implements Deep Q-Learning, a reinforcement learning algorithm that combines Q-learning with deep neural networks to handle complex state spaces. This enables agents to learn optimal actions in environments with large state spaces.

### Deep Q-Learning Architecture

```mermaid
flowchart TD
    subgraph "Brain Components"
        state["State Input"] --> netinput["Network Input"]
        netinput --> qvalues["Q-Value Network"]
        qvalues --> actions["Action Selection"]
        reward["Reward Signal"] --> experience["Experience Replay"]
        experience --> learning["Temporal Difference Learning"]
        learning --> qvalues
    end
    
    subgraph "Key Brain Methods"
        forward["forward()"] --> actions
        backward["backward()"] --> learning
        policy["policy()"] --> qvalues
    end
    
    subgraph "Core Components Used"
        net["ConvNetJS.Net"] --> qvalues
        trainer["ConvNetJS.SGDTrainer"] --> learning
        vol["ConvNetJS.Vol"] --> netinput
    end
```

Sources: [build/deepqlearn.js:17-280]()

### Experience and Learning Process

The Brain class works through:

1. **Experience Collection**: As the agent interacts with the environment, it collects experiences in the form of state, action, reward, and next state tuples.
2. **Replay Memory**: These experiences are stored in a finite memory buffer.
3. **Q-Learning Updates**: Periodically, random experiences are sampled from the replay memory to update the Q-network.
4. **Temporal Difference Learning**: The network is trained to predict the expected future rewards of actions.

#### Experience Structure

```mermaid
classDiagram
    class "Experience" {
        +state0: Array
        +action0: Number
        +reward0: Number
        +state1: Array
        +constructor(state0, action0, reward0, state1)
    }
    
    class "Brain" {
        +experience: Array~Experience~
        +value_net: Net
        +tdtrainer: SGDTrainer
        +forward(input_array)
        +backward(reward)
        +policy(state)
    }
    
    Brain --> Experience: stores
```

Sources: [build/deepqlearn.js:10-15](), [build/deepqlearn.js:109]()

### Key Parameters for Deep Q-Learning

| Parameter | Description | Default |
|-----------|-------------|---------|
| `temporal_window` | Number of previous states and actions to consider | 1 |
| `experience_size` | Size of experience replay memory | 30,000 |
| `gamma` | Discount factor for future rewards | 0.8 |
| `learning_steps_total` | Total number of steps to learn | 100,000 |
| `epsilon_min` | Minimum exploration rate | 0.05 |

Sources: [build/deepqlearn.js:25-40]()

### Action Selection and Learning

The Brain class uses an epsilon-greedy policy for action selection:

1. With probability epsilon, select a random action (exploration)
2. Otherwise, select the action with the highest expected reward according to the Q-network (exploitation)

During learning, the network is trained to minimize the temporal difference error:
- The target value is the immediate reward plus the discounted maximum future reward
- Experiences are randomly sampled from the replay memory to break correlations in the observation sequence

```mermaid
sequenceDiagram
    participant "Agent" as A
    participant "Environment" as E
    participant "Brain" as B
    participant "Replay Memory" as R
    participant "Q-Network" as Q
    
    A->>E: Take action a_t
    E->>A: New state s_{t+1}, reward r_t
    A->>B: Input state s_{t+1}, reward r_t
    B->>R: Store experience (s_t, a_t, r_t, s_{t+1})
    loop Every step
        B->>R: Sample random experiences
        R->>B: Batch of experiences
        B->>Q: Update weights using TD learning
    end
    B->>A: Next action a_{t+1}
```

Sources: [build/deepqlearn.js:152-212](), [build/deepqlearn.js:213-260]()

## Integration with Core Components

Both MagicNet and Brain build upon the core components of ConvNetJS, extending their functionality to solve more complex problems.

### Core Component Integration

```mermaid
flowchart TD
    subgraph "Core Components"
        vol["Vol: Data Structure"]
        net["Net: Neural Network"]
        trainer["Trainer: Optimization"]
    end
    
    subgraph "Advanced Features"
        magicnet["MagicNet"]
        brain["Brain"]
    end
    
    vol --> net
    net --> trainer
    
    magicnet --> net
    magicnet --> trainer
    brain --> net
    brain --> trainer
    
    subgraph "Usage Patterns"
        magicuse["MagicNet Usage:
        - Automated architecture search
        - Cross-validation
        - Ensemble prediction"]
        
        brainuse["Brain Usage:
        - Reinforcement learning
        - Experience replay
        - Q-learning"]
    end
    
    magicnet --> magicuse
    brain --> brainuse
```

Sources: [src/convnet_magicnet.js:4-12](), [build/deepqlearn.js:98-106]()

### Comparison of Advanced Features

| Feature | Primary Purpose | Key Mechanism | Output |
|---------|----------------|--------------|--------|
| MagicNet | Automated architecture search | Cross-validation of candidate networks | Ensemble of top networks |
| Brain | Reinforcement learning | Experience replay with TD learning | Q-value function approximation |

Both advanced features are designed to make ConvNetJS more accessible for complex tasks by automating parts of the machine learning workflow that would otherwise require significant expertise.

---

# Page: MagicNet: Automated Architecture Search

# MagicNet: Automated Architecture Search

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/automatic.html](demo/automatic.html)
- [src/convnet_magicnet.js](src/convnet_magicnet.js)

</details>



## Purpose and Scope

This document describes the MagicNet system, a component of ConvNetJS that automates neural network architecture search and hyperparameter optimization. MagicNet simplifies the creation of effective neural networks by automatically testing multiple network configurations and selecting the best performers. This page covers the architecture of the MagicNet system, its workflow, configuration options, and usage patterns.

For information about the core ConvNetJS components upon which MagicNet builds, see [Core Components](#2).

## Overview

MagicNet addresses a fundamental challenge in neural network design: determining the optimal network architecture and hyperparameters for a given problem. Rather than requiring manual specification, MagicNet samples multiple candidate architectures, performs cross-validation, and creates an ensemble of the best performers.

```mermaid
graph TD
    subgraph "MagicNet System"
        data["Input Data & Labels"] --> folds["Cross-Validation Folds"]
        folds --> candidateGen["Candidate Generation"]
        candidateGen --> evaluation["Candidate Evaluation"]
        evaluation --> ensemble["Model Ensemble"]
        ensemble --> prediction["Final Prediction"]
    end
    
    subgraph "ConvNetJS Dependencies"
        vol["Vol"]
        net["Net"]
        trainer["Trainer"]
        layers["Layers"]
    end
    
    candidateGen --> net
    evaluation --> trainer
    net --> layers
    vol --> net
```

Sources: [src/convnet_magicnet.js:15-22](). [src/convnet_magicnet.js:7-8]().

## MagicNet Architecture

The MagicNet class builds upon ConvNetJS's core components to provide an automated approach to network design. It integrates the Vol, Net, and Trainer classes into a higher-level workflow.

```mermaid
classDiagram
    class MagicNet {
        +Array data
        +Array labels
        +Array folds
        +Array candidates
        +Array evaluated_candidates
        +Number ensemble_size
        +sampleFolds()
        +sampleCandidate()
        +sampleCandidates()
        +step()
        +evalValErrors()
        +predict_soft()
        +predict()
        +toJSON()
        +fromJSON()
    }
    
    class Net {
        +makeLayers()
        +forward()
        +getPrediction()
    }
    
    class Trainer {
        +train()
    }
    
    MagicNet --> "multiple" Net: creates
    MagicNet --> "multiple" Trainer: configures
```

Sources: [src/convnet_magicnet.js:23-71](). [src/convnet_magicnet.js:5-12]().

### Key Components

1. **Data Management**: MagicNet takes input data and labels, creating training and validation folds for cross-validation.
2. **Candidate Generation**: It generates multiple neural network architectures with different layer configurations and hyperparameters.
3. **Training Process**: Each candidate is trained on the training folds.
4. **Evaluation**: Candidates are evaluated on validation folds to assess performance.
5. **Ensemble Prediction**: The best-performing models are combined into an ensemble for final predictions.

Sources: [src/convnet_magicnet.js:73-74](). [src/convnet_magicnet.js:235-286]().

## Workflow

MagicNet follows a specific workflow to find the best neural network architecture for a given problem:

```mermaid
flowchart TD
    A["1. Initialize with Data & Labels"] --> B["2. Create Cross-Validation Folds"]
    B --> C["3. Generate Candidate Networks"]
    C --> D["4. Train Candidates on Training Folds"]
    D --> E["5. Evaluate on Validation Folds"]
    E --> F{All Folds\nCompleted?}
    F -->|No| G["Reset Networks"]
    G --> D
    F -->|Yes| H["Record Candidate Performances"]
    H --> I["Generate New Candidates"]
    I --> D
    H --> J["Ensemble Best Models for Prediction"]
```

Sources: [src/convnet_magicnet.js:145-212](). [src/convnet_magicnet.js:235-286]().

### 1. Initialization

MagicNet is initialized with training data and labels, along with configuration options:

```javascript
var magicNet = new convnetjs.MagicNet(train_data, train_labels, options);
```

Key configuration options include:
- `train_ratio`: Proportion of data to use for training (default: 0.7)
- `num_folds`: Number of cross-validation folds (default: 10)
- `num_candidates`: Number of candidates to evaluate in parallel (default: 50)
- `num_epochs`: Number of epochs to train each candidate (default: 50)
- `ensemble_size`: Number of best models to include in the ensemble (default: 10)

Sources: [src/convnet_magicnet.js:23-71](). [demo/automatic.html:36-43]().

### 2. Cross-Validation Fold Creation

MagicNet samples folds for cross-validation, dividing the data into training and testing sets:

```mermaid
graph LR
    subgraph "Data"
        fullData["Full Dataset"]
    end
    
    subgraph "Fold 1"
        train1["Training Set (70%)"]
        test1["Validation Set (30%)"]
    end
    
    subgraph "Fold 2"
        train2["Training Set (70%)"]
        test2["Validation Set (30%)"]
    end
    
    subgraph "Fold N"
        trainN["Training Set (70%)"]
        testN["Validation Set (30%)"]
    end
    
    fullData --> train1
    fullData --> test1
    fullData --> train2
    fullData --> test2
    fullData --> trainN
    fullData --> testN
```

Sources: [src/convnet_magicnet.js:76-84]().

### 3. Candidate Network Generation

MagicNet samples multiple candidate networks with varying:
- Number of hidden layers (0-3, with preference for 1-2)
- Number of neurons per layer (configurable range)
- Activation functions (tanh, maxout, relu)
- Regularization (dropout with random probability)
- Training methods (SGD, Adagrad, Adadelta)
- Learning rates, batch sizes, and regularization strength

```mermaid
graph TD
    sampling["Candidate Network Sampling"] --> layers["1. Sample Number of Hidden Layers"]
    layers --> neurons["2. Sample Neurons per Layer"]
    neurons --> activation["3. Sample Activation Functions"]
    activation --> dropout["4. Sample Dropout (50% chance)"]
    activation --> output["5. Add Softmax Output Layer"]
    output --> train["6. Sample Training Parameters"]
    train --> bs["Batch Size"]
    train --> l2["L2 Weight Decay"]
    train --> lr["Learning Rate"]
    train --> mom["Momentum"]
    train --> method["Training Method"]
    method --> a["Adadelta (33%)"]
    method --> b["Adagrad (33%)"]
    method --> c["SGD (34%)"]
```

Sources: [src/convnet_magicnet.js:87-134](). [src/convnet_magicnet.js:136-143]().

### 4. Training and Evaluation Process

Each candidate is trained and evaluated across all folds:

1. For each fold:
   - Train all candidates on the training split
   - Evaluate candidates on the validation split
   - Record validation accuracy
   - Reset networks for the next fold

2. After all folds are complete:
   - Calculate average performance across folds
   - Store evaluated candidates
   - Generate new candidates for evaluation

Sources: [src/convnet_magicnet.js:145-212](). [src/convnet_magicnet.js:214-233]().

### 5. Prediction with Ensemble

MagicNet combines predictions from the best networks into an ensemble:

```mermaid
graph LR
    subgraph "Input"
        testData["Test Data"]
    end
    
    subgraph "Ensemble Prediction"
        testData --> net1["Best Network 1"]
        testData --> net2["Best Network 2"]
        testData --> netN["Best Network N"]
        
        net1 --> p1["Prediction 1"]
        net2 --> p2["Prediction 2"]
        netN --> pN["Prediction N"]
        
        p1 --> avg["Average Predictions"]
        p2 --> avg
        pN --> avg
        
        avg --> final["Final Prediction"]
    end
```

Sources: [src/convnet_magicnet.js:235-286]().

## API and Usage

### Basic Usage

```javascript
// Initialize with data and labels
var magicNet = new convnetjs.MagicNet(train_data, train_labels, options);

// Set callbacks for events
magicNet.onFinishBatch(finishedBatchCallback);
magicNet.onFinishFold(finishedFoldCallback);

// Training loop
setInterval(function() { magicNet.step(); }, 0);

// After training, make predictions
var prediction = magicNet.predict(test_data);
```

Sources: [demo/automatic.html:35-54](). [src/convnet_magicnet.js:312-316]().

### Key Methods

| Method | Description |
|--------|-------------|
| `step()` | Trains candidates on one training example |
| `predict(data)` | Returns the predicted class label for input data |
| `predict_soft(data)` | Returns raw prediction scores for all classes |
| `toJSON()` | Serializes the ensemble to JSON |
| `fromJSON(json)` | Loads a previously saved ensemble |

Sources: [src/convnet_magicnet.js:145-212](). [src/convnet_magicnet.js:235-286](). [src/convnet_magicnet.js:289-310]().

### Event Callbacks

MagicNet provides two callback functions:

1. `onFinishFold(callback)`: Called when a fold is completed during evaluation
2. `onFinishBatch(callback)`: Called when a batch of candidates has been fully evaluated

These callbacks are useful for monitoring progress and updating UI elements.

Sources: [src/convnet_magicnet.js:312-316](). [demo/automatic.html:44]().

## Serialization and Persistence

MagicNet models can be serialized to JSON and restored:

```javascript
// Save trained model
var json = magicNet.toJSON();
localStorage.setItem('magicnet_model', JSON.stringify(json));

// Load model later
var magicNet = new convnetjs.MagicNet();
var json = JSON.parse(localStorage.getItem('magicnet_model'));
magicNet.fromJSON(json);

// Ready to use!
var prediction = magicNet.predict(data);
```

Sources: [src/convnet_magicnet.js:289-310](). [demo/automatic.html:173-177]().

## Implementation Details

### Candidate Evaluation

Each candidate network's performance is evaluated across all folds and stored in its `acc` array. The average accuracy (`accv`) is used to rank candidates.

```javascript
// For each fold:
var val_acc = this.evalValErrors();
for(var k=0; k<this.candidates.length; k++) {
  var c = this.candidates[k];
  c.acc.push(val_acc[k]);
  c.accv += val_acc[k];
}
```

After all folds are evaluated, candidates are sorted by their average accuracy:

```javascript
this.evaluated_candidates.sort(function(a, b) { 
  return (a.accv / a.acc.length) > (b.accv / b.acc.length) ? -1 : 1;
});
```

Sources: [src/convnet_magicnet.js:162-169](). [src/convnet_magicnet.js:183-188]().

### Ensemble Prediction

MagicNet's prediction functions use an ensemble of the top-performing networks:

```mermaid
flowchart TD
    input["Input Data"] --> ensemble["Ensemble of Top Networks"]
    ensemble --> net1["Network 1"]
    ensemble --> net2["Network 2"]
    ensemble --> netN["Network N"]
    
    net1 --> out1["Output 1"]
    net2 --> out2["Output 2"]
    netN --> outN["Output N"]
    
    out1 --> avg["Average Outputs"]
    out2 --> avg
    outN --> avg
    
    avg --> softmax["predict_soft(): Return Average Scores"]
    avg --> argmax["predict(): Return argmax (Class Label)"]
```

Sources: [src/convnet_magicnet.js:235-286]().

## Demo Application

ConvNetJS includes a demo application for MagicNet in `demo/automatic.html`. This demo allows users to:

1. Import CSV data
2. Configure MagicNet parameters
3. Train multiple candidate networks
4. Visualize validation accuracy
5. Evaluate on test data
6. Export the trained model

Sources: [demo/automatic.html:1-183]().

## Conclusion

MagicNet provides an automated solution for neural network architecture search and hyperparameter optimization in ConvNetJS. By sampling and evaluating multiple candidates, it eliminates much of the manual work required to design effective neural networks. The model averaging approach also increases robustness and typically improves performance compared to a single network.

For more advanced neural network applications, see [Brain: Deep Q-Learning](#3.2).

---

# Page: Brain: Deep Q-Learning

# Brain: Deep Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/deepqlearn.js](build/deepqlearn.js)
- [demo/rldemo.html](demo/rldemo.html)
- [src/convnet_layers_loss.js](src/convnet_layers_loss.js)

</details>



## Purpose and Scope

This page documents the Deep Q-Learning reinforcement learning system in ConvNetJS. The Brain class provides implementation of the Deep Q-Learning algorithm, allowing neural networks to learn optimal behavior through trial and error interactions with an environment. This system enables reinforcement learning applications such as game playing agents that learn to maximize rewards over time.

For information about the core neural network system, see [Net: Neural Network Implementation](#2.2).
For automated neural network architecture search, see [MagicNet: Automated Architecture Search](#3.1).

## System Overview

Deep Q-Learning in ConvNetJS is implemented through the `Brain` class, which manages the entire reinforcement learning process. It uses a neural network to approximate the Q-function (action-value function) that predicts the expected future reward for taking actions in different states.

```mermaid
graph TD
    subgraph "Deep Q-Learning System"
        Brain["Brain Class"]
        Experience["Experience Class"]
        ReplayMemory["Experience Replay Memory"]
        ValueNet["Value Network"]
        Policy["Policy (Action Selection)"]
        TDTrainer["Temporal Difference Trainer"]
    end

    subgraph "ConvNetJS Core"
        Net["convnetjs.Net"]
        Vol["convnetjs.Vol"]
        SGDTrainer["convnetjs.SGDTrainer"]
    end

    Brain -->|"contains"| Experience
    Brain -->|"maintains"| ReplayMemory
    Brain -->|"contains"| ValueNet
    Brain -->|"implements"| Policy
    Brain -->|"uses"| TDTrainer
    
    ValueNet -->|"is a"| Net
    TDTrainer -->|"is a"| SGDTrainer
    ValueNet -->|"processes"| Vol
    
    Experience -->|"stores state0, action0,\nreward0, state1"| ReplayMemory
    ReplayMemory -->|"provides samples for"| TDTrainer
    ValueNet -->|"informs"| Policy
    Policy -->|"selects actions based on"| ValueNet
```

Sources: [build/deepqlearn.js:1-292]()

## Key Components

### Experience Class

The `Experience` class represents a single transition in the reinforcement learning process:
- `state0`: The initial state
- `action0`: The action taken
- `reward0`: The reward received
- `state1`: The resulting state

These experiences are stored in memory and used for training through experience replay.

```mermaid
classDiagram
    class Experience {
        +state0: array
        +action0: number
        +reward0: number
        +state1: array
    }
```

Sources: [build/deepqlearn.js:10-15]()

### Brain Class

The `Brain` class is the central component that:
1. Processes states and selects actions
2. Collects experiences 
3. Manages the learning process

The brain maintains a neural network (value_net) that learns to predict the value of taking each possible action in a given state.

```mermaid
classDiagram
    class Brain {
        +temporal_window: number
        +experience_size: number
        +gamma: number
        +epsilon: number
        +value_net: Net
        +experience: Experience[]
        +forward(input_array): number
        +backward(reward): void
        +policy(state): Object
        +random_action(): number
    }
```

Sources: [build/deepqlearn.js:20-280]()

## Deep Q-Learning Algorithm Flow

The Deep Q-Learning process involves two main phases: action selection (forward pass) and learning (backward pass).

```mermaid
flowchart TD
    Start["Agent in state St"]
    Action["Select action At"]
    Environment["Environment transitions\nto state St+1"]
    Reward["Agent receives reward Rt+1"]
    Store["Store experience\n(St, At, Rt+1, St+1)"]
    Sample["Sample mini-batch of\nexperiences from memory"]
    Train["Train Q-network to minimize\n(Rt+1 + γ·maxQ(St+1,a) - Q(St,At))²"]
    NextStep["Move to next state"]
    
    Start --> Action
    Action -->|"execute action"| Environment
    Environment --> Reward
    Reward --> Store
    Store --> Sample
    Sample --> Train
    Train --> NextStep
    NextStep -->|"loop"| Start
    
    subgraph "Forward Pass (brain.forward)"
        Start
        Action
    end
    
    subgraph "Backward Pass (brain.backward)"
        Reward
        Store
        Sample
        Train
    end
```

Sources: [build/deepqlearn.js:152-260]()

## Key Parameters and Configuration

The `Brain` class accepts various parameters that control the learning process:

| Parameter | Description | Default | Impact |
|-----------|-------------|---------|--------|
| `temporal_window` | Number of past states and actions to consider | 1 | Higher values provide more context but increase input dimensionality |
| `experience_size` | Size of experience replay memory | 30000 | Larger sizes allow for more diverse training samples |
| `start_learn_threshold` | Experiences required before learning begins | 1000 | Higher values ensure stable initial learning |
| `gamma` | Discount factor for future rewards | 0.8 | Higher values prioritize long-term rewards |
| `learning_steps_total` | Total number of learning steps | 100000 | Controls the learning timeline |
| `epsilon_min` | Minimum exploration rate | 0.05 | Higher values maintain more exploration |
| `epsilon_test_time` | Exploration rate during testing | 0.01 | Controls randomness during evaluation |

Sources: [build/deepqlearn.js:25-40](), [demo/rldemo.html:56-87]()

## Neural Network Structure

The Brain's value network can be configured with custom layer definitions or use default settings. The network takes states and action history as input and outputs predicted values for each possible action.

```mermaid
graph LR
    subgraph "Neural Network Architecture"
        direction TB
        Input["Input Layer\n(state + action history)"]
        Hidden1["Hidden Layer(s)\n(configurable)"]
        Output["Regression Layer\n(Q-values for each action)"]
        
        Input --> Hidden1
        Hidden1 --> Output
    end
    
    State["Current State"] -->|"concatenated with\nrecent state-action history"| Input
    Output -->|"max value determines"| Action["Selected Action"]
```

Sources: [build/deepqlearn.js:71-106](), [demo/rldemo.html:65-69]()

## Core Methods

### Forward Pass: Action Selection

The `forward` method processes a state and returns an action:

1. Maintains a window of recent states and actions
2. Creates a network input by concatenating current state with historical states and actions
3. Selects an action using epsilon-greedy policy:
   - With probability epsilon: choose a random action (exploration)
   - With probability 1-epsilon: choose the action with highest predicted value (exploitation)

```mermaid
flowchart TD
    Input["Input state array"]
    ForwardPass["brain.forward() called"]
    TempWindow["Check if enough past\nstates/actions in temporal window"]
    
    GetInput["Create network input\nfrom current and past states"]
    EpsilonCheck["Random number < epsilon?"]
    RandomAction["Select random action\n(exploration)"]
    QueryNet["Query neural network\nfor action values"]
    BestAction["Select highest-value action\n(exploitation)"]
    UpdateMemory["Update state, action,\nand network input windows"]
    ReturnAction["Return selected action"]
    
    Input --> ForwardPass
    ForwardPass --> TempWindow
    
    TempWindow -->|"Yes"| GetInput
    TempWindow -->|"No"| RandomAction
    
    GetInput --> EpsilonCheck
    EpsilonCheck -->|"Yes"| RandomAction
    EpsilonCheck -->|"No"| QueryNet
    QueryNet --> BestAction
    
    RandomAction --> UpdateMemory
    BestAction --> UpdateMemory
    UpdateMemory --> ReturnAction
```

Sources: [build/deepqlearn.js:171-212]()

### Backward Pass: Learning

The `backward` method processes a reward and updates the Q-network:

1. Stores the experience (state, action, reward, next state) in memory
2. Samples random experiences from memory
3. Computes target Q-values using the reward and future state values
4. Updates the network weights using the Temporal Difference learning rule

```mermaid
flowchart TD
    Reward["Reward input"]
    BackwardPass["brain.backward() called"]
    CheckLearning["Is learning enabled?"]
    UpdateAge["Increment age counter"]
    
    StoreExp["Store new experience\n(state, action, reward, next_state)"]
    CheckThreshold["Experience size >\nstart_learn_threshold?"]
    SampleExperiences["Sample mini-batch of\nexperiences from memory"]
    
    ComputeTarget["For each experience, compute target:\nQ_target = reward + gamma * max(Q(next_state))"]
    TrainNetwork["Train network to predict Q_target\nfor the action taken"]
    
    Reward --> BackwardPass
    BackwardPass --> CheckLearning
    CheckLearning -->|"No"| Exit["Exit"]
    CheckLearning -->|"Yes"| UpdateAge
    UpdateAge --> StoreExp
    StoreExp --> CheckThreshold
    CheckThreshold -->|"No"| Exit
    CheckThreshold -->|"Yes"| SampleExperiences
    SampleExperiences --> ComputeTarget
    ComputeTarget --> TrainNetwork
```

Sources: [build/deepqlearn.js:213-260]()

## Experience Replay Mechanism

Experience replay is a critical component of Deep Q-Learning that helps stabilize learning:

```mermaid
flowchart LR
    Agent["Agent"]
    Environment["Environment"]
    Memory["Experience Replay Memory"]
    Network["Q-Network"]
    
    Agent -->|"Take action a"| Environment
    Environment -->|"Provide state s'\nand reward r"| Agent
    Agent -->|"Store (s,a,r,s')"| Memory
    Memory -->|"Sample random\nexperiences"| Network
    Network -->|"Update Q-values"| Agent
```

When the buffer reaches capacity, new experiences replace old ones randomly:

```javascript
if(this.experience.length < this.experience_size) {
  this.experience.push(e);
} else {
  // replace. finite memory!
  var ri = convnetjs.randi(0, this.experience_size);
  this.experience[ri] = e;
}
```

Sources: [build/deepqlearn.js:225-240]()

## Usage Example

The basic workflow for using the Brain class:

```javascript
// 1. Initialize the Brain with state and action dimensions
var brain = new deepqlearn.Brain(num_inputs, num_actions, options);

// Main learning loop
while (learning) {
  // 2. Get current state from environment
  var state = getStateFromEnvironment();
  
  // 3. Forward pass - select an action
  var action = brain.forward(state);
  
  // 4. Execute action in environment
  var reward = executeActionInEnvironment(action);
  
  // 5. Backward pass - learn from experience
  brain.backward(reward);
}
```

For a complete example, see the [rldemo.html demo](demo/rldemo.html).

Sources: [demo/rldemo.html:91-111]()

## Network Architecture Configuration

The Q-network architecture can be customized using layer definitions:

```javascript
// Example from rldemo.html
var layer_defs = [];
layer_defs.push({type:'input', out_sx:1, out_sy:1, out_depth:network_size});
layer_defs.push({type:'fc', num_neurons: 50, activation:'relu'});
layer_defs.push({type:'fc', num_neurons: 50, activation:'relu'});
layer_defs.push({type:'regression', num_neurons:num_actions});

var opt = {};
opt.layer_defs = layer_defs;
```

The final layer must be a regression layer with `num_neurons` equal to the number of possible actions, as it outputs the predicted Q-value for each action.

Sources: [demo/rldemo.html:65-69](), [build/deepqlearn.js:71-97]()

## Temporal Difference Learning

The system uses a Temporal Difference (TD) learning rule to update the Q-network:

```mermaid
flowchart LR
    QCurrent["Q(s,a)\nCurrent prediction"]
    QTarget["r + γ·maxQ(s',a')\nTarget"]
    Loss["TD Error\n(Target - Current)"]
    Update["Update network weights\nto minimize error"]
    
    QCurrent --> Loss
    QTarget --> Loss
    Loss --> Update
    Update -->|"improves"| QCurrent
```

The code that implements this core learning rule is:

```javascript
var maxact = this.policy(e.state1);
var r = e.reward0 + this.gamma * maxact.value;
var ystruct = {dim: e.action0, val: r};
var loss = this.tdtrainer.train(x, ystruct);
```

Sources: [build/deepqlearn.js:251-254]()

## Integration with ConvNetJS Core

The Deep Q-Learning system relies on core ConvNetJS components:

1. `convnetjs.Net`: Creates and manages the neural network structure
2. `convnetjs.Vol`: Handles data containers for network inputs and outputs
3. `convnetjs.SGDTrainer`: Performs the network weight updates

The Brain class adapts these components specifically for reinforcement learning tasks by implementing the Q-learning algorithm on top of them.

Sources: [build/deepqlearn.js:98-106]()

## Visualization and Monitoring

The Brain class provides a `visSelf` method that displays real-time information about:
- Experience replay buffer size
- Current exploration rate (epsilon)
- Agent age
- Average Q-learning loss
- Average reward

This is useful for monitoring and debugging the learning process.

Sources: [build/deepqlearn.js:261-279]()

---

# Page: Demos and Examples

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

# Page: Image Classification

# Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/cifar10.html](demo/cifar10.html)
- [demo/mnist.html](demo/mnist.html)

</details>



## Purpose and Scope

This page documents ConvNetJS's image classification capabilities, focusing on the MNIST digit and CIFAR-10 object classification demos. These demos showcase how to build, train, and evaluate convolutional neural networks (CNNs) for image recognition tasks directly in the browser using JavaScript. For information about other demos like regression or reinforcement learning, see [Demos and Examples](#4).

Sources: [demo/mnist.html:58-69](), [demo/cifar10.html:58-69]()

## Overview of Image Classification Demos

ConvNetJS provides two primary image classification demos:

1. **MNIST Digit Classification**: A simpler task focused on recognizing handwritten digits (0-9)
2. **CIFAR-10 Object Classification**: A more complex task recognizing 10 different object categories

Both demos share a common architecture but differ in network complexity, dataset characteristics, and training parameters to accommodate the varying difficulty levels.

```mermaid
flowchart TD
    subgraph "ConvNetJS Image Classification System"
        Input["Input Images"] --> DataPrep["Data Preparation"]
        DataPrep --> Training["Network Training"]
        Training --> Evaluation["Model Evaluation"]
        Training --> SaveLoad["Model Save/Load"]
        
        subgraph "User Interaction"
            UIControls["Training Controls"] --> Training
            CustomTest["Custom Image Testing"] --> Evaluation
            NetVis["Network Visualization"] --> Training
        end
    end
```

Sources: [demo/mnist.html:11-14](), [demo/cifar10.html:11-14]()

## Network Architecture

Both demos define convolutional neural networks but with configurations tailored to their specific datasets.

### MNIST Network Architecture

The MNIST demo implements a relatively simple CNN with the following layers:

```mermaid
flowchart LR
    Input["Input Layer
    24x24x1"] --> Conv1["Convolutional Layer
    5x5 filter, 8 filters
    ReLU activation"]
    Conv1 --> Pool1["Pooling Layer
    2x2, stride 2"]
    Pool1 --> Conv2["Convolutional Layer
    5x5 filter, 16 filters
    ReLU activation"]
    Conv2 --> Pool2["Pooling Layer
    3x3, stride 3"]
    Pool2 --> Softmax["Softmax Layer
    10 classes"]
```

The network definition in code:

Sources: [demo/mnist.html:35-48]()

### CIFAR-10 Network Architecture

The CIFAR-10 demo uses a deeper network to handle the greater complexity:

```mermaid
flowchart LR
    Input["Input Layer
    32x32x3"] --> Conv1["Convolutional Layer
    5x5 filter, 16 filters
    ReLU activation"]
    Conv1 --> Pool1["Pooling Layer
    2x2, stride 2"]
    Pool1 --> Conv2["Convolutional Layer
    5x5 filter, 20 filters
    ReLU activation"]
    Conv2 --> Pool2["Pooling Layer
    2x2, stride 2"]
    Pool2 --> Conv3["Convolutional Layer
    5x5 filter, 20 filters
    ReLU activation"]
    Conv3 --> Pool3["Pooling Layer
    2x2, stride 2"]
    Pool3 --> Softmax["Softmax Layer
    10 classes"]
```

The network definition in code:

Sources: [demo/cifar10.html:35-49]()

## Dataset Configuration and Handling

ConvNetJS handles the MNIST and CIFAR-10 datasets differently based on their characteristics.

### Dataset Characteristics

| Feature | MNIST | CIFAR-10 |
|---------|-------|----------|
| Image Dimensions | 28×28 pixels | 32×32 pixels |
| Channels | 1 (grayscale) | 3 (RGB) |
| Classes | 10 (digits 0-9) | 10 (object categories) |
| Samples per Batch | 3,000 | 1,000 |
| Total Batches | 21 (20 train, 1 test) | 51 (50 train, 1 test) |
| Data Augmentation | Crop to 24×24 | Random flip + position shifts |

Sources: [demo/mnist.html:24-33](), [demo/cifar10.html:24-33]()

### Data Augmentation Techniques

The demos employ different data augmentation strategies to improve generalization:

```mermaid
flowchart LR
    subgraph "MNIST Augmentation"
        Original["Original Image
        28x28"] --> RandomCrop["Random Crop
        24x24"]
        TestTime["Test Time"] --> MultipleCrops["4 Random Crops + Averaging"]
    end
    
    subgraph "CIFAR-10 Augmentation"
        OriginalC["Original Image
        32x32"] --> Flipping["Random Horizontal Flip"]
        Flipping --> Shifting["Random Position Shift
        (±2px horizontal/vertical)"]
    end
```

Sources: [demo/mnist.html:64-65](), [demo/cifar10.html:65]()

## Training Process

Both demos use the SGDTrainer with adaptive learning rates, but with different hyperparameters.

### Training Configuration

| Parameter | MNIST | CIFAR-10 |
|-----------|-------|----------|
| Optimization Method | Adadelta | Adadelta |
| Batch Size | 20 | 4 |
| L2 Decay | 0.001 | 0.0001 |
| Random Flip | No | Yes |
| Random Position | No | Yes |

Sources: [demo/mnist.html:47](), [demo/cifar10.html:49]()

### Training Workflow

```mermaid
flowchart TD
    Start["Start Training"] --> Initialize["Initialize Network"]
    Initialize --> LoadBatch["Load Batch of Images"]
    LoadBatch --> Augment["Apply Data Augmentation"]
    Augment --> Forward["Forward Pass"]
    Forward --> Loss["Calculate Loss"]
    Loss --> Backward["Backward Pass"]
    Backward --> UpdateWeights["Update Weights"]
    UpdateWeights --> NextBatch{"More Batches?"}
    NextBatch -->|Yes| LoadBatch
    NextBatch -->|No| Evaluate["Evaluate on Test Set"]
    
    UserControls["User Controls:
    - Learning Rate
    - Momentum
    - Batch Size
    - Weight Decay"] --> UpdateWeights
```

Sources: [demo/mnist.html:71-106](), [demo/cifar10.html:71-107]()

## User Interface and Controls

Both demos provide an extensive set of controls for experimenting with different training configurations and visualizing results.

### Training Controls

The interface allows users to:
- Pause/resume training
- Adjust learning rate, momentum, batch size, and weight decay
- Save and load network snapshots as JSON
- Clear the loss graph
- Change the network architecture

CIFAR-10 additionally offers a pre-trained network option to quickly load a model that achieves approximately 80% accuracy.

Sources: [demo/mnist.html:71-95](), [demo/cifar10.html:71-98]()

### Network Visualization

The demos include a network visualization component that shows the architecture and layer activations:

```mermaid
flowchart TD
    VisNet["Network Visualization"] --> LayerVis["Layer-by-Layer Visualization"]
    LayerVis --> InputVis["Input Layer Visualization"]
    LayerVis --> ConvVis["Convolutional Filters Visualization"]
    LayerVis --> PoolVis["Pooling Layer Visualization"]
    LayerVis --> OutputVis["Output Layer Class Probabilities"]
```

Sources: [demo/mnist.html:130-132](), [demo/cifar10.html:130-132]()

### Testing Capabilities

Users can evaluate model performance in several ways:

1. **Test Set Evaluation**: Displays accuracy and example predictions from the test set
2. **Custom Image Testing**: Allows uploading and testing user-provided images
3. **Real-time Loss Graph**: Shows training progress over time

```mermaid
flowchart LR
    subgraph "Testing Options"
        TestSet["Test Set Evaluation"] --> Accuracy["Accuracy Metrics"]
        TestSet --> Examples["Example Classifications"]
        
        CustomImg["Custom Image Upload"] --> Preprocess["Image Preprocessing"] 
        Preprocess --> Prediction["Model Prediction"]
        Prediction --> ClassProb["Class Probabilities"]
    end
```

Sources: [demo/mnist.html:107-119](), [demo/cifar10.html:109-118](), [demo/mnist.html:132-135](), [demo/cifar10.html:134-138]()

## Performance and Implementation Details

### Expected Performance

- **MNIST**: The demo can reach approximately 99% accuracy within a few minutes of training
- **CIFAR-10**: The state-of-the-art accuracy is around 90%, with human performance at 94%. The demo can achieve around 80% with sufficient training

### Implementation Notes

- Forward and backward passes on MNIST run at approximately 5ms on a decent machine
- Both demos use Adadelta, which automatically adapts learning rates, reducing the need for manual tuning
- The demos load pre-processed dataset batches as images in the DOM for browser compatibility

Sources: [demo/mnist.html:58-69](), [demo/cifar10.html:58-69]()

## Usage and Code Customization

Users can modify the network architecture by editing the code in the text area and clicking "change network". This allows for experimenting with different layer configurations, filter sizes, and other hyperparameters.

The demos also include functionality to:
- Export trained networks as JSON for later use
- Import previously saved networks
- Test the model on custom images

Sources: [demo/mnist.html:120-127](), [demo/cifar10.html:123-127]()

## Relation to Core Components

The image classification demos leverage several key components from the ConvNetJS library:

1. **Vol**: For representing input images, activation maps, and weights
2. **Net**: For defining and creating the neural network architecture
3. **Layers**: Various layer types including convolutional, pooling, and softmax
4. **SGDTrainer**: For implementing the optimization process

For more information about these core components, see [Core Components](#2).

Sources: [demo/mnist.html:11-14](), [demo/cifar10.html:11-14]()

---

# Page: Trainer Comparison

# Trainer Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/js/trainers.js](demo/js/trainers.js)
- [demo/trainers.html](demo/trainers.html)
- [src/convnet_trainers.js](src/convnet_trainers.js)

</details>



## Purpose and Scope

This page documents the trainer comparison functionality in ConvNetJS, which allows users to evaluate and visualize the performance of different optimization algorithms (trainers) on neural network tasks. The trainer comparison demonstrates how different optimization methods converge and perform relative to each other when training the same neural network architecture.

For information about the general trainer implementation, see [Trainers and Optimization](#2.4).

Sources: [demo/trainers.html:1-48](), [demo/js/trainers.js:1-26]()

## Available Training Algorithms

ConvNetJS implements several optimization algorithms through the `Trainer` class, allowing users to experiment with different approaches to neural network training.

```mermaid
graph TD
    T["Trainer"] --> SGD["SGD (Vanilla)"]
    T --> SGDM["SGD + Momentum"]
    T --> Adam["Adam"]
    T --> Adagrad["Adagrad"]
    T --> Windowgrad["Windowgrad"]
    T --> Adadelta["Adadelta"]
    T --> Nesterov["Nesterov Momentum"]
    
    subgraph "Method Selection"
        SGD --> |"method: 'sgd', momentum: 0.0"| NOACC["No Acceleration"]
        SGDM --> |"method: 'sgd', momentum: 0.9"| ACC["With Acceleration"]
        Adam --> |"method: 'adam'"| ADAP1["Adaptive with Momentum"]
        Adagrad --> |"method: 'adagrad'"| ADAP2["Simple Adaptive"]
        Windowgrad --> |"method: 'windowgrad'"| ADAP3["Windowed Adaptive"]
        Adadelta --> |"method: 'adadelta'"| ADAP4["Advanced Adaptive"]
        Nesterov --> |"method: 'nesterov'"| NACC["Nesterov Acceleration"]
    end
```

**Diagram: Training algorithms implemented in ConvNetJS**

Sources: [src/convnet_trainers.js:5-154]()

Each algorithm offers different characteristics:

| Trainer | Primary Parameters | Characteristics | Best For |
|---------|-------------------|----------------|----------|
| SGD | `learning_rate` | Simple, no adaptation | Well-understood problems |
| SGD+Momentum | `learning_rate`, `momentum` | Faster convergence than vanilla SGD | Most problems, often best performer when tuned |
| Adam | `learning_rate`, `beta1`, `beta2`, `eps` | Adaptive step sizes with momentum | Non-stationary objectives, noisy gradients |
| Adagrad | `learning_rate`, `eps` | Parameter-specific learning rates | Sparse data/gradients |
| Windowgrad | `learning_rate`, `ro`, `eps` | Windowed accumulation of gradients | Balance of adaptation and stability |
| Adadelta | `ro`, `eps` | No learning rate needed, fully adaptive | Unknown optimal learning rate |
| Nesterov | `learning_rate`, `momentum` | Improved momentum method | Smoother optimization landscapes |

Sources: [src/convnet_trainers.js:9-20](), [src/convnet_trainers.js:94-136]()

## The Trainer Comparison Demo

The Trainer Comparison demo provides an interactive way to compare different optimization algorithms on the MNIST handwritten digit classification task.

```mermaid
flowchart TD
    subgraph "Trainer Comparison Demo"
        LayerDef["Layer Definition"] --> NetCreation["Create Multiple Networks"]
        NetCreation --> |"Same architecture"| Trainers["Initialize Different Trainers"]
        Trainers --> Training["Train Networks in Parallel"]
        Training --> |"Every 100 steps"| Visualization["Update Visualizations"]
    end
    
    subgraph "Visualization Components"
        Visualization --> LossGraph["Loss Graph"]
        Visualization --> TrainAccGraph["Training Accuracy Graph"]
        Visualization --> TestAccGraph["Test Accuracy Graph"]
    end
    
    Dataset["MNIST Dataset"] --> |"sample_training_instance()"| Training
    Dataset --> |"sample_test_instance()"| Training
```

**Diagram: Trainer Comparison Demo Architecture**

Sources: [demo/trainers.html:20-40](), [demo/js/trainers.js:107-143]()

### Demo Setup

The trainer comparison demo is implemented with the following components:

1. **Network Definition**: A simple fully-connected neural network with ReLU activations is defined by default:
   ```
   layer_defs.push({type:'input', out_sx:24, out_sy:24, out_depth:1});
   layer_defs.push({type:'fc', num_neurons:20, activation:'relu'});
   layer_defs.push({type:'fc', num_neurons:20, activation:'relu'});
   layer_defs.push({type:'softmax', num_classes:10});
   ```

2. **Trainer Configuration**: Multiple trainers are initialized with the same parameters (learning rate, batch size, L2 regularization) but different optimization methods.

3. **Visualization**: Three graphs track:
   - Loss vs. number of examples seen
   - Testing accuracy vs. number of examples seen
   - Training accuracy vs. number of examples seen

Sources: [demo/js/trainers.js:1-26](), [demo/trainers.html:33-40]()

### How to Use the Demo

1. The text area contains configurable JavaScript that defines:
   - The neural network architecture via `layer_defs`
   - The trainer configurations via `trainer_defs`
   - The legend labels for each trainer in the visualization

2. Users can modify parameters like learning rate (`LR`), batch size (`BS`), and L2 regularization (`L2`).

3. After making changes, clicking "re-run" will restart the experiment with the new configurations.

Sources: [demo/trainers.html:27-31](), [demo/js/trainers.js:107-143]()

## Implementation Details

### Trainer Class Implementation

The `Trainer` class serves as the core implementation for all optimization algorithms in ConvNetJS.

```mermaid
classDiagram
    class Trainer {
        +Net net
        +float learning_rate
        +float l1_decay
        +float l2_decay
        +int batch_size
        +string method
        +float momentum
        +float ro
        +float eps
        +float beta1
        +float beta2
        +int k
        +Array gsum
        +Array xsum
        +boolean regression
        +train(x, y)
    }
    
    Trainer --> "1" Net: trains
    Net --> "*" Layer: contains
    
    class Net {
        +forward()
        +backward()
        +getParamsAndGrads()
    }
```

**Diagram: Trainer Class and Relationships**

Sources: [src/convnet_trainers.js:5-31](), [src/convnet_trainers.js:33-151]()

### Training Process

The training process follows these steps for each optimization algorithm:

1. Forward pass through the network with the input `x`
2. Backward pass to compute gradients using target `y`
3. Apply weight decay (L1 and L2 regularization)
4. Update parameters based on the selected optimization method
5. Reset gradients for the next iteration

The crucial differences between optimization methods appear in the parameter update logic within the `train` method.

Sources: [src/convnet_trainers.js:34-150]()

### Optimization Algorithm Implementations

Let's examine how each optimization algorithm is implemented:

#### 1. SGD (Vanilla)
Simple update rule: `p[j] += -learning_rate * gij`

#### 2. SGD with Momentum
Maintains velocity for each parameter:
```
var dx = momentum * gsumi[j] - learning_rate * gij;
gsumi[j] = dx;
p[j] += dx;
```

#### 3. Adam
Implements adaptive moment estimation:
```
gsumi[j] = gsumi[j] * beta1 + (1-beta1) * gij;
xsumi[j] = xsumi[j] * beta2 + (1-beta2) * gij * gij;
var biasCorr1 = gsumi[j] * (1 - Math.pow(beta1, k));
var biasCorr2 = xsumi[j] * (1 - Math.pow(beta2, k));
var dx = -learning_rate * biasCorr1 / (Math.sqrt(biasCorr2) + eps);
p[j] += dx;
```

#### 4. Adagrad
Accumulates squared gradients:
```
gsumi[j] = gsumi[j] + gij * gij;
var dx = -learning_rate / Math.sqrt(gsumi[j] + eps) * gij;
p[j] += dx;
```

#### 5. Windowgrad
Similar to Adagrad but with a moving window average:
```
gsumi[j] = ro * gsumi[j] + (1-ro) * gij * gij;
var dx = -learning_rate / Math.sqrt(gsumi[j] + eps) * gij;
p[j] += dx;
```

#### 6. Adadelta
Adapts without explicit learning rate:
```
gsumi[j] = ro * gsumi[j] + (1-ro) * gij * gij;
var dx = -Math.sqrt((xsumi[j] + eps)/(gsumi[j] + eps)) * gij;
xsumi[j] = ro * xsumi[j] + (1-ro) * dx * dx;
p[j] += dx;
```

#### 7. Nesterov Momentum
Implements Nesterov's accelerated gradient:
```
var dx = gsumi[j];
gsumi[j] = gsumi[j] * momentum + learning_rate * gij;
dx = momentum * dx - (1.0 + momentum) * gsumi[j];
p[j] += dx;
```

Sources: [src/convnet_trainers.js:94-136]()

## Demo Implementation

The trainer comparison demo creates multiple identical neural networks and trains each with a different optimization algorithm, measuring and visualizing their performance.

```mermaid
sequenceDiagram
    participant User
    participant Page as "Trainer Demo Page"
    participant Nets as "Multiple Networks"
    participant Dataset as "MNIST Dataset"
    participant Graphs as "Visualization Graphs"
    
    User->>Page: Modify configuration (optional)
    User->>Page: Click "re-run"
    Page->>Nets: Create networks with same architecture
    Page->>Nets: Initialize different trainers
    
    loop Every training step
        Nets->>Dataset: Request training sample
        Dataset-->>Nets: Return training example
        Nets->>Nets: Train networks in parallel
        Nets->>Dataset: Request test sample
        Dataset-->>Nets: Return test example
        Nets->>Nets: Evaluate networks
        
        alt Every 100 steps
            Nets->>Graphs: Update loss graph
            Nets->>Graphs: Update training accuracy graph
            Nets->>Graphs: Update test accuracy graph
        end
    end
```

**Diagram: Demo Execution Flow**

Sources: [demo/js/trainers.js:167-208]()

### Key Components of the Demo

1. **Network Creation**:
   ```javascript
   var net = new convnetjs.Net();
   net.makeLayers(layer_defs);
   var trainer = new convnetjs.Trainer(net, trainer_defs[i]);
   nets.push(net);
   trainers.push(trainer);
   ```

2. **Training Loop**:
   ```javascript
   // For each network:
   var stats = trainers[i].train(sample.x, sample.label);
   var yhat = nets[i].getPrediction();
   ```

3. **Visualization Windows**:
   ```javascript
   lossWindows.push(new cnnutil.Window(800));
   trainAccWindows.push(new cnnutil.Window(800));
   testAccWindows.push(new cnnutil.Window(800));
   ```

4. **Result Tracking**:
   ```javascript
   lossGraph.add(step_num, losses);
   trainGraph.add(step_num, trainacc);
   testGraph.add(step_num, testacc);
   ```

Sources: [demo/js/trainers.js:107-143](), [demo/js/trainers.js:167-208]()

## Practical Guidelines

Based on the implementation and comments in the code, here are some practical guidelines for choosing optimization algorithms:

1. **SGD with Momentum**: Often the best performer when well-tuned. Requires careful learning rate selection but typically converges faster and to better final values.

2. **Adagrad/Adadelta**: "Safer" choices that don't depend as strongly on learning rate selection. Adadelta is generally slightly better than Adagrad.

3. **Adam**: Good default choice that combines the benefits of adaptive methods and momentum. Works well for a wide range of problems.

4. **Nesterov Momentum**: Can provide improved convergence over standard momentum for some problems.

5. **Default Parameters**:
   - Learning rate: 0.01
   - Momentum: 0.9
   - Adam: beta1=0.9, beta2=0.999, eps=1e-8
   - Adadelta: ro=0.95, eps=1e-8

The demo allows practitioners to directly compare the performance of these different algorithms on their specific problems.

Sources: [demo/trainers.html:24-25](), [src/convnet_trainers.js:9-20]()

## Conclusion

The trainer comparison functionality in ConvNetJS provides a valuable tool for understanding how different optimization algorithms perform on neural network tasks. By allowing side-by-side comparison, users can make informed decisions about which algorithm is most appropriate for their specific use case.

For specific implementations of neural networks using these trainers, see [Image Classification](#4.1) and [Regression Demos](#4.4).

Sources: [demo/trainers.html:1-48](), [src/convnet_trainers.js:5-154]()

---

# Page: 2D Classification and Visualization

# 2D Classification and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/vis.js](build/vis.js)
- [demo/classify2d.html](demo/classify2d.html)

</details>



## Purpose and Overview

The 2D Classification and Visualization demo provides an interactive web-based environment for visualizing how neural networks learn to classify two-dimensional data. It allows users to create various 2D datasets, define custom neural network architectures, and observe real-time training and classification results. The demo also visualizes how data points are transformed through different layers of the network, providing insights into the internal representations learned by the network.

For information about other demonstrations in ConvNetJS, see the [Demos and Examples](#4) page.

## User Interface Components

The demo interface consists of two main canvases and several interactive controls:

```mermaid
graph TD
    subgraph "Main Components"
        NNDef["Neural Network Definition Editor"]
        MainCanvas["Main Canvas: Data & Classification"]
        VisCanvas["Visualization Canvas: Layer Representations"]
        DataControls["Dataset Control Buttons"]
        CycleControls["Visualization Cycling Controls"]
    end
    
    User["User"] -->|"Define architecture"| NNDef
    User -->|"Add/remove points"| MainCanvas
    User -->|"Select dataset"| DataControls
    User -->|"Cycle through neurons"| CycleControls
    
    NNDef -->|"Creates"| Net["Neural Network"]
    DataControls -->|"Generates"| Dataset["2D Dataset"]
    Dataset -->|"Displayed on"| MainCanvas
    Net -->|"Classifies"| MainCanvas
    Net -->|"Extracts activations"| VisCanvas
    CycleControls -->|"Controls view of"| VisCanvas
```

Sources: [demo/classify2d.html:42-83]()

### Main Canvas (Left Side)
- Displays data points of two classes (red = class 0, green = class 1)
- Shows classification regions by coloring the background
- Supports interactive data manipulation through mouse interactions:
  - Click: Add red data point (class 0)
  - Shift+Click: Add green data point (class 1)
  - Ctrl+Click: Remove closest data point

### Visualization Canvas (Right Side)
- Displays transformed representations of data at selected network layers
- Shows two neurons at a time when layers have more than two neurons
- Includes controls to cycle through different neuron pairs

### Control Elements
- Network architecture editor (textarea)
- "Change network" button to apply architecture changes
- Dataset generation buttons:
  - Simple data: Linearly separable points
  - Circle data: Points arranged in concentric circles
  - Spiral data: Points in spiral patterns
  - Random data: Randomly distributed points

Sources: [demo/classify2d.html:57-77]()

## Technical Implementation

The demo integrates several components of the ConvNetJS library to provide a complete visualization and interaction system:

```mermaid
flowchart TD
    subgraph "ConvNetJS Components"
        Vol["Vol"]
        Net["Net"]
        Trainer["Trainer"]
        Layer["Layer Classes"]
    end
    
    subgraph "Demo Components"
        DataGen["Data Generation"]
        UI["User Interface"]
        Visualizer["Visualization Engine"]
    end
    
    DataGen -->|"creates input"| Vol
    Vol -->|"feeds"| Net
    Net -->|"contains"| Layer
    Net -->|"trained by"| Trainer
    
    UI -->|"controls"| DataGen
    UI -->|"configures"| Net
    
    Net -->|"forward pass results"| Visualizer
    Layer -->|"activations"| Visualizer
    
    Visualizer -->|"renders"| MainCanvas["Main Canvas"]
    Visualizer -->|"renders"| VisCanvas["Visualization Canvas"]
```

Sources: [demo/classify2d.html:9-10]()

### Data Processing Flow

1. **Data Generation**: 
   - User creates data points manually or selects predefined datasets
   - Data points are stored as (x,y) coordinates with class labels

2. **Neural Network Definition**:
   - User defines the network architecture in the textarea
   - The network configuration is parsed and used to create a ConvNetJS network

3. **Training Process**:
   - Data points are converted to Vol objects and fed to the network
   - The network is continuously trained on the dataset
   - Weights are updated using backpropagation

4. **Visualization**:
   - The main canvas paints classification regions by feeding grid points through the network
   - The visualization canvas shows transformed representations at selected layers
   - Users can explore different layer activations using the cycling controls

Sources: [demo/classify2d.html:46-55]()

## Visualization System

The demo utilizes visualization tools from ConvNetJS to create interactive and informative displays:

### Decision Boundary Visualization
- Grid points across the canvas are classified by the network
- Classification results determine background coloring
- This creates a visual representation of decision boundaries

### Layer Representation Visualization
- Activations from different network layers are extracted
- These transformed representations are plotted on the visualization canvas
- Shows how the network transforms the data internally

```mermaid
flowchart TD
    subgraph "Visualization Pipeline"
        Raw["Raw 2D Data"]
        Net["Neural Network"]
        Grid["Grid Points"]
        Classes["Classification Results"]
        Activations["Layer Activations"]
    end
    
    Raw -->|"forward pass"| Net
    Grid -->|"forward pass"| Net
    
    Net -->|"output"| Classes
    Net -->|"internal state"| Activations
    
    Classes -->|"render as colors"| DecBoundary["Decision Boundary Visualization"]
    Activations -->|"extract 2D projections"| LayerVis["Layer Visualization"]
    
    DecBoundary -->|"displayed on"| MainCanvas["Main Canvas"]
    LayerVis -->|"displayed on"| VisCanvas["Visualization Canvas"]
```

Sources: [build/vis.js:2-193]()

## Working with the Demo

### Creating Custom Datasets
Users can create custom datasets by:
- Clicking on the canvas to add points of class 0 (red)
- Shift-clicking to add points of class 1 (green)
- Ctrl-clicking to remove existing points
- Using preset buttons to generate standard datasets (simple, circle, spiral, random)

### Customizing the Neural Network
The network architecture is defined in the textarea using a JSON-like configuration format. Users can modify:
- Number of layers
- Neurons per layer
- Activation functions
- Other network parameters

After making changes, clicking "change network" rebuilds the network with the new configuration.

### Exploring Network Representations
Users can:
- Observe how the decision boundary changes during training
- See how data points are transformed at different layers
- Cycle through different neuron pairs to visualize high-dimensional representations in 2D

## Integration with ConvNetJS Core

This demo showcases several core components of the ConvNetJS library:

| Component          | Role in the Demo                                            |
|--------------------|-------------------------------------------------------------|
| Vol                | Stores input data, weights, and activations                 |
| Net                | Defines the neural network structure                        |
| Layer classes      | Implement different types of neural network layers          |
| Trainer            | Optimizes network weights using training algorithms         |
| Visualization tools| Display decision boundaries and internal representations    |

Sources: [demo/classify2d.html:8-10]()

## Conclusion

The 2D Classification and Visualization demo serves as an intuitive tool for understanding how neural networks process and classify data. By providing real-time visualization of decision boundaries and internal representations, it helps users gain insights into the learning process of neural networks. The interactive nature of the demo makes it valuable for both educational purposes and exploratory experimentation with different network architectures and datasets.

Sources: [demo/classify2d.html:44-55]()

---

# Page: Regression Demos

# Regression Demos

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/image_regression.html](demo/image_regression.html)
- [demo/regression.html](demo/regression.html)

</details>



## Introduction

This page documents the regression demonstration applications in ConvNetJS, which showcase the library's capability to model continuous output functions using neural networks. Regression differs from classification in that the model predicts continuous values rather than discrete categories. ConvNetJS provides two distinct regression demos:

1. **1D Regression Demo** - Shows a neural network learning to fit a continuous function on a one-dimensional graph
2. **Image Regression Demo** - Demonstrates a network learning to reproduce an entire image by predicting pixel colors

For information about classification demos using similar techniques, see [2D Classification and Visualization](#4.3).

## 1D Regression Demo

The 1D regression demo trains a neural network to predict y-coordinates for given x-coordinates through an L2 loss function, which computes the squared difference between predicted and actual y values.

```mermaid
flowchart LR
    subgraph "1D Regression System"
        input["x-coordinate"] --> net["Neural Network"]
        net --> output["Predicted y-coordinate"]
        output --> loss["L2 Loss Function"]
        actual["Actual y-coordinate"] --> loss
        loss --> trainer["SGD Trainer"]
        trainer --> net
    end
```

Sources: [demo/regression.html:40-44]()

### Features

The 1D regression demo includes the following interactive features:

- **Click-to-add data points**: Users can add training points directly on the canvas
- **Network customization**: The neural network architecture can be modified via the text editor
- **Data regeneration**: Users can specify the number of random data points to generate
- **Layer visualization**: The outputs of specific layers can be displayed in red

```mermaid
flowchart TD
    subgraph "User Interaction Flow"
        input1["Add Points (Click)"] --> data["Training Data"]
        input2["Network Definition (Text)"] --> net["Net Instance"]
        input3["Regenerate Button"] --> newData["New Random Data"]
        
        data --> training["Training Process"]
        net --> training
        newData --> training
        
        training --> display["Canvas Visualization"]
        display --> user["User Reviews Results"]
        user --> input1
    end
```

Sources: [demo/regression.html:60-70](), [demo/regression.html:49-53]()

### Implementation Details

The 1D regression demo is implemented in JavaScript with the following components:

1. **Canvas for visualization**: An HTML5 canvas element displays both the input data points and the continuous function predicted by the neural network
2. **Network definition**: A text area allows users to define their neural network architecture using ConvNetJS syntax
3. **Data management**: Users can generate random points or add points manually by clicking

The network is continually trained on all points, with updates occurring approximately every 100ms to provide real-time visual feedback on the learning progress.

Sources: [demo/regression.html:19-21](), [demo/regression.html:38-44]()

## Image Regression Demo

The image regression demo treats an image as a regression problem where the neural network learns to map coordinates to colors. This technique is sometimes called "neural painting" as the network effectively learns to recreate the image pixel by pixel.

```mermaid
flowchart LR
    subgraph "Image Regression System"
        input["(x,y) coordinate"] --> net["Neural Network"]
        net --> output["Predicted (r,g,b) color"]
        actualImg["Original Image Pixel"] --> loss["L2 Loss"]
        output --> loss
        loss --> trainer["Trainer"]
        trainer --> net
    end
```

Sources: [demo/image_regression.html:37-42]()

### How It Works

1. The network takes normalized (x,y) coordinates as input (ranging from -1 to 1)
2. For each coordinate, the network predicts the corresponding RGB color values
3. The L2 loss function compares the predicted color with the actual pixel color from the original image
4. The network is trained to minimize this difference, effectively learning to reproduce the entire image

```mermaid
flowchart TD
    subgraph "Image Regression Process"
        img["Input Image"] --> pixels["Image Pixels"]
        pixels --> coordinates["Generate (x,y) Coordinates"]
        coordinates --> training["Training Examples"]
        training --> net["Neural Network"]
        net --> prediction["Predicted Image"]
        img --> comparison["Compare Original vs Predicted"]
        prediction --> comparison
        comparison --> loss["Update Weights via L2 Loss"]
        loss --> net
    end
```

Sources: [demo/image_regression.html:57-68](), [demo/image_regression.html:37-42]()

### Features

The image regression demo includes:

- **Custom image upload**: Users can upload their own images through the file input
- **Image gallery**: A collection of sample images is provided for testing
- **Network customization**: The neural network architecture can be modified via the text editor
- **Learning rate adjustment**: A slider controls the learning rate, which typically should be decreased over time
- **Side-by-side comparison**: The original image and network's output are displayed for visual comparison

Sources: [demo/image_regression.html:50-53](), [demo/image_regression.html:74-76](), [demo/image_regression.html:79-102]()

## Common Implementation Aspects

Both regression demos share several implementation characteristics:

| Feature | 1D Regression | Image Regression |
|---------|--------------|-----------------|
| Network Definition | User-editable text area | User-editable text area |
| Loss Function | L2 (squared error) | L2 (squared error) |
| Training Method | Real-time in browser | Real-time in browser |
| Visualization | Live canvas updates | Side-by-side comparison |
| User Interaction | Click to add points | Upload or select images |

### Neural Network Architecture

Both demos use the `Net` class from ConvNetJS as their foundation, but with different layer configurations:

1. **1D Regression**: Typically uses fully connected layers with ReLU activations
2. **Image Regression**: Often uses deeper networks with multiple hidden layers, as the documentation notes that "empirically and interestingly, deeper networks tend to work much better on this task given a fixed parameter budget."

The network definitions are provided in editable text areas and are parsed and instantiated using JavaScript's `eval()` function when the user clicks "reload" or "change network".

Sources: [demo/regression.html:49-52](), [demo/image_regression.html:44-48]()

## Technical Implementation

The regression demos are implemented using the following files:

1. **HTML/UI files**:
   - `demo/regression.html` - UI for the 1D regression demo
   - `demo/image_regression.html` - UI for the image regression demo

2. **JavaScript implementation**:
   - `demo/js/regression.js` - Core functionality for the 1D regression demo
   - `demo/js/image_regression.js` - Core functionality for the image regression demo
   - `build/convnet.js` - The main ConvNetJS library

The demos use the following key components from the ConvNetJS library:

1. `Vol` - For storing input coordinates and output values
2. `Net` - For defining and managing the neural network architecture
3. `Trainer` - For optimizing the network weights using SGD or other methods
4. `RegressionLayer` - For computing the L2 loss used in regression tasks

These demos provide practical applications of the core ConvNetJS functionality described in the [Core Components](#2) section.

---

# Page: Autoencoder Demo

# Autoencoder Demo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo/autoencoder.html](demo/autoencoder.html)

</details>



## Purpose and Scope

The Autoencoder Demo showcases unsupervised learning through a denoising autoencoder neural network implementation using ConvNetJS. Unlike other demos in the library that focus on supervised learning (see [Image Classification](#4.1) and [Regression Demos](#4.4)), this demo trains an autoencoder on MNIST digit images, allowing users to visualize how high-dimensional input data can be compressed into a low-dimensional representation.

The demo provides an interactive interface for training the autoencoder, adjusting parameters, and visualizing both the network architecture and the learned representations in real-time.

Sources: [demo/autoencoder.html:24-32]()

## Autoencoder Concept

An autoencoder is a type of neural network designed to learn efficient data encodings in an unsupervised manner. The autoencoder implemented in this demo has a specific architecture:

```mermaid
graph LR
    InputData["Input (MNIST digit)"] --> EncoderSection["Encoder"]
    EncoderSection --> BottleneckSection["Bottleneck (2 neurons)"]
    BottleneckSection --> DecoderSection["Decoder"]
    DecoderSection --> OutputData["Output (Reconstructed digit)"]
```

The network is trained to reproduce its input at the output layer, which seems trivial. However, the key constraint is the bottleneck in the middle (only 2 neurons in the default configuration), which forces the network to learn a compressed representation of the input data. This bottleneck creates an information bottleneck that requires the network to discover efficient encodings of the data.

Sources: [demo/autoencoder.html:24-32]()

## Network Architecture and Data Flow

The autoencoder is implemented using ConvNetJS components. A typical network structure might look like this:

```mermaid
graph TD
    InputLayer["Input Layer (784 neurons)"] --> FC1["FullyConnLayer (20 neurons)"]
    FC1 --> Relu1["ReluLayer"]
    Relu1 --> FC2["FullyConnLayer (2 neurons)"]
    FC2 --> Relu2["ReluLayer"]
    Relu2 --> FC3["FullyConnLayer (20 neurons)"]
    FC3 --> Relu3["ReluLayer"]
    Relu3 --> FC4["FullyConnLayer (784 neurons)"]
    FC4 --> RegressionLayer["RegressionLayer (L2 loss)"]
    
    subgraph Encoder
        InputLayer
        FC1
        Relu1
        FC2
    end
    
    subgraph Bottleneck
        Relu2
    end
    
    subgraph Decoder
        FC3
        Relu3
        FC4
    end
```

The data flows through the system as follows:

1. MNIST digit images (28×28 pixels = 784 dimensions) are loaded as input
2. The `Vol` class wraps input data in ConvNetJS's core data structure
3. The neural network (`Net` class) processes the data through encoder layers
4. The bottleneck layer creates a compact 2D representation
5. Decoder layers attempt to reconstruct the original input
6. A regression loss layer computes the L2 difference between input and output
7. The trainer (typically SGD) updates the network parameters to minimize this loss

Sources: [demo/autoencoder.html:17-19]()

## Demo Interface

The autoencoder demo provides a comprehensive interface divided into several functional areas:

```mermaid
graph TD
    DemoInterface["Autoencoder Demo Interface"]
    
    subgraph TrainingControls["Training Controls"]
        InputImage["Input Image Display"]
        TrainStats["Training Statistics"]
        LearningRate["Learning Rate Control"]
        PauseButton["Pause/Resume Button"]
        LossGraph["Loss Visualization Graph"]
    end
    
    subgraph NetworkManagement["Network Management"]
        NetConfig["Network Configuration Textarea"]
        JSONExport["Save Network as JSON"]
        JSONImport["Load Network from JSON"]
    end
    
    subgraph VisualizationTools["Visualization Tools"]
        EmbeddingCanvas["Embedding Canvas (2D space)"]
        CycleButton["Cycle Neurons Button"]
        NetworkVis["Network Visualization"]
    end
    
    DemoInterface --> TrainingControls
    DemoInterface --> NetworkManagement
    DemoInterface --> VisualizationTools
```

### Training Controls and Statistics
- The current input image is displayed alongside training statistics
- A loss graph shows training progress over time
- Learning rate can be adjusted during training
- Training can be paused and resumed

### Network Configuration and Management
- The network architecture can be customized via a text area
- Network snapshots can be saved and loaded in JSON format
- The network visualization shows the structure of layers

### Visualization Components
- The embedding canvas shows the 2D representation of MNIST digits
- Users can cycle through visualized neurons at selected layers
- Real-time visualization gives insight into how the network organizes digit classes in compressed space

Sources: [demo/autoencoder.html:34-78]()

## Embedding Visualization

One of the most powerful features of this demo is the ability to visualize how the autoencoder organizes different digit classes in the 2D bottleneck space:

```mermaid
graph LR
    subgraph MNISTDigits["MNIST Input Space (784 dimensions)"]
        Digit0["Digit 0"]
        Digit1["Digit 1"]
        Digit2["Digit 2"]
        Digit9["Digit 9..."]
    end
    
    subgraph NetworkComponents["Network"]
        Encoder["Encoder Layers"]
    end
    
    subgraph BottleneckSpace["Bottleneck Space (2 dimensions)"]
        Embed["Embedding Canvas (x,y coordinates)"]
    end
    
    Digit0 --> Encoder
    Digit1 --> Encoder
    Digit2 --> Encoder
    Digit9 --> Encoder
    
    Encoder --> Embed
```

As training progresses, the network learns to cluster similar digits together in this 2D space, creating a meaningful organization of the data based on visual similarity. This visualization provides insight into how the network perceives the relationships between different digit classes.

The embedding visualization is rendered on an HTML canvas element with dimensions 500×500 pixels, as defined in [demo/autoencoder.html:69]().

Sources: [demo/autoencoder.html:65-70]()

## Technical Implementation

The demo is implemented using the following files:
- `demo/autoencoder.html`: The main HTML interface
- `js/autoencoder.js`: JavaScript implementation of the autoencoder (referenced on line 19)
- `mnist/mnist_labels.js`: Contains the MNIST dataset labels for visualization
- Core ConvNetJS library files: `convnet.js`, `util.js`, `vis.js`

The implementation uses a regression loss layer rather than a classification layer, as the goal is to reconstruct the input rather than classify it. This is consistent with the unsupervised nature of autoencoders.

The network configuration can be customized through the UI, allowing users to experiment with different architectures, such as varying the number of neurons in the bottleneck layer or changing the activation functions.

Sources: [demo/autoencoder.html:12-19]()

## Use Cases and Extensions

While the demo shows a basic autoencoder, the concept can be extended in several ways:
- **Denoising**: Adding noise to inputs and training the network to recover the clean signal
- **Variational Autoencoders**: Adding probabilistic components to generate new samples
- **Feature Learning**: Using the encoder portion as a pre-trained feature extractor

The two-neuron bottleneck is particularly useful for visualization, but in practical applications, the bottleneck dimension would be chosen based on the complexity of the data and the specific requirements of the task.

Sources: [demo/autoencoder.html:24-32]()

## Summary

The Autoencoder Demo showcases an important unsupervised learning technique using ConvNetJS. By training a neural network to reconstruct its input through a tight bottleneck, the system learns meaningful representations of the data without explicit labels. The interactive interface allows users to visualize this process in real-time, providing insight into how neural networks can discover structure in high-dimensional data.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile/build.xml](compile/build.xml)
- [compile/yuicompressor-2.4.8.jar](compile/yuicompressor-2.4.8.jar)
- [test/jasmine/MIT.LICENSE](test/jasmine/MIT.LICENSE)
- [test/jasmine/SpecRunner.html](test/jasmine/SpecRunner.html)

</details>



This guide is intended for developers who want to contribute to or build upon ConvNetJS. It covers the build process, testing framework, and practical information for working with the codebase. For information about the core components of the library, see [Core Components](#2).

## Build Process

ConvNetJS uses a simple build system based on Apache Ant that concatenates source files and minifies the result.

### Build System Overview

The build diagram below illustrates the process flow from source files to distribution:

```mermaid
graph TD
    subgraph "Source Files"
        init["convnet_init.js"]
        util["convnet_util.js"]
        vol["convnet_vol.js"]
        volUtil["convnet_vol_util.js"]
        dotProd["convnet_layers_dotproducts.js"]
        pool["convnet_layers_pool.js"]
        input["convnet_layers_input.js"]
        loss["convnet_layers_loss.js"]
        nonlin["convnet_layers_nonlinearities.js"]
        dropout["convnet_layers_dropout.js"]
        norm["convnet_layers_normalization.js"]
        net["convnet_net.js"]
        trainers["convnet_trainers.js"]
        magic["convnet_magicnet.js"]
        export["convnet_export.js"]
    end
    
    concat["Concatenate Task"]
    minify["Minify Task (YUI Compressor)"]
    
    subgraph "Build Output"
        full["convnet.js"]
        min["convnet-min.js"]
    end
    
    init --> concat
    util --> concat
    vol --> concat
    volUtil --> concat
    dotProd --> concat
    pool --> concat
    input --> concat
    loss --> concat
    nonlin --> concat
    dropout --> concat
    norm --> concat
    net --> concat
    trainers --> concat
    magic --> concat
    export --> concat
    
    concat --> full
    full --> minify
    minify --> min
```

Sources: [compile/build.xml:1-34]()

### Building From Source

To build ConvNetJS from source:

1. Ensure Apache Ant is installed on your system
2. Navigate to the `compile` directory
3. Run one of the following commands:

```bash
# To concatenate and minify (default)
ant

# To concatenate only
ant concatenate
```

The build produces two files in the `build` directory:
- `convnet.js` - Concatenated but unminified version
- `convnet-min.js` - Minified version for production use

Sources: [compile/build.xml:1-34](), [compile/yuicompressor-2.4.8.jar:1-31]()

### Build Configuration

The build process is defined in `compile/build.xml`. The file specifies:

1. The order in which source files are concatenated, which is essential for correct dependency resolution
2. Minification using YUI Compressor

The concatenation order reflects the dependency structure of the library, with core components like `Vol` coming before dependent components like `Net` or layer implementations.

Sources: [compile/build.xml:1-34]()

## Testing

ConvNetJS uses the Jasmine testing framework for unit tests.

### Running Tests

To run the test suite:

1. Open `test/jasmine/SpecRunner.html` in a web browser
2. The browser will execute all tests and display results

The SpecRunner loads both the library and all test specifications defined in the `spec` directory.

Sources: [test/jasmine/SpecRunner.html:1-24](), [test/jasmine/MIT.LICENSE:1-20]()

### Writing Tests

Tests are written using Jasmine's BDD-style syntax. Test files should be placed in the `test/jasmine/spec` directory with the naming convention `*Spec.js`.

To add new tests:

1. Create a new spec file in the `spec` directory
2. Add the file reference to `SpecRunner.html`
3. Write tests using Jasmine's `describe` and `it` functions

Example test structure:

```javascript
describe("Vol", function() {
  it("should initialize with correct dimensions", function() {
    var v = new convnetjs.Vol(5, 4, 3);
    expect(v.sx).toBe(5);
    expect(v.sy).toBe(4);
    expect(v.depth).toBe(3);
  });
  
  // More tests...
});
```

Sources: [test/jasmine/SpecRunner.html:1-24]()

## Code Architecture

Understanding the code architecture is essential for contributing effectively to ConvNetJS.

### Repository Structure

```mermaid
graph TD
    src["src/: Source Code"]
    build["build/: Build Output"]
    test["test/: Test Framework"]
    compile["compile/: Build Scripts"]
    demo["demo/: Demo Applications"]
    
    src --> build
    compile -- "builds" --> build
    src -- "tested by" --> test
    build -- "used by" --> demo
```

Sources: [compile/build.xml:1-34](), [test/jasmine/SpecRunner.html:1-24]()

### Component Architecture

The following diagram illustrates the key components of ConvNetJS and their relationships:

```mermaid
graph TD
    subgraph "Core Components"
        Vol["Vol: n-dimensional array"]
        Net["Net: neural network"]
        Trainer["Trainer: optimization"]
    end
    
    subgraph "Layer Types"
        InputLayer["InputLayer"]
        ConvLayer["ConvLayer"]
        PoolLayer["PoolLayer"]
        ReluLayer["ReluLayer"]
        SoftmaxLayer["SoftmaxLayer"]
        DropoutLayer["DropoutLayer"]
        LocalResponseNormLayer["LocalResponseNormLayer"]
    end
    
    subgraph "Advanced Features"
        MagicNet["MagicNet: automatic architecture search"]
    end
    
    Vol -- "used by" --> Net
    Vol -- "updated by" --> Trainer
    Net -- "contains" --> InputLayer
    Net -- "contains" --> ConvLayer
    Net -- "contains" --> PoolLayer
    Net -- "contains" --> ReluLayer
    Net -- "contains" --> SoftmaxLayer
    Net -- "contains" --> DropoutLayer
    Net -- "contains" --> LocalResponseNormLayer
    Net -- "trained by" --> Trainer
    MagicNet -- "uses" --> Net
    MagicNet -- "uses" --> Trainer
```

Sources: [compile/build.xml:3-20]()

## Contribution Guidelines

If you're interested in contributing to ConvNetJS, follow these guidelines:

### Development Workflow

1. **Fork and Clone**: Fork the repository on GitHub and clone it locally
2. **Set Up**: Ensure you have Ant installed for building
3. **Make Changes**: Implement your changes or fixes
4. **Write Tests**: Add tests for new functionality or fixes
5. **Build and Test**: Run `ant` and test your changes
6. **Submit PR**: Create a pull request with a clear description of your changes

### Coding Standards

- Follow the existing coding style in the codebase
- Use meaningful variable and function names
- Add comments for complex logic
- Write tests for new functionality
- Update documentation as needed

## Visualization Tools

ConvNetJS includes utilities for visualizing neural network training and results. These are primarily demonstrated in the demo applications and can be adapted for your own use.

For information about visualization capabilities, see [Visualization Tools](#5.3).

## Further Reading

For more detailed information about specific aspects of ConvNetJS:

- [ConvNetJS Overview](#1)
- [Vol: The Data Structure](#2.1)
- [Net: Neural Network Implementation](#2.2)
- [Layer Types](#2.3)
- [Trainers and Optimization](#2.4)
- [MagicNet: Automated Architecture Search](#3.1)
- [Brain: Deep Q-Learning](#3.2)

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [compile/build.xml](compile/build.xml)
- [compile/yuicompressor-2.4.8.jar](compile/yuicompressor-2.4.8.jar)

</details>



This document explains how to build ConvNetJS from source code, detailing the compilation process that transforms individual JavaScript source files into combined and minified distribution files ready for use in web applications. For information about testing the compiled library, see [Testing](#5.2).

## Overview

ConvNetJS uses Apache Ant for its build process. The build system concatenates individual source files in the correct dependency order and then minifies the resulting file using YUI Compressor. This process creates both development (uncompressed) and production (minified) versions of the library.

```mermaid
flowchart TD
    sourceFiles["Source Files (.js)"] --> concatenateTarget["concatenate Target"]
    concatenateTarget --> convnetJs["convnet.js (Combined)"]
    convnetJs --> compressTarget["compress Target"]
    compressTarget --> convnetMinJs["convnet-min.js (Minified)"]
```

Sources: [compile/build.xml:1-34]()

## Build Configuration

The build process is defined in `compile/build.xml`, which contains two main Ant targets:

| Target | Description | Dependencies |
|--------|-------------|--------------|
| `concatenate` | Combines source files into `convnet.js` | None |
| `compress` | Minifies to create `convnet-min.js` | `concatenate` |

The `compress` target is set as the default, so running Ant without arguments will execute both targets in sequence.

```mermaid
flowchart TD
    defaultTarget["Default Target: compress"] --> compressTarget["compress Target"]
    compressTarget --> concatenateTarget["concatenate Target"]
```

Sources: [compile/build.xml:1-3](), [compile/build.xml:23-34]()

## Source File Organization

The build process concatenates source files in a specific order that reflects the dependency structure of the library. This order is defined in the `filelist` element of the `concatenate` target.

```mermaid
flowchart TD
    init["convnet_init.js"] --> util["convnet_util.js"]
    util --> vol["convnet_vol.js"]
    vol --> volUtil["convnet_vol_util.js"]
    volUtil --> layersDotprod["convnet_layers_dotproducts.js"]
    layersDotprod --> layersPool["convnet_layers_pool.js"]
    layersPool --> layersInput["convnet_layers_input.js"]
    layersInput --> layersLoss["convnet_layers_loss.js"]
    layersLoss --> layersNonlin["convnet_layers_nonlinearities.js"]
    layersNonlin --> layersDropout["convnet_layers_dropout.js"]
    layersDropout --> layersNorm["convnet_layers_normalization.js"]
    layersNorm --> net["convnet_net.js"]
    net --> trainers["convnet_trainers.js"]
    trainers --> magicnet["convnet_magicnet.js"]
    magicnet --> export["convnet_export.js"]
```

This concatenation order ensures that dependencies are properly resolved when the combined file is executed.

Sources: [compile/build.xml:4-20]()

## Build Process Details

### Concatenation Process

The `concatenate` target uses Ant's `concat` task to combine the source files into a single `convnet.js` file in the `build` directory. The task is configured with:

- UTF-8 encoding for input and output
- Fixed last line option to ensure proper file termination
- Explicit file order through the `filelist` element

The concatenation process preserves the original source code structure but combines all files into a single JavaScript file.

Sources: [compile/build.xml:2-22]()

### Minification Process

The `compress` target uses the YUI Compressor (version 2.4.8) to minify the combined `convnet.js` file into `convnet-min.js`. This process:

1. Invokes Java to run the YUI Compressor JAR
2. Takes the concatenated `convnet.js` as input
3. Creates a minified version with the `-min` suffix in the same directory

The minification removes comments, whitespace, and shortens variable names where possible to reduce file size.

Sources: [compile/build.xml:23-33]()

## Required Tools

To build ConvNetJS from source, you need:

1. **Java Runtime Environment (JRE)**: Required to run both Ant and YUI Compressor
2. **Apache Ant**: The build automation tool that executes the build script

The YUI Compressor JAR file is already included in the repository at `compile/yuicompressor-2.4.8.jar`.

Sources: [compile/build.xml:24-27]()

## Running the Build

To build ConvNetJS:

1. Ensure Java and Apache Ant are installed on your system
2. Navigate to the repository root directory
3. Run one of the following commands:

```
# For both concatenation and minification (default)
ant -f compile/build.xml

# For concatenation only
ant -f compile/build.xml concatenate
```

The build outputs will be generated in the `build` directory:
- `convnet.js`: The combined, unminified version (good for development)
- `convnet-min.js`: The minified version (optimized for production)

Sources: [compile/build.xml:1-34]()

## Using the Build Output

To use the built ConvNetJS library in a web application, include one of the output files in your HTML:

```html
<!-- For development (easier debugging) -->
<script src="path/to/convnet.js"></script>

<!-- For production (smaller file size) -->
<script src="path/to/convnet-min.js"></script>
```

After including the script, you can access the ConvNetJS API as documented in other sections of this wiki.

Sources: [compile/build.xml:3-21]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [test/jasmine/MIT.LICENSE](test/jasmine/MIT.LICENSE)
- [test/jasmine/SpecRunner.html](test/jasmine/SpecRunner.html)

</details>



This page documents the testing framework and procedures used in ConvNetJS. It provides guidance on how to run existing tests, write new tests, and understand test results. This document focuses on the Jasmine-based testing approach used in the project. For information about the build process, see [Build Process](#5.1).

## Overview of the Testing Framework

ConvNetJS uses Jasmine, a behavior-driven development (BDD) testing framework for JavaScript. Jasmine allows for writing descriptive tests that can verify the functionality of the library components in a structured and readable manner.

```mermaid
flowchart TB
    subgraph "ConvNetJS Testing System"
        Jasmine["Jasmine Framework"]
        SpecRunner["SpecRunner.html"]
        TestSpecs["Test Specifications"]
        ConvNetSource["ConvNet.js Source"]
        
        SpecRunner -->|"loads"| Jasmine
        SpecRunner -->|"includes"| TestSpecs
        SpecRunner -->|"includes"| ConvNetSource
        TestSpecs -->|"tests"| ConvNetSource
    end
```

Sources: [test/jasmine/SpecRunner.html:1-24]()

## Test Configuration

The testing environment is configured through the `SpecRunner.html` file, which loads the necessary Jasmine libraries, the ConvNetJS source code, and the test specifications.

### SpecRunner.html Structure

The SpecRunner.html file serves as the entry point for running tests in a browser environment. It includes:

1. Jasmine framework files
2. The compiled ConvNetJS library (`convnet.js`)
3. Test specification files (e.g., `NeuralNetSpec.js`)

When opened in a browser, this file automatically runs all included test specifications and displays the results.

Sources: [test/jasmine/SpecRunner.html:1-24]()

## Writing Tests for ConvNetJS

Tests in ConvNetJS follow the Jasmine BDD syntax, which uses descriptive language to define test suites and specifications.

### Test Structure

```mermaid
flowchart TD
    describe["describe('Component', function() { ... })"] -->|"contains"| it1["it('should do something', function() { ... })"]
    describe -->|"contains"| it2["it('should handle edge cases', function() { ... })"]
    describe -->|"contains"| beforeEach["beforeEach(function() { ... })"]
    
    it1 -->|"contains"| expect1["expect(result).toEqual(expected)"]
    it2 -->|"contains"| expect2["expect(component.method()).toBe(true)"]
    
    beforeEach -->|"sets up"| TestEnvironment["Test Environment"]
    TestEnvironment -->|"used by"| it1
    TestEnvironment -->|"used by"| it2
```

A typical test file in ConvNetJS would follow this pattern:

1. **Test Suite Definition**: Using `describe()` to group related tests
2. **Setup Code**: Using `beforeEach()` to initialize test objects
3. **Test Specifications**: Using `it()` to define individual test cases
4. **Assertions**: Using `expect()` to verify expected outcomes

### Example Test Components

When writing tests for ConvNetJS, you'll typically test these key components:

| Component | Test Focus | Example Test |
|-----------|------------|--------------|
| Vol | Mathematical operations, gradient calculations | Testing dot products, additions, etc. |
| Layers | Forward and backward passes | Verifying activations, gradients |
| Net | Network construction, prediction | Testing complete networks on simple datasets |
| Trainers | Optimization algorithms | Verifying weight updates, convergence |

Sources: [test/jasmine/SpecRunner.html:17-18]()

## Testing Core Components

The testing of ConvNetJS focuses on its core architecture components. The following diagram illustrates the relationship between test suites and the ConvNetJS components they test:

```mermaid
graph LR
    subgraph "Test Suites"
        VolSpec["Vol Tests"]
        LayerSpec["Layer Tests"]
        NetSpec["Net Tests"]
        TrainerSpec["Trainer Tests"]
    end
    
    subgraph "ConvNetJS Components"
        Vol["Vol Class"]
        Layers["Layer Types"]
        Net["Net Class"]
        Trainer["Trainer Classes"]
    end
    
    VolSpec -->|"verifies"| Vol
    LayerSpec -->|"verifies"| Layers
    NetSpec -->|"verifies"| Net
    TrainerSpec -->|"verifies"| Trainer
    
    Vol -->|"used by"| Layers
    Layers -->|"managed by"| Net
    Net -->|"optimized by"| Trainer
```

### Testing Vol Operations

Tests for the `Vol` class typically verify:
- Correct initialization with different parameters
- Proper execution of mathematical operations
- Correct gradient calculations
- Proper memory management

### Testing Layers

Layer tests ensure:
- Forward pass calculates correct activations
- Backward pass properly updates gradients
- Parameters are initialized correctly
- Different hyperparameters produce expected behavior

### Testing the Neural Network

Network tests verify:
- Proper construction of networks with various layer configurations
- Correct forward propagation through all layers
- Proper backward propagation of gradients
- Expected outputs for known inputs

### Testing Trainers

Trainer tests focus on:
- Correct application of update rules
- Proper handling of hyperparameters
- Convergence on simple problems
- Compatibility with different network architectures

Sources: [test/jasmine/SpecRunner.html:17-18]()

## Running Tests

Tests in ConvNetJS are designed to run in a browser environment. This approach aligns with the library's purpose of running in web browsers.

### Browser-Based Testing

To run the tests:

1. Navigate to the `test/jasmine` directory
2. Open `SpecRunner.html` in a modern web browser
3. The tests will automatically execute and display results on the page

```mermaid
sequenceDiagram
    participant Browser
    participant SpecRunner as "SpecRunner.html"
    participant Jasmine as "Jasmine Framework"
    participant Tests as "Test Specifications"
    participant ConvNet as "ConvNetJS Library"
    
    Browser->>SpecRunner: Load page
    SpecRunner->>Jasmine: Load framework
    SpecRunner->>ConvNet: Load library
    SpecRunner->>Tests: Load test specs
    Jasmine->>Tests: Execute tests
    Tests->>ConvNet: Test methods
    ConvNet-->>Tests: Return results
    Tests-->>Jasmine: Report results
    Jasmine-->>Browser: Display results
```

### Interpreting Test Results

Jasmine presents test results with a color-coded interface:
- Green indicates passing tests
- Red indicates failing tests
- Test failures include details about the expected vs. actual values
- The summary shows the total number of specs and failures

Sources: [test/jasmine/SpecRunner.html:1-24]()

## Best Practices for Testing ConvNetJS

When writing new tests or extending existing ones, follow these best practices:

1. **Isolate Components**: Test individual components in isolation when possible
2. **Test Edge Cases**: Include tests for boundary conditions and invalid inputs
3. **Verify Numerical Precision**: For mathematical operations, consider floating-point precision
4. **Test Configuration Variations**: Test components with different parameter settings
5. **Keep Tests Fast**: Optimize test performance, especially for complex neural network operations
6. **Write Descriptive Test Names**: Use clear, descriptive language in test suite and spec names
7. **Separate Setup Logic**: Use `beforeEach` to isolate setup code from test assertions

## Extending the Test Suite

To add new tests to ConvNetJS:

1. Create a new spec file in the `test/jasmine/spec` directory (or add to existing files)
2. Include your new spec file in `SpecRunner.html`
3. Write tests using the Jasmine syntax
4. Run the tests to verify functionality

When adding tests for new features, ensure you cover:
- Basic functionality
- Integration with existing components
- Error handling
- Performance considerations (where relevant)

Sources: [test/jasmine/SpecRunner.html:17-18]()

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build/vis.js](build/vis.js)

</details>



## Purpose and Overview

This document describes the visualization utilities provided by ConvNetJS for monitoring and analyzing neural network training. The visualization tools allow developers to track metrics like loss and accuracy in real-time through browser-based graphical representations.

The primary focus is on the graphing capabilities in the `cnnvis` module, which enables visual monitoring of training progress. For information about the demo applications that use these visualization tools, see [Demos and Examples](#4).

## Visualization Architecture

The visualization system in ConvNetJS is separate from the core training components and provides a lightweight way to monitor training progress. The system is designed to work with HTML5 Canvas elements for rendering graphs in the browser.

```mermaid
graph TD
    subgraph "ConvNetJS Core"
        Net["Net"]
        Trainer["Trainer"]
        Vol["Vol"]
    end
    
    subgraph "Training Process"
        TrainLoop["Training Loop"]
        Metrics["Performance Metrics"]
    end
    
    subgraph "Visualization"
        CNNVIS["cnnvis Module"]
        Graph["Graph Class"]
        MultiGraph["MultiGraph Class"]
        Canvas["HTML Canvas"]
    end
    
    Net --> TrainLoop
    Trainer --> TrainLoop
    Vol --> TrainLoop
    
    TrainLoop --> Metrics
    Metrics --> CNNVIS
    
    CNNVIS --> Graph
    CNNVIS --> MultiGraph
    
    Graph --> Canvas
    MultiGraph --> Canvas
```

Sources: [build/vis.js:2-193]()

## Visualization Components

ConvNetJS provides two main visualization classes:

1. **Graph**: For tracking a single metric over time
2. **MultiGraph**: For comparing multiple metrics simultaneously

### Graph Class

The `Graph` class provides functionality for visualizing a single metric (such as loss or accuracy) over training iterations.

#### Key Features:
- Auto-scaling y-axis as values change
- Configurable step horizon (x-axis range)
- Canvas-based rendering for browser integration

#### API:

```javascript
// Constructor
var graph = new cnnvis.Graph({
  step_horizon: 1000 // optional, default is 1000
});

// Add a data point
graph.add(step, value);

// Render on canvas
graph.drawSelf(canvasElement);
```

The `Graph` class maintains an internal array of points and automatically adjusts the y-axis scale when new points are added. The rendering process draws gridlines, axis labels, and the data curve.

Sources: [build/vis.js:5-81]()

### MultiGraph Class

The `MultiGraph` class extends the concept of `Graph` to support multiple lines on the same graph. This is valuable for comparing different metrics such as training vs. validation loss or comparing different models.

#### Key Features:
- Support for multiple data series
- Automatic legend generation
- Optional forced min/max y-axis values
- Same canvas-based rendering as Graph

#### API:

```javascript
// Constructor
var multiGraph = new cnnvis.MultiGraph(
  ['training', 'validation'], // legend entries
  {
    step_horizon: 1000, // optional, default is 1000
    maxy: 1.0, // optional, force maximum y value
    miny: 0.0  // optional, force minimum y value
  }
);

// Add multiple data points for one step
multiGraph.add(step, [trainingValue, validationValue]);

// Render on canvas
multiGraph.drawSelf(canvasElement);
```

Sources: [build/vis.js:85-186]()

## Comparison of Graph Classes

| Feature | Graph | MultiGraph |
|---------|-------|------------|
| Purpose | Single metric visualization | Multiple metrics comparison |
| Constructor | `new Graph(options)` | `new MultiGraph(legend, options)` |
| Data Points | Single value per step | Array of values per step |
| Legend | None | Automatic based on legend array |
| Y-axis | Auto-scaling | Auto-scaling with optional forced bounds |
| Step Horizon | Configurable, auto-expanding | Configurable, auto-expanding |

Sources: [build/vis.js:5-186]()

## Visualization Data Flow

The following diagram illustrates how data flows through the visualization system during training:

```mermaid
flowchart LR
    subgraph "Training"
        TrainLoop["Training Loop"]
        Metrics["Loss/Accuracy Metrics"]
    end
    
    subgraph "Visualization Process"
        Add["add(step, y) Method"]
        Points["Internal Points Array"]
        Scale["Auto-scaling Logic"]
        Draw["drawSelf(canvas) Method"]
    end
    
    subgraph "Rendering"
        Canvas["HTML Canvas"]
        Grid["Grid & Labels"]
        Curve["Data Curve"]
        Legend["Legend (MultiGraph)"]
    end
    
    TrainLoop --> Metrics
    Metrics --> Add
    
    Add --> Points
    Add --> Scale
    Points --> Draw
    Scale --> Draw
    
    Draw --> Grid
    Draw --> Curve
    Draw --> Legend
    
    Grid --> Canvas
    Curve --> Canvas
    Legend --> Canvas
```

Sources: [build/vis.js:17-80](), [build/vis.js:104-184]()

## Integration with Training Process

These visualization tools are typically integrated into the training workflow as follows:

1. Initialize a `Graph` or `MultiGraph` instance
2. Create a canvas element for rendering
3. In the training callback, call `add()` with the current step and metric value(s)
4. Periodically call `drawSelf()` to update the visualization

### Example Usage Pattern

```javascript
// Set up graph for loss tracking
var lossGraph = new cnnvis.Graph();
var lossCanvas = document.getElementById('loss_canvas');

// Training loop
function train() {
  // Perform training step
  var stats = trainer.train(x, y);
  
  // Update visualization
  lossGraph.add(iteration, stats.loss);
  lossGraph.drawSelf(lossCanvas);
  
  // Continue training
  iteration++;
  if (iteration < max_iterations) {
    setTimeout(train, 0); // Non-blocking loop
  }
}
```

## Implementation Details

### Canvas Rendering System

Both visualization classes use the HTML5 Canvas API for rendering. The rendering process includes:

1. Setting up the canvas context
2. Drawing guidelines and axis labels
3. Plotting the data points
4. Adding a legend (for MultiGraph)

The plotting uses a coordinate transformation function to map data values to canvas coordinates:

```javascript
// From Graph.drawSelf and MultiGraph.drawSelf
var t = function(x, y, s) {
  var tx = x / s.step_horizon * (W-pad*2) + pad;
  var ty = H - ((y-s.miny) / (s.maxy-s.miny) * (H-pad*2) + pad);
  return {tx:tx, ty:ty}
}
```

Sources: [build/vis.js:64-68](), [build/vis.js:166-170]()

### Auto-Scaling Logic

The auto-scaling logic adjusts the y-axis range as new values are added:

```javascript
// From Graph.add
if(y > this.maxy*0.99) this.maxy = y*1.05;
if(y < this.miny*1.01) this.miny = y*0.95;
```

This ensures that the graph always displays the full range of values with a small buffer for visibility.

Sources: [build/vis.js:20-21](), [build/vis.js:110-112]()

## Cross-Module Integration

The visualization tools are independent of the core ConvNetJS modules but are designed to work seamlessly with them. The `cnnvis` module can be imported separately and used with any application that generates step-based metrics.

The module uses the Universal Module Definition pattern to ensure compatibility with different JavaScript environments:

```javascript
})(typeof module != 'undefined' && module.exports);  // add exports to module.exports if in node.js
```

Sources: [build/vis.js:193]()

## Conclusion

The visualization tools in ConvNetJS provide essential capabilities for monitoring neural network training through browser-based graphical representations. The `Graph` and `MultiGraph` classes offer flexible options for tracking single or multiple metrics over time, helping developers understand and debug their neural network models.