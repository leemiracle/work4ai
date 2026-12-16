<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 10 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- docs/v0.2.0-release-article.md
- drizzle/0004_add_last_frame_url.sql
- drizzle/meta/_journal.json
- images/lark-chat.png
- messages/en.json
- messages/ja.json
- messages/ko.json
- messages/zh.json
- [src/app/api/projects/[id]/generate/route.ts](src/app/api/projects/[id]/generate/route.ts)
- [src/app/api/projects/[id]/route.ts](src/app/api/projects/[id]/route.ts)
- [src/app/api/projects/[id]/shots/[shotId]/upload/route.ts](src/app/api/projects/[id]/shots/[shotId]/upload/route.ts)
- src/components/editor/script-editor.tsx
- src/components/editor/shot-card.tsx
- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/scene-frame-generate.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/ai/prompts/video-generate.ts
- src/lib/ai/providers/kling-video.ts
- src/lib/ai/providers/seedance.ts
- src/lib/ai/providers/veo.ts
- src/lib/ai/types.ts
- src/lib/db/schema.ts
- src/lib/pipeline/frame-generate.ts
- src/lib/pipeline/script-outline.ts
- src/lib/pipeline/shot-split.ts
- src/lib/pipeline/video-generate.ts
- src/lib/ref-image-utils.ts
- src/lib/shot-asset-utils.ts
- src/lib/staleness.ts
- src/stores/project-store.ts

</details>



This page provides technical definitions for domain-specific terms, jargon, and architectural concepts used within the AI Comic Builder codebase.

## Core Domain Entities

The following terms represent the primary data entities and their relationships within the system.

| Term | Definition | Code Reference |
|:---|:---|:---|
| **Project** | The top-level container for a creative work, owning global characters, prompts, and settings. | [src/lib/db/schema.ts:3-28]() |
| **Episode** | A subdivision of a project. Contains its own script, storyboard, and a subset of linked characters. | [src/lib/db/schema.ts:30-61]() |
| **Shot** | A single cinematic unit (5-15s). Contains scripts for motion, video generation, and dialogue. | [src/lib/db/schema.ts:179-211]() |
| **Asset** | A generated artifact (image or video) associated with a Shot. Managed via `shot_assets`. | [src/lib/db/schema.ts:143-177]() |
| **Character** | A visual entity with a description and reference images. Can be "Main" or "Guest". | [src/lib/db/schema.ts:63-81]() |

### Entity Relationship Mapping
This diagram bridges the Natural Language concepts to the specific TypeScript interfaces and Database tables.

**Entity Space Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Story/Series"]
        B["Chapter/Part"]
        C["Camera Cut"]
        D["Actor/Role"]
    end

    subgraph "Code Entity Space (schema.ts)"
        A1["projects table"]
        B1["episodes table"]
        C1["shots table"]
        D1["characters table"]
    end

    A -- "represented by" --> A1
    B -- "represented by" --> B1
    C -- "represented by" --> C1
    D -- "represented by" --> D1

    A1 -->|1:N| B1
    B1 -->|1:N| C1
    A1 -->|1:N| D1
    B1 -->|M:N via episode_characters| D1
```
Sources: [src/lib/db/schema.ts:3-91]()

---

## Generation Concepts

### Pipeline Modes
The system supports two distinct workflows for generating video from shots:

*   **Keyframe Mode**: Generates a `first_frame` and a `last_frame` for every shot. The video model then performs temporal interpolation between these two anchors.
    *   *Implementation:* `generationMode: 'keyframe'` in [src/lib/db/schema.ts:16]().
*   **Reference Mode**: Generates multiple `reference` assets (scene frames) that serve as visual anchors. The video model uses these as non-temporal style/content guides.
    *   *Implementation:* `generationMode: 'reference'` in [src/lib/db/schema.ts:45]().

### Prompt Slot System
Instead of monolithic strings, prompts are reassembled from "Slots".
*   **Slot**: A modular piece of a prompt (e.g., `art_style`, `physics_realism`) that can be individually edited by the user.
*   **Registry**: The `PROMPT_REGISTRY` contains the logic for building full system prompts from these slots.
*   **Resolver**: Logic that determines which slot content to use (Project-specific override > Global override > Default).

Sources: [src/lib/ai/prompts/registry.ts:16-56](), [src/app/api/projects/[id]/generate/route.ts:40-41]()

---

## Technical Jargon & Abbreviations

### Asset Versioning (Non-destructive)
The system never overwrites generated files. Instead, it uses a versioning pattern in the `shot_assets` table.
*   **`isActive`**: A boolean flag (1 or 0). Only one asset of a specific `type` and `sequenceInType` is active per shot.
*   **`assetVersion`**: An auto-incrementing integer. When a user "regenerates" a frame, a new row is inserted with `isActive=1`, and the previous row is set to `isActive=0`.

Sources: [src/lib/db/schema.ts:158-159](), [src/lib/shot-asset-utils.ts:58-60]()

### Multi-Stage Workflow
The "Pipeline" refers to the sequential execution of task handlers.

**Pipeline Execution Flow**
```mermaid
sequenceDiagram
    participant FE as Frontend (useProjectStore)
    participant API as /api/projects/[id]/generate
    participant TQ as Task Queue (SQLite)
    participant W as Task Worker (polling)
    participant PH as Pipeline Handlers

    FE->>API: POST { action: "shot-split" }
    API->>TQ: enqueueTask("shot-split", payload)
    API-->>FE: 202 Accepted
    W->>TQ: dequeueTask()
    W->>PH: handleShotSplit(task)
    PH->>PH: Call LLM (buildShotSplitSystem)
    PH->>TQ: updateTask(status: "completed")
```
Sources: [src/app/api/projects/[id]/generate/route.ts:34](), [src/lib/ai/prompts/shot-split.ts:1-57]()

### Script Parsing Terms
*   **Shot Splitting**: The process of using an LLM to turn a raw script into a structured JSON array of shots.
*   **Visual ID (Visual Hint)**: A short, high-weight string (e.g., "silver hair, gold eyes") injected into every image prompt to maintain character consistency.
*   **Staleness**: A state where a Shot's text has changed, but its generated Assets (frames/videos) haven't been updated to match.
    *   *Field:* `isStale` in [src/lib/db/schema.ts:200]().

---

## Component & Store Glossary

### Frontend State (Zustand)
*   **`useProjectStore`**: Manages the current project's metadata, shots, and assets. Includes critical helper functions like `getFirstFrameUrl` to navigate the `shot_assets` array.
    *   *Source:* [src/stores/project-store.ts:209-218]()
*   **`useModelStore`**: Stores user-configured API keys and provider selections (e.g., which model to use for "Video Generation").

### Key UI Components
*   **`ShotCard`**: The primary unit of the Storyboard. Displays asset history, prompt editors, and generation status.
    *   *Source:* [src/components/editor/shot-card.tsx:173-212]()
*   **`PromptEditor`**: A specialized interface for editing individual `PromptSlot` entries.

---

## Provider Abstractions

| Code Entity | Purpose |
|:---|:---|
| **`AIProvider`** | Interface for Text and Image generation (OpenAI, Gemini, Kling). |
| **`VideoProvider`** | Interface for Video generation (Seedance, Kling, Veo). |
| **`Agent`** | External workflow (Bailian, Dify, Coze) that can replace a standard LLM call for specific tasks like `character_extract`. |

Sources: [src/lib/ai/provider-factory.ts:48](), [src/app/api/projects/[id]/generate/route.ts:7-29]()