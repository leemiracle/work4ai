<!-- source: DeepWiki mcp.deepwiki.com · repo HumanSignal/label-studio · page 5 Data Import and Export · fetched 2026-11-19 -->

# Data Import and Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [label_studio/core/all_urls.json](label_studio/core/all_urls.json)
- [label_studio/core/settings/base.py](label_studio/core/settings/base.py)
- [label_studio/core/utils/common.py](label_studio/core/utils/common.py)
- [label_studio/data_import/api.py](label_studio/data_import/api.py)
- [label_studio/data_import/functions.py](label_studio/data_import/functions.py)
- [label_studio/fsm/functions.py](label_studio/fsm/functions.py)
- [label_studio/fsm/utils.py](label_studio/fsm/utils.py)
- [label_studio/projects/api.py](label_studio/projects/api.py)
- [label_studio/projects/mixins.py](label_studio/projects/mixins.py)
- [label_studio/projects/models.py](label_studio/projects/models.py)
- [label_studio/projects/serializers.py](label_studio/projects/serializers.py)
- [label_studio/projects/urls.py](label_studio/projects/urls.py)
- [label_studio/projects/views.py](label_studio/projects/views.py)
- [label_studio/tasks/api.py](label_studio/tasks/api.py)
- [label_studio/tasks/models.py](label_studio/tasks/models.py)
- [label_studio/tasks/serializers.py](label_studio/tasks/serializers.py)
- [label_studio/tests/data_import/test_streaming_import.py](label_studio/tests/data_import/test_streaming_import.py)
- [pyproject.toml](pyproject.toml)
- [uv.lock](uv.lock)
- [web/libs/core/src/lib/utils/feature-flags/flags.ts](web/libs/core/src/lib/utils/feature-flags/flags.ts)

</details>



This document provides a high-level overview of how data import and export operate within Label Studio. It introduces the main components, workflows, and capabilities for bringing data into the system and extracting annotated results. Detailed technical guidance for each area is available on dedicated child pages.

Label Studio supports various data formats and integration patterns for import, annotation, and export. It also provides a cloud storage abstraction layer that enables seamless synchronization with external data buckets.

For context on related systems, see:
- Task and Annotation Models: page 4.2
- Storage Integration: page 4.7

---

## Import System (Overview)

Label Studio’s import system allows users to create labeling tasks from diverse sources such as uploaded files, URLs, and direct JSON data payloads. The Community Edition processes imports synchronously, while Enterprise Editions use asynchronous, queued imports, enabling large-scale data ingestion with robust background job management.

The import subsystem also supports importing predictions as preannotations and provides fine control for mapping preannotation fields into task data fields for enhanced labeling workflows.

**Architecture Overview**

The main API entry is the `ImportAPI` class located at [label_studio/data_import/api.py:254-436](), handling imports from three primary sources:

- **File Uploads:** Accept JSON, CSV, TSV, and text files.
- **URL Imports:** Download and process remote files with security checks.
- **JSON POST Body:** Direct JSON data representing tasks.

Imports either process synchronously or enqueue background jobs (`ProjectImport`) depending on edition and import size. Key data models involved include `FileUpload` (storage of uploaded/imported files), `Task` (labeling tasks), and `Prediction` (preannotation predictions).

```mermaid
%% Diagram: Import System Components
graph TB
    subgraph ImportSources
        FILES["FileUpload (JSON/CSV/TSV/TXT)"]
        URL["URL Import"]
        JSON_DATA["JSON Data POST Body"]
    end

    subgraph APILayer
        IMPORT_API["ImportAPI (/api/projects/{id}/import)"]
        PRED_API["ImportPredictionsAPI (/api/projects/{id}/import/predictions)"]
        FILE_API["FileUploadListAPI (/api/projects/{id}/file-uploads)"]
    end

    subgraph ProcessingLogic
        UPLOAD["uploader.create_file_uploads()"]
        LOAD["functions.load_tasks()"]
        STREAM["models.FileUpload.read_tasks_streaming()"]
        REFORMAT["functions.reformat_predictions()"]
    end

    subgraph DataModels
        FILE_UPLOAD_MODEL["FileUpload model"]
        TASK_MODEL["Task model"]
        PREDICTION_MODEL["Prediction model"]
    end

    FILES --> IMPORT_API
    URL --> IMPORT_API
    JSON_DATA --> IMPORT_API

    IMPORT_API --> UPLOAD
    IMPORT_API --> LOAD

    UPLOAD --> FILE_UPLOAD_MODEL
    LOAD --> STREAM
    STREAM --> REFORMAT
    LOAD --> TASK_MODEL

    REFORMAT --> PREDICTION_MODEL
    PRED_API --> PREDICTION_MODEL
```

For details on import API endpoints, supported file formats, URL import protections, streaming import optimizations, prediction imports, and preannotation field mapping, see [Importing Data](#5.1).

**Sources:**  
[label_studio/data_import/api.py:254-436]()  
[label_studio/data_import/uploader.py:1-391]()  
[label_studio/data_import/functions.py:1-500]()  
[label_studio/data_import/models.py:33-446]()

---

## Supported File Formats (Summary)

Label Studio’s import system supports multiple file formats commonly used for datasets:

| Format      | File Extensions   | Parsing Method                   |
|-------------|-------------------|--------------------------------|
| JSON        | `.json`           | `read_tasks_list_from_json()`   |
| CSV         | `.csv`            | `read_tasks_list_from_csv()`    |
| TSV         | `.tsv`            | `read_tasks_list_from_tsv()`    |
| TXT         | `.txt`            | `read_tasks_list_from_txt()`    |
| HTML / XML  | `.html`, `.xml`   | `read_task_from_hypertext_body()` |

CSV files are parsed with dynamic separator detection (comma or semicolon) based on data content.

For large JSON files, imports use streaming parsing via the `ijson` library for low memory footprint.

For in-depth file format handling and examples, refer to the import child page.

**Sources:**  
[label_studio/data_import/models.py:33-446]()

---

## URL Import and SSRF Protection

Label Studio supports importing labeling tasks from remote URLs, enabling integration with external data repositories.

To mitigate SSRF (Server-Side Request Forgery) risks, the URL import mechanism strictly validates URLs and associated IP addresses. It checks for private or internal IP ranges and forbids restricted network ranges or unwanted filetypes.

Key functions that implement validations and protections include:
- `tasks_from_url()` in the uploader module ([label_studio/data_import/uploader.py:126-172]())
- `validate_upload_url()` and `validate_ip()` in core utility modules ([label_studio/core/utils/io.py:178-273]())

These safeguards ensure that Label Studio downloads only from safe, allowed external sources.

**Sources:**  
[label_studio/data_import/uploader.py:126-172]()  
[label_studio/core/utils/io.py:178-273]()

---

## Prediction Import

Besides raw task data, Label Studio supports bulk importing of prediction data (preannotations) to bootstrap labeling tasks with machine-generated labels.

The `ImportPredictionsAPI` endpoint ([label_studio/data_import/api.py:481-643]()) handles predictions import with scalable batch processing. A feature flag controls memory-efficient streaming import for large prediction sets to ensure the system remains responsive under heavy loads.

Imported predictions integrate tightly with task records and are subjected to validation against the project’s labeling interface.

For a full explanation on prediction import flows, validation, and usage, see the import child page.

**Sources:**  
[label_studio/data_import/api.py:481-643]()

---

## Export System (Overview)

Label Studio provides a robust export framework to extract completed annotations and project data for external use. The export system can generate snapshots of annotations and supports transforming snapshots into multiple popular annotation formats.

Exports support filtering by project, task, or annotation metadata, and run asynchronously via background jobs to manage processing time for large datasets.

**Architecture Overview**

The export API exposes several endpoints for managing exports:

- Creating export snapshots (`ExportListAPI`)
- Downloading exported files (`ExportDownloadAPI`)
- Converting snapshots into other standard formats (`ExportConvertAPI`)

```mermaid
%% Diagram: Export Snapshot and Conversion Flow
graph TB
    subgraph APIEndpoints
        LIST_API["ExportListAPI (POST /api/projects/{id}/exports/)"]
        DOWNLOAD_API["ExportDownloadAPI (GET /api/projects/{id}/exports/{pk}/download)"]
        CONVERT_API["ExportConvertAPI (POST /api/projects/{id}/exports/{pk}/convert)"]
    end

    subgraph ExportModels
        EXPORT_MODEL["Export model"]
        CONVERTED_MODEL["ConvertedFormat model"]
    end

    subgraph BackgroundJobs
        EXPORT_BG["mixins.export_background()"]
        CONVERT_BG["api.async_convert()"]
    end

    subgraph Storage
        JSON_SNAPSHOT["JSON Snapshot file"]
        FORMAT_FILE["Converted format file (CSV, COCO, YOLO)"]
    end

    LIST_API --> EXPORT_MODEL
    EXPORT_MODEL --> EXPORT_BG
    EXPORT_BG --> JSON_SNAPSHOT

    CONVERT_API --> CONVERTED_MODEL
    CONVERTED_MODEL --> CONVERT_BG
    CONVERT_BG --> FORMAT_FILE
```

Background job workers execute snapshot creation and conversion processes, enabling scalable exporting workflows without blocking API responsiveness.

The system supports formats including JSON, CSV, COCO, and YOLO for annotation exports.

For comprehensive guidance on export APIs, snapshot definitions, filtering options, format conversion, and job queue handling, see [Exporting Annotations](#5.2).

**Sources:**  
[label_studio/data_export/api.py:353-402]()  
[label_studio/data_export/models.py:29-254]()  
[label_studio/data_export/mixins.py:1-405]()

---

## Cloud Storage Configuration

Label Studio enables cloud storage integration as part of the import/export ecosystem, facilitating automated synchronization of datasets and annotation results with external storage providers.

### Source Storage

Configured as a read source, it allows Label Studio to periodically synchronize files from external buckets (e.g., S3, GCS, Azure Blob Storage, Redis, or local file systems) as new labeling tasks.

This synchronization employs `ImportStorageLink` models that track linked objects in the external storage to avoid duplication and enable incremental updates.

### Target Storage

Configured as a write target, it allows automatic export of annotations and project data back to cloud storage whenever annotations are created or updated in Label Studio.

`ExportStorageLink` models maintain links to external storage objects to ensure synchronization consistency.

Batch import and export workflows employ these storage links combined with background job processing for bulk operations.

For detailed procedures to configure, connect, and synchronize cloud storage providers, see [Cloud Storage Configuration](#5.3).

**Sources:**  
[docs/source/guide/storage.md:1-187]()

---

# Summary

This parent page outlines the comprehensive framework Label Studio employs for data import and export. It highlights the modular API-first design, support for popular dataset formats, enterprise-level asynchronous background job processing, and integration with cloud storage providers for scalable workflows.

Technical users should consult the following dedicated child pages for detailed instructions and advanced options:

- **[Importing Data](#5.1)** — Import API, supported file formats, URL imports with SSRF protection, streaming import, prediction import, and preannotation field mapping.
- **[Exporting Annotations](#5.2)** — Export API, snapshot creation, filtering, format conversion (JSON, CSV, COCO, YOLO), and background job execution.
- **[Cloud Storage Configuration](#5.3)** — Setup and synchronization of source and target external storages, linkage models, and batch workflows.

---

**Sources:**  
[label_studio/data_import/api.py:254-436]()  
[label_studio/data_import/uploader.py:1-391]()  
[label_studio/data_import/functions.py:1-500]()  
[label_studio/data_import/models.py:33-446]()  
[label_studio/core/utils/io.py:178-273]()  
[label_studio/data_import/api.py:481-643]()  
[label_studio/data_export/api.py:353-402]()  
[label_studio/data_export/models.py:29-254]()  
[label_studio/data_export/mixins.py:1-405]()  
[docs/source/guide/storage.md:1-187]()

---

