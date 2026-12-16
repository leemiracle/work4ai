<!-- source: DeepWiki mcp.deepwiki.com · repo HIPS/autograd · page 6 Usage Examples · fetched 2026-11-17 -->

# Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial.md](docs/tutorial.md)
- [examples/define_gradient.py](examples/define_gradient.py)
- [examples/logistic_regression.py](examples/logistic_regression.py)
- [examples/lstm.py](examples/lstm.py)
- [examples/neural_net.py](examples/neural_net.py)
- [examples/rnn.py](examples/rnn.py)
- [examples/rosenbrock.py](examples/rosenbrock.py)
- [tests/check_examples_run.sh](tests/check_examples_run.sh)

</details>



## Purpose and Scope

This page demonstrates practical examples of using Autograd for automatic differentiation in various machine learning applications and optimization problems. It showcases how to use Autograd's core functionality to easily compute derivatives for everything from simple mathematical functions to complex neural networks. For details about how the core automatic differentiation system works internally, see [Core System](#2).

## Basic Usage Pattern

The most common pattern for using Autograd follows these steps:

1. Import Autograd's NumPy wrapper and gradient function
2. Define a function that returns a scalar value
3. Create a gradient function using `grad()`
4. Apply the gradient function to inputs

```mermaid
graph LR
    A["Define Function<br>with autograd.numpy"] --> B["Create Gradient Function<br>with grad()"]
    B --> C["Apply Gradient Function<br>to Inputs"]
    C --> D["Use Gradients<br>for Optimization"]
```

### Simple Example: Taylor Series Sine Function

This example shows how Autograd can differentiate a function that uses a loop, demonstrating its ability to handle arbitrary Python control flow:

```mermaid
graph LR
    F["taylor_sine(x)"] --> G["grad(taylor_sine)"]
    G --> H["grad_sine(np.pi)"]
```

Sources: [docs/tutorial.md:18-40]()

## Optimization Examples

### Logistic Regression

A complete example of training a logistic regression model for binary classification:

```mermaid
graph TD
    A["Define Model<br>logistic_predictions()"] --> B["Define Loss Function<br>training_loss()"]
    B --> C["Create Gradient Function<br>grad(training_loss)"]
    C --> D["Optimize with Gradient Descent"]
    D --> |"update weights"| B
```

The key steps are:
1. Define the sigmoid function and logistic model
2. Create a loss function based on negative log-likelihood
3. Compute the gradient of the loss function using Autograd
4. Update the weights using gradient descent

Sources: [docs/tutorial.md:42-82](), [examples/logistic_regression.py:1-38]()

### Rosenbrock Function Optimization

Autograd integrates with SciPy's optimization routines through the `value_and_grad` function:

```mermaid
graph TD
    A["Define Objective<br>rosenbrock(x)"] --> B["Create Value+Gradient Function<br>value_and_grad(rosenbrock)"]
    B --> C["Optimize with scipy.optimize.minimize"]
```

This example shows how to optimize the Rosenbrock function using conjugate gradient descent with automatically computed gradients.

Sources: [examples/rosenbrock.py:1-16]()

## Neural Network Examples

Autograd excels at neural network applications, where automatic differentiation removes the need to manually derive complex gradients.

### Multi-layer Perceptron

Implementation of a multi-layer perceptron for MNIST digit classification:

```mermaid
graph TD
    A["Define Network Architecture<br>neural_net_predict()"] --> B["Define Loss Function<br>log_posterior()"]
    B --> C["Define Training Objective<br>objective()"]
    C --> D["Create Gradient Function<br>grad(objective)"]
    D --> E["Optimize with Adam"]
    E --> |"update params"| A
    
    subgraph "Network Structure"
    Layer1["Input Layer<br>(784)"] --> Layer2["Hidden Layer 1<br>(200)"]
    Layer2 --> Layer3["Hidden Layer 2<br>(100)"]
    Layer3 --> Layer4["Output Layer<br>(10)"]
    end
```

Key components:
- Network initialization with random parameters
- Forward propagation with matrix multiplications and tanh activations
- Log posterior objective with L2 regularization
- Gradient computation and optimization using Adam

Sources: [examples/neural_net.py:1-99]()

### Recurrent Neural Network

Implementation of a character-level RNN for text generation:

```mermaid
graph TD
    A["Input Sequence"] --> B["RNN Cell<br>update_rnn()"]
    B --> |"Hidden State"| B
    B --> C["Output Probabilities<br>hiddens_to_output_probs()"]
    
    D["Define RNN Predict<br>rnn_predict()"] --> E["Define Log Likelihood<br>rnn_log_likelihood()"]
    E --> F["Define Training Loss<br>training_loss()"]
    F --> G["Create Gradient Function<br>grad(training_loss)"]
    G --> H["Optimize with Adam"]
    H --> |"update params"| D
```

The RNN implementation features:
- A recurrent cell that maintains hidden state
- Text processing utilities for one-hot encoding
- Log likelihood objective function
- Training with automatically computed gradients

Sources: [examples/rnn.py:1-129]()

### LSTM Network

Long Short-Term Memory implementation for better handling of long-range dependencies:

```mermaid
graph TD
    A["Input Sequence"] --> B["LSTM Cell<br>update_lstm()"]
    B --> |"Hiddens & Cells"| B
    B --> C["Output Probabilities<br>hiddens_to_output_probs()"]
    
    subgraph "LSTM Cell Internals"
    Input["Input"] --> Change["Change Gate"]
    Input --> Forget["Forget Gate"]
    Input --> Ingate["Input Gate"]
    Input --> Outgate["Output Gate"]
    Change --> CellUpdate["Cell Update"]
    Forget --> CellUpdate
    Ingate --> CellUpdate
    CellUpdate --> HiddenUpdate["Hidden Update"]
    Outgate --> HiddenUpdate
    end
```

The LSTM implementation includes:
- Four gates: change, forget, input, and output
- Cell and hidden state management
- Character-level text prediction

Sources: [examples/lstm.py:1-105]()

## Advanced Usage

### Custom Gradient Definitions

For cases requiring special handling, Autograd allows defining custom gradients:

```mermaid
graph TD
    A["Define Function<br>@primitive"] --> B["Define VJP Function<br>function_vjp()"]
    B --> C["Register Gradient<br>defvjp()"]
    C --> D["Use in Larger Functions"]
    D --> E["Compute Gradients<br>grad()"]
```

This approach is useful for:
- Improving numerical stability
- Optimizing performance
- Integrating external library functions
- Implementing specialized mathematical operations

The example implements a numerically stable `logsumexp` function with a custom gradient:

Sources: [examples/define_gradient.py:1-56](), [docs/tutorial.md:185-242]()

### Table of Example Applications

| Example | Description | Key Autograd Features | Source File |
|---------|-------------|----------------------|-------------|
| Logistic Regression | Binary classification | Basic gradient computation | [examples/logistic_regression.py]() |
| Rosenbrock Optimization | Function minimization | Integration with SciPy | [examples/rosenbrock.py]() |
| Neural Network | Multi-layer perceptron for MNIST | Gradient-based training of deep networks | [examples/neural_net.py]() |
| RNN | Recurrent neural network for text | Handling computation graphs with loops | [examples/rnn.py]() |
| LSTM | Long Short-Term Memory network | Complex neural architectures | [examples/lstm.py]() |
| Custom Gradient | Numerically stable logsumexp | Extending Autograd with custom VJPs | [examples/define_gradient.py]() |
| Fluid Simulation | Differentiable physics | Backpropagation through simulations | Referenced in [docs/tutorial.md:92]() |

## Compatibility Notes

When using Autograd, keep these important points in mind:

1. Use Autograd's NumPy wrapper: `import autograd.numpy as np`
2. Functions must return scalar values when using `grad()`
3. For vector outputs, use `elementwise_grad()` or `jacobian()`
4. Control flow (if, for, while) works normally
5. In-place operations on arrays being differentiated are not supported
6. Use `np.dot(A, B)` instead of `A.dot(B)`

```mermaid
graph TD
    A["Compatible Patterns"] --> A1["np.dot(A, B)"]
    A --> A2["A = A + B"]
    A --> A3["x = A[i, j]"]
    A --> A4["A = np.array([x, y])"]
    
    B["Incompatible Patterns"] --> B1["A.dot(B)"]
    B --> B2["A += B"]
    B --> B3["A[i, j] = x"]
    B --> B4["np.sum([x, y])"]
```

Sources: [docs/tutorial.md:138-182]()

---

