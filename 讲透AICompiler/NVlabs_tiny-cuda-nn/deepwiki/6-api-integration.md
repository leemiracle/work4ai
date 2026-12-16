<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 6 API & Integration · fetched 2026-11-17 -->

# API & Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DOCUMENTATION.md](DOCUMENTATION.md)
- [README.md](README.md)
- [bindings/torch/tinycudann/bindings.cpp](bindings/torch/tinycudann/bindings.cpp)
- [include/tiny-cuda-nn/config.h](include/tiny-cuda-nn/config.h)
- [include/tiny-cuda-nn/cpp_api.h](include/tiny-cuda-nn/cpp_api.h)
- [src/cpp_api.cu](src/cpp_api.cu)

</details>



This document details the integration points and API interfaces for Tiny-CUDA-NN, explaining how to use the library in your applications. It covers the C++ API, PyTorch integration, and JSON configuration system. For information about the specific components like networks, encodings, and optimizers that you can use through these APIs, see [Core Systems](#2) and [Neural Networks](#3).

## Overview

Tiny-CUDA-NN offers three primary methods of integration:

1. **C++ API** - Direct integration with C++ applications through a clean interface
2. **PyTorch Bindings** - Integration with Python via PyTorch for machine learning workflows
3. **JSON Configuration** - A declarative approach to create networks and training systems

```mermaid
graph TD
    subgraph "Integration Options"
        CPPAPI["C++ API"]
        PyTorch["PyTorch Bindings"]
        JSON["JSON Configuration"]
    end
    
    subgraph "Core Library"
        Network["Neural Networks"]
        Encoding["Input Encodings"]
        Training["Training System"]
    end
    
    CPPAPI --> Network
    CPPAPI --> Encoding
    CPPAPI --> Training
    
    PyTorch --> CPPAPI
    JSON --> CPPAPI
    
    subgraph "Applications"
        CppApp["C++ Applications"]
        PythonApp["Python Applications"]
        Sample["Sample Applications"]
    end
    
    CPPAPI --> CppApp
    PyTorch --> PythonApp
    JSON --> Sample
```

Sources: [README.md:12-66](). [include/tiny-cuda-nn/config.h:1-64]()

## C++ API

The C++ API provides a direct interface to Tiny-CUDA-NN's functionality through a simple object-oriented design.

### Module Interface

The core of the C++ API is the `Module` class, which provides a unified interface for all differentiable components (networks and encodings):

```mermaid
classDiagram
    class Module {
        <<interface>>
        +inference(stream, n_elements, input, output, params)
        +forward(stream, n_elements, input, output, params, prepare_input_gradients)
        +backward(stream, ctx, n_elements, dL_dinput, dL_doutput, dL_dparams, input, output, params)
        +n_input_dims()
        +n_output_dims()
        +n_params()
        +param_precision()
        +output_precision()
        +initialize_params(seed, params_full_precision, scale)
        +hyperparams()
        +name()
    }
    
    class DifferentiableObject {
        -model
        +inference()
        +forward()
        +backward()
    }
    
    Module <|-- DifferentiableObject
    
    class Context {
        +ctx
    }
```

Sources: [include/tiny-cuda-nn/cpp_api.h:86-111](). [src/cpp_api.cu:65-144]()

### Creating Components

The API provides factory functions to create networks and encodings:

```mermaid
graph LR
    subgraph "Factory Functions"
        CreateNetwork["create_network(...)"]
        CreateNetworkWithEncoding["create_network_with_input_encoding(...)"]
        CreateEncoding["create_encoding(...)"]
    end
    
    subgraph "Returned Modules"
        Network["Network Module"]
        NetworkWithEncoding["NetworkWithInputEncoding Module"]
        Encoding["Encoding Module"]
    end
    
    CreateNetwork --> Network
    CreateNetworkWithEncoding --> NetworkWithEncoding
    CreateEncoding --> Encoding
```

Sources: [include/tiny-cuda-nn/cpp_api.h:113-115](). [src/cpp_api.cu:147-165]()

### Usage Example

The API is designed to be simple to use:

1. Create a model using factory functions
2. Initialize parameters 
3. Perform inference or training using the Module interface

```
// Example workflow (not actual code)
1. Create a model with `create_network_with_input_encoding()`
2. Initialize parameters
3. For inference: call `model->inference()`
4. For training:
   a. Forward pass with `model->forward()`
   b. Compute loss
   c. Backward pass with `model->backward()`
   d. Update parameters
```

Sources: [README.md:15-66]()

## PyTorch Integration

The PyTorch extension provides a bridge between Tiny-CUDA-NN's high-performance CUDA implementations and Python's user-friendly ecosystem.

### Architecture

The PyTorch integration wraps the C++ API through pybind11, exposing it as a PyTorch extension:

```mermaid
graph TD
    subgraph "PyTorch Python Layer"
        PythonModules["Python Module Classes"]
        TorchInterface["PyTorch Interface"]
        Autograd["PyTorch Autograd Function"]
    end
    
    subgraph "C++ Binding Layer"
        PyBindModule["Module Class (CPP)"]
        BindingFunctions["Factory Functions"]
        TensorConversion["Tensor Conversion Logic"]
    end
    
    subgraph "Tiny-CUDA-NN Core"
        CPP_API["C++ API"]
        CoreLibrary["Core Library Functions"]
    end
    
    PythonModules --> TorchInterface
    TorchInterface --> Autograd
    Autograd --> PyBindModule
    PyBindModule --> BindingFunctions
    BindingFunctions --> CPP_API
    PyBindModule --> TensorConversion
    CPP_API --> CoreLibrary
```

Sources: [bindings/torch/tinycudann/bindings.cpp:75-266](). [README.md:125-144]()

### Using the PyTorch Extension

The PyTorch extension exposes three main module types:

1. **NetworkWithInputEncoding** - Combined network and encoding
2. **Network** - Just the neural network component
3. **Encoding** - Just the encoding component

Example usage pattern:

```
# Option 1: Efficient combined encoding and network
model = tcnn.NetworkWithInputEncoding(
    n_input_dims, n_output_dims,
    encoding_config, network_config
)

# Option 2: Separate components
encoding = tcnn.Encoding(n_input_dims, encoding_config)
network = tcnn.Network(encoding.n_output_dims, n_output_dims, network_config)
model = torch.nn.Sequential(encoding, network)
```

Sources: [README.md:146-166]()

### Implementation Details

The bindings handle tensor conversion between PyTorch and Tiny-CUDA-NN formats, manage CUDA streams and contexts, and implement PyTorch's autograd interface for backpropagation:

```mermaid
graph TB
    subgraph "PyTorch Forward Pass"
        Input["PyTorch Input Tensor"]
        Params["PyTorch Parameters"]
        CTX["PyTorch Context"]
        Output["PyTorch Output Tensor"]
    end
    
    subgraph "Binding Layer"
        fwd["Module::fwd()"]
        CheckInput["Check Input Validity"]
        Convert["Convert Tensors"]
        CPPForward["Call C++ forward"]
    end
    
    subgraph "PyTorch Backward Pass"
        dL_doutput["Output Gradient"]
        dL_dinput["Input Gradient"]
        dL_dparams["Parameter Gradient"]
    end
    
    subgraph "Binding Layer Backward"
        bwd["Module::bwd()"]
        CheckContext["Check Context Validity"]
        ConvertGrad["Convert Gradient Tensors"]
        CPPBackward["Call C++ backward"]
    end
    
    Input --> CheckInput
    Params --> CheckInput
    CheckInput --> Convert
    Convert --> CPPForward
    CPPForward --> CTX
    CPPForward --> Output
    
    dL_doutput --> CheckContext
    CTX --> CheckContext
    CheckContext --> ConvertGrad
    ConvertGrad --> CPPBackward
    CPPBackward --> dL_dinput
    CPPBackward --> dL_dparams
```

Sources: [bindings/torch/tinycudann/bindings.cpp:112-242]()

## JSON Configuration

Tiny-CUDA-NN includes a JSON-based configuration system that allows creating complex network architectures and training pipelines declaratively.

### Configuration Structure

The JSON configuration follows a component-based structure:

```mermaid
graph TD
    subgraph "JSON Configuration"
        Root["Root Configuration"]
        Loss["Loss Configuration"]
        Optimizer["Optimizer Configuration"]
        Encoding["Encoding Configuration"]
        Network["Network Configuration"]
    end
    
    Root --> Loss
    Root --> Optimizer
    Root --> Encoding
    Root --> Network
    
    subgraph "Created Components"
        LossObj["Loss Object"]
        OptimizerObj["Optimizer Object"]
        EncodingObj["Encoding Object"]
        NetworkObj["Network Object"]
        TrainerObj["Trainer Object"]
    end
    
    Loss --> LossObj
    Optimizer --> OptimizerObj
    Encoding --> EncodingObj
    Network --> NetworkObj
    
    EncodingObj --> CombinedNetwork["NetworkWithInputEncoding"]
    NetworkObj --> CombinedNetwork
    
    CombinedNetwork --> TrainerObj
    OptimizerObj --> TrainerObj
    LossObj --> TrainerObj
```

Sources: [include/tiny-cuda-nn/config.h:53-63](). [README.md:18-42]()

### Example Configuration

A typical configuration for a neural network with input encoding looks like:

```json
{
  "loss": {
    "otype": "L2"
  },
  "optimizer": {
    "otype": "Adam",
    "learning_rate": 1e-3
  },
  "encoding": {
    "otype": "HashGrid",
    "n_levels": 16,
    "n_features_per_level": 2,
    "log2_hashmap_size": 19,
    "base_resolution": 16,
    "per_level_scale": 2.0
  },
  "network": {
    "otype": "FullyFusedMLP",
    "activation": "ReLU",
    "output_activation": "None",
    "n_neurons": 64,
    "n_hidden_layers": 2
  }
}
```

Sources: [README.md:19-42](). [DOCUMENTATION.md:1-100]()

### From Configuration to Runtime

The configuration is processed through the `create_from_config` function, which instantiates all necessary components:

```mermaid
graph LR
    subgraph "Configuration Process"
        JSON["JSON Config"]
        Parse["Parse Configuration"]
        CreateLoss["Create Loss"]
        CreateOptimizer["Create Optimizer"]
        CreateNetwork["Create Network with Encoding"]
        CreateTrainer["Create Trainer"]
        ReturnModel["Return Trainable Model"]
    end
    
    JSON --> Parse
    Parse --> CreateLoss
    Parse --> CreateOptimizer
    Parse --> CreateNetwork
    CreateLoss --> CreateTrainer
    CreateOptimizer --> CreateTrainer
    CreateNetwork --> CreateTrainer
    CreateTrainer --> ReturnModel
```

Sources: [include/tiny-cuda-nn/config.h:53-63]()

## Integration Workflows

The following diagram illustrates the typical workflows when integrating Tiny-CUDA-NN into applications:

```mermaid
graph TD
    subgraph "C++ Integration"
        CppConfig["JSON Config"]
        CreateModel["create_from_config()"]
        CppTraining["Training Loop"]
        CppInference["Inference"]
    end
    
    subgraph "PyTorch Integration"
        PyConfig["Python Dict/JSON"]
        PyModel["tcnn.NetworkWithInputEncoding"]
        PyTraining["PyTorch Training Loop"]
        PyInference["PyTorch Inference"]
    end
    
    subgraph "Sample Application"
        SampleConfig["Config File"]
        LoadConfig["Load Config"]
        SampleModel["Create Model"]
        SampleRun["Run Sample"]
    end
    
    CppConfig --> CreateModel
    CreateModel --> CppTraining
    CppTraining --> CppInference
    
    PyConfig --> PyModel
    PyModel --> PyTraining
    PyTraining --> PyInference
    
    SampleConfig --> LoadConfig
    LoadConfig --> SampleModel
    SampleModel --> SampleRun
```

Sources: [README.md:69-80](). [README.md:146-166]()

## Performance Considerations

When integrating Tiny-CUDA-NN, consider these performance factors:

1. **Batch Size** - Processing in multiples of `BATCH_SIZE_GRANULARITY` (typically 128) is most efficient
2. **PyTorch Overhead** - The PyTorch bindings introduce some overhead, especially with small batch sizes
3. **Precision** - Half-precision (FP16) operations are faster but may reduce accuracy
4. **GPU Memory** - The fully fused MLP requires significant shared memory

Sources: [README.md:48-66](). [README.md:130-133]()

## API Reference

### C++ API Key Functions

| Function | Description |
|----------|-------------|
| `create_network(...)` | Creates a neural network without encoding |
| `create_network_with_input_encoding(...)` | Creates a neural network with input encoding |
| `create_encoding(...)` | Creates an input encoding |
| `batch_size_granularity()` | Returns the recommended batch size multiple |
| `free_temporary_memory()` | Frees GPU memory arenas |

Sources: [include/tiny-cuda-nn/cpp_api.h:113-115](). [src/cpp_api.cu:41-45]()

### PyTorch API Key Classes

| Class | Description |
|-------|-------------|
| `NetworkWithInputEncoding` | Combined network and encoding (fastest) |
| `Network` | Neural network without encoding |
| `Encoding` | Input encoding only |

Sources: [README.md:146-166](). [bindings/torch/tinycudann/bindings.cpp:282-336]()

---

