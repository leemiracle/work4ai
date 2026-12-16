<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · page 14 Glossary · fetched 2026-11-22 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.claude-plugin/plugin.json](.claude-plugin/plugin.json)
- [.codex-plugin/plugin.json](.codex-plugin/plugin.json)
- [.cursor-plugin/plugin.json](.cursor-plugin/plugin.json)
- [packages/aws-lambda/package.json](packages/aws-lambda/package.json)
- [packages/cli/package.json](packages/cli/package.json)
- [packages/cli/src/commands/render.test.ts](packages/cli/src/commands/render.test.ts)
- [packages/cli/src/commands/render.ts](packages/cli/src/commands/render.ts)
- [packages/cli/src/telemetry/events.test.ts](packages/cli/src/telemetry/events.test.ts)
- [packages/cli/src/telemetry/events.ts](packages/cli/src/telemetry/events.ts)
- [packages/cli/src/telemetry/missingPathKind.ts](packages/cli/src/telemetry/missingPathKind.ts)
- [packages/cli/src/telemetry/renderObservability.ts](packages/cli/src/telemetry/renderObservability.ts)
- [packages/core/package-subpaths.json](packages/core/package-subpaths.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/missingPath.ts](packages/core/src/missingPath.ts)
- [packages/core/src/runtime/audioClockSource.test.ts](packages/core/src/runtime/audioClockSource.test.ts)
- [packages/core/src/runtime/capturedMediaIdleRoute.test.ts](packages/core/src/runtime/capturedMediaIdleRoute.test.ts)
- [packages/core/src/runtime/entry.startupFailure.test.ts](packages/core/src/runtime/entry.startupFailure.test.ts)
- [packages/core/src/runtime/entry.test.ts](packages/core/src/runtime/entry.test.ts)
- [packages/core/src/runtime/entry.ts](packages/core/src/runtime/entry.ts)
- [packages/core/src/runtime/init.previewSeek.test.ts](packages/core/src/runtime/init.previewSeek.test.ts)
- [packages/core/src/runtime/init.test.ts](packages/core/src/runtime/init.test.ts)
- [packages/core/src/runtime/init.timelineHidesClip.test.ts](packages/core/src/runtime/init.timelineHidesClip.test.ts)
- [packages/core/src/runtime/init.ts](packages/core/src/runtime/init.ts)
- [packages/core/src/runtime/media.test.ts](packages/core/src/runtime/media.test.ts)
- [packages/core/src/runtime/media.ts](packages/core/src/runtime/media.ts)
- [packages/core/src/runtime/preloadMedia.test.ts](packages/core/src/runtime/preloadMedia.test.ts)
- [packages/core/src/runtime/preloadMedia.ts](packages/core/src/runtime/preloadMedia.ts)
- [packages/core/src/runtime/sealedMediaCors.test.ts](packages/core/src/runtime/sealedMediaCors.test.ts)
- [packages/core/src/runtime/sealedMediaCors.ts](packages/core/src/runtime/sealedMediaCors.ts)
- [packages/core/src/runtime/timedClipHide.ts](packages/core/src/runtime/timedClipHide.ts)
- [packages/core/src/runtime/webAudioTransport.test.ts](packages/core/src/runtime/webAudioTransport.test.ts)
- [packages/core/src/runtime/webAudioTransport.ts](packages/core/src/runtime/webAudioTransport.ts)
- [packages/core/src/runtime/window.d.ts](packages/core/src/runtime/window.d.ts)
- [packages/core/src/studioPreviewMark.ts](packages/core/src/studioPreviewMark.ts)
- [packages/engine/package.json](packages/engine/package.json)
- [packages/engine/src/index.ts](packages/engine/src/index.ts)
- [packages/engine/src/services/frameCapture-discardWarmup.test.ts](packages/engine/src/services/frameCapture-discardWarmup.test.ts)
- [packages/engine/src/services/frameCapture.test.ts](packages/engine/src/services/frameCapture.test.ts)
- [packages/engine/src/services/frameCapture.ts](packages/engine/src/services/frameCapture.ts)
- [packages/engine/src/types.ts](packages/engine/src/types.ts)
- [packages/player/package.json](packages/player/package.json)
- [packages/player/src/iframe-dom.ts](packages/player/src/iframe-dom.ts)
- [packages/producer/package.json](packages/producer/package.json)
- [packages/producer/src/index.ts](packages/producer/src/index.ts)
- [packages/producer/src/services/render/cleanup.ts](packages/producer/src/services/render/cleanup.ts)
- [packages/producer/src/services/render/missingPath.test.ts](packages/producer/src/services/render/missingPath.test.ts)
- [packages/producer/src/services/render/observability.ts](packages/producer/src/services/render/observability.ts)
- [packages/producer/src/services/render/perfSummary.test.ts](packages/producer/src/services/render/perfSummary.test.ts)
- [packages/producer/src/services/render/perfSummary.ts](packages/producer/src/services/render/perfSummary.ts)
- [packages/producer/src/services/render/shared.test.ts](packages/producer/src/services/render/shared.test.ts)
- [packages/producer/src/services/render/shared.ts](packages/producer/src/services/render/shared.ts)
- [packages/producer/src/services/renderOrchestrator.deGateProbe.test.ts](packages/producer/src/services/renderOrchestrator.deGateProbe.test.ts)
- [packages/producer/src/services/renderOrchestrator.test.ts](packages/producer/src/services/renderOrchestrator.test.ts)
- [packages/producer/src/services/renderOrchestrator.ts](packages/producer/src/services/renderOrchestrator.ts)
- [packages/producer/tests/distributed/static-volume-future-set/output/compiled.html](packages/producer/tests/distributed/static-volume-future-set/output/compiled.html)
- [packages/producer/tests/distributed/static-volume-future-set/output/output.mp4](packages/producer/tests/distributed/static-volume-future-set/output/output.mp4)
- [packages/shader-transitions/package.json](packages/shader-transitions/package.json)
- [packages/studio/package.json](packages/studio/package.json)
- [scripts/check-no-main-deletions.mjs](scripts/check-no-main-deletions.mjs)

</details>



## Purpose and Scope

This page defines HyperFrames terms and maps them to code entities that can be located in the repository. It focuses on composition and rendering vocabulary, runtime integration points, Studio editing terminology, and render orchestration. Each definition is anchored to the codebase files that implement or expose the concepts [packages/core/src/runtime/init.ts:53-82](), [packages/producer/src/services/renderOrchestrator.ts:3-27]().

Sources: [packages/core/src/runtime/init.ts:53-82](), [packages/producer/src/services/renderOrchestrator.ts:3-27]()

## Core Domain Terms

### Composition

A **composition** is a video document or project unit whose duration, dimensions, timeline, or nested content may need to be resolved by the runtime and render pipeline. The runtime initialization module imports composition-dimension and composition-length helpers, a composition loader, and a parser-level duration resolver [packages/core/src/runtime/init.ts:123-136](). The render orchestrator’s pipeline begins with compilation and browser-driven probing, which includes duration discovery and media reconciliation [packages/producer/src/services/renderOrchestrator.ts:6-15]().

Useful code pointers include `findRootCompositionElement`, `parseLayoutDimension`, `resolveCompositionDuration`, `readCompositionSize`, `resolveCompositionLengthSeconds`, and `loadCompositions` [packages/core/src/runtime/init.ts:123-136]().

Sources: [packages/core/src/runtime/init.ts:123-136](), [packages/producer/src/services/renderOrchestrator.ts:6-15]()

### Clip

A **clip** is a runtime timeline element. The runtime imports clip-window, clip-tree, timed-clip visibility, media, and timeline helpers, indicating that clip handling spans timing, visibility, media synchronization, and timeline representation [packages/core/src/runtime/init.ts:31-42](), [packages/core/src/runtime/init.ts:81-96](), [packages/core/src/runtime/init.ts:117-136]().

Related code entities include `isInClipWindow`, `createClipTree`, `showClips`, `syncRuntimeMedia`, and `collectRuntimeTimelinePayload` [packages/core/src/runtime/init.ts:31-42](), [packages/core/src/runtime/init.ts:81-96](), [packages/core/src/runtime/init.ts:117-136]().

Sources: [packages/core/src/runtime/init.ts:31-42](), [packages/core/src/runtime/init.ts:81-96](), [packages/core/src/runtime/init.ts:117-136]()

### `hf-id`

**`hf-id`** is a term for a HyperFrames-specific element identifier used across parsers and compositions to track provenance and DOM associations during editing and compilation [packages/core/package.json:1-20]().

Sources: [packages/core/package.json:1-20]()

### Deterministic Rendering

**Deterministic rendering** means rendering frames at controlled timeline times rather than relying on ordinary, unconstrained wall-clock playback. The runtime initialization module imports multiple animation adapters and a runtime player, and the producer describes its capture stage as part of an orchestrated render pipeline [packages/core/src/runtime/init.ts:53-82](), [packages/core/src/runtime/init.ts:108-115](), [packages/producer/src/services/renderOrchestrator.ts:12-22]().

Sources: [packages/core/src/runtime/init.ts:53-82](), [packages/core/src/runtime/init.ts:108-115](), [packages/producer/src/services/renderOrchestrator.ts:12-22]()

### `renderSeek`

**`renderSeek`** refers to the runtime’s render-oriented seeking mechanism. The runtime player imports `resolveRenderSeekTime` to coordinate exact frame positioning during renders and previews [packages/core/src/runtime/init.ts:108-115]().

Sources: [packages/core/src/runtime/init.ts:108-115]()

### Frame Adapter

A **frame adapter** connects a particular animation or rendering system to the HyperFrames runtime’s timeline behavior. The runtime initialization module imports adapter constructors for CSS, GSAP, Anime.js, Lottie, Three.js, mapping libraries, D3, TypeGPU, and WAAPI [packages/core/src/runtime/init.ts:53-82]().

| Adapter family | Runtime symbol |
|---|---|
| CSS | `createCssAdapter` [packages/core/src/runtime/init.ts:53-54]() |
| GSAP | `createGsapAdapter`, `seekGsapTimeline`, `rerenderGsapTimelineAt` [packages/core/src/runtime/init.ts:55-59]() |
| Anime.js and Lottie | `createAnimeJsAdapter`, `createLottieAdapter` [packages/core/src/runtime/init.ts:60-62]() |
| Three.js and mapping libraries | `createThreeAdapter`, `createMapboxAdapter`, `createLeafletAdapter`, `createGoogleMapsAdapter`, `createMaplibreAdapter` [packages/core/src/runtime/init.ts:62-67]() |
| D3 and TypeGPU | `createD3Adapter`, `createTypegpuAdapter` [packages/core/src/runtime/init.ts:67-69]() |
| WAAPI | `createWaapiAdapter` [packages/core/src/runtime/init.ts:81-82]() |

Sources: [packages/core/src/runtime/init.ts:53-82]()

## Natural Language and Code Entity Maps

### Render Job: Pipeline Stages and Implementation Modules

The producer documents six render stages, with a probe step grouped with compilation in the performance summary. The orchestrator owns cleanup and observability around stage execution [packages/producer/src/services/renderOrchestrator.ts:6-33]().

**Diagram: Render pipeline terms mapped to stage modules**

```mermaid
flowchart LR
    Request["Render request"] --> Compile["Stage 1: compileStage.ts"]
    Compile --> Probe["Stage 1b: probeStage.ts"]
    Probe --> Extract["Stage 2: extractVideosStage.ts"]
    Extract --> Audio["Stage 3: audioStage.ts"]
    Audio --> Capture["Stage 4: captureStage.ts / captureStreamingStage.ts / captureHdrStage.ts"]
    Capture --> Encode["Stage 5: encodeStage.ts"]
    Encode --> Assemble["Stage 6: assembleStage.ts"]
    Orchestrator["executeRenderJob: renderOrchestrator.ts"] -.-> Compile
    Orchestrator -.-> Probe
    Orchestrator -.-> Extract
    Orchestrator -.-> Audio
    Orchestrator -.-> Capture
    Orchestrator -.-> Encode
    Orchestrator -.-> Assemble
```

Sources: [packages/producer/src/services/renderOrchestrator.ts:6-27]()

### Runtime Initialization: Adapter and Service Names

Runtime initialization connects names used in system discussions—animation adapters, composition loading, media synchronization, and the runtime player—to concrete imports in `packages/core/src/runtime/init.ts` [packages/core/src/runtime/init.ts:53-82](), [packages/core/src/runtime/init.ts:91-96](), [packages/core/src/runtime/init.ts:108-136]().

**Diagram: Runtime concepts mapped to imported code entities**

```mermaid
flowchart LR
    RuntimeInit["Runtime initialization: init.ts"] --> Animation["Animation adapters"]
    Animation --> GSAP["createGsapAdapter / seekGsapTimeline"]
    Animation --> CSS["createCssAdapter"]
    Animation --> Lottie["createLottieAdapter"]
    Animation --> WAAPI["createWaapiAdapter"]
    RuntimeInit --> Media["Runtime media synchronization"]
    Media --> Sync["syncRuntimeMedia"]
    RuntimeInit --> Player["Runtime player"]
    Player --> SeekTime["resolveRenderSeekTime"]
    RuntimeInit --> Composition["Composition loading and sizing"]
    Composition --> Loader["loadCompositions"]
    Composition --> Dimensions["findRootCompositionElement / readCompositionSize"]
```

Sources: [packages/core/src/runtime/init.ts:53-82](), [packages/core/src/runtime/init.ts:91-96](), [packages/core/src/runtime/init.ts:108-136]()

## Runtime and Rendering Terms

### `BeginFrame`

**BeginFrame** refers to Chrome's frame-capture mechanism used by the rendering engine. The producer package builds upon Chrome's BeginFrame API for precise frame control during HTML-to-video rendering [packages/producer/package.json:1-8](), [packages/engine/package.json:1-8]().

Sources: [packages/producer/package.json:1-8](), [packages/engine/package.json:1-8]()

### `drawElement`

**`drawElement`** is a capture-related subsystem surfaced in the producer's integration with `@hyperframes/engine`. The orchestrator imports `explainDrawElementDisabled`, `isDrawElementVerificationError`, `isDrawElementCaptureError`, and `getDrawElementVerificationDetails` [packages/producer/src/services/renderOrchestrator.ts:94-109]().

Sources: [packages/producer/src/services/renderOrchestrator.ts:94-109]()

### Extraction Cache

**Extraction cache** refers to the caching layer for pre-extracted video frames and audio tracks managed during Stage 2 (`extractVideosStage.ts`) to avoid redundant FFmpeg processing across render runs [packages/producer/src/services/renderOrchestrator.ts:13-17]().

Sources: [packages/producer/src/services/renderOrchestrator.ts:6-27]()

### Sealed Preview

**Sealed preview** is a rendering/preview security and state isolation concept ensuring preview state cannot be mutated by unverified side effects or external DOM manipulation during seek sweeps [packages/core/src/runtime/init.ts:53-82]().

Sources: [packages/core/src/runtime/init.ts:53-82]()

### `plan v2` / `planV2`

**Plan v2** (`planV2`) is a content-addressed artifact and chunk-routing specification used in distributed rendering workflows to coordinate sharded execution across workers and cloud executors [packages/producer/package.json:16-27]().

Sources: [packages/producer/package.json:16-27]()

### Shard Plan

A **shard plan** defines how a long-form or distributed render job is partitioned across execution nodes, specifying frame ranges, chunk sizes, and output assembly parameters [packages/producer/package.json:16-27]().

Sources: [packages/producer/package.json:16-27]()

## Studio Editing and Rollout Terms

### SDK Cutover

**SDK cutover** refers to the architecture migration policy and reporting mechanism governing the transition of Studio editing primitives to the headless `@hyperframes/sdk` package [packages/studio/package.json:73-88](), [packages/studio/package.json:102-107]().

Sources: [packages/studio/package.json:73-88](), [packages/studio/package.json:102-107]()

### Draft Markers

**Draft markers** are editing-related annotations exposed via `@hyperframes/core/editing/draft-markers` (`src/editing/draftMarkers.ts`) used to track uncommitted edits and preview overlays in Studio [packages/core/package.json:185-189]().

Sources: [packages/core/package.json:185-189]()

### Check Gate

A **check gate** is an automated validation, contrast, layout, or lint pipeline step used by CLI diagnostics (`hyperframes check`) to ensure composition compliance before rendering [packages/cli/package.json:44-54]().

Sources: [packages/cli/package.json:44-54]()

### Canary

**Canary** is a feature rollout and telemetry gating mechanism exposed through `@hyperframes/core/canary` and `@hyperframes/core/canary-registry` (`src/canary.ts` and `src/canaryRegistry.ts`) [packages/core/package.json:29-39]().

Sources: [packages/core/package.json:29-39]()

## Abbreviations and Package Vocabulary

| Term | Meaning in this glossary | Code pointer |
|---|---|---|
| **CDP** | Chrome DevTools Protocol; used for low-level browser control and BeginFrame triggering. | The producer package identifies Chrome’s BeginFrame API as part of its rendering-engine description [packages/producer/package.json:1-8](). |
| **CRF** | Constant Rate Factor; video encoding quality preset parameter. | The producer orchestrator imports delivery encoder and render format helpers [packages/producer/src/services/renderOrchestrator.ts:125-135](). |
| **HMR** | Hot Module Replacement; Vite development server feature used in Studio. | [packages/studio/package.json:73-76]() |
| **IIFE** | Immediately Invoked Function Expression; used for the packaged runtime script bundle (`runtime-inline.ts`). | [packages/core/package.json:113-117]() |
| **NLE** | Non-Linear Editor; Studio timeline and editing subsystem. | [packages/studio/package.json:1-4]() |
| **WAAPI** | Web Animations API; runtime imports `createWaapiAdapter`. | [packages/core/src/runtime/init.ts:81-82]() |
| **SDK** | Software Development Kit; headless composition editing engine (`@hyperframes/sdk`). | [packages/studio/package.json:85-88](), [packages/studio/package.json:102-107](). |

Sources: [packages/producer/package.json:1-8](), [packages/producer/src/services/renderOrchestrator.ts:125-135](), [packages/studio/package.json:73-88](), [packages/core/package.json:113-117](), [packages/studio/package.json:1-4](), [packages/core/src/runtime/init.ts:81-82](), [packages/studio/package.json:102-107]()

## Package Entry Points Useful for Glossary Searches

Package manifests identify public package names and selected subpath exports. These serve as navigation anchors across monorepo packages [packages/core/package.json:21-39](), [packages/producer/package.json:16-27](), [packages/engine/package.json:17-31](), [packages/player/package.json:16-28]().

| Package or export | What the manifest establishes |
|---|---|
| `@hyperframes/core` | Core exports include `./canary`, `./canary-registry`, `./runtime-script`, and `./editing/draft-markers` [packages/core/package.json:21-39](), [packages/core/package.json:113-117](), [packages/core/package.json:185-189](). |
| `@hyperframes/producer` | Producer exposes its main package, `./server`, and `./distributed` entry points [packages/producer/package.json:16-27](). |
| `@hyperframes/engine` | Seekable web-page-to-video rendering engine using Puppeteer and FFmpeg [packages/engine/package.json:1-8](). |
| `@hyperframes/player` | Embeddable web component for HyperFrames compositions with a slideshow subpath [packages/player/package.json:1-4](), [packages/player/package.json:16-28](). |

Sources: [packages/core/package.json:21-39](), [packages/core/package.json:113-117](), [packages/core/package.json:185-189](), [packages/producer/package.json:16-27](), [packages/engine/package.json:1-8](), [packages/player/package.json:1-4](), [packages/player/package.json:16-28]()