<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 9 Model Hub · fetched 2026-11-19 -->

# Model Hub

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mlx-server/Sources/MLXServer/ReasoningSplitter.swift](mlx-server/Sources/MLXServer/ReasoningSplitter.swift)
- [mlx-server/Sources/MLXServer/TokenizerAdapter.swift](mlx-server/Sources/MLXServer/TokenizerAdapter.swift)
- [web-app/src/components/ai-elements/reasoning.tsx](web-app/src/components/ai-elements/reasoning.tsx)
- [web-app/src/components/ui/hover-card.tsx](web-app/src/components/ui/hover-card.tsx)
- [web-app/src/components/ui/switch.tsx](web-app/src/components/ui/switch.tsx)
- [web-app/src/containers/DownloadButton.tsx](web-app/src/containers/DownloadButton.tsx)
- [web-app/src/containers/MlxModelDownloadAction.tsx](web-app/src/containers/MlxModelDownloadAction.tsx)
- [web-app/src/containers/ModelDownloadAction.tsx](web-app/src/containers/ModelDownloadAction.tsx)
- [web-app/src/containers/ModelInfoHoverCard.tsx](web-app/src/containers/ModelInfoHoverCard.tsx)
- [web-app/src/hooks/__tests__/useModelSources.test.ts](web-app/src/hooks/__tests__/useModelSources.test.ts)
- [web-app/src/hooks/useModelSources.ts](web-app/src/hooks/useModelSources.ts)
- [web-app/src/lib/modelCompatibility.ts](web-app/src/lib/modelCompatibility.ts)
- [web-app/src/routes/hub/$modelId.tsx](web-app/src/routes/hub/$modelId.tsx)
- [web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts](web-app/src/routes/hub/__tests__/huggingface-conversion.test.ts)
- [web-app/src/routes/hub/index.tsx](web-app/src/routes/hub/index.tsx)
- [web-app/src/services/__tests__/models.test.ts](web-app/src/services/__tests__/models.test.ts)

</details>



The Model Hub is Jan's centralized interface for discovering, searching, and downloading AI models. It aggregates models from a curated catalog and HuggingFace, displays model variants and quantizations, validates hardware compatibility via system resource estimation, and manages downloads through the service layer.

For detailed information on catalog fetching, metadata conversion, quantization selection, and caching, see [Model Discovery and Catalog](#9.1). For details on the download manager, file validation, and import flows, see [Model Download and Import](#9.2).

## Overview

The Model Hub exposes a React-router-driven interface `[web-app/src/routes/hub/index.tsx]()` that interacts with the Zustand state store `[web-app/src/hooks/useModelSources.ts]()` and the `DefaultModelsService` `[web-app/src/services/models/default.ts]()`. It bridges remote model registries with local runtime engines.

```mermaid
graph TB
    subgraph "Code Entity Space"
        HubRoute["HubContent<br/>web-app/src/routes/hub/index.tsx"]
        ModelDetailRoute["HubModelDetailContent<br/>web-app/src/routes/hub/$modelId.tsx"]
        ModelSourcesStore["useModelSources<br/>web-app/src/hooks/useModelSources.ts"]
        ModelsService["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        HoverCard["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
    end

    HubRoute --> ModelSourcesStore
    ModelDetailRoute --> ModelSourcesStore
    ModelSourcesStore --> ModelsService
    HubRoute --> HoverCard
```
**Model Hub Architecture**

Sources: [web-app/src/routes/hub/index.tsx:100-111](), [web-app/src/hooks/useModelSources.ts:16-46]()

## Model Discovery and Catalog

The Model Hub catalogs models from remote JSON endpoints and allows direct querying of HuggingFace repositories. Models include multi-variant quantizations (GGUF), MLX safetensors shards, and multimodal projectors (`mmproj`). 

For complete details on how catalogs are fetched, parsed, and cached, see [Model Discovery and Catalog](#9.1).

Sources: [web-app/src/services/__tests__/models.test.ts:54-78](), [web-app/src/hooks/useModelSources.ts:22-46]()

## Model Compatibility and Hardware Fit

Before initiating a download, the Model Hub evaluates whether a selected model variant will fit into available system RAM and VRAM. The `ModelInfoHoverCard` component `[web-app/src/containers/ModelInfoHoverCard.tsx]()` utilizes `estimateModelFit` `[web-app/src/lib/modelCompatibility.ts]()` to categorize models into compatibility tiers (`green`, `yellow`, `red`, or `unknown`).

```mermaid
graph TB
    subgraph "Code Entity Space"
        HoverCard["ModelInfoHoverCard<br/>web-app/src/containers/ModelInfoHoverCard.tsx"]
        ModelCompat["estimateModelFit<br/>web-app/src/lib/modelCompatibility.ts"]
        HardwareHook["useHardware<br/>web-app/src/hooks/useHardware.ts"]
        ModelSources["useModelSources<br/>web-app/src/hooks/useModelSources.ts"]
    end

    HoverCard --> HardwareHook
    HoverCard --> ModelCompat
    ModelSources --> HoverCard
```
**Hardware Fit Estimation Pipeline**

Sources: [web-app/src/containers/ModelInfoHoverCard.tsx:71-92](), [web-app/src/lib/modelCompatibility.ts:84-124]()

## Model Download and Import

Model downloads are coordinated via specialized UI action components such as `DownloadButtonPlaceholder` `[web-app/src/containers/DownloadButton.tsx]()`, `MlxModelDownloadAction` `[web-app/src/containers/MlxModelDownloadAction.tsx]`, and `ModelDownloadAction` `[web-app/src/containers/ModelDownloadAction.tsx]()`. These components interface with engine import routines and download stores to track progress and verify file integrity.

For complete details on the Rust download manager, progress events, GGUF/SHA256 validation, and local imports, see [Model Download and Import](#9.2).

```mermaid
graph TB
    subgraph "Code Entity Space"
        DownloadBtn["DownloadButtonPlaceholder<br/>web-app/src/containers/DownloadButton.tsx"]
        MlxDownload["MlxModelDownloadAction<br/>web-app/src/containers/MlxModelDownloadAction.tsx"]
        StandardDownload["ModelDownloadAction<br/>web-app/src/containers/ModelDownloadAction.tsx"]
        ModelsService["DefaultModelsService<br/>web-app/src/services/models/default.ts"]
        EngineManager["EngineManager<br/>@janhq/core"]
    end

    DownloadBtn --> ModelsService
    StandardDownload --> ModelsService
    MlxDownload --> EngineManager
```
**Download Action Routing**

Sources: [web-app/src/containers/DownloadButton.tsx:27-163](), [web-app/src/containers/MlxModelDownloadAction.tsx:16-170](), [web-app/src/containers/ModelDownloadAction.tsx:15-102]()

## Child Pages
- [Model Discovery and Catalog](#9.1) — Detail how models are fetched from the catalog and HuggingFace, including metadata conversion, quant/variant selection, hardware fit estimation, and the caching strategy.
- [Model Download and Import](#9.2) — Explain the Rust download manager, progress tracking and events, file validation (GGUF metadata, SHA256), download error handling, and the import flow for URL-based and local file imports.

---

