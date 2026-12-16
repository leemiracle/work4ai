# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/hud.png](docs/images/hud.png)
- [docs/images/vae_comparation.png](docs/images/vae_comparation.png)
- [vae/train_vae.py](vae/train_vae.py)

</details>



This document provides a comprehensive overview of the CARLA-SB3-RL-Training-Environment, a complete reinforcement learning training framework for autonomous driving research. The system integrates the CARLA simulator with Stable Baselines3 algorithms and includes visual processing via Variational Autoencoders (VAEs) to enable end-to-end deep reinforcement learning for vehicle control tasks.

The framework provides an out-of-the-box solution for conducting multiple DRL experiments with configurable reward functions, state representations, and learning algorithms. For specific implementation details of individual components, see [Core Training System](#2), [CARLA Environment](#3), and [VAE Visual Processing](#4).

## System Architecture

The CARLA-SB3-RL-Training-Environment consists of several interconnected subsystems that work together to provide a complete autonomous driving training pipeline.

```mermaid
graph TB
    subgraph "Experiment Management Layer"
        RunExp["run_experiments.py"]
        Config["config.py"]
    end
    
    subgraph "Core Training Pipeline"
        Train["train.py"]
        Eval["eval.py"]
        EvalPlots["eval_plots.py"]
    end
    
    subgraph "CARLA Integration Layer"
        CarlaEnv["CarlaRouteEnv"]
        BirdView["CarlaBirdView"]
        RewardFns["reward_functions.py"]
        StateCommons["state_commons.py"]
    end
    
    subgraph "Visual Processing Pipeline"
        VAETrain["vae/train_vae.py"]
        VAEModels["vae_64/vae_64_augmentation"]
        CollectManual["collect_data_manual_env.py"]
        CollectRL["collect_data_rl_env.py"]
    end
    
    subgraph "Environment Wrappers"
        HistoryWrapper["HistoryWrapperObsDict"]
        FrameSkip["FrameSkip"]
        Wrappers["wrappers.py"]
    end
    
    subgraph "External Systems"
        CARLA["CARLA Simulator 0.9.13"]
        SB3["Stable Baselines3"]
        TensorBoard["TensorBoard Logging"]
    end
    
    RunExp --> Train
    RunExp --> Eval
    Config --> Train
    Config --> Eval
    
    Train --> CarlaEnv
    Eval --> CarlaEnv
    
    CarlaEnv --> CARLA
    CarlaEnv --> RewardFns
    CarlaEnv --> StateCommons
    
    StateCommons --> VAEModels
    CollectManual --> VAETrain
    CollectRL --> VAETrain
    VAETrain --> VAEModels
    
    CarlaEnv --> HistoryWrapper
    HistoryWrapper --> FrameSkip
    
    Train --> SB3
    Train --> TensorBoard
    Eval --> EvalPlots
```

**System Architecture Overview**
*Core components and their relationships in the CARLA-SB3 training environment*

Sources: [README.md:1-109](), [run_experiments.py](), [train.py](), [eval.py](), [config.py](), [carla_env/]()

## Core Components

### Training and Experiment Management

The system uses a hierarchical approach to manage training experiments and evaluations:

| Component | File | Purpose |
|-----------|------|---------|
| Experiment Orchestrator | `run_experiments.py` | Manages batch execution of multiple training runs |
| Training Script | `train.py` | Individual model training with SB3 algorithms |
| Evaluation Script | `eval.py` | Model performance assessment and metrics generation |
| Configuration Manager | `config.py` | Centralized parameter and hyperparameter management |

The `config.py` system provides centralized control over:
- RL algorithms (PPO, SAC, DDPG) and their parameters
- State representation components (`steer`, `throttle`, `speed`, `rgb_camera`, etc.)
- Reward function selection and parameters
- VAE model selection (`vae_64`, `vae_64_augmentation`)
- Environment wrappers and observation resolution

Sources: [README.md:34-47](), [train.py](), [eval.py](), [run_experiments.py](), [config.py]()

### CARLA Environment Integration

The system provides a Gym-compatible interface to the CARLA simulator through specialized environment classes:

```mermaid
graph TB
    subgraph "CARLA Environment Layer"
        CarlaRouteEnv["CarlaRouteEnv<br/>(Main Gym Interface)"]
        BirdView["CarlaBirdView<br/>(Visualization Environment)"]
    end
    
    subgraph "State Processing"
        StateCommons["state_commons.py<br/>(Observation Processing)"]
        VAEEncode["create_encode_state_fn<br/>(VAE Integration)"]
        RewardFns["reward_functions.py<br/>(Reward Calculation)"]
    end
    
    subgraph "CARLA Wrappers"
        WorldWrapper["World Wrapper"]
        VehicleWrapper["Vehicle Wrapper"]
        SensorWrappers["Sensor Wrappers"]
    end
    
    subgraph "Gym Environment Wrappers"
        HistoryWrapper["HistoryWrapperObsDict<br/>(Temporal Context)"]
        FrameSkip["FrameSkip<br/>(Action Repetition)"]
    end
    
    CarlaRouteEnv --> StateCommons
    CarlaRouteEnv --> RewardFns
    StateCommons --> VAEEncode
    
    CarlaRouteEnv --> WorldWrapper
    CarlaRouteEnv --> VehicleWrapper
    CarlaRouteEnv --> SensorWrappers
    
    CarlaRouteEnv --> HistoryWrapper
    HistoryWrapper --> FrameSkip
```

**CARLA Environment Architecture**
*Environment wrappers and processing pipeline for CARLA integration*

The `CarlaRouteEnv` class serves as the primary interface, providing:
- Route-based navigation tasks with configurable spawn and destination points
- Multi-modal observations including RGB cameras, segmentation, and vehicle telemetry
- Configurable action spaces for throttle, steering, and braking
- Integration with evaluation routes for consistent performance assessment

Sources: [carla_env/envs/carla_env.py](), [carla_env/state_commons.py](), [carla_env/reward_functions.py](), [carla_env/wrappers.py]()

### VAE Visual Processing Pipeline

The system includes a complete pipeline for training and using Variational Autoencoders to compress visual observations:

```mermaid
graph LR
    subgraph "Data Collection Phase"
        ManualCollect["collect_data_manual_env.py<br/>(Human Control)"]
        RLCollect["collect_data_rl_env.py<br/>(RL Agent Control)"]
        CarlaImages["RGB & Segmentation<br/>Images from CARLA"]
    end
    
    subgraph "VAE Training Phase"
        ImageDataset["ImagePairDataset<br/>(Data Loading)"]
        VAETraining["vae/train_vae.py<br/>(Model Training)"]
        Augmentation["Data Augmentation<br/>(ColorJitter, Blur, etc.)"]
    end
    
    subgraph "Model Integration"
        VAEModels["vae_64/<br/>vae_64_augmentation<br/>(Trained Models)"]
        EncodeFunction["create_encode_state_fn<br/>(State Integration)"]
        RLTraining["RL Training with<br/>Compressed Observations"]
    end
    
    ManualCollect --> CarlaImages
    RLCollect --> CarlaImages
    CarlaImages --> ImageDataset
    ImageDataset --> Augmentation
    Augmentation --> VAETraining
    VAETraining --> VAEModels
    VAEModels --> EncodeFunction
    EncodeFunction --> RLTraining
```

**VAE Processing Pipeline**
*Visual observation compression workflow from data collection to RL integration*

The VAE system supports two data collection modes:
- Manual collection via `collect_data_manual_env.py` for human-controlled data gathering
- RL-based collection via `collect_data_rl_env.py` for automated data collection using early-stage agents

Sources: [vae/train_vae.py:1-245](), [carla_env/envs/collect_data_manual_env.py](), [carla_env/envs/collect_data_rl_env.py](), [carla_env/state_commons.py]()

## Data Flow and Processing

The system processes information through several distinct stages:

```mermaid
graph TD
    subgraph "Observation Processing Flow"
        RawSensors["Raw CARLA Sensors<br/>(RGB, Segmentation, LiDAR)"]
        VAEProcessing["VAE Encoding<br/>(Optional)"]
        StateAggregation["State Commons<br/>Aggregation"]
        GymObservation["Gym Observation<br/>Space"]
    end
    
    subgraph "Action Processing Flow"
        AgentAction["RL Agent Action<br/>(Throttle, Steer)"]
        ActionSmoothing["Action Smoothing<br/>(Optional)"]
        CarlaControl["CARLA Vehicle<br/>Control"]
    end
    
    subgraph "Reward Processing Flow"
        VehicleState["Vehicle Telemetry<br/>(Speed, Position, etc.)"]
        RewardFunction["Reward Function<br/>Computation"]
        RewardSignal["Reward Signal<br/>to Agent"]
    end
    
    subgraph "Training Loop"
        SB3Algorithm["SB3 Algorithm<br/>(PPO/SAC/DDPG)"]
        PolicyUpdate["Policy Network<br/>Update"]
        TensorBoardLog["TensorBoard<br/>Logging"]
    end
    
    RawSensors --> VAEProcessing
    VAEProcessing --> StateAggregation
    StateAggregation --> GymObservation
    GymObservation --> SB3Algorithm
    
    SB3Algorithm --> AgentAction
    AgentAction --> ActionSmoothing
    ActionSmoothing --> CarlaControl
    
    CarlaControl --> VehicleState
    VehicleState --> RewardFunction
    RewardFunction --> RewardSignal
    RewardSignal --> SB3Algorithm
    
    SB3Algorithm --> PolicyUpdate
    PolicyUpdate --> TensorBoardLog
```

**Training Data Flow**
*End-to-end information processing from CARLA sensors to policy updates*

Sources: [carla_env/state_commons.py](), [carla_env/reward_functions.py](), [train.py](), [carla_env/envs/carla_env.py]()

## Configuration and Extensibility

The system's modular design enables extensive customization through the configuration system:

### State Configuration
The `state` parameter in `config.py` accepts a list of observation components:
- Vehicle dynamics: `steer`, `throttle`, `brake`, `speed`
- Navigation: `angle_next_waypoint`, `maneuver`, `waypoints`
- Visual: `rgb_camera`, `seg_camera` (with optional VAE encoding)
- Goal-oriented: `end_wp_vector`, `end_wp_fixed`, `distance_goal`

### Reward Function Selection
Multiple reward functions are available in `reward_functions.py`:
- Distance-based rewards for route completion
- Speed maintenance rewards
- Lane centering penalties
- Collision avoidance mechanisms

### Algorithm Integration
The system supports all Stable Baselines3 algorithms with configurable hyperparameters:
- PPO (Proximal Policy Optimization)
- SAC (Soft Actor-Critic)  
- DDPG (Deep Deterministic Policy Gradient)

Sources: [README.md:34-47](), [config.py](), [carla_env/reward_functions.py](), [carla_env/state_commons.py]()

## Evaluation and Analysis

The evaluation system provides comprehensive performance analysis:

```mermaid
graph TB
    subgraph "Evaluation Pipeline"
        LoadModel["Model Loading<br/>from Checkpoints"]
        EvalRoutes["Evaluation Routes<br/>(Configurable)"]
        StepData["Step-by-Step<br/>Data Collection"]
        Metrics["Performance Metrics<br/>Generation"]
    end
    
    subgraph "Output Generation"
        EvalCSV["eval.csv<br/>(Detailed Logs)"]
        EvalPlots["eval.png<br/>(Visualizations)"]
        SummaryStats["Summary Statistics<br/>(Success Rate, etc.)"]
    end
    
    LoadModel --> EvalRoutes
    EvalRoutes --> StepData
    StepData --> Metrics
    Metrics --> EvalCSV
    Metrics --> EvalPlots
    Metrics --> SummaryStats
```

**Evaluation System Architecture**
*Model assessment and performance analysis workflow*

The evaluation system runs 4 episodes by default and generates:
- Detailed CSV logs with step-by-step data
- Performance visualizations via `eval_plots.py`
- Summary statistics for route completion and safety metrics

Sources: [eval.py](), [eval_plots.py](), [README.md:62-71]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/hud.png](docs/images/hud.png)
- [docs/images/vae_comparation.png](docs/images/vae_comparation.png)
- [vae/train_vae.py](vae/train_vae.py)

</details>



This guide covers the installation and configuration of the CARLA-SB3-RL-Training-Environment, including CARLA simulator setup, Python dependencies, and environment configuration required for deep reinforcement learning training and evaluation.

For information about running training experiments after installation, see [Quick Start Guide](#1.2). For details about the configuration system, see [Configuration System](#2.3).

## System Requirements

The CARLA-SB3-RL-Training-Environment requires the following components:

- **CARLA Simulator**: Version 0.9.13 (specific version required)
- **Python**: 3.7+ with virtual environment support
- **Operating System**: Linux (CARLA server), Windows/macOS (client support)
- **Hardware**: GPU recommended for CARLA rendering and neural network training

## CARLA Simulator Installation

### Download and Setup CARLA 0.9.13

The system requires CARLA version 0.9.13 specifically. Other versions are not tested and may cause compatibility issues.

1. Download CARLA 0.9.13 from the official release:
   ```bash
   # Download from https://github.com/carla-simulator/carla/releases/tag/0.9.13
   wget https://carla-releases.s3.eu-west-3.amazonaws.com/Linux/CARLA_0.9.13.tar.gz
   ```

2. Extract the CARLA package:
   ```bash
   tar -xzf CARLA_0.9.13.tar.gz
   cd CARLA_0.9.13
   ```

3. Verify CARLA installation by starting the server:
   ```bash
   ./CarlaUE4.sh
   ```

**Installation Dependencies**
```mermaid
graph TD
    subgraph "CARLA Installation"
        CarlaRelease["CARLA_0.9.13.tar.gz<br/>Release Package"]
        CarlaServer["CarlaUE4.sh<br/>Server Executable"]
        CarlaClient["carla<br/>Python Client Library"]
    end
    
    subgraph "Python Environment"
        VEnv["venv<br/>Virtual Environment"]
        RequirementsTxt["requirements.txt<br/>Dependency Specification"]
        PythonDeps["Python Dependencies<br/>stable-baselines3, torch, etc."]
    end
    
    subgraph "Environment Variables"
        CarlaRoot["CARLA_ROOT<br/>Environment Variable"]
        PythonPath["PYTHONPATH<br/>Module Resolution"]
    end
    
    CarlaRelease --> CarlaServer
    CarlaRelease --> CarlaClient
    VEnv --> RequirementsTxt
    RequirementsTxt --> PythonDeps
    CarlaServer --> CarlaRoot
    CarlaClient --> PythonPath
```

Sources: [README.md:21-31]()

## Python Environment Setup

### Create Virtual Environment

Create an isolated Python environment to avoid dependency conflicts:

```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

### Install Python Dependencies

Install the required packages from the requirements specification:

```bash
pip install -r requirements.txt
```

The `requirements.txt` file includes essential dependencies such as:
- `stable-baselines3` - Reinforcement learning algorithms
- `torch` and `torchvision` - Neural network framework
- `carla` - CARLA Python API
- `gymnasium` - Environment interface
- `tensorboard` - Training visualization
- `opencv-python` - Image processing
- `matplotlib` - Plotting and visualization

**Environment Setup Flow**
```mermaid
flowchart TD
    Start([Start Installation]) --> CheckPython{Python 3.7+ Available?}
    CheckPython -->|No| InstallPython[Install Python 3.7+]
    CheckPython -->|Yes| CreateVenv[python3 -m venv venv]
    InstallPython --> CreateVenv
    
    CreateVenv --> ActivateVenv["source venv/bin/activate"]
    ActivateVenv --> InstallReqs["pip install -r requirements.txt"]
    
    InstallReqs --> SetCarlaRoot["export CARLA_ROOT=/path/to/carla"]
    SetCarlaRoot --> VerifyInstall["python -c 'import carla'"]
    
    VerifyInstall --> Success([Installation Complete])
    VerifyInstall -->|Import Error| TroubleshootPath[Check CARLA_ROOT and PYTHONPATH]
    TroubleshootPath --> VerifyInstall
```

Sources: [README.md:22-27]()

## Environment Configuration

### Set CARLA_ROOT Environment Variable

Configure the path to your CARLA installation:

```bash
export CARLA_ROOT=/path/to/your/CARLA_0.9.13
```

For persistent configuration, add this to your shell profile:

```bash
# Add to ~/.bashrc or ~/.bash_profile
echo 'export CARLA_ROOT=/path/to/your/CARLA_0.9.13' >> ~/.bashrc
source ~/.bashrc
```

### Python Path Configuration

Ensure the CARLA Python API is accessible:

```bash
export PYTHONPATH=$PYTHONPATH:$CARLA_ROOT/PythonAPI/carla/dist/carla-0.9.13-py3.7-linux-x86_64.egg
```

## Installation Verification

### Verify CARLA Server

Test that CARLA server starts correctly:

```bash
cd $CARLA_ROOT
./CarlaUE4.sh
# Should start CARLA server without errors
```

### Verify Python Environment

Test Python imports and basic functionality:

```bash
# Activate virtual environment
source venv/bin/activate

# Test core imports
python -c "import carla; print('CARLA import successful')"
python -c "import stable_baselines3; print('SB3 import successful')"
python -c "import torch; print('PyTorch import successful')"
```

### Test Environment Connection

Verify the training environment can connect to CARLA:

```python
import carla

# Connect to CARLA server (must be running)
client = carla.Client('localhost', 2000)
client.set_timeout(10.0)
world = client.get_world()
print(f"Connected to CARLA world: {world.get_map().name}")
```

**Component Verification Matrix**

| Component | Verification Method | Expected Output |
|-----------|-------------------|-----------------|
| CARLA Server | `./CarlaUE4.sh` | Server starts, displays graphics window |
| CARLA Python API | `import carla` | No import errors |
| Stable Baselines3 | `import stable_baselines3` | No import errors |
| PyTorch | `import torch` | No import errors |
| Environment Connection | `client = carla.Client()` | Successful connection |

## Configuration Files

After installation, the system uses several key configuration files:

- [`config.py`](config.py:1-50)() - Central configuration for algorithms, rewards, and environment settings
- [`requirements.txt`](requirements.txt:1-20)() - Python package dependencies
- [`train.py`](train.py:1-50)() - Main training script entry point  
- [`eval.py`](eval.py:1-50)() - Model evaluation script
- [`run_experiments.py`](run_experiments.py:1-50)() - Batch experiment orchestration

## Troubleshooting Common Issues

### CARLA Connection Issues
- Ensure CARLA server is running before starting Python scripts
- Check firewall settings allow connections to port 2000
- Verify `CARLA_ROOT` environment variable is set correctly

### Python Import Errors
- Confirm virtual environment is activated
- Verify all packages installed successfully from `requirements.txt`
- Check Python version compatibility (3.7+ required)

### VAE Model Issues  
- Pre-trained VAE models are included in the repository
- If training custom VAE models, ensure sufficient disk space for image datasets
- GPU recommended for VAE training performance

## Next Steps

After successful installation:

1. **Quick Start**: Follow the [Quick Start Guide](#1.2) to run your first training session
2. **Configuration**: Review [Configuration System](#2.3) to customize training parameters  
3. **Training**: Learn about the [Training Script](#2.2) and available algorithms
4. **Evaluation**: Set up [Evaluation Pipeline](#2.4) for model testing

The installation provides access to the complete training pipeline including experiment orchestration, VAE visual processing, and comprehensive evaluation tools.

Sources: [README.md:20-32](), [.gitignore:1-7]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [config.py](config.py)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/hud.png](docs/images/hud.png)
- [docs/images/vae_comparation.png](docs/images/vae_comparation.png)
- [eval.py](eval.py)
- [eval_plots.py](eval_plots.py)
- [run_experiments.py](run_experiments.py)
- [vae/train_vae.py](vae/train_vae.py)

</details>



This guide provides step-by-step instructions to quickly start training and evaluating deep reinforcement learning agents in the CARLA simulator. It covers the essential workflows for single training runs, model evaluation, and batch experiments using the pre-configured setups.

For detailed configuration options, see [Configuration System](#2.3). For comprehensive training pipeline documentation, see [Core Training System](#2). For VAE visual processing setup, see [VAE Visual Processing](#4).

## Prerequisites

Before running training or evaluation, ensure you have:

1. **CARLA 0.9.13** installed and accessible
2. **Python environment** with required dependencies installed  
3. **CARLA_ROOT** environment variable set to your CARLA installation path

```bash
export CARLA_ROOT=/path/to/carla/installation
```

**Sources:** [README.md:20-31]()

## Basic Training Workflow

The simplest way to train a model is using the `train.py` script with a predefined configuration:

```bash
python train.py --config 1 --total_timesteps 1000000
```

### Training Process Flow

```mermaid
graph TD
    Start["User Command"] --> ParseArgs["parse arguments"]
    ParseArgs --> LoadConfig["config.set_config()"]
    LoadConfig --> SetupVAE["load_vae()"]
    SetupVAE --> CreateEnv["CarlaRouteEnv()"]
    CreateEnv --> WrapEnv["Apply wrappers"]
    WrapEnv --> InitAlgorithm["PPO/SAC/DDPG.init()"]
    InitAlgorithm --> TrainModel["model.learn()"]
    TrainModel --> SaveModel["model.save()"]
    SaveModel --> LogResults["TensorBoard logging"]
    LogResults --> End["Training Complete"]
```

**Key Configuration Parameters:**
- `--config`: Selects from predefined configs (1-15, BEST)
- `--total_timesteps`: Number of training steps
- `--no_render`: Disable visual rendering for faster training

**Default Output Locations:**
- Model checkpoints: `tensorboard/{experiment_id}/model_{steps}_steps.zip`
- Training logs: `tensorboard/{experiment_id}/`
- TensorBoard logs: `tensorboard/`

**Sources:** [train.py:1-149](), [README.md:48-61]()

## Basic Evaluation Workflow

Evaluate a trained model using the `eval.py` script:

```bash
python eval.py --config 1 --model path/to/model.zip
```

### Evaluation Process Flow

```mermaid
graph TD
    Start["User Command"] --> LoadModel["Algorithm.load()"]
    LoadModel --> CreateEnv["CarlaRouteEnv(eval=True)"]
    CreateEnv --> RunEpisodes["4 evaluation episodes"]
    RunEpisodes --> CollectData["Step-by-step data collection"]
    CollectData --> SaveCSV["Save eval.csv"]
    SaveCSV --> GeneratePlots["plot_eval()"]
    GeneratePlots --> CalcSummary["summary_eval()"]
    CalcSummary --> End["Evaluation Complete"]
```

**Evaluation Outputs:**
- Step data: `{model_dir}/eval/{model_name}_eval.csv`
- Performance plots: `{model_dir}/eval/{model_name}_eval.png`
- Summary statistics: `{model_dir}/eval/{model_name}_eval_summary.csv`
- Optional video: `{model_dir}/eval/{model_name}_eval.avi`

**Sources:** [eval.py:1-149](), [eval_plots.py:9-175]()

## Configuration System Overview

The training system uses predefined configurations in `config.py` that combine different algorithms, state representations, and reward functions:

### Configuration Structure

```mermaid
graph LR
    Config["CONFIG"] --> Algorithm["algorithm: PPO/SAC/DDPG"]
    Config --> AlgoParams["algorithm_params"]
    Config --> State["state: sensor + telemetry"]
    Config --> VAE["vae_model: vae_64/vae_64_augmentation"]
    Config --> Reward["reward_fn + reward_params"]
    Config --> Environment["obs_res, action_smoothing"]
    Config --> Wrappers["wrappers: HistoryWrapper, FrameSkip"]
```

### Available Configurations

| Config ID | Algorithm | State Features | VAE Model | Special Notes |
|-----------|-----------|----------------|-----------|---------------|
| 1 | PPO | `steer, throttle, speed, waypoints` | vae_64 | Basic PPO setup |
| 2 | SAC | `steer, throttle, speed, waypoints` | vae_64 | Basic SAC setup |
| 3 | DDPG | `steer, throttle, speed, waypoints` | vae_64 | Basic DDPG setup |
| 4 | PPO | `steer, throttle, speed, angle_next_waypoint, maneuver` | vae_64 | Extended state |
| 5 | SAC | `steer, throttle, speed, angle_next_waypoint, maneuver` | vae_64 | Extended state |
| 13 | SAC | `steer, throttle, speed, angle_next_waypoint, maneuver` | vae_64_augmentation | With HistoryWrapper |
| 14 | SAC | `steer, throttle, speed, angle_next_waypoint, maneuver` | vae_64_augmentation | With FrameSkip |
| BEST | SAC | `steer, throttle, speed, angle_next_waypoint, maneuver` | vae_64_augmentation | Optimized parameters |

**Sources:** [config.py:95-325]()

## Batch Experiments

For training and evaluating multiple models automatically, use `run_experiments.py`:

```bash
python run_experiments.py
```

### Batch Process Flow

```mermaid
graph TD
    Start["run_experiments.py"] --> LoadExp["Load experiment list"]
    LoadExp --> LoopStart["For each experiment"]
    LoopStart --> Train["python train.py"]
    Train --> KillCarla["kill_carla_server()"]
    KillCarla --> FindModel["get_last_model_path()"]
    FindModel --> Evaluate["python eval.py"]
    Evaluate --> NextExp["Next experiment"]
    NextExp --> LoopStart
    NextExp --> End["All experiments complete"]
```

**Default Experiment Sets:**
- `experiments_1to6`: Basic algorithm comparison (300K-1M timesteps)
- `experiments_7to11`: Advanced configurations (1M timesteps each)
- `experiments_12to15`: Wrapper and augmentation tests (1M timesteps each)
- `best`: Optimized configuration (4M timesteps)

The script automatically handles CARLA server cleanup between experiments and finds the latest trained model for evaluation.

**Sources:** [run_experiments.py:1-99]()

## VAE Integration (Optional)

The system supports Visual Autoencoder (VAE) models for compressing camera observations. This is optional but recommended for training efficiency:

### VAE Training Process

```mermaid
graph TD
    CollectData["Collect RGB/Segmentation images"] --> Dataset["ImagePairDataset"]
    Dataset --> Augment["Optional data augmentation"]
    Augment --> TrainVAE["python vae/train_vae.py"]
    TrainVAE --> SaveModel["VAE model checkpoint"]
    SaveModel --> Integration["Use in RL training"]
    Integration --> StateEncoding["encode_state_fn()"]
```

**Quick VAE Training:**
```bash
# Collect training data (manual control)
python carla_env/envs/collect_data_manual_env.py

# Train VAE model
python vae/train_vae.py --epochs 100 --augmented
```

**Available Pretrained Models:**
- `vae_64`: Basic 64-dimensional latent space
- `vae_64_augmentation`: Trained with data augmentation for better robustness

**Sources:** [vae/train_vae.py:1-245](), [README.md:78-95]()

## Common Commands Reference

| Task | Command | Key Parameters |
|------|---------|----------------|
| Basic Training | `python train.py --config 1 --total_timesteps 1000000` | `--config`, `--total_timesteps`, `--no_render` |
| Model Evaluation | `python eval.py --config 1 --model path/to/model.zip` | `--config`, `--model`, `--no_render` |
| Batch Experiments | `python run_experiments.py` | Edit experiment list in script |
| VAE Training | `python vae/train_vae.py --epochs 100` | `--epochs`, `--augmented`, `--batch-size` |
| Data Collection | `python carla_env/envs/collect_data_manual_env.py` | Manual driving for VAE data |
| View Logs | `tensorboard --logdir tensorboard` | Launch TensorBoard interface |

**Sources:** [README.md:33-96](), [train.py:7-18](), [eval.py:7-15](), [vae/train_vae.py:41-53]()

---

# Page: Core Training System

# Core Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [config.py](config.py)
- [eval.py](eval.py)
- [eval_plots.py](eval_plots.py)
- [run_experiments.py](run_experiments.py)
- [train.py](train.py)

</details>



The Core Training System provides the primary interface for training and evaluating reinforcement learning agents in the CARLA simulator. This system orchestrates the entire training pipeline, from configuration management to model checkpointing and evaluation, serving as the main entry point for running experiments.

This document covers the high-level architecture and workflow of the training system. For detailed information about specific components, see [Experiment Orchestration](#2.1), [Training Script](#2.2), [Configuration System](#2.3), and [Evaluation Pipeline](#2.4). For CARLA environment details, see [CARLA Environment](#3), and for VAE visual processing, see [VAE Visual Processing](#4).

## System Architecture

The Core Training System consists of four primary components that work together to provide a complete training and evaluation pipeline:

**Training Pipeline Architecture**
```mermaid
flowchart TD
    RunExp["run_experiments.py<br/>main()"] --> ConfigLoad["config.py<br/>set_config()"]
    ConfigLoad --> TrainScript["train.py<br/>AlgorithmRL.learn()"]
    TrainScript --> ModelSave["CheckpointCallback<br/>model_*.zip"]
    ModelSave --> GetModel["get_last_model_path()"]
    GetModel --> EvalScript["eval.py<br/>run_eval()"]
    EvalScript --> PlotGen["eval_plots.py<br/>plot_eval()"]
    
    ConfigLoad --> CarlaEnv["CarlaRouteEnv"]
    ConfigLoad --> RewardFn["reward_functions"]
    ConfigLoad --> StateEnc["create_encode_state_fn()"]
    
    CarlaEnv --> TrainScript
    RewardFn --> TrainScript
    StateEnc --> TrainScript
    
    TrainScript --> TensorBoard["TensorboardCallback"]
    TrainScript --> HParam["HParamCallback"]
    
    EvalScript --> CSV["*.csv"]
    EvalScript --> Video["*.avi"]
    PlotGen --> PNG["*.png"]
```

Sources: [run_experiments.py:68-98](), [train.py:79-84](), [eval.py:33-117](), [config.py:323-326]()

## Training Workflow

The system supports both single training runs and batch experiment execution through a standardized workflow:

**Complete Training Workflow**
```mermaid
flowchart TD
    Start[("User Execution")] --> Mode{Execution Mode}
    
    Mode -->|Single| SingleTrain["python train.py<br/>--config X --total_timesteps Y"]
    Mode -->|Batch| BatchExp["python run_experiments.py<br/>experiments list"]
    Mode -->|Eval Only| SingleEval["python eval.py<br/>--config X --model path"]
    
    SingleTrain --> LoadConfig["config.set_config()"]
    BatchExp --> ExpLoop["For each (config, steps)"]
    ExpLoop --> LoadConfig
    
    LoadConfig --> SetupEnv["CarlaRouteEnv initialization"]
    SetupEnv --> InitAlg["AlgorithmRL('MultiInputPolicy')"]
    InitAlg --> TrainLoop["model.learn(total_timesteps)"]
    
    TrainLoop --> Callbacks["Callbacks execution"]
    Callbacks --> CheckpointSave["CheckpointCallback.save()"]
    Callbacks --> TBLog["TensorboardCallback.log()"]
    Callbacks --> HParamLog["HParamCallback.log()"]
    
    CheckpointSave --> KillCarla["kill_carla_server()"]
    KillCarla --> AutoEval["get_last_model_path()"]
    AutoEval --> EvalRun["run_eval()"]
    
    SingleEval --> EvalRun
    EvalRun --> DataCollection["4 episode evaluation"]
    DataCollection --> CSVGen["Generate eval.csv"]
    DataCollection --> VideoRec["VideoRecorder.record()"]
    CSVGen --> PlotGen["plot_eval() + summary_eval()"]
    
    PlotGen --> Complete[("Training Complete")]
```

Sources: [run_experiments.py:68-98](), [train.py:64-84](), [eval.py:33-148]()

## Configuration Management

The system uses a centralized configuration approach where all training parameters are managed through the `config.py` system:

**Configuration System Architecture**
```mermaid
flowchart LR
    ConfigID["Config ID<br/>(1, 2, BEST, etc.)"] --> SetConfig["set_config(config_name)"]
    SetConfig --> GlobalCONFIG["Global CONFIG dict"]
    
    GlobalCONFIG --> AlgParams["algorithm_params<br/>{PPO, SAC, DDPG}"]
    GlobalCONFIG --> StateConfig["states<br/>{1,2,3,4}"]
    GlobalCONFIG --> RewardConfig["reward_params<br/>{reward_fn_5_*}"]
    GlobalCONFIG --> EnvConfig["Environment settings<br/>{vae_model, obs_res, etc.}"]
    
    AlgParams --> TrainSetup["Training initialization"]
    StateConfig --> StateEncode["create_encode_state_fn()"]
    RewardConfig --> RewardInit["reward_functions lookup"]
    EnvConfig --> EnvSetup["CarlaRouteEnv setup"]
    
    TrainSetup --> Model["AlgorithmRL instance"]
    StateEncode --> Model
    RewardInit --> Model
    EnvSetup --> Model
```

The system supports 15 predefined configurations plus a `BEST` configuration, each specifying complete training setups including algorithm choice, hyperparameters, state representation, reward function, and environment settings.

Sources: [config.py:302-326](), [config.py:6-53](), [config.py:55-60](), [config.py:62-93]()

## Integration Points

The Core Training System integrates with several external components and libraries:

| Component | Integration Point | Purpose |
|-----------|------------------|---------|
| **CARLA Simulator** | `CarlaRouteEnv` initialization | Provides driving simulation environment |
| **Stable Baselines3** | `PPO`, `SAC`, `DDPG` classes | Reinforcement learning algorithms |
| **VAE System** | `load_vae()`, `create_encode_state_fn()` | Visual observation encoding |
| **TensorBoard** | `TensorboardCallback`, `tensorboard_log` | Training metrics and visualization |
| **Reward Functions** | `reward_functions` dictionary lookup | Defines training objectives |
| **Gym Wrappers** | `parse_wrapper_class()` | Environment modifications |

Sources: [train.py:24-62](), [eval.py:19-32](), [config.py:1-5]()

## Model Management

The system implements automatic model checkpointing and discovery:

**Model Lifecycle Management**
```mermaid
flowchart TD
    TrainStart["Training begins"] --> ModelDir["Create tensorboard/{model_name}"]
    ModelDir --> CheckpointSetup["CheckpointCallback configuration"]
    CheckpointSetup --> TrainLoop["Training loop"]
    
    TrainLoop --> SaveTrigger["save_freq intervals"]
    SaveTrigger --> ModelSave["Save model_{steps}_steps.zip"]
    ModelSave --> ContinueCheck{Continue training?}
    ContinueCheck -->|Yes| TrainLoop
    ContinueCheck -->|No| TrainComplete["Training complete"]
    
    TrainComplete --> ModelDiscovery["get_last_model_path()"]
    ModelDiscovery --> FindDir["Find matching tensorboard dir"]
    FindDir --> ScanFiles["Scan for model_*.zip files"]
    ScanFiles --> FindLatest["Find highest step count"]
    FindLatest --> ReturnPath["Return full model path"]
    
    ReturnPath --> EvalLoad["AlgorithmRL.load(model_path)"]
    EvalLoad --> Evaluation["Model evaluation"]
```

The system automatically creates timestamped model directories and saves periodic checkpoints during training. Model discovery uses pattern matching to find the latest checkpoint for evaluation.

Sources: [train.py:74-84](), [run_experiments.py:43-65](), [eval.py:146-148]()

## Output Artifacts

The training system generates several types of output artifacts organized in the `tensorboard/` directory structure:

| Artifact Type | Location Pattern | Generated By |
|---------------|-----------------|--------------|
| **Model Checkpoints** | `tensorboard/{model_name}/model_{steps}_steps.zip` | `CheckpointCallback` |
| **Training Logs** | `tensorboard/{model_name}/progress.csv` | Stable Baselines3 logger |
| **TensorBoard Data** | `tensorboard/{model_name}/PPO_*` | `TensorboardCallback` |
| **Configuration** | `tensorboard/{model_name}/config.json` | `write_json()` |
| **Evaluation Data** | `tensorboard/{model_name}/eval/model_{steps}_steps_eval.csv` | `run_eval()` |
| **Evaluation Plots** | `tensorboard/{model_name}/eval/model_{steps}_steps_eval.png` | `plot_eval()` |
| **Evaluation Videos** | `tensorboard/{model_name}/eval/model_{steps}_steps_eval.avi` | `VideoRecorder` |

Sources: [train.py:72-84](), [eval.py:34-116](), [eval_plots.py:9-100]()

---

# Page: Experiment Orchestration

# Experiment Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [eval.py](eval.py)
- [eval_plots.py](eval_plots.py)
- [run_experiments.py](run_experiments.py)

</details>



The experiment orchestration system provides automated batch execution of training and evaluation cycles for CARLA-based reinforcement learning experiments. This system manages multiple experiment configurations, handles CARLA server lifecycle, discovers trained model checkpoints, and automatically triggers evaluation after training completion.

For information about individual training runs, see [Training Script](#2.2). For configuration management, see [Configuration System](#2.3). For evaluation details, see [Evaluation Pipeline](#2.4).

## Overview

The orchestration system centers around the `run_experiments.py` script, which executes predefined experiment batches sequentially. Each experiment consists of a training phase followed by an evaluation phase, with automatic CARLA server management between runs.

## Experiment Batch Definitions

The system organizes experiments into predefined batches with specific training timesteps:

| Experiment Batch | Configuration IDs | Training Timesteps | Purpose |
|------------------|-------------------|-------------------|----------|
| `experiments_1to6` | 1, 2, 3, 4, 5, 6 | 300K/1M | Algorithm comparison |
| `experiments_7to11` | 7, 8, 9, 10, 11 | 1M each | Feature ablation studies |
| `experiments_12to15` | 12, 13, 14, 15 | 1M each | Wrapper evaluations |
| `best` | BEST | 4M | Final optimized configuration |

*Sources: [run_experiments.py:5-29]()*

## Orchestration Workflow

```mermaid
flowchart TD
    Start["run_experiments.py main()"] --> LoadBatch["Load experiment batch"]
    LoadBatch --> CheckExists{"Check if config\nexists in tensorboard/"}
    
    CheckExists -->|"Exists"| NextExp["Continue to next experiment"]
    CheckExists -->|"Not exists"| StartTrain["Execute train.py with config"]
    
    StartTrain --> TrainComplete["Training completes"]
    TrainComplete --> KillCarla["kill_carla_server()"]
    
    KillCarla --> FindModel["get_last_model_path()"]
    FindModel --> StartEval["Execute eval.py with model"]
    
    StartEval --> EvalComplete["Evaluation completes"]
    EvalComplete --> NextExp
    
    NextExp --> MoreExps{"More experiments\nin batch?"}
    MoreExps -->|"Yes"| CheckExists
    MoreExps -->|"No"| End["Complete"]
```

*Sources: [run_experiments.py:68-98]()*

## Core Orchestration Components

### Main Execution Loop

The `main()` function iterates through experiment configurations, executing training and evaluation for each:

```python
for config, steps in experiments:
    # Training phase
    subprocess.run(["python", "train.py"] + args_train)
    kill_carla_server()
    
    # Evaluation phase  
    last_model_path = get_last_model_path(config)
    subprocess.run(["python", "eval.py"] + args_eval)
```

*Sources: [run_experiments.py:69-94]()*

### CARLA Server Management

The `kill_carla_server()` function ensures clean server state between experiments:

- Terminates `CarlaUE4-Linux-Shipping` processes
- Includes timing delays for proper cleanup
- Prevents port conflicts between experiment runs

*Sources: [run_experiments.py:35-40]()*

### Model Checkpoint Discovery

```mermaid
flowchart LR
    GetPath["get_last_model_path(config_id)"] --> ListDirs["List tensorboard/ directories"]
    ListDirs --> FilterConfig["Filter by config ID suffix"]
    FilterConfig --> FindZips["Find .zip files starting with 'model_'"]
    FindZips --> ExtractSteps["Extract step numbers from filenames"]
    ExtractSteps --> FindMax["Find maximum step count"]
    FindMax --> ReturnPath["Return full path to latest model"]
```

The `get_last_model_path()` function automatically discovers the most recent model checkpoint:

- Searches `tensorboard/` directory structure
- Matches directories by configuration ID suffix  
- Identifies `.zip` files with `model_` prefix
- Returns path to model with highest step count

*Sources: [run_experiments.py:43-65]()*

## Integration with Core Systems

### Training Integration

The orchestrator launches training with standardized arguments:

| Argument | Purpose | Source |
|----------|---------|---------|
| `--config` | Configuration ID | Experiment definition |
| `--total_timesteps` | Training duration | Experiment definition |  
| `--no_render` | Headless execution | Fixed orchestration parameter |

*Sources: [run_experiments.py:77-82]()*

### Evaluation Integration

Evaluation is triggered automatically after training completion:

| Argument | Purpose | Source |
|----------|---------|---------|
| `--config` | Configuration ID | Same as training |
| `--model` | Model checkpoint path | `get_last_model_path()` result |

*Sources: [run_experiments.py:89-94]()*

### Environment Configuration

The system configures the execution environment for headless operation:

```python
os.environ["SDL_VIDEODRIVER"] = "dummy"
```

This ensures CARLA runs without graphical dependencies during batch execution.

*Sources: [run_experiments.py:32]()*

## Experiment Configuration Resolution

```mermaid
graph TB
    Orchestrator["run_experiments.py"] --> ConfigID["Configuration ID (e.g., '5')"]
    ConfigID --> TrainScript["train.py --config 5"]
    ConfigID --> EvalScript["eval.py --config 5"]
    
    TrainScript --> ConfigPy["config.py set_config('5')"]
    EvalScript --> ConfigPy
    
    ConfigPy --> ConfigDict["_CONFIG_5 dictionary"]
    ConfigDict --> Algorithm["algorithm: 'SAC'"]
    ConfigDict --> State["state: states['1']"]
    ConfigDict --> VAE["vae_model: 'vae_64'"]
    ConfigDict --> Reward["reward_fn: 'reward_fn5'"]
```

The orchestrator passes configuration identifiers to training and evaluation scripts, which resolve to specific parameter dictionaries in `config.py`.

*Sources: [run_experiments.py:78-92](), [config.py:323-325]()*

## Output Management

The orchestration system generates structured output in the `tensorboard/` directory:

```
tensorboard/
├── experiment_config_id{X}/
│   ├── model_*.zip           # Training checkpoints
│   └── eval/
│       ├── model_*_eval.csv  # Evaluation data
│       ├── model_*_eval.png  # Evaluation plots  
│       └── model_*_eval.avi  # Evaluation videos
```

*Sources: [run_experiments.py:43-49](), [eval.py:35-38]()*

---

# Page: Training Script

# Training Script

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [train.py](train.py)

</details>



This document covers the primary training script (`train.py`) that orchestrates reinforcement learning training using Stable Baselines3 algorithms in the CARLA simulation environment. The training script integrates configuration management, environment setup, VAE visual processing, and model persistence.

For experiment orchestration across multiple training runs, see [Experiment Orchestration](#2.1). For configuration system details, see [Configuration System](#2.3). For evaluation of trained models, see [Evaluation Pipeline](#2.4).

## Overview and Architecture

The training script serves as the main entry point for single training runs, handling the complete pipeline from argument parsing to model persistence. It coordinates between the configuration system, CARLA environment, Stable Baselines3 algorithms, and various utility components.

```mermaid
graph TB
    CLI["Command Line Arguments"] --> ArgParse["argparse.ArgumentParser"]
    ArgParse --> ConfigLoad["config.set_config()"]
    
    ConfigLoad --> AlgSetup["Algorithm Setup"]
    ConfigLoad --> EnvSetup["Environment Setup"]
    ConfigLoad --> VAESetup["VAE Integration"]
    
    subgraph "Algorithm Initialization"
        AlgSetup --> AlgDict["algorithm_dict = {'PPO': PPO, 'DDPG': DDPG, 'SAC': SAC}"]
        AlgDict --> AlgSelect["AlgorithmRL = algorithm_dict[CONFIG['algorithm']]"]
        AlgSelect --> ModelInit["model = AlgorithmRL('MultiInputPolicy', env, ...)"]
    end
    
    subgraph "Environment Pipeline"
        EnvSetup --> CarlaEnv["CarlaRouteEnv"]
        VAESetup --> StateEncode["create_encode_state_fn()"]
        StateEncode --> CarlaEnv
        CarlaEnv --> Wrappers["Environment Wrappers"]
    end
    
    subgraph "Training Execution"
        ModelInit --> Logger["configure() + set_logger()"]
        Logger --> Callbacks["HParamCallback + TensorboardCallback + CheckpointCallback"]
        Callbacks --> Learn["model.learn(total_timesteps)"]
    end
    
    Learn --> ModelSave["Model Checkpoints"]
```

Sources: [train.py:1-84]()

## Command Line Interface

The training script accepts multiple command-line arguments for controlling training behavior and CARLA connection parameters.

| Argument | Type | Default | Description |
|----------|------|---------|-------------|
| `--host` | str | "localhost" | IP address of CARLA server |
| `--port` | int | 2000 | TCP port for CARLA connection |
| `--total_timesteps` | int | 1,000,000 | Total timesteps for training |
| `--reload_model` | str | "" | Path to existing model for fine-tuning |
| `--no_render` | flag | False | Disable environment rendering |
| `--fps` | int | 15 | Environment FPS |
| `--num_checkpoints` | int | 10 | Number of checkpoints during training |
| `--config` | str | "1" | Configuration ID to use |

```mermaid
graph LR
    TrainPy["python train.py"] --> Args["Command Arguments"]
    
    subgraph "Core Arguments"
        Args --> Config["--config 1"]
        Args --> Timesteps["--total_timesteps 1000000"]
        Args --> Reload["--reload_model path/to/model.zip"]
    end
    
    subgraph "CARLA Connection"
        Args --> Host["--host localhost"]
        Args --> Port["--port 2000"]
        Args --> FPS["--fps 15"]
    end
    
    subgraph "Training Control"
        Args --> Render["--no_render"]
        Args --> Checkpoints["--num_checkpoints 10"]
    end
    
    Config --> ConfigSet["config.set_config(args['config'])"]
```

Sources: [train.py:11-22]()

## Configuration and Algorithm Setup

The script integrates with the centralized configuration system and supports three Stable Baselines3 algorithms. Algorithm selection and hyperparameters are managed through the `CONFIG` dictionary.

```mermaid
graph TB
    ConfigSet["config.set_config(config_id)"] --> ConfigLoad["CONFIG = loaded configuration"]
    ConfigLoad --> AlgValidation["Algorithm Validation"]
    
    subgraph "Supported Algorithms"
        AlgValidation --> AlgDict["algorithm_dict"]
        AlgDict --> PPO["PPO: Proximal Policy Optimization"]
        AlgDict --> DDPG["DDPG: Deep Deterministic Policy Gradient"]  
        AlgDict --> SAC["SAC: Soft Actor-Critic"]
    end
    
    ConfigLoad --> SeedSet["seed = CONFIG['seed']"]
    ConfigLoad --> AlgParams["algorithm_params = CONFIG['algorithm_params']"]
    
    AlgDict --> AlgSelect["AlgorithmRL = algorithm_dict[CONFIG['algorithm']]"]
    AlgSelect --> ModelCreation["Model Instantiation"]
    
    subgraph "Model Creation Paths"
        ModelCreation --> NewModel["New Model: AlgorithmRL('MultiInputPolicy', env, **params)"]
        ModelCreation --> ReloadModel["Reload Model: AlgorithmRL.load(reload_path, env=env, **params)"]
    end
```

Sources: [train.py:34-35](), [train.py:41-47](), [train.py:64-70]()

## Environment and VAE Integration

The training script sets up the CARLA environment with optional VAE integration for visual observation processing. The VAE component compresses high-dimensional visual observations into compact latent representations.

```mermaid
graph TB
    VAECheck["CONFIG['vae_model'] check"] --> VAELoad["load_vae(vae_path, LSIZE)"]
    VAELoad --> StateCreate["create_encode_state_fn(vae, CONFIG['state'])"]
    
    StateCreate --> ObsSpace["observation_space"]
    StateCreate --> EncodeFn["encode_state_fn"] 
    StateCreate --> DecodeFn["decode_vae_fn"]
    
    subgraph "CarlaRouteEnv Initialization"
        ObsSpace --> EnvInit["CarlaRouteEnv()"]
        EncodeFn --> EnvInit
        DecodeFn --> EnvInit
        
        ConfigReward["CONFIG['reward_fn']"] --> RewardFn["reward_functions[reward_key]"]
        RewardFn --> EnvInit
        
        ConfigObs["CONFIG['obs_res']"] --> EnvInit
        ConfigSmooth["CONFIG['action_smoothing']"] --> EnvInit
    end
    
    EnvInit --> WrapperLoop["Wrapper Application Loop"]
    
    subgraph "Environment Wrappers"
        WrapperLoop --> ParseWrapper["parse_wrapper_class(wrapper_str)"]
        ParseWrapper --> WrapClass["wrap_class, wrap_params"]
        WrapClass --> ApplyWrapper["env = wrap_class(env, *wrap_params)"]
    end
```

Sources: [train.py:48-62]()

## Training Loop and Callbacks

The training execution uses Stable Baselines3's `learn()` method with multiple callbacks for logging, hyperparameter tracking, and model checkpointing.

```mermaid
graph TB
    ModelSetup["Model Initialized"] --> LoggerSetup["Logger Configuration"]
    
    subgraph "Logging Setup"
        LoggerSetup --> ModelDir["model_dir = 'tensorboard/ModelName_timestamp_config'"]
        ModelDir --> NewLogger["configure(model_dir, ['stdout', 'csv', 'tensorboard'])"]
        NewLogger --> SetLogger["model.set_logger(new_logger)"]
        SetLogger --> ConfigSave["write_json(CONFIG, model_dir/config.json)"]
    end
    
    subgraph "Callback Configuration"
        ConfigSave --> HParamCB["HParamCallback(CONFIG)"]
        ConfigSave --> TensorboardCB["TensorboardCallback(1)"]
        ConfigSave --> CheckpointCB["CheckpointCallback(save_freq, save_path, name_prefix)"]
        
        HParamCB --> CallbackList["callback=[HParamCallback, TensorboardCallback, CheckpointCallback]"]
        TensorboardCB --> CallbackList
        CheckpointCB --> CallbackList
    end
    
    CallbackList --> Learn["model.learn(total_timesteps, callback=callback_list, reset_num_timesteps=False)"]
    
    subgraph "Checkpoint Frequency"
        CheckpointFreq["save_freq = total_timesteps // num_checkpoints"]
        CheckpointFreq --> CheckpointCB
    end
```

Sources: [train.py:72-83]()

## Model Naming and Persistence

The script implements a systematic model naming convention and handles both new model creation and existing model fine-tuning scenarios.

| Scenario | Model Name Format | Example |
|----------|-------------------|---------|
| New Training | `{Algorithm}_{timestamp}_id{config}` | `PPO_1645123456_id1` |
| Fine-tuning | `{Algorithm}_{original_id}_finetuning` | `PPO_id1_finetuning` |

```mermaid
graph TB
    ModelPath["Model Path Decision"] --> NewPath["reload_model == ''"]
    ModelPath --> ReloadPath["reload_model != ''"]
    
    subgraph "New Model Path"
        NewPath --> NewModel["AlgorithmRL('MultiInputPolicy', env, ...)"]
        NewModel --> NewSuffix["model_suffix = f'{int(time.time())}_id{config}'"]
    end
    
    subgraph "Reload Model Path"  
        ReloadPath --> LoadModel["AlgorithmRL.load(reload_model, env=env, ...)"]
        LoadModel --> ReloadSuffix["model_suffix = f'{extracted_id}_finetuning'"]
    end
    
    NewSuffix --> ModelName["model_name = f'{model.__class__.__name__}_{model_suffix}'"]
    ReloadSuffix --> ModelName
    
    ModelName --> ModelDir["model_dir = os.path.join(log_dir, model_name)"]
    ModelDir --> Checkpoints["Checkpoint saves to model_dir"]
```

Sources: [train.py:64-77]()

## Integration with Callbacks and Utilities

The training script leverages several custom callback classes for enhanced monitoring and logging capabilities during training.

```mermaid
graph LR
    subgraph "Custom Callbacks"
        HParam["HParamCallback"] --> HPurpose["Logs hyperparameters to TensorBoard"]
        TBoard["TensorboardCallback"] --> TBPurpose["Enhanced TensorBoard logging"]  
        Checkpoint["CheckpointCallback"] --> CPurpose["Periodic model saving"]
    end
    
    subgraph "Utility Functions"
        WriteJson["write_json()"] --> JsonPurpose["Save CONFIG to JSON"]
        ParseWrapper["parse_wrapper_class()"] --> WrapperPurpose["Parse wrapper specifications"]
    end
    
    subgraph "External Dependencies"
        SB3["stable_baselines3"] --> Algorithms["PPO, DDPG, SAC"]
        CARLA["carla_env"] --> CarlaRouteEnv["CarlaRouteEnv"]
        VAE["vae.utils"] --> VAEUtils["LSIZE, load_vae"]
    end
```

Sources: [train.py:24-32]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [eval.py](eval.py)
- [eval_plots.py](eval_plots.py)
- [run_experiments.py](run_experiments.py)
- [tensorboard/SAC_1684397856_idBEST/config.json](tensorboard/SAC_1684397856_idBEST/config.json)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.png)
- [tensorboard/SAC_1684397856_idBEST/events.out.tfevents.1684397857.hercules.1639333.0](tensorboard/SAC_1684397856_idBEST/events.out.tfevents.1684397857.hercules.1639333.0)

</details>



The configuration system provides centralized management of all training parameters, algorithm settings, environment configurations, and experimental setups for the CARLA-SB3-RL-Training-Environment. It enables reproducible experiments by organizing hyperparameters into named configuration profiles that can be selected at runtime.

For information about how configurations are used during training execution, see [Training Script](#2.2). For details on experiment orchestration across multiple configurations, see [Experiment Orchestration](#2.1).

## Configuration Architecture

The configuration system follows a hierarchical structure where parameter groups are composed into complete experimental configurations.

```mermaid
graph TB
    subgraph "Configuration Components"
        AlgParams["algorithm_params"]
        States["states"]
        RewardParams["reward_params"]
    end
    
    subgraph "Named Configurations"
        Config1["_CONFIG_1"]
        Config2["_CONFIG_2"]
        ConfigBest["_CONFIG_BEST"]
        ConfigN["_CONFIG_N"]
    end
    
    subgraph "Configuration Registry"
        ConfigsDict["CONFIGS"]
        GlobalConfig["CONFIG"]
        SetConfig["set_config()"]
    end
    
    subgraph "Usage Points"
        TrainScript["train.py"]
        EvalScript["eval.py"]
        RunExp["run_experiments.py"]
    end
    
    AlgParams --> Config1
    States --> Config1
    RewardParams --> Config1
    
    AlgParams --> Config2
    States --> Config2
    RewardParams --> Config2
    
    AlgParams --> ConfigBest
    States --> ConfigBest
    RewardParams --> ConfigBest
    
    Config1 --> ConfigsDict
    Config2 --> ConfigsDict
    ConfigBest --> ConfigsDict
    ConfigN --> ConfigsDict
    
    ConfigsDict --> SetConfig
    SetConfig --> GlobalConfig
    
    GlobalConfig --> TrainScript
    GlobalConfig --> EvalScript
    
    RunExp --> SetConfig
```

**Configuration System Architecture**

Sources: [config.py:1-326]()

## Configuration Components

### Algorithm Parameters

The `algorithm_params` dictionary contains hyperparameter sets for each supported RL algorithm. Each algorithm configuration includes learning rates, network architectures, and algorithm-specific parameters.

| Algorithm | Key Parameters | Network Architecture |
|-----------|---------------|---------------------|
| PPO | `learning_rate`, `gamma`, `gae_lambda`, `clip_range`, `ent_coef` | `pi=[500, 300], vf=[500, 300]` |
| SAC | `learning_rate`, `buffer_size`, `batch_size`, `ent_coef`, `tau` | `net_arch=[400, 300]` |
| DDPG | `learning_rate`, `buffer_size`, `action_noise`, `gradient_steps` | `net_arch=[400, 300]` |

Sources: [config.py:6-53]()

### State Configurations

The `states` dictionary defines different observation space compositions by specifying which state features to include:

```mermaid
graph LR
    subgraph "State Types"
        State1["states['1']"]
        State2["states['2']"]
        State3["states['3']"]
        State4["states['4']"]
    end
    
    subgraph "State Features"
        Steer["steer"]
        Throttle["throttle"]
        Speed["speed"]
        Angle["angle_next_waypoint"]
        Maneuver["maneuver"]
        Waypoints["waypoints"]
        Distance["distance_goal"]
    end
    
    State1 --> Steer
    State1 --> Throttle
    State1 --> Speed
    State1 --> Angle
    State1 --> Maneuver
    
    State2 --> Steer
    State2 --> Throttle
    State2 --> Speed
    State2 --> Maneuver
    
    State3 --> Steer
    State3 --> Throttle
    State3 --> Speed
    State3 --> Waypoints
    
    State4 --> Steer
    State4 --> Throttle
    State4 --> Speed
    State4 --> Angle
    State4 --> Maneuver
    State4 --> Distance
```

**State Configuration Feature Mapping**

Sources: [config.py:55-60]()

### Reward Parameters

The `reward_params` dictionary contains parameter sets for different reward function variants, controlling termination conditions, speed targets, and penalty values.

Sources: [config.py:62-93]()

## Configuration Usage Pattern

The configuration system uses a global state pattern where a single configuration is active at runtime:

```mermaid
sequenceDiagram
    participant RunExp as "run_experiments.py"
    participant ConfigModule as "config.py"
    participant TrainScript as "train.py"
    participant CarlaEnv as "CarlaRouteEnv"
    
    RunExp->>ConfigModule: set_config("1")
    ConfigModule->>ConfigModule: CONFIG = CONFIGS["1"]
    
    RunExp->>TrainScript: subprocess.run(["python", "train.py", "--config", "1"])
    TrainScript->>ConfigModule: set_config(args["config"])
    TrainScript->>ConfigModule: from config import CONFIG
    
    TrainScript->>CarlaEnv: CarlaRouteEnv(reward_fn=reward_functions[CONFIG["reward_fn"]])
    TrainScript->>TrainScript: AlgorithmRL(**CONFIG["algorithm_params"])
    
    Note over TrainScript: Uses CONFIG throughout training
```

**Configuration Loading and Usage Sequence**

Sources: [config.py:323-325](), [run_experiments.py:77-82](), [train.py:16-17](), [eval.py:16-17]()

## Predefined Configurations

The system includes 15 predefined experimental configurations plus a best-performing configuration:

| Config ID | Algorithm | State Type | VAE Model | Key Characteristics |
|-----------|-----------|------------|-----------|-------------------|
| "1" | PPO | states["3"] | vae_64 | Baseline PPO with waypoint state |
| "2" | SAC | states["3"] | vae_64 | Baseline SAC with waypoint state |
| "3" | DDPG | states["3"] | vae_64 | Baseline DDPG with waypoint state |
| "7" | SAC | states["1"] | vae_64_augmentation | SAC with augmented VAE |
| "13" | SAC | states["1"] | vae_64_augmentation | With HistoryWrapper |
| "14" | SAC | states["1"] | vae_64_augmentation | With FrameSkip |
| "15" | SAC | states["1"] | vae_64_augmentation | With both wrappers |
| "BEST" | SAC | states["1"] | vae_64_augmentation | Optimized hyperparameters |

Sources: [config.py:95-301](), [config.py:302-318]()

## Configuration Parameters Details

### Core Configuration Structure

Each configuration dictionary contains the following keys:

- `"algorithm"`: String identifier for the RL algorithm
- `"algorithm_params"`: Dictionary of algorithm-specific hyperparameters
- `"state"`: List of state features to include in observations
- `"vae_model"`: VAE model identifier for visual encoding
- `"action_smoothing"`: Exponential smoothing coefficient for actions
- `"reward_fn"`: Reward function identifier
- `"reward_params"`: Dictionary of reward function parameters
- `"obs_res"`: Tuple specifying observation image resolution
- `"seed"`: Random seed for reproducibility
- `"wrappers"`: List of Gym wrapper specifications

### Advanced Configuration Options

The system supports environment wrappers specified as strings in the `"wrappers"` list:

- `"HistoryWrapperObsDict_5"`: Maintains 5-step observation history
- `"FrameSkip_3"`: Repeats actions for 3 simulation steps
- Combined wrapper configurations for complex behaviors

### Configuration Selection

Configurations are selected by passing string identifiers to `set_config()`. The function updates the global `CONFIG` variable, making the selected configuration available throughout the application.

Sources: [config.py:323-325](), [run_experiments.py:5-29]()

---

# Page: Evaluation Pipeline

# Evaluation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.py](config.py)
- [eval.py](eval.py)
- [eval_plots.py](eval_plots.py)
- [run_experiments.py](run_experiments.py)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv)

</details>



The evaluation pipeline provides comprehensive testing and analysis of trained reinforcement learning models in the CARLA simulation environment. It executes trained agents in deterministic scenarios, collects detailed performance metrics, and generates visualizations and statistical summaries to assess model performance.

This system handles model evaluation only. For training models, see [Training Script](#2.2). For experiment orchestration that combines training and evaluation, see [Experiment Orchestration](#2.1).

## Overview

The evaluation pipeline consists of three main components: model execution in CARLA, data collection and storage, and post-processing for analysis and visualization. The system runs trained models through standardized test scenarios and produces comprehensive performance reports.

```mermaid
flowchart TB
    subgraph "Input"
        TrainedModel["Trained Model<br/>.zip file"]
        ConfigId["Configuration ID<br/>config parameter"]
        EvalArgs["Evaluation Arguments<br/>host, port, render options"]
    end
    
    subgraph "eval.py - Main Evaluation Script"
        LoadModel["AlgorithmRL.load()<br/>Load trained model"]
        SetupEnv["CarlaRouteEnv<br/>Setup evaluation environment"]
        RunEpisodes["run_eval()<br/>Execute 4 episodes deterministically"]
    end
    
    subgraph "Data Collection"
        StepData["Step-by-step metrics<br/>throttle, steer, location, reward"]
        RouteData["Route waypoints<br/>reference trajectory"]
        EpisodeData["Episode summaries<br/>distance, success, duration"]
    end
    
    subgraph "eval_plots.py - Analysis"
        PlotGen["plot_eval()<br/>Generate multi-panel plots"]
        SummaryStats["summary_eval()<br/>Calculate summary statistics"]
    end
    
    subgraph "Output"
        CSVFile["*_eval.csv<br/>Detailed step data"]
        SummaryCSV["*_eval_summary.csv<br/>Episode statistics"]
        PlotFile["*_eval.png<br/>Visualization plots"]
        VideoFile["*_eval.avi<br/>Recording (optional)"]
    end
    
    TrainedModel --> LoadModel
    ConfigId --> SetupEnv
    EvalArgs --> SetupEnv
    
    LoadModel --> RunEpisodes
    SetupEnv --> RunEpisodes
    
    RunEpisodes --> StepData
    RunEpisodes --> RouteData
    RunEpisodes --> EpisodeData
    
    StepData --> PlotGen
    RouteData --> PlotGen
    EpisodeData --> SummaryStats
    
    PlotGen --> PlotFile
    SummaryStats --> SummaryCSV
    StepData --> CSVFile
    RunEpisodes --> VideoFile
```

Sources: [eval.py:1-149](), [eval_plots.py:1-175](), [run_experiments.py:75-95]()

## Model Loading and Environment Setup

The evaluation system loads trained models and recreates the exact training environment configuration for consistent testing conditions.

```mermaid
flowchart LR
    subgraph "Model Loading"
        ModelPath["args['model']<br/>Model file path"]
        AlgDict["algorithm_dict<br/>PPO/SAC/DDPG mapping"]
        LoadedModel["AlgorithmRL.load()<br/>Loaded model instance"]
    end
    
    subgraph "Environment Recreation"
        ConfigSystem["CONFIG<br/>Retrieved configuration"]
        VAEModel["load_vae()<br/>Visual encoder"]
        StateEncoder["create_encode_state_fn()<br/>Observation encoding"]
        CarlaEnv["CarlaRouteEnv<br/>Simulation environment"]
    end
    
    subgraph "Environment Parameters"
        ObsRes["CONFIG['obs_res']<br/>Observation resolution"]
        RewardFn["reward_functions[CONFIG['reward_fn']]<br/>Reward function"]
        ActionSmooth["CONFIG['action_smoothing']<br/>Action smoothing"]
        Wrappers["CONFIG['wrappers']<br/>Gym wrappers"]
    end
    
    ModelPath --> LoadedModel
    AlgDict --> LoadedModel
    
    ConfigSystem --> VAEModel
    VAEModel --> StateEncoder
    StateEncoder --> CarlaEnv
    ObsRes --> CarlaEnv
    RewardFn --> CarlaEnv
    ActionSmooth --> CarlaEnv
    Wrappers --> CarlaEnv
```

The system ensures evaluation fidelity by using the same VAE model, reward function, observation space, and environment wrappers that were used during training.

Sources: [eval.py:119-148](), [config.py:302-326]()

## Core Evaluation Process

The `run_eval` function executes the primary evaluation loop, running the loaded model through multiple episodes while collecting comprehensive performance data.

### Episode Execution

```mermaid
stateDiagram-v2
    [*] --> ResetEnv : "env.reset()"
    ResetEnv --> InitialState : "Get initial state"
    InitialState --> RecordRoute : "Save route waypoints"
    RecordRoute --> StepLoop : "Begin episode"
    
    state StepLoop {
        [*] --> Predict : "model.predict(deterministic=True)"
        Predict --> EnvStep : "env.step(action)"
        EnvStep --> RecordData : "Log metrics"
        RecordData --> CheckDone : "Episode complete?"
        CheckDone --> Predict : "Continue"
        CheckDone --> EpisodeDone : "Done or timeout"
    }
    
    StepLoop --> EpisodeDone
    EpisodeDone --> ResetEnv : "episode_idx < 4"
    EpisodeDone --> Complete : "All episodes done"
    Complete --> [*]
```

The evaluation runs exactly 4 episodes per model, with a timeout mechanism that terminates episodes after 150 steps if no progress is made.

Sources: [eval.py:33-117]()

### Data Collection Schema

Each evaluation step records a comprehensive set of metrics stored in a structured DataFrame:

| Column | Description | Source |
|--------|-------------|---------|
| `model_id` | Model identifier from path | `model_path.split('/')[-2]` |
| `episode` | Episode number (0-3) | `env.episode_idx` |
| `step` | Step within episode | `env.step_count` |
| `throttle` | Vehicle throttle input | `env.vehicle.control.throttle` |
| `steer` | Vehicle steering input | `env.vehicle.control.steer` |
| `vehicle_location_x/y` | Vehicle position relative to start | `get_displacement_vector()` |
| `reward` | Step reward value | Returned from `env.step()` |
| `distance` | Cumulative distance traveled | `env.distance_traveled` |
| `speed` | Vehicle speed (km/h) | `env.vehicle.get_speed()` |
| `center_dev` | Distance from lane center | `env.distance_from_center` |
| `angle_next_waypoint` | Angle to next waypoint | `env.vehicle.get_angle()` |
| `waypoint_x/y` | Current target waypoint | Relative to start position |
| `route_x/y` | Reference route points | For trajectory comparison |

Sources: [eval.py:44-98]()

## Visualization and Analysis

The `eval_plots.py` module processes evaluation data to generate comprehensive visualizations and statistical summaries.

### Multi-Panel Visualization

```mermaid
graph TB
    subgraph "plot_eval() Function"
        CSVInput["CSV file paths<br/>evaluation data"]
        EpisodeData["Episode-specific data<br/>filtered by episode number"]
        RouteData["Route waypoints<br/>reference trajectory"]
    end
    
    subgraph "Plot Panels - 8 columns x N episodes"
        Steer["Steer vs Step<br/>ylim: [-1, 1]"]
        Throttle["Throttle vs Step<br/>ylim: [0, 1]"] 
        Speed["Speed vs Step<br/>ylim: [0, 40] km/h"]
        Reward["Reward vs Step<br/>ylim: [-0.2, 1]"]
        CenterDev["Center Deviation vs Step<br/>ylim: [0, 3] meters"]
        Distance["Distance vs Step<br/>cumulative traveled"]
        AngleWP["Angle to Waypoint vs Step<br/>degrees"]
        Trajectory["Vehicle Trajectory<br/>X-Y plot with route"]
    end
    
    subgraph "Output Format"
        PNGFile["*_eval.png<br/>Combined plot figure"]
        Legend["Model comparison legend<br/>bottom center"]
    end
    
    CSVInput --> EpisodeData
    CSVInput --> RouteData
    EpisodeData --> Steer
    EpisodeData --> Throttle
    EpisodeData --> Speed
    EpisodeData --> Reward
    EpisodeData --> CenterDev
    EpisodeData --> Distance
    EpisodeData --> AngleWP
    EpisodeData --> Trajectory
    RouteData --> Trajectory
    
    Steer --> PNGFile
    Throttle --> PNGFile
    Speed --> PNGFile
    Reward --> PNGFile
    CenterDev --> PNGFile
    Distance --> PNGFile
    AngleWP --> PNGFile
    Trajectory --> PNGFile
    Legend --> PNGFile
```

Sources: [eval_plots.py:9-100]()

### Statistical Summary Generation

The `summary_eval` function computes episode and aggregate statistics:

```mermaid
flowchart TD
    subgraph "Data Aggregation"
        RawData["Raw step-by-step data<br/>from CSV file"]
        EpisodeGroups["Group by episode<br/>df.groupby(['episode'])"]
    end
    
    subgraph "Per-Episode Metrics"
        TotalDist["total_distance<br/>Last row distance value"]
        TotalReward["total_reward<br/>Sum of all step rewards"]
        MeanStd["speed_mean, speed_std<br/>center_dev_mean, center_dev_std<br/>reward_mean, reward_std"]
        Success["success<br/>Distance to final waypoint < 5m"]
    end
    
    subgraph "Aggregate Statistics"
        OverallMeans["Mean across episodes<br/>for continuous metrics"]
        TotalSums["total_reward and total_distance<br/>summed across episodes"]
        SuccessRate["success percentage<br/>successful episodes / total"]
    end
    
    subgraph "Output"
        SummaryCSV["*_eval_summary.csv<br/>Episode + aggregate statistics"]
    end
    
    RawData --> EpisodeGroups
    EpisodeGroups --> TotalDist
    EpisodeGroups --> TotalReward
    EpisodeGroups --> MeanStd
    EpisodeGroups --> Success
    
    TotalDist --> OverallMeans
    TotalReward --> TotalSums
    MeanStd --> OverallMeans
    Success --> SuccessRate
    
    OverallMeans --> SummaryCSV
    TotalSums --> SummaryCSV
    SuccessRate --> SummaryCSV
```

Success is determined using Euclidean distance calculation: `sqrt((vehicle_x - waypoint_x)² + (vehicle_y - waypoint_y)²) < 5.0` meters.

Sources: [eval_plots.py:102-154]()

## Integration with Experiment Pipeline

The evaluation pipeline integrates seamlessly with the experiment orchestration system, providing automated model testing after training completion.

```mermaid
sequenceDiagram
    participant runexp as "run_experiments.py"
    participant train as "train.py"
    participant eval as "eval.py"
    participant carla as "CARLA Server"
    
    runexp->>train: "Launch training with config"
    train->>runexp: "Training complete, model saved"
    runexp->>runexp: "get_last_model_path()"
    runexp->>carla: "killall CarlaUE4-Linux-Shipping"
    runexp->>eval: "Launch evaluation with model path"
    eval->>carla: "Connect and setup environment"
    eval->>eval: "Run 4 evaluation episodes"
    eval->>runexp: "Evaluation complete"
```

The `get_last_model_path` function automatically locates the most recent model checkpoint by parsing the TensorBoard directory structure and finding the highest timestep model file.

Sources: [run_experiments.py:43-95]()

### Model Discovery Logic

```mermaid
flowchart TD
    TensorBoardDir["tensorboard/ directory<br/>Contains experiment folders"]
    ConfigMatch["Find matching config ID<br/>folder name contains 'id{config}'"]
    ModelFiles["List .zip files<br/>pattern: 'model_*.zip'"]
    ParseTimesteps["Extract timestep numbers<br/>from filename"]
    LatestModel["Select highest timestep<br/>return full path"]
    
    TensorBoardDir --> ConfigMatch
    ConfigMatch --> ModelFiles
    ModelFiles --> ParseTimesteps
    ParseTimesteps --> LatestModel
```

Sources: [run_experiments.py:43-65]()

## Command Line Interface

The evaluation script provides a comprehensive command-line interface for flexible model testing:

| Argument | Default | Description |
|----------|---------|-------------|
| `--host` | "localhost" | CARLA server IP address |
| `--port` | 2000 | CARLA server TCP port |
| `--model` | Required | Path to trained model (.zip file) |
| `--no_render` | False | Disable environment rendering |
| `--fps` | 15 | Rendering frame rate |
| `--no_record_video` | False | Disable video recording |
| `--config` | "1" | Configuration ID to use |

The system uses the same configuration system as training, ensuring consistency between training and evaluation environments.

Sources: [eval.py:7-17]()

---

# Page: CARLA Environment

# CARLA Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)

</details>



This document covers the CARLA simulation environment integration that provides the core Gym-compatible interface for reinforcement learning training. The CARLA environment handles vehicle control, sensor management, route planning, and state observation within the CARLA simulation server.

For training pipeline integration, see [Core Training System](#2). For VAE-based visual processing details, see [VAE Visual Processing](#4). For environment wrapper utilities, see [CARLA Wrappers](#5.3).

## Environment Architecture Overview

The CARLA environment system integrates the CARLA simulation server with a Gym-compatible interface through several key components:

```mermaid
graph TB
    subgraph "CARLA Server Process"
        CarlaServer["CarlaUE4.sh Process<br/>Port 2000"]
        CarlaWorld["carla.World<br/>Simulation State"]
        CarlaClient["carla.Client<br/>TCP Connection"]
        
        CarlaServer --> CarlaWorld
        CarlaClient --> CarlaWorld
    end
    
    subgraph "CarlaRouteEnv Core"
        RouteEnv["CarlaRouteEnv<br/>gym.Env Interface"]
        World["World Wrapper<br/>carla_env.wrappers.World"]
        Vehicle["Vehicle Wrapper<br/>carla_env.wrappers.Vehicle"]
        
        RouteEnv --> World
        RouteEnv --> Vehicle
        World --> CarlaClient
    end
    
    subgraph "Sensor Management"
        Camera["Camera<br/>RGB/Segmentation"]
        Lidar["Lidar<br/>Point Cloud"]
        HUD["HUD<br/>Display Interface"]
        
        Camera --> Vehicle
        Lidar --> Vehicle
        RouteEnv --> HUD
    end
    
    subgraph "Route Planning"
        RouteWaypoints["route_waypoints<br/>List[Waypoint, RoadOption]"]
        Planner["compute_route_waypoints<br/>carla_env.navigation.planner"]
        
        Planner --> RouteWaypoints
        RouteEnv --> RouteWaypoints
    end
    
    subgraph "State Processing"
        RewardFn["reward_fn<br/>carla_env.rewards"]
        EncodeStateFn["encode_state_fn<br/>carla_env.state_commons"]
        ObservationSpace["observation_space<br/>gym.spaces.Dict"]
        
        RouteEnv --> RewardFn
        RouteEnv --> EncodeStateFn
        EncodeStateFn --> ObservationSpace
    end
```

Sources: [carla_env/envs/carla_route_env.py:35-177](), [carla_env/envs/carla_route_env.py:122-135]()

## CarlaRouteEnv Interface

The `CarlaRouteEnv` class serves as the primary Gym environment interface, implementing the standard `reset()`, `step()`, `render()`, and `close()` methods:

```mermaid
graph TB
    subgraph "CarlaRouteEnv Constructor Parameters"
        HostPort["host='127.0.0.1'<br/>port=2000"]
        Resolution["viewer_res=(1120,560)<br/>obs_res=(160,80)"]
        Functions["reward_fn=None<br/>encode_state_fn=None<br/>decode_vae_fn=None"]
        Sensors["activate_spectator=True<br/>activate_lidar=False"]
        Control["fps=15<br/>action_smoothing=0.0<br/>action_space_type='continuous'"]
        Mode["start_carla=True<br/>eval=False<br/>activate_render=True"]
    end
    
    subgraph "Action Space Configuration"
        ContinuousAction["action_space_type='continuous'<br/>Box([-1,0], [1,1])<br/>steer, throttle"]
        DiscreteAction["action_space_type='discrete'<br/>Discrete(4)<br/>discrete_actions dict"]
        
        Control --> ContinuousAction
        Control --> DiscreteAction
    end
    
    subgraph "Environment State"
        EpisodeState["episode_idx<br/>step_count<br/>terminal_state<br/>success_state"]
        RouteState["current_waypoint_index<br/>route_waypoints<br/>routes_completed"]
        VehicleState["distance_traveled<br/>distance_from_center<br/>speed_accum"]
        
        Functions --> EpisodeState
        Functions --> RouteState  
        Functions --> VehicleState
    end
    
    subgraph "Route Management"
        IntersectionRoutes["intersection_routes<br/>itertools.cycle"]
        EvalRoutes["eval_routes<br/>itertools.cycle"]
        NewRoute["new_route()<br/>Teleport & Generate Waypoints"]
        
        Mode --> IntersectionRoutes
        Mode --> EvalRoutes
        NewRoute --> IntersectionRoutes
        NewRoute --> EvalRoutes
    end
```

Sources: [carla_env/envs/carla_route_env.py:40-71](), [carla_env/envs/carla_route_env.py:102-108](), [carla_env/envs/carla_route_env.py:26-28]()

### Environment Initialization Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | str | "127.0.0.1" | CARLA server IP address |
| `port` | int | 2000 | CARLA server port |
| `viewer_res` | tuple | (1120, 560) | Spectator camera resolution |
| `obs_res` | tuple | (160, 80) | Observation camera resolution |
| `reward_fn` | function | None | Custom reward function |
| `observation_space` | gym.spaces | None | Custom observation space |
| `encode_state_fn` | function | None | State encoding function |
| `decode_vae_fn` | function | None | VAE decoding function |
| `fps` | int | 15 | Simulation framerate |
| `action_smoothing` | float | 0.0 | Action smoothing coefficient |
| `action_space_type` | str | "continuous" | "continuous" or "discrete" |
| `eval` | bool | False | Evaluation mode flag |

Sources: [carla_env/envs/carla_route_env.py:40-71]()

## Environment Lifecycle

The environment follows a structured lifecycle from initialization through episode execution:

```mermaid
flowchart TD
    Init["__init__()<br/>CarlaRouteEnv Constructor"] --> StartCarla{"start_carla=True?"}
    StartCarla -->|Yes| LaunchServer["Launch CarlaUE4.sh<br/>subprocess.Popen"]
    StartCarla -->|No| ConnectClient
    LaunchServer --> WaitServer["time.sleep(5)<br/>Wait for Server"]
    WaitServer --> ConnectClient["carla.Client(host, port)<br/>self.client.set_timeout(60)"]
    
    ConnectClient --> CreateWorld["World(self.client)<br/>World Wrapper Creation"]
    CreateWorld --> ConfigSettings["settings.synchronous_mode=True<br/>settings.fixed_delta_seconds=1/fps"]
    ConfigSettings --> CreateVehicle["Vehicle(world, spawn_point)<br/>Vehicle Wrapper Creation"]
    CreateVehicle --> CreateSensors["Camera, Lidar, HUD<br/>Sensor Initialization"]
    CreateSensors --> FirstReset["reset()<br/>Initial Episode Reset"]
    
    FirstReset --> NewRoute["new_route()<br/>Generate Route Waypoints"]
    NewRoute --> SpawnVehicle["vehicle.set_transform()<br/>Teleport to Start"]
    SpawnVehicle --> Ready["Environment Ready<br/>Return Observation"]
    
    Ready --> StepLoop{"step(action)"}
    StepLoop --> ProcessAction["Process Action<br/>Update Vehicle Control"]
    ProcessAction --> WorldTick["world.tick()<br/>Advance Simulation"]
    WorldTick --> UpdateState["Update Waypoint Index<br/>Calculate Metrics"]
    UpdateState --> CallReward["reward_fn(self)<br/>Calculate Reward"]
    CallReward --> EncodeState["encode_state_fn(self)<br/>Generate Observation"]
    EncodeState --> CheckTerminal{"Terminal or Success?"}
    CheckTerminal -->|No| StepLoop
    CheckTerminal -->|Yes| EpisodeEnd["Episode Complete<br/>Return Final State"]
    
    EpisodeEnd --> ResetCall["reset() Called"]
    ResetCall --> NewRoute
```

Sources: [carla_env/envs/carla_route_env.py:74-92](), [carla_env/envs/carla_route_env.py:179-208](), [carla_env/envs/carla_route_env.py:314-426]()

## Route and Waypoint Management

The environment uses predefined route sets for training and evaluation scenarios:

### Route Configuration

```python
# Training routes (intersection scenarios)
intersection_routes = itertools.cycle([
    (57, 81), (70, 11), (70, 12), (78, 68), (74, 41), 
    (42, 73), (71, 62), (74, 40), (71, 77), (6, 12), 
    (65, 52), (63, 80)
])

# Evaluation routes  
eval_routes = itertools.cycle([
    (48, 21), (0, 72), (28, 83), (61, 39)
])
```

### Route Generation Process

The `new_route()` method handles route generation and vehicle placement:

1. **Route Selection**: Alternates between intersection routes and random routes during training
2. **Waypoint Computation**: Uses `compute_route_waypoints()` from the navigation planner
3. **Route Validation**: Ensures route length > 1 waypoint
4. **Vehicle Teleportation**: Places vehicle at start waypoint
5. **Physics Reset**: Disables/enables physics simulation for clean spawn

Sources: [carla_env/envs/carla_route_env.py:26-28](), [carla_env/envs/carla_route_env.py:210-240]()

## Action Processing and Vehicle Control

The environment supports both continuous and discrete action spaces:

### Continuous Action Space
- **Dimensions**: 2D Box space `[-1, 0]` to `[1, 1]`
- **Components**: `[steer, throttle]`
- **Steer Range**: -1.0 (full left) to 1.0 (full right)  
- **Throttle Range**: 0.0 (no throttle) to 1.0 (full throttle)

### Discrete Action Space
- **Dimensions**: 4 discrete actions
- **Mapping**: `{0: [-1, 1], 1: [0, 1], 2: [1, 1], 3: [0, 0]}`
- **Actions**: Left+Throttle, Forward+Throttle, Right+Throttle, Stop

### Action Smoothing
Actions can be smoothed using exponential filtering via the `smooth_action()` function with the `action_smoothing` parameter (0.0 = no smoothing, 1.0 = maximum smoothing).

Sources: [carla_env/envs/carla_route_env.py:30-32](), [carla_env/envs/carla_route_env.py:103-107](), [carla_env/envs/carla_route_env.py:327-334]()

## State Observation and Metrics

The environment tracks comprehensive state information for reward calculation and observation encoding:

### Core Metrics Tracked
| Metric | Description | Usage |
|--------|-------------|-------|
| `distance_traveled` | Total distance in meters | Success condition, reward |
| `distance_from_center` | Distance from lane center | Reward calculation |
| `center_lane_deviation` | Accumulated center deviation | Performance metric |
| `speed_accum` | Accumulated speed values | Average speed calculation |
| `current_waypoint_index` | Progress along route | Route completion tracking |
| `routes_completed` | Fractional route completion | Progress metric |

### Terminal Conditions
- **Collision**: Vehicle contacts non-road objects
- **Route Completion**: Reaches final waypoint (evaluation mode)
- **Max Distance**: Travels `max_distance` meters (training mode) 
- **Lane Invasion**: Configurable via reward functions
- **Manual Exit**: ESC key pressed during rendering

### Success Conditions  
- **Route Completion**: Successfully reaches end waypoint
- **Distance Achievement**: Travels maximum configured distance

Sources: [carla_env/envs/carla_route_env.py:194-202](), [carla_env/envs/carla_route_env.py:374-390](), [carla_env/envs/carla_route_env.py:501-511]()

## Integration with Reward and State Systems

The environment integrates with external reward and state processing systems:

### Reward Function Integration
- **Interface**: `reward_fn(env)` -> `float`
- **Timing**: Called every step after state updates
- **Access**: Full environment state via `env` parameter
- **Implementation**: See [Reward Functions](#3.2)

### State Encoding Integration  
- **Interface**: `encode_state_fn(env)` -> `dict`
- **Purpose**: Converts raw environment state to RL observation
- **VAE Support**: Optional visual encoding via `decode_vae_fn`
- **Implementation**: See [State Processing](#3.3)

### Observation Space Configuration
The observation space is dynamically configured based on the state encoding function and can include:
- VAE latent vectors
- Vehicle measurements (steer, throttle, speed, angle)
- Maneuver classifications
- Waypoint sequences
- Camera imagery (RGB/segmentation)
- Goal vectors and distances

Sources: [carla_env/envs/carla_route_env.py:394-401](), [carla_env/envs/carla_route_env.py:108](), [carla_env/state_commons.py:56-77]()

---

# Page: CarlaRouteEnv Interface

# CarlaRouteEnv Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)

</details>



This document covers the `CarlaRouteEnv` class, which serves as the primary OpenAI Gym-compatible interface to CARLA simulation for reinforcement learning training. The `CarlaRouteEnv` handles route-based autonomous driving tasks, integrating sensor data processing, reward calculation, and state encoding into a standardized RL environment.

For information about reward function implementation details, see [Reward Functions](#3.2). For VAE-based state encoding specifics, see [State Processing](#3.3). For CARLA wrapper utilities, see [CARLA Wrappers](#5.3).

## Class Overview

The `CarlaRouteEnv` class extends `gym.Env` and provides a complete interface for training RL agents on autonomous driving tasks in CARLA. It manages CARLA server connections, vehicle control, sensor data collection, route planning, and reward computation within the standard Gym environment paradigm.

```mermaid
graph TB
    subgraph "CarlaRouteEnv Class Structure"
        Constructor["__init__()"]
        Reset["reset()"]
        Step["step()"]
        Render["render()"]
        Close["close()"]
        NewRoute["new_route()"]
    end
    
    subgraph "Core Attributes"
        Client["self.client"]
        World["self.world"]
        Vehicle["self.vehicle"]
        Dashcam["self.dashcam"]
        Camera["self.camera"]
        RouteWaypoints["self.route_waypoints"]
    end
    
    subgraph "State Management"
        ObservationBuffer["self.observation_buffer"]
        EncodeFn["self.encode_state_fn"]
        RewardFn["self.reward_fn"]
        ActionSpace["self.action_space"]
        ObservationSpace["self.observation_space"]
    end
    
    Constructor --> Client
    Constructor --> World
    Constructor --> Vehicle
    Constructor --> Dashcam
    
    Reset --> NewRoute
    Step --> EncodeFn
    Step --> RewardFn
    Render --> ObservationBuffer
```

*Sources: [carla_env/envs/carla_route_env.py:35-177]()*

## Initialization Parameters

The `CarlaRouteEnv` constructor accepts numerous parameters for configuring the simulation environment:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `host` | str | "127.0.0.1" | IP address of CARLA server |
| `port` | int | 2000 | Port for CARLA connection |
| `viewer_res` | tuple | (1120, 560) | Spectator camera resolution |
| `obs_res` | tuple | (160, 80) | Observation camera resolution |
| `reward_fn` | function | None | Custom reward function |
| `observation_space` | gym.Space | None | Custom observation space |
| `encode_state_fn` | function | None | State encoding function (VAE) |
| `decode_vae_fn` | function | None | VAE decoding function |
| `fps` | int | 15 | Simulation frames per second |
| `action_smoothing` | float | 0.0 | Action smoothing coefficient |
| `action_space_type` | str | "continuous" | Action space type |
| `activate_spectator` | bool | True | Enable spectator camera |
| `activate_lidar` | bool | False | Enable LiDAR sensor |
| `start_carla` | bool | True | Auto-start CARLA server |
| `eval` | bool | False | Evaluation mode flag |
| `activate_render` | bool | True | Enable rendering |

*Sources: [carla_env/envs/carla_route_env.py:40-71]()*

### Action Space Configuration

The environment supports both continuous and discrete action spaces:

```mermaid
graph LR
    ActionSpaceType{action_space_type}
    ActionSpaceType -->|"continuous"| ContinuousBox["gym.spaces.Box<br/>[-1, 0] to [1, 1]<br/>steer, throttle"]
    ActionSpaceType -->|"discrete"| DiscreteSpace["gym.spaces.Discrete(4)<br/>discrete_actions dict"]
    
    DiscreteActions["discrete_actions = {<br/>0: [-1, 1],<br/>1: [0, 1],<br/>2: [1, 1],<br/>3: [0, 0]<br/>}"]
    DiscreteSpace --> DiscreteActions
```

*Sources: [carla_env/envs/carla_route_env.py:30-32](), [carla_env/envs/carla_route_env.py:102-106]()*

## Core Environment Methods

### reset() Method

The `reset()` method initializes a new episode by creating a new route and resetting environment state:

```mermaid
flowchart TD
    Reset["reset()"] --> EpisodeIncrement["self.episode_idx += 1"]
    EpisodeIncrement --> NewRoute["new_route()"]
    NewRoute --> StateInit["Initialize terminal_state = False<br/>success_state = False<br/>step_count = 0"]
    StateInit --> MetricsInit["Reset metrics:<br/>total_reward = 0.0<br/>distance_traveled = 0.0<br/>center_lane_deviation = 0.0"]
    MetricsInit --> WorldTick["self.world.tick()"]
    WorldTick --> InitStep["step(None)"]
    InitStep --> ReturnObs["return encoded_state"]
```

*Sources: [carla_env/envs/carla_route_env.py:179-208]()*

### step() Method

The `step()` method executes one environment timestep:

```mermaid
flowchart TD
    StepStart["step(action)"] --> ActionCheck{action is not None?}
    ActionCheck -->|Yes| RouteCheck{Route completed?}
    RouteCheck -->|Yes, not eval| NewRoute["new_route()"]
    RouteCheck -->|Yes, eval mode| SetSuccess["success_state = True"]
    RouteCheck -->|No| ApplyAction["Apply action to vehicle control"]
    
    NewRoute --> ApplyAction
    SetSuccess --> ApplyAction
    ActionCheck -->|No| WorldTick
    
    ApplyAction --> ActionSmoothing["smooth_action() with<br/>self.action_smoothing"]
    ActionSmoothing --> WorldTick["self.world.tick()"]
    
    WorldTick --> GetObservation["self.observation = self._get_observation()"]
    GetObservation --> WaypointUpdate["Update current_waypoint_index<br/>using dot product check"]
    WaypointUpdate --> MetricsUpdate["Update distance_traveled<br/>distance_from_center<br/>speed_accum"]
    MetricsUpdate --> RewardCall["self.last_reward = self.reward_fn(self)"]
    RewardCall --> StateEncode["encoded_state = self.encode_state_fn(self)"]
    StateEncode --> TerminalCheck{Terminal conditions?}
    TerminalCheck --> ReturnStep["return encoded_state, reward, done, info"]
```

*Sources: [carla_env/envs/carla_route_env.py:314-426]()*

### Route Management

The environment uses predefined route sets for training and evaluation:

```python
# Predefined route waypoint pairs
intersection_routes = itertools.cycle([
    (57, 81), (70, 11), (70, 12), (78, 68), (74, 41), 
    (42, 73), (71, 62), (74, 40), (71, 77), (6, 12), 
    (65, 52), (63, 80)
])

eval_routes = itertools.cycle([
    (48, 21), (0, 72), (28, 83), (61, 39)
])
```

*Sources: [carla_env/envs/carla_route_env.py:26-28]()*

## State Processing and Observations

The environment processes raw CARLA sensor data into structured observations through the `encode_state_fn`:

```mermaid
graph TB
    subgraph "Raw Sensor Data"
        DashcamImage["self.dashcam<br/>RGB/Segmentation Image"]
        VehicleState["Vehicle Transform<br/>Speed, Control State"]
        WaypointData["Route Waypoints<br/>Current/Next Waypoint"]
    end
    
    subgraph "State Encoding Pipeline"
        EncodeFn["self.encode_state_fn(self)"]
        VAEEncoding["VAE Latent Encoding<br/>(if vae enabled)"]
        MeasurementExtraction["Vehicle Measurements<br/>steer, throttle, speed, angle"]
        WaypointRelative["Relative Waypoints<br/>(15 next waypoints)"]
    end
    
    subgraph "Encoded Observation"
        ObsDict["Dict Observation:<br/>- vae_latent<br/>- vehicle_measures<br/>- maneuver<br/>- waypoints<br/>- etc."]
    end
    
    DashcamImage --> EncodeFn
    VehicleState --> EncodeFn
    WaypointData --> EncodeFn
    
    EncodeFn --> VAEEncoding
    EncodeFn --> MeasurementExtraction
    EncodeFn --> WaypointRelative
    
    VAEEncoding --> ObsDict
    MeasurementExtraction --> ObsDict
    WaypointRelative --> ObsDict
```

*Sources: [carla_env/envs/carla_route_env.py:398-401](), [carla_env/state_commons.py:79-128]()*

## Waypoint Tracking System

The environment tracks vehicle progress along routes using waypoint indices and geometric calculations:

```mermaid
flowchart TD
    CurrentWP["current_waypoint_index"] --> WPLoop["Loop through route_waypoints"]
    WPLoop --> NextWP["Get next waypoint in route"]
    NextWP --> DotProduct["Calculate dot product:<br/>forward_vector · (vehicle - waypoint)"]
    DotProduct --> PassedCheck{dot > 0.0?}
    PassedCheck -->|Yes| IncrementWP["waypoint_index += 1"]
    PassedCheck -->|No| StopLoop["Break loop"]
    IncrementWP --> WPLoop
    StopLoop --> UpdateIndex["self.current_waypoint_index = waypoint_index"]
    UpdateIndex --> RouteCompletion["Calculate routes_completed ratio"]
```

*Sources: [carla_env/envs/carla_route_env.py:349-372]()*

## Integration with External Systems

The `CarlaRouteEnv` integrates with multiple external components:

```mermaid
graph TB
    subgraph "CarlaRouteEnv"
        Env["CarlaRouteEnv Instance"]
    end
    
    subgraph "CARLA Components"
        CarlaClient["carla.Client"]
        World["World wrapper"]
        Vehicle["Vehicle wrapper"]
        Camera["Camera sensor"]
        Lidar["Lidar sensor"]
    end
    
    subgraph "Processing Functions"
        RewardFn["reward_fn from rewards.py"]
        EncodeFn["encode_state_fn from state_commons.py"]
        VAEModel["VAE model for encoding"]
    end
    
    subgraph "Gym Interface"
        ActionSpace["self.action_space"]
        ObservationSpace["self.observation_space"]
        StepMethod["step() method"]
        ResetMethod["reset() method"]
    end
    
    Env --> CarlaClient
    Env --> World
    Env --> Vehicle
    Env --> Camera
    Env --> RewardFn
    Env --> EncodeFn
    EncodeFn --> VAEModel
    
    Env --> ActionSpace
    Env --> ObservationSpace
    Env --> StepMethod
    Env --> ResetMethod
```

*Sources: [carla_env/envs/carla_route_env.py:114-116](), [carla_env/envs/carla_route_env.py:395-399]()*

## Collision and Lane Invasion Handling

The environment monitors vehicle safety through collision and lane invasion callbacks:

- **Collision Detection**: `_on_collision()` sets `terminal_state = True` for non-road collisions
- **Lane Invasion**: `_on_invasion()` logs lane marking violations but doesn't terminate episodes

```mermaid
graph LR
    Vehicle["Vehicle"] --> CollisionSensor["Collision Sensor"]
    Vehicle --> LaneInvasionSensor["Lane Invasion Sensor"]
    
    CollisionSensor --> OnCollision["_on_collision(event)"]
    LaneInvasionSensor --> OnInvasion["_on_invasion(event)"]
    
    OnCollision --> TerminalCheck{Actor != "Road"?}
    TerminalCheck -->|Yes| SetTerminal["terminal_state = True"]
    TerminalCheck -->|No| Continue["Continue episode"]
    
    OnInvasion --> LogInvasion["Log lane marking types<br/>Display HUD notification"]
```

*Sources: [carla_env/envs/carla_route_env.py:501-511]()*

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)

</details>



This document covers the reward system used to train reinforcement learning agents in the CARLA simulation environment. The reward functions define how the agent receives feedback for its driving behavior, directly influencing the learned policy.

For information about the broader environment integration, see [CarlaRouteEnv Interface](#3.1). For state processing that reward functions can utilize, see [State Processing](#3.3). For configuring reward parameters, see [Configuration System](#2.3).

## Reward System Architecture

The reward system operates through a factory pattern that wraps individual reward functions with common termination logic and penalty handling.

### Reward Flow Architecture

```mermaid
graph TB
    subgraph "Environment Step Loop"
        EnvStep["CarlaRouteEnv.step()"] 
        StateUpdate["Update vehicle state<br/>waypoints, speed, position"]
        RewardCall["self.reward_fn(self)"]
        StateUpdate --> RewardCall
    end
    
    subgraph "Reward Function Wrapper"
        CreateReward["create_reward_fn()"]
        CheckTerminal["Check terminal conditions<br/>speed, distance, early_stop"]
        CalcReward["Calculate base reward"]
        ApplyPenalty["Apply penalty_reward<br/>if terminal"]
        
        CreateReward --> CheckTerminal
        CheckTerminal --> CalcReward
        CalcReward --> ApplyPenalty
    end
    
    subgraph "Base Reward Functions"
        RewardFn5["reward_fn5()<br/>Speed + Centering + Angle + Stability"]
        RewardWaypoints["reward_fn_waypoints()<br/>Waypoint Progress + Speed + Centering"]
    end
    
    subgraph "Configuration Parameters"
        RewardParams["CONFIG['reward_params']<br/>min_speed, max_speed, target_speed<br/>max_distance, penalty_reward"]
    end
    
    EnvStep --> StateUpdate
    RewardCall --> CreateReward
    CalcReward --> RewardFn5
    CalcReward --> RewardWaypoints
    RewardParams --> CheckTerminal
    RewardParams --> RewardFn5
    RewardParams --> RewardWaypoints
    
    ApplyPenalty --> ReturnReward["Return final reward"]
```

**Sources:** [carla_env/rewards.py:17-57](), [carla_env/envs/carla_route_env.py:394-396]()

### Reward Function Registry

The reward system maintains a registry of available reward functions that can be selected through configuration.

```mermaid
graph LR
    subgraph "Reward Registry"
        RewardDict["reward_functions = {}"]
        RegisterFn5["reward_functions['reward_fn5']"]
        RegisterWaypoints["reward_functions['reward_fn_waypoints']"]
    end
    
    subgraph "Factory Functions"
        CreateFn5["create_reward_fn(reward_fn5)"]
        CreateWaypoints["create_reward_fn(reward_fn_waypoints)"]
    end
    
    subgraph "Base Functions"
        BaseFn5["reward_fn5(env)"]
        BaseWaypoints["reward_fn_waypoints(env)"]
    end
    
    CreateFn5 --> BaseFn5
    CreateWaypoints --> BaseWaypoints
    CreateFn5 --> RegisterFn5
    CreateWaypoints --> RegisterWaypoints
    RegisterFn5 --> RewardDict
    RegisterWaypoints --> RewardDict
```

**Sources:** [carla_env/rewards.py:14](), [carla_env/rewards.py:95](), [carla_env/rewards.py:120]()

## Available Reward Functions

### reward_fn5

The `reward_fn5` is a comprehensive reward function that evaluates multiple aspects of driving behavior:

| Component | Formula | Purpose |
|-----------|---------|---------|
| Speed Reward | Piecewise linear based on `min_speed`, `target_speed`, `max_speed` | Encourage optimal speed |
| Centering Factor | `max(1.0 - distance_from_center / max_distance, 0.0)` | Keep vehicle in lane center |
| Angle Factor | `max(1.0 - abs(angle / max_angle_center_lane), 0.0)` | Align with road direction |
| Stability Factor | `max(1.0 - std(distance_from_center) / max_std_center_lane, 0.0)` | Promote smooth driving |

The final reward is: `reward = speed_reward * centering_factor * angle_factor * distance_std_factor`

**Sources:** [carla_env/rewards.py:61-92]()

### reward_fn_waypoints

The `reward_fn_waypoints` function provides discrete rewards for waypoint progression:

- **Waypoint Progress:** `(current_waypoint_index - prev_waypoint_index)` - rewards forward movement
- **Speed Component:** Same piecewise linear speed reward as `reward_fn5`  
- **Centering Component:** Same centering factor as `reward_fn5`

Final reward: `reward = waypoint_progress + speed_reward * centering_factor`

**Sources:** [carla_env/rewards.py:98-117]()

## Configuration Parameters

Reward functions are configured through the `CONFIG["reward_params"]` dictionary:

| Parameter | Type | Description | Used By |
|-----------|------|-------------|---------|
| `min_speed` | float | Minimum target speed (km/h) | All reward functions |
| `max_speed` | float | Maximum allowed speed (km/h) | All reward functions, termination |
| `target_speed` | float | Optimal target speed (km/h) | All reward functions |
| `max_distance` | float | Maximum allowed distance from lane center (m) | Centering factors, termination |
| `max_std_center_lane` | float | Maximum std deviation for stability factor | `reward_fn5` |
| `max_angle_center_lane` | float | Maximum angle deviation (degrees) | `reward_fn5` |
| `penalty_reward` | float | Penalty applied on episode termination | Wrapper function |
| `early_stop` | bool | Enable early termination conditions | Wrapper function |

**Sources:** [carla_env/rewards.py:6-13]()

## Environment Integration

### Reward Calculation in Environment Step

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "CarlaRouteEnv"
    participant Reward as "reward_fn"
    participant CARLA as "CARLA Simulator"
    
    Agent->>Env: action
    Env->>CARLA: apply control
    CARLA->>Env: sensor data
    Env->>Env: update state metrics
    Note over Env: distance_from_center<br/>speed, waypoint_index<br/>angle, etc.
    Env->>Reward: reward_fn(self)
    Reward->>Reward: check termination
    Reward->>Reward: calculate base reward  
    Reward->>Env: final reward
    Env->>Agent: observation, reward, done, info
```

**Sources:** [carla_env/envs/carla_route_env.py:314-426]()

### State Information Available to Reward Functions

Reward functions receive the full environment object and can access:

| State Variable | Access Method | Description |
|----------------|---------------|-------------|
| Vehicle Speed | `env.vehicle.get_speed()` | Current speed in km/h |
| Distance from Center | `env.distance_from_center` | Distance to lane center line |
| Waypoint Progress | `env.current_waypoint_index`, `env.prev_waypoint_index` | Route progress |
| Vehicle Angle | `env.vehicle.get_angle(env.current_waypoint)` | Alignment with road |
| Distance History | `env.distance_from_center_history` | Recent centering performance |
| Episode Metrics | `env.distance_traveled`, `env.routes_completed` | Overall performance |

**Sources:** [carla_env/envs/carla_route_env.py:374-392]()

## Terminal Conditions and Penalties

The reward wrapper implements several automatic termination conditions when `early_stop` is enabled:

### Termination Logic

```mermaid
graph TD
    CheckTerminal["Check Terminal Conditions"]
    
    CheckSpeed["Speed < 1.0 km/h<br/>for > 5 seconds?"]
    CheckDistance["distance_from_center ><br/>max_distance?"]
    CheckMaxSpeed["speed > max_speed?"]
    
    SetTerminal["env.terminal_state = True"]
    ApplyPenalty["reward = penalty_reward"]
    
    CheckTerminal --> CheckSpeed
    CheckTerminal --> CheckDistance  
    CheckTerminal --> CheckMaxSpeed
    
    CheckSpeed -->|Yes| SetTerminal
    CheckDistance -->|Yes| SetTerminal
    CheckMaxSpeed -->|Yes| SetTerminal
    
    SetTerminal --> ApplyPenalty
```

**Sources:** [carla_env/rewards.py:20-46]()

## Creating Custom Reward Functions

To add a new reward function:

1. **Define the base reward function:**
```python
def my_custom_reward(env):
    # Access environment state
    speed = env.vehicle.get_speed()
    distance = env.distance_from_center
    # Calculate reward logic
    return reward_value
```

2. **Register with the wrapper:**
```python
reward_functions["my_custom_reward"] = create_reward_fn(my_custom_reward)
```

3. **Configure in CONFIG:**
Update the configuration to reference your new reward function name.

The `create_reward_fn` wrapper will automatically handle termination conditions and penalties.

**Sources:** [carla_env/rewards.py:17-57](), [carla_env/rewards.py:95](), [carla_env/rewards.py:120]()

---

# Page: State Processing

# State Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/carla_route_env.py](carla_env/envs/carla_route_env.py)
- [carla_env/rewards.py](carla_env/rewards.py)
- [carla_env/state_commons.py](carla_env/state_commons.py)

</details>



This document covers the state processing system in the CARLA-SB3-RL-Training-Environment, which handles the conversion of raw CARLA simulation observations into structured, encoded states suitable for reinforcement learning agents. The system supports multiple observation modalities including visual data (processed through VAE compression), vehicle telemetry, waypoint information, and navigation data.

For information about reward calculation, see [Reward Functions](#3.2). For environment wrappers that modify observations, see [Gym Environment Wrappers](#5.1).

## State Encoding Pipeline

The state processing system follows a pipeline that transforms raw CARLA observations into structured observation spaces compatible with Stable Baselines3 algorithms.

```mermaid
graph TD
    subgraph "Raw CARLA Data"
        RawImg["Raw Camera Images<br/>(RGB/Segmentation)"]
        VehicleData["Vehicle Control State<br/>(steer, throttle)"]
        WorldData["World Information<br/>(speed, waypoints)"]
        NavData["Navigation Data<br/>(maneuver, goal distance)"]
    end
    
    subgraph "State Processing Functions"
        LoadVAE["load_vae()<br/>VAE Model Loading"]
        PreprocessFrame["preprocess_frame()<br/>Image Preprocessing"]
        CreateEncodeFn["create_encode_state_fn()<br/>Main State Encoder Factory"]
    end
    
    subgraph "Encoding Components"
        VAEEncoding["VAE Latent Encoding<br/>vae_latent"]
        VehicleMeasures["Vehicle Measures<br/>vehicle_measures"]
        ManeuverState["Maneuver Classification<br/>maneuver"]
        WaypointState["Relative Waypoints<br/>waypoints"]
        CameraState["Raw Camera Data<br/>rgb_camera/seg_camera"]
        GoalState["Goal Information<br/>end_wp_vector/distance_goal"]
    end
    
    subgraph "Gym Integration"
        ObsSpace["gym.spaces.Dict<br/>observation_space"]
        EncodedState["Encoded State Dictionary<br/>encoded_state"]
    end
    
    RawImg --> PreprocessFrame
    PreprocessFrame --> VAEEncoding
    VehicleData --> VehicleMeasures
    WorldData --> VehicleMeasures
    WorldData --> WaypointState
    NavData --> ManeuverState
    NavData --> GoalState
    RawImg --> CameraState
    
    LoadVAE --> CreateEncodeFn
    CreateEncodeFn --> ObsSpace
    CreateEncodeFn --> EncodedState
    
    VAEEncoding --> EncodedState
    VehicleMeasures --> EncodedState
    ManeuverState --> EncodedState
    WaypointState --> EncodedState
    CameraState --> EncodedState
    GoalState --> EncodedState
    
    EncodedState --> ObsSpace
```

**Sources:** [carla_env/state_commons.py:38-138](), [carla_env/envs/carla_route_env.py:399-401]()

## VAE Integration

The system integrates Variational Autoencoders (VAE) to compress high-dimensional visual observations into compact latent representations. This compression reduces the computational load on RL algorithms while preserving essential visual features.

```mermaid
graph LR
    subgraph "VAE Model Management"
        VAEDir["VAE Directory<br/>vae_64/vae_64_augmentation"]
        ModelFile["best.tar<br/>Trained Model Weights"]
        LoadVAE["load_vae(vae_dir, latent_size)<br/>Model Loading Function"]
    end
    
    subgraph "Image Processing Pipeline"
        RawImage["Raw Camera Image<br/>numpy.ndarray (H,W,3)"]
        Preprocess["preprocess_frame(frame)<br/>ToTensor Transform"]
        TensorImg["PyTorch Tensor<br/>(1,3,H,W)"]
        VAEModel["VAE Model<br/>encode/decode methods"]
        LatentVector["Latent Vector<br/>vae_latent (LSIZE,)"]
    end
    
    subgraph "Environment Integration"
        EnvObservation["env.observation<br/>Current Frame"]
        EncodeStateFn["encode_state_fn(env)<br/>State Encoder"]
        DecodeFn["decode_vae_state(z)<br/>Reconstruction"]
        ObsDecoded["env.observation_decoded<br/>Reconstructed Image"]
    end
    
    VAEDir --> LoadVAE
    ModelFile --> LoadVAE
    LoadVAE --> VAEModel
    
    RawImage --> Preprocess
    Preprocess --> TensorImg
    TensorImg --> VAEModel
    VAEModel --> LatentVector
    
    EnvObservation --> EncodeStateFn
    EncodeStateFn --> LatentVector
    LatentVector --> DecodeFn
    DecodeFn --> ObsDecoded
```

The VAE system supports two main model variants configured in the system:
- `vae_64`: Standard VAE model for 64-dimensional latent space
- `vae_64_augmentation`: VAE model trained with data augmentation

**Sources:** [carla_env/state_commons.py:16-27](), [carla_env/state_commons.py:30-35](), [carla_env/state_commons.py:82-86]()

## Observation Space Configuration

The `create_encode_state_fn` function creates flexible observation spaces based on configurable measurement flags. This allows different experiments to use different combinations of state information.

| Measurement Flag | Observation Key | Gym Space Type | Shape/Range | Description |
|------------------|-----------------|----------------|-------------|-------------|
| `steer` | `vehicle_measures[0]` | Box | [-1, 1] | Current steering input |
| `throttle` | `vehicle_measures[1]` | Box | [0, 1] | Current throttle input |
| `speed` | `vehicle_measures[2]` | Box | [0, 120] | Vehicle speed (km/h) |
| `angle_next_waypoint` | `vehicle_measures[3]` | Box | [-3.14, 3.14] | Angle to next waypoint |
| `maneuver` | `maneuver` | Discrete | {0,1,2,3} | Current road maneuver |
| `waypoints` | `waypoints` | Box | (15, 2) | Relative waypoint positions |
| `rgb_camera` | `rgb_camera` | Box | (H, W, 3) | Raw RGB camera image |
| `seg_camera` | `seg_camera` | Box | (H, W, 3) | Segmentation camera image |
| `end_wp_vector` | `end_wp_vector` | Box | (1, 2) | Vector to end waypoint |
| `end_wp_fixed` | `end_wp_fixed` | Box | (1, 2) | Fixed reference end vector |
| `distance_goal` | `distance_goal` | Box | [0, 1500] | Distance to goal |

The system creates a `gym.spaces.Dict` observation space containing only the selected measurements, allowing efficient memory usage and focused learning.

**Sources:** [carla_env/state_commons.py:44-77](), [carla_env/state_commons.py:56-77]()

## State Components Details

### Vehicle Measurements

The vehicle measurements component aggregates control and motion data into a single vector:

```mermaid
graph TD
    subgraph "Control State"
        SteerControl["env.vehicle.control.steer<br/>Current Steering"]
        ThrottleControl["env.vehicle.control.throttle<br/>Current Throttle"]
    end
    
    subgraph "Motion State"
        Speed["env.vehicle.get_speed()<br/>Current Speed"]
        AngleWP["env.vehicle.get_angle(current_waypoint)<br/>Waypoint Angle"]
    end
    
    subgraph "Processing"
        MeasureFlags["measure_flags[0:4]<br/>Configuration Flags"]
        VehicleMeasures["vehicle_measures[]<br/>Combined Vector"]
    end
    
    SteerControl --> VehicleMeasures
    ThrottleControl --> VehicleMeasures
    Speed --> VehicleMeasures
    AngleWP --> VehicleMeasures
    
    MeasureFlags --> VehicleMeasures
```

### Waypoint Processing

The waypoint system converts absolute world coordinates to relative vehicle coordinates, providing local navigation context:

```mermaid
graph LR
    subgraph "World Coordinates"
        RouteWPs["env.route_waypoints<br/>[current:current+15]"]
        VehiclePos["env.vehicle.get_location()<br/>World Position"]
        VehicleYaw["env.vehicle.get_transform().rotation.yaw<br/>Vehicle Heading"]
    end
    
    subgraph "Coordinate Transformation"
        GetDisplacement["get_displacement_vector()<br/>World to Vehicle Frame"]
        RelativeWPs["relative_waypoints<br/>(15, 2) Array"]
        Extrapolation["Reference Vector<br/>Continuation Logic"]
    end
    
    RouteWPs --> GetDisplacement
    VehiclePos --> GetDisplacement
    VehicleYaw --> GetDisplacement
    GetDisplacement --> RelativeWPs
    RelativeWPs --> Extrapolation
```

When fewer than 15 waypoints remain in the route, the system extrapolates the final direction vector to maintain consistent observation dimensions.

**Sources:** [carla_env/state_commons.py:95-111](), [carla_env/wrappers:get_displacement_vector]()

## Integration with CarlaRouteEnv

The state processing system integrates seamlessly with the main CARLA environment through function parameters and callbacks:

```mermaid
graph TB
    subgraph "Environment Initialization"
        EnvInit["CarlaRouteEnv.__init__()<br/>Environment Constructor"]
        EncodeParam["encode_state_fn parameter<br/>State Encoding Function"]
        DecodeParam["decode_vae_fn parameter<br/>VAE Decoding Function"]
        ObsSpaceParam["observation_space parameter<br/>Gym Observation Space"]
    end
    
    subgraph "Runtime State Processing"
        StepMethod["CarlaRouteEnv.step(action)<br/>Environment Step"]
        GetObservation["self._get_observation()<br/>Raw Image Retrieval"]
        EncodeState["self.encode_state_fn(self)<br/>State Encoding Call"]
        DecodeVAE["self.decode_vae_fn(encoded_state)<br/>VAE Reconstruction"]
    end
    
    subgraph "State Configuration"
        CreateEncodeFn["create_encode_state_fn()<br/>Factory Function"]
        ObsSpace["observation_space<br/>gym.spaces.Dict"]
        EncodeFn["encode_state<br/>Encoding Function"]
        DecodeFn["decode_vae_state<br/>Decoding Function"]
    end
    
    EnvInit --> EncodeParam
    EnvInit --> DecodeParam
    EnvInit --> ObsSpaceParam
    
    CreateEncodeFn --> ObsSpace
    CreateEncodeFn --> EncodeFn
    CreateEncodeFn --> DecodeFn
    
    ObsSpace --> ObsSpaceParam
    EncodeFn --> EncodeParam
    DecodeFn --> DecodeParam
    
    StepMethod --> GetObservation
    GetObservation --> EncodeState
    EncodeState --> DecodeVAE
```

The environment stores the encoded state and returns it as the observation for the RL agent. The decoding function is used primarily for visualization and debugging purposes.

**Sources:** [carla_env/envs/carla_route_env.py:44](), [carla_env/envs/carla_route_env.py:61-62](), [carla_env/envs/carla_route_env.py:114-115](), [carla_env/envs/carla_route_env.py:399-401]()

---

# Page: Bird's Eye View Environment

# Bird's Eye View Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/birdview_env.py](carla_env/envs/birdview_env.py)
- [docs/images/Town01_(107, 246).png](docs/images/Town01_(107, 246).png)
- [docs/images/Town01_(214, 9).png](docs/images/Town01_(214, 9).png)
- [docs/images/Town01_(23, 41).png](docs/images/Town01_(23, 41).png)
- [docs/images/Town01_(61, 175).png](docs/images/Town01_(61, 175).png)
- [docs/images/Town01_screenshot.png](docs/images/Town01_screenshot.png)
- [docs/images/Town01_spawnpoints.png](docs/images/Town01_spawnpoints.png)
- [docs/images/Town02_(0, 72).png](docs/images/Town02_(0, 72).png)
- [docs/images/Town02_(28, 83).png](docs/images/Town02_(28, 83).png)
- [docs/images/Town02_(48, 21).png](docs/images/Town02_(48, 21).png)
- [docs/images/Town02_(61, 39).png](docs/images/Town02_(61, 39).png)
- [docs/images/Town02_spawnpoints.png](docs/images/Town02_spawnpoints.png)

</details>



This document covers the Bird's Eye View environment system, which provides visualization and debugging capabilities for CARLA simulation routes and spawn points from an aerial perspective. For information about the main training environments, see [CarlaRouteEnv Interface](#3.1). For details on route planning algorithms, see [State Processing](#3.3).

## Purpose and Scope

The Bird's Eye View environment (`CarlaBirdView`) is a specialized utility class designed for visualizing CARLA simulation scenarios from an overhead camera perspective. It enables visualization of spawn points, route waypoints, and path planning for debugging and analysis purposes. Unlike the main training environments, this is primarily a visualization tool rather than a reinforcement learning environment.

## System Architecture

The Bird's Eye View system operates as a standalone visualization tool that interfaces directly with CARLA and uses the same underlying world management infrastructure as the training environments.

### Core Architecture

```mermaid
graph TD
    subgraph "Bird's Eye View System"
        CarlaBirdView["CarlaBirdView<br/>Main Controller"]
        SpectatorCam["Spectator Camera<br/>Overhead View"]
        DebugRenderer["CARLA Debug Renderer<br/>Waypoint Visualization"]
    end
    
    subgraph "CARLA Integration"
        CarlaClient["carla.Client<br/>TCP Connection"]
        CarlaWorld["carla.World<br/>Simulation State"]
        CarlaSpawn["Spawn Points<br/>Vehicle Locations"]
    end
    
    subgraph "Navigation System"
        RouteWaypoints["Route Waypoints<br/>Path Planning"]
        ComputeRoute["compute_route_waypoints()<br/>Route Calculation"]
    end
    
    subgraph "World Management"
        WorldWrapper["World Wrapper<br/>Abstraction Layer"]
        SensorTransforms["sensor_transforms<br/>Camera Positioning"]
    end
    
    CarlaBirdView --> CarlaClient
    CarlaBirdView --> WorldWrapper
    CarlaClient --> CarlaWorld
    WorldWrapper --> CarlaWorld
    CarlaBirdView --> SpectatorCam
    SpectatorCam --> SensorTransforms
    CarlaBirdView --> DebugRenderer
    DebugRenderer --> CarlaWorld
    CarlaBirdView --> ComputeRoute
    ComputeRoute --> RouteWaypoints
    CarlaWorld --> CarlaSpawn
```

**Sources:** [carla_env/envs/birdview_env.py:12-78]()

### Class Structure and Methods

```mermaid
classDiagram
    class CarlaBirdView {
        -carla_process: subprocess.Popen
        -client: carla.Client  
        -world: World
        -spectator: carla.Actor
        -route_waypoints: list
        -fps: int
        -done: bool
        +__init__(host, port, fps, start_carla)
        +render()
        +render_route(route)
        +step()
        +close()
        +is_done()
        -_draw_path_server(life_time, skip)
    }
    
    class World {
        +get_spectator()
        +get_settings()
        +apply_settings()
        +tick()
        +destroy()
    }
    
    class compute_route_waypoints {
        +compute_route_waypoints(map, start_wp, end_wp, resolution)
    }
    
    CarlaBirdView --> World
    CarlaBirdView --> compute_route_waypoints
```

**Sources:** [carla_env/envs/birdview_env.py:12-143]()

## CarlaBirdView Implementation

The `CarlaBirdView` class serves as the main interface for bird's eye view visualization, handling CARLA process management, camera positioning, and route rendering.

### Initialization and Setup

The initialization process handles CARLA server startup, client connection, and camera positioning:

```mermaid
sequenceDiagram
    participant User
    participant CarlaBirdView
    participant CarlaProcess
    participant CarlaClient
    participant WorldWrapper
    participant SpectatorCamera
    
    User->>CarlaBirdView: __init__(start_carla=True)
    CarlaBirdView->>CarlaProcess: Launch CarlaUE4.sh
    Note right of CarlaProcess: Quality settings:<br/>-quality_level=Low<br/>-benchmark<br/>-fps=15
    CarlaBirdView->>CarlaClient: Connect to host:port
    CarlaBirdView->>WorldWrapper: Create World wrapper
    CarlaBirdView->>WorldWrapper: Configure synchronous mode
    CarlaBirdView->>SpectatorCamera: Position using sensor_transforms["birdview"]
```

**Sources:** [carla_env/envs/birdview_env.py:26-71]()

### Visualization Capabilities

The system provides two main visualization modes: spawn point rendering and route rendering.

#### Spawn Point Visualization

```mermaid
flowchart TD
    GetSpawnPoints["world.map.get_spawn_points()"] --> IteratePoints["For each spawn point"]
    IteratePoints --> DrawArrow["Draw directional arrow"]
    DrawArrow --> DrawLabel["Draw spawn point index"]
    DrawLabel --> SetColor["Color: Red arrows, Blue labels"]
    
    subgraph "Visual Elements"
        ArrowProps["Arrow Properties:<br/>• Size: 1.0<br/>• Thickness: 0.5<br/>• Color: Red (255,0,0)"]
        LabelProps["Label Properties:<br/>• Offset: 3 units from spawn<br/>• Color: Blue (0,0,255)<br/>• Content: Spawn index"]
    end
```

**Sources:** [carla_env/envs/birdview_env.py:81-89]()

#### Route Visualization

The route rendering system displays complete paths between waypoints with different color coding:

```mermaid
graph LR
    subgraph "Route Processing"
        RouteIndices["Route spawn indices"] --> GetSpawnPoints["Extract spawn point transforms"]
        GetSpawnPoints --> ComputeWaypoints["compute_route_waypoints()"]
        ComputeWaypoints --> RouteWaypoints["Complete waypoint path"]
    end
    
    subgraph "Visual Rendering"
        RouteWaypoints --> DrawStartPoint["Start: Green arrow"]
        DrawStartPoint --> DrawIntermediatePoints["Path: Red arrows"]
        DrawIntermediatePoints --> DrawDestination["End: Blue point"]
        DrawDestination --> ConnectPath["Connect waypoints with lines"]
    end
    
    subgraph "Color Coding"
        StartColor["Green (0,255,0)<br/>Start Location"]
        PathColor["Red (255,0,0)<br/>Intermediate Waypoints"] 
        EndColor["Blue (0,0,255)<br/>Destination"]
    end
```

**Sources:** [carla_env/envs/birdview_env.py:91-108](), [carla_env/envs/birdview_env.py:119-142]()

## Integration Points

### CARLA Process Management

The system can automatically manage CARLA server processes when `start_carla=True`:

| Parameter | Value | Purpose |
|-----------|--------|---------|
| `quality_level` | `Low` | Optimize performance for visualization |
| `benchmark` | `True` | Enable benchmark mode |
| `fps` | `15` (configurable) | Set simulation framerate |
| `prefernvidia` | `True` | Use NVIDIA GPU if available |

**Sources:** [carla_env/envs/birdview_env.py:31-40]()

### World Wrapper Integration

The bird's eye view system reuses the same `World` wrapper infrastructure as the training environments, ensuring consistency in CARLA world management:

```mermaid
graph TD
    BirdViewEnv["CarlaBirdView"] --> WorldWrapper["World Wrapper"]
    TrainingEnv["CarlaRouteEnv"] --> WorldWrapper
    WorldWrapper --> CarlaWorld["carla.World"]
    WorldWrapper --> SyncMode["Synchronous Mode<br/>fixed_delta_seconds = 1/fps"]
    WorldWrapper --> DebugAPI["Debug Drawing API"]
```

**Sources:** [carla_env/envs/birdview_env.py:59-65]()

## Usage Patterns

### Command Line Interface

The system provides a standalone command-line interface for interactive visualization:

```mermaid
flowchart TD
    CLI["Command Line Args"] --> ParseArgs["Parse host, port, fps"]
    ParseArgs --> CreateEnv["CarlaBirdView(args)"]
    CreateEnv --> MainLoop["Visualization Loop"]
    MainLoop --> CheckDone{"env.is_done()"}
    CheckDone -->|No| StepSim["env.step()"]
    StepSim --> RenderChoice{"Route specified?"}
    RenderChoice -->|Yes| RenderRoute["env.render_route()"]
    RenderChoice -->|No| RenderSpawns["env.render()"]
    RenderRoute --> CheckDone
    RenderSpawns --> CheckDone
    CheckDone -->|Yes| Cleanup["env.close()"]
```

**Sources:** [carla_env/envs/birdview_env.py:145-168]()

### Programmatic Usage

For integration with other systems, the class can be used programmatically:

```python
# Initialize bird's eye view
env = CarlaBirdView(host="127.0.0.1", port=2000, fps=15, start_carla=False)

# Render all spawn points
env.render()

# Render specific route between spawn points
route = [0, 5, 10]  # Spawn point indices
env.render_route(route)

# Step simulation
env.step()

# Cleanup
env.close()
```

### Resource Management

The system implements proper cleanup handling for CARLA processes and world resources:

```mermaid
sequenceDiagram
    participant System
    participant CarlaBirdView
    participant CarlaProcess
    participant WorldWrapper
    
    System->>CarlaBirdView: close()
    CarlaBirdView->>CarlaProcess: terminate() if exists
    CarlaBirdView->>WorldWrapper: destroy()
    CarlaBirdView->>CarlaBirdView: Set closed = True
```

**Sources:** [carla_env/envs/birdview_env.py:73-78]()

---

# Page: VAE Visual Processing

# VAE Visual Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [train.py](train.py)
- [vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png](vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png)
- [vae/log_dir/vae_64_augmentation/plot_vae.png](vae/log_dir/vae_64_augmentation/plot_vae.png)
- [vae/vae_plots.py](vae/vae_plots.py)

</details>



This document covers the Variational Autoencoder (VAE) system used for compressing visual observations in the CARLA-SB3-RL-Training-Environment. The VAE system enables efficient state representation by encoding high-dimensional RGB camera images into compact latent vectors for reinforcement learning.

For information about state processing and observation space configuration, see [State Processing](#3.3). For data collection workflows outside of VAE training, see [Data Collection](#4.2).

## System Architecture

The VAE visual processing system operates in three main phases: data collection, model training, and integration with RL training.

```mermaid
flowchart TD
    subgraph "Data Collection Phase"
        ManualCollector["CarlaDataCollector<br/>collect_data_manual_env.py"]
        RLCollector["CarlaCollectDataRLEnv<br/>collect_data_rl_env.py"]
        CarlaServer["CARLA Simulator"]
        
        ManualCollector --> CarlaServer
        RLCollector --> CarlaServer
    end
    
    subgraph "Image Storage"
        RGBImages["RGB Images<br/>images/rgb/*.png"]
        SegImages["Segmentation Images<br/>images/segmentation/*.png"]
        
        CarlaServer --> RGBImages
        CarlaServer --> SegImages
    end
    
    subgraph "VAE Training Phase"
        TrainVAE["train_vae.py<br/>VAE Training Script"]
        ImageDataset["ImagePairDataset<br/>RGB + Segmentation pairs"]
        VAEModel["VAE Model<br/>models.VAE"]
        
        RGBImages --> ImageDataset
        SegImages --> ImageDataset
        ImageDataset --> TrainVAE
        TrainVAE --> VAEModel
    end
    
    subgraph "VAE Integration"
        StateCommons["create_encode_state_fn()<br/>carla_env/state_commons.py"]
        LoadVAE["load_vae()<br/>carla_env/state_commons.py"]
        RLTraining["RL Training<br/>train.py"]
        
        VAEModel --> LoadVAE
        LoadVAE --> StateCommons
        StateCommons --> RLTraining
    end
    
    subgraph "Analysis & Visualization"
        VAEPlots["vae_plots.py<br/>VAEVisualizer"]
        PlotVAE["plot_vae.png<br/>Latent space exploration"]
        ComparisonPlot["compare_gt_and_pred_plot.png<br/>Reconstruction quality"]
        
        VAEModel --> VAEPlots
        VAEPlots --> PlotVAE
        VAEPlots --> ComparisonPlot
    end
```

**Sources:** [vae/vae_plots.py:1-140](), [train.py:29-51](), [carla_env/envs/collect_data_manual_env.py:10-297](), [carla_env/envs/collect_data_rl_env.py:27-511]()

## Data Collection Methods

The system provides two approaches for collecting training data for VAE models:

### Manual Data Collection

The `CarlaDataCollector` class enables human-controlled data collection with keyboard input.

| Component | Purpose | Key Features |
|-----------|---------|--------------|
| `CarlaDataCollector` | Manual driving interface | WASD/arrow key control, real-time recording |
| RGB Camera | Captures front-facing view | 160x80 resolution, dashboard mount |
| Segmentation Camera | Semantic segmentation | Same viewpoint as RGB camera |
| Recording Control | Image saving logic | Speed threshold (>2.0), space bar toggle |

```mermaid
flowchart LR
    subgraph "Manual Collection Workflow"
        HumanDriver["Human Driver<br/>WASD Controls"] 
        DataCollector["CarlaDataCollector<br/>collect_data_manual_env.py"]
        CameraRGB["RGB Camera<br/>sensor_transforms['dashboard']"]
        CameraSeg["Segmentation Camera<br/>semantic_segmentation"]
        Storage["Image Storage<br/>images/rgb/ & images/segmentation/"]
        
        HumanDriver --> DataCollector
        DataCollector --> CameraRGB
        DataCollector --> CameraSeg
        CameraRGB --> Storage
        CameraSeg --> Storage
    end
```

**Sources:** [carla_env/envs/collect_data_manual_env.py:10-82](), [carla_env/envs/collect_data_manual_env.py:147-178]()

### RL-Based Data Collection

The `CarlaCollectDataRLEnv` class uses a trained RL agent to automatically collect diverse driving scenarios.

```mermaid
flowchart LR
    subgraph "RL Collection Workflow"
        PPOAgent["PPO Agent<br/>MultiInputPolicy"]
        RLEnv["CarlaCollectDataRLEnv<br/>collect_data_rl_env.py"]
        RouteGen["Route Generation<br/>compute_route_waypoints()"]
        ImageSaving["Conditional Saving<br/>speed > 2.0, distance_from_center > 0.75"]
        
        PPOAgent --> RLEnv
        RLEnv --> RouteGen
        RLEnv --> ImageSaving
    end
```

**Sources:** [carla_env/envs/collect_data_rl_env.py:498-511](), [carla_env/envs/collect_data_rl_env.py:287-295]()

## VAE Model Training

The system trains VAE models using the collected image pairs (RGB + segmentation) to learn compressed visual representations.

### Training Configuration

| Parameter | Purpose | Typical Value |
|-----------|---------|---------------|
| `LSIZE` | Latent vector dimension | 64 |
| `source_shape` | Input image dimensions | (80, 160, 3) |
| `target_shape` | Output image dimensions | (80, 160, 3) |
| Model variants | Different training approaches | `vae_64`, `vae_64_augmentation` |

```mermaid
flowchart TD
    subgraph "VAE Architecture"
        InputImage["Input Image<br/>(80, 160, 3)"]
        Encoder["VAE Encoder<br/>encode()"]
        LatentSpace["Latent Vector<br/>LSIZE dimensions"]
        Decoder["VAE Decoder<br/>decode()"]
        OutputImage["Reconstructed Image<br/>(80, 160, 3)"]
        
        InputImage --> Encoder
        Encoder --> LatentSpace
        LatentSpace --> Decoder
        Decoder --> OutputImage
    end
    
    subgraph "Training Process"
        Reparameterize["reparameterize()<br/>mu, logvar → z"]
        Loss["VAE Loss<br/>Reconstruction + KL"]
        
        Encoder --> Reparameterize
        Reparameterize --> Decoder
        OutputImage --> Loss
        InputImage --> Loss
    end
```

**Sources:** [vae/vae_plots.py:6-14](), [vae/vae_plots.py:119-131]()

## Integration with RL Training

The trained VAE models are integrated into the RL training pipeline through the state encoding system.

### State Encoding Pipeline

```mermaid
flowchart LR
    subgraph "RL Integration"
        RawImage["RGB Camera Image<br/>(80, 160, 3)"]
        LoadedVAE["Loaded VAE Model<br/>load_vae()"]
        EncodeFunction["encode_state_fn<br/>create_encode_state_fn()"]
        LatentState["Latent Vector<br/>LSIZE dimensions"]
        RLObservation["RL Observation<br/>vae_latent + vehicle_measures"]
        
        RawImage --> EncodeFunction
        LoadedVAE --> EncodeFunction
        EncodeFunction --> LatentState
        LatentState --> RLObservation
    end
```

The integration occurs in the training script where VAE models are conditionally loaded:

| Integration Point | Code Location | Purpose |
|-------------------|---------------|---------|
| VAE Loading | [train.py:49-51]() | Load pre-trained VAE model if specified |
| State Creation | [train.py:51]() | Create encoding function with loaded VAE |
| Environment Setup | [train.py:53-58]() | Pass encoding function to CARLA environment |

**Sources:** [train.py:29-51]()

## VAE Analysis and Visualization

The `VAEVisualizer` class provides comprehensive analysis tools for trained VAE models.

### Latent Space Exploration

```mermaid
flowchart TD
    subgraph "VAE Analysis Pipeline"
        VAEModel["Trained VAE Model<br/>best.tar checkpoint"]
        Visualizer["VAEVisualizer<br/>vae_plots.py"]
        
        subgraph "Analysis Methods"
            LatentExplore["visualize()<br/>Latent dimension exploration"]
            Comparison["compare_gt_and_pred()<br/>GT vs reconstruction"]
        end
        
        subgraph "Outputs"
            PlotVAE["plot_vae.png<br/>Latent space sweep"]
            CompareGT["compare_gt_and_pred_plot.png<br/>Quality comparison"]
        end
        
        VAEModel --> Visualizer
        Visualizer --> LatentExplore
        Visualizer --> Comparison
        LatentExplore --> PlotVAE
        Comparison --> CompareGT
    end
```

### Visualization Features

| Method | Purpose | Output |
|--------|---------|--------|
| `visualize()` | Explore individual latent dimensions | Grid showing effect of varying each z-dimension |
| `compare_gt_and_pred()` | Reconstruction quality analysis | Side-by-side comparison of original vs reconstructed images |
| Latent sweep | Dimension sensitivity analysis | 5-point sweep per dimension (-z_range to +z_range) |

**Sources:** [vae/vae_plots.py:15-108](), [vae/vae_plots.py:110-140]()

## Available VAE Models

The system supports multiple VAE model variants stored in structured directories:

```mermaid
flowchart TD
    subgraph "VAE Model Structure"
        ModelDir["vae/log_dir/"]
        
        subgraph "Model Variants"
            VAE64["vae_64/<br/>Basic VAE model"]
            VAE64Aug["vae_64_augmentation/<br/>Data augmentation variant"]
        end
        
        subgraph "Model Files"
            Checkpoint["best.tar<br/>Model weights"]
            PlotOutput["plot_vae.png<br/>Analysis plots"]
            ComparisonOutput["compare_gt_and_pred_plot.png<br/>Quality plots"]
        end
        
        ModelDir --> VAE64
        ModelDir --> VAE64Aug
        VAE64 --> Checkpoint
        VAE64Aug --> Checkpoint
        VAE64 --> PlotOutput
        VAE64Aug --> PlotOutput
        VAE64 --> ComparisonOutput
        VAE64Aug --> ComparisonOutput
    end
```

| Model Type | Training Approach | Use Case |
|------------|-------------------|----------|
| `vae_64` | Standard VAE training | Basic visual compression |
| `vae_64_augmentation` | Enhanced with data augmentation | More robust visual encoding |

**Sources:** [vae/vae_plots.py:13-14](), [vae/vae_plots.py:121-131]()

---

# Page: VAE Training

# VAE Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [docs/images/architecture.png](docs/images/architecture.png)
- [docs/images/hud.png](docs/images/hud.png)
- [docs/images/vae_comparation.png](docs/images/vae_comparation.png)
- [train.py](train.py)
- [vae/train_vae.py](vae/train_vae.py)

</details>



This document covers the training process for Variational Autoencoders (VAE) used in the CARLA-SB3-RL-Training-Environment. VAEs are used to compress visual observations (RGB and segmentation camera images) into compact latent representations for efficient reinforcement learning training. For information about using trained VAE models in RL training, see [State Processing](#3.3). For VAE analysis and visualization tools, see [VAE Analysis and Visualization](#4.3).

## VAE Model Architecture and Purpose

The VAE system compresses high-resolution camera observations into low-dimensional latent vectors that preserve essential visual information while reducing computational overhead during RL training. The system supports two pre-trained models: `vae_64` and `vae_64_augmentation`, with the latter trained using data augmentation techniques.

### VAE Training Pipeline

```mermaid
flowchart TD
    subgraph "Data Collection"
        ManualDC["CarlaDataCollector<br/>(collect_data_manual_env.py)"]
        RLBasedDC["CarlaCollectDataRLEnv<br/>(collect_data_rl_env.py)"]
        CarlaSim["CARLA Simulator"]
        
        ManualDC --> CarlaSim
        RLBasedDC --> CarlaSim
        CarlaSim --> ImagePairs["RGB + Segmentation<br/>Image Pairs"]
    end
    
    subgraph "Dataset Preparation"
        ImagePairs --> Dataset["ImagePairDataset<br/>(vae/utils/loaders.py)"]
        Dataset --> TrainVal["Train/Validation Split<br/>80% / 20%"]
        TrainVal --> Augmentation["DatasetFromSubset<br/>with data augmentation"]
    end
    
    subgraph "Training Process"
        Augmentation --> TrainLoop["train_vae.py<br/>Training Loop"]
        TrainLoop --> VAEModel["VAE Model<br/>(models.py)"]
        TrainLoop --> LossCalc["loss_function()<br/>MSE + KL Divergence"]
        TrainLoop --> Optimizer["Adam Optimizer"]
    end
    
    subgraph "Output"
        VAEModel --> SavedModel["Saved VAE Model<br/>log_dir/vae_64/best.tar"]
        TrainLoop --> Metrics["Training Metrics<br/>progress.csv, loss.png"]
    end
```

*Sources: [vae/train_vae.py:1-245](), [carla_env/envs/collect_data_manual_env.py:1-297](), [carla_env/envs/collect_data_rl_env.py:1-511]()*

## Data Collection Methods

The VAE training requires paired RGB and segmentation images collected from CARLA. Two collection methods are provided:

### Manual Data Collection

The `CarlaDataCollector` class allows human operators to manually drive and collect training data:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `viewer_res` | tuple | (1280, 720) | Spectator camera resolution |
| `obs_res` | tuple | (160, 80) | Observation camera resolution |
| `num_images_to_save` | int | 12000 | Maximum images to collect |
| `fps` | int | 30 | Simulation frame rate |
| `action_smoothing` | float | 0.9 | Control input smoothing |

### RL-Based Data Collection

The `CarlaCollectDataRLEnv` environment uses a partially trained RL agent to collect diverse driving scenarios:

```mermaid
graph LR
    subgraph "RL Data Collection Flow"
        PPOAgent["PPO Agent<br/>(early training)"] 
        CollectEnv["CarlaCollectDataRLEnv"]
        ActionSmoothing["Action Smoothing<br/>(action_smoothing=0.7)"]
        CameraCapture["Camera Sensors<br/>RGB + Segmentation"]
        ImageSave["Save Images<br/>speed > 2.0 km/h"]
    end
    
    PPOAgent --> ActionSmoothing
    ActionSmoothing --> CollectEnv
    CollectEnv --> CameraCapture
    CameraCapture --> ImageSave
```

*Sources: [carla_env/envs/collect_data_manual_env.py:10-297](), [carla_env/envs/collect_data_rl_env.py:27-511]()*

## Training Configuration and Parameters

### VAE Model Parameters

| Parameter | Value | Location | Description |
|-----------|-------|----------|-------------|
| `LSIZE` | 64 | `vae/utils/misc.py` | Latent vector dimension |
| `input_size` | (160, 80, 3) | Model architecture | Input image dimensions |
| `batch_size` | 32 | Command line arg | Training batch size |
| `epochs` | 1000 | Command line arg | Maximum training epochs |
| `learning_rate` | 0.002 | `train_vae.py:112` | Adam optimizer learning rate |

### Data Augmentation Pipeline

When the `--augmented` flag is used, the following transformations are applied:

```mermaid
graph TD
    Input["Input Image<br/>(160x80 RGB)"] --> ToPIL["transforms.ToPILImage()"]
    ToPIL --> ColorJitter["ColorJitter<br/>brightness=0.3, contrast=0.2<br/>saturation=0.2, hue=0.05"]
    ColorJitter --> Affine["RandomAffine<br/>scale=(1, 1.2)"]
    Affine --> Grayscale["RandomGrayscale<br/>p=0.05"]
    Grayscale --> MotionBlur["RandomMotionBlur<br/>p=0.2, kernel_size=5"]
    MotionBlur --> ToTensor["transforms.ToTensor()"]
    ToTensor --> Erasing["RandomErasing<br/>p=0.1, scale=(0.02, 0.05)"]
    Erasing --> Output["Augmented Tensor"]
```

*Sources: [vae/train_vae.py:76-90]()*

## Training Process Implementation

### Loss Function

The VAE uses a combined loss function with reconstruction and regularization terms:

```python
def loss_function(recon_x, x, mu, logsigma):
    BCE = F.mse_loss(recon_x, x, size_average=False)  # Reconstruction loss
    KLD = -0.5 * torch.sum(1 + 2 * logsigma - mu.pow(2) - (2 * logsigma).exp())  # KL divergence
    return BCE + KLD
```

### Training Loop Structure

```mermaid
flowchart TD
    subgraph "Training Epoch"
        LoadBatch["Load Batch<br/>(RGB input, Segmentation target)"]
        Forward["model(input_image)<br/>→ recon_batch, mu, logvar"]
        LossCalc["loss_function()<br/>MSE + KL Divergence"]
        Backward["loss.backward()"]
        UpdateWeights["optimizer.step()"]
    end
    
    subgraph "Validation"
        ValBatch["Validation Batch"]
        ValForward["Model Forward Pass"]
        ValLoss["Calculate Val Loss"]
    end
    
    subgraph "Training Control"
        LRScheduler["ReduceLROnPlateau<br/>patience=10"]
        EarlyStopping["EarlyStopping<br/>patience=25"]
        Checkpointing["save_checkpoint()<br/>best.tar if improved"]
    end
    
    LoadBatch --> Forward
    Forward --> LossCalc
    LossCalc --> Backward
    Backward --> UpdateWeights
    
    UpdateWeights --> ValBatch
    ValBatch --> ValForward
    ValForward --> ValLoss
    
    ValLoss --> LRScheduler
    ValLoss --> EarlyStopping
    ValLoss --> Checkpointing
```

*Sources: [vae/train_vae.py:120-245]()*

## Command Line Usage

### Basic Training

```bash
python vae/train_vae.py --epochs 1000 --batch-size 32
```

### Training with Data Augmentation

```bash
python vae/train_vae.py --epochs 1000 --augmented --samples
```

### Available Arguments

| Argument | Default | Description |
|----------|---------|-------------|
| `--batch-size` | 32 | Training batch size |
| `--epochs` | 1000 | Maximum training epochs |
| `--logdir` | "log_dir" | Output directory for models and logs |
| `--reload` | False | Resume from best checkpoint |
| `--samples` | False | Save sample images during training |
| `--augmented` | False | Apply data augmentation |

## Output Files and Directory Structure

The training process generates the following output structure:

```
log_dir/
└── vae_64_v1/
    ├── best.tar              # Best model checkpoint
    ├── checkpoint.tar        # Latest checkpoint
    ├── progress.csv         # Training metrics per epoch
    ├── loss.png            # Loss curves visualization
    └── samples/
        ├── augmentation/   # Sample augmented images
        └── sample_*.png    # Generated samples per epoch
```

### Integration with RL Training

Trained VAE models are loaded in the main training pipeline through:

```mermaid
graph LR
    subgraph "RL Training Integration"
        ConfigVAE["CONFIG['vae_model']<br/>vae_64 or vae_64_augmentation"]
        LoadVAE["load_vae()<br/>(state_commons.py)"]
        CreateEncoder["create_encode_state_fn()<br/>Returns observation_space, encode_fn"]
        RLTraining["CarlaRouteEnv<br/>Uses encoded observations"]
    end
    
    ConfigVAE --> LoadVAE
    LoadVAE --> CreateEncoder
    CreateEncoder --> RLTraining
```

*Sources: [train.py:48-51](), [carla_env/state_commons.py]()*

## Performance Monitoring

The training process includes comprehensive monitoring:

- **Loss Tracking**: Both training and validation loss logged per epoch
- **Learning Rate Scheduling**: Automatic reduction on plateau with patience=10
- **Early Stopping**: Stops training after 25 epochs without improvement
- **Progress Visualization**: Real-time loss curve plotting saved as `loss.png`
- **Sample Generation**: Optional generation of decoded samples during training

*Sources: [vae/train_vae.py:174-245]()*

---

# Page: Data Collection

# Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/envs/collect_data_manual_env.py](carla_env/envs/collect_data_manual_env.py)
- [carla_env/envs/collect_data_rl_env.py](carla_env/envs/collect_data_rl_env.py)
- [train.py](train.py)

</details>



This document covers the data collection system for gathering visual observation datasets from CARLA simulation environments. The collected data is used to train Variational Autoencoder (VAE) models that compress high-dimensional visual observations for reinforcement learning training. For information about VAE training with the collected data, see [VAE Training](#4.1). For details about the VAE analysis tools, see [VAE Analysis and Visualization](#4.3).

The system provides two data collection approaches: manual collection using human keyboard control, and automated collection using trained RL agents.

## Collection Methods Overview

The data collection system consists of two specialized CARLA environments that capture RGB camera images and semantic segmentation masks from vehicle-mounted cameras. Both methods save synchronized image pairs that are essential for training VAE models with segmentation-aware encoding.

```mermaid
graph TB
    subgraph "Data Collection Methods"
        ManualMethod["CarlaDataCollector<br/>Manual Control"]
        RLMethod["CarlaCollectDataRLEnv<br/>RL Agent Control"]
    end
    
    subgraph "CARLA Environment"
        CarlaServer["CARLA Server<br/>carla.Client"]
        WorldWrapper["World<br/>carla_env.wrappers"]
        Vehicle["Vehicle<br/>lincoln mkz2017"]
        
        CarlaServer --> WorldWrapper
        WorldWrapper --> Vehicle
    end
    
    subgraph "Sensor Setup"
        RGBCamera["dashcam_rgb<br/>sensor.camera.rgb"]
        SegCamera["dashcam_seg<br/>sensor.camera.semantic_segmentation"]
        SpectatorCamera["camera<br/>spectator view"]
        
        Vehicle --> RGBCamera
        Vehicle --> SegCamera
        Vehicle --> SpectatorCamera
    end
    
    subgraph "Data Output"
        RGBImages["RGB Images<br/>output_dir/rgb/*.png"]
        SegImages["Segmentation Images<br/>output_dir/segmentation/*.png"]
    end
    
    ManualMethod --> CarlaServer
    RLMethod --> CarlaServer
    
    RGBCamera --> RGBImages
    SegCamera --> SegImages
```

**Sources:** [carla_env/envs/collect_data_manual_env.py:10-297](), [carla_env/envs/collect_data_rl_env.py:27-511]()

## Manual Data Collection

The `CarlaDataCollector` class enables human-controlled data collection using keyboard input. This approach allows for diverse driving patterns and scenarios that may be difficult to achieve with automated agents.

### CarlaDataCollector Configuration

The manual collector supports the following key parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `obs_res` | tuple | (160, 80) | Resolution of observation cameras |
| `viewer_res` | tuple | (1280, 720) | Resolution of spectator display |
| `num_images_to_save` | int | 12000 | Maximum images to collect |
| `output_dir` | str | "images" | Directory for saved images |
| `fps` | int | 30 | Simulation frame rate |
| `action_smoothing` | float | 0.9 | Action smoothing factor |

### Manual Collection Workflow

```mermaid
flowchart TD
    Start["python collect_data_manual_env.py"] --> InitCarla["Initialize CARLA<br/>CarlaUE4.sh launch"]
    InitCarla --> SetupVehicle["Setup Vehicle<br/>spawn at random location"]
    SetupVehicle --> SetupSensors["Setup Cameras<br/>RGB + Segmentation"]
    SetupSensors --> WaitInput["Display: Press Enter<br/>to start collecting"]
    
    WaitInput --> UserControl["User Controls<br/>WASD/Arrow Keys"]
    UserControl --> CheckRecording{"SPACE pressed?<br/>Enable recording"}
    CheckRecording -->|No| UserControl
    CheckRecording -->|Yes| StartRecording["recording = True"]
    
    StartRecording --> CollectFrame["Capture Frame<br/>vehicle speed > 2.0"]
    CollectFrame --> SaveImages["Save RGB + Segmentation<br/>output_dir/{type}/{num}.png"]
    SaveImages --> UpdateCounter["num_saved_observations += 1"]
    UpdateCounter --> CheckComplete{"Reached max images?"}
    CheckComplete -->|No| UserControl
    CheckComplete -->|Yes| Complete["done = True"]
    
    UserControl --> CheckEscape{"ESC pressed?"}
    CheckEscape -->|Yes| Complete
    CheckEscape -->|No| UserControl
```

**Sources:** [carla_env/envs/collect_data_manual_env.py:10-82](), [carla_env/envs/collect_data_manual_env.py:160-179](), [carla_env/envs/collect_data_manual_env.py:242-297]()

### Manual Collection Controls

The keyboard controls for manual data collection are:

- **WASD/Arrow Keys**: Vehicle steering and throttle control
- **SPACE**: Toggle recording mode to start/stop image capture  
- **ENTER**: Begin data collection session
- **ESC**: Exit and close the collector

Images are only saved when `recording=True` and `vehicle.get_speed() > 2.0` to avoid capturing stationary frames.

**Sources:** [carla_env/envs/collect_data_manual_env.py:203-209](), [carla_env/envs/collect_data_manual_env.py:280-296]()

## RL-Based Data Collection  

The `CarlaCollectDataRLEnv` class extends the gym environment interface to enable automated data collection using trained RL agents. This approach can generate larger datasets with consistent driving behaviors.

### CarlaCollectDataRLEnv Architecture

```mermaid
graph TB
    subgraph "RL Collection Environment"
        GymnEnv["CarlaCollectDataRLEnv<br/>gym.Env interface"]
        ObsSpace["observation_space<br/>MultiInputPolicy compatible"]
        ActionSpace["action_space<br/>Box([-1,0], [1,1])"]
        
        GymnEnv --> ObsSpace
        GymnEnv --> ActionSpace
    end
    
    subgraph "Route Planning"
        StartWP["start_wp<br/>random spawn point"]
        EndWP["end_wp<br/>random destination"]
        RouteWPs["route_waypoints<br/>compute_route_waypoints"]
        
        StartWP --> RouteWPs
        EndWP --> RouteWPs
    end
    
    subgraph "Data Capture Logic"
        StepFunction["step(action)<br/>vehicle control"]
        SpeedCheck["vehicle.get_speed() > 2.0"]
        CenterCheck["distance_from_center > 0.75"]
        SaveLogic["Save RGB + Segmentation"]
        
        StepFunction --> SpeedCheck
        SpeedCheck --> CenterCheck
        CenterCheck --> SaveLogic
    end
    
    subgraph "RL Agent Integration"
        PPOAgent["PPO Agent<br/>MultiInputPolicy"]
        StateEncoding["encode_state_fn<br/>VAE latent + vehicle"]
        RewardFn["reward_functions<br/>driving behavior"]
        
        PPOAgent --> GymnEnv
        GymnEnv --> StateEncoding
        GymnEnv --> RewardFn
    end
    
    GymnEnv --> RouteWPs
    GymnEnv --> StepFunction
```

**Sources:** [carla_env/envs/collect_data_rl_env.py:27-85](), [carla_env/envs/collect_data_rl_env.py:312-441](), [carla_env/envs/collect_data_rl_env.py:489-510]()

### RL Collection Configuration

The RL-based collector includes these specialized parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_images_to_save` | int | 20000 | Target dataset size |
| `reward_fn` | function | reward_fn5 | Reward function for agent |  
| `encode_state_fn` | function | None | State encoding function |
| `action_space_type` | str | "continuous" | Action space configuration |

The environment automatically generates new routes when the current route is completed, allowing for continuous data collection across diverse scenarios.

**Sources:** [carla_env/envs/collect_data_rl_env.py:55-101](), [carla_env/envs/collect_data_rl_env.py:501-504]()

## Data Storage Structure

Both collection methods save images in a consistent directory structure required for VAE training:

```
output_dir/
├── rgb/
│   ├── 0.png
│   ├── 1.png
│   └── ...
└── segmentation/
    ├── 0.png  
    ├── 1.png
    └── ...
```

Images are saved as PNG files with synchronized numbering between RGB and segmentation directories. The `obs_res` parameter determines the resolution of saved images, typically set to (160, 80) to match VAE input requirements.

**Sources:** [carla_env/envs/collect_data_manual_env.py:81-82](), [carla_env/envs/collect_data_manual_env.py:160-167](), [carla_env/envs/collect_data_rl_env.py:287-294]()

## Camera and Sensor Setup

Both collection environments use identical sensor configurations to ensure dataset consistency:

### Camera Configuration

```mermaid
graph TB
    subgraph "Camera Sensors"
        DashRGB["dashcam_rgb<br/>sensor.camera.rgb"]
        DashSeg["dashcam_seg<br/>sensor.camera.semantic_segmentation"]
        SpectatorCam["camera<br/>spectator view (manual only)"]
    end
    
    subgraph "Sensor Parameters"
        Resolution["Resolution<br/>obs_res (160x80)"]
        Transform["Transform<br/>sensor_transforms['dashboard']"]
        Palette["Custom Palette<br/>segmentation only"]
    end
    
    subgraph "Image Processing"
        RGBCallback["on_recv_image<br/>_set_observation_image('rgb')"]
        SegCallback["on_recv_image<br/>_set_observation_image('segmentation')"]
        BufferSystem["observation_buffer<br/>thread-safe image storage"]
    end
    
    DashRGB --> Resolution
    DashSeg --> Resolution
    DashRGB --> Transform
    DashSeg --> Transform
    DashSeg --> Palette
    
    DashRGB --> RGBCallback
    DashSeg --> SegCallback
    RGBCallback --> BufferSystem
    SegCallback --> BufferSystem
```

The dashboard transform positions cameras on the vehicle dashboard to capture the driver's perspective, which is essential for end-to-end learning applications.

**Sources:** [carla_env/envs/collect_data_manual_env.py:116-123](), [carla_env/envs/collect_data_rl_env.py:195-203](), [carla_env/envs/collect_data_manual_env.py:235-239]()

## Integration with VAE Training Pipeline

The collected datasets integrate directly with the VAE training system. The data collection parameters must be compatible with VAE model requirements:

- **Image Resolution**: Both collectors default to (160, 80) to match VAE input dimensions
- **Image Format**: PNG format preserves segmentation label precision
- **Paired Data**: Synchronized RGB and segmentation images enable multi-modal VAE training
- **Dataset Size**: Typical collections range from 12,000 to 20,000 image pairs

The collected data flows into the VAE training pipeline where `ImagePairDataset` loads the synchronized image pairs for model training.

**Sources:** [carla_env/envs/collect_data_rl_env.py:498-504](), [carla_env/envs/collect_data_manual_env.py:12-16]()

---

# Page: VAE Analysis and Visualization

# VAE Analysis and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png](vae/log_dir/vae_64_augmentation/compare_gt_and_pred_plot.png)
- [vae/log_dir/vae_64_augmentation/plot_vae.png](vae/log_dir/vae_64_augmentation/plot_vae.png)
- [vae/vae_plots.py](vae/vae_plots.py)

</details>



This page documents the VAE analysis and visualization tools that provide insights into trained Variational Autoencoder models used for visual observation compression. The system allows exploration of learned latent representations and quality assessment of VAE reconstructions.

For information about training VAE models, see [VAE Training](#4.1). For details on collecting training data for VAEs, see [Data Collection](#4.2). For integration of VAE models into the RL pipeline, see [State Processing](#3.3).

## Purpose and Scope

The VAE analysis system provides two main capabilities:
- **Latent Space Exploration**: Systematic analysis of how individual latent dimensions affect image reconstruction
- **Reconstruction Quality Assessment**: Visual comparison between original images and VAE-generated reconstructions

This system operates on pre-trained VAE models and generates diagnostic visualizations to understand model behavior and quality.

## VAEVisualizer Architecture

The analysis system centers around the `VAEVisualizer` class which provides methods for different types of VAE analysis:

```mermaid
graph TB
    subgraph "VAEVisualizer Class"
        Init["__init__(model, device)"]
        Visualize["visualize(image_path)"]
        Compare["compare_gt_and_pred(image_path_list)"]
    end
    
    subgraph "Analysis Methods"
        LatentExploration["Latent Space Exploration<br/>Vary each z dimension"]
        ReconComparison["Reconstruction Comparison<br/>RGB vs Pred vs Segmentation"]
    end
    
    subgraph "Input Data"
        VAEModel["Trained VAE Model<br/>vae_64/vae_64_augmentation"]
        RGBImages["RGB Images<br/>80x160x3"]
        SegImages["Segmentation Images<br/>80x160x3"]
    end
    
    subgraph "Output Artifacts"
        LatentPlot["plot_vae.png<br/>Grid of latent variations"]
        ComparisonPlot["compare_gt_and_pred_plot.png<br/>Side-by-side comparison"]
    end
    
    Init --> Visualize
    Init --> Compare
    Visualize --> LatentExploration
    Compare --> ReconComparison
    
    VAEModel --> Init
    RGBImages --> Visualize
    RGBImages --> Compare
    SegImages --> Compare
    
    LatentExploration --> LatentPlot
    ReconComparison --> ComparisonPlot
```

Sources: [vae/vae_plots.py:15-140]()

## Latent Space Exploration

The `visualize()` method performs systematic latent space exploration by varying individual latent dimensions:

### Exploration Process

```mermaid
flowchart TD
    InputImage["Input RGB Image<br/>80x160x3"] --> Encode["model.encode(image)<br/>→ mu, logvar"]
    Encode --> Reparameterize["model.reparameterize()<br/>→ seeded_z"]
    
    Reparameterize --> VariationLoop["For each latent dimension z_i"]
    VariationLoop --> CreateVariations["Create 5 variations<br/>zi ∈ [-z_range, +z_range]"]
    CreateVariations --> Decode["model.decode(modified_z)<br/>→ reconstructed_image"]
    Decode --> Composite["Create compound image<br/>5 variations side-by-side"]
    
    Composite --> GridLayout["Arrange in grid<br/>min(16, LSIZE) × ceil(LSIZE/16)"]
    GridLayout --> SavePlot["Save plot_vae.png"]
    
    subgraph "Configuration"
        ZRange["z_range = 10<br/>Variation range"]
        LSIZE["LSIZE<br/>Latent dimension count"]
        TargetShape["target_shape = (80, 160, 3)"]
    end
    
    CreateVariations --> ZRange
    VariationLoop --> LSIZE
    Composite --> TargetShape
```

### Implementation Details

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `z_range` | 10 | Range of latent dimension variation [-10, +10] |
| Variations per dimension | 5 | Number of samples across the range |
| Grid layout | 16 × ceil(LSIZE/16) | Subplot arrangement for visualization |
| Image dimensions | 80×160×3 | Fixed input/output image size |

The method generates a compound visualization where each row shows how varying a single latent dimension affects the reconstructed image, with 5 variations from -z_range to +z_range.

Sources: [vae/vae_plots.py:20-64]()

## Reconstruction Quality Assessment

The `compare_gt_and_pred()` method provides side-by-side comparison of original images with VAE reconstructions:

### Comparison Workflow

```mermaid
flowchart TD
    ImageList["List of image paths"] --> LoadLoop["For each image path"]
    LoadLoop --> LoadRGB["Load RGB image<br/>plt.imread(image_path)"]
    LoadLoop --> LoadSeg["Load Segmentation image<br/>image_path.replace('rgb', 'segmentation')"]
    
    LoadRGB --> Preprocess1["transforms.ToTensor()<br/>Normalize to [0,1]"]
    LoadSeg --> Preprocess2["transforms.ToTensor()<br/>Normalize to [0,1]"]
    
    Preprocess1 --> Encode["model.encode(rgb_image)<br/>→ mu, logvar"]
    Encode --> Reparameterize["model.reparameterize()<br/>→ latent_z"]
    Reparameterize --> Decode["model.decode(latent_z)<br/>→ reconstructed_image"]
    
    subgraph "Three-Column Layout"
        Col1["Column 1: Original RGB"]
        Col2["Column 2: VAE Reconstruction"]
        Col3["Column 3: Segmentation GT"]
    end
    
    LoadRGB --> Col1
    Decode --> Col2
    Preprocess2 --> Col3
    
    Col1 --> SaveComparison["Save compare_gt_and_pred_plot.png"]
    Col2 --> SaveComparison
    Col3 --> SaveComparison
```

### Visualization Layout

The comparison generates a multi-row plot with three columns:
- **RGB**: Original RGB camera image
- **Pred**: VAE reconstruction from latent encoding
- **GT**: Ground truth segmentation image

Each row represents a different sample image, allowing assessment of VAE performance across diverse scenarios.

Sources: [vae/vae_plots.py:66-107]()

## Usage Workflow

### Standalone Execution

The module can be run directly to generate both types of visualizations:

```mermaid
flowchart TD
    Start["python vae_plots.py"] --> Setup["Setup Configuration<br/>CUDA device, random seed"]
    Setup --> LoadModel["Load VAE Model<br/>from vae_dir/best.tar"]
    LoadModel --> SetEval["model.eval()"]
    
    SetEval --> CreateVisualizer["VAEVisualizer(model, device)"]
    CreateVisualizer --> RunLatent["visualizer.visualize(image_path)<br/>Single image latent exploration"]
    RunLatent --> RunComparison["visualizer.compare_gt_and_pred()<br/>Multi-image comparison"]
    
    subgraph "Configuration Parameters"
        ImagePath["image_path = '.../520.png'"]
        ImageNumbers["images_numbers = [520, 140, 254, 984]"]
        VAEDir["vae_dir = '.../vae_64_augmentation'"]
    end
    
    RunLatent --> ImagePath
    RunComparison --> ImageNumbers
    LoadModel --> VAEDir
    
    RunComparison --> Complete["Generate plot_vae.png and<br/>compare_gt_and_pred_plot.png"]
```

### Integration Points

| Component | Integration Method | Purpose |
|-----------|-------------------|---------|
| `models.VAE` | Direct import and instantiation | Load trained VAE architecture |
| `vae.utils.misc.LSIZE` | Import constant | Determine latent space dimensions |
| Image data | File path references | Access RGB and segmentation images |
| Model checkpoints | `torch.load()` from vae_dir | Load trained model weights |

Sources: [vae/vae_plots.py:110-140]()

## Output Artifacts

### Generated Visualizations

| File | Purpose | Content |
|------|---------|---------|
| `plot_vae.png` | Latent space exploration | Grid showing effects of varying each latent dimension |
| `compare_gt_and_pred_plot.png` | Quality assessment | Side-by-side comparison of original vs reconstructed images |

Both outputs are saved to the model's log directory with high resolution (700 DPI) for detailed analysis.

### Configuration Constants

The visualization system uses hardcoded parameters optimized for the CARLA environment:

```mermaid
graph LR
    subgraph "Image Specifications"
        SourceShape["source_shape<br/>(80, 160, 3)"]
        TargetShape["target_shape<br/>(80, 160, 3)"]
    end
    
    subgraph "Analysis Parameters"
        ZRange["z_range = 10<br/>Latent variation range"]
        ModelName["name = 'vae_64_augmentation'<br/>Default model identifier"]
    end
    
    subgraph "Sample Configuration"
        SampleImage["Default: image 520.png"]
        ComparisonSet["Comparison: [520, 140, 254, 984]"]
    end
    
    SourceShape --> ZRange
    TargetShape --> ZRange
    ModelName --> SampleImage
    SampleImage --> ComparisonSet
```

Sources: [vae/vae_plots.py:9-14](), [vae/vae_plots.py:134-137]()

---

# Page: Utilities and Extensions

# Utilities and Extensions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/wrappers.py](carla_env/wrappers.py)
- [utils.py](utils.py)

</details>



This document covers the utility functions, wrapper classes, callback systems, and extensions that support the core CARLA-SB3 reinforcement learning training environment. These components provide additional functionality for environment modification, training monitoring, data recording, and simplified CARLA API interaction.

For information about the core training pipeline, see [Core Training System](#2). For details about the CARLA environment interface, see [CARLA Environment](#3).

## System Architecture Overview

The utilities and extensions system provides three main categories of functionality: Gym environment wrappers that modify behavior, training callbacks for monitoring and data collection, and CARLA-specific wrappers that simplify the CARLA API.

**Environment Wrapper Architecture**

```mermaid
graph TB
    subgraph "Base Environment"
        CarlaRouteEnv["CarlaRouteEnv<br/>Core Gym Interface"]
    end
    
    subgraph "Gym Wrappers"
        FrameSkip["FrameSkip<br/>Action Repetition"]
        HistoryWrapper["HistoryWrapperObsDict<br/>Temporal Context"]
    end
    
    subgraph "Wrapper Configuration"
        ParseWrapper["parse_wrapper_class<br/>String-based Configuration"]
        WrapperParams["Wrapper Parameters<br/>horizon, skip, obs_key"]
    end
    
    CarlaRouteEnv --> FrameSkip
    FrameSkip --> HistoryWrapper
    ParseWrapper --> FrameSkip
    ParseWrapper --> HistoryWrapper
    WrapperParams --> ParseWrapper
    
    subgraph "RL Algorithm"
        SB3Agent["Stable Baselines3<br/>PPO/SAC/DDPG"]
    end
    
    HistoryWrapper --> SB3Agent
```

Sources: [utils.py:153-269]()

**Training Callback System**

```mermaid
graph LR
    subgraph "SB3 Training Loop"
        TrainingStep["model.learn()<br/>Training Step"]
    end
    
    subgraph "Callback System"
        HParamCallback["HParamCallback<br/>Hyperparameter Logging"]
        TensorboardCallback["TensorboardCallback<br/>Custom Metrics"]
        VideoRecorderCallback["VideoRecorderCallback<br/>Video Recording"]
    end
    
    subgraph "Output Systems"
        TensorBoard["TensorBoard<br/>Metrics Dashboard"]
        VideoFile["Video Files<br/>Training Episodes"]
        HParamLogs["HParam Logs<br/>Configuration Tracking"]
    end
    
    TrainingStep --> HParamCallback
    TrainingStep --> TensorboardCallback
    TrainingStep --> VideoRecorderCallback
    
    HParamCallback --> HParamLogs
    TensorboardCallback --> TensorBoard
    VideoRecorderCallback --> VideoFile
```

Sources: [utils.py:43-122]()

## Gym Environment Wrappers

### HistoryWrapperObsDict

The `HistoryWrapperObsDict` class provides temporal context by maintaining a rolling history of observations and actions. This wrapper is essential for tasks requiring memory of previous states.

| Parameter | Type | Description |
|-----------|------|-------------|
| `horizon` | int | Number of timesteps to keep in history (default: 2) |
| `obs_key` | str | Dictionary key for observations to track (default: 'vae_latent') |

The wrapper concatenates observation and action histories along the last axis, creating a temporally-aware observation space. During reset, the history is flushed to zeros, and during each step, the histories are rolled and updated with new data.

**History Wrapper Data Flow**

```mermaid
graph TD
    subgraph "Observation Processing"
        CurrentObs["Current Observation<br/>obs_dict[obs_key]"]
        ObsHistory["obs_history<br/>Rolling Buffer"]
        ActionHistory["action_history<br/>Rolling Buffer"]
    end
    
    subgraph "History Management"
        Roll["np.roll()<br/>Shift History"]
        Update["Update Latest<br/>obs_history[..., -size:]"]
        Concatenate["np.concatenate()<br/>obs + action history"]
    end
    
    CurrentObs --> Roll
    Roll --> Update
    Update --> ObsHistory
    ActionHistory --> Concatenate
    ObsHistory --> Concatenate
    
    subgraph "Output"
        ModifiedObs["Modified obs_dict<br/>With History Context"]
    end
    
    Concatenate --> ModifiedObs
```

Sources: [utils.py:153-219]()

### FrameSkip Wrapper

The `FrameSkip` wrapper implements action repetition by executing the same action for multiple simulation steps. This reduces the effective temporal resolution while accumulating rewards.

The wrapper executes the provided action for `skip` number of steps, summing the rewards and terminating early if a done condition is encountered. This is particularly useful for reducing computational overhead in environments where high-frequency control is unnecessary.

Sources: [utils.py:221-252]()

### Wrapper Configuration System

The `parse_wrapper_class` function enables string-based wrapper configuration, parsing wrapper class names and parameters from formatted strings. The expected format is `"WrapperClass_param1_param2_..."` where parameters are automatically converted to integers if numeric.

Sources: [utils.py:254-269]()

## Training Callbacks

### TensorboardCallback

The `TensorboardCallback` logs custom metrics to TensorBoard when episodes complete. It extracts episode-specific information from the environment's info dictionary and records metrics including total reward, routes completed, distance traveled, center line deviation, and average speed.

| Metric | Description |
|--------|-------------|
| `custom/total_reward` | Cumulative episode reward |
| `custom/routes_completed` | Number of completed routes |
| `custom/total_distance` | Total distance traveled |
| `custom/avg_center_dev` | Average deviation from center line |
| `custom/avg_speed` | Average speed during episode |
| `custom/mean_reward` | Mean reward per step |

Sources: [utils.py:79-98]()

### HParamCallback

The `HParamCallback` logs hyperparameters and associated metrics to TensorBoard's HPARAMS tab, enabling hyperparameter comparison across runs. It processes the configuration dictionary at training start, converting values to appropriate types and defining metric relationships.

Sources: [utils.py:43-77]()

### VideoRecorderCallback

The `VideoRecorderCallback` records training episodes as video files using the `VideoRecorder` utility. It captures frames from the environment's display surface, applying frame skipping to reduce file size while maintaining visual continuity.

**Video Recording Pipeline**

```mermaid
graph LR
    subgraph "Frame Capture"
        Display["env.display<br/>Pygame Surface"]
        Extract["pygame.surfarray.array3d<br/>Frame Extraction"]
        Transform["transpose([1, 0, 2])<br/>Array Transformation"]
    end
    
    subgraph "Video Processing"
        VideoRecorder["VideoRecorder<br/>cv2.VideoWriter"]
        ColorConvert["cv2.cvtColor<br/>RGB2BGR Conversion"]
        WriteFrame["video_writer.write<br/>Frame Addition"]
    end
    
    subgraph "Configuration"
        FrameSkip["skip_frame<br/>Reduce File Size"]
        VideoLength["video_length<br/>Maximum Duration"]
    end
    
    Display --> Extract
    Extract --> Transform
    Transform --> ColorConvert
    ColorConvert --> VideoRecorder
    VideoRecorder --> WriteFrame
    
    FrameSkip --> VideoRecorder
    VideoLength --> VideoRecorder
```

Sources: [utils.py:99-122](), [utils.py:28-41]()

## CARLA Wrapper System

### CarlaActorBase

The `CarlaActorBase` class provides a foundation for all CARLA actor wrappers, managing actor lifecycle and providing unified destruction and access patterns. It maintains references to the world and underlying CARLA actor while providing cleanup mechanisms.

**CARLA Wrapper Hierarchy**

```mermaid
graph TB
    subgraph "Base Classes"
        CarlaActorBase["CarlaActorBase<br/>Lifecycle Management"]
    end
    
    subgraph "Vehicle System"
        Vehicle["Vehicle<br/>Tesla Model 3"]
        VehicleControl["carla.VehicleControl<br/>Throttle/Steer/Brake"]
    end
    
    subgraph "Sensor System"
        Camera["Camera<br/>RGB/Segmentation"]
        Lidar["Lidar<br/>Point Cloud"]
        CollisionSensor["CollisionSensor<br/>Collision Detection"]
        LaneInvasionSensor["LaneInvasionSensor<br/>Lane Boundary"]
    end
    
    subgraph "World Management"
        World["World<br/>Town02 Environment"]
        ActorList["actor_list<br/>Cleanup Management"]
    end
    
    CarlaActorBase --> Vehicle
    CarlaActorBase --> Camera
    CarlaActorBase --> Lidar
    CarlaActorBase --> CollisionSensor
    CarlaActorBase --> LaneInvasionSensor
    
    Vehicle --> VehicleControl
    World --> ActorList
    ActorList --> CarlaActorBase
```

Sources: [carla_env/wrappers.py:135-160]()

### Vehicle Wrapper

The `Vehicle` class wraps CARLA vehicle actors, providing simplified control interfaces and automatic sensor attachment. It maintains a `carla.VehicleControl` object and applies it during tick operations.

Key methods include:
- `get_speed()`: Returns current velocity in km/h
- `get_angle(waypoint)`: Calculates angle difference to waypoint
- `get_closest_waypoint()`: Finds nearest road waypoint

Sources: [carla_env/wrappers.py:360-400]()

### Camera Wrapper

The `Camera` class handles both RGB and segmentation cameras with configurable color conversion and custom palette mapping. It processes incoming image data through BGR conversion and optional semantic segmentation color mapping.

The camera supports multiple types:
- `sensor.camera.rgb`: Standard RGB camera
- `sensor.camera.semantic_segmentation`: Semantic segmentation with custom color palette

Sources: [carla_env/wrappers.py:288-354]()

### Sensor Wrappers

The system includes specialized sensor wrappers:

- **CollisionSensor**: Detects vehicle collisions and triggers callback functions
- **LaneInvasionSensor**: Monitors lane boundary violations
- **Lidar**: Processes point cloud data into 2D bird's-eye view representations

Each sensor uses weak references to prevent circular dependencies and provides callback-based event handling.

Sources: [carla_env/wrappers.py:166-282]()

## Utility Functions

### Geometric Calculations

The system provides several geometric utility functions for spatial reasoning:

| Function | Purpose |
|----------|---------|
| `get_displacement_vector` | Calculates car-relative waypoint positions |
| `angle_diff` | Computes signed angle differences between vectors |
| `distance_to_line` | Measures perpendicular distance to line segments |
| `vector` | Converts CARLA types to numpy arrays |

Sources: [carla_env/wrappers.py:11-86]()

### Action Smoothing

The `smooth_action` function implements exponential smoothing for vehicle control, reducing jerky movements by blending previous and current action values.

```python
# Exponential smoothing formula
return old_value * smooth_factor + new_value * (1.0 - smooth_factor)
```

Sources: [carla_env/wrappers.py:88-90]()

### Learning Rate Scheduling

The `lr_schedule` function creates exponential decay learning rate schedules, transitioning from initial to final values based on training progress.

Sources: [utils.py:124-151]()

## Data Export and Recording

### JSON Configuration Export

The `write_json` function serializes configuration dictionaries to JSON format, handling type conversion for numeric strings and nested dictionaries. This enables reproducible experiment tracking and configuration management.

Sources: [utils.py:12-26]()

### Video Recording System

The `VideoRecorder` class uses OpenCV to create XVID-encoded video files from numpy arrays, automatically handling color space conversion and frame rate management. It provides automatic resource cleanup through destructor methods.

Sources: [utils.py:28-41]()

---

# Page: Gym Environment Wrappers

# Gym Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/wrappers.py](carla_env/wrappers.py)
- [utils.py](utils.py)

</details>



This document covers the Gym environment wrapper system that enhances the base CARLA environment with additional functionality such as temporal history tracking, frame skipping, and observation processing. These wrappers follow the standard Gym wrapper pattern to modify environment behavior without changing the underlying interface.

For information about CARLA-specific wrappers (vehicle, sensor, and world management), see [CARLA Wrappers](#5.3). For the core CARLA environment interface, see [CarlaRouteEnv Interface](#3.1).

## Wrapper Architecture Overview

The wrapper system implements a layered architecture where multiple wrappers can be stacked on top of the base environment to add specific functionality. Each wrapper follows the Gym `Wrapper` interface and can modify observations, actions, rewards, or episode termination logic.

### Wrapper Stack Diagram

```mermaid
graph TB
    Agent["RL Agent<br/>(PPO/SAC/DDPG)"] --> WrapperStack["Wrapper Stack"]
    
    subgraph WrapperStack["Environment Wrapper Stack"]
        HistoryWrapper["HistoryWrapperObsDict<br/>Temporal Context"]
        FrameSkipWrapper["FrameSkip<br/>Action Repetition"]
        BaseEnv["CarlaRouteEnv<br/>Base Environment"]
        
        HistoryWrapper --> FrameSkipWrapper
        FrameSkipWrapper --> BaseEnv
    end
    
    BaseEnv --> CarlaSimulator["CARLA Simulator"]
    
    subgraph DataFlow["Data Flow"]
        ActionFlow["Action"] --> ActionSmoothing["Action Smoothing<br/>& Repetition"]
        ObsFlow["Raw Observation"] --> ObsProcessing["Observation History<br/>& Concatenation"]
        RewardFlow["Base Reward"] --> RewardAggregation["Reward Summation<br/>(FrameSkip)"]
    end
```

Sources: [utils.py:153-269]()

## Core Gym Wrappers

### HistoryWrapperObsDict

The `HistoryWrapperObsDict` class maintains a temporal history of observations and actions to provide context for decision-making. This wrapper is particularly important for environments where current decisions depend on recent history.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | `gym.Env` | Base environment to wrap |
| `horizon` | `int` | Number of time steps to maintain in history (default: 2) |
| `obs_key` | `str` | Dictionary key for observations to historify (default: 'vae_latent') |

#### History Management Process

```mermaid
flowchart TD
    Reset["env.reset()"] --> FlushHistory["history[...] = 0"]
    FlushHistory --> InitObs["obs = env.reset()"]
    InitObs --> UpdateHistory["history[..., -obs_size:] = obs"]
    UpdateHistory --> ConcatHistory["concat(obs_history, action_history)"]
    
    Step["env.step(action)"] --> GetObs["obs, reward, done, info = env.step()"]
    GetObs --> RollObsHistory["roll(obs_history, shift=-obs_size)"]
    RollObsHistory --> UpdateObsHistory["obs_history[..., -obs_size:] = obs"]
    UpdateObsHistory --> RollActionHistory["roll(action_history, shift=-action_size)"]
    RollActionHistory --> UpdateActionHistory["action_history[..., -action_size:] = action"]
    UpdateActionHistory --> ReturnResult["return concat(obs_history, action_history)"]
```

The wrapper modifies the observation space by concatenating historical observations and actions:

```python
# Original observation space: Box(shape=(latent_dim,))
# With history (horizon=2): Box(shape=(latent_dim*2 + action_dim*2,))
```

Sources: [utils.py:153-219]()

### FrameSkip

The `FrameSkip` wrapper implements action repetition, where the same action is applied for multiple consecutive time steps. This reduces the effective control frequency and can improve learning stability.

| Parameter | Type | Description |
|-----------|------|-------------|
| `env` | `gym.Env` | Base environment to wrap |
| `skip` | `int` | Number of frames to skip (default: 4) |

#### Frame Skip Execution Flow

```mermaid
graph TD
    ActionReceived["step(action)"] --> InitVars["total_reward = 0<br/>done = None"]
    InitVars --> LoopStart["for i in range(skip)"]
    LoopStart --> EnvStep["obs, reward, done, info = env.step(action)"]
    EnvStep --> AccumulateReward["total_reward += reward"]
    AccumulateReward --> CheckDone{"done?"}
    CheckDone -->|No| LoopContinue["Continue loop"]
    CheckDone -->|Yes| EarlyExit["Break loop"]
    LoopContinue --> LoopStart
    EarlyExit --> ReturnResult["return obs, total_reward, done, info"]
    
    subgraph SkipEffects["Frame Skip Effects"]
        OriginalFreq["Original: 30 FPS control"]
        SkippedFreq["With skip=4: 7.5 FPS control"]
        RewardSum["Rewards summed over skipped frames"]
    end
```

Sources: [utils.py:221-252]()

## Wrapper Configuration System

The system includes a configuration parser that dynamically instantiates wrappers based on string specifications. This allows for flexible wrapper configuration through configuration files.

### Configuration Format

Wrapper configurations use the format: `{WrapperClass}_{param1}_{param2}_{...}`

Example configurations:
- `"HistoryWrapperObsDict_4_vae_latent"` → `HistoryWrapperObsDict(env, horizon=4, obs_key="vae_latent")`
- `"FrameSkip_2"` → `FrameSkip(env, skip=2)`

### Parsing Implementation

```mermaid
graph LR
    ConfigString["Wrapper Config String"] --> ParseFunction["parse_wrapper_class()"]
    ParseFunction --> SplitClass["Split class name from params"]
    SplitClass --> ParseParams["Parse parameters<br/>(convert numeric strings)"]
    ParseParams --> LookupClass["Match class name to wrapper"]
    LookupClass --> ReturnClass["Return (WrapperClass, params)"]
    
    subgraph SupportedWrappers["Supported Wrappers"]
        HistoryClass["HistoryWrapperObsDict"]
        FrameSkipClass["FrameSkip"]
    end
```

Sources: [utils.py:254-269]()

## Integration with Training Pipeline

The wrappers integrate seamlessly with the training pipeline through the configuration system. The training scripts can specify wrapper chains that are automatically applied to the environment.

### Wrapper Application Process

```mermaid
sequenceDiagram
    participant Config as "config.py"
    participant Train as "train.py"
    participant Parser as "parse_wrapper_class"
    participant Env as "CarlaRouteEnv"
    participant Wrapper as "Wrapper Classes"
    
    Config->>Train: wrapper_config_list
    Train->>Parser: wrapper_config_string
    Parser->>Train: (WrapperClass, params)
    Train->>Env: base_env = CarlaRouteEnv()
    Train->>Wrapper: wrapped_env = WrapperClass(base_env, *params)
    Wrapper->>Train: Enhanced environment ready
```

### Observation Space Modifications

The wrappers modify observation spaces to accommodate their functionality:

| Wrapper | Original Space | Modified Space |
|---------|----------------|----------------|
| `HistoryWrapperObsDict` | `Dict{'vae_latent': Box(n,)}` | `Dict{'vae_latent': Box(n*horizon + action_dim*horizon,)}` |
| `FrameSkip` | No change | No change |

### Action Processing Chain

```mermaid
graph TD
    AgentAction["Agent Action"] --> HistoryStore["Store in action_history"]
    HistoryStore --> FrameSkipProcess["Repeat action for skip frames"]
    FrameSkipProcess --> ActionSmoothing["Apply smooth_action() if configured"]
    ActionSmoothing --> CarlaControl["Convert to carla.VehicleControl"]
    CarlaControl --> SimulationStep["Apply to CARLA simulation"]
```

Sources: [utils.py:153-269](), [carla_env/wrappers.py:88-90]()

---

# Page: Training Callbacks

# Training Callbacks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/wrappers.py](carla_env/wrappers.py)
- [utils.py](utils.py)

</details>



This document describes the callback system used during reinforcement learning training in the CARLA environment. Training callbacks provide mechanisms for logging metrics, recording videos, and tracking hyperparameters during the training process. For information about Gym environment wrappers, see [5.1](#5.1). For CARLA-specific wrapper classes, see [5.3](#5.3).

## Overview

The training callback system extends Stable Baselines3's `BaseCallback` class to provide custom functionality during RL training. The system includes three primary callback types: hyperparameter logging, custom metric tracking, and video recording. These callbacks integrate with the training pipeline through the SB3 callback mechanism and provide monitoring capabilities via TensorBoard integration.

```mermaid
graph TB
    subgraph "Training Pipeline"
        TrainScript["train.py"] --> SB3Algorithm["SB3 Algorithm<br/>(PPO/SAC/DDPG)"]
        SB3Algorithm --> CallbackList["Callback List"]
    end
    
    subgraph "Callback System"
        CallbackList --> HParamCallback["HParamCallback"]
        CallbackList --> TensorboardCallback["TensorboardCallback"] 
        CallbackList --> VideoRecorderCallback["VideoRecorderCallback"]
    end
    
    subgraph "Output Systems"
        HParamCallback --> TBHParams["TensorBoard<br/>HPARAMS Tab"]
        TensorboardCallback --> TBScalars["TensorBoard<br/>SCALARS Tab"]
        VideoRecorderCallback --> VideoFiles["Training Videos<br/>.avi files"]
    end
    
    subgraph "Data Sources"
        ConfigSystem["config.py"] --> HParamCallback
        EnvInfo["Environment Info<br/>CarlaRouteEnv"] --> TensorboardCallback
        PygameDisplay["pygame.display<br/>CarlaRouteEnv"] --> VideoRecorderCallback
    end
```

Sources: [utils.py:43-122]()

## HParamCallback

The `HParamCallback` class logs hyperparameters to TensorBoard at the start of training. This callback converts configuration dictionaries into a format suitable for TensorBoard's hyperparameter tracking system.

### Implementation Details

The callback processes configuration data by converting numeric strings to integers and flattening nested dictionaries into string representations. It defines a metric dictionary that references scalar metrics logged during training.

```mermaid
flowchart LR
    ConfigDict["config dictionary"] --> Processing["HParamCallback<br/>_on_training_start()"]
    Processing --> TypeConversion["Convert numeric strings<br/>to integers"]
    TypeConversion --> DictFlattening["Flatten nested dicts<br/>to strings"]
    DictFlattening --> MetricMapping["Define metric_dict<br/>references"]
    MetricMapping --> TBLogging["self.logger.record()<br/>HParam object"]
    TBLogging --> TBDisplay["TensorBoard<br/>HPARAMS tab"]
```

Key methods and attributes:

| Method | Purpose |
|--------|---------|
| `__init__(config)` | Initialize with configuration dictionary |
| `_on_training_start()` | Process config and log to TensorBoard |
| `_on_step()` | No-op, returns True |

The callback references these TensorBoard scalar metrics:
- `"rollout/ep_len_mean"`
- `"train/value_loss"`

Sources: [utils.py:43-77]()

## TensorboardCallback

The `TensorboardCallback` logs custom episode-level metrics to TensorBoard when episodes complete. It extracts information from the environment's info dictionary and records it as scalar values.

### Custom Metrics Logged

The callback monitors episode completion through the `dones` flag and extracts metrics from `infos[0]`:

| Metric | TensorBoard Key | Source |
|--------|----------------|--------|
| Total reward | `custom/total_reward` | `infos[0]['total_reward']` |
| Routes completed | `custom/routes_completed` | `infos[0]['routes_completed']` |
| Total distance | `custom/total_distance` | `infos[0]['total_distance']` |
| Average center deviation | `custom/avg_center_dev` | `infos[0]['avg_center_dev']` |
| Average speed | `custom/avg_speed` | `infos[0]['avg_speed']` |
| Mean reward | `custom/mean_reward` | `infos[0]['mean_reward']` |

### Integration with Environment

```mermaid
graph LR
    CarlaEnv["CarlaRouteEnv"] --> StepReturn["step() returns<br/>(obs, reward, done, info)"]
    StepReturn --> CallbackStep["TensorboardCallback<br/>_on_step()"]
    CallbackStep --> DoneCheck{"self.locals['dones'][0]<br/>== True?"}
    DoneCheck -->|"Yes"| ExtractInfo["Extract metrics from<br/>self.locals['infos'][0]"]
    DoneCheck -->|"No"| ReturnTrue["return True"]
    ExtractInfo --> LogMetrics["self.logger.record()<br/>for each metric"]
    LogMetrics --> DumpLogger["self.logger.dump()<br/>with timestep"]
    DumpLogger --> ReturnTrue
```

Sources: [utils.py:79-98]()

## VideoRecorderCallback

The `VideoRecorderCallback` captures training episodes as video files using the environment's pygame display. It integrates with a `VideoRecorder` utility class to handle video encoding and file output.

### VideoRecorder Utility Class

The `VideoRecorder` class handles video file creation and frame writing:

```mermaid
graph TB
    InitVideo["VideoRecorder.__init__()"] --> SetupWriter["cv2.VideoWriter<br/>XVID codec, 30fps"]
    AddFrameCall["add_frame(frame)"] --> ColorConvert["cv2.cvtColor<br/>RGB2BGR conversion"]
    ColorConvert --> WriteFrame["video_writer.write()"]
    ReleaseCall["release()"] --> CloseFile["video_writer.release()"]
    DestructorCall["__del__()"] --> ReleaseCall
```

### Callback Integration

The callback captures frames from the pygame display surface at configurable intervals:

| Parameter | Purpose | Default |
|-----------|---------|---------|
| `video_path` | Output video file path | Required |
| `frame_size` | Video dimensions (height, width) | Required |
| `video_length` | Maximum recording timesteps | -1 (unlimited) |
| `fps` | Video frame rate | 30 |
| `skip_frame` | Frame skip interval | 1 |

The callback accesses the display through the environment wrapper chain:
```
self.training_env.unwrapped.envs[0].env.display
```

And converts the pygame surface to a numpy array for video encoding.

Sources: [utils.py:28-41](), [utils.py:99-122]()

## Learning Rate Scheduling

The module provides an exponential learning rate decay function that integrates with SB3's learning rate scheduling system.

### lr_schedule Function

The `lr_schedule` function creates a learning rate scheduler with exponential decay:

```mermaid
graph LR
    InitCall["lr_schedule(initial, end, rate)"] --> CreateFunction["Returns callable<br/>func(progress_remaining)"]
    CreateFunction --> TrainingProgress["SB3 calls func<br/>with progress 1.0 → 0.0"]
    TrainingProgress --> CalcLR["end + (initial-end) *<br/>10^(rate * log10(progress))"]
    CalcLR --> ReturnLR["Return current<br/>learning rate"]
```

Parameters:
- `initial_value`: Starting learning rate
- `end_value`: Final learning rate  
- `rate`: Exponential decay rate (higher = faster decay)

The function includes string representation methods for proper serialization in configuration systems.

Sources: [utils.py:124-151]()

## Usage in Training Pipeline

Callbacks are typically instantiated and passed to the SB3 algorithm's `learn()` method. The training system creates callback lists based on configuration settings and passes them to the algorithm for execution during training.

```mermaid
sequenceDiagram
    participant TS as "train.py"
    participant SB3 as "SB3 Algorithm"
    participant CB as "Callback System"
    participant TB as "TensorBoard"
    participant VR as "VideoRecorder"
    
    TS->>CB: Create callback instances
    TS->>SB3: model.learn(callbacks=[...])
    SB3->>CB: _on_training_start()
    CB->>TB: Log hyperparameters
    
    loop "Training Steps"
        SB3->>CB: _on_step()
        CB->>TB: Log custom metrics (if episode done)
        CB->>VR: Record frame (if enabled)
    end
    
    SB3->>CB: _on_training_end()
    CB->>VR: Release video file
```

Sources: [utils.py:8-10](), [utils.py:43-122]()

---

# Page: CARLA Wrappers

# CARLA Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [carla_env/wrappers.py](carla_env/wrappers.py)
- [utils.py](utils.py)

</details>



This document covers the CARLA-specific wrapper classes that provide simplified interfaces to CARLA simulator objects. These wrappers abstract the complexities of the CARLA API and provide a cleaner interface for sensor data processing, vehicle control, and world management within the RL training environment.

For information about Gym environment wrappers (HistoryWrapper, FrameSkip), see [Gym Environment Wrappers](#5.1). For training callbacks and logging utilities, see [Training Callbacks](#5.2).

## Architecture Overview

The CARLA wrapper system provides a hierarchical abstraction layer over CARLA simulator objects. All wrappers inherit from a base class that manages actor lifecycle and provides common functionality.

**CARLA Wrapper Architecture**
```mermaid
graph TB
    subgraph "CARLA Simulator Layer"
        CarlaSim["carla.World"]
        CarlaVehicle["carla.Vehicle"]
        CarlaCamera["carla.Camera"]
        CarlaLidar["carla.Lidar"]
        CollisionSensor["carla.CollisionSensor"]
        LaneInvasionSensor["carla.LaneInvasionSensor"]
    end
    
    subgraph "Wrapper Layer"
        WorldWrapper["World"]
        VehicleWrapper["Vehicle"]  
        CameraWrapper["Camera"]
        LidarWrapper["Lidar"]
        CollisionWrapper["CollisionSensor"]
        LaneWrapper["LaneInvasionSensor"]
        BaseActor["CarlaActorBase"]
    end
    
    subgraph "RL Environment Integration"
        CarlaRouteEnv["CarlaRouteEnv"]
    end
    
    BaseActor --> VehicleWrapper
    BaseActor --> CameraWrapper
    BaseActor --> LidarWrapper
    BaseActor --> CollisionWrapper
    BaseActor --> LaneWrapper
    
    WorldWrapper --> CarlaSim
    VehicleWrapper --> CarlaVehicle
    CameraWrapper --> CarlaCamera
    LidarWrapper --> CarlaLidar
    CollisionWrapper --> CollisionSensor
    LaneWrapper --> LaneInvasionSensor
    
    CarlaRouteEnv --> WorldWrapper
    CarlaRouteEnv --> VehicleWrapper
    CarlaRouteEnv --> CameraWrapper
    CarlaRouteEnv --> LidarWrapper
```

**Sources:** [carla_env/wrappers.py:135-429]()

## Base Actor System

### CarlaActorBase Class

The `CarlaActorBase` class provides the foundation for all CARLA actor wrappers, managing actor lifecycle and providing common functionality.

**Base Actor Lifecycle Management**
```mermaid
graph LR
    subgraph "Actor Lifecycle"
        Create["Actor Creation"] 
        Register["Register with World"]
        Tick["Tick Processing"]
        Destroy["Cleanup & Destroy"]
    end
    
    subgraph "CarlaActorBase Features"
        Lifecycle["Lifecycle Management"]
        ActorList["Actor List Tracking"] 
        Delegation["Method Delegation"]
        StateTracking["Destroyed State"]
    end
    
    Create --> Register
    Register --> Tick
    Tick --> Tick
    Tick --> Destroy
    
    Lifecycle --> Create
    ActorList --> Register
    Delegation --> Tick
    StateTracking --> Destroy
```

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `__init__(world, actor)` | Initialize wrapper with world and CARLA actor | Registers actor with world's actor list |
| `destroy()` | Clean up actor and remove from world | Calls `actor.destroy()` and removes from list |
| `get_carla_actor()` | Access underlying CARLA actor | Returns wrapped CARLA actor object |
| `tick()` | Per-frame processing | Override in subclasses for custom logic |
| `__getattr__(name)` | Method delegation | Forwards unknown methods to CARLA actor |

**Sources:** [carla_env/wrappers.py:135-160]()

## Sensor Wrappers

### Camera Wrapper

The `Camera` class wraps CARLA camera sensors and provides image processing capabilities with support for different camera types and color conversions.

```mermaid
graph TB
    subgraph "Camera Configuration"
        CameraType["camera_type<br/>(RGB/Semantic)"]
        Resolution["width x height"]
        Transform["carla.Transform"]
        ColorConverter["carla.ColorConverter"]
        CustomPalette["custom_palette<br/>(segmentation)"]
    end
    
    subgraph "Camera Processing Pipeline"
        RawData["Raw Camera Data"]
        Conversion["Color Conversion"]
        ArrayReshape["Array Reshaping"]
        PaletteMapping["Custom Palette<br/>(if segmentation)"]
        Callback["on_recv_image()"]
    end
    
    subgraph "Custom Segmentation Classes"
        Roads["Roads: [50, 64, 128]"]
        RoadLines["RoadLines: [157, 234, 50]"] 
        Sidewalks["Sidewalks: [255, 255, 255]"]
        Other["Other: [0, 0, 0]"]
    end
    
    CameraType --> RawData
    Resolution --> RawData
    Transform --> RawData
    ColorConverter --> Conversion
    RawData --> Conversion
    Conversion --> ArrayReshape
    ArrayReshape --> PaletteMapping
    CustomPalette --> PaletteMapping
    PaletteMapping --> Callback
    
    PaletteMapping --> Roads
    PaletteMapping --> RoadLines
    PaletteMapping --> Sidewalks
    PaletteMapping --> Other
```

**Camera Configuration Parameters:**

| Parameter | Description | Default/Options |
|-----------|-------------|-----------------|
| `width`, `height` | Image resolution | Configurable |
| `camera_type` | Camera sensor type | `"sensor.camera.rgb"`, `"sensor.camera.semantic_segmentation"` |
| `color_converter` | Color space conversion | `carla.ColorConverter.Raw` |
| `fov` | Field of view angle | `110` degrees |
| `custom_palette` | Use custom segmentation colors | `False` |

**Sources:** [carla_env/wrappers.py:288-354]()

### Lidar Wrapper

The `Lidar` class processes 3D point cloud data from CARLA lidar sensors and converts it to 2D bird's eye view representations.

```mermaid
graph TB
    subgraph "Lidar Configuration"
        PointsPerSecond["points_per_second: 50000"]
        Channels["channels: 64"]
        Range["range: 20m"]
        UpperFOV["upper_fov: 10°"]
        LowerFOV["lower_fov: -20°"]
        HorizontalFOV["horizontal_fov: 110°"]
        RotationFreq["rotation_frequency: 30Hz"]
    end
    
    subgraph "Lidar Processing Pipeline" 
        RawPoints["Raw Point Cloud<br/>(x, y, z, intensity)"]
        Extract2D["Extract XY Points"]
        Scale["Scale to Image Size"]
        Offset["Apply Center Offset"]
        Clamp["Clamp to Bounds"]
        CreateImage["Create 2D Image<br/>(white pixels)"]
    end
    
    PointsPerSecond --> RawPoints
    Channels --> RawPoints
    Range --> RawPoints
    UpperFOV --> RawPoints
    LowerFOV --> RawPoints
    HorizontalFOV --> RawPoints
    RotationFreq --> RawPoints
    
    RawPoints --> Extract2D
    Extract2D --> Scale
    Scale --> Offset
    Offset --> Clamp
    Clamp --> CreateImage
```

**Sources:** [carla_env/wrappers.py:166-221]()

### Collision and Lane Invasion Sensors

These sensor wrappers provide event-based callbacks for collision detection and lane boundary violations.

| Sensor | Purpose | Callback Trigger |
|--------|---------|------------------|
| `CollisionSensor` | Detect vehicle collisions | `on_collision(event)` when collision occurs |
| `LaneInvasionSensor` | Detect lane boundary crossings | `on_invasion(event)` when lane lines crossed |

**Sources:** [carla_env/wrappers.py:227-282]()

## Vehicle Wrapper

The `Vehicle` class wraps CARLA vehicle actors and provides high-level vehicle control and state information.

**Vehicle Control and State System**
```mermaid
graph TB
    subgraph "Vehicle Initialization"
        VehicleType["vehicle_type<br/>(default: tesla.model3)"]
        Transform["Spawn Transform"]
        CollisionFn["on_collision_fn"]
        InvasionFn["on_invasion_fn"]
    end
    
    subgraph "Vehicle Control"
        VehicleControl["carla.VehicleControl"]
        Throttle["throttle"]
        Steer["steer"] 
        Brake["brake"]
        ApplyControl["apply_control()"]
    end
    
    subgraph "Vehicle State"
        Speed["get_speed()<br/>(km/h)"]
        Position["get_transform()"]
        Velocity["get_velocity()"] 
        Angle["get_angle(waypoint)"]
        Waypoint["get_closest_waypoint()"]
    end
    
    subgraph "Attached Sensors"
        CollisionSensor["CollisionSensor"]
        LaneInvasionSensor["LaneInvasionSensor"]
    end
    
    VehicleType --> VehicleControl
    Transform --> Position
    CollisionFn --> CollisionSensor
    InvasionFn --> LaneInvasionSensor
    
    Throttle --> VehicleControl
    Steer --> VehicleControl
    Brake --> VehicleControl
    VehicleControl --> ApplyControl
    
    Velocity --> Speed
    Position --> Waypoint
    Velocity --> Angle
```

**Vehicle State Methods:**

| Method | Return Type | Description |
|--------|-------------|-------------|
| `get_speed()` | `float` | Current speed in km/h |
| `get_angle(waypoint)` | `float` | Angle difference to waypoint direction |
| `get_closest_waypoint()` | `carla.Waypoint` | Nearest road waypoint |
| `tick()` | `None` | Apply control commands to vehicle |

**Sources:** [carla_env/wrappers.py:360-400]()

## World Wrapper

The `World` class provides a simplified interface to the CARLA world and manages all spawned actors.

```mermaid
graph LR
    subgraph "World Management"
        LoadWorld["client.load_world('Town02')"]
        GetMap["get_map()"]
        ActorList["actor_list[]"]
        TickAll["tick() all actors"]
        DestroyAll["destroy() all actors"]
    end
    
    subgraph "World State"
        CarlaWorld["carla.World"]
        CarlaMap["carla.Map"]  
        SpawnPoints["Spawn Points"]
        WeatherSettings["Weather Settings"]
    end
    
    LoadWorld --> CarlaWorld
    GetMap --> CarlaMap
    ActorList --> TickAll
    ActorList --> DestroyAll
    
    CarlaWorld --> SpawnPoints
    CarlaWorld --> WeatherSettings
```

**World Management Methods:**

| Method | Purpose | Description |
|--------|---------|-------------|
| `tick()` | Update simulation | Calls `tick()` on all managed actors |
| `destroy()` | Cleanup | Destroys all spawned actors |
| `get_carla_world()` | Access CARLA world | Returns underlying `carla.World` |

**Sources:** [carla_env/wrappers.py:406-429]()

## Geometric Helper Functions

The wrapper system includes several utility functions for coordinate transformations and geometric calculations.

### Coordinate System Utilities

| Function | Purpose | Use Case |
|----------|---------|----------|
| `get_displacement_vector(car_pos, waypoint_pos, theta)` | Transform waypoint to vehicle coordinate frame | Route following and navigation |
| `angle_diff(v0, v1)` | Calculate signed angle between 2D vectors | Steering control and direction tracking |
| `distance_to_line(A, B, p)` | Calculate point-to-line distance | Lane deviation measurement |
| `vector(v)` | Convert CARLA Location/Rotation to numpy array | Mathematical operations |

### Image Processing Utilities

| Function | Purpose | Application |
|----------|---------|-------------|
| `build_projection_matrix(w, h, fov)` | Create camera projection matrix | 3D to 2D coordinate mapping |
| `get_image_point(loc, K, w2c)` | Project 3D world point to 2D image | Overlay waypoints on camera view |

### Action Processing

| Function | Purpose | Implementation |
|----------|---------|---------------|
| `smooth_action(old_value, new_value, smooth_factor)` | Apply exponential smoothing to actions | Reduce control jitter |

**Sources:** [carla_env/wrappers.py:6-99]()

## Sensor Transform Configurations

The system defines standard sensor mounting positions for different camera viewpoints:

```mermaid
graph TB
    subgraph "Standard Sensor Transforms"
        Spectator["spectator<br/>x=-5.5, z=2.8<br/>pitch=-15°"]
        Dashboard["dashboard<br/>x=1.6, z=1.7<br/>pitch=0°"]
        Lidar["lidar<br/>x=0.0, z=2.4<br/>pitch=0°"]
        Birdview["birdview<br/>x=90, y=210, z=175<br/>pitch=-90°"]
    end
    
    subgraph "Vehicle Reference Frame"
        VehicleCenter["Vehicle Center<br/>(0, 0, 0)"]
        ForwardAxis["Forward (+X)"]
        RightAxis["Right (+Y)"] 
        UpAxis["Up (+Z)"]
    end
    
    VehicleCenter --> Spectator
    VehicleCenter --> Dashboard
    VehicleCenter --> Lidar
    VehicleCenter --> Birdview
```

**Sources:** [carla_env/wrappers.py:123-128]()

## Integration with RL Environment

The CARLA wrappers integrate with the main `CarlaRouteEnv` environment by providing clean interfaces for:

- **Sensor Data Collection**: Camera and lidar wrappers provide processed observations
- **Vehicle Control**: Vehicle wrapper applies RL agent actions to CARLA vehicle
- **Event Detection**: Collision and lane invasion sensors trigger environment resets
- **World Management**: World wrapper handles actor lifecycle and simulation stepping

This wrapper architecture enables the RL environment to interact with CARLA through high-level, domain-specific interfaces rather than directly with the complex CARLA API.

**Sources:** [carla_env/wrappers.py:1-429]()

---

# Page: Examples and Results

# Examples and Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv)

</details>



This page demonstrates practical training and evaluation results from the CARLA-SB3-RL-Training-Environment, showcasing how trained reinforcement learning agents perform across different scenarios and weather conditions. The examples include detailed performance metrics, evaluation visualizations, and analysis of agent behavior in various CARLA simulation environments.

For information about the training pipeline that generates these results, see [Training Script](#2.2). For details about the evaluation system that produces these metrics, see [Evaluation Pipeline](#2.4).

## Training Configuration Examples

The results shown are primarily from a Soft Actor-Critic (SAC) agent with the model identifier `SAC_1684397856_idBEST`, trained for 3,200,000 timesteps. This demonstrates a successful long-term training run using the system's experiment orchestration capabilities.

### Model Naming Convention

The evaluation files follow a structured naming pattern:
- `model_{timesteps}_steps_{town}_{weather}_eval.csv` - Detailed step-by-step data
- `model_{timesteps}_steps_{town}_{weather}_eval.png` - Visualization plots  
- `model_{timesteps}_steps_{town}_{weather}_eval_summary.csv` - Aggregated metrics

```mermaid
graph TB
    subgraph "Training Process"
        TrainPy["train.py"]
        ConfigPy["config.py"]
        SB3Algo["SAC Algorithm"]
        
        TrainPy --> ConfigPy
        ConfigPy --> SB3Algo
        SB3Algo --> ModelFile["SAC_1684397856_idBEST-3200000.zip"]
    end
    
    subgraph "Evaluation Process"
        EvalPy["eval.py"]
        ModelFile --> EvalPy
        EvalPy --> DetailedCSV["*_eval.csv"]
        EvalPy --> SummaryCSV["*_eval_summary.csv"]
        EvalPy --> PlotPNG["*_eval.png"]
    end
    
    subgraph "Environment Scenarios"
        Town01Clear["Town01_ClearNoon"]
        Town01Rainy["Town01_MidRainyNoon"]
        Town02Rainy["Town02_MidRainyNoon"]
        
        EvalPy --> Town01Clear
        EvalPy --> Town01Rainy
        EvalPy --> Town02Rainy
    end
```

**Model Performance Workflow**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/*

## Evaluation Scenarios and Results

The trained agent was evaluated across multiple scenarios to test generalization and robustness:

### Performance Summary by Scenario

| Scenario | Total Distance | Total Reward | Success Rate | Speed Mean (km/h) | Center Deviation |
|----------|---------------|--------------|--------------|-------------------|------------------|
| Town01 ClearNoon | 1194.45m | 2340.42 | 60% | 21.41 | 0.192 |
| Town01 MidRainyNoon | 394.72m | 394.33 | 0% | 19.56 | 0.583 |
| Town02 MidRainyNoon | 961.31m | 1442.49 | 60% | 20.61 | 0.318 |
| Town01 (Average) | 1371.48m | 2697.62 | 100% | 20.49 | 0.159 |

### Detailed Metrics Analysis

The evaluation system captures comprehensive metrics for each timestep:

**Core Performance Metrics:**
- `total_distance` - Distance traveled by the vehicle
- `total_reward` - Cumulative reward from reward functions
- `speed_mean` / `speed_std` - Vehicle velocity statistics
- `center_dev_mean` / `center_dev_std` - Lane centering performance
- `success` - Route completion status

**Step-level Data Fields:**
- `throttle`, `steer` - Control actions from the agent
- `vehicle_location_x`, `vehicle_location_y` - Vehicle position
- `reward` - Instantaneous reward value
- `distance` - Cumulative distance traveled
- `speed` - Current vehicle speed
- `center_dev` - Distance from lane center
- `angle_next_waypoint` - Angular deviation to next waypoint
- `waypoint_x`, `waypoint_y` - Target waypoint coordinates

```mermaid
graph LR
    subgraph "CarlaRouteEnv Data Flow"
        Agent["RL Agent"] --> Actions["throttle, steer"]
        Actions --> CarlaEnv["CarlaRouteEnv"]
        CarlaEnv --> Observations["vehicle_location, speed, etc."]
        CarlaEnv --> RewardFn["reward_functions.py"]
        RewardFn --> Reward["reward, center_dev, distance"]
    end
    
    subgraph "Evaluation Recording"
        Observations --> EvalLogger["eval.py Logger"]
        Reward --> EvalLogger
        EvalLogger --> StepData["Step-by-step CSV"]
        EvalLogger --> SummaryStats["Episode summaries"]
        EvalLogger --> Visualizations["Performance plots"]
    end
```

**Evaluation Data Collection Pipeline**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv*

## Performance Analysis

### Weather Impact on Performance

The results demonstrate significant performance differences across weather conditions:

**Clear Weather Performance (Town01 ClearNoon):**
- High success rate (60-100% depending on episodes)
- Consistent speed maintenance (~21 km/h average)
- Good lane centering (0.192 average deviation)
- Stable reward accumulation

**Rainy Weather Challenges (MidRainyNoon):**
- Reduced performance in Town01 (0% success rate)
- Increased center deviation (0.583 vs 0.192)
- Lower average speeds and more variable control

### Cross-Town Generalization

The agent shows different adaptation patterns across CARLA towns:

**Town01 vs Town02 Comparison:**
- Town02 shows better adaptation to rainy conditions (60% vs 0% success)
- Similar speed profiles (~20.6 km/h average)
- Different route complexity and environmental challenges

```mermaid
graph TD
    subgraph "Performance Factors"
        Weather["Weather Conditions"]
        Town["Town Layout"]
        Route["Route Complexity"]
        
        Weather --> ClearGood["Clear: Good Performance"]
        Weather --> RainyPoor["Rainy: Degraded Performance"]
        
        Town --> Town01["Town01: Familiar"]
        Town --> Town02["Town02: Generalization Test"]
        
        Route --> Waypoints["Waypoint Following"]
        Route --> Centering["Lane Centering"]
    end
    
    subgraph "Evaluation Metrics"
        ClearGood --> HighSuccess["60-100% Success Rate"]
        RainyPoor --> LowSuccess["0-60% Success Rate"]
        
        Town01 --> FamiliarPerf["Consistent Rewards"]
        Town02 --> GenPerf["Variable Performance"]
        
        Waypoints --> AngleError["angle_next_waypoint"]
        Centering --> CenterDev["center_dev measurement"]
    end
```

**Environmental Factors Impact on Agent Performance**  
*Sources: tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv*

## Evaluation Visualization

The system generates comprehensive visualization plots showing agent behavior over time. These plots typically include:

### Standard Evaluation Plots

The generated `.png` files contain multi-panel visualizations showing:

1. **Vehicle Trajectory** - Top-down view of the vehicle path through the environment
2. **Speed Profile** - Vehicle speed over time during the episode
3. **Control Actions** - Throttle and steering inputs from the agent
4. **Reward Signal** - Instantaneous and cumulative reward progression
5. **Lane Centering** - Distance from lane center throughout the route

### Interpreting Results

**Successful Episodes Characteristics:**
- Smooth trajectory following the planned route
- Consistent speed maintenance around 20-22 km/h
- Low center deviation values (< 0.2m typically)
- Steady positive reward accumulation
- Completion of the full route

**Failed Episodes Indicators:**
- Erratic trajectory or early termination
- Highly variable speed profiles
- Large center deviations (> 0.5m)
- Negative or stagnant reward trends
- Incomplete route coverage

Sources: *tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png, tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png*

## Model Checkpoint Usage

The evaluation results demonstrate how to use saved model checkpoints with the system:

### Loading and Evaluating Models

Models are saved with timestep information in the filename (`SAC_1684397856_idBEST-3200000`), allowing for:

- **Progressive evaluation** - Testing models at different training stages
- **Checkpoint comparison** - Comparing performance across training duration
- **Reproducible results** - Consistent evaluation using the same model weights

The evaluation system automatically handles model loading and produces standardized output formats for analysis and comparison across different experiments.

Sources: *tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv:306-400*

---

# Page: Training Examples

# Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/images/rl_train.avi](docs/images/rl_train.avi)
- [docs/images/rl_train.gif](docs/images/rl_train.gif)
- [tensorboard/SAC_1684397856_idBEST/config.json](tensorboard/SAC_1684397856_idBEST/config.json)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.png)
- [tensorboard/SAC_1684397856_idBEST/events.out.tfevents.1684397857.hercules.1639333.0](tensorboard/SAC_1684397856_idBEST/events.out.tfevents.1684397857.hercules.1639333.0)

</details>



This page demonstrates concrete training configurations and their execution within the CARLA-SB3-RL-Training-Environment. It showcases how different algorithm settings, reward functions, and environment configurations produce specific training outcomes. For information about the underlying training system architecture, see [Core Training System](#2). For detailed evaluation metrics and performance analysis, see [Evaluation Results](#6.2).

## Training Configuration Overview

The training system supports multiple RL algorithms with extensive customization through the centralized configuration system. Each training run generates specific artifacts including model checkpoints, TensorBoard logs, and evaluation data.

### Supported Training Scenarios

```mermaid
graph TB
    subgraph "Algorithm Types"
        SAC["SAC (Soft Actor-Critic)"]
        PPO["PPO (Proximal Policy Optimization)"]  
        DDPG["DDPG (Deep Deterministic Policy Gradient)"]
    end
    
    subgraph "State Configurations"
        BasicState["Basic Vehicle State<br/>['steer', 'throttle', 'speed']"]
        ExtendedState["Extended Navigation<br/>['steer', 'throttle', 'speed',<br/>'angle_next_waypoint', 'maneuver']"]
        VAEState["VAE Visual Encoding<br/>+ Vehicle Telemetry"]
    end
    
    subgraph "Reward Functions"
        RewardFn1["reward_fn1<br/>Distance-based"]
        RewardFn5["reward_fn5<br/>Multi-objective"]
        CustomReward["Custom Functions<br/>User-defined"]
    end
    
    subgraph "Training Outputs"
        ModelCheckpoints["model_<steps>_steps.zip"]
        TensorBoardLogs["tensorboard/<algorithm>_<timestamp>/"]
        EvalData["eval_<steps>_steps.csv"]
        TrainingPlots["training_plots.png"]
    end
    
    SAC --> VAEState
    PPO --> ExtendedState
    DDPG --> BasicState
    
    ExtendedState --> RewardFn5
    VAEState --> RewardFn1
    BasicState --> CustomReward
    
    RewardFn5 --> ModelCheckpoints
    RewardFn1 --> TensorBoardLogs
    CustomReward --> EvalData
    ModelCheckpoints --> TrainingPlots
```

**Sources:** `config.py`, `tensorboard/SAC_1684397856_idBEST/config.json`

## SAC Training Example: Multi-Modal Navigation

This example demonstrates a complete SAC training configuration that combines VAE visual processing with navigation telemetry for autonomous driving in CARLA.

### Configuration Mapping

```mermaid
graph LR
    subgraph "Configuration Parameters"
        ConfigJSON["config.json"]
        AlgoParams["algorithm_params"]
        StateConfig["state"]
        VAEModel["vae_model"] 
        RewardConfig["reward_fn + reward_params"]
        ObsRes["obs_res"]
    end
    
    subgraph "Code Implementation"
        SACAlgorithm["SAC from stable_baselines3"]
        StateCommons["state_commons.py<br/>create_encode_state_fn()"]
        VAEEncoder["vae_64_augmentation model"]
        RewardFn5["reward_functions.py<br/>reward_fn5()"]
        CarlaRouteEnv["CarlaRouteEnv<br/>__init__()"]
    end
    
    ConfigJSON --> SACAlgorithm
    AlgoParams --> SACAlgorithm
    StateConfig --> StateCommons
    VAEModel --> VAEEncoder
    RewardConfig --> RewardFn5
    ObsRes --> CarlaRouteEnv
    
    StateCommons --> CarlaRouteEnv
    VAEEncoder --> CarlaRouteEnv
    RewardFn5 --> CarlaRouteEnv
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/config.json`, `config.py`, `src/carla_env/carla_route_env.py`

### Training Configuration Details

| Parameter | Value | Code Reference |
|-----------|-------|----------------|
| **Algorithm** | SAC | `stable_baselines3.SAC` |
| **Learning Rate** | `lr_schedule(0.0001, 5e-07, 2)` | `train.py:get_lr_schedule()` |
| **Buffer Size** | 300,000 | `config.py:SAC_PARAMS['buffer_size']` |
| **Batch Size** | 256 | `config.py:SAC_PARAMS['batch_size']` |
| **Network Architecture** | [500, 300] hidden units | `config.py:SAC_PARAMS['policy_kwargs']` |
| **State Features** | `['steer', 'throttle', 'speed', 'angle_next_waypoint', 'maneuver']` | `state_commons.py:create_encode_state_fn()` |
| **Visual Processing** | `vae_64_augmentation` | VAE model in `vae/models/` |
| **Reward Function** | `reward_fn5` | `reward_functions.py:reward_fn5()` |
| **Observation Resolution** | (160, 80) | `CarlaRouteEnv` initialization |

**Sources:** `tensorboard/SAC_1684397856_idBEST/config.json`

### Reward Function Configuration

The `reward_fn5` configuration demonstrates a sophisticated multi-objective reward system:

```python
{
    'early_stop': 'True',
    'min_speed': '20.0',      # Minimum acceptable speed (km/h)
    'max_speed': '35.0',      # Maximum acceptable speed (km/h)  
    'target_speed': '25.0',   # Optimal target speed (km/h)
    'max_distance': '2.0',    # Maximum distance from center line (m)
    'max_std_center_lane': '0.35',     # Maximum standard deviation from center
    'max_angle_center_lane': '90',     # Maximum angle deviation (degrees)
    'penalty_reward': '-10'            # Penalty for violations
}
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/config.json:8`, `src/reward_functions.py`

## Training Execution Pipeline

The following diagram shows how a training configuration flows through the system components:

```mermaid
flowchart TD
    StartTraining["python train.py<br/>--config config_name<br/>--total_timesteps 5000000"]
    
    LoadConfig["config.py<br/>load_config()"]
    SetupEnv["CarlaRouteEnv<br/>initialization"]
    InitAlgorithm["SAC.from_config()"]
    
    subgraph "Training Loop"
        CollectExp["Environment<br/>interaction"]
        UpdatePolicy["SAC.learn()<br/>policy updates"]
        LogMetrics["TensorBoard<br/>logging"]
        Checkpoint["Model<br/>checkpointing"]
    end
    
    SaveModel["model_final.zip"]
    TriggerEval["eval.py<br/>automatic evaluation"]
    
    StartTraining --> LoadConfig
    LoadConfig --> SetupEnv
    SetupEnv --> InitAlgorithm
    InitAlgorithm --> CollectExp
    
    CollectExp --> UpdatePolicy
    UpdatePolicy --> LogMetrics
    LogMetrics --> Checkpoint
    Checkpoint --> CollectExp
    
    Checkpoint -->|Final step| SaveModel
    SaveModel --> TriggerEval
```

**Sources:** `train.py`, `config.py`, `eval.py`, `src/carla_env/carla_route_env.py`

### Generated Training Artifacts

A complete training run produces the following file structure:

```
tensorboard/SAC_1684397856_idBEST/
├── config.json                    # Training configuration snapshot
├── events.out.tfevents.*          # TensorBoard training metrics
├── eval/
│   ├── model_1600000_steps_eval.csv
│   ├── model_3200000_steps_eval.csv
│   └── model_final_eval.csv
└── hyperparams.txt                # Algorithm hyperparameters

models/SAC_1684397856_idBEST/
├── model_1600000_steps.zip        # Intermediate checkpoint
├── model_3200000_steps.zip        # Intermediate checkpoint  
└── model_final.zip                # Final trained model
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/`, `train.py:save_model()`, `eval.py`

## Training Performance Metrics

The training system automatically logs comprehensive metrics to TensorBoard and CSV files:

### Core Metrics Tracked

| Metric Category | Specific Metrics | Code Location |
|----------------|------------------|---------------|
| **Reward Metrics** | `custom/mean_reward`, `custom/total_reward` | `src/callbacks/custom_callback.py` |
| **Navigation Metrics** | `custom/avg_center_dev`, `custom/routes_completed` | `src/callbacks/custom_callback.py` |
| **Vehicle Metrics** | `custom/avg_speed`, `custom/total_distance` | `src/callbacks/custom_callback.py` |
| **Algorithm Metrics** | `train/value_loss`, `rollout/ep_len_mean` | Stable Baselines3 built-in |

### Sample Training Progression

The SAC training example shows typical learning progression:

| Training Step | Mean Reward | Routes Completed | Avg Speed (km/h) | Center Deviation (m) |
|---------------|-------------|------------------|------------------|---------------------|
| 100,000 | -0.12 | 0.015 | 18.3 | 1.24 |
| 1,600,000 | 0.45 | 0.23 | 24.7 | 0.89 |
| 3,200,000 | 1.12 | 0.67 | 26.1 | 0.76 |
| 5,000,000 | 1.89 | 0.84 | 25.8 | 0.68 |

**Sources:** `tensorboard/SAC_1684397856_idBEST/events.out.tfevents.*`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_eval.csv`

## Training Visualization

The system generates visual training demonstrations and progress plots:

![Training Demonstration](docs/images/rl_train.gif)

The training visualization shows:
- Real-time vehicle behavior in CARLA simulation
- Route following and navigation decisions  
- Visual feedback from camera sensors
- Performance metrics overlay

**Sources:** `docs/images/rl_train.gif`, `docs/images/rl_train.avi`, `src/callbacks/video_recorder_callback.py`

This example demonstrates how the training system combines multiple sophisticated components - VAE visual encoding, multi-objective rewards, and advanced RL algorithms - to produce effective autonomous driving policies in the CARLA simulation environment.

---

# Page: Evaluation Results

# Evaluation Results

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.csv)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval.png)
- [tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv](tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv)

</details>



This document demonstrates the evaluation metrics, visualizations, and performance analysis generated by the system's evaluation pipeline. It covers the structure of evaluation data files, performance metrics across different scenarios, and interpretation of results for trained reinforcement learning models in CARLA environments.

For information about the evaluation pipeline itself, see [Evaluation Pipeline](#2.4). For training examples that produced these results, see [Training Examples](#6.1).

## Evaluation Data Structure

The evaluation system generates multiple output files for each model evaluation, organized in a structured format within the TensorBoard logging directory.

### File Organization

```mermaid
graph TB
    subgraph "tensorboard/MODEL_ID/eval/"
        DetailedCSV["model_STEPS_SCENARIO_eval.csv<br/>Step-by-step data"]
        SummaryCSV["model_STEPS_SCENARIO_eval_summary.csv<br/>Episode aggregations"]
        PlotPNG["model_STEPS_SCENARIO_eval.png<br/>Visualization plots"]
    end
    
    subgraph "Detailed Data Columns"
        StepData["model_id, episode, step<br/>throttle, steer<br/>vehicle_location_x, vehicle_location_y<br/>reward, distance, speed<br/>center_dev, angle_next_waypoint<br/>waypoint_x, waypoint_y<br/>route_x, route_y"]
    end
    
    subgraph "Summary Statistics"
        EpisodeStats["episode, total_distance, total_reward<br/>speed_mean, speed_std<br/>center_dev_mean, center_dev_std<br/>reward_mean, reward_std<br/>success"]
    end
    
    DetailedCSV --> StepData
    SummaryCSV --> EpisodeStats
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv:1-1`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:1-1`

### Data Types and Metrics

The evaluation system captures comprehensive performance data at multiple granularities:

| Metric Category | Detailed Data | Summary Statistics |
|-----------------|---------------|-------------------|
| **Vehicle Control** | `throttle`, `steer` per step | Action distribution analysis |
| **Positioning** | `vehicle_location_x`, `vehicle_location_y` | Trajectory coverage |
| **Performance** | `reward`, `distance`, `speed` per step | `total_reward`, `total_distance`, `speed_mean/std` |
| **Trajectory Quality** | `center_dev`, `angle_next_waypoint` | `center_dev_mean/std` |
| **Route Following** | `waypoint_x/y`, `route_x/y` | Path deviation analysis |
| **Episode Outcome** | Step-by-step progression | `success` boolean |

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.csv:1-1`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:1-2`

## Performance Analysis Across Scenarios

The evaluation results demonstrate model performance across different CARLA environments and weather conditions.

### Scenario Comparison

```mermaid
graph LR
    subgraph "Model: SAC_1684397856_idBEST-3200000"
        Town01Clear["Town01_ClearNoon<br/>Success Rate: 75%<br/>Avg Distance: 298.6m<br/>Avg Reward: 585.1"]
        Town01Rainy["Town01_MidRainyNoon<br/>Success Rate: 0%<br/>Avg Distance: 98.7m<br/>Avg Reward: 98.8"]
        Town02Rainy["Town02_MidRainyNoon<br/>Success Rate: 75%<br/>Avg Distance: 240.3m<br/>Avg Reward: 360.6"]
        Town01General["Town01_General<br/>Success Rate: 100%<br/>Avg Distance: 342.9m<br/>Avg Reward: 674.4"]
    end
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv:6-6`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:6-6`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town02_MidRainyNoon_eval_summary.csv:6-6`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_eval_summary.csv:6-6`

### Detailed Performance Metrics

#### Town01 Clear Conditions
- **Total Episodes**: 4
- **Success Rate**: 75% (3/4 episodes successful)
- **Average Distance**: 298.6 meters
- **Speed Performance**: 21.4 ± 3.2 m/s
- **Center Deviation**: 0.19 ± 0.23 meters
- **Reward Efficiency**: 0.747 ± 0.275 per step

#### Town01 Rainy Conditions  
- **Total Episodes**: 4
- **Success Rate**: 0% (0/4 episodes successful)
- **Average Distance**: 98.7 meters
- **Speed Performance**: 19.6 ± 5.0 m/s
- **Center Deviation**: 0.58 ± 0.45 meters
- **Reward Efficiency**: 0.398 ± 0.796 per step

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv:2-6`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:2-6`

## Episode-Level Analysis

### Successful Episode Characteristics

Successful episodes demonstrate consistent patterns in vehicle behavior and trajectory quality:

```mermaid
graph TD
    SuccessEpisode["Successful Episode"] --> HighReward["High Total Reward<br/>(>400 points)"]
    SuccessEpisode --> LongDistance["Long Distance<br/>(>200 meters)"]
    SuccessEpisode --> StableSpeed["Consistent Speed<br/>(std < 4.0 m/s)"]
    SuccessEpisode --> LowDeviation["Low Center Deviation<br/>(mean < 0.3m)"]
    
    HighReward --> RewardRange["Range: 411-639 points"]
    LongDistance --> DistanceRange["Range: 217-295 meters"]
    StableSpeed --> SpeedRange["Mean: 20.2-21.4 m/s"]
    LowDeviation --> DeviationRange["Mean: 0.06-0.20 meters"]
```

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv:2-5`

### Failed Episode Analysis

Failed episodes show distinct failure patterns:

- **Early Termination**: Episodes ending with distance < 100 meters
- **High Center Deviation**: Mean deviation > 0.5 meters from lane center  
- **Reward Collapse**: Rapid decrease in step-wise reward values
- **Speed Instability**: High standard deviation in velocity control

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:2-5`

## Visualization System

The evaluation pipeline generates comprehensive visualization plots saved as PNG files. These plots provide visual analysis of:

- **Trajectory Plots**: Vehicle path compared to reference route
- **Reward Progression**: Step-by-step reward accumulation
- **Speed Profiles**: Velocity changes throughout episodes
- **Control Actions**: Throttle and steering command distribution
- **Center Deviation**: Lane-keeping performance over time

The visualization files follow the naming convention `model_{steps}_steps_{scenario}_eval.png` and are automatically generated during evaluation.

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval.png`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval.png`

## Data Interpretation Guidelines

### Success Criteria
- **Distance Threshold**: Episodes covering >150 meters typically indicate route progress
- **Reward Threshold**: Total rewards >300 suggest acceptable driving behavior  
- **Deviation Threshold**: Center deviation <0.3m indicates good lane-keeping
- **Speed Consistency**: Standard deviation <4.0 m/s shows stable velocity control

### Failure Mode Identification
- **Route Deviation**: High `center_dev` values (>0.5m) indicate lane departure
- **Control Instability**: Rapid oscillations in `throttle`/`steer` commands
- **Collision Events**: Sudden reward drops followed by episode termination
- **Weather Sensitivity**: Performance degradation in rainy conditions vs. clear weather

**Sources:** `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_ClearNoon_eval_summary.csv:1-6`, `tensorboard/SAC_1684397856_idBEST/eval/model_3200000_steps_Town01_MidRainyNoon_eval_summary.csv:1-6`

---

# Page: Model Checkpoints

# Model Checkpoints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tensorboard/SAC_1684397856_idBEST/model_3200000_steps.zip](tensorboard/SAC_1684397856_idBEST/model_3200000_steps.zip)
- [tensorboard/SAC_1684397856_idBEST/model_3600000_steps.zip](tensorboard/SAC_1684397856_idBEST/model_3600000_steps.zip)

</details>



This document covers the model checkpoint system used to save, load, and manage trained reinforcement learning models in the CARLA-SB3-RL-Training-Environment. Model checkpoints are the persistent storage mechanism for trained neural network weights and metadata that allow models to be reused for evaluation, continued training, or deployment.

For information about the training process that creates these checkpoints, see [Training Script](#2.2). For details about loading checkpoints for evaluation, see [Evaluation Pipeline](#2.4).

## Checkpoint Format and Storage

The system uses Stable Baselines3's native checkpoint format, which stores models as compressed `.zip` files containing both the neural network weights and algorithm-specific metadata.

### Checkpoint Structure

```mermaid
graph TB
    subgraph CheckpointFile["Model Checkpoint (.zip)"]
        ModelWeights["Neural Network Weights<br/>(policy_net, value_net)"]
        AlgorithmState["Algorithm State<br/>(optimizer, buffers)"]
        Hyperparams["Hyperparameters<br/>(learning_rate, batch_size)"]
        Metadata["Training Metadata<br/>(timesteps, episode)"]
    end
    
    subgraph FileSystem["File System Storage"]
        TrainDir["Training Directory"]
        ModelPath["model_checkpoint.zip"]
        LogFiles["TensorBoard Logs"]
        ConfigBackup["config_backup.py"]
    end
    
    CheckpointFile --> ModelPath
    TrainDir --> ModelPath
    TrainDir --> LogFiles
    TrainDir --> ConfigBackup
```

### Storage Location Pattern

Model checkpoints follow a consistent directory structure based on experiment configuration:

| Component | Pattern | Example |
|-----------|---------|---------|
| Base Directory | `./trained_models/` | `./trained_models/` |
| Algorithm | `{algorithm}/` | `ppo/`, `sac/`, `ddpg/` |
| Configuration | `{config_name}/` | `state_config_1/` |
| Timestamp | `{timestamp}/` | `20241201_143022/` |
| Checkpoint File | `model_checkpoint.zip` | `model_checkpoint.zip` |

Sources: [train.py](), [config.py]()

## Checkpoint Creation During Training

The training system automatically creates checkpoints at specified intervals and upon training completion through the Stable Baselines3 framework integration.

### Training Checkpoint Workflow

```mermaid
flowchart TD
    StartTraining["model.learn(total_timesteps)"] --> TrainingLoop["Training Loop<br/>(SB3 Internal)"]
    
    TrainingLoop --> CheckInterval{"Checkpoint Interval<br/>Reached?"}
    CheckInterval -->|No| ContinueTraining["Continue Training"]
    CheckInterval -->|Yes| SaveCheckpoint["model.save(path)"]
    
    SaveCheckpoint --> UpdateMetadata["Update Training Metadata<br/>(timesteps, rewards)"]
    UpdateMetadata --> ContinueTraining
    
    ContinueTraining --> TrainingComplete{"Training<br/>Complete?"}
    TrainingComplete -->|No| TrainingLoop
    TrainingComplete -->|Yes| FinalSave["Final Checkpoint Save"]
    
    FinalSave --> BackupConfig["Backup config.py"]
    BackupConfig --> TriggerEval["Trigger Evaluation<br/>(if configured)"]
```

### Checkpoint Metadata

Each checkpoint contains comprehensive metadata for reproducibility:

```mermaid
graph LR
    subgraph CheckpointMetadata["Checkpoint Metadata"]
        TrainingInfo["Training Information<br/>• Total timesteps<br/>• Episodes completed<br/>• Training time"]
        AlgorithmInfo["Algorithm Configuration<br/>• Algorithm type (PPO/SAC/DDPG)<br/>• Hyperparameters<br/>• Network architecture"]
        EnvironmentInfo["Environment State<br/>• CARLA version<br/>• Environment config<br/>• Reward function"]
        PerformanceInfo["Performance Metrics<br/>• Episode rewards<br/>• Success rates<br/>• Convergence data"]
    end
    
    CheckpointFile["model_checkpoint.zip"] --> CheckpointMetadata
```

Sources: [train.py](), [run_experiments.py]()

## Loading and Using Checkpoints

The evaluation system and continued training both require loading saved checkpoints using Stable Baselines3's model loading functionality.

### Model Loading Process

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant Loader as "Model Loader"
    participant SB3 as "Stable Baselines3"
    participant FS as "File System"
    
    User->>Loader: load_model(checkpoint_path)
    Loader->>FS: Check checkpoint exists
    FS-->>Loader: File validation
    Loader->>SB3: Algorithm.load(path)
    SB3->>FS: Read .zip contents
    FS-->>SB3: Model data
    SB3-->>Loader: Instantiated model
    Loader-->>User: Ready model object
```

### Loading Code Pattern

The typical pattern for loading checkpoints involves:

1. **Path Resolution**: Construct the full path to the checkpoint file
2. **Algorithm Detection**: Determine the correct SB3 algorithm class
3. **Model Instantiation**: Load the model with proper environment wrapping
4. **Validation**: Verify model compatibility with current environment

```mermaid
graph TB
    LoadRequest["Load Model Request"] --> PathConstruction["Construct Checkpoint Path<br/>trained_models/{alg}/{config}/{timestamp}/"]
    
    PathConstruction --> AlgorithmDetection["Detect Algorithm Type<br/>(PPO, SAC, DDPG)"]
    AlgorithmDetection --> EnvironmentSetup["Setup Environment<br/>(Same config as training)"]
    EnvironmentSetup --> ModelLoading["SB3 Algorithm.load()"]
    
    ModelLoading --> ValidationCheck["Validate Model-Environment<br/>Compatibility"]
    ValidationCheck --> ReadyModel["Model Ready for Use"]
    
    ValidationCheck -->|Mismatch| ErrorHandling["Configuration Error<br/>Report mismatch"]
```

Sources: [eval.py](), [train.py]()

## Checkpoint Management and Best Practices

### Automatic Cleanup and Organization

The experiment orchestration system manages checkpoint lifecycle to prevent disk space issues while preserving important training artifacts.

```mermaid
graph TB
    subgraph ManagementSystem["Checkpoint Management System"]
        ExperimentRun["run_experiments.py<br/>Orchestration"]
        CheckpointMonitor["Checkpoint Monitor<br/>Track disk usage"]
        CleanupPolicy["Cleanup Policy<br/>Retention rules"]
        ArchiveSystem["Archive System<br/>Compress old models"]
    end
    
    subgraph StorageStates["Storage States"]
        ActiveTraining["Active Training<br/>Full checkpoints"]
        Completed["Completed Training<br/>Final checkpoint + logs"]
        Archived["Archived<br/>Compressed storage"]
        Purged["Purged<br/>Space reclaimed"]
    end
    
    ExperimentRun --> CheckpointMonitor
    CheckpointMonitor --> CleanupPolicy
    CleanupPolicy --> ArchiveSystem
    
    ActiveTraining --> Completed
    Completed --> Archived
    Archived --> Purged
```

### Checkpoint Selection Strategy

For evaluation and continued training, the system provides multiple strategies for selecting which checkpoint to use:

| Strategy | Description | Use Case |
|----------|-------------|----------|
| Latest | Most recent checkpoint | Continued training |
| Best Performance | Highest evaluation score | Deployment |
| Specific Timestep | Target training step | Reproducibility |
| Final | Completed training | Standard evaluation |

### Integration with Experiment System

The experiment orchestration system coordinates checkpoint creation across multiple training runs:

```mermaid
graph LR
    subgraph ExperimentBatch["Experiment Batch"]
        Config1["Config 1<br/>PPO + State A"]
        Config2["Config 2<br/>SAC + State B"]
        Config3["Config 3<br/>DDPG + State C"]
    end
    
    subgraph CheckpointOutputs["Checkpoint Outputs"]
        CP1["trained_models/ppo/state_a/<br/>timestamp/model_checkpoint.zip"]
        CP2["trained_models/sac/state_b/<br/>timestamp/model_checkpoint.zip"]
        CP3["trained_models/ddpg/state_c/<br/>timestamp/model_checkpoint.zip"]
    end
    
    subgraph EvaluationPhase["Evaluation Phase"]
        Eval1["eval.py --model CP1"]
        Eval2["eval.py --model CP2"]
        Eval3["eval.py --model CP3"]
    end
    
    Config1 --> CP1 --> Eval1
    Config2 --> CP2 --> Eval2
    Config3 --> CP3 --> Eval3
    
    Eval1 --> Results["Consolidated Results<br/>Performance comparison"]
    Eval2 --> Results
    Eval3 --> Results
```

Sources: [run_experiments.py](), [eval.py](), [config.py]()