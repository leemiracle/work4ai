<!-- source: DeepWiki mcp.deepwiki.com · repo horovod/horovod · page 3 Setup and Installation · fetched 2026-11-19 -->

# Setup and Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.buildkite/gen-pipeline.sh](.buildkite/gen-pipeline.sh)
- [Dockerfile.test.cpu](Dockerfile.test.cpu)
- [Dockerfile.test.gpu](Dockerfile.test.gpu)
- [README.rst](README.rst)
- [docker-compose.test.yml](docker-compose.test.yml)
- [docs/gpus.rst](docs/gpus.rst)
- [docs/index.rst](docs/index.rst)
- [docs/install.rst](docs/install.rst)
- [docs/summary.rst](docs/summary.rst)
- [docs/troubleshooting.rst](docs/troubleshooting.rst)
- [setup.py](setup.py)

</details>



This document provides a comprehensive guide to setting up and installing Horovod in various environments. It covers prerequisite requirements, installation methods, configuration options for different frameworks, and troubleshooting common issues. For build system details and CMake configuration options, see [Build Process](#3.1).

## Overview

Horovod is a distributed deep learning training framework that supports TensorFlow, Keras, PyTorch, and Apache MXNet. The installation process involves choosing the appropriate frameworks and communication backends based on your requirements.

```mermaid
flowchart TD
    subgraph "Installation Flow"
        start["Choose Installation Environment"]
        reqs["Install Prerequisites"]
        frameworks["Select Frameworks"]
        backends["Choose Communication Backends"]
        install["Install Horovod"]
        verify["Verify Installation"]
        
        start --> reqs
        reqs --> frameworks
        frameworks --> backends
        backends --> install
        install --> verify
    end
    
    subgraph "Supported Frameworks"
        tf["TensorFlow (≥1.15.0)"]
        keras["Keras (≥2.0.8)"]
        pytorch["PyTorch (≥1.5.0)"]
        mxnet["MXNet (≥1.4.1)"]
    end
    
    subgraph "Communication Backends"
        mpi["MPI"]
        gloo["Gloo"]
        oneccl["oneCCL"]
    end
    
    subgraph "Tensor Operations"
        cpu["CPU Operations"]
        gpu["GPU Operations (NCCL)"]
    end
    
    frameworks --> tf & keras & pytorch & mxnet
    backends --> mpi & gloo & oneccl
    install --> cpu & gpu
```

Sources: [README.rst:116-153](). [docs/install.rst:1-61]().

## System Requirements

Horovod requires the following components to be installed on your system:

| Requirement | Description | Minimum Version |
|-------------|-------------|----------------|
| Operating System | GNU Linux or macOS | - |
| Python | Python interpreter | 3.6+ |
| C++ Compiler | Support for C++14 (C++17 for TF 2.10+) | g++-5+ or equivalent |
| CMake | Build system | 3.13+ |
| Framework | At least one of: TensorFlow, PyTorch, MXNet | TF (≥1.15.0), PyTorch (≥1.5.0), MXNet (≥1.4.1) |
| Communication | MPI (optional) or Gloo (included) | - |
| GPU Support (optional) | NCCL for GPU operations | NCCL 2+ |

Horovod does not support Windows.

Sources: [docs/install.rst:6-26]().

## Basic Installation

### CPU-only Installation

For basic CPU-only installation, use pip:

```bash
pip install horovod
```

You can also specify which framework support you need:

```bash
pip install horovod[tensorflow,keras,pytorch,mxnet]
```

Or install with all frameworks:

```bash
pip install horovod[all-frameworks]
```

Sources: [README.rst:116-143](), [docs/install.rst:36-49]().

### GPU Installation

For GPU support, you need to specify the GPU operations during installation:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

If you installed NCCL in a custom location:

```bash
HOROVOD_NCCL_HOME=/path/to/nccl HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

Sources: [README.rst:145-151](), [docs/gpus.rst:41-55]().

## Installation Configuration Options

### Environment Variables

Horovod's build process can be customized using environment variables:

| Variable | Purpose | Example Value |
|----------|---------|--------------|
| HOROVOD_WITH_TENSORFLOW | Enable TensorFlow support | 1 |
| HOROVOD_WITH_PYTORCH | Enable PyTorch support | 1 |
| HOROVOD_WITH_MXNET | Enable MXNet support | 1 |
| HOROVOD_WITHOUT_TENSORFLOW | Disable TensorFlow support | 1 |
| HOROVOD_WITHOUT_PYTORCH | Disable PyTorch support | 1 |
| HOROVOD_WITHOUT_MXNET | Disable MXNet support | 1 |
| HOROVOD_WITH_MPI | Force build with MPI support | 1 |
| HOROVOD_WITHOUT_MPI | Disable MPI support | 1 |
| HOROVOD_WITH_GLOO | Force build with Gloo support | 1 |
| HOROVOD_WITHOUT_GLOO | Disable Gloo support | 1 |
| HOROVOD_GPU_OPERATIONS | Set default GPU operations | NCCL |
| HOROVOD_CPU_OPERATIONS | Set default CPU operations | MPI, GLOO, CCL |
| HOROVOD_GPU | Specify GPU type | CUDA, ROCM |
| HOROVOD_CMAKE | Custom CMake executable path | /path/to/cmake |
| HOROVOD_BUILD_ARCH_FLAGS | Custom architecture flags | -mavx2 -mfma |

Sources: [CMakeLists.txt:104-120](), [docs/install.rst:52-65](), [setup.py:214-252]().

### Framework-specific Installation

#### TensorFlow

To install Horovod with TensorFlow support:

```bash
HOROVOD_WITH_TENSORFLOW=1 pip install horovod[tensorflow]
```

#### PyTorch

To install Horovod with PyTorch support:

```bash
HOROVOD_WITH_PYTORCH=1 pip install horovod[pytorch]
```

#### MXNet

To install Horovod with MXNet support:

```bash
HOROVOD_WITH_MXNET=1 pip install horovod[mxnet]
```

Sources: [docs/install.rst:50-87]().

## Installation Architecture

The following diagram illustrates the components and dependencies involved in the Horovod installation:

```mermaid
graph TD
    subgraph "Horovod Installation Components"
        HVD["Horovod Core"]
        CMake["CMake Build System"]
        Cxx["C++ Compiler (g++5+)"]
        Py["Python 3.6+"]
        
        subgraph "Communication Controllers"
            MPI["MPI Controller"]
            Gloo["Gloo Controller"]
        end
        
        subgraph "Framework Support"
            TF["TensorFlow Support"]
            PT["PyTorch Support"]
            MX["MXNet Support"]
            KE["Keras Support"]
        end
        
        subgraph "Tensor Operations"
            CPU_OPS["CPU Operations"]
            GPU_OPS["GPU Operations"]
        end
        
        subgraph "GPU Support"
            NCCL["NCCL"]
            CUDA["CUDA Libraries"]
            ROCm["ROCm Libraries"]
        end
    end
    
    HVD --> CMake
    HVD --> Cxx
    HVD --> Py
    
    HVD --> MPI
    HVD --> Gloo
    
    HVD --> TF
    HVD --> PT
    HVD --> MX
    HVD --> KE
    
    HVD --> CPU_OPS
    HVD --> GPU_OPS
    
    GPU_OPS --> NCCL
    NCCL --> CUDA
    NCCL -.-> ROCm
```

Sources: [setup.py:157-188](), [CMakeLists.txt:152-244]().

## Communication Backends

### MPI

MPI is the original controller for Horovod. To use it, you need to install an MPI implementation such as Open MPI:

```bash
# Install Open MPI
# Example for Ubuntu
sudo apt-get install openmpi-bin libopenmpi-dev

# Then install Horovod with MPI support
HOROVOD_WITH_MPI=1 pip install horovod
```

Sources: [docs/install.rst:120-136]().

### Gloo

Gloo is a more recent controller that doesn't require additional dependencies besides CMake. It's included with Horovod and provides similar performance to MPI when used with NCCL:

```bash
# Install Horovod with Gloo support
HOROVOD_WITH_GLOO=1 pip install horovod
```

Gloo is required for using Horovod's elastic/fault-tolerant features.

Sources: [docs/install.rst:137-156]().

### oneCCL

Intel's oneCCL is an option for accelerated collective operations on CPU:

```bash
# Set oneCCL as the CPU operation backend
HOROVOD_CPU_OPERATIONS=CCL pip install horovod
```

Sources: [docs/install.rst:192-199](), [CMakeLists.txt:257-266]().

## GPU Support Configuration

Horovod supports GPU operations through NCCL for both CUDA (NVIDIA) and ROCm (AMD) GPUs:

```mermaid
flowchart LR
    subgraph "GPU Support Configuration"
        direction TB
        subgraph "GPU Types"
            CUDA["NVIDIA CUDA"]
            ROCm["AMD ROCm"]
        end
        
        subgraph "Operations"
            Allreduce["allreduce"]
            Allgather["allgather"]
            Broadcast["broadcast"] 
            Alltoall["alltoall"]
            ReduceScatter["reducescatter"]
        end
        
        subgraph "Backends"
            NCCL["NCCL Backend"]
            MPI_GPU["MPI GPU Backend"]
        end
    end
    
    CUDA --> NCCL
    ROCm --> NCCL
    
    NCCL --> Allreduce & Allgather & Broadcast & Alltoall & ReduceScatter
    MPI_GPU -.-> Allreduce & Allgather & Broadcast & Alltoall & ReduceScatter
    
    HOROVOD_GPU["HOROVOD_GPU=CUDA/ROCM"] --> CUDA
    HOROVOD_GPU --> ROCm
    
    HOROVOD_GPU_OPERATIONS["HOROVOD_GPU_OPERATIONS=NCCL/MPI"] --> NCCL
    HOROVOD_GPU_OPERATIONS --> MPI_GPU
```

To configure specific GPU operations, you can use these environment variables:

| Variable | Purpose | Options |
|----------|---------|---------|
| HOROVOD_GPU | GPU type | CUDA (default), ROCM |
| HOROVOD_GPU_ALLREDUCE | Algorithm for allreduce | NCCL, MPI, DDL |
| HOROVOD_GPU_ALLGATHER | Algorithm for allgather | NCCL, MPI |
| HOROVOD_GPU_BROADCAST | Algorithm for broadcast | NCCL, MPI |
| HOROVOD_GPU_ALLTOALL | Algorithm for alltoall | NCCL, MPI |
| HOROVOD_GPU_REDUCESCATTER | Algorithm for reducescatter | NCCL, MPI |

Or set all operations at once:

```bash
HOROVOD_GPU_OPERATIONS=NCCL pip install horovod
```

For NVIDIA GPUs, make sure NCCL is installed:

```bash
# Install NCCL (if using package manager)
sudo apt install libnccl2 libnccl-dev
```

Sources: [docs/gpus.rst:1-62](), [CMakeLists.txt:109-121](), [CMakeLists.txt:196-214]().

## Docker Installation

Horovod provides Dockerfiles for testing different configurations:

```bash
# Pull a pre-built image (example)
docker pull horovod/horovod:latest

# Or build your own using the provided Dockerfiles
docker build -t horovod:custom -f Dockerfile.cpu .
```

The Docker containers include all dependencies and frameworks required for Horovod. The test Dockerfiles (`Dockerfile.test.cpu` and `Dockerfile.test.gpu`) provide examples of comprehensive setups.

```mermaid
graph TD
    subgraph "Docker Installation Options"
        CPU["Dockerfile.test.cpu<br>CPU-only container"]
        GPU["Dockerfile.test.gpu<br>GPU-enabled container"]
        
        subgraph "Components Installed"
            PY["Python"]
            MPI["Open MPI/MPICH/oneCCL"]
            Frameworks["TensorFlow/PyTorch/MXNet"]
            NCCL["NCCL (GPU only)"]
            Gloo["Gloo"]
        end
        
        subgraph "Configuration Options"
            Versions["Framework Versions"]
            GPUOps["GPU Operations"]
            MPIKind["MPI Kind"]
        end
    end
    
    CPU --> PY & MPI & Frameworks & Gloo
    GPU --> PY & MPI & Frameworks & NCCL & Gloo
    
    CPU -.-> Versions & MPIKind
    GPU -.-> Versions & GPUOps & MPIKind
```

Sources: [Dockerfile.test.cpu:1-313](), [Dockerfile.test.gpu:1-287](), [docker-compose.test.yml:1-284]().

## Installation Verification

After installation, you can verify that Horovod was installed correctly:

```bash
# Check Horovod installation
pip list | grep horovod

# Run a simple test (if MPI is installed)
horovodrun --check-build
```

If you want to see which frameworks and communication backends are supported in your installation:

```python
import horovod.tensorflow as hvd
hvd.init()
print("Horovod Rank:", hvd.rank())
print("Horovod Size:", hvd.size())
print("Horovod Local Rank:", hvd.local_rank())
```

Sources: [README.rst:280-295]().

## Troubleshooting Common Installation Issues

### Common Issues and Solutions

| Issue | Solution |
|-------|----------|
| Missing frameworks | Ensure required frameworks are installed before installing Horovod |
| CMake errors | Install CMake 3.13+ or set HOROVOD_CMAKE to a valid executable |
| MPI errors | Install an MPI implementation or set HOROVOD_WITHOUT_MPI=1 |
| NCCL errors | Ensure NCCL is installed or set path with HOROVOD_NCCL_HOME |
| Compiler errors | Install g++-5+ or set the correct compiler for C++14/C++17 support |
| GPU library errors | Check that the appropriate CUDA/ROCm libraries are installed |
| Import errors | Ensure all prerequisites and dependencies are properly installed |

For TensorFlow import errors during installation, check:
1. Is TensorFlow installed?
2. Are CUDA libraries available (for GPU installations)?

For CUDA stub drivers in containers:

```bash
# Temporary add stub drivers to ld.so.cache
ldconfig /usr/local/cuda/lib64/stubs
```

Sources: [docs/troubleshooting.rst:1-52]().

## Installation for Specific Environments

### Spark Integration

To install Horovod with Spark integration:

```bash
pip install horovod[spark]
```

This will install additional dependencies required for using Horovod with Apache Spark.

Sources: [docs/install.rst:102-112](), [setup.py:246-250]().

### Ray Integration

For Ray support:

```bash
pip install horovod[ray]
```

Sources: [setup.py:250]().

### Cloud and Kubernetes

For running in cloud environments or on Kubernetes, refer to the Horovod documentation for specific platforms. Horovod supports various deployment options including:

- Kubernetes with Helm Chart
- Kubeflow MPI Operator
- IBM FfDL
- Polyaxon

Sources: [README.rst:295-305]().

---

