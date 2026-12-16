# Page: TensorFlow Playground Overview

# TensorFlow Playground Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [analytics.js](analytics.js)
- [index.html](index.html)

</details>



TensorFlow Playground is an interactive web-based visualization tool that allows users to experiment with neural networks directly in their browsers. This document provides a comprehensive overview of the system, its architecture, and key components. For detailed information about specific aspects of the system, refer to related pages like [User Interface](#2), [Core Functionality](#3), or [Neural Network Implementation](#3.1).

## Purpose and Goals

TensorFlow Playground is designed to:

1. Make neural networks more accessible to beginners
2. Provide an interactive environment for experimentation
3. Visually demonstrate how neural networks learn
4. Show the impact of different parameters and configurations on learning

Sources: [index.html:324-326](), [README.md:3-5]()

## System Architecture

TensorFlow Playground follows a client-side architecture where all neural network processing happens directly in the browser using JavaScript/TypeScript.

### High-Level Architecture

```mermaid
graph TD
    subgraph "User Interface Components"
        UI["Web UI"] --> |"User Interactions"| Controls["Controls"]
        UI --> |"Displays"| Visualizations["Visualizations"]
        Controls --> |"Changes"| Parameters["Network Parameters"]
        Controls --> |"Manages"| TrainingControl["Training Controls"]
        Visualizations --> |"Shows"| NetworkVis["Network Visualization"]
        Visualizations --> |"Displays"| Heatmap["Decision Boundary"]
        Visualizations --> |"Tracks"| LineChart["Loss Chart"]
    end
    
    subgraph "Core Components"
        State["State Management"] --> |"Configures"| NeuralNetwork["Neural Network"]
        DatasetGenerator["Dataset Generator"] --> |"Provides Training Data"| NeuralNetwork
        NeuralNetwork --> |"Produces"| TrainingResults["Training Results"]
        TrainingResults --> |"Updates"| Visualizations
    end
    
    UI <--> |"Updates/Reads"| State
    Parameters --> |"Configures"| State
    TrainingControl --> |"Controls"| NeuralNetwork
```

Sources: [index.html:56-141](), [index.html:142-311]()

## Core Components

### Neural Network System

The playground implements a small, focused neural network library specifically built for educational purposes.

```mermaid
graph LR
    subgraph "Neural Network Components"
        NN["nn.ts"] --> Node["Neuron Nodes"]
        NN --> Link["Node Connections"]
        NN --> FwdProp["Forward Propagation"]
        NN --> BackProp["Backward Propagation"]
        NN --> Weights["Weight Management"]
    end
    
    subgraph "Training Process"
        Dataset["dataset.ts"] --> |"Generates"| TrainingData["Training Data"]
        TrainingData --> |"Feeds"| FwdProp
        FwdProp --> |"Produces"| Prediction["Predictions"]
        Prediction --> |"Compared with"| Labels["Actual Labels"]
        Labels --> |"Calculate"| Loss["Loss"]
        Loss --> |"Triggers"| BackProp
        BackProp --> |"Updates"| Weights
    end
    
    subgraph "User Control Parameters"
        LearningRate["Learning Rate"] --> |"Affects"| BackProp
        Activation["Activation Function"] --> |"Defines"| Node
        Regularization["Regularization"] --> |"Constrains"| Weights
        LayerSize["Layer Size"] --> |"Determines"| Network["Network Topology"]
    end
```

Sources: [index.html:75-139](), [index.html:345-348]()

### Dataset Generation

The playground offers several predefined datasets for both classification and regression problems, allowing users to test neural networks against various data distributions.

#### Available Datasets:
| Type | Datasets |
|------|----------|
| Classification | Circle, XOR, Gaussian, Spiral |
| Regression | Plane, Multi-gaussian |

Sources: [index.html:151-172]()

## User Interface 

The interface is organized into four main columns:

1. **Data Column**: For dataset selection and configuration
2. **Features Column**: For visualizing inputs and feature selection
3. **Hidden Layers Column**: For configuring network architecture
4. **Output Column**: For displaying results and performance metrics

```mermaid
graph TD
    subgraph "Main Interface Sections"
        TopControls["Top Controls"] --> |"Contains"| PlaybackControls["Playback Controls"]
        TopControls --> |"Contains"| Parameters["Network Parameters"]
        
        MainContent["Main Content Area"] --> |"Contains"| DataColumn["Data Column"]
        MainContent --> |"Contains"| FeaturesColumn["Features Column"]
        MainContent --> |"Contains"| HiddenLayersColumn["Hidden Layers Column"]
        MainContent --> |"Contains"| OutputColumn["Output Column"]
    end
    
    subgraph "User Interaction Flow"
        User["User"] --> |"Selects"| Dataset["Dataset"]
        User --> |"Configures"| NetworkParams["Network Parameters"]
        User --> |"Controls"| Training["Training Process"]
        
        Dataset --> |"Updates"| Visualization["Visualizations"]
        NetworkParams --> |"Updates"| NetworkStructure["Network Structure"]
        Training --> |"Updates"| Performance["Performance Metrics"]
        
        Performance --> |"Viewed by"| User
        Visualization --> |"Viewed by"| User
        NetworkStructure --> |"Viewed by"| User
    end
```

Sources: [index.html:56-141](), [index.html:142-311]()

### Controls and Parameters

The playground offers various controls for adjusting the neural network and training process:

| Parameter Type | Available Options |
|----------------|-------------------|
| Learning Rate | Values from 0.00001 to 10 |
| Activation Function | ReLU, Tanh, Sigmoid, Linear |
| Regularization | None, L1, L2 |
| Regularization Rate | Values from 0 to 10 |
| Problem Type | Classification, Regression |
| Dataset Noise | 0% to 50% |
| Batch Size | 1 to 30 |
| Train/Test Ratio | 10% to 90% |

Sources: [index.html:75-139](), [index.html:175-196]()

## Visualization Components

### Neural Network Visualization

The central network visualization shows:
- Input features (left)
- Hidden layers (middle)
- Output layer (right)
- Connections between nodes with weights represented by line thickness
- Node activations shown through color intensity

Sources: [index.html:200-242]()

### Heatmap Decision Boundary

A color-coded visualization showing how the network classifies the input space:
- Blue/orange background showing decision regions
- Color intensity indicating prediction confidence
- Data points shown as dots with their true label colors

Sources: [index.html:276](), [index.html:336-341]()

### Loss Chart

Tracks training and test loss over time, allowing users to monitor convergence and potential overfitting.

Sources: [index.html:264-275]()

## Technical Implementation

TensorFlow Playground is built with:
- TypeScript for main application logic
- D3.js for visualizations
- HTML/CSS for layout and styling

The application runs entirely client-side with no server dependencies, making it easily accessible through any modern web browser.

### State Management

The application manages state by:
1. Storing all parameters in a central state object
2. Serializing state to URL parameters for sharing configurations
3. Updating visualizations reactively when state changes

Sources: [index.html:324-361](), [README.md:3-4]()

## Educational Value

TensorFlow Playground serves as a powerful educational tool by:
- Making abstract neural network concepts tangible through visualization
- Allowing immediate feedback when changing parameters
- Demonstrating key machine learning concepts like:
  - The impact of learning rate
  - Overfitting vs. generalization
  - Feature selection importance
  - Effects of various activation functions
  - Classification vs. regression tasks

Sources: [index.html:322-361]()

## Community Engagement

The project is open source and available on GitHub, allowing for community contributions and improvements. Users are encouraged to report issues, suggest features, or contribute directly to the codebase.

Sources: [index.html:329-332](), [README.md:3-7]()

---

# Page: User Interface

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

# Page: UI Controls

# UI Controls

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analytics.js](analytics.js)
- [index.html](index.html)
- [styles.css](styles.css)

</details>



This page documents the user interface controls of the TensorFlow Playground, explaining their purpose, functionality, and relationships. These controls allow users to interact with and configure the neural network simulation. For information about the visualizations produced by the neural network, see [Visualizations](#2.2).

## Overview of Control Organization

TensorFlow Playground organizes its interface into several distinct control areas that follow the logical flow of machine learning experimentation:

```mermaid
flowchart TD
    subgraph "Top Controls" ["Top Controls"]
        TC["TimelineControls"] --> |controls| Training["Training Process"]
        NP["Network Parameters"] --> |configures| Network["Neural Network"]
    end
    
    subgraph "Main Section" ["Main Section"]
        DC["Data Column"] --> |provides| Input["Input Data"]
        FC["Features Column"] --> |selects| Features["Input Features"]
        HC["Hidden Layers Column"] --> |defines| Architecture["Network Architecture"]
        OC["Output Column"] --> |displays| Results["Training Results"]
    end
    
    Training --> Results
    Network --> Architecture
    Input --> Features
    Features --> Architecture
    Architecture --> Results
```

Sources: [index.html:56-141](), [index.html:143-311]()

## Top Controls

The top controls section contains controls that affect the overall simulation and network parameters.

### Timeline Controls

These controls manage the training process timeline:

```mermaid
flowchart LR
    subgraph "Timeline Controls"
        direction LR
        Reset["Reset Button"] -->|"resets weights"| State["Network State"]
        PlayPause["Play/Pause Button"] -->|"starts/stops"| Training["Training Process"]
        Step["Step Button"] -->|"advances one epoch"| Training
        Epoch["Epoch Counter"] -->|"displays current epoch"| State
    end
```

- **Reset Button**: Resets the network weights and biases to their initial values
- **Play/Pause Button**: Starts or pauses the training process
- **Step Button**: Advances the training by one epoch
- **Epoch Counter**: Displays the current training epoch

Sources: [index.html:59-74](), [styles.css:233-266]()

### Network Parameter Controls

These controls configure the key neural network hyperparameters:

```mermaid
flowchart TD
    subgraph "Network Parameters"
        LR["Learning Rate"] -->|"affects"| Step["Step Size"]
        AF["Activation Function"] -->|"determines"| Nonlinearity["Neuron Nonlinearity"]
        REG["Regularization"] -->|"prevents"| Overfitting["Overfitting"]
        RR["Regularization Rate"] -->|"controls strength of"| REG
        PT["Problem Type"] -->|"switches between"| Mode["Classification/Regression"]
    end
```

1. **Learning Rate**: Determines the step size for weight updates
   - Options range from 0.00001 to 10
   - Higher values may train faster but might overshoot optimal weights
   - Lower values train more slowly but can find more precise solutions

2. **Activation Function**: Defines the non-linearity applied to neuron outputs
   - ReLU (Rectified Linear Unit): max(0, x)
   - Tanh: Maps inputs to range [-1, 1]
   - Sigmoid: Maps inputs to range [0, 1]
   - Linear: No activation function (f(x) = x)

3. **Regularization**: Techniques to prevent overfitting
   - None: No regularization applied
   - L1: Penalizes absolute values of weights
   - L2: Penalizes squared values of weights

4. **Regularization Rate**: Controls the strength of regularization
   - Options range from 0 to 10
   - Higher values impose stronger regularization

5. **Problem Type**: Switches between classification and regression
   - Classification: For categorical outputs
   - Regression: For continuous outputs

Sources: [index.html:75-139](), [styles.css:286-352]()

## Main Section Controls

The main section is divided into four columns, each with dedicated controls for different aspects of the neural network.

### Data Column

Controls in the data column allow users to select and configure the training data:

```mermaid
flowchart TD
    subgraph "Data Column Controls"
        DS["Dataset Selection"] -->|"chooses"| Data["Input Dataset"]
        RT["Train/Test Ratio"] -->|"splits"| Data
        NL["Noise Level"] -->|"adds noise to"| Data
        BS["Batch Size"] -->|"configures"| Training["Training Process"]
        RG["Regenerate Button"] -->|"creates new"| Data
    end
    
    Data -->|"feeds into"| Network["Neural Network"]
```

1. **Dataset Selection**: Visual thumbnails of available datasets
   - Classification datasets: Circle, Exclusive OR (XOR), Gaussian, Spiral
   - Regression datasets: Plane, Multi-gaussian

2. **Training/Test Ratio**: Slider controlling the split between training and test data
   - Range: 10% to 90% 
   - Affects the validation metrics display

3. **Noise**: Slider adding random noise to the data
   - Range: 0 to 50
   - Higher values make the problem more challenging

4. **Batch Size**: Slider controlling how many samples are used in each training step
   - Range: 1 to 30
   - Smaller batches can lead to more stochastic training

5. **Regenerate Button**: Creates a new dataset with the current settings

Sources: [index.html:147-196](), [styles.css:482-585]()

### Features Column

The features column allows selection of input features and visualizes the network:

```mermaid
flowchart TD
    subgraph "Features Column"
        FS["Feature Selection"] -->|"determines"| Inputs["Network Inputs"]
        NV["Network Visualization"] -->|"displays"| Weights["Weights & Activations"]
    end
    
    Inputs -->|"feed into"| Network["Neural Network"]
    Network -->|"updates"| Weights
```

The network visualization allows users to:
- View input features and how they connect to the network
- See activations as colored nodes
- Observe weight values through line thickness
- Hover over connections to see weight values
- Click on weights or biases to edit their values manually

Sources: [index.html:199-242](), [styles.css:587-741]()

### Hidden Layers Column

Controls for adjusting the neural network architecture:

```mermaid
flowchart LR
    subgraph "Hidden Layers Controls"
        Add["Add Layer Button"] -->|"increases"| Depth["Network Depth"]
        Remove["Remove Layer Button"] -->|"decreases"| Depth
        Count["Layer Counter"] -->|"displays"| Depth
    end
```

The hidden layers section allows users to:
- Add layers to make the network deeper (more complex)
- Remove layers to make the network simpler
- View the current number of hidden layers

For each hidden layer, users can adjust the number of neurons, making the network wider or narrower.

Sources: [index.html:246-260](), [styles.css:743-782]()

### Output Column

Controls and visualizations for monitoring training progress:

```mermaid
flowchart TD
    subgraph "Output Controls"
        TL["Test Loss"] -->|"displays"| Performance["Test Performance"]
        TP["Training Loss"] -->|"displays"| TrainPerf["Training Performance"]
        LC["Line Chart"] -->|"plots"| LossHistory["Loss Over Time"]
        HM["Heatmap"] -->|"visualizes"| Decision["Decision Boundary"]
        TD["Show Test Data"] -->|"toggles"| TestPoints["Test Data Points"]
        DO["Discretize Output"] -->|"toggles"| OutputStyle["Output Visualization"]
    end
```

1. **Metrics Display**:
   - Test Loss: Loss value on the test dataset
   - Training Loss: Loss value on the training dataset
   - Line Chart: Visualization of loss values over time

2. **Decision Boundary Visualization**:
   - Heatmap showing how the network classifies the input space
   - Color intensity indicates prediction confidence

3. **Visualization Controls**:
   - "Show test data" checkbox: Toggles visibility of test data points
   - "Discretize output" checkbox: Toggles between continuous and discrete output visualization

Sources: [index.html:263-308](), [styles.css:784-836]()

## Control Interactions and State Management

The UI controls interact with the underlying neural network state in the following ways:

```mermaid
flowchart TD
    UI["UI Controls"] -->|"modify"| State["Application State"]
    State -->|"configures"| Network["Neural Network"]
    Network -->|"performs"| Training["Training"]
    Training -->|"updates"| Visualizations["Visualizations"]
    Visualizations -->|"render to"| UI
```

Key interactions include:
- Network parameter controls affecting the training algorithm
- Data controls determining input characteristics
- Architecture controls defining the network structure
- Timeline controls managing the training process

Changes to UI controls trigger immediate updates to the neural network configuration, and in many cases, restart the training process with the new settings.

Sources: [index.html:396-401]()

## Control Element Reference Table

The following table provides a quick reference to all UI control elements:

| Control Category | Control Element | HTML ID | Purpose |
|------------------|----------------|---------|---------|
| Timeline | Reset Button | `reset-button` | Reset network weights |
| Timeline | Play/Pause Button | `play-pause-button` | Start/stop training |
| Timeline | Step Button | `next-step-button` | Advance one epoch |
| Timeline | Epoch Counter | `iter-number` | Display current epoch |
| Parameters | Learning Rate | `learningRate` | Set weight update step size |
| Parameters | Activation | `activations` | Set neuron activation function |
| Parameters | Regularization | `regularizations` | Set regularization type |
| Parameters | Regularization Rate | `regularRate` | Set regularization strength |
| Parameters | Problem Type | `problem` | Switch between classification/regression |
| Data | Dataset Selection | Data thumbnails | Select input dataset |
| Data | Train/Test Ratio | `percTrainData` | Set split between train/test data |
| Data | Noise | `noise` | Add random noise to data |
| Data | Batch Size | `batchSize` | Set samples per training step |
| Data | Regenerate | `data-regen-button` | Create new dataset |
| Hidden Layers | Add Layer | `add-layers` | Add a hidden layer |
| Hidden Layers | Remove Layer | `remove-layers` | Remove a hidden layer |
| Output | Show Test Data | `show-test-data` | Toggle test data visibility |
| Output | Discretize Output | `discretize` | Toggle discrete output display |

Sources: [index.html:56-308]()

---

# Page: Visualizations

# Visualizations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [analytics.js](analytics.js)
- [index.html](index.html)
- [src/heatmap.ts](src/heatmap.ts)
- [src/linechart.ts](src/linechart.ts)

</details>



This document explains the visualization components in the TensorFlow Playground, detailing how they render neural network behavior, decision boundaries, and training metrics. These visualizations make abstract neural network concepts tangible through interactive visual elements.

## Visualization Architecture Overview

The TensorFlow Playground features several key visualization components that work together to provide a comprehensive view of neural network operation:

```mermaid
graph TD
    subgraph "Visualization Components"
        NeuralNetVis["Neural Network Visualization"]
        DecisionBoundary["Decision Boundary Heatmap"]
        LossChart["Loss Line Chart"]
        DataPoints["Data Points Overlay"]
    end
    
    subgraph "Implementation Classes"
        HeatmapClass["HeatMap class\n(heatmap.ts)"]
        LineChartClass["AppendingLineChart class\n(linechart.ts)"]
        NetworkSVG["SVG-based Rendering\n(index.html)"]
    end
    
    subgraph "DOM Elements"
        NetworkContainer["#network"]
        HeatmapContainer["#heatmap"]
        LineChartContainer["#linechart"]
        ColorScale["#colormap"]
    end
    
    NeuralNetVis --> NetworkSVG
    DecisionBoundary --> HeatmapClass
    LossChart --> LineChartClass
    DataPoints --> HeatmapClass
    
    NetworkSVG --> NetworkContainer
    HeatmapClass --> HeatmapContainer
    LineChartClass --> LineChartContainer
```

Sources: [index.html:204-228](), [index.html:274-276](), [src/heatmap.ts:33-136](), [src/linechart.ts:27-74]()

## Neural Network Visualization

The neural network visualization shows the network architecture, weights, and activations in a detailed graphical format.

```mermaid
graph LR
    subgraph "Neural Network Visualization Structure"
        subgraph "Input Features"
            X1["Input x₁"]
            X2["Input x₂"]
        end
        
        subgraph "Hidden Layers"
            H1["Hidden Layer 1"]
            H2["Hidden Layer 2"]
        end
        
        subgraph "Output"
            O["Output"]
        end
        
        X1 --> H1
        X2 --> H1
        H1 --> H2
        H2 --> O
        
        subgraph "Visual Elements"
            Nodes["Nodes\n(Neurons & Biases)"]
            Connections["Connections\n(Weights)"]
            ThicknessWeight["Line Thickness\n(Weight Magnitude)"]
            ColorWeight["Color\n(Weight Sign)"]
        end
    end
```

### Implementation Details

The neural network visualization is implemented using SVG in index.html:

- Nodes are rendered as circles representing neurons
- Lines connecting nodes represent weights
- Line thickness indicates weight magnitude
- Line color indicates weight sign (orange for negative, blue for positive)
- Interactive elements allow for:
  - Hover to see details
  - Click to edit weight/bias values

A hover card provides detailed information about weights and biases when the user hovers over network elements.

Sources: [index.html:204-228](), [index.html:212-215]()

## Decision Boundary Heatmap

The decision boundary heatmap visualizes how the neural network classifies the 2D input space, implemented by the `HeatMap` class in `heatmap.ts`.

```mermaid
classDiagram
    class HeatMap {
        -settings: HeatMapSettings
        -xScale: Scale
        -yScale: Scale
        -numSamples: number
        -color: Scale
        -canvas: Element
        -svg: Element
        +constructor(width, numSamples, xDomain, yDomain, container, settings)
        +updateTestPoints(points: Example2D[])
        +updatePoints(points: Example2D[])
        +updateBackground(data: number[][], discretize: boolean)
        -updateCircles(container, points: Example2D[])
    }
    
    class HeatMapSettings {
        showAxes: boolean
        noSvg: boolean
    }
    
    HeatMap --> HeatMapSettings
```

### Technical Implementation

The heatmap implementation uses a hybrid approach:
1. A canvas element renders the background color gradient (decision boundary)
2. An SVG overlay displays data points as circles

The key rendering process happens in the `updateBackground` method:
1. Takes a 2D array of network outputs
2. Maps each value to a color using a quantized scale
3. Renders to canvas using pixel-by-pixel color assignment
4. Optionally discretizes values to show sharp decision boundaries

Data points are managed by the `updatePoints` and `updateTestPoints` methods, which use D3 selections to efficiently add, update, and remove SVG circles.

Sources: [src/heatmap.ts:33-136](), [src/heatmap.ts:152-180](), [src/heatmap.ts:182-207]()

## Loss Chart

The loss chart displays training and test loss over time, implemented by the `AppendingLineChart` class in `linechart.ts`.

```mermaid
classDiagram
    class AppendingLineChart {
        -numLines: number
        -data: DataPoint[]
        -svg: Element
        -xScale: Scale
        -yScale: Scale
        -paths: Element[]
        -lineColors: string[]
        -minY: number
        -maxY: number
        +constructor(container, lineColors: string[])
        +reset()
        +addDataPoint(dataPoint: number[])
        -redraw()
    }
    
    class DataPoint {
        x: number
        y: number[]
    }
    
    AppendingLineChart --> DataPoint
```

### Technical Implementation

The line chart is implemented as an SVG-based visualization that can dynamically append new data points:

1. Creates scales for x and y axes using D3's scale functions
2. Maintains an array of data points and corresponding SVG path elements
3. Automatically adjusts y-axis scale based on minimum and maximum values
4. Uses D3's line generator to create smooth paths connecting data points

The dynamic nature of the chart is handled through:
- The `addDataPoint` method, which adds new values and triggers a redraw
- The `reset` method, which clears data and resets scales
- The `redraw` method, which updates scales and path geometries

Sources: [src/linechart.ts:27-109](), [index.html:274]()

## Color Coding System

The TensorFlow Playground uses a consistent color scheme across all visualizations to provide visual cohesion.

```mermaid
graph LR
    subgraph "Color Coding System"
        Orange["Negative Values\n(Orange #f59322)"]
        Gray["Neutral Values\n(Gray #e8eaeb)"]
        Blue["Positive Values\n(Blue #0877bd)"]
    end
```

This color gradient is implemented in the `HeatMap` class:

```javascript
tmpScale = d3.scale.linear<string, number>()
    .domain([0, .5, 1])
    .range(["#f59322", "#e8eaeb", "#0877bd"])
    .clamp(true);
```

The color scale is visualized to users through a gradient display in the output column, allowing them to interpret the meaning of colors across all visualizations.

Sources: [src/heatmap.ts:69-82](), [index.html:284-295]()

## Data Visualization

Data points are rendered as part of the heatmap visualization, using the same `HeatMap` class:

1. Training and test data points are displayed on separate SVG groups
2. Points are colored according to their label (orange for negative, blue for positive)
3. The position of each point is determined by the x and y scales
4. D3's data binding pattern allows efficient updates when data changes

Key implementation details:
- Points outside the domain boundaries are filtered out
- D3's enter/update/exit pattern manages efficient DOM updates
- Visibility of test data points is togglable via UI controls

Sources: [src/heatmap.ts:138-150](), [src/heatmap.ts:182-207](), [index.html:299-301]()

## Visualization Data Flow

The visualizations are updated synchronously as the network trains, forming an integrated system:

```mermaid
sequenceDiagram
    participant User
    participant State as "State Manager"
    participant NeuralNet as "Neural Network"
    participant HeatmapVis as "HeatMap Visualization"
    participant LineChartVis as "LineChart Visualization"
    participant NetworkVis as "Network Visualization"
    
    User->>State: Change parameters/Start training
    
    loop Each training iteration
        State->>NeuralNet: Run forward/backward pass
        NeuralNet-->>State: Return weights/loss values
        
        State->>HeatmapVis: updateBackground(predictions, discretize)
        State->>LineChartVis: addDataPoint([trainLoss, testLoss])
        State->>NetworkVis: Update weights/activations
    end
    
    HeatmapVis-->>User: Display decision boundary
    LineChartVis-->>User: Display loss curves
    NetworkVis-->>User: Display network state
```

This coordinated update cycle creates a seamless interactive experience that allows users to observe in real-time how neural networks learn from data and make predictions.

Sources: [index.html:57-140](), [index.html:274-276]()

## Visualization Controls

The UI provides several controls that affect visualizations:

1. **Network Visualization Controls**:
   - Add/remove layers
   - Change neuron counts per layer
   - Edit individual weights/biases

2. **Heatmap Controls**:
   - Toggle "Show test data"
   - Toggle "Discretize output"

3. **Dataset Controls**:
   - Select different datasets
   - Adjust noise level
   - Change training/test ratio

These controls allow users to experiment with different neural network configurations and observe their effects on the visualizations in real-time.

Sources: [index.html:245-258](), [index.html:298-307]()

## Technical Implementation Considerations

The visualizations in TensorFlow Playground are designed with performance in mind:

1. **Canvas vs SVG**: The heatmap uses canvas for the pixel-dense background and SVG for the sparse data points, optimizing rendering performance
2. **D3 Data Binding**: Efficient updates using D3's enter/update/exit pattern
3. **Scale Reuse**: Scales are created once and reused across updates
4. **Quantized Color Scale**: Uses a discrete set of colors (30 shades) to optimize rendering

Additionally, the `reduceMatrix` function in heatmap.ts provides a way to downsample large prediction matrices for more efficient rendering on the canvas.

Sources: [src/heatmap.ts:26-82](), [src/heatmap.ts:210-234]()

---

# Page: Core Functionality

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

# Page: Neural Network Implementation

# Neural Network Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nn.ts](src/nn.ts)
- [src/playground.ts](src/playground.ts)

</details>



This document provides a detailed explanation of how neural networks are implemented in the TensorFlow Playground. It covers the core components, architecture, and algorithms that power the neural network functionality, including nodes, links, forward propagation, and backward propagation.

For information about the training process, see [Training Process](#3.4). For information about dataset generation used with these networks, see [Dataset Generation](#3.2).

## 1. Architecture Overview

The neural network implementation in TensorFlow Playground follows a classic feed-forward architecture, with distinct layers of nodes connected by weighted links. The system is designed to be flexible, supporting various network configurations, activation functions, and regularization methods.

```mermaid
flowchart LR
    subgraph "Network Structure"
        direction TB
        InputLayer["Input Layer"] --> HiddenLayer1["Hidden Layer(s)"]
        HiddenLayer1 --> OutputLayer["Output Layer"]
    end
    
    subgraph "Core Components"
        direction TB
        Node["Node Class"] --- Link["Link Class"]
        Activations["Activation Functions"] --- Node
        Regularization["Regularization Functions"] --- Link
        ErrorFunctions["Error Functions"]
    end
    
    subgraph "Neural Network Operations"
        direction TB
        BuildNetwork["buildNetwork()"] --> ForwardProp["forwardProp()"]
        ForwardProp --> BackProp["backProp()"]
        BackProp --> UpdateWeights["updateWeights()"]
    end
    
    Network["Neural Network"] --- Node
    Network --- Link
```

Sources: [src/nn.ts:21-70](), [src/nn.ts:157-189](), [src/nn.ts:204-241](), [src/nn.ts:253-273](), [src/nn.ts:282-329](), [src/nn.ts:335-376]()

## 2. Core Components

### 2.1 Node Class

The `Node` class represents a single neuron in the neural network. Each node has:

- A unique identifier (`id`)
- Bias value
- List of input links
- List of output links
- Activation function
- State variables (output, totalInput, derivatives)

```mermaid
classDiagram
    class "Node" {
        +string id
        +Link[] inputLinks
        +Link[] outputs
        +number bias
        +number totalInput
        +number output
        +number outputDer
        +number inputDer
        +number accInputDer
        +number numAccumulatedDers
        +ActivationFunction activation
        +constructor(id, activation, initZero)
        +updateOutput() number
    }
```

The `updateOutput()` method computes the node's output by:
1. Summing the weighted inputs plus bias
2. Passing the sum through the activation function

Sources: [src/nn.ts:21-70]()

### 2.2 Link Class

The `Link` class represents a connection between two nodes, containing:

- A unique identifier (`id`)
- Source and destination nodes
- Weight value
- Regularization function
- State variables for training (errorDer, accErrorDer)

```mermaid
classDiagram
    class "Link" {
        +string id
        +Node source
        +Node dest
        +number weight
        +boolean isDead
        +number errorDer
        +number accErrorDer
        +number numAccumulatedDers
        +RegularizationFunction regularization
        +constructor(source, dest, regularization, initZero)
    }
    "Link" --> "Node": connects
```

Sources: [src/nn.ts:157-189]()

### 2.3 Function Interfaces

The implementation defines several important interface types:

1. **ActivationFunction**: Defines how a node transforms its input to output
   - `output`: Computes the activation
   - `der`: Computes the derivative of the activation

2. **ErrorFunction**: Calculates error between predicted and actual values
   - `error`: Computes the error
   - `der`: Computes the derivative of the error

3. **RegularizationFunction**: Applies penalties to weights
   - `output`: Computes the regularization penalty
   - `der`: Computes the derivative of the regularization penalty

Sources: [src/nn.ts:75-90]()

### 2.4 Built-in Functions

The implementation provides several built-in functions:

**Activation Functions:**
- TANH: Hyperbolic tangent activation
- RELU: Rectified Linear Unit
- SIGMOID: Logistic sigmoid function
- LINEAR: Identity function (no transformation)

**Error Functions:**
- SQUARE: Mean squared error

**Regularization Functions:**
- L1: L1 regularization (lasso)
- L2: L2 regularization (ridge)

Sources: [src/nn.ts:93-149]()

## 3. Neural Network Construction

### 3.1 Network Building

The `buildNetwork` function creates a multi-layer neural network with the specified architecture:

```mermaid
flowchart TD
    Start["buildNetwork()"] --> CreateLayers["Create empty network layers"]
    CreateLayers --> IterateLayers["For each layer"]
    IterateLayers --> IterateNodes["For each node in layer"]
    IterateNodes --> CreateNode["Create new Node"]
    CreateNode --> IsInputLayer{"Is input layer?"}
    IsInputLayer -- "Yes" --> AssignInputId["Assign inputIds"]
    IsInputLayer -- "No" --> AssignNewId["Generate new id"]
    AssignInputId --> IsOutputLayer{"Is output layer?"}
    AssignNewId --> IsOutputLayer
    IsOutputLayer -- "Yes" --> UseOutputActivation["Use outputActivation"]
    IsOutputLayer -- "No" --> UseHiddenActivation["Use hidden activation"]
    UseOutputActivation --> AddNode["Add node to layer"]
    UseHiddenActivation --> AddNode
    AddNode --> IsFirstLayer{"Is first layer?"}
    IsFirstLayer -- "Yes" --> NextNode["Next node"]
    IsFirstLayer -- "No" --> ConnectToPrevious["Connect to all nodes in previous layer"]
    ConnectToPrevious --> NextNode
    NextNode --> CheckMoreNodes{"More nodes?"}
    CheckMoreNodes -- "Yes" --> IterateNodes
    CheckMoreNodes -- "No" --> CheckMoreLayers{"More layers?"}
    CheckMoreLayers -- "Yes" --> IterateLayers
    CheckMoreLayers -- "No" --> ReturnNetwork["Return network"]
```

The function takes several parameters:
- `networkShape`: Array of numbers specifying the number of nodes in each layer
- `activation`: Activation function for hidden layers
- `outputActivation`: Activation function for the output layer
- `regularization`: Regularization function for weights
- `inputIds`: IDs for input nodes
- `initZero`: Boolean to initialize weights and biases to zero (optional)

Sources: [src/nn.ts:204-241]()

### 3.2 Connection Structure

Nodes in adjacent layers are fully connected, creating a dense feed-forward neural network:

```mermaid
graph TD
    subgraph "Layer 0 (Input)"
        I1["Node x"]
        I2["Node y"]
    end
    
    subgraph "Layer 1 (Hidden)"
        H1["Node 1"]
        H2["Node 2"]
    end
    
    subgraph "Layer 2 (Output)"
        O1["Node 3"]
    end
    
    I1 --> |"Link(weight)"| H1
    I1 --> |"Link(weight)"| H2
    I2 --> |"Link(weight)"| H1
    I2 --> |"Link(weight)"| H2
    H1 --> |"Link(weight)"| O1
    H2 --> |"Link(weight)"| O1
```

Each connection is represented by a `Link` object with a weight value that is updated during training.

Sources: [src/nn.ts:204-241](), [src/playground.ts:537-655]()

## 4. Training Process

The training process consists of three main phases: forward propagation, backward propagation, and weight updates.

### 4.1 Forward Propagation

The `forwardProp` function propagates input values through the network to produce an output:

```mermaid
flowchart TD
    Start["forwardProp()"] --> SetInputs["Set input layer outputs to input values"]
    SetInputs --> IterateLayers["For each layer (except input)"]
    IterateLayers --> IterateNodes["For each node in layer"]
    IterateNodes --> ComputeNodeOutput["Call node.updateOutput()"]
    ComputeNodeOutput --> NextNode["Next node"]
    NextNode --> CheckMoreNodes{"More nodes?"}
    CheckMoreNodes -- "Yes" --> IterateNodes
    CheckMoreNodes -- "No" --> NextLayer["Next layer"]
    NextLayer --> CheckMoreLayers{"More layers?"}
    CheckMoreLayers -- "Yes" --> IterateLayers
    CheckMoreLayers -- "No" --> ReturnOutput["Return output node's output"]
```

The `updateOutput` method of each node:
1. Calculates the weighted sum of inputs plus bias: `totalInput = bias + Σ(input_i * weight_i)`
2. Applies the activation function: `output = activation.output(totalInput)`

Sources: [src/nn.ts:253-273](), [src/nn.ts:60-69]()

### 4.2 Backward Propagation

The `backProp` function propagates the error derivatives backward through the network:

```mermaid
flowchart TD
    Start["backProp()"] --> OutputError["Calculate output node error derivative"]
    OutputError --> IterateLayersBackward["For each layer (backward)"]
    IterateLayersBackward --> IterateNodes["For each node in layer"]
    IterateNodes --> ComputeInputDer["Calculate input derivative: inputDer = outputDer * activation.der(totalInput)"]
    ComputeInputDer --> UpdateAccInputDer["Update accumulated input derivative"]
    UpdateAccInputDer --> IterateLinks["For each input link"]
    IterateLinks --> ComputeWeightDer["Calculate weight derivative: errorDer = node.inputDer * link.source.output"]
    ComputeWeightDer --> UpdateAccWeightDer["Update accumulated weight derivative"]
    UpdateAccWeightDer --> NextLink["Next link"]
    NextLink --> CheckMoreLinks{"More links?"}
    CheckMoreLinks -- "Yes" --> IterateLinks
    CheckMoreLinks -- "No" --> NextNode["Next node"]
    NextNode --> CheckMoreNodes{"More nodes?"}
    CheckMoreNodes -- "Yes" --> IterateNodes
    CheckMoreNodes -- "No" --> PropToNextLayer["Propagate derivatives to previous layer"]
    PropToNextLayer --> NextLayer["Next layer"]
    NextLayer --> CheckMoreLayers{"More layers?"}
    CheckMoreLayers -- "Yes" --> IterateLayersBackward
    CheckMoreLayers -- "No" --> End["End"]
```

The backpropagation algorithm:
1. Calculates the error derivative for the output node
2. For each layer (working backward):
   - Computes input derivative for each node
   - Computes weight derivative for each incoming link
   - Propagates the error derivative to the previous layer

Sources: [src/nn.ts:282-329]()

### 4.3 Weight Updates

The `updateWeights` function updates the weights and biases based on accumulated derivatives:

```mermaid
flowchart TD
    Start["updateWeights()"] --> IterateLayers["For each layer (except input)"]
    IterateLayers --> IterateNodes["For each node in layer"]
    IterateNodes --> UpdateBias["Update node bias: bias -= learningRate * accInputDer / numAccumulatedDers"]
    UpdateBias --> ResetNodeAccumulators["Reset node accumulators"]
    ResetNodeAccumulators --> IterateLinks["For each input link"]
    IterateLinks --> IsLinkDead{"Is link dead?"}
    IsLinkDead -- "Yes" --> NextLink["Next link"]
    IsLinkDead -- "No" --> CalculateRegDer["Calculate regularization derivative"]
    CalculateRegDer --> UpdateWeight["Update weight based on error derivative"]
    UpdateWeight --> ApplyRegularization["Apply regularization penalty"]
    ApplyRegularization --> CheckL1Cross0{"L1 and weight crossed 0?"}
    CheckL1Cross0 -- "Yes" --> KillLink["Set weight to 0 and mark as dead"]
    CheckL1Cross0 -- "No" --> ApplyNewWeight["Apply new weight"]
    KillLink --> ResetLinkAccumulators["Reset link accumulators"]
    ApplyNewWeight --> ResetLinkAccumulators
    ResetLinkAccumulators --> NextLink
    NextLink --> CheckMoreLinks{"More links?"}
    CheckMoreLinks -- "Yes" --> IterateLinks
    CheckMoreLinks -- "No" --> NextNode["Next node"]
    NextNode --> CheckMoreNodes{"More nodes?"}
    CheckMoreNodes -- "Yes" --> IterateNodes
    CheckMoreNodes -- "No" --> NextLayer["Next layer"]
    NextLayer --> CheckMoreLayers{"More layers?"}
    CheckMoreLayers -- "Yes" --> IterateLayers
    CheckMoreLayers -- "No" --> End["End"]
```

The weight update process:
1. For each node, update its bias based on accumulated input derivatives
2. For each link, update its weight based on:
   - Accumulated error derivatives
   - Regularization penalty
3. Special handling for L1 regularization to enforce sparsity

Sources: [src/nn.ts:335-376]()

## 5. Integration with Playground Visualization

The neural network implementation integrates with the visualization components in the TensorFlow Playground:

```mermaid
flowchart TD
    subgraph "Neural Network Implementation"
        NNCore["nn.ts Core Components"]
        ForwardProp["forwardProp()"]
        BackProp["backProp()"]
        UpdateWeights["updateWeights()"]
    end
    
    subgraph "Playground Integration"
        NetworkDrawing["drawNetwork()"]
        OneStep["oneStep()"]
        UpdateUI["updateUI()"]
        DecisionBoundary["updateDecisionBoundary()"]
    end
    
    subgraph "Visualization"
        HeatMap["HeatMap"]
        NodeCanvas["Node Canvas"]
        Weights["Weight Visualization"]
    end
    
    NNCore --> NetworkDrawing
    ForwardProp --> OneStep
    BackProp --> OneStep
    UpdateWeights --> OneStep
    
    OneStep --> UpdateUI
    UpdateUI --> Weights
    ForwardProp --> DecisionBoundary
    DecisionBoundary --> HeatMap
    DecisionBoundary --> NodeCanvas
```

Key integration points:
- Network visualization: Renders nodes and links based on network structure
- Weight and bias visualization: Colors and sizes based on weight values
- Decision boundary: Uses forward propagation to compute decision boundaries
- Training step: Coordinates forward prop, back prop, and weight updates

Sources: [src/playground.ts:537-655](), [src/playground.ts:796-838](), [src/playground.ts:909-923]()

## 6. Network Usage Example

The following table illustrates how the network is used in the playground:

| Step | Function | Description |
|------|----------|-------------|
| 1 | `reset()` | Creates a new network using `buildNetwork()` |
| 2 | `generateData()` | Prepares training and test data |
| 3 | `oneStep()` | Performs one training iteration |
| 4 | `updateUI()` | Updates visualization based on network state |

In each training step, the network:
1. Forward propagates inputs through the network
2. Calculates the error using the specified error function
3. Backpropagates the error to compute gradients
4. Updates weights and biases based on the learning rate and regularization

Sources: [src/playground.ts:940-964](), [src/playground.ts:909-923]()

## 7. Summary

The neural network implementation in TensorFlow Playground provides a complete, educational representation of neural networks with:

- A flexible architecture supporting various network configurations
- Multiple activation functions, error functions, and regularization methods
- Full forward and backward propagation algorithms
- Weight update mechanism with learning rate and regularization
- Integration with visualization components for educational purposes

This implementation serves as both a functional neural network for interactive learning and a clear demonstration of neural network fundamentals.

Sources: [src/nn.ts:21-395](), [src/playground.ts:909-923]()

---

# Page: Dataset Generation

# Dataset Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/dataset.ts](src/dataset.ts)
- [src/playground.ts](src/playground.ts)

</details>



## Purpose and Scope

This document details the dataset generation system used in TensorFlow Playground. It explains how various 2D datasets are generated, manipulated, and used for training neural networks. The datasets provide different classification and regression problems for users to experiment with.

For information about how these datasets are used in the neural network training process, see [Training Process](#3.4).

## Overview

TensorFlow Playground uses synthetic 2D datasets to demonstrate neural network learning principles. Each dataset is procedurally generated to create points in a 2D space with associated labels. These datasets can be augmented with varying levels of noise to demonstrate the challenges of learning from noisy data.

```mermaid
flowchart TD
    subgraph "Dataset Generation Process"
        A["Dataset Selection"] --> B["Parameter Configuration"]
        B --> C["Data Generation"]
        C --> D["Adding Noise"]
        D --> E["Shuffle Data"]
        E --> F["Train/Test Split"]
    end
    
    subgraph "User Interface Controls"
        UI1["Dataset Thumbnails"] --> A
        UI2["Noise Slider"] --> D
        UI3["Train Data Ratio"] --> F
        UI4["Data Regeneration Button"] --> C
    end
```

Sources: [src/dataset.ts:1-242](), [src/playground.ts:1003-1024]()

## Data Structure

The playground represents data points using the `Example2D` type, which consists of x and y coordinates and a label:

```mermaid
classDiagram
    class "Example2D" {
        x: number
        y: number
        label: number
    }
    
    class "DataGenerator" {
        Function(numSamples: number, noise: number) → Example2D[]
    }
    
    "DataGenerator" --> "Example2D" : produces
```

The labels generally range from -1 to 1, representing either:
- Class membership in classification problems (typically -1 or 1)
- Target values in regression problems (continuous values between -1 and 1)

Sources: [src/dataset.ts:21-25]()

## Classification Datasets

TensorFlow Playground offers four classification datasets, each designed to demonstrate different learning challenges.

### Gaussian Clusters

Two Gaussian distributions with centroids at (2,2) and (-2,-2), representing positive and negative classes respectively.

```mermaid
flowchart LR
    A["classifyTwoGaussData()"] --> B["Generate points around (2,2)"]
    A --> C["Generate points around (-2,-2)"]
    B --> D["Label: 1"]
    C --> E["Label: -1"]
    F["noise parameter"] --> G["Controls variance"]
    G --> B
    G --> C
```

Sources: [src/dataset.ts:55-73]()

### Spiral

Generates two intertwined spiral patterns, one for positive examples and one for negative examples.

```mermaid
flowchart TD
    A["classifySpiralData()"] --> B["Generate spiral starting at (0,0)"]
    A --> C["Generate spiral with π offset"]
    B --> D["Label: 1"]
    C --> E["Label: -1"]
    F["noise parameter"] --> G["Random offset to points"]
    G --> B
    G --> C
```

Sources: [src/dataset.ts:136-154]()

### Circle

Creates a circular decision boundary with positive examples inside a circle and negative examples outside.

```mermaid
flowchart TD
    A["classifyCircleData()"] --> B["Generate points inside circle"]
    A --> C["Generate points outside circle"]
    B --> D["Label: 1"]
    C --> E["Label: -1"]
    F["noise parameter"] --> G["Random offset to points"]
    G --> B
    G --> C
    H["radius = 5"] --> B
    H --> C
```

Sources: [src/dataset.ts:156-188]()

### XOR

Generates an XOR pattern where points in quadrants I and III are labeled positively, and points in quadrants II and IV are labeled negatively.

```mermaid
flowchart LR
    A["classifyXORData()"] --> B["Generate points in all quadrants"]
    B --> C["Label based on x*y ≥ 0"]
    D["noise parameter"] --> E["Random offset to points"]
    E --> B
```

Sources: [src/dataset.ts:190-207]()

## Regression Datasets

TensorFlow Playground includes two regression datasets for continuous value prediction tasks.

### Plane

Generates points where the label is a linear function of x and y coordinates (x + y).

```mermaid
flowchart LR
    A["regressPlane()"] --> B["Generate random points"]
    B --> C["Label: scaled(x + y)"]
    D["noise parameter"] --> E["Random offset to input coordinates"]
    E --> C
```

Sources: [src/dataset.ts:75-93]()

### Gaussian

Generates a more complex regression surface based on distances to multiple Gaussian centroids.

```mermaid
flowchart TD
    A["regressGaussian()"] --> B["Generate random points"]
    B --> C["Calculate label based on distance to Gaussian centers"]
    D["noise parameter"] --> E["Random offset to input coordinates"]
    E --> C
    F["6 Gaussian centers with different signs"] --> C
```

Sources: [src/dataset.ts:95-134]()

## Dataset Integration in the Playground

The datasets are integrated into the TensorFlow Playground through the state management system and rendered as interactive elements.

```mermaid
flowchart TD
    subgraph "Dataset Integration"
        DS["Datasets Collection"] --> |"Selected via"| ST["State Management"]
        ST --> GD["generateData()"]
        GD --> |"Creates"| TD["trainData"]
        GD --> |"Creates"| TSD["testData"]
        TD --> |"Visualized by"| HM["Heatmap"]
        TSD --> |"Optional visualization"| HM
    end
    
    subgraph "UI Elements"
        TN["Dataset Thumbnails"] --> |"Renders with"| DTT["drawDatasetThumbnails()"]
        RG["Data Regeneration Button"] --> GD
        NS["Noise Slider"] --> GD
        SP["Train/Test Split Slider"] --> GD
    end
```

Sources: [src/playground.ts:994-1088](), [src/playground.ts:204-207]()

### Dataset Selection

Users can select different datasets through clickable thumbnails rendered on the UI. Each thumbnail shows a small visualization of the dataset pattern.

```mermaid
sequenceDiagram
    participant User
    participant Thumbnails as "Dataset Thumbnails"
    participant State as "State Management"
    participant Generator as "Data Generator"
    participant Visualization as "Visualization"
    
    User->>Thumbnails: Clicks dataset thumbnail
    Thumbnails->>State: Updates state.dataset
    State->>Generator: Calls generateData()
    Generator->>Generator: Creates dataset with selected generator
    Generator->>Generator: Adds noise
    Generator->>Generator: Shuffles data
    Generator->>Generator: Splits into train/test
    Generator->>Visualization: Updates visualizations
```

Sources: [src/playground.ts:209-246](), [src/playground.ts:994-1005]()

### Data Generation Process

The `generateData()` function is responsible for creating datasets for the playground:

1. Set a random seed for reproducibility
2. Determine the number of samples based on the problem type
3. Select the appropriate data generator function
4. Generate data points with the specified noise level
5. Shuffle the data randomly
6. Split data into training and test sets based on user-defined ratio
7. Update visualizations

Sources: [src/playground.ts:1067-1088]()

## Helper Functions

Several helper functions support the dataset generation process:

### Shuffling

The `shuffle()` function randomizes the order of data points using the Fisher-Yates algorithm, ensuring unbiased training.

Sources: [src/dataset.ts:36-51]()

### Random Number Generation

Two key random number generators are used:
- `randUniform(a, b)`: Generates numbers from a uniform distribution between a and b
- `normalRandom(mean, variance)`: Generates numbers from a normal distribution

Sources: [src/dataset.ts:213-234]()

### Distance Calculation

The `dist()` function calculates the Euclidean distance between two points, used in several dataset generators.

Sources: [src/dataset.ts:237-241]()

## User Controls for Dataset Manipulation

Several UI controls allow users to customize the datasets:

| Control | Description | File Reference |
|---------|-------------|----------------|
| Dataset thumbnails | Visual selection of different dataset patterns | [src/playground.ts:209-246]() |
| Noise slider | Controls the amount of noise added to the data | [src/playground.ts:295-313]() |
| Train data ratio | Adjusts the percentage split between training and test data | [src/playground.ts:285-293]() |
| Data regeneration button | Creates a new dataset with the current settings but different random seed | [src/playground.ts:204-207]() |

## Visualization of Datasets

Datasets are visualized in two main ways:

1. **Thumbnails**: Small previews of each dataset type that users can click to select
2. **Main visualization**: The selected dataset is displayed in the heatmap visualization with different colors for positive and negative examples

The `drawDatasetThumbnails()` function renders small canvas visualizations of each dataset type to help users understand and select the appropriate dataset for their experiment.

Sources: [src/playground.ts:994-1024]()

## Dataset Usage in Training

Once generated, the datasets are used to:

1. Train the neural network (using `trainData`)
2. Evaluate the neural network's performance (using `testData`)
3. Visualize decision boundaries of the network

For more details on how datasets are used in the actual training process, see [Training Process](#3.4).

Sources: [src/playground.ts:910-922](), [src/playground.ts:1084-1087]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/playground.ts](src/playground.ts)
- [src/state.ts](src/state.ts)
- [tslint.json](tslint.json)

</details>



## Purpose

This document explains how application state is managed within TensorFlow Playground, including state structure, URL parameter serialization, and how state controls the neural network visualization. For information on how state affects the neural network implementation itself, see [Neural Network Implementation](#3.1), or for details on training with this state, see [Training Process](#3.4).

## Overview of State Management

TensorFlow Playground uses a centralized state management approach through the `State` class. This class maintains all configuration settings including neural network parameters, dataset options, UI preferences, and input feature selections. The state is serialized to and deserialized from URL hash parameters, enabling configurations to be easily shared.

```mermaid
graph TD
    URL["URL Hash Parameters"] <-->|"serialize()/deserializeState()"| StateObj["State Object"]
    StateObj -->|"Controls UI"| UI["User Interface"]
    StateObj -->|"Configures"| Network["Neural Network"]
    StateObj -->|"Settings for"| Visualization["Visualizations"]
    UI -->|"Updates"| StateObj
    
    subgraph "State Properties"
        NNConfig["Neural Network Config"]
        DataConfig["Dataset Config"]
        UISettings["UI Settings"]
        Features["Feature Selection"]
    end
    
    StateObj --- NNConfig
    StateObj --- DataConfig
    StateObj --- UISettings
    StateObj --- Features
```

Sources: [src/state.ts:104-282](), [src/playground.ts:144-151]()

## State Class Structure

The `State` class defined in `state.ts` serves as the central repository for all application settings:

```mermaid
classDiagram
    class State {
        +learningRate: number
        +regularizationRate: number
        +showTestData: boolean
        +noise: number
        +batchSize: number
        +discretize: boolean
        +percTrainData: number
        +activation: ActivationFunction
        +regularization: RegularizationFunction
        +networkShape: number[]
        +problem: Problem
        +dataset: DataGenerator
        +serialize()
        +static deserializeState()
        +getHiddenProps()
        +setHideProperty()
    }
    
    class Type {
        <<enumeration>>
        STRING
        NUMBER
        ARRAY_NUMBER
        ARRAY_STRING
        BOOLEAN
        OBJECT
    }
    
    class Property {
        <<interface>>
        +name: string
        +type: Type
        +keyMap?: object
    }
    
    State -- Type: uses
    State -- Property: defines
```

Sources: [src/state.ts:104-166](), [src/state.ts:78-101]()

## State Properties

The `State` object contains numerous properties that control different aspects of the application:

### Neural Network Configuration

- `learningRate`: Controls how quickly the network learns (default: 0.03)
- `regularizationRate`: Controls regularization strength (default: 0)
- `activation`: The activation function used in hidden layers
- `regularization`: The regularization function to use
- `networkShape`: Array defining the number of neurons in each hidden layer
- `numHiddenLayers`: Number of hidden layers in the network
- `initZero`: Whether to initialize weights to zero

Sources: [src/state.ts:137-154](), [src/state.ts:106-113]()

### Dataset Configuration

- `dataset`: The classification dataset generator function
- `regDataset`: The regression dataset generator function
- `noise`: Amount of noise to add to the data (default: 0)
- `percTrainData`: Percentage of data to use for training (default: 50)
- `batchSize`: Batch size for training (default: 10)
- `problem`: The problem type (classification or regression)
- `seed`: Random seed for reproducible data generation

Sources: [src/state.ts:137-165](), [src/state.ts:109-116]()

### UI Settings

- `showTestData`: Whether to display test data points (default: false)
- `discretize`: Whether to discretize output (default: false)
- `hideText`: Whether to hide instructional text (default: false)
- `tutorial`: ID of the current tutorial being displayed (if any)

Sources: [src/state.ts:140-149](), [src/state.ts:117-133]()

### Feature Selection

- `x`, `y`: Basic input features (both default to true)
- `xTimesY`, `xSquared`, `ySquared`, `sinX`, `sinY`: Additional input features (all default to false)

Sources: [src/state.ts:154-162](), [src/state.ts:120-128]()

## State Serialization and Deserialization

State serialization is a key feature that allows sharing configurations via URL:

```mermaid
sequenceDiagram
    participant URL as "URL Hash"
    participant State as "State.deserializeState()"
    participant StateObj as "state: State"
    participant UI as "User Interface"
    participant NN as "Neural Network"
    
    URL->>State: Extract parameters from hash
    State->>StateObj: Create state object
    StateObj->>UI: Initialize UI controls
    StateObj->>NN: Configure network
    
    UI->>StateObj: User changes settings
    StateObj->>StateObj: Update properties
    StateObj->>URL: state.serialize()
    StateObj->>NN: Reset and reconfigure
    NN->>UI: Update visualization
```

Sources: [src/state.ts:170-238](), [src/state.ts:244-266](), [src/playground.ts:144]()

### Serialization Process

1. Application initialization begins with `state = State.deserializeState();`
2. User interactions update state properties through UI event handlers
3. After changes, `state.serialize()` is called to update the URL hash
4. When parameters affect the neural network, `reset()` rebuilds it with the new configuration

Sources: [src/playground.ts:144](), [src/playground.ts:267-272](), [src/playground.ts:940-964]()

### Type Handling

The `State` class uses a predefined list of properties with their types to handle serialization correctly:

| Type | Serialization | Deserialization |
|------|--------------|-----------------|
| `STRING` | Direct string value | Direct string value |
| `NUMBER` | String representation | Converted to number with `+` operator |
| `BOOLEAN` | "true" or "false" | Converted to boolean |
| `ARRAY_NUMBER` | Comma-separated values | Split and converted to numbers |
| `ARRAY_STRING` | Comma-separated values | Split into string array |
| `OBJECT` | Key from key-value map | Value from key-value map lookup |

Sources: [src/state.ts:78-85](), [src/state.ts:186-227](), [src/state.ts:247-258]()

## UI Control Visibility Management

The state system also manages which UI controls are visible:

### Hidden Properties System

- Hidden properties have a `_hide` suffix (e.g., `x_hide`)
- `getHiddenProps()` returns a list of properties that should be hidden
- `setHideProperty(name, hidden)` sets whether a property should be hidden
- The application uses `state.getHiddenProps()` to determine which controls to hide

Sources: [src/state.ts:20](), [src/state.ts:269-281](), [src/playground.ts:147-151](), [src/playground.ts:1027-1065]()

### Classroom Mode Implementation

The "use in classroom" feature allows selectively hiding controls to simplify the interface:

```mermaid
graph TD
    User["User selects controls to hide"] -->|"click checkboxes"| ControlSelect["Hide Controls Panel"]
    ControlSelect -->|"setHideProperty()"| State["State Object"]
    State -->|"serialize()"| URL["Updated URL with hidden controls"]
    URL -->|"Share URL"| NewUser["New User Session"]
    NewUser -->|"deserializeState()"| NewState["State with hidden controls"]
    NewState -->|"getHiddenProps()"| UI["UI with hidden controls"]
```

The implementation:
1. Users select controls to hide through checkboxes
2. Each selection calls `state.setHideProperty(id, !checked)` 
3. The state is serialized to URL with `state.serialize()`
4. When the URL is shared and loaded, `hideControls()` function uses `getHiddenProps()` to determine which UI elements to hide

Sources: [src/playground.ts:1041-1058](), [src/playground.ts:1027-1036](), [src/state.ts:279-281]()

## Integration with Application Components

The state system integrates with all major application components:

### Neural Network Configuration

State properties directly control network configuration:

- Architecture: `networkShape`, `numHiddenLayers`
- Learning parameters: `learningRate`, `regularizationRate`
- Behavior: `activation`, `regularization`

When parameters change, `reset()` is called to rebuild the network with the updated configuration.

Sources: [src/playground.ts:940-964](), [src/playground.ts:952-959]()

### Dataset Generation

State properties control dataset generation:

- Dataset selection: `dataset`, `regDataset`
- Dataset parameters: `noise`, `percTrainData`, `seed`

The `generateData()` function uses these properties to create training and test datasets.

Sources: [src/playground.ts:1067-1088]()

### UI Control Lifecycle

```mermaid
graph TD
    State["state: State Object"] -->|"Initial values"| UIControls["UI Controls"]
    UIControls -->|"onChange/onClick handlers"| StateUpdate["Update state properties"]
    StateUpdate -->|"state.serialize()"| URLHash["URL Hash"]
    StateUpdate -->|"parametersChanged = true"| Reset["reset()"]
    Reset -->|"buildNetwork()"| Network["Neural Network"]
    Reset -->|"drawNetwork()"| Visualization["UI Visualization"]
```

UI elements are initialized with state values and update state when changed:

1. Each control is populated with the corresponding state value
2. Event handlers update state properties when controls change
3. Most handlers set `parametersChanged = true` to indicate the network needs rebuilding
4. The `reset()` function applies these changes to the visualization

Sources: [src/playground.ts:178-363](), [src/playground.ts:940-964]()

## Conclusion

TensorFlow Playground's state management system provides:

1. A single source of truth for all application configuration
2. URL serialization for sharing specific neural network configurations
3. A mechanism for creating customized interfaces by hiding controls
4. Consistent state synchronization between UI, neural network, and visualizations

This centralized approach is essential for the application's educational purpose, allowing users to experiment with neural network parameters and share their configurations easily.

Sources: [src/state.ts:104-282](), [src/playground.ts:144]()

---

# Page: Training Process

# Training Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/nn.ts](src/nn.ts)
- [src/playground.ts](src/playground.ts)

</details>



This document explains the neural network training process in TensorFlow Playground. It covers how training iterations work, the implementation of forward and backward propagation, weight updates, and how various parameters affect the learning process. For information about dataset generation used for training, see [Dataset Generation](#3.2). For details about neural network implementation, see [Neural Network Implementation](#3.1).

## Overview of the Training Process

The training process in TensorFlow Playground is an iterative procedure that allows users to visualize how neural networks learn. The process involves feeding data through the network, calculating errors, and updating weights to improve predictions.

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction LR
        iter["Iteration Counter"] --> dataPrep["Prepare Training Data"]
        dataPrep --> forward["Forward Propagation"]
        forward --> backprop["Backward Propagation"]
        backprop --> weightUpdate["Update Weights"]
        weightUpdate --> lossCalc["Calculate Loss"]
        lossCalc --> viz["Update Visualization"]
        viz --> |"Next Iteration"| iter
    end
    
    subgraph "User Controls"
        learningRate["Learning Rate"] --> weightUpdate
        regRate["Regularization Rate"] --> weightUpdate
        batchSize["Batch Size"] --> weightUpdate
        activation["Activation Function"] --> forward
        problem["Problem Type"] --> lossCalc
    end
    
    dataGen["Generate Dataset"] --> dataPrep
    ui["User Interface"] --> viz
    viz --> ui
```

Sources: [src/playground.ts:908-923](), [src/playground.ts:164-175]()

## Training Iteration Components

The training process consists of several key components that work together to train the neural network:

### 1. Training Loop

The main training loop is implemented in the `oneStep()` function, which:
1. Increments the iteration counter
2. Processes training examples in batches
3. Updates network weights at specified intervals
4. Computes training and testing loss
5. Updates the visualization

```mermaid
sequenceDiagram
    participant User as "User"
    participant Player as "Player"
    participant Network as "Neural Network"
    participant UI as "Visualization"
    
    User->>Player: Click "Next Step" or "Play"
    Player->>Network: Call oneStep()
    
    activate Network
    Network->>Network: Process each training example
    Network->>Network: Forward propagation
    Network->>Network: Backward propagation
    Note over Network: Update weights after each batch
    Network->>Network: Calculate loss
    deactivate Network
    
    Network->>UI: Update visualization
    UI->>User: Display updated state
```

Sources: [src/playground.ts:908-923](), [src/playground.ts:134-141]()

### 2. Forward Propagation

Forward propagation is the process of passing input data through the network to produce an output. The implementation consists of:

1. Setting the output values of input nodes
2. Iterating through each layer, calculating the total input and output for each node
3. Returning the final output from the output node

```mermaid
flowchart LR
    subgraph "Forward Propagation"
        direction LR
        inputs["Input Values"] --> inputLayer["Input Layer"]
        inputLayer --> hidden["Hidden Layer(s)"]
        hidden --> outputLayer["Output Layer"]
        outputLayer --> prediction["Prediction"]
    end
    
    subgraph "Node Calculation"
        direction TB
        nodeInput["Total Input = bias + Σ(weight * input)"] --> nodeActivation["Output = activation(Total Input)"]
    end
```

Sources: [src/nn.ts:253-273](), [src/nn.ts:60-69]()

### 3. Backward Propagation

Backward propagation calculates error derivatives and propagates them backward through the network:

1. Calculate output node error derivative using the error function
2. For each layer (working backward):
   - Calculate input derivatives for each node
   - Calculate weight derivatives for each connection
   - Propagate error derivatives to previous layer

```mermaid
flowchart RL
    subgraph "Backward Propagation"
        direction RL
        target["Target Value"] --> errorCalc["Calculate Error"]
        errorCalc --> outputDer["Output Node Derivative"]
        outputDer --> hiddenDer["Hidden Layer Derivatives"]
        hiddenDer --> inputDer["Input Layer Derivatives"]
    end
    
    subgraph "Error Propagation"
        direction TB
        nodeOutputDer["Node Output Derivative"] --> nodeInputDer["Node Input Derivative"]
        nodeInputDer --> weightDer["Weight Derivatives"]
        nodeInputDer --> prevLayerDer["Previous Layer Derivatives"]
    end
```

Sources: [src/nn.ts:282-329]()

### 4. Weight Updates

After accumulating error derivatives through backward propagation, the network updates weights based on:

1. Learning rate (controls step size)
2. Regularization rate (prevents overfitting)
3. Accumulated error derivatives

```mermaid
flowchart TD
    subgraph "Weight Update Process"
        accError["Accumulated Error Derivatives"] --> updateRule["Apply Update Rule"]
        learningRate["Learning Rate"] --> updateRule
        regularization["Regularization"] --> updateRule
        updateRule --> newWeights["New Weights"]
        updateRule --> newBias["New Bias"]
    end
    
    subgraph "Update Rule"
        direction LR
        weightEq["weight -= (learningRate / batchSize) * accErrorDer"]
        regEq["weight -= learningRate * regularizationRate * regularizationDer"]
    end
```

Sources: [src/nn.ts:335-376]()

## Training Parameters and Controls

TensorFlow Playground provides several parameters that users can adjust to control the training process:

| Parameter | Description | Effect on Training | Code Reference |
|-----------|-------------|-------------------|----------------|
| Learning Rate | Step size for weight updates | Higher values can speed up learning but may cause instability | [src/playground.ts:333-338]() |
| Regularization | Method to prevent overfitting | Adds a penalty for large weights | [src/playground.ts:340-347]() |
| Regularization Rate | Strength of regularization | Controls how strongly weights are penalized | [src/playground.ts:349-354]() |
| Batch Size | Number of examples before weight update | Affects training stability and speed | [src/playground.ts:315-322]() |
| Activation Function | Non-linearity applied to node outputs | Affects how the network can model complex relationships | [src/playground.ts:324-330]() |
| Problem Type | Classification or regression | Determines loss function and output activation | [src/playground.ts:356-363]() |

Sources: [src/playground.ts:315-363](), [src/nn.ts:335-376]()

## Training Process Implementation

The core training logic is implemented in the `oneStep()` function in playground.ts:

```mermaid
flowchart TD
    subgraph "oneStep() Function"
        direction TB
        iter["Increment iteration counter"] --> 
        process["Process training examples"]
        
        process --> forward["nn.forwardProp()"]
        forward --> backward["nn.backProp()"]
        backward --> updateCheck{"Batch complete?"}
        
        updateCheck -->|"Yes"| update["nn.updateWeights()"]
        updateCheck -->|"No"| nextExample["Next example"]
        nextExample --> process
        
        update --> loss["Calculate loss"]
        loss --> ui["Update UI"]
    end
```

The training process in TensorFlow Playground uses:

1. **Mini-batch Training**: Processes multiple examples before updating weights
2. **Mean Squared Error**: Used as the loss function for both classification and regression
3. **Visualization Updates**: After each step, the UI is updated to show the current state of the network

Sources: [src/playground.ts:908-923](), [src/nn.ts:335-376]()

## Performance Monitoring

TensorFlow Playground calculates and visualizes loss during training to help users monitor performance:

1. **Training Loss**: Calculated on training data
2. **Test Loss**: Calculated on test data (if "Show test data" is enabled)
3. **Line Chart**: Visualizes loss over time
4. **Heatmap**: Shows decision boundary evolution

The loss calculation is performed using:

```mermaid
flowchart LR
    subgraph "Loss Calculation"
        data["Data Points"] --> input["Construct Input"]
        input --> forward["Forward Propagation"]
        forward --> output["Network Output"]
        output --> error["Calculate Error"]
        error --> loss["Average Loss"]
    end
```

Sources: [src/playground.ts:840-849](), [src/playground.ts:883-886]()

## Training Execution Control

Users can control the training process through several interface options:

1. **Step Button**: Executes a single training step
2. **Play/Pause Button**: Continuously executes training steps until paused
3. **Reset Button**: Resets the network weights and training progress

The training execution is managed by the `Player` class, which handles the timing and execution of training steps.

Sources: [src/playground.ts:93-142](), [src/playground.ts:185-202]()

## Conclusion

The training process in TensorFlow Playground provides an interactive way to understand neural network learning. By visualizing the network architecture, the decision boundary, and the loss over time, users can gain insights into how different parameters affect the learning process and how neural networks develop representations of the data.

---

# Page: Build System and Dependencies

# Build System and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope
This document explains the build system and dependencies used in the TensorFlow Playground project. It covers how source code is compiled, bundled, and prepared for distribution, as well as the third-party libraries and tools used in the project. For information about the overall code structure, see [Code Structure](#5.2). For setup instructions and development workflows, see [Setup and Development](#5.1).

## Build System Overview

The TensorFlow Playground uses a Node.js-based build system with npm scripts to transform TypeScript source files, CSS styles, and HTML assets into a distributable web application. The build system is designed to be simple yet effective, supporting both development and production workflows.

```mermaid
flowchart TD
    subgraph "Source Files"
        TS["TypeScript Files"]
        CSS["styles.css"]
        HTML["index.html"]
        Assets["Static Assets\n(analytics.js)"]
    end
    
    subgraph "Build Process"
        Browserify["Browserify + Tsify"]
        Uglify["UglifyJS"]
        Concat["Concat"]
        Copy["Copyfiles"]
    end
    
    subgraph "Distribution Files"
        BundleJS["bundle.js"]
        BundleCSS["bundle.css"]
        IndexHTML["index.html"]
        LibJS["lib.js"]
        AnalyticsJS["analytics.js"]
    end
    
    TS --> Browserify
    Browserify --> Uglify
    Uglify --> BundleJS
    
    CSS --> Concat
    MDL["material-design-lite CSS"] --> Concat
    Concat --> BundleCSS
    
    HTML --> Copy
    Copy --> IndexHTML
    
    Assets --> Copy
    Copy --> AnalyticsJS
    
    MDLLib["material-design-lite JS"] --> ConcatLib["Concat"]
    SeedRandomLib["seedrandom JS"] --> ConcatLib
    ConcatLib --> LibJS
```

Sources: [package.json:6-20]()

## Build Scripts

The build system provides several npm scripts defined in the package.json file:

### Main Build Commands

| Command | Description |
|---------|-------------|
| `npm run clean` | Removes the distribution directory using rimraf |
| `npm run build` | Builds the entire project for production |
| `npm run watch` | Watches for changes and rebuilds automatically |
| `npm start` | Starts a development server and watches for changes |

### Component-Specific Build Commands

| Command | Description |
|---------|-------------|
| `npm run prep` | Copies analytics.js and concatenates library files |
| `npm run build-js` | Builds JavaScript using Browserify, Tsify, and UglifyJS |
| `npm run build-css` | Concatenates Material Design Lite CSS with custom CSS |
| `npm run build-html` | Copies the HTML file to the distribution directory |
| `npm run watch-js` | Watches and rebuilds JavaScript using Watchify |
| `npm run watch-css` | Watches and rebuilds CSS when changes occur |
| `npm run watch-html` | Watches and updates HTML when changes occur |
| `npm run serve` | Serves the distribution directory using serve |

Sources: [package.json:6-20]()

## Build Process Details

### Build Flow

```mermaid
flowchart TB
    Start["npm run build"] --> Clean["Clean dist/"]
    Clean --> Prep["Prepare Libraries"]
    Prep --> BuildParallel["Build Components"]
    
    BuildParallel --> BuildJS["Build JavaScript"]
    BuildParallel --> BuildCSS["Build CSS"]
    BuildParallel --> BuildHTML["Build HTML"]
    
    BuildJS --> BundleJS["dist/bundle.js"]
    BuildCSS --> BundleCSS["dist/bundle.css"]
    BuildHTML --> IndexHTML["dist/index.html"]
    
    subgraph "Watch Mode"
        WatchStart["npm run watch"] --> WatchPrep["Prepare Libraries"]
        WatchPrep --> WatchConcurrent["Run Watchers Concurrently"]
        WatchConcurrent --> WatchJS["Watch JavaScript"]
        WatchConcurrent --> WatchCSS["Watch CSS"]
        WatchConcurrent --> WatchHTML["Watch HTML"]
    end
    
    subgraph "Development Server"
        ServeStart["npm start"] --> ServeConcurrent["Run Server + Watch"]
        ServeConcurrent --> Serve["Serve dist/ directory"]
        ServeConcurrent --> WatchStart
    end
```

Sources: [package.json:6-20]()

### JavaScript Build Process

The JavaScript build process is the most complex part of the build system:

```mermaid
flowchart LR
    PlaygroundTS["src/playground.ts"] --> Browserify["Browserify"]
    
    subgraph "Compilation Process"
        Browserify --> Tsify["Tsify Plugin"]
        Tsify --> JavaScript["JavaScript Bundle"]
        JavaScript --> UglifyJS["UglifyJS"]
    end
    
    UglifyJS --> BundleJS["dist/bundle.js"]
```

The process starts with the entry point `src/playground.ts` and follows these steps:

1. Browserify processes the entry point and follows all imports
2. Tsify plugin compiles TypeScript to JavaScript
3. UglifyJS minifies the resulting bundle (in production mode)
4. The final bundle is output as `dist/bundle.js`

Sources: [package.json:14-15]()

### CSS Build Process

The CSS build process is straightforward:

```mermaid
flowchart LR
    MDLCSS["material-design-lite.min.css"] --> Concat["Concat"]
    StylesCSS["styles.css"] --> Concat
    Concat --> BundleCSS["dist/bundle.css"]
```

The process concatenates Material Design Lite CSS with the project's custom styles, outputting to `dist/bundle.css`.

Sources: [package.json:10-11]()

### Library Preparation

The library preparation step bundles external JavaScript libraries:

```mermaid
flowchart LR
    MDLJS["material-design-lite.min.js"] --> Concat["Concat"]
    SeedrandomJS["seedrandom.min.js"] --> Concat
    Concat --> LibJS["dist/lib.js"]
    
    AnalyticsJS["analytics.js"] --> Copy["Copy"]
    Copy --> DistAnalyticsJS["dist/analytics.js"]
```

This step creates a `lib.js` file containing third-party libraries and copies analytics.js to the distribution directory.

Sources: [package.json:9]()

## Dependencies

The TensorFlow Playground relies on several dependencies, divided into runtime dependencies (included in the distributed application) and development dependencies (used only during development).

### Runtime Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| d3 | ^3.5.16 | Data visualization library used for rendering neural network visualizations, heatmaps, and charts |
| material-design-lite | ^1.3.0 | UI component framework providing Material Design style elements and components |
| seedrandom | ^2.4.3 | Deterministic random number generator for consistent neural network initialization |

Sources: [package.json:33-37]()

### Development Dependencies

| Dependency | Version | Purpose |
|------------|---------|---------|
| @types/d3 | ^3.5.34 | TypeScript type definitions for D3 |
| concat | ^1.0.3 | Tool for concatenating CSS and JavaScript files |
| concurrently | 3.1.0 | Runs multiple commands in parallel for watch mode |
| copyfiles | 1.0.0 | Copies static files to the distribution directory |
| rimraf | 2.5.4 | Cross-platform tool for removing directories |
| serve | ^11.3.0 | Static file server for development |
| tsify | ^4.0.0 | Browserify plugin for compiling TypeScript |
| typescript | ^2.9 | TypeScript compiler |
| uglify-js | ^2.8.29 | JavaScript minifier for production builds |
| watchify | ^4.0.0 | Watch mode for Browserify |

Sources: [package.json:21-32]()

## Dependency Relationship Diagram

This diagram illustrates how the dependencies relate to each other and how they're used in the build process:

```mermaid
flowchart TB
    subgraph "Build System Components"
        Browserify["Browserify"] --> Tsify["Tsify"]
        Tsify --> TypeScript["TypeScript Compiler"]
        Browserify --> Watchify["Watchify (Development)"]
        Browserify --> UglifyJS["UglifyJS (Production)"]
        
        Concat["Concat Tool"]
        Copyfiles["Copyfiles Tool"]
        Rimraf["Rimraf Tool"]
        Concurrently["Concurrently Tool"]
        Serve["Serve Tool"]
    end
    
    subgraph "Application Components"
        NeuralNetwork["Neural Network Engine"]
        Visualization["Visualizations"]
        UI["User Interface"]
    end
    
    D3["D3.js"] --> D3Types["@types/d3"]
    D3 --> Visualization
    MaterialDesignLite["Material Design Lite"] --> UI
    Seedrandom["Seedrandom"] --> NeuralNetwork
    
    TypeScript --> "Compiles TS Code"
    Browserify --> "Bundles JS"
    Concat --> "Bundles CSS"
    Copyfiles --> "Copies Static Files"
    Rimraf --> "Cleans Dist Directory"
    Concurrently --> "Runs Watch Commands"
    Serve --> "Development Server"
```

Sources: [package.json:6-37]()

## Development Workflow

The build system supports an efficient development workflow:

1. **Setup**: After cloning the repository, run `npm install` to install all dependencies.

2. **Development**: Run `npm start` to start the development server and watch for changes:
   - Builds the initial version of the application
   - Starts a web server at http://localhost:5000
   - Watches for changes and rebuilds automatically

3. **Production**: Run `npm run build` to create a production-ready build in the `dist` directory.

```mermaid
flowchart LR
    subgraph "Development Workflow"
        direction TB
        Install["npm install"] --> Start["npm start"]
        Start --> EditCode["Edit Code"]
        EditCode --> SaveChanges["Save Changes"]
        SaveChanges --> AutoRebuild["Automatic Rebuild"]
        AutoRebuild --> BrowserRefresh["View in Browser"]
        BrowserRefresh --> EditCode
    end

    subgraph "Production Workflow"
        direction TB
        Install2["npm install"] --> Build["npm run build"]
        Build --> Deploy["Deploy dist/ folder"]
    end
```

Sources: [package.json:6-20]()

## Build Script Implementation Details

Here are the key build scripts implemented in package.json:

- **Clean Script**: `"clean": "rimraf dist"` - Removes the dist directory
- **Prep Script**: `"prep": "copyfiles analytics.js dist && concat node_modules/material-design-lite/material.min.js node_modules/seedrandom/seedrandom.min.js > dist/lib.js"` - Prepares library files
- **Build JavaScript**: `"build-js": "browserify src/playground.ts -p [tsify] | uglifyjs -c > dist/bundle.js"` - Compiles and minifies TypeScript
- **Build CSS**: `"build-css": "concat node_modules/material-design-lite/material.min.css styles.css > dist/bundle.css"` - Bundles CSS files
- **Watch JavaScript**: `"watch-js": "watchify src/playground.ts -p [tsify] -v --debug -o dist/bundle.js"` - Watches and rebuilds JavaScript
- **Build**: `"build": "npm run prep && npm run build-js && npm run build-css && npm run build-html"` - Full build process
- **Watch**: `"watch": "npm run prep && concurrently \"npm run watch-js\" \"npm run watch-css\" \"npm run watch-html\""` - Watch mode for development
- **Serve**: `"serve-watch": "concurrently \"npx serve dist/\" \"npm run watch\""` - Serves files and watches for changes

Sources: [package.json:6-20]()

---

# Page: Build Process

# Build Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [tsconfig.json](tsconfig.json)

</details>



This document provides a detailed explanation of the build system used in TensorFlow Playground, including TypeScript compilation, bundling, and the development workflow. For information about the project's dependencies and how they're used, see [Dependencies](#4.2).

## Overview

The TensorFlow Playground uses a Node.js-based build system to transform source files (TypeScript, CSS, HTML) into browser-ready assets. The build process is managed through npm scripts defined in the package.json file.

```mermaid
flowchart TD
    subgraph "Source Files"
        TS["TypeScript Files (.ts)"]
        CSS["CSS Files"]
        HTML["HTML Files"]
        Assets["Static Assets"]
    end
    
    subgraph "Build Tools"
        Browserify["Browserify + Tsify"]
        UglifyJS["UglifyJS"]
        Concat["Concat"]
        Copyfiles["Copyfiles"]
    end
    
    subgraph "Output Files in dist/"
        Bundle["bundle.js"]
        BundleCSS["bundle.css"]
        IndexHTML["index.html"]
        LibJS["lib.js"]
        AnalyticsJS["analytics.js"]
    end
    
    TS --> Browserify --> UglifyJS --> Bundle
    CSS --> Concat --> BundleCSS
    HTML --> Copyfiles --> IndexHTML
    Assets --> Copyfiles --> AnalyticsJS
    npm["npm scripts"] --> Browserify
    npm --> UglifyJS
    npm --> Concat
    npm --> Copyfiles
```

Sources: [package.json:6-20]()

## Build Scripts

The build process is orchestrated through npm scripts defined in package.json. Here are the key scripts:

| Script | Description |
|--------|-------------|
| `build` | Main build command that runs all build steps |
| `prep` | Prepares files by copying analytics.js and creating lib.js |
| `build-js` | Compiles TypeScript using Browserify and Tsify, then minifies with UglifyJS |
| `build-css` | Concatenates Material Design CSS with custom styles |
| `build-html` | Copies index.html to the distribution directory |
| `clean` | Removes the distribution directory |
| `serve` | Serves the built application |
| `watch` | Watches for changes and rebuilds automatically |
| `serve-watch` | Runs the server while watching for changes |

Sources: [package.json:6-20]()

## TypeScript Compilation Process

TypeScript files are compiled using a combination of Browserify and Tsify. The main entry point is src/playground.ts, which is bundled into a single JavaScript file.

```mermaid
flowchart LR
    subgraph "TypeScript Processing"
        direction TB
        playground["src/playground.ts"]
        imports["Imported TS Modules"]
        playground --> imports
        tsify["Tsify Plugin"]
        tsconfig["tsconfig.json"]
        tsconfig --> tsify
    end
    
    subgraph "JavaScript Processing"
        browserify["Browserify"]
        uglify["UglifyJS"]
    end
    
    playground --> tsify --> browserify --> uglify --> bundle["dist/bundle.js"]
```

Sources: [package.json:14-15](), [tsconfig.json:2-6]()

### TypeScript Configuration

The TypeScript compiler is configured with the following options:

| Option | Value | Description |
|--------|-------|-------------|
| module | commonjs | Use CommonJS module format |
| removeComments | true | Remove comments from compiled code |
| preserveConstEnums | true | Do not erase const enum declarations |

Sources: [tsconfig.json:2-6]()

## Asset Processing

### CSS Processing

CSS files are processed by concatenating the Material Design Lite CSS with the project's custom styles.css file.

```mermaid
flowchart LR
    material["material.min.css"] --> concat["Concat Tool"]
    styles["styles.css"] --> concat
    concat --> bundle["dist/bundle.css"]
```

Sources: [package.json:10-11]()

### Static Assets

Static assets like HTML files and the analytics script are copied directly to the dist directory.

```mermaid
flowchart LR
    index["index.html"] --> copyfiles["Copyfiles Tool"] --> dist_index["dist/index.html"]
    analytics["analytics.js"] --> copyfiles2["Copyfiles Tool"] --> dist_analytics["dist/analytics.js"]
    material_js["material.min.js"] --> concat["Concat Tool"]
    seedrandom["seedrandom.min.js"] --> concat
    concat --> lib["dist/lib.js"]
```

Sources: [package.json:9](), [package.json:12-13]()

## Development Workflow

For development, the project uses various "watch" scripts that monitor file changes and trigger rebuilds automatically.

```mermaid
flowchart TD
    src["Source Files"] --> |Changes| watch["npm run watch"]
    watch --> watchify["Watchify (JS)"]
    watch --> watchcss["Watch CSS"]
    watch --> watchhtml["Watch HTML"]
    
    watchify --> rebuild_js["Rebuild bundle.js"]
    watchcss --> rebuild_css["Rebuild bundle.css"]
    watchhtml --> rebuild_html["Rebuild HTML"]
    
    rebuild_js --> server["Local Dev Server"]
    rebuild_css --> server
    rebuild_html --> server
    
    server --> browser["Browser (Auto-refresh)"]
```

Sources: [package.json:15-17](), [package.json:19]()

### Development Commands

The primary development commands are:

- `npm run start` or `npm run serve-watch`: Starts the development server and watches for changes
- `npm run build`: Performs a full build for production
- `npm run clean`: Cleans the distribution directory

Sources: [package.json:8](), [package.json:16](), [package.json:7]()

## Complete Build Flow

This diagram shows the complete build process from source files to deployment:

```mermaid
flowchart TD
    subgraph "Source Files"
        src_ts["TypeScript Files"]
        src_css["CSS Files"]
        src_html["HTML Files"]
        src_assets["Static Assets"]
    end
    
    subgraph "npm Scripts"
        build["npm run build"]
        clean["npm run clean"]
        prep["npm run prep"]
        build_js["npm run build-js"]
        build_css["npm run build-css"]
        build_html["npm run build-html"]
    end
    
    subgraph "Build Tools"
        browserify["Browserify"]
        tsify["Tsify"]
        uglify["UglifyJS"]
        concat["Concat"]
        copyfiles["Copyfiles"]
    end
    
    subgraph "dist/ Directory"
        bundle_js["bundle.js"]
        bundle_css["bundle.css"]
        index_html["index.html"]
        lib_js["lib.js"]
        analytics_js["analytics.js"]
    end
    
    clean --> build
    build --> prep
    build --> build_js
    build --> build_css
    build --> build_html
    
    prep --> copyfiles
    prep --> concat
    
    build_js --> browserify
    browserify --> tsify
    tsify --> uglify
    
    build_css --> concat
    build_html --> copyfiles
    
    src_ts --> tsify
    src_css --> concat
    src_html --> copyfiles
    src_assets --> copyfiles
    
    uglify --> bundle_js
    concat --> bundle_css
    concat --> lib_js
    copyfiles --> index_html
    copyfiles --> analytics_js
```

Sources: [package.json:6-20]()

## Build Dependencies

The build process relies on several npm packages:

| Dependency | Purpose |
|------------|---------|
| browserify | Bundles JavaScript modules for the browser |
| tsify | TypeScript plugin for Browserify |
| uglify-js | Minifies JavaScript |
| concat | Concatenates files |
| copyfiles | Copies files to the distribution directory |
| rimraf | Cleans directories |
| watchify | Watches for changes with Browserify |
| concurrently | Runs multiple commands concurrently |
| serve | Serves the built application |

Sources: [package.json:21-31]()

## Summary

The build process for TensorFlow Playground follows a standard pattern for TypeScript web applications:

1. Clean the output directory
2. Prepare static assets
3. Compile TypeScript to JavaScript
4. Bundle and minify JavaScript
5. Concatenate CSS files
6. Copy HTML and other assets

This process produces a set of optimized files in the `dist/` directory that are ready to be served to browsers. For development, watch scripts enable a smooth workflow by automatically rebuilding files as they change.

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This document provides a comprehensive overview of the external libraries and tools used by the TensorFlow Playground project. It covers both production dependencies needed for runtime functionality and development dependencies used during the build process. For information about the build process itself, see [Build Process](#4.1).

## Overview of Dependencies

TensorFlow Playground maintains a minimal dependency footprint with only three production dependencies and a focused set of development tools. This approach ensures the application remains lightweight and performant in browser environments.

```mermaid
graph TD
    subgraph "Production Dependencies"
        D3["d3 (^3.5.16)"]
        MDL["material-design-lite (^1.3.0)"]
        SR["seedrandom (^2.4.3)"]
    end
    
    subgraph "Development Dependencies"
        subgraph "Build Tools"
            TS["typescript (^2.9)"]
            Tsify["tsify (^4.0.0)"]
            Browserify["browserify (via tsify)"]
            Uglify["uglify-js (^2.8.29)"]
            Watchify["watchify (^4.0.0)"]
        end
        
        subgraph "Utility Tools"
            Concat["concat (^1.0.3)"]
            Copyfiles["copyfiles (1.0.0)"]
            Rimraf["rimraf (2.5.4)"]
            Concurrent["concurrently (3.1.0)"]
            Serve["serve (^11.3.0)"]
        end
        
        subgraph "Type Definitions"
            D3Types["@types/d3 (^3.5.34)"]
        end
    end
    
    D3 --> App["TensorFlow Playground"]
    MDL --> App
    SR --> App
    
    TS --> BuildProcess["Build Process"]
    Tsify --> BuildProcess
    Uglify --> BuildProcess
    Watchify --> BuildProcess
    D3Types --> BuildProcess
    
    Concat --> BuildProcess
    Copyfiles --> BuildProcess
    Rimraf --> BuildProcess
    Concurrent --> BuildProcess
    Serve --> DevServer["Development Server"]
    
    BuildProcess --> Dist["dist/ (Production Files)"]
    DevServer --> Dist
    
    classDef dependency fill:white,stroke:black,stroke-width:1px;
    class D3,MDL,SR,TS,Tsify,Browserify,Uglify,Watchify,Concat,Copyfiles,Rimraf,Concurrent,Serve,D3Types dependency;
```

Sources: [package.json:1-38]()

## Production Dependencies

The TensorFlow Playground relies on three key libraries for its core functionality:

| Dependency | Version | Purpose |
|------------|---------|---------|
| D3 | ^3.5.16 | Data visualization library used for rendering neural network visualizations and charts |
| Material Design Lite | ^1.3.0 | UI framework providing material design styles and components |
| seedrandom | ^2.4.3 | Seeded random number generator for reproducible results |

### D3 (Data-Driven Documents)

D3.js is the primary visualization engine powering the TensorFlow Playground's interactive elements. It's used for:

1. Creating the neural network visualization
2. Rendering the decision boundary heatmap
3. Plotting training metrics and loss charts
4. Handling user interactions with the visualization

The project specifically uses D3 version 3.5.16, which is important to note as D3 has significant API changes between major versions.

Sources: [package.json:34]()

### Material Design Lite

Material Design Lite provides the UI components and styling for the playground interface. It's used for:

1. Layout grid system
2. Buttons, sliders, and other input controls
3. Card components for sections of the interface
4. Typography and spacing standards

The package uses a concatenated version of the MDL CSS combined with custom styles in the build process.

Sources: [package.json:35](), [package.json:10-11]()

### seedrandom

The seedrandom library enables deterministic random number generation with specific seeds. This is crucial for:

1. Reproducible neural network weight initialization
2. Consistent dataset generation
3. Allowing users to share specific network configurations that behave the same way

This dependency ensures that experiments can be reproduced exactly when shared with others.

Sources: [package.json:36]()

## Integration of Production Dependencies

The following diagram illustrates how the production dependencies integrate with the core components of the application:

```mermaid
graph LR
    subgraph "External Dependencies"
        D3["d3 (^3.5.16)"]
        MDL["material-design-lite (^1.3.0)"]
        SR["seedrandom (^2.4.3)"]
    end
    
    subgraph "Core Application Components"
        NN["Neural Network (nn.ts)"]
        DS["Dataset Generation (dataset.ts)"]
        UI["UI Components (playground.ts)"]
        VIS["Visualizations (heatmap.ts, linechart.ts)"]
        State["State Management (state.ts)"]
    end
    
    D3 --> VIS
    D3 --> UI
    MDL --> UI
    SR --> NN
    SR --> DS
    
    NN --> VIS
    DS --> VIS
    State --> UI
    
    classDef component fill:white,stroke:black,stroke-width:1px;
    class NN,DS,UI,VIS,State,D3,MDL,SR component;
```

Sources: [package.json:33-37]()

## Development Dependencies

TensorFlow Playground uses a set of development tools for building, bundling, and serving the application.

### TypeScript and Compilation Tools

| Tool | Version | Purpose |
|------|---------|---------|
| typescript | ^2.9 | TypeScript compiler for static typing |
| @types/d3 | ^3.5.34 | TypeScript type definitions for D3 |
| tsify | ^4.0.0 | Browserify plugin for TypeScript compilation |
| browserify | (via tsify) | Bundles dependencies for browser use |
| uglify-js | ^2.8.29 | Minifies JavaScript for production |
| watchify | ^4.0.0 | Watches for changes and triggers rebuilds |

TypeScript provides the foundation for static typing and modern JavaScript features. The compilation pipeline uses Browserify with the tsify plugin to compile TypeScript and bundle dependencies, followed by uglify-js for minification in production builds.

The build process is configured in the npm scripts, particularly in the `build-js` and `watch-js` scripts:

- Build JS: `browserify src/playground.ts -p [tsify] | uglifyjs -c > dist/bundle.js`
- Watch JS: `watchify src/playground.ts -p [tsify] -v --debug -o dist/bundle.js`

Sources: [package.json:22-31](), [package.json:14-15]()

### Utility and Build Tools

| Tool | Version | Purpose |
|------|---------|---------|
| concat | ^1.0.3 | Concatenates CSS and library files |
| copyfiles | 1.0.0 | Copies static files to dist directory |
| rimraf | 2.5.4 | Cleans build directories |
| concurrently | 3.1.0 | Runs multiple npm scripts in parallel |
| serve | ^11.3.0 | Local development server |

These utility tools manage the build pipeline and development workflow:

1. **concat** - Creates bundle.css by combining Material Design Lite CSS with custom styles, and creates lib.js from external library files.
2. **copyfiles** - Copies index.html and analytics.js to the dist directory.
3. **rimraf** - Cleans the dist directory before builds.
4. **concurrently** - Enables parallel execution of watch and serve tasks.
5. **serve** - Provides a local development server for testing.

Sources: [package.json:7-19](), [package.json:22-28]()

## Build Process Pipeline

The following diagram illustrates how development dependencies are used in the build process:

```mermaid
flowchart TD
    subgraph "Source Files"
        TS["TypeScript Files (.ts)"]
        CSS["CSS Files (styles.css)"]
        HTML["HTML (index.html)"]
        Analytics["Analytics (analytics.js)"]
    end
    
    subgraph "Build Tools"
        Typescript["typescript"]
        Browserify["browserify + tsify"]
        Uglify["uglify-js"]
        Concat["concat"]
        Copyfiles["copyfiles"]
    end
    
    subgraph "Output Files"
        BundleJS["bundle.js"]
        BundleCSS["bundle.css"]
        IndexHTML["index.html (copied)"]
        Libs["lib.js"]
        AnalyticsOut["analytics.js (copied)"]
    end
    
    TS --> Typescript
    Typescript --> Browserify
    Browserify --> Uglify
    Uglify --> BundleJS
    
    CSS --> Concat
    MDLcss["material-design-lite.css"] --> Concat
    Concat --> BundleCSS
    
    HTML --> Copyfiles
    Copyfiles --> IndexHTML
    
    Analytics --> Copyfiles
    Copyfiles --> AnalyticsOut
    
    MDLjs["material-design-lite.js"] --> Concat
    Seedrandom["seedrandom.js"] --> Concat
    Concat --> Libs
    
    classDef tool fill:white,stroke:black,stroke-width:1px;
    class Typescript,Browserify,Uglify,Concat,Copyfiles tool;
```

Sources: [package.json:6-19]()

## Dependency Versions and Management

TensorFlow Playground uses a mix of flexible (^) and fixed version specifiers for its dependencies:

- Flexible versions (^) allow for updates within the same major version for most dependencies
- Fixed versions (like concurrently 3.1.0) ensure stability for critical build tools

The project uses npm as its package manager, with dependencies defined in package.json and locked down in package-lock.json. This ensures consistent installations across different environments.

### Dependency Resolution

When the application is built, the following resolution process takes place:

1. TypeScript compiles the source code, resolving imports
2. Browserify bundles the compiled code with its dependencies (like D3)
3. Production dependencies are included in the final bundle.js or referenced separately (lib.js)
4. Material Design Lite CSS is bundled with custom styles into bundle.css

Sources: [package.json:1-38](), [package-lock.json:1-100]()

## Dependencies in the Runtime Environment

At runtime, the application depends on these external files:

```mermaid
graph TD
    subgraph "Browser Environment"
        HTML["index.html"]
        
        subgraph "JavaScript Files"
            Bundle["bundle.js (Application Code)"]
            Lib["lib.js (External Libraries)"]
            Analytics["analytics.js"]
        end
        
        subgraph "CSS Files"
            BundleCSS["bundle.css"]
        end
    end
    
    HTML --> Bundle
    HTML --> Lib
    HTML --> Analytics
    HTML --> BundleCSS
    
    subgraph "External Libraries in lib.js"
        MDL["material-design-lite"]
        SR["seedrandom"]
    end
    
    subgraph "Dependencies in bundle.js"
        D3["d3 library"]
    end
    
    Lib --> MDL
    Lib --> SR
    Bundle --> D3
    
    classDef file fill:white,stroke:black,stroke-width:1px;
    class HTML,Bundle,Lib,Analytics,BundleCSS,MDL,SR,D3 file;
```

Sources: [package.json:9](), [package.json:14-15]()

## Conclusion

TensorFlow Playground maintains a streamlined dependency structure with:

1. **Three key production dependencies**:
   - D3 for visualization
   - Material Design Lite for UI
   - seedrandom for deterministic random number generation

2. **Focused development tools**:
   - TypeScript-based build pipeline
   - Efficient bundling and minification
   - Development utility tools

This approach ensures the application remains lightweight, performant, and maintainable.

---

# Page: Developer Guide

# Developer Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)

</details>



## Purpose and Scope

This guide is intended for developers who want to contribute to or modify the TensorFlow Playground codebase. It covers development environment setup, code structure, and development workflows. For information about using the playground as an end user, see [TensorFlow Playground Overview](#1). For details about the core functionality, see [Core Functionality](#3).

## Development Environment Setup

### Prerequisites

Before working with the TensorFlow Playground codebase, ensure you have:

- [Node.js](https://nodejs.org/) (version 12 or later recommended)
- npm (comes with Node.js)
- Git

### Getting Started

1. Clone the repository:
   ```bash
   git clone https://github.com/tensorflow/playground.git
   cd playground
   ```

2. Install dependencies:
   ```bash
   npm i
   ```

3. Build the project:
   ```bash
   npm run build
   ```

4. Run the local development server:
   ```bash
   npm run serve
   ```

For active development with automatic rebuilding when files change:
```bash
npm run serve-watch
```

Sources: [README.md:10-18]()

## Development Workflow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Install Dependencies<br>(npm i)"]
    B --> C["Build Project<br>(npm run build)"]
    C --> D["Run Local Server<br>(npm run serve)"]
    
    subgraph "Development Cycle"
        E["Edit Source Files<br>(TypeScript, HTML, CSS)"] --> F["Automatic Rebuild<br>(npm run serve-watch)"]
        F --> G["View Changes<br>(Browser)"]
        G --> E
    end
    
    D --> E
    
    subgraph "Production Deployment"
        H["Build for Production<br>(npm run build)"] --> I["Deploy to GitHub Pages<br>(git subtree push)"]
    end
    
    G --> H
```

Sources: [README.md:10-21]()

## Project Structure

The TensorFlow Playground codebase is organized as follows:

```mermaid
graph TD
    subgraph "Source Code"
        S["src/"] --> TS["TypeScript Files (.ts)"]
        S --> HTML["HTML Templates"]
        S --> CSS["CSS Styles"]
    end
    
    subgraph "Build Output"
        D["dist/"] --> BJS["bundle.js"]
        D --> BCSS["bundle.css"]
        D --> IHTML["index.html"]
    end
    
    subgraph "Configuration"
        PKG["package.json"] --> Scripts["Build Scripts"]
        PKG --> Deps["Dependencies"]
        TSC["tsconfig.json"] --> TSConfig["TypeScript Configuration"]
    end
    
    S -- "npm run build" --> D
```

Sources: [README.md:11-14](), [.gitignore:1-4]()

## Key Components and Code Organization

The playground is built with a modular architecture. Here's how the main components are organized:

```mermaid
graph TD
    P["playground.ts"] --> |"Main controller"| NN["nn.ts"]
    P --> |"Data generation"| DS["dataset.ts"]
    P --> |"State management"| SM["state.ts"]
    P --> |"Visualization"| VIZ["visualizations/"]
    
    VIZ --> HM["heatmap.ts"]
    VIZ --> LC["linechart.ts"]
    
    NN --> NODE["Node class"]
    NN --> LINK["Link class"]
    NN --> FP["forwardProp()"]
    NN --> BP["backProp()"]
    
    DS --> CDS["Classification Datasets"]
    DS --> RDS["Regression Datasets"]
    
    SM --> SER["Serialization"]
    SM --> URL["URL Parameters"]
```

### Core Component Interactions

The following diagram illustrates how components interact during the training process:

```mermaid
sequenceDiagram
    participant UI as "User Interface"
    participant PG as "playground.ts"
    participant NN as "nn.ts"
    participant DS as "dataset.ts"
    participant VIZ as "Visualizations"
    
    UI->>PG: User changes parameter
    PG->>SM: Update state
    PG->>DS: Generate dataset
    DS->>PG: Return training data
    PG->>NN: Initialize network
    
    loop Training iteration
        PG->>NN: Run training step
        NN->>NN: Forward propagation
        NN->>NN: Backward propagation
        NN->>NN: Update weights
        NN->>PG: Return results
        PG->>VIZ: Update visualizations
        VIZ->>UI: Render updated view
    end
```

## Adding New Features

When adding new features to the TensorFlow Playground, follow these guidelines:

### Adding a New Dataset

1. Locate the dataset generator in `dataset.ts`
2. Create a new function that implements the dataset interface
3. Register the new dataset in the state management system
4. Update the UI to display the new dataset option

### Adding a New Neural Network Feature

1. Make modifications to `nn.ts` for core neural network functionality
2. Update state management in `state.ts` to persist new parameters
3. Add UI controls in the HTML/CSS templates
4. Update visualizations to reflect the new feature

### Adding a New Visualization

1. Create a new visualization module in the `visualizations/` directory
2. Implement the drawing and update logic
3. Connect the visualization to the training process in `playground.ts`
4. Add UI elements to allow users to interact with the visualization

## Building for Production

When you're ready to deploy your changes:

1. Ensure all changes are committed to your branch
2. Run a production build:
   ```bash
   npm run build
   ```
3. For repository owners, deploy to GitHub Pages:
   ```bash
   git subtree push --prefix dist origin gh-pages
   ```

Sources: [README.md:20-21]()

## Contribution Guidelines

Before contributing to the project:

1. Review the contribution guidelines file referenced in the README
2. Create a new branch for your changes
3. Make your changes following the code style of the project
4. Write tests if applicable
5. Ensure all tests pass with `npm test`
6. Submit a pull request with a clear description of your changes

Sources: [README.md:7]()

## Troubleshooting

Common issues you might encounter during development:

| Issue | Possible Solution |
|-------|-------------------|
| Build fails | Run `npm i` to ensure all dependencies are installed |
| Changes not reflecting | Ensure you're running `npm run serve-watch` for auto-rebuilding |
| TypeScript errors | Check `tsconfig.json` settings and verify type definitions |
| Visualization not updating | Check browser console for errors and verify data flow |

## Debugging Tips

1. Use browser developer tools to inspect network requests, JavaScript execution, and DOM elements
2. Add console.log statements in key functions to trace data flow
3. Use breakpoints in browser dev tools to step through code execution
4. Check the state serialization in the URL to understand the current configuration

---

# Page: Setup and Development

# Setup and Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides technical instructions for setting up a development environment and working with the TensorFlow Playground codebase. It covers prerequisites, installation steps, development workflow, and build process details.

For information about the codebase structure and organization, see [Code Structure](#5.2).

## Prerequisites

Before beginning development on the TensorFlow Playground, you need:

- Node.js
- npm (included with Node.js)
- Git (for version control)

## Installation and Setup

To set up your development environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/tensorflow/playground.git
   cd playground
   ```

2. Install dependencies:
   ```bash
   npm i
   ```

This installs all required dependencies defined in `package.json`.

### Development Environment Setup Diagram

```mermaid
graph TD
    subgraph "Prerequisites"
        Node["Node.js"]
        NPM["npm"]
        Git["Git"]
    end
    
    subgraph "Setup Process"
        Clone["Clone Repository"]
        Install["npm i"]
    end
    
    subgraph "Dependencies"
        Deps["Runtime Dependencies"]
        DevDeps["Development Dependencies"]
    end
    
    Clone --> Install
    Install --> Deps
    Install --> DevDeps
    
    Deps --> D3["d3 (v3.5.16)"]
    Deps --> MDL["material-design-lite"]
    Deps --> Seedrandom["seedrandom"]
    
    DevDeps --> TypeScript["typescript"]
    DevDeps --> Tsify["tsify"]
    DevDeps --> Browserify["browserify"]
    DevDeps --> Watchify["watchify"]
    DevDeps --> Serve["serve"]
    DevDeps --> Concat["concat"]
    DevDeps --> Uglify["uglify-js"]
```

Sources: [package.json:21-37](), [README.md:11-13]()

## Development Workflow

The development workflow is streamlined to provide fast feedback during development:

### Key Development Commands

| Command | Description |
|---------|-------------|
| `npm run build` | Compiles the app and places output in `dist/` directory |
| `npm run serve` | Serves files from the `dist/` directory |
| `npm run serve-watch` | Starts development server with auto-recompilation |
| `npm run clean` | Removes the `dist/` directory |

For active development, the recommended command is `npm run serve-watch`, which:
1. Prepares library files
2. Watches source files for changes
3. Automatically recompiles when files change
4. Serves the application on a local web server

### Development Workflow Diagram

```mermaid
graph TD
    Dev["Developer"] --> EditSource["Edit Source Files"]
    EditSource --> ServeWatch["npm run serve-watch"]
    
    subgraph "npm run serve-watch"
        Concurrently["concurrently"]
        Concurrently --> Serve["npx serve dist/"]
        Concurrently --> Watch["npm run watch"]
        
        Watch --> Prep["npm run prep"]
        Watch --> WatchJS["npm run watch-js"]
        Watch --> WatchCSS["npm run watch-css"]
        Watch --> WatchHTML["npm run watch-html"]
        
        WatchJS --> Watchify["watchify src/playground.ts"]
        WatchCSS --> ConcatCSS["concat CSS files"]
        WatchHTML --> CopyHTML["concat index.html"]
    end
    
    Watchify --> BundleJS["dist/bundle.js"]
    ConcatCSS --> BundleCSS["dist/bundle.css"]
    CopyHTML --> IndexHTML["dist/index.html"]
    
    BundleJS --> Browser["Browser Refresh"]
    BundleCSS --> Browser
    IndexHTML --> Browser
    
    Browser --> Dev
```

Sources: [package.json:6-20](), [README.md:16-18]()

## Build System

The TensorFlow Playground uses npm scripts for its build system. The main build process is defined in `package.json` and consists of several steps.

### Build Process Diagram

```mermaid
flowchart TD
    subgraph "Source Files"
        TS["TypeScript Files (.ts)"]
        HTML["index.html"]
        CSS["styles.css"]
        ANALYTICS["analytics.js"]
        LIBS["External Libraries"]
    end
    
    subgraph "npm Scripts"
        BUILD["npm run build"]
        PREP["npm run prep"]
        BUILD_JS["npm run build-js"]
        BUILD_CSS["npm run build-css"]
        BUILD_HTML["npm run build-html"]
    end
    
    subgraph "Build Process Tools"
        BROWSERIFY["browserify + tsify"]
        UGLIFY["uglifyjs -c"]
        CONCAT_CSS["concat"]
        COPYFILES["copyfiles"]
        CONCAT_LIBS["concat"]
    end
    
    subgraph "Distribution Files"
        BUNDLE_JS["bundle.js"]
        BUNDLE_CSS["bundle.css"]
        INDEX_HTML["index.html"]
        LIB_JS["lib.js"]
        ANALYTICS_DIST["analytics.js"]
    end
    
    BUILD --> PREP
    BUILD --> BUILD_JS
    BUILD --> BUILD_CSS
    BUILD --> BUILD_HTML
    
    TS --> BUILD_JS
    BUILD_JS --> BROWSERIFY
    BROWSERIFY --> UGLIFY
    UGLIFY --> BUNDLE_JS
    
    CSS --> BUILD_CSS
    BUILD_CSS --> CONCAT_CSS
    CONCAT_CSS --> BUNDLE_CSS
    
    HTML --> BUILD_HTML
    BUILD_HTML --> COPYFILES
    COPYFILES --> INDEX_HTML
    
    ANALYTICS --> PREP
    LIBS --> PREP
    PREP --> CONCAT_LIBS
    PREP --> COPYFILES
    CONCAT_LIBS --> LIB_JS
    COPYFILES --> ANALYTICS_DIST
```

Sources: [package.json:6-20]()

## Project Structure

The TensorFlow Playground codebase has a straightforward structure with source files in the root and `src/` directories, and compiled output in the `dist/` directory.

### Project Structure Diagram

```mermaid
graph TD
    ProjectRoot["Project Root"] --> Config["Configuration Files"]
    ProjectRoot --> Source["Source Files"]
    ProjectRoot --> Output["Output Directory"]
    
    Config --> PackageJSON["package.json"]
    Config --> TSCONFIG["tsconfig.json"]
    
    Source --> SRC["src/"]
    Source --> STYLES["styles.css"]
    Source --> INDEX["index.html"]
    Source --> ANALYTICS["analytics.js"]
    
    SRC --> PLAYGROUND["playground.ts (Main Entry)"]
    SRC --> NN["nn.ts (Neural Network)"]
    SRC --> DATASET["dataset.ts (Dataset Generation)"]
    SRC --> STATE["state.ts (State Management)"]
    SRC --> HEATMAP["heatmap.ts (Visualization)"]
    SRC --> LINECHART["linechart.ts (Visualization)"]
    
    Output --> DIST["dist/"]
    DIST --> BUNDLE_JS["bundle.js"]
    DIST --> BUNDLE_CSS["bundle.css"]
    DIST --> INDEX_DIST["index.html"]
    DIST --> LIB_JS["lib.js"]
    DIST --> ANALYTICS_DIST["analytics.js"]
```

Sources: Structure derived from [package.json:7-19](), [README.md:11-14]()

### Key Files and Their Purposes

| File | Purpose |
|------|---------|
| `package.json` | Defines project dependencies and build scripts |
| `tsconfig.json` | TypeScript compiler configuration |
| `src/playground.ts` | Main application entry point |
| `src/nn.ts` | Neural network implementation |
| `src/dataset.ts` | Dataset generation |
| `src/state.ts` | Application state management |
| `src/heatmap.ts` | Heatmap visualization |
| `src/linechart.ts` | Line chart visualization |
| `styles.css` | Main stylesheet |
| `index.html` | Main HTML document |
| `analytics.js` | Analytics tracking |

## Development Process

The recommended development process follows these steps:

1. Set up your development environment as described above
2. Run `npm run serve-watch` to start the development server
3. Make changes to the source files
4. Watch the browser automatically refresh to see your changes
5. Repeat steps 3-4 until you're satisfied with your changes
6. Run `npm run build` to create a production build

### Build Script Details

The build scripts work as follows:

- `npm run build-js`: Uses Browserify with Tsify plugin to compile TypeScript files. The entry point is `src/playground.ts`. The output is minified using UglifyJS.
- `npm run build-css`: Concatenates Material Design Lite CSS with the project's custom styles.
- `npm run build-html`: Copies the HTML file to the output directory.
- `npm run prep`: Copies analytics.js and concatenates external JavaScript libraries.

## Deployment

To deploy the application to GitHub Pages:

```bash
git subtree push --prefix dist origin gh-pages
```

This pushes the contents of the `dist/` directory to the `gh-pages` branch, which GitHub automatically serves.

Sources: [README.md:20-21]()

## Troubleshooting

If you encounter issues during development:

- **Missing dependencies**: Run `npm i` to ensure all dependencies are installed
- **Build errors**: Try `npm run clean` followed by `npm run build` to start fresh
- **Watcher not detecting changes**: Try stopping and restarting `npm run serve-watch`

For more detailed information about the codebase structure, see [Code Structure](#5.2).

---

# Page: Code Structure

# Code Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [analytics.js](analytics.js)
- [index.html](index.html)
- [src/playground.ts](src/playground.ts)

</details>



This document provides a comprehensive overview of the TensorFlow Playground codebase organization, designed to help developers navigate and understand the project's architecture. It describes the high-level structure, key components, and relationships between various parts of the system.

For information about setting up a development environment, see [Setup and Development](#5.1).

Sources: [index.html](), [src/playground.ts](), [.gitignore]()

## High-Level Architecture

TensorFlow Playground is structured as a client-side web application with a modular architecture. The codebase follows TypeScript-based organization with clear separation between UI components, neural network functionality, and visualization elements.

### System Architecture Diagram

```mermaid
graph TD
    subgraph "Frontend Layer"
        UI["User Interface\n(index.html)"]
        CSS["Styles\n(bundle.css)"]
        JS["JavaScript\n(bundle.js)"]
    end
    
    subgraph "Core Components"
        NNEngine["Neural Network Engine\n(nn.ts)"]
        DatasetGen["Dataset Generation\n(dataset.ts)"]
        StateManager["State Management\n(state.ts)"]
        Visualization["Visualizations\n(heatmap.ts, linechart.ts)"]
    end
    
    subgraph "Application Controller"
        Playground["Main Controller\n(playground.ts)"]
    end
    
    UI --> JS
    JS --> Playground
    Playground --> NNEngine
    Playground --> DatasetGen
    Playground --> StateManager
    Playground --> Visualization
    NNEngine --> Visualization
    StateManager --> UI
    Visualization --> UI
```

Sources: [index.html:37-42](), [src/playground.ts:16-30]()

## Directory Structure

The repository has a straightforward organization:

| Directory/File | Description |
|----------------|-------------|
| `/` | Root directory containing HTML files and configuration |
| `/src` | Contains all TypeScript source code files |
| `/dist` | Output directory for compiled JavaScript (not in repo) |

Sources: [.gitignore:1-2]()

## Key Files

The codebase is organized into several key files, each with a specific responsibility:

| File | Purpose |
|------|---------|
| `index.html` | Main HTML entry point defining the UI structure |
| `src/playground.ts` | Main application controller that orchestrates all components |
| `src/nn.ts` | Neural network implementation (nodes, links, propagation) |
| `src/dataset.ts` | Dataset generation for classification and regression problems |
| `src/state.ts` | Application state management and serialization |
| `src/heatmap.ts` | Heatmap visualization for decision boundaries |
| `src/linechart.ts` | Line chart visualization for loss tracking |
| `analytics.js` | Google Analytics integration |

Sources: [src/playground.ts:16-30](), [index.html:39-41](), [index.html:397-399]()

### Code Structure Diagram

```mermaid
graph TD
    subgraph "Entry Points"
        index["index.html"]
        bundle["bundle.js"]
    end
    
    subgraph "Core TypeScript Files"
        playground["playground.ts"]
        nn["nn.ts"]
        dataset["dataset.ts\n(Example2D, shuffle)"]
        state["state.ts\n(State, datasets, problems)"]
        heatmap["heatmap.ts\n(HeatMap, reduceMatrix)"]
        linechart["linechart.ts\n(AppendingLineChart)"]
    end
    
    index --> bundle
    bundle --> playground
    
    playground --> nn
    playground --> dataset
    playground --> state
    playground --> heatmap
    playground --> linechart

    %% Import relationships shown from playground.ts
    nn -- "imported by" --> playground
    dataset -- "imported by" --> playground
    state -- "imported by" --> playground
    heatmap -- "imported by" --> playground
    linechart -- "imported by" --> playground
```

Sources: [src/playground.ts:16-30]()

## UI Components

The UI is defined in `index.html` and is structured into several main sections:

```mermaid
graph TD
    subgraph "Root UI Components"
        header["Header\n(<header>)"]
        topControls["Top Controls\n(#top-controls)"]
        mainPart["Main Part\n(#main-part)"]
        article["Article Text\n(#article-text)"]
        footer["Footer\n(<footer>)"]
    end
    
    subgraph "Main Part Sections"
        dataCol["Data Column\n(.column.data)"]
        featuresCol["Features Column\n(.column.features)"]
        hiddenLayersCol["Hidden Layers\n(.column.hidden-layers)"]
        outputCol["Output Column\n(.column.output)"]
    end
    
    mainPart --> dataCol
    mainPart --> featuresCol
    mainPart --> hiddenLayersCol
    mainPart --> outputCol
```

Sources: [index.html:52-54](), [index.html:57-141](), [index.html:144-310](), [index.html:322-361](), [index.html:364-396]()

### Top Controls Section
Contains controls for:
- Playback (reset, play/pause, step buttons)
- Learning rate selection
- Activation function selection
- Regularization options
- Problem type selection

Sources: [index.html:57-141]()

### Main Content Sections
- **Data Column**: Dataset selection and generation controls
- **Features Column**: Network visualization and feature inputs
- **Hidden Layers Column**: Controls for adding/removing hidden layers
- **Output Column**: Loss metrics and decision boundary visualization

Sources: [index.html:147-198](), [index.html:199-243](), [index.html:245-260](), [index.html:262-309]()

## Core Components

### Neural Network Engine

The neural network implementation resides in `nn.ts` and is imported into the main controller:

```mermaid
graph TD
    subgraph "Neural Network Engine"
        buildNetwork["buildNetwork()"]
        node["Node class"]
        link["Link class"]
        forwardProp["forwardProp()"]
        backProp["backProp()"]
        updateWeights["updateWeights()"]
    end
    
    buildNetwork --> node
    buildNetwork --> link
    node --> forwardProp
    link --> forwardProp
    forwardProp --> backProp
    backProp --> updateWeights
```

The network is constructed in the `reset()` function with a configurable architecture defined by the application state:

Sources: [src/playground.ts:956-959]()

### Dataset Generation

The dataset module provides functionality to generate different types of training data:

```mermaid
graph TD
    subgraph "Dataset Generation"
        datasets["datasets object"]
        regDatasets["regDatasets object"]
        generateData["generateData()"]
        shuffle["shuffle()"]
        example2D["Example2D interface"]
    end
    
    datasets --> generateData
    regDatasets --> generateData
    example2D --> generateData
    generateData --> shuffle
```

Key functionality includes:
- Classification datasets (circle, xor, gaussian, spiral)
- Regression datasets (plane, multi-gaussian)
- Data shuffling and splitting into training/test sets
- Configurable noise levels

Sources: [src/playground.ts:1067-1088](), [src/playground.ts:28]()

### State Management

The state management system handles the application configuration and serialization:

```mermaid
graph TD
    subgraph "State Management"
        state["State class"]
        deserializeState["deserializeState()"]
        serialize["serialize()"]
        getHiddenProps["getHiddenProps()"]
    end
    
    deserializeState --> state
    state --> serialize
    state --> getHiddenProps
```

State includes:
- Network parameters (learning rate, activation, regularization)
- Dataset configuration (type, noise, train/test split)
- UI state (hidden properties, selected options)
- Serialization to URL parameters for sharing configurations

Sources: [src/playground.ts:18-27](), [src/playground.ts:144](), [src/playground.ts:942]()

### Visualization Components

Multiple visualization components work together to display the neural network and its behavior:

```mermaid
graph TD
    subgraph "Visualization Components"
        heatMap["HeatMap class"]
        lineChart["AppendingLineChart"]
        drawNetwork["drawNetwork()"]
        updateUI["updateUI()"]
        updateDecisionBoundary["updateDecisionBoundary()"]
    end
    
    heatMap --> updateUI
    lineChart --> updateUI
    drawNetwork --> updateUI
    updateDecisionBoundary --> updateUI
```

Key visualization elements:
- Network diagram showing nodes, links, and weights
- Heatmap visualization for decision boundaries
- Line chart tracking loss over time
- Interactive node outputs and weight displays

Sources: [src/playground.ts:17](), [src/playground.ts:29](), [src/playground.ts:175-176](), [src/playground.ts:538-655](), [src/playground.ts:796-838](), [src/playground.ts:851-887]()

## Application Flow

The TensorFlow Playground follows a specific execution flow:

```mermaid
sequenceDiagram
    participant HTML as "index.html"
    participant JS as "bundle.js"
    participant Playground as "playground.ts"
    participant State as "state.ts"
    participant NN as "nn.ts"
    participant Viz as "Visualization"
    
    HTML->>JS: Load application
    JS->>Playground: Execute main code
    Playground->>State: deserializeState()
    Playground->>Playground: makeGUI()
    Playground->>Playground: generateData()
    Playground->>Playground: reset()
    Playground->>NN: buildNetwork()
    Playground->>Viz: updateUI()
    
    Note over Playground,Viz: User interaction cycle
    
    Playground->>State: Update state
    Playground->>Playground: reset()
    Playground->>NN: buildNetwork()
    Playground->>Viz: updateUI()
    
    Note over Playground,Viz: Training cycle
    
    Playground->>Playground: oneStep()
    Playground->>NN: forwardProp()
    Playground->>NN: backProp()
    Playground->>NN: updateWeights()
    Playground->>Viz: updateUI()
```

Sources: [src/playground.ts:1116-1121](), [src/playground.ts:909-923](), [src/playground.ts:940-964]()

### Initialization

The application initializes through these steps:
1. State deserialization from URL parameters
2. UI initialization with event handlers
3. Dataset generation
4. Network creation
5. Initial visualization

Sources: [src/playground.ts:1116-1121]()

### Training Process

The training process follows these steps:
1. Process each training example in batches
2. Forward propagation to compute outputs
3. Backward propagation to compute gradients
4. Weight updates based on learning rate and regularization
5. Loss computation
6. UI updates to reflect changes

Sources: [src/playground.ts:909-923]()

## UI Interaction System

User interactions are handled through a comprehensive event handling system:

```mermaid
graph TD
    subgraph "UI Controls"
        reset["Reset Button"]
        playPause["Play/Pause Button"]
        step["Step Button"]
        regenData["Regenerate Data Button"]
        datasetSelect["Dataset Selection"]
        layerControls["Layer Controls"]
        paramControls["Parameter Controls"]
    end
    
    subgraph "Event Handlers"
        makeGUI["makeGUI()"]
        resetHandler["reset()"]
        playerHandler["player.playOrPause()"]
        stepHandler["oneStep()"]
        dataGenHandler["generateData()"]
        paramChangeHandler["parametersChanged = true"]
    end
    
    subgraph "State Updates"
        state["State object"]
        serialize["state.serialize()"]
    end
    
    reset --> resetHandler
    playPause --> playerHandler
    step --> stepHandler
    regenData --> dataGenHandler
    datasetSelect --> paramChangeHandler
    layerControls --> paramChangeHandler
    paramControls --> paramChangeHandler
    
    resetHandler --> state
    playerHandler --> state
    stepHandler --> state
    dataGenHandler --> state
    paramChangeHandler --> state
    
    state --> serialize
```

Sources: [src/playground.ts:179-206](), [src/playground.ts:210-245](), [src/playground.ts:247-265](), [src/playground.ts:267-364]()

The event system:
1. Captures user interactions through event listeners
2. Updates the application state
3. Triggers network rebuilding when needed
4. Updates visualizations to reflect changes

## Summary

The TensorFlow Playground codebase is organized around a modular architecture with clear separation of concerns:

1. **Main Controller** (`playground.ts`): Orchestrates all components
2. **Neural Network Engine** (`nn.ts`): Implements the neural network functionality
3. **Dataset Generation** (`dataset.ts`): Creates training and testing data
4. **State Management** (`state.ts`): Handles application configuration
5. **Visualization Components** (`heatmap.ts`, `linechart.ts`): Render visual representations
6. **UI** (`index.html`): Provides user interface and controls

This structure facilitates maintenance and extension of the codebase while providing a clean separation between the neural network implementation and its visualization.

Sources: [src/playground.ts:16-30](), [index.html]()