<!-- source: DeepWiki mcp.deepwiki.com · repo StanfordVL/GibsonEnv · page 5 Training and Learning · fetched 2026-11-13 -->

# Training and Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train/enjoy_husky_navigate_ppo2.py](examples/train/enjoy_husky_navigate_ppo2.py)
- [examples/train/train_husky_navigate_ppo2.py](examples/train/train_husky_navigate_ppo2.py)
- [gibson/assets/models/glass.xml](gibson/assets/models/glass.xml)
- [gibson/utils/.gitignore](gibson/utils/.gitignore)
- [gibson/utils/fuse_policy2.py](gibson/utils/fuse_policy2.py)
- [gibson/utils/ppo2.py](gibson/utils/ppo2.py)

</details>



This document covers the reinforcement learning capabilities and training systems in GibsonEnv. The training framework is built around Proximal Policy Optimization (PPO) algorithms and supports multiple policy network architectures for different sensor modalities and robot types. For environment configuration details, see [Environment Configuration](#5.2). For PPO implementation specifics, see [PPO Training Systems](#5.1).

## PPO2 Training Framework

GibsonEnv implements a complete PPO2 training system based on OpenAI Baselines, adapted for multi-modal robotic navigation tasks. The training framework supports both RGB vision-based and sensor-based learning through different policy architectures.

### Core Training Components

```mermaid
graph TB
    subgraph "Training Script Layer"
        TrainScript["train_husky_navigate_ppo2.py"]
        EnjoyScript["enjoy_husky_navigate_ppo2.py"]
    end
    
    subgraph "PPO2 Algorithm Core"
        PPO2Module["ppo2.py"]
        ModelClass["Model"]
        RunnerClass["Runner"] 
        LearnFunction["learn()"]
        EnjoyFunction["enjoy()"]
    end
    
    subgraph "Policy Networks"
        PolicyModule["fuse_policy2.py"]
        MlpPolicy["MlpPolicy"]
        CnnPolicy2["CnnPolicy2"]
        FusePolicy["FusePolicy"]
    end
    
    subgraph "Environment Integration"
        HuskyEnv["HuskyNavigateEnv"]
        Monitor["Monitor"]
        ConfigYAML["YAML Configs"]
    end
    
    TrainScript --> LearnFunction
    EnjoyScript --> EnjoyFunction
    LearnFunction --> ModelClass
    LearnFunction --> RunnerClass
    ModelClass --> MlpPolicy
    ModelClass --> CnnPolicy2
    ModelClass --> FusePolicy
    RunnerClass --> HuskyEnv
    RunnerClass --> Monitor
    TrainScript --> ConfigYAML
    
    style PPO2Module fill:#f9f,stroke:#333,stroke-width:2px
    style PolicyModule fill:#bbf,stroke:#333,stroke-width:2px
```

**Training Architecture Overview**

Sources: [examples/train/train_husky_navigate_ppo2.py:1-113](), [gibson/utils/ppo2.py:1-364](), [gibson/utils/fuse_policy2.py:1-301]()

The `Model` class in [gibson/utils/ppo2.py:13-86]() implements the core PPO2 algorithm with policy and value function loss computation. The `Runner` class [gibson/utils/ppo2.py:87-179]() handles environment interaction and data collection for training batches.

### Training Data Flow

```mermaid
flowchart TD
    subgraph "Environment"
        EnvReset["env.reset()"]
        EnvStep["env.step(actions)"] 
        ObsSpace["observation_space"]
        SensorSpace["sensor_space"]
    end
    
    subgraph "Runner Data Collection"
        RunnerRun["Runner.run()"]
        ObsBuffer["mb_obs"]
        RewardBuffer["mb_rewards"]
        ActionBuffer["mb_actions"]
        ValueBuffer["mb_values"]
    end
    
    subgraph "Policy Network"
        PolicyStep["policy.step()"]
        PolicyValue["policy.value()"]
        ActionSample["action_sampling"]
        ValueEstimate["value_estimation"]
    end
    
    subgraph "PPO2 Training"
        AdvantageCalc["advantage_calculation"]
        LossCompute["loss_computation"]
        GradientUpdate["gradient_update"]
        ModelSave["model.save()"]
    end
    
    EnvReset --> RunnerRun
    EnvStep --> RunnerRun
    RunnerRun --> PolicyStep
    PolicyStep --> ActionSample
    PolicyStep --> ValueEstimate
    ActionSample --> EnvStep
    RunnerRun --> ObsBuffer
    RunnerRun --> RewardBuffer
    RunnerRun --> ActionBuffer
    RunnerRun --> ValueBuffer
    ObsBuffer --> AdvantageCalc
    RewardBuffer --> AdvantageCalc
    ValueBuffer --> AdvantageCalc
    AdvantageCalc --> LossCompute
    LossCompute --> GradientUpdate
    GradientUpdate --> ModelSave
```

**PPO2 Training Data Flow**

Sources: [gibson/utils/ppo2.py:114-179](), [gibson/utils/ppo2.py:195-299]()

The training loop collects experience through `Runner.run()` [gibson/utils/ppo2.py:114-179](), computes advantages using Generalized Advantage Estimation, and updates the policy using clipped surrogate loss [gibson/utils/ppo2.py:36-42]().

## Policy Network Architectures

GibsonEnv supports multiple policy architectures optimized for different input modalities and robot control tasks.

### Policy Network Types

| Policy Class | Input Modality | Architecture | Use Case |
|--------------|----------------|--------------|----------|
| `MlpPolicy` | Sensor data | 2-layer MLP (64 units) | Non-visual navigation |
| `CnnPolicy2` | RGB + Depth | CNN + MLP | Visual navigation |
| `FusePolicy` | RGB + Sensor | Dual-stream fusion | Multi-modal learning |

Sources: [gibson/utils/fuse_policy2.py:143-192](), [gibson/utils/fuse_policy2.py:247-300](), [gibson/utils/fuse_policy2.py:11-76]()

### Policy Network Implementation

```mermaid
graph TB
    subgraph "MlpPolicy Architecture"
        SensorInput["sensor_input"]
        FC1["fc('pi_fc1', 64)"]
        FC2["fc('pi_fc2', 64)"] 
        PolicyHead["fc('pi', actdim)"]
        ValueHead["fc('vf', 1)"]
    end
    
    subgraph "CnnPolicy2 Architecture"
        RGBDepthInput["rgb_depth_input"]
        Conv1["conv('c1', 32, 8x8, stride=4)"]
        Conv2["conv('c2', 64, 4x4, stride=2)"]
        ConvToFC["conv_to_fc()"]
        FCPI["fc('pi_fc1', 64)"]
        FCVF["fc('vf_fc1', 64)"]
        PolicyOut["policy_output"]
        ValueOut["value_output"]
    end
    
    SensorInput --> FC1
    FC1 --> FC2
    FC2 --> PolicyHead
    FC2 --> ValueHead
    
    RGBDepthInput --> Conv1
    Conv1 --> Conv2
    Conv2 --> ConvToFC
    ConvToFC --> FCPI
    ConvToFC --> FCVF
    FCPI --> PolicyOut
    FCVF --> ValueOut
    
    style SensorInput fill:#ffe,stroke:#333,stroke-width:2px
    style RGBDepthInput fill:#ffe,stroke:#333,stroke-width:2px
```

**Policy Network Architectures**

Sources: [gibson/utils/fuse_policy2.py:156-162](), [gibson/utils/fuse_policy2.py:261-270]()

The `MlpPolicy` uses a simple 2-layer fully connected network for sensor-based control [gibson/utils/fuse_policy2.py:157-162](). The `CnnPolicy2` processes visual input through convolutional layers before fully connected layers [gibson/utils/fuse_policy2.py:262-270]().

## Training Configuration and Usage

### Training Script Parameters

The training scripts support flexible configuration through command-line arguments and YAML configuration files.

```mermaid
graph LR
    subgraph "Training Parameters"
        Mode["--mode (RGB/SENSOR)"]
        GPU["--gpu_idx"]
        Config["config_file"]
        Reload["--reload_name"]
    end
    
    subgraph "PPO2 Hyperparameters"
        Steps["nsteps=3000"]
        Minibatch["nminibatches=4"]
        Lambda["lam=0.95"]
        Gamma["gamma=0.99"]
        LR["lr=2e-4"]
        Clip["cliprange=0.2"]
    end
    
    subgraph "Environment Setup"
        EnvClass["HuskyNavigateEnv"]
        ConfigYAML["husky_navigate_rgb_train.yaml"]
        MonitorWrap["Monitor wrapper"]
    end
    
    Mode --> Config
    Config --> ConfigYAML
    GPU --> EnvClass
    ConfigYAML --> EnvClass
    EnvClass --> MonitorWrap
    Steps --> MonitorWrap
    Minibatch --> MonitorWrap
```

**Training Configuration Flow**

Sources: [examples/train/train_husky_navigate_ppo2.py:46-71](), [examples/train/train_husky_navigate_ppo2.py:101-112]()

Training mode selection determines policy architecture: `--mode SENSOR` uses `MlpPolicy` [examples/train/train_husky_navigate_ppo2.py:61](), while `--mode RGB` uses `CnnPolicy2` for visual input [examples/train/train_husky_navigate_ppo2.py:61]().

### Model Persistence

The training system includes automatic model saving and loading capabilities for experiment continuity.

**Model Save/Load Mechanism:**
- Models saved periodically during training [gibson/utils/ppo2.py:291-298]()
- Checkpoints stored in timestep-named files [gibson/utils/ppo2.py:295]()
- Model loading for evaluation or continued training [gibson/utils/ppo2.py:229-230]()

Sources: [gibson/utils/ppo2.py:66-84](), [gibson/utils/ppo2.py:291-298]()

## Distributed Training Support

GibsonEnv supports distributed training using MPI for parallel environment rollouts and gradient aggregation.

### MPI Integration

```mermaid
graph TB
    subgraph "MPI Process Management"
        MPIInit["MPI.COMM_WORLD"]
        RankGet["Get_rank()"]
        SeedSet["workerseed = seed + 10000 * rank"]
    end
    
    subgraph "Distributed Environment"
        Worker0["Rank 0: Logger + Training"]
        Worker1["Rank 1: Environment"]
        WorkerN["Rank N: Environment"]
    end
    
    subgraph "Training Coordination"
        Logger["logger.configure()"]
        EnvSeed["env.seed(workerseed)"]
        PPOLearn["ppo2.learn()"]
    end
    
    MPIInit --> RankGet
    RankGet --> SeedSet
    SeedSet --> Worker0
    SeedSet --> Worker1  
    SeedSet --> WorkerN
    Worker0 --> Logger
    Worker0 --> PPOLearn
    Worker1 --> EnvSeed
    WorkerN --> EnvSeed
```

**MPI-based Distributed Training**

Sources: [examples/train/train_husky_navigate_ppo2.py:28-42](), [examples/train/train_husky_navigate_ppo2.py:8]()

Each MPI rank runs its own environment instance with unique seeding [examples/train/train_husky_navigate_ppo2.py:41-42](). Rank 0 handles logging while other ranks contribute environment experience [examples/train/train_husky_navigate_ppo2.py:37-40]().

## Example Training Workflow

### Basic Training Command

```bash
# RGB-based visual navigation training
python train_husky_navigate_ppo2.py --mode RGB --gpu_idx 0

# Sensor-based navigation training  
python train_husky_navigate_ppo2.py --mode SENSOR --gpu_idx 0

# Resume training from checkpoint
python train_husky_navigate_ppo2.py --reload_name ./models/12345
```

### Evaluation Workflow

```bash
# Evaluate trained model
python enjoy_husky_navigate_ppo2.py --reload_name ./models/12345 --mode RGB
```

The evaluation script uses the same policy architecture but runs `ppo2.enjoy()` instead of `ppo2.learn()` [examples/train/enjoy_husky_navigate_ppo2.py:58-65]() for policy rollouts without training updates.

Sources: [examples/train/train_husky_navigate_ppo2.py:97-112](), [examples/train/enjoy_husky_navigate_ppo2.py:94-106]()

---

