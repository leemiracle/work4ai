<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · page 2 Core Components · fetched 2026-11-19 -->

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

