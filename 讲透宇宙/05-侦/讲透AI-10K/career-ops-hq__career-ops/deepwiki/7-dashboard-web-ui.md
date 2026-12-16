<!-- source: DeepWiki mcp.deepwiki.com · repo career-ops-hq/career-ops · page 7 Dashboard & Web UI · fetched 2026-11-19 -->

# Dashboard & Web UI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [dashboard/internal/data/career.go](dashboard/internal/data/career.go)
- [dashboard/internal/data/career_test.go](dashboard/internal/data/career_test.go)
- [dashboard/internal/ui/screens/pipeline.go](dashboard/internal/ui/screens/pipeline.go)
- [dashboard/internal/ui/screens/pipeline_flash_test.go](dashboard/internal/ui/screens/pipeline_flash_test.go)
- [dashboard/internal/ui/screens/pipeline_test.go](dashboard/internal/ui/screens/pipeline_test.go)
- [dashboard/internal/ui/screens/progress.go](dashboard/internal/ui/screens/progress.go)
- [dashboard/internal/ui/screens/viewer.go](dashboard/internal/ui/screens/viewer.go)
- [dashboard/internal/ui/screens/viewer_test.go](dashboard/internal/ui/screens/viewer_test.go)
- [dashboard/main.go](dashboard/main.go)
- [web/src/app/globals.css](web/src/app/globals.css)
- [web/src/components/cv/cv-ingest.tsx](web/src/components/cv/cv-ingest.tsx)
- [web/src/components/home/decision-card.tsx](web/src/components/home/decision-card.tsx)
- [web/src/components/home/first-run-home.tsx](web/src/components/home/first-run-home.tsx)
- [web/src/components/mobile-nav.tsx](web/src/components/mobile-nav.tsx)
- [web/src/components/pipeline-view.tsx](web/src/components/pipeline-view.tsx)
- [web/src/lib/company-presentation.mjs](web/src/lib/company-presentation.mjs)
- [web/tests/lib/company-presentation.test.mjs](web/tests/lib/company-presentation.test.mjs)
- [web/tests/lib/decision-card-cta.test.mjs](web/tests/lib/decision-card-cta.test.mjs)
- [web/tests/lib/first-run-copy.test.mjs](web/tests/lib/first-run-copy.test.mjs)

</details>



This parent page provides a high-level overview of the two visual interfaces offered by CareerOps: the high-performance Go Terminal Dashboard (TUI) and the feature-rich Next.js Web Dashboard. Both interfaces operate as thin consumption and orchestration layers over the same flat-file data contract.

For implementation details, see child pages:
- [Go Terminal Dashboard (TUI)](#7.1)
- [Next.js Web Dashboard](#7.2)

---

## Shared Data Architecture & Data Contract

Both visual interfaces read from and write to the same underlying flat-file storage without a centralized database daemon. They rely on `applications.md` as the canonical source of truth for pipeline tracking [dashboard/internal/data/career.go:85-87](), [web/src/lib/career-ops.ts:155-159]().

- **Flat-File Synchronization**: `ParseApplications` reads the markdown table in `applications.md` and maps columns dynamically, ensuring custom columns or reordered trackers do not desync the parser [dashboard/internal/data/career.go:85-103]().
- **Atomic Operations & Locking**: State changes (such as status updates or appending notes) use a file-locking protocol (`acquireTrackerLock` / `releaseTrackerLock`) to avoid race conditions when the TUI, Web UI, and background Node.js CLI scripts access the tracker concurrently [dashboard/internal/data/career_test.go:36-63]().
- **Report Enrichment**: Both interfaces scan the `reports/` directory to extract metadata—such as job archetypes, compensation notes, and TL;DR summaries—enriching the tracker view dynamically [dashboard/main.go:58-77](), [web/src/app/api/run/route.ts:194-202]().

Sources: [dashboard/internal/data/career.go:85-163](), [dashboard/internal/data/career_test.go:36-96](), [dashboard/main.go:42-77]()

---

## Interface Comparison

| Feature | Go TUI Dashboard (`dashboard/`) | Next.js Web Dashboard (`web/`) |
| :--- | :--- | :--- |
| **Primary Tech** | Go, Bubble Tea, Lipgloss [dashboard/internal/ui/screens/pipeline.go:11-18]() | Next.js, React, Tailwind [web/src/components/pipeline-view.tsx:1-12]() |
| **Best For** | Low-latency keyboard navigation, offline terminal triage | Visual PDF tailoring, browser-based exploration, AI assistant console |
| **PDF Handling** | Opens via OS default handler [dashboard/main.go:224-226]() | In-browser preview, generation flow, and download links |
| **CLI Interaction** | Direct data parsing and file updates | Spawns headless CLI workers via API routes [web/src/app/api/run/route.ts:23-40]() |
| **Theme** | Catppuccin (`catppuccin-mocha`) [dashboard/internal/ui/screens/pipeline_test.go:45]() | Tailwind-based responsive design tokens [web/src/app/globals.css:8-39]() |

Sources: [dashboard/internal/ui/screens/pipeline.go:1-18](), [dashboard/main.go:224-226](), [web/src/components/pipeline-view.tsx:1-12](), [web/src/app/globals.css:8-39]()

---

### System Integration Diagram

This diagram maps Natural Language artifacts (Markdown files and reports) to the Code Entity Space for both the Go TUI and the Next.js Web applications.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A["applications.md"]
        B["reports/*.md"]
        C["cv.md"]
    end

    subgraph "Go_TUI_Code_Entity_Space"
        D["main.go:appModel"]
        E["pipeline.go:PipelineModel"]
        F["career.go:ParseApplications"]
        G["viewer.go:ViewerModel"]
    end

    subgraph "Next_NJS_Code_Entity_Space"
        H["route.ts:/api/run"]
        I["career-ops.ts:readApplications"]
        J["pipeline-view.tsx:PipelineView"]
        K["pdf-render.mjs"]
    end

    F -- "reads" --> A
    I -- "reads" --> A
    G -- "parses" --> B
    H -- "spawns CLI on" --> C
    E -- "updates" --> A
    K -- "writes status to" --> A
    D -- "initializes" --> E
    D -- "initializes" --> G
```
Sources: [dashboard/main.go:29-40](), [dashboard/internal/data/career.go:86-163](), [web/src/lib/career-ops.ts:155-159](), [web/src/app/api/run/route.ts:23-40]()

---

## Go Terminal Dashboard (TUI)

The Go-based dashboard is structured around the `Bubble Tea` Elm architecture (`main.go` and `screens` packages). It offers lightning-fast keyboard-driven filtering, searching, and viewing of evaluation reports.

- **`PipelineModel`**: Manages tabbed filtering (All, Evaluated, Applied, Interview, Rejected, Discarded), sorting cycles, and real-time search across companies, roles, and notes [dashboard/internal/ui/screens/pipeline.go:118-170](), [dashboard/internal/ui/screens/pipeline_test.go:117-155]().
- **`ViewerModel`**: Provides an integrated markdown viewer supporting custom inline rendering, wrapped blockquotes, and fenced code blocks [dashboard/internal/ui/screens/viewer.go:32-46](), [dashboard/internal/ui/screens/viewer_test.go:50-76]().
- **Atomic Mutations**: Executes atomic status changes and notes appends (such as structured discard reasons via `PipelineUpdateStatusAndNotesMsg`) directly against `applications.md` [dashboard/internal/ui/screens/pipeline.go:75-90](), [dashboard/main.go:128-135]().

For deep technical details, architecture specs, and internationalization catalogs, see **[Go Terminal Dashboard (TUI)](#7.1)**.

Sources: [dashboard/internal/ui/screens/pipeline.go:1-170](), [dashboard/internal/ui/screens/viewer.go:32-46](), [dashboard/main.go:128-135]()

---

## Next.js Web Dashboard

The Web UI (`web/`) delivers a browser-based graphic interface built with React, Next.js App Router, and Tailwind CSS. It supports rich visual exploration, triage queues, and AI-assisted workflows.

- **Views & Components**: Includes `PipelineView` for managing application lists with URL-driven state sync, `DecisionCard` for quick review actions, and the `InboxTriage` component [web/src/components/pipeline-view.tsx:34-80](), [web/src/components/home/decision-card.tsx:15-35]().
- **API Routes & CLI Bridge**: Exposes endpoints like `/api/run` to invoke backend Node.js CLI routines and stream process logs back to the client interface [web/src/app/api/run/route.ts:23-40]().
- **CV & Apply Flows**: Manages CV ingestion streaming (`CvIngest`), PDF generation wrappers, and tailored application prompt generation [web/src/components/cv/cv-ingest.tsx:30-90]().

For deep technical details, routing contracts, and component architecture, see **[Next.js Web Dashboard](#7.2)**.

Sources: [web/src/components/pipeline-view.tsx:34-120](), [web/src/components/home/decision-card.tsx:15-35](), [web/src/app/api/run/route.ts:23-40]()

---

### Update & Concurrency Flow

This sequence diagram illustrates how file locking prevents collision when either interface mutates application status on disk.

```mermaid
sequenceDiagram
    participant User
    participant UI as "Dashboard_UI_TUI_or_Web"
    participant Lock as "career_ops_tracker_lock"
    participant Disk as "applications.md"

    User->>UI: "Trigger_Status_Update_to_Interview"
    UI->>Lock: "acquireTrackerLock()"
    Note over Lock: "Enforces single writer across CLI, TUI, and Web"
    Lock-->>UI: "Lock_Acquired"
    UI->>Disk: "Read_Target_Row"
    UI->>Disk: "Write_Updated_Row_Atomically"
    UI->>Lock: "releaseTrackerLock()"
    UI-->>User: "UI_Refreshed_With_New_State"
```
Sources: [dashboard/internal/data/career_test.go:36-63](), [dashboard/internal/data/career.go:120-135]()

---

