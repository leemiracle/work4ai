# Page: Hallmark Overview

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

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [site/_tests/_thumbs/anya.jpg](site/_tests/_thumbs/anya.jpg)
- [site/_tests/_thumbs/bananastudio.jpg](site/_tests/_thumbs/bananastudio.jpg)
- [site/_tests/_thumbs/hyperlane.jpg](site/_tests/_thumbs/hyperlane.jpg)
- [site/_tests/_thumbs/najm.jpg](site/_tests/_thumbs/najm.jpg)
- [vercel.json](vercel.json)

</details>



Hallmark is a specialized design skill designed for AI coding assistants such as Claude Code, Cursor, and Codex. Its primary purpose is to generate user interfaces that avoid the "on-distribution" defaults typical of Large Language Models, instead producing high-craft, theme-driven designs that feel bespoke and human-made [README.md:1-13]().

## Installation Environments

Hallmark can be installed automatically via a package manager or manually by placing the skill files into specific directories recognized by various AI harnesses [README.md:94-106]().

### Automated Installation
The simplest way to add Hallmark to a project is via the `skills` CLI:
```bash
npx skills add nutlope/hallmark
```
[README.md:96-98]()

### Manual Installation
For manual setup, the `SKILL.md` file and the `references/` directory must be copied into the harness-specific paths:

| Environment | Target Path | Notes |
| :--- | :--- | :--- |
| **Claude Code** | `~/.claude/skills/hallmark/` | Global skill installation [README.md:102]() |
| **Cursor** | `.cursor/rules/hallmark.mdc` | Use the body of `SKILL.md` without frontmatter [README.md:103]() |
| **Codex** | `~/.codex/skills/hallmark/` | Supports personal or project-scoped (`.codex/`) installs [README.md:104]() |

### Package Manifest (`package.json`)
The `package.json` file defines the skill's entry point and metadata for the harnesses.

- **Entry Point**: `skills/hallmark/SKILL.md` [package.json:24]()
- **References**: `skills/hallmark/references` [package.json:25]()
- **Harnesses**: Explicitly supports `claude-code`, `cursor`, and `codex` [package.json:27-29]()

Sources: [README.md:94-106](), [package.json:1-35]()

---

## The Four Primary CLI Verbs

Hallmark operates through four distinct "verbs" that dictate how the AI interacts with the codebase and design system [README.md:17-24]().

### 1. Default (Build)
The implicit verb used when asking for new UI. The skill analyzes the brief, selects a macrostructure (page shape), applies a specific rule-set (theme or custom), and executes a pre-emit self-critique (the "slop test") [README.md:21]().

### 2. `hallmark audit <target>`
This verb performs a non-destructive analysis of existing code. It scores the target against Hallmark's known anti-patterns and generates a "punch list" of improvements without making any edits to the source [README.md:22]().

### 3. `hallmark redesign <target>`
A destructive transformation verb. It retains the original copy, Information Architecture (IA), and brand elements but completely replaces the structural fingerprint and macrostructure [README.md:23]().

### 4. `hallmark study <screenshot | URL>`
The design extraction pipeline. It analyzes a reference design to extract its "DNA"—including typography pairings, color anchors, and macrostructure—while refusing to create pixel-perfect clones or copies of paid templates [README.md:24]().

### Verb Data Flow & Code Entity Space

The following diagram illustrates how natural language requests are routed to specific code-defined behaviors within the Hallmark skill.

**Diagram: Hallmark Verb Routing**
```mermaid
graph TD
    "User Brief" -- "Default / Build" --> SKILL_MD["SKILL.md (Entry Point)"]
    SKILL_MD --> Pipeline["Design Flow Pipeline"]
    
    "User Command" -- "hallmark audit" --> AuditLogic["audit (Punch-list output)"]
    "User Command" -- "hallmark redesign" --> RedesignLogic["redesign (Fingerprint swap)"]
    "User Command" -- "hallmark study" --> StudyLogic["study (DNA extraction)"]
    
    Pipeline --> SlopTest["Slop-test Gates (57+ validation steps)"]
    RedesignLogic --> SlopTest
    
    subgraph "Code Entity Space"
        SKILL_MD
        SlopTest
    end
    
    subgraph "Natural Language Space"
        "User Brief"
        "User Command"
    end
```
Sources: [README.md:17-24](), [package.json:23-31]()

---

## Development Workflow

Hallmark includes a local development environment for previewing themes and testing generated pages.

### Local Preview Server
The codebase provides a script to serve the `site/` directory, which contains the live demo and the catalog of themes [package.json:33]().

```bash
npm run serve
```
This executes `python3 -m http.server --directory site 4173`, making the Hallmark site available at `http://localhost:4173` [package.json:33]().

### Site Structure
The development site serves as both a marketing tool and a reference implementation for the skill:
- **`site/`**: The root of the Single Page Application (SPA) [package.json:33]().
- **`site/_tests/`**: Contains generated landing pages and smoke tests [README.md:71]().
- **`site/examples/`**: Standalone theme demos used to validate design fidelity [README.md:34-69]().

**Diagram: Development Environment Architecture**
```mermaid
graph LR
    subgraph "Dev Workflow"
        ServeScript["npm run serve"] --> PythonServer["python3 http.server"]
    end

    subgraph "Site Structure (site/)"
        PythonServer --> SiteRoot["site/index.html"]
        SiteRoot --> Tests["site/_tests/ (Validation fixtures)"]
        SiteRoot --> Examples["site/examples/ (Reference implementations)"]
    end

    subgraph "Skill Assets"
        SKILL_MD["skills/hallmark/SKILL.md"]
        Refs["skills/hallmark/references/"]
    end

    SKILL_MD -. "Defines behavior for" .-> Examples
```
Sources: [package.json:32-34](), [README.md:71](), [README.md:32-69]()

---

## Summary of Configuration
The Hallmark skill is configured primarily through its manifest in `package.json` and the logic defined in the `skills/` directory.

| Key | Value | Description |
| :--- | :--- | :--- |
| `name` | `hallmark` | Skill identifier [package.json:2]() |
| `type` | `module` | Uses ES Modules [package.json:19]() |
| `files` | `["skills"]` | Files included in the package [package.json:20-22]() |
| `entry` | `skills/hallmark/SKILL.md` | The main logic entry point for AI [package.json:24]() |

Sources: [package.json:1-35]()

---

# Page: Roadmap & Future Direction

# Roadmap & Future Direction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/screenshots/hero-anya.jpg](docs/screenshots/hero-anya.jpg)
- [docs/screenshots/hero-bananastudio.jpg](docs/screenshots/hero-bananastudio.jpg)

</details>



This page outlines the planned evolution of the Hallmark design skill. The roadmap focuses on closing the gap between AI-generated "slop" and professional-grade design by introducing brand consistency, real-world asset integration, and advanced structural variety.

## Planned Features & Enhancements

The roadmap is categorized into immediate integration goals, next-generation architectural shifts, and long-term vision for AI-assisted design.

### 1. Nanobanana Image API Integration
Current Hallmark implementations often fallback to typography-only designs for image-heavy briefs (e-commerce, food, travel) because the skill currently lacks a direct image generation hook [ROADMAP.md:9-9]().

*   **Implementation:** A first-class hook within the design pipeline that writes a structured image prompt, invokes the Nanobanana API, and wires the returned asset into the build [ROADMAP.md:9-9]().
*   **Data Flow:** Prompt Hash -> API Request -> Ingestion -> Cache -> Injection into `slot--hero`.
*   **Associated Theme:** A new theme, working title **Plate**, specifically tuned for full-bleed photographic compositions [ROADMAP.md:9-9]().

### 2. Brand-First Flow & Multi-Page Coherence
Hallmark currently excels at single-page variety but needs stronger mechanisms for brand consistency across multi-page products [ROADMAP.md:15-15](), [ROADMAP.md:27-27]().

*   **`design.md` Locking:** The skill will generate a brand definition (palette, type system, voice) from a short description and lock these axes into `design.md` [ROADMAP.md:15-15]().
*   **Consistency vs. Variety:**
    *   **Locked Axes:** Typography, color palette, divider language, and token scales.
    *   **Variable Axes:** Heading placement, body composition, and section archetypes [ROADMAP.md:27-27]().

### 3. New CLI Verbs: `variant` and `explain`
To combat the "AI feel" of accepting the first output, Hallmark will introduce verbs that encourage exploration and understanding.

*   **`hallmark variant`**: Produces three structurally distinct versions of the same brief side-by-side, allowing the user to select the best foundation or request a fourth [ROADMAP.md:19-19]().
*   **`hallmark explain`**: A narrative mode where the skill explains its design choices axis-by-axis (e.g., why a specific major third scale was chosen for typography), serving as a pedagogical tool for users [ROADMAP.md:35-35]().

### 4. Technical References & Guidelines
Two new reference documents are planned to guide the AI in specific UI domains:

*   **`data-viz.md`**: A specialized ruleset for analytics. It will prioritize small multiples over dense charts, restrain color to one accent plus neutrals, and ban anti-patterns like 3D donuts or dual-axis line spaghetti [ROADMAP.md:25-25]().
*   **Tactile-Rebellion Reference**: Guidelines for "controlled imperfection," including handmade textures, hand-drawn SVG paths, and subtle typographic jitter (e.g., 0.5° tilts) to create a more human, less "digital-perfect" aesthetic [ROADMAP.md:23-23]().

### 5. Live Preview MCP Server
To close the loop between generation and validation, a Live Preview MCP (Model Context Protocol) server is planned [ROADMAP.md:39-39]().

*   **Workflow:**
    1.  Watch local file changes.
    2.  Render the UI in a headless sandbox.
    3.  Capture a screenshot.
    4.  Feed the screenshot back to the Hallmark `audit` logic for self-critique against the slop test [ROADMAP.md:39-39]().

---

## System Evolution Diagram

The following diagram illustrates how the new components (Nanobanana, `design.md` locking, and MCP Server) integrate into the existing Hallmark execution flow.

**Hallmark Future State Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["User Brief"]
        BrandDesc["Brand Description"]
    end

    subgraph "Code Entity Space"
        Skill[("SKILL.md / Design Flow")]
        DesignMD["design.md (Brand Lock)"]
        NanoAPI["Nanobanana Image API"]
        MCPServer["Live Preview MCP Server"]
        Audit["audit Verb (Slop Test)"]
    end

    BrandDesc -->|Initialize| DesignMD
    Brief --> Skill
    DesignMD -->|Constraint Injection| Skill
    Skill -->|Generate Prompts| NanoAPI
    NanoAPI -->|Inject Assets| Skill
    Skill -->|Emit HTML/CSS| MCPServer
    MCPServer -->|Screenshot| Audit
    Audit -->|Self-Critique Loop| Skill
```
**Sources:** [ROADMAP.md:9-15](), [ROADMAP.md:39-39](), [SKILL.md:1-50]()

---

## Roadmap Implementation Table

| Feature | Target Component | Status | Key Reference |
| :--- | :--- | :--- | :--- |
| **Image Integration** | `hero-enrichment` | Now | [ROADMAP.md:9-9]() |
| **Brand Locking** | `design.md` | Next | [ROADMAP.md:15-15]() |
| **`variant` Verb** | CLI / Pipeline | Next | [ROADMAP.md:19-19]() |
| **Motion Tokens** | `tokens.css` | Next | [ROADMAP.md:17-17]() |
| **Data Viz Rules** | `data-viz.md` | Next | [ROADMAP.md:25-25]() |
| **Local Study** | `study` Verb | Next | [ROADMAP.md:29-29]() |
| **Live Preview** | MCP Server | Later | [ROADMAP.md:39-39]() |

**Sources:** [ROADMAP.md:1-40]()

---

## Logic Bridge: From Brief to Execution

This diagram maps how the proposed `study` enhancement and `variant` logic bridge the gap between user intent and the codebase's internal design logic.

**Logic Bridge: Variant & Study Flow**
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["External URL / Project Path"]
        Requirement["'Make it different'"]
    end

    subgraph "Code Entity Space"
        Study["study Verb (DNA Extraction)"]
        Variant["variant Verb (Structure Logic)"]
        Fingerprint["structural-fingerprint.md"]
        DesignDoc["design.md"]
    end

    Input -->|Mode: Path| Study
    Study -->|Walk Files| DesignDoc
    Requirement --> Variant
    Variant -->|Rotate Axes| Fingerprint
    Fingerprint -->|Emit 3 Versions| Variant
```
**Sources:** [ROADMAP.md:19-21](), [ROADMAP.md:29-29]()

---
**Sources:**
- [ROADMAP.md:1-40]()
- [skills/hallmark/references/microinteractions.md:1-50]()
- [skills/hallmark/references/structure.md:1-50]()

---

# Page: The Hallmark Skill (SKILL.md)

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

# Page: Design Flow Pipeline

# Design Flow Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/hero-enrichment.md](skills/hallmark/references/hero-enrichment.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)
- [skills/hallmark/references/slop-test.md](skills/hallmark/references/slop-test.md)
- [skills/hallmark/references/verbs/redesign.md](skills/hallmark/references/verbs/redesign.md)

</details>



The Hallmark design flow is a structured, 7-step generation pipeline designed to prevent "AI slop"—the generic, templated look typical of LLM-generated frontends. Unlike standard generation which relies on probabilistic defaults, Hallmark enforces **structural variety** and **disciplined constraints** through a series of gates and logic checks [skills/hallmark/SKILL.md:9-14]().

### Pipeline Overview

The pipeline transitions from a natural language brief into a concrete technical implementation by traversing specific decision nodes.

#### Logic Flow: Brief to Implementation
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User Brief / Input"] --> B["Step 1: Pre-flight Scan"]
        B --> C["Step 2: Design-context Gate"]
    end

    subgraph "Logic & Selection Space"
        C --> D{"Step 3: Macrostructure & Theme"}
        D --> E["Step 4: Ruleset Loading"]
        E --> F["Step 5: Hero Enrichment"]
    end

    subgraph "Code Entity Space"
        F --> G["Step 6: Preview Block"]
        G --> H["Step 7: Build & Stamp"]
        H --> I["Slop Test (Validation)"]
    end

    %% Logic associations
    C -- "Extracts" --> C1["Audience / Use / Tone"]
    D -- "Selects" --> D1["Archetype Registry"]
    H -- "Writes" --> H1["tokens.css / main.js"]
    I -- "Calculates" --> I1["P-H-E-S-R-V Scores"]

    Sources: ["skills/hallmark/SKILL.md:57-120", "skills/hallmark/references/slop-test.md:9-24"]
```

---

### Step 1: Pre-flight Scan
The agent scans the current environment to detect existing brand signals. It looks for `tokens.css`, `design.md`, or previous Hallmark logs to ensure continuity or intentional diversification [skills/hallmark/references/verbs/redesign.md:37-44]().
*   **Key Logic:** If a `.hallmark/log.json` exists, the system reads the previous `macrostructure` to ensure the new generation uses a different "structural fingerprint" [skills/hallmark/references/slop-test.md:40-41]().

### Step 2: Design-context Gate (Audience/Use/Tone)
The brief is mapped to a **Genre** (Editorial, Modern-Minimal, Atmospheric, or Playful).
*   **Editorial** is the "silent default" for content-led briefs [skills/hallmark/references/genres/editorial.md:5-9]().
*   **Modern-Minimal** is triggered by SaaS or enterprise signals.
*   **Atmospheric** is for high-end brand or "vibey" landing pages.
*   **Playful** is for consumer-facing, high-energy products.

### Step 3: Macrostructure & Theme Selection
The system selects one of 21 named page shapes (e.g., `Bento Grid`, `Long Document`, `Marquee Hero`) and one of 20 catalog themes [skills/hallmark/SKILL.md:38-39]().
*   **Custom Branch:** If the brief contains specific creative signals (e.g., naming a specific OKLCH value or a multi-attribute vibe), the system bypasses the catalog for a `custom-theme` [skills/hallmark/SKILL.md:38-39]().

### Step 4: Ruleset Loading
Based on the selected Genre and Theme, specific constraints are loaded. For example, if `Editorial` is chosen, the system loads rules that ban pill-rounded buttons with gradients and enforce asymmetric layouts [skills/hallmark/references/genres/editorial.md:35-45]().

### Step 5: Hero Enrichment
The system decides if the page needs visual media. It follows a **Tiered Hierarchy** [skills/hallmark/references/hero-enrichment.md:43-52]():
*   **Tier 0:** Typography only (The strongest fail-state).
*   **Tier A:** Custom-built CSS art.
*   **Tier B:** Hand-built SVG.
*   **Tier E:** Lottie (Last resort).

### Step 6: Preview Block
Before generating code, Hallmark emits a summary block for the user. This ensures the "DNA" of the page is correct before the expensive token generation begins.
*   **Format:** Includes Macrostructure, Theme, Enrichment Tier, and Slop Test status [skills/hallmark/references/preview-examples.md:7-16]().

### Step 7: Build, Stamp, & Slop Test
The final code is generated. Every Hallmark file must include a **Stamp** in the CSS header and a **Pre-emit Self-critique** score [skills/hallmark/SKILL.md:46-47]().

#### System Entity Mapping
The following diagram maps the logical steps to the specific code entities and files that govern them.

```mermaid
graph LR
    subgraph "Decision Logic"
        P1["Pre-flight Scan"] --> S1["SKILL.md"]
        P2["Context Gate"] --> G1["genres/*.md"]
    end

    subgraph "Implementation Entities"
        S1 -- "invokes" --> V1["audit / redesign / study"]
        G1 -- "configures" --> T1["tokens.css"]
        T1 -- "defines" --> C1["OKLCH Variables"]
        V1 -- "writes" --> L1[".hallmark/log.json"]
    end

    subgraph "Validation"
        L1 --> ST["slop-test.md"]
        ST -- "enforces" --> G6["Gate 6: Hero Shape"]
        ST -- "enforces" --> G22["Gate 22: Zero Chroma"]
    end

    Sources: ["skills/hallmark/SKILL.md:23-28", "skills/hallmark/references/slop-test.md:35-63", "skills/hallmark/references/verbs/redesign.md:45-120"]
```

### The Slop Test (Validation Gate)
The final stage of the pipeline is a 58-gate validation suite. The agent must verify that the output does not contain "tells" of AI generation, such as:
1.  **Gate 6:** Centred-everything heroes (Banned) [skills/hallmark/references/slop-test.md:35]().
2.  **Gate 7:** Pure `#000` or `#fff` base colors (Banned, except in modern-minimal) [skills/hallmark/references/slop-test.md:36-37]().
3.  **Gate 46:** Invented metrics like "+47% conversion" (Banned) [skills/hallmark/SKILL.md:48-49]().

### Pre-emit Self-Critique (P-H-E-S-R-V)
Before the final emit, the system scores itself 1–5 on six axes:
*   **Philosophy (P):** Is there a clear "why"?
*   **Hierarchy (H):** Can the reader distinguish importance in 2 seconds?
*   **Execution (E):** Are details like rule weights and contrast in spec?
*   **Specificity (S):** Does it look like *this* brief, or a generic one?
*   **Restraint (R):** Has unnecessary decoration been removed?
*   **Variety (V):** Does it differ from previous outputs in the project?

Any score **< 3** triggers an automatic revision pass [skills/hallmark/references/slop-test.md:9-24]().

**Sources:**
*   [skills/hallmark/SKILL.md:1-120]()
*   [skills/hallmark/references/slop-test.md:1-76]()
*   [skills/hallmark/references/genres/editorial.md:1-73]()
*   [skills/hallmark/references/hero-enrichment.md:1-105]()
*   [skills/hallmark/references/preview-examples.md:1-50]()
*   [skills/hallmark/references/verbs/redesign.md:1-120]()

---

# Page: Genres & Themes Catalog

# Genres & Themes Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/custom-theme.md](skills/hallmark/references/custom-theme.md)
- [skills/hallmark/references/genres/atmospheric.md](skills/hallmark/references/genres/atmospheric.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/genres/modern-minimal.md](skills/hallmark/references/genres/modern-minimal.md)
- [skills/hallmark/references/genres/playful.md](skills/hallmark/references/genres/playful.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)
- [skills/hallmark/references/themes/cobalt.md](skills/hallmark/references/themes/cobalt.md)
- [skills/hallmark/references/themes/lumen.md](skills/hallmark/references/themes/lumen.md)

</details>



This page details the classification and implementation of Hallmark's visual identity system. Hallmark avoids the "AI-generated" look by enforcing structural and visual variety through a hierarchy of four **Genres** and a rotating catalog of **20 Named Themes**. This system ensures that two different briefs result in distinct sites rather than color-swaps of a single template [skills/hallmark/SKILL.md:13-13]().

## The Genre System

Genres are high-level aesthetic classifications triggered by signals in the user's brief. Each genre possesses its own ruleset for typography, layout, motion, and component archetypes [skills/hallmark/references/genres/editorial.md:1-5]().

### Genre Classification Table

| Genre | Target Audience / Use Case | Canonical Themes | Key Characteristics |
| :--- | :--- | :--- | :--- |
| **Editorial** | Portfolios, manifestos, agency sites, brand stories. The "silent default." | `Specimen`, `Newsprint`, `Atelier`, `Garden`, `Riso`, `Editorial` | Asymmetric layouts, hairlines, generous whitespace, serif body text [skills/hallmark/references/genres/editorial.md:11-23](). |
| **Modern-Minimal** | SaaS, Enterprise, API platforms, Dev tools (Stripe/Linear school). | `Coral`, `Cobalt` | Monochrome/restrained accents, Geist/Inter sans, pill CTAs, two-column heroes [skills/hallmark/references/genres/modern-minimal.md:1-15](). |
| **Atmospheric** | AI tools, creative products, late-night apps, cinematic vibes. | `Bloom`, `Midnight`, `Terminal`, `Aurora`, `Lumen` | Dark canvas, radial blooms, confident sans display, centered heroes [skills/hallmark/references/genres/atmospheric.md:1-15](). |
| **Playful** | Consumer apps, onboarding, family/kids, community-led sites. | `Hum` | Rounded surfaces, soft shadows, multi-accent palettes, hover-responsive motion [skills/hallmark/references/genres/playful.md:1-15](). |

**Sources:** [skills/hallmark/references/genres/editorial.md:1-62](), [skills/hallmark/references/genres/modern-minimal.md:1-59](), [skills/hallmark/references/genres/atmospheric.md:1-57](), [skills/hallmark/references/genres/playful.md:1-58]()

---

## The 20-Theme Catalog

Themes are fixed combinations of **Paper Band** (background), **Display Style** (typography), and **Accent Hue**. Themes rotate according to diversification rules to prevent repetition [skills/hallmark/references/custom-theme.md:9-9]().

### Theme Implementation Mapping
The following diagram bridges the natural language "Theme" concept to the CSS and configuration entities in the codebase.

**Diagram: Theme-to-Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["User Brief: 'Build a dev tool'"]
        Vibe["Vibe: 'Technical, cool'"]
    end

    subgraph "Logic & Dispatch (SKILL.md)"
        Step1["Step 1: Signal Detection"]
        Step2["Step 2.6: Theme Selection"]
        Diversification["Diversification Rule (Rotation)"]
    end

    subgraph "Code Entity Space (site/css/tokens.css)"
        ThemeData["[data-theme='cobalt']"]
        PaperToken["--color-paper: oklch(98.5% 0.004 250)"]
        AccentToken["--color-accent: oklch(58% 0.20 256)"]
        FontToken["--font-display: 'Space Grotesk'"]
    end

    Brief --> Step1
    Vibe --> Step1
    Step1 --> Step2
    Step2 --> Diversification
    Diversification --> ThemeData
    ThemeData --> PaperToken
    ThemeData --> AccentToken
    ThemeData --> FontToken
```
**Sources:** [skills/hallmark/SKILL.md:38-38](), [skills/hallmark/references/themes/cobalt.md:32-48](), [skills/hallmark/references/custom-theme.md:9-12]()

### Highlighted Catalog Entries

*   **Cobalt:** The "API-live" technical register. Uses cool-white paper, electric cobalt accents, and Space Grotesk typography. Features a working `⌘K` command palette [skills/hallmark/references/themes/cobalt.md:1-7]().
*   **Lumen:** Premium AI-tool register. Built around a "hand-engineered apparatus" (SVG/CSS object) rather than a glowing orb. It features two "Palette Drops": **Night Foundry** (emission physics) and **Day Foundry** (refraction physics) [skills/hallmark/references/themes/lumen.md:1-7]().
*   **Hum:** The "post-Brilliant" alive register. The only rounded-sans multi-accent theme. It allows higher chroma and spring-overshoot motion [skills/hallmark/references/genres/playful.md:11-13]().

---

## Custom Theme Fallback Protocol

Hallmark uses a "Custom" branch only when specific creative-intent signals are detected in the brief. This prevents the model from defaulting to generic LLM aesthetics while allowing for brand-specific requests [skills/hallmark/references/custom-theme.md:1-5]().

### Custom Route Trigger Signals
The custom route fires if the user:
1.  Explicitly asks for "custom" or "unique" designs [skills/hallmark/references/custom-theme.md:20-20]().
2.  Provides a specific hex/OKLCH brand color [skills/hallmark/references/custom-theme.md:21-21]().
3.  Describes a multi-attribute vibe that the 20 catalog themes cannot satisfy [skills/hallmark/references/custom-theme.md:22-22]().
4.  Requests a **Bespoke** depth where the structure itself must be designed from first principles [skills/hallmark/references/custom-theme.md:50-52]().

### Data Flow: Custom Theme Generation
This diagram illustrates the "Tuned" vs "Bespoke" logic paths within the `custom-theme.md` protocol.

**Diagram: Custom Theme Logic Flow**
```mermaid
graph TD
    subgraph "Input Layer"
        Signal["Step 1 Trigger Signal"]
        FollowUp["One Follow-up Question: 'Describe Vibe'"]
    end

    subgraph "Decision Logic (references/custom-theme.md)"
        DepthCheck{"Structural Ask?"}
        Tuned["Tuned Route: Palette + Pairing only"]
        Bespoke["Bespoke Route: New Structure + Composition"]
    end

    subgraph "Output Constraint (The Floor)"
        SlopTest["Universal Slop-Test Gates"]
        OKLCH["OKLCH Palette Discipline"]
        FontBan["Font Ban-List (Gate 1)"]
    end

    Signal --> FollowUp
    FollowUp --> DepthCheck
    DepthCheck -- "No" --> Tuned
    DepthCheck -- "Yes" --> Bespoke
    Tuned --> SlopTest
    Bespoke --> SlopTest
    SlopTest --> OKLCH
    SlopTest --> FontBan
```
**Sources:** [skills/hallmark/references/custom-theme.md:16-32](), [skills/hallmark/references/custom-theme.md:50-68]()

---

## Diversification & Rotation Rules

To maintain variety, Hallmark tracks the "DNA" of generated pages in a diversification log.

*   **Rotation Rule:** The model must rotate among themes within the selected genre. For example, two consecutive `atmospheric` builds must not both use `Midnight` [skills/hallmark/references/genres/atmospheric.md:11-11]().
*   **Lumen Drop Rule:** Two consecutive `Lumen` builds must alternate between `Night Foundry` and `Day Foundry` unless the brief strongly signals one over the other [skills/hallmark/references/themes/lumen.md:58-61]().
*   **Paper Band Variation:** Diversification must occur across the "Paper Band" (e.g., light-cool vs pure-white vs warm-grey) and accent hue [skills/hallmark/references/preview-examples.md:27-28]().

**Sources:** [skills/hallmark/SKILL.md:38-38](), [skills/hallmark/references/preview-examples.md:27-49](), [skills/hallmark/references/themes/lumen.md:58-64]()

---

# Page: Macrostructures

# Macrostructures

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/macrostructures.md](skills/hallmark/references/macrostructures.md)
- [skills/hallmark/references/macrostructures/04-stat-led.md](skills/hallmark/references/macrostructures/04-stat-led.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)

</details>



Macrostructures are the foundational "page shapes" that define the structural fingerprint of a Hallmark-generated site. Unlike traditional templates that merely swap colors, macrostructures dictate heading placement, body composition, divider language, button voice, image treatment, and reveal patterns [skills/hallmark/references/macrostructures.md:1-3]().

The system utilizes 21 named macrostructures to ensure that two pages generated for different briefs feel like entirely different sites rather than color-swaps of the same layout [skills/hallmark/SKILL.md:11-13]().

## The 21 Named Shapes

Hallmark categorizes layouts into 21 distinct structural fingerprints. When the brief is vague, the system prioritizes the first ten "strong" shapes [skills/hallmark/references/macrostructures.md:11-12]().

### Core Index
| ID | Name | Primary Characteristic |
| :--- | :--- | :--- |
| 01 | **Bento Grid** | Modular blocks of varying sizes in an irregular grid [skills/hallmark/references/macrostructures.md:29](). |
| 02 | **Long Document** | Continuous prose with inline section heads; reads like a journal or memo [skills/hallmark/references/macrostructures.md:30](). |
| 03 | **Marquee Hero** | A single bold statement or visual fills the entire viewport above the fold [skills/hallmark/references/macrostructures.md:31](). |
| 04 | **Stat-Led** | Hero is a giant numeric display (tabular figures) paired with a worded headline [skills/hallmark/references/macrostructures/04-stat-led.md:1-5](). |
| 05 | **Workbench** | Guided tour of the app using product screenshots in frames [skills/hallmark/references/macrostructures.md:33](). |
| 06 | **Conversational FAQ** | Bold questions and brief answers, often using collapsible accordions [skills/hallmark/references/macrostructures.md:34](). |
| 07 | **Manifesto** | Polemical large type with "declaration energy" and political-poster aesthetics [skills/hallmark/references/macrostructures.md:35](). |
| 08 | **Photographic** | Single huge image dominates each fold; text is small annotation [skills/hallmark/references/macrostructures.md:36](). |
| 09 | **Quote-Led** | Hero is a pull-quote with attribution, leading with social proof [skills/hallmark/references/macrostructures.md:37](). |
| 10 | **Specimen** | Numbered left-margin labels, huge serif display, and asymmetric spans [skills/hallmark/references/macrostructures.md:38](). |

*Note: Structures 11–21 cover specialized cases like Catalogues, Letters, Narrative Workflows, and Component Playgrounds [skills/hallmark/references/macrostructures.md:39-49]().*

### Structural Implementation: Stat-Led (Example)
The `Stat-Led` macrostructure enforces specific HTML patterns and CSS behaviors:
- **Heading:** Numeric display (8–12rem) using `tnum` (tabular numbers) [skills/hallmark/references/macrostructures/04-stat-led.md:5]().
- **Requirement:** The lead figure must never stand alone; it must be paired with a worded line to pass slop-test gate 46 [skills/hallmark/references/macrostructures/04-stat-led.md:16]().
- **Motion:** A number-tick reveal that counters from 0 to the target over ~500ms [skills/hallmark/references/macrostructures/04-stat-led.md:10]().

**Sources:** [skills/hallmark/references/macrostructures.md:25-50](), [skills/hallmark/references/macrostructures/04-stat-led.md:1-32]()

## Diversification & Selection Logic

Hallmark employs a mandatory diversification rule to prevent repetitive outputs within the same project.

1.  **Audit:** The system scans the target codebase for existing Hallmark stamps: `/* Hallmark · macrostructure: <name> · ... */` [skills/hallmark/references/macrostructures.md:7-9]().
2.  **Exclusion:** If a previous macrostructure is found, the current generation *must* pick a different one [skills/hallmark/references/macrostructures.md:9]().
3.  **Genre Alignment:** Macrostructures are filtered by genre. For example, the `editorial` genre favors `Specimen`, `Newsprint`, and `Manifesto` [skills/hallmark/references/genres/editorial.md:11-15]().

### Selection Pipeline
Title: "Macrostructure Selection Pipeline"
```mermaid
graph TD
    "START[User Brief]" --> "SIGNAL[Signal Detection]"
    "SIGNAL" --> "SCAN[Scan Existing Files]"
    "SCAN" --> "EXTRACT[Find /* Hallmark · macrostructure: Name */]"
    "EXTRACT" --> "FILTER[Exclude Previous Names]"
    "FILTER" --> "GENRE[Apply Genre Constraints]"
    "GENRE" --> "PICK[Final Macrostructure Selection]"
    "PICK" --> "ENRICH[Apply Hero Polish HP1-HP4]"
```
**Sources:** [skills/hallmark/SKILL.md:38-40](), [skills/hallmark/references/macrostructures.md:7-12]()

## Hero Polish Patterns (HP1–HP4)

Macrostructures can be augmented with one optional **polish pattern**. These are structural enhancements to layout, typography, or motion [skills/hallmark/references/macrostructures.md:13-15]().

| Code | Pattern Name | Description |
| :--- | :--- | :--- |
| **HP1** | Vertical-rail | Layout anchored by a persistent vertical line or margin element. |
| **HP2** | Marquee-overflow | Content or typography that bleeds intentionally off the edge of the viewport. |
| **HP3** | Cursor-spotlight | Interactive light-follow or focus effect tied to mouse movement. |
| **HP4** | Decorative-numeral | Large, low-contrast background numerals used as structural anchors. |

**Rule:** A hero may carry one enrichment archetype (E1–E8) and one polish pattern (HP1–HP4), but never two polish patterns simultaneously [skills/hallmark/references/macrostructures.md:17]().

**Sources:** [skills/hallmark/references/macrostructures.md:13-18]()

## Implied Archetypes (Nav & Footer)

Each macrostructure implies a specific **Navigation (N#)** and **Footer (Ft#)** archetype. These are not optional chrome but are considered part of the page's "shape" [skills/hallmark/references/macrostructures.md:19-21]().

### Editorial Genre Mapping
In the `editorial` genre, the following mappings are standard:
- **Default Nav:** `N6 Newspaper masthead` (full-width, large centered wordmark, double-rule below) [skills/hallmark/references/genres/editorial.md:58]().
- **Default Footer:** `Ft1 Mast-headed` (wordmark anchors a single horizontal band) [skills/hallmark/references/genres/editorial.md:60]().
- **Banned:** `N5 Floating pill` and `Ft8 Marquee scroll` are prohibited in editorial contexts [skills/hallmark/references/genres/editorial.md:62]().

### Code Mapping: Macrostructure to Archetypes
Title: "Archetype Association Map"
```mermaid
graph LR
    subgraph "Macrostructure (e.g., 02-Long-Document)"
        "MD[macrostructure: Long Document]"
    end

    subgraph "Navigation Archetypes (SKILL.md § 5)"
        "N6[N6: Newspaper Masthead]"
        "N9[N9: Edge-aligned Minimal]"
    end

    subgraph "Footer Archetypes (SKILL.md § 5)"
        "FT1[Ft1: Mast-headed]"
        "FT4[Ft4: Dense Colophon]"
    end

    "MD" -- "Default for Editorial" --> "N6"
    "MD" -- "Alternative" --> "N9"
    "MD" -- "Default" --> "FT1"
    "MD" -- "Long-form Variant" --> "FT4"
```
**Sources:** [skills/hallmark/references/genres/editorial.md:56-64](), [skills/hallmark/references/macrostructures.md:19-21]()

## Implementation Stamp

Every output must include a CSS comment header that documents the macrostructure and associated archetypes for future diversification scans:

```css
/* Hallmark · genre: editorial · macrostructure: Stat-Led · enrichment: Tier-A · nav: N6 · footer: Ft1 */
```
**Sources:** [skills/hallmark/references/genres/editorial.md:68-72](), [skills/hallmark/SKILL.md:46]()

---

# Page: Slop-Test & Validation Gates

# Slop-Test & Validation Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [site/examples/custom-01/styles.css](site/examples/custom-01/styles.css)
- [site/examples/custom-02/styles.css](site/examples/custom-02/styles.css)
- [site/examples/custom-03/styles.css](site/examples/custom-03/styles.css)
- [site/examples/custom-04/styles.css](site/examples/custom-04/styles.css)
- [site/examples/custom-05/styles.css](site/examples/custom-05/styles.css)
- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/anti-patterns.md](skills/hallmark/references/anti-patterns.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)
- [skills/hallmark/references/slop-test.md](skills/hallmark/references/slop-test.md)
- [skills/hallmark/references/verbs/redesign.md](skills/hallmark/references/verbs/redesign.md)

</details>



The Hallmark validation suite is a 58-gate pre-emit checklist designed to strip away "AI tells"—the predictable patterns, layouts, and micro-interactions that signal generated content. This system ensures structural variety, typographic discipline, and implementation safety before any code is delivered to the user.

## Pre-emit Self-Critique (Six Axes)

Before the granular 58-gate sweep, the system performs a high-level "Six-Axis Self-Critique." Each axis is scored from 1–5. Any score below **3** triggers an immediate revision pass before the gates are even evaluated [skills/hallmark/references/slop-test.md:9-13]().

| Axis | Goal | Code Identification |
| :--- | :--- | :--- |
| **Philosophy** | Clear intent/positioning beyond just a layout. | `P` |
| **Hierarchy** | Instant clarity of primary vs. tertiary elements. | `H` |
| **Execution** | Precision in rule weights, contrast, and wrap. | `E` |
| **Specificity** | Does it look like *this* brief specifically? | `S` |
| **Restraint** | Removal of redundancy and "padding-for-padding's-sake." | `R` |
| **Variety** | Structural distance from previous outputs. | `V` |

The resulting scores are stamped at the top of the generated file: `/* Hallmark · pre-emit critique: P5 H4 E5 S4 R5 V5 */` [skills/hallmark/references/slop-test.md:24]().

**Sources:** [skills/hallmark/references/slop-test.md:9-24](), [site/examples/custom-03/styles.css:1-2]()

---

## The 58-Gate Validation Suite

The suite consists of universal gates and genre-specific overrides. A failure in any gate requires a "no" answer to pass [skills/hallmark/references/slop-test.md:1-5]().

### Critical Visual Gates
*   **Gate 6: Hero Shape (Centred-everything).** Rejects heroes where the eyebrow, title, lede, and CTA are all stacked on a single centre axis. At least two elements must break alignment [skills/hallmark/references/slop-test.md:35]().
*   **Gate 2: Gradient Headlines.** Bans `background-clip: text` gradients (e.g., purple-to-blue) which are the "single most-recognised AI aesthetic" [skills/hallmark/references/slop-test.md:31](), [skills/hallmark/references/anti-patterns.md:11-15]().
*   **Gate 7: Pure Black/White.** Bans `#000` or `#fff` as base colours (except in `modern-minimal`). Neutrals must be tinted toward the anchor hue [skills/hallmark/references/slop-test.md:36-37](), [skills/hallmark/references/slop-test.md:63]().

### Implementation & Safety Gates
*   **Gate 34: Overflow-x.** Requires `overflow-x: clip` on both `html` and `body` to prevent horizontal scrolling "slop" [skills/hallmark/SKILL.md:54-55]().
*   **Gates 40–41: Contrast.** Enforces APCA Lc 60 for body text and Lc 45 for large display text. It specifically checks for "thin-font-on-dark" failures [skills/hallmark/references/slop-test.md:104-108]().
*   **Gate 48: Mid-render Improvisation.** Every color and font must reference a token (e.g., `var(--color-accent)`). Inline hex/RGB values are banned [skills/hallmark/SKILL.md:50-51]().
*   **Gate 54: Eyebrow Collision.** Specifically checks that section headers (Eyebrow + Title) are vertically stacked or correctly spaced to avoid visual "clutter" [site/examples/custom-05/styles.css:56-57]().

**Sources:** [skills/hallmark/references/slop-test.md:1-110](), [skills/hallmark/SKILL.md:42-55](), [skills/hallmark/references/anti-patterns.md:1-98]()

---

## Redesign Verb: Scope Detection Logic

When the `hallmark redesign` verb is invoked, the system first determines the **Scope** to decide between "Variety" (for new pages) and "Consistency" (for existing apps) [skills/hallmark/references/verbs/redesign.md:15-17]().

### Logic Flow: Single vs. Multi-Page
The system checks for specific signals to branch its behavior:

1.  **Multi-Page Signals:** If the target is a directory, a glob (e.g., `**/*.tsx`), names multiple files, or uses terms like "the whole site" [skills/hallmark/references/verbs/redesign.md:19-25]().
2.  **Behavior:** In multi-page mode, it creates a `design.md` file to "lock" the design system, ensuring consistency across all pages instead of using the default diversification rule [skills/hallmark/references/verbs/redesign.md:31-47]().

### Data Flow Diagram: Redesign Logic
Title: Redesign Scope Detection and Execution
```mermaid
graph TD
    subgraph "Natural Language Space"
    Input["User Prompt: 'hallmark redesign ./src'"]
    Mood["--mood Signal"]
    end

    subgraph "Code Entity Space"
    RedesignVerb["hallmark redesign"]
    DetectScope["Step 0: Detect scope first"]
    SinglePage["Single-page flow"]
    MultiPage["Multi-page flow"]
    DesignMD["design.md (Source of Truth)"]
    SlopTest["Slop-Test (58 Gates)"]
    end

    Input --> RedesignVerb
    RedesignVerb --> DetectScope
    DetectScope -- "Target is directory/glob" --> MultiPage
    DetectScope -- "Target is single file" --> SinglePage
    
    MultiPage --> DesignMD
    DesignMD --> SinglePage
    SinglePage --> SlopTest
```
**Sources:** [skills/hallmark/references/verbs/redesign.md:1-47](), [skills/hallmark/SKILL.md:27]()

---

## The "Anti-AI" Validation Flow

This diagram illustrates how a raw generation is processed through the validation gates before being emitted as a final artifact.

Title: Pre-Emit Validation Pipeline
```mermaid
graph LR
    subgraph "Natural Language Space"
    Brief["User Brief"]
    end

    subgraph "Code Entity Space"
    DesignFlow["Design flow pipeline"]
    Critique["Pre-emit self-critique (Six Axes)"]
    Revision["Revision Pass"]
    GateSweep["58-Gate Sweep"]
    Universal["Universal Gates (1-21)"]
    GenreScoped["Genre-Scoped Gates (22-58)"]
    Stamp["Hallmark Stamp Comment"]
    end

    Brief --> DesignFlow
    DesignFlow --> Critique
    Critique -- "Score < 3" --> Revision
    Revision --> Critique
    Critique -- "Score >= 3" --> GateSweep
    
    GateSweep --> Universal
    GateSweep --> GenreScoped
    
    Universal -- "Fail" --> Revision
    GenreScoped -- "Fail" --> Revision
    
    Universal -- "Pass" --> Stamp
    GenreScoped -- "Pass" --> Stamp
```
**Sources:** [skills/hallmark/references/slop-test.md:1-24](), [skills/hallmark/SKILL.md:43-46](), [skills/hallmark/references/genres/editorial.md:66-72]()

---

## Genre-Specific Gate Overrides

Validation gates often change behavior based on the active `Genre`.

| Genre | Key Gate Overrides | Source |
| :--- | :--- | :--- |
| **Editorial** | Bans glassmorphism; requires asymmetric layouts; bans pure black/white paper. | [skills/hallmark/references/genres/editorial.md:37-45]() |
| **Atmospheric** | Allows radial gradients on backgrounds (but never on text); allows up to 20-30% accent footprint. | [skills/hallmark/references/slop-test.md:31](), [skills/hallmark/references/slop-test.md:64]() |
| **Modern-Minimal** | Allows pure `#fff` paper; allows zero-chroma (pure grey) neutrals. | [skills/hallmark/references/slop-test.md:36](), [skills/hallmark/references/slop-test.md:63]() |
| **Playful** | Allows centered heroes when the canvas is the primary design element. | [skills/hallmark/references/slop-test.md:35]() |

**Sources:** [skills/hallmark/references/slop-test.md:5-7](), [skills/hallmark/references/genres/editorial.md:1-45]()

---

# Page: Verb Reference: audit, redesign & study

# Verb Reference: audit, redesign & study

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [docs/recipes.md](docs/recipes.md)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/verbs/audit/audit-report.md](site/_tests/verbs/audit/audit-report.md)
- [site/_tests/verbs/audit/input.html](site/_tests/verbs/audit/input.html)
- [site/_tests/verbs/audit/notes.md](site/_tests/verbs/audit/notes.md)
- [site/_tests/verbs/redesign/input.html](site/_tests/verbs/redesign/input.html)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)
- [skills/hallmark/references/slop-test.md](skills/hallmark/references/slop-test.md)
- [skills/hallmark/references/verbs/redesign.md](skills/hallmark/references/verbs/redesign.md)

</details>



This page provides a technical reference for the three non-default Hallmark verbs: `audit`, `redesign`, and `study`. While the default `build` verb focuses on generation from scratch, these secondary verbs handle evaluation, structural overhaul, and DNA extraction from external references.

### Verb Interaction Map

The following diagram illustrates how these verbs interact with the Hallmark design system and the project codebase.

**Hallmark Verb Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt / Brief"]
        ReferenceImage["Screenshot / URL"]
    end

    subgraph "Code Entity Space"
        Audit["hallmark audit"]
        Redesign["hallmark redesign"]
        Study["hallmark study"]
        
        SlopTest["slop-test.md"]
        AntiPatterns["anti-patterns.md"]
        Macrostructures["macrostructures.md"]
        DesignMD["design.md (Lockfile)"]
        
        InputHTML["input.html"]
        OutputReport["audit-report.md"]
        OutputHTML["output.html"]
    end

    UserPrompt --> Audit
    InputHTML --> Audit
    Audit -- "evaluates against" --> AntiPatterns
    Audit -- "evaluates against" --> SlopTest
    Audit --> OutputReport

    UserPrompt --> Redesign
    InputHTML --> Redesign
    Redesign -- "checks for" --> DesignMD
    Redesign -- "swaps" --> Macrostructures
    Redesign --> OutputHTML

    ReferenceImage --> Study
    Study -- "extracts DNA to" --> OutputHTML
    Study -- "consults" --> Macrostructures
```
**Sources:** [skills/hallmark/references/verbs/redesign.md:1-30](), [site/_tests/verbs/audit/notes.md:1-12](), [site/_tests/verbs/study/notes.md:1-18]()

---

## 1. `hallmark audit`

The `audit` verb is a read-only evaluation tool. It scores an existing file against Hallmark's design system without making any modifications [site/_tests/verbs/audit/notes.md:7-12]().

### Implementation & Data Flow
- **Input:** A target HTML/CSS file (e.g., `input.html`) [site/_tests/verbs/audit/audit-report.md:1-3]().
- **Logic:** The skill loads `anti-patterns.md` and `slop-test.md` to identify "tells" that signal AI-generated or low-quality UI [site/_tests/verbs/audit/notes.md:14-19]().
- **Output:** A Markdown punch-list (`audit-report.md`) categorized by severity: **Critical**, **Major**, and **Minor** [site/_tests/verbs/audit/audit-report.md:13-43]().

### Key Validation Gates
| Category | Example Finding | Code Reference |
| :--- | :--- | :--- |
| **Structural** | AI-default "Hero + 3-equal-cards" fingerprint | [site/_tests/verbs/audit/audit-report.md:19]() |
| **Visual** | Purple-to-blue text gradients or pure #000/#fff bases | [site/_tests/verbs/audit/audit-report.md:21-22]() |
| **Interaction** | `transition: all` or missing `:focus-visible` states | [site/_tests/verbs/audit/audit-report.md:29-41]() |

**Sources:** [site/_tests/verbs/audit/audit-report.md:1-57](), [skills/hallmark/references/slop-test.md:1-40]()

---

## 2. `hallmark redesign`

The `redesign` verb performs a structural overhaul of existing content. It distinguishes between single-page diversification and multi-page consistency [skills/hallmark/references/verbs/redesign.md:1-4]().

### Scope Detection
Before emitting code, the skill executes a **Step 0 · Detect scope** pass [skills/hallmark/references/verbs/redesign.md:15-18]():
- **Multi-page signals:** Target is a directory, a glob (e.g., `**/*.tsx`), or the user mentions "the whole site" [skills/hallmark/references/verbs/redesign.md:19-24]().
- **Single-page signals:** Target is a specific file with no broader project context [skills/hallmark/references/verbs/redesign.md:27]().

### Multi-page Consistency & `design.md`
In multi-page mode, Hallmark suppresses its default diversification rule. Instead of varying macrostructures, it creates a `design.md` lockfile at the project root to ensure consistency [skills/hallmark/references/verbs/redesign.md:31-48]().

**Multi-page Redesign Pipeline**
```mermaid
sequenceDiagram
    participant CLI as hallmark redesign
    participant FS as File System
    participant DMD as design.md (Lockfile)
    
    CLI->>FS: Walk target directory
    CLI->>FS: Detect existing tokens.css / Tailwind config
    CLI->>DMD: Create/Read design.md
    Note over DMD: Locks Genre, Theme (OKLCH),<br/>Typography, and CTA voice.
    CLI->>FS: Emit redesigns following design.md
```
**Sources:** [skills/hallmark/references/verbs/redesign.md:31-120]()

---

## 3. `hallmark study`

The `study` verb implements a DNA extraction pipeline. It analyzes a reference (screenshot or URL) to extract structural principles rather than pixel-cloning [docs/study-examples.md:1-6]().

### DNA Extraction Pipeline
1. **Refusal Heuristics:** The skill checks if the reference is a paid template marketplace listing or a copy-protected portfolio. If so, it refuses to proceed [site/_tests/verbs/study/notes.md:13]().
2. **Vision Pass:** Extracts 10 structured fields including **Surface lightness band**, **Accent hue band**, and **Density verdict** [site/_tests/verbs/study/notes.md:14]().
3. **Diagnosis Report:** Returns the extracted macrostructure, archetypes, and identifies "anti-patterns to NOT carry over" (e.g., fixing poor contrast or slow transitions found in the source) [site/_tests/verbs/study/notes.md:15]().
4. **Build:** Produces output stamped with `studied: yes` and `DNA-source: user reference` [site/_tests/verbs/study/notes.md:37-45]().

### Font Substitution Heuristics
`study` refuses to guess exact font IDs to avoid licensing issues or inaccuracy. It maps visual styles to roles [docs/study-examples.md:27-28]():
- **Italic Editorial Serif** → Substitutes with *Fraunces* (Free) or *Tiempos* (Paid).
- **Geometric Sans** → Substitutes with *Geist* or *Inter Tight*.
- **Heavy Display Sans** → Substitutes with *Bricolage Grotesque*.

### Comparison of Extraction Results
| Attribute | Extraction Logic |
| :--- | :--- |
| **Macrostructure** | Maps to one of 21 named shapes in `macrostructures.md` [site/_tests/verbs/study/notes.md:23]() |
| **Color** | Identifies OKLCH anchor hue and chroma footprint [site/_tests/verbs/study/notes.md:26]() |
| **Rhythm** | Detects vertical density (e.g., "Sparse" vs "Dense") [docs/study-examples.md:33]() |
| **Archetypes** | Names specific components (e.g., `H4 Margin-Number Display`) [site/_tests/verbs/study/notes.md:24]() |

**Sources:** [docs/study-examples.md:1-107](), [site/_tests/verbs/study/notes.md:1-62](), [site/_tests/verbs/study/input-description.md:1-30]()

---

# Page: Design System Reference

# Design System Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [skills/hallmark/references/contract.md](skills/hallmark/references/contract.md)
- [skills/hallmark/references/export-formats.md](skills/hallmark/references/export-formats.md)

</details>



The Hallmark design system is a semantic, token-driven framework designed to bridge the gap between high-level design intent and production-ready code. It utilizes a strict taxonomy of "Paper," "Ink," "Rule," and "Accent" to ensure consistency across diverse visual genres.

The system is defined by a "source of truth" in CSS variables that are subsequently mapped to various framework-specific formats. This page provides a high-level overview of the architectural pillars of the system.

## Token Architecture & Export Formats

Hallmark's design language is codified into a specific token taxonomy. Rather than using value-based names (e.g., `--blue-500`), Hallmark uses **semantic roles** like `--color-paper` (backgrounds) and `--color-ink` (typography). This allows the entire visual identity of a site to be swapped by simply changing the values assigned to these variables.

The system supports four canonical export formats:
1.  **`tokens.css`**: The plain CSS custom property source of truth [skills/hallmark/references/export-formats.md:5-5]().
2.  **Tailwind v4 `@theme`**: Automatic utility generation for Tailwind-based projects [skills/hallmark/references/export-formats.md:6-6]().
3.  **DTCG `tokens.json`**: Standardized JSON for design tool integration [skills/hallmark/references/export-formats.md:7-7]().
4.  **shadcn/ui CSS variables**: Direct compatibility with the shadcn component ecosystem [skills/hallmark/references/export-formats.md:8-8]().

For details, see [Token Architecture & Export Formats](#3.1).

### Design Token Mapping
The following diagram illustrates how Hallmark's internal semantic names map to actual CSS variables and external framework exports.

**Diagram: Token Handoff Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Warm Editorial Tone'"] --> B["Theme: Specimen"]
    end

    subgraph "Code Entity Space (tokens.css)"
        B --> C["--color-paper"]
        B --> D["--color-ink"]
        B --> E["--font-display"]
    end

    subgraph "Export Formats"
        C --> F["Tailwind: bg-paper"]
        D --> G["shadcn: --foreground"]
        E --> H["DTCG: tokens.json"]
    end
```
Sources: [skills/hallmark/references/export-formats.md:14-41](), [site/css/tokens.css:14-34]()

---

## Typography System

Hallmark follows a **2+1 rule**: a primary display face, a functional body face, and an optional "outlier" (usually a mono or serif variant for labels and emphasis). The system enforces a strict 1.25 (major-third) ratio scale for font sizes to ensure mathematical harmony across headings [skills/hallmark/references/export-formats.md:36-36]().

Key principles include:
*   **The Measure Rule**: Paragraphs are capped at a maximum width of `62ch` to maintain readability [site/css/tokens.css:78-78]().
*   **Optical Sizing**: Automated use of `font-optical-sizing` and variable font settings for high-end display type [site/css/base.css:117-121]().
*   **Line-height Discipline**: Specific scales ranging from `--lh-tight` (1.02) for large headers to `--lh-relaxed` (1.6) for body copy [site/css/tokens.css:51-54]().

For details, see [Typography System](#3.2).

---

## Color System (OKLCH)

Hallmark uses the **OKLCH** color space for all palette definitions. OKLCH is preferred over RGB or HEX because it allows for perceptually uniform adjustments to lightness and chroma, making it easier to maintain accessible contrast ratios (APCA/WCAG) across different themes [site/css/tokens.css:3-7]().

The system is organized into functional tiers:
*   **Paper**: The canvas (levels 1–3) [site/css/tokens.css:16-18]().
*   **Ink**: The content (levels 1–2) [site/css/tokens.css:23-24]().
*   **Rule**: Structural dividers and borders [site/css/tokens.css:19-20]().
*   **Accent**: High-chroma focal points [site/css/tokens.css:25-25]().

For details, see [Color System (OKLCH)](#3.3).

---

## Layout, Space & Structure

Layout in Hallmark is governed by a **4pt spacing scale** (e.g., `0.25rem`, `0.5rem`, `1rem`) and a set of structural "fingerprints." The system relies heavily on CSS Grid for macro-layouts, particularly the `.page` scaffold which manages consistent gutters and section gaps [site/css/sections.css:4-14]().

**Structural Components:**
*   **The Rail**: A full-bleed horizontal scrolling pattern that escapes the page gutter [site/css/sections.css:190-209]().
*   **Z-Index Scale**: A named hierarchy (Base, Raised, Dropdown, Sticky, Modal) to prevent "z-index wars" [site/css/tokens.css:101-108]().
*   **Shadows**: Subtle depth markers categorized as "Whisper" or "Hairline" depending on the theme.

For details, see [Layout, Space & Structure](#3.4).

---

## Interaction, States & Responsiveness

Hallmark enforces an **8-state discipline** for interactive elements, ensuring that every button, input, and link has defined styles for hover, focus, active, and disabled states. A mandatory `overflow-x: clip` rule is applied to the root to prevent accidental horizontal scrolling on mobile while preserving sticky positioning [site/css/base.css:72-75]().

**Responsive Logic:**
*   **Fluid Scaling**: Use of `clamp()` for typography and gutters to transition smoothly between mobile and desktop [site/css/tokens.css:48-49]().
*   **Hit Targets**: Minimum 44x44px targets for all mobile interactions.
*   **Focus Rings**: Standardized `:focus-visible` styles using `--color-focus` and an offset for high visibility [site/css/base.css:29-33]().

For details, see [Interaction, States & Responsiveness](#3.5).

---

## Component Cookbook & Hero Enrichment

The "Cookbook" is a library of pre-defined component archetypes (H1–H9 heroes, N1–N13 navs, etc.). These are not just visual styles but functional templates that Hallmark selects based on the project's macrostructure.

**Enrichment Tiers:**
*   **Tier A**: Pure CSS art and geometry.
*   **Tier C**: Interactive SVG or canvas-based elements.
*   **Tier E**: Complex Lottie animations or video backgrounds.

For details, see [Component Cookbook & Hero Enrichment](#3.6).

### System Component Architecture
This diagram bridges the visual archetypes to their implementation in the codebase.

**Diagram: Archetype Implementation**
```mermaid
graph LR
    subgraph "Design Language"
        A["'Bento Grid'"]
        B["'Marquee Hero'"]
    end

    subgraph "Code Entities (sections.css / components.css)"
        A --> C[".section--bento"]
        B --> D[".hero--marquee"]
        C --> E[".fig-corners"]
        D --> F[".pulse"]
    end
```
Sources: [site/css/sections.css:23-27](), [site/css/sections.css:190-209]()

---

# Page: Token Architecture & Export Formats

# Token Architecture & Export Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [skills/hallmark/references/contract.md](skills/hallmark/references/contract.md)
- [skills/hallmark/references/export-formats.md](skills/hallmark/references/export-formats.md)

</details>



Hallmark employs a strict "Source of Truth" architecture for design tokens. The system centralizes all design decisions—color, typography, spacing, and geometry—into a semantic token taxonomy. These tokens are primarily defined in `tokens.css` and are subsequently translated into four portable export formats to ensure compatibility across various frontend stacks.

## The Token Taxonomy

Hallmark's taxonomy uses semantic naming (e.g., `Paper`, `Ink`, `Rule`) rather than functional or value-based naming. This allows the AI to swap themes (e.g., from a dark "Midnight" theme to a light "Specimen" theme) without changing the underlying component CSS [site/css/tokens.css:1-8]().

### Core Semantic Roles

| Hallmark Token | Type | Role & Implementation Detail |
| :--- | :--- | :--- |
| `--color-paper` | Color | The primary background/surface color [skills/hallmark/references/export-formats.md:20](). |
| `--color-ink` | Color | The primary text color, ensuring high contrast against Paper [skills/hallmark/references/export-formats.md:23](). |
| `--color-rule` | Color | Hairline dividers and subtle borders [skills/hallmark/references/export-formats.md:25](). |
| `--color-accent` | Color | Brand/action color; the primary visual hook [skills/hallmark/references/export-formats.md:29](). |
| `--font-display` | Font | The high-impact typeface used for H1-H2 headlines [skills/hallmark/references/export-formats.md:32](). |
| `--space-3xs`...`5xl` | Length | A 4pt-based spacing scale for margins and padding [skills/hallmark/references/export-formats.md:35](). |
| `--radius-card` | Length | Controls the "voice" of the theme (e.g., 0px for Editorial, 8px for Soft) [site/css/tokens.css:82-88](). |

**Sources:** [site/css/tokens.css:15-112](), [skills/hallmark/references/export-formats.md:14-43]()

---

## Data Flow: From Theme to Export

The following diagram illustrates how a theme's abstract values in `tokens.css` propagate through the Hallmark architecture into the final code artifacts.

### Token Propagation Diagram
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Theme Definition (e.g., 'Specimen')"]
        B["Genre (e.g., 'Editorial')"]
    end

    subgraph "Code Entity Space: Source of Truth"
        C["site/css/tokens.css"]
        D[":root { --color-paper; --font-display; ... }"]
    end

    subgraph "Export Pipeline"
        E["tokens.css (Plain CSS)"]
        F["design.md (Locking File)"]
    end

    subgraph "Export Formats"
        G["Tailwind v4 @theme"]
        H["DTCG tokens.json"]
        I["shadcn/ui CSS Variables"]
    end

    A --> C
    B --> C
    C --> D
    D --> E
    D --> F
    F --> G
    F --> H
    F --> I
```
**Sources:** [skills/hallmark/references/export-formats.md:3-10](), [skills/hallmark/references/contract.md:9-14]()

---

## The Four Export Formats

Hallmark generates four canonical formats during the **Build & Stamp** phase (Step 6 of the Design Flow) [skills/hallmark/references/export-formats.md:3-10]().

### 1. Plain CSS (`tokens.css`)
This is the primary source of truth. It contains standard CSS custom properties defined at the `:root` level. Every Hallmark-generated page imports this file at the top of its stylesheet [skills/hallmark/references/export-formats.md:47-56]().

### 2. Tailwind v4 `@theme`
For Tailwind projects, Hallmark translates the token set into a `@theme` block. Tailwind v4 automatically maps these to utilities like `bg-paper` or `text-ink` [skills/hallmark/references/export-formats.md:152-170]().

### 3. DTCG `tokens.json`
Hallmark supports the Design Tokens Community Group (DTCG) standard. This format is intended for integration with design tools like Style Dictionary, Token Studio, or Cobalt [skills/hallmark/references/export-formats.md:7]().

### 4. shadcn/ui CSS Variables
To maintain compatibility with `shadcn/ui` components, Hallmark maps its semantic colors to the specific variable names required by the library (e.g., `--background`, `--foreground`, `--primary`) [skills/hallmark/references/export-formats.md:8]().

**Sources:** [skills/hallmark/references/export-formats.md:3-10](), [skills/hallmark/references/contract.md:13-13]()

---

## Multi-Page Consistency: `design.md`

In multi-page projects, Hallmark uses a `design.md` file as a "locking" mechanism. This file acts as a persistent reference that ensures the AI maintains design consistency across different pages or redesigns.

### Structural Fingerprint & Handoff
The `design.md` file stores the structural fingerprint and the selected export formats. When the `redesign` verb is invoked, Hallmark reads this file to ensure that new sections or pages adhere to the previously established token architecture [skills/hallmark/references/contract.md:14-14]().

### Code-to-Logic Mapping
The following diagram bridges the high-level design concepts to the specific CSS variables and files that implement them.

```mermaid
graph LR
    subgraph "Natural Language Concepts"
        Concept1["'Warm Editorial Tone'"]
        Concept2["'Strict Spacing Scale'"]
        Concept3["'Card Geometry'"]
    end

    subgraph "Code Entities (site/css/tokens.css)"
        Var1["--color-paper: oklch(96% 0.018 80)"]
        Var2["--space-md: 1rem"]
        Var3["--radius-card: 0"]
    end

    subgraph "Implementation (site/css/sections.css)"
        CSS1[".page { gap: var(--section-gap) }"]
        CSS2[".section__title { font-family: var(--font-display) }"]
    end

    Concept1 -.-> Var1
    Concept2 -.-> Var2
    Concept3 -.-> Var3
    Var1 --> CSS2
    Var2 --> CSS1
    Var3 --> CSS1
```
**Sources:** [site/css/tokens.css:14-29](), [site/css/sections.css:4-14](), [site/css/sections.css:55-66]()

---

## Implementation Rules & Constraints

*   **Append-only Globals:** If a project has an existing `globals.css`, Hallmark is instructed to append its tokens to the bottom, preserving existing `@tailwind` directives [skills/hallmark/references/contract.md:13-13]().
*   **No Shadowing:** Hallmark must reuse existing project token names (like `--background`) rather than shadowing them with parallel sets [skills/hallmark/references/contract.md:13-13]().
*   **OKLCH Source:** All color tokens are defined in `oklch` to ensure perceptual uniformity and easy manipulation of lightness and chroma across themes [site/css/tokens.css:16-24]().
*   **Overflow Discipline:** The architecture enforces `overflow-x: clip` at the root and body levels to prevent layout shifts while allowing `sticky` positioning to function correctly [site/css/base.css:69-90]().

**Sources:** [skills/hallmark/references/contract.md:5-14](), [site/css/base.css:6-33](), [site/css/base.css:69-90]()

---

# Page: Typography System

# Typography System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [skills/hallmark/references/typography.md](skills/hallmark/references/typography.md)

</details>



The Typography System in Hallmark is a set of rigid rules and tokenized scales designed to ensure that AI-generated landing pages maintain professional-grade hierarchy, readability, and stylistic intent. It moves beyond simple font selection into a disciplined framework of pairing, sizing ratios, and measure constraints.

## The 2+1 Rule

Hallmark enforces a strict ceiling on font families to prevent "typographic slop"—the cluttered look resulting from too many competing typefaces.

*   **Display Face:** Used for `h1`, `h2`, and hero headlines. It carries the primary voice of the theme (e.g., "Fraunces" for editorial, "Anton" for manifesto).
*   **Body Face:** Used for prose, UI elements, and navigation. It prioritizes legibility (e.g., "Geist", "IBM Plex Sans").
*   **Optional Outlier:** A third face reserved for a single specific register, such as a wordmark, a hero statistic, or a code block.

**Constraints:**
*   The outlier must appear in $\le 2$ distinct locations on a page [skills/hallmark/references/typography.md:29-30]().
*   Monospace fonts used for code blocks count as a font family toward the three-family limit [skills/hallmark/references/typography.md:31-31]().
*   Different weights of the same family (e.g., Geist 400 and Geist 700) count as one family [skills/hallmark/references/typography.md:32-33]().

### Typography Entity Mapping
This diagram bridges the conceptual "2+1 Rule" to the actual CSS variables defined in the theme engine.

| Concept | Code Entity (`tokens.css`) | Primary Usage |
| :--- | :--- | :--- |
| **Display** | `--font-display` | `.hero__display`, `.section__title`, `h1`, `h2` |
| **Body** | `--font-body` | `body`, `p`, `.opening__sub`, `.nav` |
| **Outlier (Serif)** | `--font-serif` | `.serif`, `.opening__title em`, `.examples__intro` |
| **Outlier (Mono)** | `--font-mono` | `code`, `pre`, `.install__body`, `.tnum` |
| **Outlier (Label)** | `--font-label` | `.label`, `.section-label`, `.opening__eyebrow` |

**Sources:** [skills/hallmark/references/typography.md:13-34](), [site/css/tokens.css:29-33](), [site/css/base.css:110-126]()

## Scale and Ratios

Hallmark rejects linear font-size increments in favor of geometric ratios. Each theme selects a scale to ensure harmonious steps between headings and body text.

### Size Ratio Scales
The system utilizes four primary ratios [skills/hallmark/references/typography.md:9-9]():
1.  **Major Third (1.25):** Subtle, restrained hierarchy.
2.  **Perfect Fourth (1.333):** Standard professional contrast.
3.  **Perfect Fifth (1.5):** Bold, aggressive hierarchy.
4.  **Golden Ratio (1.618):** Extreme, dramatic editorial contrast.

### Implementation in `tokens.css`
Sizes are mapped to a semantic scale from `3xs` to `3xl`, with specialized `display` tokens using `clamp()` for fluid responsiveness.

```css
/* Example from Specimen Theme */
--text-base: 1rem;
--text-md:   1.125rem;
--text-lg:   1.375rem;
--text-xl:   1.75rem;
--text-2xl:  2.25rem;
--text-display: clamp(3.0rem, 5.5vw + 1.0rem, 5.75rem);
```
**Sources:** [site/css/tokens.css:40-49](), [skills/hallmark/references/typography.md:9-9]()

## Line-Height and Measure

To maintain readability and "color" (the overall grayness of a block of text), Hallmark applies specific discipline to leading and line length.

### The Measure Rule
Line length for prose is strictly capped between **45 and 75 characters**.
*   **Default:** `max-width: 65ch` [skills/hallmark/references/typography.md:11-11]().
*   **Implementation:** The `p` element and `--measure` variable enforce this across themes [site/css/base.css:128-128](), [site/css/tokens.css:78-78]().

### Line-Height Discipline
Leading is inversely proportional to font size:
*   **Display (`--lh-tight`):** 1.02–1.2. Large text requires tight leading to feel cohesive [site/css/tokens.css:51-51](), [skills/hallmark/references/typography.md:10-10]().
*   **Body (`--lh-normal` / `--lh-relaxed`):** 1.45–1.65. Prose requires open leading to prevent line-skipping [site/css/tokens.css:53-54](), [skills/hallmark/references/typography.md:10-10]().

**Sources:** [skills/hallmark/references/typography.md:10-11](), [site/css/tokens.css:51-54](), [site/css/base.css:128-128]()

## Design Constraints & Bans

Hallmark includes several "hard" rules to prevent common AI design anti-patterns.

1.  **No Italic Display Headers:** Italics are banned for primary display headers (`h1`, `h2`) to maintain structural authority, unless the theme is specifically an "Editorial" variant where the display face is a serif with a designed italic [site/css/sections.css:58-58]().
2.  **Banned Fonts:** Standard "LLM-default" fonts like *Inter*, *Roboto*, *Open Sans*, and *Lato* are prohibited unless explicitly requested by the user [skills/hallmark/references/typography.md:36-42]().
3.  **Optical Sizing:** Variable fonts must utilize the `opsz` axis. Headlines are set to high optical sizes (e.g., 144) while body text uses smaller values [site/css/sections.css:128-128](), [site/css/base.css:117-121]().

## Technical Data Flow

The following diagram illustrates how typographic tokens flow from the `tokens.css` theme definitions into the layout components in `sections.css`.

### Typographic Token Flow
```mermaid
graph TD
    subgraph "Token Definition (tokens.css)"
        T1["--font-display"]
        T2["--text-display"]
        T3["--lh-tight"]
        T4["--tracking-display"]
    end

    subgraph "Base Styling (base.css)"
        B1["h1, h2, h3"]
        B1 --> T1
        B1 --> T3
    end

    subgraph "Section Layout (sections.css)"
        S1[".section__title"]
        S2[".opening__title"]
        
        S1 --> T1
        S1 --> T2
        S1 --> T3
        S1 --> T4
        
        S2 --> T1
        S2 --> T2
    end

    subgraph "Responsive Overrides"
        R1["@media (max-width: 30rem)"]
        R1 -- "Caps display size" --> S1
        R1 -- "Adjusts max-width" --> S2
    end
```

**Sources:** [site/css/tokens.css:29-60](), [site/css/base.css:110-126](), [site/css/sections.css:55-84]()

---

# Page: Color System (OKLCH)

# Color System (OKLCH)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [site/examples/custom-01/styles.css](site/examples/custom-01/styles.css)
- [site/examples/custom-02/styles.css](site/examples/custom-02/styles.css)
- [site/examples/custom-03/styles.css](site/examples/custom-03/styles.css)
- [site/examples/custom-04/styles.css](site/examples/custom-04/styles.css)
- [site/examples/custom-05/styles.css](site/examples/custom-05/styles.css)
- [skills/hallmark/references/anti-patterns.md](skills/hallmark/references/anti-patterns.md)
- [skills/hallmark/references/interaction-and-states.md](skills/hallmark/references/interaction-and-states.md)
- [skills/hallmark/references/layout-and-space.md](skills/hallmark/references/layout-and-space.md)
- [skills/hallmark/references/structure.md](skills/hallmark/references/structure.md)
- [skills/hallmark/references/themes/carnival.md](skills/hallmark/references/themes/carnival.md)

</details>



Hallmark utilizes the **OKLCH** color space to ensure perceptual uniformity, accessible contrast, and high-fidelity theme generation. By using polar coordinates (Lightness, Chroma, Hue) instead of RGB/HSL, the system maintains consistent visual weight across different hues and simplifies the enforcement of accessibility standards.

## Why OKLCH?

Traditional color spaces like HSL are not perceptually uniform; for example, HSL yellow at 50% lightness appears significantly brighter than HSL blue at 50% lightness. OKLCH solves this by decoupling Lightness ($L$) from Hue ($h$), allowing Hallmark to:
*   **Predict Contrast:** Guarantee APCA Lc and WCAG 2.1 compliance by manipulating the $L$ value independently of color [site/css/tokens.css:1-8]().
*   **Maintain Vibrancy:** Control saturation via Chroma ($C$) without shifting perceived brightness [skills/hallmark/references/themes/carnival.md:21-31]().
*   **Semantic Consistency:** Ensure that a "muted" color in a dark theme has the same perceptual relationship to the background as it does in a light theme [site/css/tokens.css:121-132]().

**Sources:** [site/css/tokens.css:1-8](), [skills/hallmark/references/themes/carnival.md:9-13]()

---

## Semantic Token Roles

Hallmark defines a strict taxonomy of color tokens. Themes must not use raw hex codes (except for specific branding exceptions) and must map all UI elements to these semantic roles.

| Token | Role | Usage Example |
| :--- | :--- | :--- |
| `--color-paper` | The primary background surface. | Page background, root `<html>` [site/css/base.css:69-75](). |
| `--color-paper-2/3` | Progressive elevation/depth. | Cards, secondary sections, hover states [site/css/tokens.css:17-18](). |
| `--color-ink` | Primary text and heavy iconography. | Headlines, body copy [site/css/sections.css:63](). |
| `--color-ink-2` | Secondary text. | Subheadings, lede text, captions [site/css/sections.css:144](). |
| `--color-rule` | Low-contrast dividers. | Hairline separators, borders [site/css/sections.css:165](). |
| `--color-rule-2` | High-contrast dividers. | Section head borders, active inputs [site/css/sections.css:43](). |
| `--color-muted` | Tertiary text and labels. | Eyebrows, meta-data, placeholders [site/css/sections.css:110](). |
| `--color-accent` | Brand anchor and primary actions. | Primary buttons, active highlights, marks [site/css/base.css:187-194](). |
| `--color-accent-ink` | Text color for use ON accent. | Button labels when the background is `--color-accent` [site/css/tokens.css:26](). |

### Data Flow: Natural Language to Code Entity
The following diagram illustrates how Hallmark translates a high-level "Theme" concept into specific CSS variables and UI applications.

**Color Token Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language (Theme Brief)"
        A["'Midnight / Technical'"]
    end

    subgraph "Logic (SKILL.md / Theme Catalog)"
        B["Catalog: midnight"]
        C["Palette Drop: Default"]
    end

    subgraph "Code Entities (tokens.css)"
        D["--color-paper: oklch(15% 0.022 250)"]
        E["--color-ink: oklch(95% 0.008 230)"]
        F["--color-accent: oklch(72% 0.16 220)"]
    end

    subgraph "UI Application (base.css / sections.css)"
        G["html { background: var(--color-paper) }"]
        H[".section__title { color: var(--color-ink) }"]
        I[".mark { background: var(--color-accent) }"]
    end

    A --> B
    B --> C
    C --> D
    C --> E
    C --> F
    D --> G
    E --> H
    F --> I
```
**Sources:** [site/css/tokens.css:120-132](), [site/css/base.css:69-75](), [site/css/sections.css:55-66](), [site/css/base.css:187-195]()

---

## Contrast & Accessibility Requirements

Hallmark enforces strict contrast gates to prevent "slop" (unusable or illegible UI).

1.  **WCAG 2.1:** Standard text (`--color-ink` on `--color-paper`) must exceed 4.5:1. Large text must exceed 3:1.
2.  **APCA Lc:** The system targets a Lightness contrast (Lc) of 75+ for body text and 60+ for large headings.
3.  **Interactive States:** Focus rings (`--color-focus`) must maintain a ≥ 3:1 contrast against both the element and the page background [skills/hallmark/references/interaction-and-states.md:33-39]().
4.  **Disabled States:** Uses a combination of opacity (0.55) and color (`--color-rule-2`) to ensure the state is perceptible without relying solely on hue [skills/hallmark/references/interaction-and-states.md:93]().

**Sources:** [skills/hallmark/references/interaction-and-states.md:5-18](), [skills/hallmark/references/interaction-and-states.md:33-39](), [skills/hallmark/references/interaction-and-states.md:85-97]()

---

## Palette Drops within Themes

Themes like `carnival` use "Palette Drops" to diversify output. A drop is a named duo-tone configuration that preserves the theme's structural identity while rotating the OKLCH values [skills/hallmark/references/themes/carnival.md:3-7]().

**Theme Palette Pipeline**
```mermaid
graph LR
    subgraph "Diversification Log"
        Log["log.json: 'carnival'"]
    end

    subgraph "Selection Logic"
        Pick["Pick Drop (not in last 3)"]
    end

    subgraph "Palette Catalog"
        D1["Drop 01: Cold Snap (Warm/Warm)"]
        D2["Drop 02: Citrus Riot (Neon)"]
        D3["Drop 03: Diner Sign (Americana)"]
    end

    subgraph "CSS Injection"
        Vars["Apply OKLCH Tokens"]
    end

    Log --> Pick
    Pick --> D1
    Pick --> D2
    Pick --> D3
    D1 --> Vars
    D2 --> Vars
    D3 --> Vars
```
**Sources:** [skills/hallmark/references/themes/carnival.md:13-16](), [skills/hallmark/references/themes/carnival.md:125-128]()

---

## Anti-Patterns for Color

The `hallmark audit` verb and the `Slop Test` validation suite flag the following color-related anti-patterns as "AI tells" [skills/hallmark/references/anti-patterns.md:1-3]():

*   **The Purple-Gradient Hero:** A hero section with a background gradient from purple to blue/pink. **Fix:** Use a single anchor hue or tint neutrals [skills/hallmark/references/anti-patterns.md:11-16]().
*   **The Gradient Headline:** Headlines using `background-clip: text` with linear gradients. **Fix:** Use solid ink with strong typography [skills/hallmark/references/anti-patterns.md:35-40]().
*   **Pure Black/White:** Using `#000000` or `#FFFFFF`. **Fix:** Tint toward the anchor hue using OKLCH lightness (e.g., $L=98\%$ for "white", $L=8\%$ for "black") [skills/hallmark/references/anti-patterns.md:53-58]().
*   **Aurora-Blob Background:** Mesh gradients layered behind text. **Fix:** Use solid surfaces or subtle grain via SVG `<feTurbulence>` [skills/hallmark/references/anti-patterns.md:91-98]().
*   **Side-Stripe Cards:** Thick asymmetric colored borders (4–6px) on one edge. **Fix:** Use hairline borders (`0.5px`) all around [skills/hallmark/references/anti-patterns.md:41-46]().

**Sources:** [skills/hallmark/references/anti-patterns.md:9-105](), [site/css/tokens.css:79-81]()

---

# Page: Layout, Space & Structure

# Layout, Space & Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [skills/hallmark/references/interaction-and-states.md](skills/hallmark/references/interaction-and-states.md)
- [skills/hallmark/references/layout-and-space.md](skills/hallmark/references/layout-and-space.md)
- [skills/hallmark/references/structure.md](skills/hallmark/references/structure.md)
- [skills/hallmark/references/themes/carnival.md](skills/hallmark/references/themes/carnival.md)

</details>



Layout in Hallmark is designed to combat the "AI-generated" look—characterized by perfect symmetry, equal columns, and identical card grids—by prioritizing intentional asymmetry and a strict mathematical spacing scale. The system moves away from raw pixel values toward a token-based architecture that governs the structural "fingerprint" of a page.

## The 4pt Spacing Scale

Hallmark utilizes a 4pt base spacing scale with nine named steps. These are defined as CSS custom properties in `site/css/tokens.css`. Developers must use these tokens for all `gap`, `padding`, and `margin` declarations to maintain rhythmic consistency across themes [site/css/tokens.css:61-71]().

| Token | Rem | Px (Base 16) | Typical Use Case |
| :--- | :--- | :--- | :--- |
| `--space-3xs` | `0.125rem` | 2px | Hairline offsets, tightest details |
| `--space-2xs` | `0.25rem` | 4px | Label-to-heading gaps [skills/hallmark/references/interaction-and-states.md:106-107]() |
| `--space-xs` | `0.5rem` | 8px | Small component internals |
| `--space-sm` | `0.75rem` | 12px | Section head gaps [site/css/sections.css:41-41]() |
| `--space-md` | `1rem` | 16px | Standard component gutters |
| `--space-lg` | `1.5rem` | 24px | Rail gaps, lede margins [site/css/sections.css:192-192]() |
| `--space-xl` | `2.5rem` | 40px | Section internal grouping [site/css/sections.css:25-25]() |
| `--space-2xl` | `4rem` | 64px | Page-level block padding [site/css/sections.css:12-12]() |
| `--space-3xl` | `6.5rem` | 104px | Default section-to-section gap [site/css/tokens.css:69-69]() |
| `--space-4xl` | `10rem` | 160px | Maximum hero breathing room |

**Sources:** [site/css/tokens.css:61-71](), [skills/hallmark/references/layout-and-space.md:17-30]()

## Structural Fingerprint Axes

To ensure no two generated pages look identical, Hallmark defines six primitive axes of structural variety. A unique "fingerprint" is created by picking one option from each axis [skills/hallmark/references/structure.md:7-9]().

1.  **Section-heading placement:** Left-margin, Hanging, Centered, Bottom-aligned, Overlapping, or Sticky [skills/hallmark/references/structure.md:11-25]().
2.  **Body composition:** Single column, Two-column asymmetric, Multi-column justified, or Asymmetric spans [skills/hallmark/references/structure.md:28-40]().
3.  **Divider language:** Hairline rules, Ornaments, Negative space, or Color blocks [skills/hallmark/references/structure.md:42-51]().
4.  **Button voice:** Outlined, Unstyled link, Oversized solid, or Typographic-only [skills/hallmark/references/structure.md:52-61]().
5.  **Image treatment:** Full-bleed, Tightly cropped, Inline, or Margin-aligned [skills/hallmark/references/structure.md:62-71]().
6.  **Reveal pattern:** Fade-up stagger, Horizontal sweep, Type-unmask, or None [skills/hallmark/references/structure.md:72-81]().

**Sources:** [skills/hallmark/references/structure.md:1-85]()

## CSS Grid vs. Flexbox Guidance

Hallmark enforces a strict separation of concerns between Grid and Flexbox to maintain layout integrity:
*   **CSS Grid:** Mandatory for page-level scaffolding, section layouts, and complex asymmetric compositions [skills/hallmark/references/layout-and-space.md:37-37]().
*   **Flexbox:** Reserved for component internals (e.g., navigation links, button groups, or the `examples-rail`) [skills/hallmark/references/layout-and-space.md:37-37](), [site/css/sections.css:190-191]().

### The Asymmetry Principle
Symmetry is treated as a "generated" default. To break this, Hallmark uses `grid-template-columns` with uneven fractions (e.g., `1.2fr 1fr 0.8fr`) or named grid areas that shift across breakpoints [skills/hallmark/references/layout-and-space.md:39-40]().

**Sources:** [skills/hallmark/references/layout-and-space.md:35-50]()

## Full-Bleed Rail Pattern

The `examples-rail` is a signature Hallmark pattern that allows content to escape the page gutter while maintaining alignment on the first element.

### Implementation Logic
The rail uses a combination of `width: 100vw` and `margin-inline` to span the viewport, while calculating a `--rail-edge` variable to pad the start of the list so it aligns with the standard `.page` gutter [site/css/sections.css:202-205]().

```mermaid
graph TD
    subgraph "Viewport (100vw)"
        A[".page (max-width: 76rem)"]
        A --> B[".section__head (Inside Gutter)"]
        A --> C[".examples-rail (Full Bleed)"]
        
        subgraph ".examples-rail CSS"
            D["width: 100vw"]
            E["margin-inline: calc(50% - 50vw)"]
            F["padding-inline: --rail-edge"]
        end
    end
    
    B ---|"Aligns with"| G["First Card in Rail"]
    F ---|"Calculated by"| H["max(page-gutter, dynamic-center-offset)"]
```

**Sources:** [site/css/sections.css:190-218]()

## Depth & Shadow Discipline

Hallmark avoids the "flat" look of AI UIs not through heavy shadows, but through **Whisper** and **Hairline** depth tokens.

*   **Whisper Shadow:** `0 1px 2px oklch(20% 0.01 <hue> / 0.05)` — used only for interactive hovering states [skills/hallmark/references/layout-and-space.md:55-55]().
*   **Hairline Shadow:** `0 0 0 1px oklch(30% 0.01 <hue> / 0.06)` — used as a softer alternative to standard 1px borders [skills/hallmark/references/layout-and-space.md:56-56]().

### Named Z-Index Scale
To prevent `z-index: 9999` collisions, a semantic scale is used [site/css/tokens.css:101-108]():
*   `--z-base`: 1
*   `--z-raised`: 10
*   `--z-sticky`: 200
*   `--z-sticky-nav`: 300 (must out-paint in-page sticky headers)
*   `--z-modal`: 400
*   `--z-tooltip`: 600

**Sources:** [site/css/tokens.css:101-112](), [skills/hallmark/references/layout-and-space.md:51-69]()

## Page-Edge Clipping (Overflow Safety)

Hallmark uses `overflow-x: clip` on the `html` and `body` elements [site/css/base.css:74-89](). This is critical for supporting "Enrichment Tier A" (CSS Art) and "Full-bleed rails" that deliberately extend past the viewport edge.

Unlike `overflow: hidden`, `clip` does not create a new formatting context that breaks `position: sticky` [skills/hallmark/references/layout-and-space.md:95-98]().

### Layout Entity Mapping
The following diagram shows how structural tokens in `tokens.css` map to the functional layout defined in `sections.css`.

```mermaid
graph LR
    subgraph "tokens.css (Data Layer)"
        T1["--page-max"]
        T2["--page-gutter"]
        T3["--section-gap"]
        T4["--space-2xl"]
    end

    subgraph "sections.css (Structural Layer)"
        S1[".page"]
        S2[".section"]
        S3[".section__head"]
    end

    T1 -->|Sets width| S1
    T2 -->|Sets padding-inline| S1
    T3 -->|Sets grid-gap| S1
    T4 -->|Sets padding-block| S1
    S1 -->|Contains| S2
    S2 -->|Starts with| S3
```

**Sources:** [site/css/tokens.css:73-77](), [site/css/sections.css:4-14](), [skills/hallmark/references/layout-and-space.md:82-103]()

---

# Page: Interaction, States & Responsiveness

# Interaction, States & Responsiveness

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/hallmark/SKILL.md](skills/hallmark/SKILL.md)
- [skills/hallmark/references/genres/editorial.md](skills/hallmark/references/genres/editorial.md)
- [skills/hallmark/references/interaction-and-states.md](skills/hallmark/references/interaction-and-states.md)
- [skills/hallmark/references/layout-and-space.md](skills/hallmark/references/layout-and-space.md)
- [skills/hallmark/references/preview-examples.md](skills/hallmark/references/preview-examples.md)
- [skills/hallmark/references/responsive.md](skills/hallmark/references/responsive.md)
- [skills/hallmark/references/structure.md](skills/hallmark/references/structure.md)
- [skills/hallmark/references/themes/carnival.md](skills/hallmark/references/themes/carnival.md)

</details>



This section defines the Hallmark discipline for how users interact with the interface, how the interface communicates its status, and how it adapts across the device spectrum. Hallmark moves beyond the "default-hover" binary of typical AI generation to a comprehensive 8-state model, ensuring accessibility and tactile feedback are baked into the core implementation.

## The 8-State Discipline

Hallmark requires every interactive element to account for eight distinct states. Failing to style these beyond the default and hover states is considered a primary "AI-slop" tell.

| State | Trigger | Technical Implementation |
| :--- | :--- | :--- |
| **Default** | At rest | Base CSS variables from `tokens.css`. |
| **Hover** | Pointer over | Wrapped in `@media (hover: hover)` to prevent sticky touch states. |
| **Focus** | Keyboard/Programmatic | Mandatory `:focus-visible` with a non-zero `outline-offset`. |
| **Active** | During press | Visual "pressed-in" feedback (e.g., `translateY(1px)`). |
| **Disabled** | Non-interactive | `opacity: 0.55`, `cursor: not-allowed`, and `aria-disabled="true"`. |
| **Loading** | Async processing | Inline spinner or label preservation; field remains editable but submit is blocked. |
| **Error** | Validation failure | `aria-invalid="true"`, `border-color` shift, and `aria-describedby` message. |
| **Success** | Completion | Subtle accent border chroma shift and confirmation glyph. |

### The No-Layout-Shift Rule
A critical Hallmark requirement is that **border thickness must remain constant** across all states [skills/hallmark/references/interaction-and-states.md:70-73](). Changing `border-width` on focus or error causes "paint thrash" and layout jumps. Developers must use `outline` or `box-shadow` for focus indicators to preserve the box geometry [skills/hallmark/references/interaction-and-states.md:75-82]().

### Input Field Recipe
For text inputs, textareas, and selects, the following implementation is mandatory:
*   **Focus Ring**: `outline: 2px solid var(--color-focus)` with an `outline-offset: 1px` [skills/hallmark/references/interaction-and-states.md:90]().
*   **Vertical Rhythm**: Input height must match adjacent button height (minimum 44px) [skills/hallmark/references/interaction-and-states.md:100-101]().
*   **Labeling**: Labels must be visible and placed *above* the input; using placeholders as labels is strictly forbidden [skills/hallmark/references/interaction-and-states.md:57-58]().

**Sources:** [skills/hallmark/references/interaction-and-states.md:5-18](), [skills/hallmark/references/interaction-and-states.md:66-82](), [skills/hallmark/references/interaction-and-states.md:98-102]().

## Interaction Logic and Data Flow

The diagram below illustrates the state transition logic for a Hallmark-compliant interactive component, mapping user intent to code-level state changes.

### Component State Machine
Title: Component State Machine (Default to Success/Error)
```mermaid
graph TD
    "IDLE[Default State]" -- "PointerEnter" --> "HOVER[Hover State]"
    "HOVER" -- "PointerLeave" --> "IDLE"
    "IDLE" -- "Tab/Focus" --> "FOCUS[Focus-Visible State]"
    "FOCUS" -- "KeyPress/Click" --> "ACTIVE[Pressed State]"
    "ACTIVE" -- "Submit" --> "LOADING[Loading State]"
    "LOADING" -- "API_Success" --> "SUCCESS[Success State]"
    "LOADING" -- "API_Failure" --> "ERROR[Error State]"
    "ERROR" -- "UserCorrection" --> "IDLE"
    
    subgraph "Code_Entities"
    "IDLE" --> "CSS: .input"
    "HOVER" --> "CSS: @media(hover:hover){:hover}"
    "FOCUS" --> "CSS: :focus-visible"
    "ERROR" --> "Attribute: aria-invalid='true'"
    "DISABLED" --> "Attribute: aria-disabled='true'"
    end
```
**Sources:** [skills/hallmark/references/interaction-and-states.md:7-17](), [skills/hallmark/references/interaction-and-states.md:86-96]().

## Accessibility & Hit Targets

Hallmark enforces a strict accessibility floor that exceeds standard AI generation defaults:

1.  **Hit Targets**: Minimum 44×44 CSS px for all touch-reachable elements [skills/hallmark/references/interaction-and-states.md:40-41](). If an icon is visually smaller, an `::before` pseudo-element must be used to expand the hit area [skills/hallmark/references/interaction-and-states.md:42-53]().
2.  **Focus Visibility**: `outline: none` is prohibited unless replaced by a custom focus style with a contrast ratio of ≥ 3:1 against the background [skills/hallmark/references/interaction-and-states.md:33-38]().
3.  **Validation**: Form validation must occur on `blur`, not on every keystroke, to avoid premature error noise [skills/hallmark/references/interaction-and-states.md:60]().

**Sources:** [skills/hallmark/references/interaction-and-states.md:20-39](), [skills/hallmark/references/interaction-and-states.md:40-53](), [skills/hallmark/references/interaction-and-states.md:60-64]().

## Responsiveness & Fluid Scaling

Hallmark adopts a **mobile-first** strategy where base styles are written for the smallest viewport (320px) and enhanced via `min-width` media queries [skills/hallmark/references/responsive.md:21-23]().

### Fluid Scaling with clamp()
To avoid "steppy" design, Hallmark prefers fluid scaling for typography and spacing over fixed media query jumps:

```css
/* Fluid Typography */
h1 { font-size: clamp(2.5rem, 4vw + 1rem, 6rem); }

/* Fluid Containers */
.container { padding-inline: clamp(1rem, 4vw, 4rem); }
```
[skills/hallmark/references/responsive.md:41-44]()

### Mandatory Overflow Rule
To support "Clipped-Edge" enrichment (Tier E1) and oversized headlines without breaking mobile layouts, Hallmark mandates a global overflow clip [skills/hallmark/references/layout-and-space.md:82-87]():

```css
html { overflow-x: clip; }
body { overflow-x: clip; } /* Fallback for older Safari */
```
`overflow-x: clip` is used instead of `hidden` because it preserves `position: sticky` and `position: fixed` functionality [skills/hallmark/references/layout-and-space.md:95-98]().

### Breakpoint Registry
Hallmark uses `rem`-based breakpoints to respect user-defined browser font sizes [skills/hallmark/references/responsive.md:35]().

| Breakpoint | Value | Purpose |
| :--- | :--- | :--- |
| **Small** | Base (320px+) | Mobile baseline. |
| **Medium** | 40rem (~640px) | Tablet / Small Laptop. |
| **Large** | 60rem (~960px) | Desktop Baseline. |
| **Extra Large** | 90rem (~1440px) | Wide Desktop. |

**Sources:** [skills/hallmark/references/responsive.md:21-35](), [skills/hallmark/references/layout-and-space.md:88-93]().

## Responsive Data Flow

This diagram maps the responsiveness requirements to the specific validation gates in the Hallmark `slop-test.md`.

Title: Responsiveness Validation Pipeline
```mermaid
graph LR
    "EMIT[Code Generation]" --> "G34[Gate 34: overflow-x: clip]"
    "G34" --> "G49[Gate 49: No Wrapped Affordances]"
    "G49" --> "G51[Gate 51: Long Word Wrap]"
    "G51" --> "G52[Gate 52: Mobile Column Collapse]"
    
    subgraph "Breakpoint_Checks"
    "320px"
    "375px"
    "414px"
    "768px"
    end
    
    "G52" --> "Breakpoint_Checks"
```
**Sources:** [skills/hallmark/references/responsive.md:7-17](), [skills/hallmark/references/responsive.md:61-90]().

## Responsive Bans
*   **Desktop-first queries**: Never use `max-width` as the primary styling direction [skills/hallmark/references/responsive.md:131]().
*   **100vw Widths**: Prohibited as they include the scrollbar on desktop and cause horizontal overflow; use `100%` instead [skills/hallmark/references/responsive.md:95]().
*   **Wrapped Interactive Text**: Primary nav links and CTAs must never wrap to two lines; labels must be shortened or rows collapsed into menus [skills/hallmark/references/responsive.md:59-61]().

**Sources:** [skills/hallmark/references/responsive.md:81-90](), [skills/hallmark/references/responsive.md:130-139]().

---

# Page: Component Cookbook & Hero Enrichment

# Component Cookbook & Hero Enrichment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/hallmark/references/components/f2-sticky-scroll-stack.md](skills/hallmark/references/components/f2-sticky-scroll-stack.md)
- [skills/hallmark/references/components/h7-demo-video-clipped-by-viewport-edge.md](skills/hallmark/references/components/h7-demo-video-clipped-by-viewport-edge.md)
- [skills/hallmark/references/components/h9-custom-illustration-centerpiece.md](skills/hallmark/references/components/h9-custom-illustration-centerpiece.md)
- [skills/hallmark/references/components/n10-floating-on-scroll-morph.md](skills/hallmark/references/components/n10-floating-on-scroll-morph.md)
- [skills/hallmark/references/components/s3-sticky-pinned.md](skills/hallmark/references/components/s3-sticky-pinned.md)
- [skills/hallmark/references/hero-enrichment.md](skills/hallmark/references/hero-enrichment.md)

</details>



The Component Cookbook is a curated library of architectural archetypes and visual enrichment patterns used to build landing pages. It defines the structural "bones" (archetypes) and the "polish" (enrichment tiers) that allow Hallmark to generate high-fidelity designs without relying on generic templates.

## 1. Component Archetype Library

Hallmark organizes components into semantic categories, each with a specific alphanumeric identifier (e.g., H7, N10). These archetypes are selected during the **Macrostructure & Theme selection** phase of the design pipeline [skills/hallmark/references/hero-enrichment.md:3-3]().

### Hero Archetypes (H1–H9)
Hero sections are the focal point of the page. The choice of hero is governed by the brief's intent and the selected enrichment tier.

| ID | Name | Use Case | Key Implementation Detail |
| :--- | :--- | :--- | :--- |
| **H7** | Demo Video | SaaS / Dashboards | Clipped-by-viewport-edge layout [skills/hallmark/references/components/h7-demo-video-clipped-by-viewport-edge.md:1-2](). |
| **H9** | Custom Illustration | Craft / Artisanal | Hand-built SVG or Tier A/B CSS art [skills/hallmark/references/components/h9-custom-illustration-centerpiece.md:1-2](). |

### Navigation & Footer Archetypes (N1–N13, Ft1–Ft8)
Navigation components often include complex scroll behaviors that require specific CSS/JS coordination.

*   **N10 · Floating-on-scroll morph**: A sticky bar that transforms into a floating pill. It requires a single DOM structure (`.nav` and `.nav__inner`) and a specific `.is-floating` class toggle [skills/hallmark/references/components/n10-floating-on-scroll-morph.md:1-2]().
*   **Sticky Pairing Rule**: If any sticky element is used, the system must declare `--banner-height` and `--z-sticky-nav` in `tokens.css` to prevent overlap collisions (Gate 56) [skills/hallmark/references/components/s3-sticky-pinned.md:19-20]().

### Feature & Social Proof (F1–F6, S1–S5)
*   **F2 · Sticky-scroll stack**: A two-pane layout where the left side remains fixed while the right side scrolls through screenshots [skills/hallmark/references/components/f2-sticky-scroll-stack.md:1-2]().
*   **S3 · Sticky pinned**: Section headers that remain in the viewport during scroll, using `position: sticky` with an offset calculated from `--banner-height` [skills/hallmark/references/components/s3-sticky-pinned.md:1-2]().

**Sources:** [skills/hallmark/references/components/h7-demo-video-clipped-by-viewport-edge.md:1-27](), [skills/hallmark/references/components/h9-custom-illustration-centerpiece.md:1-25](), [skills/hallmark/references/components/n10-floating-on-scroll-morph.md:1-18](), [skills/hallmark/references/components/f2-sticky-scroll-stack.md:1-20](), [skills/hallmark/references/components/s3-sticky-pinned.md:1-20]().

---

## 2. Hero Enrichment Tiers

Enrichment is the process of adding visual weight to the hero section. Hallmark follows a strict **Image-need detection** protocol: the default is always **typography-only** unless the brief explicitly triggers a need for imagery [skills/hallmark/references/hero-enrichment.md:11-26]().

### The Enrichment Hierarchy
Hallmark prioritizes hand-built craft over third-party assets to avoid the "AI-generated look."

| Tier | Name | Description |
| :--- | :--- | :--- |
| **0** | Typography Only | Strongest fail-state. No visual assets [skills/hallmark/references/hero-enrichment.md:45-45](). |
| **A** | CSS Art | Pure-CSS shapes, gradients, and clip-paths. Zero dependencies [skills/hallmark/references/hero-enrichment.md:46-46](). |
| **B** | Hand-built SVG | Optimized, declaratively animated SVGs (e.g., a loaf of bread for a bakery) [skills/hallmark/references/hero-enrichment.md:47-47](). |
| **C** | Generated | Post-processed imagery from specific AI models [skills/hallmark/references/hero-enrichment.md:48-48](). |
| **D** | Library | Customized assets from Storyset/unDraw (last resort) [skills/hallmark/references/hero-enrichment.md:49-49](). |
| **E** | Lottie | Complex character motion that cannot be achieved via CSS [skills/hallmark/references/hero-enrichment.md:50-50](). |

### Decision Protocol
The system uses keyword mapping to select archetypes:
*   **"demo" / "product tour"** → E1/E2 Demo Video [skills/hallmark/references/hero-enrichment.md:65-65]().
*   **"platform" / "dashboard"** → E3/E4 Mockup [skills/hallmark/references/hero-enrichment.md:66-66]().
*   **"bakery" / "craft"** → E5 Custom Illustration (Tier B SVG) [skills/hallmark/references/hero-enrichment.md:68-68]().

**Sources:** [skills/hallmark/references/hero-enrichment.md:1-82]().

---

## 3. Implementation & Data Flow

### Diagram: From Brief to Component Archetype
This diagram illustrates how natural language intent in a brief is mapped to specific code archetypes and CSS implementations.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["User Brief: 'SaaS Dashboard with Video'"]
        Intent["Intent: SaaS / Product Tour"]
    end

    subgraph "Hallmark Logic (Code Entity Space)"
        Detection["hero-enrichment.md: Image-need detection"]
        Selector["hero-enrichment.md: Decision Protocol"]
        Archetype["H7: hero--clipped"]
    end

    subgraph "CSS/HTML Output"
        CSS[".hero--clipped { display: grid; }"]
        HTML["video[autoplay][muted]"]
    end

    Brief --> Intent
    Intent --> Detection
    Detection --> Selector
    Selector --> Archetype
    Archetype --> CSS
    Archetype --> HTML
```
**Sources:** [skills/hallmark/references/hero-enrichment.md:11-26](), [skills/hallmark/references/hero-enrichment.md:58-80](), [skills/hallmark/references/components/h7-demo-video-clipped-by-viewport-edge.md:1-27]().

### Diagram: Sticky Component Coordination
This diagram shows the relationship between different component classes and the shared token system required to prevent UI collisions.

```mermaid
graph LR
    subgraph "Component Classes"
        N10[".nav / .is-floating"]
        S3[".head-sticky"]
        F2[".pane-sticky"]
    end

    subgraph "Token Synchronization (tokens.css)"
        BH["--banner-height"]
        ZS["--z-sticky"]
        ZSN["--z-sticky-nav"]
    end

    N10 -- "Sets" --> BH
    N10 -- "Uses" --> ZSN
    S3 -- "Offset by" --> BH
    S3 -- "Layered by" --> ZS
    F2 -- "Offset by" --> BH
    
    ZSN -- "Must be >" --> ZS
```
**Sources:** [skills/hallmark/references/components/n10-floating-on-scroll-morph.md:1-18](), [skills/hallmark/references/components/s3-sticky-pinned.md:12-20](), [skills/hallmark/references/components/f2-sticky-scroll-stack.md:15-20]().

---

## 4. Polish Patterns (HP1–HP4)

Polish patterns are micro-interactions or layout refinements applied globally to archetypes to elevate the design quality.

*   **HP1–HP4**: These are "Hero Polish" patterns that govern subtle details like entrance animations, noise textures, or specific typography treatments. They are implied by the **Macrostructure** selection [skills/hallmark/references/hero-enrichment.md:3-3]().
*   **Anti-Patterns**: Hallmark explicitly refuses certain implementations, such as swapping two `<header>` elements via opacity for a floating nav (N10), which breaks focus order and content synchronization [skills/hallmark/references/components/n10-floating-on-scroll-morph.md:17-18]().

**Sources:** [skills/hallmark/references/components/n10-floating-on-scroll-morph.md:15-18](), [skills/hallmark/references/hero-enrichment.md:3-3]().

---

# Page: Landing Page Site (site/)

# Landing Page Site (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/components.css](site/css/components.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [site/index.html](site/index.html)
- [site/js/main.js](site/js/main.js)

</details>



The `site/` directory contains the marketing and demonstration website for Hallmark. It functions as a high-fidelity Single Page Application (SPA) designed to "dogfood" the design principles encoded in the skill. The site demonstrates Hallmark's core value proposition: generating distinct, high-quality designs from the same content through a robust theme and archetype system [site/js/main.js:125-128]().

### System Architecture Overview

The site architecture is built on a "Logic-in-CSS" philosophy where the DOM structure remains relatively stable while the visual identity and structural layout are driven by the `data-theme` attribute on the `<html>` element [site/index.html:2]().

#### Structural Hierarchy
1.  **Banner**: A sticky global header containing the theme switcher and GitHub star count [site/index.html:104-123]().
2.  **Slots**: Dynamic regions (`.slot--hero`, `.slot--foot`) that are re-populated with different HTML templates whenever the theme changes [site/js/main.js:66-91]().
3.  **Sections**: Static content blocks that use theme-aware CSS to alter their internal layout (e.g., switching from single-column to multi-column) [site/css/sections.css:23-44]().

### Theme Engine & Component Archetypes

The site implements 20 named themes (e.g., `hum`, `specimen`, `riso`, `cobalt`) [site/js/main.js:42-63](). Unlike traditional "skinning," switching a theme in Hallmark triggers a structural transformation through the **Archetype Tuple Map** [site/js/main.js:66-70]().

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `THEMES` | Registry of all 20 available design directions. | [site/js/main.js:42-63]() |
| `ARCHETYPES` | Maps each theme to a specific Hero and Footer layout template. | [site/js/main.js:70-91]() |
| `COPY` | Provides theme-specific voice and fixtures (eyebrows, ledes, stats). | [site/js/main.js:135-155]() |
| `applyTheme()` | The primary orchestration function for state updates. | [site/js/main.js:358-382]() |

For technical details on the swap pipeline and keyboard shortcuts, see **[Theme Engine & JavaScript (main.js)](#4.2)**.

### CSS Layering Strategy

The site uses a four-file CSS stack to manage the complexity of 20+ themes without creating a monolithic, unmaintainable stylesheet.

*   **`tokens.css`**: The source of truth for all design variables. It defines the OKLCH color palettes, typography scales, and spacing for every theme [site/css/tokens.css:1-8]().
*   **`base.css`**: Handles the reset, global typography primitives, and standard transitions [site/css/base.css:6-34]().
*   **`sections.css`**: Manages the high-level layout engine, including the "Full-Bleed Rail" and the grid-based section headers [site/css/sections.css:1-20]().
*   **`components.css`**: Contains theme-aware overrides for specific UI elements like the `.banner`, `.wordmark`, and interactive cards [site/css/components.css:1-30]().

For a deep dive into the token taxonomy and layout rules, see **[CSS Architecture (tokens, base, sections, components)](#4.1)**.

### Data Flow: Theme Selection to Render

The following diagram illustrates how a user interaction (like pressing 'T' to shuffle) flows through the system to update the DOM.

**Theme Update Pipeline**
```mermaid
graph TD
    User["User Interaction (Shuffle/Select)"] --> Trigger["main.js Event Listener"]
    Trigger --> State["Update data-theme on html"]
    State --> CSS["tokens.css Variables Swap"]
    State --> Archetype["Lookup ARCHETYPES[theme]"]
    Archetype --> Template["Select <template id='hero-...'>"]
    Template --> Inject["Populate .slot--hero"]
    Inject --> Copy["Interpolate COPY[theme] into DOM"]
    Copy --> Paint["Browser Repaint (with transitions)"]

    subgraph "Code Entities"
        State -- "document.documentElement.dataset.theme" --- [site/js/main.js:364]()
        Archetype -- "ARCHETYPES map" --- [site/js/main.js:70]()
        Copy -- "interpolate() function" --- [site/js/main.js:329]()
    end
```
Sources: [site/js/main.js:329-382](), [site/css/tokens.css:1-15]()

### Archetype Slot System

To demonstrate structural variety, the site uses a `<template>` based slot system. This allows the "Hero" section to transform from a `marquee` (centered, large text) to a `split` (image left, text right) or `letter` (asymmetric editorial) without reloading the page [site/js/main.js:71-90]().

*   **Slot Containers**: Elements marked with `.slot` act as empty vessels for the engine [site/css/sections.css:17-20]().
*   **Entrance Animations**: The system uses a `data-fonts-ready` gate to prevent Flash of Unstyled Text (FOUT) during the initial load [site/index.html:35-51]().

For details on specific hero and footer archetypes, see **[DOM Archetypes & Slot System](#4.3)**.

### Interaction Layer

The site includes several advanced micro-interactions that serve as reference implementations for the Hallmark skill:
*   **Hover-to-Play Video**: Videos render as static frames on desktop but play on hover to reduce visual noise [site/js/main.js:11-37]().
*   **Stale-While-Revalidate GitHub Stars**: Fetches and caches the star count in `localStorage` to avoid API rate limits [site/js/main.js:466-500]().
*   **CSS-Only Toggle Panels**: The "Without/With" comparison section uses hidden radio buttons to avoid JS layout shifts [site/css/sections.css:219-227]().

**Component Interaction Map**
```mermaid
graph LR
    subgraph "Input Handlers"
        KBD["Keyboard Shortcut (T/R)"]
        PICK["Theme Dropdown"]
    end

    subgraph "State Logic (main.js)"
        SWAP["swapArchetypes()"]
        APPLY["applyTheme()"]
        STORE["localStorage.setItem()"]
    end

    subgraph "DOM Targets"
        HERO[".slot--hero"]
        FOOT[".slot--foot"]
        HTML["html[data-theme]"]
    end

    KBD --> APPLY
    PICK --> APPLY
    APPLY --> HTML
    APPLY --> SWAP
    APPLY --> STORE
    SWAP --> HERO
    SWAP --> FOOT
```
Sources: [site/js/main.js:358-450](), [site/index.html:123-135]()

---

# Page: CSS Architecture (tokens, base, sections, components)

# 4.1 CSS Architecture (tokens, base, sections, components)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/components.css](site/css/components.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [site/index.html](site/index.html)

</details>



Hallmark utilizes a tiered CSS architecture designed to maintain strict design discipline while allowing for high-variance theme swapping. The system is built on a four-file stack that separates semantic definitions, geometric resets, structural layout logic, and component-level overrides.

### The Four-File Stack

The architecture is split into functional layers to ensure that changing a theme (a data attribute swap) recomputes the entire visual identity without requiring changes to the HTML structure.

| File | Responsibility | Key Entities |
|:---|:---|:---|
| `tokens.css` | Semantic variable definitions | `--color-paper`, `--font-display`, `--space-md` |
| `base.css` | Global resets and typography primitives | `html`, `body`, `h1-h4`, `.tnum`, `.label` |
| `sections.css` | Layout engine and structural fingerprints | `.page`, `.section`, `.examples-rail` |
| `components.css` | Component archetypes and interactive states | `.banner`, `.wordmark`, `.fig-corners`, `.pulse` |

**Sources:** [site/css/tokens.css:1-8](), [site/css/base.css:1-1](), [site/css/sections.css:1-1](), [site/css/components.css:1-1]()

---

### 1. Token Architecture (`tokens.css`)

The `tokens.css` file serves as the single source of truth for the Hallmark design system. It defines variables for 20+ themes using the `[data-theme="name"]` selector pattern [site/css/tokens.css:7-8]().

#### Color System (OKLCH)
Hallmark uses `oklch()` for color definitions to ensure perceptual uniformity across themes. The semantic naming convention follows a "Paper/Ink" metaphor:
*   **Paper:** Background surfaces (`--color-paper` through `--color-paper-3`) [site/css/tokens.css:16-18]().
*   **Ink:** Text and primary content (`--color-ink`, `--color-ink-2`) [site/css/tokens.css:23-24]().
*   **Rule:** Borders and dividers (`--color-rule`, `--color-rule-2`) [site/css/tokens.css:19-20]().
*   **Accent:** High-contrast highlights (`--color-accent`) [site/css/tokens.css:25-25]().

#### Typography & Spacing
Themes define distinct font stacks for `--font-display`, `--font-body`, and `--font-mono` [site/css/tokens.css:29-33](). Spacing follows a fixed 4pt-based scale from `--space-3xs` (0.125rem) to `--space-5xl` (13rem) [site/css/tokens.css:61-71]().

**Sources:** [site/css/tokens.css:10-112](), [site/css/tokens.css:120-153]()

---

### 2. Base & Geometry (`base.css`)

This layer handles the physical properties of the document and standardizes typography primitives.

*   **Theme Transitions:** A global transition rule is applied to background, color, and borders to ensure theme swaps feel "intentional" rather than jarring [site/css/base.css:35-66]().
*   **Overflow Safety:** The `html` and `body` tags use `overflow-x: clip` [site/css/base.css:74-89](). This is preferred over `hidden` because it allows `position: sticky` descendants to function correctly while preventing horizontal "slop" [site/css/base.css:72-75]().
*   **Typography Primitives:** Standardizes `h1` through `h4` using theme tokens, including support for variable font axes like `opsz` (Optical Size) and `SOFT` [site/css/base.css:110-126]().

**Sources:** [site/css/base.css:35-66](), [site/css/base.css:72-90](), [site/css/base.css:110-126]()

---

### 3. Layout Engine (`sections.css`)

The layout engine uses a "Section-based" approach where the `.page` acts as a grid container [site/css/sections.css:4-14]().

#### Structural Fingerprints
The layout behavior is governed by `sections.css`, which implements the "Full-Bleed Rail" pattern.
*   **`.examples-rail`**: A horizontal scrolling container that escapes the page gutter using `margin-inline: calc(50% - 50vw)` [site/css/sections.css:202-203]().
*   **`.rail-edge`**: A calculated variable that ensures the first item in a full-bleed rail aligns perfectly with the standard page gutter [site/css/sections.css:204-205]().

#### The Slot System
Structural regions intended for AI-generated content or theme-specific archetypes are wrapped in `.slot` containers [site/css/sections.css:17-20]().

### CSS Architecture Data Flow
This diagram illustrates how theme attributes on the root element cascade through the CSS stack to produce the final rendered UI.

Title: CSS Architecture Cascade
```mermaid
graph TD
    subgraph "DOM State"
        A["html[data-theme='riso']"]
    end

    subgraph "CSS Stack"
        B["tokens.css"]
        C["base.css"]
        D["sections.css"]
        E["components.css"]
    end

    subgraph "Rendered Entities"
        F[".page (Grid Layout)"]
        G[".banner (Sticky Nav)"]
        H[".section__title (Display Font)"]
        I[".examples-rail (Full Bleed)"]
    end

    A --> B
    B -- "Variables (--color-paper, --font-display)" --> C
    B -- "Spacing (--space-xl, --page-gutter)" --> D
    B -- "Radii (--radius-card)" --> E
    
    C --> H
    D --> F
    D --> I
    E --> G
```
**Sources:** [site/index.html:2-2](), [site/css/tokens.css:7-8](), [site/css/sections.css:4-14](), [site/css/components.css:30-48]()

---

### 4. Component Overrides (`components.css`)

`components.css` contains the definitions for UI elements that are "theme-aware." Components often have a base style that is then modified by specific theme selectors.

#### Key Component Classes
*   **`.banner`**: The sticky top navigation that holds the theme picker. It uses `--z-sticky-nav` (300) to ensure it stays above in-page sticky elements like section headers [site/css/components.css:30-48]().
*   **`.wordmark`**: The primary branding element. It swaps from standard sans-serif to heavy uppercase display type for themes like `manifesto` [site/css/components.css:4-19]().
*   **`.fig-corners`**: A utility used to apply theme-specific border radii (e.g., rounded for `garden`, square for `specimen`) [site/css/tokens.css:82-90]().

#### Utility Patterns
*   **`.tnum`**: Enables tabular numbers for alignment in data displays [site/css/base.css:177-177]().
*   **`.pulse`**: A standard animation for interactive indicators.
*   **`.label`**: A utility for small-caps, tracked-out metadata [site/css/base.css:141-148]().

### Component Mapping: Natural Language to Code
This diagram maps high-level design concepts to the specific CSS classes and variables used in the implementation.

Title: Design Concept to Code Entity Mapping
```mermaid
graph LR
    subgraph "Design Concepts"
        NC1["Editorial Spacing"]
        NC2["Interactive Feedback"]
        NC3["Layout Geometry"]
        NC4["Brand Identity"]
    end

    subgraph "Code Entities"
        CE1["--space-3xl"]
        CE2[".banner__install:hover"]
        CE3[".page { display: grid }"]
        CE4[".wordmark"]
        CE5[".tnum"]
    end

    NC1 --- CE1
    NC2 --- CE2
    NC3 --- CE3
    NC4 --- CE4
    NC4 --- CE5
```
**Sources:** [site/css/tokens.css:69-69](), [site/css/components.css:92-98](), [site/css/sections.css:4-7](), [site/css/components.css:4-11](), [site/css/base.css:177-177]()

---

### Implementation Details: The Rail Pattern

The "Full-Bleed Rail" is a signature Hallmark layout technique defined in `sections.css`. It allows content to span the entire width of the viewport while maintaining alignment with the central content column.

| Property | Value / Logic | Purpose |
|:---|:---|:---|
| `width` | `100vw` | Forces container to viewport width [site/css/sections.css:202-202]() |
| `margin-inline` | `calc(50% - 50vw)` | Centers the full-width element relative to the parent [site/css/sections.css:203-203]() |
| `--rail-edge` | `max(var(--page-gutter), calc((100vw - var(--page-max)) / 2 + var(--page-gutter)))` | Calculates the exact offset needed to align content with the grid [site/css/sections.css:204-204]() |
| `scroll-snap-type` | `x mandatory` | Ensures smooth, focused horizontal scrolling [site/css/sections.css:195-195]() |

**Sources:** [site/css/sections.css:190-218]()

---

# Page: Theme Engine & JavaScript (main.js)

# Theme Engine & JavaScript (main.js)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/components.css](site/css/components.css)
- [site/index.html](site/index.html)
- [site/js/main.js](site/js/main.js)

</details>



The Hallmark landing page is a living demonstration of the design skill's capabilities. It utilizes a custom JavaScript engine to swap between 20 distinct themes and structural archetypes dynamically without a page reload. This system dogfoods the microinteraction patterns defined in the Hallmark ruleset, managing theme persistence, component swapping, and interaction logic.

## The Theme Engine Pipeline

The theme engine operates through a coordinated pipeline that manages state (via `localStorage` and URL parameters), visual styles (via the `data-theme` attribute), and structural content (via the archetype system).

### Core Initialization
On load, the engine determines the active theme using a priority sequence: `?theme=` URL parameter → `localStorage` → default (`hum`) [site/index.html:65-71](). To prevent a Flash of Unstyled Content (FOUC), the script executes in the `<head>` before the body paints [site/index.html:64-91]().

### `applyTheme(id, updateUrl)`
The `applyTheme` function is the central coordinator for all theme changes [site/js/main.js:387-418]().

1.  **State Update**: Updates the `data-theme` attribute on the `<html>` element, triggering CSS variable swaps defined in `tokens.css` [site/js/main.js:390]().
2.  **Persistence**: Saves the selection to `localStorage` [site/js/main.js:391]().
3.  **UI Sync**: Updates the theme picker UI, including the ordinal counter (e.g., "01 / 20") and the theme name [site/js/main.js:395-403]().
4.  **Archetype Swap**: Calls `swapArchetypes(id)` to rebuild structural sections of the page [site/js/main.js:406]().
5.  **Scroll Fix**: Implements a "scroll-jump fix" to ensure the user's relative position is maintained even if the new archetype has a different height [site/js/main.js:410-415]().

### `swapArchetypes(themeId)`
This function handles the structural "redesign" of the page. It looks up the theme's specific layout requirements in the `ARCHETYPES` registry and injects the corresponding `<template>` content into the DOM [site/js/main.js:353-385]().

1.  **Lookup**: Retrieves the hero and footer types from the `ARCHETYPES` mapping [site/js/main.js:354]().
2.  **Template Retrieval**: Selects the `<template>` element with the ID `hero-[type]` [site/js/main.js:359]().
3.  **Interpolation**: Passes the template content through `interpolate()` to inject theme-specific copy fixtures [site/js/main.js:361]().
4.  **Injection**: Replaces the inner HTML of the `slot--hero` and `slot--foot` containers [site/js/main.js:362-378]().

### Data Flow: Theme Selection to Render
The following diagram illustrates how a theme ID flows through the system to transform the UI.

**Theme Transformation Flow**
```mermaid
graph TD
    A["User Input (T-Key / Dropdown)"] --> B["applyTheme(id)"]
    B --> C["document.documentElement.dataset.theme = id"]
    B --> D["localStorage.setItem('hallmark-theme', id)"]
    B --> E["swapArchetypes(id)"]
    
    subgraph "Structural Engine"
    E --> F["ARCHETYPES Registry Lookup"]
    F --> G["Get Template (e.g., #hero-marquee)"]
    G --> H["interpolate(template, COPY[id])"]
    H --> I["Update .slot--hero"]
    end
    
    subgraph "CSS Engine"
    C --> J["tokens.css: [data-theme='id']"]
    J --> K["CSS Variable Swap (Paper/Ink/Accent)"]
    end
```
Sources: [site/js/main.js:353-385](), [site/js/main.js:387-418](), [site/css/tokens.css:1-50]()

---

## Registries and Mappings

The engine relies on three primary data structures to define the identity of each theme.

### 1. The Theme Registry (`THEMES`)
A simple key-value pair mapping theme IDs to their display names (e.g., `hum: "Hum"`) [site/js/main.js:42-63]().

### 2. The Archetype Registry (`ARCHETYPES`)
Maps themes to structural tuples. This ensures that switching themes doesn't just change colors, but also the physical layout of the hero and footer [site/js/main.js:70-91]().

| Theme | Hero Archetype | Footer Archetype |
| :--- | :--- | :--- |
| `specimen` | `marquee` | `colophon` |
| `newsprint` | `split` | `colophon` |
| `garden` | `letter` | `colophon` |
| `almanac` | `stat-led` | `colophon` |
| `hum` | `hum` | `colophon` |

### 3. Copy Fixtures (`COPY`)
A deep object containing theme-specific strings (eyebrows, ledes, quotes, stats) used by the `interpolate` system to give each theme a unique "voice" [site/js/main.js:135-334]().

Sources: [site/js/main.js:42-63](), [site/js/main.js:70-91](), [site/js/main.js:135-334]()

---

## Interaction Logic

### Keyboard Shortcuts
The site supports rapid theme exploration via keyboard listeners [site/js/main.js:527-548]():
*   **T**: Shuffles to the next theme in the registry.
*   **Shift + T**: Shuffles to the previous theme.
*   **R**: Resets to the default theme (`hum`).

### The Easter Egg Rate-Limiter
To prevent epilepsy-inducing rapid shuffling, the "T" key shuffle includes a rate-limiter. If a user triggers a shuffle, a 150ms lockout period is enforced before the next shuffle can occur [site/js/main.js:530-532]().

### Stale-While-Revalidate GitHub Stars
The GitHub star count in the banner is fetched from the GitHub API. To avoid rate-limiting and improve performance, the count is cached in `localStorage` for 1 hour [site/js/main.js:439-470](). If the cache is present but stale, the UI displays the cached value while fetching the fresh count in the background.

### Hover-to-Play Video
Videos with the `data-hover-play` attribute exhibit different behaviors based on device capability [site/js/main.js:11-39]():
*   **Desktop (Hover)**: Videos are paused on load. They play on `mouseenter` or `focusin` and reset to the first frame on `mouseleave` or `focusout`.
*   **Touch**: Videos autoplay continuously to showcase motion on mobile devices.

**Interaction Logic Architecture**
```mermaid
graph TD
    subgraph "Event Listeners"
    KBD["window.addEventListener('keydown')"]
    HOV["video[data-hover-play].addEventListener('mouseenter')"]
    end

    KBD -- "Key 'T'" --> RL["Rate Limiter (150ms)"]
    RL -- "Passed" --> SHUF["Shuffle Logic"]
    SHUF --> AT["applyTheme()"]

    HOV --> PLAY["video.play()"]
    
    subgraph "External Data"
    GHA["GitHub API Fetch"] --> LS["localStorage (1hr Cache)"]
    LS --> UI["[data-star-count]"]
    end
```
Sources: [site/js/main.js:11-39](), [site/js/main.js:439-470](), [site/js/main.js:527-548]()

---

## Template System (`interpolate`)

The `interpolate` function is a lightweight regex-based template engine. It takes a string (from a `<template>`'s innerHTML) and an object of data, replacing `{{key}}` tokens with their corresponding values from the `COPY` registry [site/js/main.js:336-342]().

```javascript
// Example implementation detail
function interpolate(str, data) {
  return str.replace(/\{\{(.*?)\}\}/g, (match, key) => {
    return data[key.trim()] || "";
  });
}
```
This system allows the structural archetypes to remain generic while the theme engine provides the specific "personality" and copy [site/js/main.js:361]().

Sources: [site/js/main.js:336-342](), [site/js/main.js:361]()

---

# Page: DOM Archetypes & Slot System

# DOM Archetypes & Slot System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/components.css](site/css/components.css)
- [site/index.html](site/index.html)
- [site/js/main.js](site/js/main.js)

</details>



The DOM Archetype and Slot System is the structural engine that allows the Hallmark landing page to transform its entire layout and componentry when a theme is switched. Rather than merely swapping CSS variables, the system uses a **Slot-and-Template** pattern to hot-swap DOM fragments, ensuring that each theme utilizes distinct HTML structures (archetypes) defined in the Component Cookbook.

## Core Slot Architecture

The landing page defines two primary "slots" within the DOM that serve as injection points for theme-specific archetypes. These containers are empty or hold default content on initial load and are populated dynamically by `main.js`.

| Slot Name | DOM Selector | Purpose |
| :--- | :--- | :--- |
| **Hero Slot** | `.slot--hero` | Injects the primary top-of-page layout (e.g., Marquee, Split, Stat-led). |
| **Footer Slot** | `.slot--foot` | Injects the bottom-of-page closure (e.g., Colophon). |

These slots are defined in the main document structure:
[site/index.html:199-200]()
[site/index.html:565-566]()

**Sources:** [site/index.html:199-200](), [site/index.html:565-566]()

## The Archetype Registry

The system maps each of the 20+ themes to a specific "tuple" of archetypes. This mapping is defined in the `ARCHETYPES` constant. This ensures that a theme like `garden` always receives the `letter` hero, while `newsprint` receives the `split` hero.

### Mapping Logic
[site/js/main.js:70-91]()

| Theme | Hero Archetype | Footer Archetype |
| :--- | :--- | :--- |
| `specimen` | `marquee` | `colophon` |
| `garden` | `letter` | `colophon` |
| `almanac` | `stat-led` | `colophon` |
| `newsprint` | `split` | `colophon` |
| `hum` | `hum` | `colophon` |

**Sources:** [site/js/main.js:70-91]()

## Template System & Data Population

Archetypes are stored in `<template>` tags at the bottom of `index.html`. These templates contain the semantic HTML structure for each component but use placeholders (e.g., `{{title}}`) that are populated at runtime.

### Key Templates
*   `#hero-marquee`: A full-width display layout. [site/index.html:585-612]()
*   `#hero-split`: A two-column layout with imagery. [site/index.html:614-635]()
*   `#hero-stat-led`: A layout emphasizing numerical data. [site/index.html:637-658]()
*   `#hero-letter`: A typographic layout resembling a formal letter. [site/index.html:660-686]()
*   `#footer-colophon`: A structured footer with site metadata. [site/index.html:734-774]()

### The Interpolation Pipeline
The `interpolate(templateId, data)` function performs the following steps:
1.  Clones the content of the specified `<template>`.
2.  Replaces all `{{key}}` placeholders with values from the `COPY` object [site/js/main.js:135-155]().
3.  Returns a document fragment ready for injection.

**Sources:** [site/index.html:585-774](), [site/js/main.js:135-155](), [site/js/main.js:278-292]()

## Data-Theme: The Single Source of Truth

The `data-theme` attribute on the `<html>` element serves as the master toggle for the entire design system. 

### Implementation Flow
1.  **Persistence:** The theme is retrieved from `localStorage` or URL parameters (`?theme=`) before the first paint to prevent flashing [site/index.html:64-71]().
2.  **CSS Variable Swaps:** Changing `[data-theme]` triggers the CSS variable overrides defined in `tokens.css`. For example, `[data-theme="terminal"]` changes `--color-paper` to a dark green/black and swaps typography to mono faces [site/css/components.css:21-24]().
3.  **DOM Sync:** The `applyTheme()` function updates the `data-theme` attribute, which then triggers the `swapArchetypes()` function to update the physical DOM structure [site/js/main.js:315-345]().

### Visual Logic: Theme to DOM Transformation
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User selects 'Terminal' theme"]
    end

    subgraph "Code Entity Space"
        Trigger["main.js: applyTheme('terminal')"]
        Attr["document.documentElement.dataset.theme = 'terminal'"]
        Registry["ARCHETYPES['terminal'] -> {hero: 'marquee'}"]
        Template["template#hero-marquee"]
        Inject["slot--hero.appendChild()"]
        
        Trigger --> Attr
        Trigger --> Registry
        Registry --> Template
        Template --> Inject
    end

    subgraph "CSS Variable Space"
        Tokens["tokens.css: [data-theme='terminal']"]
        Vars["--color-paper: #050505; --font-body: 'Geist Mono';"]
        
        Attr --> Tokens
        Tokens --> Vars
    end
```

**Sources:** [site/index.html:64-71](), [site/js/main.js:315-345](), [site/css/tokens.css:1-50]()

## Entrance Animations

The system manages two types of entrances: the initial page load and the per-archetype injection.

1.  **Font-Ready Gate:** To prevent Flash of Unstyled Text (FOUT), the `<body>` is hidden (`opacity: 0`) until `document.fonts.ready` resolves. At that point, `data-fonts-ready` is set on `<html>`, triggering a 280ms fade-in [site/index.html:35-51]().
2.  **Archetype Transitions:** When `swapArchetypes()` is called, the old content is cleared and new content is injected. Elements with the `.reveal` class are immediately given the `.is-in` class to ensure clean scrolling [site/js/main.js:7-9]().

### Implementation Diagram: Component Hot-Swapping
```mermaid
sequenceDiagram
    participant JS as main.js (applyTheme)
    participant DOM as DOM (slot--hero)
    participant TPL as <template> (hero-marquee)
    participant CSS as CSS (tokens.css)

    JS->>DOM: Clear current innerHTML
    JS->>TPL: Clone content & Interpolate {{title}}
    TPL-->>JS: DocumentFragment
    JS->>DOM: appendChild(Fragment)
    JS->>CSS: Update [data-theme] attribute
    Note over CSS: Variable values swap instantly
    DOM->>DOM: Trigger .reveal animations
```

**Sources:** [site/index.html:35-51](), [site/js/main.js:7-9](), [site/js/main.js:330-345]()

---

# Page: Example Implementations

# Example Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/examples/cobalt-01/index.html](site/examples/cobalt-01/index.html)
- [site/examples/garden-01/index.html](site/examples/garden-01/index.html)
- [site/examples/hum-07/index.html](site/examples/hum-07/index.html)
- [site/examples/hum-07/script.js](site/examples/hum-07/script.js)
- [site/examples/hum-07/styles.css](site/examples/hum-07/styles.css)
- [site/examples/hum-07/tokens.css](site/examples/hum-07/tokens.css)
- [site/examples/scroll-demos.json](site/examples/scroll-demos.json)

</details>



This page provides an overview of the standalone reference implementations and theme demos located in the `site/examples/` directory. These examples serve as the "ground truth" for the Hallmark design system, demonstrating how catalog themes and custom design paths manifest in production-ready code. They are also used as the source material for the Remotion-based scroll-capture pipeline that generates the video previews seen on the Hallmark landing page.

## Overview of the Example Gallery

The `site/examples/` directory contains two distinct categories of implementations:
1.  **Catalog Themes**: Standardized implementations of the 20 named Hallmark themes (e.g., Garden, Cobalt, Hum).
2.  **Custom Themes**: "Made-to-measure" examples that demonstrate the system's flexibility beyond the standard catalog.

Each example is a self-contained project following a strict three-file architecture:
*   `index.html`: The semantic structure and [Macrostructures](#2.3) definition.
*   `tokens.css`: The theme-specific variables (Paper, Ink, Accent, Typography).
*   `styles.css`: The layout logic and structural fingerprints.
*   `script.js`: Optional interaction logic (e.g., scroll-morphing navs).

### Implementation Workflow

```mermaid
graph TD
    subgraph "Source Space"
        A["index.html (Macrostructure)"]
        B["tokens.css (Theme Tokens)"]
        C["styles.css (Structural Fingerprint)"]
    end

    subgraph "Remotion Capture Pipeline"
        D["scroll-demos.json"] --> E["Remotion Composition"]
        E --> F["Puppeteer Headless Browser"]
        F --> G[".mp4 Scroll Preview"]
    end

    A & B & C --> D
    G --> H["site/_tests/_thumbs/"]
```
Sources: [site/examples/scroll-demos.json:1-17]()

---

## Reference Implementation: Hum-07

The `hum-07` example (Bubble) is a canonical reference for the **Narrative Workflow** macrostructure. It demonstrates the use of a multi-accent palette on a cream background, featuring the `N10` floating-on-scroll morphing navigation.

### Key Technical Entities
| Entity | Role | Code Pointer |
| :--- | :--- | :--- |
| `data-theme="hum"` | Single source of truth for CSS variable swaps. | [site/examples/hum-07/index.html:2-2]() |
| `.nav.is-floating` | Class toggled via JS to morph the header into a pill. | [site/examples/hum-07/script.js:11-11]() |
| `--color-mint` | The lead accent carrying primary CTAs. | [site/examples/hum-07/tokens.css:30-31]() |
| `.stage` | IntersectionObserver-tracked elements for scroll reveals. | [site/examples/hum-07/script.js:52-56]() |

Sources: [site/examples/hum-07/index.html:1-36](), [site/examples/hum-07/tokens.css:11-43](), [site/examples/hum-07/script.js:5-18]()

---

## Capture Pipeline (scroll-demos.json)

The `scroll-demos.json` file acts as the manifest for automated visual validation and marketing asset generation. It defines the viewport, frames per second (FPS), and duration for each demo to be processed by Remotion.

| Slug | Group | Theme | Purpose |
| :--- | :--- | :--- | :--- |
| `cobalt-01` | theme | Cobalt | Content extraction API (Distil) |
| `hum-07` | theme | Hum | Guided sourdough app (Bubble) |
| `custom-03` | custom | N/A | Tea menu as a periodic table |

Sources: [site/examples/scroll-demos.json:5-16]()

---

## Sub-Topic Detail

### Catalog Theme Examples
These examples demonstrate the standard Hallmark themes applied to specific briefs. They validate the "Paper Band" classification and ensure that themes like `Garden` (Newspaper/Editorial) or `Cobalt` (Developer/Modern) maintain their distinct visual fingerprints when implemented from scratch.
For details, see [Catalog Theme Examples](#5.1).

### Custom Theme Examples
The `custom-01` through `custom-05` examples showcase the "made-to-measure" path. These bypass the standard theme catalog to create unique identities, such as the `custom-01` letterpress poem or the `custom-04` repair-café manifesto. These are governed by the `anti-patterns.md` ruleset to ensure they remain "Hallmark-quality" despite their unique styles.
For details, see [Custom Theme Examples](#5.2).

---

## Code Entity Map

The following diagram bridges the high-level design concepts to the specific file entities found in the examples.

```mermaid
graph LR
    subgraph "Natural Language (Design Intent)"
        Direction1["'A clean dev-tool API page'"]
        Direction2["'A rustic, editorial honey shop'"]
    end

    subgraph "Code Entity Space (site/examples/)"
        direction LR
        Entity1["cobalt-01/index.html"]
        Entity2["garden-01/index.html"]
        
        Token1["cobalt-01/tokens.css"]
        Token2["garden-01/tokens.css"]
        
        Style1["cobalt-01/styles.css"]
        Style2["garden-01/styles.css"]
    end

    Direction1 --> Entity1
    Direction1 --> Token1
    Direction1 --> Style1

    Direction2 --> Entity2
    Direction2 --> Token2
    Direction2 --> Style2
```
Sources: [site/examples/cobalt-01/index.html:1-16](), [site/examples/garden-01/index.html:1-15]()

---

# Page: Catalog Theme Examples

# Catalog Theme Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/examples/bananastudio/.hallmark/log.json](site/examples/bananastudio/.hallmark/log.json)
- [site/examples/bananastudio/index.html](site/examples/bananastudio/index.html)
- [site/examples/carnival-01/index.html](site/examples/carnival-01/index.html)
- [site/examples/cobalt-01/index.html](site/examples/cobalt-01/index.html)
- [site/examples/garden-01/index.html](site/examples/garden-01/index.html)
- [site/examples/garden-01/tokens.css](site/examples/garden-01/tokens.css)
- [site/examples/hum-07/index.html](site/examples/hum-07/index.html)
- [site/examples/hum-07/script.js](site/examples/hum-07/script.js)
- [site/examples/hum-07/styles.css](site/examples/hum-07/styles.css)
- [site/examples/hum-07/tokens.css](site/examples/hum-07/tokens.css)
- [site/examples/press-01/index.html](site/examples/press-01/index.html)
- [site/examples/riso-01/index.html](site/examples/riso-01/index.html)
- [site/examples/scroll-demos.json](site/examples/scroll-demos.json)

</details>



This page provides a technical walkthrough of the reference implementations for Hallmark's named catalog themes. These examples serve as the "Gold Standard" for how the Hallmark skill should implement specific genres, macrostructures, and design tokens.

## Implementation Architecture

Each example in the `site/examples/` directory follows a strict, self-contained structure. This ensures that the design logic for a specific theme (e.g., `garden`, `cobalt`) is decoupled from the main landing page engine while remaining representative of the Hallmark generation output.

### Per-Example File Structure
| File | Role |
| :--- | :--- |
| `index.html` | The semantic markup, often utilizing specific component archetypes (e.g., N10 nav, Ft5 footer) [site/examples/hum-07/index.html:18-36](). |
| `tokens.css` | The theme-specific source of truth for OKLCH colors, typography scales, and spacing [site/examples/hum-07/tokens.css:11-108](). |
| `styles.css` | The layout and component logic, including "Structural Fingerprints" and CSS-art hero enrichment [site/examples/hum-07/styles.css:1-15](). |
| `script.js` | (Optional) Micro-interactions such as scroll-morphing navs, counter tick-ups, or intersection observers [site/examples/hum-07/script.js:1-81](). |

### Data Flow: Theme to Render
The following diagram illustrates how a specific example (e.g., `hum-07`) transitions from raw tokens to a rendered page.

**Theme Implementation Pipeline**
```mermaid
graph TD
    subgraph "Token Space"
        T["tokens.css"] -- "CSS Variables" --> S["styles.css"]
    end

    subgraph "Logic Space"
        J["script.js"] -- "IntersectionObserver" --> DOM["DOM Elements"]
        J -- "classList.toggle" --> NAV["Nav Morphing"]
    end

    subgraph "Structure Space"
        H["index.html"] -- "data-theme='hum'" --> B["body"]
        H -- "Semantic Slots" --> SEC["Sections"]
    end

    T --> B
    S --> SEC
    DOM --> SEC
    NAV --> SEC
```
**Sources:** [site/examples/hum-07/index.html:2-14](), [site/examples/hum-07/tokens.css:11-35](), [site/examples/hum-07/script.js:5-18]().

---

## Catalog Examples Walkthrough

### 1. Garden (garden-01)
*   **Genre:** Editorial / Modern Botanical.
*   **Macrostructure:** Long Document.
*   **Key Features:** Uses `Young Serif` for a high-contrast editorial feel [site/examples/garden-01/tokens.css:35-40](). Features "Tier-A" CSS art for a honeycomb background and an SVG-based honey jar enrichment [site/examples/garden-01/index.html:57-91]().
*   **Tokens:** Utilizes an "Oat-Cream" paper color (`oklch(95.5% 0.022 92)`) and "Botanical Ink" (`oklch(24% 0.052 152)`) [site/examples/garden-01/tokens.css:11-19]().

### 2. Press (press-01)
*   **Genre:** Modern Minimal / Typographic Studio.
*   **Macrostructure:** Side-Rail (N3).
*   **Key Features:** A vertical navigation rail that serves as a typographic argument [site/examples/press-01/index.html:25-41](). Includes a "Living Specimen" hero where users can manipulate variable font axes (Weight, Width, Optical Size) [site/examples/press-01/index.html:61-87]().

### 3. Riso (riso-01)
*   **Genre:** Playful / Print Fair.
*   **Macrostructure:** Uniform Grid.
*   **Key Features:** Emulates Risograph printing through CSS `multiply` blending and intentional "off-register" misalignments [site/examples/riso-01/index.html:63-73](). Uses a three-ink overprint layer system (Yellow, Cyan, Pink) [site/examples/riso-01/index.html:66-71]().

### 4. Cobalt (cobalt-01)
*   **Genre:** Modern Minimal / Developer Tool.
*   **Macrostructure:** Asymmetric Hero.
*   **Key Features:** High-density developer aesthetic featuring code cards with request/response examples [site/examples/cobalt-01/index.html:71-98](). Uses `Space Grotesk` and `JetBrains Mono` for a technical feel [site/examples/cobalt-01/index.html:12]().

### 5. Carnival (carnival-01)
*   **Genre:** Playful / Record Label.
*   **Macrostructure:** Marquee Hero (H1).
*   **Key Features:** Brutalist slab typography and a continuous scrolling marquee strip [site/examples/carnival-01/index.html:39-78](). Employs high-energy duo-tone halftones for artist imagery [site/examples/carnival-01/index.html:84-133]().

### 6. Hum (hum-07)
*   **Genre:** Atmospheric / Narrative App.
*   **Macrostructure:** Narrative Workflow.
*   **Key Features:** A floating-on-scroll morphing navigation (N10) [site/examples/hum-07/script.js:6-18](). It uses a multi-accent palette on a cream background to represent different stages of a process (Feed, Mix, Prove, Bake) [site/examples/hum-07/tokens.css:14-35]().

---

## Multi-Page Demo: BananaStudio

The `bananastudio` example demonstrates a more complex implementation, featuring interactive components and a full service-oriented landing page.

*   **Interactive Slider:** Implements a before/after comparison slider for AI headshots using a range input to control a CSS variable `--pos` [site/examples/bananastudio/index.html:57-78]().
*   **Bento-style Gallery:** A sophisticated grid layout (`.gallery`) that mixes feature tiles with portrait tiles [site/examples/bananastudio/index.html:106-135]().
*   **Typography:** Combines `Fraunces` (Serif) for display with `Geist` (Sans) for UI elements [site/examples/bananastudio/index.html:12]().

---

## Capture Pipeline: scroll-demos.json

Hallmark uses **Remotion** to generate automated video previews of these examples for the main site gallery. The `scroll-demos.json` file serves as the configuration for this pipeline.

### Pipeline Configuration
| Property | Purpose |
| :--- | :--- |
| `viewport` | Standardizes capture at 1280x800 [site/examples/scroll-demos.json:3](). |
| `durationSec` | Controls the scroll speed based on page length (e.g., 16s for Cobalt, 12s for Carnival) [site/examples/scroll-demos.json:6-7](). |
| `out` | Defines the destination path for the `.mp4` loop in `_tests/_thumbs/` [site/examples/scroll-demos.json:6](). |

**Code to Visual Pipeline**
```mermaid
graph LR
    subgraph "Input"
        DIR["site/examples/slug/"] -- "Source Files" --> R["Remotion Composition"]
        JSON["scroll-demos.json"] -- "Config (Duration/URL)" --> R
    end

    subgraph "Process"
        R -- "Load in <Iframe>" --> SCR["Animate scrollTop"]
        SCR -- "Ease In/Out" --> REND["Render Engine"]
    end

    subgraph "Output"
        REND -- ".mp4" --> VID["_tests/_thumbs/"]
        VID -- "data-hover-play" --> WEB["index.html Gallery"]
    end
```
**Sources:** [site/examples/scroll-demos.json:2-9]().

### Captured Demos
The pipeline currently tracks the following groups:
1.  **Themes:** `cobalt-01`, `carnival-01`, `lumen-01`, `hum-07` [site/examples/scroll-demos.json:6-9]().
2.  **Custom Bespoke:** `custom-01` through `custom-05`, representing unique use cases like letterpress poems and tea menus [site/examples/scroll-demos.json:11-15]().

**Sources:**
- `site/examples/scroll-demos.json`
- `site/examples/hum-07/index.html`
- `site/examples/hum-07/tokens.css`
- `site/examples/hum-07/styles.css`
- `site/examples/hum-07/script.js`
- `site/examples/garden-01/index.html`
- `site/examples/garden-01/tokens.css`
- `site/examples/press-01/index.html`
- `site/examples/riso-01/index.html`
- `site/examples/cobalt-01/index.html`
- `site/examples/carnival-01/index.html`
- `site/examples/bananastudio/index.html`

---

# Page: Custom Theme Examples

# Custom Theme Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/examples/custom-01/index.html](site/examples/custom-01/index.html)
- [site/examples/custom-01/styles.css](site/examples/custom-01/styles.css)
- [site/examples/custom-02/index.html](site/examples/custom-02/index.html)
- [site/examples/custom-02/styles.css](site/examples/custom-02/styles.css)
- [site/examples/custom-03/index.html](site/examples/custom-03/index.html)
- [site/examples/custom-03/styles.css](site/examples/custom-03/styles.css)
- [site/examples/custom-04/styles.css](site/examples/custom-04/styles.css)
- [site/examples/custom-05/styles.css](site/examples/custom-05/styles.css)
- [skills/hallmark/references/anti-patterns.md](skills/hallmark/references/anti-patterns.md)

</details>



This page details the **made-to-measure design path** in Hallmark, specifically focusing on the `custom-01` through `custom-05` reference implementations and the named boutique examples like `hyperlane`, `najm`, `tally`, and `wayfare`. Unlike catalog themes that rotate through a fixed set of archetypes, custom themes demonstrate how Hallmark breaks from standard AI patterns to create bespoke, genre-specific experiences.

## Purpose and Scope

Custom theme examples serve as the "high-water mark" for Hallmark's generation capabilities. They are used to:
1.  **Validate the "Anti-Pattern" Gates:** Ensure the skill can avoid common LLM tells like the "3-column feature grid" or "purple-gradient hero" [skills/hallmark/references/anti-patterns.md:1-25]().
2.  **Demonstrate Macrostructure Diversity:** Show how a page can be structured as a physical object (ticket, broadside) or a specialized tool (periodic table, waveform timeline) rather than a generic landing page [site/examples/custom-02/styles.css:1-3](), [site/examples/custom-03/styles.css:1-3]().
3.  **Provide Reference Code:** Offer clean, documented CSS and HTML that the AI can study to learn sophisticated layout techniques like `oklch` color mixing and `clamp()` scaling [site/examples/custom-01/styles.css:11-30]().

## The Custom-0X Series

These examples represent specific "bespoke" briefs that force the system away from standard SaaS layouts.

### Implementation Overview

| Example | Concept | Key Code Features |
| :--- | :--- | :--- |
| **Custom-01** | **Broadside Poem** | No nav/hero; uses a `radial-gradient` "deckle" to simulate paper on a press bed [site/examples/custom-01/styles.css:21-30](). |
| **Custom-02** | **Sleeper Ticket** | The page is a physical ticket object with a perforated tear-edge and a validation stamp [site/examples/custom-02/styles.css:106-128](). |
| **Custom-03** | **Periodic Table** | An interactive grid where the menu is a taxonomy (rows = process, columns = body) [site/examples/custom-03/styles.css:1-7](). |
| **Custom-04** | **Broadsheet Manifesto** | A corner-cropped newsprint layout with halftone dot textures and registration marks [site/examples/custom-04/styles.css:67-102](). |
| **Custom-05** | **Tape Transport** | A vertical reel of tracks with a sticky waveform-timeline navigation [site/examples/custom-05/styles.css:154-185](). |

### Technical Detail: Custom-03 (Periodic Table)
The `custom-03` example utilizes a CSS Grid-based `ptable` where each tea blend is a `button` element containing metadata in `data-*` attributes [site/examples/custom-03/index.html:84-118](). This demonstrates a "content-as-interface" pattern where the primary navigation is the data itself.

**System Architecture: Data to Interface**

Title: Custom-03 Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        B["Brief: 'A tea menu as a periodic table'"]
    end

    subgraph "Code Entity Space"
        S["styles.css: .ptable"]
        H["index.html: .cell[data-fam]"]
        T["tokens.css: --color-paper"]
    end

    B -->|"Implies Structure"| S
    B -->|"Defines Metadata"| H
    B -->|"Sets Tone"| T
    
    H -->|"Grid Placement"| S
    S -->|"Theming"| T
```
Sources: [site/examples/custom-03/index.html:84-118](), [site/examples/custom-03/styles.css:1-7]()

## Governing Anti-Patterns

Custom themes are the primary defense against "Slop." The file `anti-patterns.md` governs the CSS emitted for these examples, ensuring they do not trigger the 58-gate validation suite's critical failures.

### Key AI Tells Defeated in Custom Themes
*   **The AI Nav (N1):** Custom themes avoid the "Wordmark-Left, Links-Center, CTA-Right" default. For example, `custom-03` uses an edge-aligned masthead [site/examples/custom-03/styles.css:75-93](), while `custom-01` has no navigation at all [site/examples/custom-01/index.html:20-21]().
*   **The 3-Column Grid:** Custom themes favor asymmetric spans or specialized grids (like the periodic table) over the standard icon-heading-body triplet [skills/hallmark/references/anti-patterns.md:23-27]().
*   **Pure Black/White:** All custom examples use `oklch` tints for "Paper" and "Ink" tokens to avoid synthetic-looking `#000` and `#fff` [site/examples/custom-01/styles.css:1-3](), [skills/hallmark/references/anti-patterns.md:53-58]().

**Validation Logic: Anti-Pattern to Implementation**

Title: Slop-Test Gate Logic
```mermaid
graph LR
    subgraph "Gate Check"
        G11["Gate 11: Purple Gradient?"]
        G75["Gate 75: Standard AI Nav?"]
        G23["Gate 23: 3-Column Feature?"]
    end

    subgraph "Custom Implementation"
        C1["custom-01: Cinnabar Accent"]
        C3["custom-03: Masthead Inner"]
        C5["custom-05: Waveform Timeline"]
    end

    G11 --"Resolved By"--> C1
    G75 --"Resolved By"--> C3
    G23 --"Resolved By"--> C5
```
Sources: [skills/hallmark/references/anti-patterns.md:11-16](), [skills/hallmark/references/anti-patterns.md:75-82](), [site/examples/custom-01/styles.css:1-3](), [site/examples/custom-05/styles.css:154-164]()

## Boutique Examples (Hyperlane, Najm, Tally, Wayfare)

These examples represent specific brand-first implementations that serve as visual benchmarks for the `hallmark study` verb.

*   **Hyperlane:** Focuses on high-contrast, technical layouts with terminal-inspired navigation.
*   **Najm:** Demonstrates "Atmospheric" genre principles with deep `oklch` backgrounds and high-polish typography.
*   **Tally/Wayfare:** Showcases modern-minimalist approaches to data-heavy or travel-focused briefs, emphasizing "Restraint" and "Hierarchy" axes [skills/hallmark/references/anti-patterns.md:2-3]().

## Structural Components

### The "Sheet" and "Stage" Pattern
Most custom themes use a "Sheet" or "Ticket" container that acts as a physical boundary for the design, rather than letting content float on an infinite canvas.

*   **custom-01:** `.sheet` with `.sheet__grain` [site/examples/custom-01/styles.css:61-81]().
*   **custom-02:** `#ticket` container with `.ticket` card stock simulation [site/examples/custom-02/styles.css:106-127]().
*   **custom-04:** `.sheet` with corner crop marks and registration targets [site/examples/custom-04/styles.css:91-110]().

### Navigation Archetypes
Custom themes often bypass the `ARCHETYPES` registry used by the landing page and instead implement bespoke routing:
*   **Waveform Scrubbing:** `custom-05` uses a `timeline__inner` with a `wave__played` clip-path driven by scroll position [site/examples/custom-05/styles.css:165-210]().
*   **Detachable Stub:** `custom-02` uses an `aside.stub` with a `barcode` and "Save to Wallet" actions [site/examples/custom-02/index.html:131-159]().

Sources: [site/examples/custom-01/styles.css:1-130](), [site/examples/custom-02/styles.css:1-240](), [site/examples/custom-03/styles.css:1-250](), [site/examples/custom-04/styles.css:1-205](), [site/examples/custom-05/styles.css:1-230](), [skills/hallmark/references/anti-patterns.md:1-109]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/_tests/07-foundry-compliance/brief.md](site/_tests/07-foundry-compliance/brief.md)
- [site/_tests/07-foundry-compliance/style.css](site/_tests/07-foundry-compliance/style.css)
- [site/_tests/README.md](site/_tests/README.md)
- [site/_tests/_thumbs/after-quiet-hour.png](site/_tests/_thumbs/after-quiet-hour.png)
- [site/_tests/_thumbs/audit-example.png](site/_tests/_thumbs/audit-example.png)
- [site/_tests/_thumbs/before-quiet-hour.png](site/_tests/_thumbs/before-quiet-hour.png)
- [site/_tests/_thumbs/carnival-01.jpg](site/_tests/_thumbs/carnival-01.jpg)
- [site/_tests/_thumbs/cobalt-01.jpg](site/_tests/_thumbs/cobalt-01.jpg)
- [site/_tests/_thumbs/custom-04.jpg](site/_tests/_thumbs/custom-04.jpg)
- [site/_tests/_thumbs/lumen-01.jpg](site/_tests/_thumbs/lumen-01.jpg)
- [site/_tests/_thumbs/uractivation-after-loop.mp4](site/_tests/_thumbs/uractivation-after-loop.mp4)

</details>



The `site/_tests/` directory serves as the primary validation ground for the Hallmark design skill. It contains a collection of landing pages generated by the AI across a spectrum of contrasting briefs, alongside functional tests for the CLI's core verbs. This suite ensures that the skill maintains its design philosophy—variety, structural integrity, and thematic appropriateness—without manual intervention.

## High-Level Purpose

The test suite validates that Hallmark can:
1.  **Interpret Briefs:** Translate natural language requirements into specific design context (Audience/Use/Tone) [site/_tests/README.md:30-31]().
2.  **Maintain Variety:** Ensure no two generations share the same macrostructure or theme within a rotation cycle [site/_tests/README.md:32-32]().
3.  **Apply Restraint:** Correctiy identify when to use "typography-only" designs versus high-tier enrichment [site/_tests/README.md:33-33]().
4.  **Execute Verbs:** Verify that `audit`, `redesign`, and `study` perform their specific transformations accurately [site/_tests/verbs/README.md:1-5]().

## Directory Structure

```mermaid
graph TD
    subgraph "Natural Language Space"
        Brief["brief.md (User Prompt)"]
    end

    subgraph "Code Entity Space"
        TestsDir["site/_tests/"]
        GenTests["Numbered Tests (01-13)"]
        VerbTests["verbs/"]
        Thumbs["_thumbs/"]
        
        TestsDir --> GenTests
        TestsDir --> VerbTests
        TestsDir --> Thumbs
        
        GenTests --> IndexHTML["index.html (Rendered Page)"]
        GenTests --> StyleCSS["style.css (Hallmark Stamp)"]
        
        VerbTests --> AuditFixtures["audit/"]
        VerbTests --> RedesignFixtures["redesign/"]
        VerbTests --> StudyFixtures["study/"]
    end

    Brief -->|Input to Skill| GenTests
    IndexHTML -->|Visual Validation| Thumbs
```
**Sources:** [site/_tests/README.md:18-24](), [site/_tests/verbs/README.md:1-10]()

---

## Generation Tests (01–13)

The generation tests consist of 13 unique scenarios designed to stress-test the skill's decision-making. Each test folder is self-contained, including the original prompt, the AI's step-by-step design reasoning, and the final output.

| Test ID | Project | Macrostructure Picked | Theme Picked | Validation Focus |
| :--- | :--- | :--- | :--- | :--- |
| **01** | Tide (Podcast) | Letter | Salon | Typography-only restraint |
| **02** | Streampipe (CLI) | Long Document | Terminal | Tier-A CSS art (Terminal) |
| **05** | Tracejam (SaaS) | Workbench | Midnight | Sticky trace panel enrichment |
| **07** | Foundry (B2B) | Bento Grid | Newsprint | Multi-signal social proof |

For a full breakdown of all 13 tests and the diversification rules applied, see **[Generation Tests (01–13)](#6.1)**.

**Sources:** [site/_tests/README.md:7-16](), [site/_tests/07-foundry-compliance/brief.md:34-41]()

---

## Verb Tests (audit, redesign, study)

The `site/_tests/verbs/` directory contains the fixtures used to validate the non-generation capabilities of Hallmark. These tests ensure that the skill can analyze existing code, evolve designs without breaking consistency, and extract design DNA from external references.

### Verb-to-Entity Mapping

```mermaid
graph LR
    subgraph "CLI Verb"
        Audit["hallmark audit"]
        Redesign["hallmark redesign"]
        Study["hallmark study"]
    end

    subgraph "Validation Logic"
        Audit -->|Validates| Gates["SKILL.md (58-Gate Validation)"]
        Redesign -->|Checks| DesignMD["design.md (Token Locking)"]
        Study -->|Extracts| Tokens["tokens.css (DNA Extraction)"]
    end
    
    subgraph "Test Fixtures"
        AuditFixtures["site/_tests/verbs/audit/"]
        RedesignFixtures["site/_tests/verbs/redesign/"]
        StudyFixtures["site/_tests/verbs/study/"]
    end

    AuditFixtures -.-> Audit
    RedesignFixtures -.-> Redesign
    StudyFixtures -.-> Study
```
**Sources:** [site/_tests/verbs/README.md:1-10](), [SKILL.md:250-300]()

### Verb Overview
*   **Audit:** Validates a page against the 58-gate slop test and produces a punch-list report [site/_tests/verbs/audit/report.md:1-20]().
*   **Redesign:** Tests the skill's ability to update a page while respecting existing `design.md` constraints [site/_tests/verbs/redesign/input.html:1-50]().
*   **Study:** Validates the "Design DNA" extraction pipeline by comparing extracted tokens against a source image or URL [site/_tests/verbs/study/notes.md:1-15]().

For details on verb input/output fixtures, see **[Verb Tests (audit, redesign, study)](#6.2)**.

**Sources:** [site/_tests/verbs/README.md:1-10]()

---

# Page: Generation Tests (01–13)

# Generation Tests (01–13)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/_tests/01-tide-podcast/brief.md](site/_tests/01-tide-podcast/brief.md)
- [site/_tests/01-tide-podcast/index.html](site/_tests/01-tide-podcast/index.html)
- [site/_tests/04-meridian-manifesto/index.html](site/_tests/04-meridian-manifesto/index.html)
- [site/_tests/04-meridian-manifesto/style.css](site/_tests/04-meridian-manifesto/style.css)
- [site/_tests/05-tracejam-saas/index.html](site/_tests/05-tracejam-saas/index.html)
- [site/_tests/05-tracejam-saas/style.css](site/_tests/05-tracejam-saas/style.css)
- [site/_tests/07-foundry-compliance/brief.md](site/_tests/07-foundry-compliance/brief.md)
- [site/_tests/07-foundry-compliance/style.css](site/_tests/07-foundry-compliance/style.css)
- [site/_tests/09-slow-pour/index.html](site/_tests/09-slow-pour/index.html)
- [site/_tests/10-owl-hours/index.html](site/_tests/10-owl-hours/index.html)
- [site/_tests/11-soroe-ceramics/index.html](site/_tests/11-soroe-ceramics/index.html)
- [site/_tests/12-loafer/index.html](site/_tests/12-loafer/index.html)
- [site/_tests/13-alma/index.html](site/_tests/13-alma/index.html)
- [site/_tests/README.md](site/_tests/README.md)
- [site/_tests/all-themes.html](site/_tests/all-themes.html)
- [site/_tests/custom/01-coffeebox/index.html](site/_tests/custom/01-coffeebox/index.html)
- [site/_tests/custom/01-coffeebox/style.css](site/_tests/custom/01-coffeebox/style.css)
- [site/_tests/custom/02-loop/index.html](site/_tests/custom/02-loop/index.html)
- [site/_tests/custom/02-loop/style.css](site/_tests/custom/02-loop/style.css)
- [site/_tests/custom/03-mossroot/index.html](site/_tests/custom/03-mossroot/index.html)
- [site/_tests/custom/03-mossroot/style.css](site/_tests/custom/03-mossroot/style.css)
- [site/_tests/custom/README.md](site/_tests/custom/README.md)

</details>



The generation tests represent the primary validation suite for the Hallmark skill. They consist of 13 numbered landing pages (01–13) and a set of custom-theme experiments. These tests verify the skill's ability to map natural language briefs to specific **Macrostructures**, **Themes**, and **Hero Enrichment** tiers without manual intervention [site/_tests/README.md:1-5]().

## Core Test Suite (01–08)

The first eight tests (v0.6.0) focus on structural variety and theme rotation. A key requirement is that no two adjacent tests share a macrostructure or theme [site/_tests/README.md:26-27]().

### Test Matrix

| # | Brief | Macrostructure | Theme | Enrichment |
| :--- | :--- | :--- | :--- | :--- |
| **01** | Indie podcast `Tide` | `Letter` | `Salon` | None (Restraint test) |
| **02** | CLI `Streampipe` | `Long Document` | `Terminal` | Tier-A CSS Terminal |
| **03** | `Maple Street Bread` | `Catalogue` | `Almanac` | Tier-A SVG Silhouettes |
| **04** | `Meridian` Manifesto | `Quote-Led` | `Brutal` | None (Voice-only test) |
| **05** | SaaS `Tracejam` | `Workbench` | `Midnight` | Tier-A Sticky Trace Panel |
| **06** | Architect `Anya` | `Index-First` | `Plain` | None (Restraint test) |
| **07** | `Foundry` SaaS | `Bento Grid` | `Newsprint` | Tier-A CSS Logo Grid |
| **08** | `Cohort` Platform | `Stat-Led` | `Linen` | None (Typographic hero) |

**Sources:** [site/_tests/README.md:7-16](), [site/_tests/07-foundry-compliance/brief.md:31-41]()

### Data Flow: Natural Language to Code Entity

The following diagram illustrates how the Hallmark skill processes a raw brief (e.g., Test 07 Foundry) into a finalized `style.css` and `index.html`.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Brief Prompt"] --> B["Design-Context Gate"]
        B --> C["Audience: Founders/CTOs<br/>Tone: Technical/Trustworthy"]
    end

    subgraph "Logic & Mapping"
        C --> D["macrostructures.md"]
        D --> E["Bento Grid (F1 Knobs)"]
        C --> F["genres-and-themes.md"]
        F --> G["Newsprint Theme"]
        E & G --> H["hero-enrichment.md"]
        H --> I["Tier-A CSS Logo Grid"]
    end

    subgraph "Code Entity Space (Output)"
        I --> J["site/_tests/07-foundry-compliance/style.css"]
        I --> K["site/_tests/07-foundry-compliance/index.html"]
        J --> L["/* Hallmark Stamp */"]
        J --> M[":root { --color-accent: oklch(48% 0.16 28); }"]
    end
```
**Sources:** [site/_tests/07-foundry-compliance/brief.md:1-50](), [site/_tests/07-foundry-compliance/style.css:1-18]()

---

## Extended Tests (09–13)

Tests 09 through 13 validate more complex layout archetypes and specific aesthetic "vibes" like `Aurora` (dark/atmospheric) and `Pastel` (soft/friendly).

*   **09 - Slow Pour:** Uses `Marquee Hero` with the `Atelier` theme. Validates editorial typography and Tier-A SVG bean illustrations [site/_tests/09-slow-pour/index.html:12-15]().
*   **10 - Owl Hours:** Uses the `Manifesto` macro with the `Aurora` theme. Validates atmospheric background gradients and the `Newsreader` italic serif pairing [site/_tests/10-owl-hours/index.html:12-15]().
*   **12 - Loafer:** Uses `Bento Grid` with the `Pastel` theme. Validates geometric sans-serif (`Geist`) and soft indigo accent roles [site/_tests/12-loafer/index.html:12-15]().

**Sources:** [site/_tests/09-slow-pour/index.html:12-15](), [site/_tests/10-owl-hours/index.html:12-15](), [site/_tests/12-loafer/index.html:12-15]()

---

## Custom Theme Experiments

The `site/_tests/custom/` directory contains tests where the skill is pushed outside the 20-theme catalog, often to replicate a specific "studied" brand DNA.

### Implementation Logic
Custom themes bypass the standard `tokens.css` lookups. Instead, the skill generates a bespoke `:root` block in the local `style.css` based on the brand's unique attributes.

| Project | Target Vibe | Key Technical Validation |
| :--- | :--- | :--- |
| `coffeebox` | High-end Retail | Fluid `clamp()` typography and high-contrast OKLCH ink roles. |
| `loop` | Modern SaaS | Sticky-scroll "Workbench" behavior and phosphor accent hues. |
| `mossroot` | Organic/Artisan | Asymmetric grid layouts and specific `border-radius` variations (`.fig-corners`). |

**Sources:** [site/_tests/custom/01-coffeebox/style.css:1-30](), [site/_tests/custom/02-loop/style.css:1-20](), [site/_tests/custom/03-mossroot/style.css:1-25]()

---

## The Smoke Test: `all-themes.html`

The `all-themes.html` file serves as a global visual audit page. It imports the entire `tokens.css` stack and renders a repeatable block for every theme in the catalog.

### Technical Implementation
The page uses a `data-theme` attribute on container elements to scope CSS variables.

```mermaid
graph LR
    subgraph "CSS Variable Scoping"
        T1["[data-theme='Newsprint']"] --> V1["--color-paper: oklch(95% 0.014 80)"]
        T2["[data-theme='Midnight']"] --> V2["--color-paper: oklch(15% 0.012 240)"]
    end
    
    V1 --> C["Component: .hero__head"]
    V2 --> C
    
    C --> O["Final Rendered Color"]
```
**Sources:** [site/_tests/all-themes.html](), [site/css/tokens.css]()

---

## Validation Gates & Findings

The generation suite specifically monitors for "Slop" (low-quality AI output). Every test must pass a 38-point (or 58-point in v0.7+) validation gate [site/_tests/README.md:39-40]().

### Key Findings from v0.6.0
1.  **Restraint:** The skill successfully produced typography-only pages for podcasts and manifestos, resisting the urge to add unnecessary Lottie animations [site/_tests/README.md:46-47]().
2.  **Fingerprinting:** No two adjacent tests shared a macrostructure, confirming the project-memory rotation logic [site/_tests/README.md:45]().
3.  **CSS Art:** Complex visual elements like the `Tracejam` flame chart were built using pure CSS and DOM elements rather than external image assets [site/_tests/README.md:50]().

**Sources:** [site/_tests/README.md:41-52](), [site/_tests/05-tracejam-saas/index.html:40-46]()

---

# Page: Verb Tests (audit, redesign, study)

# Verb Tests (audit, redesign, study)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes.md](docs/recipes.md)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/_thumbs/study-example.png](site/_tests/_thumbs/study-example.png)
- [site/_tests/verbs/audit/audit-report.md](site/_tests/verbs/audit/audit-report.md)
- [site/_tests/verbs/audit/input.html](site/_tests/verbs/audit/input.html)
- [site/_tests/verbs/audit/notes.md](site/_tests/verbs/audit/notes.md)
- [site/_tests/verbs/redesign/input.html](site/_tests/verbs/redesign/input.html)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)

</details>



The `site/_tests/verbs/` directory contains isolated test fixtures for Hallmark's non-default CLI verbs. While the primary generation flow is tested in `site/_tests/01-13/`, these verb tests validate the specific logic for analyzing existing slop (`audit`), performing structural overhauls (`redesign`), and extracting design DNA from visual references (`study`).

## 1. The Audit Verb (`audit`)

The `audit` verb is a read-only diagnostic tool. It evaluates a target HTML file against the Hallmark "Slop Test" gates and anti-pattern library.

### Implementation and Data Flow
The audit process ingests a single HTML file and matches its DOM structure, CSS properties, and copy against known AI-generation "tells." It does not modify the source file; instead, it produces a Markdown report.

#### Audit Execution Logic
1.  **Read Target:** Loads the target HTML and any inline/linked CSS [site/_tests/verbs/audit/notes.md:9-9]().
2.  **Gate Validation:** Executes the 38-gate slop test defined in the skill manifest [site/_tests/verbs/audit/notes.md:19-19]().
3.  **Anti-Pattern Scoring:** Checks against the `anti-patterns.md` library for visual clichés like purple gradients or "Inter-only" typography [site/_tests/verbs/audit/audit-report.md:7-7]().
4.  **Severity Mapping:** Groups findings into Critical, Major, and Minor categories [site/_tests/verbs/audit/audit-report.md:15-43]().

### Canonical Test: The "Nexus" Slop Audit
The test fixture [site/_tests/verbs/audit/input.html]() contains a generic landing page that intentionally triggers 14 findings [site/_tests/verbs/audit/notes.md:48-48]().

| Finding Category | Example Tell | Code Reference |
| :--- | :--- | :--- |
| **Critical** | AI structural template (Hero → 3-column Features → CTA) | [site/_tests/verbs/audit/audit-report.md:19-19]() |
| **Critical** | Purple-to-blue text gradients | [site/_tests/verbs/audit/audit-report.md:21-21]() |
| **Major** | Cliché copy ("AI-powered platform for modern teams") | [site/_tests/verbs/audit/audit-report.md:32-32]() |
| **Major** | Bouncy `transition: all` on hover | [site/_tests/verbs/audit/audit-report.md:29-29]() |

**Sources:** [site/_tests/verbs/audit/notes.md:1-30](), [site/_tests/verbs/audit/audit-report.md:1-57](), [site/_tests/verbs/audit/input.html:1-161]()

---

## 2. The Redesign Verb (`redesign`)

The `redesign` verb is used when a page's structural "fingerprint" is fundamentally flawed. Unlike `refine` (which preserves layout), `redesign` is authorized to change the `macrostructure` and `theme` while preserving the user's core content.

### Redesign Pipeline Diagram
This diagram shows how `redesign` transitions from a "Slop" state to a "Hallmark" state.

**Redesign State Transition**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserIntent["'Redesign this slop'"]
        Brief["Content: 'Nexus AI'"]
    end

    subgraph "Code Entity Space"
        InputHTML["site/_tests/verbs/redesign/input.html"]
        AuditCheck["hallmark audit logic"]
        StructureMD["references/macrostructures.md"]
        OutputHTML["output.html (Hallmark Stamped)"]
    end

    InputHTML --> AuditCheck
    AuditCheck -- "Fails Gate 9 (AI Fingerprint)" --> UserIntent
    UserIntent --> Brief
    Brief --> StructureMD
    StructureMD -- "Pick Bento Grid or Workbench" --> OutputHTML
```

**Sources:** [site/_tests/verbs/redesign/input.html:1-64](), [site/_tests/verbs/audit/audit-report.md:52-57]()

---

## 3. The Study Verb (`study`)

The `study` verb implements a DNA extraction pipeline. It analyzes a visual reference (screenshot) to extract structural principles without "pixel-cloning" or copying proprietary assets.

### The Five-Step Pipeline
The `study` verb follows a strict protocol to avoid copyright infringement and maintain design quality.

1.  **Refuse-or-Proceed Check:** Fires heuristics to block paid template marketplaces or copy-protected portfolios [site/_tests/verbs/study/notes.md:13-13]().
2.  **Vision Pass:** Maps the image to a 10-field structured schema (e.g., surface lightness, accent hue, density verdict) [site/_tests/verbs/study/notes.md:14-14]().
3.  **Diagnosis Report:** Returns the named macrostructure and identifies anti-patterns in the source to *avoid* (e.g., poor contrast or slow transitions) [site/_tests/verbs/study/notes.md:15-15]().
4.  **Confirmation Question:** Asks the user to verify the extracted DNA before building [site/_tests/verbs/study/notes.md:16-16]().
5.  **Build:** Generates HTML/CSS with the user's content, stamped with `studied: yes` [site/_tests/verbs/study/notes.md:17-17]().

### Visual DNA Extraction Diagram
Mapping the visual analysis of a Pentagram-style portfolio to code-level definitions.

**Study DNA Mapping**
```mermaid
graph LR
    subgraph "Natural Language (Visual Observation)"
        V1["'Large italic name top-left'"]
        V2["'Numbered project list'"]
        V3["'Warm cream paper'"]
    end

    subgraph "Code Entities (Extracted DNA)"
        E1["macrostructure: Specimen"]
        E2["archetype: H4 Margin-Number Display"]
        E3["theme: Specimen (L=96%, Hue=80)"]
        E4["font-role: italic-display + sans-body"]
    end

    V1 --> E1
    V1 --> E4
    V2 --> E2
    V3 --> E3
```

### Test Case: Aperture-style Portfolio
The test fixture [site/_tests/verbs/study/input-description.md]() describes a high-end editorial site. The `study` verb identifies the following DNA:
*   **Macrostructure:** `Specimen` [site/_tests/verbs/study/notes.md:23-23]().
*   **Archetypes:** `H4 Margin-Number Display` and `Ft1 Single-Line Colophon` [site/_tests/verbs/study/notes.md:24-24]().
*   **Font Roles:** Italic editorial serif (e.g., Fraunces) paired with geometric sans (e.g., Geist) [site/_tests/verbs/study/notes.md:31-31]().
*   **Correction:** The source used 800ms hover fades; Hallmark's `study` output corrects this to 180ms per `microinteractions.md` [site/_tests/verbs/study/notes.md:33-33]().

**Sources:** [docs/study-examples.md:1-56](), [site/_tests/verbs/study/notes.md:1-62](), [site/_tests/verbs/study/input-description.md:1-30]()

---

# Page: Recipes & Documentation

# Recipes & Documentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/recipes.md](docs/recipes.md)
- [docs/screenshots/hero-anya.jpg](docs/screenshots/hero-anya.jpg)
- [docs/screenshots/hero-bananastudio.jpg](docs/screenshots/hero-bananastudio.jpg)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)

</details>



This section provides an overview of the `docs/` directory, which serves as the knowledge base for Hallmark's practical applications. It contains the **Recipe Library** (a collection of high-quality prompts) and **Study Examples** (worked cases of design DNA extraction). These assets are used to validate the skill's generation pipeline and populate the marketing site and README with real-world specimens.

For detailed breakdowns of these sub-topics, refer to the following child pages:
- [Recipes (Copy-Paste Prompts)](#7.1)
- [Study Examples & Screenshot Assets](#7.2)

## Documentation Ecosystem

The documentation bridges the gap between abstract design principles and concrete code output. It provides the AI with a "gold standard" for various domains—ranging from technical CLI tools to artisanal bakeries—ensuring the [Design Flow Pipeline](#2.1) produces distinct results rather than generic "AI-slop."

### Conceptual Mapping: Natural Language to Code Entities

The following diagram illustrates how natural language briefs from the `docs/` directory are transformed into specific code structures within the Hallmark system.

**Brief-to-Build Transformation Map**
```mermaid
graph TD
    subgraph "Natural Language Space (docs/)"
        A["Prompt (recipes.md)"] --> B["Inferred Trio (Audience/Use/Tone)"]
        C["Screenshot (study-examples.md)"] --> D["DNA Diagnosis"]
    end

    subgraph "Code Entity Space (skills/hallmark/)"
        B --> E["Macrostructure Selection (macrostructures.md)"]
        B --> F["Theme Selection (themes.md)"]
        D --> G["'studied: yes' Stamp (SKILL.md)"]
        E --> H["output.html"]
        F --> I["output.css"]
        G --> H
    end

    subgraph "Validation Space (site/_tests/)"
        H --> J["01-13 Numbered Tests"]
        I --> J
    end
```
Sources: [docs/recipes.md:1-24](), [docs/study-examples.md:1-5](), [site/_tests/verbs/study/notes.md:42-48]()

---

## Recipes (Copy-Paste Prompts)

The `docs/recipes.md` file contains the canonical library of worked briefs. These recipes are used to verify that the Hallmark skill is correctly installed and that its diversification logic is functioning as intended.

### The Canonical "Try-it" Prompt
The **Coffeebox** recipe is the primary test for new installations. It is designed to steer the AI away from SaaS clichés by requesting a "warm, hand-set, editorial" tone for a coffee subscription service. Success is measured by the skill's ability to select the `Linen` theme and the `Long Document` macrostructure.

### The Eight Numbered Recipes
Hallmark includes eight distinct recipes that exercise different parts of the [Genres & Themes Catalog](#2.2):
1.  **Tide**: Indie podcast (Letter macro, Salon theme).
2.  **Streampipe**: Open-source CLI (Long Document, Terminal theme).
3.  **Maple Street Bread**: Artisan bakery (Catalogue macro, Almanac theme).
4.  **Meridian**: Studio manifesto (Quote-Led macro, Brutal theme).
5.  **Tracejam**: SaaS observability (Workbench macro, Midnight theme).
6.  **Anya**: Fashion lookbook.
7.  **Foundry**: Type foundry.
8.  **Cohort**: Education platform.

For details, see [Recipes (Copy-Paste Prompts)](#7.1).

Sources: [docs/recipes.md:9-24](), [docs/recipes.md:27-111]()

---

## Study Examples & Screenshot Assets

The `docs/study-examples.md` file provides reference cases for the `hallmark study` verb. These examples demonstrate how Hallmark extracts "Structural DNA" (macrostructure, rhythm, and type-pairing roles) from an image without pixel-cloning or violating copyrights.

### DNA Extraction Workflow
When a user provides a screenshot, the `study` verb follows a 10-field schema to diagnose the design. This process is used to generate the `diagnosis.md` and eventually the `output.html` with a `studied: yes` stamp in the CSS header.

**Study Verb Entity Association**
```mermaid
graph LR
    subgraph "Input (User)"
        IMG["Screenshot / URL"]
    end

    subgraph "Logic (hallmark study)"
        RP["Refuse-or-proceed check"]
        VP["Vision Pass (study.md schema)"]
        DR["Diagnosis Report"]
    end

    subgraph "Output (Code)"
        STAMP["/* studied: yes */"]
        CSS["tokens.css (extracted DNA)"]
    end

    IMG --> RP
    RP --> VP
    VP --> DR
    DR --> STAMP
    DR --> CSS
```
Sources: [docs/study-examples.md:1-5](), [site/_tests/verbs/study/notes.md:11-18](), [site/_tests/verbs/study/notes.md:42-48]()

### Screenshot Assets
The `docs/screenshots/` directory contains hero images used in the README and marketing site to showcase Hallmark's capabilities. These include visual representations of themes like `garden`, `cobalt`, `riso`, and `lumen`, as well as custom implementations like `bananastudio` and `hyperlane`.

For details, see [Study Examples & Screenshot Assets](#7.2).

Sources: [docs/study-examples.md:9-41](), [docs/screenshots/hero-anya.jpg:1-5](), [docs/screenshots/hero-bananastudio.jpg:1-5]()

---

# Page: Recipes (Copy-Paste Prompts)

# Recipes (Copy-Paste Prompts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/recipes.md](docs/recipes.md)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/07-foundry-compliance/brief.md](site/_tests/07-foundry-compliance/brief.md)
- [site/_tests/07-foundry-compliance/style.css](site/_tests/07-foundry-compliance/style.css)
- [site/_tests/README.md](site/_tests/README.md)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)

</details>



This page details the `docs/recipes.md` worked-brief library, which serves as both a user guide for high-quality generation and a validation suite for the Hallmark skill. It explains the canonical Coffeebox prompt, the eight reference recipes, the Audience/Use/Tone inference logic, and the role of recipes in validating the "Specimen-fall-through" gate.

## The Recipe Library Purpose
The recipes in `docs/recipes.md` are "gold standard" prompts designed to exercise Hallmark’s design flow. They demonstrate how the skill translates natural language into structural DNA, ensuring that the AI avoids generic "LLM-distribution" landing pages in favor of distinct, genre-aware designs [docs/recipes.md:1-6]().

### The Audience/Use/Tone Trio
Every recipe identifies or prompts the skill to infer a **Design-Context Trio**. This trio is the primary driver for Step 1 of the generation pipeline [site/_tests/README.md:5-6]().

| Component | Role |
| :--- | :--- |
| **Audience** | Determines reading level, density, and technical vs. editorial tone. |
| **Use** | Dictates the primary CTA and section flow (e.g., "Install" vs. "Visit"). |
| **Tone** | Maps the brief to one of the four Genres (Editorial, Modern-Minimal, Atmospheric, Playful). |

Sources: [docs/recipes.md:15-16](), [site/_tests/README.md:54-55]()

---

## The Canonical "Try-It": Coffeebox
The **Coffeebox** prompt is the baseline test for Hallmark installation. It is specifically crafted to steer the model away from SaaS clichés by requesting an "editorial-warm" tone for a physical product [docs/recipes.md:9-24]().

*   **Prompt:** *"Build me a landing page for Coffeebox — a small-batch coffee subscription... Tone: warm, hand-set, editorial..."* [docs/recipes.md:11-13]()
*   **Validation Goal:** If the skill produces a `Long Document` macrostructure with the `Linen` theme (warm-paper, roman-serif) and avoids generic SaaS hero sections, the skill is correctly wired [docs/recipes.md:23-24]().

Sources: [docs/recipes.md:9-24]()

---

## Reference Recipes (01–08)
Hallmark includes eight numbered recipes that map to the `site/_tests/` directory. These serve as the "Specimen" for how the skill should behave under different constraints.

| # | Recipe | Macrostructure | Theme | Key Characteristic |
| :--- | :--- | :--- | :--- | :--- |
| 01 | **Tide** | Letter | Salon | Inferred context; typography-only (no enrichment) [docs/recipes.md:27-41](). |
| 02 | **Streampipe** | Long Document | Terminal | User-requested theme; Tier-A CSS terminal art [docs/recipes.md:45-59](). |
| 03 | **Maple Bakery** | Catalogue | Almanac | Local business; SVG bread silhouettes [docs/recipes.md:63-77](). |
| 04 | **Meridian** | Quote-Led | Brutal | Manifesto style; yellow strike-through accent [docs/recipes.md:81-95](). |
| 05 | **Tracejam** | Workbench | Midnight | SRE-focused; sticky CSS trace waterfall panel [docs/recipes.md:99-111](). |
| 06 | **Anya** | Index-First | Plain | Software architect; extreme restraint [site/_tests/README.md:14](). |
| 07 | **Foundry** | Bento Grid | Newsprint | Trustworthy B2B; 6-tile bento with logo grid [site/_tests/07-foundry-compliance/brief.md:17-27](). |
| 08 | **Cohort** | Stat-Led | Linen | Education; large typographic hero stats [site/_tests/README.md:16](). |

Sources: [docs/recipes.md:27-111](), [site/_tests/README.md:7-16](), [site/_tests/07-foundry-compliance/brief.md:1-50]()

---

## Technical Data Flow: Natural Language to Code
The following diagram bridges the user's natural language prompt to the specific code entities and archetypes triggered within the `hallmark` skill.

### Prompt Processing & Archetype Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt (e.g., 'Tide Podcast')"]
        Tone["Tone: 'Quiet Editorial'"]
    end

    subgraph "Hallmark Skill (SKILL.md)"
        Step1["Step 1: Context Inferrer"]
        Step2["Step 2: Macro & Theme Selection"]
        Step4["Step 4: Hero Enrichment Decision"]
    end

    subgraph "Code Entity Space (site/)"
        Macro["Macrostructure: 'Letter'"]
        Theme["Theme: 'Salon' (tokens.css)"]
        HeroArch["Hero Archetype: 'H1 Letter' (components.css)"]
        Enrichment["Enrichment: 'none' (typography-only)"]
    end

    UserPrompt --> Step1
    Tone --> Step1
    Step1 --> Step2
    Step2 --> Macro
    Step2 --> Theme
    Step4 --> Enrichment
    Macro --> HeroArch
```
Sources: [docs/recipes.md:31-35](), [site/_tests/README.md:5-6](), [site/_tests/07-foundry-compliance/brief.md:21-23]()

---

## Validation: The Specimen-Fall-Through Gate
Recipes are critical for validating **Gate 23** of the `Slop-Test`. This gate prevents the AI from defaulting to a generic "Specimen" or "Landing Page" shape when a more specific macrostructure is appropriate.

### Validation Logic
1.  **Macrostructure Diversity:** The skill must not repeat the same macrostructure across different recipes. For example, `Tracejam` (SaaS) uses `Workbench` while `Foundry` (SaaS) uses `Bento Grid` [site/_tests/README.md:32](), [site/_tests/07-foundry-compliance/brief.md:17]().
2.  **Enrichment Restraint:** Recipes like `Tide` and `Anya` validate that the skill can resist adding visual "slop" (Lottie/Mockups) when the tone dictates typographic restraint [site/_tests/README.md:46]().
3.  **The `studied: yes` Stamp:** When a recipe is generated based on a specific DNA extraction (via the `study` verb), the output is stamped in the CSS. This tells the `audit` verb to be lenient on Gate 23 because the user explicitly requested that specific structure [site/_tests/verbs/study/notes.md:42-48]().

### Recipe Execution Flow
```mermaid
sequenceDiagram
    participant U as User Prompt
    participant S as SKILL.md (hallmark build)
    participant R as macrostructures.md / themes.md
    participant V as Slop-Test (Gate 23)
    participant O as output.css (with Stamp)

    U->>S: Input Recipe Prompt
    S->>R: Select Macro (e.g., Bento) & Theme (Newsprint)
    R->>V: Validate against Specimen-fall-through
    V-->>S: Pass (Unique Structure)
    S->>O: Emit CSS with Hallmark Stamp
```
Sources: [site/_tests/README.md:26-37](), [site/_tests/verbs/study/notes.md:11-17](), [site/_tests/07-foundry-compliance/style.css:1-4]()

---

## Implementation Details: The Hallmark Stamp
Every recipe output includes a mandatory metadata block at the top of the CSS file. This block documents the specific picks made by the skill, which allows for auditing and debugging.

```css
/* Hallmark · macrostructure: Bento Grid · F1 bento knobs: tiles=6, spans=irregular, accent=corner-only
 * theme: Newsprint · accent: warm-deep-red ~3% · enrichment: tier-A CSS logo grid (8 mono wordmarks)
 * studied: no · context: explicit · v0.6.0
 */
```
Sources: [site/_tests/07-foundry-compliance/style.css:1-4](), [site/_tests/verbs/study/notes.md:42-46]()

---

# Page: Study Examples & Screenshot Assets

# Study Examples & Screenshot Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ROADMAP.md](ROADMAP.md)
- [docs/recipes.md](docs/recipes.md)
- [docs/screenshots/hero-anya.jpg](docs/screenshots/hero-anya.jpg)
- [docs/screenshots/hero-bananastudio.jpg](docs/screenshots/hero-bananastudio.jpg)
- [docs/screenshots/hero-carnival-01.jpg](docs/screenshots/hero-carnival-01.jpg)
- [docs/screenshots/hero-cobalt-01.jpg](docs/screenshots/hero-cobalt-01.jpg)
- [docs/screenshots/hero-garden-01.jpg](docs/screenshots/hero-garden-01.jpg)
- [docs/screenshots/hero-hum-07.jpg](docs/screenshots/hero-hum-07.jpg)
- [docs/screenshots/hero-lumen-01.jpg](docs/screenshots/hero-lumen-01.jpg)
- [docs/screenshots/hero-press-01.jpg](docs/screenshots/hero-press-01.jpg)
- [docs/screenshots/hero-riso-01.jpg](docs/screenshots/hero-riso-01.jpg)
- [docs/study-examples.md](docs/study-examples.md)
- [site/_tests/verbs/study/input-description.md](site/_tests/verbs/study/input-description.md)
- [site/_tests/verbs/study/notes.md](site/_tests/verbs/study/notes.md)

</details>



This page details the reference materials and visual assets used by Hallmark to guide the AI's design intuition. It covers the `hallmark study` verb's logic, the worked examples in `docs/study-examples.md`, and the screenshot library used for benchmarking and documentation.

## The `study` Verb & DNA Extraction

The `hallmark study` verb is a specialized design-intelligence pipeline that allows the skill to ingest an external reference (URL or screenshot) and extract its "Structural DNA" without pixel-cloning or infringing on proprietary assets [docs/study-examples.md:1-6]().

### DNA Extraction Pipeline
The pipeline follows a five-step sequence to bridge the gap between a visual reference and Hallmark's internal design system [site/_tests/verbs/study/notes.md:11-17]():

1.  **Refuse-or-proceed check**: Evaluates the source against refusal heuristics (e.g., refusing paid template marketplaces) [site/_tests/verbs/study/notes.md:13-15]().
2.  **Vision pass**: Reads the image into a 10-field structured schema defined in `study.md` [site/_tests/verbs/study/notes.md:14]().
3.  **Diagnosis report**: Identifies the macrostructure, archetypes, and anti-patterns found in the reference [site/_tests/verbs/study/notes.md:15]().
4.  **Confirmation question**: Asks the user to validate the extracted DNA before proceeding to build [site/_tests/verbs/study/notes.md:16]().
5.  **Build**: Produces the implementation using the user's content but the reference's structure, stamped with `studied: yes` [site/_tests/verbs/study/notes.md:17]().

### DNA vs. Pixels
Hallmark distinguishes between "pixels" (exact copies) and "DNA" (underlying rules). The skill is programmed to identify **roles** rather than specific IDs for elements like typography [docs/study-examples.md:27-28]().

| DNA Element | Extraction Logic | Substitution Rule |
| :--- | :--- | :--- |
| **Macrostructure** | Identified from `macrostructures.md` catalog | Maps to nearest Hallmark page shape |
| **Typography** | Identifies "Role" (e.g., Italic Editorial Serif) | Substitutes with free/paid candidates (e.g., Fraunces) |
| **Color** | Identifies Hue, Chroma, and Surface Lightness | Normalizes to Hallmark's OKLCH token system |
| **Rhythm** | Detects density (Sparse/Dense) and spacing | Maps to `--space-` tokens |

**Sources:** [docs/study-examples.md:5-6](), [docs/study-examples.md:27-28](), [site/_tests/verbs/study/notes.md:31-35]().

---

## Worked Study Examples

The `docs/study-examples.md` file contains three canonical cases that define the boundaries of the `study` verb's capabilities.

### Example A: Pentagram-style Editorial Portfolio
This example demonstrates the extraction of a "Specimen" macrostructure from a high-end design studio reference [docs/study-examples.md:9-12]().

*   **Extracted Archetypes**: `H4 Margin-Number Display` and `Ft1 Single-Line Colophon` [docs/study-examples.md:21-25]().
*   **Anti-pattern Correction**: The skill identifies that the reference uses an 800ms hover duration, which violates Hallmark's `microinteractions.md` timing canon (150-200ms). The rebuild automatically corrects this [docs/study-examples.md:37-40]().

### Example B: Klim-Type-Foundry Specimen
This example focuses on "Type Specimen" macrostructures where a single font family is the primary design element [docs/study-examples.md:60-63]().

*   **Refusal Heuristic**: If a screenshot contains explicit "preview licensed" watermarks, the skill refuses to proceed to protect intellectual property [docs/study-examples.md:64-67]().
*   **Adaptation Logic**: The skill suggests a hybrid path, using the `Type Specimen` macrostructure for the homepage but switching to `Workbench` for internal pages to ensure usability [docs/study-examples.md:93-97]().

**Sources:** [docs/study-examples.md:9-58](), [docs/study-examples.md:60-107](), [site/_tests/verbs/study/notes.md:21-27]().

---

## Screenshot Asset Library

The `docs/screenshots/` directory serves as the "Hero Image Library" for Hallmark. These assets are used in the README and landing page to demonstrate the variety of the 20 catalog themes.

### Theme-to-Asset Mapping
The following assets represent the canonical visual state of Hallmark's core themes:

*   **Editorial/Modern**: `hero-press-01.jpg`, `hero-cobalt-01.jpg`, `hero-lumen-01.jpg`
*   **Atmospheric**: `hero-garden-01.jpg`, `hero-riso-01.jpg`
*   **Playful**: `hero-carnival-01.jpg`, `hero-bananastudio.jpg`
*   **Custom/Utility**: `hero-hum-07.jpg`, `hero-anya.jpg`, `hero-hyperlane.jpg` (referenced)

### Usage in Documentation
These images are not just static previews; they are the "Ground Truth" for the `audit` and `study` verbs. When a user provides a brief that aligns with a theme like "Garden," the skill references the structural composition shown in `hero-garden-01.jpg` to ensure the output matches the catalog definition [docs/screenshots/hero-garden-01.jpg:1-38]().

**Sources:** [docs/screenshots/hero-cobalt-01.jpg:1-5](), [docs/screenshots/hero-garden-01.jpg:1-15](), [docs/screenshots/hero-press-01.jpg:1-15](), [docs/screenshots/hero-riso-01.jpg:1-15]().

---

## Implementation Diagrams

### Natural Language to Code Entity: The Study Pipeline
This diagram bridges the user's natural language request to the specific code entities and reference files involved in the `study` process.

```mermaid
graph TD
    UserPrompt["'I want my site to feel like this screenshot'"] -- "hallmark study" --> StudyVerb["hallmark study (verb)"]
    
    subgraph "DNA Extraction Pipeline"
        StudyVerb --> Refusal["Refuse-or-Proceed Check"]
        Refusal -- "Check against" --> Heuristics["study.md: Refusal Heuristics"]
        
        StudyVerb --> Vision["Vision Pass"]
        Vision -- "Populate" --> Schema["study.md: 10-Field Schema"]
        
        Schema -- "Lookup Macro" --> MacroRef["macrostructures.md"]
        Schema -- "Lookup Archetype" --> ArchetypeRef["component-cookbook.md"]
        Schema -- "Lookup Fonts" --> TypoRef["typography.md"]
    end
    
    subgraph "Output Generation"
        TypoRef --> Diagnosis["Diagnosis Report"]
        Diagnosis -- "Flag Slop" --> AntiPatterns["microinteractions.md (timing)"]
        AntiPatterns --> FinalBuild["output.html / output.css"]
        FinalBuild -- "Apply Stamp" --> CSSStamp["/* studied: yes */"]
    end
```

**Sources:** [site/_tests/verbs/study/notes.md:11-17](), [site/_tests/verbs/study/notes.md:21-27](), [docs/study-examples.md:5-6]().

### Asset Flow: Theme Archetypes to Screenshots
This diagram illustrates how theme definitions in the code relate to the visual assets in the screenshot library.

```mermaid
graph LR
    subgraph "Code Entity Space (main.js)"
        ArchetypeRegistry["ARCHETYPES Registry"]
        ArchetypeRegistry -- "cobalt" --> CobaltTuple["[H2, Ft4]"]
        ArchetypeRegistry -- "garden" --> GardenTuple["[H5, Ft2]"]
    end

    subgraph "Visual Asset Space (docs/screenshots/)"
        CobaltTuple -- "Visual Ground Truth" --> CobaltImg["hero-cobalt-01.jpg"]
        GardenTuple -- "Visual Ground Truth" --> GardenImg["hero-garden-01.jpg"]
    end

    subgraph "Implementation Space"
        CobaltImg --> README["README.md Showcase"]
        GardenImg --> SiteGallery["site/ (Landing Page)"]
    end
```

**Sources:** [docs/screenshots/hero-cobalt-01.jpg:1-5](), [docs/screenshots/hero-garden-01.jpg:1-15](), [ROADMAP.md:19-21]().

---

# Page: Glossary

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