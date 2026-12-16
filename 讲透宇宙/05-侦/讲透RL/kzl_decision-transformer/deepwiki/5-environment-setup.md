<!-- source: DeepWiki mcp.deepwiki.com · repo kzl/decision-transformer · page 5 Environment Setup · fetched 2026-11-13 -->

# Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [atari/conda_env.yml](atari/conda_env.yml)
- [atari/run.sh](atari/run.sh)

</details>



This document provides detailed instructions for setting up the necessary environments to run the Decision Transformer code. The repository contains two separate implementations: one for Atari games and one for OpenAI Gym environments, each with its own set of dependencies and setup requirements.

For information about running experiments after setup, see [Atari Implementation](#4) and [Gym Implementation](#3).

## Repository Structure for Environment Setup

```mermaid
graph TD
    root["kzl/decision-transformer"] --> readme["README.md"]
    root --> atari_dir["atari/ Directory"]
    root --> gym_dir["gym/ Directory"]
    
    atari_dir --> conda_env["conda_env.yml<br>(Atari Environment Config)"]
    atari_dir --> run_sh["run.sh<br>(Example Script Commands)"]
    atari_dir --> run_dt["run_dt_atari.py<br>(Main Experiment Script)"]
    
    gym_dir --> experiment["experiment.py<br>(Main Gym Experiment Script)"]
    
    conda_env --> py37["Python 3.7.9"]
    conda_env --> pytorch["PyTorch 1.2"]
    conda_env --> other_deps["Other Dependencies"]
```

Sources: [README.md](), [atari/conda_env.yml]()

## Environment Setup Process Overview

```mermaid
flowchart TD
    start["kzl/decision-transformer"] --> atari_setup["Atari Setup"]
    start --> gym_setup["Gym Setup"]
    
    atari_setup --> conda_create["Create Conda Environment<br>Using atari/conda_env.yml"]
    conda_create --> conda_activate["Activate Environment<br>conda activate decision-transformer-atari"]
    conda_activate --> run_atari["Run Experiments<br>Via atari/run_dt_atari.py"]
    
    gym_setup --> py_env["Create Python Environment"]
    py_env --> install_deps["Install Dependencies<br>torch, gym, d4rl, mujoco-py"]
    install_deps --> run_gym["Run Experiments<br>Via gym/experiment.py"]
```

Sources: [README.md:17-21](), [atari/conda_env.yml](), [atari/run.sh]()

## Dependencies Overview

The following table summarizes the key dependencies for each implementation:

| Dependency | Atari Implementation | Gym Implementation |
|------------|---------------------|-------------------|
| Python     | 3.7.9               | 3.7+              |
| PyTorch    | 1.2 with CUDA 10.0  | Latest stable     |
| NumPy      | ✓                   | ✓                 |
| OpenAI Gym | ✓                   | ✓                 |
| TensorFlow | GPU ≥1.13           | -                 |
| Atari-py   | ✓                   | -                 |
| Dopamine   | ✓                   | -                 |
| D4RL       | -                   | ✓                 |
| MuJoCo     | -                   | ✓                 |

Sources: [atari/conda_env.yml]()

## Dependency Relationships

```mermaid
graph TD
    subgraph "Core_Dependencies"
        pytorch["PyTorch"]
        gym["OpenAI Gym"]
        numpy["NumPy"]
    end
    
    subgraph "Atari_Dependencies"
        torch12["PyTorch 1.2"]
        cuda10["CUDA Toolkit 10.0"]
        opencv["OpenCV"]
        tf_gpu["TensorFlow-GPU ≥1.13"]
        atari_py["atari-py"]
        dopamine["google/dopamine"]
    end
    
    subgraph "Gym_Dependencies"
        d4rl["D4RL Datasets"]
        mujoco["MuJoCo Physics Engine"]
    end
    
    pytorch --> torch12
    torch12 --> cuda10
    gym --> atari_py
    gym --> mujoco
    mujoco --> d4rl
```

Sources: [atari/conda_env.yml]()

## Setting Up the Atari Environment

The Atari implementation uses Conda for environment management with configuration defined in `atari/conda_env.yml`.

### Creating the Conda Environment

1. Ensure you have Anaconda or Miniconda installed on your system
2. Navigate to the `atari` directory in the repository
3. Create the Conda environment using the provided configuration file:
   ```bash
   conda env create -f conda_env.yml
   ```
4. Activate the environment:
   ```bash
   conda activate decision-transformer-atari
   ```

### Key Components in the Atari Conda Environment

The Conda environment includes the following components as specified in `atari/conda_env.yml`:

```
name: decision-transformer-atari
channels:
- pytorch
dependencies:
- python=3.7.9
- pytorch=1.2
- cudatoolkit=10.
- numpy
- psutil
- opencv
- pip
- pip:
  - atari-py
  - pyprind
  - tensorflow-gpu>=1.13
  - absl-py
  - atari-py
  - gin-config
  - gym
  - tqdm
  - blosc
  - git+https://github.com/google/dopamine.git
```

Sources: [atari/conda_env.yml:1-22]()

### Running Atari Experiments

After setting up the environment, you can run experiments using the provided scripts:
1. Ensure you are in the `atari` directory
2. Use the `run_dt_atari.py` script with appropriate parameters
3. The provided `run.sh` script offers examples of experiment configurations

Example command from `run.sh`:
```bash
python run_dt_atari.py --seed 123 --context_length 30 --epochs 5 --model_type 'reward_conditioned' --num_steps 500000 --num_buffers 50 --game 'Breakout' --batch_size 128
```

Sources: [atari/run.sh:1-5]()

## Setting Up the Gym Environment

The Gym implementation requires setting up a Python environment with dependencies for OpenAI Gym and D4RL datasets.

### Required Dependencies

To run the Gym implementation, you need:
1. Python 3.7+
2. PyTorch
3. OpenAI Gym
4. D4RL dataset package
5. MuJoCo physics engine (for robotics environments)

### Installation Steps

1. Create a Python environment (using venv, conda, or your preferred method)
   ```bash
   # Using venv
   python -m venv dt_gym_env
   source dt_gym_env/bin/activate  # On Windows: dt_gym_env\Scripts\activate
   
   # Or using conda
   conda create -n dt-gym python=3.7
   conda activate dt-gym
   ```

2. Install the required packages:
   ```bash
   pip install torch numpy gym d4rl mujoco-py
   ```

3. Install any additional environment-specific dependencies

### Running Gym Experiments

After setting up the environment:
1. Navigate to the `gym` directory
2. Run experiments using the provided scripts, particularly `experiment.py`

Sources: [README.md:17-21]()

## Common Environment Issues and Troubleshooting

```mermaid
graph TD
    issues["Common Environment Issues"] --> cuda_issues["CUDA Compatibility Issues"]
    issues --> mujoco_issues["MuJoCo Installation Problems"]
    issues --> dopamine_issues["Dopamine Installation Issues"]
    issues --> pkg_conflicts["Package Conflicts"]
    
    cuda_issues --> cuda_fix["Ensure CUDA 10.0 compatibility<br>with PyTorch 1.2"]
    mujoco_issues --> mujoco_fix["Set environment variables<br>Download correct MuJoCo binaries"]
    dopamine_issues --> dopamine_fix["Try specific commit/version<br>from Dopamine repository"]
    pkg_conflicts --> pkg_fix["Use separate environments<br>for Atari and Gym"]
```

### CUDA Compatibility Issues
- Ensure your CUDA version is compatible with PyTorch 1.2 (CUDA 10.0)
- Install CUDA separately if not already available on your system

### Gym/MuJoCo Installation Problems
- MuJoCo installation requires downloading MuJoCo binaries
- Set `LD_LIBRARY_PATH` environment variable for MuJoCo to function properly
- Certain versions of mujoco-py may have compatibility issues with newer Python versions

### Dopamine Installation Issues
- The Atari environment installs Dopamine directly from GitHub
- If encountering issues, try installing a specific commit/version of Dopamine

### Package Conflicts
- Use separate environments for Atari and Gym implementations to avoid package conflicts
- Be cautious when upgrading packages as it might break dependencies

Sources: [atari/conda_env.yml:10-22]()

---

