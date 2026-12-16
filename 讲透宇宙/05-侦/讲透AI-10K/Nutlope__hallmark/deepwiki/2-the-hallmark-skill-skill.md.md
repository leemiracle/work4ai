<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 2 The Hallmark Skill (SKILL.md) · fetched 2026-11-19 -->

# The Hallmark Skill (SKILL.md)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)

</details>



The Hallmark skill is the core intelligence layer of the system. It is an opinionated, "anti-AI-slop" design engine that encodes a rigorous set of rules to ensure generated UIs look hand-crafted rather than procedurally generated [skills/hallmark/SKILL.md:9-13](). 

Hallmark functions as a specialized AI harness that can be loaded into environments like **Claude Code**, **Cursor**, or **Codex** [README.md:100-105](). It moves beyond simple color-swapping by enforcing **structural variety**, ensuring that different briefs result in fundamentally different page shapes (macrostructures) [skills/hallmark/SKILL.md:13-14]().

## Skill Entry Point & Verbs

The skill is defined by `SKILL.md`, which acts as the manifest and primary instruction set for the AI. It supports four primary interaction modes, or "verbs" [skills/hallmark/SKILL.md:21-28]():

| Verb | Technical Role |
| :--- | :--- |
| **(default)** | Executes the full 7-step generation pipeline to build new UI from a brief. |
| **audit** | Performs a non-destructive analysis of existing code against 58 anti-pattern gates. |
| **redesign** | Rebuilds the visual layer of a target while preserving existing IA, routes, and copy. |
| **study** | Extracts the "DNA" (type, color, structure) from a URL or screenshot to create a `design.md` profile. |

For a deep dive into non-default behaviors, see [Verb Reference: audit, redesign & study](#2.5).

**Sources:** [skills/hallmark/SKILL.md:2-5](), [skills/hallmark/SKILL.md:21-28](), [README.md:17-25]()

## The Design Flow Pipeline

When Hallmark is invoked to build a new page, it follows a strict 7-step execution pipeline. This ensures that design decisions (like theme and structure) are made before any code is written, preventing the LLM from falling back on generic training data.

### Pipeline Overview
1.  **Pre-flight Scan:** Detects signals for "Custom" vs "Catalog" paths [skills/hallmark/SKILL.md:38]().
2.  **Design-Context Gate:** Determines the Audience, Use, and Tone.
3.  **Macrostructure & Theme Selection:** Picks one of 21 shapes and 20 themes [skills/hallmark/SKILL.md:13-14]().
4.  **Ruleset Loading:** Injects the specific constraints for the chosen Genre (e.g., Editorial) [skills/hallmark/references/genres/editorial.md:1-5]().
5.  **Preview Block:** Emits a high-level technical summary of the plan [skills/hallmark/references/preview-examples.md:1-3]().
6.  **Build & Stamp:** Generates the HTML/CSS and stamps it with the "pre-emit critique" scores [skills/hallmark/SKILL.md:46]().
7.  **Slop Test:** Validates the output against 58 automated gates [skills/hallmark/SKILL.md:48-52]().

For details on each step, see [Design Flow Pipeline](#2.1).

**Sources:** [skills/hallmark/SKILL.md:38-54](), [skills/hallmark/references/preview-examples.md:1-49]()

## System Architecture: Natural Language to Code

Hallmark bridges the gap between high-level creative intent and concrete code entities through a tiered system of Genres, Themes, and Macrostructures.

### Logic Flow: Brief to Entity
The following diagram illustrates how a user prompt is routed through the Hallmark logic to select specific code archetypes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Brief / Prompt"] --> B{"Signal Detection"}
        B -- "Standard Brief" --> C["Catalog Path"]
        B -- "Brand Specific" --> D["Custom Path"]
    end

    subgraph "Decision Logic (SKILL.md)"
        C --> E["Genre Selection"]
        E --> F["Theme Rotation"]
        F --> G["Macrostructure Selection"]
    end

    subgraph "Code Entity Space (site/ & references/)"
        G --> H["Macrostructure: Bento Grid"]
        G --> I["Macrostructure: Long Document"]
        F --> J["Theme: Newsprint"]
        F --> K["Theme: Riso"]
        H --> L["Component: N6 Newspaper Nav"]
        I --> M["Component: Ft6 Letter Footer"]
    end

    style H stroke-dasharray: 5 5
    style J stroke-dasharray: 5 5
```
**Sources:** [skills/hallmark/SKILL.md:38-40](), [skills/hallmark/references/genres/editorial.md:56-64](), [skills/hallmark/references/preview-examples.md:7-16]()

## Core Sub-Systems

The Hallmark skill is partitioned into several specialized reference files that the AI loads dynamically based on the task:

### Genres & Themes
Hallmark organizes its 20 themes into four distinct genres (Editorial, Modern-Minimal, Atmospheric, Playful). The **Editorial** genre, for instance, serves as the "silent default" for content-led briefs [skills/hallmark/references/genres/editorial.md:1-5](). 
For details, see [Genres & Themes Catalog](#2.2).

### Macrostructures
The "shape" of the page is determined by its macrostructure. Hallmark enforces structural variety by choosing from 21 named patterns like `Bento Grid`, `Marquee Hero`, or `Manifesto` [skills/hallmark/references/preview-examples.md:18-39](). 
For details, see [Macrostructures](#2.3).

### Validation & Slop-Testing
Every output undergoes a **Pre-emit self-critique** across six axes: Philosophy, Hierarchy, Execution, Specificity, Restraint, and Variety [skills/hallmark/SKILL.md:46](). This is followed by a 58-gate validation suite that checks for common "AI slop" like invented metrics or re-drawn browser chrome [skills/hallmark/SKILL.md:48-52]().
For details, see [Slop-Test & Validation Gates](#2.4).

### Entity Mapping: Skill References to Code
This diagram maps the internal Hallmark reference files to the resulting CSS and HTML structures found in the codebase.

```mermaid
graph LR
    subgraph "Skill Reference Files"
        REF_S["structure.md"]
        REF_G["genres/editorial.md"]
        REF_C["custom-theme.md"]
    end

    subgraph "Code Implementation"
        CSS_T["tokens.css (var--color-accent)"]
        CSS_S["sections.css (.full-bleed-rail)"]
        JS_M["main.js (applyTheme)"]
    end

    REF_S --> CSS_S
    REF_G --> CSS_T
    REF_C --> CSS_T
    REF_G --> JS_M
```
**Sources:** [skills/hallmark/SKILL.md:13-14](), [skills/hallmark/SKILL.md:50-51](), [skills/hallmark/references/genres/editorial.md:68-72]()

## Discipline & Safety Rails

Hallmark maintains strict "Implementation Safety Rails" to ensure it doesn't destructivey edit existing projects [skills/hallmark/SKILL.md:32]():
*   **No Bulldozing:** Never deletes production files or route trees without explicit confirmation [skills/hallmark/SKILL.md:33]().
*   **Locked Tokens:** All colors and fonts must use CSS variables; mid-render improvisation of hex codes is forbidden [skills/hallmark/SKILL.md:50]().
*   **Honest Copy:** Hallmark refuses to fabricate metrics, testimonials, or "trusted by" logos [skills/hallmark/SKILL.md:48]().

**Sources:** [skills/hallmark/SKILL.md:32-38](), [skills/hallmark/SKILL.md:48-51]()

---

