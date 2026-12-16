<!-- source: DeepWiki mcp.deepwiki.com · repo ARISE-Initiative/robomimic · page 5 Algorithms · fetched 2026-11-13 -->

# Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/train_bc_rnn.py](examples/train_bc_rnn.py)
- [robomimic/algo/algo.py](robomimic/algo/algo.py)
- [robomimic/algo/hbc.py](robomimic/algo/hbc.py)
- [robomimic/algo/iris.py](robomimic/algo/iris.py)
- [robomimic/models/obs_nets.py](robomimic/models/obs_nets.py)

</details>



This page provides a comprehensive overview of the learning algorithms implemented in the robomimic framework. These algorithms are designed for learning robot policies from demonstration data, with various approaches ranging from simple behavioral cloning to more complex hierarchical and offline reinforcement learning methods.

For information about observation processing used by these algorithms, see [Observation Processing](#2). For details about training configuration and hyperparameter tuning, see [Training](#6).

## Algorithm Overview

Robomimic implements several families of imitation learning and offline reinforcement learning algorithms:

1. **Behavior Cloning (BC)** - Supervised learning algorithms that directly mimic demonstration data
2. **Hierarchical Algorithms** - Two-level approaches with a high-level planner and low-level actor
3. **Offline RL** - Value-based methods that learn from fixed datasets without additional environment interaction

All algorithms in robomimic follow a standardized interface, making it easy to switch between approaches while keeping the training pipeline consistent.

```mermaid
classDiagram
    class "Algo" {
        +process_batch_for_training()
        +train_on_batch()
        +log_info()
        +get_action()
        +serialize()
        +deserialize()
        +set_train()
        +set_eval()
        +reset()
    }
    
    "Algo" <|-- "BC Algorithms"
    "Algo" <|-- "Hierarchical Algorithms"
    "Algo" <|-- "Offline RL Algorithms"
    
    "BC Algorithms" <|-- "BC"
    "BC Algorithms" <|-- "BC-RNN"
    
    "Hierarchical Algorithms" <|-- "HBC"
    "Hierarchical Algorithms" <|-- "IRIS"
    
    "Offline RL Algorithms" <|-- "BCQ"
    "Offline RL Algorithms" <|-- "CQL"
    "Offline RL Algorithms" <|-- "TD3-BC"
```

Sources: [examples/train_bc_rnn.py](), [robomimic/algo/hbc.py](), [robomimic/algo/iris.py]()

## Core Algorithm Interface

All algorithms in robomimic implement a common interface with these key methods:

| Method | Description |
|--------|-------------|
| `process_batch_for_training(batch)` | Processes input batch to prepare it for training |
| `train_on_batch(batch, epoch)` | Performs a training update on a batch of data |
| `log_info(info)` | Processes training info for logging |
| `get_action(obs_dict)` | Returns action for given observations (used during evaluation) |
| `serialize()` | Gets dictionary of current model parameters for saving |
| `deserialize(model_dict)` | Loads model from checkpoint |
| `set_train()` / `set_eval()` | Prepares networks for training or evaluation |
| `reset()` | Resets algorithm state for environment rollouts |

Sources: [examples/simple_train_loop.py:117-170](), [robomimic/algo/hbc.py:129-193]()

## Algorithm Training Flow

The training process follows a consistent pattern across all algorithms:

```mermaid
flowchart LR
    A["Dataset Batch"] --> B["process_batch_for_training"]
    B --> C["train_on_batch"]
    C --> D["Backpropagation"]
    D --> E["Model Update"]
    C --> F["log_info"]
    F --> G["Logged Metrics"]
```

Sources: [examples/simple_train_loop.py:117-170]()

## Behavior Cloning Algorithms

### BC (Behavior Cloning)

Basic supervised learning approach that directly learns a mapping from observations to actions by minimizing the error between predicted actions and demonstration actions.

### BC-RNN

Extension of BC that uses recurrent neural networks (LSTM/GRU) to capture temporal dependencies in the demonstration data. This allows the policy to maintain internal state and better handle partially observable environments.

#### BC-RNN Configuration Example

```
{
    "algo": {
        "optim_params": {
            "policy": {
                "learning_rate": {"initial": 1e-4, "decay_factor": 0.1, "epoch_schedule": []}
            }
        },
        "loss": {
            "l2_weight": 1.0,
            "l1_weight": 0.0,
            "cos_weight": 0.0
        },
        "actor_layer_dims": (),
        "rnn": {
            "enabled": true,
            "horizon": 10,
            "hidden_dim": 400,
            "rnn_type": "LSTM",
            "num_layers": 2
        },
        "gmm": {
            "enabled": true,
            "num_modes": 5,
            "min_std": 0.0001
        }
    }
}
```

Sources: [examples/train_bc_rnn.py:157-188]()

## Hierarchical Algorithms

Hierarchical algorithms decompose the policy into a high-level planner and a low-level actor.

```mermaid
flowchart TD
    subgraph "Hierarchical Policy"
        A["Observation"] --> B["Planner"]
        B --> C["Subgoal"]
        C --> D["Actor"]
        A --> D
        D --> E["Action"]
    end
```

### HBC (Hierarchical Behavior Cloning)

Hierarchical BC splits the policy into:
1. **Planner**: Generates subgoals (future observations) to reach
2. **Actor**: Conditioned on current observation and subgoal, produces actions to reach the subgoal

HBC operates in two modes:
- **Separate**: Planner and actor are trained independently using ground truth
- **Cascade**: Actor is trained using subgoals predicted by the planner

```mermaid
flowchart TB
    subgraph "HBC Architecture"
        obs["Observation"] --> planner["Planner Model"]
        planner --> subgoal["Subgoal (Future Observation)"]
        subgoal --> actor["Actor Model"]
        obs --> actor
        actor --> action["Action"]
    end
    
    subgraph "Planner Implementation"
        planner_in["Input"] --> encoder["VAE Encoder"]
        encoder --> latent["Latent Space"]
        latent --> decoder["Decoder"]
        decoder --> sg_out["Subgoal Output"]
    end
```

Sources: [robomimic/algo/hbc.py:38-169](), [robomimic/exps/templates/hbc.json:63-179]()

### IRIS (Implicit Reinforcement without Interaction at Scale)

IRIS enhances HBC by adding a value function to the planner component, allowing for improved subgoal selection:

1. **Value-Planner**: Combines a subgoal generator with a value function
   - Planner generates potential subgoals
   - Value function evaluates subgoals
2. **Actor**: Similar to HBC actor, takes current state and selected subgoal to produce actions

```mermaid
flowchart TD
    subgraph "IRIS Architecture"
        obs["Observation"] --> VP["Value Planner"]
        
        subgraph "Value Planner"
            P["Planner"] --> SG["Candidate Subgoals"]
            SG --> V["Value Function"]
            V --> Best["Best Subgoal Selection"]
        end
        
        VP --> subgoal["Selected Subgoal"]
        subgoal --> actor["Actor Model"]
        obs --> actor
        actor --> action["Action"]
    end
```

Sources: [robomimic/algo/iris.py:34-183](), [robomimic/exps/templates/iris.json:63-302]()

## Offline RL Algorithms

Offline RL algorithms learn from fixed datasets without additional environment interaction. These methods typically use value functions and action selection mechanisms.

### BCQ (Batch-Constrained Q-learning)

BCQ addresses the distributional shift problem in offline RL by constraining the policy to select actions close to the demonstration data.

### CQL (Conservative Q-Learning)

CQL learns conservative Q-functions by penalizing values of out-of-distribution state-action pairs.

### TD3-BC

Combines TD3 (Twin Delayed DDPG) with a BC regularization term to keep the policy close to the demonstration data.

#### TD3-BC Configuration Example

```
{
    "algo": {
        "alpha": 2.5,           // Weight for BC regularization
        "discount": 0.99,
        "target_tau": 0.005,    // Target network update rate
        "critic": {
            "ensemble": {
                "n": 2,         // Twin critics
                "weight": 1.0
            },
            "layer_dims": [256, 256]
        },
        "actor": {
            "update_freq": 2,   // Delayed policy updates
            "noise_std": 0.2,
            "noise_clip": 0.5,
            "layer_dims": [256, 256]
        }
    }
}
```

Sources: [robomimic/exps/templates/td3_bc.json:63-116]()

## Algorithm Selection Guide

Choosing the right algorithm depends on your task requirements:

| Algorithm | When to Use |
|-----------|-------------|
| BC        | Simple tasks with clear demonstrations |
| BC-RNN    | Tasks requiring memory or temporal reasoning |
| HBC       | Long-horizon tasks that benefit from planning |
| IRIS      | Complex tasks requiring both planning and value estimation |
| BCQ/CQL/TD3-BC | Tasks where demonstrations are suboptimal and policy improvement is needed |

## Algorithm Registration and Factory Pattern

Robomimic uses a factory pattern to instantiate algorithm objects. Algorithms register themselves in the framework using decorators.

```mermaid
flowchart LR
    config["Algorithm Config"] --> factory["algo_factory()"]
    factory --> BC["BC Algorithm"]
    factory --> HBC["HBC Algorithm"]
    factory --> IRIS["IRIS Algorithm"]
    factory --> TD3-BC["TD3-BC Algorithm"]
```

For example, HBC registers its factory function:

```python
@register_algo_factory_func("hbc")
def algo_config_to_class(algo_config):
    pol_cls, _ = algo_name_to_factory_func("bc")(algo_config.actor)
    plan_cls, _ = algo_name_to_factory_func("gl")(algo_config.planner)
    return HBC, dict(policy_algo_class=pol_cls, planner_algo_class=plan_cls)
```

Sources: [robomimic/algo/hbc.py:21-35](), [robomimic/algo/iris.py:16-31]()

## Hierarchical Algorithm Components

### Planner

The planner component in hierarchical algorithms generates subgoals (future observations) for the actor to reach.

#### GL (Goal Learning) Planner

Used in HBC, the GL planner can be either:
1. **AE-based**: Simple autoencoder that directly maps current observations to future observations
2. **VAE-based**: Variational autoencoder that introduces a stochastic latent space for modeling multiple possible futures

```
{
    "subgoal_horizon": 10,
    "ae": {
        "planner_layer_dims": [300, 400]
    },
    "vae": {
        "enabled": true,
        "latent_dim": 16,
        "kl_weight": 1.0,
        "encoder_layer_dims": [300, 400],
        "decoder_layer_dims": [300, 400]
    }
}
```

Sources: [robomimic/exps/templates/gl.json:76-117]()

### Actor

The actor component takes current observations and (in hierarchical algorithms) subgoals to produce actions.

In HBC/IRIS, the actor is typically a BC-RNN model that can track progress toward the provided subgoal.

### Value Function (IRIS)

In IRIS, the value function evaluates candidate subgoals and selects the most promising one based on expected return.

## Training and Evaluation

During training, algorithms process batches of demonstration data:

```python
# Process batch for training
input_batch = model.process_batch_for_training(batch)

# Forward and backward pass
info = model.train_on_batch(batch=input_batch, epoch=epoch, validate=False)

# Record loss information
step_log = model.log_info(info)
```

During evaluation/rollouts, algorithms use their `get_action` method to interact with environments:

```python
action = model.get_action(obs_dict=obs_dict, goal_dict=goal_dict)
```

In hierarchical algorithms like HBC and IRIS, the evaluation process involves:
1. Periodically generating new subgoals using the planner
2. Using the actor to produce actions conditioned on the current subgoal

Sources: [examples/simple_train_loop.py:156-165](), [robomimic/algo/hbc.py:302-318]()

---

