<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 3 Layers · fetched 2026-11-19 -->

# Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/tutorial/convolution.md](docs/tutorial/convolution.md)
- [docs/tutorial/data.md](docs/tutorial/data.md)
- [docs/tutorial/forward_backward.md](docs/tutorial/forward_backward.md)
- [docs/tutorial/index.md](docs/tutorial/index.md)
- [docs/tutorial/layers.md](docs/tutorial/layers.md)
- [docs/tutorial/layers/clip.md](docs/tutorial/layers/clip.md)
- [docs/tutorial/loss.md](docs/tutorial/loss.md)
- [docs/tutorial/net_layer_blob.md](docs/tutorial/net_layer_blob.md)
- [docs/tutorial/solver.md](docs/tutorial/solver.md)
- [src/caffe/layers/concat_layer.cpp](src/caffe/layers/concat_layer.cpp)
- [src/caffe/layers/concat_layer.cu](src/caffe/layers/concat_layer.cu)
- [src/caffe/layers/slice_layer.cpp](src/caffe/layers/slice_layer.cpp)
- [src/caffe/layers/slice_layer.cu](src/caffe/layers/slice_layer.cu)
- [src/caffe/test/test_concat_layer.cpp](src/caffe/test/test_concat_layer.cpp)
- [src/caffe/test/test_slice_layer.cpp](src/caffe/test/test_slice_layer.cpp)

</details>



Layers are the fundamental building blocks of neural networks in Caffe. Each layer represents a specific type of computation or transformation operation, taking one or more inputs (bottom blobs) and producing one or more outputs (top blobs). Together, they form the complete network architecture through which data and gradients flow during training and inference.

This document explains the layer concept, describes common layer types, and provides an overview of how layers work within the Caffe framework. For information about the overall network architecture, see [Net and Layer Architecture](#2.2).

## Layer Concept and Operation

A layer in Caffe implements a specific operation with three essential functions:

1. **Setup**: Initializes the layer, verifies input/output dimensions, and allocates memory
2. **Forward**: Computes output from input during the forward pass (inference)
3. **Backward**: Computes gradients during the backward pass (training)

Each layer connects to other layers through blobs, which are Caffe's data containers.

### Layer Architecture

```mermaid
flowchart TB
    subgraph "Layer"
        direction TB
        LayerSetup["Setup()"]
        Forward["Forward_cpu()/Forward_gpu()"]
        Backward["Backward_cpu()/Backward_gpu()"]
    end
    
    bottom["Bottom Blobs<br>(Input)"] --> Forward
    Forward --> top["Top Blobs<br>(Output)"]
    top_diff["Top Diff<br>(Gradient w.r.t. output)"] --> Backward
    Backward --> bottom_diff["Bottom Diff<br>(Gradient w.r.t. input)"]
    
    Backward --> param_diff["Parameter Diff<br>(Gradient w.r.t. weights)"]
    param["Layer Parameters<br>(Weights)"] --> Forward
```

Sources: [docs/tutorial/net_layer_blob.md:62-81](https://github.com/BVLC/caffe/blob/master/docs/tutorial/net_layer_blob.md), [docs/tutorial/forward_backward.md:1-37](https://github.com/BVLC/caffe/blob/master/docs/tutorial/forward_backward.md)

## Layer Hierarchy

Caffe provides a rich set of layer types organized in a hierarchical structure, all inheriting from the base `Layer` class.

```mermaid
classDiagram
    Layer <|-- DataLayer
    Layer <|-- ConvolutionLayer
    Layer <|-- PoolingLayer
    Layer <|-- InnerProductLayer
    Layer <|-- LossLayer
    Layer <|-- ActivationLayer
    Layer <|-- CommonLayer
    
    DataLayer <|-- ImageDataLayer
    DataLayer <|-- DatabaseDataLayer
    DataLayer <|-- MemoryDataLayer
    
    ConvolutionLayer <|-- DeconvolutionLayer
    
    ActivationLayer <|-- ReLULayer
    ActivationLayer <|-- SigmoidLayer
    ActivationLayer <|-- TanHLayer
    
    CommonLayer <|-- ConcatLayer
    CommonLayer <|-- SliceLayer
    CommonLayer <|-- EltwiseLayer
    
    LossLayer <|-- SoftmaxWithLossLayer
    LossLayer <|-- EuclideanLossLayer
    
    class Layer {
        +SetUp()
        +Forward_cpu()
        +Forward_gpu()
        +Backward_cpu()
        +Backward_gpu()
    }
```

Sources: [docs/tutorial/layers.md:5-137](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

## Layer Categories

Caffe layers can be broadly categorized based on their functionality:

### Data Layers

Data layers serve as entry points for data into the network. They load data from various sources (databases, files, memory) and convert it into blobs for processing.

Examples:
- **Image Data Layer**: Loads images directly from files
- **Database Layer**: Reads data from LMDB or LevelDB
- **HDF5 Input Layer**: Reads from HDF5 files
- **Memory Data Layer**: Uses in-memory data

Sources: [docs/tutorial/layers.md:11-29](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Vision Layers

Vision layers typically process image data through operations like convolution and pooling.

Examples:
- **Convolution Layer**: Applies convolution operation with learnable filters
- **Pooling Layer**: Performs max, average, or stochastic pooling
- **Deconvolution Layer**: Performs transposed convolution

Sources: [docs/tutorial/layers.md:31-48](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Recurrent Layers

Recurrent layers process sequential data with feedback connections.

Examples:
- **Recurrent Layer**: Basic recurrent neural network
- **LSTM Layer**: Long Short-Term Memory network
- **RNN Layer**: Various RNN implementations

Sources: [docs/tutorial/layers.md:50-57](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Common Layers

Common layers perform general operations found in many neural network architectures.

Examples:
- **Inner Product Layer**: Fully connected layer (matrix multiplication)
- **Dropout Layer**: Applies dropout regularization
- **Embed Layer**: Embeds one-hot encoded vectors

Sources: [docs/tutorial/layers.md:58-65](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Normalization Layers

Normalization layers adjust feature statistics to improve convergence and generalization.

Examples:
- **Local Response Normalization (LRN)**: Local normalization across channels
- **Batch Normalization**: Normalizes outputs across mini-batches
- **Mean Variance Normalization (MVN)**: Normalizes features by mean and variance

Sources: [docs/tutorial/layers.md:66-72](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Activation/Neuron Layers

Activation layers apply element-wise non-linear transformations.

Examples:
- **ReLU/Leaky ReLU**: Rectified linear and leaky rectified linear units
- **Sigmoid**: Sigmoid activation function
- **TanH**: Hyperbolic tangent activation
- **ELU**: Exponential linear unit

Sources: [docs/tutorial/layers.md:74-99](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Utility Layers

Utility layers manipulate data shapes or perform operations that don't involve learning.

Examples:
- **Flatten/Reshape**: Change data dimensions
- **Concat**: Merge multiple blobs along a specified axis
- **Slice**: Split a blob along a specified axis
- **Eltwise**: Element-wise operations (sum, product)

Sources: [docs/tutorial/layers.md:100-121](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md)

### Loss Layers

Loss layers compute the objective function to be minimized during training.

Examples:
- **Softmax with Loss**: Multinomial logistic loss
- **Euclidean Loss**: Sum of squares (L2) loss
- **Sigmoid Cross-Entropy Loss**: Binary cross-entropy loss
- **Contrastive Loss**: Distance-based loss for pairs

Sources: [docs/tutorial/layers.md:122-136](https://github.com/BVLC/caffe/blob/master/docs/tutorial/layers.md), [docs/tutorial/loss.md:1-52](https://github.com/BVLC/caffe/blob/master/docs/tutorial/loss.md)

## Layer Implementation Details

Let's examine the implementation of two example utility layers to understand how layers work internally:

### Concat Layer

The Concat layer merges multiple input blobs along a specified dimension.

```mermaid
flowchart LR
    subgraph "Input Blobs"
        in1["Blob 1<br>4x3x10x10"]
        in2["Blob 2<br>4x5x10x10"]
    end
    
    subgraph "ConcatLayer"
        direction TB
        op["concat_axis = 1<br>(channels)"]
    end
    
    subgraph "Output Blob"
        out["Output<br>4x8x10x10"]
    end
    
    in1 --> op
    in2 --> op
    op --> out
```

Key implementation points:
- Takes multiple input blobs and produces a single output blob
- Concatenation axis can be specified (default is channel dimension)
- Requires all dimensions except the concat axis to match across inputs
- Efficiently copies data from input blobs to corresponding sections of output blob

Sources: [src/caffe/layers/concat_layer.cpp:1-104](https://github.com/BVLC/caffe/blob/master/src/caffe/layers/concat_layer.cpp), [src/caffe/layers/concat_layer.cu:1-73](https://github.com/BVLC/caffe/blob/master/src/caffe/layers/concat_layer.cu)

### Slice Layer

The Slice layer performs the inverse operation of Concat, splitting an input blob along a specified dimension.

```mermaid
flowchart LR
    subgraph "Input Blob"
        in["Input<br>4x12x10x10"]
    end
    
    subgraph "SliceLayer"
        direction TB
        op["slice_axis = 1<br>slice_points = [3, 8]"]
    end
    
    subgraph "Output Blobs"
        out1["Blob 1<br>4x3x10x10"]
        out2["Blob 2<br>4x5x10x10"]
        out3["Blob 3<br>4x4x10x10"]
    end
    
    in --> op
    op --> out1
    op --> out2
    op --> out3
```

Key implementation points:
- Takes a single input blob and produces multiple output blobs
- Slicing points can be specified explicitly or equally divided
- Output blobs retain all dimensions except the sliced dimension
- Efficiently copies corresponding sections from input to output blobs

Sources: [src/caffe/layers/slice_layer.cpp:1-126](https://github.com/BVLC/caffe/blob/master/src/caffe/layers/slice_layer.cpp), [src/caffe/layers/slice_layer.cu:1-71](https://github.com/BVLC/caffe/blob/master/src/caffe/layers/slice_layer.cu)

## Layer Parameter Configuration

Layers are configured through a protocol buffer definition that specifies layer type, connections, and parameters. Here's a general layer definition format:

```
layer {
  name: "layer_name"
  type: "LayerType"
  bottom: "input_blob_name"
  top: "output_blob_name"
  
  // Layer-specific parameters
  layer_type_param {
    // Parameters specific to this layer type
  }
  
  // Optional common parameters
  include/exclude { ... }  // When to include this layer
  propagate_down: true/false  // Whether to backpropagate to this input
}
```

For example, a Convolution layer might be defined as:

```
layer {
  name: "conv1"
  type: "Convolution"
  bottom: "data"
  top: "conv1"
  convolution_param {
    num_output: 96
    kernel_size: 11
    stride: 4
  }
}
```

Sources: [docs/tutorial/net_layer_blob.md:83-122](https://github.com/BVLC/caffe/blob/master/docs/tutorial/net_layer_blob.md)

## Forward and Backward Operations

Every layer implements forward and backward operations for both CPU and GPU:

### Forward Pass

The forward pass computes output values given inputs:

1. Receives input data as bottom blobs
2. Applies the layer's specific operation
3. Stores results in top blobs

Example from `ConcatLayer`:
```cpp
template <typename Dtype>
void ConcatLayer<Dtype>::Forward_cpu(const vector<Blob<Dtype>*>& bottom,
      const vector<Blob<Dtype>*>& top) {
  if (bottom.size() == 1) { return; }
  Dtype* top_data = top[0]->mutable_cpu_data();
  int offset_concat_axis = 0;
  const int top_concat_axis = top[0]->shape(concat_axis_);
  for (int i = 0; i < bottom.size(); ++i) {
    const Dtype* bottom_data = bottom[i]->cpu_data();
    const int bottom_concat_axis = bottom[i]->shape(concat_axis_);
    for (int n = 0; n < num_concats_; ++n) {
      caffe_copy(bottom_concat_axis * concat_input_size_,
          bottom_data + n * bottom_concat_axis * concat_input_size_,
          top_data + (n * top_concat_axis + offset_concat_axis)
              * concat_input_size_);
    }
    offset_concat_axis += bottom_concat_axis;
  }
}
```

### Backward Pass

The backward pass computes gradients for learning:

1. Receives gradient with respect to outputs (top_diff)
2. Computes gradient with respect to inputs (bottom_diff)
3. For layers with parameters, computes gradient with respect to parameters

Example from `ConcatLayer`:
```cpp
template <typename Dtype>
void ConcatLayer<Dtype>::Backward_cpu(const vector<Blob<Dtype>*>& top,
      const vector<bool>& propagate_down, const vector<Blob<Dtype>*>& bottom) {
  if (bottom.size() == 1) { return; }
  const Dtype* top_diff = top[0]->cpu_diff();
  int offset_concat_axis = 0;
  const int top_concat_axis = top[0]->shape(concat_axis_);
  for (int i = 0; i < bottom.size(); ++i) {
    const int bottom_concat_axis = bottom[i]->shape(concat_axis_);
    if (propagate_down[i]) {
      Dtype* bottom_diff = bottom[i]->mutable_cpu_diff();
      for (int n = 0; n < num_concats_; ++n) {
        caffe_copy(bottom_concat_axis * concat_input_size_, top_diff +
            (n * top_concat_axis + offset_concat_axis) * concat_input_size_,
            bottom_diff + n * bottom_concat_axis * concat_input_size_);
      }
    }
    offset_concat_axis += bottom_concat_axis;
  }
}
```

Sources: [src/caffe/layers/concat_layer.cpp:56-95](https://github.com/BVLC/caffe/blob/master/src/caffe/layers/concat_layer.cpp), [docs/tutorial/forward_backward.md:5-37](https://github.com/BVLC/caffe/blob/master/docs/tutorial/forward_backward.md)

## Creating Custom Layers

Caffe can be extended by implementing new layer types. To create a custom layer:

1. Define the layer class inheriting from `Layer<Dtype>`
2. Implement required methods: `LayerSetUp()`, `Reshape()`, `Forward_cpu()`, `Backward_cpu()`
3. Optionally implement GPU versions: `Forward_gpu()`, `Backward_gpu()`
4. Register the layer using the `REGISTER_LAYER_CLASS` macro

Another option is to use the Python layer interface, which allows creating custom layers in Python.

## Data Flow Through Layers

Let's examine how data flows through layers during network operation:

```mermaid
flowchart TD
    subgraph "Network Data Flow"
        direction TB
        data["Data Layer<br>(Input)"] --> conv1["Convolution Layer"]
        conv1 --> relu1["ReLU Layer"]
        relu1 --> pool1["Pooling Layer"]
        pool1 --> conv2["Convolution Layer"]
        conv2 --> relu2["ReLU Layer"]
        relu2 --> pool2["Pooling Layer"]
        pool2 --> ip1["InnerProduct Layer<br>(Fully Connected)"]
        ip1 --> relu3["ReLU Layer"]
        relu3 --> ip2["InnerProduct Layer<br>(Fully Connected)"]
        ip2 --> loss["Loss Layer"]
    end
    
    subgraph "Forward Pass"
        direction LR
        fwd_flow["Data flows bottom to top"]
    end
    
    subgraph "Backward Pass"
        direction RL
        bwd_flow["Gradients flow top to bottom"]
    end
    
    fwd_flow -.-> data
    loss -.-> bwd_flow
```

Sources: [docs/tutorial/forward_backward.md:1-37](https://github.com/BVLC/caffe/blob/master/docs/tutorial/forward_backward.md), [docs/tutorial/net_layer_blob.md:83-122](https://github.com/BVLC/caffe/blob/master/docs/tutorial/net_layer_blob.md)

## Summary

Layers are the fundamental computational units in Caffe:

- Each layer implements a specific operation (convolution, pooling, activation, etc.)
- Layers communicate through blobs (data containers)
- Layers define forward pass (inference) and backward pass (learning)
- Most layers have both CPU and GPU implementations
- Layers are configured through protocol buffer definitions
- The network is a directed acyclic graph (DAG) of layers

Understanding the different layer types and how they operate is essential for designing effective neural networks with Caffe.

---

