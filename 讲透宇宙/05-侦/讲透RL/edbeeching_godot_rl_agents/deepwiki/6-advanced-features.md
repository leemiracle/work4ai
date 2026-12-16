<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 6 Advanced Features · fetched 2026-12-07 -->

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/IMITATION_LEARNING.md](docs/IMITATION_LEARNING.md)
- [docs/TRAINING_MULTIPLE_POLICIES.md](docs/TRAINING_MULTIPLE_POLICIES.md)
- [examples/sb3_imitation.py](examples/sb3_imitation.py)
- [godot_rl/wrappers/sbg_single_obs_wrapper.py](godot_rl/wrappers/sbg_single_obs_wrapper.py)

</details>



## Purpose and Scope

This document covers specialized training techniques and advanced system capabilities that extend beyond basic reinforcement learning workflows. These features enable learning from demonstrations, multi-agent coordination, automated hyperparameter optimization, and production deployment through model export.

For basic RL framework training workflows, see [Training with RL Frameworks](#5). For custom environment creation, see [Creating Custom Environments](#4). For core communication architecture, see [Core Architecture](#2).

## Overview

The Godot RL Agents system provides four categories of advanced features:

1. **Imitation Learning** ([6.1](#6.1)) - Train agents from expert demonstrations using Behavioral Cloning (BC) and Generative Adversarial Imitation Learning (GAIL)
2. **Multi-Agent/Multi-Policy Training** ([6.2](#6.2)) - Coordinate multiple agents with different policies and observation/action spaces
3. **Hyperparameter Tuning** ([6.3](#6.3)) - Automated hyperparameter search using Optuna integration
4. **ONNX Export** ([6.4](#6.4)) - Deploy trained models for local inference within Godot without Python dependencies

These features leverage the core `GodotEnv` communication layer while adding specialized wrapper classes, training scripts, and export utilities.

Sources: [examples/sb3_imitation.py](), [docs/IMITATION_LEARNING.md](), [docs/TRAINING_MULTIPLE_POLICIES.md]()

## Advanced Features Architecture

```mermaid
graph TB
    subgraph "Core Communication Layer"
        GodotEnv["GodotEnv<br/>godot_rl/core/godot_env.py"]
        ActionProcessor["ActionSpaceProcessor<br/>godot_rl/core/godot_env.py"]
    end
    
    subgraph "Standard Framework Wrappers"
        SB3Wrapper["StableBaselinesGodotEnv<br/>stable_baselines_wrapper.py"]
        RayWrapper["RayVectorGodotEnv<br/>ray_wrapper.py"]
        SFWrapper["SampleFactoryEnvWrapper<br/>sample_factory_wrapper.py"]
        CleanRLWrapper["CleanRLGodotEnv<br/>clean_rl_wrapper.py"]
    end
    
    subgraph "Advanced Feature Extensions"
        subgraph "Imitation Learning"
            SBGSingleObs["SBGSingleObsEnv<br/>sbg_single_obs_wrapper.py<br/>Wraps StableBaselinesGodotEnv"]
            ImitationLib["imitation library<br/>BC, GAIL, DAgger"]
            SB3Imitation["sb3_imitation.py<br/>Training Script"]
        end
        
        subgraph "Multi-Agent/Multi-Policy"
            PZWrapper["PettingZooWrapper<br/>petting_zoo_wrapper.py<br/>Multi-agent API"]
            RLLibMulti["rllib_example.py<br/>env_is_multiagent flag"]
            RLLibConfig["rllib_config.yaml<br/>Policy mapping config"]
        end
        
        subgraph "Hyperparameter Tuning"
            OptunaHP["HP Tuning Script<br/>hp_tuning_example.py"]
            OptunaLib["Optuna library<br/>Trial pruning"]
        end
        
        subgraph "Model Export"
            ONNXExport["stable_baselines_export.py<br/>export_model_as_onnx()"]
            ONNXVerify["verify_onnx_export()<br/>Correctness validation"]
        end
    end
    
    subgraph "Godot Engine Side"
        DemoRecorder["AIController Demo Recorder<br/>Record Expert Demos mode"]
        PolicyName["AIController.policy_name<br/>Multi-policy assignment"]
        SyncONNX["Sync Node ONNX Inference<br/>onnx_model_path property"]
    end
    
    GodotEnv --> SB3Wrapper
    GodotEnv --> RayWrapper
    GodotEnv --> SFWrapper
    GodotEnv --> CleanRLWrapper
    
    SB3Wrapper --> SBGSingleObs
    SBGSingleObs --> ImitationLib
    ImitationLib --> SB3Imitation
    
    RayWrapper --> PZWrapper
    PZWrapper --> RLLibMulti
    RLLibConfig --> RLLibMulti
    
    SB3Wrapper --> OptunaHP
    OptunaLib --> OptunaHP
    
    SB3Wrapper --> ONNXExport
    CleanRLWrapper --> ONNXExport
    ONNXExport --> ONNXVerify
    ONNXVerify --> SyncONNX
    
    DemoRecorder -.->|demo.json files| SB3Imitation
    PolicyName -.->|Configures| RLLibMulti
    
    style GodotEnv fill:#f9f9f9,stroke:#333,stroke-width:3px
    style SBGSingleObs fill:#ffe6e6,stroke:#333,stroke-width:2px
    style PZWrapper fill:#ffe6e6,stroke:#333,stroke-width:2px
    style ONNXExport fill:#e6ffe6,stroke:#333,stroke-width:2px
    style OptunaHP fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Architecture Diagram: Advanced Features Integration**

This diagram illustrates how advanced features build upon the core framework wrappers. Each feature category introduces specialized components:

- **Imitation Learning**: Uses `SBGSingleObsEnv` wrapper [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34]() to adapt multi-observation dictionary spaces to single observation spaces required by the `imitation` library
- **Multi-Agent/Multi-Policy**: Leverages `PettingZooWrapper` for multi-agent API and RLlib's policy mapping configuration via `rllib_config.yaml`
- **Hyperparameter Tuning**: Integrates Optuna with Stable Baselines 3 training loops for automated parameter search
- **ONNX Export**: Converts trained models using `stable_baselines_export.py` for deployment to Godot's ONNX inference mode

Sources: [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34](), [examples/sb3_imitation.py:1-249](), [docs/TRAINING_MULTIPLE_POLICIES.md:1-60]()

## Imitation Learning Pipeline

```mermaid
sequenceDiagram
    participant User as "User<br/>(Demo Recording)"
    participant Godot as "Godot AIController<br/>Record Expert Demos Mode"
    participant DemoFile as "demo.json<br/>Trajectory File"
    participant Script as "sb3_imitation.py<br/>Training Script"
    participant SBGWrapper as "SBGSingleObsEnv<br/>Wrapper"
    participant ImitLib as "imitation library<br/>BC/GAIL Trainers"
    participant Policy as "PPO Policy<br/>learner.policy"
    participant Export as "stable_baselines_export.py<br/>ONNX Export"
    
    Note over User,Godot: Phase 1: Demo Recording
    User->>Godot: Play game with keyboard input
    Godot->>Godot: set_action(null) called<br/>Uses Input.is_action_pressed()
    Godot->>Godot: get_action() returns current action
    Godot->>DemoFile: Save obs/action pairs<br/>JSON format
    
    Note over Script,Export: Phase 2: Training Setup
    Script->>DemoFile: Load trajectories
    DemoFile-->>Script: List of Trajectory objects<br/>obs, acts, terminal flag
    Script->>SBGWrapper: Create env wrapper<br/>obs_key="obs"
    SBGWrapper->>SBGWrapper: observation_space property<br/>Returns single obs space
    Script->>Policy: Initialize PPO policy<br/>MlpPolicy
    
    Note over Script,Policy: Phase 3: Behavioral Cloning (Optional)
    Script->>ImitLib: bc.BC(demonstrations=trajectories)
    ImitLib->>Policy: train(n_epochs=bc_epochs)
    Policy-->>ImitLib: Pre-trained policy weights
    
    Note over Script,Policy: Phase 4: GAIL Training (Optional)
    Script->>ImitLib: GAIL(demonstrations, gen_algo=learner)
    loop GAIL Training Loop
        ImitLib->>SBGWrapper: Collect rollouts
        SBGWrapper-->>ImitLib: obs, rewards, dones
        ImitLib->>Policy: Update discriminator & generator
    end
    
    Note over Script,Policy: Phase 5: RL Fine-tuning (Optional)
    Script->>Policy: learner.learn(rl_timesteps)
    Policy->>SBGWrapper: Interact with environment
    SBGWrapper-->>Policy: Standard PPO training
    
    Note over Script,Export: Phase 6: Export
    Script->>Export: export_model_as_onnx(learner, path)
    Export-->>Script: model.onnx file
```

**Imitation Learning Training Pipeline**

The imitation learning workflow consists of six phases:

1. **Demo Recording**: AIController configured with `Control Mode = "Record Expert Demos"` records human gameplay. When `set_action()` is called with `null`, it reads keyboard input via `Input.is_action_pressed()`. The `get_action()` method returns the current action state for recording [docs/IMITATION_LEARNING.md:89-111]()

2. **Training Setup**: `sb3_imitation.py` loads trajectories from JSON files and wraps the environment with `SBGSingleObsEnv`, which extracts a single observation key from the dictionary space [godot_rl/wrappers/sbg_single_obs_wrapper.py:32-33]()

3. **Behavioral Cloning**: Optional pre-training phase where the policy learns to directly mimic expert actions using `bc.BC()` [examples/sb3_imitation.py:185-197]()

4. **GAIL Training**: Optional adversarial training where a discriminator distinguishes expert from policy trajectories, rewarding the policy for expert-like behavior [examples/sb3_imitation.py:199-218]()

5. **RL Fine-tuning**: Optional standard RL training after imitation learning to further optimize the policy [examples/sb3_imitation.py:220-222]()

6. **Export**: Final model exported to ONNX format for deployment [examples/sb3_imitation.py:106-112]()

Sources: [examples/sb3_imitation.py:1-249](), [docs/IMITATION_LEARNING.md:19-255](), [godot_rl/wrappers/sbg_single_obs_wrapper.py:12-34]()

## Multi-Agent Training Modes

The system supports two distinct multi-agent training paradigms with different episode management behaviors:

### Vectorized Single-Policy Mode (`env_is_multiagent: false`)

| Aspect | Behavior |
|--------|----------|
| Episode Management | Independent per agent |
| Action Delivery | Continuous, even after agent-specific `done=true` |
| Reset Handling | Automatic in Godot (must implement reset logic in `AIController`) |
| Policy Assignment | Single shared policy for all agents |
| Framework Support | Stable Baselines 3, Sample Factory, CleanRL |
| Use Case | Homogeneous agents with identical obs/action spaces |

### Multi-Policy Mode (`env_is_multiagent: true`)

| Aspect | Behavior |
|--------|----------|
| Episode Management | Synchronized across all agents |
| Action Delivery | Zero actions sent to agents with `done=true` until all done |
| Reset Handling | Global reset signal when all agents reach `done=true` |
| Policy Assignment | Different policies per agent via `AIController.policy_name` |
| Framework Support | RLlib (via PettingZoo wrapper) |
| Use Case | Heterogeneous agents with different obs/action spaces |

**Critical Difference**: In multi-policy mode, agents that finish early receive zero-valued actions until the episode completes for all agents. This can cause inactive behavior if zero actions have specific effects in the environment [docs/TRAINING_MULTIPLE_POLICIES.md:29-36]().

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:1-60]()

## Multi-Policy Configuration Flow

```mermaid
graph LR
    subgraph "Godot Configuration"
        AI1["AIController1<br/>policy_name: 'seeker'<br/>obs: Box(5)<br/>action: Discrete(4)"]
        AI2["AIController2<br/>policy_name: 'seeker'<br/>obs: Box(5)<br/>action: Discrete(4)"]
        AI3["AIController3<br/>policy_name: 'hider'<br/>obs: Box(8)<br/>action: Continuous(2)"]
        
        Sync["Sync Node<br/>Aggregates all AIControllers"]
        
        AI1 --> Sync
        AI2 --> Sync
        AI3 --> Sync
    end
    
    subgraph "Python Configuration"
        Config["rllib_config.yaml<br/>env_is_multiagent: true"]
        RLLibScript["rllib_example.py<br/>--config_file rllib_config.yaml"]
        
        Config --> RLLibScript
    end
    
    subgraph "RLlib Policy Mapping"
        RayWrapper["RayVectorGodotEnv<br/>ray_wrapper.py"]
        PZWrapper["PettingZooWrapper<br/>petting_zoo_wrapper.py"]
        
        PolicySeeker["Policy: 'seeker'<br/>observation_space: Box(5)<br/>action_space: Discrete(4)<br/>Used by: agent_0, agent_1"]
        PolicyHider["Policy: 'hider'<br/>observation_space: Box(8)<br/>action_space: Continuous(2)<br/>Used by: agent_2"]
        
        RLLibScript --> RayWrapper
        RayWrapper --> PZWrapper
        
        PZWrapper --> PolicySeeker
        PZWrapper --> PolicyHider
    end
    
    Sync <-.->|"TCP Socket<br/>JSON protocol"| RayWrapper
    
    PolicySeeker -.->|"Actions for seeker agents"| AI1
    PolicySeeker -.->|"Actions for seeker agents"| AI2
    PolicyHider -.->|"Actions for hider agent"| AI3
    
    style Config fill:#fff5e6,stroke:#333,stroke-width:2px
    style PZWrapper fill:#ffe6e6,stroke:#333,stroke-width:2px
    style Sync fill:#e6f3ff,stroke:#333,stroke-width:2px
```

**Multi-Policy Configuration and Mapping**

The multi-policy training flow involves three configuration points:

1. **Godot AIController Setup**: Each `AIController` node has a `policy_name` property that determines which policy it uses. All agents with the same `policy_name` must have identical observation and action spaces [docs/TRAINING_MULTIPLE_POLICIES.md:39-47]()

2. **Python Configuration**: The `rllib_config.yaml` file sets `env_is_multiagent: true` to enable multi-policy mode [docs/TRAINING_MULTIPLE_POLICIES.md:21]()

3. **RLlib Policy Mapping**: The `PettingZooWrapper` automatically creates separate policies for each unique `policy_name` found in the environment. RLlib maintains distinct neural network weights and training statistics for each policy

**Important Constraint**: All AIControllers with the same `policy_name` must define identical observation and action spaces. Mismatches will cause runtime errors during training [docs/TRAINING_MULTIPLE_POLICIES.md:46-47]().

Sources: [docs/TRAINING_MULTIPLE_POLICIES.md:29-47]()

## SBGSingleObsEnv Wrapper

The `SBGSingleObsEnv` class provides compatibility between Godot environments with dictionary observation spaces and the `imitation` library, which expects single observation spaces:

```mermaid
graph TB
    subgraph "Standard Stable Baselines Wrapper"
        SBWrapper["StableBaselinesGodotEnv<br/>observation_space: Dict"]
        DictObs["Observation Dict<br/>{<br/>'obs': Box(10),<br/>'sensor_2d': Box(84,84,3)<br/>}"]
        
        SBWrapper --> DictObs
    end
    
    subgraph "Single Obs Wrapper"
        SBGSingle["SBGSingleObsEnv<br/>obs_key parameter"]
        ExtractLogic["Extract Logic<br/>obs[self.obs_key]"]
        SingleObs["Single Observation<br/>Box(10)<br/>(Only 'obs' key)"]
        TerminalObs["Terminal Observation Handling<br/>info['terminal_observation']"]
        
        SBGSingle --> ExtractLogic
        ExtractLogic --> SingleObs
        ExtractLogic --> TerminalObs
    end
    
    subgraph "Imitation Library"
        BCTrainer["bc.BC()<br/>Behavioral Cloning"]
        GAILTrainer["GAIL()<br/>Generative Adversarial IL"]
        ReqSingleSpace["Requires:<br/>Single observation space"]
        
        BCTrainer --> ReqSingleSpace
        GAILTrainer --> ReqSingleSpace
    end
    
    DictObs --> SBGSingle
    SingleObs --> BCTrainer
    SingleObs --> GAILTrainer
    TerminalObs -.->|"Required by<br/>imitation library"| BCTrainer
    TerminalObs -.->|"Required by<br/>imitation library"| GAILTrainer
    
    style SBGSingle fill:#ffe6e6,stroke:#333,stroke-width:2px
    style ReqSingleSpace fill:#fff9e6,stroke:#333,stroke-width:2px
```

**SBGSingleObsEnv Observation Space Extraction**

The wrapper implements three key modifications:

1. **Observation Space Property**: Overrides the `observation_space` property to return only the specified observation key instead of the full dictionary [godot_rl/wrappers/sbg_single_obs_wrapper.py:31-33]()

2. **Step Method**: Extracts the specified observation key from the dictionary and adds `terminal_observation` to the info dict (required by the imitation library) [godot_rl/wrappers/sbg_single_obs_wrapper.py:17-25]()

3. **Reset Method**: Extracts the specified observation key from the reset dictionary [godot_rl/wrappers/sbg_single_obs_wrapper.py:27-29]()

**Usage**: Instantiated with `obs_key` parameter: `SBGSingleObsEnv(obs_key="obs", env_path=path, ...)` [examples/sb3_imitation.py:149-156]()

Sources: [godot_rl/wrappers/sbg_single_obs_wrapper.py:1-34](), [examples/sb3_imitation.py:149-156]()

## Advanced Training Script Parameters

### Imitation Learning Script (`sb3_imitation.py`)

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--demo_files` | List[str] | Paths to one or more demo.json files with expert trajectories |
| `--bc_epochs` | int | Number of epochs for Behavioral Cloning pre-training (default: 0) |
| `--gail_timesteps` | int | Timesteps for GAIL adversarial training (default: 0) |
| `--rl_timesteps` | int | Additional timesteps for standard RL after IL (default: 0) |
| `--eval_episode_count` | int | Number of episodes to evaluate after training (default: 0) |
| `--onnx_export_path` | str | Path for ONNX model export (optional) |
| `--save_model_path` | str | Path for saving trained model as .zip (optional) |
| `--experiment_name` | str | Name for TensorBoard logging directory |

**Training Pipeline**: The script supports three sequential training phases: `bc_epochs` → `gail_timesteps` → `rl_timesteps`. Each phase is optional and builds upon the previous [examples/sb3_imitation.py:76-94]()

### Multi-Policy RLlib Script (`rllib_example.py`)

| Parameter | Type | Purpose |
|-----------|------|---------|
| `--config_file` | str | Path to YAML config file (default: rllib_config.yaml) |
| `--experiment_dir` | str | Directory for logs, checkpoints, ONNX exports (default: auto-generated) |
| `--restore` | str | Path to checkpoint for resuming training |

**Configuration File** (`rllib_config.yaml`):

| Key | Type | Purpose |
|-----|------|---------|
| `env_is_multiagent` | bool | Enable multi-policy mode with synchronized episodes |
| `env_path` | str | Path to exported Godot executable |
| `stop` | dict | Training stop criteria (time_total_s, timesteps_total, etc.) |
| `num_workers` | int | Number of parallel rollout workers |
| `num_envs_per_worker` | int | Environments per worker |

Sources: [examples/sb3_imitation.py:20-100](), [docs/TRAINING_MULTIPLE_POLICIES.md:15-59]()

## Feature Compatibility Matrix

| Feature | Stable Baselines 3 | Ray RLlib | Sample Factory | CleanRL |
|---------|-------------------|-----------|----------------|---------|
| **Imitation Learning (BC/GAIL)** | ✅ Full support via `imitation` library | ❌ Not supported | ❌ Not supported | ❌ Not supported |
| **Multi-Agent Single Policy** | ✅ Via vectorized env | ✅ Basic support | ✅ Via batched workers | ✅ Via parallel envs |
| **Multi-Agent Multi-Policy** | ❌ Not supported | ✅ Via PettingZoo wrapper | ❌ Not supported | ❌ Not supported |
| **Hyperparameter Tuning** | ✅ Via Optuna integration | ✅ Via Ray Tune | ⚠️ Limited | ❌ Manual only |
| **ONNX Export** | ✅ Full support | ⚠️ Limited | ❌ Not supported | ✅ Full support |
| **Demo Recording** | ✅ Via AIController | ✅ Via AIController | ✅ Via AIController | ✅ Via AIController |

**Legend**: ✅ Full support, ⚠️ Partial/limited support, ❌ Not supported

**Key Constraints**:
- Imitation learning requires `SBGSingleObsEnv` wrapper, limiting it to environments with single observation spaces or dict spaces where one key can be extracted
- Multi-policy training requires RLlib and the `env_is_multiagent: true` configuration
- ONNX export is most mature for Stable Baselines 3 and CleanRL frameworks

Sources: [examples/sb3_imitation.py](), [docs/TRAINING_MULTIPLE_POLICIES.md](), [docs/IMITATION_LEARNING.md]()

---

