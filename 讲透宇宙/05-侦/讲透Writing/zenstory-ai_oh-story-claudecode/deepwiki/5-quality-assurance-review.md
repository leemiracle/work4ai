<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 5 Quality Assurance & Review · fetched 2026-11-12 -->

# Quality Assurance & Review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/check-shared-files.sh
- scripts/check-story-setup-deployment.sh
- skills/story-long-write/references/artifact-protocols.md
- skills/story-long-write/references/outline-structure-theory.md
- skills/story-long-write/references/quality-checklist.md
- skills/story-review/SKILL.md
- skills/story-review/references/quality-checklist.md
- skills/story-setup/SKILL.md
- skills/story-setup/UPGRADING.md
- skills/story-setup/references/agent-references/quality-checklist.md
- skills/story-setup/references/templates/hooks/session-start.sh
- skills/story-short-write/references/writing-workflow.md

</details>



The Quality Assurance (QA) and Review system in `oh-story-claudecode` provides a multi-layered validation framework designed to eliminate "AI-isms," ensure narrative consistency, and maintain high writing standards across long-form and short-form projects. It combines automated static analysis scripts, an adversarial multi-agent review process, and a persistent author memory system to ensure the output aligns with specific platform rubrics and the author's unique style.

## Adversarial Review System (`/story-review`)

The adversarial review system is the primary quality gate for prose and outlines. It operates by spawning specialized reviewer agents that critique the work from distinct perspectives (architectural, character, narrative, and consistency).

*   **Review Modes**: Supports `full` (4 agents), `lean` (2 agents), and `solo` (current session only) modes [skills/story-review/SKILL.md:23-28]().
*   **Platform Rubrics**: Includes specific criteria for platforms like **Qidian**, **Fanqie**, and **Zhihu** [skills/story-review/SKILL.md:129-133]().
*   **Severity Schema**: Findings are categorized from **S1 (Critical/Fatal)** to **S4 (Minor/Suggestion)** [skills/story-review/SKILL.md:51-53]().
*   **Continuity**: Maintains cross-batch state via `.story-review/state.md` to track recurring issues across chapters [skills/story-review/SKILL.md:140-142]().

For details, see [Adversarial Review (/story-review)](#5.1).

### Adversarial Review Agent Orchestration

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Prompt: /story-review"]
        Report["Final Review Report (S1-S4)"]
    end

    subgraph "Code Entity Space"
        ReviewSkill["story-review skill"]
        Architect["story-architect.md"]
        Checker["consistency-checker.md"]
        Designer["character-designer.md"]
        Writer["narrative-writer.md"]
        StateFile[".story-review/state.md"]
    end

    User --> ReviewSkill
    ReviewSkill --> Architect
    ReviewSkill --> Checker
    ReviewSkill --> Designer
    ReviewSkill --> Writer
    
    Architect -- "Structural Critique" --> ReviewSkill
    Checker -- "Logic/Setting Check" --> ReviewSkill
    Designer -- "Character Consistency" --> ReviewSkill
    Writer -- "Prose/AI-ism Check" --> ReviewSkill
    
    ReviewSkill --> StateFile
    ReviewSkill --> Report
```
Sources: [skills/story-review/SKILL.md:23-48](), [skills/story-review/SKILL.md:140-142]()

## Quality Checklists & Validation Scripts

The system employs a five-dimensional quality checklist covering **Core Consistency**, **Surface Rewrite**, **Format**, **Readability**, and **Logical Coherence** [skills/story-long-write/references/quality-checklist.md:98-146](). These are enforced through a combination of agent instructions and automated scripts.

*   **Static Analysis**: Scripts like `check-ai-patterns.js` and `normalize-punctuation.js` automatically detect and fix common AI writing artifacts [skills/story-review/SKILL.md:93-94]().
*   **Golden Three Chapters**: Specialized checks for the opening 3 chapters to ensure high reader retention [skills/story-long-write/references/quality-checklist.md:73-82]().
*   **Filler Detection**: Automated detection of "watery" content (filler) such as repetitive emotions or circular dialogue [skills/story-long-write/references/quality-checklist.md:60-68]().

For details, see [Quality Checklists & Validation Scripts](#5.2).

## Author Memory System

The Author Memory System is a workspace-level persistence layer that tracks the author's stylistic preferences and creative choices across sessions. It prevents the AI from reverting to generic patterns by remembering specific "Author Habits."

*   **Persistence**: Stored in the `.story/作者记忆/` directory, separate from specific book projects [skills/story-review/SKILL.md:15-17]().
*   **Memory Commit**: Managed by `author_memory_commit.py`, which handles querying and recording preferences [skills/story-review/SKILL.md:96]().
*   **Application**: Before a review or writing task, the system queries the memory state to retrieve relevant style and design preferences [skills/story-review/SKILL.md:17-19]().

For details, see [Author Memory System](#5.3).

### Author Memory Integration Flow

```mermaid
graph LR
    subgraph "Natural Language Space"
        Pref["'I prefer short, punchy dialogue'"]
        Style["Author Prose Style"]
    end

    subgraph "Code Entity Space"
        AM_Script["author_memory_commit.py"]
        AM_Storage[".story/作者记忆/state.md"]
        ReviewSkill["story-review skill"]
        WriteSkill["story-long-write skill"]
    end

    Pref --> AM_Script
    AM_Script --> AM_Storage
    AM_Storage -- "Query Context" --> AM_Script
    AM_Script --> ReviewSkill
    AM_Script --> WriteSkill
    WriteSkill --> Style
```
Sources: [skills/story-review/SKILL.md:15-20](), [skills/story-review/SKILL.md:96]()

## Summary Table: QA Layers

| Layer | Component | Target | Enforcement |
| :--- | :--- | :--- | :--- |
| **Adversarial** | Multi-Agent Review | Logic, Plot, Characters | S1-S4 Severity Schema |
| **Automated** | `check-ai-patterns.js` | AI-isms, Banned Words | Blocking/Advisory Hooks |
| **Structural** | Quality Checklist | Narrative Pacing, Hooks | Manual/Agent Verification |
| **Persistent** | Author Memory | Writing Style, Preferences | `author_memory_commit.py` |

Sources: [skills/story-review/SKILL.md:7-13](), [skills/story-long-write/references/quality-checklist.md:2-8](), [scripts/check-story-setup-deployment.sh:142-155]()

---

