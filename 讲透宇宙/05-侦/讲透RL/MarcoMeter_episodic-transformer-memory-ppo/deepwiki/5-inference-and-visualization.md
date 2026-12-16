<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 5 Inference and Visualization · fetched 2026-12-07 -->

# Inference and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/assets/mmg_10.png](docs/assets/mmg_10.png)
- [docs/assets/mpg_off.png](docs/assets/mpg_off.png)
- [docs/assets/trxl_architecture.png](docs/assets/trxl_architecture.png)
- [enjoy.py](enjoy.py)

</details>



The inference and visualization pipeline provides the tools necessary to evaluate trained agents, visualize their behavior in real-time, and monitor training progress through quantitative metrics. This system bridges the gap between raw model weights and observable agent intelligence.

## Overview

The primary entry point for inference is `enjoy.py`, a standalone script that reconstructs the agent's architecture from a saved checkpoint and executes an agent-environment loop. This process involves sophisticated memory management to maintain the transformer's episodic context across time steps.

### Key Components
*   **Model Loading**: Deserialization of `.nn` files containing both the `state_dict` and the original training configuration [enjoy.py:47-55]().
*   **Memory Management**: Initialization of sliding window indices and causal masks to support the transformer's temporal reasoning [enjoy.py:9-28]().
*   **Action Sampling**: Multi-discrete action selection where the agent samples from independent policy branches [enjoy.py:79-81]().
*   **Visualization**: Real-time rendering of environments (e.g., MiniGrid, MemoryGym) and performance logging via Tensorboard [enjoy.py:73-74](), [trainer.py:102-104]().

## Inference Pipeline Architecture

The following diagram illustrates the data flow from a pickled model file to a rendered environment step.

### Inference Data Flow
```mermaid
graph TD
    A[".nn Pickle File"] -->|Load| B["state_dict & Config"]
    B --> C["ActorCriticModel"]
    B --> D["init_transformer_memory"]
    
    subgraph "Step Loop"
        E["Environment Observation"] --> F["Model Forward Pass"]
        D -->|memory_indices| F
        D -->|memory_mask| F
        F --> G["Policy Branches"]
        G -->|sample| H["Action"]
        H --> I["env.step()"]
        I -->|new_obs| E
        F -->|new_memory| J["Memory Update"]
        J -->|Update Index t| D
    end
    
    I --> K["env.render()"]
```
**Sources:** [enjoy.py:47-85](), [model.py:15-28]()

## Memory Initialization and Sliding Window

The `init_transformer_memory` function prepares the tensors required for the GTrXL episodic memory. Unlike training, where memories are processed in batches, inference requires managing a growing memory buffer that the agent "slides" over using `memory_indices`.

| Entity | Purpose | Shape |
| :--- | :--- | :--- |
| `memory` | Stores hidden states for all blocks across the episode | `(1, max_steps, num_blocks, embed_dim)` |
| `memory_mask` | Causal mask ensuring attention only looks at the past | `(mem_length, mem_length)` |
| `memory_indices` | Pre-computed indices for the sliding context window | `(max_steps, mem_length)` |

**Sources:** [enjoy.py:9-28](), [enjoy.py:69-72]()

## Visual Documentation

The repository includes visual assets in `docs/assets/` that document the internal architecture and expected environment behaviors.

### System Entity Mapping
The following diagram maps high-level conceptual components to their specific implementation entities in the codebase.

```mermaid
graph LR
    subgraph "Natural Language Concept"
        PI["Policy Inference"]
        EM["Episodic Memory"]
        TM["Training Monitor"]
    end

    subgraph "Code Entity Space"
        PI -->|implemented by| AC["ActorCriticModel (model.py)"]
        EM -->|initialized by| ITM["init_transformer_memory (enjoy.py)"]
        EM -->|processed by| TR["Transformer (transformer.py)"]
        TM -->|managed by| PT["PPOTrainer (trainer.py)"]
        TM -->|outputs to| TB["SummaryWriter (Tensorboard)"]
    end
```
**Sources:** [enjoy.py:9-28](), [model.py:15-28](), [trainer.py:35-50]()

## Child Pages

For detailed technical breakdowns of the inference mechanics and monitoring tools, refer to the following sub-pages:

### [Inference Engine (enjoy.py)](#5.1)
A step-by-step walkthrough of the `enjoy.py` script. Covers CLI arguments via `docopt`, the logic for `memory_indices` concatenation, and the specifics of the `while not done` loop that drives the agent's interaction with the environment.

### [Monitoring and Tensorboard](#5.2)
Documentation on the `PPOTrainer`'s logging capabilities. Details the `_write_training_summary` and `_write_gradient_summary` methods, explaining how reward curves, loss components (policy, value, entropy), and gradient norms are recorded for analysis.

---
**Sources:**
*   [enjoy.py:1-96]()
*   [trainer.py:350-410]()
*   [docs/assets/trxl_architecture.png]()

---

