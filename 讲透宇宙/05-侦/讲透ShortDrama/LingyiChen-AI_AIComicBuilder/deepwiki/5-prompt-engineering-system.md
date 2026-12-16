<!-- source: DeepWiki mcp.deepwiki.com · repo LingyiChen-AI/AIComicBuilder · page 5 Prompt Engineering System · fetched 2026-11-12 -->

# Prompt Engineering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/lib/ai/prompts/ref-image-prompts.ts
- src/lib/ai/prompts/registry.ts
- src/lib/ai/prompts/resolver.ts
- src/lib/ai/prompts/shot-split.ts
- src/lib/pipeline/shot-split.ts

</details>



The AI Comic Builder employs a modular, slot-based prompt architecture designed to decouple the complex logic of AI instructions from the execution code. This system allows for granular customization of instructions—ranging from high-level storytelling principles to low-level physical constraints for video generation—without requiring code changes.

### System Overview

The system is built around a centralized registry that defines the structure of prompts used across the entire pipeline. Prompts are not treated as static strings but as dynamic assemblies of "Slots" that can be overridden at different scopes (Global or Project-level).

**Prompt Generation Flow**
1.  **Request**: A pipeline handler (e.g., `handleShotSplit`) requests a prompt by its key.
2.  **Resolution**: The `resolvePrompt` function checks the database for overrides.
3.  **Prioritization**: The system follows a priority chain: `Project-level Override` > `Global Override` > `Code Default`.
4.  **Assembly**: The `buildFullPrompt` function concatenates the resolved slots into a final system string.

### Core Architecture

The architecture bridges the gap between natural language instructions and the technical requirements of the generation pipeline.

**Prompt System Entity Mapping**

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Role Definitions"]
        B["Output Formats (JSON/Markdown)"]
        C["Visual Style Guidelines"]
    end

    subgraph "Code Entity Space"
        D["PROMPT_REGISTRY"]
        E["PromptDefinition Interface"]
        F["resolvePrompt()"]
        G["buildFullPrompt()"]
        H["promptTemplates Table"]
    end

    A --> D
    B --> D
    C --> D
    
    D --> E
    E --> G
    F --> H
    H --> G
    G --> I["Final System Prompt String"]
    
    style D stroke-width:2px
    style F stroke-width:2px
```
**Sources:** [src/lib/ai/prompts/registry.ts:16-56](), [src/lib/ai/prompts/resolver.ts:15-50]()

### The PROMPT_REGISTRY

The `PROMPT_REGISTRY` serves as the single source of truth for all 15+ prompt types used in the application. Each entry is a `PromptDefinition` that categorizes the prompt and defines its constituent slots.

| Category | Prompt Key | Purpose |
| :--- | :--- | :--- |
| **Script** | `script_generate` | Converts creative ideas into structured screenplays. |
| **Character** | `character_extract` | Parses characters, appearances, and traits from scripts. |
| **Shot** | `shot_split` | Decomposes scripts into time-stamped, JSON-formatted shot lists. |
| **Frame** | `keyframe_prompts` | Generates detailed visual descriptions for start/end frames. |
| **Video** | `video_generate` | Instructs video models on motion, speed, and temporal consistency. |

**Sources:** [src/lib/ai/prompts/registry.ts:29-56](), [src/lib/ai/prompts/registry.ts:90-235]()

### Slot-Based Modular Prompts

Instead of monolithic blocks of text, prompts are broken into `PromptSlot` objects. This allows the UI to present specific sections (like "Language Rules" or "Output Format") to the user for editing while potentially locking others to prevent breaking the pipeline.

**Slot Structure**
- **Editable**: Boolean flag determining if the slot appears in the Customization UI.
- **Default Content**: The fallback string defined in the codebase.
- **Reassembly**: The `buildFullPrompt` method in the registry defines how these slots are stitched together (e.g., adding specific separators or dynamic parameters like `maxDuration`).

**Sources:** [src/lib/ai/prompts/registry.ts:16-27](), [src/lib/ai/prompts/shot-split.ts:1-17]()

### Prompt Resolution Logic

The `resolver.ts` handles the complexity of merging user customizations with system defaults. It supports two modes:
1.  **Slot Mode**: Individual parts of a prompt are replaced by user versions.
2.  **Advanced Mode**: The entire system prompt is replaced by a single user-provided string (identified by a `null` `slotKey` in the database).

**Resolution Sequence Diagram**

```mermaid
sequenceDiagram
    participant P as Pipeline (e.g., handleShotSplit)
    participant R as resolver.ts
    participant DB as SQLite (promptTemplates)
    participant REG as registry.ts

    P->>R: resolvePrompt("shot_split", {projectId, userId})
    R->>DB: Query full-prompt overrides (slotKey IS NULL)
    alt Project-level Full Override exists
        DB-->>R: Return project-scoped content
    else Global Full Override exists
        DB-->>R: Return global-scoped content
    else No Full Override
        R->>REG: getDefaultSlotContents("shot_split")
        REG-->>R: Default Slot Map
        loop For each Slot
            R->>DB: Query project-level slot override
            R->>DB: Query global-level slot override
        end
        R->>REG: buildFullPrompt(mergedSlotContents)
        REG-->>R: Final Prompt String
    end
    R-->>P: Return Final Prompt
```
**Sources:** [src/lib/ai/prompts/resolver.ts:15-86](), [src/lib/pipeline/shot-split.ts:68-71]()

### Child Pages

For detailed implementation details, registry entries, and UI documentation, refer to the following sub-pages:

*   **[Prompt Registry & Slots](#5.1)**: Deep dive into the `PROMPT_REGISTRY`, individual `PromptSlot` definitions for all 15 keys, and the technical implementation of `buildFullPrompt`.
*   **[Prompt Template Customization UI](#5.2)**: Documentation of the `PromptEditor`, the transition between Slot Mode and Advanced Mode, and the Preset system for saving/restoring prompt configurations.

**Sources:** [src/lib/ai/prompts/registry.ts:1-235](), [src/lib/ai/prompts/resolver.ts:1-135]()

---

