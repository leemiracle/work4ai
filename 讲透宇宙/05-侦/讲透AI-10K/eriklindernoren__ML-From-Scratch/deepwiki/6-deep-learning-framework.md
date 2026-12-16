<!-- source: DeepWiki mcp.deepwiki.com · repo eriklindernoren/ML-From-Scratch · page 6 Deep Learning Framework · fetched 2026-11-19 -->

# Deep Learning Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlfromscratch/deep_learning/layers.py](mlfromscratch/deep_learning/layers.py)
- [mlfromscratch/deep_learning/loss_functions.py](mlfromscratch/deep_learning/loss_functions.py)
- [mlfromscratch/deep_learning/neural_network.py](mlfromscratch/deep_learning/neural_network.py)
- [mlfromscratch/deep_learning/optimizers.py](mlfromscratch/deep_learning/optimizers.py)
- [mlfromscratch/examples/convolutional_neural_network.py](mlfromscratch/examples/convolutional_neural_network.py)
- [mlfromscratch/examples/multilayer_perceptron.py](mlfromscratch/examples/multilayer_perceptron.py)
- [mlfromscratch/examples/perceptron.py](mlfromscratch/examples/perceptron.py)
- [mlfromscratch/examples/recurrent_neural_network.py](mlfromscratch/examples/recurrent_neural_network.py)
- [mlfromscratch/supervised_learning/naive_bayes.py](mlfromscratch/supervised_learning/naive_bayes.py)

</details>



## Purpose and Scope

This document describes the Deep Learning Framework implemented in the ML-From-Scratch repository. The framework provides a modular, NumPy-based implementation of neural networks without relying on high-level libraries like TensorFlow or PyTorch. It serves educational purposes by exposing the inner workings of deep learning while maintaining a clean API.

For specific neural network types built using this framework, see:
- [Neural Network Models](#3.4)
- [Generative Models](#4.1)

## Architecture Overview

The framework is built around a core `NeuralNetwork` class that acts as a container for layers. It follows a sequential model architecture where layers are stacked in order, with each layer implementing forward and backward pass methods.

```mermaid
graph TD
    NN["NeuralNetwork"] --> |contains| Layers["Layers"]
    NN --> |uses| Optimizer["Optimizer"]
    NN --> |uses| Loss["Loss Function"]
    
    Layers --> Layer["Layer Base Class"]
    Layer --> Dense["Dense Layer"]
    Layer --> Conv2D["Conv2D Layer"]
    Layer --> RNN["RNN Layer"]
    Layer --> Pool["Pooling Layers"]
    Layer --> Utility["Utility Layers"]
    
    Dense --> |applies| Act["Activation Functions"]
    Conv2D --> |applies| Act
    RNN --> |applies| Act
    
    Act --> ReLU["ReLU"]
    Act --> Sigmoid["Sigmoid"]
    Act --> Softmax["Softmax"]
    Act --> TanH["TanH"]
    
    Optimizer --> SGD["StochasticGradientDescent"]
    Optimizer --> Adam["Adam"]
    Optimizer --> RMSprop["RMSprop"]
    
    Loss --> CE["CrossEntropy"]
    Loss --> SL["SquareLoss"]
```

Sources: [mlfromscratch/deep_learning/neural_network.py:9-123](), [mlfromscratch/deep_learning/layers.py:10-38]()

## Core Components

### Neural Network Base Class

The `NeuralNetwork` class serves as the foundation of the framework, managing:
- Layer assembly and initialization
- Forward and backward propagation
- Batch-based training process
- Performance tracking and model visualization

```mermaid
classDiagram
    class NeuralNetwork {
        +layers: List
        +optimizer: Optimizer
        +loss_function: Loss
        +errors: Dict
        +add(layer)
        +fit(X, y, n_epochs, batch_size)
        +train_on_batch(X, y)
        +test_on_batch(X, y)
        +predict(X)
        +summary(name)
        -_forward_pass(X, training)
        -_backward_pass(loss_grad)
    }
```

Key methods:
- `add()`: Appends a layer to the network and initializes its weights if needed
- `fit()`: Trains the model over multiple epochs with batch processing
- `_forward_pass()`: Propagates input through all layers
- `_backward_pass()`: Propagates gradients backward and updates weights

Sources: [mlfromscratch/deep_learning/neural_network.py:9-123]()

### Layer System

All network layers inherit from a base `Layer` class that defines a common interface:

```mermaid
classDiagram
    Layer <|-- Dense
    Layer <|-- Conv2D
    Layer <|-- RNN
    Layer <|-- PoolingLayer
    Layer <|-- BatchNormalization
    Layer <|-- Dropout
    Layer <|-- Flatten
    Layer <|-- Activation
    
    PoolingLayer <|-- MaxPooling2D
    PoolingLayer <|-- AveragePooling2D
    
    class Layer {
        +set_input_shape(shape)
        +layer_name()
        +parameters()
        +forward_pass(X, training)
        +backward_pass(accum_grad)
        +output_shape()
    }
    
    class Dense {
        -W: weights
        -w0: bias
        -layer_input
        +initialize(optimizer)
        +forward_pass(X, training)
        +backward_pass(accum_grad)
    }
```

Sources: [mlfromscratch/deep_learning/layers.py:10-641]()

#### Layer Types

1. **Dense Layer**: Fully-connected layer implementing:
   - Matrix multiplication (X·W + b) in forward pass
   - Gradient calculation and weight updates in backward pass

2. **Convolutional Layer (Conv2D)**: 
   - Performs 2D convolutions using efficient im2col operations
   - Supports different padding modes and strides

3. **Recurrent Layer (RNN)**:
   - Implements vanilla RNN with tunable truncated backpropagation 
   - Maintains internal state across time steps

4. **Utility Layers**:
   - `BatchNormalization`: Normalizes activations for improved training
   - `Dropout`: Randomly zeroes elements for regularization
   - `Flatten`: Converts multidimensional input to vectors
   - `MaxPooling2D`/`AveragePooling2D`: Downsampling operations
   - `Activation`: Applies non-linear activation functions

Sources: [mlfromscratch/deep_learning/layers.py:41-95](), [mlfromscratch/deep_learning/layers.py:98-196](), [mlfromscratch/deep_learning/layers.py:200-287](), [mlfromscratch/deep_learning/layers.py:290-641]()

### Activation Functions

Activation functions introduce non-linearity to the network. The framework includes:
- ReLU, LeakyReLU
- Sigmoid, TanH
- Softmax (for classification output)
- ELU, SELU, SoftPlus

All activation functions expose a consistent interface:
- Function call for forward computation
- `gradient()` method for backward computation

Sources: [mlfromscratch/deep_learning/layers.py:605-641]()

### Loss Functions

Loss functions measure prediction error and guide training:

```mermaid
classDiagram
    Loss <|-- SquareLoss
    Loss <|-- CrossEntropy
    
    class Loss {
        +loss(y_true, y_pred)
        +gradient(y, y_pred)
        +acc(y, y_pred)
    }
    
    class SquareLoss {
        +loss(y, y_pred)
        +gradient(y, y_pred)
    }
    
    class CrossEntropy {
        +loss(y, p)
        +gradient(y, p)
        +acc(y, p)
    }
```

- `CrossEntropy`: Used for classification tasks
- `SquareLoss`: Used for regression tasks

Sources: [mlfromscratch/deep_learning/loss_functions.py:6-39]()

### Optimizers

Optimizers adjust model weights to minimize the loss function:

```mermaid
classDiagram
    class Optimizer {
        +update(w, grad_wrt_w)
    }
    
    Optimizer <|-- StochasticGradientDescent
    Optimizer <|-- Adam
    Optimizer <|-- RMSprop
    Optimizer <|-- Adagrad
    Optimizer <|-- Adadelta
    
    class StochasticGradientDescent {
        +learning_rate
        +momentum
        +update(w, grad_wrt_w)
    }
    
    class Adam {
        +learning_rate
        +b1: decay_rate_1
        +b2: decay_rate_2
        +update(w, grad_wrt_w)
    }
```

The framework implements standard optimization algorithms:
- SGD with momentum
- Adam, RMSprop
- Adagrad, Adadelta

Each optimizer exposes an `update(w, grad_wrt_w)` method that returns updated weights.

Sources: [mlfromscratch/deep_learning/optimizers.py:8-130]()

## Training Process

The training process follows this flow:

```mermaid
sequenceDiagram
    participant User
    participant NN as "NeuralNetwork"
    participant Layer
    participant Optimizer
    participant Loss
    
    User->>NN: Initialize(optimizer, loss)
    User->>NN: Add Layers
    User->>NN: fit(X_train, y_train)
    
    loop For each epoch
        loop For each batch
            NN->>Layer: forward_pass(X_batch)
            Layer-->>NN: Output
            NN->>Loss: Calculate Loss & Acc
            Loss-->>NN: Loss Value & Gradient
            NN->>Layer: backward_pass(gradient)
            Layer->>Optimizer: Update Weights
        end
        
        opt If validation data provided
            NN->>NN: test_on_batch(X_val, y_val)
            NN->>NN: Record validation error
        end
    end
    
    User->>NN: predict(X_test)
    NN-->>User: Prediction Result
```

1. The forward pass propagates data through all layers
2. Loss and gradients are calculated
3. The backward pass updates weights in each layer
4. The process repeats for each batch in each epoch

Sources: [mlfromscratch/deep_learning/neural_network.py:73-88](), [mlfromscratch/deep_learning/neural_network.py:90-101]()

## Usage Examples

### Multilayer Perceptron

```python
# Create neural network with Adam optimizer and Cross Entropy loss
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy,
                    validation_data=(X_test, y_test))

# Add layers
clf.add(Dense(512, input_shape=(n_features,)))
clf.add(Activation('leaky_relu'))
clf.add(Dense(512))
clf.add(Activation('leaky_relu'))
clf.add(Dropout(0.25))
clf.add(Dense(10))
clf.add(Activation('softmax'))

# Train
train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/multilayer_perceptron.py:37-58]()

### Convolutional Neural Network

```python
# Create neural network
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy,
                    validation_data=(X_test, y_test))

# Add convolutional layers
clf.add(Conv2D(n_filters=16, filter_shape=(3,3), input_shape=(1,8,8), padding='same'))
clf.add(Activation('relu'))
clf.add(Dropout(0.25))
clf.add(BatchNormalization())
clf.add(Conv2D(n_filters=32, filter_shape=(3,3), padding='same'))
clf.add(Activation('relu'))
clf.add(Flatten())
clf.add(Dense(10))
clf.add(Activation('softmax'))

# Train
train_err, val_err = clf.fit(X_train, y_train, n_epochs=50, batch_size=256)
```

Sources: [mlfromscratch/examples/convolutional_neural_network.py:42-65]()

### Recurrent Neural Network

```python
# Create neural network
clf = NeuralNetwork(optimizer=Adam(),
                    loss=CrossEntropy)

# Add RNN layer
clf.add(RNN(10, activation="tanh", bptt_trunc=5, input_shape=(10, 61)))
clf.add(Activation('softmax'))

# Train
train_err, _ = clf.fit(X_train, y_train, n_epochs=500, batch_size=512)
```

Sources: [mlfromscratch/examples/recurrent_neural_network.py:47-61]()

## Model Debugging and Visualization

The framework provides a `summary()` method that displays layer information:

```
+---------------------+
|    Model Summary    |
+---------------------+
Input Shape: (64,)
+----------------------+---------------+----------------+
|     Layer Type       |  Parameters   |  Output Shape  |
+----------------------+---------------+----------------+
| Dense                | 33280         | (512,)         |
| Activation (LeakyRe  | 0             | (512,)         |
| Dense                | 262656        | (512,)         |
| Activation (LeakyRe  | 0             | (512,)         |
| Dropout              | 0             | (512,)         |
| Dense                | 5130          | (10,)          |
| Activation (Softmax  | 0             | (10,)          |
+----------------------+---------------+----------------+
Total Parameters: 301066
```

Additionally, the framework tracks training and validation errors that can be plotted to visualize learning progress.

Sources: [mlfromscratch/deep_learning/neural_network.py:103-119]()

## Implementation Benefits

The framework offers several advantages:

1. **Educational Value**: Clear implementation shows how deep learning algorithms work
2. **Modularity**: Components can be mixed and matched to create different architectures
3. **Pythonic Interface**: API similar to higher-level frameworks but with transparent implementation
4. **Minimal Dependencies**: Relies primarily on NumPy for computation
5. **Extensibility**: Easy to add new layer types, activation functions, or optimizers

By using this framework, users can gain deeper understanding of neural network concepts while building functional models.

---

