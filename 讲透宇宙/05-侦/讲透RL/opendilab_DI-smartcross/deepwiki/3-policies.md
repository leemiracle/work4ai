<!-- source: DeepWiki mcp.deepwiki.com · repo opendilab/DI-smartcross · page 3 Policies · fetched 2026-12-07 -->

# Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md](.github/ISSUE_TEMPLATE/ISSUE_TEMPLATE_1.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.style.yapf](.style.yapf)
- [entry/cityflow_eval](entry/cityflow_eval)
- [entry/sumo_eval](entry/sumo_eval)
- [format.sh](format.sh)
- [smartcross/policy/__init__.py](smartcross/policy/__init__.py)
- [smartcross/policy/default_policy.py](smartcross/policy/default_policy.py)

</details>



This page provides an overview of the policy system in DI-smartcross, which implements decision-making strategies for traffic signal control. Policies determine which traffic signal phases to activate at each decision point based on observed traffic conditions.

For detailed information about baseline policies (RandomPolicy, FixedPolicy), see [Baseline Policies](#3.1). For RL algorithm implementations (DQN, PPO, Rainbow), see [RL Policies](#3.2). For neural network model architectures, see [Model Architectures](#3.3).

For information about how policies are configured, see [Policy Configuration](#5.3). For training pipelines that use these policies, see [Training Pipeline](#4.1).

## Policy Types

DI-smartcross supports two categories of policies:

| Policy Category | Implementations | Purpose | Use Case |
|-----------------|-----------------|---------|----------|
| **Baseline Policies** | `RandomPolicy`, `FixedPolicy` | Simple heuristic strategies | Benchmarking, baseline comparison |
| **RL Policies** | `DQN`, `PPO`, `Rainbow` | Learned neural network policies | Adaptive traffic control, optimization |

**Baseline policies** provide deterministic or random control strategies that require no training. They serve as performance baselines for comparing learned policies.

**RL policies** use deep reinforcement learning algorithms from DI-engine to learn optimal control strategies through interaction with traffic simulation environments.

Sources: [smartcross/policy/default_policy.py:10-90](), [entry/sumo_eval:19-50]()

## Policy Integration Architecture

```mermaid
graph TB
    subgraph "DI-engine Framework"
        PolicyRegistry["POLICY_REGISTRY"]
        CreatePolicy["create_policy()"]
        DIEnginePolicy["DI-engine Policy Base"]
    end
    
    subgraph "DI-smartcross Policies"
        RandomPolicy["RandomPolicy<br/>@register('smartcross_random')"]
        FixedPolicy["FixedPolicy<br/>@register('smartcross_fix')"]
        DQNPolicy["DQN Policy<br/>via DI-engine"]
        PPOPolicy["PPO Policy<br/>via DI-engine"]
        RainbowPolicy["Rainbow Policy<br/>via DI-engine"]
    end
    
    subgraph "Environment System"
        EnvManager["Environment Manager"]
        ActionSpace["action_space<br/>MultiDiscrete"]
        ObsSpace["observation_space"]
    end
    
    subgraph "Execution Components"
        Collector["Collector<br/>data collection"]
        Learner["Learner<br/>policy updates"]
        Evaluator["Evaluator<br/>performance assessment"]
    end
    
    PolicyRegistry --> RandomPolicy
    PolicyRegistry --> FixedPolicy
    CreatePolicy --> DQNPolicy
    CreatePolicy --> PPOPolicy
    CreatePolicy --> RainbowPolicy
    
    DIEnginePolicy --> DQNPolicy
    DIEnginePolicy --> PPOPolicy
    DIEnginePolicy --> RainbowPolicy
    
    ActionSpace --> RandomPolicy
    ActionSpace --> FixedPolicy
    
    RandomPolicy --> Evaluator
    FixedPolicy --> Evaluator
    DQNPolicy --> Collector
    DQNPolicy --> Learner
    DQNPolicy --> Evaluator
    PPOPolicy --> Collector
    PPOPolicy --> Learner
    PPOPolicy --> Evaluator
    RainbowPolicy --> Collector
    RainbowPolicy --> Learner
    RainbowPolicy --> Evaluator
    
    Collector --> EnvManager
    Evaluator --> EnvManager
```

**Diagram: Policy Integration in DI-smartcross**

Policies integrate with the system through two paths:

1. **Baseline policies** (`RandomPolicy`, `FixedPolicy`) are registered directly with `POLICY_REGISTRY` and instantiated with the environment's action space
2. **RL policies** are created through DI-engine's `create_policy()` function, which handles neural network instantiation and training infrastructure

All policies interact with the `Environment Manager` through the `Collector` (for training) and `Evaluator` (for assessment).

Sources: [smartcross/policy/default_policy.py:10-90](), [entry/sumo_eval:36-49](), [entry/cityflow_eval:36-48]()

## Policy Interface

### Common Methods

All policies implement a common interface for interaction with the environment system:

| Method | Signature | Purpose | Required |
|--------|-----------|---------|----------|
| `__init__()` | `__init__(act_space)` or via config | Initialize policy with action space or configuration | Yes |
| `forward()` | `forward(data: Dict) -> Dict[int, Dict]` | Generate actions for given observations | Yes |
| `reset()` | `reset(*args, **kwargs) -> None` | Reset internal state between episodes | Yes |
| `default_config()` | `default_config() -> EasyDict` | Return default configuration | Baseline only |
| `load_state_dict()` | `load_state_dict(state_dict)` | Load trained model weights | RL only |

### Forward Method Contract

The `forward()` method receives a dictionary mapping environment IDs to observation data and returns a dictionary mapping environment IDs to action dictionaries:

```python
# Input format
data = {
    env_id_0: {'obs': observation_tensor, ...},
    env_id_1: {'obs': observation_tensor, ...},
}

# Output format
output = {
    env_id_0: {'action': [torch.LongTensor([action_0]), ...]},
    env_id_1: {'action': [torch.LongTensor([action_1]), ...]},
}
```

Each action is a list of `torch.LongTensor` values, one per traffic signal (crossing). The action values correspond to phase indices in the environment's action space.

Sources: [smartcross/policy/default_policy.py:26-32](), [smartcross/policy/default_policy.py:77-83]()

## Policy Lifecycle

```mermaid
sequenceDiagram
    participant Entry as "Entry Point<br/>(sumo_train/eval)"
    participant Registry as "POLICY_REGISTRY"
    participant CreatePol as "create_policy()"
    participant Policy as "Policy Instance"
    participant EnvMgr as "Environment Manager"
    participant Worker as "Collector/Evaluator"
    
    Note over Entry,Worker: Initialization Phase
    Entry->>Entry: "Parse args & config"
    alt Baseline Policy (random/fix)
        Entry->>EnvMgr: "get action_space"
        EnvMgr-->>Entry: "MultiDiscrete action_space"
        Entry->>Registry: "Policy = POLICY_REGISTRY['smartcross_random/fix']"
        Registry-->>Entry: "Policy class"
        Entry->>Policy: "policy = Policy(action_space)"
    else RL Policy (dqn/ppo/rainbow)
        Entry->>CreatePol: "create_policy(cfg.policy)"
        CreatePol-->>Entry: "policy instance"
        opt Load Checkpoint
            Entry->>Policy: "policy.load_state_dict(state_dict)"
        end
        Entry->>Policy: "policy = policy.eval_mode"
    end
    
    Note over Entry,Worker: Episode Execution
    Entry->>Worker: "Create Collector/Evaluator(policy)"
    Worker->>Policy: "reset()"
    loop Each Decision Step
        Worker->>EnvMgr: "Get observations"
        EnvMgr-->>Worker: "obs_dict"
        Worker->>Policy: "forward(obs_dict)"
        Policy->>Policy: "Process observations"
        Policy-->>Worker: "action_dict"
        Worker->>EnvMgr: "step(actions)"
        EnvMgr-->>Worker: "next_obs, reward, done"
    end
    
    Note over Entry,Worker: Cleanup Phase
    Worker->>Worker: "Aggregate metrics"
    Worker->>Entry: "Return eval_reward"
    Entry->>EnvMgr: "close()"
```

**Diagram: Policy Lifecycle During Evaluation**

The lifecycle differs between baseline and RL policies:

1. **Baseline policies** are instantiated directly with the action space from the environment
2. **RL policies** are created through DI-engine's factory pattern and optionally loaded from checkpoints
3. Both types implement the same `forward()` interface for generating actions
4. The `reset()` method is called at the start of each episode to clear internal state

Sources: [entry/sumo_eval:36-60](), [entry/cityflow_eval:36-53]()

## Policy Selection in Entry Points

### Command-Line Policy Selection

Entry points support policy selection via command-line arguments:

```bash
# SUMO evaluation with different policies
python entry/sumo_eval -e env_config.yaml -p random    # RandomPolicy
python entry/sumo_eval -e env_config.yaml -p fix       # FixedPolicy
python entry/sumo_eval -e env_config.yaml -p dqn       # DQN (RL)
python entry/sumo_eval -e env_config.yaml -p rainbow   # Rainbow (RL)
python entry/sumo_eval -e env_config.yaml -p ppo       # PPO (RL)

# CityFlow evaluation
python entry/cityflow_eval -e env_config.json -p fix   # FixedPolicy
python entry/cityflow_eval -e env_config.json -p dqn   # DQN (RL)
python entry/cityflow_eval -e env_config.json -p ppo   # PPO (RL)
```

### Policy Type Configuration

The policy type is set through configuration merging:

| Policy Type | Config Modification | Creation Method |
|-------------|---------------------|-----------------|
| `random` | `create_config.policy['type'] = 'smartcross_random'` | Direct instantiation |
| `fix` | `create_config.policy['type'] = 'smartcross_fix'` | Direct instantiation |
| `dqn` | Uses config from file | `create_policy()` |
| `ppo` | Uses config from file | `create_policy()` |
| `rainbow` | Uses config from file | `create_policy()` |

Sources: [entry/sumo_eval:19-50](), [entry/cityflow_eval:17-48]()

## Policy Registry System

### Registration Decorators

Baseline policies are registered with DI-engine's policy registry using decorators:

```python
@POLICY_REGISTRY.register('smartcross_random')
class RandomPolicy():
    # ... implementation
    
@POLICY_REGISTRY.register('smartcross_fix')
class FixedPolicy():
    # ... implementation
```

This registration allows policies to be instantiated by name through the configuration system. RL policies (DQN, PPO, Rainbow) are already registered within DI-engine and accessed through the standard `create_policy()` interface.

### Policy Discovery

The policy module exports baseline policies for easy access:

```python
from smartcross.policy import RandomPolicy, FixedPolicy
```

RL policies are accessed through DI-engine's policy creation system and do not require direct imports.

Sources: [smartcross/policy/default_policy.py:10-11](), [smartcross/policy/default_policy.py:54-55](), [smartcross/policy/__init__.py:1]()

## Code Entity Reference

```mermaid
graph LR
    subgraph "File: smartcross/policy/default_policy.py"
        RandomPolicyClass["RandomPolicy<br/>class (lines 11-38)"]
        FixedPolicyClass["FixedPolicy<br/>class (lines 55-89)"]
        GetRandomFunc["get_random_sample_func()<br/>function (lines 41-51)"]
    end
    
    subgraph "File: smartcross/policy/__init__.py"
        PolicyExports["Exports:<br/>RandomPolicy, FixedPolicy"]
    end
    
    subgraph "File: entry/sumo_eval"
        SumoEvalMain["main()<br/>function (lines 18-60)"]
        SumoEvalCLI["CLI parser<br/>(lines 64-76)"]
    end
    
    subgraph "File: entry/cityflow_eval"
        CFEvalMain["main()<br/>function (lines 17-53)"]
        CFEvalCLI["CLI parser<br/>(lines 57-68)"]
    end
    
    subgraph "External: DI-engine"
        DIRegistry["POLICY_REGISTRY"]
        DICreatePolicy["create_policy()"]
    end
    
    RandomPolicyClass --> PolicyExports
    FixedPolicyClass --> PolicyExports
    
    RandomPolicyClass -.registered with.-> DIRegistry
    FixedPolicyClass -.registered with.-> DIRegistry
    
    PolicyExports -.imported by.-> SumoEvalMain
    PolicyExports -.imported by.-> CFEvalMain
    
    DICreatePolicy -.used by.-> SumoEvalMain
    DICreatePolicy -.used by.-> CFEvalMain
    
    SumoEvalCLI --> SumoEvalMain
    CFEvalCLI --> CFEvalMain
```

**Diagram: Code Entity Mapping for Policy System**

This diagram maps natural language concepts to specific code entities:

- **RandomPolicy class**: [smartcross/policy/default_policy.py:11-38]()
- **FixedPolicy class**: [smartcross/policy/default_policy.py:55-89]()
- **Policy exports**: [smartcross/policy/__init__.py:1]()
- **SUMO evaluation entry point**: [entry/sumo_eval:18-60]()
- **CityFlow evaluation entry point**: [entry/cityflow_eval:17-53]()
- **Policy registry decorator**: [smartcross/policy/default_policy.py:10](), [smartcross/policy/default_policy.py:54]()

Sources: [smartcross/policy/default_policy.py:1-90](), [smartcross/policy/__init__.py:1](), [entry/sumo_eval:1-78](), [entry/cityflow_eval:1-69]()

## Multi-Environment Support

Policies in DI-smartcross operate across multiple parallel environments simultaneously. The `forward()` method receives observations from all active environment instances and returns actions for each:

```python
# Example: forward() with 3 parallel environments
data = {
    0: {'obs': env_0_observation},  # Environment 0
    1: {'obs': env_1_observation},  # Environment 1  
    2: {'obs': env_2_observation},  # Environment 2
}

output = policy.forward(data)
# Returns actions for all 3 environments
```

This batched processing is essential for efficient parallel training and evaluation. During training, the `Collector` typically manages 15 parallel environments ([Diagram 2 in high-level architecture]()), while the `Evaluator` uses a configurable number (default 1-5).

Sources: [smartcross/policy/default_policy.py:26-32](), [entry/sumo_eval:31-34]()

---

