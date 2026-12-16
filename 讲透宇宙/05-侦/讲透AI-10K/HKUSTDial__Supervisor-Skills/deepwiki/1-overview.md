<!-- source: DeepWiki mcp.deepwiki.com · repo HKUSTDial/Supervisor-Skills · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [llms.txt](llms.txt)

</details>



Supervisor-Skills is an open-source research methodology framework designed to bridge the "Last-Mile Problem" in academic research [README.md:20-22](). It distills ten years of PhD-advisor experience into a dual-track system: a theoretical **Handbook** for human learning and executable **AI Skills** for machine-assisted productivity [README.en.md:24-28]().

The project targets researchers aiming for top-tier venues such as NeurIPS, ICML, ICLR, VLDB, and SIGMOD [llms.txt:5-5]().

### The Dual-Track Architecture

The repository is structured to separate human-readable theory from machine-executable instructions. This "Guide + Skills" approach ensures that users understand the "Way" (methodology) before employing the "Tools" (AI prompts) [README.md:77-78]().

| Track | Content Type | Target Audience | Primary Location |
| :--- | :--- | :--- | :--- |
| **Handbook** | Theoretical Guide | Humans (Students/Researchers) | `handbook/` (CN) & `docs/en/handbook/` (EN) |
| **Skills** | Executable Plugins | AI Assistants (Claude/GPT-4/Cursor) | `plugins/phd-research/skills/` |

**Dual-Track Relationship Diagram**
This diagram illustrates how the natural language concepts in the Handbook are formalized into code-like entities in the Plugins layer.

```mermaid
graph TD
    subgraph "Natural Language Space (Handbook)"
        [Concept: Five-Dimension Framework] --> [Chapter 2: Idea Generation]
        [Concept: Introduction Flowchart] --> [Chapter 3: Paper Writing]
        [Concept: Three-Figure Paradigm] --> [Chapter 4: Scientific Plotting]
    end

    subgraph "Code Entity Space (Plugins)"
        "plugins/phd-research/skills/idea-evaluator/SKILL.md"["idea-evaluator/SKILL.md"]
        "plugins/phd-research/skills/intro-drafter/SKILL.md"["intro-drafter/SKILL.md"]
        "plugins/phd-research/skills/figure-designer/SKILL.md"["figure-designer/SKILL.md"]
    end

    [Chapter 2: Idea Generation] -. "distilled into" .-> "plugins/phd-research/skills/idea-evaluator/SKILL.md"
    [Chapter 3: Paper Writing] -. "distilled into" .-> "plugins/phd-research/skills/intro-drafter/SKILL.md"
    [Chapter 4: Scientific Plotting] -. "distilled into" .-> "plugins/phd-research/skills/figure-designer/SKILL.md"
```
Sources: [README.md:28-71](), [README.en.md:32-78](), [llms.txt:17-38]()

For a deeper dive into the directory layout and the decoupling of guides from skills, see [Repository Structure & Dual-Track Architecture](#1.2).

---

### Core Components

#### 1. The Handbook (Curriculum)
The handbook consists of six chapters covering the full research lifecycle [llms.txt:29-38]():
*   **Macro Perspective**: Quality criteria (Novel Problem, Novel Method, Nice Story, Nice Presentation).
*   **Idea Generation**: Lifecycle matching and the "Higher/Faster/Stronger" framework.
*   **Writing**: Templates for technical and benchmark papers.
*   **Plotting**: Paradigms for Motivation, Overview, and Result figures.
*   **Vibe Research**: Modern AI-assisted research workflows.
*   **Case Studies**: Analyses of accepted papers (Alpha-SQL, AFlow, LEAD).

#### 2. AI Skills (Plugin Layer)
The `plugins/` directory contains seven anchor skills [llms.txt:17-27](). Each skill is defined in a `SKILL.md` file and supported by a `references/` directory containing granular logic [README.md:61-68]().

**Skill Execution Flow**
This diagram maps the research workflow to specific code entities in the `skills/` directory.

```mermaid
flowchart LR
    "Step 1: Ideation" --> "plugins/phd-research/skills/idea-evaluator/SKILL.md"
    "Step 2: Workflow" --> "plugins/phd-research/skills/vibe-research-workflow/SKILL.md"
    "Step 3: Drafting" --> "plugins/phd-research/skills/intro-drafter/SKILL.md"
    "Step 3: Drafting" --> "plugins/phd-research/skills/tech-paper-template/SKILL.md"
    "Step 4: Visuals" --> "plugins/phd-research/skills/figure-designer/SKILL.md"
    "Step 5: Review" --> "plugins/phd-research/skills/pre-submission-reviewer/SKILL.md"
```
Sources: [README.md:92-100](), [llms.txt:19-27]()

---

### Installation & Quick Start

Supervisor-Skills is designed for immediate integration into AI coding environments (like Cursor or Claude Code) and standard LLM interfaces. 

The primary entry point for machine-readable discovery is the `llms.txt` file located at the repository root [llms.txt:1-45]().

**One-Line Installation:**
Paste the following prompt into your AI assistant:
```text
Help me install Supervisor-Skills from https://github.com/HKUSTDial/Supervisor-Skills with Skills.
```
Sources: [README.md:104-108](), [llms.txt:9-13]()

For detailed setup instructions for specific platforms (Claude, GPT-4, DeepSeek, Cursor), see [Getting Started & Installation](#1.1).

---

