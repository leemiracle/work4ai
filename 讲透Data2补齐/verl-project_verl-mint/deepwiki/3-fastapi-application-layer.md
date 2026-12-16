<!-- source: DeepWiki mcp.deepwiki.com · repo verl-project/verl-mint · page 3 FastAPI Application Layer · fetched 2026-11-22 -->

# FastAPI Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/verl_mint/app.py](src/verl_mint/app.py)

</details>



The FastAPI Application Layer serves as the primary entry point for the MinT server, acting as a high-level HTTP gateway that exposes the `MintService` logic via a RESTful API. It handles request routing, Pydantic schema validation, asynchronous task management, and in-memory state tracking for sessions and models.

The application is defined in `src/verl-mint/app.py`, where it initializes the core service components and configures the API surface.

### System Architecture Overview

The application layer bridges external HTTP clients with the internal service architecture. It maintains an `InMemoryFutureStore` to handle the transition from synchronous HTTP requests to potentially long-running training and inference tasks.

```mermaid
graph TD
    subgraph "HTTP Client"
        Client["External Client / SDK"]
    end

    subgraph "FastAPI Application Layer (app.py)"
        API["REST API Endpoints"]
        State["app.state (Sessions/Weights)"]
        Store["InMemoryFutureStore"]
    end

    subgraph "Core Service Layer"
        MS["MintService"]
        BR["BackendRouter"]
    end

    Client -- "HTTP Request" --> API
    API -- "Wrap Request" --> Store
    Store -- "Call" --> MS
    MS -- "Route" --> BR
    API -- "Immediate Response (request_id)" --> Client
    Client -- "Poll retrieve_future" --> API
```

**Sources:**
- `src/verl_mint/app.py:84-87` (Imports of `MintService` and `InMemoryFutureStore`)
- `src/verl_mint/app.py:228-232` (FastAPI app initialization and state setup)

### State Management and Service Wrapping

The FastAPI `app` instance holds a persistent `MintService` and an `InMemoryFutureStore` within its `state` object. This allows the application to maintain continuity across stateless HTTP calls.

| Component | Code Entity | Purpose |
| :--- | :--- | :--- |
| **Service Instance** | `app.state.service` | The singleton `MintService` that orchestrates all backends. |
| **Task Store** | `app.state.future_store` | Manages `UntypedAPIFuture` objects for async execution. |
| **Session Tracking** | `app.state.session_index` | Incremental counter for generating unique session IDs. |
| **Sampling Registry** | `app.state.sampling_sessions` | Map of session IDs to active sampling configurations. |

The application uses helper functions to transform internal `MintService` results into API-compatible formats, such as `_fb_metrics` for training statistics and `_generate_details` for inference metadata.

**Sources:**
- `src/verl_mint/app.py:228-238` (State initialization)
- `src/verl_mint/app.py:140-154` (`_generate_details` implementation)
- `src/verl_mint/app.py:199-211` (`_fb_metrics` implementation)

### Request Flow: Code to API Mapping

The following diagram illustrates how specific code entities in `app.py` map to the logical operations of the system when a training request is received.

```mermaid
sequenceDiagram
    participant C as Client
    participant R as Route: /v1/training/forward_backward
    participant F as InMemoryFutureStore
    participant S as MintService
    participant B as Backend (e.g., VerlTrainingBackend)

    C->>R: POST ForwardBackwardRequest
    R->>F: put(service.forward_backward, ...)
    F-->>R: UntypedAPIFuture (request_id)
    R-->>C: 200 OK (ForwardBackwardResponse)
    
    Note over F,B: Asynchronous Execution
    F->>S: training.forward_backward(...)
    S->>B: forward_backward(session, batch)
    B-->>S: TrainOpResult
    S-->>F: Update Future with Result

    C->>R: GET /v1/future/retrieve (request_id)
    R->>F: get(request_id)
    F-->>C: ForwardBackwardOutput
```

**Sources:**
- `src/verl_mint/app.py:448-472` (`forward_backward` endpoint logic)
- `src/verl_mint/app.py:747-759` (`retrieve_future` endpoint logic)
- `src/verl_mint/future_store.py:44-65` (`InMemoryFutureStore.put` logic)

### REST API Endpoints
The application exposes a wide range of endpoints categorized into model lifecycle, training, inference, and rollout management. It supports both modern `/v1/` prefixed routes and legacy path conventions for compatibility.

For a complete reference of all available routes and their expected payloads, see **[REST API Endpoints](#3.1)**.

### Async Future Store and Session State
Because training steps and large-scale rollouts can exceed standard HTTP timeouts, the application employs a "Future" pattern. Every long-running operation returns a `request_id` immediately, while the actual work is executed in the background.

For details on how the `InMemoryFutureStore` manages these tasks and how `app.state` tracks session metadata, see **[Async Future Store and Session State](#3.2)**.

**Sources:**
- `src/verl_mint/app.py:230-230` (Future store initialization)
- `src/verl_mint/future_store.py:15-32` (`UntypedAPIFuture` definition)

---

