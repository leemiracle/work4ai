<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · extra page Mobile UX: Gestures, Sheets, and Scroll Anchoring · fetched 2026-11-19 -->

# Mobile UX: Gestures, Sheets, and Scroll Anchoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pi/skills/p2-ui.md](.pi/skills/p2-ui.md)
- [apps/p2/plugins/artifacts/web.tsx](apps/p2/plugins/artifacts/web.tsx)
- [apps/p2/plugins/devices/web.tsx](apps/p2/plugins/devices/web.tsx)
- [apps/p2/plugins/discord/held.ts](apps/p2/plugins/discord/held.ts)
- [apps/p2/plugins/login/web.tsx](apps/p2/plugins/login/web.tsx)
- [apps/p2/plugins/mcp/web.tsx](apps/p2/plugins/mcp/web.tsx)
- [apps/p2/plugins/scope-prompt/Overlay.tsx](apps/p2/plugins/scope-prompt/Overlay.tsx)
- [apps/p2/plugins/scope-prompt/Toggle.tsx](apps/p2/plugins/scope-prompt/Toggle.tsx)
- [apps/p2/plugins/terminals/Terminal.tsx](apps/p2/plugins/terminals/Terminal.tsx)
- [apps/p2/plugins/voice/engine.ts](apps/p2/plugins/voice/engine.ts)
- [apps/p2/plugins/voice/web.tsx](apps/p2/plugins/voice/web.tsx)
- [apps/p2/plugins/workspace/Workspace.tsx](apps/p2/plugins/workspace/Workspace.tsx)
- [apps/p2/plugins/workspace/file.tsx](apps/p2/plugins/workspace/file.tsx)
- [apps/p2/src/web/SidePanel.tsx](apps/p2/src/web/SidePanel.tsx)
- [apps/p2/src/web/command-menu/keys.ts](apps/p2/src/web/command-menu/keys.ts)
- [apps/p2/src/web/navigation.ts](apps/p2/src/web/navigation.ts)
- [apps/p2/test/p2/ui-viewers-search.test.ts](apps/p2/test/p2/ui-viewers-search.test.ts)

</details>



## Purpose and scope

This page documents mobile interaction behavior in p2’s web UI: sheet and drawer gestures, transcript scroll anchoring, and browser regressions for mobile UI parity and virtual scrolling. The central scroll implementation is `TranscriptScroll` in `use-chat-scroll.ts`; gesture helpers include `attachSheetDrag` and `attachSwipeBack`. [apps/p2/src/web/use-chat-scroll.ts:1-23](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:1-12](); [apps/p2/src/web/elanor-extra/swipe-back.ts:1-3]()

p2 uses its own `Sheet` rather than a third-party drawer or dialog. `SidePanel` presents as that sheet on phones and docks beside the chat at widths of at least 700px. Sheets and viewers are route layers, so Back can move through the layer stack one step at a time. [apps/p2/src/web/SidePanel.tsx:11-33](); [apps/p2/src/web/SidePanel.tsx:57-100](); [.pi/skills/p2-ui.md:12-15](); [.pi/skills/p2-ui.md:25-28]()

The supplied excerpts name Elanor-extra primitives such as `drawer`, `drum`, `ticker`, and `timeline`, but do not provide their implementation sources. Their APIs and behavior are described only where the excerpts establish them. [apps/p2/src/web/elanor-extra/sheet-drag.ts:1-12](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:99-105]()

Sources: [apps/p2/src/web/use-chat-scroll.ts:1-23](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:1-12](); [apps/p2/src/web/elanor-extra/swipe-back.ts:1-3](); [apps/p2/src/web/SidePanel.tsx:11-33](); [apps/p2/src/web/SidePanel.tsx:57-100](); [.pi/skills/p2-ui.md:12-15](); [.pi/skills/p2-ui.md:25-28](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:99-105]()

## Design overview

Mobile behavior is split across three concerns:

- **Gesture recognition and presentation:** `attachSheetDrag` converts touch events on a popup into a resisted vertical offset and a close-or-reset decision. `attachSwipeBack` recognizes horizontal navigation gestures and reports progress and completion to its caller. [apps/p2/src/web/elanor-extra/sheet-drag.ts:55-75](); [apps/p2/src/web/elanor-extra/swipe-back.ts:37-47]()
- **Sheet and panel navigation:** `SidePanel` selects a phone `Sheet` or a docked panel based on viewport width. Routes carry sheet and viewer layers, and the navigation model provides stack operations for opening and backing out of layers. [apps/p2/src/web/SidePanel.tsx:21-33](); [apps/p2/src/web/SidePanel.tsx:63-100](); [apps/p2/src/web/navigation.ts:12-12](); [.pi/skills/p2-ui.md:25-28]()
- **Transcript position preservation:** `TranscriptScroll` manages a virtual row range, remembered row sizes, anchoring state, and bottom pinning. The implementation prefers browser CSS scroll anchoring where supported and describes a manual anchor strategy for browsers such as Safari. [apps/p2/src/web/use-chat-scroll.ts:13-23](); [apps/p2/src/web/use-chat-scroll.ts:55-56](); [apps/p2/src/web/use-chat-scroll.ts:89-132]()

The browser tests exercise the web UI in a mobile-sized Chromium viewport for a phone-drawer/provider flow, and virtual transcript scrolling with a long, image-bearing session. [apps/p2/test/p2/ui-parity.test.ts:96-103](); [apps/p2/test/p2/ui-parity.test.ts:110-149](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:50-73](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:109-129]()

Sources: [apps/p2/src/web/use-chat-scroll.ts:13-23](); [apps/p2/src/web/use-chat-scroll.ts:55-56](); [apps/p2/src/web/use-chat-scroll.ts:89-132](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:55-75](); [apps/p2/src/web/elanor-extra/swipe-back.ts:37-47](); [apps/p2/src/web/SidePanel.tsx:21-33](); [apps/p2/src/web/SidePanel.tsx:63-100](); [apps/p2/src/web/navigation.ts:12-12](); [.pi/skills/p2-ui.md:25-28](); [apps/p2/test/p2/ui-parity.test.ts:96-149](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:50-73]()

## Gesture primitives and code mapping

The following map connects user-facing interactions to the gesture-controller entities shown in the supplied sources.

**Diagram: Mobile gesture concepts mapped to gesture-controller entities**

```mermaid
flowchart LR
  UserDrag["User drags sheet downward"] --> attachSheetDrag["attachSheetDrag"]
  attachSheetDrag --> Gesture["Gesture"]
  Gesture --> atTop["atTop"]
  Gesture --> rubberBand["rubberBand"]
  attachSheetDrag --> place["place"]
  place --> DrawerDrag["--drawer-drag"]
  place --> DrawerProgress["--drawer-drag-progress"]
  Gesture --> CloseDecision["CLOSE_DISTANCE or CLOSE_VELOCITY"]
  CloseDecision --> close["close callback"]
  UserSwipe["User swipes back horizontally"] --> attachSwipeBack["attachSwipeBack"]
  attachSwipeBack --> handlesSideways["handlesSideways"]
  attachSwipeBack --> swipe["swipe callback"]
  attachSwipeBack --> swipeEnd["swipeEnd callback"]
  swipeEnd --> BackDecision["BACK_DISTANCE or BACK_VELOCITY"]
```

Sources: [apps/p2/src/web/elanor-extra/sheet-drag.ts:14-31](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:33-75](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:92-129](); [apps/p2/src/web/elanor-extra/swipe-back.ts:5-23](); [apps/p2/src/web/elanor-extra/swipe-back.ts:37-47](); [apps/p2/src/web/elanor-extra/swipe-back.ts:64-87]()

### Bottom-sheet dragging: `attachSheetDrag`

`attachSheetDrag(popup, { backdrop, close })` installs touch listeners on a sheet popup and returns a cleanup function. It tracks a single-touch `Gesture` with starting coordinates, last Y position, timestamp, velocity, distance, originating target, and an optional mode (`"drag"`, `"scroll"`, or `"none"`). [apps/p2/src/web/elanor-extra/sheet-drag.ts:44-59]()

A gesture is not classified until movement exceeds `SLOP` (8 px). Predominantly horizontal movement is ignored by this controller; a downward movement becomes a sheet drag only when `atTop(target, popup)` finds no intervening element with positive `scrollTop`. Other movement is treated as content scrolling. If content reaches its top while the finger continues downward, the controller hands the same gesture over from scrolling to dragging. [apps/p2/src/web/elanor-extra/sheet-drag.ts:21-23](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:33-42](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:92-106]()

During a drag, the handler prevents the default touch action when the event is cancelable, updates a smoothed velocity, and applies `rubberBand` to the vertical distance. The resulting offset is written to the popup’s `--drawer-drag` custom property. The backdrop receives `--drawer-drag-progress`, clamped to `[0, 1]` relative to popup height. Both popup and backdrop receive `data-dragging` while the finger is moving so transitions can be disabled. [apps/p2/src/web/elanor-extra/sheet-drag.ts:27-31](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:61-75](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:107-117]()

On release, the sheet closes if the resisted downward offset exceeds 30% of its height or if downward velocity exceeds `0.7 px/ms`. A pause longer than `STILL` (100 ms) suppresses flick velocity. If neither close condition is met, temporary drag styles are removed so the sheet can return to rest. Touch cancellation uses the same end handler; cleanup removes the listeners and resets temporary styles. [apps/p2/src/web/elanor-extra/sheet-drag.ts:18-23](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:119-142]()

| Gesture detail | Implementation |
|---|---|
| Downward resistance | `DRAG_RESISTANCE = 0.8`; `rubberBand(distance, size, constant)` gives a bounded, increasingly resistant offset. [apps/p2/src/web/elanor-extra/sheet-drag.ts:14-17](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:27-31]() |
| Upward overpull | `OVERPULL_RESISTANCE = 0.15`, making upward movement past the resting position stiffer. [apps/p2/src/web/elanor-extra/sheet-drag.ts:16-17]() |
| Scroll handoff | `atTop` checks the target’s ancestor chain up to the popup; downward movement after content reaches the top changes mode to `"drag"`. [apps/p2/src/web/elanor-extra/sheet-drag.ts:33-42](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:102-106]() |
| Close threshold | Close when resisted offset exceeds `CLOSE_DISTANCE` of popup height or velocity exceeds `CLOSE_VELOCITY`. [apps/p2/src/web/elanor-extra/sheet-drag.ts:18-20](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:124-129]() |
| Ignored touch targets | `IGNORE_SELECTOR` is `[data-base-ui-swipe-ignore]`; the start handler accepts a touch only when the closest match is the popup itself or there is no excluded match. [apps/p2/src/web/elanor-extra/sheet-drag.ts:25](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:76-90]() |

Sources: [apps/p2/src/web/elanor-extra/sheet-drag.ts:14-42](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:44-59](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:61-75](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:76-142]()

### Drawer swipe-back: `attachSwipeBack`

`attachSwipeBack(popup, options)` attaches horizontal back-swipe handling to a popup. Its options provide a `stack`, a `canGoBack` predicate, a `swipe(offset)` progress callback, and a `swipeEnd(back)` completion callback. Gesture direction follows the stack’s computed text direction, so the same inline-start gesture works in left-to-right and right-to-left layouts. [apps/p2/src/web/elanor-extra/swipe-back.ts:37-63]()

Before claiming a horizontal gesture, `handlesSideways` rejects touches outside the stack, touches inside an ignored element marked with `IGNORE_SELECTOR`, and touches on descendants that can scroll horizontally unless their computed `overflowX` is `"hidden"`. Once movement exceeds the 8 px slop, the controller chooses the horizontal axis only if horizontal movement dominates vertical movement and the target is not already handling sideways interaction. [apps/p2/src/web/elanor-extra/swipe-back.ts:11-23](); [apps/p2/src/web/elanor-extra/swipe-back.ts:64-73]()

While the horizontal gesture is active, the controller prevents the default action, smooths velocity, and calls `swipe` with the finger distance. Negative (opposite-direction) pull is rubber-banded. At the end, `swipeEnd` receives `true` when the gesture exceeds 40% of the stack width or its velocity exceeds `0.45 px/ms`; a pause longer than 100 ms removes the flick contribution. Cleanup unregisters touch listeners. [apps/p2/src/web/elanor-extra/swipe-back.ts:5-13](); [apps/p2/src/web/elanor-extra/swipe-back.ts:74-99]()

Sources: [apps/p2/src/web/elanor-extra/swipe-back.ts:5-23](); [apps/p2/src/web/elanor-extra/swipe-back.ts:26-47](); [apps/p2/src/web/elanor-extra/swipe-back.ts:49-99]()

### Other named Elanor-extra primitives

The requested primitive inventory also names `drawer`, `drum`, `ticker`, and `timeline`. The supplied sheet-drag source describes its controller as drag-to-close behavior for bottom sheets in `drawer.tsx`. The virtual-scroll test identifies `.el-ticker` as an activity wheel that takes vertical drags itself in Chromium. The supplied excerpts do not show implementations for `drum` or `timeline`, or enough source to document their contracts. [apps/p2/src/web/elanor-extra/sheet-drag.ts:1-12](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:99-105]()

Sources: [apps/p2/src/web/elanor-extra/sheet-drag.ts:1-12](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:99-105]()

### p2 sheets, panels, and route layers

`SidePanel` is the responsive boundary for a panel such as activity or a plugin-owned panel: below 700px it returns p2’s `Sheet`; at or above that breakpoint it portals a `DockedPanel` into `#side-dock`. On phones, the route’s sheet or viewer layers can sit above the side panel; `useSidePanelShown()` hides the panel while such a layer is present, allowing Back to reveal it again. [apps/p2/src/web/SidePanel.tsx:11-33](); [apps/p2/src/web/SidePanel.tsx:57-100]()

The route model represents a drawer as `{ kind: "drawer" }` and sheets/viewers as named layers with optional locators. The UI guidance requires sheets and detail pages to be history entries: opening pushes a layer, header Back removes one layer, and close/scrim/swipe/Escape closes layers. Locators are serialized values rather than component state, and should be read back as untrusted data. [apps/p2/src/web/navigation.ts:12-12](); [.pi/skills/p2-ui.md:25-28](); [.pi/skills/p2-ui.md:64-74]()

**Diagram: p2 mobile sheet and navigation names mapped to code entities**

```mermaid
flowchart LR
  Phone["Phone viewport"] --> useWide["useWide"]
  useWide -->|"below 700px"| SidePanel["SidePanel"]
  SidePanel --> Sheet["Sheet"]
  useWide -->|"700px and above"| DockedPanel["DockedPanel"]
  DockedPanel --> sideDock["#side-dock"]
  UserOpens["Open sheet or viewer"] --> openLayer["openLayer"]
  openLayer --> RouteLayers["Route.layers"]
  UserBack["Header Back or browser Back"] --> Navigation["Navigation.backOrPush"]
  Navigation --> LayerStack["Route layer stack"]
  LayerStack --> closeLayers["closeLayers"]
  SidePanel --> useSidePanelShown["useSidePanelShown"]
  useSidePanelShown -->|"phone layer is above panel"| HiddenPanel["Panel hidden until Back"]
```

Sources: [apps/p2/src/web/SidePanel.tsx:11-33](); [apps/p2/src/web/SidePanel.tsx:57-100](); [apps/p2/src/web/navigation.ts:12-12](); [apps/p2/src/web/navigation.ts:29-46](); [.pi/skills/p2-ui.md:25-28](); [.pi/skills/p2-ui.md:64-74]()

## Transcript virtualization and scroll anchoring

`use-chat-scroll.ts` describes a virtual transcript that renders rows near the viewport, preserves the reader’s place as row sizes change, follows the answer at the bottom, and can reveal an entry in loaded history. It explains why the implementation uses top-based scrolling: updates below the reader, such as streamed answer growth or a growing composer, do not change a top-based `scrollTop`; a reversed column would instead require correcting for those changes and can jump under Android Chrome’s independently scrolling behavior. [apps/p2/src/web/use-chat-scroll.ts:1-12]()

The list layout places a top spacer, rendered rows in normal flow, and a bottom spacer inside `.rows`. Measured row heights are retained per conversation through `keptSizes`; only rows never rendered need estimated heights. The source also records that rows carry their own spacing, so the measured border box accounts for the full row contribution. [apps/p2/src/web/use-chat-scroll.ts:20-23]()

For browsers supporting CSS `overflow-anchor`, the browser keeps the reader’s place when content above them changes. The source’s fallback for browsers such as Safari uses the first visible row as an anchor: while the reader scrolls, corrections are held as a transform rather than repeatedly written to `scrollTop`; the correction is written when scrolling settles, or sooner near an edge where content would otherwise be pushed past. [apps/p2/src/web/use-chat-scroll.ts:13-18](); [apps/p2/src/web/use-chat-scroll.ts:53-56]()

**Diagram: Transcript reader position mapped to `TranscriptScroll` state**

```mermaid
flowchart TD
  HistoryChange["Older history or row size changes"] --> RowLayout["RowLayout"]
  RowLayout --> RenderedRange["range and rendered rows"]
  RenderedRange --> Spacers["Top and bottom spacers"]
  RenderedRange --> ResizeObserver["ResizeObserver"]
  ResizeObserver --> keptSizes["keptSizes"]
  CSSCheck["CSS.supports overflow-anchor"] --> NativePath["Browser CSS scroll anchoring"]
  CSSCheck --> FallbackPath["Manual anchor path"]
  FallbackPath --> Anchor["#anchor first visible row"]
  FallbackPath --> Hold["#hold pending correction"]
  Hold --> Transform["Transform rows while scrolling"]
  Transform --> Settled["Write correction when scroll settles"]
  Pinned["pinned and atBottom"] --> EndFollow["Follow answer at transcript end"]
  Reveal["revealInTranscripts entryId"] --> Target["#target reveal state"]
```

Sources: [apps/p2/src/web/use-chat-scroll.ts:13-23](); [apps/p2/src/web/use-chat-scroll.ts:24-56](); [apps/p2/src/web/use-chat-scroll.ts:80-87](); [apps/p2/src/web/use-chat-scroll.ts:89-132]()

### `TranscriptScroll` responsibilities

`TranscriptScroll` owns a `RowLayout`, the inclusive rendered `range`, and the `pinned`/`atBottom` flags. It also tracks loaded-history status (`more`, `loading`, and optional `size`) and an `onEarlier` callback. Its private state includes source rows and estimates, rendered/replaced ranges, DOM references for the scroller/list/spacers, a row-element map, a `ResizeObserver`, spacer dimensions, an anchor, a saved viewport position, and a reveal target. [apps/p2/src/web/use-chat-scroll.ts:28-42](); [apps/p2/src/web/use-chat-scroll.ts:89-132]()

The module-level `mounted` set allows `revealInTranscripts(entryId)` to ask mounted transcript controllers to reveal an entry; it returns `true` as soon as one controller succeeds and `false` if none has it loaded. The shown source defines `toEnd` to avoid writing `scrollTop` when already at the end, noting that even a no-op write can stop WebKit fling momentum. [apps/p2/src/web/use-chat-scroll.ts:72-87]()

| Concern | Code entity or state |
|---|---|
| Virtual row identity | `ListRow` carries a stable `key` and either an `entryId` or a collection of `entryIds`. [apps/p2/src/web/use-chat-scroll.ts:28-32]() |
| Render window | `RowRange` and `TranscriptScroll.range` identify the rendered rows. [apps/p2/src/web/use-chat-scroll.ts:28-35](); [apps/p2/src/web/use-chat-scroll.ts:89-92]() |
| Estimated and measured heights | `RowEstimates.estimate` and `RowEstimates.measured`; `keptSizes` is imported for retained sizes. [apps/p2/src/web/use-chat-scroll.ts:24-26](); [apps/p2/src/web/use-chat-scroll.ts:37-41]() |
| Loading history before the reader reaches the start | The source defines `PREFETCH = 3` viewports and `EDGE = 2` viewports, with comments describing their history-loading and edge-rendering purposes. [apps/p2/src/web/use-chat-scroll.ts:45-52]() |
| Bottom following | `pinned`, `atBottom`, `fromEnd`, `isBottom`, and `toEnd` express and implement end-of-transcript positioning. [apps/p2/src/web/use-chat-scroll.ts:58-78](); [apps/p2/src/web/use-chat-scroll.ts:91-96]() |
| Entry reveal | `revealInTranscripts` delegates to mounted `TranscriptScroll` instances; the controller stores reveal state in `#target`. [apps/p2/src/web/use-chat-scroll.ts:80-87](); [apps/p2/src/web/use-chat-scroll.ts:131-132]() |

Sources: [apps/p2/src/web/use-chat-scroll.ts:24-52](); [apps/p2/src/web/use-chat-scroll.ts:55-87](); [apps/p2/src/web/use-chat-scroll.ts:89-132]()

## Mobile UI parity and virtual-scroll tests

The browser tests use isolated fake-provider fixtures, and the UI-parity suite is skipped when browser tests are unavailable. The parity test’s `Browser.phone()` configures a 390 × 844 viewport with mobile emulation enabled. The setup starts a web fixture, launches headless Chromium, connects through the Chrome DevTools WebSocket, enables page/network lifecycle events, and applies phone metrics. [apps/p2/test/p2/ui-parity.test.ts:1-2](); [apps/p2/test/p2/ui-parity.test.ts:96-108](); [apps/p2/test/p2/ui-parity.test.ts:110-149]()

The visible parity case is named “opens Providers in the viewport after closing the translated phone drawer.” It opens the app, clicks the Sessions button, waits for and clicks Providers, and waits for a Providers dialog. The source comment notes that the sheet begins below the viewport during its slide animation and that the test measures the final layout; the supplied excerpt ends before the final layout assertion is visible. [apps/p2/test/p2/ui-parity.test.ts:157-166]()

The virtual-scroll suite seeds a session from `bigSessionEntries(360, 3_000)` and adds generated PNG images to every third qualifying user input. Its helpers identify a visible row and its screen position, check whether the scroller is at the top or end, wait for scroll-position stability across animation frames, and search for touch points beside activity tickers and buttons. These helpers support checks of position preservation around long, variable-height content and interactive activity UI. [apps/p2/test/p2/ui-virtual-scroll.test.ts:16-48](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:50-73](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:76-107]()

One visible virtual-scroll case checks that fast wheel scrolling continues through older history pages until the conversation’s start. Its comments state that older pages load ahead of the reader and that a page arriving mid-scroll should not stop scrolling at the top edge; the excerpt shows the test opening the session and beginning its scroll loop, but not the remainder of the assertion. [apps/p2/test/p2/ui-virtual-scroll.test.ts:132-142]()

**Diagram: Browser regression fixtures mapped to test entities**

```mermaid
flowchart LR
  MobileParity["Mobile UI parity"] --> uiParity["ui-parity.test.ts"]
  uiParity --> Browser["Browser"]
  Browser --> phone["phone 390x844"]
  uiParity --> Fixture["startFixture web true"]
  uiParity --> ProvidersCase["Providers dialog after phone drawer"]
  VirtualScroll["Virtual transcript regressions"] --> uiVirtual["ui-virtual-scroll.test.ts"]
  uiVirtual --> bigSessionEntries["bigSessionEntries 360 3000"]
  uiVirtual --> entriesWithImages["entriesWithImages"]
  entriesWithImages --> PNG["png"]
  uiVirtual --> VISIBLE_ROW["VISIBLE_ROW"]
  uiVirtual --> STILL["STILL"]
  uiVirtual --> OlderPagesCase["fast wheel scroll through older pages"]
```

Sources: [apps/p2/test/p2/ui-parity.test.ts:21-108](); [apps/p2/test/p2/ui-parity.test.ts:110-166](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:16-48](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:50-107](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:109-142]()

### Test coverage at a glance

| Test surface | What the supplied code establishes |
|---|---|
| Mobile viewport setup | `Browser.phone()` emulates a mobile device at 390 × 844. [apps/p2/test/p2/ui-parity.test.ts:96-103]() |
| Drawer/provider parity case | The visible test drives the Sessions button and Providers dialog, with a stated final-layout check after the sheet animation. [apps/p2/test/p2/ui-parity.test.ts:157-166]() |
| Long virtual transcript fixture | The test creates a large session and attaches PNG images with several aspect ratios to selected user entries. [apps/p2/test/p2/ui-virtual-scroll.test.ts:16-73]() |
| Position and stability probes | Helpers inspect visible-row position, top/end status, and scroll settling across animation frames. [apps/p2/test/p2/ui-virtual-scroll.test.ts:76-98]() |
| Activity-wheel interaction | The touch-point helper avoids `.el-ticker` and buttons when selecting a scroll location. [apps/p2/test/p2/ui-virtual-scroll.test.ts:99-105]() |
| Older-page loading | A visible case is titled around maintaining fast wheel scrolling through older pages until the conversation start. [apps/p2/test/p2/ui-virtual-scroll.test.ts:132-142]() |

Sources: [apps/p2/test/p2/ui-parity.test.ts:96-108](); [apps/p2/test/p2/ui-parity.test.ts:157-166](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:16-107](); [apps/p2/test/p2/ui-virtual-scroll.test.ts:132-142]()

## Implementation constraints and extension points

The gesture helpers expose behavior through callbacks instead of owning drawer navigation or sheet state: `attachSheetDrag` receives `close`, while `attachSwipeBack` receives `canGoBack`, `swipe`, and `swipeEnd`. Both return cleanup functions, allowing their event listeners to be detached with the lifecycle of the popup. [apps/p2/src/web/elanor-extra/sheet-drag.ts:55-59](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:131-143](); [apps/p2/src/web/elanor-extra/swipe-back.ts:37-47](); [apps/p2/src/web/elanor-extra/swipe-back.ts:89-100]()

In p2’s UI, gesture handling should remain consistent with its own sheet and route-stack model: sheets are `Sheet` components, pages inside sheets use the header’s Back action, and swipe/close behavior should remove the appropriate route layer rather than introduce separate component-local navigation state. [apps/p2/src/web/SidePanel.tsx:63-100](); [apps/p2/src/web/navigation.ts:12-12](); [.pi/skills/p2-ui.md:12-15](); [.pi/skills/p2-ui.md:64-74]()

The transcript controller avoids unnecessary `scrollTop` writes at the end of the list because WebKit can stop fling momentum even for a write that does not change the value. Its anchoring design separates visual correction during an active scroll from layout-affecting correction after scrolling settles. These are important constraints when changing mobile scroll behavior: regressions can appear as interrupted momentum or a moved visible row even when the final scroll position seems reasonable. [apps/p2/src/web/use-chat-scroll.ts:13-18](); [apps/p2/src/web/use-chat-scroll.ts:72-78]()

Sources: [apps/p2/src/web/elanor-extra/sheet-drag.ts:55-59](); [apps/p2/src/web/elanor-extra/sheet-drag.ts:131-143](); [apps/p2/src/web/elanor-extra/swipe-back.ts:37-47](); [apps/p2/src/web/elanor-extra/swipe-back.ts:89-100](); [apps/p2/src/web/SidePanel.tsx:63-100](); [apps/p2/src/web/navigation.ts:12-12](); [.pi/skills/p2-ui.md:12-15](); [.pi/skills/p2-ui.md:64-74](); [apps/p2/src/web/use-chat-scroll.ts:13-18](); [apps/p2/src/web/use-chat-scroll.ts:72-78]()

---

