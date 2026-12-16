<!-- source: DeepWiki mcp.deepwiki.com · repo chainer/chainer · page 1 Introduction to Chainer · fetched 2026-11-17 -->

# Introduction to Chainer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE.md](.github/ISSUE_TEMPLATE.md)
- [.github/PULL_REQUEST_TEMPLATE.md](.github/PULL_REQUEST_TEMPLATE.md)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [appveyor/install.ps1](appveyor/install.ps1)
- [appveyor/run_with_env.cmd](appveyor/run_with_env.cmd)
- [chainer/_version.py](chainer/_version.py)
- [chainer_bibtex.txt](chainer_bibtex.txt)
- [docker/intel/python3/Dockerfile](docker/intel/python3/Dockerfile)
- [docker/python3/Dockerfile](docker/python3/Dockerfile)
- [docs/source/_static/css/modified_theme.css](docs/source/_static/css/modified_theme.css)
- [docs/source/_templates/autosummary/class.rst](docs/source/_templates/autosummary/class.rst)
- [docs/source/compatibility.rst](docs/source/compatibility.rst)
- [docs/source/contribution.rst](docs/source/contribution.rst)
- [docs/source/index.rst](docs/source/index.rst)
- [docs/source/install.rst](docs/source/install.rst)
- [setup.cfg](setup.cfg)
- [setup.py](setup.py)

</details>



Chainer is a flexible, intuitive deep learning framework written in Python. This page provides an overview of Chainer's core concepts, architecture, and installation process. For more detailed information about specific components, please refer to the relevant sections of this wiki.

## What is Chainer?

Chainer is a Python-based deep learning framework designed to be flexible and intuitive. It was developed to support various neural network architectures, including feed-forward nets, convolutional networks, recurrent networks, and recursive networks. Chainer's key distinguishing feature is its "define-by-run" approach (also known as dynamic computational graphs), which differentiates it from other deep learning frameworks that use a "define-and-run" approach.

**Note:** As of December 2019, Chainer is under a maintenance phase and further development is limited to bug fixes and maintenance only. New features are not being added to the codebase.

Sources: [README.md:28-31](), [docs/source/index.rst:5-9]()

## Core Concepts and Philosophy

### Define-by-Run Approach

Unlike traditional deep learning frameworks that require a computational graph to be defined before execution, Chainer builds the graph dynamically during runtime. This "define-by-run" approach offers several advantages:

1. **Intuitive debugging**: Since the graph is built during runtime, it's easier to debug code using standard Python tools.
2. **Support for dynamic networks**: Networks can change their structure during training.
3. **Natural integration with Python**: Control flow statements (if/else, loops) can be used within the model definition.

```mermaid
graph TD
    subgraph "Define-and-Run Approach (Other Frameworks)"
        A1["Define Model Structure"] --> B1["Compile Graph"]
        B1 --> C1["Execute Graph with Data"]
        C1 --> D1["Get Results"]
    end
    
    subgraph "Define-by-Run Approach (Chainer)"
        A2["Define Model Operations"] --> B2["Execute Operations with Data"]
        B2 --> C2["Graph is Built During Execution"]
        C2 --> D2["Get Results"]
        C2 --> E2["Graph Available for Backpropagation"]
    end
```

Sources: [README.md:28-31]()

### Variable and FunctionNode: Building Blocks of Computation

At the core of Chainer's computational model are the `Variable` and `FunctionNode` classes. These form the building blocks for constructing computational graphs:

- `Variable`: Holds data (tensors) and gradient information
- `FunctionNode`: Defines operations between variables

```mermaid
graph LR
    subgraph "Computational Graph Building"
        V1["Variable (Input)"] --> F1["FunctionNode"]
        F1 --> V2["Variable (Output)"]
        V2 --> F2["FunctionNode"]
        F2 --> V3["Variable (Output)"]
        
        V3 -- "Backward()" --> F2
        F2 -- "Gradient Propagation" --> V2
        V2 -- "Backward()" --> F1
        F1 -- "Gradient Propagation" --> V1
    end
```

Sources: [README.md:28-31]()

## System Architecture Overview

Chainer is organized into several core components that work together to provide a complete deep learning framework.

### Core Components

```mermaid
graph TD
    subgraph "Core Architecture"
        A["Variable"] <--> B["FunctionNode"]
        A --> C["Link"]
        C --> D["Chain"]
        D --> E["Optimizer"]
        F["Computational Graph"] --> A
        F --> B
    end
    
    subgraph "Backend Systems"
        G["chainer.backend"] --> H["CPU/NumPy"]
        G --> I["GPU/CuPy"]
        G --> J["Intel64/iDeep"]
        G --> K["ChainerX"]
    end
    
    subgraph "Training System"
        L["Trainer"] --> M["Updater"]
        L --> N["Extensions"]
        N --> N1["Evaluator"]
        N --> N2["LogReport"]
        N --> N3["PrintReport"]
    end
    
    C -.uses.-> O["Functions"]
    A -.resides on.-> G
    B -.executes on.-> G
    E -.used by.-> M
```

The architecture of Chainer consists of several key components:

1. **Variable and FunctionNode**: The foundation of the computational graph system.
2. **Link and Chain**: Building blocks for neural network models.
3. **Optimizer**: Algorithms to update model parameters.
4. **Backends**: Device abstractions for different hardware (CPU, GPU, etc.).
5. **Trainer**: High-level API for training models.

Sources: [setup.py:124-189](), [README.md:28-31]()

### Neural Network Building Blocks

Chainer provides a rich set of neural network building blocks:

```mermaid
graph TD
    subgraph "Neural Network Components"
        A["Link"] --> B["Parameter"]
        
        subgraph "Layer Types"
            A --> C["Convolution2D"]
            A --> D["Linear"]
            A --> E["LSTM"]
            A --> F["BatchNormalization"]
        end
        
        subgraph "Functions"
            G["Function"] --> H["Activation Functions"]
            G --> I["Loss Functions"]
            G --> J["Pooling Operations"]
            
            H --> H1["ReLU"]
            H --> H2["Sigmoid"]
            
            I --> I1["SoftmaxCrossEntropy"]
            I --> I2["MeanSquaredError"]
            
            J --> J1["MaxPooling2D"]
            J --> J2["AveragePooling2D"]
        end
    end
    
    subgraph "Model Examples"
        K["Pre-implemented Models"] --> L["ResNet"]
        K --> M["VGG"]
        K --> N["GoogLeNet"]
    end
    
    A -.uses.-> G
```

Sources: [setup.py:124-189]()

## Installation

### Requirements

To use Chainer, you need:

- Python (3.5.2+, 3.6.0+, 3.7.0+, or 3.8.0+)
- NumPy (1.9 to 1.17)

For hardware acceleration, you can install optional components:

- NVIDIA CUDA/cuDNN via CuPy 7.7+
- Intel CPU optimization via iDeep 2.0.0.post3+ (experimental)

### Basic Installation

Chainer can be installed using pip:

```
pip install chainer
```

### Enabling CUDA Support

To enable GPU acceleration, install CuPy:

```
pip install cupy-cuda<version>
```

Replace `<version>` with your CUDA version (e.g., `cupy-cuda101` for CUDA 10.1).

### Docker Image

Chainer provides an official Docker image with CUDA support:

```
nvidia-docker run -it chainer/chainer /bin/bash
```

Sources: [docs/source/install.rst:1-205](), [setup.py:24-71](), [docker/python3/Dockerfile:1-17](), [docker/intel/python3/Dockerfile:1-19]()

## Current Status

As announced in December 2019, Chainer is now under the maintenance phase. Further development is limited to bug fixes and maintenance only. The current stable version is 7.8.1.

Users are encouraged to explore other deep learning frameworks for new projects, while existing Chainer projects will continue to be supported for bug fixes.

Sources: [README.md:1-1](), [chainer/_version.py:1-1](), [docs/source/index.rst:11-13]()

## Next Steps

For more detailed information about Chainer components, refer to these wiki pages:

- [Core Components](#2) - Details on Variables, Links, and other core elements
- [Backend System](#3) - Information about device abstraction and backends
- [Functions and Links](#4) - Documentation of neural network operations
- [Training System](#6) - Guide to training models with Chainer

---

