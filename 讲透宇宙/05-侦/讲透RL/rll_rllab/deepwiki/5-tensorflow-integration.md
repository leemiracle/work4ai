<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · page 5 TensorFlow Integration · fetched 2026-11-13 -->

# TensorFlow Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sandbox/rocky/tf/__init__.py](sandbox/rocky/tf/__init__.py)
- [sandbox/rocky/tf/core/layers.py](sandbox/rocky/tf/core/layers.py)
- [sandbox/rocky/tf/policies/gaussian_gru_policy.py](sandbox/rocky/tf/policies/gaussian_gru_policy.py)
- [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](sandbox/rocky/tf/policies/gaussian_lstm_policy.py)
- [sandbox/rocky/tf/spaces/box.py](sandbox/rocky/tf/spaces/box.py)
- [sandbox/rocky/tf/spaces/discrete.py](sandbox/rocky/tf/spaces/discrete.py)
- [sandbox/rocky/tf/spaces/product.py](sandbox/rocky/tf/spaces/product.py)

</details>



This document covers the TensorFlow implementation in rllab, which provides an alternative to the default Theano backend. It explains how to use TensorFlow for building policies, defining spaces, and implementing reinforcement learning algorithms within the rllab framework. For information about specific TensorFlow algorithms, see [TensorFlow Algorithms](#5.3).

## Overview

rllab supports TensorFlow as an alternative backend for implementing reinforcement learning algorithms and policies. This integration lives in the `sandbox/rocky/tf` directory and provides TensorFlow-specific implementations of core rllab components.

```mermaid
graph TD
    subgraph "rllab Core"
        ENV["Environment System"]
        ALG["Algorithm System"]
        POL["Policy System"]
        SMP["Sampling System"]
    end
    
    subgraph "TensorFlow Integration"
        TF_SPACES["TF Spaces"]
        TF_POL["TF Policies"]
        TF_LAYERS["TF Layers"]
        TF_NET["TF Networks"]
        TF_DIST["TF Distributions"]
    end
    
    ENV --> TF_SPACES
    TF_SPACES --> TF_POL
    TF_LAYERS --> TF_POL
    TF_NET --> TF_POL
    TF_DIST --> TF_POL
    TF_POL --> ALG
    SMP --> TF_POL
```

*Diagram: TensorFlow Integration Architecture*

Sources: [sandbox/rocky/tf/__init__.py](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/spaces/box.py]()

## TensorFlow Spaces

The TensorFlow integration provides TensorFlow-compatible versions of the standard rllab spaces. These spaces inherit from their Theano counterparts but implement TensorFlow-specific methods for tensor creation and manipulation.

```mermaid
classDiagram
    class Space {
        <<Abstract>>
        +sample()
        +contains(x)
        +flatten(x)
        +unflatten(x)
    }
    
    class TheanoBox {
        +new_tensor_variable()
    }
    
    class TFBox {
        +new_tensor_variable(name, extra_dims, flatten)
        +dtype: tf.float32
    }
    
    class TFDiscrete {
        +new_tensor_variable(name, extra_dims)
        +dtype: tf.uint8
    }
    
    class TFProduct {
        +new_tensor_variable(name, extra_dims)
        +components
    }
    
    Space <|-- TheanoBox
    TheanoBox <|-- TFBox
    Space <|-- TFDiscrete
    Space <|-- TFProduct
```

*Diagram: TensorFlow Space Classes*

Sources: [sandbox/rocky/tf/spaces/box.py](), [sandbox/rocky/tf/spaces/discrete.py](), [sandbox/rocky/tf/spaces/product.py]()

### Box Space

The TensorFlow `Box` space extends the Theano Box space and provides TensorFlow-specific methods for creating tensor variables:

```python
def new_tensor_variable(self, name, extra_dims, flatten=True):
    if flatten:
        return tf.placeholder(tf.float32, shape=[None] * extra_dims + [self.flat_dim], name=name)
    return tf.placeholder(tf.float32, shape=[None] * extra_dims + list(self.shape), name=name)
```

Sources: [sandbox/rocky/tf/spaces/box.py:7-9]()

### Discrete Space

The TensorFlow `Discrete` space implements a space for discrete actions (e.g., integers from 0 to n-1) and includes TensorFlow-specific tensor creation:

```python
def new_tensor_variable(self, name, extra_dims):
    return tf.placeholder(dtype=tf.uint8, shape=[None] * extra_dims + [self.flat_dim], name=name)
```

Sources: [sandbox/rocky/tf/spaces/discrete.py:59-61]()

### Product Space

The `Product` space allows combining multiple spaces into a single space, with TensorFlow-specific tensor handling:

```python
def new_tensor_variable(self, name, extra_dims):
    return tf.placeholder(
        dtype=self._common_dtype,
        shape=[None] * extra_dims + [self.flat_dim],
        name=name,
    )
```

Sources: [sandbox/rocky/tf/spaces/product.py:27-32]()

## TensorFlow Layers and Networks

The TensorFlow integration includes a comprehensive set of neural network layers implemented in TensorFlow, mirroring the functionality available in the Theano implementation.

```mermaid
graph TD
    subgraph "TF Layers"
        Layer["Layer (Base Class)"]
        InputLayer["InputLayer"]
        MergeLayer["MergeLayer"]
        DenseLayer["DenseLayer"]
        Conv2DLayer["Conv2DLayer"]
        LSTMLayer["LSTMLayer"]
        GRULayer["GRULayer"]
        ParamLayer["ParamLayer"]
        FlattenLayer["FlattenLayer"]
        ConcatLayer["ConcatLayer"]
    end
    
    Layer --> InputLayer
    Layer --> DenseLayer
    Layer --> Conv2DLayer
    Layer --> ParamLayer
    Layer --> FlattenLayer
    Layer --> LSTMLayer
    Layer --> GRULayer
    
    Layer --> MergeLayer
    MergeLayer --> ConcatLayer
```

*Diagram: TensorFlow Layer Hierarchy*

Sources: [sandbox/rocky/tf/core/layers.py:113-196](), [sandbox/rocky/tf/core/layers.py:377-404]()

Key layer implementations include:

- **Layer**: Base class for all layers
- **InputLayer**: Layer for input data
- **DenseLayer**: Fully connected layer
- **Conv2DLayer**: 2D convolutional layer
- **LSTMLayer**: Long Short-Term Memory recurrent layer
- **GRULayer**: Gated Recurrent Unit layer
- **ParamLayer**: Layer for trainable parameters
- **FlattenLayer**: Layer for flattening input dimensions
- **ConcatLayer**: Layer for concatenating multiple inputs

Sources: [sandbox/rocky/tf/core/layers.py]()

## TensorFlow Policies

The TensorFlow integration provides policy implementations that use TensorFlow for computation. These policies inherit from the base `StochasticPolicy` class and implement the necessary methods for action sampling and distribution handling.

```mermaid
classDiagram
    class StochasticPolicy {
        <<Abstract>>
        +get_action(observation)
        +get_actions(observations)
        +dist_info_sym(obs_var, state_info_vars)
    }
    
    class LayersPowered {
        +get_params(**tags)
    }
    
    class GaussianLSTMPolicy {
        +__init__(name, env_spec, hidden_dim, ...)
        +dist_info_sym(obs_var, state_info_vars)
        +get_action(observation)
        +get_actions(observations)
        +reset(dones)
        +recurrent: True
    }
    
    class GaussianGRUPolicy {
        +__init__(name, env_spec, hidden_dim, ...)
        +dist_info_sym(obs_var, state_info_vars)
        +get_action(observation)
        +get_actions(observations) 
        +reset(dones)
        +recurrent: True
    }
    
    StochasticPolicy <|-- GaussianLSTMPolicy
    LayersPowered <|-- GaussianLSTMPolicy
    StochasticPolicy <|-- GaussianGRUPolicy
    LayersPowered <|-- GaussianGRUPolicy
```

*Diagram: TensorFlow Policy Classes*

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py]()

### GaussianLSTMPolicy

The `GaussianLSTMPolicy` implements a recurrent policy using LSTM cells:

- Takes observations as input and outputs a Gaussian distribution over actions
- Maintains internal state using LSTM memory cells
- Supports vectorized computation for batch processing

Key implementation details:

```python
def __init__(self, name, env_spec, hidden_dim=32, feature_network=None, state_include_action=True,
             hidden_nonlinearity=tf.tanh, learn_std=True, init_std=1.0, output_nonlinearity=None,
             lstm_layer_cls=L.LSTMLayer, use_peepholes=False):
    # Initialize policy with TensorFlow networks
    # ...
```

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:14-137]()

### GaussianGRUPolicy

The `GaussianGRUPolicy` implements a recurrent policy using GRU cells:

- Similar to `GaussianLSTMPolicy` but uses GRU instead of LSTM cells
- Generally simpler recurrent structure compared to LSTM
- Maintains internal state using GRU hidden units

Key implementation details:

```python
def __init__(self, name, env_spec, hidden_dim=32, feature_network=None, state_include_action=True,
             hidden_nonlinearity=tf.tanh, gru_layer_cls=L.GRULayer, learn_std=True, init_std=1.0,
             output_nonlinearity=None):
    # Initialize policy with TensorFlow networks
    # ...
```

Sources: [sandbox/rocky/tf/policies/gaussian_gru_policy.py:15-134]()

## Using TensorFlow Policies

TensorFlow policies can be used with rllab's algorithms just like Theano policies. The main difference is the backend used for computation.

### Policy Structure

```mermaid
graph TD
    subgraph "GaussianLSTMPolicy"
        InputLayer["Input Layer"]
        FeatureNetwork["Feature Network (Optional)"]
        MeanNetwork["LSTM Mean Network"]
        LogStdLayer["Log Std Parameter Layer"]
        OutputDist["Gaussian Distribution"]
    end
    
    InputLayer --> FeatureNetwork
    FeatureNetwork --> MeanNetwork
    InputLayer --> LogStdLayer
    MeanNetwork --> OutputDist
    LogStdLayer --> OutputDist
```

*Diagram: TensorFlow Policy Structure*

Sources: [sandbox/rocky/tf/policies/gaussian_lstm_policy.py:47-131]()

### Key Components

1. **Input Layer**: Accepts observations and previous actions (if `state_include_action=True`)
2. **Feature Network**: Optional network for feature extraction from raw inputs
3. **Mean Network**: LSTM/GRU network that outputs the mean of the action distribution
4. **Log Std Layer**: Parameter layer that outputs the log standard deviation of the action distribution
5. **Distribution**: Diagonal Gaussian distribution for continuous action spaces

### Example Usage

When using a TensorFlow policy, you would typically:

1. Import the appropriate policy class
2. Create an instance with the desired parameters
3. Connect it to an algorithm (like TRPO or PPO)
4. Run your experiment

## TensorFlow-Specific Features

The TensorFlow integration provides several features specific to TensorFlow:

1. **Computational Efficiency**: TensorFlow's graph-based computation can be more efficient for certain workloads
2. **GPU Acceleration**: TensorFlow provides built-in GPU support
3. **TensorBoard Integration**: Visualization of training progress and network architecture
4. **Larger Ecosystem**: Access to the broader TensorFlow ecosystem for additional tools and models

## Conclusion

The TensorFlow integration in rllab provides a comprehensive alternative to the Theano backend, with implementations of spaces, layers, networks, policies, and algorithms. It allows users to leverage TensorFlow's features while still working within the rllab framework.

For more information on specific TensorFlow algorithms, see [TensorFlow Algorithms](#5.3). For information on TensorFlow policies, see [TensorFlow Policies](#5.1).

Sources: [sandbox/rocky/tf/__init__.py](), [sandbox/rocky/tf/policies/gaussian_lstm_policy.py](), [sandbox/rocky/tf/policies/gaussian_gru_policy.py](), [sandbox/rocky/tf/spaces/box.py](), [sandbox/rocky/tf/spaces/discrete.py](), [sandbox/rocky/tf/spaces/product.py](), [sandbox/rocky/tf/core/layers.py]()

---

