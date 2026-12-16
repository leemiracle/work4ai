<!-- source: DeepWiki mcp.deepwiki.com · repo ultralytics/ultralytics · page 9 Ultralytics HUB Integration · fetched 2026-11-19 -->

# Ultralytics HUB Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/en/platform/account/billing.md](docs/en/platform/account/billing.md)
- [docs/en/platform/account/settings.md](docs/en/platform/account/settings.md)
- [docs/en/platform/api/index.md](docs/en/platform/api/index.md)
- [docs/en/platform/data/annotation.md](docs/en/platform/data/annotation.md)
- [docs/en/platform/data/datasets.md](docs/en/platform/data/datasets.md)
- [docs/en/platform/data/index.md](docs/en/platform/data/index.md)
- [docs/en/platform/explore.md](docs/en/platform/explore.md)
- [docs/en/platform/index.md](docs/en/platform/index.md)
- [docs/en/platform/quickstart.md](docs/en/platform/quickstart.md)
- [docs/en/platform/train/cloud-training.md](docs/en/platform/train/cloud-training.md)
- [docs/en/platform/train/index.md](docs/en/platform/train/index.md)
- [docs/en/platform/train/models.md](docs/en/platform/train/models.md)
- [docs/en/platform/train/projects.md](docs/en/platform/train/projects.md)
- [docs/en/reference/utils/autodevice.md](docs/en/reference/utils/autodevice.md)
- [docs/en/reference/utils/callbacks/platform.md](docs/en/reference/utils/callbacks/platform.md)
- [docs/en/reference/utils/events.md](docs/en/reference/utils/events.md)
- [docs/en/reference/utils/logger.md](docs/en/reference/utils/logger.md)
- [ultralytics/utils/autodevice.py](ultralytics/utils/autodevice.py)
- [ultralytics/utils/callbacks/platform.py](ultralytics/utils/callbacks/platform.py)
- [ultralytics/utils/events.py](ultralytics/utils/events.py)
- [ultralytics/utils/logger.py](ultralytics/utils/logger.py)
- [ultralytics/utils/tqdm.py](ultralytics/utils/tqdm.py)

</details>



## Purpose and Scope

This document describes the integration between the local Ultralytics YOLO framework and the Ultralytics HUB cloud platform (now part of the unified Ultralytics Platform). The HUB integration enables a seamless end-to-end machine learning workflow, from data preparation and annotation to cloud-based training and deployment.

Key integration features include:
1.  **Cloud-based model training**: Models configured on the [Ultralytics Platform](https://platform.ultralytics.com) can be trained using local compute agents or directly on cloud GPUs with real-time metrics streaming [ultralytics/hub/session.py:21-44]().
2.  **Metrics synchronization**: Training metrics, console logs, and system performance data automatically stream to the HUB during training via specialized callbacks [ultralytics/utils/callbacks/hub.py:23-47]().
3.  **Authentication management**: Secure access via API keys and specialized cookie-based authentication for Google Colab environments [ultralytics/hub/auth.py:128-148]().
4.  **Dataset Management**: Integration with HUB's dataset versioning and auto-annotation tools using the `ul://` URI scheme [ultralytics/utils/callbacks/platform.py:88-95]().
5.  **Model deployment**: Centralized management for exporting models to supported formats and deploying to dedicated endpoints [ultralytics/hub/__init__.py:96-122]().

The integration is primarily implemented in the `ultralytics/hub/` directory and connected to the core training engine via the callback system.

**Sources**: [ultralytics/hub/session.py:21-44](), [ultralytics/utils/callbacks/hub.py:23-47](), [ultralytics/hub/auth.py:128-148](), [ultralytics/utils/callbacks/platform.py:88-95](), [ultralytics/hub/__init__.py:96-122]()

**Related Documentation**:
- Model training concepts: See [Training Pipeline and Configuration](#4.1)
- Export formats: See [Model Export System](#2.3)
- Callback system: See [Callbacks and Extensibility](#4.3)

---

## Architecture Overview

The integration bridges the local Python environment with the Ultralytics Platform's REST API and cloud infrastructure.

**HUB Integration Component Architecture**

```mermaid
graph TB
    subgraph "Local_Environment_[Code_Entity_Space]"
        YOLO["YOLO_class<br/>engine/model.py"]
        BaseTrainer["BaseTrainer<br/>engine/trainer.py"]
        HubCallbacks["hub_callbacks<br/>utils/callbacks/hub.py"]
        PlatformCallbacks["platform_callbacks<br/>utils/callbacks/platform.py"]
        ConsoleLogger["ConsoleLogger<br/>utils/logger.py:17"]
    end
    
    subgraph "HUB_Integration_Layer_[ultralytics/hub/]"
        HubSession["HUBTrainingSession<br/>session.py:21"]
        AuthClass["Auth<br/>auth.py:11"]
        HubUtils["smart_request()<br/>utils.py:96"]
    end
    
    subgraph "Ultralytics_Platform_[Cloud_Services]"
        HubAPI["PLATFORM_API_URL<br/>api.ultralytics.com"]
        HubWeb["PLATFORM_URL<br/>hub.ultralytics.com"]
        ModelStorage["Model_Storage"]
    end
    
    YOLO -->|"hub_session_attribute"| HubSession
    BaseTrainer -->|"hub_session_attribute"| HubSession
    BaseTrainer -->|"trigger"| HubCallbacks
    BaseTrainer -->|"trigger"| PlatformCallbacks
    
    HubCallbacks -->|"upload_metrics()<br/>upload_model()"| HubSession
    PlatformCallbacks -->|"_send(event, data)"| HubAPI
    ConsoleLogger -->|"_send('console_output')"| HubAPI
    
    HubSession -->|"Auth(api_key)"| AuthClass
    HubSession -->|"smart_request()"| HubUtils
    AuthClass -->|"POST_/v1/auth"| HubAPI
    HubUtils -->|"HTTP_requests"| HubAPI
    
    HubSession -->|"_upload_model()"| ModelStorage
    HubSession -->|"_send('metrics')"| HubAPI
```

**Sources**: [ultralytics/hub/session.py:21-44](), [ultralytics/hub/auth.py:11-38](), [ultralytics/utils/callbacks/hub.py:10-14](), [ultralytics/utils/callbacks/platform.py:96-141](), [ultralytics/utils/logger.py:17-45]()

The HUB integration supports several operational workflows:

| Workflow | Code Entity | Platform Feature |
| :--- | :--- | :--- |
| **Local Agent Training** | `HUBTrainingSession` | Local machine acts as a worker for a HUB-defined model [ultralytics/hub/session.py:113-136](). |
| **Telemetry Sync** | `ConsoleLogger` / `SystemLogger` | Streams local console and hardware stats to HUB [ultralytics/utils/logger.py:17-45](). |
| **Dataset Integration** | `resolve_platform_uri` | Pulls data from HUB using `ul://` URIs [ultralytics/utils/callbacks/platform.py:88-95](). |
| **Metric Rate Limiting** | `metrics_queue` | Buffers epoch metrics to respect API rate limits [ultralytics/hub/session.py:60-63](). |

---

## HUB Session Initialization

The `HUBTrainingSession` class is the primary manager for interactions during a model's lifecycle. It handles model loading, training argument synchronization, and heartbeat monitoring.

**HUBTrainingSession Initialization Flow**

```mermaid
flowchart TD
    Start["YOLO.__init__(model_identifier)"]
    CheckHub{"is_hub_identifier?"}
    
    CreateSession["HUBTrainingSession.create_session()<br/>session.py:93"]
    ParseId["_parse_identifier()<br/>session.py:181"]
    InitAuth["Auth(api_key)<br/>auth.py:40"]
    
    CheckModelId{"model_id_exists?"}
    LoadExisting["load_model(model_id)<br/>session.py:113"]
    CreateNew["create_model(args)<br/>session.py:138"]
    
    CheckTrained{"model.is_trained()?"}
    DownloadWeights["checks.check_file(url)"]
    SetTrainArgs["_set_train_args()"]
    
    Heartbeat["model.start_heartbeat()"]
    LocalLoad["Standard_Local_Loading"]
    
    Start --> CheckHub
    CheckHub -->|"Yes"| CreateSession
    CheckHub -->|"No"| LocalLoad
    
    CreateSession --> ParseId
    ParseId --> InitAuth
    InitAuth --> CheckModelId
    
    CheckModelId -->|"Yes"| LoadExisting
    CheckModelId -->|"No"| CreateNew
    
    LoadExisting --> CheckTrained
    CheckTrained -->|"Yes"| DownloadWeights
    CheckTrained -->|"No"| SetTrainArgs
    
    CreateNew --> SetTrainArgs
    SetTrainArgs --> Heartbeat
```

**Sources**: [ultralytics/hub/session.py:93-111](), [ultralytics/hub/session.py:113-136](), [ultralytics/hub/session.py:181-210]()

For details on session lifecycle management, see [HUB Training and Model Management](#9.1).

---

## Authentication and API Key Management

The `Auth` class handles the transition from anonymous usage to authenticated platform access. It supports multiple credential sources including environment variables, local settings, and interactive prompts.

| Method | Code Entity | Target Environment |
| :--- | :--- | :--- |
| **API Key** | `SETTINGS['api_key']` | Standard CLI / Python [ultralytics/hub/auth.py:54-55](). |
| **Colab Cookies** | `request_with_credentials` | Google Colab interactive [ultralytics/hub/utils.py:23-34](). |
| **Interactive** | `request_api_key` | CLI fallback [ultralytics/hub/auth.py:84-102](). |
| **Retry Logic** | `smart_request` | Exponential backoff for transient errors [ultralytics/hub/utils.py:96-123](). |

**Sources**: [ultralytics/hub/auth.py:40-83](), [ultralytics/hub/utils.py:23-60](), [ultralytics/hub/__init__.py:25-66]()

For details on authentication logic and the `smart_request` utility, see [HUB Authentication and API](#9.2).

---

## Telemetry and Training Callbacks

The integration utilizes the callback system to ensure that local training events are mirrored on the HUB. This includes the `hub` callbacks for model/metric uploads and `platform` callbacks for system-level monitoring.

**Telemetry Streaming Components**

```mermaid
graph LR
    subgraph "Training_Loop"
        Trainer["BaseTrainer"]
    end
    
    subgraph "Telemetry_Providers"
        System["SystemLogger<br/>logger.py"]
        Console["ConsoleLogger<br/>logger.py:17"]
        Metrics["session.upload_metrics()<br/>session.py:359"]
    end
    
    Trainer -->|"on_fit_epoch_end"| Metrics
    Trainer -->|"on_train_batch_end"| Console
    Trainer -->|"periodic"| System
    
    Metrics --> HubAPI["PLATFORM_API_URL"]
    Console --> HubAPI
    System --> HubAPI
```

**Sources**: [ultralytics/hub/session.py:359-383](), [ultralytics/utils/callbacks/hub.py:23-47](), [ultralytics/utils/logger.py:17-45](), [ultralytics/utils/callbacks/platform.py:96-141]()

For details on metric rate limiting and system logging, see [Platform Callbacks and Logging](#9.3).

---

## Public API and Utilities

The `ultralytics.hub` module provides a high-level functional interface for managing models and datasets programmatically.

| Function | File:Line | Description |
| :--- | :--- | :--- |
| `login()` | [ultralytics/hub/__init__.py:25]() | Authenticates the local environment with the HUB. |
| `logout()` | [ultralytics/hub/__init__.py:67]() | Clears local credentials from settings. |
| `export_model()` | [ultralytics/hub/__init__.py:96]() | Triggers a remote export job on HUB infrastructure. |
| `check_dataset()` | [ultralytics/hub/__init__.py:154]() | Validates dataset structure before HUB upload. |
| `reset_model()` | [ultralytics/hub/__init__.py:73]() | Reverts a model to its untrained state. |

**Sources**: [ultralytics/hub/__init__.py:25-175]()

---

## Child Pages
*   [HUB Training and Model Management](#9.1) — Covers `HUBTrainingSession`, model creation, metrics queuing with rate limiting, and checkpoint uploads.
*   [HUB Authentication and API](#9.2) — Details the `Auth` class, API key management, Google Colab integration, and `smart_request` with exponential backoff.
*   [Platform Callbacks and Logging](#9.3) — Documents the streaming of training metrics, console output, and system performance data (CPU/GPU) to the Ultralytics Platform via `platform.py` and `ConsoleLogger`.

---

