<!-- source: DeepWiki mcp.deepwiki.com · repo ucinlp/autoprompt · page 7 Development Environment Setup · fetched 2026-11-28 -->

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.devcontainer/cuda/devcontainer.json](.devcontainer/cuda/devcontainer.json)
- [Dockerfile](Dockerfile)
- [compose.yml](compose.yml)
- [requirements.txt](requirements.txt)

</details>



This document provides an overview of setting up the development environment for the AutoPrompt codebase. It covers the available development environment options, dependency requirements, and containerized development workflows. The AutoPrompt system requires specific versions of machine learning libraries and CUDA support for optimal performance.

For detailed dependency installation procedures, see [Dependencies and Installation](#7.1). For comprehensive Docker usage instructions, see [Docker and Development Containers](#7.2). For testing environment configuration, see [Testing Framework](#7.3).

## Development Environment Options

The AutoPrompt codebase supports multiple development environment configurations to accommodate different hardware setups and development preferences. The system is designed to work with CUDA-enabled GPUs for accelerated training but can also run on CPU-only environments.

### Environment Configuration Overview

```mermaid
graph TD
    DEV["Development Environment Setup"]
    
    subgraph "Local Installation"
        PYTHON["Python 3.7.17<br/>pyenv managed"]
        DEPS["requirements.txt<br/>dependencies"]
        SPACY["spacy en model<br/>python -m spacy download en"]
    end
    
    subgraph "Docker Environment"
        DOCKERFILE["Dockerfile<br/>CUDA 10.1 + Ubuntu 18.04"]
        COMPOSE["compose.yml<br/>sentiment-trigger-creation service"]
        NVIDIA["NVIDIA Docker Runtime<br/>GPU support"]
    end
    
    subgraph "VS Code DevContainer"
        DEVJSON[".devcontainer/cuda/devcontainer.json<br/>VS Code configuration"]
        EXTENSIONS["Python Extensions<br/>pylance, ruff, jupyter"]
        SETTINGS["Python Settings<br/>pyenv interpreter path"]
    end
    
    DEV --> PYTHON
    DEV --> DOCKERFILE
    DEV --> DEVJSON
    
    PYTHON --> DEPS
    DEPS --> SPACY
    
    DOCKERFILE --> COMPOSE
    COMPOSE --> NVIDIA
    
    DEVJSON --> EXTENSIONS
    EXTENSIONS --> SETTINGS
```

**Sources:** [Dockerfile:1-29](), [requirements.txt:1-12](), [.devcontainer/cuda/devcontainer.json:1-25](), [compose.yml:1-27]()

## Core Dependencies

The AutoPrompt system requires specific versions of key machine learning and NLP libraries to ensure compatibility with the gradient-based trigger creation algorithms. The dependency specifications are defined in `requirements.txt` and are automatically installed in containerized environments.

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Deep Learning | `torch` | 1.4.0 | PyTorch framework for model training |
| Transformers | `transformers` | 2.9.1 | HuggingFace model implementations |
| Web Interface | `streamlit` | 0.79.0 | Interactive demo application |
| Data Processing | `pandas` | 1.2.1 | Dataset manipulation |
| NLP Processing | `spacy` | 2.2.0 | Text preprocessing utilities |
| Visualization | `matplotlib` | 3.1.1 | Result plotting and analysis |
| Testing | `pytest` | (latest) | Unit test framework |

**Sources:** [requirements.txt:1-12]()

## Docker-Based Development

The primary recommended development approach uses Docker containers with CUDA support for consistent environment setup across different systems. The Docker configuration supports both interactive development and automated trigger creation workflows.

### Docker Infrastructure Components

```mermaid
graph TB
    subgraph "Base Infrastructure"
        CUDA["nvcr.io/nvidia/cuda:10.1-devel-ubuntu18.04<br/>Base CUDA image"]
        PYENV["pyenv installation<br/>Python version management"]
        PYTHON37["Python 3.7.17<br/>Global Python version"]
    end
    
    subgraph "Package Installation"
        APT["apt packages<br/>gcc, make, git-core, dev libraries"]
        REQUIREMENTS["requirements.txt installation<br/>pip install -r /opt/requirements.txt"]
        SPACYMODEL["spacy model download<br/>python -m spacy download en"]
    end
    
    subgraph "Service Configuration"
        COMPOSE["sentiment-trigger-creation service<br/>compose.yml"]
        AUTOPROMPT["autoprompt.create_trigger execution<br/>SST-2 training workflow"]
        GPUSUPPORT["nvidia GPU reservations<br/>CUDA device access"]
    end
    
    CUDA --> PYENV
    PYENV --> PYTHON37
    PYTHON37 --> APT
    APT --> REQUIREMENTS
    REQUIREMENTS --> SPACYMODEL
    
    SPACYMODEL --> COMPOSE
    COMPOSE --> AUTOPROMPT
    AUTOPROMPT --> GPUSUPPORT
```

**Sources:** [Dockerfile:1-29](), [compose.yml:1-27]()

The Docker Compose service `sentiment-trigger-creation` is pre-configured with optimal parameters for SST-2 sentiment analysis trigger creation, including batch sizes, iteration counts, and GPU resource allocation.

## VS Code Development Container

The codebase includes a VS Code development container configuration that provides a fully integrated development environment with Python tooling, linting, and debugging capabilities. The container configuration extends the base Docker image with development-specific extensions and settings.

### Development Container Configuration

The `.devcontainer/cuda/devcontainer.json` configuration specifies:

- **Container Name**: `autoprompt-dev-cuda`
- **Python Interpreter**: `/root/.pyenv/shims/python` (pyenv-managed)
- **Extensions**: Python language support, Pylance type checking, Ruff linting, Jupyter notebook support
- **GPU Access**: `--gpus all` runtime arguments for CUDA support
- **Linting Configuration**: Ruff with `pyproject.toml` configuration file

**Sources:** [.devcontainer/cuda/devcontainer.json:1-25]()

## Environment Verification

After setting up any of the development environments, the system can be verified by running the basic AutoPrompt functionality. The Docker Compose configuration demonstrates a complete working example that processes SST-2 data using the `autoprompt.create_trigger` module with RoBERTa-large model and specific template configuration.

The verification workflow includes:
- Model loading and tokenization
- Dataset processing from `glue_data/SST-2/` files  
- Trigger token optimization with gradient computation
- GPU utilization for accelerated training

For comprehensive testing procedures and environment validation, see [Testing Framework](#7.3). For detailed configuration file documentation, see [Configuration Files](#7.4).

**Sources:** [compose.yml:9-20]()

---

