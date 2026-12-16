<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 4 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)
- [multi_agent/airsim/evaluate.py](multi_agent/airsim/evaluate.py)
- [multi_agent/airsim/evaluations.npz](multi_agent/airsim/evaluations.npz)

</details>



This document covers the training and evaluation pipeline for the multi-agent drone reinforcement learning system. It explains how models are trained using PPO algorithms, how trained policies are evaluated, and how results are stored and analyzed.

For detailed information about the underlying multi-agent environment implementation, see [Multi-Agent Environment](#3.1). For neural network architecture details, see [Neural Network Architectures](#3.2). For complete configuration options, see [Configuration](#5).

## Training Process Overview

The training system uses Proximal Policy Optimization (PPO) from Stable Baselines3 to train multiple drones simultaneously in a shared AirSim environment. The training process is configured through parameters in `config.yml` and integrates with the PettingZoo multi-agent interface.

### Training Configuration

Training behavior is controlled by key configuration parameters:

| Parameter | Purpose | Values |
|-----------|---------|---------|
| `train_mode` | Input sensor type for training | `"depth"`, `"single_rgb"`, `"multi_rgb"` |
| `num_drones` | Number of drones in swarm | Integer (e.g., 5) |

**Sources:** [multi_agent/airsim/config.yml:1-6]()

### Training Data Flow

```mermaid
flowchart TD
    CONFIG["config.yml<br/>train_mode, num_drones"] --> ENV_INIT["Environment Initialization"]
    ENV_INIT --> PETTING_ZOO["petting_zoo()<br/>Multi-Agent Wrapper"]
    PETTING_ZOO --> PPO_TRAIN["PPO Training Loop"]
    
    PPO_TRAIN --> OBS["Get Observations<br/>RGB/Depth Images"]
    OBS --> POLICY["PPO Policy Network<br/>Action Prediction"]
    POLICY --> ACTIONS["Execute Actions<br/>on Multiple Drones"]
    ACTIONS --> REWARDS["Collect Rewards<br/>and Done States"]
    REWARDS --> UPDATE["Policy Update<br/>via PPO Algorithm"]
    
    UPDATE --> COMPLETE{"Training Complete?"}
    COMPLETE -->|No| OBS
    COMPLETE -->|Yes| SAVE["Save Model<br/>saved_policy/best_model"]
```

**Sources:** [multi_agent/airsim/config.yml:1-6](), [multi_agent/airsim/evaluate.py:22-27]()

## Evaluation Process

The evaluation system loads trained models and tests their performance in the AirSim environment. The `evaluate.py` script handles model loading, environment setup, and performance assessment.

### Evaluation Script Components

The evaluation process involves several key steps implemented in `evaluate.py`:

```mermaid
graph TD
    LOAD_CONFIG["Load config.yml<br/>test_mode, num_drones"] --> IMAGE_SHAPE["Determine Image Shape<br/>(84,84,1) or (84,84,3)"]
    IMAGE_SHAPE --> CREATE_ENV["Create petting_zoo Environment<br/>with test configuration"]
    CREATE_ENV --> LOAD_MODEL["PPO.load()<br/>saved_policy/best_model"]
    
    LOAD_MODEL --> RESET_ENV["env.reset()<br/>Initialize Episode"]
    RESET_ENV --> EVAL_LOOP["Evaluation Loop<br/>1000 steps"]
    
    EVAL_LOOP --> PREDICT["model.predict()<br/>deterministic=True"]
    PREDICT --> STEP["env.step()<br/>Execute Actions"]
    STEP --> CHECK_DONE["Check terminated<br/>or truncated"]
    
    CHECK_DONE -->|Episode Continues| PREDICT
    CHECK_DONE -->|Episode Complete| PRINT_REWARD["Print Episode Reward"]
    PRINT_REWARD --> RESET_ENV
```

**Sources:** [multi_agent/airsim/evaluate.py:15-42]()

### Model Loading and Environment Setup

The evaluation script performs specific initialization steps:

1. **Configuration Loading**: Reads test parameters from `config.yml` [multi_agent/airsim/evaluate.py:16-17]()
2. **Image Shape Determination**: Sets input dimensions based on sensor mode [multi_agent/airsim/evaluate.py:20]()
3. **Environment Creation**: Instantiates multi-agent environment with test configuration [multi_agent/airsim/evaluate.py:22-27]()
4. **Model Loading**: Loads trained PPO policy from saved checkpoint [multi_agent/airsim/evaluate.py:29]()

### Evaluation Loop

The core evaluation logic runs deterministic policy evaluation:

- **Step Limit**: Evaluates for 1000 environment steps [multi_agent/airsim/evaluate.py:35]()
- **Deterministic Actions**: Uses `deterministic=True` for consistent policy behavior [multi_agent/airsim/evaluate.py:36]()
- **Episode Management**: Automatically resets environment when episodes complete [multi_agent/airsim/evaluate.py:39-42]()

**Sources:** [multi_agent/airsim/evaluate.py:35-42]()

## Results Storage System

Training and evaluation results are stored in structured formats for analysis and visualization.

### Evaluation Results Format

The system saves evaluation data in `evaluations.npz`, a compressed NumPy archive containing:

| Array Name | Shape | Content |
|------------|--------|---------|
| `timesteps` | `(39,)` | Training timestep checkpoints |
| `results` | `(39, 30)` | Episode rewards for each evaluation |
| `ep_lengths` | `(39, 30)` | Episode lengths for each evaluation |

**Sources:** [multi_agent/airsim/evaluations.npz]()

### Training Checkpoint System

```mermaid
graph LR
    TRAINING["PPO Training Process"] --> CALLBACKS["EvalCallback<br/>Periodic Evaluation"]
    CALLBACKS --> BEST_MODEL["saved_policy/<br/>best_model"]
    
    CALLBACKS --> EVAL_DATA["evaluations.npz<br/>Performance Metrics"]
    EVAL_DATA --> TIMESTEPS["timesteps array<br/>Training checkpoints"]
    EVAL_DATA --> RESULTS["results array<br/>Episode rewards"]
    EVAL_DATA --> LENGTHS["ep_lengths array<br/>Episode durations"]
```

**Sources:** [multi_agent/airsim/evaluate.py:7-8](), [multi_agent/airsim/evaluations.npz]()

## Configuration-Driven Training

The training system adapts its behavior based on configuration parameters, enabling different training scenarios without code changes.

### Mode-Specific Training

Different `train_mode` values configure the observation space:

```mermaid
graph TD
    CONFIG_MODE["config.yml<br/>train_mode"] --> DEPTH_CHECK{"train_mode == 'depth'?"}
    
    DEPTH_CHECK -->|Yes| DEPTH_SHAPE["image_shape = (84,84,1)<br/>Single channel depth"]
    DEPTH_CHECK -->|No| RGB_SHAPE["image_shape = (84,84,3)<br/>RGB color images"]
    
    DEPTH_SHAPE --> ENV_CREATE["Environment Creation<br/>with configured input"]
    RGB_SHAPE --> ENV_CREATE
    
    ENV_CREATE --> NETWORK_CONFIG["Neural Network<br/>Input Layer Configuration"]
```

**Sources:** [multi_agent/airsim/config.yml:2](), [multi_agent/airsim/evaluate.py:20]()

### Multi-Drone Scaling

The `num_drones` parameter controls swarm size:

- **Environment Setup**: Creates specified number of drone agents [multi_agent/airsim/config.yml:6]()
- **Action Space**: Scales to accommodate multiple drone actions simultaneously
- **Observation Space**: Provides individual observations for each drone agent

**Sources:** [multi_agent/airsim/config.yml:6](), [multi_agent/airsim/evaluate.py:26]()

---

