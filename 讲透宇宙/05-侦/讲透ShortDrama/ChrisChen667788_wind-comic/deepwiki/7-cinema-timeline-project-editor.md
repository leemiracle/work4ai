<!-- source: DeepWiki mcp.deepwiki.com · repo ChrisChen667788/wind-comic · page 7 Cinema Timeline & Project Editor · fetched 2026-11-12 -->

# Cinema Timeline & Project Editor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- ROADMAP.md
- app/api/create-stream/route.ts
- [app/api/projects/[id]/timeline/route.ts](app/api/projects/[id]/timeline/route.ts)
- [app/api/series/[id]/cover/route.ts](app/api/series/[id]/cover/route.ts)
- [app/api/series/[id]/route.ts](app/api/series/[id]/route.ts)
- app/api/series/route.ts
- app/api/series/split/route.ts
- app/dashboard/create/page.tsx
- app/dashboard/series/new/page.tsx
- app/dashboard/series/page.tsx
- [app/projects/[id]/page.tsx](app/projects/[id]/page.tsx)
- components/director-console.tsx
- components/project/cinema-timeline.tsx
- components/project/continuity-console.tsx
- components/project/decision-log-panel.tsx
- components/project/emotion-rhythm-chart.tsx
- components/project/pacing-chart.tsx
- components/project/shot-workshop-tab.tsx
- components/sidebar.tsx
- lib/hook-audit.ts
- lib/narration-timeline.ts
- lib/pacing-audit.ts
- lib/repos/series-repo.ts
- lib/series-ai.ts
- lib/series.ts
- lib/timeline-tracks.ts
- tests/v12-17-0-series.test.ts
- tests/v12-199-ux-batch.test.ts
- tests/v12-21-0-series-ai.test.ts
- tests/v3-1-timeline-tracks.test.ts
- tests/v6-2-4-narration-timeline.test.ts

</details>



This section provides an overview of the post-production and project management layer of Wind Comic. It encompasses the non-linear editing (NLE) interface for fine-tuning AI-generated content, the Director Console for high-level pipeline orchestration, and specialized tools for quality control and series-level management.

## Overview

The Project Editor serves as the central hub where the outputs of the 8-agent pipeline are refined. It transitions the workflow from "Generation" to "Curation and Editing." The architecture follows a **Derivation + Override** model: the system generates a default timeline (shots, BGM, subtitles) based on the script, and user edits are stored as persistent overrides rather than destructive changes to the source assets.

### System Mapping: Editor Space to Code Entities

The following diagram bridges the high-level UI concepts to their underlying code implementations and data structures.

**Editor Logic Flow**
```mermaid
graph TD
    subgraph "Natural Language & UI"
        A["Project Detail Page"] -- "renders" --> B["CinemaTimeline"]
        A -- "renders" --> C["DirectorConsole"]
        A -- "renders" --> D["ShotWorkshop"]
    end

    subgraph "Code Entity Space"
        B -- "uses" --> B1["useYjs (hooks/use-yjs.ts)"]
        B -- "calls" --> B2["computeTracks (lib/timeline-tracks.ts)"]
        C -- "calls" --> C1["derivePipelineStages (lib/pipeline-stages.ts)"]
        D -- "triggers" --> D1["regenerate-shot-4k (api/projects/[id]/...)"]
    end

    subgraph "Persistence Layer"
        B2 -- "reads" --> P1[("project_track_edits (DB)")]
        P1 -- "overrides" --> P2[("project_assets (type='script')")]
    end
```
**Sources:** [app/projects/[id]/page.tsx:50-56](), [lib/timeline-tracks.ts:1-13](), [components/director-console.tsx:15-18]()

---

## 7.1 Cinema Timeline (NLE Interface) {#7.1}

The `CinemaTimeline` is a sophisticated React component providing a multi-track editing environment. It supports virtual scrolling to handle long-form content and real-time collaboration via Yjs.

*   **Multi-Track Layout**: Manages three primary tracks: **Shots** (thumbnails and video clips), **BGM** (audio segments with waveform visualization), and **Subtitles** (timed dialogue).
*   **Derivation Model**: Tracks are derived from the `Script` asset [lib/timeline-tracks.ts:205-208](). BGM segments are grouped by "Act" [lib/timeline-tracks.ts:72-103](), while subtitles are mapped to shot dialogue [lib/timeline-tracks.ts:109-126]().
*   **Editing Features**: Supports ripple mode (linked movement of subsequent segments), snapping logic for alignment, and a persistent undo/redo history [components/project/cinema-timeline.tsx:158-166]().
*   **Collaboration**: Integrates `useYjs` for shared cursors and `useSegmentLocks` to prevent concurrent editing conflicts on the same segment [components/project/cinema-timeline.tsx:141-152]().

For technical details on the NLE logic, see [Cinema Timeline (NLE Interface)](#7.1).

**Sources:** [components/project/cinema-timeline.tsx:3-18](), [lib/timeline-tracks.ts:1-13]()

---

## 7.2 Director Console & Series Management {#7.2}

The `DirectorConsole` acts as the project's "mission control," managing the lifecycle of the 8-agent pipeline and the transition between production stages.

*   **Pipeline Orchestration**: Uses `derivePipelineStages` to determine the status (empty, ready, stale) of each production phase (Script → Assets → Storyboard → Final) [components/director-console.tsx:15-28]().
*   **Downstream Invalidation**: When an upstream stage (e.g., Script) is edited, the console identifies and marks downstream assets (e.g., Storyboard, Video) as "stale," prompting a rerun [components/director-console.tsx:138-153]().
*   **Series Management**: For multi-episode content, the system utilizes `series-repo.ts` to manage episode numbering and `SeriesAnchor` data for cross-episode visual consistency [lib/repos/series-repo.ts:138-143]().
*   **AI Splitting**: Supports splitting a high-level premise into multiple episodes using LLM-driven logic [app/api/series/split/route.ts:31-33]().

For details on series workflows and the pipeline dashboard, see [Director Console & Series Management](#7.2).

**Sources:** [components/director-console.tsx:4-7](), [lib/repos/series-repo.ts:1-4](), [app/api/series/split/route.ts:1-4]()

---

## 7.3 Shot Workshop & Quality Control {#7.3}

The `ShotWorkshopTab` provides a granular interface for per-shot optimization and quality assurance before final export.

*   **4K Re-rendering**: Allows users to upgrade specific "Master" shots to 4K resolution via Kling or other high-fidelity engines [components/project/shot-workshop-tab.tsx:61-70]().
*   **Candidate Grid**: Displays a "nine-palace grid" of candidate frames for a shot, allowing the director to select the best visual representation [components/project/shot-workshop-tab.tsx:22-25]().
*   **Vision Audit**: Integrates automated VLM (Vision Language Model) scoring to evaluate shot consistency against character DNA and style bibles [ROADMAP.md:116-125]().
*   **Decision Log**: Maintains a `DecisionLogPanel` to track AI-generated choices and manual interventions throughout the project's history [app/projects/[id]/page.tsx:34-34]().

For details on QC gates and 4K workflows, see [Shot Workshop, Vision Audit & Quality Control](#7.3).

**Sources:** [components/project/shot-workshop-tab.tsx:3-15](), [ROADMAP.md:116-120]()

---

## Project Structure Reference

| Component | File Path | Primary Responsibility |
| :--- | :--- | :--- |
| **Main Detail Page** | [app/projects/[id]/page.tsx]() | Orchestrates all project tabs and top-level state. |
| **Timeline UI** | [components/project/cinema-timeline.tsx]() | NLE interface with multi-track drag-and-drop. |
| **Director Console** | [components/director-console.tsx]() | Pipeline stage tracking and rerun management. |
| **Workshop Tab** | [components/project/shot-workshop-tab.tsx]() | Per-shot 4K rendering and candidate selection. |
| **Series Logic** | [lib/series.ts]() | Data structures for multi-episode series. |
| **Track Logic** | [lib/timeline-tracks.ts]() | Server-side derivation of BGM and Subtitle segments. |

**Sources:** [app/projects/[id]/page.tsx:50-56](), [components/project/cinema-timeline.tsx:3-18](), [lib/timeline-tracks.ts:1-13]()

---

