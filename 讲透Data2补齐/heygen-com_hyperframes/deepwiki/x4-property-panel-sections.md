<!-- source: DeepWiki mcp.deepwiki.com · repo heygen-com/hyperframes · extra page Property Panel Sections · fetched 2026-11-22 -->

# Property Panel Sections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/audio/audioFxGraph.test.ts](packages/core/src/audio/audioFxGraph.test.ts)
- [packages/core/src/audio/audioFxGraph.ts](packages/core/src/audio/audioFxGraph.ts)
- [packages/core/src/audio/audioFxTail.test.ts](packages/core/src/audio/audioFxTail.test.ts)
- [packages/core/src/audio/audioFxTail.ts](packages/core/src/audio/audioFxTail.ts)
- [packages/core/src/audio/audioFxWorklets.test.ts](packages/core/src/audio/audioFxWorklets.test.ts)
- [packages/core/src/audio/audioFxWorklets.ts](packages/core/src/audio/audioFxWorklets.ts)
- [packages/core/src/audioCarve.test.ts](packages/core/src/audioCarve.test.ts)
- [packages/core/src/audioCarve.ts](packages/core/src/audioCarve.ts)
- [packages/core/src/audioFx.test.ts](packages/core/src/audioFx.test.ts)
- [packages/core/src/audioFx.ts](packages/core/src/audioFx.ts)
- [packages/core/stubs/audio-fx-runtime-entry.ts](packages/core/stubs/audio-fx-runtime-entry.ts)
- [packages/engine/src/services/audioFxRender.test.ts](packages/engine/src/services/audioFxRender.test.ts)
- [packages/engine/src/services/audioFxRender.ts](packages/engine/src/services/audioFxRender.ts)
- [packages/engine/src/services/audioFxWarmup.test.ts](packages/engine/src/services/audioFxWarmup.test.ts)
- [packages/engine/src/services/audioFxWarmup.ts](packages/engine/src/services/audioFxWarmup.ts)
- [packages/engine/src/services/audioVolumeEnvelope.test.ts](packages/engine/src/services/audioVolumeEnvelope.test.ts)
- [packages/engine/src/services/audioVolumeEnvelope.ts](packages/engine/src/services/audioVolumeEnvelope.ts)
- [packages/engine/src/services/wavChunks.test.ts](packages/engine/src/services/wavChunks.test.ts)
- [packages/engine/src/services/wavChunks.ts](packages/engine/src/services/wavChunks.ts)
- [packages/studio/src/components/StudioToast.tsx](packages/studio/src/components/StudioToast.tsx)
- [packages/studio/src/components/editor/PropertyPanel.test.tsx](packages/studio/src/components/editor/PropertyPanel.test.tsx)
- [packages/studio/src/components/editor/PropertyPanel.tsx](packages/studio/src/components/editor/PropertyPanel.tsx)
- [packages/studio/src/components/editor/PropertyPanelEmptyState.test.tsx](packages/studio/src/components/editor/PropertyPanelEmptyState.test.tsx)
- [packages/studio/src/components/editor/PropertyPanelEmptyState.tsx](packages/studio/src/components/editor/PropertyPanelEmptyState.tsx)
- [packages/studio/src/components/editor/PropertyPanelFlat.tsx](packages/studio/src/components/editor/PropertyPanelFlat.tsx)
- [packages/studio/src/components/editor/PropertyPanelFlatHeader.test.tsx](packages/studio/src/components/editor/PropertyPanelFlatHeader.test.tsx)
- [packages/studio/src/components/editor/PropertyPanelFlatHeader.tsx](packages/studio/src/components/editor/PropertyPanelFlatHeader.tsx)
- [packages/studio/src/components/editor/audioFxSummary.test.ts](packages/studio/src/components/editor/audioFxSummary.test.ts)
- [packages/studio/src/components/editor/audioFxSummary.ts](packages/studio/src/components/editor/audioFxSummary.ts)
- [packages/studio/src/components/editor/propertyPanelAudioFxGroup.test.tsx](packages/studio/src/components/editor/propertyPanelAudioFxGroup.test.tsx)
- [packages/studio/src/components/editor/propertyPanelAudioFxGroup.tsx](packages/studio/src/components/editor/propertyPanelAudioFxGroup.tsx)
- [packages/studio/src/components/editor/propertyPanelAutomation.test.ts](packages/studio/src/components/editor/propertyPanelAutomation.test.ts)
- [packages/studio/src/components/editor/propertyPanelAutomation.ts](packages/studio/src/components/editor/propertyPanelAutomation.ts)
- [packages/studio/src/components/editor/propertyPanelColorGradingControls.tsx](packages/studio/src/components/editor/propertyPanelColorGradingControls.tsx)
- [packages/studio/src/components/editor/propertyPanelColorGradingSection.tsx](packages/studio/src/components/editor/propertyPanelColorGradingSection.tsx)
- [packages/studio/src/components/editor/propertyPanelColorGradingSlider.tsx](packages/studio/src/components/editor/propertyPanelColorGradingSlider.tsx)
- [packages/studio/src/components/editor/propertyPanelCommitField.tsx](packages/studio/src/components/editor/propertyPanelCommitField.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.test.tsx](packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx](packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatMediaSection.test.tsx](packages/studio/src/components/editor/propertyPanelFlatMediaSection.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx](packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatMotionSection.test.tsx](packages/studio/src/components/editor/propertyPanelFlatMotionSection.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatMotionSection.tsx](packages/studio/src/components/editor/propertyPanelFlatMotionSection.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatPrimitives.test.tsx](packages/studio/src/components/editor/propertyPanelFlatPrimitives.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx](packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatSelectRow.tsx](packages/studio/src/components/editor/propertyPanelFlatSelectRow.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatTextSection.test.tsx](packages/studio/src/components/editor/propertyPanelFlatTextSection.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFlatTextSection.tsx](packages/studio/src/components/editor/propertyPanelFlatTextSection.tsx)
- [packages/studio/src/components/editor/propertyPanelFxControls.tsx](packages/studio/src/components/editor/propertyPanelFxControls.tsx)
- [packages/studio/src/components/editor/propertyPanelFxSection.test.tsx](packages/studio/src/components/editor/propertyPanelFxSection.test.tsx)
- [packages/studio/src/components/editor/propertyPanelFxSection.tsx](packages/studio/src/components/editor/propertyPanelFxSection.tsx)
- [packages/studio/src/components/editor/propertyPanelGsap.sealed.test.ts](packages/studio/src/components/editor/propertyPanelGsap.sealed.test.ts)
- [packages/studio/src/components/editor/propertyPanelHelpers.ts](packages/studio/src/components/editor/propertyPanelHelpers.ts)
- [packages/studio/src/components/editor/propertyPanelInputCoverage.test.tsx](packages/studio/src/components/editor/propertyPanelInputCoverage.test.tsx)
- [packages/studio/src/components/editor/propertyPanelMediaSection.tsx](packages/studio/src/components/editor/propertyPanelMediaSection.tsx)
- [packages/studio/src/components/editor/propertyPanelPrimitives.tsx](packages/studio/src/components/editor/propertyPanelPrimitives.tsx)
- [packages/studio/src/components/editor/propertyPanelSections.test.tsx](packages/studio/src/components/editor/propertyPanelSections.test.tsx)
- [packages/studio/src/components/editor/propertyPanelSections.tsx](packages/studio/src/components/editor/propertyPanelSections.tsx)
- [packages/studio/src/components/editor/propertyPanelTimingSection.tsx](packages/studio/src/components/editor/propertyPanelTimingSection.tsx)
- [packages/studio/src/components/editor/useColorGradingController.test.ts](packages/studio/src/components/editor/useColorGradingController.test.ts)
- [packages/studio/src/components/editor/useColorGradingController.ts](packages/studio/src/components/editor/useColorGradingController.ts)
- [packages/studio/src/components/editor/useColorGradingPreviews.ts](packages/studio/src/components/editor/useColorGradingPreviews.ts)
- [packages/studio/src/components/editor/useInspectorGestureTransaction.test.tsx](packages/studio/src/components/editor/useInspectorGestureTransaction.test.tsx)
- [packages/studio/src/components/editor/useInspectorGestureTransaction.ts](packages/studio/src/components/editor/useInspectorGestureTransaction.ts)
- [packages/studio/src/components/editor/usePanelHiddenToggle.ts](packages/studio/src/components/editor/usePanelHiddenToggle.ts)
- [packages/studio/src/components/editor/useVolumeAutomation.test.tsx](packages/studio/src/components/editor/useVolumeAutomation.test.tsx)
- [packages/studio/src/components/editor/useVolumeAutomation.ts](packages/studio/src/components/editor/useVolumeAutomation.ts)
- [packages/studio/src/components/studioMediaJobs.ts](packages/studio/src/components/studioMediaJobs.ts)
- [packages/studio/src/hooks/gsapRuntimeKeyframes.ts](packages/studio/src/hooks/gsapRuntimeKeyframes.ts)
- [packages/studio/src/player/components/audioGainApply.test.ts](packages/studio/src/player/components/audioGainApply.test.ts)
- [packages/studio/src/player/components/audioGainApply.ts](packages/studio/src/player/components/audioGainApply.ts)
- [packages/studio/tests/e2e/design-panel.mjs](packages/studio/tests/e2e/design-panel.mjs)

</details>



## Purpose and scope

This page describes the Studio property inspector’s flat-panel architecture: its shared row and group primitives, the section components identified by the panel’s imports, and the data passed between the panel and those components. The covered domains include text, motion, media, style, color grading, effects, 3D transforms, timing, and volume automation. [packages/studio/src/components/editor/PropertyPanel.tsx:20-42]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:20-42]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]()

---

## Implementation overview

### `PropertyPanel` and `PropertyPanelFlat`

`PropertyPanel` is a memoized React component that receives the selected element, asset and animation data, and edit callbacks. It derives shared panel inputs such as computed styles, selection visibility, live playhead time, and GSAP runtime values. It imports `PropertyPanelFlat`, along with legacy section components such as `MediaSection`, `ColorGradingSection`, `TextSection`, and `StyleSections`. [packages/studio/src/components/editor/PropertyPanel.tsx:23-42]() [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-145]()

`PropertyPanelFlat` is the flat inspector shell. It accepts the selected element, section-gating data, display values, and callbacks, and initializes an `openGroupId` for the section to show first. The default is chosen from the selection and available section data: text selections prefer `"text"`, editable sections prefer `"style"`, media sections prefer `"media"`, audio-FX sections prefer `"audio-fx"`, and otherwise the initial group is `"layout"`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]()

The shell imports separate components for text, style, layout, motion, audio FX, media, color grading, effects, and overlays. The available code excerpts establish this component composition and initialization behavior; they do not show the complete render logic or the exact gating conditions for every section. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:23-42]() [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-145]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]()

### Section groups and layout

The flat inspector keeps a shared `openGroupId` in React state. Its `FlatGroupHeader` primitive renders a group header; the primitive’s documented layout puts the open group’s body in a separate scrollable region rendered by `PropertyPanelFlat`, rather than as children of the header. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]()

The shell also tracks which group headers have just toggled so entrance animation can be limited to the groups involved in the transition. When the timeline focuses an ease segment on the current element, the shell can open the Motion group so its animation card can reveal the ease editor. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:151-167]()

Sources: [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-167]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]()

**Diagram: Inspector entry point and section component vocabulary**

```mermaid
flowchart TD
  PropertyPanel["PropertyPanel"]
  PropertyPanelFlat["PropertyPanelFlat"]
  HeaderActions["InspectorHeaderActions"]
  Primitives["FlatGroupHeader and FlatRow"]
  Text["FlatTextSection"]
  Style["FlatStyleSection"]
  Layout["FlatLayoutSection"]
  Motion["FlatMotionSection"]
  Media["FlatMediaSection"]
  Grade["FlatColorGradingSection"]
  Effects["FlatEffectsSection"]
  AudioFx["AudioFxGroup"]
  Timing["TimingSection"]
  Transform3D["PropertyPanel3dTransform"]

  PropertyPanel --> PropertyPanelFlat
  PropertyPanel --> HeaderActions
  PropertyPanel --> Text
  PropertyPanel --> Style
  PropertyPanel --> Media
  PropertyPanel --> Grade
  PropertyPanel --> Timing
  PropertyPanel --> Transform3D
  PropertyPanelFlat --> Primitives
  PropertyPanelFlat --> Text
  PropertyPanelFlat --> Style
  PropertyPanelFlat --> Layout
  PropertyPanelFlat --> Motion
  PropertyPanelFlat --> Media
  PropertyPanelFlat --> Grade
  PropertyPanelFlat --> Effects
  PropertyPanelFlat --> AudioFx
```

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:5-42]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]()

---

## Main property panel sections

### Primitives, text, and style

`propertyPanelFlatPrimitives.tsx` provides reusable controls for flat sections. `FlatRow` renders a label and value control, supports optional preview and reset callbacks, and wraps commits in design-input tracking. An `explicitCustom` value can expose a reset action; the row forwards input commits through `CommitField`. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-99]()

`FlatSegmentedRow` renders a labeled set of selectable options and calls `onChange` with the chosen key. `FlatGroupHeader` is the header primitive used by the flat inspector’s group layout. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-160]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]()

The flat shell imports `FlatTextSection` and `FlatStyleSection`. The legacy panel also imports `TextSection` and `StyleSections`. In the available excerpts, the flat text and style component implementations are not shown, so their individual editing controls and commit behavior are not specified here. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-20]() [packages/studio/src/components/editor/PropertyPanel.tsx:23-28]()

Sources: [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-99]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-160]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-20]() [packages/studio/src/components/editor/PropertyPanel.tsx:23-28]()

### Motion and timing

The flat shell imports `FlatMotionSection`; `PropertyPanel` also imports `TimingSection`, `KeyframeNavigation`, and `GsapAnimationSection`. These imports identify the motion and timing components participating in the inspector architecture. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:20-26]() [packages/studio/src/components/editor/PropertyPanel.tsx:28-37]()

The flat panel receives animation-related callbacks and values, including animated-property commits, seeks, keyframe edits, and GSAP property and metadata updates. The shell’s initial group selection and ease-focus handling connect its group state to the selected element and timeline interaction. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-130]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:164-167]()

`PropertyPanel` reads GSAP runtime values using `readGsapRuntimeValuesForPanel`. The values are memoized against the animation identity, animations, element, live playhead time, and sealed snapshot version. For 3D controls, the panel supplies identity defaults when no GSAP runtime values are available, allowing the transform UI to be reachable before a transform has been animated. [packages/studio/src/components/editor/PropertyPanel.tsx:133-145]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

The runtime keyframe reader can inspect `__timelines` in the preview iframe. When the preview is opaque, it instead reads from the frame snapshot APIs. It returns tween-relative keyframe percentages; callers are responsible for converting them to clip-relative time, except for the all-runtime scan path when supplied a clip map. [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:1-9]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:90-110]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:143-155]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:133-167]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:20-26]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-130]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:164-167]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:1-9]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:90-110]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:143-155]()

### Media and volume automation

`FlatMediaSection` derives media-specific state from the selected element and its attributes. It distinguishes video, audio, and image elements; reads volume, clip in-point, playback rate, source duration, fade values, duration, looping, mute and audio state; and reads `object-fit` and `object-position` from the supplied styles. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:80-109]()

Its props include style, attribute, HTML-attribute, and batched-attribute commit callbacks, along with background-removal and volume-automation controls. The volume-related interface includes whether a volume lane is active and callbacks to add or remove volume automation. A rate binding is also accepted for playback-rate automation. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-78]()

The media section uses the automated rate value when the rate binding is automated and provides an automated volume controller through its props. It also supports background-removal work for eligible visual media: it runs the supplied operation, reports progress, and commits the resulting cutout through `commitCutout`. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:87-95]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:118-155]()

`PropertyPanelFlat` imports `useVolumeAutomation`; the available excerpt does not show the hook’s implementation, so this page describes only the media section’s exposed automation interface and not the hook’s internal controller logic. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:20-25]()

Sources: [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-78]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:80-109]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:118-155]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:20-25]()

### Color grading

The flat panel imports `FlatColorGradingSection` and `useColorGradingController`. The section accepts normalized grading data, asset-import and commit/preview callbacks, scope-application controls, media metadata, preset previews, and graded-frame capture support. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:28-35]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:94-128]()

The section normalizes grading data, derives LUT assets from the available asset paths, creates grading actions, and requests preset previews when their status is idle. It also clears the active grading preview on unmount. [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:133-163]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:176-176]()

When media metadata identifies an HDR dynamic range, `HdrBanner` displays the source’s color details and explains that the current controls use an SDR shader preview path; the banner cautions that this is not true HDR grading. [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:59-92]()

Sources: [packages/studio/src/components/editor/PropertyPanelFlat.tsx:28-35]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:59-92]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:94-128]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:133-163]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:176-176]()

### Effects and audio FX

The flat shell imports `FlatEffectsSection` and `AudioFxGroup`; it also imports helpers for counting active color-grading effects. These are distinct from the audio FX section exposed by `FxSection`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:21-39]()

`FxSection` manages an audio FX chain and its associated interactions. It receives the chain, automation targets and values, automation callbacks, chain change and preview callbacks, carve configuration, source options, track kind, and audition-related props. [packages/studio/src/components/editor/propertyPanelFxSection.tsx:82-112]()

Chain mutations are sent to `onChainChange`; parameter previews can be sent to `onChainPreview`. Adding an effect appends a node initialized from default parameters, or from a profile when one exists. Applying a preset operates on the stored chain, clears audition state, commits the resulting nodes, and selects the first node written by the preset. [packages/studio/src/components/editor/propertyPanelFxSection.tsx:57-72]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:129-145]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:153-170]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:184-188]()

The carve controls are not an entry in the effect chain. `FxSection` only exposes the carve UI when there is a suitable source or an existing carve, and when another track is not already carving against this voice. [packages/studio/src/components/editor/propertyPanelFxSection.tsx:2-7]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:118-122]()

Sources: [packages/studio/src/components/editor/PropertyPanelFlat.tsx:21-39]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:2-7]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:57-72]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:82-112]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:118-145]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:153-188]()

### 3D transform

`PropertyPanel` imports `PropertyPanel3dTransform` and prepares the values used by the 3D transform panel. When no GSAP runtime values are available, it supplies identity defaults: zero rotation on each axis, zero `z`, unit `scale`, and zero perspective. The code comment explains that this makes the panel reachable for an element before it has an existing GSAP transform. [packages/studio/src/components/editor/PropertyPanel.tsx:29-30]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

The excerpt does not show the transform component’s render or commit logic; the documented behavior here is limited to the panel import and the value preparation performed by `PropertyPanel`. [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:29-30]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

---

## Data flow and key interactions

The panel is supplied with an element selection and editing callbacks. `PropertyPanel` derives styles and playback-sensitive values, then computes GSAP runtime values for that selection. `PropertyPanelFlat` accepts the element, styles, section descriptors, current time, animation data, and callbacks for DOM and animation edits. [packages/studio/src/components/editor/PropertyPanel.tsx:60-114]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-145]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:52-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-130]()

The flat primitives provide distinct preview and commit paths: `FlatRow` can call `onPreview` as well as `onCommit`, and the latter is passed through `CommitField`. In the audio FX section, parameter preview updates a copied chain through `onChainPreview`, while chain mutations call `onChainChange`. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-43]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:58-68]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:129-145]()

**Diagram: Inspector values and edit callbacks**

```mermaid
flowchart LR
  Selection["Selected DomEditSelection"]
  PropertyPanel["PropertyPanel"]
  LiveTime["useLivePlayheadTime"]
  GsapValues["readGsapRuntimeValuesForPanel"]
  FlatPanel["PropertyPanelFlat"]
  Section["Flat section component"]
  Preview["Preview callback"]
  Commit["Commit callback"]
  Store["usePlayerStore"]
  Iframe["Preview iframe"]

  Selection --> PropertyPanel
  LiveTime --> PropertyPanel
  Iframe --> GsapValues
  GsapValues --> PropertyPanel
  PropertyPanel --> FlatPanel
  FlatPanel --> Section
  Section --> Preview
  Section --> Commit
  Preview --> Store
  Commit --> Store
  Store --> Selection
  Store --> PropertyPanel
```

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:60-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:70-114]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-145]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:52-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-130]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-43]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:58-68]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:60-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:70-114]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-145]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:52-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-130]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-43]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:58-68]()

---

## Key functions and components

### `PropertyPanel.tsx`

`PropertyPanel` is exported as a memoized component. It reads the selected element and callbacks from `PropertyPanelProps`, obtains live playhead time, and memoizes GSAP runtime values and border-radius values for the panel. It also establishes default identity values for the 3D transform inputs when runtime values are absent. [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-153]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

The available excerpt shows the input callback names, including `onSetStyle`, `onSetAttribute`, `onUpdateGsapProperty`, and animated-property commit callbacks. It does not include the full component body, so this page does not assert the exact render branch or callback wiring beyond the shown prop extraction and calculations. [packages/studio/src/components/editor/PropertyPanel.tsx:70-110]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:70-110]() [packages/studio/src/components/editor/PropertyPanel.tsx:115-167]()

### `PropertyPanelFlat.tsx`

`PropertyPanelFlat` accepts a `PropertyPanelFlatProps` object containing selection, section data, animation values, and editing callbacks. It initializes the open group based on the element and section availability and observes timeline state relevant to focused ease editing. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-149]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:164-174]()

Its imports identify the flat section families it composes: text, style, layout, motion, media, color grading, effects, audio FX, and overlays. The available excerpt does not include the full JSX, so render conditions beyond the initial group-selection logic are not detailed here. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]()

Sources: [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:102-149]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:164-174]()

### `propertyPanelFlatPrimitives.tsx`

`FlatRow` is the label/value primitive; it supports disabled state, tooltip text, preview callbacks, commit callbacks, optional reset, and design-input tracking. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-44]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:45-80]()

`FlatSegmentedRow` models selectable options with an accessible label and active state, and sends the chosen key to `onChange`. `FlatGroupHeader` represents a group’s header separately from the open body content. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-160]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]()

Sources: [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-80]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-160]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:163-190]()

### Selected section components

| Inspector area | Component or module | Role evidenced by the available implementation |
|---|---|---|
| Shared controls | `FlatRow`, `FlatSegmentedRow`, `FlatGroupHeader` | Reusable flat-panel input, selection, and group-header primitives. [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-44]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-190]() |
| Text | `FlatTextSection` | Text section imported by `PropertyPanelFlat`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-18]() |
| Style | `FlatStyleSection` | Style section imported by `PropertyPanelFlat`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:17-20]() |
| Layout | `FlatLayoutSection` | Layout section imported by `PropertyPanelFlat`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:18-20]() |
| Motion | `FlatMotionSection` | Motion section imported by `PropertyPanelFlat`. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:20-20]() |
| Media | `FlatMediaSection` | Reads media attributes and accepts media and automation edit callbacks. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-78]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:80-109]() |
| Color grading | `FlatColorGradingSection` | Accepts grading, preview, commit, scope, and preset-preview inputs. [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:94-128]() |
| Audio FX | `FxSection` | Mutates and previews an audio FX chain and coordinates carve controls. [packages/studio/src/components/editor/propertyPanelFxSection.tsx:82-145]() |
| 3D transform | `PropertyPanel3dTransform` | Imported by `PropertyPanel`; the parent prepares identity defaults for transform values. [packages/studio/src/components/editor/PropertyPanel.tsx:29-30]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]() |
| Timing | `TimingSection` | Imported by `PropertyPanel`. [packages/studio/src/components/editor/PropertyPanel.tsx:36-37]() |

Sources: [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:18-44]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:105-190]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-20]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-109]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:94-128]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:82-145]() [packages/studio/src/components/editor/PropertyPanel.tsx:29-37]() [packages/studio/src/components/editor/PropertyPanel.tsx:155-167]()

---

## Detailed section example: `FlatMediaSection`

`FlatMediaSection` builds its displayed media state from the selected element’s tag, attributes, and computed styles. It parses the `volume`, `playback-rate`, `source-duration`, and `duration` values; reads the media in-point and audio fade attributes; and determines the initial media presentation settings. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:80-109]()

Its edit interface separates style changes, data-attribute edits, HTML-attribute edits, and batched DOM-attribute commits. It also accepts background-removal callbacks and volume automation controls. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-78]()

For background removal, it guards against missing handlers, missing project paths, and duplicate work. It reports progress while processing, commits the resulting cutout, records completion or failure state, and clears the busy flag when the operation finishes. [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:132-155]()

Sources: [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:42-78]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:80-109]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:132-155]()

---

## Section expand/collapse behavior

The `openGroupId` state is initialized once for the selected panel instance using the selection type and the available text, style, media, or audio-FX section data. The component comment notes that `PropertyPanel` keys the flat panel by selection, so this state is per element. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-149]()

The shell separately tracks the group or groups that are transitioning so entrance animation is limited to the groups toggled during that cycle. It also opens Motion when a timeline ease request focuses a segment for the element displayed by the panel. [packages/studio/src/components/editor/PropertyPanelFlat.tsx:151-167]()

Sources: [packages/studio/src/components/editor/PropertyPanelFlat.tsx:133-167]()

---

## Natural-language to code-entity mapping

**Diagram: Section names mapped to implementation symbols**

```mermaid
flowchart TD
  Inspector["Property inspector"]
  FlatShell["PropertyPanelFlat"]
  SharedControls["propertyPanelFlatPrimitives.tsx"]
  TextGroup["FlatTextSection"]
  StyleGroup["FlatStyleSection"]
  LayoutGroup["FlatLayoutSection"]
  MotionGroup["FlatMotionSection"]
  MediaGroup["FlatMediaSection"]
  GradeGroup["FlatColorGradingSection"]
  EffectGroup["FlatEffectsSection"]
  AudioGroup["AudioFxGroup"]
  LegacyTiming["TimingSection"]
  TransformGroup["PropertyPanel3dTransform"]
  VolumeController["useVolumeAutomation"]

  Inspector --> FlatShell
  FlatShell --> SharedControls
  FlatShell --> TextGroup
  FlatShell --> StyleGroup
  FlatShell --> LayoutGroup
  FlatShell --> MotionGroup
  FlatShell --> MediaGroup
  FlatShell --> GradeGroup
  FlatShell --> EffectGroup
  FlatShell --> AudioGroup
  Inspector --> LegacyTiming
  Inspector --> TransformGroup
  FlatShell --> VolumeController
  MediaGroup --> VolumeController
```

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:23-42]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:16-48]()

**Diagram: Preview-iframe GSAP values to inspector**

```mermaid
flowchart LR
  PreviewIframe["Preview iframe"]
  OpaqueCheck["previewFrameOpaque"]
  LiveTimeline["__timelines"]
  Snapshot["frameTimelines"]
  RuntimeReader["readableTimelines"]
  PanelReader["readGsapRuntimeValuesForPanel"]
  Memo["PropertyPanel useMemo"]
  TransformDefaults["gsap3dValues identity defaults"]
  PanelSections["PropertyPanelFlat and transform section"]

  PreviewIframe --> OpaqueCheck
  OpaqueCheck --> LiveTimeline
  OpaqueCheck --> Snapshot
  LiveTimeline --> RuntimeReader
  Snapshot --> RuntimeReader
  RuntimeReader --> PanelReader
  PanelReader --> Memo
  Memo --> TransformDefaults
  TransformDefaults --> PanelSections
```

Sources: [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:90-110]() [packages/studio/src/components/editor/PropertyPanel.tsx:133-167]()

---

## Summary

The Studio inspector is organized around `PropertyPanel` and the `PropertyPanelFlat` shell, with section components and shared primitives for property editing. The panel derives selection and playback-sensitive GSAP values, while the flat shell establishes shared group state and receives section data and edit callbacks. Media, color grading, and audio FX excerpts show separate preview and commit pathways, while the panel prepares identity GSAP values so its 3D transform controls can be available before animation exists. [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:133-167]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:129-145]()

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:58-60]() [packages/studio/src/components/editor/PropertyPanel.tsx:133-167]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:50-60]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:129-145]()

---

## References

Sources: [packages/studio/src/components/editor/PropertyPanel.tsx:1-167]() [packages/studio/src/components/editor/PropertyPanelFlat.tsx:1-175]() [packages/studio/src/components/editor/propertyPanelFlatPrimitives.tsx:1-190]() [packages/studio/src/components/editor/propertyPanelFlatMediaSection.tsx:1-155]() [packages/studio/src/components/editor/propertyPanelFlatColorGradingSection.tsx:1-176]() [packages/studio/src/components/editor/propertyPanelFxSection.tsx:1-188]() [packages/studio/src/hooks/gsapRuntimeKeyframes.ts:1-174]()

---

