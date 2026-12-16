<!-- source: DeepWiki mcp.deepwiki.com · repo cvat-ai/cvat · page 9 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md](changelog.d/20260812_195128_mzhiltsov_fix_import_error_chain.md)
- [cvat-canvas/README.md](cvat-canvas/README.md)
- [cvat-canvas/package.json](cvat-canvas/package.json)
- [cvat-canvas/src/scss/canvas.scss](cvat-canvas/src/scss/canvas.scss)
- [cvat-canvas/src/typescript/canvas.ts](cvat-canvas/src/typescript/canvas.ts)
- [cvat-canvas/src/typescript/canvasModel.ts](cvat-canvas/src/typescript/canvasModel.ts)
- [cvat-canvas/src/typescript/canvasView.ts](cvat-canvas/src/typescript/canvasView.ts)
- [cvat-canvas/src/typescript/drawHandler.ts](cvat-canvas/src/typescript/drawHandler.ts)
- [cvat-canvas/src/typescript/editHandler.ts](cvat-canvas/src/typescript/editHandler.ts)
- [cvat-canvas/src/typescript/shared.ts](cvat-canvas/src/typescript/shared.ts)
- [cvat-canvas/src/typescript/svg.patch.ts](cvat-canvas/src/typescript/svg.patch.ts)
- [cvat-canvas/tsconfig.json](cvat-canvas/tsconfig.json)
- [cvat-cli/pyproject.toml](cvat-cli/pyproject.toml)
- [cvat-cli/src/cvat_cli/version.py](cvat-cli/src/cvat_cli/version.py)
- [cvat-core/src/annotations-collection.ts](cvat-core/src/annotations-collection.ts)
- [cvat-core/src/annotations.ts](cvat-core/src/annotations.ts)
- [cvat-core/src/api-implementation.ts](cvat-core/src/api-implementation.ts)
- [cvat-core/src/api.ts](cvat-core/src/api.ts)
- [cvat-core/src/enums.ts](cvat-core/src/enums.ts)
- [cvat-core/src/frames.ts](cvat-core/src/frames.ts)
- [cvat-core/src/index.ts](cvat-core/src/index.ts)
- [cvat-core/src/object-state.ts](cvat-core/src/object-state.ts)
- [cvat-core/src/server-proxy.ts](cvat-core/src/server-proxy.ts)
- [cvat-core/src/server-response-types.ts](cvat-core/src/server-response-types.ts)
- [cvat-core/src/session-implementation.ts](cvat-core/src/session-implementation.ts)
- [cvat-core/src/session.ts](cvat-core/src/session.ts)
- [cvat-sdk/gen/generate.sh](cvat-sdk/gen/generate.sh)
- [cvat-ui/package.json](cvat-ui/package.json)
- [cvat-ui/src/actions/annotation-actions.ts](cvat-ui/src/actions/annotation-actions.ts)
- [cvat-ui/src/actions/settings-actions.ts](cvat-ui/src/actions/settings-actions.ts)
- [cvat-ui/src/components/header/settings-modal/styles.scss](cvat-ui/src/components/header/settings-modal/styles.scss)
- [cvat-ui/src/components/header/settings-modal/workspace-settings.tsx](cvat-ui/src/components/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx](cvat-ui/src/containers/header/settings-modal/workspace-settings.tsx)
- [cvat-ui/src/cvat-canvas-wrapper.ts](cvat-ui/src/cvat-canvas-wrapper.ts)
- [cvat-ui/src/cvat-core-wrapper.ts](cvat-ui/src/cvat-core-wrapper.ts)
- [cvat-ui/src/reducers/annotation-reducer.ts](cvat-ui/src/reducers/annotation-reducer.ts)
- [cvat-ui/src/reducers/index.ts](cvat-ui/src/reducers/index.ts)
- [cvat-ui/src/reducers/settings-reducer.ts](cvat-ui/src/reducers/settings-reducer.ts)
- [cvat/__init__.py](cvat/__init__.py)
- [cvat/apps/dataset_manager/annotation.py](cvat/apps/dataset_manager/annotation.py)
- [cvat/apps/dataset_manager/bindings.py](cvat/apps/dataset_manager/bindings.py)
- [cvat/apps/dataset_manager/formats/cvat.py](cvat/apps/dataset_manager/formats/cvat.py)
- [cvat/apps/dataset_manager/project.py](cvat/apps/dataset_manager/project.py)
- [cvat/apps/dataset_manager/task.py](cvat/apps/dataset_manager/task.py)
- [cvat/apps/dataset_manager/tests/test_annotation.py](cvat/apps/dataset_manager/tests/test_annotation.py)
- [cvat/apps/dataset_manager/tests/test_util.py](cvat/apps/dataset_manager/tests/test_util.py)
- [cvat/apps/dataset_manager/util.py](cvat/apps/dataset_manager/util.py)
- [cvat/apps/engine/backup.py](cvat/apps/engine/backup.py)
- [cvat/apps/engine/cache.py](cvat/apps/engine/cache.py)
- [cvat/apps/engine/cloud_provider.py](cvat/apps/engine/cloud_provider.py)
- [cvat/apps/engine/frame_provider.py](cvat/apps/engine/frame_provider.py)
- [cvat/apps/engine/media_extractors.py](cvat/apps/engine/media_extractors.py)
- [cvat/apps/engine/models.py](cvat/apps/engine/models.py)
- [cvat/apps/engine/serializers.py](cvat/apps/engine/serializers.py)
- [cvat/apps/engine/task.py](cvat/apps/engine/task.py)
- [cvat/apps/engine/tests/test_rest_api.py](cvat/apps/engine/tests/test_rest_api.py)
- [cvat/apps/engine/utils.py](cvat/apps/engine/utils.py)
- [cvat/apps/engine/views.py](cvat/apps/engine/views.py)
- [cvat/schema.yml](cvat/schema.yml)
- [cvat/settings/base.py](cvat/settings/base.py)
- [docker-compose.yml](docker-compose.yml)
- [helm-chart/Chart.yaml](helm-chart/Chart.yaml)
- [helm-chart/values.yaml](helm-chart/values.yaml)
- [utils/dataset_manifest/core.py](utils/dataset_manifest/core.py)
- [utils/dataset_manifest/create.py](utils/dataset_manifest/create.py)
- [utils/dataset_manifest/utils.py](utils/dataset_manifest/utils.py)

</details>



This page provides definitions for codebase-specific terms, domain concepts, and technical jargon used within the CVAT project. It is intended to help onboarding engineers navigate the intersection of computer vision domain logic and the CVAT implementation.

## Core Domain Entities

### Organization
A top-level isolation unit for resources. All projects, tasks, and cloud storages can belong to an organization, enabling multi-tenancy and shared access control via RBAC.
*   **Backend Model:** `cvat.apps.organizations.models.Organization` [[cvat/apps/engine/serializers.py:68-68]()]
*   **Permissions:** Handled via OPA (Open Policy Agent) policies and the `PolicyEnforcer`. [[cvat/settings/base.py:186-187]()]

### Project
A logical grouping of Tasks that share the same set of labels and configuration.
*   **Backend Model:** `cvat.apps.engine.models.Project` [[cvat/apps/engine/models.py:85-85]()]
*   **ViewSet:** `ProjectViewSet` [[cvat/apps/engine/views.py:136-137]()]

### Task
A unit of work representing a single dataset (video, image sequence, or 3D point cloud) to be annotated. A task is split into one or more **Jobs**.
*   **Backend Model:** `cvat.apps.engine.models.Task` [[cvat/apps/engine/models.py:90-90]()]
*   **Implementation:** `TaskCreator` handles the background creation process. [[cvat/apps/engine/views.py:49-49]()]

### Job
The smallest assignable unit of work. A Task's data is divided into segments, and each segment corresponds to a Job.
*   **Backend Model:** `cvat.apps.engine.models.Job` [[cvat/apps/engine/models.py:81-81]()]
*   **Types:** Defined by `JobType` (e.g., `annotation`, `ground_truth`, `consensus_replica`). [[cvat/apps/engine/models.py:187-191]()]

**Sources:** [[cvat/apps/engine/models.py:81-191](), [cvat/apps/engine/views.py:49-137](), [cvat/settings/base.py:186-187]()]

---

## Technical Concepts & Jargon

### AnnotationIR
The "Intermediate Representation" of annotations used by the backend and `cvat-core` to represent shapes, tags, and tracks before they are serialized to specific dataset formats (like COCO or YOLO).
*   **Implementation:** Managed within `cvat.apps.dataset_manager`. [[cvat/apps/engine/views.py:46-47]()]

### Manifest
A file (usually `manifest.jsonl`) that stores metadata about the media files in a task (filenames, dimensions, checksums). It allows CVAT to provide random access to frames without scanning the entire storage.
*   **Manager:** `ImageManifestManager` [[cvat/apps/engine/views.py:160-160]()]

### Chunk
A group of compressed frames stored together to optimize network transfer and caching. The `cvat_worker_chunks` service handles the extraction and compression of these chunks.
*   **Worker:** `cvat_worker_chunks` [[docker-compose.yml:219-219]()]
*   **Cache:** Managed by `MediaCache`. [[cvat/apps/engine/views.py:50-55]()]

### Datumaro
The "Dataset Management Framework" used by CVAT for importing and exporting datasets in various formats.
*   **Integration:** Found in `cvat.apps.dataset_manager`. [[cvat/apps/engine/views.py:46-47]()]

### Serverless Function (Nuclio)
External AI models deployed via Nuclio that CVAT calls for auto-annotation, interactive segmentation (AI tools), and Re-identification.
*   **Environment:** Orchestrated via environment variables like `no_proxy: nuclio`. [[docker-compose.yml:20-20]()]

**Sources:** [[cvat/apps/engine/views.py:46-160](), [docker-compose.yml:20-219]()]

---

## System Architecture Mapping

### Natural Language to Code Entity Space: Backend
The following diagram bridges high-level backend concepts to their specific implementation classes and file locations.

**Backend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["REST API ViewSet"]
        B["Background Worker"]
        C["Database Model"]
        D["Auth Policy"]
    end

    subgraph "Code Entity Space"
        A --> E["cvat.apps.engine.views.ServerViewSet"]
        A --> F["cvat.apps.engine.views.JobViewSet"]
        B --> G["django_rq (Redis Queue)"]
        B --> H["cvat.apps.engine.background.DatasetImporter"]
        C --> I["cvat.apps.engine.models.CloudStorage"]
        D --> J["cvat.apps.access_tokens.permissions.PolicyEnforcer"]
    end
```
**Sources:** [[cvat/apps/engine/views.py:189-189](), [cvat/apps/engine/background.py:49-49](), [cvat/apps/engine/models.py:76-76](), [cvat/settings/base.py:186-186]()]

### Natural Language to Code Entity Space: Frontend
The following diagram bridges UI components and state management to the React/Redux implementation.

**Frontend Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UI["User Interface"]
        State["Application State"]
        Canvas["Annotation Area"]
        Core["API Client Wrapper"]
    end

    subgraph "Code Entity Space"
        UI --> React["cvat-ui/src/index.tsx"]
        State --> Redux["cvat-ui/src/reducers/index.ts"]
        Canvas --> CVCanvas["cvat-canvas (Library)"]
        Core --> CVCore["cvat-ui/src/cvat-core-wrapper.ts"]
    end
```
**Sources:** [[cvat-ui/package.json:5-5](), [cvat-ui/package.json:40-42](), [cvat-ui/src/cvat-core-wrapper.ts:1-10]()]

---

## Implementation Details Table

| Term | Implementation Class/File | Description |
| :--- | :--- | :--- |
| **Frame Provider** | `IFrameProvider` [[cvat/apps/engine/views.py:64-68]()] | Abstracted interface for retrieving video frames or images from different storage backends. |
| **Cloud Storage** | `CloudStorage` [[cvat/apps/engine/models.py:76-76]()] | Integration with S3, Azure, or GCS for hosting source data. |
| **TUS** | `TusFile` [[cvat/apps/engine/views.py:147-147]()] | Protocol implementation for resumable file uploads. |
| **Webhook** | `Webhook` [[cvat/apps/engine/serializers.py:69-69]()] | System for notifying external services about events like `task_created`. |
| **Label Type** | `LabelType` [[cvat/apps/engine/models.py:83-94]()] | Enum defining supported annotation shapes: `rectangle`, `polygon`, `mask`, `skeleton`, etc. |
| **Stage/State** | `StageChoice`, `StateChoice` [[cvat/apps/engine/models.py:108-124]()] | Enums for Job lifecycle (e.g., `annotation` stage, `in progress` state). |

---

## Infrastructure Components

### Kvrocks
An open-source key-value database with Redis protocol, used in CVAT as a persistent cache for metadata and chunks to reduce memory pressure on the primary Redis instance.
*   **Service:** `cvat_redis_ondisk` [[docker-compose.yml:68-70]()]
*   **Configuration:** Uses `apache/kvrocks:2.15.0`. [[docker-compose.yml:70-70]()]

### Vector
A high-performance observability data pipeline used to collect logs from the CVAT backend and route them to ClickHouse for analytics.
*   **Service:** `vector` [[docker-compose.yml:333-333]()]
*   **Logging Port:** `8282` [[docker-compose.yml:19-19]()]

### OPA (Open Policy Agent)
A policy engine that CVAT uses to decouple authorization logic from the main application code. Policies are written in Rego.
*   **Service:** `cvat_opa` [[docker-compose.yml:298-298]()]
*   **Helm Values:** `opa` configuration including replicas and image tags. [[helm-chart/values.yaml:235-238]()]

**Sources:**
- [[cvat/apps/engine/models.py:51-271]()]
- [[cvat/apps/engine/views.py:1-212]()]
- [[cvat/apps/engine/serializers.py:1-74]()]
- [[docker-compose.yml:8-350]()]
- [[cvat/settings/base.py:176-216]()]
- [[helm-chart/values.yaml:1-250]()]