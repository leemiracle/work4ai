<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 9 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/backends/qwen_sft.py](src/verl_mint/backends/qwen_sft.py)
- [src/verl_mint/backends/verl.py](src/verl_mint/backends/verl.py)
- [src/verl_mint/contracts.py](src/verl_mint/contracts.py)
- [src/verl_mint/future_store.py](src/verl_mint/future_store.py)
- [src/verl_mint/model_registry.py](src/verl_mint/model_registry.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)
- [src/verl_mint/schemas.py](src/verl_mint/schemas.py)
- [src/verl_mint/storage.py](src/verl_mint/storage.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and architectural components within `verl-mint`. It serves as a technical reference for engineers onboarding to the project, mapping high-level concepts to their specific implementations in the code.

## Core Architectural Concepts

### MintService
The central orchestration layer that implements the MinT training mental model. It is composed of four specialized sub-services that delegate complex operations to the `BackendRouter`.
*   **Implementation:** `src/verl_mint/service.py` [src/verl_mint/service.py:100-111]()
*   **Components:**
    *   `TrainingService`: Manages model lifecycle and gradient updates.
    *   `InferenceService`: Handles generation and logprob computation.
    *   `RolloutService`: Orchestrates experience collection for RL.
    *   `BackendRegistryService`: Manages the available compute backends.

### BackendRouter
A routing layer that decouples the service logic from specific execution engines (e.g., veRL, Qwen SFT). It maintains the mapping between `session_id` and the concrete `TrainingBackend` or `InferenceBackend` instance.
*   **Implementation:** `src/verl_mint/router.py` [src/verl_mint/router.py:86-90]()
*   **Key Responsibility:** Validating `batch_codec` compatibility and tracking `TrainState` across operations [src/verl_mint/router.py:173-178]().

### Session (Training vs. Rollout)
*   **Training Session:** Represents a model instance being optimized. It tracks `TrainState` (step count, optimizer state) and is tied to a specific `TrainingBackend`.
    *   **Record:** `TrainingSessionRecord` [src/verl_mint/router.py:41-51]()
*   **Rollout Session:** A logical grouping for collecting experience batches. It bridges an `InferenceBackend` (for sampling) and a `TrainingService` (for updates).
    *   **Record:** `RolloutSessionRecord` [src/verl_mint/router.py:54-61]()

---

## Mapping: Natural Language to Code Entities (Service Layer)

The following diagram bridges the high-level concepts of "Training" and "Inference" to the internal service and router entities.

### Service Flow Diagram
```mermaid
graph TD
    subgraph "API Layer (app.py)"
        A["FastAPI Endpoints"]
    end

    subgraph "Service Layer (service.py)"
        B["MintService"]
        C["TrainingService"]
        D["InferenceService"]
        E["RolloutService"]
    end

    subgraph "Routing Layer (router.py)"
        F["BackendRouter"]
        G["BackendRegistry"]
        H["TrainingSessionRecord"]
    end

    A --> B
    B --> C
    B --> D
    B --> E
    C & D & E --> F
    F --> G
    F -- "manages" --> H
```
**Sources:** [src/verl_mint/service.py:100-111](), [src/verl_mint/router.py:86-90](), [src/verl_mint/router.py:41-51]()

---

## Technical Domain Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Batch Codec** | The serialization format for data payloads (e.g., `torch`, `numpy`, `megatron`). Backends validate this to ensure they can parse the incoming tensors. | `src/verl_mint/contracts.py` [src/verl_mint/contracts.py:162-163]() |
| **TrainState** | A frozen record containing the current optimization `step` and any backend-specific `extras`. | `src/verl_mint/contracts.py` [src/verl_mint/contracts.py:114-119]() |
| **Future Store** | An in-memory mechanism (`InMemoryFutureStore`) that allows the FastAPI layer to handle long-running training tasks asynchronously via a `request_id`. | `src/verl_mint/future_store.py` [src/verl_mint/future_store.py:32-37]() |
| **LoRA Config** | Configuration for Low-Rank Adaptation, specifying `rank`, `alpha`, and target modules like `q_proj` or `v_proj`. | `src/verl_mint/schemas.py` [src/verl_mint/schemas.py:55-61]() |
| **DataProto** | The internal data format used by the veRL backend to move batches between Ray actors. | `src/verl_mint/backends/verl.py` [src/verl_mint/backends/verl.py:45-48]() |

---

## Mapping: Backend Implementation Space

This diagram shows how abstract backend interfaces are realized by concrete implementations like the veRL Ray-based runner or the local Qwen SFT runner.

### Backend Implementation Diagram
```mermaid
graph TD
    subgraph "Abstract Base (base.py)"
        Base["Backend"]
        TB["TrainingBackend"]
        IB["InferenceBackend"]
    end

    subgraph "veRL Implementation (verl.py)"
        VTB["VerlTrainingBackend"]
        VIB["VerlInferenceBackend"]
        VPR["VerlPPOJobRunner"]
    end

    subgraph "Qwen SFT Implementation (qwen_sft.py)"
        QTB["QwenSFTTrainingBackend"]
        QIB["QwenTextInferenceBackend"]
        TS["_TrainSession"]
    end

    TB -- "inherits" --> VTB
    TB -- "inherits" --> QTB
    IB -- "inherits" --> VIB
    IB -- "inherits" --> QIB
    VTB -- "uses" --> VPR
    QTB -- "manages" --> TS
```
**Sources:** [src/verl_mint/backends/base.py:5-15](), [src/verl_mint/backends/verl.py:13-30](), [src/verl_mint/backends/qwen_sft.py:191-201](), [src/verl_mint/backends/qwen_sft.py:226-236]()

---

## Storage & Artifacts

### URI Schemes
The `LocalStorageRepo` handles artifact persistence using specific URI prefixes:
*   `mint://`: Resolves relative to the `VERL_MINT_STORAGE_ROOT`.
*   `repo://`: A legacy alias for `mint://`.
*   `file://`: An absolute local filesystem path, validated to ensure it remains within the storage root boundaries.
*   **Implementation:** `src/verl_mint/storage.py` [src/verl_mint/storage.py:89-101]()

### Shared Storage
For multi-node Ray clusters, `verl-mint` requires that checkpoints be stored on a shared filesystem (e.g., NFS, Lustre). This is enforced via `require_shared_storage` and `require_shared_path` checks against the `VERL_MINT_SHARED_STORAGE_ROOTS` environment variable.
*   **Implementation:** `src/verl_mint/storage.py` [src/verl_mint/storage.py:63-76]()

---

## Model Registry Definitions

### ModelConfig
A dataclass defining the compute and parallelism requirements for a model.
*   **Parallelism Fields:** `train_tp` (Tensor Parallel), `train_pp` (Pipeline Parallel), `train_ep` (Expert Parallel for MoE), and `train_cp` (Context Parallel).
*   **Inference Fields:** `inference_tp`, `inference_dp` (Data Parallel).
*   **Implementation:** `src/verl_mint/model_registry.py` [src/verl_mint/model_registry.py:8-31]()

### Overrides
The registry supports runtime overrides via the `VERL_MINT_MODEL_CONFIG_OVERRIDES_JSON` environment variable, allowing users to adjust parallelism without modifying the source code.
*   **Implementation:** `src/verl_mint/model_registry.py` [src/verl_mint/model_registry.py:138-155]()

---
**Sources:**
* `src/verl_mint/service.py`
* `src/verl_mint/router.py`
* `src/verl_mint/contracts.py`
* `src/verl_mint/schemas.py`
* `src/verl_mint/future_store.py`
* `src/verl_mint/storage.py`
* `src/verl_mint/model_registry.py`
* `src/verl_mint/backends/base.py`
* `src/verl_mint/backends/verl.py`
* `src/verl_mint/backends/qwen_sft.py`