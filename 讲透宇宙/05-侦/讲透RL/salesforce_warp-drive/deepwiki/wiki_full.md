# Page: WarpDrive Overview

# WarpDrive Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/warp_drive.managers.html](docs/warp_drive.managers.html)
- [example_envs/dummy_env/tutorial_basics.py](example_envs/dummy_env/tutorial_basics.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



WarpDrive is a flexible, lightweight, and easy-to-use reinforcement learning (RL) framework that implements end-to-end multi-agent RL on a single or multiple GPUs. This page provides an overview of the framework, its architecture, and its key components.

For detailed information about implementation specifics, refer to [System Architecture](#2), [Environment Wrapper](#3), or the [Training System](#5).

## Purpose and Scope

WarpDrive is designed to dramatically accelerate reinforcement learning by leveraging the extreme parallelization capabilities of GPUs. It achieves significant performance improvements by:

1. Executing environment simulations directly on the GPU
2. Minimizing data transfers between CPU and GPU
3. Running thousands of environment replicas in parallel
4. Supporting both single and multi-agent scenarios

The framework enables users to run up to millions of concurrent simulations and train on extremely large batches of experience, achieving at least 100x throughput over CPU-based counterparts.

Sources: [README.md:1-11](), [README.md:56-68]()

## Key Features

| Feature | Capability | Since Version |
|---------|------------|---------------|
| Environments | Single & Multi | 1.0+ |
| Agents per environment | 1 to 1024 | 1.0+ |
| Concurrent environments | 1 to 1000 per GPU | 1.0+ |
| Action types | Discrete & Continuous | 1.0+ (Continuous: 2.7+) |
| RL Algorithms | A2C, PPO, DDPG | 1.0+ (DDPG: 2.7+) |
| Environment Backend | CUDA C, Numba | 1.0+ (Numba: 2.0+) |
| Training Backend | PyTorch | 1.0+ |
| Multi-GPU Support | 1-16 GPU nodes | 1.4+ |

Sources: [README.md:11-27](), [CHANGELOG.md:1-30]()

## Core Architecture

### System Overview

```mermaid
flowchart TB
    subgraph "WarpDrive Framework"
        User["User Application"]
        
        subgraph "Core Components"
            Wrapper["EnvWrapper
                    (env_wrapper.py)"]
            Trainer["Trainer
                    (trainer_base.py)"]
            DataMgr["CUDADataManager
                    (data_manager.py)"]
            FuncMgr["CUDAFunctionManager
                    (function_manager.py)"]
        end
        
        subgraph "GPU Layer"
            EnvStep["CUDA Environment Step"]
            Sampler["CUDASampler"]
            Reset["CUDAEnvironmentReset"]
            Logger["CUDALogController"]
            Models["Policy Networks"]
        end
        
        User --> Trainer
        Trainer --> Wrapper
        Wrapper --> DataMgr
        Wrapper --> FuncMgr
        FuncMgr --> EnvStep
        FuncMgr --> Sampler
        FuncMgr --> Reset
        FuncMgr --> Logger
        Trainer --> Models
    end
```

The diagram above shows the main components of WarpDrive and their relationships. The `Trainer` orchestrates the entire training process, while the `EnvWrapper` manages environment execution on GPU. The `CUDADataManager` and `CUDAFunctionManager` handle the low-level data transfer and function execution on the GPU.

Sources: [README.md:68-72](), [setup.py:27-36]()

### Data and Execution Flow

```mermaid
sequenceDiagram
    participant User as User Script
    participant Trainer as Trainer
    participant EnvWrapper as EnvWrapper
    participant DataMgr as CUDADataManager
    participant FuncMgr as CUDAFunctionManager
    participant GPU as GPU Environment
    
    User->>Trainer: initialize(env_config)
    Trainer->>EnvWrapper: create(env, num_envs)
    EnvWrapper->>DataMgr: push_data_to_device()
    EnvWrapper->>FuncMgr: initialize_functions()
    
    User->>Trainer: train()
    
    loop Training Loop
        Trainer->>Trainer: generate_rollout_batch()
        loop Rollout Generation
            Trainer->>GPU: evaluate_policies()
            GPU-->>Trainer: action probabilities
            Trainer->>GPU: sample_actions()
            Trainer->>EnvWrapper: step_all_envs()
            EnvWrapper->>FuncMgr: execute CUDA step function
            FuncMgr->>GPU: environment step
            GPU-->>EnvWrapper: observations, rewards, done
            EnvWrapper-->>Trainer: batch experiences
        end
        
        Trainer->>Trainer: update_model_params()
    end
```

The sequence diagram illustrates the control and data flow in WarpDrive. After initialization, the main training loop alternates between generating rollouts (experiences) and updating the policy models. The critical innovation is that environment execution, policy evaluation, action sampling, and model updates all occur on the GPU, minimizing CPU-GPU data transfers.

Sources: [README.md:76-102]()

## GPU Acceleration Design

WarpDrive achieves superior performance through a fundamentally different approach to RL compared to traditional frameworks:

```mermaid
flowchart LR
    subgraph "Traditional RL Framework"
        CPUEnv["CPU Environment"]
        GPUModel["GPU Policy Model"]
        
        CPUEnv -->|"Observations
        (Data Transfer)"| GPUModel
        GPUModel -->|"Actions
        (Data Transfer)"| CPUEnv
    end
    
    subgraph "WarpDrive Approach"
        GPUEnv["GPU Environment
        (CUDA/Numba)"]
        GPUModel2["GPU Policy Model
        (PyTorch)"]
        
        GPUEnv <-->|"Direct GPU Memory Access
        (No Transfer)"| GPUModel2
    end
```

In traditional RL frameworks, environments run on the CPU while neural network models run on the GPU. This creates a bottleneck due to constant data transfers between CPU and GPU. WarpDrive eliminates this bottleneck by running both the environment and neural network on the GPU, with direct GPU memory access between components.

Sources: [README.md:6-9](), [README.md:56-68]()

## Key Components in Detail

### Data Manager

The `CUDADataManager` is responsible for managing data transfer between CPU and GPU, and maintaining GPU memory. It provides methods to:

- Push data to the GPU (`push_data_to_device`)
- Pull data from the GPU (`pull_data_from_device`)
- Access data directly on the GPU (`device_data`, `data_on_device_via_torch`)
- Reset device data (`reset_device`)

```mermaid
classDiagram
    class CUDADataManager {
        +push_data_to_device(data: Dict)
        +pull_data_from_device(name: str)
        +device_data(name: str)
        +data_on_device_via_torch(name: str)
        +reset_device(name: str)
        +add_meta_info(meta: Dict)
        +add_shared_constants(constants: Dict)
    }
    
    CUDADataManager <|-- PyCUDADataManager
    CUDADataManager <|-- NumbaDataManager
```

Sources: [docs/warp_drive.managers.html:226-380]()

### Function Manager

The `CUDAFunctionManager` manages CUDA kernels and their execution on the GPU. It has specialized subclasses that support different GPU backends:

```mermaid
classDiagram
    class CUDAFunctionManager {
        +initialize_default_functions()
        +initialize_functions(func_names)
        +grid
        +block
        +blocks_per_env
    }
    
    class CUDASampler {
        +init_random(seed)
        +register_actions(data_manager, action_name, num_actions)
        +sample(data_manager, distribution, action_name)
    }
    
    class CUDAEnvironmentReset {
        +reset_when_done(data_manager, mode, undo_done_after_reset)
        +custom_reset(args)
    }
    
    class CUDALogController {
        +update_log(data_manager, step)
        +reset_log(data_manager, env_id)
        +fetch_log(data_manager, names, last_step)
    }
    
    CUDAFunctionManager <|-- NumbaFunctionManager
    CUDAFunctionManager <|-- PyCUDAFunctionManager
    
    CUDAFunctionManager --> CUDASampler
    CUDAFunctionManager --> CUDAEnvironmentReset
    CUDAFunctionManager --> CUDALogController
```

The `CUDASampler` handles action sampling directly on the GPU, while `CUDAEnvironmentReset` manages environment resets when episodes terminate. The `CUDALogController` captures and logs data throughout training.

Sources: [docs/warp_drive.managers.html:383-560]()

### Environment Wrapper

The `EnvWrapper` provides a unified interface for environments running on either CPU or GPU:

```mermaid
flowchart LR
    subgraph "EnvWrapper"
        EnvInterface["Environment Interface"]
        CPU["CPU Execution Path"]
        GPU["GPU Execution Path"]
        
        EnvInterface --> CPU
        EnvInterface --> GPU
    end
    
    CPU -->|"step()"| CPUEnv["CPU Environment"]
    GPU -->|"step_all_envs()"| GPUEnv["GPU Environment (CUDA/Numba)"]
    
    GPUEnv <--> DataMgr["CUDADataManager"]
    GPUEnv <--> FuncMgr["CUDAFunctionManager"]
```

The `EnvWrapper` detects whether to run on CPU or GPU based on the `env_backend` parameter ("cpu", "pycuda", or "numba"). It handles initialization, stepping, and resetting of environments.

Sources: [README.md:79-102]()

### Trainer System

The training system orchestrates the entire RL process:

```mermaid
classDiagram
    class TrainerBase {
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_update_model_params()*
    }
    
    class TrainerA2C {
        +_update_model_params()
    }
    
    class TrainerDDPG {
        +_update_model_params()
    }
    
    class TrainerPPO {
        +_update_model_params()
    }
    
    TrainerBase <|-- TrainerA2C
    TrainerBase <|-- TrainerDDPG
    TrainerBase <|-- TrainerPPO
    
    TrainerBase --> EnvWrapper
    TrainerBase --> PolicyModels
```

The `TrainerBase` class defines the overall training process, while specific algorithm implementations (A2C, PPO, DDPG) provide the logic for updating model parameters based on collected experiences.

Sources: [README.md:76-102](), [CHANGELOG.md:1-30]()

## Performance Advantages

WarpDrive achieves dramatic speedups compared to traditional CPU-based approaches:

| Environment | Speedup vs CPU | Scalability |
|-------------|---------------|-------------|
| Tag (100 runners, 5 taggers) | ~10x faster on A100 vs N1 16-CPU | Can scale to 10x more environment replicas |
| CartPole-v1 | Scales to 10K environment replicas | Faster convergence with more parallel environments |
| Acrobot-v1 | Scales to 10K environment replicas | Faster convergence with more parallel environments |

Sources: [README.md:56-68]()

## Example Usage

WarpDrive provides a simple Python interface for building and training multi-agent RL systems:

```python
# Create a wrapped environment object via the EnvWrapper
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"], 
    env_backend="pycuda"  # or "numba"
)

# Define policy-to-agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# Create the trainer object
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)

# Perform training
trainer.train()
```

For more detailed examples and tutorials, see [Tutorials and Examples](#8).

Sources: [README.md:76-102]()

## Supported Environments

WarpDrive includes several built-in environments:

1. **Tag Game** - Multi-agent environment where taggers try to catch runners
2. **Classic Control** - Single-agent environments like CartPole, MountainCar, Acrobot, and Pendulum
3. **Complex Multi-Agent Environments** - COVID-19 and climate change simulations
4. **Chemical Reaction Pathways** - Environments for optimizing chemical reactions

These environments can be easily extended with custom implementations using either CUDA C or Numba.

Sources: [README.md:29-53](), [CHANGELOG.md:1-30]()

## Conclusion

WarpDrive offers a highly efficient framework for reinforcement learning that leverages the power of GPUs for both environment simulation and policy training. By eliminating the CPU-GPU bottleneck and enabling massive parallelization, it achieves orders-of-magnitude faster training compared to traditional approaches.

For detailed information on specific components and how to use them, refer to the other sections of this documentation.

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/warp_drive.managers.html](docs/warp_drive.managers.html)
- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [warp_drive/env_cpu_gpu_consistency_checker.py](warp_drive/env_cpu_gpu_consistency_checker.py)
- [warp_drive/env_wrapper.py](warp_drive/env_wrapper.py)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



## Purpose and Scope

This document provides a detailed overview of the WarpDrive system architecture. It explains the core components, their interactions, and how data flows through the system. The focus is primarily on how the framework enables end-to-end reinforcement learning (RL) on GPUs with minimal CPU-GPU transfers. This document covers the internal design of WarpDrive and how different components work together, but does not cover environment implementations or training algorithms in detail. For information about specific training algorithms, see [Training System](#5), and for environment examples, see [Example Environments](#7).

## High-Level Architecture

WarpDrive is designed to maximize the performance of reinforcement learning by keeping all data and computation on the GPU, minimizing costly CPU-GPU transfers. The framework supports both PyCUDA and Numba as backend options for GPU execution.

```mermaid
graph TD
    subgraph "Core Components"
        direction TB
        EnvWrapper["EnvWrapper"]
        DataManager["CUDA Data Manager"]
        FunctionManager["CUDA Function Manager"]
        Trainer["Trainer"]
    end
    
    subgraph "Backend-Specific Implementations"
        direction TB
        PyCUDADataManager["PyCUDA Data Manager"]
        NumbaDataManager["Numba Data Manager"]
        PyCUDAFunctionManager["PyCUDA Function Manager"]
        NumbaFunctionManager["Numba Function Manager"]
    end
    
    subgraph "Function Utilities"
        direction TB
        Sampler["CUDA Sampler"]
        EnvReset["CUDA Environment Reset"]
        LogController["CUDA Log Controller"]
    end

    EnvWrapper --> |"initializes"| DataManager
    EnvWrapper --> |"initializes"| FunctionManager
    DataManager --> |"abstracts"| PyCUDADataManager
    DataManager --> |"abstracts"| NumbaDataManager
    FunctionManager --> |"abstracts"| PyCUDAFunctionManager
    FunctionManager --> |"abstracts"| NumbaFunctionManager
    FunctionManager --> |"manages"| Sampler
    FunctionManager --> |"manages"| EnvReset
    FunctionManager --> |"manages"| LogController
    Trainer --> |"uses"| EnvWrapper
    Trainer --> |"trains"| Models
    
    Models["Policy Models"]
```

The diagram shows the key components in WarpDrive's architecture and their relationships. The EnvWrapper provides a unified interface for environments, while the DataManager and FunctionManager handle GPU data and function execution. These components have specific implementations for PyCUDA and Numba backends.

Sources: [warp_drive/env_wrapper.py:28-409](). [warp_drive/managers/data_manager.py:17-486](). [warp_drive/managers/function_manager.py:21-423]().

## Core Components

### EnvWrapper

The EnvWrapper is the primary interface between environments and the WarpDrive system. It determines whether environment execution happens on CPU or GPU and manages the transition between them.

```mermaid
classDiagram
    class EnvWrapper {
        +env_backend: str
        +reset_on_host: bool
        +n_agents: int
        +episode_length: int
        +n_envs: int
        +blocks_per_env: int
        +cuda_data_manager
        +cuda_function_manager
        +env_resetter
        +reset_all_envs()
        +step_all_envs(actions)
        +reset_only_done_envs()
        +obs_at_reset()
    }
```

Key features:
- Provides a unified interface for environments running on either CPU or GPU
- First reset always happens on CPU, subsequent resets on GPU
- When using GPU, pushes environment data to the GPU only once, avoiding repeated transfers
- Supports both PyCUDA and Numba backends for GPU execution
- Configurable with number of parallel environments and blocks per environment

Sources: [warp_drive/env_wrapper.py:28-409](). [README.md:67-73]().

### CUDA Data Manager

The CUDADataManager handles data transfer between CPU and GPU and manages GPU memory. It keeps track of various types of data with different attributes.

```mermaid
classDiagram
    class CUDADataManager {
        +_meta_info: dict
        +_host_data: dict
        +_device_data_pointer: dict
        +_scalar_data_list: list
        +_reset_data_list: list
        +_log_data_list: list
        +_device_data_via_torch: dict
        +_shared_constants: dict
        +add_meta_info(meta)
        +push_data_to_device(data, torch_accessible)
        +pull_data_from_device(name)
        +data_on_device_via_torch(name)
        +reset_device(name)
        +device_data(name)
    }
    
    class PyCUDADataManager {
        +_to_device(name, name_on_device, torch_accessible)
        +pull_data_from_device(name)
        +reset_device(name)
    }
    
    class NumbaDataManager {
        +_to_device(name, name_on_device, torch_accessible)
        +pull_data_from_device(name)
        +reset_device(name)
    }
    
    CUDADataManager <|-- PyCUDADataManager
    CUDADataManager <|-- NumbaDataManager
```

Key features:
- Handles data transfer between CPU and GPU
- Maintains metadata about environment configuration
- Manages several types of data:
  - Regular data (arrays, scalars)
  - Reset data (copied and applied when environment resets)
  - Log data (tracked across episodes)
  - Shared constants (accessible to CUDA kernels)
- Provides access to GPU data via PyTorch tensors

Sources: [warp_drive/managers/data_manager.py:17-486](). [warp_drive/managers/pycuda_managers/pycuda_data_manager.py]().

### CUDA Function Manager

The CUDAFunctionManager is responsible for managing and executing CUDA functions on the GPU. It provides a common interface for different backend implementations.

```mermaid
classDiagram
    class CUDAFunctionManager {
        +_num_agents: int
        +_num_envs: int
        +_blocks_per_env: int
        +_block: tuple
        +_grid: tuple
        +initialize_default_functions()
        +initialize_functions(func_names)
        +_get_function(fname)
        +get_function
        +block
        +grid
        +blocks_per_env
    }
    
    class PyCUDAFunctionManager {
        +_CUDA_module
        +load_cuda_from_source_code(code)
        +load_cuda_from_binary_file(cubin)
        +compile_and_load_cuda(...)
        +initialize_shared_constants(...)
    }
    
    class NumbaFunctionManager {
        +_NUMBA_module
        +import_numba_from_source_code(numba_path)
        +dynamic_import_numba(...)
    }
    
    CUDAFunctionManager <|-- PyCUDAFunctionManager
    CUDAFunctionManager <|-- NumbaFunctionManager
```

Key features:
- Manages CUDA kernel functions
- Configures execution grid and block sizes based on environment parameters
- Supports both PyCUDA and Numba backends
- Handles compilation and loading of CUDA code
- Provides function specializations for:
  - Action sampling (CUDASampler)
  - Environment reset (CUDAEnvironmentReset)
  - Logging (CUDALogController)

Sources: [warp_drive/managers/function_manager.py:21-423](). [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:43-516](). [warp_drive/managers/numba_managers/numba_function_manager.py:28-200]().

## Data Flow Architecture

One of the key innovations in WarpDrive is its data flow architecture, which minimizes CPU-GPU transfers. The system keeps all relevant data on the GPU during training.

```mermaid
flowchart LR
    subgraph "Initialization"
        CPUEnv["CPU Environment"]
        InitData["Initial Environment Data"]
    end
    
    subgraph "GPU Memory"
        EnvData["Environment State Data"]
        ObsData["Observations"]
        ActData["Actions"]
        RewData["Rewards"]
        DoneData["Done Flags"]
        ResetData["Reset State Data"]
        LogData["Logging Data"]
    end
    
    subgraph "GPU Computation"
        Step["Environment Step"]
        Sample["Action Sampling"]
        Reset["Environment Reset"]
        Log["Logging"]
    end
    
    subgraph "Training"
        PolicyModel["Policy Model (PyTorch)"]
        Optimizer["Optimizer"]
    end
    
    CPUEnv --> |"First Reset (CPU)"| InitData
    InitData --> |"Push to GPU (Once)"| EnvData
    
    EnvData --> Step
    Step --> ObsData
    ObsData --> PolicyModel
    PolicyModel --> ActData
    ActData --> Sample
    Sample --> Step
    Step --> RewData
    Step --> DoneData
    
    DoneData --> Reset
    ResetData --> Reset
    Reset --> EnvData
    
    EnvData --> Log
    Log --> LogData
    
    ObsData & RewData & DoneData --> Optimizer
    Optimizer --> PolicyModel
```

Key data flow characteristics:
1. **Initial Setup**: The environment is first reset on the CPU to obtain initial state.
2. **Data Transfer to GPU**: All environment data is pushed to the GPU once.
3. **GPU-Only Execution Loop**:
   - Environment state evolves through CUDA kernels
   - Observations are read directly by PyTorch models
   - Actions are generated and fed back into the environment
   - Rewards and done flags are generated on GPU
4. **Efficient Resets**: When environments complete an episode, they are reset on the GPU without CPU intervention.
5. **Minimal CPU-GPU Transfers**: Once training begins, the only CPU-GPU transfers are for:
   - Occasional logging or checkpointing
   - Policy model updates (managed by PyTorch)

Sources: [warp_drive/env_wrapper.py:264-353](). [warp_drive/managers/data_manager.py:193-363](). [README.md:57-66]().

## CPU vs GPU Execution Paths

WarpDrive supports running environments on either CPU or GPU, with different execution paths for each mode.

```mermaid
graph TD
    subgraph "Environment Initialization"
        CreateEnv["Create Environment"]
        WrapEnv["Create EnvWrapper"]
    end
    
    subgraph "CPU Path"
        CPUReset["Reset on CPU"]
        CPUStep["Step on CPU"]
        CPUObs["Generate Observations on CPU"]
    end
    
    subgraph "GPU Path"
        FirstReset["First Reset on CPU"]
        PushToGPU["Push Data to GPU"]
        GPUReset["Subsequent Resets on GPU"]
        GPUStep["Step on GPU"]
        GPUObs["Generate Observations on GPU"]
    end
    
    CreateEnv --> WrapEnv
    WrapEnv --> |"env_backend = 'cpu'"| CPUReset
    WrapEnv --> |"env_backend = 'pycuda' or 'numba'"| FirstReset
    
    CPUReset --> CPUStep
    CPUStep --> CPUObs
    CPUObs --> CPUStep
    
    FirstReset --> PushToGPU
    PushToGPU --> GPUStep
    GPUStep --> GPUObs
    GPUObs --> GPUStep
    GPUStep --> |"if done"| GPUReset
    GPUReset --> GPUStep
```

Key differences between CPU and GPU execution:

**CPU Execution Path**:
- Environment is executed entirely on CPU
- `reset()` and `step()` calls are processed by the CPU environment
- Observations, actions, and rewards are exchanged between the environment and training algorithm

**GPU Execution Path**:
- First reset happens on CPU to initialize environment
- All data is pushed to GPU once
- Subsequent steps and resets happen entirely on GPU
- GPU kernels handle environment dynamics, observation generation, and reward calculation
- Environment state, observations, actions, and rewards remain on GPU, minimizing transfers

Sources: [warp_drive/env_wrapper.py:264-409](). [warp_drive/env_cpu_gpu_consistency_checker.py:72-579]().

## Function Utilities

WarpDrive provides several specialized utilities for common GPU operations in reinforcement learning.

### CUDA Sampler

The CUDASampler handles action sampling from probability distributions, a common operation in RL algorithms.

```mermaid
classDiagram
    class CUDASampler {
        +_function_manager
        +_random_initialized
        +init_random(seed)
        +register_actions(data_manager, action_name, num_actions)
        +sample(data_manager, distribution, action_name)
    }
    
    class PyCUDASampler {
        +sample_actions
        +init_random(seed)
        +sample(data_manager, distribution, action_name)
    }
    
    class NumbaSampler {
        +sample_actions
        +sample_ou_process
        +rng_states_dict
        +init_random(seed)
        +sample(data_manager, distribution, action_name)
    }
    
    CUDASampler <|-- PyCUDASampler
    CUDASampler <|-- NumbaSampler
```

Key features:
- Fast sampling from probability distributions entirely on GPU
- More efficient than PyTorch's Categorical.sample() for large batches
- Supports both discrete and continuous action spaces
- Random state is managed on the GPU for consistent sampling

Sources: [warp_drive/managers/function_manager.py:137-208](). [warp_drive/managers/numba_managers/numba_function_manager.py:248-365](). [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:486-515]().

### CUDA Environment Reset

The CUDAEnvironmentReset manages environment resets on the GPU when episodes complete.

```mermaid
classDiagram
    class CUDAEnvironmentReset {
        +_function_manager
        +_cuda_custom_reset
        +_random_initialized
        +register_custom_reset_function(data_manager, reset_function_name)
        +custom_reset(args, block, grid)
        +reset_when_done(data_manager, mode, undo_done_after_reset)
        +reset_when_done_deterministic(data_manager, force_reset)
        +reset_when_done_from_pool(data_manager, force_reset)
    }
    
    class NumbaEnvironmentReset {
        +reset_func_1d, reset_func_2d, reset_func_3d
        +reset_func_1d_from_pool, reset_func_2d_from_pool, reset_func_3d_from_pool
        +undo
        +rng_states_dict
        +init_reset_pool(data_manager, seed)
    }
    
    class PyCUDAEnvironmentReset {
        +similar functionality
    }
    
    CUDAEnvironmentReset <|-- NumbaEnvironmentReset
    CUDAEnvironmentReset <|-- PyCUDAEnvironmentReset
```

Key features:
- Monitors "done" flags for each environment
- Resets environments on GPU without CPU intervention
- Supports two reset modes:
  - Deterministic reset (to initial state)
  - Random reset from a pool of states
- Efficiently handles multiple parallel environments

Sources: [warp_drive/managers/function_manager.py:211-294](). [warp_drive/managers/numba_managers/numba_function_manager.py:367-641](). [tests/warp_drive/numba_tests/test_pool_reset.py:23-146]().

### CUDA Log Controller

The CUDALogController manages logging of environment data across episodes.

```mermaid
classDiagram
    class CUDALogController {
        +_function_manager
        +last_valid_step
        +_env_id
        +update_log(data_manager, step)
        +reset_log(data_manager, env_id)
        +fetch_log(data_manager, names, last_step)
        +_log_one_step(data_manager, step, env_id)
        +_update_log_mask(data_manager, step)
        +_reset_log_mask(data_manager)
        +_cuda_check_last_valid_step(data_manager)
    }
```

Key features:
- Logs data across episodes for analysis
- Maintains a log mask to track valid timesteps
- Supports fetching specific variables at specific timesteps
- Can reset logging for a new episode

Sources: [warp_drive/managers/function_manager.py:295-423](). [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:399-483]().

## Data Management and Transfer

The DataManager is responsible for managing all data transfer between CPU and GPU. It uses a unified API but has backend-specific implementations.

```mermaid
flowchart LR
    subgraph "Host (CPU)"
        HostData["Host Data Dictionary"]
        MetaInfo["Meta Information"]
        SharedConstants["Shared Constants"]
    end
    
    subgraph "Device (GPU)"
        DeviceDataPointers["Device Data Pointers"]
        TorchTensors["PyTorch Tensors"]
        ResetData["Reset Copy of Data"]
        LogData["Logging Data"]
    end
    
    HostData --> |"push_data_to_device()"| DeviceDataPointers
    HostData --> |"push_data_to_device(torch_accessible=True)"| TorchTensors
    DeviceDataPointers --> |"pull_data_from_device()"| HostData
    TorchTensors --> |"pull_data_from_device()"| HostData
    
    HostData --> |"save_copy_and_apply_at_reset=True"| ResetData
    ResetData --> |"reset_when_done()"| DeviceDataPointers
    
    HostData --> |"log_data_across_episode=True"| LogData
    DeviceDataPointers --> |"update_log()"| LogData
    LogData --> |"fetch_log()"| HostData
    
    MetaInfo --> |"used by"| DeviceDataPointers
    SharedConstants --> |"used by"| DeviceDataPointers
```

Key features of data management:
1. **Data Types**:
   - Regular data arrays: Main environment state
   - Reset data: Used to restore initial state when environments reset
   - Log data: Tracked across episodes for analysis
   - Shared constants: Global values accessible to CUDA kernels

2. **Data Attributes**:
   - `save_copy_and_apply_at_reset`: Keeps a copy for environment resets
   - `log_data_across_episode`: Logs values across entire episodes
   - `torch_accessible`: Makes data accessible via PyTorch tensors

3. **Data Transfer Methods**:
   - `push_data_to_device()`: Transfers data from CPU to GPU
   - `pull_data_from_device()`: Transfers data from GPU to CPU
   - `data_on_device_via_torch()`: Accesses GPU data via PyTorch tensors

4. **Helper Classes**:
   - `DataFeed`: Simplifies creation of data dictionaries for transfer

Sources: [warp_drive/managers/data_manager.py:17-486](). [warp_drive/utils/data_feed.py:8-106]().

## Backend-Specific Implementation Details

WarpDrive supports two GPU backends: PyCUDA and Numba. Each has its own implementation of the core managers.

```mermaid
graph TD
    subgraph "Backend Interface"
        CUDADataManager["CUDADataManager"]
        CUDAFunctionManager["CUDAFunctionManager"]
    end
    
    subgraph "PyCUDA Backend"
        PyCUDADataManager["PyCUDADataManager"]
        PyCUDAFunctionManager["PyCUDAFunctionManager"]
        cudaSourceCode["CUDA C/C++ Source Code"]
        cudaBinary[".cubin/.fatbin Files"]
    end
    
    subgraph "Numba Backend"
        NumbaDataManager["NumbaDataManager"]
        NumbaFunctionManager["NumbaFunctionManager"]
        numbaModule["Numba Python Module"]
    end
    
    CUDADataManager --> PyCUDADataManager
    CUDADataManager --> NumbaDataManager
    
    CUDAFunctionManager --> PyCUDAFunctionManager
    CUDAFunctionManager --> NumbaFunctionManager
    
    PyCUDAFunctionManager --> |"compiles"| cudaSourceCode
    cudaSourceCode --> |"compiled to"| cudaBinary
    cudaBinary --> |"loaded by"| PyCUDAFunctionManager
    
    NumbaFunctionManager --> |"imports"| numbaModule
    numbaModule --> |"JIT compiled"| numbaGPUFunctions
```

### PyCUDA Backend

Key characteristics:
- Uses CUDA C/C++ for kernel implementations
- Compiles CUDA code to binary (.cubin/.fatbin) files
- Loads binary files at runtime
- Slightly more complex to set up but potentially more performant

### Numba Backend

Key characteristics:
- Uses Python with Numba JIT compilation
- Simpler development experience (pure Python)
- Dynamically compiles functions at runtime
- Easier to debug but potentially less performant in some cases

Both backends implement the same interfaces, allowing code to be written once and run with either backend by changing the `env_backend` parameter.

Sources: [warp_drive/env_wrapper.py:131-178](). [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:43-396](). [warp_drive/managers/numba_managers/numba_function_manager.py:28-233]().

## Usage Flow

The typical usage flow for WarpDrive involves initializing the components and then running the training loop.

```mermaid
sequenceDiagram
    participant User
    participant EnvWrapper
    participant DataManager
    participant FunctionManager
    participant Trainer
    
    User->>EnvWrapper: Create(env_obj, env_backend="pycuda")
    EnvWrapper->>DataManager: Initialize
    EnvWrapper->>FunctionManager: Initialize
    EnvWrapper->>EnvWrapper: First reset on CPU
    EnvWrapper->>DataManager: Push data to GPU
    
    User->>Trainer: Create(env_wrapper, config)
    
    loop Training Loop
        Trainer->>EnvWrapper: step_all_envs()
        EnvWrapper->>FunctionManager: Execute step function
        FunctionManager-->>DataManager: Update environment data
        Trainer->>DataManager: Access observations via PyTorch
        Trainer->>Trainer: Compute actions with policy model
        Trainer->>DataManager: Update actions via PyTorch
        Trainer->>EnvWrapper: reset_only_done_envs()
        EnvWrapper->>FunctionManager: Reset completed environments
    end
```

This flow illustrates how the components interact during a typical training run. The key innovation is that after initialization, almost all operations happen on the GPU, minimizing CPU-GPU transfers.

Sources: [README.md:78-101](). [warp_drive/env_wrapper.py:264-354](). [warp_drive/env_wrapper.py:377-390]().

## Summary and Benefits

The WarpDrive architecture provides several key benefits for reinforcement learning:

1. **Performance**: By keeping all data and computation on the GPU, WarpDrive minimizes CPU-GPU transfers, leading to significant speedups (up to 100x over CPU-based implementations).

2. **Scalability**: The system can efficiently run thousands of environment replicas in parallel, enabling faster training and exploration.

3. **Flexibility**: Support for both PyCUDA and Numba backends allows users to choose the approach that best fits their needs.

4. **Ease of Use**: Despite the complex GPU acceleration, the user interface remains simple, allowing researchers to focus on their RL algorithms rather than GPU programming.

5. **Multi-Agent Support**: The architecture naturally supports multi-agent environments, with efficient parallel execution across agents and environments.

The system architecture demonstrates how careful design around data flow and GPU utilization can dramatically improve the performance of reinforcement learning workflows.

Sources: [README.md:3-27](). [warp_drive/env_wrapper.py:28-45]().

---

# Page: Data Flow and GPU Memory Management

# Data Flow and GPU Memory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb](tutorials/tutorial-1.a-warp_drive_basics.ipynb)
- [tutorials/tutorial-1.b-warp_drive_basics.ipynb](tutorials/tutorial-1.b-warp_drive_basics.ipynb)
- [tutorials/tutorial-2.a-warp_drive_sampler.ipynb](tutorials/tutorial-2.a-warp_drive_sampler.ipynb)
- [tutorials/tutorial-2.b-warp_drive_sampler.ipynb](tutorials/tutorial-2.b-warp_drive_sampler.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



This document explains how data flows through the WarpDrive system and how GPU memory is managed to maximize performance. WarpDrive's central innovation is keeping almost all data and computation on the GPU during reinforcement learning training, which minimizes costly CPU-GPU data transfers and significantly improves performance.

For information about CPU vs GPU execution modes in WarpDrive, see [CPU vs GPU Execution](#2.2).

## Architecture Overview

WarpDrive's data flow and memory management is primarily handled by two key manager classes:

1. **CUDADataManager**: Responsible for data transfer between CPU and GPU and managing GPU memory
2. **CUDAFunctionManager**: Manages CUDA functions that operate on GPU data

These managers work together to ensure efficient data flow and memory utilization during reinforcement learning training.

```mermaid
flowchart TB
    subgraph "CPU Host"
        Config["Configuration"]
        InitialData["Initial Data"]
        Results["Training Results"]
    end

    subgraph "GPU Device Memory"
        DataArrays["Data Arrays"]
        MetaInfo["Meta Information"]
        TorchTensors["PyTorch Tensors"]
        ResetData["Reset Data"]
        LogData["Log Data"]
    end

    subgraph "GPU Processing"
        DataManager["CUDADataManager"]
        FunctionManager["CUDAFunctionManager"]
        Sampler["CUDASampler"]
        EnvReset["CUDAEnvironmentReset"]
        LogController["CUDALogController"]
    end

    Config --> InitialData
    InitialData --> DataManager
    DataManager --> DataArrays
    DataManager --> MetaInfo
    DataManager --> TorchTensors
    DataManager --> ResetData
    DataManager --> LogData
    
    FunctionManager --> Sampler
    FunctionManager --> EnvReset
    FunctionManager --> LogController
    
    Sampler --> DataArrays
    EnvReset --> DataArrays
    EnvReset --> ResetData
    LogController --> LogData
    LogController --> DataArrays
    
    LogData --> Results
```

Sources: 
- [warp_drive/managers/data_manager.py:17-486]()
- [warp_drive/managers/function_manager.py:21-423]()

## Data Manager

The `CUDADataManager` class is responsible for managing data transfer between CPU and GPU, as well as organizing memory on the GPU. It provides a unified interface regardless of whether you're using the PyCUDA or Numba backend.

### Key Responsibilities

1. Push data from CPU to GPU
2. Pull data from GPU to CPU (when necessary)
3. Track metadata about data arrays
4. Manage special memory for reset operations
5. Manage special memory for logging operations
6. Provide PyTorch access to GPU data arrays

```mermaid
classDiagram
    class CUDADataManager {
        +_meta_info
        +_host_data
        +_device_data_pointer
        +_scalar_data_list
        +_reset_data_list
        +_reset_target_to_pool
        +_log_data_list
        +_device_data_via_torch
        +push_data_to_device()
        +pull_data_from_device()
        +reset_device()
        +device_data()
        +data_on_device_via_torch()
    }
    
    CUDADataManager <|-- PyCUDADataManager
    CUDADataManager <|-- NumbaDataManager
    
    class DataFeed {
        +add_data()
        +add_data_list()
        +add_pool_for_reset()
    }
    
    DataFeed --> CUDADataManager : provides data to
```

Sources:
- [warp_drive/managers/data_manager.py:17-486]()
- [warp_drive/utils/data_feed.py:8-105]()

### Data Organization on GPU

The `CUDADataManager` organizes data in several categories on the GPU:

1. **Regular Data Arrays**: Standard arrays for observations, actions, rewards, etc.
2. **Reset Data**: Copies of data used when environments need to be reset
3. **Reset Pools**: Collections of possible initial states for randomized resets
4. **Log Data**: Arrays with an additional time dimension for logging episode history
5. **Meta Information**: Scalar values like number of agents, number of environments
6. **Shared Constants**: Constant values or arrays accessible to all environments

```mermaid
flowchart LR
    subgraph "GPU Memory"
        subgraph "Regular Data"
            Obs["Observations\n(n_envs, n_agents, ...)"]
            Actions["Actions\n(n_envs, n_agents, ...)"]
            Rewards["Rewards\n(n_envs, n_agents)"]
            Done["Done Flags\n(n_envs)"]
        end
        
        subgraph "Reset Data"
            ObsReset["Observations_at_reset\n(n_envs, n_agents, ...)"]
            ActionsReset["Actions_at_reset\n(n_envs, n_agents, ...)"]
        end
        
        subgraph "Reset Pools"
            ObsPool["Obs_reset_pool\n(pool_size, n_agents, ...)"]
        end
        
        subgraph "Log Data"
            ObsLog["Observations_for_log\n(episode_length, n_agents, ...)"]
            RewardsLog["Rewards_for_log\n(episode_length, n_agents)"]
            LogMask["_log_mask_\n(episode_length)"]
        end
        
        subgraph "Meta Info"
            NAgents["n_agents"]
            NEnvs["n_envs"]
            EpisodeLength["episode_length"]
        end
    end
```

Sources:
- [warp_drive/managers/data_manager.py:43-55]()
- [warp_drive/managers/data_manager.py:191-340]()

## Data Transfer Process

### Pushing Data to GPU

The data transfer process begins with creating a `DataFeed` object to organize the data to be pushed to the GPU:

```mermaid
sequenceDiagram
    participant User
    participant DF as DataFeed
    participant DM as CUDADataManager
    
    User->>DF: add_data(name, data, flags)
    User->>DM: push_data_to_device(data_feed)
    
    activate DM
    
    DM->>DM: Process data types and shapes
    DM->>DM: Check for reset flags
    
    alt save_copy_and_apply_at_reset=True
        DM->>DM: Create name_at_reset copy
        DM->>DM: Add to reset_data_list
    end
    
    alt log_data_across_episode=True
        DM->>DM: Create buffer with time dimension
        DM->>DM: Add to log_data_list
    end
    
    alt is_reset_pool=True
        DM->>DM: Register as reset pool for target
        DM->>DM: Add to reset_target_to_pool
    end
    
    DM->>DM: Store in host_data and push to device
    
    alt torch_accessible=True
        DM->>DM: Make accessible via PyTorch
    end
    
    deactivate DM
```

Sources:
- [warp_drive/managers/data_manager.py:193-364]()
- [warp_drive/utils/data_feed.py:8-105]()

### Key Data Transfer Flags

The `DataFeed` class allows specifying special behaviors for data with these flags:

1. **save_copy_and_apply_at_reset**: When `True`, a copy of the data is saved to reset the environment
   
2. **log_data_across_episode**: When `True`, creates a buffer with an extra time dimension to store episode history
   
3. **is_reset_pool**: When `True`, indicates that this array is a pool of possible reset states

4. **torch_accessible**: When `True`, makes the data directly accessible to PyTorch without copying

Sources:
- [warp_drive/utils/data_feed.py:19-44]()
- [warp_drive/managers/data_manager.py:193-364]()

## Function Manager

The `CUDAFunctionManager` class manages CUDA functions and provides specialized controllers for common operations:

```mermaid
classDiagram
    class CUDAFunctionManager {
        +initialize_default_functions()*
        +initialize_functions(func_names)*
        +get_function
        +block
        +grid
        +blocks_per_env
    }
    
    CUDAFunctionManager <|-- PyCUDAFunctionManager
    CUDAFunctionManager <|-- NumbaFunctionManager
    
    class CUDASampler {
        +init_random()
        +register_actions()
        +sample()
    }
    
    class CUDAEnvironmentReset {
        +reset_when_done()
        +custom_reset()
        +init_reset_pool()
    }
    
    class CUDALogController {
        +update_log()
        +reset_log()
        +fetch_log()
    }
    
    CUDAFunctionManager --> CUDASampler : creates
    CUDAFunctionManager --> CUDAEnvironmentReset : creates
    CUDAFunctionManager --> CUDALogController : creates
```

Sources:
- [warp_drive/managers/function_manager.py:21-94]()
- [warp_drive/managers/function_manager.py:137-423]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:28-818]()

## End-to-End Data Flow

This flowchart illustrates the complete data flow from initialization to training:

```mermaid
flowchart TD
    subgraph "Initialization"
        EnvInit["Initialize Environment"]
        DataManagerInit["Initialize DataManager"]
        FuncManagerInit["Initialize FunctionManager"]
    end
    
    subgraph "Data Setup"
        CreateData["Create Initial Data"]
        DataFeed["Create DataFeed"]
        PushData["Push Data to GPU"]
    end
    
    subgraph "Training Loop"
        SampleActions["Sample Actions"]
        StepEnvs["Step Environments"]
        ResetDone["Reset Done Environments"]
        LogEpisodes["Log Episode Data"]
        TrainModels["Train Policy Models"]
    end
    
    subgraph "Cleanup & Results"
        FetchLogs["Fetch Logs from GPU"]
        FetchModels["Retrieve Trained Models"]
    end
    
    EnvInit --> DataManagerInit
    DataManagerInit --> FuncManagerInit
    FuncManagerInit --> CreateData
    
    CreateData --> DataFeed
    DataFeed --> PushData
    
    PushData --> SampleActions
    SampleActions --> StepEnvs
    StepEnvs --> ResetDone
    ResetDone --> LogEpisodes
    LogEpisodes --> TrainModels
    TrainModels --> SampleActions
    
    LogEpisodes -.-> FetchLogs
    TrainModels -.-> FetchModels
```

Sources:
- [tutorials/tutorial-5-training_with_warp_drive.ipynb:79-474]()
- [tutorials/simple-end-to-end-example.ipynb:177-204]()

## Special Memory Management Features

WarpDrive implements three important memory management features to facilitate reinforcement learning training without frequent CPU-GPU transfers.

### 1. Environment Reset Mechanism

WarpDrive provides an in-place environment reset mechanism that operates entirely on the GPU. This allows environments to be reset when episodes terminate without transferring data between CPU and GPU.

```mermaid
flowchart LR
    subgraph "Reset Process"
        direction TB
        CheckDone["Check Done Flags"]
        SelectEnvs["Select Envs to Reset"]
        
        subgraph "Reset Options"
            direction TB
            UseInitial["Use Initial State\nfrom _at_reset"]
            UsePool["Sample from\nReset Pool"]
        end
        
        ResetEnvs["Reset Selected Envs"]
        ClearDone["Clear Done Flags"]
    end
    
    CheckDone --> SelectEnvs
    SelectEnvs --> UseInitial
    SelectEnvs --> UsePool
    UseInitial --> ResetEnvs
    UsePool --> ResetEnvs
    ResetEnvs --> ClearDone
```

Sources:
- [warp_drive/managers/function_manager.py:211-292]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:367-641]()
- [tests/warp_drive/numba_tests/test_pool_reset.py:23-142]()

### 2. Episode Logging System

WarpDrive's logging system stores the complete history of an episode directly on the GPU, only transferring it to the CPU when needed.

```mermaid
flowchart TD
    subgraph "Logging Process"
        InitLog["Initialize Log\nBuffers"]
        StepEnv["Step Environment"]
        UpdateLog["Update Log at\nCurrent Timestep"]
        AdvanceStep["Advance to\nNext Timestep"]
        FetchLog["Fetch Log When\nNeeded (Optional)"]
    end
    
    InitLog --> StepEnv
    StepEnv --> UpdateLog
    UpdateLog --> AdvanceStep
    AdvanceStep --> StepEnv
    
    UpdateLog -.-> FetchLog
```

Sources:
- [warp_drive/managers/function_manager.py:295-423]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:644-729]()
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:419-436]()

### 3. Direct PyTorch Integration

Data on the GPU can be accessed directly by PyTorch, eliminating the need to transfer data between the CUDA memory space and PyTorch's tensor memory.

```mermaid
flowchart LR
    subgraph "CUDA Memory Space"
        GPUData["GPU Data Arrays"]
    end
    
    subgraph "PyTorch Access"
        TorchTensor["PyTorch Tensor Views"]
        Training["Neural Network Training"]
    end
    
    GPUData <-- "Direct Access\nNo Copy" --> TorchTensor
    TorchTensor --> Training
    Training --> TorchTensor
```

Sources:
- [warp_drive/managers/data_manager.py:376-388]()
- [tutorials/tutorial-5-training_with_warp_drive.ipynb:396-404]()
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb:282-310]()

## Memory Usage Patterns and Optimization

WarpDrive optimizes memory usage through several key patterns:

1. **One-time Initialization**: Data structures are initialized on the GPU once at the beginning
   
2. **In-place Updates**: Operations modify data in-place instead of creating new copies
   
3. **Parallel Processing**: Each agent is processed by a separate GPU thread
   
4. **Batch Environment Processing**: Multiple environments run in parallel on separate blocks
   
5. **Special Memory Structures**:
   - Data copies for reset
   - Time-expanded arrays for logging
   - Pools of states for randomized resets

```mermaid
flowchart TB
    subgraph "GPU Memory Organization"
        direction TB
        subgraph "Block 0 (Env 0)"
            Env0Thread0["Thread 0\n(Agent 0)"]
            Env0Thread1["Thread 1\n(Agent 1)"]
            Env0ThreadN["Thread N\n(Agent N)"]
        end
        
        subgraph "Block 1 (Env 1)"
            Env1Thread0["Thread 0\n(Agent 0)"]
            Env1Thread1["Thread 1\n(Agent 1)"]
            Env1ThreadN["Thread N\n(Agent N)"]
        end
        
        subgraph "Block M (Env M)"
            EnvMThread0["Thread 0\n(Agent 0)"]
            EnvMThread1["Thread 1\n(Agent 1)"]
            EnvMThreadN["Thread N\n(Agent N)"]
        end
        
        SharedMemory["Shared Memory\n(Constants and Meta Info)"]
    end
    
    SharedMemory --- Env0Thread0
    SharedMemory --- Env1Thread0
    SharedMemory --- EnvMThread0
```

Sources:
- [warp_drive/managers/function_manager.py:27-68]()
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:13-19]()

## Performance Considerations

To achieve maximum performance with WarpDrive's data flow and memory management:

1. **Minimize Host-Device Transfers**: Avoid frequent data pulls from the GPU to CPU
   
2. **Use Reset Pools**: Utilize reset pools for randomized environment resets
   
3. **Leverage PyTorch Integration**: Use the direct PyTorch access for training operations
   
4. **Batch Training**: Take advantage of the parallel environment replicas
   
5. **Optimize Block Size**: Balance the number of threads per block and blocks per grid

```mermaid
flowchart LR
    Config["Configure Memory\nand Block Size"]
    PushInit["Push Initial Data\nto GPU (Once)"]
    RunEnvs["Run Environment Steps\n(GPU Only)"]
    TrainModel["Train Policy Model\n(GPU Only)"]
    FetchResults["Fetch Results\n(Only When Needed)"]
    
    Config --> PushInit
    PushInit --> RunEnvs
    RunEnvs --> TrainModel
    TrainModel --> RunEnvs
    RunEnvs -.-> FetchResults
```

Sources:
- [tutorials/tutorial-5-training_with_warp_drive.ipynb:390-405]()
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-18]()

## Conclusion

WarpDrive's data flow and GPU memory management system provides an efficient framework for reinforcement learning by:

1. Keeping all data and computation on the GPU
2. Minimizing CPU-GPU transfers
3. Providing specialized mechanisms for environment resets and logging
4. Enabling direct integration with PyTorch for training
5. Parallelizing computation across environments and agents

These features combined result in significant performance improvements compared to traditional CPU-based or hybrid CPU-GPU reinforcement learning implementations.

Sources:
- [tutorials/tutorial-5-training_with_warp_drive.ipynb:517-528]()
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:6-18]()

---

# Page: CPU vs GPU Execution

# CPU vs GPU Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [example_envs/dummy_env/tutorial_basics.py](example_envs/dummy_env/tutorial_basics.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/env_cpu_gpu_consistency_checker.py](warp_drive/env_cpu_gpu_consistency_checker.py)
- [warp_drive/env_wrapper.py](warp_drive/env_wrapper.py)

</details>



This document explains how WarpDrive supports both CPU and GPU-based environment execution, the architecture behind this dual-mode capability, and the significant performance differences between them. For information about GPU data management specifically, see [Data Flow and GPU Memory Management](#2.1).

## Overview

WarpDrive is designed to accelerate reinforcement learning by running environment simulations directly on the GPU. However, it maintains compatibility with traditional CPU-based execution for development, debugging, and environments that haven't been ported to GPU yet. WarpDrive currently supports three execution backends:

- `cpu`: Traditional CPU-based environment execution
- `pycuda`: GPU execution using PyCUDA (CUDA C kernels)
- `numba`: GPU execution using Numba (Python code JIT-compiled for GPU)

```mermaid
flowchart LR
    subgraph "User Code"
        EnvConfig["Environment Configuration"]
        TrainingScript["Training Script"]
    end

    subgraph "WarpDrive Framework"
        EnvWrapper["EnvWrapper"]
        
        subgraph "Backend Selection"
            CPUExecution["CPU Execution Path"]
            GPUExecution["GPU Execution Path"]
        end
        
        Trainer["Trainer"]
    end

    EnvConfig --> EnvWrapper
    TrainingScript --> Trainer
    Trainer --> EnvWrapper
    EnvWrapper --> Backend{"env_backend?"}
    Backend -->|"cpu"| CPUExecution
    Backend -->|"pycuda/numba"| GPUExecution
```

Sources: [warp_drive/env_wrapper.py:45-68](). [tutorials/tutorial-5-training_with_warp_drive.ipynb:300-307](), [tutorials/simple-end-to-end-example.ipynb:180-185]()

## Execution Architecture

### CPU vs GPU Execution Flow

The fundamental difference between CPU and GPU execution is where the environment stepping, observation generation, and reward computation happens:

```mermaid
flowchart LR
    subgraph "CPU Execution"
        CPUInit["Initialize Environment\non CPU"]
        CPUReset["Reset on CPU"]
        CPUObs["Generate Observations\non CPU"]
        CPUActions["Process Actions\non CPU"]
        CPUStep["Step Environment\non CPU"]
        CPURewards["Compute Rewards\non CPU"]
    end

    subgraph "GPU Execution"
        GPUInit["Initialize Environment\non CPU"]
        GPUFirstReset["First Reset on CPU"]
        GPUCopy["Copy Data to GPU"]
        GPUSubReset["Subsequent Resets\non GPU"]
        GPUObs["Generate Observations\non GPU"]
        GPUActions["Process Actions\non GPU"]
        GPUStep["Step Environment\non GPU"]
        GPURewards["Compute Rewards\non GPU"]
    end

    CPUInit --> CPUReset
    CPUReset --> CPUObs
    CPUObs --> CPUActions
    CPUActions --> CPUStep
    CPUStep --> CPURewards
    CPURewards --> CPUObs

    GPUInit --> GPUFirstReset
    GPUFirstReset --> GPUCopy
    GPUCopy --> GPUObs
    GPUObs --> GPUActions
    GPUActions --> GPUStep
    GPUStep --> GPURewards
    GPURewards --> GPUSubReset
    GPUSubReset --> GPUObs
```

Sources: [warp_drive/env_wrapper.py:264-367]()

### Data Flow Differences

```mermaid
sequenceDiagram
    participant CPU as CPU Host
    participant GPU as GPU Device
    
    Note over CPU,GPU: CPU Execution Mode
    CPU->>CPU: Initialize Environment
    CPU->>CPU: Reset Environment
    loop Until Done
        CPU->>CPU: Generate Actions
        CPU->>CPU: Step Environment
        CPU->>CPU: Generate Observations
        CPU->>CPU: Compute Rewards
    end
    
    Note over CPU,GPU: GPU Execution Mode
    CPU->>CPU: Initialize Environment
    CPU->>CPU: First Reset
    CPU->>GPU: Push Initial State to GPU
    loop Until Done
        CPU->>GPU: Push Actions to GPU
        GPU->>GPU: Step Environment
        GPU->>GPU: Generate Observations
        GPU->>GPU: Compute Rewards
        GPU->>GPU: Reset Done Environments
    end
```

Sources: [warp_drive/env_wrapper.py:264-403]()

## Implementation Details

### Key Implementation Components

The `EnvWrapper` class acts as a façade over both CPU and GPU implementations, providing a consistent interface regardless of the execution backend.

```mermaid
classDiagram
    class EnvWrapper {
        +env
        +env_backend: str
        +reset_on_host: bool
        +cuda_data_manager
        +cuda_function_manager
        +cuda_function_feed
        +env_resetter
        +reset_all_envs()
        +step_all_envs(actions)
        +reset_only_done_envs()
    }
    
    class Environment {
        +step()
        +reset()
    }
    
    class CUDADataManager {
        +push_data_to_device()
        +pull_data_from_device()
        +device_data()
    }
    
    class CUDAFunctionManager {
        +get_function()
        +compile_and_load_cuda()
        +dynamic_import_numba()
    }
    
    class CUDAEnvironmentReset {
        +reset_when_done()
    }
    
    EnvWrapper *-- Environment
    EnvWrapper o-- CUDADataManager
    EnvWrapper o-- CUDAFunctionManager
    EnvWrapper o-- CUDAEnvironmentReset
```

Sources: [warp_drive/env_wrapper.py:28-139]()

### Initialization and Backend Selection

The `EnvWrapper` initialization code determines the backend and sets up the necessary components:

1. For CPU execution, it simply wraps the environment object
2. For GPU execution (PyCUDA or Numba), it:
   - Initializes a CUDA data manager
   - Initializes a CUDA function manager
   - Registers appropriate environment step functions
   - Sets up environment reset functionality

GPU execution initialization depends on whether PyCUDA or Numba is used:

```mermaid
flowchart TD
    Start["EnvWrapper Initialization"]
    CheckBackend{"env_backend?"}
    InitCPU["Initialize for CPU\n(minimal setup)"]
    InitGPU["Initialize for GPU"]
    
    CheckGPUBackend{"PyCUDA or Numba?"}
    InitPyCUDA["Initialize PyCUDA\ncomponents"]
    InitNumba["Initialize Numba\ncomponents"]
    
    CompileMode{"testing_mode?"}
    LoadBinary["Load pre-compiled\nbinary (.cubin/.fatbin)"]
    CompileSrc["Compile source code\n(.cu files)"]
    
    Start --> CheckBackend
    CheckBackend -->|"cpu"| InitCPU
    CheckBackend -->|"pycuda or numba"| InitGPU
    
    InitGPU --> CheckGPUBackend
    CheckGPUBackend -->|"pycuda"| InitPyCUDA
    CheckGPUBackend -->|"numba"| InitNumba
    
    InitPyCUDA --> CompileMode
    CompileMode -->|"Yes"| LoadBinary
    CompileMode -->|"No"| CompileSrc
    
    InitNumba --> InitDone
    LoadBinary --> InitDone
    CompileSrc --> InitDone
    
    InitDone["Initialize function feed\nand step function context"]
```

Sources: [warp_drive/env_wrapper.py:129-263]()

## Data Transfer Patterns

A key performance optimization in WarpDrive is minimizing data transfers between CPU and GPU. 

```mermaid
flowchart LR
    subgraph "CPU-Based RL Systems"
        CPUEnv["CPU\nEnvironment"]
        GPUModel["GPU\nPolicy Network"]
        CPUObs["CPU\nObservations"]
        CPUActions["CPU\nActions"]
        CPURewards["CPU\nRewards"]
    end
    
    subgraph "WarpDrive GPU-Based System"
        GPUEnv["GPU Environment"]
        GPUModels["GPU Policy Networks"]
        GPUObs["GPU Observations"]
        GPUActions["GPU Actions"]
        GPURewards["GPU Rewards"]
        GPUDone["GPU Done Flags"]
    end
    
    CPUEnv -->|"Generate"| CPUObs
    CPUObs -->|"Transfer to GPU"| GPUModel
    GPUModel -->|"Infer & Transfer to CPU"| CPUActions
    CPUActions -->|"Apply"| CPUEnv
    CPUEnv -->|"Generate & Transfer to GPU"| CPURewards
    
    GPUEnv -->|"Generate In-Place"| GPUObs
    GPUObs -->|"Direct Access"| GPUModels
    GPUModels -->|"Direct Access"| GPUActions
    GPUActions -->|"Direct Access"| GPUEnv
    GPUEnv -->|"Generate In-Place"| GPURewards
    GPUEnv -->|"Generate In-Place"| GPUDone
```

Sources: [warp_drive/env_wrapper.py:77-113](), [warp_drive/env_wrapper.py:264-386]()

## Performance Considerations

### CPU vs GPU Performance

GPU execution in WarpDrive offers significant performance advantages over CPU execution:

1. **Massive Parallelism**: Run thousands of environment replicas simultaneously
2. **Reduced Data Transfers**: Eliminates costly CPU-GPU transfers during training
3. **In-place Operations**: Environment state updates happen in-place on the GPU
4. **Accelerated Neural Networks**: Policy evaluation happens on the same device as environment stepping

### When to Choose Each Backend

| Backend | Advantages | Best Used For |
|---------|------------|--------------|
| CPU | - Easy debugging<br>- No compilation needed<br>- Compatible with all environments | - Development<br>- Debugging<br>- Small-scale experimentation |
| PyCUDA | - Maximum performance<br>- Fine-grained control<br>- Direct access to CUDA C features | - Production training<br>- Maximum performance needs<br>- Complex environments |
| Numba | - Python-based<br>- Easier to write and debug<br>- No separate compilation step | - Python-focused teams<br>- Medium complexity environments<br>- Rapid prototyping |

Sources: [setup.py:16-46](), [CHANGELOG.md:38-48]()

## Environment Reset Behavior

The reset behavior differs between CPU and GPU execution modes:

1. **CPU Mode**: Standard gym-style reset with each reset happening on the CPU
2. **GPU Mode**: First reset happens on CPU, with data copied to GPU, then subsequent resets happen directly on the GPU

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CPUMode: env_backend = "cpu"
    Initialize --> GPUMode: env_backend = "pycuda" or "numba"
    
    state CPUMode {
        [*] --> CPUReset
        CPUReset --> CPUStep
        CPUStep --> CPUDone
        CPUDone --> CPUReset: if done
        CPUDone --> CPUStep: if not done
    }
    
    state GPUMode {
        [*] --> FirstCPUReset
        FirstCPUReset --> CopyToGPU
        CopyToGPU --> GPUStep
        GPUStep --> GPUDone
        GPUDone --> GPUReset: if done
        GPUDone --> GPUStep: if not done
        GPUReset --> GPUStep
    }
```

Sources: [warp_drive/env_wrapper.py:264-354]()

## Consistency Checking

WarpDrive provides tools to ensure that CPU and GPU implementations produce consistent results. The `EnvironmentCPUvsGPU` class compares outputs between CPU and GPU versions of the same environment.

```mermaid
flowchart LR
    EnvConfig["Environment\nConfiguration"]
    CPUEnv["CPU Environment\nExecution"]
    GPUEnv["GPU Environment\nExecution"]
    Comparison["Compare Results:\n- Observations\n- Rewards\n- Done Flags"]
    
    EnvConfig --> CPUEnv
    EnvConfig --> GPUEnv
    CPUEnv --> Comparison
    GPUEnv --> Comparison
    Comparison --> Result{"Are results\nconsistent?"}
    Result -->|"Yes"| Success["Validation Passed"]
    Result -->|"No"| Failure["Debug Inconsistencies"]
```

The consistency checker ensures:
1. Observations match between CPU and GPU implementations
2. Rewards match between CPU and GPU implementations
3. Done flags match between CPU and GPU implementations

Sources: [warp_drive/env_cpu_gpu_consistency_checker.py:72-179](), [warp_drive/env_cpu_gpu_consistency_checker.py:177-366]()

## Summary

WarpDrive supports both CPU and GPU-based environment execution through its flexible `EnvWrapper` architecture. By supporting multiple backends (CPU, PyCUDA, and Numba), it allows researchers and developers to choose the right approach for their specific needs.

The GPU-based execution in WarpDrive offers dramatic performance improvements by keeping environment data on the GPU throughout the training process, leveraging the massive parallelism of GPUs to run thousands of environment replicas simultaneously, and minimizing costly data transfers between CPU and GPU.

The ability to run a consistent implementation on both CPU and GPU, with built-in tools to verify this consistency, makes it easier to develop, debug, and deploy high-performance reinforcement learning systems.

---

# Page: Environment Wrapper

# Environment Wrapper

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/cuda_includes/Makefile](warp_drive/cuda_includes/Makefile)
- [warp_drive/env_cpu_gpu_consistency_checker.py](warp_drive/env_cpu_gpu_consistency_checker.py)
- [warp_drive/env_wrapper.py](warp_drive/env_wrapper.py)
- [warp_drive/utils/common.py](warp_drive/utils/common.py)
- [warp_drive/utils/env_registrar.py](warp_drive/utils/env_registrar.py)

</details>



## Introduction

The Environment Wrapper (`EnvWrapper`) is a critical component in the WarpDrive framework that serves as a unified interface between environments (running on either CPU or GPU) and the training system. It determines whether environment resets and steps occur on the CPU or GPU, manages data flow between devices, and provides seamless integration with WarpDrive's CUDA managers.

The `EnvWrapper` is a key element enabling WarpDrive's high-performance reinforcement learning by minimizing CPU-GPU data transfers and maximizing GPU utilization.

## Architecture and Role in WarpDrive

```mermaid
graph TD
    subgraph "WarpDrive Core Components"
        Trainer["Trainer"]
        EnvWrapper["EnvWrapper"]
        DataManager["CUDA Data Manager"]
        FunctionManager["CUDA Function Manager"]
        EnvReset["Environment Reset"]
    end
    
    subgraph "Environments"
        CPUEnv["CPU Environment"]
        GPUEnv["GPU Environment\n(PyCUDA/Numba)"]
    end
    
    Trainer -->|"Uses"| EnvWrapper
    EnvWrapper -->|"Manages"| CPUEnv
    EnvWrapper -->|"Manages"| GPUEnv
    EnvWrapper -->|"Initializes & uses"| DataManager
    EnvWrapper -->|"Initializes & uses"| FunctionManager
    FunctionManager -->|"Creates"| EnvReset
    
    style EnvWrapper fill:#f9f,stroke:#333,stroke-width:2px
```

Sources: [warp_drive/env_wrapper.py:28-43](), [warp_drive/env_wrapper.py:179-233]()

The Environment Wrapper acts as an abstraction layer between the environment implementations and the rest of the WarpDrive framework. It provides:

1. A consistent interface regardless of where execution happens (CPU or GPU)
2. Management of environment data transfer between CPU and GPU
3. Integration with the CUDA function and data managers for GPU execution
4. Synchronization of environment resets across parallel environments

## Execution Modes

The `EnvWrapper` supports two primary execution modes:

```mermaid
stateDiagram-v2
    [*] --> Initialize
    Initialize --> CPUMode: env_backend == "cpu"
    Initialize --> GPUMode: env_backend == "pycuda"/"numba"
    
    state CPUMode {
        [*] --> CPUReset
        CPUReset --> CPUStep: reset_all_envs()
        CPUStep --> CPUReset: step_all_envs(actions)
    }
    
    state GPUMode {
        [*] --> FirstReset
        FirstReset --> PushData: First reset on CPU
        PushData --> GPUStep: Push to device
        GPUStep --> GPUReset: step_all_envs()
        GPUReset --> GPUStep: reset_only_done_envs()
    }
    
    CPUMode --> [*]: End Training
    GPUMode --> [*]: End Training
```

Sources: [warp_drive/env_wrapper.py:264-296](), [warp_drive/env_wrapper.py:380-408]()

### CPU Execution Mode

When `env_backend` is set to "cpu":
- Both `reset_all_envs()` and `step_all_envs(actions)` execute on the CPU
- The environment operates like a standard gym environment
- No GPU resources are utilized

### GPU Execution Mode

When `env_backend` is set to "pycuda" or "numba":
- The first `reset_all_envs()` executes on the CPU to get initial state
- All environment data is copied to the GPU
- Subsequent resets and steps execute entirely on the GPU
- The environment can run multiple parallel instances on the GPU
- Minimizes CPU-GPU data transfers for maximum performance

## Data Flow in GPU Mode

```mermaid
sequenceDiagram
    participant Trainer
    participant EnvWrapper
    participant CPUEnv as "Environment (CPU)"
    participant DataManager as "CUDA Data Manager"
    participant FunctionManager as "CUDA Function Manager"
    participant GPUMemory as "GPU Memory"
    
    Trainer->>EnvWrapper: Initialize
    EnvWrapper->>CPUEnv: Create environment
    EnvWrapper->>CPUEnv: obs_at_reset()
    
    Note over EnvWrapper,CPUEnv: First reset happens on CPU
    
    EnvWrapper->>DataManager: Initialize 
    EnvWrapper->>FunctionManager: Initialize
    
    EnvWrapper->>CPUEnv: get_data_dictionary()
    EnvWrapper->>CPUEnv: get_tensor_dictionary()
    EnvWrapper->>CPUEnv: get_reset_pool_dictionary()
    
    EnvWrapper->>DataManager: push_data_to_device(data)
    DataManager->>GPUMemory: Copy environment data
    EnvWrapper->>DataManager: push_data_to_device(tensors)
    DataManager->>GPUMemory: Copy tensor data
    
    Note over EnvWrapper: reset_on_host = False
    
    loop Training Loop
        Trainer->>EnvWrapper: step_all_envs()
        EnvWrapper->>FunctionManager: Execute step function on GPU
        
        Trainer->>EnvWrapper: reset_only_done_envs()
        EnvWrapper->>FunctionManager: Reset environments on GPU
    end
```

Sources: [warp_drive/env_wrapper.py:284-353](), [warp_drive/env_wrapper.py:380-390](), [warp_drive/env_wrapper.py:358-374]()

The data flow within the EnvWrapper in GPU mode is designed to minimize CPU-GPU transfers:

1. Initial environment state is created on CPU
2. All data is transferred to GPU memory once
3. Subsequent operations happen entirely on GPU
4. Environment state is modified in-place on the GPU
5. Resets happen on the GPU by copying from saved initial state

This design is crucial for WarpDrive's performance advantages as it eliminates the bottleneck of repeated CPU-GPU data transfers during training.

## Key Components and Methods

### Initialization
The EnvWrapper's initialization process handles both CPU and GPU environments:

```python
EnvWrapper(
    env_obj=None,            # Environment object
    env_name=None,           # Environment name from registrar
    env_config=None,         # Environment configuration
    num_envs=1,              # Number of parallel environments (GPU only)
    blocks_per_env=None,     # CUDA blocks per environment
    env_backend="cpu",       # "cpu", "pycuda", or "numba"
    testing_mode=False,      # For testing CUDA functionality
    env_registrar=None,      # For registering custom environments
    event_messenger=None,    # For multi-GPU synchronization
    process_id=0             # Process ID for multi-GPU
)
```

Sources: [warp_drive/env_wrapper.py:45-196]()

### Core Methods

| Method | Purpose | When Used |
|--------|---------|-----------|
| `reset_all_envs()` | Reset all environments | Start of training or episodes |
| `step_all_envs(actions)` | Step through all environments | During environment interaction |
| `reset_only_done_envs()` | Reset only environments that are done | During training to continue non-done environments |
| `obs_at_reset()` | Get observations at environment reset | During initialization and reset |
| `reset()` and `step()` | Gym-style interface compatibility | When used like standard gym environments |

Sources: [warp_drive/env_wrapper.py:264-408]()

### GPU-Specific Components

For GPU execution, the EnvWrapper initializes and uses several components:

1. **CUDA Data Manager**: Handles data transfer and storage between CPU and GPU
   - Manages environment data arrays
   - Stores observation and action placeholders
   - Facilitates tensor access from PyTorch

2. **CUDA Function Manager**: Manages CUDA functions for environment execution
   - Compiles or loads CUDA kernels
   - Handles GPU function execution
   - Sets up block and grid configuration

3. **Environment Reset**: Resets environments on the GPU
   - Resets only done environments
   - Uses stored initial state to reset efficiently
   - Handles reset pool for random environment resets

Sources: [warp_drive/env_wrapper.py:131-196](), [warp_drive/env_wrapper.py:358-373]()

## Usage in WarpDrive Training

The EnvWrapper is typically used within the WarpDrive training pipeline:

```mermaid
flowchart TD
    Init["1. Create EnvWrapper"] --> Reset["2. Initial reset_all_envs()"]
    Reset --> Setup["3. Create data placeholders"]
    Setup --> Train["4. Start training loop"]
    
    subgraph "Training Loop"
        Step["step_all_envs()"] --> ResetDone["reset_only_done_envs()"]
        ResetDone --> Step
    end
    
    Train --> TrainingLoop["Training Loop"]
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:296-306](), [tutorials/simple-end-to-end-example.ipynb:177-184]()

Basic usage pattern:

1. Create the EnvWrapper with an environment object and specify the backend:
   ```python
   env_wrapper = EnvWrapper(
       env_obj=YourEnvironment(**env_config),
       num_envs=num_parallel_envs,
       env_backend="pycuda",  # or "numba" or "cpu"
   )
   ```

2. Initialize a Trainer with the EnvWrapper:
   ```python
   trainer = Trainer(
       env_wrapper=env_wrapper,
       config=run_config,
       policy_tag_to_agent_id_map=policy_tag_to_agent_id_map
   )
   ```

3. Run training:
   ```python
   trainer.train()
   ```

## Environment Reset Mechanism

The environment reset mechanism differs between CPU and GPU modes:

### CPU Reset
- Directly calls `env.reset()` on the CPU environment
- Returns observation dictionary

### GPU Reset
- Initial reset happens on CPU to get starting state
- Data is transferred to GPU once
- Sets `reset_on_host = False` after first reset
- Subsequent resets happen on GPU using:
  - Data with `save_copy_and_apply_at_reset = True` gets restored
  - Reset pool data can be used for randomized resets
  - Reset happens in-place on GPU memory

Sources: [warp_drive/env_wrapper.py:264-353](), [warp_drive/env_wrapper.py:358-374]()

## Testing and Verification

The EnvWrapper includes mechanisms to verify that CPU and GPU executions produce consistent results:

```mermaid
flowchart TD
    CPUEnv["CPU Environment"] --> CPUResults["CPU Results"]
    GPUEnv["GPU Environment"] --> GPUResults["GPU Results"]
    
    CPUResults --> Compare["Consistency Checker"]
    GPUResults --> Compare
    
    Compare --> Report["Verification Report"]
```

The `EnvironmentCPUvsGPU` class in [warp_drive/env_cpu_gpu_consistency_checker.py]() tests for consistency between CPU and GPU implementations, ensuring numerical equivalence within specified thresholds.

Sources: [warp_drive/env_cpu_gpu_consistency_checker.py:72-107](), [warp_drive/env_cpu_gpu_consistency_checker.py:177-197]()

## Conclusion

The Environment Wrapper is a central component in WarpDrive that:

1. Abstracts away the differences between CPU and GPU environment execution
2. Manages the data flow between CPU and GPU memory
3. Integrates with WarpDrive's CUDA framework for high-performance execution
4. Enables significant performance gains through GPU parallelism and minimized data transfers

For information about the CUDA managers that the EnvWrapper uses, see [CUDA Managers](#4).

---

# Page: CUDA Managers

# CUDA Managers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [docs/warp_drive.managers.html](docs/warp_drive.managers.html)
- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



## Purpose and Scope

CUDA Managers form a critical component of WarpDrive, providing the infrastructure needed to manage GPU-accelerated reinforcement learning. These managers handle the transfer of data between CPU and GPU, execute CUDA functions, manage action sampling, handle environment resets, and control logging. This document explains the architecture, functionality, and usage patterns of CUDA Managers within the WarpDrive framework.

For information about environment integration, see [Environment Wrapper](#3).
For information about training algorithms, see [Training System](#5).

## Architecture Overview

The CUDA Managers consist of several components that work together to enable efficient GPU-accelerated reinforcement learning:

```mermaid
graph TD
    subgraph "Core CUDA Managers"
        FunctionManager["CUDAFunctionManager"]
        DataManager["CUDADataManager"]
        Sampler["CUDASampler"]
        Reset["CUDAEnvironmentReset"]
        Logger["CUDALogController"]
    end
    
    subgraph "Implementations"
        NumbaFM["NumbaFunctionManager"]
        PyCUDAFM["PyCUDAFunctionManager"]
        NumbaDataMgr["NumbaDataManager"]
        PyCUDADataMgr["PyCUDADataManager"]
        NumbaS["NumbaSampler"]
        PyCUDAS["PyCUDASampler"]
        NumbaReset["NumbaEnvironmentReset"]
        PyCUDAReset["PyCUDAEnvironmentReset"]
        NumbaLog["NumbaLogController"]
        PyCUDALog["PyCUDALogController"]
    end
    
    FunctionManager --> NumbaFM
    FunctionManager --> PyCUDAFM
    DataManager --> NumbaDataMgr
    DataManager --> PyCUDADataMgr
    Sampler --> NumbaS
    Sampler --> PyCUDAS
    Reset --> NumbaReset
    Reset --> PyCUDAReset
    Logger --> NumbaLog
    Logger --> PyCUDALog
    
    Sampler -.-> FunctionManager
    Reset -.-> FunctionManager
    Logger -.-> FunctionManager
```

Sources:
- [warp_drive/managers/function_manager.py:21-94]()
- [warp_drive/managers/data_manager.py:17-485]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:28-246]()
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:43-396]()

WarpDrive supports two CUDA backends:
1. **PyCUDA**: Uses NVIDIA's CUDA C/C++ with Python bindings
2. **Numba**: Uses Python with JIT compilation for CUDA

Each manager has implementations for both backends while maintaining a consistent interface.

## Core Manager Components

### CUDAFunctionManager

The `CUDAFunctionManager` manages CUDA kernel functions that execute on the GPU. It's responsible for loading, compiling, and providing access to these functions.

```mermaid
classDiagram
    class CUDAFunctionManager {
        +_num_agents: int
        +_num_envs: int
        +_blocks_per_env: int
        +_block: tuple
        +_grid: tuple
        +initialize_default_functions()
        +initialize_functions(func_names)
        +get_function(fname)
    }
    
    class NumbaFunctionManager {
        +_NUMBA_module
        +import_numba_from_source_code()
        +dynamic_import_numba()
        +numba_function_names
    }
    
    class PyCUDAFunctionManager {
        +_CUDA_module
        +load_cuda_from_source_code()
        +compile_and_load_cuda()
        +cuda_function_names
    }
    
    CUDAFunctionManager <|-- NumbaFunctionManager
    CUDAFunctionManager <|-- PyCUDAFunctionManager
```

Sources:
- [warp_drive/managers/function_manager.py:21-94]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:28-246]()
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:43-396]()

Key properties and methods:
- `block`: The number of threads in a CUDA block (typically one thread per agent)
- `grid`: The number of blocks in the CUDA grid (typically one block per environment)
- `blocks_per_env`: Number of blocks to cover one environment
- `initialize_default_functions()`: Sets up standard functions for sampling, resetting, and logging
- `initialize_functions(func_names)`: Loads specific CUDA functions by name
- `get_function(fname)`: Retrieves a loaded CUDA function

### CUDADataManager

The `CUDADataManager` manages data transfer between the CPU host and GPU device, maintaining references to data in both locations.

```mermaid
flowchart TD
    subgraph "CUDADataManager"
        direction LR
        HostData["_host_data\n(CPU memory)"]
        DevicePointers["_device_data_pointer\n(GPU pointers)"]
        TorchTensors["_device_data_via_torch\n(GPU torch tensors)"]
        MetaInfo["_meta_info\n(Scalar data)"]
        ResetData["_reset_data_list\n(Data to reset)"]
        LogData["_log_data_list\n(Data to log)"]
        Constants["_shared_constants\n(Constant values)"]
    end
    
    push["push_data_to_device()"] --> HostData
    push --> DevicePointers
    push --> TorchTensors
    
    pull["pull_data_from_device()"] --> DevicePointers --> HostData
    
    access["device_data()"] --> DevicePointers
    torchAccess["data_on_device_via_torch()"] --> TorchTensors
```

Sources:
- [warp_drive/managers/data_manager.py:17-485]()

Key methods:
- `push_data_to_device(data, torch_accessible)`: Transfers data from CPU to GPU
- `pull_data_from_device(name)`: Retrieves data from GPU to CPU
- `device_data(name)`: Gets a device pointer for CUDA kernels
- `data_on_device_via_torch(name)`: Gets a PyTorch tensor on GPU
- `add_meta_info(meta)`: Adds scalar metadata (e.g., environment dimensions)
- `add_shared_constants(constants)`: Adds shared constant values

### CUDASampler

The `CUDASampler` provides GPU-accelerated action sampling for reinforcement learning agents, with significantly better performance than `torch.Categorical.sample()`.

Sources:
- [warp_drive/managers/function_manager.py:137-208]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:248-365]()
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:486-591]()

Key methods:
- `init_random(seed)`: Initializes GPU random number generators
- `register_actions(data_manager, action_name, num_actions, is_deterministic)`: Prepares memory for action storage
- `sample(data_manager, distribution, action_name, **sample_params)`: Samples actions from probability distributions

### CUDAEnvironmentReset

The `CUDAEnvironmentReset` handles automatic resetting of environments when episodes terminate, allowing for continuous training across many environments in parallel.

Sources:
- [warp_drive/managers/function_manager.py:211-293]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:367-641]()
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:593-699]()

Key methods:
- `reset_when_done(data_manager, mode, undo_done_after_reset)`: Resets environments marked as done
- `reset_when_done_deterministic(data_manager, force_reset)`: Resets using initial values
- `reset_when_done_from_pool(data_manager, force_reset)`: Resets using randomly selected values from a pool
- `custom_reset(args, block, grid)`: Executes custom reset logic

The reset functionality is critical for maximizing GPU utilization by allowing completed environments to restart immediately rather than waiting for all environments to finish.

### CUDALogController

The `CUDALogController` manages logging of data across episodes, allowing for detailed analysis of agent performance over time.

Sources:
- [warp_drive/managers/function_manager.py:295-423]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:644-729]()
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:399-484]()

Key methods:
- `update_log(data_manager, step)`: Records current state data at the specified step
- `reset_log(data_manager, env_id)`: Resets the log for a specific environment
- `fetch_log(data_manager, names, last_step, check_last_valid_step)`: Retrieves logged data

## Data Flow and Integration

The CUDA Managers work together to facilitate efficient GPU-accelerated reinforcement learning. Here's how data flows through the system:

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant EnvWrapper as "EnvWrapper"
    participant DataManager as "CUDADataManager"
    participant FunctionManager as "CUDAFunctionManager"
    participant Sampler as "CUDASampler"
    participant Reset as "CUDAEnvironmentReset"
    participant Logger as "CUDALogController"
    
    Note over Trainer,Logger: Initialization Phase
    
    Trainer->>EnvWrapper: Create(env, num_envs, env_backend)
    EnvWrapper->>DataManager: Create(num_agents, num_envs, episode_length)
    EnvWrapper->>FunctionManager: Create(num_agents, num_envs, blocks_per_env)
    
    Trainer->>Sampler: Create(function_manager)
    Trainer->>Reset: Create(function_manager)
    Trainer->>Logger: Create(function_manager)
    
    EnvWrapper->>DataManager: push_data_to_device(env_data)
    
    Sampler->>Sampler: init_random(seed)
    Sampler->>DataManager: register_actions("actions", num_actions)
    
    Note over Trainer,Logger: Training Loop
    
    loop For each training step
        Trainer->>Sampler: sample(data_manager, distribution, "actions")
        Trainer->>FunctionManager: get_function("step")
        Trainer->>EnvWrapper: step_all_envs()
        
        EnvWrapper->>FunctionManager: Execute step function
        
        Trainer->>Reset: reset_when_done(data_manager)
        Trainer->>Logger: update_log(data_manager, step)
    end
    
    Trainer->>DataManager: pull_data_from_device("rewards")
    Trainer->>Logger: fetch_log(data_manager)
```

Sources:
- [warp_drive/env_wrapper.py]()
- [warp_drive/managers/function_manager.py]()
- [warp_drive/managers/data_manager.py]()

## Pool-Based Reset Mechanism

One advanced feature of the CUDA Managers is the pool-based reset mechanism, which allows environments to reset with randomly selected states from a predefined pool.

```mermaid
graph TD
    subgraph "Reset Mechanism"
        done["_done_ Array\n(flags done environments)"]
        target["Target Data Array\n(e.g., positions)"]
        pool["Reset Pool Array\n(possible starting states)"]
        reset["reset_when_done_from_pool()"]
        
        done --> reset
        pool --> reset
        reset --> target
    end
```

Sources:
- [warp_drive/managers/function_manager.py:262-274]()
- [warp_drive/managers/numba_managers/numba_function_manager.py:430-577]()
- [tests/warp_drive/numba_tests/test_pool_reset.py:39-141]()

This mechanism is particularly useful for training robustness by exposing agents to diverse starting conditions during training.

## Table of Key Methods by Manager Type

| Manager Type | Key Method | Purpose |
|--------------|------------|---------|
| CUDAFunctionManager | initialize_default_functions() | Sets up standard functions for sampling, resetting, and logging |
| CUDAFunctionManager | get_function(fname) | Retrieves a loaded CUDA function |
| CUDADataManager | push_data_to_device(data) | Transfers data from CPU to GPU |
| CUDADataManager | pull_data_from_device(name) | Retrieves data from GPU to CPU |
| CUDASampler | init_random(seed) | Initializes GPU random number generators |
| CUDASampler | sample(data_manager, distribution, action_name) | Samples actions from probability distributions |
| CUDAEnvironmentReset | reset_when_done(data_manager, mode) | Resets environments marked as done |
| CUDAEnvironmentReset | reset_when_done_from_pool(data_manager, force_reset) | Resets using randomly selected values from a pool |
| CUDALogController | update_log(data_manager, step) | Records current state data at the specified step |
| CUDALogController | fetch_log(data_manager, names) | Retrieves logged data |

Sources:
- [warp_drive/managers/function_manager.py]()
- [warp_drive/managers/data_manager.py]()

## Conclusion

CUDA Managers are a foundational component of the WarpDrive framework that enable efficient GPU-accelerated reinforcement learning. By handling data transfer, function execution, action sampling, environment resetting, and logging, these managers provide a comprehensive infrastructure for training reinforcement learning agents at scale.

The modular design, with separate components for different aspects of GPU management, provides flexibility and extensibility while maintaining a consistent interface across both PyCUDA and Numba backends. This allows researchers and developers to focus on their reinforcement learning algorithms rather than low-level GPU programming details.

Sources:
- [README.md:66-73]()
- [warp_drive/managers/function_manager.py]()
- [warp_drive/managers/data_manager.py]()

---

# Page: Data Manager

# Data Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb](tutorials/tutorial-1.a-warp_drive_basics.ipynb)
- [tutorials/tutorial-1.b-warp_drive_basics.ipynb](tutorials/tutorial-1.b-warp_drive_basics.ipynb)
- [tutorials/tutorial-2.a-warp_drive_sampler.ipynb](tutorials/tutorial-2.a-warp_drive_sampler.ipynb)
- [tutorials/tutorial-2.b-warp_drive_sampler.ipynb](tutorials/tutorial-2.b-warp_drive_sampler.ipynb)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



The Data Manager is a core component of the WarpDrive GPU-accelerated reinforcement learning framework. It handles data transfer between CPU (host) and GPU (device), manages memory allocation, and provides efficient data access mechanisms for both the environment and training processes. This page describes the Data Manager's architecture, functionality, and integration with other components of the WarpDrive system.

For information about the Function Manager, which works together with the Data Manager to execute code on the GPU, see [Function Manager](#4.2).

## Overview

The Data Manager serves as the central data repository for the WarpDrive framework. It maintains data structures on both the host and device, manages data transfer between them, and provides mechanisms for direct data access by both CUDA kernels and PyTorch models. By minimizing data transfers and providing efficient memory management, it helps achieve the high performance that is a key feature of the WarpDrive framework.

```mermaid
flowchart TB
    subgraph "CPU Host"
        HostData["Host Data"]
        EnvReset["Environment Reset"]
    end
    
    subgraph "GPU Device"
        DeviceData["Device Data"]
        DeviceTorch["PyTorch Accessible Data"]
        Meta["Meta Information"]
        SharedConstants["Shared Constants"]
        
        ResetData["Reset Data"]
        LogData["Log Data"]
    end
    
    HostData -->|"push_data_to_device()"| DeviceData
    DeviceData -->|"pull_data_from_device()"| HostData
    
    DeviceData <--> DeviceTorch
    DeviceData <--> ResetData
    DeviceData <--> LogData
    
    EnvReset -->|"reset_device()"| DeviceData
    
    Meta -.-> DeviceData
    SharedConstants -.-> DeviceData
```

**Data Manager in the WarpDrive System**

Sources: [warp_drive/managers/data_manager.py](), [warp_drive/managers/numba_managers/numba_data_manager.py]()

## Core Components

The Data Manager consists of several key internal data structures that organize and maintain different types of data:

```mermaid
classDiagram
    class CUDADataManager {
        +_meta_info
        +_host_data
        +_device_data_pointer
        +_scalar_data_list
        +_reset_data_list
        +_reset_target_to_pool
        +_log_data_list
        +_device_data_via_torch
        +_shared_constants
        +_shape
        +_dtype
        +push_data_to_device()
        +pull_data_from_device()
        +data_on_device_via_torch()
        +reset_device()
        +device_data()
        +meta_info()
        +shared_constant()
    }
    
    CUDADataManager <|-- PyCUDADataManager
    CUDADataManager <|-- NumbaDataManager
    
    class DataFeed {
        +add_data()
        +add_data_list()
        +add_pool_for_reset()
    }
    
    DataFeed --> CUDADataManager : prepares data for
```

**Data Manager Class Hierarchy**

Sources: [warp_drive/managers/data_manager.py:17-485]()

### Internal Data Structures

| Data Structure | Description | Purpose |
|----------------|-------------|---------|
| `_meta_info` | Maintains metadata as scalar integers or floats | Stores environment configuration details like number of agents and episode length |
| `_host_data` | Stores data on the CPU | Maintains a copy of all data pushed to the device |
| `_device_data_pointer` | Contains CUDA pointers to data on the GPU | Used by CUDA kernels to access data directly on the GPU |
| `_scalar_data_list` | Tracks scalar data items | Manages scalar data separately from arrays |
| `_reset_data_list` | Lists data arrays that need to be reset | Used for environment resets |
| `_reset_target_to_pool` | Maps reset targets to reset pools | Used for random resets from pools |
| `_log_data_list` | Lists data arrays to be logged | Used for tracking data across episodes |
| `_device_data_via_torch` | Contains PyTorch-accessible tensors | Allows direct PyTorch access to GPU data |
| `_shared_constants` | Stores shared constants | Provides constants for CUDA kernels |
| `_shape` | Records array shapes | Used for shape validation and memory allocation |
| `_dtype` | Records data types | Used for type validation and conversion |

Sources: [warp_drive/managers/data_manager.py:25-74]()

## Data Initialization and Transfer

The Data Manager provides methods to initialize data and transfer it between the host (CPU) and device (GPU).

### Initialization

When a Data Manager is created, it automatically initializes basic structures:

```python
cuda_data_manager = CUDADataManager(
    num_agents=5,          # Number of agents per environment
    num_envs=2,            # Number of parallel environments
    episode_length=100,    # Maximum episode length
    blocks_per_env=1       # Number of CUDA blocks per environment
)
```

During initialization, the Data Manager:
1. Creates metadata storage with environment parameters
2. Initializes a log mask for tracking episode progress
3. Sets up "done" flags for tracking environment completion
4. Prepares timestep tracking for each environment

Sources: [warp_drive/managers/data_manager.py:23-106]()

### Data Transfer

The primary method for transferring data to the GPU is `push_data_to_device()`. This method accepts a dictionary created with the `DataFeed` utility:

```mermaid
sequenceDiagram
    participant App as Application
    participant DF as DataFeed
    participant DM as DataManager
    participant GPU as GPU Memory
    
    App->>DF: add_data("observations", data)
    App->>DF: add_data("actions", data)
    App->>DF: add_pool_for_reset("obs_pool", data, "observations")
    
    App->>DM: push_data_to_device(data_feed)
    
    DM->>DM: Verify data types
    DM->>DM: Convert to 32-bit if needed
    DM->>DM: Register in host_data
    DM->>GPU: Transfer data to device
    
    Note over DM,GPU: For special flags:
    DM->>GPU: Create reset copies if needed
    DM->>GPU: Create log arrays if needed
    DM->>GPU: Register reset pools if provided
    
    App->>DM: pull_data_from_device("observations")
    DM->>GPU: Fetch data from device
    DM-->>App: Return data to host
```

**Data Transfer Workflow**

Sources: [warp_drive/managers/data_manager.py:193-365](), [warp_drive/utils/data_feed.py:8-105]()

## Special Data Handling Features

### PyTorch Integration

The Data Manager provides direct PyTorch access to data on the GPU, which is critical for efficient training. When data is pushed with `torch_accessible=True`, it can be accessed without copying via `data_on_device_via_torch()`.

```python
# Push with PyTorch accessibility
data_feed = DataFeed()
data_feed.add_data(name="observations", data=obs_array)
cuda_data_manager.push_data_to_device(data_feed, torch_accessible=True)

# Access via PyTorch (no copying)
observations_tensor = cuda_data_manager.data_on_device_via_torch("observations")
```

This integration is much faster than pulling data from the device, as demonstrated in the timing comparison below:

| Method | Operation | Time for 1000 operations |
|--------|-----------|--------------------------|
| Standard Pull | `pull_data_from_device()` | ~500-1000ms |
| PyTorch Access | `data_on_device_via_torch()` | ~0.1-1ms |

Sources: [warp_drive/managers/data_manager.py:376-388](), [tutorials/tutorial-1.a-warp_drive_basics.ipynb:450-529](), [tutorials/tutorial-1.b-warp_drive_basics.ipynb:410-381]()

### Environment Reset Mechanisms

The Data Manager supports two reset mechanisms for environments:

1. **Copy-based Reset**: When data is pushed with `save_copy_and_apply_at_reset=True`, a copy is saved and used to reset environments when needed.

2. **Pool-based Reset**: When a reset pool is added with `add_pool_for_reset()`, environments can be reset to randomly chosen states from the pool.

```mermaid
flowchart LR
    subgraph "Reset Mechanisms"
        direction TB
        A[Environment Data] --> B{Reset Type?}
        B -->|Copy-based| C["Use original copy\n(name_at_reset)"]
        B -->|Pool-based| D["Sample from pool\n(reset_target_to_pool)"]
        C --> E[Reset Environment]
        D --> E
    end
    
    subgraph "Reset Pool Example"
        direction TB
        P1["Position: [0,0]"] 
        P2["Position: [5,5]"]
        P3["Position: [10,10]"]
        P4["Position: [15,15]"]
        R[Random Selection]
        
        P1 --> R
        P2 --> R
        P3 --> R
        P4 --> R
        R --> S["Selected Position"]
    end
    
    E --> S
```

**Environment Reset Mechanisms**

Sources: [warp_drive/managers/data_manager.py:284-306](), [warp_drive/utils/data_feed.py:89-105](), [tests/warp_drive/numba_tests/test_pool_reset.py:61-74]()

### Logging Across Episodes

The Data Manager can automatically maintain logs of data across episodes. When data is pushed with `log_data_across_episode=True`, an additional array dimension is created to store the data at each timestep.

```
Original shape: (num_envs, num_agents, feature_dim)
Logged shape:   (episode_length+1, num_agents, feature_dim)
```

These logs can be accessed with `fetch_log()` to retrieve the complete history for analysis or visualization.

Sources: [warp_drive/managers/data_manager.py:307-339](), [warp_drive/managers/function_manager.py:326-388]()

## Data Manager Integration Points

The Data Manager interacts with several other components in the WarpDrive system:

```mermaid
flowchart TB
    DM["Data Manager"]
    FM["Function Manager"]
    ER["Environment Reset"]
    LS["Log Controller"]
    S["Sampler"]
    TM["Trainer Model"]
    EW["Environment Wrapper"]
    
    DM <-->|"device_data()"| FM
    DM <-->|"reset_data_list\nreset_target_to_pool"| ER
    DM <-->|"log_data_list"| LS
    DM <-->|"device_data_via_torch()"| TM
    DM <-->|"push/pull_data"| EW
    DM <-->|"data access for action sampling"| S
    
    classDef primary fill:#eee,stroke:#333,stroke-width:2px
    class DM primary
```

**Data Manager Integration with WarpDrive Components**

Sources: [warp_drive/managers/function_manager.py:104-115](), [warp_drive/managers/numba_managers/numba_function_manager.py:248-264]()

### Function Manager Integration

The Data Manager provides data access to CUDA kernels through the Function Manager:

```python
# Function Manager accesses data pointers from Data Manager
function_arguments = [
    cuda_data_manager.device_data("observations"),
    cuda_data_manager.device_data("actions"),
    cuda_data_manager.meta_info("n_agents")
]
```

The Function Manager's controllers (Sampler, Environment Reset, Log Controller) all receive the Data Manager as a parameter to access the necessary data.

Sources: [warp_drive/managers/function_manager.py:96-135](), [warp_drive/managers/numba_managers/numba_function_manager.py:296-348]()

### Trainer Integration

The Trainer accesses data directly through PyTorch tensors provided by the Data Manager:

```python
# Trainer accesses observations through PyTorch
observations = cuda_data_manager.data_on_device_via_torch("observations")
actions = cuda_data_manager.data_on_device_via_torch("actions")
rewards = cuda_data_manager.data_on_device_via_torch("rewards")

# These tensors can be used directly in PyTorch models
policy_output = policy_model(observations)
```

This direct access is crucial for the performance of WarpDrive, as it eliminates the need for copying data between the host and device during training.

Sources: [tutorials/tutorial-1.a-warp_drive_basics.ipynb:450-529](), [tutorials/tutorial-1.b-warp_drive_basics.ipynb:410-381]()

## Performance Considerations

The Data Manager is designed for high performance in GPU-accelerated reinforcement learning:

1. **Minimized Host-Device Transfers**: By keeping data on the GPU and providing direct access mechanisms, it minimizes costly data transfers.

2. **PyTorch Integration**: Direct tensor access through `data_on_device_via_torch()` is orders of magnitude faster than pulling data from the device.

3. **Automatic Type Conversion**: Data is automatically converted to 32-bit types for CUDA compatibility.

4. **Memory Management**: Different classes of data (reset, log, etc.) are managed efficiently to maximize GPU memory utilization.

5. **Contiguous Memory**: Arrays are ensured to be C-contiguous for optimal GPU memory access patterns.

Sources: [warp_drive/managers/data_manager.py:244-270](), [tutorials/tutorial-1.a-warp_drive_basics.ipynb:479-529](), [tutorials/tutorial-1.b-warp_drive_basics.ipynb:410-381]()

## Implementation Variants

WarpDrive provides two implementations of the Data Manager:

1. **PyCUDADataManager**: Based on the PyCUDA backend, leveraging the CUDA driver API for data management.

2. **NumbaDataManager**: Based on the Numba backend, using Numba's CUDA support for data management.

Both implementations provide the same API and can be used interchangeably, depending on which backend is chosen for the WarpDrive application.

Sources: [warp_drive/managers/data_manager.py:17-19](), [warp_drive/managers/numba_managers/numba_data_manager.py](), [warp_drive/managers/pycuda_managers/pycuda_data_manager.py]()

---

# Page: Function Manager

# Function Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb](tutorials/tutorial-1.a-warp_drive_basics.ipynb)
- [tutorials/tutorial-1.b-warp_drive_basics.ipynb](tutorials/tutorial-1.b-warp_drive_basics.ipynb)
- [tutorials/tutorial-2.a-warp_drive_sampler.ipynb](tutorials/tutorial-2.a-warp_drive_sampler.ipynb)
- [tutorials/tutorial-2.b-warp_drive_sampler.ipynb](tutorials/tutorial-2.b-warp_drive_sampler.ipynb)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



The Function Manager is a core component of the WarpDrive GPU-accelerated reinforcement learning framework. It manages CUDA kernel functions and their execution on the GPU, enabling efficient parallel processing across multiple agents and environments. The Function Manager provides a consistent interface for loading, initializing, and calling CUDA functions, supporting both PyCUDA and Numba backends.

For information about data management in WarpDrive, see [Data Manager](#4.1).

## Class Hierarchy Overview

```mermaid
classDiagram
    class CUDAFunctionManager {
        +initialize_default_functions()*
        +initialize_functions(func_names)*
        +get_function(fname)
        +block
        +grid
        +blocks_per_env
    }
    
    class PyCUDAFunctionManager {
        +load_cuda_from_source_code(code)
        +load_cuda_from_binary_file(cubin)
        +compile_and_load_cuda(env_name, template_files)
        +initialize_shared_constants()
    }
    
    class NumbaFunctionManager {
        +import_numba_from_source_code(numba_path)
        +import_numba_env_config()
        +dynamic_import_numba(env_name, template_files)
    }
    
    class CUDAFunctionFeed {
        +__call__(arguments)
    }
    
    CUDAFunctionManager <|-- PyCUDAFunctionManager
    CUDAFunctionManager <|-- NumbaFunctionManager
    CUDAFunctionManager -- CUDAFunctionFeed
```

Sources: [warp_drive/managers/function_manager.py:21-94](), [warp_drive/managers/numba_managers/numba_function_manager.py:28-245](), [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:43-395]()

## Base Function Manager

The `CUDAFunctionManager` is the abstract base class that defines the core functionality for managing CUDA functions. It's initialized with parameters that determine how CUDA kernels will be executed:

```mermaid
graph TD
    subgraph "CUDAFunctionManager Initialization"
        A["num_agents"] --> C["Block Size"]
        B["num_envs"] --> D["Grid Size"] 
        E["blocks_per_env"] --> F["Blocks per Environment"]
        C --> G["self._block = (ceiling(num_agents / blocks_per_env), 1, 1)"]
        D --> H["self._grid = (num_envs * blocks_per_env, 1)"]
    end
```

Sources: [warp_drive/managers/function_manager.py:28-68]()

The Function Manager maps agents and environments to CUDA architecture in the following way:
- Each environment is mapped to one or more blocks (determined by `blocks_per_env`)
- Each agent is mapped to a thread within its environment's block
- The `block` size is calculated as ceiling(num_agents / blocks_per_env)
- The `grid` size is calculated as (num_envs * blocks_per_env, 1)

### Key Methods

- **initialize_default_functions()**: Abstract method that initializes common functions used throughout WarpDrive like random number generation, action sampling, environment reset, and logging.
- **initialize_functions(func_names)**: Abstract method that initializes specific functions by name from the loaded CUDA module.
- **get_function(fname)**: Property that retrieves a CUDA function by name, allowing it to be executed from Python.

Sources: [warp_drive/managers/function_manager.py:70-81]()

## Backend-Specific Implementations

### PyCUDA Function Manager

The `PyCUDAFunctionManager` implements the Function Manager interface using PyCUDA as the backend. It provides methods to load CUDA code from source or binary files, compile CUDA templates, and manage CUDA functions.

Key methods include:
- **load_cuda_from_source_code(code)**: Loads and compiles CUDA source code
- **load_cuda_from_binary_file(cubin)**: Loads a pre-compiled CUDA binary file
- **compile_and_load_cuda(env_name, template_header_file, template_runner_file)**: Compiles template CUDA code with environment-specific parameters
- **initialize_shared_constants(data_manager, constant_names)**: Initializes shared constants in CUDA runtime

Sources: [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:95-388]()

### Numba Function Manager

The `NumbaFunctionManager` implements the Function Manager interface using Numba as the backend. It provides methods to import Numba code and dynamically compile it with environment-specific parameters.

Key methods include:
- **import_numba_from_source_code(numba_path)**: Imports Numba code from source
- **import_numba_env_config(template_header_file)**: Updates environment configuration header
- **dynamic_import_numba(env_name, template_header_file, template_runner_file)**: Dynamically imports and compiles Numba code

Sources: [warp_drive/managers/numba_managers/numba_function_manager.py:67-241]()

## Function Execution Flow

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant FM as "Function Manager"
    participant DM as "Data Manager"
    participant GPU as "GPU Kernel"
    
    Client->>FM: get_function("function_name")
    FM-->>Client: cuda_function
    
    Client->>DM: device_data("input_data")
    DM-->>Client: data_pointer
    
    Client->>GPU: cuda_function[grid, block](data_pointer, other_args...)
    Note over GPU: Execute CUDA kernel with<br>grid and block dimensions
    GPU-->>Client: Execution complete
```

Sources: [warp_drive/managers/function_manager.py:76-81](), [warp_drive/managers/numba_managers/numba_function_manager.py:234-241](), [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:381-388]()

## CUDAFunctionFeed

The `CUDAFunctionFeed` class serves as an intermediate layer to feed data arguments into CUDA functions. It ensures that the correct data pointers are passed to the functions in the right order.

```python
# Example usage of CUDAFunctionFeed
function_feed = CUDAFunctionFeed(data_manager)
function_arguments = function_feed(["observations", "actions", "rewards"])
cuda_function(*function_arguments)
```

Sources: [warp_drive/managers/function_manager.py:96-134]()

## Specialized Function Managers

WarpDrive includes several specialized managers built on top of the `CUDAFunctionManager` to handle common reinforcement learning operations:

```mermaid
graph TD
    subgraph "Function Manager Ecosystem"
        FM["CUDAFunctionManager"]
        
        subgraph "Specialized Managers"
            SM["CUDASampler"] --> FM
            ER["CUDAEnvironmentReset"] --> FM
            LC["CUDALogController"] --> FM
        end
        
        subgraph "GPU Functions"
            SF["Sampling Functions"] --> SM
            RF["Reset Functions"] --> ER
            LF["Logging Functions"] --> LC
        end
    end
```

Sources: [warp_drive/managers/function_manager.py:137-404]()

### CUDASampler

The `CUDASampler` provides functionality for sampling actions based on probability distributions directly on the GPU. This enables fast action selection for reinforcement learning algorithms without transferring data between CPU and GPU.

Key methods:
- **init_random(seed)**: Initializes random number generation on the GPU
- **register_actions(data_manager, action_name, num_actions)**: Registers an action array for sampling
- **sample(data_manager, distribution, action_name)**: Samples actions based on the provided distribution

Sources: [warp_drive/managers/function_manager.py:137-208](), [warp_drive/managers/numba_managers/numba_function_manager.py:248-365](), [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:486-590](), [tutorials/tutorial-2.b-warp_drive_sampler.ipynb:151-406]()

### CUDAEnvironmentReset

The `CUDAEnvironmentReset` manages environment resets when episodes terminate. It allows environments to automatically reset and restart without CPU intervention, significantly improving performance for multi-environment training.

Key methods:
- **reset_when_done(data_manager, mode, undo_done_after_reset)**: Resets environments that are marked as done
- **custom_reset(args, block, grid)**: Performs a custom reset operation
- **init_reset_pool(data_manager, seed)**: Initializes a pool of reset states for random resets

Sources: [warp_drive/managers/function_manager.py:211-293](), [warp_drive/managers/numba_managers/numba_function_manager.py:367-641](), [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:593-712](), [tests/warp_drive/numba_tests/test_pool_reset.py:23-141]()

### CUDALogController

The `CUDALogController` manages logging of data across episodes. It can log specific data arrays for a particular environment, even when multiple environments are running in parallel.

Key methods:
- **update_log(data_manager, step)**: Updates the log for the current step
- **reset_log(data_manager, env_id)**: Resets the log for a specific environment
- **fetch_log(data_manager, names, last_step)**: Fetches logged data from the device

Sources: [warp_drive/managers/function_manager.py:295-422](), [warp_drive/managers/numba_managers/numba_function_manager.py:644-728](), [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:399-484]()

## Integration with WarpDrive Framework

The Function Manager is integrated into the WarpDrive framework as shown in the following diagram:

```mermaid
graph TD
    subgraph "WarpDrive Framework"
        T["Trainer"] --> EW["EnvWrapper"]
        
        EW --> FM["Function Manager"]
        EW --> DM["Data Manager"]
        
        FM --> DM
        
        subgraph "Function Manager Components"
            FM --> SM["CUDASampler"]
            FM --> ER["CUDAEnvironmentReset"]
            FM --> LC["CUDALogController"]
        end
        
        subgraph "GPU Memory"
            DM --> OBS["Observations"]
            DM --> ACT["Actions"]
            DM --> RWD["Rewards"]
            DM --> DNE["Done Flags"]
        end
        
        SM --> ACT
        ER --> OBS
        ER --> DNE
        LC --> Logs["Logs"]
    end
```

Sources: [warp_drive/managers/function_manager.py:21-94]()

## Usage Example

Here's a simplified example of how to use the Function Manager with the Numba backend:

1. Create a Data Manager:
```python
from warp_drive.managers.numba_managers.numba_data_manager import NumbaDataManager
from warp_drive.utils.data_feed import DataFeed

cuda_data_manager = NumbaDataManager(num_agents=5, episode_length=10, num_envs=2)

# Push data to the device
data_feed = DataFeed()
data_feed.add_data(name="observations", data=initial_observations)
cuda_data_manager.push_data_to_device(data_feed)
```

2. Create and initialize a Function Manager:
```python
from warp_drive.managers.numba_managers.numba_function_manager import NumbaFunctionManager

cuda_function_manager = NumbaFunctionManager(
    num_agents=cuda_data_manager.meta_info("n_agents"),
    num_envs=cuda_data_manager.meta_info("n_envs")
)

# Import Numba source code
cuda_function_manager.import_numba_from_source_code("warp_drive.numba_includes.test_build")
```

3. Initialize and get CUDA functions:
```python
# Initialize default functions
cuda_function_manager.initialize_default_functions()

# Initialize custom functions
cuda_function_manager.initialize_functions(["step", "reset"])

# Get a function by name
step_function = cuda_function_manager.get_function("step")
```

4. Execute CUDA functions:
```python
# Execute the step function with appropriate grid and block dimensions
step_function[
    cuda_function_manager.grid, 
    cuda_function_manager.block
](
    cuda_data_manager.device_data("observations"),
    cuda_data_manager.device_data("actions"),
    cuda_data_manager.device_data("rewards")
)
```

5. Use specialized managers:
```python
from warp_drive.managers.numba_managers.numba_function_manager import NumbaSampler

# Create and initialize a sampler
cuda_sampler = NumbaSampler(function_manager=cuda_function_manager)
cuda_sampler.init_random(seed=42)

# Register actions
cuda_sampler.register_actions(
    cuda_data_manager, 
    action_name="actions", 
    num_actions=3
)

# Sample actions
cuda_sampler.sample(
    cuda_data_manager,
    distribution=policy_distribution,
    action_name="actions"
)
```

Sources: [tutorials/tutorial-2.b-warp_drive_sampler.ipynb:138-195](), [tutorials/tutorial-2.b-warp_drive_sampler.ipynb:247-284]()

## Performance Considerations

The Function Manager is designed to maximize performance for GPU-accelerated reinforcement learning:

1. **Minimized Data Transfer**: By executing functions directly on the GPU, the Function Manager eliminates expensive data transfers between CPU and GPU.

2. **Parallel Execution**: The Function Manager enables massive parallelization:
   - Each thread processes a single agent
   - Each block processes a single environment
   - Multiple environments run in parallel

3. **Backend Flexibility**: The Function Manager supports both PyCUDA and Numba backends, allowing users to choose the most suitable implementation for their needs.

4. **Efficient Memory Management**: The Function Manager works closely with the Data Manager to ensure efficient memory access patterns and minimal redundancy.

Sources: [warp_drive/managers/function_manager.py:21-94]()

## Function Manager in the Training Process

```mermaid
sequenceDiagram
    participant Trainer
    participant EnvWrapper
    participant FunctionManager
    participant DataManager
    participant GPU

    Trainer->>EnvWrapper: step_all_envs()
    EnvWrapper->>FunctionManager: get_function("step")
    FunctionManager-->>EnvWrapper: step_function
    
    EnvWrapper->>DataManager: device_data("observations")
    DataManager-->>EnvWrapper: observations_ptr
    EnvWrapper->>DataManager: device_data("actions")
    DataManager-->>EnvWrapper: actions_ptr
    EnvWrapper->>DataManager: device_data("rewards")
    DataManager-->>EnvWrapper: rewards_ptr
    
    EnvWrapper->>GPU: step_function(observations_ptr, actions_ptr, rewards_ptr)
    GPU-->>GPU: Execute step function in parallel
    
    EnvWrapper->>FunctionManager: get_sampler().sample()
    FunctionManager->>GPU: Execute sample function
    GPU-->>GPU: Sample actions in parallel
    
    EnvWrapper->>FunctionManager: get_resetter().reset_when_done()
    FunctionManager->>GPU: Execute reset function
    GPU-->>GPU: Reset done environments in parallel
    
    EnvWrapper-->>Trainer: Return step results
```

Sources: [warp_drive/managers/function_manager.py:21-404]()

## Summary

The Function Manager is a crucial component of the WarpDrive framework that enables GPU-accelerated reinforcement learning. It manages CUDA functions for environment stepping, action sampling, environment resetting, and data logging. By leveraging GPU parallelism and minimizing CPU-GPU transfers, it significantly improves the performance of reinforcement learning training. The Function Manager supports both PyCUDA and Numba backends, providing flexibility for different use cases.

---

# Page: Sampler, Reset, and Log Manager

# Sampler, Reset, and Log Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/tag_continuous/tag_continuous_step_numba.py](example_envs/tag_continuous/tag_continuous_step_numba.py)
- [example_envs/tag_gridworld/tag_gridworld_step_numba.py](example_envs/tag_gridworld/tag_gridworld_step_numba.py)
- [tests/warp_drive/numba_tests/test_ou_sampler.py](tests/warp_drive/numba_tests/test_ou_sampler.py)
- [tests/warp_drive/numba_tests/test_pool_reset.py](tests/warp_drive/numba_tests/test_pool_reset.py)
- [warp_drive/managers/data_manager.py](warp_drive/managers/data_manager.py)
- [warp_drive/managers/function_manager.py](warp_drive/managers/function_manager.py)
- [warp_drive/managers/numba_managers/numba_function_manager.py](warp_drive/managers/numba_managers/numba_function_manager.py)
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py](warp_drive/managers/pycuda_managers/pycuda_function_manager.py)
- [warp_drive/numba_includes/core/random.py](warp_drive/numba_includes/core/random.py)
- [warp_drive/numba_includes/core/reset.py](warp_drive/numba_includes/core/reset.py)
- [warp_drive/numba_includes/template_env_config.txt](warp_drive/numba_includes/template_env_config.txt)
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml](warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml)
- [warp_drive/utils/data_feed.py](warp_drive/utils/data_feed.py)

</details>



## Overview

This document details three specialized CUDA managers in the WarpDrive framework that handle critical GPU-accelerated reinforcement learning operations: action sampling, environment resetting, and logging. These components are essential for efficient RL training as they enable key operations to be performed directly on the GPU, minimizing costly CPU-GPU transfers.

These specialized managers work in conjunction with the core CUDA managers. For details about the core Data Manager and Function Manager, see [Data Manager](#4.1) and [Function Manager](#4.2).

## System Architecture

The following diagram illustrates how the Sampler, Reset, and Log Manager components fit into the WarpDrive architecture:

```mermaid
classDiagram
    class CUDAFunctionManager {
        +initialize_default_functions()
        +initialize_functions(func_names)
        +get_function(fname)
        +block
        +grid
        +blocks_per_env
    }
    
    class CUDADataManager {
        +push_data_to_device()
        +pull_data_from_device()
        +device_data()
        +data_on_device_via_torch()
        +reset_device()
    }
    
    class CUDASampler {
        +init_random()
        +register_actions()
        +sample()
    }
    
    class CUDAEnvironmentReset {
        +reset_when_done()
        +custom_reset()
        +init_reset_pool()
    }
    
    class CUDALogController {
        +update_log()
        +reset_log()
        +fetch_log()
    }
    
    class NumbaFunctionManager
    class PyCUDAFunctionManager
    class NumbaSampler
    class PyCUDASampler
    class NumbaEnvironmentReset
    class PyCUDAEnvironmentReset
    class NumbaLogController
    class PyCUDALogController
    
    CUDAFunctionManager <|-- NumbaFunctionManager
    CUDAFunctionManager <|-- PyCUDAFunctionManager
    
    CUDAFunctionManager --> CUDASampler
    CUDAFunctionManager --> CUDAEnvironmentReset
    CUDAFunctionManager --> CUDALogController
    
    CUDASampler <|-- NumbaSampler
    CUDASampler <|-- PyCUDASampler
    
    CUDAEnvironmentReset <|-- NumbaEnvironmentReset
    CUDAEnvironmentReset <|-- PyCUDAEnvironmentReset
    
    CUDALogController <|-- NumbaLogController
    CUDALogController <|-- PyCUDALogController
    
    CUDASampler --> CUDADataManager : "uses"
    CUDAEnvironmentReset --> CUDADataManager : "uses"
    CUDALogController --> CUDADataManager : "uses"
```

Sources:
- [warp_drive/managers/function_manager.py:21-169]()/
- [warp_drive/managers/function_manager.py:137-210]()/
- [warp_drive/managers/function_manager.py:211-294]()/
- [warp_drive/managers/function_manager.py:295-423]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:28-246]()/

## Action Sampler (CUDASampler)

The `CUDASampler` provides a fast, GPU-based implementation for sampling actions from policy distributions. It significantly outperforms CPU-based sampling methods like `torch.Categorical.sample()` for reinforcement learning applications.

### Key Features

- Fast GPU-based action sampling for discrete and continuous action spaces
- Support for random seed initialization for reproducibility
- Compatible with both Numba and PyCUDA backends
- Specialized handling for Ornstein-Uhlenbeck noise processes for continuous actions

### Workflow

```mermaid
sequenceDiagram
    participant T as Trainer
    participant S as CUDASampler
    participant D as CUDADataManager
    participant M as Policy Model

    T->>S: init_random(seed)
    T->>S: register_actions(data_manager, action_name, num_actions)
    
    loop For each step
        M->>T: Return action distribution
        T->>S: sample(data_manager, distribution, action_name)
        S->>D: Write sampled actions
        D->>T: Return actions for environment
    end
```

Sources:
- [warp_drive/managers/function_manager.py:137-210]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:248-365]()/
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:486-591]()/

### Implementation Details

#### Discrete Action Sampling

For discrete actions, the sampler:
1. Takes a probability distribution over possible actions (e.g., softmax output from a policy network)
2. Computes the cumulative distribution
3. Generates a random number between 0 and 1
4. Finds the corresponding action using binary search
5. Can also select the argmax action if exploration is disabled

```
Distribution → Cumulative Distribution → Random Number → Selected Action
```

#### Continuous Action Sampling (Ornstein-Uhlenbeck Process)

For continuous actions, particularly in algorithms like DDPG, the sampler:
1. Takes a deterministic action from the policy
2. Applies Ornstein-Uhlenbeck noise for exploration
3. The O-U process provides temporally correlated noise following the equation:
   `ou_next = (1 - damping) * ou + N(0, std_dev)`
   `action = deterministic_action + scale * ou`

Sources:
- [warp_drive/numba_includes/core/random.py:33-63]()/
- [warp_drive/numba_includes/core/random.py:66-105]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:731-817]()/

### Usage Example

To use the sampler with the Numba backend:

```python
# Initialize sampler
sampler = NumbaSampler(function_manager=function_manager)
sampler.init_random(seed=42)

# Register action space
sampler.register_actions(data_manager, "policy_action", num_actions=4)

# During training
action_distribution = policy_model(observations)  # Shape: [num_envs, num_agents, num_actions]
sampler.sample(data_manager, action_distribution, action_name="policy_action")
```

For continuous actions with Ornstein-Uhlenbeck noise:

```python
sampler.register_actions(data_manager, "policy_action", num_actions=1, is_deterministic=True)
deterministic_action = policy_model(observations)  # Shape: [num_envs, num_agents, 1]
sampler.sample(
    data_manager, 
    deterministic_action, 
    action_name="policy_action",
    damping=0.15,  # O-U damping factor
    stddev=0.2,    # Standard deviation of noise
    scale=1.0      # Scaling factor for noise
)
```

Sources:
- [tests/warp_drive/numba_tests/test_ou_sampler.py:42-82]()/

## Environment Reset Manager (CUDAEnvironmentReset)

The `CUDAEnvironmentReset` manages environment resets when episodes terminate, allowing environments to restart automatically without CPU intervention.

### Key Features

- On-GPU environment reset based on done flags
- Support for both deterministic resets and random resets from a pool
- Can handle 1D, 2D, and 3D data arrays
- Customizable reset functions for environment-specific logic

### Workflow

```mermaid
flowchart TD
    A["Environment Step"] --> B{"Environment\nDone?"}
    B -->|"No"| A
    B -->|"Yes"| C{"Reset Type?"}
    
    C -->|"Deterministic"| D["reset_when_done_deterministic()"]
    C -->|"From Pool"| E["reset_when_done_from_pool()"]
    
    D --> F["Copy Initial Values"]
    E --> G["Sample from Reset Pool"]
    
    F --> H["undo_done_flag_and_reset_timestep()"]
    G --> H
    
    H --> A
```

Sources:
- [warp_drive/managers/function_manager.py:211-294]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:367-641]()/

### Implementation Details

The reset manager supports two primary reset methods:

1. **Deterministic Reset**: Resets environment state variables to their initial values that were stored at the beginning of training.

2. **Reset from Pool**: Selects random values from a predefined pool of possible initial states, providing variability in episode starting conditions.

Both methods handle different data dimensions:
- 1D data: Simple scalar values per environment
- 2D data: Vector values per environment
- 3D data: Matrix values per environment (e.g., agent-specific features)

After resetting the environment state, the reset manager also:
- Clears the done flag for the reset environments
- Resets the timestep counter to zero

Sources:
- [warp_drive/numba_includes/core/reset.py:1-47]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:462-552]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:552-633]()/

### Reset Pool Mechanism

The reset pool mechanism allows for more diverse training by initializing environments with different starting conditions:

```mermaid
flowchart LR
    subgraph "Reset Pool"
        RP1["Initial State 1"]
        RP2["Initial State 2"]
        RP3["Initial State 3"]
        RP4["..."]
        RP5["Initial State N"]
    end
    
    subgraph "Environment Reset"
        RNG["RNG State"]
        RS["Random Selection"]
        A["Apply Selected State"]
    end
    
    RP1 --> RS
    RP2 --> RS
    RP3 --> RS
    RP4 --> RS
    RP5 --> RS
    
    RNG --> RS
    RS --> A
```

To register a reset pool, use the `DataFeed` helper:

```python
data_feed = DataFeed()
# Regular environment data
data_feed.add_data(name="position", data=initial_positions)
# Reset pool with multiple possible initial states
data_feed.add_pool_for_reset(
    name="position_reset_pool", 
    data=possible_initial_positions,  # Shape: [pool_size, ...same as position shape...]
    reset_target="position"
)
```

Sources:
- [warp_drive/utils/data_feed.py:89-105]()/
- [tests/warp_drive/numba_tests/test_pool_reset.py:48-74]()/

## Log Controller (CUDALogController)

The `CUDALogController` manages on-GPU logging of environment data across episodes, allowing efficient retrieval of trajectories for analysis and debugging.

### Key Features

- Tracks environment data throughout episodes
- Supports logging for a specific environment when running multiple environments
- Maintains a log mask to track valid timesteps
- Efficiently retrieves logged data back to the CPU

### Workflow

```mermaid
sequenceDiagram
    participant E as Environment
    participant L as CUDALogController
    participant D as CUDADataManager
    participant T as Trainer
    
    L->>D: reset_log(env_id=0)
    
    loop For each timestep
        E->>D: Update environment data
        L->>D: update_log(step)
        L->>L: last_valid_step += 1
    end
    
    T->>L: fetch_log(names=["reward", "observation"])
    L->>D: Pull logged data
    D->>L: Return data arrays
    L->>T: Return logs[0:last_valid_step+1]
```

Sources:
- [warp_drive/managers/function_manager.py:295-423]()/
- [warp_drive/managers/numba_managers/numba_function_manager.py:644-729]()/

### Implementation Details

#### Log Management

The log controller maintains a log mask array to track which timesteps contain valid data. When an environment is reset, the log mask is initialized to zeros. As the environment progresses, each valid timestep is marked with a 1 in the mask.

For each logged variable, the data manager creates a larger array with an additional time dimension that can store values for the entire episode:

```
Original shape: [num_envs, num_agents, ...]
Logged shape:   [episode_length+1, num_agents, ...]
```

The log controller only stores data for a single environment (specified by `env_id`), even when running multiple environments in parallel.

Sources:
- [warp_drive/managers/numba_managers/numba_function_manager.py:665-721]()/
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:420-483]()/

#### Data Retrieval

The `fetch_log` method retrieves logged data up to the most recent valid timestep. It performs validation to ensure data consistency and can limit the returned data to a specified end step.

To register a variable for logging, use the `DataFeed` helper with the `log_data_across_episode` flag:

```python
data_feed = DataFeed()
data_feed.add_data(
    name="reward", 
    data=initial_rewards,
    log_data_across_episode=True  # Enable logging across the episode
)
```

Sources:
- [warp_drive/managers/function_manager.py:353-389]()/

## Integration with Environment Step Functions

The following diagram illustrates how these managers integrate with the environment step function in a typical RL workflow:

```mermaid
sequenceDiagram
    participant T as Trainer
    participant E as Environment
    participant S as CUDASampler
    participant R as CUDAEnvironmentReset
    participant L as CUDALogController
    
    loop For each episode
        L->>L: reset_log()
        
        loop For each step
            E->>E: Compute observations
            T->>S: sample(policy_distribution)
            S->>E: Apply actions
            E->>E: Step environment
            E->>E: Compute rewards & dones
            L->>L: update_log(step)
            
            alt If any environment done
                R->>E: reset_when_done()
            end
        end
        
        T->>L: fetch_log()
    end
```

Sources:
- [example_envs/tag_continuous/tag_continuous_step_numba.py:411-578]()/
- [example_envs/tag_gridworld/tag_gridworld_step_numba.py:98-214]()/

## Example: Tag Environment Implementation

The WarpDrive framework includes example environments that demonstrate the usage of these managers. In the Tag environment, agents (taggers) try to catch another agent (runner). These environments use:

1. **CUDASampler** to sample discrete movement actions
2. **CUDAEnvironmentReset** to reset environments when the runner is caught or the maximum episode length is reached
3. **CUDALogController** to track rewards, agent positions, and other metrics throughout episodes

For a continuous action version:

```python
# In the environment step function
CudaTagContinuousGenerateObservation(...)
CudaTagContinuousComputeReward(...)
```

For a gridworld version:

```python
# In the environment step function
NumbaTagGridWorldGenerateObservation(...)
# Later in the step function
if env_timestep_arr[kEnvId] == episode_length or num_total_tagged[0] > 0:
    if kThisAgentId == 0:
        done_arr[kEnvId] = 1  # Mark environment as done, will trigger reset
```

Sources:
- [example_envs/tag_continuous/tag_continuous_step_numba.py:531-578]()/
- [example_envs/tag_gridworld/tag_gridworld_step_numba.py:197-214]()/
- [warp_drive/training/run_configs/tag_gridworld_with_reset_pool.yaml:1-50]()/

## Backend-Specific Implementations

WarpDrive supports two GPU backends: Numba and PyCUDA. Each specialized manager has backend-specific implementations:

| Feature | Numba Implementation | PyCUDA Implementation |
|---------|---------------------|----------------------|
| **Sampler** | Uses Numba CUDA random state management | Uses CUDA C/C++ random state management |
| **Reset** | Supports both deterministic and pool-based reset | Currently only supports deterministic reset |
| **Logger** | Directly implemented in Python/Numba | Calls compiled CUDA C/C++ functions |

The choice between backends depends on performance requirements and integration needs. The Numba backend offers more flexibility and ease of development, while the PyCUDA backend may provide better performance for certain operations.

Sources:
- [warp_drive/managers/numba_managers/numba_function_manager.py:248-817]()/
- [warp_drive/managers/pycuda_managers/pycuda_function_manager.py:486-626]()/

## Summary

The Sampler, Reset, and Log Manager components in WarpDrive provide essential functionality for GPU-accelerated reinforcement learning:

1. **CUDASampler**: Enables fast, on-GPU sampling of actions from policy distributions
2. **CUDAEnvironmentReset**: Manages automatic environment resets when episodes terminate
3. **CUDALogController**: Provides efficient logging of environment data across episodes

These components work together to minimize CPU-GPU transfers and enable highly efficient RL training. By keeping these operations on the GPU, WarpDrive achieves significant performance improvements compared to traditional CPU-based implementations.

---

# Page: Training System

# Training System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/models/fully_connected.py](warp_drive/training/models/fully_connected.py)
- [warp_drive/training/utils/data_loader.py](warp_drive/training/utils/data_loader.py)

</details>



## Purpose and Scope

The Training System is a core component of WarpDrive that manages the reinforcement learning training process. It handles policy model initialization, rollout generation, loss computation, and model parameter updates. This document covers the architecture of the training system, its data flow, policy models, and the training process.

For information about the Environment Wrapper component, see [Environment Wrapper](#3).
For information about CUDA Managers that handle GPU data and function execution, see [CUDA Managers](#4).

## System Architecture

### Training Components and Relationships

```mermaid
graph TD
    subgraph "Training System"
        Trainer["TrainerBase"]
        TrainerA2C["TrainerA2C"]
        TrainerDDPG["TrainerDDPG"]
        PolicyModels["Policy Models"]
        DataLoading["Data Loading"]
    end
    
    subgraph "Environment System"
        EnvWrapper["EnvWrapper"]
        CUDADataManager["CUDADataManager"]
        CUDAFunctionManager["CUDAFunctionManager"]
    end
    
    Trainer --> TrainerA2C
    Trainer --> TrainerDDPG
    Trainer --> PolicyModels
    Trainer --> DataLoading
    Trainer --> EnvWrapper
    
    DataLoading --> CUDADataManager
    EnvWrapper --> CUDADataManager
    EnvWrapper --> CUDAFunctionManager
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:107-115]()

The Training System consists of several key components:

1. **Trainer Base Class**: Central component that orchestrates the training process, including initializing environments, models, and algorithms, managing the training loop, and tracking metrics.

2. **Algorithm-Specific Trainers**: Specialized implementations for different reinforcement learning algorithms (A2C, DDPG, PPO), each with their own parameter update logic.

3. **Policy Models**: Neural network models that represent agent policies, including architectures like `FullyConnected`.

4. **Data Loading Component**: Utilities for creating data placeholders, pushing data to the GPU, and managing training batches.

The Training System interacts closely with the Environment Wrapper, which manages environment execution, and the CUDA Managers, which handle GPU data transfer and function execution.

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-384]()

### Trainer Class Hierarchy

```mermaid
classDiagram
    class TrainerBase {
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_update_model_params()*
        +load_model_checkpoint()
        +graceful_close()
    }
    
    class TrainerA2C {
        +_update_model_params()
    }
    
    class TrainerDDPG {
        +_update_model_params()
    }
    
    class TrainerPPO {
        +_update_model_params()
    }
    
    TrainerBase <|-- TrainerA2C
    TrainerBase <|-- TrainerDDPG
    TrainerBase <|-- TrainerPPO
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-384](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:466-467]()

The `TrainerBase` class provides common functionality for all trainers, including:
- Training loop management via the `train()` method
- Rollout generation with `_generate_rollout_batch()`
- Action sampling with `_sample_actions()`
- Abstract method `_update_model_params()` to be implemented by subclasses
- Model checkpoint loading and saving
- Clean resource management via `graceful_close()`

Algorithm-specific trainers like `TrainerA2C`, `TrainerDDPG`, and `TrainerPPO` inherit from `TrainerBase` and implement the `_update_model_params()` method according to their respective algorithms.

## Policy Models

### Fully Connected Model Architecture

```mermaid
classDiagram
    class ModelBaseFullyConnected {
        +base_initialize()
        +setup_action_properties()
        +setup_model_params()
    }
    
    class FullyConnected {
        +forward(obs, action)
        +fc_dims
        +flattened_obs_size
        +policy_head
        +vf_head
    }
    
    ModelBaseFullyConnected <|-- FullyConnected
```

Sources: [warp_drive/training/models/fully_connected.py:20-90]()

The primary policy model in WarpDrive is the `FullyConnected` class, which implements a fully connected neural network with:

- Customizable hidden layer dimensions via the `fc_dims` parameter
- Support for both discrete and continuous action spaces
- Policy head for action probability output
- Value function head for state-value estimation
- Action masking for enforcing valid action selection

The model's forward pass calculates action probabilities and value function estimates:

```python
def forward(self, obs=None, action=None):
    # Feed through the FC layers
    ip = obs
    for layer in range(len(self.fc)):
        op = self.fc[str(layer)](ip)
        ip = op
    logits = op
    
    # Calculate action probabilities and value function
    ...
    return action_probs, vals
```

Sources: [warp_drive/training/models/fully_connected.py:51-89]()

## Data Management

### Data Structures and Flow

```mermaid
graph TD
    subgraph "Data Structures"
        ObsPlaceholders["Observation Placeholders"]
        ActionPlaceholders["Action Placeholders"]
        RewardPlaceholders["Reward Placeholders"]
        DonePlaceholders["Done Flag Placeholders"]
        ObsBatches["Processed Observation Batches"]
        ActionBatches["Action Batches"]
        RewardBatches["Reward Batches"]
        DoneBatches["Done Flag Batches"]
    end
    
    subgraph "Data Loading Process"
        CreatePlaceholders["create_and_push_data_placeholders()"]
        ProcessObs["_process_observations()"]
        StoreRollout["_store_rollout_step()"]
    end
    
    CreatePlaceholders --> ObsPlaceholders
    CreatePlaceholders --> ActionPlaceholders
    CreatePlaceholders --> RewardPlaceholders
    CreatePlaceholders --> DonePlaceholders
    
    ProcessObs --> ObsBatches
    StoreRollout --> ActionBatches
    StoreRollout --> RewardBatches
    StoreRollout --> DoneBatches
```

Sources: [warp_drive/training/utils/data_loader.py:30-240]()

The data loading system creates and manages various data structures:

1. **Observation Placeholders**: Store environment observations for each agent
2. **Action Placeholders**: Store sampled actions to be sent to the environment
3. **Reward Placeholders**: Store rewards received from the environment
4. **Done Flag Placeholders**: Indicate which environments have completed episodes
5. **Training Batches**: Collect data across multiple environment steps for batch training

The system supports different configurations:
- Shared placeholders for all policies or separate placeholders per policy
- Support for different observation space types (Box, Dict)
- Support for different action space types (Discrete, MultiDiscrete, Box)

The key function `create_and_push_data_placeholders()` handles:
- Validating policy to agent mapping
- Validating observation and action spaces
- Creating appropriate placeholders based on space types
- Pushing placeholders to the GPU
- Creating batch data structures for training

Sources: [warp_drive/training/utils/data_loader.py:145-240]()

## Training Process

### Training Process Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Trainer as "Trainer"
    participant Env as "EnvWrapper"
    participant Models as "Policy Models"
    participant DataLoader as "Data Loader"
    
    User->>Trainer: __init__(env_wrapper, config, policy_map)
    Trainer->>DataLoader: create_and_push_data_placeholders()
    Trainer->>Models: Initialize policy models
    
    User->>Trainer: train()
    
    loop for num_episodes
        Trainer->>Trainer: _generate_rollout_batch()
        
        loop for batch_size_per_env
            Trainer->>Models: forward(observations)
            Models-->>Trainer: action_probs, values
            Trainer->>Trainer: _sample_actions(action_probs)
            Trainer->>Env: step_all_envs(actions)
            Env-->>Trainer: observations, rewards, dones
        end
        
        Trainer->>Trainer: Compute losses
        Trainer->>Models: _update_model_params()
        
        alt if metrics_log_freq reached
            Trainer->>User: Log metrics
        end
        
        alt if model_params_save_freq reached
            Trainer->>User: Save model checkpoint
        end
    end
    
    User->>Trainer: graceful_close()
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-467](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:545-546]()

### Configuration Setup

Training begins with defining a configuration dictionary that specifies all training parameters:

```python
run_config = {
    "env": {
        "num_taggers": 5,
        "num_runners": 100,
        # Environment parameters
    },
    "trainer": {
        "num_envs": 400,  # Number of parallel environments
        "train_batch_size": 10000,  # Total batch size for training
        "num_episodes": 500,  # Number of episodes to train for
    },
    "policy": {
        "runner": {
            "to_train": True,
            "algorithm": "A2C",
            "gamma": 0.98,  # Discount factor
            "lr": 0.005,  # Learning rate
            "model": {
                "type": "fully_connected", 
                "fc_dims": [256, 256]  # Hidden layer dimensions
            },
        },
        "tagger": {
            # Similar parameters for tagger policy
        }
    },
    "saving": {
        "metrics_log_freq": 100,  # How often to log metrics
        "model_params_save_freq": 5000  # How often to save checkpoints
    }
}
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:202-273]()

### Environment and Policy Setup

After configuration, the environment wrapper and policy-to-agent mapping are created:

```python
# Create environment wrapper
env_wrapper = EnvWrapper(
    env_obj=TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
)

# Define policy to agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}
```

The `policy_tag_to_agent_id_map` dictates which agents use which policies, allowing different agent types to have separate policies.

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-341]()

### Training Execution

The training process is executed by creating a `Trainer` object and calling its `train()` method:

```python
# Create trainer
trainer = Trainer(env_wrapper, run_config, policy_tag_to_agent_id_map)

# Start training
trainer.train()

# Clean up resources when done
trainer.graceful_close()
```

During training, the `Trainer`:
1. Resets environments at the start of each episode
2. Generates rollouts by stepping through environments multiple times
3. Evaluates policy models to get action probabilities
4. Samples actions from the probabilities
5. Steps the environments with the sampled actions
6. Computes losses based on rewards and value estimates
7. Updates policy model parameters using the specified algorithm
8. Logs metrics and saves checkpoints at specified intervals

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-475](), [tutorials/simple-end-to-end-example.ipynb:177-203]()

## Data Flow During Training

```mermaid
graph TD
    subgraph "GPU Memory"
        EnvState["Environment State Data"]
        ObsData["Observation Data"]
        ActionProbs["Action Probabilities"]
        SampledActions["Sampled Actions"]
        RewardData["Reward Data"]
        DoneFlags["Done Flags"]
        ValueEst["Value Estimates"]
        Losses["Loss Values"]
    end
    
    subgraph "Processing"
        Forward["Policy Forward Pass"]
        ActionSample["Action Sampling"]
        EnvStep["Environment Step"]
        LossCalc["Loss Calculation"]
        ParamUpdate["Parameter Update"]
    end
    
    EnvState --> ObsData
    ObsData --> Forward
    Forward --> ActionProbs
    Forward --> ValueEst
    ActionProbs --> ActionSample
    ActionSample --> SampledActions
    SampledActions --> EnvStep
    EnvStep --> EnvState
    EnvStep --> RewardData
    EnvStep --> DoneFlags
    
    ObsData --> LossCalc
    RewardData --> LossCalc
    ValueEst --> LossCalc
    LossCalc --> Losses
    Losses --> ParamUpdate
    ParamUpdate --> Forward
```

Sources: [warp_drive/training/utils/data_loader.py:30-240](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:370-475]()

The key innovation of the WarpDrive training system is keeping all data and computation on the GPU throughout the training process, minimizing costly CPU-GPU transfers. This diagram shows how data flows within GPU memory during training:

1. **Environment State Data**: Raw environment state residing in GPU memory
2. **Observation Data**: Processed observations extracted from environment state
3. **Policy Forward Pass**: Neural network evaluation of observations
4. **Action Probabilities**: Output from policy networks
5. **Action Sampling**: Stochastic selection of actions based on probabilities
6. **Environment Step**: Advancing environment state based on actions
7. **Loss Calculation**: Computing RL algorithm losses from rewards and values
8. **Parameter Update**: Applying gradients to policy networks

This tight GPU-contained feedback loop enables the high performance of WarpDrive compared to traditional CPU-based or hybrid CPU-GPU RL implementations.

## Advanced Features

### Multi-GPU Training

```mermaid
graph TD
    subgraph "Distributed Training Architecture"
        CP["CPU Host Process"]
        
        subgraph "GPU 0"
            GP0["GPU Worker 0"]
            M0["Policy Models 0"]
            E0["Environments 0"]
        end
        
        subgraph "GPU 1"
            GP1["GPU Worker 1"]
            M1["Policy Models 1"]
            E1["Environments 1"]
        end
        
        subgraph "GPU n"
            GPn["GPU Worker n"]
            Mn["Policy Models n"]
            En["Environments n"]
        end
    end
    
    CP --> GP0
    CP --> GP1
    CP --> GPn
    
    GP0 <--> GP1
    GP1 <--> GPn
    GP0 <--> GPn
    
    GP0 --> M0
    GP0 --> E0
    GP1 --> M1
    GP1 --> E1
    GPn --> Mn
    GPn --> En
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:22-29]()

WarpDrive supports distributed training across multiple GPUs with the following architecture:

1. **CPU Host Process**: Initializes multiple child processes, one for each GPU
2. **GPU Workers**: Each manages its own WarpDrive instance on a separate GPU
3. **Environment Simulation**: Each GPU runs its own set of parallel environments
4. **Model Synchronization**: Uses PyTorch's DistributedDataParallel for gradient synchronization

To use multi-GPU training, specify the `num_devices` and `device_id` parameters when creating the trainer:

```python
trainer = Trainer(
    env_wrapper,
    run_config,
    policy_tag_to_agent_id_map,
    num_devices=num_gpus,
    device_id=device_id,
)
```

WarpDrive can also automatically determine the optimal number of environments and batch size to maximize GPU utilization through binary search algorithms.

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-19](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:50-67]()

### Parameter Scheduling

WarpDrive supports parameter scheduling for adjusting hyperparameters during training:

```python
"entropy_coeff": [
    [0, 0.5],       # Start with value 0.5 at iteration 0
    [2000000, 0.05] # Linearly decay to 0.05 by iteration 2000000
]
```

This feature enables adaptive hyperparameters that change throughout training:
- Learning rate annealing to fine-tune convergence
- Entropy coefficient decay to balance exploration and exploitation
- Reward scaling adjustments as training progresses

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

## Minimal End-to-End Example

The following example shows a complete but minimal end-to-end training setup:

```python
# Create environment wrapper
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend='pycuda',
)

# Define policy to agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# Create trainer and train
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer.train()

# Clean up resources
trainer.graceful_close()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:177-203]()

This example demonstrates the essential steps for using the Training System:
1. Create the environment wrapper 
2. Define the policy-to-agent mapping
3. Create the trainer with configuration
4. Start training
5. Clean up resources when complete

## Summary

The WarpDrive Training System provides a high-performance framework for reinforcement learning by keeping all data and computation on the GPU. It supports multiple RL algorithms, policy models, and environment types, with advanced features like multi-GPU training and parameter scheduling. By minimizing CPU-GPU transfers and maximizing GPU utilization, it achieves significant speedups compared to traditional RL implementations.

---

# Page: Trainer Base and Implementation

# Trainer Base and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_ring_buffer.py](tests/warp_drive/numba_tests/test_ring_buffer.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/algorithms/policygradient/ddpg.py](warp_drive/training/algorithms/policygradient/ddpg.py)
- [warp_drive/training/models/model_base.py](warp_drive/training/models/model_base.py)
- [warp_drive/training/run_configs/default_configs.yaml](warp_drive/training/run_configs/default_configs.yaml)
- [warp_drive/training/run_configs/single_pendulum.yaml](warp_drive/training/run_configs/single_pendulum.yaml)
- [warp_drive/training/run_configs/tag_continuous.yaml](warp_drive/training/run_configs/tag_continuous.yaml)
- [warp_drive/training/run_configs/tag_gridworld.yaml](warp_drive/training/run_configs/tag_gridworld.yaml)
- [warp_drive/training/scripts/example_training_script_numba.py](warp_drive/training/scripts/example_training_script_numba.py)
- [warp_drive/training/trainers/trainer_a2c.py](warp_drive/training/trainers/trainer_a2c.py)
- [warp_drive/training/trainers/trainer_base.py](warp_drive/training/trainers/trainer_base.py)
- [warp_drive/training/trainers/trainer_ddpg.py](warp_drive/training/trainers/trainer_ddpg.py)
- [warp_drive/training/utils/ring_buffer.py](warp_drive/training/utils/ring_buffer.py)

</details>



This document describes the trainer system in WarpDrive, which is responsible for coordinating the reinforcement learning (RL) training process. The trainer system provides a framework for implementing various RL algorithms while leveraging WarpDrive's GPU-accelerated environment execution.

## Overview and Purpose

The trainer system serves as the central orchestration component for RL training in WarpDrive. It manages the entire training workflow, from generating environment rollouts to optimizing policy parameters. The system is designed with a base class that defines the common structure and specialized implementations for different RL algorithms.

Key responsibilities of the trainer system include:
- Coordinating environment stepping and reset across parallel environments
- Policy evaluation and action sampling
- Collecting and organizing experience data
- Updating policy models based on collected experiences
- Logging metrics and saving model checkpoints

```mermaid
flowchart TD
    subgraph "Trainer System Architecture"
        TrainerBase["TrainerBase (Abstract)"]
        TA2C["TrainerA2C"]
        TDDPG["TrainerDDPG"]
        
        TrainerBase --> TA2C
        TrainerBase --> TDDPG
    end
    
    subgraph "WarpDrive Components"
        EnvWrapper["EnvWrapper"]
        CUDAManagers["CUDA Managers (Data/Function)"]
        PolicyModels["Policy Models"]
        Algorithms["RL Algorithms (A2C/PPO/DDPG)"]
    end
    
    TrainerBase --> EnvWrapper
    TrainerBase --> CUDAManagers
    TrainerBase --> PolicyModels
    TA2C --> Algorithms
    TDDPG --> Algorithms
```

Sources: [warp_drive/training/trainers/trainer_base.py:69-355](). [warp_drive/training/trainers/trainer_a2c.py:44-384](). [warp_drive/training/trainers/trainer_ddpg.py:54-533]().

## Trainer Class Hierarchy

The trainer system follows an object-oriented design with an abstract base class and concrete implementations for specific RL algorithms.

```mermaid
classDiagram
    class TrainerBase {
        +env_wrapper: EnvWrapper
        +cuda_envs: EnvWrapper
        +cuda_sample_controller: CUDASampler
        +policies: list
        +policies_to_train: list
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_initialize_policy_algorithm()*
        +_initialize_policy_model()*
        +_send_policy_model_to_device()*
        +_initialize_optimizer()*
        +_evaluate_policies()*
        +_update_model_params()*
        +save_model_checkpoint()*
    }
    
    class TrainerA2C {
        +models: dict
        +optimizers: dict
        +lr_schedules: dict
        +_initialize_policy_algorithm()
        +_initialize_policy_model()
        +_update_model_params()
    }
    
    class TrainerDDPG {
        +actor_models: dict
        +critic_models: dict
        +target_actor_models: dict
        +target_critic_models: dict
        +ring_buffer: RingBufferManager
        +_initialize_policy_algorithm()
        +_initialize_policy_model()
        +_update_model_params()
    }
    
    TrainerBase <|-- TrainerA2C
    TrainerBase <|-- TrainerDDPG
```

### TrainerBase

The `TrainerBase` class serves as an abstract base class that defines the structure and common functionality for all trainer implementations. It establishes the interface through abstract methods that must be implemented by subclasses to support different RL algorithms.

Key components of `TrainerBase`:

1. **Initialization**: Sets up the trainer with an environment wrapper, configuration, policy-to-agent mapping, and performance tracking.

2. **Training Loop**: The `train()` method implements the high-level training loop, which repeatedly generates rollouts and updates model parameters.

3. **Abstract Methods**: Defines methods that must be implemented by subclasses:
   - `_initialize_policy_algorithm`
   - `_initialize_policy_model`
   - `_send_policy_model_to_device`
   - `_initialize_optimizer`
   - `_evaluate_policies`
   - `_update_model_params`
   - `save_model_checkpoint`

4. **Common Utilities**: Provides utility methods for generating rollouts, sampling actions, and tracking rewards and metrics.

Sources: [warp_drive/training/trainers/trainer_base.py:69-355]().

### TrainerA2C

The `TrainerA2C` class implements the `TrainerBase` for the Advantage Actor-Critic (A2C) and Proximal Policy Optimization (PPO) algorithms. It maintains a single policy network with both policy and value heads for each agent group.

Key features:
- Supports both A2C and PPO algorithms
- Maintains dictionaries of models, optimizers, and learning rate schedules for each policy
- Implements policy evaluation and parameter updates specific to actor-critic methods

Sources: [warp_drive/training/trainers/trainer_a2c.py:44-384]().

### TrainerDDPG

The `TrainerDDPG` class implements the `TrainerBase` for the Deep Deterministic Policy Gradient (DDPG) algorithm. It maintains separate actor and critic networks, as well as target networks for each.

Key features:
- Maintains separate actor and critic models, plus target networks for each
- Uses a ring buffer to store trajectory data for efficient experience replay
- Implements soft updates between the main networks and target networks

Sources: [warp_drive/training/trainers/trainer_ddpg.py:54-533]().

## Training Process Flow

The training process in WarpDrive follows a specific flow orchestrated by the trainer system. This section details the steps involved in the training loop.

```mermaid
sequenceDiagram
    participant T as Trainer
    participant EW as EnvWrapper
    participant Models as Policy Models
    participant RL as RL Algorithm
    
    T->>EW: reset_all_envs()
    
    loop for num_iterations
        T->>T: _generate_rollout_batch()
        loop for batch_size
            T->>Models: _evaluate_policies()
            Models-->>T: action probabilities
            T->>T: _sample_actions()
            T->>EW: step_all_envs()
            EW-->>T: observations, rewards, done flags
            T->>EW: reset_only_done_envs()
        end
        
        T->>RL: compute_loss_and_metrics()
        RL-->>T: loss, metrics
        T->>Models: update_model_params()
        
        alt if save_freq reached
            T->>T: save_model_checkpoint()
        end
        
        alt if log_freq reached
            T->>T: _log_metrics()
        end
    end
```

### Initialization Phase

1. **Environment Setup**: The trainer initializes the environment wrapper and pushes data arrays to the GPU.
2. **Policy Initialization**: Policy models, optimizers, and learning rate schedules are created and initialized.
3. **Memory Allocation**: Data placeholders for observations, actions, rewards, and done flags are created on the GPU.

Sources: [warp_drive/training/trainers/trainer_base.py:75-317]().

### Rollout Generation Phase

The `_generate_rollout_batch()` method orchestrates the collection of experience data:

1. **Policy Evaluation**: Policy models evaluate the current observation to produce action probabilities.
2. **Action Sampling**: Actions are sampled from the probability distributions.
3. **Environment Stepping**: The environment is stepped forward using the sampled actions.
4. **Bookkeeping**: Rewards and done flags are recorded and organized.
5. **Environment Reset**: Environments that have reached a terminal state are reset.

Sources: [warp_drive/training/trainers/trainer_base.py:357-436]().

### Learning Phase

The `_update_model_params()` method (implemented differently in each trainer subclass) handles policy optimization:

1. **Loss Computation**: The RL algorithm computes the loss based on collected experiences.
2. **Gradient Calculation**: Gradients of the loss with respect to model parameters are calculated.
3. **Parameter Update**: Model parameters are updated using the calculated gradients.
4. **Metric Logging**: Training metrics are logged for monitoring.

Sources: [warp_drive/training/trainers/trainer_a2c.py:218-339](), [warp_drive/training/trainers/trainer_ddpg.py:305-446]().

## Specialized Trainer Implementations

### A2C/PPO Trainer

The `TrainerA2C` class supports both the A2C and PPO algorithms. It initializes policy models with both policy and value function heads.

Key implementation details:

1. **Policy Evaluation**:
   - Processes observations through the policy model to get action probabilities and value estimates
   - For multiple policies, combines probabilities across policies when they share action placeholders

2. **Parameter Updates**:
   - Computes losses using either A2C or PPO algorithms
   - Updates model parameters with gradient descent
   - Clips gradients to prevent exploding gradients

Sources: [warp_drive/training/trainers/trainer_a2c.py:73-114](), [warp_drive/training/trainers/trainer_a2c.py:218-339]().

### DDPG Trainer

The `TrainerDDPG` class implements the DDPG algorithm, which is designed for continuous action spaces.

Key implementation details:

1. **Network Architecture**:
   - Maintains separate actor and critic networks
   - Also maintains target networks (copies of the actor and critic networks) for stable learning
   - Performs soft updates between main and target networks

2. **Experience Management**:
   - Uses a ring buffer to store and manage trajectory data
   - The ring buffer efficiently maintains a circular queue of experience data

3. **Parameter Updates**:
   - Computes actor loss based on the critic's evaluation of the actor's policy
   - Computes critic loss based on temporal difference (TD) errors
   - Separately updates actor and critic networks

Sources: [warp_drive/training/trainers/trainer_ddpg.py:95-193](), [warp_drive/training/trainers/trainer_ddpg.py:305-446](), [warp_drive/training/utils/ring_buffer.py:5-86]().

## Data Flow and Memory Management

The trainer system efficiently manages data flow between different components, with a focus on keeping as much data as possible on the GPU to minimize CPU-GPU transfers.

```mermaid
flowchart TD
    subgraph "GPU Memory"
        EnvData["Environment Data Arrays"]
        ObsData["Observation Arrays"]
        ActionData["Action Arrays"]
        RewardData["Reward Arrays"]
        DoneData["Done Flag Arrays"]
        BatchData["Batch Data Arrays/Ring Buffer"]
        
        EnvData --> ObsData
        ObsData --> PolicyModels
        PolicyModels --> ActionProbs
        ActionProbs --> Sampler
        Sampler --> ActionData
        ActionData --> EnvStep
        EnvStep --> RewardData
        EnvStep --> DoneData
        EnvStep --> ObsData
        
        ObsData --> BatchData
        ActionData --> BatchData
        RewardData --> BatchData
        DoneData --> BatchData
    end
    
    subgraph "CPU Memory"
        Config["Configuration Parameters"]
        Metrics["Training Metrics"]
        Checkpoints["Model Checkpoints"]
    end
    
    Config --> Trainer
    Trainer --> EnvData
    BatchData --> Trainer
    Trainer --> PolicyModels
    Trainer --> Metrics
    Trainer --> Checkpoints
    
    PolicyModels["Policy Models"]
    ActionProbs["Action Probabilities"]
    Sampler["Action Sampler"]
    EnvStep["Environment Step"]
    Trainer["Trainer"]
```

### Data Placeholders

The trainer system creates and manages several types of data arrays on the GPU:

1. **Environment Data**: Arrays storing the environment state, such as agent positions and velocities.
2. **Observation Arrays**: Arrays containing observations for each agent across all environments.
3. **Action Arrays**: Arrays storing sampled actions for each agent across all environments.
4. **Reward Arrays**: Arrays recording rewards received by each agent.
5. **Done Flag Arrays**: Arrays indicating which environments have reached terminal states.
6. **Batch Arrays**: Arrays collecting trajectory data over time for learning.

Sources: [warp_drive/training/trainers/trainer_base.py:238-247]().

### Ring Buffer for DDPG

The DDPG implementation uses a ring buffer system to efficiently manage trajectory data:

1. **RingBuffer Class**: Implements a circular queue for storing and managing trajectory data.
2. **RingBufferManager Class**: Manages multiple ring buffers, each associated with a specific data type.

The ring buffer system enables efficient experience replay without constant memory reallocation, which is particularly important for on-GPU learning.

Sources: [warp_drive/training/utils/ring_buffer.py:5-86](), [warp_drive/training/trainers/trainer_ddpg.py:89-94]().

## Configuration and Usage

The trainer system is designed to be highly configurable through a YAML-based configuration system. This allows users to customize training parameters without modifying code.

### Configuration Structure

The configuration dictionary includes several sections:

1. **Environment Settings**: Parameters specific to the environment being used.
2. **Trainer Settings**: General training parameters such as batch size and number of episodes.
3. **Policy Settings**: Configuration for each policy, including algorithm choice, model architecture, and learning parameters.
4. **Saving Settings**: Parameters controlling checkpoint saving and metric logging.

Example:
```yaml
trainer:
  num_envs: 100             # Number of environment replicas
  train_batch_size: 25000   # Batch size for training
  num_episodes: 500         # Number of episodes to run

policy:
  runner:
    to_train: True
    algorithm: "A2C"
    gamma: 0.98
    lr: 0.005
    model:
      type: "fully_connected"
      fc_dims: [256, 256]
```

Sources: [warp_drive/training/run_configs/tag_continuous.yaml:9-78](), [warp_drive/training/run_configs/default_configs.yaml:9-42]().

### Initializing and Running Training

To use the trainer system:

1. **Create Environment Wrapper**: Initialize an `EnvWrapper` with the desired environment.
2. **Define Policy-to-Agent Mapping**: Map policy names to agent IDs.
3. **Initialize Trainer**: Create a trainer instance with the environment wrapper and configuration.
4. **Run Training**: Call the `train()` method to start the training process.

Example code flow:
```python
env_wrapper = EnvWrapper(environment, num_envs=100, env_backend="pycuda")
policy_tag_to_agent_id_map = {"runner": runner_ids, "tagger": tagger_ids}
trainer = TrainerA2C(env_wrapper, config, policy_tag_to_agent_id_map)
trainer.train()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:164-204](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:382-467]().

## Multi-GPU Training Support

The trainer system supports distributed training across multiple GPUs to accelerate the training process.

Key features:
- Uses PyTorch's DistributedDataParallel (DDP) for model synchronization
- Each GPU runs a separate instance of the trainer
- Gradients are synchronized across GPUs during backpropagation
- Models are kept in sync across devices

The distributed training capability can be enabled by setting the `num_devices` parameter to a value greater than 1 when initializing the trainer.

Sources: [warp_drive/training/trainers/trainer_a2c.py:138-146](), [warp_drive/training/trainers/trainer_ddpg.py:194-215](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:22-69]().

## Conclusion

The trainer system is a core component of the WarpDrive framework, orchestrating the reinforcement learning process from environment interaction to policy optimization. It provides a flexible and extensible architecture that supports multiple RL algorithms while leveraging GPU acceleration for high-performance training.

By abstracting common training functionality into the base class and providing specialized implementations for different algorithms, the system balances code reuse with algorithm-specific optimizations. The integration with WarpDrive's GPU-accelerated environment execution enables efficient end-to-end training on a single GPU or distributed across multiple GPUs.

---

# Page: Policy Models

# Policy Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_ring_buffer.py](tests/warp_drive/numba_tests/test_ring_buffer.py)
- [warp_drive/training/algorithms/policygradient/ddpg.py](warp_drive/training/algorithms/policygradient/ddpg.py)
- [warp_drive/training/models/fully_connected.py](warp_drive/training/models/fully_connected.py)
- [warp_drive/training/models/model_base.py](warp_drive/training/models/model_base.py)
- [warp_drive/training/run_configs/single_pendulum.yaml](warp_drive/training/run_configs/single_pendulum.yaml)
- [warp_drive/training/scripts/example_training_script_numba.py](warp_drive/training/scripts/example_training_script_numba.py)
- [warp_drive/training/trainers/trainer_a2c.py](warp_drive/training/trainers/trainer_a2c.py)
- [warp_drive/training/trainers/trainer_base.py](warp_drive/training/trainers/trainer_base.py)
- [warp_drive/training/trainers/trainer_ddpg.py](warp_drive/training/trainers/trainer_ddpg.py)
- [warp_drive/training/utils/data_loader.py](warp_drive/training/utils/data_loader.py)
- [warp_drive/training/utils/ring_buffer.py](warp_drive/training/utils/ring_buffer.py)

</details>



This page documents the policy model architecture and implementations in WarpDrive. Policy models define the neural network architectures used to learn agent policies in reinforcement learning training. For information about the training process and algorithms, see [Training Process and Algorithms](#5.4).

## Overview

Policy models in WarpDrive are PyTorch-based neural networks that process observations from environments and output action probabilities and value function estimates. They're designed to work efficiently with GPU-accelerated training and support both discrete and continuous action spaces.

```mermaid
flowchart TB
    subgraph "Policy Models Architecture"
        direction TB
        
        ModelBase["ModelBaseFullyConnected
        Base class for policy networks"]
        FC["FullyConnected
        Implements standard FC network"]
        Action["Policy Heads
        Output action distributions"]
        Value["Value Function Head
        Estimates state values"]
        
        ModelBase --> FC
        FC --> Action
        FC --> Value
    end
```

Sources: [warp_drive/training/models/model_base.py:28-213](), [warp_drive/training/models/fully_connected.py:20-89]()

## Base Model Architecture

All policy models extend the `ModelBaseFullyConnected` base class, which provides core functionality for:

1. Processing and flattening observations
2. Handling different action space types (Discrete, MultiDiscrete, Box)
3. Managing action masking
4. Tracking batch processing

The base model handles the complexity of working with different observation types (Box and Dict) and manages observation dimension ordering to ensure compatibility with WarpDrive's conventions.

```mermaid
classDiagram
    class ModelBaseFullyConnected {
        +fc: ModuleDict
        +policy_head: Module or ModuleList
        +vf_head: Linear
        +action_mask: Tensor
        +reshape_and_flatten_obs(obs)
        +get_flattened_obs()
        +process_one_step_obs()
        +push_processed_obs_to_batch(batch_index, processed_obs)
        +forward(obs, action)*
    }
    
    class FullyConnected {
        +fc: ModuleDict
        +forward(obs, action)
    }
    
    ModelBaseFullyConnected <|-- FullyConnected
```

Sources: [warp_drive/training/models/model_base.py:28-202]()

### Key Components

- **Observation Processing**: Converts observations into a flattened format suitable for neural network processing
- **Policy Heads**: Generate action probabilities for each action dimension
- **Value Function Head**: Estimates the value of the current state for critic-based algorithms
- **Action Masking**: Supports masking invalid actions by applying large negative values to logits

## Fully Connected Implementation

The `FullyConnected` class is the standard policy model implementation in WarpDrive. It implements a multi-layer perceptron (MLP) architecture with:

1. Configurable hidden layer dimensions
2. Support for both stochastic (discrete) and deterministic (continuous) policies
3. Integrated value function estimation for actor-critic methods

```mermaid
flowchart LR
    subgraph "Forward Pass"
        direction LR
        Obs["Observations"] --> Flatten["Flatten Obs"]
        Flatten --> FC1["FC Layers"]
        FC1 --> Logits["Logits"]
        Logits --> PH["Policy Head(s)"]
        Logits --> VH["Value Head"]
        PH --> AP["Action Probabilities"]
        VH --> V["Value Estimates"]
        
        AP --> |"For Training"| Loss["Loss Computation"]
        V --> |"For Training"| Loss
        AP --> |"For Sampling"| AS["Action Sampler"]
    end
```

Sources: [warp_drive/training/models/fully_connected.py:20-89]()

### Forward Pass

The `forward` method processes observations through the network to produce action probabilities and value estimates:

1. Observations are passed through fully connected layers
2. The output is then fed to policy heads to compute action probabilities
3. For discrete actions, softmax is applied (possibly with action masking)
4. For continuous actions, tanh is applied with optional scaling
5. Value estimates are computed from the same feature representation

For continuous action spaces, the model can apply scaling and bias to the output:

```python
combined_action_probs = self.action_scale * combined_action_probs + self.action_bias
```

Sources: [warp_drive/training/models/fully_connected.py:51-89]()

## Integration with Training System

Policy models are tightly integrated with WarpDrive's training system:

```mermaid
sequenceDiagram
    participant Trainer as "Trainer"
    participant Model as "Policy Model"
    participant Env as "Environment"
    participant Sampler as "Action Sampler"
    
    Trainer->>Model: initialize_policy_model()
    Trainer->>Env: get observations
    Env-->>Trainer: observations
    Trainer->>Model: process_one_step_obs()
    Model-->>Trainer: processed observations
    Trainer->>Model: forward(obs)
    Model-->>Trainer: action_probs, values
    Trainer->>Sampler: sample_actions(action_probs)
    Sampler-->>Trainer: actions
    Trainer->>Env: step(actions)
    Env-->>Trainer: next_obs, rewards, dones
    
    Note over Trainer,Model: During Training Update
    Trainer->>Model: forward(batch_obs)
    Model-->>Trainer: batch_action_probs, batch_values
    Trainer->>Trainer: compute_loss_and_update()
```

Sources: [warp_drive/training/trainers/trainer_base.py:343-304](), [warp_drive/training/trainers/trainer_a2c.py:159-216](), [warp_drive/training/trainers/trainer_ddpg.py:243-303]()

### Data Flow

1. During rollout generation:
   - Observations are processed and flattened
   - The model computes action probabilities
   - Actions are sampled based on these probabilities

2. During training:
   - Batches of observations are passed through the model
   - The resulting probabilities and values are used to compute losses
   - Model parameters are updated through backpropagation

### Algorithm-Specific Considerations

Different RL algorithms use policy models in slightly different ways:

- **A2C/PPO**: Uses both policy and value heads with a single model
- **DDPG**: Separates actor and critic networks, where:
  - Actor (policy) network outputs deterministic actions
  - Critic network evaluates state-action pairs

## Model Initialization and Configuration

Policy models are initialized by the trainer based on configuration files. The configuration determines:

1. Network architecture (layer sizes)
2. Output dimensions (based on action space)
3. Initialization method
4. Action scaling parameters (for continuous actions)

Example configuration for a DDPG policy model:

```yaml
model:
  actor:
    type: "fully_connected_actor"
    fc_dims: [64, 64]
    output_w: 2.0  # Scales actions to range (-2, 2)
  critic:
    type: "fully_connected_action_value_critic"
    fc_dims: [64, 64]
```

Sources: [warp_drive/training/run_configs/single_pendulum.yaml:34-44]()

### Model Factory

Models are created using a factory pattern through the `ModelFactory` class, which maps configuration types to model implementations:

```python
model_obj = ModelFactory.create(policy_model_config["type"])
model = model_obj(
    env=self.cuda_envs,
    model_config=policy_model_config,
    policy=policy,
    policy_tag_to_agent_id_map=self.policy_tag_to_agent_id_map,
    create_separate_placeholders_for_each_policy=self.create_separate_placeholders_for_each_policy,
    obs_dim_corresponding_to_num_agents=self.obs_dim_corresponding_to_num_agents,
)
```

Sources: [warp_drive/training/trainers/trainer_a2c.py:117-125](), [warp_drive/training/trainers/trainer_ddpg.py:134-142]()

## DDPG-Specific Architecture

For DDPG (Deep Deterministic Policy Gradient), WarpDrive implements separate actor and critic networks:

```mermaid
flowchart TB
    subgraph "DDPG Model Architecture"
        direction TB
        
        ObsA["Observations"] --> ActorNet["Actor Network"]
        ObsC["Observations"] --> CriticNet["Critic Network"]
        Action["Actions"] --> CriticNet
        
        ActorNet --> DeterministicAction["Deterministic Actions"]
        CriticNet --> QValue["Q-Values"]
        
        TargetActor["Target Actor Network"] 
        TargetCritic["Target Critic Network"]
        
        ActorNet -.->|"Soft Update τ"| TargetActor
        CriticNet -.->|"Soft Update τ"| TargetCritic
    end
```

Sources: [warp_drive/training/trainers/trainer_ddpg.py:68-193](), [warp_drive/training/trainers/trainer_ddpg.py:412-413]()

In DDPG, there are four networks involved:
1. **Actor**: Produces deterministic actions given observations
2. **Critic**: Evaluates the Q-value of state-action pairs
3. **Target Actor**: Slowly updated copy of actor used for stability
4. **Target Critic**: Slowly updated copy of critic used for stability

The target networks are updated using soft updates:

```python
soft_update(self.target_actor_models[policy], self.actor_models[policy], self.tau[policy])
soft_update(self.target_critic_models[policy], self.critic_models[policy], self.tau[policy])
```

The soft update function blends the parameters of the source and target networks:

```python
def soft_update(target, source, tau):
    for target_param, param in zip(target.parameters(), source.parameters()):
        target_param.data.copy_(
            target_param.data * (1.0 - tau) + param.data * tau
        )
```

Sources: [warp_drive/training/trainers/trainer_ddpg.py:42-46](), [warp_drive/training/trainers/trainer_ddpg.py:412-413]()

## Observation and Action Processing

Policy models handle several complexities related to observations and actions:

### Observation Processing

1. **Handling Different Observation Types**:
   - Box observations are directly processed
   - Dict observations have their values concatenated
   - Action masks are separated out for special handling

2. **Observation Flattening**:
   - Observations are flattened to 1D vectors for the MLP
   - Observation dimension order may be permuted if needed

3. **Batch Processing**:
   - Processed observations are stored in batches for training
   - Ring buffers are used to efficiently manage batch data

Sources: [warp_drive/training/models/model_base.py:132-186](), [warp_drive/training/utils/data_loader.py:693-709]()

### Action Processing

1. **Discrete Actions**:
   - Apply softmax to logits to get probabilities
   - Action masking can invalidate certain actions

2. **Continuous Actions**:
   - Apply tanh to bound outputs to (-1, 1)
   - Scale and bias the output to the desired range

3. **Multi-Dimensional Actions**:
   - Process each action dimension separately
   - Recombine into a single tensor for environment stepping

Sources: [warp_drive/training/models/fully_connected.py:62-86](), [warp_drive/training/trainers/trainer_base.py:437-513]()

## Summary

Policy models in WarpDrive provide a flexible architecture for defining agent policies in reinforcement learning. The base class and fully connected implementation offer a solid foundation, while the integration with different RL algorithms demonstrates its adaptability.

Key features include:
- Support for various observation and action spaces
- Integration with GPU-accelerated training
- Configurability through YAML files
- Support for both value-based and policy-based RL algorithms

For more details on how these models are trained and updated, see the [Training Process and Algorithms](#5.4) page.

Sources: [warp_drive/training/models/model_base.py:28-213](), [warp_drive/training/models/fully_connected.py:20-89]()

---

# Page: Data Loading and Processing

# Data Loading and Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/models/fully_connected.py](warp_drive/training/models/fully_connected.py)
- [warp_drive/training/utils/data_loader.py](warp_drive/training/utils/data_loader.py)

</details>



This document explains how WarpDrive manages data loading and processing for reinforcement learning on GPUs. It describes the key components involved in efficiently moving data between CPU and GPU, creating data placeholders, batching training data, and processing observations and actions. For information about policy models, see [Policy Models](#5.2); for details on the training process, see [Training Process and Algorithms](#5.4).

## Overview

WarpDrive's data loading and processing system is designed to maximize GPU utilization while minimizing CPU-GPU transfers. This is achieved by:

1. Creating data placeholders on the GPU
2. Pushing initial environment data to the GPU only once
3. Processing all observations, sampling actions, and calculating rewards directly on the GPU
4. Batching training data on the GPU for policy updates
5. Managing policy-specific data handling

```mermaid
flowchart TD
    subgraph "CPU Host"
        Config["Configuration"]
        EnvInit["Environment Initialization"]
    end

    subgraph "GPU Device Memory"
        DataPlaceholders["Data Placeholders Creation"]
        ObsPlaceholders["Observation Placeholders"]
        ActionPlaceholders["Action Placeholders"]
        RewardPlaceholders["Reward Placeholders"]
        DonePlaceholders["Done Flag Placeholders"]
        
        BatchData["Training Batch Data"]
        ProcessedObs["Processed Observations"]
        
        EnvStep["Environment Step Function"]
    end

    Config --> EnvInit
    EnvInit --> DataPlaceholders
    
    DataPlaceholders --> ObsPlaceholders
    DataPlaceholders --> ActionPlaceholders
    DataPlaceholders --> RewardPlaceholders
    DataPlaceholders --> DonePlaceholders
    
    ObsPlaceholders --> EnvStep
    ActionPlaceholders --> EnvStep
    EnvStep --> RewardPlaceholders
    EnvStep --> DonePlaceholders
    
    ObsPlaceholders --> ProcessedObs
    ActionPlaceholders --> BatchData
    RewardPlaceholders --> BatchData
    DonePlaceholders --> BatchData
    ProcessedObs --> BatchData
```

Sources: [warp_drive/training/utils/data_loader.py:1-133](). [tutorials/tutorial-5-training_with_warp_drive.ipynb:270-306]().

## Data Placeholders Creation

When a WarpDrive trainer is initialized, it creates placeholders on the GPU for all required data arrays. This includes:

- **Observations**: Input data from the environment to the agent
- **Actions**: Output decisions from the agent to the environment
- **Rewards**: Feedback signals from the environment
- **Done Flags**: Indicators for episode termination

The `create_and_push_data_placeholders` function is the primary method responsible for creating and pushing these placeholders to the GPU.

```mermaid
classDiagram
    class DataFeed {
        +add_data(name, data, save_copy_and_apply_at_reset, log_data_across_episode)
    }
    
    class CUDADataManager {
        +push_data_to_device(data_feed, torch_accessible)
        +pull_data_from_device(name)
        +device_data(name)
        +is_data_on_device(name)
        +is_data_on_device_via_torch(name)
    }
    
    class PlaceholderCreation {
        +create_and_push_data_placeholders()
        +_create_observation_placeholders_helper()
        +_create_processed_observation_batches_helper()
        +_create_action_placeholders_helper()
        +_create_action_batches_helper()
        +_create_reward_placeholders_helper()
        +_create_reward_batches_helper()
        +_create_done_batches_helper()
    }
    
    DataFeed <-- PlaceholderCreation: uses
    PlaceholderCreation --> CUDADataManager: pushes data to
```

Sources: [warp_drive/training/utils/data_loader.py:30-240](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:358-416]().

### Observation Placeholders

Observation placeholders are created based on the observation spaces defined in the environment. The system supports both:

- **Box** observations (continuous numeric arrays)
- **Dict** observations (dictionaries of named observations)

For each type, appropriate placeholder arrays are created with the correct dimensions and pushed to the GPU. These arrays have a shape of `[num_envs, num_agents, observation_dimensions]` or with separate placeholders for each policy if `create_separate_placeholders_for_each_policy` is True.

```
Typical Observation Shapes:
- Box: [num_envs, num_agents, obs_dim1, obs_dim2, ...]
- Dict: Contains multiple Box arrays, one for each key
```

Sources: [warp_drive/training/utils/data_loader.py:333-385]().

### Action Placeholders

Action placeholders are created based on the action spaces defined in the environment. The system supports:

- **Discrete** action spaces (single categorical actions)
- **MultiDiscrete** action spaces (multiple categorical actions)
- **Box** action spaces (continuous numeric actions)

For discrete action spaces, the placeholder shape is `[num_envs, num_agents, 1]`.
For multi-discrete action spaces, separate placeholders are created for each action dimension, plus a combined placeholder.
For continuous action spaces, the shape depends on the action dimensions.

Sources: [warp_drive/training/utils/data_loader.py:420-509]().

### Reward and Done Flag Placeholders

Reward placeholders are created with shape `[num_envs, num_agents]` to store the reward values for each agent in each environment.

Done flag placeholders track which environments have completed an episode and need to be reset. These have shape `[num_envs]`.

Sources: [warp_drive/training/utils/data_loader.py:607-678]().

## Training Data Batching

For efficient training, WarpDrive batches data over multiple environment steps. This includes:

1. **Observation Batches**: Processed (flattened) observations for model input
2. **Action Batches**: Saved actions for computing policy gradients
3. **Reward Batches**: Saved rewards for computing returns
4. **Done Flag Batches**: For properly handling episode boundaries

Batches are created with shapes that include a batch dimension: `[training_batch_size_per_env, num_envs, ...]`.

```mermaid
flowchart LR
    subgraph "Step Data (Per Timestep)"
        ObsStep["Observations\n[num_envs, num_agents, obs_dim]"]
        ActionStep["Actions\n[num_envs, num_agents, action_dim]"]
        RewardStep["Rewards\n[num_envs, num_agents]"]
        DoneStep["Done Flags\n[num_envs]"]
    end
    
    subgraph "Batch Data (Across Timesteps)"
        ObsBatch["Observation Batches\n[batch_size, num_envs, num_agents, obs_dim]"]
        ActionBatch["Action Batches\n[batch_size, num_envs, num_agents, action_dim]"]
        RewardBatch["Reward Batches\n[batch_size, num_envs, num_agents]"]
        DoneBatch["Done Batches\n[batch_size, num_envs]"]
    end
    
    ObsStep --> ObsBatch: Accumulate
    ActionStep --> ActionBatch: Accumulate
    RewardStep --> RewardBatch: Accumulate
    DoneStep --> DoneBatch: Accumulate
```

Sources: [warp_drive/training/utils/data_loader.py:388-417](), [warp_drive/training/utils/data_loader.py:512-554](), [warp_drive/training/utils/data_loader.py:626-654](), [warp_drive/training/utils/data_loader.py:657-678]().

### Processed Observation Batches

Observations are "processed" (typically flattened) before being fed into policy networks. The `_create_processed_observation_batches_helper` function creates placeholders for these processed observations with shape `[training_batch_size_per_env, num_envs, num_agents, processed_obs_size]`.

The flattening logic is implemented in `get_flattened_obs_size`:

```python
# For Box observations: product of all dimensions
obs_size = np.prod(observation_space.shape)

# For Dict observations: sum of products of all dimensions for each key
obs_size = 0
for obs_key in observation_space:
    if obs_key != "_ACTION_MASK":  # Action masks are handled separately
        obs_size += np.prod(observation_space[obs_key].shape)
```

Sources: [warp_drive/training/utils/data_loader.py:388-417](), [warp_drive/training/utils/data_loader.py:693-709]().

## Policy-Specific Data Handling

WarpDrive supports multiple policies controlling different agents. This is managed through a policy-to-agent mapping that defines which agents use which policies.

When `create_separate_placeholders_for_each_policy` is True, separate observation, action, and reward placeholders are created for each policy. This is necessary when agents controlled by different policies have different observation or action spaces.

```mermaid
flowchart TD
    PolicyMapping["Policy-to-Agent Mapping"]
    
    subgraph "Policy A Data"
        ObsA["Observations for Policy A Agents"]
        ActionA["Actions for Policy A Agents"]
        RewardA["Rewards for Policy A Agents"]
    end
    
    subgraph "Policy B Data"
        ObsB["Observations for Policy B Agents"]
        ActionB["Actions for Policy B Agents"]
        RewardB["Rewards for Policy B Agents"]
    end
    
    PolicyMapping --> ObsA
    PolicyMapping --> ActionA
    PolicyMapping --> RewardA
    PolicyMapping --> ObsB
    PolicyMapping --> ActionB
    PolicyMapping --> RewardB
```

Sources: [warp_drive/training/utils/data_loader.py:145-210](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:336-364]().

## Model Input Processing

When feeding data to policy models, observations are processed (flattened) to match the expected input format. This is handled by the `FullyConnected` model's `forward` method:

```python
def forward(self, obs=None, action=None):
    """
    Forward pass through the model.
    Returns action probabilities and value functions.
    """
    ip = obs
    # Feed through the FC layers
    for layer in range(len(self.fc)):
        op = self.fc[str(layer)](ip)
        ip = op
    logits = op
    
    # Compute action probabilities and value function
    # ... (code for action probability computation) ...
    
    return action_probs, vals
```

The model accepts flattened observations and produces action probabilities and value function estimates, which are then used to sample actions and compute training losses.

Sources: [warp_drive/training/models/fully_connected.py:51-89]().

## Environment Reset and Data Logging

In addition to loading and processing data, WarpDrive provides utilities for:

1. **Environment Reset**: The `CUDAEnvironmentReset` class resets environments directly on the GPU when episodes terminate
2. **Data Logging**: The `CUDALogController` logs episode data directly on the GPU for later analysis

Both of these components work directly with the data placeholders and operate entirely on the GPU, avoiding costly CPU-GPU transfers.

```mermaid
flowchart TD
    subgraph "GPU Memory"
        DataPlaceholders["Data Placeholders"]
        ResetPool["Reset Data Pool"]
        LogBuffer["Log Buffer"]
    end
    
    EnvStep["Environment Step"] --> DataPlaceholders
    DataPlaceholders --> DoneCheck["Check Done Flags"]
    
    DoneCheck -->|"When Done = True"| EnvReset["Environment Reset"]
    EnvReset --> ResetPool
    ResetPool --> DataPlaceholders
    
    DataPlaceholders --> LogUpdate["Update Log"]
    LogUpdate --> LogBuffer
    LogBuffer --> FetchLog["Fetch Log (when needed)"]
```

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:66-79](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:140-155](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:339-416](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:426-480]().

## Example Usage in Training

The following example demonstrates how the data loading and processing components are used in a typical training scenario:

1. Create an environment wrapper that manages environment data
2. Define a policy-to-agent mapping
3. Create a trainer that handles data loading, processing, and training
4. Run the training process, which internally creates and uses data placeholders

```python
# Create environment wrapper
env_wrapper = EnvWrapper(
    env_obj=TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
)

# Define policy-to-agent mapping
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# Create trainer
trainer = Trainer(env_wrapper, run_config, policy_tag_to_agent_id_map)

# Run training (handles all data loading and processing internally)
trainer.train()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:178-203](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-384](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:459-467]().

## Performance Considerations

WarpDrive's data loading and processing system is optimized for GPU performance:

1. **Minimize CPU-GPU Transfers**: Data is pushed to the GPU once at initialization and then updated in-place
2. **Batched Processing**: Data is processed in batches for efficient GPU utilization
3. **In-place Operations**: Environment resets and logging occur directly on the GPU
4. **Type Management**: Data types are automatically managed (e.g., converting to the appropriate precision)

These optimizations enable WarpDrive to achieve high throughput for reinforcement learning, particularly for multi-agent scenarios with many parallel environments.

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:401-403](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:15-19]().

---

# Page: Training Process and Algorithms

# Training Process and Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/warp_drive/numba_tests/test_ring_buffer.py](tests/warp_drive/numba_tests/test_ring_buffer.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/algorithms/policygradient/ddpg.py](warp_drive/training/algorithms/policygradient/ddpg.py)
- [warp_drive/training/models/model_base.py](warp_drive/training/models/model_base.py)
- [warp_drive/training/run_configs/default_configs.yaml](warp_drive/training/run_configs/default_configs.yaml)
- [warp_drive/training/run_configs/single_pendulum.yaml](warp_drive/training/run_configs/single_pendulum.yaml)
- [warp_drive/training/run_configs/tag_continuous.yaml](warp_drive/training/run_configs/tag_continuous.yaml)
- [warp_drive/training/run_configs/tag_gridworld.yaml](warp_drive/training/run_configs/tag_gridworld.yaml)
- [warp_drive/training/scripts/example_training_script_numba.py](warp_drive/training/scripts/example_training_script_numba.py)
- [warp_drive/training/trainers/trainer_a2c.py](warp_drive/training/trainers/trainer_a2c.py)
- [warp_drive/training/trainers/trainer_base.py](warp_drive/training/trainers/trainer_base.py)
- [warp_drive/training/trainers/trainer_ddpg.py](warp_drive/training/trainers/trainer_ddpg.py)
- [warp_drive/training/utils/ring_buffer.py](warp_drive/training/utils/ring_buffer.py)

</details>



This page documents the training processes and reinforcement learning algorithms implemented in WarpDrive. It covers how the system generates rollouts, processes data batches, and optimizes model parameters. It explains the end-to-end lifecycle of training in the framework, from policy evaluation to model updates.

For more details about policy models used in the training process, see [Policy Models](#5.2), and for information about the overall trainer architecture, see [Trainer Base and Implementation](#5.1).

## Training Process Overview

The WarpDrive training process runs entirely on GPU, executing policy evaluation, action sampling, and environment stepping in parallel across multiple environment instances to maximize throughput.

```mermaid
flowchart TD
    subgraph "Training Loop"
        direction TB
        Init["Initialize Environment\nand Models"]
        Loop["Training Iteration Loop"]
        Rollout["Generate Rollout Batch"]
        Update["Update Model Parameters"]
        Log["Log Metrics & Save Models"]
        End["End Training"]

        Init --> Loop
        Loop --> Rollout
        Rollout --> Update
        Update --> Log
        Log --> Loop
        Loop --> End
    end

    subgraph "Rollout Generation"
        direction TB
        Eval["Evaluate Policies"]
        Sample["Sample Actions"]
        Step["Step Environments"]
        Track["Track Rewards & Done Flags"]
        Reset["Reset Completed Environments"]

        Eval --> Sample
        Sample --> Step
        Step --> Track
        Track --> Reset
        Reset --> |Next Batch Step|Eval
    end

    subgraph "Model Update"
        direction TB
        Compute["Compute Losses"]
        UpdateLR["Update Learning Rate"]
        Backprop["Backpropagate Gradients"]
        OptStep["Optimizer Step"]
        SoftUpdate["Soft Update Target Networks\n(DDPG only)"]

        Compute --> UpdateLR
        UpdateLR --> Backprop
        Backprop --> OptStep
        OptStep --> SoftUpdate
    end

    Rollout --> |Training Data| Compute
    Update --> |Updated Models| Eval
```

Sources: [warp_drive/training/trainers/trainer_base.py:357-381](). [tutorials/tutorial-5-training_with_warp_drive.ipynb:448-467]()

## Trainer Components and Hierarchy

WarpDrive training system follows a hierarchical structure with a base trainer class and algorithm-specific implementations.

```mermaid
classDiagram
    class TrainerBase {
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_update_model_params()* 
        #_initialize_policy_algorithm()*
        #_initialize_policy_model()*
        #_send_policy_model_to_device()*
        #_initialize_optimizer()*
        #_evaluate_policies()*
        +save_model_checkpoint()*
        +load_model_checkpoint()
        +graceful_close()
    }
    
    class TrainerA2C {
        +_update_model_params()
        #_initialize_policy_algorithm()
        #_initialize_policy_model()
        #_send_policy_model_to_device()
        #_initialize_optimizer()
        #_evaluate_policies()
        +save_model_checkpoint()
    }
    
    class TrainerDDPG {
        +_update_model_params()
        #_initialize_policy_algorithm()
        #_initialize_policy_model()
        #_send_policy_model_to_device()
        #_initialize_optimizer()
        #_evaluate_policies()
        +save_model_checkpoint()
        -_init_ring_buffer()
    }
    
    class A2C {
        +compute_loss_and_metrics()
    }
    
    class PPO {
        +compute_loss_and_metrics()
    }
    
    class DDPG {
        +compute_loss_and_metrics()
    }
    
    TrainerBase <|-- TrainerA2C
    TrainerBase <|-- TrainerDDPG
    TrainerA2C --> A2C: uses
    TrainerA2C --> PPO: uses
    TrainerDDPG --> DDPG: uses
```

Sources: [warp_drive/training/trainers/trainer_base.py:69-347](), [warp_drive/training/trainers/trainer_a2c.py:44-384](), [warp_drive/training/trainers/trainer_ddpg.py:54-533]()

## Reinforcement Learning Algorithms

WarpDrive implements three popular reinforcement learning algorithms:

1. **Advantage Actor-Critic (A2C)**
   - Policy gradient algorithm that uses a value function to reduce variance
   - Supports entropy regularization to encourage exploration
   - Used for both discrete and continuous action spaces

2. **Proximal Policy Optimization (PPO)**
   - Extension of A2C with a clipped surrogate objective
   - More stable training due to trust region constraint
   - Implemented as part of the TrainerA2C class

3. **Deep Deterministic Policy Gradient (DDPG)**
   - Actor-critic algorithm specifically for continuous action spaces
   - Uses target networks with soft updates for stability
   - Implements experience replay via a ring buffer

The algorithm choice is specified in the configuration file:

```yaml
# Example from tag_continuous.yaml
policy:
  runner:
    algorithm: "A2C"  # Can be "A2C", "PPO", or "DDPG"
    # Algorithm-specific parameters follow
    gamma: 0.98       # Discount factor
    lr: 0.005         # Learning rate
    vf_loss_coeff: 1  # Value function loss coefficient
    entropy_coeff: 0.05  # Entropy loss coefficient
```

Sources: [warp_drive/training/algorithms/policygradient/a2c.py](), [warp_drive/training/algorithms/policygradient/ddpg.py](), [warp_drive/training/run_configs/tag_continuous.yaml:40-71](), [warp_drive/training/run_configs/single_pendulum.yaml:20-44]()

## Batch Generation Process

The batch generation process is a crucial component of training, where experiences are collected from the environment for learning.

```mermaid
sequenceDiagram
    participant Trainer
    participant PolicyModel
    participant ActionSampler
    participant Environment
    participant RingBuffer
    
    Trainer->>Trainer: _generate_rollout_batch()
    
    loop for batch_index in range(training_batch_size_per_env)
        Trainer->>PolicyModel: _evaluate_policies(batch_index)
        PolicyModel-->>Trainer: action probabilities
        
        Trainer->>ActionSampler: _sample_actions(probabilities, batch_index)
        
        Trainer->>Environment: step_all_envs()
        Environment-->>Trainer: observations, rewards, done flags
        
        Trainer->>RingBuffer: Store experience
        Note over RingBuffer: For DDPG only
        
        Trainer->>Trainer: _bookkeep_rewards_and_done_flags()
        
        Trainer->>Environment: reset_only_done_envs()
    end
```

The batch generation involves:

1. **Policy Evaluation**: Forward pass through policy network to get action probabilities
2. **Action Sampling**: Sample actions from the probability distribution
3. **Environment Stepping**: Execute actions in parallel environments 
4. **Experience Collection**: Store observations, actions, rewards, and done flags
5. **Environment Reset**: Reset environments that have reached terminal states

For DDPG, experiences are stored in a ring buffer for experience replay:

```python
# TrainerDDPG initializes ring buffer
def _init_ring_buffer(self):
    for k in self.cuda_envs.cuda_data_manager.device_data_via_torch.keys():
        if "_batch" in k:
            self.ring_buffer.add(name=k, data_manager=self.cuda_envs.cuda_data_manager)
```

Sources: [warp_drive/training/trainers/trainer_base.py:383-428](), [warp_drive/training/trainers/trainer_ddpg.py:91-94](), [warp_drive/training/utils/ring_buffer.py:1-87]()

## Model Update Process

After collecting a batch of experiences, the model parameters are updated through backpropagation. The update process differs between algorithms:

### A2C/PPO Update Process

```mermaid
flowchart TD
    GetBatch["Retrieve batch data:\n- observations\n- actions\n- rewards\n- done flags"]
    EvalBatch["Evaluate model on batch:\n- action probabilities\n- value functions"]
    ComputeLoss["Compute loss:\n- policy loss\n- value function loss\n- entropy loss"]
    UpdateLR["Update learning rate\nbased on schedule"]
    ZeroGrad["Zero gradients"]
    Backward["Backpropagate loss"]
    ClipGrad["Clip gradient norm\n(if configured)"]
    Step["Optimizer step"]
    
    GetBatch --> EvalBatch
    EvalBatch --> ComputeLoss
    ComputeLoss --> UpdateLR
    UpdateLR --> ZeroGrad
    ZeroGrad --> Backward
    Backward --> ClipGrad
    ClipGrad --> Step
```

### DDPG Update Process

```mermaid
flowchart TD
    CheckBuffer["Check if ring buffer is full"]
    GetBatch["Retrieve batch data from ring buffer"]
    EvalActor["Evaluate actor network on batch"]
    EvalCritic["Evaluate critic network on batch"]
    EvalTarget["Evaluate target networks on batch"]
    ComputeLoss["Compute actor and critic losses"]
    UpdateLR["Update learning rates"]
    ZeroGrad["Zero gradients"]
    Backward["Backpropagate losses"]
    ClipGrad["Clip gradient norm\n(if configured)"]
    Step["Optimizer steps for\nactor and critic"]
    SoftUpdate["Soft update target networks"]
    
    CheckBuffer -->|Buffer full| GetBatch
    CheckBuffer -->|Buffer not full| Skip
    GetBatch --> EvalActor
    GetBatch --> EvalCritic
    GetBatch --> EvalTarget
    EvalActor --> ComputeLoss
    EvalCritic --> ComputeLoss
    EvalTarget --> ComputeLoss
    ComputeLoss --> UpdateLR
    UpdateLR --> ZeroGrad
    ZeroGrad --> Backward
    Backward --> ClipGrad
    ClipGrad --> Step
    Step --> SoftUpdate
    
    subgraph Skip["Skip update this iteration"]
    end
```

Key differences:
- A2C/PPO update on each batch directly
- DDPG uses a ring buffer and only updates when it's filled
- DDPG maintains separate actor and critic networks
- DDPG performs soft updates of target networks

Sources: [warp_drive/training/trainers/trainer_a2c.py:218-339](), [warp_drive/training/trainers/trainer_ddpg.py:305-465](), [warp_drive/training/algorithms/policygradient/ddpg.py:38-177]()

## Data Management

WarpDrive maintains efficient data management during the training process to minimize CPU-GPU transfers.

### Observation and Action Processing

```mermaid
flowchart LR
    subgraph "CPU"
        EnvInit["Environment\nInitialization"]
    end
    
    subgraph "GPU Memory"
        ObsBuffer["Observation Buffers"]
        ActBuffer["Action Buffers"]
        RewBuffer["Reward Buffers"]
        DoneBuffer["Done Flags Buffer"]
        
        subgraph "Batch Data"
            ObsBatch["Observation Batch"]
            ActBatch["Action Batch"]
            RewBatch["Reward Batch"]
            DoneBatch["Done Flags Batch"]
            
            RingBuff["Ring Buffer\n(DDPG only)"]
        end
    end
    
    EnvInit -->|Initial Push| ObsBuffer
    
    ObsBuffer -->|Process & Store| ObsBatch
    ActBuffer -->|Store| ActBatch
    RewBuffer -->|Store| RewBatch
    DoneBuffer -->|Store| DoneBatch
    
    ObsBatch -.->|Experience Replay| RingBuff
    ActBatch -.->|Experience Replay| RingBuff
    RewBatch -.->|Experience Replay| RingBuff
    DoneBatch -.->|Experience Replay| RingBuff
```

For A2C and PPO, the data flow is direct, with observations, actions, rewards, and done flags stored in batch arrays. For DDPG, the data is additionally managed through a ring buffer for experience replay.

The training process tracks episodic statistics for logging and evaluation:
- `episodic_reward_sum`: Sum of rewards per completed episode
- `episodic_step_sum`: Sum of steps per completed episode
- `num_completed_episodes`: Count of completed episodes

Sources: [warp_drive/training/trainers/trainer_base.py:258-300](), [warp_drive/training/utils/ring_buffer.py:5-87]()

## Training Configuration

Training is configured through YAML files that define environment parameters, trainer settings, policy specifications, and checkpoint options:

```yaml
# Environment settings
env:
  # Environment-specific parameters
  
# Trainer settings
trainer:
  num_envs: 100  # Number of environment replicas
  num_episodes: 500  # Episodes to run
  train_batch_size: 25000  # Batch size for training
  env_backend: "pycuda"  # Environment backend (pycuda or numba)
  
# Policy network settings
policy:
  runner:  # Policy name
    to_train: True
    algorithm: "A2C"  # "A2C", "PPO", or "DDPG"
    # Algorithm parameters
    gamma: 0.98
    lr: 0.005
    model:
      type: "fully_connected"
      fc_dims: [256, 256]
      
# Checkpoint saving
saving:
  metrics_log_freq: 100
  model_params_save_freq: 5000
  basedir: "/tmp"
```

The training configuration is loaded and merged with default settings at the start of training:

```python
# Load the default configuration
default_config_path = os.path.join(
    _ROOT_DIR, "warp_drive", "training", "run_configs", "default_configs.yaml"
)
with open(default_config_path, "r", encoding="utf8") as fp:
    default_config = yaml.safe_load(fp)

# Merge with user-provided configuration
self.config = config
self.config["trainer"] = recursive_merge_config_dicts(
    self.config["trainer"], default_config["trainer"]
)
```

Sources: [warp_drive/training/run_configs/tag_continuous.yaml:1-79](), [warp_drive/training/run_configs/default_configs.yaml:1-42](), [warp_drive/training/trainers/trainer_base.py:129-146]()

## Multi-GPU Training

WarpDrive supports distributed training across multiple GPUs to increase throughput:

```mermaid
flowchart TD
    subgraph "Multi-GPU Training"
        GPU1["GPU 1\nDevice ID = 0"]
        GPU2["GPU 2\nDevice ID = 1"]
        GPUn["GPU n\nDevice ID = n-1"]
        
        subgraph "GPU 1 Process"
            Trainer1["Trainer Instance"]
            EnvBlock1["Environment Replicas"]
            Models1["Policy Models"]
        end
        
        subgraph "GPU 2 Process"
            Trainer2["Trainer Instance"]
            EnvBlock2["Environment Replicas"]
            Models2["Policy Models"]
        end
        
        subgraph "GPU n Process"
            TrainerN["Trainer Instance"]
            EnvBlockN["Environment Replicas"]
            ModelsN["Policy Models"]
        end
        
        Sync["Synchronization\n(Gradient Averaging)"]
    end
    
    GPU1 --- Trainer1
    GPU2 --- Trainer2
    GPUn --- TrainerN
    
    Models1 <--> Sync
    Models2 <--> Sync
    ModelsN <--> Sync
```

Key aspects of multi-GPU training:
- Each GPU runs its own trainer instance with separate environment replicas
- Models are wrapped with PyTorch's DistributedDataParallel (DDP)
- Gradients are synchronized across devices during backpropagation
- Only device 0 saves model checkpoints

Configuration:
```python
if self.num_devices > 1:
    self.models[policy] = DDP(
        self.models[policy], device_ids=[self.device_id]
    )
    self.ddp_mode[policy] = True
```

Sources: [warp_drive/training/trainers/trainer_a2c.py:137-146](), [warp_drive/training/trainers/trainer_ddpg.py:194-216](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-47]()

## Example Training Lifecycle

From initialization to completion, a typical training run follows this sequence:

1. **Setup**:
   ```python
   # Create environment wrapper
   env_wrapper = EnvWrapper(
       env_obj=TagContinuous(**run_config["env"]),
       num_envs=run_config["trainer"]["num_envs"],
       env_backend="pycuda",
   )
   
   # Define policy-to-agent mapping
   policy_tag_to_agent_id_map = {
       "tagger": list(env_wrapper.env.taggers),
       "runner": list(env_wrapper.env.runners),
   }
   
   # Create trainer
   trainer = Trainer(
       env_wrapper=env_wrapper,
       config=run_config,
       policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
   )
   ```

2. **Training**:
   ```python
   # Run training
   trainer.train()
   
   # Shutdown
   trainer.graceful_close()
   ```

3. **Evaluation**:
   ```python
   # Load trained models
   trainer.load_model_checkpoint({
       "tagger": "path/to/tagger_model.state_dict",
       "runner": "path/to/runner_model.state_dict",
   })
   
   # Generate rollout with trained policies
   generate_tag_env_rollout_animation(trainer)
   ```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-383](), [tutorials/simple-end-to-end-example.ipynb:177-203]()

## Performance Considerations

The training system is designed for high performance:

1. **Parallel Environment Execution**: Multiple environments run in parallel on the GPU
2. **Minimal CPU-GPU Transfers**: Data remains on GPU throughout training
3. **Batch Processing**: Large batches are processed efficiently
4. **Ring Buffer (DDPG)**: Efficient experience replay without data movement
5. **GPU-Based Action Sampling**: Actions are sampled directly on GPU

Performance metrics are tracked during training:
- Steps per second
- Policy evaluation time
- Action sampling time
- Environment step time
- Training (backpropagation) time

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:456-457](), [warp_drive/training/trainers/trainer_base.py:392-401](), [warp_drive/training/trainers/trainer_base.py:401-413]()

## Summary

The WarpDrive training process provides a flexible, high-performance system for training reinforcement learning agents on the GPU. Key features include:

1. Support for multiple RL algorithms (A2C, PPO, DDPG)
2. End-to-end GPU execution for maximum throughput
3. Parallel environment execution
4. Multi-GPU distributed training
5. Configurable training parameters via YAML files
6. Checkpoint saving and loading for resumable training

The system architecture balances flexibility and performance, allowing for both research experimentation and production-scale reinforcement learning training.

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [example_envs/dummy_env/tutorial_basics.py](example_envs/dummy_env/tutorial_basics.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)

</details>



This page documents the advanced capabilities of WarpDrive that enable more sophisticated reinforcement learning experiments, distributed training, and integration with other frameworks. These features build upon the core components explained in previous sections to provide enhanced performance, flexibility, and scalability.

For basic training information, see [Training System](#5) and for environment setup details, see [Environment Wrapper](#3).

## Multi-GPU Training

WarpDrive supports horizontal scaling through distributed training across multiple GPU devices, significantly increasing throughput and enabling larger-scale experiments.

```mermaid
flowchart TB
    subgraph "CPU Host Process"
        Coordinator["Coordinator Process"]
    end

    subgraph "GPU Devices"
        subgraph "Device 0"
            Worker0["Worker Process 0"]
            EnvWrapper0["EnvWrapper"]
            Trainer0["Trainer"]
            Models0["Policy Models"]
        end

        subgraph "Device 1"
            Worker1["Worker Process 1"]
            EnvWrapper1["EnvWrapper"]
            Trainer1["Trainer"]
            Models1["Policy Models"]
        end

        subgraph "Device N"
            WorkerN["Worker Process N"]
            EnvWrapperN["EnvWrapper"]
            TrainerN["Trainer"]
            ModelsN["Policy Models"]
        end
    end

    Coordinator --> Worker0
    Coordinator --> Worker1
    Coordinator --> WorkerN

    Worker0 --> EnvWrapper0
    Worker1 --> EnvWrapper1
    WorkerN --> EnvWrapperN

    EnvWrapper0 --> Trainer0
    EnvWrapper1 --> Trainer1
    EnvWrapperN --> TrainerN

    Trainer0 --> Models0
    Trainer1 --> Models1
    TrainerN --> ModelsN

    Models0 <-.Gradient Synchronization.-> Models1
    Models1 <-.Gradient Synchronization.-> ModelsN
    ModelsN <-.Gradient Synchronization.-> Models0
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-28](), [CHANGELOG.md:58-60]()

### Implementation Architecture

The distributed training workflow in WarpDrive follows these principles:

1. **Process Management**: WarpDrive initializes child processes at the CPU host, with each process managing one WarpDrive worker instance.
2. **Device Isolation**: Each worker runs exclusively on one GPU device, controlled by WarpDrive's `DeviceContext` manager.
3. **Asynchronous Computation**: Workers run environment simulations and gradient backpropagation independently.
4. **Synchronization**: At the end of each training iteration, gradients are reduced and synchronized across workers.
5. **PyTorch Integration**: Models are kept in sync via PyTorch's DistributedDataParallel APIs.

### Performance Scaling

Throughput scales approximately linearly with the number of GPUs, with only minimal communication between GPUs required for gradient synchronization.

### Usage

To enable multi-GPU training, provide the `num_gpus` argument to the Trainer:

```python
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
    device_id=device_id,
    num_devices=num_gpus,
)
```

From the command line, use:

```
python warp_drive/training/example_training_script_pycuda.py --env <ENV-NAME> --num_gpus <NUM_GPUS>
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:38-41](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:50-67]()

## Auto-Scaling

WarpDrive can automatically determine optimal settings to maximize GPU utilization, improving training throughput significantly.

```mermaid
sequenceDiagram
    participant User
    participant AutoScaler
    participant GPU as GPU Resources
    participant Trainer

    User->>AutoScaler: Invoke auto-scaling
    AutoScaler->>GPU: Query available memory
    AutoScaler->>AutoScaler: Binary search for max env replicas
    Note over AutoScaler: First search: Find maximum number of GPU blocks
    AutoScaler->>GPU: Test with increasing block counts
    GPU-->>AutoScaler: Success/failure feedback
    AutoScaler->>AutoScaler: Binary search for max batch size
    Note over AutoScaler: Second search: Find maximum training batch size
    AutoScaler->>GPU: Test with increasing batch sizes
    GPU-->>AutoScaler: Success/failure feedback
    AutoScaler->>Trainer: Configure with optimal settings
    Trainer->>User: Begin training with max utilization
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-18](), [CHANGELOG.md:61-63]()

### Implementation Details

Auto-scaling performs two binary searches:

1. **Maximum Block Size**: Determines the maximum number of environment replicas (each running on a separate GPU block).
2. **Maximum Batch Size**: Determines the largest training batch size that can fit in GPU memory.

This optimization has shown to provide up to 3x throughput improvement compared to earlier releases.

### Usage

Enable auto-scaling by using the `--auto_scale` flag:

```
python warp_drive/training/example_training_script_pycuda.py --env <ENV-NAME> --auto_scale
```

This will automatically determine the best block size, training batch size, and use all available GPUs.

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:42-47]()

## Parameter Scheduling

WarpDrive includes a parameter scheduler that allows hyperparameters to be adjusted during training, which can improve convergence and performance.

```mermaid
graph LR
    subgraph "Parameter Scheduler System"
        ParamConfig["Parameter Configurations"]
        Scheduler["Parameter Scheduler"]
        TrainingLoop["Training Loop"]
        Models["Policy Models"]
    end

    ParamConfig --"Initial values"--> Scheduler
    Scheduler --"Update parameter values"--> TrainingLoop
    TrainingLoop --"Current iteration/steps"--> Scheduler
    TrainingLoop --"Apply updated parameters"--> Models
```

Sources: [CHANGELOG.md:72-75](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

### Configuration

Parameters can be scheduled to change over time by specifying transition points in the configuration. For example, the entropy coefficient can be set to decrease from 0.5 to 0.05 over 2,000,000 steps:

```yaml
entropy_coeff:
  - [0, 0.5]      # Start with a value of 0.5
  - [2000000, 0.05]  # Linearly decrease to 0.05 by step 2,000,000
```

### Supported Parameters

The scheduler can adjust various parameters during training, including:
- Learning rates
- Entropy coefficients
- Exploration parameters
- Loss coefficients

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:244-247]()

## PyTorch Lightning Integration

WarpDrive integrates with PyTorch Lightning to leverage its training utilities, callbacks, and distributed training capabilities.

```mermaid
flowchart TB
    subgraph "WarpDrive Components"
        EnvWrapper["EnvWrapper"]
        PolicyModels["Policy Models"]
        A2CDDPG["A2C/DDPG Algorithms"]
    end

    subgraph "PyTorch Lightning"
        LightningTrainer["LightningTrainer"]
        LightningCallbacks["Callbacks\nCheckpointing\nLogging\nEarly Stopping"]
        LightningDistributed["Distributed Training"]
    end

    subgraph "WarpDrive Lightning Integration"
        WDLightningTrainer["LightningTrainer"]
        WDLightningModule["LightningModule"]
    end

    EnvWrapper --> WDLightningModule
    PolicyModels --> WDLightningModule
    A2CDDPG --> WDLightningModule
    
    WDLightningModule --> LightningTrainer
    WDLightningTrainer --> LightningCallbacks
    WDLightningTrainer --> LightningDistributed
```

Sources: [CHANGELOG.md:54-56](), [CHANGELOG.md:35-36](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:526-528]()

### Benefits of Lightning Integration

- **Structured Code**: Lightning's modular structure promotes clean, organized code
- **Built-in Features**: Access to Lightning's logging, checkpointing, and early stopping
- **Distributed Training**: Simplified multi-GPU training setup
- **Ecosystem Integration**: Easy integration with other PyTorch-based tools

### Usage

To use the Lightning trainer:

```python
from warp_drive.training.lightning_trainer import LightningTrainer

trainer = LightningTrainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map
)
trainer.train()
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:526-528]()

## Environment Reset Pool

Introduced in Release 2.5, the environment reset pool allows concurrent environment replicas to randomly reset themselves from a predefined pool of initial states.

```mermaid
graph TD
    subgraph "Environment Reset Pool System"
        ResetPool["Reset Pool"]
        ResetController["CUDAEnvironmentReset"]
        EnvReplicas["Environment Replicas"]
    end

    ResetPool --"Provide initial states"--> ResetController
    ResetController --"Reset completed envs"--> EnvReplicas
    EnvReplicas --"Request reset when done"--> ResetController
```

Sources: [CHANGELOG.md:19-20]()

### Implementation

The reset pool feature:
1. Maintains a pool of predefined initial states on the GPU
2. Randomly selects states from this pool when environments need to be reset
3. Applies these states without CPU-GPU transfers
4. Is managed by the `CUDAEnvironmentReset` component

### Usage

To initialize and use the environment reset pool:

```python
# In your environment implementation
env_resetter.init_reset_pool(data_manager)

# During step function execution
env_resetter.reset_when_done(data_manager)
```

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:352-355](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:316]()

## Continuous Actions Support

Release 2.7 added support for continuous action spaces and the Deep Deterministic Policy Gradient (DDPG) algorithm.

```mermaid
flowchart LR
    subgraph "Action Space Types"
        Discrete["Discrete Actions"]
        MultiDiscrete["Multi-Discrete Actions"]
        Continuous["Continuous Actions"]
    end

    subgraph "Algorithms"
        A2C["A2C Algorithm"]
        PPO["PPO Algorithm"]
        DDPG["DDPG Algorithm"]
    end

    Discrete --> A2C
    Discrete --> PPO
    MultiDiscrete --> A2C
    MultiDiscrete --> PPO
    Continuous --> DDPG
```

Sources: [CHANGELOG.md:6-9]()

### DDPG Implementation

The DDPG algorithm implementation in WarpDrive:
- Supports training with continuous action spaces
- Uses actor-critic architecture
- Includes target networks for stability
- Leverages replay buffer for off-policy learning

### Applications

This feature enables training for environments that require continuous control, such as:
- Pendulum environment
- Continuous Mountain Car
- Any custom environment with continuous action spaces

Sources: [CHANGELOG.md:6-9]()

## Other Advanced Features

### Model Factory

Added in Release 2.3, the ModelFactory class simplifies the management of custom policy models.

```mermaid
flowchart LR
    subgraph "Model Management"
        ModelFactory["ModelFactory"]
        XavierInit["Xavier Initialization"]
        CustomModels["Custom Models"]
        Trainer["Trainer"]
    end

    ModelFactory --"Create"--> CustomModels
    XavierInit --"Initialize weights"--> CustomModels
    CustomModels --"Used by"--> Trainer
```

Sources: [CHANGELOG.md:27-29]()

### Device Context Management

Release 2.4 introduced improved device context management and autoinit_pycuda, which prevents conflicts between PyTorch and PyCUDA in the GPU context.

Sources: [CHANGELOG.md:22-24]()

### State Replay Functionality

The trainer includes a `fetch_episode_states()` method that can fetch state-action-reward tuples and replay them with argmax policy actions.

Sources: [CHANGELOG.md:28-29]()

## Feature Timeline

The table below summarizes when major advanced features were introduced:

| Feature | Release | Date |
|---------|---------|------|
| Parameter Scheduler | 1.2 | December 2021 |
| Auto-scaling | 1.3 | January 2022 |
| Multi-GPU Support | 1.4 | January 2022 |
| PyTorch Lightning Integration | 1.5 | March 2022 |
| Multi-block Environments | 1.6 | April 2022 |
| PyTorch Lightning v2 Integration | 2.1 | October 2022 |
| Device Context Management | 2.4 | June 2023 |
| Environment Reset Pool | 2.5 | July 2023 |
| Continuous Actions & DDPG | 2.7 | February 2024 |

Sources: [CHANGELOG.md:2-93]()

## Feature Relationships and Dependencies

The following diagram illustrates how advanced features relate to each other and to the core components of WarpDrive:

```mermaid
graph TD
    subgraph "Core Components"
        EnvWrapper["EnvWrapper"]
        Trainer["Trainer"]
        DataManager["CUDA Data Manager"]
        FunctionManager["CUDA Function Manager"]
    end
    
    subgraph "Advanced Features"
        MultiGPU["Multi-GPU Training"]
        AutoScale["Auto-Scaling"]
        ParamScheduler["Parameter Scheduler"]
        LightningIntegration["PyTorch Lightning Integration"]
        ResetPool["Environment Reset Pool"]
        ContinuousActions["Continuous Actions & DDPG"]
        DeviceContext["Device Context Management"]
        ModelFactory["Model Factory"]
    end
    
    EnvWrapper --> ResetPool
    EnvWrapper --> ContinuousActions
    
    Trainer --> MultiGPU
    Trainer --> AutoScale
    Trainer --> ParamScheduler
    Trainer --> LightningIntegration
    
    DataManager --> DeviceContext
    
    FunctionManager --> DeviceContext
    
    ParamScheduler --> Trainer
    
    MultiGPU --> LightningIntegration
    
    ModelFactory --> Trainer
```

Sources: [CHANGELOG.md:2-93](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-47]()

This diagram shows how advanced features build upon or extend core components, and how some advanced features interact with each other. For example, PyTorch Lightning integration can leverage Multi-GPU training capabilities, while the Parameter Scheduler directly interfaces with the Trainer.

---

# Page: Multi-GPU Training

# Multi-GPU Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [example_envs/dummy_env/tutorial_basics.py](example_envs/dummy_env/tutorial_basics.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)

</details>



## Purpose and Scope

This document explains how to use WarpDrive's multi-GPU capability to distribute reinforcement learning training across multiple GPU devices. It covers the architecture, implementation details, and usage patterns for scaling RL workloads horizontally. For information about parameter scheduling during training, see [Parameter Scheduling](#6.2). For information about PyTorch Lightning integration, see [PyTorch Lightning Integration](#6.3).

## Overview

WarpDrive supports distributed training across multiple GPU devices to scale up training throughput almost linearly with the number of available GPUs. This feature, added in release 1.4, enables users to accelerate training of complex reinforcement learning models by distributing workloads horizontally.

```mermaid
flowchart TD
    subgraph "Host Process"
        CP["CPU Coordinator"]
    end
    
    subgraph "GPU 0"
        W0["Worker 0"]
        M0["Policy Models 0"]
        E0["Environment Replicas"]
    end
    
    subgraph "GPU 1"
        W1["Worker 1"]
        M1["Policy Models 1"]
        E1["Environment Replicas"]
    end
    
    subgraph "GPU N"
        WN["Worker N"]
        MN["Policy Models N"]
        EN["Environment Replicas"]
    end
    
    CP --> W0
    CP --> W1
    CP --> WN
    
    W0 --> M0
    W0 --> E0
    
    W1 --> M1
    W1 --> E1
    
    WN --> MN
    WN --> EN
    
    M0 <--> M1
    M1 <--> MN
    M0 <--> MN
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-27](), [CHANGELOG.md:58-60]()

## Architecture

The distributed training architecture in WarpDrive leverages multiple GPU devices, each running a separate worker process. Each worker manages its own policy models and environment replicas, with model synchronization occurring at regular intervals.

```mermaid
sequenceDiagram
    participant H as Host Process
    participant W1 as Worker 1 (GPU 0)
    participant W2 as Worker 2 (GPU 1)
    
    Note over H: Initialize Training
    H->>W1: Create worker (device_id=0)
    H->>W2: Create worker (device_id=1)
    
    Note over W1,W2: Each worker has identical policy models
    
    loop For each training iteration
        par Environment Stepping
            W1->>W1: Run environment simulations
            W2->>W2: Run environment simulations
        end
        
        par Policy Evaluation
            W1->>W1: Forward passes & action sampling
            W2->>W2: Forward passes & action sampling
        end
        
        par Calculate Gradients
            W1->>W1: Backward passes
            W2->>W2: Backward passes
        end
        
        W1<->>W2: Synchronize gradients (DistributedDataParallel)
        
        par Apply Updates
            W1->>W1: Update model parameters
            W2->>W2: Update model parameters
        end
    end
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:23-27]()

## Implementation Details

WarpDrive's multi-GPU training is implemented through a combination of:

1. Device context management to isolate GPU operations
2. Distributed data parallel for gradient synchronization
3. Process-based parallelism to manage worker processes

### Device Context Management

WarpDrive uses a `DeviceContext` manager to ensure each worker process operates exclusively on its assigned GPU device. This prevents resource conflicts and ensures efficient utilization of GPU resources.

### Process-Based Distribution

The system uses multiple child processes at the CPU host level, with each process controlling one worker instance running on a single GPU device. This architecture minimizes overhead between GPUs by only sharing gradient information at synchronization points.

```mermaid
classDiagram
    class Trainer {
        +train()
        +_generate_rollout_batch()
        +_sample_actions()
        +_update_model_params()
        +num_devices
        +device_id
    }
    
    class EnvWrapper {
        +reset_all_envs()
        +step_all_envs()
        +process_id
        +event_messenger
    }
    
    class DeviceContext {
        +current_device
        +set_device()
    }
    
    class DistributedDataParallel {
        +synchronize_gradients()
    }
    
    Trainer --> EnvWrapper: uses
    Trainer --> DeviceContext: manages
    Trainer --> DistributedDataParallel: syncs models
    EnvWrapper --> DeviceContext: uses
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:23-27](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:389-396]()

## Usage Guide

### Basic Multi-GPU Setup

To enable multi-GPU training, simply specify the number of GPUs when creating the Trainer. WarpDrive will automatically distribute the workload across the available devices.

```python
# Example code for multi-GPU training
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
    num_devices=num_gpus,  # Number of GPUs to use
)

# Start training
trainer.train()
```

### Command-line Usage

When using the example training script, enable multi-GPU training with the `--num_gpus` argument:

```bash
python warp_drive/training/example_training_script_pycuda.py --env tag_continuous --num_gpus 4
```

For automatic scaling across all available GPUs:

```bash
python warp_drive/training/example_training_script_pycuda.py --env tag_continuous --auto_scale
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:31-47]()

## Customizing Distributed Training

When implementing your own training script with multiple GPUs, ensure both the EnvWrapper and Trainer include the necessary arguments for distributed operation:

```python
# Create EnvWrapper with process_id and event_messenger
env_wrapper = EnvWrapper(
    env_obj=your_environment_object,
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
    event_messenger=event_messenger,  # For synchronization between processes
    process_id=device_id,            # Current device ID
)

# Create Trainer with device information
trainer = Trainer(
    env_wrapper=env_wrapper, 
    config=run_config, 
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map, 
    device_id=device_id,            # Current device ID
    num_devices=num_devices,        # Total number of devices
)
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:50-67]()

## Performance Characteristics

Multi-GPU training in WarpDrive scales almost linearly with the number of GPUs, providing significant throughput improvements for training complex RL models.

| Number of GPUs | Relative Throughput |
|----------------|---------------------|
| 1              | 1x                  |
| 2              | ~2x                 |
| 4              | ~4x                 |
| 8              | ~8x                 |

The actual scaling efficiency may vary depending on:
- Communication overhead between GPUs
- Model complexity and size
- Environment simulation complexity
- Hardware specifications

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:26-29]()

## Combining with Auto-Scaling

WarpDrive also supports auto-scaling to maximize GPU utilization. When combined with multi-GPU training, this feature determines:

1. The optimal number of environment replicas per GPU (maximizing GPU threads)
2. The optimal batch size per environment (maximizing GPU memory)

This can be enabled with the `--auto_scale` flag when using the example training script.

```mermaid
graph TD
    subgraph "Multi-GPU Scaling"
        MS["Distribute Training<br>Across Multiple GPUs"]
    end
    
    subgraph "Single-GPU Optimization"
        BinarySearch1["Binary Search 1:<br>Maximize Environment Replicas"]
        BinarySearch2["Binary Search 2:<br>Maximize Batch Size"]
    end
    
    MS --> BinarySearch1
    BinarySearch1 --> BinarySearch2
    
    BinarySearch2 --> Training["Optimized Training<br>Configuration"]
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-19](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:43-47]()

## Technical Requirements

To use multi-GPU training in WarpDrive, you need:
- Multiple CUDA-capable GPUs on the same machine
- PyTorch with CUDA support installed
- Sufficient system memory to support multiple worker processes
- PyCUDA 2022.1 or higher

Sources: [requirements.txt:1-8](), [setup.py:39-45]()

## Summary

WarpDrive's multi-GPU training capability provides a powerful way to scale reinforcement learning workloads across multiple GPU devices. By distributing environment simulation and policy training across GPUs and efficiently synchronizing gradients, WarpDrive achieves near-linear scaling of training throughput with the number of GPUs. This enables faster training of complex multi-agent reinforcement learning problems.

---

# Page: Parameter Scheduling

# Parameter Scheduling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [warp_drive/training/utils/param_scheduler.py](warp_drive/training/utils/param_scheduler.py)

</details>



## Overview and Purpose

Parameter scheduling is an advanced feature in WarpDrive that allows for dynamic adjustment of hyperparameters during training. This system enables gradual changes to critical values such as learning rates and entropy coefficients, which can significantly improve training stability and performance. While static hyperparameters may be sufficient for simple problems, complex reinforcement learning tasks often benefit from systematic parameter adjustments throughout the training process.

For information about other advanced features in WarpDrive, see [Multi-GPU Training](#6.1) and [PyTorch Lightning Integration](#6.3).

Sources: [warp_drive/training/utils/param_scheduler.py:16-23]()

## Key Components

The parameter scheduling system in WarpDrive consists of two main components:

1. **ParamScheduler**: A generic scheduler for adapting various parameters
2. **LRScheduler**: A specialized scheduler for learning rates, compatible with PyTorch and PyTorch Lightning

```mermaid
classDiagram
    class ParamScheduler {
        +__init__(schedule)
        +get_param_value(timestep)
        -type
        -schedule
    }
    
    class LRScheduler {
        +__init__(schedule, optimizer, init_timestep, timesteps_per_iteration)
        +optimizer
        +init_timestep
        +timesteps_per_iteration
    }
    
    ParamScheduler <|-- LRScheduler
    LambdaLR <|-- LRScheduler
    
    class LambdaLR {
        +step()
        +state_dict()
        +load_state_dict()
    }
```

**Diagram: Parameter Scheduler Class Structure**

Sources: [warp_drive/training/utils/param_scheduler.py:16-116]()

## Schedule Types

WarpDrive's parameter scheduling system supports the following schedule types:

### Constant Schedule

A constant schedule maintains the same parameter value throughout the entire training process. This is equivalent to using a fixed hyperparameter.

### Piecewise Linear Schedule

A piecewise linear schedule allows parameters to change linearly between specified timesteps. This is particularly useful for implementing common learning rate strategies such as:
- Linear decay
- Step decay
- Warmup followed by decay

```mermaid
flowchart LR
    subgraph "Schedule Definition"
        ScheduleInput["schedule = 
        [[1000, 0.1], 
         [2000, 0.05], 
         [5000, 0.01]]"]
    end
    
    subgraph "Parameter Value Calculation"
        TimeCheck["Check current timestep t"]
        -->ScheduleCheck{"Where does t fall
        in schedule?"}
        -->|"t ≤ 1000"| Value1["Return 0.1"]
        ScheduleCheck-->|"1000 < t < 2000"| Interpolate1["Linearly interpolate
        between 0.1 and 0.05"]
        ScheduleCheck-->|"2000 ≤ t < 5000"| Interpolate2["Linearly interpolate
        between 0.05 and 0.01"]
        ScheduleCheck-->|"t ≥ 5000"| Value3["Return 0.01"]
    end
```

**Diagram: Piecewise Linear Schedule Evaluation Process**

Sources: [warp_drive/training/utils/param_scheduler.py:65-84]()

## Using Parameter Scheduling

### Generic Parameter Scheduling

The `ParamScheduler` class can be used to schedule any parameter in the training process:

```python
# Constant schedule (learning rate = 0.001)
constant_schedule = ParamScheduler(0.001)

# Piecewise linear schedule
# Format: [[timestep1, value1], [timestep2, value2], ...]
decay_schedule = ParamScheduler(
    [[1000, 0.1],     # Start with 0.1 until timestep 1000
     [3000, 0.01],    # Linearly decay to 0.01 between timesteps 1000 and 3000
     [10000, 0.001]]  # Linearly decay to 0.001 between timesteps 3000 and 10000
)

# Getting parameter value at a specific timestep
lr_at_step_2000 = decay_schedule.get_param_value(2000)  # Returns 0.055
```

Sources: [warp_drive/training/utils/param_scheduler.py:16-85]()

### Learning Rate Scheduling

The `LRScheduler` class provides a PyTorch-compatible interface for learning rate scheduling:

```python
# Create an optimizer
optimizer = torch.optim.Adam(model.parameters(), lr=0.1)

# Define a learning rate schedule
lr_schedule = [[1000, 0.1], [5000, 0.01], [10000, 0.001]]

# Create the LR scheduler
scheduler = LRScheduler(
    schedule=lr_schedule,
    optimizer=optimizer,
    init_timestep=0,
    timesteps_per_iteration=1
)

# During training, call scheduler.step() after each optimizer step
for epoch in range(num_epochs):
    # ... training loop ...
    optimizer.step()
    scheduler.step()
```

The `LRScheduler` can be seamlessly integrated with PyTorch Lightning's training workflows due to its compatibility with PyTorch's native scheduler interfaces.

Sources: [warp_drive/training/utils/param_scheduler.py:88-116]()

## Integration with Training System

The parameter scheduler integrates with WarpDrive's training system as follows:

```mermaid
graph TD
    subgraph "Training Process"
        Trainer["TrainerBase"]
        Algorithm["RL Algorithm\nA2C/PPO/DDPG"]
        ParamSchedulers["Parameter Schedulers"]
        Optimizer["Optimizer"]
    end
    
    subgraph "Parameter Types"
        LR["Learning Rate"]
        Entropy["Entropy Coefficient"]
        Exploration["Exploration Rate"]
        Custom["Custom Parameters"]
    end
    
    Trainer -->|"initializes"| Algorithm
    Algorithm -->|"uses"| ParamSchedulers
    ParamSchedulers -->|"updates"| Optimizer
    
    ParamSchedulers -->|"schedules"| LR
    ParamSchedulers -->|"schedules"| Entropy
    ParamSchedulers -->|"schedules"| Exploration
    ParamSchedulers -->|"schedules"| Custom
    
    LR -->|"affects"| Optimizer
    Entropy -->|"affects"| Algorithm
    Exploration -->|"affects"| Algorithm
    Custom -->|"affects"| Algorithm
```

**Diagram: Parameter Scheduler Integration with Training System**

Sources: [warp_drive/training/utils/param_scheduler.py:88-116]()

## Implementation Details

### Linear Interpolation

For piecewise linear schedules, WarpDrive uses a linear interpolation function to calculate parameter values between specified timesteps:

```python
def _linear_interpolation(l_v, r_v, slope):
    """linear interpolation between l_v and r_v with a slope"""
    return l_v + slope * (r_v - l_v)
```

When a timestep falls between two defined points in the schedule, the parameter value is calculated as:

```
slope = (current_timestep - left_timestep) / (right_timestep - left_timestep)
param_value = left_value + slope * (right_value - left_value)
```

Sources: [warp_drive/training/utils/param_scheduler.py:11-13](), [warp_drive/training/utils/param_scheduler.py:76-81]()

### PyTorch Integration

The `LRScheduler` class inherits from both `ParamScheduler` and PyTorch's `LambdaLR`. This dual inheritance allows it to:

1. Use the parameter scheduling functionality from `ParamScheduler`
2. Provide the standard interface expected by PyTorch's optimizer classes

The `lr_lambda` function defined during initialization converts the parameter schedule to PyTorch's expected format, returning a multiplier relative to the initial learning rate:

```python
def lr_lambda(iteration):
    return self.get_param_value(
        self.init_timestep + iteration * self.timesteps_per_iteration
    ) / self.get_param_value(self.init_timestep)
```

Sources: [warp_drive/training/utils/param_scheduler.py:111-114]()

## Common Parameter Scheduling Patterns

### Learning Rate Scheduling

| Schedule Type | Description | Implementation |
|--------------|-------------|----------------|
| Linear Decay | Gradually decreases learning rate linearly | `[[0, 0.1], [10000, 0.001]]` |
| Step Decay | Maintains constant LR, then drops at intervals | `[[0, 0.1], [5000, 0.1], [5001, 0.01], [10000, 0.01]]` |
| Warmup + Decay | Increases LR during warmup, then decreases | `[[0, 0.001], [1000, 0.1], [10000, 0.001]]` |
| Cyclic | Cycles between higher and lower values | Multiple linear segments forming a cycle |

### Entropy Coefficient Scheduling

Entropy coefficients control exploration vs. exploitation balance. Common patterns include:
- Start with high entropy (more exploration) and gradually decrease (more exploitation)
- Maintain constant entropy throughout training

Sources: [warp_drive/training/utils/param_scheduler.py:16-85]()

## Best Practices

1. **Start with simpler schedules**: Begin with constant values or simple linear decays before trying complex schedules
2. **Consider problem complexity**: Longer training tasks typically benefit more from scheduled parameters
3. **Monitor training metrics**: Adjust schedules based on observed learning curves
4. **Use warmup periods**: For some problems, gradually increasing the learning rate during initial training can improve stability
5. **Coordinate related parameters**: If scheduling multiple parameters, ensure they work well together (e.g., decreasing both learning rate and exploration simultaneously may be counterproductive)

## Conclusion

Parameter scheduling in WarpDrive provides a flexible system for adapting hyperparameters throughout the training process. The system supports both simple constant values and more complex piecewise linear schedules, with built-in PyTorch compatibility for learning rate scheduling. By appropriately scheduling parameters like learning rates and entropy coefficients, users can achieve more stable and efficient training for complex reinforcement learning tasks.

For more information on using these scheduled parameters in specific algorithms, see [Training Process and Algorithms](#5.4).

---

# Page: PyTorch Lightning Integration

# PyTorch Lightning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py)
- [warp_drive/training/deprecate/pytorch_lightning.py](warp_drive/training/deprecate/pytorch_lightning.py)
- [warp_drive/training/deprecate/trainer.py](warp_drive/training/deprecate/trainer.py)
- [warp_drive/training/scripts/example_training_script_pycuda.py](warp_drive/training/scripts/example_training_script_pycuda.py)
- [warp_drive/training/trainers/__init__.py](warp_drive/training/trainers/__init__.py)

</details>



This document describes how WarpDrive integrates with PyTorch Lightning to provide a streamlined, flexible approach to reinforcement learning training. PyTorch Lightning is a lightweight PyTorch wrapper that abstracts away boilerplate training code while maintaining full flexibility, allowing researchers to focus on their models.

## Overview

WarpDrive provides a seamless integration with PyTorch Lightning through dedicated components that enable end-to-end GPU-accelerated reinforcement learning while leveraging Lightning's training utilities, distributed training capabilities, and extensive callback system.

```mermaid
flowchart TD
    subgraph "WarpDrive Components"
        EnvWrapper["EnvWrapper"]
        CUDADataManager["CUDADataManager"]
        CUDAFunctionManager["CUDAFunctionManager"]
    end
    
    subgraph "PyTorch Lightning Integration"
        WarpDriveModule["WarpDriveModule"]
        CUDACallback["CUDACallback"]
        PerfStatsCallback["PerfStatsCallback"]
    end
    
    subgraph "PyTorch Lightning Framework"
        Trainer["Lightning Trainer"]
        LightningDataloader["Lightning DataLoader"]
    end
    
    WarpDriveModule --> EnvWrapper
    WarpDriveModule --> CUDADataManager
    Trainer --> WarpDriveModule
    Trainer --> CUDACallback
    Trainer --> PerfStatsCallback
    WarpDriveModule --> LightningDataloader
```

Sources: [warp_drive/training/pytorch_lightning.py:98-334](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

## Key Components

### WarpDriveModule

The `WarpDriveModule` is the central component of the PyTorch Lightning integration, inheriting from Lightning's `LightningModule` class. It encapsulates the environment, policies, and training logic, providing the standard PyTorch Lightning interfaces for training.

```mermaid
classDiagram
    class LightningModule {
        +train_dataloader()
        +configure_optimizers()
        +training_step()
    }
    
    class WarpDriveModule {
        -env_wrapper: EnvWrapper
        -config: dict
        -policy_tag_to_agent_id_map: dict
        -models: dict
        -trainers: dict
        +__init__(env_wrapper, config, policy_tag_to_agent_id_map)
        +train_dataloader()
        +configure_optimizers()
        +training_step()
        +_generate_training_data()
        +_evaluate_policies()
        +_sample_actions()
        +graceful_close()
        +fetch_episode_states()
    }
    
    LightningModule <|-- WarpDriveModule
    
    class WarpDriveDataset {
        -generate_data: callable
        -batch_size: int
        +__getitem__(batch_index)
        +__len__()
    }
    
    WarpDriveModule --> WarpDriveDataset
```

Sources: [warp_drive/training/pytorch_lightning.py:98-664](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

### Callbacks

Two key callbacks are provided for integration with PyTorch Lightning:

1. **CUDACallback**: Manages CUDA-specific operations, ensuring proper environment reset at the start and end of training.
   
2. **PerfStatsCallback**: Tracks and reports performance statistics, such as training speed and throughput metrics.

```mermaid
classDiagram
    class Callback {
        +on_train_start()
        +on_train_end()
        +on_train_batch_start()
        +on_train_batch_end()
        +on_fit_start()
        +on_fit_end()
    }
    
    class CUDACallback {
        -module: WarpDriveModule
        +on_train_start()
        +on_train_end()
    }
    
    class PerfStatsCallback {
        -batch_size: int
        -num_iters: int
        -log_freq: int
        -training_time: float
        -total_time: float
        +get_perf_stats()
        +pretty_print()
        +on_train_batch_start()
        +on_train_batch_end()
        +on_fit_start()
        +on_fit_end()
    }
    
    Callback <|-- CUDACallback
    Callback <|-- PerfStatsCallback
```

Sources: [warp_drive/training/pytorch_lightning.py:907-994](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py), [warp_drive/training/pytorch_lightning.py:996-1012](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

## Training Process Flow

The integration leverages PyTorch Lightning's training loop while utilizing WarpDrive's GPU-accelerated environment execution. Here's how the training process works:

```mermaid
sequenceDiagram
    participant User as User
    participant Trainer as Lightning Trainer
    participant WDM as WarpDriveModule
    participant Dataset as WarpDriveDataset
    participant EnvW as EnvWrapper
    participant Models as Policy Models
    
    User->>WDM: Initialize(env_wrapper, config, policy_map)
    WDM->>EnvW: Initialize & reset environments
    WDM->>Models: Create policy models
    
    User->>Trainer: Create(callbacks=[CUDACallback, PerfStatsCallback])
    User->>Trainer: fit(WarpDriveModule)
    
    Trainer->>WDM: train_dataloader()
    WDM->>Dataset: Create dataset
    
    loop For each epoch
        Trainer->>WDM: training_step(batch)
        WDM->>Dataset: Get batch
        
        Dataset->>WDM: _generate_training_data()
        WDM->>Models: _evaluate_policies()
        Models-->>WDM: Action probabilities
        WDM->>WDM: _sample_actions()
        WDM->>EnvW: step_all_envs()
        EnvW-->>WDM: observations, rewards, done flags
        
        WDM->>Models: Forward pass for training
        WDM->>WDM: Compute loss and gradients
        WDM->>Models: Update model parameters
        WDM-->>Trainer: Return loss
    end
```

Sources: [warp_drive/training/pytorch_lightning.py:757-764](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py), [warp_drive/training/pytorch_lightning.py:808-899](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

## Implementation Details

### WarpDriveModule Initialization

The `WarpDriveModule` is initialized with several key components:

1. **env_wrapper**: The environment wrapper that manages the GPU-accelerated environment.
2. **config**: Configuration dictionary for the experiment.
3. **policy_tag_to_agent_id_map**: Maps policy names to agent IDs.

During initialization, the module:
- Sets up policy models
- Initializes optimizers and learning rate schedulers
- Configures data placeholders for observations, actions, and rewards
- Prepares performance tracking metrics

Sources: [warp_drive/training/pytorch_lightning.py:104-287](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

### Data Flow and Training

The training process follows these steps:

1. `train_dataloader()` returns a DataLoader with a custom WarpDriveDataset.
2. For each batch, `training_step()` is called, which:
   - Generates rollout data using the environment
   - Evaluates policies and samples actions
   - Computes loss and updates model parameters
   - Tracks and logs performance metrics

```mermaid
flowchart TD
    subgraph "Data Generation"
        GenRollout["Generate Rollout"]
        EvalPolicies["Evaluate Policies"]
        SampleActions["Sample Actions"]
        StepEnvs["Step Environments"]
        ResetDone["Reset Done Environments"]
    end
    
    subgraph "Training"
        ComputeLoss["Compute Loss & Metrics"]
        UpdateParams["Update Model Parameters"]
        LogMetrics["Log Metrics"]
    end
    
    GenRollout --> EvalPolicies
    EvalPolicies --> SampleActions
    SampleActions --> StepEnvs
    StepEnvs --> ResetDone
    
    ResetDone --> ComputeLoss
    ComputeLoss --> UpdateParams
    UpdateParams --> LogMetrics
```

Sources: [warp_drive/training/pytorch_lightning.py:665-753](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py), [warp_drive/training/pytorch_lightning.py:808-899](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

### WarpDriveDataset

The `WarpDriveDataset` class is a custom PyTorch Dataset that generates training data by stepping through environments:

```python
class WarpDriveDataset(Dataset):
    def __init__(self, generate_data: Callable, batch_size):
        self.generate_data = generate_data
        self.batch_size = batch_size
        
    def __getitem__(self, batch_index=0) -> Iterable:
        self.data_dict = self.generate_data(batch_index=batch_index)
        return self.data_dict
        
    def __len__(self):
        return self.batch_size
```

Sources: [warp_drive/training/pytorch_lightning.py:80-96](https://github.com/salesforce/warp-drive/blob/master/warp_drive/training/pytorch_lightning.py)

## Using the PyTorch Lightning Integration

### Basic Usage

To train a WarpDrive environment with PyTorch Lightning:

1. Create an environment wrapper
2. Define policy-to-agent mapping
3. Initialize the WarpDriveModule
4. Set up Lightning Trainer with appropriate callbacks
5. Call the trainer's `fit()` method

Here's an example flow:

```mermaid
flowchart LR
    CreateEnv["Create EnvWrapper"]
    DefinePolicies["Define Policy Mapping"]
    CreateWDM["Create WarpDriveModule"]
    CreateTrainer["Create Lightning Trainer"]
    AddCallbacks["Add Callbacks"]
    Fit["Call trainer.fit()"]
    
    CreateEnv --> DefinePolicies
    DefinePolicies --> CreateWDM
    CreateWDM --> CreateTrainer
    CreateTrainer --> AddCallbacks
    AddCallbacks --> Fit
```

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:238-336](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)

### Complete Example

The following table outlines the key steps to set up and train using the PyTorch Lightning integration, based on the tutorial:

| Step | Description | Code Reference |
|------|-------------|---------------|
| 1 | Create the environment wrapper | `env_wrapper = EnvWrapper(TagContinuous(**run_config["env"]), num_envs=run_config["trainer"]["num_envs"], env_backend="pycuda")` |
| 2 | Define the policy to agent ID mapping | `policy_tag_to_agent_id_map = {"tagger": list(env_wrapper.env.taggers), "runner": list(env_wrapper.env.runners)}` |
| 3 | Initialize the WarpDriveModule | `wd_module = WarpDriveModule(env_wrapper=env_wrapper, config=run_config, policy_tag_to_agent_id_map=policy_tag_to_agent_id_map)` |
| 4 | Create the callbacks | `cuda_callback = CUDACallback(module=wd_module)` and `perf_stats_callback = PerfStatsCallback(...)` |
| 5 | Initialize the PyTorch Lightning Trainer | `trainer = Trainer(accelerator="gpu", devices=num_gpus, callbacks=[cuda_callback, perf_stats_callback], ...)` |
| 6 | Start training | `trainer.fit(wd_module)` |

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:238-372](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)

## Benefits of PyTorch Lightning Integration

The integration with PyTorch Lightning offers several advantages:

1. **Reduced Boilerplate**: Less training code needed, with standard patterns handled by Lightning
2. **Improved Training Organization**: Clear separation of data, model, and training code
3. **Built-in Features**: Easy access to features like:
   - Distributed training
   - Mixed precision training
   - Gradient accumulation
   - Early stopping
   - TensorBoard logging
4. **Performance Monitoring**: Built-in performance tracking via PerfStatsCallback

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:47-56](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)

## Configuration Options

The PyTorch Lightning integration supports various configuration options through the config dictionary:

| Category | Options | Description |
|----------|---------|-------------|
| Environment | `num_envs` | Number of environment replicas to run in parallel |
| Trainer | `train_batch_size` | Total batch size for training |
| Trainer | `num_episodes` | Total number of episodes to train for |
| Policy | `algorithm` | RL algorithm to use (A2C, PPO) |
| Policy | `gamma` | Discount factor |
| Policy | `lr` | Learning rate |
| Policy | `model` | Model architecture details |
| Saving | `metrics_log_freq` | How often to log metrics |
| Saving | `model_params_save_freq` | How often to save model checkpoints |

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:156-216](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)

## Visualization and Evaluation

The `WarpDriveModule` includes methods to fetch episode states and visualize agent behavior:

```python
# Fetch episode states for visualization
episode_states = wd_module.fetch_episode_states(list_of_states=["agent_positions", "agent_status"])

# Generate animation based on these states
animation = generate_env_rollout_animation(wd_module, fps=30)
```

This allows users to visualize the agent's behavior during or after training, which is useful for debugging and evaluation.

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:284-286](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:388-390](https://github.com/salesforce/warp-drive/blob/master/tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)

## Conclusion

The PyTorch Lightning integration provides a powerful, flexible way to train reinforcement learning agents using WarpDrive's GPU acceleration capabilities. By leveraging PyTorch Lightning's abstractions and utilities, users can create cleaner, more maintainable training code while still benefiting from the performance advantages of GPU-accelerated reinforcement learning.

---

# Page: Example Environments

# Example Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/tag_continuous/tag_continuous.py](example_envs/tag_continuous/tag_continuous.py)
- [example_envs/tag_gridworld/tag_gridworld.py](example_envs/tag_gridworld/tag_gridworld.py)
- [warp_drive/cuda_includes/Makefile](warp_drive/cuda_includes/Makefile)
- [warp_drive/utils/common.py](warp_drive/utils/common.py)
- [warp_drive/utils/env_registrar.py](warp_drive/utils/env_registrar.py)
- [warp_drive/utils/gpu_environment_context.py](warp_drive/utils/gpu_environment_context.py)

</details>



## Purpose and Scope

This page provides documentation on the example environments included with WarpDrive, which demonstrate how to build single and multi-agent reinforcement learning environments that can be accelerated on GPUs. These examples serve as templates for creating your own custom environments compatible with the WarpDrive framework.

For information about the core architecture of WarpDrive, see [System Architecture](#2). For details on training systems, see [Training System](#5).

## Environment Overview

WarpDrive includes two main example environments, both implementing variants of a tag game:

1. **TagContinuous**: A physics-based tag game in a continuous 2D space with multiple taggers and runners
2. **TagGridWorld**: A simplified, grid-based tag game with multiple taggers and a single runner

Both environments are implemented to run on either CPU or GPU, demonstrating the flexibility of the WarpDrive framework.

```mermaid
classDiagram
    class CUDAEnvironmentContext {
        +initialize_step_function_context()
        +get_data_dictionary()
        +get_tensor_dictionary()
        +get_reset_pool_dictionary()
    }
    
    class TagContinuous {
        +episode_length
        +grid_length
        +num_taggers
        +num_runners
        +reset()
        +step()
        +update_state()
        +compute_reward()
    }
    
    class TagGridWorld {
        +episode_length
        +grid_length
        +num_taggers
        +reset()
        +step()
        +update_state()
    }
    
    class CUDATagGridWorld {
        +get_data_dictionary()
        +step()
    }
    
    class CUDATagGridWorldWithResetPool {
        +get_data_dictionary()
        +get_reset_pool_dictionary()
        +step()
    }
    
    CUDAEnvironmentContext <|-- TagContinuous
    
    TagGridWorld <|-- CUDATagGridWorld
    CUDAEnvironmentContext <|-- CUDATagGridWorld
    
    TagGridWorld <|-- CUDATagGridWorldWithResetPool
    CUDAEnvironmentContext <|-- CUDATagGridWorldWithResetPool
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:28-307]()
- [example_envs/tag_gridworld/tag_gridworld.py:22-130]()
- [example_envs/tag_gridworld/tag_gridworld.py:320-475]()
- [warp_drive/utils/gpu_environment_context.py:5-45]()

## Environment Integration Architecture

The example environments demonstrate how to integrate with the WarpDrive framework through a consistent architecture. Both CPU and GPU execution paths are supported through the same environment interface.

```mermaid
flowchart TD
    subgraph "WarpDrive Framework"
        ER["EnvironmentRegistrar"]
        EW["EnvWrapper"]
        CUDA["CUDA Managers"]
    end
    
    subgraph "Example Environments"
        TC["TagContinuous"]
        TG["TagGridWorld"]
        CTG["CUDATagGridWorld"]
        CTGR["CUDATagGridWorldWithResetPool"]
    end
    
    subgraph "Environment Context"
        CCTX["CUDAEnvironmentContext"]
    end
    
    ER -->|"registers"| TC
    ER -->|"registers"| TG
    ER -->|"registers"| CTG
    ER -->|"registers"| CTGR
    
    EW -->|"wraps"| TC
    EW -->|"wraps"| TG
    EW -->|"wraps"| CTG
    EW -->|"wraps"| CTGR
    
    CUDA -->|"interacts with"| CCTX
    
    CCTX -->|"inherited by"| TC
    CCTX -->|"inherited by"| CTG
    CCTX -->|"inherited by"| CTGR
    
    TC -->|"CPU/GPU"| EW
    TG -->|"CPU only"| EW
    CTG -->|"GPU only"| EW
    CTGR -->|"GPU with reset pool"| EW
```

Sources:
- [warp_drive/utils/env_registrar.py:4-132]()
- [warp_drive/utils/gpu_environment_context.py:5-45]()

## TagContinuous Environment

`TagContinuous` is a physics-based tag game in a continuous 2D space. It features multiple taggers trying to tag multiple runners.

### Environment Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_taggers` | int | Number of tagger agents |
| `num_runners` | int | Number of runner agents |
| `grid_length` | float | Size of the square grid |
| `episode_length` | int | Maximum steps per episode |
| `max_speed` | float | Maximum agent speed |
| `skill_level_runner` | float | Speed multiplier for runners |
| `skill_level_tagger` | float | Speed multiplier for taggers |
| `tagging_distance` | float | Minimum distance to consider a tag |
| `runner_exits_game_after_tagged` | bool | Whether tagged runners exit the game |
| `env_backend` | str | Execution backend ("cpu", "pycuda", or "numba") |

Sources:
- [example_envs/tag_continuous/tag_continuous.py:38-124]()

### Game Dynamics

In TagContinuous, agents move in a continuous 2D space with physics-based movement:
- Agents have position, direction, speed, and acceleration
- Actions control acceleration and direction changes
- Taggers try to get close to runners
- Runners try to avoid taggers
- Agents can't move beyond the grid boundaries

### State and Observations

```mermaid
flowchart LR
    subgraph "Agent State"
        LOC_X["loc_x (position X)"]
        LOC_Y["loc_y (position Y)"]
        SP["speed"]
        DIR["direction"]
        ACC["acceleration"]
        SIG["still_in_the_game"]
    end
    
    subgraph "Observations"
        OWN["Own State"]
        OTH["Other Agents' States"]
        TYPE["Agent Types (tagger/runner)"]
        TIME["Normalized Timestep"]
    end
    
    LOC_X --> OWN
    LOC_Y --> OWN
    SP --> OWN
    DIR --> OWN
    ACC --> OWN
    
    LOC_X --> OTH
    LOC_Y --> OTH
    SP --> OTH
    DIR --> OTH
    ACC --> OTH
    
    SIG --> OTH
    TYPE --> OTH
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:446-610]()

### Reward Structure

- Taggers:
  - Positive reward for tagging a runner
  - Optional step penalty for each step the game continues
  - Optional penalty for hitting edges
  
- Runners:
  - Negative reward for being tagged
  - Optional reward for each step not tagged
  - Optional reward for surviving until the end
  - Optional penalty for hitting edges

Sources:
- [example_envs/tag_continuous/tag_continuous.py:612-677]()

### GPU Acceleration

The environment's `step()` method can execute on either CPU or GPU:

```mermaid
flowchart TB
    START["step(actions)"]
    CHECK{"env_backend == 'cpu'?"}
    
    CPU["CPU Execution Path:
    - update_state()
    - generate_observation()
    - compute_reward()"]
    
    GPU["GPU Execution Path:
    - Prepare CUDA function arguments
    - Call cuda_step() kernel
    - Process takes place on GPU"]
    
    START --> CHECK
    CHECK -->|"Yes"| CPU
    CHECK -->|"No"| GPU
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:796-887]()

## TagGridWorld Environment

`TagGridWorld` is a simplified, grid-based version of the tag game. Unlike TagContinuous, it features multiple taggers trying to tag a single runner.

### Environment Variants

TagGridWorld comes in three implementations:
1. `TagGridWorld`: Base CPU implementation
2. `CUDATagGridWorld`: GPU-accelerated version
3. `CUDATagGridWorldWithResetPool`: GPU version with random starting position pool

### Environment Configuration

| Parameter | Type | Description |
|-----------|------|-------------|
| `num_taggers` | int | Number of tagger agents |
| `grid_length` | int | Size of the square grid |
| `episode_length` | int | Maximum steps per episode |
| `wall_hit_penalty` | float | Penalty for hitting walls |
| `tag_reward_for_tagger` | float | Reward for taggers upon tagging |
| `tag_penalty_for_runner` | float | Penalty for runner upon being tagged |
| `step_cost_for_tagger` | float | Cost per step for taggers |
| `use_full_observation` | bool | Whether agents see all others or just nearest |
| `env_backend` | str | Execution backend ("cpu", "pycuda", or "numba") |

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:30-62]()

### Game Dynamics

In TagGridWorld, agents move on a discrete grid:
- Agents can move in 5 directions (up, down, left, right, or stay)
- Taggers start at the center
- Runner starts at the corner (0,0)
- Game ends when the runner is tagged or episode length is reached

### State and Observations

The state space includes:
- `loc_x`: X-position on grid
- `loc_y`: Y-position on grid

Observations can be either:
- Full observation: Information about all agents
- Partial observation: Information about self and most relevant other agent

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:194-275]()

### Reset Pool Mechanism

The `CUDATagGridWorldWithResetPool` variant demonstrates how to use a pool of starting positions that can be randomly selected when environments are reset. This is useful for increasing environment diversity during training.

```mermaid
flowchart LR
    subgraph "Reset Pool"
        RP["Random Position Generator"]
        XP["X Position Pool (N variants)"]
        YP["Y Position Pool (N variants)"]
    end
    
    subgraph "Environment Reset"
        RST["reset()"]
        RWP["reset_with_pool()"]
    end
    
    RP -->|"generates"| XP
    RP -->|"generates"| YP
    
    XP -->|"provides"| RWP
    YP -->|"provides"| RWP
    
    RST -->|"default"| ENV["Environment State"]
    RWP -->|"randomized"| ENV
```

Sources:
- [example_envs/tag_gridworld/tag_gridworld.py:383-445]()

## Environment Registration

The example environments can be registered with the WarpDrive framework using the `EnvironmentRegistrar`:

```mermaid
sequenceDiagram
    participant ER as EnvironmentRegistrar
    participant ENV as Environment Class
    participant FW as WarpDrive Framework
    
    ER->>ER: add(env_backend, cuda_env_src_path)
    ENV->>ER: Register with @env_registrar.add decorator
    ER->>ER: Store in _cpu_envs, _cuda_envs, or _numba_envs
    
    FW->>ER: get(name, env_backend)
    ER->>FW: Return appropriate environment class
```

Sources:
- [warp_drive/utils/env_registrar.py:4-132]()

## GPU Implementation Details

To implement an environment that can run on the GPU, environments must:

1. Inherit from `CUDAEnvironmentContext`
2. Implement `get_data_dictionary()` to define data that will be transferred to the GPU
3. Optionally implement `get_reset_pool_dictionary()` for environment resets with randomization

The GPU environment execution bypasses most of the Python code and runs directly on the GPU, providing significant speedups.

Sources:
- [warp_drive/utils/gpu_environment_context.py:5-45]()
- [example_envs/tag_continuous/tag_continuous.py:680-756]()
- [example_envs/tag_gridworld/tag_gridworld.py:327-349]()

## Data Flow Between CPU and GPU

```mermaid
flowchart TD
    subgraph "CPU Side"
        ENV["Environment Class"]
        DD["Data Dictionary"]
        RPD["Reset Pool Dictionary"]
    end
    
    subgraph "GPU Side"
        GS["CUDA Global State"]
        STEP["CUDA Step Function"]
        OBS["CUDA Generated Observations"]
        REW["CUDA Computed Rewards"]
    end
    
    ENV -->|"get_data_dictionary()"| DD
    ENV -->|"get_reset_pool_dictionary()"| RPD
    
    DD -->|"push_data_to_device()"| GS
    RPD -->|"push_data_to_device()"| GS
    
    ENV -->|"step()"| STEP
    STEP -->|"operates on"| GS
    GS -->|"produces"| OBS
    GS -->|"produces"| REW
    
    OBS -->|"pull_data_from_device()"| ENV
    REW -->|"pull_data_from_device()"| ENV
```

Sources:
- [example_envs/tag_continuous/tag_continuous.py:680-756]()
- [example_envs/tag_continuous/tag_continuous.py:796-852]()
- [example_envs/tag_gridworld/tag_gridworld.py:351-380]()

## Using the Example Environments

The example environments can be instantiated directly or through the environment registrar:

```python
# Direct instantiation
from example_envs.tag_continuous.tag_continuous import TagContinuous
env = TagContinuous(num_taggers=5, num_runners=10, env_backend="cpu")

# Using environment registrar
from warp_drive.utils.env_registrar import env_registrar
Env = env_registrar.get("tagcontinuous", env_backend="pycuda")
env = Env(num_taggers=5, num_runners=10)
```

For GPU execution, the environment must be wrapped by a `EnvWrapper` that handles the GPU data transfer and function execution.

Sources:
- [warp_drive/utils/env_registrar.py:68-86]()

---

# Page: Tag Environments

# Tag Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/tag_continuous/tag_continuous.py](example_envs/tag_continuous/tag_continuous.py)
- [example_envs/tag_gridworld/tag_gridworld.py](example_envs/tag_gridworld/tag_gridworld.py)
- [tutorials/assets/tag_continuous_training/runner_1000010000.state_dict](tutorials/assets/tag_continuous_training/runner_1000010000.state_dict)
- [tutorials/assets/tag_continuous_training/t=0.png](tutorials/assets/tag_continuous_training/t=0.png)
- [tutorials/assets/tag_continuous_training/t=250.png](tutorials/assets/tag_continuous_training/t=250.png)
- [tutorials/assets/tag_continuous_training/t=500.png](tutorials/assets/tag_continuous_training/t=500.png)
- [tutorials/assets/tag_continuous_training/tagger_1000010000.state_dict](tutorials/assets/tag_continuous_training/tagger_1000010000.state_dict)
- [warp_drive/utils/gpu_environment_context.py](warp_drive/utils/gpu_environment_context.py)

</details>



This document provides technical documentation for the Tag Environments included in the WarpDrive framework. Tag Environments are multi-agent reinforcement learning environments that simulate pursuit-evasion scenarios where "taggers" attempt to catch "runners". WarpDrive provides two main tag environment implementations: TagContinuous (a continuous 2D space environment) and TagGridWorld (a discrete grid-based version).

## Environment Overview

The Tag Environments serve as benchmark environments for multi-agent reinforcement learning, demonstrating WarpDrive's GPU acceleration capabilities. They feature asymmetric agent roles and partial/full observation settings, making them useful for testing various reinforcement learning algorithms.

```mermaid
classDiagram
    class CUDAEnvironmentContext {
        +initialize_step_function_context()
        +get_data_dictionary()
        +get_tensor_dictionary()
        +get_reset_pool_dictionary()
        #cuda_data_manager
        #cuda_function_manager
        #cuda_step
        #cuda_step_function_feed
    }
    
    class TagContinuous {
        +name: "TagContinuous"
        +reset()
        +step(actions)
        +update_state(delta_accelerations, delta_turns)
        +compute_reward()
        +generate_observation()
        +get_data_dictionary()
        -num_taggers
        -num_runners
        -grid_length
        -episode_length
        -global_state
    }
    
    class TagGridWorld {
        +name: "TagGridWorld"
        +reset()
        +step(actions)
        +update_state(actions_x, actions_y)
        +generate_observation()
        -num_taggers
        -grid_length
        -episode_length
        -global_state
    }
    
    class CUDATagGridWorld {
        +get_data_dictionary()
        +step(actions)
    }
    
    class CUDATagGridWorldWithResetPool {
        +get_data_dictionary()
        +get_reset_pool_dictionary()
        +step(actions)
    }
    
    CUDAEnvironmentContext <|-- TagContinuous
    TagGridWorld <|-- CUDATagGridWorld
    TagGridWorld <|-- CUDATagGridWorldWithResetPool
    CUDAEnvironmentContext <|-- CUDATagGridWorld
    CUDAEnvironmentContext <|-- CUDATagGridWorldWithResetPool
```

**Tag Environments Class Hierarchy**

Sources: [example_envs/tag_continuous/tag_continuous.py:28-307]()), [example_envs/tag_gridworld/tag_gridworld.py:22-320](), [warp_drive/utils/gpu_environment_context.py:5-45]()

## TagContinuous Environment

The TagContinuous environment simulates a tag game on a continuous circular 2D space with the following characteristics:

- Multiple taggers try to tag multiple runners
- Agents move with continuous dynamics including direction, speed, and acceleration
- Runners can exit the game after being tagged (configurable)
- Observations can be full (all agents) or partial (k-nearest neighbors)
- Supports both CPU and GPU (CUDA) execution

### State Space

The continuous state space for each agent includes:
- **Position**: `loc_x`, `loc_y` (continuous 2D coordinates)
- **Movement**: `speed`, `direction`, `acceleration`
- **Status**: `still_in_the_game` (indicates if an agent is still active)
- **Agent Type**: tagger (1) or runner (0)

### Action Space

Actions in TagContinuous are:
- **Acceleration**: Discrete levels between `min_acceleration` and `max_acceleration`
- **Turn**: Discrete angular changes between `min_turn` and `max_turn`

```mermaid
flowchart LR
    subgraph "TagContinuous State & Action"
        subgraph "Agent State"
            loc_x["loc_x (position)"]
            loc_y["loc_y (position)"]
            speed["speed"]
            direction["direction (rad)"]
            accel["acceleration"]
            still_in_game["still_in_the_game"]
        end
        
        subgraph "Actions"
            acc_action["acceleration_action\n(discrete levels)"]
            turn_action["turn_action\n(discrete angles)"]
        end
        
        subgraph "Update Logic"
            update_state["update_state()"]
        end
        
        acc_action --> update_state
        turn_action --> update_state
        
        update_state --> direction
        update_state --> accel
        update_state --> speed
        
        speed --> loc_x
        speed --> loc_y
        direction --> loc_x
        direction --> loc_y
    end
```

**TagContinuous State and Action Flow**

Sources: [example_envs/tag_continuous/tag_continuous.py:339-402]()

### Reward Structure

The reward function includes:
- Positive rewards for taggers when they tag runners
- Negative rewards for runners when they get tagged
- Step rewards/penalties for each timestep
- Edge hit penalties when agents hit the grid boundaries
- End-of-game rewards for runners that survive until the end

Sources: [example_envs/tag_continuous/tag_continuous.py:612-677]()

### Configuration Parameters

The TagContinuous environment can be customized with many parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_taggers` | Number of tagger agents | 1 |
| `num_runners` | Number of runner agents | 10 |
| `grid_length` | Size of the square grid | 10.0 |
| `episode_length` | Maximum number of steps per episode | 100 |
| `max_speed` | Maximum agent speed | 1.0 |
| `skill_level_runner` | Multiplier to runner's max speed | 1.0 |
| `skill_level_tagger` | Multiplier to tagger's max speed | 1.0 |
| `max_acceleration` | Maximum acceleration | 1.0 |
| `min_acceleration` | Minimum acceleration | -1.0 |
| `max_turn` | Maximum turn angle | π/2 |
| `min_turn` | Minimum turn angle | -π/2 |
| `tagging_distance` | Distance within which a runner is tagged | 0.01 * grid_length |
| `use_full_observation` | Whether agents observe all or just nearest agents | True |
| `num_other_agents_observed` | Number of nearest agents observed (if not full obs) | 2 |
| `runner_exits_game_after_tagged` | Whether tagged runners exit or remain in game | True |
| `env_backend` | Environment execution backend (cpu/pycuda/numba) | "cpu" |

Sources: [example_envs/tag_continuous/tag_continuous.py:38-124]()

## TagGridWorld Environment

The TagGridWorld environment is a simplified discrete version of the tag game:

- Multiple taggers (configurable) try to tag a single runner
- Agents move on a discrete grid with up/down/left/right/stay actions
- The game ends when the runner is tagged or the episode ends
- Supports both CPU and GPU (CUDA) execution

### State Space

The grid state space for each agent includes:
- **Position**: `loc_x`, `loc_y` (integer grid coordinates)
- **Agent Type**: tagger (0) or runner (1)

### Action Space

Actions in TagGridWorld are discrete movements:
- `[0, 0]`: Stay in place
- `[1, 0]`: Move right
- `[-1, 0]`: Move left
- `[0, 1]`: Move up
- `[0, -1]`: Move down

```mermaid
flowchart LR
    subgraph "TagGridWorld State & Action"
        subgraph "Agent State"
            loc_x["loc_x (grid position)"]
            loc_y["loc_y (grid position)"]
            agent_type["agent_type (0=tagger, 1=runner)"]
        end
        
        subgraph "Actions"
            actions["Discrete Action ID"]
            step_actions["step_actions\n[0,0], [1,0], [-1,0], [0,1], [0,-1]"]
        end
        
        subgraph "Update Logic"
            update_state["update_state(actions_x, actions_y)"]
        end
        
        actions --> step_actions
        step_actions --> update_state
        
        update_state --> loc_x
        update_state --> loc_y
    end
```

**TagGridWorld State and Action Flow**

Sources: [example_envs/tag_gridworld/tag_gridworld.py:152-192]()

### Reward Structure

The reward function includes:
- Positive rewards for taggers when they tag the runner
- Negative rewards for the runner when tagged
- Step costs for taggers for each timestep
- Wall hit penalties when agents hit grid boundaries

Sources: [example_envs/tag_gridworld/tag_gridworld.py:152-192]()

### Configuration Parameters

The TagGridWorld environment can be customized with these parameters:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_taggers` | Number of tagger agents | 10 |
| `grid_length` | Size of the square grid | 10 |
| `episode_length` | Maximum number of steps per episode | 100 |
| `wall_hit_penalty` | Penalty for hitting the grid boundaries | 0.1 |
| `tag_reward_for_tagger` | Reward for taggers when they tag the runner | 10.0 |
| `tag_penalty_for_runner` | Penalty for runner when tagged | 2.0 |
| `step_cost_for_tagger` | Cost per step for taggers | 0.01 |
| `use_full_observation` | Whether agents observe all or just nearest agents | True |
| `env_backend` | Environment execution backend (cpu/pycuda/numba) | "cpu" |

Sources: [example_envs/tag_gridworld/tag_gridworld.py:30-63]()

## GPU Acceleration

Both tag environments support GPU acceleration through WarpDrive's CUDA integration. This is implemented by extending the `CUDAEnvironmentContext` class, which provides the necessary interface for GPU-accelerated environment execution.

```mermaid
flowchart TD
    subgraph "TagContinuous GPU Execution"
        tc_step["TagContinuous.step(actions)"]
        tcuda_step["CUDA step kernel"]
        tc_data["Environment Data\n(loc_x, loc_y, speed, etc.)"]
    end
    
    subgraph "TagGridWorld GPU Execution"
        tgw_step["CUDATagGridWorld.step(actions)"]
        tgwcuda_step["CUDA step kernel"]
        tgw_data["Environment Data\n(loc_x, loc_y)"]
    end
    
    subgraph "CUDAEnvironmentContext"
        init_step["initialize_step_function_context()"]
        get_data["get_data_dictionary()"]
        get_pool["get_reset_pool_dictionary()"]
    end
    
    tc_step --> tcuda_step
    tcuda_step --> tc_data
    tc_data --> tcuda_step
    
    tgw_step --> tgwcuda_step
    tgwcuda_step --> tgw_data
    tgw_data --> tgwcuda_step
    
    init_step --> tc_step
    init_step --> tgw_step
    
    get_data --> tc_data
    get_data --> tgw_data
    
    get_pool --> tgw_data
```

**Tag Environments GPU Execution Flow**

Sources: [example_envs/tag_continuous/tag_continuous.py:796-852](), [example_envs/tag_gridworld/tag_gridworld.py:351-380](), [warp_drive/utils/gpu_environment_context.py:17-33]()

### TagContinuous GPU Acceleration

For TagContinuous, the GPU acceleration consolidates all environment operations (update_state, generate_observation, compute_reward) into a single CUDA kernel. This avoids costly CPU-GPU transfers during environment stepping.

The data for GPU execution is prepared via:
- `get_data_dictionary()` which packages environment data
- Indexed access to data through the CUDA step function

Sources: [example_envs/tag_continuous/tag_continuous.py:680-756](), [example_envs/tag_continuous/tag_continuous.py:796-852]()

### TagGridWorld GPU Variants

TagGridWorld has two GPU-accelerated variants:

1. **CUDATagGridWorld**:
   - Standard GPU-accelerated implementation
   - Executes environment step on GPU
   - Data is managed through the CUDA data manager

2. **CUDATagGridWorldWithResetPool**:
   - Extends GPU acceleration with a reset pool mechanism
   - Uses random environment resets for training variety
   - Uses a pool of pre-generated starting positions

Sources: [example_envs/tag_gridworld/tag_gridworld.py:320-380](), [example_envs/tag_gridworld/tag_gridworld.py:383-475]()

## Training Visualization

When training with the Tag environments, the state of the environment can be visualized to show agent positions and movements over time. Examples show the progress of agent behaviors at different training timesteps.

The continuous tag environment visualization shows taggers (typically in one color) pursuing runners (in a different color) across a 2D plane, with their paths traced over time.

Sources: [tutorials/assets/tag_continuous_training/t=0.png](), [tutorials/assets/tag_continuous_training/t=250.png](), [tutorials/assets/tag_continuous_training/t=500.png]()

## Usage Example

To use the tag environments in WarpDrive:

1. Import the desired environment
2. Initialize with appropriate parameters
3. Wrap with WarpDrive's EnvWrapper
4. Configure and run training

For example, to use TagContinuous:

```python
from example_envs.tag_continuous.tag_continuous import TagContinuous
from warp_drive.env_wrapper import EnvWrapper

# Create environment instance
env = TagContinuous(
    num_taggers=5,
    num_runners=20,
    grid_length=20.0,
    episode_length=200,
    max_speed=1.5,
    skill_level_runner=1.2,
    skill_level_tagger=1.0,
    use_full_observation=False,
    num_other_agents_observed=5,
    env_backend="pycuda"  # or "numba" or "cpu"
)

# Wrap with WarpDrive EnvWrapper
env_wrapper = EnvWrapper(env)

# Now ready for training with WarpDrive
```

Sources: [example_envs/tag_continuous/tag_continuous.py:28-124]()

## Summary

The Tag environments in WarpDrive demonstrate how multi-agent reinforcement learning tasks can be GPU-accelerated for significantly faster training. Both continuous and discrete variants provide different levels of complexity and challenge for RL algorithms. Their implementation showcases the integration pattern for CUDA-accelerated environments in the WarpDrive framework.

---

# Page: Classic Control Environments

# Classic Control Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/single_agent/__init__.py](example_envs/single_agent/__init__.py)
- [example_envs/single_agent/base.py](example_envs/single_agent/base.py)
- [example_envs/single_agent/classic_control/__init__.py](example_envs/single_agent/classic_control/__init__.py)
- [example_envs/single_agent/classic_control/acrobot/acrobot.py](example_envs/single_agent/classic_control/acrobot/acrobot.py)
- [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py](example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py)
- [example_envs/single_agent/classic_control/cartpole/__init__.py](example_envs/single_agent/classic_control/cartpole/__init__.py)
- [example_envs/single_agent/classic_control/cartpole/cartpole.py](example_envs/single_agent/classic_control/cartpole/cartpole.py)
- [example_envs/single_agent/classic_control/cartpole/cartpole_step_numba.py](example_envs/single_agent/classic_control/cartpole/cartpole_step_numba.py)
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py](example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py)
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car_step_numba.py](example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car_step_numba.py)
- [example_envs/single_agent/classic_control/mountain_car/mountain_car_step_numba.py](example_envs/single_agent/classic_control/mountain_car/mountain_car_step_numba.py)
- [tests/example_envs/numba_tests/single_agent/classic_control/test_acrobot.py](tests/example_envs/numba_tests/single_agent/classic_control/test_acrobot.py)
- [tests/example_envs/numba_tests/single_agent/classic_control/test_cartpole.py](tests/example_envs/numba_tests/single_agent/classic_control/test_cartpole.py)
- [tests/example_envs/numba_tests/single_agent/classic_control/test_continuous_mountain_car.py](tests/example_envs/numba_tests/single_agent/classic_control/test_continuous_mountain_car.py)
- [warp_drive/training/run_configs/single_acrobot.yaml](warp_drive/training/run_configs/single_acrobot.yaml)
- [warp_drive/training/run_configs/single_cartpole.yaml](warp_drive/training/run_configs/single_cartpole.yaml)
- [warp_drive/training/run_configs/single_continuous_mountain_car.yaml](warp_drive/training/run_configs/single_continuous_mountain_car.yaml)

</details>



## Purpose and Scope

This document details the classic control environments implemented in the WarpDrive framework, including CartPole, Acrobot, and Mountain Car variants. It explains how these environments are structured, optimized for GPU execution, and integrated with WarpDrive's training system. For information about other types of environments like Tag environments, see [Tag Environments](#7.1).

## Overview

Classic control environments are fundamental benchmarks in reinforcement learning, originating from the OpenAI Gym library. WarpDrive implements GPU-accelerated versions of these environments, enabling much faster training while maintaining the same behaviors as their CPU counterparts.

```mermaid
flowchart TB
    subgraph "Classic Control Environments"
        direction TB
        CartPole["CartPole"]
        Acrobot["Acrobot"]
        MountainCar["Mountain Car"]
        ContinuousMountainCar["Continuous Mountain Car"]
    end
    
    subgraph "Implementation Structure"
        CPUEnv["CPU Environment Classes"]
        GPUEnv["GPU Environment Classes"]
        NumbaStep["Numba CUDA Step Functions"]
    end
    
    subgraph "WarpDrive Integration"
        EnvWrapper["EnvWrapper"]
        DataManager["CUDA Data Manager"]
        FunctionManager["CUDA Function Manager"]
        Trainer["Trainer"]
    end
    
    CartPole & Acrobot & MountainCar & ContinuousMountainCar --> CPUEnv
    CPUEnv --> GPUEnv
    GPUEnv --> NumbaStep
    GPUEnv --> EnvWrapper
    EnvWrapper --> DataManager
    EnvWrapper --> FunctionManager
    EnvWrapper --> Trainer
```

Sources:
- [example_envs/single_agent/classic_control/cartpole/cartpole.py]()
- [example_envs/single_agent/classic_control/acrobot/acrobot.py]() 
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py]()
- [example_envs/single_agent/base.py]()

## Environment Architecture

Each classic control environment follows a consistent architecture pattern with two primary classes:

1. A CPU implementation class (e.g., `ClassicControlCartPoleEnv`) that wraps the corresponding Gym environment
2. A GPU implementation class (e.g., `CUDAClassicControlCartPoleEnv`) that extends the CPU class with CUDA capabilities

```mermaid
classDiagram
    class SingleAgentEnv {
        +episode_length
        +env_backend
        +reset_pool_size
        +seed
        +step()*
        +reset()*
    }
    
    class CUDAEnvironmentContext {
        +get_data_dictionary()*
        +get_tensor_dictionary()*
        +get_reset_pool_dictionary()*
        +step()*
    }
    
    class ClassicControlCartPoleEnv {
        +gym_env: CartPoleEnv
        +action_space
        +observation_space
        +step()
        +reset()
    }
    
    class CUDAClassicControlCartPoleEnv {
        +get_data_dictionary()
        +get_tensor_dictionary()
        +get_reset_pool_dictionary()
        +step()
    }
    
    SingleAgentEnv <|-- ClassicControlCartPoleEnv
    ClassicControlCartPoleEnv <|-- CUDAClassicControlCartPoleEnv
    CUDAEnvironmentContext <|-- CUDAClassicControlCartPoleEnv
    
    note for CUDAClassicControlCartPoleEnv "Uses NumbaClassicControlCartPoleEnvStep function for GPU execution"
```

Sources:
- [example_envs/single_agent/base.py]()
- [example_envs/single_agent/classic_control/cartpole/cartpole.py:14-48]()
- [example_envs/single_agent/classic_control/cartpole/cartpole.py:50-129]()

## Implemented Environments

### CartPole

In the CartPole environment, the agent must balance a pole attached to a cart by moving the cart left or right.

**State Space:** 4 continuous variables
- Cart position
- Cart velocity
- Pole angle
- Pole angular velocity

**Action Space:** Discrete (2)
- 0: Push cart left
- 1: Push cart right

**Reward:** +1 for each timestep the pole remains upright
**Episode Termination:** Pole angle exceeds threshold, cart position exceeds bounds, or max episode length reached

Sources:
- [example_envs/single_agent/classic_control/cartpole/cartpole.py]()
- [example_envs/single_agent/classic_control/cartpole/cartpole_step_numba.py]()
- [warp_drive/training/run_configs/single_cartpole.yaml]()

### Acrobot

The Acrobot consists of two links connected by a joint, with the goal of swinging the end of the lower link up to a given height.

**State Space:** 6 continuous variables
- cos(θ₁), sin(θ₁)
- cos(θ₂), sin(θ₂)
- θ̇₁ (angular velocity of first link)
- θ̇₂ (angular velocity of second link)

**Action Space:** Discrete (3)
- 0: Apply -1 torque
- 1: Apply 0 torque
- 2: Apply +1 torque

**Reward:** -1 per timestep until goal position is reached
**Episode Termination:** Goal position reached or max episode length reached

Sources:
- [example_envs/single_agent/classic_control/acrobot/acrobot.py]()
- [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py]()
- [warp_drive/training/run_configs/single_acrobot.yaml]()

### Mountain Car and Continuous Mountain Car

In the Mountain Car environments, an underpowered car must reach the top of a hill by building momentum.

#### Mountain Car (Discrete)

**State Space:** 2 continuous variables
- Position
- Velocity

**Action Space:** Discrete (3)
- 0: Push left
- 1: No push
- 2: Push right

**Reward:** -1 per timestep

#### Continuous Mountain Car

**State Space:** Same as discrete version
- Position
- Velocity

**Action Space:** Continuous (1)
- Force value between -1.0 and 1.0

**Reward:** +100 for reaching goal, -0.1*(action^2) per timestep (to penalize excessive force)

Sources:
- [example_envs/single_agent/classic_control/mountain_car/mountain_car_step_numba.py]()
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py]()
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car_step_numba.py]()
- [warp_drive/training/run_configs/single_continuous_mountain_car.yaml]()

## GPU Acceleration Architecture

The classic control environments are optimized for GPU execution through a specialized architecture:

```mermaid
sequenceDiagram
    participant Trainer
    participant EnvWrapper
    participant CPUEnv as ClassicControlEnv
    participant GPUEnv as CUDAClassicControlEnv
    participant NumbaStep as NumbaStepFunction
    participant GPU as GPU Memory
    
    Trainer->>EnvWrapper: create_env_wrapper(env_class)
    EnvWrapper->>GPUEnv: initialize
    GPUEnv->>CPUEnv: inherit base functionality
    
    GPUEnv->>GPU: get_data_dictionary() transfer
    GPUEnv->>GPU: get_reset_pool_dictionary() transfer
    
    loop Training Loop
        Trainer->>EnvWrapper: step_all_envs()
        EnvWrapper->>GPUEnv: step(actions)
        GPUEnv->>NumbaStep: launch kernel[grid, block]
        NumbaStep->>GPU: directly modify state, rewards, done flags
        GPUEnv-->>EnvWrapper: return (handled by CUDA managers)
        EnvWrapper-->>Trainer: return observations, rewards, dones
    end
```

Sources:
- [example_envs/single_agent/classic_control/cartpole/cartpole.py:103-128]()
- [example_envs/single_agent/classic_control/acrobot/acrobot.py:93-109]()
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py:102-126]()

## Data Management

The GPU implementations manage data through three critical methods:

1. `get_data_dictionary()`: Defines the environment state and parameters that need to be available on the GPU
2. `get_tensor_dictionary()`: Defines any additional tensor data needed (typically empty for these environments)
3. `get_reset_pool_dictionary()`: Creates a pool of initial states for efficient environment resetting

This structure enables the majority of computation to remain on the GPU, minimizing costly CPU-GPU transfers.

| Environment Component | CPU Implementation | GPU Implementation | Step Function |
|-----------------------|-------------------|-------------------|--------------|
| CartPole | `ClassicControlCartPoleEnv` | `CUDAClassicControlCartPoleEnv` | `NumbaClassicControlCartPoleEnvStep` |
| Acrobot | `ClassicControlAcrobotEnv` | `CUDAClassicControlAcrobotEnv` | `NumbaClassicControlAcrobotEnvStep` |
| Mountain Car | *Not shown in files* | *Not shown in files* | `NumbaClassicControlMountainCarEnvStep` |
| Continuous Mountain Car | `ClassicControlContinuousMountainCarEnv` | `CUDAClassicControlContinuousMountainCarEnv` | `NumbaClassicControlContinuousMountainCarEnvStep` |

Sources:
- [example_envs/single_agent/classic_control/cartpole/cartpole.py:52-101]()
- [example_envs/single_agent/classic_control/acrobot/acrobot.py:52-91]()
- [example_envs/single_agent/classic_control/continuous_mountain_car/continuous_mountain_car.py:52-100]()

## Reset Pool Mechanism

A key feature of these environments is the reset pool mechanism, which pre-generates a set of valid initial states to efficiently reset environments during training:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        InitialState["Create Initial State"]
        ResetPool["Generate Reset Pool (if reset_pool_size >= 2)"]
        GPUTransfer["Transfer to GPU"]
    end
    
    subgraph "Training Loop"
        CheckDone["Check Done Flags"]
        ResetDone["Reset Done Environments"]
        SamplePool["Sample from Reset Pool"]
    end
    
    InitialState --> ResetPool
    ResetPool --> GPUTransfer
    
    CheckDone --> ResetDone
    ResetDone --> SamplePool
```

The reset pool is particularly important for maintaining high GPU utilization, as it allows environments to be reset without CPU intervention.

Sources:
- [example_envs/single_agent/classic_control/cartpole/cartpole.py:88-101]()
- [example_envs/single_agent/classic_control/acrobot/acrobot.py:77-91]()
- [tests/example_envs/numba_tests/single_agent/classic_control/test_cartpole.py:47-90]()

## Training Configuration

Training with classic control environments is configured through YAML files that specify environment parameters, training settings, and policy network architecture.

Example configuration for CartPole:

```yaml
# Environment settings
env:
    episode_length: 500
    reset_pool_size: 1000
# Trainer settings
trainer:
    num_envs: 100
    num_episodes: 200000
    train_batch_size: 50000
    env_backend: "numba"
# Policy network settings
policy:
    shared:
        algorithm: "A2C"
        gamma: 0.99
        lr: 0.001
        model:
            type: "fully_connected"
            fc_dims: [32, 32]
```

Each environment includes a corresponding configuration file that can be customized for different training requirements.

Sources:
- [warp_drive/training/run_configs/single_cartpole.yaml]()
- [warp_drive/training/run_configs/single_acrobot.yaml]()
- [warp_drive/training/run_configs/single_continuous_mountain_car.yaml]()

## Performance Considerations

The GPU-accelerated implementations provide significant performance advantages:

1. **Parallelism**: Thousands of environment instances can run concurrently on a single GPU
2. **Minimized Transfers**: Environment state remains on the GPU throughout training
3. **Reset Efficiency**: Reset pool mechanism allows quick environment resets without CPU intervention

These optimizations enable training throughput that is orders of magnitude higher than CPU-based implementations.

Sources:
- [tests/example_envs/numba_tests/single_agent/classic_control/test_cartpole.py]()
- [tests/example_envs/numba_tests/single_agent/classic_control/test_acrobot.py]()
- [tests/example_envs/numba_tests/single_agent/classic_control/test_continuous_mountain_car.py]()

---

# Page: Tutorials and Examples

# Tutorials and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/single_agent/classic_control/acrobot/acrobot.py](example_envs/single_agent/classic_control/acrobot/acrobot.py)
- [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py](example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-1.a-warp_drive_basics.ipynb](tutorials/tutorial-1.a-warp_drive_basics.ipynb)
- [tutorials/tutorial-1.b-warp_drive_basics.ipynb](tutorials/tutorial-1.b-warp_drive_basics.ipynb)
- [tutorials/tutorial-2.a-warp_drive_sampler.ipynb](tutorials/tutorial-2.a-warp_drive_sampler.ipynb)
- [tutorials/tutorial-2.b-warp_drive_sampler.ipynb](tutorials/tutorial-2.b-warp_drive_sampler.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py)
- [warp_drive/training/run_configs/single_acrobot.yaml](warp_drive/training/run_configs/single_acrobot.yaml)
- [warp_drive/training/run_configs/single_cartpole.yaml](warp_drive/training/run_configs/single_cartpole.yaml)

</details>



This page provides a comprehensive guide to the tutorials and examples available in the WarpDrive framework. These materials are designed to help users understand how to use WarpDrive for GPU-accelerated reinforcement learning, from basic concepts to advanced training techniques.

## Overview of Available Tutorials

WarpDrive provides a series of tutorials that progressively build on each other, taking you from the basic concepts of GPU-accelerated reinforcement learning to advanced multi-agent training scenarios.

```mermaid
flowchart TD
    subgraph "1. WarpDrive Basics"
        BA["1.a: PyCUDA Basics"]
        BB["1.b: Numba Basics"]
    end
    
    subgraph "2. Sampler"
        SA["2.a: PyCUDA Sampler"]
        SB["2.b: Numba Sampler"]
    end
    
    subgraph "3. Reset and Log"
        RL["3: Resetter and Logger"]
    end
    
    subgraph "4. Custom Environments"
        CE1["4.a: PyCUDA Environments"]
        CE2["4.b: Numba Environments"]
    end
    
    subgraph "5. Training"
        BT["5: Basic Training"]
        ST["6: Scaling Up Training"]
        PT["7: PyTorch Lightning"]
    end
    
    subgraph "Quick Start"
        QS["Simple End-to-End Example"]
    end
    
    BA --> SA
    BB --> SB
    SA --> RL
    SB --> RL
    RL --> CE1
    RL --> CE2
    CE1 --> BT
    CE2 --> BT
    BT --> ST
    BT --> PT
    QS -.-> BT
```

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:44-57](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:420-431]()

## Quick Start Example

For those looking to get started quickly, WarpDrive includes a simple end-to-end example that demonstrates the core functionality in a minimal implementation.

### Simple End-to-End Example

The `simple-end-to-end-example.ipynb` notebook provides a condensed example that shows how to:

1. Define environment and training configurations
2. Create an environment wrapper
3. Map policies to agents
4. Create a trainer and start training

```mermaid
sequenceDiagram
    participant User
    participant EnvWrapper
    participant Trainer
    participant GPU
    
    User->>EnvWrapper: Create with TagContinuous environment
    User->>User: Define policy_tag_to_agent_id_map
    User->>Trainer: Create with env_wrapper and config
    User->>Trainer: Call train()
    Trainer->>GPU: Push data to device
    
    loop Training Loop
        Trainer->>GPU: Generate rollout batch
        Trainer->>GPU: Update model parameters
        Trainer->>User: Log metrics
    end
    
    User->>Trainer: graceful_close()
```

This example uses the Tag environment with taggers and runners, demonstrating multi-agent reinforcement learning in just approximately 40 lines of code.

Sources: [tutorials/simple-end-to-end-example.ipynb:178-204]()

## Basic Tutorials

### 1. WarpDrive Basics

The WarpDrive basics tutorials introduce the fundamental concepts for working with GPUs in reinforcement learning:

- **Tutorial 1.a (PyCUDA)**: Introduces the PyCUDA backend for WarpDrive, covering data transfer between CPU and GPU, array manipulation, and function execution.
- **Tutorial 1.b (Numba)**: Covers the same basic concepts using the Numba backend instead of PyCUDA.

Key components introduced:
- `PyCUDADataManager`/`NumbaDataManager`: Handles data transfers between CPU and GPU
- `PyCUDAFunctionManager`/`NumbaFunctionManager`: Manages CUDA functions and their execution
- `DataFeed`: Helper for preparing data to be pushed to the GPU

Sources: [tutorials/tutorial-1.a-warp_drive_basics.ipynb:41-77](), [tutorials/tutorial-1.b-warp_drive_basics.ipynb:41-66]()

### 2. WarpDrive Sampler

The sampler tutorials cover how to efficiently sample actions using the policy distribution:

- **Tutorial 2.a (PyCUDA)**: Explains the `PyCUDASampler` component
- **Tutorial 2.b (Numba)**: Explains the `NumbaSampler` component

These tutorials demonstrate:
- How to register actions
- How to sample from probability distributions on the GPU
- Performance comparisons with other sampling methods

Sources: [tutorials/tutorial-2.a-warp_drive_sampler.ipynb:51-59](), [tutorials/tutorial-2.b-warp_drive_sampler.ipynb:51-59]()

### 3. Reset and Log

Tutorial 3 covers the environment reset and logging functionalities:

- `PyCUDAEnvironmentReset`: Resets environments in-place on the GPU
- `PyCUDALogController`: Logs episode history on the GPU

This tutorial explains how to:
- Configure data for reset and logging
- Use the reset controller to handle done flags
- Capture and retrieve logs for analysis

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:51-66]()

## Environment Creation Tutorials

WarpDrive provides tutorials for creating custom environments that can run efficiently on GPUs:

- **Tutorial 4.a**: Creating custom environments with PyCUDA
- **Tutorial 4.b**: Creating custom environments with Numba

These tutorials explain how to:
- Structure CUDA environment code
- Implement the `step()` function
- Create reset pools
- Handle observations, actions, and rewards

## Training Tutorials

### Basic Training (Tutorial 5)

Tutorial 5 demonstrates how to perform end-to-end training using WarpDrive:

```mermaid
flowchart LR
    subgraph "Training Setup"
        C["Configuration"] --> E["Environment Wrapper"]
        E --> P["Policy-Agent Mapping"]
        P --> T["Trainer"]
    end
    
    subgraph "Training Process"
        T --> R["Run Training"]
        R --> V["Visualize Results"]
        R --> M["Monitor Progress"]
    end
    
    subgraph "Environment"
        Tag["TagContinuous"]
    end
    
    E --> Tag
```

The tutorial uses the TagContinuous environment with:
- 5 tagger agents
- 100 runner agents
- Multiple parallel environment replicas
- A2C reinforcement learning algorithm
- Separate policies for taggers and runners

Key steps in the process:
1. Create an environment configuration
2. Initialize the `EnvWrapper`
3. Map policies to agent IDs
4. Create a `Trainer` object
5. Run training
6. Visualize trained policy behavior

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:146-158](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-307](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:335-366]()

### Advanced Training Examples

#### Scaling Up Training (Tutorial 6)

Tutorial 6 explains how to maximize training throughput by:

1. Maximizing GPU thread and memory utilization
2. Scaling to multiple GPUs

This tutorial demonstrates:
- Automatic determination of optimal number of environment replicas
- Distributed training with Pytorch's DistributedDataParallel

```mermaid
flowchart TD
    subgraph "Single GPU Scaling"
        BS["Binary Search for Max Env Replicas"]
        BS --> MB["Binary Search for Max Batch Size"]
        MB --> MU["Maximized GPU Utilization"]
    end
    
    subgraph "Multi-GPU Scaling"
        CP["CPU Host Process"]
        CP --> |"Spawns"| W1["GPU Worker 1"]
        CP --> |"Spawns"| W2["GPU Worker 2"]
        CP --> |"Spawns"| WN["GPU Worker N"]
        
        W1 <--> |"Gradient Sync"| W2
        W2 <--> |"Gradient Sync"| WN
        WN <--> |"Gradient Sync"| W1
    end
```

Sources: [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:14-19](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:21-27]()

#### Training with PyTorch Lightning (Tutorial 7)

Tutorial 7 demonstrates how to integrate WarpDrive with PyTorch Lightning for:
- More modular training
- Built-in logging and visualization
- Hardware abstraction
- Simplified distributed training

```mermaid
flowchart TD
    subgraph "WarpDrive Components"
        EW["EnvWrapper"]
        WDM["WarpDriveModule"]
    end
    
    subgraph "PyTorch Lightning"
        Trainer["Lightning Trainer"]
        CB["Callbacks"]
        Logger["TensorBoard Logger"]
    end
    
    EW --> WDM
    WDM --> Trainer
    CB --> Trainer
    Logger --> Trainer
    
    WDM --> |"fetch_episode_states()"| VIS["Visualization"]
```

Key components:
- `WarpDriveModule`: A PyTorch Lightning module that encapsulates WarpDrive functionality
- `CUDACallback`: Manages GPU resources
- `PerfStatsCallback`: Tracks performance metrics

The tutorial uses the same TagContinuous environment as Tutorial 5 but with the PyTorch Lightning integration.

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:37-46](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:86-93](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:184-195](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:212-217]()

## Example Environments

WarpDrive includes several example environments that are used throughout the tutorials:

### Tag Environments

The Tag environments (both continuous and gridworld variants) simulate a game where tagger agents pursue and tag runner agents. These environments demonstrate:
- Multi-agent interactions
- Partial observability
- Continuous/discrete action spaces
- Competitive dynamics

### Classic Control Environments

WarpDrive also provides CUDA implementations of classic control environments:

#### CartPole

```mermaid
flowchart LR
    subgraph "CartPole Environment"
        CS["CartPole State"]
        CA["CartPole Action"]
        CS --> CS
        CA --> CS
    end
    
    subgraph "WarpDrive Integration"
        E["EnvWrapper"]
        E --> CS
        CS --> E
        E --> |"Push to GPU"| G["GPU Data"]
    end
```

Configuration example in `single_cartpole.yaml`:
- `episode_length`: 500
- `num_envs`: 100
- Algorithm: A2C
- Network: Fully connected [32, 32]

Sources: [warp_drive/training/run_configs/single_cartpole.yaml:9-42]()

#### Acrobot

```mermaid
flowchart LR
    subgraph "Acrobot Environment"
        AS["Acrobot State"]
        AA["Acrobot Action"]
        AS --> AS
        AA --> AS
    end
    
    subgraph "WarpDrive Integration"
        E["EnvWrapper"]
        E --> AS
        AS --> E
        E --> |"Push to GPU"| G["GPU Data"]
    end
```

Configuration example in `single_acrobot.yaml`:
- `episode_length`: 500
- `num_envs`: 100
- Algorithm: A2C
- Network: Fully connected [32, 32]

The Acrobot environment is implemented with Numba backend support in `CUDAClassicControlAcrobotEnv` class.

Sources: [example_envs/single_agent/classic_control/acrobot/acrobot.py:14-44](), [example_envs/single_agent/classic_control/acrobot/acrobot.py:50-91](), [warp_drive/training/run_configs/single_acrobot.yaml:9-42]()

## Table of Tutorials

| Tutorial | Title | Backend | Key Components | File |
|----------|-------|---------|----------------|------|
| 1.a | WarpDrive Basics | PyCUDA | DataManager, FunctionManager | [tutorial-1.a-warp_drive_basics.ipynb]() |
| 1.b | WarpDrive Basics | Numba | DataManager, FunctionManager | [tutorial-1.b-warp_drive_basics.ipynb]() |
| 2.a | WarpDrive Sampler | PyCUDA | PyCUDASampler | [tutorial-2.a-warp_drive_sampler.ipynb]() |
| 2.b | WarpDrive Sampler | Numba | NumbaSampler | [tutorial-2.b-warp_drive_sampler.ipynb]() |
| 3 | Reset and Log | PyCUDA | EnvironmentReset, LogController | [tutorial-3-warp_drive_reset_and_log.ipynb]() |
| 4.a | Custom Environments | PyCUDA | Step Function | [tutorial-4.a-create_custom_environments_pycuda.md]() |
| 4.b | Custom Environments | Numba | Step Function | [tutorial-4.b-create_custom_environments_numba.md]() |
| 5 | Training | Both | Trainer, EnvWrapper | [tutorial-5-training_with_warp_drive.ipynb]() |
| 6 | Scaling Up | Both | Multi-GPU, Optimization | [tutorial-6-scaling_up_training_with_warp_drive.md]() |
| 7 | PyTorch Lightning | Both | WarpDriveModule | [tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb]() |

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:559-569](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:420-431]()

## Usage Examples

The following code snippets show basic usage patterns from the examples:

### Creating an Environment Wrapper

```python
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",  # or "numba"
)
```

### Mapping Policies to Agents

```python
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}
```

### Creating and Running a Trainer

```python
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer.train()
```

### Using PyTorch Lightning

```python
wd_module = WarpDriveModule(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
trainer = Trainer(
    accelerator="gpu",
    devices=num_gpus,
    callbacks=[cuda_callback, perf_stats_callback],
    max_epochs=num_epochs,
)
trainer.fit(wd_module)
```

## Related Resources

For more specific information, see:
- [Environment Wrapper](#3) for details on how environments are wrapped for GPU execution
- [CUDA Managers](#4) for information about data and function management on the GPU
- [Training System](#5) for detailed documentation on the training components
- [Example Environments](#7) for a full list of included environments

---

# Page: Basic Training Example

# Basic Training Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/single_agent/classic_control/acrobot/acrobot.py](example_envs/single_agent/classic_control/acrobot/acrobot.py)
- [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py](example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py)
- [tutorials/simple-end-to-end-example.ipynb](tutorials/simple-end-to-end-example.ipynb)
- [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb](tutorials/tutorial-3-warp_drive_reset_and_log.ipynb)
- [tutorials/tutorial-5-training_with_warp_drive.ipynb](tutorials/tutorial-5-training_with_warp_drive.ipynb)
- [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md](tutorials/tutorial-6-scaling_up_training_with_warp_drive.md)
- [warp_drive/training/run_configs/single_acrobot.yaml](warp_drive/training/run_configs/single_acrobot.yaml)
- [warp_drive/training/run_configs/single_cartpole.yaml](warp_drive/training/run_configs/single_cartpole.yaml)

</details>



This document provides a step-by-step guide for running a basic end-to-end training example with WarpDrive. It demonstrates how to configure, initialize, and execute reinforcement learning training on a GPU using WarpDrive's framework components.

For more advanced training examples, including PyTorch Lightning integration, see [Advanced Training Examples](#8.2).

## Overview of the Training Process

The WarpDrive training process follows these key steps:

```mermaid
flowchart TD
    A["1. Define Run Configuration"] --> B["2. Create Environment Wrapper"]
    B --> C["3. Map Policies to Agent IDs"]
    C --> D["4. Create Trainer Object"]
    D --> E["5. Run Training"]
    E --> F["6. Graceful Shutdown"]
```

Sources: [tutorials/simple-end-to-end-example.ipynb:104-115](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:170-172]()

## Step 1: Define Run Configuration

The first step is to create a configuration dictionary that specifies environment parameters, training settings, and policy models.

```mermaid
classDiagram
    class RunConfig {
        name: str
        env: dict
        trainer: dict
        policy: dict
        saving: dict
    }
    
    class EnvConfig {
        num_taggers: int
        num_runners: int
        episode_length: int
        seed: int
        use_full_observation: bool
    }
    
    class TrainerConfig {
        num_envs: int
        train_batch_size: int
        num_episodes: int
    }
    
    class PolicyConfig {
        to_train: bool
        algorithm: str
        gamma: float
        lr: float
        model: dict
    }
    
    class SavingConfig {
        metrics_log_freq: int
        model_params_save_freq: int
        basedir: str
        name: str
        tag: str
    }
    
    RunConfig --> EnvConfig
    RunConfig --> TrainerConfig
    RunConfig --> PolicyConfig
    RunConfig --> SavingConfig
```

Example configuration for the Tag Continuous environment:

```python
run_config = dict(
    name="tag_continuous",
    # Environment settings
    env=dict(
        num_taggers=5,
        num_runners=20,
        episode_length=100,
        seed=1234,
        use_full_observation=False,
        num_other_agents_observed=10,
        tagging_distance=0.02,
    ),
    # Trainer settings
    trainer=dict(
        num_envs=100,  # number of environment replicas
        train_batch_size=10000,  # batch size for training per iteration
        num_episodes=5000,  # total number of episodes to run the training
    ),
    # Policy network settings
    policy=dict(
        runner=dict(
            to_train=True,
            algorithm="A2C",
            gamma=0.98,
            lr=0.005,
            model=dict(
                type="fully_connected", fc_dims=[256, 256], model_ckpt_filepath=""
            ),
        ),
        tagger=dict(
            to_train=True,
            algorithm="A2C",
            gamma=0.98,
            lr=0.002,
            model=dict(
                type="fully_connected", fc_dims=[256, 256], model_ckpt_filepath=""
            ),
        ),
    ),
    # Checkpoint saving setting
    saving=dict(
        metrics_log_freq=10,
        model_params_save_freq=5000,
        basedir="/tmp",
        name="continuous_tag",
        tag="example",
    ),
)
```

Sources: [tutorials/simple-end-to-end-example.ipynb:113-162](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:202-273]()

### Configuration Options

The configuration can be provided as a Python dictionary or loaded from a YAML file. WarpDrive includes default configurations in the `warp_drive/training/run_configs/` directory for various environments:

| Environment Type | Configuration File |
|------------------|-------------------|
| Tag Continuous   | Shown in example above |
| Single CartPole  | `single_cartpole.yaml` |
| Single Acrobot   | `single_acrobot.yaml` |

Sources: [warp_drive/training/run_configs/single_cartpole.yaml:9-42](), [warp_drive/training/run_configs/single_acrobot.yaml:9-42]()

## Step 2: Create Environment Wrapper

The `EnvWrapper` class provides a unified interface for environments running on either CPU or GPU. It initializes the CUDA data and function managers and pushes data to the GPU.

```mermaid
flowchart LR
    subgraph "EnvWrapper Creation"
        A["Environment Object"] --> B["EnvWrapper"]
        C["Number of Environments"] --> B
        D["Environment Backend (pycuda/numba)"] --> B
    end
    
    subgraph "Under the Hood"
        B --> E["Initialize CUDA Data Manager"]
        B --> F["Initialize CUDA Function Manager"]
        E --> G["Push Reserved Data to GPU"]
        F --> H["Load WarpDrive CUDA Kernels"]
    end
```

Example code for creating an environment wrapper:

```python
env_wrapper = EnvWrapper(
    env_obj=TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",  # or "numba"
)
```

Sources: [tutorials/simple-end-to-end-example.ipynb:180-184](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:302-306]()

### The Environment Wrapper Process

When the environment wrapper is created:

1. It initializes the environment object with the specified parameters
2. Creates a CUDA data manager to handle data transfer between CPU and GPU
3. Creates a CUDA function manager to handle CUDA kernels
4. Pushes initial environment data to the GPU
5. Sets up necessary placeholders for observations, actions, rewards, and done flags

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:175-180](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:402-403]()

## Step 3: Map Policies to Agent IDs

Next, specify which policy should be used for each agent in the environment by creating a mapping from policy names to agent IDs.

```mermaid
flowchart LR
    subgraph "Policy-to-Agent Mapping"
        A["Policy Tags"] --> B["Agent IDs"]
        B --> C["Environment Agents"]
    end
    
    A -->|"tagger"| D["Tagger Agent IDs [0, 1, 2, 3, 4]"]
    A -->|"runner"| E["Runner Agent IDs [5, 6, ..., 24]"]
    
    D --> F["Tagger Agents"]
    E --> G["Runner Agents"]
```

Example code for creating the policy-to-agent mapping:

```python
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}
```

For environments with a single shared policy across all agents:

```python
policy_tag_to_agent_id_map = {
    "shared_policy": list(range(env_wrapper.env.num_agents)),
}
```

Sources: [tutorials/simple-end-to-end-example.ipynb:187-190](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:336-339](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:347-362]()

## Step 4: Create Trainer Object

The `Trainer` class handles the training process, including model initialization, rollout generation, and policy updates.

```mermaid
classDiagram
    class Trainer {
        env_wrapper: EnvWrapper
        config: dict
        policy_tag_to_agent_id_map: dict
        train()
        _generate_rollout_batch()
        _update_model_params()
        graceful_close()
        load_model_checkpoint()
    }
    
    class EnvWrapper {
        env: Environment
        num_envs: int
        env_backend: str
        reset_all_envs()
        step_all_envs()
    }
    
    class PolicyModels {
        <<dictionary>>
        policy_tag: PolicyNetwork
    }
    
    Trainer --> EnvWrapper: manages
    Trainer --> PolicyModels: initializes and updates
```

Example code for creating the trainer:

```python
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)
```

Sources: [tutorials/simple-end-to-end-example.ipynb:193-197](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:382-383]()

### Additional Trainer Parameters

The `Trainer` class accepts several optional parameters:

| Parameter | Description |
|-----------|-------------|
| `create_separate_placeholders_for_each_policy` | Whether to use separate observation/action placeholders per policy |
| `obs_dim_corresponding_to_num_agents` | Which dimension in observations corresponds to agents ("first" or "last") |
| `num_devices` | Number of GPU devices for distributed training (default: 1) |
| `device_id` | Device ID for multi-GPU training |
| `results_dir` | Directory for saving results (default: current timestamp) |
| `verbose` | Whether to print training metrics (default: True) |

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:389-396]()

## Step 5: Run Training

Execute training by calling the `train()` method on the trainer object.

```mermaid
sequenceDiagram
    participant User
    participant Trainer
    participant EnvWrapper
    participant PolicyModels
    
    User->>Trainer: train()
    
    loop for num_episodes
        loop for num_environment_steps
            Trainer->>PolicyModels: Evaluate policies
            PolicyModels-->>Trainer: Actions
            Trainer->>EnvWrapper: step_all_envs()
            EnvWrapper-->>Trainer: Observations, rewards, done flags
            Trainer->>EnvWrapper: reset_done_envs()
        end
        
        Trainer->>PolicyModels: Update model parameters
        Trainer->>User: Log metrics
    end
```

Example code for running training:

```python
trainer.train()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:199-200](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:466-467]()

### The Training Process

When `train()` is called:

1. The trainer initializes policy networks based on the configuration
2. For each episode:
   - The trainer generates a rollout batch by stepping through the environments
   - For each environment step:
     - Policy networks evaluate observations to produce action distributions
     - Actions are sampled from the distributions
     - Environments are stepped forward with the actions
     - Done environments are reset
   - Policy networks are updated using the collected experiences
   - Metrics are logged at the specified frequency
   - Model checkpoints are saved at the specified frequency

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:455-456](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:473-474]()

### GPU Acceleration

WarpDrive's key innovation is keeping all data and computation on the GPU during training. This diagram shows how data flows in the system:

```mermaid
flowchart LR
    subgraph "CPU Host"
        Config["Configuration"]
        Results["Training Results"]
    end
    
    subgraph "GPU Device"
        subgraph "Environment Data"
            EnvState["Environment State"]
            ObsData["Observations"]
            ActData["Actions"]
            RewData["Rewards"]
            DoneData["Done Flags"]
        end
        
        subgraph "CUDA Managers"
            DataManager["CUDA Data Manager"]
            FuncManager["CUDA Function Manager"]
            Sampler["CUDA Sampler"]
            Resetter["CUDA Environment Resetter"]
            Logger["CUDA Log Controller"]
        end
        
        subgraph "Model Components"
            Policies["Policy Networks"]
            Loss["RL Algorithm Loss"]
        end
    end
    
    Config --> EnvState
    
    FuncManager --> Sampler
    FuncManager --> Resetter
    FuncManager --> Logger
    
    EnvState --> ObsData
    ObsData --> Policies
    Policies --> ActData
    ActData --> EnvState
    EnvState --> RewData
    EnvState --> DoneData
    
    ObsData & ActData & RewData & DoneData --> Loss
    Loss --> Policies
    
    RewData --> Results
```

Sources: [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:252-264](), [tutorials/tutorial-3-warp_drive_reset_and_log.ipynb:288-333]()

## Step 6: Graceful Shutdown

After training is complete, gracefully close the trainer to clean up resources:

```python
trainer.graceful_close()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:202-203](), [tutorials/tutorial-5-training_with_warp_drive.ipynb:544-546]()

## Complete Example

Here's a complete end-to-end example using the Tag Continuous environment:

```python
# 1. Define run configuration
run_config = dict(
    name="tag_continuous",
    env=dict(
        num_taggers=5,
        num_runners=20,
        episode_length=100,
        seed=1234,
    ),
    trainer=dict(
        num_envs=100,
        train_batch_size=10000,
        num_episodes=5000,
    ),
    policy=dict(
        runner=dict(
            to_train=True,
            algorithm="A2C",
            gamma=0.98,
            lr=0.005,
            model=dict(
                type="fully_connected", fc_dims=[256, 256], model_ckpt_filepath=""
            ),
        ),
        tagger=dict(
            to_train=True,
            algorithm="A2C",
            gamma=0.98,
            lr=0.002,
            model=dict(
                type="fully_connected", fc_dims=[256, 256], model_ckpt_filepath=""
            ),
        ),
    ),
    saving=dict(
        metrics_log_freq=10,
        model_params_save_freq=5000,
        basedir="/tmp",
        name="continuous_tag",
        tag="example",
    ),
)

# 2. Create environment wrapper
env_wrapper = EnvWrapper(
    env_obj=TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
)

# 3. Map policies to agent IDs
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# 4. Create trainer
trainer = Trainer(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
)

# 5. Run training
trainer.train()

# 6. Clean up
trainer.graceful_close()
```

Sources: [tutorials/simple-end-to-end-example.ipynb:113-203]()

## Classic Control Environments

In addition to multi-agent environments like Tag, WarpDrive also supports classic control environments like CartPole and Acrobot. These environments have a single agent and typically use a shared policy.

```mermaid
flowchart TD
    subgraph "Single Agent Environment"
        AcrobotEnv["AcrobotEnv"] --> CUDAEnvironment["CUDAClassicControlAcrobotEnv"]
        CUDAEnvironment --> EnvWrapper["EnvWrapper"]
        EnvWrapper --> Trainer["Trainer"]
    end
    
    subgraph "Environment Functions"
        StepFunction["NumbaClassicControlAcrobotEnvStep"]
        ResetFunction["reset_when_done"]
    end
    
    CUDAEnvironment --> StepFunction
    CUDAEnvironment --> ResetFunction
```

Sources: [example_envs/single_agent/classic_control/acrobot/acrobot.py:14-91](), [example_envs/single_agent/classic_control/acrobot/acrobot_step_numba.py:21-168]()

## Next Steps

This tutorial demonstrated a basic training example with WarpDrive. For more advanced topics, see:

- [Advanced Training Examples](#8.2) - Learn about more advanced training configurations and PyTorch Lightning integration
- [Scaling Up Training](#6.1) - Learn about multi-GPU training and maximizing GPU utilization
- [Custom Environments](#7) - Learn how to create your own environments to use with WarpDrive

Sources: [tutorials/tutorial-5-training_with_warp_drive.ipynb:526-529](), [tutorials/tutorial-6-scaling_up_training_with_warp_drive.md:6-69]()

---

# Page: Advanced Training Examples

# Advanced Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example_envs/rlchemists/README.md](example_envs/rlchemists/README.md)
- [example_envs/rlchemists/en_array/double_grid.ipynb](example_envs/rlchemists/en_array/double_grid.ipynb)
- [example_envs/rlchemists/en_array/en_array.npy](example_envs/rlchemists/en_array/en_array.npy)
- [example_envs/rlchemists/en_array/en_array_2atom_diffusion.npy](example_envs/rlchemists/en_array/en_array_2atom_diffusion.npy)
- [example_envs/rlchemists/en_array/en_array_diffusion.npy](example_envs/rlchemists/en_array/en_array_diffusion.npy)
- [example_envs/rlchemists/en_array/en_array_diffusion_relax.npy](example_envs/rlchemists/en_array/en_array_diffusion_relax.npy)
- [example_envs/rlchemists/en_array/en_array_double_grids.csv](example_envs/rlchemists/en_array/en_array_double_grids.csv)
- [example_envs/rlchemists/en_array/en_array_double_grids.npy](example_envs/rlchemists/en_array/en_array_double_grids.npy)
- [example_envs/rlchemists/en_array/en_array_double_grids_check.npy](example_envs/rlchemists/en_array/en_array_double_grids_check.npy)
- [example_envs/rlchemists/rlutils/common.py](example_envs/rlchemists/rlutils/common.py)
- [example_envs/rlchemists/run_configs/single_agent_one_atom_diffusion2d.yaml](example_envs/rlchemists/run_configs/single_agent_one_atom_diffusion2d.yaml)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb)
- [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py](tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.py)

</details>



## Purpose and Scope

This document details advanced training techniques using the WarpDrive GPU-accelerated Reinforcement Learning framework. While basic training examples (covered in [Basic Training Example](#8.1)) demonstrate the fundamental API and workflow, this page focuses on more sophisticated approaches including:

1. Integration with PyTorch Lightning for improved training workflow
2. Complex scientific applications through the RLChemists environment
3. Specialized configurations for scientific research and multi-agent training

These examples showcase how WarpDrive can be extended and applied to complex, real-world scenarios leveraging its GPU-acceleration capabilities.

## PyTorch Lightning Integration

PyTorch Lightning is a framework that significantly reduces boilerplate code in machine learning projects while improving modularity and training flexibility. When integrated with WarpDrive, it provides a powerful combination for reinforcement learning, offering simplified training loops, built-in logging, performance monitoring, and hardware abstraction.

### Integration Architecture

The following diagram illustrates how WarpDrive components integrate with PyTorch Lightning:

```mermaid
flowchart TD
    subgraph "WarpDrive Components"
        EnvWrapper["EnvWrapper"]
        PolicyMap["policy_tag_to_agent_id_map"]
        RunConfig["run_config"]
    end

    subgraph "PyTorch Lightning Components"
        WDModule["WarpDriveModule"]
        CUDACallback["CUDACallback"]
        PerfCallback["PerfStatsCallback"]
        PLTrainer["Pytorch Lightning Trainer"]
    end

    EnvWrapper --> WDModule
    PolicyMap --> WDModule
    RunConfig --> WDModule
    
    WDModule --> CUDACallback
    WDModule --> PerfCallback
    CUDACallback --> PLTrainer
    PerfCallback --> PLTrainer
    
    PLTrainer -- "fit()" --> Training["Training Process"]
    Training --> Results["Policy Models & Metrics"]
```

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:237-336]()

### Implementation Steps

The integration process involves three main steps:

1. **Environment and Module Setup**:
   - Create an `EnvWrapper` with your environment, specifying the number of parallel environments and backend
   - Define the policy-to-agent mapping
   - Instantiate the `WarpDriveModule` with these components

2. **Callback and Trainer Configuration**:
   - Set up `CUDACallback` for GPU memory management
   - Configure `PerfStatsCallback` for performance monitoring
   - Create a PyTorch Lightning `Trainer` with appropriate settings

3. **Training Execution**:
   - Start training with `trainer.fit(wd_module)`
   - Visualize results and close the module when done

### Code Example: Tag Environment with PyTorch Lightning

The following example demonstrates training a Tag environment (with taggers and runners) using WarpDrive and PyTorch Lightning:

First, create the environment wrapper and WarpDrive module:

```python
# Create environment wrapper with GPU backend
env_wrapper = EnvWrapper(
    TagContinuous(**run_config["env"]),
    num_envs=run_config["trainer"]["num_envs"],
    env_backend="pycuda",
)

# Map policies to agent IDs
policy_tag_to_agent_id_map = {
    "tagger": list(env_wrapper.env.taggers),
    "runner": list(env_wrapper.env.runners),
}

# Create WarpDrive module
wd_module = WarpDriveModule(
    env_wrapper=env_wrapper,
    config=run_config,
    policy_tag_to_agent_id_map=policy_tag_to_agent_id_map,
    verbose=True,
)
```

Next, configure the callbacks and trainer:

```python
# Set up callbacks
cuda_callback = CUDACallback(module=wd_module)
perf_stats_callback = PerfStatsCallback(
    batch_size=wd_module.training_batch_size,
    num_iters=wd_module.num_iters,
    log_freq=log_freq,
)

# Create PyTorch Lightning trainer
trainer = Trainer(
    accelerator="gpu",
    devices=num_gpus,
    callbacks=[cuda_callback, perf_stats_callback],
    max_epochs=num_epochs,
    reload_dataloaders_every_n_epochs=1
)
```

Finally, run the training:

```python
# Start training
trainer.fit(wd_module)

# Visualize results
anim = generate_tag_env_rollout_animation(wd_module, fps=25)
HTML(anim.to_html5_video())

# Clean up
wd_module.graceful_close()
```

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:242-277](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:308-335](), [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:372-407]()

## RLChemists: Scientific Research Application

RLChemists demonstrates the application of WarpDrive to complex scientific problems, specifically studying catalytic reaction mechanisms in chemistry. This example showcases how WarpDrive's GPU acceleration enables high-throughput reinforcement learning with first principles physics.

### Research Application

RLChemists was published in Nature Communications and applies reinforcement learning to investigate chemical processes at the atomic level. The framework leverages energy landscape meshes from Density Functional Theory (DFT) to create realistic simulation environments.

```mermaid
flowchart TD
    subgraph "RLChemists Components"
        DFT["DFT Energy Landscape"]
        EnvConfig["Environment Configuration"]
        Agent["RL Agent"]
    end

    subgraph "Simulation Scenarios"
        OneMesh["Single Atom Diffusion"]
        TwoMesh["Two Atom Interaction"]
    end

    subgraph "WarpDrive Training"
        A2C["A2C Algorithm"]
        PPO["PPO Algorithm"]
        GPU["100 Parallel Environments"]
    end

    DFT --> OneMesh
    DFT --> TwoMesh
    OneMesh --> Agent
    TwoMesh --> Agent
    
    EnvConfig --> Agent
    Agent --> A2C
    Agent --> PPO
    A2C --> GPU
    PPO --> GPU
    
    GPU --> Results["Reaction Mechanisms Insights"]
```

Sources: [example_envs/rlchemists/README.md:1-18]()

### Environment Configuration

The atom diffusion environment is configured with specific parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Initial energy | -193.6023 | Starting energy level |
| Grid dimensions | 20 × 18 × 100 | Simulation space |
| Z-slab constraints | 58-68 | Confined z-range |
| Initial state | [5, 9, 60] | Starting coordinates |
| Final state | [10, 0, 60] | Target coordinates |
| Terminate reward | 10.0 | Reward for reaching target |
| Episode length | 500 | Maximum timesteps |

Sources: [example_envs/rlchemists/run_configs/single_agent_one_atom_diffusion2d.yaml:10-21]()

### Training Configuration

RLChemists leverages WarpDrive's parallel training capabilities with the following setup:

| Parameter | Value | Description |
|-----------|-------|-------------|
| Number of environments | 100 | Parallel simulations |
| Batch size | 50,000 | Training batch size |
| Learning algorithm | A2C | Advantage Actor-Critic |
| Neural network | FC [50, 50] | Two hidden layers |
| Learning rate | 0.001 | Optimizer step size |
| Discount factor | 0.99 | Future reward weighting |

Sources: [example_envs/rlchemists/run_configs/single_agent_one_atom_diffusion2d.yaml:23-45]()

### Energy Landscape Representation

The energy landscapes used in RLChemists are stored as numpy arrays, representing potential energy surfaces derived from DFT calculations. These arrays have shapes corresponding to the grid dimensions and define the energy associated with atom positions.

```mermaid
flowchart TD
    subgraph "Energy Landscape Data Flow"
        DFT["DFT Calculations"]
        NumpyArray["Energy Arrays (.npy)"]
        Loader["Common Energy Loader"]
        Env["Environment"]
    end

    DFT -->|"First Principles"| NumpyArray
    NumpyArray -->|"load_en_array()"| Loader
    Loader -->|"Define potential energy surface"| Env
    Env -->|"Guide agent movements"| Training["Training Process"]
```

Sources: [example_envs/rlchemists/rlutils/common.py:1-14](), [example_envs/rlchemists/en_array/double_grid.ipynb:8-110]()

## Multi-Agent Tag Environment

The Tag environment provides an excellent example of multi-agent reinforcement learning where agents must learn complex behaviors and interactions. This example demonstrates how WarpDrive can efficiently train multiple agent types simultaneously.

### Environment Overview

In the Tag environment:
- Multiple "tagger" agents attempt to catch multiple "runner" agents
- The game takes place on a 2D plane
- Agents control their acceleration and turning
- Runners are eliminated when tagged by taggers
- Runners receive rewards for surviving, taggers for tagging

```mermaid
flowchart TD
    subgraph "Tag Environment"
        Taggers["5 Tagger Agents"]
        Runners["100 Runner Agents"]
        Grid["20×20 Game Grid"]
    end

    subgraph "Agent Actions"
        Accel["Acceleration Actions"]
        Turn["Turn Actions"]
        Movement["Movement Mechanics"]
    end

    subgraph "Reward Structure"
        TagReward["Tag Reward: +10.0"]
        TagPenalty["Tag Penalty: -10.0"]
        SurvivalReward["Survival Reward: +1.0"]
    end

    Taggers -->|"Chase"| Runners
    Runners -->|"Evade"| Taggers
    Grid -->|"Contains"| Taggers
    Grid -->|"Contains"| Runners
    
    Taggers -->|"Control"| Accel
    Taggers -->|"Control"| Turn
    Runners -->|"Control"| Accel
    Runners -->|"Control"| Turn
    
    Accel --> Movement
    Turn --> Movement
    
    Movement -->|"Results in"| TagEvent["Tagging Event"]
    TagEvent -->|"Triggers"| TagReward
    TagEvent -->|"Triggers"| TagPenalty
    Runners -->|"If survive"| SurvivalReward
```

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:87-146]()

### Training Configuration

The Tag environment training is configured with both tagger and runner policies:

| Parameter | Tagger Value | Runner Value | Description |
|-----------|-------------|-------------|-------------|
| Algorithm | A2C | A2C | Advantage Actor-Critic |
| Network | FC [256, 256] | FC [256, 256] | Two hidden layers |
| Learning rate | 0.002 | 0.005 | Optimizer step size |
| Discount factor | 0.98 | 0.98 | Future reward weighting |
| Environments | 50 | 50 | Parallel environments |
| Batch size | 10,000 | 10,000 | Training batch size |

Sources: [tutorials/tutorial-7-training_with_warp_drive_and_pytorch_lightning.ipynb:96-153]()

## Conclusion

These advanced training examples demonstrate the flexibility and power of WarpDrive for complex reinforcement learning tasks. By integrating with PyTorch Lightning, researchers gain access to enhanced training workflows while maintaining WarpDrive's GPU acceleration benefits. The scientific application in RLChemists shows how WarpDrive can be applied to real-world research problems, and the multi-agent Tag example highlights its capabilities for training complex agent interactions.

For implementation details of these examples, refer to the tutorial notebooks and example environments in the WarpDrive repository. The PyTorch Lightning integration tutorial provides a complete walkthrough of setting up and training a multi-agent environment with this enhanced workflow.