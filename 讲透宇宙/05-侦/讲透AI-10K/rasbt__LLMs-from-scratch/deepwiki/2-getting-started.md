<!-- source: DeepWiki mcp.deepwiki.com · repo rasbt/LLMs-from-scratch · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ask-a-question.md](.github/ISSUE_TEMPLATE/ask-a-question.md)
- [.github/workflows/basic-tests-windows-uv.yml.disabled](.github/workflows/basic-tests-windows-uv.yml.disabled)
- [pkg/llms_from_scratch/ch02.py](pkg/llms_from_scratch/ch02.py)
- [requirements.txt](requirements.txt)
- [setup/01_optional-python-setup-preferences/README.md](setup/01_optional-python-setup-preferences/README.md)
- [setup/01_optional-python-setup-preferences/native-pixi.md](setup/01_optional-python-setup-preferences/native-pixi.md)
- [setup/01_optional-python-setup-preferences/native-uv.md](setup/01_optional-python-setup-preferences/native-uv.md)
- [setup/02_installing-python-libraries/README.md](setup/02_installing-python-libraries/README.md)
- [setup/02_installing-python-libraries/python_environment_check.py](setup/02_installing-python-libraries/python_environment_check.py)
- [setup/README.md](setup/README.md)

</details>



This page guides you through setting up your development environment for the LLMs-from-scratch repository. It covers Python installation, dependency management, virtual environment creation, and environment verification. For information about the repository structure and architecture overview, see [Overview](#1). For details on the testing and CI/CD infrastructure, see [Testing and CI/CD](#8.2).

## Purpose and Scope

This guide helps you:
- Choose an appropriate Python environment manager (uv, conda, Docker, pixi)
- Install Python 3.10-3.13 with the recommended version for PyTorch compatibility
- Create isolated virtual environments
- Install dependencies from `requirements.txt` or `pyproject.toml`
- Verify your installation using `python_environment_check.py`
- Launch JupyterLab or run Python scripts

The repository supports multiple platforms (Linux, macOS, Windows) and provides several setup approaches to accommodate different user preferences and technical backgrounds.

## Setup Workflow Overview

```mermaid
graph TD
    Start["Start: Choose Setup Approach"]
    
    HasPython{"Python 3.10-3.13<br/>installed?"}
    Platform{"Platform &<br/>Preferences"}
    
    Quickstart["Quickstart: pip install"]
    UV["Option 1: uv pip<br/>(Recommended)"]
    Conda["Option 2: conda/miniforge"]
    Docker["Option 3: Docker DevContainer"]
    NativeUV["Option 4: Native uv sync"]
    Pixi["Option 5: pixi"]
    
    InstallPython["Install Python 3.10/3.11"]
    CreateVenv["Create Virtual Environment"]
    InstallDeps["Install Dependencies"]
    Verify["Run python_environment_check.py"]
    Launch["Launch JupyterLab or VSCode"]
    
    Start --> HasPython
    HasPython -->|Yes| Platform
    HasPython -->|No| InstallPython
    InstallPython --> Platform
    
    Platform -->|"Quick & Simple"| Quickstart
    Platform -->|"Modern, Fast<br/>(macOS/Linux/Windows)"| UV
    Platform -->|"Traditional"| Conda
    Platform -->|"Isolated, Reproducible"| Docker
    Platform -->|"Advanced, Fastest<br/>(macOS/Linux)"| NativeUV
    Platform -->|"Polyglot,<br/>conda alternative"| Pixi
    
    Quickstart --> InstallDeps
    UV --> CreateVenv
    Conda --> CreateVenv
    NativeUV --> InstallDeps
    Pixi --> InstallDeps
    Docker --> Verify
    
    CreateVenv --> InstallDeps
    InstallDeps --> Verify
    Verify --> Launch
```

**Sources:** [setup/README.md:1-130](), [setup/01_optional-python-setup-preferences/README.md:1-330]()

## Python Version Requirements

| Python Version | PyTorch Compatibility | Recommendation |
|----------------|----------------------|----------------|
| 3.10 | Fully supported | ✅ Recommended |
| 3.11 | Fully supported | ✅ Recommended |
| 3.12 | Supported | ⚠️ Use if needed |
| 3.13 | Limited support | ⚠️ Use with caution |

The repository is tested on Python 3.10 and 3.13 with PyTorch 2.3.0-2.5.0+. For maximum compatibility, use Python 3.10 or 3.11, which are 2-3 versions behind the latest release.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:56-58](), [setup/01_optional-python-setup-preferences/native-uv.md:64-66]()

## Quick Start (Existing Python Installation)

If you already have Python 3.10+ installed and want to get started immediately:

```bash
# Clone repository
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch

# Install dependencies
pip install -r requirements.txt

# Verify installation
python setup/02_installing-python-libraries/python_environment_check.py
```

For Google Colab users, run this in a notebook cell:
```python
!pip install uv && uv pip install --system -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt
```

**Sources:** [setup/README.md:8-20](), [setup/01_optional-python-setup-preferences/README.md:10-11]()

## Option 1: Using uv (Recommended)

### Installation Workflow: uv pip Interface

```mermaid
graph LR
    subgraph "Step 1: Install uv"
        PipInstall["pip install uv"]
    end
    
    subgraph "Step 2: Create Virtual Environment"
        UVVenv["uv venv --python=python3.10"]
        VenvDir[".venv/ directory created"]
    end
    
    subgraph "Step 3: Activate Environment"
        ActivateBash["source .venv/bin/activate<br/>(macOS/Linux)"]
        ActivateWin[".venv/Scripts/activate<br/>(Windows)"]
    end
    
    subgraph "Step 4: Install Dependencies"
        UVInstall["uv pip install -r requirements.txt"]
        RequirementsTxt["requirements.txt<br/>(torch, tiktoken, jupyterlab)"]
    end
    
    subgraph "Step 5: Verify"
        CheckScript["python setup/02_installing-python-libraries/<br/>python_environment_check.py"]
    end
    
    PipInstall --> UVVenv
    UVVenv --> VenvDir
    VenvDir --> ActivateBash
    VenvDir --> ActivateWin
    ActivateBash --> UVInstall
    ActivateWin --> UVInstall
    RequirementsTxt --> UVInstall
    UVInstall --> CheckScript
```

### Step-by-Step: uv pip

**1. Install uv:**
```bash
pip install uv
```

**2. Create virtual environment:**
```bash
uv venv --python=python3.10
```

**3. Activate virtual environment:**
- macOS/Linux: `source .venv/bin/activate`
- Windows: `source .venv/Scripts/activate` or `.venv/Scripts/activate`

**4. Install dependencies:**
```bash
# From local requirements.txt
uv pip install -r requirements.txt

# Or directly from GitHub
uv pip install -r https://raw.githubusercontent.com/rasbt/LLMs-from-scratch/refs/heads/main/requirements.txt

# Optional: Install bonus dependencies
uv pip install --group bonus
```

**5. Verify installation:**
```bash
python setup/02_installing-python-libraries/python_environment_check.py
```

**6. Launch JupyterLab:**
```bash
jupyter lab
# Or with full path: .venv/bin/jupyter lab (macOS/Linux)
# Or: .venv\Scripts\jupyter-lab (Windows)
```

**Sources:** [setup/01_optional-python-setup-preferences/README.md:23-222]()

## Option 2: Using Conda

### Step-by-Step: Conda

**1. Download and install Miniforge:**
- Download from [https://github.com/conda-forge/miniforge](https://github.com/conda-forge/miniforge)
- macOS/Linux: `sh ~/Desktop/Miniforge3-MacOSX-arm64.sh`
- Windows: Run the `.exe` installer

**2. Create conda environment:**
```bash
conda create -n LLMs python=3.10
```

**3. Activate environment:**
```bash
conda activate LLMs
```

**4. Install dependencies:**
```bash
# Using conda
conda install jupyterlab watermark

# Or using pip (within conda environment)
pip install -r requirements.txt
```

**5. Install PyTorch:**
Visit [https://pytorch.org](https://pytorch.org) for platform-specific instructions.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:226-322](), [setup/02_installing-python-libraries/README.md:49-62]()

## Option 3: Using Docker DevContainer

### Docker DevContainer Structure

```mermaid
graph TB
    subgraph "Host Machine"
        VSCode["Visual Studio Code<br/>+ Remote Development Extension"]
        Docker["Docker Desktop<br/>(or Docker Engine)"]
        Repo["LLMs-from-scratch/<br/>repository"]
    end
    
    subgraph "DevContainer Configuration"
        DevContainerJSON[".devcontainer/devcontainer.json"]
        Dockerfile[".devcontainer/Dockerfile"]
    end
    
    subgraph "Docker Container"
        ContainerEnv["Ubuntu Base Image"]
        Python["Python 3.10/3.11"]
        Deps["requirements.txt installed"]
        MountedCode["/workspaces/LLMs-from-scratch<br/>(mounted from host)"]
    end
    
    subgraph "Optional: GPU Support"
        NVIDIA["NVIDIA Container Toolkit"]
        GPURuntime["--runtime=nvidia --gpus=all"]
    end
    
    VSCode --> DevContainerJSON
    Docker --> DevContainerJSON
    Repo --> MountedCode
    DevContainerJSON --> Dockerfile
    Dockerfile --> ContainerEnv
    ContainerEnv --> Python
    Python --> Deps
    NVIDIA --> GPURuntime
    GPURuntime --> ContainerEnv
```

### Step-by-Step: Docker

**1. Install Docker Desktop:**
- Download from [https://docs.docker.com/desktop/](https://docs.docker.com/desktop/)
- Linux users can install Docker Engine instead

**2. Clone repository and move .devcontainer:**
```bash
git clone https://github.com/rasbt/LLMs-from-scratch.git
cd LLMs-from-scratch
mv setup/03_optional-docker-environment/.devcontainer ./
```

**3. (Optional) Enable GPU support:**
- Install NVIDIA Container Toolkit
- Edit Docker Engine config to add nvidia runtime:
```json
"runtimes": {
    "nvidia": {
        "path": "nvidia-container-runtime",
        "runtimeArgs": []
    }
}
```

**4. Open in VS Code:**
```bash
code .
```

**5. Install Remote Development extension**

**6. Reopen in container:**
- VS Code will detect `.devcontainer/` and prompt
- Or use Command Palette (`Ctrl+Shift+P`): "Dev Containers: Reopen in Container"

**7. Work in container:**
- All dependencies pre-installed
- Root user by default (use `--allow-root` for Jupyter Lab if needed)

**Sources:** [setup/03_optional-docker-environment/README.md:1-142]()

## Option 4: Native uv Commands

For advanced users who prefer faster dependency resolution and modern Python tooling:

### Package Speed Comparison

| Command | Speed vs conda |
|---------|----------------|
| `conda install <pkg>` | Baseline |
| `pip install <pkg>` | 2-10× faster |
| `uv pip install <pkg>` | 10-100× faster |
| `uv add <pkg>` | 20-500× faster |

### Step-by-Step: Native uv

**1. Install uv:**
- macOS/Linux: `curl -LsSf https://astral.sh/uv/install.sh | sh`
- Windows: `powershell -c "irm https://astral.sh/uv/install.ps1 | more"`

**2. Sync dependencies:**
```bash
uv sync --dev --python 3.11
```
This creates `.venv/` and installs dependencies from `pyproject.toml` and generates `uv.lock`.

**3. Run Python code:**
```bash
uv run python script.py
uv run jupyter lab
```

**4. Add/remove packages:**
```bash
uv add packaging
uv remove packaging
```

**Sources:** [setup/01_optional-python-setup-preferences/native-uv.md:1-201]()

## Option 5: Using Pixi (Polyglot Alternative)

Pixi is a polyglot package manager (supports Python, R, C++, etc.) built on conda-forge, using `uv` under the hood for Python packages.

### Step-by-Step: Pixi

**1. Install pixi:**
- macOS/Linux: `curl -fsSL https://pixi.sh/install.sh | sh`
- Windows: Download from [https://pixi.sh/latest/installation/](https://pixi.sh/latest/installation/)

**2. Install Python:**
```bash
pixi add python=3.10
```

**3. Install dependencies:**
```bash
pixi install  # Reads from pixi.toml
```

**4. Run code:**
```bash
pixi run python setup/02_installing-python-libraries/python_environment_check.py
pixi run jupyter lab
```

**Sources:** [setup/01_optional-python-setup-preferences/native-pixi.md:1-106]()

## Environment Verification

### Verification Script: python_environment_check.py

```mermaid
graph TD
    Start["Run python_environment_check.py"]
    
    subgraph "Checks Performed"
        PythonVersion["Python Version Check<br/>(>= 3.10)"]
        TorchCheck["PyTorch Import<br/>torch.__version__"]
        TiktokenCheck["tiktoken Import<br/>tiktoken.__version__"]
        MatplotlibCheck["matplotlib Import"]
        JupyterCheck["jupyterlab Import"]
    end
    
    subgraph "Output"
        Success["✓ All packages OK<br/>Version numbers displayed"]
        Failure["✗ Missing/Wrong version<br/>Reinstall instructions"]
    end
    
    Start --> PythonVersion
    PythonVersion --> TorchCheck
    TorchCheck --> TiktokenCheck
    TiktokenCheck --> MatplotlibCheck
    MatplotlibCheck --> JupyterCheck
    JupyterCheck --> Success
    JupyterCheck --> Failure
```

### Running the Verification

```bash
# Standard Python
python setup/02_installing-python-libraries/python_environment_check.py

# With uv run
uv run python setup/02_installing-python-libraries/python_environment_check.py

# With pixi
pixi run python setup/02_installing-python-libraries/python_environment_check.py
```

You can also verify in JupyterLab by running `python_environment_check.ipynb` in the same directory.

### Troubleshooting

If specific packages fail to import:
```bash
# Reinstall specific package
uv pip install packagename

# Or with pip
pip install packagename
```

If JupyterLab connects to wrong environment, check with `watermark`:
```python
%load_ext watermark
%watermark --conda
```

**Sources:** [setup/02_installing-python-libraries/README.md:1-86](), [setup/01_optional-python-setup-preferences/README.md:185-201]()

## Core Dependencies

The `requirements.txt` file specifies the following key dependencies:

| Package | Purpose | Used In |
|---------|---------|---------|
| `torch` | Deep learning framework | All chapters |
| `tiktoken` | BPE tokenizer (GPT-2/GPT-4) | Ch 2, GPT models |
| `jupyterlab` | Interactive notebook environment | All notebooks |
| `matplotlib` | Plotting and visualization | Training curves, attention weights |
| `numpy` | Numerical computing | Data processing |
| `tqdm` | Progress bars | Training loops |

### Optional Dependencies

Install bonus dependencies for additional materials:
```bash
uv pip install --group bonus
```

This includes packages used in appendices and bonus chapters, avoiding the need to install them individually later.

**Sources:** [setup/02_installing-python-libraries/README.md:1-24](), [setup/01_optional-python-setup-preferences/README.md:173-177]()

## Launching JupyterLab

### JupyterLab Launch Methods

```mermaid
graph LR
    subgraph "Launch Methods"
        Standard["jupyter lab"]
        FullPath[".venv/bin/jupyter lab<br/>(macOS/Linux)"]
        WinPath[".venv/Scripts/jupyter-lab<br/>(Windows)"]
        UVRun["uv run jupyter lab"]
        PixiRun["pixi run jupyter lab"]
        DockerRoot["uv run jupyter lab --allow-root<br/>(Docker as root)"]
    end
    
    subgraph "JupyterLab Interface"
        Browser["Browser Opens<br/>localhost:8888"]
        FileTree["File tree navigation"]
        NotebookOpen["Open .ipynb files"]
        Terminal["Integrated terminal"]
    end
    
    Standard --> Browser
    FullPath --> Browser
    WinPath --> Browser
    UVRun --> Browser
    PixiRun --> Browser
    DockerRoot --> Browser
    
    Browser --> FileTree
    FileTree --> NotebookOpen
    Browser --> Terminal
```

### JupyterLab Configuration Tips

If experiencing scrolling bugs in JupyterLab:
1. Go to **Settings → Settings Editor**
2. Change **"Windowing mode"** to **"none"**

This resolves rendering issues in recent JupyterLab versions.

**Sources:** [setup/01_optional-python-setup-preferences/README.md:207-219](), [setup/02_installing-python-libraries/README.md:68-80]()

## Platform-Specific Notes

### Windows Considerations

- Virtual environment activation: `.venv/Scripts/activate` (not `bin/activate`)
- JupyterLab path: `.venv\Scripts\jupyter-lab`
- Some packages may require `--no-binary` flags:
  ```bash
  uv pip install --no-binary tensorflow-io-gcs-filesystem -r requirements.txt
  ```
- Consider using `pixi` if `pyproject.toml` dependencies cause issues

### macOS/Linux Considerations

- Virtual environment activation: `source .venv/bin/activate`
- JupyterLab path: `.venv/bin/jupyter lab`
- Homebrew can install Python: `brew install python@3.10`

### GPU Support

If you have an NVIDIA GPU:
- The code automatically uses GPU when available
- Install CUDA-compatible PyTorch from [https://pytorch.org](https://pytorch.org)
- For Docker: Enable NVIDIA Container Toolkit and runtime

**Sources:** [setup/01_optional-python-setup-preferences/README.md:126-127](), [.github/workflows/basic-tests-windows-uv.yml.disabled:36-43](), [setup/03_optional-docker-environment/README.md:38-71]()

## Next Steps

After completing setup:

1. **Verify environment:** Run `python_environment_check.py` successfully
2. **Explore notebooks:** Start with `ch02/01_main-chapter-code/dataloader.ipynb`
3. **Learn about data processing:** See [Data Processing and Tokenization](#3)
4. **Understand architecture:** See [Model Architectures](#5)
5. **Begin training:** See [Training Pipeline](#6)

### Cloud Alternatives

If local setup is problematic, consider:
- **Lightning AI Studio:** Persistent cloud environment with GPU support
- **Google Colab:** Free tier with GPU, requires file uploads per session

See [setup/README.md:81-126]() for detailed cloud setup instructions.

**Sources:** [setup/README.md:81-130]()

---

