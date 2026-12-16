<!-- source: DeepWiki mcp.deepwiki.com · repo KKKKhazix/khazix-skills · page 6 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.en.md](README.en.md)
- [README.md](README.md)
- [aihot/SKILL.md](aihot/SKILL.md)
- [hv-analysis/SKILL.md](hv-analysis/SKILL.md)
- [hv-analysis/references/schema.json](hv-analysis/references/schema.json)
- [khazix-writer/SKILL.md](khazix-writer/SKILL.md)
- [khazix-writer/references/content_methodology.md](khazix-writer/references/content_methodology.md)
- [khazix-writer/references/style_examples.md](khazix-writer/references/style_examples.md)
- [neat-freak/SKILL.md](neat-freak/SKILL.md)
- [neat-freak/references/agent-paths.md](neat-freak/references/agent-paths.md)
- [neat-freak/references/sync-matrix.md](neat-freak/references/sync-matrix.md)

</details>



This page provides definitions for codebase-specific terms, methodology jargon, and domain concepts used throughout the `khazix-skills` repository. It serves as a bridge between the natural language descriptions found in documentation and the specific code entities that implement them.

## 1. System & Agent Concepts

Definitions for the underlying infrastructure and the agents that host these skills.

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Agent Skills Standard** | An open standard (`SKILL.md`) for defining structured instruction sets that AI agents can load directly. | [README.md:12-12](), [README.md:23-23]() |
| **Claude Code** | A CLI-based agent by Anthropic that supports the installation of skills via URL. | [neat-freak/references/agent-paths.md:5-15]() |
| **Codex (OpenAI)** | An OpenAI agent environment. It uses `AGENTS.md` for project-level instructions. | [neat-freak/references/agent-paths.md:17-29]() |
| **OpenClaw** | An open-source agent framework with a specific skill loading hierarchy (Workspace > Project > Personal). | [neat-freak/references/agent-paths.md:30-41]() |
| **Skill** | A structured directory containing a `SKILL.md` manifest that extends an agent's capabilities. | [README.md:23-23](), [neat-freak/SKILL.md:1-14]() |

### Diagram: Agent-to-Code Mapping
This diagram shows how different Agent platforms map to specific configuration and memory entities within the codebase logic.

```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User / Developer"]
        Platform["Agent Platform"]
    end

    subgraph "Code Entity Space"
        CC["Claude Code"]
        CX["OpenAI Codex"]
        OCL["OpenClaw"]
        
        CC_Mem["~/.claude/projects/.../memory/"]
        CC_Inst["CLAUDE.md"]
        
        CX_Inst["AGENTS.md"]
        
        OCL_Skill[".openclaw/skills/"]
    end

    User --> Platform
    Platform --> CC
    Platform --> CX
    Platform --> OCL

    CC --- CC_Mem
    CC --- CC_Inst
    CX --- CX_Inst
    OCL --- OCL_Skill
```
**Sources:** [neat-freak/references/agent-paths.md:1-69](), [README.md:47-57]()

---

## 2. neat-freak (Documentation Sync)

Terms related to the maintenance of project knowledge and the prevention of "brain rot."

*   **Brain Rot (Doc Rot)**: The phenomenon where project documentation and AI memory become outdated as code iterates, leading to AI hallucinations or errors. [README.md:74-76]()
*   **Three Knowledge Layers**: The distinct audiences targeted by `neat-freak`:
    1.  **Agent Memory**: For the AI's cross-session recall. [neat-freak/SKILL.md:35-35]()
    2.  **Project Rules (CLAUDE.md/AGENTS.md)**: For the current AI's operational boundaries. [neat-freak/SKILL.md:36-36]()
    3.  **Public Docs (docs/ & README)**: For human teammates and downstream developers. [neat-freak/SKILL.md:37-37]()
*   **Change Impact Matrix**: A logic table used to identify which documentation files must be updated based on a specific code change (e.g., a new API route requires updates to `CLAUDE.md`, `integration-guide.md`, and `architecture.md`). [neat-freak/references/sync-matrix.md:21-33]()
*   **Soft Limit**: The recommended maximum line count for files to prevent context bloat (e.g., 300 lines for `CLAUDE.md`). [neat-freak/SKILL.md:63-72]()
*   **Historical Narrative (Anti-pattern)**: The practice of appending changelogs to the top of rule files, which is forbidden in `neat-freak` to keep prompts clean. [neat-freak/SKILL.md:43-60]()

**Sources:** [neat-freak/SKILL.md:16-163](), [neat-freak/references/sync-matrix.md:1-66]()

---

## 3. hv-analysis (Research Methodology)

Jargon used in the Horizontal-Vertical research framework.

*   **Vertical Axis (Diachronic)**: The "Longitudinal" study of a subject's lifecycle, tracing it from birth to the present day to understand path dependency. [hv-analysis/SKILL.md:86-105]()
*   **Horizontal Axis (Synchronic)**: The "Cross-sectional" study of the subject against its competitors at the current moment in time. [hv-analysis/SKILL.md:108-137]()
*   **Cross-sectional Synthesis**: The intersection of the two axes to produce future scenarios (Optimistic, Pessimistic, Most Likely). [hv-analysis/SKILL.md:140-154]()
*   **Path Dependency**: The analysis of how early "locked-in" decisions constrain a product's current options. [hv-analysis/references/schema.json:59-63]()
*   **Core Contradiction**: The primary tension or challenge faced by a subject during a specific phase of its development. [hv-analysis/references/schema.json:52-52]()

### Diagram: Research Pipeline Data Flow
Mapping the methodology stages to the data structures and scripts.

```mermaid
graph LR
    subgraph "Research Methodology"
        V["Vertical Analysis"]
        H["Horizontal Analysis"]
        S["Synthesis"]
    end

    subgraph "Implementation Entities"
        JSON["schema.json"]
        PY["md_to_pdf.py"]
        PDF["Research Report.pdf"]
    end

    V --> JSON
    H --> JSON
    JSON --> S
    S --> PY
    PY --> PDF
```
**Sources:** [hv-analysis/SKILL.md:16-218](), [hv-analysis/references/schema.json:1-162]()

---

## 4. khazix-writer (Content Strategy)

Terms used to define the "Digital Life Khazix" persona and writing style.

*   **HKR Quality Check**: A validation framework for content: **H**appy (Interesting), **K**nowledge (Informative), **R**esonance (Emotional connection). [khazix-writer/SKILL.md:36-41]()
*   **Knowledge "Pocketing"**: The technique of introducing technical knowledge as if it were "pulled out of a pocket" during a conversation, rather than a formal lecture. [khazix-writer/SKILL.md:109-109]()
*   **Chekhov's Gun (Callback)**: A narrative technique where a detail mentioned early in an article must "fire" (be resolved or referenced) by the end. [khazix-writer/SKILL.md:127-127]()
*   **Hero's Journey**: A narrative structure used for "Investigation" articles where the author encounters a problem, undergoes a trial (testing tools), and returns with a "treasure" (insight). [khazix-writer/SKILL.md:137-137]()
*   **Sheng-fan (Escalation)**: The logic of escalating from a simple observation to a deep philosophical or cultural insight. [khazix-writer/SKILL.md:123-123]()
*   **Forbidden AI-isms**: A list of banned phrases that signal "AI-generated" content, such as "In today's fast-paced world" or "Essentially." [khazix-writer/SKILL.md:157-166]()

**Sources:** [khazix-writer/SKILL.md:7-191](), [khazix-writer/references/content_methodology.md:1-137]()

---

## 5. aihot (News Retrieval)

Terms related to the `aihot.virxact.com` integration.

*   **Selected Mode**: The default "Main Menu" of news, featuring high-quality, curated items (`mode=selected`). [aihot/SKILL.md:29-35]()
*   **Daily Report**: A pre-compiled editorial package of news, sliced by UTC date. [aihot/SKILL.md:85-90]()
*   **Since-Window**: A time filter parameter (`since`) used to restrict news to the last 24 hours, 3 days, etc. [aihot/SKILL.md:150-155]()
*   **Cursor-based Pagination**: A method of navigating large result sets using a `cursor` instead of page numbers. [aihot/SKILL.md:66-66]()
*   **UA Blacklist**: A security measure on the `aihot` API that blocks standard `curl` headers; requires a browser-like User-Agent. [aihot/SKILL.md:12-25]()

**Sources:** [aihot/SKILL.md:1-163]()