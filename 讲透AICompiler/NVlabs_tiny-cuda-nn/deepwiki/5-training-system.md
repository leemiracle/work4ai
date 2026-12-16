<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/tiny-cuda-nn · page 5 Training System · fetched 2026-11-17 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/tiny-cuda-nn/gpu_matrix.h](include/tiny-cuda-nn/gpu_matrix.h)
- [include/tiny-cuda-nn/gpu_memory_json.h](include/tiny-cuda-nn/gpu_memory_json.h)
- [include/tiny-cuda-nn/trainer.h](include/tiny-cuda-nn/trainer.h)

</details>



The Training System in Tiny-CUDA-NN provides a flexible, high-performance infrastructure for training neural networks on GPUs. This system orchestrates the coordination between models, optimizers, loss functions, and parameter management for efficient neural network training.

This page covers the core training components and workflow. For information about specific optimizers, see [Optimizers](#5.2), and for loss functions, see [Loss Functions](#5.3).

## Overview

The Training System is built around the `Trainer` class, which manages the training cycle for differentiable models. It handles parameter initialization, forward/backward passes, optimization steps, and parameter management, all optimized for GPU execution.

```mermaid
graph TD
    subgraph "Training System"
        Trainer["Trainer&lt;T, PARAMS_T, COMPUTE_T&gt;"]
        ForwardContext["ForwardContext"]
        
        Trainer -->|"uses"| ForwardContext
        Trainer -->|"manages"| Parameters["Parameter Buffers<br>- Full precision<br>- Working precision<br>- Inference"]
    end

    subgraph "External Components"
        Model["DifferentiableObject"]
        Optimizer["Optimizer"]
        Loss["Loss Function"]
    end

    Trainer -->|"trains"| Model
    Trainer -->|"uses"| Optimizer
    Trainer -->|"uses"| Loss

    Input["Input Data<br>(GPUMatrix)"] -->|"fed to"| Trainer
    Target["Target Data<br>(GPUMatrix)"] -->|"compared with"| Trainer
    Trainer -->|"produces"| TrainedModel["Trained Model"]
```

Sources: [include/tiny-cuda-nn/trainer.h:46-363]()

## Trainer Class

The core of the Training System is the `Trainer` class, which is templated to support different precision formats:

```mermaid
classDiagram
    class Trainer~T, PARAMS_T, COMPUTE_T~ {
        -model: DifferentiableObject
        -optimizer: Optimizer
        -loss: Loss
        -params_full_precision: float*
        -params: PARAMS_T*
        -params_inference: PARAMS_T*
        -param_gradients: PARAMS_T*
        +Trainer(model, optimizer, loss, seed, perturbation_sigma)
        +forward()
        +backward()
        +optimizer_step()
        +training_step()
        +initialize_params()
        +serialize()
        +deserialize()
    }

    class ForwardContext {
        +perturbed_output: GPUMatrix
        +output: GPUMatrix
        +dL_doutput: GPUMatrix
        +L: GPUMatrix
        +model_ctx: Context
    }

    Trainer o-- ForwardContext
```

Sources: [include/tiny-cuda-nn/trainer.h:48-361]()

### Template Parameters

- `T`: Data type used for input/output (typically `float`)
- `PARAMS_T`: Data type used for parameters (typically `float` or `__half`)
- `COMPUTE_T`: Data type used for internal computation (defaults to `T`)

These template parameters allow the Trainer to support mixed-precision training, where different precision formats can be used for different aspects of the training process to balance performance and numerical stability.

Sources: [include/tiny-cuda-nn/trainer.h:47]()

## Training Workflow

The training workflow in Tiny-CUDA-NN follows these steps:

```mermaid
sequenceDiagram
    participant App as Application
    participant Trainer as Trainer
    participant Model as DifferentiableObject
    participant Optimizer as Optimizer
    participant Loss as Loss Function

    App->>Trainer: Create with model, optimizer, loss
    Trainer->>Model: initialize_params()
    Trainer->>Optimizer: allocate()
    
    loop For each training iteration
        App->>Trainer: training_step(input, target)
        activate Trainer
        
        Trainer->>Model: forward(input)
        Model-->>Trainer: output, model_ctx
        
        Trainer->>Loss: evaluate(output, target)
        Loss-->>Trainer: loss values, gradients
        
        Trainer->>Model: backward(model_ctx, gradients)
        Model-->>Trainer: parameter gradients
        
        Trainer->>Optimizer: step(params, gradients)
        Optimizer-->>Trainer: updated parameters
        
        Trainer-->>App: ForwardContext (containing loss, etc.)
        deactivate Trainer
    end
```

Sources: [include/tiny-cuda-nn/trainer.h:162-203]()

### Key Operations

1. **Forward Pass**: Processes input data through the model to produce predictions
2. **Loss Calculation**: Compares predictions with targets to compute loss
3. **Backward Pass**: Computes gradients of the loss with respect to model parameters
4. **Optimizer Step**: Updates model parameters based on gradients

The entire process can be executed with a single call to `training_step()`, which also supports optional CUDA graph capture for maximum performance.

Sources: [include/tiny-cuda-nn/trainer.h:97-145](), [include/tiny-cuda-nn/trainer.h:147-153](), [include/tiny-cuda-nn/trainer.h:155-161](), [include/tiny-cuda-nn/trainer.h:162-203]()

## Parameter Management

The Trainer manages several sets of parameters:

| Parameter Array | Type | Purpose |
|-----------------|------|---------|
| `m_params_full_precision` | `float*` | High-precision parameters for stable accumulation |
| `m_params` | `PARAMS_T*` | Working parameters used during forward/backward |
| `m_params_inference` | `PARAMS_T*` | Parameters used for inference (may point to custom optimizer weights) |
| `m_param_gradients` | `PARAMS_T*` | Gradients of the loss with respect to parameters |

These parameter arrays are managed in GPU memory for efficient access during training operations.

Sources: [include/tiny-cuda-nn/trainer.h:326-335](), [include/tiny-cuda-nn/trainer.h:350-354]()

## ForwardContext

The `ForwardContext` struct stores intermediate results from a forward pass, which are needed for the backward pass:

```
ForwardContext
├── perturbed_output: Output with optional noise (for regularization)
├── output: Raw model output
├── dL_doutput: Gradient of loss with respect to output
├── L: Loss values
└── model_ctx: Model-specific context for backward pass
```

This context is returned from forward pass operations and can be used to compute the final loss.

Sources: [include/tiny-cuda-nn/trainer.h:89-95]()

## CUDA Integration

The Training System is optimized for GPU execution with several performance features:

1. **CUDA Streams**: All operations accept an optional CUDA stream parameter for concurrent execution
2. **CUDA Graphs**: Training operations can be captured in CUDA graphs for reduced CPU overhead
3. **GPU Memory Management**: Efficient handling of GPU memory for parameters and intermediate results

Sources: [include/tiny-cuda-nn/trainer.h:179-183]()

## Serialization and Deserialization

The Trainer provides methods to save and load model parameters and optimizer state:

- `serialize()`: Converts model parameters (and optionally optimizer state) to JSON
- `deserialize()`: Loads model parameters (and optionally optimizer state) from JSON

This allows trained models to be saved and later restored for inference or continued training.

```mermaid
graph TD
    subgraph "Serialization"
        Trainer["Trainer"] -->|"serialize()"| JSON["JSON Data"]
        JSON -->|"deserialize()"| RestoredTrainer["Restored Trainer"]
    end

    subgraph "JSON Contents"
        Params["Parameter Data"]
        OptimizerState["Optimizer State<br>(optional)"]
        Metadata["Metadata<br>(parameter count, type)"]
    end
    
    JSON --- Params
    JSON --- OptimizerState
    JSON --- Metadata
```

Sources: [include/tiny-cuda-nn/trainer.h:275-315](), [include/tiny-cuda-nn/gpu_memory_json.h:36-46]()

## Usage Examples

A typical usage of the Training System involves:

1. Creating a model, optimizer, and loss function
2. Creating a Trainer with these components
3. Repeatedly calling `training_step()` with input/target data
4. Optionally saving the trained model with `serialize()`

The training loop can be as simple as:

```cpp
// Create a trainer with model, optimizer, and loss
auto trainer = std::make_shared<tcnn::Trainer<float, tcnn::network_precision_t>>(
    model, optimizer, loss_function);

// Training loop
for (uint32_t i = 0; i < n_training_steps; ++i) {
    auto ctx = trainer->training_step(input_batch, target_batch);
    float loss_value = trainer->loss(*ctx);
    
    // Optional: track progress
    if (i % 100 == 0) {
        std::cout << "Step " << i << ", loss: " << loss_value << std::endl;
    }
}

// Save the trained model
nlohmann::json serialized_model = trainer->serialize();
```

Sources: [include/tiny-cuda-nn/trainer.h:162-203](), [include/tiny-cuda-nn/trainer.h:205-211](), [include/tiny-cuda-nn/trainer.h:275-288]()

## Integration with Other Systems

The Training System interacts with several other components of Tiny-CUDA-NN:

```mermaid
graph TD
    subgraph "Training System"
        Trainer["Trainer"]
    end

    subgraph "Neural Networks"
        Network["Network"]
        FFMLP["FullyFusedMLP"]
        CMLP["CutlassMLP"]
    end

    subgraph "Encodings"
        InputEnc["Input Encodings"]
    end

    subgraph "Training Components"
        Optimizer["Optimizers"]
        Loss["Loss Functions"]
    end

    subgraph "Memory Management"
        GPUMatrix["GPUMatrix"]
        GPUMem["GPU Memory"]
    end

    Trainer -->|"trains"| Network
    Network --- FFMLP
    Network --- CMLP
    Network -->|"can include"| InputEnc
    Trainer -->|"uses"| Optimizer
    Trainer -->|"uses"| Loss
    Trainer -->|"uses"| GPUMatrix
    GPUMatrix -->|"manages"| GPUMem
```

Sources: [include/tiny-cuda-nn/trainer.h:32-41]()

## Summary

The Training System in Tiny-CUDA-NN provides a powerful yet flexible framework for neural network training on GPUs. Through the `Trainer` class, it coordinates the interactions between models, optimizers, and loss functions while efficiently managing GPU resources. The template-based design allows for mixed-precision training, balancing computational performance with numerical stability.

---

