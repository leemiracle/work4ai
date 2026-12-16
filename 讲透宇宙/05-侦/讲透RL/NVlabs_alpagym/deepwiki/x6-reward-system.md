<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page Reward System · fetched 2026-12-07 -->

# Reward System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml](packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml)
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml](packages/host/src/alpagym_host/conf/reward/metrics.yaml)
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml](packages/host/src/alpagym_host/conf/reward/progress_safety.yaml)

</details>



The reward system in AlpaGym is responsible for evaluating agent performance by processing simulation data and ground-truth trajectories into scalar signals. It operates as a post-processing pipeline within the runtime data plane, executing after an episode completes but before the data is transmitted to the trainer via the transport layer.

## Overview and Configuration

The reward logic is driven by a hierarchical configuration system defined in `RewardConfig` and `RewardTermConfig`. Users select reward structures via Hydra configuration groups, which define a list of "terms" to be summed.

### Configuration Structure
Each reward configuration consists of multiple `RewardTermConfig` objects. These terms specify the type of reward calculation (`kind`), a multiplier (`scale`), and term-specific parameters like metric names.

| Component | Role |
| :--- | :--- |
| `RewardConfig` | A collection of reward terms that defines the total reward for an episode. |
| `RewardTermConfig` | Defines a single component of the reward (e.g., a penalty for collisions). |
| `kind` | The identifier for the reward implementation (e.g., `distance_to_gt`, `metric`). |
| `scale` | A floating-point multiplier applied to the raw value of the term. |

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:1-6]()
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml:1-10]()
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

## Reward Computation Pipeline

The reward computation is orchestrated by a dispatcher that iterates through configured terms and applies them to the episode's state.

### Data Flow Diagram: Reward Calculation
The following diagram illustrates how the `compute_reward` dispatcher transforms simulation outputs into scalar rewards stamped onto the `EpisodeOutput`.

"Reward Pipeline Flow"
```mermaid
graph TD
    subgraph "Episode Execution"
        A["AlpaSim / Simulator"] -->|"SessionRecord"| B["EpisodeRunner"]
    end

    subgraph "Reward System (alpagym_runtime)"
        B -->|"compute_reward()"| C["Reward Dispatcher"]
        D["RewardConfig"] --> C
        
        C --> E["distance_to_gt term"]
        C --> F["metric-based term"]
        
        E --> G["Summation Engine"]
        F --> G
    end

    subgraph "Output & Transport"
        G -->|"stamp reward"| H["EpisodeOutput"]
        H --> I["Transport Layer (NCCL/Disk)"]
    end
```
**Sources:**
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

## Reward Term Implementations

AlpaGym supports several built-in reward terms that can be composed to create complex objective functions.

### 1. Metric-Based Rewards
These terms extract values directly from the metrics reported by the simulator or the environment. Common metrics include `progress`, `collision_any`, and `offroad`.
- **Logic:** The dispatcher looks up the `metric_name` in the episode's metric dictionary and multiplies it by the `scale`.
- **Example:** A `collision_any` term with a scale of `-10.0` applies a heavy penalty if a collision is detected.

### 2. Distance to Ground Truth (`distance_to_gt`)
This term rewards the agent for staying close to a reference trajectory (usually the expert/ground-truth path).
- **Logic:** It calculates the spatial divergence between the agent's actual path and the `gt_trajectory` provided in the simulation session.
- **Example:** A scale of `-0.01` penalizes every meter of deviation from the reference path.

### Configuration Examples

| Config File | Terms Included | Primary Purpose |
| :--- | :--- | :--- |
| `distance_to_gt.yaml` | `distance_to_gt` | Imitation-style tracking reward. |
| `metrics.yaml` | `progress`, `collision_any` | Basic goal-reaching and safety. |
| `progress_safety.yaml` | `progress`, `collision_any`, `offroad`, `distance_to_gt` | Comprehensive multi-objective reward. |

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/distance_to_gt.yaml:3-6]()
- [packages/host/src/alpagym_host/conf/reward/metrics.yaml:3-10]()
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:3-15]()

## System Integration: Reward Stamping

The reward system does not operate in isolation; it is a critical bridge between the `Simulator Layer` and the `Transport Layer`.

### Mapping Natural Language Space to Code Entities
This diagram maps the conceptual reward steps to the specific code structures used during the "stamping" process.

"Reward Stamping Entity Map"
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        N1["Reward Configuration"]
        N2["Reward Calculation"]
        N3["Final Episode Result"]
    end

    subgraph "Code Entity Space"
        C1["RewardConfig / RewardTermConfig"]
        C2["compute_reward()"]
        C3["EpisodeOutput"]
    end

    N1 -.-> C1
    N2 -.-> C2
    N3 -.-> C3

    C1 --> C2
    C2 -->|"writes to"| C3
```

### Process Flow
1. **Trigger:** Once the `StreamingRolloutWorker` detects that an episode has finished (e.g., via `close_session`), it retrieves the final `SessionRecord`.
2. **Dispatch:** The `compute_reward` function is called, passing the `SessionRecord` and the active `RewardConfig`.
3. **Calculation:** Each `kind` of reward term is resolved. For `metric` types, the system queries the simulator's metric map. For `distance_to_gt`, it compares `actual_trajectory` vs `gt_trajectory`.
4. **Stamping:** The resulting scalar (or vector of rewards) is assigned to the `reward` field of the `EpisodeOutput` object.
5. **Transport:** The `EpisodeOutput` is handed over to the `NcclEpisodeWriter` or `DiskEpisodeWriter` for delivery to the training process.

**Sources:**
- [packages/host/src/alpagym_host/conf/reward/progress_safety.yaml:1-15]()

---

