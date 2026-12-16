<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · extra page Convolutional and Fully Connected Layers · fetched 2026-11-19 -->

# Convolutional and Fully Connected Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_dotproducts.js](src/convnet_layers_dotproducts.js)

</details>



## Purpose and Scope

This document covers the implementation of ConvLayer (convolutional layer) and FullyConnLayer (fully connected layer) in ConvNetJS. These layers form the primary computational building blocks of neural networks as they perform dot products between inputs and weights, albeit with different connectivity patterns and weight sharing schemes. Both layers are implemented in the same file due to their similar mathematical foundations.

For information about activation and pooling operations that typically follow these layers, see [Activation and Pooling Layers](#2.3.3). For information about the data structure used by these layers, see [Vol: The Data Structure](#2.1).

Sources: [src/convnet_layers_dotproducts.js:5-10]()

## Layer Hierarchy

```mermaid
graph TD
    Layer["Layer Interface"] --> DP["Dot Product Layers"]
    DP --> ConvLayer["ConvLayer (Convolutional)"]
    DP --> FullyConnLayer["FullyConnLayer (Fully Connected)"]
    
    ConvLayer --"Forward Pass"--> OutputConv["Convoluted Output (Feature Maps)"]
    FullyConnLayer --"Forward Pass"--> OutputFC["Vector Output"]
    
    ConvLayer --"Uses"--> Vol1["Vol: Stores Filters 
    and Biases"]
    FullyConnLayer --"Uses"--> Vol2["Vol: Stores Weights
    and Biases"]
```

Sources: [src/convnet_layers_dotproducts.js:7-10](), [src/convnet_layers_dotproducts.js:11-171](), [src/convnet_layers_dotproducts.js:173-270]()

## Convolutional Layer (ConvLayer)

The ConvLayer implements 2D convolution operations with configurable filter size, stride, and padding. It applies a set of learnable filters to its input, producing an output volume of feature maps.

### Parameters and Properties

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| filters | Number | Yes | Number of filters (output depth) |
| sx | Number | Yes | Width of each filter |
| in_depth | Number | Yes | Depth of input volume |
| in_sx | Number | Yes | Width of input volume |
| in_sy | Number | Yes | Height of input volume |
| sy | Number | No | Height of each filter (defaults to sx) |
| stride | Number | No | Step size for sliding filter (defaults to 1) |
| pad | Number | No | Zero padding around input borders (defaults to 0) |
| l1_decay_mul | Number | No | L1 regularization multiplier (defaults to 0) |
| l2_decay_mul | Number | No | L2 regularization multiplier (defaults to 1) |

Sources: [src/convnet_layers_dotproducts.js:11-40]()

### Convolution Operation

```mermaid
graph TD
    subgraph "ConvLayer Structure"
        Input["Input Volume (in_sx × in_sy × in_depth)"]
        Filters["Filters (out_depth filters of 
        size sx × sy × in_depth)"]
        Biases["Biases (1 × 1 × out_depth)"]
        Output["Output Volume 
        (out_sx × out_sy × out_depth)"]
    end
    
    Input --> Convolution["Convolution Operation"]
    Filters --> Convolution
    Convolution --> BiasAddition["Add Bias"]
    Biases --> BiasAddition
    BiasAddition --> Output
    
    subgraph "Dimensions"
        Calc["out_sx = floor((in_sx + 2*pad - sx)/stride + 1)
        out_sy = floor((in_sy + 2*pad - sy)/stride + 1)"]
    end
```

Sources: [src/convnet_layers_dotproducts.js:32-33](), [src/convnet_layers_dotproducts.js:43-82]()

### Implementation Details

1. **Initialization**:
   - Creates an array of filter volumes: `this.filters` (each is a Vol of size sx × sy × in_depth)
   - Creates a bias volume: `this.biases` (a Vol of size 1 × 1 × out_depth)

2. **Forward Pass**:
   - Iterates through each spatial position in the output volume
   - For each position, computes the convolution by sliding the filter over the input
   - Adds the bias term for each filter
   - Stores results in the output volume

3. **Backward Pass**:
   - Computes gradients of the loss with respect to filters and biases
   - Computes gradients of the loss with respect to the input volume for backpropagation

Sources: [src/convnet_layers_dotproducts.js:37-40](), [src/convnet_layers_dotproducts.js:43-82](), [src/convnet_layers_dotproducts.js:83-121]()

## Fully Connected Layer (FullyConnLayer)

The FullyConnLayer implements a traditional fully connected neural network layer where each output neuron is connected to every input neuron. It's equivalent to a ConvLayer with filters that cover the entire input volume.

### Parameters and Properties

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| num_neurons or filters | Number | Yes | Number of output neurons |
| in_sx | Number | Yes | Width of input volume |
| in_sy | Number | Yes | Height of input volume |
| in_depth | Number | Yes | Depth of input volume |
| l1_decay_mul | Number | No | L1 regularization multiplier (defaults to 0) |
| l2_decay_mul | Number | No | L2 regularization multiplier (defaults to 1) |
| bias_pref | Number | No | Initial bias value (defaults to 0) |

Sources: [src/convnet_layers_dotproducts.js:173-194]()

### Fully Connected Operation

```mermaid
graph TD
    subgraph "FullyConnLayer Structure"
        Input["Input Volume (Flattened to 1D Array)"]
        Weights["Weights (array of out_depth filters,
        each of size 1 × 1 × num_inputs)"]
        Biases["Biases (1 × 1 × out_depth)"]
        Output["Output Volume (1 × 1 × out_depth)"]
    end
    
    Input --> DotProduct["Dot Product Operations"]
    Weights --> DotProduct
    DotProduct --> BiasAddition["Add Bias"]
    Biases --> BiasAddition
    BiasAddition --> Output
    
    subgraph "Details"
        Calc["num_inputs = in_sx * in_sy * in_depth
        out_sx = 1, out_sy = 1"]
    end
```

Sources: [src/convnet_layers_dotproducts.js:184-188](), [src/convnet_layers_dotproducts.js:198-213]()

### Implementation Details

1. **Initialization**:
   - Computes total number of inputs: `this.num_inputs` (in_sx * in_sy * in_depth)
   - Creates an array of weight volumes: `this.filters` (each is a Vol of size 1 × 1 × num_inputs)
   - Creates a bias volume: `this.biases` (a Vol of size 1 × 1 × out_depth)

2. **Forward Pass**:
   - For each output neuron, computes the dot product between its weight vector and the flattened input
   - Adds the bias term for each output neuron
   - Stores results in the output volume (size 1 × 1 × out_depth)

3. **Backward Pass**:
   - Computes gradients of the loss with respect to weights and biases
   - Computes gradients of the loss with respect to the input volume for backpropagation

Sources: [src/convnet_layers_dotproducts.js:192-194](), [src/convnet_layers_dotproducts.js:198-213](), [src/convnet_layers_dotproducts.js:214-228]()

## Common Methods and Patterns

Both ConvLayer and FullyConnLayer share similar interfaces and methods:

### Parameter and Gradient Management

Both layers implement `getParamsAndGrads()` which returns an array of parameter/gradient pairs for the optimization algorithms. This includes:
- Parameters and gradients for all filters/weights
- Parameters and gradients for biases (with regularization disabled)

Sources: [src/convnet_layers_dotproducts.js:122-129](), [src/convnet_layers_dotproducts.js:229-236]()

### Serialization

Both layers implement `toJSON()` and `fromJSON()` methods to support saving and loading models:

1. **toJSON()**:
   - Serializes all layer configuration parameters
   - Serializes all filters/weights and biases

2. **fromJSON()**:
   - Reconstructs the layer from a serialized state
   - Restores all filters/weights and biases

Sources: [src/convnet_layers_dotproducts.js:130-170](), [src/convnet_layers_dotproducts.js:237-269]()

## Performance Considerations

Both layers contain optimization techniques to improve performance:

1. **ConvLayer**:
   - Uses bitwise operations (`|0`) for integer calculations
   - Directly accesses Vol's internal array (`w` property) to avoid function call overhead
   - Contains optimized convolution code that achieves 2x speedup over previous implementations

2. **FullyConnLayer**:
   - Directly accesses Vol's internal array (`w` property) for efficiency
   - Pre-computes the total number of inputs to avoid repeated calculations

Sources: [src/convnet_layers_dotproducts.js:44-71](), [src/convnet_layers_dotproducts.js:202-208]()

## Integration with ConvNetJS

These layers form the computational core of most neural networks in ConvNetJS. They are typically:

1. Created and configured when defining a neural network architecture
2. Connected to input layers, activation layers, and loss layers
3. Optimized during training using gradients computed in the backward pass

For usage in the context of a complete neural network, see [Net: Neural Network Implementation](#2.2).

---

