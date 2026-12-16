<!-- source: DeepWiki mcp.deepwiki.com · repo OpenRL-Lab/openrl · page 2 Environment System · fetched 2026-11-13 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [openrl/envs/__init__.py](openrl/envs/__init__.py)
- [openrl/envs/common/build_envs.py](openrl/envs/common/build_envs.py)
- [openrl/envs/common/registration.py](openrl/envs/common/registration.py)
- [openrl/envs/mpe/rendering.py](openrl/envs/mpe/rendering.py)
- [openrl/envs/vec_env/async_venv.py](openrl/envs/vec_env/async_venv.py)
- [openrl/utils/callbacks/checkpoint_callback.py](openrl/utils/callbacks/checkpoint_callback.py)
- [openrl/utils/evaluation.py](openrl/utils/evaluation.py)
- [tests/test_env/test_vec_env/test_async_env.py](tests/test_env/test_vec_env/test_async_env.py)

</details>



The Environment System in OpenRL provides a unified interface for creating, managing, and interacting with reinforcement learning environments. It serves as the foundation for agent-environment interactions in the framework, abstracting away the differences between various environment types and providing consistent vectorization capabilities for parallel execution.

This document focuses on the core architecture and functionality of the environment system. For specific details on environment registration, see [Environment Registration](#2.1). For information about vectorized environments implementation, see [Vectorized Environments](#2.2).

## Core Architecture

The Environment System in OpenRL follows a layered architecture that provides flexibility in supporting various environment types while maintaining a consistent interface for agent interaction.

```mermaid
flowchart TB
    subgraph "Environment System Overview"
        make["make() Factory Function"]
        make --> envType{Environment Type?}
        
        envType -->|"Gymnasium"| gym["make_gym_envs()"]
        envType -->|"PettingZoo"| pz["make_PettingZoo_envs()"]
        envType -->|"MPE"| mpe["make_mpe_envs()"]
        envType -->|"NLP"| nlp["make_nlp_envs()"]
        envType -->|"Custom"| custom["make_custom_envs()"]
        
        gym --> build["build_envs()"]
        pz --> build
        mpe --> build
        nlp --> build
        custom --> build
        
        build --> vecChoice{Vectorization Type}
        
        vecChoice -->|"Asynchronous=True"| async["AsyncVectorEnv"]
        vecChoice -->|"Asynchronous=False"| sync["SyncVectorEnv"]
        
        async --> baseVec["BaseVecEnv"]
        sync --> baseVec
        
        baseVec --> rewWrap["RewardWrapper"]
        rewWrap --> monWrap["VecMonitorWrapper"]
    end
```

Sources: [openrl/envs/common/registration.py:35-182](), [openrl/envs/common/build_envs.py:11-72]()

The central component of the environment system is the `make()` function, which serves as a factory method for creating environments based on their ID. It supports a wide range of environment types from various libraries and applies the appropriate vectorization and wrappers.

## Environment Types and Registry

OpenRL supports multiple environment types through a registry-based approach. Environment IDs are mapped to specific environment creation functions based on their type.

```mermaid
classDiagram
    class "Environment Registry" {
        +mpe_all_envs
        +nlp_all_envs
        +super_mario_all_envs
        +connect_all_envs
        +toy_all_envs
        +gridworld_all_envs
        +offline_all_envs
        +pettingzoo_all_envs
    }
    
    class "Environment Creation Functions" {
        +make_gym_envs()
        +make_PettingZoo_envs()
        +make_mpe_envs()
        +make_nlp_envs()
        +make_toy_envs()
        +make_gridworld_envs()
        +make_offline_envs()
        +make_custom_envs()
    }
    
    "Environment Registry" --> "Environment Creation Functions" : maps IDs to
    "Environment Creation Functions" --> "build_envs()" : creates env factories
```

Sources: [openrl/envs/__init__.py:1-29](), [openrl/envs/common/registration.py:64-165]()

The environment registry is organized as lists of environment IDs grouped by their type. When creating an environment, the `make()` function checks which registry the environment ID belongs to and calls the appropriate creation function.

### Supported Environment Types

OpenRL provides built-in support for a variety of environment types:

| Environment Type | Description | Examples |
|-----------------|-------------|----------|
| Gymnasium | Standard single-agent environments | CartPole, MuJoCo |
| PettingZoo | Multi-agent environments | TicTacToe, Snakes |
| MPE | Multi-agent Particle Environments | simple_spread |
| NLP | Natural Language Processing environments | daily_dialog, fake_dialog_data |
| Toy | Simple environments for testing | BitFlippingEnv, IdentityEnv |
| Gridworld | Grid-based environments | GridWorldEnv |
| Offline | Environments for offline RL | OfflineEnv |
| Custom | User-defined environments | Any custom implementation |

Sources: [openrl/envs/__init__.py:1-29](), [openrl/envs/common/registration.py:64-165]()

## Vectorized Environment Implementation

One of the key features of OpenRL's environment system is its vectorization capability, which enables parallel execution of multiple environment instances. This is particularly useful for improving sample efficiency during training.

```mermaid
flowchart TB
    subgraph "Vectorized Environment System"
        BaseVecEnv["BaseVecEnv (Abstract Base Class)"]
        
        BaseVecEnv --> SyncVec["SyncVectorEnv"]
        BaseVecEnv --> AsyncVec["AsyncVectorEnv"]
        
        SyncVec --> |"Sequential Execution"| envs1["Environment Instances"]
        
        AsyncVec --> |"Parallel Execution"| proc["Multiprocessing"]
        proc --> pipes["Parent/Child Pipes"]
        pipes --> envs2["Environment Instances"]
        
        AsyncVec --- commMethods["Communication Methods:
        - reset_send/fetch
        - step_send/fetch
        - call_send/fetch"]
    end
```

Sources: [openrl/envs/vec_env/async_venv.py:45-680](), [openrl/envs/common/registration.py:167-170]()

OpenRL offers two types of vectorized environments:

1. **SyncVectorEnv**: Executes environments sequentially in a single process. Simpler implementation but does not leverage parallel processing.

2. **AsyncVectorEnv**: Executes environments in parallel using multiple processes. Provides improved performance but adds complexity due to inter-process communication.

The `AsyncVectorEnv` implementation stands out for its sophistication in handling parallel execution:

- Uses Python's `multiprocessing` module to create worker processes
- Communication between the main process and worker processes happens through pipes
- Implements an asynchronous API with separate `_send` and `_fetch` methods for operations
- Handles shared memory for efficient observation transfer
- Provides error handling for worker process failures

The state machine for `AsyncVectorEnv` operations:

```mermaid
stateDiagram-v2
    [*] --> DEFAULT: Initialize
    DEFAULT --> WAITING_RESET: reset_send()
    DEFAULT --> WAITING_STEP: step_send()
    DEFAULT --> WAITING_CALL: call_send()
    
    WAITING_RESET --> DEFAULT: reset_fetch()
    WAITING_STEP --> DEFAULT: step_fetch()
    WAITING_CALL --> DEFAULT: call_fetch()
    
    DEFAULT --> [*]: close()
```

Sources: [openrl/envs/vec_env/async_venv.py:38-43](), [openrl/envs/vec_env/async_venv.py:186-190]()

## Environment Creation Process

The environment creation process in OpenRL follows a consistent pattern regardless of the environment type:

```mermaid
sequenceDiagram
    participant User
    participant make as "make() Function"
    participant buildEnvs as "build_envs()"
    participant vecEnv as "Vectorized Environment"
    participant wrappers as "Environment Wrappers"
    
    User->>make: Call with environment ID
    make->>make: Determine environment type
    make->>buildEnvs: Create environment factory functions
    buildEnvs->>buildEnvs: Apply any specified wrappers
    buildEnvs->>make: Return env_fns list
    make->>vecEnv: Create SyncVectorEnv or AsyncVectorEnv
    make->>wrappers: Apply RewardWrapper
    make->>wrappers: Apply VecMonitorWrapper (if add_monitor=True)
    make->>User: Return wrapped vectorized environment
```

Sources: [openrl/envs/common/registration.py:35-182](), [openrl/envs/common/build_envs.py:11-72]()

The `make()` function serves as the entry point for environment creation:

```python
def make(
    id: str,                        # Environment ID
    env_num: int = 1,               # Number of parallel environments
    asynchronous: bool = False,     # Whether to use async or sync vectorization
    add_monitor: bool = True,       # Whether to add VecMonitorWrapper
    render_mode: Optional[str] = None,  # Rendering mode
    make_custom_envs: Optional[Callable] = None,  # Custom environment creation function
    auto_reset: bool = True,        # Whether to auto-reset environments
    **kwargs                        # Additional arguments for environment creation
) -> BaseVecEnv:
```

Sources: [openrl/envs/common/registration.py:35-44]()

## Integration with Other Systems

The Environment System integrates with several other components of the OpenRL framework:

```mermaid
flowchart TB
    subgraph "Environment System Integration"
        envSystem["Environment System"]
        
        envSystem <--> agent["Agent System"]
        envSystem <--> reward["Reward System"]
        envSystem <--> monitor["Monitoring System"]
        envSystem <--> callback["Callback System"]
        
        agent --- evaluate["evaluate_policy()"]
        callback --- checkpoint["CheckpointCallback"]
        
        reward --- rewardWrapper["RewardWrapper"]
        monitor --- vecMonitor["VecMonitorWrapper"]
    end
```

Sources: [openrl/envs/common/registration.py:172-181](), [openrl/utils/evaluation.py:13-165](), [openrl/utils/callbacks/checkpoint_callback.py:25-103]()

Key integration points include:

1. **Agent Integration**: Agents interact with environments through the standard `reset()` and `step()` methods
2. **Reward System**: Custom reward functions can be applied through the `RewardWrapper`
3. **Monitoring**: Performance metrics are collected through the `VecMonitorWrapper`
4. **Callback System**: Environment states can trigger callbacks during training
5. **Evaluation**: The environment system is used by the `evaluate_policy()` function to evaluate agent performance

## Conclusion

The Environment System in OpenRL provides a robust and flexible foundation for reinforcement learning experimentation. By abstracting away the differences between environment types and providing consistent vectorization capabilities, it enables researchers and practitioners to focus on algorithm development rather than environment management.

Key strengths of the system include:

- Unified interface for diverse environment types
- Efficient parallelization through vectorized environments
- Extensibility through custom environments and wrappers
- Integration with monitoring and reward systems

For extending the environment system with custom environments, see [Custom Environments](#2.3).

Sources: [openrl/envs/common/registration.py:17-182](), [openrl/envs/vec_env/async_venv.py:17-876]()

---

