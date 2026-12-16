<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 4 Functions and Links · fetched 2026-11-17 -->

# Functions and Links

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chainer/functions/__init__.py](chainer/functions/__init__.py)
- [chainer/functions/math/hyperbolic.py](chainer/functions/math/hyperbolic.py)
- [chainer/functions/math/linear_interpolate.py](chainer/functions/math/linear_interpolate.py)
- [chainer/functions/math/trigonometric.py](chainer/functions/math/trigonometric.py)
- [chainer/links/__init__.py](chainer/links/__init__.py)
- [docs/source/reference/functions.rst](docs/source/reference/functions.rst)
- [docs/source/reference/links.rst](docs/source/reference/links.rst)
- [tests/chainer_tests/functions_tests/math_tests/test_hyperbolic.py](tests/chainer_tests/functions_tests/math_tests/test_hyperbolic.py)
- [tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py](tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py)
- [tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py](tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py)

</details>



This page provides an overview of two fundamental components in the Chainer framework: Functions and Links. These components form the building blocks for creating neural networks and implementing various operations in Chainer.

## Overview of Functions and Links in Chainer

Chainer's architecture is built around the idea of "Define-by-Run," where the computational graph is constructed dynamically during runtime. Functions and Links play critical roles in this architecture:

```mermaid
graph TD
    subgraph "Chainer Architecture"
        V["Variable"] -- "inputs to" --> F["Function/FunctionNode"]
        F -- "creates" --> V2["Variable (output)"]
        V2 -- "backward" --> F
        L["Link"] -- "contains" --> P["Parameters"]
        L -- "uses" --> F
        C["Chain"] -- "combines" --> L
    end
```

Sources: [chainer/functions/__init__.py:1-6](), [chainer/links/__init__.py:1-2]()

- **Functions**: Implement operations that transform data. These are typically stateless and operate on Variables.
- **Links**: Represent neural network layers with trainable parameters. Links often use Functions internally to perform their operations.

## Functions in Chainer

Functions in Chainer implement various mathematical operations, neural network layers, loss calculations, and other computations. They are designed to work with the automatic differentiation system by defining both forward and backward passes.

### Implementation Structure

In Chainer, most functions follow a consistent implementation pattern:

```mermaid
graph TD
    subgraph "Function Implementation"
        FN["FunctionNode class"] -- "implements" --> FWD["forward method"]
        FN -- "implements" --> BWD["backward method"]
        FN -- "wrapped by" --> WF["Wrapper function"]
        WF -- "called by" --> U["User code"]
    end
```

Sources: [docs/source/reference/functions.rst:12-22]()

Functions in Chainer consist of:
1. A class that inherits from `FunctionNode`, which defines forward/backward computation
2. A "wrapper" function that provides a convenient interface to use the function

For example, the `sin` function is defined by the `Sin` class in [chainer/functions/math/trigonometric.py:11-67]() and exposed through the wrapper function at line 58.

### Categories of Functions

Chainer provides a wide range of function implementations organized into several categories:

| Category | Purpose | Examples |
|----------|---------|----------|
| Activation | Non-linear transformations | relu, sigmoid, tanh |
| Array | Tensor manipulation | reshape, concat, transpose |
| Connection | Neural network operations | convolution_2d, linear, deconvolution_2d |
| Evaluation | Performance metrics | accuracy, precision, recall |
| Loss | Loss calculations | mean_squared_error, softmax_cross_entropy |
| Math | Mathematical operations | sin, cos, exp, log |
| Noise | Regularization techniques | dropout, gaussian |
| Normalization | Normalization methods | batch_normalization, layer_normalization |
| Pooling | Spatial pooling operations | max_pooling_2d, average_pooling_2d |

Sources: [chainer/functions/__init__.py:7-234](), [docs/source/reference/functions.rst:35-347]()

### Example: Trigonometric Functions

Let's look at how mathematical functions are implemented in Chainer, using trigonometric functions as an example:

```mermaid
graph TD
    subgraph "Trigonometric Functions"
        Sin["Sin class"] -- "implements" --> sin_f["sin function"]
        Cos["Cos class"] -- "implements" --> cos_f["cos function"]
        Tan["Tan class"] -- "implements" --> tan_f["tan function"]
        sin_f -- "forwards" --> SF["xp.sin"]
        cos_f -- "forwards" --> CF["xp.cos"]
        tan_f -- "forwards" --> TF["xp.tan"]
        sin_f -- "backward via" --> SG["SinGrad"]
        cos_f -- "backward via" --> CG["CosGrad"]
    end
```

Sources: [chainer/functions/math/trigonometric.py:11-159](), [tests/chainer_tests/functions_tests/math_tests/test_trigonometric.py:13-77]()

## Links in Chainer

Links represent neural network layers or components that contain parameters which can be optimized during training. They provide a higher-level abstraction than Functions, encapsulating parameters and the operations that use them.

### Link Structure

```mermaid
graph TD
    subgraph "Link Structure"
        L["Link"] -- "contains" --> P["Parameters"]
        L -- "defines" --> F["forward method"]
        L -- "uses" --> Func["Functions"]
        C["Chain"] -- "contains" --> L1["Link 1"]
        C -- "contains" --> L2["Link 2"]
        CL["ChainList"] -- "contains list of" --> L3["Link 3, Link 4, ..."]
    end
```

Sources: [chainer/links/__init__.py:1-65](), [docs/source/reference/links.rst:9-14]()

### Categories of Links

Chainer provides various types of Links categorized by their purpose:

| Category | Purpose | Examples |
|----------|---------|----------|
| Learnable connections | Basic neural network layers | Linear, Convolution2D, LSTM |
| Activation/normalization with parameters | Parameterized functions | BatchNormalization, PReLU |
| Machine learning models | Complete models | Classifier |
| Pre-trained models | Ready-to-use models | VGG16Layers, ResNet50Layers |

Sources: [docs/source/reference/links.rst:16-201](), [chainer/links/__init__.py:3-64]()

### Neural Network Layers

The most commonly used Links are neural network layers:

```mermaid
graph TD
    subgraph "Neural Network Layers"
        L["Linear"] -- "implements" --> FC["Fully connected layer"]
        Conv["Convolution2D"] -- "implements" --> C2D["2D convolution"]
        Deconv["Deconvolution2D"] -- "implements" --> D2D["2D deconvolution"]
        BN["BatchNormalization"] -- "implements" --> Norm["Batch normalization"]
        RNN["LSTM/GRU"] -- "implements" --> Recurrent["Recurrent layers"]
    end
```

Sources: [chainer/links/__init__.py:7-64](), [docs/source/reference/links.rst:16-64]()

## Relationship Between Functions and Links

Functions and Links work together in Chainer to define neural networks:

```mermaid
graph TD
    subgraph "Functions and Links Relationship"
        V1["Input Variable"] --> L1["Linear Link"]
        L1 -- "internally calls" --> F1["linear Function"]
        L1 --> V2["Hidden Variable"]
        V2 --> F2["relu Function"]
        F2 --> V3["Activated Variable"]
        V3 --> L2["Linear Link"]
        L2 -- "internally calls" --> F3["linear Function"]
        L2 --> V4["Output Variable"]
        V4 --> F4["softmax_cross_entropy Function"]
        F4 --> V5["Loss Variable"]
    end
```

Sources: [docs/source/reference/functions.rst:6-9](), [docs/source/reference/links.rst:9-14]()

The key distinctions between Functions and Links:

1. **State**: 
   - Functions are typically stateless operations
   - Links contain trainable parameters (weights, biases)

2. **Usage**:
   - Functions perform transformations on Variables
   - Links combine parameters with operations

3. **Implementation**:
   - Functions extend `FunctionNode` and define forward/backward computation
   - Links extend `Link` and encapsulate parameters along with operations

## Example: Linear Interpolation Function

As a concrete example, let's examine how a mathematical function is implemented in Chainer. The `linear_interpolate` function performs an element-wise linear interpolation:

```
f(p, x, y) = p * x + (1 - p) * y
```

The function is implemented in [chainer/functions/math/linear_interpolate.py:7-94]() with:

1. A `LinearInterpolate` class inheriting from `FunctionNode`
2. Forward methods for CPU and GPU implementations
3. A backward method for gradient calculation
4. A wrapper function `linear_interpolate` for easy use

Sources: [chainer/functions/math/linear_interpolate.py:7-94](), [tests/chainer_tests/functions_tests/math_tests/test_linear_interpolate.py:1-60]()

## Conclusion

Functions and Links are the fundamental building blocks of neural networks in Chainer:

- **Functions** provide operations for transforming data with automatic differentiation
- **Links** encapsulate parameters and operations to create neural network layers

Together, they enable the definition and training of complex neural network architectures using Chainer's Define-by-Run approach. For more information on the computational graph and how these components interact during training, see [Computational Graph](#2.3).

---

