<!-- source: DeepWiki mcp.deepwiki.com · repo rowboatlabs/rowboat · page 4 Knowledge Graph and Sync · fetched 2026-11-19 -->

# Knowledge Graph and Sync

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/x/packages/core/src/knowledge/README.md](apps/x/packages/core/src/knowledge/README.md)
- [apps/x/packages/core/src/knowledge/agent_notes_agent.ts](apps/x/packages/core/src/knowledge/agent_notes_agent.ts)
- [apps/x/packages/core/src/knowledge/build_graph.ts](apps/x/packages/core/src/knowledge/build_graph.ts)
- [apps/x/packages/core/src/knowledge/classify_thread.ts](apps/x/packages/core/src/knowledge/classify_thread.ts)
- [apps/x/packages/core/src/knowledge/graph_state.ts](apps/x/packages/core/src/knowledge/graph_state.ts)
- [apps/x/packages/core/src/knowledge/note_creation.ts](apps/x/packages/core/src/knowledge/note_creation.ts)
- [apps/x/packages/core/src/knowledge/note_curation.ts](apps/x/packages/core/src/knowledge/note_curation.ts)
- [apps/x/packages/core/src/knowledge/note_system.ts](apps/x/packages/core/src/knowledge/note_system.ts)
- [apps/x/packages/core/src/knowledge/note_tagging_agent.ts](apps/x/packages/core/src/knowledge/note_tagging_agent.ts)
- [apps/x/packages/core/src/knowledge/run_pipeline.ts](apps/x/packages/core/src/knowledge/run_pipeline.ts)
- [apps/x/packages/core/src/knowledge/tag_system.ts](apps/x/packages/core/src/knowledge/tag_system.ts)

</details>



This section provides an overview of Rowboat's knowledge subsystem, which is responsible for ingesting information from external sources, transforming it into local Markdown files, constructing a knowledge graph, and curating the notes.

---

## Purpose and Scope

The Knowledge Graph is the core data structure in the Rowboat X Desktop Application that organizes information from various sources (emails, meetings, notes) into structured, interconnected Markdown files. It uses a local-first approach, storing data in the user's home directory, and employs AI agents to automate entity extraction and relationship mapping.

---

## Directory Structure

The knowledge graph is stored in the `WorkDir` (defined in the system configuration), organized by entity type.

```
~/.rowboat/
├── knowledge/
│   ├── People/           # Individuals (contacts, colleagues)
│   ├── Organizations/    # Companies and teams
│   ├── Projects/         # Initiatives and workstreams
│   ├── Topics/           # Subject matter and concepts
│   ├── Meetings/         # Transcripts from Fireflies/Granola/Rowboat
│   ├── Voice Memos/      # Transcribed recordings from the UI
│   └── Agent Notes/      # AI-generated summaries and instructions
├── gmail_sync/           # Raw synced emails (Markdown)
├── calendar_sync/        # Synced calendar events (JSON)
├── config/
│   ├── tags.json         # Tag definitions and note effects
│   ├── notes.json        # Note templates and extraction guides
│   └── note_creation.json # Strictness configuration
└── knowledge_graph_state.json # Processing state
```

**Sources:** [apps/x/packages/core/src/knowledge/build_graph.ts:30-48](), [apps/x/packages/core/src/knowledge/classify_thread.ts:22-23](), [apps/x/packages/core/src/knowledge/note_system.ts:179-182](), [apps/x/packages/core/src/knowledge/README.md:48-60]()

---

## Knowledge Graph Architecture

### Data Flow Pipeline

The system bridges "Natural Language Space" (raw emails/transcripts) to "Code Entity Space" (structured Markdown files) using a sequence of specialized agents and background services.

```mermaid
flowchart TB
    subgraph "Natural Language Space (Sources)"
        Gmail["Gmail Sync Files<br/>(gmail_sync/*.md)"]
        Calendar["Google Calendar Sync<br/>(calendar_sync/*.json)"]
        Meetings["Fireflies / Granola / Rowboat<br/>(meetings_sync/*.md)"]
        Voice["Voice Memos<br/>(knowledge/Voice Memos/*.md)"]
        Slack["Slack Sync<br/>(slack_sync/*.md)"]
    end
    
    subgraph "Processing Logic (Code Entities)"
        Classifier["classify_thread.ts<br/>(Inbox Classification)"]
        Builder["build_graph.ts<br/>(Main Orchestrator)"]
        Creator["note_creation.ts<br/>(Extraction Agent)"]
        Tagger["note_tagging_agent.ts<br/>(Tagging Agent)"]
        Curation["note_curation.ts<br/>(Gardener Agent)"]
        AgentNotes["agent_notes_agent.ts<br/>(User Profile Agent)"]
    end
    
    subgraph "Knowledge Graph (Markdown Entities)"
        People["knowledge/People/*.md"]
        Orgs["knowledge/Organizations/*.md"]
        Projects["knowledge/Projects/*.md"]
        Topics["knowledge/Topics/*.md"]
        MeetingsNotes["knowledge/Meetings/*.md"]
        VoiceMemosNotes["knowledge/Voice Memos/*.md"]
        AgentNotesFiles["knowledge/Agent Notes/*.md"]
    end

    Gmail --> Classifier
    Classifier -- "Stamps 'knowledge: extract' in frontmatter" --> Builder
    Calendar --> Builder
    Meetings --> Builder
    Voice --> Builder
    Slack --> Builder
    
    Builder -- "Calls NOTE_CREATION_AGENT" --> Creator
    Creator -- "file-writeText / file-editText" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes
    
    People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes --> Tagger
    Tagger -- "Adds YAML frontmatter tags" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes

    People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes --> Curation
    Curation -- "Consolidates & rewrites notes" --> People & Orgs & Projects & Topics & MeetingsNotes & VoiceMemosNotes

    Builder -- "Processes user-sent emails, copilot convos" --> AgentNotes
    AgentNotes -- "Updates user.md, preferences.md, style/email.md" --> AgentNotesFiles
```

**Sources:** [apps/x/packages/core/src/knowledge/build_graph.ts:25-37](), [apps/x/packages/core/src/knowledge/classify_thread.ts:117-125](), [apps/x/packages/core/src/knowledge/note_creation.ts:57-72](), [apps/x/packages/core/src/knowledge/note_curation.ts:14-14](), [apps/x/packages/core/src/knowledge/README.md:13-15](), [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:16-28](), [apps/x/packages/core/src/knowledge/agent_notes_agent.ts:20-31]()

---

## Sync Services

Rowboat integrates with various external services to ingest data, which then feeds into the knowledge graph. These services run in background loops, handling polling, rate limits, and data transformation into local Markdown files.

For details, see [Sync Services](#4.1).

---

## Graph Building and Notes

The core of the knowledge subsystem involves building and maintaining the graph. This includes the `build_graph` orchestrator, the `note_creation` agent for initial extraction, the `note_tagging_agent` for adding structured metadata, and the `note_curation` agent for ongoing maintenance.

### Entity Types and Templates

Rowboat uses a schema-on-write approach. Each entity type has a specific folder and is processed according to definitions provided to the agents. Templates are managed via `note_system.ts` and seeded into `config/notes.json`.

| Entity Type | Folder | Key Metadata Fields |
| :--- | :--- | :--- |
| **People** | `People/` | Role, Organization, Email, Aliases, First Met |
| **Organizations** | `Organizations/` | Type, Industry, Relationship, Domain |
| **Projects** | `Projects/` | Type, Status, Started, Decisions |
| **Topics** | `Topics/` | Keywords, Aliases, Log |
| **Meetings** | `Meetings/` | Date, Attendees, Source (Fireflies/Granola/Rowboat) |

**Sources:** [apps/x/packages/core/src/knowledge/note_system.ts:14-175](), [apps/x/packages/core/src/knowledge/build_graph.ts:30-48]()

### Graph Building Process

The `build_graph.ts` orchestrator runs a background loop (every 15 seconds) to process new content. [apps/x/packages/core/src/knowledge/build_graph.ts:40-40]()

#### 1. Change Detection
The system uses a hybrid **mtime + hash** approach to minimize AI token usage. It first compares the file modification time; if changed, it computes a content hash to confirm an actual change occurred before processing.
**Sources:** [apps/x/packages/core/src/knowledge/README.md:33-44](), [apps/x/packages/core/src/knowledge/graph_state.ts:67-86]()

#### 2. Inbox Classification
Emails are pre-processed by `classify_thread.ts`. This agent assigns an `importance` level and a `knowledge` verdict (`extract` or `skip`).
*   **Admission Logic:** `emailAdmission` checks for the `knowledge: extract` verdict in the file frontmatter. If missing, it waits for the classifier to finish. [apps/x/packages/core/src/knowledge/build_graph.ts:107-115]()
*   **Noise Filtering:** `hasNoiseLabels` identifies tags with `type: 'noise'` (e.g., cold outreach) to skip extraction. [apps/x/packages/core/src/knowledge/build_graph.ts:60-94](), [apps/x/packages/core/src/knowledge/tag_system.ts:38-38]()

#### 3. Note Creation Rules
The `note_creation` agent follows strict non-negotiable rules to maintain graph integrity:
*   **Owner Exclusion:** The owner never gets a `People` note; they are referred to as "I/me". [apps/x/packages/core/src/knowledge/note_creation.ts:44-45]()
*   **Email Reply Gate:** A new `People` or `Organization` note from an email requires the user to have replied at least once in the thread. [apps/x/packages/core/src/knowledge/note_creation.ts:47-47]()
*   **Batch Isolation:** Relationships are only created if evidenced within a single source file to prevent "hallucinated" connections from batch processing. [apps/x/packages/core/src/knowledge/note_creation.ts:74-83]()

#### 4. Note Tagging
The `note_tagging_agent.ts` processes knowledge notes to add YAML frontmatter with categorized tags and info attributes. This helps in organizing and querying the knowledge graph.
**Sources:** [apps/x/packages/core/src/knowledge/note_tagging_agent.ts:16-28]()

#### 5. Knowledge Curation ("The Gardener")
To prevent note rot, `note_curation.ts` performs a daily pass on heavily updated notes.
*   **Threshold:** Notes with $\ge 8$ activity entries qualify for curation. [apps/x/packages/core/src/knowledge/README.md:13-15]()
*   **Logic:** It collapses old activity into monthly summaries, promotes recurring patterns to "Key facts", and retires stale "Open items". [apps/x/packages/core/src/knowledge/note_curation.ts:63-85]()

#### 6. Agent Notes
The `agent_notes_agent.ts` maintains notes about the user in `knowledge/Agent Notes/`, including `user.md` (identity and context facts), `preferences.md` (general preferences), and `style/email.md` (email writing style patterns).
**Sources:** [apps/x/packages/core/src/knowledge/agent_notes_agent.ts:20-31]()

For details, see [Graph Building and Notes](#4.2).

---

## Meetings and Transcription

Rowboat includes functionality for detecting, transcribing, and summarizing meetings. This involves monitoring microphone activity, providing real-time notifications, and generating live notes.

For details, see [Meetings and Transcription](#4.3).

---

## Implementation Details

### State Management
State is persisted in `knowledge_graph_state.json` via the `GraphState` interface, tracking `mtime`, `hash`, and `lastProcessed` timestamps for every file.
**Sources:** [apps/x/packages/core/src/knowledge/graph_state.ts:14-15](), [apps/x/packages/core/src/knowledge/README.md:48-60]()

### Pipeline Runner
The `run_pipeline.ts` script provides a standalone CLI for executing the graph building and note tagging steps, useful for testing and debugging.
**Sources:** [apps/x/packages/core/src/knowledge/run_pipeline.ts:1-21]()

### Workspace Operations
The graph builder interacts with the filesystem through `workspace.ts`, which provides safe path resolution (preventing traversal) and standardized `readFile`/`writeFile` operations.
**Sources:** [apps/x/packages/core/src/workspace/workspace.ts:38-49](), [apps/x/packages/core/src/workspace/workspace.ts:192-210]()

---

## Navigation and Search

The UI provides three primary modes for interacting with the graph:

1.  **Graph View:** A force-directed SVG visualization (`graph-view.tsx`) using repulsion and spring forces to cluster related entities.
2.  **Bases View:** A tabular interface (`bases-view.tsx`) for searching and filtering notes based on frontmatter metadata (e.g., `status`, `industry`).
3.  **Files View:** A hierarchical tree view (`knowledge-view.tsx`) for direct file management.

```mermaid
sequenceDiagram
    participant UI as GraphView (renderer)
    participant Sim as Simulation Logic
    participant IPC as Workspace IPC
    participant Core as @x/core
    
    UI->>IPC: "workspace:readdir" (knowledge/)
    IPC->>Core: "fs.readdirSync" (knowledge/)
    Core-->>IPC: DirEntry[] with stats
    IPC-->>UI: DirEntry[] with stats
    UI->>Sim: Initialize NodePosition (SIMULATION_STEPS=240)
    loop Physics Loop
        Sim->>Sim: Apply REPULSION (5800) & SPRING_STRENGTH (0.0038)
    end
    Sim-->>UI: Final x/y positions
    UI->>UI: Render SVG Nodes & Edges
```

**Sources:** [apps/x/apps/renderer/src/components/graph-view.tsx:36-42](), [apps/x/apps/renderer/src/components/knowledge-view.tsx:49-55](), [apps/x/apps/renderer/src/components/bases-view.tsx:53-59](), [apps/x/packages/core/src/workspace/workspace.ts:126-132]()

---

