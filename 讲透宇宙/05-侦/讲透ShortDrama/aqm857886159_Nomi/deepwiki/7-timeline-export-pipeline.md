<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · page 7 Timeline & Export Pipeline · fetched 2026-11-12 -->

# Timeline & Export Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .dependency-cruiser.mjs
- docs/design/mockups/2026-06-15-onboarding-checklist.html
- docs/engineering/direction-checks/2026-10-11-node-delete-timeline-cascade.md
- docs/fixes/2026-09-21-export-text-overlay-cost.root-cause.json
- docs/fixes/2026-10-11-node-delete-undo-timeline-clips.root-cause.json
- docs/plan/2026-06-04-timeline-wysiwyg-and-export.md
- docs/plan/2026-06-23-onboarding-journey-tour.md
- docs/plan/2026-09-21-export-text-overlay-cost.md
- electron/export/exportJobIpc.test.ts
- electron/export/exportJobs.ts
- electron/export/exportTempInput.test.ts
- electron/export/exportTypes.test.ts
- electron/export/exportTypes.ts
- electron/export/ffmpegCommandBuilder.test.ts
- electron/export/ffmpegCommandBuilder.ts
- electron/export/ffmpegFiltergraph.test.ts
- electron/export/ffmpegFiltergraph.ts
- electron/export/ffmpegGraphPrimitives.ts
- electron/export/ffmpegProgress.test.ts
- electron/export/ffmpegProgress.ts
- electron/export/ffmpegRunner.test.ts
- electron/export/ffmpegRunner.ts
- electron/export/ffmpegTextOverlayGraph.ts
- scripts/boundaries-baseline.json
- scripts/check-boundaries.mjs
- scripts/check-heavy-path.mjs
- scripts/heavy-path-baseline.json
- src/i18n/locales/creationAi.ts
- src/i18n/locales/timelineEditor.ts
- src/workbench/creation/storyboard/storyboardDeleteUndoClips.test.ts
- src/workbench/export/exportApi.test.ts
- src/workbench/export/exportApi.ts
- src/workbench/export/exportTypes.ts
- src/workbench/export/renderManifest.test.ts
- src/workbench/export/renderManifest.ts
- src/workbench/export/timelineWebmExport.ts
- src/workbench/generationCanvas/components/canvasStageDrop.test.ts
- src/workbench/generationCanvas/store/canvasTimelineBridge.ts
- src/workbench/onboarding/OnboardingChecklist.tsx
- src/workbench/onboarding/OnboardingSpotlight.tsx
- src/workbench/onboarding/SplashIntro.tsx
- src/workbench/onboarding/journeyTypewriter.ts
- src/workbench/onboarding/onboardingState.test.ts
- src/workbench/onboarding/onboardingState.ts
- src/workbench/preview/TimelinePreview.tsx
- src/workbench/timeline/TimelineClip.tsx
- src/workbench/timeline/TimelinePanel.tsx
- src/workbench/timeline/TimelineSecondaryAddRow.tsx
- src/workbench/timeline/TimelineTextTrack.tsx
- src/workbench/timeline/TimelineTrack.tsx
- src/workbench/timeline/addAssetToTimeline.test.ts
- src/workbench/timeline/addAssetToTimeline.ts
- src/workbench/timeline/timelineEdit.test.ts
- src/workbench/timeline/timelineEdit.ts
- src/workbench/timeline/timelineGroupEdit.test.ts
- src/workbench/workbenchStore.ts
- src/workbench/workbenchStoreLifetime.ts
- tests/ux/audio-timeline.walk.mjs
- tests/ux/design-fidelity.e2e.mjs
- tests/ux/real-media-export-overlay-cost.probe.mjs

</details>



The **Timeline & Export Pipeline** is responsible for the temporal arrangement of assets and their final serialization into high-quality video files. It bridges the gap between the spatial "Generation Canvas" and a linear video format, providing a non-linear editing (NLE) interface for timing, layering, and post-processing.

## System Architecture

The pipeline spans the React renderer (for editing and preview) and the Electron main process (for heavy-lift transcoding).

### High-Level Workflow
1.  **Arrangement**: Users drag nodes from the Generation Canvas into `TimelineTrack` components [src/workbench/timeline/TimelineTrack.tsx:30-40]().
2.  **Preview**: The `TimelinePreview` synchronizes the `playheadFrame` with a `<video>` element and overlays text/audio in real-time [src/workbench/preview/TimelinePreview.tsx:29-30]().
3.  **Export Initiation**: The renderer builds a `NomiRenderManifestV1` containing the timeline state and asset references [src/workbench/export/exportApi.ts:33-41]().
4.  **Transcoding**: The main process receives the manifest via IPC, invokes `ffmpegRunner`, and executes a complex filtergraph to produce an MP4 [electron/export/ffmpegRunner.ts:87-101]().

### Bridge to Code Entities (Editing)

```mermaid
graph TD
    subgraph "Renderer Process (UI Space)"
        Store["useWorkbenchStore (timelineState)"]
        Panel["TimelinePanel"]
        Track["TimelineTrack (Video/Audio)"]
        TextTrack["TimelineTextTrack"]
        Clip["TimelineClip"]
        Preview["TimelinePreview"]
    end

    Store -- "manages" --> Panel
    Panel -- "contains" --> Track
    Panel -- "contains" --> TextTrack
    Track -- "renders" --> Clip
    Preview -- "subscribes to playhead" --> Store
    
    subgraph "Code Identifiers"
        TimelinePanel_File["src/workbench/timeline/TimelinePanel.tsx"]
        TimelineClip_File["src/workbench/timeline/TimelineClip.tsx"]
        TimelineMath_Func["computeTimelineDuration()"]
        TimelineState_Type["TimelineState"]
    end
    
    Panel -.-> TimelinePanel_File
    Clip -.-> TimelineClip_File
    Store -.-> TimelineMath_Func
    Store -.-> TimelineState_Type
```
**Sources:** [src/workbench/timeline/TimelinePanel.tsx:92-106](), [src/workbench/timeline/TimelineClip.tsx:19-28](), [src/workbench/timeline/TimelineTrack.tsx:30-40](), [src/workbench/workbenchStore.ts:128]()

---

## Timeline Editor ([Timeline Editor](#7.1))

The Timeline Editor provides a multi-track interface for sequencing video, images, and audio. It supports advanced NLE features such as:

*   **Track Hierarchy**: Distinguishes between primary media tracks (Video/Image) and secondary tracks (Audio/Text) [src/workbench/timeline/TimelineTrack.tsx:27-28]().
*   **Editing Modes**: Includes a "Scissors Mode" (`timelineSplitMode`) for splitting clips at the playhead [src/workbench/workbenchStore.ts:138]() and edge-trimming with visual snap guides [src/workbench/timeline/TimelineClip.tsx:66-71]().
*   **Text Overlays**: A dedicated `TimelineTextTrack` manages subtitles and title cards, which are rendered as dynamic overlays on the preview stage [src/workbench/timeline/TimelineTextTrack.tsx:11-20]().
*   **State Management**: Utilizes a `timelineUndoStack` and `timelineRedoStack` within the `workbenchStore` to handle complex multi-clip mutations [src/workbench/workbenchStore.ts:150-152]().

For details, see [Timeline Editor](#7.1).

---

## Preview & MP4 Export ([Preview & MP4 Export](#7.2))

The export pipeline is designed to be "所见即所得" (What You See Is What You Get), ensuring the preview matches the final MP4 output.

### The Export Pipeline (Renderer to Main)

```mermaid
graph LR
    subgraph "Renderer (src/workbench/export)"
        API["exportApi.ts"]
        Manifest["renderManifest.ts"]
        WebM["timelineWebmExport.ts (Fallback)"]
        ExportTimelineToMp4_Func["exportTimelineToMp4()"]
    end

    subgraph "Main Process (electron/export)"
        Bridge["Desktop Bridge (IPC)"]
        Runner["ffmpegRunner.ts"]
        Builder["ffmpegCommandBuilder.ts"]
        Filtergraph["ffmpegFiltergraph.ts"]
        FFMPEG["FFmpeg Binary (unpacked)"]
    end

    ExportTimelineToMp4_Func -- "calls" --> API
    API -- "startJob(manifest)" --> Bridge
    Bridge -- "executes" --> Runner
    Runner -- "compiles filtergraph" --> Filtergraph
    Runner -- "builds args" --> Builder
    Builder -- "spawns" --> FFMPEG
    FFMPEG -- "progress events" --> Runner
    Runner -- "IPC Notify" --> API
```
**Sources:** [src/workbench/export/exportApi.ts:50-72](), [electron/export/ffmpegRunner.ts:23-45](), [electron/export/ffmpegCommandBuilder.ts:6-7](), [electron/export/ffmpegFiltergraph.ts:13-16]()

### Key Capabilities
*   **Dual-Path Export**: Primarily uses a `filtergraph` backend where FFmpeg reads local source assets directly for maximum quality. It falls back to a WebM recording of the canvas if assets cannot be resolved locally [electron/export/exportJobs.ts:100-103]().
*   **FFmpeg Integration**: Uses ASAR-unpacked binaries to ensure FFmpeg is available across platforms without requiring user installation [electron/export/ffmpegRunner.ts:185-205]().
*   **Progress Tracking**: Parses FFmpeg stderr chunks in real-time to provide the user with a percentage-based progress bar [electron/export/ffmpegRunner.ts:145-167]().
*   **Aspect Ratio Support**: Supports multiple presets including 16:9, 9:16 (Social), and 1:1, with automatic scaling and padding logic [electron/export/ffmpegRunner.ts:60-88]().

For details, see [Preview & MP4 Export](#7.2).

---

## Quality Assurance & Fidelity

The pipeline is protected by automated "Design Fidelity" walks and E2E tests.

| Test Category | Focus Area | File Reference |
| :--- | :--- | :--- |
| **Design Fidelity** | Ensures UI tokens and layout match the v4 spec exactly. | [tests/ux/design-fidelity.e2e.mjs:1-8]() |
| **Export Logic** | Validates manifest generation and IPC job management. | [electron/export/exportJobIpc.test.ts:101-120]() |
| **FFmpeg Runner** | Verifies path resolution and command argument building. | [electron/export/ffmpegRunner.test.ts:23-51]() |
| **FFmpeg Filtergraph** | Tests the correctness of the FFmpeg filtergraph compilation for various timeline scenarios. | [electron/export/ffmpegFiltergraph.test.ts:37-64]() |

**Sources:** [tests/ux/design-fidelity.e2e.mjs:1-8](), [electron/export/exportJobIpc.test.ts:101-120](), [electron/export/ffmpegRunner.test.ts:23-51](), [electron/export/ffmpegFiltergraph.test.ts:37-64]()

---

