<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 2 Core Framework · fetched 2026-11-19 -->

# Core Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/caffe/blob.hpp](include/caffe/blob.hpp)
- [include/caffe/layer.hpp](include/caffe/layer.hpp)
- [include/caffe/net.hpp](include/caffe/net.hpp)
- [include/caffe/solver.hpp](include/caffe/solver.hpp)
- [include/caffe/syncedmem.hpp](include/caffe/syncedmem.hpp)
- [include/caffe/util/blocking_queue.hpp](include/caffe/util/blocking_queue.hpp)
- [src/caffe/blob.cpp](src/caffe/blob.cpp)
- [src/caffe/layer_factory.cpp](src/caffe/layer_factory.cpp)
- [src/caffe/net.cpp](src/caffe/net.cpp)
- [src/caffe/proto/caffe.proto](src/caffe/proto/caffe.proto)
- [src/caffe/solver.cpp](src/caffe/solver.cpp)
- [src/caffe/syncedmem.cpp](src/caffe/syncedmem.cpp)
- [src/caffe/test/test_blob.cpp](src/caffe/test/test_blob.cpp)
- [src/caffe/test/test_gradient_based_solver.cpp](src/caffe/test/test_gradient_based_solver.cpp)
- [src/caffe/test/test_net.cpp](src/caffe/test/test_net.cpp)
- [src/caffe/test/test_solver.cpp](src/caffe/test/test_solver.cpp)
- [src/caffe/test/test_syncedmem.cpp](src/caffe/test/test_syncedmem.cpp)
- [src/caffe/util/blocking_queue.cpp](src/caffe/util/blocking_queue.cpp)

</details>



The Core Framework represents the essential infrastructure of Caffe, providing the fundamental building blocks for defining, training, and deploying deep learning models. This page documents the central components of the framework, their design, and how they interact with each other. For information about specific layer implementations, see [Layers](#3).

## Overview of the Core Framework

Caffe's core framework consists of several key components that work together to enable the definition, training, and deployment of deep neural networks. These components include:

- **Net**: The network infrastructure that organizes layers into a computation graph
- **Layer**: The fundamental computational unit that performs operations
- **Blob**: The data container that holds and synchronizes all network data
- **SyncedMemory**: The memory management system for efficient CPU/GPU memory handling
- **Solver**: The optimization mechanism that trains the networks
- **Protocol Buffers**: The model definition interface

### Core Component Architecture

```mermaid
classDiagram
    class Net {
        +shared_ptr~Layer~ layers_[]
        +string layer_names_[]
        +shared_ptr~Blob~ blobs_[]
        +string blob_names_[]
        +Phase phase_
        +Forward()
        +Backward()
        +Update()
    }
    
    class Layer {
        +Setup()
        +Forward_cpu()/Forward_gpu()
        +Backward_cpu()/Backward_gpu()
        +shared_ptr~Blob~ blobs_[]
    }
    
    class Blob {
        +shared_ptr~SyncedMemory~ data_
        +shared_ptr~SyncedMemory~ diff_
        +vector~int~ shape_
        +cpu_data()/gpu_data()
        +cpu_diff()/gpu_diff()
    }
    
    class SyncedMemory {
        +cpu_data()/gpu_data()
        +to_cpu()/to_gpu()
        +HEAD_AT_CPU/HEAD_AT_GPU/SYNCED
    }
    
    class Solver {
        +shared_ptr~Net~ net_
        +vector~shared_ptr~Net~~ test_nets_
        +SolverParameter param_
        +Step()
        +Solve()
        +ApplyUpdate()
    }
    
    Net *-- Layer : Contains
    Net *-- Blob : Contains
    Layer --> Blob : Uses
    Blob *-- SyncedMemory : Contains
    Solver --> Net : Trains
```

Sources: [include/caffe/net.hpp:23-340](), [include/caffe/layer.hpp:32-41](), [include/caffe/blob.hpp:23-25](), [include/caffe/syncedmem.hpp:57-91](), [include/caffe/solver.hpp:41-134]()

## Network Definition and Organization

At the heart of Caffe is the `Net` class, which organizes computational `Layer`s into a directed acyclic graph (DAG). Network definitions are specified using Protocol Buffers, which provide a language-agnostic interface for defining model architecture.

### Net Class

The `Net` class is the primary structure for managing a neural network. It is responsible for:

1. **Construction from specification**: Building a network from a NetParameter protocol buffer
2. **Forward pass**: Computing outputs given inputs
3. **Backward pass**: Computing gradients for parameters and inputs
4. **Parameter management**: Organizing and sharing parameters between layers

```mermaid
flowchart TD
    NetParam["NetParameter\n(Protocol Buffer)"] --> |Initialize| Net
    Net --> |"Contains"| Layers["Layers (vector)"]
    Net --> |"Contains"| Blobs["Blobs (vector)"]
    Net --> |"Tracks"| Connections["Layer Connections\nbottom_vecs_, top_vecs_"]
    
    subgraph DataStructures["Net Internal Data Structures"]
        Layers
        Blobs
        Connections
        ParamOwnership["Parameter Ownership\nparam_owners_"]
    end
    
    Net --> |"Forward/Backward"| DataFlow
    
    subgraph DataFlow["Data Flow"]
        ForwardPass["Forward Pass\nInput → Output"]
        BackwardPass["Backward Pass\nGradients"]
    end
```

Sources: [src/caffe/net.cpp:24-258](), [include/caffe/net.hpp:24-340]()

The `Net` class manages the entire model lifecycle from initialization to computation:

```cpp
template <typename Dtype>
class Net {
 public:
  // Initializes from protocol buffer definition
  explicit Net(const NetParameter& param);
  // Main computational operations
  const vector<Blob<Dtype>*>& Forward(Dtype* loss = NULL);
  void Backward();
  void Update();
  // Parameter sharing and copying
  void ShareWeights();
  void CopyTrainedLayersFrom(const NetParameter& param);
  // ...
};
```

Sources: [include/caffe/net.hpp:24-30](), [include/caffe/net.hpp:38-40](), [include/caffe/net.hpp:72-94](), [include/caffe/net.hpp:106-116]()

### Network Initialization Process

When a `Net` is constructed, it follows a sequence of steps to build the computational graph:

1. **Filter layers**: Based on the current phase (TRAIN/TEST) and other inclusion rules
2. **Insert splits**: Add split layers where needed for layers with multiple outputs
3. **Layer setup**: Create and configure each layer in topological order
4. **Blob allocation**: Set up memory for layer inputs and outputs
5. **Parameter setup**: Configure learning parameters for each layer
6. **Backward pass setup**: Determine which layers and blobs need gradients

Sources: [src/caffe/net.cpp:45-258]()

### Forward and Backward Computation

The network performs computation in two main passes:

1. **Forward pass**: Traverses the network from input to output, computing each layer's outputs
2. **Backward pass**: Traverses the network in reverse, computing gradients for parameters and inputs

```mermaid
sequenceDiagram
    participant App as Application
    participant Net as Net<Dtype>
    participant Layers as Layer<Dtype>
    participant Blobs as Blob<Dtype>
    
    App->>Net: Forward()
    activate Net
    loop For each layer (in order)
        Net->>Layers: Forward(bottom_vecs_[i], top_vecs_[i])
        activate Layers
        Layers->>Blobs: Read input from bottom blobs
        Layers->>Blobs: Write output to top blobs
        Layers-->>Net: Return layer loss
        deactivate Layers
    end
    Net-->>App: Return net_output_blobs_
    deactivate Net
    
    App->>Net: Backward()
    activate Net
    loop For each layer (in reverse order)
        Net->>Layers: Backward(top_vecs_[i], bottom_need_backward_[i], bottom_vecs_[i])
        activate Layers
        Layers->>Blobs: Read gradients from top blobs
        Layers->>Blobs: Compute and write gradients to bottom blobs and parameters
        deactivate Layers
    end
    deactivate Net
    
    App->>Net: Update()
    activate Net
    Net->>Blobs: Update parameter blobs using gradients
    deactivate Net
```

Sources: [src/caffe/net.cpp:518-654](), [src/caffe/net.cpp:709-725]()

## Layers: The Computational Building Blocks

Layers are the basic computational units in Caffe. Each layer performs a specific operation, from convolution to pooling to loss computation.

### Layer Class

The `Layer` class is an abstract class that defines the interface for all layer types:

```cpp
template <typename Dtype>
class Layer {
 public:
  // Setup methods
  void SetUp(const vector<Blob<Dtype>*>& bottom, const vector<Blob<Dtype>*>& top);
  virtual void LayerSetUp(const vector<Blob<Dtype>*>& bottom, const vector<Blob<Dtype>*>& top) {}
  virtual void Reshape(const vector<Blob<Dtype>*>& bottom, const vector<Blob<Dtype>*>& top) = 0;
  
  // Forward and backward computation - interface functions
  inline Dtype Forward(const vector<Blob<Dtype>*>& bottom, const vector<Blob<Dtype>*>& top);
  inline void Backward(const vector<Blob<Dtype>*>& top, const vector<bool>& propagate_down, 
                      const vector<Blob<Dtype>*>& bottom);
  
  // Implementation functions for CPU and GPU
  virtual void Forward_cpu(const vector<Blob<Dtype>*>& bottom, 
                          const vector<Blob<Dtype>*>& top) = 0;
  virtual void Forward_gpu(const vector<Blob<Dtype>*>& bottom, 
                          const vector<Blob<Dtype>*>& top) {}
  virtual void Backward_cpu(const vector<Blob<Dtype>*>& top, 
                           const vector<bool>& propagate_down, 
                           const vector<Blob<Dtype>*>& bottom) = 0;
  virtual void Backward_gpu(const vector<Blob<Dtype>*>& top, 
                           const vector<bool>& propagate_down, 
                           const vector<Blob<Dtype>*>& bottom) {}
  // ...
};
```

Sources: [include/caffe/layer.hpp:32-40](), [include/caffe/layer.hpp:67-73](), [include/caffe/layer.hpp:126-152]()

### Layer Registry and Factory

Caffe implements a factory pattern for creating layers. The `LayerRegistry` is a template class that maintains a registry of layer creator functions and instantiates layers based on their type string:

```mermaid
flowchart TD
    NetParam["Network Definition\n(LayerParameter)"] --> |"Layer Type String"| Factory["LayerFactory"]
    Factory --> |"REGISTER_LAYER_CREATOR"| Registry["LayerRegistry"]
    Registry --> |"CreateLayer()"| LayerTypes["Layer Implementations"]
    
    subgraph LayerTypes["Layer Implementations"]
        ConvLayer["Convolution Layer"]
        PoolLayer["Pooling Layer"]
        ReLULayer["ReLU Layer"]
        FCLayer["Inner Product Layer"]
        LossLayer["Loss Layer"]
    end
    
    ConvLayer --> |"Specialized\nImplementations"| CUDNNConv["cuDNN Convolution Layer"]
```

Sources: [src/caffe/layer_factory.cpp:39-75](), [src/caffe/layer_factory.cpp:119-152](), [src/caffe/layer_factory.cpp:195-216]()

The layer factory system allows for:
1. **Easy registration** of new layer types
2. **Dynamic selection** between CPU and GPU implementations
3. **Specialized implementations** (e.g., cuDNN) for certain layer types

## Blob: The Data Container

`Blob` is the standard array and unified memory interface for the framework. It provides a wrapper around SyncedMemory holders, handling:

1. Data storage with dimensions (n, c, h, w) or arbitrary dimensions
2. Synchronization between CPU and GPU memory
3. Gradient storage for learning
4. Access to data and gradients on both CPU and GPU

### Blob Structure and Memory Layout

```mermaid
classDiagram
    class Blob {
        +vector~int~ shape_
        +shared_ptr~SyncedMemory~ data_
        +shared_ptr~SyncedMemory~ diff_
        +int count_
        +cpu_data()/gpu_data()
        +cpu_diff()/gpu_diff()
        +Reshape(shape)
        +ReshapeLike(other)
        +Update()
    }
    
    class SyncedMemory {
        +void* cpu_ptr_
        +void* gpu_ptr_
        +SyncedHead head_
        +size_t size_
        +cpu_data()/gpu_data()
        +to_cpu()/to_gpu()
    }
    
    Blob *-- SyncedMemory : "data_"
    Blob *-- SyncedMemory : "diff_"
```

Sources: [include/caffe/blob.hpp:23-25](), [include/caffe/syncedmem.hpp:57-91](), [src/caffe/blob.cpp:12-55]()

### Shape and Dimensions

Blobs can represent data of arbitrary dimensions, though traditionally Caffe has used 4D blobs with dimensions:
- `n`: Batch size (number of samples)
- `c`: Channels (feature maps)
- `h`: Height
- `w`: Width

The newer implementation supports arbitrary dimensions through the `shape_` vector.

```cpp
template <typename Dtype>
void Blob<Dtype>::Reshape(const vector<int>& shape) {
  CHECK_LE(shape.size(), kMaxBlobAxes);
  count_ = 1;
  shape_.resize(shape.size());
  // Compute the count (total number of elements)
  for (int i = 0; i < shape.size(); ++i) {
    CHECK_GE(shape[i], 0);
    count_ *= shape[i];
    shape_[i] = shape[i];
  }
  // Allocate memory if needed
  if (count_ > capacity_) {
    capacity_ = count_;
    data_.reset(new SyncedMemory(capacity_ * sizeof(Dtype)));
    diff_.reset(new SyncedMemory(capacity_ * sizeof(Dtype)));
  }
}
```

Sources: [src/caffe/blob.cpp:22-45](), [include/caffe/blob.hpp:54-63]()

### Data Access and Synchronization

Blobs provide access to data and gradients through several methods:

- **Read-only access**: `cpu_data()`, `gpu_data()`, `cpu_diff()`, `gpu_diff()`
- **Mutable access**: `mutable_cpu_data()`, `mutable_gpu_data()`, `mutable_cpu_diff()`, `mutable_gpu_diff()`

These methods handle synchronization between CPU and GPU memory transparently:

```cpp
template <typename Dtype>
const Dtype* Blob<Dtype>::gpu_data() const {
  CHECK(data_);
  return (const Dtype*)data_->gpu_data();
}

template <typename Dtype>
void* SyncedMemory::mutable_gpu_data() {
  to_gpu();
  head_ = HEAD_AT_GPU;
  return gpu_ptr_;
}
```

Sources: [src/caffe/blob.cpp:101-105](), [src/caffe/syncedmem.cpp:143-153]()

## SyncedMemory: CPU/GPU Memory Management

`SyncedMemory` is a class that manages memory allocation and synchronization between the host (CPU) and device (GPU). It provides a lazy synchronization mechanism to minimize data transfer overhead.

### Synchronization States

`SyncedMemory` has four possible states, defined by the `SyncedHead` enum:

1. `UNINITIALIZED`: Memory hasn't been allocated yet
2. `HEAD_AT_CPU`: Data is valid on the CPU only
3. `HEAD_AT_GPU`: Data is valid on the GPU only
4. `SYNCED`: Data is valid on both CPU and GPU

```mermaid
stateDiagram-v2
    [*] --> UNINITIALIZED
    
    UNINITIALIZED --> HEAD_AT_CPU: cpu_data() called
    UNINITIALIZED --> HEAD_AT_GPU: gpu_data() called
    
    HEAD_AT_CPU --> SYNCED: gpu_data() called
    HEAD_AT_GPU --> SYNCED: cpu_data() called
    
    HEAD_AT_CPU --> HEAD_AT_CPU: cpu_data() called
    HEAD_AT_GPU --> HEAD_AT_GPU: gpu_data() called
    SYNCED --> SYNCED: cpu_data()/gpu_data() called
    
    HEAD_AT_CPU --> HEAD_AT_CPU: mutable_cpu_data() called
    HEAD_AT_GPU --> HEAD_AT_GPU: mutable_gpu_data() called
    
    SYNCED --> HEAD_AT_CPU: mutable_cpu_data() called
    SYNCED --> HEAD_AT_GPU: mutable_gpu_data() called
```

Sources: [include/caffe/syncedmem.hpp:68-69](), [src/caffe/syncedmem.cpp:39-91]()

### Memory Transfer Implementation

The core methods `to_cpu()` and `to_gpu()` handle memory transfer based on the current state:

```cpp
inline void SyncedMemory::to_cpu() {
  switch (head_) {
  case UNINITIALIZED:
    // Allocate CPU memory and initialize to zero
    CaffeMallocHost(&cpu_ptr_, size_, &cpu_malloc_use_cuda_);
    caffe_memset(size_, 0, cpu_ptr_);
    head_ = HEAD_AT_CPU;
    break;
  case HEAD_AT_GPU:
    // Allocate CPU memory if not already allocated
    if (cpu_ptr_ == NULL) {
      CaffeMallocHost(&cpu_ptr_, size_, &cpu_malloc_use_cuda_);
    }
    // Copy from GPU to CPU
    caffe_gpu_memcpy(size_, gpu_ptr_, cpu_ptr_);
    head_ = SYNCED;
    break;
  case HEAD_AT_CPU:
  case SYNCED:
    // Already valid on CPU, do nothing
    break;
  }
}
```

Sources: [src/caffe/syncedmem.cpp:39-64](), [src/caffe/syncedmem.cpp:66-91]()

## Solver: Optimization Algorithm

The `Solver` class is responsible for training the network by iteratively updating the parameters based on the computed gradients. It encapsulates the optimization algorithm used for training.

### Solver Design

The `Solver` is an abstract class with different implementations for various optimization algorithms, such as SGD, Adam, Nesterov, RMSProp, etc.

```mermaid
classDiagram
    class Solver {
        +shared_ptr~Net~ net_
        +vector~shared_ptr~Net~~ test_nets_
        +SolverParameter param_
        +Step(iters)
        +Solve()
        +virtual ApplyUpdate() = 0
        +Snapshot()
        +Restore(file)
        +TestAll()
    }
    
    class SGDSolver {
        +ApplyUpdate()
        -ComputeUpdateValue()
    }
    
    class AdamSolver {
        +ApplyUpdate()
        -history_
    }
    
    class NesterovSolver {
        +ApplyUpdate()
    }
    
    class RMSPropSolver {
        +ApplyUpdate()
    }
    
    Solver <|-- SGDSolver
    Solver <|-- AdamSolver
    Solver <|-- NesterovSolver
    Solver <|-- RMSPropSolver
```

Sources: [include/caffe/solver.hpp:41-134](), [src/caffe/solver.cpp:43-61]()

### Training Process

The main training loop is implemented in the `Solver::Step()` method:

```cpp
template <typename Dtype>
void Solver<Dtype>::Step(int iters) {
  const int start_iter = iter_;
  const int stop_iter = iter_ + iters;
  
  while (iter_ < stop_iter) {
    // Clear parameter gradients
    net_->ClearParamDiffs();
    
    // Test if needed
    if (param_.test_interval() && iter_ % param_.test_interval() == 0) {
      TestAll();
    }
    
    // Accumulate gradient
    Dtype loss = 0;
    for (int i = 0; i < param_.iter_size(); ++i) {
      loss += net_->ForwardBackward();
    }
    loss /= param_.iter_size();
    
    // Apply update
    ApplyUpdate();
    
    // Save snapshot if needed
    if (param_.snapshot() && iter_ % param_.snapshot() == 0) {
      Snapshot();
    }
    
    iter_++;
  }
}
```

Sources: [src/caffe/solver.cpp:200-284]()

### Solver Parameters

The solver is configured using the `SolverParameter` protocol buffer, which specifies:

1. Learning rate and update policy
2. Regularization parameters
3. Snapshot frequency and format
4. Testing frequency
5. Solver-specific parameters (momentum, decay rates, etc.)

```cpp
// Example SolverParameter configuration
SolverParameter param;
param.set_base_lr(0.01);
param.set_momentum(0.9);
param.set_weight_decay(0.0005);
param.set_lr_policy("step");
param.set_stepsize(100000);
param.set_gamma(0.1);
param.set_display(1000);
param.set_max_iter(450000);
param.set_snapshot(10000);
param.set_snapshot_prefix("models/mymodel");
param.set_solver_mode(SolverParameter_SolverMode_GPU);
```

Sources: [src/caffe/proto/caffe.proto:102-258]()

## Protocol Buffers: The Model Definition Interface

Caffe uses Protocol Buffers (protobuf) to define the model architecture, solver configuration, and other parameters. The main protobuf message types include:

1. **NetParameter**: Defines the network architecture
2. **LayerParameter**: Configures a single layer
3. **SolverParameter**: Configures the solver
4. **BlobShape**, **BlobProto**: Define blob shapes and serialized data

### NetParameter Structure

The `NetParameter` message contains the complete network definition:

```protobuf
message NetParameter {
  optional string name = 1;
  // Inputs to the network
  repeated string input = 3;
  repeated BlobShape input_shape = 8;
  
  // Whether to force backward propagation
  optional bool force_backward = 5 [default = false];
  
  // Current network state (phase, level, stages)
  optional NetState state = 6;
  
  // The layers that make up the network
  repeated LayerParameter layer = 100;
}
```

Sources: [src/caffe/proto/caffe.proto:64-96]()

### LayerParameter Structure

Each layer is defined by a `LayerParameter`:

```protobuf
message LayerParameter {
  optional string name = 1;
  optional string type = 2;
  repeated string bottom = 3;
  repeated string top = 4;
  
  // Phase-specific inclusion/exclusion
  optional Phase phase = 10;
  repeated NetStateRule include = 8;
  repeated NetStateRule exclude = 9;
  
  // Loss weights for this layer's outputs
  repeated float loss_weight = 5;
  
  // Layer-specific parameters
  repeated ParamSpec param = 6;
  
  // Blobs containing the layer's parameters
  repeated BlobProto blobs = 7;
  
  // Various layer-specific parameter messages
  optional ConvolutionParameter convolution_param = 106;
  optional PoolingParameter pooling_param = 121;
  optional InnerProductParameter inner_product_param = 117;
  // ...and many more layer-specific parameters
}
```

Sources: [src/caffe/proto/caffe.proto:326-424]()

### Model Definition Example

A simple network can be defined using these Protocol Buffer messages:

```protobuf
name: "LeNet"
layer {
  name: "data"
  type: "Input"
  top: "data"
  input_param { shape: { dim: 64 dim: 1 dim: 28 dim: 28 } }
}
layer {
  name: "conv1"
  type: "Convolution"
  bottom: "data"
  top: "conv1"
  convolution_param {
    num_output: 20
    kernel_size: 5
    stride: 1
    weight_filler {
      type: "xavier"
    }
    bias_filler {
      type: "constant"
    }
  }
}
layer {
  name: "pool1"
  type: "Pooling"
  bottom: "conv1"
  top: "pool1"
  pooling_param {
    pool: MAX
    kernel_size: 2
    stride: 2
  }
}
// More layers...
```

Sources: [src/caffe/proto/caffe.proto:64-96](), [src/caffe/proto/caffe.proto:326-424]()

## Data Flow During Training

The following diagram illustrates the data flow during the training process, involving all core components:

```mermaid
sequenceDiagram
    participant Solver as Solver
    participant Net as Net
    participant Layer as Layer(s)
    participant Blob as Blob(s)
    participant SyncedMem as SyncedMemory
    
    Solver->>Net: ClearParamDiffs()
    
    Note over Solver,SyncedMem: Forward Pass
    Solver->>Net: ForwardBackward()
    activate Net
    
    Net->>Layer: Forward(bottom_vecs_[i], top_vecs_[i])
    activate Layer
    
    Layer->>Blob: cpu_data()/gpu_data()
    activate Blob
    Blob->>SyncedMem: cpu_data()/gpu_data()
    SyncedMem-->>Blob: Return data
    Blob-->>Layer: Return input data
    deactivate Blob
    
    Layer->>Blob: Process data & write to top blobs
    Layer-->>Net: Return loss
    deactivate Layer
    
    Note over Solver,SyncedMem: Backward Pass
    Net->>Layer: Backward(top_vecs_[i], propagate_down, bottom_vecs_[i])
    activate Layer
    
    Layer->>Blob: cpu_diff()/gpu_diff() for top blobs
    Layer->>Blob: Compute gradients & write to bottom blobs and params
    Layer-->>Net: Complete
    deactivate Layer
    
    Net-->>Solver: Return loss
    deactivate Net
    
    Note over Solver,SyncedMem: Parameter Update
    Solver->>Solver: ApplyUpdate()
    activate Solver
    
    Solver->>Net: Update() or direct parameter update
    activate Net
    Net->>Blob: Update() for parameter blobs
    activate Blob
    
    Blob->>SyncedMem: Update data using diff
    Blob-->>Net: Complete
    deactivate Blob
    
    Net-->>Solver: Complete
    deactivate Net
    deactivate Solver
```

Sources: [src/caffe/solver.cpp:200-284](), [src/caffe/net.cpp:518-725](), [src/caffe/blob.cpp:174-197]()

## Summary

The Caffe Core Framework provides a flexible, efficient foundation for deep learning through its key components:

1. **Net**: Organizes layers into computational graphs, manages forward and backward passes
2. **Layer**: Implements individual operations with CPU and GPU variants
3. **Blob**: Provides unified data containers with transparent CPU/GPU synchronization
4. **SyncedMemory**: Manages memory efficiently between CPU and GPU with lazy synchronization
5. **Solver**: Implements optimization algorithms for training networks
6. **Protocol Buffers**: Provides a structured interface for defining models and configurations

These components work together to create a framework that is both expressive for defining complex networks and efficient for training and inference.

Sources: [include/caffe/net.hpp:23-340](), [include/caffe/layer.hpp:32-41](), [include/caffe/blob.hpp:23-25](), [include/caffe/syncedmem.hpp:57-91](), [include/caffe/solver.hpp:41-134](), [src/caffe/proto/caffe.proto:1-476]()

---

