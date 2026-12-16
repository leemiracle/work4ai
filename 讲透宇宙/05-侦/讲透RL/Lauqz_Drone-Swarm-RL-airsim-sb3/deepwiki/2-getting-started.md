<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 2 Getting Started · fetched 2026-12-07 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)

</details>



This page provides a comprehensive guide to setting up and running your first training session with the Drone Swarm RL system. It covers environment setup, installation steps, and basic configuration needed to train reinforcement learning agents for drone swarm control using AirSim and Stable Baselines3.

For detailed information about system architecture and components, see [System Architecture](#3). For configuration options beyond basic setup, see [Configuration](#5).

## Prerequisites

Before beginning setup, ensure you have the following components installed and configured:

| Component | Purpose | Notes |
|-----------|---------|-------|
| **Unreal Engine 4** | 3D simulation environment | Install via Epic Games Launcher |
| **Microsoft AirSim** | Drone physics and sensor simulation | Must be built and configured |
| **Conda** | Python environment management | Required for dependency isolation |
| **Windows OS** | Operating system | ⚠️ Only tested on Windows |

**Critical:** This system was developed and tested exclusively on Windows. macOS and Linux compatibility is not guaranteed.

Sources: [README.md:37-41]()

## Installation Overview

The setup process involves configuring two main pathways depending on your use case:

### Installation Flow Diagram

```mermaid
flowchart TD
    START["Start Installation"] --> PREREQ["Verify Prerequisites<br/>UE4, AirSim, Conda"]
    PREREQ --> CHOICE{"Choose Implementation"}
    
    CHOICE -->|Single Drone| SA_PATH["Single-Agent Path"]
    CHOICE -->|Drone Swarm| MA_PATH["Multi-Agent Path"]
    
    SA_PATH --> SA_ENV["Create deeprl_single<br/>conda environment"]
    SA_ENV --> SA_COPY["Copy airsim/ to<br/>AirSim/PythonClient/"]
    SA_COPY --> SA_UE4["Launch UE4 Project"]
    SA_UE4 --> SA_TRAIN["Run train.py"]
    
    MA_PATH --> MA_ENV["Create deeprl_multi<br/>conda environment"]
    MA_ENV --> MA_LIBS["Install modified_libs/<br/>pettingzoo, supersuit"]
    MA_LIBS --> MA_SETTINGS["Configure settings.json<br/>for multiple drones"]
    MA_SETTINGS --> MA_COPY["Copy airsim/ to<br/>AirSim/PythonClient/"]
    MA_COPY --> MA_UE4["Launch UE4 Project"]
    MA_UE4 --> MA_TRAIN["Run train.py"]
    
    SA_TRAIN --> SUCCESS["Training Active"]
    MA_TRAIN --> SUCCESS
```

Sources: [README.md:43-89]()

## Single-Agent Setup

### Environment Configuration

Navigate to the single-agent directory and create the conda environment:

```bash
cd single_agent
conda env create -f environment.yml     # Python 3.9.16 
conda activate deeprl_single
```

### Code Deployment

Copy the `airsim` folder containing the training code to your AirSim installation:

```bash
cp -r airsim /path/to/AirSim/PythonClient/
```

This places the training scripts ([airsim/train.py]()) and environment classes directly in the AirSim Python client directory for execution.

### Launch Sequence

1. Launch UE4 and open your project
2. Press **Play** to activate the simulation environment
3. The drone will remain idle, waiting for the training script connection

Sources: [README.md:43-61]()

## Multi-Agent Setup

### Environment and Dependencies

The multi-agent setup requires additional modified libraries for PettingZoo compatibility:

```bash
cd multi_agent
conda env create -f environment.yml     # Python 3.11.3 
conda activate deeprl_multi
```

Install the modified multi-agent libraries:

```bash
pip install -e modified_libs/pettingzoo
pip install -e modified_libs/supersuit
```

### AirSim Configuration

Configure `settings.json` for multi-drone spawning. Place your custom settings file in the AirSim configuration directory:

- **Windows**: `Documents/AirSim/settings.json`
- **Linux**: `~/Documents/AirSim/settings.json`

The settings file defines spawn positions and configurations for multiple drones in the swarm.

### Code Deployment

```bash
cp -r airsim /path/to/AirSim/PythonClient
```

Sources: [README.md:63-89]()

## Configuration System

### Core Configuration File

The system uses [multi_agent/airsim/config.yml]() for runtime configuration:

### Configuration Parameters Mapping

```mermaid
graph LR
    CONFIG["config.yml"] --> MODES["Training Modes"]
    CONFIG --> DRONES["num_drones: 5"]
    
    MODES --> TRAIN_MODE["train_mode"]
    MODES --> TEST_MODE["test_mode"]
    
    TRAIN_MODE --> DEPTH["depth"]
    TRAIN_MODE --> SINGLE_RGB["single_rgb"]
    TRAIN_MODE --> MULTI_RGB["multi_rgb"]
    
    TEST_MODE --> DEPTH_T["depth"]
    TEST_MODE --> SINGLE_RGB_T["single_rgb"]
    TEST_MODE --> MULTI_RGB_T["multi_rgb"]
    
    DRONES --> ENV_INIT["AirSimDroneEnv.__init__()"]
    MODES --> ENV_INIT
    
    ENV_INIT --> AIRSIM_CLIENT["MultirotorClient"]
    ENV_INIT --> OBS_SPACE["observation_space"]
    ENV_INIT --> ACTION_SPACE["action_space"]
```

| Parameter | Options | Purpose |
|-----------|---------|---------|
| `train_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Defines observation type during training |
| `test_mode` | `"depth"`, `"single_rgb"`, `"multi_rgb"` | Defines observation type during evaluation |
| `num_drones` | Integer (e.g., `5`) | Number of drones in the swarm |

Sources: [multi_agent/airsim/config.yml:1-6]()

## Running Your First Training

### Launch Sequence

1. **Start AirSim Simulation**:
   - Launch UE4 with your project
   - Press **Play** to activate the environment
   - Verify drones spawn according to your `settings.json`

2. **Execute Training**:
   ```bash
   python airsim/train.py
   ```

3. **Monitor Progress**:
   ```bash
   tensorboard --logdir path/to/tb_logs/
   ```

### Training Process Flow

```mermaid
sequenceDiagram
    participant USER as "User"
    participant TRAIN as "train.py"
    participant CONFIG as "config.yml"
    participant ENV as "AirSimDroneEnv"
    participant AIRSIM as "AirSim Simulator"
    
    USER->>TRAIN: "python train.py"
    TRAIN->>CONFIG: "Load configuration"
    CONFIG-->>TRAIN: "train_mode, num_drones"
    
    TRAIN->>ENV: "Create environment"
    ENV->>AIRSIM: "Connect MultirotorClient"
    AIRSIM-->>ENV: "Connection established"
    
    ENV->>AIRSIM: "Spawn drones"
    AIRSIM-->>ENV: "Drones ready"
    
    loop Training Episodes
        TRAIN->>ENV: "env.reset()"
        ENV->>AIRSIM: "Reset drone positions"
        AIRSIM-->>ENV: "Initial observations"
        ENV-->>TRAIN: "obs, info"
        
        TRAIN->>ENV: "env.step(actions)"
        ENV->>AIRSIM: "Execute drone actions"
        AIRSIM-->>ENV: "New states, rewards"
        ENV-->>TRAIN: "obs, rewards, done, info"
    end
    
    TRAIN->>TRAIN: "Save model to saved_policy/"
```

### Expected Output

During training, you should observe:
- TensorBoard logs in the designated log directory
- Model checkpoints saved to `saved_policy/`
- Console output showing episode rewards and training progress

Sources: [README.md:95-130]()

## Evaluation

After training completion, evaluate the learned policy:

```bash
python airsim/evaluate.py
```

The evaluation script loads weights from the `saved_policy/` directory and generates trajectory visualizations and performance metrics.

Sources: [README.md:121-128]()

## Next Steps

Once you have completed your first training run:

- **Architecture Deep Dive**: See [System Architecture](#3) for detailed component documentation
- **Advanced Configuration**: See [Configuration](#5) for comprehensive parameter tuning
- **Custom Environments**: See [Multi-Agent Environment](#3.1) for environment customization
- **API Reference**: See [API Reference](#6) for development and extension

**Important**: All coordinates, spawn positions, and environment parameters must be adapted to your specific UE4 map, as training maps are not provided in this repository.

Sources: [README.md:93-93]()

---

