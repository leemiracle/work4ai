<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · extra page Timeline Editing and Playback Sync · fetched 2026-11-22 -->

# Timeline Editing and Playback Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/contracts/2026-10-07-document-idle-readiness.html](docs/contracts/2026-10-07-document-idle-readiness.html)
- [packages/core/src/compositionReadiness.test.ts](packages/core/src/compositionReadiness.test.ts)
- [packages/core/src/compositionReadiness.ts](packages/core/src/compositionReadiness.ts)
- [packages/core/src/lottieReadiness.ts](packages/core/src/lottieReadiness.ts)
- [packages/core/src/runtime/editing/scenes.test.ts](packages/core/src/runtime/editing/scenes.test.ts)
- [packages/core/src/runtime/editing/scenes.ts](packages/core/src/runtime/editing/scenes.ts)
- [packages/core/src/runtime/editingElement.ts](packages/core/src/runtime/editingElement.ts)
- [packages/core/src/runtime/scrubAudio.test.ts](packages/core/src/runtime/scrubAudio.test.ts)
- [packages/core/src/runtime/scrubAudio.ts](packages/core/src/runtime/scrubAudio.ts)
- [packages/core/src/runtime/startResolver.test.ts](packages/core/src/runtime/startResolver.test.ts)
- [packages/core/src/runtime/startResolver.ts](packages/core/src/runtime/startResolver.ts)
- [packages/core/src/runtime/timeline.test.ts](packages/core/src/runtime/timeline.test.ts)
- [packages/core/src/runtime/timeline.ts](packages/core/src/runtime/timeline.ts)
- [packages/parsers/src/referenceResolver.test.ts](packages/parsers/src/referenceResolver.test.ts)
- [packages/parsers/src/referenceResolver.ts](packages/parsers/src/referenceResolver.ts)
- [packages/producer/src/services/render/wrappedMountTiming.integration.test.ts](packages/producer/src/services/render/wrappedMountTiming.integration.test.ts)
- [packages/studio/src/components/editor/GsapAddAnimationControl.tsx](packages/studio/src/components/editor/GsapAddAnimationControl.tsx)
- [packages/studio/src/components/editor/domEditingDom.ts](packages/studio/src/components/editor/domEditingDom.ts)
- [packages/studio/src/components/editor/gsapAnimationCallbacks.test.ts](packages/studio/src/components/editor/gsapAnimationCallbacks.test.ts)
- [packages/studio/src/components/editor/keyframeRetime.test.ts](packages/studio/src/components/editor/keyframeRetime.test.ts)
- [packages/studio/src/components/editor/keyframeRetime.ts](packages/studio/src/components/editor/keyframeRetime.ts)
- [packages/studio/src/components/nle/NLEPreview.test.ts](packages/studio/src/components/nle/NLEPreview.test.ts)
- [packages/studio/src/components/nle/NLEPreview.tsx](packages/studio/src/components/nle/NLEPreview.tsx)
- [packages/studio/src/components/nle/PreviewZoomOverlay.tsx](packages/studio/src/components/nle/PreviewZoomOverlay.tsx)
- [packages/studio/src/components/nle/previewStage.ts](packages/studio/src/components/nle/previewStage.ts)
- [packages/studio/src/components/nle/previewZoom.test.ts](packages/studio/src/components/nle/previewZoom.test.ts)
- [packages/studio/src/components/nle/previewZoom.ts](packages/studio/src/components/nle/previewZoom.ts)
- [packages/studio/src/components/nle/useTimelineEditCallbacks.test.ts](packages/studio/src/components/nle/useTimelineEditCallbacks.test.ts)
- [packages/studio/src/components/nle/useTimelineEditCallbacks.test.tsx](packages/studio/src/components/nle/useTimelineEditCallbacks.test.tsx)
- [packages/studio/src/components/nle/useTimelineEditCallbacks.ts](packages/studio/src/components/nle/useTimelineEditCallbacks.ts)
- [packages/studio/src/contexts/TimelineEditContext.tsx](packages/studio/src/contexts/TimelineEditContext.tsx)
- [packages/studio/src/hooks/stackingReorder.sealed.test.ts](packages/studio/src/hooks/stackingReorder.sealed.test.ts)
- [packages/studio/src/hooks/timelineMoveAdapter.ts](packages/studio/src/hooks/timelineMoveAdapter.ts)
- [packages/studio/src/hooks/useElementLifecycleOps.ts](packages/studio/src/hooks/useElementLifecycleOps.ts)
- [packages/studio/src/hooks/useGsapSelectionHandlers.test.tsx](packages/studio/src/hooks/useGsapSelectionHandlers.test.tsx)
- [packages/studio/src/hooks/useGsapSelectionHandlers.ts](packages/studio/src/hooks/useGsapSelectionHandlers.ts)
- [packages/studio/src/hooks/useKeyframeKeyboard.ts](packages/studio/src/hooks/useKeyframeKeyboard.ts)
- [packages/studio/src/player/components/Player.sealed.test.ts](packages/studio/src/player/components/Player.sealed.test.ts)
- [packages/studio/src/player/components/Player.test.ts](packages/studio/src/player/components/Player.test.ts)
- [packages/studio/src/player/components/Player.tsx](packages/studio/src/player/components/Player.tsx)
- [packages/studio/src/player/components/TextClipContent.test.ts](packages/studio/src/player/components/TextClipContent.test.ts)
- [packages/studio/src/player/components/Timeline.bandEscape.test.tsx](packages/studio/src/player/components/Timeline.bandEscape.test.tsx)
- [packages/studio/src/player/components/previewAssetWait.test.ts](packages/studio/src/player/components/previewAssetWait.test.ts)
- [packages/studio/src/player/components/previewAssetWait.ts](packages/studio/src/player/components/previewAssetWait.ts)
- [packages/studio/src/player/components/timelineCallbacks.ts](packages/studio/src/player/components/timelineCallbacks.ts)
- [packages/studio/src/player/components/timelineClipDragCommit.test.ts](packages/studio/src/player/components/timelineClipDragCommit.test.ts)
- [packages/studio/src/player/components/timelineClipDragCommit.ts](packages/studio/src/player/components/timelineClipDragCommit.ts)
- [packages/studio/src/player/components/timelineClipDragGestureLifecycle.test.ts](packages/studio/src/player/components/timelineClipDragGestureLifecycle.test.ts)
- [packages/studio/src/player/components/timelineClipDragGestureLifecycle.ts](packages/studio/src/player/components/timelineClipDragGestureLifecycle.ts)
- [packages/studio/src/player/components/timelineClipDragPreview.test.ts](packages/studio/src/player/components/timelineClipDragPreview.test.ts)
- [packages/studio/src/player/components/timelineClipDragPreview.ts](packages/studio/src/player/components/timelineClipDragPreview.ts)
- [packages/studio/src/player/components/timelineClipDragTypes.ts](packages/studio/src/player/components/timelineClipDragTypes.ts)
- [packages/studio/src/player/components/timelineCollision.test.ts](packages/studio/src/player/components/timelineCollision.test.ts)
- [packages/studio/src/player/components/timelineCollision.ts](packages/studio/src/player/components/timelineCollision.ts)
- [packages/studio/src/player/components/timelineDragLanding.ts](packages/studio/src/player/components/timelineDragLanding.ts)
- [packages/studio/src/player/components/timelineMarquee.test.ts](packages/studio/src/player/components/timelineMarquee.test.ts)
- [packages/studio/src/player/components/timelineMarquee.ts](packages/studio/src/player/components/timelineMarquee.ts)
- [packages/studio/src/player/components/timelineMultiDragPreview.test.ts](packages/studio/src/player/components/timelineMultiDragPreview.test.ts)
- [packages/studio/src/player/components/timelineMultiDragPreview.ts](packages/studio/src/player/components/timelineMultiDragPreview.ts)
- [packages/studio/src/player/components/timelineStackingSync.test.ts](packages/studio/src/player/components/timelineStackingSync.test.ts)
- [packages/studio/src/player/components/timelineStackingSync.ts](packages/studio/src/player/components/timelineStackingSync.ts)
- [packages/studio/src/player/components/timelineViewModel.ts](packages/studio/src/player/components/timelineViewModel.ts)
- [packages/studio/src/player/components/useTimelineClipDrag.resize.test.tsx](packages/studio/src/player/components/useTimelineClipDrag.resize.test.tsx)
- [packages/studio/src/player/components/useTimelineClipDrag.ts](packages/studio/src/player/components/useTimelineClipDrag.ts)
- [packages/studio/src/player/components/useTimelineClipRenderWindow.ts](packages/studio/src/player/components/useTimelineClipRenderWindow.ts)
- [packages/studio/src/player/components/useTimelineRangeSelection.test.tsx](packages/studio/src/player/components/useTimelineRangeSelection.test.tsx)
- [packages/studio/src/player/components/useTimelineRangeSelection.ts](packages/studio/src/player/components/useTimelineRangeSelection.ts)
- [packages/studio/src/player/components/useTimelineRangeSelectionScrub.test.tsx](packages/studio/src/player/components/useTimelineRangeSelectionScrub.test.tsx)
- [packages/studio/src/player/components/useTimelineStackingSync.test.tsx](packages/studio/src/player/components/useTimelineStackingSync.test.tsx)
- [packages/studio/src/player/components/useTimelineStackingSync.ts](packages/studio/src/player/components/useTimelineStackingSync.ts)
- [packages/studio/src/player/hooks/playbackAdapterResolution.ts](packages/studio/src/player/hooks/playbackAdapterResolution.ts)
- [packages/studio/src/player/hooks/timelinePlayerSync.test.ts](packages/studio/src/player/hooks/timelinePlayerSync.test.ts)
- [packages/studio/src/player/hooks/timelinePlayerSync.ts](packages/studio/src/player/hooks/timelinePlayerSync.ts)
- [packages/studio/src/player/hooks/timelinePlayerTestHarness.ts](packages/studio/src/player/hooks/timelinePlayerTestHarness.ts)
- [packages/studio/src/player/hooks/usePreviewFirstFrameTelemetry.sealed.test.ts](packages/studio/src/player/hooks/usePreviewFirstFrameTelemetry.sealed.test.ts)
- [packages/studio/src/player/hooks/usePreviewFirstFrameTelemetry.ts](packages/studio/src/player/hooks/usePreviewFirstFrameTelemetry.ts)
- [packages/studio/src/player/hooks/useShadowPreviewReload.ts](packages/studio/src/player/hooks/useShadowPreviewReload.ts)
- [packages/studio/src/player/hooks/useTimelinePlayer.reloadStill.test.ts](packages/studio/src/player/hooks/useTimelinePlayer.reloadStill.test.ts)
- [packages/studio/src/player/hooks/useTimelinePlayer.seek.test.ts](packages/studio/src/player/hooks/useTimelinePlayer.seek.test.ts)
- [packages/studio/src/player/hooks/useTimelinePlayer.shadowReload.test.ts](packages/studio/src/player/hooks/useTimelinePlayer.shadowReload.test.ts)
- [packages/studio/src/player/hooks/useTimelinePlayer.test.ts](packages/studio/src/player/hooks/useTimelinePlayer.test.ts)
- [packages/studio/src/player/hooks/useTimelinePlayer.ts](packages/studio/src/player/hooks/useTimelinePlayer.ts)
- [packages/studio/src/player/hooks/useTimelineSyncCallbacks.sealed.test.ts](packages/studio/src/player/hooks/useTimelineSyncCallbacks.sealed.test.ts)
- [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts](packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts)
- [packages/studio/src/player/lib/frameToken.ts](packages/studio/src/player/lib/frameToken.ts)
- [packages/studio/src/player/lib/playbackShortcuts.ts](packages/studio/src/player/lib/playbackShortcuts.ts)
- [packages/studio/src/player/lib/playbackTypes.ts](packages/studio/src/player/lib/playbackTypes.ts)
- [packages/studio/src/player/lib/timelineDOM.test.ts](packages/studio/src/player/lib/timelineDOM.test.ts)
- [packages/studio/src/player/lib/timelineDOM.ts](packages/studio/src/player/lib/timelineDOM.ts)
- [packages/studio/src/player/lib/timelineElementHelpers.ts](packages/studio/src/player/lib/timelineElementHelpers.ts)
- [packages/studio/src/player/lib/timelineIframeHelpers.test.ts](packages/studio/src/player/lib/timelineIframeHelpers.test.ts)
- [packages/studio/src/player/lib/timelineIframeHelpers.ts](packages/studio/src/player/lib/timelineIframeHelpers.ts)
- [packages/studio/src/player/lib/timelineText.ts](packages/studio/src/player/lib/timelineText.ts)
- [packages/studio/src/player/sceneSwap.sealed.test.ts](packages/studio/src/player/sceneSwap.sealed.test.ts)
- [packages/studio/src/player/sceneSwap.test.ts](packages/studio/src/player/sceneSwap.test.ts)
- [packages/studio/src/player/sceneSwap.ts](packages/studio/src/player/sceneSwap.ts)
- [packages/studio/src/player/store/playerStore.test.ts](packages/studio/src/player/store/playerStore.test.ts)
- [packages/studio/src/player/store/playerStore.ts](packages/studio/src/player/store/playerStore.ts)
- [packages/studio/src/player/store/timelineElement.ts](packages/studio/src/player/store/timelineElement.ts)
- [packages/studio/src/timelineStackingSyncExport.test.tsx](packages/studio/src/timelineStackingSyncExport.test.tsx)
- [packages/studio/src/utils/previewCompositionSize.test.ts](packages/studio/src/utils/previewCompositionSize.test.ts)
- [packages/studio/src/utils/previewCompositionSize.ts](packages/studio/src/utils/previewCompositionSize.ts)

</details>



## Purpose and scope

This page describes the Studio boundary between preview playback, the timeline model, and timeline-edit state. It covers the visible synchronization code, the timeline element representation, and the edit-related state and interfaces identifiable in the supplied source excerpts. The supplied excerpts do not include the implementations for the seek loop, clip gesture handlers, asset drop, clipboard operations, or the timeline edit provider’s callback bodies; those details are identified as gaps rather than inferred. [packages/studio/src/player/hooks/useTimelinePlayer.ts:1-45]() [packages/studio/src/player/store/playerStore.ts:62-80]()

Sources: `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/store/playerStore.ts`

---

## 1. System boundary and data flow

`NLEPreview` receives an `iframeRef` and renders the Studio preview through `Player`. `Player` forwards the preview’s inner iframe ref so code such as `useTimelinePlayer` can inspect the preview document. The `NLEPreview` excerpt also shows that preview identity is derived from `directUrl` when present, otherwise from `projectId`; changing that identity resets preview slots. [packages/studio/src/components/nle/NLEPreview.tsx:35-45]() [packages/studio/src/components/nle/NLEPreview.tsx:61-69]() [packages/studio/src/components/nle/NLEPreview.tsx:95-109]() [packages/studio/src/player/components/Player.tsx:109-115]()

`useTimelinePlayer` reads transport setters from `usePlayerStore.getState()` and defines `syncTimelineElements` as a shared synchronization boundary. It merges discovered elements with current store elements, reapplies cached source durations, normalizes track zones, conditionally updates elements and duration, requests readiness when needed, and starts asynchronous probing for missing source durations. [packages/studio/src/player/hooks/useTimelinePlayer.ts:79-89]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:90-129]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:131-143]()

### Natural-language-to-code map: preview synchronization

This diagram maps the user-facing preview and timeline concepts to the implementation identifiers shown in the supplied excerpts. [packages/studio/src/components/nle/NLEPreview.tsx:35-45]() [packages/studio/src/player/components/Player.tsx:109-117]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:61-65]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:79-84]() [packages/studio/src/player/store/playerStore.ts:69-80]()

**Diagram: Preview-to-store synchronization boundary**

```mermaid
flowchart LR
  NLEPreview["NLEPreview"]
  Player["Player"]
  iframeRef["iframeRef"]
  useTimelinePlayer["useTimelinePlayer"]
  syncTimelineElements["syncTimelineElements"]
  mergeTimelineElementsPreservingDowngrades["mergeTimelineElementsPreservingDowngrades"]
  normalizeToZones["normalizeToZones"]
  TimelineElement["TimelineElement"]
  usePlayerStore["usePlayerStore"]
  liveTime["liveTime"]

  NLEPreview --> Player
  Player --> iframeRef
  iframeRef --> useTimelinePlayer
  useTimelinePlayer --> syncTimelineElements
  syncTimelineElements --> mergeTimelineElementsPreservingDowngrades
  mergeTimelineElementsPreservingDowngrades --> normalizeToZones
  normalizeToZones --> TimelineElement
  TimelineElement --> usePlayerStore
  useTimelinePlayer --> liveTime
```

Sources: `packages/studio/src/components/nle/NLEPreview.tsx`; `packages/studio/src/player/components/Player.tsx`; `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/store/playerStore.ts`

---

## 2. Playback synchronization and seek publication

`useTimelinePlayer` imports `liveTime` and defines `publishSeek(time, options)`. Unless `follow` is explicitly `false`, it publishes through `liveTime.notifySeek(time)`; with `follow: false`, it uses `liveTime.notify(time)`. This is the visible seek-publication boundary in the supplied excerpt. [packages/studio/src/player/hooks/useTimelinePlayer.ts:1-9]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:57-58]()

The hook declares refs for animation-frame scheduling, pending seek state, refresh state, reverse playback scheduling, shuttle direction and speed, iframe shortcut cleanup, timeline message time, and static-seek adapter caching. The excerpt establishes that these refs exist, but does not show their consumers or the seek/playback loop implementation. [packages/studio/src/player/hooks/useTimelinePlayer.ts:61-77]()

The hook imports `resolveFramePlaybackAdapter`, `PlaybackAdapter`, `setFrameLoopStart`, and static-seek cache helpers, and re-exports `createStaticSeekPlaybackAdapter`. The supplied excerpt does not expose adapter resolution or playback-loop call sites, so it does not establish the adapter’s selection rules or frame-driving behavior. [packages/studio/src/player/hooks/useTimelinePlayer.ts:7-8]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:30-32]()

`useTimelineSyncCallbacks` accepts a `getAdapter` function alongside callbacks for setting duration and current time, readiness, and playing state. Its optional `onAdapterReady` callback receives a commit function; the default `revealAndCommit` implementation reveals a hidden iframe and then runs that commit. [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:38-64]() [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:81-95]()

The module documents reload seek restoration priority as an explicit pending seek, then a store-level seek request, then the store’s current playhead. Its comment explains that using the last known playhead makes the position reload-invariant, subject to clamping if the content becomes shorter. [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:66-79]()

Sources: `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts`

---

## 3. Timeline state and element identity

`PlayerState` includes transport values (`isPlaying`, `currentTime`, `duration`, `playbackRate`, `audioMuted`, `audioVolume`, and `loopEnabled`), timeline elements, selection state, and timeline configuration. Its interface also declares setters for playback, time, duration, elements, selection, and element updates. [packages/studio/src/player/store/playerStore.ts:69-89]() [packages/studio/src/player/store/playerStore.ts:131-149]()

Timeline interaction state includes a primary selected element ID and a set of selected element IDs. The store exposes operations for replacing, adding, toggling, anchoring, and clearing selection. It also contains `timelineSnapEnabled` and `rippleEditEnabled`; the comments distinguish snap behavior for drags, trims, and drops from ripple behavior on deletion. [packages/studio/src/player/store/playerStore.ts:110-123]() [packages/studio/src/player/store/playerStore.ts:131-148]()

`createTimelineElementFromManifestClip` converts a manifest clip and optional host DOM element into a `TimelineElement`. Its identity inputs can include the clip ID, label, fallback index, DOM ID, `data-hf-id`, selector, selector index, and source file. The resulting element records timing, track, authored track, stacking context, playback information, and identity fields. [packages/studio/src/player/lib/timelineDOM.ts:71-81]() [packages/studio/src/player/lib/timelineDOM.ts:93-146]()

When a host DOM element is available, the factory also reads media metadata and additional attributes, including hidden state, timeline role, link, composition scope, sync origin, audio group, FX chain, and automation. [packages/studio/src/player/lib/timelineDOM.ts:148-177]()

`timelineElementHelpers` provides DOM classification and duration utilities. `readTimelineDurationFromDocument` prefers the root composition’s positive authored duration; otherwise, it falls back to the furthest eligible clip end. The furthest-end calculation ignores the root and elements matched by the timeline-ignore rules. [packages/studio/src/player/lib/timelineElementHelpers.ts:88-109]() [packages/studio/src/player/lib/timelineElementHelpers.ts:111-138]()

Sources: `packages/studio/src/player/store/playerStore.ts`; `packages/studio/src/player/lib/timelineDOM.ts`; `packages/studio/src/player/lib/timelineElementHelpers.ts`

---

## 4. DOM discovery and store synchronization

`syncTimelineElements` starts from the current store state and resolves the effective duration from the supplied duration or existing store duration. It merges discovered elements with `mergeTimelineElementsPreservingDowngrades`, using an iframe lookup callback for composition elements; it then applies cached source durations and `normalizeToZones`. [packages/studio/src/player/hooks/useTimelinePlayer.ts:84-111]()

The hook calls `setElements` only when `timelineElementsChanged` reports a difference. It updates duration only when the proposed duration is finite, positive, and different from the current value. If the timeline is not ready, it calls `requestTimelineReady` with the safe content document for the iframe. [packages/studio/src/player/hooks/useTimelinePlayer.ts:113-129]()

After synchronization, `probeMissingSourceDurations` can asynchronously enrich elements that still lack `sourceDuration`. Its callback patches matching elements in the store only when a duration was resolved and the element still has no source duration. [packages/studio/src/player/hooks/useTimelinePlayer.ts:131-143]()

`useTimelineSyncCallbacks` describes four synchronization responsibilities in its module header: processing clip-manifest messages, enriching compositions missed by the manifest, initializing an adapter after iframe load, and providing a message-based fallback. The supplied excerpt contains the module header and callback parameter interface, not the full callback bodies. [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:1-9]() [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:38-64]()

For timeline duration, `resolveTimelineTotalDuration` returns the maximum of sanitized manifest duration and sanitized authored root duration. This makes the authored root duration a lower bound while allowing a longer manifest duration. [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:133-154]()

### Natural-language-to-code map: preview DOM and timeline elements

This diagram maps preview and manifest inputs to the conversion and synchronization functions visible in the supplied excerpts. The excerpt exports `parseTimelineFromDOM`, but does not include its implementation; the diagram therefore shows it as a named discovery input without asserting its internal behavior. [packages/studio/src/player/hooks/useTimelinePlayer.ts:15-24]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:82-127]() [packages/studio/src/player/lib/timelineDOM.ts:76-81]() [packages/studio/src/player/store/playerStore.ts:69-80]()

**Diagram: Timeline discovery and state update**

```mermaid
flowchart TD
  iframeRef["iframeRef"]
  previewDOM["Preview iframe DOM"]
  ClipManifestClip["ClipManifestClip"]
  parseTimelineFromDOM["parseTimelineFromDOM"]
  createTimelineElementFromManifestClip["createTimelineElementFromManifestClip"]
  mergeTimelineElementsPreservingDowngrades["mergeTimelineElementsPreservingDowngrades"]
  applyCachedSourceDurations["applyCachedSourceDurations"]
  normalizeToZones["normalizeToZones"]
  timelineElementsChanged["timelineElementsChanged"]
  setElements["setElements"]
  setDuration["setDuration"]
  probeMissingSourceDurations["probeMissingSourceDurations"]

  iframeRef --> previewDOM
  previewDOM --> parseTimelineFromDOM
  ClipManifestClip --> createTimelineElementFromManifestClip
  parseTimelineFromDOM --> mergeTimelineElementsPreservingDowngrades
  createTimelineElementFromManifestClip --> mergeTimelineElementsPreservingDowngrades
  mergeTimelineElementsPreservingDowngrades --> applyCachedSourceDurations
  applyCachedSourceDurations --> normalizeToZones
  normalizeToZones --> timelineElementsChanged
  timelineElementsChanged --> setElements
  normalizeToZones --> setDuration
  normalizeToZones --> probeMissingSourceDurations
```

Sources: `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/lib/timelineDOM.ts`

---

## 5. Timeline edit callback interface

The supplied file list identifies `useTimelineEditCallbacks.ts`, `TimelineEditContext.tsx`, and timeline gesture helper files, but their contents are not included in the excerpts. Consequently, the specific callback signatures, mutation order, edit persistence behavior, and provider wiring cannot be verified here. The visible `useTimelinePlayer` excerpt imports `useTimelineSyncCallbacks`; it does not show the edit callback implementation. [packages/studio/src/player/hooks/useTimelinePlayer.ts:1-6]()

The store interface does establish edit-relevant state and operations: element updates, selected element IDs, selection operations, snap and ripple toggles, the active timeline tool (`select` or `razor`), and timeline timing/transport state. These fields provide state-level context, but do not alone specify how drag, resize, split, grouping, or provider callbacks apply edits. [packages/studio/src/player/store/playerStore.ts:38-39]() [packages/studio/src/player/store/playerStore.ts:101-123]() [packages/studio/src/player/store/playerStore.ts:131-149]()

Sources: `packages/studio/src/player/store/playerStore.ts`; `packages/studio/src/player/hooks/useTimelinePlayer.ts`

---

## 6. Playback controls and preferences

The supplied excerpts show transport state in `PlayerState`, including `isPlaying`, `currentTime`, `duration`, `playbackRate`, mute, volume, loop, and setters for those values. They do not include `PlayerControls` or the Studio UI preference implementation, so control event wiring and persistence behavior are not described here. [packages/studio/src/player/store/playerStore.ts:69-89]() [packages/studio/src/player/store/playerStore.ts:136-144]()

Sources: `packages/studio/src/player/store/playerStore.ts`

---

## 7. Edit and playback interaction

The visible synchronization path has two distinct responsibilities: timeline discovery updates the store through `syncTimelineElements`, while seek publication goes through `publishSeek` and `liveTime`. The supplied excerpts do not show how a particular edit gesture invokes these paths or how a DOM mutation is committed to project files. [packages/studio/src/player/hooks/useTimelinePlayer.ts:56-58]() [packages/studio/src/player/hooks/useTimelinePlayer.ts:82-127]()

The file list includes dedicated modules for clip drag, drag preview and commit, gesture lifecycle, range selection, and edit callbacks. Since their contents are not shown, their detailed behavior—including drag/resize/split/group operations, asset drop, clipboard handling, and edit callbacks—cannot be stated reliably from the available source text. [packages/studio/src/player/hooks/useTimelinePlayer.ts:1-10]()

**Diagram: Visible edit-state and playback-state paths**

```mermaid
sequenceDiagram
  participant Timeline["Timeline"]
  participant EditState["playerStore PlayerState"]
  participant PreviewDOM["Preview iframe DOM"]
  participant useTimelinePlayer["useTimelinePlayer"]
  participant syncTimelineElements["syncTimelineElements"]
  participant liveTime["liveTime"]

  Timeline->>EditState: "read or update declared timeline state"
  PreviewDOM->>useTimelinePlayer: "discovered timeline data"
  useTimelinePlayer->>syncTimelineElements: "merge and normalize elements"
  syncTimelineElements->>EditState: "conditionally update elements duration readiness"
  useTimelinePlayer->>liveTime: "publish seek time"
```

Sources: `packages/studio/src/player/store/playerStore.ts`; `packages/studio/src/player/hooks/useTimelinePlayer.ts`

---

## 8. Key implementation entities

| Entity | Role visible in supplied excerpts |
|---|---|
| `useTimelinePlayer` | Defines the seek-publication helper and owns the `syncTimelineElements` synchronization boundary. [packages/studio/src/player/hooks/useTimelinePlayer.ts:56-84]() |
| `syncTimelineElements` | Merges discovered elements, applies cached durations, normalizes zones, conditionally updates store elements and duration, requests readiness, and starts missing-duration probing. [packages/studio/src/player/hooks/useTimelinePlayer.ts:82-143]() |
| `useTimelineSyncCallbacks` | Defines synchronization callback inputs; its module header lists manifest processing, composition enrichment, adapter initialization, and a message fallback. [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:1-9]() [packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts:38-64]() |
| `PlayerState` | Declares transport, timeline element, selection, snapping, ripple, and tool state. [packages/studio/src/player/store/playerStore.ts:69-123]() |
| `createTimelineElementFromManifestClip` | Converts a manifest clip and optional host DOM element into a timeline element. [packages/studio/src/player/lib/timelineDOM.ts:76-81]() [packages/studio/src/player/lib/timelineDOM.ts:93-146]() |
| `NLEPreview` | Owns preview-facing state and passes the iframe ref through the preview component boundary. [packages/studio/src/components/nle/NLEPreview.tsx:35-55]() [packages/studio/src/components/nle/NLEPreview.tsx:74-109]() |
| `Player` | Wraps the `<hyperframes-player>` preview and documents forwarding its inner iframe ref for timeline parsing and DOM inspection. [packages/studio/src/player/components/Player.tsx:109-117]() |
| `liveTime` | Receives seek notifications from the `publishSeek` helper. [packages/studio/src/player/hooks/useTimelinePlayer.ts:57-58]() |

Sources: `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/hooks/useTimelineSyncCallbacks.ts`; `packages/studio/src/player/store/playerStore.ts`; `packages/studio/src/player/lib/timelineDOM.ts`; `packages/studio/src/components/nle/NLEPreview.tsx`; `packages/studio/src/player/components/Player.tsx`

---

## 9. Scope notes

The supplied excerpts do not include the body of the `useTimelinePlayer` seek/playback loop, playback adapter implementation, `TimelineEditProvider`, edit callback implementations, clip gesture handlers, or asset-drop and clipboard code. The file list names some of these modules, but without their contents their detailed behavior cannot be verified. This page therefore documents the visible interfaces, state fields, preview boundary, and synchronization logic only. [packages/studio/src/player/hooks/useTimelinePlayer.ts:1-45]() [packages/studio/src/player/store/playerStore.ts:69-149]()

Sources: `packages/studio/src/player/hooks/useTimelinePlayer.ts`; `packages/studio/src/player/store/playerStore.ts`

---

