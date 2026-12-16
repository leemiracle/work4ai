<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-recipe · page 10 verl-tinker Integration · fetched 2026-11-22 -->

# verl-tinker Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/verl-tinker-tests.yml](.github/workflows/verl-tinker-tests.yml)
- [verl_tinker/README.md](verl_tinker/README.md)
- [verl_tinker/REQUIRED_VERL.txt](verl_tinker/REQUIRED_VERL.txt)
- [verl_tinker/client_examples/pyproject.toml](verl_tinker/client_examples/pyproject.toml)
- [verl_tinker/pyproject.toml](verl_tinker/pyproject.toml)
- [verl_tinker/src/verl_tinker/backends/_loss.py](verl_tinker/src/verl_tinker/backends/_loss.py)
- [verl_tinker/src/verl_tinker/backends/colocated.py](verl_tinker/src/verl_tinker/backends/colocated.py)
- [verl_tinker/src/verl_tinker/tinker_router.py](verl_tinker/src/verl_tinker/tinker_router.py)
- [verl_tinker/tests/test_colocated_backend.py](verl_tinker/tests/test_colocated_backend.py)
- [verl_tinker/tests/test_config_utils.py](verl_tinker/tests/test_config_utils.py)
- [verl_tinker/tests/test_tinker_ops_sample.py](verl_tinker/tests/test_tinker_ops_sample.py)
- [verl_tinker/tests/test_tinker_router.py](verl_tinker/tests/test_tinker_router.py)
- [verl_tinker/uv.lock](verl_tinker/uv.lock)

</details>



`verl-tinker` is a FastAPI and Ray Serve gateway that exposes Tinker-compatible HTTP endpoints backed by distributed verl actors. It allows existing Tinker SDK and Tinker Cookbook code to maintain their high-level experiment loops while delegating heavy-duty SFT, RL, and distillation execution to verl-managed GPU infrastructure [verl_tinker/README.md:22-27]().

The system operates as a translation layer, converting Tinker `Datum` payloads into verl `TensorDict` batches [verl_tinker/README.md:54-56](). It is designed for single-client tenancy, where one server instance manages one global model, optimizer, and sampler state [verl_tinker/README.md:31-33]().

### System Architecture Overview

The integration consists of three primary layers:
1.  **Client:** Vanilla Tinker SDK code running in a lightweight environment [verl_tinker/README.md:51-53]().
2.  **Gateway:** A `TinkerServer` Ray Serve deployment that handles request routing, state tracking, and concurrency control [verl_tinker/src/verl_tinker/tinker_router.py:203-225]().
3.  **Backend:** verl-managed `RayWorkerGroups` for actors, rollout replicas, and reference models [verl_tinker/src/verl_tinker/backends/colocated.py:91-108]().

#### Code Entity Mapping: Request Flow
The following diagram bridges the Tinker API space to the verl execution entities.

**Tinker-to-verl Entity Mapping**
```mermaid
graph TD
    subgraph "Tinker Client Space"
        A["Tinker SDK Client"]
    end

    subgraph "Gateway (verl-tinker)"
        B["TinkerServer (FastAPI/Ray Serve)"]
        C["FifoReadWriteGate"]
        D["ModelResourceManager"]
    end

    subgraph "Backend (verl Actors)"
        E["ColocatedBackend"]
        F["TinkerServerActorRolloutRefWorker"]
        G["vLLM Rollout Replicas"]
    end

    A -- "HTTP POST /api/v1/sample" --> B
    B -- "acquire lock" --> C
    B -- "lookup model_id" --> D
    B -- "dispatch to" --> E
    E -- "Ray RPC" --> F
    F -- "weight sync" --> G
```
Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-225](), [verl_tinker/src/verl_tinker/backends/colocated.py:91-108](), [verl_tinker/README.md:43-59]()

---

### ColocatedBackend and TinkerServer
The `ColocatedBackend` is the core engine that manages FSDP actors and vLLM rollout replicas on the same GPU pool [verl_tinker/src/verl_tinker/backends/colocated.py:15-25](). It uses a `ModelLifecycle` state machine to manage memory, allowing FSDP and vLLM to share GPUs by putting one to "sleep" (offloading to CPU) while the other is "awake" [verl_tinker/src/verl_tinker/backends/colocated.py:129-148]().

Concurrency is managed by the `FifoReadWriteGate`, which allows multiple concurrent sampling operations but treats training operations (like `forward_backward`) as exclusive barriers [verl_tinker/src/verl_tinker/tinker_router.py:107-115]().

For details, see [ColocatedBackend and TinkerServer](#10.1).

### Branching Loss and Training Operations
The `branching_loss` mechanism allows the server to switch between different training objectives (PPO, SFT/Cross-Entropy, or Distillation) at runtime without re-initializing the verl actors [verl_tinker/src/verl_tinker/backends/_loss.py:15-21](). The `tinker_ops` module provides the implementation for standard Tinker operations like `sample`, `forward_backward`, and `optim_step` [verl_tinker/src/verl_tinker/tinker_ops.py:53-78]().

For details, see [Branching Loss and Training Operations](#10.2).

### Teacher Inference and Distillation
For On-Policy Distillation (OPD) workflows, verl-tinker supports dedicated `TeacherInferenceBackend` instances [verl_tinker/src/verl_tinker/tinker_router.py:44-44](). These can be configured to run large MoE models as frozen teachers, with the server managing multi-teacher topologies across multiple nodes [verl_tinker/README.md:117-119]().

For details, see [Teacher Inference and Distillation](#10.3).

### Client Examples and Configuration
The integration is configured via Hydra/YAML files, ranging from `quick_start` actor-only setups to `advance` multi-node configurations for 100B+ parameter models [verl_tinker/README.md:100-119](). A suite of `client_examples` demonstrates how to connect a standard Tinker script to the running server [verl_tinker/README.md:19-19]().

For details, see [Client Examples and Configuration](#10.4).

---

### Key Components and Classes

| Component | Code Entity | Role |
| :--- | :--- | :--- |
| **Gateway** | `TinkerServer` | Ray Serve deployment exposing FastAPI endpoints [verl_tinker/src/verl_tinker/tinker_router.py:203]() |
| **Engine** | `ColocatedBackend` | Manages worker groups and GPU resource sharing [verl_tinker/src/verl_tinker/backends/colocated.py:91]() |
| **Concurrency** | `FifoReadWriteGate` | FIFO gate for concurrent samples vs exclusive training [verl_tinker/src/verl_tinker/tinker_router.py:107]() |
| **Lifecycle** | `ModelLifecycle` | Sleep/Wake state machine for GPU memory management [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]() |
| **Worker** | `TinkerServerActorRolloutRefWorker` | Specialized verl worker for Tinker-compatible ops [verl_tinker/src/verl_tinker/backends/colocated.py:58]() |

**Architecture Class Relationships**
```mermaid
classDiagram
    class TinkerServer {
        -_engine: ColocatedBackend
        -_op_gate: FifoReadWriteGate
        -_model_resource_manager: ModelResourceManager
        +sample()
        +forward_backward()
    }
    class ColocatedBackend {
        -actor_rollout_wg: RayWorkerGroup
        -rollout_replicas: List
        -_lifecycle: ModelLifecycle
        +generate()
        +forward_backward()
    }
    class TinkerServerActorRolloutRefWorker {
        +to_actor()
        +to_ref()
        +prepare_actor_for_weight_sync()
    }
    TinkerServer *-- ColocatedBackend
    ColocatedBackend *-- TinkerServerActorRolloutRefWorker
```
Sources: [verl_tinker/src/verl_tinker/tinker_router.py:203-225](), [verl_tinker/src/verl_tinker/backends/colocated.py:58-91](), [verl_tinker/src/verl_tinker/backends/model_lifecycle.py:38]()

---

