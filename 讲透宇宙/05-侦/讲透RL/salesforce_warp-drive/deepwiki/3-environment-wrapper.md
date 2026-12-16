<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 3 Environment Wrapper · fetched 2026-11-13 -->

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

