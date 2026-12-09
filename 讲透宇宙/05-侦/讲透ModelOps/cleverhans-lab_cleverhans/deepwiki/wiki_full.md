# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [README.md](README.md)
- [cleverhans/__init__.py](cleverhans/__init__.py)
- [examples/README.md](examples/README.md)
- [setup.py](setup.py)

</details>



This document provides a comprehensive overview of CleverHans, a Python library designed to benchmark machine learning systems' vulnerability to adversarial examples. It explains the purpose, structure, and key components of the library. For detailed installation instructions, see [Installation and Setup](#1.1). For information about framework-specific implementations, see [Framework Support](#1.2).

## Purpose and Scope

CleverHans is a specialized library that provides reference implementations of adversarial attacks against machine learning models. The primary goal is to help researchers and practitioners benchmark their models against these attacks to assess and improve robustness. The library emphasizes standardized implementations that can be used for consistent comparison across different models and research papers.

Sources: [README.md:6-8](), [README.md:22-24]()

## System Architecture

CleverHans is structured around several core components that work together to provide a comprehensive toolkit for adversarial machine learning research.

```mermaid
graph TD
    A["CleverHans Library"] --> B["Attack Implementations"]
    A --> C["Defense Implementations"]
    A --> D["Utility Functions"]
    A --> E["Tutorials/Examples"]
    
    B --> B1["TensorFlow Attacks"]
    B --> B2["PyTorch Attacks"]
    B --> B3["JAX Attacks"]
    
    C --> C1["Defense Methods"]
    
    D --> D1["Generic Utilities"]
    D --> D2["Framework-specific Utilities"]
    
    E --> E1["MNIST Tutorials"]
    E --> E2["CIFAR10 Tutorials"]
```

The primary components include:

1. **Attack Implementations**: Reference implementations of adversarial attack methods like FGSM, PGD, and others
2. **Defense Implementations**: Methods to defend models against adversarial attacks
3. **Utility Functions**: Helper functions for creating and evaluating adversarial examples
4. **Tutorials and Examples**: Demonstration scripts showing how to use the library

Sources: [README.md:25-29](), [README.md:105-114]()

## Version and Framework Support

CleverHans currently supports three major deep learning frameworks, with v4.0.0 being the latest release at the time of writing.

```mermaid
graph TD
    A["CleverHans v4.0.0"] --> B["JAX Support"]
    A --> C["PyTorch Support"]
    A --> D["TensorFlow 2 Support"]
    
    B --> B1["JAX Attack Implementations"]
    B --> B2["JAX Tutorials"]
    
    C --> C1["PyTorch Attack Implementations"]
    C --> C2["PyTorch Tutorials"]
    
    D --> D1["TF2 Attack Implementations"]
    D --> D2["TF2 Tutorials"]
    
    E["Legacy Support"] --> F["CleverHans v3.1.0 (TF1)"]
```

Each framework implementation provides similar functionality but is optimized for the specific framework's computational graph structure and API. The library is actively maintained, with PyTorch implementations currently being prioritized, though contributions for all frameworks are welcome.

Sources: [README.md:17-20](), [README.md:80-82](), [setup.py:22-26]()

## Attack Implementations

CleverHans provides a variety of adversarial attack implementations, organized by attack type and machine learning framework.

```mermaid
graph LR
    A["Attack Base Classes"] --> B["Gradient-Based Attacks"]
    A --> C["Score-Based Attacks"]
    A --> D["Decision-Based Attacks"]
    
    B --> B1["Fast Gradient Sign Method (FGSM)"]
    B --> B2["Projected Gradient Descent (PGD)"]
    B --> B3["Momentum Iterative Method (MIM)"]
    
    C --> C1["Jacobian-based Saliency Map Attack (JSMA)"]
    
    F["Framework-specific Implementations"] --> F1["PyTorch Implementations"]
    F --> F2["TensorFlow Implementations"]
    F --> F3["JAX Implementations"]
    
    B1 --> F
    B2 --> F
    B3 --> F
    C1 --> F
```

The attack implementations are organized hierarchically, with base classes providing common functionality and specific attack implementations inheriting from these classes. Each attack is implemented for multiple frameworks, allowing users to choose the implementation that best fits their existing codebase.

Sources: [README.md:109-110](), [README.md:113-114]()

## Directory Structure

The CleverHans repository follows a structured organization to make navigation and contribution easier:

| Directory | Purpose |
|-----------|---------|
| `cleverhans/` | Core library code with attack implementations |
| `cleverhans/jax` | JAX-specific implementations |
| `cleverhans/pytorch` | PyTorch-specific implementations |
| `cleverhans/tf2` | TensorFlow 2-specific implementations |
| `tutorials/` | Example scripts showing how to use CleverHans |
| `defenses/` | Implementations of defense methods |
| `examples/` | Additional use cases (less maintained) |

Each framework has its own subdirectory within these main directories, keeping the codebase organized and making it easier to find specific implementations.

Sources: [README.md:25-29](), [README.md:137-138]()

## Installation and Dependencies

CleverHans can be installed via pip or directly from GitHub for the latest development version. The library has core dependencies and framework-specific optional dependencies.

```mermaid
graph TD
    A["CleverHans Installation"] --> B["Via PyPI"]
    A --> C["Via GitHub"]
    
    B -->|"pip install cleverhans"| D["Release Version"]
    C -->|"pip install git+https://github.com/cleverhans-lab/cleverhans.git"| E["Development Version"]
    
    F["Dependencies"] --> G["Core Dependencies"]
    F --> H["Framework-specific Dependencies"]
    
    G --> G1["numpy"]
    G --> G2["scipy"]
    G --> G3["matplotlib"]
    
    H --> H1["JAX Dependencies"]
    H --> H2["PyTorch Dependencies"]
    H --> H3["TensorFlow Dependencies"]
    
    H1 --> H1_1["jax>=0.2.9"]
    H1 --> H1_2["jaxlib"]
    
    H2 --> H2_1["torch>=1.7.0"]
    H2 --> H2_2["torchvision>=0.8.0"]
    
    H3 --> H3_1["tensorflow>=2.4.0"]
    H3 --> H3_2["tensorflow-probability"]
    H3 --> H3_3["tensorflow-datasets"]
```

The library is tested with Python 3.6, JAX 0.2, PyTorch 1.7, and TensorFlow 2.4 on Ubuntu 18.04 LTS, though it may work with other configurations as well.

Sources: [README.md:40-58](), [README.md:80-82](), [setup.py:9-21](), [setup.py:22-26]()

## Usage and Tutorials

CleverHans provides tutorials for getting started with the library, demonstrating how to train models and generate adversarial examples using different attack methods.

```mermaid
graph TD
    A["Tutorials"] --> B["MNIST Tutorials"]
    A --> C["CIFAR10 Tutorials"]
    
    B --> B1["JAX MNIST Tutorial"]
    B --> B2["TF2 MNIST Tutorial"]
    
    C --> C1["PyTorch CIFAR10 Tutorial"]
    C --> C2["TF2 CIFAR10 Tutorial"]
    
    D["Attack Methods in Tutorials"] --> D1["Fast Gradient Sign Method (FGSM)"]
    D --> D2["Projected Gradient Descent (PGD)"]
    
    B1 --> D
    B2 --> D
    C1 --> D
    C2 --> D
```

These tutorials demonstrate common workflows such as:
1. Training a model on standard datasets (MNIST, CIFAR10)
2. Generating adversarial examples using attack methods like FGSM and PGD
3. Evaluating model performance on adversarial examples

Sources: [README.md:105-114](), [README.md:116-121]()

## How to Contribute

CleverHans is an open-source project that welcomes contributions from the community. Contributors should coordinate new efforts on the discussion board, follow the Black coding style, and avoid adding git submodules. The project maintains high standards for code quality and uses continuous integration to ensure that tutorials continue to work.

Sources: [README.md:91-101](), [README.md:123-129]()

## Citation and Reporting

When using CleverHans for academic research, you are encouraged to cite the technical report on the CleverHans library. When reporting benchmarks, you should specify the version used, the attack method, and any configuration variables to ensure reproducibility.

Sources: [README.md:144-154](), [README.md:158-173]()

## Project Maintenance

CleverHans is collectively maintained by the CleverHans Lab at the University of Toronto, with Jonas Guan as the current point of contact. It was previously maintained by Ian Goodfellow and Nicolas Papernot. The project follows a code of conduct ensuring a harassment-free experience for everyone.

Sources: [README.md:193-196](), [CODE_OF_CONDUCT.rst:1-13]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [README.md](README.md)
- [cleverhans/__init__.py](cleverhans/__init__.py)
- [examples/README.md](examples/README.md)
- [requirements/requirements-dev.txt](requirements/requirements-dev.txt)
- [requirements/requirements-gpu.txt](requirements/requirements-gpu.txt)
- [requirements/requirements-jax.txt](requirements/requirements-jax.txt)
- [requirements/requirements-pytorch.txt](requirements/requirements-pytorch.txt)
- [requirements/requirements-tf2.txt](requirements/requirements-tf2.txt)
- [requirements/requirements.txt](requirements/requirements.txt)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This document provides detailed instructions for installing and setting up the CleverHans library across different frameworks and environments. It covers dependencies, installation methods, framework-specific configurations, and requirements for various deployment scenarios. For information about the various frameworks supported by CleverHans, see [Framework Support](#1.2).

## Dependencies Overview

CleverHans supports three machine learning frameworks as of v4.0.0. You need to install at least one of these frameworks before using CleverHans:

- JAX (≥ 0.2.8)
- PyTorch (≥ 1.7.0)
- TensorFlow 2 (≥ 2.4.0)

```mermaid
flowchart TD
    A["CleverHans Library"] --> B["Core Dependencies"]
    A --> C["Framework Dependencies"]
    
    B --> B1["numpy (≥ 1.19.0)"]
    B --> B2["scipy (≥ 1.5.0)"]
    B --> B3["easydict (≥ 1.9)"]
    B --> B4["absl-py (≥ 0.10.0)"]
    
    C --> D["TensorFlow 2"]
    C --> E["PyTorch"]
    C --> F["JAX"]
    
    D --> D1["tensorflow (≥ 2.4.0)"]
    D --> D2["tensorflow-datasets (≥ 4.2.0)"]
    
    E --> E1["torch (≥ 1.7.0)"]
    E --> E2["torchvision (≥ 0.8.2)"]
    
    F --> F1["jax (≥ 0.2.8)"]
    F --> F2["jaxlib (≥ 0.1.60)"]
```

Sources: [setup.py:9-21](), [requirements/requirements.txt:1-5](), [requirements/requirements-jax.txt:1-2](), [requirements/requirements-pytorch.txt:1-2](), [requirements/requirements-tf2.txt:1-2]()

## Installation Methods

CleverHans can be installed using one of two primary methods: via pip for general use or from source for development purposes.

### Installation via pip

The simplest way to install CleverHans is using pip, which will fetch the latest stable release from PyPI:

```bash
pip install cleverhans
```

For the latest development version (bleeding edge), you can install directly from GitHub:

```bash
pip install git+https://github.com/cleverhans-lab/cleverhans.git#egg=cleverhans
```

Sources: [README.md:44-58]()

### Framework-Specific Installation

You can install CleverHans with specific framework dependencies using the "extras" option:

```mermaid
flowchart LR
    A["pip install cleverhans[...]"] --> B["Framework Options"]
    B --> C["pip install cleverhans[tf]"]
    B --> D["pip install cleverhans[pytorch]"]
    B --> E["pip install cleverhans[jax]"]
    B --> F["pip install cleverhans[tf,pytorch,jax]"]
```

For example, to install CleverHans with TensorFlow support:

```bash
pip install cleverhans[tf]
```

You can specify multiple frameworks:

```bash
pip install cleverhans[tf,pytorch,jax]
```

Sources: [setup.py:22-26]()

### Installation for Development

If you want to contribute to CleverHans or make modifications to the code, you should install it in development mode:

1. Fork the repository on GitHub
2. Clone your fork:
```bash
git clone https://github.com/<your-org>/cleverhans
```
3. Install in editable mode:
```bash
cd cleverhans
pip install -e .
```

For development, you'll also want to install the development requirements:

```bash
pip install -r requirements/requirements-dev.txt
```

Sources: [README.md:60-76](), [requirements/requirements-dev.txt:1-6]()

## System Requirements and Environment Configuration

### Core Requirements

These are the fundamental dependencies required for CleverHans to function:

| Package | Minimum Version |
|---------|----------------|
| numpy | 1.19.0 |
| scipy | 1.5.0 |
| easydict | 1.9 |
| absl-py | 0.10.0 |
| requests | 2.25.0 |

Sources: [requirements/requirements.txt:1-5]()

### Framework-Specific Requirements

#### TensorFlow 2 Requirements

```
tensorflow >= 2.4.0
tensorflow-datasets >= 4.2.0
```

Sources: [requirements/requirements-tf2.txt:1-2]()

#### PyTorch Requirements

```
torch >= 1.7.0
torchvision >= 0.8.2
```

Sources: [requirements/requirements-pytorch.txt:1-2]()

#### JAX Requirements

```
jax >= 0.2.8
jaxlib >= 0.1.60
```

Sources: [requirements/requirements-jax.txt:1-2]()

### GPU Support

For accelerated performance, CleverHans can leverage GPU support. The specific requirements depend on the framework you're using.

For JAX with CUDA support:

```
jaxlib >= 0.1.60+cuda101
```

For TensorFlow and PyTorch, follow their respective GPU installation instructions.

Sources: [requirements/requirements-gpu.txt:1-3]()

### Development Requirements

If you're contributing to CleverHans, these tools help maintain code quality:

| Package | Purpose | Minimum Version |
|---------|---------|----------------|
| black | Code formatting | 20.8b1 |
| flake8 | Code linting | 3.8.0 |
| mypy | Type checking | 0.790 |
| pytest | Testing | 6.2.0 |
| pre-commit | Git hooks | 2.9.0 |

Sources: [requirements/requirements-dev.txt:1-6]()

## Installation Verification

After installing CleverHans, you can verify the installation by checking the version:

```python
import cleverhans
print(cleverhans.__version__)
```

The version should match the expected version (currently 4.0.0 for the stable release).

Sources: [cleverhans/__init__.py:1-6]()

## Supported Environments

CleverHans is tested on the following environment:

- Python 3.6
- JAX 0.2
- PyTorch 1.7
- TensorFlow 2.4
- Ubuntu 18.04 LTS (Bionic Beaver)

While CleverHans might work on other configurations, these are the officially supported environments.

```mermaid
flowchart LR
    A["CleverHans v4.0.0"] --> B["Verified Environments"]
    B --> C["Operating System"]
    C --> C1["Ubuntu 18.04 LTS"]
    
    B --> D["Python Version"]
    D --> D1["Python 3.6"]
    
    B --> E["Framework Versions"]
    E --> E1["TensorFlow 2.4"]
    E --> E2["PyTorch 1.7"]
    E --> E3["JAX 0.2"]
```

Sources: [README.md:78-82]()

## Integrated Development Environment

For developers, CleverHans provides tools to ensure code quality and maintain consistency:

- Code formatting with `black`
- Pre-commit hooks for automated checks
- Continuous integration workflows

When contributing to CleverHans, it's recommended to follow the project's coding style guidelines, which include using `black` for code formatting.

Sources: [README.md:92-96]()

## Troubleshooting

If you encounter issues during installation or setup, consider these steps:

1. Ensure you have a compatible Python version (3.6 or higher)
2. Verify that you have installed at least one of the supported frameworks (JAX, PyTorch, or TensorFlow 2)
3. For GPU support, ensure your CUDA and cuDNN versions are compatible with your chosen framework
4. For support requests, ask questions on [StackOverflow](https://stackoverflow.com/questions/tagged/cleverhans) with the "cleverhans" tag

If you believe you've found a bug, please report it on the [GitHub issue tracker](https://github.com/cleverhans-lab/cleverhans/issues).

Sources: [README.md:84-89]()

---

# Page: Framework Support

# Framework Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style_type_check.yml](.github/workflows/style_type_check.yml)
- [.github/workflows/tests-pytorch.yml](.github/workflows/tests-pytorch.yml)
- [.github/workflows/tutorials-jax.yml](.github/workflows/tutorials-jax.yml)
- [.github/workflows/tutorials-pytorch.yml](.github/workflows/tutorials-pytorch.yml)
- [.github/workflows/tutorials-tf2.yml](.github/workflows/tutorials-tf2.yml)
- [CODE_OF_CONDUCT.rst](CODE_OF_CONDUCT.rst)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [cleverhans/__init__.py](cleverhans/__init__.py)
- [examples/README.md](examples/README.md)
- [setup.py](setup.py)

</details>



This document provides an overview of CleverHans' multi-framework support architecture and usage patterns. It explains how the library allows users to implement and run adversarial attacks across different deep learning frameworks: TensorFlow 2, PyTorch, and JAX.

## Introduction

Since version 4.0.0, CleverHans officially supports three deep learning frameworks:
- TensorFlow 2
- PyTorch
- JAX

Previous versions (v3.1.0 and earlier) supported TensorFlow 1, but this support has been discontinued. The codebase is now organized to prioritize these three frameworks, with directory structures and workflows specific to each.

Sources: [README.md:17-20]()

## Framework-Specific Requirements and Installation

Each framework has specific dependencies that must be installed to use CleverHans with that framework. These can be installed as extras when installing CleverHans using pip.

### Installation Options

```bash
# Full installation with all frameworks
pip install -e ".[jax,tf,pytorch]"

# Framework-specific installations
pip install -e ".[jax]"      # For JAX support only
pip install -e ".[tf]"       # For TensorFlow 2 support only
pip install -e ".[pytorch]"  # For PyTorch support only
```

The specific version requirements for each framework are:

| Framework | Required Versions |
|-----------|-------------------|
| TensorFlow 2 | tensorflow>=2.4.0, tensorflow-probability, tensorflow-datasets |
| PyTorch | torch>=1.7.0, torchvision>=0.8.0 |
| JAX | jax>=0.2.9, jaxlib |

Sources: [setup.py:22-26](), [README.md:81-82]()

## Framework Support Architecture

### Directory Structure and Organization

CleverHans organizes its codebase by framework, with separate directories for each supported framework:

```mermaid
graph TD
    subgraph "CleverHans Code Organization"
        cleverhans["cleverhans/"]
        attacks["cleverhans/<framework>/"]
        defenses["defenses/<framework>/"]
        tutorials["tutorials/<framework>/"]
        
        cleverhans --> attacks
        cleverhans --> defenses
        
        subgraph "Framework Directories"
            tf["tf2/"]
            pt["torch/"]
            jx["jax/"]
        end
        
        attacks --> tf
        attacks --> pt
        attacks --> jx
        
        defenses --> tf
        defenses --> pt
        defenses --> jx
        
        tutorials --> tf
        tutorials --> pt
        tutorials --> jx
    end
```

The codebase follows a consistent pattern where each framework has its own implementation of attack methods, utility functions, and examples. This modular approach allows for framework-specific optimizations while maintaining a consistent API across frameworks.

Sources: [README.md:26-29]()

### Attack Implementation Architecture

```mermaid
graph TD
    subgraph "Generic Attack Interface"
        base["Base Attack Definitions"]
    end
    
    subgraph "Framework-Specific Implementations"
        fgsm_tf["fast_gradient_method() in tf2/attacks.py"]
        fgsm_pt["fast_gradient_method() in torch/attacks.py"]
        fgsm_jax["fast_gradient_method() in jax/attacks.py"]
        
        pgd_tf["projected_gradient_descent() in tf2/attacks.py"]
        pgd_pt["projected_gradient_descent() in torch/attacks.py"]
        pgd_jax["projected_gradient_descent() in jax/attacks.py"]
    end
    
    base --> fgsm_tf
    base --> fgsm_pt
    base --> fgsm_jax
    
    base --> pgd_tf
    base --> pgd_pt
    base --> pgd_jax
    
    subgraph "Utility Functions"
        utils_tf["tf2/utils.py"]
        utils_pt["torch/utils.py"]
        utils_jax["jax/utils.py"]
    end
    
    fgsm_tf --> utils_tf
    pgd_tf --> utils_tf
    
    fgsm_pt --> utils_pt
    pgd_pt --> utils_pt
    
    fgsm_jax --> utils_jax
    pgd_jax --> utils_jax
```

Each attack method is implemented specifically for each framework, taking into account the framework's tensor operations, automatic differentiation capabilities, and model interface patterns.

Sources: [README.md:27-29]()

## Available Attacks by Framework

Not all attack methods are implemented for every framework. The following table shows the availability of different attack methods across frameworks as of version 4.0.0:

| Attack Method | TensorFlow 2 | PyTorch | JAX |
|--------------|:------------:|:-------:|:---:|
| Fast Gradient Method (FGM) | ✓ | ✓ | ✓ |
| Fast Gradient Sign Method (FGSM) | ✓ | ✓ | ✓ |
| Projected Gradient Descent (PGD) | ✓ | ✓ | ✓ |
| Basic Iterative Method (BIM) | ✓ | ✓ | - |
| Momentum Iterative Method (MIM) | ✓ | ✓ | - |
| Carlini & Wagner (C&W) | ✓ | - | - |
| Jacobian-based Saliency Map Attack (JSMA) | ✓ | - | - |

The CleverHans team is currently prioritizing implementing attacks in PyTorch, but contributions for all frameworks are welcome.

Sources: [README.md:17-18]()

## Framework-Specific Usage Patterns

### TensorFlow 2 Usage

```mermaid
sequenceDiagram
    participant User
    participant Model as "TensorFlow Model"
    participant Attack as "cleverhans.tf2.attacks"
    
    User->>Model: Define and train model
    User->>Attack: Import attack function
    Note over Attack: from cleverhans.tf2.attacks import fast_gradient_method
    User->>Attack: Generate adversarial examples
    Note over Attack: adv_x = fast_gradient_method(model, x, epsilon, norm, y=y)
    User->>Model: Evaluate adversarial accuracy
```

Example code:
```python
from cleverhans.tf2.attacks import fast_gradient_method

# model is a TensorFlow model
# x is the input tensor
# y is the label tensor
epsilon = 0.3  # Attack strength
adv_x = fast_gradient_method(model, x, epsilon, np.inf, y=y)
```

For complete examples, refer to the TensorFlow 2 tutorials in `tutorials/tf2/mnist_tutorial.py` and `tutorials/tf2/cifar10_tutorial.py`.

Sources: [README.md:107-114]()

### PyTorch Usage

```mermaid
sequenceDiagram
    participant User
    participant Model as "PyTorch Model"
    participant Attack as "cleverhans.torch.attacks"
    
    User->>Model: Define and train model
    User->>Attack: Import attack function
    Note over Attack: from cleverhans.torch.attacks import fast_gradient_method
    User->>Attack: Generate adversarial examples
    Note over Attack: adv_x = fast_gradient_method(model, x, epsilon, norm, y=y)
    User->>Model: Evaluate adversarial accuracy
```

Example code:
```python
from cleverhans.torch.attacks import fast_gradient_method

# model is a PyTorch model
# x is the input tensor
# y is the label tensor
epsilon = 0.3  # Attack strength
adv_x = fast_gradient_method(model, x, epsilon, np.inf, y=y)
```

For a complete example, refer to the PyTorch tutorial in `tutorials/torch/cifar10_tutorial.py`.

Sources: [README.md:111-114]()

### JAX Usage

```mermaid
sequenceDiagram
    participant User
    participant Model as "JAX Model"
    participant Attack as "cleverhans.jax.attacks"
    
    User->>Model: Define and train model
    User->>Attack: Import attack function
    Note over Attack: from cleverhans.jax.attacks import fast_gradient_method
    User->>Attack: Generate adversarial examples
    Note over Attack: adv_x = fast_gradient_method(model, x, epsilon, norm, y=y)
    User->>Model: Evaluate adversarial accuracy
```

Example code:
```python
from cleverhans.jax.attacks import fast_gradient_method

# model is a JAX model
# x is the input array
# y is the label array
epsilon = 0.3  # Attack strength
adv_x = fast_gradient_method(model, x, epsilon, np.inf, y=y)
```

For a complete example, refer to the JAX tutorial in `tutorials/jax/mnist_tutorial.py`.

Sources: [README.md:107-110]()

## Continuous Integration for Framework Support

CleverHans maintains separate continuous integration (CI) workflows for each supported framework. This ensures that changes to the library don't break functionality for any particular framework.

```mermaid
graph TD
    subgraph "GitHub Actions Workflows"
        style["style_type_check.yml"]
        tf["tutorials-tf2.yml"]
        pt["tutorials-pytorch.yml"]
        jx["tutorials-jax.yml"]
        pt_tests["tests-pytorch.yml"]
    end
    
    subgraph "Testing Scope"
        style_check["Code formatting"]
        tf_tests["TF2 tutorials and attacks"]
        pt_tests_scope["PyTorch tutorials and attacks"]
        jx_tests["JAX tutorials and attacks"]
        pt_unit["PyTorch unit tests"]
    end
    
    style --> style_check
    tf --> tf_tests
    pt --> pt_tests_scope
    jx --> jx_tests
    pt_tests --> pt_unit
```

These workflows are triggered when code is modified in the corresponding framework's directory:
- TensorFlow 2 tests run when files in `cleverhans/tf2/` or `tutorials/tf2/` are modified
- PyTorch tests run when files in `cleverhans/torch/` or `tutorials/torch/` are modified
- JAX tests run when files in `cleverhans/jax/` or `tutorials/jax/` are modified

Sources: [.github/workflows/tutorials-tf2.yml:1-13](), [.github/workflows/tutorials-pytorch.yml:1-13](), [.github/workflows/tutorials-jax.yml:1-13](), [.github/workflows/tests-pytorch.yml:1-11]()

## Development and Contribution Guidelines

When contributing to CleverHans with framework-specific code, follow these guidelines:

1. Install the development environment with all framework dependencies:
   ```bash
   pip install -e "."
   pip install -r requirements/requirements.txt
   pip install -r requirements/requirements-pytorch.txt
   pip install -r requirements/requirements-jax.txt
   pip install -r requirements/requirements-tf2.txt
   pip install -r requirements/requirements-dev.txt
   ```

2. Use the appropriate framework-specific directory structure for your implementation
3. Follow the Black coding style for consistency
4. Ensure your code passes the framework-specific tests
5. Consider adding tutorials or examples to demonstrate usage

For more information on contributing to CleverHans, see [Development](#5).

Sources: [CONTRIBUTING.md:54-61]()

## Summary

CleverHans provides a consistent interface for adversarial attacks across TensorFlow 2, PyTorch, and JAX. The library's architecture separates framework-specific implementations while maintaining a unified API for users. This makes it easy to benchmark machine learning models' vulnerability to adversarial examples, regardless of the framework being used.

While not all attacks are implemented for every framework, the core attacks (FGSM and PGD) are available across all three supported frameworks. The library is actively developed, with a current focus on expanding the PyTorch implementation.

---

# Page: Attack Implementations

# Attack Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/tf2/attacks/basic_iterative_method.py](cleverhans/tf2/attacks/basic_iterative_method.py)
- [cleverhans/tf2/attacks/fast_gradient_method.py](cleverhans/tf2/attacks/fast_gradient_method.py)
- [cleverhans/tf2/attacks/madry_et_al.py](cleverhans/tf2/attacks/madry_et_al.py)
- [cleverhans/tf2/attacks/momentum_iterative_method.py](cleverhans/tf2/attacks/momentum_iterative_method.py)
- [cleverhans/tf2/attacks/projected_gradient_descent.py](cleverhans/tf2/attacks/projected_gradient_descent.py)
- [cleverhans/tf2/utils.py](cleverhans/tf2/utils.py)
- [cleverhans/utils.py](cleverhans/utils.py)

</details>



## Purpose and Scope

This page documents the adversarial attack methods implemented in the CleverHans library. CleverHans provides implementations of various state-of-the-art adversarial attacks to benchmark machine learning systems' vulnerability to adversarial examples. These implementations span multiple deep learning frameworks including TensorFlow 2, PyTorch, and JAX.

For utility functions used across multiple attack implementations, see [Utility Functions](#2.1).
For detailed information on gradient-based attacks, see [Gradient-Based Attacks](#2.2).

## Overview of Attack Architecture

CleverHans implements adversarial attacks as modular functions across multiple frameworks. The architecture follows a consistent pattern where attack algorithms are implemented separately for each supported framework while sharing common design principles.

```mermaid
graph TD
    subgraph "Attack Methods Hierarchy"
        A["Base Attack Structure"]
        
        B["Gradient-Based Attacks"]
        C["Score-Based Attacks"]
        D["Decision-Based Attacks"]
        
        B1["Fast Gradient Method (FGSM)"]
        B2["Basic Iterative Method (BIM)"]
        B3["Projected Gradient Descent (PGD)"]
        B4["Momentum Iterative Method (MIM)"]
        B5["Madry et al."]
    end
    
    A --> B
    A --> C
    A --> D
    
    B --> B1
    B --> B2
    B --> B3
    B --> B4
    B --> B5
    
    B2 --> B3
    B3 --> B5
    
    subgraph "Framework Implementations"
        TF["TensorFlow 2"]
        PT["PyTorch"]
        JX["JAX"]
    end
    
    B1 -.-> TF
    B1 -.-> PT
    B1 -.-> JX
    
    B3 -.-> TF
    B3 -.-> PT
    B3 -.-> JX
    
    subgraph "Common Utilities"
        U1["compute_gradient"]
        U2["optimize_linear"]
        U3["clip_eta"]
    end
    
    B1 --> U1
    B1 --> U2
    
    B3 --> U1
    B3 --> U2
    B3 --> U3
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/utils.py]()

## Core Attack Methods

The following table summarizes the primary attack methods implemented in CleverHans:

| Attack Method | Description | Key Parameters | File |
|---------------|-------------|----------------|------|
| Fast Gradient Method (FGSM) | Single-step attack that perturbs inputs in the direction of the gradient | `eps`, `norm` | [cleverhans/tf2/attacks/fast_gradient_method.py]() |
| Projected Gradient Descent (PGD) | Iterative attack that projects perturbations back onto an ε-ball | `eps`, `eps_iter`, `nb_iter`, `norm` | [cleverhans/tf2/attacks/projected_gradient_descent.py]() |
| Momentum Iterative Method (MIM) | Iterative attack that incorporates momentum to escape local optima | `eps`, `eps_iter`, `nb_iter`, `decay_factor` | [cleverhans/tf2/attacks/momentum_iterative_method.py]() |
| Basic Iterative Method (BIM) | Iterative version of FGSM with smaller step sizes | `eps`, `eps_iter`, `nb_iter` | [cleverhans/tf2/attacks/basic_iterative_method.py]() |
| Madry et al. | PGD with random initialization within the perturbation boundary | `eps`, `eps_iter`, `nb_iter`, `rand_init=True` | [cleverhans/tf2/attacks/madry_et_al.py]() |

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/attacks/momentum_iterative_method.py](), [cleverhans/tf2/attacks/basic_iterative_method.py](), [cleverhans/tf2/attacks/madry_et_al.py]()

## Attack Implementation Details

### Common Parameters and Structure

All attack implementations in CleverHans share a common parameter structure to ensure consistency:

```mermaid
graph LR
    A["Attack Function"] --> B["Model Function"]
    A --> C["Input Tensor"]
    A --> D["Epsilon Parameters"]
    A --> E["Norm Type"]
    A --> F["Clipping Parameters"]
    A --> G["Target Labels"]
    A --> H["Attack Direction"]
    A --> I["Method-specific Parameters"]
    
    B["Model Function"] --> B1["model_fn: callable"]
    C["Input Tensor"] --> C1["x: tensor"]
    D["Epsilon Parameters"] --> D1["eps: perturbation size"]
    D --> D2["eps_iter: step size"]
    E["Norm Type"] --> E1["norm: np.inf, 1, or 2"]
    F["Clipping Parameters"] --> F1["clip_min: minimum value"]
    F --> F2["clip_max: maximum value"]
    G["Target Labels"] --> G1["y: target labels"]
    H["Attack Direction"] --> H1["targeted: boolean"]
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-20](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-25](), [cleverhans/tf2/attacks/momentum_iterative_method.py:10-23]()

### Fast Gradient Method (FGSM)

The Fast Gradient Method, also known as Fast Gradient Sign Method (FGSM), is a single-step attack that perturbs the input in the direction of the gradient to maximize the loss:

```mermaid
sequenceDiagram
    participant User
    participant FGSM as "fast_gradient_method"
    participant Utils as "Utility Functions"
    
    User->>FGSM: Call with model_fn, x, eps, norm
    FGSM->>FGSM: Validate parameters
    FGSM->>Utils: compute_gradient(model_fn, loss_fn, x, y, targeted)
    Utils-->>FGSM: gradient
    FGSM->>Utils: optimize_linear(grad, eps, norm)
    Utils-->>FGSM: optimal_perturbation
    FGSM->>FGSM: x + optimal_perturbation
    FGSM->>FGSM: Apply clipping if needed
    FGSM-->>User: Return adversarial example
```

Key implementation details:
- Uses `compute_gradient` to calculate the gradient of the loss with respect to the input
- Uses `optimize_linear` to find the optimal perturbation direction
- Supports L1, L2, and L∞ norms for constraining the perturbation

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-79](), [cleverhans/tf2/utils.py:170-195](), [cleverhans/tf2/utils.py:198-242]()

### Projected Gradient Descent (PGD)

PGD is an iterative attack that repeatedly applies FGSM with small step sizes and projects the perturbation back onto an ε-ball:

```mermaid
sequenceDiagram
    participant User
    participant PGD as "projected_gradient_descent"
    participant FGSM as "fast_gradient_method"
    participant Utils as "Utility Functions"
    
    User->>PGD: Call with model_fn, x, eps, eps_iter, nb_iter, norm
    PGD->>PGD: Initialize perturbation (random or zero)
    PGD->>Utils: clip_eta(eta, norm, eps)
    Utils-->>PGD: clipped perturbation
    
    loop nb_iter times
        PGD->>FGSM: fast_gradient_method(model_fn, adv_x, eps_iter, norm)
        FGSM-->>PGD: adversarial example for current iteration
        PGD->>PGD: Calculate current perturbation (adv_x - x)
        PGD->>Utils: clip_eta(eta, norm, eps)
        Utils-->>PGD: clipped perturbation
        PGD->>PGD: Update adv_x = x + clipped_eta
        PGD->>PGD: Apply clipping if needed
    end
    
    PGD-->>User: Return final adversarial example
```

Key implementation details:
- Iteratively applies FGSM with smaller step size `eps_iter`
- Projects perturbation back onto ε-ball after each step using `clip_eta`
- Can be initialized with random noise for better optimization

Sources: [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138](), [cleverhans/tf2/utils.py:5-36]()

### Momentum Iterative Method (MIM)

MIM incorporates momentum into the iterative attack process to stabilize update directions and escape local optima:

```mermaid
sequenceDiagram
    participant User
    participant MIM as "momentum_iterative_method"
    participant Utils as "Utility Functions"
    
    User->>MIM: Call with model_fn, x, eps, eps_iter, nb_iter, norm, decay_factor
    MIM->>MIM: Initialize momentum = zeros_like(x)
    
    loop nb_iter times
        MIM->>Utils: compute_gradient(model_fn, loss_fn, adv_x, y, targeted)
        Utils-->>MIM: gradient
        MIM->>MIM: Normalize gradient
        MIM->>MIM: Update momentum = decay_factor * momentum + normalized_grad
        MIM->>Utils: optimize_linear(momentum, eps_iter, norm)
        Utils-->>MIM: optimal_perturbation
        MIM->>MIM: Update adv_x = adv_x + optimal_perturbation
        MIM->>Utils: clip_eta(adv_x - x, norm, eps)
        Utils-->>MIM: clipped perturbation
        MIM->>MIM: Update adv_x = x + clipped_eta
        MIM->>MIM: Apply clipping if needed
    end
    
    MIM-->>User: Return final adversarial example
```

Key implementation details:
- Maintains a momentum term that accumulates normalized gradients
- Uses decay factor to control the influence of previous gradients
- Won first place in NIPS 2017 adversarial attacks competition

Sources: [cleverhans/tf2/attacks/momentum_iterative_method.py:10-117]()

### Basic Iterative Method (BIM) and Madry et al.

BIM and Madry et al. are implemented as specialized wrappers around the PGD implementation:

- BIM is equivalent to PGD with `rand_init=False`
- Madry et al. is equivalent to PGD with `rand_init=True`

```mermaid
graph TD
    PGD["projected_gradient_descent"]
    BIM["basic_iterative_method"]
    Madry["madry_et_al"]
    
    BIM -->|"calls with rand_init=False"| PGD
    Madry -->|"calls with rand_init=True"| PGD
```

Sources: [cleverhans/tf2/attacks/basic_iterative_method.py:8-40](), [cleverhans/tf2/attacks/madry_et_al.py:8-39]()

## Common Attack Utilities

### Key Utility Functions

The attack implementations rely on several key utility functions:

| Function | Description | File Location |
|----------|-------------|--------------|
| `compute_gradient` | Calculates the gradient of the loss with respect to the input | [cleverhans/tf2/utils.py:170-195]() |
| `optimize_linear` | Determines the optimal perturbation direction based on the gradient | [cleverhans/tf2/utils.py:198-242]() |
| `clip_eta` | Clips the perturbation to stay within a specified norm ball | [cleverhans/tf2/utils.py:5-36]() |
| `random_lp_vector` | Generates random perturbations within a norm ball | [cleverhans/tf2/utils.py:68-117]() |

Sources: [cleverhans/tf2/utils.py]()

### Attack Perturbation Norms

CleverHans supports multiple norm constraints for adversarial perturbations:

```mermaid
graph LR
    subgraph "Perturbation Norms"
        Linf["L∞ Norm (Infinity)"]
        L1["L1 Norm"]
        L2["L2 Norm"]
    end
    
    Linf -->|"max perturbation"| Linf1["Max absolute change<br/>to any single element"]
    L1 -->|"sum of absolute values"| L11["Sum of absolute<br/>perturbation values"]
    L2 -->|"Euclidean distance"| L21["Square root of sum<br/>of squared perturbations"]
    
    subgraph "Implementation Support"
        S1["Well-supported in all attacks"]
        S2["Limited support"]
        S3["Supported in most attacks"]
    end
    
    Linf --> S1
    L1 --> S2
    L2 --> S3
```

Sources: [cleverhans/tf2/utils.py:5-36](), [cleverhans/tf2/utils.py:198-242]()

## Integration with Models

Attack functions in CleverHans take a `model_fn` as input, which is a callable that takes an input tensor and returns the model logits. This design allows for easy integration with models from different frameworks:

```mermaid
graph TD
    A["User Model"] --> B["model_fn Wrapper"]
    B --> C["Attack Function"]
    
    C --> D["Input Tensor x"]
    C --> E["Adversarial Example"]
    
    subgraph "Attack Process"
        D --> F["Forward Pass"]
        F --> G["Compute Loss"]
        G --> H["Compute Gradient"]
        H --> I["Optimize Perturbation"]
        I --> E
    end
```

The decoupled nature of the attack functions allows users to apply the same attack methods to different model architectures and frameworks with minimal code changes.

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-20](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-25](), [cleverhans/tf2/attacks/momentum_iterative_method.py:10-23]()

## Framework-Specific Implementations

While this page primarily documents the TensorFlow 2 implementations, CleverHans also provides equivalent attack implementations for PyTorch and JAX, following similar design patterns and interfaces.

The attack implementations are organized into framework-specific modules within the CleverHans library, with separate implementations for TensorFlow 2, PyTorch, and JAX to leverage the specific features and optimizations of each framework.

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/attacks/momentum_iterative_method.py](), [cleverhans/tf2/attacks/basic_iterative_method.py](), [cleverhans/tf2/attacks/madry_et_al.py]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/utils.py](cleverhans/utils.py)

</details>



## Purpose and Scope

This document describes the general-purpose utility functions provided by the CleverHans library that support various operations across attack implementations and other components. These functions handle common tasks like data processing, logging, collection management, and reporting, enabling the core functionality of attack and defense methods.

The utilities covered here are primarily found in the `cleverhans/utils.py` file and provide foundational support for the library. For information about attack-specific utility functions, see [Attack Implementations](#2).

## Overview of Utility Types

The CleverHans utility functions can be categorized into several distinct groups based on their functionality:

```mermaid
graph TD
    U["CleverHans Utilities"]
    U --> D["Data Processing Utilities"]
    U --> W["Wrapper Classes"]
    U --> L["Logging Utilities"]
    U --> C["Collection Handling"]
    U --> S["System Utilities"]
    
    D --> D1["batch_indices()"]
    D --> D2["to_categorical()"]
    D --> D3["other_classes()"]
    D --> D4["random_targets()"]
    D --> D5["deep_copy()"]
    
    W --> W1["_ArgsWrapper"]
    W --> W2["AccuracyReport"]
    W --> W3["TemporaryLogLevel"]
    
    L --> L1["set_log_level()"]
    L --> L2["get_log_level()"]
    L --> L3["create_logger()"]
    
    C --> C1["deterministic_dict()"]
    C --> C2["ordered_union()"]
    C --> C3["safe_zip()"]
    
    S --> S1["shell_call()"]
    S --> S2["CLEVERHANS_ROOT"]
```

Sources: [cleverhans/utils.py:1-386]()

## Data Processing Utilities

These functions handle common operations for manipulating data during the process of creating and evaluating adversarial examples.

### Batch Processing

The `batch_indices` function computes start and end indices for processing data in batches, which is essential for memory-efficient processing of large datasets.

```python
def batch_indices(batch_nb, data_length, batch_size):
    # Computes a batch start and end index
    # Returns a pair of (start, end) indices
```

The function handles edge cases where the last batch might not have enough samples by reusing some from the start.

Sources: [cleverhans/utils.py:76-95]()

### Class Manipulation

Several utilities help with class label manipulation, which is essential for targeted adversarial attacks:

- `to_categorical`: Converts integer class vectors to one-hot encoded binary class matrices
- `other_classes`: Returns a list of class indices excluding a specified class
- `random_targets`: Generates random target classes for targeted adversarial attacks

```mermaid
graph LR
    subgraph "Class Manipulation Flow"
        A["Integer Labels"]
        B["One-Hot Labels"]
        C["Excluded Classes"]
        D["Random Target Labels"]
        
        A --> |"to_categorical()"| B
        A --> |"other_classes()"| C
        A --> |"random_targets()"| D
        B --> |"random_targets()"| D
    end
```

Sources: [cleverhans/utils.py:98-181]()

## Wrapper Classes

CleverHans provides several utility classes that wrap data structures or provide convenient interfaces:

### _ArgsWrapper

A simple wrapper that allows attribute access to dictionary values, making parameter handling more intuitive.

```python
wrapper = _ArgsWrapper({"param1": 10, "param2": "value"})
print(wrapper.param1)  # Access like an attribute instead of dict key
```

Sources: [cleverhans/utils.py:40-52]()

### AccuracyReport

This class summarizes accuracy results from experiments involving clean and adversarial examples during both training and evaluation phases.

```python
report = AccuracyReport()
report.clean_train_clean_eval = 0.95  # 95% accuracy when trained and evaluated on clean examples
report.clean_train_adv_eval = 0.60    # 60% accuracy when trained on clean but evaluated on adversarial examples
```

The class tracks eight different accuracy metrics covering different combinations of:
- Clean vs adversarial training
- Clean vs adversarial evaluation
- Training vs test set

Sources: [cleverhans/utils.py:55-73]()

### TemporaryLogLevel

A context manager for temporarily changing the log level and automatically restoring it when exiting the context.

```python
with TemporaryLogLevel(logging.DEBUG, "cleverhans"):
    # Code executing with DEBUG log level
# After the block, log level returns to its previous value
```

Sources: [cleverhans/utils.py:258-277]()

## Logging Utilities

CleverHans provides functions for controlling and creating loggers:

- `set_log_level`: Sets the threshold level for the CleverHans logger
- `get_log_level`: Gets the current threshold for the CleverHans logger
- `create_logger`: Creates a logger object with proper formatting

```mermaid
graph TD
    subgraph "Logging System"
        A["create_logger()"]
        B["set_log_level()"]
        C["get_log_level()"]
        D["TemporaryLogLevel"]
        E["cleverhans Logger"]
        
        A --> E
        B --> E
        C --> E
        D --> |"temporarily modifies"| E
    end
```

Sources: [cleverhans/utils.py:240-296]()

## Collection Handling Utilities

These functions provide enhanced ways to work with Python collections:

### deterministic_dict

Returns a version of a dictionary that has consistent iteration order (using OrderedDict with sorted keys).

```python
result = deterministic_dict({"c": 3, "a": 1, "b": 2})
# Will always iterate in order: a, b, c
```

Sources: [cleverhans/utils.py:299-306]()

### ordered_union

Returns the union of two lists with deterministic ordering, unlike Python's set union.

```python
result = ordered_union([1, 2, 3], [3, 4, 5])
# Returns [1, 2, 3, 4, 5] consistently
```

Sources: [cleverhans/utils.py:309-322]()

### safe_zip

An enhanced version of Python's `zip` that returns a list (like Python 2's zip) and ensures all input iterables have the same length.

```python
# Will raise ValueError if lists have different lengths
result = safe_zip([1, 2, 3], ["a", "b", "c"])
```

Sources: [cleverhans/utils.py:325-336]()

## System Utilities

### shell_call

Executes shell commands with argument substitution, allowing for variable replacement in command tokens.

```python
# Executes "cp source.txt destination.txt"
shell_call(["cp", "${src}", "${dst}"], src="source.txt", dst="destination.txt")
```

Sources: [cleverhans/utils.py:339-374]()

### CLEVERHANS_ROOT

A constant that points to the root directory of the CleverHans library, useful for operations that need to reference files relative to the package location.

```python
# Example: Loading a file from the CleverHans root directory
file_path = os.path.join(CLEVERHANS_ROOT, "examples", "example_file.txt")
```

Sources: [cleverhans/utils.py:37]()

## Integration with CleverHans Components

The utility functions integrate with other CleverHans components to support the development and execution of adversarial attacks and defenses.

```mermaid
graph TD
    U["Utility Functions"]
    A["Attack Implementations"]
    D["Defense Implementations"]
    V["Visualization & Analysis"]
    C["Certification"]
    
    U --> |"support"| A
    U --> |"support"| D
    U --> |"support"| V
    U --> |"support"| C
    
    U1["Data Processing"] --> A
    U1 --> D
    
    U2["AccuracyReport"] --> V
    
    U3["Logging"] --> A
    U3 --> D
    U3 --> V
    U3 --> C
```

Sources: [cleverhans/utils.py:1-386]()

## Type Handling

CleverHans maintains a list of known numeric types for validation purposes:

```python
known_number_types = (
    int, float, np.float16, np.float32, np.float64,
    np.int8, np.int16, np.int32, np.int64,
    np.uint8, np.uint16, np.uint32, np.uint64
)
```

This list helps validate inputs and ensure type compatibility across different operations.

Sources: [cleverhans/utils.py:19-34]()

## Deprecated Functions

Several visualization functions in `utils.py` have been deprecated and moved to `cleverhans.plot.pyplot_image`:

- `pair_visual`
- `grid_visual`
- `get_logits_over_interval`
- `linear_extrapolation_plot`

These functions now exist as wrappers with warnings about their deprecation.

Sources: [cleverhans/utils.py:184-237]()

## Usage Examples

### Data Batching

```python
# Process a dataset with 1000 examples in batches of 100
data_length = 1000
batch_size = 100

for batch_nb in range(10):
    start, end = batch_indices(batch_nb, data_length, batch_size)
    # Process data[start:end]
```

### Creating Random Targets for Adversarial Attacks

```python
# For a 10-class classification problem
true_labels = np.array([0, 1, 2, 3, 4])  # Original class labels
nb_classes = 10

# Generate random target classes different from the true classes
target_labels = random_targets(true_labels, nb_classes)
# Result: One-hot encoded labels where each row is a random class != true class
```

### Using AccuracyReport

```python
# Create a new report
report = AccuracyReport()

# Record results
report.clean_train_clean_eval = 0.90  # 90% accuracy on clean examples with clean training
report.clean_train_adv_eval = 0.40   # 40% accuracy on adversarial examples with clean training
report.adv_train_adv_eval = 0.70     # 70% accuracy on adversarial examples with adversarial training

# These results can be used to evaluate robustness improvements
```

### Logging Control

```python
# Set log level to DEBUG for detailed output
set_log_level(logging.DEBUG)

# Temporarily use INFO level for a specific section
with TemporaryLogLevel(logging.INFO, "cleverhans"):
    # Code that should use INFO level logging
    pass

# Log level is automatically restored to DEBUG after the with block
```

---

# Page: Gradient-Based Attacks

# Gradient-Based Attacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/tf2/attacks/basic_iterative_method.py](cleverhans/tf2/attacks/basic_iterative_method.py)
- [cleverhans/tf2/attacks/fast_gradient_method.py](cleverhans/tf2/attacks/fast_gradient_method.py)
- [cleverhans/tf2/attacks/madry_et_al.py](cleverhans/tf2/attacks/madry_et_al.py)
- [cleverhans/tf2/attacks/momentum_iterative_method.py](cleverhans/tf2/attacks/momentum_iterative_method.py)
- [cleverhans/tf2/attacks/projected_gradient_descent.py](cleverhans/tf2/attacks/projected_gradient_descent.py)
- [cleverhans/tf2/utils.py](cleverhans/tf2/utils.py)
- [cleverhans/utils.py](cleverhans/utils.py)

</details>



This page documents the gradient-based adversarial attack methods implemented in the CleverHans library. Gradient-based attacks leverage the gradient of a model's loss function with respect to the input to craft adversarial examples - inputs that are subtly modified to cause misclassification while remaining perceptually similar to the original.

For information about utilities used by these attacks, see [Utility Functions](#2.1). For analysis tools to evaluate attack effectiveness, see [Analysis and Visualization](#3).

## Core Concepts

Gradient-based attacks are optimization-based methods that iteratively perturb input samples by using gradient information from the target model. These attacks generally follow this pattern:

1. Calculate the gradient of the loss with respect to the input
2. Determine an optimal perturbation direction based on the gradient
3. Apply the perturbation to the input
4. (For iterative attacks) Repeat steps 1-3 for multiple iterations

The perturbation is typically constrained by a norm budget (ε) to ensure the adversarial example remains similar to the original.

```mermaid
flowchart TD
    Input["Input x"] --> GradComp["Compute Gradient\nw.r.t Input"]
    GradComp --> OptPert["Determine Optimal\nPerturbation"]
    OptPert --> ApplyPert["Apply Perturbation\nto Input"]
    ApplyPert --> CheckNorm["Constrain to\nNorm Budget ε"]
    CheckNorm --> Output["Adversarial\nExample"]
    
    subgraph "Single-Step Attacks"
        FGSM["Fast Gradient\nMethod (FGSM)"]
    end
    
    subgraph "Iterative Attacks"
        BIM["Basic Iterative\nMethod"]
        PGD["Projected Gradient\nDescent"]
        MIM["Momentum Iterative\nMethod"]
        Madry["Madry et al.\nAttack"]
    end
    
    GradComp --> |"Uses"|CompGrad["compute_gradient()"]
    OptPert --> |"Uses"|OptLin["optimize_linear()"]
    CheckNorm --> |"Uses"|ClipEta["clip_eta()"]
```

Sources: [cleverhans/tf2/utils.py:170-195](), [cleverhans/tf2/utils.py:198-242](), [cleverhans/tf2/utils.py:5-36]()

## Attack Hierarchy and Relationships

CleverHans implements several gradient-based attacks with different characteristics. Some attacks build upon others or share underlying principles:

```mermaid
graph TD
    A["Base Attack"] --> FGSM["Fast Gradient Method\n(Single-Step)"]
    A --> Iterative["Iterative Attacks\n(Multi-Step)"]
    
    Iterative --> BIM["Basic Iterative Method\n(Kurakin et al. 2016)"]
    Iterative --> PGD["Projected Gradient Descent"]
    Iterative --> MIM["Momentum Iterative Method\n(Dong et al. 2017)"]
    
    BIM --> |"uses"| FGSM
    PGD --> |"uses"| FGSM
    PGD --> |"with random start"| Madry["Madry et al. Attack"]
    
    subgraph "Key Utility Functions"
        ComputeGradient["compute_gradient()"]
        OptimizeLinear["optimize_linear()"]
        ClipEta["clip_eta()"]
    end
    
    FGSM --> |"uses"| ComputeGradient
    FGSM --> |"uses"| OptimizeLinear
    
    BIM --> |"uses"| ClipEta
    PGD --> |"uses"| ClipEta
    MIM --> |"uses"| ClipEta
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py](), [cleverhans/tf2/attacks/projected_gradient_descent.py](), [cleverhans/tf2/attacks/basic_iterative_method.py](), [cleverhans/tf2/attacks/momentum_iterative_method.py](), [cleverhans/tf2/attacks/madry_et_al.py]()

## Fast Gradient Method (FGM/FGSM)

The Fast Gradient Method (FGM), also known as Fast Gradient Sign Method (FGSM) when used with the infinity norm, is a single-step attack that generates adversarial examples by taking a single step in the direction that maximizes the loss.

### Implementation Details

```mermaid
flowchart LR
    Input["Input x"] --> GetLabels["Get or Guess Labels"]
    GetLabels --> CompGrad["Compute Gradient\ncompute_gradient()"]
    CompGrad --> OptStep["Optimize Step\noptimize_linear()"]
    OptStep --> AddPert["Add Perturbation\nx + perturbation"]
    AddPert --> Clip["Clip to Valid Range\nif specified"]
    Clip --> Output["Adversarial Example"]
```

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-79]()

### Key Parameters

| Parameter | Description |
|-----------|-------------|
| `model_fn` | Callable that takes an input tensor and returns model logits |
| `x` | Input tensor to be perturbed |
| `eps` | Maximum perturbation size (epsilon) |
| `norm` | Order of the norm (np.inf, 1, or 2) |
| `loss_fn` | Loss function (default: sparse_softmax_cross_entropy_with_logits) |
| `y` | True labels or target labels (optional) |
| `targeted` | Whether the attack is targeted (default: False) |
| `clip_min/clip_max` | Min/max valid input values (optional) |

The implementation calculates the gradient using `compute_gradient()` and determines the optimal perturbation using `optimize_linear()`. The perturbation is then added to the original input and clipped if necessary.

Sources: [cleverhans/tf2/attacks/fast_gradient_method.py:9-79](), [cleverhans/tf2/utils.py:170-195](), [cleverhans/tf2/utils.py:198-242]()

## Iterative Attacks

While FGSM takes a single large step, iterative attacks take multiple smaller steps, often producing more effective adversarial examples. CleverHans implements several iterative gradient-based attacks.

### Basic Iterative Method (BIM)

BIM, proposed by Kurakin et al., applies FGSM multiple times with a smaller step size and clips the result after each step to ensure it stays within the specified epsilon-ball around the original image.

BIM is implemented as a special case of Projected Gradient Descent with `rand_init=False`.

Sources: [cleverhans/tf2/attacks/basic_iterative_method.py:8-40](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138]()

### Projected Gradient Descent (PGD)

PGD generalizes BIM by:
1. Optionally starting from a random point within the epsilon-ball
2. Supporting different norms (L∞, L2)
3. Providing more control over step sizes and iterations

```mermaid
flowchart TD
    Input["Input x"] --> InitPoint["Initialize Starting Point\n(Random or Original)"]
    InitPoint --> FGM["Apply FGM Step\nwith eps_iter"]
    FGM --> ClipEta["Clip to eps-ball\nusing clip_eta()"]
    ClipEta --> ClipValid["Clip to Valid Range\nif specified"]
    ClipValid --> CheckIter{{"Iteration\nComplete?"}}
    CheckIter -->|"No"| FGM
    CheckIter -->|"Yes"| Output["Adversarial Example"]
```

Sources: [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138]()

### Key Parameters for Iterative Attacks

| Parameter | BIM | PGD | MIM | Madry |
|-----------|-----|-----|-----|-------|
| `eps` | Maximum perturbation | Maximum perturbation | Maximum perturbation | Maximum perturbation |
| `eps_iter` | Step size per iteration | Step size per iteration | Step size per iteration | Step size per iteration |
| `nb_iter` | Number of iterations | Number of iterations | Number of iterations | Number of iterations |
| `norm` | Norm constraint (np.inf, 2) | Norm constraint (np.inf, 2) | Norm constraint (np.inf, 1, 2) | Norm constraint (np.inf, 2) |
| `rand_init` | False | Optional | N/A | True |
| `decay_factor` | N/A | N/A | Momentum decay factor | N/A |

Sources: [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138](), [cleverhans/tf2/attacks/basic_iterative_method.py:8-40](), [cleverhans/tf2/attacks/momentum_iterative_method.py:10-117](), [cleverhans/tf2/attacks/madry_et_al.py:8-39]()

### Momentum Iterative Method (MIM)

MIM, proposed by Dong et al., adds momentum to the iterative process to stabilize update directions and escape local maxima. This method won competitions at NIPS 2017 for both non-targeted and targeted adversarial attacks.

```mermaid
flowchart TD
    Input["Input x"] --> InitMomentum["Initialize Momentum\nto Zeros"]
    InitMomentum --> Grad["Compute Gradient"]
    Grad --> NormGrad["Normalize Gradient"]
    NormGrad --> UpdateMom["Update Momentum\nmomentum = decay_factor * momentum + grad"]
    UpdateMom --> OptStep["Optimize Step\noptimize_linear()"]
    OptStep --> AddPert["Add Perturbation\nto Current Point"]
    AddPert --> ClipEta["Clip to eps-ball\nusing clip_eta()"]
    ClipEta --> ClipValid["Clip to Valid Range\nif specified"]
    ClipValid --> CheckIter{{"Iteration\nComplete?"}}
    CheckIter -->|"No"| Grad
    CheckIter -->|"Yes"| Output["Adversarial Example"]
```

The key distinction is the momentum accumulation:
```python
momentum = decay_factor * momentum + normalized_grad
```

Sources: [cleverhans/tf2/attacks/momentum_iterative_method.py:10-117]()

### Madry et al. Attack

The Madry et al. attack is essentially PGD with random initialization, often considered a strong baseline for adversarial robustness evaluation. In CleverHans, it's implemented as a wrapper around PGD with `rand_init=True`.

Sources: [cleverhans/tf2/attacks/madry_et_al.py:8-39](), [cleverhans/tf2/attacks/projected_gradient_descent.py:10-138]()

## Core Utility Functions

The gradient-based attacks rely on several key utility functions:

### compute_gradient()

```python
@tf.function
def compute_gradient(model_fn, loss_fn, x, y, targeted):
    """Computes the gradient of the loss with respect to the input tensor."""
    with tf.GradientTape() as g:
        g.watch(x)
        loss = loss_fn(labels=y, logits=model_fn(x))
        if targeted:  # Minimize loss of target label vs maximize loss of correct label
            loss = -loss
    grad = g.gradient(loss, x)
    return grad
```

This function uses TensorFlow's automatic differentiation to calculate the gradient of the loss with respect to the input. For targeted attacks, it negates the loss to make the optimizer move toward the target class instead of away from the correct class.

Sources: [cleverhans/tf2/utils.py:170-195]()

### optimize_linear()

```python
def optimize_linear(grad, eps, norm=np.inf):
    """Solves for the optimal input to a linear function under a norm constraint."""
    # [implementation details...]
```

This function determines the optimal perturbation direction that maximizes the linear approximation of the loss under a given norm constraint. For:
- L∞ norm: Takes the sign of the gradient (FGSM)
- L1 norm: Puts all weight on the maximum component
- L2 norm: Normalizes the gradient

Sources: [cleverhans/tf2/utils.py:198-242]()

### clip_eta()

```python
def clip_eta(eta, norm, eps):
    """Helper function to clip the perturbation to epsilon norm ball."""
    # [implementation details...]
```

This function constrains perturbations to lie within the specified epsilon-norm ball, ensuring adversarial examples don't deviate too much from original inputs.

Sources: [cleverhans/tf2/utils.py:5-36]()

## Framework Support

The files shown primarily implement TensorFlow 2 versions of the attacks. CleverHans also supports PyTorch and JAX implementations of many of these attacks, following similar principles but adapted to each framework's API.

## Usage Example

Here's a simplified example of how to use the Fast Gradient Method in TensorFlow 2:

```python
import tensorflow as tf
from cleverhans.tf2.attacks.fast_gradient_method import fast_gradient_method

# Create model and load data
model = create_model()
x_test, y_test = load_test_data()

# Generate adversarial examples
eps = 0.3  # Maximum perturbation
adv_x = fast_gradient_method(
    model_fn=model,
    x=x_test,
    eps=eps,
    norm=np.inf,
    clip_min=0.0,
    clip_max=1.0,
    y=y_test,
    targeted=False
)

# Evaluate model on adversarial examples
adv_accuracy = tf.reduce_mean(
    tf.cast(tf.equal(tf.argmax(model(adv_x), axis=1), y_test), tf.float32)
)
```

For iterative attacks like PGD, additional parameters like `eps_iter` and `nb_iter` would be specified.

## Further Reading

- For implementation of non-gradient-based attacks, see other sections of the Attack Implementations documentation.
- For evaluating attack effectiveness, see [Analysis and Visualization](#3).
- For defending against these attacks, techniques like adversarial training can be implemented using these attack functions.

---

# Page: Analysis and Visualization

# Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/plot/image.py](cleverhans/plot/image.py)
- [cleverhans/plot/success_fail.py](cleverhans/plot/success_fail.py)

</details>



This page documents the tools and utilities provided by CleverHans for analyzing and visualizing the results of adversarial attacks. This includes components for generating success-failure curves and tools for image visualization. For information about specific attack implementations, see [Attack Implementations](#2).

## Component Overview

The analysis and visualization components in CleverHans provide essential tools for evaluating and understanding the performance of adversarial attacks and defenses.

```mermaid
graph TD
    A["Analysis & Visualization"]
    A --> B["Success-Failure Curves"]
    A --> C["Image Visualization"]
    
    B --> B1["plot_report_from_path()"]
    B --> B2["plot_report()"]
    B --> B3["make_curve()"]
    
    C --> C1["show()"]
    C --> C2["save()"]
    C --> C3["as_pil()"]
    C --> C4["make_grid()"]
    
    B1 -- "uses" --> B2
    B2 -- "uses" --> B3
```

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317](), [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

## Success-Failure Curves

Success-failure curves are a key visualization technique for evaluating adversarial robustness. They show the trade-off between a model's performance on clean examples (success rate) and its vulnerability to adversarial examples (failure rate) across different confidence thresholds.

### Concept and Purpose

Success-failure curves help answer the question: "How does setting a confidence threshold affect both legitimate user experience and security against adversarial attacks?"

```mermaid
graph LR
    A["Confidence Report"] --> B["make_curve()"]
    B --> C["Curve Data"]
    C --> D["plot_report()"]
    D --> E["Success-Failure Curve Visualization"]
    
    subgraph "Curve Components"
        F["success_optimal"]
        G["fail_optimal"]
        H["success_bounded"]
        I["fail_lower_bound"]
        J["fail_upper_bound"]
    end
    
    C --> F
    C --> G
    C --> H
    C --> I
    C --> J
```

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Key Functions

1. **`plot_report_from_path`**: Loads a confidence report from disk and plots a success-failure curve.
   - Parameters:
     - `path`: File path to the stored confidence report
     - `success_name`: Key in the report for measuring success rate (default: "clean")
     - `fail_names`: Keys for measuring failure rate (default: ("mc", "bundled"))
     - `is_max_confidence`: Whether to treat the data as the output of a maximum confidence attack

2. **`plot_report`**: Plots a success-failure curve from an already loaded confidence report.

3. **`make_curve`**: Creates the data points for a success-failure curve from a confidence report.
   - Returns five arrays:
     - `fail_optimal`: Failure rates for thresholds ≥ 0.5
     - `success_optimal`: Success rates for thresholds ≥ 0.5
     - `fail_lower_bound`: Lower bound on failure rates for thresholds < 0.5
     - `fail_upper_bound`: Upper bound on failure rates for thresholds < 0.5
     - `success_bounded`: Success rates for thresholds < 0.5

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Understanding the Curve

```mermaid
graph TD
    A["Success-Failure Curve"] --> B["Optimal Region (t ≥ 0.5)"]
    A --> C["Bounded Region (t < 0.5)"]
    
    B --> D["Solid Line"]
    C --> E["Dashed Lines (Upper/Lower Bounds)"]
    
    F["X-Axis: Failure Rate on Adversarial Examples"]
    G["Y-Axis: Success Rate on Clean Examples"]
    
    H["High Confidence Threshold"] --> I["High Success Rate"]
    H --> J["High Failure Rate"]
    
    K["Low Confidence Threshold"] --> L["Low Success Rate"]
    K --> M["Low Failure Rate"]
```

Sources: [cleverhans/plot/success_fail.py:100-118]()

The success-failure curve is divided into two regions:
- **Optimal Region (t ≥ 0.5)**: For thresholds greater than or equal to 0.5, the curve represents the optimal trade-off between success and failure rates (drawn with solid lines).
- **Bounded Region (t < 0.5)**: For thresholds less than 0.5, the curve represents upper and lower bounds on the failure rate (drawn with dashed lines).

The x-axis shows the failure rate on adversarial examples, while the y-axis shows the success rate on clean examples. Each point on the curve corresponds to a different confidence threshold value.

## Image Visualization

CleverHans provides tools for visualizing images, which is particularly useful for examining adversarial examples and comparing them with their clean counterparts.

```mermaid
graph TD
    A["NumPy ndarray"] --> B["as_pil()"]
    B --> C["PIL Image"]
    C --> D["save()"] 
    C --> E["show()"]
    
    F["Image Batch"] --> G["make_grid()"]
    G --> H["Grid Image"]
    H --> D
    H --> E
    
    subgraph "Image Processing"
        I["Normalize"]
        J["Convert to uint8"]
    end
    
    B --> I
    I --> J
    J --> C
```

Sources: [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

### Key Functions

1. **`show`**: Displays an image from a numpy ndarray.
   - Parameters:
     - `ndarray`: The image as a numpy array
     - `min_val`/`max_val`: Optional, minimum/maximum pixel values to properly normalize the image

2. **`save`**: Saves an image to the filesystem.
   - Parameters:
     - `path`: File path to save the image
     - `ndarray`: The image as a numpy array
     - `min_val`/`max_val`: Optional normalization parameters

3. **`as_pil`**: Converts a numpy ndarray to a PIL Image object.
   - Handles different pixel value ranges: [0, 1], [-1, 1], [0, 255]
   - Supports both grayscale and RGB images

4. **`make_grid`**: Arranges a batch of images into a grid.
   - Useful for visualizing multiple examples at once
   - Takes a 4D array (batch_size, rows, cols, channels) and returns a single 2D grid image

Sources: [cleverhans/plot/image.py:14-30](), [cleverhans/plot/image.py:33-45](), [cleverhans/plot/image.py:48-110](), [cleverhans/plot/image.py:113-142]()

## Integration with Attack Evaluation

The analysis and visualization tools integrate with the attack implementations to provide a comprehensive framework for evaluating adversarial robustness.

```mermaid
graph TD
    A["Model Training"] --> B["Attack Implementation"]
    B --> C["Generate Adversarial Examples"]
    C --> D["Confidence Report Generation"]
    D --> E["Analysis & Visualization"]
    
    E --> F["Success-Failure Curves"]
    E --> G["Image Visualization"]
    
    F --> H["Evaluate Robustness"]
    G --> I["Inspect Adversarial Examples"]
    
    H --> J["Model Improvement"]
    I --> J
    J --> A
```

Sources: [cleverhans/plot/success_fail.py](), [cleverhans/plot/image.py]()

### Workflow Example

A typical workflow for analyzing adversarial robustness might involve:

1. Training a model on clean data
2. Generating adversarial examples using attack implementations
3. Creating a confidence report that evaluates model performance on both clean and adversarial examples
4. Using `plot_report_from_path` to visualize the success-failure curve
5. Using image visualization tools to examine specific adversarial examples
6. Analyzing results to improve model robustness
7. Repeating the process with improved defenses

## Confidence Reports

The success-failure curve visualization relies on confidence reports, which contain information about model predictions on both clean and adversarial examples.

| Key Component | Description |
|---------------|-------------|
| `success_name` | Key in the report for clean examples (default: "clean") |
| `fail_names` | Keys for adversarial examples (default: ("mc", "bundled")) |
| `confidence` | Model confidence scores for each example |
| `correctness` | Boolean values indicating whether predictions were correct |

Sources: [cleverhans/plot/success_fail.py:128-172](), [cleverhans/plot/success_fail.py:195-213]()

The confidence report structure has evolved over time, with the current version using class-based reports rather than dictionary-based reports. The visualization tools support both formats for backward compatibility.

## Summary

The analysis and visualization tools in CleverHans provide essential capabilities for evaluating and understanding adversarial attacks and defenses. The success-failure curves offer a comprehensive view of model robustness across different confidence thresholds, while the image visualization tools allow for detailed inspection of adversarial examples. Together, these components enable researchers and practitioners to thoroughly analyze the vulnerability of machine learning systems to adversarial examples.

---

# Page: Success-Failure Curves

# Success-Failure Curves

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/plot/image.py](cleverhans/plot/image.py)
- [cleverhans/plot/success_fail.py](cleverhans/plot/success_fail.py)

</details>



## Purpose and Scope

This document explains success-failure curves in the CleverHans library, which are used to evaluate the effectiveness of adversarial attacks against machine learning models. Success-failure curves provide a way to visualize the trade-off between a model's performance on clean examples and its vulnerability to adversarial examples across different confidence thresholds.

For information about other visualization tools in CleverHans, see [Analysis and Visualization](#3).

## What Are Success-Failure Curves?

Success-failure curves plot the relationship between two key metrics:

1. **Success rate on clean examples**: The proportion of clean examples that are correctly classified by the model with confidence above a threshold.
2. **Failure rate on adversarial examples**: The proportion of adversarial examples that fool the model (i.e., cause misclassification) with confidence above a threshold.

By varying the confidence threshold, we obtain different points on the curve, allowing us to analyze how raising the threshold affects both metrics.

Sources: [cleverhans/plot/success_fail.py:1-4](), [cleverhans/plot/success_fail.py:120-121]()

## Curve Generation and Interpretation

### Curve Components

A success-failure curve consists of two main parts:

1. **Optimal region (t ≥ 0.5)**: For thresholds above 0.5, the MaxConfidence attack procedure is considered optimal (assuming good optimization). This is plotted as a solid line.

2. **Bounded region (t < 0.5)**: For thresholds below 0.5, the MaxConfidence procedure provides upper and lower bounds rather than exact values. This is plotted as dashed lines.

```mermaid
graph TD
    subgraph "Success-Failure Curve Components"
        A["Confidence Report"] --> B["make_curve()"]
        B --> C["Optimal Region\n(t ≥ 0.5)"]
        B --> D["Bounded Region\n(t < 0.5)"]
        C --> E["Solid Line Plot"]
        D --> F["Dashed Line Plot"]
        E --> G["Final\nSuccess-Failure\nCurve"]
        F --> G
    end
```

Sources: [cleverhans/plot/success_fail.py:40-53](), [cleverhans/plot/success_fail.py:98-118]()

### Data Processing Flow

The library processes confidence reports to generate success-failure curves through several steps:

```mermaid
flowchart TD
    A["Confidence Report"] --> B["Extract Success/Fail Results"]
    B --> C["Process Examples by Confidence"]
    C --> D["Generate Points for Curve"]
    D --> E["Plot Curve"]
    
    subgraph "Curve Components"
        F["fail_optimal/success_optimal\n(t ≥ 0.5)"]
        G["fail_lower_bound/fail_upper_bound\n(t < 0.5)"]
        H["success_bounded\n(t < 0.5)"]
    end
    
    D --> F
    D --> G
    D --> H
    F --> E
    G --> E
    H --> E
```

Sources: [cleverhans/plot/success_fail.py:128-317]()

## Key Functions and Usage

### Main Functions

The success-failure curve functionality is implemented in the `cleverhans/plot/success_fail.py` file, which provides the following key functions:

1. `plot_report_from_path(path, success_name, fail_names, ...)`: Loads a confidence report from disk and plots the success-failure curve.
2. `plot_report(report, success_name, fail_names, ...)`: Plots a success-failure curve from an in-memory confidence report.
3. `make_curve(report, success_name, fail_names)`: Processes a confidence report to generate the data for a success-failure curve.

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Function Parameter Details

```mermaid
classDiagram
    class plot_report_from_path {
        +path: string
        +success_name: string
        +fail_names: tuple
        +label: string
        +is_max_confidence: bool
        +linewidth: float
        +plot_upper_bound: bool
    }
    
    class plot_report {
        +report: dict/object
        +success_name: string
        +fail_names: tuple
        +label: string
        +is_max_confidence: bool
        +linewidth: float
        +plot_upper_bound: bool
    }
    
    class make_curve {
        +report: dict/object
        +success_name: string
        +fail_names: tuple
        returns fail_optimal: list
        returns success_optimal: list
        returns fail_lower_bound: list
        returns fail_upper_bound: list
        returns success_bounded: list
    }
    
    plot_report_from_path --> plot_report: calls
    plot_report --> make_curve: calls
```

Sources: [cleverhans/plot/success_fail.py:19-66](), [cleverhans/plot/success_fail.py:69-126](), [cleverhans/plot/success_fail.py:128-317]()

### Parameter Descriptions

- **path**: File path for the stored confidence report.
- **report**: A confidence report object containing model predictions.
- **success_name**: Key in the report for data used to measure success rate (default: "clean").
- **fail_names**: Keys in the report for data used to measure failure rate (default: ("mc", "bundled")).
- **label**: Optional name to use for the curve in the plot legend.
- **is_max_confidence**: If True, treat the data as the output of a MaxConfidence attack procedure.
- **linewidth**: Thickness of the line in the plot.
- **plot_upper_bound**: Whether to include upper bound on error rate in the plot.

Sources: [cleverhans/plot/success_fail.py:28-55](), [cleverhans/plot/success_fail.py:78-87]()

## Confidence Report Format

The confidence report is expected to contain results for clean examples and adversarial examples. The library supports both old dictionary-style reports and newer class-based reports:

```mermaid
classDiagram
    class OldDictionaryReport {
        +success_name: dict
        +fail_name: dict
        success_name --> all_probs: list
        success_name --> correctness_mask: list
        fail_name --> all_probs: list
        fail_name --> correctness_mask: list
    }
    
    class IntermediateDictionaryReport {
        +success_name: dict
        +fail_name: dict
        success_name --> confidence: list
        success_name --> correctness: list
        fail_name --> confidence: list
        fail_name --> correctness: list
    }
    
    class CurrentClassReport {
        +success_name: object
        +fail_name: object
        success_name --> confidence: list
        success_name --> correctness: list
        fail_name --> confidence: list
        fail_name --> correctness: list
    }
```

Sources: [cleverhans/plot/success_fail.py:180-214]()

## Example Usage

To generate and plot a success-failure curve from a confidence report file:

```python
from cleverhans.plot.success_fail import plot_report_from_path

# Plot a success-failure curve from a confidence report file
plot_report_from_path(
    path="path/to/confidence_report.pkl",
    success_name="clean",
    fail_names=("mc", "bundled"),
    label="Model A",
    is_max_confidence=True
)

# Add axes labels and show the plot
from matplotlib import pyplot as plt
plt.xlabel("Failure rate on adversarial examples")
plt.ylabel("Success rate on clean examples")
plt.legend()
plt.grid(True)
plt.show()
```

## Interpreting Success-Failure Curves

### Example Curve

```mermaid
graph LR
    subgraph "Success-Failure Curve Example"
        A["1.0"] --"Decreasing Threshold"--> B["0.5"] --"Decreasing Threshold"--> C["0.0"]
        
        style A fill:white
        style B fill:white
        style C fill:white
    end
```

The curve shows the trade-off between:
- **x-axis**: Failure rate on adversarial examples
- **y-axis**: Success rate on clean examples

As you move from right to left along the curve:
1. The confidence threshold increases
2. Success rate on clean examples decreases
3. Failure rate on adversarial examples decreases

### Interpretation Guidelines

1. **Optimal Region (t ≥ 0.5)**: Solid line representing actual performance.
2. **Bounded Region (t < 0.5)**: Dashed lines representing bounds on performance.
3. **Area Under the Curve**: Higher area indicates better robustness.
4. **Curve Shape**: Ideally, the curve should be pushed toward the upper-left corner, indicating high success on clean examples and low failure on adversarial examples.

Sources: [cleverhans/plot/success_fail.py:40-53](), [cleverhans/plot/success_fail.py:132-159]()

## Technical Implementation Details

### Curve Generation Algorithm

The `make_curve` function processes example confidence values to generate curve data:

1. Sort all examples by confidence (highest first)
2. Start with a threshold t = 1 (nothing covered)
3. Decrease the threshold to include examples one by one
4. For each threshold, calculate:
   - Success rate on clean examples
   - Failure rate on adversarial examples
5. Track the optimal (t ≥ 0.5) and bounded (t < 0.5) regions separately
6. Add extra points to ensure the curve is maximally pessimistic

Sources: [cleverhans/plot/success_fail.py:128-317]()

### Special Considerations

1. **Handling Ties**: Examples with the same confidence are processed together.
2. **Maximally Pessimistic Plotting**: Extra points are added to ensure linear interpolation never overestimates failure rates.
3. **Error Bounds**: When t < 0.5, the function calculates both lower and upper bounds on failure rates.

Sources: [cleverhans/plot/success_fail.py:252-308](), [cleverhans/plot/success_fail.py:270-277]()

## Conclusion

Success-failure curves provide a comprehensive visualization of model robustness against adversarial examples, showing the trade-off between performance on clean and adversarial data. They help identify the optimal confidence threshold for deployment and compare different defense mechanisms.

---

# Page: Certification

# Certification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/experimental/certification/README.md](cleverhans/experimental/certification/README.md)
- [cleverhans/experimental/certification/__init__.py](cleverhans/experimental/certification/__init__.py)
- [cleverhans/experimental/certification/certify.py](cleverhans/experimental/certification/certify.py)
- [cleverhans/experimental/certification/dual_formulation.py](cleverhans/experimental/certification/dual_formulation.py)
- [cleverhans/experimental/certification/optimization.py](cleverhans/experimental/certification/optimization.py)
- [cleverhans/experimental/certification/tests/dual_formulation_test.py](cleverhans/experimental/certification/tests/dual_formulation_test.py)
- [cleverhans/experimental/certification/tests/optimization_test.py](cleverhans/experimental/certification/tests/optimization_test.py)
- [cleverhans/experimental/certification/utils.py](cleverhans/experimental/certification/utils.py)

</details>



## Purpose and Scope

The Certification module in CleverHans provides methods to mathematically verify the adversarial robustness of neural networks. Unlike empirical testing with specific attack algorithms, certification offers provable guarantees that a neural network is robust against all possible adversarial examples within a defined perturbation bound. This page documents the dual optimization-based certification approach implemented in CleverHans, which can mathematically prove that no adversarial examples exist within an ε-ball around a given input.

Sources: [cleverhans/experimental/certification/README.md:1-5](), [cleverhans/experimental/certification/dual_formulation.py:1-2](), [cleverhans/experimental/certification/optimization.py:1]()

## Overview of Certification Framework

The certification framework in CleverHans is based on a dual optimization approach that reformulates the verification problem into finding the minimum value of a particular objective function. If this minimum value is negative, the network is vulnerable to adversarial examples; otherwise, it is provably robust.

### Certification System Architecture

```mermaid
graph TD
    subgraph "Certification Framework"
        A["Certify Process"] --> B["DualFormulation"]
        A --> C["Optimization"]
        B --> D["Matrix Operations"]
        B --> E["Bounds Computation"]
        C --> F["Eigenvalue Computation"]
        C --> G["Gradient Optimization"]
        D --> H["PSD Matrix Products"]
        F --> I["Lanczos Algorithm"]
    end

    A --> J["Neural Network Parameters"]
    A --> K["Test Input"]
    A --> L["Perturbation Bound (ε)"]
    
    G --> M["Certificate of Robustness"]
```

Sources: [cleverhans/experimental/certification/certify.py:1-166](), [cleverhans/experimental/certification/dual_formulation.py:29-35](), [cleverhans/experimental/certification/optimization.py:21-23]()

## Core Components

The certification system consists of three main components:

1. **Dual Formulation**: Constructs the mathematical formulation of the certification problem
2. **Optimization**: Solves the dual optimization problem to find a certificate of robustness
3. **Utilities**: Provides helper functions for eigenvalue computation and dual variable initialization

### Component Relationships

```mermaid
graph LR
    subgraph "Client Code"
        A["certify.py"]
    end
    
    subgraph "Core Components"
        B["DualFormulation"]
        C["Optimization"]
        D["Utils"]
    end
    
    A --> B
    A --> C
    B --> D
    C --> B
    C --> D
    
    B --> B1["dual_formulation.py"]
    C --> C1["optimization.py"]
    D --> D1["utils.py"]
```

Sources: [cleverhans/experimental/certification/certify.py:11-14](), [cleverhans/experimental/certification/optimization.py:14]()

## Dual Formulation

The `DualFormulation` class creates the dual objective function and provides access to matrix-vector products for PSD (positive semi-definite) matrices constrained in the optimization problem.

### Key Features

- Computes bounds on network activations for the input region
- Constructs the unconstrained objective function for optimization
- Provides efficient matrix-vector product operations
- Projects dual variables onto the feasible set

### Mathematical Structure

```mermaid
graph TD
    subgraph "DualFormulation"
        A["Layer Bounds Computation"] --> B["Objective Construction"]
        B --> C1["Scalar Term (f)"]
        B --> C2["Vector Term (g)"]
        B --> C3["Matrix Term (H)"]
        C1 --> D["Unconstrained Objective"]
        C2 --> D
        C3 --> D
        D --> E["Certificate Computation"]
    end
    
    subgraph "Matrix Operations"
        F["get_psd_product"] --> G["Matrix-Vector Products"]
        H["get_full_psd_matrix"] --> I["Explicit PSD Matrix Construction"]
        J["get_h_product"] --> G
        K["get_lanczos_eig"] --> L["Minimum Eigenvalue Computation"]
    end
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:29-62](), [cleverhans/experimental/certification/dual_formulation.py:291-352](), [cleverhans/experimental/certification/dual_formulation.py:416-443]()

### Dual Variables

The dual formulation uses several sets of dual variables:

| Variable | Description | Shape |
|----------|-------------|-------|
| `lambda_pos` | Non-negative variables for ReLU linear regions | List of tensors, one per layer |
| `lambda_neg` | Variables for negative components | List of tensors, one per layer |
| `lambda_quad` | Variables for quadratic terms | List of tensors, one per layer |
| `lambda_lu` | Variables for lower/upper bound constraints | List of tensors, one per layer |
| `nu` | Scalar variable for objective scaling | Scalar |

Sources: [cleverhans/experimental/certification/dual_formulation.py:153-157](), [cleverhans/experimental/certification/utils.py:47-94]()

## Optimization Process

The `Optimization` class sets up and runs the optimization of the dual formulation to find a certificate of robustness.

### Optimization Workflow

```mermaid
flowchart TD
    A["Initialize Optimization Parameters"] --> B["Prepare Objective Function"]
    B --> C["Run Outer Loop"]
    C --> D["Initialize Eigenvector"]
    D --> E["Run Inner Loop"]
    E --> F["Compute Minimum Eigenvalue"]
    F --> G["Update Dual Variables"]
    G --> H["Project Dual Variables"]
    H --> I{Check for Certificate}
    I -- "Yes" --> J["Return Certificate"]
    I -- "No" --> K["Update Parameters"]
    K --> E
    E --> L{Inner Loop Done?}
    L -- "Yes" --> M["Update Penalty/Learning Rate"]
    M --> C
    L -- "No" --> F
    C --> N{Outer Loop Done?}
    N -- "Yes" --> O["No Certificate Found"]
    N -- "No" --> D
```

Sources: [cleverhans/experimental/certification/optimization.py:363-424](), [cleverhans/experimental/certification/optimization.py:257-361]()

### Key Optimization Functions

- `run_optimization()`: Main function that runs the optimization process
- `run_one_step()`: Performs one step of gradient descent for optimization
- `get_min_eig_vec_proxy()`: Computes the minimum eigenvalue and corresponding eigenvector
- `prepare_for_optimization()`: Sets up the TensorFlow operations for optimization

Sources: [cleverhans/experimental/certification/optimization.py:151-202](), [cleverhans/experimental/certification/optimization.py:257-361](), [cleverhans/experimental/certification/optimization.py:363-424]()

## Eigenvalue Computation

Computing minimum eigenvalues is a critical part of the certification process. CleverHans supports several methods:

### Methods for Eigenvalue Computation

| Method | Description | Implementation |
|--------|-------------|----------------|
| TF | Uses TensorFlow's built-in eigendecomposition | `tf_min_eig_vec()` and `tf_smooth_eig_vec()` |
| SCIPY | Uses SciPy's sparse eigenvalue computation | `get_scipy_eig_vec()` |
| LZS | Uses Lanczos algorithm for minimum eigenvalue | `construct_lanczos_params()` |

Sources: [cleverhans/experimental/certification/optimization.py:58-115](), [cleverhans/experimental/certification/utils.py:228-326]()

### Lanczos Algorithm Implementation

The Lanczos algorithm is implemented in `tf_lanczos_smallest_eigval` function to efficiently compute the smallest eigenvalue and corresponding eigenvector of large matrices by using only matrix-vector products.

Sources: [cleverhans/experimental/certification/utils.py:228-326]()

## Usage

The certification process is executed using the `certify.py` script, which handles:

1. Loading neural network parameters from a checkpoint
2. Configuring optimization parameters
3. Running the certification process
4. Reporting whether the network is certifiably robust

### Example Command

```
python cleverhans/experimental/certification/certify.py \
  --checkpoint "model.ckpt" \
  --model_json "model.json" \
  --test_input "image.npy" \
  --true_class 4 \
  --adv_class 5 \
  --epsilon 0.2
```

Sources: [cleverhans/experimental/certification/README.md:15-36](), [cleverhans/experimental/certification/certify.py:18-77]()

### Configuration Parameters

The certification process has numerous configuration parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `init_nu` | Initialization of nu variable | 300.0 |
| `init_penalty` | Initial penalty value | 100.0 |
| `small_eig_num_steps` | Number of eigenvalue steps in intermediate iterations | 500 |
| `large_eig_num_steps` | Number of eigenvalue steps in outer iterations | 5000 |
| `inner_num_steps` | Number of steps in inner loop | 600 |
| `outer_num_steps` | Number of steps in outer loop | 10 |
| `beta` | Multiplicative factor to increase penalty | 2 |
| `eig_learning_rate` | Learning rate for eigenvalue computation | 0.001 |
| `optimizer` | Optimizer type (adam, adagrad, momentum, gd) | "adam" |
| `init_learning_rate` | Initial learning rate | 0.1 |

Sources: [cleverhans/experimental/certification/certify.py:18-77](), [cleverhans/experimental/certification/optimization.py:31-41]()

## Mathematical Background

The certification approach is based on a dual optimization formulation where:

1. The goal is to prove that no adversarial example exists within a bounded perturbation region
2. This is formulated as an optimization problem where we seek to minimize an objective function
3. If the minimum value is negative, an adversarial example exists; otherwise, the network is robust
4. The optimization requires computing minimum eigenvalues of PSD matrices to ensure feasibility

### Dual Variables and Constraints

The dual variables (`lambda_pos`, `lambda_neg`, `lambda_quad`, `lambda_lu`, and `nu`) are subject to various constraints:

- `lambda_pos` is non-negative for switch indices, unconstrained for positive indices, and zero for negative indices
- `lambda_neg` has similar constraints based on activation patterns
- `lambda_quad` is only non-zero and positive for switch indices
- `lambda_lu` is always non-negative

Sources: [cleverhans/experimental/certification/optimization.py:204-247]()

## Implementation Details

### PSD Matrix Product Implementation

The PSD matrix product is implemented efficiently using vector operations rather than explicit matrix construction:

```mermaid
graph LR
    A["Input Vector"] --> B["Split into Alpha and Beta"]
    B --> C["Compute H-Beta Product"]
    C --> D["Combine with Alpha and Vector g"]
    D --> E["Output Vector"]
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:416-443]()

### Certificate Computation

The certificate computation involves:

1. Making the matrix M positive semi-definite (PSD) through a binary search on `nu`
2. Computing the unconstrained objective value
3. Verifying the minimum eigenvalue of matrix M is positive
4. If all conditions are met, a certificate of robustness is found

Sources: [cleverhans/experimental/certification/dual_formulation.py:561-607]()

## Limitations and Considerations

- The certification approach is computationally intensive, especially for large networks
- Numerical stability can be an issue, requiring careful parameter tuning
- Currently supports feedforward networks with ReLU activations
- Convergence of the optimization is not guaranteed and depends on initialization and parameter settings

Sources: [cleverhans/experimental/certification/dual_formulation.py:576-582](), [cleverhans/experimental/certification/optimization.py:407-417]()

---

# Page: Dual Optimization

# Dual Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/experimental/certification/README.md](cleverhans/experimental/certification/README.md)
- [cleverhans/experimental/certification/__init__.py](cleverhans/experimental/certification/__init__.py)
- [cleverhans/experimental/certification/certify.py](cleverhans/experimental/certification/certify.py)
- [cleverhans/experimental/certification/dual_formulation.py](cleverhans/experimental/certification/dual_formulation.py)
- [cleverhans/experimental/certification/optimization.py](cleverhans/experimental/certification/optimization.py)
- [cleverhans/experimental/certification/tests/dual_formulation_test.py](cleverhans/experimental/certification/tests/dual_formulation_test.py)
- [cleverhans/experimental/certification/tests/optimization_test.py](cleverhans/experimental/certification/tests/optimization_test.py)
- [cleverhans/experimental/certification/utils.py](cleverhans/experimental/certification/utils.py)

</details>



## Purpose and Scope

This document explains the dual optimization approach for certifying adversarial robustness of neural networks within the CleverHans library. Dual optimization formulates the certification problem as a constrained optimization problem and attempts to find a mathematical certificate that proves a neural network's robustness against adversarial examples within specified perturbation constraints.

The dual optimization technique is part of the certification module in CleverHans, which aims to provide provable guarantees about neural network robustness, as opposed to empirical evaluation using attack methods documented in [Attack Implementations](#2).

## Overview of Dual Optimization

Dual optimization transforms the challenge of finding the worst-case adversarial example (a non-convex problem) into a dual problem that is more tractable. The approach uses Lagrangian duality to convert the original optimization problem into an equivalent dual form.

```mermaid
graph TD
    A["Certification Problem"] --> B["Dual Formulation"]
    B --> C["Optimization Process"]
    C --> D["Certificate of Robustness"]
    
    A --> |"Input"| E["Neural Network Model"]
    A --> |"Input"| F["Test Example"]
    A --> |"Input"| G["Perturbation Constraints"]
    
    D --> |"Result"| H["Verified: Network is robust"]
    D --> |"Result"| I["Not Verified: Cannot prove robustness"]
```

Sources: [cleverhans/experimental/certification/certify.py:153-162](), [cleverhans/experimental/certification/optimization.py:363-424]()

## System Architecture

The dual optimization system consists of two primary components: `DualFormulation` and `Optimization`, which work together to find a certificate of robustness.

```mermaid
graph TD
    A["certify.py"] --> |"creates"| B["DualFormulation"]
    A --> |"creates"| C["Optimization"]
    
    B --> |"input to"| C
    C --> |"uses"| B
    
    B --> |"constructs"| D["Dual Variables"]
    B --> |"constructs"| E["PSD Matrix M"]
    B --> |"calculates"| F["Objective Function"]
    
    C --> |"performs"| G["Minimization"]
    C --> |"ensures"| H["PSD Constraint"]
    C --> |"checks"| I["Certificate Validity"]
    
    J["Neural Network"] --> |"parameters for"| B
    K["Test Input"] --> |"input to"| B
    L["Perturbation Bounds"] --> |"constraints for"| B
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:29-38](), [cleverhans/experimental/certification/optimization.py:21-23](), [cleverhans/experimental/certification/certify.py:142-156]()

## Dual Formulation

The `DualFormulation` class represents the dual problem formulation for certification. It constructs the objective function and constraints based on the neural network architecture and perturbation bounds.

### Dual Variables

The dual formulation utilizes several sets of dual variables:

| Variable | Description | Role |
|----------|-------------|------|
| `lambda_pos` | Positive part of activation constraints | For ReLU activations that are always positive |
| `lambda_neg` | Negative part of activation constraints | For ReLU activations that are always negative |
| `lambda_quad` | Quadratic terms in the formulation | Handles non-linearities in the constraints |
| `lambda_lu` | Lower and upper bound constraints | Enforces perturbation bounds |
| `nu` | Scalar parameter | Controls the positive semidefiniteness of matrix M |

Sources: [cleverhans/experimental/certification/dual_formulation.py:153-157](), [cleverhans/experimental/certification/utils.py:47-93]()

### Objective Construction

The dual formulation constructs an unconstrained objective and a positive semidefinite (PSD) matrix that must be enforced to be PSD for the certificate to be valid.

```mermaid
graph TD
    A["DualFormulation"] --> B["set_differentiable_objective()"]
    B --> C["scalar_f: Scalar term"]
    B --> D["vector_g: Vector term"]
    B --> E["unconstrained_objective"]
    
    A --> F["get_full_psd_matrix()"]
    F --> G["matrix_h: PSD submatrix"]
    F --> H["matrix_m: Full PSD matrix"]
    
    A --> I["get_psd_product()"]
    I --> J["Matrix-vector product with M"]
    
    A --> K["get_h_product()"]
    K --> L["Matrix-vector product with H"]
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:291-353](), [cleverhans/experimental/certification/dual_formulation.py:445-497]()

## Optimization Process

The `Optimization` class sets up and runs the optimization of the dual formulation to find a certificate of robustness.

### Initialization and Setup

The optimization process begins by initializing the dual variables and setting up the optimization parameters.

```mermaid
graph TD
    A["Optimization.__init__()"] --> B["Prepare optimization parameters"]
    B --> C["Set up placeholders"]
    C --> D["Create graph for optimization"]
    
    E["prepare_for_optimization()"] --> F["Set up eigenvalue computation"]
    F --> G["Create total objective"]
    G --> H["Set up optimizer"]
    H --> I["Set up projection step"]
```

Sources: [cleverhans/experimental/certification/optimization.py:24-56](), [cleverhans/experimental/certification/optimization.py:151-255]()

### Eigenvalue Computation

A critical part of the optimization is computing the minimum eigenvalue of the PSD matrix to ensure it's positive semidefinite. The system supports multiple methods for this:

1. **TensorFlow Eigendecomposition**: Uses TF's built-in eigendecomposition functions.
2. **Lanczos Algorithm (LZS)**: An iterative method for finding the smallest eigenvalue of a large, sparse matrix.
3. **SciPy**: Uses SciPy's sparse linear algebra functions.

```mermaid
graph TD
    A["get_min_eig_vec_proxy()"] --> B{"eig_type?"}
    B -->|"TF"| C["tf_min_eig_vec() or tf_smooth_eig_vec()"]
    B -->|"LZS"| D["Lanczos Algorithm"]
    B -->|"SCIPY"| E["get_scipy_eig_vec()"]
    
    C --> F["Compute min eigenvalue and vector"]
    D --> F
    E --> F
```

Sources: [cleverhans/experimental/certification/optimization.py:58-149](), [cleverhans/experimental/certification/utils.py:228-326]()

### Optimization Loop

The optimization runs in nested loops:

1. **Outer Loop**: Adjusts penalty parameters and learning rate.
2. **Inner Loop**: Performs gradient-based optimization to minimize the objective.

```mermaid
graph TD
    A["run_optimization()"] --> B["Initialize parameters"]
    B --> C["Outer Loop"]
    C --> D["Inner Loop"]
    D --> E["run_one_step()"]
    E --> F["Compute eigenvalue"]
    F --> G["Update dual variables"]
    G --> H["Project onto feasible set"]
    H --> I{"Check for certificate"}
    I -->|"Yes"| J["Return True"]
    I -->|"No"| K["Continue"]
    K --> D
    
    D -->|"Complete"| L["Update penalty and learning rate"]
    L --> C
    
    C -->|"Complete"| M["Return False"]
```

Sources: [cleverhans/experimental/certification/optimization.py:363-424](), [cleverhans/experimental/certification/optimization.py:257-361]()

## Projection and Certification

The dual variables need to be projected onto a feasible set to ensure the constraints are satisfied. The optimization also periodically checks if a certificate of robustness is found.

### Projection Step

The projection enforces constraints on the dual variables, ensuring they satisfy the necessary conditions.

```mermaid
graph TD
    A["proj_step"] --> B["Project lambda_pos"]
    A --> C["Project lambda_neg"]
    A --> D["Project lambda_quad"]
    A --> E["Project lambda_lu"]
    
    B --> F["Ensure non-negativity for switch indices"]
    C --> G["Ensure non-negativity for switch indices"]
    D --> H["Ensure only non-zero and positive for switch"]
    E --> I["Ensure always non-negative"]
```

Sources: [cleverhans/experimental/certification/optimization.py:204-249]()

### Certificate Verification

To verify that a certificate of robustness is found, the system checks if the dual objective is negative and the PSD matrix is positive semidefinite.

```mermaid
graph TD
    A["compute_certificate()"] --> B["make_m_psd()"]
    B --> C["Binary search for optimal nu"]
    C --> D["Compute certificate value"]
    D --> E{"Certificate < 0?"}
    E -->|"Yes"| F["Check min eigenvalue"]
    F --> G{"min_eig_val > 0?"}
    G -->|"Yes"| H["Certificate found!"]
    G -->|"No"| I["No certificate"]
    E -->|"No"| I
```

Sources: [cleverhans/experimental/certification/dual_formulation.py:561-608](), [cleverhans/experimental/certification/dual_formulation.py:499-536]()

## Usage

The dual optimization functionality is used through the `certify.py` script, which sets up the neural network, dual variables, and optimization parameters.

### Command Line Usage

```bash
python cleverhans/experimental/certification/certify.py \
  --checkpoint "model.ckpt" \
  --model_json "model.json" \
  --test_input "image.npy" \
  --true_class 4 \
  --adv_class 5 \
  --epsilon 0.2 \
  --init_nu 100.0 \
  --small_eig_num_steps 100
```

Sources: [cleverhans/experimental/certification/README.md:17-36](), [cleverhans/experimental/certification/certify.py:18-77]()

### Key Parameters

| Parameter | Description | Default |
|-----------|-------------|---------|
| `init_nu` | Initial value of nu | 300.0 |
| `init_penalty` | Initial penalty value | 100.0 |
| `small_eig_num_steps` | Number of eigenvalue steps in intermediate iterations | 500 |
| `large_eig_num_steps` | Number of eigenvalue steps in outer iterations | 5000 |
| `inner_num_steps` | Number of steps in inner loop | 600 |
| `outer_num_steps` | Number of steps in outer loop | 10 |
| `optimizer` | Optimization algorithm (adam, adagrad, momentum, gd) | "adam" |
| `eig_type` | Method for eigenvalue computation (TF, SCIPY, LZS) | "LZS" |

Sources: [cleverhans/experimental/certification/certify.py:32-70](), [cleverhans/experimental/certification/optimization.py:24-43]()

## Limitations and Considerations

1. **Computational Complexity**: The dual optimization approach can be computationally intensive, especially for large networks.
2. **Numerical Stability**: The eigenvalue computation and optimization can face numerical stability issues.
3. **Certificate Guarantee**: A successful certificate provides a mathematical guarantee of robustness, but failure to find a certificate does not necessarily mean the network is vulnerable.

Sources: [cleverhans/experimental/certification/dual_formulation.py:581-606](), [cleverhans/experimental/certification/optimization.py:407-417]()

---

# Page: Development

# Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style_type_check.yml](.github/workflows/style_type_check.yml)
- [.github/workflows/tests-pytorch.yml](.github/workflows/tests-pytorch.yml)
- [.github/workflows/tutorials-jax.yml](.github/workflows/tutorials-jax.yml)
- [.github/workflows/tutorials-pytorch.yml](.github/workflows/tutorials-pytorch.yml)
- [.github/workflows/tutorials-tf2.yml](.github/workflows/tutorials-tf2.yml)
- [.pylintrc](.pylintrc)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [cleverhans/devtools/LICENSE.txt](cleverhans/devtools/LICENSE.txt)
- [cleverhans/devtools/tests/test_format.py](cleverhans/devtools/tests/test_format.py)

</details>



This page provides comprehensive guidance for developers who wish to contribute to CleverHans, a library for benchmarking machine learning systems' vulnerability to adversarial examples. It covers the development setup process, code quality standards, continuous integration workflows, and version management procedures. For information about specific attack implementations, see [Attack Implementations](#2).

## Development Setup

Setting up a development environment for CleverHans follows the standard git forking workflow. The project has support for multiple deep learning frameworks, so the setup ensures all necessary dependencies are installed.

```mermaid
graph TD
    A["Fork Repository"] --> B["Clone Repository"]
    B --> C["Create Environment"]
    C --> D["Install Dependencies"]
    D --> E["Setup Pre-commit Hooks"] 
    E --> F["Make Changes"]
    F --> G["Run Tests"]
    G --> H["Create Pull Request"]
```

### Step-by-Step Setup Instructions

1. **Fork and Clone Repository**:
   - Fork the repository on GitHub
   - Clone your fork locally

2. **Create a Python Environment**:
   - Using Conda:
     ```
     conda create --name cleverhans python=3.6
     conda activate cleverhans
     ```
   - Using Virtualenv:
     ```
     python3 -m venv /path/to/environment
     source /path/to/environment/bin/activate
     ```

3. **Install Dependencies**:
   ```
   pip install -e "."
   pip install -r requirements/requirements.txt
   pip install -r requirements/requirements-pytorch.txt
   pip install -r requirements/requirements-jax.txt
   pip install -r requirements/requirements-tf2.txt
   pip install -r requirements/requirements-dev.txt
   ```

4. **Install GPU Dependencies** (Optional):
   ```
   pip install -r requirements/requirements-gpu.txt
   ```

5. **Install Pre-commit Hooks**:
   ```
   pre-commit install
   ```

Sources: [CONTRIBUTING.md:28-80]()

## Code Quality Tools

CleverHans maintains code quality through a combination of linting, formatting, and testing tools. These tools are enforced both locally during development and through CI/CD pipelines.

```mermaid
graph TD
    A["Code Quality Tools"] --> B["Pylint Configuration"]
    A --> C["Black Code Formatter"]
    A --> D["Pre-commit Hooks"]
    A --> E["Unit Tests"]
    
    B --> B1[".pylintrc file"]
    B1 --> B1_1["Indentation rules"]
    B1 --> B1_2["Line length limits"]
    B1 --> B1_3["Disabled checks"]
    
    C --> C1["Black formatting"]
    C1 --> C1_1["Enforced by pre-commit"]
    C1 --> C1_2["Checked in CI/CD"]
    
    D --> D1["Format checks pre-commit"]
    
    E --> E1["Framework-specific tests"]
    E --> E2["Format tests"]
```

### Pylint Configuration

The project uses pylint for static code analysis with custom configuration in the `.pylintrc` file:
- Sets indentation to 2 spaces (TensorFlow 2 style)
- Maximum line length of 120 characters
- Detailed message template that includes file path, line number, and message ID
- Various disabled checks with explanations

This configuration balances code quality with practical considerations for machine learning code.

Sources: [.pylintrc:1-105]()

### Code Formatting

CleverHans uses the Black code formatter to ensure consistent code style across the codebase:
- Enforced through pre-commit hooks
- Verified in CI/CD pipelines
- Applied to both the core library and tutorials

Sources: [.github/workflows/style_type_check.yml:37-40]()

### Format Testing

The `test_format.py` file contains unit tests that check for PEP8 compliance, with some files whitelisted for exceptions. It uses pylint to verify code formatting rules are followed.

Sources: [cleverhans/devtools/tests/test_format.py:1-140]()

## CI/CD Workflows

CleverHans uses GitHub Actions for continuous integration and delivery. The CI/CD pipelines automatically test changes to ensure they don't break existing functionality.

```mermaid
graph TD
    A["GitHub Actions Workflows"] --> B["Framework-Specific Tests"]
    A --> C["Style Checks"]
    A --> D["Tutorial Verification"]
    
    B --> B1["tests-pytorch.yml"]
    B1 --> B1_1["Runs on PyTorch code changes"]
    B1 --> B1_2["pytest cleverhans/torch/tests"]
    
    C --> C1["style_type_check.yml"]
    C1 --> C1_1["Black code formatting check"]
    
    D --> D1["tutorials-tf2.yml"]
    D --> D2["tutorials-jax.yml"]
    D --> D3["tutorials-pytorch.yml"]
    
    D1 --> D1_1["Runs TF2 tutorial scripts"]
    D2 --> D2_1["Runs JAX tutorial scripts"]
    D3 --> D3_1["Runs PyTorch tutorial scripts"]
```

### Framework-Specific Test Workflows

The CI/CD pipeline includes dedicated workflows for different deep learning frameworks:

1. **PyTorch Tests**: Runs when changes are made to PyTorch-related files
   - Triggered by changes to `cleverhans/torch/**/*`
   - Installs required dependencies
   - Runs PyTorch-specific tests

2. **TensorFlow 2 Tutorials**: Verifies TF2 tutorials still work
   - Triggered by changes to `cleverhans/tf2/**/*` or `tutorials/tf2/**/*`
   - Runs all tutorial scripts in the `tutorials/tf2/` directory

3. **JAX Tutorials**: Verifies JAX tutorials still work
   - Triggered by changes to `cleverhans/jax/**/*` or `tutorials/jax/**/*`
   - Runs all tutorial scripts in the `tutorials/jax/` directory

4. **PyTorch Tutorials**: Verifies PyTorch tutorials still work
   - Triggered by changes to `cleverhans/torch/**/*` or `tutorials/torch/**/*`
   - Runs all tutorial scripts in the `tutorials/torch/` directory

Sources: [.github/workflows/tests-pytorch.yml:1-28](), [.github/workflows/tutorials-tf2.yml:1-38](), [.github/workflows/tutorials-jax.yml:1-38](), [.github/workflows/tutorials-pytorch.yml:1-38]()

### Style and Type Checks

The style and type checks workflow ensures code maintains consistent style:
- Triggered by changes to `cleverhans/**/*` or `tutorials/**/*`
- Runs on Ubuntu with Python 3.6
- Checks code formatting with Black
- Currently has commented-out checks for flake8 and mypy

Sources: [.github/workflows/style_type_check.yml:1-48]()

## Contributing Guidelines

The project provides detailed guidelines for contributions in the `CONTRIBUTING.md` file.

### Key Contribution Policies

- New features should be coordinated on the [discussion board](https://github.com/cleverhans-lab/cleverhans/discussions)
- Code contributions must follow the Black coding style
- Git submodules are not accepted
- Bug fixes can be initiated through GitHub pull requests

```mermaid
graph LR
    A["Contribution Process"] --> B["Discuss on Forum"]
    B --> C["Fork Repository"]
    C --> D["Make Changes"]
    D --> E["Format with Black"]
    E --> F["Run Tests"]
    F --> G["Create Pull Request"]
    G --> H["Code Review"]
    H --> I["Merge"]
```

For those publishing new attacks or defenses, the project strongly encourages adding them to CleverHans to enable fair evaluation by others.

Sources: [CONTRIBUTING.md:1-80]()

## Framework Support Structure

CleverHans supports multiple deep learning frameworks, with separate directories and requirements for each. This structure enables users to use their preferred framework while maintaining consistent interfaces.

```mermaid
graph TD
    A["CleverHans Library"] --> B["Framework Support"]
    
    B --> TF["TensorFlow 2"]
    B --> PT["PyTorch"]
    B --> JX["JAX"]
    
    TF --> TF1["cleverhans/tf2/"]
    TF --> TF2["requirements-tf2.txt"]
    TF --> TF3["tutorials/tf2/"]
    
    PT --> PT1["cleverhans/torch/"]
    PT --> PT2["requirements-pytorch.txt"]
    PT --> PT3["tutorials/torch/"]
    
    JX --> JX1["cleverhans/jax/"]
    JX --> JX2["requirements-jax.txt"]
    JX --> JX3["tutorials/jax/"]
```

The diagram above shows how the code is organized by framework, with separate directories for implementations, tutorials, and requirements files for each supported framework.

Sources: [.github/workflows/tests-pytorch.yml:1-28](), [.github/workflows/tutorials-tf2.yml:1-38](), [.github/workflows/tutorials-jax.yml:1-38](), [.github/workflows/tutorials-pytorch.yml:1-38]()

## Version Management

Version management in CleverHans follows standard semantic versioning principles, although explicit details aren't provided in the available files. Contributors should be aware that the project uses versioning utilities to manage release versions.

## Summary

The CleverHans development process is designed to maintain high code quality while supporting multiple deep learning frameworks. By following the setup instructions, adhering to code quality standards, and working with the CI/CD pipelines, contributors can effectively add to and improve the library.

For information about specific subsystems, see:
- [Code Quality Tools](#5.1)
- [CI/CD Workflows](#5.2)
- [Version Management](#5.3)
- [Docker Environment](#5.4)

---

# Page: Code Quality Tools

# Code Quality Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pylintrc](.pylintrc)
- [cleverhans/devtools/LICENSE.txt](cleverhans/devtools/LICENSE.txt)
- [cleverhans/devtools/tests/test_format.py](cleverhans/devtools/tests/test_format.py)

</details>



## Purpose and Scope

This page documents the code quality tools used in the CleverHans library to maintain consistent style, formatting, and code quality across the codebase. These tools help ensure that contributions follow the project's coding standards and catch potential issues early in the development process. For information about continuous integration and delivery workflows that enforce these standards, see [CI/CD Workflows](#5.2).

## Overview of Code Quality Tools

CleverHans employs several code quality tools to ensure consistency and maintainability of the codebase:

1. **Pylint** - Static code analysis tool that checks for errors and enforces coding standards
2. **Black** - Code formatter that automatically formats code to a consistent style
3. **Pre-commit Hooks** - Automated checks that run before code is committed

```mermaid
flowchart TD
    A["Code Quality Enforcement"]
    B["Static Analysis"]
    C["Code Formatting"]
    D["Automated Checks"]
    
    A --> B
    A --> C
    A --> D
    
    B --> B1["Pylint"]
    C --> C1["Black"]
    D --> D1["Pre-commit Hooks"]
    
    B1 --> B1a["Custom .pylintrc"]
    D1 --> D1a["Pre-commit Stage"]
    D1 --> D1b["CI Stage"]
```

Sources: [.pylintrc](), [cleverhans/devtools/tests/test_format.py]()

## Pylint Configuration

Pylint is the primary static analysis tool used in CleverHans. It is configured through a custom `.pylintrc` file at the root of the repository.

### Key Configuration Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| Indentation | 2 spaces | Follows TensorFlow 2 style |
| Max line length | 120 characters | Allows reasonable line lengths |
| Message template | Custom format | Shows file path, line number, and ID code |

The configuration includes numerous disabled rules to accommodate the specific needs of machine learning code and the CleverHans codebase. Some notable disabled rules include:

- **C0103**: Complains about common variable names like 'x'
- **W0613**: Unused argument (disabled as arguments are often used via `locals()`)
- **E1101**: False positives with NumPy's RandomState
- **R0913/R0914**: Too many arguments/local variables (common in ML code)

Sources: [.pylintrc:4-100]()

### Pylint Execution

Pylint is run as part of the testing process using a specific approach for efficiency:

```mermaid
flowchart TD
    A["test_format_pep8()"]
    B["Collect Python Files"]
    C["Filter Whitelisted Files"]
    D["Run Pylint Command"]
    E["Parse Results"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    D --> D1["pylint --rcfile .pylintrc --jobs 8"]
```

The test execution uses subprocess to run pylint on all files simultaneously with 8 parallel jobs, which provides significant performance benefits compared to checking files individually.

Sources: [cleverhans/devtools/tests/test_format.py:84-136]()

## Whitelist Management

The CleverHans codebase maintains a whitelist of files that are allowed to bypass certain code quality checks due to special circumstances:

### Files Excluded from PEP8 Enforcement

The following categories of files are excluded from strict PEP8 enforcement:

1. Files with many external dependencies
2. Example code with specific requirements
3. Legacy code that will be deprecated
4. Files in specific modules like:
   - RL-attack
   - robust_vision_benchmark
   - cloud_client
   - facenet_adversarial_faces
   - madry_lab_challenges
   - nips17_adversarial_competition

```mermaid
flowchart LR
    A["Python Files"] --> B["Filter Process"]
    B --> C["Files to Check"]
    B --> D["Whitelisted Files"]
    
    subgraph "Whitelist Criteria"
        W1["Many Dependencies"]
        W2["Legacy Code"]
        W3["Specific Modules"]
    end
    
    W1 -.-> B
    W2 -.-> B
    W3 -.-> B
```

Sources: [cleverhans/devtools/tests/test_format.py:15-78]()

## Black Code Formatter

Black is used as an automatic code formatter in the CleverHans project. Unlike pylint which identifies issues, Black automatically reformats code to conform to a consistent style.

### Black Configuration

Black is configured to use:
- Line length consistent with pylint settings
- Default formatting style with minimal configuration

Black is typically run either manually by developers or automatically via pre-commit hooks.

## Pre-commit Hooks

Pre-commit hooks provide automated checks that run before code is committed to the repository. This ensures that code quality issues are caught early in the development process.

```mermaid
flowchart TD
    A["Developer Workflow"]
    B["Write Code"]
    C["Stage Changes"]
    D["Pre-commit Hooks"]
    E["Commit"]
    F["Push"]
    G["CI/CD"]
    
    A --> B
    B --> C
    C --> D
    D -->|"Pass"| E
    D -->|"Fail"| B
    E --> F
    F --> G
    
    subgraph "Pre-commit Hooks"
        D1["Pylint Check"]
        D2["Black Formatting"]
        D3["Other Checks"]
    end
    
    D --> D1
    D --> D2
    D --> D3
```

## Integration with Development Workflow

Code quality tools are integrated into the CleverHans development workflow at multiple points:

1. **Local Development**: Developers run tools manually or via pre-commit hooks
2. **Continuous Integration**: Automated checks run on pull requests
3. **Code Review**: Reviewers verify that code meets quality standards

```mermaid
flowchart LR
    A["Local Development"] --> B["GitHub Repository"]
    B --> C["Pull Request"]
    C --> D["CI Checks"]
    D --> E["Code Review"]
    E --> F["Merge"]
    
    subgraph "Local Quality Tools"
        A1["Pylint"]
        A2["Black"]
        A3["Pre-commit Hooks"]
    end
    
    subgraph "CI Quality Checks"
        D1["Style Checks"]
        D2["Format Tests"]
    end
    
    A1 -.-> A
    A2 -.-> A
    A3 -.-> A
    
    D1 -.-> D
    D2 -.-> D
```

Sources: [cleverhans/devtools/tests/test_format.py]()

## Running Code Quality Checks

To run code quality checks manually:

1. **Pylint**: Run the test_format.py script to check all files
   ```
   python cleverhans/devtools/tests/test_format.py
   ```

2. **Format-specific Tests**: Run the specific test cases for formatting

The automated tests in the CI pipeline will also run these checks on pull requests.

## License Information

The devtools module, which includes many of the code quality tools, is a derivative work from the devtools module of pylearn2 from Université de Montréal. The full license text is available in the LICENSE.txt file within the devtools directory.

Sources: [cleverhans/devtools/LICENSE.txt]()

---

# Page: CI/CD Workflows

# CI/CD Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/style_type_check.yml](.github/workflows/style_type_check.yml)
- [.github/workflows/tests-pytorch.yml](.github/workflows/tests-pytorch.yml)
- [.github/workflows/tutorials-jax.yml](.github/workflows/tutorials-jax.yml)
- [.github/workflows/tutorials-pytorch.yml](.github/workflows/tutorials-pytorch.yml)
- [.github/workflows/tutorials-tf2.yml](.github/workflows/tutorials-tf2.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document details the Continuous Integration and Continuous Delivery (CI/CD) workflows used in the CleverHans repository. These workflows automatically test code, verify tutorials, and enforce code quality standards across all supported frameworks (TensorFlow 2, PyTorch, and JAX). For information about code quality tools themselves, see [Code Quality Tools](#5.1). For details on the Docker environment used for development and testing, see [Docker Environment](#5.4).

## Workflow Overview

CleverHans implements several GitHub Actions workflows for different testing scenarios. Each workflow triggers automatically based on specific file path changes.

```mermaid
graph TD
    A["GitHub Repository Events"] --> B["Workflow Triggers"]
    B --> C1["tests-pytorch.yml"]
    B --> C2["tutorials-tf2.yml"]
    B --> C3["tutorials-jax.yml"] 
    B --> C4["tutorials-pytorch.yml"]
    B --> C5["style_type_check.yml"]
    
    C1 --> D1["Run PyTorch Tests"]
    C2 --> D2["Run TF2 Tutorials"]
    C3 --> D3["Run JAX Tutorials"]
    C4 --> D4["Run PyTorch Tutorials"]
    C5 --> D5["Code Formatting Checks"]
    
    D1 --> E["Pass/Fail Results"]
    D2 --> E
    D3 --> E
    D4 --> E
    D5 --> E
```

Sources: [.github/workflows/tests-pytorch.yml](), [.github/workflows/tutorials-tf2.yml](), [.github/workflows/tutorials-jax.yml](), [.github/workflows/tutorials-pytorch.yml](), [.github/workflows/style_type_check.yml]()

## File Path Triggering System

The CI/CD system uses path-based triggering to run only relevant workflows when specific code areas change:

```mermaid
graph LR
    A["Repository Directories"] --> B1["cleverhans/torch/**/*"]
    A --> B2["cleverhans/tf2/**/*"]
    A --> B3["cleverhans/jax/**/*"]
    A --> B4["tutorials/torch/**/*"]
    A --> B5["tutorials/tf2/**/*"]
    A --> B6["tutorials/jax/**/*"]
    
    B1 --> C1["tests-pytorch.yml"]
    B1 --> C4["tutorials-pytorch.yml"]
    B2 --> C2["tutorials-tf2.yml"]
    B3 --> C3["tutorials-jax.yml"]
    B4 --> C4
    B5 --> C2
    B6 --> C3
    
    B1 --> C5["style_type_check.yml"]
    B2 --> C5
    B3 --> C5
    B4 --> C5
    B5 --> C5
    B6 --> C5
```

Sources: [.github/workflows/tests-pytorch.yml:3-10](), [.github/workflows/tutorials-tf2.yml:3-12](), [.github/workflows/tutorials-jax.yml:3-12](), [.github/workflows/tutorials-pytorch.yml:3-12](), [.github/workflows/style_type_check.yml:3-12]()

## Workflow Triggers Table

The following table maps workflows to their triggering paths:

| Workflow File | Triggered by Changes to |
|---------------|-------------------------|
| tests-pytorch.yml | `cleverhans/torch/**/*` |
| tutorials-tf2.yml | `cleverhans/tf2/**/*`, `tutorials/tf2/**/*` |
| tutorials-jax.yml | `cleverhans/jax/**/*`, `tutorials/jax/**/*` |
| tutorials-pytorch.yml | `cleverhans/torch/**/*`, `tutorials/torch/**/*` |
| style_type_check.yml | `cleverhans/**/*`, `tutorials/**/*` |

Sources: [.github/workflows/tests-pytorch.yml:3-10](), [.github/workflows/tutorials-tf2.yml:3-12](), [.github/workflows/tutorials-jax.yml:3-12](), [.github/workflows/tutorials-pytorch.yml:3-12](), [.github/workflows/style_type_check.yml:3-12]()

## Framework-specific Workflows

### PyTorch Tests Workflow

This workflow runs unit tests for the PyTorch implementation of CleverHans.

**Environment**: Self-hosted GPU runner with CML (`runs-on: [self-hosted,cml,gpu]`)

**Key Steps**:
1. Check out code with `actions/checkout@v2`
2. Install dependencies:
   ```
   pip install -e "."
   pip install -r requirements/requirements.txt
   pip install -r requirements/requirements-pytorch.txt
   pip install -r requirements/requirements-dev.txt
   pip install -r requirements/requirements-gpu.txt
   ```
3. Run PyTorch tests with `pytest cleverhans/torch/tests`

Sources: [.github/workflows/tests-pytorch.yml:12-28]()

### TensorFlow 2 Tutorials Workflow

This workflow runs all TensorFlow 2 tutorials to ensure they execute without errors.

**Environment**: Self-hosted GPU runner with CML

**Key Steps**:
1. Check out code
2. Install dependencies (similar to PyTorch workflow but with TF2 requirements)
3. Run all Python files in the `tutorials/tf2/` directory with a shell script that checks each tutorial's return code

Sources: [.github/workflows/tutorials-tf2.yml:14-37]()

### JAX Tutorials Workflow

This workflow runs all JAX tutorials to verify functionality.

**Environment**: Self-hosted GPU runner with CML

**Key Steps**:
1. Check out code
2. Install dependencies (with JAX requirements)
3. Run all Python files in the `tutorials/jax/` directory with error checking

Sources: [.github/workflows/tutorials-jax.yml:14-37]()

### PyTorch Tutorials Workflow

This workflow runs all PyTorch tutorials to ensure they execute without errors.

**Environment**: Self-hosted GPU runner with CML

**Key Steps**:
1. Check out code
2. Install dependencies (with PyTorch requirements)
3. Run all Python files in the `tutorials/torch/` directory with error checking

Sources: [.github/workflows/tutorials-pytorch.yml:14-37]()

## Code Quality Workflow

### Style and Type Checks

This workflow ensures all code follows the project's formatting guidelines.

**Environment**: Ubuntu latest with Python 3.6

**Key Steps**:
1. Check out code
2. Install all framework dependencies
3. Run Black formatter to check code formatting:
   ```
   black --check cleverhans/
   black --check tutorials/
   ```

Note: The workflow file contains commented-out sections for flake8 linting and mypy type checking, indicating these might be implemented in the future.

Sources: [.github/workflows/style_type_check.yml:14-47]()

## Common Workflow Structure

All CleverHans CI/CD workflows follow this pattern:

```mermaid
graph TD
    A["GitHub Event Trigger"] --> B["actions/checkout@v2"]
    B --> C["Install Dependencies"]
    C --> D["Execute Tests/Checks"]
    D --> E["Return Status"]
    
    subgraph "Dependencies Installation"
    C1["pip install -e ."]
    C2["pip install -r requirements/requirements.txt"]
    C3["pip install -r framework-specific-requirements.txt"]
    C4["pip install -r requirements/requirements-dev.txt"]
    C5["pip install -r requirements/requirements-gpu.txt"]
    end
    
    C --> C1 --> C2 --> C3 --> C4 --> C5
```

Sources: [.github/workflows/tests-pytorch.yml:15-28](), [.github/workflows/tutorials-tf2.yml:16-28](), [.github/workflows/tutorials-jax.yml:16-28](), [.github/workflows/tutorials-pytorch.yml:16-28](), [.github/workflows/style_type_check.yml:22-36]()

## Environment Configuration

The framework-specific workflows (PyTorch, TensorFlow 2, JAX) all use self-hosted GPU runners to ensure that GPU-dependent code is properly tested. The style check workflow uses standard Ubuntu GitHub runners.

| Workflow | Runner Configuration |
|----------|---------------------|
| tests-pytorch.yml | `[self-hosted,cml,gpu]` |
| tutorials-tf2.yml | `[self-hosted,cml,gpu]` |
| tutorials-jax.yml | `[self-hosted,cml,gpu]` |
| tutorials-pytorch.yml | `[self-hosted,cml,gpu]` |
| style_type_check.yml | `ubuntu-latest` |

Sources: [.github/workflows/tests-pytorch.yml:14](), [.github/workflows/tutorials-tf2.yml:16](), [.github/workflows/tutorials-jax.yml:16](), [.github/workflows/tutorials-pytorch.yml:16](), [.github/workflows/style_type_check.yml:17]()

## Local Development Setup for Testing

To match the CI/CD environment locally, developers should follow these steps as outlined in the contribution guidelines:

1. Fork and clone the repository
2. Create a Conda or Virtualenv environment
3. Install CleverHans and required dependencies:
   ```
   pip install -e "."
   pip install -r requirements/requirements.txt
   pip install -r requirements/requirements-pytorch.txt
   pip install -r requirements/requirements-jax.txt
   pip install -r requirements/requirements-tf2.txt
   pip install -r requirements/requirements-dev.txt
   ```
4. Optionally install GPU dependencies:
   ```
   pip install -r requirements/requirements-gpu.txt
   ```
5. Install pre-commit hooks:
   ```
   pre-commit install
   ```

This setup ensures that your local environment matches the CI/CD environment, helping to catch issues before submitting changes.

Sources: [CONTRIBUTING.md:27-67]()

---

# Page: Version Management

# Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cleverhans/devtools/list_files.py](cleverhans/devtools/list_files.py)
- [cleverhans/devtools/version.py](cleverhans/devtools/version.py)

</details>



## Purpose and Scope

This document explains how version management works in the CleverHans library. It covers the versioning mechanism used to track both official releases and development states of the codebase. For information about development environments or continuous integration, see [Docker Environment](#5.4) and [CI/CD Workflows](#5.2).

## Version Components

CleverHans uses a hybrid versioning approach that combines manual release versions with automatically computed development hashes for precise state tracking.

```mermaid
graph LR
    subgraph "CleverHans Version Structure"
        RV["Release Version"]
        DV["Development Hash"]
        FV["Final Version String"]
        
        RV --"No changes"--> FV
        RV --"Has changes"--> DASH["Hyphen"]
        DASH --> DV
        DV --> FV
    end
```

Sources: [cleverhans/devtools/version.py:27-36]()

### Release Versions

Release versions are manually specified strings (e.g., "1.0.0") attached to each official release of CleverHans. These follow standard semantic versioning practices:

- **Major version**: Significant changes that may break compatibility
- **Minor version**: New features with backward compatibility 
- **Patch version**: Bug fixes and minor improvements

### Development Versions

For development builds or modified codebases, CleverHans computes a unique identifier by generating an MD5 hash of all Python files in the module. This hash is appended to the release version with a hyphen separator (e.g., "1.0.0-a1b2c3d4...").

## Version Computation Process

The development version calculation provides a finer granularity than the manually specified version strings. It generates a unique identifier for the exact state of the codebase.

```mermaid
flowchart TD
    subgraph "Development Version Computation"
        A["Initialize MD5 Hash"] --> B["List All Python Files"]
        B --> C["Sort Files Alphabetically"]
        C --> D["Process Each File"]
        D --> E["Read File Content"]
        E --> F["Update MD5 Hash"]
        F --> G{"More Files?"}
        G -- "Yes" --> D
        G -- "No" --> H["Generate Hexdigest"]
        H --> I["Return Hash Value"]
    end
```

Sources: [cleverhans/devtools/version.py:11-24]()

## Implementation Details

The version management system in CleverHans is implemented using two main modules:

1. `list_files.py`: Provides utilities to scan and list all files in the CleverHans repository
2. `version.py`: Contains functions for computing and formatting version strings

### File Scanning

The file scanning system recursively examines the CleverHans directory structure to identify all Python files that contribute to the library's functionality.

```mermaid
flowchart TD
    subgraph "File Scanning Hierarchy"
        L["list_files()"] --> LP["Get CleverHans Path"]
        LP --> RP["Get Repository Path"]
        RP --> CH["Scan CleverHans Directory"]
        RP --> ED["Scan Extra Directories"]
        
        ED --> T["Tutorials"]
        ED --> E["Examples"]
        ED --> S["Scripts"]
        ED --> TF["Tests (TensorFlow)"]
        ED --> PT["Tests (PyTorch)"]
        
        CH --> REC["_list_files() Recursive"]
        T --> REC
        E --> REC
        S --> REC
        TF --> REC
        PT --> REC
        
        REC --> RET["Return Combined File List"]
    end
```

Sources: [cleverhans/devtools/list_files.py:6-44](), [cleverhans/devtools/list_files.py:47-77]()

### Key Functions

The version management system uses the following key functions:

| Function | Purpose | Location |
|----------|---------|----------|
| `list_files(suffix="")` | Returns a list of all files in CleverHans with the given suffix | list_files.py |
| `_list_files(path, suffix="")` | Helper function that recursively lists files in a directory | list_files.py |
| `dev_version()` | Computes an MD5 hash of all Python files in the module | version.py |
| `append_dev_version(release_version)` | Appends the development hash to the release version | version.py |

## Usage

The version management system serves several important purposes:

1. **Reproducibility**: The unique hash allows exact reproduction of experiments
2. **Dependency Tracking**: Projects can pin to a specific CleverHans version
3. **Development Tracking**: Developers can easily identify code changes

### Getting the Current Version

The development hash can be computed at runtime through the `dev_version()` function or combined with the release version using `append_dev_version()`. These functions are typically used internally when reporting the CleverHans version in logs or outputs.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant VM as "Version Manager"
    participant FS as "File System"
    
    App->>VM: "Get current version"
    VM->>VM: "append_dev_version(release_version)"
    VM->>VM: "dev_version()"
    VM->>FS: "List all .py files"
    FS-->>VM: "Python file paths"
    VM->>FS: "Read file contents"
    FS-->>VM: "File contents"
    VM->>VM: "Compute MD5 hash"
    VM-->>App: "complete version string (e.g., 1.0.0-a1b2c3d4...)"
```

Sources: [cleverhans/devtools/version.py:11-36]()

## Technical Implementation

The version hash is calculated by:
1. Getting a sorted list of all Python files in the CleverHans library and related directories
2. Reading the content of each file as binary data
3. Updating an MD5 hash object with each file's content
4. Generating a hexadecimal digest of the final hash

This approach means that any change to any Python file in the library will result in a different hash, providing a precise way to track the exact state of the codebase beyond the manually assigned release versions.

Sources: [cleverhans/devtools/version.py:11-24](), [cleverhans/devtools/list_files.py:6-44]()

---

# Page: Docker Environment

# Docker Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Dockerfile](Dockerfile)

</details>



This page documents the Docker configuration and usage for development and testing in the CleverHans library. The Docker environment provides a consistent platform for running tests across different systems, ensuring reproducible results regardless of the local setup. For information about related CI/CD workflows, see [CI/CD Workflows](#5.2).

## Dockerfile Overview

The CleverHans repository includes a basic Dockerfile that sets up a minimal Ubuntu-based environment for running the test suite. The configuration focuses on providing just enough setup to execute tests consistently.

```mermaid
graph TD
    A["FROM ubuntu:14.04"] --> B["apt-get update"]
    B --> C["Install Python"]
    C --> D["Install pip"]
    D --> E["Upgrade pip"]
    E --> F["Copy .setup_vm_and_run_tests.sh"]
    F --> G["Make script executable"]
    G --> H["Set script as CMD"]
```

Sources: [Dockerfile:1-9]()

## Docker Environment Components

The Docker environment consists of these key components:

| Component | Description | Configuration |
|-----------|-------------|--------------|
| Base Image | Ubuntu 14.04 | [Dockerfile:1]() |
| System Packages | Updated package lists | [Dockerfile:2]() |
| Python | Python interpreter | [Dockerfile:3]() |
| pip | Python package manager (upgraded) | [Dockerfile:4-5]() |
| Test Script | `.setup_vm_and_run_tests.sh` | [Dockerfile:6-8]() |

The environment is configured to automatically run the `.setup_vm_and_run_tests.sh` script when the container starts. This script handles setting up the testing environment and executing the CleverHans test suite.

Sources: [Dockerfile:1-9]()

## Test Execution Architecture

The following diagram illustrates how the Docker environment facilitates test execution:

```mermaid
graph TD
    subgraph "Docker Container"
        A["Ubuntu 14.04"] --> B["Python Environment"]
        B --> C[".setup_vm_and_run_tests.sh"]
    end
    
    C --> D["CleverHans Test Suite"]
    
    subgraph "Test Suite Components"
        E["Attack Implementation Tests"]
        F["Defense Method Tests"]
        G["Utility Function Tests"]
        H["Framework Compatibility Tests"]
    end
    
    D --> E
    D --> F
    D --> G
    D --> H
```

Sources: [Dockerfile:1-9]()

## Using the Docker Environment

To use the Docker environment for testing CleverHans:

1. **Build the Docker image**:
   ```
   docker build -t cleverhans-tests .
   ```

2. **Run tests in the container**:
   ```
   docker run --rm cleverhans-tests
   ```

The container will automatically execute the `.setup_vm_and_run_tests.sh` script, which runs the complete test suite.

### Interactive Mode

For debugging or custom test execution:

```
docker run --rm -it cleverhans-tests bash
```

This gives you a shell inside the container where you can manually explore the environment and run specific tests.

## Docker Test Workflow

The testing process using Docker follows this flow:

```mermaid
flowchart TD
    A["Build Docker Image"] --> B["Run Container"]
    B --> C[".setup_vm_and_run_tests.sh executes"]
    C --> D["Setup Test Environment"]
    D --> E["Run CleverHans Tests"]
    E --> F["Container Exits"]
    F --> G{"Exit Code = 0?"}
    G -- "Yes" --> H["Tests Passed"]
    G -- "No" --> I["Tests Failed"]
```

Sources: [Dockerfile:1-9]()

## Important Considerations

When working with the CleverHans Docker environment:

1. **Legacy Environment**: The Dockerfile specifies Ubuntu 14.04 and appears to use Python 2, which are both outdated technologies. This may be intentional for compatibility with specific test cases.

2. **Test Script Role**: The `.setup_vm_and_run_tests.sh` script likely handles installation of framework-specific dependencies (TensorFlow, PyTorch, JAX) and configures the environment before running tests.

3. **Minimal Configuration**: The Docker setup is deliberately minimal, focusing only on providing a consistent test environment rather than a full development environment.

## Integration with Development Workflow

When contributing to CleverHans, you can integrate Docker testing into your development workflow:

```mermaid
graph LR
    subgraph "Development Cycle"
        A["Edit Code"] --> B["Local Testing"]
        B --> C["Docker Testing"]
        C --> D{"Tests Pass?"}
        D -- "No" --> A
        D -- "Yes" --> E["Push Changes"]
    end
    
    subgraph "Docker Testing Process"
        F["Build Image"] --> G["Run Container"]
        G --> H["Automated Tests"]
    end
    
    C --- F
```

Sources: [Dockerfile:1-9]()

## Customizing the Docker Environment

If you need to modify the Docker environment for specific testing needs:

1. **Create a derived Dockerfile**:
   ```dockerfile
   FROM cleverhans-tests
   
   # Add additional dependencies
   RUN apt-get install -y additional-package
   RUN pip install additional-library
   
   # Override default command if needed
   CMD ["custom-test-command"]
   ```

2. **Mount local code for faster iteration**:
   ```
   docker run --rm -v $(pwd):/cleverhans cleverhans-tests
   ```

This approach allows you to test local changes without rebuilding the Docker image for each modification.