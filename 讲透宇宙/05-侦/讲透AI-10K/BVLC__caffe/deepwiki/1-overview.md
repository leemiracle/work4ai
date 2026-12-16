<!-- source: DeepWiki mcp.deepwiki.com · repo BVLC/caffe · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTORS.md](CONTRIBUTORS.md)
- [README.md](README.md)
- [docs/_layouts/default.html](docs/_layouts/default.html)
- [docs/development.md](docs/development.md)
- [docs/index.md](docs/index.md)
- [docs/multigpu.md](docs/multigpu.md)
- [docs/tutorial/convolution.md](docs/tutorial/convolution.md)
- [docs/tutorial/data.md](docs/tutorial/data.md)
- [docs/tutorial/forward_backward.md](docs/tutorial/forward_backward.md)
- [docs/tutorial/index.md](docs/tutorial/index.md)
- [docs/tutorial/interfaces.md](docs/tutorial/interfaces.md)
- [docs/tutorial/layers.md](docs/tutorial/layers.md)
- [docs/tutorial/layers/clip.md](docs/tutorial/layers/clip.md)
- [docs/tutorial/loss.md](docs/tutorial/loss.md)
- [docs/tutorial/net_layer_blob.md](docs/tutorial/net_layer_blob.md)
- [docs/tutorial/solver.md](docs/tutorial/solver.md)
- [examples/finetune_flickr_style/readme.md](examples/finetune_flickr_style/readme.md)
- [models/finetune_flickr_style/readme.md](models/finetune_flickr_style/readme.md)
- [models/finetune_flickr_style/solver.prototxt](models/finetune_flickr_style/solver.prototxt)
- [scripts/upload_model_to_gist.sh](scripts/upload_model_to_gist.sh)

</details>



Caffe is a deep learning framework made with expression, speed, and modularity in mind. Developed by Berkeley AI Research (BAIR) and community contributors, Caffe provides an architecture for defining, training, and deploying deep neural networks with an emphasis on computer vision applications.

This page provides an overview of the Caffe framework architecture, its core components, and how they interact to enable deep learning workflows. For more specific information, refer to other pages such as [Layer Catalogue](#3), [Solvers](#2.4), [Python Interface](#5), or [Build System](#4).

## Core Components and Architecture

Caffe's architecture is built around several key components that work together to define and execute deep learning models.

### Core Component Diagram

```mermaid
graph TD
    subgraph "Core Framework"
        Net["Net<br><i>Network definition & execution</i>"]
        Layer["Layer<br><i>Computational building blocks</i>"]
        Blob["Blob<br><i>Data containers</i>"]
        Solver["Solver<br><i>Optimization algorithm</i>"]
        SyncedMem["SyncedMemory<br><i>CPU/GPU memory management</i>"]
        
        Proto["Protocol Buffers<br><i>Model definitions</i>"]
        
        Net --> Layer
        Layer --> Blob
        Net --> Blob
        Solver --> Net
        Blob --> SyncedMem
        Proto --> Net
        Proto --> Solver
    end
```

Sources: [docs/tutorial/net_layer_blob.md], [docs/tutorial/solver.md]

### Component Descriptions

- **Net**: The central class that defines the neural network as a directed acyclic graph (DAG) of layers. The `Net` class handles the creation, connection, and execution of layers.

- **Layer**: The fundamental unit of computation that performs operations such as convolution, pooling, or inner product. Each `Layer` implements `setup()`, `forward()`, and `backward()` methods for both CPU and GPU execution.

- **Blob**: Data container class that stores and communicates information (data and gradients) between layers. Blobs provide a unified memory interface, abstracting away the details of CPU/GPU synchronization.

- **Solver**: Orchestrates model optimization by coordinating the network's forward and backward passes to generate parameter updates. Implements various optimization algorithms (SGD, Adam, AdaGrad, etc.).

- **SyncedMemory**: Manages memory synchronization between CPU and GPU, allowing for efficient cross-device computation.

- **Protocol Buffers**: Used for model definition in human-readable `.prototxt` files and parameter storage in `.caffemodel` files.

## Data Flow in Caffe

The following diagram illustrates how data flows through Caffe during the training process:

```mermaid
flowchart TD
    subgraph "Data Input & Preprocessing"
        Source["DataSource<br><i>LMDB, Images, etc.</i>"] --> DataLayer["DataLayer"]
        DataLayer --> Transformer["DataTransformer<br><i>Preprocessing</i>"]
        Transformer --> InputBlob["InputBlob"]
    end
    
    subgraph "Forward Pass"
        InputBlob --> FwdNet["NetworkLayers<br><i>Forward computation</i>"]
        FwdNet --> LossLayer["LossLayer"]
        LossLayer --> LossValue["LossValue"]
    end
    
    subgraph "Backward Pass"
        LossValue --> BackLoss["LossLayer<br><i>Gradient computation</i>"]
        BackLoss --> BackNet["NetworkLayers<br><i>Backward computation</i>"]
        BackNet --> Gradients["ParameterGradients"]
    end
    
    subgraph "Parameter Update"
        Gradients --> Solver["Solver<br><i>Update rule application</i>"]
        Solver --> UpdatedNet["UpdatedNetworkParameters"]
        UpdatedNet -.-> FwdNet
    end
```

Sources: [docs/tutorial/forward_backward.md], [docs/tutorial/solver.md]

1. **Data Input & Preprocessing**: Data is loaded through a data layer (from sources like LMDB, images, or HDF5), then optionally transformed (scaling, cropping, mirroring, etc.).

2. **Forward Pass**: The network computes outputs layer-by-layer from input to loss.

3. **Backward Pass**: Gradients flow backward from the loss through the network, computing parameter gradients.

4. **Parameter Update**: The solver applies an update rule (e.g., SGD with momentum) to adjust parameters based on gradients.

## Model Definition

Caffe models are defined in plaintext protocol buffer (prototxt) files, which specify the network architecture as a collection of layers and their connections.

### Example Network Definition

Here's a simple logistic regression classifier defined in Caffe's prototxt format:

```
name: "LogReg"
layer {
  name: "mnist"
  type: "Data"
  top: "data"
  top: "label"
  data_param {
    source: "input_leveldb"
    batch_size: 64
  }
}
layer {
  name: "ip"
  type: "InnerProduct"
  bottom: "data"
  top: "ip"
  inner_product_param {
    num_output: 2
  }
}
layer {
  name: "loss"
  type: "SoftmaxWithLoss"
  bottom: "ip"
  bottom: "label"
  top: "loss"
}
```

Sources: [docs/tutorial/net_layer_blob.md]

## Layer Hierarchy

Layers are the core computational units in Caffe. The framework includes a comprehensive set of layer types organized in a class hierarchy:

```mermaid
graph TD
    BaseLayer["BaseLayer<br><i>Abstract interface</i>"]
    
    ConvLayer["ConvolutionLayer"]
    PoolLayer["PoolingLayer"]
    DataLayer["DataLayer"]
    LossLayer["LossLayer"]
    CommonLayer["CommonLayers<br><i>Concat, Slice, etc.</i>"]
    ActivationLayer["ActivationLayers<br><i>ReLU, Sigmoid, etc.</i>"]
    
    BaseLayer --> ConvLayer
    BaseLayer --> PoolLayer
    BaseLayer --> DataLayer
    BaseLayer --> LossLayer
    BaseLayer --> CommonLayer
    BaseLayer --> ActivationLayer
    
    BaseConvLayer["BaseConvolutionLayer"]
    ConvLayer --> BaseConvLayer
    CuDNNConvLayer["CuDNNConvolutionLayer"]
    BaseConvLayer --> CuDNNConvLayer
    
    BasePrefetchingDataLayer["BasePrefetchingDataLayer"]
    DataLayer --> BasePrefetchingDataLayer
    ImageDataLayer["ImageDataLayer"]
    LMDB_DataLayer["LMDBDataLayer"]
    HDF5DataLayer["HDF5DataLayer"]
    MemoryDataLayer["MemoryDataLayer"]
    BasePrefetchingDataLayer --> ImageDataLayer
    BasePrefetchingDataLayer --> LMDB_DataLayer
    BasePrefetchingDataLayer --> HDF5DataLayer
    DataLayer --> MemoryDataLayer
    
    SoftmaxWithLossLayer["SoftmaxWithLossLayer"]
    SigmoidCrossEntropyLossLayer["SigmoidCrossEntropyLossLayer"]
    LossLayer --> SoftmaxWithLossLayer
    LossLayer --> SigmoidCrossEntropyLossLayer
```

Sources: [docs/tutorial/layers.md]

### Layer Types

| Category | Examples | Purpose |
|----------|----------|---------|
| Data Layers | `LMDBData`, `ImageData`, `HDF5Data` | Read data from various sources |
| Vision Layers | `Convolution`, `Pooling`, `LRN` | Implement common computer vision operations |
| Activation Layers | `ReLU`, `Sigmoid`, `TanH` | Apply non-linear activation functions |
| Loss Layers | `SoftmaxWithLoss`, `EuclideanLoss` | Compute objective functions for learning |
| Common Layers | `InnerProduct`, `Dropout`, `Embed` | Implement standard neural network operations |
| Utility Layers | `Flatten`, `Reshape`, `Concat` | Manipulate data structures |

Sources: [docs/tutorial/layers.md]

## Interfaces

Caffe provides multiple interfaces for working with deep learning models:

```mermaid
graph TD
    subgraph "UserInterfaces"
        CLI["CommandLineInterface<br><i>caffe train/test/time</i>"]
        PythonAPI["PythonInterface<br><i>pycaffe</i>"]
        MATLABAPI["MATLABInterface<br><i>matcaffe</i>"]
    end
    
    subgraph "ModelDefinition"
        Prototxt["PrototxtFiles<br><i>*.prototxt</i>"]
        Caffemodel["ModelWeights<br><i>*.caffemodel</i>"]
    end
    
    subgraph "CoreImplementation"
        CoreFramework["CoreFramework<br><i>C++ library</i>"]
    end
    
    CLI --> Prototxt
    CLI --> Caffemodel
    CLI --> CoreFramework
    PythonAPI --> CoreFramework
    MATLABAPI --> CoreFramework
    Prototxt --> CoreFramework
    Caffemodel --> CoreFramework
```

Sources: [docs/tutorial/interfaces.md]

### Command Line Interface

The command line interface (`cmdcaffe`) provides tools for:
* **Training**: `caffe train -solver solver.prototxt`
* **Testing**: `caffe test -model model.prototxt -weights model.caffemodel`
* **Benchmarking**: `caffe time -model model.prototxt`
* **Device Query**: `caffe device_query -gpu 0`

Sources: [docs/tutorial/interfaces.md]

### Python Interface

The Python interface (`pycaffe`) allows for:
* Model definition and manipulation through `caffe.Net` and `caffe.SGDSolver`
* Data handling with `caffe.io`
* Visualization using `caffe.draw`
* Direct access to network parameters and gradients as NumPy arrays

Sources: [docs/tutorial/interfaces.md]

### MATLAB Interface

The MATLAB interface (`matcaffe`) provides similar functionality to the Python interface within the MATLAB environment.

Sources: [docs/tutorial/interfaces.md]

## Deployment Options

Caffe supports various deployment configurations to accommodate different hardware setups:

```mermaid
graph TD
    subgraph "BuildSystem"
        Makefile["Makefile<br><i>Primary build system</i>"]
        CMake["CMake<br><i>Alternative build system</i>"]
        MakeConfig["Makefile.config<br><i>Build configuration</i>"]
        Dependencies["Dependencies<br><i>BLAS, CUDA, etc.</i>"]
        
        Makefile --> MakeConfig
        CMake --> Dependencies
        Makefile --> Dependencies
    end
    
    subgraph "DeploymentOptions"
        CPU["CPUMode"]
        GPU["GPUMode"]
        MultiGPU["Multi-GPUTraining"]
        CUDNN["cuDNNAcceleration"]
        
        GPU --> CUDNN
        GPU --> MultiGPU
    end
    
    BuildSystem --> DeploymentOptions
```

Sources: [docs/multigpu.md]

### Hardware Support

* **CPU Mode**: For development and deployment without GPU acceleration
* **GPU Mode**: For high-performance training and inference using NVIDIA GPUs
* **Multi-GPU Training**: For distributed training across multiple GPUs (note that effective batch size increases with the number of GPUs)
* **cuDNN Integration**: For additional acceleration using NVIDIA's deep learning library

Sources: [docs/multigpu.md]

## Performance

Caffe is designed for high-performance deep learning:

- Can process over 60M images per day with a single NVIDIA K40 GPU
- 1ms/image for inference and 4ms/image for learning
- Designed for both research prototyping and industrial deployment
- Scales across multiple GPUs for faster training
- Optimization techniques like convolutional layer implementation using matrix multiplication for efficiency

Sources: [docs/index.md], [docs/tutorial/convolution.md]

## Fine-tuning

Caffe supports fine-tuning pre-trained models for new tasks. This enables transfer learning by starting with weights from a model trained on a large dataset and adapting it to a new domain with less data. The process involves:

1. Defining a new network architecture (often by modifying the last layer)
2. Loading weights from a pre-trained model
3. Setting appropriate learning rates (often lower than when training from scratch)
4. Training with `caffe train -solver solver.prototxt -weights model.caffemodel`

Sources: [examples/finetune_flickr_style/readme.md]

---

