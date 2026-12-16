<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 3 Writing Skills · fetched 2026-11-12 -->

# Writing Skills

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .zcode-plugin/plugin.json
- CHANGELOG.md
- marketplace.json
- reasonix-plugin.json
- skills/story-deslop/SKILL.md
- skills/story-long-write/SKILL.md
- skills/story-short-write/SKILL.md
- skills/story/VERSION

</details>



The `oh-story-claudecode` system provides a specialized creative writing pipeline designed to bridge the gap between AI generation and professional web-novel standards. This pipeline is divided into three primary functional areas: **Long-Form Novel Writing**, **Short-Form Story Writing**, and a dedicated **De-Slopping (Anti-AI)** refinement system.

The system prioritizes an **outline-first enforcement model** [skills/story-long-write/SKILL.md:17-27](), ensuring that prose generation is always anchored to structural intent, emotional targets, and verified narrative patterns rather than random AI inspiration.

## Creative Pipeline Overview

The writing skills operate as a coordinated ecosystem where intent is routed to specific workflows based on the project type and current state.

### System Mapping: Intent to Code Entity

The following diagram illustrates how user natural language intents are mapped to specific skill files and sub-agents within the codebase.

**Intent Routing to Skill Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        IntentA["'Write a 2000-chapter cultivation novel'"]
        IntentB["'Write a short twist story for Zhihu'"]
        IntentC["'This text sounds too much like an AI'"]
    end

    subgraph "Code Entity Space (Skills & Agents)"
        SkillLong["skills/story-long-write/SKILL.md"]
        SkillShort["skills/story-short-write/SKILL.md"]
        SkillDeslop["skills/story-deslop/SKILL.md"]
        
        AgentArchitect["story-architect (Agent)"]
        AgentWriter["narrative-writer (Agent)"]
        AgentDesigner["character-designer (Agent)"]
    end

    IntentA -->|Routes to| SkillLong
    IntentB -->|Routes to| SkillShort
    IntentC -->|Routes to| SkillDeslop

    SkillLong --> AgentArchitect
    SkillLong --> AgentWriter
    SkillShort --> AgentArchitect
    SkillShort --> AgentWriter
    SkillShort --> AgentDesigner
    SkillDeslop --> AgentWriter
```
Sources: [skills/story-long-write/SKILL.md:44-51](), [skills/story-short-write/SKILL.md:130-133](), [skills/story-deslop/SKILL.md:168-175]()

---

## Core Writing Workflows

### 1. Long-Form Novel Writing (/story-long-write)
This skill manages the lifecycle of full-length web novels (often 500,000+ words). It enforces a five-phase lifecycle: **Topic Selection** → **Settings** → **Outline** → **Prose** → **QA** [skills/story-long-write/SKILL.md:80-105](). 

Key features include:
*   **Outline-First Enforcement**: Prevents prose generation until a detailed "fine-grained outline" (细纲) exists [skills/story-long-write/SKILL.md:62-63]().
*   **Daily Update Workflow**: Optimized for the "serial" nature of web novels, managing state across thousands of chapters [skills/story-long-write/SKILL.md:49-50]().
*   **Context Management**: Uses a `_tracking-state.json` file as the single source of truth for plot threads and character states [skills/story-long-write/SKILL.md:154-160]().

For details, see [Long-Form Novel Writing (/story-long-write)](#3.1).

### 2. Short-Form Story Writing (/story-short-write)
Focused on high-impact stories between 8,000 and 20,000 words, typically for platforms like Zhihu (Salt Stories) or Fanqie Short Stories [skills/story-short-write/SKILL.md:4-25]().

Key features include:
*   **Emotional Targeting**: Every story begins by defining a specific reader emotion (e.g., "regret," "shock," "satisfaction") [skills/story-short-write/SKILL.md:48-64]().
*   **Twist-Centric Design**: Prioritizes a single core reversal over complex world-building [skills/story-short-write/SKILL.md:22-24]().
*   **Platform-Specific Formulas**: Adapts tone and pacing for different submission requirements [skills/story-short-write/SKILL.md:172-175]().

For details, see [Short-Form Story Writing (/story-short-write)](#3.2).

### 3. De-Slopping: Anti-AI Refinement (/story-deslop)
A specialized system for removing "AI Slop"—the predictable, overly polished, and formulaic patterns common in LLM outputs [skills/story-deslop/SKILL.md:7-12]().

Key features include:
*   **7-Gate Framework**: A rigorous checklist (Gates A through G) covering banned words, formulaic rhythms, internalizations, and narrator intrusions [skills/story-deslop/SKILL.md:98-107]().
*   **Natural Text Benchmarks**: Uses a comparative density model to match human-written web novel rhythms (e.g., comma placement every 8-12 words) [skills/story-deslop/SKILL.md:59-71]().
*   **Automated Detection**: Integrates `scripts/check-ai-patterns.js` to identify blocking patterns before human review [skills/story-deslop/SKILL.md:114-123]().

For details, see [De-Slopping: Removing AI Writing Patterns (/story-deslop)](#3.3).

---

## Technical Integration

The writing skills share a common infrastructure for managing author preferences and ensuring quality.

**Writing Skill Shared Infrastructure**
```mermaid
graph LR
    subgraph "Shared Scripts"
        AM["scripts/author_memory_commit.py"]
        CAP["scripts/check-ai-patterns.js"]
        COC["scripts/check-outline-copy.js"]
    end

    subgraph "Writing Skills"
        LW["story-long-write"]
        SW["story-short-write"]
        DS["story-deslop"]
    end

    LW --> AM
    SW --> AM
    LW --> COC
    LW --> CAP
    SW --> CAP
    DS --> CAP
```
Sources: [skills/story-long-write/SKILL.md:26-27](), [skills/story-short-write/SKILL.md:42-43](), [skills/story-deslop/SKILL.md:50-52](), [CHANGELOG.md:37-38]()

### Key Shared Components
*   **Author Memory**: Persists writing style and design preferences across sessions using `author_memory_commit.py` [skills/story-long-write/SKILL.md:26-27]().
*   **Quality Guards**: Scripts like `check-outline-copy.js` prevent the model from simply "copy-pasting" the outline into the prose [CHANGELOG.md:37-38]().
*   **Formatting Normalization**: Ensures consistent punctuation and paragraph structure across all skills via `normalize-punctuation.js` [skills/story-short-write/SKILL.md:31-31]().

Sources: [skills/story-long-write/SKILL.md:1-175](), [skills/story-short-write/SKILL.md:1-192](), [skills/story-deslop/SKILL.md:1-176](), [CHANGELOG.md:7-53]()

---

