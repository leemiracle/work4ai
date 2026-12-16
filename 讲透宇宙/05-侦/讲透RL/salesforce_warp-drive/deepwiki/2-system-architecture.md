<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 2 System Architecture · fetched 2026-11-13 -->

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

