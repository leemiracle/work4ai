<!-- source: DeepWiki mcp.deepwiki.com · repo sfujim/TD3 · page 2 Algorithm Implementations · fetched 2026-11-13 -->

# Algorithm Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DDPG.py](DDPG.py)
- [OurDDPG.py](OurDDPG.py)
- [TD3.py](TD3.py)

</details>



This document provides an overview of the three reinforcement learning algorithms implemented in this repository and their relationships. The codebase contains implementations of Twin Delayed Deep Deterministic Policy Gradients (TD3) and two variants of Deep Deterministic Policy Gradients (DDPG) for comparison and research purposes.

For detailed implementation specifics of TD3, see [TD3 Algorithm](#2.1). For information about the DDPG variants, see [DDPG Variants](#2.2). For practical usage and training details, see [Training and Experimentation](#3).

## Algorithm Relationships and Architecture

The repository implements three actor-critic algorithms that share common architectural patterns but differ in their specific enhancements and hyperparameters. All algorithms follow the off-policy reinforcement learning paradigm with experience replay.

### Algorithm Hierarchy

```mermaid
graph TD
    A["DDPG Foundation"] --> B["DDPG.py"]
    A --> C["OurDDPG.py"] 
    A --> D["TD3.py"]
    
    E["Actor-Critic Pattern"] --> A
    F["Experience Replay"] --> A
    G["Target Networks"] --> A
    
    H["Twin Critics"] --> D
    I["Delayed Policy Updates"] --> D
    J["Target Policy Smoothing"] --> D
    
    K["Paper-specific Tuning"] --> C
    L["Baseline Implementation"] --> B
```

Sources: [TD3.py:1-171](), [OurDDPG.py:1-116](), [DDPG.py:1-117]()

## Implementation Comparison

The three algorithms share the same core components but implement different enhancements and use different hyperparameters:

| Component | TD3.py | OurDDPG.py | DDPG.py |
|-----------|--------|------------|---------|
| **Actor Network** | 256-256 hidden layers | 256-256 hidden layers | 400-300 hidden layers |
| **Critic Network** | Twin critics (Q1, Q2) | Single critic | Single critic |
| **Learning Rate** | 3e-4 (both networks) | 3e-4 (both networks) | 1e-4 (actor), default (critic) |
| **Batch Size** | 256 | 256 | 64 |
| **Target Update** | τ = 0.005 | τ = 0.005 | τ = 0.001 |
| **Policy Updates** | Delayed (policy_freq=2) | Every step | Every step |
| **Target Smoothing** | Yes (policy_noise=0.2) | No | No |

Sources: [TD3.py:18-20](), [TD3.py:35-43](), [OurDDPG.py:18-20](), [OurDDPG.py:35-37](), [DDPG.py:19-21](), [DDPG.py:36-38]()

## Network Architectures

### Actor Networks

All three implementations use similar actor network architectures with ReLU activations and tanh output scaling:

```mermaid
graph LR
    A["State Input"] --> B["Linear Layer"]
    B --> C["ReLU"]
    C --> D["Linear Layer"] 
    D --> E["ReLU"]
    E --> F["Linear Layer"]
    F --> G["Tanh + Scaling"]
    G --> H["Action Output"]
    
    I["TD3: 256-256"] --> B
    J["OurDDPG: 256-256"] --> B
    K["DDPG: 400-300"] --> B
```

The `Actor` class in each file implements the `forward` method that processes states through two hidden layers and outputs actions scaled by `max_action`.

Sources: [TD3.py:14-28](), [OurDDPG.py:14-28](), [DDPG.py:15-29]()

### Critic Networks

The critic architectures differ significantly, with TD3 implementing twin critics while the DDPG variants use single critics:

```mermaid
graph TD
    A["State + Action"] --> B{"Implementation"}
    
    B --> C["TD3: Twin Critics"]
    B --> D["OurDDPG: Single Critic"]
    B --> E["DDPG: Single Critic"]
    
    C --> F["Q1 Network: 256-256-1"]
    C --> G["Q2 Network: 256-256-1"]
    
    D --> H["Q Network: 256-256-1"]
    E --> I["Q Network: 400-300-1"]
    
    F --> J["min(Q1, Q2)"]
    G --> J
    H --> K["Q Value"]
    I --> L["Q Value"]
```

The TD3 `Critic` class implements both `forward` (returns Q1, Q2) and `Q1` (returns only Q1) methods, while DDPG variants only implement `forward`.

Sources: [TD3.py:31-66](), [OurDDPG.py:31-43](), [DDPG.py:32-44]()

## Class Structure and Interfaces

All three algorithms implement the same interface pattern for integration with the training pipeline:

### Common Interface Methods

```mermaid
classDiagram
    class AlgorithmInterface {
        +select_action(state)
        +train(replay_buffer, batch_size)
        +save(filename)
        +load(filename)
    }
    
    class TD3 {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
        +int total_it
        +float policy_freq
    }
    
    class DDPG_Our {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
    }
    
    class DDPG_Base {
        +Actor actor
        +Critic critic
        +Actor actor_target
        +Critic critic_target
    }
    
    AlgorithmInterface <|-- TD3
    AlgorithmInterface <|-- DDPG_Our
    AlgorithmInterface <|-- DDPG_Base
```

Sources: [TD3.py:68-171](), [OurDDPG.py:46-116](), [DDPG.py:47-117]()

## Key Algorithmic Differences

### TD3 Enhancements

TD3 implements three key improvements over DDPG:

1. **Twin Critics**: Uses two critic networks and takes the minimum Q-value for target computation [TD3.py:121-123]()
2. **Delayed Policy Updates**: Updates the actor only every `policy_freq` steps [TD3.py:137]()
3. **Target Policy Smoothing**: Adds clipped noise to target actions [TD3.py:112-118]()

### Training Loop Differences

The training methods show the core algorithmic differences:

- **TD3**: Implements delayed policy updates with `self.total_it % self.policy_freq == 0` check
- **OurDDPG/DDPG**: Update both actor and critic every training step
- **TD3**: Uses `torch.min(target_Q1, target_Q2)` for target computation
- **DDPG variants**: Use single critic target values

Sources: [TD3.py:104-153](), [OurDDPG.py:65-97](), [DDPG.py:66-98]()

## Hyperparameter Configuration

Each implementation uses different hyperparameter settings optimized for their respective purposes:

### TD3 Configuration
- Designed for robust performance across environments
- Higher batch size (256) for stable learning
- Policy noise (0.2) and noise clipping (0.5) for exploration
- Delayed updates (policy_freq=2) for stability

### OurDDPG Configuration  
- Re-tuned version used in TD3 paper comparisons
- Same network architecture as TD3 for fair comparison
- Standard DDPG algorithm without TD3 enhancements

### DDPG Configuration
- Baseline implementation with original paper settings
- Larger network architecture (400-300 vs 256-256)
- Lower learning rates and smaller batch size
- Weight decay in critic optimizer

Sources: [TD3.py:69-78](), [OurDDPG.py:47](), [DDPG.py:48-55]()

---

