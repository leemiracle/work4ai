<!-- source: DeepWiki mcp.deepwiki.com · repo amosblomqvist/learnharness · extra page Session Navigation & Find · fetched 2026-11-13 -->

# Session Navigation & Find

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [app/api/chats/[id]/dismiss/route.ts](app/api/chats/[id]/dismiss/route.ts)
- [components/abort-turn-dialog.tsx](components/abort-turn-dialog.tsx)
- [components/backdrop-dismiss.ts](components/backdrop-dismiss.ts)
- [components/compaction-divider.tsx](components/compaction-divider.tsx)
- [components/delete-node-dialog.tsx](components/delete-node-dialog.tsx)
- [components/delete-session-dialog.tsx](components/delete-session-dialog.tsx)
- [components/menu-shell.tsx](components/menu-shell.tsx)
- [components/session-find-dom.ts](components/session-find-dom.ts)
- [components/session-find.tsx](components/session-find.tsx)
- [components/session-navigation.tsx](components/session-navigation.tsx)
- [src/core/session-find.ts](src/core/session-find.ts)
- [src/server/dismissal-park.ts](src/server/dismissal-park.ts)
- [tests/delete-node-dialog.test.tsx](tests/delete-node-dialog.test.tsx)
- [tests/render-compaction-divider.test.tsx](tests/render-compaction-divider.test.tsx)
- [tests/session-context.test.tsx](tests/session-context.test.tsx)
- [tests/session-find.test.tsx](tests/session-find.test.tsx)

</details>



This page details the implementation of in-session navigation, find-in-session capabilities, compaction dividers, and the layered `Esc` keyboard dismissal handling within the LearnHarness client UI.

---

## 1. In-Session Navigation & Hash Anchoring

In-session navigation handles scrolling the user to specific message anchors within a transcript, whether via initial full page loads carrying a URL hash or Single-Page Application (SPA) navigation triggered by graph node interactions.

The core scroll router is implemented in `components/session-navigation.tsx`. When a navigation event occurs, `scrollSessionTarget` computes the relative bounding rectangles of target message anchors and cascades the scroll down through nested container elements (such as tall question or code areas) before adjusting the main transcript view [components/session-navigation.tsx:12-24]().

Title: In-Session Navigation Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Graph Link Click / URL Hash Change"] --> B["SPA Hash Navigation Event"]
    end
    subgraph "Code Entity Space"
        B --> C["SessionMessageNavigation\ncomponents/session-navigation.tsx:34"]
        C --> D["jump\ncomponents/session-navigation.tsx:56"]
        D --> E["messageIdFromHash & messageAnchorId\nsrc/core/index.ts"]
        D --> F["scrollSessionTarget\ncomponents/session-navigation.tsx:12"]
        F --> G["StickToBottomContext stopScroll\ncomponents/session-navigation.tsx:14"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/session-navigation.tsx:12-71]()

The `SessionMessageNavigation` component avoids cancellation issues present in frame-chained RequestAnimationFrame (rAF) patterns by utilizing a synchronous interval polling loop during mount/hydration phases [components/session-navigation.tsx:77-92](). This guarantees that transcript records adopted asynchronously or delayed by server-side hydration will successfully receive their target scroll position and highlight flash (`lh-source-highlight`) [components/session-navigation.tsx:63-70]().

Sources: [components/session-navigation.tsx:1-110]()

---

## 2. Find-in-Session Subsystem

The Find-in-Session feature provides literal, case-insensitive, regex-inert string search across displayed transcript text without modifying or indexing raw underlying Markdown or LaTeX ASTs [src/core/session-find.ts:1](), [components/session-find-dom.ts:1-10]().

Title: Find-in-Session Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User types query in find bar"] --> B["DOM Mutation or Query Update"]
    end
    subgraph "Code Entity Space"
        B --> C["SessionFind\ncomponents/session-find.tsx"]
        C --> D["sessionFindRanges\ncomponents/session-find-dom.ts:119"]
        D --> E["displayRuns\ncomponents/session-find-dom.ts:41"]
        E --> F["findSessionTextMatches\nsrc/core/session-find.ts:8"]
        F --> G["publishHighlights (CSS Custom Highlight API)\ncomponents/session-find.tsx"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/session-find-dom.ts:41-142](), [tests/session-find.test.tsx:1-152]()

### The Display DOM Seam

Text extraction is managed by `components/session-find-dom.ts`. The `sessionFindRanges` function inspects designated search roots (`[data-session-find-root]`) while strictly excluding chrome elements, script tags, metafields, and modal dialogs [components/session-find-dom.ts:6-10](). 

The `displayRuns` helper maps rendered DOM text nodes into clean character arrays while collapsing ordinary HTML whitespace. Preformatted blocks (`<pre>`) retain literal spacing rules [components/session-find-dom.ts:41-87]().

### Custom Highlights and Layered Precedence

Matches are exposed to the browser via the CSS Custom Highlight API using `::highlight()` pseudo-element styles injected dynamically via `injectFindStyles` [components/session-find.tsx:1-60]().

The Find bar adheres to the **One-Esc Law**, evaluated via `sessionFindHasForegroundLayer`. If active modal dialogs, menus, or popovers (such as Radix poppers or cheat sheets) are visible in the document, they capture the `Escape` key before the Find bar processes the event [tests/session-find.test.tsx:126-152]().

Sources: [components/session-find-dom.ts:1-156](), [tests/session-find.test.tsx:1-152]()

---

## 3. Compaction Dividers

Compaction dividers mark transcript truncation boundaries where older token streams have been summarized. They are rendered via `components/compaction-divider.tsx` and tested via `tests/render-compaction-divider.test.tsx`.

Two distinct visual registers represent compaction cuts:
1. **CompactionMomentDivider**: A minimal, centered small-text indicator representing the immediate user position when compaction lands, bearing no horizontal rules [components/compaction-divider.tsx:21-29]().
2. **CompactionCutDivider**: A structural divider resembling phase-divider geometry, featuring dotted horizontal rule lines and a pill chip indicating token reduction metrics (e.g., `152k tok`) [components/compaction-divider.tsx:37-48]().

```
[Transcript Tail]
-------------------- [ History compacted · 152k tok ] --------------------
[Kept Messages ...]
```

Following release polish rules, compaction summary bodies are strictly model-facing plumbing; dividers carry no click affordances, and summary text is omitted from the DOM entirely to keep inspection scoped to backend provider logs [tests/render-compaction-divider.test.tsx:60-80]().

Sources: [components/compaction-divider.tsx:1-48](), [tests/render-compaction-divider.test.tsx:1-80]()

---

## 4. Layered Esc & Backdrop Dismiss

When users press `Escape`, multiple application layers compete for dismissal (e.g., closing active mermaid diagram focus views, plan popups, setup dialogs, pending questions, or aborting live agent turns) [components/abort-turn-dialog.tsx:7-25]().

The server counterpart handles silent dismissal routes when questions are skipped or dismissed without triggering turn execution [app/api/chats/[id]/dismiss/route.ts:1-21]().

Title: Esc Layering and Dismissal Routing
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User presses Escape key"] --> B["Document Keyboard Dispatcher"]
    end
    subgraph "Code Entity Space"
        B --> C["AbortTurnDialog\ncomponents/abort-turn-dialog.tsx:110"]
        C --> D["AbortTurnBody\ncomponents/abort-turn-dialog.tsx:50"]
        D -->|Dismiss Pending Question| E["POST /api/chats/[id]/dismiss\napp/api/chats/[id]/dismiss/route.ts:25"]
        D -->|Abort Running Turn| F["Park/Abort Turn Machinery\nsrc/server/dismissal-park.ts"]
    end
    
    classDef default stroke:#000,fill:none;
```
Sources: [components/abort-turn-dialog.tsx:1-144](), [app/api/chats/[id]/dismiss/route.ts:1-65]()

### Stacking Priority Rules

The stacking priority order enforces that user-facing overlays and interactive elements take precedence over background state modifications:
1. **Topmost Overlays**: Dialogs, focus views (`mermaidFocus`, `planOpen`, `setupOpen`) intercept `Esc` first [components/delete-session-dialog.tsx:74-88]().
2. **Practice Problems**: Active problem review cards outrank question dismissals [components/abort-turn-dialog.tsx:41-46]().
3. **Pending Questions**: Unanswered quiz prompts or probe states outrank turn aborts [components/abort-turn-dialog.tsx:36-40]().
4. **Turn Aborts**: Active LLM generation processing streams can be aborted last [components/abort-turn-dialog.tsx:30-35]().

Sources: [components/abort-turn-dialog.tsx:1-144](), [components/delete-session-dialog.tsx:74-88](), [app/api/chats/[id]/dismiss/route.ts:1-65]()

---

