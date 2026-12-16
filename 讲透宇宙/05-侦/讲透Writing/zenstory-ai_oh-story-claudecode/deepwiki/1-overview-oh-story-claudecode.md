<!-- source: DeepWiki mcp.deepwiki.com · repo zenstory-ai/oh-story-claudecode · page 1 Overview: oh-story-claudecode · fetched 2026-11-12 -->

# Overview: oh-story-claudecode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .claude-plugin/marketplace.json
- .zcode-plugin/plugin.json
- CHANGELOG.md
- README.md
- README_EN.md
- marketplace.json
- reasonix-plugin.json
- skills/story/SKILL.md
- skills/story/VERSION

</details>



The `oh-story-claudecode` system is a professional-grade web novel writing toolkit designed for the Chinese web novel market. It provides a comprehensive pipeline covering trend scanning, novel deconstruction, structured writing, quality assurance (anti-AI "desloping"), and cover generation [README.md:3-7]().

The core methodology follows a three-step professional author workflow:
1.  **Scan**: Analyze trending charts to identify viable genres and character archetypes [README.md:13-15]().
2.  **Deconstruct**: Break down plot pacing and narrative beats to build modular libraries [README.md:13-15]().
3.  **Commercialize**: Apply specific narrative hooks and "payoff" (爽感) techniques to meet market expectations [README.md:13-15]().

The system is built on four architectural pillars: reverse-engineering successful hits, modular plot reconstruction, layered state management, and human-AI collaboration [README.md:17-19]().

### System Workflow
The following diagram illustrates the transition from market research to the final polished prose, mapping high-level phases to their corresponding skill implementations.

**High-Level Pipeline Mapping**
```mermaid
flowchart LR
    subgraph "Natural Language Space (User Intent)"
        A["Research Trends"]
        B["Learn Techniques"]
        C["Write Chapters"]
        D["Refine Style"]
    end

    subgraph "Code Entity Space (Skills & Commands)"
        direction TB
        S1["/story-long-scan"]
        S2["/story-long-analyze"]
        S3["/story-long-write"]
        S4["/story-deslop"]
    end

    A -.-> S1
    B -.-> S2
    C -.-> S3
    D -.-> S4

    S1 -- "Identifies Genre" --> S2
    S2 -- "Provides Modules" --> S3
    S3 -- "Generates Draft" --> S4
```
**Sources:** [README.md:27-82](), [skills/story/SKILL.md:10-35]()

---

## 1.1 Getting Started & Installation
The toolkit is designed to be cross-platform, supporting environments such as Claude Code, OpenCode, Codex, ZCode, OpenClaw, and Reasonix [README.md:5-7](). 

Installation is typically handled via `npx skills add zenstory-ai/oh-story-claudecode` [README.md:96-98](). Once installed, the `/story-setup` command initializes the local project environment, deploying necessary hooks, specialized agents, and a `.story-deployed` sentinel file to track the current `agents_version` [README.md:19-23](), [skills/story/SKILL.md:87-94]().

For details, see [Getting Started & Installation](#1.1).

**Sources:** [README.md:84-131](), [skills/story/SKILL.md:87-94]()

---

## 1.2 Skill Routing & the /story Dashboard
The `/story` skill acts as the primary router and entry point for the entire system [skills/story/SKILL.md:6-9](). It dispatches user intents to specialized sub-skills (e.g., routing "I want to write a long novel" to `/story-long-write`) [skills/story/SKILL.md:14-35]().

Beyond routing, this layer manages:
*   **Author Memory**: A persistence layer in `.story/作者记忆/` that tracks writing preferences across sessions [skills/story/SKILL.md:40-45]().
*   **Multi-Book Management**: Handling the `.active-book` pointer to switch between different novel projects in the same workspace [skills/story/SKILL.md:103-111]().
*   **Dashboard**: A local web UI launched via `scripts/dashboard-server.mjs` for browsing the deconstruction library and managing project files [skills/story/SKILL.md:46-76]().

For details, see [Skill Routing & the /story Dashboard](#1.2).

**Sources:** [skills/story/SKILL.md:6-123](), [README.md:131-133]()

---

## Multi-Agent Architecture Overview
The system bridges creative intent with structured output by employing seven specialized agents. These agents are deployed to local directories (e.g., `.claude/agents/`) during the setup phase [README.md:127-128]().

**Agent Orchestration Diagram**
```mermaid
graph TD
    subgraph "User Interface"
        U["User Input"]
        R["/story (Router)"]
    end

    subgraph "Specialized Agents (Code Entities)"
        SW["narrative-writer"]
        SA["story-architect"]
        CC["consistency-checker"]
        SE["story-explorer"]
        SR["story-researcher"]
    end

    subgraph "Project State (Filesystem)"
        T["_tracking-state.json"]
        O["大纲/ (Outline)"]
        S["设定/ (Settings)"]
    end

    U --> R
    R -- "Writing Task" --> SW
    R -- "Structural Design" --> SA
    R -- "Context Retrieval" --> SE
    
    SW -- "Updates" --> T
    SA -- "Writes" --> O
    SE -- "Reads" --> S
    CC -- "Validates" --> T
```
**Sources:** [README.md:19-21](), [README.md:127-128](), [skills/story/SKILL.md:87-93]()

---

## Navigation Guide
This wiki is organized to follow the author's journey from environment setup to final publication:

*   **Core Architecture (Section 2)**: Deep dive into the file-based state management (`_tracking-state.json`), the multi-agent system, and the cross-platform adapter logic.
*   **Writing Skills (Section 3)**: Detailed workflows for `/story-long-write` (novel-length) and `/story-short-write`, including the "7-Gate" de-slopping framework.
*   **Analysis & Research (Section 4)**: How the system deconstructs existing hits and scans market platforms like Qidian and Fanqie.
*   **Quality & Infrastructure (Sections 5-7)**: Information on adversarial reviews, CI/CD pipelines, and platform-specific synchronization scripts.

**Sources:** [README.md:27-82](), [.claude-plugin/marketplace.json:1-142]()

---

