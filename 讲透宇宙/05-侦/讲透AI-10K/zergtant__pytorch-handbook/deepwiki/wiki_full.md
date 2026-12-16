# Page: Overview of PyTorch Handbook

# Overview of PyTorch Handbook

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PyTorch-Handbook-6.png](PyTorch-Handbook-6.png)
- [README.md](README.md)
- [chapter1/1.3-deep-learning-with-pytorch-60-minute-blitz.md](chapter1/1.3-deep-learning-with-pytorch-60-minute-blitz.md)
- [chapter2/readme.md](chapter2/readme.md)

</details>



## Purpose and Scope

The PyTorch Handbook is a comprehensive open-source educational resource designed to help users learn and apply PyTorch for deep learning development and research. This handbook provides a structured learning path from basic concepts to advanced techniques and practical applications. It serves as both a tutorial for beginners and a reference guide for experienced practitioners.

The handbook is continuously updated to keep pace with PyTorch's evolution, currently aligned with PyTorch version 1.11. For specific installation instructions, see [Installation and Environment Setup](#1.1). For information about handbook navigation and additional resources, see [Documentation Structure and Resources](#1.2).

Sources: [README.md:4-10]()

## Handbook Structure and Learning Path

The PyTorch Handbook follows a logical, progressive structure organized into seven chapters:

```mermaid
flowchart TD
    A["PyTorch Handbook"] --> B["Chapter 1: PyTorch Introduction"]
    A --> C["Chapter 2: Fundamentals"]
    A --> D["Chapter 3: Practical Examples"]
    A --> E["Chapter 4: Advanced Techniques"]
    A --> F["Chapter 5: Applications"]
    A --> G["Chapter 6: Resources"]
    A --> H["Chapter 7: Appendices"]
    
    B --> B1["PyTorch Overview"]
    B --> B2["Environment Setup"]
    B --> B3["60-Minute Blitz Tutorial"]
    
    C --> C1["PyTorch Basics (Tensor, Autograd)"]
    C --> C2["Deep Learning Mathematics"]
    C --> C3["Neural Networks Introduction"]
    C --> C4["CNN Architecture"]
    C --> C5["RNN Architecture"]
    
    D --> D1["Logistic Regression"]
    D --> D2["MNIST Classification"]
    D --> D3["RNN Time Series Prediction"]
    
    E --> E1["Model Fine-tuning"]
    E --> E2["Visualization Tools"]
    E --> E3["Multi-GPU Training"]
    
    F --> F1["Kaggle Introduction"]
    F --> F2["Structured Data Analysis"]
    F --> F3["Computer Vision Applications"]
    F --> F4["NLP Applications"]
    
    G --> G1["TorchAudio"]
    
    H --> H1["Raspberry Pi Installation"]
    H --> H2["Common Transforms, Losses & Optimizers"]
```

Sources: [README.md:53-150](), [chapter2/readme.md:1-22]()

## Core PyTorch Components

The handbook systematically explores the fundamental components and concepts of PyTorch:

```mermaid
graph TD
    A["PyTorch Core Architecture"] --> B["torch.Tensor"]
    A --> C["torch.autograd"]
    A --> D["torch.nn"]
    A --> E["torch.optim"]
    A --> F["torch.utils.data"]
    
    B --> B1["Basic Operations"]
    B --> B2["CUDA Support"]
    
    C --> C1["Variable & Function"]
    C --> C2["Backward Propagation"]
    
    D --> D1["Layers (Conv2d, Linear)"]
    D --> D2["Activations (ReLU, Sigmoid)"]
    D --> D3["Loss Functions"]
    
    E --> E1["Optimizers (SGD, Adam)"]
    E --> E2["Learning Rate Schedulers"]
    
    F --> F1["Dataset Classes"]
    F --> F2["DataLoader"]
    F --> F3["Transforms"]
    
    G["Applications"] --> G1["Computer Vision"]
    G --> G2["NLP"]
    G --> G3["Structured Data"]
    
    D1 --> G1
    D1 --> G2
    D1 --> G3
```

Sources: [README.md:67-73](), [chapter2/readme.md:4-9]()

## Chapter Overview

### Chapter 1: PyTorch Introduction
Provides a gentle introduction to PyTorch, covering installation, environment setup, and a 60-minute blitz tutorial that introduces key concepts like tensors, automatic differentiation, neural networks, and basic training.

Key sections:
- PyTorch introduction and overview
- Installation and environment setup
- 60-minute blitz tutorial (official PyTorch tutorial)
- Resource guide

Sources: [README.md:55-65](), [chapter1/1.3-deep-learning-with-pytorch-60-minute-blitz.md:1-17]()

### Chapter 2: Fundamentals
Establishes the foundation of PyTorch and deep learning, covering:

| Section | Content |
|---------|---------|
| PyTorch Basics | Tensors, autograd, neural network modules, data loading |
| Deep Learning Mathematics | Mathematical principles underlying neural networks |
| Neural Networks | Basic concepts and architectures |
| CNNs | Convolutional neural network architecture and principles |
| RNNs | Recurrent neural network architecture and applications |

Sources: [README.md:67-87](), [chapter2/readme.md:3-21]()

### Chapter 3: Practical Examples
Provides hands-on implementations to apply theoretical concepts:
- Logistic regression for binary classification
- CNN implementation for MNIST digit recognition 
- RNN implementation for sequence prediction (predicting cosine values from sine values)

Sources: [README.md:89-101]()

### Chapter 4: Advanced Techniques
Covers advanced methods for improving model training and development:
- Fine-tuning pre-trained models
- Visualization tools (Visdom, TensorBoardX)
- CNN visualization techniques
- Fast.ai integration
- Multi-GPU and distributed training

Sources: [README.md:103-125]()

### Chapter 5: Applications
Demonstrates PyTorch applications across various domains:
- Kaggle competition introduction
- Working with structured data
- Computer vision applications (Fashion MNIST)
- Natural language processing
- Collaborative filtering

Sources: [README.md:127-135]()

### Chapter 6: Resources
Provides additional PyTorch ecosystem resources:
- TorchAudio for audio processing tasks

Sources: [README.md:137-140]()

### Chapter 7: Appendices
Contains supplementary information:
- PyTorch installation on Raspberry Pi
- Common transforms, loss functions, and optimizers

Sources: [README.md:142-150]()

## Implementation and Learning Workflow

The handbook supports a practical approach to deep learning, following this workflow:

```mermaid
flowchart LR
    A["Environment Setup"] --> B["Learn Core Concepts"]
    B --> C["Model Implementation"]
    C --> D["Training & Evaluation"]
    D --> E["Optimization & Advanced Techniques"]
    E --> F["Practical Applications"]
    
    subgraph "Core Concepts"
        B1["Tensor Operations"]
        B2["Autograd System"]
        B3["Neural Network API"]
        B4["Data Loading"]
    end
    
    subgraph "Model Implementation"
        C1["Define Model Architecture"]
        C2["Configure Loss Functions"]
        C3["Select Optimizers"]
    end
    
    subgraph "Training & Evaluation"
        D1["Training Loop"]
        D2["Validation Process"]
        D3["Model Testing"]
    end
    
    subgraph "Optimization"
        E1["Visualization"]
        E2["Fine-tuning"]
        E3["Parallel Computing"]
    end
    
    B --- B1
    B --- B2
    B --- B3
    B --- B4
    
    C --- C1
    C --- C2
    C --- C3
    
    D --- D1
    D --- D2
    D --- D3
    
    E --- E1
    E --- E2
    E --- E3
```

Sources: [README.md:56-135]()

## Target Audience

The PyTorch Handbook is designed for:
- Beginners starting with PyTorch for deep learning
- Intermediate users deepening their understanding of specific topics
- Researchers and developers seeking practical implementation examples
- Anyone interested in applying PyTorch to real-world problems

## Available Resources

- Online mirror: https://www.pytorch.wiki/ (faster access within China)
- Community support through QQ discussion groups
- GitHub repository for accessing materials and contributing

Sources: [README.md:16-32]()

## Version Information

The handbook is regularly updated to match PyTorch's development, currently aligned with version 1.11. For information about version changes, refer to [Version History and Changelog](#6.1).

Sources: [README.md:11-14]()

## Using This Handbook

The handbook can be used in different ways:
- As a sequential learning resource, following the chapters in order
- As a reference manual for specific topics
- As a practical guide focused on implementation examples

Each section contains theoretical explanations supported by practical examples, primarily in Jupyter notebook format, allowing readers to experiment with the code directly.

Sources: [README.md:53-150]()

---

# Page: Installation and Environment Setup

# Installation and Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/1.2-pytorch-installation.md](chapter1/1.2-pytorch-installation.md)
- [pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl](pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl)
- [pi/pi_aarch64/torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl](pi/pi_aarch64/torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl)
- [pi/pi_armv7l/torch-1.4.0a0+7963631-cp36-cp36m-linux_armv7l.whl](pi/pi_armv7l/torch-1.4.0a0+7963631-cp36-cp36m-linux_armv7l.whl)
- [pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl](pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl)

</details>



This document provides a comprehensive guide for installing PyTorch and setting up your development environment for deep learning projects. It covers installation methods, environment configuration, and common troubleshooting steps for a successful PyTorch setup.

## Purpose and Scope

The purpose of this document is to guide you through the process of installing PyTorch and configuring your development environment for the PyTorch Handbook. It focuses on practical setup instructions rather than theoretical concepts about PyTorch itself. For information about PyTorch fundamentals, see [PyTorch Fundamentals](#2).

```mermaid
flowchart TD
    A["Installation and Environment Setup Process"] --> B["Choose Installation Method"]
    B --> C["Anaconda Installation"]
    B --> D["pip Installation"]
    C --> E["Create Environment"]
    D --> F["Direct Installation"]
    E --> G["Install PyTorch"]
    F --> G
    G --> H["Configure Jupyter Notebook"]
    H --> I["Test Installation"]
    I --> J["Troubleshoot if needed"]
```

Sources: [chapter1/1.2-pytorch-installation.md:1-7]()

## Prerequisites

Before installing PyTorch, ensure you have:

1. A computer with Windows, macOS, or Linux operating system
2. Administrator or sudo privileges
3. Internet connection for downloading packages
4. (Optional) NVIDIA GPU with CUDA support for GPU acceleration

```mermaid
graph TD
    A["Prerequisites"] --> B["Operating System"]
    B --> B1["Windows"]
    B --> B2["macOS"]
    B --> B3["Linux"]
    A --> C["Python Environment"]
    C --> C1["Python 3.6+"]
    A --> D["Hardware"]
    D --> D1["CPU Setup"]
    D --> D2["GPU Setup"]
    D2 --> D2a["NVIDIA GPU"]
    D2 --> D2b["Compatible CUDA Driver"]
    D2a --> D2b
```

Sources: [chapter1/1.2-pytorch-installation.md:8-13]()

## Installation Methods

PyTorch can be installed using either Anaconda (recommended) or pip. The installation commands differ based on your operating system, CUDA version, and whether you need CPU-only or GPU support.

### Installing PyTorch with pip

pip is the recommended method for installing PyTorch. The following commands install PyTorch 1.5.1 for different configurations:

| Configuration | Installation Command |
|---------------|---------------------|
| Default (CUDA 10.2) | `pip3 install torch===1.5.1 torchvision===0.6.1 -f https://download.pytorch.org/whl/torch_stable.html` |
| CUDA 9.2 | `pip3 install torch==1.5.1+cu92 torchvision==0.6.1+cu92 -f https://download.pytorch.org/whl/torch_stable.html` |
| CPU only | `pip install torch==1.5.1+cpu torchvision==0.6.1+cpu -f https://download.pytorch.org/whl/torch_stable.html` |

After installation, verify that PyTorch was installed correctly by running:

```python
import torch
torch.__version__
# Should return '1.5.0' or your installed version
```

Sources: [chapter1/1.2-pytorch-installation.md:8-30]()

### Installing PyTorch with Anaconda

If you prefer using Anaconda, first ensure you have it installed. For users in regions with limited access to international resources, using mirrors like the Tsinghua mirror is recommended:

1. Install Anaconda from the [official website](https://www.anaconda.com/) or using a mirror
2. Create a new environment for PyTorch
3. Install PyTorch in the new environment using conda commands

```mermaid
flowchart TD
    A["Anaconda Installation"] --> B["Install Anaconda"]
    B --> C["Create Environment"]
    C --> D["conda create -n pytorch python=3.7"]
    D --> E["Activate Environment"]
    E --> F["conda activate pytorch"]
    F --> G["Install PyTorch"]
    G --> H["Using conda command or pip within conda env"]
```

Sources: [chapter1/1.2-pytorch-installation.md:3-7]()

## Configuring Jupyter Notebook

After installing PyTorch, the next step is to configure Jupyter Notebook for PyTorch development:

1. Install ipykernel to register your PyTorch environment with Jupyter:
   ```
   conda install ipykernel
   python -m ipykernel install --name pytorch --display-name "Pytorch for Deeplearning"
   ```

2. Generate a Jupyter Notebook configuration file:
   ```
   jupyter notebook --generate-config
   ```

3. Edit the configuration file to customize settings:
   - Set the default directory: `c.NotebookApp.notebook_dir = 'your_preferred_directory'`
   - Increase data rate limit: `c.NotebookApp.iopub_data_rate_limit = 100000000`

Sources: [chapter1/1.2-pytorch-installation.md:32-52]()

## Testing the Installation

To ensure everything is working correctly, follow these steps:

1. Open Jupyter Notebook from your start menu or command line
2. Create a new notebook using the "Pytorch for Deeplearning" kernel
3. Run the following code to verify PyTorch is properly installed:

```python
import torch
print(torch.__version__)
device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
print(f"PyTorch is using: {device}")
```

The output should show your installed PyTorch version and whether it's using CPU or GPU.

```mermaid
graph TD
    A["PyTorch Installation Components"] --> B["PyTorch Core Library"]
    A --> C["torchvision Library"]
    B --> D["CPU Tensor Operations"]
    B --> E["GPU Acceleration"]
    E --> F["CUDA Integration"]
    C --> G["Image Processing Utilities"]
    C --> H["Pre-trained Models"]
    
    I["Development Environment"] --> J["Jupyter Notebook"]
    I --> K["Python Environment"]
    J --> L["ipykernel"]
    K --> B
    L --> M["PyTorch Kernel"]
```

Sources: [chapter1/1.2-pytorch-installation.md:54-55]()

## Common Issues and Troubleshooting

### Encoding Errors

If you encounter encoding errors when starting Python, try deleting the `.python_history` file:

```
# Error message might look like:
UnicodeDecodeError: 'utf-8' codec can't decode byte...
```

### Default Directory Issues

If the default directory setting in Jupyter Notebook doesn't work:

1. Check your Jupyter Notebook shortcut
2. Remove `%USERPROFILE%` parameter if present, as it overrides the `notebook_dir` setting

```mermaid
flowchart TD
    A["Common Issues"] --> B["Encoding Errors"]
    A --> C["Directory Configuration"]
    A --> D["CUDA Compatibility"]
    A --> E["Package Version Conflicts"]
    
    B --> B1["Delete .python_history file"]
    C --> C1["Check shortcut parameters"]
    C --> C2["Remove %USERPROFILE% if present"]
    D --> D1["Verify CUDA version"]
    D --> D2["Update GPU drivers"]
    E --> E1["Check dependency versions"]
    E --> E2["Consider creating fresh environment"]
```

Sources: [chapter1/1.2-pytorch-installation.md:57-67]()

## PyTorch on Raspberry Pi

For those interested in deploying PyTorch on edge devices like Raspberry Pi, pre-built wheels are available for ARM architectures. These allow you to run lightweight PyTorch models on devices with limited computing power.

The repository contains pre-built wheels for:
- Raspberry Pi (aarch64 architecture)
- Raspberry Pi (armv7l architecture)

Note that these builds may have limited functionality compared to full PyTorch installations on desktop or server environments.

Sources: [pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl](), [pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl]()

## Version Compatibility Matrix

When installing PyTorch, ensure compatibility between PyTorch, CUDA, and torchvision versions:

| PyTorch Version | Compatible CUDA Versions | torchvision Version |
|-----------------|--------------------------|---------------------|
| 1.5.1           | 9.2, 10.1, 10.2         | 0.6.1               |
| 1.6.0           | 9.2, 10.1, 10.2         | 0.7.0               |

Always check the [official PyTorch website](https://pytorch.org/) for the most up-to-date compatibility information.

Sources: [chapter1/1.2-pytorch-installation.md:8-23]()

## Next Steps

After successfully setting up your PyTorch environment, you can proceed to learn about the PyTorch fundamentals and start building your first deep learning models. For detailed documentation structure and available resources, see [Documentation Structure and Resources](#1.2).

---

# Page: Documentation Structure and Resources

# Documentation Structure and Resources

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PyTorch-Handbook-6.png](PyTorch-Handbook-6.png)
- [Pytorch-Handbook-4.png](Pytorch-Handbook-4.png)
- [README.md](README.md)
- [deephub.jpg](deephub.jpg)
- [pytorch-logo-dark.png](pytorch-logo-dark.png)
- [script/mkdocs.yml](script/mkdocs.yml)
- [script/readme.md](script/readme.md)

</details>



This page provides a comprehensive overview of how the PyTorch Handbook is organized, how to navigate through its materials, and what resources are available to users. Understanding the structure will help you efficiently locate the information you need and make the most of this learning resource.

## Handbook Organization

The PyTorch Handbook is organized into seven chapters, each addressing specific aspects of PyTorch and deep learning, arranged in a progressive learning path from basic to advanced topics.

```mermaid
flowchart TD
    A["PyTorch Handbook"] --> B["Chapter 1: PyTorch 入门 (Introduction)"]
    A --> C["Chapter 2: 基础 (Fundamentals)"]
    A --> D["Chapter 3: 实践 (Practice)"]
    A --> E["Chapter 4: 提高 (Improvements)"]
    A --> F["Chapter 5: 应用 (Applications)"]
    A --> G["Chapter 6: 资源 (Resources)"]
    A --> H["Chapter 7: 附录 (Appendix)"]
    
    B --> B1["Installation and Environment Setup"]
    B --> B2["60-Minute Quick Start (Blitz)"]
    B --> B3["Neural Networks Tutorial"]
    B --> B4["CIFAR10 Tutorial"]
    B --> B5["Resource Introduction"]
    
    C --> C1["PyTorch Tensor Basics"]
    C --> C2["Autograd Mechanism"]
    C --> C3["Neural Network Fundamentals"]
    C --> C4["Data Loading and Preprocessing"]
    C --> C5["Deep Learning Mathematical Foundations"]
    C --> C6["CNN Introduction"]
    C --> C7["RNN Introduction"]
    
    D --> D1["Logistic Regression"]
    D --> D2["MNIST Digit Recognition"]
    D --> D3["RNN Applications: Sin/Cos Prediction"]
    
    E --> E1["Fine-tuning"]
    E --> E2["Visualization (Visdom, TensorboardX)"]
    E --> E3["Fast.ai"]
    E --> E4["Multi-GPU Training"]
    
    F --> F1["Kaggle Introduction"]
    F --> F2["Structured Data"]
    F --> F3["Computer Vision (Fashion MNIST)"]
    F --> F4["Natural Language Processing"]
    F --> F5["Collaborative Filtering"]
    
    G --> G1["TorchAudio"]
    
    H --> H1["Raspberry Pi Installation"]
    H --> H2["Common Transforms"]
    H --> H3["Loss Functions"]
    H --> H4["Optimizers"]
```

Sources: [README.md:53-152]()

## Content Types and Format

The PyTorch Handbook contains multiple content formats designed to facilitate learning and implementation:

```mermaid
flowchart LR
    A["Content Types"] --> B["Jupyter Notebooks (.ipynb)"]
    A --> C["Markdown Documents (.md)"]
    A --> D["Python Scripts"]
    A --> E["Images & Diagrams"]
    
    B --> B1["Interactive Code Examples"]
    B --> B2["Executable Tutorials"]
    
    C --> C1["Theoretical Explanations"]
    C --> C2["Concept Introductions"]
    
    D --> D1["Standalone Implementations"]
    
    E --> E1["Visual Explanations"]
    
    subgraph "Content Flow"
        F["Concept Introduction"] --> G["Theoretical Foundation"]
        G --> H["Code Implementation"]
        H --> I["Practical Examples"]
        I --> J["Advanced Applications"]
    end
```

Sources: [README.md:53-152](), [script/readme.md:1-27]()

The handbook primarily uses Jupyter Notebooks for tutorials, which combine explanatory text, code, and visualizations in an interactive format. These notebooks can be run locally to experiment with the code. Many sections also have corresponding Markdown files which are more suitable for reading without executing code.

## Access Methods

The PyTorch Handbook can be accessed through multiple channels:

```mermaid
flowchart TD
    A["Access Methods"] --> B["GitHub Repository"]
    A --> C["Online Documentation"]
    A --> D["Local Installation"]
    
    B --> B1["Complete Source Code"]
    B --> B2["Latest Updates"]
    B --> B3["Issue Tracking"]
    
    C --> C1["pytorch.wiki Website"]
    C --> C2["Web-friendly Format"]
    C --> C3["No Installation Required"]
    
    D --> D1["Clone Repository"]
    D --> D2["Run Jupyter Notebooks"]
    D --> D3["Offline Access"]
    
    B1 --> E["Direct URL: github.com/zergtant/pytorch-handbook"]
    C1 --> F["Direct URL: pytorch.wiki"]
```

Sources: [README.md:14-20](), [script/mkdocs.yml:1-16]()

### Online Documentation

The handbook is available as an online website at https://www.pytorch.wiki/, which is a mirror of the GitHub repository optimized for reading. This site doesn't require any installation and provides fast access without being blocked by firewalls.

### GitHub Repository

The complete source code for the handbook is available at the GitHub repository. This is useful for:
- Accessing the latest updates
- Downloading notebooks to run locally
- Reporting issues or contributing improvements
- Viewing the full history of changes

### Local Installation

To use the handbook locally:

1. Clone the repository
2. Set up a Python environment with Jupyter Notebook
3. Run the notebooks locally to interact with the code

## Handbook Versioning

The PyTorch Handbook is versioned to match the PyTorch library versions:

```mermaid
flowchart LR
    A["PyTorch Version"] --> B["Handbook Version"]
    B --> C["Compatibility"]
    
    subgraph "Version Information"
        D["Current Version: 1.11"]
        E["Version Change Log"]
        F["Major Updates Summary"]
    end
    
    C --> G["Code Examples"]
    C --> H["API References"]
    C --> I["Features"]
```

Sources: [README.md:11-14](), [pytorch-changelog.md]() (referenced in README)

The version information ensures that users know which PyTorch version the handbook is compatible with. A changelog is maintained to summarize major changes between versions, helping users understand the differences when upgrading.

## Community Resources

The handbook provides several community resources for additional support:

| Resource | Description | Access |
|----------|-------------|--------|
| QQ Group | Community discussion group for handbook users | Group #760443051 (see README for QR code) |
| GitHub Issues | Report errors or suggest improvements | File issues on the GitHub repository |
| Public Account | Daily sharing of technical articles | Follow the WeChat public account (see README for QR code) |

Sources: [README.md:22-41]()

## Navigation Guide

To effectively use the PyTorch Handbook:

1. **For beginners**: Start with Chapter 1 for installation and basic concepts, followed by Chapter 2 for fundamental PyTorch components
2. **For intermediate users**: Focus on Chapter 3 for practical implementations and Chapter 4 for advanced techniques
3. **For project applications**: Chapter 5 provides domain-specific applications
4. **For supplementary tools**: Chapters 6 and 7 offer additional resources and references

Each chapter builds on knowledge from previous chapters, following a logical learning progression from PyTorch basics to advanced applications.

```mermaid
flowchart LR
    A["Learning Path"] --> B["Installation (Ch 1)"]
    B --> C["Fundamentals (Ch 2)"]
    C --> D["Practice (Ch 3)"]
    D --> E["Advanced (Ch 4)"]
    E --> F["Applications (Ch 5)"]
    
    subgraph "Reference Resources"
        G["Resources (Ch 6)"]
        H["Appendix (Ch 7)"]
    end
    
    C -.-> G
    D -.-> G
    E -.-> G
    F -.-> G
    
    C -.-> H
    D -.-> H
    E -.-> H
    F -.-> H
```

Sources: [README.md:53-152]()

## File Structure and Code Organization

The PyTorch Handbook repository follows a consistent structure to organize its content:

```mermaid
flowchart TD
    A["Repository Root"] --> B["chapter1/"]
    A --> C["chapter2/"]
    A --> D["chapter3/"]
    A --> E["chapter4/"]
    A --> F["chapter5/"]
    A --> G["torchaudio/"]
    A --> H["pi/"]
    A --> I["script/"]
    
    B --> B1["1.1-pytorch-introduction.md"]
    B --> B2["1.2-pytorch-installation.md"]
    B --> B3["1.3-deep-learning-with-pytorch-60-minute-blitz.md"]
    B --> B4["1_tensor_tutorial.ipynb"]
    
    C --> C1["2.1.1.pytorch-basics-tensor.ipynb"]
    C --> C2["2.1.2-pytorch-basics-autograd.ipynb"]
    
    I --> I1["mkdocs.yml"]
    I --> I2["readme.md"]
```

Sources: [README.md:53-152](), [script/mkdocs.yml:1-16](), [script/readme.md:1-27]()

The main content is organized by chapters in separate directories. Each chapter contains:
- Markdown files (.md) for theoretical content
- Jupyter Notebooks (.ipynb) for interactive tutorials
- Supporting resources like images

The `script` directory contains utilities for converting notebooks to other formats and generating documentation.

## Contributing to the Handbook

The PyTorch Handbook is an open-source project that welcomes contributions:

- **For minor corrections**: Submit pull requests directly for typo fixes or small clarifications
- **For version updates**: Ensure your contributions match the current version being worked on
- **For issue reporting**: Use GitHub issues to report problems or request features

Sources: [README.md:43-52]()

## License Information

The PyTorch Handbook is licensed under the Creative Commons Attribution-NonCommercial-ShareAlike 3.0 China Mainland License (CC BY-NC-SA 3.0 CN), allowing for sharing and adaptation with proper attribution for non-commercial purposes.

Sources: [README.md:157-161]()

---

# Page: PyTorch Fundamentals

# PyTorch Fundamentals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/2_autograd_tutorial.ipynb](chapter1/2_autograd_tutorial.ipynb)
- [chapter2/2.1.1.pytorch-basics-tensor.ipynb](chapter2/2.1.1.pytorch-basics-tensor.ipynb)
- [chapter2/2.1.2-pytorch-basics-autograd.ipynb](chapter2/2.1.2-pytorch-basics-autograd.ipynb)
- [chapter2/readme.md](chapter2/readme.md)

</details>



## Purpose and Scope

This document introduces the core components and concepts of PyTorch that form the foundation for deep learning. It covers the essential building blocks you need to understand before building neural networks with PyTorch: tensors, automatic differentiation (autograd), neural network basics, and data handling. For more advanced topics like specific neural network architectures, see [Neural Network Architectures](#3), and for practical implementations, refer to [Practical Examples](#4).

## Core PyTorch Components

The following diagram illustrates the primary components of the PyTorch framework and how they relate to each other:

```mermaid
graph TD
    A["PyTorch"] --> B["torch.Tensor"]
    A --> C["torch.autograd"]
    A --> D["torch.nn"]
    A --> E["torch.optim"]
    A --> F["torch.utils.data"]
    
    B --> B1["Basic Operations"]
    B --> B2["Device Management"]
    B --> B3["Type Conversion"]
    
    C --> C1["Automatic Differentiation"]
    C --> C2["Backward Computation"]
    C --> C3["Gradient Access"]
    
    D --> D1["Neural Network Layers"]
    D --> D2["Activation Functions"]
    D --> D3["Loss Functions"]
    
    E --> E1["Optimizers"]
    E --> E2["Learning Rate Scheduling"]
    
    F --> F1["Datasets"]
    F --> F2["Data Loading"]
    F --> F3["Transformations"]
```

Sources: [chapter2/readme.md:1-22]()

## Tensors - The Fundamental Data Structure

Tensors are the core data structure in PyTorch. Similar to NumPy's ndarray, tensors represent multi-dimensional arrays that can be processed on both CPU and GPU.

### Tensor Basics

A tensor is a multi-dimensional matrix containing elements of a single data type. The rank (number of dimensions) of a tensor can range from 0 (scalar) to n (n-dimensional array).

```mermaid
graph LR
    A["Tensor Hierarchy"] --> B["Scalar (Rank 0)"]
    A --> C["Vector (Rank 1)"]
    A --> D["Matrix (Rank 2)"]
    A --> E["N-dimensional (Rank n)"]
    
    B --> B1["tensor(3.14)"]
    C --> C1["tensor([1, 2, 3])"]
    D --> D1["tensor([[1, 2], [3, 4]])"]
    E --> E1["tensor([[[...]]]) "]
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:36-53](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:167-172]()

Creating a tensor can be done in several ways:

```python
# Creating a tensor from scratch
x = torch.rand(2, 3)               # Random values in [0,1]
y = torch.ones(2, 2)               # All ones
z = torch.zeros(2, 2)              # All zeros
i = torch.eye(2, 2)                # Identity matrix
s = torch.tensor(3.1415)           # Scalar from value
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:63-67](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:680-747]()

### Tensor Properties and Operations

Tensors have several key properties and methods:

| Property/Method | Description | Example |
|-----------------|-------------|---------|
| `.shape` or `.size()` | Returns tensor dimensions | `x.shape` or `x.size()` |
| `.dtype` | Returns tensor data type | `x.dtype` |
| `.device` | Returns the device where tensor is stored | `x.device` |
| `.item()` | Retrieves a scalar value from a single-element tensor | `scalar.item()` |
| `.to(device)` | Moves tensor to specified device (CPU/GPU) | `x.to('cuda')` |

Common tensor operations:

```python
# Basic operations
z = x + y                          # Addition
z = torch.sum(x, dim=1)            # Sum along dimension
max_val, max_idx = torch.max(x, dim=1)  # Maximum value and its index
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:72-95](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:773-814]()

### Data Types

PyTorch tensors support multiple data types:

| Data Type | PyTorch Method | Description |
|-----------|---------------|-------------|
| 32-bit float | `.float()` | Default tensor type |
| 64-bit float | `.double()` | Double precision |
| 32-bit integer | `.int()` | Integer type |
| 64-bit integer | `.long()` | Long integer |
| 16-bit integer | `.short()` | Short integer |
| 8-bit integer | `.char()` | Character/byte |
| 16-bit float | `.half()` | Half precision |

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:293-304](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:321-451]()

### Device Management (CPU/GPU)

One of PyTorch's key features is seamless CPU/GPU switching:

```python
# Check if CUDA is available
device = torch.device("cuda" if torch.cuda.is_available() else "cpu")

# Move tensors between devices
x_cpu = torch.rand(3, 3)           # Tensor on CPU
x_gpu = x_cpu.to(device)           # Move to GPU (if available)
x_cpu_again = x_gpu.cpu()          # Move back to CPU
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:527-643]()

### NumPy Interoperability

PyTorch provides seamless integration with NumPy:

```python
# Convert between PyTorch tensors and NumPy arrays
numpy_array = tensor.numpy()       # Tensor to NumPy
tensor = torch.from_numpy(numpy_array)  # NumPy to tensor
```

Important note: Tensor and NumPy array share the same memory location (when on CPU). Changes to one will be reflected in the other.

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:457-521]()

## Autograd - Automatic Differentiation

PyTorch's autograd system provides automatic differentiation for all operations on tensors. This enables the computation of gradients needed for optimizing neural network parameters.

```mermaid
flowchart TD
    A["Tensor Creation<br>requires_grad=True"] --> B["Forward Operations<br>z = x + y"]
    B --> C["Computation Graph<br>z.grad_fn"]
    C --> D["Backward Pass<br>z.backward()"]
    D --> E["Gradient Access<br>x.grad, y.grad"]
    
    subgraph "Computation Elements"
        F["Leaf Nodes<br>Manual Creation"]
        G["Intermediate Nodes<br>From Operations"]
        H["grad_fn<br>Records Operations"]
        I["AccumulateGrad<br>Terminal Nodes"]
    end
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:34-52](), [chapter1/2_autograd_tutorial.ipynb:19-56]()

### Gradient Tracking

To enable automatic gradient computation, set `requires_grad=True` when creating a tensor or use `.requires_grad_()` on an existing tensor:

```python
x = torch.ones(2, 2, requires_grad=True)
y = torch.rand(2, 2)
y.requires_grad_(True)  # Enable gradient tracking on existing tensor
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:64-93](), [chapter1/2_autograd_tutorial.ipynb:85-102]()

### Computing Gradients

After performing operations on tensors with gradient tracking enabled, you can compute gradients using the `.backward()` method:

```python
# Simple computation
z = x * y               # Operation creates computation graph
z.backward()            # Compute gradients
print(x.grad)           # Access gradients w.r.t. x
```

For non-scalar outputs (tensors with more than one element), you need to specify a gradient argument to `.backward()`:

```python
# For non-scalar outputs
z = x**2 + y**3
z.backward(torch.ones_like(x))  # Specify gradient argument
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:122-202](), [chapter1/2_autograd_tutorial.ipynb:223-261]()

### Disabling Gradient Tracking

You can temporarily disable gradient tracking using `torch.no_grad()` context manager:

```python
with torch.no_grad():
    # Operations here don't track gradients
    z = x + y
```

This is useful during model evaluation or when you need to perform operations that shouldn't affect gradients.

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:266-292](), [chapter1/2_autograd_tutorial.ipynb:360-385]()

### How Autograd Works Internally

PyTorch builds a directed acyclic graph (DAG) representing the computation history:

1. Each tensor has a `.grad_fn` attribute that references the function that created it
2. Leaf tensors (created by the user) have `.grad_fn = None` and `.is_leaf = True`
3. During backward pass, gradients are propagated from output to input tensors
4. Gradients accumulate in the `.grad` attribute of leaf tensors

```python
# Examining the computation graph
z = x**2 + y**3
print(z.grad_fn)        # Shows AddBackward0
print(z.grad_fn.next_functions)  # Shows PowBackward0 operations
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:304-1096]()

### Custom Autograd Functions

You can define custom autograd functions by subclassing `torch.autograd.Function` and implementing `forward` and `backward` methods:

```python
from torch.autograd import Function

class CustomFunction(Function):
    @staticmethod
    def forward(ctx, input, constant):
        ctx.constant = constant  # Save for backward
        return input * constant

    @staticmethod
    def backward(ctx, grad_output):
        return grad_output * ctx.constant, None  # Return gradients for inputs
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1102-1154]()

## Neural Networks with nn Module

The `torch.nn` module provides the building blocks for creating neural networks.

```mermaid
flowchart TD
    A["torch.nn"] --> B["nn.Module<br>Base Class"]
    A --> C["nn.functional<br>Activation Functions"]
    A --> D["nn.Parameter<br>Trainable Parameters"]
    A --> E["Loss Functions<br>nn.MSELoss, etc."]
    
    B --> F["Layers<br>Linear, Conv2d, etc."]
    F --> G["Sequential<br>Layer Container"]
    
    subgraph "Custom Module"
        CM1["__init__(self)<br>Define layers"]
        CM2["forward(self, x)<br>Define computation"]
        CM1 --> CM2
    end
    
    B --> CM1
```

Sources: [chapter2/readme.md:5-9](), [chapter1/2_autograd_tutorial.ipynb:1-15]()

Key components of the `nn` module:

1. `nn.Module`: Base class for all neural network modules
2. Layers: `nn.Linear`, `nn.Conv2d`, `nn.LSTM`, etc.
3. Activation functions: `nn.ReLU`, `nn.Sigmoid`, etc.
4. Loss functions: `nn.MSELoss`, `nn.CrossEntropyLoss`, etc.

## Data Loading and Processing

PyTorch provides tools for efficient data loading and preprocessing through the `torch.utils.data` module.

```mermaid
flowchart LR
    A["torch.utils.data"] --> B["Dataset<br>Abstract Class"]
    A --> C["DataLoader<br>Batch Processing"]
    A --> D["transforms<br>Data Transformations"]
    
    B --> E["TensorDataset"]
    B --> F["Custom Datasets"]
    
    subgraph "DataLoader Features"
        DL1["Batching"]
        DL2["Shuffling"]
        DL3["Multiprocessing"]
        DL4["Custom Sampling"]
    end
    
    C --> DL1
    C --> DL2
    C --> DL3
    C --> DL4
```

Sources: [chapter2/readme.md:5-9]()

Key components for data handling:

1. `Dataset`: Abstract class for representing a dataset
2. `DataLoader`: Provides iteration over the dataset with batching, shuffling, and multiprocessing
3. `transforms`: Tools for data preprocessing and augmentation

## PyTorch Computation Model

The following diagram illustrates the typical PyTorch workflow for training neural networks:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Forward Pass"]
    C --> D["Loss Calculation"]
    D --> E["Backward Pass"]
    E --> F["Parameter Update"]
    F -->|Next Batch| C
    
    subgraph "PyTorch Components"
        P1["Tensor"]
        P2["Autograd"]
        P3["nn Module"]
        P4["Optimizer"]
    end
    
    A -.-> P1
    B -.-> P3
    C -.-> P1
    D -.-> P3
    E -.-> P2
    F -.-> P4
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1-33](), [chapter1/2_autograd_tutorial.ipynb:1-18]()

## Key Concepts Summary

| Concept | Description | Key Components |
|---------|-------------|----------------|
| Tensor | Multi-dimensional array | Creation, operations, device management |
| Autograd | Automatic differentiation | Gradient tracking, backward pass |
| nn Module | Neural network building blocks | Layers, activations, loss functions |
| Data Handling | Data loading and preprocessing | Dataset, DataLoader, transforms |
| Optimization | Parameter updates | Optimizers, learning rate scheduling |

PyTorch's design philosophy integrates these components to provide a flexible, intuitive framework for building deep learning models. The core strength lies in its imperative programming style combined with automatic differentiation, allowing for dynamic computation graphs that can change during runtime.

Sources: [chapter2/readme.md:1-22](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:6-10]()

---

# Page: Tensor Operations

# Tensor Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/1_tensor_tutorial.ipynb](chapter1/1_tensor_tutorial.ipynb)
- [chapter2/2.1.1.pytorch-basics-tensor.ipynb](chapter2/2.1.1.pytorch-basics-tensor.ipynb)
- [chapter2/2.1.2-pytorch-basics-autograd.ipynb](chapter2/2.1.2-pytorch-basics-autograd.ipynb)

</details>



This document provides a comprehensive explanation of tensor operations in PyTorch, covering their creation, manipulation, and various operations. Tensors are the fundamental data structure in PyTorch, analogous to NumPy's ndarray but with additional capabilities such as GPU computation support. For information about automatic differentiation with tensors, see [Autograd and Automatic Differentiation](#2.2).

## Introduction to Tensors

In PyTorch, tensors are multi-dimensional arrays that serve as the basic computational unit. They are the PyTorch equivalent of NumPy's ndarrays with the added ability to run on GPUs to accelerate numerical computations. 

The term "tensor" in mathematics refers to a multi-dimensional array with certain transformation properties. In the context of deep learning:
- 0-dimensional tensors are scalars (single values)
- 1-dimensional tensors are vectors
- 2-dimensional tensors are matrices
- 3+ dimensional tensors are called higher-dimensional tensors

Tensor Operations in PyTorch Diagram:

```mermaid
graph TD
    TensorOps["Tensor Operations"] --> CreationOps["Creation Operations"]
    TensorOps --> ManipulationOps["Manipulation Operations"]
    TensorOps --> MathOps["Mathematical Operations"]
    TensorOps --> DeviceOps["Device Operations"]
    TensorOps --> ConversionOps["Conversion Operations"]
    
    CreationOps --> Rand["torch.rand()"]
    CreationOps --> Randn["torch.randn()"]
    CreationOps --> Zeros["torch.zeros()"]
    CreationOps --> Ones["torch.ones()"]
    CreationOps --> Eye["torch.eye()"]
    CreationOps --> TensorFunc["torch.tensor()"]
    
    ManipulationOps --> Reshaping["Reshaping: view(), reshape()"]
    ManipulationOps --> Indexing["Indexing/Slicing"]
    ManipulationOps --> Concatenation["cat(), stack()"]
    ManipulationOps --> Splitting["split(), chunk()"]
    
    MathOps --> Arithmetic["add(), sub(), mul(), div()"]
    MathOps --> ElementWise["sin(), exp(), log()"]
    MathOps --> Reduction["sum(), mean(), max()"]
    MathOps --> MatrixOps["mm(), matmul()"]
    
    DeviceOps --> Cuda[".cuda()"]
    DeviceOps --> Cpu[".cpu()"]
    DeviceOps --> To[".to(device)"]
    
    ConversionOps --> Numpy[".numpy()"]
    ConversionOps --> FromNumpy["torch.from_numpy()"]
    ConversionOps --> TypeConversion["float(), int(), long()"]
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:7-9](), [chapter1/1_tensor_tutorial.ipynb:16-33]()

## Tensor Creation

PyTorch provides various functions to create tensors:

| Creation Function | Description | Example |
|-------------------|-------------|---------|
| `torch.tensor()` | Creates tensor with data | `torch.tensor([5.5, 3])` |
| `torch.empty()` | Uninitialized tensor | `torch.empty(5, 3)` |
| `torch.rand()` | Random uniform [0,1] | `torch.rand(2, 3)` |
| `torch.randn()` | Random normal (0,1) | `torch.randn(4, 4)` |
| `torch.zeros()` | Filled with zeros | `torch.zeros(2, 2)` |
| `torch.ones()` | Filled with ones | `torch.ones(2, 2)` |
| `torch.eye()` | Identity matrix | `torch.eye(2, 2)` |

You can also create tensors based on existing tensors:

```
x = torch.rand(5, 3)
x_ones = torch.ones_like(x)       # Retains the shape of x
x_rand = torch.rand_like(x)       # Retains the shape of x
```

Tensor Creation Workflow:

```mermaid
graph TD
    Input["Input Data"] --> Choice["Choose Creation Method"]
    
    Choice --> FromData["From Existing Data"]
    Choice --> FromScratch["From Scratch"]
    Choice --> FromExisting["From Existing Tensor"]
    
    FromData --> TensorFunc["torch.tensor()"]
    
    FromScratch --> RandomInit["Random Initialization"]
    FromScratch --> ConstantInit["Constant Initialization"]
    
    RandomInit --> Rand["torch.rand()"]
    RandomInit --> Randn["torch.randn()"]
    
    ConstantInit --> Zeros["torch.zeros()"]
    ConstantInit --> Ones["torch.ones()"]
    ConstantInit --> Eye["torch.eye()"]
    
    FromExisting --> OnesLike["torch.ones_like()"]
    FromExisting --> ZerosLike["torch.zeros_like()"]
    FromExisting --> RandLike["torch.rand_like()"]
    
    TensorFunc --> Output["PyTorch Tensor"]
    Rand --> Output
    Randn --> Output
    Zeros --> Output
    Ones --> Output
    Eye --> Output
    OnesLike --> Output
    ZerosLike --> Output
    RandLike --> Output
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:65-67](), [chapter1/1_tensor_tutorial.ipynb:72-73](), [chapter1/1_tensor_tutorial.ipynb:102-103](), [chapter1/1_tensor_tutorial.ipynb:132-133](), [chapter1/1_tensor_tutorial.ipynb:158-159]()

## Tensor Properties

Tensors have several important properties that you can access:

1. **Shape**: The dimensions of the tensor.
   ```python
   x = torch.rand(2, 3)
   print(x.shape)      # Output: torch.Size([2, 3])
   print(x.size())     # Output: torch.Size([2, 3])
   ```

2. **Data Type**: The type of data stored in the tensor.
   ```python
   print(x.dtype)      # Default is typically torch.float32
   ```

3. **Device**: The device (CPU or GPU) where the tensor is stored.
   ```python
   print(x.device)     # e.g., 'cpu' or 'cuda:0'
   ```

4. **Requires Gradient**: Whether the tensor tracks operations for automatic differentiation.
   ```python
   x = torch.ones(2, 2, requires_grad=True)
   print(x.requires_grad)  # Output: True
   ```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:78-94](), [chapter1/1_tensor_tutorial.ipynb:222-223]()

## Basic Tensor Operations

### Arithmetic Operations

PyTorch supports standard arithmetic operations on tensors:

```python
x = torch.rand(5, 3)
y = torch.rand(5, 3)

# Addition
z = x + y  # Shorthand
z = torch.add(x, y)  # Function
```

Operations can also be performed in-place (modifying the tensor directly):

```python
y.add_(x)  # y = y + x (in-place)
```

Note: In-place operations are denoted with a trailing underscore (e.g., `add_`, `sub_`, etc.)

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:857-862](), [chapter1/1_tensor_tutorial.ipynb:259-260](), [chapter1/1_tensor_tutorial.ipynb:287-288](), [chapter1/1_tensor_tutorial.ipynb:348-349]()

### Indexing and Slicing

Tensors can be indexed and sliced similarly to NumPy arrays:

```python
x = torch.rand(5, 3)
print(x[:, 1])  # All rows, second column
print(x[0, :])  # First row, all columns
print(x[2, 2])  # Third row, third column
```

Sources: [chapter1/1_tensor_tutorial.ipynb:377-378]()

### Reshaping Operations

PyTorch provides methods to reshape tensors without changing their data:

1. **View Operation**: Changes the shape without copying data
   ```python
   x = torch.randn(4, 4)
   y = x.view(16)      # Reshape to 1D tensor
   z = x.view(-1, 8)   # -1 is inferred from other dimensions
   ```

2. **Squeeze/Unsqueeze**: Remove or add dimensions of size 1
   ```python
   x = torch.rand(1, 2, 1, 3)
   y = x.squeeze()     # Remove all dimensions of size 1
   z = y.unsqueeze(0)  # Add dimension at index 0
   ```

Sources: [chapter1/1_tensor_tutorial.ipynb:404-407]()

## Data Type Conversion

Tensors can be converted between different data types:

```python
# 32-bit floating point
tensor_float = tensor.float()

# 64-bit integers
tensor_long = tensor.long()

# 32-bit integers
tensor_int = tensor.int()

# 16-bit integers
tensor_short = tensor.short()

# 16-bit floating point
tensor_half = tensor.half()

# 8-bit integers
tensor_char = tensor.char()
tensor_byte = tensor.byte()
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:293-303](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:320-450]()

## Conversion Between Tensors and NumPy Arrays

PyTorch tensors can be easily converted to and from NumPy arrays:

NumPy Array to Tensor Conversion:

```mermaid
graph LR
    NumpyArray["NumPy Array"] -- "torch.from_numpy()" --> PyTorchTensor["PyTorch Tensor"]
    PyTorchTensor -- ".numpy()" --> NumpyArray
    SharedMemory["Shared Memory"] --> NumpyArray
    SharedMemory --> PyTorchTensor
    Change["Change in one affects<br>the other due to<br>shared memory"] --> SharedMemory
```

Important: Tensors and NumPy arrays created through conversion **share the same memory location**. Changes in one will affect the other.

```python
# Tensor to NumPy
tensor = torch.ones(5)
numpy_array = tensor.numpy()

# NumPy to Tensor
import numpy as np
numpy_array = np.ones(5)
tensor = torch.from_numpy(numpy_array)
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:457-459](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:475-483](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:490-514](), [chapter1/1_tensor_tutorial.ipynb:459-494](), [chapter1/1_tensor_tutorial.ipynb:533-554]()

## Device Operations

A major advantage of PyTorch over NumPy is the ability to run operations on GPU. Tensors can be moved between CPU and GPU:

Device Transfer Workflow:

```mermaid
graph TD
    StartTensor["CPU Tensor"] --> CheckGPU["Check GPU Availability<br>torch.cuda.is_available()"]
    
    CheckGPU -- "Yes" --> MoveMethod["Choose Transfer Method"]
    CheckGPU -- "No" --> StayOnCPU["Remain on CPU"]
    
    MoveMethod --> CudaMethod[".cuda() Method"]
    MoveMethod --> ToMethod[".to() Method"]
    
    CudaMethod --> GPUTensor["GPU Tensor<br>(CUDA Tensor)"]
    ToMethod --> DeviceObj["Create Device Object<br>device = torch.device('cuda')"]
    DeviceObj --> ToDevice["tensor.to(device)"]
    ToDevice --> GPUTensor
    
    GPUTensor --> ReturnToCPU["Return to CPU<br>.cpu() or .to('cpu')"]
    ReturnToCPU --> CPUReturn["CPU Tensor"]
```

```python
# Check if CUDA is available
if torch.cuda.is_available():
    device = torch.device("cuda")  # CUDA device object
    y = torch.ones_like(x, device=device)  # Create directly on GPU
    x = x.to(device)  # Move tensor to GPU
    z = x + y  # Operation on GPU
    
    # Move back to CPU
    z = z.to("cpu")
```

Alternative methods:
```python
# Move to GPU
gpu_tensor = cpu_tensor.cuda()  

# Move back to CPU
cpu_tensor = gpu_tensor.cpu()
```

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:527-530](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:547-553](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:571-574](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:597-602](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:629-642](), [chapter1/1_tensor_tutorial.ipynb:567-596]()

## Common Tensor Operations

### Mathematical Operations

| Operation | PyTorch Function | Description |
|-----------|------------------|-------------|
| Addition | `torch.add(a, b)` or `a + b` | Element-wise addition |
| Subtraction | `torch.sub(a, b)` or `a - b` | Element-wise subtraction |
| Multiplication | `torch.mul(a, b)` or `a * b` | Element-wise multiplication |
| Division | `torch.div(a, b)` or `a / b` | Element-wise division |
| Matrix Multiplication | `torch.mm(a, b)` or `a.mm(b)` | Matrix multiplication |
| Matrix-matrix product | `torch.matmul(a, b)` or `a @ b` | Matrix product |
| Max | `torch.max(a, dim)` | Maximum values along dimension |
| Sum | `torch.sum(a, dim)` | Sum along dimension |
| Mean | `torch.mean(a, dim)` | Mean along dimension |

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:773-797](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:804-813](), [chapter1/1_tensor_tutorial.ipynb:235-260](), [chapter1/1_tensor_tutorial.ipynb:287-288]()

### Tensor Manipulation Operations

Here's a common workflow for tensor manipulation operations:

```mermaid
graph LR
    Create["Create Tensor<br>torch.rand(4, 4)"] --> Size["Check Size<br>tensor.size()"]
    Size --> Reshape["Reshape<br>tensor.view(16)"]
    Reshape --> Slice["Slice<br>tensor[:, 1]"]
    Slice --> Concat["Concatenate<br>torch.cat([t1, t2])"]
    Concat --> Math["Math Operations<br>t1 + t2, torch.mm(t1, t2)"]
    Math --> Device["Device Transfer<br>tensor.to('cuda')"]
    Device --> Convert["Convert to NumPy<br>tensor.numpy()"]
```

Sources: [chapter1/1_tensor_tutorial.ipynb:235-260](), [chapter1/1_tensor_tutorial.ipynb:377-378](), [chapter1/1_tensor_tutorial.ipynb:404-407]()

## Working with Scalar Values

For tensors that contain only a single element (scalars), PyTorch provides the `.item()` method to extract the Python number:

```python
x = torch.tensor(3.1416)
python_value = x.item()  # Returns 3.1416 as a Python float
```

This is particularly useful when computing single-value metrics like loss during training.

Sources: [chapter2/2.1.1.pytorch-basics-tensor.ipynb:199-211](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:237-251](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:286-287](), [chapter1/1_tensor_tutorial.ipynb:414-435]()

## In-place vs. Out-of-place Operations

PyTorch provides two types of operations:

1. **Out-of-place operations**: Return a new tensor without modifying the source tensor.
   ```python
   y = x + z  # Creates a new tensor y
   ```

2. **In-place operations**: Modify the tensor directly, typically have an underscore suffix.
   ```python
   x.add_(z)  # Modifies x in-place, equivalent to x = x + z
   ```

In-place operations are typically more memory-efficient, but they can cause issues with autograd when tracking gradients.

Sources: [chapter1/1_tensor_tutorial.ipynb:347-351](), [chapter2/2.1.1.pytorch-basics-tensor.ipynb:857-862]()

## Conclusion

This page has covered the fundamental tensor operations in PyTorch, including creation, properties, arithmetic operations, reshaping, indexing, device transfers, and NumPy conversions. Understanding these operations is essential for effectively using PyTorch for deep learning and other tensor-based computations.

For information about building upon these operations for automatic differentiation, please refer to [Autograd and Automatic Differentiation](#2.2).

---

# Page: Autograd and Automatic Differentiation

# Autograd and Automatic Differentiation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/2_autograd_tutorial.ipynb](chapter1/2_autograd_tutorial.ipynb)
- [chapter2/2.1.1.pytorch-basics-tensor.ipynb](chapter2/2.1.1.pytorch-basics-tensor.ipynb)
- [chapter2/2.1.2-pytorch-basics-autograd.ipynb](chapter2/2.1.2-pytorch-basics-autograd.ipynb)

</details>



## Purpose and Scope

This document provides a comprehensive overview of PyTorch's automatic differentiation system, commonly referred to as Autograd. We cover the core principles, implementation details, and practical usage of the Autograd module, which forms the computational backbone of all neural networks in PyTorch by efficiently calculating gradients for optimization algorithms. For information about neural network basics built on top of these gradient calculations, see [Neural Network Basics](#2.3).

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:34-39](), [chapter1/2_autograd_tutorial.ipynb:16-25]()

## Introduction to Autograd

Autograd is PyTorch's automatic differentiation engine that powers neural network training. It calculates gradients automatically by tracking operations performed on tensors that have gradient tracking enabled. This eliminates the need for manual derivative calculations, which would be error-prone and time-consuming for complex neural networks.

The Autograd module records every operation that you perform on tensors with `requires_grad=True`, building a dynamic computational graph that precisely encodes the complete calculation history. This graph is then used to compute gradients efficiently when the `.backward()` method is called.

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:34-39](), [chapter1/2_autograd_tutorial.ipynb:22-25]()

## Key Concepts

### Tensor Gradient Tracking

In PyTorch, tensors are the fundamental data structure (similar to NumPy's ndarray but with additional capabilities). When creating a tensor, you can enable gradient tracking by setting the `requires_grad` flag to `True`:

```python
x = torch.rand(5, 5, requires_grad=True)
```

All operations performed on this tensor will be tracked in the computational graph.

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:65-66](), [chapter1/2_autograd_tutorial.ipynb:99-101]()

### Computational Graph

**Diagram: PyTorch Autograd Computational Graph Structure**

```mermaid
graph LR
    A["Input Tensors<br/>(is_leaf=True)"] --> B["Operations<br/>(Functions)"]
    B --> C["Resulting Tensors<br/>(grad_fn references Function)"]
    C --> D["More Operations"]
    D --> E["Final Result<br/>(typically scalar for loss)"]
    
    subgraph "Backward Pass (Gradient Computation)"
        E -. "backward()" .-> D
        D -. "computes gradients" .-> C
        C -. "computes gradients" .-> B
        B -. "accumulates gradients<br/>in .grad attribute" .-> A
    end
```

PyTorch builds a directed acyclic graph (DAG) that tracks the complete history of operations performed on tensors. In this graph:

- **Leaf nodes**: Tensors that you create directly (e.g., `x = torch.rand(5, 5, requires_grad=True)`)
- **Internal nodes**: Functions that produce output tensors from input tensors
- **Edges**: Connections representing data flow between operations

When a tensor is created through an operation, it contains:
- `.grad_fn`: A reference to the function that created the tensor
- `.grad`: A tensor of the same shape that will store gradient values (created when `.backward()` is called)
- `.is_leaf`: A boolean flag indicating if the tensor is a leaf node (created by the user) or not

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:154-157](), [chapter1/2_autograd_tutorial.ipynb:46-56]()

### Forward and Backward Passes

**Diagram: Forward and Backward Pass in PyTorch Autograd**

```mermaid
flowchart TB
    subgraph "Forward Pass"
        A["x (input tensor)"] --> B["Operation 1"]
        B --> C["Intermediate Tensor"]
        C --> D["Operation 2"]
        D --> E["Output Tensor (e.g., Loss)"]
    end
    
    subgraph "Backward Pass"
        E -. "backward()" .-> F["Compute ∂E/∂D"]
        F -. "Chain Rule" .-> G["Compute ∂E/∂C"]
        G -. "Chain Rule" .-> H["Compute ∂E/∂x"]
        H -. "Store in" .-> I["x.grad"]
    end
    
    style A fill:#fff
    style B fill:#fff
    style C fill:#fff
    style D fill:#fff
    style E fill:#fff
    style F fill:#fff
    style G fill:#fff
    style H fill:#fff
    style I fill:#fff
```

1. **Forward Pass**: Normal computation of tensor operations, building the computational graph
2. **Backward Pass**: Gradient computation that occurs when `.backward()` is called, propagating gradients from the output back to the inputs using the chain rule

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:153-157](), [chapter1/2_autograd_tutorial.ipynb:222-225]()

## Basic Usage of Autograd

### Creating Tensors with Gradient Tracking

To enable gradient tracking on a tensor, set `requires_grad=True` during creation:

```python
x = torch.ones(2, 2, requires_grad=True)
```

You can also enable gradient tracking on an existing tensor:

```python
a = torch.randn(2, 2)
a.requires_grad_(True)  # Note the underscore, indicating in-place operation
```

Sources: [chapter1/2_autograd_tutorial.ipynb:100-101](), [chapter1/2_autograd_tutorial.ipynb:210-216]()

### Simple Gradient Calculation

Here's a simple example of gradient calculation:

```python
# Create tensors with gradient tracking
x = torch.ones(2, 2, requires_grad=True)

# Perform operations
y = x + 2
z = y * y * 3
out = z.mean()

# Compute gradients
out.backward()

# Access gradients
print(x.grad)  # Tensor of shape 2x2 with gradient values
```

The `backward()` method computes the gradient of `out` with respect to `x`. For scalar outputs like `out` in this example, you don't need to provide any arguments to `backward()`.

Sources: [chapter1/2_autograd_tutorial.ipynb:126-128](), [chapter1/2_autograd_tutorial.ipynb:164-183](), [chapter1/2_autograd_tutorial.ipynb:235-238]()

### Non-Scalar Outputs

For non-scalar outputs, you need to provide a gradient tensor of matching shape to `backward()`:

```python
# Create a tensor
x = torch.randn(3, requires_grad=True)

# Perform operations
y = x * 2
while y.data.norm() < 1000:
    y = y * 2

# For non-scalar outputs, provide a gradient tensor to backward()
gradients = torch.tensor([0.1, 1.0, 0.0001], dtype=torch.float)
y.backward(gradients)

print(x.grad)  # Contains the gradient of each element of y with respect to x
```

This is equivalent to computing the vector-Jacobian product between the provided gradient and the Jacobian matrix of `y` with respect to `x`.

Sources: [chapter1/2_autograd_tutorial.ipynb:319-354](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:257-260]()

### Disabling Gradient Tracking

Sometimes you want to perform operations without tracking gradients, such as during model evaluation or when implementing custom training loops:

```python
with torch.no_grad():
    # Operations here won't track gradients
    x = x * 2
```

This is useful for:
- Evaluating models during inference
- Improving performance when gradients aren't needed
- Reducing memory usage

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:266-267](), [chapter1/2_autograd_tutorial.ipynb:37-40](), [chapter1/2_autograd_tutorial.ipynb:382-384]()

## How Autograd Works Internally

### Computational Graph Exploration

To understand how autograd works internally, let's explore the computational graph for a simple operation:

```python
x = torch.rand(5, 5, requires_grad=True)
y = torch.rand(5, 5, requires_grad=True)
z = x**2 + y**3
```

If we examine `z.grad_fn`, we find it's an `AddBackward0` function, indicating the last operation was addition. Further exploration reveals:

```python
z.grad_fn.next_functions  # Returns tuple of (PowBackward0, PowBackward0)
```

This shows that before the addition, there were two power operations: `x**2` and `y**3`.

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:304-307](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:926-928]()

**Diagram: Autograd Computational Graph for z = x^2 + y^3**

```mermaid
graph TD
    X["x<br/>(is_leaf=True)"] --> POW_X["PowBackward0<br/>(x^2)"]
    Y["y<br/>(is_leaf=True)"] --> POW_Y["PowBackward0<br/>(y^3)"]
    POW_X --> ADD["AddBackward0<br/>(x^2 + y^3)"]
    POW_Y --> ADD
    ADD --> Z["z<br/>(result tensor)"]
    
    subgraph "Backward Flow"
        Z -. ".backward()" .-> ADD
        ADD -. "compute gradients" .-> POW_X
        ADD -. "compute gradients" .-> POW_Y
        POW_X -. "accumulate in x.grad" .-> X
        POW_Y -. "accumulate in y.grad" .-> Y
    end
```

When `z.backward()` is called, the following happens:
1. `AddBackward0` is executed, computing gradients with respect to its inputs
2. These gradients are passed to the `PowBackward0` functions
3. The `PowBackward0` functions compute gradients with respect to `x` and `y`
4. These gradients are accumulated in `x.grad` and `y.grad`

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:926-946](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1088-1095]()

### The AccumulateGrad Function

At the end of the graph are special functions of type `AccumulateGrad`, which are responsible for accumulating gradients in the `.grad` attribute of leaf tensors:

```python
x_leaf = z.grad_fn.next_functions[0][0].next_functions[0][0]  # AccumulateGrad
x_leaf.variable  # Points to the original tensor x
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1013-1017](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1022-1023]()

## Extending Autograd with Custom Functions

You can extend PyTorch's autograd by creating custom functions that define new operations with their own forward and backward passes.

### Creating a Custom Function

To create a custom autograd function:
1. Subclass `torch.autograd.Function`
2. Implement `forward` and `backward` as static methods
3. Use the `apply` method to call your function

Here's an example of a custom function that multiplies a tensor by a constant:

```python
from torch.autograd.function import Function

class MulConstant(Function):
    @staticmethod 
    def forward(ctx, tensor, constant):
        # ctx is used to store information for the backward pass
        ctx.constant = constant
        return tensor * constant
    
    @staticmethod
    def backward(ctx, grad_output):
        # Return gradients for each input (tensor, constant)
        # For constant, we return None as we don't need its gradient
        return grad_output, None
```

To use the custom function:

```python
# Create a tensor with gradient tracking
a = torch.rand(3, 3, requires_grad=True)

# Apply the custom function
b = MulConstant.apply(a, 5)  # Multiplies a by 5

# Compute gradients
b.backward(torch.ones_like(a))

# Check the gradient of a
print(a.grad)  # Should be all ones since the gradient of a*5 with respect to a is 5
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1102-1154](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1181-1187](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1198-1202]()

**Diagram: Custom Autograd Function Integration**

```mermaid
graph TB
    A["Input Tensor<br/>(requires_grad=True)"] --> B["MulConstant.apply()"]
    C["Constant Value"] --> B
    B --> D["Output Tensor<br/>(grad_fn=MulConstantBackward)"]
    
    subgraph "Forward Pass (Static Method)"
        E["forward(ctx, tensor, constant)"] --> F["Store values in ctx"]
        F --> G["Return tensor * constant"]
    end
    
    subgraph "Backward Pass (Static Method)"
        H["backward(ctx, grad_output)"] --> I["Retrieve values from ctx"]
        I --> J["Return gradients for inputs<br/>(grad_output, None)"]
    end
    
    D -. "backward()" .-> H
    B -. "calls" .-> E
```

Custom functions are useful when:
- You need operations not available in PyTorch
- You want to optimize a specific computation
- You're implementing a novel algorithm

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:1102-1123]()

## Best Practices and Tips

### Memory Efficiency

The computational graph consumes memory. Use `with torch.no_grad():` during inference to prevent building the graph:

```python
with torch.no_grad():
    model_output = model(input_data)
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:290-292](), [chapter1/2_autograd_tutorial.ipynb:360-362]()

### Gradient Accumulation

By default, `backward()` accumulates gradients in the `.grad` attribute. If you want to compute fresh gradients for a new batch, remember to zero the gradients first:

```python
# In a typical training loop
optimizer.zero_grad()  # Clear existing gradients
output = model(input)
loss = loss_function(output, target)
loss.backward()  # Compute gradients
optimizer.step()  # Update weights
```

### Detecting Leaf vs. Non-leaf Tensors

Use the `.is_leaf` attribute to check if a tensor is a leaf node in the computational graph:

```python
x = torch.rand(5, 5, requires_grad=True)  # User-created tensor
y = x + 2  # Result of an operation

print(x.is_leaf)  # True
print(y.is_leaf)  # False
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:799-803]()

## Historical Context

Prior to PyTorch 0.4, autograd functionality was implemented through the `Variable` class that wrapped `Tensor` objects. Since version 0.4, `Variable` has been merged into the `Tensor` class, and the `Variable` class is now deprecated.

The old workflow used:
```python
# Pre-0.4
from torch.autograd import Variable
x = Variable(torch.tensor([1.0]), requires_grad=True)
```

The current approach is simpler:
```python
# 0.4 and later
x = torch.tensor([1.0], requires_grad=True)
```

Sources: [chapter2/2.1.2-pytorch-basics-autograd.ipynb:37-39](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:42-52]()

## Summary

PyTorch's Autograd system provides automatic differentiation capabilities that are:

1. **Dynamic**: The computational graph is built on-the-fly based on your code execution
2. **Efficient**: Gradients are computed optimally using the chain rule
3. **Flexible**: Supports custom operations through the Function API
4. **GPU-Accelerated**: Works seamlessly with CUDA tensors

This system forms the foundation for training neural networks in PyTorch, enabling efficient optimization through gradient-based methods like stochastic gradient descent.

Sources: [chapter1/2_autograd_tutorial.ipynb:22-25](), [chapter2/2.1.2-pytorch-basics-autograd.ipynb:34-36]()

---

# Page: Neural Network Basics

# Neural Network Basics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/3_neural_networks_tutorial.ipynb](chapter1/3_neural_networks_tutorial.ipynb)
- [chapter2/2.1.3-pytorch-basics-nerual-network.ipynb](chapter2/2.1.3-pytorch-basics-nerual-network.ipynb)
- [chapter2/2.3-deep-learning-neural-network-introduction.ipynb](chapter2/2.3-deep-learning-neural-network-introduction.ipynb)
- [chapter2/median_benchmark.csv](chapter2/median_benchmark.csv)

</details>



This document introduces the fundamental concepts of neural networks, their structure, and how they function. It covers the basic building blocks, activation functions, forward and backward propagation, and implementation using PyTorch. For detailed information about specific neural network architectures like Convolutional Neural Networks or Recurrent Neural Networks, see sections [3.1](#3.1) and [3.2](#3.2), respectively.

## 1. Introduction to Neural Networks

Neural networks are computational models inspired by the structure and function of biological neural systems. As defined by Kohonen (1988), neural networks are "systems of adaptive simple units that can simulate the interactive response of biological neural systems to real-world objects."

These networks consist of interconnected processing units (neurons) that work together to solve specific problems. Each neuron receives inputs, applies a transformation function, and produces an output that can be passed to other neurons.

Neural networks excel at tasks such as pattern recognition, classification, regression, and function approximation, making them powerful tools in machine learning.

Sources: [chapter2/2.3-deep-learning-neural-network-introduction.ipynb:15-28]()

## 2. Structure of Neural Networks

### 2.1 The Neuron

The neuron (or node) is the fundamental unit of a neural network. In biological neural networks, neurons become excited and send chemical signals to connected neurons when their electrical potential exceeds a threshold.

In artificial neural networks, each neuron:
1. Receives inputs (x) from previous neurons or external sources
2. Applies weights (w) to those inputs
3. Sums the weighted inputs
4. Passes the sum through an activation function
5. Produces an output (y)

```mermaid
flowchart LR
    subgraph "Neuron Structure"
        direction LR
        I1["Input x1"] --"Weight w1"--> S{{"Sum"}}
        I2["Input x2"] --"Weight w2"--> S
        I3["Input x3"] --"Weight w3"--> S
        S --> A["Activation\nFunction"]
        A --> O["Output y"]
        B["Bias"] --> S
    end
```

Sources: [chapter2/2.3-deep-learning-neural-network-introduction.ipynb:24-37]()

### 2.2 Network Architecture

Neural networks are typically organized in layers:

1. **Input Layer**: Receives the raw data or features
2. **Hidden Layers**: Intermediate layers that perform computations and feature transformations
3. **Output Layer**: Produces the final network prediction or output

Multiple layers of neurons connected together form a neural network. The depth of a network refers to the number of hidden layers it contains.

```mermaid
flowchart LR
    subgraph "Neural Network Architecture"
        subgraph "Input Layer"
            I1["Input 1"]
            I2["Input 2"]
            I3["Input 3"]
        end
        
        subgraph "Hidden Layer 1"
            H11["Neuron 1"]
            H12["Neuron 2"]
            H13["Neuron 3"]
            H14["Neuron 4"]
        end
        
        subgraph "Hidden Layer 2"
            H21["Neuron 1"]
            H22["Neuron 2"]
            H23["Neuron 3"]
        end
        
        subgraph "Output Layer"
            O1["Output 1"]
            O2["Output 2"]
        end
        
        I1 --> H11 & H12 & H13 & H14
        I2 --> H11 & H12 & H13 & H14
        I3 --> H11 & H12 & H13 & H14
        
        H11 --> H21 & H22 & H23
        H12 --> H21 & H22 & H23
        H13 --> H21 & H22 & H23
        H14 --> H21 & H22 & H23
        
        H21 --> O1 & O2
        H22 --> O1 & O2
        H23 --> O1 & O2
    end
```

Sources: [chapter2/2.3-deep-learning-neural-network-introduction.ipynb:43-48]()

## 3. Activation Functions

Activation functions introduce non-linearity into the neural network, enabling it to learn complex patterns. Without non-linear activation functions, multiple layers would simply perform a linear transformation equivalent to a single layer.

### 3.1 Common Activation Functions

#### Sigmoid Function
- Formula: $a = \frac{1}{1 + e^{-z}}$
- Range: (0, 1)
- Used primarily for binary classification output layers
- Drawbacks: Suffers from vanishing gradient problem for deep networks

#### Tanh Function
- Formula: $a = \frac{e^z - e^{-z}}{e^z + e^{-z}}$
- Range: (-1, 1)
- Zero-centered, which helps with optimization
- Still suffers from vanishing gradient problem

#### ReLU (Rectified Linear Unit)
- Formula: $a = max(0, z)$
- Range: [0, ∞)
- Benefits: Fast computation, helps mitigate vanishing gradient problem
- Drawback: "Dying ReLU" problem (neurons can become inactive)

#### Leaky ReLU
- Formula: $a = max(\alpha z, z)$ where α is a small constant (e.g., 0.01)
- Addresses the "dying ReLU" problem by allowing a small gradient when the unit is not active

```mermaid
flowchart LR
    subgraph "Common Activation Functions"
        direction TB
        A["Input z"]
        
        subgraph "Sigmoid"
            S["σ(z) = 1/(1+e^-z)"]
        end
        
        subgraph "Tanh"
            T["tanh(z) = (e^z-e^-z)/(e^z+e^-z)"]
        end
        
        subgraph "ReLU"
            R["ReLU(z) = max(0,z)"]
        end
        
        subgraph "Leaky ReLU"
            L["LeakyReLU(z) = max(αz,z)"]
        end
        
        A --> S
        A --> T
        A --> R
        A --> L
    end
```

Sources: [chapter2/2.3-deep-learning-neural-network-introduction.ipynb:54-324]()

## 4. Forward and Backward Propagation

### 4.1 Forward Propagation

Forward propagation is the process of passing input data through the network to generate an output. For each layer:
1. Receive inputs (either original data or outputs from previous layer)
2. Compute weighted sum of inputs (z = wx + b)
3. Apply activation function to the sum (a = f(z))
4. Pass the result to the next layer

This process continues until the output layer produces the final prediction.

### 4.2 Backward Propagation

Backward propagation (backpropagation) is the mechanism for updating network weights based on the error in the network's prediction. The process works as follows:
1. Calculate the error at the output layer
2. Compute how much each weight contributed to the error
3. Update weights to reduce the error
4. Propagate the error backwards through the network layers

```mermaid
flowchart LR
    subgraph "Forward and Backward Propagation"
        direction LR
        I["Input x"] --> H1["Hidden\nLayer 1"]
        H1 --> H2["Hidden\nLayer 2"]
        H2 --> O["Output\nLayer"]
        O --> P["Prediction ŷ"]
        P --> E["Error\nCalculation"]
        Y["Actual y"] --> E
        
        E --> B1["Backward\nPropagation"]
        B1 --> O
        O --> B2["Backward\nPropagation"]
        B2 --> H2
        H2 --> B3["Backward\nPropagation"]
        B3 --> H1
    end
```

Sources: [chapter2/2.3-deep-learning-neural-network-introduction.ipynb:329-352]()

## 5. Implementing Neural Networks with PyTorch

PyTorch provides the `torch.nn` module, which contains the building blocks for constructing neural networks. The main components include layers, activation functions, and optimization algorithms.

### 5.1 Creating a Network Class

In PyTorch, neural networks are defined by creating a class that inherits from `nn.Module`. A typical implementation includes:

1. Defining the network architecture in the `__init__` method
2. Implementing the forward pass in the `forward` method

```python
class Net(nn.Module):
    def __init__(self):
        super(Net, self).__init__()
        self.conv1 = nn.Conv2d(1, 6, 3)  # Convolutional layer
        self.fc1 = nn.Linear(1350, 10)   # Fully connected layer
        
    def forward(self, x):
        x = self.conv1(x)
        x = F.relu(x)
        x = F.max_pool2d(x, (2, 2))
        x = F.relu(x)
        x = x.view(x.size()[0], -1)      # Flatten
        x = self.fc1(x)
        return x
```

Sources: [chapter2/2.1.3-pytorch-basics-nerual-network.ipynb:66-115]()

### 5.2 Network Parameters

PyTorch automatically tracks the learnable parameters of a network. These can be accessed and manipulated using:

- `net.parameters()`: Returns an iterator over all parameters
- `net.named_parameters()`: Returns an iterator over all parameters with their names

```mermaid
flowchart TB
    subgraph "PyTorch Neural Network Implementation"
        direction TB
        C1["Create Network Class"]
        C2["Define Layers in __init__"]
        C3["Implement forward Method"]
        C4["Instantiate Network"]
        C5["Access Parameters"]
        
        C1 --> C2
        C2 --> C3
        C3 --> C4
        C4 --> C5
        
        subgraph "Parameters"
            P1["Weights"]
            P2["Biases"]
        end
        
        C5 --> P1
        C5 --> P2
    end
```

Sources: [chapter2/2.1.3-pytorch-basics-nerual-network.ipynb:116-219]()

## 6. Training Neural Networks

Training a neural network involves:
1. Forward pass to get predictions
2. Computing the loss (error)
3. Backward pass to compute gradients
4. Updating weights using an optimization algorithm

### 6.1 Loss Functions

Loss functions measure the discrepancy between predictions and actual values. Common loss functions include:

- **Mean Squared Error (MSE)**: For regression problems
- **Cross-Entropy Loss**: For classification problems
- **Binary Cross-Entropy**: For binary classification

In PyTorch, these are implemented in the `nn` module:

```python
criterion = nn.MSELoss()
loss = criterion(output, target)
```

Sources: [chapter1/3_neural_networks_tutorial.ipynb:221-254]()

### 6.2 Optimizers

Optimizers update the network weights based on the computed gradients. PyTorch offers various optimization algorithms in the `torch.optim` module:

- **SGD (Stochastic Gradient Descent)**: Basic gradient descent with mini-batches
- **Adam**: Adaptive learning rate algorithm
- **RMSProp**: Root Mean Square Propagation

Example of using an optimizer:

```python
optimizer = torch.optim.SGD(net.parameters(), lr=0.01)
optimizer.zero_grad()  # Clear existing gradients
loss.backward()        # Compute gradients
optimizer.step()       # Update weights
```

### 6.3 Training Loop

A typical training loop in PyTorch follows this pattern:

```mermaid
flowchart TB
    subgraph "Neural Network Training Loop"
        direction TB
        D["Data Batches"]
        M["Neural Network Model"]
        P["Predictions"]
        L["Loss Calculation"]
        G["Gradient Computation"]
        W["Weight Updates"]
        
        D --> M
        M --> P
        P --> L
        L --> G
        G --> W
        W --> M
    end
```

The typical steps include:
1. Zero the gradients
2. Perform forward pass
3. Compute loss
4. Perform backward pass
5. Update parameters
6. Repeat for multiple epochs

Sources: [chapter1/3_neural_networks_tutorial.ipynb:302-401](), [chapter2/2.1.3-pytorch-basics-nerual-network.ipynb:335-390]()

## 7. Summary

Neural networks are powerful computational models that consist of interconnected layers of artificial neurons. They learn by adjusting weights through forward and backward propagation. PyTorch provides a comprehensive framework for building, training, and deploying neural networks with features like automatic differentiation, pre-defined layers, loss functions, and optimization algorithms.

Understanding these basics forms the foundation for working with more advanced neural network architectures and applications in deep learning.

---

# Page: Mathematical Foundations

# Mathematical Foundations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/2.2-deep-learning-basic-mathematics.ipynb](chapter2/2.2-deep-learning-basic-mathematics.ipynb)

</details>



This page provides an overview of the essential mathematical concepts that form the foundation of deep learning and the PyTorch framework. Understanding these mathematical principles is crucial for effectively implementing and optimizing neural networks and other machine learning models.

## Overview of Mathematical Concepts in Deep Learning

Deep learning builds upon several fundamental mathematical concepts, which we'll explore in this document. These include supervised and unsupervised learning, loss functions, optimization algorithms, and regularization techniques.

```mermaid
graph TD
    A["Deep Learning Mathematical Foundations"] --> B["Learning Paradigms"]
    A --> C["Loss Functions"]
    A --> D["Optimization Algorithms"]
    A --> E["Regularization Techniques"]
    A --> F["Bias-Variance Tradeoff"]
    
    B --> B1["Supervised Learning"]
    B --> B2["Unsupervised Learning"]
    B --> B3["Semi-supervised Learning"]
    B --> B4["Reinforcement Learning"]
    
    C --> C1["MSE Loss"]
    C --> C2["Cross Entropy Loss"]
    C --> C3["NLL Loss"]
    C --> C4["BCE Loss"]
    C --> C5["L1 Loss"]
    
    D --> D1["Gradient Descent"]
    D --> D2["SGD"]
    D --> D3["Mini-batch SGD"]
    D --> D4["RMSprop"]
    D --> D5["Adam"]
    
    E --> E1["L1 Regularization"]
    E --> E2["L2 Regularization"]
    E --> E3["Dropout"]
    
    F --> F1["Underfitting (High Bias)"]
    F --> F2["Overfitting (High Variance)"]
```

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:24-32](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:387-456](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:462-567](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:618-648](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:573-613]()

## Learning Paradigms

### Supervised Learning

Supervised learning is a type of machine learning where the algorithm learns from labeled training data. The algorithm makes predictions based on input data and receives feedback from the "correct answers," adjusting its model to improve future predictions.

In PyTorch, supervised learning typically involves:
1. Defining a model
2. Specifying a loss function
3. Optimizing model parameters to minimize the loss

### Unsupervised Learning

Unsupervised learning algorithms work with unlabeled data, trying to find patterns or structure within the data without external guidance. Common applications include clustering and dimensionality reduction.

### Semi-supervised Learning

Semi-supervised learning combines labeled and unlabeled data during training, often when labeled data is limited but unlabeled data is abundant.

### Reinforcement Learning

In reinforcement learning, an agent learns to make decisions by taking actions in an environment to maximize some notion of cumulative reward.

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:24-32]()

## Linear Regression: A Fundamental Example

Linear regression serves as an excellent starting point for understanding the core mathematical concepts in machine learning. The linear function is expressed as:

```
y = w * x + b
```

Where:
- `w` is the weight (or slope)
- `b` is the bias (or intercept)
- `x` is the input
- `y` is the output

The goal is to find the values of `w` and `b` that best fit the data by minimizing a loss function.

### PyTorch Implementation of Linear Regression

```mermaid
graph LR
    A["Input Data"] --> B["Linear Model"]
    B --> C["Predictions"]
    C --> D["Loss Function"]
    E["Ground Truth"] --> D
    D --> F["Gradient Calculation"]
    F --> G["Parameter Update"]
    G --> B
```

In PyTorch, a simple linear regression implementation involves:

1. Creating a linear model (`nn.Linear`)
2. Defining a loss function (`nn.MSELoss`)
3. Choosing an optimizer (`torch.optim.SGD`)
4. Implementing the training loop

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:39-48](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:51-118](), [chapter2/2.2-deep-learning-basic-mathematics.ipynb:167-350]()

## Loss Functions

Loss functions measure the disparity between the model's predictions and the actual values. PyTorch provides several built-in loss functions to accommodate different types of learning problems.

### Common Loss Functions in PyTorch

#### nn.L1Loss

The L1 loss (Mean Absolute Error) calculates the average absolute difference between predicted and actual values:

$$ \text{loss}(x, y) = \frac{1}{n} \sum |x_i - y_i| $$

#### nn.MSELoss

The Mean Squared Error loss calculates the average squared difference between predicted and actual values:

$$ \text{loss}(x, y) = \frac{1}{n} \sum (x_i - y_i)^2 $$

This loss function was used in our linear regression example.

#### nn.CrossEntropyLoss

Cross-entropy loss combines LogSoftMax and NLLLoss into one class and is commonly used for multi-class classification:

$$ \text{loss}(x, \text{class}) = -x[\text{class}] + \log(\sum_j \exp(x[j])) $$

#### nn.NLLLoss

Negative Log Likelihood Loss is used for multi-class classification:

$$ \text{loss}(x, \text{class}) = -x[\text{class}] $$

#### nn.BCELoss

Binary Cross-Entropy Loss is used for binary classification:

$$ \text{loss}(o, t) = -\frac{1}{n}\sum_i (t[i] \cdot \log(o[i]) + (1-t[i]) \cdot \log(1-o[i])) $$

This function requires a Sigmoid layer before it to ensure the output is between 0 and 1.

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:387-456]()

## Gradient Descent and Optimization

### Understanding Gradients

In multivariable calculus, the gradient is a vector of partial derivatives that indicates the direction of the steepest increase of a function. In machine learning, we typically move in the opposite direction of the gradient to minimize the loss function.

```mermaid
graph TD
    A["Gradient Descent Process"] --> B["Initialize Parameters"]
    B --> C["Forward Pass: Calculate Predictions"]
    C --> D["Calculate Loss"]
    D --> E["Backward Pass: Calculate Gradients"]
    E --> F["Update Parameters"]
    F --> G["Convergence Check"]
    G -- "Not Converged" --> C
    G -- "Converged" --> H["Final Model"]
```

### Gradient Descent Variants

#### Standard Gradient Descent

Updates parameters after computing the gradient for the entire dataset.

#### Stochastic Gradient Descent (SGD)

Updates parameters after computing the gradient for each training example.

#### Mini-batch Gradient Descent

Updates parameters after computing the gradient for a small batch of training examples. This is the most commonly used approach and is implemented in PyTorch's DataLoader.

### Optimization Algorithms in PyTorch

PyTorch provides various optimization algorithms through the `torch.optim` module:

#### torch.optim.SGD

```python
optimizer = torch.optim.SGD(model.parameters(), lr=0.01, momentum=0.9)
```

The `momentum` parameter helps accelerate gradients in the right direction and dampens oscillations.

#### torch.optim.RMSprop

```python
optimizer = torch.optim.RMSprop(model.parameters(), lr=0.01, alpha=0.99)
```

RMSprop adapts the learning rate for each parameter, which can help with training stability.

#### torch.optim.Adam

```python
optimizer = torch.optim.Adam(model.parameters(), lr=0.001, betas=(0.9, 0.999))
```

Adam combines the advantages of both AdaGrad and RMSprop, adapting learning rates while including momentum.

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:462-567]()

## Bias-Variance Tradeoff

The bias-variance tradeoff is a fundamental concept in machine learning that helps in understanding model performance.

```mermaid
graph LR
    A["Model Complexity"] --> B["Bias"]
    A --> C["Variance"]
    B --> D["Underfitting"]
    C --> E["Overfitting"]
    F["Training Error"] --> D
    F --> E
    G["Validation Error"] --> D
    G --> E
```

### Bias (Underfitting)

High bias indicates that a model is not complex enough to capture the underlying patterns in the data, leading to underfitting. Signs of underfitting include:
- High error on both training and testing datasets
- Poor performance on all metrics

Solutions for underfitting:
- Increase model complexity (add more layers/neurons)
- Train for more epochs
- Use a more appropriate model architecture

### Variance (Overfitting)

High variance indicates that a model is too complex and captures noise in the training data, leading to poor generalization. Signs of overfitting include:
- Low error on training data but high error on testing data
- Large gap between training and validation performance

Solutions for overfitting:
- Gather more training data
- Apply regularization techniques
- Simplify the model architecture
- Early stopping

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:573-613]()

## Regularization Techniques

Regularization methods help prevent overfitting by adding constraints to the learning process.

### L1 Regularization (Lasso)

L1 regularization adds the sum of absolute values of weights to the loss function:

$$ L = E_{in} + \lambda \sum_j |w_j| $$

This tends to produce sparse solutions by driving some weights to exactly zero.

### L2 Regularization (Ridge)

L2 regularization adds the sum of squared weights to the loss function:

$$ L = E_{in} + \lambda \sum_j w_j^2 $$

This penalizes large weights but rarely sets weights to exactly zero.

### Comparison between L1 and L2

L1 regularization is more useful when feature selection is important, as it can eliminate irrelevant features by setting their weights to zero. L2 regularization is generally preferred when all features might be relevant but need to be constrained.

### Other Regularization Techniques

- Dropout: Randomly "drops out" units during training to prevent co-adaptation
- Batch Normalization: Normalizes layer inputs, which can have a regularizing effect
- Data Augmentation: Artificially increases the training set size by creating modified versions of existing data

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:618-648]()

## Practical Implementation in PyTorch

The mathematical concepts described above are implemented in PyTorch through various modules and functions. Here's how the key components connect to PyTorch code:

```mermaid
graph TD
    A["PyTorch Mathematical Implementation"] --> B["Models"]
    A --> C["Loss Functions"]
    A --> D["Optimizers"]
    A --> E["Regularization"]
    
    B --> B1["nn.Linear"]
    B --> B2["nn.Conv2d"]
    B --> B3["nn.LSTM"]
    
    C --> C1["nn.MSELoss"]
    C --> C2["nn.CrossEntropyLoss"]
    C --> C3["nn.NLLLoss"]
    C --> C4["nn.BCELoss"]
    
    D --> D1["optim.SGD"]
    D --> D2["optim.Adam"]
    D --> D3["optim.RMSprop"]
    
    E --> E1["weight_decay parameter"]
    E --> E2["nn.Dropout"]
    E --> E3["nn.BatchNorm2d"]
```

### Training Loop Structure

A typical PyTorch training loop integrates all these mathematical concepts:

1. **Forward Pass**: Pass inputs through the model to get predictions
2. **Loss Calculation**: Compute the loss between predictions and ground truth
3. **Gradient Calculation**: Compute gradients with `loss.backward()`
4. **Parameter Update**: Update model parameters using an optimizer
5. **Reset Gradients**: Zero gradients with `optimizer.zero_grad()`

This cycle repeats for a specified number of epochs or until convergence.

Sources: [chapter2/2.2-deep-learning-basic-mathematics.ipynb:307-324]()

## Conclusion

Understanding the mathematical foundations of deep learning is essential for effectively implementing and optimizing neural networks. PyTorch provides intuitive interfaces to these mathematical concepts, allowing practitioners to focus on model design while leveraging powerful automatic differentiation and optimization capabilities.

The concepts covered in this document form the basis for more advanced topics in deep learning, such as convolutional neural networks, recurrent neural networks, and attention mechanisms.

---

# Page: Data Loading and Preprocessing

# Data Loading and Preprocessing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/2.1.3-pytorch-basics-nerual-network.ipynb](chapter2/2.1.3-pytorch-basics-nerual-network.ipynb)
- [chapter2/median_benchmark.csv](chapter2/median_benchmark.csv)

</details>



## Purpose and Scope

This document covers PyTorch's data loading architecture and preprocessing techniques used for preparing data for model training. Efficient data loading is crucial for model training performance, as it directly impacts training speed and memory usage. We'll explore the components of PyTorch's data loading ecosystem and how to effectively preprocess various types of data.

For information about the neural network module (nn) and optimizers, see [Neural Network Basics](#2.3). For mathematical foundations underlying these concepts, see [Mathematical Foundations](#2.4).

## PyTorch's Data Loading Architecture

PyTorch's data loading mechanism revolves around three primary components that work together to efficiently load and process data:

```mermaid
flowchart TD
    A["Raw Data Sources"] --> B["torch.utils.data.Dataset"]
    B --> C["torch.utils.data.DataLoader"]
    D["torch.utils.data.Sampler"] --> C
    E["Transforms"] --> B
    C --> F["Neural Network Model"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
```

### Dataset Class

The `Dataset` class is an abstract class that represents a dataset and provides access to its samples. PyTorch supports two types of datasets:

1. **Map-style datasets**: Implement `__getitem__()` and `__len__()` methods, representing a mapping from indices to data samples
2. **Iterable-style datasets**: Implement `__iter__()` method, representing an iterable over data samples

```mermaid
classDiagram
    class Dataset {
        <<Abstract>>
        +__getitem__(index) 
        +__len__()
    }
    
    class MapStyleDataset {
        -data
        -transform
        +__init__(data, transform)
        +__getitem__(index)
        +__len__()
    }
    
    class IterableDataset {
        <<Abstract>>
        +__iter__()
    }
    
    Dataset <|-- MapStyleDataset
    Dataset <|-- IterableDataset
```

### DataLoader Class

The `DataLoader` class wraps a dataset and provides features like:

- Batching samples
- Shuffling data
- Parallel data loading with multiprocessing
- Custom sampling strategies

Key parameters include:

| Parameter | Description |
|-----------|-------------|
| `batch_size` | Number of samples in each batch |
| `shuffle` | Whether to shuffle data at every epoch |
| `num_workers` | Number of subprocesses for data loading |
| `collate_fn` | Function to merge samples into a mini-batch |
| `drop_last` | Whether to drop the last incomplete batch |
| `pin_memory` | Whether to copy tensors into CUDA pinned memory |

Sources: While no specific file details data loading in the repository, this information is based on standard PyTorch documentation and practices.

## Built-in Datasets

PyTorch provides numerous pre-built datasets through packages like `torchvision`, `torchtext`, and `torchaudio`.

### Vision Datasets

Common vision datasets available through `torchvision.datasets`:

| Dataset | Description | Classes | Size |
|---------|-------------|---------|------|
| MNIST | Handwritten digits | 10 | 60,000 training, 10,000 test |
| CIFAR-10 | Small color images | 10 | 50,000 training, 10,000 test |
| CIFAR-100 | Small color images | 100 | 50,000 training, 10,000 test |
| ImageNet | Large-scale images | 1,000 | ~1.3 million training |

### Using Built-in Datasets

```mermaid
flowchart LR
    A["torchvision.datasets.MNIST"] --> B["transform=transforms.Compose"]
    B --> C["transforms.ToTensor()"]
    C --> D["transforms.Normalize()"]
    A --> E["root='./data'"]
    A --> F["download=True"]
    A --> G["train=True/False"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

Sources: While the repository doesn't contain specific examples, this represents standard usage patterns for PyTorch datasets.

## Creating Custom Datasets

For custom data, you need to create a class that inherits from `torch.utils.data.Dataset` and implements:

1. `__len__()`: Returns the size of the dataset
2. `__getitem__(index)`: Returns the sample and label at the given index

### Custom Dataset Implementation

```mermaid
flowchart TD
    A["Create Custom Dataset Class"] --> B["Inherit from torch.utils.data.Dataset"]
    B --> C["Implement __init__(self, ...)"]
    C --> D["Store dataset info and transforms"]
    B --> E["Implement __len__(self)"]
    E --> F["Return number of samples"]
    B --> G["Implement __getitem__(self, idx)"]
    G --> H["Load data at index idx"]
    H --> I["Apply transforms if any"]
    I --> J["Return sample, label"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
    style I fill:white
    style J fill:white
```

Example structure for a custom image dataset:

```python
class CustomImageDataset(Dataset):
    def __init__(self, img_dir, transform=None):
        self.img_dir = img_dir
        self.transform = transform
        self.img_files = os.listdir(img_dir)
        
    def __len__(self):
        return len(self.img_files)
    
    def __getitem__(self, idx):
        img_path = os.path.join(self.img_dir, self.img_files[idx])
        image = Image.open(img_path).convert('RGB')
        label = get_label(self.img_files[idx])
        
        if self.transform:
            image = self.transform(image)
            
        return image, label
```

Sources: This depicts standard implementation patterns for PyTorch custom datasets.

## Data Transforms

Transforms are functions that modify data samples. They're commonly used for:

1. Converting data to tensors
2. Normalization
3. Data augmentation
4. Resizing and cropping

### Transforms for Image Data

```mermaid
flowchart LR
    A["Raw Image"] --> B["transforms.Resize()"]
    B --> C["transforms.RandomCrop()"]
    C --> D["transforms.RandomHorizontalFlip()"]
    D --> E["transforms.ToTensor()"]
    E --> F["transforms.Normalize()"]
    F --> G["Transformed Tensor"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
```

### Common Transforms

| Transform | Purpose |
|-----------|---------|
| `ToTensor()` | Converts PIL Image or numpy array to tensor |
| `Normalize(mean, std)` | Normalizes tensor with mean and std |
| `Resize(size)` | Resizes image to given size |
| `RandomCrop(size)` | Crops image at random location |
| `RandomHorizontalFlip(p)` | Flips image horizontally with probability p |
| `Compose([transforms])` | Composes multiple transforms together |

Sources: Standard transforms in PyTorch's torchvision package.

## Efficient Data Loading

### Batching and Parallel Loading

```mermaid
flowchart TD
    subgraph "DataLoader"
        A["Dataset"] --> B["Sampler"]
        B --> C["Sample Indices"]
        C --> D1["Worker 1"]
        C --> D2["Worker 2"]
        C --> D3["..."]
        C --> D4["Worker n"]
        D1 --> E["Data Queue"]
        D2 --> E
        D3 --> E
        D4 --> E
        E --> F["collate_fn"]
        F --> G["Mini-batch"]
    end
    G --> H["Neural Network"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D1 fill:white
    style D2 fill:white
    style D3 fill:white
    style D4 fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

### Performance Optimization Tips

1. **Increase `num_workers`**: Use multiple CPU cores for data loading
2. **Enable `pin_memory`**: Speeds up transfers to CUDA devices
3. **Prefetch data**: Load next batch while processing current one
4. **Appropriate batch size**: Balance between memory usage and parallelism
5. **Use efficient data formats**: HDF5, LMDB, or binary formats for large datasets

Example configuration:

```python
dataloader = DataLoader(
    dataset,
    batch_size=32,
    shuffle=True,
    num_workers=4,
    pin_memory=True,
    drop_last=True
)
```

Sources: Common optimization patterns for PyTorch data loading.

## Data Preprocessing Techniques

### Normalization

Normalization standardizes input features to improve convergence:

```python
transforms.Normalize(
    mean=[0.485, 0.456, 0.406],  # ImageNet means
    std=[0.229, 0.224, 0.225]    # ImageNet stds
)
```

### Data Augmentation

Data augmentation artificially expands the training set by creating variations:

```mermaid
flowchart TD
    A["Original Image"] --> B["Random Crop"]
    A --> C["Horizontal Flip"]
    A --> D["Color Jitter"]
    A --> E["Rotation"]
    A --> F["...Other Augmentations"]
    B --> G["Augmented Dataset"]
    C --> G
    D --> G
    E --> G
    F --> G
    G --> H["Model Training"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
    style F fill:white
    style G fill:white
    style H fill:white
```

Common augmentation transforms:

| Transform | Effect |
|-----------|--------|
| `RandomResizedCrop` | Crops to random size and aspect ratio, then resizes |
| `RandomHorizontalFlip` | Flips image horizontally with 50% probability |
| `ColorJitter` | Randomly changes brightness, contrast, saturation |
| `RandomRotation` | Rotates image by random angle |
| `RandomAffine` | Applies random affine transformation |

Sources: Standard data augmentation techniques in computer vision with PyTorch.

## Complete Data Pipeline Example

### Image Classification Pipeline

```mermaid
flowchart LR
    A["Custom/Built-in Dataset"] --> B["Preprocessing & Augmentation"]
    B --> C["DataLoader"]
    C --> D["Training Loop"]
    D --> E["Validation"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
```

Example code structure:

```python
# Define transforms
train_transform = transforms.Compose([
    transforms.RandomResizedCrop(224),
    transforms.RandomHorizontalFlip(),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

val_transform = transforms.Compose([
    transforms.Resize(256),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])

# Create datasets
train_dataset = datasets.ImageFolder('data/train', transform=train_transform)
val_dataset = datasets.ImageFolder('data/val', transform=val_transform)

# Create dataloaders
train_loader = DataLoader(
    train_dataset, 
    batch_size=32, 
    shuffle=True,
    num_workers=4, 
    pin_memory=True
)

val_loader = DataLoader(
    val_dataset, 
    batch_size=32,
    num_workers=4, 
    pin_memory=True
)

# Training loop
for epoch in range(num_epochs):
    for inputs, labels in train_loader:
        inputs, labels = inputs.to(device), labels.to(device)
        # Forward pass, loss calculation, backward pass, etc.
```

Sources: This represents a standard data loading pipeline pattern in PyTorch.

## Advanced Topics

### Custom Sampling Strategies

PyTorch offers several samplers for different needs:

| Sampler | Purpose |
|---------|---------|
| `RandomSampler` | Samples elements randomly |
| `SequentialSampler` | Samples elements sequentially |
| `WeightedRandomSampler` | Samples with weights for handling imbalanced datasets |
| `BatchSampler` | Wraps another sampler to yield batches |
| `DistributedSampler` | For distributed training across multiple processes |

### Handling Imbalanced Datasets

```mermaid
flowchart TD
    A["Imbalanced Dataset"] --> B["Calculate Class Weights"]
    B --> C["Create WeightedRandomSampler"]
    C --> D["DataLoader with Custom Sampler"]
    D --> E["Training with Balanced Batches"]
    
    style A fill:white
    style B fill:white
    style C fill:white
    style D fill:white
    style E fill:white
```

Example:

```python
# Calculate weights for each sample based on class frequencies
class_counts = [100, 20, 10, 5]  # Example: number of samples per class
weights = 1.0 / torch.tensor(class_counts, dtype=torch.float)
sample_weights = weights[target_list]

# Create sampler and dataloader
sampler = WeightedRandomSampler(
    weights=sample_weights,
    num_samples=len(sample_weights),
    replacement=True
)

dataloader = DataLoader(
    dataset,
    batch_size=32,
    sampler=sampler,
    num_workers=4
)
```

Sources: Common techniques for handling class imbalance in machine learning with PyTorch.

## Conclusion

Effective data loading and preprocessing are crucial for successful deep learning model training. PyTorch's flexible and efficient data loading architecture allows for:

1. Custom dataset creation for any data type
2. Parallel and efficient data loading
3. Powerful preprocessing and data augmentation
4. Custom sampling strategies for specialized needs

These tools enable researchers and practitioners to focus on model architecture and training while ensuring data is efficiently processed and prepared.

Sources: This summary represents standard best practices for PyTorch data loading and preprocessing.

---

# Page: Neural Network Architectures

# Neural Network Architectures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/13.png](chapter2/13.png)
- [chapter2/2.3-deep-learning-neural-network-introduction.ipynb](chapter2/2.3-deep-learning-neural-network-introduction.ipynb)
- [chapter2/2.4-cnn.ipynb](chapter2/2.4-cnn.ipynb)
- [chapter2/2.5-rnn.ipynb](chapter2/2.5-rnn.ipynb)

</details>



This document provides a comprehensive overview of the fundamental neural network architectures used in deep learning with PyTorch. It explores the structure, components, and applications of different neural network types, bridging the basic concepts covered in [PyTorch Fundamentals](#2) with practical implementations shown in [Practical Examples](#4). This page serves as a central reference for understanding different network architectures before diving into the specific details of [Convolutional Neural Networks (CNNs)](#3.1) and [Recurrent Neural Networks (RNNs)](#3.2).

## Neural Network Architecture Overview

Neural networks come in various architectures, each designed for specific types of problems and data structures. Understanding these architectures is essential for choosing the right approach for a given task.

### Neural Network Architecture Classification

```mermaid
graph TD
    NNA["Neural Network Architectures"] --> FNN["Feedforward Neural Networks"]
    NNA --> CNN["Convolutional Neural Networks\n(Spatial data: images)"]
    NNA --> RNN["Recurrent Neural Networks\n(Sequential data: text, time series)"]
    
    FNN --> MLP["Multi-Layer Perceptron"]
    
    CNN --> LeNet["LeNet-5 (1998)"]
    CNN --> AlexNet["AlexNet (2012)"]
    CNN --> VGG["VGG (2014)"]
    CNN --> GoogLeNet["GoogLeNet/Inception (2014)"]
    CNN --> ResNet["ResNet (2015)"]
    
    RNN --> SimpleRNN["Simple RNN"]
    RNN --> LSTM["LSTM (Long Short-Term Memory)"]
    RNN --> GRU["GRU (Gated Recurrent Unit)"]
```

Sources: 
- chapter2/2.4-cnn.ipynb
- chapter2/2.5-rnn.ipynb

### Key Components Across Architectures

```mermaid
graph TD
    Input["Input Layer"] --> Hidden["Hidden Layer(s)"]
    Hidden --> Output["Output Layer"]
    
    subgraph "Common Components"
        Layer["Neural Layers\n(Dense, Conv2D, RNN)"]
        Activation["Activation Functions\n(ReLU, Sigmoid, Tanh)"]
        Loss["Loss Functions\n(CrossEntropy, MSE)"]
        Optimizer["Optimizers\n(SGD, Adam)"]
        Regularization["Regularization Techniques\n(Dropout, BatchNorm)"]
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:46-96
- chapter2/2.5-rnn.ipynb:63-83

## Convolutional Neural Networks (CNNs)

Convolutional Neural Networks are specialized for processing data with grid-like topology, particularly images. They use convolutional layers to automatically extract spatial hierarchies of features.

### CNN Structure and Data Flow

```mermaid
graph LR
    Input["Input Image"] --> Conv["Convolutional Layers"]
    Conv --> Act["Activation Functions"]
    Act --> Pool["Pooling Layers"]
    Pool --> FC["Fully Connected Layers"]
    FC --> Output["Output"]
    
    subgraph "Feature Extraction"
        Conv
        Act
        Pool
    end
    
    subgraph "Classification"
        FC
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:46-56

### Key Components of CNNs

#### Convolutional Layer
The convolutional layer applies filters to extract features from the input. Key parameters include:
- Filter/kernel size (f)
- Stride (s): Step size for filter movement
- Padding (p): Adding zeros around input to control output dimensions

The output size is calculated as: $\frac{n-f+2p}{s} + 1$ (rounded down)

#### Pooling Layer
Pooling reduces spatial dimensions while retaining important features:
- Max pooling: Takes maximum value in a region
- Average pooling: Takes average value in a region

The output size formula (with typically p=0): $\frac{n-f}{s} + 1$

#### Activation Function
Introduces non-linearity, typically ReLU in modern CNNs.

#### Dropout Layer
Randomly deactivates neurons during training to prevent overfitting, introduced in 2014 by Hinton.

#### Fully Connected Layer
Connects all neurons between layers, typically used in final layers for classification.

Sources:
- chapter2/2.4-cnn.ipynb:50-96

### Classic CNN Architectures

#### LeNet-5 (1998)
The pioneering CNN architecture by Yann LeCun for digit recognition.

```mermaid
graph LR
    Input["Input (32x32)"] --> Conv1["Conv1: 6 filters (5x5)"]
    Conv1 --> Pool1["Pool1: (2x2)"]
    Pool1 --> Conv2["Conv2: 16 filters (5x5)"]
    Conv2 --> Pool2["Pool2: (2x2)"]
    Pool2 --> Conv3["Conv3: 120 filters (5x5)"]
    Conv3 --> FC1["FC1: 120 neurons"]
    FC1 --> FC2["FC2: 84 neurons"]
    FC2 --> Output["Output: 10 classes"]
```

PyTorch Implementation:

```python
class LeNet5(nn.Module):
    def __init__(self):
        super(LeNet5, self).__init__()
        self.conv1 = nn.Conv2d(1, 6, 5)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), (2, 2))
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        x = x.view(-1, self.num_flat_features(x))
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x
```

Sources:
- chapter2/2.4-cnn.ipynb:110-134
- chapter2/2.4-cnn.ipynb:135-190

#### AlexNet (2012)
Won the ImageNet challenge and revolutionized deep learning with deeper networks.

Key innovations:
- ReLU activation instead of tanh/sigmoid
- Dropout to reduce overfitting
- Overlapping max pooling
- GPU implementation for faster training

```mermaid
graph LR
    Input["Input (227x227)"] --> Conv1["Conv1-ReLU-Pool-LRN"]
    Conv1 --> Conv2["Conv2-ReLU-Pool-LRN"]
    Conv2 --> Conv3["Conv3-ReLU"]
    Conv3 --> Conv4["Conv4-ReLU"]
    Conv4 --> Conv5["Conv5-ReLU-Pool"]
    Conv5 --> FC1["FC1-ReLU-Dropout"]
    FC1 --> FC2["FC2-ReLU-Dropout"]
    FC2 --> FC3["FC3 (1000)"]
```

Sources:
- chapter2/2.4-cnn.ipynb:196-227
- chapter2/2.4-cnn.ipynb:228-270

#### VGG (2014)
Emphasized network depth with simple, uniform architecture using small 3×3 filters.

Key features:
- Small 3×3 convolutional filters throughout
- Doubling channels after each pooling layer
- Regular, systematic increase in depth

```mermaid
graph LR
    Input["Input (224x224)"] --> Conv1["2x Conv3-64-ReLU\nPool"]
    Conv1 --> Conv2["2x Conv3-128-ReLU\nPool"]
    Conv2 --> Conv3["3x Conv3-256-ReLU\nPool"]
    Conv3 --> Conv4["3x Conv3-512-ReLU\nPool"]
    Conv4 --> Conv5["3x Conv3-512-ReLU\nPool"]
    Conv5 --> FC1["FC-4096-ReLU-Dropout"]
    FC1 --> FC2["FC-4096-ReLU-Dropout"]
    FC2 --> FC3["FC-1000"]
```

Sources:
- chapter2/2.4-cnn.ipynb:276-301
- chapter2/2.4-cnn.ipynb:302-359

#### GoogLeNet/Inception (2014)
Introduced the "Inception" module with parallel filter operations.

```mermaid
graph TD
    Input["Input"] --> Inception["Inception Module"]
    Inception --> More["Additional Inception Modules"]
    More --> Output["Output"]
    
    subgraph "Inception Module Structure"
        In["Module Input"] --> Conv1["1x1 Conv"]
        In --> Conv3_Pre["1x1 Conv"] --> Conv3["3x3 Conv"]
        In --> Conv5_Pre["1x1 Conv"] --> Conv5["5x5 Conv"]
        In --> Pool["MaxPool"] --> PoolProj["1x1 Conv"]
        
        Conv1 --> Concat["Filter Concatenation"]
        Conv3 --> Concat
        Conv5 --> Concat
        PoolProj --> Concat
    end
```

Sources:
- chapter2/2.4-cnn.ipynb:364-380
- chapter2/2.4-cnn.ipynb:381-813

#### ResNet (2015)
Addressed the degradation problem in very deep networks with residual connections.

```mermaid
graph LR
    Input["Input"] --> Conv1["Conv Layer"]
    Conv1 --> BN1["BatchNorm"]
    BN1 --> ReLU1["ReLU"]
    ReLU1 --> Conv2["Conv Layer"]
    Conv2 --> BN2["BatchNorm"]
    
    Input -- "Skip Connection" --> Add["Addition"]
    BN2 --> Add
    
    Add --> ReLU2["ReLU"]
    ReLU2 --> Output["Output"]
```

Sources:
- chapter2/2.4-cnn.ipynb:819-838
- chapter2/2.4-cnn.ipynb:839-927

### CNN Architecture Comparison

| Architecture | Year | Depth | Key Innovation | Top-5 Error (ImageNet) |
|--------------|------|-------|---------------|------------------------|
| AlexNet      | 2012 | 8     | ReLU, Dropout | 15.3%                  |
| VGG          | 2014 | 19    | Small filters | 7.3%                   |
| GoogLeNet    | 2014 | 22    | Inception modules | 6.7%               |
| ResNet       | 2015 | 152   | Residual connections | 3.6%            |

Sources:
- chapter2/2.4-cnn.ipynb

## Recurrent Neural Networks (RNNs)

Recurrent Neural Networks are designed for sequential data processing, maintaining a memory of previous inputs through recurrent connections.

### RNN Structure and Information Flow

```mermaid
graph LR
    X["Input x_t"] --> RNN["RNN Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> RNN
    RNN --> Y["Output y_t"]
    RNN --> H["New Hidden State h_t"]
    
    H -- "Feed to next time step" --> H_prev
```

Sources:
- chapter2/2.5-rnn.ipynb:63-83
- chapter2/13.png

### RNN Components and Variants

#### Basic RNN Cell
The fundamental equation of an RNN cell:

$h_t = \tanh(W_{ih} x_t + b_{ih} + W_{hh} h_{(t-1)} + b_{hh})$

Where:
- $h_t$ is the current hidden state
- $x_t$ is the input at time t
- $h_{(t-1)}$ is the previous hidden state
- $W_{ih}$, $W_{hh}$, $b_{ih}$, $b_{hh}$ are learnable parameters

Manual implementation in PyTorch:

```python
class RNN(object):
    def __init__(self, input_size, hidden_size):
        super().__init__()
        self.W_xh = torch.nn.Linear(input_size, hidden_size)
        self.W_hh = torch.nn.Linear(hidden_size, hidden_size)
        
    def step(self, x, hidden):
        h1 = self.W_hh(hidden)
        w1 = self.W_xh(x)
        out = torch.tanh(h1 + w1)
        hidden = self.W_hh.weight
        return out, hidden
```

Sources:
- chapter2/2.5-rnn.ipynb:110-154

#### LSTM (Long Short-Term Memory)
Addresses the vanishing gradient problem with additional gates.

```mermaid
graph LR
    X["Input x_t"] --> LSTM["LSTM Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> LSTM
    C_prev["Previous Cell State c_(t-1)"] --> LSTM
    
    LSTM --> Y["Output y_t"]
    LSTM --> H["New Hidden State h_t"]
    LSTM --> C["New Cell State c_t"]
    
    H -- "To next time step" --> H_prev
    C -- "To next time step" --> C_prev
    
    subgraph "LSTM Internal Structure"
        F["Forget Gate"]
        I["Input Gate"]
        C_tilde["Candidate Cell State"]
        O["Output Gate"]
    end
```

Sources:
- chapter2/2.5-rnn.ipynb:192-206
- chapter2/2.5-rnn.ipynb:207-229

#### GRU (Gated Recurrent Unit)
A simplified version of LSTM with fewer parameters.

```mermaid
graph LR
    X["Input x_t"] --> GRU["GRU Cell"]
    H_prev["Previous Hidden State h_(t-1)"] --> GRU
    
    GRU --> Y["Output y_t"]
    GRU --> H["New Hidden State h_t"]
    
    H -- "To next time step" --> H_prev
    
    subgraph "GRU Internal Structure"
        Z["Update Gate"]
        R["Reset Gate"]
        H_tilde["Candidate Hidden State"]
    end
```

Sources:
- chapter2/2.5-rnn.ipynb:235-241
- chapter2/2.5-rnn.ipynb:242-261

### BPTT (Backpropagation Through Time)
Training RNNs requires unrolling the network through time and applying backpropagation, known as BPTT.

```mermaid
graph LR
    X1["x_1"] --> RNN1["RNN"]
    H0["h_0"] --> RNN1
    RNN1 --> Y1["y_1"]
    RNN1 --> H1["h_1"]
    
    X2["x_2"] --> RNN2["RNN"]
    H1 --> RNN2
    RNN2 --> Y2["y_2"]
    RNN2 --> H2["h_2"]
    
    X3["x_3"] --> RNN3["RNN"]
    H2 --> RNN3
    RNN3 --> Y3["y_3"]
    RNN3 --> H3["h_3"]
    
    Y1 -- "Error" --> L1["Loss_1"]
    Y2 -- "Error" --> L2["Loss_2"]
    Y3 -- "Error" --> L3["Loss_3"]
    
    L1 -- "Backprop" --> RNN1
    L2 -- "Backprop" --> RNN2
    L3 -- "Backprop" --> RNN3
```

Sources:
- chapter2/2.5-rnn.ipynb:267-277

### Word Embeddings in RNNs
For NLP tasks, word embeddings convert discrete words into continuous vector representations.

```mermaid
graph LR
    Words["Word Tokens"] --> Embedding["nn.Embedding Layer"]
    Embedding --> Vectors["Word Vectors"]
    Vectors --> RNN["RNN/LSTM/GRU"]
```

Sources:
- chapter2/2.5-rnn.ipynb:284-297
- chapter2/2.5-rnn.ipynb:298-319

### RNN Applications and Techniques

| RNN Technique | Purpose | Used In |
|---------------|---------|---------|
| Word Embedding | Convert words to vectors | NLP tasks |
| Beam Search | Efficient sequence decoding | Machine translation, text generation |
| Attention Mechanism | Focus on relevant parts of input | Machine translation, image captioning |
| Bidirectional RNNs | Process sequences in both directions | Named entity recognition, POS tagging |

Sources:
- chapter2/2.5-rnn.ipynb:41-56
- chapter2/2.5-rnn.ipynb:327-349

## Implementation in PyTorch

PyTorch provides built-in modules for all major neural network architectures:

### CNN Implementation

```python
# Basic CNN blocks
conv_layer = nn.Conv2d(in_channels, out_channels, kernel_size)
pooling = nn.MaxPool2d(kernel_size, stride)
activation = nn.ReLU()
batch_norm = nn.BatchNorm2d(num_features)
dropout = nn.Dropout(p=0.5)
fully_connected = nn.Linear(in_features, out_features)

# Pre-trained models
alexnet = torchvision.models.alexnet(pretrained=True)
vgg16 = torchvision.models.vgg16(pretrained=True)
inception = torchvision.models.inception_v3(pretrained=True)
resnet = torchvision.models.resnet50(pretrained=True)
```

### RNN Implementation

```python
# Basic RNN modules
rnn = nn.RNN(input_size, hidden_size, num_layers)
lstm = nn.LSTM(input_size, hidden_size, num_layers)
gru = nn.GRU(input_size, hidden_size, num_layers)
embedding = nn.Embedding(num_embeddings, embedding_dim)

# Example usage
output, hidden = rnn(input_sequence, initial_hidden)
output, (hidden, cell) = lstm(input_sequence, (initial_hidden, initial_cell))
output, hidden = gru(input_sequence, initial_hidden)
```

Sources:
- chapter2/2.4-cnn.ipynb:135-190
- chapter2/2.5-rnn.ipynb:84-104
- chapter2/2.5-rnn.ipynb:207-229
- chapter2/2.5-rnn.ipynb:242-261

## Architecture Selection Guide

```mermaid
flowchart TD
    Start["Task Identification"] --> DataType{"What type of data?"}
    
    DataType -- "Images/Spatial Data" --> CNN["Use CNN"]
    DataType -- "Sequential Data" --> RNN["Use RNN/LSTM/GRU"]
    DataType -- "Tabular Data" --> MLP["Use MLP"]
    
    CNN --> CNNChoice{"Requirements?"}
    CNNChoice -- "Simple task\n(digit recognition)" --> LeNet["LeNet or simple CNN"]
    CNNChoice -- "Complex task\n(large-scale classification)" --> Complex["Deeper architectures\n(ResNet, VGG)"]
    CNNChoice -- "Limited compute\nbut high accuracy" --> Efficient["Efficient architectures\n(MobileNet, EfficientNet)"]
    
    RNN --> RNNChoice{"Memory requirements?"}
    RNNChoice -- "Short sequences" --> SimpleRNN["Simple RNN"]
    RNNChoice -- "Long dependencies" --> LSTM_GRU["LSTM or GRU"]
    RNNChoice -- "Bidirectional context" --> BiRNN["Bidirectional RNN/LSTM"]
```

Sources:
- chapter2/2.4-cnn.ipynb
- chapter2/2.5-rnn.ipynb:41-56

## Conclusion

Neural network architectures have evolved dramatically over time, with specialized designs for different types of data and tasks. CNNs excel at spatial data like images, while RNNs handle sequential data effectively. Understanding the strengths and weaknesses of each architecture is crucial for selecting the right approach for a specific problem.

For detailed implementations of specific architectures, refer to the subsequent sections:
- [Convolutional Neural Networks (CNNs)](#3.1) for spatial data processing
- [Recurrent Neural Networks (RNNs)](#3.2) for sequential data processing

PyTorch provides comprehensive support for all these architectures through its neural network modules, making implementation straightforward while allowing flexibility for customization.

---

# Page: Convolutional Neural Networks (CNNs)

# Convolutional Neural Networks (CNNs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/4_cifar10_tutorial.ipynb](chapter1/4_cifar10_tutorial.ipynb)
- [chapter2/2.4-cnn.ipynb](chapter2/2.4-cnn.ipynb)

</details>



This document provides a technical overview of Convolutional Neural Networks (CNNs), their fundamental components, operational principles, and key architectures. It focuses on the concepts and implementation of CNNs in PyTorch, serving as a reference for developers working with image processing and computer vision tasks.

## 1. Introduction to CNNs

Convolutional Neural Networks are specialized deep learning architectures primarily designed for processing grid-like data such as images. CNNs have revolutionized the field of computer vision and have become the standard approach for image classification, object detection, and other vision-related tasks.

CNNs were first introduced by Yann LeCun in 1989, but gained widespread adoption after 2012 when AlexNet achieved breakthrough performance on the ImageNet competition. Since then, numerous CNN architectures have been developed with increasing depth and sophistication.

### 1.1 Why Use CNNs?

Traditional fully connected neural networks face significant limitations when processing image data:

1. **Parameter Explosion**: For a 28×28 single-channel image (like MNIST), a fully connected first layer would require 784 input neurons. With 15 hidden neurons and 10 output classes, this would result in 784×15×10 + 15 + 10 = 117,625 parameters, making the network computationally expensive.

2. **Spatial Information Loss**: Fully connected networks ignore the spatial structure of images, treating each pixel independently.

CNNs address these issues through:

1. **Parameter Sharing**: The same convolutional filters are applied across the entire image, significantly reducing the number of parameters.

2. **Local Connectivity**: Each neuron connects only to a small region of the input, capturing local patterns.

3. **Translation Invariance**: CNNs can recognize patterns regardless of their position in the image.

```mermaid
graph LR
    A["Fully Connected Network"]-->B["117,625 parameters\nfor 28×28 image"]
    C["Convolutional Network"]-->D["Significantly fewer parameters\nwith shared weights"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
```

Sources: [chapter2/2.4-cnn.ipynb:37-40]()

## 2. Core Components of CNNs

### 2.1 Convolutional Layers

Convolutional layers form the foundation of CNNs. They apply a set of learnable filters to the input to extract features. Each filter slides over the input, performing element-wise multiplications and summing the results to produce feature maps.

**Key Parameters in Convolutional Layers:**

1. **Kernel/Filter Size (f)**: Typically 3×3 or 5×5, defines the local region processed at once.
2. **Padding (p)**: Adding zeros around the input to control the output size.
3. **Stride (s)**: The step size for sliding the filter across the input.

The output dimensions after convolution are calculated as:
$\lfloor \frac{n-f+2p}{s} +1 \rfloor$ (where n is the input size)

```mermaid
graph TD
    subgraph "Convolution Operation"
        A["Input Feature Map\n(n×n)"] --> B["Apply Filter (f×f)\nwith stride s\nand padding p"]
        B --> C["Output Feature Map\n(⌊(n-f+2p)/s + 1⌋ × ⌊(n-f+2p)/s + 1⌋)"]
    end
    
    style A fill:none
    style B fill:none
    style C fill:none
```

Sources: [chapter2/2.4-cnn.ipynb:50-73]()

### 2.2 Activation Functions

After convolution, a non-linear activation function is applied to introduce non-linearity into the model. The most commonly used activation function in CNNs is ReLU (Rectified Linear Unit), which replaces all negative values with zero.

Sources: [chapter2/2.4-cnn.ipynb:77-78]()

### 2.3 Pooling Layers

Pooling layers reduce the spatial dimensions of the feature maps, decreasing computational complexity and providing a form of translation invariance. Common pooling operations include:

1. **Max Pooling**: Selects the maximum value from each region.
2. **Average Pooling**: Computes the average value from each region.

The output dimensions after pooling (with padding p=0) are calculated as:
$\lfloor \frac{n-f}{s} +1 \rfloor$

```mermaid
graph TD
    A["Feature Map\n(After Convolution)"] --> B["Max Pooling\n(2×2 with stride 2)"]
    B --> C["Reduced Feature Map\n(Half the dimensions)"]
    
    style A fill:none
    style B fill:none
    style C fill:none
```

Sources: [chapter2/2.4-cnn.ipynb:80-86]()

### 2.4 Dropout Layers

Dropout is a regularization technique introduced by Hinton in 2014. During training, a percentage of neurons are randomly "dropped out" (set to zero) to prevent co-adaptation and reduce overfitting. This effectively trains multiple smaller networks, improving generalization.

Sources: [chapter2/2.4-cnn.ipynb:87-90]()

### 2.5 Fully Connected Layers

Fully connected layers appear at the end of the CNN architecture. They take the flattened feature maps and perform classification or regression. For classification tasks, the final layer uses a softmax activation to output class probabilities.

Sources: [chapter2/2.4-cnn.ipynb:92-95]()

### 2.6 CNN Architecture Pattern

A typical CNN follows this pattern:

```mermaid
graph LR
    A["Input Image"] --> B["CONV Layer"]
    B --> C["Activation\n(ReLU)"]
    C --> D["POOL Layer"]
    D --> E["..."]
    E --> F["CONV Layer"]
    F --> G["Activation\n(ReLU)"]
    G --> H["POOL Layer"]
    H --> I["Flatten"]
    I --> J["Fully Connected"]
    J --> K["Output\n(Softmax for Classification)"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
```

## 3. Classic CNN Architectures

### 3.1 LeNet-5 (1998)

Developed by Yann LeCun, LeNet-5 was one of the earliest CNNs, designed for handwritten digit recognition. Despite its simplicity, it established the basic structure used in modern CNNs.

**Architecture:**
- Input: 32×32 grayscale images
- C1: Convolutional layer with 6 filters of size 5×5
- S2: Pooling layer with 2×2 filters
- C3: Convolutional layer with 16 filters of size 5×5
- S4: Pooling layer with 2×2 filters
- C5: Convolutional layer with 120 filters of size 5×5
- FC6: Fully connected layer with 84 units
- Output: Fully connected layer with 10 units (digit classes)

```mermaid
graph LR
    A["Input\n32×32"] --> B["C1: CONV\n6@5×5"]
    B --> C["S2: POOL\n2×2"]
    C --> D["C3: CONV\n16@5×5"]
    D --> E["S4: POOL\n2×2"]
    E --> F["C5: CONV\n120@5×5"]
    F --> G["FC6\n84 units"]
    G --> H["Output\n10 classes"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
```

PyTorch implementation:

```python
class LeNet5(nn.Module):
    def __init__(self):
        super(LeNet5, self).__init__()
        self.conv1 = nn.Conv2d(1, 6, 5)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

    def forward(self, x):
        x = F.max_pool2d(F.relu(self.conv1(x)), (2, 2))
        x = F.max_pool2d(F.relu(self.conv2(x)), 2)
        x = x.view(-1, self.num_flat_features(x))
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x
```

Sources: [chapter2/2.4-cnn.ipynb:110-132](), [chapter2/2.4-cnn.ipynb:136-190]()

### 3.2 AlexNet (2012)

AlexNet, developed by Alex Krizhevsky, brought CNNs into the spotlight after winning the ImageNet competition in 2012. It was deeper and wider than previous networks.

**Key Innovations:**
- ReLU activations instead of tanh
- Dropout for regularization
- Overlapping max pooling
- Data augmentation
- GPU implementation for faster training

**Architecture:**
- 5 convolutional layers
- 3 fully connected layers
- 60 million parameters

```mermaid
graph LR
    A["Input\n227×227×3"] --> B["CONV1\n96@11×11\nstride 4"]
    B --> C["POOL1\nLRN"]
    C --> D["CONV2\n256@5×5"]
    D --> E["POOL2\nLRN"]
    E --> F["CONV3\n384@3×3"]
    F --> G["CONV4\n384@3×3"]
    G --> H["CONV5\n256@3×3"]
    H --> I["POOL3"]
    I --> J["FC1\n4096"]
    J --> K["FC2\n4096"]
    K --> L["FC3\n1000"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style H fill:none
    style I fill:none
    style J fill:none
    style K fill:none
    style L fill:none
```

The PyTorch implementation is available in `torchvision.models.alexnet()`.

Sources: [chapter2/2.4-cnn.ipynb:196-226](), [chapter2/2.4-cnn.ipynb:229-270]()

### 3.3 VGG (2014)

VGG, developed by the Visual Geometry Group at Oxford, emphasized simplicity and depth. It used consistent 3×3 convolutions throughout the network.

**Key Features:**
- Small 3×3 filters throughout the network
- Simple, regular architecture
- Increased depth (16-19 layers)
- 2×2 max pooling with stride 2

VGG follows a pattern where each convolution block doubles the number of channels while halving the spatial dimensions:
- Resolution: 224→112→56→28→14→7
- Channels: 3→64→128→256→512

The PyTorch implementation is available in `torchvision.models.vgg16()` and other VGG variants.

Sources: [chapter2/2.4-cnn.ipynb:276-296](), [chapter2/2.4-cnn.ipynb:299-359]()

### 3.4 GoogLeNet/Inception (2014)

GoogLeNet, developed by Google's Christian Szegedy, introduced the Inception module, which processes the input with multiple filter sizes in parallel.

**Key Innovations:**
- Inception modules with parallel convolutional paths
- 1×1 convolutions to reduce dimensionality ("bottleneck" layers)
- Auxiliary classifiers during training
- Global average pooling instead of fully connected layers

```mermaid
graph TD
    subgraph "Inception Module"
        Input --> A["1×1 CONV"]
        Input --> B["1×1 CONV"] --> C["3×3 CONV"]
        Input --> D["1×1 CONV"] --> E["5×5 CONV"]
        Input --> F["3×3 POOL"] --> G["1×1 CONV"]
        A & C & E & G --> Concat["Filter Concatenation"]
    end
    
    style Input fill:none
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
    style G fill:none
    style Concat fill:none
```

The PyTorch implementation is available in `torchvision.models.inception_v3()`.

Sources: [chapter2/2.4-cnn.ipynb:364-380](), [chapter2/2.4-cnn.ipynb:383-813]()

### 3.5 ResNet (2015)

ResNet, developed by Kaiming He and colleagues, solved the degradation problem in very deep networks using residual connections (skip connections).

**Key Innovation:** Residual blocks with skip connections that allow gradients to flow through the network more easily, enabling training of very deep networks (up to 152 layers and beyond).

```mermaid
graph LR
    subgraph "Residual Block"
        X --> A["CONV"]
        A --> B["CONV"]
        X --> S["Skip Connection"]
        B & S --> Add((+))
        Add --> ReLU
    end
    
    style X fill:none
    style A fill:none
    style B fill:none
    style S fill:none
    style Add fill:none
    style ReLU fill:none
```

The PyTorch implementation is available in `torchvision.models.resnet18()` and other ResNet variants.

Sources: [chapter2/2.4-cnn.ipynb:819-837](), [chapter2/2.4-cnn.ipynb:840-941]()

### 3.6 Architecture Comparison

When choosing a CNN architecture for your application, consider the trade-off between accuracy and computational efficiency:

| Architecture | Top-1 Accuracy | Parameters | Depth | Computational Cost |
|--------------|---------------|------------|-------|-------------------|
| AlexNet      | 57.1%         | 60M        | 8     | Low               |
| VGG-16       | 71.5%         | 138M       | 16    | High              |
| GoogLeNet    | 69.8%         | 6.8M       | 22    | Medium            |
| ResNet-18    | 69.6%         | 11.7M      | 18    | Medium            |
| ResNet-50    | 76.0%         | 25.6M      | 50    | High              |
| ResNet-152   | 77.8%         | 60.2M      | 152   | Very High         |

For smaller image classification tasks, ResNet-18 is often a good starting point, providing a good balance between accuracy and computational efficiency.

Sources: [chapter2/2.4-cnn.ipynb:947-952]()

## 4. Implementing CNNs in PyTorch

PyTorch provides a streamlined way to implement CNNs using the `nn.Module` class. Below is the general pattern:

```mermaid
graph TD
    A["Define Class\n(inherit from nn.Module)"] --> B["Initialize Layers\n(in __init__)"]
    B --> C["Implement forward()\nMethod"]
    C --> D["Create Instance\nof the Model"]
    D --> E["Define Loss\nand Optimizer"]
    E --> F["Training Loop"]
    
    style A fill:none
    style B fill:none
    style C fill:none
    style D fill:none
    style E fill:none
    style F fill:none
```

### 4.1 Example CNN for CIFAR-10

Here's a simple CNN implementation for the CIFAR-10 dataset:

```python
class Net(nn.Module):
    def __init__(self):
        super(Net, self).__init__()
        self.conv1 = nn.Conv2d(3, 6, 5)
        self.pool = nn.MaxPool2d(2, 2)
        self.conv2 = nn.Conv2d(6, 16, 5)
        self.fc1 = nn.Linear(16 * 5 * 5, 120)
        self.fc2 = nn.Linear(120, 84)
        self.fc3 = nn.Linear(84, 10)

    def forward(self, x):
        x = self.pool(F.relu(self.conv1(x)))
        x = self.pool(F.relu(self.conv2(x)))
        x = x.view(-1, 16 * 5 * 5)
        x = F.relu(self.fc1(x))
        x = F.relu(self.fc2(x))
        x = self.fc3(x)
        return x
```

This network consists of:
1. Two convolutional layers with max pooling
2. Three fully connected layers
3. ReLU activations throughout

To train this network, you would need:
1. A loss function (typically `nn.CrossEntropyLoss()` for classification)
2. An optimizer (such as `optim.SGD()`)
3. A training loop to iterate through the data

Sources: [chapter1/4_cifar10_tutorial.ipynb:200-224](), [chapter1/4_cifar10_tutorial.ipynb:247-249]()

### 4.2 Data Loading and Preprocessing

PyTorch's `torchvision` package provides utilities for loading and preprocessing image data:

```python
transform = transforms.Compose(
    [transforms.ToTensor(),
     transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))])

trainset = torchvision.datasets.CIFAR10(root='./data', train=True,
                                      download=True, transform=transform)
trainloader = torch.utils.data.DataLoader(trainset, batch_size=4,
                                        shuffle=True, num_workers=2)

testset = torchvision.datasets.CIFAR10(root='./data', train=False,
                                     download=True, transform=transform)
testloader = torch.utils.data.DataLoader(testset, batch_size=4,
                                       shuffle=False, num_workers=2)
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:114-130]()

### 4.3 Training Process

The training process involves:

1. Iterating through batches of data
2. Passing data through the model
3. Computing the loss
4. Performing backpropagation
5. Updating weights

```python
# Training loop
for epoch in range(num_epochs):
    running_loss = 0.0
    for i, data in enumerate(trainloader, 0):
        inputs, labels = data
        
        # Zero the parameter gradients
        optimizer.zero_grad()
        
        # Forward + backward + optimize
        outputs = net(inputs)
        loss = criterion(outputs, labels)
        loss.backward()
        optimizer.step()
        
        # Print statistics
        running_loss += loss.item()
        if i % 2000 == 1999:
            print(f'[{epoch + 1}, {i + 1}] loss: {running_loss / 2000:.3f}')
            running_loss = 0.0
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:269-292]()

### 4.4 Evaluation

After training, you can evaluate the model's performance on the test set:

```python
correct = 0
total = 0
with torch.no_grad():  # Disable gradient computation
    for data in testloader:
        images, labels = data
        outputs = net(images)
        _, predicted = torch.max(outputs.data, 1)
        total += labels.size(0)
        correct += (predicted == labels).sum().item()

print(f'Accuracy: {100 * correct / total}%')
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:412-425]()

### 4.5 GPU Acceleration

PyTorch makes it easy to run your models on a GPU:

```python
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
net.to(device)

# Remember to move inputs and targets to the device as well
inputs, labels = inputs.to(device), labels.to(device)
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:501-502](), [chapter1/4_cifar10_tutorial.ipynb:527-528]()

## 5. Conclusion

Convolutional Neural Networks have revolutionized computer vision, offering superior performance for image-related tasks. The fundamental concepts of local connectivity, parameter sharing, and hierarchical feature extraction make CNNs particularly well-suited for processing grid-like data.

The evolution of CNN architectures has led to increasingly sophisticated designs that have pushed the boundaries of what's possible in computer vision. From the pioneering LeNet-5 to the deep residual networks like ResNet, each innovation has contributed to the remarkable success of CNNs.

PyTorch provides a flexible and intuitive framework for implementing CNNs, making it accessible to researchers and practitioners alike. The ability to easily define, train, and deploy CNN models has accelerated progress in the field and enabled applications across numerous domains.

---

# Page: Recurrent Neural Networks (RNNs)

# Recurrent Neural Networks (RNNs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/13.png](chapter2/13.png)
- [chapter2/2.5-rnn.ipynb](chapter2/2.5-rnn.ipynb)

</details>



This page documents Recurrent Neural Networks (RNNs) in PyTorch, including their architecture, implementation, variants, and applications. RNNs are neural networks specifically designed for sequential data processing, making them suitable for tasks involving time series, natural language, and other ordered data.

## 1. Introduction to RNNs

### 1.1 Why RNNs?

Traditional neural networks assume inputs and outputs are independent of each other. However, many real-world problems involve sequential data where context matters:

- A word in a sentence depends on preceding words
- Weather patterns follow seasonal trends
- Speech recognition requires understanding sound sequences

RNNs address this limitation by incorporating memory of previous inputs into their processing of current data.

### 1.2 Key Characteristics of RNNs

- **Memory capability**: RNNs maintain internal state (memory) that captures information about previous inputs
- **Parameter sharing**: Same weights applied at each time step, allowing processing of sequences of arbitrary length
- **Sequence-to-sequence mapping**: Can map input sequences to output sequences of different lengths

### 1.3 Applications

| Application | Description | Example Task |
|-------------|-------------|--------------|
| Language Modeling | Predicting next word/character in a sequence | Text generation |
| Machine Translation | Converting text from one language to another | English to Chinese translation |
| Speech Recognition | Converting acoustic signals to text | Voice assistants |
| Image Captioning | Generating descriptions for images | Automatic alt text generation |
| Time Series Prediction | Forecasting future values based on past data | Stock price prediction |

Sources: [chapter2/2.5-rnn.ipynb:39-56]()

## 2. RNN Architecture and Principles

### 2.1 Basic RNN Structure

The fundamental characteristic of RNNs is their cyclic structure, where information can persist by passing from one step of the network to the next.

```mermaid
graph LR
    subgraph "RNN Unit"
        A["Input (x_t)"] --> B["RNN Cell"]
        C["Hidden State (h_t-1)"] --> B
        B --> D["Output (y_t)"]
        B --> E["Hidden State (h_t)"]
        E -. "To next time step" .-> C
    end
```

**Diagram: Basic RNN cell showing information flow**

Sources: [chapter2/2.5-rnn.ipynb:63-70]()

### 2.2 Unfolded Representation

RNNs are often visualized as an unfolded network through time, showing how the same cell processes a sequence step by step.

```mermaid
graph LR
    X0["x_0"] --> A0["RNN Cell"]
    H0["h_-1"] --> A0
    A0 --> Y0["y_0"]
    A0 --> H1["h_0"]
    
    H1 --> A1["RNN Cell"]
    X1["x_1"] --> A1
    A1 --> Y1["y_1"]
    A1 --> H2["h_1"]
    
    H2 --> A2["RNN Cell"]
    X2["x_2"] --> A2
    A2 --> Y2["y_2"]
    A2 --> H3["h_2"]
    
    style A0 fill:white,stroke:black
    style A1 fill:white,stroke:black
    style A2 fill:white,stroke:black
```

**Diagram: Unfolded representation of RNN showing processing over time steps**

Sources: [chapter2/2.5-rnn.ipynb:68-72]()

### 2.3 Mathematical Formulation

The core operation of an RNN cell can be expressed with this equation:

h_t = tanh(W_ih * x_t + b_ih + W_hh * h_(t-1) + b_hh)

Where:
- h_t is the hidden state at time t
- x_t is the input at time t
- W_ih is the weight matrix for input-to-hidden connections
- W_hh is the weight matrix for hidden-to-hidden connections
- b_ih and b_hh are bias terms
- tanh is the default activation function

Sources: [chapter2/2.5-rnn.ipynb:115-124]()

## 3. PyTorch Implementation

### 3.1 nn.RNN Module

PyTorch provides the `nn.RNN` class to implement recurrent neural networks. Here's a breakdown of its key parameters:

| Parameter | Description |
|-----------|-------------|
| input_size | Number of features in the input (x) |
| hidden_size | Number of features in the hidden state (h) |
| num_layers | Number of recurrent layers (default: 1) |
| nonlinearity | Activation function ('tanh' or 'relu', default: 'tanh') |
| bias | If False, layers don't use bias weights b_ih and b_hh (default: True) |
| batch_first | If True, batch dimension is first in input and output tensors (default: False) |
| dropout | Dropout probability for connections between RNN layers (default: 0) |

Sources: [chapter2/2.5-rnn.ipynb:73-82]()

### 3.2 Basic Usage Example

```mermaid
graph TD
    subgraph "PyTorch RNN Example"
        A["Define RNN Model<br>rnn = nn.RNN(input_size, hidden_size, num_layers)"] --> B["Prepare Input<br>input = tensor of shape (seq_len, batch, input_size)"]
        B --> C["Initialize Hidden State<br>h0 = tensor of shape (num_layers, batch, hidden_size)"]
        C --> D["Forward Pass<br>output, hn = rnn(input, h0)"]
        D --> E["Process Results<br>output: (seq_len, batch, hidden_size)<br>hn: (num_layers, batch, hidden_size)"]
    end
```

**Diagram: PyTorch RNN usage workflow**

Sources: [chapter2/2.5-rnn.ipynb:98-104]()

### 3.3 Custom RNN Implementation

For a deeper understanding, here's a simplified custom implementation of an RNN cell in PyTorch:

```python
class RNN(object):
    def __init__(self, input_size, hidden_size):
        self.W_xh = torch.nn.Linear(input_size, hidden_size)
        self.W_hh = torch.nn.Linear(hidden_size, hidden_size)
        
    def __call__(self, x, hidden):
        return self.step(x, hidden)
        
    def step(self, x, hidden):
        h1 = self.W_hh(hidden)
        w1 = self.W_xh(x)
        out = torch.tanh(h1 + w1)
        hidden = self.W_hh.weight
        return out, hidden
```

Sources: [chapter2/2.5-rnn.ipynb:138-153]()

## 4. RNN Variants

### 4.1 Long Short-Term Memory (LSTM)

LSTM was developed to address the vanishing gradient problem in standard RNNs. It introduces a more complex memory cell with gates that control information flow.

```mermaid
graph TD
    subgraph "LSTM Cell"
        X["Input x_t"] --> F["Forget Gate"]
        X --> I["Input Gate"]
        X --> O["Output Gate"]
        X --> C["Candidate Memory"]
        
        H["Previous Hidden State h_t-1"] --> F
        H --> I
        H --> O
        H --> C
        
        F --> M["Multiply"]
        M2["Multiply"] --> A["Add"]
        
        C_prev["Previous Cell State c_t-1"] --> M
        M --> A
        
        I --> M2
        C --> M2
        M2 --> A
        
        A --> C_new["New Cell State c_t"]
        C_new --> M3["Multiply"]
        
        O --> M3
        M3 --> H_new["New Hidden State h_t"]
        
        C_new --> OUT1["c_t"]
        H_new --> OUT2["h_t"]
    end
```

**Diagram: LSTM cell architecture showing gates and information flow**

Sources: [chapter2/2.5-rnn.ipynb:191-206]()

#### LSTM in PyTorch

```python
lstm = torch.nn.LSTM(input_size, hidden_size, num_layers)
input = torch.randn(seq_len, batch, input_size)
h0 = torch.randn(num_layers, batch, hidden_size)
c0 = torch.randn(num_layers, batch, hidden_size)
output, (hn, cn) = lstm(input, (h0, c0))
```

Sources: [chapter2/2.5-rnn.ipynb:211-228]()

### 4.2 Gated Recurrent Unit (GRU)

GRU is a simplified version of LSTM that combines the forget and input gates into a single "update gate" and merges the cell state and hidden state.

```mermaid
graph TD
    subgraph "GRU Cell"
        X["Input x_t"] --> Z["Update Gate"]
        X --> R["Reset Gate"]
        X --> H_tilde["Candidate Hidden State"]
        
        H["Previous Hidden State h_t-1"] --> Z
        H --> R
        
        R --> RM["Multiply"]
        H --> RM
        RM --> H_tilde
        
        Z --> ZM["Multiply (1-z)"]
        H --> ZM
        
        Z --> OM["Multiply z"]
        H_tilde --> OM
        
        ZM --> A["Add"]
        OM --> A
        
        A --> H_new["New Hidden State h_t"]
        H_new --> OUT["h_t"]
    end
```

**Diagram: GRU cell architecture showing gates and information flow**

Sources: [chapter2/2.5-rnn.ipynb:235-240]()

#### GRU in PyTorch

```python
gru = torch.nn.GRU(input_size, hidden_size, num_layers)
input = torch.randn(seq_len, batch, input_size)
h0 = torch.randn(num_layers, batch, hidden_size)
output, hn = gru(input, h0)
```

Sources: [chapter2/2.5-rnn.ipynb:244-261]()

### 4.3 Comparison of RNN Variants

| Feature | Standard RNN | LSTM | GRU |
|---------|--------------|------|-----|
| Memory capacity | Limited (vanishing gradient) | Strong long-term dependencies | Good long-term dependencies |
| Computational complexity | Low | High | Medium |
| Parameters | Few | Many | Medium |
| Gates | None | Forget, Input, Output | Update, Reset |
| State representation | Single hidden state | Hidden state + cell state | Single hidden state |
| Performance on long sequences | Poor | Excellent | Very good |
| Training speed | Fast | Slow | Medium |
| Hidden state in PyTorch | `hn` | `(hn, cn)` | `hn` |

Sources: [chapter2/2.5-rnn.ipynb:191-261]()

## 5. Training RNNs

### 5.1 Backpropagation Through Time (BPTT)

BPTT is the algorithm used to train RNNs. It's an extension of the standard backpropagation algorithm that unfolds the network through time:

1. Forward pass through the entire sequence
2. Compute error at the output
3. Backpropagate through the unfolded network
4. Update weights (shared across time steps)

The key distinction from standard backpropagation is that the same weights are used at each time step, so gradients are accumulated across all time steps.

```mermaid
graph LR
    subgraph "Backpropagation Through Time"
        A["Forward Pass<br>through sequence"] --> B["Calculate Loss<br>at each time step"]
        B --> C["Sum Losses<br>across time steps"]
        C --> D["Backpropagate<br>through unfolded network"]
        D --> E["Update shared<br>weights once"]
    end
```

**Diagram: BPTT process flow**

Sources: [chapter2/2.5-rnn.ipynb:267-277]()

### 5.2 Challenges in Training RNNs

RNNs face two main challenges during training:

1. **Vanishing gradients**: For long sequences, gradients can become extremely small, preventing effective learning of long-term dependencies
2. **Exploding gradients**: Gradients can also grow exponentially, causing instability in training

These issues motivated the development of LSTM and GRU, which are specifically designed to mitigate the vanishing gradient problem.

Sources: [chapter2/2.5-rnn.ipynb:191-195]()

## 6. Word Embeddings

### 6.1 Concept and Purpose

Word embeddings are dense vector representations of words that capture semantic relationships. They're essential for processing text with neural networks.

```mermaid
graph LR
    subgraph "Word Embedding Process"
        A["One-hot Encoded Words<br>(sparse, high-dimensional)"] --> B["Embedding Layer<br>nn.Embedding"]
        B --> C["Dense Word Vectors<br>(low-dimensional)"]
        C --> D["Neural Network<br>(RNN/LSTM/GRU)"]
    end
```

**Diagram: Word embedding transformation process**

Benefits over one-hot encoding:
- Lower dimensionality (typically 50-300 dimensions vs. vocabulary size)
- Captures semantic relationships between words
- Similar words have similar vector representations
- Enables meaningful operations on words (e.g., king - man + woman ≈ queen)

Sources: [chapter2/2.5-rnn.ipynb:286-296]()

### 6.2 Implementation with nn.Embedding

PyTorch provides the `nn.Embedding` layer for creating and using word embeddings:

```python
# embedding with vocabulary size of 10 and embedding dimension of 3
embedding = torch.nn.Embedding(10, 3)
# a batch of 2 samples of 4 indices each
input = torch.LongTensor([[1, 2, 4, 5], [4, 3, 2, 9]])
output = embedding(input)  # shape: [2, 4, 3]
```

Sources: [chapter2/2.5-rnn.ipynb:313-319]()

## 7. Advanced Concepts

### 7.1 Beam Search

Beam search is a heuristic search algorithm used in sequence generation (like machine translation or text generation):

1. Maintain a fixed number (beam width) of partial hypotheses at each step
2. Expand each hypothesis with possible next tokens
3. Keep only the beam width most probable expanded hypotheses
4. Continue until end tokens are generated for all hypotheses

This approach balances between greedy search (considering only the most probable next token) and exhaustive search (considering all possible continuations).

Sources: [chapter2/2.5-rnn.ipynb:328-337]()

### 7.2 Attention Mechanisms

Attention mechanisms allow RNNs to focus on different parts of the input sequence when generating each part of the output sequence. They were originally developed to improve machine translation but have become fundamental in many sequence-to-sequence tasks.

```mermaid
graph TD
    subgraph "Attention Mechanism"
        E["Encoder Hidden States<br>h_1, h_2, ..., h_n"] --> S["Score Function"]
        D["Decoder Hidden State<br>s_t"] --> S
        S --> W["Softmax<br>(creates attention weights)"]
        W --> C["Context Vector<br>(weighted sum of encoder states)"]
        C --> O["Output Generation"]
        D --> O
    end
```

**Diagram: Basic attention mechanism in sequence-to-sequence models**

Benefits of attention:
- Mitigates the information bottleneck in encoder-decoder architectures
- Allows modeling of dependencies regardless of distance in sequence
- Provides interpretability by showing which input tokens are important for each output token
- Forms the foundation for transformer models

Sources: [chapter2/2.5-rnn.ipynb:342-348]()

## Summary

Recurrent Neural Networks are powerful models for sequential data, with variants like LSTM and GRU addressing the limitations of standard RNNs. PyTorch provides comprehensive tools for implementing these architectures through modules like `nn.RNN`, `nn.LSTM`, and `nn.GRU`. When working with text data, word embeddings via `nn.Embedding` provide an efficient representation of vocabulary, while advanced techniques like beam search and attention mechanisms enhance sequence generation capabilities.

---

# Page: Practical Examples

# Practical Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter3/3.2-mnist.ipynb](chapter3/3.2-mnist.ipynb)
- [chapter3/3.3-rnn.ipynb](chapter3/3.3-rnn.ipynb)
- [chapter3/readme.md](chapter3/readme.md)
- [chapter5/5.2-Structured-Data.ipynb](chapter5/5.2-Structured-Data.ipynb)
- [chapter5/5.3-Fashion-MNIST.ipynb](chapter5/5.3-Fashion-MNIST.ipynb)
- [chapter5/data/adult.csv](chapter5/data/adult.csv)
- [chapter5/readme.md](chapter5/readme.md)

</details>



This page provides hands-on examples of building and training different types of models with PyTorch. These examples demonstrate how to implement various neural network architectures for different data types and tasks. This section bridges the gap between theoretical understanding and practical implementation, showing how to apply PyTorch concepts to real-world problems.

For more advanced techniques like multi-GPU training and visualization tools, see [Advanced Techniques](#5). For fundamental concepts like tensors and autograd, see [PyTorch Fundamentals](#2).

## Overview of Practical Examples

This section covers a variety of practical examples that demonstrate the versatility of PyTorch for different machine learning tasks:

```mermaid
flowchart TD
    A["Practical Examples"] --> B["Logistic Regression"]
    A --> C["MNIST Digit Recognition"]
    A --> D["RNN: Sin to Cos Prediction"]
    A --> E["Fashion MNIST Classification"]
    A --> F["Structured Data Processing"]
    
    B --> B1["Binary Classification"]
    B --> B2["Simple Neural Network"]
    
    C --> C1["Convolutional Neural Network"]
    C --> C2["Image Classification"]
    
    D --> D1["Recurrent Neural Network"]
    D --> D2["Time Series Prediction"]
    
    E --> E1["Fashion Items Classification"]
    E --> E2["Custom Dataset Creation"]
    
    F --> F1["Tabular Data Processing"]
    F --> F2["Feature Engineering"]
```

Sources: [chapter3/readme.md](), [chapter5/readme.md]()

## Logistic Regression Example

The logistic regression example demonstrates implementing a basic binary classification model in PyTorch. This serves as an introduction to the PyTorch workflow, covering data preparation, model definition, training, and evaluation.

The example includes:
- Creating a simple neural network for binary classification
- Implementing loss functions and optimization
- Training the model and evaluating performance

Sources: [chapter3/readme.md:5-6]()

## MNIST Digit Recognition

This example demonstrates building a Convolutional Neural Network (CNN) for the classic MNIST handwritten digit recognition task. The MNIST dataset contains 60,000 training images and 10,000 test images of handwritten digits (0-9).

### Model Architecture

```mermaid
flowchart LR
    A["Input\n28×28 Image"] --> B["Conv1\n24×24×10"]
    B --> C["ReLU"]
    C --> D["MaxPool\n12×12×10"]
    D --> E["Conv2\n10×10×20"]
    E --> F["ReLU"]
    F --> G["Flatten"]
    G --> H["FC1\n2000→500"]
    H --> I["ReLU"]
    I --> J["FC2\n500→10"]
    J --> K["LogSoftmax"]
    K --> L["Output\n10 Classes"]
```

The model architecture consists of:
1. First convolutional layer with 10 output channels and a 5×5 kernel
2. ReLU activation followed by 2×2 max pooling
3. Second convolutional layer with 20 output channels and a 3×3 kernel
4. ReLU activation
5. Flattening operation
6. First fully connected layer reducing dimensions from 2000 to 500
7. ReLU activation
8. Second fully connected layer producing 10 outputs for classification
9. LogSoftmax activation for obtaining class probabilities

Sources: [chapter3/3.2-mnist.ipynb:133-155]()

### Training Process

The training process involves:

```mermaid
flowchart TD
    A["Data Loading\nMNIST Dataset"] --> B["Preprocessing\nNormalization"]
    B --> C["Model Initialization\nConvNet"]
    C --> D["Training Loop"]
    D --> E["Evaluation"]
    
    D --> F["Batch Processing"]
    F --> G["Forward Pass"]
    G --> H["Loss Calculation\nNLL Loss"]
    H --> I["Backward Pass"]
    I --> J["Optimizer Step"]
    J --> F
    
    E --> K["Model Testing"]
    K --> L["Accuracy Calculation"]
```

Key components:
- DataLoader for batching and shuffling data
- Adam optimizer for parameter updates
- Negative log-likelihood loss for classification
- Separate functions for training and testing

The example achieves approximately 99% accuracy with just a few epochs of training, demonstrating the effectiveness of CNNs for image classification tasks.

Sources: [chapter3/3.2-mnist.ipynb:190-234](), [chapter3/3.2-mnist.ipynb:376-378]()

## RNN Example: Sin to Cos Prediction

This example demonstrates using a Recurrent Neural Network (RNN) to predict cosine values from sine inputs, showcasing the power of RNNs for time series prediction.

### Data Generation and Model Architecture

```mermaid
flowchart TD
    A["Generate Data\nSin and Cos Values"] --> B["Prepare Sequences\nTime Steps"]
    B --> C["RNN Model"]
    
    C --> D["Input Layer\nSize=1"]
    D --> E["RNN Layer\nHidden Size=64"]
    E --> F["Output Layer\nSize=1"]
    
    G["Input Sequence\nSine Values"] --> D
    E --> H["Hidden State"]
    H --> E
    F --> I["Output Sequence\nPredicted Cosine Values"]
```

The implementation includes:
1. Data generation using NumPy to create sine and cosine values
2. A simple RNN model with one hidden layer of 64 units
3. Training the RNN to predict cosine values from sine inputs
4. Visualizing the predictions against actual values

Sources: [chapter3/3.3-rnn.ipynb:123-142](), [chapter3/3.3-rnn.ipynb:47-52]()

### Training and Prediction

The training process uses:
- Mean Squared Error (MSE) loss for regression
- Adam optimizer for parameter updates
- Time-step based prediction where each output depends on the previous hidden state

This example effectively demonstrates how RNNs maintain internal state to make sequential predictions, making them suitable for time series data.

Sources: [chapter3/3.3-rnn.ipynb:158-161]()

## Fashion MNIST Classification

This example demonstrates applying neural networks to the Fashion MNIST dataset, which contains 70,000 grayscale images of 10 different clothing items. It's more challenging than the classic MNIST digits dataset.

### Dataset Overview

The Fashion MNIST dataset includes 10 categories:
- 0: T-shirt/top
- 1: Trouser
- 2: Pullover
- 3: Dress
- 4: Coat
- 5: Sandal
- 6: Shirt
- 7: Sneaker
- 8: Bag
- 9: Ankle boot

### Custom Dataset Implementation

```mermaid
classDiagram
    class Dataset {
        <<interface>>
        __len__()
        __getitem__()
    }
    
    class FashionMNISTDataset {
        X: ndarray
        Y: ndarray
        len: int
        __init__(csv_file)
        __len__()
        __getitem__(idx)
    }
    
    Dataset <|-- FashionMNISTDataset
```

The example implements a custom dataset class that:
1. Loads data from CSV files
2. Reshapes the data into the proper format (28×28 images)
3. Provides methods for accessing individual samples
4. Enables easy integration with PyTorch's DataLoader

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:966-982]()

## Structured Data Processing

This example demonstrates how to process structured (tabular) data with PyTorch, using an adult income prediction dataset as an example.

### Data Preprocessing Pipeline

```mermaid
flowchart TD
    A["Raw Data\nCSV File"] --> B["Data Loading\nPandas DataFrame"]
    B --> C["Feature Identification"]
    C --> D["Categorical Features"]
    C --> E["Numerical Features"]
    D --> F["Label Encoding"]
    E --> G["Normalization"]
    F --> H["Tensor Conversion"]
    G --> H
    H --> I["DataLoader Creation"]
    I --> J["Model Training"]
```

Key preprocessing steps include:
1. Loading data using pandas
2. Identifying categorical and numerical features
3. Handling missing values
4. Encoding categorical variables using LabelEncoder
5. Converting data to PyTorch tensors
6. Creating DataLoader objects for batching

Sources: [chapter5/5.2-Structured-Data.ipynb:426-433](), [chapter5/5.2-Structured-Data.ipynb:499-504]()

### Model Architecture for Tabular Data

The model architecture for structured data typically includes:
- Embedding layers for categorical features
- Concatenation with numerical features
- Multiple fully connected layers
- Output layer appropriate for the task (e.g., binary classification)

This example demonstrates how to translate traditional tabular data processing techniques into the PyTorch workflow, making it applicable to a wide range of real-world datasets beyond images and sequences.

Sources: [chapter5/5.2-Structured-Data.ipynb:683-690]()

## Implementation Workflow

Each practical example follows a common implementation workflow despite addressing different types of problems:

```mermaid
flowchart LR
    A["Data Preparation"] --> B["Model Definition"]
    B --> C["Loss & Optimizer Selection"]
    C --> D["Training Loop"]
    D --> E["Evaluation"]
    
    A --> A1["Load Dataset"]
    A --> A2["Preprocess Data"]
    A --> A3["Create DataLoader"]
    
    B --> B1["Define Architecture"]
    B --> B2["Initialize Weights"]
    
    C --> C1["Choose Loss Function"]
    C --> C2["Configure Optimizer"]
    
    D --> D1["Forward Pass"]
    D --> D2["Calculate Loss"]
    D --> D3["Backward Pass"]
    D --> D4["Update Parameters"]
    
    E --> E1["Measure Accuracy"]
    E --> E2["Visualize Results"]
```

This consistent workflow demonstrates the PyTorch development process that can be applied to various machine learning tasks, from simple classification to complex neural network architectures.

Sources: [chapter3/3.2-mnist.ipynb:190-234](), [chapter5/5.3-Fashion-MNIST.ipynb:966-982]()

## Summary

These practical examples showcase PyTorch's flexibility for various machine learning tasks:

| Example | Task Type | Model Architecture | Dataset |
|---------|-----------|-------------------|---------|
| Logistic Regression | Binary Classification | Simple Neural Network | Custom |
| MNIST Digit Recognition | Image Classification | Convolutional Neural Network | MNIST |
| Sin to Cos Prediction | Time Series | Recurrent Neural Network | Generated |
| Fashion MNIST | Image Classification | Convolutional Neural Network | Fashion MNIST |
| Structured Data | Tabular Data Classification | Multi-layer Perceptron | Adult Income |

By progressing through these examples, you can build a strong foundation in applying PyTorch to different types of problems and data structures, preparing you for more advanced applications covered in later sections.

---

# Page: Logistic Regression

# Logistic Regression

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter2/2.2-deep-learning-basic-mathematics.ipynb](chapter2/2.2-deep-learning-basic-mathematics.ipynb)
- [chapter3/3.1-logistic-regression.ipynb](chapter3/3.1-logistic-regression.ipynb)
- [chapter3/german.data-numeric](chapter3/german.data-numeric)

</details>



Logistic Regression is a fundamental classification algorithm used for predicting binary outcomes. This page explains the concept of logistic regression and demonstrates how to implement it using PyTorch. For more complex classification tasks, see [Neural Network Basics](#2.3).

## Introduction to Logistic Regression

Logistic regression is a type of generalized linear model used primarily for binary classification. While linear regression predicts continuous values, logistic regression predicts the probability of an instance belonging to a particular class.

The key difference between linear and logistic regression is that logistic regression applies a sigmoid function to the linear combination of inputs, constraining the output to a probability between 0 and 1.

```mermaid
graph LR
    A["Input Features"] --> B["Linear Function wx + b"]
    B --> C["Sigmoid Function"]
    C --> D["Probability Output"]
    D --> E["Classification Decision"]
```

Sources: [chapter3/3.1-logistic-regression.ipynb:30-39]

## Mathematical Foundation

Logistic regression builds upon linear regression by adding a sigmoid function to transform the output. This transformation maps any real-valued number into the range [0,1], making it suitable for probability estimation.

```mermaid
graph LR
    subgraph "Linear Regression"
        A["y = wx + b"]
    end
    
    subgraph "Logistic Regression"
        B["p = σ(wx + b)"]
        C["σ(z) = 1/(1+e^-z)"]
    end
    
    A --> B
```

The sigmoid function σ(z) = 1/(1+e^-z) has an S-shaped curve that asymptotically approaches 0 for large negative values and 1 for large positive values.

Sources: [chapter3/3.1-logistic-regression.ipynb:30-39], [chapter2/2.2-deep-learning-basic-mathematics.ipynb:39-49]

## Implementation with PyTorch

### Model Definition

In PyTorch, a logistic regression model can be implemented as a simple neural network with one linear layer followed by a sigmoid activation function:

```mermaid
graph TD
    A["Input (24 features)"] --> B["nn.Linear(24, 2)"]
    B --> C["Sigmoid Activation"]
    C --> D["Output (2 classes)"]
```

The model is defined using PyTorch's `nn.Module` class:

```python
class LR(nn.Module):
    def __init__(self):
        super(LR, self).__init__()
        self.fc = nn.Linear(24, 2)  # 24 input features, 2 output classes
    def forward(self, x):
        out = self.fc(x)
        out = torch.sigmoid(out)
        return out
```

Sources: [chapter3/3.1-logistic-regression.ipynb:146-154]

### Training Process

The training process for logistic regression involves:

1. Forward pass through the model
2. Computing loss using Cross-Entropy Loss
3. Backpropagation to compute gradients
4. Updating model parameters using an optimizer (Adam in this case)

```mermaid
flowchart TD
    A["Prepare Data"] --> B["Forward Pass"]
    B --> C["Compute Loss"]
    C --> D["Backpropagation"]
    D --> E["Update Parameters"]
    E --> F{"Reached\nMax Epochs?"}
    F -- "No" --> B
    F -- "Yes" --> G["Evaluate Model"]
```

Sources: [chapter3/3.1-logistic-regression.ipynb:224-243]

## Practical Example: UCI German Credit Dataset

### Dataset Overview

The UCI German Credit dataset contains information about bank loan applicants and whether they defaulted on their loans. It has 1000 records with 24 features, and the task is to predict whether an applicant will default (binary classification).

Sources: [chapter3/3.1-logistic-regression.ipynb:46-54]

### Data Preprocessing

Before training the model, the data is preprocessed with these steps:

1. Normalization: Features are normalized to have zero mean and unit variance
2. Shuffling: Data is shuffled to prevent order bias
3. Train-Test Split: 900 samples for training, 100 for testing

```mermaid
graph LR
    A["Raw Data"] --> B["Normalize Features"]
    B --> C["Shuffle Data"]
    C --> D["Split Data\n(900 Train, 100 Test)"]
    D --> E["Convert to\nPyTorch Tensors"]
```

Sources: [chapter3/3.1-logistic-regression.ipynb:87-107], [chapter3/3.1-logistic-regression.ipynb:127-130]

### Training Configuration

The model is trained with the following configuration:

| Component | Configuration |
|-----------|---------------|
| Model     | Single linear layer with sigmoid activation |
| Loss Function | Cross-Entropy Loss |
| Optimizer | Adam |
| Epochs    | 1000 |
| Evaluation Frequency | Every 100 epochs |

Sources: [chapter3/3.1-logistic-regression.ipynb:188-191]

### Training Loop and Results

The training loop involves preparing the data, computing the forward pass, calculating loss, and updating model parameters. The model's performance gradually improves over training epochs:

```mermaid
graph LR
    subgraph "Training Loop"
        A["Prepare Batch"] --> B["Forward Pass"]
        B --> C["Compute Loss"]
        C --> D["Backpropagation"]
        D --> E["Update Parameters"]
    end
    
    subgraph "Evaluation"
        F["Prepare Test Data"] --> G["Forward Pass"]
        G --> H["Compute Accuracy"]
        H --> I["Record Performance"]
    end
```

The model achieves approximately 80% accuracy on the test set after 1000 epochs.

Sources: [chapter3/3.1-logistic-regression.ipynb:224-243]

## Advantages and Limitations

### Advantages
- Simple and interpretable model
- Computationally efficient
- Performs well on linearly separable datasets
- Provides probability estimates

### Limitations
- Cannot capture complex relationships in data
- Assumes linear decision boundary
- May underperform on imbalanced datasets
- Limited to binary classification (though can be extended to multi-class)

## When to Use Logistic Regression

Logistic regression is suitable for:
- Binary classification problems
- Understanding feature importance
- When interpretability is important
- As a baseline model before trying more complex approaches
- When computational resources are limited

Sources: [chapter3/3.1-logistic-regression.ipynb:30-39]

## Extending to Multi-class Classification

While the example demonstrates binary classification, logistic regression can be extended to multi-class problems using techniques like One-vs-Rest (OvR) or Multinomial Logistic Regression (also known as Softmax Regression).

In PyTorch, this would involve:
1. Changing the output dimension of the linear layer to match the number of classes
2. Using Softmax instead of Sigmoid activation
3. Still using Cross-Entropy Loss for training

Sources: [chapter3/3.1-logistic-regression.ipynb:146-154]

---

# Page: MNIST Digit Recognition

# MNIST Digit Recognition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter3/3.2-mnist.ipynb](chapter3/3.2-mnist.ipynb)
- [chapter3/3.3-rnn.ipynb](chapter3/3.3-rnn.ipynb)
- [chapter3/readme.md](chapter3/readme.md)

</details>



## Purpose and Scope

This document details the implementation of a Convolutional Neural Network (CNN) for handwritten digit recognition using the MNIST dataset in PyTorch. The purpose is to provide a practical example of building, training, and evaluating a CNN model that achieves high accuracy (99%+) on a standard computer vision task. This serves as a foundational example for understanding the full machine learning workflow in PyTorch, from data loading to model evaluation.

For information about logistic regression implementation, see [Logistic Regression](#4.1).

Sources: [chapter3/readme.md:1-13](), [chapter3/3.2-mnist.ipynb:31-37]()

## MNIST Dataset Overview

The MNIST (Modified National Institute of Standards and Technology) dataset is a standard benchmark in computer vision. It consists of:

- 60,000 training images of handwritten digits
- 10,000 test images
- Each image is 28×28 pixels in grayscale (1 channel)
- 10 classes representing digits 0-9

The dataset has become a standard "Hello World" example for computer vision tasks, making it an ideal starting point for demonstrating neural network capabilities.

Sources: [chapter3/3.2-mnist.ipynb:31-37]()

## System Architecture

### High-Level Workflow

The following diagram illustrates the overall workflow of the MNIST digit recognition system:

```mermaid
flowchart LR
    A["MNIST Dataset"] --> B["Data Preprocessing"]
    B --> |"train_loader"| C["Training Loop"]
    B --> |"test_loader"| D["Evaluation"]
    C --> E["ConvNet Model"]
    E --> C
    C --> |"Every Epoch"| D
    
    subgraph "Data Preprocessing"
        B1["ToTensor"]
        B2["Normalize"]
    end

    subgraph "ConvNet"
        E1["Convolutional Layers"]
        E2["Fully Connected Layers"]
        E3["Activation Functions"]
    end
    
    subgraph "Training Loop"
        C1["Forward Pass"]
        C2["Loss Calculation"]
        C3["Backward Pass"]
        C4["Parameter Update"]
    end
```

Sources: [chapter3/3.2-mnist.ipynb:19-26](), [chapter3/3.2-mnist.ipynb:88-115](), [chapter3/3.2-mnist.ipynb:190-203](), [chapter3/3.2-mnist.ipynb:218-233]()

### Data Loading and Preprocessing

The system uses PyTorch's built-in datasets module to load the MNIST dataset. The data preparation involves:

1. Loading the dataset using `datasets.MNIST`
2. Applying transformations:
   - `transforms.ToTensor()`: Converts PIL images to PyTorch tensors
   - `transforms.Normalize((0.1307,), (0.3081,))`: Normalizes the tensor with mean and standard deviation
3. Creating DataLoader objects for both training and testing sets

```mermaid
flowchart TD
    A["datasets.MNIST"] --> B["Transform Pipeline"]
    B --> C["DataLoader Creation"]
    C --> D1["train_loader"]
    C --> D2["test_loader"]
    
    subgraph "Transform Pipeline"
        B1["transforms.ToTensor()"]
        B2["transforms.Normalize((0.1307,), (0.3081,))"]
        B1 --> B2
    end
```

The DataLoader wraps the dataset and provides batching, shuffling, and parallel data loading capabilities.

Sources: [chapter3/3.2-mnist.ipynb:88-115]()

### Model Architecture

The CNN architecture consists of two convolutional layers followed by two fully connected layers:

```mermaid
flowchart TD
    A["Input (batch×1×28×28)"] --> B["self.conv1 (1→10, kernel=5)"]
    B --> C["F.relu()"]
    C --> D["F.max_pool2d (2×2)"]
    D --> E["self.conv2 (10→20, kernel=3)"]
    E --> F["F.relu()"]
    F --> G["Flatten (view)"]
    G --> H["self.fc1 (2000→500)"]
    H --> I["F.relu()"]
    I --> J["self.fc2 (500→10)"]
    J --> K["F.log_softmax (dim=1)"]
    K --> L["Output (batch×10)"]
```

The architecture transforms the input through these stages:
1. First convolution layer: 28×28 → 24×24 (10 channels)
2. Max pooling: 24×24 → 12×12 (dimensions halved)
3. Second convolution layer: 12×12 → 10×10 (20 channels)
4. Flattening: 20×10×10 = 2000 features
5. First fully connected layer: 2000 → 500 neurons
6. Second fully connected layer: 500 → 10 neurons (one per digit)
7. LogSoftmax for probability output

Sources: [chapter3/3.2-mnist.ipynb:133-155]()

### Training Process

The training process follows a standard supervised learning approach:

```mermaid
flowchart TD
    A["Initialize Model & Optimizer"] --> B["For Each Epoch"]
    B --> C["model.train()"]
    C --> D["For Each Batch"]
    D --> E["Zero Gradients\noptimizer.zero_grad()"]
    E --> F["Forward Pass\noutput = model(data)"]
    F --> G["Loss Calculation\nloss = F.nll_loss(output, target)"]
    G --> H["Backward Pass\nloss.backward()"]
    H --> I["Update Parameters\noptimizer.step()"]
    I --> J{"More Batches?"}
    J -->|"Yes"| D
    J -->|"No"| K["Evaluate Model\ntest(model, device, test_loader)"]
    K --> L{"More Epochs?"}
    L -->|"Yes"| B
    L -->|"No"| M["Final Model"]
```

Key components of the training process:
- Adam optimizer 
- Negative Log Likelihood (NLL) loss function
- Batch size of 512
- 20 epochs of training
- Device agnostic implementation (automatically uses GPU if available)

Sources: [chapter3/3.2-mnist.ipynb:173-174](), [chapter3/3.2-mnist.ipynb:190-203](), [chapter3/3.2-mnist.ipynb:376-378]()

### Evaluation

The evaluation process:
1. Sets the model to evaluation mode with `model.eval()`
2. Disables gradient calculation with `torch.no_grad()`
3. Performs forward pass on test data
4. Calculates loss and accuracy
5. Reports average loss and percentage accuracy

The model achieves 99% accuracy on the test set, which is considered excellent for this dataset.

Sources: [chapter3/3.2-mnist.ipynb:218-233](), [chapter3/3.2-mnist.ipynb:376-378]()

## Implementation Details

### Hyperparameters

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| `BATCH_SIZE`   | 512   | Number of samples per batch |
| `EPOCHS`       | 20    | Number of complete passes through the training dataset |
| `DEVICE`       | cuda/cpu | Computation device (automatically selected) |

The batch size is set to 512, which requires approximately 2GB of GPU memory.

Sources: [chapter3/3.2-mnist.ipynb:54-56]()

### ConvNet Class Structure

The `ConvNet` class inherits from `nn.Module` and implements:

1. Constructor (`__init__`):
   - Defines convolutional and fully connected layers
   - Sets up the network architecture

2. Forward method (`forward`):
   - Implements the forward pass through the network
   - Applies activations and transformations
   - Returns the log-softmax output

Each layer's input and output dimensions are carefully tracked and documented in the code comments.

Sources: [chapter3/3.2-mnist.ipynb:133-155]()

### Training and Testing Functions

Two main functions handle the training and evaluation:

1. `train(model, device, train_loader, optimizer, epoch)`:
   - Sets model to training mode
   - Performs forward and backward passes
   - Updates model parameters
   - Reports progress every 30 batches

2. `test(model, device, test_loader)`:
   - Sets model to evaluation mode
   - Performs forward pass without gradient calculation
   - Calculates and reports average loss and accuracy

Sources: [chapter3/3.2-mnist.ipynb:190-203](), [chapter3/3.2-mnist.ipynb:218-233]()

## Limitations and Considerations

While the implemented model achieves 99% accuracy on MNIST, it's important to understand its limitations:

1. **Dataset Simplicity**: MNIST is a relatively simple dataset compared to real-world image recognition problems.

2. **Practical Value**: As noted in the source code:
   > "If your model can't handle MNIST, it has no value. Even if your model handles MNIST, it might still have no value."

3. **Transfer of Knowledge**: Despite its simplicity, implementing this example provides valuable experience with:
   - Data preprocessing
   - Model definition
   - Hyperparameter tuning
   - Training and evaluation processes

4. **Template Value**: This implementation serves as a template for more complex projects.

Sources: [chapter3/3.2-mnist.ipynb:392-401]()

## Performance Results

The implemented CNN consistently achieves 99% accuracy on the MNIST test set after just a few epochs of training. This performance is comparable to the original LeNet-5 architecture's achievements.

Training progress shows:
- Rapid initial improvement in the first 3 epochs (97% → 99%)
- Gradual refinement in later epochs
- Final test accuracy of approximately 99.1%

Sources: [chapter3/3.2-mnist.ipynb:247-371]()

---

# Page: CIFAR10 Image Classification

# CIFAR10 Image Classification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/4_cifar10_tutorial.ipynb](chapter1/4_cifar10_tutorial.ipynb)

</details>



## Purpose and Scope

This document explains how to develop an image classifier for the CIFAR10 dataset using convolutional neural networks (CNNs) with PyTorch. It covers the entire process from data loading and preprocessing to model definition, training, and evaluation. For basic PyTorch neural network concepts, see [Neural Network Basics](#2.3), and for more advanced CNN concepts, see [Convolutional Neural Networks](#3.1).

Sources: [chapter1/4_cifar10_tutorial.ipynb:16-60]()

## CIFAR10 Dataset Overview

The CIFAR10 dataset consists of 60,000 32x32 color images divided into 10 classes, with 6,000 images per class. The dataset is split into 50,000 training images and 10,000 test images. The 10 classes are: 'airplane', 'automobile', 'bird', 'cat', 'deer', 'dog', 'frog', 'horse', 'ship', and 'truck'.

### Dataset Statistics

| Property | Value |
|----------|-------|
| Image Size | 3×32×32 (color, width, height) |
| Number of Classes | 10 |
| Training Images | 50,000 |
| Test Images | 10,000 |
| Images per Class | 6,000 |

### Sample Images

The CIFAR10 dataset contains a diverse set of small images that make it challenging enough for model training but not too computationally intensive.

Sources: [chapter1/4_cifar10_tutorial.ipynb:24-47]()

## Implementation Workflow

The implementation follows a standard machine learning workflow:

```mermaid
flowchart TD
    A["Data Loading"] --> B["Data Preprocessing"]
    B --> C["Model Definition"]
    C --> D["Loss Function & Optimizer Setup"]
    D --> E["Training Loop"]
    E --> F["Model Evaluation"]
    
    subgraph "Data Loading & Preprocessing"
        A1["torchvision.datasets.CIFAR10"] --> A2["torch.utils.data.DataLoader"]
        A2 --> B1["transforms.Compose"]
        B1 --> B2["transforms.ToTensor"]
        B2 --> B3["transforms.Normalize"]
    end
    
    subgraph "Neural Network"
        C1["nn.Conv2d Layers"]
        C2["nn.MaxPool2d"]
        C3["nn.Linear Layers"]
        C4["nn.ReLU Activation"]
    end
    
    subgraph "Training Components"
        D1["nn.CrossEntropyLoss"]
        D2["optim.SGD"]
        E1["Forward Pass"]
        E2["Loss Calculation"]
        E3["Backward Pass"]
        E4["Parameter Update"]
    end
    
    subgraph "Evaluation"
        F1["Prediction Accuracy"]
        F2["Class-wise Performance"]
    end
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:50-62]()

## Data Loading and Preprocessing

### Loading CIFAR10

PyTorch provides easy access to CIFAR10 through the `torchvision` package. The dataset is loaded using `torchvision.datasets.CIFAR10` with the following parameters:

```python
torchvision.datasets.CIFAR10(
    root='./data',      # Path where data is stored
    train=True,         # Whether to load training data
    download=True,      # Download if not already present
    transform=transform # Transforms to apply to the data
)
```

### Data Preprocessing

Images from CIFAR10 need to be transformed into normalized tensor format:

1. **Convert to Tensor**: Transform PIL images to PyTorch tensors with values in range [0,1]
2. **Normalize**: Standardize the tensor values to the range [-1,1] to improve training stability

The preprocessing is implemented using a composition of transformations:

```mermaid
flowchart LR
    A["PILImage (0-255)"] --> B["ToTensor (0-1)"]
    B --> C["Normalize (-1,1)"]
    C --> D["Normalized Tensor"]
```

The transformation pipeline is defined using:

```python
transforms.Compose([
    transforms.ToTensor(),
    transforms.Normalize((0.5, 0.5, 0.5), (0.5, 0.5, 0.5))
])
```

### Data Loading

After preprocessing, the data is loaded in batches using `DataLoader`:

```python
torch.utils.data.DataLoader(
    dataset,       # CIFAR10 dataset
    batch_size=4,  # Number of samples per batch
    shuffle=True,  # Shuffle data for training
    num_workers=2  # Number of subprocesses for data loading
)
```

Sources: [chapter1/4_cifar10_tutorial.ipynb:63-130]()

## Network Architecture

### CNN Structure

The convolutional neural network used for CIFAR10 classification has the following architecture:

```mermaid
flowchart TD
    A["Input (3×32×32)"] --> B["Conv2D (3→6, 5×5)"]
    B --> C["ReLU"]
    C --> D["MaxPool2D (2×2)"]
    D --> E["Conv2D (6→16, 5×5)"]
    E --> F["ReLU"]
    F --> G["MaxPool2D (2×2)"]
    G --> H["Flatten (16×5×5)"]
    H --> I["Linear (400→120)"]
    I --> J["ReLU"]
    J --> K["Linear (120→84)"]
    K --> L["ReLU"]
    L --> M["Linear (84→10)"]
    M --> N["Output (10)"]
```

### Network Components

The network is implemented as a class inheriting from `nn.Module` with the following layers:

| Layer | Input Size | Output Size | Parameters |
|-------|------------|-------------|------------|
| Conv2d | 3 channels, 32×32 | 6 channels, 28×28 | Kernel: 5×5 |
| MaxPool2d | 6 channels, 28×28 | 6 channels, 14×14 | Kernel: 2×2, Stride: 2 |
| Conv2d | 6 channels, 14×14 | 16 channels, 10×10 | Kernel: 5×5 |
| MaxPool2d | 16 channels, 10×10 | 16 channels, 5×5 | Kernel: 2×2, Stride: 2 |
| Flatten | 16 channels, 5×5 | 400 | - |
| Linear | 400 | 120 | - |
| Linear | 120 | 84 | - |
| Linear | 84 | 10 | - |

The network architecture follows a common pattern in CNN design:
1. Convolutional layers to extract features
2. Pooling layers to reduce spatial dimensions
3. Fully connected layers to perform classification

Sources: [chapter1/4_cifar10_tutorial.ipynb:189-224]()

## Loss Function and Optimizer

The model uses the following components for training:

1. **Loss Function**: Cross Entropy Loss (`nn.CrossEntropyLoss`)
   - Appropriate for multi-class classification problems
   - Combines LogSoftmax and NLLLoss in a single function

2. **Optimizer**: Stochastic Gradient Descent with Momentum (`optim.SGD`)
   - Learning rate: 0.001
   - Momentum: 0.9
   - Helps accelerate convergence during training

Sources: [chapter1/4_cifar10_tutorial.ipynb:231-248]()

## Training Process

### Training Loop

The training process involves:

```mermaid
flowchart TD
    A["Start Training"] --> B["Loop Through Epochs"]
    B --> C["Loop Through Batches"]
    C --> D["Get Batch Data"]
    D --> E["Zero Gradients"]
    E --> F["Forward Pass"]
    F --> G["Compute Loss"]
    G --> H["Backward Pass"]
    H --> I["Update Parameters"]
    I -->|"Next Batch"| C
    C -->|"End of Epoch"| B
    B -->|"Training Complete"| J["End Training"]
    
    subgraph "Each Batch"
        D
        E["optimizer.zero_grad()"]
        F["outputs = net(inputs)"]
        G["loss = criterion(outputs, labels)"]
        H["loss.backward()"]
        I["optimizer.step()"]
    end
```

The main training loop runs for a specified number of epochs (2 in the example), processing batches of images from the training set. For each batch:

1. Get input data and corresponding labels
2. Reset gradients to zero using `optimizer.zero_grad()`
3. Perform forward pass through the network
4. Calculate loss between predictions and ground truth
5. Perform backward pass to compute gradients using `loss.backward()`
6. Update network parameters using `optimizer.step()`

During training, the loss value is periodically displayed to monitor progress.

Sources: [chapter1/4_cifar10_tutorial.ipynb:255-292]()

## Model Evaluation

### Testing Methodology

After training, the model is evaluated on the test set to measure its performance:

```mermaid
flowchart LR
    A["Test Images"] --> B["Trained Model"]
    B --> C["Predictions"]
    C --> D["Compare with Ground Truth"]
    D --> E["Calculate Accuracy"]
```

The evaluation uses:
1. The `torch.no_grad()` context to disable gradient calculation during testing
2. Forward pass through the network to get predictions
3. Comparison of predicted classes with ground truth labels

### Overall Accuracy

The overall accuracy is calculated as the percentage of correctly classified images in the test set. In the example provided, without sufficient training, the model achieves only around 10% accuracy, which is equivalent to random guessing for 10 classes.

### Class-wise Performance

Performance is also measured for each class separately to identify which classes are easier or harder for the model to learn:

```python
for i in range(10):
    print('Accuracy of %5s : %2d %%' % (
        classes[i], 100 * class_correct[i] / class_total[i]))
```

With limited training (only 2 epochs), the model might show bias toward certain classes.

Sources: [chapter1/4_cifar10_tutorial.ipynb:299-479]()

## GPU Acceleration

For faster training, the model, inputs, and targets can be moved to GPU if available:

```python
device = torch.device("cuda:0" if torch.cuda.is_available() else "cpu")
net.to(device)
inputs, labels = inputs.to(device), labels.to(device)
```

This allows taking advantage of GPU acceleration without changing the model architecture or training logic. The speedup is especially noticeable for larger networks and datasets.

Sources: [chapter1/4_cifar10_tutorial.ipynb:487-530]()

## Improving Model Performance

The basic example achieves limited accuracy. To improve performance:

1. **Increase Training Duration**: Train for more epochs
2. **Model Architecture**: Use deeper networks with more parameters
3. **Data Augmentation**: Apply transformations to increase training data variety
4. **Learning Rate Scheduling**: Adjust learning rate during training
5. **Regularization**: Add dropout or batch normalization to prevent overfitting
6. **Pretrained Models**: Use transfer learning from models trained on larger datasets

For more advanced techniques and better performance, see [Fine-tuning](#4.1) and [Advanced Techniques](#5).

Sources: [chapter1/4_cifar10_tutorial.ipynb:486-562]()

---

# Page: Fashion MNIST and Structured Data

# Fashion MNIST and Structured Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter5/5.2-Structured-Data.ipynb](chapter5/5.2-Structured-Data.ipynb)
- [chapter5/5.3-Fashion-MNIST.ipynb](chapter5/5.3-Fashion-MNIST.ipynb)
- [chapter5/data/adult.csv](chapter5/data/adult.csv)
- [chapter5/readme.md](chapter5/readme.md)

</details>



This page provides detailed documentation on using PyTorch for two distinct applications: image classification with the Fashion MNIST dataset and processing structured (tabular) data. These examples demonstrate practical implementations of neural networks for different data types, covering the entire workflow from data preparation to model training and evaluation.

## 1. Fashion MNIST Dataset

Fashion MNIST is a dataset of Zalando's article images, designed as a more challenging drop-in replacement for the traditional MNIST handwritten digits dataset. It consists of 70,000 grayscale images (28×28 pixels) across 10 fashion categories.

### 1.1 Dataset Overview

The Fashion MNIST dataset includes the following classes:

| Label | Description |
| ----- | ----------- |
| 0 | T-shirt/top |
| 1 | Trouser |
| 2 | Pullover |
| 3 | Dress |
| 4 | Coat |
| 5 | Sandal |
| 6 | Shirt |
| 7 | Sneaker |
| 8 | Bag |
| 9 | Ankle boot |

The dataset contains:
- 60,000 training images
- 10,000 test images
- Each image is 28×28 grayscale (1 channel)

### 1.2 Dataset Format

The data is available in two formats:

1. **CSV files**:
   - `fashion-mnist_train.csv` and `fashion-mnist_test.csv`
   - First column contains the label (0-9)
   - Remaining 784 columns contain pixel values (0-255)

2. **Binary format**:
   - Similar to original MNIST format with ubyte files
   - Contains headers with magic numbers to indicate format

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:37-82]()

### 1.3 Data Processing Workflow

```mermaid
flowchart TD
    A["CSV Data"] --> B["Pandas DataFrame"]
    B --> C["Custom Dataset Class"]
    C --> D["DataLoader"]
    D --> E["Training Loop"]
    
    subgraph "Custom Dataset Implementation"
        C1["__init__: Load CSV data"]
        C2["__len__: Return dataset size"]
        C3["__getitem__: Return single sample"]
    end
    
    C --- C1
    C --- C2
    C --- C3
```

The key components for data processing include:

1. **Custom Dataset Class**: A PyTorch `Dataset` implementation for Fashion MNIST
2. **Data Transformation**: Reshape pixel data into proper image format (1×28×28)
3. **DataLoader**: Efficient batch processing with optional shuffling

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:966-997]()

Example implementation of the custom dataset:

```python
class FashionMNISTDataset(Dataset):
    def __init__(self, csv_file, transform=None):
        data = pd.read_csv(csv_file)
        self.X = np.array(data.iloc[:, 1:]).reshape(-1, 1, 28, 28).astype(float)
        self.Y = np.array(data.iloc[:, 0])
        del data  # Free up memory
        self.len = len(self.X)
    
    def __len__(self):
        return self.len
    
    def __getitem__(self, idx):
        item = self.X[idx]
        label = self.Y[idx]
        return (item, label)
```

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:966-982]()

## 2. CNN Model for Fashion MNIST

### 2.1 Model Architecture

The model uses a Convolutional Neural Network (CNN) for image classification, with the following structure:

```mermaid
flowchart TD
    A["Input (1×28×28)"] --> B["Conv2D (16 filters)"]
    B --> C["BatchNorm2D + ReLU"]
    C --> D["MaxPool2D (2×2)"]
    D --> E["Conv2D (32 filters)"]
    E --> F["BatchNorm2D + ReLU"]
    F --> G["Conv2D (64 filters)"]
    G --> H["BatchNorm2D + ReLU"]
    H --> I["MaxPool2D (2×2)"]
    I --> J["Flatten"]
    J --> K["Linear (64×5×5 → 10)"]
    K --> L["Output (10 classes)"]
```

Key features of the architecture:
- Three convolutional layers with increasing filter counts
- Batch normalization after each convolutional layer
- Two max pooling layers to reduce spatial dimensions
- Final fully connected layer for classification

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:1126-1158]()

### 2.2 Training the Model

The training process follows standard deep learning workflow:

1. Define the model and move to appropriate device (CPU/GPU)
2. Define loss function (CrossEntropyLoss) and optimizer (Adam)
3. Train in batches, performing forward/backward passes
4. Update parameters and track loss

```mermaid
flowchart LR
    A["Prepare Batches"] --> B["Forward Pass"]
    B --> C["Calculate Loss"]
    C --> D["Backward Pass"]
    D --> E["Update Parameters"]
    E --> A
    
    subgraph "Each Epoch"
        A
        B
        C
        D
        E
    end
```

Important hyperparameters:
- Batch size: 256
- Learning rate: 0.01
- Optimizer: Adam
- Loss function: CrossEntropyLoss
- Number of epochs: 50

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:1447-1466]()

## 3. Structured Data Processing

Structured data refers to information organized in a tabular format (like CSV files or database tables), containing various feature types (numerical, categorical) and requiring specific preprocessing techniques.

### 3.1 Adult Dataset Example

The example uses the Adult income dataset, which contains demographic information to predict whether a person earns more than $50K per year.

Data features include:
- Numerical features: age, education-num, capital-gain, etc.
- Categorical features: workclass, education, marital-status, etc.
- Target variable: salary (>=50k or <50k)

Sources: [chapter5/5.2-Structured-Data.ipynb:34-42]()

### 3.2 Data Preprocessing Workflow

```mermaid
flowchart TD
    A["CSV Data"] --> B["Load with Pandas"]
    B --> C["Split Features/Target"]
    B --> D["Identify Feature Types"]
    D --> E1["Categorical Features"]
    D --> E2["Numerical Features"]
    E1 --> F1["Label Encoding"]
    E1 --> F2["Fill Missing Values"]
    E2 --> F3["Numerical Normalization"]
    E2 --> F4["Fill Missing Values (0, mean, etc.)"]
    F1 & F2 & F3 & F4 --> G["Processed Features"]
    G --> H["Custom Dataset"]
    H --> I["DataLoader"]
```

Key preprocessing steps:
1. Identify feature types (categorical vs. numerical)
2. Convert categorical features to numerical using label encoding
3. Handle missing values for both feature types
4. Create PyTorch Dataset and DataLoader

Sources: [chapter5/5.2-Structured-Data.ipynb:414-515]()

### 3.3 Tabular Neural Network Model

For structured data, we use a fully connected neural network rather than a CNN:

```mermaid
flowchart LR
    A["Input Layer (14 features)"] --> B["BatchNorm1D"]
    B --> C["Linear (14 → 500)"]
    C --> D["ReLU"]
    D --> E["BatchNorm1D"]
    E --> F["Linear (500 → 100)"]
    F --> G["ReLU"]
    G --> H["BatchNorm1D"]
    H --> I["Linear (100 → 2)"]
    I --> J["Sigmoid"]
    J --> K["Output (2 classes)"]
```

Key features of the tabular model:
- Multiple fully connected layers with decreasing widths
- Batch normalization after each layer
- ReLU activations between layers
- Final sigmoid activation for binary classification

Sources: [chapter5/5.2-Structured-Data.ipynb:1088-1113]()

### 3.4 Custom Dataset for Structured Data

Similar to image data, structured data requires a custom Dataset class:

```python
class TabularDataset(Dataset):
    def __init__(self, X, Y):
        self.x = X.values
        self.y = Y
        
    def __len__(self):
        return len(self.y)
    
    def __getitem__(self, idx):
        return (self.x[idx], self.y[idx])
```

Sources: [chapter5/5.2-Structured-Data.ipynb:1023-1032]()

## 4. Comparison of Approaches

While both tasks use neural networks for classification, they differ in several important ways:

| Aspect | Fashion MNIST | Structured Data |
| ------ | ------------- | --------------- |
| Data Structure | Images (2D with channels) | Tabular (mixed feature types) |
| Model Architecture | CNN with convolutions | Fully connected neural network |
| Preprocessing | Reshaping, normalization | Label encoding, missing value handling |
| Input Features | Pixels (784 values) | Varied features (numerical/categorical) |
| Spatial Relationships | Preserved by convolutions | Not applicable |
| Batch Normalization | 2D (for image channels) | 1D (for feature dimensions) |

The key insight is that different data types require specialized architectural approaches, though the overall workflow remains similar.

Sources: [chapter5/5.3-Fashion-MNIST.ipynb](), [chapter5/5.2-Structured-Data.ipynb]()

## 5. Performance Considerations

For both models, consider the following for optimal performance:

1. **Device Selection**: Use GPU if available for faster training
   ```python
   DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
   ```

2. **Batch Size Tuning**: Balance between memory usage and training speed
   ```python
   BATCH_SIZE = 256  # Adjust based on available memory
   ```

3. **Learning Rate Selection**: Critical for convergence
   ```python
   LEARNING_RATE = 0.01
   ```

4. **Data Type Conversion**: Ensure proper tensor types
   ```python
   x = x.float().to(DEVICE)  # Input must be float
   y = y.long().to(DEVICE)   # Labels must be long
   ```

Sources: [chapter5/5.3-Fashion-MNIST.ipynb:1251-1254](), [chapter5/5.2-Structured-Data.ipynb:1147-1156]()

## 6. Conclusion

This page has demonstrated how PyTorch can be applied to both image classification and structured data problems, highlighting the different architectural approaches required for each data type. While the underlying principles remain similar (data preparation, model definition, training loop), the specific techniques and model architectures are tailored to the data characteristics.

For further exploration, consider:
- Experimenting with different model architectures
- Applying data augmentation for Fashion MNIST
- Using more advanced feature engineering for structured data
- Implementing regularization techniques to prevent overfitting

When working with your own datasets, the principles and workflows demonstrated here can be adapted to suit your specific requirements.

---

# Page: Advanced Techniques

# Advanced Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter4/4.2.3-cnn-visualizing.ipynb](chapter4/4.2.3-cnn-visualizing.ipynb)
- [chapter4/4.3-fastai.ipynb](chapter4/4.3-fastai.ipynb)
- [chapter4/4.5-multiply-gpu-parallel-training.ipynb](chapter4/4.5-multiply-gpu-parallel-training.ipynb)
- [chapter4/readme.md](chapter4/readme.md)

</details>



## Purpose and Scope

This page documents advanced techniques for improving PyTorch model training, visualization, and deployment. It covers multi-GPU training strategies, visualization tools, framework integrations, and deployment options for edge computing. These techniques are intended for users who have mastered the PyTorch fundamentals and are looking to enhance their deep learning workflows.

For information about basic neural network architectures, see [Neural Network Architectures](#3). For practical examples of model implementation, see [Practical Examples](#4).

## Multi-GPU Training

PyTorch offers several approaches to parallelize training across multiple GPUs, which can significantly reduce training time for large models and datasets.

### Approaches to Multi-GPU Training

```mermaid
flowchart TD
    A["Multi-GPU Training Approaches"] --> B["torch.nn.DataParallel"]
    A --> C["torch.distributed.DistributedDataParallel"]
    A --> D["torch.utils.checkpoint"]
    
    B --> B1["Single-Process Multi-GPU"]
    B --> B2["Master GPU Coordinates"]
    B --> B3["Uneven GPU Utilization"]
    
    C --> C1["Multi-Process Multi-GPU"]
    C --> C2["Peer-to-Peer Communication"]
    C --> C3["Balanced GPU Utilization"]
    
    D --> D1["Memory Optimization"]
    D --> D2["Gradient Checkpointing"]
    D --> D3["Trading Computation for Memory"]
```

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:29-36]()

### DataParallel

The simplest way to utilize multiple GPUs is through `torch.nn.DataParallel`, which replicates the model across all specified GPUs and splits input data among them.

```mermaid
flowchart TD
    A["Input Batch"] --> B["GPU 0 (Master)"]
    A --> C["GPU 1"]
    A --> D["GPU 2"]
    A --> E["GPU N"]
    
    B --> F["Model Copy 0"]
    C --> G["Model Copy 1"]
    D --> H["Model Copy 2"]
    E --> I["Model Copy N"]
    
    F --> J["Forward Pass 0"]
    G --> K["Forward Pass 1"]
    H --> L["Forward Pass 2"]
    I --> M["Forward Pass N"]
    
    J --> N["Loss Calculation & Gradient Computation"]
    K --> N
    L --> N
    M --> N
    
    N --> O["Parameter Update on GPU 0"]
    O --> P["Copy Updated Parameters to All GPUs"]
    P --> F
    P --> G
    P --> H
    P --> I
```

**Implementation:**

To use DataParallel, simply wrap your model with `torch.nn.DataParallel`:

```python
model = torchvision.models.resnet50()
model = torch.nn.DataParallel(model)
```

When using DataParallel:
- The model is first loaded on the master GPU (GPU 0)
- Model is replicated across all specified GPUs
- Input data is split along the batch dimension
- Each GPU performs forward pass independently
- Loss is summed across all GPUs
- Gradients are computed and parameters are updated on GPU 0
- Updated parameters are copied back to all GPUs

**Limitations:**

- DataParallel places a significant load on the master GPU, leading to uneven memory usage and compute utilization
- Communication overhead can limit scaling efficiency with more GPUs
- Only works for single-machine setups

To access the original model from a DataParallel wrapper:
```python
original_model = model.module
```

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:42-44](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:52-53](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:250-252](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:471-473]()

### DistributedDataParallel

For more efficient multi-GPU training, especially across multiple machines, PyTorch provides `torch.nn.parallel.DistributedDataParallel` (DDP) through the `torch.distributed` package. This approach launches multiple processes, with each process handling a single GPU.

```mermaid
flowchart TD
    A["Dataset"] --> B["DistributedSampler"]
    B --> C["Process 0 / GPU 0 Subset"]
    B --> D["Process 1 / GPU 1 Subset"]
    B --> E["Process 2 / GPU 2 Subset"]
    B --> F["Process N / GPU N Subset"]
    
    C --> G["Model 0"]
    D --> H["Model 1"]
    E --> I["Model 2"]
    F --> J["Model N"]
    
    G --> K["Forward + Backward 0"]
    H --> L["Forward + Backward 1"]
    I --> M["Forward + Backward 2"]
    J --> N["Forward + Backward N"]
    
    K --> O["All-Reduce Gradients"]
    L --> O
    M --> O
    N --> O
    
    O --> P["Update Parameters (Synchronized)"]
    P --> G
    P --> H
    P --> I
    P --> J
```

**Implementation:**

To use DistributedDataParallel:

1. Initialize the distributed backend
2. Wrap the model with DistributedDataParallel
3. Use DistributedSampler to properly partition the dataset

```python
# Initialize process group
torch.distributed.init_process_group(backend='nccl')

# Create model and move to specific GPU
device = torch.device('cuda', local_rank)
model = model.to(device)

# Wrap model with DistributedDataParallel
model = torch.nn.parallel.DistributedDataParallel(
    model, 
    device_ids=[local_rank],
    output_device=local_rank
)

# Setup data loading with DistributedSampler
sampler = DistributedSampler(dataset)
dataloader = DataLoader(dataset, sampler=sampler)
```

To launch distributed training, use the PyTorch launcher:

```bash
python -m torch.distributed.launch --nproc_per_node=2 --nnodes=2 --node_rank=0 --master_addr="192.168.100.100" --master_port=6666 script.py
```

**Advantages:**

- More balanced GPU utilization
- Better scaling efficiency
- Works across multiple machines
- Each process handles a single GPU, avoiding the memory imbalance of DataParallel

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:489-493](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:501-530](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:537-543]()

### Memory Optimization with torch.utils.checkpoint

For extremely large models that don't fit in GPU memory, PyTorch provides memory optimization through gradient checkpointing with `torch.utils.checkpoint`.

**How it Works:**

- Divides forward and backward passes into segments
- Discards intermediate activations during forward pass
- Recomputes them during backward pass
- Trades computation time for memory efficiency

This is particularly useful for:
- Training very deep networks
- Processing long sequences with RNNs
- Working with limited GPU memory

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:584-587]()

## Visualization Tools

Visualization tools are essential for monitoring training progress, understanding model behavior, and diagnosing issues. PyTorch integrates with several visualization platforms.

```mermaid
flowchart TD
    A["PyTorch Training"] --> B["TensorBoard"]
    A --> C["Visdom"]
    
    B --> D["Scalar Metrics Tracking"]
    B --> E["Image Visualization"]
    B --> F["Computational Graph"]
    B --> G["Embedding Projector"]
    B --> H["Histogram Visualization"]
    
    C --> I["Real-time Training Monitoring"]
    C --> J["Custom Visualization Dashboard"]
    
    A --> K["CNN Visualization Techniques"]
    K --> L["Feature Maps"]
    K --> M["Filter Visualization"]
    K --> N["Activation Visualization"]
```

Sources: [chapter4/readme.md:9-15]()

### TensorBoard

TensorBoard is a visualization toolkit originally developed for TensorFlow but now fully compatible with PyTorch through the `torch.utils.tensorboard` module or `tensorboardX` package.

**Key Features:**

- Tracking and comparing metrics (loss, accuracy)
- Visualizing model architecture
- Displaying images, audio, and text data
- Projecting high-dimensional embeddings
- Visualizing histograms of weights and gradients
- Profiling model performance

**Basic Implementation:**

```python
from torch.utils.tensorboard import SummaryWriter

writer = SummaryWriter('runs/experiment_1')

# Log scalar values
writer.add_scalar('Loss/train', loss_value, global_step)

# Log images
writer.add_image('Input/image', img_tensor, global_step)

# Add graph visualization
writer.add_graph(model, input_tensor)

writer.close()
```

Sources: [chapter4/readme.md:13]()

### Visdom

Visdom is a flexible visualization tool developed by Facebook that works well with PyTorch for creating, organizing, and sharing visualizations of live data.

**Key Features:**

- Real-time visualization of training metrics
- Interactive plots and dashboards
- Support for various plot types (line, scatter, image, text)
- Remote monitoring capability
- Persistent state preservation

**Basic Implementation:**

```python
import visdom
import numpy as np

viz = visdom.Visdom()

# Plot line
viz.line(Y=np.random.rand(10), opts=dict(title='Training Loss'))

# Display images
viz.images(np.random.rand(10, 3, 64, 64), opts=dict(title='Generated Images'))
```

Sources: [chapter4/readme.md:11]()

### CNN Visualization

Understanding the internal workings of convolutional neural networks is crucial for debugging and improving models.

**Visualization Techniques:**

- Feature maps - outputs of convolutional layers
- Filter visualization - what patterns each filter detects
- Activation visualization - which parts of an image activate specific neurons
- Gradient-based methods - Grad-CAM, guided backpropagation
- Occlusion sensitivity - how model prediction changes when parts of the image are occluded

```mermaid
graph TD
    A["Input Image"] --> B["CNN Model"]
    B --> C["Feature Maps"]
    B --> D["Filter Visualization"]
    B --> E["Class Activation Maps"]
    
    C --> F["Interpretable Patterns<br>at Different Layers"]
    D --> G["Pattern Detection<br>by Filters"]
    E --> H["Important Regions<br>for Classification"]
```

Sources: [chapter4/readme.md:15]()

## Fast.ai Integration

Fast.ai is a high-level library built on top of PyTorch that provides state-of-the-art techniques with a simplified API.

**Key Benefits:**

- Simplified API for common deep learning tasks
- Integrated best practices for training
- Built-in data augmentation
- Learning rate finding
- One-cycle policy for training
- Transfer learning workflows

**Integration Example:**

```python
from fastai.vision.all import *

# Create a DataBlock
data = ImageDataLoaders.from_folder(
    path, 
    train='train', 
    valid='valid',
    bs=64,
    item_tfms=Resize(224),
    batch_tfms=aug_transforms()
)

# Create a learner using a PyTorch model
learn = cnn_learner(data, models.resnet34, metrics=accuracy)

# Find optimal learning rate
learn.lr_find()

# Train model
learn.fit_one_cycle(4, 3e-3)
```

```mermaid
flowchart LR
    A["PyTorch Core"] --> B["Fast.ai Layer"]
    B --> C["Data API"]
    B --> D["Learner API"]
    B --> E["Callback System"]
    
    C --> F["DataLoaders"]
    C --> G["Transforms"]
    
    D --> H["Model Training"]
    D --> I["Transfer Learning"]
    
    E --> J["Learning Rate Scheduler"]
    E --> K["Model Saving"]
    E --> L["Metrics Tracking"]
```

Sources: [chapter4/readme.md:17-18]()

## PyTorch on Raspberry Pi

Deploying PyTorch models on edge devices like Raspberry Pi enables inference without constant internet connectivity.

**Deployment Workflow:**

```mermaid
flowchart TD
    A["Trained PyTorch Model"] --> B["Model Optimization"]
    B --> C["Model Export"]
    C --> D["Deploy to Raspberry Pi"]
    
    B --> B1["Quantization"]
    B --> B2["Pruning"]
    B --> B3["Knowledge Distillation"]
    
    C --> C1["TorchScript Export"]
    C --> C2["ONNX Export"]
    
    D --> D1["Inference Setup"]
    D --> D2["Performance Tuning"]
```

**Key Considerations:**

1. **Model Optimization**
   - Quantization: Convert floating-point weights to lower precision
   - Pruning: Remove unnecessary connections
   - Knowledge distillation: Train smaller models to mimic larger ones

2. **Export Options**
   - TorchScript: Run models without Python dependency
   - ONNX: Open standard for model interoperability

3. **Raspberry Pi Setup**
   - Install PyTorch build for ARM architecture
   - Set up proper memory allocation
   - Optimize inference speed through hardware acceleration

4. **Performance Monitoring**
   - Measure inference time
   - Track memory usage
   - Monitor power consumption

Sources: [chapter4/readme.md]()

## Performance Comparison of Multi-GPU Approaches

| Approach | Pros | Cons | Best Use Case |
|----------|------|------|---------------|
| DataParallel | Simple API<br>Minimal code changes | Unbalanced GPU utilization<br>Master GPU bottleneck<br>Limited scaling | Quick prototyping<br>Small to medium models<br>Single machine setup |
| DistributedDataParallel | Balanced GPU utilization<br>Better scaling<br>Works with multiple machines | More complex setup<br>Requires code changes | Production training<br>Large datasets<br>Multi-node clusters |
| Gradient Checkpointing | Enables training very large models<br>Works with limited GPU memory | Slower computation<br>Requires code changes | Extra large models<br>Limited GPU resources<br>Long sequence processing |

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:29-36](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:269-270](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:480-482](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:584-587]()

## Conclusion

These advanced techniques represent the next steps in PyTorch mastery after understanding the fundamentals. Distributed training enables work with larger datasets and models, visualization tools provide critical insights into model behavior, Fast.ai integration simplifies complex workflows, and edge deployment extends PyTorch's capabilities to resource-constrained environments.

By combining these techniques appropriately for your specific use case, you can significantly improve training efficiency, model performance, and deployment options.

---

# Page: Multi-GPU Training

# Multi-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter1/5_data_parallel_tutorial.ipynb](chapter1/5_data_parallel_tutorial.ipynb)
- [chapter4/4.2.3-cnn-visualizing.ipynb](chapter4/4.2.3-cnn-visualizing.ipynb)
- [chapter4/4.3-fastai.ipynb](chapter4/4.3-fastai.ipynb)
- [chapter4/4.5-multiply-gpu-parallel-training.ipynb](chapter4/4.5-multiply-gpu-parallel-training.ipynb)
- [chapter4/distributeddataparallel/2.jpg](chapter4/distributeddataparallel/2.jpg)
- [chapter4/distributeddataparallel/3.jpg](chapter4/distributeddataparallel/3.jpg)
- [chapter4/distributeddataparallel/4.jpg](chapter4/distributeddataparallel/4.jpg)
- [chapter4/distributeddataparallel/readme.md](chapter4/distributeddataparallel/readme.md)
- [chapter4/readme.md](chapter4/readme.md)

</details>



This document covers techniques for training deep learning models across multiple GPUs in PyTorch. When training complex neural networks, a single GPU may not provide sufficient memory or computational power, leading to longer training times or even making certain models impossible to train. Multi-GPU training addresses these limitations by distributing the computational workload across multiple graphics processing units.

The focus of this page is on data parallelism techniques in PyTorch, specifically `torch.nn.DataParallel` and `torch.nn.parallel.DistributedDataParallel`. For information about model parallelism (splitting a model across multiple GPUs rather than the data), please consult other resources.

## Overview of Multi-GPU Training Approaches

PyTorch provides multiple approaches for leveraging multiple GPUs during training:

### DataParallel vs DistributedDataParallel

```mermaid
graph TD
    subgraph "DataParallel (Single Process)"
        DP_Model["Model on GPU 0"]
        DP_Batch["Input Batch"] --> DP_Split["Split Batch"]
        DP_Split --> DP_GPU0["GPU 0 Chunk"]
        DP_Split --> DP_GPU1["GPU 1 Chunk"]
        DP_Split --> DP_GPU2["GPU 2 Chunk"]
        DP_GPU0 --> DP_Forward0["Forward Pass"]
        DP_GPU1 --> DP_Forward1["Forward Pass"]
        DP_GPU2 --> DP_Forward2["Forward Pass"]
        DP_Forward0 --> DP_Gather["Gather Results"]
        DP_Forward1 --> DP_Gather
        DP_Forward2 --> DP_Gather
        DP_Gather --> DP_Loss["Calculate Loss"]
        DP_Loss --> DP_Backward["Backward Pass"]
        DP_Backward --> DP_Update["Update Model"]
    end
    
    subgraph "DistributedDataParallel (Multiple Processes)"
        DDP_Process0["Process 0"] 
        DDP_Process1["Process 1"]
        DDP_Process2["Process 2"]
        
        DDP_Process0 --> DDP_Model0["Model Copy on GPU 0"]
        DDP_Process1 --> DDP_Model1["Model Copy on GPU 1"]
        DDP_Process2 --> DDP_Model2["Model Copy on GPU 2"]
        
        DDP_Model0 --> DDP_Forward0["Forward & Backward"]
        DDP_Model1 --> DDP_Forward1["Forward & Backward"]
        DDP_Model2 --> DDP_Forward2["Forward & Backward"]
        
        DDP_Forward0 --> DDP_AllReduce["All-Reduce Gradients"]
        DDP_Forward1 --> DDP_AllReduce
        DDP_Forward2 --> DDP_AllReduce
        
        DDP_AllReduce --> DDP_Update0["Update Model"]
        DDP_AllReduce --> DDP_Update1["Update Model"]
        DDP_AllReduce --> DDP_Update2["Update Model"]
    end
```

| Feature | DataParallel | DistributedDataParallel |
| --- | --- | --- |
| Implementation Complexity | Low | Medium |
| Performance | Moderate | High |
| Memory Balance | Imbalanced (GPU 0 uses more) | Balanced across GPUs |
| Execution Model | Threaded (GIL-bound) | Multi-process (no GIL contention) |
| Multi-machine Support | No | Yes |
| Code Changes Required | Minimal | Moderate |

Sources: [chapter1/5_data_parallel_tutorial.ipynb](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb]()

## DataParallel

The simplest way to utilize multiple GPUs in PyTorch is through `torch.nn.DataParallel`. It provides a straightforward API to split your data across available GPUs.

### How DataParallel Works

```mermaid
graph TD
    Batch["Input Batch (size=30)"] --> Split["Split Batch"]
    Split --> Chunk1["Chunk 1 (size=10)"]
    Split --> Chunk2["Chunk 2 (size=10)"] 
    Split --> Chunk3["Chunk 3 (size=10)"]
    
    Chunk1 --> GPU1["GPU 1"]
    Chunk2 --> GPU2["GPU 2"]
    Chunk3 --> GPU3["GPU 3"]
    
    GPU1 --> FP1["Forward Pass"]
    GPU2 --> FP2["Forward Pass"]
    GPU3 --> FP3["Forward Pass"]
    
    FP1 --> Out1["Output 1"]
    FP2 --> Out2["Output 2"]
    FP3 --> Out3["Output 3"]
    
    Out1 --> Gather["Gather Results"]
    Out2 --> Gather
    Out3 --> Gather
    
    Gather --> Loss["Calculate Loss"]
    Loss --> BackwardPass["Backward Pass"]
    BackwardPass --> UpdateModel["Update Model Parameters (GPU 1)"]
    UpdateModel --> Sync["Synchronize Parameters"]
    
    Sync --> GPU1
    Sync --> GPU2
    Sync --> GPU3
```

1. The input batch is split along the batch dimension (0th dimension)
2. Each chunk is sent to a different GPU
3. Each GPU performs the forward pass on its chunk
4. Results are gathered back on the main GPU
5. Backward pass is performed and gradients are computed
6. Model parameters (stored on the main GPU) are updated
7. Updated parameters are copied to other GPUs

### Implementation

Using DataParallel is straightforward:

```python
model = torchvision.models.resnet50()
if torch.cuda.device_count() > 1:
    print(f"Let's use {torch.cuda.device_count()} GPUs!")
    model = nn.DataParallel(model)
model.to(device)
```

This wraps your model with the DataParallel module that handles data splitting, gathering results, and parameter synchronization.

### Limitations

1. **Parameter Storage**: All model parameters are stored on GPU 0, creating memory imbalance
2. **Python's GIL**: Uses multi-threading which is limited by Python's Global Interpreter Lock
3. **Communication Overhead**: All inputs and outputs must pass through the main GPU
4. **No Multi-Node Support**: Limited to GPUs on a single machine

Sources: [chapter1/5_data_parallel_tutorial.ipynb](), [chapter4/4.5-multiply-gpu-parallel-training.ipynb:42-44]()

## DistributedDataParallel

For better performance and scaling, PyTorch offers `torch.nn.parallel.DistributedDataParallel` (DDP). This approach uses multiple processes rather than threads, with each process handling a separate GPU.

### How DistributedDataParallel Works

```mermaid
graph TD
    subgraph "Process 0 (GPU 0)"
        DS0["DistributedSampler (rank=0)"]
        DL0["DataLoader"]
        Model0["Model Copy on GPU 0"]
        
        DS0 --> DL0
        DL0 --> Batch0["Batch 0"]
        Batch0 --> Model0
        Model0 --> Forward0["Forward Pass"]
        Forward0 --> Loss0["Loss Calculation"]
        Loss0 --> Backward0["Backward Pass"]
        Backward0 --> Grad0["Gradients 0"]
    end
    
    subgraph "Process 1 (GPU 1)"
        DS1["DistributedSampler (rank=1)"]
        DL1["DataLoader"]
        Model1["Model Copy on GPU 1"]
        
        DS1 --> DL1
        DL1 --> Batch1["Batch 1"]
        Batch1 --> Model1
        Model1 --> Forward1["Forward Pass"]
        Forward1 --> Loss1["Loss Calculation"]
        Loss1 --> Backward1["Backward Pass"]
        Backward1 --> Grad1["Gradients 1"]
    end
    
    Grad0 --- AllReduce["All-Reduce (average gradients)"]
    Grad1 --- AllReduce
    
    AllReduce --> Update0["Update Parameters"]
    AllReduce --> Update1["Update Parameters"]
    
    Update0 --> Model0
    Update1 --> Model1
```

1. Multiple processes are spawned, one per GPU
2. Each process initializes its own model copy on its assigned GPU
3. Each process gets a `DistributedSampler` that ensures each GPU processes different data
4. Each process performs forward pass, loss calculation, and backward pass independently
5. An "all-reduce" operation synchronizes gradients across all processes
6. Each process updates its model copy with the same gradients
7. This keeps model parameters in sync across all GPUs

### Process Initialization

To use DistributedDataParallel, you must initialize the process group first:

```python
# Initialize the distributed environment
torch.distributed.init_process_group(backend='nccl')  # NCCL is optimized for CUDA

# Create model and move it to GPU
device = torch.device('cuda', args.local_rank)
model = model.to(device)

# Wrap model with DistributedDataParallel
model = torch.nn.parallel.DistributedDataParallel(
    model, 
    device_ids=[args.local_rank],
    output_device=args.local_rank
)
```

This script is typically launched with `torch.distributed.launch` which sets up the environment variables and provides the local_rank argument:

```bash
python -m torch.distributed.launch --nproc_per_node=4 train_script.py
```

### Data Loading with DistributedSampler

With DistributedDataParallel, you need to ensure each process works on different parts of the dataset:

```python
# Create a distributed sampler
train_sampler = torch.utils.data.distributed.DistributedSampler(dataset)

# Create data loader with the sampler
train_loader = torch.utils.data.DataLoader(
    dataset, 
    batch_size=batch_size,
    sampler=train_sampler
)
```

The `DistributedSampler` ensures each process gets a non-overlapping subset of the data.

### Key Implementation Considerations

1. **Process Synchronization**: Use `dist.barrier()` to synchronize processes at critical points
2. **Data Download**: Only perform dataset downloads on the main process (rank 0)
3. **Checkpointing**: Only save model checkpoints from one process (typically rank 0)
4. **Determinism**: Set random seeds to ensure model initialization is identical across processes
5. **Effective Batch Size**: The actual batch size is the per-GPU batch size multiplied by the number of GPUs

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:489-531](), [chapter4/distributeddataparallel/readme.md]()

## Performance Comparison

Real-world performance benchmarks show significant differences between single-GPU, DataParallel, and DistributedDataParallel:

```mermaid
graph LR
    subgraph "Relative Training Time"
        Single["1x GPU: 100%"] --- DP["DataParallel (4 GPUs): ~40%"] --- DDP["DistributedDataParallel (4 GPUs): ~33%"] --- DDP8["DistributedDataParallel (8 GPUs): ~23%"]
    end
    
    subgraph "GPU Utilization"
        SingleU["1x GPU: 95-100%"] --- DPU["DataParallel (4 GPUs): ~65%"] --- DDPU["DistributedDataParallel (4 GPUs): ~85%"] --- DDP8U["DistributedDataParallel (8 GPUs): ~75%"]
    end
```

| Approach | GPUs | Relative Training Time | GPU Utilization | Memory Balance |
|----------|------|------------------------|-----------------|----------------|
| Single GPU | 1 | 100% | 95-100% | N/A |
| DataParallel | 4 | ~40% | ~65% | Poor (GPU 0 higher) |
| DistributedDataParallel | 4 | ~33% | ~85% | Good |
| DistributedDataParallel | 8 | ~23% | ~75% | Good |

The benchmark results clearly demonstrate that:

1. DistributedDataParallel consistently outperforms DataParallel
2. Scaling efficiency decreases as more GPUs are added
3. Memory usage is more balanced with DistributedDataParallel

Sources: [chapter4/distributeddataparallel/readme.md:246-253]()

## Best Practices and Common Issues

### Best Practices

1. **Choose the right approach**:
   - For quick prototyping with minimal code changes: use DataParallel
   - For production training and maximum performance: use DistributedDataParallel

2. **Batch Size and Learning Rate**:
   - When using multiple GPUs, the effective batch size increases
   - Consider adjusting learning rate proportionally (linear scaling rule)
   - For very large batch sizes, consider learning rate warmup

3. **NCCL Configuration**:
   - Set `export NCCL_SOCKET_IFNAME=<network_interface>` to specify the network interface
   - This prevents errors in distributed training when multiple interfaces are available

4. **Data Loading**:
   - Use `num_workers > 0` in your DataLoader to parallelize data loading
   - Set `pin_memory=True` to speed up CPU to GPU transfers

### Common Issues and Solutions

1. **"NCCL Error: unhandled system error"**:
   - Set `export NCCL_SOCKET_IFNAME=<interface_name>` to specify network interface
   - Verify all GPUs are visible with `nvidia-smi`

2. **Memory imbalance with DataParallel**:
   - Switch to DistributedDataParallel for better memory balance
   - or explicitly manage parameter placement with device mapping

3. **Different results between single-GPU and multi-GPU training**:
   - Ensure consistent random seeds across processes
   - Check for batch normalization differences (use SyncBatchNorm for DDP)
   - Verify effective batch size and learning rate scaling

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:537-571](), [chapter4/distributeddataparallel/readme.md]()

## Checkpoint Saving and Loading

When using DistributedDataParallel, checkpoint saving should be done from only one process to avoid file corruption:

```python
if dist.get_rank() == 0:
    torch.save({
        'epoch': epoch,
        'model_state_dict': model.module.state_dict(),  # Note: use model.module
        'optimizer_state_dict': optimizer.state_dict(),
    }, f'checkpoint_{epoch}.pt')
```

When loading a model trained with DataParallel or DistributedDataParallel, you need to handle the state_dict differently:

```python
# If saved from DataParallel/DistributedDataParallel
checkpoint = torch.load('checkpoint.pt')
model.load_state_dict(checkpoint['model_state_dict'])

# To use the model without DataParallel
# If the model was saved with DataParallel
original_model = mdp.module  # Get the original model
```

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:470-474]()

## Conclusion

Multi-GPU training in PyTorch offers significant performance benefits for deep learning workloads. DistributedDataParallel provides the best performance and scaling capabilities, though it requires more code changes. DataParallel offers a simpler API but with performance limitations. 

For most production workloads, DistributedDataParallel is the recommended approach, while DataParallel can be useful for quick prototyping or smaller models where maximum performance isn't critical.

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter4/1280px-Felis_silvestris_catus_lying_on_rice_straw.jpg](chapter4/1280px-Felis_silvestris_catus_lying_on_rice_straw.jpg)
- [chapter4/4.2.2-tensorboardx.ipynb](chapter4/4.2.2-tensorboardx.ipynb)
- [chapter4/4.2.3-cnn-visualizing.ipynb](chapter4/4.2.3-cnn-visualizing.ipynb)
- [chapter4/4.3-fastai.ipynb](chapter4/4.3-fastai.ipynb)
- [chapter4/4.5-multiply-gpu-parallel-training.ipynb](chapter4/4.5-multiply-gpu-parallel-training.ipynb)
- [chapter4/readme.md](chapter4/readme.md)

</details>



This document provides an overview of visualization tools and techniques available in the PyTorch ecosystem to help understand model behavior, monitor training processes, and interpret neural network features. Visualization tools are essential for debugging models, explaining results, and gaining insights into the inner workings of neural networks.

## Overview of Visualization Tools

PyTorch provides several options for visualizing and monitoring your models and training processes. This document covers:

1. TensorBoard for PyTorch (tensorboardx and native PyTorch integration)
2. Visdom (Facebook's visualization server)
3. CNN Feature Visualization techniques

These tools help with monitoring metrics during training, inspecting model architecture, analyzing embedding spaces, and understanding how convolutional neural networks process images.

Sources: [chapter4/readme.md:9-15]()

## TensorBoard

TensorBoard is a visualization toolkit originally developed for TensorFlow but now fully compatible with PyTorch. It provides a suite of visualization tools accessible through a web interface.

### Installation and Setup

TensorBoard can be used with PyTorch in two ways:
- Using the `tensorboardX` package (for older PyTorch versions)
- Using PyTorch's native `torch.utils.tensorboard` module (available since PyTorch 1.1)

```
# Install TensorBoard
pip install tensorboard

# For older PyTorch versions
pip install tensorboardX
```

To start the TensorBoard server:
```
tensorboard --logdir logs
```

This will launch a web server (default: http://localhost:6006/) where you can view your visualizations.

Sources: [chapter4/4.2.2-tensorboardx.ipynb:48-63]()

### TensorBoard Features

```mermaid
flowchart TB
    TensorBoard["TensorBoard"]
    TensorBoard --> Scalars["Scalars Tab\nMetrics visualization"]
    TensorBoard --> Images["Images Tab\nInput/feature visualization"]
    TensorBoard --> Graphs["Graphs Tab\nModel architecture"]
    TensorBoard --> Histograms["Histograms Tab\nWeight/gradient distributions"]
    TensorBoard --> Projector["Projector Tab\nEmbedding visualization"]

    Scalars --> LossPlot["Training/validation loss"]
    Scalars --> AccuracyPlot["Accuracy metrics"]
    Scalars --> LRPlot["Learning rates"]
    
    Images --> InputImages["Input samples"]
    Images --> FeatureMaps["Activation maps"]
    
    Graphs --> ModelStructure["Network architecture"]
    
    Histograms --> WeightDist["Parameter distributions"]
    
    Projector --> EmbeddingVis["High-dimensional data in 3D"]
```

#### 1. Scalar Dashboard

The Scalars tab visualizes metrics over time such as loss values, accuracy, learning rates, and other scalar values. This is particularly useful for monitoring training progress.

```python
# Example: Adding scalar values to TensorBoard
from torch.utils.tensorboard import SummaryWriter

writer = SummaryWriter(log_dir='./logs')
for epoch in range(num_epochs):
    # Training code...
    writer.add_scalar('Loss/train', train_loss, epoch)
    writer.add_scalar('Accuracy/train', train_accuracy, epoch)
writer.close()
```

#### 2. Image Dashboard

The Images tab allows visualization of input images, generated outputs, or feature maps from your models.

```python
# Example: Adding image to TensorBoard
writer.add_image('input_images', image_tensor)
```

#### 3. Graph Visualization

TensorBoard can visualize model architectures, which is helpful for debugging complex network structures.

```python
# Example: Adding model graph to TensorBoard
model = MyModel()
writer.add_graph(model, sample_input)
```

#### 4. Histogram Dashboard

This tab shows distributions of weights, biases, or any tensors, allowing you to track how these values change during training.

```python
# Example: Adding histograms to TensorBoard
for name, param in model.named_parameters():
    writer.add_histogram(name, param, epoch)
```

#### 5. Embedding Projector

The Projector visualizes high-dimensional data (like embeddings) in lower dimensions using techniques like PCA and t-SNE.

```python
# Example: Adding embeddings to TensorBoard
writer.add_embedding(features, metadata=labels, label_img=images)
```

Sources: [chapter4/4.2.2-tensorboardx.ipynb:70-82](), [chapter4/4.2.2-tensorboardx.ipynb:89-201](), [chapter4/4.2.2-tensorboardx.ipynb:284-326](), [chapter4/4.2.2-tensorboardx.ipynb:329-500]()

### Practical Example: Tracking Model Training

Below is a comprehensive example showing how to use TensorBoard to track a model's training progress:

```python
from torch.utils.tensorboard import SummaryWriter
import torch
import torch.nn as nn

# Initialize SummaryWriter
writer = SummaryWriter(log_dir='./logs')

# Model, loss, optimizer setup
model = MyModel()
criterion = nn.CrossEntropyLoss()
optimizer = torch.optim.Adam(model.parameters())

# Training loop
for epoch in range(num_epochs):
    # Forward pass, loss calculation, backward pass...
    
    # Log metrics
    writer.add_scalar('Loss/train', train_loss, epoch)
    writer.add_scalar('Accuracy/train', train_accuracy, epoch)
    
    # Log parameter histograms
    for name, param in model.named_parameters():
        writer.add_histogram(f'Parameters/{name}', param, epoch)
        if param.grad is not None:
            writer.add_histogram(f'Gradients/{name}', param.grad, epoch)
    
    # Log sample predictions (for image models)
    if epoch % 10 == 0:
        writer.add_images('Predictions', generated_images, epoch)

# Close the writer when done
writer.close()
```

Sources: [chapter4/4.2.2-tensorboardx.ipynb:176-201]()

## Visdom

Visdom is a flexible visualization tool for PyTorch developed by Facebook Research. While TensorBoard offers a structured interface, Visdom provides more customization options.

### Installation and Usage

```
pip install visdom
```

To start the Visdom server:
```
python -m visdom.server
```

This launches a web server (default: http://localhost:8097/) where visualizations will appear.

```mermaid
flowchart LR
    PyTorchCode["PyTorch Code"] -->|"viz.line()\nviz.image()\netc."| VisdomServer["Visdom Server"]
    VisdomServer --> WebInterface["Web Interface\nhttp://localhost:8097"]
    
    subgraph "Visdom Features"
        Plots["Line/Scatter Plots"]
        Images["Images/Video"]
        Text["Text"]
        SVG["SVG/HTML"]
        Audio["Audio"]
    end
    
    WebInterface --> Plots
    WebInterface --> Images
    WebInterface --> Text
    WebInterface --> SVG
    WebInterface --> Audio
```

### Key Features

1. **Real-time Updates**: Visdom supports real-time updates to visualizations during training.
2. **Multiple Plot Types**: Supports line plots, scatter plots, bar plots, heatmaps, images, text, etc.
3. **Layout Customization**: Plots can be arranged in a customizable layout on the dashboard.
4. **Remote Monitoring**: Can be accessed remotely to monitor training on server machines.

### Example Usage

```python
import visdom
import torch
import numpy as np

# Initialize Visdom
viz = visdom.Visdom()

# Example: Plot training loss
loss_window = viz.line(
    Y=torch.zeros((1,)).cpu(),
    X=torch.zeros((1,)).cpu(),
    opts=dict(xlabel='Epoch', ylabel='Loss', title='Training Loss')
)

# During training
for epoch in range(num_epochs):
    # Training code...
    
    # Update plot
    viz.line(
        Y=torch.Tensor([train_loss]).cpu(),
        X=torch.Tensor([epoch]).cpu(),
        win=loss_window,
        update='append'
    )
    
    # Display images
    if epoch % 10 == 0:
        viz.images(
            generated_images.cpu().numpy(),
            opts=dict(title=f'Generated Images - Epoch {epoch}')
        )
```

Sources: [chapter4/readme.md:11]()

## CNN Visualization Techniques

Understanding how convolutional neural networks (CNNs) make decisions is crucial for improving model performance and interpretability. Various visualization techniques help reveal what features CNNs learn and how they process images.

```mermaid
flowchart TB
    CNN["CNN Visualization"]
    CNN --> ActivationMaps["Activation Maps\nVisualize layer activations"]
    CNN --> GradientBased["Gradient-Based Methods"]
    CNN --> OcclusionAnalysis["Occlusion Analysis\nTest importance of regions"]
    
    GradientBased --> GuidedBackprop["Guided Backpropagation"]
    GradientBased --> GradCAM["Grad-CAM\nClass Activation Mapping"]
    GradientBased --> DeepDream["Deep Dream"]
    
    ActivationMaps --> ChannelVis["Channel Visualizations"]
    ActivationMaps --> FeatureVis["Feature Visualizations"]
```

### Feature Visualization Techniques

#### 1. Activation Visualization

This technique visualizes the activations of different layers in a CNN for a given input image, showing how the network "sees" the input at different stages.

```python
def visualize_activation(model, layer_index, input_image):
    # Create a model that outputs the activation of a specific layer
    intermediate_layer_model = create_intermediate_model(model, layer_index)
    
    # Get the activation for the input image
    activation = intermediate_layer_model(input_image)
    
    # Visualize the activation maps
    plot_activation_maps(activation)
```

#### 2. Guided Backpropagation

Guided Backpropagation helps identify which pixels in the input image contribute most to specific activations in the network. It modifies the normal backpropagation to highlight positive influences.

```python
from src.guided_backprop import GuidedBackprop

# Create guided backprop object
GB = GuidedBackprop(model)

# Generate gradient visualization for a specific class
guided_gradients = GB.generate_gradients(input_image, target_class)

# Visualize the gradients
visualize_gradient_image(guided_gradients)
```

#### 3. Grad-CAM (Gradient-weighted Class Activation Mapping)

Grad-CAM produces a coarse localization map highlighting important regions in the image for predicting a specific class.

```python
def grad_cam(model, input_image, target_class, layer_name):
    # Forward pass
    output = model(input_image)
    
    # Zero gradients
    model.zero_grad()
    
    # Backpropagate for the target class
    one_hot = torch.zeros_like(output)
    one_hot[0, target_class] = 1
    output.backward(gradient=one_hot)
    
    # Get activations and gradients
    activations = get_activations(model, layer_name, input_image)
    gradients = get_gradients(model, layer_name)
    
    # Generate and return heatmap
    return generate_cam(activations, gradients)
```

### Practical Example: Visualizing CNN Features

The following example demonstrates how to use guided backpropagation to visualize which parts of an input image are most important for a prediction:

```python
import torch
from torchvision import models
from PIL import Image
from torchvision import transforms
import numpy as np
from src.guided_backprop import GuidedBackprop

# Load pre-trained model
model = models.vgg16(pretrained=True)
model.eval()

# Prepare image
image = Image.open('cat.jpg')
transform = transforms.Compose([
    transforms.Resize(224),
    transforms.CenterCrop(224),
    transforms.ToTensor(),
    transforms.Normalize([0.485, 0.456, 0.406], [0.229, 0.224, 0.225])
])
input_image = transform(image).unsqueeze(0)
input_image.requires_grad = True

# Get model prediction
output = model(input_image)
_, predicted_class = torch.max(output, 1)

# Use guided backpropagation to visualize important features
GB = GuidedBackprop(model)
guided_gradients = GB.generate_gradients(input_image, predicted_class)

# Process the gradients for visualization
guided_gradients = np.moveaxis(guided_gradients, 0, -1)
positive_gradients = np.maximum(0, guided_gradients)
positive_gradients = positive_gradients / positive_gradients.max()

# Visualize the result
plt.imshow(positive_gradients)
plt.title(f"Important features for class {predicted_class.item()}")
plt.axis('off')
plt.show()
```

This technique helps reveal which parts of the input image most strongly influence the model's decision, providing insights into what the model has learned to recognize.

Sources: [chapter4/4.2.3-cnn-visualizing.ipynb:126-185](), [chapter4/4.2.3-cnn-visualizing.ipynb:186-209]()

## Integration with Training Workflows

Visualization tools should be integrated into your training workflows to monitor model performance and catch issues early.

```mermaid
flowchart TB
    Start["Start Training"] --> PrepareData["Prepare Data"]
    PrepareData --> InitModel["Initialize Model"]
    InitModel --> InitViz["Initialize Visualization\n(TensorBoard/Visdom)"]
    InitViz --> TrainingLoop["Training Loop"]
    
    TrainingLoop --> ForwardPass["Forward Pass"]
    ForwardPass --> LossCalc["Calculate Loss"]
    LossCalc --> Backward["Backward Pass"]
    Backward --> UpdateParams["Update Parameters"]
    UpdateParams --> LogMetrics["Log Metrics to Visualizer"]
    LogMetrics --> CheckEpoch["Check if Epoch Complete"]
    
    CheckEpoch -->|"No"| ForwardPass
    CheckEpoch -->|"Yes"| LogEpochMetrics["Log Epoch Metrics"]
    LogEpochMetrics --> SaveVis["Save Visualizations"]
    SaveVis --> CheckTraining["Check if Training Complete"]
    
    CheckTraining -->|"No"| TrainingLoop
    CheckTraining -->|"Yes"| End["End Training"]
    
    subgraph "Visualization During Training"
        LogMetrics
        LogEpochMetrics --> LogWeights["Log Weights/Gradients"]
        LogEpochMetrics --> VisualizeModels["Visualize Model Outputs"]
        LogEpochMetrics --> VisualizeEmbeddings["Visualize Embeddings"]
    end
```

### Recommended Practices

1. **Regular Logging**: Log metrics at consistent intervals (e.g., every N batches or every epoch).

2. **Multiple Metrics**: Track multiple metrics to get a comprehensive view of model performance:
   - Training and validation loss
   - Accuracy, F1 score, or other relevant metrics
   - Learning rate values
   - Gradient norms
   - Weight distributions

3. **Visualize Model Internals**: Periodically examine:
   - Weight distributions (histograms)
   - Activation patterns
   - Gradient flows

4. **Sample Predictions**: For visual tasks, regularly visualize model predictions.

5. **Resource Management**: For large-scale training, be selective about what you log to avoid excessive disk usage.

### Example Training Loop with Visualization

```python
# Initialize model, data loaders, optimizer, etc.
model = MyModel()
train_loader = DataLoader(train_dataset, batch_size=32)
optimizer = torch.optim.Adam(model.parameters(), lr=0.001)
criterion = nn.CrossEntropyLoss()

# Initialize TensorBoard
writer = SummaryWriter(log_dir='./runs/experiment_1')

# Add model graph
dummy_input = torch.randn(1, 3, 224, 224)
writer.add_graph(model, dummy_input)

# Training loop
for epoch in range(num_epochs):
    model.train()
    running_loss = 0.0
    
    for i, (inputs, labels) in enumerate(train_loader):
        # Forward pass
        outputs = model(inputs)
        loss = criterion(outputs, labels)
        
        # Backward pass and optimize
        optimizer.zero_grad()
        loss.backward()
        optimizer.step()
        
        running_loss += loss.item()
        
        # Log batch-level metrics
        if i % 100 == 99:  # Log every 100 mini-batches
            writer.add_scalar('training loss', 
                              running_loss / 100,
                              epoch * len(train_loader) + i)
            running_loss = 0.0
    
    # Evaluate on validation set
    model.eval()
    val_loss, val_accuracy = evaluate(model, val_loader)
    
    # Log epoch-level metrics
    writer.add_scalar('Loss/train', train_loss, epoch)
    writer.add_scalar('Loss/validation', val_loss, epoch)
    writer.add_scalar('Accuracy/validation', val_accuracy, epoch)
    
    # Log model parameters as histograms
    for name, param in model.named_parameters():
        writer.add_histogram(name, param, epoch)
    
    # Log sample predictions (for image models)
    if epoch % 5 == 0:
        writer.add_images('predictions', sample_predictions(model), epoch)

# Close the writer
writer.close()
```

Sources: [chapter4/4.2.2-tensorboardx.ipynb:176-201](), [chapter4/4.2.2-tensorboardx.ipynb:284-326]()

## GPU Utilization Monitoring

When training on multiple GPUs, it's important to monitor resource utilization to ensure efficient use of hardware.

```mermaid
flowchart TB
    MultiGPU["Multi-GPU Training"] --> LoadBalancing["Load Balancing"]
    MultiGPU --> Monitoring["Resource Monitoring"]
    
    LoadBalancing --> DataParallel["torch.nn.DataParallel"]
    LoadBalancing --> DistributedParallel["DistributedDataParallel"]
    
    Monitoring --> TensorboardMon["TensorBoard Monitoring"]
    Monitoring --> VisdomMon["Visdom Monitoring"]
    Monitoring --> ExternalTools["External Tools\n(nvidia-smi, gpustat)"]
    
    TensorboardMon --> GPUUtilization["GPU Utilization"]
    TensorboardMon --> MemoryUsage["Memory Usage"]
    TensorboardMon --> ThroughputMetrics["Throughput Metrics"]
```

### Monitoring GPU Metrics

When using TensorBoard to monitor multi-GPU training:

1. **Log hardware metrics**: GPU utilization, memory usage, temperature
2. **Track throughput**: Images/second, iterations/second
3. **Compare scaling efficiency**: How performance scales with additional GPUs

```python
# Simple GPU monitoring with TensorBoard
def log_gpu_stats(writer, step):
    for i in range(torch.cuda.device_count()):
        writer.add_scalar(f'GPU {i}/Memory Usage', 
                         torch.cuda.memory_allocated(i) / 1e9, step)  # GB
```

Sources: [chapter4/4.5-multiply-gpu-parallel-training.ipynb:42-280]()

## Conclusion

Visualization tools are essential for effective deep learning development. They help with:

1. **Monitoring training progress**: Tracking metrics to identify issues early
2. **Debugging models**: Visualizing model internals to pinpoint problems
3. **Understanding model behavior**: Insight into how models "see" and process data
4. **Communicating results**: Sharing visual explanations with stakeholders

By incorporating these visualization techniques into your PyTorch workflow, you can develop more robust models and gain deeper insights into their behavior.

---

# Page: Fast.ai Integration

# Fast.ai Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter4/4.2.3-cnn-visualizing.ipynb](chapter4/4.2.3-cnn-visualizing.ipynb)
- [chapter4/4.3-fastai.ipynb](chapter4/4.3-fastai.ipynb)
- [chapter4/4.5-multiply-gpu-parallel-training.ipynb](chapter4/4.5-multiply-gpu-parallel-training.ipynb)
- [chapter4/readme.md](chapter4/readme.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of integrating Fast.ai with PyTorch. Fast.ai is a high-level library built on top of PyTorch that simplifies deep learning workflows while maintaining flexibility. This page covers the architecture of Fast.ai integration, key components, setup procedures, practical usage patterns, and advanced integration techniques. For information about multi-GPU training in PyTorch, see [Multi-GPU Training](#5.1).

## Introduction to Fast.ai

Fast.ai is a deep learning library designed to make deep learning more accessible through high-level abstractions while leveraging PyTorch's powerful backend. The library implements best practices that enable practitioners to achieve state-of-the-art results with fewer lines of code and simpler workflows.

Key benefits of Fast.ai include:

- Simplified API with sensible defaults
- Built-in transfer learning capabilities
- Integrated data augmentation
- Implementation of advanced training techniques
- Comprehensive ecosystem for computer vision, NLP, tabular data, and collaborative filtering

### Fast.ai and PyTorch Relationship

```mermaid
graph TD
    subgraph "PyTorch Ecosystem"
        A["PyTorch Core"] --> B["Tensors"]
        A --> C["Autograd"]
        A --> D["nn Module"]
        A --> E["Optimizers"]
        A --> F["DataLoaders"]
    end
    
    subgraph "Fast.ai Abstractions"
        G["fastai Library"] --> H["Learner"]
        G --> I["DataBlock API"]
        G --> J["Callbacks"]
        G --> K["Metrics"]
        G --> L["Loss Functions"]
        G --> M["Pre-trained Models"]
    end
    
    G -.-> A
    H -.-> D
    H -.-> E
    I -.-> F
    J -.-> A
    K -.-> A
    L -.-> D
    M -.-> D
```

Sources: chapter4/readme.md

## Fast.ai Architecture

Fast.ai provides several layers of abstraction over PyTorch's core functionality while allowing direct access to the underlying PyTorch components when needed. This architecture enables rapid prototyping and experimentation while maintaining the flexibility to customize any part of the pipeline.

### Key Components

```mermaid
flowchart TD
    A["DataBlock API"] --> B["DataLoaders"]
    B --> C["Learner"]
    C --> D["Training Methods"]
    
    subgraph "Data Processing"
        A --> A1["Transforms"]
        A --> A2["Item/Block Functions"]
        A --> A3["Data Augmentation"]
    end
    
    subgraph "Model Building"
        C --> C1["Architecture"]
        C --> C2["Loss Function"]
        C --> C3["Metrics"]
        C --> C4["Optimizer"]
    end
    
    subgraph "Training Process"
        D --> D1["fit/fit_one_cycle"]
        D --> D2["Learning Rate Finder"]
        D --> D3["Callback System"]
    end
    
    E["PyTorch Foundation"] -.-> A
    E -.-> B
    E -.-> C
    E -.-> D
```

Sources: chapter4/readme.md

## Setting Up Fast.ai with PyTorch

### Installation

Fast.ai can be installed via pip or conda. The library automatically installs the appropriate version of PyTorch as a dependency.

```
pip install fastai
```

or 

```
conda install -c fastai fastai
```

### Importing Fast.ai

Fast.ai provides a convenient import system where commonly used components can be imported directly from the fastai.vision.all module for computer vision tasks:

```python
from fastai.vision.all import *
```

Similar import patterns exist for other data domains:

```python
from fastai.text.all import *       # For NLP tasks
from fastai.tabular.all import *    # For tabular data
from fastai.collab import *         # For collaborative filtering
```

Sources: chapter4/readme.md

## Fast.ai Data API

One of Fast.ai's key strengths is its data handling system. The DataBlock API provides a flexible, declarative way to define data preprocessing pipelines.

### DataBlock API Workflow

```mermaid
flowchart LR
    A["DataBlock Definition"] --> B["get_items()"]
    B --> C["Splitter"]
    C --> D["Item Transforms"]
    D --> E["Block Functions"]
    E --> F["Batch Transforms"]
    F --> G["DataLoaders"]
    
    subgraph "PyTorch Integration"
        G --> H["PyTorch DataLoader"]
        H --> I["Training Loop"]
    end
```

Sources: chapter4/readme.md

### Example Data Processing Workflow

The DataBlock API allows you to define how data should be loaded, split, and processed in a declarative way:

```python
dblock = DataBlock(
    blocks=(ImageBlock, CategoryBlock),
    get_items=get_image_files,
    splitter=RandomSplitter(),
    get_y=parent_label,
    item_tfms=Resize(128),
    batch_tfms=aug_transforms()
)

dls = dblock.dataloaders(path)
```

This creates a PyTorch-compatible DataLoader with all the necessary transformations applied.

## The Learner API

The Learner is Fast.ai's central class that brings together data, model, and training methods.

### Learner Components

```mermaid
flowchart TD
    A["Learner"] --> B["DataLoaders"]
    A --> C["Model"]
    A --> D["Loss Function"]
    A --> E["Optimizer"]
    A --> F["Metrics"]
    A --> G["Callbacks"]
    
    C -.-> C1["PyTorch nn.Module"]
    D -.-> D1["PyTorch Loss"]
    E -.-> E1["PyTorch Optimizer"]
    G -.-> G1["Training Events"]
    
    H["fit/fit_one_cycle"] --> A
    I["Learning Rate Finder"] --> A
    J["Model Interpretation"] --> A
```

Sources: chapter4/readme.md

### Creating a Learner

```python
learn = vision_learner(dls, resnet34, metrics=error_rate)
```

This creates a Learner with:
- A data loader (dls)
- A pre-trained model architecture (resnet34)
- Evaluation metrics (error_rate)

The Learner handles all the PyTorch details such as moving tensors to the appropriate device, calculating gradients, and updating parameters.

## Training Models with Fast.ai

Fast.ai provides simplified training methods that implement best practices by default.

### Training Methods Comparison

| Method | Description | Key Features |
|--------|-------------|-------------|
| `learn.fit(n_epochs)` | Basic training loop | Simple training for n epochs |
| `learn.fit_one_cycle(n_epochs)` | Implements 1cycle policy | Learning rate scheduling, momentum scheduling |
| `learn.fine_tune(n_epochs)` | Transfer learning | Freezes early layers, trains head, unfreezes and trains all layers |

### The Callbacks System

Fast.ai's callback system allows you to inject custom logic at various points in the training process, similar to PyTorch's hooks but with a more structured approach.

```mermaid
flowchart TD
    A["Training Loop"] --> B["begin_fit"]
    B --> C["begin_epoch"]
    C --> D["begin_batch"]
    D --> E["after_pred"]
    E --> F["after_loss"]
    F --> G["after_backward"]
    G --> H["after_step"]
    H --> I["after_batch"]
    I --> J{{"More Batches?"}}
    J -->|Yes| D
    J -->|No| K["after_epoch"]
    K --> L{{"More Epochs?"}}
    L -->|Yes| C
    L -->|No| M["after_fit"]
    
    subgraph "Custom Callbacks"
        CB1["SaveModelCallback"]
        CB2["CSVLogger"]
        CB3["EarlyStoppingCallback"]
        CB4["Custom Callback"]
    end
    
    CB1 -.-> A
    CB2 -.-> A
    CB3 -.-> A
    CB4 -.-> A
```

Sources: chapter4/readme.md

## Fast.ai and Multi-GPU Training

Fast.ai leverages PyTorch's distributed training capabilities to provide seamless multi-GPU training. When using multiple GPUs, Fast.ai automatically handles data distribution and gradient synchronization.

```python
learn = vision_learner(dls, resnet50, metrics=error_rate).to_fp16()
learn.to_distributed(rank)  # For distributed training
```

The `to_distributed` method configures the Learner for distributed training, while `to_fp16()` enables mixed precision training to optimize GPU memory usage.

Sources: chapter4/4.5-multiply-gpu-parallel-training.ipynb

## Customizing and Extending Fast.ai

Despite its high-level API, Fast.ai allows deep customization by providing access to the underlying PyTorch components.

### Customization Points

```mermaid
flowchart TD
    A["Fast.ai Learner"] --> B["Custom Model"]
    A --> C["Custom Loss"]
    A --> D["Custom Optimizer"]
    A --> E["Custom Callbacks"]
    A --> F["Custom Data Pipeline"]
    
    B -.-> B1["PyTorch nn.Module"]
    C -.-> C1["PyTorch Loss Function"]
    D -.-> D1["PyTorch Optimizer"]
    E -.-> E1["Training Events"]
    F -.-> F1["PyTorch DataLoader"]
    
    G["Low-level PyTorch Code"] -.-> A
```

Sources: chapter4/readme.md

### Accessing PyTorch Layer

Fast.ai models are PyTorch models, so you can access and modify the layers directly:

```python
# Access the PyTorch model
pytorch_model = learn.model

# Access specific layers
first_layer = pytorch_model[0]
last_layer = pytorch_model[-1]

# Modify network architecture
learn.model[0] = nn.Conv2d(3, 64, kernel_size=7, stride=2, padding=3, bias=False)
```

## Fast.ai vs. Pure PyTorch: Comparison

### Code Length Comparison

| Task | Pure PyTorch | Fast.ai |
|------|-------------|---------|
| Data loading and augmentation | 20-30 lines | 3-5 lines |
| Model training loop | 15-25 lines | 1-2 lines |
| Learning rate finding | 30-40 lines | 1 line |
| Transfer learning | 25-35 lines | 1 line |
| Mixed precision training | 15-20 lines | 1 line |

### Feature Comparison

| Feature | PyTorch | Fast.ai |
|---------|---------|---------|
| Low-level control | ✅ | ✅ (via PyTorch access) |
| Built-in best practices | ❌ | ✅ |
| One-line transfer learning | ❌ | ✅ |
| Automatic learning rate finding | ❌ | ✅ |
| Integrated experiment tracking | ❌ | ✅ |
| Mixed precision training | ✅ (manual setup) | ✅ (one line) |
| Multi-GPU support | ✅ (complex setup) | ✅ (simplified) |

Sources: chapter4/readme.md, chapter4/4.5-multiply-gpu-parallel-training.ipynb

## Conclusion

Fast.ai provides a powerful abstraction layer over PyTorch that simplifies common deep learning workflows while maintaining access to PyTorch's flexibility. This integration allows practitioners to rapidly prototype models, implement best practices automatically, and still customize their implementations when needed.

The library is particularly valuable for:
- Quickly implementing and training state-of-the-art models
- Applying transfer learning with minimal code
- Implementing complex data augmentation pipelines
- Employing advanced training techniques like learning rate scheduling
- Simplifying multi-GPU training

For most use cases, Fast.ai can significantly reduce development time while maintaining model performance and allowing deep customization when necessary.

---

# Page: PyTorch on Raspberry Pi

# PyTorch on Raspberry Pi

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl](pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl)
- [pi/pi_aarch64/torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl](pi/pi_aarch64/torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl)
- [pi/pi_armv7l/torch-1.4.0a0+7963631-cp36-cp36m-linux_armv7l.whl](pi/pi_armv7l/torch-1.4.0a0+7963631-cp36-cp36m-linux_armv7l.whl)
- [pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl](pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl)
- [pi/readme.md](pi/readme.md)

</details>



## Purpose and Scope

This document provides technical instructions for running PyTorch on Raspberry Pi devices. It covers installation methods (pre-built wheels and compilation from source), architecture-specific considerations, and performance optimization techniques. The primary focus is on inference workloads, as Raspberry Pi's limited computational resources make it more suitable for model deployment rather than training. For information about multi-GPU training, see [Multi-GPU Training](#5.1).

## Raspberry Pi Compatibility and Architecture

PyTorch can run on various Raspberry Pi models with different ARM architectures:

```mermaid
flowchart TD
    A["PyTorch on Raspberry Pi"]
    A --> B["Hardware Support"]
    A --> C["Software Stack"]
    
    B --> D["ARMv7 (32-bit)"]
    B --> E["AArch64 (64-bit)"]
    
    D --> |"Models"| F["Raspberry Pi 3/4 running 32-bit OS"]
    E --> |"Models"| G["Raspberry Pi 3/4 running 64-bit OS"]
    
    C --> H["PyTorch Core Library"]
    C --> I["torchvision"]
    C --> J["Dependencies"]
    
    J --> K["OpenBLAS"]
    J --> L["Python 3.6/3.7"]
```

**Hardware performance varies by model:**
- **Raspberry Pi 3**: Quad-core 1.2GHz ARM Cortex-A53, suitable for basic inference
- **Raspberry Pi 4**: Quad-core 1.5GHz ARM Cortex-A72, 2-4x performance improvement over Pi 3

Sources: [pi/readme.md:12-14]()

## Installation Options

There are two approaches to installing PyTorch on Raspberry Pi:

### 1. Using Pre-built Wheel Files

Pre-built wheel files eliminate compile time but are specific to Python version and architecture. First determine your architecture:

```bash
uname -m  # Returns armv7l (32-bit) or aarch64 (64-bit)
python --version  # Check Python version
```

Examples of available wheel files:

| Architecture | Python Version | PyTorch Wheel | torchvision Wheel |
|--------------|----------------|---------------|-------------------|
| AArch64 (64-bit) | Python 3.7 | torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl | torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl |
| ARMv7 (32-bit) | Python 3.6 | torch-1.4.0a0+7963631-cp36-cp36m-linux_armv7l.whl | torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl |

Installation:
```bash
pip install torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl
pip install torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl
```

Sources: [pi/readme.md:94-101](), [pi/pi_aarch64/torch-1.6.0a0+b31f58d-cp37-cp37m-linux_aarch64.whl](), [pi/pi_armv7l/torchvision-0.6.0a0+bb5af1d-cp36-cp36m-linux_armv7l.whl](), [pi/pi_aarch64/torchvision-0.7.0a0+78ed10c-cp37-cp37m-linux_aarch64.whl]()

### 2. Building from Source

Building from source provides the latest features but requires significant time (2.5+ hours on Pi 4, 5+ hours on Pi 3).

```mermaid
flowchart LR
    A["Start Build Process"] --> B["Install Dependencies"]
    B --> C["Clone & Configure PyTorch"]
    C --> D["Compile PyTorch"]
    D --> E["Create Wheel/Install"]
    E --> F["Build torchvision"]
    
    subgraph "PyTorch Configuration"
        G["NO_CUDA=1"] 
        H["NO_DISTRIBUTED=1"]
        I["NO_MKLDNN=1"]
        J["MAX_JOBS=cores"]
    end
    
    C --> G
    C --> H
    C --> I
    C --> J
    
    subgraph "Build Time Estimates"
        K["Pi 3: ~5 hours"]
        L["Pi 4: ~2.5 hours"]
    end
    
    D --> K
    D --> L
```

#### System Prerequisites

1. Install system dependencies:
```bash
sudo apt install libopenblas-dev libblas-dev m4 cmake cython
pip install numpy pyyaml cython
```

2. For Conda users, install Berryconda (ARM-compatible distribution):
```bash
# Follow installation at https://github.com/jjhelmus/berryconda
```

Sources: [pi/readme.md:15-26]()

#### Compiling PyTorch

1. Clone repository:
```bash
git clone --recursive https://github.com/pytorch/pytorch
cd pytorch
git checkout v1.4  # Specific version tag
git submodule sync
git submodule update --init --recursive
git submodule update --remote third_party/protobuf
```

2. Configure build environment:
```bash
export NO_CUDA=1          # Disable CUDA (not supported on RPi)
export NO_DISTRIBUTED=1   # Disable distributed training
export NO_MKLDNN=1        # Disable Intel MKL-DNN optimizations
export MAX_JOBS=4         # Use 4 for Pi 4, 1 for Pi 3
```

3. Build and install:
```bash
# Local installation
python setup.py install

# Or create wheel file (available in dist/ directory)
python setup.py bdist_wheel
```

Sources: [pi/readme.md:30-61]()

#### Compiling torchvision

1. Install dependencies:
```bash
sudo apt-get install libjpeg-dev libavcodec-dev libavformat-dev libswscale-dev
pip install pillow
```

2. Build torchvision:
```bash
git clone https://github.com/pytorch/vision.git
cd vision
git checkout v0.5  # For compatibility with PyTorch 1.4
python setup.py install  # Or bdist_wheel to create wheel
```

Sources: [pi/readme.md:63-90]()

## Performance Optimization

Given the computational constraints of Raspberry Pi hardware, consider these optimization techniques:

1. **Model Quantization**: Convert models from 32-bit to 8-bit precision
2. **Pruning**: Remove unnecessary connections in neural networks
3. **Knowledge Distillation**: Train smaller "student" models that approximate larger ones
4. **Memory Considerations**:
   - Use small batch sizes (typically 1)
   - Minimize tensor allocation/deallocation
   - Prefer inference-only mode (`torch.no_grad()` and `model.eval()`)

## Use Cases and Applications

```mermaid
flowchart TD
    A["PyTorch on Raspberry Pi"] --> B["Computer Vision"]
    A --> C["Sensor Data Analysis"]
    A --> D["NLP Applications"]
    
    B --> B1["Object Detection"]
    B --> B2["Image Classification"]
    B --> B3["Video Analysis"]
    
    B1 --> B1a["Pi Camera Integration"]
    B2 --> B2a["Transfer Learning with MobileNet"]
    
    C --> C1["Time Series Analysis"]
    C --> C2["Anomaly Detection"]
    
    D --> D1["Simple Text Classification"]
    D --> D2["Lightweight NLP Tasks"]
    
    subgraph "Hardware Interfaces"
        E["Pi Camera Module"]
        F["GPIO Sensors"]
        G["Microphones"]
    end
    
    B1a --> E
    C1 --> F
    D1 --> G
```

These applications typically interact with:
- Pi Camera for computer vision tasks
- GPIO pins for sensor data collection
- Network interfaces for remote inference

## Memory and Storage Requirements

| Model Type | Minimum RAM | Recommended RAM | Storage |
|------------|-------------|-----------------|---------|
| Simple CNN | 1GB | 2GB | 250MB |
| MobileNet | 2GB | 4GB | 500MB |
| ResNet (pruned) | 4GB | 8GB | 750MB+ |

The PyTorch core library and dependencies consume approximately:
- PyTorch core: ~170MB
- torchvision: ~50MB
- Model storage: varies by architecture

## Troubleshooting Common Issues

1. **Memory Errors**: 
   - Enable swap space: `sudo dphys-swapfile swapoff && sudo nano /etc/dphys-swapfile` (set CONF_SWAPSIZE=2048) followed by `sudo dphys-swapfile setup && sudo dphys-swapfile swapon`
   - Use smaller batch sizes or simpler models

2. **Compilation Issues**:
   - Ensure `protobuf.h` is available: `git submodule update --remote third_party/protobuf`
   - For Pillow build failures: ensure libjpeg-dev is installed

3. **Missing Dependencies**:
   - Runtime errors about missing libraries typically require installing the appropriate development packages
   - Use `ldd` to identify missing shared libraries

Sources: [pi/readme.md:40-61]()

## Conclusion

PyTorch on Raspberry Pi enables edge ML deployment for applications requiring privacy, low latency, or offline operation. While resource constraints limit model size and complexity, careful optimization makes many applications viable. The Raspberry Pi 4 with 4GB+ RAM offers the best performance for PyTorch inference workloads.

---

# Page: PyTorch Evolution

# PyTorch Evolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-changelog.md](pytorch-changelog.md)
- [torchaudio/intro.ipynb](torchaudio/intro.ipynb)
- [torchaudio/winxp.wav](torchaudio/winxp.wav)

</details>



## Purpose and Scope

This document tracks the development of PyTorch across versions and provides insight into the evolution of its ecosystem components. It covers major version releases from 0.4 to 1.11, highlighting key features, API changes, and stability improvements. For information about specific PyTorch components like TorchAudio, see [TorchAudio Introduction](#6.2).

Sources: [pytorch-changelog.md:1-3]()

## Version Timeline Overview

PyTorch has evolved significantly since its initial releases, transforming from an experimental deep learning framework to a mature, production-ready platform with a rich ecosystem of tools and libraries. The timeline below highlights major releases and their release dates.

```mermaid
timeline
    title "PyTorch Version Release Timeline"
    section Early Releases
        0.4 : April 2018 : "Windows Support, Tensor/Variable Merge"
    section 1.x Releases
        1.0 : December 2018 : "Stable Release, JIT Compiler, Torch Hub"
        1.1 : May 2019 : "TensorBoard Support"
        1.2 : August 2019 : "nn.Transformer, Domain APIs"
        1.3 : October 2019 : "Named Tensors, Mobile Support"
        1.4 : January 2020 : "RPC Framework (Experimental)"
        1.5 : April 2020 : "C++ Frontend API (Stable)"
        1.6 : July 2020 : "Automatic Mixed Precision (AMP)"
        1.7 : October 2020 : "CUDA 11 Support, FFT Operations"
        1.8 : March 2021 : "AMD GPU Support (Beta), Complex Autograd"
        1.9 : June 2021 : "torch.linalg (Stable), PyTorch Profiler"
        1.10 : October 2021 : "Label Smoothing, torch.fx (Stable)"
        1.11 : March 2022 : "TorchData, functorch (Beta)"
```

Sources: [pytorch-changelog.md:1-147]()

## Feature Evolution Matrix

The table below shows when key features were introduced and when they transitioned from experimental to stable status.

| Feature | Introduced in | Stable in | Notes |
|---------|---------------|-----------|-------|
| Windows Support | 0.4 | 0.4 | Added in April 2018 |
| JIT Compiler | 1.0 | 1.0 | Core component for model optimization |
| Distributed Training | 1.0 | 1.0 | Distributed DataParallel package |
| TensorBoard Integration | 1.1 | 1.1 | Integration with visualization tool |
| Domain APIs | 1.2 | 1.2 | torchvision, torchtext, torchaudio |
| nn.Transformer | 1.2 | 1.2 | Implementation of the Transformer architecture |
| Named Tensors | 1.3 | - | Experimental feature for tensor dimension naming |
| Mobile Support | 1.3 | 1.7 | iOS and Android deployment capabilities |
| RPC Framework | 1.4 | 1.5 | Distributed model parallel training |
| C++ Frontend | 1.0 | 1.5 | C++ API for PyTorch |
| Automatic Mixed Precision | 1.6 | 1.6 | Native AMP support without external libraries |
| Memory Profiler | 1.6 | - | torch.autograd.profiler for memory analysis |
| torch.fft | 1.7 | 1.8 | Fast Fourier Transform operations |
| AMD GPU Support | 1.8 | - | Support for AMD GPUs (Beta) |
| Complex Autograd | 1.8 | 1.9 | Automatic differentiation for complex numbers |
| torch.linalg | 1.8 | 1.9 | Linear algebra operations |
| torch.fx | 1.8 | 1.10 | Python code transformation capabilities |
| PyTorch Profiler | 1.9 | - | Performance profiling tool |
| Label Smoothing | 1.10 | 1.10 | Added to CrossEntropyLoss |
| TorchData | 1.11 | - | Data loading library |
| functorch | 1.11 | - | Composable function transformations |

Sources: [pytorch-changelog.md:4-146]()

## API Stability Evolution

PyTorch has formalized its approach to feature stability starting from version 1.6, categorizing features into three tiers:

```mermaid
flowchart TD
    subgraph "PyTorch Feature Stability Classification"
        P["Prototype"] -->|"Graduation"| B
        B["Beta"] -->|"Graduation"| S
        S["Stable"]
    end

    subgraph "Characteristics"
        P1["Prototype Features:
        - Experimental
        - May change significantly
        - Not recommended for production"]
        
        B1["Beta Features:
        - API mostly stable
        - Performance improvements ongoing
        - Limited production use"]
        
        S1["Stable Features:
        - API fully stable
        - Production-ready
        - Backward compatibility guaranteed"]
    end

    P --- P1
    B --- B1
    S --- S1
```

Before version 1.6, features were generally introduced without explicit stability guarantees. Starting with 1.6, PyTorch began explicitly classifying new features, providing clearer expectations for users.

Sources: [pytorch-changelog.md:83-87]()

## Ecosystem Components Evolution

The PyTorch ecosystem has expanded significantly over time, with specialized libraries for different domains:

```mermaid
graph TD
    subgraph "PyTorch Ecosystem Evolution"
        PyT["PyTorch Core"] --> TV["TorchVision"]
        PyT --> TT["TorchText"]
        PyT --> TA["TorchAudio"]
        PyT --> TD["TorchData"]
        PyT --> FT["functorch"]
        
        TV --> TVMod["Computer Vision Models"]
        TT --> TTMod["NLP Processing"]
        TA --> TAMod["Audio Processing"]
        TD --> TDFeat["Data Loading Pipeline"]
        FT --> FTFeat["Functional Transformations"]
    end
    
    subgraph "Version Introduction"
        TV1["TorchVision: Pre-1.0"]
        TT1["TorchText: Pre-1.0"]
        TA1["TorchAudio: ~1.2 (Formalized)"]
        TD1["TorchData: 1.11"]
        FT1["functorch: 1.11 (Beta)"]
    end
    
    TV --- TV1
    TT --- TT1
    TA --- TA1
    TD --- TD1
    FT --- FT1
```

### TorchAudio Evolution

TorchAudio has become a key component of the PyTorch ecosystem, extending PyTorch's capabilities to audio processing:

```mermaid
graph TD
    subgraph "TorchAudio Components"
        TA["TorchAudio"] --> TAI["Audio I/O"]
        TA --> TAT["Audio Transforms"]
        TA --> TAD["Datasets"]
        TA --> TAM["Models"]
        
        TAI --> Sox["SoX Integration"]
        TAT --> Spec["Spectrogram"]
        TAT --> Mel["MelScale/MelSpectrogram"]
        TAT --> MFCC["MFCC"]
        TAT --> Resample["Resample"]
        
        TAM --> W2V["Wav2Vec 2.0"]
    end
    
    subgraph "Key Developments"
        TA0["0.9.0 (2021): Non-Python Deployment"]
        TA1["0.10.2+: Mobile Support (iOS/Android)"]
    end
    
    TA --- TA0
    TA --- TA1
```

Sources: [torchaudio/intro.ipynb:19-55]()

## CUDA Support Evolution

PyTorch's GPU support has evolved significantly across versions:

```mermaid
flowchart LR
    subgraph "CUDA Support Evolution"
        C8["CUDA 8.0"] -->|"Until 1.0"| C9["CUDA 9.x"]
        C9 -->|"Until 1.7"| C10["CUDA 10.x"]
        C10 --> C11["CUDA 11.x"]
    end
    
    subgraph "GPU Features"
        AMP["Automatic Mixed Precision (1.6)"]
        A100["Native TF32 Support for A100 (1.7)"]
        AMD["AMD GPU Support (1.8, Beta)"]
        DDP["DistributedDataParallel"]
        ZRO["ZeroRedundancyOptimizer (1.10, Stable)"]
    end
    
    C11 --- AMP
    C11 --- A100
    AMD
    DDP
    ZRO
```

Sources: [pytorch-changelog.md:62-70](), [pytorch-changelog.md:132-133](), [pytorch-changelog.md:45-46](), [pytorch-changelog.md:23-26]()

## Platform Support Expansion

PyTorch has expanded its platform support over time:

| Version | Platform Addition | Status |
|---------|-------------------|--------|
| 0.4 | Windows | Stable |
| 1.3 | Mobile (iOS/Android) | Experimental |
| 1.4 | Java Bindings | Experimental (Linux only) |
| 1.5 | Dropped Python 2 Support | - |
| 1.6 | Dropped Python 3.5 Support | - |
| 1.7 | PyTorch Mobile Improvements | Binary packages for iOS/Android |
| 1.9 | TorchVision on iOS/Android | Stable |
| 1.10 | Android NNAPI | Experimental |
| 1.11 | Python 3.10 Support | Stable |
| 1.8+ | TPU Support (Google Cloud) | Experimental/Improving |

Sources: [pytorch-changelog.md:104-105](), [pytorch-changelog.md:96-97](), [pytorch-changelog.md:70-71](), [pytorch-changelog.md:34-35](), [pytorch-changelog.md:9]()

## Feature Deprecation and Replacement

As PyTorch evolves, some APIs are deprecated and replaced:

| Version | Deprecated Feature | Replacement |
|---------|-------------------|-------------|
| 0.4 | Variable | Merged with Tensor |
| 1.9 | torch.norm | torch.linalg.norm |
| Various | Custom implementation of label smoothing | Built-in CrossEntropyLoss parameter |

Sources: [pytorch-changelog.md:151-152](), [pytorch-changelog.md:31-32](), [pytorch-changelog.md:13-17]()

## Development Workflow Evolution

The PyTorch development workflow has evolved alongside the framework itself:

```mermaid
graph TD
    subgraph "Pre-1.0 Workflow"
        E0["Experimental Focus"]
        R0["Rapid Iteration"]
        A0["Academic Users"]
        C0["API Changes Common"]
    end
    
    subgraph "1.0-1.5 Workflow"
        S1["Stability Focus"]
        P1["Production Adoption"]
        E1["Ecosystem Expansion"]
        D1["Distributed Training"]
    end
    
    subgraph "1.6+ Workflow"
        F2["Formalized Stability Tiers"]
        H2["Hardware Acceleration"]
        M2["Mobile Deployment"]
        O2["Optimization Tools"]
        C2["Cloud Integration"]
    end
    
    E0 --> S1
    R0 --> S1
    A0 --> P1
    C0 --> S1
    
    S1 --> F2
    P1 --> O2
    E1 --> H2
    D1 --> C2
```

Sources: [pytorch-changelog.md:83-87](), [pytorch-changelog.md:77-78](), [pytorch-changelog.md:116-117]()

## Performance Optimization Evolution

PyTorch has added numerous performance optimization features over time:

| Version | Performance Feature | Description |
|---------|---------------------|-------------|
| 1.0 | JIT Compiler | Just-in-time compilation for optimization |
| 1.0 | Distributed DataParallel | Efficient multi-GPU training |
| 1.6 | Automatic Mixed Precision | Training with mixed FP16/FP32 |
| 1.7 | TF32 Support | Native tensor format for NVIDIA A100 |
| 1.8 | Pipeline Parallelism | Pipeline parallelism for large models |
| 1.10 | ZeroRedundancyOptimizer | Memory-efficient optimizer for distributed training |

Sources: [pytorch-changelog.md:138-140](), [pytorch-changelog.md:144-145](), [pytorch-changelog.md:77-78](), [pytorch-changelog.md:68-69](), [pytorch-changelog.md:57-58](), [pytorch-changelog.md:25-26]()

## Visualization Tools Evolution

Visualization capabilities have been enhanced over time:

| Version | Visualization Feature | Description |
|---------|------------------------|-------------|
| 1.1 | TensorBoard Support | Integration with TensorBoard |
| 1.6 | Memory Profiler | torch.autograd.profiler memory analysis |
| 1.9 | PyTorch Profiler | Profiling with Kineto, TensorBoard visualization |

Sources: [pytorch-changelog.md:130-131](), [pytorch-changelog.md:80-81](), [pytorch-changelog.md:36-37]()

## Summary

PyTorch has evolved from an experimental deep learning framework to a comprehensive ecosystem for machine learning development, deployment, and optimization. Key trends in its evolution include:

1. Increased stability and production readiness
2. Expansion to multiple platforms (mobile, edge, cloud)
3. Integration with hardware acceleration technologies
4. Development of domain-specific libraries
5. Performance optimization capabilities
6. Formalization of feature stability guarantees

This evolution reflects PyTorch's commitment to serving both research and production use cases while maintaining the flexibility and usability that made it popular.

Sources: [pytorch-changelog.md:1-147]()

---

# Page: Version History and Changelog

# Version History and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-changelog.md](pytorch-changelog.md)
- [torchaudio/intro.ipynb](torchaudio/intro.ipynb)
- [torchaudio/winxp.wav](torchaudio/winxp.wav)

</details>



This page documents the evolution of PyTorch across its major releases, highlighting significant features, improvements, and changes in each version. It serves as a historical reference for understanding how PyTorch has developed over time and when specific capabilities were introduced. For information about specific PyTorch libraries like TorchAudio, see [TorchAudio Introduction](#6.2).

## Feature Stability Categories

Starting with PyTorch 1.6 (July 2020), features are categorized into three stability levels to help users understand their maturity:

```mermaid
flowchart TD
    A["PyTorch Feature Categories"] --> B["Stable"]
    A --> C["Beta"]
    A --> D["Prototype"]
    
    B --> B1["Production-ready features"]
    B --> B2["Long-term API stability"]
    B --> B3["Thoroughly tested"]
    
    C --> C1["Functionally complete"]
    C --> C2["May undergo API changes"]
    C --> C3["Not recommended for production"]
    
    D --> D1["Experimental features"]
    D --> D2["Under active development"]
    D --> D3["APIs likely to change significantly"]
```

Sources: [pytorch-changelog.md:75-87]()

## Timeline of Major Releases

```mermaid
timeline
    title "PyTorch Version Release Timeline"
    section Pre-1.0
        April 2018 : "Version 0.4" : "Windows support, Tensor/Variable merged"
    section 1.x Series
        December 2018 : "Version 1.0" : "JIT compiler, Torch Hub, Distributed training"
        May 2019 : "Version 1.1" : "TensorBoard support"
        August 2019 : "Version 1.2" : "nn.Transformer, Domain APIs"
        October 2019 : "Version 1.3" : "Named tensors, Mobile support"
        January 2020 : "Version 1.4" : "Distributed RPC, Java bindings"
        April 2020 : "Version 1.5" : "C++ frontend (stable)"
        July 2020 : "Version 1.6" : "Automatic mixed precision, Feature stability categories"
        October 2020 : "Version 1.7" : "CUDA 11 support, FFT operations"
        March 2021 : "Version 1.8" : "Complex autograd, AMD GPU support (beta)"
        June 2021 : "Version 1.9" : "Complex autograd (stable), Profiler (beta)"
        October 2021 : "Version 1.10" : "Label smoothing in CrossEntropyLoss, torch.fx (stable)"
        March 2022 : "Version 1.11" : "TorchData, functorch (beta)"
```

Sources: [pytorch-changelog.md]()

## Detailed Version History

### Version 0.4 (April 2018)

Key features:
- Windows system support added
- Tensor/Variable merged (eliminated separate Variable wrapper)

This release was significant for expanding platform support to Windows and simplifying the API by merging Tensor and Variable concepts.

Sources: [pytorch-changelog.md:147-152]()

### Version 1.0 (December 2018)

Key features:
- Torch Hub: Repository of pre-trained models
- JIT compiler for TorchScript
- C++ frontend (experimental)
- New distributed training infrastructure:
  - `torch.distributed`
  - `torch.nn.parallel.DistributedDataParallel`

This milestone release marked PyTorch's transition to a production-ready framework with improved deployment capabilities via TorchScript.

Sources: [pytorch-changelog.md:136-145]()

### Version 1.1 (May 2019)

Key features:
- TensorBoard integration: `from torch.utils.tensorboard import SummaryWriter`
- Dropped support for CUDA 8.0
- TorchVision 0.3

The TensorBoard integration greatly improved training visualization capabilities natively within PyTorch.

Sources: [pytorch-changelog.md:128-135]()

### Version 1.2 (August 2019)

Key features:
- Standard `nn.Transformer` module
- Support for CUDA 9.2+
- TorchVision 0.4
- Domain APIs: torchvision, torchtext, and torchaudio

This release formalized the transformer architecture implementation, which was becoming critical for NLP tasks.

Sources: [pytorch-changelog.md:118-126]()

### Version 1.3 (October 2019)

Key features:
- Named tensors (experimental)
- Quantization support: 8-bit model quantization
- Google Cloud TPU support
- PyTorch Mobile: iOS and Android deployment path

Mobile deployment capabilities marked an important expansion of PyTorch's use cases to edge devices.

Sources: [pytorch-changelog.md:108-116]()

### Version 1.4 (January 2020)

Key features:
- Learning rate scheduler chaining
- Java bindings (experimental)
- Distributed model parallel training via RPC (experimental)

The Java bindings enabled integration with Java-based production environments.

Sources: [pytorch-changelog.md:100-106]()

### Version 1.5 (April 2020)

Key features:
- C++ frontend API (stable)
- Distributed RPC framework API (stable)
- Dropped support for Python 2
- TorchVision 0.6

This release stabilized several previously experimental features for production use.

Sources: [pytorch-changelog.md:90-98]()

### Version 1.6 (July 2020)

Key features:
- Official Automatic Mixed Precision (AMP) training with `torch.amp`
- Memory profiler: `torch.autograd.profiler` (beta)
- Dropped support for Python 3.5
- TorchVision 0.7
- TorchAudio 0.6
- Introduction of feature stability categories (Stable, Beta, Prototype)

Native mixed precision training support eliminated the need for external solutions like NVIDIA's Apex.

Sources: [pytorch-changelog.md:75-87]()

### Version 1.7 (October 2020)

Key features:
- Support for CUDA 11
- NumPy-compatible FFT operations via `torch.fft` (beta)
- Windows distributed training support (prototype)
- Native TF32 format support for NVIDIA A100 GPUs
- PyTorch Mobile with binary packages for iOS and Android
- TorchVision 0.8

This release enhanced hardware acceleration support and cross-platform capabilities.

Sources: [pytorch-changelog.md:61-73]()

### Version 1.8 (March 2021)

Key features:
- AMD GPU support (beta)
- Complex autograd (beta)
- Improved NCCL stability
- `torch.fft` (stable)
- New `torch.linalg` module for linear algebra operations (beta)
- `torch.fx` for Python code transformation (beta)
- Pipeline parallelism (beta)

The addition of AMD GPU support began expanding hardware options beyond NVIDIA GPUs.

Sources: [pytorch-changelog.md:44-59]()

### Version 1.9 (June 2021)

Key features:
- `torch.linalg` and Complex Autograd (stable)
- `torch.norm` deprecated in favor of `torch.linalg.norm`
- TorchVision for iOS/Android
- PyTorch Profiler with Kineto for GPU analysis (beta)
- TorchVision 0.10: New SSD and SSDLite models
- TorchAudio 0.9.0: Deployable wav2vec 2.0 models
- TorchText 0.10.0: New high-performance Vocab module

This release focused on stabilizing previous beta features and expanding ecosystem libraries.

Sources: [pytorch-changelog.md:29-43]()

### Version 1.10 (October 2021)

Key features:
- Label smoothing in `nn.CrossEntropyLoss`
  ```
  torch.nn.CrossEntropyLoss(weight=None, size_average=None, 
  ignore_index=-100, reduce=None, reduction='mean', label_smoothing=0.0)
  ```
- Android NNAPI support (beta)
- `torch.fx` (stable)
- `torch.special` and nn.Module parameterization (stable)
- Distributed training tools becoming stable:
  - Remote Module
  - DDP Communication Hook
  - ZeroRedundancyOptimizer

The addition of label smoothing to CrossEntropyLoss eliminated the need for custom implementations of this common regularization technique.

Sources: [pytorch-changelog.md:11-27]()

### Version 1.11 (March 2022)

Key features:
- New TorchData library
- `functorch` for composable function transformations (beta)
- Support for Python 3.10

This release introduced TorchData as a new library in the PyTorch ecosystem, enhancing data loading capabilities.

Sources: [pytorch-changelog.md:3-9]()

## Feature Transition Timeline

The following table shows when key features moved between stability categories:

| Feature | Initial Introduction | Beta Release | Stable Release |
|---------|---------------------|--------------|---------------|
| C++ Frontend | 1.0 (experimental) | - | 1.5 (Apr 2020) |
| Distributed RPC | 1.4 (experimental) | - | 1.5 (Apr 2020) |
| Named Tensors | 1.3 (experimental) | - | - |
| Java Bindings | 1.4 (experimental) | - | - |
| Automatic Mixed Precision | - | 1.6 (Jul 2020) | - |
| Memory Profiler | - | 1.6 (Jul 2020) | - |
| FFT Operations | - | 1.7 (Oct 2020) | 1.8 (Mar 2021) |
| Windows Distributed Training | 1.7 (prototype) | - | - |
| AMD GPU Support | - | 1.8 (Mar 2021) | - |
| Complex Autograd | - | 1.8 (Mar 2021) | 1.9 (Jun 2021) |
| torch.linalg | - | 1.8 (Mar 2021) | 1.9 (Jun 2021) |
| torch.fx | - | 1.8 (Mar 2021) | 1.10 (Oct 2021) |
| Pipeline Parallelism | - | 1.8 (Mar 2021) | - |
| PyTorch Profiler | - | 1.9 (Jun 2021) | - |
| Android NNAPI | - | 1.10 (Oct 2021) | - |
| functorch | - | 1.11 (Mar 2022) | - |

Sources: [pytorch-changelog.md]()

## PyTorch Ecosystem Evolution

```mermaid
graph TD
    A["PyTorch Core"] --> B["TorchVision"]
    A --> C["TorchAudio"]
    A --> D["TorchText"]
    A --> E["TorchData (1.11+)"]
    A --> F["functorch (1.11+)"]
    
    B --- B1["Version Evolution:
    0.3 (PyTorch 1.1)
    0.4 (PyTorch 1.2) 
    0.6 (PyTorch 1.5)
    0.7 (PyTorch 1.6)
    0.8 (PyTorch 1.7)
    0.10 (PyTorch 1.9)"]
    
    C --- C1["Version Evolution:
    0.6 (PyTorch 1.6)
    0.9 (PyTorch 1.9)
    0.10 (PyTorch 1.10+)"]
    
    D --- D1["Version Evolution:
    0.10 (PyTorch 1.9)"]
    
    B --> B2["Computer Vision Models"]
    B --> B3["Image Transformation"]
    B --> B4["Datasets"]
    
    C --> C2["Audio Processing"]
    C --> C3["Speech Models"]
    
    D --> D2["Text Processing"]
    D --> D3["NLP Utilities"]
    
    E --> E1["Data Loading"]
    E --> E2["DataPipes"]
    
    F --> F1["Functional Transformations"]
```

Sources: [pytorch-changelog.md](), [torchaudio/intro.ipynb:1-116]()

## Platform Support Evolution

### Python Version Support

PyTorch has updated its Python requirements over time:
- Version 1.5: Dropped support for Python 2
- Version 1.6: Dropped support for Python 3.5
- Version 1.11: Added support for Python 3.10

### CUDA Version Support

- Version 1.1: Dropped support for CUDA 8.0
- Version 1.2: Support for CUDA 9.2+ required
- Version 1.7: Support for CUDA 11 added
- Version 1.7: Added native TF32 format support for NVIDIA A100

### Hardware Support Expansion

- Version 1.3: Added Google Cloud TPU support
- Version 1.8: Added AMD GPU support (beta)
- Version 1.10: Added Android NNAPI support (beta)

### Mobile Deployment

- Version 1.3: Initial PyTorch Mobile support introduced
- Version 1.7: Binary packages for iOS and Android via CocoaPods and JCenter
- Version 1.9: TorchVision and TorchAudio support for mobile platforms

Sources: [pytorch-changelog.md]()

## Technical Milestones and Improvements

```mermaid
graph TD
    A["PyTorch Technical Milestones"] --> B["API Simplification"]
    A --> C["Deployment Capabilities"]
    A --> D["Performance Optimization"]
    A --> E["Hardware Support"]
    A --> F["Ecosystem Expansion"]
    
    B --> B1["Tensor/Variable Merged (0.4)"]
    B --> B2["Named Tensors (1.3)"]
    B --> B3["torch.linalg (1.8-1.9)"]
    
    C --> C1["JIT Compiler (1.0)"]
    C --> C2["C++ Frontend (1.0-1.5)"]
    C --> C3["Mobile Support (1.3+)"]
    C --> C4["Java Bindings (1.4)"]
    
    D --> D1["Automatic Mixed Precision (1.6)"]
    D --> D2["Distributed Training (1.0+)"]
    D --> D3["ZeroRedundancyOptimizer (1.10)"]
    
    E --> E1["Windows Support (0.4)"]
    E --> E2["TPU Support (1.3)"]
    E --> E3["AMD GPU Support (1.8)"]
    
    F --> F1["Domain Libraries"]
    F --> F2["TorchData (1.11)"]
    F --> F3["functorch (1.11)"]
```

Sources: [pytorch-changelog.md]()

This version history provides a chronological view of PyTorch's evolution, focusing on the major features and improvements that have shaped the framework. The progression from an experimental deep learning library to a comprehensive ecosystem reflects PyTorch's growing maturity and adoption in both research and production environments.

---

# Page: TorchAudio Introduction

# TorchAudio Introduction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pytorch-changelog.md](pytorch-changelog.md)
- [torchaudio/intro.ipynb](torchaudio/intro.ipynb)
- [torchaudio/winxp.wav](torchaudio/winxp.wav)

</details>



This document provides an overview of TorchAudio, a PyTorch extension library designed for audio processing tasks. TorchAudio brings PyTorch's tensor-based approach to audio signal processing, enabling GPU acceleration and gradient-based optimization for audio applications. This page covers the core concepts, key features, and basic usage of TorchAudio.

## What is TorchAudio?

TorchAudio extends PyTorch's capabilities to the audio domain. Rather than being a general-purpose audio signal processing library, TorchAudio specifically focuses on integrating audio processing with PyTorch's machine learning framework. It maintains consistent design principles with PyTorch, including tensor naming conventions, dimensions, and support for GPU acceleration and autograd.

```mermaid
graph TD
    A["PyTorch Ecosystem"] --> B["Core PyTorch"]
    A --> C["Domain Libraries"]
    C --> D["TorchVision<br>Image Processing"]
    C --> E["TorchAudio<br>Audio Processing"]
    C --> F["TorchText<br>Text Processing"]
    
    B --> G["Tensor Operations"]
    B --> H["Autograd"]
    B --> I["Neural Network API"]
    
    E --> J["Audio I/O<br>via SoX"]
    E --> K["Audio Transforms"]
    E --> L["Dataset Utilities"]
    E --> M["Pre-trained Models"]
```

Sources: [pytorch-changelog.md:120-126](https://github.com/zergtant/pytorch-handbook/blob/master/pytorch-changelog.md#120126), [torchaudio/intro.ipynb:32-42](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L32-L42)

## Key Features

TorchAudio provides several key functionalities for audio processing in the PyTorch ecosystem:

1. **Audio File I/O**: Loads various audio formats (WAV, MP3, OGG, FLAC, etc.) as PyTorch tensors through SoX
2. **Audio Transformations**: Offers common audio processing operations such as spectrogram generation, Mel-scale conversion, and MFCC extraction
3. **Dataset Support**: Provides easy access to common audio datasets
4. **GPU Acceleration**: Enables processing audio on GPUs for faster computation
5. **Autograd Integration**: Allows for end-to-end training of audio features

```mermaid
graph LR
    A["Audio Files<br>(wav, mp3, ogg, etc.)"] --> B["torchaudio.load()"]
    B --> C["PyTorch Tensor"]
    C --> D["Audio Transforms"]
    D --> E["Feature Extraction"]
    E --> F["Neural Network Input"]
    
    subgraph "Audio Transforms"
        G["Spectrogram"]
        H["MelScale"]
        I["MFCC"]
        J["AmplitudeToDB"]
        K["MuLawEncoding"]
        L["Resample"]
    end
    
    D --> G
    D --> H
    D --> I
    D --> J
    D --> K
    D --> L
```

Sources: [torchaudio/intro.ipynb:47-54](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L47-L54)

## TorchAudio Architecture

TorchAudio is designed to integrate seamlessly with the PyTorch ecosystem while providing specialized functionality for audio processing. The library's architecture focuses on maintaining PyTorch's tensor-based approach while adding audio-specific operations.

```mermaid
flowchart TB
    subgraph "IO Layer"
        A["torchaudio.load()"]
        B["torchaudio.info()"]
        C["torchaudio.save()"]
    end
    
    subgraph "Transform Layer"
        D["Functional Transforms<br>torchaudio.functional.*"]
        E["Module Transforms<br>torchaudio.transforms.*"]
    end
    
    subgraph "Feature Extraction"
        F["Spectrogram"]
        G["MelSpectrogram"]
        H["MFCC"]
    end
    
    subgraph "Datasets"
        I["Common Audio Datasets"]
    end
    
    subgraph "Models"
        J["Pre-trained Models<br>wav2vec 2.0"]
    end
    
    A --> D
    B --> D
    D --> F
    D --> G
    D --> H
    E --> F
    E --> G
    E --> H
    F --> J
    G --> J
    H --> J
```

Sources: [pytorch-changelog.md:39-40](https://github.com/zergtant/pytorch-handbook/blob/master/pytorch-changelog.md#3940), [torchaudio/intro.ipynb:47-54](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L47-L54)

## Basic Usage

### Reading Audio File Information

Before loading an audio file, you can check its metadata using `torchaudio.info()`:

```python
meta = torchaudio.info('audio_file.wav')
print(meta)
# Output: AudioMetaData(sample_rate=44100, num_frames=177152, num_channels=2, bits_per_sample=16, encoding=PCM_S)
```

This provides information about:
- Sample rate (frequency in Hz)
- Number of frames (samples)
- Number of channels (1 for mono, 2 for stereo, etc.)
- Bits per sample
- Encoding format

Sources: [torchaudio/intro.ipynb:69-90](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L69-L90)

### Loading Audio Files

To load an audio file as a PyTorch tensor:

```python
waveform, sample_rate = torchaudio.load('audio_file.wav')
```

The returned waveform is a tensor with shape `[channels, time]`. For a stereo audio file, the tensor shape would be `[2, num_samples]`.

Sources: [torchaudio/intro.ipynb:113-137](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L113-L137)

## Comparison with Librosa

TorchAudio and Librosa are both audio processing libraries, but they serve different purposes:

| Feature | TorchAudio | Librosa |
|---------|------------|---------|
| Core Data Structure | PyTorch Tensor | NumPy ndarray |
| GPU Support | Yes | No (requires manual conversion) |
| Autograd | Yes | No |
| Integration with Deep Learning | Native PyTorch integration | Requires conversion to tensors |
| Audio Processing Focus | ML/DL applications | General audio analysis |
| Default Sampling Rate When Loading | Original file rate | 22050 Hz |
| Default Channels When Loading | Original file channels | Mono (single channel) |

When loading the same audio file with both libraries:

```python
# TorchAudio
ta_wav, ta_sr = torchaudio.load('audio_file.wav')
# ta_wav shape: [2, 177152] for stereo, ta_sr: 44100

# Librosa with default settings
lr_wav, lr_sr = librosa.load('audio_file.wav')
# lr_wav shape: [88576], lr_sr: 22050 (mono and downsampled)

# Librosa with matching settings
lr_wav, lr_sr = librosa.load('audio_file.wav', sr=None, mono=False)
# lr_wav shape: [2, 177152], lr_sr: 44100
```

Sources: [torchaudio/intro.ipynb:57-63](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L57-L63), [torchaudio/intro.ipynb:133-186](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L133-L186)

## Audio Data Processing Pipeline

```mermaid
flowchart LR
    A["Audio Source<br>(file, stream)"] --> B["torchaudio.load()"]
    B --> C["Raw Waveform<br>Tensor [channels, samples]"]
    C --> D["Preprocessing<br>(resample, normalize)"]
    D --> E["Feature Extraction"]
    
    E --> F["Spectrogram"]
    E --> G["MelSpectrogram"]
    E --> H["MFCC"]
    
    F --> I["Neural Network Input"]
    G --> I
    H --> I
    
    I --> J["Model Training/Inference"]
    J --> K["Audio Tasks<br>(classification, speech recognition, etc.)"]
```

Sources: [torchaudio/intro.ipynb:47-54](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L47-L54), [torchaudio/intro.ipynb:113-137](https://github.com/zergtant/pytorch-handbook/blob/master/torchaudio/intro.ipynb#L113-L137)

## Version History

TorchAudio has evolved significantly over time, with important milestones including:

| Version | Release Date | Key Features |
|---------|--------------|-------------|
| 0.9.0 | June 2021 | wav2vec 2.0 model deployable in non-Python environments (C++, Android, iOS) |
| 0.6.0 | July 2020 | Major version update alongside PyTorch 1.6 |
| Earlier | Pre-2019 | Initial integration as part of PyTorch domain-specific libraries |

Sources: [pytorch-changelog.md:39-40](https://github.com/zergtant/pytorch-handbook/blob/master/pytorch-changelog.md#3940), [pytorch-changelog.md:84-85](https://github.com/zergtant/pytorch-handbook/blob/master/pytorch-changelog.md#8485), [pytorch-changelog.md:120-126](https://github.com/zergtant/pytorch-handbook/blob/master/pytorch-changelog.md#120126)

## Conclusion

TorchAudio provides a PyTorch-native approach to audio processing, enabling seamless integration with deep learning workflows. By combining the power of PyTorch's tensor operations, GPU acceleration, and autograd with specialized audio functionality, TorchAudio makes it straightforward to incorporate audio data into machine learning pipelines.