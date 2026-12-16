<!-- source: DeepWiki mcp.deepwiki.com · repo d2l-ai/d2l-en · page 3 Neural Network Fundamentals · fetched 2026-11-19 -->

# Neural Network Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter_multilayer-perceptrons/index.md](chapter_multilayer-perceptrons/index.md)
- [chapter_preliminaries/autograd.md](chapter_preliminaries/autograd.md)
- [chapter_preliminaries/calculus.md](chapter_preliminaries/calculus.md)
- [chapter_preliminaries/linear-algebra.md](chapter_preliminaries/linear-algebra.md)
- [chapter_preliminaries/lookup-api.md](chapter_preliminaries/lookup-api.md)
- [chapter_preliminaries/ndarray.md](chapter_preliminaries/ndarray.md)
- [chapter_preliminaries/pandas.md](chapter_preliminaries/pandas.md)
- [chapter_preliminaries/probability.md](chapter_preliminaries/probability.md)

</details>



Neural Network Fundamentals provides a comprehensive introduction to the core concepts, mathematical underpinnings, and implementation aspects of neural networks. This page covers the essential building blocks that form the foundation of deep learning models, bridging the mathematical concepts from linear algebra, calculus, and probability to practical neural network implementation. For more advanced neural network architectures, see [Multilayer Perceptrons](#3.1) and [Convolutional Neural Networks](#4).

## Neural Network Architecture

A neural network is a computational model inspired by the human brain's structure and function. At its core, neural networks consist of interconnected nodes (neurons) organized in layers that transform input data into meaningful outputs through a series of mathematical operations.

```mermaid
flowchart LR
    subgraph "Input Layer"
        I1["Input 1"]
        I2["Input 2"]
        I3["Input n"]
    end
    
    subgraph "Hidden Layer"
        H1["Neuron 1"]
        H2["Neuron 2"]
        H3["Neuron m"]
    end
    
    subgraph "Output Layer"
        O1["Output 1"]
        O2["Output k"]
    end
    
    I1 --> H1
    I1 --> H2
    I1 --> H3
    I2 --> H1
    I2 --> H2
    I2 --> H3
    I3 --> H1
    I3 --> H2
    I3 --> H3
    
    H1 --> O1
    H1 --> O2
    H2 --> O1
    H2 --> O2
    H3 --> O1
    H3 --> O2
```

Sources:
- chapter_preliminaries/linear-algebra.md
- chapter_multilayer-perceptrons/index.md

### Basic Components

1. **Neurons**: The fundamental computational units that:
   - Receive inputs from previous layers
   - Apply weights to these inputs
   - Sum the weighted inputs and add a bias term
   - Apply an activation function to produce an output

2. **Layers**: Collections of neurons that process information:
   - **Input Layer**: Receives the external data
   - **Hidden Layers**: Perform intermediate computations
   - **Output Layer**: Produces the final result

3. **Weights and Biases**: The learnable parameters that define the network's behavior:
   - Weights determine the strength of connections between neurons
   - Biases allow neurons to shift their activation function

4. **Activation Functions**: Non-linear transformations that enable networks to learn complex patterns:
   - ReLU (Rectified Linear Unit): max(0, x)
   - Sigmoid: 1/(1 + e^(-x))
   - Tanh: (e^x - e^(-x))/(e^x + e^(-x))

Sources:
- chapter_preliminaries/calculus.md
- chapter_multilayer-perceptrons/index.md

## The Mathematics of Neural Networks

Neural networks fundamentally operate on the principles of linear algebra, calculus, and probability theory. Understanding these mathematical foundations is crucial for implementing and optimizing neural networks.

### Linear Transformation and Tensors

Each layer in a neural network performs a linear transformation on its inputs, represented by matrix-vector multiplication:

```
z = Wx + b
```

Where:
- `W` is the weight matrix
- `x` is the input vector (or tensor)
- `b` is the bias vector
- `z` is the pre-activation output

In D2L, these operations are implemented using tensors, which are multi-dimensional arrays that can efficiently represent and manipulate data.

```mermaid
flowchart LR
    subgraph "Mathematical Concepts"
        M1["Vectors/Matrices"]
        M2["Linear Transformations"]
        M3["Matrix Multiplication"]
    end
    
    subgraph "Code Implementation"
        C1["Tensors (np.array, torch.tensor)"]
        C2["Linear Layer Operations"]
        C3["Vectorized Operations (X@W + b)"]
    end
    
    M1 --> C1
    M2 --> C2
    M3 --> C3
```

Sources:
- chapter_preliminaries/ndarray.md
- chapter_preliminaries/linear-algebra.md

### Activation and Non-linearity

After the linear transformation, an activation function introduces non-linearity:

```
a = activation(z)
```

This is crucial because multiple linear transformations in sequence would still only represent a linear function. The non-linearity allows neural networks to approximate complex functions.

Sources:
- chapter_preliminaries/calculus.md

## Forward and Backward Propagation

The training of neural networks involves two key processes: forward propagation and backward propagation.

### Forward Propagation

Forward propagation is the process of computing outputs from inputs by passing data through the network:

```mermaid
flowchart LR
    X["Input\nTensor"] --> L1["Linear\nTransformation\nWx+b"]
    L1 --> A1["Activation\nFunction\nσ(Wx+b)"]
    A1 --> L2["Next Layer\nTransformation"]
    L2 --> A2["Next Layer\nActivation"]
    A2 --> O["Output\nTensor"]
    O --> Loss["Loss\nFunction\nL(ŷ,y)"]
    
    subgraph "Forward Propagation"
        X
        L1
        A1
        L2
        A2
        O
        Loss
    end
```

In code, forward propagation is implemented as a series of tensor operations:

```python
# Example forward pass in a simple neural network
z1 = W1 @ x + b1  # First linear transformation
a1 = relu(z1)     # First activation
z2 = W2 @ a1 + b2 # Second linear transformation
output = z2       # Output (no activation in this example)
```

Sources:
- chapter_preliminaries/autograd.md
- chapter_preliminaries/linear-algebra.md

### Backward Propagation

Backward propagation (backpropagation) is the process of computing gradients of the loss function with respect to the network parameters. This is crucial for gradient-based optimization:

```mermaid
flowchart RL
    Loss["Loss\nFunction\nL(ŷ,y)"] --> G_O["Gradients\nwrt Output\n∂L/∂ŷ"]
    G_O --> G_A2["Gradients\nwrt Activation\n∂L/∂a2"]
    G_A2 --> G_L2["Gradients\nwrt Weights\n∂L/∂W2"]
    G_A2 --> G_A1["Gradients\nwrt Previous\nActivation\n∂L/∂a1"]
    G_A1 --> G_L1["Gradients\nwrt Weights\n∂L/∂W1"]
    
    subgraph "Backward Propagation"
        Loss
        G_O
        G_A2
        G_L2
        G_A1
        G_L1
    end
```

Backward propagation leverages the chain rule from calculus to efficiently compute gradients. In D2L, this is handled automatically through automatic differentiation:

Sources:
- chapter_preliminaries/autograd.md
- chapter_preliminaries/calculus.md

## Loss Functions and Optimization

### Loss Functions

Loss functions measure the discrepancy between the predicted outputs and the actual targets. Common loss functions include:

1. **Mean Squared Error (MSE)**: Used for regression tasks
   ```
   MSE = (1/n) * Σ(y_i - ŷ_i)²
   ```

2. **Cross-Entropy Loss**: Used for classification tasks
   ```
   CE = -Σ(y_i * log(ŷ_i))
   ```

These functions provide a scalar value that the optimization algorithm seeks to minimize.

Sources:
- chapter_preliminaries/probability.md

### Optimization Algorithms

The most common optimization algorithm for neural networks is gradient descent and its variants:

1. **Gradient Descent**: Update parameters in the opposite direction of the gradient
   ```
   θ = θ - η * ∇θL
   ```
   Where:
   - θ represents the model parameters
   - η is the learning rate
   - ∇θL is the gradient of the loss function with respect to parameters

2. **Stochastic Gradient Descent (SGD)**: Uses mini-batches of data for more frequent updates

Sources:
- chapter_preliminaries/calculus.md
- chapter_preliminaries/autograd.md

## Implementation in D2L

The D2L library provides a structured approach to implementing neural networks with support for multiple frameworks (PyTorch, MXNet, TensorFlow, and JAX).

### Code Organization

```mermaid
classDiagram
    class HyperParameters {
        +save_hyperparameters()
    }
    
    class Module {
        +forward()
        +loss()
        +configure_optimizers()
        +training_step()
        +validation_step()
    }
    
    class Trainer {
        +prepare_data()
        +prepare_model()
        +fit()
        +fit_epoch()
    }
    
    class DataModule {
        +get_dataloader()
        +train_dataloader()
        +val_dataloader()
    }
    
    HyperParameters <|-- Module
    HyperParameters <|-- DataModule
    
    Module --> Trainer: uses
    DataModule --> Trainer: uses
```

The key components for implementing neural networks in D2L include:

1. **HyperParameters**: Base class for managing model configurations
2. **Module**: Represents neural network layers and models
3. **Trainer**: Handles the training loop and optimization process
4. **DataModule**: Manages data loading and preprocessing

Sources:
- chapter_multilayer-perceptrons/index.md

### Example Workflow

The typical workflow for implementing and training a neural network in D2L follows these steps:

1. **Data Preparation**: Load and preprocess data using DataModule
2. **Model Definition**: Define the network architecture with Module
3. **Training Configuration**: Set up hyperparameters and optimization options
4. **Training Execution**: Run the training process using Trainer
5. **Evaluation**: Assess model performance on validation/test data

Sources:
- chapter_preliminaries/pandas.md
- chapter_multilayer-perceptrons/index.md

## Neural Networks and Tensors

Neural networks operate on tensors, which are multi-dimensional arrays of numerical values. The D2L library provides utilities for working with tensors across different frameworks.

### Tensor Operations for Neural Networks

The fundamental tensor operations used in neural networks include:

1. **Creation**: Initializing weights, biases, and data
   ```python
   # Example of tensor creation in different frameworks
   # PyTorch: torch.zeros(), torch.ones(), torch.randn()
   # MXNet: np.zeros(), np.ones(), np.random.normal()
   # TensorFlow: tf.zeros(), tf.ones(), tf.random.normal()
   # JAX: jnp.zeros(), jnp.ones(), jax.random.normal()
   ```

2. **Transformation**: Reshaping, transposing, and broadcasting
   ```python
   # Example: Reshaping a tensor
   # X = x.reshape(batch_size, -1)  # Flatten input
   ```

3. **Linear Operations**: Matrix multiplication, addition, etc.
   ```python
   # Example: Linear layer computation
   # output = X @ W + b
   ```

4. **Element-wise Operations**: Activation functions, loss calculations
   ```python
   # Example: ReLU activation
   # activated = relu(X) or max(0, X)
   ```

5. **Differentiation**: Computing gradients for optimization
   ```python
   # Example: Gradient computation (framework-specific)
   # PyTorch: loss.backward()
   # MXNet: with autograd.record(): ... followed by backward()
   # TensorFlow: with tf.GradientTape() as t: ... followed by t.gradient()
   # JAX: grad(loss_fn)(params)
   ```

Sources:
- chapter_preliminaries/ndarray.md
- chapter_preliminaries/autograd.md

## Conclusion

Neural networks provide a powerful framework for learning complex patterns from data. They combine concepts from linear algebra, calculus, and probability to create models capable of approximating a wide range of functions. The D2L library offers a structured approach to implementing these models across multiple deep learning frameworks.

This foundation sets the stage for exploring more advanced neural network architectures, such as multilayer perceptrons (MLPs), convolutional neural networks (CNNs), and recurrent neural networks (RNNs).

To deepen your understanding of these concepts, continue to the [Multilayer Perceptrons](#3.1) section, which builds upon these fundamentals to create more sophisticated neural network architectures.

---

