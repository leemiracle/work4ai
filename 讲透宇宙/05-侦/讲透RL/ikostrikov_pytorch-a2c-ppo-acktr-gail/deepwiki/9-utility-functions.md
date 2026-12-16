<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a2c-ppo-acktr-gail · page 9 Utility Functions · fetched 2026-12-07 -->

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [a2c_ppo_acktr/utils.py](a2c_ppo_acktr/utils.py)

</details>



This document covers the various utility functions and helper classes used throughout the codebase. These utilities provide common functionality related to environment handling, neural network initialization, learning rate scheduling, and file management. For information about the core algorithms, see [Reinforcement Learning Algorithms](#5).

## Overview of Utility Functions

The utility functions in this codebase are organized into several categories:

1. Environment-related utilities
2. Neural network utilities
3. Optimization utilities
4. File management utilities

The following diagram shows how these utilities fit into the larger system:

```mermaid
graph TD
    subgraph "Utility Functions"
        direction TB
        envUtils["Environment Utilities"]
        nnUtils["Neural Network Utilities"]
        optUtils["Optimization Utilities"]
        fileUtils["File Management Utilities"]
    end
    
    subgraph "Main Components"
        training["Training Loop"]
        envs["Environment System"]
        policy["Policy Models"]
        algo["RL Algorithms"]
    end
    
    envUtils -->|"supports"| envs
    nnUtils -->|"supports"| policy
    optUtils -->|"supports"| algo
    fileUtils -->|"supports"| training
    
    envs -->|"interacts with"| training
    policy -->|"used by"| training
    algo -->|"optimizes"| policy
```

Sources: [a2c_ppo_acktr/utils.py]()

## Environment-related Utilities

These utilities help interact with and manage the environment wrappers in the system.

### get_render_func

The `get_render_func` function retrieves the render function from a potentially nested environment structure:

```mermaid
graph TD
    A["get_render_func(venv)"] -->|"if has envs attribute"| B["return venv.envs[0].render"]
    A -->|"if has venv attribute"| C["get_render_func(venv.venv)"]
    A -->|"if has env attribute"| D["get_render_func(venv.env)"]
    A -->|"otherwise"| E["return None"]
```

This function is used primarily for visualization purposes, such as in `enjoy.py` when rendering trained agents.

Sources: [a2c_ppo_acktr/utils.py:11-19]()

### get_vec_normalize

The `get_vec_normalize` function finds the `VecNormalize` wrapper in a potentially nested environment structure:

```mermaid
graph TD
    A["get_vec_normalize(venv)"] -->|"if is VecNormalize"| B["return venv"]
    A -->|"if has venv attribute"| C["get_vec_normalize(venv.venv)"]
    A -->|"otherwise"| D["return None"]
```

This function is important for accessing the normalization statistics when loading saved models, ensuring that observations and rewards are normalized consistently.

Sources: [a2c_ppo_acktr/utils.py:22-28]()

## Neural Network Utilities

These utilities assist with neural network operations and initialization.

### AddBias Class

The `AddBias` class is a custom PyTorch module that adds a bias term to input tensors:

```mermaid
classDiagram
    class AddBias {
        +__init__(bias)
        +forward(x)
        -_bias: nn.Parameter
    }
    
    nn.Module <|-- AddBias
```

The `AddBias` class handles both 2D inputs (batch, features) and 4D inputs (batch, channels, height, width), making it versatile for different network architectures. It's specifically designed for use in the KFAC optimizer implementation.

Sources: [a2c_ppo_acktr/utils.py:32-43]()

### init Function

The `init` function provides a clean way to initialize neural network modules:

```mermaid
graph LR
    A["init(module, weight_init, bias_init, gain)"] --> B["Apply weight_init to module.weight"]
    A --> C["Apply bias_init to module.bias"]
    A --> D["Return initialized module"]
```

This function is commonly used when creating policy networks to ensure proper weight initialization, which is crucial for effective training.

Sources: [a2c_ppo_acktr/utils.py:53-56]()

## Optimization Utilities

### update_linear_schedule

The `update_linear_schedule` function implements a linear learning rate decay:

```mermaid
graph TD
    A["update_linear_schedule(optimizer, epoch, total_num_epochs, initial_lr)"] --> B["Calculate new learning rate"]
    B --> C["lr = initial_lr - (initial_lr * (epoch / total_num_epochs))"]
    C --> D["Update lr in all optimizer param_groups"]
```

This function is used during training to gradually reduce the learning rate over time, which often helps with convergence and stability.

Sources: [a2c_ppo_acktr/utils.py:46-50]()

## File Management Utilities

### cleanup_log_dir

The `cleanup_log_dir` function manages the log directory for training runs:

```mermaid
graph TD
    A["cleanup_log_dir(log_dir)"] --> B["Try to create log_dir"]
    B -->|"directory already exists"| C["Find all .monitor.csv files"]
    C --> D["Remove all found monitor files"]
    B -->|"directory created"| E["Directory is ready for new logs"]
```

This function ensures that the log directory is available and clean before starting a new training run. It specifically removes monitor CSV files from previous runs to prevent data confusion.

Sources: [a2c_ppo_acktr/utils.py:59-65]()

## Integration with the Codebase

The following diagram shows how these utility functions are integrated with the main components of the codebase:

```mermaid
graph TD
    subgraph "Main Training Flow"
        main["main.py"] --> training["Training Loop"]
        training --> envSetup["Environment Setup"]
        training --> policyInit["Policy Initialization"]
        training --> optSetup["Optimizer Setup"]
        training --> logging["Logging"]
    end
    
    subgraph "Utility Functions"
        get_render_func["get_render_func()"]
        get_vec_normalize["get_vec_normalize()"]
        AddBias["AddBias class"]
        init["init()"]
        update_linear_schedule["update_linear_schedule()"]
        cleanup_log_dir["cleanup_log_dir()"]
    end
    
    envSetup -->|"uses"| get_render_func
    envSetup -->|"uses"| get_vec_normalize
    policyInit -->|"uses"| init
    policyInit -->|"uses"| AddBias
    optSetup -->|"uses"| update_linear_schedule
    logging -->|"uses"| cleanup_log_dir
```

Sources: [a2c_ppo_acktr/utils.py]()

## Usage Examples

| Utility Function | Typical Usage Context | Purpose |
|------------------|------------------------|---------|
| `get_render_func` | Agent visualization in `enjoy.py` | Retrieve the render function to display agent behavior |
| `get_vec_normalize` | Loading saved models | Access normalization statistics for consistent environment interaction |
| `AddBias` | KFAC optimizer implementation | Add bias terms to network outputs in a way that's compatible with KFAC |
| `init` | Policy network creation | Initialize network weights and biases with specified initializers |
| `update_linear_schedule` | During training | Implement learning rate decay for stable optimization |
| `cleanup_log_dir` | Before training starts | Prepare logging directory for new training run |

Sources: [a2c_ppo_acktr/utils.py]()

These utility functions, while simple individually, provide important infrastructure for the reinforcement learning algorithms in this codebase. They handle common tasks that would otherwise require repetitive code throughout the system, promoting code reuse and maintainability.