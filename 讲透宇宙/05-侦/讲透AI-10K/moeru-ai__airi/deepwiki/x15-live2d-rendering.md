<!-- source: DeepWiki mcp.deepwiki.com · repo moeru-ai/airi · extra page Live2D Rendering · fetched 2026-11-19 -->

# Live2D Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/enforce-rules-for-render-loops/SKILL.md](.agents/skills/enforce-rules-for-render-loops/SKILL.md)
- [packages/pipelines-audio/src/llm-streaming-control/payloads.test.ts](packages/pipelines-audio/src/llm-streaming-control/payloads.test.ts)
- [packages/stage-ui-live2d/README.md](packages/stage-ui-live2d/README.md)
- [packages/stage-ui-live2d/package.json](packages/stage-ui-live2d/package.json)
- [packages/stage-ui-live2d/src/components/scenes/Live2D.vue](packages/stage-ui-live2d/src/components/scenes/Live2D.vue)
- [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue](packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue)
- [packages/stage-ui-live2d/src/composables/live2d/focus-bias.test.ts](packages/stage-ui-live2d/src/composables/live2d/focus-bias.test.ts)
- [packages/stage-ui-live2d/src/composables/live2d/focus-bias.ts](packages/stage-ui-live2d/src/composables/live2d/focus-bias.ts)
- [packages/stage-ui-live2d/src/composables/live2d/index.ts](packages/stage-ui-live2d/src/composables/live2d/index.ts)
- [packages/stage-ui-live2d/src/composables/live2d/motion-manager.test.ts](packages/stage-ui-live2d/src/composables/live2d/motion-manager.test.ts)
- [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts](packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts)
- [packages/stage-ui-live2d/src/composables/live2d/touch.test.ts](packages/stage-ui-live2d/src/composables/live2d/touch.test.ts)
- [packages/stage-ui-live2d/src/composables/live2d/touch.ts](packages/stage-ui-live2d/src/composables/live2d/touch.ts)
- [packages/stage-ui-live2d/src/index.ts](packages/stage-ui-live2d/src/index.ts)
- [packages/stage-ui-live2d/src/utils/decode-zip-filename.test.ts](packages/stage-ui-live2d/src/utils/decode-zip-filename.test.ts)
- [packages/stage-ui-live2d/src/utils/decode-zip-filename.ts](packages/stage-ui-live2d/src/utils/decode-zip-filename.ts)
- [packages/stage-ui-live2d/src/utils/index.ts](packages/stage-ui-live2d/src/utils/index.ts)
- [packages/stage-ui-live2d/src/utils/live2d-opfs-registration.ts](packages/stage-ui-live2d/src/utils/live2d-opfs-registration.ts)
- [packages/stage-ui-live2d/src/utils/live2d-structure-report.ts](packages/stage-ui-live2d/src/utils/live2d-structure-report.ts)
- [packages/stage-ui-live2d/src/utils/live2d-validator.test.ts](packages/stage-ui-live2d/src/utils/live2d-validator.test.ts)
- [packages/stage-ui-live2d/src/utils/live2d-validator.ts](packages/stage-ui-live2d/src/utils/live2d-validator.ts)
- [packages/stage-ui-live2d/src/utils/live2d-zip-loader.test.ts](packages/stage-ui-live2d/src/utils/live2d-zip-loader.test.ts)
- [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts](packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts)
- [packages/stage-ui-live2d/src/utils/opfs-loader.test.ts](packages/stage-ui-live2d/src/utils/opfs-loader.test.ts)
- [packages/stage-ui-live2d/src/utils/opfs-loader.ts](packages/stage-ui-live2d/src/utils/opfs-loader.ts)
- [packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/content.vue](packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/content.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/modal.story.vue](packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/modal.story.vue)
- [packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/modal.vue](packages/stage-ui/src/components/scenarios/dialogs/model-selector/reports/live2d/modal.vue)
- [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue](packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue)
- [packages/stage-ui/src/components/scenes/Stage.vue](packages/stage-ui/src/components/scenes/Stage.vue)
- [patches/pixi-live2d-display.patch](patches/pixi-live2d-display.patch)

</details>



## Purpose and Scope

This page documents the Live2D rendering subsystem used in Project AIRI. It details the following:

- Live2D model loading, including ZIP archive handling and settings normalization [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:1-189]()  
- Use of a browser-side OPFS (Origin Private File System) cache to optimize model loading latency [packages/stage-ui-live2d/src/utils/opfs-loader.ts:50-175]()  
- Validation checks for Live2D ZIP packages [packages/stage-ui-live2d/src/utils/live2d-validator.ts:1-120]()  
- The mapping and management of motions and expressions on Live2D models [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:67-204]()  
- Expression control and their integration with motion updates [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:172-175]()  
- Integration of the rendering engine based on `pixi-live2d-display` and reactivity via Vue components in the `@proj-airi/stage-ui-live2d` package [packages/stage-ui-live2d/package.json:2-79]()  

This comprehensive coverage explains implementation details, main classes/functions, data flow, and key abstractions used in AIRI's Live2D rendering pipeline.

---

## Rendering Architecture Overview

The Live2D rendering system centers on the `@proj-airi/stage-ui-live2d` package and the `pixi-live2d-display` Cubism4 SDK integration [packages/stage-ui-live2d/package.json:2-79]().

Key architectural components:

- **Vue Components**:
  - `Live2D.vue` (scene component managing the overall Live2D rendering scene) [packages/stage-ui-live2d/src/components/scenes/Live2D.vue:1-149]()  
  - `Model.vue` (handles an individual Live2D model instance, lifecycle, and parameters) [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179]()  
  - `Canvas.vue` (creates and manages the PIXI application canvas and rendering stage) [packages/stage-ui-live2d/src/components/scenes/live2d/Canvas.vue:1-212]()  

- **Rendering Engine**:
  - PIXI.js `Application` manages rendering lifecycle.  
  - `Live2DModel` from `pixi-live2d-display/cubism4` handles model loading and rendering.  

- **State and Stores**:
  - Reactive Vue stores for Live2D parameters, expressions, and user settings synchronize UI controls and rendering updates.  

The rendering components are programmed to synchronize model state, motions, expressions, and advanced controls like eye tracking and ambient lighting. They respond reactively to property changes and external inputs.

```mermaid
graph TD
    subgraph "Data_Sources"
        OPFS["OPFSCache"]
        ZipLoader["Live2DZipLoader"]
        ModelSrc["modelSrc"]
    end

    subgraph "State_Management"
        Live2dStore["useLive2dParams"]
        ExpressionStore["useSharedLive2DExpressionPreview"]
        SettingsLive2d["useSettingsLive2d"]
    end

    subgraph "Rendering_Core"
        ModelVue["Model.vue"]
        PixiApp["Application"]
        Live2DModelEntity["Live2DModel"]
    end

    ModelSrc --> ModelVue
    OPFS <--> ModelVue
    ZipLoader --> ModelVue
    PixiApp --> ModelVue
    Live2dStore -.-> ModelVue
    ExpressionStore -.-> ModelVue
    SettingsLive2d -.-> ModelVue
```

Sources:  
[packages/stage-ui-live2d/package.json:2-79](), [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179](), [packages/stage-ui-live2d/src/utils/opfs-loader.ts:50-60](), [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:1-189]()

---

## Model Loading and Caching

### ZIP Loading and Filename Decoding

Live2D models are typically distributed as ZIP archives containing multiple resource files like `.moc3`, textures, motions, physics, and pose data. AIRI uses an enhanced ZIP loading utility based on `pixi-live2d-display`'s `ZipLoader` [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:3-14](). It employs:

- `jszip` for asynchronous archive reading.  
- A customized filename decoder `decodeZipFileName` to correctly handle legacy ZIP archives lacking UTF-8 filename flags, avoiding mojibake in non-ASCII characters (e.g., CJK character paths) [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:8-14](). This decoder applies consistently during reading and validation to ensure path matching integrity.  
- Filtering of irrelevant macOS metadata files (e.g., `__MACOSX` directories, filenames starting with `._`) that should be ignored during loading [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:16-29]().  

The loader sanitizes model settings JSON documents by removing explicit `null` values from entries like `Physics`, `Pose`, and `DisplayInfo` in the `FileReferences` section [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:119-134](). This prevents upstream loader errors and stabilizes the settings object.

In addition, the loader extracts metadata files if present:

- **CDI Data**: `.cdi3.json` files storing Cubism Display Information are parsed and retained [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:45-57]().  
- **Expressions**: `.exp3.json` files containing additional expressions are loaded and stored on the settings model for expression control [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:59-74]().  

```typescript
// Filename decoding integration
ZipLoader.zipReader = (data: Blob, _url: string) =>
  JSZip.loadAsync(data, { decodeFileName: decodeZipFileName })

// Model settings sanitization: removes null physics/pose/displayinfo
function sanitizeModelSettingsText(text: string): string {
  const json = JSON.parse(text) as Record<string, unknown>
  const refs = json.FileReferences
  if (refs && typeof refs === 'object') {
    const fileReferences = refs as Record<string, unknown>
    if (fileReferences.Physics === null) delete fileReferences.Physics
    if (fileReferences.Pose === null) delete fileReferences.Pose
    if (fileReferences.DisplayInfo === null) delete fileReferences.DisplayInfo
  }
  return JSON.stringify(json)
}
```

Sources:  
[packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:3-189]()

### Origin Private File System (OPFS) Cache

To reduce model load times and avoid repeated ZIP decompression, AIRI caches Live2D ZIP directories into the browser's Origin Private File System (OPFS).

The `OPFSCache` class provides:

- **Full directory recursion** to read all cache files preserving relative paths for correct file resolution within the loader (`OPFSCache.readDirectoryRecursive`) [packages/stage-ui-live2d/src/utils/opfs-loader.ts:63-85]().  
- **Cache versioning** via an integer `live2DOpfsCacheVersion` (currently `4`) to invalidate stale or structurally incompatible caches automatically [packages/stage-ui-live2d/src/utils/opfs-loader.ts:27-153]().  
- **Source URL validation** to ensure cached data corresponds to the requested model source URL, thus preventing stale cache usage if URLs change [packages/stage-ui-live2d/src/utils/opfs-loader.ts:155-163]().  
- **Cache writes** that mirror the ZIP directory structure exactly, including all non-directory entries [packages/stage-ui-live2d/src/utils/opfs-loader.ts:110-121]().  
- **Public API methods**:
  - `get(key: string, sourceUrl: string): Promise<File[] | null>` tries to retrieve cached files [packages/stage-ui-live2d/src/utils/opfs-loader.ts:135-175]().  
  - `clearAll(): Promise<void>` clears the entire OPFS cache [packages/stage-ui-live2d/src/utils/opfs-loader.ts:50-61]().  
  - Other lower-level helpers to resolve subdirectories and write files atomically.

This OPFS caching integrates into the Live2D loader middleware pipeline, so caching and cache retrieval happen transparently during model loading.

```typescript
// Reads all files recursively from a given directory handle, adding webkitRelativePath property
static async readDirectoryRecursive(dir: FileSystemDirectoryHandle, pathPrefix: string): Promise<File[]> {
  const files: File[] = []
  for await (const entry of dir.values()) {
    if (entry.kind === 'file') {
      const fileHandle = entry as FileSystemFileHandle
      const file = await fileHandle.getFile()
      const relativePath = pathPrefix + file.name
      if (file.name === '__meta.json' || shouldIgnoreLive2DArchiveEntry(relativePath)) continue
      Object.defineProperty(file, 'webkitRelativePath', { value: relativePath })
      files.push(file)
    } else if (entry.kind === 'directory') {
      const newPrefix = `${pathPrefix + entry.name}/`
      const subFiles = await OPFSCache.readDirectoryRecursive(entry as FileSystemDirectoryHandle, newPrefix)
      files.push(...subFiles)
    }
  }
  return files
}
```

Sources:  
[packages/stage-ui-live2d/src/utils/opfs-loader.ts:27-175](), [packages/stage-ui-live2d/src/utils/live2d-opfs-registration.ts:1-18]()

### Loading Flow

When AIRI loads a Live2D model ZIP, the flow is:

1. **Attempt OPFS cache retrieval:** If a valid cache exists matching the requested model URL and schema version, load files from OPFS.  
2. **Cache miss:** Read ZIP archive bytes with `JSZip`, decoding filenames with `decodeZipFileName`.  
3. **Sanitize and parse model3.json** or create a fake settings object if missing.  
4. **Load the model using `pixi-live2d-display` model settings and resource files.**  
5. **Asynchronously save ZIP contents back to OPFS cache** for future fast loads.

```mermaid
flowchart TD
    User["User selects Live2D ZIP model"]
    LoadFromOPFS["Attempt OPFSCache.get"]
    CacheHit["Cache hit: load files from OPFS"]
    CacheMiss["Cache miss: load ZIP archive"]
    ZipRead["Read ZIP with JSZip and decode filenames"]
    Sanitize["Sanitize model3.json and extract metadata"]
    ModelLoad["Create Live2DModel from settings and files"]
    SaveOPFS["Save ZIP contents to OPFSCache"]
    Render["Render model on PIXI stage"]

    User --> LoadFromOPFS
    LoadFromOPFS -->|hit| CacheHit
    LoadFromOPFS -->|miss| CacheMiss
    CacheMiss --> ZipRead --> Sanitize --> ModelLoad --> SaveOPFS --> Render
    CacheHit --> ModelLoad --> Render
```

Sources:  
[packages/stage-ui-live2d/src/utils/opfs-loader.ts:135-210](), [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:1-189](), [packages/stage-ui-live2d/src/utils/live2d-opfs-registration.ts:1-18]()

---

## Model Validation

A validation utility is included that performs structural verification of Live2D ZIP packages before loading [packages/stage-ui-live2d/src/utils/live2d-validator.ts:1-120](). Validation checks include:

- Ensuring exactly one `.moc3` file is present.  
- Checking for duplicated texture basenames that can cause overwrites on case-insensitive filesystems.  
- Detecting macOS AppleDouble metadata file presence.  
- Verifying sizes of `.moc3` files against a basic header checksum for corruption.  
- Confirming all files referenced in `.model3.json` settings exist in the archive and no extraneous files remain.  

This utility flags issues or warnings for user feedback and prevents loading problematic archives.

Sources:  
[packages/stage-ui-live2d/src/utils/live2d-validator.ts:1-120]()

---

## Motion and Expression Management

### Reactive Motion Management

Live2D models support motions, which are structured animation sequences controlling parameters like eye blink, idle movement, or emotional expressions.

The motion lifecycle is managed reactively via Vue stores and composables:

- The `Model.vue` component owns a `Live2DModel` instance and controls updating motions during animation frames [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179]()  
- Motions execute with priorities (e.g., `MotionPriority.Force` or `MotionPriority.Idle`) to blend animations correctly [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:24-24]()  
- The `useLive2DMotionManagerUpdate` composable runs a sequence of plugins on each frame update, managing:
  - Breath control (manual or SDK-based) [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:67-97]()  
  - Eye blink and idle animation logic [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:100-185]()  
  - Beat synchronization [packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:189-204]()  
  - Expression application  
  - Lip sync parameter driving  
  - Manual motion control overrides  
- These plugins ensure smooth motion transitions and allow external inputs (e.g., TTS speaking, beat signals) to rhythmically influence motion parameters for lively character animations.

```mermaid
graph TD
    PluginRunner["useLive2DMotionManagerUpdate"]
    Breathing["useMotionUpdatePluginBreathControl"]
    Blink["useMotionUpdatePluginAutoEyeBlink"]
    BeatSync["useMotionUpdatePluginBeatSync"]
    Expression["useMotionUpdatePluginExpression"]
    LipSync["useMotionUpdatePluginLipSync"]
    ManualControl["useMotionUpdatePluginManualControl"]

    PluginRunner --> Breathing
    PluginRunner --> Blink
    PluginRunner --> BeatSync
    PluginRunner --> Expression
    PluginRunner --> LipSync
    PluginRunner --> ManualControl
```

Sources:  
[packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:35-45](),  
[packages/stage-ui-live2d/src/composables/live2d/motion-manager.ts:67-204]()

### Expression Control

Expressions represent facial configurations such as smiles, blinks, and other emotional states.

In AIRI:

- Expressions are hosted in the store layers and coordinated via `useSharedLive2DExpressionPreview` [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:86-95]()  
- The expression controllers apply currently active expressions onto the internal Live2D model instance. It runs every frame during the motion update cycle to blend expressions with other motion parameters.  
- Expressions can be toggled on/off based on user options or runtime conditions via reactive flags.  
- Expression parameters propagate down to the `CubismModel` inside the `PixiLive2DInternalModel` instance.

```mermaid
graph LR
    subgraph "UI_Layer"
        ModelSettings["live2d.vue"]
        ExpressionStore["useSharedLive2DExpressionPreview"]
    end

    subgraph "Logic_Layer"
        ExpressionCtrl["useMotionUpdatePluginExpression"]
        Live2dParams["useLive2dParams"]
    end

    subgraph "Runtime"
        InternalModel["PixiLive2DInternalModel"]
        CubismModel["CubismCoreModel"]
    end

    ModelSettings --> ExpressionStore
    ExpressionStore -->|parameters| ExpressionCtrl
    ExpressionCtrl -->|apply expressions| Live2dParams
    Live2dParams -->|modelParameters| InternalModel
    InternalModel -->|setParameterValueById| CubismModel
```

Sources:  
[packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:39-40](), [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:86-95]()

---

## UI Integration and Rendering Settings

### Live2D Component Stack

- `Model.vue` is the core component responsible for Live2D model management [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179]():
  - Receives `modelSrc` and `modelId` props to identify and load models [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:52-55]().  
  - Manages an internal `Live2DModel` from `pixi-live2d-display` [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:136-136]().  
  - Tracks loading state, handles errors, and applies motion and expression updates each frame.  
  - Supports eye-tracking, manual breath and motion control springs, shadow filters, and ambient light filtering integration.  
  - Dynamically adjusts scaling and positioning with reactive user controls [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:178-179]().  

- `Live2D.vue` composes the overall scene by embedding the canvas (`Canvas.vue`) and model components (`Model.vue`), and exposed props for speech animation (mouth open size), pausing, theme colors, focus sources, and presence bubble overlays [packages/stage-ui-live2d/src/components/scenes/Live2D.vue:23-46](). Its reactive connections keep the entire model rendering in sync with UI settings and external inputs [packages/stage-ui-live2d/src/components/scenes/Live2D.vue:1-149]().  

### User Settings and Controls

The Live2D rendering settings UI, provided in `live2d.vue` under the scenarios/settings directory, exposes:

- Motion driver selection (`universal`, `magic`) [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:58-69]().  
- Parameters for auto-blink, forced auto-blink, idle eye animations, expression toggles, shadows, and rendering scale [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:43-56]().  
- Expression settings management with options for LLM exposure modes [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:108-125]().  
- Selection and management of runtime motions [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:71-77]().  
- FPS options supporting unlimited or capped framerates.  

Running commands to apply expression settings propagates either to local stores or remote runtime depending on the configuration [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:127-137]().

Sources:  
[packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:52-104](),  
[packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:43-165]()

---

## Natural Language to Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A1["Live2D Model Loading"]
        A2["OPFS Caching Strategy"]
        A3["Motion Management"]
        A4["Expression Control"]
        A5["UX/Reactive UI Integration"]
    end

    subgraph "Code_Entity_Space"
        B1["ZipLoader / live2d-zip-loader.ts"]
        B2["OPFSCache / opfs-loader.ts"]
        B3["useLive2DMotionManagerUpdate / motion-manager.ts"]
        B4["useMotionUpdatePluginExpression / motion-manager.ts"]
        B5["Model.vue Component"]
        B6["Live2D.vue Component"]
        B7["Canvas.vue (PIXI Application)"]
    end

    A1 --> B1
    A2 --> B2
    A3 --> B3
    A4 --> B4
    A5 --> B5
    A5 --> B6
    A5 --> B7
```

Sources:  
[packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:1-189](),  
[packages/stage-ui-live2d/src/utils/opfs-loader.ts:50-175](),  
[packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179](),  
[packages/stage-ui-live2d/src/components/scenes/Live2D.vue:1-149]()

---

# References

| Topic                          | Code Reference                                   |
| ------------------------------ | ------------------------------------------------|
| `@proj-airi/stage-ui-live2d` package | [packages/stage-ui-live2d/package.json:2-79]()                      |
| Live2D Model component          | [packages/stage-ui-live2d/src/components/scenes/live2d/Model.vue:1-179]() |
| Live2D Scene component          | [packages/stage-ui-live2d/src/components/scenes/Live2D.vue:1-149]()       |
| Live2D Canvas component         | [packages/stage-ui-live2d/src/components/scenes/live2d/Canvas.vue:1-212]()|
| OPFS Cache utility              | [packages/stage-ui-live2d/src/utils/opfs-loader.ts:50-175]()              |
| ZIP loader & filename decoding | [packages/stage-ui-live2d/src/utils/live2d-zip-loader.ts:1-189]()         |
| Live2D model settings UI        | [packages/stage-ui/src/components/scenarios/settings/model-settings/live2d.vue:1-187]() |
| Live2D validation               | [packages/stage-ui-live2d/src/utils/live2d-validator.ts:1-120]() |

---

This page provides a detailed technical view of the Live2D subsystem within AIRI, enabling developers to understand and extend the Live2D model loading, caching, motion control, and rendering facilities.

---

