<!-- source: DeepWiki mcp.deepwiki.com · repo linshenkx/prompt-optimizer · extra page Image Mode Workspaces · fetched 2026-11-19 -->

# Image Mode Workspaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/workspace/image-reference-prompt-optimization/README.md](docs/workspace/image-reference-prompt-optimization/README.md)
- [docs/workspace/image-reference-prompt-optimization/fusion-style-migration-design.md](docs/workspace/image-reference-prompt-optimization/fusion-style-migration-design.md)
- [packages/core/src/services/template/default-templates/image-prompt-migration/migration.ts](packages/core/src/services/template/default-templates/image-prompt-migration/migration.ts)
- [packages/core/src/services/template/default-templates/image-prompt-migration/migration_en.ts](packages/core/src/services/template/default-templates/image-prompt-migration/migration_en.ts)
- [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts](packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts)
- [packages/ui/src/components/TestInputSection.vue](packages/ui/src/components/TestInputSection.vue)
- [packages/ui/src/components/image-mode/ImageModeSelector.vue](packages/ui/src/components/image-mode/ImageModeSelector.vue)
- [packages/ui/src/components/image-mode/ImageTokenUsage.vue](packages/ui/src/components/image-mode/ImageTokenUsage.vue)
- [packages/ui/src/components/variable/TemporaryVariablesPanel.vue](packages/ui/src/components/variable/TemporaryVariablesPanel.vue)
- [packages/ui/src/composables/image/useImageGeneration.ts](packages/ui/src/composables/image/useImageGeneration.ts)
- [packages/ui/src/i18n/locales/en-US/image.ts](packages/ui/src/i18n/locales/en-US/image.ts)
- [packages/ui/src/i18n/locales/zh-CN/image.ts](packages/ui/src/i18n/locales/zh-CN/image.ts)
- [packages/ui/src/i18n/locales/zh-TW/image.ts](packages/ui/src/i18n/locales/zh-TW/image.ts)
- [packages/ui/src/services/ImageStyleExtractor.ts](packages/ui/src/services/ImageStyleExtractor.ts)
- [packages/ui/tests/integration/image-generation.spec.ts](packages/ui/tests/integration/image-generation.spec.ts)
- [packages/ui/tests/unit/components/ImageTokenUsage.spec.ts](packages/ui/tests/unit/components/ImageTokenUsage.spec.ts)
- [packages/ui/tests/unit/components/TemporaryVariablesPanel.spec.ts](packages/ui/tests/unit/components/TemporaryVariablesPanel.spec.ts)
- [packages/ui/tests/unit/composables/useImageGeneration.spec.ts](packages/ui/tests/unit/composables/useImageGeneration.spec.ts)
- [packages/ui/tests/unit/image/image-image2image-reference-guards.spec.ts](packages/ui/tests/unit/image/image-image2image-reference-guards.spec.ts)
- [packages/ui/tests/unit/services/ImageStyleExtractor.reference-migration.spec.ts](packages/ui/tests/unit/services/ImageStyleExtractor.reference-migration.spec.ts)
- [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts](packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts)

</details>



**Purpose**: This document details the Image Mode workspaces within the Prompt Optimizer application, covering generation workflows for Text2Image, Image2Image, and Multi-Image, upload handling, variable integration, input validation guards, input normalizers, reference style extraction, token usage rendering, and provider-specific adapter behaviors.

**Scope**: Explores UI components (`ImageText2ImageWorkspace`, `ImageImage2ImageWorkspace`, `ImageMultiImageWorkspace`, `ImageModeSelector`, `ImageTokenUsage`), core service coordination (`ImageService`), session stores (`useImageText2ImageSession`, `useImageImage2ImageSession`), style extraction (`ImageStyleExtractor.ts`), generation composables (`useImageGeneration.ts`), and concrete provider adapters (`OpenAIImageAdapter`, `SeedreamImageAdapter`, `GeminiImageAdapter`, `DashScopeImageAdapter`, `OpenRouterImageAdapter`).

Sources: [packages/core/src/services/image/service.ts:1-48](), [packages/core/src/services/image/types.ts:90-121](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-33](), [packages/ui/src/composables/image/useImageGeneration.ts:1-73](), [packages/ui/src/services/ImageStyleExtractor.ts:1-43]()

---

## 1. Overview and Architecture

Image Mode workspaces provide a split-pane user interface where text prompt optimization and variable substitution occur on one side, and image parameter configuration, execution controls, and multi-variant testing grids occur on the other. 

The architecture bridges user-facing workspace components (`ImageModeSelector.vue`, `ImageTokenUsage.vue`) with the core service layer (`ImageService` and `ImageModelManager`) and provider adapters via a registry pattern, managing state through dedicated Pinia stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) and offloading large binary image assets to the `ImageStorageService`.

Title: "Image Mode Component and Code Entity Architecture"
```mermaid
graph TB
    subgraph "UI Layer Workspaces & Stores"
        T2I["ImageText2ImageWorkspace"]
        I2I["ImageImage2ImageWorkspace"]
        M2I["ImageMultiImageWorkspace"]
        ModeSel["ImageModeSelector (ImageModeSelector.vue:34)"]
        TokenUsage["ImageTokenUsage (ImageTokenUsage.vue:42)"]
        StoreT2I["useImageText2ImageSession (useImageText2ImageSession.ts:147)"]
        StoreI2I["useImageImage2ImageSession (useImageImage2ImageSession.ts:154)"]
        StoreM2I["useImageMultiImageSession (session-manager.spec.ts:9)"]
    end
    
    subgraph "Core Service Layer"
        ImageSvc["ImageService (service.ts:28)"]
        ImgModelMgr["IImageModelManager (types.ts:90)"]
        Normalizer["normalizeImageInputForLlm (input-normalizer.ts:20)"]
        Registry["ImageAdapterRegistry (registry.ts:1)"]
        ImageStorageSvc["IImageStorageService (storage.ts:6)"]
    end

    subgraph "Provider Adapters"
        OpenAI["OpenAIImageAdapter (openai.ts:26)"]
        Seedream["SeedreamImageAdapter (seedream.ts:13)"]
        Gemini["GeminiImageAdapter (gemini.ts:1)"]
        Dashscope["DashScopeImageAdapter (dashscope.ts:55)"]
        OpenRouter["OpenRouterImageAdapter (openrouter.ts:76)"]
    end

    T2I --> ModeSel
    T2I --> TokenUsage
    I2I --> StoreI2I
    M2I --> StoreM2I
    T2I --> StoreT2I
    StoreT2I --> ImageSvc
    StoreI2I --> ImageSvc
    StoreM2I --> ImageSvc
    
    ImageSvc --> ImgModelMgr
    ImageSvc --> Normalizer
    ImageSvc --> Registry
    ImageSvc --> ImageStorageSvc
    
    Registry --> OpenAI
    Registry --> Seedream
    Registry --> Gemini
    Registry --> Dashscope
    Registry --> OpenRouter
```

Sources: [packages/core/src/services/image/service.ts:28-47](), [packages/core/src/services/image/input-normalizer.ts:1-28](), [packages/core/src/services/image/adapters/registry.ts:1-15](), [packages/core/src/services/image/adapters/openai.ts:26-32](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:147-155](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:154-162](), [packages/ui/src/components/image-mode/ImageModeSelector.vue:34-40](), [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-85]()

---

## 2. Workspace Components, Session Stores and Upload Handling

Image workspaces enforce strict typing and separation of concerns across sub-modes via `ImageModeSelector` [packages/ui/src/components/image-mode/ImageModeSelector.vue:34-75]():
- **ImageText2ImageWorkspace**: Restricts requests to text-to-image payloads via `Text2ImageRequest` types where `inputImage` is explicitly disallowed (`never`) [packages/core/src/services/image/types.ts:100-105]().
- **ImageImage2ImageWorkspace**: Enforces single-image input via `Image2ImageRequest` where `inputImage` is required [packages/core/src/services/image/types.ts:107-111]().
- **ImageMultiImageWorkspace**: Enforces multi-image arrays via `MultiImageGenerationRequest` requiring at least two input images [packages/core/src/services/image/types.ts:113-118]().

### Upload Handling & Constraints
- **Base64 Validation**: Uploaded attachments are converted to Base64 strings. The system rejects URL-based references (`url` strings) in input images to avoid remote fetching vectors, throwing `IMAGE_ERROR_CODES.INPUT_IMAGE_URL_NOT_SUPPORTED` [packages/core/src/services/image/service.ts:123-127](). The `normalizeImageSourceToPayload` utility handles conversion of data URLs and remote URLs into `ImagePayload` objects, which contain the base64 data and MIME type [packages/ui/src/utils/image-asset-storage.ts:131-145]().
- **MIME Type Enforcement**: Supported image MIME types are restricted to standard formats (`image/png`, `image/jpeg`), with missing types defaulting to `image/png` [packages/core/src/services/image/adapters/openai.ts:149-152](). The `inferMimeTypeFromBytes` function attempts to determine the MIME type from image bytes if not explicitly provided [packages/ui/src/utils/image-asset-storage.ts:28-79]().
- **Session State Isolation**: Each sub-mode manages temporary variables and layout configurations (such as multi-column testing grids up to 4 columns) independently within Pinia stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-102](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:73-106](). `TemporaryVariablesPanel` manages local variable inputs and quick variable additions [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]().
- **Image Persistence**: `persistImagePayloadAsAssetId` saves image payloads to the `IImageStorageService` (e.g., IndexedDB) and returns a stable asset ID. This prevents bloating session snapshots with raw base64 data [packages/ui/src/utils/image-asset-storage.ts:208-233](). The `normalizeRuntimeImageResult` function in `useImageGeneration` ensures that generated images are persisted and their base64 data is stored, while the session only holds references [packages/ui/src/composables/image/useImageGeneration.ts:19-71]().

Sources: [packages/core/src/services/image/service.ts:116-170](), [packages/core/src/services/image/types.ts:100-118](), [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-102](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:73-106](), [packages/ui/src/utils/image-asset-storage.ts:131-145](), [packages/ui/src/utils/image-asset-storage.ts:28-79](), [packages/ui/src/utils/image-asset-storage.ts:208-233](), [packages/ui/src/composables/image/useImageGeneration.ts:19-71](), [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]()

---

## 3. Core Service Layer, Validation Pipeline and Input Normalizer

`ImageService` coordinates request validation, parameter overrides, and adapter execution [packages/core/src/services/image/service.ts:34-80](). 

Title: "Validation and Normalization Workflow"
```mermaid
graph TD
    Req["ImageRequest (service.ts:49)"] --> CheckArr{"inputImages.length > 1?"}
    CheckArr -->|Yes| ValMulti["ImageService.validateMultiImageRequest (service.ts:152)"]
    CheckArr -->|No| CheckSingle{"inputImage present?"}
    CheckSingle -->|Yes| ValI2I["ImageService.validateImage2ImageRequest (service.ts:116)"]
    CheckSingle -->|No| ValT2I["ImageService.validateText2ImageRequest (service.ts:82)"]

    ValMulti --> Norm["normalizeImageInputsForLlm (input-normalizer.ts:27)"]
    ValI2I --> NormSingle["normalizeImageInputForLlm (input-normalizer.ts:26)"]
    ValT2I --> Exec["IImageProviderAdapter.generate (types.ts:178)"]
    Norm --> Exec
    NormSingle --> Exec
```

Sources: [packages/core/src/services/image/service.ts:49-171](), [packages/core/src/services/image/input-normalizer.ts:20-28](), [packages/core/src/services/image/types.ts:176-180]()

### Key Validation Rules and Guards
- **Text-to-Image Guard**: `validateText2ImageRequest` checks for unexpected `inputImage` or `inputImages` parameters, throwing `IMAGE_ERROR_CODES.TEXT2IMAGE_INPUT_IMAGE_NOT_ALLOWED` if present [packages/core/src/services/image/service.ts:82-91]().
- **Multi-Image Guard**: `validateMultiImageRequest` verifies that `inputImages` contains at least two items, throwing `IMAGE_ERROR_CODES.MULTI_IMAGE_AT_LEAST_TWO_REQUIRED` if fewer are supplied [packages/core/src/services/image/service.ts:152-157]().
- **Input Normalizer**: `normalizeImageInputForLlm` processes base64 strings and MIME types, estimating byte sizes and ensuring compliance with LLM payload structures [packages/core/src/services/image/input-normalizer.ts:20-28]().
- **Composables Integration**: `useImageGeneration` wraps service calls (`generateText2Image`, `generateImage2Image`, `generateMultiImage`) and handles asynchronous image runtime result normalization [packages/ui/src/composables/image/useImageGeneration.ts:19-71](). It also provides validation functions like `validateText2ImageRequest`, `validateImage2ImageRequest`, and `validateMultiImageRequest` for UI-level checks [packages/ui/src/composables/image/useImageGeneration.ts:149-162]().

Sources: [packages/core/src/services/image/service.ts:82-171](), [packages/core/src/services/image/input-normalizer.ts:20-28](), [packages/ui/src/composables/image/useImageGeneration.ts:19-147](), [packages/ui/src/composables/image/useImageGeneration.ts:149-162]()

---

## 4. Style Extraction and Reference Prompt Processing

Image workspaces provide advanced reference image analysis and style migration via `ImageStyleExtractor.ts` [packages/ui/src/services/ImageStyleExtractor.ts:1-43]().

Title: "Reference Prompt Extraction & Migration Flow"
```mermaid
graph TD
    Start["User provides reference image"] --> CheckMode{"Mode: migrate or replicate?"}
    CheckMode -->|migrate| TplMigrate["Load image-prompt-migration template (migration.ts)"]
    CheckMode -->|replicate| TplComp["Load image-prompt-from-reference-image template (image-prompt-composition.ts)"]
    TplMigrate --> Proc["TemplateProcessor.processTemplate (processor.ts:1)"]
    TplComp --> Proc
    Proc --> Understand["imageUnderstandingService.understand (ImageStyleExtractor.ts:73)"]
    Understand --> Norm["normalizeReferencePromptPreview (ImageStyleExtractor.ts:128)"]
    Norm --> Preview["Return ReferencePromptPreview (ImageStyleExtractor.ts:15)"]
```

Sources: [packages/ui/src/services/ImageStyleExtractor.ts:42-156](), [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:1-40]()

### Key Extraction Functions
- `resolveReferencePromptPreview`: Orchestrates prompt building and multimodal understanding against an image model configuration to generate structured JSON prompt previews [packages/ui/src/services/ImageStyleExtractor.ts:42-95]().
- **Template Contracts**: Utilizes built-in templates (`image-prompt-from-reference-image` and `image-prompt-migration`) enforcing strict adherence to double-brace variable placeholders (`{{variableName}}`) and structured JSON outputs [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:14-81](). The `imagePromptCompositionTemplate` is used for replication-first generation, focusing on translating the reference image accurately [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:13-28](). The `imagePromptMigrationTemplate` is used for style migration when an original prompt exists, aiming to integrate the prompt's content into the reference image's style [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:41-67]().
- **Variable Normalization**: `normalizeReferencePromptPreview` parses the model's JSON response, normalizes variable names, and constrains the number of variables to `MAX_REFERENCE_DIALOG_VARIABLES` to prevent UI overload [packages/ui/src/services/ImageStyleExtractor.ts:128-156](). It also ensures that variable names are valid using `isValidVariableName` [packages/ui/src/services/ImageStyleExtractor.ts:162-164]().

Sources: [packages/ui/src/services/ImageStyleExtractor.ts:42-156](), [packages/core/tests/unit/template/image-reference-prompt-contracts.test.ts:14-81](), [packages/ui/src/services/ImageStyleExtractor.ts:162-164]()

---

## 5. Token Usage and Generation Details Rendering

The `ImageTokenUsage` component (`ImageTokenUsage.vue`) provides real-time visibility into token metrics, pricing tiers, aspect ratios, and inference durations [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42]().

Title: "Token Usage and Metadata Rendering Pipeline"
```mermaid
graph TD
    Props["ImageTokenUsage props (ImageTokenUsage.vue:75)"] --> NormUsage["normalizeUsage (ImageTokenUsage.vue:163)"]
    Props --> Dimensions["toDimensions & toNormalizedInputImageInfo (ImageTokenUsage.vue:129)"]
    NormUsage --> Overview["Render Token Overview (ImageTokenUsage.vue:4)"]
    Dimensions --> Details["Render Details Section & Pricing Tier (ImageTokenUsage.vue:10)"]
```

Sources: [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-176]()

- **Token Normalization**: Automatically scans and normalizes token consumption metrics across different provider payloads (such as `promptTokenCount`, `promptTokens`, `inputTokenCount`) [packages/ui/src/components/image-mode/ImageTokenUsage.vue:163-180]().
- **Pricing Tier Calculation**: Derives scaling multipliers based on maximum dimension thresholds (`sizeMultiplier` function) [packages/ui/src/components/image-mode/ImageTokenUsage.vue:101-105]().

Sources: [packages/ui/src/components/image-mode/ImageTokenUsage.vue:42-180]()

---

## 6. Provider Adapters and Advanced Features

Image providers implement `IImageProviderAdapter` via abstract base adapters.

### OpenAI Adapter & Parameter Quirks
- **Multi-Image Edit Support**: `OpenAIImageAdapter` serializes multiple input images into chat completion parts or edit payloads [packages/core/src/services/image/adapters/openai.ts:60-64]().
- **Response Format Handling**: Dynamically manages or omits `response_format` and batch parameters to prevent conflicts with specific model parameter definitions [packages/core/src/services/image/adapters/openai.ts:27-28]().

### Additional Provider Adapters
- **SeedreamImageAdapter**: Supports Doubao Seedream models (`doubao-seedream-4-0-250828`, `doubao-seedream-5-0-lite-260128`) with size constraints and watermark flags [packages/core/src/services/image/adapters/seedream.ts:13-79]().
- **GeminiImageAdapter**: Uses `@google/genai` to support multimodal generation and editing across models like `gemini-3.1-flash-image` [packages/core/src/services/image/adapters/gemini.ts:1-52]().
- **DashScopeImageAdapter**: Connects to Alibaba Cloud DashScope for Qwen image models (`qwen-image-3.0-pro`, `qwen-image-edit`) [packages/core/src/services/image/adapters/dashscope.ts:55-108]().
- **OpenRouterImageAdapter**: Queries OpenRouter API endpoints to dynamically discover models supporting `output_modalities: ['image']` [packages/core/src/services/image/adapters/openrouter.ts:76-120]().

Sources: [packages/core/src/services/image/adapters/openai.ts:26-96](), [packages/core/src/services/image/adapters/seedream.ts:13-79](), [packages/core/src/services/image/adapters/gemini.ts:36-52](), [packages/core/src/services/image/adapters/dashscope.ts:55-108](), [packages/core/src/services/image/adapters/openrouter.ts:76-120]()

---

## 7. Session Management, Persistence, and Storage

Image workspaces integrate with Pinia session stores (`useImageText2ImageSession`, `useImageImage2ImageSession`) and `ImageStorageService` to handle binary attachments efficiently [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-38]().

- **Storage Separation**: Large base64 payloads are offloaded to IndexedDB or Electron file stores through `ImageStorageService`, while sessions retain lightweight `ImageRef` references to avoid bloating state snapshots [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:93-144](). The `ImageStorageService` uses a structured schema for efficient metadata querying and lazy loading of image data [packages/core/src/services/image/storage.ts:17-20]().
- **Variable Integration**: Temporary variables and prompt templates bind directly to the active session store, ensuring complete isolation across Text2Image and Image2Image modes while maintaining persistence across browser refreshes [packages/ui/src/stores/session/useImageText2ImageSession.ts:72-84](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:80-86](). The `TemporaryVariablesPanel` component provides the UI for managing these variables [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165]().
- **Session Snapshot Integrity**: The `SessionManager` includes logic to repair session snapshots if referenced image assets are missing or if the snapshot itself is too large, preventing data loss and ensuring application stability [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:49-91]().
- **Favorite Asset Maintenance**: Garbage collection utilities ensure that image assets associated with favorite prompts are properly removed when no longer referenced, preventing orphaned data in the image storage [packages/ui/src/utils/favorite-asset-maintenance.ts:39-69]().

Sources: [packages/ui/src/stores/session/useImageText2ImageSession.ts:1-33](), [packages/ui/src/stores/session/useImageImage2ImageSession.ts:1-38](), [packages/core/src/services/image/storage.ts:17-20](), [packages/ui/src/components/variable/TemporaryVariablesPanel.vue:8-165](), [packages/ui/tests/unit/stores/session/image-session-persistence.spec.ts:49-144](), [packages/ui/src/utils/favorite-asset-maintenance.ts:39-69]()

---

