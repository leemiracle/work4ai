<!-- source: DeepWiki mcp.deepwiki.com · repo MarcoMeter/episodic-transformer-memory-ppo · page 4 Configuration System · fetched 2026-12-07 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [yaml_parser.py](yaml_parser.py)

</details>



The episodic-transformer-memory-ppo repository utilizes a centralized, YAML-based configuration system to manage the complexities of Transformer-based reinforcement learning. This system allows for fine-grained control over environment wrappers, Transformer-XL architecture variants (including GTrXL), PPO optimization hyperparameters, and dynamic hyperparameter schedules.

The configuration is parsed by the `YamlParser` [yaml_parser.py:3-9]() and serves as the primary input for initializing the `PPOTrainer` and the `ActorCriticModel`.

### Configuration Lifecycle

The configuration process follows a linear path from file loading to component instantiation:

1.  **Loading**: The `YamlParser` uses the `ruamel.yaml` library to load a YAML file into a nested Python dictionary [yaml_parser.py:18-27]().
2.  **Injection**: The resulting dictionary is passed to the `PPOTrainer` during initialization in `train.py`.
3.  **Consumption**: 
    *   The `environment` block is used by `create_env()` in `utils.py` to instantiate parallel workers.
    *   The `transformer` block defines the architecture of the `ActorCriticModel`.
    *   The `ppo` and `schedules` blocks control the optimization loop and learning rate decay.

#### Data Flow Diagram: Configuration to Code Entities

The following diagram illustrates how specific YAML keys map to the initialization of core system components.

**Configuration Mapping**
```mermaid
graph TD
    subgraph "YAML Config File"
        ENV["'environment' block"]
        TRXL["'transformer' block"]
        PPO["'ppo' block"]
        SCHED["'schedules' block"]
    end

    subgraph "Code Entity Space"
        UP["YamlParser.get_config()"]
        AC["ActorCriticModel"]
        TRAINER["PPOTrainer"]
        WORKER["Worker / worker_process"]
        DECAY["polynomial_decay()"]
    end

    ENV -->|type, name| WORKER
    TRXL -->|num_blocks, embed_dim, gtrxl| AC
    PPO -->|gamma, lamda, epochs| TRAINER
    SCHED -->|learning_rate_schedule| DECAY
    UP --> TRAINER
    TRAINER --> AC
    TRAINER --> WORKER
```
Sources: [yaml_parser.py:3-34](), [train.py:1-40]()

---

### Top-Level Config Schema

The configuration is organized into four primary logical blocks. Each block targets a specific subsystem of the training pipeline.

| Block | Responsibility | Key Code Consumers |
| :--- | :--- | :--- |
| `environment` | Defines the task, observation type, and reset parameters. | `utils.create_env`, `Worker` |
| `transformer` | Configures the TrXL/GTrXL memory depth, width, and gating. | `ActorCriticModel`, `Transformer` |
| `ppo` | Sets the optimization constraints and hardware utilization. | `PPOTrainer`, `Buffer` |
| `schedules` | Defines temporal decay for learning rate, entropy, and clipping. | `PPOTrainer`, `polynomial_decay` |

For a full list of all available keys and their default behaviors, see the [Config Schema Reference](#4.1).

Sources: [README.md:99-210](), [yaml_parser.py:29-34]()

---

### Hyperparameter Schedules

A critical feature of the configuration system is the ability to define schedules for sensitive hyperparameters. Instead of static values, the `learning_rate_schedule`, `beta_schedule` (entropy), and `clip_range_schedule` utilize a polynomial decay function.

This allows the agent to start with high exploration (high beta) and a large learning rate, gradually narrowing its focus as training progresses. The schedules are defined with four parameters:
*   `initial`: Starting value.
*   `final`: Target value at the end of the schedule.
*   `power`: Degree of the polynomial (1.0 for linear decay).
*   `max_decay_steps`: The training step at which the `final` value is reached.

For implementation details and examples of linear vs. non-linear decay, see [Hyperparameter Schedules](#4.2).

Sources: [README.md:191-210]()

---

### Component Integration

The configuration system bridges the "Natural Language" requirements of a researcher (e.g., "I want a 4-layer Gated Transformer") to the "Code Entity" requirements of the engine.

**System Integration Diagram**
```mermaid
graph LR
    subgraph "Natural Language Config"
        NC1["'gtrxl: True'"]
        NC2["'n_workers: 16'"]
        NC3["'memory_length: 128'"]
    end

    subgraph "System Code Entities"
        CE1["TransformerBlock.gtrxl_gate"]
        CE2["PPOTrainer.workers"]
        CE3["Buffer.memories"]
    end

    NC1 -.->|Configures| CE1
    NC2 -.->|Instantiates| CE2
    NC3 -.->|Allocates| CE3
```
Sources: [README.md:99-142](), [yaml_parser.py:3-9]()

---

### Child Pages

*   **[Config Schema Reference](#4.1)**: Complete reference for all YAML configuration keys across environment, transformer, PPO, and schedule blocks.
*   **[Hyperparameter Schedules](#4.2)**: Detailed explanation of the `polynomial_decay` function and how schedules are applied per update step.

---

