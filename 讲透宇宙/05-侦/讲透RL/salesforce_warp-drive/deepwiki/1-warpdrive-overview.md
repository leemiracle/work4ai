<!-- source: DeepWiki mcp.deepwiki.com · repo salesforce/warp-drive · page 1 WarpDrive Overview · fetched 2026-11-13 -->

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

