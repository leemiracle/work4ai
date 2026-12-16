<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · extra page DOM Edit Overlay and Selection · fetched 2026-11-22 -->

# DOM Edit Overlay and Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/cli/src/capture/colorGrading.chromium.test.ts](packages/cli/src/capture/colorGrading.chromium.test.ts)
- [packages/core/src/colorGroups.test.ts](packages/core/src/colorGroups.test.ts)
- [packages/core/src/colorGroups.ts](packages/core/src/colorGroups.ts)
- [packages/core/src/runtime/editing/cropLift.ts](packages/core/src/runtime/editing/cropLift.ts)
- [packages/core/src/runtime/editingAgent.test.ts](packages/core/src/runtime/editingAgent.test.ts)
- [packages/core/src/runtime/editingAgent.ts](packages/core/src/runtime/editingAgent.ts)
- [packages/core/src/runtime/editingHandles.test.ts](packages/core/src/runtime/editingHandles.test.ts)
- [packages/core/src/runtime/editingHandles.ts](packages/core/src/runtime/editingHandles.ts)
- [packages/core/src/runtime/editingPort.test.ts](packages/core/src/runtime/editingPort.test.ts)
- [packages/core/src/runtime/editingPort.ts](packages/core/src/runtime/editingPort.ts)
- [packages/core/src/runtime/elementLabel.ts](packages/core/src/runtime/elementLabel.ts)
- [packages/studio-server/src/helpers/freezeFrame.test.ts](packages/studio-server/src/helpers/freezeFrame.test.ts)
- [packages/studio-server/src/helpers/freezeFrame.ts](packages/studio-server/src/helpers/freezeFrame.ts)
- [packages/studio-server/src/routes/freezeFrame.test.ts](packages/studio-server/src/routes/freezeFrame.test.ts)
- [packages/studio-server/src/routes/freezeFrame.ts](packages/studio-server/src/routes/freezeFrame.ts)
- [packages/studio/src/components/editor/DomEditOverlay.test.ts](packages/studio/src/components/editor/DomEditOverlay.test.ts)
- [packages/studio/src/components/editor/DomEditOverlay.tsx](packages/studio/src/components/editor/DomEditOverlay.tsx)
- [packages/studio/src/components/editor/domEditOverlayCropFrameLift.test.ts](packages/studio/src/components/editor/domEditOverlayCropFrameLift.test.ts)
- [packages/studio/src/components/editor/domEditOverlayGestures.ts](packages/studio/src/components/editor/domEditOverlayGestures.ts)
- [packages/studio/src/components/editor/domEditOverlayStartGesture.test.ts](packages/studio/src/components/editor/domEditOverlayStartGesture.test.ts)
- [packages/studio/src/components/editor/domEditOverlayStartGesture.ts](packages/studio/src/components/editor/domEditOverlayStartGesture.ts)
- [packages/studio/src/components/editor/manualOffsetDrag.test.ts](packages/studio/src/components/editor/manualOffsetDrag.test.ts)
- [packages/studio/src/components/editor/manualOffsetDrag.ts](packages/studio/src/components/editor/manualOffsetDrag.ts)
- [packages/studio/src/components/editor/plainTranslate.test.ts](packages/studio/src/components/editor/plainTranslate.test.ts)
- [packages/studio/src/components/editor/plainTranslate.ts](packages/studio/src/components/editor/plainTranslate.ts)
- [packages/studio/src/components/editor/previewDrafts.ts](packages/studio/src/components/editor/previewDrafts.ts)
- [packages/studio/src/components/editor/previewGestureStartRead.ts](packages/studio/src/components/editor/previewGestureStartRead.ts)
- [packages/studio/src/components/editor/previewSelection.ts](packages/studio/src/components/editor/previewSelection.ts)
- [packages/studio/src/components/editor/propertyPanelTransformCommit.test.ts](packages/studio/src/components/editor/propertyPanelTransformCommit.test.ts)
- [packages/studio/src/components/editor/propertyPanelTransformCommit.ts](packages/studio/src/components/editor/propertyPanelTransformCommit.ts)
- [packages/studio/src/components/editor/useDomEditNudge.test.tsx](packages/studio/src/components/editor/useDomEditNudge.test.tsx)
- [packages/studio/src/components/editor/useDomEditNudge.ts](packages/studio/src/components/editor/useDomEditNudge.ts)
- [packages/studio/src/components/editor/useDomEditOverlayGestures.ts](packages/studio/src/components/editor/useDomEditOverlayGestures.ts)
- [packages/studio/src/components/nle/CompositionBreadcrumb.tsx](packages/studio/src/components/nle/CompositionBreadcrumb.tsx)
- [packages/studio/src/hooks/elementOffsetStager.ts](packages/studio/src/hooks/elementOffsetStager.ts)
- [packages/studio/src/hooks/gsapMutationClient.test.ts](packages/studio/src/hooks/gsapMutationClient.test.ts)
- [packages/studio/src/hooks/gsapMutationClient.ts](packages/studio/src/hooks/gsapMutationClient.ts)
- [packages/studio/src/hooks/timelineTimingSync.test.ts](packages/studio/src/hooks/timelineTimingSync.test.ts)
- [packages/studio/src/hooks/useDomEditCommits.test.tsx](packages/studio/src/hooks/useDomEditCommits.test.tsx)
- [packages/studio/src/hooks/useDomGeometryCommit.test.tsx](packages/studio/src/hooks/useDomGeometryCommit.test.tsx)
- [packages/studio/src/hooks/useDomGeometryCommit.ts](packages/studio/src/hooks/useDomGeometryCommit.ts)
- [packages/studio/src/hooks/useDomGeometryCommits.test.tsx](packages/studio/src/hooks/useDomGeometryCommits.test.tsx)
- [packages/studio/src/hooks/useDomGeometryCommits.ts](packages/studio/src/hooks/useDomGeometryCommits.ts)
- [packages/studio/src/hooks/useEditorSave.ts](packages/studio/src/hooks/useEditorSave.ts)
- [packages/studio/src/hooks/useFreezeFrame.test.ts](packages/studio/src/hooks/useFreezeFrame.test.ts)
- [packages/studio/src/hooks/useFreezeFrame.ts](packages/studio/src/hooks/useFreezeFrame.ts)
- [packages/studio/src/hooks/useGroupCommits.ts](packages/studio/src/hooks/useGroupCommits.ts)
- [packages/studio/src/hooks/useGsapAwareEditing.test.tsx](packages/studio/src/hooks/useGsapAwareEditing.test.tsx)
- [packages/studio/src/hooks/useGsapAwareEditing.ts](packages/studio/src/hooks/useGsapAwareEditing.ts)
- [packages/studio/src/hooks/usePreviewPersistence.history.test.tsx](packages/studio/src/hooks/usePreviewPersistence.history.test.tsx)
- [packages/studio/src/hooks/usePreviewPersistence.ts](packages/studio/src/hooks/usePreviewPersistence.ts)
- [packages/studio/src/player/lib/bridgePlayback.ts](packages/studio/src/player/lib/bridgePlayback.ts)
- [packages/studio/src/player/lib/previewChannel.test.ts](packages/studio/src/player/lib/previewChannel.test.ts)
- [packages/studio/src/player/lib/previewChannel.ts](packages/studio/src/player/lib/previewChannel.ts)
- [packages/studio/src/player/lib/previewElements.test.ts](packages/studio/src/player/lib/previewElements.test.ts)
- [packages/studio/src/player/lib/previewElements.ts](packages/studio/src/player/lib/previewElements.ts)
- [packages/studio/src/utils/domEditSaveQueue.test.ts](packages/studio/src/utils/domEditSaveQueue.test.ts)
- [packages/studio/src/utils/domEditSaveQueue.ts](packages/studio/src/utils/domEditSaveQueue.ts)
- [packages/studio/src/utils/studioSaveDiagnostics.test.ts](packages/studio/src/utils/studioSaveDiagnostics.test.ts)
- [packages/studio/src/utils/studioSaveDiagnostics.ts](packages/studio/src/utils/studioSaveDiagnostics.ts)
- [scripts/package-size-budgets.json](scripts/package-size-budgets.json)

</details>



## 1. Purpose and Scope

The DOM Edit Overlay is the Studio canvas layer for selecting and directly manipulating elements in a preview composition. Its scope includes selection and group-selection presentation, pointer gestures, geometry and snapping, marquee selection, crop and off-canvas affordances, inline text editing, layer-related actions, and the callbacks that pass edits to persistence and commit logic. The overlay’s public props and its connected UI components are defined in `DomEditOverlay.tsx` [packages/studio/src/components/editor/DomEditOverlay.tsx:1-44](), [packages/studio/src/components/editor/DomEditOverlay.tsx:59-132]().

The preview runs in an iframe, so Studio obtains element descriptions, hit-test results, geometry, and layer data through the runtime editing channel rather than assuming direct access to the frame’s window. The channel uses typed requests and replies over a `MessagePort` [packages/core/src/runtime/editingPort.ts:1-10](), [packages/core/src/runtime/editingPort.ts:162-210](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/core/src/runtime/editingPort.ts`.

---

## 2. Core Components and Data Flow

`DomEditOverlay` renders the canvas interaction layer and receives selection state and edit callbacks from its owner. Gesture handling is split into helpers: the component imports gesture-state and geometry utilities, while `createDomEditOverlayGestureHandlers` owns pointer movement and release behavior [packages/studio/src/components/editor/DomEditOverlay.tsx:1-44](), [packages/studio/src/components/editor/DomEditOverlay.tsx:59-132](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:5-9](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:68-99](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`.

### 2.1 `DomEditOverlay` Component

`DomEditOverlay` is a memoized React component. Its inputs include the preview iframe, active composition path, single and group selections, hover selection, canvas input mode, and options that govern canvas movement [packages/studio/src/components/editor/DomEditOverlay.tsx:59-70](), [packages/studio/src/components/editor/DomEditOverlay.tsx:134-160]().

Its callback surface separates canvas interaction from edit commits:

| Callback | Role indicated by the component API |
|---|---|
| `onCanvasMouseDown`, `onCanvasPointerMove`, `onCanvasPointerLeave` | Forward canvas pointer interaction and hover updates [packages/studio/src/components/editor/DomEditOverlay.tsx:75-83]() |
| `onSelectionChange`, `onBlockedMove`, `onManualDragStart` | Report selection changes, blocked moves, and manual drag initiation [packages/studio/src/components/editor/DomEditOverlay.tsx:84-89]() |
| `onPathOffsetCommit`, `onGroupPathOffsetCommit` | Commit single-element or group path-offset changes [packages/studio/src/components/editor/DomEditOverlay.tsx:90-96]() |
| `onBoxSizeCommit`, `onRotationCommit`, `onStyleCommit` | Commit size, rotation, or style changes [packages/studio/src/components/editor/DomEditOverlay.tsx:97-105]() |
| `onMarqueeSelect`, `onDeleteSelection`, `onApplyZIndex` | Report marquee selection, deletion requests, and z-order patches [packages/studio/src/components/editor/DomEditOverlay.tsx:107-131]() |

The component composes marquee behavior, rectangle tracking, selection chrome, snap-guide rendering, crop support, off-canvas indicators, context-menu state, and inline text editing through imported helpers and subcomponents [packages/studio/src/components/editor/DomEditOverlay.tsx:6-44](). It also reads preview read-only state and distinguishes `"host"` from `"overlay"` canvas input modes [packages/studio/src/components/editor/DomEditOverlay.tsx:59-70](), [packages/studio/src/components/editor/DomEditOverlay.tsx:161-162](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.2 Gesture Handling and Geometry

`createDomEditOverlayGestureHandlers` coordinates active single-element gestures, group gestures, waiting presses, and blocked moves. It creates preview gesture starters, a group drag mover, and handlers for pointer movement [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:68-109]().

During pointer movement, a waiting press is promoted only after gesture movement is detected; otherwise the active gesture handler is called. When no gesture is active, pointer movement is forwarded to the canvas selection callback. Blocked moves track travel and suppress the next box click after crossing `BLOCKED_MOVE_THRESHOLD_PX` [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:111-142]().

For active gestures, the handler marks whether movement occurred, then branches by gesture kind. Rotation resolves an angle from the gesture center and pointer positions, updates the readout, and applies a rotation draft [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:150-170](). Drag computes pointer deltas, applies dominant-axis locking, and enters the snap-context path; rotated elements bypass edge snapping because the snap engine’s axis-aligned rectangle would otherwise shift unpredictably [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:173-180](). The overlay geometry utilities include oriented and shifted rectangle operations, and the gesture module imports these for gesture calculations [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:29-35]().

A drag draft is not necessarily a persisted edit. The gesture handler imports draft, restore, end-gesture, and commit helpers; the overlay exposes separate commit callbacks for position, group offsets, size, and rotation [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:12-28](), [packages/studio/src/components/editor/DomEditOverlay.tsx:90-105](). Sources: `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.3 Selection Chrome and Crop Handles

The overlay imports `DomEditSelectionChrome` and `DomEditGroupChrome` for selected-element and group presentation, and imports `hugRectForElement` and `useCropOverlay` for crop-related geometry and state [packages/studio/src/components/editor/DomEditOverlay.tsx:29-32](). It also imports `readDomEditSelectionShapeStyles` and `resolveBoxChromeClass`, indicating that selection shape styling and box-chrome class resolution are separate concerns [packages/studio/src/components/editor/DomEditOverlay.tsx:31-33]().

Crop behavior is connected to the overlay through the crop hook and crop geometry helper. The supplied excerpts establish these integration points but do not show the crop handle implementation or its exact drag/commit algorithm [packages/studio/src/components/editor/DomEditOverlay.tsx:29-33](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.4 Marquee Selection

The overlay imports `useMarqueeGestures`, `MarqueeOverlay`, and the `MarqueeSelectionMode` type. The `onMarqueeSelect` prop receives an array of selections and a selection mode, and may return a `DomSelectionResult` [packages/studio/src/components/editor/DomEditOverlay.tsx:6-9](), [packages/studio/src/components/editor/DomEditOverlay.tsx:107-110](). This defines the component boundary between marquee interaction and selection ownership; the provided excerpts do not include the marquee geometry algorithm itself. Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.5 Snap Engine Integration

The gesture handler imports `resolveSnapAdjustment`, `resolveEquidistanceGuides`, `snapEngagedForTravel`, and `SNAP_THRESHOLD_PX` from `snapEngine`. The drag path reads the gesture’s snap context after applying axis locking [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:50-56](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:173-180](). `DomEditOverlay` renders `SnapGuideOverlay` and carries `SnapGuidesState` as a type-level dependency [packages/studio/src/components/editor/DomEditOverlay.tsx:26-28](). The provided lines show the snapping integration points, but not the target-selection or threshold-resolution implementation. Sources: `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.6 Off-Canvas Indicators and Layers Panel

The overlay imports `ChildRectOutlines` and `OffCanvasIndicators`, and separately imports `useOffCanvasIndicators`. These are the component and hook integration points for off-canvas feedback [packages/studio/src/components/editor/DomEditOverlay.tsx:23-24](), [packages/studio/src/components/editor/DomEditOverlay.tsx:41-44]().

Layer data is exposed by the runtime editing protocol: `"layers"` is one of the typed request kinds, and `editingAgent.ts` imports `layersOf` from `editingLayers` [packages/core/src/runtime/editingPort.ts:168-210](), [packages/core/src/runtime/editingAgent.ts:24-34](). The overlay’s z-order callback receives resolved `ZOrderPatch[]`, the action that produced them, and a `crossed` sibling reference; its API documentation says the live DOM has not yet been mutated when this callback is invoked [packages/studio/src/components/editor/DomEditOverlay.tsx:117-131](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/core/src/runtime/editingPort.ts`, `packages/core/src/runtime/editingAgent.ts`.

### 2.7 Inline Text Editing

The overlay imports `useInlineTextEditing` and exposes `onTextEditingChange` to report whether text editing is active [packages/studio/src/components/editor/DomEditOverlay.tsx:34-36](), [packages/studio/src/components/editor/DomEditOverlay.tsx:67-70](). The supplied component excerpt establishes this integration but does not include the hook’s editing lifecycle or keyboard behavior. Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 2.8 Selection Management and Element Lifecycle

The overlay’s selection API supports a primary selection, optional group selections, and a hover selection [packages/studio/src/components/editor/DomEditOverlay.tsx:59-65](). Selection changes can request panel reveal or additive selection [packages/studio/src/components/editor/DomEditOverlay.tsx:84-87](). The component also accepts delete and z-order callbacks, so lifecycle operations are delegated through its props rather than defined as local persistence behavior [packages/studio/src/components/editor/DomEditOverlay.tsx:111-131]().

Preview element identities are frame-load scoped: `previewElements.ts` documents that a handle identifies an element for one frame load and must be freshly described after a reload [packages/studio/src/player/lib/previewElements.ts:1-4](). `readPreviewElement` validates runtime-provided element descriptions before Studio treats them as checked `PreviewElement` values [packages/studio/src/player/lib/previewElements.ts:29-32](), [packages/studio/src/player/lib/previewElements.ts:83-92]().

The commit boundary is asynchronous for geometry callbacks. Separately, `usePreviewPersistence` provides a DOM-edit save queue, queue-drain helpers, and a way to wait for pending saves; pending field edits are flushed before the DOM-edit queue is drained [packages/studio/src/components/editor/DomEditOverlay.tsx:90-105](), [packages/studio/src/hooks/usePreviewPersistence.ts:100-107](), [packages/studio/src/hooks/usePreviewPersistence.ts:168-189](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/player/lib/previewElements.ts`, `packages/studio/src/hooks/usePreviewPersistence.ts`.

---

## 3. Data Flow Overview and Mermaid Diagrams

The diagrams below connect canvas interaction concepts to the concrete component, hook, and runtime protocol entities shown in the supplied source excerpts [packages/studio/src/components/editor/DomEditOverlay.tsx:1-44](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:5-9](), [packages/core/src/runtime/editingPort.ts:162-210](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/core/src/runtime/editingPort.ts`.

### 3.1 User Interaction to Overlay Entities

**Diagram: Canvas gestures and visible overlay components**

```mermaid
graph TD
  UserInput["Pointer input"] --> DomEditOverlay["DomEditOverlay.tsx"]
  DomEditOverlay --> GestureFactory["createDomEditOverlayGestureHandlers"]
  GestureFactory --> GestureState["GestureState and GroupGestureState"]
  GestureFactory --> SnapEngine["snapEngine.ts"]
  DomEditOverlay --> SelectionChrome["DomEditSelectionChrome"]
  DomEditOverlay --> GroupChrome["DomEditGroupChrome"]
  DomEditOverlay --> Marquee["useMarqueeGestures and MarqueeOverlay"]
  DomEditOverlay --> Crop["useCropOverlay and hugRectForElement"]
  DomEditOverlay --> OffCanvas["useOffCanvasIndicators and OffCanvasIndicators"]
  DomEditOverlay --> InlineText["useInlineTextEditing"]
  DomEditOverlay --> SnapGuides["SnapGuideOverlay"]
```

Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx:1-44`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts:5-9`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts:50-56`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts:68-109`. Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`.

### 3.2 Preview Selection Reads to Runtime Entities

**Diagram: Selection queries across the preview editing channel**

```mermaid
sequenceDiagram
  participant Studio as "Studio: previewElements.ts"
  participant Channel as "previewChannel.ts:previewRequest"
  participant Client as "editingPort.ts:createEditingPortClient"
  participant Agent as "editingAgent.ts:HANDLERS"
  participant Frame as "Preview frame DOM"

  Studio->>Channel: "previewElementsAtPoint(iframe, x, y)"
  Channel->>Client: "request(elements-at-point)"
  Client->>Agent: "MessagePort request"
  Agent->>Frame: "elementsAtPoint and editing handles"
  Agent-->>Client: "typed reply"
  Client-->>Channel: "request result"
  Channel-->>Studio: "readHit-validated hits"
```

The request names and protocol version are defined in `editingPort.ts`; the runtime agent imports element-query helpers and registers typed handlers, while Studio’s preview helpers issue requests and validate the returned shapes [packages/core/src/runtime/editingPort.ts:162-210](), [packages/core/src/runtime/editingAgent.ts:24-34](), [packages/studio/src/player/lib/previewChannel.ts:87-97](), [packages/studio/src/player/lib/previewElements.ts:94-104](). Sources: `packages/core/src/runtime/editingPort.ts`, `packages/core/src/runtime/editingAgent.ts`, `packages/studio/src/player/lib/previewChannel.ts`, `packages/studio/src/player/lib/previewElements.ts`.

### 3.3 Gesture Commit and Persistence Queue

**Diagram: Gesture commit boundary and save draining**

```mermaid
flowchart LR
  PointerMove["onPointerMove"] --> Draft["apply manual drag or rotation draft"]
  Draft --> PointerRelease["onPointerUp and release handler"]
  PointerRelease --> CommitCallback["DomEditOverlay commit callback"]
  CommitCallback --> SaveQueue["queueDomEditSave"]
  SaveQueue --> Drain["drainPendingDomEditSaves"]
  Drain --> PendingFields["flushStudioPendingEdits"]
  Drain --> DomQueue["DomEditSaveQueue.waitForIdle"]
```

The gesture handler imports draft and commit helpers and defines pointer-move handling; the overlay declares asynchronous commit callbacks. Persistence queues DOM edits, drains pending fields first, then waits for the DOM-edit queue to become idle [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:12-28](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:111-123](), [packages/studio/src/components/editor/DomEditOverlay.tsx:90-105](), [packages/studio/src/hooks/usePreviewPersistence.ts:100-107](), [packages/studio/src/hooks/usePreviewPersistence.ts:168-189](). Sources: `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/hooks/usePreviewPersistence.ts`.

---

## 4. Detailed Technical Breakdown

### 4.1 `DomEditOverlay` Props and Interaction

The component API provides inputs for composition context, primary/group/hover selection, movement permissions, and canvas input mode [packages/studio/src/components/editor/DomEditOverlay.tsx:59-70](). It also accepts pointer callbacks, selection-change behavior, edit commits, marquee results, deletion requests, and z-order patch application [packages/studio/src/components/editor/DomEditOverlay.tsx:75-131]().

`canvasInput` distinguishes `"overlay"` from `"host"` input. The prop comment describes host mode as disabling marquee, box re-selection, and body drag when body dragging is not allowed, while still allowing Enter to open text editing [packages/studio/src/components/editor/DomEditOverlay.tsx:67-68](). The component reads preview read-only state and derives `hostInput` from the canvas mode [packages/studio/src/components/editor/DomEditOverlay.tsx:161-162](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.2 Gesture Handling (`useDomEditOverlayGestures.ts`)

The gesture factory owns pointer movement, pointer release, and pointer-state clearing; gesture start logic is delegated to `createPreviewGestureStarts` [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:5-9](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:93-99]().

Pointer movement first handles a matching waiting press. It ignores a press that has already been released or has not crossed the gesture threshold; otherwise it records movement and draws the waiting-press draft. If no matching waiting press exists, it moves the active gesture [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:111-120]().

For an active single-element gesture, rotation is resolved from the pointer and center coordinates and applied as a draft. Drag applies dominant-axis locking when Shift is held and then consults the gesture’s snap context. Group gestures use a dedicated group mover [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:144-180](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:88-109](). Sources: `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`.

### 4.3 Selection Chrome and Crop Integration

Selection rendering is composed through `DomEditSelectionChrome` and `DomEditGroupChrome`; crop behavior is connected through `useCropOverlay` and `hugRectForElement` [packages/studio/src/components/editor/DomEditOverlay.tsx:29-32](). The overlay also imports shape-style readers and a box-chrome class resolver [packages/studio/src/components/editor/DomEditOverlay.tsx:31-33](). The excerpts provided do not show the detailed handle layout, hit areas, or crop inset calculation, so those internals are not specified here. Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.4 Marquee and Multi-Selection

`useMarqueeGestures` and `MarqueeOverlay` are imported by the overlay, while `onMarqueeSelect` accepts the resulting selection list and `MarqueeSelectionMode` [packages/studio/src/components/editor/DomEditOverlay.tsx:6-9](), [packages/studio/src/components/editor/DomEditOverlay.tsx:107-110](). The component also accepts `groupSelections`, allowing a caller to supply group selection state separately from the primary selection [packages/studio/src/components/editor/DomEditOverlay.tsx:59-65](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.5 Snap Guides and Snapping Engine

The gesture module imports `snapEngine` functions for snap adjustment, equidistance guides, travel engagement, and the snap threshold [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:50-56](). The drag path establishes pointer deltas, applies Shift-based axis locking, and obtains the gesture’s snap context [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:173-180](). `SnapGuideOverlay` is part of the overlay composition [packages/studio/src/components/editor/DomEditOverlay.tsx:26-28](). Sources: `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.6 Off-Canvas Indicators

The overlay composes `ChildRectOutlines`, `OffCanvasIndicators`, and `useOffCanvasIndicators` [packages/studio/src/components/editor/DomEditOverlay.tsx:23-24](), [packages/studio/src/components/editor/DomEditOverlay.tsx:41-44](). These names establish the UI integration points; the provided excerpts do not show the indicator placement or off-canvas detection algorithm. Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.7 Inline Text Editing

`useInlineTextEditing` is imported by `DomEditOverlay`, and the component exposes `onTextEditingChange` [packages/studio/src/components/editor/DomEditOverlay.tsx:34-36](), [packages/studio/src/components/editor/DomEditOverlay.tsx:67-70](). The component API comment for host input also documents that Enter remains available to open text editing in that mode [packages/studio/src/components/editor/DomEditOverlay.tsx:67-68](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`.

### 4.8 Element Lifecycle Operations and Commit Hooks

The overlay delegates edits through explicit callbacks for path offsets, group offsets, box size, rotation, style, deletion, and z-order application [packages/studio/src/components/editor/DomEditOverlay.tsx:90-105](), [packages/studio/src/components/editor/DomEditOverlay.tsx:111-131](). Gesture code imports draft, restore, end-gesture, and commit helpers, separating interactive preview from commit work [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:12-28]().

`usePreviewPersistence` constructs a DOM-edit save queue and exposes helpers to enqueue saves, drain pending edits, wait for pending saves, and settle current edits [packages/studio/src/hooks/usePreviewPersistence.ts:145-178](), [packages/studio/src/hooks/usePreviewPersistence.ts:180-189](). Its `drainStudioSaveQueues` helper flushes pending fields first and returns early if that drain is not clean; only then does it wait for the DOM queue [packages/studio/src/hooks/usePreviewPersistence.ts:100-107]().

For manual position edits, persistence also installs preview reapplication logic that reads the iframe document and calls `reapplyPositionEditsAfterSeek`; installation is repeated immediately, on animation frame, and at configured delays [packages/studio/src/hooks/usePreviewPersistence.ts:75-98](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/hooks/usePreviewPersistence.ts`.

---

## 5. Technical Summary Table of Key Files

| File | Responsibility evidenced by supplied excerpts |
|---|---|
| `packages/studio/src/components/editor/DomEditOverlay.tsx` | Overlay props, callback contract, subcomponent and hook composition, selection and lifecycle action interfaces [packages/studio/src/components/editor/DomEditOverlay.tsx:1-44](), [packages/studio/src/components/editor/DomEditOverlay.tsx:59-132]() |
| `packages/studio/src/components/editor/useDomEditOverlayGestures.ts` | Gesture handler factory, waiting presses, blocked moves, group drag, rotation and drag paths, snap-engine integration [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:68-109](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:111-180]() |
| `packages/studio/src/player/lib/previewChannel.ts` | Preview editing client lifecycle and typed requests to the frame [packages/studio/src/player/lib/previewChannel.ts:26-39](), [packages/studio/src/player/lib/previewChannel.ts:87-97]() |
| `packages/studio/src/player/lib/previewElements.ts` | Validated preview element descriptions, hit-test requests, and handle-based describe requests [packages/studio/src/player/lib/previewElements.ts:29-32](), [packages/studio/src/player/lib/previewElements.ts:83-134]() |
| `packages/core/src/runtime/editingPort.ts` | Editing protocol request kinds and shared wire types [packages/core/src/runtime/editingPort.ts:162-210]() |
| `packages/core/src/runtime/editingAgent.ts` | Runtime-side editing handlers and imported element, geometry, layer, and gesture helpers [packages/core/src/runtime/editingAgent.ts:24-46](), [packages/core/src/runtime/editingAgent.ts:68-73]() |
| `packages/studio/src/hooks/usePreviewPersistence.ts` | DOM-edit save queue, pending-edit draining, and preview position reapplication after seek [packages/studio/src/hooks/usePreviewPersistence.ts:83-107](), [packages/studio/src/hooks/usePreviewPersistence.ts:145-189]() |

Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/player/lib/previewChannel.ts`, `packages/studio/src/player/lib/previewElements.ts`, `packages/core/src/runtime/editingPort.ts`, `packages/core/src/runtime/editingAgent.ts`, `packages/studio/src/hooks/usePreviewPersistence.ts`.

---

## Summary

The DOM editing path has three useful boundaries: `DomEditOverlay` owns the canvas-facing API and composes selection UI; `createDomEditOverlayGestureHandlers` interprets pointer movement and produces gesture drafts; and callback/persistence layers handle commits and queued saves [packages/studio/src/components/editor/DomEditOverlay.tsx:59-132](), [packages/studio/src/components/editor/useDomEditOverlayGestures.ts:68-99](), [packages/studio/src/hooks/usePreviewPersistence.ts:168-189]().

When selection depends on preview-frame DOM data, Studio requests it through `previewChannel.ts` and validates returned element descriptions in `previewElements.ts`. The runtime editing protocol defines the request kinds and the runtime agent supplies the frame-side handlers [packages/studio/src/player/lib/previewChannel.ts:87-97](), [packages/studio/src/player/lib/previewElements.ts:83-104](), [packages/core/src/runtime/editingPort.ts:162-210](), [packages/core/src/runtime/editingAgent.ts:24-34](). Sources: `packages/studio/src/components/editor/DomEditOverlay.tsx`, `packages/studio/src/components/editor/useDomEditOverlayGestures.ts`, `packages/studio/src/hooks/usePreviewPersistence.ts`, `packages/studio/src/player/lib/previewChannel.ts`, `packages/studio/src/player/lib/previewElements.ts`, `packages/core/src/runtime/editingPort.ts`, `packages/core/src/runtime/editingAgent.ts`.

---

