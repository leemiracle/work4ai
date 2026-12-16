<!-- source: DeepWiki mcp.deepwiki.com · repo 981029l/webnovel-writer · page 6 Genre & Template Library · fetched 2026-11-12 -->

# Genre & Template Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude/genres/dark/dark-plot-patterns.md
- .claude/genres/dark/power-struggle.md
- .claude/genres/dark/survival-cost.md
- .claude/skills/webnovel-init/SKILL.md
- .claude/skills/webnovel-init/references/genre-tropes.md

</details>



The **Genre & Template Library** is a multi-layered knowledge system that provides the "creative physics" for the Webnovel Writer. It ensures that generated content adheres to the specific tropes, power systems, and pacing expectations of various webnovel sub-genres. This system is divided into static reference guides (used for RAG and agent reasoning) and initialization templates (used to scaffold new projects).

## System Architecture

The library operates at three distinct levels of the writing process:

1.  **Initialization (.claude/templates/genres/)**: High-level structural templates used by `/webnovel-init` to generate the starting `state.json` and initial setting files [ .claude/skills/webnovel-init/SKILL.md:77-94]().
2.  **Reference (.claude/genres/)**: Deep domain knowledge regarding specific mechanics like "Survival Costs" in Dark fiction or "Cultivation Levels" in Xuanhuan [ .claude/genres/dark/survival-cost.md:1-3]().
3.  **Prompting (genre_catalog.py)**: The bridge between these files and the LLM, injecting specific "Writer Prompts" based on the selected genre and substyle.

### Genre Knowledge Flow

The following diagram illustrates how genre data flows from static files into the active writing state.

**Diagram: Genre Data Injection Pipeline**
```mermaid
graph TD
    subgraph "Template Space (.claude/templates/)"
        T1["genres/修仙.md"]
        T2["genres/狗血言情.md"]
        T3["golden-finger-templates.md"]
    end

    subgraph "Reference Space (.claude/genres/)"
        R1["dark/survival-cost.md"]
        R2["dark/dark-plot-patterns.md"]
        R3["xuanhuan/power-systems.md"]
    end

    subgraph "Logic & Execution"
        INIT["/webnovel-init (SKILL.md)"]
        WRITE["/webnovel-write (Pipeline)"]
        CATALOG["genre_catalog.py"]
    end

    subgraph "Project Instance"
        STATE["state.json"]
        SETTING["设定集/*.md"]
    end

    T1 & T2 & T3 --> INIT
    INIT --> STATE
    INIT --> SETTING
    
    R1 & R2 & R3 --> WRITE
    CATALOG --> WRITE
```
Sources: [ .claude/skills/webnovel-init/SKILL.md:13-25](), [ .claude/skills/webnovel-init/SKILL.md:77-98]()

---

## Genre Initialization Templates

When a user runs `/webnovel-init`, the system prompts for a genre. Depending on the choice, the `webnovel-init` skill executes a `cat` command on the corresponding template file to populate the agent's context before generating the project structure [ .claude/skills/webnovel-init/SKILL.md:77-94]().

| Genre | Template Path | Key Focus |
| :--- | :--- | :--- |
| **Xuanhuan (修仙)** | `templates/genres/修仙.md` | Cultivation ranks, sect hierarchy, spirit roots. |
| **System (系统流)** | `templates/genres/系统流.md` | Interface mechanics, quest rewards, shop systems. |
| **Urban (都市异能)** | `templates/genres/都市异能.md` | Hidden societies, modern power scaling, wealth tropes. |
| **Dog-Blood (狗血言情)** | `templates/genres/狗血言情.md` | Emotional tension, "crematorium" arcs, misunderstandings. |
| **Dark (黑暗题材)** | `templates/genres/黑暗题材.md` | Survival costs, ruthless protagonists, power struggles. |

Sources: [ .claude/skills/webnovel-init/SKILL.md:77-94](), [ .claude/skills/webnovel-init/references/genre-tropes.md:12-46]()

---

## Reference Library & "Cool-Point" Patterns

Beyond initialization, the library contains deep-dive reference files used during the planning and writing phases. These files define the "Logic of the Genre."

### Example: Dark Genre Logic
In the `dark` genre family, the system enforces a "Survival Cost" mechanic where every gain requires a proportional loss [ .claude/genres/dark/survival-cost.md:3-7](). This is categorized into three levels:
*   **Resource Cost**: Material wealth or equipment [ .claude/genres/dark/survival-cost.md:9-18]().
*   **Relationship Cost**: Sacrificing allies or trust [ .claude/genres/dark/survival-cost.md:27-35]().
*   **Self Cost**: Permanent injury, lifespan reduction, or moral erosion [ .claude/genres/dark/survival-cost.md:37-45]().

### Genre-Specific Plot Patterns
The library provides templates for common narrative arcs to ensure the AI doesn't drift into generic storytelling. For example, the `dark-plot-patterns.md` file defines the "Abandoned Pawn Awakening" (弃子觉醒) and "Chess Piece Backlash" (棋子反噬) templates [ .claude/genres/dark/dark-plot-patterns.md:9-13](), [ .claude/genres/dark/dark-plot-patterns.md:75-78]().

**Diagram: Genre Reference to Code Association**
```mermaid
graph LR
    subgraph "Natural Language Guides"
        G1["survival-cost.md"]
        G2["dark-plot-patterns.md"]
        G3["power-struggle.md"]
    end

    subgraph "Code Entities"
        P1["webnovel-plan skill"]
        P2["ContextPackBuilder"]
        P3["Quality Checker Agents"]
    end

    G1 -->|Constraints| P3
    G2 -->|Sequence Templates| P1
    G3 -->|Relationship Logic| P2
```
Sources: [ .claude/genres/dark/survival-cost.md:1-3](), [ .claude/genres/dark/dark-plot-patterns.md:1-3](), [ .claude/genres/dark/power-struggle.md:1-3]()

---

## Genre Families

The system categorizes genres into three primary families, each documented in detail on its own child page:

### [Xuanhuan / Cultivation Genres](#6.1)
Focuses on internal energy systems, world-building through "Realms" (境界), and the progression from a mortal to a god. Includes substyles like "Invincible Flow" (无敌流) and "Mortal Flow" (凡人流).
*   **Key Files**: `xuanhuan/power-systems.md`, `templates/genres/修仙.md`.

### [Modern & Realistic Genres](#6.2)
Focuses on urban fantasy, workplace drama, and high-emotion romance (Dog-Blood). These genres prioritize social hierarchy and interpersonal tension over raw physical power.
*   **Key Files**: `templates/genres/都市异能.md`, `templates/genres/狗血言情.md`, `genre-tropes.md`.

### [Specialty Genres: Dark, Rules-Mystery & Period Drama](#6.3)
Focuses on niche mechanics:
*   **Dark**: High-stakes power struggles and moral ambiguity [ .claude/genres/dark/power-struggle.md:7-13]().
*   **Rules-Mystery**: Logic-based horror following strict environmental "rules."
*   **Period Drama**: Court intrigue and historical power dynamics.
*   **Key Files**: `.claude/genres/dark/*`, `templates/genres/规则怪谈.md`.

Sources: [ .claude/skills/webnovel-init/SKILL.md:81-93](), [ .claude/skills/webnovel-init/references/genre-tropes.md:47-114]()

---

