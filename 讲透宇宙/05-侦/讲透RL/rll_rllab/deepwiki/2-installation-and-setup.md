<!-- source: DeepWiki mcp.deepwiki.com · repo rll/rllab · page 2 Installation and Setup · fetched 2026-11-13 -->

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/conf.py](docs/conf.py)
- [docs/index.rst](docs/index.rst)
- [docs/user/installation.rst](docs/user/installation.rst)
- [environment.yml](environment.yml)
- [rllab/envs/gym_env.py](rllab/envs/gym_env.py)
- [scripts/setup_linux.sh](scripts/setup_linux.sh)
- [scripts/setup_osx.sh](scripts/setup_osx.sh)
- [scripts/submit_gym.py](scripts/submit_gym.py)

</details>



This document provides detailed instructions for installing and setting up the rllab reinforcement learning framework. It covers both automated and manual installation methods on Linux and Mac OS X systems, and guides you through all necessary configuration steps. For information about Docker and EC2 deployment options, see [Docker and EC2 Setup](#2.1).

## Prerequisites

Before installing rllab, ensure your system meets the following requirements:

- Python 3.5.2 (the framework is built specifically for this version)
- Anaconda Python distribution
- Git

### System Dependencies

Depending on your operating system, you'll need to install different system packages:

#### Linux
```bash
sudo apt-get update
sudo apt-get install -y python-pip python-dev swig cmake build-essential zlib1g-dev
sudo apt-get build-dep -y python-pygame
sudo apt-get build-dep -y python-scipy
```

#### Mac OS X
```bash
brew install swig sdl sdl_image sdl_mixer sdl_ttf portmidi
```

Sources: [scripts/setup_linux.sh:9-14](), [scripts/setup_osx.sh:15-18]()

## Installation Process Overview

```mermaid
flowchart TD
    subgraph "Installation Options"
        A["Express Install"] --> |"Linux"| B["./scripts/setup_linux.sh"]
        A --> |"Mac OS X"| C["./scripts/setup_osx.sh"]
        D["Manual Install"] --> E["Install System Dependencies"]
        E --> F["Create Conda Environment"]
    end
    
    subgraph "Configuration"
        G["Set PYTHONPATH"]
        H["Activate Conda Environment"]
        I["Optional: Setup MuJoCo"]
    end
    
    B --> G
    C --> G
    F --> G
    G --> H
    H --> I
```

Sources: [docs/user/installation.rst:10-47]()

## Express Installation (Recommended)

The quickest way to set up rllab is through the provided setup scripts.

### Linux Installation

1. Clone the repository
2. Run the setup script:
```bash
./scripts/setup_linux.sh
```
3. This will install all necessary system dependencies and create a conda environment called `rllab3`

### Mac OS X Installation

1. Clone the repository
2. Ensure Homebrew is installed
3. Run the setup script:
```bash
./scripts/setup_osx.sh
```
4. This will install all necessary system dependencies and create a conda environment called `rllab3`

Sources: [docs/user/installation.rst:17-33](), [scripts/setup_linux.sh](), [scripts/setup_osx.sh]()

## Manual Installation

If you prefer to have more control over the installation process, you can follow these steps instead:

### 1. Install Anaconda

Download and install Anaconda Python distribution (Python 3.5) from https://www.continuum.io/downloads

### 2. Install System Dependencies

Follow the system dependencies installation instructions for your operating system as detailed in the Prerequisites section.

### 3. Create Conda Environment

Create the conda environment directly from the provided environment file:

```bash
conda env create -f environment.yml
```

This will create a conda environment named `rllab3` with all required dependencies.

Sources: [docs/user/installation.rst:51-93]()

## Configuration

### Setting PYTHONPATH

To ensure rllab is in your Python path, you need to set the `PYTHONPATH` environment variable:

```bash
export PYTHONPATH=/path/to/rllab:$PYTHONPATH
```

Add this line to your `.bashrc` or `.bash_profile` to make it permanent.

### Activating the Conda Environment

Whenever you want to use rllab, you need to activate the conda environment:

```bash
source activate rllab3
```

Sources: [docs/user/installation.rst:8-16](), [docs/user/installation.rst:34-39]()

## Dependencies and Components

```mermaid
flowchart TD
    subgraph "rllab Environment"
        conda["Conda Environment (rllab3)"]
        
        subgraph "Core Libraries"
            numpy["NumPy 1.12.0"]
            scipy["SciPy"]
            matplotlib["Matplotlib"]
            theano["Theano"]
            lasagne["Lasagne"]
            tensorflow["TensorFlow"]
        end
        
        subgraph "RL Components"
            gym["OpenAI Gym v0.7.4"]
            mujoco["MuJoCo-py v0.5.7"]
            pytorch["PyTorch 0.1.9"]
        end
        
        subgraph "Utilities"
            joblib["Joblib 0.10.3"]
            h5py["h5py"]
            pandas["Pandas"]
            awscli["AWS CLI"]
        end
    end
    
    conda --> Core Libraries
    conda --> RL Components
    conda --> Utilities
```

Sources: [environment.yml]()

## Optional: MuJoCo Setup

To run experiments that depend on MuJoCo environments, additional setup is required:

1. Obtain a license for MuJoCo v1.31
2. Run the MuJoCo setup script:
```bash
./scripts/setup_mujoco.sh
```
3. Follow the instructions prompted by the script

The MuJoCo Python bindings are installed as part of the conda environment through:
```
git+https://github.com/inksci/mujoco-py-v0.5.7.git
```

Sources: [docs/user/installation.rst:41-47](), [environment.yml:41]()

## Optional: OpenAI Gym Integration

rllab provides integration with OpenAI Gym environments through the `GymEnv` class. The necessary packages are already installed in the conda environment, including:

```
git+https://github.com/openai/gym.git@v0.7.4#egg=gym
```

To submit your results to OpenAI Gym:

1. Register an account on https://gym.openai.com
2. Set the `OPENAI_GYM_API_KEY` environment variable with your API key
3. Use the provided script to submit results:
```bash
python scripts/submit_gym.py path/to/log_dir
```

Sources: [rllab/envs/gym_env.py](), [environment.yml:52](), [scripts/submit_gym.py]()

## Environment Contents

The rllab conda environment includes a comprehensive set of packages for reinforcement learning research:

| Category | Key Packages |
|----------|-------------|
| Core ML  | NumPy 1.12.0, SciPy, Theano, Lasagne, TensorFlow 1.0.1, PyTorch 0.1.9 |
| RL Tools | OpenAI Gym 0.7.4, MuJoCo-py 0.5.7, Chainer 1.18.0 |
| Visualization | Matplotlib, Plotly, Pygame |
| Utilities | Pandas, Joblib 0.10.3, Flask, Boto3, AWS CLI |
| Development | IPython, Jupyter, Nose2, IPDb |

Sources: [environment.yml]()

## Verification

To verify your installation:

1. Activate the conda environment:
```bash
source activate rllab3
```

2. Check that the PYTHONPATH is set:
```bash
echo $PYTHONPATH
```
Should include the path to rllab.

3. Try importing rllab in Python:
```python
python -c "import rllab; print('Installation successful!')"
```

## Troubleshooting

- **Import errors**: Ensure your PYTHONPATH includes the rllab directory
- **Missing dependencies**: Make sure you have activated the rllab3 conda environment
- **MuJoCo issues**: Verify that your MuJoCo license is properly installed
- **Gym environment errors**: Check that you have the correct version of OpenAI Gym (v0.7.4)

If you encounter issues with specific environments or algorithms, consult the relevant sections of the documentation for more detailed troubleshooting advice.

---

