<!-- source: DeepWiki mcp.deepwiki.com · repo cleverhans-lab/cleverhans · page 1 Overview · fetched 2026-11-28 -->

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

