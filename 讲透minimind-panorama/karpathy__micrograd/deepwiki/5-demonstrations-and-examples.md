<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/micrograd · page 5 Demonstrations and Examples · fetched 2026-11-26 -->

# Demonstrations and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [demo.ipynb](demo.ipynb)
- [moon_mlp.png](moon_mlp.png)
- [puppy.jpg](puppy.jpg)

</details>



This page provides practical examples and demonstrations of how to use the MicroGrad library for building and training neural networks. These examples serve as a bridge between the theoretical concepts covered in previous sections and their practical application. For information about the neural network architecture implementation details, see [Neural Network Library](#3).

## Overview of the Demo Notebook

The primary demonstration of MicroGrad's capabilities is contained in the `demo.ipynb` notebook, which showcases a complete end-to-end example of building, training, and evaluating a simple neural network on a classification task. This notebook demonstrates how the core components of MicroGrad work together in practice.

```mermaid
flowchart TD
    subgraph "Demo Notebook Flow"
        A["Data Generation<br>Moons Dataset"]
        B["Model Initialization<br>MLP with 2 hidden layers"]
        C["Loss Function<br>SVM max-margin loss"]
        D["Training Loop<br>Manual gradient descent"]
        E["Visualization<br>Decision boundary"]
        
        A --> B --> C --> D --> E
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:16-20](), [demo.ipynb:69-77]()

## Dataset Generation

The demo begins by generating a synthetic dataset using scikit-learn's `make_moons` function to create a non-linear binary classification problem. This dataset provides a good test case for neural networks as it cannot be solved with a linear classifier.

```mermaid
flowchart LR
    subgraph "Dataset Generation"
        A["scikit-learn<br>make_moons"]
        B["Dataset<br>100 samples, noise 0.1"]
        C["Labels<br>Converted to -1/+1"]
        D["Visualization<br>2D scatter plot"]
        
        A --> B --> C --> D
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:69-77]()

## Model Architecture

The demo creates a Multi-Layer Perceptron (MLP) with two hidden layers, each containing 16 neurons using the ReLU activation function. The output layer has a single neuron with linear activation for binary classification. This showcases how the `MLP`, `Layer`, and `Neuron` classes work together.

```mermaid
graph TD
    subgraph "Neural Network Architecture"
        Input["Input Layer<br>2 neurons"]
        Hidden1["Hidden Layer 1<br>16 neurons + ReLU"]
        Hidden2["Hidden Layer 2<br>16 neurons + ReLU"]
        Output["Output Layer<br>1 neuron (Linear)"]
        
        Input --> Hidden1
        Hidden1 --> Hidden2
        Hidden2 --> Output
    end
    
    classDef layer fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Input,Hidden1,Hidden2,Output layer;
```

Sources: [demo.ipynb:96-98]()

## Loss Function Implementation

The demo implements an SVM "max-margin" loss with L2 regularization. This showcases how MicroGrad's automatic differentiation works with complex, compound operations.

```mermaid
flowchart TD
    subgraph "Loss Function Components"
        A["Model Predictions"]
        B["Ground Truth Labels"]
        C["Max-Margin Loss<br>(1 + -yi*scorei).relu()"]
        D["L2 Regularization<br>alpha * sum(p*p)"]
        E["Total Loss<br>Data Loss + Reg Loss"]
        F["Accuracy Calculation"]
        
        A --> C
        B --> C
        C --> E
        D --> E
        E --> F
    end
    
    style A fill:#f9f9f9,stroke:#333
    style B fill:#f9f9f9,stroke:#333
    style C fill:#f9f9f9,stroke:#333
    style D fill:#f9f9f9,stroke:#333
    style E fill:#f9f9f9,stroke:#333
    style F fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:116-142]()

## Training Loop

The training loop demonstrates the core workflow of MicroGrad: forward pass, backward pass, and parameter updates. This is a manual implementation of gradient descent, showcasing how MicroGrad's `backward()` method computes gradients that can be used for optimization.

```mermaid
sequenceDiagram
    participant Model as "MLP Model"
    participant Loss as "Loss Function"
    participant Optimizer as "Manual GD Optimizer"
    
    Note over Model,Optimizer: Training Loop (100 iterations)
    loop For 100 iterations
        Loss->>Model: Forward pass (compute predictions)
        Loss->>Loss: Compute loss & accuracy
        Loss->>Model: Backward pass (compute gradients)
        Note right of Loss: total_loss.backward()
        Model->>Model: Zero gradients
        Optimizer->>Model: Update parameters
        Note right of Optimizer: p.data -= learning_rate * p.grad
    end
```

Sources: [demo.ipynb:258-274]()

## Key Components of the Demo

The demo notebook illustrates several key aspects of MicroGrad:

1. **Building Neural Networks**: Demonstrates how to use the `MLP`, `Layer`, and `Neuron` classes to build a neural network architecture.

2. **Value Class Usage**: Shows how the `Value` class enables automatic differentiation by tracking operations in a computational graph.

3. **Forward and Backward Passes**: Illustrates the forward pass for computing predictions and the backward pass for computing gradients.

4. **Parameter Management**: Shows how to access and update model parameters using the `parameters()` method.

5. **Gradient Descent**: Implements manual gradient descent by updating parameters based on their gradients.

## Code Breakdown

### Creating the Model

The demo creates a Multi-Layer Perceptron with an input layer of size 2, two hidden layers of size 16, and an output layer of size 1:

```python
model = MLP(2, [16, 16, 1])  # 2-layer neural network
```

This instantiates a neural network with 337 parameters:

```
MLP of [Layer of [ReLUNeuron(2), ... ReLUNeuron(2)], 
        Layer of [ReLUNeuron(16), ... ReLUNeuron(16)], 
        Layer of [LinearNeuron(16)]]
number of parameters 337
```

Sources: [demo.ipynb:96-98]()

### Loss Function

The loss function demonstrates how MicroGrad handles complex operations:

```python
def loss(batch_size=None):
    # Get batch of data
    if batch_size is None:
        Xb, yb = X, y
    else:
        ri = np.random.permutation(X.shape[0])[:batch_size]
        Xb, yb = X[ri], y[ri]
    inputs = [list(map(Value, xrow)) for xrow in Xb]
    
    # Forward pass
    scores = list(map(model, inputs))
    
    # SVM "max-margin" loss
    losses = [(1 + -yi*scorei).relu() for yi, scorei in zip(yb, scores)]
    data_loss = sum(losses) * (1.0 / len(losses))
    
    # L2 regularization
    alpha = 1e-4
    reg_loss = alpha * sum((p*p for p in model.parameters()))
    total_loss = data_loss + reg_loss
    
    # Calculate accuracy
    accuracy = [(yi > 0) == (scorei.data > 0) for yi, scorei in zip(yb, scores)]
    return total_loss, sum(accuracy) / len(accuracy)
```

Sources: [demo.ipynb:116-142]()

### Training Loop

The training loop shows the optimization process:

```python
for k in range(100):
    # Forward pass
    total_loss, acc = loss()
    
    # Backward pass
    model.zero_grad()
    total_loss.backward()
    
    # Update (sgd)
    learning_rate = 1.0 - 0.9*k/100
    for p in model.parameters():
        p.data -= learning_rate * p.grad
    
    if k % 1 == 0:
        print(f"step {k} loss {total_loss.data}, accuracy {acc*100}%")
```

Sources: [demo.ipynb:258-274]()

## Common Use Cases and Extensions

The demo showcases a binary classification task, but MicroGrad can be applied to other tasks with minimal modifications:

```mermaid
flowchart TD
    subgraph "Possible MicroGrad Applications"
        BC["Binary Classification<br>Demonstrated in demo.ipynb"]
        MC["Multiclass Classification<br>Use multiple output neurons"]
        REG["Regression<br>Linear output without threshold"]
        FEAT["Feature Learning<br>Extract hidden layer activations"]
        
        BC --> MC
        BC --> REG
        BC --> FEAT
    end
    
    style BC fill:#f9f9f9,stroke:#333
    style MC fill:#f9f9f9,stroke:#333
    style REG fill:#f9f9f9,stroke:#333
    style FEAT fill:#f9f9f9,stroke:#333
```

Sources: [demo.ipynb:1-276]()

## Connection to Core Components

The demo illustrates how MicroGrad's core components interact in a practical scenario:

```mermaid
flowchart TD
    subgraph "MicroGrad Components in Demo"
        Engine["engine.Value<br>Automatic differentiation"]
        NN["nn.MLP, Layer, Neuron<br>Neural network building blocks"]
        Demo["demo.ipynb<br>Example usage"]
        
        Engine -->|"Used by"| NN
        Engine -->|"Used for gradients"| Demo
        NN -->|"Model creation"| Demo
    end
    
    classDef component fill:#f9f9f9,stroke:#333,stroke-width:1px;
    class Engine,NN,Demo component;
```

Sources: [demo.ipynb:28-29]()

## Summary

The demo notebook provides a comprehensive example of using MicroGrad to build and train a neural network from scratch. It illustrates the entire workflow from data preparation to model training and evaluation, showcasing the core functionality of the MicroGrad library.

This demonstration serves as a practical guide for understanding how MicroGrad's automatic differentiation engine powers neural network training, and how the neural network components can be used to build custom architectures.

Sources: [demo.ipynb:1-276]()

---

