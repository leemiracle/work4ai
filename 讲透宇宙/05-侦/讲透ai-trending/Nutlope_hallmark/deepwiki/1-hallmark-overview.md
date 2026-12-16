<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 1 Hallmark Overview · fetched 2026-11-19 -->

# Hallmark Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [ROADMAP.md](ROADMAP.md)
- [docs/screenshots/hero-anya.jpg](docs/screenshots/hero-anya.jpg)
- [docs/screenshots/hero-bananastudio.jpg](docs/screenshots/hero-bananastudio.jpg)
- [package.json](package.json)
- [site/_tests/_thumbs/anya.jpg](site/_tests/_thumbs/anya.jpg)
- [site/_tests/_thumbs/bananastudio.jpg](site/_tests/_thumbs/bananastudio.jpg)
- [site/_tests/_thumbs/hyperlane.jpg](site/_tests/_thumbs/hyperlane.jpg)
- [site/_tests/_thumbs/najm.jpg](site/_tests/_thumbs/najm.jpg)

</details>



Hallmark is a design skill designed for AI coding assistants—including **Claude Code**, **Cursor**, and **Codex**—that focuses on generating user interfaces that avoid the "AI-generated" look. It achieves this by moving away from generic templates and instead employing a rigorous design flow that pairs unique macrostructures with a catalog of diverse themes.

[README.md:1-13]()

## Purpose and Scope

Hallmark exists to solve the problem of "on-distribution defaults" in LLM-generated code. Most AI models tend to produce color-swapped versions of the same basic templates. Hallmark introduces a 58-gate validation suite and a diverse architectural library to ensure that two different briefs result in two structurally distinct sites.

[README.md:13-14](), [skills/hallmark/SKILL.md:1-15]()

### Core Value Proposition
| Feature | Description |
| --- | --- |
| **Diversification** | Refuses generic LLM defaults; uses 20+ catalog themes and 21 macrostructures. |
| **Precision** | Employs OKLCH color space and a 4pt spacing scale for high-fidelity craft. |
| **Validation** | Runs a "Slop Test" with 58 gates to catch common AI layout and contrast errors. |
| **Verbs** | Beyond building, it can `audit` existing code, `redesign` structures, or `study` design DNA. |

[README.md:17-25](), [skills/hallmark/references/slop-test.md:1-10]()

## Hallmark Workflow: Natural Language to Code

The following diagram illustrates how Hallmark bridges the gap between a user's natural language brief and the final code entities.

### System Flow: Brief to Stamped HTML
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Brief"] --> B["hallmark build"]
        A --> C["hallmark study"]
    end

    subgraph "Hallmark Skill Logic"
        B --> D["SKILL.md Design Pipeline"]
        D --> E["Macrostructure Selection"]
        D --> F["Theme Application"]
        F --> G["Slop-Test Gates"]
    end

    subgraph "Code Entity Space"
        G --> H["index.html"]
        G --> I["tokens.css"]
        I --> J["--paper / --ink / --accent"]
        H --> K["CSS Fingerprint Stamp"]
    end

    C --> L["DNA Extraction"]
    L --> M["design.md"]
    M --> D
```
Sources: [README.md:17-25](), [package.json:23-31](), [skills/hallmark/SKILL.md:20-50]()

## CLI Verbs and Capabilities

Hallmark operates through four primary verbs that define how the AI interacts with your codebase:

1.  **Build (Default):** Generates new UI from a brief, selecting a macrostructure and theme.
2.  **`hallmark audit <target>`:** Scores existing code against anti-patterns without making edits.
3.  **`hallmark redesign <target>`:** Rebuilds a page's structure while preserving its copy and brand identity.
4.  **`hallmark study <screenshot | URL>`:** Extracts the "DNA" (typography, colors, structure) from existing designs into a portable `design.md`.

For installation and usage details, see [Getting Started & Installation](#1.1).

[README.md:17-25](), [package.json:32-34]()

## System Architecture

The Hallmark codebase is divided into the core skill logic and a demonstration/testing environment.

### Entity Relationship Diagram
```mermaid
erDiagram
    SKILL-MD ||--o{ THEMES-CATALOG : "rotates through"
    SKILL-MD ||--o{ MACROSTRUCTURES : "picks shape"
    SKILL-MD ||--o{ SLOP-TEST : "validates via"
    THEMES-CATALOG ||--|| TOKENS-CSS : "defines variables"
    SITE-EXAMPLES ||--|| TOKENS-CSS : "consumes"
    SITE-MAIN-JS ||--|| ARCHETYPES : "maps themes to"
```
Sources: [package.json:23-25](), [site/main.js:1-20](), [skills/hallmark/SKILL.md:10-40]()

### Key Components
*   **The Skill (`skills/hallmark/`):** Contains `SKILL.md` (the prompt instructions) and `references/` (the rules for typography, color, and layout).
*   **The Site (`site/`):** A single-page application (SPA) that serves as a live demo and theme engine.
*   **Tests (`site/_tests/`):** A suite of 13 generation tests and specific verb tests to ensure output quality.
*   **Docs (`docs/`):** Contains "Recipes" (worked briefs) and screenshot assets.

For future enhancements like `hallmark variant` and image API hooks, see [Roadmap & Future Direction](#1.2).

[package.json:23-25](), [README.md:100-106](), [ROADMAP.md:1-10]()

## Navigation Map

This wiki is organized into the following sections:

*   **[Hallmark Overview](#1)**: High-level introduction and system map.
    *   **[Getting Started & Installation](#1.1)**: Environment setup and CLI verb reference.
    *   **[Roadmap & Future Direction](#1.2)**: Upcoming features and planned architectural changes.
*   **[The Hallmark Skill (SKILL.md)](#2)**: Deep dive into the AI logic, generation pipeline, and validation gates.
*   **[Design System Reference](#3)**: Technical details on tokens, OKLCH color, typography scales, and the component library.
*   **[Landing Page Site (site/)](#4)**: Architecture of the demo site, theme engine, and JavaScript interaction layer.
*   **[Example Implementations](#5)**: Analysis of catalog and custom theme examples.
*   **[Test Suite](#6)**: Overview of generation and verb testing fixtures.
*   **[Recipes & Documentation](#7)**: Library of copy-paste prompts and screenshot assets.
*   **[Glossary](#8)**: Definitions of codebase-specific jargon and abbreviations.

Sources: [README.md:1-113](), [ROADMAP.md:1-40](), [package.json:1-35]()

---

