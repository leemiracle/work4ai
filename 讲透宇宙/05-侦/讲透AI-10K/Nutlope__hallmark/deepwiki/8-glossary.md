<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 8 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [site/js/main.js](site/js/main.js)
- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/contract.md](skills/hallmark/references/contract.md)
- [skills/hallmark/references/export-formats.md](skills/hallmark/references/export-formats.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/interaction-and-states.md](skills/hallmark/references/interaction-and-states.md)
- [skills/hallmark/references/layout-and-space.md](skills/hallmark/references/layout-and-space.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)
- [skills/hallmark/references/slop-test.md](skills/hallmark/references/slop-test.md)
- [skills/hallmark/references/structure.md](skills/hallmark/references/structure.md)
- [skills/hallmark/references/themes/carnival.md](skills/hallmark/references/themes/carnival.md)
- [skills/hallmark/references/typography.md](skills/hallmark/references/typography.md)
- [skills/hallmark/references/verbs/redesign.md](skills/hallmark/references/verbs/redesign.md)

</details>



This page provides technical definitions for Hallmark-specific terminology, domain concepts, and architectural jargon. It serves as a bridge between high-level design philosophy and the underlying implementation in the skill's logic and the landing page's engine.

## Core Concepts & Jargon

### Archetype
A specific, named implementation of a component slot (e.g., `hero-marquee`, `footer-colophon`). Unlike a generic component, an archetype is a "locked" visual pattern that includes specific typography, layout, and motion signatures defined in the `component-cookbook.md`.
*   **Implementation**: In the landing page, these are stored in `<template>` tags and injected into `.slot` containers by `main.js`.
*   **Code Pointer**: [site/js/main.js:70-91](), [site/css/sections.css:17-21]()

### DNA (Design DNA)
The fundamental stylistic markers extracted from a reference design during a `hallmark study` run. This includes the **Macrostructure**, **Type-pairing**, **Color Anchor**, and **Component Archetypes**.
*   **Implementation**: The `study` verb parses these from HTML/CSS (URL mode) or visual heuristics (Image mode) and can serialize them into a portable `design.md` file.
*   **Code Pointer**: [skills/hallmark/SKILL.md:28-28](), [skills/hallmark/references/verbs/redesign.md:47-125]()

### Macrostructure
The "structural fingerprint" or high-level layout shape of a page (e.g., *Bento Grid*, *Long Document*, *Marquee Hero*). Hallmark prioritizes macrostructure variety over simple color swaps to ensure different briefs result in genuinely different-looking sites.
*   **Implementation**: Every generated page is stamped with its macrostructure in a CSS comment. The skill selects this at Step 2 of the design flow.
*   **Code Pointer**: [skills/hallmark/SKILL.md:13-13](), [skills/hallmark/references/preview-examples.md:10-10]()

### Paper / Ink / Rule / Accent
The semantic naming convention for Hallmark's color tokens.
*   **Paper**: The background/surface color (e.g., `--color-paper`).
*   **Ink**: The primary text color (e.g., `--color-ink`).
*   **Rule**: The color for dividers and hairlines (e.g., `--color-rule`).
*   **Accent**: The brand/action color (e.g., `--color-accent`), strictly limited to < 5% viewport area.
*   **Code Pointer**: [skills/hallmark/references/export-formats.md:18-31](), [site/css/tokens.css:16-25]()

### Slop / AI-Slop
Generic, "on-distribution" design patterns that LLMs default to due to training data bias (e.g., purple-to-blue gradients, centered heroes, 3-column icon grids). Hallmark's primary mission is the "refusal" of these defaults.
*   **Implementation**: Validated via a 58-gate checklist.
*   **Code Pointer**: [skills/hallmark/SKILL.md:11-11](), [skills/hallmark/references/slop-test.md:30-37]()

---

## Technical Data Flow Diagrams

### From Brief to Code (The Generation Pipeline)
This diagram maps the natural language intent to the specific code entities and reference files used to generate a page.

```mermaid
graph TD
  UserBrief["User Brief (Natural Language)"] --> Dispatcher["SKILL.md (Design Flow)"]
  
  subgraph "Logic Space"
    Dispatcher --> SignalDet["Signal Detection (Custom vs Catalog)"]
    SignalDet --> GenreSelect["Genre Selection (editorial, atmospheric, etc.)"]
    GenreSelect --> MacroSelect["Macrostructure Selection (structure.md)"]
  end

  subgraph "Entity Space"
    MacroSelect --> Tokens["tokens.css (CSS Variables)"]
    MacroSelect --> Archetypes["component-cookbook.md (HTML Patterns)"]
    Archetypes --> SlopTest["slop-test.md (58 Gates)"]
  end

  SlopTest --> FinalOutput["Self-Contained HTML/CSS Artifact"]
  
  style UserBrief stroke-dasharray: 5 5
  style FinalOutput stroke-width: 4px
```
**Sources**: [skills/hallmark/SKILL.md:38-38](), [skills/hallmark/references/slop-test.md:1-5](), [skills/hallmark/references/genres/editorial.md:1-13]()

### The Redesign & Study Logic
This diagram illustrates how the `redesign` and `study` verbs interact with the file system and existing codebases.

```mermaid
graph LR
  Target["Target (<target> Path/URL)"] --> VerbCheck{"Verb Type?"}
  
  VerbCheck -- "audit" --> AuditLogic["anti-patterns.md"]
  AuditLogic --> PunchList["Ranked Punch List (No Edits)"]
  
  VerbCheck -- "study" --> DNAExtract["study.md Logic"]
  DNAExtract --> DesignMD["design.md (Portable Tokens)"]
  
  VerbCheck -- "redesign" --> ScopeDet["redesign.md (Step 0: Scope)"]
  ScopeDet -- "Multi-page" --> Systemic["design.md (Consistency)"]
  ScopeDet -- "Single-page" --> Diversified["Diversification Rule"]
  
  Systemic --> CodeEdit["In-place edits / Additive components"]
  Diversified --> CodeEdit
```
**Sources**: [skills/hallmark/SKILL.md:22-28](), [skills/hallmark/references/verbs/redesign.md:15-30]()

---

## Token Taxonomy Table

Hallmark uses a rigid token system to prevent "mid-render improvisation."

| Token Name | Role | Implementation Site |
| :--- | :--- | :--- |
| `--color-paper` | Base background | [site/css/base.css:70-75]() |
| `--color-ink` | Primary text | [site/css/base.css:110-121]() |
| `--color-accent` | Brand signal | [site/css/base.css:187-195]() |
| `--font-display` | Headings | [site/css/base.css:110-121]() |
| `--space-md` | 16px (4pt scale) | [site/css/tokens.css:65-65]() |
| `--rule-hair` | 0.5px divider | [site/css/sections.css:43-43]() |

**Sources**: [skills/hallmark/references/export-formats.md:14-43](), [site/css/tokens.css:14-112]()

---

## Structural Definitions

### The 4-File Stack
The landing page and generated examples follow a specific CSS architecture:
1.  **`tokens.css`**: Defines the `oklch` variables and font stacks. [site/css/tokens.css:1-8]()
2.  **`base.css`**: Standard resets and typography primitives. [site/css/base.css:1-5]()
3.  **`sections.css`**: Layout engine, including the `full-bleed rail` and `slot` system. [site/css/sections.css:1-14]()
4.  **`components.css`**: Theme-aware overrides for specific UI elements.

### Diversification Rule
A mandatory logic gate requiring that sequential generations within the same project must use different **Macrostructures** and **Paper Bands** (Light vs Dark vs Saturated).
*   **Code Pointer**: [skills/hallmark/references/slop-test.md:40-40](), [skills/hallmark/references/preview-examples.md:16-16]()

### Pre-emit Self-Critique
A six-axis scoring system (Philosophy, Hierarchy, Execution, Specificity, Restraint, Variety) that the model must perform on its own plan before writing code.
*   **Code Pointer**: [skills/hallmark/SKILL.md:46-46](), [skills/hallmark/references/slop-test.md:9-24]()

**Sources**: [skills/hallmark/SKILL.md:42-55](), [site/css/sections.css:1-44]()