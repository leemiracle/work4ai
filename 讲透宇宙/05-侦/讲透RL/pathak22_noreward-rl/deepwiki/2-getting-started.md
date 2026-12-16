<!-- source: DeepWiki mcp.deepwiki.com · repo pathak22/noreward-rl · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [models/download_models.sh](models/download_models.sh)
- [src/requirements.txt](src/requirements.txt)

</details>



This guide covers the initial setup and basic usage of the curiosity-driven reinforcement learning system. It walks through dependency installation, model management, and running your first demonstrations. For detailed information about the architecture and training process, see [Core Architecture](#3) and [Training & Usage](#5).

## Prerequisites and System Requirements

The system requires Linux or macOS with Python 2.7/3.x and several system-level dependencies. The following components are essential for different environments:

| Component | Purpose | Required For |
|-----------|---------|--------------|
| `cmake`, `zlib1g-dev` | Build tools | Core system |
| `fceux` | NES emulator | Super Mario Bros environments |
| `xvfb`, `xorg-dev` | Virtual display | Headless training |
| `libboost-all-dev`, `libsdl2-dev` | Graphics libraries | ViZDoom rendering |
| `golang` | Go runtime | VNC driver compilation |

**Installation Workflow**

```mermaid
graph TD
    START["Start Installation"] --> DEPS["Install System Dependencies<br/>apt-get install packages"]
    DEPS --> CLONE["Clone Repository<br/>git clone noreward-rl"]
    CLONE --> VENV["Create Virtual Environment<br/>virtualenv curiosity"]
    VENV --> ACTIVATE["Activate Environment<br/>source curiosity/bin/activate"]
    ACTIVATE --> NUMPY["Install NumPy<br/>pip install numpy"]
    NUMPY --> REQS["Install Requirements<br/>pip install -r requirements.txt"]
    REQS --> VNCDRIVER["Build VNC Driver<br/>python go-vncdriver/build.py"]
    VNCDRIVER --> MODELS["Download Models<br/>bash download_models.sh"]
    MODELS --> DOOM["Setup Doom Environment<br/>Follow doomFiles/README.md"]
    DOOM --> READY["System Ready"]
    
    style START fill:#e8f5e8
    style READY fill:#e8f5e8
```

Sources: [README.md:20-43]()

## Installation Process

### System Dependencies

Install the required system packages using the package manager. The complete dependency list handles multiple environments:

```bash
sudo apt-get install -y python-numpy python-dev cmake zlib1g-dev libjpeg-dev xvfb \
libav-tools xorg-dev python-opengl libboost-all-dev libsdl2-dev swig python3-dev \
python3-venv make golang libjpeg-turbo8-dev gcc wget unzip git fceux virtualenv \
tmux
```

### Repository Setup

Clone the repository and establish the Python environment:

```bash
git clone -b master --single-branch https://github.com/pathak22/noreward-rl.git
cd noreward-rl/
virtualenv curiosity
source $PWD/curiosity/bin/activate
```

### Python Dependencies

The system uses specific versions of key packages including TensorFlow 0.12.0rc1, OpenAI Gym, and specialized environment packages:

```bash
pip install numpy
pip install -r src/requirements.txt
python curiosity/src/go-vncdriver/build.py
```

Key dependencies from `requirements.txt` include:
- `tensorflow==0.12.0rc1` - Core ML framework
- `gym` - Reinforcement learning environments
- `doom-py==0.0.15` - ViZDoom integration
- `ppaquette-gym-doom==0.0.3` - Doom environment wrapper
- `ppaquette-gym-super-mario` - Mario environment

Sources: [README.md:20-43](), [src/requirements.txt:1-42]()

## Model Management

The system provides pre-trained models for both Doom and Mario environments. The download process retrieves a 6MB archive containing trained ICM (Intrinsic Curiosity Module) models.

**Model Download Process**

```mermaid
graph LR
    SCRIPT["download_models.sh"] --> CHECK["Check Existing File<br/>models.tar.gz"]
    CHECK --> DOWNLOAD["Download Archive<br/>wget from Berkeley"]
    DOWNLOAD --> VERIFY["Verify Checksum<br/>MD5: 26bdf54e9562e23750ebc2ef503204b1"]
    VERIFY --> EXTRACT["Extract Archive<br/>tar zxvf models.tar.gz"]
    EXTRACT --> ORGANIZE["Organize Files<br/>mv models/* ."]
    ORGANIZE --> CLEANUP["Remove Temporary<br/>rm -rf models"]
    
    CHECK -->|"File exists"| VERIFY
```

Execute the model download:

```bash
bash models/download_models.sh
```

The script performs cross-platform checksum verification and organizes the extracted models into the appropriate directory structure:
- `models/doom/doom_ICM` - Trained Doom agent
- `models/mario/mario_ICM` - Trained Mario agent

Sources: [README.md:37-38](), [models/download_models.sh:1-35]()

## Quick Start Examples

### Running Demonstrations

Test the installation by running pre-trained models:

```bash
cd noreward-rl/src/
python demo.py --ckpt ../models/doom/doom_ICM
python demo.py --env-id SuperMarioBros-1-1-v0 --ckpt ../models/mario/mario_ICM
```

The `demo.py` script loads trained models and runs policy execution with visualization.

### Basic Training

Start training new agents with default configurations:

```bash
cd noreward-rl/src/
# Train on Doom environments (doom, doomSparse, doomVerySparse)
python train.py --default --env-id doom

# Train on Mario with no external rewards
python train.py --default --env-id mario --noReward
```

### Headless Execution

For remote servers without display, use `xvfb-run`:

```bash
xvfb-run -s "-screen 0 1400x900x24" python inference.py --default --env-id doom --record
```

Sources: [README.md:45-66]()

## Post-Installation Setup

**System Architecture After Installation**

```mermaid
graph TB
    subgraph "Repository Structure"
        SRC["src/<br/>Main source code"]
        MODELS["models/<br/>Pre-trained models"]
        DOOM["doomFiles/<br/>Doom environment setup"]
        CURIOSITY["curiosity/<br/>Python virtual environment"]
    end
    
    subgraph "Key Executables"
        DEMO["demo.py<br/>Run trained models"]
        TRAIN["train.py<br/>Training new agents"]
        INFERENCE["inference.py<br/>Model evaluation"]
    end
    
    subgraph "Environment Dependencies"
        VNCDRIVER["go-vncdriver<br/>VNC communication"]
        DOOMPY["doom-py<br/>ViZDoom integration"]
        GYMSUPER["gym-super-mario<br/>Mario environment"]
    end
    
    SRC --> DEMO
    SRC --> TRAIN
    SRC --> INFERENCE
    MODELS --> DEMO
    CURIOSITY --> VNCDRIVER
    CURIOSITY --> DOOMPY
    CURIOSITY --> GYMSUPER
```

### Doom Environment Configuration

Complete the Doom setup by following the instructions in `doomFiles/README.md`. This involves configuring WAD files and environment-specific settings for the ViZDoom scenarios.

### Verification Steps

Verify successful installation by:

1. **Environment Test**: Run `python demo.py --ckpt ../models/doom/doom_ICM` to test Doom integration
2. **Mario Test**: Run `python demo.py --env-id SuperMarioBros-1-1-v0 --ckpt ../models/mario/mario_ICM` to test Mario environment
3. **Dependencies Check**: Verify all packages in `requirements.txt` are installed without errors

Sources: [README.md:40-43](), [README.md:45-50]()

## Next Steps

After successful installation:

- **Architecture Understanding**: Review [Core Architecture](#3) to understand the ICM and A3C implementation
- **Environment Configuration**: See [Environment System](#4) for detailed environment setup and customization
- **Training Configuration**: Explore [Training & Usage](#5) for advanced training scenarios and hyperparameter tuning
- **Model Development**: Check [Development](#7) for project structure and contribution guidelines

The system is now ready for experimentation with curiosity-driven reinforcement learning across multiple environments.

---

