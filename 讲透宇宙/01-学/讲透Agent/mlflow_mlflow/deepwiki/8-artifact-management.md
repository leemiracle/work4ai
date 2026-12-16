<!-- source: DeepWiki mcp.deepwiki.com · repo mlflow/mlflow · page 8 Artifact Management · fetched 2026-11-13 -->

# Artifact Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlflow/artifacts/__init__.py](mlflow/artifacts/__init__.py)
- [mlflow/exceptions.py](mlflow/exceptions.py)
- [mlflow/store/artifact/artifact_repository_registry.py](mlflow/store/artifact/artifact_repository_registry.py)
- [mlflow/store/artifact/azure_blob_artifact_repo.py](mlflow/store/artifact/azure_blob_artifact_repo.py)
- [mlflow/store/artifact/azure_data_lake_artifact_repo.py](mlflow/store/artifact/azure_data_lake_artifact_repo.py)
- [mlflow/store/artifact/databricks_sdk_artifact_repo.py](mlflow/store/artifact/databricks_sdk_artifact_repo.py)
- [mlflow/store/artifact/dbfs_artifact_repo.py](mlflow/store/artifact/dbfs_artifact_repo.py)
- [mlflow/store/artifact/gcs_artifact_repo.py](mlflow/store/artifact/gcs_artifact_repo.py)
- [mlflow/store/artifact/host_policy.py](mlflow/store/artifact/host_policy.py)
- [mlflow/store/artifact/optimized_s3_artifact_repo.py](mlflow/store/artifact/optimized_s3_artifact_repo.py)
- [mlflow/store/artifact/r2_artifact_repo.py](mlflow/store/artifact/r2_artifact_repo.py)
- [mlflow/store/artifact/runs_artifact_repo.py](mlflow/store/artifact/runs_artifact_repo.py)
- [mlflow/store/artifact/s3_artifact_repo.py](mlflow/store/artifact/s3_artifact_repo.py)
- [mlflow/store/artifact/uc_volume_artifact_repo.py](mlflow/store/artifact/uc_volume_artifact_repo.py)
- [mlflow/tracking/artifact_utils.py](mlflow/tracking/artifact_utils.py)
- [tests/artifacts/test_artifacts.py](tests/artifacts/test_artifacts.py)
- [tests/server/test_workspace_endpoints.py](tests/server/test_workspace_endpoints.py)
- [tests/store/artifact/test_artifact_repository_registry.py](tests/store/artifact/test_artifact_repository_registry.py)
- [tests/store/artifact/test_azure_blob_artifact_repo.py](tests/store/artifact/test_azure_blob_artifact_repo.py)
- [tests/store/artifact/test_azure_data_lake_artifact_repo.py](tests/store/artifact/test_azure_data_lake_artifact_repo.py)
- [tests/store/artifact/test_gcs_artifact_repo.py](tests/store/artifact/test_gcs_artifact_repo.py)
- [tests/store/artifact/test_host_policy.py](tests/store/artifact/test_host_policy.py)
- [tests/store/artifact/test_optimized_s3_artifact_repo.py](tests/store/artifact/test_optimized_s3_artifact_repo.py)
- [tests/store/artifact/test_r2_artifact_repo.py](tests/store/artifact/test_r2_artifact_repo.py)
- [tests/store/artifact/test_runs_artifact_repo.py](tests/store/artifact/test_runs_artifact_repo.py)
- [tests/store/artifact/test_s3_artifact_repo.py](tests/store/artifact/test_s3_artifact_repo.py)
- [tests/store/artifact/test_uc_volumes_artifact_repo.py](tests/store/artifact/test_uc_volumes_artifact_repo.py)
- [tests/test_exceptions.py](tests/test_exceptions.py)
- [tests/tracing/utils/test_warning.py](tests/tracing/utils/test_warning.py)

</details>



This document describes MLflow's artifact storage system, which handles uploading and downloading large files—including models, datasets, and trace data—to and from a variety of storage backends. The artifact management system provides a unified interface abstracting cloud storage operations (such as S3, Azure Blob Storage, Google Cloud Storage, and DBFS) with support for authentication, multipart uploads/downloads, and parallel transfers.

Artifact storage is a core part of the MLflow ecosystem, enabling persistence of artifacts generated or consumed throughout the ML lifecycle. It operates independently but integrates closely with other subsystems like Tracking and Model Registry.

For detailed information about managing registered models, see [Model Registry](#2.5). For metadata storage, see [Storage Backends](#2.2).

---

## Architecture Overview

At a high level, MLflow artifact management is designed around the `ArtifactRepository` abstraction, which provides a uniform interface for artifact operations regardless of the underlying storage system. Concrete implementations of this abstraction handle specific backends such as local filesystems, cloud object stores, or Databricks File System (DBFS).

Higher-level client APIs and fluent interfaces invoke these repositories to perform artifact operations like logging, listing, and downloading.

```mermaid
title "Artifact Management System Architecture"

graph TB

subgraph ClientLayer
    Client["mlflow.client.MlflowClient"]
    Fluent["mlflow.fluent"]
end

subgraph RepositoryAbstraction
    Repo["mlflow.store.artifact.artifact_repo.ArtifactRepository"]
    CloudRepo["mlflow.store.artifact.cloud_artifact_repo.CloudArtifactRepository"]
end

subgraph ConcreteImplementations
    DatabricksRepo["mlflow.store.artifact.databricks_artifact_repo.DatabricksArtifactRepository"]
    LocalRepo["mlflow.store.artifact.local_artifact_repo.LocalArtifactRepository"]
    DbfsRestRepo["mlflow.store.artifact.dbfs_artifact_repo.DbfsRestArtifactRepository"]
    RunsArtifactRepo["mlflow.store.artifact.runs_artifact_repo.RunsArtifactRepository"]
end

subgraph SupportSystems
    AsyncQueue["mlflow.utils.async_logging.async_artifacts_logging_queue.AsyncArtifactsLoggingQueue"]
    ThreadPool["concurrent.futures.ThreadPoolExecutor"]
    ProgressBar["mlflow.utils.file_utils.ArtifactProgressBar"]
end

Client --> Repo
Fluent --> Repo
Repo --> CloudRepo
Repo --> LocalRepo
Repo --> DbfsRestRepo
Repo --> RunsArtifactRepo
CloudRepo --> DatabricksRepo
AsyncQueue --> Repo
ThreadPool --> Repo
ProgressBar --> Repo
```

Sources:  
- [mlflow/store/artifact/artifact_repo.py:34-52]()  
- [mlflow/store/artifact/artifact_repo.py:153-170]()  
- [mlflow/store/artifact/cloud_artifact_repo.py:95-105]()  
- [mlflow/utils/file_utils.py:64-116]()
- [mlflow/store/artifact/dbfs_artifact_repo.py:45-76]()
- [mlflow/store/artifact/runs_artifact_repo.py:21-41]()

---

## Core Components

### ArtifactRepository Base Class

The central abstraction is the `ArtifactRepository` base class, defined here:

- Location: [mlflow/store/artifact/artifact_repo.py:153-170]()

It specifies key methods:

| Method                  | Description                                                        | Source Reference                                |
|-------------------------|--------------------------------------------------------------------|------------------------------------------------|
| `log_artifact(local_file, artifact_path)` | Upload a single file to artifact storage                       | [mlflow/store/artifact/artifact_repo.py:189-199]() |
| `log_artifacts(local_dir, artifact_path)`| Upload a directory of files recursively                          | [mlflow/store/artifact/artifact_repo.py:231-240]() |
| `list_artifacts(path)`                  | List artifacts under a given path as `FileInfo` objects         | [mlflow/store/artifact/artifact_repo.py:242-243]() |
| `download_artifacts(artifact_path, dst_path)` | Download artifacts to a local directory                           | [mlflow/store/artifact/artifact_repo.py:264-281]() |

`ArtifactRepository` manages a thread pool (`ThreadPoolExecutor`) to parallelize artifact uploads and downloads, optimizing performance and responsiveness.

This base class is subclassed by backend-specific repositories, each implementing concrete details for interacting with the storage system.

See [Artifact Repository Architecture](#8.1) for details on this abstraction, download/log methods, and backend registry.

Sources:  
- [mlflow/store/artifact/artifact_repo.py:34-52]()  
- [mlflow/store/artifact/artifact_repo.py:153-170]()  

---

### CloudArtifactRepository

`CloudArtifactRepository` extends the base `ArtifactRepository` and provides common functionality tailored for cloud storage backends.

Key features:

- Supports multipart upload workflows for large files, improving efficiency and resiliency. This includes handling of `CreateMultipartUploadResponse` and individual upload parts [mlflow/store/artifact/artifact_repo.py:16-19]().

- Implements parallel transfers using the thread pool from the base class.

- Integrates progress rendering with `ArtifactProgressBar` during large or multiple file transfers [mlflow/utils/file_utils.py:64-116]().

Concrete subclasses target specific cloud providers like AWS S3, Azure Blob Storage, and GCS and implement provider-specific authentication and API calls.

For more on cloud storage integrations and multipart transfers, see [Cloud Storage Integration](#8.2).

Sources:
- [mlflow/store/artifact/artifact_repo.py:16-19]()  
- [mlflow/store/artifact/cloud_artifact_repo.py:95-105]()  
- [mlflow/utils/file_utils.py:64-116]()

---

### URI Resolution and Routing

MLflow artifact URIs use schemes that abstract the actual storage backend. To resolve and route these URIs to the appropriate artifact repository, MLflow uses a registry and URI parsing logic.

- The function `get_artifact_repository` maps artifact URI schemes such as `runs:/`, `models:/`, `s3://`, `dbfs:/`, and `file://` to concrete artifact repository classes [mlflow/store/artifact/artifact_repository_registry.py:1-40]().

- This URI routing allows client code to work uniformly regardless of backend specifics.

- For example, a URI starting with `runs:/` is handled by `RunsArtifactRepository`, which itself delegates to the underlying backend based on the run's artifact URI.

```mermaid
title "Artifact URI Routing and Resolution"

graph TD

subgraph UserAPI
    DownloadArtifacts["mlflow.artifacts.download_artifacts"]
    ListArtifacts["mlflow.artifacts.list_artifacts"]
end

subgraph URIResolution
    GetArtifactRepo["mlflow.store.artifact.artifact_repository_registry.get_artifact_repository"]
end

subgraph RepositoryImplementations
    CloudRepo["mlflow.store.artifact.cloud_artifact_repo.CloudArtifactRepository"]
    DbfsRestRepo["mlflow.store.artifact.dbfs_artifact_repo.DbfsRestArtifactRepository"]
    RunsArtifactRepo["mlflow.store.artifact.runs_artifact_repo.RunsArtifactRepository"]
    ModelsArtifactRepo["mlflow.store.artifact.models_artifact_repo.ModelsArtifactRepository"]
end

DownloadArtifacts --> GetArtifactRepo
ListArtifacts --> GetArtifactRepo
GetArtifactRepo --> RunsArtifactRepo
GetArtifactRepo --> CloudRepo
GetArtifactRepo --> DbfsRestRepo
GetArtifactRepo --> ModelsArtifactRepo
```

Sources:  
- [mlflow/store/artifact/artifact_repository_registry.py:1-40]()  
- [mlflow/store/artifact/cloud_artifact_repo.py:95-105]()  
- [mlflow/store/artifact/dbfs_artifact_repo.py:45-110]()  
- [mlflow/store/artifact/runs_artifact_repo.py:21-92]()
- [mlflow/tracking/artifact_utils.py:90-93]()

---

### RunsArtifactRepository — Handling `runs:/` URIs

The `RunsArtifactRepository` handles artifact URIs of the form:

```
runs:/<run_id>/run-relative/path/to/artifact
```

- It acts as a lightweight wrapper that parses these URIs [mlflow/store/artifact/runs_artifact_repo.py:64-91](), resolves them to the underlying absolute artifact URI for the run [mlflow/store/artifact/runs_artifact_repo.py:48-61](), and delegates artifact operations to the correct backend repository [mlflow/store/artifact/runs_artifact_repo.py:38-41]().

- For example, it uses `mlflow.tracking.artifact_utils.get_artifact_uri` internally to get the absolute URI for the run artifact path [mlflow/store/artifact/runs_artifact_repo.py:49-50]().

- It also integrates with `mlflow.tracking.MlflowClient` to list artifacts [mlflow/store/artifact/runs_artifact_repo.py:144-145]() and supports logging individual files or directories [mlflow/store/artifact/runs_artifact_repo.py:104-116]().

- Additionally, it performs lookup for artifacts associated with logged models linked to the run [mlflow/store/artifact/runs_artifact_repo.py:138-166]().

This repository is the key connector for artifact operations referencing runs directly with run IDs.

Sources:  
- [mlflow/store/artifact/runs_artifact_repo.py:21-119]()  
- [tests/store/artifact/test_runs_artifact_repo.py:13-166]()

---

### DbfsRestArtifactRepository — Handling `dbfs:/` URIs

The `DbfsRestArtifactRepository` is responsible for managing artifacts stored on Databricks File System (DBFS) using the DBFS REST API.

- It handles URIs of the form `dbfs:/<path>` or `dbfs://profile@databricks/<path>` [mlflow/store/artifact/dbfs_artifact_repo.py:57-61]().
- It strips Databricks profile information from the URI for internal operations [mlflow/store/artifact/dbfs_artifact_repo.py:66-67]().
- It uses `_databricks_api_request` to interact with DBFS endpoints for listing, getting status, logging, and downloading artifacts [mlflow/store/artifact/dbfs_artifact_repo.py:77-81]().
- It provides methods for `log_artifact` [mlflow/store/artifact/dbfs_artifact_repo.py:119-137](), `log_artifacts` [mlflow/store/artifact/dbfs_artifact_repo.py:139-148](), and `list_artifacts` [mlflow/store/artifact/dbfs_artifact_repo.py:150-161]().

Sources:
- [mlflow/store/artifact/dbfs_artifact_repo.py:45-161]()

---

### Utilities and High-Level APIs

The `mlflow.artifacts` module provides user-facing APIs for artifact operations:

- `download_artifacts()`: Downloads an artifact file or directory to a local path [mlflow/artifacts/__init__.py:31-106]().
- `list_artifacts()`: Lists artifacts at a specified URI [mlflow/artifacts/__init__.py:110-158]().
- `load_text()`: Loads text content from an artifact URI [tests/artifacts/test_artifacts.py:137-139]().
- `load_dict()`: Loads dictionary content (JSON) from an artifact URI [tests/artifacts/test_artifacts.py:142-144]().
- `log_text()`: Logs text content as an artifact [tests/artifacts/test_artifacts.py:106-107]().
- `log_dict()`: Logs dictionary content as an artifact [tests/artifacts/test_artifacts.py:118-119]().
- `log_image()`: Logs an image as an artifact [tests/artifacts/test_artifacts.py:130-131]().

These functions accept either an artifact URI or a `(run_id, artifact_path)` pair, enforcing exactly one of the two inputs [mlflow/artifacts/__init__.py:69-78]().

They internally resolve the artifact URI, via `_download_artifact_from_uri` [mlflow/artifacts/__init__.py:84-86]() and `get_artifact_repository` [mlflow/artifacts/__init__.py:101-105](), to delegate operations to the appropriate backend repository.

Source:  
- [mlflow/artifacts/__init__.py:23-160]()
- [tests/artifacts/test_artifacts.py:1-182]()

---

### Credential Management and Retry Logic

The artifact system includes robust retry behavior for cloud operations affected by credential expiration or refresh.

- The core retry wrapper `_retry_with_new_creds` handles exceptions indicative of expired credentials, refreshes credentials via a callback, and transparently retries.

This ensures stable and fault-tolerant storage operations across cloud backends.

Source:  
- [mlflow/store/artifact/artifact_repo.py:71-86]()

---

### Trace Data as Artifacts

The system stores execution trace data as artifacts with a well-known filename convention (`tracedata.json`), enabling downstream evaluation and analysis.

- Trace data serialization and upload obey the same artifact protocols and repository abstractions, treating traces as first-class artifacts.

Source:  
- [mlflow/store/artifact/artifact_repo.py:20-32]()

---

## Child Pages

This page provides a high-level overview. For detailed technical deep dives on specific artifact system facets, consult the following child pages:

- [Artifact Repository Architecture](#8.1) — Documentation of the full `ArtifactRepository` abstraction, detailed behavior of `log_artifact` and `download_artifacts`, the artifact repository registry, URI routing, and MLflow's HTTP/mlflow-artifacts protocol and repositories.

- [Cloud Storage Integration](#8.2) — Comprehensive explanation of S3, Cloudflare R2, Azure Blob Storage/Data Lake, GCS integrations including multipart uploads/downloads and credential management.

- [Databricks Artifact System](#8.3) — Detailed documentation of the Databricks-specific artifact repository (`DatabricksArtifactRepository`), credential handling with signed URIs, multipart transfer optimizations, and trace attachment management.

---

This structure allows users to understand the big picture of artifact management and seek focused knowledge in subsystems relevant to their use case.

Sources:  
- [mlflow/store/artifact/artifact_repo.py:1-170]()  
- [mlflow/store/artifact/cloud_artifact_repo.py:50-110]()  
- [mlflow/store/artifact/databricks_artifact_repo.py:30-140]()  
- [mlflow/store/artifact/runs_artifact_repo.py:1-166]()  
- [mlflow/artifacts/__init__.py:1-164]()  
- [tests/store/artifact/test_runs_artifact_repo.py:1-166]()  
- [mlflow/store/artifact/artifact_repository_registry.py:1-40]()
- [mlflow/store/artifact/dbfs_artifact_repo.py:1-161]()
- [tests/artifacts/test_artifacts.py:1-182]()

---

