<!-- source: DeepWiki mcp.deepwiki.com · repo ray-project/ray · page 6 Ray Train · fetched 2026-11-13 -->

# Ray Train

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [python/ray/air/config.py](python/ray/air/config.py)
- [python/ray/train/__init__.py](python/ray/train/__init__.py)
- [python/ray/train/_checkpoint.py](python/ray/train/_checkpoint.py)
- [python/ray/train/_internal/data_config.py](python/ray/train/_internal/data_config.py)
- [python/ray/train/_internal/session.py](python/ray/train/_internal/session.py)
- [python/ray/train/context.py](python/ray/train/context.py)
- [python/ray/train/v2/_internal/execution/checkpoint/checkpoint_manager.py](python/ray/train/v2/_internal/execution/checkpoint/checkpoint_manager.py)
- [python/ray/train/v2/_internal/execution/checkpoint/validation_manager.py](python/ray/train/v2/_internal/execution/checkpoint/validation_manager.py)
- [python/ray/train/v2/_internal/execution/collective_impl.py](python/ray/train/v2/_internal/execution/collective_impl.py)
- [python/ray/train/v2/_internal/execution/context.py](python/ray/train/v2/_internal/execution/context.py)
- [python/ray/train/v2/_internal/execution/train_fn_utils.py](python/ray/train/v2/_internal/execution/train_fn_utils.py)
- [python/ray/train/v2/_internal/execution/worker_group/worker.py](python/ray/train/v2/_internal/execution/worker_group/worker.py)
- [python/ray/train/v2/api/config.py](python/ray/train/v2/api/config.py)
- [python/ray/train/v2/api/context.py](python/ray/train/v2/api/context.py)
- [python/ray/train/v2/api/data_parallel_trainer.py](python/ray/train/v2/api/data_parallel_trainer.py)
- [python/ray/train/v2/api/report_config.py](python/ray/train/v2/api/report_config.py)
- [python/ray/train/v2/api/train_fn_utils.py](python/ray/train/v2/api/train_fn_utils.py)
- [python/ray/train/v2/api/validation_config.py](python/ray/train/v2/api/validation_config.py)
- [python/ray/train/v2/tests/test_async_checkpointing_validation.py](python/ray/train/v2/tests/test_async_checkpointing_validation.py)
- [python/ray/train/v2/tests/test_checkpoint_manager.py](python/ray/train/v2/tests/test_checkpoint_manager.py)
- [python/ray/train/v2/tests/test_data_parallel_trainer.py](python/ray/train/v2/tests/test_data_parallel_trainer.py)
- [python/ray/train/v2/tests/test_preemption_fault_tolerance.py](python/ray/train/v2/tests/test_preemption_fault_tolerance.py)
- [python/ray/train/v2/tests/test_validation_manager.py](python/ray/train/v2/tests/test_validation_manager.py)

</details>



Ray Train is a distributed training framework built on top of Ray Core, designed to scale model training from a single machine to large clusters. It provides a unified API for data-parallel training across multiple deep learning and machine learning frameworks. The "v2" architecture introduces a robust state-machine-based controller and improved lifecycle management for distributed worker groups.

## Architecture Overview

The Ray Train architecture follows a hierarchical control pattern where a central controller manages a group of distributed workers.

### System Components

*   **`DataParallelTrainer`**: The primary entry point for users. It configures the training run, including scaling, backends, and datasets, and launches the `TrainController` [python/ray/train/v2/api/data_parallel_trainer.py:68-107]().
*   **`TrainController`**: An actor that manages the training lifecycle. It implements a state machine to handle scheduling, running, resizing (elasticity), and failure recovery.
*   **`WorkerGroup`**: A collection of Ray actors (`RayTrainWorker`) that execute the user-provided training function in parallel [python/ray/train/v2/_internal/execution/worker_group/worker.py:87-130]().
*   **`TrainContext`**: A singleton available within the training function that provides access to world rank, local rank, and storage for reporting metrics and checkpoints [python/ray/train/v2/_internal/execution/context.py:124-188]().

### Code Entity Relationship

The following diagram illustrates how high-level API calls translate into the underlying code entities.

**Diagram: API to Execution Mapping**
```mermaid
graph TD
    subgraph "UserSpace"
        Trainer["DataParallelTrainer.fit()"]
        TrainLoop["train_loop_per_worker()"]
        Report["ray.train.report()"]
    end

    subgraph "ControlPlane_Actor"
        Controller["TrainController"]
        SM["TrainControllerState"]
        CM["CheckpointManager"]
    end

    subgraph "DataPlane_WorkerGroup"
        WG["WorkerGroup"]
        Worker1["RayTrainWorker_Rank0"]
        Worker2["RayTrainWorker_Rank1"]
    end

    Trainer -->|instantiates| Controller
    Controller -->|manages| SM
    SM -->|transitions| WG
    WG -->|spawns| Worker1
    WG -->|spawns| Worker2
    Worker1 -->|executes| TrainLoop
    TrainLoop -->|calls| Report
    Report -->|sends_metrics_checkpoints| CM
```
Sources: [python/ray/train/v2/api/data_parallel_trainer.py:68-107](), [python/ray/train/v2/_internal/execution/context.py:124-188](), [python/ray/train/v2/_internal/execution/worker_group/worker.py:87-130](), [python/ray/train/v2/api/train_fn_utils.py:22-32]()

## Distributed Training Lifecycle

Ray Train manages the complex transitions of a distributed job through a series of states. The `TrainController` coordinates scheduling, execution, and scaling. Each worker runs in its own process, managed by `RayTrainWorker`, where the user's training function is executed inside a `ThreadRunner` to keep the actor responsive to heartbeats and polls [python/ray/train/v2/_internal/execution/context.py:101-122](), [python/ray/train/v2/_internal/execution/worker_group/worker.py:132-177]().

For deep architectural details, see [Train v2 Controller and Worker Group](#6.1).

Sources: [python/ray/train/v2/_internal/execution/context.py:101-122](), [python/ray/train/v2/_internal/execution/worker_group/worker.py:132-177]()

## Checkpointing and Metrics

Ray Train provides a standardized way to save model state and track progress via `ray.train.report` [python/ray/train/v2/api/train_fn_utils.py:22-32]().

| Feature | Implementation | Description |
| :--- | :--- | :--- |
| **`CheckpointManager`** | [python/ray/train/v2/_internal/execution/checkpoint/checkpoint_manager.py:98-142]() | Manages checkpoint persistence, deletion of old checkpoints, and restoration. |
| **`SynchronizationActor`** | [python/ray/train/v2/_internal/execution/checkpoint/sync_actor.py]() | Facilitates broadcasting data (like model weights) across ranks for synchronized checkpointing. |
| **Async Reporting** | [python/ray/train/v2/api/report_config.py]() | Supports asynchronous uploads to avoid blocking the training loop during I/O. |

Sources: [python/ray/train/v2/api/train_fn_utils.py:22-32](), [python/ray/train/v2/_internal/execution/checkpoint/checkpoint_manager.py:98-142]()

## Framework Integrations and Data

Ray Train abstracts the setup of distributed backends and integrates with Ray Data for high-performance ingestion.

*   **Backend Setup**: Classes like `AcceleratorSetupCallback` and `BackendSetupCallback` handle environment-specific initialization (e.g., setting up distributed environment variables) [python/ray/train/v2/api/data_parallel_trainer.py:27-32]().
*   **Data Ingestion**: The `DataConfig` system allows `Ray Data` iterators to be automatically sharded across workers [python/ray/train/v2/_internal/data_config.py:12-30]().

For details on PyTorch, TensorFlow, HuggingFace, and other framework specifics, see [Framework Integrations and Data Loading](#6.2).

Sources: [python/ray/train/v2/api/data_parallel_trainer.py:27-32](), [python/ray/train/v2/_internal/data_config.py:12-30]()

## System Flow: Checkpoint Reporting

The following diagram bridges the `ray.train.report` call to the internal persistence logic.

**Diagram: Checkpoint Persistence Flow**
```mermaid
sequenceDiagram
    participant W as UserTrainingLoop
    participant TC as TrainContextWorker
    participant SY as SynchronizationActor
    participant C as TrainController
    participant CM as CheckpointManager

    W->>TC: "report(metrics, checkpoint)"
    TC->>SY: "sync_data(checkpoint_metadata)"
    Note over SY: "Aggregates across all ranks"
    SY-->>TC: "global_metadata"
    TC->>C: "report_to_controller(global_metadata)"
    C->>CM: "register_checkpoint(training_report)"
    Note over CM: "Handles storage & cleanup"
    CM-->>C: "ack"
    C-->>TC: "ack"
    TC-->>W: "resume training"
```
Sources: [python/ray/train/v2/api/train_fn_utils.py:22-132](), [python/ray/train/v2/_internal/execution/context.py:124-188](), [python/ray/train/v2/_internal/execution/checkpoint/checkpoint_manager.py:143-175]()

## Next Steps
- [Train v2 Controller and Worker Group](#6.1) — Deep dive into the `TrainController` state machine and `WorkerGroup` management.
- [Framework Integrations and Data Loading](#6.2) — Details on PyTorch/TF/XGBoost integrations and the `DataConfig` pipeline.

---

