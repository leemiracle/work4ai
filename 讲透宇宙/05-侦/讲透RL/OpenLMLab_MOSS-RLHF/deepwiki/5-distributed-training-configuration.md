<!-- source: DeepWiki mcp.deepwiki.com · repo OpenLMLab/MOSS-RLHF · page 5 Distributed Training Configuration · fetched 2026-12-07 -->

# Distributed Training Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [accelerate_config.yaml](accelerate_config.yaml)
- [train_ppo.py](train_ppo.py)
- [utils.py](utils.py)

</details>



This document explains how the MOSS-RLHF system implements distributed training to efficiently train large language models using multiple GPUs and nodes. It covers the DeepSpeed integration, process synchronization mechanisms, and memory optimization techniques used throughout the training pipeline.

For information about the training pipelines themselves, see [Training Pipelines](#3).

## Overview of Distributed Training Architecture

The MOSS-RLHF system leverages the Hugging Face Accelerate library with DeepSpeed integration to enable efficient distributed training. This setup allows the system to scale across multiple GPUs and nodes while optimizing memory usage through techniques like ZeRO (Zero Redundancy Optimizer).

```mermaid
flowchart TD
    subgraph "Distributed Training Components"
        A["setup_accelerator()"] --> B["Accelerator"]
        B --> C["AcceleratorState"]
        C --> D["DeepSpeed Config"]
        B --> E["synchronize_if_distributed()"]
        B --> F["PPOTrainer"]
        D --> G["ZeRO Stage Configuration"]
        D --> H["Gradient Accumulation"]
        D --> I["Mixed Precision (BF16)"]
    end

    subgraph "Process Coordination"
        J["main_process (Rank 0)"] --> K["Worker Processes"]
        J --> L["print_rank_0()"]
        K --> M["Synchronization Barriers"]
        M --> N["get_global_statistics()"]
    end

    B -.-> J
    B -.-> K
```

Sources: [utils.py:10-14](), [train_ppo.py:139-144](), [utils.py:16-18]()

## DeepSpeed Configuration

MOSS-RLHF uses DeepSpeed with Zero Redundancy Optimizer (ZeRO) to optimize memory usage during training. The system is configured through the `accelerate_config.yaml` file, which specifies important settings like ZeRO stage, gradient clipping, and precision.

### Key DeepSpeed Settings

| Setting | Value | Purpose |
|---------|-------|---------|
| zero_stage | 2 | Partitions optimizer states and gradients |
| gradient_clipping | 1.0 | Prevents gradient explosion |
| offload_optimizer_device | none | No CPU offloading for optimizer |
| offload_param_device | none | No CPU offloading for parameters |
| mixed_precision | bf16 | Uses bfloat16 for efficient computation |

These settings are loaded and applied during the training process, with certain parameters like batch size being set programmatically:

```mermaid
flowchart LR
    A["accelerate_config.yaml"] --> B["AcceleratorState"]
    B --> C["deepspeed_plugin"]
    C --> D["deepspeed_config"]
    E["train_ppo.py: main()"] --> F["Set batch size<br>and checkpoint config"]
    D --> F
```

Sources: [accelerate_config.yaml:1-23](), [train_ppo.py:142-144]()

## Accelerator Setup and Process Management

The distributed training environment is initialized using the `setup_accelerator()` function, which creates a global accelerator instance. This instance is used throughout the codebase to manage the distributed processes.

### Process Initialization Flow

```mermaid
sequenceDiagram
    participant M as "Main Script (train_ppo.py)"
    participant A as "Accelerator"
    participant P as "Processes"
    participant D as "DeepSpeed"
    
    M->>A: setup_accelerator()
    A->>A: Initialize with split_batches=True
    M->>P: Set seeds for reproducibility
    M->>D: Configure deepspeed_states
    M->>M: Load models
    M->>A: synchronize_if_distributed()
    A->>P: Wait for all processes
    M->>M: Initialize PPOTrainer with accelerator
    M->>M: Begin training
```

The `setup_accelerator()` function creates a singleton accelerator instance used throughout the codebase:

```python
def setup_accelerator():
    global accelerator
    if accelerator is None:
        accelerator = Accelerator(split_batches=True)
    return accelerator
```

Sources: [utils.py:10-14](), [train_ppo.py:139]()

## Synchronization Mechanisms

MOSS-RLHF implements several synchronization mechanisms to ensure proper coordination between distributed processes.

### Process Synchronization

The `synchronize_if_distributed()` function creates synchronization barriers where all processes must wait for each other before proceeding:

```python
def synchronize_if_distributed():
    if accelerator.use_distributed:
        accelerator.wait_for_everyone()
```

This is especially important before model initialization and after training to ensure all processes have completed their tasks.

### DeepSpeed Stage 3 Synchronization

For DeepSpeed ZeRO-3, which partitions parameters across GPUs, special synchronization is needed during forward passes to avoid deadlocks:

```mermaid
flowchart TD
    subgraph "synchronize_forward_on_stage3"
        A["Check if done"] -->|Yes| B["Set sync = 0"]
        A -->|No| C["Set sync = 1"]
        B --> D["Call fake_forward_fn()"]
        D --> E["Reduce sync value"]
        E --> F["Check if sync > 1e-5"]
        F -->|Yes| D
        C --> G["Reduce sync across processes"]
    end
```

Sources: [utils.py:16-18](), [utils.py:20-32](), [train_ppo.py:181]()

## Statistics Collection in Distributed Setting

Collecting statistics like means and variances across distributed processes requires special handling. MOSS-RLHF implements utility functions to gather and compute these values correctly.

### Global Statistics Collection

```mermaid
flowchart LR
    A["Local Tensor Statistics"] --> B["get_global_statistics()"]
    B --> C["Move to accelerator device"]
    C --> D["Compute sum and count"]
    D --> E["Reduce across processes"]
    E --> F["Calculate global mean"]
    F --> G["Calculate squared differences"]
    G --> H["Reduce squared differences"]
    H --> I["Calculate global variance"]
    I --> J["Return statistics to CPU"]
```

The system also uses a `RunningMoments` class to track statistics over time, which is essential for reward normalization in the PPO training process.

Sources: [utils.py:70-86](), [utils.py:88-125]()

## Memory Optimization Techniques

Beyond ZeRO optimization, MOSS-RLHF employs several memory optimization techniques:

1. **Gradient Checkpointing**: Enabled for both policy and critic models to reduce memory usage at the cost of recomputing some activations during the backward pass.

2. **Mixed Precision Training**: Uses bfloat16 (BF16) to reduce memory requirements and speed up computation.

3. **Reward Whitening**: Implemented in the `whiten()` function, which normalizes rewards across distributed processes, improving training stability.

```mermaid
flowchart TD
    subgraph "Memory Optimization Components"
        A["ZeRO Stage 2"] -->|"Partitions optimizer states"| E["Reduced GPU Memory Usage"]
        B["Gradient Checkpointing"] -->|"Trades compute for memory"| E
        C["BF16 Mixed Precision"] -->|"Reduces tensor sizes"| E
        D["Node-local Checkpointing"] -->|"Optimizes storage"| F["Efficient Checkpointing"]
    end
```

Sources: [train_ppo.py:166-171](), [accelerate_config.yaml:4-8](), [accelerate_config.yaml:18](), [utils.py:128-141]()

## Practical Configuration

To run distributed training with MOSS-RLHF, the `accelerate_config.yaml` must be properly configured. The current configuration specifies:

- 7 processes on a single machine
- DeepSpeed as the distributed backend
- ZeRO stage 2 optimization
- BF16 mixed precision

The main process IP and port are configured for process coordination. When launching training, the Accelerate library uses this configuration to set up the distributed environment.

### Logging in Distributed Environment

The system configures logging to include the process rank, making it easier to trace issues in the distributed setting:

```python
logging.basicConfig(
    format='%(asctime)s - ' + f'Rank: {accelerator.process_index}' + ' - %(levelname)s - %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    level=logging.INFO
)
```

Sources: [accelerate_config.yaml:9-23](), [train_ppo.py:147-151]()

## Integration with PPO Training

The distributed training configuration integrates with the PPO training process through the `PPOTrainer` class, which takes the accelerator as an argument:

```mermaid
flowchart TD
    A["main() function"] --> B["setup_accelerator()"]
    B --> C["Configure DeepSpeed"]
    C --> D["Load Models"]
    D --> E["synchronize_if_distributed()"]
    E --> F["Initialize PPOTrainer"]
    F --> G["Start Training"]
    
    subgraph "PPOTrainer internals"
        H["Batch Distribution"] 
        I["Model Parallelism"]
        J["Gradient Synchronization"]
    end
    
    F --> H
    F --> I
    F --> J
```

The `PPOTrainer` class handles the complexities of distributed training, including:
- Distributing batches across processes
- Synchronizing gradients during updates
- Collecting and normalizing statistics across processes

Sources: [train_ppo.py:182-183]()

---

