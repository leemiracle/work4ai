<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/playground · page 3 Core Functionality · fetched 2026-11-19 -->

# Core Functionality

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nn.ts](src/nn.ts)
- [src/playground.ts](src/playground.ts)

</details>



This document provides an overview of the core components that power the TensorFlow Playground. It covers the fundamental architecture, neural network implementation, training process, and how these components interact to create an interactive neural network visualization.

For detailed explanations of specific components, see:
- [Neural Network Implementation](#3.1)
- [Dataset Generation](#3.2)
- [State Management](#3.3)
- [Training Process](#3.4)

## System Architecture

The TensorFlow Playground is built around a core set of components that work together to provide an interactive neural network playground. The following diagram illustrates the high-level architecture:

```mermaid
flowchart TD
    subgraph "Core Components"
        NN["Neural Network Engine (nn.ts)"]
        State["State Management (state.ts)"]
        TP["Training Process"]
    end
    
    subgraph "Data Handling"
        Dataset["Dataset Generation"]
        Input["Input Construction"]
    end
    
    subgraph "Visualization"
        HeatMap["HeatMap Visualization"]
        Network["Network Visualization"]
        LineChart["Loss LineChart"]
    end
    
    User(["User"]) --> |"Interacts with"| UI["User Interface"]
    UI --> |"Updates"| State
    State --> |"Configures"| NN
    State --> |"Configures"| Dataset
    
    Dataset --> |"Provides data"| TP
    NN --> |"Used by"| TP
    TP --> |"Updates"| NN
    TP --> |"Reports metrics"| Visualization
    
    Input --> |"Feeds"| NN
    
    NN --> |"Visualized by"| Network
    NN --> |"Decision boundary"| HeatMap
    TP --> |"Loss history"| LineChart
    
    Visualization --> UI
```

Sources: [src/playground.ts:16-30](), [src/nn.ts:16-20]()

## Neural Network Engine

The neural network engine is the central component that implements the neural network functionality. It is defined in `nn.ts` and consists of classes for nodes, links, and functions for network operations.

### Network Structure

```mermaid
classDiagram
    class Node {
        +id: string
        +inputLinks: Link[]
        +outputs: Link[]
        +bias: number
        +totalInput: number
        +output: number
        +activation: ActivationFunction
        +updateOutput(): number
    }
    
    class Link {
        +id: string
        +source: Node
        +dest: Node
        +weight: number
        +isDead: boolean
        +regularization: RegularizationFunction
    }
    
    class ActivationFunction {
        <<interface>>
        +output(input: number): number
        +der(input: number): number
    }
    
    class ErrorFunction {
        <<interface>>
        +error(output: number, target: number): number
        +der(output: number, target: number): number
    }
    
    class RegularizationFunction {
        <<interface>>
        +output(weight: number): number
        +der(weight: number): number
    }
    
    Node "1" -- "many" Link : has-inputs
    Node "1" -- "many" Link : has-outputs
    Link "1" -- "1" Node : source
    Link "1" -- "1" Node : dest
    Node -- ActivationFunction : uses
    Link -- RegularizationFunction : uses
```

Sources: [src/nn.ts:21-70](), [src/nn.ts:75-149](), [src/nn.ts:157-189]()

### Key Neural Network Functions

The neural network engine provides several key functions for creating and operating neural networks:

| Function | Description |
|----------|-------------|
| `buildNetwork` | Creates a neural network with the specified shape, activation functions, and regularization |
| `forwardProp` | Performs forward propagation through the network, calculating outputs for all nodes |
| `backProp` | Performs back propagation to calculate error derivatives with respect to each parameter |
| `updateWeights` | Updates weights and biases based on accumulated error derivatives |
| `forEachNode` | Helper function to iterate over all nodes in the network |
| `getOutputNode` | Helper function to get the output node of the network |

Sources: [src/nn.ts:204-241](), [src/nn.ts:253-273](), [src/nn.ts:282-329](), [src/nn.ts:335-376](), [src/nn.ts:379-395]()

### Network Construction and Initialization

Networks are constructed using the `buildNetwork` function, which creates a multi-layer neural network with the specified shape and properties:

```mermaid
flowchart LR
    subgraph "Network Initialization"
        direction TB
        buildNetwork["buildNetwork()"]
        shape["networkShape[]"]
        activation["activation functions"]
        regularization["regularization function"]
        inputIds["input node IDs"]
        
        buildNetwork --> |"for each layer"| createNodes["Create nodes"]
        createNodes --> |"for each node"| nodeInstance["new Node()"]
        createNodes --> |"if not input layer"| createLinks["Create links to previous layer"]
        createLinks --> |"for each connection"| linkInstance["new Link()"]
    end
```

Sources: [src/nn.ts:204-241]()

## Training Process

The training process is orchestrated by the main controller in `playground.ts`. It handles the training loop, data provision, and coordination between the UI and the neural network engine.

### Training Loop

```mermaid
flowchart TD
    subgraph "Training Process"
        player["Player (controls training)"]
        trainData["Training Data"]
        nn["Neural Network"]
        oneStep["oneStep()"]
        
        player --> |"Starts/pauses"| loop["Training Loop"]
        loop --> oneStep
        
        oneStep --> |"For each data point"| forwardProp["forwardProp()"]
        trainData --> |"Provides input"| forwardProp
        forwardProp --> backProp["backProp()"]
        backProp --> |"Every batchSize points"| updateWeights["updateWeights()"]
        
        oneStep --> getLoss["getLoss()"]
        getLoss --> |"Updates"| UI["Update UI"]
    end
```

Sources: [src/playground.ts:93-142](), [src/playground.ts:909-923](), [src/nn.ts:253-273](), [src/nn.ts:282-329](), [src/nn.ts:335-376]()

The training process is implemented in the `oneStep` function, which:
1. Forwards each training example through the network
2. Performs backpropagation to calculate error derivatives
3. Updates weights after processing every batch
4. Calculates training and test loss
5. Updates the UI with the new network state

Sources: [src/playground.ts:909-923]()

### Input Processing and Loss Calculation

The input processing system converts 2D data points into network inputs using input features:

```mermaid
flowchart LR
    subgraph "Input Processing"
        dataPoint["Data Point (x,y)"]
        constructInput["constructInput()"]
        inputFeatures["Input Features (INPUTS object)"]
        
        dataPoint --> constructInput
        inputFeatures --> |"Applied to data point"| constructInput
        constructInput --> |"Returns input array"| nnInput["Neural Network Input"]
        
        nnInput --> forwardProp["forwardProp()"]
        forwardProp --> output["Network Output"]
        
        output --> |"Compared with target"| getLoss["getLoss()"]
        target["Target Label"] --> getLoss
    end
```

Sources: [src/playground.ts:65-73](), [src/playground.ts:899-907](), [src/playground.ts:841-849]()

The system defines a set of input features that can be used to transform 2D data points:

| Feature | Function | Label |
|---------|----------|-------|
| x | (x, y) => x | X₁ |
| y | (x, y) => y | X₂ |
| xSquared | (x, y) => x * x | X₁² |
| ySquared | (x, y) => y * y | X₂² |
| xTimesY | (x, y) => x * y | X₁X₂ |
| sinX | (x, y) => Math.sin(x) | sin(X₁) |
| sinY | (x, y) => Math.sin(y) | sin(X₂) |

Sources: [src/playground.ts:65-73]()

## State Management and Configuration

The system maintains application state through a centralized `State` object that controls the network configuration, dataset settings, and UI parameters.

```mermaid
flowchart TD
    subgraph "State Management"
        State["State object"]
        
        subgraph "Network Configuration"
            networkShape["Network Shape"]
            activation["Activation Function"]
            regularization["Regularization"]
            learningRate["Learning Rate"]
        end
        
        subgraph "Dataset Configuration"
            dataset["Classification Dataset"]
            regDataset["Regression Dataset"]
            noise["Noise Level"]
            percTrainData["% Training Data"]
        end
        
        subgraph "UI Configuration"
            problem["Problem Type"]
            discretize["Discretize Output"]
            showTestData["Show Test Data"]
            batchSize["Batch Size"]
        end
        
        State --> networkShape
        State --> activation
        State --> regularization
        State --> learningRate
        State --> dataset
        State --> regDataset
        State --> noise
        State --> percTrainData
        State --> problem
        State --> discretize
        State --> showTestData
        State --> batchSize
    end
    
    State --> |"Deserialize from URL"| URL["Browser URL"]
    State --> |"Serialize to URL"| URL
    State --> |"Configures"| Network["Neural Network"]
    State --> |"Configures"| DataGen["Data Generation"]
```

Sources: [src/playground.ts:19-27](), [src/playground.ts:144](), [src/playground.ts:942]()

The state is serialized into the URL parameters, allowing network configurations to be shared and restored. Key operations include:
- `deserializeState()` - Loads state from URL parameters
- `serialize()` - Saves current state to URL parameters
- `getHiddenProps()` - Gets list of properties to hide in the UI

Sources: [src/playground.ts:144](), [src/playground.ts:942]()

## Network Visualization and Decision Boundary

The system visualizes the neural network structure and its decision boundary:

```mermaid
flowchart TD
    subgraph "Visualization System"
        network["Network Structure"]
        heatmap["Decision Boundary Heatmap"]
        lineChart["Loss Chart"]
        
        drawNetwork["drawNetwork()"]
        updateDecisionBoundary["updateDecisionBoundary()"]
        updateUI["updateUI()"]
        
        drawNetwork --> |"Creates"| network
        updateDecisionBoundary --> |"Computes boundaries for"| heatmap
        updateUI --> |"Updates"| lineChart
        updateUI --> |"Calls"| updateWeightsUI["updateWeightsUI()"]
        updateUI --> |"Calls"| updateBiasesUI["updateBiasesUI()"]
        updateUI --> |"Calls"| updateDecisionBoundary
    end
    
    Node["Neural Network Nodes"] --> drawNetwork
    Link["Neural Network Links"] --> drawNetwork
    Network["Neural Network"] --> updateDecisionBoundary
    lossValues["Loss Values"] --> lineChart
```

Sources: [src/playground.ts:538-655](), [src/playground.ts:796-838](), [src/playground.ts:851-887]()

The decision boundary visualization works by sampling a grid of points and computing the network's output for each point:

1. For each point on a fixed grid, construct input features
2. Forward propagate through the network
3. Store the output value for each node in the network
4. Visualize these values as a heatmap

Sources: [src/playground.ts:796-838]()

## Integration with User Interface

The core components integrate with the user interface through a set of event handlers and update functions.

```mermaid
flowchart TD
    subgraph "User Interface Integration"
        ui["UI Controls"]
        eventHandlers["Event Handlers"]
        player["Player Controller"]
        
        ui --> |"trigger"| eventHandlers
        eventHandlers --> |"modify"| state["State"]
        eventHandlers --> |"control"| player
        
        player --> |"starts/stops"| training["Training Loop"]
        training --> |"updates"| network["Neural Network"]
        network --> |"visualized by"| visualization["Visualizations"]
        visualization --> |"displayed in"| ui
    end
```

Sources: [src/playground.ts:178-324](), [src/playground.ts:93-142]()

Key UI interactions include:
- Network modification (adding/removing layers, changing neurons)
- Training control (play/pause, step, reset)
- Parameter adjustment (learning rate, activation, regularization)
- Dataset selection and generation

All of these interactions flow through the state management system, which then triggers updates to the neural network and visualizations.

Sources: [src/playground.ts:178-324]()

## Summary

The core functionality of TensorFlow Playground consists of:
1. A neural network engine that implements forward propagation, back propagation, and weight updates
2. A training process that orchestrates the training loop
3. A state management system that maintains configuration
4. A visualization system that displays the network and its decision boundary

These components work together to provide an interactive, educational tool for exploring neural networks.

---

