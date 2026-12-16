<!-- source: DeepWiki mcp.deepwiki.com · repo invoke-ai/InvokeAI · page 4 Model Management · fetched 2026-11-19 -->

# Model Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx](docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx)
- [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx](docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx)
- [docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx](docs/src/content/docs/Users Guide/03.Models/Local Models/moss-image.mdx)
- [invokeai/backend/model_manager/configs/main.py](invokeai/backend/model_manager/configs/main.py)
- [invokeai/backend/model_manager/load/model_loaders/moss_image.py](invokeai/backend/model_manager/load/model_loaders/moss_image.py)
- [invokeai/backend/moss_image/working_memory.py](invokeai/backend/moss_image/working_memory.py)
- [invokeai/frontend/api/openapi.json](invokeai/frontend/api/openapi.json)
- [invokeai/frontend/api/schema.ts](invokeai/frontend/api/schema.ts)
- [tests/backend/model_manager/configs/test_moss_image_identification.py](tests/backend/model_manager/configs/test_moss_image_identification.py)
- [tests/backend/model_manager/load/test_moss_image_loader.py](tests/backend/model_manager/load/test_moss_image_loader.py)
- [tests/backend/moss_image/test_working_memory.py](tests/backend/moss_image/test_working_memory.py)

</details>



## Purpose and Scope

The Model Management system in InvokeAI handles the complete lifecycle of machine learning models, from discovery and installation to configuration, quantization handling, patching, and runtime loading. This system manages main diffusion models, video generators, LoRAs, ControlNets, VAEs, text encoders, and auxiliary support models across diverse base architectures.

This page serves as a high-level overview of the model management subsystem. For detailed technical specifications, refer to the child pages:
- [Model Configuration & Identification](#4.1) — ModelConfigFactory, config classes per architecture/format, probe independence rules, ModelOnDisk header parsing, and starter model catalogs.
- [Model Loading, Cache & Working Memory](#4.2) — ModelLoaderRegistry dispatch, model cache and RAM/VRAM management, torch module autocast, and the working_memory estimation/calibration framework.
- [Quantization Formats](#4.3) — GGUF, scaled FP8/MXFP8, NVFP4, int8_convrot, NF4 and SDNQ handling: extraction, dequantization, custom Linear modules, and FP8 storage/compute options.
- [LoRA & Patch System](#4.4) — LoRA config probes, format conversions (Kohya, OneTrainer, LyCORIS, PEFT, OMI), layer patcher, DoRA, and architecture-specific LoRA constants.
- [Model Management UI](#4.5) — Frontend models feature: ModelSelect, model detail panes, default settings, CPU-only setting, install/scan views.

Sources: [invokeai/app/api/routers/model_manager.py:47](), [invokeai/app/services/model_install/model_install_default.py:66]()

---

## Architecture & Services Overview

The backend model management subsystem relies on a decoupled service architecture communicating via REST endpoints [invokeai/app/api/routers/model_manager.py:47](), persistent SQLite metadata storage [invokeai/app/services/model_records/model_records_sql.py:68](), and asynchronous installation queues [invokeai/app/services/model_install/model_install_default.py:66](). 

The following diagram bridges natural language concepts to the precise Python classes and API routes implementing them:

```mermaid
graph TB
    subgraph "API_Layer_Space"
        API["ModelManagerRouter\n(invokeai/app/api/routers/model_manager.py)"]
        INSTALL_ROUTE["install_model\n(POST /v2/models/install)"]
        RECORD_ROUTE["list_model_records\n(GET /v2/models/)"]
    end

    subgraph "Core_Service_Space"
        INSTALL_SVC["ModelInstallService\n(ModelInstallServiceDefault)"]
        RECORD_SVC["ModelRecordServiceSQL\n(ModelRecordServiceSQL)"]
        DOWNLOAD_SVC["DownloadQueueService\n(DownloadQueueService)"]
        LOADER_REG["ModelLoaderRegistry\n(ModelLoaderRegistry)"]
    end

    subgraph "Config_and_Disk_Space"
        CONFIG_FACTORY["ModelConfigFactory\n(ModelConfigFactory)"]
        MODEL_ON_DISK["ModelOnDisk\n(ModelOnDisk)"]
    end

    API --> INSTALL_ROUTE
    API --> RECORD_ROUTE
    INSTALL_ROUTE --> INSTALL_SVC
    RECORD_ROUTE --> RECORD_SVC
    INSTALL_SVC --> DOWNLOAD_SVC
    INSTALL_SVC --> RECORD_SVC
    INSTALL_SVC --> CONFIG_FACTORY
    CONFIG_FACTORY --> MODEL_ON_DISK
    LOADER_REG --> MODEL_ON_DISK

    style API fill:#f9f9f9
    style INSTALL_SVC fill:#f9f9f9
    style CONFIG_FACTORY fill:#f9f9f9
```

Sources: [invokeai/app/api/routers/model_manager.py:47-709](), [invokeai/app/services/model_install/model_install_default.py:66-238](), [invokeai/app/services/model_records/model_records_sql.py:68-120]()

---

## 4.1 Model Configuration & Identification

Model configuration classes inherit from base definitions such as `Config_Base` [invokeai/backend/model_manager/configs/base.py:25]() and `Main_Config_Base` [invokeai/backend/model_manager/configs/main.py:101](). The `ModelConfigFactory` inspects files on disk using `ModelOnDisk` header parsing to determine architecture, format, and submodel requirements without requiring full weight instantiation.

For complete details on config classes per architecture, probe independence rules, and starter model catalogs, see [Model Configuration & Identification](#4.1).

Sources: [invokeai/backend/model_manager/configs/main.py:101-112](), [invokeai/backend/model_manager/model_on_disk.py:1]()

---

## 4.2 Model Loading, Cache & Working Memory

The loading subsystem utilizes `ModelLoaderRegistry` to dispatch model requests to specialized loaders (e.g., Diffusers, Checkpoint, GGUF loaders). Loaded models are managed by a centralized RAM/VRAM cache with working memory estimation and calibration frameworks (such as `estimate_moss_image_denoise_working_memory`) [invokeai/backend/moss_image/working_memory.py:82]() that calculate active tensor memory footprints prior to execution.

For details on loader dispatch, caching strategies, torch module autocast, and working memory calibration, see [Model Loading, Cache & Working Memory](#4.2).

Sources: [invokeai/backend/model_manager/load/model_loader_registry.py:1](), [invokeai/backend/moss_image/working_memory.py:82-117]()

---

## 4.3 Quantization Formats

InvokeAI supports an extensive array of model quantization and low-bit formats, including GGUF [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:67](), scaled FP8/MXFP8, NVFP4, int8_convrot [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:55](), NF4, and SDNQ tensors (`SDNQTensor`) [invokeai/backend/model_manager/configs/main.py:97](). These formats allow high-parameter models to operate within consumer GPU VRAM constraints via custom Linear dequantization layers.

For format support matrices, dequantization mechanisms, and FP8 storage/compute options, see [Quantization Formats](#4.3).

Sources: [docs/src/content/docs/Users Guide/03.Models/03.model-format-support.mdx:33-75](), [invokeai/backend/model_manager/configs/main.py:90-98]()

---

## 4.4 LoRA & Patch System

The LoRA and patching infrastructure handles concept adapters across formats such as Kohya, OneTrainer, LyCORIS, PEFT, and OMI. The layer patcher dynamically applies weight adjustments and manages DoRA decompositions and architecture-specific constants.

For configuration probes, conversion utilities, and sidecar working memory calculations, see [LoRA & Patch System](#4.4).

Sources: [invokeai/backend/patches/model_patch_raw.py:1](), [invokeai/backend/model_manager/configs/lora.py:1]()

---

## 4.5 Model Management UI

The frontend models feature provides the user interface for managing installed libraries, browsing starter model catalogs, configuring default settings, adjusting CPU-only execution flags, and triggering folder scans or installations.

For details on frontend components (`ModelSelect`, install queues, scan views, and detail panes), see [Model Management UI](#4.5).

Sources: [docs/src/content/docs/Users Guide/03.Models/01.introduction.mdx:55-91]()

---

