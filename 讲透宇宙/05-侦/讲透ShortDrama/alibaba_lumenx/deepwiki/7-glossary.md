<!-- source: DeepWiki mcp.deepwiki.com · repo alibaba/lumenx · page 7 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- config/model_catalog/catalog.meta.yaml
- config/model_catalog/families/happyhorse.yaml
- config/model_catalog/families/wan.yaml
- config/model_catalog/generated/model_catalog.json
- frontend/messages/en.json
- frontend/messages/zh.json
- frontend/src/__tests__/model-catalog.test.ts
- frontend/src/__tests__/video-params.test.ts
- frontend/src/components/layout/PipelineSidebar.tsx
- frontend/src/components/project/ProjectClient.tsx
- frontend/src/generated/modelCatalog.json
- frontend/src/lib/api.ts
- frontend/src/lib/modelCatalog.ts
- frontend/src/store/projectStore.ts
- src/apps/comic_gen/api.py
- src/apps/comic_gen/llm.py
- src/apps/comic_gen/models.py
- src/apps/comic_gen/pipeline.py
- src/config.py
- src/utils/__init__.py
- src/utils/provider_media.py
- src/utils/provider_registry.py
- tests/test_local_only_flow.py
- tests/test_provider_media.py
- tests/test_provider_registry.py

</details>



This page defines key terms specific to the LumenX codebase, providing technical details, implementation notes, and code pointers for better understanding.

## AI Generation Modalities

LumenX supports various AI generation modalities, often referred to by acronyms indicating their input and output types.

### R2V (Reference-to-Video)
R2V refers to the process of generating a video from a reference image or video and a text prompt. This modality is central to the unified workflow in LumenX.
The `R2V` workflow is defined in the frontend as `workflow_mode: "r2v"` [frontend/src/store/projectStore.ts:243-243](). The backend handles R2V generation through the `VideoGenerator` class [src/apps/comic_gen/pipeline.py:78-78]() and specific model adapters that support this modality, such as those for `happyhorse` and `kling` [config/model_catalog/generated/model_catalog.json:135-136, 185-186](). The prompt polishing for R2V is handled by `DEFAULT_R2V_POLISH_PROMPT` [src/apps/comic_gen/llm.py:187-208]().

### I2V (Image-to-Video)
I2V is the process of generating a video from a static image and a text prompt. This is a core component of the legacy workflow.
The `I2V` workflow is part of the `LEGACY_STEPS` in the frontend [frontend/src/components/project/ProjectClient.tsx:35-42](). Backend models like `happyhorse-1.1-i2v` and `kling-v3-i2v` support this modality [config/model_catalog/generated/model_catalog.json:121-121, 170-170]().

### T2I (Text-to-Image)
T2I involves generating an image from a text prompt. This is used for generating character, scene, and prop assets.
Models supporting `T2I` include `wan2.7-image-pro` [config/model_catalog/generated/model_catalog.json:48-48](). The `AssetGenerator` class [src/apps/comic_gen/pipeline.py:76-76]() is responsible for orchestrating T2I generations.

### I2I (Image-to-Image)
I2I refers to generating a new image based on an existing image and a text prompt, often used for style transfer or variations.
Models like `wan2.7-image-pro` support `I2I` [config/model_catalog/generated/model_catalog.json:47-47]().

### T2V (Text-to-Video)
T2V is the process of generating a video directly from a text prompt.
Models such as `happyhorse-1.1-t2v` and `seedance-2.0-t2v` support this modality [config/model_catalog/generated/model_catalog.json:122-122, 20-20]().

### V2V (Video-to-Video)
V2V involves transforming an existing video based on a text prompt or other inputs.
The `happyhorse` family of models supports `V2V` [config/model_catalog/generated/model_catalog.json:136-136]().

Sources:
- [frontend/src/store/projectStore.ts:243-243]()
- [frontend/src/components/project/ProjectClient.tsx:35-42]()
- [src/apps/comic_gen/pipeline.py:76-78]()
- [src/apps/comic_gen/llm.py:187-208]()
- [config/model_catalog/generated/model_catalog.json:20-20]()
- [config/model_catalog/generated/model_catalog.json:47-48]()
- [config/model_catalog/generated/model_catalog.json:121-122]()
- [config/model_catalog/generated/model_catalog.json:135-136]()
- [config/model_catalog/generated/model_catalog.json:170-170]()
- [config/model_catalog/generated/model_catalog.json:185-186]()

## Core Data Structures

### ShotNode
A `ShotNode` is a frontend representation of a storyboard frame, used within the `StoryboardR2V` workbench. It encapsulates the visual and textual information for a single shot.
While not explicitly defined as a class in the provided snippets, its usage is implied in the `StoryboardR2V` module description [frontend/src/components/project/ProjectClient.tsx:23-23](). It likely corresponds to a structured object containing details like image, prompt, and video tasks for a specific frame.

### StoryboardFrame
A `StoryboardFrame` is a backend Pydantic model representing a single frame in a storyboard. It includes details like scene ID, image URLs, and generation status.
Defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:48-48]() and used in the frontend [frontend/src/store/projectStore.ts:132-142](). It can contain an `image_asset` and `rendered_image_asset` which are `ImageAsset` types.

### AssetUnit
An `AssetUnit` is a unified container for both static images and motion references (videos) related to a character, scene, or prop. It holds selected variants and a history of generated variants.
Defined as a Pydantic model in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:153-167]() and mirrored in the frontend [frontend/src/store/projectStore.ts:33-36](). It contains `image_variants` and `video_variants`.

### ImageVariant
An `ImageVariant` represents a single generated or uploaded image for an asset. It includes its URL, creation timestamp, prompt used, and a flag for whether it's favorited.
Defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:126-135]() and used in the frontend [frontend/src/store/projectStore.ts:18-23]().

### GlobalAssetLibrary
The `GlobalAssetLibrary` is a project-independent store for assets (characters, scenes, props) that can be shared across multiple projects or series. It acts as the lowest layer in asset resolution.
It is loaded and managed by the `ComicGenPipeline` [src/apps/comic_gen/pipeline.py:89-89]().

Sources:
- [frontend/src/components/project/ProjectClient.tsx:23-23]()
- [frontend/src/store/projectStore.ts:18-23]()
- [frontend/src/store/projectStore.ts:33-36]()
- [frontend/src/store/projectStore.ts:132-142]()
- [src/apps/comic_gen/models.py:48-48]()
- [src/apps/comic_gen/models.py:126-135]()
- [src/apps/comic_gen/models.py:153-167]()
- [src/apps/comic_gen/pipeline.py:89-89]()

## Project and Workflow Management

### Series/Episode
A `Series` represents a collection of related `Episodes` (projects). It allows for sharing assets, art direction, and model settings across multiple episodes, ensuring consistency.
The `Series` model is defined in `src/apps/comic_gen/models.py` [src/apps/comic_gen/models.py:234-244]() and managed by the `ComicGenPipeline` [src/apps/comic_gen/pipeline.py:87-87](). The frontend uses `EpisodeMiniList` to navigate between episodes within a series [frontend/src/components/project/ProjectClient.tsx:8-8]().

### workflow_mode
The `workflow_mode` defines the overall generation pipeline for a project. It can be either `"r2v"` for the unified workflow or `"i2v_legacy"` for the older, 9-step workflow.
This property is stored on the `Series` model [src/apps/comic_gen/models.py:243-243]() and determines which set of steps (`UNIFIED_STEPS` or `LEGACY_STEPS`) the frontend displays [frontend/src/components/project/ProjectClient.tsx:86-91]().

### content_mode
The `content_mode` specifies whether a series is `"scripted"` or `"freeform"`. In `"freeform"` mode, the initial "Script" step is skipped, allowing users to start directly from "Style Direction".
This mode is fetched from the series data in the frontend [frontend/src/components/project/ProjectClient.tsx:70-83]() and influences the displayed pipeline steps [frontend/src/components/project/ProjectClient.tsx:93-98]().

Sources:
- [frontend/src/components/project/ProjectClient.tsx:8-8]()
- [frontend/src/components/project/ProjectClient.tsx:35-56]()
- [frontend/src/components/project/ProjectClient.tsx:70-83]()
- [frontend/src/components/project/ProjectClient.tsx:86-98]()
- [src/apps/comic_gen/models.py:234-244]()
- [src/apps/comic_gen/pipeline.py:87-87]()

## Model Catalog and Provider Layer

### SelectionGroup
A `SelectionGroup` is a logical grouping of models in the frontend's model catalog UI, allowing users to choose from a curated set of options for a specific task (e.g., "Image Generation Models"). This helps simplify model selection.

### VisibilitySurface
A `VisibilitySurface` defines the context or UI area where certain models or features are visible. For example, a model might only be visible on the "Storyboard R2V Workbench" surface. This allows for dynamic UI adjustments based on the current workflow step.

### canonical mode ID vs legacy model ID
The model catalog uses a `canonical mode ID` (e.g., `wan/wan2.7-image-pro#image`) which uniquely identifies a model and its modality. Older projects or configurations might use a `legacy model ID` (e.g., `wan2.7-image-pro`). The system includes a compatibility layer to map legacy IDs to their canonical counterparts [config/model_catalog/generated/model_catalog.json:2-42]().

### gateway/backend
In the context of AI model providers, `gateway/backend` refers to the specific API endpoint or service through which a model is accessed. For example, a model might be available via `dashscope` (Alibaba Cloud's AI platform) or a `vendor`'s direct API. The `ProviderBackend` enum [src/apps/comic_gen/models.py:107-110]() defines these options.

### provider registry
The `provider registry` is a backend component (`src/utils/provider_registry.py`) responsible for resolving which AI provider and backend to use for a given model request. It handles credential management, endpoint overrides, and ensures the correct adapter is used.
The `resolve_provider_backend` function [src/apps/comic_gen/pipeline.py:20-20]() is a key part of this.

### media ref transport
`media ref transport` describes how image and video references (URLs) are handled when communicating with AI model providers. Options include direct URLs, base64 encoded data, or temporary file URLs specific to a provider (e.g., `dashscope_temp_file_url`, `kling_vendor_base64_image`) [config/model_catalog/generated/model_catalog.json:92-100, 140-148, 188-199](). This ensures compatibility with different provider APIs.

Sources:
- [config/model_catalog/generated/model_catalog.json:2-42]()
- [config/model_catalog/generated/model_catalog.json:92-100]()
- [config/model_catalog/generated/model_catalog.json:140-148]()
- [config/model_catalog/generated/model_catalog.json:188-199]()
- [src/apps/comic_gen/models.py:107-110]()
- [src/apps/comic_gen/pipeline.py:20-20]()

## Storage and Theming

### OSS Object Key vs signed URL
When storing assets in Object Storage Service (OSS), an `OSS Object Key` is the unique identifier for an object within a bucket (e.g., `lumenx/project_id/asset_id.png`). A `signed URL` is a temporary, time-limited URL generated by the OSS service that grants access to a private object without making it publicly readable. The backend uses `OSSImageUploader` to generate and sign URLs for frontend access [src/apps/comic_gen/api.py:144-144]().

### Atelier theme
The `Atelier theme` refers to the visual design system of the LumenX frontend. It uses a set of design tokens (e.g., colors, spacing, typography) defined in `globals.css` to ensure a consistent and aesthetically pleasing user interface.

Sources:
- [src/apps/comic_gen/api.py:144-144]()

## User Interface Components and Workflows

### Consistency Vault
The `Consistency Vault` is a legacy frontend module (`ConsistencyVault.tsx`) used in the older I2V workflow for managing character, scene, and prop assets. It has been largely superseded by the `Cast Workbench` in the unified R2V workflow.
It is listed as a legacy step in `ProjectClient.tsx` [frontend/src/components/project/ProjectClient.tsx:17-17]().

### Cast Workbench
The `Cast Workbench` is a frontend component (`Cast.tsx`) introduced in the unified R2V workflow. It provides a centralized interface for managing characters, scenes, and props, including asset generation, variant selection, and voice binding.
It is part of the `UNIFIED_STEPS` [frontend/src/components/project/ProjectClient.tsx:53-53]() and its functionality is described in the `castWorkbench` section of the localization files [frontend/messages/en.json:167-210]().

### Freeform Studio
The `Freeform Studio` refers to the playground UI (`PlaygroundPage.tsx`) where users can experiment with AI models in a less structured way, without being tied to a specific script or series. It allows for direct generation of images and videos with various models and parameters.
The backend service for the playground is located at `src/apps/playground` [src/apps/comic_gen/api.py:71-71]().

Sources:
- [frontend/messages/en.json:167-210]()
- [frontend/src/components/project/ProjectClient.tsx:17-17]()
- [frontend/src/components/project/ProjectClient.tsx:53-53]()
- [src/apps/comic_gen/api.py:71-71]()

## System Architecture

### sidecar
A `sidecar` refers to a secondary process that runs alongside the main application. In the context of the desktop application, the Python backend runs as a sidecar process to the Tauri frontend. This allows the frontend to communicate with the Python API locally.

### gateway/backend
(See above under "Model Catalog and Provider Layer")

## Error Handling and Task Management

### PolishError
`PolishError` is a custom exception class raised when prompt polishing by an LLM fails. It provides structured information about the failure reason (e.g., `api_error`, `json_parse_error`, `model_echo`) and localized messages, allowing the frontend to display specific error or warning UI.
Defined in `src/apps/comic_gen/llm.py` [src/apps/comic_gen/llm.py:22-53]().

### task queue/polling
`task queue/polling` describes the mechanism for handling asynchronous AI generation tasks. When a generation request is made, a task is added to a queue. The frontend then periodically `polls` the backend to check the status of this task until it is completed or fails.
The `ComicGenPipeline` manages `asset_generation_tasks` and `video_generation_tasks` [src/apps/comic_gen/pipeline.py:96-97](). The `VideoTask` model [frontend/src/lib/api.ts:125-166]() includes a `status` field for tracking progress.

Sources:
- [frontend/src/lib/api.ts:125-166]()
- [src/apps/comic_gen/llm.py:22-53]()
- [src/apps/comic_gen/pipeline.py:96-97]()

## Natural Language Space to Code Entity Space

### Diagram: Workflow Modes and Frontend Components

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        A[ProjectClient.tsx] --> B{workflow_mode?}
        B -- "r2v" --> C[UNIFIED_STEPS]
        B -- "i2v_legacy" --> D[LEGACY_STEPS]
        C --> E[StoryboardR2V.tsx]
        C --> F[Cast.tsx]
        D --> G[StoryboardComposer.tsx]
        D --> H[ConsistencyVault.tsx]
        E -- "Manages ShotNode" --> I[ShotNode]
        F -- "Uses castWorkbench" --> J[castWorkbench (messages/en.json)]
        H -- "Uses vaultTitle" --> K[vaultTitle (messages/en.json)]
    end

    subgraph "Backend (Python FastAPI)"
        L[models.py::Series] -- "workflow_mode" --> B
        L -- "content_mode" --> B
        M[pipeline.py::ComicGenPipeline] -- "Manages assets" --> F
        M -- "Manages assets" --> H
    end

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#ccf,stroke:#333,stroke-width:2px
    style C fill:#cfc,stroke:#333,stroke-width:2px
    style D fill:#fcc,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#f9f,stroke:#333,stroke-width:2px
    style G fill:#f9f,stroke:#333,stroke-width:2px
    style H fill:#f9f,stroke:#333,stroke-width:2px
    style I fill:#eee,stroke:#333,stroke-width:1px
    style J fill:#eee,stroke:#333,stroke-width:1px
    style K fill:#eee,stroke:#333,stroke-width:1px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [frontend/src/components/project/ProjectClient.tsx:35-56]()
- [frontend/src/components/project/ProjectClient.tsx:86-98]()
- [frontend/messages/en.json:13-14]()
- [frontend/messages/en.json:167-210]()
- [src/apps/comic_gen/models.py:234-244]()
- [src/apps/comic_gen/pipeline.py:73-90]()

### Diagram: Model Catalog and Provider Resolution

```mermaid
graph TD
    subgraph "Frontend (Next.js)"
        A[modelCatalog.json] -- "legacy_model_ids" --> B(Legacy Model ID)
        A -- "families" --> C(Canonical Model ID)
        D[Frontend UI] --> B
        D --> C
        D -- "SelectionGroup/VisibilitySurface" --> E[Model Selection Logic]
    end

    subgraph "Backend (Python FastAPI)"
        F[config/model_catalog/*.yaml] --> G[model_catalog.json]
        G -- "canonical_model_settings" --> H[models.py::ModelSettings]
        H -- "ProviderBackend enum" --> I[models.py::ProviderRoutingConfig]
        J[utils/provider_registry.py::resolve_provider_backend] -- "Uses I" --> K[Provider Adapter (e.g., wanx, kling)]
        K -- "media ref transport" --> L[utils/provider_media.py]
        L -- "OSS Object Key / signed URL" --> M[utils/oss_utils.py::OSSImageUploader]
    end

    B -- "resolves to" --> C
    C -- "used by" --> H
    H -- "configures" --> J
    J -- "dispatches to" --> K
    K -- "handles media via" --> L
    L -- "interacts with" --> M

    style A fill:#f9f,stroke:#333,stroke-width:2px
    style B fill:#eee,stroke:#333,stroke-width:1px
    style C fill:#eee,stroke:#333,stroke-width:1px
    style D fill:#f9f,stroke:#333,stroke-width:2px
    style E fill:#f9f,stroke:#333,stroke-width:2px
    style F fill:#ccf,stroke:#333,stroke-width:2px
    style G fill:#ccf,stroke:#333,stroke-width:2px
    style H fill:#ccf,stroke:#333,stroke-width:2px
    style I fill:#ccf,stroke:#333,stroke-width:2px
    style J fill:#ccf,stroke:#333,stroke-width:2px
    style K fill:#ccf,stroke:#333,stroke-width:2px
    style L fill:#ccf,stroke:#333,stroke-width:2px
    style M fill:#ccf,stroke:#333,stroke-width:2px
```
Sources:
- [config/model_catalog/generated/model_catalog.json:2-42]()
- [config/model_catalog/generated/model_catalog.json:46-59]()
- [config/model_catalog/generated/model_catalog.json:92-100]()
- [config/model_catalog/generated/model_catalog.json:140-148]()
- [config/model_catalog/generated/model_catalog.json:188-199]()
- [src/apps/comic_gen/models.py:107-110]()
- [src/apps/comic_gen/pipeline.py:20-20]()
- [src/apps/comic_gen/api.py:144-144]()