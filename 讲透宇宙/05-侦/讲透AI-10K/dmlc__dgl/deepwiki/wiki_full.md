# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/.gitignore](docs/.gitignore)
- [docs/source/api/python/index.rst](docs/source/api/python/index.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install/index.rst](docs/source/install/index.rst)
- [examples/pytorch/sgc/README.md](examples/pytorch/sgc/README.md)
- [tutorials/models/1_gnn/README.txt](tutorials/models/1_gnn/README.txt)
- [tutorials/models/2_small_graph/README.txt](tutorials/models/2_small_graph/README.txt)
- [tutorials/models/3_generative_model/README.txt](tutorials/models/3_generative_model/README.txt)
- [tutorials/models/4_old_wines/7_transformer.py](tutorials/models/4_old_wines/7_transformer.py)
- [tutorials/models/4_old_wines/README.txt](tutorials/models/4_old_wines/README.txt)
- [tutorials/models/README.txt](tutorials/models/README.txt)

</details>



This document provides an introduction to the Deep Graph Library (DGL), a Python framework designed for efficient deep learning on graphs. DGL enables the easy implementation of Graph Neural Network (GNN) models on top of existing deep learning frameworks, with a focus on performance, flexibility, and scalability.

For detailed installation instructions, see [Installation](#1.1). For an in-depth look at DGL's architecture, see [Architecture Overview](#1.2).

## Purpose and Scope

DGL is a framework-agnostic library that simplifies the development of deep learning models for graph-structured data. It offers:

1. A versatile graph data structure that can represent both homogeneous and heterogeneous graphs
2. Efficient message passing primitives for implementing Graph Neural Networks
3. High-performance sampling and data loading through GraphBolt
4. Distributed training capabilities for large-scale graphs
5. A comprehensive set of pre-implemented GNN layers and models

DGL supports PyTorch, MXNet, and TensorFlow as backend frameworks, allowing users to work with their preferred deep learning tools while taking advantage of DGL's graph-specific optimizations.

Sources: [README.md:14-20](), [docs/source/index.rst:81-86]()

## High-Level Architecture

```mermaid
flowchart TD
    subgraph "User Applications"
        GNN["Graph Neural Networks"]
        GraphTasks["Graph Learning Tasks<br>(Node/Edge/Graph-level)"]
    end

    subgraph "DGL Framework"
        Core["Core DGL<br>(DGLGraph, Operations)"]
        GraphBolt["GraphBolt<br>(Fast Sampling & Data Loading)"]
        Distributed["Distributed Processing<br>(Partitioning, Multi-GPU/Machine)"]
        NN["Neural Network Modules<br>(GNN Layers, Models)"]
        
        Core --> GraphBolt
        Core --> Distributed
        Core --> NN
    end

    subgraph "Backend Frameworks"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    GNN --> NN
    GraphTasks --> Core
    
    Core --> PyTorch
    Core --> MXNet
    Core --> TensorFlow
```

DGL's architecture consists of several key components. At its core is the `DGLGraph` data structure and associated operations. Built on top of this foundation are three specialized systems: GraphBolt for efficient data loading and sampling, Distributed Processing for scaling to large graphs, and Neural Network Modules for implementing GNN layers and models. DGL is designed to work with multiple backend frameworks (PyTorch, MXNet, and TensorFlow), allowing users to integrate it with their preferred deep learning ecosystem.

Sources: [README.md:16-20](), [README.md:24-39]()

## Core Components

### DGLGraph

The central data structure in DGL is `DGLGraph`, which can represent both homogeneous and heterogeneous graphs. A homogeneous graph contains nodes and edges of a single type, while a heterogeneous graph contains multiple types of nodes and edges. `DGLGraph` efficiently stores graph topology, node features, and edge features, and can reside on either CPU or GPU memory.

Key characteristics of `DGLGraph`:
- Support for both homogeneous and heterogeneous graphs
- Efficient storage of node and edge features
- GPU-accelerated operations
- Support for batching multiple graphs together
- Dynamic graph modifications (adding/removing nodes and edges)

```mermaid
classDiagram
    class DGLGraph {
        +num_nodes() int
        +num_edges() int
        +add_nodes(num)
        +add_edges(u, v)
        +ndata: NodeFeatures
        +edata: EdgeFeatures
        +in_degrees()
        +out_degrees()
        +to(device)
    }
    
    class NodeFeatures {
        +__getitem__(key)
        +__setitem__(key, value)
        +keys()
    }
    
    class EdgeFeatures {
        +__getitem__(key)
        +__setitem__(key, value)
        +keys()
    }
    
    DGLGraph --> NodeFeatures : contains
    DGLGraph --> EdgeFeatures : contains
```

`DGLGraph` provides a flexible interface for storing and accessing node and edge features through dictionary-like attributes `ndata` and `edata`. These features can be tensors from any supported backend (PyTorch, MXNet, or TensorFlow).

Sources: [README.md:24-26](), [docs/source/index.rst:45]()

### Message Passing Framework

At the heart of DGL's graph neural network implementation is the message passing paradigm, which consists of three key steps:

1. **Message Function**: Computes messages along each edge based on source and destination node features and edge features
2. **Reduce Function**: Aggregates messages from neighboring nodes (can be sum, mean, max, etc.)
3. **Update Function**: Updates node representations using the aggregated messages

```mermaid
flowchart LR
    subgraph "Message Passing"
        direction TB
        Message["Message Function<br>Compute messages on edges"]
        Reduce["Reduce Function<br>Aggregate neighbor messages"]
        Update["Update Function<br>Update node features"]
        
        Message --> Reduce --> Update
    end
    
    subgraph "DGL API"
        direction TB
        SendFunc["g.send_and_recv()<br>g.update_all()"]
        BuiltInFunc["fn.copy_u()<br>fn.sum()<br>fn.mean()"]
        CustomFunc["User-defined functions"]
        
        SendFunc --> BuiltInFunc
        SendFunc --> CustomFunc
    end
    
    Message <-.-> SendFunc
    Reduce <-.-> SendFunc
    Update <-.-> SendFunc
```

DGL provides a flexible API for implementing this paradigm through functions like `g.send_and_recv()` and `g.update_all()`. Users can utilize built-in message, reduce, and update functions or define custom ones.

Sources: [README.md:26-27](), [tutorials/models/4_old_wines/7_transformer.py:226-237]()

## Neural Network Modules

DGL offers a comprehensive set of pre-implemented graph neural network layers and modules that can be easily integrated into deep learning pipelines.

```mermaid
flowchart TD
    subgraph "DGL NN Modules"
        direction TB
        GCN["GraphConv<br>(Graph Convolutional Network)"]
        GAT["GATConv<br>(Graph Attention Network)"]
        SAGE["SAGEConv<br>(GraphSAGE)"]
        RGCN["RelGraphConv<br>(Relational GCN)"]
        GT["GraphTransformer<br>(Graph Transformer)"]
        
        Pool["Global Pooling<br>(GlobalAttentionPooling, etc.)"]
        Utils["Utilities<br>(Sequential, etc.)"]
    end
    
    subgraph "Backend Integration"
        PyT["PyTorch Modules"]
        MXN["MXNet Modules"]
        TF["TensorFlow Modules"]
    end
    
    GCN --> PyT
    GAT --> PyT
    SAGE --> PyT
    RGCN --> PyT
    GT --> PyT
    Pool --> PyT
    Utils --> PyT
    
    GCN --> MXN
    GAT --> MXN
    SAGE --> MXN
    RGCN --> MXN
    Pool --> MXN
    Utils --> MXN
    
    GCN --> TF
    GAT --> TF
    SAGE --> TF
    Pool --> TF
    Utils --> TF
```

These modules implement popular graph neural network architectures:
- **Graph Convolutional Networks (GCN)**: Neighborhood aggregation using spectral convolutions
- **Graph Attention Networks (GAT)**: Attention-based aggregation of neighborhood information
- **GraphSAGE**: Inductive representation learning through neighborhood sampling
- **Relational GCN**: Support for multiple edge types in heterogeneous graphs
- **Graph Transformers**: Combining self-attention mechanisms with graph structure

Each layer is implemented for all supported backends, allowing seamless integration with existing deep learning workflows.

Sources: [README.md:31-32](), [docs/source/index.rst:50-52](), [tutorials/models/1_gnn/README.txt:4-37]()

## High-Performance Features

### GraphBolt Data Loading System

GraphBolt is DGL's high-performance system for graph sampling and data loading, designed to efficiently handle large-scale graphs.

```mermaid
flowchart TB
    subgraph "GraphBolt Components"
        Graph["FusedCSCSamplingGraph<br>(Optimized Graph Structure)"]
        Sampler["NeighborSampler<br>(Efficient Graph Sampling)"]
        Fetcher["FeatureFetcher<br>(Feature Management)"]
        MiniBatch["MiniBatch<br>(Data Organization)"]
        ItemSet["ItemSet/HeteroItemSet<br>(Data Collection)"]
        DataLoader["DataLoader<br>(Data Loading Pipeline)"]
        
        Graph --> Sampler
        ItemSet --> Sampler
        Sampler --> MiniBatch
        Fetcher --> MiniBatch
        MiniBatch --> DataLoader
    end
    
    subgraph "Performance Optimizations"
        GPU["GPU Acceleration"]
        Async["Asynchronous Operations"]
        Caching["Feature Caching"]
    end
    
    Sampler --> GPU
    Sampler --> Async
    Fetcher --> Caching
    Fetcher --> Async
```

Key features of GraphBolt:
- **Efficient Graph Structure**: Optimized storage format for fast neighborhood access
- **Sampling Algorithms**: Various sampling strategies (neighbor sampling, layer sampling, etc.)
- **Feature Management**: Efficient loading and caching of node and edge features
- **GPU Acceleration**: Hardware-accelerated sampling operations
- **Asynchronous Processing**: Overlapping data loading with computation

GraphBolt is particularly useful for training GNNs on large graphs where full-batch training is infeasible.

Sources: [README.md:38-39]()

### Distributed Graph Processing

DGL provides capabilities for distributed training on graphs that are too large to fit in a single machine's memory.

```mermaid
flowchart TD
    subgraph "Distributed Components"
        Partition["Graph Partitioning<br>(partition_graph)"]
        DistGraph["DistGraph<br>(Distributed Graph View)"]
        KVStore["KVStore<br>(Distributed Key-Value Store)"]
        RPC["RPC<br>(Remote Procedure Calls)"]
        Services["Graph Services<br>(Distributed Sampling, Subgraphs)"]
    end
    
    subgraph "Execution Modes"
        Standalone["Standalone Mode<br>(Single Machine)"]
        Distributed["Distributed Mode<br>(Multiple Machines)"]
    end
    
    Partition --> DistGraph
    DistGraph --> KVStore
    DistGraph --> RPC
    KVStore --> RPC
    RPC --> Services
    
    DistGraph --> Standalone
    DistGraph --> Distributed
```

Key components of the distributed system:
- **Graph Partitioning**: Algorithms to divide large graphs across machines
- **DistGraph**: Distributed view of a partitioned graph
- **KVStore**: Distributed storage for node and edge features
- **RPC**: Communication between machines for coordinated computation
- **Distributed Sampling**: Efficient sampling algorithms for distributed settings

These components enable training on billion-node graphs across multiple machines.

Sources: [README.md:38-39]()

## Typical DGL Workflow

```mermaid
flowchart LR
    Load["Load/Create Graph<br>(DGLGraph)"] --> Transform["Transform Graph<br>(add self-loops, normalize)"]
    Transform --> Features["Prepare Node/Edge Features"]
    Features --> Sample["Sample Subgraphs<br>(for mini-batch training)"]
    Sample --> Forward["Forward Pass<br>(through GNN layers)"]
    Forward --> Output["Generate Outputs<br>(node/edge/graph embeddings)"]
    Output --> Loss["Compute Loss"]
    Loss --> Backward["Backward Pass<br>(update parameters)"]
    Backward --> Sample
```

A typical workflow in DGL involves:
1. Loading or creating a graph using the `DGLGraph` API
2. Transforming the graph as needed (e.g., adding self-loops, normalizing)
3. Preparing node and edge features
4. For large graphs, sampling subgraphs for mini-batch training
5. Running the forward pass through GNN layers
6. Computing loss and updating model parameters
7. Repeating steps 4-6 for training

DGL provides comprehensive support for each of these steps, making it easy to implement complex GNN architectures.

Sources: [README.md:45-57]()

## Backend Framework Selection

DGL supports multiple backend deep learning frameworks. The framework can be selected through:

1. Environment variable: `DGLBACKEND=[BACKEND]`
2. Configuration file: `~/.dgl/config.json`

Currently, supported backends are:
- PyTorch (`pytorch`)
- MXNet (`mxnet`)
- TensorFlow (`tensorflow`)

PyTorch is the most comprehensively supported backend with the full range of DGL features.

Sources: [docs/source/install/index.rst:174-189]()

## Getting Started

To install DGL, you can use either conda or pip:

```bash
# Using conda
conda install -c dglteam dgl

# Using pip
pip install dgl
```

For GPU support, specific versions are available:

```bash
# Using conda with CUDA 11.7
conda install -c dglteam dgl-cuda11.7

# Using pip with CUDA 11.7
pip install dgl-cuda11.7
```

After installation, you can verify the setup and select the backend:

```python
import dgl
print(dgl.__version__)  # Check version
```

For a quick introduction to DGL's core concepts, see the Blitz tutorial available in the documentation.

Sources: [README.md:42-43](), [docs/source/install/index.rst:22-26]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [NEWS.md](NEWS.md)
- [README.md](README.md)
- [cmake/modules/CUDA.cmake](cmake/modules/CUDA.cmake)
- [cmake/util/FindCUDA.cmake](cmake/util/FindCUDA.cmake)
- [conda/dgl/README.md](conda/dgl/README.md)
- [conda/dgl/bld.bat](conda/dgl/bld.bat)
- [conda/dgl/build.sh](conda/dgl/build.sh)
- [conda/dgl/conda_build_config.yaml](conda/dgl/conda_build_config.yaml)
- [conda/dgl/meta.yaml](conda/dgl/meta.yaml)
- [conda/dgl/run_test.bat](conda/dgl/run_test.bat)
- [conda/dgl/run_test.sh](conda/dgl/run_test.sh)
- [dgl_sparse/build.bat](dgl_sparse/build.bat)
- [docs/.gitignore](docs/.gitignore)
- [docs/source/api/python/index.rst](docs/source/api/python/index.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install/index.rst](docs/source/install/index.rst)
- [examples/pytorch/sgc/README.md](examples/pytorch/sgc/README.md)
- [graphbolt/CMakeLists.txt](graphbolt/CMakeLists.txt)
- [graphbolt/build.sh](graphbolt/build.sh)
- [graphbolt/include/graphbolt/async.h](graphbolt/include/graphbolt/async.h)
- [graphbolt/src/cnumpy.cc](graphbolt/src/cnumpy.cc)
- [graphbolt/src/cnumpy.h](graphbolt/src/cnumpy.h)
- [graphbolt/src/io_uring.cc](graphbolt/src/io_uring.cc)
- [graphbolt/src/io_uring.h](graphbolt/src/io_uring.h)
- [include/dgl/runtime/c_runtime_api.h](include/dgl/runtime/c_runtime_api.h)
- [python/dgl/_ffi/libinfo.py](python/dgl/_ffi/libinfo.py)
- [python/setup.py](python/setup.py)
- [python/update_version.py](python/update_version.py)
- [script/create_dev_conda_env.sh](script/create_dev_conda_env.sh)
- [script/dgl_dev.yml.template](script/dgl_dev.yml.template)
- [src/array/check.h](src/array/check.h)
- [src/random/random.cc](src/random/random.cc)
- [src/runtime/cuda/cuda_common.h](src/runtime/cuda/cuda_common.h)
- [tests/lint/pylintrc](tests/lint/pylintrc)
- [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py)
- [tutorials/models/1_gnn/README.txt](tutorials/models/1_gnn/README.txt)
- [tutorials/models/2_small_graph/README.txt](tutorials/models/2_small_graph/README.txt)
- [tutorials/models/3_generative_model/README.txt](tutorials/models/3_generative_model/README.txt)
- [tutorials/models/4_old_wines/7_transformer.py](tutorials/models/4_old_wines/7_transformer.py)
- [tutorials/models/4_old_wines/README.txt](tutorials/models/4_old_wines/README.txt)
- [tutorials/models/README.txt](tutorials/models/README.txt)

</details>



This document provides detailed instructions for installing DGL (Deep Graph Library) on various platforms. DGL is a Python package built for easy implementation of graph neural network models. For information about using DGL after installation, see [Overview](#1).

## System Requirements

Before installing DGL, ensure your system meets the following requirements:

| Requirement | Supported Versions/Platforms |
|-------------|------------------------------|
| Operating System | Ubuntu 20.04+, CentOS 8+, RHEL 8+, macOS X, Windows 10 |
| Python | 3.7, 3.8, 3.9, 3.10, 3.11, 3.12 |
| Backend | PyTorch, MXNet, or TensorFlow |

**Note**: Windows users will need to install [Visual C++ 2015 Redistributable](https://www.microsoft.com/en-us/download/details.aspx?id=48145).

Sources: [docs/source/install/index.rst:5-16](). [conda/dgl/conda_build_config.yaml]().

## Installation Methods Overview

There are several ways to install DGL. The recommended approach depends on your use case:

```mermaid
flowchart TD
    Start["Install DGL"]
    
    Start --> InstallMethod["Choose Installation Method"]
    
    InstallMethod --> PreBuilt["Pre-built Packages"]
    InstallMethod --> SourceBuild["Build from Source"]
    
    PreBuilt --> Conda["conda install -c dglteam dgl"]
    PreBuilt --> Pip["pip install dgl"]
    
    SourceBuild --> Clone["git clone --recurse-submodules
    https://github.com/dmlc/dgl.git"]
    Clone --> BuildScript["Build Script
    script/build_dgl.sh"]
    BuildScript --> CPUBuild["CPU Build
    script/build_dgl.sh -c"]
    BuildScript --> GPUBuild["GPU Build
    script/build_dgl.sh -g"]
    
    CPUBuild --> PythonSetup["Python Setup
    python/setup.py install"]
    GPUBuild --> PythonSetup
    
    Conda --> BackendSetup["Backend Setup"]
    Pip --> BackendSetup
    PythonSetup --> BackendSetup
    
    BackendSetup --> PyTorch["PyTorch Backend"]
    BackendSetup --> MXNet["MXNet Backend"]
    BackendSetup --> TensorFlow["TensorFlow Backend"]
```

Sources: [README.md:40-43](), [docs/source/install/index.rst:22-26]().

## Installing via Package Managers

### Conda Installation

To install DGL using conda (recommended):

```bash
# CPU-only version
conda install -c dglteam dgl

# CUDA version
conda install -c dglteam dgl-cuda[version]
```

Replace `[version]` with your CUDA version (e.g., 11.8, 12.1).

### Pip Installation

To install DGL using pip:

```bash
# CPU-only version
pip install dgl

# CUDA version
pip install dgl-cuda[version]
```

Replace `[version]` with your CUDA version (e.g., 118, 121).

Sources: [docs/source/install/index.rst:22-26](), [README.md:40-43]().

## Building from Source

Building DGL from source gives you more control over the installation options and is recommended for development or when you need specific configurations.

### Getting the Source Code

First, clone the repository with all submodules:

```bash
git clone --recurse-submodules https://github.com/dmlc/dgl.git
```

If you've already cloned the repository without submodules:

```bash
cd dgl
git submodule update --init --recursive
```

Sources: [docs/source/install/index.rst:36-46]().

### Linux Installation

1. Install dependencies:

```bash
# For Debian/Ubuntu
sudo apt-get update
sudo apt-get install -y build-essential python3-dev make cmake

# For Fedora/RHEL/CentOS
sudo yum install -y gcc-c++ python3-devel make cmake
```

2. Create a development environment (optional but recommended):

```bash
# For CPU development:
bash script/create_dev_conda_env.sh -c

# For GPU development (specify CUDA version, e.g., 11.8):
bash script/create_dev_conda_env.sh -g 11.8
```

3. Build the shared library:

```bash
# For CPU-only build:
bash script/build_dgl.sh -c

# For GPU build:
bash script/build_dgl.sh -g
```

4. Install the Python binding:

```bash
cd python
python setup.py install

# Build Cython extension
python setup.py build_ext --inplace
```

Sources: [docs/source/install/index.rst:48-110](), [script/create_dev_conda_env.sh]().

### macOS Installation

On macOS, you need to install build tools like clang, GNU Make, and cmake first:

1. Install Command Line Tools:

```bash
xcode-select --install
```

2. Install cmake (via Homebrew):

```bash
brew install cmake
```

3. Build DGL:

```bash
mkdir build
cd build
cmake -DUSE_OPENMP=off -DUSE_LIBXSMM=OFF ..
make -j4
cd ../python
python setup.py install
python setup.py build_ext --inplace
```

Sources: [docs/source/install/index.rst:111-144]().

### Windows Installation

On Windows, you need MS Build Tools and CMake:

1. Open VS2019 x64 Native tools command prompt.

2. For CPU-only build:

```bash
MD build
CD build
cmake -DCMAKE_CXX_FLAGS="/DDGL_EXPORTS" -DCMAKE_CONFIGURATION_TYPES="Release" -DDMLC_FORCE_SHARED_CRT=ON .. -G "Visual Studio 16 2019"
msbuild dgl.sln /m
CD ..\python
python setup.py install
```

3. For CUDA build:

```bash
MD build
CD build
cmake -DCMAKE_CXX_FLAGS="/DDGL_EXPORTS" -DCMAKE_CONFIGURATION_TYPES="Release" -DDMLC_FORCE_SHARED_CRT=ON -DUSE_CUDA=ON .. -G "Visual Studio 16 2019"
msbuild dgl.sln /m
CD ..\python
python setup.py install
```

Sources: [docs/source/install/index.rst:146-170]().

## DGL Build System

The DGL build system integrates several components and provides configuration options:

```mermaid
flowchart TD
    CMake["CMake Configuration
    CMakeLists.txt"]
    
    CMake --> BuildOptions["Build Options"]
    
    BuildOptions --> CUDA["USE_CUDA
    Build with CUDA support"]
    BuildOptions --> OpenMP["USE_OPENMP
    Build with OpenMP"]
    BuildOptions --> Sparse["BUILD_SPARSE
    Build sparse library"]
    BuildOptions --> GraphBolt["BUILD_GRAPHBOLT
    Build GraphBolt library"]
    BuildOptions --> Torch["BUILD_TORCH
    Build PyTorch plugin"]
    
    CMake --> Dependencies["Dependencies"]
    Dependencies --> DMLC["DMLC Core
    third_party/dmlc-core"]
    Dependencies --> DLPack["DLPack
    third_party/dlpack"]
    Dependencies --> METIS["METIS
    third_party/METIS"]
    
    CMake --> Outputs["Build Outputs"]
    Outputs --> CoreLib["libdgl.so/dgl.dll
    Core DGL library"]
    Outputs --> TensorAdapter["Tensor Adapters
    tensoradapter/"]
    Outputs --> SparseLIB["DGL Sparse
    dgl_sparse/"]
    Outputs --> GraphBoltLIB["GraphBolt
    graphbolt/"]
```

Sources: [CMakeLists.txt:16-100](), [.gitmodules]().

## Configuring Backends

DGL supports multiple backends: PyTorch, MXNet, and TensorFlow. By default, PyTorch is used if available.

### Setting the Backend

You can set the backend in two ways:

1. Using environment variable:
   ```bash
   # Run command with specific backend
   DGLBACKEND=pytorch python your_script.py
   
   # Or set it globally in your shell
   export DGLBACKEND=pytorch
   ```

2. Using the config file:
   ```bash
   # Set default backend
   python -m dgl.backend.set_default_backend pytorch
   ```

### Backend Requirements

| Backend | Minimum Version | Notes |
|---------|-----------------|-------|
| PyTorch | 1.12.0 | Default and most widely used backend |
| MXNet | 1.6 | For large graphs, build MXNet with `USE_INT64_TENSOR_SIZE=1` |
| TensorFlow | 2.3.0 | DGL will set `TF_FORCE_GPU_ALLOW_GROWTH` to `true` |

Sources: [docs/source/install/index.rst:174-219]().

## Build Options and Components

The DGL build system provides several important options that can be configured during build:

| Option | Description | Default |
|--------|-------------|---------|
| USE_CUDA | Build with CUDA support | OFF |
| USE_OPENMP | Build with OpenMP for multi-threading | ON |
| BUILD_SPARSE | Build DGL sparse library | ON |
| BUILD_GRAPHBOLT | Build GraphBolt library for high-performance graph sampling | ON |
| BUILD_TORCH | Build the PyTorch plugin | ON |
| USE_LIBXSMM | Build with LIBXSMM library optimization | ON |

You can enable or disable these options when running CMake:

```bash
# Example: Build without CUDA but with OpenMP
mkdir build
cd build
cmake -DUSE_CUDA=OFF -DUSE_OPENMP=ON ..
```

Sources: [CMakeLists.txt:16-100](), [graphbolt/CMakeLists.txt:1-166]().

## Verifying Installation

After installation, you can verify that DGL is working correctly:

```python
import dgl
print(dgl.__version__)  # Should print the installed version

# Create a simple graph
g = dgl.graph(([0, 1], [1, 2]))
print(g)
```

Sources: [python/dgl/_ffi/libinfo.py:104-108]().

## Troubleshooting

### Common Issues

1. **Missing dependencies**: Ensure you have all required dependencies installed.
   
2. **CUDA issues**: For GPU builds, make sure your CUDA toolkit is properly installed and matches the version you're building for.
   
3. **Backend conflicts**: If you have multiple backend frameworks installed, be explicit about which one to use.

4. **Build errors**: Check that you have the necessary compilers and build tools installed for your platform.

5. **Library not found**: If you encounter "Library not found" errors when importing DGL, check the library paths with:
   ```python
   import dgl
   print(dgl._ffi.libinfo.find_lib_path())
   ```

Sources: [python/dgl/_ffi/libinfo.py:9-101]().

## Docker Images

NVIDIA NGC provides GPU-enabled DGL docker containers for both x86 and ARM-based Linux systems:

```bash
# Pull the latest DGL container
docker pull nvcr.io/nvidia/dgl:latest
```

Sources: [README.md:40-46]().

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [cmake/modules/CUDA.cmake](cmake/modules/CUDA.cmake)
- [cmake/util/FindCUDA.cmake](cmake/util/FindCUDA.cmake)
- [docs/.gitignore](docs/.gitignore)
- [docs/source/api/python/index.rst](docs/source/api/python/index.rst)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install/index.rst](docs/source/install/index.rst)
- [examples/pytorch/sgc/README.md](examples/pytorch/sgc/README.md)
- [graphbolt/CMakeLists.txt](graphbolt/CMakeLists.txt)
- [graphbolt/build.sh](graphbolt/build.sh)
- [graphbolt/include/graphbolt/async.h](graphbolt/include/graphbolt/async.h)
- [graphbolt/src/cnumpy.cc](graphbolt/src/cnumpy.cc)
- [graphbolt/src/cnumpy.h](graphbolt/src/cnumpy.h)
- [graphbolt/src/io_uring.cc](graphbolt/src/io_uring.cc)
- [graphbolt/src/io_uring.h](graphbolt/src/io_uring.h)
- [src/array/check.h](src/array/check.h)
- [src/random/random.cc](src/random/random.cc)
- [src/runtime/cuda/cuda_common.h](src/runtime/cuda/cuda_common.h)
- [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py)
- [tutorials/models/1_gnn/README.txt](tutorials/models/1_gnn/README.txt)
- [tutorials/models/2_small_graph/README.txt](tutorials/models/2_small_graph/README.txt)
- [tutorials/models/3_generative_model/README.txt](tutorials/models/3_generative_model/README.txt)
- [tutorials/models/4_old_wines/7_transformer.py](tutorials/models/4_old_wines/7_transformer.py)
- [tutorials/models/4_old_wines/README.txt](tutorials/models/4_old_wines/README.txt)
- [tutorials/models/README.txt](tutorials/models/README.txt)

</details>



This document provides a high-level overview of Deep Graph Library (DGL)'s architecture, explaining the main components and how they interact. For installation instructions, refer to [Installation](#1.1).

## Purpose and Scope

DGL is an easy-to-use, high-performance Python package designed for deep learning on graphs. It provides a versatile graph data structure and associated operations for implementing Graph Neural Networks (GNNs), with key features including:

- A graph object that can reside on either CPU or GPU with efficient message-passing primitives
- High-performance sampling and data loading for large-scale graphs
- Distributed training capabilities for handling very large graphs
- Neural network modules implementing popular GNN models
- Framework-agnostic design allowing use with PyTorch, Apache MXNet, or TensorFlow

Sources: [README.md:14-20](), [README.md:24-26]()

## High-Level Architecture

DGL's architecture is organized into several key subsystems that work together to provide efficient graph-based machine learning capabilities.

```mermaid
flowchart TB
    subgraph "Runtime System"
        Backend["Backend System\n(PyTorch/MXNet/TensorFlow)"]
        Runtime["DGL Runtime\n(Memory, Device, Dispatch)"]
        Array["Array Operations"]
    end

    subgraph "Core Graph System"
        DGLGraph["DGLGraph\n(Core Data Structure)"]
        HeteroGraph["Heterogeneous Graph Support"]
        Transform["Graph Transformations"]
        Sampling["Graph Sampling"]
    end

    subgraph "Training Systems"
        GraphBolt["GraphBolt\n(Fast Sampling & Data Loading)"]
        DataLoader["DGL DataLoader"]
        DistTraining["Distributed Training"]
    end

    subgraph "Neural Network Modules"
        GNNLayers["GNN Layers"]
        Models["Pre-built Models"]
    end

    Runtime --> Backend
    Array --> Runtime
    
    DGLGraph --> Runtime
    DGLGraph --> Array
    HeteroGraph --> DGLGraph
    Transform --> DGLGraph
    Sampling --> DGLGraph
    
    GraphBolt --> Sampling
    GraphBolt --> DGLGraph
    DataLoader --> DGLGraph
    DistTraining --> DGLGraph
    
    GNNLayers --> DGLGraph
    Models --> GNNLayers
```

The architecture consists of four main layers:

1. **Runtime System**: Handles the interaction with different deep learning frameworks, memory management, and device placement
2. **Core Graph System**: Provides the fundamental graph data structures and operations 
3. **Training Systems**: Offers efficient data loading and distributed training capabilities
4. **Neural Network Modules**: Implements GNN layers and models

Sources: [README.md:16-18](), [CMakeLists.txt:46-80](), [CMakeLists.txt:86-108]()

## Core Components

### DGLGraph

DGLGraph is the central data structure in DGL, representing graphs with node and edge features.

```mermaid
classDiagram
    class DGLGraph {
        +context: DGLContext
        +num_nodes(): int
        +num_edges(): int
        +add_nodes()
        +add_edges()
        +ndata: Dict~str, Tensor~
        +edata: Dict~str, Tensor~
        +send_and_recv()
        +update_all()
    }

    class HeteroGraph {
        +metagraph
        +get_relation_graphs()
    }

    class Framework {
        +tensor_type
        +sparse_matrix
        +backward()
    }

    DGLGraph <|-- HeteroGraph
    DGLGraph --> Framework
```

Key features of DGLGraph:
- Supports both homogeneous and heterogeneous graphs
- Stores node and edge features as tensors
- Provides message-passing primitives for implementing GNNs
- Can be seamlessly used with different deep learning frameworks

Sources: [README.md:24-26](), [CMakeLists.txt:194-199](), [src/array/check.h:19-56]()

### GraphBolt

GraphBolt is DGL's high-performance system for efficient graph sampling and data loading, critical for training GNNs on large graphs.

```mermaid
flowchart TB
    subgraph "GraphBolt System"
        SamplingGraph["FusedCSCSamplingGraph\n(Optimized Graph Structure)"]
        NSampler["NeighborSampler\n(Efficient Graph Sampling)"]
        FFetcher["FeatureFetcher\n(Feature Management)"]
        MBatch["MiniBatch\n(Data Organization)"]
        DiskFeature["DiskBasedFeature\n(Disk-based Feature Storage)"]
        DataLoader["DataLoader\n(Data Loading Pipeline)"]
        
        SamplingGraph --> NSampler
        NSampler --> MBatch
        FFetcher --> MBatch
        DiskFeature --> FFetcher
        MBatch --> DataLoader
    end
    
    subgraph "Performance Optimizations"
        GPUCache["GPU Embedding Cache"]
        UVA["Unified Virtual Addressing"]
        IOUring["io_uring for Async I/O"]
        Async["Asynchronous Operations"]
    end
    
    NSampler --> GPUCache
    NSampler --> UVA
    FFetcher --> UVA
    FFetcher --> IOUring
    DiskFeature --> IOUring
    DataLoader --> Async
```

Key components of GraphBolt:
- **FusedCSCSamplingGraph**: Optimized graph structure for fast neighbor sampling
- **NeighborSampler**: Efficiently samples neighborhoods from large graphs
- **FeatureFetcher**: Manages feature loading with caching capabilities
- **DiskBasedFeature**: Enables efficient loading of features from disk storage
- **MiniBatch**: Organizes sampled data for training
- **DataLoader**: Provides a pipeline for loading batches of data

GraphBolt uses several performance optimizations:
- GPU embedding cache for fast feature access
- Unified Virtual Addressing (UVA) for seamless CPU-GPU memory access
- Linux's io_uring for asynchronous I/O operations
- Parallel and asynchronous execution

Sources: [graphbolt/CMakeLists.txt:1-167](), [graphbolt/src/cnumpy.cc:1-320](), [graphbolt/src/cnumpy.h:1-228](), [graphbolt/include/graphbolt/async.h:1-346](), [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py:1-192]()

### Distributed Processing

DGL provides a distributed computing framework for processing graphs that are too large to fit on a single machine.

```mermaid
flowchart TB
    subgraph "Distributed Processing"
        Partition["Graph Partitioning\n(partition_graph)"]
        DistGraph["DistGraph\n(Distributed Graph View)"]
        KVStore["KVStore\n(Distributed Key-Value Store)"]
        RPC["RPC\n(Remote Procedure Calls)"]
        Services["Distributed Graph Services"]
    end
    
    subgraph "Data Management"
        DistTensor["DistTensor\n(Distributed Features)"]
        SharedMem["Shared Memory"]
    end
    
    Partition --> DistGraph
    DistGraph --> KVStore
    DistGraph --> RPC
    KVStore --> RPC
    RPC --> Services
    
    KVStore --> DistTensor
    DistGraph --> SharedMem
```

Key components of distributed processing:
- **Graph Partitioning**: Divides large graphs across multiple machines
- **DistGraph**: Provides a unified view of the distributed graph
- **KVStore**: Manages distributed key-value storage for graph data
- **RPC**: Enables communication between distributed components
- **Distributed Services**: Includes distributed sampling and subgraph extraction

Sources: [CMakeLists.txt:214-219](), [README.md:38-39]()

### Neural Network Modules

DGL provides a comprehensive set of neural network modules for building graph neural networks.

```mermaid
flowchart TB
    subgraph "Neural Network Modules"
        Conv["Convolution Layers\n(GraphConv, GATConv, etc.)"]
        Pool["Pooling Layers\n(GlobalAttentionPooling, etc.)"]
        Utils["Utilities\n(Sequential, etc.)"]
        Expl["Explainers\n(GNNExplainer, etc.)"]
        GT["Graph Transformers\n(GraphormerLayer, etc.)"]
    end
    
    subgraph "Backend-specific Implementations"
        PyTorch["PyTorch NN Modules"]
        MXNet["MXNet NN Modules"]
        TF["TensorFlow NN Modules"]
    end
    
    Conv --> PyTorch
    Conv --> MXNet
    Conv --> TF
    
    Pool --> PyTorch
    Pool --> MXNet
    Pool --> TF
    
    Utils --> PyTorch
    Utils --> MXNet
    Utils --> TF
    
    Expl --> PyTorch
    GT --> PyTorch
```

Key neural network modules:
- **Convolution Layers**: Implement various graph convolution operations
- **Pooling Layers**: Aggregate node features to graph-level representations
- **Utilities**: Provide helper functions and classes for building GNNs
- **Explainers**: Help interpret GNN predictions
- **Graph Transformers**: Implement transformer-based architectures for graphs

Sources: [tutorials/models/4_old_wines/7_transformer.py:1-293](), [tutorials/models/1_gnn/README.txt:1-38](), [examples/pytorch/sgc/README.md:1-41]()

## Backend System

DGL supports multiple deep learning frameworks as backends, allowing users to choose their preferred framework.

```mermaid
flowchart TB
    subgraph "DGL Core" 
        DGLArray["DGL Array System"]
        DGLGraph["DGLGraph"]
        DGLNN["DGL NN Modules"]
    end
    
    subgraph "Backend Interface"
        Backend["Backend Manager"]
        TensorAdapter["Tensor Adapter"]
    end
    
    subgraph "Deep Learning Frameworks"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    DGLArray --> Backend
    DGLGraph --> DGLArray
    DGLNN --> DGLGraph
    
    Backend --> TensorAdapter
    TensorAdapter --> PyTorch
    TensorAdapter --> MXNet
    TensorAdapter --> TensorFlow
```

Key aspects of the backend system:
- **Backend Manager**: Controls which backend is active
- **Tensor Adapter**: Provides a uniform interface to different tensor implementations
- **Framework Support**: Handles the specifics of each supported framework

The backend can be selected in several ways:
1. Environment variable: `DGLBACKEND=[BACKEND]`
2. Configuration file: `~/.dgl/config.json`
3. Python API: `dgl.backend.set_default_backend`

Sources: [docs/source/install/index.rst:173-219](), [CMakeLists.txt:403-440]()

## Data Flow in DGL

The following diagram illustrates how data flows through DGL during the training of a graph neural network.

```mermaid
flowchart TD
    subgraph "Input" 
        Dataset["Dataset"]
        Graph["Graph Structure"]
        Features["Node/Edge Features"]
    end
    
    subgraph "Processing"
        Sampling["Sampling\n(NeighborSampler)"]
        Feature["Feature Fetching"]
        Batch["Mini-Batch Creation"]
    end
    
    subgraph "GNN"
        MessagePassing["Message Passing\n(send_and_recv)"]
        Aggregation["Aggregation\n(update_all)"]
        Layers["GNN Layers"]
    end
    
    subgraph "Output"
        Embeddings["Node/Edge Embeddings"]
        Prediction["Predictions"]
    end
    
    Dataset --> Graph
    Dataset --> Features
    
    Graph --> Sampling
    Features --> Feature
    
    Sampling --> Batch
    Feature --> Batch
    
    Batch --> Layers
    Layers --> MessagePassing
    MessagePassing --> Aggregation
    Aggregation --> Layers
    
    Layers --> Embeddings
    Embeddings --> Prediction
```

The data flow consists of these main steps:
1. **Input**: Graph data and features are loaded from a dataset
2. **Processing**: The graph is sampled, and features are fetched to create mini-batches
3. **GNN**: Mini-batches are processed through GNN layers via message passing and aggregation
4. **Output**: Node/edge embeddings are produced and used for downstream predictions

This architecture enables efficient training on large graphs by:
- Processing only necessary subgraphs in each mini-batch
- Optimizing memory usage with graph sampling
- Accelerating computation with GPU support
- Enabling distributed processing for very large graphs

Sources: [src/random/random.cc:1-61](), [src/runtime/cuda/cuda_common.h:1-260](), [README.md:38-39]()

## Build System and Extensions

DGL uses CMake as its build system with various configuration options.

```mermaid
flowchart TB
    subgraph "Build System"
        CMake["CMake Configuration"]
        BuildTypes["Build Types\n(dev, dogfood, release)"]
        Features["Feature Options"]
    end
    
    subgraph "Core Library"
        DGL["libdgl"]
        CUDA["CUDA Support"]
    end
    
    subgraph "Components"
        GraphBolt["GraphBolt"]
        Sparse["DGL Sparse"]
        Torch["PyTorch Integration"]
    end
    
    subgraph "Dependencies"
        External["External Libraries\n(DMLC, DLPACK, etc.)"]
        ThirdParty["Third-party Libraries\n(METIS, LIBXSMM, etc.)"]
    end
    
    CMake --> BuildTypes
    CMake --> Features
    
    Features --> DGL
    Features --> CUDA
    Features --> GraphBolt
    Features --> Sparse
    Features --> Torch
    
    External --> DGL
    ThirdParty --> DGL
```

Build system key points:
- **Build Types**: Different build configurations for development, testing, and release
- **Feature Options**: Configurable features like CUDA support, GraphBolt, DGL Sparse
- **Components**: Modular components that can be built separately
- **Dependencies**: External and third-party libraries integrated with DGL

Sources: [CMakeLists.txt:1-45](), [CMakeLists.txt:127-157](), [.gitmodules:1-40](), [cmake/modules/CUDA.cmake:1-252](), [cmake/util/FindCUDA.cmake:1-67]()

## Conclusion

DGL's architecture is designed for flexibility, performance, and scalability in graph-based deep learning. The modular design allows users to work with their preferred deep learning framework while providing high-performance primitives for GNN implementation.

Key architectural strengths include:
- Flexible graph data structures supporting both homogeneous and heterogeneous graphs
- High-performance sampling and data loading through the GraphBolt subsystem
- Distributed processing capabilities for scaling to very large graphs
- Comprehensive neural network modules implementing common GNN models
- Multiple backend support allowing integration with various deep learning frameworks

This architecture enables DGL to support a wide range of graph learning tasks, from small graphs that fit in memory to massive graphs requiring distributed processing.

Sources: [README.md:12-56](), [docs/source/index.rst:81-86]()

---

# Page: Core DGL Systems

# Core DGL Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dgl/base_heterograph.h](include/dgl/base_heterograph.h)
- [python/dgl/__init__.py](python/dgl/__init__.py)
- [python/dgl/convert.py](python/dgl/convert.py)
- [python/dgl/frame.py](python/dgl/frame.py)
- [python/dgl/function/base.py](python/dgl/function/base.py)
- [python/dgl/function/message.py](python/dgl/function/message.py)
- [python/dgl/function/reducer.py](python/dgl/function/reducer.py)
- [python/dgl/heterograph.py](python/dgl/heterograph.py)
- [python/dgl/heterograph_index.py](python/dgl/heterograph_index.py)
- [python/dgl/init.py](python/dgl/init.py)
- [python/dgl/ndarray.py](python/dgl/ndarray.py)
- [python/dgl/subgraph.py](python/dgl/subgraph.py)
- [src/graph/heterograph.cc](src/graph/heterograph.cc)
- [src/graph/heterograph.h](src/graph/heterograph.h)
- [src/graph/heterograph_capi.cc](src/graph/heterograph_capi.cc)
- [src/graph/pickle.cc](src/graph/pickle.cc)
- [src/graph/subgraph.cc](src/graph/subgraph.cc)
- [src/graph/unit_graph.cc](src/graph/unit_graph.cc)
- [src/graph/unit_graph.h](src/graph/unit_graph.h)

</details>



This page provides an overview of the core systems that make up the Deep Graph Library (DGL) framework. It describes the fundamental data structures, operations, and implementation details that provide the foundation for DGL's functionality. This document focuses on the internal architecture rather than usage patterns. For information about using DGL's neural networks modules, see [Neural Network Modules](#5), and for information about distributed processing, see [Distributed Processing](#4).

## Key Concepts and Architecture

DGL is built around a central graph data structure (`DGLGraph`) that handles both homogeneous and heterogeneous graphs with efficient storage and computation. The core systems implement essential graph operations, feature storage, and primitives for building graph neural networks.

```mermaid
flowchart TB
    subgraph "DGL Core Components"
        DGLGraph["DGLGraph
        (Primary User Interface)"]
        GraphIndex["HeteroGraphIndex 
        (Internal Graph Storage)"]
        Frame["Frame 
        (Feature Storage)"]
        Operations["Graph Operations
        (Subgraph, Transform)"]
        Messaging["Message Passing
        (Message, Reduce)"]

        DGLGraph --> GraphIndex
        DGLGraph --> Frame
        DGLGraph --> Operations
        Operations --> GraphIndex
        Messaging --> DGLGraph
    end
    
    subgraph "External APIs"
        Creation["Graph Creation
        (graph(), heterograph())"]
        Backend["Backend Interface
        (PyTorch, TensorFlow, MXNet)"]
        
        Creation --> DGLGraph
        DGLGraph --> Backend
    end
```

Sources: [python/dgl/heterograph.py](python/dgl/heterograph.py), [python/dgl/convert.py](python/dgl/convert.py), [python/dgl/frame.py](python/dgl/frame.py)

## Graph Representation System

DGL uses a sophisticated system to represent graph data efficiently. It handles both homogeneous and heterogeneous graphs through a layered architecture that separates the user-facing API from the internal storage formats.

### DGLGraph

`DGLGraph` is the primary class for storing graph structure and node/edge feature data. It provides a user-friendly interface to perform graph operations and access features.

```mermaid
classDiagram
    class DGLGraph {
        +_graph: HeteroGraphIndex
        +_node_frames: List[Frame]
        +_edge_frames: List[Frame]
        +_ntypes: List[str]
        +_etypes: List[str]
        +add_nodes(num, data, ntype)
        +add_edges(u, v, data, etype)
        +remove_nodes(nids, ntype)
        +remove_edges(eids, etype)
        +nodes(ntype)
        +edges(form, order, etype)
        +in_degrees(v, etype)
        +out_degrees(u, etype)
    }
    
    class HeteroGraphIndex {
        +metagraph: GraphIndex
        +relation_graphs: List[UnitGraph]
        +num_nodes(ntype)
        +num_edges(etype)
        +find_edges(etype, eids)
        +in_edges(etype, vid)
        +out_edges(etype, vid)
    }
    
    class Frame {
        +_columns: Dict[str, Column]
        +_num_rows: int
        +add_column(name, scheme, ctx)
        +update_column(name, data)
        +add_rows(num_rows)
    }
    
    DGLGraph --> HeteroGraphIndex : contains
    DGLGraph --> Frame : contains
```

Sources: [python/dgl/heterograph.py:40-211](python/dgl/heterograph.py), [python/dgl/heterograph_index.py:19-85](python/dgl/heterograph_index.py)

### Graph Storage Formats

DGL uses different sparse matrix formats to efficiently store graph structure:

```mermaid
flowchart LR
    HGraph["HeteroGraph"] --> COO["COO Format
    (Edge List)
    row, col arrays"]
    
    HGraph --> CSR["CSR Format
    (Compressed Sparse Row)
    indptr, indices arrays"]
    
    HGraph --> CSC["CSC Format
    (Compressed Sparse Column)
    indptr, indices arrays"]
    
    subgraph "Usage Patterns"
        COO --> |"Efficient for"| EdgeOps["Edge Operations
        Finding Edges"]
        
        CSR --> |"Efficient for"| OutOps["Outgoing Operations
        Neighbor Sampling
        Message Passing"]
        
        CSC --> |"Efficient for"| InOps["Incoming Operations
        Aggregation"]
    end
```

Sources: [src/graph/unit_graph.cc:58-451](src/graph/unit_graph.cc), [src/graph/unit_graph.h:41-213](src/graph/unit_graph.h)

DGL automatically maintains multiple formats and chooses the most efficient one for each operation.

## Feature System

DGL uses a columnar storage system for efficient feature management in graph neural networks.

### Frame and Column

```mermaid
classDiagram
    class Frame {
        +_columns: Dict[str, Column]
        +_num_rows: int
        +_initializers: Dict
        +add_column(name, scheme, ctx)
        +update_column(name, data)
        +add_rows(num_rows)
    }
    
    class Column {
        +storage: Tensor
        +scheme: Scheme
        +index: Tensor
        +data
        +update(rowids, feats)
        +extend(feats)
    }
    
    class Scheme {
        +shape: tuple
        +dtype: DataType
    }
    
    Frame --> Column : contains
    Column --> Scheme : has
```

Sources: [python/dgl/frame.py:125-150](python/dgl/frame.py), [python/dgl/frame.py:167-270](python/dgl/frame.py), [python/dgl/frame.py:571-710](python/dgl/frame.py)

The feature system provides:
- Lazy copying - only copies when needed
- Efficient slicing - for subgraph creation
- Device movement - manages data transfer between CPU and GPU
- Automatic type conversion
- Feature initialization for new nodes/edges

## Graph Creation System

DGL provides several functions to create graphs from different data formats:

```mermaid
flowchart TD
    subgraph "Homogeneous Graphs"
        graph["graph(data, num_nodes, idtype, device)"] --> DGLGraph
        fromScipy["from_scipy(sparse_mat)"] --> DGLGraph
        fromNetworkX["from_networkx(nx_graph)"] --> DGLGraph
    end
    
    subgraph "Heterogeneous Graphs"
        heterograph["heterograph(data_dict, num_nodes_dict)"] --> DGLGraph
        createBlock["create_block(data_dict, num_src, num_dst)"] --> DGLBlock
    end
    
    subgraph "Input Formats"
        EdgeTuples["Edge Tuples
        (u, v)"]
        COOFormat["COO Format
        ('coo', (u, v))"]
        CSRFormat["CSR Format
        ('csr', (indptr, indices, data))"]
        CSCFormat["CSC Format
        ('csc', (indptr, indices, data))"]
        
        EdgeTuples --> graph
        COOFormat --> graph
        CSRFormat --> graph
        CSCFormat --> graph
        
        TypedEdges["Dict of Typed Edges
        {(src_type, edge_type, dst_type): edges}"] --> heterograph
    end
    
    class DGLGraph["DGLGraph"];
    class DGLBlock["DGLBlock"];
```

Sources: [python/dgl/convert.py:32-185](python/dgl/convert.py), [python/dgl/convert.py:208-313](python/dgl/convert.py), [python/dgl/convert.py:389-516](python/dgl/convert.py)

The graph creation system handles:
- Automatic format inference
- Datatype conversion
- Context (device) placement
- Memory optimization - sharing when possible
- Format selection for optimal performance

## Graph Operations

DGL provides a rich set of operations to manipulate and transform graphs.

### Subgraph Extraction

```mermaid
flowchart LR
    subgraph "Node-Centric"
        NodeSubgraph["node_subgraph(nodes)"]
        InSubgraph["in_subgraph(nodes)"]
        OutSubgraph["out_subgraph(nodes)"]
    end
    
    subgraph "Edge-Centric"
        EdgeSubgraph["edge_subgraph(edges)"]
    end
    
    subgraph "Type-Centric"
        NodeTypeSubgraph["node_type_subgraph(ntypes)"]
        EdgeTypeSubgraph["edge_type_subgraph(etypes)"]
    end
    
    DGLGraph --> NodeSubgraph --> |"returns"| SubGraph["Subgraph with Preserved Features"]
    DGLGraph --> EdgeSubgraph --> |"returns"| SubGraph
    DGLGraph --> InSubgraph --> |"returns"| SubGraph
    DGLGraph --> OutSubgraph --> |"returns"| SubGraph
    DGLGraph --> NodeTypeSubgraph --> |"returns"| SubGraph
    DGLGraph --> EdgeTypeSubgraph --> |"returns"| SubGraph
```

Sources: [python/dgl/subgraph.py:26-173](python/dgl/subgraph.py), [python/dgl/subgraph.py:180-305](python/dgl/subgraph.py), [python/dgl/subgraph.py:342-473](python/dgl/subgraph.py)

### Mutation Operations

DGL supports modifying graph structure through various mutation operations:

| Operation | Function | Description |
|-----------|----------|-------------|
| Add Nodes | `add_nodes(num, data, ntype)` | Add new nodes to the graph |
| Add Edges | `add_edges(u, v, data, etype)` | Add new edges between nodes |
| Remove Nodes | `remove_nodes(nids, ntype)` | Remove nodes and their incident edges |
| Remove Edges | `remove_edges(eids, etype)` | Remove edges from the graph |

Sources: [python/dgl/heterograph.py:283-395](python/dgl/heterograph.py), [python/dgl/heterograph.py:435-627](python/dgl/heterograph.py), [python/dgl/heterograph.py:629-763](python/dgl/heterograph.py), [python/dgl/heterograph.py:763-946](python/dgl/heterograph.py)

## Message Passing System

Message passing is the core operation in graph neural networks, and DGL provides a flexible system to implement it.

```mermaid
flowchart TD
    subgraph "Message Function"
        CopyU["copy_u(u_field, out_field)"]
        CopyE["copy_e(e_field, out_field)"]
        BinaryMsg["u_mul_e, u_add_e, etc."]
    end
    
    subgraph "Reduce Function"
        Sum["sum(msg_field, out_field)"]
        Max["max(msg_field, out_field)"]
        Mean["mean(msg_field, out_field)"]
        Min["min(msg_field, out_field)"]
    end
    
    subgraph "Message Passing"
        SendMsg["1. Send messages along edges"]
        Aggregate["2. Aggregate messages at nodes"]
        Update["3. Update node features"]
    end
    
    MessageFunction["Message Functions"] --> |"Define"| SendMsg
    ReduceFunction["Reduce Functions"] --> |"Define"| Aggregate
    
    CopyU --> MessageFunction
    CopyE --> MessageFunction
    BinaryMsg --> MessageFunction
    
    Sum --> ReduceFunction
    Max --> ReduceFunction
    Mean --> ReduceFunction
    Min --> ReduceFunction
    
    SendMsg --> Aggregate --> Update
```

Sources: [python/dgl/function/message.py:63-106](python/dgl/function/message.py), [python/dgl/function/reducer.py:37-81](python/dgl/function/reducer.py)

The message passing system is designed for:
- Efficiency with sparse graph operations
- Flexibility in defining aggregation patterns
- GPU acceleration
- Support for built-in and custom message/reduce functions

## Implementation Details

### C++ and Python Interface

DGL uses a layered architecture to separate the Python API from the C++ implementation:

```mermaid
flowchart TB
    subgraph "Python Layer"
        PyDGLGraph["DGLGraph (Python)"]
        PyHeteroGraphIndex["HeteroGraphIndex (Python)"]
    end
    
    subgraph "C++ Layer"
        CHeteroGraph["HeteroGraph (C++)"]
        CUnitGraph["UnitGraph (C++)"]
        CCOO["COO (C++)"]
        CCSR["CSR (C++)"]
    end
    
    PyDGLGraph --> PyHeteroGraphIndex
    PyHeteroGraphIndex --> CHeteroGraph
    CHeteroGraph --> CUnitGraph
    CUnitGraph --> CCOO
    CUnitGraph --> CCSR
```

Sources: [python/dgl/heterograph.py:40-60](python/dgl/heterograph.py), [python/dgl/heterograph_index.py:19-40](python/dgl/heterograph_index.py), [src/graph/heterograph.h:27-40](src/graph/heterograph.h), [src/graph/unit_graph.h:41-60](src/graph/unit_graph.h)

### Memory Management

DGL implements several memory optimization techniques:

- **Lazy computation**: Operations are deferred until results are needed
- **Memory sharing**: Tensors are shared when possible to avoid copies
- **Device management**: Data movement between CPU and GPU is minimized
- **Pinned memory**: For efficient CPU-GPU transfers
- **Sparse formats**: Different formats for different operations to optimize performance

Sources: [python/dgl/frame.py:210-270](python/dgl/frame.py), [python/dgl/ndarray.py:36-52](python/dgl/ndarray.py)

### Backend Abstraction

DGL supports multiple deep learning frameworks through a backend abstraction layer:

```mermaid
flowchart LR
    subgraph "DGL Core"
        DGLOperations["DGL Graph Operations"]
    end
    
    subgraph "Backend Layer"
        BackendInterface["Backend Interface"]
    end
    
    subgraph "Framework-Specific Implementation"
        PyTorch["PyTorch Backend"]
        TensorFlow["TensorFlow Backend"]
        MXNet["MXNet Backend"]
    end
    
    DGLOperations <--> BackendInterface
    BackendInterface <--> PyTorch
    BackendInterface <--> TensorFlow
    BackendInterface <--> MXNet
```

This abstraction allows DGL to:
- Provide consistent API across frameworks
- Optimize operations based on the specific framework
- Adapt to framework-specific features
- Maintain performance across different frameworks

## Summary

The Core DGL Systems provide a robust foundation for graph neural network computation by:

1. Implementing efficient graph data structures for both homogeneous and heterogeneous graphs
2. Providing optimized storage formats for different operations (COO, CSR, CSC)
3. Supporting feature management with a flexible Frame/Column system
4. Enabling graph operations like subgraph extraction and mutation
5. Implementing a flexible message passing system for GNN computation
6. Using a layered architecture that separates Python API from C++ implementation
7. Optimizing memory usage and supporting multiple deep learning frameworks

This architecture allows DGL to provide high performance while maintaining a user-friendly API for building graph neural networks.

---

# Page: DGLGraph

# DGLGraph

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dgl/array.h](include/dgl/array.h)
- [include/dgl/graph.h](include/dgl/graph.h)
- [include/dgl/graph_interface.h](include/dgl/graph_interface.h)
- [include/dgl/graph_op.h](include/dgl/graph_op.h)
- [include/dgl/immutable_graph.h](include/dgl/immutable_graph.h)
- [include/dgl/runtime/packed_func.h](include/dgl/runtime/packed_func.h)
- [include/dgl/sampler.h](include/dgl/sampler.h)
- [python/dgl/__init__.py](python/dgl/__init__.py)
- [python/dgl/frame.py](python/dgl/frame.py)
- [python/dgl/function/base.py](python/dgl/function/base.py)
- [python/dgl/function/message.py](python/dgl/function/message.py)
- [python/dgl/function/reducer.py](python/dgl/function/reducer.py)
- [python/dgl/graph_index.py](python/dgl/graph_index.py)
- [python/dgl/init.py](python/dgl/init.py)
- [python/dgl/ndarray.py](python/dgl/ndarray.py)
- [python/dgl/subgraph.py](python/dgl/subgraph.py)
- [src/graph/graph.cc](src/graph/graph.cc)
- [src/graph/graph_apis.cc](src/graph/graph_apis.cc)
- [src/graph/graph_op.cc](src/graph/graph_op.cc)
- [src/graph/immutable_graph.cc](src/graph/immutable_graph.cc)
- [src/graph/sampler.cc](src/graph/sampler.cc)
- [src/graph/subgraph.cc](src/graph/subgraph.cc)

</details>



DGLGraph is the core data structure in Deep Graph Library (DGL) that represents graph data for machine learning. It provides an efficient representation of graph structure along with node and edge features, supporting both homogeneous and heterogeneous graphs.

This page documents the DGLGraph class, its architecture, and key functionality. For information about heterogeneous graphs specifically, see [Heterogeneous Graphs](#2.2).

## Overview and Architecture

A DGLGraph object represents a graph with structural information (nodes and edges) and their associated features. It serves as the primary data structure for graph manipulation and graph neural network operations in DGL.

```mermaid
classDiagram
    direction TB
    
    class "DGLGraph" {
        +ndata: dict
        +edata: dict
        +add_nodes()
        +add_edges()
        +num_nodes()
        +num_edges()
        +in_edges()
        +out_edges()
        +edges()
        +subgraph()
        +edge_subgraph()
    }
    
    class "GraphIndex" {
        +add_nodes()
        +add_edges()
        +has_edges_between()
        +predecessors()
        +successors()
        +edge_id()
        +in_edges()
        +out_edges()
    }
    
    class "Frame" {
        +update_column()
        +add_rows()
        +update_row()
    }
    
    class "C++ Graph Backend" {
        Graph
        ImmutableGraph
        CSR
        COO
    }
    
    "DGLGraph" *-- "GraphIndex" : contains
    "DGLGraph" *-- "Frame" : node features
    "DGLGraph" *-- "Frame" : edge features
    "GraphIndex" --> "C++ Graph Backend" : wraps
```

Sources: [python/dgl/__init__.py:47-50](). [python/dgl/graph_index.py:22-132](). [python/dgl/frame.py:571-914]().

### Internal Architecture

DGLGraph follows a layered architecture:

1. **Python Interface Layer** - The DGLGraph class that users interact with
2. **GraphIndex Layer** - Provides Python bindings to the C++ graph implementation
3. **C++ Implementation Layer** - Efficient graph data structures (CSR, COO) for storage and computation

```mermaid
flowchart TD
    subgraph "Python Interface"
        DGLGraph["DGLGraph Class"]
        NodeFeatures["Node Features (ndata)"]
        EdgeFeatures["Edge Features (edata)"]
    end
    
    subgraph "Python/C++ Bridge"
        GraphIndex["GraphIndex Class"]
    end
    
    subgraph "C++ Implementation"
        Graph["Graph (Mutable)"]
        ImmGraph["ImmutableGraph"]
        CSR["CSR Format"]
        COO["COO Format"]
    end
    
    DGLGraph --> GraphIndex
    DGLGraph --> NodeFeatures
    DGLGraph --> EdgeFeatures
    
    GraphIndex --> Graph
    GraphIndex --> ImmGraph
    
    ImmGraph --> CSR
    ImmGraph --> COO
    
    NodeFeatures --> Frame["Frame (Feature Storage)"]
    EdgeFeatures --> Frame
```

Sources: [python/dgl/graph_index.py:13-122](). [include/dgl/graph.h:24-350](). [src/graph/graph.cc:13-403]().

## Data Structure

### Graph Structure

DGLGraph stores graph topology using efficient sparse formats. The primary storage is based on adjacency lists and coordinate lists (COO), with additional support for compressed sparse row (CSR) format for optimized graph operations.

The internal C++ GraphIndex can be mutable or immutable:
- **Mutable Graph**: Allows adding nodes and edges
- **Immutable Graph**: Fixed structure, optimized for performance and memory

### Feature Storage

Node and edge features are stored in a columnar format using the Frame class. Features are accessed through the `ndata` and `edata` properties respectively.

```mermaid
flowchart TD
    subgraph "DGLGraph"
        Structure["Graph Structure"]
        Features["Features"]
    end
    
    subgraph "Features"
        ndata["ndata (Node Features)"]
        edata["edata (Edge Features)"]
    end
    
    subgraph "Frame Implementation"
        Column["Column Storage"]
        Scheme["Feature Scheme \n(shape, dtype)"]
        LazyFeature["Lazy Feature Fetching"]
    end
    
    Features --> ndata
    Features --> edata
    
    ndata --> Column
    edata --> Column
    
    Column --> Scheme
    Column --> LazyFeature
```

Sources: [python/dgl/frame.py:167-431](). [python/dgl/frame.py:571-700]().

## Key Operations

### Creation

DGLGraph can be created in several ways:

```python
# From edge list
import dgl
import torch

# Create a graph with 5 nodes and 4 edges
g = dgl.graph((torch.tensor([0, 1, 2, 3]), torch.tensor([1, 2, 3, 4])))

# Create with initial features
g.ndata['h'] = torch.randn(5, 3)  # 5 nodes with 3-dimensional features
g.edata['w'] = torch.randn(4, 2)  # 4 edges with 2-dimensional features
```

Sources: [python/dgl/__init__.py:47-50]().

### Graph Manipulation

DGLGraph supports common graph operations:

- Adding nodes and edges
- Querying graph structure (neighbors, degrees)
- Iterating over nodes and edges
- Feature management

```python
# Add nodes
g.add_nodes(2)

# Add edges
g.add_edges(torch.tensor([0, 1]), torch.tensor([4, 5]))

# Query structure
in_neighbors = g.predecessors(2)  # In-neighbors of node 2
out_neighbors = g.successors(2)   # Out-neighbors of node 2
```

Sources: [python/dgl/graph_index.py:79-90](). [python/dgl/graph_index.py:90-116](). [python/dgl/graph_index.py:274-321]().

### Subgraph Extraction

DGLGraph provides methods to extract subgraphs, which is crucial for mini-batch training and neighborhood sampling:

```mermaid
flowchart LR
    Original["Original Graph"]
    
    subgraph "Subgraph Types"
        Node["Node-Induced Subgraph"]
        Edge["Edge-Induced Subgraph"]
        In["In-Subgraph"]
        Out["Out-Subgraph"]
    end
    
    Original --> Node
    Original --> Edge
    Original --> In
    Original --> Out
    
    Node --"node_subgraph()"-->Result["Resulting Subgraph\n(DGLGraph)"]
    Edge --"edge_subgraph()"-->Result
    In --"in_subgraph()"-->Result
    Out --"out_subgraph()"-->Result
```

The main subgraph extraction methods are:

- `node_subgraph`: Extract a subgraph induced on the given nodes
- `edge_subgraph`: Extract a subgraph induced on the given edges
- `in_subgraph`: Extract a subgraph containing only the incoming edges of specified nodes
- `out_subgraph`: Extract a subgraph containing only the outgoing edges of specified nodes

Subgraph extraction preserves node and edge features by default.

Sources: [python/dgl/subgraph.py:26-174](). [python/dgl/subgraph.py:180-337](). [python/dgl/subgraph.py:342-474](). [python/dgl/subgraph.py:480-597]().

## Feature Management

Node and edge features in DGLGraph are managed through the `ndata` and `edata` properties, which are dictionary-like objects that map feature names to tensors.

### Feature Storage Structure

Features are stored in a columnar format using the Frame class, which provides efficient storage and lazy feature access:

```mermaid
flowchart TD
    subgraph "Frame"
        Columns["Feature Columns"]
        Initializers["Feature Initializers"]
    end
    
    subgraph "Column"
        Storage["Storage Tensor"]
        Index["Index (Optional)"]
        Scheme["Scheme (shape, dtype)"]
    end
    
    Columns --> Column1["Column 'feat1'"]
    Columns --> Column2["Column 'feat2'"]
    
    Column1 --> Storage
    Column1 --> Index
    Column1 --> Scheme
    
    subgraph "Operations"
        Update["Update (Full/Slice)"]
        Extend["Extend (Add Rows)"]
        Clone["Clone/Deepclone"]
    end
    
    Column1 --> Update
    Column1 --> Extend
    Column1 --> Clone
    
    Initializers --> ZeroInit["Zero Initializer"]
```

Features are:
- **Lazy**: Computation delayed until actually needed
- **Copy-on-write**: Operations create new data only when needed
- **Compatible with deep learning frameworks**: Works with PyTorch, MXNet, or TensorFlow tensors

Sources: [python/dgl/frame.py:167-240](). [python/dgl/frame.py:571-640](). [python/dgl/init.py:9-47]().

## Integration with Neural Networks

DGLGraph is designed to work seamlessly with deep learning frameworks to enable GNN (Graph Neural Network) operations:

```mermaid
flowchart LR
    subgraph "DGLGraph Operations"
        Message["Message Function"]
        Reduce["Reduce Function"]
        Apply["Apply Function"]
    end
    
    subgraph "Built-in Functions"
        CopyU["copy_u"]
        CopyE["copy_e"]
        Sum["sum"]
        Max["max"]
        Mean["mean"]
    end
    
    Message --> CopyU
    Message --> CopyE
    Reduce --> Sum
    Reduce --> Max
    Reduce --> Mean
    
    subgraph "GNN Implementation"
        DGLGraph["DGLGraph"]
        MessagePassing["Message Passing"]
        Update["Node Update"]
    end
    
    DGLGraph --> MessagePassing
    MessagePassing --> Message
    MessagePassing --> Reduce
    Update --> Apply
```

DGLGraph enables message passing computation with built-in operations:
- `copy_u`: Copy source node features as messages
- `copy_e`: Copy edge features as messages
- Reducers: `sum`, `max`, `mean`, etc.

Sources: [python/dgl/function/message.py:62-107](). [python/dgl/function/reducer.py:19-82]().

## Performance Considerations

DGLGraph implements several optimizations for efficient graph operations:

1. **Sparse Storage**: Uses efficient sparse formats (CSR/COO) to represent graph structure
2. **Lazy Computation**: Defers operations until needed
3. **In-place Operations**: Minimizes memory allocation when possible
4. **Specialized Kernels**: Fast C++ implementations for common operations

For large graphs, consider:
- Using immutable graphs when the structure doesn't change
- Leveraging subgraph extraction for mini-batch training
- Using sparse matrix operations for efficiency

Sources: [include/dgl/immutable_graph.h:34-251](). [src/graph/immutable_graph.cc:117-237](). [python/dgl/graph_index.py:635-789]().

## Related Systems

DGLGraph interacts with many other components in the DGL system:

```mermaid
flowchart TD
    DGLGraph["DGLGraph"] --> DataLoader["DataLoader"]
    DGLGraph --> Sampler["Sampler"]
    DGLGraph --> TransformFns["Transform Functions"]
    DGLGraph --> NNModules["NN Modules (GNN Layers)"]
    
    DataLoader --> Batch["Batched Graphs"]
    Sampler --> NodeFlow["NodeFlow (Computation Graphs)"]
    Sampler --> Subgraph["Subgraphs"]
    
    TransformFns --> GraphOps["Graph Operations\n(line_graph, khop_graph, etc.)"]
    
    subgraph "External Interfaces"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    NNModules --> PyTorch
    NNModules --> MXNet
    NNModules --> TensorFlow
```

Sources: [python/dgl/graph_op.cc:51-138](). [src/graph/sampler.cc:13-144](). [include/dgl/graph_op.h:16-126]().

## Summary

The DGLGraph class is the central data structure in DGL, providing:
- A flexible representation for both homogeneous and heterogeneous graphs
- Efficient storage of graph structure and node/edge features
- Multiple interfaces for graph manipulation
- Seamless integration with deep learning frameworks
- Optimized graph operations for GNN training

For operations on heterogeneous graphs specifically, see [Heterogeneous Graphs](#2.2).

---

# Page: Heterogeneous Graphs

# Heterogeneous Graphs

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/dgl/base_heterograph.h](include/dgl/base_heterograph.h)
- [python/dgl/convert.py](python/dgl/convert.py)
- [python/dgl/heterograph.py](python/dgl/heterograph.py)
- [python/dgl/heterograph_index.py](python/dgl/heterograph_index.py)
- [src/graph/heterograph.cc](src/graph/heterograph.cc)
- [src/graph/heterograph.h](src/graph/heterograph.h)
- [src/graph/heterograph_capi.cc](src/graph/heterograph_capi.cc)
- [src/graph/pickle.cc](src/graph/pickle.cc)
- [src/graph/unit_graph.cc](src/graph/unit_graph.cc)
- [src/graph/unit_graph.h](src/graph/unit_graph.h)

</details>



Heterogeneous graphs (heterographs) in DGL are graphs that contain multiple types of nodes and edges. Unlike homogeneous graphs, where all nodes and edges are of the same type, heterographs enable the representation of complex networks with different entity types and relation types. This document explains the data structures, creation methods, and operations for heterogeneous graphs in DGL.

For information about using heterographs in specific contexts, see [GraphBolt](#3) for high-performance graph sampling and [Distributed Processing](#4) for large-scale graph processing across multiple machines.

## Key Concepts

In DGL, a heterogeneous graph consists of:

- **Node types**: Categories of nodes (e.g., user, movie, director)
- **Edge types**: Types of relationships between nodes (e.g., watches, directs, acts_in)
- **Canonical edge type**: A triplet of (source node type, edge type, destination node type) that uniquely identifies a relation
- **Meta-graph**: A graph that defines the schema of the heterograph, where nodes are node types and edges are relations between them

## Heterogeneous Graph Data Structure

```mermaid
graph TD
    subgraph "Heterogeneous Graph Structure"
        Meta["MetaGraph<br>(Schema)"] --> R1["Relation 1<br>(user, rates, movie)"]
        Meta --> R2["Relation 2<br>(user, follows, user)"]
        Meta --> R3["Relation 3<br>(movie, belongs_to, genre)"]
        
        R1 --> UG1["UnitGraph 1<br>(Bipartite Graph)"]
        R2 --> UG2["UnitGraph 2<br>(Simple Graph)"]
        R3 --> UG3["UnitGraph 3<br>(Bipartite Graph)"]
        
        UG1 --> CSR1["CSR/COO Storage"]
        UG2 --> CSR2["CSR/COO Storage"]
        UG3 --> CSR3["CSR/COO Storage"]
    end
```

A heterogeneous graph in DGL is composed of:

1. **Meta-graph**: Defines the schema of node and edge types (implemented as an `ImmutableGraph`)
2. **Relation graphs**: For each canonical edge type, a unit graph (bipartite or simple) stores the actual connections
3. **Storage formats**: Each unit graph may have multiple sparse matrix representations (COO, CSR, CSC)

Sources: [python/dgl/heterograph.py:39-211](python/dgl/heterograph.py:39-211), [src/graph/heterograph.h:26-328](src/graph/heterograph.h:26-328)

## Internal Implementation

```mermaid
classDiagram
    class BaseHeteroGraph {
        +meta_graph()
        +NumVertexTypes()
        +NumEdgeTypes()
        +GetEndpointTypes(etype)
        +GetRelationGraph(etype)
    }
    
    class HeteroGraph {
        -meta_graph_ : GraphPtr
        -relation_graphs_ : vector~UnitGraphPtr~
        -num_verts_per_type_ : vector~int64_t~
        +HeteroGraph(meta_graph, rel_graphs, num_nodes_per_type)
        +GetRelationGraph(etype)
        +NumVertices(vtype)
        +NumEdges(etype)
    }
    
    class UnitGraph {
        -in_csr : CSRPtr
        -out_csr : CSRPtr
        -coo : COOPtr
        +GetInCSR()
        +GetOutCSR()
        +GetCOO()
    }
    
    class DGLGraph {
        -_graph : HeteroGraphIndex
        -_ntypes : list[str]
        -_etypes : list[str]
        -_canonical_etypes : list[tuple]
        -_node_frames : list[Frame]
        -_edge_frames : list[Frame]
    }
    
    BaseHeteroGraph <|-- HeteroGraph
    HeteroGraph *-- UnitGraph : contains
    DGLGraph *-- "HeteroGraph" : wraps
```

The implementation of heterogeneous graphs in DGL spans both C++ and Python layers:

1. **C++ Layer**: The `HeteroGraph` class (in C++) maintains a meta-graph and a collection of unit graphs for each relation. It inherits from `BaseHeteroGraph`.

2. **Unit Graphs**: Each relation is represented by a `UnitGraph`, which may have 1 or 2 node types (simple or bipartite). Unit graphs can be stored in multiple formats (COO, CSR, CSC).

3. **Python Layer**: The `DGLGraph` class provides a Python interface that wraps the C++ implementation. It adds features like node/edge features and user-friendly methods.

Sources: [src/graph/heterograph.cc:191-278](src/graph/heterograph.cc:191-278), [src/graph/unit_graph.h:41-393](src/graph/unit_graph.h:41-393)

## Creating Heterogeneous Graphs

DGL provides several methods to create heterogeneous graphs:

### 1. Using `heterograph()` function

```python
import dgl
import torch

# Create a heterograph with two node types and two edge types
data_dict = {
    ('user', 'follows', 'user'): (torch.tensor([0, 1]), torch.tensor([1, 2])),
    ('user', 'plays', 'game'): (torch.tensor([0, 1]), torch.tensor([0, 1]))
}
g = dgl.heterograph(data_dict)
```

### 2. Converting from a homogeneous graph

```python
import dgl
import torch

# Create a homogeneous graph
h = dgl.graph((torch.tensor([0, 1, 2]), torch.tensor([1, 2, 0])))
h.ndata['type'] = torch.tensor([0, 1, 0, 2])  # Node type labels
h.edata['type'] = torch.tensor([0, 1, 2])     # Edge type labels

# Convert to a heterogeneous graph
g = dgl.to_heterogeneous(h, 
                        ntypes=['user', 'game', 'developer'],
                        etypes=['follows', 'plays', 'develops'])
```

Sources: [python/dgl/convert.py:208-386](python/dgl/convert.py:208-386), [python/dgl/convert.py:672-724](python/dgl/convert.py:672-724)

## Heterogeneous Graph Creation Process

```mermaid
flowchart TD
    subgraph "Input Data"
        in1["Edge Lists"]
        in2["NetworkX Graphs"]
        in3["SciPy Sparse Matrices"]
        in4["Homogeneous DGLGraph"]
    end
    
    subgraph "Creation Functions"
        heterograph["heterograph()"]
        to_hetero["to_heterogeneous()"]
        from_nx["from_networkx()"]
        from_scipy["from_scipy()"]
    end
    
    subgraph "Internal Processing"
        hgidx["HeteroGraphIndex Creation"]
        meta["Metagraph Construction"]
        unit_graphs["Unit Graph Creation"]
        frames["Feature Frame Setup"]
    end
    
    subgraph "Result"
        dglgraph["DGLGraph (Heterogeneous)"]
    end
    
    in1 --> heterograph
    in2 --> from_nx
    in3 --> from_scipy
    in4 --> to_hetero
    
    heterograph --> hgidx
    from_nx --> heterograph
    from_scipy --> heterograph
    to_hetero --> hgidx
    
    hgidx --> meta
    hgidx --> unit_graphs
    
    meta --> dglgraph
    unit_graphs --> dglgraph
    frames --> dglgraph
```

The creation of a heterogeneous graph involves several steps:

1. **Input Processing**: Convert input data (edge lists, NetworkX graphs, etc.) to a format suitable for DGL
2. **Metagraph Construction**: Create a graph that represents the schema of node and edge types
3. **Unit Graph Creation**: For each relation, create a unit graph (simple or bipartite)
4. **Graph Assembly**: Combine the metagraph and unit graphs into a heterogeneous graph
5. **Feature Setup**: Initialize node and edge feature frames

Sources: [python/dgl/heterograph.py:54-127](python/dgl/heterograph.py:54-127), [python/dgl/convert.py:208-386](python/dgl/convert.py:208-386)

## Working with Heterogeneous Graphs

### Accessing Graph Information

```python
# Get node and edge types
print(g.ntypes)               # List of node types
print(g.etypes)               # List of edge types
print(g.canonical_etypes)     # List of (src_type, edge_type, dst_type) tuples

# Get number of nodes and edges
print(g.num_nodes('user'))    # Number of 'user' nodes
print(g.num_edges('follows')) # Number of 'follows' edges

# Get nodes and edges
src, dst = g.edges(etype='follows')  # Get source and destination nodes for 'follows' edges
```

### Working with Features

```python
# Add node features
g.nodes['user'].data['h'] = torch.randn(g.num_nodes('user'), 10)

# Add edge features
g.edges['follows'].data['w'] = torch.randn(g.num_edges('follows'), 5)

# Access features
user_features = g.nodes['user'].data['h']
edge_weights = g.edges['follows'].data['w']
```

### Extracting Subgraphs

```python
# Node-induced subgraph
subg = g.subgraph({'user': [0, 1], 'game': [0]})

# Edge-induced subgraph
subg = g.edge_subgraph({('user', 'follows', 'user'): [0, 1]})
```

Sources: [python/dgl/heterograph.py:960-1390](python/dgl/heterograph.py:960-1390)

## Internal Storage Formats

DGL represents heterogeneous graphs using different sparse matrix formats for efficiency:

```mermaid
graph TD
    subgraph "Storage Formats for Unit Graphs"
        COO["COO Format<br>(Coordinate)<br>row=[0,1,2]<br>col=[1,2,0]"]
        CSR["CSR Format<br>(Compressed Sparse Row)<br>indptr=[0,1,2,3]<br>indices=[1,2,0]"]
        CSC["CSC Format<br>(Compressed Sparse Column)<br>indptr=[0,1,2,3]<br>indices=[2,0,1]"]
    end
    
    Format["Format Selection"] --> |"Out-edges<br>Message Passing"| CSR
    Format --> |"In-edges<br>Reverse Message Passing"| CSC
    Format --> |"Random Access<br>Edge Updates"| COO
    
    CSR --- |"Transpose"| CSC
    COO --- |"Convert"| CSR
    COO --- |"Convert"| CSC
```

Benefits of different formats:

- **COO**: Good for random edge access and edge modifications
- **CSR**: Efficient for forward message passing (source to destination)
- **CSC**: Efficient for backward message passing (destination to source)

DGL automatically selects the most efficient format for each operation but allows manual format selection using `g.formats(['csr', 'coo'])`.

Sources: [src/graph/unit_graph.cc:64-451](src/graph/unit_graph.cc:64-451), [src/graph/unit_graph.h:219-357](src/graph/unit_graph.h:219-357)

## Use Cases for Heterogeneous Graphs

Heterogeneous graphs are particularly useful for these applications:

1. **Knowledge Graphs**: Modeling entities and their relationships with different types
2. **Recommendation Systems**: Representing users, items, and various interaction types
3. **Biomedical Networks**: Modeling drugs, diseases, proteins, and their interactions
4. **Social Networks**: Capturing different user types and relationship types
5. **Academic Networks**: Representing authors, papers, venues, and citation relationships

## Performance and Memory Considerations

1. **Format Selection**: Choose the most efficient format for your operations
   - Use `g.formats(['csr'])` for fast message passing
   - Use `g.formats(['coo'])` if you need random edge access

2. **Memory Management**:
   - `g.pin_memory_()`: Pin graph to CPU memory for faster GPU transfer
   - `g.to(device)`: Move graph to specific device (CPU/GPU)

3. **Large Graph Processing**:
   - Consider using subgraph sampling for large heterographs
   - For extremely large graphs, use DGL's distributed processing capabilities

Sources: [src/graph/heterograph.cc:280-315](src/graph/heterograph.cc:280-315)

## Related Systems

For large-scale heterogeneous graph processing:

- **GraphBolt**: For efficient sampling and mini-batch training with heterogeneous graphs
- **Distributed Processing**: For scaling heterogeneous graph operations across multiple machines

---

# Page: Graph Transformations

# Graph Transformations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.DGLGraph.rst](docs/source/api/python/dgl.DGLGraph.rst)
- [docs/source/api/python/dgl.rst](docs/source/api/python/dgl.rst)
- [docs/source/api/python/transforms.rst](docs/source/api/python/transforms.rst)
- [python/dgl/partition.py](python/dgl/partition.py)
- [python/dgl/transforms/functional.py](python/dgl/transforms/functional.py)
- [python/dgl/transforms/module.py](python/dgl/transforms/module.py)
- [src/graph/gk_ops.cc](src/graph/gk_ops.cc)
- [src/graph/metis_partition.cc](src/graph/metis_partition.cc)
- [src/graph/transform/metis_partition_hetero.cc](src/graph/transform/metis_partition_hetero.cc)
- [src/runtime/dlpack_convert.cc](src/runtime/dlpack_convert.cc)

</details>



This document explains the graph transformation operations in DGL, which are utilities to modify, convert, or create new graphs from existing ones. These transformations are essential for preparing graph data for specific graph neural network architectures and analysis techniques. For information about subgraph extraction, see [Subgraph Extraction Ops](#2.2).

## Overview

DGL provides a comprehensive set of functions to transform graphs, including adding or removing nodes and edges, converting graphs to different formats (like line graphs or bidirectional graphs), and partitioning large graphs. These transformations are implemented through both functional and object-oriented APIs.

```mermaid
flowchart TD
    subgraph "Graph Transformation System"
        FunctionalAPI["Functional API<br>dgl.transforms.functional"]
        OOAPI["Object-Oriented API<br>dgl.transforms.module.BaseTransform"]
        
        FunctionalAPI --> OOAPI
    end
    
    subgraph "Usage Patterns"
        SingleTransform["Single Transformation<br>(e.g., add_self_loop)"]
        CompoundTransform["Compound Transformations<br>(Compose multiple transforms)"]
        
        OOAPI --> SingleTransform
        OOAPI --> CompoundTransform
    end
    
    subgraph "Graph Objects"
        InputGraph["Input Graph<br>(DGLGraph)"]
        OutputGraph["Transformed Graph<br>(DGLGraph)"]
        
        SingleTransform --> |"transform(g)"| OutputGraph
        CompoundTransform --> |"transform(g)"| OutputGraph
        InputGraph --> SingleTransform
        InputGraph --> CompoundTransform
    end
```

Sources: [python/dgl/transforms/functional.py:16-97](). [python/dgl/transforms/module.py:16-57](). [docs/source/api/python/dgl.rst:54-64]()

## Transformation APIs

DGL offers two complementary APIs for graph transformations:

1. **Functional API**: Direct functions that transform graphs immediately
2. **Object-Oriented API**: Class-based transformations that can be composed and reused

### Functional API

The functional API provides direct functions that take a graph as input and return a transformed graph. These functions are defined in `dgl.transforms.functional` and many are exposed directly in the `dgl` namespace for convenience.

```mermaid
classDiagram
    class "dgl" {
        +add_self_loop()
        +remove_self_loop()
        +add_edges()
        +remove_edges()
        +to_bidirected()
        +line_graph()
        +khop_graph()
        +metis_partition()
        +...()
    }
    
    class "dgl.transforms.functional" {
        +add_self_loop()
        +remove_self_loop()
        +add_edges()
        +remove_edges()
        +to_bidirected()
        +line_graph()
        +khop_graph()
        +metis_partition()
        +...()
    }
    
    "dgl" --> "dgl.transforms.functional" : imports and re-exports
```

Sources: [python/dgl/transforms/functional.py:57-97](). [docs/source/api/python/dgl.rst:54-102]()

### Object-Oriented API

The object-oriented API provides reusable transformation objects that implement the `BaseTransform` interface. These transformations can be composed using the `Compose` class to create complex transformation pipelines.

```mermaid
classDiagram
    class BaseTransform {
        +__call__(g): DGLGraph
        +__repr__(): str
    }
    
    class AddSelfLoop {
        +allow_duplicate: bool
        +new_etypes: bool
        +edge_feat_names: list
        +fill_data: Any
        +__call__(g): DGLGraph
    }
    
    class RemoveSelfLoop {
        +__call__(g): DGLGraph
    }
    
    class Compose {
        +transforms: list
        +__call__(g): DGLGraph
    }
    
    BaseTransform <|-- AddSelfLoop
    BaseTransform <|-- RemoveSelfLoop
    BaseTransform <|-- Compose
    Compose o-- BaseTransform : contains
```

Sources: [python/dgl/transforms/module.py:101-108](). [python/dgl/transforms/module.py:510-650](). [docs/source/api/python/transforms.rst:1-37]()

## Categories of Transformations

DGL's graph transformations can be categorized into several groups based on their functionality:

```mermaid
flowchart TD
    subgraph "Graph Transformations"
        direction TB
        A["Structure Modification"]
        B["Graph Type Conversion"]
        C["Graph Creation"]
        D["Graph Partitioning"]
        E["Feature Transformations"]
        F["Positional Encodings"]
    end
    
    A --> A1["add_nodes()<br>remove_nodes()<br>add_edges()<br>remove_edges()"]
    A --> A2["add_self_loop()<br>remove_self_loop()"]
    
    B --> B1["to_bidirected()<br>add_reverse_edges()"]
    B --> B2["line_graph()<br>to_simple()"]
    
    C --> C1["knn_graph()<br>khop_graph()"]
    
    D --> D1["metis_partition()<br>partition_graph_with_halo()"]
    
    E --> E1["GCNNorm<br>RowFeatNormalizer<br>FeatMask"]
    
    F --> F1["RandomWalkPE<br>LaplacianPE<br>LapPE"]
```

Sources: [python/dgl/transforms/functional.py:57-97](). [python/dgl/transforms/module.py:16-57](). [docs/source/api/python/transforms.rst:9-37]()

### Structure Modification Transformations

These transformations modify the basic structure of a graph by adding or removing nodes and edges.

#### Adding and Removing Nodes and Edges

```mermaid
graph TD
    subgraph "Before"
        A1((0)) --> B1((1))
        A1 --> C1((2))
    end
    
    subgraph "After add_edges(g, [1], [2])"
        A2((0)) --> B2((1))
        A2 --> C2((2))
        B2 --> C2
    end
    
    subgraph "After remove_nodes(g, [1])"
        A3((0)) --> C3((2))
    end
```

Key functions in this category:
- `add_nodes`: Add new nodes to the graph
- `remove_nodes`: Remove nodes from the graph
- `add_edges`: Add new edges to the graph
- `remove_edges`: Remove edges from the graph

Sources: [python/dgl/transforms/functional.py:667-876](). [docs/source/api/python/dgl.rst:64-74]()

#### Self-Loop Operations

```mermaid
graph TD
    subgraph "Before"
        A1((0)) --> B1((1))
        B1 --> C1((2))
    end
    
    subgraph "After add_self_loop(g)"
        A2((0)) --> B2((1))
        B2 --> C2((2))
        A2 --> A2
        B2 --> B2
        C2 --> C2
    end
```

Key functions:
- `add_self_loop`: Add self-loops to all nodes or specified node types
- `remove_self_loop`: Remove self-loops from all nodes or specified node types

Sources: [python/dgl/transforms/functional.py:871-876](). [python/dgl/transforms/module.py:510-650](). [docs/source/api/python/dgl.rst:87-88]()

### Graph Type Conversion Transformations

These transformations convert a graph from one type to another, changing its fundamental structure.

#### Bidirectional Conversion

```mermaid
graph TD
    subgraph "Before"
        A1((0)) --> B1((1))
        B1 --> C1((2))
    end
    
    subgraph "After to_bidirected(g)"
        A2((0)) --> B2((1))
        B2 --> A2
        B2 --> C2((2))
        C2 --> B2
    end
```

Key functions:
- `to_bidirected`: Convert a directed graph to an undirected graph
- `add_reverse_edges`: Add reverse edges for all existing edges

Sources: [python/dgl/transforms/functional.py:788-877](). [python/dgl/transforms/module.py:712-747](). [docs/source/api/python/dgl.rst:90]()

#### Line Graph Conversion

```mermaid
graph TD
    subgraph "Original Graph"
        A1((0)) -->|e0| B1((1))
        B1 -->|e1| C1((2))
        C1 -->|e2| A1
    end
    
    subgraph "Line Graph"
        E0((e0)) --> E1((e1))
        E1 --> E2((e2))
        E2 --> E0
    end
```

Key functions:
- `line_graph`: Convert a graph to its line graph (edges become nodes)
- `to_simple`: Convert a graph to a simple graph (remove multi-edges and self-loops)

Sources: [python/dgl/transforms/functional.py:100-787](). [python/dgl/transforms/module.py:750-769](). [docs/source/api/python/dgl.rst:75-76]()

### Graph Creation Transformations

These transformations create new graphs based on specified patterns or algorithms.

#### K-Nearest Neighbors Graph

```mermaid
graph TD
    subgraph "Points in Space"
        P0["Point 0<br>(0,0)"]
        P1["Point 1<br>(1,1)"]
        P2["Point 2<br>(2,2)"]
        P3["Point 3<br>(1,2)"]
    end
    
    subgraph "2-NN Graph"
        N0((0)) --> N1((1))
        N0 --> N3((3))
        N1 --> N0
        N1 --> N2((2))
        N2 --> N1
        N2 --> N3
        N3 --> N1
        N3 --> N2
    end
```

Key functions:
- `knn_graph`: Create a graph where each node connects to its k-nearest neighbors
- `segmented_knn_graph`: Create multiple KNN graphs for different point sets
- `khop_graph`: Create a graph connecting nodes that are k-hops away in the original graph

Sources: [python/dgl/transforms/functional.py:111-140](). [python/dgl/transforms/functional.py:337-397](). [docs/source/api/python/dgl.rst:28-30]()

### Graph Partitioning Transformations

These transformations partition large graphs into smaller subgraphs, useful for distributed training or processing of large graphs.

```mermaid
flowchart TD
    subgraph "Partitioning Process"
        direction TB
        OrigGraph["Original Graph"]
        MetisPartition["METIS Partitioning<br>metis_partition()"]
        NodeAssignment["Node Partition<br>Assignment"]
        Subgraphs["Partitioned Subgraphs"]
        
        OrigGraph --> MetisPartition
        MetisPartition --> NodeAssignment
        NodeAssignment --> Subgraphs
    end
    
    subgraph "Result"
        direction TB
        P0["Partition 0"]
        P1["Partition 1"]
        P2["Partition 2"]
        
        Subgraphs --> P0
        Subgraphs --> P1
        Subgraphs --> P2
    end
```

Key functions:
- `metis_partition`: Partition a graph using the METIS algorithm
- `metis_partition_assignment`: Get node assignments for METIS partitioning
- `partition_graph_with_halo`: Create partitioned subgraphs with halo nodes

Sources: [python/dgl/partition.py:139-257](). [python/dgl/partition.py:278-398](). [python/dgl/partition.py:400-470](). [src/graph/transform/metis_partition_hetero.cc:22-109](). [docs/source/api/python/dgl.rst:77-78]()

### Positional Encoding Transformations

These transformations compute positional encodings for nodes in a graph, which are useful for various graph neural network architectures.

```mermaid
flowchart TD
    subgraph "Positional Encoding Types"
        direction TB
        RandWalk["Random Walk<br>random_walk_pe"]
        Laplacian["Laplacian<br>lap_pe"]
        SVD["Singular Value Decomposition<br>svd_pe"]
    end
    
    subgraph "Usage Flow"
        direction LR
        Graph["Input Graph"] --> Encoding["Compute Positional<br>Encoding"]
        Encoding --> EncodedGraph["Graph with Node<br>Feature 'PE'"]
        EncodedGraph --> GNN["Graph Neural<br>Network"]
    end
    
    RandWalk --> Encoding
    Laplacian --> Encoding
    SVD --> Encoding
```

Key classes and functions:
- `RandomWalkPE`: Compute random walk-based positional encodings
- `LapPE` / `LaplacianPE`: Compute Laplacian eigenvector-based positional encodings
- `SVDPE`: Compute SVD-based positional encodings

Sources: [python/dgl/transforms/module.py:378-506](). [python/dgl/transforms/functional.py:90-97](). [docs/source/api/python/dgl.rst:103-117]()

## Implementation Details

### Integration with Backend Frameworks

DGL's transformations work with multiple backend frameworks (PyTorch, MXNet, TensorFlow) through a unified API. The backend-specific operations are abstracted away using the `F` module.

```mermaid
flowchart TD
    subgraph "DGL Transformation Layer"
        Transform["Graph Transformation<br>Function"]
        F["Backend Module (F)"]
    end
    
    subgraph "Backend Frameworks"
        PyTorch["PyTorch Operations"]
        MXNet["MXNet Operations"]
        TensorFlow["TensorFlow Operations"]
    end
    
    Transform --> F
    F --> PyTorch
    F --> MXNet
    F --> TensorFlow
```

Sources: [python/dgl/transforms/functional.py:26-41](). [python/dgl/transforms/module.py:21]()

### METIS Partitioning Implementation

The METIS partitioning functionality is implemented using a combination of Python and C++ code that interfaces with the METIS library:

```mermaid
flowchart TD
    subgraph "Python API"
        metis_partition["metis_partition()"]
        metis_assignment["metis_partition_assignment()"]
    end
    
    subgraph "C++ Implementation"
        CAPI["_CAPI_DGLMetisPartition_Hetero"]
        MetisLib["METIS Library"]
    end
    
    metis_partition --> metis_assignment
    metis_assignment --> CAPI
    CAPI --> MetisLib
```

Sources: [python/dgl/partition.py:278-398](). [python/dgl/partition.py:400-470](). [src/graph/transform/metis_partition_hetero.cc:22-109](). [src/graph/metis_partition.cc:19-99]()

## Common Usage Patterns

### Functional API Usage

```python
import dgl
import torch

# Create a simple graph
g = dgl.graph(([0, 1], [1, 2]))

# Add self-loops
g_with_self_loops = dgl.add_self_loop(g)

# Convert to bidirected graph
g_bidirected = dgl.to_bidirected(g)

# Create a k-hop graph
g_khop = dgl.khop_graph(g, k=2)
```

### Object-Oriented API Usage

```python
import dgl
import torch
from dgl.transforms import AddSelfLoop, ToSimple, Compose

# Create a simple graph
g = dgl.graph(([0, 0, 1], [1, 1, 2]))

# Single transformation
transform = AddSelfLoop()
g1 = transform(g)

# Composed transformations
transform = Compose([
    ToSimple(),  # First remove multi-edges
    AddSelfLoop()  # Then add self-loops
])
g2 = transform(g)
```

## Performance Considerations

For large-scale graphs, certain transformations may be computationally expensive. Consider these performance tips:

1. **Graph partitioning** with METIS can be memory-intensive for very large graphs.
2. **KNN graph construction** has multiple algorithms with different trade-offs:
   - `bruteforce-blas`: Fast for small graphs but O(N²) memory complexity
   - `bruteforce`: Slower but less memory overhead
   - `kd-tree`: Efficient for low-dimensional data
   - `nn-descent`: Approximate approach for large graphs

3. **Bidirectional conversion** and **line graph** operations may generate a large number of edges for dense graphs.

Sources: [python/dgl/transforms/functional.py:143-174](). [python/dgl/transforms/functional.py:368-385]()

## Summary

DGL's graph transformation system provides a comprehensive set of tools for modifying and converting graphs. Whether you need to adjust the graph structure for a specific GNN architecture, create specialized graph representations, or partition large graphs for distributed training, the transformation APIs offer flexible and powerful solutions.

---

# Page: Backend System

# Backend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dgl/backend/backend.py](python/dgl/backend/backend.py)
- [python/dgl/backend/mxnet/sparse.py](python/dgl/backend/mxnet/sparse.py)
- [python/dgl/backend/mxnet/tensor.py](python/dgl/backend/mxnet/tensor.py)
- [python/dgl/backend/pytorch/sparse.py](python/dgl/backend/pytorch/sparse.py)
- [python/dgl/backend/pytorch/tensor.py](python/dgl/backend/pytorch/tensor.py)
- [python/dgl/backend/tensorflow/sparse.py](python/dgl/backend/tensorflow/sparse.py)
- [python/dgl/backend/tensorflow/tensor.py](python/dgl/backend/tensorflow/tensor.py)
- [python/dgl/core.py](python/dgl/core.py)
- [python/dgl/ops/sddmm.py](python/dgl/ops/sddmm.py)
- [python/dgl/ops/spmm.py](python/dgl/ops/spmm.py)
- [tests/python/common/dataloading/test_dataloader.py](tests/python/common/dataloading/test_dataloader.py)
- [tests/python/common/test_frame.py](tests/python/common/test_frame.py)
- [tests/python/common/test_heterograph-apply-edges.py](tests/python/common/test_heterograph-apply-edges.py)

</details>



This page documents the backend system of DGL, which provides an abstraction layer over various deep learning frameworks. It enables DGL to work with multiple frameworks (PyTorch, MXNet, and TensorFlow) through a unified interface while maintaining consistent behavior across these backends.

## Purpose and Design

The backend system serves as a framework-agnostic tensor interface, allowing DGL's core functionality to be implemented once but run on any supported deep learning framework. This design enables users to work with their preferred framework while benefiting from DGL's graph-based operations.

The key design principles of the backend system, as defined in the interface file, are:

1. **Minimalism**: "There should be as few interfaces as possible."
2. **Clarity over Convenience**: "It is more important to have clean definition rather than convenient usage."
3. **Explicit Arguments**: Default arguments, keyword arguments, and positional arguments are avoided.
4. **Clear Type Expectations**: Argument types are designed to be easily understood.

```mermaid
flowchart TD
    subgraph "DGL Framework"
        core["DGL Core<br>(Graphs, Operations)"]
        nn["Neural Network<br>Modules"]
        dataload["Data Loading"]
        distributed["Distributed<br>Processing"]
    end
    
    subgraph "Backend Interface"
        backend["Backend Interface<br>(Common API)"]
    end
    
    subgraph "Framework Implementations"
        pytorch["PyTorch Backend"]
        mxnet["MXNet Backend"]
        tensorflow["TensorFlow Backend"]
    end
    
    core --> backend
    nn --> backend
    dataload --> backend
    distributed --> backend
    
    backend --> pytorch
    backend --> mxnet
    backend --> tensorflow
```

Sources: [python/dgl/backend/backend.py:1-14](). [python/dgl/backend/pytorch/tensor.py:1-16](), [python/dgl/backend/mxnet/tensor.py:1-20](), [python/dgl/backend/tensorflow/tensor.py:1-17]()

## Backend Architecture

The backend system consists of three key components:

1. **Interface Definition**: A common API that all backends must implement
2. **Backend Implementations**: Framework-specific implementations of the interface
3. **Dispatch Mechanism**: System that selects the appropriate backend based on configuration

```mermaid
flowchart TD
    subgraph "Interface Layer"
        backend_api["Backend API<br>backend.py"]
    end
    
    subgraph "Implementation Layer"
        pytorch_impl["PyTorch Implementation<br>tensor.py + sparse.py"]
        mxnet_impl["MXNet Implementation<br>tensor.py + sparse.py"]
        tensorflow_impl["TensorFlow Implementation<br>tensor.py + sparse.py"]
    end
    
    subgraph "DGL Usage Layer"
        ops["DGL Operations<br>(spmm.py, sddmm.py)"]
        core["DGL Core<br>(core.py)"]
    end
    
    backend_api --> pytorch_impl
    backend_api --> mxnet_impl
    backend_api --> tensorflow_impl
    
    ops --> backend_api
    core --> backend_api
```

Sources: [python/dgl/backend/backend.py](), [python/dgl/backend/pytorch/tensor.py](), [python/dgl/backend/pytorch/sparse.py](), [python/dgl/backend/mxnet/tensor.py](), [python/dgl/backend/mxnet/sparse.py](), [python/dgl/backend/tensorflow/tensor.py](), [python/dgl/backend/tensorflow/sparse.py](), [python/dgl/ops/spmm.py](), [python/dgl/ops/sddmm.py](), [python/dgl/core.py]()

## Backend Interface Categories

The backend interface is organized into several functional categories:

### 1. Tensor and Data Type Operations

These functions handle basic tensor operations, data type conversions, and device management.

| Function | Description |
|----------|-------------|
| `data_type_dict()` | Returns mapping from string to data types |
| `cpu()` | Returns CPU context object |
| `tensor(data, dtype)` | Creates a tensor from data |
| `as_scalar(data)` | Converts tensor to scalar value |
| `astype(input, ty)` | Converts tensor to specified data type |
| `shape(input)` | Returns tensor shape |
| `dtype(input)` | Returns tensor data type |
| `context(input)` | Returns tensor device context |
| `device_type(ctx)` | Returns device type as string |
| `device_id(ctx)` | Returns device index |

Sources: [python/dgl/backend/backend.py:19-296](), [python/dgl/backend/pytorch/tensor.py:19-112](), [python/dgl/backend/mxnet/tensor.py:23-163](), [python/dgl/backend/tensorflow/tensor.py:31-136]()

### 2. Tensor Operations

Functions for common tensor mathematical operations and transformations.

| Category | Functions |
|----------|-----------|
| Reduction | `sum`, `reduce_sum`, `mean`, `reduce_mean`, `max`, `reduce_max`, `min`, `reduce_min` |
| Mathematical | `exp`, `sqrt`, `softmax`, `inverse`, `floor_div` |
| Manipulation | `cat`, `stack`, `split`, `repeat`, `gather_row`, `slice_axis`, `take` |
| Tensor creation | `empty`, `zeros`, `zeros_like`, `ones`, `uniform`, `randint` |

Sources: [python/dgl/backend/backend.py:375-1045](), [python/dgl/backend/pytorch/tensor.py:152-407](), [python/dgl/backend/mxnet/tensor.py:184-371](), [python/dgl/backend/tensorflow/tensor.py:162-369]()

### 3. Sparse Matrix Operations

Functions for sparse matrix formats and operations, which are critical for graph computations.

| Function | Description |
|----------|-------------|
| `get_preferred_sparse_format()` | Returns preferred sparse format (e.g., 'coo', 'csr') |
| `sparse_matrix(data, index, shape)` | Creates a sparse matrix |
| `sparse_matrix_indices(spmat)` | Returns indices of a sparse matrix |
| `gspmm(g, op, reduce_op, lhs, rhs)` | Generalized Sparse Matrix-Matrix Multiplication |
| `gsddmm(g, op, lhs, rhs, lhs_t, rhs_t)` | Generalized Sampled Dense-Dense Matrix Multiplication |

Sources: [python/dgl/backend/backend.py:105-176](), [python/dgl/backend/pytorch/sparse.py:42-118](), [python/dgl/backend/mxnet/sparse.py:38-231](), [python/dgl/backend/tensorflow/sparse.py:39-205]()

### 4. Autograd Support

Functions for automatic differentiation, crucial for training neural networks.

| Function | Description |
|----------|-------------|
| `attach_grad(x)` | Attaches gradient to tensor |
| `backward(x, head_gradient)` | Computes gradient via backpropagation |
| `grad(x)` | Returns gradient of tensor |
| `is_no_grad(x)` | Checks if tensor has zero/no gradient |
| `is_recording()` | Checks if autograd recording is enabled |
| `record_grad` | Context manager for recording gradients |
| `no_grad` | Context manager for disabling gradient recording |

Sources: [python/dgl/backend/backend.py:1512-1573](), [python/dgl/backend/pytorch/tensor.py:492-535](), [python/dgl/backend/mxnet/tensor.py:541-573](), [python/dgl/backend/tensorflow/tensor.py:580-619]()

### 5. Zero-Copy Conversions

Functions for efficient data conversion between framework tensors and other formats.

| Function | Description |
|----------|-------------|
| `zerocopy_to_dlpack(input)` | Converts tensor to DLPack without copy |
| `zerocopy_from_dlpack(dlpack_tensor)` | Converts DLPack to tensor without copy |
| `zerocopy_to_numpy(input)` | Converts tensor to NumPy array |
| `zerocopy_from_numpy(np_array)` | Converts NumPy array to tensor |
| `zerocopy_to_dgl_ndarray(data)` | Converts tensor to DGL NDArray |
| `zerocopy_from_dgl_ndarray(data)` | Converts DGL NDArray to tensor |

Sources: [python/dgl/backend/backend.py:1379-1423](), [python/dgl/backend/pytorch/tensor.py:415-484](), [python/dgl/backend/mxnet/tensor.py:500-528](), [python/dgl/backend/tensorflow/tensor.py:489-520]()

## Framework-Specific Implementation Details

DGL supports three deep learning frameworks, each with its own implementation of the backend interface.

```mermaid
classDiagram
    class BackendInterface {
        +data_type_dict()
        +tensor()
        +as_scalar()
        +sparse_matrix()
        +gspmm()
        +gsddmm()
        +attach_grad()
        +backward()
        ... and many more
    }
    
    class PyTorchBackend {
        +tensor() uses torch.as_tensor()
        +sparse_matrix() uses torch.sparse_coo_tensor()
        +gspmm() uses GSpmm autograd Function
        +attach_grad() uses requires_grad_()
    }
    
    class MXNetBackend {
        +tensor() uses nd.array()
        +sparse_matrix() uses nd.sparse.csr_matrix()
        +gspmm() uses GSpMM autograd Function
        +attach_grad() uses attach_grad()
    }
    
    class TensorFlowBackend {
        +tensor() uses tf.convert_to_tensor()
        +sparse_matrix() uses tf.SparseTensor()
        +gspmm() uses custom_gradient
        +attach_grad() uses cgrad.add_tensor()
    }
    
    BackendInterface <|-- PyTorchBackend
    BackendInterface <|-- MXNetBackend
    BackendInterface <|-- TensorFlowBackend
```

Sources: [python/dgl/backend/pytorch/tensor.py](), [python/dgl/backend/mxnet/tensor.py](), [python/dgl/backend/tensorflow/tensor.py](), [python/dgl/backend/pytorch/sparse.py](), [python/dgl/backend/mxnet/sparse.py](), [python/dgl/backend/tensorflow/sparse.py]()

### PyTorch Backend

The PyTorch backend is the most widely used and features the most complete implementation. Key characteristics include:

- Uses PyTorch's native automatic differentiation
- Leverages PyTorch's CUDA support for GPU acceleration
- Uses custom autograd Functions for graph operations (GSpMM, GSDDMM)
- Requires PyTorch ≥ 2.1.0

Sources: [python/dgl/backend/pytorch/tensor.py:15-16](), [python/dgl/backend/pytorch/tensor.py:489-535](), [python/dgl/backend/pytorch/sparse.py:162-248]()

### MXNet Backend

The MXNet backend provides an alternative implementation with some unique features:

- Uses MXNet's imperative API for tensor operations
- Requires MXNet ≥ 1.6.0
- Has explicit synchronization via `sync()` function
- Uses `mx.autograd.record` for gradient recording

Sources: [python/dgl/backend/mxnet/tensor.py:15-20](), [python/dgl/backend/mxnet/tensor.py:531-573](), [python/dgl/backend/mxnet/sparse.py:151-214]()

### TensorFlow Backend

The TensorFlow backend provides compatibility with the TensorFlow ecosystem:

- Requires TensorFlow ≥ 2.3.0 for DLPack support
- Uses custom gradient implementation
- Has a special initialization step due to TensorFlow's lazy execution
- Uses a global gradient context (`cgrad`) to track gradients

Sources: [python/dgl/backend/tensorflow/tensor.py:14-17](), [python/dgl/backend/tensorflow/tensor.py:62-63](), [python/dgl/backend/tensorflow/tensor.py:528-619](), [python/dgl/backend/tensorflow/sparse.py:197-205]()

## Backend Usage in DGL Operations

DGL's operations use the backend interface to implement high-level graph functions. Here are key examples:

### Message Passing Operations (SPMM and SDDMM)

The Sparse-Matrix-Matrix Multiplication (SPMM) and Sampled-Dense-Dense Matrix Multiplication (SDDMM) are fundamental operations in graph neural networks:

```mermaid
flowchart TD
    subgraph "User API"
        spmm_op["gspmm (spmm.py)"]
        sddmm_op["gsddmm (sddmm.py)"]
    end
    
    subgraph "Backend Interface"
        backend_spmm["gspmm_internal"]
        backend_sddmm["gsddmm_internal"]
    end
    
    subgraph "Implementation"
        pytorch_spmm["GSpMM (PyTorch)"]
        mxnet_spmm["GSpMM (MXNet)"]
        tf_spmm["Custom gradient (TF)"]
        
        pytorch_sddmm["GSDDMM (PyTorch)"]
        mxnet_sddmm["GSDDMM (MXNet)"]
        tf_sddmm["Custom gradient (TF)"]
    end
    
    spmm_op --> backend_spmm
    sddmm_op --> backend_sddmm
    
    backend_spmm --> pytorch_spmm
    backend_spmm --> mxnet_spmm
    backend_spmm --> tf_spmm
    
    backend_sddmm --> pytorch_sddmm
    backend_sddmm --> mxnet_sddmm
    backend_sddmm --> tf_sddmm
```

Sources: [python/dgl/ops/spmm.py:39-117](), [python/dgl/ops/sddmm.py:40-98](), [python/dgl/backend/pytorch/sparse.py:162-248](), [python/dgl/backend/mxnet/sparse.py:151-214](), [python/dgl/backend/tensorflow/sparse.py:139-205]()

### Core Graph Operations

The core graph operations in DGL rely on the backend system for tensor operations:

```python
# From python/dgl/core.py
def invoke_gspmm(graph, mfunc, rfunc, *, srcdata=None, dstdata=None, edata=None):
    """Invoke g-SPMM computation on the graph."""
    alldata = [srcdata or graph.srcdata, dstdata or graph.dstdata, 
               edata or graph.edata]
    op = getattr(ops, mfunc.name)
    # ... internal implementation ...
    return op(graph, X, Y)
```

Source: [python/dgl/core.py:311-331]()

## Version Compatibility

Each backend has specific version requirements to ensure compatibility with DGL:

| Backend | Minimum Version | Notes |
|---------|----------------|-------|
| PyTorch | 2.1.0 | Required for newer features and optimizations |
| MXNet | 1.6.0 | Needed for empty tensor support |
| TensorFlow | 2.3.0 | Required for official DLPack support |

Sources: [python/dgl/backend/pytorch/tensor.py:15-16](), [python/dgl/backend/mxnet/tensor.py:15-16](), [python/dgl/backend/tensorflow/tensor.py:14-17]()

## Extending with New Backends

To add support for a new framework, you would need to implement all the functions defined in the backend interface. The implementation process involves:

1. Create a new directory under `python/dgl/backend/` for the new framework
2. Implement `tensor.py` with all tensor operations
3. Implement `sparse.py` with all sparse matrix operations
4. Ensure all functions match the signatures defined in `backend.py`
5. Update the backend selection mechanism to recognize the new framework

## Performance Considerations

The backend abstraction allows for framework flexibility but comes with some performance implications:

1. **Framework-Specific Optimizations**: Different backends may have different performance characteristics for certain operations.

2. **Zero-Copy Operations**: When possible, the backends use zero-copy operations (via DLPack) to minimize overhead.

3. **Heterogeneous Graphs**: Some backends have specialized implementations for heterogeneous graphs.

4. **GPU Acceleration**: All supported backends leverage GPU acceleration when available.

5. **Autograd Performance**: The implementation of automatic differentiation varies across backends, which can affect training performance.

Sources: [python/dgl/backend/pytorch/tensor.py:415-484](), [python/dgl/backend/pytorch/sparse.py:144-151]()

## Summary

DGL's backend system provides a robust abstraction over multiple deep learning frameworks, enabling graph neural network operations to be implemented once but run on any supported framework. The system is designed with clear interfaces, minimal functions, and performance considerations to ensure both flexibility and efficiency.

---

# Page: DataLoader

# DataLoader

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.dataloading.rst](docs/source/api/python/dgl.dataloading.rst)
- [python/dgl/dataloading/__init__.py](python/dgl/dataloading/__init__.py)
- [python/dgl/dataloading/dataloader.py](python/dgl/dataloading/dataloader.py)
- [python/dgl/utils/checks.py](python/dgl/utils/checks.py)
- [python/dgl/utils/internal.py](python/dgl/utils/internal.py)
- [src/runtime/utils.cc](src/runtime/utils.cc)

</details>



The DataLoader is a key component in DGL's data processing pipeline that facilitates efficient loading of graph data for training graph neural networks (GNNs). It extends PyTorch's `torch.utils.data.DataLoader` by handling the creation and transmission of graph samples, supporting features like GPU acceleration, distributed training, and efficient feature prefetching. This page documents the DataLoader system, its architecture, and usage patterns.

For information about loading entire graphs instead of sampled subgraphs, see [GraphDataLoader](2.6).

## Purpose and Role

The DGL DataLoader serves as the bridge between graph data and neural network training. While standard PyTorch data loaders work well for typical machine learning datasets, graph data presents unique challenges:

1. The need to sample subgraphs from a potentially large graph
2. Efficient message passing over graph structures
3. Feature fetching from potentially large feature tables
4. GPU acceleration for graph operations

The DataLoader addresses these challenges by combining efficient graph sampling with optimized data loading mechanisms, enabling scalable training of GNNs on large graphs.

Sources: [python/dgl/dataloading/dataloader.py:788-789](). [docs/source/api/python/dgl.dataloading.rst:1-17]()

## Architecture Overview

```mermaid
flowchart TD
    subgraph "DGL DataLoader System"
        DL["DataLoader"]
        TD["TensorizedDataset"]
        DDPTD["DDPTensorizedDataset"]
        PrefIter["_PrefetchingIter"]
        Collate["CollateWrapper"]
        
        DL --> TD
        DL --> DDPTD
        DL --> PrefIter
        DL --> Collate
    end
    
    subgraph "External Components"
        PyDL["torch.utils.data.DataLoader"]
        Sampler["dgl.dataloading.Sampler"]
        Graph["DGLGraph"]
        Indices["Indices (nodes/edges)"]
    end
    
    PyDL --> DL
    Sampler --> DL
    Graph --> DL
    Indices --> DL
```

The DGL DataLoader extends PyTorch's DataLoader to handle graph data efficiently. It works with a graph, a set of indices (nodes or edges), and a graph sampler to create mini-batches for neural network training. The system includes specialized components like TensorizedDataset for efficient tensor handling and _PrefetchingIter for optimized feature loading.

Sources: [python/dgl/dataloading/dataloader.py:788-906](). [docs/source/api/python/dgl.dataloading.rst:8-17]()

## Core Components

### DataLoader Class

The DataLoader class ([python/dgl/dataloading/dataloader.py:788-923]()) is the main interface for users. It inherits from PyTorch's DataLoader and adds graph-specific functionality:

```mermaid
classDiagram
    class DataLoader {
        +graph: DGLGraph
        +indices: Tensor or dict
        +graph_sampler: Sampler
        +device: device
        +use_ddp: bool
        +use_uva: bool
        +use_prefetch_thread: bool
        +use_alternate_streams: bool
        +pin_prefetcher: bool
        +__init__(graph, indices, graph_sampler, device, ...)
    }
    
    class torch.utils.data.DataLoader {
        +dataset
        +batch_size
        +shuffle
        +sampler
        +batch_sampler
        +num_workers
        +collate_fn
        +pin_memory
    }
    
    torch.utils.data.DataLoader <|-- DataLoader
```

The DataLoader accepts several important parameters:
- `graph`: The DGLGraph to sample from
- `indices`: The set of indices (nodes or edges) to iterate over
- `graph_sampler`: A sampler object that defines how to sample subgraphs
- `device`: The device to place the samples on (CPU/GPU)
- `use_ddp`: Whether to use Distributed Data Parallel (DDP) for multi-GPU training
- `use_uva`: Whether to use Unified Virtual Addressing to directly sample from CPU to GPU
- `batch_size`, `drop_last`, `shuffle`: Standard data loading parameters

Sources: [python/dgl/dataloading/dataloader.py:788-906](). [python/dgl/dataloading/dataloader.py:924-970]()

### Tensorized Datasets

DGL implements specialized dataset classes for efficient tensor handling:

1. **TensorizedDataset** ([python/dgl/dataloading/dataloader.py:191-242]()): Wraps indices as tensors for efficient iteration.
2. **DDPTensorizedDataset** ([python/dgl/dataloading/dataloader.py:255-339]()): Extension of TensorizedDataset for distributed training.

These classes optimize the data loading process by:
- Keeping data in tensor form to reduce overhead
- Handling tensor division across workers
- Supporting shuffle operations efficiently

Sources: [python/dgl/dataloading/dataloader.py:191-242](). [python/dgl/dataloading/dataloader.py:255-339]()

### Prefetching Mechanism

The DataLoader includes a sophisticated prefetching mechanism to overlap computation and data loading:

```mermaid
flowchart TD
    Iterator["DataLoader Iterator"]
    Prefetcher["_PrefetchingIter"]
    Queue["Queue"]
    Thread["Prefetcher Thread"]
    GPU["GPU Processing"]
    
    Iterator --> Prefetcher
    Prefetcher --> Queue
    Thread --> Queue
    Prefetcher --> GPU
    
    subgraph "Prefetching Process"
        Thread --> Batch["Get Batch"]
        Batch --> Features["Prefetch Features"]
        Features --> Transfer["Transfer to Device"]
        Transfer --> Queue
    end
```

The prefetching system consists of:
- `_PrefetchingIter` ([python/dgl/dataloading/dataloader.py:623-718]()): Manages the prefetching process
- Feature fetching functions that load node and edge features asynchronously
- Optional thread-based prefetching for additional parallelism
- CUDA stream management for GPU processing

Sources: [python/dgl/dataloading/dataloader.py:623-718](). [python/dgl/dataloading/dataloader.py:472-513]()

## Data Flow

The overall data flow through the DataLoader is as follows:

```mermaid
sequenceDiagram
    participant User
    participant DL as DataLoader
    participant DS as TensorizedDataset
    participant Iter as _PrefetchingIter
    participant Graph
    
    User->>DL: Create with graph, indices, sampler
    activate DL
    DL->>DS: Create dataset with indices
    DL->>Iter: Create prefetching iterator
    DL-->>User: Return initialized DataLoader
    deactivate DL
    
    User->>DL: Iterate (for batch in dataloader)
    activate DL
    DL->>Iter: __next__()
    activate Iter
    Iter->>DS: Get batch indices
    DS-->>Iter: Return indices batch
    Iter->>Graph: Sample subgraph using indices
    Graph-->>Iter: Return subgraph
    Iter->>Graph: Prefetch features
    Graph-->>Iter: Return features
    Iter->>Iter: Assign features to subgraph
    Iter-->>DL: Return complete batch
    deactivate Iter
    DL-->>User: Return batch
    deactivate DL
    
    User->>User: Process batch with GNN
```

This data flow enables efficient sampling and feature fetching, which is critical for training GNNs on large graphs.

Sources: [python/dgl/dataloading/dataloader.py:623-718](). [python/dgl/dataloading/dataloader.py:788-906]()

## Feature Prefetching

A key optimization in the DataLoader is feature prefetching, which loads node and edge features ahead of time to reduce training latency:

```mermaid
flowchart LR
    subgraph "Feature Prefetching"
        direction TB
        Subgraph["Sampled Subgraph"]
        LazyFeats["LazyFeature Objects"]
        Prefetch["_prefetch_for_subgraph()"]
        Storage["Parent Graph Storage"]
        Features["Loaded Features"]
        
        Subgraph --> LazyFeats
        LazyFeats --> Prefetch
        Prefetch --> Storage
        Storage --> Features
        Features --> Subgraph
    end
    
    subgraph "Optimizations"
        direction TB
        GPUCache["GPU Cache"]
        PinnedMem["Pinned Memory"]
        Threads["Async Threads"]
        Streams["CUDA Streams"]
        
        GPUCache -.-> Features
        PinnedMem -.-> Features
        Threads -.-> Prefetch
        Streams -.-> Prefetch
    end
```

The prefetching system uses several techniques:
- LazyFeature objects that defer feature loading until needed
- GPU caching for frequently accessed features
- Pinned memory for faster CPU-to-GPU transfers
- Asynchronous threads for parallel fetching
- CUDA streams for overlapping computation and data transfer

Sources: [python/dgl/dataloading/dataloader.py:372-413](). [python/dgl/dataloading/dataloader.py:426-485]()

## Device Placement and Optimization

The DataLoader offers several options for device placement and optimization:

| Feature | Description | When to Use |
|---------|-------------|------------|
| `device` parameter | Specifies target device for samples | Always needed for GPU training |
| `use_uva` | Uses Unified Virtual Addressing | When graph is on CPU but computation on GPU |
| `pin_prefetcher` | Uses pinned memory for feature transfer | When graph is on CPU and device is GPU |
| `use_prefetch_thread` | Creates a dedicated prefetching thread | For overlapping computation and I/O |
| `use_alternate_streams` | Uses alternate CUDA streams | For overlapping CUDA operations |
| `gpu_cache` | Caches features on GPU | For repeatedly accessed features |

Choosing the right combination of these options depends on your hardware, graph size, and training requirements.

Sources: [python/dgl/dataloading/dataloader.py:796-864](). [python/dgl/dataloading/dataloader.py:924-982]()

## Distributed Training Support

The DataLoader includes built-in support for distributed training with PyTorch's Distributed Data Parallel (DDP):

```mermaid
flowchart TD
    subgraph "Single Machine Training"
        DL["DataLoader"]
        TD["TensorizedDataset"]
        DL --> TD
    end
    
    subgraph "Distributed Training"
        DDL["DataLoader(use_ddp=True)"]
        DDPTD["DDPTensorizedDataset"]
        Rank0["Rank 0 Process"]
        Rank1["Rank 1 Process"]
        RankN["Rank N Process"]
        
        DDL --> DDPTD
        DDPTD --> Rank0
        DDPTD --> Rank1
        DDPTD --> RankN
        
        Rank0 --> Shard0["Data Shard 0"]
        Rank1 --> Shard1["Data Shard 1"]
        RankN --> ShardN["Data Shard N"]
    end
```

When `use_ddp=True`, the DataLoader:
- Creates a DDPTensorizedDataset instead of a regular TensorizedDataset
- Divides the indices across processes based on rank and world size
- Ensures each process gets a distinct shard of the data
- Maintains proper shuffling within each shard

Sources: [python/dgl/dataloading/dataloader.py:255-339](). [python/dgl/dataloading/dataloader.py:817-826]()

## Usage Examples

Here's how to use the DataLoader for node classification with neighbor sampling:

```python
# Create a sampler
sampler = dgl.dataloading.MultiLayerNeighborSampler([15, 10, 5])

# Create a DataLoader for node classification
dataloader = dgl.dataloading.DataLoader(
    graph,                   # The graph to sample from
    train_node_ids,          # The nodes to train on
    sampler,                 # The sampler
    batch_size=1024,         # Batch size
    shuffle=True,            # Shuffle the nodes
    drop_last=False,         # Don't drop the last batch
    num_workers=4,           # Use 4 worker processes
    device=torch.device('cuda:0')  # Put samples on GPU
)

# Training loop
for input_nodes, output_nodes, blocks in dataloader:
    # blocks is a list of message flow graphs
    # input_nodes contains the input features
    # output_nodes contains the output labels
    pred = model(blocks, input_nodes.features)
    loss = loss_function(pred, output_nodes.labels)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()
```

For distributed training:

```python
# Create a DataLoader with DDP support
dataloader = dgl.dataloading.DataLoader(
    graph, train_nodes, sampler,
    use_ddp=True,            # Enable DDP
    batch_size=1024,
    shuffle=True,
    drop_last=False,
    num_workers=4,
    device=torch.device('cuda')
)
```

Sources: [python/dgl/dataloading/dataloader.py:873-906]()

## Tips for Optimal Performance

1. **Device Selection**:
   - If the graph fits on GPU, put both graph and DataLoader on GPU
   - If the graph only fits on CPU but computation on GPU, use `use_uva=True`
   - Otherwise, keep graph on CPU and use DataLoader device as GPU

2. **Feature Prefetching**:
   - Enable `use_prefetch_thread=True` for overlapping computation and I/O
   - Enable `pin_prefetcher=True` for faster CPU-to-GPU transfers
   - Use `gpu_cache` for frequently accessed features

3. **Workers**:
   - For graph on GPU, use `num_workers=0` (no multiprocessing)
   - For graph on CPU, `num_workers>0` can help with CPU preprocessing

4. **Batch Size**:
   - Larger batch sizes improve throughput but use more memory
   - Balance based on your hardware constraints

Sources: [python/dgl/dataloading/dataloader.py:907-922]()

## Internal Implementation Details

The DataLoader implementation includes several specialized components:

1. **CollateWrapper** ([python/dgl/dataloading/dataloader.py:722-740]()): Wraps the collate function to properly handle graph data structures.

2. **_TensorizedDatasetIter** ([python/dgl/dataloading/dataloader.py:54-106]()): Efficient iterator for tensorized datasets.

3. **Feature handling functions**:
   - `_prefetch_for_subgraph` ([python/dgl/dataloading/dataloader.py:426-448]()): Prefetches features for subgraphs.
   - `_prefetch` ([python/dgl/dataloading/dataloader.py:487-513]()): General prefetching function.
   - `_assign_for` ([python/dgl/dataloading/dataloader.py:516-529]()): Assigns prefetched features to the proper locations.

4. **Parent-child graph handling**:
   - `remove_parent_storage_columns` ([python/dgl/dataloading/dataloader.py:576-597]()): Removes parent storage references for IPC.
   - `restore_parent_storage_columns` ([python/dgl/dataloading/dataloader.py:600-620]()): Restores parent storage references.

These components work together to create an efficient data loading pipeline for graph neural networks.

Sources: [python/dgl/dataloading/dataloader.py:54-106](). [python/dgl/dataloading/dataloader.py:722-740](). [python/dgl/dataloading/dataloader.py:426-529]()

## Summary

The DGL DataLoader is a critical component for efficient training of graph neural networks. It extends PyTorch's DataLoader with graph-specific optimizations, including:

- Efficient subgraph sampling
- Feature prefetching
- GPU acceleration
- Distributed training support

By understanding and properly configuring the DataLoader, you can significantly improve the performance of your GNN training pipelines, especially for large graphs.

Sources: [python/dgl/dataloading/dataloader.py:788-906]()

---

# Page: Built-in Datasets

# Built-in Datasets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.data.rst](docs/source/api/python/dgl.data.rst)
- [docs/source/guide/data-loadcsv.rst](docs/source/guide/data-loadcsv.rst)
- [examples/pytorch/mixhop/README.md](examples/pytorch/mixhop/README.md)
- [examples/pytorch/mixhop/main.py](examples/pytorch/mixhop/main.py)
- [python/dgl/data/__init__.py](python/dgl/data/__init__.py)
- [python/dgl/data/adapter.py](python/dgl/data/adapter.py)
- [python/dgl/data/bitcoinotc.py](python/dgl/data/bitcoinotc.py)
- [python/dgl/data/citation_graph.py](python/dgl/data/citation_graph.py)
- [python/dgl/data/cluster.py](python/dgl/data/cluster.py)
- [python/dgl/data/csv_dataset.py](python/dgl/data/csv_dataset.py)
- [python/dgl/data/csv_dataset_base.py](python/dgl/data/csv_dataset_base.py)
- [python/dgl/data/dgl_dataset.py](python/dgl/data/dgl_dataset.py)
- [python/dgl/data/gdelt.py](python/dgl/data/gdelt.py)
- [python/dgl/data/gindt.py](python/dgl/data/gindt.py)
- [python/dgl/data/icews18.py](python/dgl/data/icews18.py)
- [python/dgl/data/karate.py](python/dgl/data/karate.py)
- [python/dgl/data/lrgb.py](python/dgl/data/lrgb.py)
- [python/dgl/data/pattern.py](python/dgl/data/pattern.py)
- [python/dgl/data/ppi.py](python/dgl/data/ppi.py)
- [python/dgl/data/qm7b.py](python/dgl/data/qm7b.py)
- [python/dgl/data/qm9.py](python/dgl/data/qm9.py)
- [python/dgl/data/qm9_edge.py](python/dgl/data/qm9_edge.py)
- [python/dgl/data/reddit.py](python/dgl/data/reddit.py)
- [python/dgl/data/superpixel.py](python/dgl/data/superpixel.py)
- [python/dgl/data/synthetic.py](python/dgl/data/synthetic.py)
- [python/dgl/data/tree.py](python/dgl/data/tree.py)
- [python/dgl/data/tu.py](python/dgl/data/tu.py)
- [python/dgl/data/utils.py](python/dgl/data/utils.py)
- [python/dgl/data/zinc.py](python/dgl/data/zinc.py)
- [python/dgl/nn/pytorch/explain/gnnexplainer.py](python/dgl/nn/pytorch/explain/gnnexplainer.py)
- [python/dgl/nn/pytorch/network_emb.py](python/dgl/nn/pytorch/network_emb.py)
- [tests/integration/test_data.py](tests/integration/test_data.py)
- [tests/python/common/data/test_data.py](tests/python/common/data/test_data.py)

</details>



This page provides a comprehensive overview of the built-in datasets available in the Deep Graph Library (DGL). These datasets cover a wide range of graph-based machine learning tasks including node classification, link prediction, and graph classification. The datasets are implemented with a consistent interface to facilitate easy benchmarking and experimentation with graph neural networks.

For information about loading your own data from CSV files, see [Loading data from CSV files](#2.5).

## Dataset Base Classes

DGL provides two foundational classes for datasets:

1. **DGLDataset**: An abstract base class that defines the interface for all datasets.
2. **DGLBuiltinDataset**: A specialized class for built-in datasets that handles downloading and extracting data.

```mermaid
classDiagram
    class DGLDataset {
        +__init__(name, url, raw_dir, save_dir, hash_key, force_reload, verbose, transform)
        +process() abstract
        +has_cache() 
        +save()
        +load()
        +__getitem__(idx) abstract
        +__len__() abstract
    }
    
    class DGLBuiltinDataset {
        +__init__(name, url, raw_dir, hash_key, force_reload, verbose, transform)
        +download()
    }
    
    DGLDataset <|-- DGLBuiltinDataset
```

All datasets in DGL follow a standard workflow for data loading:

```mermaid
flowchart TB
    A["__init__() called"] --> B{"has_cache()?"}
    B -->|"Yes"| C["load() cached data"]
    B -->|"No"| D["download() raw data"]
    D --> E["process() the data"]
    E --> F["save() processed data"]
    C --> G["Dataset ready for use"]
    F --> G
    
    G --> H["__getitem__(idx)"]
    G --> I["__len__()"]
```

Sources: [python/dgl/data/dgl_dataset.py:15-295](). [python/dgl/data/dgl_dataset.py:295-350]()

## Dataset Categories

DGL's built-in datasets can be categorized into three main types based on the learning task:

```mermaid
flowchart TD
    subgraph "DGL Built-in Datasets"
        NP["Node Prediction Datasets"]
        EP["Edge Prediction Datasets"]
        GP["Graph Prediction Datasets"]
    end
    
    NP --> NP1["Citation Networks\n(Cora, Citeseer, Pubmed)"]
    NP --> NP2["Social Networks\n(Reddit, Karate Club)"]
    NP --> NP3["Co-purchase Networks\n(Amazon, Co-author)"]
    NP --> NP4["Biological Networks\n(PPI)"]
    
    EP --> EP1["Knowledge Graphs\n(FB15k, WN18)"]
    EP --> EP2["Temporal Graphs\n(ICEWS18, GDELT)"]
    EP --> EP3["Financial Networks\n(BitcoinOTC)"]
    
    GP --> GP1["Molecular Graphs\n(QM7b, QM9, TUDataset)"]
    GP --> GP2["Benchmark Datasets\n(PATTERN, CLUSTER)"]
    GP --> GP3["Text Graphs\n(SST)"]
```

Sources: [docs/source/api/python/dgl.data.rst:20-116](). [python/dgl/data/__init__.py:8-85]()

## Node Prediction Datasets

Node prediction datasets are used for tasks where the goal is to predict properties of nodes, such as their class labels.

### Citation Networks

Citation network datasets are among the most commonly used benchmarks for node classification. In these datasets:
- Nodes represent scientific publications
- Edges represent citation relationships
- Features are derived from the publications' content
- The task is to predict the category of a publication

**Key Citation Network Datasets:**

| Dataset | Nodes | Edges | Features | Classes | Train/Val/Test Split |
|---------|-------|-------|----------|---------|---------------------|
| Cora | 2,708 | 10,556 | 1,433 | 7 | 140/500/1,000 |
| Citeseer | 3,327 | 9,228 | 3,703 | 6 | 120/500/1,000 |
| Pubmed | 19,717 | 88,651 | 500 | 3 | 60/500/1,000 |

Example usage:

```python
from dgl.data import CoraGraphDataset

# Load the dataset
dataset = CoraGraphDataset()

# Get the graph
g = dataset[0]  # Cora contains a single graph

# Access node features and labels
features = g.ndata['feat']
labels = g.ndata['label']

# Access train/val/test masks
train_mask = g.ndata['train_mask']
val_mask = g.ndata['val_mask']
test_mask = g.ndata['test_mask']
```

Sources: [python/dgl/data/citation_graph.py:48-320](). [python/dgl/data/citation_graph.py:340-453](). [python/dgl/data/citation_graph.py:455-566](). [python/dgl/data/citation_graph.py:573-686]()

### Social Networks

**Reddit**:
- A large social network constructed from Reddit posts
- Nodes: 232,965 posts
- Edges: 114,615,892 connections (shared users between posts)
- Features: 602-dimensional vectors
- Classes: 41 subreddit communities
- Split: 153,431 training, 23,831 validation, 55,703 test samples

**Karate Club**:
- A small social network representing Zachary's karate club
- Nodes: 34 members
- Edges: 156 interactions
- Classes: 2 communities (after club split)

Sources: [python/dgl/data/reddit.py:24-223](). [python/dgl/data/karate.py:14-98]()

### Other Node Prediction Datasets

DGL provides several other node prediction datasets:

- **Amazon Co-Purchase Networks**: Datasets of products connected by "frequently bought together" relationships
- **Coauthor Networks**: Academic collaboration networks
- **Wiki Networks**: Wikipedia article networks with co-editing relationships
- **Protein-Protein Interaction (PPI)**: Biological networks with proteins as nodes and interactions as edges

Sources: [python/dgl/data/__init__.py:26-35](). [python/dgl/data/ppi.py:15-135]()

## Edge Prediction Datasets

Edge prediction datasets are used for tasks where the goal is to predict the existence or properties of edges between nodes.

### Knowledge Graphs

Knowledge graph datasets contain entities (nodes) and their relationships (edges) with different types:

- **FB15k/FB15k237**: Subset of Freebase knowledge graph
- **WN18**: Subset of WordNet knowledge graph

### Temporal Graphs

Temporal graph datasets store interactions between entities that occur over time:

- **ICEWS18**: International Crisis Early Warning System events (2018)
- **GDELT**: Global Database of Events, Language, and Tone (Jan 2018)

### Financial Networks

- **BitcoinOTC**: A who-trusts-whom network of Bitcoin users on the OTC platform

Sources: [python/dgl/data/__init__.py:36-40](). [python/dgl/data/gdelt.py:12-136](). [python/dgl/data/bitcoinotc.py:15-176](). [python/dgl/data/icews18.py:12-128]()

## Graph Prediction Datasets

Graph prediction datasets are used for tasks where the goal is to predict properties of entire graphs.

### Molecular Graphs

Molecular datasets represent molecules as graphs where:
- Nodes represent atoms
- Edges represent chemical bonds
- The task is to predict molecular properties

**Key Molecular Datasets:**

| Dataset | Graphs | Task | Node Features | Edge Features |
|---------|--------|------|--------------|--------------|
| QM7b | 7,211 | Regression (14 targets) | Atomic number | Coulomb matrix |
| QM9 | 130,831 | Regression (12 targets) | Atomic number | Distance-based |
| QM9Edge | 130,831 | Regression (19 targets) | 11D atom features | 4D bond features |
| TUDataset | Varies | Classification | Varies | Varies |

Example usage:

```python
from dgl.data import QM9Dataset

# Load QM9 dataset with specific target properties
dataset = QM9Dataset(label_keys=['mu', 'gap'])

# Access graph and label
graph, label = dataset[0]
```

Sources: [python/dgl/data/qm7b.py:13-207](). [python/dgl/data/qm9.py:15-324](). [python/dgl/data/qm9_edge.py:14-394](). [python/dgl/data/tu.py:14-533]()

### Text and Tree Graphs

- **SSTDataset (Stanford Sentiment Treebank)**: Parse trees of sentences with sentiment labels at each node

### Benchmark Datasets

- **PATTERN**: Synthetic dataset for graph pattern recognition
- **CLUSTER**: Synthetic dataset for graph clustering
- **BA2MotifDataset**: Synthetic dataset containing BA graphs with specific motifs

Sources: [python/dgl/data/tree.py:31-305](). [python/dgl/data/pattern.py:8-105](). [python/dgl/data/cluster.py:8-105](). [python/dgl/data/synthetic.py:245-400]()

## Dataset Adapters

DGL provides dataset adapters that can repurpose datasets for different tasks:

```mermaid
flowchart LR
    subgraph "Dataset Adapters"
        A["AsNodePredDataset"] 
        B["AsLinkPredDataset"]
        C["AsGraphPredDataset"]
    end
    
    D["Original Dataset"] --> A
    D --> B
    D --> C
    
    A --> A1["Node Classification Task"]
    B --> B1["Link Prediction Task"]
    C --> C1["Graph Classification Task"]
```

- **AsNodePredDataset**: Converts a dataset for node prediction tasks with train/val/test splits
- **AsLinkPredDataset**: Converts a dataset for link prediction tasks
- **AsGraphPredDataset**: Converts a dataset for graph prediction tasks with train/val/test splits

Example usage:

```python
from dgl.data import TUDataset, AsGraphPredDataset

# Original dataset
original_dataset = TUDataset('ENZYMES')

# Converted dataset for graph prediction with 80/10/10 split
graph_dataset = AsGraphPredDataset(original_dataset, [0.8, 0.1, 0.1])

# Access train/val/test indices
train_idx = graph_dataset.train_idx
val_idx = graph_dataset.val_idx
test_idx = graph_dataset.test_idx
```

Sources: [python/dgl/data/adapter.py:18-642](). [tests/integration/test_data.py:166-215]()

## Loading and Using Datasets

All built-in datasets follow a consistent interface:

```python
# Import dataset
from dgl.data import CoraGraphDataset

# Create dataset instance
dataset = CoraGraphDataset()

# Get the number of graphs in the dataset
num_graphs = len(dataset)

# Access the first graph and its label
graph, label = dataset[0]  # Some datasets return only the graph

# Access node/edge features
node_features = graph.ndata['feat']
edge_features = graph.edata.get('feat', None)  # Not all graphs have edge features

# Dataset-specific properties
num_classes = dataset.num_classes
```

### Common Dataset Attributes

Most datasets provide these attributes:

- `num_classes`: Number of classes for classification tasks
- `num_labels`: (Deprecated) Alias for `num_classes`
- Specialized attributes for specific dataset types (e.g., `vocab` for text datasets)

### Applying Transformations

You can apply transformations to graphs in a dataset:

```python
import dgl
from dgl.data import CoraGraphDataset

# Create a dataset with a transform that adds self-loops
transform = dgl.AddSelfLoop()
dataset = CoraGraphDataset(transform=transform)

# The transformation is applied when accessing the graph
g = dataset[0]  # Self-loops are added here
```

Sources: [python/dgl/data/__init__.py:93-112](). [tests/python/common/data/test_data.py:130-166]()

## Dataset Internals

When you create a dataset instance, DGL follows this process:

```mermaid
flowchart TD
    A["Create dataset instance"] --> B{"Dataset cached?"}
    B -->|"Yes"| C["Load processed data"]
    B -->|"No"| D["Download raw data"]
    D --> E["Process data"]
    E --> F["Save processed data"]
    C --> G["Dataset ready to use"]
    F --> G
```

The dataset lifecycle involves:
1. **Downloading**: Fetching raw data from a URL if needed
2. **Processing**: Converting raw data into DGL graphs with features and labels
3. **Caching**: Saving processed data to disk for faster loading in the future
4. **Loading**: Retrieving processed data from the cache

Sources: [python/dgl/data/dgl_dataset.py:172-207](). [python/dgl/data/utils.py:110-216]()

## CSV Datasets

For loading your own data from CSV files, DGL provides the `CSVDataset` class. This is covered in detail in [Loading data from CSV files](#2.5).

Sources: [python/dgl/data/csv_dataset.py:11-214](). [docs/source/guide/data-loadcsv.rst:1-345]()

## Table of Supported Datasets

Here's a summary of the main built-in datasets in DGL:

| Dataset | Category | Task | Nodes | Edges | Features | Classes |
|---------|----------|------|-------|-------|----------|---------|
| Cora | Node Prediction | Classification | 2,708 | 10,556 | 1,433 | 7 |
| Citeseer | Node Prediction | Classification | 3,327 | 9,228 | 3,703 | 6 |
| Pubmed | Node Prediction | Classification | 19,717 | 88,651 | 500 | 3 |
| Reddit | Node Prediction | Classification | 232,965 | 114,615,892 | 602 | 41 |
| PPI | Node Prediction | Classification | ~2,372 per graph | Varies | 50 | 121 |
| KarateClub | Node Prediction | Classification | 34 | 156 | - | 2 |
| FB15k/FB15k237 | Edge Prediction | Link Prediction | Varies | Varies | - | - |
| WN18 | Edge Prediction | Link Prediction | Varies | Varies | - | - |
| ICEWS18 | Edge Prediction | Temporal Prediction | Varies | Varies | - | - |
| GDELT | Edge Prediction | Temporal Prediction | Varies | Varies | - | - |
| BitcoinOTC | Edge Prediction | Fraud Detection | 5,881 | 35,592 | - | - |
| QM7b | Graph Prediction | Regression | ~15 per graph | ~245 per graph | - | 14 targets |
| QM9 | Graph Prediction | Regression | Varies | Varies | - | 12 targets |
| TUDataset | Graph Prediction | Classification | Varies | Varies | Varies | Varies |
| SST | Graph Prediction | Classification | Varies | Varies | - | 5 |
| PATTERN | Graph Prediction | Classification | Varies | Varies | - | 2 |
| CLUSTER | Graph Prediction | Classification | Varies | Varies | - | 6 |

Sources: [docs/source/api/python/dgl.data.rst:20-116](). [python/dgl/data/__init__.py:8-85]()

---

# Page: GraphBolt

# GraphBolt

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphbolt/include/graphbolt/cuda_sampling_ops.h](graphbolt/include/graphbolt/cuda_sampling_ops.h)
- [graphbolt/include/graphbolt/fused_csc_sampling_graph.h](graphbolt/include/graphbolt/fused_csc_sampling_graph.h)
- [graphbolt/include/graphbolt/fused_sampled_subgraph.h](graphbolt/include/graphbolt/fused_sampled_subgraph.h)
- [graphbolt/src/cuda/expand_indptr.cu](graphbolt/src/cuda/expand_indptr.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.cu](graphbolt/src/cuda/extension/gpu_graph_cache.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.h](graphbolt/src/cuda/extension/gpu_graph_cache.h)
- [graphbolt/src/cuda/insubgraph.cu](graphbolt/src/cuda/insubgraph.cu)
- [graphbolt/src/cuda/neighbor_sampler.cu](graphbolt/src/cuda/neighbor_sampler.cu)
- [graphbolt/src/expand_indptr.cc](graphbolt/src/expand_indptr.cc)
- [graphbolt/src/expand_indptr.h](graphbolt/src/expand_indptr.h)
- [graphbolt/src/fused_csc_sampling_graph.cc](graphbolt/src/fused_csc_sampling_graph.cc)
- [graphbolt/src/index_select.cc](graphbolt/src/index_select.cc)
- [graphbolt/src/index_select.h](graphbolt/src/index_select.h)
- [graphbolt/src/python_binding.cc](graphbolt/src/python_binding.cc)
- [graphbolt/src/utils.h](graphbolt/src/utils.h)
- [python/dgl/graphbolt/dataloader.py](python/dgl/graphbolt/dataloader.py)
- [python/dgl/graphbolt/feature_fetcher.py](python/dgl/graphbolt/feature_fetcher.py)
- [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](python/dgl/graphbolt/impl/fused_csc_sampling_graph.py)
- [python/dgl/graphbolt/impl/gpu_graph_cache.py](python/dgl/graphbolt/impl/gpu_graph_cache.py)
- [python/dgl/graphbolt/impl/in_subgraph_sampler.py](python/dgl/graphbolt/impl/in_subgraph_sampler.py)
- [python/dgl/graphbolt/impl/neighbor_sampler.py](python/dgl/graphbolt/impl/neighbor_sampler.py)
- [python/dgl/graphbolt/impl/uniform_negative_sampler.py](python/dgl/graphbolt/impl/uniform_negative_sampler.py)
- [python/dgl/graphbolt/minibatch_transformer.py](python/dgl/graphbolt/minibatch_transformer.py)
- [python/dgl/graphbolt/negative_sampler.py](python/dgl/graphbolt/negative_sampler.py)
- [python/dgl/graphbolt/subgraph_sampler.py](python/dgl/graphbolt/subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py](tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py)
- [tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py](tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py)
- [tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py](tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_negative_sampler.py](tests/python/pytorch/graphbolt/impl/test_negative_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py](tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py)
- [tests/python/pytorch/graphbolt/test_dataloader.py](tests/python/pytorch/graphbolt/test_dataloader.py)
- [tests/python/pytorch/graphbolt/test_feature_fetcher.py](tests/python/pytorch/graphbolt/test_feature_fetcher.py)
- [tests/python/pytorch/graphbolt/test_subgraph_sampler.py](tests/python/pytorch/graphbolt/test_subgraph_sampler.py)

</details>



GraphBolt is DGL's high-performance graph sampling and data loading system designed to accelerate graph neural network (GNN) training and inference. It provides efficient techniques for sampling subgraphs from large graphs and loading their associated features with optimizations for both CPU and GPU environments.

## Purpose and Scope

This document describes GraphBolt's architecture, key components, and optimization techniques. GraphBolt is specifically designed to address performance bottlenecks in graph sampling and data loading, which are often the main computational bottlenecks in GNN training pipelines.

For information about the overall DGL framework, see the [Overview](#1). For details on core DGL data structures like DGLGraph, see [DGLGraph](#2.1). For distributed processing capabilities, see [Distributed Processing](#4).

## System Architecture

GraphBolt consists of several integrated components that work together to provide an optimized sampling and data loading pipeline:

```mermaid
graph TD
    subgraph "Core Components"
        FCSC["FusedCSCSamplingGraph<br>(Graph Structure)"]
        NS["NeighborSampler<br>(Graph Sampling)"]
        FF["FeatureFetcher<br>(Feature Management)"]
        DL["DataLoader<br>(Pipeline Management)"]
        IS["ItemSampler<br>(Minibatch Generation)"]
        ISG["InSubgraphSampler<br>(Induced Subgraphs)"]
        NegS["NegativeSampler<br>(Link Prediction)"]
    end
    
    subgraph "Optimization Components"
        GPU["GPU Acceleration"]
        UVA["Unified Virtual Addressing"]
        Async["Asynchronous Operations"]
        Coop["Cooperative Minibatching"]
        Pin["Memory Pinning"]
    end
    
    subgraph "Memory Management"
        GC["GPU Graph Cache"]
        FC["Feature Cache"]
    end
    
    FCSC --> NS
    FCSC --> ISG
    IS --> NS
    IS --> ISG
    IS --> NegS
    NS --> FF
    ISG --> FF
    NegS --> FF
    FF --> DL
    
    NS --> GPU
    NS --> UVA
    NS --> Async
    NS --> Coop
    FF --> UVA
    FF --> Async
    FF --> Coop
    DL --> Async
    
    FCSC --> GC
    FF --> FC
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](). [python/dgl/graphbolt/impl/neighbor_sampler.py](). [python/dgl/graphbolt/feature_fetcher.py](). [python/dgl/graphbolt/dataloader.py](). [graphbolt/src/cuda/extension/gpu_graph_cache.cu]()

## Data Flow Pipeline

GraphBolt's data flow pipeline is designed for efficient processing of graph data with minimal overhead:

```mermaid
flowchart LR
    subgraph "Input"
        Graph["Graph Structure<br>(FusedCSCSamplingGraph)"]
        Seeds["Seed Nodes/Edges<br>(ItemSet)"]
        FS["Feature Store"]
    end
    
    subgraph "Sampling & Processing"
        IS["ItemSampler"]
        NS["NeighborSampler"]
        Neg["NegativeSampler"]
        InSub["InSubgraphSampler"]
    end
    
    subgraph "Feature Loading & Optimization"
        FF["FeatureFetcher"]
        DL["DataLoader<br>(Multiprocessing)"]
        Copy["Device Transfer<br>(CopyTo)"]
    end
    
    Graph --> NS
    Graph --> InSub
    Graph --> Neg
    Seeds --> IS
    IS --> NS
    IS --> InSub
    IS --> Neg
    
    NS --> FF
    InSub --> FF
    Neg --> FF
    
    FS --> FF
    FF --> DL
    DL --> Copy
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191](). [python/dgl/graphbolt/impl/neighbor_sampler.py:640-743]()

## Core Data Structures

### FusedCSCSamplingGraph

The `FusedCSCSamplingGraph` is GraphBolt's primary graph data structure optimized for sampling operations. It represents graphs in Compressed Sparse Column (CSC) format which is efficient for neighbor sampling.

Key features:
- Supports both homogeneous and heterogeneous graphs
- Provides efficient graph sampling operations
- Stores node and edge attributes
- Optimized memory layout for sampling operations
- GPU acceleration capabilities

```mermaid
classDiagram
    class FusedCSCSamplingGraph {
        +csc_indptr: torch.tensor
        +indices: torch.tensor
        +node_type_offset: torch.tensor
        +type_per_edge: torch.tensor
        +node_type_to_id: Dict
        +edge_type_to_id: Dict
        +node_attributes: Dict
        +edge_attributes: Dict
        +in_subgraph()
        +sample_neighbors()
        +add_node_attribute()
        +add_edge_attribute()
    }
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:54-871](). [graphbolt/include/graphbolt/fused_csc_sampling_graph.h:63-170]()

### Samplers 

GraphBolt provides various samplers for different graph sampling needs:

1. **NeighborSampler**: Samples neighbors of seed nodes with configurable fan-out
2. **LayerNeighborSampler**: Specialized neighbor sampler that manages layer dependencies
3. **InSubgraphSampler**: Samples induced subgraphs from seed nodes
4. **NegativeSampler**: Generates negative samples for link prediction tasks

```mermaid
classDiagram
    class SubgraphSampler {
        +sampling_stages()
        #_preprocess()
        #_postprocess()
    }
    
    class NeighborSampler {
        +fanouts: List
        +replace: bool
        +prob_name: str
        +deduplicate: bool
    }
    
    class LayerNeighborSampler {
        +layer_dependency: bool
    }
    
    class InSubgraphSampler {
    }
    
    class NegativeSampler {
        +negative_ratio: int
    }
    
    SubgraphSampler <|-- NeighborSampler
    SubgraphSampler <|-- InSubgraphSampler
    NeighborSampler <|-- LayerNeighborSampler
```

Sources: [python/dgl/graphbolt/subgraph_sampler.py:101-168](). [python/dgl/graphbolt/impl/neighbor_sampler.py:783-832](). [python/dgl/graphbolt/impl/in_subgraph_sampler.py:15-32](). [python/dgl/graphbolt/negative_sampler.py:14-37]()

## Sampling Process

The sampling process in GraphBolt involves generating subgraphs from a larger graph based on defined sampling strategies:

```mermaid
flowchart TD
    subgraph "Input"
        seeds["Seed Nodes"]
        fanouts["Fanouts per Layer"]
    end
    
    subgraph "NeighborSampler Process"
        subgraph "For each layer"
            sample["Sample Per Layer<br>(SamplePerLayer)"]
            compact["Compact Per Layer<br>(CompactPerLayer)"]
        end
    end
    
    subgraph "Output"
        subgraph["SampledSubgraph"]
        input_nodes["Input Nodes"]
    end
    
    seeds --> sample
    fanouts --> sample
    sample --> compact
    compact --> sample
    compact --> subgraph
    compact --> input_nodes
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:256-456](). [python/dgl/graphbolt/impl/neighbor_sampler.py:744-779]()

## Feature Management

GraphBolt's feature management system efficiently loads node and edge features for sampled subgraphs:

```mermaid
flowchart TD
    subgraph "Input"
        fs["Feature Store"]
        minibatch["Minibatch with<br>Sampled Subgraphs"]
    end
    
    subgraph "FeatureFetcher"
        extract["Extract Node/Edge IDs"]
        fetch["Fetch Features<br>(Possibly Asynchronous)"]
        organize["Organize into Minibatch"]
    end
    
    subgraph "Output"
        mb["Minibatch with<br>Features"]
    end
    
    minibatch --> extract
    fs --> fetch
    extract --> fetch
    fetch --> organize
    organize --> mb
```

Sources: [python/dgl/graphbolt/feature_fetcher.py:49-100](). [python/dgl/graphbolt/feature_fetcher.py:215-252]()

## Performance Optimizations

GraphBolt includes several performance optimization techniques:

### GPU Acceleration

GraphBolt leverages GPU acceleration for graph sampling operations and feature fetching. Key optimization techniques include:

1. **GPU Graph Cache**: Caches frequently accessed parts of the graph in GPU memory
2. **CUDA-accelerated sampling**: Implements sampling algorithms directly in CUDA
3. **Asynchronous operations**: Uses CUDA streams for concurrent execution

Sources: [graphbolt/src/cuda/neighbor_sampler.cu:76-108](). [graphbolt/src/cuda/extension/gpu_graph_cache.cu]()

### Memory Management

Efficient memory management is crucial for handling large graphs:

1. **Unified Virtual Addressing (UVA)**: Allows GPU to directly access pinned CPU memory
2. **Memory pinning**: Pins CPU memory for efficient transfer to GPU
3. **Feature caching**: Intelligently caches frequently accessed features

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:272-311](). [python/dgl/graphbolt/dataloader.py:93-105]()

### Pipeline Optimizations

GraphBolt optimizes the entire data loading pipeline:

1. **Multiprocessing**: Distributes work across multiple processes
2. **Cooperative minibatching**: Efficiently shares work across GPUs in multi-GPU settings
3. **Asynchronous execution**: Overlaps computation and data movement
4. **Prefetching**: Loads data ahead of time to hide I/O latency

```mermaid
flowchart LR
    subgraph "Pre-FeatureFetcher<br>(Worker Processes)"
        IS["ItemSampler"]
        NS["NeighborSampler"]
    end
    
    subgraph "Post-FeatureFetcher<br>(Main Process)"
        FF["FeatureFetcher"]
        PT["Prefetch"]
        CP["CopyTo Device"]
    end
    
    IS --> NS
    NS --> FF
    FF --> PT
    PT --> CP
```

Sources: [python/dgl/graphbolt/dataloader.py:115-169](). [python/dgl/graphbolt/dataloader.py:78-113]()

## Working with Heterogeneous Graphs

GraphBolt provides comprehensive support for heterogeneous graphs:

1. **Node types and edge types**: Efficiently represents and processes different types
2. **Type-specific sampling**: Applies different sampling strategies per edge type
3. **Heterogeneous features**: Manages features for different node and edge types

```mermaid
graph TD
    subgraph "Heterogeneous Graph Representation"
        indptr["CSC indptr"]
        indices["indices"]
        node_type_offset["node_type_offset<br>(Type Boundaries)"]
        type_per_edge["type_per_edge<br>(Edge Type IDs)"]
        node_type_to_id["node_type_to_id<br>(Type Name → ID Map)"]
        edge_type_to_id["edge_type_to_id<br>(Type Name → ID Map)"]
    end
    
    subgraph "Heterogeneous Sampling"
        hetero_seeds["HeteroItemSet<br>(Seeds by Node Type)"]
        convert["Convert to<br>Homogeneous IDs"]
        sample["Sample in<br>Homogeneous Space"]
        revert["Revert to<br>Heterogeneous Structure"]
    end
    
    hetero_seeds --> convert
    convert --> sample
    sample --> revert
    node_type_offset --> convert
    node_type_offset --> revert
    type_per_edge --> sample
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:571-602](). [python/dgl/graphbolt/impl/neighbor_sampler.py:654-665]()

## DataLoader and Multiprocessing

GraphBolt's `DataLoader` manages the data loading pipeline with multiprocessing capabilities:

```mermaid
flowchart TD
    subgraph "DataLoader"
        MP["Multiprocessing Wrapper"]
        Prefetch["Prefetch Buffer"]
        MaxUVA["Max UVA Threads<br>Configuration"]
    end
    
    subgraph "Process Distribution"
        WID["Worker ID Assignment"]
        CopyTo["Device Transfer<br>(Non-blocking)"]
    end
    
    subgraph "Pipeline Optimization"
        Cut["Cut at FeatureFetcher"]
        Thread["Separate Thread<br>for Prefetch"]
    end
    
    MP --> WID
    Prefetch --> Thread
    MaxUVA --> NS["Neighbor Sampling"]
    MaxUVA --> FF["Feature Fetching"]
    Cut --> MP
    Thread --> CopyTo
```

Sources: [python/dgl/graphbolt/dataloader.py:78-113](). [python/dgl/graphbolt/dataloader.py:125-189]()

## Integration with DGL Ecosystem

GraphBolt integrates with the broader DGL ecosystem:

```mermaid
flowchart TD
    subgraph "DGL Core"
        DGLGraph["DGLGraph"]
        BuiltInDS["Built-in Datasets"]
    end
    
    subgraph "GraphBolt"
        FCSC["FusedCSCSamplingGraph"]
        Samplers["Samplers"]
        DataPipe["Data Pipeline"]
    end
    
    subgraph "Neural Network Modules"
        GNN["GNN Layers"]
        Models["Model Implementation"]
    end
    
    DGLGraph -->|"from_dglgraph()| FCSC
    BuiltInDS -->|"load_from()"| FCSC
    FCSC --> Samplers
    Samplers --> DataPipe
    DataPipe --> GNN
    GNN --> Models
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:21-22]()

## Conclusion

GraphBolt provides a high-performance system for graph sampling and data loading, addressing critical performance bottlenecks in GNN training. Its architecture optimizes the entire pipeline from graph storage to device transfer, with particular focus on GPU acceleration, memory efficiency, and parallel processing.

The system is designed to handle both homogeneous and heterogeneous graphs at scale, making it suitable for a wide range of graph learning applications, from small graphs that fit in memory to large graphs that require distributed processing.

---

# Page: Efficient Graph Sampling

# Efficient Graph Sampling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphbolt/include/graphbolt/continuous_seed.h](graphbolt/include/graphbolt/continuous_seed.h)
- [graphbolt/include/graphbolt/cuda_sampling_ops.h](graphbolt/include/graphbolt/cuda_sampling_ops.h)
- [graphbolt/include/graphbolt/fused_csc_sampling_graph.h](graphbolt/include/graphbolt/fused_csc_sampling_graph.h)
- [graphbolt/include/graphbolt/fused_sampled_subgraph.h](graphbolt/include/graphbolt/fused_sampled_subgraph.h)
- [graphbolt/include/graphbolt/serialize.h](graphbolt/include/graphbolt/serialize.h)
- [graphbolt/include/graphbolt/shared_memory.h](graphbolt/include/graphbolt/shared_memory.h)
- [graphbolt/src/cuda/expand_indptr.cu](graphbolt/src/cuda/expand_indptr.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.cu](graphbolt/src/cuda/extension/gpu_graph_cache.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.h](graphbolt/src/cuda/extension/gpu_graph_cache.h)
- [graphbolt/src/cuda/insubgraph.cu](graphbolt/src/cuda/insubgraph.cu)
- [graphbolt/src/cuda/neighbor_sampler.cu](graphbolt/src/cuda/neighbor_sampler.cu)
- [graphbolt/src/expand_indptr.cc](graphbolt/src/expand_indptr.cc)
- [graphbolt/src/expand_indptr.h](graphbolt/src/expand_indptr.h)
- [graphbolt/src/fused_csc_sampling_graph.cc](graphbolt/src/fused_csc_sampling_graph.cc)
- [graphbolt/src/index_select.cc](graphbolt/src/index_select.cc)
- [graphbolt/src/index_select.h](graphbolt/src/index_select.h)
- [graphbolt/src/python_binding.cc](graphbolt/src/python_binding.cc)
- [graphbolt/src/random.cc](graphbolt/src/random.cc)
- [graphbolt/src/random.h](graphbolt/src/random.h)
- [graphbolt/src/serialize.cc](graphbolt/src/serialize.cc)
- [graphbolt/src/shared_memory.cc](graphbolt/src/shared_memory.cc)
- [graphbolt/src/shared_memory_helper.cc](graphbolt/src/shared_memory_helper.cc)
- [graphbolt/src/shared_memory_helper.h](graphbolt/src/shared_memory_helper.h)
- [graphbolt/src/utils.h](graphbolt/src/utils.h)
- [python/dgl/graphbolt/dataloader.py](python/dgl/graphbolt/dataloader.py)
- [python/dgl/graphbolt/feature_fetcher.py](python/dgl/graphbolt/feature_fetcher.py)
- [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](python/dgl/graphbolt/impl/fused_csc_sampling_graph.py)
- [python/dgl/graphbolt/impl/gpu_graph_cache.py](python/dgl/graphbolt/impl/gpu_graph_cache.py)
- [python/dgl/graphbolt/impl/in_subgraph_sampler.py](python/dgl/graphbolt/impl/in_subgraph_sampler.py)
- [python/dgl/graphbolt/impl/neighbor_sampler.py](python/dgl/graphbolt/impl/neighbor_sampler.py)
- [python/dgl/graphbolt/impl/uniform_negative_sampler.py](python/dgl/graphbolt/impl/uniform_negative_sampler.py)
- [python/dgl/graphbolt/minibatch_transformer.py](python/dgl/graphbolt/minibatch_transformer.py)
- [python/dgl/graphbolt/negative_sampler.py](python/dgl/graphbolt/negative_sampler.py)
- [python/dgl/graphbolt/subgraph_sampler.py](python/dgl/graphbolt/subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py](tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py)
- [tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py](tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py)
- [tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py](tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_negative_sampler.py](tests/python/pytorch/graphbolt/impl/test_negative_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py](tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py)
- [tests/python/pytorch/graphbolt/test_dataloader.py](tests/python/pytorch/graphbolt/test_dataloader.py)
- [tests/python/pytorch/graphbolt/test_feature_fetcher.py](tests/python/pytorch/graphbolt/test_feature_fetcher.py)
- [tests/python/pytorch/graphbolt/test_subgraph_sampler.py](tests/python/pytorch/graphbolt/test_subgraph_sampler.py)

</details>



This page documents the efficient graph sampling system in DGL's GraphBolt framework. Graph sampling is a crucial technique for scaling Graph Neural Networks (GNNs) to large graphs by extracting smaller, representative subgraphs for training. This documentation covers the core sampling data structures, algorithms, and optimizations that enable high-performance graph sampling in GraphBolt.

For information about the overall GraphBolt system and its data loading pipeline, see [GraphBolt](#3) and [Data Loading Pipeline](#3.2).

## Graph Representation for Sampling

The foundation of efficient graph sampling is a memory-efficient, sampling-friendly graph representation. GraphBolt uses a compressed sparse column (CSC) format for storing graph structure.

```mermaid
graph TD
    subgraph "Graph Representation"
        CSC["CSC Format"] -->|stores| Data["Graph Structure Data"]
        Data -->|includes| Indptr["indptr - Column pointers"]
        Data -->|includes| Indices["indices - Row indices"]
        Data -->|optional| TypeInfo["Type information for heterogeneous graphs"]
        TypeInfo -->|includes| NodeTypeOffset["node_type_offset"]
        TypeInfo -->|includes| TypePerEdge["type_per_edge"]
        Data -->|optional| Attributes["Attributes"]
        Attributes -->|includes| NodeAttrs["Node attributes"]
        Attributes -->|includes| EdgeAttrs["Edge attributes"]
    end
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:54-93](), [graphbolt/src/fused_csc_sampling_graph.cc:67-78]()

### FusedCSCSamplingGraph

The central data structure for graph sampling is `FusedCSCSamplingGraph`, which stores the graph in CSC format optimized for sampling operations.

Key components:
- `indptr`: An array of indices indicating where each node's edges begin and end in the `indices` array
- `indices`: An array containing the source nodes of edges
- `node_type_offset`: (For heterogeneous graphs) Indicates ranges of node IDs for each node type
- `type_per_edge`: (For heterogeneous graphs) Indicates the type of each edge
- Various attributes for nodes and edges

```mermaid
classDiagram
    class FusedCSCSamplingGraph {
        +torch.Tensor indptr
        +torch.Tensor indices
        +torch.Tensor node_type_offset
        +torch.Tensor type_per_edge
        +Dict node_type_to_id
        +Dict edge_type_to_id
        +Dict node_attributes
        +Dict edge_attributes
        +sample_neighbors()
        +in_subgraph()
    }
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:91-506](), [graphbolt/include/graphbolt/fused_csc_sampling_graph.h:63-170]()

## Core Sampling Techniques

GraphBolt implements several sampling techniques to extract subgraphs from larger graphs efficiently.

### Neighbor Sampling

Neighbor sampling is the most common sampling method that selects a subset of neighbors for each node in the seed set.

```mermaid
flowchart TD
    start["Input: Seeds, Fanouts"] --> checkArgs["Check arguments"]
    checkArgs --> computePick["Compute number to pick for each node"]
    computePick --> sampleNeighbors["Sample neighbors based on fanouts"]
    sampleNeighbors --> createSubgraph["Create sampled subgraph"]
    createSubgraph --> convertToHetero["Convert to heterogeneous format if needed"]
    convertToHetero --> end["Return: SampledSubgraphImpl"]
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:750-864](), [python/dgl/graphbolt/impl/neighbor_sampler.py:784-832]()

The `NeighborSampler` works by:
1. Taking seed nodes and fanout values (number of neighbors to sample per node)
2. Sampling neighbors for each seed node based on the fanout
3. Creating subgraphs containing the sampled structures
4. Optionally compacting and deduplicating nodes

Key parameters and options:
- `fanouts`: Number of neighbors to sample per node (can be different for each layer)
- `replace`: Whether to sample with or without replacement
- `prob_name`: Name of edge attribute containing sampling probabilities for weighted sampling
- `deduplicate`: Whether to remove duplicate nodes in the output

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:783-830]()

### Layer-wise Sampling

Layer-wise sampling implements a multi-layer sampling approach where each layer samples from the previous layer's output.

```mermaid
graph TD
    subgraph "Layer-wise Sampling Process"
        Seeds["Seed Nodes"] --> Layer1["Layer 1 Sampling"]
        Layer1 --> Nodes1["Layer 1 Sampled Nodes"]
        Nodes1 --> Layer2["Layer 2 Sampling"]
        Layer2 --> Nodes2["Layer 2 Sampled Nodes"]
        Nodes2 --> Layer3["Layer 3 Sampling"]
        Layer3 --> OutputNodes["Final Sampled Nodes"]
    end
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:640-749](), [python/dgl/graphbolt/subgraph_sampler.py:101-154]()

### In-Subgraph Sampling

In-subgraph sampling extracts the subgraph induced by the incoming edges of the given seed nodes.

```mermaid
flowchart TD
    Seeds["Seed Nodes"] --> Extract["Extract incoming edges"]
    Extract --> Compact["Compact node IDs"]
    Compact --> Construct["Construct induced subgraph"]
    Construct --> Return["Return sampled subgraph"]
```

Sources: [python/dgl/graphbolt/impl/in_subgraph_sampler.py:14-47](), [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:507-569]()

## Sampling Process in Detail

The sampling process involves several steps orchestrated by the `SubgraphSampler` class and its specializations.

```mermaid
sequenceDiagram
    participant IS as ItemSampler
    participant SS as SubgraphSampler
    participant NS as NeighborSampler
    participant SG as SamplingGraph
    participant FF as FeatureFetcher
    
    IS->>SS: MiniBatch with seeds
    SS->>SS: Preprocess seeds
    SS->>NS: Process by layer
    loop For each layer
        NS->>SG: sample_neighbors
        SG->>NS: Return sampled edges
        NS->>NS: Compact nodes
    end
    NS->>SS: Return sampled subgraphs
    SS->>FF: MiniBatch with subgraphs
```

Sources: [python/dgl/graphbolt/subgraph_sampler.py:100-199](), [python/dgl/graphbolt/impl/neighbor_sampler.py:744-780]()

### SampledSubgraphImpl

The output of the sampling process is a `SampledSubgraphImpl` object that contains:

- `sampled_csc`: The sampled subgraph in CSC format
- `original_row_node_ids`: Mapping from compacted node IDs to original node IDs (for sources)
- `original_column_node_ids`: Mapping from compacted node IDs to original node IDs (for destinations)
- `original_edge_ids`: Mapping from sampled edge IDs to original edge IDs

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:604-748]()

## Performance Optimizations

GraphBolt implements several optimizations to accelerate graph sampling.

### GPU Acceleration

GraphBolt can leverage GPUs for accelerated sampling through:

1. CUDA kernels for graph operations
2. GPU-based neighbor selection
3. GPU graph caching

```mermaid
flowchart TD
    subgraph "GPU Sampling Acceleration"
        CUDA["CUDA Operations"] --> IndexSelect["Fast Index Selection"]
        CUDA --> Sampling["GPU Neighbor Sampling"]
        Sampling --> Random["GPU Random Number Generation"]
        CUDA --> Compact["Parallel Node Compaction"]
        CUDA --> GPUCache["GPU Graph Cache"]
    end
```

Sources: [graphbolt/src/cuda/neighbor_sampler.cu:50-108](), [graphbolt/src/cuda/extension/gpu_graph_cache.cu]()

### Graph Caching Strategies

GraphBolt implements several caching strategies to reduce memory access overhead:

1. **GPU Graph Cache**: Caches frequently accessed graph structures on the GPU
2. **UVA (Unified Virtual Addressing)**: Allows the GPU to directly access host memory
3. **Pinned Memory**: Enables faster CPU-GPU transfers

```mermaid
graph TD
    subgraph "Caching System"
        Query["Cache Query"] --> Hit{Cache Hit?}
        Hit -->|Yes| ReturnCached["Return Cached Data"]
        Hit -->|No| Fetch["Fetch From Main Memory"]
        Fetch --> Replace["Update Cache"]
        Replace --> ReturnFetched["Return Fetched Data"]
    end
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:112-139](), [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:286-313]()

### Overlapped and Asynchronous Operations

GraphBolt achieves better hardware utilization through:

1. **Overlap Fetch**: Overlap data loading with computation
2. **Asynchronous Operations**: Non-blocking sampling operations
3. **Multiple CUDA Streams**: Parallel execution of GPU operations

```mermaid
flowchart TD
    subgraph "Asynchronous Operations"
        Sample["Initiate Sampling"] --> Async["Async Execution"]
        Async --> Fork["Fork Multiple Tasks"]
        Fork --> Compute["Compute Thread"]
        Fork --> IO["I/O Thread"]
        Fork --> Transfer["Memory Transfer Thread"]
        Compute & IO & Transfer --> Join["Join Results"]
        Join --> Return["Return MiniBatch"]
    end
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:140-245](), [graphbolt/src/index_select.cc:64-75]()

### Cooperative Minibatching

GraphBolt implements cooperative minibatching for distributed sampling, which:

1. Distributes the workload across multiple workers
2. Exchanges sampled nodes between workers
3. Deduplicates nodes across workers

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:459-487](), [python/dgl/graphbolt/subgraph_sampler.py:199-294]()

## Integration with Data Pipeline

GraphBolt sampling integrates with the data loading pipeline through the DataLoader, which:

1. Manages multiprocessing
2. Schedules sampling operations
3. Controls feature fetching
4. Handles device transfers

```mermaid
flowchart TD
    subgraph "Data Pipeline"
        ItemSet["ItemSet"] --> ItemSampler["ItemSampler"]
        ItemSampler --> SubgraphSampler["SubgraphSampler"]
        SubgraphSampler --> FeatureFetcher["FeatureFetcher"]
        FeatureFetcher --> CopyTo["CopyTo Device"]
        CopyTo --> Model["GNN Model"]
    end
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191](), [python/dgl/graphbolt/feature_fetcher.py:49-83]()

## Heterogeneous Graph Sampling

GraphBolt efficiently samples from heterogeneous graphs (graphs with multiple node and edge types).

```mermaid
graph TD
    subgraph "Heterogeneous Sampling"
        Seeds["Heterogeneous Seeds"] --> Convert["Convert to Homogeneous IDs"]
        Convert --> Sample["Sample Neighbors"]
        Sample --> TypeFilter["Filter by Edge Types"]
        TypeFilter --> ConvertBack["Convert to Heterogeneous Format"]
        ConvertBack --> Return["Return Typed Subgraphs"]
    end
```

The heterogeneous sampling process involves:
1. Converting heterogeneous node IDs to homogeneous IDs
2. Sampling using the homogeneous representation
3. Tracking edge types during sampling
4. Converting results back to heterogeneous format

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:571-602](), [python/dgl/graphbolt/impl/neighbor_sampler.py:130-254]()

## Special Sampling Techniques

### Negative Sampling

GraphBolt implements negative sampling for link prediction tasks:

```mermaid
flowchart TD
    subgraph "Negative Sampling"
        PosPairs["Positive Node Pairs"] --> GenNeg["Generate Negative Pairs"]
        GenNeg --> Uniform["Uniform Negative Sampling"]
        Uniform --> Combine["Combine Positive & Negative Samples"]
        Combine --> Labels["Assign Labels (1=positive, 0=negative)"]
    end
```

Sources: [python/dgl/graphbolt/negative_sampler.py:14-63](), [python/dgl/graphbolt/impl/uniform_negative_sampler.py:11-43]()

### Temporal Sampling

GraphBolt also supports temporal sampling based on timestamps:

```mermaid
flowchart TD
    subgraph "Temporal Sampling"
        Seeds["Seeds with Timestamps"] --> TimeWindow["Apply Time Window"]
        TimeWindow --> FilterNeighbors["Filter Neighbors by Time"]
        FilterNeighbors --> SampleValid["Sample from Valid Neighbors"]
    end
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:362-387](), [graphbolt/src/fused_csc_sampling_graph.cc:387-444]()

## Usage Examples

The following examples demonstrate common graph sampling patterns:

1. **Basic Neighbor Sampling**:
```python
# Create a sampler with 2-hop neighborhood sampling (10 neighbors at first hop, 5 at second)
neighbor_sampler = gb.NeighborSampler(
    item_sampler,
    graph,
    fanouts=[10, 5],
    replace=False,
    prob_name=None
)
```

2. **Heterogeneous Graph Sampling**:
```python
# Create heterogeneous item set
hetero_itemset = gb.HeteroItemSet({
    "user": gb.ItemSet(user_seeds, names="seeds"),
    "item": gb.ItemSet(item_seeds, names="seeds")
})
item_sampler = gb.ItemSampler(hetero_itemset, batch_size=32)
sampler = gb.NeighborSampler(item_sampler, hetero_graph, fanouts=[15, 10])
```

3. **GPU-Accelerated Sampling**:
```python
# Pin graph to memory for faster GPU access
graph = graph.pin_memory_()
# Setup GPU-accelerated sampling
sampler = gb.NeighborSampler(
    item_sampler,
    graph,
    fanouts=[10, 5],
    overlap_fetch=True,
    num_gpu_cached_edges=10000,
    asynchronous=True
)
```

## Summary

Efficient Graph Sampling in GraphBolt provides a high-performance solution for extracting subgraphs from large graph structures. The system leverages a carefully designed graph representation, optimized sampling algorithms, and hardware acceleration techniques to achieve fast sampling performance. This enables scaling graph neural networks to very large graphs by training on smaller, representative subgraphs.

The architecture prioritizes:
1. Memory efficiency through CSC representation
2. Computational efficiency through GPU acceleration
3. Parallelism through asynchronous and overlapped operations
4. Flexibility for various graph types (homogeneous and heterogeneous)
5. Integration with the broader data loading pipeline

These capabilities make GraphBolt's sampling system suitable for both research and production applications of graph neural networks.

---

# Page: Data Loading Pipeline

# Data Loading Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.graphbolt.rst](docs/source/api/python/dgl.graphbolt.rst)
- [graphbolt/src/cuda/extension/gpu_graph_cache.cu](graphbolt/src/cuda/extension/gpu_graph_cache.cu)
- [graphbolt/src/cuda/extension/gpu_graph_cache.h](graphbolt/src/cuda/extension/gpu_graph_cache.h)
- [python/dgl/graphbolt/base.py](python/dgl/graphbolt/base.py)
- [python/dgl/graphbolt/dataloader.py](python/dgl/graphbolt/dataloader.py)
- [python/dgl/graphbolt/dataset.py](python/dgl/graphbolt/dataset.py)
- [python/dgl/graphbolt/feature_fetcher.py](python/dgl/graphbolt/feature_fetcher.py)
- [python/dgl/graphbolt/impl/gpu_graph_cache.py](python/dgl/graphbolt/impl/gpu_graph_cache.py)
- [python/dgl/graphbolt/impl/in_subgraph_sampler.py](python/dgl/graphbolt/impl/in_subgraph_sampler.py)
- [python/dgl/graphbolt/impl/neighbor_sampler.py](python/dgl/graphbolt/impl/neighbor_sampler.py)
- [python/dgl/graphbolt/impl/ondisk_dataset.py](python/dgl/graphbolt/impl/ondisk_dataset.py)
- [python/dgl/graphbolt/impl/ondisk_metadata.py](python/dgl/graphbolt/impl/ondisk_metadata.py)
- [python/dgl/graphbolt/impl/sampled_subgraph_impl.py](python/dgl/graphbolt/impl/sampled_subgraph_impl.py)
- [python/dgl/graphbolt/impl/uniform_negative_sampler.py](python/dgl/graphbolt/impl/uniform_negative_sampler.py)
- [python/dgl/graphbolt/internal/utils.py](python/dgl/graphbolt/internal/utils.py)
- [python/dgl/graphbolt/internal_utils.py](python/dgl/graphbolt/internal_utils.py)
- [python/dgl/graphbolt/item_sampler.py](python/dgl/graphbolt/item_sampler.py)
- [python/dgl/graphbolt/itemset.py](python/dgl/graphbolt/itemset.py)
- [python/dgl/graphbolt/minibatch.py](python/dgl/graphbolt/minibatch.py)
- [python/dgl/graphbolt/minibatch_transformer.py](python/dgl/graphbolt/minibatch_transformer.py)
- [python/dgl/graphbolt/negative_sampler.py](python/dgl/graphbolt/negative_sampler.py)
- [python/dgl/graphbolt/sampled_subgraph.py](python/dgl/graphbolt/sampled_subgraph.py)
- [python/dgl/graphbolt/subgraph_sampler.py](python/dgl/graphbolt/subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/gb_test_utils.py](tests/python/pytorch/graphbolt/gb_test_utils.py)
- [tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py](tests/python/pytorch/graphbolt/impl/test_gpu_graph_cache.py)
- [tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py](tests/python/pytorch/graphbolt/impl/test_in_subgraph_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_negative_sampler.py](tests/python/pytorch/graphbolt/impl/test_negative_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py](tests/python/pytorch/graphbolt/impl/test_neighbor_sampler.py)
- [tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py](tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py)
- [tests/python/pytorch/graphbolt/impl/test_sampled_subgraph_impl.py](tests/python/pytorch/graphbolt/impl/test_sampled_subgraph_impl.py)
- [tests/python/pytorch/graphbolt/internal/test_utils.py](tests/python/pytorch/graphbolt/internal/test_utils.py)
- [tests/python/pytorch/graphbolt/test_base.py](tests/python/pytorch/graphbolt/test_base.py)
- [tests/python/pytorch/graphbolt/test_dataloader.py](tests/python/pytorch/graphbolt/test_dataloader.py)
- [tests/python/pytorch/graphbolt/test_dataset.py](tests/python/pytorch/graphbolt/test_dataset.py)
- [tests/python/pytorch/graphbolt/test_feature_fetcher.py](tests/python/pytorch/graphbolt/test_feature_fetcher.py)
- [tests/python/pytorch/graphbolt/test_integration.py](tests/python/pytorch/graphbolt/test_integration.py)
- [tests/python/pytorch/graphbolt/test_item_sampler.py](tests/python/pytorch/graphbolt/test_item_sampler.py)
- [tests/python/pytorch/graphbolt/test_itemset.py](tests/python/pytorch/graphbolt/test_itemset.py)
- [tests/python/pytorch/graphbolt/test_minibatch.py](tests/python/pytorch/graphbolt/test_minibatch.py)
- [tests/python/pytorch/graphbolt/test_subgraph_sampler.py](tests/python/pytorch/graphbolt/test_subgraph_sampler.py)

</details>



This page documents GraphBolt's data loading pipeline, which is responsible for efficiently loading graph data, sampling subgraphs, fetching features, and creating mini-batches for graph neural network training. For information about specific sampling algorithms, see [Efficient Graph Sampling](#3.1).

## Overview

GraphBolt's data loading pipeline is a flexible system designed to efficiently transform raw graph data into training-ready mini-batches through a sequence of modular operations. The pipeline optimizes data throughput via techniques like asynchronous execution, GPU acceleration, and cooperative minibatching.

```mermaid
flowchart LR
    subgraph "Data Sources"
        IS["ItemSet/HeteroItemSet"]
        G["SamplingGraph"]
        FS["FeatureStore"]
    end
    
    subgraph "Data Processing Pipeline"
        IS --> ISam["ItemSampler"]
        G --> SSam["SubgraphSampler"]
        ISam --> SSam
        SSam --> FF["FeatureFetcher"]
        FS --> FF
        FF --> CP["CopyTo"]
    end
    
    subgraph "Output"
        CP --> MB["MiniBatch"]
    end
    
    DL["DataLoader (Orchestrator)"]
    DL -.- Data Sources
    DL -.- "Data Processing Pipeline"
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191](), [python/dgl/graphbolt/minibatch.py:26-33]()

## Pipeline Components

The GraphBolt data loading pipeline consists of several key components that work together:

### ItemSet and ItemSampler

The pipeline starts with an `ItemSet` (or `HeteroItemSet` for heterogeneous graphs), which represents a collection of items (nodes, edges, or hyperlinks). The `ItemSampler` samples batches of items from the `ItemSet` and creates initial `MiniBatch` objects.

```mermaid
flowchart LR
    subgraph "ItemSet Types"
        IS1["ItemSet (Homogeneous)"]
        IS2["HeteroItemSet (Heterogeneous)"]
    end
    
    subgraph "ItemSampler Operation"
        Items["Items (nodes/edges)"] --> B["Batching"]
        B --> MB["Initial MiniBatch"]
    end
    
    IS1 --> Items
    IS2 --> Items
```

Sources: [python/dgl/graphbolt/item_sampler.py:108-122](), [python/dgl/graphbolt/itemset.py:20-202](), [python/dgl/graphbolt/itemset.py:212-323]()

### SubgraphSampler and Graph Sampling

`SubgraphSampler` and its implementations (e.g., `NeighborSampler`, `LayerNeighborSampler`) sample subgraphs from the input graph based on the seed nodes provided by the `ItemSampler`. The sampled subgraphs are added to the `MiniBatch` object.

```mermaid
flowchart TD
    subgraph "Sampling Implementations"
        NS["NeighborSampler"] --> SubgraphSampler
        LNS["LayerNeighborSampler"] --> SubgraphSampler
        TNS["TemporalNeighborSampler"] --> SubgraphSampler
    end
    
    subgraph "Sampling Process"
        Seeds["Seed Nodes"] --> Sample["Sample Neighbors"]
        Sample --> Compact["Compact & Deduplicate"]
        Compact --> SG["SampledSubgraph"]
    end
    
    MB1["MiniBatch (Seeds Only)"] --> Seeds
    SG --> MB2["MiniBatch (+ Subgraph)"]
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:783-799](), [python/dgl/graphbolt/subgraph_sampler.py:100-153]()

### FeatureFetcher

`FeatureFetcher` fetches node and edge features for nodes and edges in the sampled subgraphs from a `FeatureStore`. The fetched features are added to the `MiniBatch` object.

```mermaid
flowchart LR
    subgraph "Feature Fetching"
        MB1["MiniBatch (+ Subgraph)"] --> NF["Fetch Node Features"]
        NF --> EF["Fetch Edge Features"]
        EF --> MB2["MiniBatch (+ Features)"]
    end
    
    FS["FeatureStore"] -.- NF
    FS -.- EF
```

Sources: [python/dgl/graphbolt/feature_fetcher.py:36-39]()

### MiniBatch

The `MiniBatch` class is a composite data structure that holds all the information needed for a training step, including seed nodes, sampled subgraphs, node features, edge features, and more.

```mermaid
classDiagram
    class MiniBatch {
        +labels: Tensor|Dict
        +seeds: Tensor|Dict
        +indexes: Tensor|Dict
        +sampled_subgraphs: List[SampledSubgraph]
        +input_nodes: Tensor|Dict
        +node_features: Dict
        +edge_features: List[Dict]
        +compacted_seeds: Tensor|Dict
        +blocks: list
        +to(device): MiniBatch
        +node_ids(): Tensor|Dict
        +num_layers(): int
        +edge_ids(layer_id): Tensor|Dict
    }
```

Sources: [python/dgl/graphbolt/minibatch.py:26-133]()

## Pipeline Flow

The full pipeline flow in GraphBolt can be visualized as follows:

```mermaid
flowchart TD
    subgraph "Data Source Stage"
        IS["ItemSet/HeteroItemSet"] --> ISam["ItemSampler"]
        G["SamplingGraph"] --> SSam["SubgraphSampler"]
        FS["FeatureStore"] --> FF["FeatureFetcher"]
    end
    
    subgraph "Processing Stage"
        ISam --> MB1["MiniBatch (Seeds)"]
        MB1 --> SSam
        SSam --> MB2["MiniBatch (+ Subgraph)"]
        MB2 --> FF
        FF --> MB3["MiniBatch (+ Features)"]
        MB3 --> CP["CopyTo"]
        CP --> MB4["MiniBatch (on Device)"]
    end
    
    subgraph "Optional Processing"
        NegSam["NegativeSampler"]
        ExclEdges["exclude_seed_edges"]
        
        ISam -.-> NegSam
        NegSam -.-> SSam
        SSam -.-> ExclEdges
        ExclEdges -.-> FF
    end
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191](), [python/dgl/graphbolt/impl/neighbor_sampler.py:745-779]()

## DataLoader

The `DataLoader` class orchestrates the entire pipeline and provides optimizations like multiprocessing and prefetching. It's responsible for segmenting the pipeline into parts that can be executed in different processes, ensuring efficient GPU utilization, and managing memory transfers.

```mermaid
flowchart TB
    subgraph "DataLoader Architecture"
        direction TB
        subgraph "Worker Processes"
            W1["Worker 1"]
            W2["Worker 2"]
            W3["Worker N"]
        end
        
        subgraph "Main Process"
            FeatureFetch["Feature Fetching"]
            DeviceCopy["Device Transfer"]
        end
        
        ItemSample["Item Sampling"] --> W1 & W2 & W3
        W1 & W2 & W3 --> FeatureFetch
        FeatureFetch --> DeviceCopy
    end
```

Sources: [python/dgl/graphbolt/dataloader.py:78-191]()

### Key Parameters

* `num_workers`: Controls the number of worker processes for sampling and data loading.
* `persistent_workers`: Keeps worker processes alive between epochs.
* `max_uva_threads`: Limits CUDA threads for UVA copies to allow computation/copy overlap.

Sources: [python/dgl/graphbolt/dataloader.py:92-106]()

## Performance Optimizations

GraphBolt's data loading pipeline incorporates several performance optimizations:

### Asynchronous and Pipelined Execution

The pipeline supports asynchronous execution where different stages can run concurrently. For example, while one batch is being sampled, features for another batch can be fetched, and a third batch can be copied to the GPU.

```mermaid
gantt
    title "Pipelined Execution (3 Batches)"
    dateFormat s
    axisFormat %S
    
    section "Batch 1"
    Sample    : b1s, 0, 2s
    Fetch     : b1f, after b1s, 2s
    GPU Copy  : b1c, after b1f, 1s
    
    section "Batch 2"
    Sample    : b2s, after b1s, 2s
    Fetch     : b2f, after b1f, 2s
    GPU Copy  : b2c, after b1c, 1s
    
    section "Batch 3"
    Sample    : b3s, after b2s, 2s
    Fetch     : b3f, after b2f, 2s
    GPU Copy  : b3c, after b2c, 1s
```

Sources: [python/dgl/graphbolt/base.py:388-447](), [python/dgl/graphbolt/impl/neighbor_sampler.py:257-334]()

### Multi-stage Graph Fetching and Sampling

GraphBolt optimizes memory transfer between CPU and GPU by implementing multi-stage fetching and sampling. It can:

1. Fetch the graph structure asynchronously
2. Sample subgraphs while fetching next batch
3. Overlap feature fetching with sampling

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:112-162](), [python/dgl/graphbolt/impl/neighbor_sampler.py:257-334]()

### Cooperative Minibatching

For distributed training, GraphBolt supports cooperative minibatching where each worker processes a subset of the graph and exchanges information with other workers.

```mermaid
sequenceDiagram
    participant W1 as Worker 1
    participant W2 as Worker 2
    
    W1->>W1: Sample local subgraph
    W2->>W2: Sample local subgraph
    
    W1->>W2: Send unique nodes
    W2->>W1: Send unique nodes
    
    W1->>W1: Compact & deduplicate
    W2->>W2: Compact & deduplicate
    
    W1->>W1: Fetch features
    W2->>W2: Fetch features
```

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:460-487](), [python/dgl/graphbolt/subgraph_sampler.py:141-151]()

### GPU Caching

GraphBolt can cache parts of the graph in GPU memory for faster access, using a threshold to determine which edges should be cached.

Sources: [python/dgl/graphbolt/impl/neighbor_sampler.py:664-666]()

## Integration with Training

The output of the data loading pipeline is a sequence of `MiniBatch` objects that can be directly used for GNN training. The `MiniBatch` class provides methods to convert to DGL blocks and PyG data formats.

Sources: [python/dgl/graphbolt/minibatch.py:171-186](), [python/dgl/graphbolt/minibatch.py:306-357]()

## Example Usage

Here's how the complete pipeline is typically configured:

```
dataset = gb.OnDiskDataset(...)
graph = dataset.graph
feature_store = dataset.feature_store
train_set = dataset.tasks[0].train_set

dataloader = gb.DataLoader(
    gb.ItemSampler(train_set, batch_size=1024)
      .sample_neighbor(graph, [10, 10, 10])
      .fetch_feature(feature_store, ["feat"], [])
      .copy_to("cuda"),
    num_workers=4
)

for minibatch in dataloader:
    # Training code using minibatch
```

Sources: [tests/python/pytorch/graphbolt/test_dataloader.py:19-57]()

## Conclusion

GraphBolt's data loading pipeline provides a flexible and efficient system for preparing graph data for GNN training. Its modular design allows for customization, while built-in optimizations ensure high performance for large-scale graphs.

---

# Page: MiniBatch and Dataset Management

# MiniBatch and Dataset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.graphbolt.rst](docs/source/api/python/dgl.graphbolt.rst)
- [python/dgl/graphbolt/base.py](python/dgl/graphbolt/base.py)
- [python/dgl/graphbolt/dataset.py](python/dgl/graphbolt/dataset.py)
- [python/dgl/graphbolt/impl/ondisk_dataset.py](python/dgl/graphbolt/impl/ondisk_dataset.py)
- [python/dgl/graphbolt/impl/ondisk_metadata.py](python/dgl/graphbolt/impl/ondisk_metadata.py)
- [python/dgl/graphbolt/impl/sampled_subgraph_impl.py](python/dgl/graphbolt/impl/sampled_subgraph_impl.py)
- [python/dgl/graphbolt/internal/utils.py](python/dgl/graphbolt/internal/utils.py)
- [python/dgl/graphbolt/internal_utils.py](python/dgl/graphbolt/internal_utils.py)
- [python/dgl/graphbolt/item_sampler.py](python/dgl/graphbolt/item_sampler.py)
- [python/dgl/graphbolt/itemset.py](python/dgl/graphbolt/itemset.py)
- [python/dgl/graphbolt/minibatch.py](python/dgl/graphbolt/minibatch.py)
- [python/dgl/graphbolt/sampled_subgraph.py](python/dgl/graphbolt/sampled_subgraph.py)
- [tests/python/pytorch/graphbolt/gb_test_utils.py](tests/python/pytorch/graphbolt/gb_test_utils.py)
- [tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py](tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py)
- [tests/python/pytorch/graphbolt/impl/test_sampled_subgraph_impl.py](tests/python/pytorch/graphbolt/impl/test_sampled_subgraph_impl.py)
- [tests/python/pytorch/graphbolt/internal/test_utils.py](tests/python/pytorch/graphbolt/internal/test_utils.py)
- [tests/python/pytorch/graphbolt/test_base.py](tests/python/pytorch/graphbolt/test_base.py)
- [tests/python/pytorch/graphbolt/test_dataset.py](tests/python/pytorch/graphbolt/test_dataset.py)
- [tests/python/pytorch/graphbolt/test_integration.py](tests/python/pytorch/graphbolt/test_integration.py)
- [tests/python/pytorch/graphbolt/test_item_sampler.py](tests/python/pytorch/graphbolt/test_item_sampler.py)
- [tests/python/pytorch/graphbolt/test_itemset.py](tests/python/pytorch/graphbolt/test_itemset.py)
- [tests/python/pytorch/graphbolt/test_minibatch.py](tests/python/pytorch/graphbolt/test_minibatch.py)

</details>



This page documents the components and interactions related to MiniBatch and Dataset Management within GraphBolt. These components form the core data structures and interfaces for efficiently representing, loading, and processing graph data for training Graph Neural Networks (GNNs). 

For information about specific data loading operations like neighbor sampling, see [Efficient Graph Sampling](#3.1). For details on feature loading, see [Feature Management and Caching](#3.4).

## Overview of MiniBatch and Dataset in GraphBolt

MiniBatch and Dataset Management are essential components in GraphBolt's data pipeline. MiniBatch serves as a unified data structure that represents both input and output data across different processing stages, while Dataset provides abstractions for accessing graph data required for training.

```mermaid
flowchart TD
    subgraph "Data Management Components"
        Dataset["Dataset Classes"]
        Task["Task Classes"]
        ItemSet["ItemSet/HeteroItemSet"]
        MiniBatch["MiniBatch"]
        
        Dataset --> Task
        Task --> ItemSet
        ItemSet --> MiniBatch
    end
    
    subgraph "Data Processing Pipeline"
        ItemSampler["ItemSampler"]
        NSampler["NeighborSampler"]
        FFetcher["FeatureFetcher"]
        GNN["GNN Layers"]
        
        ItemSampler --> NSampler
        NSampler --> FFetcher
        FFetcher --> GNN
    end
    
    ItemSet --> ItemSampler
    MiniBatch -.-> ItemSampler
    MiniBatch -.-> NSampler
    MiniBatch -.-> FFetcher
    MiniBatch -.-> GNN
```

Sources: [python/dgl/graphbolt/minibatch.py:25-146](python/dgl/graphbolt/minibatch.py:25-146), [python/dgl/graphbolt/dataset.py:51-91](python/dgl/graphbolt/dataset.py:51-91)

## MiniBatch Structure

The `MiniBatch` class is a composite data structure designed to facilitate the exchange of data among different components in GraphBolt's processing pipeline. It maintains a consistent representation of data throughout the various stages of graph data processing.

```mermaid
classDiagram
    class MiniBatch {
        +labels: Union[Tensor, Dict[str, Tensor]]
        +seeds: Union[Tensor, Dict[str, Tensor]]
        +indexes: Union[Tensor, Dict[str, Tensor]]
        +sampled_subgraphs: List[SampledSubgraph]
        +input_nodes: Union[Tensor, Dict[str, Tensor]]
        +node_features: Dict
        +edge_features: List[Dict]
        +compacted_seeds: Union[Tensor, Dict[str, Tensor]]
        -_blocks: list
        +node_ids()
        +num_layers()
        +edge_ids(layer_id)
        +set_node_features()
        +set_edge_features()
        +blocks
        +compute_blocks()
        +to_pyg_data()
        +to(device, non_blocking)
        +pin_memory()
        +is_pinned()
    }
```

### Key Fields

- **labels**: Labels associated with seeds in the graph. This can be a tensor for homogeneous graphs or a dictionary mapping node/edge types to tensors for heterogeneous graphs.

- **seeds**: Seed items used in node classification tasks, link prediction tasks, and hyperlink tasks. For homogeneous graphs, this is a tensor (either 1D for node seeds or 2D for edge/hyperlink seeds). For heterogeneous graphs, this is a dictionary mapping node/edge types to tensors.

- **indexes**: Indicates to which query a seed belongs. This helps maintain information about query relationships in tasks like link prediction with negative sampling.

- **sampled_subgraphs**: A list of `SampledSubgraph` objects, each corresponding to one layer in a Graph Neural Network, representing subsets of a larger graph structure.

- **input_nodes**: The collection of all nodes in the outermost layer, containing all nodes from the `sampled_subgraphs`.

- **node_features**: Node features organized either as a dictionary mapping feature names to tensors (homogeneous) or mapping tuples of `(node_type, feature_name)` to tensors (heterogeneous).

- **edge_features**: Similar to node_features but for edges, organized as a list of dictionaries for each layer.

- **compacted_seeds**: Compacted representation of seeds where all node IDs are compacted.

- **_blocks**: Internal storage for DGL blocks used in computation.

### Methods

- **node_ids()**: Returns the input nodes in the outermost layer.
- **num_layers()**: Returns the number of layers based on sampled subgraphs.
- **edge_ids(layer_id)**: Gets the edge IDs of a specific layer.
- **blocks**: Property that converts sampled subgraphs to DGL blocks for computation.
- **to_pyg_data()**: Converts the MiniBatch to PyG (PyTorch Geometric) data format.

Sources: [python/dgl/graphbolt/minibatch.py:25-384](python/dgl/graphbolt/minibatch.py:25-384)

## Dataset Management

The Dataset API in GraphBolt provides abstractions for accessing and managing graph data required for training GNNs.

```mermaid
classDiagram
    class Dataset {
        +tasks: List[Task]
        +graph: SamplingGraph
        +feature: FeatureStore
        +dataset_name: str
    }
    
    class Task {
        +metadata: Dict
        +train_set: Union[ItemSet, HeteroItemSet]
        +validation_set: Union[ItemSet, HeteroItemSet]
        +test_set: Union[ItemSet, HeteroItemSet]
    }
    
    class OnDiskDataset {
        +yaml_data: Dict
        +load(tasks)
        -_convert_yaml_path_to_absolute_path()
        -_init_tasks(tasks, selected_tasks)
        -_load_graph(graph_topology)
        -_init_tvt_set(tvt_set)
        -_check_loaded()
    }
    
    class OnDiskTask {
        -_metadata: Dict
        -_train_set: Union[ItemSet, HeteroItemSet]
        -_validation_set: Union[ItemSet, HeteroItemSet]
        -_test_set: Union[ItemSet, HeteroItemSet]
        +metadata: Dict
        +train_set: Union[ItemSet, HeteroItemSet]
        +validation_set: Union[ItemSet, HeteroItemSet]
        +test_set: Union[ItemSet, HeteroItemSet]
    }
    
    Dataset <|-- OnDiskDataset
    Task <|-- OnDiskTask
    OnDiskDataset --> OnDiskTask: creates
```

### Dataset Interface

The abstract `Dataset` class defines the main interface with the following properties:

- **tasks**: A list of Task objects representing different machine learning tasks.
- **graph**: The graph topology used for sampling (SamplingGraph).
- **feature**: A FeatureStore for accessing node and edge features.
- **dataset_name**: The name of the dataset.

### OnDiskDataset Implementation

The `OnDiskDataset` class is a concrete implementation that reads graph data from disk based on a YAML configuration file. The YAML file specifies:

1. Graph structure data (nodes, edges)
2. Feature data (node features, edge features)
3. Task definitions (train/validation/test sets)

Example configuration:
```yaml
dataset_name: graphbolt_test
graph:
  nodes:
    - type: paper  # could be omitted for homogeneous graph
      num: 1000
    - type: author
      num: 1000
  edges:
    - type: author:writes:paper  # could be omitted for homogeneous graph
      format: csv
      path: edge_data/author-writes-paper.csv
  feature_data:
    - domain: node
      type: paper
      name: feat
      format: numpy
      in_memory: false
      path: node_data/paper-feat.npy
tasks:
  - name: node_classification
    num_classes: 10
    train_set:
      - type: paper
        data:
          - name: seeds
            format: numpy
            path: set/paper-train-seeds.npy
          - name: labels
            format: numpy
            path: set/paper-train-labels.npy
```

Loading is done through the `load()` method, which initializes:
- Graph topology from the specified file
- Feature store with node/edge features
- Tasks with their train/validation/test sets

Sources: [python/dgl/graphbolt/dataset.py:15-91](python/dgl/graphbolt/dataset.py:15-91), [python/dgl/graphbolt/impl/ondisk_dataset.py:518-913](python/dgl/graphbolt/impl/ondisk_dataset.py:518-913)

## ItemSet and ItemSampler

ItemSet and ItemSampler form the bridge between Dataset and MiniBatch, providing mechanisms to represent collections of items (nodes, edges) and sample them into mini-batches.

```mermaid
classDiagram
    class ItemSet {
        -_items: Union[int, Tensor, Tuple[Tensor]]
        -_length: int
        -_num_items: int
        -_names: Tuple[str]
        +__len__(): int
        +__getitem__(index)
        +names: Tuple[str]
        +num_items: int
    }
    
    class HeteroItemSet {
        -_itemsets: Dict[str, ItemSet]
        -_names: Tuple[str]
        -_offsets: Tensor
        -_length: int
        -_keys: List[str]
        +__len__(): int
        +__getitem__(index)
        +names: Tuple[str]
    }
    
    class ItemSampler {
        -_item_set: Union[ItemSet, HeteroItemSet]
        -_names: Tuple[str]
        -_batch_size: int
        -_minibatcher: Callable
        -_drop_last: bool
        -_shuffle: bool
        -_seed: int
        -_epoch: int
        +__iter__(): Iterator
    }
    
    ItemSampler --> ItemSet: samples from
    ItemSampler --> HeteroItemSet: samples from
    HeteroItemSet --> ItemSet: contains
```

### ItemSet

The `ItemSet` class wraps a tensor or tuple of tensors to represent collections of items:
- Single tensor: Represents node IDs or node pairs
- Multiple tensors: Can represent node pairs with labels, indexes, etc.
- Scalar: Represents a range of integers (0 to n-1)

### HeteroItemSet

The `HeteroItemSet` class aggregates multiple ItemSets associated with different types (node types or edge types), handling heterogeneous graph data.

### ItemSampler

The `ItemSampler` class iterates over an ItemSet or HeteroItemSet and generates mini-batches with a specified batch size. It supports:
- Shuffling the data
- Dropping the last incomplete batch
- Using a custom mini-batch creator
- Setting a random seed for reproducibility

The ItemSampler's default mini-batch creator (`minibatcher_default`) converts batches of items into `MiniBatch` objects, mapping fields according to provided names.

Sources: [python/dgl/graphbolt/itemset.py:20-412](python/dgl/graphbolt/itemset.py:20-412), [python/dgl/graphbolt/item_sampler.py:19-306](python/dgl/graphbolt/item_sampler.py:19-306)

## Data Flow and Integration

The following diagram illustrates how data flows through the MiniBatch and Dataset management components in a typical GraphBolt pipeline:

```mermaid
flowchart TD
    subgraph "Dataset Components"
        OndiskData[("On-disk Files
        (YAML, tensors)")]
        Dataset["OnDiskDataset"]
        Task["OnDiskTask"]
        ItemSets["ItemSet/HeteroItemSet"]
        
        OndiskData --> |"load()"| Dataset
        Dataset --> Task
        Task --> ItemSets
    end
    
    subgraph "Sampling Pipeline"
        ItemSampler["ItemSampler"]
        InitialBatch["Initial MiniBatch
        (seeds, labels)"]
        NSampler["NeighborSampler"]
        SGraph["SamplingGraph"]
        SampledBatch["MiniBatch with
        sampled_subgraphs"]
        FFetcher["FeatureFetcher"]
        FStore["FeatureStore"]
        FinalBatch["Complete MiniBatch
        (with features)"]
        
        ItemSampler --> InitialBatch
        SGraph --> NSampler
        InitialBatch --> NSampler
        NSampler --> SampledBatch
        FStore --> FFetcher
        SampledBatch --> FFetcher
        FFetcher --> FinalBatch
    end
    
    ItemSets --> ItemSampler
    Dataset --> |"graph"| SGraph
    Dataset --> |"feature"| FStore
    FinalBatch --> |"Training"| Model["GNN Model"]
```

### Typical Workflow

1. **Dataset Loading**: An OnDiskDataset is loaded from YAML configuration and data files.
   ```python
   dataset = gb.OnDiskDataset('/path/to/dataset').load()
   ```

2. **Item Sampling**: An ItemSampler is created from a dataset's train/val/test set.
   ```python
   item_sampler = gb.ItemSampler(dataset.tasks[0].train_set, batch_size=32)
   ```

3. **Neighbor Sampling**: The graph structure is used to sample neighbors around seed nodes.
   ```python
   sampler = gb.NeighborSampler(item_sampler, dataset.graph, fanouts=[10, 10])
   ```

4. **Feature Fetching**: Node and edge features are fetched from the feature store.
   ```python
   fetcher = gb.FeatureFetcher(sampler, dataset.feature, node_feature_keys=["feat"])
   ```

5. **Data Loading**: The entire pipeline is wrapped in a DataLoader for efficient training.
   ```python
   dataloader = gb.DataLoader(fetcher, num_workers=4)
   ```

6. **Training Loop**: MiniBatches are processed in the training loop.
   ```python
   for minibatch in dataloader:
       # minibatch contains seeds, labels, sampled_subgraphs, node_features, etc.
       model(minibatch)
   ```

Sources: [python/dgl/graphbolt/impl/ondisk_dataset.py:677-771](python/dgl/graphbolt/impl/ondisk_dataset.py:677-771), [python/dgl/graphbolt/item_sampler.py:108-350](python/dgl/graphbolt/item_sampler.py:108-350)

## SampledSubgraph Integration

Within the MiniBatch structure, `sampled_subgraphs` is a crucial component that represents the structure of sampled subgraphs for each GNN layer.

```mermaid
classDiagram
    class MiniBatch {
        +sampled_subgraphs: List[SampledSubgraph]
        +blocks
        +compute_blocks()
    }
    
    class SampledSubgraph {
        +sampled_csc: Union[CSCFormatBase, Dict[str, CSCFormatBase]]
        +original_column_node_ids: Union[Tensor, Dict[str, Tensor]]
        +original_row_node_ids: Union[Tensor, Dict[str, Tensor]]
        +original_edge_ids: Union[Tensor, Dict[str, Tensor]]
        +exclude_edges(edges)
        +to_pyg()
    }
    
    class CSCFormatBase {
        +indptr: Tensor
        +indices: Tensor
        +to(device, non_blocking)
        +pin_memory()
        +is_pinned()
    }
    
    MiniBatch --> SampledSubgraph: contains
    SampledSubgraph --> CSCFormatBase: contains
```

The `SampledSubgraph` class represents a subset of a larger graph structure:
- **sampled_csc**: Graph structure in Compressed Sparse Column (CSC) format
- **original_column_node_ids**: Mapping from compacted column IDs to original IDs
- **original_row_node_ids**: Mapping from compacted row IDs to original IDs
- **original_edge_ids**: Original edge IDs in the source graph

The `MiniBatch.compute_blocks()` method converts these sampled subgraphs to DGL blocks for use in GNN computation.

Sources: [python/dgl/graphbolt/sampled_subgraph.py:67-467](python/dgl/graphbolt/sampled_subgraph.py:67-467), [python/dgl/graphbolt/minibatch.py:172-304](python/dgl/graphbolt/minibatch.py:172-304)

## Summary

MiniBatch and Dataset Management form the backbone of GraphBolt's data handling system:

- **MiniBatch** provides a unified representation for data across the entire pipeline.
- **Dataset** abstractions handle data loading and organization.
- **ItemSet and ItemSampler** bridge the gap between raw data and mini-batches.
- **SampledSubgraph** structures represent the graph topology within mini-batches.

Together, these components enable efficient and flexible graph data processing for training Graph Neural Networks.

Sources: [python/dgl/graphbolt/minibatch.py](python/dgl/graphbolt/minibatch.py), [python/dgl/graphbolt/dataset.py](python/dgl/graphbolt/dataset.py), [python/dgl/graphbolt/itemset.py](python/dgl/graphbolt/itemset.py), [python/dgl/graphbolt/item_sampler.py](python/dgl/graphbolt/item_sampler.py)

---

# Page: Feature Management and Caching

# Feature Management and Caching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/api/python/dgl.graphbolt.rst](docs/source/api/python/dgl.graphbolt.rst)
- [graphbolt/src/cache_policy.cc](graphbolt/src/cache_policy.cc)
- [graphbolt/src/cache_policy.h](graphbolt/src/cache_policy.h)
- [graphbolt/src/feature_cache.cc](graphbolt/src/feature_cache.cc)
- [graphbolt/src/feature_cache.h](graphbolt/src/feature_cache.h)
- [graphbolt/src/partitioned_cache_policy.cc](graphbolt/src/partitioned_cache_policy.cc)
- [graphbolt/src/partitioned_cache_policy.h](graphbolt/src/partitioned_cache_policy.h)
- [python/dgl/graphbolt/dataset.py](python/dgl/graphbolt/dataset.py)
- [python/dgl/graphbolt/feature_store.py](python/dgl/graphbolt/feature_store.py)
- [python/dgl/graphbolt/impl/__init__.py](python/dgl/graphbolt/impl/__init__.py)
- [python/dgl/graphbolt/impl/basic_feature_store.py](python/dgl/graphbolt/impl/basic_feature_store.py)
- [python/dgl/graphbolt/impl/cpu_cached_feature.py](python/dgl/graphbolt/impl/cpu_cached_feature.py)
- [python/dgl/graphbolt/impl/cpu_feature_cache.py](python/dgl/graphbolt/impl/cpu_feature_cache.py)
- [python/dgl/graphbolt/impl/gpu_cached_feature.py](python/dgl/graphbolt/impl/gpu_cached_feature.py)
- [python/dgl/graphbolt/impl/gpu_feature_cache.py](python/dgl/graphbolt/impl/gpu_feature_cache.py)
- [python/dgl/graphbolt/impl/ondisk_dataset.py](python/dgl/graphbolt/impl/ondisk_dataset.py)
- [python/dgl/graphbolt/impl/ondisk_metadata.py](python/dgl/graphbolt/impl/ondisk_metadata.py)
- [python/dgl/graphbolt/impl/torch_based_feature_store.py](python/dgl/graphbolt/impl/torch_based_feature_store.py)
- [python/dgl/graphbolt/internal/utils.py](python/dgl/graphbolt/internal/utils.py)
- [python/dgl/graphbolt/internal_utils.py](python/dgl/graphbolt/internal_utils.py)
- [tests/python/pytorch/graphbolt/gb_test_utils.py](tests/python/pytorch/graphbolt/gb_test_utils.py)
- [tests/python/pytorch/graphbolt/impl/test_basic_feature_store.py](tests/python/pytorch/graphbolt/impl/test_basic_feature_store.py)
- [tests/python/pytorch/graphbolt/impl/test_cpu_cached_feature.py](tests/python/pytorch/graphbolt/impl/test_cpu_cached_feature.py)
- [tests/python/pytorch/graphbolt/impl/test_feature_cache.py](tests/python/pytorch/graphbolt/impl/test_feature_cache.py)
- [tests/python/pytorch/graphbolt/impl/test_gpu_cached_feature.py](tests/python/pytorch/graphbolt/impl/test_gpu_cached_feature.py)
- [tests/python/pytorch/graphbolt/impl/test_hetero_cached_feature.py](tests/python/pytorch/graphbolt/impl/test_hetero_cached_feature.py)
- [tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py](tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py)
- [tests/python/pytorch/graphbolt/impl/test_torch_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_torch_based_feature_store.py)
- [tests/python/pytorch/graphbolt/internal/test_utils.py](tests/python/pytorch/graphbolt/internal/test_utils.py)
- [tests/python/pytorch/graphbolt/test_dataset.py](tests/python/pytorch/graphbolt/test_dataset.py)

</details>



This document describes the feature management and caching system in GraphBolt. It covers how node and edge features are stored, accessed, and cached to optimize data access performance during Graph Neural Network (GNN) training. For information about the DataLoader pipeline, see [DataLoader and MiniBatch Management](#3.2).

## Overview

Features in graph machine learning represent node and edge attributes that are used as input to GNN models. GraphBolt provides a flexible feature management system that supports different storage backends (in-memory, on-disk) and caching mechanisms (CPU cache, GPU cache) to balance memory usage and access performance.

The feature management system consists of:

1. **Feature Interfaces**: Abstract interfaces for feature access
2. **Feature Implementations**: Concrete implementations for different storage backends
3. **Feature Stores**: Collections that manage multiple features
4. **Caching Mechanisms**: Systems to optimize feature access performance

```mermaid
flowchart TD
    subgraph "Feature Interface Layer"
        Feature["Feature Interface"]
        FeatureStore["FeatureStore Interface"]
    end
    
    subgraph "Implementation Layer"
        TorchFeature["TorchBasedFeature"]
        DiskFeature["DiskBasedFeature"]
        TorchStore["TorchBasedFeatureStore"]
        BasicStore["BasicFeatureStore"]
    end
    
    subgraph "Caching Layer"
        CPUCache["CPUCachedFeature"]
        GPUCache["GPUCachedFeature"]
        CPUPolicy["CPU Cache Policies<br>(LRU, SIEVE, S3-FIFO, CLOCK)"]
        GPUPolicy["GPU Cache Policy<br>(LRU)"]
    end
    
    Feature --> TorchFeature
    Feature --> DiskFeature
    Feature --> CPUCache
    Feature --> GPUCache
    FeatureStore --> TorchStore
    FeatureStore --> BasicStore
    
    CPUCache --> CPUPolicy
    GPUCache --> GPUPolicy
    
    TorchFeature -.-> CPUCache
    TorchFeature -.-> GPUCache
    DiskFeature -.-> CPUCache
    DiskFeature -.-> GPUCache
```

Sources:
- [python/dgl/graphbolt/feature_store.py:26-136]()
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:37-354]()
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:357-548]()
- [python/dgl/graphbolt/impl/cpu_cached_feature.py:19-463]()
- [python/dgl/graphbolt/impl/gpu_cached_feature.py:18-258]()

## Feature Interfaces

GraphBolt provides two key interfaces for feature management:

1. **Feature Interface**: Represents a single feature array
2. **FeatureStore Interface**: Manages multiple features with key-based access

### Feature Interface

The `Feature` interface defines the core operations for any feature implementation:

```python
class Feature:
    def read(self, ids=None): ...              # Read feature values
    def read_async(self, ids): ...             # Read asynchronously 
    def read_async_num_stages(self, device): ...  # Number of async stages
    def size(self): ...                        # Feature dimension size
    def count(self): ...                       # Number of feature rows
    def update(self, value, ids=None): ...     # Update feature values
    def metadata(self): ...                    # Get feature metadata
```

### FeatureStore Interface

The `FeatureStore` interface provides a way to manage multiple features:

```python
class FeatureStore:
    def __getitem__(self, feature_key): ...    # Access a feature
    def __setitem__(self, feature_key, feature): ... # Store a feature
    def __contains__(self, feature_key): ...    # Check if feature exists
    def read(self, domain, type_name, feature_name, ids=None): ... # Read a feature
    def size(self, domain, type_name, feature_name): ... # Get feature dimension
    def count(self, domain, type_name, feature_name): ... # Get count
    def update(self, domain, type_name, feature_name, value, ids=None): ... # Update
    def keys(self): ...                         # Get all feature keys
```

Sources:
- [python/dgl/graphbolt/feature_store.py:26-136]()
- [python/dgl/graphbolt/feature_store.py:139-298]()

## Feature Implementations

GraphBolt provides several concrete implementations of the Feature interface for different storage backends.

### TorchBasedFeature

`TorchBasedFeature` wraps PyTorch tensors to provide in-memory feature storage:

```mermaid
classDiagram
    Feature <|-- TorchBasedFeature
    TorchBasedFeature : -_tensor: torch.Tensor
    TorchBasedFeature : -_metadata: Dict
    TorchBasedFeature : -_is_inplace_pinned: Set
    TorchBasedFeature : +read(ids)
    TorchBasedFeature : +read_async(ids)
    TorchBasedFeature : +size()
    TorchBasedFeature : +count()
    TorchBasedFeature : +update(value, ids)
    TorchBasedFeature : +pin_memory_()
    TorchBasedFeature : +is_pinned()
    TorchBasedFeature : +to(device)
```

Key characteristics:
- Stores features in PyTorch tensors
- Supports GPU acceleration via `.to("cuda")` or pinned memory
- Provides synchronous and asynchronous read operations
- Allows in-place pinning for efficient CPU-GPU transfer

### DiskBasedFeature

`DiskBasedFeature` provides access to features stored on disk as NumPy arrays:

```mermaid
classDiagram
    Feature <|-- DiskBasedFeature
    DiskBasedFeature : -_tensor: torch.Tensor
    DiskBasedFeature : -_metadata: Dict
    DiskBasedFeature : -_ondisk_npy_array
    DiskBasedFeature : +read(ids)
    DiskBasedFeature : +read_async(ids)
    DiskBasedFeature : +size()
    DiskBasedFeature : +count()
    DiskBasedFeature : +read_into_memory()
```

Key characteristics:
- Provides memory-mapped access to features stored on disk
- Uses numpy's mmap_mode for efficient access without loading the entire array
- Can optionally use io_uring for asynchronous disk I/O (when available)
- Reduces memory usage by not loading all features into RAM

### Feature Stores

GraphBolt provides two FeatureStore implementations:

1. **BasicFeatureStore**: A simple dictionary-based store
2. **TorchBasedFeatureStore**: A store that loads features from various formats

```mermaid
classDiagram
    FeatureStore <|-- BasicFeatureStore
    FeatureStore <|-- TorchBasedFeatureStore
    TorchBasedFeatureStore --> TorchBasedFeature: creates
    TorchBasedFeatureStore --> DiskBasedFeature: creates
    
    BasicFeatureStore : -_features: Dict
    BasicFeatureStore : +__getitem__(feature_key)
    BasicFeatureStore : +__setitem__(feature_key, feature)
    
    TorchBasedFeatureStore : -_features: Dict
    TorchBasedFeatureStore : +__init__(feat_data)
    TorchBasedFeatureStore : +pin_memory_()
    TorchBasedFeatureStore : +is_pinned()
    TorchBasedFeatureStore : +to(device)
```

The `TorchBasedFeatureStore` is particularly important as it:
- Creates appropriate feature objects based on input configuration
- Determines whether to use in-memory or disk-based features
- Manages pinned memory and device placement for all managed features

Sources:
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:37-354]()
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:357-548]()
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:571-666]()
- [python/dgl/graphbolt/impl/basic_feature_store.py:10-53]()

## Feature Caching

GraphBolt implements feature caching systems to optimize access to frequently used features. The caching system is designed to reduce slow feature access operations through two implementations:

1. **CPU Caching**: Caches features in CPU memory
2. **GPU Caching**: Caches features in GPU memory

### Caching Architecture

The caching system is built around a wrapper pattern where a cached feature implementation wraps a fallback feature:

```mermaid
flowchart TD
    subgraph "High-Level API"
        cpu_cached_feature["cpu_cached_feature()"]
        gpu_cached_feature["gpu_cached_feature()"]
    end
    
    subgraph "Cached Feature Implementations"
        CPUCachedFeature["CPUCachedFeature"]
        GPUCachedFeature["GPUCachedFeature"]
    end
    
    subgraph "Cache Backends"
        CPUFeatureCache["CPUFeatureCache"]
        GPUFeatureCache["GPUFeatureCache"]
    end
    
    subgraph "Cache Policies"
        PolicyS3FIFO["S3FifoCachePolicy"]
        PolicySieve["SieveCachePolicy"]
        PolicyLRU["LruCachePolicy"]
        PolicyClock["ClockCachePolicy"]
    end
    
    cpu_cached_feature --> CPUCachedFeature
    gpu_cached_feature --> GPUCachedFeature
    
    CPUCachedFeature --> CPUFeatureCache
    GPUCachedFeature --> GPUFeatureCache
    
    CPUFeatureCache --> PolicyS3FIFO
    CPUFeatureCache --> PolicySieve
    CPUFeatureCache --> PolicyLRU
    CPUFeatureCache --> PolicyClock
```

### CPU Feature Caching

The `CPUCachedFeature` class provides CPU caching for any feature. It:

1. Wraps a fallback feature (e.g., a `TorchBasedFeature` or `DiskBasedFeature`)
2. Uses a `CPUFeatureCache` as the cache backend
3. Supports different cache eviction policies
4. Manages asynchronous read operations for optimal performance

Key operations of the CPU caching system:

```mermaid
sequenceDiagram
    participant App as Application
    participant Cache as CPUCachedFeature
    participant Policy as CachePolicy
    participant Backend as CPUFeatureCache
    participant Fallback as FallbackFeature
    
    App->>Cache: read(ids)
    Cache->>Policy: query_and_replace(ids)
    Note over Policy: Check cache for ids
    Policy-->>Cache: found_ids, missing_ids
    
    alt Some IDs found in cache
        Cache->>Backend: fetch features for found_ids
    end
    
    alt Some IDs missing from cache
        Cache->>Fallback: read(missing_ids)
        Fallback-->>Cache: missing_features
        Cache->>Backend: replace(missing_ids, missing_features)
    end
    
    Cache-->>App: combined_features
```

### GPU Feature Caching

`GPUCachedFeature` provides similar functionality, but caches features in GPU memory for faster access during model training:

1. Wraps a fallback feature
2. Uses a `GPUFeatureCache` as the cache backend
3. Always uses the LRU (Least Recently Used) cache policy
4. Returns features directly on the GPU

### Cache Policies

GraphBolt implements several cache eviction policies in C++:

1. **LRU (Least Recently Used)**: Evicts the least recently accessed items first
2. **SIEVE**: A simple, scalable FIFO-based algorithm with a single static queue
3. **S3-FIFO**: A scalable FIFO-based algorithm with three static queues
4. **CLOCK**: A FIFO-reinsertion policy that approximates LRU with lower overhead

These policies are implemented in the following files:
- [graphbolt/src/cache_policy.h:143-578]()
- [graphbolt/src/cache_policy.cc:27-284]()

Sources:
- [python/dgl/graphbolt/impl/cpu_cached_feature.py:19-463]()
- [python/dgl/graphbolt/impl/gpu_cached_feature.py:18-258]()
- [graphbolt/src/cache_policy.h:36-141]()
- [graphbolt/src/cache_policy.h:252-579]()
- [graphbolt/src/partitioned_cache_policy.h:37-45]()

## Feature Management in OnDiskDataset

GraphBolt's `OnDiskDataset` uses the feature management system to access node and edge features defined in YAML configuration files.

### Dataset Feature Configuration

Features are configured through a YAML file in the `OnDiskDataset`:

```yaml
feature_data:
  - domain: node              # Feature domain (node/edge/graph)
    type: paper               # Node/edge type (optional for homogeneous graphs)
    name: feat                # Feature name
    format: numpy             # Storage format (numpy/torch)
    in_memory: false          # Whether to load in memory or keep on disk
    path: node_data/paper-feat.npy
```

When loading an `OnDiskDataset`, the features are processed as follows:

1. The YAML file is parsed to extract feature metadata
2. Appropriate feature objects are created based on the configuration
3. A `TorchBasedFeatureStore` is instantiated to manage all features
4. Features can be accessed through dataset.feature or dataset.tasks

```mermaid
flowchart TD
    YAML["YAML Configuration"] -->|Parse| MetaData["OnDiskMetaData"]
    MetaData -->|Create| FeatureData["OnDiskFeatureData"]
    FeatureData -->|Instantiate| TorchStore["TorchBasedFeatureStore"]
    TorchStore -->|Create| TorchFeature["TorchBasedFeature<br>(in_memory=True)"]
    TorchStore -->|Create| DiskFeature["DiskBasedFeature<br>(in_memory=False)"]
    
    TorchStore -->|Expose| Dataset["OnDiskDataset.feature"]
```

### Integration with Preprocessing

The `OnDiskDataset` preprocesses features to ensure efficient access:

1. Converts file paths to absolute paths
2. Ensures tensor contiguity for efficient access
3. Optimizes data types when possible to reduce memory usage
4. Supports lazy loading of features for reduced memory usage

Sources:
- [python/dgl/graphbolt/impl/ondisk_dataset.py:439-462]()
- [python/dgl/graphbolt/impl/ondisk_dataset.py:725-767]()
- [python/dgl/graphbolt/impl/ondisk_dataset.py:766-797]()
- [tests/python/pytorch/graphbolt/impl/test_ondisk_dataset.py:158-194]()

## Best Practices for Feature Management

### Selecting the Right Feature Storage

| Feature Type | Use Case | Pros | Cons |
|--------------|----------|------|------|
| TorchBasedFeature | Small to medium datasets, when memory is sufficient | Fast access, simple to use | Higher memory usage |
| DiskBasedFeature | Large datasets that don't fit in memory | Lower memory usage | Slower access (I/O bound) |
| CPUCachedFeature | Large datasets with locality of access | Balance of speed and memory | Configuration complexity |
| GPUCachedFeature | GPU training with large features | Very fast GPU access | Limited by GPU memory size |

### Optimizing Feature Access

1. **Use Feature Caching**:
   ```python
   # Add CPU caching to a feature with 100MB cache size
   cached_feature = gb.cpu_cached_feature(feature, 100 * 1024 * 1024)
   
   # Add GPU caching for GPU training
   gpu_cached_feature = gb.gpu_cached_feature(feature, 50 * 1024 * 1024)
   ```

2. **Pinned Memory for GPU Transfer**:
   ```python
   # Pin memory for efficient CPU-GPU transfer
   feature.pin_memory_()
   # Or create a new pinned feature
   pinned_feature = feature.to("pinned")
   ```

3. **Asynchronous Feature Loading**:
   For optimal performance, use asynchronous feature reading when iterating through a dataloader:
   ```python
   reader = feature.read_async(ids)
   # Do other work while feature is being loaded
   for _ in range(feature.read_async_num_stages(ids.device)):
       future = next(reader)
   # Get the result when needed
   values = future.wait()
   ```

4. **Aligned NumPy Storage**:
   Use the provided aligned storage function for better disk I/O performance:
   ```python
   # Save with 4KB alignment for better I/O performance
   gb.numpy_save_aligned("/path/to/feature.npy", feature_array)
   ```

Sources:
- [python/dgl/graphbolt/internal/utils.py:15-27]()
- [python/dgl/graphbolt/impl/torch_based_feature_store.py:92-135]()
- [python/dgl/graphbolt/impl/cpu_cached_feature.py:465-499]()
- [python/dgl/graphbolt/impl/gpu_cached_feature.py:261-283]()

## Performance Considerations

### Memory-Performance Tradeoffs

Feature management involves tradeoffs between memory usage and access performance:

1. **Memory Usage**:
   - In-memory features (TorchBasedFeature) use the most memory
   - Disk-based features (DiskBasedFeature) use the least memory
   - Cached features offer a middle ground

2. **Access Performance**:
   - GPU features offer the fastest access during training
   - In-memory features on CPU are next fastest
   - Disk-based features have the slowest access times
   - Cached features improve performance based on cache hit rate

### Cache Policy Selection

Select the appropriate cache policy based on your access pattern:

| Policy | Access Pattern | Characteristics |
|--------|----------------|-----------------|
| LRU | Repeated access to same items | Simple, works well for most cases |
| SIEVE | Mixed access patterns | Good all-around performance |
| S3-FIFO | Scan-resistant workloads | Better for mixed workloads |
| CLOCK | Low overhead needed | Approximates LRU with less overhead |

Sources:
- [graphbolt/src/cache_policy.h:252-280]()
- [graphbolt/src/cache_policy.h:389-420]()
- [graphbolt/src/cache_policy.h:485-510]()
- [graphbolt/src/cache_policy.h:579-585]()

## Conclusion

GraphBolt's feature management and caching system provides flexible, efficient access to node and edge features for graph machine learning. By choosing the appropriate storage backend and caching strategy, you can optimize both memory usage and access performance for your specific workload.

The system allows for:
- Handling features larger than available memory
- Efficient GPU training with caching
- Asynchronous feature loading for improved performance
- Integration with the larger GraphBolt data loading pipeline

By understanding the various components and their interactions, you can make informed decisions about how to manage features in your graph machine learning applications.

---

# Page: GPU Acceleration

# GPU Acceleration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [graphbolt/include/graphbolt/cuda_ops.h](graphbolt/include/graphbolt/cuda_ops.h)
- [graphbolt/include/graphbolt/cuda_sampling_ops.h](graphbolt/include/graphbolt/cuda_sampling_ops.h)
- [graphbolt/include/graphbolt/fused_csc_sampling_graph.h](graphbolt/include/graphbolt/fused_csc_sampling_graph.h)
- [graphbolt/include/graphbolt/fused_sampled_subgraph.h](graphbolt/include/graphbolt/fused_sampled_subgraph.h)
- [graphbolt/include/graphbolt/unique_and_compact.h](graphbolt/include/graphbolt/unique_and_compact.h)
- [graphbolt/src/cuda/common.h](graphbolt/src/cuda/common.h)
- [graphbolt/src/cuda/cooperative_minibatching_utils.cu](graphbolt/src/cuda/cooperative_minibatching_utils.cu)
- [graphbolt/src/cuda/cooperative_minibatching_utils.cuh](graphbolt/src/cuda/cooperative_minibatching_utils.cuh)
- [graphbolt/src/cuda/cooperative_minibatching_utils.h](graphbolt/src/cuda/cooperative_minibatching_utils.h)
- [graphbolt/src/cuda/cumsum.cu](graphbolt/src/cuda/cumsum.cu)
- [graphbolt/src/cuda/expand_indptr.cu](graphbolt/src/cuda/expand_indptr.cu)
- [graphbolt/src/cuda/extension/unique_and_compact.h](graphbolt/src/cuda/extension/unique_and_compact.h)
- [graphbolt/src/cuda/extension/unique_and_compact_map.cu](graphbolt/src/cuda/extension/unique_and_compact_map.cu)
- [graphbolt/src/cuda/index_select_csc_impl.cu](graphbolt/src/cuda/index_select_csc_impl.cu)
- [graphbolt/src/cuda/index_select_impl.cu](graphbolt/src/cuda/index_select_impl.cu)
- [graphbolt/src/cuda/insubgraph.cu](graphbolt/src/cuda/insubgraph.cu)
- [graphbolt/src/cuda/neighbor_sampler.cu](graphbolt/src/cuda/neighbor_sampler.cu)
- [graphbolt/src/cuda/sampling_utils.cu](graphbolt/src/cuda/sampling_utils.cu)
- [graphbolt/src/cuda/sort_impl.cu](graphbolt/src/cuda/sort_impl.cu)
- [graphbolt/src/cuda/unique_and_compact_impl.cu](graphbolt/src/cuda/unique_and_compact_impl.cu)
- [graphbolt/src/cuda/utils.h](graphbolt/src/cuda/utils.h)
- [graphbolt/src/expand_indptr.cc](graphbolt/src/expand_indptr.cc)
- [graphbolt/src/expand_indptr.h](graphbolt/src/expand_indptr.h)
- [graphbolt/src/fused_csc_sampling_graph.cc](graphbolt/src/fused_csc_sampling_graph.cc)
- [graphbolt/src/index_select.cc](graphbolt/src/index_select.cc)
- [graphbolt/src/index_select.h](graphbolt/src/index_select.h)
- [graphbolt/src/python_binding.cc](graphbolt/src/python_binding.cc)
- [graphbolt/src/unique_and_compact.cc](graphbolt/src/unique_and_compact.cc)
- [graphbolt/src/utils.h](graphbolt/src/utils.h)
- [python/dgl/graphbolt/impl/cooperative_conv.py](python/dgl/graphbolt/impl/cooperative_conv.py)
- [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py](python/dgl/graphbolt/impl/fused_csc_sampling_graph.py)
- [python/dgl/graphbolt/internal/sample_utils.py](python/dgl/graphbolt/internal/sample_utils.py)
- [src/array/cuda/labor_sampling.cu](src/array/cuda/labor_sampling.cu)
- [tests/python/pytorch/graphbolt/impl/test_cooperative_minibatching_utils.py](tests/python/pytorch/graphbolt/impl/test_cooperative_minibatching_utils.py)
- [tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py](tests/python/pytorch/graphbolt/impl/test_fused_csc_sampling_graph.py)
- [tests/python/pytorch/graphbolt/internal/test_sample_utils.py](tests/python/pytorch/graphbolt/internal/test_sample_utils.py)

</details>



This page documents the GPU acceleration capabilities in GraphBolt, DGL's high-performance graph sampling and data loading system. GPU acceleration significantly improves the performance of graph sampling operations and is a key component of GraphBolt's efficiency for large-scale graph learning.

## Architecture Overview

GraphBolt's GPU acceleration is built on a layered architecture that integrates with PyTorch's CUDA capabilities while providing specialized graph operations. The system conditionally compiles GPU support and provides seamless integration with both CPU and GPU workflows.

```mermaid
flowchart TD
    subgraph "GraphBolt GPU Acceleration"
        GPU_FCG["GPU-Enhanced FusedCSCSamplingGraph"]
        GPUCache["GPU Graph Cache"]
        CUDAOps["CUDA Graph Operations"]
        UVA["Unified Virtual Addressing"]
        CoopMB["Cooperative Minibatching"]
    end

    subgraph "Lower-Level Components"
        CUDA["CUDA Runtime"]
        CUDACache["CUDA Caching Allocator"]
        Thrust["Thrust Library"]
        CUB["CUB Library"]
    end

    subgraph "Upper-Level API"
        Sampling["Sampling Operations"]
        IndexSelect["Index Selection"]
        GraphTransform["Graph Transformations"]
    end

    Sampling --> GPU_FCG
    IndexSelect --> GPU_FCG
    GraphTransform --> GPU_FCG

    GPU_FCG --> GPUCache
    GPU_FCG --> CUDAOps
    GPU_FCG --> UVA
    GPU_FCG --> CoopMB

    GPUCache --> CUDACache
    CUDAOps --> CUDA
    CUDAOps --> Thrust
    CUDAOps --> CUB
    UVA --> CUDA
    CoopMB --> CUDAOps
```

Sources: [graphbolt/src/python_binding.cc:12-140](). [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:349-356]()

## Core Components

### FusedCSCSamplingGraph with GPU Support

The `FusedCSCSamplingGraph` class is the central data structure for GPU-accelerated graph operations. It automatically dispatches operations to GPU implementations when the input tensors are on CUDA devices.

```mermaid
classDiagram
    class FusedCSCSamplingGraph {
        +torch::Tensor indptr_
        +torch::Tensor indices_
        +torch::optional~torch::Tensor~ node_type_offset_
        +torch::optional~torch::Tensor~ type_per_edge_
        +GPUGraphCache _gpu_graph_cache_
        +SampleNeighbors()
        +SampleNeighborsAsync()
        +InSubgraph()
    }
    
    class GPUGraphCache {
        +query()
        +query_async()
        +replace()
        +replace_async()
    }
    
    FusedCSCSamplingGraph -- GPUGraphCache
```

Sources: [graphbolt/include/graphbolt/fused_csc_sampling_graph.h:63-455](), [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:349-356]()

### CUDA Operations

GraphBolt provides a suite of CUDA-accelerated graph operations, including:

1. **Neighbor Sampling**: Efficiently sample neighboring nodes using GPU parallelization
2. **Index Selection**: Fast selection of elements from tensors, optimized for graph data
3. **Unique and Compact**: Deduplicate and remap node IDs efficiently on GPU
4. **In-Subgraph Computation**: Extract subgraphs based on specified nodes

These operations automatically leverage GPU acceleration when available.

Sources: [graphbolt/include/graphbolt/cuda_ops.h:19-333](), [graphbolt/include/graphbolt/cuda_sampling_ops.h:19-335]()

## Accelerated Graph Operations

### GPU-Accelerated Neighbor Sampling

Neighbor sampling is one of the most critical operations for GNN training. GraphBolt implements highly optimized CUDA kernels for this operation, using a combination of CSC graph representation and efficient parallel algorithms.

```mermaid
flowchart LR
    subgraph "Neighbor Sampling"
        direction TB
        A["Input: Seeds + Fanouts"] --> B["Compute Sample Numbers"]
        B --> C["Parallel Sampling on GPU"]
        C --> D["Construct Sampled Subgraph"]
        D --> E["Output: SampledSubgraphImpl"]
    end

    subgraph "GPU Optimizations"
        direction TB
        F["Kernel Parallelization"]
        G["Atomic Operations"]
        H["Coalesced Memory Access"]
        I["Shared Memory Usage"]
    end

    F --> C
    G --> C
    H --> C
    I --> C
```

The sampling algorithm uses atomic operations and shared memory to efficiently handle parallel sampling across different nodes:

```python
# Python API
subgraph = graph.sample_neighbors(seeds, fanouts, replace=False)
```

Sources: [graphbolt/src/cuda/neighbor_sampler.cu:73-104](), [graphbolt/src/cuda/neighbor_sampler.cu:201-305]()

### Unified Virtual Addressing (UVA)

GraphBolt uses CUDA's Unified Virtual Addressing to enable efficient data access across CPU and GPU memory. This allows for optimized operations even when some data resides on the CPU while other data is on the GPU.

```mermaid
flowchart TD
    subgraph "Unified Virtual Addressing (UVA)"
        A["Data on CPU<br>(Pinned Memory)"]
        B["Data on GPU<br>(CUDA Memory)"]
        C["Unified Address Space"]
        D["Direct Access Without Explicit Transfers"]
    end
    
    A --> C
    B --> C
    C --> D
    D --> E["Efficient Cross-Device Operations"]
```

UVA is particularly useful for graph operations where the graph structure may be too large to fit entirely on GPU memory, but needs to be accessed efficiently during computation.

Sources: [graphbolt/src/cuda/index_select_impl.cu:76-111](), [graphbolt/include/graphbolt/cuda_ops.h:226-227]()

## Memory Management and Optimization

### GPU Cache Line Optimization

GraphBolt is carefully optimized for GPU memory access patterns, with specific attention to cache line alignment:

```mermaid
flowchart TD
    subgraph "GPU Memory Optimization"
        A["Cache Line Size<br>(128 bytes)"]
        B["Aligned Memory Access"]
        C["Coalesced Memory Transactions"]
        D["Reduced Memory Latency"]
    end
    
    A --> B
    B --> C
    C --> D
```

The system uses cache-aligned memory access patterns to maximize memory bandwidth utilization, critical for graph operations that can be memory-bound.

Sources: [graphbolt/src/cuda/utils.h:12-14](), [graphbolt/src/cuda/index_select_csc_impl.cu:42-55]()

### CUDA Workspace Allocator

GraphBolt implements a custom `CUDAWorkspaceAllocator` that integrates with PyTorch's CUDA memory management:

```mermaid
classDiagram
    class CUDAWorkspaceAllocator {
        +value_type* allocate(ptrdiff_t size)
        +void deallocate(value_type* ptr, size_t)
        +AllocateStorage~T~(size_t size)
    }
    
    CUDAWorkspaceAllocator --> PyTorchCUDAAllocator: Uses
```

This allocator efficiently manages GPU memory for temporary workspace needed during graph operations, avoiding unnecessary memory copies and optimizing overall performance.

Sources: [graphbolt/src/cuda/common.h:55-91]()

## Cooperative Minibatching

Cooperative Minibatching is an advanced feature that enables efficient multi-GPU training by reducing redundant computation across devices. This technique was described in [arXiv:2310.12403](https://arxiv.org/abs/2310.12403) and is implemented in GraphBolt.

```mermaid
flowchart TD
    subgraph "Cooperative Minibatching Process"
        A["Assign Node IDs to Ranks"]
        B["Sort Nodes by Rank"]
        C["Distribute Computation"]
        D["All-to-All Communication"]
        E["Combine Results"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

The cooperative minibatching approach automatically partitions the work across multiple GPUs, reducing redundant sampling and feature computation for overlapping node neighborhoods.

Sources: [graphbolt/src/cuda/cooperative_minibatching_utils.h:36-42](), [python/dgl/graphbolt/internal/sample_utils.py:12-123](), [python/dgl/graphbolt/impl/cooperative_conv.py:12-26]()

## Unique and Compact Operations

GraphBolt implements highly optimized GPU operations for unique and compact operations, which are crucial for efficient graph neural network training:

```mermaid
flowchart TD
    subgraph "Unique and Compact"
        A["Input: Source IDs, Destination IDs"]
        B["Concatenate and Find Unique IDs"]
        C["Map IDs to Contiguous Space"]
        D["Partition Across Multiple GPUs"]
        E["Output: Compacted Representation"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
```

For multi-GPU scenarios, these operations efficiently partition unique node IDs across devices to enable cooperative computation.

Sources: [graphbolt/src/cuda/unique_and_compact_map.cu:48-156](), [graphbolt/src/unique_and_compact.cc:16-45]()

## Usage Guidelines

### Automatic GPU Acceleration

GraphBolt automatically detects and uses GPU acceleration when input tensors are on CUDA devices. No explicit configuration is needed beyond placing your graph data on the GPU.

```python
# Example of using GPU acceleration
import torch
import dgl.graphbolt as gb

# Create a graph on GPU
device = torch.device('cuda')
indptr = torch.tensor([0, 2, 5, 7, 9, 12], device=device)
indices = torch.tensor([0, 1, 4, 2, 3, 0, 1, 1, 2, 0, 3, 4], device=device)

# GPU-accelerated graph
graph = gb.fused_csc_sampling_graph(indptr, indices)

# Sampling will automatically use GPU
seeds = torch.tensor([0, 2, 4], device=device)
fanouts = torch.tensor([2])
sampled_subgraph = graph.sample_neighbors(seeds, fanouts)
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:843-864](), [graphbolt/src/fused_csc_sampling_graph.cc:287-313]()

### Asynchronous Operations

GraphBolt supports asynchronous GPU operations for improved performance in pipelined workflows:

```mermaid
flowchart LR
    subgraph "Asynchronous Execution"
        A["Issue Operation"] --> B["Continue CPU Work"]
        B --> C["Wait for Result<br>(if needed)"]
    end
```

Asynchronous operations are particularly useful in data loading pipelines, where multiple operations can be overlapped to maximize throughput.

```python
# Example of asynchronous sampling
async_subgraph = graph.sample_neighbors(seeds, fanouts, async_op=True)
# Do other work...
result = async_subgraph.wait()  # Get result when needed
```

Sources: [python/dgl/graphbolt/impl/fused_csc_sampling_graph.py:853-858](), [graphbolt/src/fused_csc_sampling_graph.cc:366-374]()

## Performance Considerations

### Memory Pinning

For optimal performance with UVA operations, it's recommended to pin CPU memory that will be accessed by the GPU:

```python
# Pin CPU tensor for efficient GPU access
cpu_tensor = torch.tensor([...], pin_memory=True)
```

This creates a special memory mapping that allows the GPU to access CPU memory more efficiently.

Sources: [graphbolt/src/cuda/index_select_impl.cu:76-111]()

### GPU Cache Management

The `GPUGraphCache` provides cache management for graph structures on the GPU, offering query and replacement operations to efficiently handle graph data that exceeds GPU memory capacity.

```mermaid
classDiagram
    class GPUGraphCache {
        +query(keys)
        +query_async(keys)
        +replace(keys, values)
        +replace_async(keys, values)
    }
```

Sources: [graphbolt/src/python_binding.cc:129-139]()

## Conclusion

GPU acceleration is a cornerstone of GraphBolt's performance for large-scale graph learning. By leveraging optimized CUDA implementations for core graph operations, efficient memory management, and advanced features like cooperative minibatching, GraphBolt provides a high-performance foundation for GNN training on large graphs.

---

# Page: Distributed Processing

# Distributed Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dgl/distributed/__init__.py](python/dgl/distributed/__init__.py)
- [python/dgl/distributed/dist_context.py](python/dgl/distributed/dist_context.py)
- [python/dgl/distributed/dist_dataloader.py](python/dgl/distributed/dist_dataloader.py)
- [python/dgl/distributed/dist_graph.py](python/dgl/distributed/dist_graph.py)
- [python/dgl/distributed/dist_tensor.py](python/dgl/distributed/dist_tensor.py)
- [python/dgl/distributed/graph_partition_book.py](python/dgl/distributed/graph_partition_book.py)
- [python/dgl/distributed/graph_services.py](python/dgl/distributed/graph_services.py)
- [python/dgl/distributed/kvstore.py](python/dgl/distributed/kvstore.py)
- [python/dgl/distributed/partition.py](python/dgl/distributed/partition.py)
- [python/dgl/distributed/rpc.py](python/dgl/distributed/rpc.py)
- [python/dgl/distributed/rpc_client.py](python/dgl/distributed/rpc_client.py)
- [python/dgl/distributed/rpc_server.py](python/dgl/distributed/rpc_server.py)
- [python/dgl/distributed/standalone_kvstore.py](python/dgl/distributed/standalone_kvstore.py)
- [src/rpc/rpc.cc](src/rpc/rpc.cc)
- [src/rpc/rpc.h](src/rpc/rpc.h)
- [tests/distributed/test_dist_graph_store.py](tests/distributed/test_dist_graph_store.py)
- [tests/distributed/test_distributed_sampling.py](tests/distributed/test_distributed_sampling.py)
- [tests/distributed/test_mp_dataloader.py](tests/distributed/test_mp_dataloader.py)
- [tests/distributed/test_new_kvstore.py](tests/distributed/test_new_kvstore.py)
- [tests/distributed/test_partition.py](tests/distributed/test_partition.py)
- [tests/distributed/test_rpc.py](tests/distributed/test_rpc.py)

</details>



This page documents DGL's distributed processing system, which enables training graph neural networks on large graphs that can't fit on a single machine by partitioning graphs across multiple machines. For basic graph concepts, see [Overview](#1), and for single-machine optimizations, see [GraphBolt](#3).

## Overview of Distributed Processing

DGL's distributed processing system partitions large graphs across multiple machines and provides APIs for distributed training that closely mimic those of a single-machine setting. The system has several key components:

1. **Graph Partitioning** - Divides a large graph into smaller parts
2. **Distributed Graph (DistGraph)** - Provides a unified view of the partitioned graph
3. **RPC System** - Enables communication between machines
4. **Distributed Sampling** - Allows efficient neighbor sampling across partitions
5. **Distributed Data Loading** - Provides parallel data loading from partitions

Sources: [python/dgl/distributed/__init__.py:1-31](), [python/dgl/distributed/dist_graph.py:648-776]()

## System Architecture

```mermaid
flowchart TD
    subgraph "Client Machine"
        DistGraph["DistGraph\n(Client View)"]
        DistTensor["DistTensor\n(Distributed Node/Edge Features)"]
        Sampler["Distributed Sampling"]
        DataLoader["DistDataLoader"]
        
        DistGraph --> Sampler
        DistGraph <--> DistTensor
        Sampler --> DataLoader
    end
    
    subgraph "Server Machines"
        Server1["DistGraphServer\n(Machine 1)"]
        Server2["DistGraphServer\n(Machine 2)"]
        Server3["DistGraphServer\n(Machine 3)"]
        
        subgraph "ServerComponents"
            KVStore["KVStore\n(Distributed Key-Value Store)"]
            PartitionBook["Partition Book\n(Mapping between global IDs and partitions)"]
            LocalGraph["Local Graph Partition"]
        end
        
        Server1 --- Server2
        Server2 --- Server3
        Server1 --- Server3
        
        Server1 --> ServerComponents
        Server2 --> ServerComponents
        Server3 --> ServerComponents
    end
    
    DistGraph <--"RPC"--> Server1
    DistGraph <--"RPC"--> Server2
    DistGraph <--"RPC"--> Server3
```

The distributed system uses a client-server architecture. The servers host partitioned graph data and serve requests from clients. Clients interact with servers via RPC calls to access graph data, perform sampling, and other operations. Both sides use the same partitioning logic to coordinate access.

Sources: [python/dgl/distributed/dist_graph.py:487-645](), [python/dgl/distributed/rpc.py:1-56]()

## Graph Partitioning

The first step in distributed training is to partition the graph. DGL's partitioning system divides a graph into multiple smaller parts that can be loaded on different machines.

```mermaid
flowchart TD
    g["Original Graph (g)"] --> partition["partition_graph()"]
    partition --> metadata["Partition Metadata\n(JSON)"]
    partition --> NodeMap["Node Mapping\n(nid -> partition_id)"]
    partition --> EdgeMap["Edge Mapping\n(eid -> partition_id)"]
    
    partition --> subgraph1["Partition 1\n- Graph Structure\n- Node Features\n- Edge Features"]
    partition --> subgraph2["Partition 2\n- Graph Structure\n- Node Features\n- Edge Features"]
    partition --> subgraph3["Partition N\n- Graph Structure\n- Node Features\n- Edge Features"]
    
    subgraph "Directory Structure"
        metadata
        dir1["part0/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
        dir2["part1/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
        dir3["partN/\n- graph.dgl\n- node_feats.dgl\n- edge_feats.dgl"]
    end
    
    subgraph1 --> dir1
    subgraph2 --> dir2
    subgraph3 --> dir3
```

### Partitioning Process

1. **Node Assignment**: Nodes are assigned to partitions using methods like Metis or random assignment
2. **HALO Node Creation**: To ensure proper message passing across partition boundaries, nodes from other partitions that are adjacent to local nodes are included as HALO nodes
3. **Feature Splitting**: Node and edge features are split according to partition assignments
4. **Storage**: Each partition's data is saved to disk for later loading by servers

Sources: [python/dgl/distributed/partition.py:817-952](), [python/dgl/distributed/partition.py:287-406]()

### Partition Book

Each partition has a partition book that manages the mapping between node/edge IDs in the global graph and their location in partitions:

```mermaid
flowchart LR
    subgraph "Partition Book"
        direction TB
        NodeIDMapping["Node ID Mapping\n(global_nid → part_id, local_nid)"]
        EdgeIDMapping["Edge ID Mapping\n(global_eid → part_id, local_eid)"]
        RangePartitionPolicy["Range Partition Policy"]
    end
    
    GlobalNID["Global Node ID"] --> NodeIDMapping
    GlobalEID["Global Edge ID"] --> EdgeIDMapping
    
    NodeIDMapping --> LocalNID["Local Node ID"]
    EdgeIDMapping --> LocalEID["Local Edge ID"]
    NodeIDMapping --> PartID["Partition ID"]
    EdgeIDMapping --> PartID
```

The partition book is critical for translating between global IDs (used by clients) and local IDs (used within partitions), enabling transparent access to the distributed graph.

Sources: [python/dgl/distributed/graph_partition_book.py:226-230](), [python/dgl/distributed/graph_partition_book.py:605-608]()

## DistGraph: Distributed Graph Interface

`DistGraph` provides a unified view of a partitioned graph, allowing clients to interact with it as if it were a single graph:

```mermaid
flowchart TD
    subgraph "DistGraph Client"
        Init["initialize()"] --> DG["DistGraph(graph_name)"]
        DG --> NodeData["g.ndata - Node Features"]
        DG --> EdgeData["g.edata - Edge Features"]
        DG --> GraphOps["Graph Operations\n- num_nodes()\n- num_edges()\n- in_degrees()\n- out_degrees()\n- find_edges()"]
    end
    
    subgraph "Servers"
        Server1["DistGraphServer 1"]
        Server2["DistGraphServer 2"]
        ServerN["DistGraphServer N"]
    end
    
    DG <--"RPC Calls"--> Server1
    DG <--"RPC Calls"--> Server2
    DG <--"RPC Calls"--> ServerN
```

### Operating Modes

`DistGraph` operates in two modes:

1. **Standalone Mode**: Uses a single partition for testing/debugging
2. **Distributed Mode**: Uses multiple partitions across machines for actual distributed training

### Key Components

- **Node/Edge Data Access**: Access node and edge features stored across partitions
- **Graph Queries**: Perform operations like finding edges, computing degrees, etc.
- **Partition Book**: Track mapping between global and local IDs

Sources: [python/dgl/distributed/dist_graph.py:648-776](), [python/dgl/distributed/dist_graph.py:282-345]()

## DistGraphServer

The `DistGraphServer` class manages partitioned graph data on the server side:

```mermaid
flowchart TD
    subgraph "DistGraphServer"
        LoadPartition["Load Partition Data"]
        CreateService["Create Graph Services"]
        SharedMem["Share Memory with Clients"]
        RPCService["Handle RPC Requests"]
        
        LoadPartition --> CreateService
        CreateService --> SharedMem
        SharedMem --> RPCService
    end
    
    LoadPartition <-- "partition_graph()" --> PartitionData["Partitioned Data on Disk"]
    RPCService <--> Client["DistGraph Client"]
```

The server loads a graph partition and associated features, then serves requests from clients through RPC calls. It can operate with multiple servers per machine for fault tolerance.

Sources: [python/dgl/distributed/dist_graph.py:488-645]()

## Distributed Tensor (DistTensor)

`DistTensor` provides a distributed tensor abstraction for storing and accessing node/edge features:

```mermaid
flowchart LR
    subgraph "DistTensor"
        Creation["DistTensor Creation"]
        IndexOps["Indexing Operations\n- tensor[idx]\n- tensor[idx] = val"]
        Metadata["Metadata Access\n- shape\n- dtype"]
    end
    
    Creation --> |"Partition Policy"| KVStore["Distributed KVStore"]
    IndexOps --> |"Pull/Push"| KVStore
```

Features:
- Sharded across machines based on partition policy
- Acts like a regular tensor with indexing operations
- Automatically routes requests to the appropriate partition

Sources: [python/dgl/distributed/dist_tensor.py:13-178]()

## Distributed Sampling

Distributed sampling allows extracting mini-batches from partitioned graphs for training:

```mermaid
flowchart TD
    subgraph "Client"
        SeedNodes["Seed Nodes (Global IDs)"]
        SampleAPI["sample_neighbors(g, nodes, fanout)"]
        SampledGraph["Sampled Subgraph"]
    end
    
    subgraph "Servers"
        SampleReq1["Sample Request to Server 1"]
        SampleReq2["Sample Request to Server 2"]
        SampleReqN["Sample Request to Server N"]
        
        LocalSample1["Local Sampling on Partition 1"]
        LocalSample2["Local Sampling on Partition 2"]
        LocalSampleN["Local Sampling on Partition N"]
    end
    
    SeedNodes --> SampleAPI
    SampleAPI --> SampleReq1
    SampleAPI --> SampleReq2
    SampleAPI --> SampleReqN
    
    SampleReq1 --> LocalSample1 --> Combine["Combine Results"]
    SampleReq2 --> LocalSample2 --> Combine
    SampleReqN --> LocalSampleN --> Combine
    
    Combine --> SampledGraph
```

The sampling process:

1. Client specifies nodes and fanout
2. Requests are sent to servers hosting relevant partitions
3. Each server performs local sampling
4. Results are combined into a single subgraph

Key sampling functions:
- `sample_neighbors`: Sample neighboring nodes
- `sample_etype_neighbors`: Sample neighboring nodes of specific edge types
- `in_subgraph`: Extract subgraph of incoming edges

Sources: [python/dgl/distributed/graph_services.py:1-56](), [python/dgl/distributed/graph_services.py:86-252]()

## Distributed DataLoaders

Distributed DataLoaders enable efficient parallel data loading in distributed training:

```mermaid
flowchart TD
    subgraph "Distributed DataLoaders"
        DistDataLoader["DistDataLoader"]
        NodeLoader["DistNodeDataLoader"]
        EdgeLoader["DistEdgeDataLoader"]
    end
    
    subgraph "Components"
        NodeCollator["NodeCollator"]
        EdgeCollator["EdgeCollator"]
        SamplerPool["Sampler Process Pool"]
    end
    
    subgraph "Usage"
        Dataset["Dataset (Node/Edge IDs)"] --> DistDataLoader
        SamplingFunc["Sampling Function"] --> DistDataLoader
        BatchSize["Batch Size"] --> DistDataLoader
        DistDataLoader --> MiniBatches["Mini-Batches for Training"]
    end
    
    NodeLoader --> NodeCollator
    EdgeLoader --> EdgeCollator
    NodeCollator --> SamplerPool
    EdgeCollator --> SamplerPool
```

Features:
- Uses worker processes from `initialize()`
- Parallel sampling and collation
- Similar interface to PyTorch's DataLoader

Sources: [python/dgl/distributed/dist_dataloader.py:23-106](), [python/dgl/distributed/dist_dataloader.py:447-493]()

## RPC System

DGL's RPC system enables communication between distributed components:

```mermaid
flowchart LR
    subgraph "RPC Components"
        Request["Request Classes"]
        Response["Response Classes"]
        SendRecv["Send/Receive Functions"]
        Service["Service Registration"]
    end
    
    subgraph "Communication"
        Client["Client Process"] -->|"send_request()"| Server["Server Process"]
        Server -->|"send_response()"| Client
    end
    
    Request --> |"Used by"| Client
    Response --> |"Used by"| Server
    SendRecv --> |"Used by"| Client
    SendRecv --> |"Used by"| Server
    Service --> |"Used by"| Server
```

Key components:
- Request/Response abstractions
- Service registration 
- Sender and receiver components for network communication

Sources: [python/dgl/distributed/rpc.py:37-56](), [python/dgl/distributed/rpc.py:56-106]()

## Distributed Initialization and Finalization

```mermaid
flowchart TD
    subgraph "Client Initialization"
        Initialize["dgl.distributed.initialize()"]
        Connect["Connect to Servers"]
        InitRPC["Initialize RPC"]
        InitKVStore["Initialize KVStore"]
    end
    
    subgraph "Server Initialization"
        StartServer["start_server()"]
        LoadGraph["Load Graph Partition"]
        InitService["Initialize Services"]
    end
    
    subgraph "Finalization"
        ExitClient["exit_client()"]
        ServerExit["Server Exit"]
    end
    
    Initialize --> Connect --> InitRPC --> InitKVStore
    StartServer --> LoadGraph --> InitService
    ExitClient --> ServerExit
```

The initialization process:
1. Clients call `initialize()` to connect to servers
2. Servers load partition data and start services
3. Clients can exit by calling `exit_client()`

Sources: [python/dgl/distributed/dist_context.py:38-56](), [python/dgl/distributed/rpc_server.py:11-43]()

## Usage Example

Here's a typical usage pattern for distributed training:

```python
# Initialize distributed components
dgl.distributed.initialize('ip_config.txt')

# Create distributed graph
g = dgl.distributed.DistGraph('graph_name')

# Define sampling function
def sample(seeds):
    seeds = th.LongTensor(seeds)
    frontier = dgl.distributed.sample_neighbors(g, seeds, fanout=10)
    return dgl.to_block(frontier, seeds)

# Create data loader
train_nids = th.LongTensor([...])  # Training nodes
dataloader = dgl.distributed.DistDataLoader(
    dataset=train_nids,
    batch_size=1000,
    collate_fn=sample,
    shuffle=True)

# Training loop
for epoch in range(num_epochs):
    for blocks in dataloader:
        input_features = g.ndata['features'][blocks[0].srcdata[dgl.NID]]
        labels = g.ndata['labels'][blocks[-1].dstdata[dgl.NID]]
        logits = model(blocks, input_features)
        loss = F.cross_entropy(logits, labels)
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
```

Sources: [python/dgl/distributed/dist_graph.py:689-714]()

## Summary

DGL's distributed processing system allows scaling graph neural networks to large graphs by:

1. Partitioning graphs across multiple machines
2. Providing distributed versions of core DGL abstractions (graphs, tensors, sampling)
3. Enabling efficient communication between components through RPC
4. Supporting parallel data loading for distributed training

The system is designed to be easy to use, with an API that closely resembles single-machine DGL. This makes it straightforward to scale existing code to larger graphs with minimal changes.

Sources: [python/dgl/distributed/__init__.py:1-31]()

---

# Page: Graph Partitioning

# Graph Partitioning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dgl/distributed/__init__.py](python/dgl/distributed/__init__.py)
- [python/dgl/distributed/dist_context.py](python/dgl/distributed/dist_context.py)
- [python/dgl/distributed/dist_dataloader.py](python/dgl/distributed/dist_dataloader.py)
- [python/dgl/distributed/dist_graph.py](python/dgl/distributed/dist_graph.py)
- [python/dgl/distributed/dist_tensor.py](python/dgl/distributed/dist_tensor.py)
- [python/dgl/distributed/graph_partition_book.py](python/dgl/distributed/graph_partition_book.py)
- [python/dgl/distributed/graph_services.py](python/dgl/distributed/graph_services.py)
- [python/dgl/distributed/kvstore.py](python/dgl/distributed/kvstore.py)
- [python/dgl/distributed/partition.py](python/dgl/distributed/partition.py)
- [python/dgl/distributed/rpc.py](python/dgl/distributed/rpc.py)
- [python/dgl/distributed/rpc_client.py](python/dgl/distributed/rpc_client.py)
- [python/dgl/distributed/rpc_server.py](python/dgl/distributed/rpc_server.py)
- [python/dgl/distributed/standalone_kvstore.py](python/dgl/distributed/standalone_kvstore.py)
- [src/rpc/rpc.cc](src/rpc/rpc.cc)
- [src/rpc/rpc.h](src/rpc/rpc.h)
- [tests/distributed/test_dist_graph_store.py](tests/distributed/test_dist_graph_store.py)
- [tests/distributed/test_distributed_sampling.py](tests/distributed/test_distributed_sampling.py)
- [tests/distributed/test_mp_dataloader.py](tests/distributed/test_mp_dataloader.py)
- [tests/distributed/test_new_kvstore.py](tests/distributed/test_new_kvstore.py)
- [tests/distributed/test_partition.py](tests/distributed/test_partition.py)
- [tests/distributed/test_rpc.py](tests/distributed/test_rpc.py)
- [tests/tools/test_dist_part.py](tests/tools/test_dist_part.py)
- [tests/tools/test_parmetis.py](tests/tools/test_parmetis.py)
- [tools/dispatch_data.py](tools/dispatch_data.py)
- [tools/distpartitioning/array_readwriter/parquet.py](tools/distpartitioning/array_readwriter/parquet.py)
- [tools/distpartitioning/constants.py](tools/distpartitioning/constants.py)
- [tools/distpartitioning/convert_partition.py](tools/distpartitioning/convert_partition.py)
- [tools/distpartitioning/data_proc_pipeline.py](tools/distpartitioning/data_proc_pipeline.py)
- [tools/distpartitioning/data_shuffle.py](tools/distpartitioning/data_shuffle.py)
- [tools/distpartitioning/dataset_utils.py](tools/distpartitioning/dataset_utils.py)
- [tools/distpartitioning/dist_lookup.py](tools/distpartitioning/dist_lookup.py)
- [tools/distpartitioning/globalids.py](tools/distpartitioning/globalids.py)
- [tools/distpartitioning/gloo_wrapper.py](tools/distpartitioning/gloo_wrapper.py)
- [tools/distpartitioning/parmetis_postprocess.py](tools/distpartitioning/parmetis_postprocess.py)
- [tools/distpartitioning/parmetis_preprocess.py](tools/distpartitioning/parmetis_preprocess.py)
- [tools/distpartitioning/parmetis_wrapper.py](tools/distpartitioning/parmetis_wrapper.py)
- [tools/distpartitioning/utils.py](tools/distpartitioning/utils.py)
- [tools/partition_algo/random_partition.py](tools/partition_algo/random_partition.py)
- [tools/verification_utils.py](tools/verification_utils.py)
- [tools/verify_partitions.py](tools/verify_partitions.py)

</details>



Graph partitioning in DGL is a critical component for distributed graph learning, enabling the processing of large graphs that cannot fit into a single machine's memory. This page explains how DGL divides graphs into partitions, distributes them across multiple machines, and maintains the necessary metadata for distributed training and inference.

For information about distributed training using these partitions, see [Distributed Training](#4.2). For information about DGL's remote procedure call mechanisms used by distributed training, see [RPC and KVStore](#4.3).

## Overview of Graph Partitioning

Graph partitioning divides a large graph into smaller, more manageable pieces called partitions. Each partition is assigned to a different machine in a distributed training setup. This division enables parallel processing of graph data that would otherwise be too large to fit in a single machine's memory.

```mermaid
flowchart TD
    subgraph "Graph Partitioning Process"
        A["Original Graph"] --> B["Partition Algorithm\n(Metis/Random)"]
        B --> C["Multiple Graph Partitions"]
        C --> D["Partition Metadata"]
        C --> E["Node/Edge Features for Each Partition"]
    end

    subgraph "Distributed Training"
        C --> F["Distributed Graph Servers"]
        F --> G["Distributed Training"]
    end
```

In DGL's partitioning system:

1. Each node and edge is assigned to exactly one partition (its "owner" partition)
2. Partitions include "halo nodes" (copies of nodes from other partitions) to maintain graph connectivity
3. The system maintains mappings between global IDs and partition-local IDs
4. Both node and edge features are partitioned along with the graph structure

Sources:
- [python/dgl/distributed/partition.py:817-941]()
- [python/dgl/distributed/dist_graph.py:647-775]()

## Key Concepts

### Partition Structure

When a graph is partitioned, DGL creates several components for each partition:

```mermaid
flowchart LR
    subgraph "Partition Components"
        A["Graph Structure\n(graph.dgl)"] 
        B["Node Features\n(node_feats.dgl)"]
        C["Edge Features\n(edge_feats.dgl)"]
        D["Partition Metadata\n(graph_name.json)"]
    end
```

The partitioned data is organized in the following directory structure:

```
data_root_dir/
  |-- graph_name.json     # partition configuration file in JSON
  |-- node_map.npy        # partition id of each node (optional)
  |-- edge_map.npy        # partition id of each edge (optional)
  |-- part0/              # data for partition 0
      |-- node_feats.dgl  # node features stored in binary format
      |-- edge_feats.dgl  # edge features stored in binary format
      |-- graph.dgl       # graph structure of this partition stored in binary format
  |-- part1/              # data for partition 1
      |-- node_feats.dgl
      |-- edge_feats.dgl
      |-- graph.dgl
```

Sources:
- [python/dgl/distributed/partition.py:846-894]()
- [tests/distributed/test_partition.py:49-166]()

### Partition Book

The partition book is a critical component that keeps track of how nodes and edges are distributed across partitions. It serves as a mapping service that translates between:

1. Global node/edge IDs and partition-local node/edge IDs
2. Global node/edge IDs and their owner partition IDs

```mermaid
classDiagram
    class GraphPartitionBook {
        +num_partitions()
        +num_nodes()
        +num_edges()
        +nid2partid(nid) int
        +eid2partid(eid) int
        +nid2localnid(nid, partid) int
        +eid2localeid(eid, partid) int
        +partid
    }
    
    class RangePartitionBook {
        +node_map dict
        +edge_map dict
        +ntypes dict
        +etypes dict
    }
    
    GraphPartitionBook <|-- RangePartitionBook
```

Sources:
- [python/dgl/distributed/graph_partition_book.py:601-604]()
- [python/dgl/distributed/dist_graph.py:380-420]()

### Inner Nodes vs. HALO Nodes

Each partition contains two types of nodes:

1. **Inner nodes**: Nodes that actually belong to this partition
2. **HALO nodes**: Copies of nodes from other partitions that connect to inner nodes

This distinction is important for distributed training, as only inner nodes and edges should be processed during computation to avoid duplication.

```mermaid
graph TD
    subgraph "Partition 1"
        A["Inner Node A"] --- B["Inner Node B"]
        A --- C["HALO Node C"]
        B --- C
    end
    
    subgraph "Partition 2"
        D["HALO Node A"] --- E["HALO Node B"]
        D --- F["Inner Node C"]
        E --- F
    end
    
    classDef inner fill:#fff,stroke:#333,stroke-width:2px
    classDef halo fill:#fff,stroke:#333,stroke-width:1px,stroke-dasharray: 5 5
    
    class A,B,F inner
    class C,D,E halo
```

In the diagram above, nodes A and B are inner nodes in Partition 1, while node C is a HALO node (a copy of a node that actually belongs to Partition 2). Similarly, in Partition 2, nodes A and B are HALO nodes, while C is an inner node.

Sources:
- [python/dgl/distributed/partition.py:132-152]()
- [python/dgl/distributed/dist_graph.py:331-340]()

## Partitioning Process

### Partitioning Algorithm

DGL supports multiple partitioning methods:

1. **Metis**: A graph partitioning algorithm that minimizes edge cuts across partitions
2. **Random**: A simple method that randomly assigns nodes to partitions

The choice of partitioning method affects both the performance and load balance of distributed training.

```mermaid
flowchart TD
    A["Input Graph"] --> B{"Select Partition Method"}
    B -->|"Metis (Default)"| C["Metis Partitioning"]
    B -->|"Random"| D["Random Partitioning"]
    
    C --> E["Assign Nodes to Partitions\nMinimizing Edge Cuts"]
    D --> F["Randomly Assign Nodes\nto Partitions"]
    
    E --> G["Construct Partition Graph Structure"]
    F --> G
    
    G --> H["Split Node/Edge Features"]
    H --> I["Save Partitioned Data"]
```

Sources:
- [python/dgl/distributed/partition.py:817-941]()
- [tests/distributed/test_partition.py:438-454]()

### Partitioning Function

The main function for partitioning is `partition_graph`, which handles the entire process:

```python
def partition_graph(
    g,                       # Input graph
    graph_name,              # Name for the partitioned graph
    num_parts,               # Number of partitions
    out_path,                # Output directory path
    num_hops=1,              # Number of hops of HALO nodes
    part_method="metis",     # Partition method
    balance_ntypes=None,     # Node type balancing
    balance_edges=False,     # Edge balancing
    return_mapping=False,    # Whether to return ID mappings
    num_trainers_per_machine=1,  # Number of training processes per machine
    objtype="cut",           # Metis objective function type
    graph_formats=None,      # Graph formats to store
    use_graphbolt=False,     # Whether to use GraphBolt format
    **kwargs,
)
```

Sources:
- [python/dgl/distributed/partition.py:817-819]()

### ID Remapping

During partitioning, nodes and edges are assigned new local IDs within each partition. The mapping between global IDs and local IDs is maintained by the partition book.

```mermaid
flowchart LR
    subgraph "Global Graph"
        GN["Global Node IDs\n(0 to N-1)"]
        GE["Global Edge IDs\n(0 to E-1)"]
    end
    
    subgraph "Partition Book" 
        PB["ID Mapping Tables"]
    end
    
    subgraph "Partition 0"
        P0N["Local Node IDs\n(0 to n0-1)"]
        P0E["Local Edge IDs\n(0 to e0-1)"]
    end
    
    subgraph "Partition 1"
        P1N["Local Node IDs\n(0 to n1-1)"]
        P1E["Local Edge IDs\n(0 to e1-1)"]
    end
    
    GN --> PB --> P0N
    GN --> PB --> P1N
    GE --> PB --> P0E
    GE --> PB --> P1E
```

Sources:
- [python/dgl/distributed/partition.py:611-657]()
- [python/dgl/distributed/graph_partition_book.py:486-586]()

## Heterogeneous Graph Support

DGL's partitioning system fully supports heterogeneous graphs, which contain multiple types of nodes and edges.

### Heterogeneous Graph Partitioning

When partitioning a heterogeneous graph, the process handles each node and edge type separately but maintains the connections between them.

```mermaid
flowchart TD
    A["Heterogeneous Graph\nwith Multiple Node/Edge Types"] --> B["Partition Algorithm"]
    B --> C["Partitioned Graph\nwith Node/Edge Type Information Preserved"]
    
    subgraph "Partition 0"
        P0_NT1["Node Type 1"]
        P0_NT2["Node Type 2"]
        P0_ET1["Edge Type 1"]
        P0_ET2["Edge Type 2"]
    end
    
    subgraph "Partition 1"
        P1_NT1["Node Type 1"]
        P1_NT2["Node Type 2"]
        P1_ET1["Edge Type 1"]
        P1_ET2["Edge Type 2"]
    end
    
    C --> P0_NT1
    C --> P0_NT2
    C --> P0_ET1
    C --> P0_ET2
    C --> P1_NT1
    C --> P1_NT2
    C --> P1_ET1
    C --> P1_ET2
```

Sources:
- [python/dgl/distributed/partition.py:227-285]()
- [tests/distributed/test_partition.py:438-587]()

### Type-Specific Balancing

DGL can balance the partitioning across different node types to ensure each partition has approximately the same number of nodes of each type.

```mermaid
flowchart LR
    A["Heterogeneous Graph"] --> B["Metis Partitioning\nwith Type Balancing"]
    
    B --> C{"Balanced Distribution\nacross Types"}
    
    C --> D["Partition 0:\n- 5000 nodes of type A\n- 5000 nodes of type B"]
    C --> E["Partition 1:\n- 5000 nodes of type A\n- 5000 nodes of type B"]
```

Sources:
- [python/dgl/distributed/partition.py:825-829]()
- [tests/distributed/test_partition.py:425-432]()

## Using Partitioned Graphs

### Loading Partitions

After partitioning, you can load a partition using the `load_partition` function:

```python
def load_partition(part_config, part_id, load_feats=True, use_graphbolt=False):
    """Load data of a partition from the data path."""
    # Returns:
    # - Graph partition structure
    # - Node features
    # - Edge features
    # - Graph partition book
    # - Graph name
    # - Node types
    # - Edge types
```

Sources:
- [python/dgl/distributed/partition.py:286-401]()
- [tests/distributed/test_dist_graph_store.py:42-56]()

### DistGraph

To use partitioned graphs in distributed training, DGL provides the `DistGraph` class:

```mermaid
classDiagram
    class DistGraph {
        +graph_name str
        +num_nodes() int
        +num_edges() int
        +nodes
        +edges
        +ndata
        +edata
        +get_partition_book() GraphPartitionBook
        +find_edges(eids)
        +in_degrees(nids)
        +out_degrees(nids)
    }
```

Sources:
- [python/dgl/distributed/dist_graph.py:648-775]()
- [tests/distributed/test_dist_graph_store.py:98-503]()

### Distributed Sampling

Once a graph is partitioned and loaded into `DistGraph`, you can perform distributed sampling operations:

```mermaid
flowchart TD
    A["DistGraph"] --> B["sample_neighbors"]
    A --> C["sample_etype_neighbors"]
    A --> D["in_subgraph"]
    A --> E["find_edges"]
    
    B --> F["Sampled Subgraph"]
    C --> F
    D --> F
    E --> G["Source-Destination Nodes"]
```

Sources:
- [python/dgl/distributed/graph_services.py:28-41]()
- [tests/distributed/test_distributed_sampling.py:95-132]()

## Advanced Features

### GraphBolt Support

DGL has added support for GraphBolt format in partitioning, which provides high-performance graph sampling for distributed training.

```mermaid
flowchart LR
    A["DGL Partitioned Graph"] -->|"Convert"| B["GraphBolt Format"]
    
    B --> C["High-performance Sampling"]
    B --> D["Efficient Feature Access"]
    B --> E["GPU Acceleration"]
```

To use GraphBolt format, set `use_graphbolt=True` when calling `partition_graph`.

Sources:
- [python/dgl/distributed/partition.py:696-726]()
- [tests/distributed/test_mp_dataloader.py:373-397]()

### Optimizing Partitioning

For optimal performance, consider:

1. **Balance constraints**: Use `balance_ntypes` and `balance_edges` to ensure balanced workloads
2. **Number of hops**: Set appropriate `num_hops` for HALO nodes to balance partition size and communication
3. **Graph formats**: Specify `graph_formats` to optimize for your workload's access patterns

Sources:
- [python/dgl/distributed/partition.py:836-958]()
- [tests/distributed/test_partition.py:425-432]()

## Example Workflow

Here's a high-level workflow for partitioning and using distributed graphs:

```mermaid
flowchart TD
    A["Load Graph"] --> B["Partition Graph"]
    B --> C["Start DistGraphServer on Each Machine"]
    C --> D["Initialize DistGraph on Each Machine"]
    D --> E["Perform Distributed Training/Inference"]
    
    subgraph "For Each Training Step"
        E --> F["Sample from DistGraph"]
        F --> G["Compute Forward/Backward Pass"]
        G --> H["Synchronize Parameters"]
        H --> E
    end
```

Sources:
- [tests/distributed/test_dist_graph_store.py:160-202]()
- [tests/distributed/test_mp_dataloader.py:160-206]()

## Conclusion

Graph partitioning is a critical component of DGL's distributed training system. It enables processing large graphs that cannot fit into a single machine's memory by dividing the graph into smaller partitions and distributing them across multiple machines. The partitioning system maintains the necessary metadata to support distributed operations like sampling, feature access, and message passing.

By understanding and properly configuring graph partitioning, you can effectively scale your graph learning workloads to large graphs and distributed computing environments.

---

# Page: Distributed Training

# Distributed Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile.awscli](docker/Dockerfile.awscli)
- [examples/graphbolt/disk_based_feature/node_classification.py](examples/graphbolt/disk_based_feature/node_classification.py)
- [examples/graphbolt/node_classification.py](examples/graphbolt/node_classification.py)
- [examples/graphbolt/pyg/hetero/node_classification.py](examples/graphbolt/pyg/hetero/node_classification.py)
- [examples/graphbolt/pyg/labor/load_dataset.py](examples/graphbolt/pyg/labor/load_dataset.py)
- [examples/graphbolt/pyg/labor/node_classification.py](examples/graphbolt/pyg/labor/node_classification.py)
- [examples/graphbolt/pyg/multigpu/node_classification.py](examples/graphbolt/pyg/multigpu/node_classification.py)
- [examples/graphbolt/pyg/node_classification_advanced.py](examples/graphbolt/pyg/node_classification_advanced.py)
- [examples/graphbolt/rgcn/hetero_rgcn.py](examples/graphbolt/rgcn/hetero_rgcn.py)
- [examples/multigpu/graphbolt/node_classification.py](examples/multigpu/graphbolt/node_classification.py)
- [examples/pytorch/rgcn/experimental/README.md](examples/pytorch/rgcn/experimental/README.md)
- [examples/pytorch/rgcn/experimental/get_mag_data.py](examples/pytorch/rgcn/experimental/get_mag_data.py)
- [examples/pytorch/rgcn/experimental/verify_mag_partitions.py](examples/pytorch/rgcn/experimental/verify_mag_partitions.py)
- [examples/pytorch/rgcn/experimental/write_mag.py](examples/pytorch/rgcn/experimental/write_mag.py)
- [python/dgl/distributed/__init__.py](python/dgl/distributed/__init__.py)
- [python/dgl/distributed/dist_context.py](python/dgl/distributed/dist_context.py)
- [python/dgl/distributed/dist_dataloader.py](python/dgl/distributed/dist_dataloader.py)
- [python/dgl/distributed/dist_graph.py](python/dgl/distributed/dist_graph.py)
- [python/dgl/distributed/dist_tensor.py](python/dgl/distributed/dist_tensor.py)
- [python/dgl/distributed/graph_partition_book.py](python/dgl/distributed/graph_partition_book.py)
- [python/dgl/distributed/graph_services.py](python/dgl/distributed/graph_services.py)
- [python/dgl/distributed/kvstore.py](python/dgl/distributed/kvstore.py)
- [python/dgl/distributed/partition.py](python/dgl/distributed/partition.py)
- [python/dgl/distributed/rpc.py](python/dgl/distributed/rpc.py)
- [python/dgl/distributed/rpc_client.py](python/dgl/distributed/rpc_client.py)
- [python/dgl/distributed/rpc_server.py](python/dgl/distributed/rpc_server.py)
- [python/dgl/distributed/standalone_kvstore.py](python/dgl/distributed/standalone_kvstore.py)
- [src/rpc/rpc.cc](src/rpc/rpc.cc)
- [src/rpc/rpc.h](src/rpc/rpc.h)
- [tests/distributed/test_dist_graph_store.py](tests/distributed/test_dist_graph_store.py)
- [tests/distributed/test_distributed_sampling.py](tests/distributed/test_distributed_sampling.py)
- [tests/distributed/test_mp_dataloader.py](tests/distributed/test_mp_dataloader.py)
- [tests/distributed/test_new_kvstore.py](tests/distributed/test_new_kvstore.py)
- [tests/distributed/test_partition.py](tests/distributed/test_partition.py)
- [tests/distributed/test_rpc.py](tests/distributed/test_rpc.py)
- [tests/scripts/ci_report/report.py](tests/scripts/ci_report/report.py)
- [tests/scripts/ci_report/status.py](tests/scripts/ci_report/status.py)
- [tests/tools/test_launch.py](tests/tools/test_launch.py)
- [tools/copy_files.py](tools/copy_files.py)
- [tools/distpartitioning/README.md](tools/distpartitioning/README.md)
- [tools/launch.py](tools/launch.py)

</details>



This page provides a comprehensive guide to using DGL's distributed training capabilities. It covers how to partition large graphs across multiple machines, set up distributed training environments, and efficiently train graph neural networks (GNNs) on graphs that are too large to fit on a single machine.

For information about graph partitioning specifically, see [Graph Partitioning](#4.1). For details about distributed communication primitives like RPC and KVStore, see [RPC and KVStore](#4.3).

## Overview of Distributed Training

DGL's distributed training system enables training GNNs on massive graphs by partitioning the graph data across multiple machines. Each machine hosts a portion of the graph and coordinates with other machines during training using remote procedure calls (RPC). The system provides a unified view of the distributed graph through the `DistGraph` class, allowing users to write distributed training code similar to single-machine code.

The distributed training workflow typically involves:
1. Partitioning a large graph using `partition_graph`
2. Starting servers on multiple machines to host graph partitions
3. Initializing clients to access the distributed graph
4. Using distributed data loading and sampling for mini-batch training
5. Training the GNN model with these mini-batches

Sources: [python/dgl/distributed/dist_graph.py:648-720](). [python/dgl/distributed/dist_dataloader.py:23-50](), [python/dgl/distributed/partition.py:817-896]()

## Distributed System Architecture

DGL's distributed training is based on a server-client architecture, where:
- **Servers** host graph partitions and provide data access services
- **Clients** run the training loops and access graph data through RPC calls

```mermaid
flowchart TD
    subgraph "Machine 1"
        Server1["DistGraphServer<br>(Partition 1)"]
        Client1["Training Process<br>(DistGraph client)"]
        
        SharedMem1["Shared Memory<br>(Graph structure, Features)"]
        
        Server1 --> SharedMem1
        Client1 --> SharedMem1
    end
    
    subgraph "Machine 2"
        Server2["DistGraphServer<br>(Partition 2)"]
        Client2["Training Process<br>(DistGraph client)"]
        
        SharedMem2["Shared Memory<br>(Graph structure, Features)"]
        
        Server2 --> SharedMem2
        Client2 --> SharedMem2
    end
    
    subgraph "Machine 3"
        Server3["DistGraphServer<br>(Partition 3)"]
        Client3["Training Process<br>(DistGraph client)"]
        
        SharedMem3["Shared Memory<br>(Graph structure, Features)"]
        
        Server3 --> SharedMem3
        Client3 --> SharedMem3
    end
    
    Client1 <---> Server2
    Client1 <---> Server3
    Client2 <---> Server1
    Client2 <---> Server3
    Client3 <---> Server1
    Client3 <---> Server2
```

Each machine runs both server and client processes. The server process manages a graph partition and provides services (like neighborhood sampling) to clients. The client process runs the actual training logic. Communication between machines occurs through RPC, while communication within a machine uses shared memory for efficiency.

Sources: [python/dgl/distributed/dist_graph.py:488-645](), [python/dgl/distributed/rpc.py:1-43](), [python/dgl/distributed/dist_context.py:38-56]()

## Setting Up Distributed Training

### Prerequisites

To run distributed training, you need:
- Multiple machines connected on a network
- Python and DGL installed on all machines
- A partitioned graph dataset

### Configuration File

Create an IP configuration file with the IP addresses and ports of all machines:

```
# ip_config.txt
172.31.19.1 30050
172.31.23.2 30050
172.31.29.3 30050
```

Each line contains an IP address and a port number.

### Launching Distributed Training

DGL provides a launch script to start the distributed training:

```bash
python -m dgl.distributed.launch --workspace /path/to/workspace \
    --ip_config ip_config.txt \
    --num_servers 1 \
    --num_clients 1 \
    --part_config /path/to/part_config.json \
    --master_addr 172.31.19.1 \
    train_script.py --args ...
```

The launch script:
1. Copies necessary files to all machines
2. Starts server processes on each machine
3. Starts client processes to run the training script

Sources: [tools/launch.py:96-145](), [python/dgl/distributed/dist_context.py:38-56]()

## Graph Partitioning

Before distributed training, the graph must be partitioned into multiple parts. DGL's `partition_graph` function handles this:

```python
import dgl
from dgl.distributed import partition_graph

# Partition the graph into 4 parts
partition_graph(g, 'graph_name', 4, '/path/to/output_dir',
                num_hops=1, part_method='metis')
```

This creates a partitioned graph with metadata stored in a JSON file (`/path/to/output_dir/graph_name.json`) and partition data in separate directories (`/path/to/output_dir/part0/`, `/path/to/output_dir/part1/`, etc.).

```mermaid
flowchart TD
    subgraph "Graph Partitioning Process"
        FullGraph["Input Graph"]
        PartitionAlgo["Partition Algorithm<br>(Metis/Random)"]
        PartitionMeta["Partition Metadata<br>(graph_name.json)"]
        
        subgraph "Partitioned Data"
            Part0["Part0 Directory<br>- graph.dgl<br>- node_feats.dgl<br>- edge_feats.dgl"]
            Part1["Part1 Directory<br>- graph.dgl<br>- node_feats.dgl<br>- edge_feats.dgl"]
            Part2["Part2 Directory<br>- graph.dgl<br>- node_feats.dgl<br>- edge_feats.dgl"]
        end
        
        FullGraph --> PartitionAlgo
        PartitionAlgo --> PartitionMeta
        PartitionAlgo --> Part0
        PartitionAlgo --> Part1
        PartitionAlgo --> Part2
    end
```

The partition metadata includes:
- Graph name and partition method
- Number of partitions
- Node and edge mapping information
- File paths for each partition's data

Sources: [python/dgl/distributed/partition.py:817-896](), [python/dgl/distributed/partition.py:63-107]()

## Distributed Graph Access

### Initializing Distributed Environment

Before using distributed features, initialize the distributed environment:

```python
import dgl.distributed as distdgl

# Initialize distributed environment
distdgl.initialize('ip_config.txt')
```

### Creating a Distributed Graph

Access the distributed graph using the `DistGraph` class:

```python
from dgl.distributed import DistGraph

# Create a distributed graph
g = DistGraph('graph_name', part_config='part_config.json')
```

For multi-machine setups, `part_config` is optional as the partition information is loaded from the server.

### Working with Distributed Graph

`DistGraph` provides a similar interface to `DGLGraph` with some distributed-specific operations:

```python
# Get the number of nodes and edges
print(g.num_nodes(), g.num_edges())

# Access node features (returns DistTensor)
node_feat = g.ndata['feat']

# Use distributed sampling
from dgl.distributed import sample_neighbors
frontier = sample_neighbors(g, [0, 10, 20, 30], fanout=3)
```

Sources: [python/dgl/distributed/dist_graph.py:648-750](), [python/dgl/distributed/graph_services.py:95-183]()

## Distributed Sampling

In distributed training, sampling operations work across partitions. DGL provides:

```python
from dgl.distributed import sample_neighbors

# Sample neighbors from a distributed graph
frontier = sample_neighbors(g, nodes, fanout=3)

# Convert to blocks for message passing
blocks = dgl.to_block(frontier, nodes)
```

Behind the scenes, `sample_neighbors`:
1. Identifies which partitions contain the requested nodes
2. Sends sampling requests to relevant servers
3. Combines the results into a single graph

```mermaid
sequenceDiagram
    participant C as Client
    participant S1 as Server (Part 1)
    participant S2 as Server (Part 2)
    participant S3 as Server (Part 3)
    
    Note over C: sample_neighbors(g, [1, 42, 1024], fanout=2)
    
    C->>C: Determine partition for each node
    
    par Request to Server 1
        C->>S1: Sample for nodes in Part 1
        S1->>S1: Local sampling
        S1->>C: Return sampled edges
    and Request to Server 2
        C->>S2: Sample for nodes in Part 2
        S2->>S2: Local sampling  
        S2->>C: Return sampled edges
    end
    
    C->>C: Combine results into a single graph
    
    Note over C: Return the frontier graph
```

Sources: [python/dgl/distributed/graph_services.py:86-183](), [python/dgl/distributed/graph_services.py:184-329]()

## Distributed Data Loading

DGL provides distributed data loaders for efficient mini-batch training:

```python
from dgl.distributed import DistDataLoader, DistNodeDataLoader

# Create a sampler function
def sample_blocks(seeds):
    blocks = []
    frontier = sample_neighbors(g, seeds, fanout=10)
    block = dgl.to_block(frontier, seeds)
    blocks.append(block)
    return blocks

# Create a distributed data loader
dataloader = DistDataLoader(
    dataset=train_nids,
    batch_size=1024,
    collate_fn=sample_blocks,
    shuffle=True
)

# Iterate through mini-batches
for blocks in dataloader:
    # Training logic...
    pass
```

Newer versions of DGL also provide `DistNodeDataLoader` and `DistEdgeDataLoader` for node and edge classification tasks:

```python
from dgl.distributed import DistNodeDataLoader

dataloader = DistNodeDataLoader(
    g,                          # The distributed graph
    train_nids,                 # Training node IDs
    sampler,                    # A sampler object
    batch_size=1024,
    shuffle=True,
    drop_last=False,
    num_workers=4               # Number of worker processes
)
```

Sources: [python/dgl/distributed/dist_dataloader.py:23-185](), [python/dgl/distributed/dist_dataloader.py:188-337](), [python/dgl/distributed/dist_dataloader.py:340-506]()

## Distributed Training Loop

A typical distributed training loop looks like:

```python
import torch
import dgl.distributed as distdgl
from dgl.distributed import DistGraph, DistNodeDataLoader

# Initialize distributed environment
distdgl.initialize('ip_config.txt')

# Load distributed graph
g = DistGraph('graph_name')

# Create model
model = GraphConvModel(in_feats, hidden_feats, out_feats)
opt = torch.optim.Adam(model.parameters())

# Create dataloader
sampler = dgl.dataloading.NeighborSampler([10, 10])
dataloader = DistNodeDataLoader(
    g, train_nids, sampler, batch_size=1024, shuffle=True
)

# Training loop
for epoch in range(num_epochs):
    for input_nodes, output_nodes, blocks in dataloader:
        # Get features
        x = g.ndata['features'][input_nodes]
        y = g.ndata['labels'][output_nodes]
        
        # Forward and backward
        y_hat = model(blocks, x)
        loss = F.cross_entropy(y_hat, y)
        opt.zero_grad()
        loss.backward()
        opt.step()
```

This training loop runs on each client machine, with the data loading and sampling operations distributed across servers.

Sources: [python/dgl/distributed/dist_dataloader.py:188-337](), [examples/graphbolt/pyg/labor/node_classification.py:152-207]()

## GraphBolt Integration

DGL's newer GraphBolt subsystem is also integrated with distributed training for higher performance. Use it by setting `use_graphbolt=True` in relevant functions:

```python
# Partition graph with GraphBolt support
partition_graph(g, 'graph_name', 4, '/path/to/output',
                use_graphbolt=True)

# Initialize with GraphBolt
distdgl.initialize('ip_config.txt', use_graphbolt=True)

# Sample with GraphBolt
frontier = sample_neighbors(g, nodes, fanout=3, 
                           use_graphbolt=True)
```

GraphBolt offers optimizations like:
- GPU-accelerated sampling
- Asynchronous data copying
- Efficient feature fetching

Sources: [python/dgl/distributed/graph_services.py:86-152](), [tests/distributed/test_distributed_sampling.py:419-494]()

## Multi-GPU Training

DGL supports multi-GPU distributed training by combining DGL's distributed framework with PyTorch's DistributedDataParallel (DDP):

```python
import torch.distributed as dist
from torch.nn.parallel import DistributedDataParallel

# Initialize DGL distributed environment
distdgl.initialize('ip_config.txt')

# Initialize PyTorch distributed environment
dist.init_process_group(backend='nccl')
local_rank = dist.get_rank() % torch.cuda.device_count()
torch.cuda.set_device(local_rank)

# Create model and wrap with DDP
model = GraphConvModel(in_feats, hidden_feats, out_feats).cuda()
model = DistributedDataParallel(model, device_ids=[local_rank])

# Training loop
# ...
```

```mermaid
flowchart TD
    subgraph "Multi-GPU Distributed Training"
        subgraph "Machine 1"
            Server1["DistGraphServer<br>(Partition 1)"]
            GPU1_1["GPU 0 Process<br>DDP Model Replica"]
            GPU1_2["GPU 1 Process<br>DDP Model Replica"]
            
            GPU1_1 <--> GPU1_2
            GPU1_1 --> Server1
            GPU1_2 --> Server1
        end
        
        subgraph "Machine 2"
            Server2["DistGraphServer<br>(Partition 2)"]
            GPU2_1["GPU 0 Process<br>DDP Model Replica"]
            GPU2_2["GPU 1 Process<br>DDP Model Replica"]
            
            GPU2_1 <--> GPU2_2
            GPU2_1 --> Server2
            GPU2_2 --> Server2
        end
        
        GPU1_1 <--> GPU2_1
        GPU1_1 <--> GPU2_2
        GPU1_2 <--> GPU2_1
        GPU1_2 <--> GPU2_2
        
        Server1 <--> Server2
    end
```

This setup combines:
- **DGL distributed** - for graph partitioning and distributed data access
- **PyTorch DDP** - for model parallelism and gradient synchronization

Sources: [examples/multigpu/graphbolt/node_classification.py:95-119](), [examples/multigpu/graphbolt/node_classification.py:152-179]()

## Performance Optimization

### Shared Memory

By default, DGL uses shared memory to optimize communication between server and client processes on the same machine:

```python
# Start server with shared memory (default)
server = DistGraphServer(server_id, ip_config, num_servers, 
                         num_clients, part_config)

# Disable shared memory if needed
server = DistGraphServer(server_id, ip_config, num_servers,
                         num_clients, part_config,
                         disable_shared_mem=True)
```

### Caching

For enhanced performance, DGL can cache frequently accessed node features:

```python
# Create a cache for node features
g.create_node_feat_cache('feat')

# Access will use the cache
x = g.ndata['feat'][nodes]
```

### Pre-fetching and Asynchronous Data Loading

Use DGL's distributed data loader with multiple workers to prefetch data:

```python
dataloader = DistDataLoader(
    dataset=train_nids,
    batch_size=1024,
    collate_fn=sample_blocks,
    shuffle=True,
    num_workers=4  # Control prefetching
)
```

Sources: [python/dgl/distributed/dist_graph.py:248-276](), [python/dgl/distributed/dist_dataloader.py:23-60]()

## Best Practices

### 1. Efficient Graph Partitioning

Choose your partition method based on your graph:
- **metis**: Better quality partitions, works well for most graphs but slower
- **random**: Faster partitioning but may cause more cross-partition communication

### 2. Partition with Appropriate Halo Nodes

Set `num_hops` in `partition_graph` to match your model's receptive field:

```python
# For a 2-layer GNN, use num_hops=2
partition_graph(g, 'graph_name', num_parts, output_path, num_hops=2)
```

### 3. Balancing Computation

For heterogeneous graphs, balance node types across partitions:

```python
partition_graph(g, 'graph_name', num_parts, output_path,
                balance_ntypes=node_type_array)
```

### 4. Tuning the Distributed Environment

Set appropriate buffer sizes and worker counts:

```python
# Initialize with larger message buffer
distdgl.initialize('ip_config.txt', max_queue_size=20480)

# Use appropriate number of workers
dataloader = DistDataLoader(dataset, batch_size, collate_fn,
                            num_workers=4)
```

Sources: [python/dgl/distributed/partition.py:817-896](), [python/dgl/distributed/dist_context.py:38-56]()

## Troubleshooting

### Common Issues

1. **Connection failures**: Check IP configuration, firewall settings, and network connectivity

2. **RPC timeouts**: Adjust `max_queue_size` or reduce batch size:
   ```python
   distdgl.initialize('ip_config.txt', max_queue_size=20480)
   ```

3. **Out of memory**: Reduce batch size, fanout, or number of worker processes

4. **Uneven workload**: Improve partitioning by using metis with appropriate balancing options

### Debugging Distributed Training

Enable debug mode to get detailed logs:

```python
# Enable DGL distributed debug logs
os.environ['DGL_DIST_DEBUG'] = '1'
```

Check server logs in your workspace directory for error messages.

Sources: [tests/distributed/test_distributed_sampling.py:522](), [python/dgl/distributed/dist_graph.py:384-390]()

## Complete Example

Here's a complete example demonstrating distributed node classification training:

```python
import os
import torch
import torch.nn as nn
import torch.nn.functional as F
import dgl
import dgl.nn as dglnn
import dgl.distributed as distdgl

# Initialize distributed environment
distdgl.initialize('ip_config.txt')

# Load distributed graph
g = distdgl.DistGraph('graph_name')

# Define a GNN model
class SAGE(nn.Module):
    def __init__(self, in_size, hidden_size, out_size):
        super().__init__()
        self.layers = nn.ModuleList([
            dglnn.SAGEConv(in_size, hidden_size, 'mean'),
            dglnn.SAGEConv(hidden_size, out_size, 'mean')
        ])
        
    def forward(self, blocks, x):
        for i, layer in enumerate(self.layers):
            x = layer(blocks[i], x)
            if i < len(self.layers) - 1:
                x = F.relu(x)
        return x

# Create model
in_size = g.ndata['feat'].shape[1]
model = SAGE(in_size, 256, num_classes)
opt = torch.optim.Adam(model.parameters(), lr=0.001)

# Create sampler and dataloader
sampler = dgl.dataloading.NeighborSampler([10, 15])
dataloader = distdgl.DistNodeDataLoader(
    g, train_nids, sampler, batch_size=1024, shuffle=True, 
    num_workers=4
)

# Training loop
for epoch in range(10):
    model.train()
    for input_nodes, output_nodes, blocks in dataloader:
        x = g.ndata['feat'][input_nodes]
        y = g.ndata['label'][output_nodes]
        
        y_hat = model(blocks, x)
        loss = F.cross_entropy(y_hat, y)
        
        opt.zero_grad()
        loss.backward()
        opt.step()
        
    # Evaluation code would go here...
    print(f"Epoch {epoch} completed")
```

Sources: [examples/graphbolt/node_classification.py:104-144](), [examples/graphbolt/pyg/node_classification_advanced.py:145-159]()

## Summary

DGL's distributed training system enables training GNNs on massive graphs by:
1. Partitioning the graph across multiple machines
2. Providing a unified interface through `DistGraph`
3. Supporting distributed sampling and data loading
4. Leveraging shared memory and RPC for efficient communication

By following the practices in this guide, you can efficiently train GNN models on graphs that would be impossible to process on a single machine.

---

# Page: RPC and KVStore

# RPC and KVStore

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/dgl/distributed/__init__.py](python/dgl/distributed/__init__.py)
- [python/dgl/distributed/dist_context.py](python/dgl/distributed/dist_context.py)
- [python/dgl/distributed/dist_dataloader.py](python/dgl/distributed/dist_dataloader.py)
- [python/dgl/distributed/dist_graph.py](python/dgl/distributed/dist_graph.py)
- [python/dgl/distributed/dist_tensor.py](python/dgl/distributed/dist_tensor.py)
- [python/dgl/distributed/graph_partition_book.py](python/dgl/distributed/graph_partition_book.py)
- [python/dgl/distributed/graph_services.py](python/dgl/distributed/graph_services.py)
- [python/dgl/distributed/kvstore.py](python/dgl/distributed/kvstore.py)
- [python/dgl/distributed/partition.py](python/dgl/distributed/partition.py)
- [python/dgl/distributed/rpc.py](python/dgl/distributed/rpc.py)
- [python/dgl/distributed/rpc_client.py](python/dgl/distributed/rpc_client.py)
- [python/dgl/distributed/rpc_server.py](python/dgl/distributed/rpc_server.py)
- [python/dgl/distributed/standalone_kvstore.py](python/dgl/distributed/standalone_kvstore.py)
- [src/rpc/rpc.cc](src/rpc/rpc.cc)
- [src/rpc/rpc.h](src/rpc/rpc.h)
- [tests/distributed/test_dist_graph_store.py](tests/distributed/test_dist_graph_store.py)
- [tests/distributed/test_distributed_sampling.py](tests/distributed/test_distributed_sampling.py)
- [tests/distributed/test_mp_dataloader.py](tests/distributed/test_mp_dataloader.py)
- [tests/distributed/test_new_kvstore.py](tests/distributed/test_new_kvstore.py)
- [tests/distributed/test_partition.py](tests/distributed/test_partition.py)
- [tests/distributed/test_rpc.py](tests/distributed/test_rpc.py)

</details>



This document provides a detailed overview of DGL's Remote Procedure Call (RPC) and Key-Value Store (KVStore) systems, which form the foundation of DGL's distributed computing capabilities. These components enable efficient communication and data management across multiple machines, supporting distributed graph neural network training and inference.

For information about distributed graph partitioning, see [Graph Partitioning](#4.1).
For information about distributed training, see [Distributed Training](#4.2).

## 1. Overview

### 1.1 Purpose and Role

RPC and KVStore work together to provide the communication and distributed data storage infrastructure needed for DGL's distributed computing:

- **RPC (Remote Procedure Call)** provides the communication mechanism between machines in a distributed setup
- **KVStore (Key-Value Store)** offers distributed data storage and retrieval, built on top of the RPC system

These components enable DGL to:
- Partition and distribute large graphs across multiple machines
- Store and access node/edge features in a distributed manner
- Support distributed sampling and training operations
- Synchronize state across machines during training

Sources: [python/dgl/distributed/rpc.py:16-47](python/dgl/distributed/rpc.py:16-47), [python/dgl/distributed/kvstore.py:1-4](python/dgl/distributed/kvstore.py:1-4)

## 2. System Architecture

The diagram below illustrates the high-level architecture of DGL's distributed system with a focus on RPC and KVStore:

```mermaid
flowchart TD
    subgraph "Client Machine"
        Client["DistGraph Client"]
        RPCClient["RPC Client"]
        KVClient["KVStore Client"]
        
        Client --> KVClient
        KVClient --> RPCClient
    end
    
    subgraph "Server Machine 1"
        Server1["DistGraphServer"]
        RPCSrv1["RPC Server"]
        KVSrv1["KVStore Server"]
        GPB1["GraphPartitionBook"]
        Data1["Partition Data"]
        
        Server1 --> KVSrv1
        KVSrv1 --> RPCSrv1
        KVSrv1 --> GPB1
        GPB1 --> Data1
    end
    
    subgraph "Server Machine 2"
        Server2["DistGraphServer"]
        RPCSrv2["RPC Server"]
        KVSrv2["KVStore Server"]
        GPB2["GraphPartitionBook"]
        Data2["Partition Data"]
        
        Server2 --> KVSrv2
        KVSrv2 --> RPCSrv2
        KVSrv2 --> GPB2
        GPB2 --> Data2
    end
    
    RPCClient <-->|"Request/Response"| RPCSrv1
    RPCClient <-->|"Request/Response"| RPCSrv2
```

Sources: [python/dgl/distributed/dist_graph.py:488-646](python/dgl/distributed/dist_graph.py:488-646), [python/dgl/distributed/kvstore.py:62-124](python/dgl/distributed/kvstore.py:62-124)

## 3. RPC System

### 3.1 Core Components

The RPC system is the foundation of DGL's distributed communication. It provides:

```mermaid
classDiagram
    class Request {
        +process_request(server_state) Response
        +__getstate__()
        +__setstate__(state)
    }
    
    class Response {
        +__getstate__()
        +__setstate__(state)
    }
    
    class RPCContext {
        +sender
        +receiver
        +Reset()
        +getInstance()
    }
    
    class ServerState {
        +kv_store
        +graph
        +partition_book
        +use_graphbolt
    }
    
    Request --> Response: generates
    Request --> ServerState: uses
```

The system consists of:

- **Request/Response Classes**: Base classes that define the protocol for RPC communication
- **Message Passing**: Functions for sending requests to and receiving responses from servers
- **Service Registration**: Mechanism to register services that can handle specific request types

Sources: [python/dgl/distributed/rpc.py:42-128](python/dgl/distributed/rpc.py:42-128), [src/rpc/rpc.cc:34-56](src/rpc/rpc.cc:34-56)

### 3.2 Communication Flow

The diagram below illustrates the typical communication flow in the RPC system:

```mermaid
sequenceDiagram
    participant Client
    participant RPCClient as "RPC Client"
    participant RPCServer as "RPC Server"
    participant Server
    
    Client->>RPCClient: Create Request
    RPCClient->>RPCServer: send_request(request)
    RPCServer->>Server: process_request(server_state)
    Server->>RPCServer: Create Response
    RPCServer->>RPCClient: send_response(response)
    RPCClient->>Client: Return Response
```

Sources: [python/dgl/distributed/rpc.py:587-649](python/dgl/distributed/rpc.py:587-649), [src/rpc/rpc.cc:34-56](src/rpc/rpc.cc:34-56)

### 3.3 Custom Services

The RPC system allows for registering custom services that can handle specific request types:

```python
# Register a new service
register_service(SERVICE_ID, RequestClass, ResponseClass)

# Implement request and response classes
class MyRequest(Request):
    def process_request(self, server_state):
        # Process the request and return a response
        return MyResponse(...)
```

Sources: [python/dgl/distributed/rpc.py:349-381](python/dgl/distributed/rpc.py:349-381), [tests/distributed/test_rpc.py:72-79](tests/distributed/test_rpc.py:72-79)

## 4. KVStore System

### 4.1 Architecture

The KVStore system provides distributed key-value storage built on top of the RPC system:

```mermaid
flowchart TD
    subgraph "KVClient"
        Init["init_data()"]
        Push["push()"]
        Pull["pull()"]
        PartPolicy["PartitionPolicy"]
        
        Init --> Push
        Init --> Pull
        Push --> PartPolicy
        Pull --> PartPolicy
    end
    
    subgraph "KVServer"
        DataStore["data_store {}"]
        PushHandlers["push_handlers {}"]
        PullHandlers["pull_handlers {}"]
        InitData["init_data()"]
        
        InitData --> DataStore
        DataStore --> PushHandlers
        DataStore --> PullHandlers
    end
    
    KVClient -->|"InitDataRequest"| KVServer
    KVClient -->|"PushRequest"| KVServer
    KVClient -->|"PullRequest"| KVServer
    KVServer -->|"PullResponse"| KVClient
```

The KVStore consists of:
- **KVClient**: Client for accessing the distributed key-value store
- **KVServer**: Server that manages the distributed key-value store
- **Partition Policies**: Defines how data is partitioned across servers

Sources: [python/dgl/distributed/kvstore.py:81-222](python/dgl/distributed/kvstore.py:81-222), [python/dgl/distributed/dist_graph.py:525-567](python/dgl/distributed/dist_graph.py:525-567)

### 4.2 Data Operations

The KVStore provides three primary operations:

1. **Initialize Data**: Create a new distributed tensor with specified shape, dtype, and partition policy
   ```python
   client.init_data(name, shape, dtype, policy, init_func)
   ```

2. **Push Updates**: Send updates to the distributed tensor
   ```python
   client.push(name, id_tensor, data_tensor)
   ```

3. **Pull Data**: Retrieve data from the distributed tensor
   ```python
   data = client.pull(name, id_tensor)
   ```

Sources: [python/dgl/distributed/kvstore.py:723-765](python/dgl/distributed/kvstore.py:723-765), [python/dgl/distributed/dist_tensor.py:57-94](python/dgl/distributed/dist_tensor.py:57-94)

### 4.3 Partition Policies

Partition policies determine how data is distributed across servers:

```mermaid
classDiagram
    class PartitionPolicy {
        +policy_str
        +partition_book
        +get_part_size()
        +to_local(ids)
        +to_partid(ids)
    }
    
    class NodePartitionPolicy {
        +ntype
    }
    
    class EdgePartitionPolicy {
        +etype
    }
    
    PartitionPolicy <|-- NodePartitionPolicy
    PartitionPolicy <|-- EdgePartitionPolicy
```

- **NodePartitionPolicy**: Used to partition node data based on node type
- **EdgePartitionPolicy**: Used to partition edge data based on edge type

Sources: [python/dgl/distributed/graph_partition_book.py:662-797](python/dgl/distributed/graph_partition_book.py:662-797)

## 5. Integration with DistGraph

The RPC and KVStore systems are tightly integrated with DistGraph for distributed graph operations:

```mermaid
flowchart TD
    subgraph "DistGraph Client"
        DG["DistGraph"]
        DT["DistTensor"]
        KVC["KVClient"]
        RPCc["RPC Client"]
        GPB["GraphPartitionBook"]
        
        DG --> DT
        DG --> KVC
        DG --> GPB
        DT --> KVC
        KVC --> RPCc
    end
    
    subgraph "DistGraphServer"
        DGS["DistGraphServer"]
        KVS["KVServer"]
        RPCs["RPC Server"]
        SS["ServerState"]
        PData["Partition Data"]
        
        DGS --> KVS
        DGS --> SS
        KVS --> RPCs
        SS --> PData
    end
    
    RPCc <-->|"Request/Response"| RPCs
```

### 5.1 Distributed Tensors

DistTensor is built on top of KVStore and provides a tensor-like interface for distributed data storage:

```python
# Create a distributed tensor
tensor = DistTensor((num_nodes, feature_dim), dtype, name, part_policy)

# Access data (internally uses KVStore.pull)
features = tensor[node_ids]

# Update data (internally uses KVStore.push)
tensor[node_ids] = new_features
```

Sources: [python/dgl/distributed/dist_tensor.py:21-137](python/dgl/distributed/dist_tensor.py:21-137)

### 5.2 Distributed Sampling

DGL's distributed sampling relies on RPC for coordinating the sampling process across machines:

```mermaid
sequenceDiagram
    participant Client
    participant DistGraph
    participant SamplingService
    participant Server1
    participant Server2
    
    Client->>DistGraph: sample_neighbors(nodes, fanout)
    DistGraph->>SamplingService: Send sampling requests to each server
    par Server 1
        SamplingService->>Server1: Sample neighbors in partition 1
        Server1->>SamplingService: Return sampled subgraph
    and Server 2
        SamplingService->>Server2: Sample neighbors in partition 2
        Server2->>SamplingService: Return sampled subgraph
    end
    SamplingService->>DistGraph: Combine sampled subgraphs
    DistGraph->>Client: Return combined sampled graph
```

Sources: [python/dgl/distributed/graph_services.py:132-254](python/dgl/distributed/graph_services.py:132-254), [tests/distributed/test_distributed_sampling.py:397-493](tests/distributed/test_distributed_sampling.py:397-493)

## 6. Advanced Features and Usage

### 6.1 Data Synchronization and Consistency

KVStore provides mechanisms for ensuring data consistency across machines:

- **Barrier**: Synchronize all clients at a specific point
  ```python
  client.barrier()
  ```

- **Custom Push Handlers**: Register custom handlers for push operations that can implement application-specific consistency models
  ```python
  client.register_push_handler(name, handler_func)
  ```

Sources: [python/dgl/distributed/kvstore.py:224-246](python/dgl/distributed/kvstore.py:224-246), [tests/distributed/test_new_kvstore.py:177-182](tests/distributed/test_new_kvstore.py:177-182)

### 6.2 Performance Optimization

The RPC and KVStore systems include several optimizations for distributed performance:

1. **Shared Memory**: Uses shared memory when client and server are on the same machine
2. **Batch Operations**: Groups multiple operations into a single request to reduce communication overhead
3. **Asynchronous Communication**: Provides non-blocking operations for better performance
4. **Customizable Queue Size**: Allows tuning the queue size for message buffering

Sources: [python/dgl/distributed/dist_graph.py:249-276](python/dgl/distributed/dist_graph.py:249-276)

## 7. Example Usage

Below is a simplified example of using RPC and KVStore through DistGraph for distributed training:

```python
# Initialize distributed components
dgl.distributed.initialize('ip_config.txt')

# Create a distributed graph
g = dgl.distributed.DistGraph('graph_name')

# Access distributed node features
features = g.ndata['features']

# Define a sampler using RPC
def sample(seeds):
    seeds = torch.LongTensor(seeds)
    frontier = dgl.distributed.sample_neighbors(g, seeds, 10)
    return dgl.to_block(frontier, seeds)

# Create a dataloader
dataloader = dgl.distributed.DistDataLoader(
    dataset=train_nids, 
    batch_size=1000,
    collate_fn=sample, 
    shuffle=True
)

# Train the model
for block in dataloader:
    # Get features using KVStore under the hood
    input_features = features[block.srcdata[dgl.NID]]
    labels = features[block.dstdata[dgl.NID]]
    
    # Forward, backward, update...
```

Sources: [tests/distributed/test_mp_dataloader.py:130-144](tests/distributed/test_mp_dataloader.py:130-144), [tests/distributed/test_dist_graph_store.py:97-127](tests/distributed/test_dist_graph_store.py:97-127)

## 8. System Configuration

### 8.1 IP Configuration

RPC and KVStore require an IP configuration file that specifies the machines in the cluster:

```
172.31.19.1 30050
172.31.23.2 30050
172.31.29.3 30050
```

This file contains the IP addresses and ports of all machines in the cluster.

Sources: [python/dgl/distributed/rpc.py:56-103](python/dgl/distributed/rpc.py:56-103)

### 8.2 Server and Client Setup

Setting up the distributed system involves starting servers and initializing clients:

```python
# Server side
server = DistGraphServer(
    server_id,
    ip_config,
    num_servers,
    num_clients,
    part_config,
    graph_format=["csc", "coo"]
)
server.start()

# Client side
dgl.distributed.initialize(ip_config)
g = DistGraph(graph_name)
```

Sources: [python/dgl/distributed/dist_graph.py:522-645](python/dgl/distributed/dist_graph.py:522-645), [python/dgl/distributed/rpc_server.py:11-42](python/dgl/distributed/rpc_server.py:11-42)

## 9. Conclusion

DGL's RPC and KVStore systems provide the communication and data management infrastructure needed for distributed graph neural network training. They offer:

- Efficient communication between machines via RPC
- Distributed data storage and retrieval via KVStore
- Integration with distributed graph operations and sampling
- Performance optimizations for large-scale training

These components enable DGL to scale to very large graphs that don't fit on a single machine, making it possible to train graph neural networks on industrial-scale datasets.

---

# Page: Neural Network Modules

# Neural Network Modules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_templates/classtemplate.rst](docs/source/_templates/classtemplate.rst)
- [docs/source/api/python/nn-pytorch.rst](docs/source/api/python/nn-pytorch.rst)
- [python/dgl/nn/pytorch/__init__.py](python/dgl/nn/pytorch/__init__.py)
- [python/dgl/nn/pytorch/conv/__init__.py](python/dgl/nn/pytorch/conv/__init__.py)
- [python/dgl/nn/pytorch/conv/gineconv.py](python/dgl/nn/pytorch/conv/gineconv.py)
- [python/dgl/nn/pytorch/explain/__init__.py](python/dgl/nn/pytorch/explain/__init__.py)
- [python/dgl/nn/pytorch/explain/pgexplainer.py](python/dgl/nn/pytorch/explain/pgexplainer.py)
- [python/dgl/nn/pytorch/explain/subgraphx.py](python/dgl/nn/pytorch/explain/subgraphx.py)
- [python/dgl/nn/pytorch/gt/__init__.py](python/dgl/nn/pytorch/gt/__init__.py)
- [python/dgl/nn/pytorch/gt/biased_mha.py](python/dgl/nn/pytorch/gt/biased_mha.py)
- [python/dgl/nn/pytorch/gt/degree_encoder.py](python/dgl/nn/pytorch/gt/degree_encoder.py)
- [python/dgl/nn/pytorch/gt/egt.py](python/dgl/nn/pytorch/gt/egt.py)
- [python/dgl/nn/pytorch/gt/graphormer.py](python/dgl/nn/pytorch/gt/graphormer.py)
- [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](python/dgl/nn/pytorch/gt/lap_pos_encoder.py)
- [python/dgl/nn/pytorch/gt/path_encoder.py](python/dgl/nn/pytorch/gt/path_encoder.py)
- [python/dgl/nn/pytorch/gt/spatial_encoder.py](python/dgl/nn/pytorch/gt/spatial_encoder.py)
- [python/dgl/nn/pytorch/utils.py](python/dgl/nn/pytorch/utils.py)
- [tests/python/pytorch/nn/test_nn.py](tests/python/pytorch/nn/test_nn.py)
- [tests/utils/graph_cases.py](tests/utils/graph_cases.py)

</details>



This document provides a comprehensive overview of the neural network modules in the Deep Graph Library (DGL). These modules form the core building blocks for implementing Graph Neural Networks (GNNs) and other graph-based deep learning models. They are designed to be compatible with the PyTorch deep learning framework, with some modules also available for MXNet and TensorFlow.

For information about the overall DGL architecture, see [Architecture Overview](#1.2). For details on GraphBolt's data loading and sampling capabilities, see [GraphBolt](#3).

## Module Architecture

The neural network modules in DGL follow a modular and extensible design pattern. They implement various graph neural network operations that can be composed to build complex graph-based models.

```mermaid
graph TD
    subgraph "DGL Neural Network Modules"
        Conv["Graph Convolution Layers<br>- GraphConv<br>- GATConv<br>- SAGEConv<br>- RelGraphConv<br>..."]
        Pool["Global Pooling Layers<br>- SumPooling<br>- AvgPooling<br>- GlobalAttentionPooling<br>..."]
        Hetero["Heterogeneous Modules<br>- HeteroGraphConv<br>- HeteroLinear<br>- HeteroEmbedding<br>..."]
        GT["Graph Transformers<br>- GraphormerLayer<br>- EGTLayer<br>- SpatialEncoder<br>..."]
        Utility["Utility Modules<br>- Sequential<br>- WeightBasis<br>- JumpingKnowledge<br>..."]
        Explain["Explainers<br>- GNNExplainer<br>- SubgraphX<br>- PGExplainer<br>..."]
        Link["Link Prediction<br>- EdgePredictor<br>- TransE<br>- TransR<br>..."]
        NetEmb["Network Embedding<br>- DeepWalk<br>- MetaPath2Vec<br>..."]
    end

    subgraph "DGL Core Components"
        DGLGraph["DGLGraph<br>(Graph Data Structure)"]
        GraphOps["Graph Operations"]
    end

    subgraph "Backend Framework"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end

    Conv --> DGLGraph
    Pool --> DGLGraph
    Hetero --> DGLGraph
    Conv --> GraphOps
    Pool --> GraphOps
    Hetero --> GraphOps
    
    DGLGraph --> PyTorch
    GraphOps --> PyTorch
    DGLGraph --> MXNet
    GraphOps --> MXNet
    DGLGraph --> TensorFlow
    GraphOps --> TensorFlow
```

Sources: [docs/source/api/python/nn-pytorch.rst:1-163](). [python/dgl/nn/pytorch/__init__.py:1-14]().

## Graph Convolution Layers

Graph convolution layers form the core of graph neural networks. They define how information is exchanged between nodes in a graph through message passing. DGL implements a wide variety of GNN layers that operate through different message passing schemes.

```mermaid
classDiagram
    class MessagePassing {
        message()
        aggregate()
        update()
    }
    
    class BaseConv {
        forward(graph, feat)
    }
    
    MessagePassing <|-- BaseConv
    
    BaseConv <|-- GraphConv
    BaseConv <|-- GATConv
    BaseConv <|-- GATv2Conv
    BaseConv <|-- SAGEConv
    BaseConv <|-- RelGraphConv
    BaseConv <|-- GINConv
    BaseConv <|-- GINEConv
    BaseConv <|-- ChebConv
    BaseConv <|-- SGConv
    BaseConv <|-- APPNPConv
    
    class GraphConv {
        weight
        bias
        norm
        forward(graph, feat)
    }
    
    class GATConv {
        heads
        feat_drop
        attn_drop
        forward(graph, feat)
    }
    
    class SAGEConv {
        aggregator_type
        feat_drop
        forward(graph, feat)
    }
    
    class RelGraphConv {
        num_rels
        regularizer
        forward(graph, feat, etype)
    }
    
    class GINConv {
        apply_func
        aggregator_type
        init_eps
        forward(graph, feat)
    }
    
    class GINEConv {
        apply_func
        init_eps
        forward(graph, node_feat, edge_feat)
    }
```

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](). [tests/python/pytorch/nn/test_nn.py:51-220]().

### Principal Convolution Layers

Here's a summary of the key graph convolution layers:

| Layer | Description | Key Features |
|-------|-------------|--------------|
| `GraphConv` | Basic graph convolution layer | Supports different normalization methods |
| `GATConv` | Graph Attention Network | Multi-head attention mechanism |
| `SAGEConv` | GraphSAGE convolution | Multiple aggregation types (mean, pool, LSTM) |
| `RelGraphConv` | Relational graph convolution | Handles multiple relation types |
| `GINConv` | Graph Isomorphism Network | Supports different aggregation functions |
| `GINEConv` | GIN with edge features | Incorporates edge features in message passing |
| `ChebConv` | Chebyshev spectral convolution | Spectral-based graph convolutions |
| `EdgeConv` | Dynamic Edge Convolution | For point clouds and geometric learning |
| `TAGConv` | Topology Adaptive Graph conv | Utilizes powers of graph adjacency matrix |

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](). [python/dgl/nn/pytorch/conv/gineconv.py:1-97]().

## Global Pooling Layers

Global pooling layers aggregate node-level features to graph-level representations, which is essential for graph classification tasks.

```mermaid
flowchart TD
    subgraph "Graph"
        N1["Node 1<br>Feature"]
        N2["Node 2<br>Feature"]
        N3["Node 3<br>Feature"]
        N4["Node 4<br>Feature"]
    end
    
    subgraph "Pooling Operations"
        Sum["SumPooling<br>h_G = sum(h_i)"]
        Mean["AvgPooling<br>h_G = mean(h_i)"]
        Max["MaxPooling<br>h_G = max(h_i)"]
        Attention["GlobalAttentionPooling<br>h_G = sum(a_i * h_i)"]
        Sort["SortPooling<br>h_G = sort_and_concatenate(h_i)"]
    end
    
    subgraph "Graph-Level Output"
        GraphRepr["Graph Representation"]
    end
    
    N1 --> Sum
    N2 --> Sum
    N3 --> Sum
    N4 --> Sum
    
    N1 --> Mean
    N2 --> Mean
    N3 --> Mean
    N4 --> Mean
    
    N1 --> Max
    N2 --> Max
    N3 --> Max
    N4 --> Max
    
    N1 --> Attention
    N2 --> Attention
    N3 --> Attention
    N4 --> Attention
    
    N1 --> Sort
    N2 --> Sort
    N3 --> Sort
    N4 --> Sort
    
    Sum --> GraphRepr
    Mean --> GraphRepr
    Max --> GraphRepr
    Attention --> GraphRepr
    Sort --> GraphRepr
```

Sources: [docs/source/api/python/nn-pytorch.rst:70-86](). [tests/python/pytorch/nn/test_nn.py:321-390]().

The main pooling layers in DGL include:

| Layer | Description | Use Case |
|-------|-------------|----------|
| `SumPooling` | Sums node features | Simple aggregation |
| `AvgPooling` | Averages node features | When all nodes contribute equally |
| `MaxPooling` | Takes maximum across node features | When capturing the most salient features |
| `GlobalAttentionPooling` | Weighted sum using attention | When some nodes are more important than others |
| `SortPooling` | Sorts nodes and concatenates features | When node ordering matters |
| `Set2Set` | Set-to-set pooling with LSTM | For permutation invariant reading |
| `SetTransformer` | Set transformer for permutation invariance | Advanced permutation invariant aggregation |

Sources: [docs/source/api/python/nn-pytorch.rst:70-86](). [tests/python/pytorch/nn/test_nn.py:276-426]().

## Heterogeneous Learning Modules

DGL provides specialized modules for heterogeneous graphs that contain multiple types of nodes and edges.

```mermaid
flowchart TD
    subgraph "Heterogeneous Graph"
        User["User Nodes"]
        Item["Item Nodes"]
        Category["Category Nodes"]
        User -- "clicks" --> Item
        User -- "follows" --> User
        Item -- "belongs_to" --> Category
    end

    subgraph "Heterogeneous NN Modules"
        HeteroGraphConv["HeteroGraphConv<br>- Relation-specific convolutions"]
        HeteroLinear["HeteroLinear<br>- Type-specific linear transformation"]
        HeteroEmbedding["HeteroEmbedding<br>- Type-specific embeddings"]
        TypedLinear["TypedLinear<br>- Relation-type-specific transformation"]
    end

    subgraph "Output"
        NodeRepr["Node Representations"]
    end

    User --> HeteroGraphConv
    Item --> HeteroGraphConv
    Category --> HeteroGraphConv
    
    HeteroGraphConv --> HeteroLinear
    HeteroLinear --> NodeRepr
    
    User --> HeteroEmbedding
    Item --> HeteroEmbedding
    Category --> HeteroEmbedding
    
    HeteroEmbedding --> TypedLinear
    TypedLinear --> NodeRepr
```

Sources: [docs/source/api/python/nn-pytorch.rst:100-111]().

The key heterogeneous modules include:

| Module | Description | Usage |
|--------|-------------|-------|
| `HeteroGraphConv` | Applies different convolutions for different relation types | Multi-relation message passing |
| `HeteroLinear` | Type-specific linear transformations | When different node types need different projections |
| `HeteroEmbedding` | Type-specific embedding layers | For embedding different node types |
| `TypedLinear` | Relation-type-specific linear transformations | For handling different relation types |

Sources: [docs/source/api/python/nn-pytorch.rst:100-111]().

## Graph Transformer Modules

DGL implements graph transformer modules that combine the power of transformers with graph structures.

```mermaid
flowchart TD
    subgraph "Input Graph"
        Nodes["Node Features"]
        Edges["Edge Features"]
        Structure["Graph Structure"]
    end
    
    subgraph "Transformer Encodings"
        DegreeEnc["DegreeEncoder<br>- Encodes node degree"]
        LapPosEnc["LapPosEncoder<br>- Laplacian positional encoding"]
        PathEnc["PathEncoder<br>- Path-based encoding"]
        SpatialEnc["SpatialEncoder<br>- Distance-based encoding"]
    end
    
    subgraph "Graph Transformer Layers"
        BiasedMHA["BiasedMHA<br>- Biased multi-head attention"]
        Graphormer["GraphormerLayer<br>- Graph transformer layer"]
        EGT["EGTLayer<br>- Edge-augmented transformer"]
    end
    
    subgraph "Output"
        NodeOutput["Node Representations"]
        EdgeOutput["Edge Representations"]
    end
    
    Nodes --> DegreeEnc
    Structure --> LapPosEnc
    Structure --> PathEnc
    Structure --> SpatialEnc
    
    DegreeEnc --> BiasedMHA
    LapPosEnc --> BiasedMHA
    PathEnc --> BiasedMHA
    SpatialEnc --> BiasedMHA
    
    BiasedMHA --> Graphormer
    BiasedMHA --> EGT
    Edges --> EGT
    
    Graphormer --> NodeOutput
    EGT --> NodeOutput
    EGT --> EdgeOutput
```

Sources: [docs/source/api/python/nn-pytorch.rst:148-162](). [python/dgl/nn/pytorch/gt/graphormer.py:1-128](). [python/dgl/nn/pytorch/gt/egt.py:1-177]().

Key Graph Transformer components:

| Component | Description | Function |
|-----------|-------------|----------|
| `DegreeEncoder` | Encodes node degrees | Provides structural information based on node connectivity |
| `LapPosEncoder` | Laplacian positional encoder | Encodes graph structure using Laplacian eigenvectors |
| `PathEncoder` | Path-based encoder | Encodes shortest paths between node pairs |
| `SpatialEncoder` | Spatial encoder | Encodes distances between nodes |
| `BiasedMHA` | Biased multi-head attention | Attention module that incorporates graph bias |
| `GraphormerLayer` | Graph transformer layer | Complete transformer layer for graphs |
| `EGTLayer` | Edge-augmented transformer layer | Transformer that also updates edge features |

Sources: [docs/source/api/python/nn-pytorch.rst:148-162](). [python/dgl/nn/pytorch/gt/spatial_encoder.py:1-209](). [python/dgl/nn/pytorch/gt/lap_pos_encoder.py:1-162](). [python/dgl/nn/pytorch/gt/path_encoder.py:1-86](). [python/dgl/nn/pytorch/gt/degree_encoder.py:1-98](). [python/dgl/nn/pytorch/gt/biased_mha.py:1-158]().

## Explanation Modules

DGL includes several modules for explaining predictions made by graph neural networks.

```mermaid
flowchart TD
    subgraph "GNN Model"
        Model["Trained GNN Model"]
    end
    
    subgraph "Input"
        Graph["Input Graph"]
        Features["Node/Edge Features"]
        Target["Target Prediction"]
    end
    
    subgraph "Explainer Modules"
        GNNExplainer["GNNExplainer<br>- Gradient-based optimization"]
        SubgraphX["SubgraphX<br>- Monte Carlo tree search"]
        PGExplainer["PGExplainer<br>- Parameterized explainer"]
        HeteroExplainer["HeteroGNNExplainer<br>- For heterogeneous graphs"]
    end
    
    subgraph "Output"
        EdgeMask["Important Edges"]
        NodeMask["Important Nodes"]
        Subgraph["Explanatory Subgraph"]
    end
    
    Graph --> GNNExplainer
    Features --> GNNExplainer
    Model --> GNNExplainer
    Target --> GNNExplainer
    
    Graph --> SubgraphX
    Features --> SubgraphX
    Model --> SubgraphX
    Target --> SubgraphX
    
    Graph --> PGExplainer
    Features --> PGExplainer
    Model --> PGExplainer
    Target --> PGExplainer
    
    Graph --> HeteroExplainer
    Features --> HeteroExplainer
    Model --> HeteroExplainer
    Target --> HeteroExplainer
    
    GNNExplainer --> EdgeMask
    GNNExplainer --> NodeMask
    
    SubgraphX --> Subgraph
    
    PGExplainer --> EdgeMask
    
    HeteroExplainer --> EdgeMask
    HeteroExplainer --> NodeMask
```

Sources: [docs/source/api/python/nn-pytorch.rst:115-134](). [python/dgl/nn/pytorch/explain/pgexplainer.py:1-637](). [python/dgl/nn/pytorch/explain/subgraphx.py:1-603](). [python/dgl/nn/pytorch/explain/__init__.py:1-6]().

Key explainer modules:

| Explainer | Description | Approach |
|-----------|-------------|----------|
| `GNNExplainer` | Explains individual predictions | Optimizes edge masks via gradient descent |
| `HeteroGNNExplainer` | Explains heterogeneous GNNs | Extends GNNExplainer for heterogeneous graphs |
| `SubgraphX` | Identifies explanatory subgraphs | Uses Monte Carlo tree search and Shapley values |
| `HeteroSubgraphX` | For heterogeneous graphs | Extends SubgraphX for heterogeneous graphs |
| `PGExplainer` | Parameterized explainer | Learns to generate explanations across samples |
| `HeteroPGExplainer` | For heterogeneous graphs | Extends PGExplainer for heterogeneous graphs |

Sources: [docs/source/api/python/nn-pytorch.rst:115-134](). [python/dgl/nn/pytorch/explain/__init__.py:1-6]().

## Utility Modules

DGL provides various utility modules to facilitate the construction and training of graph neural networks.

```mermaid
flowchart TD
    subgraph "Utility Modules"
        Sequential["Sequential<br>- Stack GNN modules"]
        WeightBasis["WeightBasis<br>- Basis decomposition"]
        JK["JumpingKnowledge<br>- Multi-layer aggregation"]
        LP["LabelPropagation<br>- Semi-supervised learning"]
        LaplacianPE["LaplacianPosEnc<br>- Positional encoding"]
    end
    
    subgraph "GNN Modules"
        Conv["Graph Convolution Layers"]
        Pool["Pooling Layers"]
    end
    
    subgraph "Applications"
        NodeClass["Node Classification"]
        GraphClass["Graph Classification"]
        LinkPred["Link Prediction"]
    end
    
    Conv --> Sequential
    Pool --> Sequential
    
    Sequential --> NodeClass
    Sequential --> GraphClass
    Sequential --> LinkPred
    
    Conv --> JK
    JK --> NodeClass
    
    WeightBasis --> Conv
    LP --> NodeClass
    LaplacianPE --> Conv
```

Sources: [docs/source/api/python/nn-pytorch.rst:113-135](). [python/dgl/nn/pytorch/utils.py:1-557]().

Key utility modules:

| Module | Description | Usage |
|--------|-------------|-------|
| `Sequential` | Container for stacking GNN modules | Creating multi-layer GNNs |
| `WeightBasis` | Basis decomposition for parameters | Regularizing large parameter matrices |
| `JumpingKnowledge` | Aggregating representations across layers | Improving performance of deep GNNs |
| `LabelPropagation` | Label propagation for semi-supervised learning | When labeled data is scarce |
| `NodeEmbedding` | Sparse node embedding layer | For large-scale graphs |
| `KNNGraph` | K-nearest neighbor graph construction | For point clouds or other metric spaces |

Sources: [docs/source/api/python/nn-pytorch.rst:113-135](). [python/dgl/nn/pytorch/utils.py:113-232](). [python/dgl/nn/pytorch/utils.py:235-293](). [python/dgl/nn/pytorch/utils.py:296-422](). [python/dgl/nn/pytorch/utils.py:425-556]().

## Link Prediction and Network Embedding Modules

DGL provides specialized modules for link prediction, knowledge graph completion, and network embedding tasks.

```mermaid
flowchart TD
    subgraph "Link Prediction"
        EdgePred["EdgePredictor<br>- Link prediction scoring"]
        TransE["TransE<br>- Translation-based scoring"]
        TransR["TransR<br>- Relation-specific projection"]
    end
    
    subgraph "Network Embedding"
        DeepWalk["DeepWalk<br>- Random walk based embedding"]
        MetaPath2Vec["MetaPath2Vec<br>- Metapath-guided random walks"]
    end
    
    subgraph "Applications"
        LinkPrediction["Link Prediction Tasks"]
        KGCompletion["Knowledge Graph Completion"]
        NodeClassification["Node Classification"]
    end
    
    EdgePred --> LinkPrediction
    TransE --> KGCompletion
    TransR --> KGCompletion
    
    DeepWalk --> NodeClassification
    DeepWalk --> LinkPrediction
    MetaPath2Vec --> NodeClassification
    MetaPath2Vec --> LinkPrediction
```

Sources: [docs/source/api/python/nn-pytorch.rst:88-98](). [docs/source/api/python/nn-pytorch.rst:137-146]().

Key modules for link prediction and network embedding:

| Module | Description | Task |
|--------|-------------|------|
| `EdgePredictor` | General link prediction scoring | Link prediction |
| `TransE` | Translation-based scoring function | Knowledge graph completion |
| `TransR` | Relation-specific projection scoring | Knowledge graph completion |
| `DeepWalk` | Random walk based embedding | Node embedding |
| `MetaPath2Vec` | Metapath-guided random walks | Heterogeneous node embedding |

Sources: [docs/source/api/python/nn-pytorch.rst:88-98](). [docs/source/api/python/nn-pytorch.rst:137-146]().

## Usage Patterns

DGL neural network modules are designed to be used within PyTorch models. Here's a typical usage pattern for creating a GNN model:

1. Define a model class inheriting from `torch.nn.Module`
2. Initialize graph convolution layers in `__init__`
3. Define the forward pass using the graph convolution operations
4. Optionally add pooling layers for graph-level tasks

```python
import torch.nn as nn
import dgl.nn as dglnn

class GCN(nn.Module):
    def __init__(self, in_feats, h_feats, num_classes):
        super(GCN, self).__init__()
        self.conv1 = dglnn.GraphConv(in_feats, h_feats)
        self.conv2 = dglnn.GraphConv(h_feats, num_classes)
        
    def forward(self, g, features):
        h = self.conv1(g, features)
        h = F.relu(h)
        h = self.conv2(g, h)
        return h
        
class GIN(nn.Module):
    def __init__(self, in_feats, h_feats, num_classes):
        super(GIN, self).__init__()
        self.gin1 = dglnn.GINConv(
            nn.Sequential(nn.Linear(in_feats, h_feats), nn.ReLU()),
            aggregator_type='sum')
        self.gin2 = dglnn.GINConv(
            nn.Sequential(nn.Linear(h_feats, num_classes), nn.ReLU()),
            aggregator_type='sum')
        self.pool = dglnn.AvgPooling()
        
    def forward(self, g, features):
        h = self.gin1(g, features)
        h = self.gin2(g, h)
        h_g = self.pool(g, h)  # For graph-level tasks
        return h_g
```

Sources: [python/dgl/nn/pytorch/conv/graphconv.py](). [python/dgl/nn/pytorch/conv/ginconv.py]().

## Conclusion

DGL's neural network modules provide a comprehensive collection of tools for building graph neural networks. They include implementations of popular graph convolution operations, pooling mechanisms, and specialized modules for heterogeneous graphs, graph transformers, and model explainability. By leveraging these modules, developers can efficiently implement state-of-the-art graph neural network architectures for a wide range of graph-based machine learning tasks.

The modular design of these components allows for easy composition and extension, making DGL a flexible and powerful framework for graph representation learning.

---

# Page: Graph Convolutional Layers

# Graph Convolutional Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_templates/classtemplate.rst](docs/source/_templates/classtemplate.rst)
- [docs/source/api/python/nn-pytorch.rst](docs/source/api/python/nn-pytorch.rst)
- [python/dgl/nn/pytorch/__init__.py](python/dgl/nn/pytorch/__init__.py)
- [python/dgl/nn/pytorch/conv/__init__.py](python/dgl/nn/pytorch/conv/__init__.py)
- [python/dgl/nn/pytorch/conv/gineconv.py](python/dgl/nn/pytorch/conv/gineconv.py)
- [python/dgl/nn/pytorch/explain/__init__.py](python/dgl/nn/pytorch/explain/__init__.py)
- [python/dgl/nn/pytorch/explain/pgexplainer.py](python/dgl/nn/pytorch/explain/pgexplainer.py)
- [python/dgl/nn/pytorch/explain/subgraphx.py](python/dgl/nn/pytorch/explain/subgraphx.py)
- [python/dgl/nn/pytorch/gt/__init__.py](python/dgl/nn/pytorch/gt/__init__.py)
- [python/dgl/nn/pytorch/gt/biased_mha.py](python/dgl/nn/pytorch/gt/biased_mha.py)
- [python/dgl/nn/pytorch/gt/degree_encoder.py](python/dgl/nn/pytorch/gt/degree_encoder.py)
- [python/dgl/nn/pytorch/gt/egt.py](python/dgl/nn/pytorch/gt/egt.py)
- [python/dgl/nn/pytorch/gt/graphormer.py](python/dgl/nn/pytorch/gt/graphormer.py)
- [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](python/dgl/nn/pytorch/gt/lap_pos_encoder.py)
- [python/dgl/nn/pytorch/gt/path_encoder.py](python/dgl/nn/pytorch/gt/path_encoder.py)
- [python/dgl/nn/pytorch/gt/spatial_encoder.py](python/dgl/nn/pytorch/gt/spatial_encoder.py)
- [python/dgl/nn/pytorch/utils.py](python/dgl/nn/pytorch/utils.py)
- [tests/python/pytorch/nn/test_nn.py](tests/python/pytorch/nn/test_nn.py)
- [tests/utils/graph_cases.py](tests/utils/graph_cases.py)

</details>



This page provides technical documentation on the graph convolutional layers implemented in DGL. Graph convolutional layers form the foundation of Graph Neural Networks (GNNs), enabling the learning of node representations through message passing on graph-structured data. For broader neural network modules in DGL, see [Neural Network Modules](#5).

## Overview of Graph Convolutional Layers

Graph convolutional layers extend the concept of convolution from grid data (like images) to irregular graph structures. Unlike traditional convolutions that operate on fixed-size inputs with regular connectivity, graph convolutions deal with varying topologies and sizes. These layers define how information is propagated between nodes in a graph and how node features are transformed during this process.

```mermaid
flowchart LR
    subgraph "Message Passing Framework"
        Input["Node Features (h_i)"] --> Messages["Message Computation"]
        Edges["Edge Features (optional)"] --> Messages
        Topo["Graph Topology"] --> Aggregation
        Messages --> Aggregation["Neighborhood Aggregation"]
        Aggregation --> Update["Feature Update"]
        Update --> Output["Updated Features (h_i')"]
    end
```

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](python/dgl/nn/pytorch/conv/__init__.py:1-78), [docs/source/api/python/nn-pytorch.rst:1-163](docs/source/api/python/nn-pytorch.rst:1-163)

## Layer Architecture in DGL

DGL implements a wide variety of graph convolutional layers, each with its specific mathematical formulation and properties. These layers share a common interface pattern while implementing different message-passing schemes.

```mermaid
classDiagram
    class GraphConvBase {
        +forward(graph, feat, ...)
        +message(edges)
        +reduce(nodes)
    }
    
    GraphConvBase <|-- GraphConv
    GraphConvBase <|-- GATConv
    GraphConvBase <|-- SAGEConv
    GraphConvBase <|-- GINConv
    GraphConvBase <|-- RelGraphConv
    GraphConvBase <|-- ChebConv
    
    GraphConv : +init(in_feats, out_feats, norm, bias, weight)
    GraphConv : +forward(g, feat, edge_weight)
    
    GATConv : +init(in_feats, out_feats, num_heads, ...)
    GATConv : +forward(g, feat, get_attention)
    
    SAGEConv : +init(in_feats, out_feats, aggregator_type)
    SAGEConv : +forward(g, feat)
    
    GINConv : +init(apply_func, aggregator_type)
    GINConv : +forward(g, feat)
    
    RelGraphConv : +init(in_feat, out_feat, num_rels, ...)
    RelGraphConv : +forward(g, feat, etypes, norm)
    
    ChebConv : +init(in_feats, out_feats, k, ...)
    ChebConv : +forward(g, feat)
```

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](python/dgl/nn/pytorch/conv/__init__.py:1-78), [tests/python/pytorch/nn/test_nn.py:37-107](tests/python/pytorch/nn/test_nn.py:37-107)

## Core Graph Convolutional Layers

### GraphConv

The basic graph convolutional layer that implements the following formula:

```
h_i^{(l+1)} = σ(∑_{j∈N(i)} (1/c_{ij}) · W^{(l)} · h_j^{(l)})
```

Where:
- h_i^{(l)} is the feature of node i at layer l
- N(i) is the set of neighbors of node i
- c_{ij} is a normalization constant
- W^{(l)} is a learnable weight matrix

GraphConv supports multiple normalization types:
- `left`: Normalize by source node degree
- `right`: Normalize by destination node degree
- `both`: Normalize by both source and destination node degrees
- `none`: No normalization

It also supports edge weights to assign different importance to different edges during message passing.

Sources: [tests/python/pytorch/nn/test_nn.py:51-107](tests/python/pytorch/nn/test_nn.py:51-107), [tests/python/pytorch/nn/test_nn.py:110-132](tests/python/pytorch/nn/test_nn.py:110-132)

### Graph Attention Networks (GAT)

DGL provides multiple attention-based graph convolutional layers:

#### GATConv

Implements the Graph Attention Network from "Graph Attention Networks" by Veličković et al. It computes attention coefficients between connected nodes:

```
α_{ij} = softmax_j(LeakyReLU(a^T [Wh_i || Wh_j]))
h_i^{(l+1)} = σ(∑_{j∈N(i)} α_{ij} W h_j^{(l)})
```

This layer supports multi-head attention where multiple independent attention mechanisms are computed and concatenated or averaged.

Sources: [tests/python/pytorch/nn/test_nn.py:552-574](tests/python/pytorch/nn/test_nn.py:552-574)

#### GATv2Conv

An improved version of GAT that addresses the "static attention" limitation of the original GAT by modifying the order of operations.

Sources: [tests/python/pytorch/nn/test_nn.py:622-641](tests/python/pytorch/nn/test_nn.py:622-641)

#### EdgeGATConv

A variant that can incorporate edge features into the attention mechanism.

Sources: [tests/python/pytorch/nn/test_nn.py:754-797](tests/python/pytorch/nn/test_nn.py:754-797)

### GraphSAGE

#### SAGEConv

Implements the GraphSAGE layer from "Inductive Representation Learning on Large Graphs" by Hamilton et al. It supports multiple aggregation types:

1. `mean`: Mean aggregator (average neighbor features)
2. `gcn`: GCN-style weighted sum aggregator
3. `pool`: Pooling aggregator (applying an MLP before pooling)
4. `lstm`: LSTM-based aggregator (treating neighbors as a sequence)

```
h_i^{(l+1)} = W · CONCAT(h_i^{(l)}, AGGREGATE({h_j^{(l)}, ∀j ∈ N(i)}))
```

Sources: [tests/python/pytorch/nn/test_nn.py:803-852](tests/python/pytorch/nn/test_nn.py:803-852)

### Graph Isomorphism Network (GIN)

#### GINConv

Implements the Graph Isomorphism Network layer from "How Powerful are Graph Neural Networks?" by Xu et al. It's designed to have the maximum expressive power among GNNs:

```
h_i^{(l+1)} = MLP^{(l)}((1 + ε^{(l)}) · h_i^{(l)} + ∑_{j∈N(i)} h_j^{(l)})
```

Sources: [tests/python/pytorch/nn/test_nn.py:964-983](tests/python/pytorch/nn/test_nn.py:964-983)

#### GINEConv

An extended version of GIN that incorporates edge features:

```
h_i^{(l+1)} = MLP^{(l)}((1 + ε^{(l)}) · h_i^{(l)} + ∑_{j∈N(i)} ReLU(h_j^{(l)} + e_{j,i}^{(l)}))
```

Sources: [python/dgl/nn/pytorch/conv/gineconv.py:1-97](python/dgl/nn/pytorch/conv/gineconv.py:1-97)

### Relational Graph Convolution

#### RelGraphConv

Implements the Relational Graph Convolution Network (R-GCN) from "Modeling Relational Data with Graph Convolutional Networks". It handles graphs with different edge types (relations):

```
h_i^{(l+1)} = σ(∑_{r∈R} ∑_{j∈N_r(i)} (1/c_{i,r}) W_r^{(l)} h_j^{(l)} + W_0^{(l)} h_i^{(l)})
```

Where:
- R is the set of relations
- N_r(i) are the neighbors of node i under relation r
- W_r^{(l)} is the relation-specific transformation
- W_0^{(l)} is the self-connection transformation

Sources: [tests/python/pytorch/nn/test_nn.py:430-547](tests/python/pytorch/nn/test_nn.py:430-547)

## Additional Graph Convolutional Layers

DGL provides many more specialized graph convolutional layers:

| Layer | Description |
|-------|-------------|
| SGConv | Simplified Graph Convolution (multiple hops in one layer) |
| ChebConv | Chebyshev Spectral Graph Convolution |
| AGNNConv | Attention-based Graph Neural Network |
| TAGConv | Topology Adaptive Graph Convolutional Networks |
| GMMConv | Gaussian Mixture Model Convolution |
| GatedGraphConv | Gated Graph Convolution |
| GatedGCNConv | Gated Graph Convolutional Network |
| APPNPConv | Approximate Personalized Propagation of Neural Predictions |
| GCN2Conv | Graph Convolutional Networks with Initial Residual and Identity Mapping |
| DGNConv | Directional Graph Networks |
| EGNNConv | E(n) Equivariant Graph Neural Networks |
| PNAConv | Principal Neighborhood Aggregation |
| TWIRLSConv | Telescope Weighted Iterative Residual Learning of Spectral features |

Sources: [python/dgl/nn/pytorch/conv/__init__.py:1-78](python/dgl/nn/pytorch/conv/__init__.py:1-78), [docs/source/api/python/nn-pytorch.rst:1-163](docs/source/api/python/nn-pytorch.rst:1-163)

## Implementation Pattern

Graph convolutional layers in DGL generally follow a consistent implementation pattern:

```mermaid
flowchart TD
    subgraph "Typical Layer Implementation"
        init["__init__: Initialize parameters<br>- weights<br>- biases<br>- configuration options"]
        message["message: Define how messages<br>are computed along edges"]
        reduce["reduce: Define how messages<br>are aggregated at nodes"]
        forward["forward: Main computation<br>- Call message/reduce functions<br>- Apply transformations<br>- Return updated features"]
        
        init --> forward
        message --> forward
        reduce --> forward
    end
```

The implementation typically uses DGL's message passing API:

1. Define custom message functions to compute messages along edges
2. Use built-in or custom reduce functions to aggregate messages at nodes
3. Apply learnable transformations to the aggregated messages
4. Update node representations

Sources: [tests/python/pytorch/nn/test_nn.py:37-107](tests/python/pytorch/nn/test_nn.py:37-107)

## Usage Pattern

Graph convolutional layers are used as building blocks for constructing Graph Neural Networks:

```mermaid
flowchart LR
    subgraph "Typical GNN Model"
        input["Input Graph + Features"]
        conv1["Graph Conv Layer 1"]
        nonlin["Non-linearity (ReLU)"]
        conv2["Graph Conv Layer 2"]
        output["Task-specific Output"]
        
        input --> conv1
        conv1 --> nonlin
        nonlin --> conv2
        conv2 --> output
    end
```

DGL provides a `Sequential` module to easily stack multiple layers:

```python
model = nn.Sequential(
    dgl.nn.GraphConv(in_size, hidden_size),
    nn.ReLU(),
    dgl.nn.GraphConv(hidden_size, out_size)
)
```

Sources: [python/dgl/nn/pytorch/utils.py:113-232](python/dgl/nn/pytorch/utils.py:113-232)

## Integration with DGL Framework

Graph convolutional layers integrate with the rest of the DGL framework:

```mermaid
flowchart TD
    subgraph "DGL Framework Integration"
        DGLGraph["DGLGraph Data Structure"]
        Backend["Backend Framework<br>(PyTorch/MXNet/TensorFlow)"]
        GraphBolt["GraphBolt<br>(Sampling & Data Loading)"]
        
        DGLGraph --> |"Provides graph structure"| GraphConvLayers["Graph Convolutional Layers"]
        Backend --> |"Provides tensor operations"| GraphConvLayers
        GraphConvLayers --> |"Used to build"| GNNModels["GNN Models"]
        GraphBolt --> |"Feeds subgraphs to"| GraphConvLayers
        GNNModels --> |"Feed into"| Applications["Graph Learning Applications"]
    end
```

All graph convolutional layers operate on DGL graph objects and are compatible with DGL's sampling and batching mechanisms for efficient training on large graphs.

Sources: [docs/source/api/python/nn-pytorch.rst:1-163](docs/source/api/python/nn-pytorch.rst:1-163)

## Performance and Optimization

DGL's graph convolutional layers are optimized for:

1. **Sparse Computation**: Efficient operations on sparse adjacency matrices
2. **GPU Acceleration**: Seamless execution on GPU when the backend framework uses GPU
3. **Memory Efficiency**: Optimized message passing that avoids unnecessary memory usage
4. **Batched Processing**: Support for processing mini-batches of graphs or nodes

Some layers also have specialized CUDA implementations for further acceleration, such as CuGraphGATConv, CuGraphSAGEConv, and CuGraphRelGraphConv.

Sources: [python/dgl/nn/pytorch/conv/__init__.py:46-77](python/dgl/nn/pytorch/conv/__init__.py:46-77)

## Extension to Graph Transformers

Recent developments in GNNs have led to the emergence of Graph Transformers, which combine graph neural networks with transformer architectures. DGL provides specialized modules for these in the `gt` package, which build upon the foundation of graph convolutional layers.

Key components include:
- Biased Multi-Head Attention (BiasedMHA)
- Graph-specific positional encodings (SpatialEncoder, LapPosEncoder)
- Transformer-based graph layers (GraphormerLayer, EGTLayer)

Sources: [python/dgl/nn/pytorch/gt/__init__.py:1-9](python/dgl/nn/pytorch/gt/__init__.py:1-9), [python/dgl/nn/pytorch/gt/graphormer.py:1-128](python/dgl/nn/pytorch/gt/graphormer.py:1-128)

## Conclusion

Graph convolutional layers serve as the fundamental building blocks for graph neural networks in DGL. They enable learning on graph-structured data by defining how information propagates between nodes and how node features are transformed during this process. DGL provides a comprehensive collection of graph convolutional layers that implement different mathematical formulations and address various use cases in graph learning.

---

# Page: Graph Transformers

# Graph Transformers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_templates/classtemplate.rst](docs/source/_templates/classtemplate.rst)
- [docs/source/api/python/nn-pytorch.rst](docs/source/api/python/nn-pytorch.rst)
- [python/dgl/nn/pytorch/__init__.py](python/dgl/nn/pytorch/__init__.py)
- [python/dgl/nn/pytorch/conv/__init__.py](python/dgl/nn/pytorch/conv/__init__.py)
- [python/dgl/nn/pytorch/conv/gineconv.py](python/dgl/nn/pytorch/conv/gineconv.py)
- [python/dgl/nn/pytorch/explain/__init__.py](python/dgl/nn/pytorch/explain/__init__.py)
- [python/dgl/nn/pytorch/explain/pgexplainer.py](python/dgl/nn/pytorch/explain/pgexplainer.py)
- [python/dgl/nn/pytorch/explain/subgraphx.py](python/dgl/nn/pytorch/explain/subgraphx.py)
- [python/dgl/nn/pytorch/gt/__init__.py](python/dgl/nn/pytorch/gt/__init__.py)
- [python/dgl/nn/pytorch/gt/biased_mha.py](python/dgl/nn/pytorch/gt/biased_mha.py)
- [python/dgl/nn/pytorch/gt/degree_encoder.py](python/dgl/nn/pytorch/gt/degree_encoder.py)
- [python/dgl/nn/pytorch/gt/egt.py](python/dgl/nn/pytorch/gt/egt.py)
- [python/dgl/nn/pytorch/gt/graphormer.py](python/dgl/nn/pytorch/gt/graphormer.py)
- [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](python/dgl/nn/pytorch/gt/lap_pos_encoder.py)
- [python/dgl/nn/pytorch/gt/path_encoder.py](python/dgl/nn/pytorch/gt/path_encoder.py)
- [python/dgl/nn/pytorch/gt/spatial_encoder.py](python/dgl/nn/pytorch/gt/spatial_encoder.py)
- [python/dgl/nn/pytorch/utils.py](python/dgl/nn/pytorch/utils.py)
- [tests/python/pytorch/nn/test_nn.py](tests/python/pytorch/nn/test_nn.py)
- [tests/utils/graph_cases.py](tests/utils/graph_cases.py)

</details>



This page documents the Graph Transformer modules in DGL (Deep Graph Library). Graph Transformers adapt the transformer architecture (originally designed for sequence data) to operate on graph-structured data. These models combine self-attention mechanisms with structural information from graphs to capture both local and global node interactions. For information about other neural network modules in DGL, see [Neural Network Modules](#5).

## Overview

Graph Transformers overcome limitations of conventional Graph Neural Networks (GNNs) by incorporating global self-attention mechanisms that allow nodes to attend to any other node in the graph, not just immediate neighbors. This helps prevent over-smoothing in deep architectures and better captures long-range dependencies.

DGL implements several Graph Transformer variants:

1. **Graphormer** - Employs structural encoding with specialized attention bias
2. **EGT (Edge-augmented Graph Transformer)** - Incorporates edge features within transformer framework
3. **Positional/Structural Encodings** - Various methods to encode graph structure

```mermaid
flowchart TD
    subgraph "Graph Transformer Architecture"
        Inp["Input Graph + Features"]
        StrEnc["Structural Encoding"]
        Attn["Attention Layer<br>with Graph Bias"]
        FFN["Feed-Forward Network"]
        Out["Output Embeddings"]
        
        Inp --> StrEnc
        StrEnc --> Attn
        Attn --> FFN
        FFN --> Out
    end
    
    subgraph "Structural Encodings"
        Deg["DegreeEncoder<br>Node degree information"]
        Lap["LapPosEncoder<br>Laplacian eigenvectors"]
        Path["PathEncoder<br>Shortest path features"]
        Spat["SpatialEncoder<br>Distance-based encoding"]
    end
    
    StrEnc --- Deg
    StrEnc --- Lap
    StrEnc --- Path
    StrEnc --- Spat
```

Sources: [python/dgl/nn/pytorch/gt/__init__.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/__init__.py), [docs/source/api/python/nn-pytorch.rst:148-162](https://github.com/dmlc/dgl/blob/master/docs/source/api/python/nn-pytorch.rst)

## Attention Mechanisms

The core of Graph Transformers is the attention mechanism that incorporates graph structural information through specialized bias terms.

### Biased Multi-Head Attention

The `BiasedMHA` module implements multi-head attention with graph attention bias, allowing attention weights to be guided by graph structure:

```mermaid
flowchart LR
    subgraph "BiasedMHA"
        Q["Query Projection"]
        K["Key Projection"]
        V["Value Projection"]
        Att["Attention Scores"]
        AB["Attention Bias (from graph)"]
        WV["Weighted Values"]
        Proj["Output Projection"]
        
        Q --> Att
        K --> Att
        Att --> ModAtt["Modified Attention"]
        AB --> ModAtt
        ModAtt --> WV
        V --> WV
        WV --> Proj
    end
    
    subgraph "Bias Types"
        Add["Additive: A + bias"]
        Mul["Multiplicative: A × bias"]
    end
    
    AB --- Add
    AB --- Mul
```

The attention bias can be applied in two ways:
- **Additive**: `attention_scores + bias`
- **Multiplicative**: `attention_scores * bias`

Key parameters:
- `feat_size`: Feature size
- `num_heads`: Number of attention heads
- `attn_bias_type`: Type of bias application ('add' or 'mul')
- `attn_drop`: Dropout probability for attention weights

Sources: [python/dgl/nn/pytorch/gt/biased_mha.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/biased_mha.py)

## Transformer Layers

DGL implements two main Graph Transformer layer types:

### Graphormer Layer

The `GraphormerLayer` implements the architecture from the paper "Do Transformers Really Perform Bad for Graph Representation?". It adapts the standard transformer architecture to incorporate graph structure via attention bias.

```mermaid
flowchart TD
    subgraph "GraphormerLayer"
        Input["Node Features"]
        LN1["Layer Norm"]
        MHA["BiasedMHA"]
        Add1["Residual Add"]
        LN2["Layer Norm"]
        FFN["Feed-Forward Network"]
        Add2["Residual Add"]
        Output["Output Features"]
        
        Input --> LN1
        LN1 --> MHA
        Input --> Add1
        MHA --> Add1
        Add1 --> LN2
        LN2 --> FFN
        Add1 --> Add2
        FFN --> Add2
        Add2 --> Output
    end
```

The `GraphormerLayer` has a standard transformer block architecture with:
- Pre-norm or post-norm configurations
- Multi-head attention with graph bias
- Two-layer feed-forward network

Key parameters:
- `feat_size`: Feature size
- `hidden_size`: Hidden dimension in feed-forward network
- `num_heads`: Number of attention heads
- `norm_first`: Whether to apply normalization before (True) or after (False) attention and FFN

Sources: [python/dgl/nn/pytorch/gt/graphormer.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/graphormer.py)

### Edge-augmented Graph Transformer (EGT) Layer

The `EGTLayer` extends Graph Transformers to handle edge features, as introduced in "Global Self-Attention as a Replacement for Graph Convolution."

```mermaid
flowchart TD
    subgraph "EGTLayer"
        NF["Node Features"]
        EF["Edge Features"]
        LNN["LayerNorm (Nodes)"]
        LNE["LayerNorm (Edges)"]
        QKV["QKV Projection"]
        Bias["Edge Input → Bias"]
        Gate["Edge Input → Gate"]
        Att["QK Attention + Bias"]
        SG["Sigmoid Gate"]
        WAtt["Weighted Attention"]
        DA["Degree Adjustment"]
        Out["Node Output"]
        NOp["Node FFN"]
        
        NF --> LNN
        EF --> LNE
        LNN --> QKV
        LNE --> Bias
        LNE --> Gate
        QKV --> Att
        Bias --> Att
        Att --> WAtt
        Gate --> SG
        SG --> WAtt
        WAtt --> DA
        DA --> Out
        Out --> NOp
    end
    
    subgraph "Edge Update (Optional)"
        EU["Edge Output"]
        EFF["Edge FFN"]
    end
    
    Att --> EU
    EU --> EFF
```

Notable features:
- Incorporates edge features directly into attention computation
- Uses a gating mechanism based on edge features
- Optionally updates edge embeddings alongside node embeddings
- Scales node aggregation by degree to prevent over-weighting high-degree nodes

Key parameters:
- `feat_size`: Node feature size
- `edge_feat_size`: Edge feature size
- `num_heads`: Number of attention heads
- `num_virtual_nodes`: Number of virtual nodes (global tokens)
- `edge_update`: Whether to update edge embeddings (default: True)

Sources: [python/dgl/nn/pytorch/gt/egt.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/egt.py)

## Structural Encodings

Graph Transformers rely on specialized encodings to incorporate graph structure into the transformer architecture. DGL provides several such encodings:

```mermaid
flowchart LR
    subgraph "Structural Encodings"
        direction LR
        Input["Input Graph"]
        
        subgraph "DegreeEncoder"
            DEIn["Node Degrees"]
            DEEmb["Learnable Embeddings"]
            DEOut["Degree Encoding"]
            DEIn --> DEEmb --> DEOut
        end
        
        subgraph "SpatialEncoder"
            SPIn["Shortest Path Distances"]
            SPEmb["Learnable Embeddings"]
            SPOut["Distance-Based Bias"]
            SPIn --> SPEmb --> SPOut
        end
        
        subgraph "PathEncoder"
            PEIn["Path Edge Features"]
            PEEmb["Learnable Embeddings"]
            PEOut["Path Encoding"]
            PEIn --> PEEmb --> PEOut
        end
        
        subgraph "LapPosEncoder"
            LPEIn["Laplacian Eigenvectors"]
            LPEEnc["Transformer/DeepSet"]
            LPEOut["Spectral Encoding"]
            LPEIn --> LPEEnc --> LPEOut
        end
        
        Input --> DEIn
        Input --> SPIn
        Input --> PEIn
        Input --> LPEIn
    end
```

### Degree Encoder

The `DegreeEncoder` embeds node degrees to provide structural information:
- Captures local neighborhood size information
- Can encode in-degrees, out-degrees, or both
- Returns learnable degree embeddings

Key parameters:
- `max_degree`: Upper bound of degrees to encode
- `embedding_dim`: Output dimension of embedding vectors
- `direction`: Which degrees to encode ('in', 'out', or 'both')

Sources: [python/dgl/nn/pytorch/gt/degree_encoder.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/degree_encoder.py)

### Spatial Encoder

The `SpatialEncoder` encodes the shortest path distance between node pairs:
- Used to create attention bias based on graph distance
- Provides different weights for nodes at different distances
- 3D variant (`SpatialEncoder3d`) encodes node positions in 3D space using Gaussian Basis Kernel functions

Key parameters:
- `max_dist`: Upper bound of shortest path distance to encode
- `num_heads`: Number of attention heads

Sources: [python/dgl/nn/pytorch/gt/spatial_encoder.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/spatial_encoder.py)

### Path Encoder

The `PathEncoder` encodes the edge features along shortest paths:
- Captures information about the edges connecting node pairs
- Useful for encoding edge types or weights in heterogeneous graphs

Key parameters:
- `max_len`: Maximum number of edges in each path to encode
- `feat_dim`: Dimension of edge features
- `num_heads`: Number of attention heads

Sources: [python/dgl/nn/pytorch/gt/path_encoder.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/path_encoder.py)

### Laplacian Positional Encoder

The `LapPosEncoder` processes graph Laplacian eigenvectors to create positional encodings:
- Captures global graph structure through spectral properties
- Uses either a Transformer or DeepSet model to process eigenvalues/eigenvectors
- Provides a robust positional encoding that respects graph isomorphism

Key parameters:
- `model_type`: Encoder model type ('Transformer' or 'DeepSet')
- `num_layer`: Number of layers in the encoder
- `k`: Number of smallest non-trivial eigenvectors to use
- `dim`: Output size of the encoding

Sources: [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/lap_pos_encoder.py)

## Integration with DGL

Graph Transformer modules are integrated with the broader DGL framework as part of the neural network module architecture:

```mermaid
flowchart TD
    subgraph "DGL Neural Network Modules"
        Conv["Convolution Layers<br>(GCN, GAT, etc.)"]
        Pool["Pooling Layers<br>(Global, SortPool, etc.)"]
        GT["Graph Transformers"]
        Expl["Explainers<br>(GNNExplainer, etc.)"]
        Het["Heterogeneous Learning"]
    end
    
    GT --> BE["BiasedMHA"]
    GT --> DE["DegreeEncoder"]
    GT --> EGT["EGTLayer"]
    GT --> GL["GraphormerLayer"]
    GT --> LPE["LapPosEncoder"]
    GT --> PE["PathEncoder"]
    GT --> SE["SpatialEncoder"]
    
    subgraph "Backend Integration"
        PyT["PyTorch Backend"]
    end
    
    GT --> PyT
    Conv --> PyT
    Pool --> PyT
    Expl --> PyT
    Het --> PyT
```

Graph Transformer modules are part of the `dgl.nn.pytorch.gt` package and can be imported as follows:

```python
from dgl.nn import GraphormerLayer, EGTLayer, DegreeEncoder, SpatialEncoder, PathEncoder, LapPosEncoder, BiasedMHA
```

Sources: [python/dgl/nn/pytorch/__init__.py:13](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/__init__.py), [docs/source/api/python/nn-pytorch.rst:148-162](https://github.com/dmlc/dgl/blob/master/docs/source/api/python/nn-pytorch.rst)

## Usage Examples

Here are basic examples of using Graph Transformer components:

### Graphormer Layer Example

```python
import torch as th
from dgl.nn import GraphormerLayer

batch_size = 16
num_nodes = 100
feat_size = 512
num_heads = 8
nfeat = th.rand(batch_size, num_nodes, feat_size)
bias = th.rand(batch_size, num_nodes, num_nodes, num_heads)
net = GraphormerLayer(
    feat_size=feat_size,
    hidden_size=2048,
    num_heads=num_heads
)
out = net(nfeat, bias)
```

### Spatial Encoder Example

```python
import torch as th
import dgl
from dgl.nn import SpatialEncoder
from dgl import shortest_dist

g1 = dgl.graph(([0,0,0,1,1,2,3,3], [1,2,3,0,3,0,0,1]))
g2 = dgl.graph(([0,1], [1,0]))
n1, n2 = g1.num_nodes(), g2.num_nodes()
# use -1 padding since shortest_dist returns -1 for unreachable node pairs
dist = -th.ones((2, 4, 4), dtype=th.long)
dist[0, :n1, :n1] = shortest_dist(g1, root=None, return_paths=False)
dist[1, :n2, :n2] = shortest_dist(g2, root=None, return_paths=False)
spatial_encoder = SpatialEncoder(max_dist=2, num_heads=8)
out = spatial_encoder(dist)
```

Sources: [python/dgl/nn/pytorch/gt/graphormer.py:38-54](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/graphormer.py), [python/dgl/nn/pytorch/gt/spatial_encoder.py:35-50](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/spatial_encoder.py)

## Design Patterns and Implementation Details

The Graph Transformer modules in DGL follow several consistent design patterns:

1. **Modular Architecture**: Each component (encoders, attention mechanisms, transformer layers) is implemented as a standalone module.

2. **Feature dimensions**: Most components follow the pattern where:
   - `feat_size` denotes node feature dimensions
   - `num_heads` specifies the number of attention heads
   - Output is typically of shape `(batch_size, num_nodes, feat_size)`

3. **Attention bias**: Graph structure is typically incorporated as attention bias tensors of shape `(batch_size, num_nodes, num_nodes, num_heads)`.

4. **Backend support**: Currently, Graph Transformer modules are primarily implemented for PyTorch.

5. **Layer normalization**: Most transformer-based modules follow the standard practice of using layer normalization either before or after sub-layers (configurable).

6. **Integration with other DGL components**: Graph Transformer modules can be combined with other DGL components using the `Sequential` container.

Sources: [python/dgl/nn/pytorch/gt/__init__.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/__init__.py), [python/dgl/nn/pytorch/utils.py:113-232](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/utils.py)

## Summary

Graph Transformers in DGL provide a powerful approach to graph representation learning by combining transformer architectures with graph structural information. The modular design allows for flexible combination of different positional encodings, attention mechanisms, and transformer architectures to address various graph-based tasks. These modules overcome limitations of traditional GNNs in handling long-range dependencies and can achieve state-of-the-art performance on many graph learning benchmarks.

Key advantages:
- Global node interactions beyond immediate neighbors
- Prevention of over-smoothing in deep architectures
- Incorporation of various graph structural features
- Flexibility in combining different encoding methods
- Support for both node and edge feature updates

Sources: [docs/source/api/python/nn-pytorch.rst:148-162](https://github.com/dmlc/dgl/blob/master/docs/source/api/python/nn-pytorch.rst), [python/dgl/nn/pytorch/gt/__init__.py](https://github.com/dmlc/dgl/blob/master/python/dgl/nn/pytorch/gt/__init__.py)

---

# Page: Model Explanation Tools

# Model Explanation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_templates/classtemplate.rst](docs/source/_templates/classtemplate.rst)
- [docs/source/api/python/nn-pytorch.rst](docs/source/api/python/nn-pytorch.rst)
- [python/dgl/nn/pytorch/__init__.py](python/dgl/nn/pytorch/__init__.py)
- [python/dgl/nn/pytorch/conv/__init__.py](python/dgl/nn/pytorch/conv/__init__.py)
- [python/dgl/nn/pytorch/conv/gineconv.py](python/dgl/nn/pytorch/conv/gineconv.py)
- [python/dgl/nn/pytorch/explain/__init__.py](python/dgl/nn/pytorch/explain/__init__.py)
- [python/dgl/nn/pytorch/explain/pgexplainer.py](python/dgl/nn/pytorch/explain/pgexplainer.py)
- [python/dgl/nn/pytorch/explain/subgraphx.py](python/dgl/nn/pytorch/explain/subgraphx.py)
- [python/dgl/nn/pytorch/gt/__init__.py](python/dgl/nn/pytorch/gt/__init__.py)
- [python/dgl/nn/pytorch/gt/biased_mha.py](python/dgl/nn/pytorch/gt/biased_mha.py)
- [python/dgl/nn/pytorch/gt/degree_encoder.py](python/dgl/nn/pytorch/gt/degree_encoder.py)
- [python/dgl/nn/pytorch/gt/egt.py](python/dgl/nn/pytorch/gt/egt.py)
- [python/dgl/nn/pytorch/gt/graphormer.py](python/dgl/nn/pytorch/gt/graphormer.py)
- [python/dgl/nn/pytorch/gt/lap_pos_encoder.py](python/dgl/nn/pytorch/gt/lap_pos_encoder.py)
- [python/dgl/nn/pytorch/gt/path_encoder.py](python/dgl/nn/pytorch/gt/path_encoder.py)
- [python/dgl/nn/pytorch/gt/spatial_encoder.py](python/dgl/nn/pytorch/gt/spatial_encoder.py)
- [python/dgl/nn/pytorch/utils.py](python/dgl/nn/pytorch/utils.py)
- [tests/python/pytorch/nn/test_nn.py](tests/python/pytorch/nn/test_nn.py)
- [tests/utils/graph_cases.py](tests/utils/graph_cases.py)

</details>



This page documents the model explanation tools available in DGL for interpreting Graph Neural Network (GNN) predictions. These tools help users understand why a GNN model makes specific predictions by identifying important subgraphs, nodes, or edges that influenced the prediction.

## Overview

DGL's explanation tools enable the interpretation of GNN model predictions through various approaches:

```mermaid
flowchart TD
    subgraph "DGL Model Explanation Tools"
        GNNExp["GNNExplainer<br>Feature & Structure<br>Explanation"]
        SubX["SubgraphX<br>Monte Carlo Tree Search"]
        PGExp["PGExplainer<br>Parameterized<br>Explanation"]
        
        HetGNN["HeteroGNNExplainer"]
        HetSubX["HeteroSubgraphX"]
        HetPG["HeteroPGExplainer"]
        
        GNNExp --> HetGNN
        SubX --> HetSubX
        PGExp --> HetPG
    end
    
    subgraph "Explanation Methods"
        FeatMask["Feature Mask<br>Explanation"]
        EdgeMask["Edge Mask<br>Explanation"]
        MCTS["Monte Carlo<br>Tree Search"]
        ShapleyVal["Shapley Value<br>Computation"]
        ParamNN["Parameterized<br>Neural Network"]
    end
    
    GNNExp --> FeatMask
    GNNExp --> EdgeMask
    SubX --> MCTS
    SubX --> ShapleyVal
    PGExp --> ParamNN
    PGExp --> EdgeMask
```

Sources: [python/dgl/nn/pytorch/explain/__init__.py:1-7](), [docs/source/api/python/nn-pytorch.rst:127-133]()

## Explanation Approaches

DGL implements three main approaches to model explanation:

| Explainer | Approach | Key Features | Use Case |
|-----------|----------|--------------|----------|
| GNNExplainer | Gradient-based optimization | Learns feature and edge masks | General-purpose explanations |
| SubgraphX | Monte Carlo Tree Search | Uses Shapley values to identify important subgraphs | When focus on subgraph importance is needed |
| PGExplainer | Parameterized neural network | Learns to generate explanations for multiple instances | When explaining multiple instances |

Each explainer also has a heterogeneous graph variant with the "Hetero" prefix.

Sources: [docs/source/api/python/nn-pytorch.rst:127-133]()

## Explanation Workflow

```mermaid
flowchart LR
    subgraph Input
        GNN["GNN Model"]
        G["Input Graph"]
        F["Node Features"]
    end
    
    subgraph "Explanation Process"
        Explainer["Explainer<br>(GNNExplainer/SubgraphX/PGExplainer)"]
        EdgeMask["Important<br>Edge Mask"]
        FeatureMask["Important<br>Feature Mask"]
        Subgraph["Important<br>Subgraph"]
    end
    
    subgraph Output
        Interpretation["Model<br>Interpretation"]
    end
    
    G --> Explainer
    F --> Explainer
    GNN --> Explainer
    
    Explainer --> EdgeMask
    Explainer --> FeatureMask
    Explainer --> Subgraph
    
    EdgeMask --> Interpretation
    FeatureMask --> Interpretation
    Subgraph --> Interpretation
```

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:211-246](), [python/dgl/nn/pytorch/explain/subgraphx.py:262-367]()

## PGExplainer

PGExplainer adopts a deep neural network (explanation network) to parameterize the generation process of explanations, enabling it to explain multiple instances collectively. It models the underlying structure as edge distributions, from which the explanatory graph is sampled.

### Core Components

```mermaid
flowchart TD
    subgraph "PGExplainer Architecture"
        ExplNetwork["Explanation Network<br>(Neural Network)"]
        EdgeDistribution["Edge Distribution<br>Generation"]
        MCApprox["Monte Carlo<br>Sampling"]
        
        ExplNetwork --> EdgeDistribution
        EdgeDistribution --> MCApprox
        
        subgraph "Loss Components"
            PredLoss["Prediction Loss"]
            SizeLoss["Size Loss<br>(Regularization)"]
            EntLoss["Entropy Loss<br>(Connectivity)"]
            
            PredLoss --> TotalLoss
            SizeLoss --> TotalLoss
            EntLoss --> TotalLoss
        end
    end
    
    subgraph "Input/Output"
        ModelPred["Model Prediction"]
        Graph["Input Graph"]
        NodeFeat["Node Features"]
        
        ExplainedEdges["Explained<br>Important Edges"]
        PredWithMask["Prediction with<br>Edge Mask"]
    end
    
    Graph --> ExplNetwork
    NodeFeat --> ExplNetwork
    ModelPred --> PredLoss
    
    MCApprox --> ExplainedEdges
    ExplNetwork --> PredWithMask
```

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:13-175]()

### Methods

The PGExplainer provides two main methods for generating explanations:

1. **explain_graph**: Explains predictions for graph classification tasks
   - Input: Graph, node features, target class
   - Output: Edge importance weights and prediction probabilities with the masked graph

2. **explain_node**: Explains predictions for node classification tasks
   - Input: Target node(s), graph, node features
   - Output: Edge importance weights and prediction probabilities for the node's neighborhood

```python
# Example for graph explanation
explainer = PGExplainer(model, num_features)
probs, edge_weights = explainer.explain_graph(graph, features, target_class=target)

# Example for node explanation
explainer = PGExplainer(model, num_features, num_hops=2, explain_graph=False)
probs, edge_weights, bg, inverse_indices = explainer.explain_node(node_id, graph, features)
```

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:295-606]()

### Training Process

PGExplainer requires training the explanation network before generating explanations:

```mermaid
flowchart TD
    subgraph "PGExplainer Training"
        Initialize["Initialize<br>Explanation Network"]
        TrainStep["Train Step<br>(Graph or Node)"]
        OptimizeNet["Optimize<br>Network Parameters"]
        GenExplanation["Generate<br>Explanations"]
        
        Initialize --> TrainStep
        TrainStep --> OptimizeNet
        OptimizeNet --> TrainStep
        OptimizeNet --> GenExplanation
    end
    
    subgraph "Train Step Details"
        ForwardPass["Forward Pass<br>Through GNN"]
        SampleEdges["Sample Edges<br>from Distribution"]
        ComputeLoss["Compute<br>Loss Components"]
        BackProp["Backpropagate<br>Loss"]
        
        ForwardPass --> SampleEdges
        SampleEdges --> ComputeLoss
        ComputeLoss --> BackProp
    end
    
    TrainStep --> ForwardPass
```

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:211-293]()

## SubgraphX

SubgraphX identifies important subgraphs from the original graph for GNN prediction through Monte Carlo Tree Search (MCTS) and Shapley values.

### Core Components

```mermaid
flowchart TD
    subgraph "SubgraphX Architecture"
        MCTS["Monte Carlo<br>Tree Search"]
        Shapley["Shapley Value<br>Computation"]
        
        MCTS --> Shapley
        Shapley --> MCTS
        
        subgraph "MCTS Components"
            MCTSNode["MCTS Node"]
            Children["Child Node<br>Generation"]
            Rollout["MCTS Rollout"]
            NodeSelection["Node Selection<br>(UCB Formula)"]
            
            MCTSNode --> Children
            Children --> Rollout
            Rollout --> NodeSelection
            NodeSelection --> Rollout
        end
        
        subgraph "Shapley Components"
            Coalition["Coalition<br>Formation"]
            MarginalContrib["Marginal<br>Contribution"]
            MonteCarlo["Monte Carlo<br>Sampling"]
            
            Coalition --> MarginalContrib
            MarginalContrib --> MonteCarlo
        end
    end
    
    subgraph "Input/Output"
        Model["GNN Model"]
        Graph["Input Graph"]
        
        ImportantSubgraph["Important<br>Subgraph"]
    end
    
    Graph --> MCTS
    Model --> Shapley
    
    MCTS --> ImportantSubgraph
```

Sources: [python/dgl/nn/pytorch/explain/subgraphx.py:18-367]()

### Methods

SubgraphX provides `explain_graph` for explaining graph classification:

```python
# Example for graph explanation
explainer = SubgraphX(model, num_hops=2)
important_nodes = explainer.explain_graph(graph, features, target_class=target)
```

It uses Shapley values to quantify the importance of different subgraphs and guides the MCTS search toward the most important subgraph.

Sources: [python/dgl/nn/pytorch/explain/subgraphx.py:262-367]()

### MCTS Process

```mermaid
flowchart TD
    subgraph "MCTS Process in SubgraphX"
        Root["Root Node<br>(Full Graph)"]
        Selection["Node Selection<br>(UCB Policy)"]
        Expansion["Node Expansion<br>(Removal Strategy)"]
        Evaluation["Node Evaluation<br>(Shapley Values)"]
        Backprop["Value Backpropagation"]
        BestLeaf["Best Leaf Selection"]
        
        Root --> Selection
        Selection --> Expansion
        Expansion --> Evaluation
        Evaluation --> Backprop
        Backprop --> Selection
        
        Backprop -.-> BestLeaf
    end
    
    subgraph "Node Expansion Details"
        TopK["Select Top-K<br>Nodes by Degree"]
        RemoveNode["Remove Node<br>from Subgraph"]
        ExtractCC["Extract Largest<br>Connected Component"]
        CreateChild["Create Child<br>MCTS Node"]
        
        TopK --> RemoveNode
        RemoveNode --> ExtractCC
        ExtractCC --> CreateChild
    end
    
    Expansion --> TopK
```

Sources: [python/dgl/nn/pytorch/explain/subgraphx.py:114-260]()

## HeteroGNNExplainer, HeteroSubgraphX, and HeteroPGExplainer

DGL provides heterogeneous versions of all explainers for heterogeneous graphs:

| Homogeneous Explainer | Heterogeneous Version | Key Differences |
|-----------------------|-----------------------|-----------------|
| GNNExplainer | HeteroGNNExplainer | Handles different node and edge types |
| SubgraphX | HeteroSubgraphX | Adapted MCTS and Shapley for heterogeneous graphs |
| PGExplainer | HeteroPGExplainer | Edge distribution modeling for heterogeneous graphs |

These explainers maintain the same core functionality but adapt the algorithms to work with heterogeneous graphs that contain multiple node and edge types.

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:609-1027](), [python/dgl/nn/pytorch/explain/subgraphx.py:370-721]()

## Integration with DGL

The explanation tools are integrated into DGL's neural network modules and can be used with any GNN model implemented in DGL:

```mermaid
flowchart TD
    subgraph "DGL Framework"
        Core["Core DGL<br>(DGLGraph, operations)"]
        NNModules["Neural Network Modules"]
        ExplainTools["Explanation Tools"]
        
        Core --> NNModules
        NNModules --> ExplainTools
    end
    
    subgraph "GNN Models"
        GCN["GraphConv"]
        GAT["GATConv"]
        SAGE["SAGEConv"]
        Custom["Custom GNN<br>Models"]
    end
    
    subgraph "Explainers"
        GNNExp["GNNExplainer"]
        SubX["SubgraphX"]
        PGExp["PGExplainer"]
    end
    
    NNModules --> GCN
    NNModules --> GAT
    NNModules --> SAGE
    NNModules --> Custom
    
    ExplainTools --> GNNExp
    ExplainTools --> SubX
    ExplainTools --> PGExp
    
    GCN --> GNNExp
    GAT --> GNNExp
    SAGE --> GNNExp
    Custom --> GNNExp
    
    GCN --> SubX
    GAT --> SubX
    SAGE --> SubX
    Custom --> SubX
    
    GCN --> PGExp
    GAT --> PGExp
    SAGE --> PGExp
    Custom --> PGExp
```

Sources: [python/dgl/nn/pytorch/__init__.py:1-14](), [docs/source/api/python/nn-pytorch.rst:127-133]()

## Usage Examples

### PGExplainer for Graph Classification

```python
# 1. Define a GNN model that takes a graph and node features as input
class Model(nn.Module):
    def __init__(self, in_feats, out_feats):
        super().__init__()
        self.conv = GraphConv(in_feats, out_feats)
        self.fc = nn.Linear(out_feats, out_feats)
    
    def forward(self, g, h, embed=False, edge_weight=None):
        h = self.conv(g, h, edge_weight=edge_weight)
        if embed:
            return h
        return self.fc(dgl.mean_nodes(g, 'h'))

# 2. Initialize the explainer
explainer = PGExplainer(model, num_features=feat_size)

# 3. Train the explainer
optimizer = torch.optim.Adam(explainer.parameters(), lr=0.01)
for epoch in range(20):
    temp = init_temp * (final_temp / init_temp) ** (epoch / 20)
    loss = explainer.train_step(graph, graph_feat, temp)
    optimizer.zero_grad()
    loss.backward()
    optimizer.step()

# 4. Generate explanation
probs, edge_weights = explainer.explain_graph(graph, graph_feat, target_class=label)
```

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:328-392]()

### SubgraphX for Graph Classification

```python
# 1. Define a GNN model
class Model(nn.Module):
    def __init__(self, in_dim, n_classes, hidden_dim=128):
        super().__init__()
        self.conv1 = GraphConv(in_dim, hidden_dim)
        self.conv2 = GraphConv(hidden_dim, n_classes)
        self.pool = AvgPooling()
    
    def forward(self, g, h):
        h = F.relu(self.conv1(g, h))
        h = self.conv2(g, h)
        return self.pool(g, h)

# 2. Initialize the explainer
explainer = SubgraphX(model, num_hops=2)

# 3. Generate explanation
important_nodes = explainer.explain_graph(graph, graph_feat, target_class=label)
```

Sources: [python/dgl/nn/pytorch/explain/subgraphx.py:286-331]()

## Common Challenges and Best Practices

1. **Computation Efficiency**:
   - SubgraphX can be computationally expensive due to its MCTS and Shapley value calculations
   - PGExplainer requires training but provides faster inference after training

2. **Tuning Parameters**:
   - For SubgraphX: Adjust `num_rollouts`, `shapley_steps`, and `coef` parameters
   - For PGExplainer: Tune `coff_budget`, `coff_connect`, and temperature scheduling

3. **Interpretation Guidelines**:
   - Edge masks indicate the importance of connections between nodes
   - Important subgraphs highlight the collective influence of a group of nodes
   - Consider both node features and graph structure when interpreting explanations

Sources: [python/dgl/nn/pytorch/explain/pgexplainer.py:54-69](), [python/dgl/nn/pytorch/explain/subgraphx.py:90-101]()

## Conclusion

DGL's model explanation tools provide powerful capabilities for interpreting GNN predictions through edge importance, feature importance, and important subgraphs. These tools help users gain insights into how GNNs make predictions and can improve the trustworthiness and debuggability of graph-based machine learning models.

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/core/rgcn/README.md](examples/core/rgcn/README.md)
- [examples/core/rgcn/hetero_rgcn.py](examples/core/rgcn/hetero_rgcn.py)
- [examples/graphbolt/disk_based_feature/node_classification.py](examples/graphbolt/disk_based_feature/node_classification.py)
- [examples/graphbolt/node_classification.py](examples/graphbolt/node_classification.py)
- [examples/graphbolt/pyg/hetero/node_classification.py](examples/graphbolt/pyg/hetero/node_classification.py)
- [examples/graphbolt/pyg/labor/load_dataset.py](examples/graphbolt/pyg/labor/load_dataset.py)
- [examples/graphbolt/pyg/labor/node_classification.py](examples/graphbolt/pyg/labor/node_classification.py)
- [examples/graphbolt/pyg/multigpu/node_classification.py](examples/graphbolt/pyg/multigpu/node_classification.py)
- [examples/graphbolt/pyg/node_classification_advanced.py](examples/graphbolt/pyg/node_classification_advanced.py)
- [examples/graphbolt/rgcn/hetero_rgcn.py](examples/graphbolt/rgcn/hetero_rgcn.py)
- [examples/multigpu/graphbolt/node_classification.py](examples/multigpu/graphbolt/node_classification.py)

</details>



This page documents the key example applications provided in the DGL codebase. These examples serve as practical implementations of graph neural networks for various tasks, demonstrating how to utilize DGL's features and components in real-world scenarios. The examples showcase different frameworks (DGL Core, GraphBolt, PyTorch Geometric), hardware configurations, and graph types to help users understand how to apply graph learning to their own problems.

For information about the neural network modules used in these examples, see [Neural Network Modules](#5).

## Overview of Example Applications

DGL provides a comprehensive collection of example applications focusing primarily on node classification tasks, with implementations that demonstrate different aspects of graph learning:

- Basic node classification using various frameworks (DGL Core, GraphBolt, PyTorch Geometric)
- Multi-GPU training approaches for scaling to large graphs
- Heterogeneous graph processing for multi-type graphs
- Performance optimization techniques (disk-based features, caching strategies)

```mermaid
flowchart TD
    subgraph "Example Applications in DGL"
        NC["Node Classification Examples"]
        HG["Heterogeneous Graph Examples"]
        MG["Multi-GPU Examples"]
        PO["Performance Optimization Examples"]
    end
    
    subgraph "Frameworks"
        DGLCore["DGL Core"]
        GraphBolt["GraphBolt"]
        PyG["PyTorch Geometric"]
    end
    
    NC --> BasicGB["Basic GraphBolt\nExample"]
    NC --> PyGInt["PyG Integration\nExamples"]
    NC --> DBFS["Disk-Based\nFeature Storage"]
    
    HG --> RGCN["Relational GCN\n(R-GCN)"]
    HG --> HetPyG["Heterogeneous\nPyG Examples"]
    
    MG --> DDPGB["DDP with\nGraphBolt"]
    MG --> MPyG["Multi-GPU PyG"]
    
    PO --> DBFS
    PO --> Caching["Feature\nCaching"]
    
    BasicGB --> GraphBolt
    DBFS --> GraphBolt
    DDPGB --> GraphBolt
    RGCN --> DGLCore
    RGCN --> GraphBolt
    PyGInt --> GraphBolt
    PyGInt --> PyG
    HetPyG --> GraphBolt
    HetPyG --> PyG
    MPyG --> GraphBolt
    MPyG --> PyG
    Caching --> GraphBolt
```

Sources:
- [examples/graphbolt/node_classification.py]()
- [examples/multigpu/graphbolt/node_classification.py]()
- [examples/graphbolt/pyg/node_classification_advanced.py]()
- [examples/graphbolt/disk_based_feature/node_classification.py]()
- [examples/core/rgcn/hetero_rgcn.py]()
- [examples/graphbolt/rgcn/hetero_rgcn.py]()
- [examples/graphbolt/pyg/hetero/node_classification.py]()

## Node Classification Examples

Node classification is a fundamental task in graph learning where the goal is to predict the labels of nodes in a graph. DGL provides several implementations showcasing different approaches to node classification.

### Basic Node Classification with GraphBolt

The basic node classification example demonstrates how to use GraphBolt's efficient data loading capabilities to train a GraphSAGE model on various datasets.

```mermaid
flowchart TD
    subgraph "Basic Node Classification Pipeline"
        Load["BuiltinDataset.load()"]
        Datapipe["Create DataPipe"]
        Train["Train Loop"]
        Eval["Evaluate"]
        Infer["Layerwise Inference"]
        
        Load --> |"graph, features,\ntrain_set, valid_set"| Datapipe
        Datapipe --> |"minibatches"| Train
        Train --> |"trained model"| Eval
        Eval --> |"validated model"| Infer
    end
    
    subgraph "DataPipe Components"
        IS["ItemSampler"]
        NS["NeighborSampler"]
        FF["FeatureFetcher"]
        CT["CopyTo"]
        
        IS --> NS
        NS --> FF
        FF --> CT
    end
    
    Datapipe -.- IS
```

Sources:
- [examples/graphbolt/node_classification.py:52-165]()
- [examples/graphbolt/node_classification.py:227-252]()

Key components of this example include:

1. **Dataset Loading**: Uses `gb.BuiltinDataset` to load graph datasets like ogbn-products or ogbn-arxiv.
2. **DataLoader Creation**:
   - `ItemSampler` for mini-batch sampling
   - `sample_neighbor` for neighborhood sampling
   - `fetch_feature` for retrieving node features
3. **Model Definition**: Implements a simple GraphSAGE model with multiple layers
4. **Training Loop**: Standard PyTorch training with loss computation and backpropagation
5. **Evaluation and Inference**: Includes layerwise inference for full-graph evaluation

This example serves as a foundation for more complex applications, demonstrating the basic pattern of graph neural network training with GraphBolt.

### Multi-GPU Node Classification

For scaling to larger graphs, DGL provides examples using distributed data-parallel training (DDP) to leverage multiple GPUs.

```mermaid
flowchart TD
    subgraph "Multi-GPU Node Classification"
        Init["Initialize Process Group"]
        DSMod["Create Distributed Model"]
        DGDL["Create Distributed DataLoader"]
        DTrain["Distributed Training"]
        Sync["Synchronize Results"]
        
        Init --> DSMod
        Init --> DGDL
        DSMod --> DTrain
        DGDL --> DTrain
        DTrain --> Sync
    end
    
    subgraph "DDP Components"
        DIS["DistributedItemSampler"]
        JCM["Join Context Manager"]
        DDPMod["DistributedDataParallel"]
        WR["weighted_reduce()"]
        
        DIS --> JCM
        DDPMod --> WR
    end
    
    DGDL -.- DIS
    DTrain -.- JCM
    DSMod -.- DDPMod
    Sync -.- WR
```

Sources:
- [examples/multigpu/graphbolt/node_classification.py:86-148]()
- [examples/multigpu/graphbolt/node_classification.py:153-167]()
- [examples/multigpu/graphbolt/node_classification.py:275-338]()

The multi-GPU example extends the basic node classification to distributed settings:

1. **Process Initialization**: Uses `torch.distributed` to initialize multi-GPU processing
2. **Distributed Data Loading**:
   - Replaces `ItemSampler` with `DistributedItemSampler` to distribute data across GPUs
   - Handles the "uneven inputs" problem using either `drop_uneven_inputs` or Join Context Manager
3. **Model Distribution**: Wraps the model with `DistributedDataParallel`
4. **Result Aggregation**: Uses `weighted_reduce` to collect and aggregate results from all GPUs

This approach enables efficient scaling to large graphs by distributing both computation and memory requirements across multiple GPUs.

### PyTorch Geometric Integration

DGL provides examples that demonstrate integration with PyTorch Geometric (PyG), showcasing interoperability between the frameworks.

```mermaid
flowchart TD
    subgraph "DGL and PyG Integration"
        GB["GraphBolt"]
        PyG["PyTorch Geometric"]
        
        GB --> |"Efficient Data Loading"| DL["DataLoader"]
        DL --> |"sampled_subgraphs"| Convert["to_pyg()"]
        Convert --> |"edge_index, size"| PyGLayer["PyG Layers\n(SAGEConv)"]
        PyGLayer --> |"node embeddings"| Output["Output Predictions"]
    end
    
    subgraph "Integration Functions"
        ToPyG["SubgraphImpl.to_pyg()"]
        SAGE["SAGEConv (PyG)"]
        
        ToPyG --> SAGE
    end
    
    Convert -.- ToPyG
    PyGLayer -.- SAGE
```

Sources:
- [examples/graphbolt/pyg/node_classification_advanced.py:97-111]()
- [examples/graphbolt/pyg/labor/node_classification.py:56-66]()

This integration allows users to:

1. **Leverage GraphBolt's Efficiency**: Use GraphBolt's optimized data loading and sampling capabilities
2. **Utilize PyG's GNN Implementations**: Apply PyG's diverse GNN layer implementations
3. **Convert Between Formats**: Transform GraphBolt sampled subgraphs to PyG format using the `to_pyg()` method
4. **Combine Best Practices**: Incorporate techniques from both frameworks

The example demonstrates a hybrid approach where GraphBolt handles the data management aspects, and PyG provides the GNN layers and training components.

### Disk-Based Feature Storage

For very large graphs where node features cannot fit in memory, DGL provides examples using disk-based feature storage.

```mermaid
flowchart TD
    subgraph "Disk-Based Feature Example"
        Dataset["Load Dataset with\nDisk-Based Features"]
        CPUCache["CPU Feature Cache"]
        GPUCache["GPU Feature Cache"]
        Sampler["Neighbor Sampling"]
        FFetch["Feature Fetching"]
        Train["Training Loop"]
        
        Dataset --> |"graph structure"| Sampler
        Dataset --> |"feature pointers"| CPUCache
        CPUCache --> |"cached features"| GPUCache
        Sampler --> |"node IDs"| FFetch
        GPUCache --> |"features"| FFetch
        FFetch --> Train
    end
    
    subgraph "Cache Components"
        DBF["DiskBasedFeature"]
        CPUCF["cpu_cached_feature()"]
        GPUCF["gpu_cached_feature()"]
        
        DBF --> CPUCF
        CPUCF --> GPUCF
    end
    
    Dataset -.- DBF
    CPUCache -.- CPUCF
    GPUCache -.- GPUCF
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:415-428]()
- [examples/graphbolt/disk_based_feature/node_classification.py:459-486]()
- [examples/graphbolt/pyg/labor/node_classification.py:480-501]()

Key components of disk-based feature processing:

1. **Feature Configuration**: Modifies the dataset's YAML metadata to set `in_memory: False`
2. **CPU Cache Layer**:
   - Implements cache replacement policies (LRU, FIFO, etc.)
   - Reduces disk I/O by caching frequently accessed features
3. **GPU Cache Layer**:
   - Further caches features on GPU for faster access
   - Monitors cache miss rates for performance tuning
4. **Asynchronous Processing**: Enables overlapping compute and I/O operations

This approach allows processing graphs with features that would otherwise exceed available RAM, making it possible to work with extremely large datasets.

## Heterogeneous Graph Applications

Heterogeneous graphs contain multiple types of nodes and edges, representing complex real-world relationships. DGL provides examples specifically designed for such graphs.

### Relational GCN (R-GCN) for Heterogeneous Graphs

R-GCN extends graph convolutional networks to heterogeneous graphs by using relation-specific transformations.

```mermaid
flowchart TD
    subgraph "R-GCN Architecture"
        Input["Input Features"]
        RelLayer1["RelGraphConvLayer 1"]
        RelLayer2["RelGraphConvLayer 2"]
        Output["Output (Node Classes)"]
        
        Input --> RelLayer1
        RelLayer1 --> RelLayer2
        RelLayer2 --> Output
    end
    
    subgraph "RelGraphConvLayer Components"
        HetConv["HeteroGraphConv"]
        RelW["Relation-specific\nWeights"]
        LoopW["Loop Weights\n(by node type)"]
        Conv["Message Passing\nAggregation"]
        
        RelW --> HetConv
        HetConv --> Conv
        Conv --> LoopW
    end
    
    RelLayer1 -.- HetConv
```

Sources:
- [examples/core/rgcn/hetero_rgcn.py:181-308]()
- [examples/graphbolt/rgcn/hetero_rgcn.py:230-356]()

The R-GCN implementation includes:

1. **Relation-Specific Transformations**: Separate weight matrices for each edge type
2. **Node Type-Specific Processing**: Distinct transformation for each node type
3. **Message Aggregation**: Collects and combines messages from all neighbor types
4. **Loop Weight Application**: Additional transformation for self-connections
5. **Heterogeneous Embeddings**: Support for generating embeddings for different node types

Both the core DGL implementation and the GraphBolt implementation are provided, with GraphBolt offering enhanced data loading capabilities for large heterogeneous graphs.

### PyG-Based Heterogeneous Graph Processing

DGL also provides examples integrating PyTorch Geometric with heterogeneous graph processing.

```mermaid
flowchart TD
    subgraph "Heterogeneous PyG Example"
        HGraph["Heterogeneous Graph"]
        HF["Heterogeneous\nFeatures"]
        HSAM["Heterogeneous\nSampling"]
        RCONV["RelGraphConvLayer\nPyG Implementation"]
        ETY["Entity Classification"]
        
        HGraph --> HSAM
        HF --> |"node type\nfeatures"| RCONV
        HSAM --> |"sampled_subgraphs"| RCONV
        RCONV --> ETY
    end
    
    subgraph "PyG Components"
        SC["SimpleConv"]
        ETYPE["Edge Types\nProcessing"]
        NTYPE["Node Types\nProcessing"]
        
        ETYPE --> SC
        SC --> NTYPE
    end
    
    RCONV -.- SC
```

Sources:
- [examples/graphbolt/pyg/hetero/node_classification.py:81-159]()
- [examples/graphbolt/pyg/hetero/node_classification.py:162-182]()

Key components of the PyG-based heterogeneous implementation:

1. **Simplified Convolution**: Uses PyG's `SimpleConv` for message passing
2. **Edge Type Processing**: Handles different edge types with separate convolutions
3. **Node Feature Management**: Organizes features by node type
4. **Type Conversion**: Transforms between DGL/GraphBolt and PyG formats
5. **Entity Classification**: Model for predicting node classes in heterogeneous graphs

This approach leverages PyG's efficient implementations while benefiting from GraphBolt's data handling capabilities for heterogeneous graphs.

## Performance Considerations and Benchmarks

The example applications incorporate various optimizations to enhance performance:

### Feature Caching Strategies

```mermaid
flowchart TD
    subgraph "Feature Caching Hierarchy"
        Disk["Disk Storage"]
        CPUC["CPU Cache"]
        GPUC["GPU Cache"]
        Compute["Computation"]
        
        Disk --> |"slow:\ndisk read"| CPUC
        CPUC --> |"medium:\nPCIe transfer"| GPUC
        GPUC --> |"fast:\nGPU memory access"| Compute
    end
    
    subgraph "Cache Policies"
        LRU["LRU Policy"]
        FIFO["FIFO Policy"]
        S3["S3-FIFO Policy"]
        SIEVE["Sieve Policy"]
        CLOCK["Clock Policy"]
        
        LRU --> CPUC
        FIFO --> CPUC
        S3 --> CPUC
        SIEVE --> CPUC
        CLOCK --> CPUC
    end
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:459-486]()
- [examples/graphbolt/pyg/labor/node_classification.py:480-501]()

The examples demonstrate several feature caching strategies:

| Strategy | Description | Implementation |
|----------|-------------|----------------|
| CPU Feature Caching | Caches features in RAM using configurable replacement policies | `gb.cpu_cached_feature()` |
| GPU Feature Caching | Further caches features in GPU memory for faster access | `gb.gpu_cached_feature()` |
| Replacement Policies | Various algorithms for deciding which features to keep in cache | `s3-fifo`, `lru`, `clock`, `sieve` |
| Memory Pinning | Pins memory to enable asynchronous data transfer | `pin_memory_()` |
| Overlapped Execution | Fetches data while performing computation | `overlap_fetch=True` |

### Sampling Optimizations

```mermaid
flowchart TD
    subgraph "Sampling Optimizations"
        LS["Layer-wise\nSampling"]
        LD["Layer\nDependency"]
        BD["Batch\nDependency"]
        CM["Cooperative\nMinibatching"]
        GC["GPU Graph\nCaching"]
        
        LS --> |"reduces\nsampling overhead"| Performance["Performance\nImprovement"]
        LD --> |"reduces feature\naccess count"| Performance
        BD --> |"improves temporal\nlocality"| Performance
        CM --> |"enables\nbetter parallelism"| Performance
        GC --> |"accelerates\nneighbor access"| Performance
    end
```

Sources:
- [examples/graphbolt/disk_based_feature/node_classification.py:102-116]()
- [examples/graphbolt/pyg/labor/node_classification.py:129-136]()
- [examples/graphbolt/pyg/multigpu/node_classification.py:157-176]()

The examples showcase several sampling optimizations:

| Optimization | Description | Parameter |
|--------------|-------------|-----------|
| Layer Dependency | Correlates neighborhoods across layers to reduce unique node count | `layer_dependency=True` |
| Batch Dependency | Correlates neighborhoods across minibatches for better locality | `batch_dependency=n` |
| Cooperative Minibatching | Enables better parallelism across batch processing | `cooperative=True` |
| GPU Graph Caching | Caches frequently accessed neighborhoods on GPU | `num_gpu_cached_edges`, `gpu_cache_threshold` |
| Asynchronous Processing | Overlaps data movement and computation | `asynchronous=True` |

### Supported Datasets

The examples work with a variety of graph datasets:

| Dataset Type | Examples | Description |
|--------------|----------|-------------|
| OGB Node Property Prediction | ogbn-arxiv, ogbn-products, ogbn-papers100M | Academic citation and product networks |
| OGB Large-Scale Challenge | ogb-lsc-mag240m | Massive academic graph with 240M nodes |
| Inductive Graph Benchmark | igb-hom-tiny/small/medium/large | Homogeneous benchmark graphs of various sizes |
| Heterogeneous Graphs | ogbn-mag, igb-het-tiny/small/medium | Multi-type graphs for heterogeneous graph learning |
| Social Networks | reddit, flickr | User interaction networks |
| Review Networks | yelp | Business review graph |

## Getting Started with Examples

To run any of the example applications, follow these general steps:

1. Ensure DGL and its dependencies are properly installed
2. Navigate to the example directory
3. Run the example script with appropriate arguments

For example, to run the basic node classification example:

```bash
python examples/graphbolt/node_classification.py --dataset ogbn-products --mode pinned-cuda
```

Most examples support common command-line arguments:

| Argument | Description | Example Values |
|----------|-------------|----------------|
| `--dataset` | Dataset to use | ogbn-products, ogbn-arxiv |
| `--mode` | Storage and compute device configuration | cpu-cpu, pinned-cuda, cuda-cuda |
| `--fanout` | Neighbor sampling fan-out parameters | 10,10,10 |
| `--batch-size` | Mini-batch size | 1024, 4096 |
| `--lr` | Learning rate | 0.001, 0.003 |
| `--epochs` | Number of training epochs | 10, 100 |

Detailed documentation for each example is available in the code comments and README files within the respective example directories.

---

# Page: Build System & Development

# Build System & Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [Jenkinsfile](Jenkinsfile)
- [cmake/modules/CUDA.cmake](cmake/modules/CUDA.cmake)
- [cmake/util/FindCUDA.cmake](cmake/util/FindCUDA.cmake)
- [cmake/util/Util.cmake](cmake/util/Util.cmake)
- [docker/Dockerfile.ci_gpu](docker/Dockerfile.ci_gpu)
- [docker/install/conda_env/mxnet_cpu.yml](docker/install/conda_env/mxnet_cpu.yml)
- [docker/install/conda_env/mxnet_gpu.yml](docker/install/conda_env/mxnet_gpu.yml)
- [docker/install/conda_env/tensorflow_cpu.yml](docker/install/conda_env/tensorflow_cpu.yml)
- [docker/install/conda_env/tensorflow_gpu.yml](docker/install/conda_env/tensorflow_gpu.yml)
- [docker/install/conda_env/torch_cpu.yml](docker/install/conda_env/torch_cpu.yml)
- [docker/install/conda_env/torch_cpu_pip.txt](docker/install/conda_env/torch_cpu_pip.txt)
- [docker/install/conda_env/torch_gpu.yml](docker/install/conda_env/torch_gpu.yml)
- [docker/install/conda_env/torch_gpu_pip.txt](docker/install/conda_env/torch_gpu_pip.txt)
- [graphbolt/CMakeLists.txt](graphbolt/CMakeLists.txt)
- [graphbolt/build.sh](graphbolt/build.sh)
- [graphbolt/include/graphbolt/async.h](graphbolt/include/graphbolt/async.h)
- [graphbolt/src/cnumpy.cc](graphbolt/src/cnumpy.cc)
- [graphbolt/src/cnumpy.h](graphbolt/src/cnumpy.h)
- [graphbolt/src/io_uring.cc](graphbolt/src/io_uring.cc)
- [graphbolt/src/io_uring.h](graphbolt/src/io_uring.h)
- [script/build_dgl.sh](script/build_dgl.sh)
- [src/array/check.h](src/array/check.h)
- [src/random/random.cc](src/random/random.cc)
- [src/runtime/cuda/cuda_common.h](src/runtime/cuda/cuda_common.h)
- [tests/README.md](tests/README.md)
- [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py)
- [tests/scripts/build_dgl.bat](tests/scripts/build_dgl.bat)
- [tests/scripts/build_dgl.sh](tests/scripts/build_dgl.sh)

</details>



This document provides a comprehensive overview of the DGL (Deep Graph Library) build system and development workflow. It covers how to build DGL from source, customize builds with various options, and understand the CI/CD infrastructure.

## Overview of the Build System

DGL uses CMake as its primary build system, with support for multiple platforms (Linux, macOS, Windows) and backends (PyTorch, MXNet, TensorFlow). The build system handles the compilation of core C++ components, CUDA extensions (when enabled), and various submodules including GraphBolt and the sparse library.

```mermaid
flowchart TD
    subgraph "DGL Build System"
        CMake["CMake Configuration"]
        BuildScripts["Build Scripts\nbuild_dgl.sh/bat"]
        
        subgraph "Components"
            CoreDGL["Core DGL Library\nlibdgl.so/dgl.dll"]
            TensorAdapters["Tensor Adapters\nPyTorch/MXNet/TF"]
            DGLSparse["DGL Sparse Library"]
            GraphBolt["GraphBolt Library"]
            Tests["Unit Tests"]
        end
        
        CMake --> CoreDGL
        CMake --> TensorAdapters
        CMake --> DGLSparse
        CMake --> GraphBolt
        CMake --> Tests
        
        BuildScripts --> CMake
    end
    
    subgraph "Backends"
        PyTorch["PyTorch"]
        MXNet["MXNet"]
        TensorFlow["TensorFlow"]
    end
    
    TensorAdapters --> PyTorch
    TensorAdapters --> MXNet
    TensorAdapters --> TensorFlow
    
    subgraph "Options"
        CUDA["CUDA Support"]
        CPU["CPU Only"]
        BuildTypes["Build Types\ndev/dogfood/release"]
        FeatureFlags["Feature Flags"]
    end
    
    CMake --> CUDA
    CMake --> CPU
    CMake --> BuildTypes
    CMake --> FeatureFlags
```

Sources: [CMakeLists.txt:1-551](), [script/build_dgl.sh:1-93](), [tests/scripts/build_dgl.sh:1-63](), [tests/scripts/build_dgl.bat:1-34]()

## Build Types and Feature Flags

DGL supports three build types with different optimization levels and features:

| Build Type | Description | Optimization | Use Case |
|------------|-------------|--------------|----------|
| dev        | Development build with debug symbols | -O0 -g3 -ggdb (gcc/clang)<br>/Od (MSVC) | Local development, debugging |
| dogfood    | Intermediate build for testing | -O2 -DNDEBUG (gcc/clang)<br>/O2 /DNDEBUG (MSVC) | Regression testing, benchmarking |
| release    | Optimized release build | -O2 -DNDEBUG (gcc/clang)<br>/O2 /DNDEBUG (MSVC) | Production deployment |

Feature flags can be selectively enabled based on the build type:

```mermaid
flowchart LR
    BuildType["Build Type"]
    
    subgraph "Feature Flags"
        BuildSparse["BUILD_SPARSE\nDGL sparse library"]
        BuildTorch["BUILD_TORCH\nPyTorch plugin"]
        UseEpoll["USE_EPOLL\nUse epoll for socket communicator"]
        UseLibxsmm["USE_LIBXSMM\nLIBXSMM library optimization"]
        UseOpenMP["USE_OPENMP\nOpenMP support"]
        BuildGraphbolt["BUILD_GRAPHBOLT\nGraphBolt library"]
        BuildCppTest["BUILD_CPP_TEST\nC++ unit tests"]
        LibcxxParallel["LIBCXX_ENABLE_PARALLEL_ALGORITHMS\nParallel algorithms library"]
        RebuildLibxsmm["REBUILD_LIBXSMM\nClean LIBXSMM build cache"]
        UseHdfs["USE_HDFS\nHDFS support"]
        UseS3["USE_S3\nS3 support"]
    end
    
    BuildType -->|"dev"| BuildCppTest
    BuildType -->|"all"| BuildSparse
    BuildType -->|"all"| BuildTorch
    BuildType -->|"all"| UseEpoll
    BuildType -->|"all"| UseLibxsmm
    BuildType -->|"all"| UseOpenMP
    BuildType -->|"all"| BuildGraphbolt
    BuildType -->|"none"| LibcxxParallel
    BuildType -->|"none"| RebuildLibxsmm
    BuildType -->|"none"| UseHdfs
    BuildType -->|"none"| UseS3
```

Sources: [CMakeLists.txt:19-126](), [cmake/util/Util.cmake:1-69]()

## Build Dependencies

DGL depends on several external libraries, some of which are included as git submodules:

```mermaid
flowchart TD
    DGL["DGL Core"]
    
    subgraph "Required Dependencies"
        dlpack["dlpack\nTensor specifications"]
        dmlc["dmlc-core\nCore utilities"]
        TSLRobin["tsl_robin_map\nHash map implementation"]
        PCG["pcg\nRandom number generator"]
    end
    
    subgraph "Optional Dependencies"
        CUDA["CUDA\nFor GPU support"]
        METIS["METIS\nGraph partitioning"]
        GKlib["GKlib\nGeneral utilities"]
        Nanoflann["nanoflann\nkNN search"]
        LibXSMM["libxsmm\nMatrix multiplication optimization"]
        GoogleTest["googletest\nFor C++ unit tests"]
        HugeCTR["HugeCTR\nGPU embedding cache"]
        CCCL["CCCL\nCUDA C++ Core Libraries"]
        liburing["liburing\nLinux io_uring interface"]
        cuCollections["cuCollections\nGPU data structures"]
        Taskflow["taskflow\nParallel task programming"]
    end
    
    DGL --> dlpack
    DGL --> dmlc
    DGL --> TSLRobin
    DGL --> PCG
    
    DGL -.->|"if USE_CUDA=ON"| CUDA
    DGL -.->|"if NOT EXTERNAL_METIS_PATH"| METIS
    METIS -.-> GKlib
    DGL -.->|"if NOT EXTERNAL_NANOFLANN_PATH"| Nanoflann
    DGL -.->|"if USE_LIBXSMM=ON"| LibXSMM
    DGL -.->|"if BUILD_CPP_TEST=ON"| GoogleTest
    DGL -.->|"if USE_CUDA=ON"| HugeCTR
    DGL -.->|"if USE_CUDA=ON"| CCCL
    
    subgraph "GraphBolt Dependencies"
        GB_CUDA["CUDA Support"]
        GB_OpenMP["OpenMP\nParallel processing"]
        GB_liburing["liburing\nFast I/O operations"]
        GB_Taskflow["taskflow\nParallel task scheduling"]
    end
    
    GraphBolt["GraphBolt"] -.->|"if USE_CUDA=ON"| GB_CUDA
    GraphBolt -.->|"if USE_OPENMP=ON"| GB_OpenMP
    GraphBolt -.->|"if USE_LIBURING=ON"| GB_liburing
    GraphBolt -.->|"if BUILD_WITH_TASKFLOW=ON"| GB_Taskflow
```

Sources: [.gitmodules:1-40](), [CMakeLists.txt:261-389](), [graphbolt/CMakeLists.txt:1-167]()

## Building DGL from Source

### Prerequisites

- C++ compiler with C++17 support
- CMake >= 3.18
- Git
- For GPU support: CUDA Toolkit
- Python and backend frameworks (PyTorch, MXNet, or TensorFlow)

### Using the Build Scripts

DGL provides helper scripts to simplify the build process:

**Linux/macOS**:
```bash
# CPU-only build
bash script/build_dgl.sh -c

# GPU build
bash script/build_dgl.sh -g

# Clean build with custom CMake options
bash script/build_dgl.sh -c -r -e '-DBUILD_TORCH=ON -DUSE_OPENMP=OFF'

# Specify build type
bash script/build_dgl.sh -c -t release
```

**Windows**:
```batch
call "C:\Program Files (x86)\Microsoft Visual Studio\2019\BuildTools\VC\Auxiliary\Build\vcvars64.bat"
cmake -DCMAKE_CXX_FLAGS="/DDGL_EXPORTS" -DCMAKE_CONFIGURATION_TYPES="Release" .. -G "Visual Studio 16 2019"
msbuild dgl.sln /m /nr:false
```

```mermaid
flowchart TD
    Start["Start Build"]
    
    subgraph "Linux/macOS"
        L_Script["script/build_dgl.sh"]
        L_Options{"Options"}
        L_Clean["Remove build files\nrm -rf build"]
        L_BuildDir["Create build directory\nmkdir -p build"]
        L_CMake["Configure with CMake\ncmake -DUSE_CUDA=...]
        L_Make["Build\nmake -j"]
    end
    
    subgraph "Windows"
        W_Script["tests/scripts/build_dgl.bat"]
        W_MSVC["Configure MSVC\nvcvars64.bat"]
        W_CMake["Configure with CMake\ncmake -G 'Visual Studio 16 2019'..."]
        W_MSBuild["Build\nmsbuild dgl.sln"]
    end
    
    Start --> L_Script
    Start --> W_Script
    
    L_Script --> L_Options
    L_Options -->|"-r (remove)"| L_Clean
    L_Options -->|"-c/-g (CPU/GPU)"| L_BuildDir
    L_Clean --> L_BuildDir
    L_BuildDir --> L_CMake
    L_CMake --> L_Make
    
    W_Script --> W_MSVC
    W_MSVC --> W_CMake
    W_CMake --> W_MSBuild
```

Sources: [script/build_dgl.sh:1-93](), [tests/scripts/build_dgl.sh:1-63](), [tests/scripts/build_dgl.bat:1-34]()

### Building GraphBolt

GraphBolt is built as part of the main DGL build process, but has its own CMake configuration:

```bash
# Building GraphBolt from the main DGL build
cmake -DBUILD_GRAPHBOLT=ON ..
make -j

# Building GraphBolt directly
cd graphbolt
mkdir -p build
cd build
cmake -DUSE_CUDA=ON ..
make -j
```

GraphBolt has several optional features:
- CUDA support for GPU acceleration
- OpenMP for parallel CPU computation
- liburing for efficient I/O operations (Linux only)
- Taskflow for parallel task execution

Sources: [graphbolt/CMakeLists.txt:1-167](), [graphbolt/build.sh:1-49]()

## CUDA Configuration

When building with CUDA support (`USE_CUDA=ON`), DGL configures target architectures based on the `CUDA_ARCH_NAME` parameter:

```mermaid
flowchart TD
    CudaSupport["USE_CUDA=ON\nEnables CUDA support"]
    
    subgraph "Architecture Selection"
        ArchAuto["Auto\nDetect installed GPUs"]
        ArchAll["All\nBuild for all known architectures"]
        ArchManual["Manual\nSpecify architectures explicitly"]
        ArchKepler["Kepler\nsm_35"]
        ArchMaxwell["Maxwell\nsm_50"]
        ArchPascal["Pascal\nsm_60"]
        ArchVolta["Volta\nsm_70"]
        ArchTuring["Turing\nsm_75"]
        ArchAmpere["Ampere\nsm_80"]
        ArchAda["Ada\nsm_89"]
        ArchHopper["Hopper\nsm_90"]
    end
    
    CudaSupport --> ArchAuto
    CudaSupport --> ArchAll
    CudaSupport --> ArchManual
    CudaSupport --> ArchKepler
    CudaSupport --> ArchMaxwell
    CudaSupport --> ArchPascal
    CudaSupport --> ArchVolta
    CudaSupport --> ArchTuring
    CudaSupport --> ArchAmpere
    CudaSupport --> ArchAda
    CudaSupport --> ArchHopper
    
    subgraph "CUDA Components"
        CoreCUDA["Core CUDA Operations\nsrc/array/cuda, src/runtime/cuda"]
        GraphBoltCUDA["GraphBolt CUDA\ngraphbolt/src/cuda"]
        GPUCache["HugeCTR GPU Cache\nthird_party/HugeCTR/gpu_cache"]
    end
    
    CudaSupport --> CoreCUDA
    CudaSupport --> GraphBoltCUDA
    CudaSupport --> GPUCache
```

Sources: [CMakeLists.txt:139-147](), [cmake/modules/CUDA.cmake:1-252]()

## Continuous Integration

DGL uses Jenkins for CI/CD with a multi-stage pipeline for testing across different platforms and backend frameworks:

```mermaid
flowchart TD
    PR["Pull Request"]
    
    subgraph "Jenkins Pipeline"
        Auth["Authentication\nVerify contributor"]
        Regression["Regression Test\nFor benchmarking (Admins only)"]
        LintCheck["Lint Check\nCode style verification"]
        
        subgraph "Build Stage"
            CPUBuild["CPU Build\nLinux"]
            GPUBuild["GPU Build\nLinux"]
            CUGraphBuild["PyTorch Cugraph GPU Build\nWith Rapids"]
            Win64Build["CPU Build\nWindows"]
        end
        
        subgraph "Test Stage"
            CPPTestCPU["C++ CPU Tests"]
            CPPTestGPU["C++ GPU Tests"]
            CPPTestWin["C++ CPU Tests\nWindows"]
            
            TorchCPU["PyTorch CPU Tests"]
            TorchGPU["PyTorch GPU Tests"]
            TorchWin["PyTorch CPU Tests\nWindows"]
            
            TensorflowCPU["Tensorflow CPU Tests"]
            TensorflowGPU["Tensorflow GPU Tests"]
            
            Distributed["Distributed Tests"]
            CUGraphTests["Cugraph GPU Tests"]
            DGLGo["DGL-Go Tests"]
        end
    end
    
    PR --> Auth
    Auth --> Regression
    Auth --> LintCheck
    
    LintCheck --> CPUBuild
    LintCheck --> GPUBuild
    LintCheck --> CUGraphBuild
    LintCheck --> Win64Build
    
    CPUBuild --> CPPTestCPU
    CPUBuild --> TorchCPU
    CPUBuild --> TensorflowCPU
    CPUBuild --> Distributed
    CPUBuild --> DGLGo
    
    GPUBuild --> CPPTestGPU
    GPUBuild --> TorchGPU
    GPUBuild --> TensorflowGPU
    
    CUGraphBuild --> CUGraphTests
    
    Win64Build --> CPPTestWin
    Win64Build --> TorchWin
```

The CI infrastructure uses Docker containers for Linux environments and specialized Jenkins nodes for different platforms:

| Node Type | Purpose | Instance Type | Executors per Node |
|-----------|---------|---------------|-------------------|
| linux-benchmark-node | Authentication and lint check | m5.2xlarge (8 vCPUs, 32 GB) | 6 |
| dgl-ci-linux-cpu | Linux CPU build and test | m6i.24xlarge (96 vCPUs, 384 GB) | 6 |
| dgl-ci-linux-gpu | Linux GPU build and test | g4dn.4xlarge (16 vCPUs, 64 GB, 1 GPU) | 1 |
| dgl-ci-windows-cpu | Windows CPU build and test | m6i.8xlarge (32 vCPUs, 128 GB) | 2 |

Sources: [Jenkinsfile:1-680]()

### Docker Environments

The CI system uses specialized Docker images for different test environments:

- `dgllib/dgl-ci-lint`: For linting and code style checks
- `dgllib/dgl-ci-cpu`: For CPU builds and tests
- `dgllib/dgl-ci-gpu`: For GPU builds and tests
- `rapidsai/cugraph_stable_torch-cuda`: For Cugraph integration tests

These Docker environments include the necessary dependencies for different backends:

| Backend | Environment | Python | Key Packages |
|---------|-------------|--------|-------------|
| PyTorch | pytorch-ci | 3.10 | torch==2.3.0, networkx, numpy, scipy |
| MXNet | mxnet-ci | 3.7.0 | mxnet==1.6.0 (CPU) / mxnet-cu101==1.7.0 (GPU) |
| TensorFlow | tensorflow-ci | 3.7.0 | tensorflow==2.3.0 |

Sources: [docker/install/conda_env/torch_cpu.yml:1-7](), [docker/install/conda_env/torch_gpu.yml:1-7](), [docker/install/conda_env/torch_cpu_pip.txt:1-25](), [docker/install/conda_env/torch_gpu_pip.txt:1-23](), [docker/install/conda_env/mxnet_cpu.yml:1-23](), [docker/install/conda_env/mxnet_gpu.yml:1-23](), [docker/install/conda_env/tensorflow_cpu.yml:1-23](), [docker/install/conda_env/tensorflow_gpu.yml:1-23](), [docker/Dockerfile.ci_gpu:1-39]()

## Development Workflow

The development workflow follows these general steps:

1. **Code Changes**: Implement features or fix bugs
2. **Testing**: Run unit tests and examples
3. **Code Review**: Submit a pull request for review
4. **CI Verification**: Automated tests via Jenkins
5. **Merge**: Changes are merged after approval

```mermaid
flowchart LR
    Developer["Developer"]
    DGLRepo["DGL Repository"]
    
    subgraph "Development Process"
        Fork["Fork Repository"]
        Clone["Clone Repository"]
        Branch["Create Branch"]
        Code["Write Code"]
        Test["Run Local Tests"]
        PR["Create Pull Request"]
        Review["Code Review"]
        CI["CI Tests"]
        Merge["Merge to Master"]
    end
    
    Developer -->|"1. Fork"| Fork
    Fork -->|"2. Clone"| Clone
    Clone -->|"3. Branch"| Branch
    Branch -->|"4. Code"| Code
    Code -->|"5. Test"| Test
    Test -->|"6. Push"| PR
    PR -->|"7. Review"| Review
    PR -->|"8. CI"| CI
    Review -->|"9. Approved"| Merge
    CI -->|"Tests Pass"| Merge
    Merge -->|"Update"| DGLRepo
```

### Testing

DGL provides several testing mechanisms:

1. **C++ Unit Tests**: Built when `BUILD_CPP_TEST=ON` (default in dev builds)
   ```bash
   # Build and run C++ tests
   bash script/build_dgl.sh -c -r
   ./runUnitTests
   ```

2. **Python Unit Tests**: Tests for different backends and components
   ```bash
   # Run all Python tests
   pytest tests/
   
   # Run backend-specific tests
   DGLBACKEND=pytorch pytest tests/pytorch/
   ```

3. **Example Tests**: Verify examples are working correctly
   ```bash
   # Run example tests
   bash tests/scripts/task_example_test.sh cpu
   ```

Sources: [tests/README.md:1-27](), [tests/scripts/task_cpp_unit_test.sh](), [tests/scripts/task_unit_test.sh]()

## Special Features

### GraphBolt I/O Performance

GraphBolt includes specialized I/O operations for high-performance graph data loading, particularly for disk-based feature stores:

```mermaid
flowchart TD
    subgraph "GraphBolt I/O System"
        DiskFeature["DiskBasedFeature\nOn-disk feature storage"]
        OnDiskNpy["OnDiskNpyArray\nNumPy file access"]
        IOUring["io_uring API\nEfficient Linux I/O"]
        AsyncOps["Async Operations\nParallel processing"]
    end
    
    DiskFeature --> OnDiskNpy
    OnDiskNpy --> IOUring
    OnDiskNpy --> AsyncOps
    
    subgraph "Performance Features"
        DirectIO["Direct I/O\nBypass kernel buffers"]
        ParallelReads["Parallel Reads\nMulti-threaded access"]
        AsyncReads["Asynchronous Reads\nNon-blocking operations"]
        PinnedMemory["Pinned Memory\nEfficient CPU-GPU transfers"]
    end
    
    IOUring --> DirectIO
    IOUring --> ParallelReads
    IOUring --> AsyncReads
    AsyncOps --> PinnedMemory
```

Sources: [graphbolt/src/cnumpy.h:1-229](), [graphbolt/src/cnumpy.cc:1-321](), [graphbolt/src/io_uring.h:1-43](), [graphbolt/src/io_uring.cc:1-83](), [graphbolt/include/graphbolt/async.h:1-346](), [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py:1-193]()

## Conclusion

The DGL build system provides a flexible framework for building and customizing the library for different environments and use cases. The CMake-based system, combined with helper scripts, simplifies the process of building from source with various options. The CI infrastructure ensures code quality through automated testing across multiple platforms and backends.

For more detailed information about specific components, refer to:
- [Building DGL from Source](#7.1) for detailed instructions on compiling DGL
- [Continuous Integration](#7.2) for details on the CI/CD pipeline

---

# Page: Building DGL from Source

# Building DGL from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [CMakeLists.txt](CMakeLists.txt)
- [NEWS.md](NEWS.md)
- [cmake/modules/CUDA.cmake](cmake/modules/CUDA.cmake)
- [cmake/util/FindCUDA.cmake](cmake/util/FindCUDA.cmake)
- [conda/dgl/README.md](conda/dgl/README.md)
- [conda/dgl/bld.bat](conda/dgl/bld.bat)
- [conda/dgl/build.sh](conda/dgl/build.sh)
- [conda/dgl/conda_build_config.yaml](conda/dgl/conda_build_config.yaml)
- [conda/dgl/meta.yaml](conda/dgl/meta.yaml)
- [conda/dgl/run_test.bat](conda/dgl/run_test.bat)
- [conda/dgl/run_test.sh](conda/dgl/run_test.sh)
- [dgl_sparse/build.bat](dgl_sparse/build.bat)
- [graphbolt/CMakeLists.txt](graphbolt/CMakeLists.txt)
- [graphbolt/build.sh](graphbolt/build.sh)
- [graphbolt/include/graphbolt/async.h](graphbolt/include/graphbolt/async.h)
- [graphbolt/src/cnumpy.cc](graphbolt/src/cnumpy.cc)
- [graphbolt/src/cnumpy.h](graphbolt/src/cnumpy.h)
- [graphbolt/src/io_uring.cc](graphbolt/src/io_uring.cc)
- [graphbolt/src/io_uring.h](graphbolt/src/io_uring.h)
- [include/dgl/runtime/c_runtime_api.h](include/dgl/runtime/c_runtime_api.h)
- [python/dgl/_ffi/libinfo.py](python/dgl/_ffi/libinfo.py)
- [python/setup.py](python/setup.py)
- [python/update_version.py](python/update_version.py)
- [script/create_dev_conda_env.sh](script/create_dev_conda_env.sh)
- [script/dgl_dev.yml.template](script/dgl_dev.yml.template)
- [src/array/check.h](src/array/check.h)
- [src/random/random.cc](src/random/random.cc)
- [src/runtime/cuda/cuda_common.h](src/runtime/cuda/cuda_common.h)
- [tests/lint/pylintrc](tests/lint/pylintrc)
- [tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py](tests/python/pytorch/graphbolt/impl/test_disk_based_feature_store.py)

</details>



This page provides detailed instructions for building the Deep Graph Library (DGL) from source code. Building from source is necessary if you need to modify DGL itself, want the latest development features, or need to customize build options for specific hardware or dependencies.

## Prerequisites

Before building DGL from source, ensure you have the following prerequisites installed:

| Requirement | Minimum Version | Notes |
|-------------|-----------------|-------|
| CMake | 3.18+ | Required for build process |
| Git | Any recent version | For cloning repository and submodules |
| C++ Compiler | C++17 compatible | GCC, MSVC, or Clang |
| Python | 3.8+ | For building Python bindings |
| CUDA Toolkit | Optional | Required only for GPU support |

### Python Dependencies

The following Python packages are required for building DGL:

```
networkx>=2.1
numpy>=1.14.0
packaging
pandas
psutil>=5.8.0
pydantic>=2.0
pyyaml
requests>=2.19.0
scipy>=1.1.0
tqdm
```

Sources: [python/setup.py:222-233]()

## Obtaining the Source Code

To build DGL from source, first clone the repository and initialize the submodules:

```bash
git clone https://github.com/dmlc/dgl.git
cd dgl
git submodule init
git submodule update --recursive
```

DGL relies on several submodules for its functionality:

| Submodule | Purpose |
|-----------|---------|
| dmlc-core | Basic utilities |
| dlpack | Tensor data structure |
| googletest | Testing framework |
| METIS | Graph partitioning |
| nanoflann | Nearest neighbor search |
| libxsmm | x86 optimization |
| cccl | CUDA utilities |
| liburing | Linux I/O operations |
| cuco | CUDA collections |
| taskflow | Parallel task execution |

Sources: [.gitmodules:1-39]()

## Build Architecture

### DGL Build System Overview

```mermaid
flowchart TD
    subgraph "Build Process"
        CMake["CMake Configuration"]
        CoreBuild["Core DGL Library Build"]
        ComponentsBuild["Components Build"]
        PythonBuild["Python Package Build"]
        
        CMake --> CoreBuild
        CoreBuild --> ComponentsBuild
        ComponentsBuild --> PythonBuild
    end
    
    subgraph "Build Options"
        BuildType["BUILD_TYPE:\ndev/dogfood/release"]
        CudaOpt["USE_CUDA:\nON/OFF"]
        Features["Feature Options:\nBUILD_SPARSE\nBUILD_TORCH\nUSE_OPENMP\nBUILD_GRAPHBOLT"]
        
        BuildType --> CMake
        CudaOpt --> CMake
        Features --> CMake
    end
    
    subgraph "External Dependencies"
        ThirdParty["Third-party Libraries:\ndlpack, dmlc-core, etc."]
        BackendLibs["Backend Libraries:\nPyTorch, MXNet, TensorFlow"]
        
        ThirdParty --> CoreBuild
        BackendLibs --> ComponentsBuild
    end
    
    subgraph "Output"
        LibDGL["libdgl.so/dll/dylib"]
        TensorAdapter["Tensor Adapter Libraries"]
        DGLSparse["DGL Sparse Library"]
        GraphBolt["GraphBolt Library"]
        PythonPkg["Python Package"]
        
        CoreBuild --> LibDGL
        ComponentsBuild --> TensorAdapter
        ComponentsBuild --> DGLSparse
        ComponentsBuild --> GraphBolt
        PythonBuild --> PythonPkg
    end
```

Sources: [CMakeLists.txt:1-551](), [python/setup.py:1-258](), [graphbolt/CMakeLists.txt:1-167]()

### Component Relationships

```mermaid
flowchart LR
    subgraph "Core DGL Library"
        CoreDGL["libdgl.so/dll/dylib"]
    end
    
    subgraph "Framework Adapters"
        PyTorch["PyTorch Adapter"]
        MXNet["MXNet Adapter"]
        TensorFlow["TensorFlow Adapter"]
    end
    
    subgraph "Optional Components"
        Sparse["DGL Sparse"]
        GraphBolt["GraphBolt"]
        CppTest["C++ Tests"]
    end
    
    CoreDGL --> PyTorch
    CoreDGL --> MXNet
    CoreDGL --> TensorFlow
    
    CoreDGL --> Sparse
    CoreDGL --> GraphBolt
    CoreDGL --> CppTest
    
    BuildOptions["Build Options:\nBUILD_TORCH\nBUILD_SPARSE\nBUILD_GRAPHBOLT\nBUILD_CPP_TEST"]
    
    BuildOptions --> PyTorch
    BuildOptions --> Sparse
    BuildOptions --> GraphBolt
    BuildOptions --> CppTest
    
    CUDAOpt["USE_CUDA: ON/OFF"] --> CoreDGL
    OpenMPOpt["USE_OPENMP: ON/OFF"] --> CoreDGL
```

Sources: [CMakeLists.txt:22-107]()

## Configuration Options

DGL provides various configuration options to customize the build:

### Basic Options

| Option | Description | Default |
|--------|-------------|---------|
| BUILD_TYPE | Type of build: dev, dogfood or release | dev |
| USE_CUDA | Build with CUDA support | OFF |
| TORCH_PYTHON_INTERPS | Python interpreter for building sub-components | python3 |

### Feature Options

| Feature | Description | Default Build Types |
|---------|-------------|---------------------|
| BUILD_SPARSE | Build DGL sparse library | all |
| BUILD_TORCH | Build the PyTorch plugin | all |
| USE_OPENMP | Build with OpenMP | all |
| BUILD_GRAPHBOLT | Build GraphBolt library | all |
| USE_LIBXSMM | Build with LIBXSMM library optimization | all |
| BUILD_CPP_TEST | Build cpp unittest executables | dev |
| USE_HDFS | Build with HDFS support | none |
| USE_S3 | Build with S3 support | none |

Sources: [CMakeLists.txt:16-107]()

## Building on Linux/macOS

Follow these steps to build DGL on Linux or macOS:

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure the build with CMake:
   ```bash
   cmake ..
   ```
   
   For custom options, add them to the command:
   ```bash
   cmake -DUSE_CUDA=ON -DBUILD_TYPE=release ..
   ```

3. Build the library:
   ```bash
   make -j4  # Use 4 cores for compilation
   ```

4. Install the Python package:
   ```bash
   cd ../python
   pip install -e .
   ```

Sources: [CMakeLists.txt:1-551](), [conda/dgl/build.sh:1-9]()

## Building on Windows

Building on Windows requires Visual Studio and slightly different commands:

1. Create a build directory:
   ```bash
   mkdir build
   cd build
   ```

2. Configure with CMake (use a generator matching your VS version):
   ```bash
   cmake -G "Visual Studio 16 2019" -A x64 ..
   ```

3. Build the library:
   ```bash
   cmake --build . --config Release
   ```

4. Install the Python package:
   ```bash
   cd ..\python
   pip install -e .
   ```

Sources: [conda/dgl/bld.bat:1-10](), [CMakeLists.txt:160-177]()

## Building with CUDA Support

To build DGL with CUDA support, you need to have the CUDA toolkit installed. The build process will detect the installed GPU architecture by default:

1. Configure with CUDA enabled:
   ```bash
   cmake -DUSE_CUDA=ON ..
   ```

2. You can specify the CUDA architecture manually using:
   ```bash
   cmake -DUSE_CUDA=ON -DCUDA_ARCH_NAME=Volta ..
   ```

3. Supported CUDA architecture names:
   - Kepler (CUDA_ARCH=35)
   - Maxwell (CUDA_ARCH=50)
   - Pascal (CUDA_ARCH=60)
   - Volta (CUDA_ARCH=70)
   - Turing (CUDA_ARCH=75)
   - Ampere (CUDA_ARCH=80, 86)
   - Ada (CUDA_ARCH=89)
   - Hopper (CUDA_ARCH=90)
   - All (all architectures)
   - Auto (auto-detect from installed GPU)

The CUDA module will also compile various CUDA-specific components:
- GPU kernel functions
- CUDA array operations
- GPU-accelerated graph transformations
- Random walks implementation
- Graph partitioning for multi-GPU

Sources: [CMakeLists.txt:139-147](), [cmake/modules/CUDA.cmake:1-252]()

## Building GraphBolt

GraphBolt is DGL's high-performance graph sampling and data loading system, which can be built as part of the DGL build process:

1. Enable GraphBolt in the build:
   ```bash
   cmake -DBUILD_GRAPHBOLT=ON ..
   ```

2. If using CUDA, GraphBolt will also build with CUDA support:
   ```bash
   cmake -DBUILD_GRAPHBOLT=ON -DUSE_CUDA=ON ..
   ```

3. On Linux, GraphBolt can use liburing for efficient disk I/O:
   ```bash
   cmake -DBUILD_GRAPHBOLT=ON -DUSE_LIBURING=ON ..
   ```

Sources: [graphbolt/CMakeLists.txt:1-167](), [graphbolt/build.sh:1-49]()

## Python Package Installation

After building the C++ core, you need to install the Python package:

1. Navigate to the python directory:
   ```bash
   cd ../python  # From the build directory
   ```

2. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This will create a Python package that uses the built libraries. The setup.py script handles finding the compiled libraries and setting up the package structure.

Sources: [python/setup.py:1-258]()

## Version Information

The DGL version is defined in several files that need to be kept in sync:

- [include/dgl/runtime/c_runtime_api.h:36]() defines `DGL_VERSION`
- [python/dgl/_ffi/libinfo.py:108]() defines `__version__`
- [conda/dgl/meta.yaml:3]() defines the conda package version

The script [python/update_version.py]() is used to update these version references consistently.

Sources: [python/update_version.py:1-77](), [include/dgl/runtime/c_runtime_api.h:36](), [python/dgl/_ffi/libinfo.py:108]()

## Creating a Development Environment

DGL provides a script to create a conda development environment with the necessary dependencies:

```bash
bash script/create_dev_conda_env.sh -c  # CPU-only environment
bash script/create_dev_conda_env.sh -g 11.8  # GPU environment with CUDA 11.8
```

Sources: [script/create_dev_conda_env.sh:1-185](), [script/dgl_dev.yml.template:1-57]()

## Troubleshooting

### Common Issues

1. **CMake can't find CUDA**
   - Make sure CUDA is in your PATH
   - Set CUDA_TOOLKIT_ROOT_DIR environment variable or cmake option

2. **Missing dependencies**
   - Make sure all submodules are initialized and updated
   - For conda environments, try using `conda install -c conda-forge cmake`

3. **Compilation errors**
   - Check compiler compatibility (need C++17 support)
   - Make sure you have sufficient disk space

4. **Library not found during runtime**
   - Add the build directory to LD_LIBRARY_PATH (Linux) or PATH (Windows)
   - For Python, verify the package is properly installed with `pip list | grep dgl`

### Platform-Specific Notes

- **Windows**: Use Visual Studio 2019 or newer for best compatibility
- **macOS**: OpenMP support may require additional configuration with Homebrew
- **Linux**: CUDA paths might need to be explicitly specified on some distributions

Sources: [CMakeLists.txt:160-186]()

---

# Page: Continuous Integration

# Continuous Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Jenkinsfile](Jenkinsfile)
- [cmake/util/Util.cmake](cmake/util/Util.cmake)
- [docker/Dockerfile.ci_gpu](docker/Dockerfile.ci_gpu)
- [docker/install/conda_env/mxnet_cpu.yml](docker/install/conda_env/mxnet_cpu.yml)
- [docker/install/conda_env/mxnet_gpu.yml](docker/install/conda_env/mxnet_gpu.yml)
- [docker/install/conda_env/tensorflow_cpu.yml](docker/install/conda_env/tensorflow_cpu.yml)
- [docker/install/conda_env/tensorflow_gpu.yml](docker/install/conda_env/tensorflow_gpu.yml)
- [docker/install/conda_env/torch_cpu.yml](docker/install/conda_env/torch_cpu.yml)
- [docker/install/conda_env/torch_cpu_pip.txt](docker/install/conda_env/torch_cpu_pip.txt)
- [docker/install/conda_env/torch_gpu.yml](docker/install/conda_env/torch_gpu.yml)
- [docker/install/conda_env/torch_gpu_pip.txt](docker/install/conda_env/torch_gpu_pip.txt)
- [script/build_dgl.sh](script/build_dgl.sh)
- [tests/README.md](tests/README.md)
- [tests/scripts/build_dgl.bat](tests/scripts/build_dgl.bat)
- [tests/scripts/build_dgl.sh](tests/scripts/build_dgl.sh)

</details>



This page documents the Continuous Integration (CI) system used in the DGL repository. It covers the CI infrastructure, pipeline stages, testing processes, and instructions for triggering CI jobs. For information about building DGL from source locally, see [Building DGL from Source](#7.1).

## CI Infrastructure

DGL's CI system runs on Jenkins and uses Docker containers for consistent test environments. The system supports testing on both Linux and Windows platforms, with CPU and GPU configurations.

### Jenkins Nodes

The CI infrastructure consists of several types of Jenkins nodes, each optimized for specific tasks:

| Node Type | Purpose | Specifications | Executors | Jobs Per CI Run |
|-----------|---------|----------------|-----------|----------------|
| linux-benchmark-node | Authentication and lint checks | m5.2xlarge (8 vCPUs, 32 GB memory) | 6 | 3 |
| dgl-ci-linux-cpu | Linux CPU building and testing | m6i.24xlarge (96 vCPUs, 384 GB memory) | 6 | 8 |
| dgl-ci-linux-gpu | Linux GPU building and testing | g4dn.4xlarge (16 vCPUs, 64 GB memory, 1 GPU) | 1 | 4 |
| dgl-ci-windows-cpu | Windows CPU building and testing | m6i.8xlarge (32 vCPUs, 128 GB memory) | 2 | 3 |

Sources: [Jenkinsfile:9-29]()

### Docker Environments

The CI system uses Docker containers with pre-configured environments for different testing scenarios:

```mermaid
flowchart TD
    subgraph "Docker Images"
        lint["dgllib/dgl-ci-lint<br>Linting & Authentication"]
        cpu["dgllib/dgl-ci-cpu<br>CPU Tests"]
        gpu["dgllib/dgl-ci-gpu<br>GPU Tests"]
        cugraph["rapidsai/cugraph_stable_torch-cuda<br>Cugraph Tests"]
    end
    
    subgraph "Python Environments"
        pytorch["PyTorch Environment<br>(torch_cpu.yml/torch_gpu.yml)"]
        tensorflow["TensorFlow Environment<br>(tensorflow_cpu.yml/tensorflow_gpu.yml)"]
        mxnet["MXNet Environment<br>(mxnet_cpu.yml/mxnet_gpu.yml)"]
    end
    
    cpu --> pytorch
    cpu --> tensorflow
    cpu --> mxnet
    gpu --> pytorch
    gpu --> tensorflow
    gpu --> mxnet
    cugraph --> pytorch
```

Sources: [Jenkinsfile:190-193](), [Jenkinsfile:319-322](), [Jenkinsfile:338-343](), [Jenkinsfile:357-363](), [docker/Dockerfile.ci_gpu:1-39]()

## CI Pipeline

The DGL CI pipeline consists of several stages that run sequentially and in parallel to ensure code quality and functionality.

```mermaid
flowchart TD
    start["PR Created/Updated<br>or Comment Trigger"] --> auth["Authentication"]
    auth -->|"@dgl-bot run ..."| reg["Regression Test"]
    auth -->|Regular CI| ci["CI Pipeline"]
    
    subgraph "CI Pipeline Stages"
        abort["Abort Previous CI"] --> lint["Lint Check"]
        lint --> build["Build Phase"]
        build --> test["Test Phase"]
    end
    
    subgraph "Build Phase"
        cpu_build["Linux CPU Build"]
        gpu_build["Linux GPU Build"]
        cugraph_build["Cugraph GPU Build"]
        win_build["Windows CPU Build"]
    end
    
    subgraph "Test Phase"
        cpp_test["C++ Unit Tests"]
        py_test["Python Unit Tests"]
        distributed["Distributed Tests"]
        example["Example Tests"]
        tutorial["Tutorial Tests"]
        go["Go Tests"]
    end
    
    build --> cpu_build & gpu_build & cugraph_build & win_build
    test --> cpp_test & py_test & distributed & example & tutorial & go
```

Sources: [Jenkinsfile:179-647]()

### Authentication Stage

The CI system includes authentication to ensure that only authorized users can trigger CI jobs. This helps protect the CI resources from potentially malicious code.

- For direct commit/PR triggers, the system checks if the author is in the authorized list
- For comment-triggered CI, the system checks if the comment author is authorized

Sources: [Jenkinsfile:151-175](), [Jenkinsfile:188-230]()

### Build Stage

The build stage compiles DGL from source for different platforms and configurations. The build artifacts are stashed for use in subsequent test stages.

#### Linux Build Process

For Linux builds, the system follows these steps:

1. Initialize git repository and submodules
2. Run the build script with the appropriate device argument
3. Package the built libraries for later use

The build script handles different backends (PyTorch, MXNet, TensorFlow) and device types (CPU, GPU, Cugraph).

Sources: [Jenkinsfile:60-65](), [tests/scripts/build_dgl.sh:1-62]()

#### Windows Build Process

The Windows build process follows similar steps but uses batch files and Visual Studio for compilation.

Sources: [Jenkinsfile:67-73](), [tests/scripts/build_dgl.bat:1-34]()

### Test Stage

The test stage runs various test suites across different platforms, backends, and device types.

#### Unit Tests

Unit tests verify the core functionality of DGL:

- C++ unit tests validate the C++ components
- Python unit tests check Python API functionality across different backends
- Distributed tests verify distributed training capabilities

#### Integration Tests

Integration tests ensure that DGL components work together correctly:

- Example tests run example code to verify real-world usage
- Tutorial tests check that tutorials execute correctly
- Go language tests validate the Go API

Sources: [Jenkinsfile:74-149](), [tests/README.md:1-27]()

## Regression Testing

The regression testing system allows comparing performance and behavior between different versions of DGL. This is particularly useful for identifying performance regressions.

### Triggering Regression Tests

Regression tests are triggered by commenting on a PR with:

```
@dgl-bot run [instance-type] [which tests] [compare-with-branch]
```

Example:
```
@dgl-bot run g4dn.4xlarge all dmlc/master
```

The system checks if the user is authorized to run regression tests, then executes the specified tests and compares the results with the target branch.

Sources: [Jenkinsfile:231-276]()

## How to Trigger CI

### Regular CI

For regular contributors, CI is automatically triggered when:
- A new PR is created
- A PR is updated with new commits

### Manual Triggers

You can manually trigger CI jobs by commenting on a PR:
- `@dgl-bot`: Triggers a full CI run
- `@dgl-bot run [instance-type] [which tests] [compare-with-branch]`: Triggers regression tests

Note that only authorized users can trigger CI jobs.

Sources: [Jenkinsfile:151-175](), [Jenkinsfile:182-183]()

## CI Environment Configuration

The CI system uses Conda environments with specific package configurations for different backends and device types.

### PyTorch Environment

```
Python 3.10
PyTorch 2.3.0 (CPU or CUDA 12.1)
Various data science and graph ML packages
```

### TensorFlow Environment

```
Python 3.7
TensorFlow 2.3.0
Various data science and graph ML packages
```

### MXNet Environment

```
Python 3.7
MXNet 1.6.0 (CPU) or 1.7.0 (GPU)
Various data science and graph ML packages
```

Sources: [docker/install/conda_env/torch_cpu.yml:1-7](), [docker/install/conda_env/torch_gpu.yml:1-7](), [docker/install/conda_env/torch_cpu_pip.txt:1-25](), [docker/install/conda_env/torch_gpu_pip.txt:1-24](), [docker/install/conda_env/tensorflow_cpu.yml:1-23](), [docker/install/conda_env/tensorflow_gpu.yml:1-23](), [docker/install/conda_env/mxnet_cpu.yml:1-23](), [docker/install/conda_env/mxnet_gpu.yml:1-23]()