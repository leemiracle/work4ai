<!-- source: DeepWiki mcp.deepwiki.com · repo Anning01/novelvids · extra page Workbench Node Types · fetched 2026-11-12 -->

# Workbench Node Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- web/src/features/workbench/annotation/imageAnnotations.test.ts
- web/src/features/workbench/annotation/imageAnnotations.ts
- web/src/features/workbench/components/AssetDefaultImage.vue
- web/src/features/workbench/components/ImageAnnotationDialog.spec.ts
- web/src/features/workbench/components/ImageAnnotationDialog.vue
- web/src/features/workbench/components/WatermarkSettingsDialog.spec.ts
- web/src/features/workbench/components/WatermarkSettingsDialog.vue
- web/src/features/workbench/components/WorkbenchPromptEditorPanel.vue
- web/src/features/workbench/config/assetConfig.test.ts
- web/src/features/workbench/config/assetConfig.ts
- web/src/features/workbench/config/composerConfig.test.ts
- web/src/features/workbench/config/composerConfig.ts
- web/src/features/workbench/config/watermarkConfig.test.ts
- web/src/features/workbench/config/watermarkConfig.ts
- web/src/features/workbench/nodes/AssetNode.spec.ts
- web/src/features/workbench/nodes/AssetNode.vue
- web/src/features/workbench/nodes/AudioMediaNode.vue
- web/src/features/workbench/nodes/ImageMediaNode.vue
- web/src/features/workbench/nodes/ShotNode.vue
- web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts
- web/src/features/workbench/nodes/VideoComposerNode.spec.ts
- web/src/features/workbench/nodes/VideoComposerNode.vue
- web/src/features/workbench/nodes/VideoMediaNode.vue
- web/src/features/workbench/nodes/WatermarkNode.spec.ts
- web/src/features/workbench/prompt/promptActionRegistry.ts
- web/src/features/workbench/store/workbenchComposer.test.ts
- web/src/features/workbench/styles/shengshimedia-workbench.css

</details>



This page details the various node types available within the NovelVids Workbench creative canvas. The Workbench is a graph-based workflow editor [web/src/features/workbench/WorkbenchCreativeCanvas.vue]() that allows users to visually construct and manage their short drama production pipelines. Each node type represents a specific function or data entity within this pipeline, with its own configuration, inputs, outputs, and associated UI components.

## AssetNode

The `AssetNode` represents an `Asset` entity within the Workbench. Assets can be characters, items, scenes, products, or styles [web/src/features/workbench/config/assetConfig.ts:42-48](). This node allows users to manage the visual and descriptive properties of an asset, including its images, generation parameters, and associated metadata.

### Implementation Details

The `AssetNode` is implemented in `web/src/features/workbench/nodes/AssetNode.vue` [web/src/features/workbench/nodes/AssetNode.vue:1-910](). It uses Vue's reactivity system to manage its state and computed properties.

*   **Props**: It receives `NodeProps` from `@vue-flow/core` [web/src/features/workbench/nodes/AssetNode.vue:4](), which includes `data` containing the `Asset` object, `imageModelOptions`, and `project_defaults` [web/src/features/workbench/nodes/AssetNode.vue:47-48,55]().
*   **State Management**: The node's configuration (`config`) is managed using a `ref` and normalized via `normalizeAssetConfig` [web/src/features/workbench/nodes/AssetNode.vue:54](). Changes to the asset or project defaults trigger updates to this configuration [web/src/features/workbench/nodes/AssetNode.vue:78-98]().
*   **Image Handling**:
    *   `assetImageMediaMetadata` [web/src/features/workbench/nodes/AssetNode.vue:109]() extracts metadata related to the asset's main image, including source, filename, dimensions, and annotations.
    *   `assetImageCandidates` [web/src/features/workbench/nodes/AssetNode.vue:111]() and `assetSelectedImageCandidates` [web/src/features/workbench/nodes/AssetNode.vue:112]() provide lists of available and selected images for the asset.
    *   The node supports uploading new images, generating images using AI models, and selecting digital human assets [web/src/features/workbench/nodes/AssetNode.vue:59-71]().
    *   Image annotations are managed through `ImageAnnotationDialog` [web/src/features/workbench/nodes/AssetNode.vue:16]().
*   **Prompt Editor Integration**: The node integrates with a `WorkbenchPromptEditorPanel` [web/src/features/workbench/nodes/AssetNode.vue:21]() for editing the asset's prompt (`base_traits`) [web/src/features/workbench/nodes/AssetNode.vue:84](). Actions related to prompt editing are registered via `registerWorkbenchPromptAction` [web/src/features/workbench/nodes/AssetNode.vue:38]().
*   **Configuration Registry**: The `AssetWorkbenchConfig` interface defines the structure for asset-specific workbench settings, including `modelConfigId`, `generationCount`, `resolution`, `aspectRatio`, and `digitalHumanAssetId` [web/src/features/workbench/config/assetConfig.ts:7-18](). `normalizeAssetConfig` [web/src/features/workbench/config/assetConfig.ts:119-146]() and `patchAssetWorkbenchConfig` [web/src/features/workbench/config/assetConfig.ts:149-164]() handle reading and writing these settings to the asset's `metadata`.

### Data Flow

```mermaid
graph TD
    A[Asset Data (props.data.asset)] --> B{normalizeAssetConfig};
    P[Project Defaults (props.data.project_defaults)] --> B;
    B --> C[config (AssetWorkbenchConfig)];
    C --> D[UI Controls (e.g., Model Selector, Resolution Picker)];
    D -- User Input --> C;
    C -- saveConfig --> E[patchAssetWorkbenchConfig];
    E --> F[Asset Metadata (store.updateNodeData)];
    F --> G[Asset Image Candidates];
    F --> H[Asset Image Media Metadata];
    G --> I[Image Gallery];
    H --> J[Image Annotation Dialog];
    K[Prompt Editor Panel] -- prompt changes --> L[prompt (ref)];
    L -- watch --> M[store.updateNodeDraft];
    N[Image Generation Models] --> O[imageModelOptions];
    O --> D;
```

Sources:
* [web/src/features/workbench/nodes/AssetNode.vue:1-910]()
* [web/src/features/workbench/config/assetConfig.ts:7-18]()
* [web/src/features/workbench/config/assetConfig.ts:42-48]()
* [web/src/features/workbench/config/assetConfig.ts:119-146]()
* [web/src/features/workbench/config/assetConfig.ts:149-164]()
* [web/src/features/workbench/nodes/AssetNode.vue:4]()
* [web/src/features/workbench/nodes/AssetNode.vue:16]()
* [web/src/features/workbench/nodes/AssetNode.vue:21]()
* [web/src/features/workbench/nodes/AssetNode.vue:38]()
* [web/src/features/workbench/nodes/AssetNode.vue:47-48]()
* [web/src/features/workbench/nodes/AssetNode.vue:54]()
* [web/src/features/workbench/nodes/AssetNode.vue:55]()
* [web/src/features/workbench/nodes/AssetNode.vue:59-71]()
* [web/src/features/workbench/nodes/AssetNode.vue:78-98]()
* [web/src/features/workbench/nodes/AssetNode.vue:84]()
* [web/src/features/workbench/nodes/AssetNode.vue:109]()
* [web/src/features/workbench/nodes/AssetNode.vue:111]()
* [web/src/features/workbench/nodes/AssetNode.vue:112]()

## ShotNode

The `ShotNode` represents a `Scene` entity, which is a fundamental unit for video generation. This node allows users to configure parameters for video generation, manage associated assets, and view generated video results.

### Implementation Details

The `ShotNode` is implemented in `web/src/features/workbench/nodes/ShotNode.vue` [web/src/features/workbench/nodes/ShotNode.vue:1-400]().

*   **Props**: It receives `NodeProps` including the `Scene` object, `Video` objects, `VideoGenerationModel` options, and `project_defaults` [web/src/features/workbench/nodes/ShotNode.vue:35-42]().
*   **State Management**: The node's configuration (`config`) is normalized using `normalizeShotConfig` [web/src/features/workbench/nodes/ShotNode.vue:45](). Changes to the scene or project defaults update this configuration [web/src/features/workbench/nodes/ShotNode.vue:49-53]().
*   **Video Generation**:
    *   It displays available `VideoGenerationModel` options [web/src/features/workbench/nodes/ShotNode.vue:38]().
    *   `canGenerate` computed property determines if video generation is possible based on backend capabilities, selected model, and keyframe readiness [web/src/features/workbench/nodes/ShotNode.vue:67-71]().
    *   The node registers a run action via `registerWorkbenchNodeRun` [web/src/features/workbench/nodes/ShotNode.vue:24]() to trigger video generation.
*   **Video Display**: It displays the active video and its metadata (aspect ratio, resolution, pixel size) [web/src/features/workbench/nodes/ShotNode.vue:76-96]().
*   **Prompt Editor Integration**: Similar to `AssetNode`, it integrates with `WorkbenchPromptEditorPanel` [web/src/features/workbench/nodes/ShotNode.vue:13]() for editing the scene's prompt [web/src/features/workbench/nodes/ShotNode.vue:62-63]().
*   **Configuration Registry**: The `ShotWorkbenchConfig` interface defines settings like `modelType`, `aspectRatio`, `resolution`, and `useLastFrame` [web/src/features/workbench/config/shotConfig.ts:17-26](). `normalizeShotConfig` [web/src/features/workbench/config/shotConfig.ts:30-57]() and `patchShotWorkbenchConfig` [web/src/features/workbench/config/shotConfig.ts:60-70]() handle persistence.

### Data Flow

```mermaid
graph TD
    A[Scene Data (props.data.scene)] --> B{normalizeShotConfig};
    P[Project Defaults (props.data.project_defaults)] --> B;
    B --> C[config (ShotWorkbenchConfig)];
    C --> D[UI Controls (e.g., Video Parameters, Model Selector)];
    D -- User Input --> C;
    C -- saveConfig --> E[patchShotWorkbenchConfig];
    E --> F[Scene Metadata (store.updateNodeData)];
    G[Video Data (props.data.videos)] --> H[Active Video Display];
    I[Video Generation Models] --> J[videoModelOptions];
    J --> D;
    K[Prompt Editor Panel] -- prompt changes --> L[prompt (ref)];
    L -- watch --> M[store.updateNodeDraft];
    N[Run Button] -- click --> O[registerWorkbenchNodeRun];
    O --> P_GEN[Video Generation Task];
```

Sources:
* [web/src/features/workbench/nodes/ShotNode.vue:1-400]()
* [web/src/features/workbench/nodes/ShotNode.vue:13]()
* [web/src/features/workbench/nodes/ShotNode.vue:24]()
* [web/src/features/workbench/nodes/ShotNode.vue:35-42]()
* [web/src/features/workbench/nodes/ShotNode.vue:38]()
* [web/src/features/workbench/nodes/ShotNode.vue:45]()
* [web/src/features/workbench/nodes/ShotNode.vue:49-53]()
* [web/src/features/workbench/nodes/ShotNode.vue:62-63]()
* [web/src/features/workbench/nodes/ShotNode.vue:67-71]()
* [web/src/features/workbench/nodes/ShotNode.vue:76-96]()
* [web/src/features/workbench/config/shotConfig.ts:17-26]()
* [web/src/features/workbench/config/shotConfig.ts:30-57]()
* [web/src/features/workbench/config/shotConfig.ts:60-70]()

## VideoResultNode

The `VideoResultNode` is a specialized node that displays the output of a video generation process, typically from a `ShotNode`. It provides a preview of the generated video and its associated metadata.

### Implementation Details

While a dedicated `VideoResultNode.vue` file is not explicitly shown, the functionality to display video results is integrated within the `ShotNode` itself, specifically through the `activeVideo` and `displayedVideoRatio` computed properties [web/src/features/workbench/nodes/ShotNode.vue:76-96](). The `WorkbenchVideoMedia` component is likely used for rendering the video [web/src/features/workbench/nodes/ShotNode.vue:14]().

Sources:
* [web/src/features/workbench/nodes/ShotNode.vue:14]()
* [web/src/features/workbench/nodes/ShotNode.vue:76-96]()

## VideoComposerNode

The `VideoComposerNode` is responsible for merging multiple video inputs (from `ShotNode`s or other media nodes) into a single final video. It allows users to define the output resolution, aspect ratio, and the order of the input videos.

### Implementation Details

The `VideoComposerNode` is implemented in `web/src/features/workbench/nodes/VideoComposerNode.vue` [web/src/features/workbench/nodes/VideoComposerNode.vue:1-101]().

*   **Props**: It receives `NodeProps` containing its `config` and `result` (if a merge has been completed) [web/src/features/workbench/nodes/VideoComposerNode.vue:27,33]().
*   **Input Management**: `orderedComposerInputs` [web/src/features/workbench/nodes/VideoComposerNode.vue:15]() determines the sequence of videos to be merged based on connected edges. Users can reorder these inputs using up/down buttons [web/src/features/workbench/nodes/VideoComposerNode.vue:73-75]().
*   **Configuration**: The `ComposerConfig` interface defines settings like `name`, `resolution`, and `aspectRatio` [web/src/features/workbench/config/composerConfig.ts:10-14](). `normalizeComposerConfig` [web/src/features/workbench/config/composerConfig.ts:16-26]() handles default values and `saveVideoComposerConfig` [web/src/features/workbench/nodes/VideoComposerNode.vue:44]() persists changes.
*   **Composition Logic**:
    *   `chapterComposerDisabledReason` [web/src/features/workbench/nodes/VideoComposerNode.vue:17]() checks if composition is possible.
    *   The `compose` function [web/src/features/workbench/nodes/VideoComposerNode.vue:47-49]() triggers the video merging process via `store.composeChapter`.
    *   A run action is registered using `registerWorkbenchNodeRun` [web/src/features/workbench/nodes/VideoComposerNode.vue:52]() to enable execution.
*   **Result Display**: If a `VideoMergeResult` is available, it displays a `DeferredVideoPlayer` for preview and a download link [web/src/features/workbench/nodes/VideoComposerNode.vue:94-96]().

### Data Flow

```mermaid
graph TD
    A[Node Data (props.data.config, props.data.result)] --> B{normalizeComposerConfig};
    B --> C[draft (ComposerConfig)];
    C --> D[UI Controls (e.g., Resolution, Aspect Ratio, Name)];
    D -- User Input --> C;
    C -- saveConfig --> E[store.saveVideoComposerConfig];
    F[Connected Input Nodes (store.nodes, store.edges)] --> G{orderedComposerInputs};
    G --> H[Input List (UI)];
    H -- Reorder --> I[store.moveComposerInput];
    J[Compose Button] -- click --> K[compose function];
    K -- check disabledReason --> L[store.composeChapter];
    L --> M[VideoMergeResult (props.data.result)];
    M --> N[DeferredVideoPlayer, Download Link];
```

Sources:
* [web/src/features/workbench/nodes/VideoComposerNode.vue:1-101]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:15]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:17]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:27,33]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:44]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:47-49]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:52]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:73-75]()
* [web/src/features/workbench/nodes/VideoComposerNode.vue:94-96]()
* [web/src/features/workbench/config/composerConfig.ts:10-14]()
* [web/src/features/workbench/config/composerConfig.ts:16-26]()

## Media Nodes (ImageMediaNode, VideoMediaNode, AudioMediaNode)

These nodes represent uploaded media files within the Workbench. They allow users to preview the media, view its metadata, and replace the uploaded file.

### ImageMediaNode

*   **Purpose**: Displays an uploaded image, its dimensions, and allows for replacement and annotation.
*   **Implementation**: `web/src/features/workbench/nodes/ImageMediaNode.vue` [web/src/features/workbench/nodes/ImageMediaNode.vue:1-71]().
    *   Displays the image URL, title, and dimensions [web/src/features/workbench/nodes/ImageMediaNode.vue:17-24]().
    *   Allows replacing the image via a file input, with specific `accept` types (`image/png,image/jpeg,image/webp`) [web/src/features/workbench/nodes/ImageMediaNode.vue:61]().
    *   Supports image annotation through `ImageAnnotationDialog` [web/src/features/workbench/nodes/ImageMediaNode.vue:69]().
    *   `captureDimensions` [web/src/features/workbench/nodes/ImageMediaNode.vue:41]() updates metadata with natural width and height.

### VideoMediaNode

*   **Purpose**: Displays an uploaded video, its duration, and allows for replacement.
*   **Implementation**: `web/src/features/workbench/nodes/VideoMediaNode.vue` [web/src/features/workbench/nodes/VideoMediaNode.vue:1-60]().
    *   Uses `DeferredVideoPlayer` to display the video [web/src/features/workbench/nodes/VideoMediaNode.vue:51]().
    *   Shows video duration [web/src/features/workbench/nodes/VideoMediaNode.vue:17-20]().
    *   Allows replacing the video via a file input, with `accept` types (`video/mp4,video/webm,video/quicktime`) [web/src/features/workbench/nodes/VideoMediaNode.vue:56]().
    *   `captureMetadata` [web/src/features/workbench/nodes/VideoMediaNode.vue:37]() updates metadata with video width, height, and duration.

### AudioMediaNode

*   **Purpose**: Displays an uploaded audio file, its duration, and allows for replacement.
*   **Implementation**: `web/src/features/workbench/nodes/AudioMediaNode.vue` (not fully shown, but referenced in `UploadedMediaNodes.spec.ts` [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:5]()).
    *   Similar to `VideoMediaNode`, it would likely use a dedicated audio player component.
    *   Supports `accept` types (`audio/mpeg,audio/wav,audio/mp4,audio/webm`) for replacement [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:68]().

### Data Flow (Common for Media Nodes)

```mermaid
graph TD
    A[File Input (User Upload)] --> B[replace function];
    B -- Upload File --> C[store.replaceUploadedMedia];
    C --> D[Node Data (url, originalFilename, etc.)];
    D --> E[Media Player/Preview (e.g., img, video, audio)];
    E -- loadedmetadata/load event --> F[captureMetadata/captureDimensions];
    F --> G[store.updateUploadedMediaMetadata];
    G --> D;
```

Sources:
* [web/src/features/workbench/nodes/ImageMediaNode.vue:1-71]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:17-24]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:37]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:41]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:61]()
* [web/src/features/workbench/nodes/ImageMediaNode.vue:69]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:1-60]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:17-20]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:37]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:51]()
* [web/src/features/workbench/nodes/VideoMediaNode.vue:56]()
* [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:5]()
* [web/src/features/workbench/nodes/UploadedMediaNodes.spec.ts:68]()

## NoteNode

(Information not provided in the given files. This node type is inferred from common graph editor patterns.)

A `NoteNode` would typically allow users to add free-form text notes or comments directly onto the canvas. This is useful for documentation, reminders, or communicating design decisions within the workflow. It would likely have a simple text area for input and display.

## SectionNode

(Information not provided in the given files. This node type is inferred from common graph editor patterns.)

A `SectionNode` (or Group Node) would allow users to visually group related nodes together on the canvas. This helps in organizing complex workflows, improving readability, and potentially enabling operations on entire sections (e.g., collapsing, moving). It would likely act as a container for other nodes.

## WatermarkNode

The `WatermarkNode` allows users to apply a watermark image to a video input. It provides controls for positioning, scaling, and previewing the watermark.

### Implementation Details

The `WatermarkNode` is implemented in `web/src/features/workbench/nodes/WatermarkNode.vue` (not fully shown, but its tests are in `web/src/features/workbench/nodes/WatermarkNode.spec.ts` [web/src/features/workbench/nodes/WatermarkNode.spec.ts:1-114]()).

*   **Configuration**: The `WatermarkConfig` interface defines properties like `resourceUrl`, `x`, `y`, and `scale` [web/src/features/workbench/config/watermarkConfig.ts:7-12]().
*   **Input**: It takes a video input (e.g., from a `VideoMediaNode`) to which the watermark will be applied [web/src/features/workbench/nodes/WatermarkNode.spec.ts:60-68]().
*   **Preview**: It allows previewing the connected video with the watermark applied [web/src/features/workbench/nodes/WatermarkNode.spec.ts:89-91]().
*   **Settings**: A `WatermarkSettingsDialog` [web/src/features/workbench/components/WatermarkSettingsDialog.vue]() is used to configure the watermark's position and scale [web/src/features/workbench/nodes/WatermarkNode.spec.ts:110-112]().
*   **Application**: It has an "Apply Watermark" action, which is enabled if `apply_capability` is true [web/src/features/workbench/nodes/WatermarkNode.spec.ts:83]().

### Data Flow

```mermaid
graph TD
    A[Video Input Node] --> B[WatermarkNode (targetHandle: video-input)];
    C[Watermark Image (config.resourceUrl)] --> B;
    B --> D[WatermarkSettingsDialog (config.x, config.y, config.scale)];
    D -- User Input --> E[store.saveWatermarkConfig];
    E --> C;
    B -- Preview --> F[Video Player with Watermark Overlay];
    B -- Apply Watermark (if apply_capability) --> G[store.applyWatermark];
```

Sources:
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:1-114]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:60-68]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:83]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:89-91]()
* [web/src/features/workbench/nodes/WatermarkNode.spec.ts:110-112]()
* [web/src/features/workbench/config/watermarkConfig.ts:7-12]()
* [web/src/features/workbench/components/WatermarkSettingsDialog.vue]()

## Configuration Registries

Several configuration registries and utility functions are used across these node types to manage their specific settings and interactions.

### `AssetWorkbenchConfig`

*   **Definition**: `web/src/features/workbench/config/assetConfig.ts:7-18`
*   **Purpose**: Defines the structure for asset-specific settings within the Workbench, including model selection, generation count, resolution, aspect ratio, and digital human integration.
*   **Key Functions**:
    *   `normalizeAssetConfig`: [web/src/features/workbench/config/assetConfig.ts:119-146]() Ensures that an asset's workbench configuration is complete and uses default values where settings are missing or malformed.
    *   `patchAssetWorkbenchConfig`: [web/src/features/workbench/config/assetConfig.ts:149-164]() Updates an asset's metadata with the new workbench configuration, preserving unrelated metadata.

### `ShotWorkbenchConfig`

*   **Definition**: `web/src/features/workbench/config/shotConfig.ts:17-26`
*   **Purpose**: Defines the structure for shot (scene) specific settings, such as video model type, aspect ratio, resolution, and whether to use the last frame for continuity.
*   **Key Functions**:
    *   `normalizeShotConfig`: [web/src/features/workbench/config/shotConfig.ts:30-57]() Standardizes the shot configuration, applying project defaults if necessary.
    *   `patchShotWorkbenchConfig`: [web/src/features/workbench/config/shotConfig.ts:60-70]() Persists changes to the shot's workbench configuration within its metadata.

### `ComposerConfig`

*   **Definition**: `web/src/features/workbench/config/composerConfig.ts:10-14`
*   **Purpose**: Defines the configuration for the `VideoComposerNode`, including the output video's name, resolution, and aspect ratio.
*   **Key Functions**:
    *   `normalizeComposerConfig`: [web/src/features/workbench/config/composerConfig.ts:16-26]() Ensures the composer configuration is valid and complete.
    *   `orderedComposerInputs`: [web/src/features/workbench/config/composerConfig.ts:28-40]() Determines the ordered list of inputs for the video composer based on connected edges.
    *   `chapterComposerDisabledReason`: [web/src/features/workbench/config/composerConfig.ts:42-50]() Provides a reason if the composer cannot execute.

### `WatermarkConfig`

*   **Definition**: `web/src/features/workbench/config/watermarkConfig.ts:7-12`
*   **Purpose**: Defines the configuration for the `WatermarkNode`, including the watermark image URL, and its position and scale.

### `WorkbenchPromptActionRegistry`

*   **Definition**: `web/src/features/workbench/prompt/promptActionRegistry.ts:31-34`
*   **Purpose**: A registry for actions that can be performed within the `WorkbenchPromptEditorPanel`. This allows nodes to expose context-sensitive actions (e.g., "Generate Image" for an AssetNode) directly within the prompt editor.
*   **Key Functions**:
    *   `createWorkbenchPromptActionRegistry`: [web/src/features/workbench/prompt/promptActionRegistry.ts:39-55]() Initializes the registry.
    *   `registerWorkbenchPromptAction`: [web/src/features/workbench/prompt/promptActionRegistry.ts:57-62]() Allows a node to register an action with the registry, which is then displayed in the prompt editor panel. Actions include properties like `enabled`, `busy`, `progress`, `cost`, and a `run` function [web/src/features/workbench/prompt/promptActionRegistry.ts:17-29]().

Sources:
* [web/src/features/workbench/config/assetConfig.ts:7-18]()
* [web/src/features/workbench/config/assetConfig.ts:119-146]()
* [web/src/features/workbench/config/assetConfig.ts:149-164]()
* [web/src/features/workbench/config/composerConfig.ts:10-14]()
* [web/src/features/workbench/config/composerConfig.ts:16-26]()
* [web/src/features/workbench/config/composerConfig.ts:28-40]()
* [web/src/features/workbench/config/composerConfig.ts:42-50]()
* [web/src/features/workbench/config/shotConfig.ts:17-26]()
* [web/src/features/workbench/config/shotConfig.ts:30-57]()
* [web/src/features/workbench/config/shotConfig.ts:60-70]()
* [web/src/features/workbench/config/watermarkConfig.ts:7-12]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:17-29]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:31-34]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:39-55]()
* [web/src/features/workbench/prompt/promptActionRegistry.ts:57-62]()

---

