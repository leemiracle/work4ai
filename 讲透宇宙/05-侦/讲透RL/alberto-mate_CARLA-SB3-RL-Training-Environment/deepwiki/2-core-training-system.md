<!-- source: DeepWiki mcp.deepwiki.com · repo alberto-mate/CARLA-SB3-RL-Training-Environment · page 2 Core Training System · fetched 2026-12-07 -->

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

