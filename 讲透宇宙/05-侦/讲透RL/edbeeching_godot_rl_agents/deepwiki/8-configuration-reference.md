<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 8 Configuration Reference · fetched 2026-12-07 -->

# PPO Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rllib_config.yaml](examples/rllib_config.yaml)
- [examples/rllib_example.py](examples/rllib_example.py)
- [godot_rl/wrappers/petting_zoo_wrapper.py](godot_rl/wrappers/petting_zoo_wrapper.py)
- [ppo_test.yaml](ppo_test.yaml)

</details>



This document provides a detailed guide on configuring the Proximal Policy Optimization (PPO) algorithm for optimal performance when using Godot RL Agents. It covers core hyperparameters, configuration options across different frameworks, and best practices for tuning PPO. For framework-specific integrations, see [Stable Baselines3 Integration](#3.1), [CleanRL Integration](#3.4), and for advanced tuning strategies, see [Hyperparameter Tuning](#5.3).

## Understanding PPO Algorithm

Proximal Policy Optimization (PPO) is a policy gradient method for reinforcement learning that combines the stability of trust region methods with the simplicity and effectiveness of first-order optimization. PPO is the default and recommended algorithm in Godot RL Agents due to its robustness and sample efficiency.

### PPO Algorithm Overview

```mermaid
flowchart TD
    subgraph "PPO Algorithm Flow"
        collect["Collect Trajectories"]
        compute["Compute Advantages"]
        optimize["Policy Optimization"]
        update["Policy Update with\nClipping Objective"]
        value["Value Function Update"]
    end

    collect --> compute
    compute --> optimize
    optimize --> update
    optimize --> value
    update --> collect
```

Sources: [examples/clean_rl_example.py:234-307]()

## Core PPO Hyperparameters

PPO's performance depends heavily on proper hyperparameter configuration. Below are the key hyperparameters that significantly impact training outcomes.

### Learning Parameters

| Parameter | Description | Default Value | Recommended Range |
|-----------|-------------|---------------|------------------|
| `learning_rate` | Step size for optimizer | 3e-4 | 1e-5 to 1e-3 |
| `gamma` | Discount factor | 0.99 | 0.9 to 0.999 |
| `gae_lambda` | GAE parameter | 0.95 | 0.9 to 0.99 |
| `clip_coef` | Surrogate clipping coefficient | 0.2 | 0.1 to 0.3 |
| `ent_coef` | Entropy coefficient | 0.0001 | 0 to 0.01 |
| `vf_coef` | Value function coefficient | 0.5 | 0.5 to 1.0 |

Sources: [examples/clean_rl_example.py:53-86](), [ppo_test.yaml:17-24]()

### Batch and Optimization Parameters

| Parameter | Description | Default Value | Recommended Range |
|-----------|-------------|---------------|------------------|
| `num_steps` / `rollout_fragment_length` | Number of steps per policy rollout | 32-128 | 16 to 2048 |
| `train_batch_size` | Total batch size | 1024 | 512 to 4096 |
| `num_minibatches` / `sgd_minibatch_size` | Number/size of minibatches | 8 / 128 | 4-16 / 64-512 |
| `update_epochs` / `num_sgd_iter` | Number of epochs to update policy | 10 / 16 | 3 to 30 |
| `max_grad_norm` | Maximum gradient norm (for clipping) | 0.5 | 0.5 to 1.0 |

Sources: [examples/clean_rl_example.py:53-86](), [ppo_test.yaml:24-30]()

### Relationship Between Key Hyperparameters

```mermaid
graph TD
    subgraph "PPO Hyperparameter Relationships"
        lr["learning_rate"]
        clip["clip_coef"]
        batch["batch_size"]
        epochs["update_epochs"]
        ent["ent_coef"]
        
        stability["Training Stability"]
        speed["Learning Speed"]
        exploration["Exploration vs Exploitation"]
    end
    
    lr --> speed
    lr -.-> stability
    clip --> stability
    batch --> stability
    epochs --> speed
    ent --> exploration
    
    classDef parameter font-style:italic;
    classDef outcome font-weight:bold;
    
    class lr,clip,batch,epochs,ent parameter;
    class stability,speed,exploration outcome;
```

Sources: [examples/clean_rl_example.py:53-86](), [examples/stable_baselines3_hp_tuning.py:68-80]()

## Framework-Specific Configurations

Godot RL Agents supports multiple RL frameworks, each with slightly different configuration approaches for PPO.

### CleanRL Configuration

CleanRL uses a command-line argument approach for configuring PPO:

```python
# Key PPO parameters in CleanRL
parser.add_argument("--learning-rate", type=float, default=3e-4)
parser.add_argument("--num-steps", type=int, default=32)
parser.add_argument("--gamma", type=float, default=0.99)
parser.add_argument("--gae-lambda", type=float, default=0.95)
parser.add_argument("--num-minibatches", type=int, default=8)
parser.add_argument("--update-epochs", type=int, default=10)
parser.add_argument("--clip-coef", type=float, default=0.2)
parser.add_argument("--ent-coef", type=float, default=0.0001)
parser.add_argument("--vf-coef", type=float, default=0.5)
parser.add_argument("--max-grad-norm", type=float, default=0.5)
```

CleanRL implements PPO with a focus on simplicity and educational value, making it a good choice for understanding how PPO works. The implementation follows the standard PPO algorithm with advantage normalization and clipped value loss.

Sources: [examples/clean_rl_example.py:53-86](), [godot_rl/wrappers/clean_rl_wrapper.py:10-97]()

### Stable Baselines3 Configuration

Stable Baselines3 uses a dictionary-based approach for PPO configuration:

```python
# Sample hyperparameter dictionary for SB3 PPO
hyperparams = {
    "learning_rate": 3e-4,
    "n_steps": 1024,
    "batch_size": 64,
    "n_epochs": 10,
    "gamma": 0.99,
    "gae_lambda": 0.95,
    "clip_range": 0.2,
    "ent_coef": 0.0,
    "vf_coef": 0.5,
    "max_grad_norm": 0.5
}
```

Stable Baselines3 provides a more robust implementation with many additional features like schedules for learning rate and clip range, vectorized environments, and tensorboard integration.

Sources: [examples/stable_baselines3_hp_tuning.py:63-80]()

### Configuration Through YAML Files

For Ray/RLlib, you can configure PPO through YAML files:

```yaml
# Example PPO configuration in YAML
algorithm: PPO
config:
    lambda: 0.95
    gamma: 0.95
    vf_clip_param: 1.0
    clip_param: 0.2
    entropy_coeff: 0.001
    train_batch_size: 1024
    sgd_minibatch_size: 128
    num_sgd_iter: 16
    lr: 0.0003
    model:
        fcnet_hiddens: [256, 256]
```

Sources: [ppo_test.yaml:1-40]()

## Parameter Tuning Workflow

```mermaid
flowchart TD
    subgraph "PPO Hyperparameter Tuning Workflow"
        start["Start with Default\nPPO Parameters"]
        initial["Run Initial Training"]
        analyze["Analyze Training Curves"]
        adjust["Adjust Hyperparameters"]
        optuna["Use Optuna for\nSystematic Tuning"]
        final["Final Configuration"]
    end
    
    start --> initial
    initial --> analyze
    analyze --> adjust
    adjust --> initial
    analyze -.-> optuna
    optuna --> final
    adjust --> final
```

Sources: [examples/stable_baselines3_hp_tuning.py:168-194]()

## Tuning PPO with Optuna

Godot RL Agents provides integration with Optuna for systematic hyperparameter tuning. This allows for efficient exploration of the hyperparameter space to find optimal configurations.

### Key Parameters to Tune

When tuning PPO with Optuna, focus on these key parameters:

1. **Learning rate**: Affects how quickly the policy updates
2. **Batch sizes**: Affects training stability and sample efficiency
3. **Network architecture**: Affects representational capacity
4. **Number of update epochs**: Affects how many times each batch is reused

```python
# Example parameter sampling with Optuna
def sample_ppo_params(trial):
    learning_rate = trial.suggest_loguniform("learning_rate", 0.0003, 0.003)
    n_steps = trial.suggest_categorical("n_steps", [32, 64, 128, 256, 512, 1024, 2048])
    batch_size = trial.suggest_categorical("batch_size", [32, 64, 128, 256, 512, 1024, 2048])
    n_epochs = trial.suggest_categorical("n_epochs", [2, 4, 8, 16])
    return {
        "learning_rate": learning_rate,
        "n_steps": n_steps,
        "batch_size": batch_size,
        "n_epochs": n_epochs,
    }
```

Sources: [examples/stable_baselines3_hp_tuning.py:68-80]()

### Tuning Process Overview

```mermaid
flowchart TD
    subgraph "Optuna Hyperparameter Tuning"
        optimizer["TPESampler\n(Optimization Algorithm)"]
        pruner["MedianPruner\n(Early Stopping)"]
        trials["Multiple Trials\n(N=20)"]
        eval["Periodic Evaluation\n(TrialEvalCallback)"]
        report["Results Analysis"]
    end
    
    optimizer --> trials
    pruner --> trials
    trials --> eval
    eval --> trials
    trials --> report
```

Sources: [examples/stable_baselines3_hp_tuning.py:171-194]()

## Best Practices for PPO Configuration

### Environment Complexity

Adjust hyperparameters based on environment complexity:

| Environment Type | Learning Rate | Batch Size | Network Size | Entropy Coefficient |
|------------------|--------------|------------|--------------|---------------------|
| Simple (few features) | Higher (≈1e-3) | Smaller (≈512) | Smaller (64-128) | Lower (≈0.001) |
| Complex (many features) | Lower (≈1e-4) | Larger (≈2048) | Larger (256-512) | Higher (≈0.01) |
| Continuous Control | Lower (≈5e-5) | Larger (≈2048) | Medium (128-256) | Medium (≈0.005) |
| Sparse Rewards | Lower (≈1e-4) | Larger (≈4096) | Larger (256-512) | Higher (≈0.01) |

### General Recommendations

1. **Start simple**: Begin with default parameters and a small network architecture
2. **Monitor closely**: Watch for exploding gradients, value loss, and policy entropy
3. **Learning rate**: This is often the most important parameter to tune
4. **Clip range**: Typically 0.1-0.3 works well; smaller values are more conservative
5. **Batch size**: Larger batches help with stability but require more memory
6. **Entropy coefficient**: Increase for exploration, decrease for exploitation

### Common Pitfalls

1. **Too high learning rate**: Results in unstable training and large policy changes
2. **Too small batch size**: Can lead to noisy gradient estimates
3. **Incorrect reward scaling**: Ensure rewards are appropriately scaled (typically between -1 and 1)
4. **Insufficient training time**: PPO often requires millions of steps for complex environments
5. **Inappropriate network architecture**: Too small networks can't represent complex policies; too large networks are difficult to train

## GPU vs CPU Considerations

When configuring PPO for Godot RL Agents, consider your hardware constraints:

| Parameter | CPU Optimization | GPU Optimization |
|-----------|------------------|-----------------|
| Batch Size | Smaller (memory constraint) | Larger (for GPU utilization) |
| Number of Environments | Fewer (1-8) | More (8-32+) |
| Network Size | Smaller | Can be larger |

For GPU training, set the `--cuda` flag in CleanRL or the `num_gpus` parameter in RLlib configurations.

Sources: [examples/clean_rl_example.py:35-36](), [ppo_test.yaml:32]()

## Summary

Effective PPO configuration is crucial for successful reinforcement learning in Godot environments. Start with the default parameters provided in this guide, monitor your training progress, and systematically adjust hyperparameters based on observed behavior. For complex problems, leverage the Optuna integration for automated hyperparameter tuning.

Remember that while PPO is relatively robust to hyperparameter choices, finding the optimal configuration can significantly improve learning speed and final performance.

---

