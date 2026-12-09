<!-- source: DeepWiki mcp.deepwiki.com · repo tf-encrypted/tf-encrypted · page 5 Keras Integration · fetched 2026-11-28 -->

# Keras Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tf_encrypted/keras/engine/base_layer.py](tf_encrypted/keras/engine/base_layer.py)
- [tf_encrypted/keras/layers/__init__.py](tf_encrypted/keras/layers/__init__.py)
- [tf_encrypted/keras/layers/dense.py](tf_encrypted/keras/layers/dense.py)
- [tf_encrypted/keras/layers/normalization.py](tf_encrypted/keras/layers/normalization.py)
- [tf_encrypted/keras/layers/normalization_test.py](tf_encrypted/keras/layers/normalization_test.py)
- [tf_encrypted/keras/layers/pooling.py](tf_encrypted/keras/layers/pooling.py)
- [tf_encrypted/keras/layers/pooling_test.py](tf_encrypted/keras/layers/pooling_test.py)
- [tf_encrypted/keras/models/sequential.py](tf_encrypted/keras/models/sequential.py)
- [tf_encrypted/keras/models/sequential_test.py](tf_encrypted/keras/models/sequential_test.py)

</details>



This document covers tf-encrypted's Keras-compatible API for building and training neural networks under secure multi-party computation. The Keras integration provides familiar layer abstractions, model construction patterns, and training workflows that operate on encrypted data while maintaining compatibility with standard TensorFlow Keras models.

For information about the underlying MPC protocols that power these operations, see [MPC Protocols](#3.1). For details about model conversion from TensorFlow/ONNX formats, see [Model Conversion](#4).

## Architecture Overview

The tf-encrypted Keras integration mirrors the structure of TensorFlow Keras but operates on encrypted tensors through MPC protocols. The system consists of three main components: a base layer framework, specific layer implementations, and model orchestration.

### System Architecture

```mermaid
graph TB
    subgraph "TF Encrypted Keras API"
        BaseLayer["Layer (Abstract Base)"]
        Sequential["Sequential Model"]
        
        subgraph "Layer Types"
            Dense["Dense Layer"]
            Conv2D["Conv2D Layer"]
            Pooling["Pooling Layers"]
            BatchNorm["BatchNormalization"]
            Activation["Activation Layers"]
        end
        
        subgraph "Model Operations"
            ModelFromConfig["model_from_config()"]
            CloneModel["clone_model()"]
            SetWeights["set_weights()"]
            Compile["compile()"]
        end
        
        subgraph "Training Components"
            Optimizers["TFE Optimizers"]
            Losses["TFE Loss Functions"]
            Backward["backward() methods"]
        end
    end
    
    subgraph "External Integration"
        TFKeras["tf.keras Models"]
        TFEProtocols["MPC Protocols"]
        TFETensors["Encrypted Tensors"]
    end
    
    BaseLayer --> Dense
    BaseLayer --> Conv2D
    BaseLayer --> Pooling
    BaseLayer --> BatchNorm
    BaseLayer --> Activation
    
    Sequential --> BaseLayer
    Sequential --> ModelFromConfig
    Sequential --> CloneModel
    Sequential --> SetWeights
    Sequential --> Compile
    
    Compile --> Optimizers
    Compile --> Losses
    BaseLayer --> Backward
    
    ModelFromConfig --> TFKeras
    CloneModel --> TFKeras
    
    Dense --> TFETensors
    Conv2D --> TFETensors
    Pooling --> TFETensors
    
    TFETensors --> TFEProtocols
    
    style BaseLayer fill:#e1f5fe
    style Sequential fill:#fff3e0
    style TFETensors fill:#e8f5e8
```

Sources: [tf_encrypted/keras/engine/base_layer.py:1-156](), [tf_encrypted/keras/models/sequential.py:1-252](), [tf_encrypted/keras/layers/__init__.py:1-33]()

## Base Layer Framework

The foundation of the Keras integration is the abstract `Layer` class that defines the interface all layers must implement. This class handles weight management, layer building, and provides the calling mechanism that orchestrates forward and backward passes.

### Layer Lifecycle

```mermaid
graph TD
    Init["__init__()"]
    Call["__call__()"]
    Build["build()"]
    Forward["call()"]
    Backward["backward()"]
    
    Init --> Call
    Call --> BuildCheck{"built?"}
    BuildCheck -->|No| Build
    BuildCheck -->|Yes| Forward
    Build --> Forward
    Forward --> Backward
    
    subgraph "Weight Management"
        AddWeight["add_weight()"]
        SetWeights["set_weights()"]
        WeightsList["self.weights[]"]
    end
    
    Build --> AddWeight
    AddWeight --> WeightsList
    SetWeights --> WeightsList
    
    subgraph "MPC Integration"
        PrivateVars["TFEPrivateVariable"]
        PublicVars["TFEPublicVariable"]
        DefinePrivate["tfe.define_private_variable()"]
    end
    
    AddWeight --> DefinePrivate
    DefinePrivate --> PrivateVars
    SetWeights --> PrivateVars
    
    style Build fill:#e1f5fe
    style Forward fill:#fff3e0
    style Backward fill:#e8f5e8
```

The `Layer` base class provides several key methods:

- **`build(input_shape)`**: Creates layer weights based on input dimensions
- **`call(inputs)`**: Implements the forward pass computation  
- **`backward(d_y)`**: Implements gradient computation for training
- **`add_weight(variable, make_private=True)`**: Registers weights as private or public variables

Sources: [tf_encrypted/keras/engine/base_layer.py:17-156]()

## Layer Implementations

tf-encrypted provides implementations for common neural network layer types, each adapted to work with encrypted tensors and MPC operations.

### Available Layer Types

| Layer Type | Class Name | Purpose |
|------------|------------|---------|
| Dense | `Dense` | Fully connected layer with matrix multiplication |
| Convolutional | `Conv2D`, `DepthwiseConv2D` | 2D convolution operations |
| Pooling | `MaxPooling2D`, `AveragePooling2D` | Spatial downsampling |
| Global Pooling | `GlobalMaxPooling2D`, `GlobalAveragePooling2D` | Global spatial reduction |
| Normalization | `BatchNormalization` | Batch normalization with moving statistics |
| Activation | `ReLU`, `Activation` | Non-linear activation functions |
| Utility | `Flatten`, `Reshape` | Tensor shape manipulation |

### Dense Layer Architecture

```mermaid
graph LR
    Input["inputs"]
    Kernel["self.kernel"]
    Bias["self.bias"]
    Matmul["tfe.matmul()"]
    Add["+ bias"]
    Activation["activation()"]
    Output["outputs"]
    
    Input --> Matmul
    Kernel --> Matmul
    Matmul --> Add
    Bias --> Add
    Add --> Activation
    Activation --> Output
    
    subgraph "Weight Initialization"
        KernelInit["kernel_initializer"]
        BiasInit["bias_initializer"]
        AddWeightKernel["add_weight(kernel)"]
        AddWeightBias["add_weight(bias)"]
    end
    
    KernelInit --> AddWeightKernel
    BiasInit --> AddWeightBias
    AddWeightKernel --> Kernel
    AddWeightBias --> Bias
    
    subgraph "Backward Pass"
        GradWeights["grad_weights"]
        GradInput["d_x"]
        BackwardCompute["Dense.backward()"]
    end
    
    Output --> BackwardCompute
    BackwardCompute --> GradWeights
    BackwardCompute --> GradInput
    
    style Matmul fill:#e1f5fe
    style Activation fill:#fff3e0
```

The `Dense` layer demonstrates the typical pattern for layer implementation:

- **Initialization**: Configure units, activation, and weight initializers
- **Build phase**: Create kernel and bias weights based on input shape  
- **Forward pass**: Perform `tfe.matmul(inputs, kernel) + bias` and apply activation
- **Backward pass**: Compute gradients for weights and inputs using chain rule

Sources: [tf_encrypted/keras/layers/dense.py:1-144]()

### Pooling Layer Implementation

The pooling layers show how tf-encrypted handles spatial operations with proper data format management and gradient computation.

```mermaid
graph TD
    PoolInput["inputs"]
    DataFormatCheck{"data_format == 'channels_first'?"}
    Transpose1["tfe.transpose([0,3,1,2])"]
    PoolOp["pool_function()"]
    Transpose2["tfe.transpose([0,2,3,1])"]
    PoolOutput["outputs"]
    
    PoolInput --> DataFormatCheck
    DataFormatCheck -->|No| Transpose1
    DataFormatCheck -->|Yes| PoolOp
    Transpose1 --> PoolOp
    PoolOp --> Transpose2
    Transpose2 --> PoolOutput
    
    subgraph "MaxPool Specific"
        MaxPoolWithArgmax["tfe.maxpool2d_with_argmax()"]
        Argmax["argmax indices"]
        MaxBackward["MaxPooling2D.backward()"]
    end
    
    subgraph "AvgPool Specific"  
        AvgPoolOp["tfe.avgpool2d()"]
        AvgBackward["AveragePooling2D.backward()"]
        Scalar["1 / pool_size"]
    end
    
    PoolOp --> MaxPoolWithArgmax
    PoolOp --> AvgPoolOp
    MaxPoolWithArgmax --> Argmax
    Argmax --> MaxBackward
    AvgPoolOp --> AvgBackward
    Scalar --> AvgBackward
    
    style PoolOp fill:#e1f5fe
    style MaxPoolWithArgmax fill:#fff3e0
    style AvgPoolOp fill:#e8f5e8
```

Sources: [tf_encrypted/keras/layers/pooling.py:1-450]()

## Sequential Model System

The `Sequential` model provides the primary interface for building and training neural networks by stacking layers in sequence.

### Model Construction Flow

```mermaid
graph TD
    CreateSeq["Sequential()"]
    AddLayer["add(layer)"]
    LayerCheck{"isinstance(layer, Layer)?"}
    InputCheck{"first layer?"}
    CreateInput["Input(batch_shape)"]
    BuildLayer["layer(input)"]
    AppendLayer["_layers.append(layer)"]
    
    CreateSeq --> AddLayer
    AddLayer --> LayerCheck
    LayerCheck -->|Yes| InputCheck
    LayerCheck -->|No| TypeError["TypeError"]
    InputCheck -->|Yes| CreateInput
    InputCheck -->|No| BuildLayer
    CreateInput --> BuildLayer
    BuildLayer --> AppendLayer
    
    subgraph "Model Operations"
        CallModel["model(inputs)"]
        CompileModel["compile(optimizer, loss)"]
        FitBatch["fit_batch(x, y)"]
        SetModelWeights["set_weights(weights)"]
    end
    
    AppendLayer --> CallModel
    AppendLayer --> CompileModel
    AppendLayer --> SetModelWeights
    CompileModel --> FitBatch
    
    subgraph "Model Conversion"
        ModelFromConfig["model_from_config()"]
        CloneModel["clone_model()"]
        InstantiateTFELayer["_instantiate_tfe_layer()"]
    end
    
    ModelFromConfig --> InstantiateTFELayer
    CloneModel --> ModelFromConfig
    
    style BuildLayer fill:#e1f5fe
    style CompileModel fill:#fff3e0
    style ModelFromConfig fill:#e8f5e8
```

### Training Integration

The Sequential model integrates with tf-encrypted optimizers and loss functions to enable secure training:

```mermaid
graph LR
    Model["Sequential Model"]
    Compile["compile()"]
    Optimizer["TFE Optimizer"]
    Loss["TFE Loss Function"]
    
    FitBatch["fit_batch(x, y)"]
    Forward["Forward Pass"]
    LossCompute["Loss Computation"]
    Backward["Backward Pass"]
    ApplyGradients["Apply Gradients"]
    
    Model --> Compile
    Compile --> Optimizer
    Compile --> Loss
    
    Model --> FitBatch
    FitBatch --> Forward
    Forward --> LossCompute
    LossCompute --> Backward
    Backward --> ApplyGradients
    
    Loss --> LossCompute
    Optimizer --> ApplyGradients
    
    subgraph "Layer-wise Backward"
        LayerBackward["layer.backward(d_y)"]
        GradWeights["grad_weights"]
        OptimizerApply["optimizer.apply_gradients()"]
    end
    
    Backward --> LayerBackward
    LayerBackward --> GradWeights
    GradWeights --> OptimizerApply
    ApplyGradients --> OptimizerApply
    
    style Forward fill:#e1f5fe
    style LossCompute fill:#fff3e0
    style Backward fill:#e8f5e8
```

Sources: [tf_encrypted/keras/models/sequential.py:13-252]()

## Model Conversion and Compatibility

tf-encrypted provides utilities to convert existing TensorFlow Keras models into tf-encrypted equivalents, enabling easy migration of existing models to secure computation.

### Conversion Process

```mermaid
graph TD
    TFModel["tf.keras.Model"]
    GetConfig["model.get_config()"]
    GetWeights["model.get_weights()"]
    
    ModelFromConfig["model_from_config()"]
    ParseLayers["Parse layer configs"]
    InstantiateLayers["_instantiate_tfe_layer()"]
    CreateTFEModel["TFE Sequential"]
    SetWeights["set_weights()"]
    
    TFModel --> GetConfig
    TFModel --> GetWeights
    GetConfig --> ModelFromConfig
    ModelFromConfig --> ParseLayers
    ParseLayers --> InstantiateLayers
    InstantiateLayers --> CreateTFEModel
    CreateTFEModel --> SetWeights
    GetWeights --> SetWeights
    
    subgraph "Layer Mapping"
        LayerType["keras_layer_config['class_name']"]
        TFELayerClass["tfe.keras.layers.{LayerType}"]
        LayerConfig["keras_layer_config['config']"]
        InstantiateLayer["TFELayerClass(**config)"]
    end
    
    InstantiateLayers --> LayerType
    LayerType --> TFELayerClass
    ParseLayers --> LayerConfig
    LayerConfig --> InstantiateLayer
    TFELayerClass --> InstantiateLayer
    
    subgraph "Clone Model"
        CloneModel["clone_model()"]
        DirectConversion["config + weights"]
    end
    
    TFModel --> CloneModel
    CloneModel --> DirectConversion
    DirectConversion --> CreateTFEModel
    
    style ModelFromConfig fill:#e1f5fe
    style InstantiateLayers fill:#fff3e0
    style CloneModel fill:#e8f5e8
```

The conversion system supports mapping standard Keras layer types to their tf-encrypted equivalents:

| Keras Layer | TFE Layer | Notes |
|-------------|-----------|-------|
| `tf.keras.layers.Dense` | `tfe.keras.layers.Dense` | Direct mapping |
| `tf.keras.layers.Conv2D` | `tfe.keras.layers.Conv2D` | Supports standard conv parameters |
| `tf.keras.layers.BatchNormalization` | `tfe.keras.layers.BatchNormalization` | Uses pre-computed statistics |
| `tf.keras.layers.ReLU` | `tfe.keras.layers.ReLU` | Secure approximation |

Sources: [tf_encrypted/keras/models/sequential.py:182-252]()

## Testing and Validation

The Keras integration includes comprehensive testing utilities to ensure correctness and compatibility with standard Keras operations.

### Testing Framework

```mermaid
graph TD
    TestSuite["Keras Test Suite"]
    
    subgraph "Test Types"
        AgreementTest["agreement_test()"]
        LayerTest["layer_test()"]
        ModelTest["Sequential Tests"]
    end
    
    subgraph "Validation Methods"
        TFComparison["TF Keras Comparison"]
        ShapeValidation["Output Shape Validation"]
        WeightValidation["Weight Setting Validation"]
        BackwardValidation["Gradient Computation Tests"]
    end
    
    TestSuite --> AgreementTest
    TestSuite --> LayerTest
    TestSuite --> ModelTest
    
    AgreementTest --> TFComparison
    LayerTest --> ShapeValidation
    ModelTest --> WeightValidation
    ModelTest --> BackwardValidation
    
    subgraph "Protocol Testing"
        PondTest["Pond Protocol Tests"]
        ABY3Test["ABY3 Protocol Tests"]
        TrainingTest["Training Validation"]
    end
    
    ModelTest --> PondTest
    ModelTest --> ABY3Test
    ModelTest --> TrainingTest
    
    style AgreementTest fill:#e1f5fe
    style TFComparison fill:#fff3e0
    style TrainingTest fill:#e8f5e8
```

Sources: [tf_encrypted/keras/models/sequential_test.py:1-211](), [tf_encrypted/keras/layers/pooling_test.py:1-124](), [tf_encrypted/keras/layers/normalization_test.py:1-71]()

---

