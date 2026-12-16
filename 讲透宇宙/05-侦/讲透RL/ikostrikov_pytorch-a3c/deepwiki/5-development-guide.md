<!-- source: DeepWiki mcp.deepwiki.com · repo ikostrikov/pytorch-a3c · page 5 Development Guide · fetched 2026-12-07 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE.md](LICENSE.md)
- [images/PongReward.png](images/PongReward.png)

</details>



This guide provides essential information for developers working with or contributing to the pytorch-a3c codebase. It covers project structure, configuration management, development workflows, and code organization patterns specific to this asynchronous reinforcement learning implementation.

For information about the overall system architecture, see [System Architecture](#2). For details about running the system, see [Getting Started](#1.1).

## Project Structure and Organization

The pytorch-a3c codebase follows a modular architecture designed around the A3C algorithm's multiprocess requirements. Understanding the file organization and key code entities is essential for effective development.

### Core File Structure

```mermaid
graph TB
    subgraph "Entry Points"
        MAIN["main.py"]
        TRAIN["train.py"] 
        TEST["test.py"]
    end
    
    subgraph "Core Components"
        MODEL["model.py<br/>ActorCritic class"]
        ENVS["envs.py<br/>create_atari_env()"]
        OPTIM["my_optim.py<br/>SharedAdam class"]
    end
    
    subgraph "Project Configuration"
        LICENSE["LICENSE.md"]
        GITIGNORE[".gitignore"]
    end
    
    MAIN --> TRAIN
    MAIN --> TEST
    TRAIN --> MODEL
    TRAIN --> ENVS
    TRAIN --> OPTIM
    TEST --> MODEL
    TEST --> ENVS
    
    MODEL --> ENVS
```

**Key Code Entities by File:**

| File | Primary Classes/Functions | Purpose |
|------|---------------------------|---------|
| `main.py` | Process orchestration logic | Spawns training and evaluation processes |
| `train.py` | `ensure_shared_grads()` function | Core A3C training loop with gradient sharing |
| `test.py` | Evaluation loop | Continuous model performance monitoring |
| `model.py` | `ActorCritic` class | Neural network architecture |
| `envs.py` | `create_atari_env()`, `wrap_deepmind()` | Environment preprocessing pipeline |
| `my_optim.py` | `SharedAdam` class | Multiprocess-safe optimizer |

Sources: [LICENSE.md:1-22](), [.gitignore:1-3]()

## Configuration Management

The A3C implementation uses command-line arguments for configuration, with parameters flowing through the multiprocess architecture via shared memory and process arguments.

### Configuration Flow

```mermaid
graph LR
    subgraph "Configuration Sources"
        CLI["Command Line Arguments"]
        DEFAULTS["Default Values"]
    end
    
    subgraph "main.py Processing"
        PARSER["argparse.ArgumentParser"]
        ARGS["args object"]
    end
    
    subgraph "Process Distribution"
        TRAIN_ARGS["train.py arguments"]
        TEST_ARGS["test.py arguments"]
        SHARED_PARAMS["Shared Model Parameters"]
    end
    
    subgraph "Runtime Configuration"
        ENV_CONFIG["Environment Setup"]
        MODEL_CONFIG["ActorCritic Configuration"]
        OPTIM_CONFIG["SharedAdam Configuration"]
    end
    
    CLI --> PARSER
    DEFAULTS --> PARSER
    PARSER --> ARGS
    ARGS --> TRAIN_ARGS
    ARGS --> TEST_ARGS
    ARGS --> SHARED_PARAMS
    
    TRAIN_ARGS --> ENV_CONFIG
    TRAIN_ARGS --> MODEL_CONFIG
    TRAIN_ARGS --> OPTIM_CONFIG
    TEST_ARGS --> ENV_CONFIG
```

**Key Configuration Parameters:**

- **Environment**: `--env-name`, `--num-stack` for frame stacking
- **Training**: `--lr` (learning rate), `--num-processes`, `--num-steps`
- **Algorithm**: `--gamma` (discount factor), `--tau` (GAE parameter)
- **Architecture**: LSTM hidden size, convolutional layer configuration

Sources: System architecture diagrams, inferred from A3C implementation patterns

## Development Workflow

### Local Development Setup

The multiprocess nature of A3C requires careful consideration of shared memory and process synchronization during development.

```mermaid
graph TB
    subgraph "Development Environment"
        SETUP["Development Setup"]
        DEPS["Install Dependencies<br/>torch, gym, etc."]
        VERIFY["Verify GPU/CPU Config"]
    end
    
    subgraph "Code Modification Workflow"
        EDIT["Edit Source Files"]
        SHARED_MEM["Consider Shared Memory Impact"]
        SYNC["Check Process Synchronization"]
    end
    
    subgraph "Testing and Debugging"
        SINGLE["Single Process Testing"]
        MULTI["Multiprocess Testing"]
        DEBUG["Debug Shared State Issues"]
    end
    
    SETUP --> DEPS
    DEPS --> VERIFY
    VERIFY --> EDIT
    
    EDIT --> SHARED_MEM
    SHARED_MEM --> SYNC
    SYNC --> SINGLE
    SINGLE --> MULTI
    MULTI --> DEBUG
    
    DEBUG --> EDIT
```

**Critical Development Considerations:**

1. **Shared Memory Safety**: Changes to `model.py` `ActorCritic` class affect all processes
2. **Gradient Sharing**: Modifications to `train.py` must preserve `ensure_shared_grads()` functionality
3. **Process Coordination**: `main.py` orchestration logic requires careful testing with multiple processes

### Code Modification Patterns

**For Model Changes:**
- Modify `ActorCritic.__init__()` for architecture changes
- Update forward pass while maintaining actor/critic head outputs
- Test with single process before multiprocess validation

**For Training Logic:**
- Preserve `ensure_shared_grads()` calls in `train.py`
- Maintain compatibility with `SharedAdam.step()` in `my_optim.py`
- Verify GAE computation remains mathematically correct

**For Environment Integration:**
- Extend `create_atari_env()` in `envs.py` for new environments
- Maintain frame preprocessing pipeline compatibility
- Ensure observation space consistency across processes

Sources: Inferred from multiprocess A3C architecture patterns

## Debugging and Performance Considerations

### Common Development Issues

| Issue Category | Symptoms | Key Files to Check |
|----------------|----------|-------------------|
| Shared Memory Corruption | Inconsistent training, crashes | `main.py`, `my_optim.py` |
| Gradient Synchronization | Poor convergence, silent failures | `train.py` `ensure_shared_grads()` |
| Environment Preprocessing | Unexpected observations, performance drops | `envs.py` preprocessing pipeline |
| Process Deadlocks | Training hangs, resource locks | `main.py` process spawning logic |

### Performance Optimization Guidelines

**Memory Management:**
- Monitor shared memory usage in `SharedAdam.state`
- Optimize frame preprocessing in `envs.py`
- Consider LSTM hidden state management in `model.py`

**Multiprocess Efficiency:**
- Balance `--num-processes` with available CPU cores
- Optimize `--num-steps` for gradient update frequency
- Monitor process communication overhead

**Model Architecture:**
- Tune convolutional layer configurations in `ActorCritic`
- Adjust LSTM hidden dimensions for memory requirements
- Balance actor/critic head complexity

Sources: [.gitignore:1-3](), multiprocess architecture considerations

## Code Style and Conventions

### Naming Conventions

The codebase follows specific patterns for multiprocess coordination:

- **Shared Resources**: Prefixed with `shared_` (e.g., `shared_model`)
- **Process Functions**: Named by role (e.g., `train()`, `test()`)
- **Configuration**: Lowercase with underscores (e.g., `num_processes`)

### Import Organization

Standard import structure observed:
```
torch imports
gym/atari imports  
local module imports (model, envs, my_optim)
```

### Process Safety Patterns

Critical patterns for multiprocess development:
- Always use `model.load_state_dict(shared_model.state_dict())` for parameter synchronization
- Call `ensure_shared_grads(model, shared_model)` before optimizer steps
- Protect shared counters with `mp.Lock()` when necessary

Sources: [LICENSE.md:1-22](), inferred from A3C implementation patterns