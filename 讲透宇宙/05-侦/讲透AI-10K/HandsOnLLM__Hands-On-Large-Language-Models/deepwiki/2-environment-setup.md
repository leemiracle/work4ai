<!-- source: DeepWiki mcp.deepwiki.com · repo HandsOnLLM/Hands-On-Large-Language-Models · page 2 Environment Setup · fetched 2026-11-19 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.setup/README.md](.setup/README.md)
- [.setup/conda/README.md](.setup/conda/README.md)
- [.setup/conda/common_issues.md](.setup/conda/common_issues.md)
- [.setup/images/build_tools_1.png](.setup/images/build_tools_1.png)
- [.setup/images/cuda_is_available.PNG](.setup/images/cuda_is_available.PNG)
- [.setup/images/jupyter1.PNG](.setup/images/jupyter1.PNG)
- [.setup/images/miniconda_linux.png](.setup/images/miniconda_linux.png)
- [environment.yml](environment.yml)
- [requirements.txt](requirements.txt)
- [requirements_min.txt](requirements_min.txt)

</details>



This document provides a comprehensive guide for setting up the environment required to run the code examples from the "Hands-On Large Language Models" repository. The guide covers cloud-based execution via Google Colab and local installation processes using Conda and pip.

## Setup Options Overview

There are two primary methods for running the code examples:

```mermaid
flowchart TD
    User(["User"]) --> Decision{"Choose execution environment"}
    
    Decision -->|"Recommended"| Colab["Google Colab (Free GPU)"]
    Decision -->|"Alternative"| Local["Local Environment"]
    
    Colab --> ColabLinks["Click 'Open In Colab' links in README"]
    Local --> SetupOptions{"Setup options"}
    
    SetupOptions -->|"Quick Start"| QuickGuide[".setup/ README Quick-start"]
    SetupOptions -->|"Complete Setup"| CondaGuide[".setup/conda/ Conda & PyTorch setup"]
    
    ColabLinks --> Notebooks["Run chapter notebooks"]
    QuickGuide --> Notebooks
    CondaGuide --> Notebooks
    
    Notebooks --> Dependencies["Install Python Dependencies"]
    Dependencies --> CoreDeps["Core Libraries (requirements.txt)"]
    Dependencies --> ChapterDeps["Chapter-specific Libraries"]
```

Sources: [requirements.txt:6-19](), [.setup/README.md:3-7]()

## Google Colab (Recommended)

The recommended approach for most users is Google Colab, which provides:
- Free access to T4 GPUs.
- Pre-installed core dependencies.
- No complex local setup required.

To use Google Colab, navigate to the repository README and click on the "Open in Colab" links provided for each notebook.

Sources: [.setup/README.md:6-7]()

## Local Environment Setup

If you prefer running the code locally, follow these steps to set up your environment using Miniconda.

### Installing Miniconda

Miniconda provides a minimal Python distribution with Conda for environment management. It is the preferred method for local usage as it handles complex C++ dependencies automatically for certain packages.

1. Download an installer that has **Python 3.10** pre-installed.
2. Follow the installation instructions for your operating system (Windows or Linux).

Sources: [.setup/conda/README.md:7-17]()

### Creating a Conda Environment

After installing Miniconda, open your terminal and create a dedicated environment named `thellmbook`:

```bash
conda create -n thellmbook python=3.10
conda activate thellmbook
```

Sources: [.setup/conda/README.md:21-31]()

### Installing Dependencies

There are two main approaches for installing the required dependencies:

```mermaid
flowchart TD
    Start(["Start"]) --> ChooseMethod{"Choose installation method"}
    
    ChooseMethod -->|"Complete (Pinned)"| Complete["pip install -r requirements.txt"]
    ChooseMethod -->|"Latest (Minimum)"| Latest["pip install -r requirements_min.txt"]
    ChooseMethod -->|"Modular"| Base["pip install -r requirements_base.txt"]
    
    Complete --> VerifySetup["Verify setup"]
    Latest --> VerifySetup
    Base --> ChapterByChapter["Install chapter-specific dependencies"]
    ChapterByChapter --> VerifySetup
```

Sources: [.setup/conda/README.md:37-58](), [requirements.txt:1-44]()

#### Option 1: Complete Installation (Recommended)
Install all dependencies at once using the pinned `requirements.txt` file to ensure reproducibility:

```bash
pip install -r requirements.txt
```

#### Option 2: Latest Versions
Use `requirements_min.txt` to install the latest versions of packages. Note that this might break certain examples if APIs have changed.

```bash
pip install -r requirements_min.txt
```

Sources: [requirements.txt:1-44](), [requirements_min.txt:1-44](), [.setup/conda/README.md:55-58]()

### Core Dependencies Breakdown

The repository relies on several key packages defined in the requirements files:

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| **Core ML** | `torch` | 2.3.1 | Neural network operations [requirements.txt:11]() |
| | `transformers` | 4.41.2 | Pre-trained models and tokenizers [requirements.txt:12]() |
| | `sentence-transformers` | 3.0.1 | Text embeddings generation [requirements.txt:13]() |
| | `scikit-learn` | 1.5.0 | Traditional ML algorithms [requirements.txt:15]() |
| **Data Handling** | `numpy` | 1.26.4 | Numerical computations [requirements.txt:2]() |
| | `pandas` | 2.2.2 | Data manipulation [requirements.txt:3]() |
| | `datasets` | 2.20.0 | Dataset loading and processing [requirements.txt:4]() |
| **Environment** | `jupyterlab` | 4.2.2 | Interactive notebook environment [requirements.txt:7]() |
| | `ipywidgets` | 8.1.3 | Interactive widgets for notebooks [requirements.txt:8]() |

Sources: [requirements.txt:1-19]()

### Chapter-Specific Dependencies

Specialized libraries are required for advanced chapters:

| Package | Version | Used For |
|---------|---------|----------|
| `faiss-cpu` | 1.8.0 | Vector similarity search [requirements.txt:27]() |
| `bertopic` | 0.16.3 | Topic modeling [requirements.txt:28]() |
| `langchain` | 0.2.5 | LLM application development [requirements.txt:32]() |
| `trl` | 0.9.4 | Transformer reinforcement learning [requirements.txt:39]() |
| `peft` | 0.11.1 | Parameter-efficient fine-tuning [requirements.txt:40]() |
| `accelerate` | 0.31.0 | Distributed training and model loading [requirements.txt:41]() |
| `bitsandbytes` | 0.43.1 | 4-bit/8-bit quantization [requirements.txt:42]() |

Sources: [requirements.txt:25-43]()

## GPU Configuration

Most examples require a GPU to run efficiently. After preparing the environment, it is recommended to install the GPU version of PyTorch.

### Verifying GPU Availability
Check if your PyTorch installation can access the GPU:

```python
import torch
print(torch.cuda.is_available())
```

If this returns `False`, you may need to reinstall PyTorch following the official instructions at [pytorch.org](https://pytorch.org/) to match your CUDA version.

Sources: [.setup/README.md:26-27](), [.setup/conda/README.md:83-85]()

## Troubleshooting Common Issues

### Windows C++ Build Tools
**Error**: `error: Microsoft Visual C++ 14.0 or greater is required.`
**Solution**: This occurs when `pip` tries to compile packages from source (like `annoy` or `bertopic`). You must install the [Microsoft C++ Build Tools](https://visualstudio.microsoft.com/visual-cpp-build-tools/) and select "Desktop development with C++".

Alternatively, you can install these specific packages via `conda` to use pre-compiled binaries:
```bash
conda config --append channels conda-forge
conda install bertopic=0.16.3 python-annoy=1.17.3
```

Sources: [.setup/README.md:16-18](), [.setup/conda/README.md:75-78](), [.setup/conda/common_issues.md:1-23]()

### Dependency Architecture

The following diagram maps the logical components of the environment to the specific code entities and configuration files:

```mermaid
flowchart LR
    subgraph "Configuration Files"
        REQ["requirements.txt"]
        REQ_MIN["requirements_min.txt"]
        ENV_YML["environment.yml"]
    end

    subgraph "Code Entity Space"
        ENV_YML -->|"Defines"| CONDA_ENV["Conda Environment: thellmbook"]
        REQ -->|"Pip Install"| TORCH["torch==2.3.1"]
        REQ -->|"Pip Install"| TRANS["transformers==4.41.2"]
        REQ -->|"Pip Install"| BITS["bitsandbytes==0.43.1"]
        REQ -->|"Pip Install"| LLAMA_CPP["llama_cpp_python==0.2.78"]
    end

    subgraph "Hardware Mapping"
        TORCH -->|"Interface"| CUDA["torch.cuda.is_available()"]
        LLAMA_CPP -->|"CMake Args"| BLAS["-DLLAMA_BLAS=ON"]
    end

    subgraph "Chapter Usage"
        TRANS -->|"Used in"| PIPELINE["Hugging Face Pipeline"]
        BITS -->|"Used in"| QLORA["Quantized Fine-tuning"]
    end
```

Sources: [requirements.txt:11-42](), [environment.yml:1-13](), [.setup/conda/README.md:24-30]()

---

