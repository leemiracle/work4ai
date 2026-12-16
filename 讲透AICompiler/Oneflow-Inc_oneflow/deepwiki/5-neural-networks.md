<!-- source: DeepWiki mcp.deepwiki.com · repo Oneflow-Inc/oneflow · page 5 Neural Networks · fetched 2026-11-17 -->

# Neural Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/graph.rst](docs/source/graph.rst)
- [docs/source/nn.functional.rst](docs/source/nn.functional.rst)
- [docs/source/nn.rst](docs/source/nn.rst)
- [oneflow/api/python/framework/nn_graph.cpp](oneflow/api/python/framework/nn_graph.cpp)
- [oneflow/core/autograd/gradient_funcs/activation.cpp](oneflow/core/autograd/gradient_funcs/activation.cpp)
- [oneflow/core/common/env_var/debug_mode.h](oneflow/core/common/env_var/debug_mode.h)
- [oneflow/core/framework/nn_graph.cpp](oneflow/core/framework/nn_graph.cpp)
- [oneflow/core/framework/nn_graph.h](oneflow/core/framework/nn_graph.h)
- [oneflow/core/framework/nn_graph_if.h](oneflow/core/framework/nn_graph_if.h)
- [oneflow/core/functional/impl/activation_functor.cpp](oneflow/core/functional/impl/activation_functor.cpp)
- [oneflow/core/graph/plan_task_graph.cpp](oneflow/core/graph/plan_task_graph.cpp)
- [oneflow/core/graph/plan_task_graph.h](oneflow/core/graph/plan_task_graph.h)
- [oneflow/core/graph/straighten_nodes.cpp](oneflow/core/graph/straighten_nodes.cpp)
- [oneflow/core/graph/straighten_nodes.h](oneflow/core/graph/straighten_nodes.h)
- [oneflow/core/graph/stream_id.cpp](oneflow/core/graph/stream_id.cpp)
- [oneflow/core/graph/task_id.cpp](oneflow/core/graph/task_id.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.cpp](oneflow/core/job/intra_job_mem_sharing_util.cpp)
- [oneflow/core/job/intra_job_mem_sharing_util.h](oneflow/core/job/intra_job_mem_sharing_util.h)
- [oneflow/core/job/plan_util.cpp](oneflow/core/job/plan_util.cpp)
- [oneflow/core/job/plan_util.h](oneflow/core/job/plan_util.h)
- [oneflow/core/lazy/actor/actor.cpp](oneflow/core/lazy/actor/actor.cpp)
- [oneflow/core/lazy/actor/actor.h](oneflow/core/lazy/actor/actor.h)
- [oneflow/core/lazy/actor/actor_message.h](oneflow/core/lazy/actor/actor_message.h)
- [oneflow/core/lazy/actor/actor_message_bus.cpp](oneflow/core/lazy/actor/actor_message_bus.cpp)
- [oneflow/core/lazy/actor/actor_message_bus.h](oneflow/core/lazy/actor/actor_message_bus.h)
- [oneflow/core/lazy/actor/light_actor.cpp](oneflow/core/lazy/actor/light_actor.cpp)
- [oneflow/core/lazy/actor/register_slot.cpp](oneflow/core/lazy/actor/register_slot.cpp)
- [oneflow/core/lazy/actor/register_slot.h](oneflow/core/lazy/actor/register_slot.h)
- [oneflow/core/lazy/actor/repeat_actor.cpp](oneflow/core/lazy/actor/repeat_actor.cpp)
- [oneflow/core/vm/lazy_job_instruction_policy.h](oneflow/core/vm/lazy_job_instruction_policy.h)
- [oneflow/user/kernels/activation_kernels.cpp](oneflow/user/kernels/activation_kernels.cpp)
- [python/oneflow/_dynamo/__init__.py](python/oneflow/_dynamo/__init__.py)
- [python/oneflow/amp/__init__.py](python/oneflow/amp/__init__.py)
- [python/oneflow/amp/grad_scaler.py](python/oneflow/amp/grad_scaler.py)
- [python/oneflow/boxing/nccl/__init__.py](python/oneflow/boxing/nccl/__init__.py)
- [python/oneflow/framework/args_tree.py](python/oneflow/framework/args_tree.py)
- [python/oneflow/framework/docstr/activation.py](python/oneflow/framework/docstr/activation.py)
- [python/oneflow/framework/docstr/distance.py](python/oneflow/framework/docstr/distance.py)
- [python/oneflow/framework/docstr/loss.py](python/oneflow/framework/docstr/loss.py)
- [python/oneflow/framework/graph_build_util.py](python/oneflow/framework/graph_build_util.py)
- [python/oneflow/nn/__init__.py](python/oneflow/nn/__init__.py)
- [python/oneflow/nn/functional/__init__.py](python/oneflow/nn/functional/__init__.py)
- [python/oneflow/nn/graph/cache.py](python/oneflow/nn/graph/cache.py)
- [python/oneflow/nn/graph/graph.py](python/oneflow/nn/graph/graph.py)
- [python/oneflow/nn/graph/graph_config.py](python/oneflow/nn/graph/graph_config.py)
- [python/oneflow/nn/graph/util.py](python/oneflow/nn/graph/util.py)
- [python/oneflow/nn/modules/activation.py](python/oneflow/nn/modules/activation.py)
- [python/oneflow/nn/modules/distance.py](python/oneflow/nn/modules/distance.py)
- [python/oneflow/nn/modules/instancenorm.py](python/oneflow/nn/modules/instancenorm.py)
- [python/oneflow/nn/modules/loss.py](python/oneflow/nn/modules/loss.py)
- [python/oneflow/nn/modules/norm.py](python/oneflow/nn/modules/norm.py)
- [python/oneflow/nn/modules/normalization.py](python/oneflow/nn/modules/normalization.py)
- [python/oneflow/test/exceptions/test_cosine_similarity.py](python/oneflow/test/exceptions/test_cosine_similarity.py)
- [python/oneflow/test/expensive/test_graph_multi_graph_v2.py](python/oneflow/test/expensive/test_graph_multi_graph_v2.py)
- [python/oneflow/test/graph/test_graph_io_check.py](python/oneflow/test/graph/test_graph_io_check.py)
- [python/oneflow/test/modules/test_activation.py](python/oneflow/test/modules/test_activation.py)
- [python/oneflow/test/modules/test_cosine_similarity.py](python/oneflow/test/modules/test_cosine_similarity.py)
- [python/oneflow/test/modules/test_ddp_multi_outputs.py](python/oneflow/test/modules/test_ddp_multi_outputs.py)
- [python/oneflow/test/modules/test_global_cast.py](python/oneflow/test/modules/test_global_cast.py)
- [python/oneflow/test/modules/test_loss.py](python/oneflow/test/modules/test_loss.py)
- [python/oneflow/test/modules/test_norm.py](python/oneflow/test/modules/test_norm.py)
- [python/oneflow/test/modules/test_pairwise_distance.py](python/oneflow/test/modules/test_pairwise_distance.py)
- [python/oneflow/utils/global_view/global_utils.py](python/oneflow/utils/global_view/global_utils.py)
- [python/oneflow/utils/global_view/to_global.py](python/oneflow/utils/global_view/to_global.py)
- [python/oneflow/utils/global_view/to_local.py](python/oneflow/utils/global_view/to_local.py)

</details>



The Neural Networks system in OneFlow provides a comprehensive framework for building, training, and deploying deep learning models. This page documents the core components and functionality of OneFlow's neural network capabilities, ranging from basic building blocks to advanced features for performance optimization.

For static graph execution details, see [Neural Network Modules](#5.1) and [Static Graph Execution](#5.2). For information about optimizers and training methods, refer to the optimizer-specific documentation.

## Neural Network Architecture

OneFlow's neural network architecture follows a modular design similar to PyTorch, with the following key components:

```mermaid
graph TD
    subgraph "OneFlow Neural Networks System"
        M["nn.Module"] --> Layers["Layers"]
        M --> Activations["Activation Functions"]
        M --> Norm["Normalization Layers"]
        M --> Container["Containers"]
        M --> Loss["Loss Functions"]
        
        F["nn.functional"]
        G["nn.Graph"]
        
        G --> StaticGraph["Static Graph Execution"]
        G --> GraphConfig["Graph Configuration"]
        G --> GraphCompilation["Graph Compilation"]
        
        Layers --> Conv["Convolution Layers"]
        Layers --> Linear["Linear Layers"]
        Layers --> Pooling["Pooling Layers"]
        
        Activations --> ReLU["ReLU/PReLU/etc."]
        Activations --> Sigmoid["Sigmoid"]
        Activations --> Tanh["Tanh"]
        Activations --> GELU["GELU"]
        
        Norm --> BN["BatchNorm"]
        Norm --> LN["LayerNorm"]
        Norm --> GN["GroupNorm"]
        
        Container --> Seq["Sequential"]
        Container --> ModList["ModuleList"] 
        Container --> ModDict["ModuleDict"]
    end
```

Sources:
- [python/oneflow/nn/__init__.py:16-187]()
- [python/oneflow/nn/modules/activation.py:22-1127]()
- [docs/source/nn.rst:1-396]()

## Core Components

### Module Base Class

The `nn.Module` class serves as the foundation for all neural network components in OneFlow. It provides essential functionality for parameter management, module composition, and forward computation.

```mermaid
graph TD
    subgraph "nn.Module Architecture"
        Module["nn.Module"] --> Parameters["Parameter Management"]
        Module --> Forward["Forward Computation"]
        Module --> State["State Management"]
        Module --> Device["Device Movement"]
        Module --> Mode["Training/Eval Modes"]
        
        Parameters --> Register["register_parameter()"]
        Parameters --> GetParams["parameters()"]
        
        State --> StateDict["state_dict()"]
        State --> LoadState["load_state_dict()"]
        
        Device --> To["to(device)"]
        Device --> CPU["cpu()"]
        Device --> CUDA["cuda()"]
        
        Mode --> Train["train()"]
        Mode --> Eval["eval()"]
    end
```

Sources:
- [docs/source/nn.rst:40-78]()
- [python/oneflow/nn/__init__.py:16-187]()

### Neural Network Modules

OneFlow provides a rich set of pre-built neural network modules:

#### Layer Modules

| Module Type | Variants | Description |
|-------------|----------|-------------|
| Linear | Linear | Fully connected layer |
| Convolution | Conv1d, Conv2d, Conv3d | Convolutional layers |
| Pooling | MaxPool1d/2d/3d, AvgPool1d/2d/3d | Pooling layers |
| Recurrent | RNN, LSTM, GRU | Recurrent neural networks |
| Normalization | BatchNorm1d/2d/3d, LayerNorm, GroupNorm | Normalization layers |
| Dropout | Dropout, Dropout1d/2d/3d | Regularization layers |

Sources:
- [python/oneflow/nn/__init__.py:69-77]()
- [python/oneflow/nn/__init__.py:101-154]()
- [python/oneflow/nn/__init__.py:104-154]()
- [docs/source/nn.rst:83-123]()

#### Activation Functions

OneFlow implements numerous activation functions as modules:

| Activation | Description |
|------------|-------------|
| ReLU, ReLU6 | Rectified Linear Unit |
| PReLU | Parametric ReLU |
| LeakyReLU | Leaky Rectified Linear Unit |
| Sigmoid | Sigmoid activation |
| Tanh | Hyperbolic tangent |
| GELU | Gaussian Error Linear Unit |
| SiLU | Sigmoid Linear Unit |
| Softmax | Softmax activation |
| Hardtanh | Hard tanh activation |
| ELU, CELU | Exponential Linear Unit variants |

Sources:
- [python/oneflow/nn/modules/activation.py:22-1127]()
- [python/oneflow/nn/__init__.py:18-46]()
- [docs/source/nn.rst:141-173]()

#### Container Modules

For organizing multiple modules:

```python
# Sequential container
model = flow.nn.Sequential(
    flow.nn.Conv2d(1, 20, 5),
    flow.nn.ReLU(),
    flow.nn.Conv2d(20, 64, 5),
    flow.nn.ReLU()
)

# ModuleList container
layers = flow.nn.ModuleList([flow.nn.Linear(10, 20), flow.nn.Linear(20, 30)])

# ModuleDict container
modules = flow.nn.ModuleDict({
    'conv': flow.nn.Conv2d(10, 20, 3),
    'pool': flow.nn.MaxPool2d(2)
})
```

Sources:
- [python/oneflow/nn/__init__.py:62-68]()
- [docs/source/nn.rst:24-39]()

### Functional API

The `nn.functional` module provides function-based alternatives to module operations:

```python
import oneflow as flow
import oneflow.nn.functional as F

# Module-based approach
relu_module = flow.nn.ReLU()
output1 = relu_module(input_tensor)

# Functional approach
output2 = F.relu(input_tensor)
```

The functional API is useful for operations without learnable parameters or when you need more flexible control over the operation.

Sources:
- [python/oneflow/nn/functional/__init__.py:1-95]()
- [docs/source/nn.functional.rst:1-98]()

## Static Graph Execution with nn.Graph

A key feature of OneFlow is its support for static graph execution through the `nn.Graph` class. Static graphs can provide significant performance benefits through compilation optimizations.

### Basic Usage

To define and use a static graph:

```python
import oneflow as flow

class MyGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.linear = flow.nn.Linear(3, 8)
        
    def build(self, x):
        return self.linear(x)

# Create and use the graph
graph = MyGraph()
input_tensor = flow.randn(4, 3)
output = graph(input_tensor)
```

When first called, the graph compiles the model into an optimized execution plan. Subsequent calls reuse this plan for faster execution.

Sources:
- [python/oneflow/nn/graph/graph.py:65-107]()
- [python/oneflow/nn/graph/graph.py:211-256]()

### Graph Compilation and Execution

```mermaid
graph TD
    subgraph "nn.Graph Lifecycle"
        Init["1. Initialize Graph"] --> FirstCall["2. First Call to Graph"]
        FirstCall --> Compile["3. Compile Graph"]
        Compile --> Execute["4. Execute Graph"]
        Execute --> SubsequentCalls["5. Subsequent Calls"]
        SubsequentCalls --> DirectExecution["6. Direct Execution"]
        
        subgraph "Compilation Process"
            Build["build() Traces Computation"] --> ForwardTracing["Forward Pass Tracing"]
            ForwardTracing --> BackwardTracing["Backward Pass Tracing"]
            BackwardTracing --> OptimizationPasses["Optimization Passes"]
            OptimizationPasses --> PlanGeneration["Execution Plan Generation"]
        end
        
        Compile --- Build
    end
```

The first time a graph is called:
1. It traces the computation defined in the `build()` method
2. Creates an internal representation (JobProto)
3. Applies optimizations such as operator fusion
4. Generates an execution plan (PlanProto)
5. Initializes the runtime for execution

Sources:
- [python/oneflow/nn/graph/graph.py:278-287]()
- [python/oneflow/nn/graph/graph.py:846-879]()
- [oneflow/core/framework/nn_graph.cpp:102-105]()

### Graph Configuration

The `GraphConfig` class allows customization of graph execution behavior:

```python
class TrainingGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.model = MyModel()
        
        # Configure graph behavior
        self.config.enable_amp(True)  # Enable mixed precision training
        self.config.allow_fuse_model_update_ops(True)  # Enable operator fusion
        self.config.set_gradient_accumulation_steps(4)  # Gradient accumulation
        
        # Add optimizer for training
        self.add_optimizer(flow.optim.SGD(self.model.parameters(), lr=0.01))
    
    def build(self, x, target):
        y = self.model(x)
        loss = flow.nn.functional.mse_loss(y, target)
        loss.backward()  # Automatic differentiation
        return loss
```

Sources:
- [python/oneflow/nn/graph/graph_config.py:26-50]()
- [python/oneflow/nn/graph/graph.py:288-381]()

## Training Neural Networks

OneFlow provides all necessary components for training neural networks, including loss functions, optimizers, and automatic differentiation.

### Loss Functions

Loss functions compute the difference between predictions and targets:

| Loss Function | Use Case |
|---------------|----------|
| CrossEntropyLoss | Classification problems |
| MSELoss | Regression problems |
| L1Loss | Regression with less sensitivity to outliers |
| BCELoss | Binary classification |
| SmoothL1Loss | Regression with robustness to outliers |
| KLDivLoss | Distribution matching |

Example usage:

```python
# Classification loss
loss_fn = flow.nn.CrossEntropyLoss()
loss = loss_fn(logits, labels)

# Regression loss
mse_loss = flow.nn.MSELoss()
loss = mse_loss(predictions, targets)
```

Sources:
- [python/oneflow/nn/modules/loss.py:24-1134]()
- [docs/source/nn.rst:268-288]()

### Training with Static Graph

The `nn.Graph` class streamlines the training process by integrating model, loss function, and optimizer:

```python
class TrainingGraph(flow.nn.Graph):
    def __init__(self):
        super().__init__()
        self.model = MyModel()
        self.loss_fn = flow.nn.CrossEntropyLoss()
        
        # Add optimizer to graph
        self.add_optimizer(flow.optim.SGD(self.model.parameters(), lr=0.01))
    
    def build(self, x, labels):
        logits = self.model(x)
        loss = self.loss_fn(logits, labels)
        loss.backward()  # Graph automatically applies gradients
        return loss

# Training loop
graph = TrainingGraph()
for epoch in range(num_epochs):
    for x, y in data_loader:
        loss = graph(x, y)  # Forward, backward and optimization in one call
```

The `add_optimizer()` method integrates the optimizer with the graph, automatically handling gradient computation, parameter updates, and zero_grad operations.

Sources:
- [python/oneflow/nn/graph/graph.py:288-381]()
- [python/oneflow/nn/graph/graph.py:211-256]()

## Advanced Features

### Performance Optimization

OneFlow's neural network system includes various performance optimizations:

1. **Automatic Mixed Precision (AMP)**:
   ```python
   graph.config.enable_amp(True)  # Enable mixed precision training
   ```

2. **ZeRO Redundancy Optimizer**:
   ```python
   graph.config.enable_zero(True, stage=2)  # Enable ZeRO optimization
   ```

3. **Operator Fusion**:
   ```python
   graph.config.allow_fuse_model_update_ops(True)
   graph.config.allow_fuse_add_to_output(True)
   ```

4. **Memory Optimization**:
   ```python
   graph.config.enable_straighten_algorithm("MemoryFirst")  # Optimize memory usage
   ```

Sources:
- [python/oneflow/nn/graph/graph_config.py:50-297]()
- [oneflow/core/job/intra_job_mem_sharing_util.cpp:33-337]()
- [oneflow/core/graph/straighten_nodes.cpp:1-85]()

### Graph Debugging

OneFlow provides tools for debugging static graphs:

```python
graph = MyGraph()
graph.debug(v_level=2)  # Set verbose debug level
```

Debug levels:
- Level 0: Print warnings and graph building stages
- Level 1: Additionally print module building info
- Level 2: Additionally print operation info
- Level 3: Print detailed operation info

Sources:
- [python/oneflow/nn/graph/graph.py:481-564]()

## Integration with Other Components

The neural network system integrates with other OneFlow components:

1. **Device Placement**: Models can be moved between devices
   ```python
   model = MyModel()
   model.to("cuda")  # Move to GPU
   model.to("cpu")   # Move to CPU
   ```

2. **Distributed Training**: Models can be wrapped for distributed training
   ```python
   model = MyModel()
   dist_model = flow.nn.parallel.DistributedDataParallel(model)
   ```

3. **Gradient Scaler**: For mixed precision training
   ```python
   scaler = flow.amp.GradScaler()
   graph.set_grad_scaler(scaler)
   ```

Sources:
- [docs/source/nn.rst:303-312]()
- [python/oneflow/nn/graph/graph.py:377-380]()

## Implementation Details

### Internal Architecture

```mermaid
graph TD
    subgraph "Neural Network Implementation"
        PyAPI["Python API Layer"] --> CppImpl["C++ Implementation"]
        
        PyAPI --> ModuleClass["nn.Module Class"]
        PyAPI --> GraphClass["nn.Graph Class"]
        PyAPI --> FunctionalAPI["nn.functional API"]
        
        CppImpl --> TensorOps["Tensor Operations"]
        CppImpl --> Autograd["Autograd System"]
        CppImpl --> NNGraph["NNGraph C++ Class"]
        CppImpl --> OpKernels["Operator Kernels"]
        
        NNGraph --> JobProto["Job Protocol Buffer"]
        NNGraph --> PlanProto["Plan Protocol Buffer"]
        NNGraph --> Runtime["Execution Runtime"]
        
        OpKernels --> GPU["GPU Kernels"]
        OpKernels --> CPU["CPU Kernels"]
    end
```

Sources:
- [oneflow/core/framework/nn_graph.h:34-57]()
- [oneflow/core/framework/nn_graph.cpp:1-102]()
- [python/oneflow/nn/graph/graph.py:65-107]()

### Memory Management

The neural network system employs sophisticated memory management techniques:

1. **Memory Block Sharing**: Reusing memory across operators
2. **Memory Block Compression**: Optimizing memory layout
3. **Memory Chain Management**: Grouping related memory operations
4. **Inplace Operations**: Updating tensors in-place when possible

Sources:
- [oneflow/core/job/intra_job_mem_sharing_util.cpp:76-337]()
- [oneflow/core/job/plan_util.cpp:344-473]()

### Kernel Execution

The neural network operations are executed through optimized kernels:

1. **Activation Kernels**: Implementing activation functions
2. **Layer Kernels**: Implementing layer operations
3. **Normalization Kernels**: Implementing normalization operations
4. **Loss Kernels**: Implementing loss functions

Sources:
- [oneflow/core/functional/impl/activation_functor.cpp:44-569]()
- [oneflow/user/kernels/activation_kernels.cpp:1-64]()

## Summary

OneFlow's Neural Networks system provides a comprehensive framework for building, training, and deploying deep learning models. It combines ease of use with performance optimization capabilities through its static graph execution system.

Key strengths include:
- A familiar module-based API similar to PyTorch
- Comprehensive set of pre-built neural network components
- Static graph execution for performance optimization
- Advanced memory management for efficient resource usage
- Seamless integration with other OneFlow components

This system allows researchers and developers to create complex neural network architectures while leveraging OneFlow's performance advantages.

---

