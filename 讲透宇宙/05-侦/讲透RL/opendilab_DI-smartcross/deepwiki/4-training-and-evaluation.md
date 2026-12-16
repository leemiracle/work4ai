<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 4 Training and Evaluation · fetched 2026-12-07 -->

# Training and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/cityflow_train](entry/cityflow_train)
- [entry/sumo_eval](entry/sumo_eval)
- [entry/sumo_train](entry/sumo_train)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



## Purpose and Scope

This document describes the training and evaluation pipeline in DI-smartcross, covering the complete workflow from starting a training run to evaluating trained policies. It explains the training loop structure, the role of each training component, and how to use the command-line entry points for both SUMO and CityFlow environments.

For information about configuring training parameters, see [Configuration](#5). For details on specific policy implementations, see [Policies](#3). For environment setup, see [Environments](#2).

## Training Pipeline Architecture

The DI-smartcross training system follows a standard reinforcement learning pipeline built on top of DI-engine components. The system supports both on-policy (e.g., PPO) and off-policy (e.g., DQN, Rainbow) algorithms with parallel data collection.

```mermaid
graph TB
    subgraph "Entry Points"
        SumoTrain["sumo_train\n(entry/sumo_train)"]
        CityFlowTrain["cityflow_train\n(entry/cityflow_train)"]
    end
    
    subgraph "Configuration Loading"
        ConfigCompile["compile_config()"]
        EnvConfig["Environment Config\n(YAML/JSON)"]
        DingConfig["DI-engine Config\n(Python)"]
    end
    
    subgraph "Initialization"
        EnvManager["create_env_manager()\nEnvironment Manager"]
        PolicyCreation["create_policy()\nPolicy Instance"]
        ComponentInit["Component Initialization"]
    end
    
    subgraph "Training Components"
        Learner["BaseLearner\nPolicy updates"]
        Collector["create_serial_collector()\nData collection"]
        Evaluator["InteractionSerialEvaluator\nPerformance assessment"]
        ReplayBuffer["create_buffer()\nExperience storage"]
    end
    
    subgraph "Parallel Environments"
        CollectorEnvs["Collector Environments\n(default: 15)"]
        EvaluatorEnv["Evaluator Environment\n(default: 1)"]
    end
    
    SumoTrain --> ConfigCompile
    CityFlowTrain --> ConfigCompile
    EnvConfig --> ConfigCompile
    DingConfig --> ConfigCompile
    
    ConfigCompile --> EnvManager
    ConfigCompile --> PolicyCreation
    
    EnvManager --> CollectorEnvs
    EnvManager --> EvaluatorEnv
    
    PolicyCreation --> ComponentInit
    ComponentInit --> Learner
    ComponentInit --> Collector
    ComponentInit --> Evaluator
    ComponentInit --> ReplayBuffer
    
    Collector --> CollectorEnvs
    Evaluator --> EvaluatorEnv
    
    CollectorEnvs -.data.-> Collector
    Collector --> ReplayBuffer
    ReplayBuffer --> Learner
    EvaluatorEnv -.metrics.-> Evaluator
```

**Sources:** [entry/sumo_train:1-124](), [entry/cityflow_train:1-142]()

## Training Loop Structure

The main training loop implements a standard RL training cycle with periodic evaluation. The structure differs slightly between on-policy and off-policy algorithms.

### Main Training Loop Flow

```mermaid
graph TD
    Start["Training Start"]
    BeforeRun["learner.call_hook('before_run')"]
    RandomCollect{"Random Collection\ncfg.policy.random_collect_size > 0?"}
    RandomPhase["Random Policy Collection\nWarm-up replay buffer"]
    MainLoop["Main Training Loop\nfor _ in range(train_iterations)"]
    
    ShouldEval{"evaluator.should_eval()?"}
    Evaluate["evaluator.eval()\nAssess performance"]
    StopCheck{"Stop signal?"}
    
    Collect["collector.collect()\nGather transitions"]
    EpsilonDecay["Apply epsilon greedy\nepsilon_greedy(collector.envstep)"]
    
    OnPolicy{"On-policy algorithm?"}
    DirectTrain["learner.train(new_data)"]
    BufferPush["replay_buffer.push(new_data)"]
    
    UpdateLoop["for i in range(update_per_collect)"]
    Sample["replay_buffer.sample(batch_size)"]
    DataCheck{"train_data != None?"}
    OffTrain["learner.train(train_data)"]
    PriorityUpdate["replay_buffer.update(priority_info)"]
    
    AfterRun["learner.call_hook('after_run')"]
    Cleanup["Close components"]
    End["Training End"]
    
    Start --> BeforeRun
    BeforeRun --> RandomCollect
    RandomCollect -->|Yes| RandomPhase
    RandomCollect -->|No| MainLoop
    RandomPhase --> MainLoop
    
    MainLoop --> ShouldEval
    ShouldEval -->|Yes| Evaluate
    ShouldEval -->|No| Collect
    Evaluate --> StopCheck
    StopCheck -->|Yes| AfterRun
    StopCheck -->|No| Collect
    
    Collect --> EpsilonDecay
    EpsilonDecay --> OnPolicy
    
    OnPolicy -->|Yes| DirectTrain
    OnPolicy -->|No| BufferPush
    DirectTrain --> MainLoop
    
    BufferPush --> UpdateLoop
    UpdateLoop --> Sample
    Sample --> DataCheck
    DataCheck -->|Yes| OffTrain
    DataCheck -->|No| MainLoop
    OffTrain --> PriorityUpdate
    PriorityUpdate --> UpdateLoop
    
    AfterRun --> Cleanup
    Cleanup --> End
```

**Sources:** [entry/sumo_train:54-109](), [entry/cityflow_train:71-124]()

### Random Warm-up Phase

For off-policy algorithms, the training begins with a random collection phase to populate the replay buffer with initial experiences:

```mermaid
sequenceDiagram
    participant Config as Configuration
    participant Collector as Collector
    participant RandomPolicy as Random Policy
    participant Envs as Collector Envs
    participant Buffer as Replay Buffer
    
    Config->>Config: Check random_collect_size > 0
    Config->>Collector: action_space = collector_env.action_space
    Config->>RandomPolicy: Create random policy<br/>get_random_sample_func()
    Config->>Collector: collector.reset_policy(random_policy)
    Collector->>Envs: collect(n_sample=random_collect_size)
    Envs-->>Collector: new_data (random transitions)
    Collector->>Buffer: replay_buffer.push(new_data)
    Config->>Collector: collector.reset_policy(policy.collect_mode)
    
    Note over Config,Buffer: Warm-up complete, begin training
```

**Sources:** [entry/sumo_train:62-69](), [entry/cityflow_train:81-88]()

## Entry Points

### SUMO Training Entry Point

The `sumo_train` script provides the command-line interface for training policies on SUMO environments.

#### Command-Line Arguments

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| `--ding-cfg` | `-d` | string | Yes | Path to DI-engine configuration file (Python) |
| `--env-cfg` | `-e` | string | Yes | Path to SUMO environment configuration (YAML) |
| `--seed` | `-s` | int | No | Random seed for reproducibility |
| `--dynamic-flow` | | flag | No | Enable dynamic traffic flow (Arterial7) |
| `--collect-env-num` | `-cn` | int | No | Number of parallel collector environments (default: 1) |
| `--evaluate-env-num` | `-en` | int | No | Number of parallel evaluator environments (default: 1) |
| `--exp-name` | | string | No | Experiment name for logs and checkpoints |

#### Usage Example

```bash
./entry/sumo_train \
  -d entry/sumo_config/sumo_wj3_dqn_default_config.py \
  -e smartcross/envs/sumo_env/data/wj3.yaml \
  -s 0 \
  -cn 15 \
  -en 1 \
  --exp-name wj3_dqn_experiment
```

#### Initialization Process

```mermaid
graph LR
    Args["Command-Line Args"]
    LoadConfig["get_sumo_config(args)\nLoad and merge configs"]
    UpdateConfig["Apply CLI overrides:\ncollect_env_num,\nevaluate_env_num,\nexp_name, dynamic_flow"]
    Compile["compile_config()\nMerge and validate"]
    CreateEnv["create_env_manager()\nSet up env instances"]
    CreatePolicy["create_policy()\nInitialize policy"]
    CreateComponents["Initialize:\nLearner, Collector,\nEvaluator, Buffer"]
    Seed["Seed environments\nand RNG"]
    
    Args --> LoadConfig
    LoadConfig --> UpdateConfig
    UpdateConfig --> Compile
    Compile --> CreateEnv
    Compile --> CreatePolicy
    CreatePolicy --> CreateComponents
    CreateEnv --> Seed
```

**Sources:** [entry/sumo_train:18-36](), [entry/sumo_train:112-123]()

### CityFlow Training Entry Point

The `cityflow_train` script provides training for CityFlow environments with similar structure to SUMO training.

#### Command-Line Arguments

| Argument | Short | Type | Required | Description |
|----------|-------|------|----------|-------------|
| `--ding-cfg` | `-d` | string | Yes | Path to DI-engine configuration file (Python) |
| `--env-cfg` | `-e` | string | Yes | Path to CityFlow configuration (JSON) |
| `--seed` | `-s` | int | No | Random seed for reproducibility |
| `--collect-env-num` | `-cn` | int | No | Number of parallel collector environments (default: 1) |
| `--evaluate-env-num` | `-en` | int | No | Number of parallel evaluator environments (default: 1) |
| `--exp-name` | | string | No | Experiment name for logs and checkpoints |

#### Model Selection for PPO

For PPO (md_ppo policy type), CityFlow training supports multiple model architectures:

```mermaid
graph TD
    PolicyType{"Policy Type"}
    CheckModel{"policy.model_name"}
    
    VAC["VAC Model\nding.model.VAC"]
    SPVAC["SPVAC Model\nsplitting phase model"]
    DEVAC["DEVAC Model\ndueling splitting model"]
    OtherModel["Other Policies\nmodel = None"]
    
    CreatePolicy["create_policy(cfg.policy, model)"]
    
    PolicyType -->|md_ppo| CheckModel
    PolicyType -->|Other| OtherModel
    
    CheckModel -->|vac| VAC
    CheckModel -->|spvac| SPVAC
    CheckModel -->|devac| DEVAC
    
    VAC --> CreatePolicy
    SPVAC --> CreatePolicy
    DEVAC --> CreatePolicy
    OtherModel --> CreatePolicy
```

**Sources:** [entry/cityflow_train:42-55](), [entry/cityflow_train:131-141]()

## Training Components

### BaseLearner

The `BaseLearner` component manages policy updates and training statistics. It is responsible for:

- Calling the policy's `learn_mode.forward()` and `learn_mode.update()` methods
- Tracking training iterations (`train_iter`)
- Logging training metrics to TensorBoard
- Saving model checkpoints via `save_checkpoint()` hook
- Managing before/after run hooks

```mermaid
graph TB
    Learner["BaseLearner"]
    Policy["policy.learn_mode"]
    TBLogger["TensorBoard Logger"]
    Hooks["Training Hooks"]
    
    Learner -->|train\train_data| Policy
    Learner -->|metrics| TBLogger
    Learner -->|before_run,\nafter_run| Hooks
    
    Policy -.loss,\ngradients.-> Learner
    Hooks -.checkpoints.-> Learner
```

**Initialization:**
```python
learner = BaseLearner(
    cfg.policy.learn.learner,
    policy.learn_mode,
    tb_logger,
    exp_name=cfg.exp_name
)
```

**Sources:** [entry/sumo_train:39](), [entry/cityflow_train:58]()

### Serial Collector

The collector gathers experience data from parallel environments using the current policy.

**Key Methods:**
- `collect(n_sample, train_iter, policy_kwargs)` - Collects `n_sample` transitions
- `reset_policy(policy)` - Updates the policy used for collection
- `.envstep` - Tracks total environment steps collected

**Epsilon-Greedy Collection (for DQN-like policies):**

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant EpsFunc as epsilon_greedy function
    participant Collector as Collector
    participant Policy as Policy
    participant Envs as Environments
    
    Loop->>EpsFunc: epsilon_greedy(collector.envstep)
    EpsFunc-->>Loop: eps value
    Loop->>Collector: collect(n_sample,<br/>policy_kwargs={'eps': eps})
    Collector->>Policy: forward(obs, eps=eps)
    Policy-->>Collector: actions (with exploration)
    Collector->>Envs: step(actions)
    Envs-->>Collector: transitions
    Collector-->>Loop: new_data
```

**Sources:** [entry/sumo_train:40-46](), [entry/sumo_train:78-84](), [entry/cityflow_train:59-65](), [entry/cityflow_train:97-103]()

### Replay Buffer

For off-policy algorithms, the replay buffer stores and samples experience data.

**Key Operations:**
- `push(new_data, cur_collector_envstep)` - Add new transitions
- `sample(batch_size, train_iter)` - Sample mini-batch for training
- `update(priority_info)` - Update priorities for prioritized replay

**Buffer Usage Pattern:**

```mermaid
graph LR
    Collector["Collector"]
    Buffer["Replay Buffer"]
    Learner["Learner"]
    
    Collector -->|push\new_data| Buffer
    Buffer -->|sample\nbatch_size| Learner
    Learner -->|update\npriority_info| Buffer
    
    Buffer -.storage\ncapacity.-> Buffer
```

**Sources:** [entry/sumo_train:51](), [entry/sumo_train:88-102](), [entry/cityflow_train:70](), [entry/cityflow_train:107-121]()

### Interaction Serial Evaluator

The evaluator periodically assesses policy performance on separate evaluation environments.

**Key Methods:**
- `should_eval(train_iter)` - Checks if evaluation should run this iteration
- `eval(save_checkpoint_fn, train_iter, collector_envstep)` - Runs evaluation episodes
- Returns: `(stop_flag, reward_info)` - stop signal and reward statistics

**Evaluation Scheduling:**

```mermaid
graph TD
    TrainLoop["Training Loop Iteration"]
    ShouldEval{"evaluator.should_eval(\nlearner.train_iter)?"}
    RunEval["evaluator.eval(\nlearner.save_checkpoint,\nlearner.train_iter,\ncollector.envstep)"]
    SaveCkpt["Save checkpoint if\nperformance improves"]
    StopCheck{"stop == True?"}
    Continue["Continue training"]
    Stop["Stop training"]
    
    TrainLoop --> ShouldEval
    ShouldEval -->|Yes| RunEval
    ShouldEval -->|No| Continue
    RunEval --> SaveCkpt
    SaveCkpt --> StopCheck
    StopCheck -->|Yes| Stop
    StopCheck -->|No| Continue
```

**Sources:** [entry/sumo_train:47-49](), [entry/sumo_train:72-75](), [entry/cityflow_train:66-68](), [entry/cityflow_train:91-95]()

## Training Data Flow

### On-Policy Training (PPO)

For on-policy algorithms, collected data is used immediately for training without a replay buffer:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant Collector as Collector
    participant Envs as Environments
    participant Learner as Learner
    participant Policy as Policy
    
    Loop->>Collector: collect(n_sample)
    Collector->>Envs: Interact using current policy
    Envs-->>Collector: new_data (trajectories)
    Collector-->>Loop: new_data
    
    Note over Loop: cfg.policy.on_policy == True
    
    Loop->>Learner: train(new_data, collector.envstep)
    Learner->>Policy: forward(new_data)
    Policy-->>Learner: loss values
    Learner->>Policy: update parameters
    Learner-->>Loop: training complete
    
    Note over Collector,Policy: Data discarded after training
```

**Sources:** [entry/sumo_train:85-86](), [entry/cityflow_train:104-105]()

### Off-Policy Training (DQN, Rainbow)

For off-policy algorithms, data is stored in a replay buffer and sampled multiple times:

```mermaid
sequenceDiagram
    participant Loop as Training Loop
    participant Collector as Collector
    participant Buffer as Replay Buffer
    participant Learner as Learner
    participant Policy as Policy
    
    Loop->>Collector: collect(n_sample)
    Collector-->>Loop: new_data
    Loop->>Buffer: push(new_data)
    
    Note over Loop: for i in range(update_per_collect)
    
    loop Multiple Updates
        Loop->>Buffer: sample(batch_size)
        Buffer-->>Loop: train_data (mini-batch)
        
        alt train_data is None
            Loop->>Loop: Break (insufficient data)
        else train_data available
            Loop->>Learner: train(train_data)
            Learner->>Policy: forward and update
            Learner-->>Loop: priority_info
            Loop->>Buffer: update(priority_info)
        end
    end
    
    Note over Buffer: Data retained for future sampling
```

**Sources:** [entry/sumo_train:88-102](), [entry/cityflow_train:107-121]()

## Evaluation System

### Evaluation Entry Points

DI-smartcross provides separate evaluation scripts for testing trained policies or baseline policies without training.

#### SUMO Evaluation

The `sumo_eval` script supports evaluating trained RL policies, random policies, or fixed-cycle policies.

**Command-Line Arguments:**

| Argument | Short | Type | Choices | Description |
|----------|-------|------|---------|-------------|
| `--ding-cfg` | `-d` | string | | DI-engine configuration path (optional for baseline) |
| `--env-cfg` | `-e` | string | | SUMO environment configuration (required) |
| `--seed` | `-s` | int | | Random seed |
| `--policy-type` | `-p` | string | random, fix, dqn, rainbow, ppo | Policy type to evaluate |
| `--env-num` | `-n` | int | | Number of evaluation environments |
| `--gui` | | flag | | Open SUMO GUI for visualization |
| `--ckpt-path` | `-c` | string | | Model checkpoint path (for RL policies) |

**Policy Selection Logic:**

```mermaid
graph TD
    Args["Command-Line Args"]
    PolicyType{"policy_type"}
    
    RandomFix["Baseline Policy:\nRandomPolicy or\nFixedPolicy"]
    LoadDefaults["Load default config:\nsumo_eval_default_config"]
    CreateBaseline["Create baseline policy\nwith action_space"]
    
    RLPolicy["RL Policy:\nDQN, Rainbow, PPO"]
    LoadDingCfg["Load DI-engine config:\nget_sumo_config(args)"]
    CreateRLPolicy["create_policy(cfg.policy)"]
    LoadCheckpoint["Load checkpoint:\ntorch.load(ckpt_path)"]
    
    RunEval["InteractionSerialEvaluator.eval()"]
    Results["Print evaluation results"]
    
    Args --> PolicyType
    PolicyType -->|random, fix| RandomFix
    PolicyType -->|dqn, rainbow, ppo| RLPolicy
    
    RandomFix --> LoadDefaults
    LoadDefaults --> CreateBaseline
    CreateBaseline --> RunEval
    
    RLPolicy --> LoadDingCfg
    LoadDingCfg --> CreateRLPolicy
    CreateRLPolicy --> LoadCheckpoint
    LoadCheckpoint --> RunEval
    
    RunEval --> Results
```

**Sources:** [entry/sumo_eval:18-60](), [entry/sumo_eval:63-77]()

#### CityFlow Evaluation

The `cityflow_eval` script provides similar functionality for CityFlow environments.

**Command-Line Arguments:**

| Argument | Short | Type | Choices | Description |
|----------|-------|------|---------|-------------|
| `--ding-cfg` | `-d` | string | | DI-engine configuration path |
| `--env-cfg` | `-e` | string | | CityFlow JSON configuration (required) |
| `--seed` | `-s` | int | | Random seed |
| `--policy-type` | `-p` | string | fix, dqn, ppo | Policy type to evaluate |
| `--env-num` | `-n` | int | | Number of evaluation environments |
| `--ckpt-path` | `-c` | string | | Model checkpoint path |

**Sources:** [entry/cityflow_eval:17-53](), [entry/cityflow_eval:56-68]()

### Evaluation Process

```mermaid
sequenceDiagram
    participant Script as Eval Script
    participant Config as Configuration
    participant EnvMgr as Environment Manager
    participant Policy as Policy
    participant Evaluator as InteractionSerialEvaluator
    participant Envs as Evaluation Envs
    
    Script->>Config: Load config and compile
    Script->>EnvMgr: create_env_manager(evaluator_env_cfg)
    Script->>Policy: Create/load policy
    
    alt RL Policy
        Script->>Policy: torch.load(ckpt_path)
        Script->>Policy: policy.load_state_dict(state_dict)
    end
    
    Script->>Evaluator: Initialize evaluator
    Script->>Evaluator: eval(n_episode=n_evaluator_episode)
    
    loop For each episode
        Evaluator->>Envs: reset()
        loop Until done
            Evaluator->>Policy: forward(obs)
            Policy-->>Evaluator: action
            Evaluator->>Envs: step(action)
            Envs-->>Evaluator: obs, reward, done
        end
        Evaluator->>Evaluator: Aggregate episode reward
    end
    
    Evaluator-->>Script: evaluation results
    Script->>Script: Print performance
```

**Sources:** [entry/sumo_eval:30-59](), [entry/cityflow_eval:24-53]()

### Baseline Policies

DI-smartcross provides two baseline policies for benchmarking:

#### RandomPolicy

Samples actions uniformly from the action space at each step.

**Implementation:**
- `forward(data)` - Returns random action for each environment
- `get_random_action()` - Samples from `action_space.sample()`

```python
def get_random_action(self) -> List:
    action = self._act_space.sample()
    action = [torch.LongTensor([v]) for v in action]
    return action
```

**Sources:** [smartcross/policy/default_policy.py:10-38]()

#### FixedPolicy

Cycles through all possible traffic light phases in a fixed order.

**Implementation:**
- Maintains `_last_act` dictionary tracking current phase per environment
- Increments phase index on each call, wrapping to 0 when reaching max
- Provides deterministic baseline with fixed cycle timing

```python
def get_next_action(self, i: int) -> List:
    if i not in self._last_act:
        action = np.zeros(self._act_space.shape)
    else:
        action = self._last_act[i] + 1
        action[action >= self._nvec] = 0
    self._last_act[i] = action
    return action
```

**Sources:** [smartcross/policy/default_policy.py:54-89]()

### Evaluation Metrics

The evaluator returns performance metrics for each episode:

- `final_eval_reward` - Total cumulative reward for the episode
- Episode-level statistics aggregated across all evaluation environments
- Metrics are logged to TensorBoard during training for tracking

**Metric Extraction:**
```python
eval_reward = [r['final_eval_reward'].item() for r in eval_reward]
print('Eval is over! The performance is {}'.format(eval_reward))
```

**Sources:** [entry/sumo_eval:56-58](), [entry/cityflow_eval:49-51]()

## Configuration and Seed Management

### Configuration Compilation

Both training scripts use `compile_config()` to merge and validate configurations from multiple sources:

```mermaid
graph LR
    MainConfig["Main Config\n(DI-engine policy config)"]
    CreateConfig["Create Config\n(Environment type)"]
    EnvConfig["Environment Config\n(YAML/JSON)"]
    CLIArgs["CLI Overrides"]
    
    Merge["deep_merge_dicts()"]
    Compile["compile_config(\nmain_config,\ncreate_cfg,\nseed, auto=True)"]
    
    FinalConfig["Final Compiled Config"]
    
    MainConfig --> Merge
    EnvConfig --> Merge
    Merge --> Compile
    CreateConfig --> Compile
    CLIArgs --> Merge
    
    Compile --> FinalConfig
```

**Sources:** [entry/sumo_train:28](), [entry/cityflow_train:33]()

### Seed Management

Proper seeding ensures reproducible experiments:

```mermaid
graph TD
    Seed["Seed from CLI args"]
    CompileConfig["compile_config(..., seed=seed)"]
    SeedCollector["collector_env.seed(cfg.seed)"]
    SeedEvaluator["evaluator_env.seed(cfg.seed,\ndynamic_seed=False)"]
    SetPkgSeed["set_pkg_seed(cfg.seed,\nuse_cuda=cfg.policy.cuda)"]
    
    Seed --> CompileConfig
    CompileConfig --> SeedCollector
    CompileConfig --> SeedEvaluator
    CompileConfig --> SetPkgSeed
    
    SeedCollector -.Seeds collector\nenvironments.-> SeedCollector
    SeedEvaluator -.Seeds evaluator\nenvironment.-> SeedEvaluator
    SetPkgSeed -.Seeds PyTorch, NumPy,\nPython random.-> SetPkgSeed
```

**Key Points:**
- Evaluator environments use `dynamic_seed=False` for consistent evaluation
- Collector environments can use dynamic seeding for varied training data
- `set_pkg_seed()` seeds all random number generators (PyTorch, NumPy, Python)

**Sources:** [entry/sumo_train:32-35](), [entry/cityflow_train:37-40]()

## Output and Logging

### TensorBoard Integration

Training metrics are logged to TensorBoard for real-time monitoring:

**Logger Initialization:**
```python
tb_logger = SummaryWriter('./{}/tensorboard/'.format(cfg.exp_name))
```

**Logged by Components:**
- `BaseLearner` - Training loss, learning rate, gradient norms
- `Collector` - Episode rewards, episode lengths, collection statistics
- `Evaluator` - Evaluation rewards, best reward tracking
- `ReplayBuffer` - Buffer statistics (if applicable)

**Sources:** [entry/sumo_train:38](), [entry/cityflow_train:57]()

### Checkpoint Management

Model checkpoints are saved automatically during training:

**Checkpoint Saving:**
- Triggered by evaluator when performance improves
- Saved via `learner.save_checkpoint` callback
- Stored in experiment directory: `./{exp_name}/ckpt/`
- Named by iteration number: `iteration_{train_iter}.pth.tar`

**Checkpoint Loading for Evaluation:**
```python
state_dict = torch.load(args.ckpt_path, map_location='cpu')
policy.load_state_dict(state_dict)
```

**Sources:** [entry/sumo_train:74](), [entry/sumo_eval:48-49](), [entry/cityflow_eval:41-42]()

### Cleanup

Proper resource cleanup at training end:

```python
learner.close()
collector.close()
evaluator.close()
```

This ensures:
- Environments are properly shut down
- Simulator processes are terminated
- File handles are closed
- TensorBoard logger is flushed

**Sources:** [entry/sumo_train:106-109](), [entry/cityflow_train:126-128]()

---

