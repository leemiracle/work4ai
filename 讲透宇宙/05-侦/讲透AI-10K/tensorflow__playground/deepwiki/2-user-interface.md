<!-- source: DeepWiki mcp.deepwiki.com · repo tensorflow/playground · page 2 User Interface · fetched 2026-11-19 -->

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analytics.js](analytics.js)
- [index.html](index.html)
- [styles.css](styles.css)

</details>



This page provides an overview of the TensorFlow Playground's user interface, explaining the main UI components and how users interact with them. This document focuses on the visual and interactive elements of the application rather than the underlying neural network implementation, which is covered in [Neural Network Implementation](#3.1).

## Overview of the UI Structure

The TensorFlow Playground UI is designed to provide an interactive, visual experience for experimenting with neural networks. The interface is organized into distinct sections that allow users to configure, visualize, and understand neural network behavior.

```mermaid
flowchart TD
    subgraph "TensorFlow Playground UI"
        header["Header"]
        topControls["Top Controls"]
        mainContent["Main Content Area"]
        article["Article Section"]
        footer["Footer"]
    end
    
    subgraph "Top Controls Breakdown"
        timeline["Timeline Controls"]
        learningRate["Learning Rate"]
        activation["Activation Function"]
        regularization["Regularization"]
        problemType["Problem Type"]
    end
    
    subgraph "Main Content Breakdown"
        dataColumn["Data Column"]
        featuresColumn["Features Column"]
        hiddenLayersColumn["Hidden Layers Column"]
        outputColumn["Output Column"]
    end
    
    header --> topControls
    topControls --> mainContent
    mainContent --> article
    article --> footer
    
    topControls --- timeline
    topControls --- learningRate
    topControls --- activation
    topControls --- regularization
    topControls --- problemType
    
    mainContent --- dataColumn
    mainContent --- featuresColumn
    mainContent --- hiddenLayersColumn
    mainContent --- outputColumn
```

Sources: [index.html:52-396]()

## UI Components

### Header

The header section contains the title of the application and establishes the purpose of the playground: "Tinker With a Neural Network Right Here in Your Browser. Don't Worry, You Can't Break It. We Promise."

Sources: [index.html:52-54]()

### Top Controls

The top controls section is a horizontal bar that contains controls for configuring and running the neural network:

1. **Timeline Controls**:
   - Reset button - Resets the network to its initial state
   - Play/Pause button - Starts or pauses the training process
   - Step button - Advances the training by one epoch

2. **Learning Rate**: Dropdown to select the learning rate (from 0.00001 to 10)

3. **Activation**: Dropdown to select the activation function (ReLU, Tanh, Sigmoid, Linear)

4. **Regularization**: Dropdown to select regularization method (None, L1, L2)

5. **Regularization Rate**: Dropdown to select the regularization strength

6. **Problem Type**: Dropdown to select between classification and regression

This section is implemented as a container with flexbox layout that evenly distributes the controls.

Sources: [index.html:57-141](), [styles.css:232-352]()

```mermaid
flowchart LR
    subgraph "topControls["Top Controls Section"]"
        timeline["Timeline Controls"]
        epoch["Epoch Counter"]
        learningRate["Learning Rate Selector"]
        activation["Activation Function Selector"]
        regularization["Regularization Selector"]
        regRate["Regularization Rate Selector"]
        problemType["Problem Type Selector"]
    end
    
    timeline --> |"Play/Pause"| playEvent[["Training Loop Toggle"]]
    timeline --> |"Reset"| resetEvent[["Network Reset"]]
    timeline --> |"Step"| stepEvent[["Single Epoch"]]
    
    learningRate --> paramUpdate[["Parameter Update"]]
    activation --> paramUpdate
    regularization --> paramUpdate
    regRate --> paramUpdate
    problemType --> paramUpdate
    
    classDef controls fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class topControls,timeline,learningRate,activation,regularization,regRate,problemType controls;
```

Sources: [index.html:57-141]()

### Main Content Area

The main content area is divided into four columns, each with a specific purpose:

#### 1. Data Column

The Data Column allows users to select and configure the dataset:

- Dataset selection thumbnails for different classification and regression problems
- Training to test data ratio slider
- Noise slider to add random noise to the data
- Batch size slider to control how many examples are processed in each training step
- Regenerate button to create a new dataset with the current settings

Sources: [index.html:147-197](), [styles.css:482-585]()

#### 2. Features Column

The Features Column visualizes the input features and displays the neural network:

- Network visualization showing nodes (neurons) and links (weights)
- Interactive elements for exploring the network
- Hover functionality to see details of weights and biases

Sources: [index.html:200-242](), [styles.css:588-741]()

#### 3. Hidden Layers Column

The Hidden Layers Column controls the structure of the hidden layers:

- Add/remove layer buttons
- Display of the current number of layers
- Visual bracket to group the hidden layers

Sources: [index.html:246-260](), [styles.css:744-781]()

#### 4. Output Column

The Output Column shows the results and performance of the neural network:

- Test and training loss metrics
- Line chart showing the loss over time
- Heatmap visualization showing the decision boundary
- Color scale to interpret the visualization
- Options to show test data and discretize output

Sources: [index.html:263-309](), [styles.css:784-836]()

```mermaid
flowchart LR
    subgraph "mainPart["Main Content Area"]"
        subgraph "dataColumn["Data Column"]"
            datasetList["Dataset List"]
            dataControls["Data Controls"]
            percTrainData["Train/Test Ratio"]
            noise["Noise Level"]
            batchSize["Batch Size"]
            regenButton["Regenerate Button"]
        end
        
        subgraph "featuresColumn["Features Column"]"
            network["Network Visualization"]
            hovercard["Weight/Bias Hovercard"]
        end
        
        subgraph "hiddenLayersColumn["Hidden Layers Column"]"
            layerControls["Add/Remove Layers"]
            numLayers["Layer Count Display"]
            bracket["Layer Bracket"]
        end
        
        subgraph "outputColumn["Output Column"]"
            metrics["Loss Metrics"]
            linechart["Loss Chart"]
            heatmap["Decision Boundary"]
            colorScale["Color Scale"]
            testDataToggle["Show Test Data"]
            discretizeToggle["Discretize Output"]
        end
    end
    
    dataColumn --> featuresColumn
    featuresColumn --> hiddenLayersColumn
    hiddenLayersColumn --> outputColumn
    
    classDef columns fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class dataColumn,featuresColumn,hiddenLayersColumn,outputColumn columns;
```

Sources: [index.html:144-311]()

## Neural Network Visualization

The neural network visualization is a key component of the TensorFlow Playground UI. It provides a visual representation of the neural network architecture and allows users to see how the network processes inputs and generates outputs.

```mermaid
flowchart LR
    subgraph "networkVisualization["Neural Network Visualization"]"
        svgContainer["SVG Container"]
        defs["Marker Definitions"]
        nodes["Neuron Nodes"]
        links["Weight Links"]
        hovercard["Hovercard"]
        callouts["UI Callouts"]
    end
    
    svgContainer --> defs
    svgContainer --> nodes
    svgContainer --> links
    
    nodes --> |"Mouse hover"| hovercard
    links --> |"Mouse hover"| hovercard
    
    classDef network fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class networkVisualization,svgContainer,nodes,links,hovercard network;
```

Sources: [index.html:203-241]()

The network visualization consists of:

1. **SVG Container**: An SVG element that holds all the visualization components
2. **Nodes**: Visual representations of neurons in the network
3. **Links**: Lines connecting nodes, representing weights
4. **Hovercard**: A popup that shows detailed information when hovering over elements
5. **Callouts**: Explanatory elements that help users understand the visualization

The visualization is interactive, allowing users to:
- See the activity of each neuron (represented by color and size)
- View the weights between neurons (represented by line thickness and color)
- Edit weights and biases by clicking on them
- Hover over elements to see more details

Sources: [index.html:203-241](), [styles.css:642-741]()

## UI Interaction Flow

The TensorFlow Playground UI is designed to facilitate a cyclical interaction pattern where users configure the network, observe training, and then refine their approach.

```mermaid
flowchart TD
    userConfig["User Configuration"]
    dataSelection["Dataset Selection"]
    networkParams["Network Parameters"]
    training["Training Process"]
    visualization["Visualization"]
    analysis["User Analysis"]
    
    userConfig --> dataSelection
    dataSelection --> networkParams
    networkParams --> training
    training --> visualization
    visualization --> analysis
    analysis --> userConfig
    
    classDef interaction fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class userConfig,dataSelection,networkParams,training,visualization,analysis interaction;
```

The typical interaction flow includes:

1. **Dataset Selection**: User selects a dataset from the thumbnails in the Data Column
2. **Data Configuration**: User adjusts noise, train/test ratio, and batch size
3. **Network Configuration**: User sets learning rate, activation function, regularization, and hidden layer structure
4. **Training Initiation**: User clicks the play button to start training
5. **Observation**: User watches how the network learns through visualizations
6. **Analysis**: User examines the heatmap and loss metrics to evaluate performance
7. **Refinement**: User adjusts parameters based on observations and restarts training

This cyclical process allows for interactive experimentation and learning about neural networks.

Sources: [index.html:57-311]()

## Additional UI Elements

### Article Section

Below the main interactive area, there's an article section that provides educational content about neural networks, explaining:

- What neural networks are
- How to use and repurpose the playground
- What the colors in the visualization mean
- Technical information about the implementation

This section provides context and educational material to help users understand the concepts demonstrated in the playground.

Sources: [index.html:322-361]()

### Footer

The footer contains:
- TensorFlow logo
- Link to the GitHub repository

Sources: [index.html:364-396](), [styles.css:874-906]()

## Responsive Design

The UI includes responsive design elements that adapt to different screen sizes:

- Flexible layout with percentage-based widths
- Media queries for different screen sizes
- Different layouts for smaller screens

For example, the header text displays differently on larger screens, showing additional text when there's enough space.

Sources: [styles.css:69-80](), [styles.css:206-229]()

## Summary

The TensorFlow Playground user interface is designed to provide an intuitive, interactive experience for experimenting with neural networks. The UI combines configurable controls with real-time visualizations, allowing users to see how changes to network architecture and hyperparameters affect learning and performance. The layout is structured to guide the user through the machine learning process, from data selection to model evaluation, while providing educational content to enhance understanding.

---

