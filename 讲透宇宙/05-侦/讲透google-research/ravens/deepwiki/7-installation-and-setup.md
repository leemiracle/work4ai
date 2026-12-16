<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 7 Installation and Setup · fetched 2026-11-24 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oss_scripts/install_cuda.sh](oss_scripts/install_cuda.sh)
- [oss_scripts/run.sh](oss_scripts/run.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the Ravens framework. It covers system requirements, dependency installation, and environment setup needed to run Ravens' simulated robotic manipulation tasks and learning agents.

For information about running specific tasks or training agents after installation, see [Demo Collection](#6.1) and [Testing and Evaluation](#6.2).

## System Requirements

Ravens requires a Linux-based system with Python 3.7 and several key dependencies for computer vision, robotics simulation, and machine learning.

### Core Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Physics Simulation | `pybullet` | ≥3.0.4 | Robot simulation environment |
| Deep Learning | `tensorflow` | 2.3.0 | Neural network training |
| Computer Vision | `opencv-python` | ≥4.1.2.30 | Image processing |
| Scientific Computing | `numpy` | 1.18.5 | Numerical operations |
| Visualization | `matplotlib` | ≥3.1.1 | Plotting and visualization |
| RL Framework | `gym` | 0.17.3 | Environment interface |

### Installation Dependencies Flow

```mermaid
graph TD
    subgraph "Package Definition"
        SETUP["setup.py<br/>Package Configuration"]
        REQ["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Core Dependencies"
        PYBULLET["pybullet>=3.0.4<br/>Physics Simulation"]
        TENSORFLOW["tensorflow==2.3.0<br/>Deep Learning"]
        OPENCV["opencv-python>=4.1.2.30<br/>Computer Vision"]
        NUMPY["numpy==1.18.5<br/>Numerical Computing"]
    end
    
    subgraph "Supporting Libraries"
        GYM["gym==0.17.3<br/>RL Interface"]
        MATPLOTLIB["matplotlib>=3.1.1<br/>Visualization"]
        SCIPY["scipy==1.4.1<br/>Scientific Computing"]
        SKLEARN["scikit-image>=0.17.2<br/>Image Processing"]
    end
    
    subgraph "System Dependencies"
        GCC["gcc<br/>C++ Compiler"]
        OPENGL["libgl1-mesa-dev<br/>OpenGL Graphics"]
        CUDA["CUDA 10.1<br/>GPU Acceleration"]
    end
    
    SETUP --> REQ
    REQ --> PYBULLET
    REQ --> TENSORFLOW
    REQ --> OPENCV
    REQ --> NUMPY
    REQ --> GYM
    REQ --> MATPLOTLIB
    REQ --> SCIPY
    REQ --> SKLEARN
    
    PYBULLET --> OPENGL
    TENSORFLOW --> CUDA
    SETUP --> GCC
```

Sources: [requirements.txt:1-14](), [setup.py:31-45]()

## Installation Methods

### Conda Installation (Recommended)

The recommended installation uses Miniconda to manage Python environments and dependencies. This approach provides better isolation and dependency management.

#### Step 1: Install Miniconda

```bash
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b -u
echo $'\nexport PATH=~/miniconda3/bin:"${PATH}"\n' >> ~/.profile
source ~/.profile
conda init
```

#### Step 2: Create Environment and Install Dependencies

```bash
cd ~/ravens
conda create --name ravens python=3.7 -y
conda activate ravens
sudo apt-get update
sudo apt-get -y install gcc libgl1-mesa-dev
pip install -r requirements.txt
python setup.py install --user
```

#### Step 3: GPU Acceleration (Optional)

For NVIDIA GPU acceleration with CUDA 10.1 and cuDNN 7.6.5:

```bash
./oss_scripts/install_cuda.sh  # For Ubuntu 16.04 and 18.04
conda install cudatoolkit==10.1.243 -y
conda install cudnn==7.6.5 -y
```

Sources: [README.md:32-59](), [oss_scripts/install_cuda.sh:1-37]()

### Pure pip Installation

Alternative installation method using Python virtual environments without Conda.

```bash
./oss_scripts/install_cuda.sh  # For Ubuntu 16.04 and 18.04
sudo apt install gcc libgl1-mesa-dev python3.8-venv
python3.8 -m venv ./venv
source ./venv/bin/activate
pip install -U pip
pip install scikit-build
pip install -r ./requirements.txt
export PYTHONPATH=${PWD}
```

Sources: [README.md:61-74]()

## Package Configuration

The Ravens package is defined through `setup.py` which specifies metadata, dependencies, and installation requirements.

### Setup Configuration Structure

```mermaid
graph TD
    subgraph "setup.py Configuration"
        CORE_SETUP["core.setup()<br/>Main Setup Function"]
        METADATA["Package Metadata<br/>name, version, description"]
        DEPS["install_requires<br/>Dependency List"]
        PACKAGES["find_packages()<br/>Auto-discover Modules"]
    end
    
    subgraph "Package Metadata"
        NAME["name='ravens'"]
        VERSION["version='0.1'"]
        DESC["description='PyBullet manipulation tasks'"]
        AUTHORS["author='Andy Zeng, Pete Florence...'"]
        URL["url='github.com/google-research/ravens'"]
    end
    
    subgraph "Dependency Sources"
        REQ_FILE["requirements.txt<br/>Version-pinned Dependencies"]
        INSTALL_REQ["install_requires List<br/>Setup.py Dependencies"]
    end
    
    CORE_SETUP --> METADATA
    CORE_SETUP --> DEPS
    CORE_SETUP --> PACKAGES
    
    METADATA --> NAME
    METADATA --> VERSION
    METADATA --> DESC
    METADATA --> AUTHORS
    METADATA --> URL
    
    DEPS --> INSTALL_REQ
    REQ_FILE --> INSTALL_REQ
```

Sources: [setup.py:48-59](), [setup.py:31-45]()

## Installation Verification

After installation, verify the setup by running a complete Ravens workflow from data generation through model evaluation.

### Verification Workflow

```mermaid
graph TD
    subgraph "Installation Verification Steps"
        DEMO["python ravens/demos.py<br/>Generate Demo Data"]
        TRAIN["python ravens/train.py<br/>Train Agent Model"]
        TEST["python ravens/test.py<br/>Evaluate Trained Model"]
        PLOT["python ravens/plot.py<br/>Visualize Results"]
    end
    
    subgraph "Demo Generation"
        DEMO_ARGS["--assets_root=./ravens/environments/assets/<br/>--task=block-insertion<br/>--mode=train --n=10"]
        DEMO_OUTPUT["Training data saved locally<br/>Pickled episodes"]
    end
    
    subgraph "Model Training"
        TRAIN_ARGS["--task=block-insertion<br/>--agent=transporter<br/>--n_demos=10"]
        TRAIN_OUTPUT["Model checkpoints<br/>saved to checkpoints/"]
    end
    
    subgraph "Model Evaluation"
        TEST_ARGS["--task=block-insertion<br/>--agent=transporter<br/>--n_steps=1000"]
        TEST_OUTPUT["Results saved to<br/>.pkl files"]
    end
    
    DEMO --> DEMO_ARGS
    DEMO_ARGS --> DEMO_OUTPUT
    DEMO_OUTPUT --> TRAIN
    
    TRAIN --> TRAIN_ARGS
    TRAIN_ARGS --> TRAIN_OUTPUT
    TRAIN_OUTPUT --> TEST
    
    TEST --> TEST_ARGS
    TEST_ARGS --> TEST_OUTPUT
    TEST_OUTPUT --> PLOT
```

### Basic Verification Commands

1. **Generate demonstration data:**
```bash
python ravens/demos.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --mode=train --n=10
python ravens/demos.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --mode=test --n=100
```

2. **Train a model:**
```bash
python ravens/train.py --task=block-insertion --agent=transporter --n_demos=10
```

3. **Evaluate the trained model:**
```bash
python ravens/test.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --agent=transporter --n_demos=10 --n_steps=1000
```

4. **Visualize results:**
```bash
python ravens/plot.py --disp=True --task=block-insertion --agent=transporter --n_demos=10
```

Sources: [README.md:78-108]()

## GPU Acceleration Setup

The CUDA installation script `oss_scripts/install_cuda.sh` provides automated GPU setup for Ubuntu systems.

### CUDA Installation Process

| Ubuntu Version | CUDA Repository | Key Installation Steps |
|----------------|-----------------|------------------------|
| 18.04 | cuda-repo-ubuntu1804_10.1.105-1 | Download .deb, add key, install cuda-10-1 |
| 16.04 | cuda-repo-ubuntu1604_10.1.105-1 | Download .deb, add key, install cuda-10-1 |

The installation script performs:
1. Downloads appropriate CUDA repository package for Ubuntu version
2. Installs repository configuration via `dpkg`
3. Adds NVIDIA GPG keys for package verification
4. Installs CUDA 10.1 toolkit and libraries
5. Configures NVIDIA X server settings

Sources: [oss_scripts/install_cuda.sh:16-36]()

## Optional Components

### Tensorboard Monitoring

Track training progress with Tensorboard visualization:

```bash
python -m tensorboard.main --logdir=logs
```

### Shared Memory Mode

For improved performance, run PyBullet with shared memory:

```bash
# Terminal 1: Start PyBullet server
python3 -m pybullet_utils.runServer

# Terminal 2: Add --shared_memory flag to demos
python ravens/demos.py --assets_root=./ravens/environments/assets/ --shared_memory --task=block-insertion --mode=train --n=10
```

### Pre-trained Models and Datasets

Download official datasets and pre-trained models:

```bash
wget https://storage.googleapis.com/ravens-assets/checkpoints.zip
wget https://storage.googleapis.com/ravens-assets/block-insertion.zip
# ... additional task datasets
```

Sources: [README.md:85-127]()

## Environment Variables

Ensure proper Python path configuration for direct script execution:

```bash
export PYTHONPATH=${PWD}
```

This allows importing Ravens modules when running scripts directly without installing the package system-wide.

Sources: [README.md:73]()

---

