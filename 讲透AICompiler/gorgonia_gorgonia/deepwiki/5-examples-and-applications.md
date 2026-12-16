<!-- source: DeepWiki mcp.deepwiki.com · repo gorgonia/gorgonia · page 5 Examples and Applications · fetched 2026-11-17 -->

# Examples and Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/charRNN/corpus.go](examples/charRNN/corpus.go)
- [examples/charRNN/main.go](examples/charRNN/main.go)
- [examples/charRNN/model.go](examples/charRNN/model.go)
- [examples/charRNN/util.go](examples/charRNN/util.go)
- [examples/charRNN/vocab.go](examples/charRNN/vocab.go)
- [examples/convnet/main.go](examples/convnet/main.go)
- [examples/logisticregression/main.go](examples/logisticregression/main.go)
- [operatorPointwise_binary_const.go](operatorPointwise_binary_const.go)
- [perf.go](perf.go)

</details>



This page provides an overview of the example applications in Gorgonia and demonstrates how to build practical machine learning systems using the library. These examples serve as both learning resources and starting points for your own applications. For information about the core components that these examples build upon, see [Core Components](#2).

## Overview of Examples

Gorgonia includes several example applications that showcase different types of machine learning models and techniques:

1. **Logistic Regression**: A simple binary classification model
2. **Convolutional Neural Network**: Image classification using MNIST data
3. **Character-Level RNN**: Text generation using a recurrent neural network

These examples demonstrate the progression from simple to more complex models, all implemented using Gorgonia's computational graph system.

```mermaid
flowchart LR
    subgraph "Examples by Complexity"
        direction TB
        A["Logistic Regression"] -->|Increases complexity| B["Convolutional Neural Network"]
        B -->|Increases complexity| C["Character-Level RNN"]
    end

    subgraph "Machine Learning Concepts"
        direction TB
        D["Classification"] --- A
        E["Computer Vision"] --- B
        F["Natural Language Processing"] --- C
    end
```

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/main.go](examples/charRNN/main.go)

## Common Implementation Pattern

All Gorgonia examples follow a similar implementation pattern, which reflects the library's approach to building machine learning models:

```mermaid
flowchart TD
    A["Define Graph Structure"] --> B["Create Nodes for Inputs/Outputs"]
    B --> C["Define Operations/Model Architecture"]
    C --> D["Specify Loss Function"]
    D --> E["Calculate Gradients with Backpropagation"]
    E --> F["Create Execution Engine (TapeMachine/LispMachine)"]
    F --> G["Training Loop"]
    G --> H["Run Forward Pass"]
    H --> I["Update Weights using Solver"]
    I -->|Next batch/epoch| G
```

Sources: [examples/logisticregression/main.go:73-117](examples/logisticregression/main.go), [examples/convnet/main.go:196-234](examples/convnet/main.go)

## Logistic Regression Example

The logistic regression example demonstrates binary classification on a synthetic dataset. It's the simplest example and illustrates the core workflow of creating and training models in Gorgonia.

### Model Architecture

```mermaid
graph TD
    subgraph "Logistic Regression Model"
        X["Input Features (x)"] --> XWMB["Linear: x*w + b"]
        XWMB --> PROB["Sigmoid Activation"]
        PROB --> PRED["Prediction (> 0.5)"]
        
        PROB --> CE["Cross Entropy Loss"]
        Y["Target Values (y)"] --> CE
        
        W["Weights (w)"] --> XWMB
        B["Bias (b)"] --> XWMB
        
        W --> SQ["Square of Weights"]
        SQ --> REG["L2 Regularization"]
        
        CE --> COST["Total Cost"]
        REG --> COST
        
        COST --> GRADS["Gradients"]
        GRADS --> UPDATE["Weight Updates"]
    end
```

### Key Components

- **Graph Creation**: Builds a computational graph with input, output, weights, and bias nodes
- **Model Definition**: Implements logistic regression as `sigmoid(x*w + b)`
- **Loss Function**: Uses binary cross-entropy with L2 regularization to prevent overfitting
- **Training Loop**: Updates weights using gradient descent
- **Prediction**: Applies a threshold to the sigmoid output for binary classification

### Code Structure

The example uses the following key parts of Gorgonia:

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `NewGraph()` | Creates the computational graph | [examples/logisticregression/main.go:79](examples/logisticregression/main.go) |
| `NewMatrix/NewVector/NewScalar` | Creates tensor nodes | [examples/logisticregression/main.go:80-84](examples/logisticregression/main.go) |
| `Add/Mul/Sub/HadamardProd` | Defines arithmetic operations | [examples/logisticregression/main.go:90-113](examples/logisticregression/main.go) |
| `Sigmoid` | Activation function | [examples/logisticregression/main.go:92](examples/logisticregression/main.go) |
| `Grad` | Computes gradients for backpropagation | [examples/logisticregression/main.go:130](examples/logisticregression/main.go) |
| `CompileFunction` | Creates an executable program | [examples/logisticregression/main.go:151](examples/logisticregression/main.go) |
| `NewTapeMachine` | Creates execution engine | [examples/logisticregression/main.go:155](examples/logisticregression/main.go) |

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go)

## Convolutional Neural Network Example

The CNN example implements a convolutional neural network for classifying handwritten digits from the MNIST dataset. This example showcases Gorgonia's capabilities for computer vision tasks.

### Model Architecture

```mermaid
graph TD
    subgraph "CNN Architecture"
        IN["Input Image (28x28)"] --> CONV1["Convolution Layer 1 (32 filters)"]
        CONV1 --> RELU1["ReLU Activation"]
        RELU1 --> POOL1["Max Pooling 2x2"]
        POOL1 --> DROP1["Dropout (0.2)"]
        
        DROP1 --> CONV2["Convolution Layer 2 (64 filters)"]
        CONV2 --> RELU2["ReLU Activation"]
        RELU2 --> POOL2["Max Pooling 2x2"]
        POOL2 --> DROP2["Dropout (0.2)"]
        
        DROP2 --> CONV3["Convolution Layer 3 (128 filters)"]
        CONV3 --> RELU3["ReLU Activation"]
        RELU3 --> POOL3["Max Pooling 2x2"]
        POOL3 --> RESHAPE["Reshape to Vector"]
        RESHAPE --> DROP3["Dropout (0.2)"]
        
        DROP3 --> FC1["Fully Connected (625 units)"]
        FC1 --> RELU4["ReLU Activation"]
        RELU4 --> DROP4["Dropout (0.55)"]
        
        DROP4 --> FC2["Output Layer (10 units)"]
        FC2 --> SOFTMAX["SoftMax"]
    end
```

### Network Implementation

The CNN is implemented as a struct with methods for defining the network architecture and forward pass:

```mermaid
classDiagram
    class convnet {
        g *ExprGraph
        w0, w1, w2, w3, w4 *Node
        d0, d1, d2, d3 float64
        out *Node
        +learnables() Nodes
        +fwd(x *Node) error
    }

    convnet --o ExprGraph : "contains"
    convnet --o Node : "contains weights"
```

### Key Components

- **Layer Definition**: Implements convolutional, pooling, and fully connected layers
- **Data Processing**: Reshapes MNIST data into the appropriate format (batch, channels, height, width)
- **Training**: Uses RMSProp optimizer with batched training
- **Cost Function**: Applies negative log-likelihood loss
- **Execution**: Uses `TapeMachine` for executing the computational graph

### Code Structure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `Conv2d` | Convolutional operation | [examples/convnet/main.go:92](examples/convnet/main.go) |
| `MaxPool2D` | Pooling operation | [examples/convnet/main.go:98](examples/convnet/main.go) |
| `Dropout` | Regularization technique | [examples/convnet/main.go:102](examples/convnet/main.go) |
| `Reshape` | Tensor reshaping | [examples/convnet/main.go:133](examples/convnet/main.go) |
| `SoftMax` | Output activation | [examples/convnet/main.go:157](examples/convnet/main.go) |
| `NewRMSPropSolver` | Optimization algorithm | [examples/convnet/main.go:234](examples/convnet/main.go) |

Sources: [examples/convnet/main.go](examples/convnet/main.go)

## Character-Level RNN Example

The character-level RNN example demonstrates a Long Short-Term Memory (LSTM) network for generating text character by character. This example showcases Gorgonia's capabilities for sequence modeling and natural language processing.

### Model Architecture

```mermaid
graph TD
    subgraph "Character RNN Architecture"
        direction LR
        IN["Input Character"] --> EMB["Embedding Layer"]
        EMB --> LSTM["LSTM Layer(s)"]
        
        subgraph "LSTM Cell"
            direction TB
            I["Input Gate"] 
            F["Forget Gate"]
            O["Output Gate"]
            C["Cell Write"]
            
            I --> IC["Cell State Update"]
            F --> IC
            C --> IC
            
            IC --> OC["Output Calculation"]
            O --> OC
        end
        
        LSTM --> FC["Fully Connected Layer"]
        FC --> SM["SoftMax"]
        SM --> OUT["Output Probabilities"]
        OUT --> SAMPLE["Sample Next Character"]
    end
```

### LSTM Implementation

The LSTM is implemented as multiple structs that handle different aspects of the model:

```mermaid
classDiagram
    class layer {
        wix, wih, bias_i Value
        wfx, wfh, bias_f Value
        wox, woh, bias_o Value
        wcx, wch, bias_c Value
    }
    
    class lstm {
        wix, wih, bias_i *Node
        wfx, wfh, bias_f *Node
        wox, woh, bias_o *Node
        wcx, wch, bias_c *Node
        +fwd(inputVector, prevHidden, prevCell *Node) (hidden, cell *Node)
    }
    
    class model {
        ls []*layer
        whd, bias_d Value
        embedding Value
        inputSize, embeddingSize, outputSize int
        hiddenSizes []int
    }
    
    class charRNN {
        *model
        g *ExprGraph
        ls []*lstm
        whd, bias_d *Node
        embedding *Node
        inputVector *Node
        prevHiddens Nodes
        prevCells Nodes
        +learnables() []ValueGrad
        +fwd(srcIndex int, prev *lstmOut) (retVal *lstmOut, err error)
        +costFn(sentence string) (cost, perplexity *Node, n int, err error)
        +predict()
    }
    
    model --o layer : "contains"
    charRNN --o lstm : "contains"
    charRNN --o model : "extends"
```

### Key Components

- **Embedding Layer**: Maps characters to vector representations
- **LSTM Cells**: Implements the LSTM architecture with input, forget, output gates and cell memory
- **Text Generation**: Uses sampling or argmax to generate new text
- **Vocabulary Handling**: Processes text corpus into vocabulary
- **Training Process**: Calculates cost and perplexity during training

### Code Structure

| Component | Purpose | Implementation |
|-----------|---------|----------------|
| `layer` struct | Holds LSTM weight values | [examples/charRNN/model.go:18-34](examples/charRNN/model.go) |
| `lstm` struct | LSTM implementation | [examples/charRNN/model.go:36-52](examples/charRNN/model.go) |
| `lstm.fwd` | Forward pass through LSTM | [examples/charRNN/model.go:74-102](examples/charRNN/model.go) |
| `model` struct | Overall model configuration | [examples/charRNN/model.go:105-120](examples/charRNN/model.go) |
| `charRNN` struct | The complete RNN system | [examples/charRNN/model.go:180-196](examples/charRNN/model.go) |
| `predict` | Text generation | [examples/charRNN/model.go:351-443](examples/charRNN/model.go) |
| `costFn` | Loss calculation | [examples/charRNN/model.go:301-348](examples/charRNN/model.go) |

Sources: [examples/charRNN/model.go](examples/charRNN/model.go), [examples/charRNN/main.go](examples/charRNN/main.go), [examples/charRNN/vocab.go](examples/charRNN/vocab.go)

## Common Patterns Across Examples

While the examples implement different types of models, they share common patterns that are fundamental to using Gorgonia effectively:

```mermaid
graph TD
    subgraph "Gorgonia Workflow"
        A["Create ExprGraph"] --> B["Define Model Nodes"]
        B --> C["Build Forward Operations"]
        C --> D["Define Loss Function"]
        D --> E["Compute Gradients"]
        E --> F["Create Virtual Machine"]
        F --> G["Training Loop"]
        G -->|"Let(), RunAll(), Step()"| G
    end
```

### Key Shared Components

| Pattern | Purpose | Examples |
|---------|---------|----------|
| Graph Construction | Building the computational graph | All examples create an `ExprGraph` |
| Node Creation | Creating tensors for input/output | `NewMatrix`, `NewTensor`, `NewVector` |
| Operation Definition | Defining model architecture | Operations like `Conv2d`, `Mul`, `Add` |
| Loss Calculation | Measure of model performance | Cross-entropy, log likelihood |
| Gradient Computation | Automatic differentiation | `Grad()` function |
| Execution Engine | Running computations | `TapeMachine` or `LispMachine` |
| Solver | Weight updating algorithm | `RMSPropSolver` |

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/model.go](examples/charRNN/model.go)

## Building Your Own Applications

When building your own applications with Gorgonia, you can follow this general workflow:

```mermaid
flowchart TD
    A["1. Define Problem"] --> B["2. Design Model Architecture"]
    B --> C["3. Implement in Gorgonia"]
    C --> D["4. Prepare Data"]
    D --> E["5. Train and Evaluate"]
    E --> F["6. Tune and Optimize"]
    
    subgraph "3. Implement in Gorgonia"
        G["Create Graph"] --> H["Define Tensors"]
        H --> I["Build Operations"]
        I --> J["Define Loss"]
        J --> K["Setup Backprop"]
        K --> L["Choose Solver"]
    end
```

### Tips for Implementing Your Own Models

1. **Start Simple**: Begin with a minimal working model and gradually add complexity
2. **Data Handling**: Pay attention to tensor shapes and types when processing input data
3. **Graph Management**: Be mindful of the computational graph structure and node connections
4. **Resource Management**: Use `ReturnNode()` and similar functions to manage memory
5. **Execution Control**: Choose the appropriate VM (`TapeMachine` or `LispMachine`) for your needs
6. **Debugging**: Use `g.ToDot()` to visualize your computational graph for debugging

### Extension Points

The examples can be extended in several ways:

- **Logistic Regression**: Add features, implement multi-class classification
- **CNN**: Try different architectures, apply to other image datasets
- **RNN**: Experiment with different sequence lengths, implement attention mechanisms

Sources: [examples/logisticregression/main.go](examples/logisticregression/main.go), [examples/convnet/main.go](examples/convnet/main.go), [examples/charRNN/model.go](examples/charRNN/model.go), [perf.go](perf.go)

## Conclusion

The examples in Gorgonia demonstrate how to implement various machine learning models using the library's computational graph framework. By understanding these examples, you can build your own applications ranging from simple regression to complex neural networks. 

Each example illustrates different aspects of the library, from basic tensor operations to advanced neural network architectures, providing a foundation for exploring the full capabilities of Gorgonia.

---

