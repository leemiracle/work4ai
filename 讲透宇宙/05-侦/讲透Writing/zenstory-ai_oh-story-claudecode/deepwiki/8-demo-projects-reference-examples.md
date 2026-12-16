<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 8 Demo Projects & Reference Examples · fetched 2026-11-12 -->

# Demo Projects & Reference Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- skills/story-long-write/references/genre-writing-formulas.md
- skills/story-short-analyze/references/genre-writing-formulas.md
- skills/story-short-scan/references/real-market-data.md
- skills/story-short-write/references/genre-writing-formulas.md

</details>



This page documents the reference materials and demonstration projects provided within the `oh-story-claudecode` repository. These assets serve as the "gold standard" for system behavior, providing concrete examples of the file-based state management, narrative structures, and market-aligned writing formulas that the agents are trained to produce.

## 1. Genre Writing Formulas ( Playbooks )

The core of the system's creative intelligence lies in its structured writing formulas. These formulas bridge the gap between abstract user intent (e.g., "write a revenge story") and specific code-driven narrative beats.

### 1.1 Multi-Platform Formula Library
The system maintains a comprehensive library of 21 genre-specific formulas. These are utilized by the `narrative-writer` and `story-architect` agents to ensure structural integrity across different story lengths and platforms.

| Category | File Reference | Primary Use Case |
| :--- | :--- | :--- |
| **Short-Form** | [skills/story-short-write/references/genre-writing-formulas.md:1-35]() | 5,000–20,000 word stories with high emotional density. |
| **Long-Form** | [skills/story-long-write/references/genre-writing-formulas.md:1-35]() | Web novel serials with focus on progression and world-building. |
| **Analysis** | [skills/story-short-analyze/references/genre-writing-formulas.md:7-16]() | Used as a "ruler" to measure how well a target text matches industrial standards. |

### 1.2 Data Flow: Formula to Prose
The following diagram illustrates how natural language genre requirements are transformed into code-structured prompts using these formulas.

**Natural Language to Code Entity Mapping: Formula Execution**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["User: 'Write a modern revenge story'"]
        GenreRules["Genre Rules: 'Protagonist never loses cool'"]
    end

    subgraph "Code Entity Space (Playbooks)"
        FormulaFile["skills/story-short-write/references/genre-writing-formulas.md"]
        FormulaOne["## 公式一：现代复仇/打脸短篇 (Line 38)"]
        Beats["Chapter Nodes (1-6)"]
    end

    subgraph "Agent Execution"
        Architect["story-architect"]
        Writer["narrative-writer"]
    end

    UserIntent --> Architect
    FormulaFile --> FormulaOne
    FormulaOne --> Beats
    Beats --> Architect
    Architect -->|Constructs Outline| Writer
    GenreRules -.->|Constraint| Writer
```
**Sources:** [skills/story-short-write/references/genre-writing-formulas.md:38-52](), [skills/story-long-write/references/genre-writing-formulas.md:38-52]()

---

## 2. Short-Form Market Reference Data

The `story-short-scan` skill relies on a data-driven understanding of platform differences. The `real-market-data.md` file provides the technical parameters for different Chinese web-fiction platforms (Qidian, Fanqie, Zhihu, etc.).

### 2.1 Platform Comparison Matrix
The system uses this matrix to adjust parameters such as dialogue density, POV (Point of View), and chapter length based on the target platform.

| Dimension | Qimao (七猫) | Zhihu (知乎) | Implementation Detail |
| :--- | :--- | :--- | :--- |
| **POV** | 95%+ First Person | Mixed (3rd for Historical) | [skills/story-short-scan/references/real-market-data.md:26-26]() |
| **Dialogue %** | 20-38% | 20-40% (High Gold Density) | [skills/story-short-scan/references/real-market-data.md:28-28]() |
| **Structure** | 1-3 sentences/paragraph | 1-3 sentences (30-60 chars) | [skills/story-short-scan/references/real-market-data.md:29-29]() |
| **Emotional Density** | High | Medium (Restrained/Powerful) | [skills/story-short-scan/references/real-market-data.md:36-36]() |

### 2.2 Introduction (Intro) Formulas
The system automates the creation of marketing copy using specific platform formulas. For example, the **Qimao CEO (七猫总裁)** formula follows a 5-step sequence: `Normal Life -> Traumatic Event -> Cruel Dialogue -> Protagonist Reversal -> Hook` [skills/story-short-scan/references/real-market-data.md:46-46]().

**Sources:** [skills/story-short-scan/references/real-market-data.md:20-40](), [skills/story-short-scan/references/real-market-data.md:42-50]()

---

## 3. Long-Form Demo Project: "让你管账号，你高燃混剪炸全网"

The repository includes a reference long-form project that demonstrates the full lifecycle of the tracking system. This project showcases how the `_tracking-state.json` and various state files interact during a complex narrative.

### 3.1 Tracking State & Foreshadowing
The demo project illustrates the implementation of the **Foreshadowing (伏笔)** system. In the reference project, every plot hook is tracked with a status (Open/Closed) and a specific chapter index.

**Tracking State Interaction Diagram**
```mermaid
graph LR
    subgraph "Tracking Files (追踪/)"
        StateJSON["_tracking-state.json"]
        ForeshadowMD["伏笔记录.md"]
        TimelineMD["时间线.md"]
        CharState["角色状态/主角.json"]
    end

    subgraph "Agent Logic"
        ConsistencyChecker["consistency-checker"]
        NarrativeWriter["narrative-writer"]
    end

    NarrativeWriter -->|Update| StateJSON
    StateJSON -->|Sync| ForeshadowMD
    ConsistencyChecker -->|Validate| ForeshadowMD
    ConsistencyChecker -->|Verify| CharState
    StateJSON -->|Read Context| NarrativeWriter
```

### 3.2 Key Demo Components
1.  **Character State Files**: JSON files in `设定/角色/` that track attributes like "Reputation Score" or "Skill Level" which are updated by the `chapter-extractor` after each chapter is written.
2.  **Timeline Reference**: A linear log in `追踪/时间线.md` that prevents logical paradoxes (e.g., a character appearing in two places simultaneously).
3.  **Deconstruction Library (拆文库)**: Examples of analyzed professional works that the `story-long-analyze` skill uses as benchmarks for the `narrative-writer` to emulate.

**Sources:** [skills/story-short-analyze/references/genre-writing-formulas.md:7-16](), [skills/story-short-write/references/genre-writing-formulas.md:1-6]()

---

## 4. Implementation Rules for Reference Assets

When the system is deployed via `/story-setup`, these reference files are copied into the local project's `.story/references/` directory. This ensures that:
1.  **Version Stability**: The project uses the specific formula version it was started with.
2.  **Customization**: Users can override specific genre rules in `genre-writing-formulas.md` to fine-tune the `narrative-writer`'s output for a specific sub-genre [skills/story-short-write/references/genre-writing-formulas.md:5-5]().
3.  **Scope Enforcement**: The system distinguishes between short-form and long-form prose standards. For instance, the short-sentence style of a short-form formula [skills/story-short-write/references/genre-writing-formulas.md:6-6]() is explicitly forbidden from being applied to long-form serials to maintain narrative flow.

**Sources:** [skills/story-short-write/references/genre-writing-formulas.md:1-6](), [skills/story-long-write/references/genre-writing-formulas.md:1-6]()

---

