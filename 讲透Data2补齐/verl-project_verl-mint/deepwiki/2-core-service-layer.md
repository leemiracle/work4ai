<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 2 Core Service Layer · fetched 2026-11-22 -->

# Core Service Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/__init__.py](src/verl_mint/__init__.py)
- [src/verl_mint/router.py](src/verl_mint/router.py)
- [src/verl_mint/service.py](src/verl_mint/service.py)

</details>



The **Core Service Layer** constitutes the internal business logic of the verl-mint system. It sits between the [FastAPI Application Layer](#3) and the [Backend Implementations](#4), providing a structured API for model lifecycle management, training operations, and inference. This layer is responsible for session management, URI resolution for checkpoints, and routing requests to the appropriate hardware backends.

### Service Architecture Overview

The architecture is centered around the `MintService`, which acts as a facade for four specialized sub-services. These sub-services interact with the `BackendRouter` to dispatch work to registered backends.

#### Service Orchestration
The following diagram illustrates how the core services interact with the router and backends.

**Service-to-Backend Mapping**
```mermaid
graph TD
    subgraph "Service Layer"
        MS["MintService"]
        TS["TrainingService"]
        IS["InferenceService"]
        RS["RolloutService"]
        BRS["BackendRegistryService"]
    end

    subgraph "Routing Layer"
        BR["BackendRouter"]
        REG["BackendRegistry"]
    end

    subgraph "Backends"
        TB["TrainingBackend"]
        IB["InferenceBackend"]
    end

    MS --> TS
    MS --> IS
    MS --> RS
    MS --> BRS

    TS & IS & RS & BRS --> BR
    BR --> REG
    BR -- "dispatch" --> TB
    BR -- "dispatch" --> IB
```
Sources: [src/verl_mint/service.py:31-40](), [src/verl_mint/service.py:42-55](), [src/verl_mint/service.py:58-61](), [src/verl_mint/service.py:1222-1225](), [src/verl_mint/router.py:86-90]()

---

### MintService and Sub-Services

The `MintService` is the primary entry point for the application layer [src/verl_mint/service.py:1222-1241](). It decomposes functionality into four specialized components:

*   **`TrainingService`**: Manages the model lifecycle, including creation from URIs, weight loading/saving, and execution of training operations like `forward_backward` and `train_step` [src/verl_mint/service.py:58-257]().
*   **`InferenceService`**: Provides a high-level interface for text generation using registered inference backends [src/verl_mint/service.py:42-55]().
*   **`RolloutService`**: Orchestrates RL experience collection by bridging an `InferenceBackend` (for sampling) with a `TrainingBackend` (for state tracking) [src/verl_mint/service.py:270-324]().
*   **`BackendRegistryService`**: Handles the registration and discovery of backend implementations [src/verl_mint/service.py:31-40]().

For detailed implementation details of these services, see [MintService and Sub-Services](#2.1).

---

### BackendRouter and Session Management

The `BackendRouter` is the central coordinator that maintains the mapping between virtual session IDs and physical backend instances. It manages two types of session records:
1.  **`TrainingSessionRecord`**: Tracks the active `TrainingBackend`, the current `TrainState`, and the `batch_codec` used for validation [src/verl_mint/router.py:41-51]().
2.  **`RolloutSessionRecord`**: Links an inference backend and a training session for coordinated RL rollouts [src/verl_mint/router.py:54-61]().

The router ensures that operations are only performed on backends that support the required `BackendKind` (e.g., preventing a training call to an inference-only backend) [src/verl_mint/router.py:102-107]().

For details on session lifecycles and error handling, see [BackendRouter and Session Management](#2.2).

---

### Data Contracts and Schemas

Communication between the service layer and backends is strictly governed by frozen dataclasses defined in `contracts.py`. This ensures type safety and consistency across different backend implementations (e.g., Qwen vs. veRL).

**Core Entity Relationships**
```mermaid
classDiagram
    class SessionSpec {
        +str session_id
        +str backend_id
        +str batch_codec
    }
    class TrainOpRequest {
        +TrainOp op
        +str batch_codec
        +Any batch_payload
    }
    class TrainingSessionView {
        +str session_id
        +TrainState state
        +str status
    }
    class GenerateRequest {
        +str prompt
        +dict sampling
    }

    SessionSpec --|> TrainingSessionView : "creates"
    TrainOpRequest --|> TrainOpResult : "produces"
    GenerateRequest --|> GenerateResult : "produces"
```

The service layer also handles the conversion of external Pydantic models (from `schemas.py`) into these internal contracts.

For a full reference of the data structures, see [Data Contracts and Schemas](#2.3).

Sources: [src/verl_mint/contracts.py:1-25](), [src/verl_mint/router.py:109-127](), [src/verl_mint/service.py:193-208]()

---

