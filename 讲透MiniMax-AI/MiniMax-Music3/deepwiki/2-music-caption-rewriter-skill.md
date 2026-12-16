<!-- source: DeepWiki mcp.deepwiki.com · repo MiniMax-AI/MiniMax-Music3 · page 2 music-caption-rewriter Skill · fetched 2026-12-14 -->

# music-caption-rewriter Skill

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/README.md](skills/README.md)
- [skills/music-caption-rewriter/README.md](skills/music-caption-rewriter/README.md)
- [skills/music-caption-rewriter/SKILL.md](skills/music-caption-rewriter/SKILL.md)
- [skills/music-caption-rewriter/agents/openai.yaml](skills/music-caption-rewriter/agents/openai.yaml)

</details>



The `music-caption-rewriter` is a technical agent skill designed to transform natural-language musical descriptions and tagged lyrics into high-precision **Music 3.0 Structured Captions**. These captions serve as the `instructions` field for the MiniMax Music 3 REST API, enabling granular control over genre, vocal delivery, and section-by-section arrangement [skills/README.md:9-62]().

The skill is built on a "progressive disclosure" architecture, using a static, text-only library of 1,000 templates to synthesize original prompts without the need for external databases or embeddings [skills/music-caption-rewriter/SKILL.md:6-10]().

### Conceptual Architecture
The following diagram illustrates how the skill bridges the gap between a user's abstract musical intent and the structured technical input required by the Music 3.0 model.

**Intent to Structure Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User Input)"
        A["User Prompt (Caption)"]
        B["Tagged Lyrics [Verse/Chorus]"]
        C["Constraints (e.g., 'no drums')"]
    end

    subgraph "Agent Entity Space (music-caption-rewriter)"
        D["Music Brief Builder"]
        E["Constraint Resolver"]
        F["Genre Router"]
        G["Reference Selector"]
        H["Timeline Planner"]
    end

    subgraph "Code Entity Space (Static Library)"
        I["references/genre-router.md"]
        J["references/index-*.md"]
        K["templates/*.txt"]
    end

    A & B & C --> D
    D --> E
    E --> F
    F --> I
    I --> J
    J --> G
    G --> K
    K --> H
    H --> L["Music 3.0 Structured Caption"]
```
Sources: [skills/music-caption-rewriter/SKILL.md:22-33](), [skills/README.md:64-75]()

---

### Core Components

#### 1. Input Processing & Music Brief
The skill accepts three primary inputs: a required natural-language `Caption`, optional `Lyrics` with bracketed section tags (e.g., `[Chorus]`), and optional `Constraints` [skills/README.md:40-47](). The agent constructs an internal **Music Brief** that classifies data points as `explicit`, `tagged`, `inferred`, or `unspecified` to ensure high-fidelity synthesis [skills/music-caption-rewriter/SKILL.md:37-54]().

#### 2. The Reference Library
The skill relies on a three-tier hierarchy of Markdown and text files:
*   **Genre Router**: Maps user cues to one of 18 style families [skills/README.md:72]().
*   **Family Indexes**: Contains compact "style cards" for quick comparison [skills/README.md:73]().
*   **Template Library**: 1,000 full-length caption templates used as stylistic references [skills/README.md:74]().

For details on the library structure and routing logic, see [Genre Reference Library](#3).

#### 3. Processing Pipeline
The agent follows a strict execution order:
1.  **Routing**: Identifies the primary style family via `genre-router.md`.
2.  **Selection**: Picks up to three templates to serve as `Foundation`, `Modifier`, and `Arrangement` references [skills/music-caption-rewriter/SKILL.md:98-103]().
3.  **Synthesis**: Generates a new caption, prioritizing explicit user constraints over reference defaults [skills/music-caption-rewriter/SKILL.md:55-70]().

For details, see [Skill Workflow & Processing Pipeline](#2.1).

---

### System Integration
The skill is designed for use within AI coding agents like Claude Code, Cursor, or Codex. It uses the `agents/openai.yaml` metadata file to define its identity and default behavior [skills/music-caption-rewriter/agents/openai.yaml:1-4]().

**Skill Invocation & Data Flow**
```mermaid
graph LR
    subgraph "Agent Environment"
        CLI["npx skills CLI"]
        SKILL["$music-caption-rewriter"]
        CONF["agents/openai.yaml"]
    end

    subgraph "External API"
        API["/v1/audio/speech"]
    end

    CLI -- "installs to" --> SKILL
    SKILL -- "produces 'instructions'" --> API
    B["User Lyrics"] -- "passed to 'input'" --> API
```
Sources: [skills/README.md:13-21](), [skills/README.md:62](), [skills/music-caption-rewriter/agents/openai.yaml:1-5]()

---

### Output Specification
The final output is a **Music 3.0 Structured Caption** containing exactly three sections:
*   **Global Metadata**: Genre, tempo, and production profile.
*   **Vocal Details**: Timbre, delivery, and harmony configuration.
*   **Arrangement**: A section-by-section timeline of instrument lifecycles.

For details, see [Output Format: Music 3.0 Structured Caption](#2.2).

### Installation & Usage
The skill can be installed via the `skills` CLI or manually by copying the `music-caption-rewriter` folder into the agent's local skills directory [skills/README.md:11-39]().

For details, see [Agent Integration & Installation](#2.3).

---
**Sources:**
*   [skills/README.md:1-96]()
*   [skills/music-caption-rewriter/README.md:1-96]()
*   [skills/music-caption-rewriter/SKILL.md:1-148]()
*   [skills/music-caption-rewriter/agents/openai.yaml:1-5]()

---

