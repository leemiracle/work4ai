<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · page 6 Examples and Tutorials · fetched 2026-11-13 -->

# Examples and Tutorials

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [run_example/run_cql.py](run_example/run_cql.py)
- [run_example/run_rambo.py](run_example/run_rambo.py)

</details>



This page provides practical examples and step-by-step tutorials for using OfflineRL-Kit to train offline reinforcement learning policies. It covers running the provided example scripts, setting up hyperparameter tuning with Ray Tune, and understanding the core training workflow through detailed tutorials.

For detailed information about specific policy implementations, see [Policy Implementations](#4). For core concepts and architecture, see [Core Concepts](#3). For training infrastructure components, see [Training Infrastructure](#5).

## Running Training Examples

OfflineRL-Kit provides complete example scripts in the `run_example/` directory that demonstrate how to train different offline RL algorithms. Each script follows a consistent pattern for setting up environments, datasets, models, and training.

### Available Example Scripts

The library includes ready-to-run examples for all supported algorithms:

| Algorithm | Script | Key Features |
|-----------|--------|-------------|
| CQL | `run_example/run_cql.py` | Conservative Q-Learning with suggested hyperparameters |
| RAMBO | `run_example/run_rambo.py` | Robust adversarial model-based training |
| MOBILE | `run_example/run_mobile.py` | Model-Bellman inconsistency penalties |
| MOPO | `run_example/run_mopo.py` | Model-based policy optimization |
| COMBO | `run_example/run_combo.py` | Conservative model-based optimization |
| IQL | `run_example/run_iql.py` | Implicit Q-Learning |
| EDAC | `run_example/run_edac.py` | Ensemble-diversified actor-critic |
| TD3+BC | `run_example/run_td3_bc.py` | TD3 with behavior cloning |

### Basic Training Workflow

The following diagram illustrates the common training workflow used across all example scripts:

```mermaid
graph TD
    Args["get_args()"] --> Env["gym.make(task)"]
    Env --> Dataset["d4rl.qlearning_dataset()"]
    Dataset --> Buffer["ReplayBuffer"]
    
    Args --> Models["Actor/Critic Models"]
    Models --> Policy["Policy Instance"]
    
    Args --> Logger["Logger Setup"]
    
    Policy --> Trainer["PolicyTrainer"]
    Buffer --> Trainer
    Env --> Trainer
    Logger --> Trainer
    
    Trainer --> Train["trainer.train()"]
    
    Train --> Results["Training Results"]
```

**Training Script Architecture**

Sources: [run_example/run_cql.py:1-169](), [run_example/run_rambo.py:1-249]()

### Running a Training Example

To run any example script, use the following pattern:

```bash
cd OfflineRL-Kit
python run_example/run_cql.py --task hopper-medium-v2 --seed 0
```

Each script includes algorithm-specific hyperparameters. For example, RAMBO includes suggested hyperparameters in comments [run_example/run_rambo.py:22-34]():

```python
"""
suggested hypers

halfcheetah-medium-v2: rollout-length=5, adv-weight=3e-4
hopper-medium-v2: rollout-length=5, adv-weight=3e-4
walker2d-medium-v2: rollout-length=5, adv-weight=0
...
"""
```

Sources: [run_example/run_rambo.py:22-34](), [README.md:67-67]()

## Hyperparameter Tuning with Ray Tune

OfflineRL-Kit integrates with Ray Tune for distributed hyperparameter optimization. The `tune_example/` directory contains tuning scripts for each algorithm.

### Tune Integration Architecture

```mermaid
graph TD
    TuneScript["tune_example/tune_*.py"] --> RayInit["ray.init()"]
    TuneScript --> Config["Hyperparameter Config"]
    
    Config --> GridSearch["tune.grid_search()"]
    Config --> Resources["GPU/CPU Resources"]
    
    GridSearch --> TuneRun["tune.run()"]
    Resources --> TuneRun
    
    TuneRun --> RunExp["run_exp() function"]
    RunExp --> TrainingScript["Original training script"]
    
    TrainingScript --> Results["Distributed Results"]
```

**Ray Tune Integration Flow**

### Basic Tuning Setup

The tuning workflow follows this pattern [README.md:159-179]():

```python
ray.init()
# load default args
args = get_args()

config = {}
real_ratios = [0.05, 0.5]
seeds = list(range(2))
config["real_ratio"] = tune.grid_search(real_ratios)
config["seed"] = tune.grid_search(seeds)

analysis = tune.run(
    run_exp,
    name="tune_mopo",
    config=config,
    resources_per_trial={
        "gpu": 0.5
    }
)
```

### Configuring Hyperparameter Search

The tuning scripts allow you to specify:

- **Grid Search Parameters**: Use `tune.grid_search()` for discrete parameter values
- **Resource Allocation**: Set GPU/CPU resources per trial
- **Experiment Naming**: Organize results with descriptive names
- **Parallel Execution**: Run multiple trials simultaneously

Sources: [README.md:159-179](), [README.md:180-180]()

## Step-by-Step Training Tutorial

This section breaks down the complete training process using CQL as an example, showing how each component integrates.

### 1. Environment and Dataset Setup

```mermaid
graph LR
    GymEnv["gym.make(task)"] --> D4RLDataset["d4rl.qlearning_dataset()"]
    D4RLDataset --> ObsShape["args.obs_shape"]
    D4RLDataset --> ActionDim["args.action_dim"]
    D4RLDataset --> MaxAction["args.max_action"]
    
    D4RLDataset --> ReplayBuffer["ReplayBuffer.load_dataset()"]
```

**Environment and Dataset Configuration**

The first step involves creating the environment and loading the offline dataset [run_example/run_cql.py:60-68]():

```python
env = gym.make(args.task)
dataset = qlearning_dataset(env)
args.obs_shape = env.observation_space.shape
args.action_dim = np.prod(env.action_space.shape)
args.max_action = env.action_space.high[0]
```

### 2. Neural Network Architecture Setup

```mermaid
graph TD
    ObsDim["np.prod(obs_shape)"] --> ActorBackbone["MLP(input_dim, hidden_dims)"]
    ObsActionDim["obs_dim + action_dim"] --> CriticBackbone["MLP(input_dim, hidden_dims)"]
    
    ActorBackbone --> TanhDist["TanhDiagGaussian"]
    TanhDist --> ActorProb["ActorProb(backbone, dist)"]
    
    CriticBackbone --> Critic1["Critic(backbone)"]
    CriticBackbone --> Critic2["Critic(backbone)"]
    
    ActorProb --> Optimizers["Adam Optimizers"]
    Critic1 --> Optimizers
    Critic2 --> Optimizers
```

**Neural Network Component Architecture**

The neural network setup involves creating separate backbones for actor and critic networks [run_example/run_cql.py:78-94]():

```python
actor_backbone = MLP(input_dim=np.prod(args.obs_shape), hidden_dims=args.hidden_dims)
critic1_backbone = MLP(input_dim=np.prod(args.obs_shape) + args.action_dim, hidden_dims=args.hidden_dims)
critic2_backbone = MLP(input_dim=np.prod(args.obs_shape) + args.action_dim, hidden_dims=args.hidden_dims)
```

### 3. Policy Configuration

The policy integrates all components with algorithm-specific parameters [run_example/run_cql.py:108-128]():

```python
policy = CQLPolicy(
    actor,
    critic1,
    critic2,
    actor_optim,
    critic1_optim,
    critic2_optim,
    action_space=env.action_space,
    tau=args.tau,
    gamma=args.gamma,
    alpha=alpha,
    cql_weight=args.cql_weight,
    temperature=args.temperature,
    # ... additional CQL-specific parameters
)
```

### 4. Training Orchestration

```mermaid
graph TD
    Policy["CQLPolicy"] --> MFTrainer["MFPolicyTrainer"]
    Buffer["ReplayBuffer"] --> MFTrainer
    Env["eval_env"] --> MFTrainer
    Logger["Logger"] --> MFTrainer
    
    MFTrainer --> TrainLoop["trainer.train()"]
    
    TrainLoop --> PolicyUpdate["Policy Updates"]
    TrainLoop --> Evaluation["Environment Evaluation"]
    TrainLoop --> Logging["Metrics Logging"]
```

**Training Orchestration Flow**

The final step creates a trainer that orchestrates the entire training process [run_example/run_cql.py:152-165]():

```python
policy_trainer = MFPolicyTrainer(
    policy=policy,
    eval_env=env,
    buffer=buffer,
    logger=logger,
    epoch=args.epoch,
    step_per_epoch=args.step_per_epoch,
    batch_size=args.batch_size,
    eval_episodes=args.eval_episodes
)

policy_trainer.train()
```

### Model-Based vs Model-Free Examples

Model-based algorithms like RAMBO require additional dynamics model setup:

```mermaid
graph TD
    RealBuffer["ReplayBuffer(real_data)"] --> DynamicsModel["EnsembleDynamicsModel"]
    DynamicsModel --> EnsembleDynamics["EnsembleDynamics"]
    
    EnsembleDynamics --> FakeBuffer["ReplayBuffer(fake_data)"]
    EnsembleDynamics --> RAMBOPolicy["RAMBOPolicy"]
    
    RAMBOPolicy --> MBTrainer["MBPolicyTrainer"]
    RealBuffer --> MBTrainer
    FakeBuffer --> MBTrainer
```

**Model-Based Training Components**

Model-based algorithms include dynamics model training and fake data generation [run_example/run_rambo.py:150-175]():

```python
dynamics_model = EnsembleDynamicsModel(
    obs_dim=np.prod(args.obs_shape),
    action_dim=args.action_dim,
    hidden_dims=args.dynamics_hidden_dims,
    num_ensemble=args.n_ensemble,
    num_elites=args.n_elites,
    weight_decays=args.dynamics_weight_decay,
    device=args.device
)
```

Sources: [run_example/run_cql.py:60-165](), [run_example/run_rambo.py:150-175](), [README.md:69-156]()

## Logging and Result Management

All examples include comprehensive logging setup for experiment tracking:

```python
log_dirs = make_log_dirs(args.task, args.algo_name, args.seed, vars(args))
output_config = {
    "consoleout_backup": "stdout",
    "policy_training_progress": "csv",
    "tb": "tensorboard"
}
logger = Logger(log_dirs, output_config)
```

The logging system creates organized directory structures for experiments and supports multiple output formats including CSV, TensorBoard, and console output.

For detailed information about logging capabilities, see [Logging and Experiment Management](#7.2). For visualization tools, see [Visualization and Plotting](#7.1).

Sources: [run_example/run_cql.py:141-150](), [run_example/run_rambo.py:201-210](), [README.md:182-232]()

---

