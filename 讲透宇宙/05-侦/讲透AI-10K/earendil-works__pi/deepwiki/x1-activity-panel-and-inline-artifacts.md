<!-- source: DeepWiki mcp.deepwiki.com · repo earendil-works/pi · extra page Activity Panel and Inline Artifacts · fetched 2026-11-19 -->

# Activity Panel and Inline Artifacts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/p2/docs/artifacts.md](apps/p2/docs/artifacts.md)
- [apps/p2/docs/tool-ui.md](apps/p2/docs/tool-ui.md)
- [apps/p2/docs/views.md](apps/p2/docs/views.md)
- [apps/p2/plugins/artifacts/activity.tsx](apps/p2/plugins/artifacts/activity.tsx)
- [apps/p2/plugins/artifacts/panes.tsx](apps/p2/plugins/artifacts/panes.tsx)
- [apps/p2/plugins/send-file/activity.tsx](apps/p2/plugins/send-file/activity.tsx)
- [apps/p2/plugins/views/contract.ts](apps/p2/plugins/views/contract.ts)
- [apps/p2/plugins/views/doc.ts](apps/p2/plugins/views/doc.ts)
- [apps/p2/plugins/views/sheet.tsx](apps/p2/plugins/views/sheet.tsx)
- [apps/p2/plugins/views/tool.ts](apps/p2/plugins/views/tool.ts)
- [apps/p2/plugins/views/worker.ts](apps/p2/plugins/views/worker.ts)
- [apps/p2/src/web/Chat.tsx](apps/p2/src/web/Chat.tsx)
- [apps/p2/src/web/Viewer.tsx](apps/p2/src/web/Viewer.tsx)
- [apps/p2/src/web/activity/ActivityRow.tsx](apps/p2/src/web/activity/ActivityRow.tsx)
- [apps/p2/src/web/activity/ActivitySheet.tsx](apps/p2/src/web/activity/ActivitySheet.tsx)
- [apps/p2/src/web/activity/ThoughtSlot.tsx](apps/p2/src/web/activity/ThoughtSlot.tsx)
- [apps/p2/src/web/activity/activity.css](apps/p2/src/web/activity/activity.css)
- [apps/p2/src/web/activity/model.ts](apps/p2/src/web/activity/model.ts)
- [apps/p2/src/web/use-chat-scroll.ts](apps/p2/src/web/use-chat-scroll.ts)
- [apps/p2/test/p2/activity-model.test.ts](apps/p2/test/p2/activity-model.test.ts)
- [apps/p2/test/p2/ui-activity.test.ts](apps/p2/test/p2/ui-activity.test.ts)
- [apps/p2/test/p2/ui-detail.test.ts](apps/p2/test/p2/ui-detail.test.ts)
- [apps/p2/test/p2/ui-inline-artifacts.test.ts](apps/p2/test/p2/ui-inline-artifacts.test.ts)
- [apps/p2/test/p2/views.test.ts](apps/p2/test/p2/views.test.ts)

</details>



## Purpose and scope

This page describes how p2 turns transcript activity into chat rows and an expandable activity panel, and how artifacts can be shown inline in the transcript. It covers the activity model and web UI behavior visible in the supplied source excerpts, plus the artifact rendering and sizing behavior exercised by the browser tests. [apps/p2/src/web/activity/model.ts:1-6]() [apps/p2/src/web/activity/ActivityRow.tsx:1-2]() [apps/p2/plugins/artifacts/activity.tsx:1-3]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:1-4]()

Sources: [apps/p2/src/web/activity/model.ts:1-6]() [apps/p2/src/web/activity/ActivityRow.tsx:1-2]() [apps/p2/plugins/artifacts/activity.tsx:1-3]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:1-4]()

## Activity subsystem model

### Transcript-to-activity data model

`chatItems` converts transcript `Item`s into ordered `ChatItem`s for the chat UI. The model distinguishes runs of tool calls (`activity`), intermediate assistant text and thinking, the final `answer`, and user-facing `results`. A call whose result is shown in place becomes a `results` item immediately after its call and divides activity runs around it. [apps/p2/src/web/activity/model.ts:1-6]() [apps/p2/src/web/activity/model.ts:34-90]() [apps/p2/src/web/activity/model.ts:95-100]() [apps/p2/test/p2/activity-model.test.ts:103-134]() [apps/p2/test/p2/activity-model.test.ts:136-173]()

| Entity | Role |
|---|---|
| `Step` | One tool call, carrying its ID, `ToolView`, and `running`, `done`, or `error` status. [apps/p2/src/web/activity/model.ts:11-13]() |
| `Words` | A thinking block or assistant text on an activity wheel, with a `live` marker. [apps/p2/src/web/activity/model.ts:25-27]() |
| `WheelEntry` | Ordered wheel content: a call step or `Words`. [apps/p2/src/web/activity/model.ts:25-27]() |
| `ChatItem` `activity` | A run of calls, optionally with wheel entries, individual call rows, entry IDs, working state, and timing. [apps/p2/src/web/activity/model.ts:34-53]() |
| `ChatItem` `thought` / `text` | Assistant content kept outside the answer. At detail 4, a thought can be displayed in full. [apps/p2/src/web/activity/model.ts:54-71]() |
| `ChatItem` `answer` | The turn’s final assistant text and its message metadata. [apps/p2/src/web/activity/model.ts:73-81]() |
| `ChatItem` `results` | Tool results intended for the person, including artifacts, sent files, and opened ports. [apps/p2/src/web/activity/model.ts:83-90]() |

`Detail` controls how much of a turn is represented in the transcript versus its activity wheel. The model defines levels 1–4 and sets `DEFAULT_DETAIL` to 2: assistant text remains in the transcript while thinking and calls appear on wheels. [apps/p2/src/web/activity/model.ts:14-23]()

`toolStatus` maps interrupted and failed calls to `error`, completed calls to `done`, and other states to `running`. `resolveNested` can replace a tool’s `calls` with the nested calls supplied by the matching `ToolActivity` contribution; it caches resolved tool views per activity table and tool view. [apps/p2/src/web/activity/model.ts:92-124]()

### Data flow: transcript items to chat rows

The identifiers below are the model’s code entities: `Item`, `chatItems`, `ToolActivityTable`, `ChatItem`, `Step`, and `WheelEntry`. `Chat.tsx` consumes the model alongside `ActivityRow`, `ActivityLayer`, and `Results`. [apps/p2/src/web/activity/model.ts:9-13]() [apps/p2/src/web/activity/model.ts:34-43]() [apps/p2/src/web/Chat.tsx:15-26]()

**Diagram: Transcript-to-activity code path**

```mermaid
flowchart LR
    Item["transcript Item"] --> chatItems["chatItems"]
    ToolActivityTable["ToolActivityTable"] --> resolveNested["resolveNested"]
    chatItems --> ChatItem["ChatItem"]
    ChatItem --> activity["activity"]
    ChatItem --> answer["answer"]
    ChatItem --> results["results"]
    activity --> Step["Step"]
    activity --> WheelEntry["WheelEntry"]
    Chat["Chat.tsx"] --> ActivityRow["ActivityRow"]
    Chat --> ActivityLayer["ActivityLayer"]
    Chat --> Results["Results"]
```

Sources: [apps/p2/src/web/activity/model.ts:9-13]() [apps/p2/src/web/activity/model.ts:34-43]() [apps/p2/src/web/activity/model.ts:92-124]() [apps/p2/src/web/Chat.tsx:15-26]()

### Activity grouping and result placement

The model’s `partsOf` assembles a response run into ordered parts, coalescing consecutive calls and retaining response references for timing and entry IDs. The `calls` helper reuses a preceding call group; a new group is keyed by the prior part or the `after` key. [apps/p2/src/web/activity/model.ts:132-154]()

A tool can contribute a `hasResult` classification through `ToolActivity`: the activity-model tests show `"inline"` results being placed immediately after their call and `"after"` results being grouped after the answer. In the tested inline case, the result splits adjacent call runs; the subsequent activity key is derived from the result key. [apps/p2/test/p2/activity-model.test.ts:24-44]() [apps/p2/test/p2/activity-model.test.ts:136-173]()

Tool-specific labels and summaries are registered by plugins rather than hard-coded into the activity row. For example, the supplied tool UI documentation describes a web facet contributing `ToolActivity` under a tool name to `ToolActivities`, with separate worker, web, and TUI responsibilities. [apps/p2/docs/tool-ui.md:11-21]() [apps/p2/docs/tool-ui.md:98-101]()

Sources: [apps/p2/src/web/activity/model.ts:92-100]() [apps/p2/src/web/activity/model.ts:132-154]() [apps/p2/test/p2/activity-model.test.ts:24-44]() [apps/p2/test/p2/activity-model.test.ts:136-173]() [apps/p2/docs/tool-ui.md:11-21]() [apps/p2/docs/tool-ui.md:98-101]()

## Activity rows, panel, and results

### Activity row

`ActivityRow` renders one activity block in the transcript. It uses `ToolActivityContext` to obtain per-tool presentation behavior and uses `Ticker` to display the wheel’s faces. A face can represent a call, thought, or text; failed steps are marked on the ticker face. The row also displays an elapsed time and a `ThoughtSlot` for the latest thought while the activity is working. [apps/p2/src/web/activity/ActivityRow.tsx:30-49]() [apps/p2/src/web/activity/ActivityRow.tsx:50-69]() [apps/p2/src/web/activity/ActivityRow.tsx:74-101]() [apps/p2/src/web/activity/ActivityRow.tsx:131-165]()

At detail 4, `rows` switches to individual call rows and each step toggles the corresponding panel detail. Otherwise, activating a ticker face selects its step; activating the row outside the ticker opens the activity without selecting a specific step. [apps/p2/src/web/activity/ActivityRow.tsx:41-58]() [apps/p2/src/web/activity/ActivityRow.tsx:67-72]() [apps/p2/src/web/activity/ActivityRow.tsx:142-158]()

`useElapsed` returns no duration until it has the needed endpoints. While a run is working, it updates once per second; after the run ends, it uses the recorded end time. [apps/p2/src/web/activity/ActivitySheet.tsx:44-56]()

Sources: [apps/p2/src/web/activity/ActivityRow.tsx:30-69]() [apps/p2/src/web/activity/ActivityRow.tsx:74-101]() [apps/p2/src/web/activity/ActivityRow.tsx:131-165]() [apps/p2/src/web/activity/ActivitySheet.tsx:44-56]()

### Activity panel and navigation

`openActivity(row, step?)` places the requested activity and optional step in the side-panel route. `toggleActivity` closes the panel when the same row and step are already selected, except while the workspace route is active; otherwise it opens the requested activity. [apps/p2/src/web/activity/ActivitySheet.tsx:29-42]()

`ActivityLayer` finds the selected activity row in the supplied chat rows. If the route identifies a step rather than a row, it can find the row containing that step. The layer renders only when the route has an activity, the selected item is an activity, and the side panel is shown. It retains expanded step IDs per activity key. [apps/p2/src/web/activity/ActivitySheet.tsx:58-85]()

`ActivityPanel` uses explicit `entries` when present, or derives call entries from `steps`. It initially expands the route-selected step or the currently running call, and can reveal a newly selected step without discarding other expanded details. Its scroll behavior follows the bottom while the reader is already near the bottom; selecting a step reveals that row’s button. [apps/p2/src/web/activity/ActivitySheet.tsx:87-130]()

The panel is rendered through `SidePanel`. The browser test verifies that opening the activity on a phone uses p2’s sheet, expanding a step does not add a navigation route, browser Back closes the panel, and on wide screens the panel docks at the right without a sheet layer or tab list. It also checks that workspace navigation replaces the activity view and Back restores the selected activity and expansion. [apps/p2/src/web/activity/ActivitySheet.tsx:131-162]() [apps/p2/test/p2/ui-activity.test.ts:50-74]() [apps/p2/test/p2/ui-activity.test.ts:76-99]()

**Diagram: User action to activity panel**

```mermaid
flowchart LR
    ActivityRow["ActivityRow"] --> toggleActivity["toggleActivity"]
    toggleActivity --> getNavigation["getNavigation"]
    toggleActivity --> openActivity["openActivity"]
    openActivity --> showInSidePanel["showInSidePanel"]
    showInSidePanel --> Route["Route.activity"]
    Route --> ActivityLayer["ActivityLayer"]
    ActivityLayer --> ActivityPanel["ActivityPanel"]
    ActivityPanel --> SidePanel["SidePanel"]
    ActivityPanel --> StepList["StepList"]
    StepList --> onExpanded["onExpanded"]
```

Sources: [apps/p2/src/web/activity/ActivityRow.tsx:67-72]() [apps/p2/src/web/activity/ActivitySheet.tsx:29-42]() [apps/p2/src/web/activity/ActivitySheet.tsx:58-85]() [apps/p2/src/web/activity/ActivitySheet.tsx:87-101]() [apps/p2/src/web/activity/ActivitySheet.tsx:131-162]()

### Step details and visual styling

The panel delegates step rendering to `StepList` and step-detail rendering to `StepDetail`; the supplied source excerpt does not include their implementations. The activity stylesheet defines the activity row, labels, detail sections, command/output blocks, and image presentation. In particular, command and output text wrap within the panel, failed command output uses the negative text color, and detail images are constrained to the available inline width. [apps/p2/src/web/activity/ActivitySheet.tsx:11-23]() [apps/p2/src/web/activity/ActivitySheet.tsx:149-160]() [apps/p2/src/web/activity/activity.css:70-83]() [apps/p2/src/web/activity/activity.css:95-119]() [apps/p2/src/web/activity/activity.css:133-182]()

The stylesheet also fixes the activity row to one `--row` height so that switching between a working wheel and a thought does not change the row’s height. Completed activity rows use secondary text color, while the duration uses tabular numerals. [apps/p2/src/web/activity/activity.css:28-62]()

Sources: [apps/p2/src/web/activity/ActivitySheet.tsx:11-23]() [apps/p2/src/web/activity/ActivitySheet.tsx:149-160]() [apps/p2/src/web/activity/activity.css:28-62]() [apps/p2/src/web/activity/activity.css:70-83]() [apps/p2/src/web/activity/activity.css:95-119]() [apps/p2/src/web/activity/activity.css:133-182]()

### Results after the answer

The model defines `results` as user-facing tool outputs, including artifacts, sent files, and opened ports. `Chat.tsx` imports the `Results` renderer, and the model tests assert that an artifact classified for after-answer display appears after the answer. [apps/p2/src/web/activity/model.ts:83-90]() [apps/p2/src/web/Chat.tsx:15-26]() [apps/p2/test/p2/activity-model.test.ts:103-134]()

The supplied excerpts do not include the implementation of `Results.tsx`; therefore, this page does not infer its card or link rendering details. [apps/p2/src/web/Chat.tsx:25-26]()

Sources: [apps/p2/src/web/activity/model.ts:83-90]() [apps/p2/src/web/Chat.tsx:15-26]() [apps/p2/test/p2/activity-model.test.ts:103-134]()

## Inline artifact rendering and preview

### Artifact tool activity integration

The artifacts plugin’s `activity.tsx` contributes an artifact-specific `ToolActivity` presentation. It derives an artifact ID from tool arguments or result details, generates labels and summaries, and renders a shown artifact through `InlineArtifact`. [apps/p2/plugins/artifacts/activity.tsx:25-47]() [apps/p2/plugins/artifacts/activity.tsx:49-55]()

The activity-model tests establish the display contract: an inline artifact result follows its call in the transcript, whereas an artifact result classified for after-answer display is included in the turn’s results. [apps/p2/test/p2/activity-model.test.ts:136-173]()

The browser test exercises code-mode scripts that call `tools.artifact_write(...)` and then `tools.artifact_show(...)`. It verifies that inline Markdown appears without an extra tap, in the position after its script’s activity row and before the answer. [apps/p2/test/p2/ui-inline-artifacts.test.ts:45-69]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:83-98]()

The supplied excerpts do not include the artifact store or tool implementation, so persistence format, validation limits, versioning, and store APIs are not specified here. [apps/p2/test/p2/ui-inline-artifacts.test.ts:10-13]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:45-55]()

Sources: [apps/p2/plugins/artifacts/activity.tsx:25-55]() [apps/p2/test/p2/activity-model.test.ts:136-173]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:10-13]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:45-69]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:83-98]()

### Inline pane lifecycle, selection, and sizing

`InlineArtifact` obtains the session and artifact ID, reads the artifact list with `useArtifacts(session)`, finds the artifact’s registered `ViewKinds` pane, and renders that pane when it is mounted. The pane receives the session, item ID, `inline`, editability, a selection callback, and an empty annotations list. [apps/p2/plugins/artifacts/activity.tsx:49-55]() [apps/p2/plugins/artifacts/activity.tsx:65-77]() [apps/p2/plugins/artifacts/activity.tsx:137-174]()

When a pane reports a selection, `InlineArtifact` calls `views.selectInline` with the artifact kind, item ID, a title truncated to 120 characters, and the selection data. The test fixture’s HTML example uses `window.p2view` to subscribe to state, set state, and select a value; this demonstrates the page-facing interaction exercised by the test, not the implementation of the artifact bridge. [apps/p2/plugins/artifacts/activity.tsx:137-149]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:20-33]()

To avoid mounting every artifact pane in a long transcript, the component uses two `IntersectionObserver`s. It mounts the pane when within a 100% root margin and keeps it mounted while within a 200% margin, providing hysteresis near the viewport edge. Before unmounting, it saves the current card height. The height is reserved while the pane is away or settling after remount; a pane report updates the cached height and ends settling, with a 1500 ms timeout as a fallback. [apps/p2/plugins/artifacts/activity.tsx:57-64]() [apps/p2/plugins/artifacts/activity.tsx:78-118]() [apps/p2/plugins/artifacts/activity.tsx:119-135]() [apps/p2/plugins/artifacts/activity.tsx:177-178]()

If the artifact list has loaded but no matching artifact exists, the inline card displays a deleted-artifact message. [apps/p2/plugins/artifacts/activity.tsx:137-160]()

**Diagram: Inline artifact rendering and size retention**

```mermaid
flowchart LR
    artifact_show["artifact_show"] --> ShownArtifact["ShownArtifact"]
    ShownArtifact --> InlineArtifact["InlineArtifact"]
    InlineArtifact --> useArtifacts["useArtifacts"]
    InlineArtifact --> ViewKinds["ViewKinds"]
    ViewKinds --> Pane["Pane"]
    InlineArtifact --> IntersectionObserver["IntersectionObserver"]
    IntersectionObserver --> mounted["mounted"]
    InlineArtifact --> inlineHeights["inlineHeights"]
    inlineHeights --> reserved["reserved minHeight"]
    Pane --> InlineSizeContext["InlineSizeContext"]
    Pane --> select["select"]
    select --> selectInline["views.selectInline"]
```

Sources: [apps/p2/plugins/artifacts/activity.tsx:49-55]() [apps/p2/plugins/artifacts/activity.tsx:65-77]() [apps/p2/plugins/artifacts/activity.tsx:78-118]() [apps/p2/plugins/artifacts/activity.tsx:119-149]() [apps/p2/plugins/artifacts/activity.tsx:151-178]()

### HTML sandbox and height fitting

The browser tests verify that an inline HTML artifact is rendered in an `iframe` whose `sandbox` attribute is exactly `allow-scripts allow-modals allow-pointer-lock`. They also verify an artifact-frame URL containing the session, artifact ID, and version, and confirm that the parent cannot access `contentDocument`—consistent with the tested opaque-origin isolation. [apps/p2/test/p2/ui-inline-artifacts.test.ts:100-122]()

The test verifies that a page reporting 240 pixels of content is fitted to a 240-pixel frame, while a taller page is capped at 70vh. It also checks that the frame height remains stable when the artifact is scrolled out of view and back in, preserving the reader’s place. [apps/p2/test/p2/ui-inline-artifacts.test.ts:100-134]() [apps/p2/test/p2/ui-inline-artifacts.test.ts:136-145]()

The provided source excerpts do not include the `Viewer` component, artifact-frame route, message protocol, or the code that measures and applies iframe content height. Consequently, the observed sandbox and sizing contract is documented here from the browser tests; implementation details of those mechanisms are not inferred. [apps/p2/test/p2/ui-inline-artifacts.test.ts:100-145]()

Sources: [apps/p2/test/p2/ui-inline-artifacts.test.ts:100-145]()

### Web, TUI, and generic tool renderers

The p2 tool UI documentation defines three plugin facets: the worker facet registers the tool, the web facet contributes `ToolActivity` to `ToolActivities`, and the TUI facet contributes renderers to `TuiToolRenderers`. Tool display is therefore plugin-owned; the core does not assign presentation by tool name. [apps/p2/docs/tool-ui.md:11-21]()

The supplied excerpts do not include the artifacts plugin’s TUI renderer or `Viewer` implementation. Their exact classes, commands, and artifact-format rendering behavior cannot be established from the available source excerpts. [apps/p2/docs/tool-ui.md:11-21]()

Sources: [apps/p2/docs/tool-ui.md:11-21]()

---

