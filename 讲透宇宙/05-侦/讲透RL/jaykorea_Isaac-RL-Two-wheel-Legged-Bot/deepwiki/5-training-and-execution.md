<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 5 Training and Execution · fetched 2026-12-07 -->

# Training and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_yk/flat_env_track_yk_cfg.py)
- [scripts/co_rl/core/utils/analyzer.py](scripts/co_rl/core/utils/analyzer.py)
- [scripts/co_rl/play.py](scripts/co_rl/play.py)
- [scripts/co_rl/train.py](scripts/co_rl/train.py)

</details>



This page covers the training of reinforcement learning agents for Flamingo robots and the execution of trained policies. It provides detailed information about the training and evaluation scripts, their configuration options, and the model export capabilities.

For information about specific task configurations and environments, see [Locomotion Tasks](#4). For details about the robot assets and their specifications, see [Robot Assets](#2).

## Training Pipeline

The training system uses the CO-RL framework with support for multiple RL algorithms and comprehensive logging capabilities. The main training entry point is `scripts/co_rl/train.py`, which orchestrates the entire training process.

```mermaid
flowchart TD
    CLI["scripts/co_rl/train.py<br/>Command Line Interface"]
    Config["Hydra Configuration<br/>@hydra_task_config"]
    Env["gym.make()<br/>Environment Creation"]
    Wrapper["CoRlVecEnvWrapper<br/>Environment Wrapper"]
    
    subgraph "Algorithm Selection"
        OnPolicy["OnPolicyRunner<br/>(PPO)"]
        SRMPolicy["SRMOnPolicyRunner<br/>(SRMPPO)"]
        OffPolicy["OffPolicyRunner<br/>(SAC/TQC)"]
    end
    
    subgraph "Training Process"
        Learn["runner.learn()<br/>Training Loop"]
        Checkpoint["Model Checkpoints<br/>logs/co_rl/{experiment}"]
        Video["Video Recording<br/>(Optional)"]
    end
    
    CLI --> Config
    Config --> Env
    Env --> Wrapper
    Wrapper --> OnPolicy
    Wrapper --> SRMPolicy
    Wrapper --> OffPolicy
    OnPolicy --> Learn
    SRMPolicy --> Learn
    OffPolicy --> Learn
    Learn --> Checkpoint
    Learn --> Video
```

**Training Script Usage**

The training script accepts multiple command-line arguments for customization:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `--task` | Environment task name | Required |
| `--algo` | Algorithm selection (ppo, srmppo, sac, tqc) | "ppo" |
| `--num_envs` | Number of parallel environments | 4096 |
| `--max_iterations` | Training iterations | From config |
| `--seed` | Random seed | From config |
| `--video` | Enable video recording | False |
| `--video_interval` | Steps between recordings | 2000 |

Example training commands:
```bash
# Train PPO on Flamingo stand and drive task
python scripts/co_rl/train.py --task Isaac-Flamingo-Flat-v0 --algo ppo --num_envs 4096

# Train SRMPPO with video recording
python scripts/co_rl/train.py --task Isaac-Flamingo-Light-Flat-v0 --algo srmppo --video --num_envs 2048
```

**Sources:** [scripts/co_rl/train.py:17-29](), [scripts/co_rl/train.py:86-103]()

## Execution and Evaluation Pipeline

The evaluation system loads trained policies and provides inference capabilities, model export, and visualization tools through `scripts/co_rl/play.py`.

```mermaid
flowchart TD
    PlayScript["scripts/co_rl/play.py<br/>Evaluation Script"]
    ModelLoad["get_checkpoint_path()<br/>Load Trained Model"]
    EnvCreate["gym.make()<br/>Environment Creation"]
    
    subgraph "Inference Process"
        Policy["runner.get_inference_policy()<br/>Policy Extraction"]
        Inference["policy(obs)<br/>Action Generation"]
        StepEnv["env.step(actions)<br/>Environment Step"]
    end
    
    subgraph "Export Options"
        JIT["export_policy_as_jit()<br/>PyTorch JIT Export"]
        ONNX["export_policy_as_onnx()<br/>ONNX Export"]
        SRM["export_srm_as_onnx()<br/>SRM Model Export"]
        PDF["export_env_as_pdf()<br/>Environment Config"]
    end
    
    subgraph "Visualization"
        VideoRec["gym.wrappers.RecordVideo<br/>Video Recording"]
        Plotting["matplotlib.pyplot<br/>Joint Analysis"]
    end
    
    PlayScript --> ModelLoad
    PlayScript --> EnvCreate
    ModelLoad --> Policy
    EnvCreate --> Inference
    Policy --> Inference
    Inference --> StepEnv
    StepEnv --> Inference
    Policy --> JIT
    Policy --> ONNX
    Policy --> SRM
    EnvCreate --> PDF
    Inference --> VideoRec
    Inference --> Plotting
```

**Play Script Configuration**

Key parameters for the evaluation script:

| Parameter | Description | Usage |
|-----------|-------------|-------|
| `--task` | Task environment to evaluate | Required |
| `--algo` | Algorithm type for model loading | "ppo" |
| `--video` | Record evaluation videos | False |
| `--video_length` | Video duration in steps | 200 |
| `--plot` | Generate joint tracking plots | False |
| `--real-time` | Run at real-time speed | True |

**Sources:** [scripts/co_rl/play.py:19-38](), [scripts/co_rl/play.py:86-112]()

## Algorithm Support and Runners

The system supports multiple RL algorithms through specialized runner classes that handle the training and inference processes.

```mermaid
graph TB
    subgraph "Algorithm Categories"
        OnPolicyAlgs["On-Policy Algorithms<br/>PPO, SRMPPO"]
        OffPolicyAlgs["Off-Policy Algorithms<br/>SAC, TQC"]
    end
    
    subgraph "Runner Implementation"
        OnPolicyRunner["OnPolicyRunner<br/>Standard PPO Training"]
        SRMOnPolicyRunner["SRMOnPolicyRunner<br/>SRMPPO with SRM"]
        OffPolicyRunner["OffPolicyRunner<br/>SAC/TQC Training"]
    end
    
    subgraph "Core Components"
        CoRlWrapper["CoRlVecEnvWrapper<br/>Environment Interface"]
        CoRlConfig["CoRlPolicyRunnerCfg<br/>Configuration Management"]
    end
    
    OnPolicyAlgs --> OnPolicyRunner
    OnPolicyAlgs --> SRMOnPolicyRunner
    OffPolicyAlgs --> OffPolicyRunner
    
    OnPolicyRunner --> CoRlWrapper
    SRMOnPolicyRunner --> CoRlWrapper
    OffPolicyRunner --> CoRlWrapper
    
    CoRlConfig --> OnPolicyRunner
    CoRlConfig --> SRMOnPolicyRunner
    CoRlConfig --> OffPolicyRunner
```

**Algorithm Selection Logic**

The training script automatically selects the appropriate runner based on the algorithm configuration:

```python
# Algorithm detection from train.py
is_off_policy = False if agent_cfg.to_dict()["algorithm"]["class_name"] in ["PPO", "SRMPPO"] else True

# Runner instantiation
if is_off_policy:
    runner = OffPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
else:
    if args_cli.algo == "srmppo":
        runner = SRMOnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
    elif args_cli.algo == "ppo":
        runner = OnPolicyRunner(env, agent_cfg.to_dict(), log_dir=log_dir, device=agent_cfg.device)
```

**Sources:** [scripts/co_rl/train.py:103-150](), [scripts/co_rl/play.py:96-146]()

## Model Export and Deployment

The evaluation script provides comprehensive model export capabilities for deployment in different environments and platforms.

| Export Format | Function | Purpose | Output File |
|---------------|----------|---------|-------------|
| PyTorch JIT | `export_policy_as_jit()` | Sim2Real deployment | `policy.pt` |
| ONNX | `export_policy_as_onnx()` | Cross-platform inference | `policy.onnx` |
| SRM ONNX | `export_srm_as_onnx()` | SRMPPO SRM component | `srm.onnx` |
| Environment PDF | `export_env_as_pdf()` | Configuration documentation | `env.pdf` |

**Export Process Flow**

```mermaid
sequenceDiagram
    participant Play as "play.py"
    participant Runner as "Runner Instance"
    participant Export as "Export Functions"
    participant Disk as "File System"
    
    Play->>Runner: Load checkpoint
    Play->>Runner: Get inference policy
    Runner-->>Play: Policy object
    
    Play->>Export: export_policy_as_jit()
    Export->>Disk: Save policy.pt
    
    Play->>Export: export_policy_as_onnx()
    Export->>Disk: Save policy.onnx
    
    alt SRMPPO Algorithm
        Play->>Export: export_srm_as_onnx()
        Export->>Disk: Save srm.onnx
    end
    
    Play->>Export: export_env_as_pdf()
    Export->>Disk: Save env.pdf
```

**Export Directory Structure**

Models are exported to a standardized directory structure:
```
logs/co_rl/{experiment_name}/{algo}/{run_timestamp}/exported/
├── policy.pt          # JIT compiled policy
├── policy.onnx        # ONNX policy model
├── srm.onnx          # SRM model (SRMPPO only)
└── env.pdf           # Environment configuration
```

**Sources:** [scripts/co_rl/play.py:159-180](), [scripts/co_rl/core/wrapper.py]()

## Visualization and Analysis

The play script includes advanced visualization capabilities for analyzing robot behavior and joint tracking performance.

**Joint Tracking Analysis**

When the `--plot` flag is enabled, the system generates detailed plots comparing actual vs target joint positions and velocities:

```mermaid
graph LR
    subgraph "Data Collection"
        ObsExtract["Extract Observations<br/>joint_pos, joint_vel"]
        ActionExtract["Extract Actions<br/>target_pos, target_vel"]
    end
    
    subgraph "Robot Variants"
        FlamingoLight["Flamingo Light<br/>2 shoulder joints"]
        FlamingoFull["Flamingo Full<br/>6 joints total"]
    end
    
    subgraph "Plot Generation"
        JointPlots["Joint Position Plots<br/>Actual vs Target"]
        VelPlots["Velocity Plots<br/>Observed vs Target"]
        Display["matplotlib.pyplot.show()"]
    end
    
    ObsExtract --> FlamingoLight
    ObsExtract --> FlamingoFull
    ActionExtract --> FlamingoLight
    ActionExtract --> FlamingoFull
    FlamingoLight --> JointPlots
    FlamingoFull --> JointPlots
    FlamingoLight --> VelPlots
    FlamingoFull --> VelPlots
    JointPlots --> Display
    VelPlots --> Display
```

**Flamingo Light vs Full Robot Analysis**

The plotting system automatically detects the robot variant and adjusts the visualization accordingly:

- **Flamingo Light**: 2 shoulder joints, simplified 4-DOF system
- **Flamingo Full**: 6 joints (hip, shoulder, leg joints), complete 8-DOF system

**Video Recording Configuration**

Video recording during evaluation uses `gym.wrappers.RecordVideo` with configurable parameters:

```python
video_kwargs = {
    "video_folder": os.path.join(log_dir, "videos", "play"),
    "step_trigger": lambda step: step == 0,
    "video_length": args_cli.video_length,
    "disable_logger": True,
}
```

**Sources:** [scripts/co_rl/play.py:183-271](), [scripts/co_rl/play.py:125-134]()

---

