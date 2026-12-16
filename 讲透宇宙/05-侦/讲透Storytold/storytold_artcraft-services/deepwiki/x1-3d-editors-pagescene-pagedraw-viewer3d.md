<!-- source: DeepWiki mcp.deepwiki.com · repo storytold/artcraft-services · extra page 3D Editors: PageScene, PageDraw & Viewer3D · fetched 2026-11-16 -->

# 3D Editors: PageScene, PageDraw & Viewer3D

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [frontend/apps/artcraft-webapp/src/pages/pagedraw/base-image-selector.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/base-image-selector.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagedraw/pagedraw.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/pagedraw.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagedraw/web-adapter.tsx](frontend/apps/artcraft-webapp/src/pages/pagedraw/web-adapter.tsx)
- [frontend/apps/artcraft-webapp/src/pages/pagescene/web-adapter.tsx](frontend/apps/artcraft-webapp/src/pages/pagescene/web-adapter.tsx)
- [frontend/libs/api/src/lib/MediaFilesApi.ts](frontend/libs/api/src/lib/MediaFilesApi.ts)
- [frontend/libs/api/src/lib/ProjectsApi.ts](frontend/libs/api/src/lib/ProjectsApi.ts)
- [frontend/libs/api/src/lib/TagsApi.ts](frontend/libs/api/src/lib/TagsApi.ts)
- [frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts](frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts)
- [frontend/libs/components/pagedraw/src/index.ts](frontend/libs/components/pagedraw/src/index.ts)
- [frontend/libs/components/pagedraw/src/lib/BlankCanvasModal.tsx](frontend/libs/components/pagedraw/src/lib/BlankCanvasModal.tsx)
- [frontend/libs/components/pagedraw/src/lib/HistoryStack.tsx](frontend/libs/components/pagedraw/src/lib/HistoryStack.tsx)
- [frontend/libs/components/pagedraw/src/lib/PageDraw.tsx](frontend/libs/components/pagedraw/src/lib/PageDraw.tsx)
- [frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx](frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx)
- [frontend/libs/components/pagedraw/src/lib/adapter.ts](frontend/libs/components/pagedraw/src/lib/adapter.ts)
- [frontend/libs/components/pagedraw/src/lib/components/ui/ContextMenu.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/ContextMenu.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SideToolbar.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SideToolbar.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SliderWithIndicator.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SliderWithIndicator.tsx)
- [frontend/libs/components/pagedraw/src/lib/components/ui/SplitPane.tsx](frontend/libs/components/pagedraw/src/lib/components/ui/SplitPane.tsx)
- [frontend/libs/components/pagedraw/src/lib/pagedraw.css](frontend/libs/components/pagedraw/src/lib/pagedraw.css)
- [frontend/libs/components/pagedraw/src/lib/stores/SceneState.ts](frontend/libs/components/pagedraw/src/lib/stores/SceneState.ts)
- [frontend/libs/components/pagedraw/src/lib/types.ts](frontend/libs/components/pagedraw/src/lib/types.ts)
- [frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.ts](frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.ts)
- [frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.worker.ts](frontend/libs/components/pagedraw/src/lib/utilities/generatePipeline.worker.ts)
- [frontend/libs/components/pagescene/CLAUDE.md](frontend/libs/components/pagescene/CLAUDE.md)
- [frontend/libs/components/pagescene/src/index.ts](frontend/libs/components/pagescene/src/index.ts)
- [frontend/libs/components/pagescene/src/lib/PageSceneStore.ts](frontend/libs/components/pagescene/src/lib/PageSceneStore.ts)
- [frontend/libs/components/pagescene/src/lib/actions/timeline.ts](frontend/libs/components/pagescene/src/lib/actions/timeline.ts)
- [frontend/libs/components/pagescene/src/lib/adapter.ts](frontend/libs/components/pagescene/src/lib/adapter.ts)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/LoadUserScenes/LoadUserScenes.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/LoadUserScenes/LoadUserScenes.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ScenePicker/SceneCard.tsx](frontend/libs/components/pagescene/src/lib/comps/ControlsTopButtons/ScenePicker/SceneCard.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/MotionPopover.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/MotionPopover.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx)
- [frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx](frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx)
- [frontend/libs/components/pagescene/src/lib/engine/EngineStoreBridge.ts](frontend/libs/components/pagescene/src/lib/engine/EngineStoreBridge.ts)
- [frontend/libs/components/pagescene/src/lib/engine/animation/CharacterAnimationManager.ts](frontend/libs/components/pagescene/src/lib/engine/animation/CharacterAnimationManager.ts)
- [frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts](frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts)
- [frontend/libs/components/pagescene/src/lib/engine/timeline/types.ts](frontend/libs/components/pagescene/src/lib/engine/timeline/types.ts)
- [frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx](frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx)

</details>



This page details the architecture, state management, UI composition, and rendering pipelines for the 3D and 2D canvas editors (`pagescene`, `pagedraw`, `viewer-3d`), alongside asset upload modals within the frontend workspace.

---

## 1. PageScene Engine Architecture & State Management

The `pagescene` library (`frontend/libs/components/pagescene`) implements a full Three.js scene editor complete with object manipulation, cameras, lighting, and an animation timeline.

Data flows unidirectionally from the underlying Three.js engine through a typed event bus and `EngineStoreBridge`, updating the central Zustand store (`PageSceneStore.ts`) which drives React UI components `[frontend/libs/components/pagescene/CLAUDE.md:58-64]`.

```mermaid
graph TD
    ThreeEngine[""Three.js Editor & Scene""] -->|Events| EventBus[""Typed Event Bus""]
    EventBus -->|Sync| Bridge[""EngineStoreBridge.ts""]
    Bridge -->|Updates| Store[""PageSceneStore.ts""]
    Store -->|Re-renders| ReactUI[""Stage3DBody.tsx & Controls3D""]
    ReactUI -->|Dispatches| Actions[""actions/ (timeline, scene)""]
    Actions -->|Mutates| ThreeEngine
```
*Sources: `frontend/libs/components/pagescene/CLAUDE.md:58-64`, `frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:1-212`*

The central state interface `PageSceneState` manages scene contents, active cameras, mode selections (`build` vs `record`), transform controls, and timeline data `[frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:166-212]`.

Sources: `frontend/libs/components/pagescene/CLAUDE.md:58-64`, `frontend/libs/components/pagescene/src/lib/PageSceneStore.ts:1-212`

---

## 2. Stage3D UI: Layout, Controls, Outliner & Timeline

`Stage3DBody` serves as the primary composition container for the 3D editor workspace, mounting canvases, toolbars, the `Outliner` panel, and the animation timeline `[frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145]()`.

```mermaid
graph TD
    Stage3D[""Stage3D.tsx""] --> Body[""Stage3DBody.tsx""]
    Body --> Canvas[""EditorCanvas / EngineCanvases""]
    Body --> TopControls[""Controls3D.tsx & ControlsTopButtons.tsx""]
    Body --> Outliner[""Outliner.tsx""]
    Body --> Timeline[""TimelineEditor.tsx & TimelineClipRow.tsx""]
    Timeline --> Motion[""MotionPopover.tsx""]
```
*Sources: `frontend/libs/components/pagescene/src/lib/Stage3D.tsx:4-5`(), `frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:1-68`()*

### Timeline & Animation Clips
The expanded multi-track timeline (`TimelineEditor`) replaces the prompt box when active, providing per-object track rows, keyframe editing, and clip lanes `[frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:42-82]`.

Each animated object can have shared clip rows (`TimelineClipRow`) supporting drag-and-drop movement, edge trimming, loop toggling, and baked clip inspection `[frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx:48-61]`. Easing and transitions between keyframes or clips are configured using `MotionPopover`. The `TimelineController` manages the underlying animation data, including `TimelineUndoSnapshot` for undo/redo functionality `[frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts:35-38]`. Actions like `addKeyframe`, `deleteKeyframe`, `moveKeyframe`, `setKeyframeEasing`, `addClipToCharacter`, and `addBakedClipToObject` are dispatched via `timeline.ts` to interact with the `TimelineController` `[frontend/libs/components/pagescene/src/lib/actions/timeline.ts:31-182]`.

Sources: `frontend/libs/components/pagescene/src/lib/Stage3DBody.tsx:1-145`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineEditor.tsx:1-168`(), `frontend/libs/components/pagescene/src/lib/comps/Timeline/TimelineClipRow.tsx:1-181`(), `frontend/libs/components/pagescene/src/lib/engine/editor/TimelineController.ts:35-38`(), `frontend/libs/components/pagescene/src/lib/actions/timeline.ts:31-182`()

---

## 3. PageDraw: 2D Paint Surface, Konva Integration & 3D Interop

`PageDraw` (`frontend/libs/components/pagedraw`) provides a 2D painting and inpainting surface built on Konva (`react-konva`).

### Paint Surface & Layers
`PaintSurface` manages discrete Konva layers, including the background layer (`BG_LAYER_ID`), the drawing/stroke layer (`DRAW_LAYER_ID`), and the hidden inpaint mask layer (`INPAINT_LAYER_ID`) `[frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:60-62]`. The `useSceneStore` manages the state for the paint surface, including `baseImageBitmap`, `brushOpacity`, `currentShape`, `shapeColor`, and actions like `selectNode`, `addLineNode`, `addNode`, `updateLineNode`, `updateNode`, `moveNode`, `moveLineNode`, `saveState`, and `setActiveTool` `[frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:111-125]`.

```mermaid
graph TD
    PageDrawContainer[""PageDraw.tsx""] --> PaintSurface[""PaintSurface.tsx""]
    PaintSurface --> BgLayer[""BG_LAYER_ID (Base Image / Checkerboard)""]
    PaintSurface --> DrawLayer[""DRAW_LAYER_ID (Shapes & Strokes)""]
    PaintSurface --> MaskLayer[""INPAINT_LAYER_ID (Inpaint Mask)""]
    PaintSurface --> Transformer[""Konva.Transformer""]
    PageDrawContainer --> Overlay[""Model3DOverlay.tsx""]
```
*Sources: `frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:1-53`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:60-62`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:111-125`()*

### 3D Model Overlay Interop
`Model3DOverlay` and `render3DModel` utilities allow 3D assets to be rendered directly into 2D canvas layers with scrub controls (`Edit3DScrubControls`) for positioning 3D models within 2D compositions `[frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:43-52]`. The `Edit3DButton` component provides a UI element to trigger editing of a 3D node `[frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:91-162]`.

Sources: `frontend/libs/components/pagedraw/src/lib/PageDraw.tsx:1-162`(), `frontend/libs/components/pagedraw/src/lib/PaintSurface.tsx:1-125`()

---

## 4. Viewer3D & Asset Upload Modals

The `viewer-3d` package (`frontend/libs/components/viewer-3d`) implements a standalone Three.js viewer capable of rendering GLTF/GLB models and Gaussian splat assets (`SplatMesh` via `@sparkjsdev/spark`) `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-10]`.

### Key Viewer Features
- **Camera Framing**: Automatically computes bounding boxes (`computeModelBox`) with fallback traversals for bone/node hierarchies to avoid NaN camera projections `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:26-40]`.
- **Animation Playback**: Manages `THREE.AnimationMixer` and clip selectors for rigged meshes `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:73-77]`.
- **Skeleton & Rig Helpers**: Supports `THREE.SkeletonHelper` for standard rigs and custom `NodeHierarchyHelper` for mesh-less skeleton exports `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:79-88]`.
- **Rest Pose Preservation**: Captures local transforms at load time to safely reset models without corruption from inverse bind matrices `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:105-116]`.
- **Model Loading**: Uses `GLTFLoader` for GLB/GLTF models and `SplatMesh` for Gaussian splats `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:4-5]`. The `modelUrl` and `previewUrl` props determine the asset to load `[frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:43-44]`.

### Upload Modals
Specialized asset upload components (`UploadFiles3D.tsx`, `UploadFilesSplat.tsx`) handle file validation, preview generation on canvas (`loadPreviewOnCanvas.ts`), and direct API integration for 3D meshes and splats. The `MediaFilesApi` is used for listing and retrieving media files, which can include 3D assets `[frontend/libs/api/src/lib/MediaFilesApi.ts:1-216]`. The `useGenerationJobs` hook also handles 3D media classes like "object" and "splat" for tracking generation progress and displaying thumbnails `[frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts:72-77]`.

Sources: `frontend/libs/components/viewer-3d/src/lib/viewer-3d.tsx:1-184`(), `frontend/libs/api/src/lib/MediaFilesApi.ts:1-216`(), `frontend/libs/components/generation-list/src/lib/useGenerationJobs.ts:72-77`()

---

