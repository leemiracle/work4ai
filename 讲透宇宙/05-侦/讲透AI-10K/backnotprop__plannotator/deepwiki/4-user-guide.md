<!-- source: DeepWiki mcp.deepwiki.com · repo backnotprop/plannotator · page 4 User Guide · fetched 2026-11-19 -->

# User Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/editor/App.tsx](packages/editor/App.tsx)
- [packages/editor/index.css](packages/editor/index.css)
- [packages/review-editor/components/DiffOptionsPopover.tsx](packages/review-editor/components/DiffOptionsPopover.tsx)
- [packages/ui/components/AnnotationPanel.tsx](packages/ui/components/AnnotationPanel.tsx)
- [packages/ui/components/AttachmentsButton.tsx](packages/ui/components/AttachmentsButton.tsx)
- [packages/ui/components/BlockRenderer.tsx](packages/ui/components/BlockRenderer.tsx)
- [packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx](packages/ui/components/ImageAnnotator/ImageAnnotator.layout.test.tsx)
- [packages/ui/components/ImageAnnotator/Toolbar.tsx](packages/ui/components/ImageAnnotator/Toolbar.tsx)
- [packages/ui/components/ImageAnnotator/index.tsx](packages/ui/components/ImageAnnotator/index.tsx)
- [packages/ui/components/ListItemBody.tsx](packages/ui/components/ListItemBody.tsx)
- [packages/ui/components/ListMarker.tsx](packages/ui/components/ListMarker.tsx)
- [packages/ui/components/Settings.tsx](packages/ui/components/Settings.tsx)
- [packages/ui/components/Viewer.tsx](packages/ui/components/Viewer.tsx)
- [packages/ui/components/plan-diff/PlanCleanDiffView.tsx](packages/ui/components/plan-diff/PlanCleanDiffView.tsx)
- [packages/ui/config/settings.ts](packages/ui/config/settings.ts)
- [packages/ui/hooks/useAnnotationHighlighter.ts](packages/ui/hooks/useAnnotationHighlighter.ts)
- [packages/ui/types.ts](packages/ui/types.ts)
- [packages/ui/utils/parser.test.ts](packages/ui/utils/parser.test.ts)
- [packages/ui/utils/parser.ts](packages/ui/utils/parser.ts)

</details>



This page serves as the landing page for the User Guide section. Plannotator provides a local-first review, annotation, and messaging surface for AI coding agents. When an agent enters a review phase or processes a user request, Plannotator launches a local HTTP server `[packages/server/index.ts:13-15]()` and opens a browser single-page application `[packages/editor/App.tsx:12-16]()` where developers can inspect plans, read code diffs, annotate documents, and return structured feedback.

Sources: [packages/server/index.ts:13-15](), [packages/editor/App.tsx:12-16]()

---

## Interaction Modes

Plannotator exposes multiple interactive surfaces depending on the agent command or invocation context. The diagram below maps each user-facing mode to its underlying server implementation and React application component.

**Plannotator interaction modes and code entities**

```mermaid
flowchart LR
  subgraph "Agent Triggers"
    A1["ExitPlanMode / submit_plan"]
    A2["/plannotator-review"]
    A3["/plannotator-annotate"]
  end

  subgraph "Server Layer"
    S1["startPlannotatorServer\n(packages/server/index.ts)"]
    S2["startReviewServer\n(packages/server/review.ts)"]
    S3["startAnnotateServer\n(packages/server/annotate.ts)"]
  end

  subgraph "Browser SPAs"
    U1["App\n(packages/editor/App.tsx)"]
    U2["ReviewApp\n(packages/review-editor)"]
    U3["HtmlViewer\n(packages/ui/components/html-viewer)"]
  end

  A1 --> S1
  A2 --> S2
  A3 --> S3

  S1 --> U1
  S2 --> U2
  S3 --> U3
```

Sources: [packages/server/index.ts:13-46](), [packages/editor/App.tsx:12-92]()

---

## Sub-Topics and Child Pages

The user guide is divided into the following detailed child pages:

### 1. Plan Review Workflow
End-to-end plan review from the user perspective: browser launch, reading the plan in `Viewer` `[packages/ui/components/Viewer.tsx:119-130]`, keyboard shortcuts, approve vs deny actions, permission modes, strict gates, and what the agent receives back via `waitForDecision`.
For details, see [Plan Review Workflow](#4.1).

Sources: [packages/ui/components/Viewer.tsx:119-130]()

### 2. Creating Annotations
Annotation modes including `selection`, `comment`, `redline`, `quickLabel` `[packages/ui/types.ts:26-27]`, annotation types (`AnnotationType` enum) `[packages/ui/types.ts:20-24]`, `AnnotationToolbar`, comment popovers `[packages/ui/components/CommentPopover.tsx]`, image regions `[packages/ui/components/ImageRegions.ts]`, diagram anchors `[packages/core/diagram-anchor]`, attachments `[packages/ui/types.ts:42-45]`, and rich clipboard copying.
For details, see [Creating Annotations](#4.2).

Sources: [packages/ui/types.ts:20-45](), [packages/ui/types.ts:107-108]()

### 3. Code Review
The `/plannotator-review` workflow: diff display (`DiffViewer`), split vs unified views, file tree and repo explorer, line annotations (`CodeAnnotation`) and code suggestions, commits/sections panels, PR selection, and submitting feedback.
For details, see [Code Review](#4.3).

Sources: [packages/ui/types.ts:79-113]()

### 4. Sharing and Guided Reviews
Sharing mechanisms including URL hash encoding and encrypted short URLs via the paste service, plus portable Guided Reviews (`guide snapshots`, `apps/guides-show`, and the `guide-viewer` package).
For details, see [Sharing and Guided Reviews](#4.4).

Sources: [packages/editor/App.tsx:65-66]()

### 5. Settings and Themes
All configurable settings declared in `SETTINGS` `[packages/ui/config/settings.ts:155-157]`: identity (`getIdentity`) `[packages/ui/utils/identity.ts]`, permission modes, agent switching, auto-close delay, display options, text size, vim mode, plan saving, Obsidian/Bear/Notion integrations, and theme pairs.
For details, see [Settings and Themes](#4.5).

Sources: [packages/ui/config/settings.ts:144-157]()

### 6. Plan Diff
Detecting resubmitted plans: the `+N/-M` badge, rendered (`PlanCleanDiffView`) `[packages/ui/components/plan-diff/PlanCleanDiffView.tsx:2-7]` vs raw diff views, version browser sidebar, comparison against historical versions, and opening diffs in an editor.
For details, see [Plan Diff](#4.6).

Sources: [packages/ui/components/plan-diff/PlanCleanDiffView.tsx:2-7]()

### 7. Annotating Documents, HTML and Live Apps
The `annotate` command surface: markdown, AsciiDoc, HTML files, directories and loopback URLs; linked documents, document contents rail, `HtmlViewer` bridge and sandboxing, and HTML asset handling.
For details, see [Annotating Documents, HTML and Live Apps](#4.7).

Sources: [packages/ui/types.ts:18-19]()

### 8. Questions and Decisions
The `:::question` block format `[packages/ui/components/blocks/QuestionBlock.tsx]`, recommended markers, reviewer answers, question openers, and decision mode / decision cards used to resolve agent asks.
For details, see [Questions and Decisions](#4.8).

Sources: [packages/ui/components/BlockRenderer.tsx:12-18]()

---

## Decision and Feedback Loop

When a user finishes reviewing a plan or document, their decision flows back through the local server to resolve the agent's pending promise.

**Review feedback and decision flow**

```mermaid
sequenceDiagram
  participant User as "Reviewer (Browser)"
  participant App as "App\n(packages/editor/App.tsx)"
  participant Server as "HTTP Server\n(packages/server/index.ts)"
  participant Agent as "Agent CLI"

  User->>App: "Click Approve or Deny + Feedback"
  App->>Server: "POST /api/approve or /api/deny"
  Server->>Agent: "Resolve promise with approved boolean & annotations"
  Agent->>Agent: "Resume execution with feedback markdown"
```

Sources: [packages/server/index.ts:13-46](), [packages/editor/App.tsx:90-91]()

---

