<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · extra page Outline & Narrative Structure · fetched 2026-11-12 -->

# Outline & Narrative Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- skills/story-long-scan/references/genre-trends.md
- skills/story-long-scan/references/publishing-guide.md
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/character-basics.md
- skills/story-long-write/references/emotional-arc-design.md
- skills/story-long-write/references/emotional-methods.md
- skills/story-long-write/references/genre-catalog.md
- skills/story-long-write/references/opening-design.md
- skills/story-long-write/references/outline-methods.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/plot-core-methods.md
- skills/story-long-write/references/plot-frameworks.md
- skills/story-long-write/references/plot-special-topics.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-long-write/references/reader-contract-and-progression.md
- skills/story-long-write/references/style-combat-face.md
- skills/story-review/references/plot-core-methods.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/references/agent-references/character-basics.md
- skills/story-setup/references/agent-references/genre-catalog.md
- skills/story-setup/references/agent-references/outline-methods.md
- skills/story-setup/references/agent-references/plot-core-methods.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-short-write/references/writing-workflow.md

</details>



This section provides a technical deep dive into the hierarchical outline system of `oh-story-claudecode`. The system enforces an "outline-first" model to ensure narrative consistency, emotional resonance, and structural integrity across long-form web novels and short stories.

## 1. Hierarchical Outline System

The codebase manages story structure through a multi-layered hierarchy, moving from high-level vision to granular scene blueprints. This ensures that every chapter serves the overarching narrative goals.

### 1.1. Structural Hierarchy
The system defines five distinct levels of structure:
1.  **大纲.md (Series Outline)**: A bird's-eye view of the entire book, defining phases, total volume, and core emotional curves [skills/story-long-write/references/artifact-protocols.md:20-20]().
2.  **卷纲 (Volume Outline)**: A detailed plan for a single volume (approx. 200k-300k words), containing "Story Unit Cards" and volume-specific reader contracts [skills/story-long-write/references/artifact-protocols.md:21-21]().
3.  **剧情单元 (Story Unit)**: The "First-Level Structure" (一级结构), typically 15k-30k words, representing a complete conflict cycle from inception to resolution [skills/story-long-write/references/artifact-protocols.md:25-25]().
4.  **细纲 (Detailed Chapter Outline)**: A chapter-level blueprint (blueprint, not just a list) defining specific plot points, character goals, and hooks [skills/story-long-write/references/artifact-protocols.md:22-22]().
5.  **情节点 (Plot Points)**: The smallest unit, defined within the chapter outline using a 5-column table including density and word count targets [skills/story-long-write/references/artifact-protocols.md:266-268]().

### 1.2. Data Flow: Outline to Code Entity Space

The following diagram bridges the natural language narrative concepts to the specific file entities and agent roles defined in the system.

**Narrative Hierarchy to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Concept_Series["Series Concept"]
        Concept_Volume["Volume Arc"]
        Concept_Unit["Conflict Cycle"]
        Concept_Chapter["Scene Blueprint"]
    end

    subgraph "Code Entity Space (Files & Agents)"
        File_Global["大纲/大纲.md"]
        File_Vol["大纲/卷纲_第X卷.md"]
        File_Detailed["大纲/细纲_第XXX章.md"]
        Agent_Arch["story-architect"]
        Agent_Writer["narrative-writer"]
    end

    Concept_Series -->|Defines| File_Global
    Concept_Volume -->|Hydrates| File_Vol
    Concept_Unit -->|Contained in| File_Vol
    Concept_Chapter -->|Implemented as| File_Detailed

    Agent_Arch -->|Generates| File_Global
    Agent_Arch -->|Refines| File_Vol
    File_Vol -->|Triggers| File_Detailed
    File_Detailed -->|Input for| Agent_Writer
```
**Sources:** [skills/story-long-write/references/artifact-protocols.md:5-22](), [skills/story-long-write/references/outline-structure-theory.md:128-138]()

---

## 2. The Five-Act Model & Narrative Frameworks

The system utilizes specialized narrative frameworks to ensure logical causality and emotional engagement.

### 2.1. The Five-Act (Five-Ring) Causality Chain
For "Face-Slapping" (爽文) and revenge-style narratives, the system mandates a **Five-Act Model** where causality must form a closed loop [skills/story-long-write/references/outline-structure-theory.md:87-97]():
*   **Act 1: Opening**: Seeds of cause are planted.
*   **Act 2: Development**: The seed grows into a cause for the next act.
*   **Act 3: Turning Point**: Qualitative change in conflict.
*   **Act 4: Action**: The sprint toward the climax.
*   **Act 5: Resolution**: Final收束 (closure).

### 2.2. Framework Selection Logic
The system selects frameworks based on the "Reader Contract" defined in `设定/题材定位.md` [skills/story-long-write/references/outline-structure-theory.md:99-103]():
| Model | Trigger Condition | Focus |
| :--- | :--- | :--- |
| **Three-Act** | World conflict > Protagonist drive | Survival, Disaster, Post-apocalyptic |
| **Four-Act** | External force pushing protagonist | Fate, "Crematorium" (追妻火葬场) |
| **Five-Act** | Protagonist active counter-attack | Power fantasy, Revenge, Web-novel standard |

**Sources:** [skills/story-long-write/references/outline-structure-theory.md:87-103](), [skills/story-long-write/references/artifact-protocols.md:120-125]()

---

## 3. Story Unit Cards & Rhythm Migration

The **Story Unit Card** (剧情单元卡) is the primary vehicle for pacing and rhythm control within a volume.

### 3.1. Reference Rhythm Migration
The system allows "migrating" the rhythm of a benchmark novel (对标书) into the current project without copying content [skills/story-long-write/references/outline-structure-theory.md:264-272]():
1.  **Selection**: Extract "Story Units" from the benchmark's `拆文库/`.
2.  **Mapping**: Identify key anchor points at 1/4, Midpoint, and 3/4 positions.
3.  **Substitution**: Keep the emotional chain and functional positions; replace all characters and settings with project-specific assets.
4.  **Correction**: Fix "weak handling" (e.g., overly slow pacing) in the benchmark during migration.

### 3.2. Emotional Engine Design
Each Story Unit must define an **Emotional Engine** (情绪引擎) [skills/story-long-write/references/artifact-protocols.md:211-211]():
*   **Core Emotional Proposition**: The specific feeling (e.g., "regret to relief").
*   **Carrier Object**: Character, relationship, or goal carrying the emotion.
*   **Gap/Trigger**: Why the emotion is currently unfulfilled and what sparks the change.
*   **Protagonist's Irreplaceable Action**: The specific moment where the protagonist ignites the emotional shift.

**Sources:** [skills/story-long-write/references/outline-structure-theory.md:264-280](), [skills/story-long-write/references/artifact-protocols.md:201-222]()

---

## 4. Opening Design: The "Golden Three Chapters"

The system enforces strict validation for the opening of a novel to ensure market viability (Golden Three Chapters/黄金三章) [skills/story-long-write/references/quality-checklist.md:73-82]().

### 4.1. The Three Foundations (三大基点)
An opening must establish three things within the first three chapters [skills/story-long-write/references/opening-design.md:77-83]():
1.  **Character Foundation**: Protagonist's core personality and immediate plight.
2.  **Entry Point Foundation**: The first conflict or opportunity (must be main-line related).
3.  **Cheat/Gold Finger Foundation**: The protagonist's unique advantage.

### 4.2. Opening Strategy Matrix
| Strategy | Implementation | Applicability |
| :--- | :--- | :--- |
| **Crisis Opening** | Start from life-or-death pressure | Systems, Xuanhuan, Urban |
| **Suspense Opening** | Hook curiosity with identity gaps | Mystery, Rebirth |
| **Advantage Opening** | Reveal hidden power in a scene | Overpowered Protagonist, Brain-hole |

**Sources:** [skills/story-long-write/references/opening-design.md:27-33](), [skills/story-long-write/references/opening-design.md:77-103]()

---

## 5. Technical Implementation: The Outline Guard

The `guard-outline-before-prose.sh` script and the `story-architect` agent work together to prevent "prose drift."

**Outline Enforcement Data Flow**
```mermaid
graph LR
    subgraph "Validation Layer"
        Script_Guard["guard-outline-before-prose.sh"]
        JSON_State["_tracking-state.json"]
    end

    subgraph "Decision Logic"
        Check_Contract["Reader Contract Check"]
        Check_Endgame["Endgame Reserve Check"]
    end

    subgraph "Output"
        Prose["narrative-writer prose"]
    end

    Script_Guard -->|Reads| JSON_State
    JSON_State -->|Feeds| Check_Contract
    JSON_State -->|Feeds| Check_Endgame
    Check_Contract -->|If Fail| Trigger_Rewrite["story-architect rewrite outline"]
    Check_Endgame -->|If Pass| Prose
```

### 5.1. Reader Contract & Endgame Reserves
The system tracks two critical constraints to prevent long-term narrative collapse:
1.  **Reader Contract (读者契约)**: Explicit promises made to the reader (e.g., "the protagonist will not lose their core asset") [skills/story-long-write/references/artifact-protocols.md:120-125]().
2.  **Endgame Reserves (终局储备)**: Once-per-book resources (ultimate truths, final enemies, max power level) that **must not** be used before their designated volume [skills/story-long-write/references/artifact-protocols.md:127-130]().

**Sources:** [skills/story-long-write/references/artifact-protocols.md:120-130](), [skills/story-long-write/references/quality-checklist.md:160-168](), [skills/story-long-write/references/outline-structure-theory.md:23-23]()

---

