<!-- source: DeepWiki mcp.deepwiki.com · repo PKU-Alignment/safe-rlhf · page 2 Installation and Setup · fetched 2026-12-07 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [Dockerfile](Dockerfile)
- [conda-recipe.yaml](conda-recipe.yaml)
- [pyproject.toml](pyproject.toml)
- [requirements.txt](requirements.txt)

</details>



This page provides comprehensive instructions for setting up the Safe-RLHF environment required to train, evaluate, and serve safe language models. It covers system requirements, installation methods (Conda, Docker, pip), and development environment configuration.

For information about the overall system architecture and components, see [Core Architecture](#3).

## System Requirements

Safe-RLHF requires the following system components:

- Python 3.8 or higher
- CUDA-compatible GPU (recommended)
- CUDA Toolkit 11.8 (recommended)

The framework has been tested with Python versions 3.8 through 3.11, with primary development focused on Python 3.11.

Sources: [pyproject.toml:10-12](), [conda-recipe.yaml:29]()

## Installation Methods

There are three recommended methods to install Safe-RLHF: Conda, Docker, or pip. Each has its own advantages as illustrated below.

```mermaid
flowchart TD
    subgraph "Installation Methods"
        conda["Conda Environment"]
        docker["Docker Container"]
        pip["Pip Installation"]
    end

    subgraph "Configuration Files"
        conda_file["conda-recipe.yaml"]
        docker_file["Dockerfile"]
        req_file["requirements.txt"]
        pyproject["pyproject.toml"]
    end

    conda_file --> conda
    docker_file --> docker
    req_file --> pip
    req_file --> docker
    pyproject --> pip

    conda --> provides1["Isolated environment with\npreconfigured CUDA dependencies"]
    docker --> provides2["Complete containerized environment\nwith all system dependencies"]
    pip --> provides3["Direct installation into\nexisting Python environment"]
```

Sources: [conda-recipe.yaml](), [Dockerfile](), [requirements.txt](), [pyproject.toml:37-53]()

### Conda Installation (Recommended)

The recommended installation method is using Conda, which ensures all dependencies are correctly configured with the appropriate CUDA version:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Create a Conda environment:
   ```bash
   CONDA_OVERRIDE_CUDA=11.8 conda env create --file conda-recipe.yaml
   ```

3. Activate the environment:
   ```bash
   conda activate safe-rlhf
   ```

4. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This installation method provides an isolated environment with all dependencies pre-configured.

Sources: [conda-recipe.yaml:16-19]()

### Docker Installation

For a fully containerized environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Build the Docker image:
   ```bash
   docker build --tag safe-rlhf:latest .
   ```

3. Run the container:
   ```bash
   docker run --gpus all -it safe-rlhf:latest
   ```

The Docker container provides a complete, isolated environment with all system dependencies pre-installed.

Sources: [Dockerfile:16-21]()

### Pip Installation

For installation into an existing Python environment:

1. Clone the repository:
   ```bash
   git clone https://github.com/PKU-Alignment/safe-rlhf.git
   cd safe-rlhf
   ```

2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

3. Install the package in development mode:
   ```bash
   pip install -e .
   ```

This method is suitable if you already have a compatible Python environment with CUDA configured.

Sources: [requirements.txt](), [pyproject.toml:37-53]()

## Dependencies Overview

Safe-RLHF relies on several key dependencies to support its functionality. Understanding these dependencies helps in troubleshooting installation issues and extending the framework.

```mermaid
graph TD
    subgraph "Safe-RLHF Core Dependencies"
        pytorch["PyTorch >= 1.13\nML Foundation"]
        transformers["Transformers >= 4.37\nModel Architecture"]
        datasets["Datasets\nData Loading"]
        accelerate["Accelerate\nDistributed Training"]
        deepspeed["DeepSpeed\nTraining Optimization"]
        tokenizers["Tokenizers >= 0.13.3\nText Processing"]
        wandb["Weights & Biases\nExperiment Tracking"]
        tensorboard["TensorBoard\nTraining Visualization"]
    end

    pytorch --> Models["Model Layer"]
    transformers --> Models
    tokenizers --> DataProcessing["Data Layer"]
    datasets --> DataProcessing
    
    accelerate --> TrainingInfra["Training Layer"]
    deepspeed --> TrainingInfra
    wandb --> Logging["Logging & Monitoring"]
    tensorboard --> Logging
    
    Models --> safe_rlhf["Safe-RLHF System"]
    DataProcessing --> safe_rlhf
    TrainingInfra --> safe_rlhf
    Logging --> safe_rlhf
```

Sources: [pyproject.toml:37-53](), [requirements.txt](), [conda-recipe.yaml:28-52]()

### Core ML Dependencies

- **PyTorch** (≥ 1.13): The deep learning framework used for building and training models
- **Transformers** (≥ 4.37): Provides pre-trained language models and architectures
- **Datasets**: Handles dataset loading, processing, and batching
- **Tokenizers** (≥ 0.13.3): Efficient text tokenization for language models
- **Accelerate**: Simplifies distributed training across multiple GPUs
- **DeepSpeed**: Optimization library for large-scale model training
- **SentencePiece**: Tokenization library required by some models

Sources: [pyproject.toml:37-46](), [requirements.txt:1-5]()

### Monitoring and Visualization

- **Weights & Biases (wandb)**: For experiment tracking and visualization
- **TensorBoard**: Alternative visualization tool for training metrics

Sources: [pyproject.toml:47-48](), [requirements.txt:9-10]()

### Utilities

- **NumPy/SciPy**: Scientific computing libraries
- **Optree**: Tree data structure operations
- **Matplotlib**: Plotting library for visualizations
- **Rich/TQDM**: Terminal output formatting and progress bars

Sources: [pyproject.toml:49-53](), [requirements.txt:12-15]()

## Development Environment Setup

If you're planning to contribute to Safe-RLHF, it's recommended to set up the development environment with pre-commit hooks and linting tools.

### Pre-commit Hooks

Pre-commit hooks automatically check code quality before commits:

1. Install pre-commit:
   ```bash
   pip install pre-commit
   ```

2. Install the git hooks:
   ```bash
   pre-commit install
   ```

The pre-commit configuration includes checks for:
- Code formatting (black, isort)
- Linting (flake8, ruff)
- Syntax checking (check-yaml, check-toml, check-ast)
- Security and best practices

Sources: [.pre-commit-config.yaml]()

### Linting Tools Configuration

Safe-RLHF uses several linting tools configured in `pyproject.toml`:

| Tool | Purpose | Configuration |
|------|---------|--------------|
| Black | Code formatting | Line length: 100 |
| isort | Import sorting | Profile: black |
| Ruff | Fast linter | Multiple rules enabled |
| mypy | Type checking | Python 3.8+ support |
| Pylint | Comprehensive linting | Run manually |

To install all linting tools:

```bash
pip install safe-rlhf[lint]
```

Sources: [pyproject.toml:62-79](), [pyproject.toml:92-212]()

## Verification and Testing

After installation, you can verify your setup by running a simple test:

```bash
python -c "import safe_rlhf; print(f'Safe-RLHF installed successfully!')"
```

For a more comprehensive check, try running one of the example scripts from the repository.

## Troubleshooting Common Issues

### CUDA Compatibility

If you encounter CUDA-related errors:
- Ensure your NVIDIA drivers are compatible with CUDA 11.8
- Check that PyTorch was installed with CUDA support:
  ```bash
  python -c "import torch; print(torch.cuda.is_available())"
  ```

### Package Version Conflicts

If you encounter dependency conflicts:
- Try using a fresh Conda environment
- Check for conflicting packages with `pip check`
- For persistent issues, refer to the Docker installation which provides a pre-configured environment

Sources: [conda-recipe.yaml:28-30](), [Dockerfile]()

---

