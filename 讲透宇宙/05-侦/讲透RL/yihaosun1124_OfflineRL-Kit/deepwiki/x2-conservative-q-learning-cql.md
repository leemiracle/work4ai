<!-- source: DeepWiki mcp.deepwiki.com · repo yihaosun1124/OfflineRL-Kit · extra page Conservative Q-Learning (CQL) · fetched 2026-11-13 -->

# Conservative Q-Learning (CQL)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [offlinerlkit/policy/__init__.py](offlinerlkit/policy/__init__.py)
- [offlinerlkit/policy/model_based/combo.py](offlinerlkit/policy/model_based/combo.py)
- [offlinerlkit/policy/model_free/bc.py](offlinerlkit/policy/model_free/bc.py)
- [run_example/run_cql.py](run_example/run_cql.py)

</details>



## Purpose and Scope

This document covers the Conservative Q-Learning (CQL) algorithm implementation in OfflineRL-Kit, a model-free offline reinforcement learning method that addresses distribution shift by learning conservative Q-functions. CQL prevents overestimation of out-of-distribution actions by adding a conservative regularization term to the standard Q-learning objective.

For information about model-based algorithms that build on CQL, see [COMBO - Conservative Offline Model-Based Policy Optimization](#4.2.4). For other model-free approaches, see [Other Model-Free Algorithms](#4.1.4).

## Algorithm Overview

Conservative Q-Learning addresses the core challenge in offline RL where the learned policy may select actions not well-covered by the offline dataset, leading to overoptimistic Q-value estimates. CQL adds a regularization term that penalizes Q-values at out-of-distribution actions while maintaining or boosting Q-values at actions from the dataset.

The key innovation is the conservative loss that forces Q-functions to be lower-bounded by the dataset distribution:

```
Conservative Loss = α * log Σ exp(Q(s,a)) - Q(s,a_dataset)
```

Where the first term encourages lower Q-values for all possible actions, and the second term prevents underestimation for dataset actions.

**Sources:** [run_example/run_cql.py:20-23](), [offlinerlkit/policy/model_based/combo.py:13-16]()

## Implementation Architecture

### Class Hierarchy and Dependencies

```mermaid
graph TB
    subgraph "CQL Policy Architecture"
        BasePolicy["BasePolicy<br/>(Abstract Base)"] 
        CQLPolicy["CQLPolicy<br/>(offlinerlkit.policy.model_free.cql)"]
        COMBOPolicy["COMBOPolicy<br/>(model_based.combo)"]
        
        subgraph "Neural Network Components"
            ActorProb["ActorProb<br/>(offlinerlkit.modules)"]
            Critic1["Critic<br/>(critic1)"]
            Critic2["Critic<br/>(critic2)"]
            TanhDiagGaussian["TanhDiagGaussian<br/>(distribution)"]
            MLP["MLP<br/>(backbone networks)"]
        end
        
        subgraph "Training Infrastructure"
            MFPolicyTrainer["MFPolicyTrainer<br/>(policy_trainer)"]
            ReplayBuffer["ReplayBuffer<br/>(buffer)"]
            Logger["Logger<br/>(utils.logger)"]
        end
    end
    
    BasePolicy --> CQLPolicy
    CQLPolicy --> COMBOPolicy
    
    MLP --> ActorProb
    TanhDiagGaussian --> ActorProb
    MLP --> Critic1
    MLP --> Critic2
    
    ActorProb --> CQLPolicy
    Critic1 --> CQLPolicy
    Critic2 --> CQLPolicy
    
    CQLPolicy --> MFPolicyTrainer
    ReplayBuffer --> MFPolicyTrainer
    Logger --> MFPolicyTrainer
```

**Sources:** [run_example/run_cql.py:11-17](), [offlinerlkit/policy/__init__.py:7](), [offlinerlkit/policy/model_based/combo.py:9,13]()

### CQL-Specific Components

```mermaid
graph LR
    subgraph "CQL Configuration Parameters"
        cql_weight["cql_weight<br/>(regularization strength)"]
        temperature["temperature<br/>(softmax temperature)"]
        max_q_backup["max_q_backup<br/>(backup method)"]
        deterministic_backup["deterministic_backup<br/>(backup type)"]
        with_lagrange["with_lagrange<br/>(lagrange multiplier)"]
        lagrange_threshold["lagrange_threshold<br/>(constraint target)"]
        num_repeat_actions["num_repeat_actions<br/>(sampling count)"]
    end
    
    subgraph "Conservative Loss Computation"
        conservative_loss["calc_conservative_loss()"]
        pi_values["calc_pi_values()"]
        random_values["calc_random_values()"]
        cat_q["cat_q<br/>(concatenated Q-values)"]
        logsumexp["torch.logsumexp()"]
    end
    
    cql_weight --> conservative_loss
    temperature --> logsumexp
    num_repeat_actions --> pi_values
    num_repeat_actions --> random_values
    pi_values --> cat_q
    random_values --> cat_q
    cat_q --> logsumexp
    logsumexp --> conservative_loss
```

**Sources:** [run_example/run_cql.py:41-48](), [offlinerlkit/policy/model_based/combo.py:31-40]()

## Configuration and Hyperparameters

### Core CQL Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `cql_weight` | 5.0 | Weight for conservative regularization term |
| `temperature` | 1.0 | Temperature for softmax in conservative loss |
| `max_q_backup` | False | Use max Q-backup instead of expectation |
| `deterministic_backup` | True | Use deterministic policy for target |
| `with_lagrange` | False | Enable Lagrange multiplier constraint |
| `lagrange_threshold` | 10.0 | Target value for Lagrange constraint |
| `num_repeat_actions` | 10 | Number of action samples for expectation |

### Standard SAC Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `actor_lr` | 1e-4 | Actor network learning rate |
| `critic_lr` | 3e-4 | Critic network learning rate |
| `gamma` | 0.99 | Discount factor |
| `tau` | 0.005 | Target network soft update rate |
| `alpha` | 0.2 | Entropy regularization coefficient |
| `auto_alpha` | True | Automatic entropy tuning |

**Sources:** [run_example/run_cql.py:26-56](), [offlinerlkit/policy/model_based/combo.py:28-40]()

## Training Process

### CQL Training Pipeline

```mermaid
graph TB
    subgraph "Training Setup"
        dataset["D4RL Dataset<br/>(qlearning_dataset)"]
        env["Gym Environment<br/>(evaluation)"]
        buffer["ReplayBuffer<br/>(offline data)"]
    end
    
    subgraph "Policy Components"
        actor_backbone["MLP<br/>(actor_backbone)"]
        critic_backbones["MLP<br/>(critic1/2_backbone)"]
        dist["TanhDiagGaussian<br/>(action distribution)"]
        actor["ActorProb"]
        critics["Critic1, Critic2"]
    end
    
    subgraph "CQL Policy Creation"
        cql_policy["CQLPolicy<br/>(main algorithm)"]
        optimizers["Actor/Critic Optimizers"]
        alpha_config["Alpha Configuration<br/>(entropy tuning)"]
    end
    
    subgraph "Training Loop"
        trainer["MFPolicyTrainer"]
        batch_sample["Sample Batch"]
        conservative_loss["Compute Conservative Loss"]
        policy_update["Update Actor/Critics"]
        evaluation["Environment Evaluation"]
    end
    
    dataset --> buffer
    buffer --> trainer
    env --> trainer
    
    actor_backbone --> actor
    critic_backbones --> critics
    dist --> actor
    
    actor --> cql_policy
    critics --> cql_policy
    optimizers --> cql_policy
    alpha_config --> cql_policy
    
    cql_policy --> trainer
    trainer --> batch_sample
    batch_sample --> conservative_loss
    conservative_loss --> policy_update
    policy_update --> evaluation
    evaluation --> trainer
```

**Sources:** [run_example/run_cql.py:59-165](), [offlinerlkit/policy/model_based/combo.py:110-241]()

### Conservative Loss Computation Flow

```mermaid
graph TB
    subgraph "Input Batch Processing"
        batch["Training Batch<br/>(obss, actions, rewards)"]
        repeat_actions["num_repeat_actions<br/>(expand for sampling)"]
        tmp_obss["Expanded Observations<br/>(batch_size * num_repeat)"]
    end
    
    subgraph "Q-Value Sampling"
        pi_actions["Policy Actions<br/>(current policy)"]
        random_actions["Random Actions<br/>(uniform sampling)"]
        next_pi_actions["Next Policy Actions<br/>(target computation)"]
        
        q_pi["Q(s, π(s))"]
        q_random["Q(s, a_random)"]
        q_next_pi["Q(s', π(s'))"]
    end
    
    subgraph "Conservative Loss"
        cat_q["Concatenated Q-values<br/>[q_pi, q_next_pi, q_random]"]
        logsumexp_term["log Σ exp(Q/temp) * temp"]
        dataset_q["Q(s, a_dataset)"]
        conservative_loss["cql_weight * (logsumexp - dataset_q)"]
    end
    
    subgraph "Final Loss"
        td_loss["TD Loss<br/>(standard critic loss)"]
        total_loss["TD Loss + Conservative Loss"]
    end
    
    batch --> repeat_actions
    repeat_actions --> tmp_obss
    
    tmp_obss --> pi_actions
    tmp_obss --> random_actions
    tmp_obss --> next_pi_actions
    
    pi_actions --> q_pi
    random_actions --> q_random
    next_pi_actions --> q_next_pi
    
    q_pi --> cat_q
    q_random --> cat_q
    q_next_pi --> cat_q
    
    cat_q --> logsumexp_term
    batch --> dataset_q
    logsumexp_term --> conservative_loss
    dataset_q --> conservative_loss
    
    batch --> td_loss
    td_loss --> total_loss
    conservative_loss --> total_loss
```

**Sources:** [offlinerlkit/policy/model_based/combo.py:169-203]()

## Usage Examples

### Basic CQL Training

The primary entry point for CQL training is through the example script:

```bash
python run_example/run_cql.py --task hopper-medium-v2 --cql-weight 5.0
```

### Policy Instantiation

```python
# From run_cql.py training setup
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
    max_q_backup=args.max_q_backup,
    deterministic_backup=args.deterministic_backup,
    with_lagrange=args.with_lagrange,
    lagrange_threshold=args.lagrange_threshold,
    cql_alpha_lr=args.cql_alpha_lr,
    num_repeart_actions=args.num_repeat_actions
)
```

### Integration with Model-Based Methods

CQL serves as the base class for COMBO (Conservative Offline Model-Based Policy Optimization), demonstrating its extensibility:

```python
# From combo.py
class COMBOPolicy(CQLPolicy):
    def __init__(self, dynamics, ...):
        super().__init__(...)  # Inherits CQL functionality
        self.dynamics = dynamics  # Adds model-based components
```

**Sources:** [run_example/run_cql.py:109-128](), [offlinerlkit/policy/model_based/combo.py:13-61]()

### Recommended Hyperparameters

For D4RL-Gym tasks, the suggested configuration is:
- `cql_weight`: 5.0 
- `temperature`: 1.0
- Standard SAC hyperparameters for actor/critic learning rates

For AntMaze environments, reward normalization is applied: `(rewards - 0.5) * 4.0`

**Sources:** [run_example/run_cql.py:20-23](), [run_example/run_cql.py:63-65]()

---

