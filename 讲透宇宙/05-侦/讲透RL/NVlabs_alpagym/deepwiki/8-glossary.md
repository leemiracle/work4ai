<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · page 8 Glossary · fetched 2026-12-07 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [docs/ONBOARDING.md](docs/ONBOARDING.md)
- [packages/host/src/alpagym_host/config.py](packages/host/src/alpagym_host/config.py)
- [packages/host/src/alpagym_host/endpoint_registry.py](packages/host/src/alpagym_host/endpoint_registry.py)
- [packages/plugins/src/alpagym_plugins/plugins.py](packages/plugins/src/alpagym_plugins/plugins.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py)
- [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py](packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py)

</details>



This page provides a technical reference for the domain-specific terminology, architectural concepts, and abbreviations used within the AlpaGym codebase.

## Core Concepts & Roles

### Host Control Plane
The `alpagym_host` package manages the lifecycle of a run before and after the heavy ML workload. It handles Hydra configuration, AlpaSim simulator bring-up, and Slurm job submission.
*   **File Pointer:** [packages/host/src/alpagym_host/config.py:1-12]()
*   **Key Class:** `RunConfig` (The root Hydra configuration object).

### Runtime Data Plane
The `alpagym_runtime` package contains the performance-critical loops that run on GPUs. This includes the gRPC server for AlpaSim, the inference engine, and the Cosmos-RL adapters.
*   **File Pointer:** [README.md:79-84]()

### AlpaSim
The external simulator providing the physics, rendering, and traffic simulation for autonomous driving. AlpaGym communicates with it via gRPC.
*   **File Pointer:** [README.md:8-9]()

### Cosmos-RL
The orchestration framework (external) used by AlpaGym to manage distributed rollout workers and trainers. AlpaGym provides "Adapters" to wire its internal logic into Cosmos-RL.
*   **File Pointer:** [README.md:10-13]()

---

## Technical Terms & Abbreviations

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Artifacts** | Files persisted during a run (episodes, metrics, logs, model exports). | [packages/host/src/alpagym_host/config.py:16-29]() |
| **BT-Flatten** | A process in the trainer where Batch (B) and Time (T) dimensions are collapsed for optimization. | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:27-45]() |
| **CFM SDE** | Continuous Flow Matching Stochastic Differential Equation; the generative approach used by Alpamayo models. | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:68-71]() |
| **Egodriver** | The gRPC service in AlpaGym that receives observations from AlpaSim and returns trajectories. | [packages/host/src/alpagym_host/endpoint_registry.py:69-74]() |
| **Last Component** | A configuration knob determining the final token in a prompt (e.g., `traj_future` or `cot`). | [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:48-55]() |
| **NuRec** | The dataset format used by AlpaSim for recorded driving scenes. | [docs/ONBOARDING.md:27-29]() |
| **TCPStore** | The NCCL/Torch distributed control plane used for rendezvous between workers. | [packages/host/src/alpagym_host/endpoint_registry.py:54-56]() |
| **Wizard** | The AlpaSim launcher utility that manages simulator containers and endpoints. | [README.md:99-99]() |

---

## System Entities to Code Mapping

The following diagrams bridge the gap between high-level system concepts and the specific Python classes and registry mechanisms that implement them.

### Policy and Inference Architecture
This diagram shows how a `PolicyBundle` is resolved and transformed into a running `InferenceModel` within the runtime.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Driving Policy"]
        B["Model Weights"]
        C["Sampling Logic"]
    end

    subgraph "Code Entity Space"
        D["PluginRegistry('alpagym.policy_bundles')"]
        E["PolicyBundle (Protocol)"]
        F["AlpamayoR1InferenceModel"]
        G["SamplingParamsConfig"]
    end

    A --> D
    D -- "loads" --> E
    E -- "builds" --> F
    B -- "path in" --> G
    C -- "defined by" --> G
    G -- "passed to" --> F
```
**Sources:** [packages/plugins/src/alpagym_plugins/plugins.py:19-25](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/bundle.py:139-150](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:30-38]()

### Network & Topology Discovery
This diagram illustrates how disparate processes (Host, AlpaSim, and Runtime) find each other using the `FileTopologyRegistry`.

```mermaid
graph LR
    subgraph "External Systems"
        AS["AlpaSim Runtime"]
    end

    subgraph "Host Control Plane"
        HCLI["alpagym_host.cli"]
        FTR["FileTopologyRegistry"]
    end

    subgraph "Runtime Data Plane"
        ED["EgodriverService"]
        RW["Rollout Worker"]
    end

    HCLI -- "publishes" --> FTR
    AS -- "registers at" --> FTR
    FTR -- "publish_alpasim_runtime()" --> AS
    ED -- "publish_driver()" --> FTR
    RW -- "read_nccl_master()" --> FTR
    RW -- "acquire_alpasim_runtime()" --> FTR
```
**Sources:** [packages/host/src/alpagym_host/endpoint_registry.py:50-56](), [packages/host/src/alpagym_host/endpoint_registry.py:62-68](), [packages/host/src/alpagym_host/endpoint_registry.py:149-155]()

---

## Configuration & Performance Terminology

### Performance Instrumentation
The performance system uses specific "knobs" defined in the `PerfConfig` class.
*   **`sample_every_n`**: Frequency of metric collection.
*   **`flush_interval_s`**: Time between writing metrics to disk.
*   **`max_samples_per_series`**: Memory limit for in-flight metrics.
*   **File Pointer:** [packages/host/src/alpagym_host/config.py:33-50]()

### Inference & Sampling
*   **`TrajectorySelectorKind`**: Strategy for picking one trajectory from a batch (e.g., `identity`, `closest_to_previous`). [packages/host/src/alpagym_host/config.py:119-125]()
*   **`force_determinism`**: When true, forces row-by-row execution with specific seeds to ensure reproducible outputs. [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:108-118]()
*   **`retry_on_nonfinite`**: A safety mechanism for VLMs that intermittently produce NaN values. [packages/host/src/alpagym_host/config.py:112-116]()

**Sources:** [packages/host/src/alpagym_host/config.py:33-125](), [packages/policies/alpamayo_r1/src/alpagym_alpamayo_r1/inference_model.py:108-118]()