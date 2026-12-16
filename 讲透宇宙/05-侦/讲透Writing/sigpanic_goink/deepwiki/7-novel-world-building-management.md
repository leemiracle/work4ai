<!-- source: DeepWiki mcp.deepwiki.com · repo sigpanic/goink · page 7 Novel & World-Building Management · fetched 2026-11-12 -->

# Novel & World-Building Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/novel.go
- app/timeline_view.go
- docs/rules/frontend-crud-patterns.md
- frontend/src/components/character/CharacterListView.tsx
- frontend/src/components/location/LocationListView.tsx
- frontend/src/components/reader/ReaderView.tsx
- frontend/src/components/storyarc/ArcListView.tsx
- frontend/src/components/timeline/TimelineView.tsx
- frontend/src/lib/wailsjs/go/app/App.d.ts
- frontend/src/lib/wailsjs/go/app/App.js
- frontend/src/lib/wailsjs/go/models.ts
- internal/mcp_tools/base.go
- internal/mcp_tools/character_tools.go
- internal/mcp_tools/location_tools.go
- internal/mcp_tools/novel_tools.go
- internal/mcp_tools/reader_perspective_tools.go
- internal/mcp_tools/rules.md
- internal/mcp_tools/storyarc_tools.go
- internal/mcp_tools/timeline_tools.go

</details>



This section provides a technical overview of Goink's structured memory system for novel entities. The system is designed to provide the AI Agent with a high-level, queryable representation of the story world, separate from the raw prose. It manages characters, locations, plot arcs, timelines, and reader knowledge to ensure narrative consistency across large-scale works.

## Entity Management Overview

The management system bridges the gap between the React frontend and the SQLite backend using a standardized CRUD pattern. Most entities follow a specific lifecycle: they are stored in the database via GORM, exposed to the AI via **Model Context Protocol (MCP)** tools, and rendered in the frontend using specialized graph or list views.

### Relationship Between Code Entities and System Concepts

The following diagram maps the logical world-building domains to their corresponding Go backend stores and MCP tool implementations.

```mermaid
graph TD
    subgraph "Natural Language Space (AI Context)"
        A["World Context"]
        B["Character Profiles"]
        C["Plot Trajectory"]
    end

    subgraph "Code Entity Space (Backend)"
        direction LR
        S1["character.Store"]
        S2["location.Store"]
        S3["storyarc.Store"]
        S4["timeline.Store"]
        S5["reader.Store"]
    end

    subgraph "Tool Layer (MCP)"
        T1["character_tools.go"]
        T2["location_tools.go"]
        T3["storyarc_tools.go"]
        T4["timeline_tools.go"]
    end

    A --> T2 & T4
    B --> T1
    C --> T3
    
    T1 --> S1
    T2 --> S2
    T3 --> S3
    T4 --> S4
    
    style S1 stroke-dasharray: 5 5
    style S2 stroke-dasharray: 5 5
    style S3 stroke-dasharray: 5 5
    style S4 stroke-dasharray: 5 5
```
Sources: [internal/mcp_tools/base.go:23-63](), [internal/mcp_tools/character_tools.go:1-50](), [internal/mcp_tools/location_tools.go:1-60]()

---

## 7.1 Characters & Locations
Characters and locations are the primary entities of the world-building system. 

*   **Characters**: Managed via `character.Character` models. The system supports directed relationship graphs and tracks attributes like personality and abilities [frontend/src/lib/wailsjs/go/models.ts:145-162]().
*   **Locations**: Managed via `location.Location` models. These support a hierarchical spatial graph (containment tree) and undirected adjacency edges to represent travel paths [internal/mcp_tools/location_tools.go:206-213]().

For implementation details on graph visualizations and append-only relationship tracking, see **[Characters & Locations](#7.1)**.

Sources: [frontend/src/components/character/CharacterListView.tsx:45-77](), [frontend/src/components/location/LocationListView.tsx:52-81]()

---

## 7.2 Story Arcs, Timeline & Reader Perspective
This domain handles the temporal and structural elements of the novel.

*   **Story Arcs**: Uses `storyarc.StoryArc` and `storyarc.ArcNode` to anchor plot points to specific target chapters [frontend/src/lib/wailsjs/go/models.ts:113-130]().
*   **Timeline**: Tracks `timeline.TimelineEntry` items, categorized as either `foreshadowing` or `user_directive` [internal/mcp_tools/timeline_tools.go:115-124](). It utilizes a "sliding window" rendering pattern in the UI to manage large chapter counts [frontend/src/components/timeline/TimelineView.tsx:155-194]().
*   **Reader Perspective**: Tracks what the reader knows versus the actual "truth" using `reader.ReaderPerspective` models, helping the AI manage suspense and misconceptions [frontend/src/components/reader/ReaderView.tsx:71-110]().

For details on the three-slot chapter plan and perspective tracking, see **[Story Arcs, Timeline & Reader Perspective](#7.2)**.

Sources: [internal/mcp_tools/timeline_tools.go:18-34](), [frontend/src/components/storyarc/ArcListView.tsx:101-138]()

---

## 7.3 Preferences, Novel Settings & Novel Lifecycle
This domain manages the metadata and configuration for the entire novel project.

*   **Novel Settings**: Project-specific configurations, including genre and description [app/novel.go:47-51]().
*   **Lifecycle**: Handled by the `app.App` layer, which manages the creation of the underlying Git repository for each novel [app/novel.go:54-78](), and performs cascading deletions when a novel is removed [app/novel.go:109-177]().
*   **Export**: A dedicated pipeline for converting the novel into distribution formats like EPUB or Markdown [app/novel.go:204-210]().

For details on token budget monitoring and the export pipeline, see **[Preferences, Novel Settings & Novel Lifecycle](#7.3)**.

Sources: [app/novel.go:1-26](), [frontend/src/lib/wailsjs/go/app/App.d.ts:95-97]()

---

## Data Interaction Flow

The following diagram illustrates how the system processes a request to update a world-building entity (e.g., a Character) from the UI through to the DB and Git.

```mermaid
sequenceDiagram
    participant UI as "CharacterListView.tsx"
    participant Wails as "Wails Bridge (Go)"
    participant Store as "character.Store"
    participant Git as "git.Service"
    participant DB as "SQLite (GORM)"

    UI->>Wails: UpdateCharacter(id, input)
    Wails->>Store: Update(ctx, id, data)
    Store->>DB: Transaction Start
    DB->>DB: Update character record
    Store->>Git: Stage changes (goink.md)
    Git->>Git: Commit "update character: [Name]"
    Store->>DB: Transaction Commit
    Wails-->>UI: Success Response
    UI->>UI: Invalidate "character" query
```
Sources: [frontend/src/components/character/CharacterListView.tsx:121-138](), [app/novel.go:123-160](), [internal/mcp_tools/base.go:50-63]()

---

