<!-- source: DeepWiki mcp.deepwiki.com · repo mlfoundations/model-soups · page 7 Environment and Configuration · fetched 2026-11-28 -->

# Environment and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [environment.md](environment.md)
- [environment.yml](environment.yml)

</details>



This document covers the environment setup and configuration requirements for reproducing the Model Soups experiments. It includes installation instructions, dependency management, and development environment considerations. For specific hyperparameter configurations used across the 72 models, see [Hyperparameter Configuration](#7.2). For development-specific setup details, see [Development Environment](#7.3).

## Setup Overview

The repository provides two approaches for environment setup: an automated conda environment file approach and a manual step-by-step installation process. Both approaches result in identical Python environments suitable for running all experiments.

### Installation Workflow

```mermaid
flowchart TD
    Start["Start Environment Setup"]
    Choice{"Choose Installation Method"}
    
    subgraph "Automated Setup"
        CondaFile["conda env create -f environment.yml"]
        ActivateAuto["conda activate model_soups"]
        AutoComplete["Automated Setup Complete"]
    end
    
    subgraph "Manual Setup"
        CreateEnv["conda create --name model_soups python=3.6"]
        ActivateManual["conda activate model_soups"]
        InstallPyTorch["conda install pytorch=1.7.1 torchvision cudatoolkit=11.0"]
        InstallCLIP["pip install git+https://github.com/openai/CLIP.git@40f5484..."]
        InstallDeps["pip install ftfy regex tqdm wget requests matplotlib pandas"]
        InstallImageNetV2["pip install git+https://github.com/modestyachts/ImageNetV2_pytorch"]
        ManualComplete["Manual Setup Complete"]
    end
    
    subgraph "Verification"
        TestImports["Test Python Imports"]
        VerifyComplete["Environment Ready"]
    end
    
    Start --> Choice
    Choice -->|"Recommended"| CondaFile
    Choice -->|"Alternative"| CreateEnv
    
    CondaFile --> ActivateAuto
    ActivateAuto --> AutoComplete
    
    CreateEnv --> ActivateManual
    ActivateManual --> InstallPyTorch
    InstallPyTorch --> InstallCLIP
    InstallCLIP --> InstallDeps
    InstallDeps --> InstallImageNetV2
    InstallImageNetV2 --> ManualComplete
    
    AutoComplete --> TestImports
    ManualComplete --> TestImports
    TestImports --> VerifyComplete
```

**Sources:** [environment.md:1-28](), [environment.yml:1-82]()

## Core Dependencies and Versions

The environment is built around specific versions of core packages to ensure reproducibility of the research results.

### Dependency Architecture

```mermaid
graph TB
    subgraph "Core ML Framework"
        Python["python=3.6.13"]
        PyTorch["pytorch=1.7.1"]
        TorchVision["torchvision=0.8.2"]
        CUDA["cudatoolkit=11.0.221"]
    end
    
    subgraph "Model and Data Processing"
        CLIP["clip==1.0"]
        ImageNetV2["imagenetv2-pytorch==0.1"]
        PIL["pillow=8.3.1"]
        NumPy["numpy=1.19.2"]
    end
    
    subgraph "Utilities and Visualization"
        Matplotlib["matplotlib==3.3.4"]
        Pandas["pandas==1.1.5"]
        Requests["requests==2.27.1"]
        Wget["wget==3.2"]
        TQDM["tqdm==4.64.0"]
    end
    
    subgraph "Text Processing"
        FTFY["ftfy==6.0.3"]
        Regex["regex==2022.4.24"]
    end
    
    Python --> PyTorch
    PyTorch --> TorchVision
    PyTorch --> CUDA
    CLIP --> PyTorch
    CLIP --> PIL
    ImageNetV2 --> PyTorch
    NumPy --> PyTorch
    
    CLIP --> FTFY
    CLIP --> Regex
    
    Matplotlib --> NumPy
    Pandas --> NumPy
```

**Sources:** [environment.yml:5-82](), [environment.md:13-27]()

### Key Package Versions

| Package | Version | Purpose |
|---------|---------|---------|
| `python` | 3.6.13 | Base interpreter |
| `pytorch` | 1.7.1 | Deep learning framework |
| `torchvision` | 0.8.2 | Computer vision utilities |
| `cudatoolkit` | 11.0.221 | GPU acceleration |
| `clip` | 1.0 | CLIP model implementation |
| `imagenetv2-pytorch` | 0.1 | ImageNetV2 dataset utilities |
| `matplotlib` | 3.3.4 | Plotting and visualization |
| `pandas` | 1.1.5 | Data manipulation |

**Sources:** [environment.yml:44-80]()

## Installation Methods

### Recommended: Conda Environment File

The primary installation method uses the provided `environment.yml` file:

```bash
conda env create -f environment.yml
conda activate model_soups
```

This approach automatically installs all dependencies with pinned versions, ensuring exact reproducibility of the research environment.

**Sources:** [environment.md:3-8]()

### Alternative: Manual Installation

For users who prefer manual control or need to modify the environment, a step-by-step installation process is available:

1. **Create base environment:**
   ```bash
   conda create --name model_soups python=3.6
   conda activate model_soups
   ```

2. **Install PyTorch ecosystem:**
   ```bash
   conda install --yes -c pytorch pytorch=1.7.1 torchvision cudatoolkit=11.0
   ```

3. **Install CLIP with specific commit:**
   ```bash
   pip install git+https://github.com/openai/CLIP.git@40f5484c1c74edd83cb9cf687c6ab92b28d8b656
   ```

4. **Install additional dependencies:**
   ```bash
   pip install ftfy regex tqdm wget requests matplotlib pandas
   pip install git+https://github.com/modestyachts/ImageNetV2_pytorch
   ```

**Sources:** [environment.md:10-28]()

## Development Environment Considerations

The repository supports multiple development environments and tools, as indicated by the `.gitignore` configuration:

### Supported IDEs and Tools

```mermaid
graph LR
    subgraph "Development Tools"
        VSCode[".vscode"]
        PyCharm[".idea"]
        Jupyter[".ipynb_checkpoints"]
        Spyder[".spyderproject/.spyproject"]
    end
    
    subgraph "Python Environment Management"
        VirtualEnv["venv/"]
        Conda["ENV/"]
        Pyenv[".python-version"]
        Pipenv["Pipfile.lock"]
    end
    
    subgraph "Build and Distribution"
        EggInfo["*.egg-info/"]
        Wheels["wheels/"]
        Distribution["dist/"]
        Build["build/"]
    end
    
    subgraph "Testing and Coverage"
        PyTest[".pytest_cache/"]
        Coverage[".coverage"]
        Hypothesis[".hypothesis/"]
    end
```

**Sources:** [.gitignore:77-131]()

### Excluded Files and Directories

The `.gitignore` file indicates support for:
- **IDE configurations:** VS Code (`.vscode`), PyCharm (`.idea`)
- **Environment management:** Virtual environments (`venv/`, `ENV/`), conda environments
- **Testing frameworks:** pytest, coverage, hypothesis
- **Jupyter notebooks:** checkpoint files excluded
- **Python packaging:** build artifacts, egg-info directories excluded

**Sources:** [.gitignore:1-131]()

## Environment Variables and Paths

While not explicitly configured in the environment files, the codebase expects certain environment patterns:

- **Data location:** The system uses a configurable data path (typically `~/data`)
- **Model storage:** Downloaded models are stored in a designated directory
- **Results output:** Experiment results are written to the current working directory

For specific data path configuration, see [Dataset Acquisition](#4.1). For model-specific hyperparameter configurations, see [Hyperparameter Configuration](#7.2).

**Sources:** Based on overall codebase structure and common patterns in [environment.md:1-28]()

---

