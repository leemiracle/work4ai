<!-- source: DeepWiki mcp.deepwiki.com · repo google/tf-quant-finance · page 7 Examples and Tutorials · fetched 2026-11-12 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_quant_finance/examples/README.md](tf_quant_finance/examples/README.md)
- [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb](tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb](tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb](tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb](tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb](tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb)
- [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb](tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb)

</details>



This page provides an overview of the examples and tutorials available in TF Quant Finance, designed to help users learn how to effectively use the library for various quantitative finance applications. These resources range from introductory TensorFlow training materials to advanced financial modeling examples that demonstrate the capabilities of the library's components.

## Overview of Available Resources

TF Quant Finance offers a collection of Jupyter notebooks that serve as both educational materials and practical demonstrations of the library's functionality. These notebooks are designed to be run in Google Colab, which provides free access to GPU resources for faster execution of computationally intensive financial models.

```mermaid
graph LR
    A["TF Quant Finance\nExamples & Tutorials"] --> B["TensorFlow\nTraining"]
    A --> C["Option Pricing\nExamples"]
    A --> D["Numerical Methods\nExamples"]
    A --> E["Performance\nOptimization"]
    
    B --> B1["Basics"]
    B --> B2["Debugging &\nControl Flow"]
    B --> B3["Advanced Tensor\nManipulation"]
    
    C --> C1["Black-Scholes\nPricing & Implied Vol"]
    C --> C2["American Option\nPricing"]
    
    D --> D1["Monte Carlo\nEuler Scheme"]
    D --> D2["Root Search"]
    D --> D3["Optimization"]
    
    E --> E1["Vectorization"]
    E --> E2["XLA Compilation"]
```

Sources: [tf_quant_finance/examples/README.md:12-21]()

## TensorFlow Training

For users new to TensorFlow, the library provides a self-study introduction series that covers the fundamentals needed to work effectively with TF Quant Finance:

1. **Introduction to TensorFlow Part 1 - Basics**: Covers core TensorFlow concepts including tensors, shapes, operations, and execution modes.

2. **Introduction to TensorFlow Part 2 - Debugging and Control Flow**: Explains debugging techniques, control flow operations, and advanced TensorFlow features.

3. **Introduction to TensorFlow Part 3 - Advanced Tensor Manipulation**: Demonstrates methods for manipulating tensors, including gather/scatter operations, sparse tensors, and functional operators.

These tutorials lay the groundwork for understanding how to implement and optimize quantitative finance models in TensorFlow.

Sources: [tf_quant_finance/examples/README.md:22-30](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_1_-_Basics.ipynb:89-97](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_2_-_Debugging_and_Control_Flow.ipynb:116-126](), [tf_quant_finance/examples/jupyter_notebooks/Introduction_to_TensorFlow_Part_3_-_Advanced_Tensor_Manipulation.ipynb:87-104]()

## Option Pricing Examples

The library includes several examples that demonstrate option pricing techniques:

### Black-Scholes Price and Implied Vol

This example shows how to price vanilla options in the Black-Scholes framework and calculate implied volatility. It demonstrates:
- The semantics of the Black-Scholes interface in TF Quant Finance
- Batched computation for pricing multiple options simultaneously
- Implied volatility calculation from market prices
- Visualization of the convergence region for implied volatility calculation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:120-135](), [tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb:207-208]()

### American Option Pricing

This notebook demonstrates American option pricing under the Black-Scholes model using the library's PDE solvers. Key features include:
- Setting up the finite difference scheme for solving the Black-Scholes PDE
- Handling the early exercise feature of American options
- Batching multiple option pricing problems
- Performance benchmarks comparing CPU and GPU execution

Sources: [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:141-153](), [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:258-273]()

```mermaid
flowchart TB
    subgraph "Option Pricing Workflow"
        direction TB
        A["Define Model\nParameters"] --> B["Set Up\nPDE Coefficients"]
        B --> C["Define Boundary\nConditions"]
        C --> D["Create Value\nTransform Function"]
        D --> E["Solve PDE\nBackward in Time"]
        E --> F["Option Prices"]
    end

    subgraph "Batching Capabilities"
        direction TB
        G["Multiple Strikes"] --> J["Parallel Option\nPricing"]
        H["Multiple Volatilities"] --> J
        I["Multiple Expiries"] --> J
    end
```

Sources: [tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb:283-377]()

## Monte Carlo Simulation

The Monte Carlo Euler Scheme example demonstrates diffusion process simulation for option pricing:

```mermaid
flowchart LR
    A["Define Diffusion\nProcess"] --> B["Specify Drift &\nVolatility Functions"]
    B --> C["Set Up GenericItoProcess\nClass"]
    C --> D["Sample Paths\nUsing Euler Scheme"]
    D --> E["Calculate Option\nPayoffs"]
    E --> F["Apply Discounting\nfor Present Value"]
    F --> G["Option Price"]
```

This notebook covers:
- Setting up a diffusion process (stochastic differential equation) for financial modeling
- Implementing drift and volatility functions
- Using the GenericItoProcess class to sample paths
- Calculating European option prices from the simulated paths
- Performance comparisons between CPU and GPU implementation
- Acceleration using XLA compilation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:159-167](), [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:200-210](), [tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb:330-341]()

## Numerical Methods

TF Quant Finance provides examples of various numerical methods commonly used in quantitative finance:

### Root Finding

The Root Search notebook demonstrates how to use Brent's method for root finding, with applications to:
- Finding the risk-free rate for an interest rate swap
- Performance comparison between CPU and GPU implementation
- Acceleration using XLA compilation

Sources: [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb:109-113](), [tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb:196-198]()

### Optimization

The Optimization example showcases unconstrained numerical optimization techniques:
- Using the Conjugate Gradient method to find function minima
- Leveraging automatic differentiation for gradient calculation
- Control of convergence criteria and tolerance parameters
- Performance considerations

Sources: [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:45-51](), [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:140-152](), [tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb:207-218]()

## Performance Optimization

The Vectorization and XLA compilation notebook provides insights into performance optimization techniques for quantitative finance applications:

```mermaid
flowchart LR
    subgraph "Performance Optimization Approaches"
        A["Baseline\nSequential Computation"] -->|"Improvement"| B["Batched\nComputation"]
        B -->|"Improvement"| C["Vectorized\nComputation"]
        C -->|"Acceleration"| D["XLA\nCompilation"]
    end
```

This example demonstrates:
- Sequential pricing of options one-by-one (baseline)
- Batched computation to price multiple options simultaneously
- Vectorized implementation for further performance improvements
- XLA (Accelerated Linear Algebra) compilation for maximum performance
- Benchmarks comparing the different approaches on both CPU and GPU

The notebook uses American option pricing with binomial trees as a practical example to illustrate these techniques.

Sources: [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:84-99](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:176-181](), [tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb:322-327]()

## How to Run the Examples

All examples are provided as Jupyter notebooks that can be run directly in Google Colab by following the "Run in Google Colab" link provided with each notebook. To ensure optimal performance, it's recommended to connect to a GPU runtime in Colab (Runtime -> Change runtime type -> Choose GPU in Hardware accelerator section).

For users who want to experiment with custom VM instances and the latest GPU accelerators, these examples can also be run on AI Platform Notebooks.

Sources: [tf_quant_finance/examples/README.md:5-10]()

## Table of Available Examples

| Example | Description | Key Features |
|---------|-------------|--------------|
| [American Option pricing under Black-Scholes](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/American_Option_Black_Scholes.ipynb) | Prices American options using PDE solvers | PDE solution, early exercise, batching |
| [Monte Carlo via Euler Scheme](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Monte_Carlo_Euler_Scheme.ipynb) | Demonstrates path simulation using Euler scheme | Diffusion processes, path generation, GPU acceleration |
| [Black Scholes: Price and Implied Vol](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Black_Scholes_Price_and_Implied_Vol.ipynb) | Shows options pricing and implied vol calculation | Pricing, implied vol, convergence visualization |
| [Forward and Backward mode gradients](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Forward_Backward_Diff.ipynb) | Demonstrates differentiation techniques | Gradient calculation, sensitivity analysis |
| [Root search using Brent's method](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Root_Search.ipynb) | Shows root finding techniques | Brent's method, performance optimization |
| [Optimization](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Optimization.ipynb) | Demonstrates numerical optimization | Conjugate gradient, automatic differentiation |
| [Swap Curve Fitting](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Swap_Curve_Fitting.ipynb) | Shows curve construction techniques | Yield curve building, rate interpolation |
| [Vectorization and XLA compilation](https://colab.research.google.com/github/google/tf-quant-finance/blob/master/tf_quant_finance/examples/jupyter_notebooks/Vectorization_and_XLA_compilation.ipynb) | Performance optimization techniques | Batching, vectorization, XLA compilation |

Sources: [tf_quant_finance/examples/README.md:14-21]()

---

