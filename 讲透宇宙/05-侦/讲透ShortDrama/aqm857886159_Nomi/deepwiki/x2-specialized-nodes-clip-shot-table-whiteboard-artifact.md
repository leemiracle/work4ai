<!-- source: DeepWiki mcp.deepwiki.com · repo aqm857886159/Nomi · extra page Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact) · fetched 2026-11-12 -->

# Specialized Nodes (Clip, Shot Table, Whiteboard, Artifact)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/audit/2026-09-17-src-config-model-identity-structure-review.md
- docs/design/mockups/contracts/2026-09-01-storyboard-table-image-first.intent.mjs
- docs/design/mockups/contracts/2026-09-06-agent-artifact-node.intent.mjs
- docs/engineering/concept-owners/canvas.clip-axis-drop.json
- docs/engineering/concept-owners/canvas.clip-gesture-geometry.json
- docs/engineering/concept-owners/canvas.gesture-lifetime.json
- docs/engineering/direction-check-2026-10-09-tool-receipt-labels.md
- docs/engineering/direction-check-2026-10-11-deconstruct-vision-leg.md
- docs/engineering/direction-check/2026-10-08-canvas-handles.md
- docs/engineering/direction-checks/2026-10-09-clip-gesture-ownership.md
- docs/engineering/real-media-debt.json
- docs/engineering/supply-chain-pins.json
- docs/evidence/2026-10-11-canvas-ux-8/s1-shot-table-vision-en-dark.png
- docs/evidence/2026-10-11-canvas-ux-8/s1-shot-table-vision-zh.png
- docs/fixes/2026-09-01-video-deconstruction-engine.root-cause.json
- docs/fixes/2026-09-17-local-speech-provider.root-cause.json
- docs/fixes/2026-09-18-local-speech-silence-hallucination.root-cause.json
- docs/fixes/2026-09-22-shot-cut-truncation.root-cause.json
- docs/fixes/2026-09-23-clip-node-canvas-export-feedback.root-cause.json
- docs/fixes/2026-10-09-clip-gesture-ownership.root-cause.json
- docs/fixes/2026-10-11-deconstruct-vision-leg.root-cause.json
- docs/lessons/a-gate-is-green-on-what-it-cannot-see.md
- docs/plan/2026-08-14-clip-node-editing.md
- docs/plan/2026-08-16-clip-node-media-usability.md
- docs/plan/2026-09-06-agent-artifact-node.md
- docs/plan/2026-09-17-local-transcription.md
- docs/plan/2026-09-17-pr802-root-causes.md
- docs/plan/2026-09-22-shot-cut-truncation.md
- docs/plan/2026-10-08-canvas-handles.md
- docs/plan/2026-10-09-clip-gesture-ownership.md
- docs/plan/2026-10-11-canvas-ux-8-issues.md
- docs/research/2026-09-07-agent-artifact-node/prior-art.md
- docs/research/2026-09-07-agent-artifact-node/tikhub/tikhub-search.json
- docs/research/2026-09-07-agent-artifact-node/tikhub/tikhub-search.md
- docs/research/2026-09-17-pr802/prior-art.md
- electron/ai/streamTextTask.test.ts
- electron/ai/streamTextTask.ts
- electron/desktopStrings.ts
- electron/localSpeech/localSpeechAssets.test.ts
- electron/localSpeech/localSpeechInstall.test.ts
- electron/localSpeech/localSpeechInstall.ts
- electron/localSpeech/localSpeechPackaging.test.ts
- electron/localSpeech/localSpeechServer.test.ts
- electron/localSpeech/localSpeechServer.ts
- electron/localSpeech/localSpeechTranscribe.ts
- electron/shared/canvas/shotTable.test.ts
- electron/shared/canvas/shotTable.ts
- electron/shared/canvas/shotTime.test.ts
- electron/shared/canvas/shotTime.ts
- electron/shared/contracts/assetImportResult.test.ts
- electron/shared/contracts/assetImportResult.ts
- electron/shared/localSpeech/localSpeechAssets.ts
- electron/textTaskRunner.test.ts
- electron/textTaskRunner.ts
- electron/video/deconstructVideo.ts
- electron/video/deconstructVisionLeg.test.ts
- electron/video/deconstructVisionLeg.ts
- electron/video/detectShotCuts.test.ts
- electron/video/detectShotCuts.ts
- electron/video/shotCutCoverage.test.ts
- electron/video/shotCutSheetAlignment.realMedia.test.ts
- electron/video/shotTimeline.test.ts
- electron/video/shotTimeline.ts
- scripts/check-llm-stream-owner.mjs
- scripts/check-llm-stream-owner.node-test.mjs
- scripts/check-mockup-contracts.mjs
- scripts/check-supply-chain-pins.node-test.mjs
- scripts/mockup-contracts-baseline.json
- src/desktop/bridgeMedia.ts
- src/i18n/locales/shotTable.ts
- src/workbench/generationCanvas/agent/deliverAgentArtifact.test.ts
- src/workbench/generationCanvas/agent/deliverAgentArtifact.ts
- src/workbench/generationCanvas/model/artifactMeta.test.ts
- src/workbench/generationCanvas/model/artifactMeta.ts
- src/workbench/generationCanvas/nodes/ClipNode.tsx
- src/workbench/generationCanvas/nodes/ClipNodePreview.tsx
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.test.ts
- src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx
- src/workbench/generationCanvas/nodes/NodeShotCutPanel.tsx
- src/workbench/generationCanvas/nodes/NodeTimelineDragHandles.tsx
- src/workbench/generationCanvas/nodes/artifact/ArtifactBody.test.ts
- src/workbench/generationCanvas/nodes/artifact/ArtifactBody.tsx
- src/workbench/generationCanvas/nodes/artifact/ArtifactNodeToolbar.tsx
- src/workbench/generationCanvas/nodes/artifact/artifactNodeSlots.tsx
- src/workbench/generationCanvas/nodes/artifact/rasterizeArtifactToReferenceAsset.test.ts
- src/workbench/generationCanvas/nodes/artifact/rasterizeArtifactToReferenceAsset.ts
- src/workbench/generationCanvas/nodes/clipNodeDrop.ts
- src/workbench/generationCanvas/nodes/clipNodeEdgeScroll.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.test.ts
- src/workbench/generationCanvas/nodes/clipNodeGestureModel.ts
- src/workbench/generationCanvas/nodes/clipNodeModel.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.test.ts
- src/workbench/generationCanvas/nodes/clipNodeOutput.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.test.ts
- src/workbench/generationCanvas/nodes/clipNodeSequence.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineLayout.ts
- src/workbench/generationCanvas/nodes/clipNodeTimelineViewport.test.ts
- src/workbench/generationCanvas/nodes/deconstructionTypes.ts
- src/workbench/generationCanvas/nodes/nodeInnerScrollNoWheel.test.ts
- src/workbench/generationCanvas/nodes/nodeScrollRegionClassName.ts
- src/workbench/generationCanvas/nodes/shotCutSelection.test.ts
- src/workbench/generationCanvas/nodes/shotCutSelection.ts
- src/workbench/generationCanvas/nodes/shotTable/ShotTableGrid.tsx
- src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx
- src/workbench/generationCanvas/nodes/shotTable/factBridge.ts
- src/workbench/generationCanvas/nodes/shotTable/selectShotTableRows.test.ts
- src/workbench/generationCanvas/nodes/shotTable/selectShotTableRows.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableActions.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableFacts.ts
- src/workbench/generationCanvas/nodes/shotTable/shotTableVisionLeg.test.ts
- src/workbench/generationCanvas/nodes/whiteboard/WhiteboardLibraryPanel.tsx
- src/workbench/preview/OverlaySelectionBox.tsx
- src/workbench/timeline/timelineClipWritesSlice.ts
- src/workbench/timeline/timelineGesture.structure.test.ts
- src/workbench/timeline/timelineGesture.ts
- tests/ux/agent-artifact.walk.mjs
- tests/ux/clip-gesture-ownership.walk.mjs
- tests/ux/clip-node-editing.walk.mjs
- tests/ux/full-walk/escapeLedger/FB-20261009-clip-gesture-ownership.json
- tests/ux/full-walk/escapeLedger/USER-20261011-deconstruct-vision-leg.json
- tests/ux/real-media-fixtures.json
- tests/ux/storyboard-table-exec.walk.mjs

</details>



This page details the implementation and functionality of specialized node types within the Nomi generation canvas. These include the `ClipNode` for timeline-based video editing, `ShotTableNode` for video deconstruction and shot-cut detection, whiteboard drawing nodes, panorama viewer nodes, and `AgentArtifactNode` for displaying agent-generated content.

## ClipNode and Timeline Gestures

The `ClipNode` [src/workbench/generationCanvas/nodes/ClipNode.tsx]() provides an in-canvas timeline editor for sequencing and trimming media clips. It supports both image and video assets.

### Data Model

The `ClipNode` stores its configuration in its `meta` property, specifically under `meta.clip`. This includes an array of `ClipNodeSource` objects, each representing a media asset in the timeline.
[src/workbench/generationCanvas/nodes/ClipNode.tsx:20-22]()

```typescript
export type ClipNodeSource = {
  id: string;
  sourceNodeId: string; // The ID of the upstream node providing this media
  type: 'image' | 'video';
  label: string;
  url: string;
  durationSeconds: number;
  trimStart: number; // Start time in seconds relative to the source media
  trimEnd: number;   // End time in seconds relative to the source media
  // ... other properties like thumbnailUrl, volume, etc.
};
```
The `clipNodeTimelineFromMeta` function [src/workbench/generationCanvas/nodes/ClipNode.tsx:115]() converts this meta-data into a `TimelineState` object, which is then used by `ClipNodeTimeline` for rendering.

### Timeline Gestures

The `ClipNodeTimeline` component [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx]() handles user interactions for editing clips within the timeline. This includes:

*   **Clip Selection**: Clicking on a clip selects it, making its handles visible.
*   **Clip Dragging**: Clips can be dragged along the timeline to reorder them. This is managed by `onMoveClip` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:35]().
*   **Clip Resizing (Trimming)**: Handles on the left and right edges of a clip allow users to adjust its `trimStart` and `trimEnd` properties. This is managed by `onResizeClip` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:36]().
*   **Playhead Scrubbing**: The playhead can be dragged to preview specific frames. This is handled by `onScrubPlayhead` [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:37]().
*   **Snapping**: Clips snap to other clips or the playhead during drag and resize operations for precise alignment. The `SnapResult` type [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:12]() is used to represent snapping information.
*   **Media Dropping**: External media (from other canvas nodes or the asset library) can be dragged and dropped onto the timeline to add new clips. The `onDropMedia` prop [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:42]() handles this.

The `usePointerSession` hook [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:8]() is used to manage pointer events for these gestures, ensuring smooth and consistent interaction. The `clipNodeClientDeltaToFrames` function [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx:19]() converts screen pixel deltas into timeline frames, accounting for canvas zoom.

#### ClipNode Timeline Gesture Flow

```mermaid
graph TD
    A["User PointerDown on Clip/Handle"] --> B{Is Drag or Resize?};
    B -- "Drag" --> C["onAdmitGesture(clipId)"];
    B -- "Resize" --> D["onAdmitGesture(clipId)"];
    C --> E["startSession(onPointerMove, onPointerUp)"];
    D --> E;
    E --> F["PointerMove Event"];
    F --> G{Calculate Delta & Target};
    G -- "Drag Target" --> H["resolveClipNodeDragTarget()"];
    G -- "Resize Target" --> I["resolveClipNodeResizeTarget()"];
    H --> J["onDragPreview()"];
    I --> K["onResizePreview()"];
    J --> L["Update Clip Position (Preview)"];
    K --> M["Update Clip Trim (Preview)"];
    L --> N["Render Preview"];
    M --> N;
    N --> O["PointerUp Event"];
    O --> P{Commit Change?};
    P -- "Drag" --> Q["onMoveClip(clipId, newStartFrame)"];
    P -- "Resize" --> R["onResizeClip(clipId, edge, deltaFrame)"];
    Q --> S["Update Node Meta"];
    R --> S;
    S --> T["commitPersistedChange()"];
```
Sources:
- [src/workbench/generationCanvas/nodes/ClipNode.tsx]()
- [src/workbench/generationCanvas/nodes/ClipNodeTimeline.tsx]()
- [tests/ux/clip-node-editing.walk.mjs]()

## ShotTableNode and Video Deconstruction

The `ShotTableNode` [src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx]() is designed to deconstruct a video into a structured table of shots, performing shot-cut detection and visual/audio analysis for each segment.

### Data Model

The `ShotTableNode` stores its data in `node.meta.shotTable`. This structure is defined by `ShotTableFacts` [electron/shared/canvas/shotTable.ts:12](), which includes:
*   `source`: Information about the source video and its deconstruction status.
*   `columns`: Definitions for each column in the table (e.g., `shotSize`, `mood`, `visual`, `dialogue`, custom columns).
*   `rows`: An array of `ShotTableRow` objects, each representing a detected shot with its analyzed data.
*   `view`: UI-related state like selected rows and density.

### Video Deconstruction Process

The deconstruction process is orchestrated by the `deconstructToShotTable` function [src/workbench/generationCanvas/nodes/shotTable/factBridge.ts:10](), which dispatches to the main process's `deconstructVideo` [electron/video/deconstructVideo.ts]() function.

#### 1. Shot-Cut Detection

The `detectShotCuts` function [electron/video/detectShotCuts.ts]() uses `ffmpeg` to identify scene changes in the video.
*   It runs `ffmpeg` with the `select='gt(scene,LOW)',metadata=print` filter to get a comprehensive list of potential cuts with their `pts` (presentation timestamp), `pts_time`, and `scene_score`. [electron/video/detectShotCuts.ts:8]()
*   `SHOT_CUT_DETECT_THRESHOLD` (0.1) is used as a low threshold to capture a wide range of cuts, allowing the UI to filter them based on user-adjustable sensitivity. [electron/video/detectShotCuts.ts:33]()
*   Duplicate cuts (often reported on adjacent frames by `ffmpeg`) are removed using `dedupeShotCuts` [electron/video/detectShotCuts.ts:146]() based on `SHOT_CUT_DEDUPE_FRAMES` (2 frames). [electron/video/detectShotCuts.ts:54]()
*   A maximum number of cuts (`MAX_CUTS = 120`) is enforced by `capShotCutsByScore` [electron/video/detectShotCuts.ts:180](), which prioritizes cuts with higher scene scores rather than truncating the video by time. This ensures full video coverage even with many cuts. [docs/plan/2026-09-22-shot-cut-truncation.md:8]()

#### 2. Audio Transcription

If configured, the audio track is extracted using `extractAudioTrack` [electron/video/extractAudioTrack.ts]() and then transcribed. The transcription can be done locally or via a cloud service. [electron/video/deconstructVideo.ts:87-92]()

#### 3. Visual Analysis (VLM)

For each detected shot, multiple frames (default `DECONSTRUCT_FRAMES_PER_SHOT = 3`) are extracted using `extractVideoFrameToAsset` [electron/video/extractVideoFrame.ts]() and fed to a Vision-Language Model (VLM). [electron/video/deconstructVideo.ts:167]()
*   The `buildShotAnalysisPrompt` function [electron/video/deconstructVideo.ts:175]() constructs a detailed prompt for the VLM, including custom columns defined by the user.
*   The VLM call is handled by `streamTextTask` [electron/ai/streamTextTask.ts](), which supports multi-image input. [electron/ai/streamTextTask.ts:29-30]()
*   Crucially, `maxRetries` for VLM calls during deconstruction is set to `0` to prevent excessive retries on rate-limiting errors (429), as these would amplify failure and cost. [electron/ai/streamTextTask.test.ts:40-42]()

#### 4. Result Aggregation

The results from shot-cut detection, audio transcription, and visual analysis are combined by `assignSegmentsToShots` [electron/video/shotTimeline.ts]() to populate the `ShotTableNode`'s rows.

#### Video Deconstruction Flow

```mermaid
graph TD
    A["ShotTableNode (Renderer)"] --> B["deconstructToShotTable(nodeId, videoUrl)"];
    B --> C["IPC Call: deconstructVideo (Main Process)"];

    subgraph Main Process
        C --> D["probeMediaMetadata(videoUrl)"];
        D --> E["detectShotCuts(videoUrl)"];
        E --> F["buildShotBoundaries()"];
        F --> G{Has Audio?};
        G -- "Yes" --> H["extractAudioTrack(videoUrl)"];
        H --> I["Transcribe Audio (Local/Cloud)"];
        I --> J["Transcript Segments"];
        G -- "No" --> K["Empty Transcript"];

        F --> L["For Each Shot Boundary"];
        L --> M["sampleSecondsForShot()"];
        M --> N["extractVideoFrameToAsset(framesPerShot)"];
        N --> O["buildShotAnalysisPrompt()"];
        O --> P["streamTextTask(VLM)"];
        P --> Q["Parsed VLM Output (shotSize, mood, visual, etc.)"];
        Q --> R["Collect Analyzed Shots"];

        J --> S["assignSegmentsToShots(shots, transcript)"];
        R --> S;
        S --> T["DeconstructVideoResult"];
    end

    T --> U["IPC Reply"];
    U --> V["ShotTableNode (Renderer): Update Node Meta"];
```
Sources:
- [src/workbench/generationCanvas/nodes/shotTable/ShotTableNode.tsx]()
- [electron/video/deconstructVideo.ts]()
- [electron/video/detectShotCuts.ts]()
- [electron/ai/streamTextTask.ts]()
- [electron/ai/streamTextTask.test.ts]()
- [docs/plan/2026-09-22-shot-cut-truncation.md]()
- [docs/plan/2026-10-11-canvas-ux-8-issues.md]()
- [electron/shared/canvas/shotTable.ts]()
- [tests/ux/storyboard-table-exec.walk.mjs]()

## Whiteboard Drawing Nodes

The Nomi codebase supports various drawing nodes, though specific implementation details for a generic "whiteboard" node are not explicitly detailed in the provided files. However, the `agent-artifact` node can display SVG content, which could be generated by an agent as a drawing.

## Panorama Viewer

No specific "panorama viewer" node implementation details were found in the provided files.

## Agent Artifact Nodes

The `AgentArtifactNode` is a specialized node type designed to display and manage artifacts generated by AI agents. These artifacts can be various file types, such as SVG, images, or text.

### Creation and Delivery

Agent artifacts are created through agent tool calls, specifically the `make_artifact` tool. [tests/ux/agent-artifact.walk.mjs:100]()
*   When an agent calls `make_artifact`, it provides `fileType`, `title`, and `content` (the raw data of the artifact). [tests/ux/agent-artifact.walk.mjs:102]()
*   The `deliverAgentArtifact` function [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts]() in the renderer process handles the actual materialization of the artifact.
*   It imports the artifact content as a local asset using `importWorkbenchLocalAssetFile` [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts:30]() and then creates a new canvas node of `kind: 'agent-artifact'` with a reference to the newly created `nomi-local://` asset URL. [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts:32-38]()

### Rendering

The `AgentArtifactNode` renders the artifact based on its `fileType`. For SVG artifacts, it typically uses an `<img>` tag pointing to the `nomi-local://` URL of the SVG asset. [tests/ux/agent-artifact.walk.mjs:121]()

### User Interaction

`AgentArtifactNode`s provide specific interactions:
*   **Download**: Users can download the raw artifact file.
*   **Solidify as Reference Image**: For visual artifacts, users can convert them into standard image nodes, making them editable or usable as references for other generations. [tests/ux/agent-artifact.walk.mjs:145]()

#### Agent Artifact Delivery Flow

```mermaid
graph TD
    A["User Prompt (Agent Panel)"] --> B["Agent (LLM)"];
    B --> C["Tool Call: make_artifact(fileType, title, content)"];
    C --> D["IPC: applyCanvasToolCall (Renderer)"];
    D --> E["deliverAgentArtifact(toolCall)"];
    E --> F["importWorkbenchLocalAssetFile(content, fileType)"];
    F --> G["Local Asset (nomi-local://asset/...)"];
    G --> H["createCanvasNode(kind: 'agent-artifact', result: { url: assetUrl })"];
    H --> I["Generation Canvas: AgentArtifactNode"];
    I --> J["Render Artifact (e.g., <img> for SVG)"];
```
Sources:
- [tests/ux/agent-artifact.walk.mjs]()
- [src/workbench/generationCanvas/agent/deliverAgentArtifact.ts]()
- [docs/plan/2026-09-06-agent-artifact-node.md]()

---

