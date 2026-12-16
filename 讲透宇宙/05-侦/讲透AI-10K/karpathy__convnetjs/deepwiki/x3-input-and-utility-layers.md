<!-- source: DeepWiki mcp.deepwiki.com · repo karpathy/convnetjs · extra page Input and Utility Layers · fetched 2026-11-19 -->

# Input and Utility Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/convnet_layers_input.js](src/convnet_layers_input.js)
- [src/convnet_util.js](src/convnet_util.js)

</details>



This document covers the essential input mechanisms and utility functions used throughout the ConvNetJS library. While input layers serve as the entry point for data into neural networks, utility functions provide critical support operations for all layer types. For information about other layer types like convolutional and fully connected layers, see [Convolutional and Fully Connected Layers](#2.3.2).

## 1. Input Layers

The `InputLayer` is the first layer in any neural network built with ConvNetJS, serving as the entry point for data into the network.

```mermaid
classDiagram
    class "InputLayer" {
        +out_depth: Number
        +out_sx: Number
        +out_sy: Number
        +layer_type: String
        +forward(V, is_training)
        +backward()
        +getParamsAndGrads()
        +toJSON()
        +fromJSON(json)
    }
    
    note for "InputLayer" "The input layer is simply a pass-through\nlayer that defines the dimensions\nof the input data. It performs no\ntransformations on the input volume."
```

Sources: [src/convnet_layers_input.js:7-44]()

### 1.1 Configuration Options

The `InputLayer` accepts the following configuration parameters through its constructor:

| Parameter | Aliases | Type | Default | Description |
|-----------|---------|------|---------|-------------|
| `out_depth` | `depth` | Number | 0 | Required. The depth (number of channels) of the input volume |
| `out_sx` | `sx`, `width` | Number | 1 | Optional. The width of the input volume |
| `out_sy` | `sy`, `height` | Number | 1 | Optional. The height of the input volume |

Sources: [src/convnet_layers_input.js:8-15]()

### 1.2 Input Layer Methods

The `InputLayer` implements several methods that align with the common layer interface in ConvNetJS:

1. **forward(V, is_training)** - Passes the input volume directly to the output
   ```javascript
   // Simply passes the input through without modification
   this.in_act = V;
   this.out_act = V;
   return this.out_act;
   ```

2. **backward()** - Empty implementation as input layers don't have parameters to update

3. **getParamsAndGrads()** - Returns an empty array since input layers have no trainable parameters

4. **toJSON() / fromJSON(json)** - Serialization methods for saving and loading the layer configuration

Sources: [src/convnet_layers_input.js:21-43]()

### 1.3 Data Flow Through Input Layer

```mermaid
flowchart LR
    subgraph "InputLayer"
        direction LR
        V["Input Volume (Vol)"] --> |"identity function"| Out["Output Volume (same Vol)"]
    end
    
    In["External Data"] --> V
    Out --> NextLayer["Next Layer in Network"]
    
    style In fill:white
    style NextLayer fill:white
```

Sources: [src/convnet_layers_input.js:21-25]()

## 2. Utility Functions

ConvNetJS includes a comprehensive set of utility functions that support the operation of all layer types. These utilities handle various common operations needed by neural networks.

```mermaid
flowchart TD
    subgraph "convnet_util.js"
        direction TB
        Random["Random Number\nUtilities"] 
        Array["Array\nUtilities"]
        Param["Parameter\nHandling"]
        Error["Error\nHandling"]
    end
    
    Random --> |"used by"| Layers["Neural Network Layers"]
    Array --> |"used by"| Layers
    Param --> |"used by"| Layers
    Error --> |"used by"| Layers
    
    style Layers fill:white
```

Sources: [src/convnet_util.js:4-135]()

### 2.1 Random Number Utilities

The library provides several functions for generating random numbers, which are essential for weight initialization and stochastic operations:

| Function | Signature | Description |
|----------|-----------|-------------|
| `gaussRandom()` | `gaussRandom()` | Generates a random sample from a Gaussian distribution with mean 0 and variance 1 using the Box-Muller transform |
| `randf()` | `randf(a, b)` | Returns a random float in the range [a, b] |
| `randi()` | `randi(a, b)` | Returns a random integer in the range [a, b] |
| `randn()` | `randn(mu, std)` | Returns a random number from a Gaussian distribution with mean `mu` and standard deviation `std` |

Sources: [src/convnet_util.js:4-23]()

### 2.2 Array Utilities

Array utilities provide essential functionality for handling numerical data:

| Function | Signature | Description |
|----------|-----------|-------------|
| `zeros()` | `zeros(n)` | Creates an array of zeros with length n (uses Float64Array if supported) |
| `arrContains()` | `arrContains(arr, elt)` | Checks if array `arr` contains element `elt` |
| `arrUnique()` | `arrUnique(arr)` | Returns a new array with duplicate elements removed |
| `maxmin()` | `maxmin(w)` | Returns an object with the maximum and minimum values and their indices in array `w` |
| `randperm()` | `randperm(n)` | Creates a random permutation of numbers from 0 to n-1 |
| `weightedSample()` | `weightedSample(lst, probs)` | Samples from list `lst` according to probabilities in `probs` |

Sources: [src/convnet_util.js:25-95]()

### 2.3 Parameter Handling

The `getopt` function provides a convenient way to handle default parameter values:

```javascript
// Usage example
var depth = getopt(opt, ['out_depth', 'depth'], 0);
```

This function checks if the specified field exists in the options object and returns its value if present, otherwise returns the default value. It can also check multiple field names for the same parameter, useful for handling alternative parameter names.

Sources: [src/convnet_util.js:98-113]()

### 2.4 Error Handling

The library includes an `assert` function for validation and error checking:

```javascript
// Usage example
assert(depth > 0, "Input depth must be a positive number");
```

This function throws an error with the specified message if the condition evaluates to false.

Sources: [src/convnet_util.js:115-123]()

## 3. Integration with Neural Network Architecture

```mermaid
flowchart LR
    subgraph "Neural Network Data Flow"
        direction LR
        Input["Input Data"] --> InputLayer["InputLayer"]
        InputLayer --> |"forward pass"| NextLayer["Subsequent Layers"]
        NextLayer --> |"backward pass"| InputLayer
        
        Utils["Utility Functions"] -.-> |"support"| InputLayer
        Utils -.-> |"support"| NextLayer
    end
```

Sources: [src/convnet_layers_input.js:21-26](), [src/convnet_util.js:4-135]()

### 3.1 Relationship to Vol Data Structure

The `InputLayer` works directly with the `Vol` data structure, which is the fundamental data container in ConvNetJS. The layer accepts a `Vol` instance as input during the forward pass and passes it through unchanged. For more information about the `Vol` class, see [Vol: The Data Structure](#2.1).

```mermaid
classDiagram
    class "Vol" {
        +w: Array
        +dw: Array
        +sx: Number
        +sy: Number
        +depth: Number
    }
    
    class "InputLayer" {
        +out_depth: Number
        +out_sx: Number
        +out_sy: Number
        +layer_type: String
        +in_act: Vol
        +out_act: Vol
    }
    
    "Vol" <-- "InputLayer" : uses as input/output
```

Sources: [src/convnet_layers_input.js:21-24]()

### 3.2 Input Layer in Network Construction

When constructing a neural network with ConvNetJS, the `InputLayer` is typically the first layer specified. Its dimensions determine what input data the network can accept. For example, for image data, you would specify the width, height, and number of channels (typically 3 for RGB images or 1 for grayscale).

Here's how you would typically configure an `InputLayer`:

```javascript
// For a 32x32 RGB image
var layer = new InputLayer({
    out_sx: 32,   // width
    out_sy: 32,   // height
    out_depth: 3  // RGB channels
});
```

Sources: [src/convnet_layers_input.js:7-18]()

## Summary

The `InputLayer` and utility functions form the foundation of neural networks in ConvNetJS:

- The `InputLayer` defines the input dimensions and serves as the entry point for data
- Utility functions provide essential operations for random number generation, array manipulation, parameter handling, and error checking
- Together, they support the construction and operation of complex neural network architectures

These components are designed to be simple but effective, providing the necessary building blocks for more complex layer types and network configurations that we'll explore in subsequent sections of the documentation.

---

