<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page Model List & Model Selector · fetched 2026-11-16 -->

# Model List & Model Selector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs](crates/api_clients/artcraft/artcraft_client/src/datatypes/common_enums/generation/api_client_generation_provider.rs)
- [crates/schema/public/enums/src/common/generation_provider.rs](crates/schema/public/enums/src/common/generation_provider.rs)
- [crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs](crates/service/web/storyteller_web/src/http_server/endpoints/media_files/upload/common_utils/try_parse_generation_provider.rs)
- [frontend/apps/artcraft-webapp/public/images/services/minimax.svg](frontend/apps/artcraft-webapp/public/images/services/minimax.svg)
- [frontend/libs/api-enums/src/lib/common/generation_provider.ts](frontend/libs/api-enums/src/lib/common/generation_provider.ts)
- [frontend/libs/common/src/lib/enums/GenerationProvider.ts](frontend/libs/common/src/lib/enums/GenerationProvider.ts)
- [frontend/libs/components/model-selector/src/index.ts](frontend/libs/components/model-selector/src/index.ts)
- [frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts](frontend/libs/components/model-selector/src/lib/classy-model-selector-store.ts)
- [frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts](frontend/libs/components/model-selector/src/lib/defaultModelForPage.ts)
- [frontend/libs/components/model-selector/src/lib/model-pages.ts](frontend/libs/components/model-selector/src/lib/model-pages.ts)
- [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx](frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx)
- [frontend/libs/components/model-selector/src/lib/provider-icons.tsx](frontend/libs/components/model-selector/src/lib/provider-icons.tsx)
- [frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx](frontend/libs/components/promptbox/src/lib/ImagePromptRow.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx](frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx)
- [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx](frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx)
- [frontend/libs/components/promptbox/src/lib/promptStore.ts](frontend/libs/components/promptbox/src/lib/promptStore.ts)
- [frontend/libs/model-list/src/index.ts](frontend/libs/model-list/src/index.ts)
- [frontend/libs/model-list/src/lib/classes/ImageModel.ts](frontend/libs/model-list/src/lib/classes/ImageModel.ts)
- [frontend/libs/model-list/src/lib/classes/Model.ts](frontend/libs/model-list/src/lib/classes/Model.ts)
- [frontend/libs/model-list/src/lib/classes/Object3DModel.ts](frontend/libs/model-list/src/lib/classes/Object3DModel.ts)
- [frontend/libs/model-list/src/lib/classes/VideoModel.ts](frontend/libs/model-list/src/lib/classes/VideoModel.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreator.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIconForId.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelCreatorIcons.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelDescriptions.ts)
- [frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts](frontend/libs/model-list/src/lib/classes/metadata/ModelFamilies.ts)
- [frontend/libs/model-list/src/lib/legacy/ModelConfig.ts](frontend/libs/model-list/src/lib/legacy/ModelConfig.ts)
- [frontend/libs/model-list/src/lib/lists/AllModels.ts](frontend/libs/model-list/src/lib/lists/AllModels.ts)
- [frontend/libs/model-list/src/lib/lists/AllModelsById.ts](frontend/libs/model-list/src/lib/lists/AllModelsById.ts)
- [frontend/libs/model-list/src/lib/lists/ImageModels.ts](frontend/libs/model-list/src/lib/lists/ImageModels.ts)
- [frontend/libs/model-list/src/lib/lists/Object3DModels.ts](frontend/libs/model-list/src/lib/lists/Object3DModels.ts)
- [frontend/libs/model-list/src/lib/lists/VideoModels.ts](frontend/libs/model-list/src/lib/lists/VideoModels.ts)
- [frontend/libs/omni-gen/src/index.ts](frontend/libs/omni-gen/src/index.ts)
- [frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts](frontend/libs/omni-gen/src/lib/omni-gen-hooks.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueImageToVideo.ts)
- [frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts](frontend/libs/tauri-api/src/lib/enqueue/EnqueueTextToImage.ts)
- [frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts](frontend/libs/tauri-api/src/lib/sora/SoraImageRemix.ts)

</details>



The `model-list` and `model-selector` libraries (`frontend/libs/model-list` and `frontend/libs/components/model-selector`) provide the client-side class hierarchy, catalogs, capability metadata, creator icons, and page-specific selection hooks that power generation workflows across the frontend monorepo [frontend/libs/model-list/src/index.ts:1-29](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:1-155](). 

---

## 1. Model Class Hierarchy

To overcome Vite minification and class-name mangling issues in production bundles, models rely on a base `Model` class paired with typed subclasses (`ImageModel`, `VideoModel`, `Object3DModel`, `SplatModel`) that carry a explicit string discriminant property (`kind`) [frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-15]().

```mermaid
graph TD
    Model["Model (Base Class)"] --> ImageModel["ImageModel (kind: image_model)"]
    Model --> VideoModel["VideoModel (kind: video_model)"]
    Model --> Object3DModel["Object3DModel (kind: object_3d_model)"]
    Model --> SplatModel["SplatModel (kind: splat_model)"]

    ImageModel --> ImageCatalog["IMAGE_MODELS (ImageModels.ts)"]
    VideoModel --> VideoCatalog["VIDEO_MODELS (VideoModels.ts)"]
    Object3DModel --> Object3DCatalog["OBJECT_3D_MODELS (Object3DModels.ts)"]
    SplatModel --> SplatCatalog["SPLAT_MODELS (SplatModels.ts)"]

    style Model fill:#fff,stroke:#333,stroke-width:2px
    style ImageModel fill:#fff,stroke:#333,stroke-width:2px
    style VideoModel fill:#fff,stroke:#333,stroke-width:2px
    style Object3DModel fill:#fff,stroke:#333,stroke-width:2px
    style SplatModel fill:#fff,stroke:#333,stroke-width:2px
```

*   **`Model`**: The root abstract class that holds shared identity properties: `id`, `tauriId`, `fullName`, `selectorName`, `selectorDescription`, `selectorBadges`, `category`, `creator`, `providers`, `progressBarTime`, and `maxPromptLength`.
*   **`ImageModel`**: Extends `Model` with image generation and editing attributes: `maxGenerationCount`, `defaultGenerationCount`, `canEditImages`, `usesInpaintingMask`, `canUseImagePrompt`, `maxImagePromptCount`, `canTextToImage`, `canEditAngles`, `canChangeResolution`, `canChangeAspectRatio`, and aspect ratio/resolution option lists [frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-63]().
*   **`VideoModel`**: Extends `Model` with video generation metadata: `startFrame`, `endFrame`, `requiresImage`, `textToVideoSupported`, `generateWithSound`, `durationOptions`, `resolutionOptions`, and `sizeOptions` [frontend/libs/model-list/src/lib/classes/VideoModel.ts:1-146]().
*   **`Object3DModel` & `SplatModel`**: Manage 3D assets and Gaussian splatting generation configurations.

Sources:
- `frontend/libs/model-list/src/lib/classes/ImageModel.ts:10-63`
- `frontend/libs/model-list/src/lib/classes/VideoModel.ts:1-229`
- `frontend/libs/model-list/src/index.ts:1-30`

---

## 2. Model Catalogs & Metadata Mapping

Concrete model instances are statically declared in feature-specific listing modules and aggregated into central registries [frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-37](), [frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-39]().

```mermaid
graph TD
    TextPrompt["Text-to-Image UI Input"] --> ImageModelClass["ImageModel Class Instance"]
    VideoPrompt["Video Generation UI Input"] --> VideoModelClass["VideoModel Class Instance"]
    
    ImageModelClass --> ImageList["IMAGE_MODELS (ImageModels.ts)"]
    VideoModelClass --> VideoList["VIDEO_MODELS (VideoModels.ts)"]
    
    ImageList --> AllModelsRegistry["AllModels.ts (ALL_MODELS)"]
    VideoList --> AllModelsRegistry
    
    AllModelsRegistry --> SelectorStore["Model Selector & Pages (model-selectors-for-pages.tsx)"]

    style TextPrompt fill:#fff,stroke:#333,stroke-width:2px
    style VideoPrompt fill:#fff,stroke:#333,stroke-width:2px
    style ImageModelClass fill:#fff,stroke:#333,stroke-width:2px
    style VideoModelClass fill:#fff,stroke:#333,stroke-width:2px
    style ImageList fill:#fff,stroke:#333,stroke-width:2px
    style VideoList fill:#fff,stroke:#333,stroke-width:2px
    style AllModelsRegistry fill:#fff,stroke:#333,stroke-width:2px
    style SelectorStore fill:#fff,stroke:#333,stroke-width:2px
```

*   **`IMAGE_MODELS`**: Contains definitions for models such as Grok (`grok_image`), Midjourney (`midjourney`), Flux Pro 1.1 Ultra (`flux_pro_1_1_ultra`), and Nano Banana (`nano_banana`) [frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-200]().
*   **`VIDEO_MODELS`**: Contains definitions for video generators like Grok Video (`grok_video`), Kling 1.6 Pro (`kling_1_6_pro`), and Kling 3.0 Standard (`kling_3p0_standard`) [frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-193]().
*   **`ModelTag` & `ModelCreator`**: Enums used to classify model capabilities and publishers (e.g., `ModelCreator.BlackForestLabs`, `ModelTag.InstructiveEdit`) [frontend/libs/model-list/src/lib/lists/ImageModels.ts:3-4]().

Sources:
- `frontend/libs/model-list/src/lib/lists/ImageModels.ts:11-200`
- `frontend/libs/model-list/src/lib/lists/VideoModels.ts:6-193`
- `frontend/libs/model-list/src/index.ts:1-30`

---

## 3. Model Creator Icons & Branding

The UI renders publisher badges and creator logos next to model options using mapping functions [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-39](). 
*   **`ModelCreator`**: Enumerates underlying creators (Grok, Midjourney, BlackForestLabs, Google, Kling, etc.).
*   **`getCreatorListIcon`**: Resolves an SVG icon or React component for a given `ModelCreator` instance, falling back to generic category icons (`ImageIcon`, `FilmIcon`, `BoxIcon`) when needed [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-50]().

Sources:
- `frontend/libs/model-list/src/index.ts:1-30`
- `frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:31-50`

---

## 4. Model Selector Stores & Page Subsetting

Because backend omni-generation endpoints do not hold UI-specific capability flags, the frontend maintains capability filtering hooks in `model-selectors-for-pages.tsx` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:52-61]().

### Page-Specific Builders & Hooks
*   **`buildTextToImagePageList` / `useTextToImagePageModelList`**: Filters `IMAGE_MODELS` where `canTextToImage` is true [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:63-67](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:127-130]().
*   **`buildCanvas2dPageList` / `useCanvas2dPageModelList`**: Selects models supporting image editing or tagged with `ModelTag.InstructiveEdit` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:69-77](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:132-135]().
*   **`buildImageEditorPageList` / `useImageEditorPageModelList`**: Isolates models with `canEditImages === true` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:87-91](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:142-145]().
*   **`buildImageToVideoPageList` / `useImageToVideoPageModelList`**: Filters video models, omitting specialized utilities like `switch_x` [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:99-105](), [frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:152-155]().

PromptBox components (`PromptBoxVideo`, `PromptBoxImage`, `PromptBox2D`, `PromptBox3D`, `PromptBoxEdit`) accept an optional `modelSelector` React node slot to render these filtered selectors directly into the generation toolbar [frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:100-116](), [frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:53-56](), [frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:62-65](), [frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:129-130](), [frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:70-72]().

Sources:
- `frontend/libs/components/model-selector/src/lib/model-selectors-for-pages.tsx:1-156`
- `frontend/libs/components/promptbox/src/lib/PromptBoxVideo.tsx:100-116`
- `frontend/libs/components/promptbox/src/lib/PromptBox2D.tsx:53-56`
- `frontend/libs/components/promptbox/src/lib/PromptBoxImage.tsx:62-65`
- `frontend/libs/components/promptbox/src/lib/PromptBox3D.tsx:129-130`
- `frontend/libs/components/promptbox/src/lib/PromptBoxEdit.tsx:70-72`

---

