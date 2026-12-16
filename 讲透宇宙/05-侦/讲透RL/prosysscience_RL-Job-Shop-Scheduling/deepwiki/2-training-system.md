<!-- source: DeepWiki mcp.deepwiki.com · repo prosysscience/RL-Job-Shop-Scheduling · page 2 Training System · fetched 2026-12-07 -->

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [JSS/default_config.py](JSS/default_config.py)
- [JSS/main.py](JSS/main.py)

</details>



## Purpose and Scope

The Training System is the core component that implements the reinforcement learning approach to solving the Job Shop Scheduling (JSS) problem. This document details how the system configures and uses Proximal Policy Optimization (PPO) to train an agent capable of making efficient scheduling decisions. 

This page focuses specifically on the training framework and process, including:
- The overall training architecture
- Configuration of the PPO trainer
- The main training loop implementation
- Integration with Ray for distributed training
- Weights & Biases (wandb) for experiment tracking

For details about the specific training loop, see [Main Training Loop](#2.1). For information about the environment being trained on, see [Environment](#3).

## Training System Architecture

The Training System orchestrates the entire reinforcement learning process for solving the Job Shop Scheduling problem. It handles the configuration of hyperparameters, initialization of the training environment, model setup, and execution of the training loop.

### Architecture Diagram

```mermaid
graph TD
    subgraph "Training System"
        TR["train_func()"] --> |"initializes"| CONFIG["Configuration"]
        TR --> |"initializes"| RAY["Ray"]
        TR --> |"registers"| MODEL["FCMaskedActionsModelTF"]
        TR --> |"creates"| PPO["PPOTrainer"]
        TR --> |"logs to"| WANDB["Weights & Biases"]
        
        CONFIG --> PPO
        MODEL --> PPO
        
        PPO --> |"trains on"| ENV["JSSEnv"]
        PPO --> |"uses"| CB["CustomCallbacks"]
        
        ENV --> |"provides observations"| PPO
        PPO --> |"takes actions"| ENV
        ENV --> |"provides rewards"| PPO
        
        CB --> |"calculates metrics"| WANDB
    end
    
    style TR fill:#f5f5f5,stroke:#333,stroke-width:1px
    style PPO fill:#f5f5f5,stroke:#333,stroke-width:1px
```

Sources: [JSS/main.py:61-158]()

### Training Process Flow

```mermaid
sequenceDiagram
    participant TF as train_func()
    participant W as wandb
    participant R as Ray
    participant MC as ModelCatalog
    participant PPO as PPOTrainer
    participant ENV as JSSEnv

    TF->>W: wandb.init(config=default_config)
    TF->>R: ray.init()
    TF->>TF: Set random seeds
    TF->>W: Extract config from wandb.config
    TF->>MC: Register FCMaskedActionsModelTF
    TF->>TF: Setup model and environment config
    TF->>TF: Setup learning rate & entropy schedules
    TF->>PPO: Create PPOTrainer(config)
    
    loop while training time limit not reached
        TF->>PPO: trainer.train()
        PPO->>ENV: Interact with environment
        ENV->>PPO: Provide observations, rewards
        PPO->>PPO: Update policy
        PPO->>TF: Return training results
        TF->>W: Log results to wandb
    end
```

Sources: [JSS/main.py:61-158]()

## PPO Training Configuration

The Training System uses a comprehensive configuration setup that defines the hyperparameters for the PPO algorithm, environment settings, and model architecture. The configuration is initialized with default values and can be tracked and modified through Weights & Biases.

### Key Configuration Parameters

| Parameter Category | Key Parameters | Description |
|---|---|---|
| **Environment** | `env`, `num_envs_per_worker` | Specification of the JSS environment and parallel environments per worker |
| **Model** | `layer_size`, `layer_nb`, `custom_model` | Neural network architecture parameters |
| **PPO Algorithm** | `lr`, `clip_param`, `vf_clip_param`, `kl_target` | Core PPO hyperparameters |
| **Training Process** | `num_workers`, `train_batch_size`, `sgd_minibatch_size` | Parameters controlling the training process |
| **Schedules** | `lr_schedule`, `entropy_coeff_schedule` | Learning rate and entropy coefficient decay schedules |

The default configuration is defined in the `train_func()` function:

```python
default_config = {
    'env': 'JSSEnv:jss-v1',
    'seed': 0,
    'framework': 'tf',
    'log_level': 'WARN',
    'num_gpus': 1,
    'instance_path': 'instances/ta41',
    # Many more parameters...
}
```

Sources: [JSS/main.py:62-102](), [JSS/default_config.py:5-41]()

### Configuration Setup Process

```mermaid
flowchart TD
    A["Initialize default_config"] --> B["Initialize wandb with config"]
    B --> C["Extract config from wandb.config"]
    C --> D["Register custom model"]
    D --> E["Setup model configuration"]
    E --> F["Setup environment configuration"]
    F --> G["Apply common config"]
    G --> H["Setup learning rate schedule"]
    H --> I["Setup entropy coefficient schedule"]
    I --> J["Create PPOTrainer with final config"]
```

Sources: [JSS/main.py:104-148]()

## Main Training Loop

The main training loop is implemented in the `train_func()` function in `main.py`. It initializes the training environment, sets up the PPO trainer, and runs the training iterations while logging results to Weights & Biases.

### Key Components of Training Loop

```mermaid
graph TD
    subgraph "Main Training Loop"
        INIT["Initialize environment & trainer"] --> TRAIN["Run trainer.train()"]
        TRAIN --> PROCESS["Process training results"]
        PROCESS --> LOG["Log to wandb"]
        LOG --> CHECK["Check time limit"]
        CHECK -->|"Not reached"| TRAIN
        CHECK -->|"Reached"| END["End training"]
    end
```

Sources: [JSS/main.py:147-155]()

The core training loop executes the `trainer.train()` method repeatedly until a time limit is reached. After each training iteration, the results are processed and logged to Weights & Biases:

```python
while start_time + stop['time_total_s'] > time.time():
    result = trainer.train()
    result = wandb_tune._clean_log(result)
    log, config_update = _handle_result(result)
    wandb.log(log)
```

Sources: [JSS/main.py:149-154]()

## Integration with Ray and Weights & Biases

The Training System leverages two key external systems:

1. **Ray** - For distributed training across multiple workers
2. **Weights & Biases** - For experiment tracking and visualization

### Ray Integration

Ray is initialized at the beginning of the training process to enable distributed training. The PPO trainer is created using Ray's RLlib framework, which handles the distribution of training across multiple workers.

```python
ray.init()
# ... configuration setup ...
trainer = PPOTrainer(config=config)
```

Sources: [JSS/main.py:105](), [JSS/main.py:148]()

### Weights & Biases Integration

Weights & Biases (wandb) is used for experiment tracking and visualization. The system initializes wandb with the configuration parameters, and logs training results after each iteration:

```python
wandb.init(config=default_config)
# ... training loop ...
wandb.log(log)
```

The `_handle_result` function processes the training results before logging them to wandb, separating configuration updates from metrics:

```mermaid
flowchart TD
    A["Training result"] --> B["_handle_result()"]
    B --> C["Extract config updates"]
    B --> D["Extract metrics"]
    C --> E["Update wandb.config"]
    D --> F["Log metrics with wandb.log()"]
```

Sources: [JSS/main.py:38-58](), [JSS/main.py:104](), [JSS/main.py:153]()

## Model Registration and Configuration

The Training System registers a custom model, `FCMaskedActionsModelTF`, which is specially designed to handle action masking for the JSS problem:

```python
ModelCatalog.register_custom_model("fc_masked_model_tf", FCMaskedActionsModelTF)

config['model'] = {
    "fcnet_activation": "relu",
    "custom_model": "fc_masked_model_tf",
    'fcnet_hiddens': [config['layer_size'] for k in range(config['layer_nb'])],
    "vf_share_layers": False,
}
```

This model configuration specifies:
- ReLU activation function
- Custom model class for action masking
- Network architecture with configurable layer size and depth
- Separate networks for policy and value function

Sources: [JSS/main.py:112-119]()

---

