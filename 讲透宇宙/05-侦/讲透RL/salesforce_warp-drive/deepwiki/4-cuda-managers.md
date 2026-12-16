<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 4 CUDA Managers · fetched 2026-11-13 -->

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

