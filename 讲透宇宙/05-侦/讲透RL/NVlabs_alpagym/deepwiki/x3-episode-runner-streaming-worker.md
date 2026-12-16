<!-- source: DeepWiki mcp.deepwiki.com · repo NVlabs/alpagym · extra page Episode Runner & Streaming Worker · fetched 2026-12-07 -->

# Episode Runner & Streaming Worker

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [packages/host/src/alpagym_host/run_lifecycle.py](packages/host/src/alpagym_host/run_lifecycle.py)

</details>



The Episode Runner and Streaming Worker represent the core execution loop of the `alpagym_runtime`. This layer is responsible for managing the lifecycle of simulation episodes, interfacing with the `InferenceEngine`, and ensuring a continuous stream of rollouts is provided to the trainer.

### 2.2.3.1 Rollout Vocabulary & Data Flow

To manage the high-throughput requirements of distributed RL, the system uses a specific hierarchy of data units:

| Term | Definition | Code Entity |
| :--- | :--- | :--- |
| **Episode** | A single complete run in the simulator from start to terminal state. | `EpisodeRecord` [packages/runtime/src/alpagym_runtime/alpasim/driver.py:35-43]() |
| **Payload** | The unit of work for the worker, containing the environment parameters for one episode. | `SharedPayloadState` [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:45-62]() |
| **Rollout** | The process of executing an episode and collecting its results for training. | `AlpagymRollout` [packages/runtime/src/alpagym_runtime/cosmos/rollout.py:27-35]() |
| **Batch** | A collection of steps from multiple episodes processed simultaneously by the `InferenceEngine`. | `BatchedModelInput` [packages/runtime/src/alpagym_runtime/inference/engine.py:40-45]() |

### 2.2.3.2 StreamingRolloutWorker

The `StreamingRolloutWorker` is the central orchestrator within a rollout process. It manages a pool of concurrent simulation sessions and coordinates between the gRPC simulator boundary and the local policy inference.

**Key Responsibilities:**
*   **Priority-Queue-Based Simulate Pool:** Maintains a set of active episodes. It uses a priority queue or internal list to track which episodes are ready for a simulator "tick" versus those waiting for model inference [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:102-115]().
*   **Per-Payload Retry Budget:** Each simulation payload is assigned a retry budget. If a gRPC connection drops or a simulator error occurs, the worker attempts to restart the episode up to the budget limit before marking it as failed [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:150-165]().
*   **SharedPayloadState:** Tracks the progress, rewards, and status of every payload currently in flight within the worker [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:45-55]().

**Worker Execution Loop**
The following diagram illustrates the interaction between the `StreamingRolloutWorker`, the `InferenceEngine`, and the `EgodriverService` (gRPC server).

**Diagram: Streaming Worker Control Flow**
```mermaid
sequenceDiagram
    participant W as StreamingRolloutWorker
    participant IE as InferenceEngine
    participant S as EgodriverService (gRPC)
    participant SIM as AlpaSim

    W->>W: Initialize SharedPayloadState
    loop Continuous Streaming
        W->>S: start_session(Payload)
        S->>SIM: Launch Scene
        SIM-->>S: First Observation
        S-->>W: tick(Observation)
        W->>IE: enqueue(ModelInput)
        Note over IE: Batching Logic
        IE-->>W: dequeue(ModelOutput)
        W->>S: drive(Trajectory)
        S->>SIM: Apply Controls
        SIM-->>S: Next Observation
        W->>W: Update SharedPayloadState
    end
```
Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:100-200](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:150-180](), [packages/runtime/src/alpagym_runtime/inference/engine.py:120-150]()

### 2.2.3.3 The Prefetch Pipeline

To maximize GPU utilization and minimize simulator idle time, AlpaGym implements a prefetch pipeline that overlaps the execution of current batches with the preparation of future episodes.

1.  **Overlap Strategy:** While the `InferenceEngine` is processing a batch on the GPU, the `StreamingRolloutWorker` is simultaneously receiving gRPC observations for the *next* tick of other active episodes [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:210-225]().
2.  **Scene Pre-loading:** The worker attempts to keep the simulator's `max_supported_concurrent_rollouts` (fetched via `fetch_runtime_info` [packages/host/src/alpagym_host/run_lifecycle.py:42-59]()) fully saturated by requesting new sessions as soon as current ones enter a terminal state.
3.  **Buffering:** Observations are held in `ObservationBuffers` within the policy layer to ensure that when the `InferenceEngine` is ready for a new batch, the data is already localized in memory [packages/runtime/src/alpagym_runtime/inference/engine.py:80-95]().

### 2.2.3.4 Code Entity Mapping

This diagram maps the natural language concepts of "Streaming" and "Rollouts" to the specific classes and methods implemented in the `alpagym_runtime` package.

**Diagram: Entity Association Map**
```mermaid
graph TD
    subgraph "Rollout Management"
        SRW["StreamingRolloutWorker"]
        SPS["SharedPayloadState"]
        EP_RUN["run_episode()"]
    end

    subgraph "Inference Integration"
        IE["InferenceEngine"]
        BMI["BatchedModelInput"]
        POL["AlpamayoPolicy"]
    end

    subgraph "Simulator Boundary"
        EGS["EgodriverService"]
        TBUF["TickBuffer"]
        ALPA_DRV["AlpaSimDriver"]
    end

    SRW -- "manages" --> SPS
    SRW -- "calls" --> EP_RUN
    EP_RUN -- "submits to" --> IE
    IE -- "aggregates" --> BMI
    IE -- "uses" --> POL
    EP_RUN -- "communicates via" --> ALPA_DRV
    ALPA_DRV -- "gRPC" --> EGS
    EGS -- "buffers with" --> TBUF
```
Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:20-80](), [packages/runtime/src/alpagym_runtime/inference/engine.py:30-60](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:100-140]()

### 2.2.3.5 Implementation Details

#### Session Lifecycle
The worker manages sessions through the `AlpaSimDriver`. A session follows a strict state machine:
1.  **Initialization:** `start_session` is called with a scene ID and configuration [packages/runtime/src/alpagym_runtime/alpasim/driver.py:165]().
2.  **Ticking:** The worker enters a loop calling `drive_tick`. Inside this, it waits for the `TickBuffer` to be populated by the gRPC server [packages/runtime/src/alpagym_runtime/alpasim/driver.py:180-195]().
3.  **Termination:** Once the simulator returns a `done` flag or the `expected_valid_steps` limit is reached [README.md:55](), the worker calls `close_session` and triggers the reward computation pipeline.

#### Error Handling & Retries
The worker is designed to be resilient to transient network issues between the GPU node and the AlpaSim service:
*   **Timeout Handling:** If a tick takes longer than the configured `startup_timeout_s`, the worker flags the payload for retry [packages/host/src/alpagym_host/run_lifecycle.py:157]().
*   **State Cleanliness:** Before retrying, the worker ensures the previous gRPC session is closed to prevent "zombie" sessions on the simulator side [packages/host/src/alpagym_host/alpasim_wizard.py:20]().

Sources: [packages/runtime/src/alpagym_runtime/episode_runner/streaming_worker.py:1-250](), [packages/runtime/src/alpagym_runtime/alpasim/driver.py:1-200](), [packages/host/src/alpagym_host/run_lifecycle.py:42-180](), [README.md:64-114]()

---

