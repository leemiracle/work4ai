<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-SpeCo · page 2 Core Architecture · fetched 2026-11-22 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tests/integration/test_lossless_sd_guard.py](tests/integration/test_lossless_sd_guard.py)
- [tests/integration/test_sglang_last_layer_norm_guard.py](tests/integration/test_sglang_last_layer_norm_guard.py)
- [verl_speco/config/speco_base.yaml](verl_speco/config/speco_base.yaml)
- [verl_speco/integration/task_runner.py](verl_speco/integration/task_runner.py)
- [verl_speco/trainer/speco_ray_trainer.py](verl_speco/trainer/speco_ray_trainer.py)

</details>



`verl-SpeCo` is designed as a lightweight overlay on top of the [verl](https://github.com/verl-project/verl) framework. It introduces a **triangular data-flow** pattern that enables online training of speculative decoding drafters concurrently with Reinforcement Learning (RL) training loops [verl_speco/config/speco_base.yaml:20-22]().

The system utilizes an "overlay" approach, meaning it keeps the upstream `verl` code as an import-only dependency and injects speculative logic via specialized Ray workers and class mixins [verl_speco/integration/task_runner.py:148-154]().

### Triangular Data Flow

The architecture revolves around three primary engine types interacting in a cycle:

1.  **Rollout Engine**: Generates responses using speculative decoding (vLLM or SGLang). It captures hidden states during generation to serve as training data for the drafter [verl_speco/trainer/speco_ray_trainer.py:65-74]().
2.  **Actor Engine**: Computes log-probabilities and performs PPO updates. It can also capture hidden states during the "old-logprob" computation phase [verl_speco/trainer/speco_ray_trainer.py:39-54]().
3.  **Drafter Trainer**: A dedicated worker group (`SpecoWorker`) that consumes captured hidden states to optimize the speculative drafter model, subsequently publishing updated weights back to the Rollout Engine [verl_speco/trainer/speco_ray_trainer.py:76-77]().

#### System Entity Mapping
The following diagram maps high-level architectural components to their corresponding classes and implementation files.

verl-SpeCo Component Mapping
```mermaid
graph TD
    subgraph Orchestration ["Orchestration Layer"]
        Runner["SpecoTaskRunner"]
        Trainer["SpecoRayPPOTrainer"]
    end

    subgraph Workers ["Worker Engines"]
        Rollout["Rollout Engine<br/>(vLLM/SGLang)"]
        Actor["Actor Engine<br/>(FSDP/Megatron)"]
        Drafter["SpecoWorker<br/>(Drafter Trainer)"]
    end

    subgraph Logic ["Logic & Integration"]
        Publish["DraftWeightPublishMixin"]
        Backends["Trainer Backends<br/>(Eagle3/DFlash/DSpark)"]
    end

    Runner["SpecoTaskRunner"] -->|instantiates| Trainer["SpecoRayPPOTrainer"]
    Trainer["SpecoRayPPOTrainer"] -->|manages| Rollout
    Trainer["SpecoRayPPOTrainer"] -->|manages| Actor
    Trainer["SpecoRayPPOTrainer"] -->|manages| Drafter["SpecoWorker"]
    
    Rollout -.->|uses| Publish["DraftWeightPublishMixin"]
    Drafter["SpecoWorker"] -->|uses| Backends
```
**Sources:** [verl_speco/trainer/speco_ray_trainer.py:22-77](), [verl_speco/integration/task_runner.py:148-185]()

---

### Major Subsystems

#### 2.1 SpecoTaskRunner and SpecoRayPPOTrainer
The `SpecoTaskRunner` serves as the entry point, extending the standard `verl` `TaskRunner` to inject `SpecoWorker` instances and wrap rollout workers with weight-publishing capabilities [verl_speco/integration/task_runner.py:148-185](). The `SpecoRayPPOTrainer` manages the execution state machine, ensuring that drafter training occurs at the correct intervals within the RL loop [verl_speco/trainer/speco_ray_trainer.py:30-37]().

For details, see [SpecoTaskRunner and SpecoRayPPOTrainer](#2.1).

#### 2.2 SpecoWorker: Distributed Drafter Training
The `SpecoWorker` is a Ray actor responsible for the drafter's training lifecycle. It handles distributed data layout across device meshes and executes the specific training logic defined in the algorithm backends (e.g., EAGLE3 or DFLASH) [verl_speco/trainer/speco_ray_trainer.py:76-77](). It bridges the gap between raw rollout features and optimized drafter weights.

For details, see [SpecoWorker: Distributed Drafter Training](#2.2).

#### 2.3 Drafter Weight Publishing and Rollout Synchronization
To enable "hot-updates" of the drafter without restarting the rollout engine, `verl-SpeCo` uses weight publishing mixins. This subsystem manages the transfer of weights from the `SpecoWorker` to the Rollout Engines (vLLM/SGLang) via IPC or shared memory, ensuring the speculative model stays synchronized with the latest training progress [verl_speco/config/speco_base.yaml:72-80]().

For details, see [Drafter Weight Publishing and Rollout Synchronization](#2.3).

---

### Data Interaction Diagram
This diagram illustrates the flow of data between the code entities during a single RL training step.

Entity Interaction and Data Flow
```mermaid
sequenceDiagram
    participant R as "Rollout Engine (vLLM/SGLang)"
    participant A as "Actor Engine (FSDP)"
    participant D as "SpecoWorker (Drafter Trainer)"
    
    Note over R,D: Start RL Step
    R->>A: "Rollout Output (DataProto + Hidden States)"
    A->>D: "Drafter Samples (via collect_rollout_features)"
    Note over D: "train_drafter()"
    D->>R: "Updated Weights (via DraftWeightPublishMixin)"
    Note over R,D: End RL Step
```
**Sources:** [verl_speco/trainer/speco_ray_trainer.py:28-38](), [verl_speco/config/speco_base.yaml:49-72]()

---

