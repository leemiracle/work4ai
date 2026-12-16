# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This document introduces the visual-explainer agent skill, explaining its purpose, architecture, and how it integrates with AI agents to generate styled HTML visualizations. This overview covers the system's design philosophy, core components, and workflow pipeline.

For detailed information about specific subsystems:
- Four-phase workflow mechanics: see [The Four-Phase Workflow](#2.1)
- Slash command usage: see [Slash Commands](#4)
- Template selection logic: see [Template System](#6)
- Installation procedures: see [Installation and Integration](#3)

## Purpose and Scope

Visual-explainer is an agent skill that transforms complex technical information into self-contained HTML pages with real typography, interactive diagrams, and light/dark theme support. It eliminates ASCII art and box-drawing tables from agent output, replacing them with browser-rendered visualizations.

The skill integrates with AI agents (Pi, Claude Code, or other Agent Skills-compatible platforms) and activates when users request diagrams, architecture explanations, or when the agent detects complex tabular data that would be difficult to read in a terminal.

**Sources:** [README.md:1-28](), [SKILL.md:1-13]()

## Problem Statement

AI coding agents default to ASCII art for diagrams and box-drawing characters for tables. For simple 3-box flowcharts, this approach works. For anything more complex—architecture overviews, multi-branch pipelines, comparison tables with 15+ rows—ASCII output becomes unreadable noise that wraps and breaks in terminal windows.

The fundamental limitation: terminal rendering lacks typography, color depth, interactive controls, and spatial layout capabilities that make technical visualizations comprehensible.

**Sources:** [README.md:23-28]()

## Solution Architecture

Visual-explainer solves this by generating single-file `.html` pages that contain all styling, scripts, and content inline. Each generated file is self-contained (no external dependencies except CDN-loaded libraries), stored in `~/.agent/diagrams/`, and automatically opened in the system browser.

The skill provides:
- **11 diagram types**: Flowcharts, sequences, ER diagrams, state machines, mind maps, data flows, architecture overviews, tables, dashboards, timelines
- **3 HTML templates** with distinct color palettes to encourage visual variety
- **5 specialized prompt templates** (`/generate-web-diagram`, `/diff-review`, `/plan-review`, `/project-recap`, `/fact-check`)
- **Proactive table rendering**: Automatic HTML generation for complex tables (4+ rows or 3+ columns) instead of ASCII

**Sources:** [README.md:5-28](), [SKILL.md:1-15]()

## File System Mapping

The skill's behavior is defined by markdown files that the agent reads before each generation:

```mermaid
graph TD
    SKILL["SKILL.md<br/>Workflow definition"]
    REF_DIR["references/<br/>Pattern library"]
    TMPL_DIR["templates/<br/>HTML references"]
    PROMPT_DIR["prompts/<br/>Slash commands"]
    OUTPUT["~/.agent/diagrams/<br/>Generated HTML"]
    
    CSS["css-patterns.md<br/>Layouts, animations"]
    LIBS["libraries.md<br/>CDN configs"]
    NAV["responsive-nav.md<br/>TOC pattern"]
    
    ARCH["architecture.html<br/>Terracotta/Sage"]
    MERM["mermaid-flowchart.html<br/>Teal/Cyan"]
    TABLE["data-table.html<br/>Rose/Cranberry"]
    
    GEN["generate-web-diagram.md"]
    DIFF["diff-review.md"]
    PLAN["plan-review.md"]
    RECAP["project-recap.md"]
    CHECK["fact-check.md"]
    
    SKILL --> REF_DIR
    SKILL --> TMPL_DIR
    
    REF_DIR --> CSS
    REF_DIR --> LIBS
    REF_DIR --> NAV
    
    TMPL_DIR --> ARCH
    TMPL_DIR --> MERM
    TMPL_DIR --> TABLE
    
    PROMPT_DIR --> GEN
    PROMPT_DIR --> DIFF
    PROMPT_DIR --> PLAN
    PROMPT_DIR --> RECAP
    PROMPT_DIR --> CHECK
    
    ARCH --> OUTPUT
    MERM --> OUTPUT
    TABLE --> OUTPUT
```

**File Structure to Code Entity Mapping:**

| Natural Language Concept | Code Entity | File Path |
|--------------------------|-------------|-----------|
| Workflow definition | `SKILL.md` | [SKILL.md:1-226]() |
| CSS reusable patterns | `css-patterns.md` | references/css-patterns.md |
| External library configuration | `libraries.md` | references/libraries.md |
| Navigation component | `responsive-nav.md` | references/responsive-nav.md |
| Grid-based architecture template | `architecture.html` | templates/architecture.html |
| Mermaid diagram template | `mermaid-flowchart.html` | templates/mermaid-flowchart.html |
| Table-based data template | `data-table.html` | templates/data-table.html |
| General diagram command | `/generate-web-diagram` | prompts/generate-web-diagram.md |
| Git diff visualization | `/diff-review` | prompts/diff-review.md |
| Plan validation | `/plan-review` | prompts/plan-review.md |
| Context switching aid | `/project-recap` | prompts/project-recap.md |
| Document verification | `/fact-check` | prompts/fact-check.md |
| Output directory | `~/.agent/diagrams/` | N/A (user home directory) |

**Sources:** [README.md:87-106](), [SKILL.md:42-50]()

## Agent Integration Model

Visual-explainer follows the [Agent Skills specification](https://agentskills.io/specification) and integrates through three activation mechanisms:

```mermaid
graph LR
    USER["User request"]
    AGENT["AI Agent<br/>Pi/Claude Code/Other"]
    
    KEYWORD["Keyword detection:<br/>diagram, architecture,<br/>flowchart, visualization"]
    SLASH["Slash commands:<br/>/generate-web-diagram<br/>/diff-review<br/>/plan-review<br/>/project-recap<br/>/fact-check"]
    AUTO["Automatic detection:<br/>Complex tables<br/>4+ rows or 3+ columns"]
    
    SKILL["SKILL.md<br/>Loaded into agent context"]
    
    USER --> AGENT
    
    AGENT --> KEYWORD
    AGENT --> SLASH
    AGENT --> AUTO
    
    KEYWORD --> SKILL
    SLASH --> SKILL
    AUTO --> SKILL
    
    SKILL --> WORKFLOW["4-Phase Workflow"]
```

**Installation locations** by platform:

| Platform | Installation Directory |
|----------|------------------------|
| Pi | `~/.pi/agent/skills/visual-explainer/` |
| Claude Code | `~/.claude/skills/visual-explainer/` |
| Other agents | Point to directory containing `SKILL.md` |

The skill automatically loads when cloned into the agent's skills directory. For slash commands, prompt template files must be copied from `prompts/*.md` to the agent's prompt directory (e.g., `~/.pi/agent/prompts/`).

**Sources:** [README.md:29-50](), [SKILL.md:1-15]()

## Four-Phase Workflow Pipeline

The skill operates as a strict state machine with four sequential phases:

```mermaid
stateDiagram-v2
    [*] --> Think
    
    state Think {
        [*] --> PickAesthetic
        PickAesthetic --> SelectPalette
        SelectPalette --> ChooseTypography
        ChooseTypography --> [*]
    }
    
    Think --> Structure
    
    state Structure {
        [*] --> ReadSKILL
        ReadSKILL --> ConsultReferences
        ConsultReferences --> SelectTemplate
        SelectTemplate --> [*]
    }
    
    Structure --> Style
    
    state Style {
        [*] --> ApplyTheme
        ApplyTheme --> DepthTiers
        DepthTiers --> Animations
        Animations --> [*]
    }
    
    Style --> Deliver
    
    state Deliver {
        [*] --> WriteHTML
        WriteHTML --> SaveFile
        SaveFile --> OpenBrowser
        OpenBrowser --> [*]
    }
    
    Deliver --> [*]
```

**Phase Responsibilities:**

| Phase | Primary Goal | Key Artifacts | File References |
|-------|--------------|---------------|-----------------|
| **Think** | Choose aesthetic direction from 9 options | Palette, typography, layout approach | [SKILL.md:17-40]() |
| **Structure** | Select template and read patterns | Template selection, reference consultation | [SKILL.md:42-93]() |
| **Style** | Apply design system and theming | CSS custom properties, animations, depth tiers | [SKILL.md:95-122]() |
| **Deliver** | Write file, open browser, notify user | HTML file in `~/.agent/diagrams/` | [SKILL.md:124-131]() |

Each phase must complete before the next begins. This linear progression ensures consistency while allowing customization at each decision point.

For detailed mechanics of each phase, see [The Four-Phase Workflow](#2.1).

**Sources:** [SKILL.md:17-131]()

## Template Selection Logic

Content type determines template selection through semantic analysis:

```mermaid
graph TD
    ANALYZE["Agent analyzes content"]
    
    ANALYZE --> CONNECTED{"Connected<br/>diagram?"}
    ANALYZE --> TEXTHEAVY{"Text-heavy<br/>cards?"}
    ANALYZE --> TABULAR{"Tabular<br/>data?"}
    
    CONNECTED -->|Yes| MERMAID["Use mermaid-flowchart.html<br/>For: flowcharts, sequences,<br/>ER, state, mindmap, dataflow"]
    
    TEXTHEAVY -->|Yes| ARCH["Use architecture.html<br/>For: text-heavy<br/>architecture overviews"]
    
    TABULAR -->|Yes| TABLE["Use data-table.html<br/>For: comparisons, audits,<br/>dashboards, tables"]
    
    MERMAID --> OUTPUT["~/.agent/diagrams/<br/>filename.html"]
    ARCH --> OUTPUT
    TABLE --> OUTPUT
```

**Template to Code Entity Mapping:**

| Template | File | Color Palette | Use Cases |
|----------|------|---------------|-----------|
| Mermaid | [templates/mermaid-flowchart.html]() | Teal/Cyan | Flowcharts, sequences, ER diagrams, state machines, mind maps, data flows (8 types) |
| Architecture | [templates/architecture.html]() | Terracotta/Sage | Text-heavy architecture overviews with rich card content (1 type) |
| Data Table | [templates/data-table.html]() | Rose/Cranberry | Tables, comparisons, audits, dashboards (2 types) |

The system routes content automatically—users don't manually select templates. For detailed routing logic and template features, see [Template System](#6).

**Sources:** [SKILL.md:51-66](), [README.md:96-104]()

## External Dependencies

All dependencies load via CDN and embed in the self-contained HTML output:

```mermaid
graph LR
    LIBSMD["libraries.md<br/>CDN import specs"]
    
    MERMAID["Mermaid.js v11<br/>unpkg.com"]
    ELK["@mermaid-js/layout-elk<br/>unpkg.com"]
    CHART["Chart.js v4<br/>cdn.jsdelivr.net"]
    ANIME["anime.js v3.2.2<br/>cdn.jsdelivr.net"]
    FONTS["Google Fonts API<br/>fonts.googleapis.com"]
    
    SURF["surf-cli<br/>Optional AI images"]
    GEMINI["Gemini Nano Banana Pro<br/>Local AI model"]
    
    HTML["Generated HTML<br/>~/.agent/diagrams/"]
    
    LIBSMD -->|"Defines imports"| MERMAID
    LIBSMD -->|"Defines imports"| ELK
    LIBSMD -->|"Defines imports"| CHART
    LIBSMD -->|"Defines imports"| ANIME
    LIBSMD -->|"Defines imports"| FONTS
    
    MERMAID -->|"Embedded script"| HTML
    ELK -->|"Embedded script"| HTML
    CHART -->|"Embedded script"| HTML
    ANIME -->|"Embedded script"| HTML
    FONTS -->|"Embedded link"| HTML
    
    SURF -->|"Optional: base64 images"| HTML
    GEMINI -->|"Powers surf"| SURF
```

**Dependency Management Strategy:**

- **Required libraries**: Loaded via `<script src="https://...">` CDN imports
- **Configuration source**: `references/libraries.md` is the single source of truth for CDN URLs
- **AI image generation**: Optional—system checks `which surf` and degrades gracefully if absent
- **Self-containment**: All resources embed in final HTML (except CDN scripts, which cache in browser)

For detailed library configuration, theming, and initialization code, see [External Libraries Configuration](#5.2).

**Sources:** [README.md:19-20](), [README.md:50-51](), [SKILL.md:71-93]()

## Proactive Table Rendering

The skill automatically detects when the agent is about to render complex ASCII tables and generates HTML instead:

**Activation threshold**: Tables with 4+ rows OR 3+ columns

**Triggering scenarios**:
- Requirement audits (plan vs. actual)
- Feature comparison matrices
- Status reports with multiple columns
- Configuration inventories
- Test result summaries
- Permission/access control tables
- API endpoint lists

The agent generates the HTML page without waiting for explicit user request, then provides a brief text summary in chat while displaying the full table in the browser.

**Sources:** [SKILL.md:3-15](), [SKILL.md:162-165]()

## Output Characteristics

All generated files share these properties:

| Property | Value | Rationale |
|----------|-------|-----------|
| File format | `.html` | Universal browser support, no build tooling |
| File location | `~/.agent/diagrams/` | Persistent storage across sessions |
| Naming convention | Descriptive, content-based (e.g., `modem-architecture.html`) | File purpose visible in directory listings |
| Dependencies | Inline CSS + CDN scripts | Self-contained with browser caching |
| Themes | Light + dark via `prefers-color-scheme` | Respects OS/browser preference |
| Browser opening | Automatic via `open` (macOS) or `xdg-open` (Linux) | Immediate viewing without manual file opening |

**Example generated files**:
- `modem-architecture.html` - Architecture overview with CSS Grid cards
- `pipeline-flow.html` - Mermaid flowchart with handDrawn styling
- `schema-overview.html` - ER diagram with relationship lines
- `diff-review-2024-01-15.html` - Git diff review with 9 sections

**Sources:** [SKILL.md:124-131](), [SKILL.md:194-215]()

## Quality Assurance Gates

Before delivering output, the system validates through seven quality checks:

```mermaid
graph TD
    GENERATE["HTML generated"]
    
    Q1["Squint test:<br/>Hierarchy perceivable<br/>when blurred?"]
    Q2["Swap test:<br/>Distinguishable<br/>from template?"]
    Q3["Both themes:<br/>Light & dark<br/>both work?"]
    Q4["Content complete:<br/>Answers user<br/>question?"]
    Q5["Overflow check:<br/>Content clips<br/>or escapes?"]
    Q6["Mermaid zoom:<br/>Controls present<br/>on all diagrams?"]
    Q7["Clean file:<br/>No console errors<br/>or layout shifts?"]
    
    DELIVER["Deliver to user"]
    
    GENERATE --> Q1
    Q1 -->|Pass| Q2
    Q2 -->|Pass| Q3
    Q3 -->|Pass| Q4
    Q4 -->|Pass| Q5
    Q5 -->|Pass| Q6
    Q6 -->|Pass| Q7
    Q7 -->|Pass| DELIVER
```

Each gate has specific pass criteria and remediation actions if it fails. For detailed validation logic and fix patterns, see [Quality Check Gates](#8.2).

**Sources:** [SKILL.md:217-226]()

## Design Philosophy

Visual-explainer enforces three core principles:

1. **No ASCII art fallback**: When the skill is loaded, agents must generate HTML for all visual content. Box-drawing tables and text-based diagrams are prohibited.

2. **Visual variety enforcement**: The three templates use deliberately distinct color palettes (terracotta/sage, teal/cyan, rose/cranberry) and the agent must choose from 9 aesthetic directions to prevent repetitive output.

3. **Self-contained output**: Each HTML file contains all styling and content inline. External dependencies are limited to CDN-cached libraries that work offline after initial load.

These constraints ensure that generated visualizations are immediately viewable, visually diverse, and production-ready for sharing or embedding in documentation.

**Sources:** [SKILL.md:13-14](), [SKILL.md:28-40](), [README.md:96-104]()

## Next Steps

- To understand the workflow mechanics in detail: [The Four-Phase Workflow](#2.1)
- To learn about aesthetic variety: [Aesthetic Directions and Visual Variety](#2.2)
- To install the skill: [Installation and Integration](#3)
- To use slash commands: [Slash Commands](#4)
- To customize templates: [Customization and Extension](#9.1)
- To troubleshoot issues: [Troubleshooting and Limitations](#10)

**Sources:** [README.md:1-120](), [SKILL.md:1-226]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page explains the foundational concepts of visual-explainer: what an agent skill is, the philosophy behind HTML-based visual explanations, the core workflow pipeline, and the system's architecture. For detailed information about the four-phase workflow, see [The Four-Phase Workflow](#2.1). For information about aesthetic variety and diagram type selection, see [Aesthetic Directions and Visual Variety](#2.2). For automatic table detection behavior, see [Proactive Table Rendering](#2.3).

## What is an Agent Skill?

Visual-explainer is an **agent skill** following the [Agent Skills specification](https://agentskills.io/specification). An agent skill is a modular capability that AI coding agents can load and execute. The skill is defined by a `SKILL.md` file at the repository root that contains:

- Metadata (name, description, version, license, compatibility requirements)
- A workflow definition that the agent follows
- Design principles and quality standards
- References to supporting files (templates, patterns, configurations)

The agent loads the skill by reading `SKILL.md` when the user mentions relevant keywords (diagrams, architecture, flowcharts, schemas, visualizations) or invokes a prompt template (slash command). The skill persists across conversations within the same project context.

**Agent compatibility**: Visual-explainer integrates with Pi agents, Claude Code agents, and any agent platform that supports the Agent Skills specification. Installation involves cloning the repository to the agent's skills directory (e.g., `~/.pi/agent/skills/` or `~/.claude/skills/`).

**Sources**: [README.md:31-42](), [SKILL.md:1-9]()

## The Visual-Explainer Philosophy

Visual-explainer exists to solve a specific problem: **agents default to ASCII art when asked for diagrams, producing unreadable output for anything beyond trivial cases**. Box-drawing characters, monospace alignment hacks, and text arrows work for 3-box flowcharts but fail catastrophically for real system architectures, complex data tables, or multi-entity schemas.

The system's core philosophy:

| Principle | Implementation |
|-----------|----------------|
| **No ASCII fallback** | When skill is loaded, always generate HTML instead of terminal output |
| **Self-contained output** | Single `.html` file with embedded dependencies (CDN libraries, base64 images) |
| **Immediate viewing** | Automatically open generated file in browser via `open`/`xdg-open` |
| **Visual variety** | 9 aesthetic directions and 3 distinct color palettes prevent template look |
| **Proactive rendering** | Detect complex tables (4+ rows or 3+ columns) and generate HTML automatically |

The system emphasizes **styled, interactive output** over terminal-constrained ASCII. Generated pages include:
- Light and dark theme support via CSS custom properties
- Interactive Mermaid diagrams with zoom and pan controls
- Responsive navigation for multi-section documents
- Real typography (Google Fonts), never default system fonts
- Subtle animations with `prefers-reduced-motion` support

**Sources**: [README.md:23-28](), [SKILL.md:3-15]()

## The Four-Phase Workflow Pipeline

Every diagram generation follows a strict 4-phase state machine defined in `SKILL.md`. The workflow cannot skip phases or execute them out of order.

```mermaid
stateDiagram-v2
    [*] --> Think
    Think --> Structure
    Structure --> Style
    Style --> Deliver
    Deliver --> [*]
    
    state Think {
        [*] --> SelectAesthetic
        SelectAesthetic --> ChooseTypography
        ChooseTypography --> [*]
    }
    
    state Structure {
        [*] --> ReadSKILL
        ReadSKILL --> ConsultReferences
        ConsultReferences --> SelectTemplate
        SelectTemplate --> [*]
    }
    
    state Style {
        [*] --> ApplyTheme
        ApplyTheme --> BuildDepthHierarchy
        BuildDepthHierarchy --> ConfigureAnimations
        ConfigureAnimations --> [*]
    }
    
    state Deliver {
        [*] --> WriteHTML
        WriteHTML --> SaveToAgentDiagrams
        SaveToAgentDiagrams --> OpenBrowser
        OpenBrowser --> NotifyUser
        NotifyUser --> [*]
    }
```

**Workflow Phase Overview**

**Sources**: Diagram 2 from high-level architecture, [SKILL.md:17-123]()

### Phase 1: Think

The agent commits to an aesthetic direction from 9 options (monochrome terminal, editorial, blueprint, neon, paper/ink, sketch, IDE-inspired, data-dense, gradient mesh) and selects typography from Google Fonts. The system explicitly avoids default fonts (Inter, Roboto, Arial, system-ui). This phase takes "5 seconds, not 5 minutes" and establishes visual direction before any code generation.

### Phase 2: Structure

The agent reads `SKILL.md` to understand the workflow, then consults three reference documents:
- `references/css-patterns.md` for reusable layout patterns
- `references/libraries.md` for CDN imports and library configuration
- `references/responsive-nav.md` for multi-section navigation patterns

Based on content type analysis (11 diagram types), the agent selects one of three templates:
- `templates/architecture.html` for text-heavy overviews
- `templates/mermaid-flowchart.html` for connected diagrams
- `templates/data-table.html` for tabular data

### Phase 3: Style

The agent applies the chosen aesthetic through CSS custom properties, establishes depth hierarchy via shadow tiers, configures animations with role-based choreography (`fadeUp`, `fadeScale`, `drawIn`, `countUp`), and implements overflow protection patterns.

### Phase 4: Deliver

The agent optionally generates AI illustrations via `surf-cli` (if available), writes the self-contained HTML file to `~/.agent/diagrams/`, automatically opens it in the browser, and notifies the user of the file path.

For detailed information about each phase, see [The Four-Phase Workflow](#2.1).

**Sources**: [SKILL.md:17-123]()

## Self-Contained HTML Architecture

Visual-explainer produces **single-file output** with no external dependencies except CDN-loaded libraries. Each generated `.html` file is self-contained and portable.

```mermaid
graph TD
    HTML["Generated HTML File<br/>~/.agent/diagrams/filename.html"]
    
    HEAD["<head> Section"]
    STYLE["<style> Inline CSS"]
    FONTS["Google Fonts CDN"]
    
    BODY["<body> Content"]
    SEMANTIC["Semantic HTML<br/>sections, tables, lists"]
    MERMAID_SCRIPT["Mermaid.js CDN"]
    CHART_SCRIPT["Chart.js CDN"]
    ANIME_SCRIPT["anime.js CDN"]
    SURF_IMAGE["Base64 Images<br/>data:image/png;base64,..."]
    
    HTML --> HEAD
    HTML --> BODY
    
    HEAD --> STYLE
    HEAD --> FONTS
    
    BODY --> SEMANTIC
    BODY --> MERMAID_SCRIPT
    BODY --> CHART_SCRIPT
    BODY --> ANIME_SCRIPT
    BODY --> SURF_IMAGE
    
    FONTS --> CACHED["Browser Cache"]
    MERMAID_SCRIPT --> CACHED
    CHART_SCRIPT --> CACHED
    ANIME_SCRIPT --> CACHED
```

**Self-Contained HTML Architecture**

**Key architectural decisions**:

| Component | Strategy | Rationale |
|-----------|----------|-----------|
| CSS | Inline `<style>` tag | No external stylesheets; all theme variables and layout in single file |
| JavaScript | Inline `<script>` tags | Library initialization code embedded; no separate `.js` files |
| External libraries | CDN links | Mermaid.js, Chart.js, anime.js loaded from CDN; browser caching after first load |
| Fonts | Google Fonts API | Custom typography via CDN `<link>` in `<head>` |
| AI images | Base64 data URIs | Generated via `surf-cli`, embedded as `data:image/png;base64,...` |
| Output location | `~/.agent/diagrams/` | Persistent directory across sessions |

This architecture enables **offline resilience** (after initial CDN loads), **portability** (single file can be shared or moved), and **no build step** (pure HTML/CSS/JS).

**Sources**: [SKILL.md:192-214](), [README.md:19](), Diagram 5 from high-level architecture

## Template System and Content Routing

The system uses **semantic content analysis** to route to appropriate templates rather than requiring manual user selection. The agent analyzes the type of information being visualized and selects the matching template.

```mermaid
graph LR
    ANALYZE["Content Analysis"]
    
    FLOWCHART["Flowcharts<br/>Processes<br/>Pipelines"]
    SEQUENCE["Sequence Diagrams<br/>Time-based"]
    ER["ER Diagrams<br/>Database Schemas"]
    STATE["State Machines<br/>Decision Trees"]
    MINDMAP["Mind Maps<br/>Hierarchies"]
    DATAFLOW["Data Flow<br/>Labeled Edges"]
    ARCH_MERM["Architecture<br/>Topology Focus"]
    OTHER["Other Connected<br/>Diagrams"]
    
    ARCH_CSS["Architecture<br/>Text-heavy"]
    
    TABLES["Data Tables<br/>Comparisons"]
    DASHBOARD["Dashboards<br/>Metrics"]
    
    MERM_TEMPLATE["templates/mermaid-flowchart.html<br/>Teal/Cyan Palette"]
    ARCH_TEMPLATE["templates/architecture.html<br/>Terracotta/Sage Palette"]
    TABLE_TEMPLATE["templates/data-table.html<br/>Rose/Cranberry Palette"]
    
    ANALYZE --> FLOWCHART
    ANALYZE --> SEQUENCE
    ANALYZE --> ER
    ANALYZE --> STATE
    ANALYZE --> MINDMAP
    ANALYZE --> DATAFLOW
    ANALYZE --> ARCH_MERM
    ANALYZE --> OTHER
    ANALYZE --> ARCH_CSS
    ANALYZE --> TABLES
    ANALYZE --> DASHBOARD
    
    FLOWCHART --> MERM_TEMPLATE
    SEQUENCE --> MERM_TEMPLATE
    ER --> MERM_TEMPLATE
    STATE --> MERM_TEMPLATE
    MINDMAP --> MERM_TEMPLATE
    DATAFLOW --> MERM_TEMPLATE
    ARCH_MERM --> MERM_TEMPLATE
    OTHER --> MERM_TEMPLATE
    
    ARCH_CSS --> ARCH_TEMPLATE
    
    TABLES --> TABLE_TEMPLATE
    DASHBOARD --> TABLE_TEMPLATE
```

**Content Routing Logic**

**Template selection criteria** (from [SKILL.md:51-66]()):

| Template | Used When | Key Features |
|----------|-----------|-------------|
| `mermaid-flowchart.html` | Connections, processes, flows, relationships, topology | Automatic layout via Mermaid + ELK; handDrawn or classic look; zoom controls required |
| `architecture.html` | Text-heavy overviews where card content > connections | CSS Grid cards; flow arrows; no automatic layout; depth tiers |
| `data-table.html` | Structured data, comparisons, audits, dashboards | HTML `<table>` elements; sticky headers; KPI cards; status badges; Chart.js |

The three templates use **deliberately different color palettes** (terracotta/sage, teal/cyan, rose/cranberry) to encourage visual variety. This prevents the agent from defaulting to a single aesthetic across all outputs.

**Sources**: [SKILL.md:51-191](), Diagram 4 from high-level architecture

## Proactive Table Rendering

Visual-explainer implements **automatic detection** of complex tabular data in conversations. When the agent is about to render a table with **4+ rows or 3+ columns** in the terminal, the skill intercepts and generates an HTML page instead.

**Detection threshold**:
- Row threshold: 4 or more rows (excluding header)
- Column threshold: 3 or more columns
- Applies to: comparisons, audits, feature matrices, status reports, configuration tables, test summaries, dependency lists, API inventories

**Behavior**:
1. Agent detects imminent ASCII table output
2. Skill activates automatically (no user command needed)
3. HTML page generated with styled table
4. File saved to `~/.agent/diagrams/`
5. Browser opens automatically
6. Brief text summary shown in chat, pointing to HTML file

This removes the decision burden from users—they don't need to remember to request HTML output for tables. The system proactively handles complex tabular data.

For detailed information about table patterns and styling, see [Proactive Table Rendering](#2.3).

**Sources**: [SKILL.md:3](), [SKILL.md:15](), [README.md:54]()

## File Structure and Output Location

Every generated diagram follows a consistent structure defined in [SKILL.md:192-214]():

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Descriptive Title</title>
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* CSS custom properties for theming */
    /* Layout patterns */
    /* Component styles */
  </style>
</head>
<body>
  <!-- Semantic HTML: sections, headings, lists, tables, inline SVG -->
  <!-- Optional: <script> for Mermaid, Chart.js, or anime.js -->
</body>
</html>
```

**Output location and naming**:
- **Directory**: `~/.agent/diagrams/` (persists across sessions)
- **Filename pattern**: Descriptive based on content (e.g., `modem-architecture.html`, `pipeline-flow.html`, `schema-overview.html`)
- **Opening**: Automatic via `open` (macOS) or `xdg-open` (Linux)
- **User notification**: File path displayed in chat for re-opening or sharing

**Sources**: [SKILL.md:192-214](), [SKILL.md:124-130]()

## Integration Points with Agent Systems

Visual-explainer integrates with agent systems through multiple activation mechanisms:

```mermaid
graph TD
    USER["User Input"]
    
    KEYWORDS["Keywords Detected<br/>diagrams, architecture,<br/>flowcharts, schemas,<br/>visualizations"]
    
    SLASHCMD["Slash Commands<br/>/generate-web-diagram<br/>/diff-review<br/>/plan-review<br/>/project-recap<br/>/fact-check"]
    
    TABLEDETECT["Table Detection<br/>4+ rows or 3+ columns<br/>automatic activation"]
    
    SKILLMD["SKILL.md Workflow<br/>Core pipeline definition"]
    
    REFS["References Consultation<br/>css-patterns.md<br/>libraries.md<br/>responsive-nav.md"]
    
    TEMPLATES["Template Selection<br/>architecture.html<br/>mermaid-flowchart.html<br/>data-table.html"]
    
    OUTPUT["Generated HTML<br/>~/.agent/diagrams/"]
    
    BROWSER["Browser Opens<br/>open/xdg-open"]
    
    USER --> KEYWORDS
    USER --> SLASHCMD
    USER --> TABLEDETECT
    
    KEYWORDS --> SKILLMD
    SLASHCMD --> SKILLMD
    TABLEDETECT --> SKILLMD
    
    SKILLMD --> REFS
    REFS --> TEMPLATES
    TEMPLATES --> OUTPUT
    OUTPUT --> BROWSER
```

**Agent Integration Architecture**

**Activation mechanisms**:

1. **Keyword detection**: Agent loads skill when user mentions diagrams, architecture, flowcharts, schemas, or visualizations
2. **Slash commands**: Five prompt templates in `prompts/*.md` that explicitly load the skill
3. **Proactive table rendering**: Automatic activation when agent detects complex table output

**Prompt template structure**: Each template in `prompts/*.md` contains:
- `pi-prompt-template: true` frontmatter (Pi agents)
- Explicit skill loading: "Load the skill at ~/.pi/agent/skills/visual-explainer"
- Specific instructions for that use case (diff review, plan review, etc.)

**Installation locations**:
- Pi agents: `~/.pi/agent/skills/visual-explainer/` (skill) + `~/.pi/agent/prompts/` (templates)
- Claude Code: `~/.claude/skills/visual-explainer/`
- Generic agents: Point to `SKILL.md` directly or paste contents into system prompt

**Sources**: [README.md:29-48](), [SKILL.md:3](), [CHANGELOG.md:5]()

## Quality Verification System

Before delivering output, the system enforces a 7-gate quality check pipeline defined in [SKILL.md:216-226]():

| Gate | Test | Failure Action |
|------|------|----------------|
| **Squint test** | Visual hierarchy perceivable when blurred? | Strengthen visual distinction |
| **Swap test** | Still distinguishable from template after font/color swap? | Push aesthetic further |
| **Both themes** | Light and dark modes both look intentional? | Fix broken theme |
| **Content complete** | Conveys what user asked for? | Add missing information |
| **Overflow check** | Content clips or escapes container? | Apply `min-width: 0`, `overflow-wrap`, absolute markers |
| **Mermaid zoom** | Every diagram has zoom controls? | Add `+/-/reset` buttons, `Ctrl+scroll`, click-drag |
| **Clean file** | No console errors or layout shifts? | Debug and fix issues |

This verification system ensures both **factual accuracy** (content completeness) and **presentation quality** (visual hierarchy, overflow protection). Gates cannot be skipped.

For information about the verification checkpoint for data-gathering prompts (fact sheet generation), see [Verification and Quality Assurance](#8).

**Sources**: [SKILL.md:216-226](), Diagram 6 from high-level architecture

---

# Page: The Four-Phase Workflow

# The Four-Phase Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This document provides a detailed technical explanation of the four-phase pipeline that governs all diagram generation in the visual-explainer system. The workflow is defined in [SKILL.md:17-130]() and consists of sequential phases: **Think** (aesthetic selection), **Structure** (template and rendering approach selection), **Style** (design application), and **Deliver** (file writing and browser opening).

For details on the nine aesthetic directions available in the Think phase, see [Aesthetic Directions and Visual Variety](#2.2). For information on the reference materials consulted in the Structure phase, see [Reference System](#5). For details on the template files selected in the Structure phase, see [Template System](#6). For information on the theming system applied in the Style phase, see [Theming and Dark Mode](#7). For quality verification that follows the Deliver phase, see [Verification and Quality Assurance](#8).

**Sources:** [SKILL.md:1-226](), [CHANGELOG.md:14-23]()

---

## Workflow State Machine

The workflow operates as a strict state machine where each phase must complete before the next begins. No phase can be skipped, and the system cannot proceed to a later phase without completing earlier phases.

**Diagram: Four-Phase State Machine**

```mermaid
stateDiagram-v2
    [*] --> Think
    
    Think --> Structure: "Aesthetic committed"
    Structure --> Style: "Template selected"
    Style --> Deliver: "Design applied"
    Deliver --> [*]: "File written + browser opened"
    
    note right of Think
        Decision Point:
        - Diagram type (11 types)
        - Aesthetic (9 directions)
        - Target audience
        Output: Design direction
    end note
    
    note right of Structure
        File Reads:
        - ./templates/*.html
        - ./references/css-patterns.md
        - ./references/libraries.md
        - ./references/responsive-nav.md
        Output: Template choice + patterns
    end note
    
    note right of Style
        Application:
        - CSS custom properties
        - Typography pairing
        - Depth tier system
        - Animation choreography
        Output: Styled HTML content
    end note
    
    note right of Deliver
        File Operations:
        - Write to ~/.agent/diagrams/
        - Execute 'open' or 'xdg-open'
        - Log file path to user
        Output: Browser displaying HTML
    end note
```

**Sources:** [SKILL.md:17-130](), Diagram 2 from high-level architecture

---

## Phase 1: Think (Aesthetic Selection)

The Think phase commits to a design direction before any HTML generation occurs. This phase is time-boxed to "5 seconds, not 5 minutes" per [SKILL.md:19](). The agent must make three decisions:

**Diagram: Think Phase Decision Tree**

```mermaid
graph TD
    ThinkStart["Think Phase Start"]
    
    ThinkStart --> AudienceQ["Who is looking?"]
    AudienceQ --> DevAud["Developer understanding system"]
    AudienceQ --> PMAud["PM seeing big picture"]
    AudienceQ --> TeamAud["Team reviewing proposal"]
    
    DevAud --> DiagramTypeQ
    PMAud --> DiagramTypeQ
    TeamAud --> DiagramTypeQ
    
    DiagramTypeQ["What type of diagram?"]
    DiagramTypeQ --> Arch["Architecture"]
    DiagramTypeQ --> Flow["Flowchart"]
    DiagramTypeQ --> Seq["Sequence"]
    DiagramTypeQ --> DataFlow["Data Flow"]
    DiagramTypeQ --> ER["Schema/ER"]
    DiagramTypeQ --> State["State Machine"]
    DiagramTypeQ --> Mind["Mind Map"]
    DiagramTypeQ --> Table["Data Table"]
    DiagramTypeQ --> Timeline["Timeline"]
    DiagramTypeQ --> Dashboard["Dashboard"]
    DiagramTypeQ --> Compare["Comparison"]
    
    Arch --> AestheticQ
    Flow --> AestheticQ
    Seq --> AestheticQ
    DataFlow --> AestheticQ
    ER --> AestheticQ
    State --> AestheticQ
    Mind --> AestheticQ
    Table --> AestheticQ
    Timeline --> AestheticQ
    Dashboard --> AestheticQ
    Compare --> AestheticQ
    
    AestheticQ["What aesthetic?"]
    AestheticQ --> Mono["Monochrome terminal"]
    AestheticQ --> Editorial["Editorial"]
    AestheticQ --> Blueprint["Blueprint"]
    AestheticQ --> Neon["Neon dashboard"]
    AestheticQ --> Paper["Paper/ink"]
    AestheticQ --> Sketch["Hand-drawn sketch"]
    AestheticQ --> IDE["IDE-inspired"]
    AestheticQ --> Dense["Data-dense"]
    AestheticQ --> Gradient["Gradient mesh"]
    
    Mono --> ThinkEnd["Design direction committed"]
    Editorial --> ThinkEnd
    Blueprint --> ThinkEnd
    Neon --> ThinkEnd
    Paper --> ThinkEnd
    Sketch --> ThinkEnd
    IDE --> ThinkEnd
    Dense --> ThinkEnd
    Gradient --> ThinkEnd
```

### Audience Analysis

The workflow begins by identifying the target audience, which shapes information density and visual complexity [SKILL.md:23]():

- **Developer understanding a system**: Higher technical density, code references, implementation details
- **PM seeing the big picture**: Executive summary emphasis, simplified architecture, decision rationale
- **Team reviewing a proposal**: Balanced detail, emphasis on tradeoffs and risks

### Diagram Type Selection (11 Types)

The system categorizes content into 11 distinct diagram types [SKILL.md:25-26]():

| Diagram Type | Key Characteristics | Typical Use Case |
|--------------|---------------------|------------------|
| Architecture | System component relationships | [SKILL.md:135-139]() |
| Flowchart/Pipeline | Process steps with branches | [SKILL.md:141-142]() |
| Sequence | Time-based actor interactions | [SKILL.md:144-145]() |
| Data Flow | Data transformations with edge labels | [SKILL.md:147-148]() |
| Schema/ER | Entity relationships | [SKILL.md:150-151]() |
| State Machine | State transitions | [SKILL.md:153-156]() |
| Mind Map | Hierarchical breakdown | [SKILL.md:158-159]() |
| Data Table | Structured row/column data | [SKILL.md:161-185]() |
| Timeline | Temporal sequence | [SKILL.md:187]() |
| Dashboard | Metrics with KPIs | [SKILL.md:189-190]() |
| Comparison | Side-by-side analysis | [SKILL.md:163-165]() |

### Aesthetic Direction (9 Options)

The workflow mandates selecting one of nine distinct aesthetic directions [SKILL.md:27-36](). The system enforces visual variety through the "swap test" [SKILL.md:38](): if replacing the styling with a generic dark theme makes the output indistinguishable, the aesthetic has failed.

The nine directions are:

1. **Monochrome terminal**: Green/amber on black, monospace typography
2. **Editorial**: Serif headlines, generous whitespace, muted palette
3. **Blueprint**: Technical drawing feel, grid lines, precise alignment
4. **Neon dashboard**: Saturated accents on deep dark, glowing edges
5. **Paper/ink**: Warm cream background, hand-drawn feel, sketchy borders
6. **Hand-drawn/sketch**: Mermaid `handDrawn` mode, wiggly lines, whiteboard feel
7. **IDE-inspired**: Borrowed color schemes (Dracula, Nord, Catppuccin, Solarized, Gruvbox, One Dark)
8. **Data-dense**: Small type, tight spacing, maximum information density
9. **Gradient mesh**: Bold gradients, glassmorphism, modern SaaS aesthetic

The workflow explicitly prohibits defaulting to generic choices. If the previous diagram was dark and technical, the next should be light and editorial [SKILL.md:38]().

**Sources:** [SKILL.md:17-38]()

---

## Phase 2: Structure (Template and Pattern Selection)

The Structure phase reads reference materials and selects the appropriate template and rendering approach. This phase emphasizes consultation over memorization: "Don't memorize it — read it each time to absorb the patterns" [SKILL.md:42]().

**Diagram: Structure Phase File Dependencies**

```mermaid
graph TB
    StructStart["Structure Phase Start"]
    
    subgraph "File Reads - Reference Materials"
        CSSPatterns["./references/css-patterns.md"]
        LibrariesMD["./references/libraries.md"]
        ResponsiveNav["./references/responsive-nav.md"]
    end
    
    subgraph "File Reads - Templates"
        ArchHTML["./templates/architecture.html"]
        MermaidHTML["./templates/mermaid-flowchart.html"]
        TableHTML["./templates/data-table.html"]
    end
    
    StructStart --> DiagramTypeRouter{"Diagram Type<br/>from Think Phase"}
    
    DiagramTypeRouter -->|"Text-heavy<br/>architecture"| ReadArch["Read architecture.html"]
    DiagramTypeRouter -->|"Flowchart, Sequence,<br/>ER, State, Mind Map,<br/>Data Flow, Topology"| ReadMermaid["Read mermaid-flowchart.html"]
    DiagramTypeRouter -->|"Data tables,<br/>Comparisons,<br/>Audits"| ReadTable["Read data-table.html"]
    
    ReadArch --> ArchHTML
    ReadMermaid --> MermaidHTML
    ReadTable --> TableHTML
    
    ArchHTML --> ConsultCSS
    MermaidHTML --> ConsultCSS
    TableHTML --> ConsultCSS
    
    ConsultCSS["Consult css-patterns.md<br/>for layout patterns"]
    ConsultCSS --> CSSPatterns
    
    ConsultCSS --> ConsultLibs["Consult libraries.md<br/>for CDN imports"]
    ConsultLibs --> LibrariesMD
    
    ConsultLibs --> CheckSections{"4+ sections?"}
    CheckSections -->|"Yes"| ReadNav["Read responsive-nav.md<br/>for TOC pattern"]
    CheckSections -->|"No"| StructEnd
    ReadNav --> ResponsiveNav
    ResponsiveNav --> StructEnd["Template + Patterns Selected"]
```

### Template Selection Logic

The Structure phase uses a routing table [SKILL.md:52-65]() to map diagram types to rendering approaches:

| Diagram Type | Rendering Approach | Template File | Rationale |
|--------------|-------------------|---------------|-----------|
| Architecture (text-heavy) | CSS Grid cards + flow arrows | `./templates/architecture.html` | Rich card content needs CSS control [SKILL.md:55]() |
| Architecture (topology-focused) | Mermaid graph | `./templates/mermaid-flowchart.html` | Visible connections need automatic edge routing [SKILL.md:56]() |
| Flowchart/Pipeline | Mermaid | `./templates/mermaid-flowchart.html` | Automatic node positioning and edge routing [SKILL.md:57]() |
| Sequence | Mermaid | `./templates/mermaid-flowchart.html` | Lifelines, messages, activation boxes need automatic layout [SKILL.md:58]() |
| Data Flow | Mermaid with edge labels | `./templates/mermaid-flowchart.html` | Connections and data descriptions need auto-routing [SKILL.md:59]() |
| ER/Schema | Mermaid | `./templates/mermaid-flowchart.html` | Relationship lines between entities need auto-routing [SKILL.md:60]() |
| State Machine | Mermaid | `./templates/mermaid-flowchart.html` | State transitions with labeled edges need automatic layout [SKILL.md:61]() |
| Mind Map | Mermaid | `./templates/mermaid-flowchart.html` | Hierarchical branching needs automatic positioning [SKILL.md:62]() |
| Data Table | HTML `<table>` | `./templates/data-table.html` | Semantic markup, accessibility, copy-paste behavior [SKILL.md:63]() |
| Timeline | CSS (central line + cards) | `./templates/architecture.html` | Simple linear layout doesn't need layout engine [SKILL.md:64]() |
| Dashboard | CSS Grid + Chart.js | `./templates/data-table.html` | Card grid with embedded charts [SKILL.md:65]() |

### Reference Material Consultation

The Structure phase reads three reference documents:

1. **`./references/css-patterns.md`** [SKILL.md:47](): Provides reusable CSS patterns including theme setup, depth tiers, node cards, grid layouts, data tables, connectors, animations, and overflow protection.

2. **`./references/libraries.md`** [SKILL.md:67](): Defines CDN imports and configuration for external libraries (Mermaid.js, Chart.js, anime.js, Google Fonts), including theming strategies and initialization code.

3. **`./references/responsive-nav.md`** [SKILL.md:49](): Provides the sticky sidebar TOC pattern (desktop) that transforms to horizontal scrollable bar (mobile), including IntersectionObserver scroll spy. Only consulted for pages with 4+ sections.

### Mermaid Configuration

For diagrams routed to Mermaid, the Structure phase must configure:

- **Theme**: Always use `theme: 'base'` with custom `themeVariables` to match page palette [SKILL.md:67]()
- **Look**: Either `look: 'handDrawn'` for sketch aesthetic or `look: 'classic'` for clean lines [SKILL.md:67]()
- **Layout**: Use `layout: 'elk'` for complex graphs, which requires `@mermaid-js/layout-elk` package via CDN [SKILL.md:67]()
- **Zoom Controls**: Every `.mermaid-wrap` container must include `+/-/reset` buttons, Ctrl/Cmd+scroll zoom, and click-drag panning [SKILL.md:69]()

### Optional surf-cli Integration

If `surf-cli` is available (checked via `which surf` [SKILL.md:71]()), the Structure phase may plan for AI-generated illustrations. The workflow uses surf to generate images via Gemini, base64 encodes them for self-containment, and embeds them in the HTML [SKILL.md:71-92]().

Images are used for:
- Hero banners establishing visual tone
- Conceptual illustrations for abstract systems Mermaid cannot express
- Educational diagrams benefiting from artistic rendering
- Decorative accents reinforcing the aesthetic

The system degrades gracefully if surf is unavailable—the page works without images [SKILL.md:90]().

**Sources:** [SKILL.md:40-92]()

---

## Phase 3: Style (Design Application)

The Style phase applies the aesthetic direction from the Think phase using patterns from the Structure phase. This phase implements seven design principles defined in [SKILL.md:94-121]().

**Diagram: Style Phase Application Layers**

```mermaid
graph TD
    StyleStart["Style Phase Start"]
    
    StyleStart --> Typography["1. Typography Selection"]
    Typography --> TypographyImpl["Google Fonts pairing<br/>Display font + Mono font<br/>No Inter/Roboto/Arial"]
    TypographyImpl --> TypographyCode["&lt;link&gt; in &lt;head&gt;<br/>font-family with fallback"]
    
    TypographyCode --> Color["2. Color System"]
    Color --> ColorImpl["CSS custom properties<br/>--bg, --surface, --border<br/>--text, --text-dim<br/>3-5 accent colors"]
    ColorImpl --> ColorCode["Define in :root<br/>Override in @media"]
    
    ColorCode --> Surfaces["3. Surface Depth"]
    Surfaces --> SurfacesImpl["2-4% lightness shifts<br/>Low-opacity rgba borders"]
    SurfacesImpl --> SurfacesCode["Subtle gradients<br/>Grid patterns<br/>Radial glows"]
    
    SurfacesCode --> Weight["4. Visual Weight"]
    Weight --> WeightImpl["Hero sections elevated<br/>Body content flat<br/>Secondary recessed"]
    WeightImpl --> WeightCode["node--hero pattern<br/>.node default<br/>node--recessed pattern"]
    
    WeightCode --> Depth["5. Surface Hierarchy"]
    Depth --> DepthImpl["Vary card depth by importance<br/>Elevated shadows + accent tints"]
    DepthImpl --> DepthCode["See depth tiers in<br/>css-patterns.md"]
    
    DepthCode --> Animation["6. Animation Choreography"]
    Animation --> AnimationImpl["fadeUp for cards<br/>fadeScale for KPIs<br/>drawIn for connectors<br/>countUp for numbers"]
    AnimationImpl --> AnimationCode["Staggered timing<br/>prefers-reduced-motion<br/>anime.js via CDN"]
    
    AnimationCode --> Atmosphere["7. Background Atmosphere"]
    Atmosphere --> AtmosphereImpl["No flat solid colors<br/>Subtle gradients<br/>Faint grid patterns"]
    AtmosphereImpl --> StyleEnd["Styled HTML Content"]
```

### Principle 1: Typography

Typography selection follows strict rules [SKILL.md:98]():
- Pick a distinctive font pairing from Google Fonts
- Combine a display/heading font with character and a mono font for technical labels
- Never use Inter, Roboto, Arial, or system-ui as primary font
- Load via `<link>` in `<head>`
- Include system font fallback in `font-family` stack for offline resilience

### Principle 2: Color System

Color is defined using CSS custom properties [SKILL.md:100-109](). Minimum required variables:
- `--bg`: Page background
- `--surface`: Card/container backgrounds
- `--border`: Border colors
- `--text`: Primary text color
- `--text-dim`: Secondary text color
- 3-5 accent colors with full and dim variants

Theme switching strategy:
```css
/* Light-first (editorial, paper/ink, blueprint) */
:root { /* light values */ }
@media (prefers-color-scheme: dark) { :root { /* dark values */ } }

/* Dark-first (neon, IDE-inspired, terminal) */
:root { /* dark values */ }
@media (prefers-color-scheme: light) { :root { /* light values */ } }
```

### Principle 3: Surface Depth

Surfaces build depth through subtle lightness shifts of 2-4% between levels [SKILL.md:112](). Borders use low-opacity rgba values:
- Dark mode: `rgba(255,255,255,0.08)`
- Light mode: `rgba(0,0,0,0.08)`

This creates borders that are "visible when you look, invisible when you don't" [SKILL.md:112]().

### Principle 4: Background Atmosphere

The workflow prohibits flat solid color backgrounds [SKILL.md:115](). Instead, use:
- Subtle gradients
- Faint grid patterns via CSS
- Gentle radial glows behind focal areas

The background should feel like a space, not a void.

### Principle 5: Visual Weight

Not every section receives equal visual treatment [SKILL.md:117](). Hierarchy is enforced through:
- **Executive summaries and key metrics**: Larger type, more padding, subtle accent-tinted background zones
- **Reference sections**: Compact presentation, lower visual priority
- **Collapsible sections**: Use `<details>/<summary>` for useful but non-primary content

### Principle 6: Surface Hierarchy via Depth Tiers

Card depth signals importance using the depth tier system from `css-patterns.md` [SKILL.md:118]():
- **Hero sections**: `node--hero` pattern with elevated shadows and accent-tinted backgrounds
- **Body content**: Default `.node` styling (flat)
- **Code blocks and secondary content**: `node--recessed` pattern (feels recessed)

The workflow warns: "Don't make everything elevated — when everything pops, nothing does" [SKILL.md:118]().

### Principle 7: Animation Choreography

Animations are role-based [SKILL.md:120]():
- `fadeUp`: Cards and sections
- `fadeScale`: KPI cards and badges
- `drawIn`: SVG connectors
- `countUp`: Hero numbers

Staggered fade-ins on page load guide the eye through hierarchy. The system always respects `prefers-reduced-motion` [SKILL.md:120](). For orchestrated multi-element sequences, anime.js is loaded via CDN (configuration in `libraries.md`).

**Sources:** [SKILL.md:94-121]()

---

## Phase 4: Deliver (File Writing and Browser Opening)

The Deliver phase writes the generated HTML to disk, opens it in the browser, and notifies the user. This is the only phase that performs file system operations.

**Diagram: Deliver Phase File Operations**

```mermaid
sequenceDiagram
    participant Agent
    participant FileSystem as "File System<br/>(~/.agent/diagrams/)"
    participant SurfCLI as "surf-cli<br/>(optional)"
    participant Browser
    participant User
    
    Agent->>SurfCLI: which surf
    alt surf available
        SurfCLI-->>Agent: path to surf binary
        Agent->>SurfCLI: surf gemini "prompt"<br/>--generate-image /tmp/ve-img.png
        SurfCLI-->>Agent: image generated
        Agent->>Agent: base64 encode image
        Agent->>Agent: embed as data URI in HTML
        Agent->>FileSystem: rm /tmp/ve-img.png
    else surf not available
        SurfCLI-->>Agent: command not found
        Agent->>Agent: skip image generation
    end
    
    Agent->>Agent: Generate filename<br/>(content-based)
    Agent->>FileSystem: Write HTML to<br/>~/.agent/diagrams/filename.html
    FileSystem-->>Agent: File written successfully
    
    alt macOS
        Agent->>Browser: open ~/.agent/diagrams/filename.html
    else Linux
        Agent->>Browser: xdg-open ~/.agent/diagrams/filename.html
    end
    
    Browser-->>User: Display HTML page
    Agent->>User: Notify: "Diagram written to<br/>~/.agent/diagrams/filename.html"
```

### Output Location

All generated HTML files are written to `~/.agent/diagrams/` [SKILL.md:124](). This directory persists across agent sessions, allowing users to accumulate a history of generated diagrams.

### Filename Convention

Filenames are descriptive and based on content [SKILL.md:124]():
- `modem-architecture.html`
- `pipeline-flow.html`
- `schema-overview.html`

The filename should be specific enough to identify the content without opening the file.

### surf-cli Image Generation (Optional)

If surf-cli is available, the Deliver phase executes [SKILL.md:71-83]():

1. Check availability: `which surf`
2. Generate image: `surf gemini "descriptive prompt" --generate-image /tmp/ve-img.png --aspect-ratio 16:9`
3. Base64 encode:
   - macOS: `IMG=$(base64 -i /tmp/ve-img.png)`
   - Linux: `IMG=$(base64 -w 0 /tmp/ve-img.png)`
4. Embed in HTML: `<img src="data:image/png;base64,${IMG}" alt="descriptive alt text">`
5. Clean up: `rm /tmp/ve-img.png`

The workflow specifies aspect ratios [SKILL.md:92]():
- `--aspect-ratio 16:9`: Hero banners
- `--aspect-ratio 1:1`: Inline illustrations

### Browser Opening

After writing the file, the system opens it in the default browser [SKILL.md:126-128]():
- **macOS**: `open ~/.agent/diagrams/filename.html`
- **Linux**: `xdg-open ~/.agent/diagrams/filename.html`

### User Notification

The final step notifies the user of the file path [SKILL.md:130](), allowing them to re-open or share the HTML file.

**Sources:** [SKILL.md:123-130]()

---

## Quality Gates (Post-Deliver Validation)

Although not technically part of the four phases, the workflow defines seven quality checks that must pass before the Deliver phase is considered complete [SKILL.md:217-225]():

| Gate | Test | Remediation if Failed |
|------|------|----------------------|
| 1. Squint Test | Blur vision—is hierarchy still perceivable? | Strengthen visual distinction |
| 2. Swap Test | Would generic fonts/colors make this indistinguishable from template? | Push aesthetic further |
| 3. Both Themes | Toggle OS light/dark—do both look intentional? | Fix broken theme |
| 4. Content Completeness | Does diagram convey what user asked for? | Add missing information |
| 5. Overflow Check | Resize browser—does content clip or escape containers? | Apply `min-width: 0`, `overflow-wrap`, absolute markers |
| 6. Mermaid Zoom Controls | Does every `.mermaid-wrap` have zoom controls? | Add +/−/reset, Ctrl+scroll, click-drag |
| 7. Clean File Opening | No console errors, broken fonts, or layout shifts? | Debug and fix issues |

These gates enforce both aesthetic quality (gates 1-3) and technical correctness (gates 4-7). For detailed information on quality assurance, see [Quality Check Gates](#8.2).

**Sources:** [SKILL.md:217-225]()

---

## Phase Dependencies and Data Flow

The workflow enforces strict dependencies between phases. Each phase consumes outputs from the previous phase and produces inputs for the next.

**Diagram: Inter-Phase Data Flow**

```mermaid
graph LR
    subgraph "Phase 1: Think"
        T1["Audience Analysis"]
        T2["Diagram Type Selection"]
        T3["Aesthetic Direction"]
        T1 --> T2 --> T3
        T3 --> ThinkOutput["Output:<br/>Design Direction"]
    end
    
    subgraph "Phase 2: Structure"
        S1["Read Template Files"]
        S2["Consult Reference Docs"]
        S3["Select Rendering Approach"]
        ThinkOutput --> S1
        S1 --> S2 --> S3
        S3 --> StructOutput["Output:<br/>Template + Patterns"]
    end
    
    subgraph "Phase 3: Style"
        ST1["Apply Typography"]
        ST2["Define Color System"]
        ST3["Build Surface Depth"]
        ST4["Add Animation"]
        StructOutput --> ST1
        ThinkOutput -.aesthetic.-> ST1
        ST1 --> ST2 --> ST3 --> ST4
        ST4 --> StyleOutput["Output:<br/>Styled HTML Content"]
    end
    
    subgraph "Phase 4: Deliver"
        D1["Generate surf Images<br/>(if available)"]
        D2["Write to ~/.agent/diagrams/"]
        D3["Open in Browser"]
        D4["Notify User"]
        StyleOutput --> D1
        D1 --> D2 --> D3 --> D4
        D4 --> DeliverOutput["Output:<br/>Browser Displaying HTML"]
    end
```

### Phase Outputs Summary

| Phase | Input | Output | Next Phase Uses |
|-------|-------|--------|-----------------|
| Think | User request, conversation context | Design direction (audience, diagram type, aesthetic) | Structure phase reads diagram type to select template; Style phase applies aesthetic |
| Structure | Design direction | Template file content, CSS patterns, library configurations | Style phase implements patterns and initializes libraries |
| Style | Template + patterns + design direction | Styled HTML content with embedded CSS/JS | Deliver phase writes this content to disk |
| Deliver | Styled HTML content | Browser displaying rendered page | N/A (terminal phase) |

### Cross-Phase References

Some phases reference outputs from non-adjacent phases:

- **Style references Think**: The aesthetic direction from Think [SKILL.md:27-36]() directly informs color selection, typography, and depth tier choices in Style [SKILL.md:94-121]()
- **Deliver references Structure**: If Structure determined that surf-cli is available [SKILL.md:71](), Deliver executes image generation [SKILL.md:71-83]()

**Sources:** [SKILL.md:17-130]()

---

## File Path References

The workflow reads and generates specific files at each phase:

### Files Read by Structure Phase

- `./templates/architecture.html` - Text-heavy architecture layouts [SKILL.md:43]()
- `./templates/mermaid-flowchart.html` - Connected diagram layouts [SKILL.md:44]()
- `./templates/data-table.html` - Table-based layouts [SKILL.md:45]()
- `./references/css-patterns.md` - Reusable CSS patterns and animations [SKILL.md:47]()
- `./references/libraries.md` - CDN imports and library configurations [SKILL.md:67]()
- `./references/responsive-nav.md` - Navigation pattern for multi-section pages [SKILL.md:49]()

### Files Written by Deliver Phase

- `~/.agent/diagrams/*.html` - Self-contained HTML output [SKILL.md:124]()

### Temporary Files (surf-cli Integration)

- `/tmp/ve-img.png` - Temporary storage for generated images, deleted after base64 encoding [SKILL.md:74-83]()

**Sources:** [SKILL.md:40-130]()

---

# Page: Aesthetic Directions and Visual Variety

# Aesthetic Directions and Visual Variety

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page documents the system's approach to generating visually diverse outputs through nine aesthetic directions, eleven diagram types, and three distinct template palettes. The visual-explainer system deliberately varies aesthetic choices across generations to prevent visual monotony and ensure each output has a distinct identity.

For information about the four-phase workflow that implements these choices, see [2.1](#2.1). For the technical implementation of individual templates, see [6](#6).

---

## Overview: Preventing Visual Monotony

The system addresses a fundamental problem with AI-generated visualizations: without explicit guidance, models default to a narrow aesthetic range (typically dark themes with blue/purple accents, Inter or Roboto fonts, and generic card layouts). The visual-explainer system combats this through three mechanisms:

1. **Forced aesthetic selection**: The Think phase [SKILL.md:19-38]() requires choosing from nine distinct aesthetic directions before any HTML generation begins
2. **Template diversity**: Three templates with deliberately different color palettes (terracotta/sage, teal/cyan, rose/cranberry) [README.md:96-98]() train the model to recognize aesthetic variety
3. **Font anti-defaults**: Explicit prohibition of Inter, Roboto, Arial, and system-ui as primary fonts [SKILL.md:98]()

**Diagram: Aesthetic Selection in the Think Phase**

```mermaid
graph TD
    ThinkPhase["Think Phase Entry"]
    Questions["Three Questions:<br/>1. Who is looking?<br/>2. What type of diagram?<br/>3. What aesthetic?"]
    
    PickAesthetic["Pick Aesthetic Direction"]
    
    Mono["Monochrome Terminal<br/>green/amber on black"]
    Editorial["Editorial<br/>serif + whitespace"]
    Blueprint["Blueprint<br/>grid lines + precision"]
    Neon["Neon Dashboard<br/>saturated accents"]
    Paper["Paper/Ink<br/>cream + hand-drawn"]
    Sketch["Hand-drawn Sketch<br/>Mermaid handDrawn mode"]
    IDE["IDE-Inspired<br/>Dracula/Nord/Catppuccin"]
    Dense["Data-Dense<br/>small type + tight spacing"]
    Gradient["Gradient Mesh<br/>glassmorphism"]
    
    Commit["Commit to Direction<br/>before writing HTML"]
    StructurePhase["Structure Phase"]
    
    ThinkPhase --> Questions
    Questions --> PickAesthetic
    
    PickAesthetic --> Mono
    PickAesthetic --> Editorial
    PickAesthetic --> Blueprint
    PickAesthetic --> Neon
    PickAesthetic --> Paper
    PickAesthetic --> Sketch
    PickAesthetic --> IDE
    PickAesthetic --> Dense
    PickAesthetic --> Gradient
    
    Mono --> Commit
    Editorial --> Commit
    Blueprint --> Commit
    Neon --> Commit
    Paper --> Commit
    Sketch --> Commit
    IDE --> Commit
    Dense --> Commit
    Gradient --> Commit
    
    Commit --> StructurePhase
```

Sources: [SKILL.md:19-38]()

---

## The Nine Aesthetic Directions

Each aesthetic direction defines a complete visual language: typography choices, color strategy, spacing density, and surface treatment. The system requires selecting one direction per generation and varying choices across sessions.

### 1. Monochrome Terminal

**Identity**: Emulates classic terminal aesthetics with green or amber text on pure black backgrounds. All typography uses monospace fonts.

**When to use**: Developer-focused system internals, CLI tool documentation, log analysis, debugging workflows.

**Key characteristics**:
- `--bg: #000000` (pure black)
- `--text: #00ff00` or `--text: #ffb000` (CRT green/amber)
- `font-family: 'Courier Prime', 'IBM Plex Mono', Consolas, monospace` for all text
- No surface elevation (flat design)
- ASCII-art inspired borders via `border-style: dashed`

**Code mapping**: References `css-patterns.md` depth tiers but uses only flat surfaces.

Sources: [SKILL.md:28]()

### 2. Editorial

**Identity**: Print magazine aesthetic with serif headlines, generous whitespace, and muted color palettes.

**When to use**: Architectural overviews for broad audiences, project recaps, documentation intended for sharing outside the development team.

**Key characteristics**:
- Display serif for headings: `'Fraunces', 'Playfair Display', 'Merriweather'`
- Sans-serif for body: `'Inter', 'Source Sans 3', system-ui` (Inter allowed here as body font, not primary)
- Large heading sizes (48-64px for h1)
- Padding ratios of 2:1 or 3:1 (vertical:horizontal)
- Muted palette: desaturated earth tones, pastels

**Code mapping**: Uses `architecture.html` template [README.md:96]() with terracotta/sage palette as base, then adjusts toward editorial values.

Sources: [SKILL.md:29]()

### 3. Blueprint

**Identity**: Technical drawing aesthetic with precise grid lines, dimensions, and annotation markers.

**When to use**: Infrastructure diagrams, network topology, architectural plans requiring precise spatial relationships.

**Key characteristics**:
- Background grid pattern via CSS: `background-image: linear-gradient(...)` with 20px squares
- Sharp corners (`border-radius: 0`)
- Monospace labels with dimension lines
- Blueprint blue: `--bg: #0a1929`, `--accent: #4fc3f7`
- Annotation markers use absolute positioning

**Code mapping**: References SVG connector patterns from `css-patterns.md` for dimension lines.

Sources: [SKILL.md:30]()

### 4. Neon Dashboard

**Identity**: High-contrast saturated colors on deep dark backgrounds with glowing edge effects.

**When to use**: Real-time dashboards, monitoring systems, data visualizations emphasizing alerts and status.

**Key characteristics**:
- `--bg: #0a0a0f` (near-black)
- Saturated accent colors: `--accent-1: #00ffff`, `--accent-2: #ff00ff`, `--accent-3: #ffff00`
- Glow effects via `box-shadow: 0 0 20px var(--accent)` and `text-shadow`
- High border contrast: `border: 2px solid var(--accent)`
- Sans-serif with tight letter-spacing

**Code mapping**: Uses `data-table.html` [README.md:98]() for dashboard layouts with Chart.js integration.

Sources: [SKILL.md:31]()

### 5. Paper/Ink

**Identity**: Warm cream backgrounds simulating paper texture with hand-drawn border effects.

**When to use**: Informal documentation, brainstorming outputs, sketch-like visualizations, educational content.

**Key characteristics**:
- `--bg: #fef9f3` (warm cream)
- `--text: #2d2d2d` (near-black ink)
- Sketchy borders via `border-style: dashed` or SVG hand-drawn paths
- Serif or handwriting-style fonts: `'Caveat', 'Kalam', 'Indie Flower'`
- Subtle paper texture: `background-image: url(data:image/svg+xml,...)` with noise pattern

**Code mapping**: Compatible with Mermaid `look: 'handDrawn'` mode [SKILL.md:67]().

Sources: [SKILL.md:32]()

### 6. Hand-drawn / Sketch

**Identity**: Whiteboard aesthetic using Mermaid's `handDrawn` mode with wiggly lines and informal feel.

**When to use**: Conceptual diagrams, early-stage architecture discussions, team brainstorming sessions.

**Key characteristics**:
- Mermaid config: `look: 'handDrawn'` [SKILL.md:67]()
- Irregular line weights
- Slightly rotated elements (CSS `transform: rotate(-0.5deg)`)
- Handwriting fonts for labels
- Light background (`--bg: #ffffff` or `--bg: #f5f5f0`)

**Code mapping**: Uses `mermaid-flowchart.html` template [README.md:97]() with `look: 'handDrawn'` initialization in libraries.md configuration.

Sources: [SKILL.md:33]()

### 7. IDE-Inspired

**Identity**: Borrows color schemes from popular code editors (Dracula, Nord, Catppuccin, Solarized, Gruvbox, One Dark).

**When to use**: Developer-facing documentation, code review outputs, diff visualizations, technical architecture diagrams.

**Key characteristics**:
- Direct color mapping from IDE themes
- Example (Dracula): `--bg: #282a36`, `--surface: #44475a`, `--text: #f8f8f2`, `--accent: #bd93f9`
- Monospace fonts for technical content
- Syntax highlighting color logic for code blocks

**Code mapping**: Color values mirror popular IDE theme repositories. References `css-patterns.md` for code block styling.

Sources: [SKILL.md:34]()

### 8. Data-Dense

**Identity**: Maximizes information density with small type, tight spacing, and minimal decorative elements.

**When to use**: Large comparison tables, audit reports, detailed dependency graphs, comprehensive API documentation.

**Key characteristics**:
- Small base font size: `font-size: 13px` or `14px`
- Tight line-height: `line-height: 1.4`
- Reduced padding: `padding: 8px` on cards
- No shadows or depth effects (flat)
- Grid layouts with many columns

**Code mapping**: Uses `data-table.html` template [README.md:98]() with modified spacing variables.

Sources: [SKILL.md:35]()

### 9. Gradient Mesh

**Identity**: Modern SaaS aesthetic with bold gradients, glassmorphism effects, and smooth animations.

**When to use**: Product-facing documentation, marketing materials, dashboard hero sections, landing page visualizations.

**Key characteristics**:
- Multi-stop gradients: `background: linear-gradient(135deg, #667eea 0%, #764ba2 100%)`
- Glassmorphism: `backdrop-filter: blur(10px)`, `background: rgba(255,255,255,0.1)`
- Smooth shadows: `box-shadow: 0 8px 32px rgba(31, 38, 135, 0.37)`
- Sans-serif with variable font weights

**Code mapping**: References animation patterns from `css-patterns.md` for smooth transitions.

Sources: [SKILL.md:36]()

---

## The Eleven Diagram Types

The system categorizes content into eleven diagram types, each with specific rendering approaches and layout requirements. This routing logic lives in the Structure phase [SKILL.md:41-66]().

**Diagram: Content Type Routing to Rendering Approach**

```mermaid
graph TB
    ContentAnalysis["Content Analysis<br/>in Structure Phase"]
    
    ArchTextHeavy["Architecture<br/>(text-heavy)"]
    ArchTopology["Architecture<br/>(topology-focused)"]
    Flowchart["Flowchart/Pipeline"]
    Sequence["Sequence Diagram"]
    DataFlow["Data Flow"]
    ER["ER/Schema Diagram"]
    StateMachine["State Machine"]
    MindMap["Mind Map"]
    DataTable["Data Table"]
    Timeline["Timeline"]
    Dashboard["Dashboard"]
    
    CSSGrid["CSS Grid + Flow Arrows<br/>architecture.html"]
    Mermaid["Mermaid.js<br/>mermaid-flowchart.html"]
    HTMLTable["HTML table<br/>data-table.html"]
    CSSTimeline["CSS Timeline Layout"]
    GridChart["CSS Grid + Chart.js<br/>data-table.html"]
    
    ContentAnalysis --> ArchTextHeavy
    ContentAnalysis --> ArchTopology
    ContentAnalysis --> Flowchart
    ContentAnalysis --> Sequence
    ContentAnalysis --> DataFlow
    ContentAnalysis --> ER
    ContentAnalysis --> StateMachine
    ContentAnalysis --> MindMap
    ContentAnalysis --> DataTable
    ContentAnalysis --> Timeline
    ContentAnalysis --> Dashboard
    
    ArchTextHeavy --> CSSGrid
    ArchTopology --> Mermaid
    Flowchart --> Mermaid
    Sequence --> Mermaid
    DataFlow --> Mermaid
    ER --> Mermaid
    StateMachine --> Mermaid
    MindMap --> Mermaid
    DataTable --> HTMLTable
    Timeline --> CSSTimeline
    Dashboard --> GridChart
```

Sources: [SKILL.md:52-66]()

### Routing Table: Diagram Type → Template File

| Diagram Type | Template File | Why This Approach | Key Features |
|--------------|---------------|-------------------|--------------|
| Architecture (text-heavy) | `templates/architecture.html` | Card content needs CSS control for descriptions, code, tool lists | CSS Grid explicit placement, flow arrows, depth tiers |
| Architecture (topology) | `templates/mermaid-flowchart.html` | Connections need automatic edge routing | Mermaid graph with ELK layout |
| Flowchart/Pipeline | `templates/mermaid-flowchart.html` | Automatic node positioning and edge routing | `graph TD/LR`, `look: 'handDrawn'` option |
| Sequence Diagram | `templates/mermaid-flowchart.html` | Lifelines, messages, activation boxes need layout | `sequenceDiagram` syntax |
| Data Flow | `templates/mermaid-flowchart.html` | Labeled edges for data descriptions | `graph LR/TD` with edge labels |
| ER/Schema | `templates/mermaid-flowchart.html` | Relationship lines between entities | `erDiagram` syntax |
| State Machine | `templates/mermaid-flowchart.html` | State transitions with labeled edges | `stateDiagram-v2` (with label caveats) |
| Mind Map | `templates/mermaid-flowchart.html` | Hierarchical branching needs automatic layout | `mindmap` syntax |
| Data Table | `templates/data-table.html` | Semantic markup, accessibility, copy-paste | HTML `<table>` with sticky headers |
| Timeline | Custom CSS (no fixed template) | Simple linear layout | CSS pseudo-element for central line |
| Dashboard | `templates/data-table.html` | Card grid with embedded charts | CSS Grid + Chart.js integration |

Sources: [SKILL.md:52-66](), [README.md:96-98]()

### Critical Routing Logic: Text-Heavy vs. Topology-Focused

The system uses semantic content analysis to distinguish between two types of architecture diagrams:

**Text-heavy** [SKILL.md:55](): Card content (descriptions, code references, tool lists) is more important than connection topology. Example: A 12-service microarchitecture where each service needs to list its database, cache, message queue, and deployment target.

**Topology-focused** [SKILL.md:56](): The pattern of connections between components is more important than detailed descriptions. Example: A data pipeline showing 20 transformations with simple node labels.

```mermaid
graph LR
    Question["Does each component need<br/>rich textual content?"]
    
    YesRich["Yes:<br/>Descriptions, code, tools,<br/>multi-line content"]
    NoSimple["No:<br/>Simple labels,<br/>connections matter more"]
    
    CSSApproach["templates/architecture.html<br/>CSS Grid layout<br/>Terracotta/sage palette"]
    
    MermaidApproach["templates/mermaid-flowchart.html<br/>Mermaid graph<br/>Teal/cyan palette"]
    
    Question --> YesRich
    Question --> NoSimple
    
    YesRich --> CSSApproach
    NoSimple --> MermaidApproach
```

Sources: [SKILL.md:55-56](), [SKILL.md:136-140]()

---

## Template Selection and Color Palettes

The three templates use deliberately distinct color palettes to train the model toward aesthetic diversity. Each template specializes in different content structures.

**Diagram: Template Architecture and Palette Assignment**

```mermaid
graph TB
    TemplateSystem["Template System"]
    
    ArchTemplate["templates/architecture.html"]
    MermaidTemplate["templates/mermaid-flowchart.html"]
    TableTemplate["templates/data-table.html"]
    
    TerracottaSage["Terracotta/Sage Palette<br/>Warm earthy tones"]
    TealCyan["Teal/Cyan Palette<br/>Cool technical blues"]
    RoseCranberry["Rose/Cranberry Palette<br/>Warm pinks/reds"]
    
    CSSGrid["CSS Grid Cards<br/>Flow Arrows<br/>Depth Tiers"]
    MermaidELK["Mermaid + ELK Layout<br/>handDrawn/classic modes<br/>Zoom Controls"]
    TablesKPIs["HTML Tables<br/>Sticky Headers<br/>KPI Cards<br/>Status Badges"]
    
    TemplateSystem --> ArchTemplate
    TemplateSystem --> MermaidTemplate
    TemplateSystem --> TableTemplate
    
    ArchTemplate --> TerracottaSage
    MermaidTemplate --> TealCyan
    TableTemplate --> RoseCranberry
    
    ArchTemplate --> CSSGrid
    MermaidTemplate --> MermaidELK
    TableTemplate --> TablesKPIs
```

Sources: [README.md:96-98]()

### Palette Specifications

Each palette defines CSS custom properties for background, surface, text, and 3-5 accent colors. These palettes exist as defaults in the template files but are overridden when specific aesthetic directions are chosen.

**templates/architecture.html** - Terracotta/Sage:
- Primary: `--accent-terra: #d4734a` (terracotta)
- Secondary: `--accent-sage: #87a878` (sage green)
- Background: Warm neutrals (`#fafaf8` light, `#1a1a18` dark)
- Use case: Text-heavy architecture with natural, organic feel

**templates/mermaid-flowchart.html** - Teal/Cyan:
- Primary: `--accent-teal: #14b8a6` (teal)
- Secondary: `--accent-cyan: #06b6d4` (cyan)
- Background: Cool neutrals (`#fafbfc` light, `#0f1419` dark)
- Use case: Technical diagrams with precise, clean aesthetic

**templates/data-table.html** - Rose/Cranberry:
- Primary: `--accent-rose: #f43f5e` (rose)
- Secondary: `--accent-cranberry: #be123c` (cranberry)
- Background: Neutral whites (`#ffffff` light, `#18181b` dark)
- Use case: Data presentations with emphasis and urgency

Sources: [README.md:96-98]()

---

## Ensuring Visual Diversity: The Swap Test

The system enforces visual diversity through the "swap test" quality gate [SKILL.md:38]():

> "The swap test: if you replaced your styling with a generic dark theme and nobody would notice the difference, you haven't designed anything."

This test runs during quality checks [SKILL.md:220]() and triggers regeneration if the output fails.

**Diagram: Swap Test Validation Process**

```mermaid
graph TB
    Generated["HTML Generated"]
    
    SwapTest["Swap Test:<br/>Replace fonts + colors<br/>with generic dark theme"]
    
    Question["Is output still<br/>distinguishable<br/>from template?"]
    
    Pass["Pass:<br/>Distinct visual identity"]
    Fail["Fail:<br/>Generic appearance"]
    
    Fix["Remediation:<br/>1. Stronger typography<br/>2. More distinctive palette<br/>3. Push aesthetic further"]
    
    NextGate["Next Quality Gate"]
    
    Generated --> SwapTest
    SwapTest --> Question
    
    Question -->|Yes| Pass
    Question -->|No| Fail
    
    Pass --> NextGate
    Fail --> Fix
    Fix --> Generated
```

Sources: [SKILL.md:220](), [SKILL.md:38]()

### Mechanisms for Ensuring Diversity

Beyond the swap test, the system uses several mechanisms to prevent aesthetic convergence:

1. **Forced variation instruction** [SKILL.md:38](): "If the last diagram was dark and technical, make the next one light and editorial."

2. **Anti-default typography rule** [SKILL.md:98](): "Never use Inter, Roboto, Arial, or system-ui as the primary font."

3. **Template palette separation** [README.md:96-98](): Three distinct default palettes prevent the model from learning a single aesthetic.

4. **Aesthetic direction catalog** [SKILL.md:27-36](): Nine explicit options with concrete implementation guidance.

Sources: [SKILL.md:38](), [SKILL.md:98](), [README.md:96-98]()

---

## Font Strategy and Typography

The system treats typography as a primary design element rather than a technical detail. Font selection happens in the Think phase before any HTML generation.

**Diagram: Font Selection Decision Tree**

```mermaid
graph TD
    Start["Font Selection<br/>in Think Phase"]
    
    Aesthetic["Chosen Aesthetic Direction"]
    
    MonoOnly["Monochrome Terminal<br/>Data-Dense"]
    EditorialPaper["Editorial<br/>Paper/Ink"]
    TechnicalIDE["Blueprint<br/>Neon<br/>IDE-Inspired"]
    ModernSketch["Gradient Mesh<br/>Hand-drawn"]
    
    MonoFont["Monospace Only:<br/>Courier Prime<br/>IBM Plex Mono<br/>JetBrains Mono"]
    
    SerifSans["Display Serif +<br/>Body Sans:<br/>Fraunces + Inter<br/>Playfair + Source Sans"]
    
    TechMono["Tech Sans +<br/>Mono Labels:<br/>Roboto Mono<br/>Fira Code<br/>Space Mono"]
    
    ModernSans["Modern Sans +<br/>Variable Weights:<br/>Inter (allowed here)<br/>DM Sans<br/>Manrope"]
    
    HandwritingSans["Handwriting +<br/>Casual Sans:<br/>Caveat<br/>Kalam<br/>Patrick Hand"]
    
    GoogleFonts["Load via Google Fonts API<br/>in head link"]
    
    Start --> Aesthetic
    
    Aesthetic --> MonoOnly
    Aesthetic --> EditorialPaper
    Aesthetic --> TechnicalIDE
    Aesthetic --> ModernSketch
    
    MonoOnly --> MonoFont
    EditorialPaper --> SerifSans
    EditorialPaper --> HandwritingSans
    TechnicalIDE --> TechMono
    ModernSketch --> ModernSans
    ModernSketch --> HandwritingSans
    
    MonoFont --> GoogleFonts
    SerifSans --> GoogleFonts
    TechMono --> GoogleFonts
    ModernSans --> GoogleFonts
    HandwritingSans --> GoogleFonts
```

Sources: [SKILL.md:98](), [SKILL.md:28-36]()

### Font Pairing Examples from libraries.md

The `references/libraries.md` file contains 13 font pairings organized by aesthetic direction. Each pairing specifies heading font, body font, and mono font for code.

Example pairings:
- **Editorial**: Fraunces (heading) + Inter (body) + IBM Plex Mono (code)
- **Blueprint**: Space Grotesk (heading) + Roboto (body) + Roboto Mono (code)
- **Neon**: Orbitron (heading) + Exo 2 (body) + Share Tech Mono (code)
- **Paper/Ink**: Vollkorn (heading) + Lora (body) + Courier Prime (code)

Each font is loaded via CDN link in the HTML `<head>`:

```html
<link href="https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Inter:wght@400;500&family=IBM+Plex+Mono&display=swap" rel="stylesheet">
```

Sources: [SKILL.md:98](), reference to `references/libraries.md` (not provided in full but mentioned in workflow)

---

## Integration with Quality Gates

Aesthetic variety is enforced through multiple quality gates in the verification system [SKILL.md:217-225]():

1. **Squint Test**: Visual hierarchy must remain perceivable when blurred
2. **Swap Test**: Output must be distinguishable after font/color replacement
3. **Both Themes Test**: Light and dark modes must both look intentional

These gates run sequentially and trigger regeneration if failed. The aesthetic direction choice in the Think phase determines the expected visual characteristics that these tests validate against.

**Diagram: Quality Gates for Aesthetic Validation**

```mermaid
graph LR
    Generated["HTML Generated<br/>with Aesthetic Applied"]
    
    SquintTest["Gate 1: Squint Test<br/>Hierarchy perceivable<br/>when blurred?"]
    
    SwapTest["Gate 2: Swap Test<br/>Distinguishable from<br/>generic template?"]
    
    ThemeTest["Gate 3: Both Themes Test<br/>Light & dark both<br/>look intentional?"]
    
    Pass["Pass to Next Gates<br/>(content, overflow, zoom)"]
    
    FixHierarchy["Fix: Strengthen<br/>visual distinction"]
    
    FixAesthetic["Fix: Push aesthetic<br/>further from template"]
    
    FixTheme["Fix: Repair<br/>broken theme"]
    
    Generated --> SquintTest
    
    SquintTest -->|Pass| SwapTest
    SquintTest -->|Fail| FixHierarchy
    FixHierarchy --> Generated
    
    SwapTest -->|Pass| ThemeTest
    SwapTest -->|Fail| FixAesthetic
    FixAesthetic --> Generated
    
    ThemeTest -->|Pass| Pass
    ThemeTest -->|Fail| FixTheme
    FixTheme --> Generated
```

Sources: [SKILL.md:217-225]()

---

## Code Entity Mapping

The aesthetic system integrates with several code entities:

### Configuration Files

- **SKILL.md** [SKILL.md:1-226](): Defines workflow including Think phase aesthetic selection
- **references/css-patterns.md**: Contains reusable CSS patterns for each aesthetic direction
- **references/libraries.md**: Font pairings and CDN imports for typography
- **references/responsive-nav.md**: Navigation patterns for multi-section pages

### Template Files

- **templates/architecture.html**: CSS Grid implementation with terracotta/sage default palette
- **templates/mermaid-flowchart.html**: Mermaid integration with teal/cyan default palette, includes ELK layout configuration
- **templates/data-table.html**: HTML table layouts with rose/cranberry default palette, Chart.js integration

### CSS Class Patterns

Referenced from `css-patterns.md` (not fully provided but mentioned in SKILL.md):
- `.node` - Base card class
- `.node--hero` - Elevated surface with accent tint
- `.node--recessed` - Recessed surface for secondary content
- `.animation--fadeUp` - Staggered fade-in animation
- `.animation--fadeScale` - Scale + fade for KPIs
- `.animation--drawIn` - SVG line drawing animation
- `.animation--countUp` - Number counting animation

### Mermaid Configuration

- `theme: 'base'` - Required for full themeVariables customization [SKILL.md:67]()
- `look: 'handDrawn'` - Enables sketch aesthetic [SKILL.md:67]()
- `look: 'classic'` - Clean lines [SKILL.md:67]()
- `layout: 'elk'` - ELK layout algorithm for complex graphs [SKILL.md:67]()

Sources: [SKILL.md:67](), [README.md:88-106]()

---

## Summary

The visual-explainer system achieves visual diversity through:

1. **Nine aesthetic directions** with concrete implementation guidance
2. **Eleven diagram types** with semantic routing to appropriate rendering approaches
3. **Three template palettes** that demonstrate distinct visual identities
4. **Font anti-defaults** that prevent convergence to generic typography
5. **The swap test** that validates visual distinctiveness
6. **Quality gates** that enforce aesthetic variety across outputs

This architecture ensures that each generated HTML page has a distinct visual identity appropriate to its content and audience, preventing the monotony common in AI-generated visualizations.

Sources: [SKILL.md:1-226](), [README.md:1-120](), [CHANGELOG.md:1-40]()

---

# Page: Proactive Table Rendering

# Proactive Table Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

Proactive Table Rendering is an automatic detection system that intercepts complex tabular data before it reaches the terminal as ASCII art. When the agent prepares to render a table with 4+ rows or 3+ columns, the system generates an HTML page instead and opens it in the browser. This feature operates without explicit user request.

For the general workflow that governs all diagram generation, see [The Four-Phase Workflow](#2.1). For details on the specific template used for table rendering, see [data-table.html Template](#6.3). For information about the broader template selection system, see [Template System](#6).

**Sources:** [SKILL.md:3](), [SKILL.md:15](), [README.md:54]()

## Detection Threshold

The system activates when tabular data meets either condition:

| Dimension | Threshold | Rationale |
|-----------|-----------|-----------|
| Rows | 4 or more | ASCII tables wrap and break in terminal windows; horizontal alignment fails |
| Columns | 3 or more | Box-drawing characters create visual noise; column width becomes unmanageable |

The agent evaluates these conditions before rendering any structured comparison, audit, matrix, or status report. Detection occurs in the agent's decision-making layer, not as executable code within the repository.

**Sources:** [SKILL.md:15](), [README.md:54]()

## Trigger Patterns by Use Case

### Decision Flow: ASCII vs HTML

```mermaid
flowchart TD
    START["Agent prepares to render<br/>structured data"]
    EVAL{"Table dimensions?"}
    ASCII["Render ASCII table<br/>in terminal"]
    HTML["Generate HTML page<br/>via data-table.html"]
    
    START --> EVAL
    EVAL -->|"< 4 rows AND<br/>< 3 columns"| ASCII
    EVAL -->|"≥ 4 rows OR<br/>≥ 3 columns"| HTML
    
    HTML --> SUMMARY["Output brief text summary<br/>to chat"]
    HTML --> FILE["Write to ~/.agent/diagrams/"]
    HTML --> OPEN["Open in browser<br/>(open/xdg-open)"]
    HTML --> NOTIFY["Notify user of file path"]
```

**Sources:** [SKILL.md:15](), [SKILL.md:124-130]()

### Common Table Types That Trigger HTML Generation

The following structured data patterns automatically route to HTML rendering:

```mermaid
flowchart LR
    subgraph "Comparison Tables"
        COMP1["Requirement audits<br/>(request vs plan)"]
        COMP2["Feature comparisons<br/>(A vs B)"]
        COMP3["Architecture comparisons<br/>(current vs planned)"]
    end
    
    subgraph "Status Tables"
        STAT1["Status reports<br/>(progress tracking)"]
        STAT2["Configuration matrices<br/>(settings across envs)"]
        STAT3["Test result summaries<br/>(pass/fail/skip)"]
    end
    
    subgraph "Reference Tables"
        REF1["Dependency lists<br/>(package inventory)"]
        REF2["Permission tables<br/>(role/resource matrix)"]
        REF3["API endpoint inventories<br/>(routes/methods)"]
    end
    
    COMP1 --> TEMPLATE["data-table.html"]
    COMP2 --> TEMPLATE
    COMP3 --> TEMPLATE
    STAT1 --> TEMPLATE
    STAT2 --> TEMPLATE
    STAT3 --> TEMPLATE
    REF1 --> TEMPLATE
    REF2 --> TEMPLATE
    REF3 --> TEMPLATE
    
    TEMPLATE --> OUTPUT["Self-contained HTML<br/>with Rose/Cranberry palette"]
```

**Sources:** [SKILL.md:164](), [README.md:27]()

## Template Selection and Routing

When proactive table rendering activates, the system routes to `data-table.html` with rose/cranberry color palette. The routing logic follows the content-driven template selection system:

### Template Routing Logic

```mermaid
flowchart TD
    ANALYZE["Agent analyzes content type:<br/>Structured rows/columns detected"]
    ROUTING{"Template selection"}
    
    ANALYZE --> ROUTING
    
    ROUTING -->|"Text-heavy cards<br/>topology secondary"| ARCH["architecture.html<br/>Terracotta/Sage"]
    ROUTING -->|"Connected diagrams<br/>relationships primary"| MERM["mermaid-flowchart.html<br/>Teal/Cyan"]
    ROUTING -->|"Structured data<br/>comparisons/audits"| TABLE["data-table.html<br/>Rose/Cranberry"]
    
    TABLE --> READ["Read reference:<br/>./templates/data-table.html"]
    TABLE --> PATTERNS["Apply patterns from:<br/>./references/css-patterns.md"]
    
    READ --> GENERATE["Generate self-contained HTML"]
    PATTERNS --> GENERATE
```

**Sources:** [SKILL.md:42-46](), [SKILL.md:161-191](), [README.md:96-99]()

## HTML Generation Process

### Four-Phase Workflow for Tables

When the detection threshold triggers, the agent follows the standard four-phase pipeline but with table-specific decisions:

```mermaid
stateDiagram-v2
    [*] --> Think
    
    state Think {
        [*] --> AssessAudience
        AssessAudience --> PickAesthetic: Developer/PM/Team
        PickAesthetic --> SelectTypography: Avoid Inter/Roboto/Arial
        SelectTypography --> [*]
    }
    
    Think --> Structure
    
    state Structure {
        [*] --> ReadTemplate
        ReadTemplate --> ReadDataTableHTML: ./templates/data-table.html
        ReadDataTableHTML --> ReadCSSPatterns: ./references/css-patterns.md
        ReadCSSPatterns --> ConfirmTableLayout: HTML table element<br/>not CSS Grid
        ConfirmTableLayout --> [*]
    }
    
    Structure --> Style
    
    state Style {
        [*] --> ApplyRoseCranberryPalette
        ApplyRoseCranberryPalette --> ConfigureStickyHeaders
        ConfigureStickyHeaders --> SetupRowHover
        SetupRowHover --> AddStatusBadges
        AddStatusBadges --> HandleOverflow: overflow-x auto wrapper
        HandleOverflow --> [*]
    }
    
    Style --> Deliver
    
    state Deliver {
        [*] --> WriteHTML
        WriteHTML --> SaveToAgentDiagrams: ~/.agent/diagrams/<br/>descriptive-name.html
        SaveToAgentDiagrams --> OpenBrowser: open/xdg-open
        OpenBrowser --> OutputTextSummary: Brief summary in chat
        OutputTextSummary --> NotifyFilePath
        NotifyFilePath --> [*]
    }
    
    Deliver --> [*]
```

**Sources:** [SKILL.md:17-131](), [SKILL.md:161-191]()

## User Experience Flow

### Interaction Pattern

The user experience differs from explicit diagram requests:

| Aspect | User-Requested Diagram | Proactive Table Rendering |
|--------|------------------------|---------------------------|
| Trigger | User asks for visualization | Agent detects complex table |
| User Awareness | Expects HTML output | May expect terminal output |
| Chat Output | File path notification only | Brief text summary + file path |
| File Opening | Automatic (open/xdg-open) | Automatic (open/xdg-open) |
| Fallback | None (user explicitly requested) | None (threshold prevents ASCII rendering) |

### Output Structure

```mermaid
flowchart LR
    DETECT["Proactive detection:<br/>4+ rows or 3+ columns"]
    
    DETECT --> CHAT["Terminal Output:<br/>'Generated comparison table<br/>showing 12 requirements vs plan'"]
    DETECT --> HTML["HTML File:<br/>~/.agent/diagrams/<br/>requirement-comparison.html"]
    DETECT --> BROWSER["Browser automatically opens<br/>with full styled table"]
    
    CHAT --> PATH["File path notification:<br/>'View at ~/.agent/diagrams/...'"]
```

**Sources:** [SKILL.md:15](), [SKILL.md:124-130]()

## HTML Table Structure Requirements

The system uses semantic `<table>` elements rather than CSS Grid or flexbox. This ensures accessibility, native copy-paste behavior, and proper column alignment.

### Mandatory Table Patterns

From `data-table.html` template, the following patterns are required:

```mermaid
flowchart TD
    TABLE["&lt;table&gt; element<br/>(not CSS Grid)"]
    
    TABLE --> THEAD["&lt;thead&gt; with sticky positioning<br/>position: sticky; top: 0"]
    TABLE --> TBODY["&lt;tbody&gt; with alternating rows<br/>tr:nth-child(even)"]
    TABLE --> COLGROUP["&lt;colgroup&gt; for column widths<br/>(optional but recommended)"]
    
    THEAD --> HEADERS["Header cells with<br/>text-align and padding"]
    TBODY --> ROWS["Data rows with<br/>hover highlighting"]
    
    ROWS --> CELLS["Cell content patterns"]
    CELLS --> CODE["&lt;code&gt; for technical refs"]
    CELLS --> SMALL["&lt;small&gt; for secondary detail"]
    CELLS --> BADGE["&lt;span&gt; badges for status"]
    
    TABLE --> WRAPPER["Responsive wrapper:<br/>&lt;div&gt; with overflow-x: auto"]
```

**Sources:** [SKILL.md:161-191]()

### Status Indicator Patterns

Status indicators use styled `<span>` elements, never emoji:

| Status Type | Implementation | CSS Pattern |
|-------------|----------------|-------------|
| Match/Pass/Yes | Green badge | `background: var(--success-bg); color: var(--success);` |
| Gap/Fail/No | Red badge | `background: var(--error-bg); color: var(--error);` |
| Partial/Warning | Amber badge | `background: var(--warning-bg); color: var(--warning);` |
| Neutral/Info | Dim badge | `color: var(--text-dim);` |

Example markup:
```html
<span class="badge badge--success">Match</span>
<span class="badge badge--error">Gap</span>
<span class="badge badge--warning">Partial</span>
```

**Sources:** [SKILL.md:174-178]()

## Layout Features from data-table.html

### Sticky Headers Pattern

Tables longer than viewport height require sticky headers. The pattern from `data-table.html`:

```html
<thead>
  <tr>
    <th>Column 1</th>
    <th>Column 2</th>
  </tr>
</thead>
```

Corresponding CSS:
```css
thead {
  position: sticky;
  top: 0;
  background: var(--surface);
  z-index: 10;
}
```

**Sources:** [SKILL.md:167-168]()

### Responsive Wrapper for Wide Tables

Tables wider than viewport need horizontal scroll without breaking page layout:

```html
<div class="table-wrapper">
  <table>
    <!-- table content -->
  </table>
</div>
```

CSS pattern:
```css
.table-wrapper {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch; /* smooth iOS scroll */
}
```

**Sources:** [SKILL.md:170]()

### Row Styling Patterns

```mermaid
flowchart TD
    ROW["Table row &lt;tr&gt;"]
    
    ROW --> ZEBRA["Zebra striping:<br/>tr:nth-child(even)"]
    ROW --> HOVER["Hover highlight:<br/>tr:hover"]
    
    ZEBRA --> COLOR1["background: var(--bg)<br/>(2-3% lightness shift)"]
    HOVER --> COLOR2["background: var(--accent-dim)<br/>(subtle highlight)"]
    
    ROW --> ALIGN["Column alignment"]
    ALIGN --> LEFT["Text columns:<br/>text-align: left"]
    ALIGN --> RIGHT["Numeric columns:<br/>text-align: right<br/>font-variant-numeric: tabular-nums"]
    ALIGN --> CENTER["Status badges:<br/>text-align: center"]
```

**Sources:** [SKILL.md:168-169](), [SKILL.md:184]()

## Cell Content Patterns

### Text Wrapping and Overflow

Long text in cells must wrap naturally without truncation:

```css
td {
  overflow-wrap: break-word;
  word-wrap: break-word;
  hyphens: auto;
}
```

For tables with `<code>` elements inline, avoid `display: flex` on table cells, as it creates overflow issues. Use default `display: table-cell`.

**Sources:** [SKILL.md:181](), [SKILL.md:223]()

### Technical References Within Cells

```html
<td>
  Function <code>processData()</code> in <code>src/parser.ts</code>
</td>
```

Secondary detail text:
```html
<td>
  Authentication middleware
  <small>Validates JWT tokens</small>
</td>
```

**Sources:** [SKILL.md:182-183]()

## Integration with Quality Checks

Proactively generated tables must pass all quality gates defined in the verification system:

```mermaid
flowchart TD
    TABLE["Generated HTML table"]
    
    TABLE --> Q1["Squint test:<br/>Visual hierarchy clear<br/>when blurred?"]
    TABLE --> Q2["Swap test:<br/>Still distinguishable<br/>from template?"]
    TABLE --> Q3["Both themes test:<br/>Light & dark both<br/>intentional?"]
    TABLE --> Q4["Content complete:<br/>Addresses user need?"]
    TABLE --> Q5["Overflow check:<br/>No clipping or<br/>horizontal escape?"]
    TABLE --> Q6["N/A for tables:<br/>No Mermaid zoom<br/>controls needed"]
    TABLE --> Q7["Clean file:<br/>No console errors<br/>or layout shifts?"]
    
    Q1 --> PASS1{Pass?}
    Q2 --> PASS2{Pass?}
    Q3 --> PASS3{Pass?}
    Q4 --> PASS4{Pass?}
    Q5 --> PASS5{Pass?}
    Q7 --> PASS7{Pass?}
    
    PASS1 -->|Yes| PASS2
    PASS2 -->|Yes| PASS3
    PASS3 -->|Yes| PASS4
    PASS4 -->|Yes| PASS5
    PASS5 -->|Yes| PASS7
    PASS7 -->|Yes| DELIVER["Deliver to user"]
    
    PASS1 -->|No| FIX["Fix and re-check"]
    PASS2 -->|No| FIX
    PASS3 -->|No| FIX
    PASS4 -->|No| FIX
    PASS5 -->|No| FIX
    PASS7 -->|No| FIX
    
    FIX --> Q1
```

Tables specifically require overflow protection: every table must be wrapped in a container with `overflow-x: auto`, and cells must use `overflow-wrap: break-word` to prevent content from escaping.

**Sources:** [SKILL.md:216-226](), [SKILL.md:223]()

## File Naming Convention

Proactively generated tables use descriptive filenames based on content:

| Table Type | Example Filename |
|------------|------------------|
| Requirement comparison | `requirement-comparison.html` |
| Feature matrix | `feature-matrix.html` |
| Status report | `status-report-2024-01.html` |
| Configuration audit | `config-audit-staging-prod.html` |
| Test results | `test-results-summary.html` |
| API inventory | `api-endpoint-inventory.html` |

All files write to `~/.agent/diagrams/` directory, which persists across sessions.

**Sources:** [SKILL.md:124](), [README.md:54]()

## Relationship to Slash Commands

Proactive table rendering operates independently of explicit prompt templates but shares the same template system:

```mermaid
flowchart TD
    subgraph "Explicit Commands"
        SLASH["/diff-review<br/>/plan-review<br/>/project-recap<br/>/fact-check"]
    end
    
    subgraph "Proactive Detection"
        DETECT["Agent prepares<br/>complex table output"]
    end
    
    SLASH --> WORKFLOW["Four-phase workflow"]
    DETECT --> WORKFLOW
    
    WORKFLOW --> TEMPLATE["Template selection:<br/>data-table.html<br/>for structured data"]
    
    TEMPLATE --> HTML["Self-contained HTML<br/>~/.agent/diagrams/"]
```

The `/diff-review`, `/plan-review`, and `/fact-check` commands often generate tables as part of their multi-section output, but those tables are explicitly requested. Proactive rendering activates when the agent would otherwise render an ASCII table in the terminal.

**Sources:** [SKILL.md:15](), [README.md:56-65]()

---

# Page: Installation and Integration

# Installation and Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This document covers the installation procedure for the visual-explainer skill on Pi, Claude Code, and other AI agents. It explains directory structures, prompt template setup, verification steps, and optional component integration. For information about the skill's workflow and usage patterns, see [Core Concepts](#2). For details about the prompt templates themselves, see [Slash Commands](#4).

## Prerequisites

The visual-explainer skill requires:

- **Git**: For cloning the repository
- **A compatible AI agent**: Pi (Poe's agent), Claude Code, or any agent supporting the [Agent Skills specification](https://agentskills.io/specification)
- **A web browser**: For viewing generated HTML output
- **macOS or Linux**: For browser auto-opening via `open` or `xdg-open` commands

The skill has no build dependencies, package managers, or runtime requirements beyond a browser. All external libraries (Mermaid.js, Chart.js, anime.js, Google Fonts) are loaded via CDN in the generated HTML files.

**Optional components:**
- **[surf-cli](https://github.com/nicobailon/surf-cli)**: Enables AI-generated illustrations via Gemini Nano Banana Pro, embedded as base64 in HTML pages. The skill detects `surf` availability automatically and degrades gracefully if not present.

**Sources:** [README.md:29-50](), [SKILL.md:5-5](), [SKILL.md:71-90]()

## Installation Paths by Agent Platform

```mermaid
graph TD
    subgraph "Pi Agent Installation"
        PiPath["~/.pi/agent/skills/visual-explainer/"]
        PiPrompts["~/.pi/agent/prompts/"]
        PiRestart["Restart Pi agent"]
    end
    
    subgraph "Claude Code Installation"
        ClaudePath["~/.claude/skills/visual-explainer/"]
        ClaudePrompts["~/.claude/prompts/"]
        ClaudeRestart["Restart Claude Code"]
    end
    
    subgraph "Generic Agent Installation"
        GenericPath["Point agent at directory<br/>containing SKILL.md"]
        GenericAlt["Or paste SKILL.md contents<br/>into system prompt"]
    end
    
    subgraph "Repository Contents"
        SkillMD["SKILL.md<br/>(workflow definition)"]
        PromptsDir["prompts/<br/>(5 slash command templates)"]
        RefsDir["references/<br/>(css-patterns.md, libraries.md, responsive-nav.md)"]
        TemplatesDir["templates/<br/>(3 HTML templates)"]
    end
    
    Clone["git clone<br/>https://github.com/nicobailon/visual-explainer.git"]
    
    Clone --> PiPath
    Clone --> ClaudePath
    Clone --> GenericPath
    
    SkillMD --> PiPath
    PromptsDir --> PiPrompts
    RefsDir --> PiPath
    TemplatesDir --> PiPath
    
    SkillMD --> ClaudePath
    PromptsDir --> ClaudePrompts
    RefsDir --> ClaudePath
    TemplatesDir --> ClaudePath
    
    SkillMD --> GenericPath
    SkillMD --> GenericAlt
    
    PiPath --> PiRestart
    ClaudePath --> ClaudeRestart
```

**Installation Path Mapping**

The visual-explainer skill follows the Agent Skills specification directory convention. Each agent platform has a designated skills directory where agents discover and load skills automatically:

| Agent Platform | Skills Directory | Requires Restart | Notes |
|----------------|------------------|------------------|-------|
| **Pi** | `~/.pi/agent/skills/` | Yes | Agent scans this directory on startup |
| **Claude Code** | `~/.claude/skills/` | Yes | Agent loads skills from this path |
| **Generic Agents** | Platform-specific | Varies | Point agent at `SKILL.md` or paste contents into system prompt |

The skill directory name (`visual-explainer`) becomes the skill identifier that agents use for loading and referencing.

**Sources:** [README.md:31-42](), [SKILL.md:1-2]()

## Installation for Pi Agents

### Step 1: Clone the Repository

```bash
git clone https://github.com/nicobailon/visual-explainer.git ~/.pi/agent/skills/visual-explainer
```

This clones the repository directly into Pi's skills directory. The agent will detect the skill by reading [SKILL.md:1-9]() on next startup.

### Step 2: Copy Prompt Templates

```bash
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md ~/.pi/agent/prompts/
```

This copies five prompt template files to Pi's prompts directory, enabling slash command invocation:

- `generate-web-diagram.md` → `/generate-web-diagram` command
- `diff-review.md` → `/diff-review` command  
- `plan-review.md` → `/plan-review` command
- `project-recap.md` → `/project-recap` command
- `fact-check.md` → `/fact-check` command

### Step 3: Restart Pi Agent

Pi requires a full restart to detect new skills and prompt templates. After restart, the agent will load [SKILL.md:1-226]() into its context and make the prompt templates available as slash commands.

**Sources:** [README.md:34-48]()

## Installation for Claude Code Agents

### Step 1: Clone the Repository

```bash
git clone https://github.com/nicobailon/visual-explainer.git ~/.claude/skills/visual-explainer
```

### Step 2: Copy Prompt Templates

```bash
cp ~/.claude/skills/visual-explainer/prompts/*.md ~/.claude/prompts/
```

### Step 3: Restart Claude Code

Restart the agent to load the skill definition and register the prompt templates.

**Sources:** [README.md:37-39]()

## Installation for Generic Agents

For agents supporting the Agent Skills specification but not following Pi/Claude conventions:

### Option 1: Point at Directory

Configure your agent to load skills from a directory containing the cloned repository:

```bash
git clone https://github.com/nicobailon/visual-explainer.git /path/to/your/skills/visual-explainer
```

Then configure your agent to scan `/path/to/your/skills/` for `SKILL.md` files.

### Option 2: Inline System Prompt

For agents without skill directory support, paste the entire contents of [SKILL.md:1-226]() into the agent's system prompt or context. This gives the agent access to the workflow definition but loses the ability to dynamically read reference files and templates.

**Limitations of inline approach:**
- Agent cannot read [references/css-patterns.md](), [references/libraries.md](), [references/responsive-nav.md]() at generation time
- Agent cannot read template files [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()
- Updates to reference materials require manual system prompt updates

**Sources:** [README.md:40-42]()

## Repository Structure After Installation

```mermaid
graph TB
    subgraph "Skill Directory<br/>~/.pi/agent/skills/visual-explainer/"
        SkillFile["SKILL.md<br/>(workflow + design principles)"]
        
        subgraph "references/"
            CSSPatterns["css-patterns.md<br/>(layouts, animations, depth tiers)"]
            Libraries["libraries.md<br/>(Mermaid/Chart.js/anime.js config)"]
            ResponsiveNav["responsive-nav.md<br/>(sticky sidebar TOC)"]
        end
        
        subgraph "templates/"
            ArchTemplate["architecture.html<br/>(CSS Grid cards, terracotta/sage)"]
            MermTemplate["mermaid-flowchart.html<br/>(Mermaid + ELK, teal/cyan)"]
            TableTemplate["data-table.html<br/>(tables + KPIs, rose/cranberry)"]
        end
        
        subgraph "prompts/"
            GenPrompt["generate-web-diagram.md"]
            DiffPrompt["diff-review.md"]
            PlanPrompt["plan-review.md"]
            RecapPrompt["project-recap.md"]
            FactPrompt["fact-check.md"]
        end
        
        OtherFiles["README.md<br/>LICENSE<br/>banner.png"]
    end
    
    subgraph "Agent Prompts Directory<br/>~/.pi/agent/prompts/"
        InstalledPrompts["generate-web-diagram.md<br/>diff-review.md<br/>plan-review.md<br/>project-recap.md<br/>fact-check.md"]
    end
    
    subgraph "Output Directory<br/>~/.agent/diagrams/"
        OutputHTML["Generated .html files<br/>(created on first use)"]
    end
    
    SkillFile -.reads.-> CSSPatterns
    SkillFile -.reads.-> Libraries
    SkillFile -.reads.-> ResponsiveNav
    SkillFile -.reads.-> ArchTemplate
    SkillFile -.reads.-> MermTemplate
    SkillFile -.reads.-> TableTemplate
    
    GenPrompt -.copied to.-> InstalledPrompts
    DiffPrompt -.copied to.-> InstalledPrompts
    PlanPrompt -.copied to.-> InstalledPrompts
    RecapPrompt -.copied to.-> InstalledPrompts
    FactPrompt -.copied to.-> InstalledPrompts
    
    SkillFile -.writes to.-> OutputHTML
```

**Directory Purpose Table**

| Directory | Purpose | Read By | Modified By |
|-----------|---------|---------|-------------|
| `~/.pi/agent/skills/visual-explainer/` | Skill source files | Agent on startup | User (git pull for updates) |
| `~/.pi/agent/skills/visual-explainer/references/` | CSS/library patterns | Agent during generation | User (customization) |
| `~/.pi/agent/skills/visual-explainer/templates/` | HTML template examples | Agent during generation | User (customization) |
| `~/.pi/agent/skills/visual-explainer/prompts/` | Prompt template sources | User (for copying) | User (git pull for updates) |
| `~/.pi/agent/prompts/` | Active prompt templates | Agent (slash commands) | User (copy from prompts/) |
| `~/.agent/diagrams/` | Generated HTML output | User's browser | Agent (writes new files) |

The agent reads [SKILL.md:42-46]() to understand which reference files to consult before generation. Each prompt template invokes the workflow defined in [SKILL.md:17-131](), which then reads the appropriate reference and template files.

**Sources:** [README.md:86-101](), [SKILL.md:42-49]()

## Skill Discovery and Loading Mechanism

```mermaid
sequenceDiagram
    participant User
    participant Agent["AI Agent"]
    participant SkillDir["~/.pi/agent/skills/"]
    participant SkillMD["visual-explainer/SKILL.md"]
    participant RefFiles["references/*.md"]
    participant Templates["templates/*.html"]
    
    User->>Agent: "Start agent"
    Agent->>SkillDir: "Scan for skills"
    SkillDir-->>Agent: "Found: visual-explainer/"
    Agent->>SkillMD: "Read metadata (lines 1-9)"
    SkillMD-->>Agent: "name: visual-explainer<br/>description: Generate HTML diagrams..."
    Agent->>SkillMD: "Load workflow (lines 11-226)"
    SkillMD-->>Agent: "Workflow loaded into context"
    
    Note over Agent: Agent ready with skill loaded
    
    User->>Agent: "/diff-review or keyword trigger"
    Agent->>SkillMD: "Execute workflow: Think phase"
    Agent->>RefFiles: "Read css-patterns.md"
    RefFiles-->>Agent: "CSS patterns loaded"
    Agent->>RefFiles: "Read libraries.md"
    RefFiles-->>Agent: "Library configs loaded"
    Agent->>Templates: "Read mermaid-flowchart.html"
    Templates-->>Agent: "Template structure loaded"
    Agent->>Agent: "Structure → Style → Deliver phases"
    Agent->>User: "HTML generated → ~/.agent/diagrams/"
```

**Loading Phases**

The skill loading follows a two-phase process:

**Phase 1: Startup Discovery**
1. Agent scans `~/.pi/agent/skills/` for directories containing `SKILL.md`
2. Agent reads YAML frontmatter from [SKILL.md:1-9]() to extract metadata:
   - `name: visual-explainer` (skill identifier)
   - `description: ...` (activation conditions: keywords like "diagram", "architecture", "flowchart")
   - `compatibility: ...` (browser requirement)
3. Agent loads workflow definition from [SKILL.md:11-226]() into context
4. Skill is now available for keyword-triggered activation

**Phase 2: Execution-Time Reading**
1. User invokes via slash command or keyword trigger
2. Agent executes [SKILL.md:19-38]() (Think phase) to choose aesthetic direction
3. Agent reads [SKILL.md:42-46]() to determine which reference files to consult
4. Agent reads specific files:
   - [references/css-patterns.md]() for layout patterns
   - [references/libraries.md]() for CDN imports and theming
   - [references/responsive-nav.md]() if page has 4+ sections
   - One of [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()
5. Agent applies [SKILL.md:95-121]() (Style phase) and [SKILL.md:123-131]() (Deliver phase)

This two-phase approach allows the skill to dynamically incorporate updates to reference files and templates without requiring agent restart.

**Sources:** [SKILL.md:1-9](), [SKILL.md:17-131](), [README.md:86-101]()

## Verification of Installation

### Verify Skill Loading

After restarting your agent, confirm the skill loaded successfully:

**Method 1: Check for keyword awareness**
```
You: "Can you generate diagrams?"
Agent: "Yes, I can generate HTML diagrams using the visual-explainer skill..."
```

**Method 2: Check for slash command availability**
```
You: "/diff-review"
Agent: [Executes diff-review workflow]
```

If the agent doesn't recognize the skill, verify:
1. `SKILL.md` exists at `~/.pi/agent/skills/visual-explainer/SKILL.md`
2. File has valid YAML frontmatter in [SKILL.md:1-9]()
3. Agent was restarted after cloning

### Verify Prompt Templates

Confirm slash commands are registered:

```bash
ls ~/.pi/agent/prompts/generate-web-diagram.md
ls ~/.pi/agent/prompts/diff-review.md
ls ~/.pi/agent/prompts/plan-review.md
ls ~/.pi/agent/prompts/project-recap.md
ls ~/.pi/agent/prompts/fact-check.md
```

All five files should exist. If missing, re-run the copy command from installation step 2.

### Test Generation

Generate a simple diagram to verify the complete workflow:

```
You: "Generate a diagram showing a simple HTTP request/response flow"
Agent: [Generates HTML file and opens browser]
```

Expected outcome:
1. Agent generates HTML file at `~/.agent/diagrams/http-flow.html` (or similar name)
2. Browser opens automatically (via [SKILL.md:126-128]())
3. HTML page displays with proper styling, fonts, and theme switching

If the browser doesn't open:
- **macOS**: Verify `open` command exists: `which open`
- **Linux**: Verify `xdg-open` command exists: `which xdg-open`

If fonts don't load, check browser console for CDN connectivity issues (Google Fonts requires internet connection on first load).

**Sources:** [README.md:52-54](), [SKILL.md:123-131]()

## Output Directory Structure

```mermaid
graph LR
    subgraph "User Home Directory"
        AgentDir["~/.agent/"]
        
        subgraph "diagrams/"
            GeneratedFiles["modem-architecture.html<br/>pipeline-flow.html<br/>schema-overview.html<br/>diff-review-2024-01-15.html<br/>..."]
        end
        
        AgentDir --> diagrams
    end
    
    subgraph "Generated HTML Characteristics"
        SelfContained["Self-contained<br/>(no external assets except CDN)"]
        Themes["Light/dark theme support<br/>via prefers-color-scheme"]
        Interactive["Interactive Mermaid diagrams<br/>with zoom controls"]
        Fonts["Google Fonts embedded<br/>via link tags"]
        Optional["Optional base64 images<br/>from surf-cli"]
    end
    
    GeneratedFiles --> SelfContained
    GeneratedFiles --> Themes
    GeneratedFiles --> Interactive
    GeneratedFiles --> Fonts
    GeneratedFiles --> Optional
```

The output directory `~/.agent/diagrams/` is created automatically on first use by the agent. Files in this directory persist across sessions and accumulate over time. The workflow at [SKILL.md:123-124]() specifies this location and naming convention.

**File Naming Convention:**
- Descriptive names based on content: `modem-architecture.html`, `pipeline-flow.html`
- Diff reviews may include date stamps: `diff-review-2024-01-15.html`
- No spaces in filenames (hyphens instead)
- Always `.html` extension

**File Characteristics:**
- **Self-contained**: All CSS and fonts embedded or loaded via CDN (no local dependencies)
- **Portable**: Can be moved, emailed, or hosted without additional files
- **Version-control friendly**: Plain HTML text files (though large due to embedded styling)

Users can customize the output directory by editing [SKILL.md:123-124]() to use a different path.

**Sources:** [SKILL.md:123-131](), [README.md:54-54]()

## Optional: surf-cli Integration

The visual-explainer skill optionally integrates with [surf-cli](https://github.com/nicobailon/surf-cli) for AI-generated illustrations. This component is entirely optional—the skill works without it and degrades gracefully if not present.

### Installation of surf-cli

Follow the [surf-cli installation instructions](https://github.com/nicobailon/surf-cli) to install the tool. The visual-explainer skill detects availability by running:

```bash
which surf
```

If `surf` is in the PATH, the agent will optionally generate images during the [SKILL.md:123-131]() (Deliver phase).

### How surf-cli is Used

When surf-cli is available, the workflow at [SKILL.md:71-84]() describes the image generation process:

1. Agent generates descriptive prompt matching page aesthetic
2. Agent runs: `surf gemini "prompt" --generate-image /tmp/ve-img.png --aspect-ratio 16:9`
3. Agent base64-encodes the image: `base64 -i /tmp/ve-img.png` (macOS) or `base64 -w 0 /tmp/ve-img.png` (Linux)
4. Agent embeds as data URI: `<img src="data:image/png;base64,..." alt="...">`
5. Agent deletes temporary file: `rm /tmp/ve-img.png`

**Use Cases for AI Images:**
- Hero banners establishing visual tone at top of page
- Conceptual illustrations for abstract systems (physical infrastructure, user journeys)
- Educational diagrams benefiting from photorealistic or artistic rendering
- Decorative accents reinforcing the aesthetic direction

**When images are skipped:**
- surf-cli not installed (graceful degradation)
- Content better suited to Mermaid or CSS (flowcharts, tables, schemas)
- Data-heavy pages where images would distract
- Pages generated with "terminal" or "data-dense" aesthetics

The integration is documented at [SKILL.md:71-93]().

**Sources:** [README.md:50-50](), [SKILL.md:71-93]()

## Configuration and Customization

The visual-explainer skill is designed for direct file editing rather than configuration files. All customization happens by editing the skill source files in place.

### Customizing Output Directory

Edit [SKILL.md:123-124]() to change the output path:

```markdown
**Output location:** Write to `~/custom/path/diagrams/`. Use a descriptive filename...
```

After editing, the agent will use the new path on next invocation (no restart required for changes to `SKILL.md` during execution).

### Customizing Browser Command

Edit [SKILL.md:126-128]() to change browser opening behavior:

```markdown
**Open in browser:**
- macOS: `open ~/.agent/diagrams/filename.html`
- Linux: `firefox ~/.agent/diagrams/filename.html`  # Use specific browser
```

### Adding Custom CSS Patterns

Add new layout patterns to [references/css-patterns.md](). The agent reads this file before each generation per [SKILL.md:47-47](), so new patterns become available immediately.

### Adding Custom Diagram Types

Edit [SKILL.md:132-191]() to add new diagram type guidance. For example, to add "API documentation" as a diagram type:

```markdown
### API Documentation
Use data-table.html template with three-column layout: endpoint, method, description.
Status badges for each endpoint (operational, deprecated, planned).
```

### Modifying Templates

The three template files ([templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()) serve as reference examples. Editing these files changes what the agent sees when it reads them per [SKILL.md:43-46](). The agent doesn't copy templates verbatim—it adapts patterns from them.

**Sources:** [SKILL.md:123-128](), [SKILL.md:42-49](), [README.md:104-105]()

## Updating the Skill

To update the visual-explainer skill to a newer version:

```bash
cd ~/.pi/agent/skills/visual-explainer
git pull origin main
```

If prompt templates have changed, re-copy them:

```bash
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md ~/.pi/agent/prompts/
```

Then restart the agent to reload the updated [SKILL.md](). Changes to reference files ([references/]()) and templates ([templates/]()) take effect immediately without restart since the agent reads them dynamically during generation.

**Sources:** [README.md:104-105]()

## Platform-Specific Notes

### macOS Specifics

- Browser opening uses `open` command ([SKILL.md:126]())
- Base64 encoding uses `base64 -i <file>` syntax ([SKILL.md:77]())
- No additional dependencies required

### Linux Specifics  

- Browser opening uses `xdg-open` command ([SKILL.md:128]())
- Base64 encoding uses `base64 -w 0 <file>` syntax (no line wrapping) ([SKILL.md:79]())
- May need to install `xdg-utils` package if `xdg-open` is missing

### Windows Considerations

The skill is not explicitly designed for Windows. Potential issues:

- No browser opening command specified in [SKILL.md:126-128]() (would need `start` command)
- Path conventions use forward slashes (`~/.agent/diagrams/`)
- Base64 command syntax differs

Windows users can adapt the skill by editing [SKILL.md]() to use Windows-compatible commands, or use WSL (Windows Subsystem for Linux) for full compatibility.

**Sources:** [SKILL.md:126-128](), [SKILL.md:77-79]()

## Troubleshooting Installation

### Skill Not Detected by Agent

**Symptom:** Agent doesn't respond to diagram keywords or `/diff-review` commands

**Checks:**
1. Verify `SKILL.md` exists: `ls ~/.pi/agent/skills/visual-explainer/SKILL.md`
2. Verify YAML frontmatter is valid (lines 1-9 must be between `---` markers)
3. Restart agent after installation
4. Check agent's skill directory path matches platform convention

### Slash Commands Not Available

**Symptom:** `/diff-review` shows "unknown command"

**Checks:**
1. Verify prompt templates copied: `ls ~/.pi/agent/prompts/*.md`
2. Check template files have `.md` extension
3. Restart agent after copying templates
4. Check agent's prompts directory path

### HTML File Opens But Looks Broken

**Symptom:** Page opens but fonts don't load, or styling is missing

**Checks:**
1. Check browser console for CDN errors (Google Fonts requires internet)
2. Verify generated HTML has `<style>` block with CSS custom properties
3. Check if browser has "prefers-color-scheme" support (required for theme switching)
4. Try a different browser (Chrome, Firefox, Safari all supported)

### surf-cli Images Not Generated

**Symptom:** Pages generate without images even though surf-cli is installed

**This is normal behavior.** The skill only generates images when:
- surf-cli is available (`which surf` succeeds)
- Content benefits from illustration (hero banners, conceptual diagrams)
- Aesthetic direction supports images (not "terminal" or "data-dense")

Verify surf-cli is in PATH: `which surf` should return a path. If not, reinstall surf-cli or add it to PATH.

**Sources:** [README.md:29-50](), [SKILL.md:71-93]()

---

# Page: Slash Commands

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/diff-review.md](prompts/diff-review.md)
- [prompts/fact-check.md](prompts/fact-check.md)
- [prompts/generate-web-diagram.md](prompts/generate-web-diagram.md)
- [prompts/plan-review.md](prompts/plan-review.md)
- [prompts/project-recap.md](prompts/project-recap.md)

</details>



This page provides an overview of the five prompt templates that serve as specialized entrypoints to the visual-explainer skill. Each slash command is a pre-configured workflow designed for a specific use case, from general-purpose diagram generation to sophisticated verification and review tasks.

For detailed documentation of each individual command including options, output structure, and examples, see the child pages: [/generate-web-diagram](#4.1), [/diff-review](#4.2), [/plan-review](#4.3), [/project-recap](#4.4), and [/fact-check](#4.5).

For information about the core workflow that all commands execute, see [The Four-Phase Workflow](#2.1).

## What Are Slash Commands

Slash commands are markdown files stored in the agent's prompt directory that provide pre-configured invocation patterns for the visual-explainer skill. When a user types `/command-name` in their agent conversation, the agent loads the corresponding `.md` file from `~/.pi/agent/prompts/` (Pi) or `~/.claude/prompts/` (Claude Code) and executes the instructions within.

Each command file in [prompts/]() defines:
- A description for agent command completion
- Instructions for loading the visual-explainer skill
- Specific data gathering steps
- Verification requirements
- Output structure specifications
- Arguments via `$1`, `$2`, or `$@` placeholders

The commands act as **specialized wrappers** around the core [SKILL.md]() workflow, configuring it for different contexts (git diffs, plan reviews, project recaps, verification) while maintaining consistent aesthetic and quality standards.

Sources: [README.md:44-64](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-4]()

## Command Inventory

The visual-explainer skill provides five prompt templates, each optimized for a distinct use case:

| Command | File | Primary Use Case | Data Source | Output Type |
|---------|------|------------------|-------------|-------------|
| `/generate-web-diagram` | [prompts/generate-web-diagram.md]() | General-purpose visualization | User-provided topic | Single diagram (any template) |
| `/diff-review` | [prompts/diff-review.md]() | Git change analysis | Git commands, code files | 10-section HTML review |
| `/plan-review` | [prompts/plan-review.md]() | Implementation plan validation | Plan file + codebase | 9-section HTML review |
| `/project-recap` | [prompts/project-recap.md]() | Context switching aid | Git history + project files | 8-section HTML recap |
| `/fact-check` | [prompts/fact-check.md]() | Document verification | Existing document + code | Corrected document + summary |

The commands form a **spectrum of complexity**: `/generate-web-diagram` requires no data gathering, while `/fact-check` performs exhaustive verification and surgical corrections across multiple source files.

Sources: [README.md:56-64](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-87](), [prompts/project-recap.md:1-62](), [prompts/fact-check.md:1-64]()

## Command Architecture

```mermaid
graph TB
    subgraph "User Invocation"
        USER["User types:<br/>/diff-review main<br/>/plan-review docs/spec.md<br/>/project-recap 2w"]
    end
    
    subgraph "Prompt Template Layer"
        DIFFMD["prompts/diff-review.md<br/>Lines 8-15: scope detection<br/>Lines 16-26: data gathering<br/>Lines 27-32: verification"]
        PLANMD["prompts/plan-review.md<br/>Lines 8-11: input parsing<br/>Lines 12-32: data gathering<br/>Lines 33-38: verification"]
        RECAPMD["prompts/project-recap.md<br/>Lines 8-12: time window<br/>Lines 14-24: data gathering<br/>Lines 25-30: verification"]
        GENMD["prompts/generate-web-diagram.md<br/>Lines 4-6: workflow loading<br/>No data gathering phase"]
        FACTMD["prompts/fact-check.md<br/>Lines 8-11: target detection<br/>Lines 17-23: claim extraction<br/>Lines 26-36: verification"]
    end
    
    subgraph "Core Skill System"
        SKILL["SKILL.md<br/>4-phase pipeline"]
        REFS["references/<br/>css-patterns.md<br/>libraries.md<br/>responsive-nav.md"]
    end
    
    subgraph "Data Gathering Strategies"
        GITSTRAT["Git strategy:<br/>git diff --stat<br/>git log --oneline<br/>git show ref:file"]
        FILESTRAT["File reading:<br/>Read plan doc<br/>Read source files<br/>Cross-reference"]
        NOSTRAT["No gathering:<br/>Generate from topic"]
    end
    
    subgraph "Verification Layer"
        VERIFY["Verification checkpoint:<br/>Extract all claims<br/>Re-run git commands<br/>Re-read files<br/>Classify: Confirmed/Corrected/Unverifiable"]
        FACTSHEET["Fact sheet:<br/>Source of truth for HTML generation"]
    end
    
    subgraph "Output Generation"
        TEMPLATE["Template selection:<br/>architecture.html<br/>mermaid-flowchart.html<br/>data-table.html"]
        HTML["~/.agent/diagrams/<br/>filename.html"]
    end
    
    USER --> DIFFMD
    USER --> PLANMD
    USER --> RECAPMD
    USER --> GENMD
    USER --> FACTMD
    
    DIFFMD --> SKILL
    PLANMD --> SKILL
    RECAPMD --> SKILL
    GENMD --> SKILL
    FACTMD --> SKILL
    
    DIFFMD --> GITSTRAT
    PLANMD --> FILESTRAT
    RECAPMD --> GITSTRAT
    GENMD --> NOSTRAT
    FACTMD --> FILESTRAT
    
    GITSTRAT --> VERIFY
    FILESTRAT --> VERIFY
    NOSTRAT -.skip.-> TEMPLATE
    
    VERIFY --> FACTSHEET
    FACTSHEET --> TEMPLATE
    
    SKILL --> REFS
    REFS --> TEMPLATE
    TEMPLATE --> HTML
```

**Prompt Template to Workflow Integration**

The diagram shows how slash commands bridge user intent to the core skill system. Each command in `prompts/*.md` contains three types of instructions:

1. **Skill loading**: All commands call `Load the visual-explainer skill` ([generate-web-diagram.md:4](), [diff-review.md:4](), [plan-review.md:4](), [project-recap.md:4](), [fact-check.md:4]())
2. **Data gathering**: Commands that analyze existing code define git commands or file reading operations before HTML generation
3. **Verification**: Commands that make factual claims require a checkpoint that produces a fact sheet before rendering

Only `/generate-web-diagram` bypasses data gathering and verification—it generates directly from the user's topic description.

Sources: [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-87](), [prompts/project-recap.md:1-62](), [prompts/fact-check.md:1-64]()

## Command Categories by Complexity

The five commands fall into three complexity tiers:

### Tier 1: Direct Generation

**`/generate-web-diagram`** ([prompts/generate-web-diagram.md]())
- No data gathering phase
- No verification checkpoint
- Generates from user-provided topic: `$@` placeholder captures all arguments
- Aesthetic selection drives entire process
- Single-template output (any of the three templates)

**Usage pattern**: `/generate-web-diagram authentication flow for microservices`

Sources: [prompts/generate-web-diagram.md:1-11](), [README.md:60]()

### Tier 2: Analysis Commands

These commands gather data from git or files, perform verification, and produce multi-section structured outputs.

**`/diff-review`** ([prompts/diff-review.md]())
- **Scope detection** [diff-review.md:8-15](): Parses `$1` as branch name, commit hash, `HEAD`, PR number, or range
- **Data gathering** [diff-review.md:16-26](): Runs `git diff --stat`, `git diff --name-status`, line count comparisons, feature inventories
- **Verification checkpoint** [diff-review.md:27-32](): Produces fact sheet of all quantitative and behavioral claims
- **Output structure** [diff-review.md:34-59](): 10 sections including executive summary, KPI dashboard, architecture diagrams, code review, decision log

**`/plan-review`** ([prompts/plan-review.md]())
- **Input parsing** [plan-review.md:8-11](): `$1` is plan file path, `$2` is optional codebase directory
- **Data gathering** [plan-review.md:12-32](): Reads plan file, reads referenced files, maps blast radius (imports, tests, configs)
- **Verification checkpoint** [plan-review.md:33-38](): Cross-references plan claims against actual code
- **Output structure** [plan-review.md:40-77](): 9 sections including current vs. planned architecture, change-by-change breakdown, risk assessment

**`/project-recap`** ([prompts/project-recap.md]())
- **Time window parsing** [project-recap.md:8-12](): Converts `$1` like `2w`, `30d`, `3m` to `--since` format (default: `2w`)
- **Data gathering** [project-recap.md:14-24](): Runs `git log --oneline --since`, `git status`, scans TODO comments, reads progress docs
- **Verification checkpoint** [project-recap.md:25-30](): Verifies all quantitative and architectural claims
- **Output structure** [project-recap.md:34-56](): 8 sections emphasizing decision log and cognitive debt hotspots

Sources: [prompts/diff-review.md:8-59](), [prompts/plan-review.md:8-77](), [prompts/project-recap.md:8-56]()

### Tier 3: Meta-Analysis

**`/fact-check`** ([prompts/fact-check.md]())
- **Target detection** [fact-check.md:8-11](): `$1` is file path or defaults to most recent `.html` in `~/.agent/diagrams/`
- **Claim extraction** [fact-check.md:17-24](): Parses document for quantitative, naming, behavioral, structural, and temporal claims
- **Verification** [fact-check.md:26-36](): Re-runs git commands, re-reads files, classifies as Confirmed/Corrected/Unverifiable
- **Surgical corrections** [fact-check.md:38-44](): Edits original file to fix errors while preserving structure
- **Verification summary** [fact-check.md:45-54](): Adds banner/section with counts of checked, confirmed, corrected claims

Unlike other commands, `/fact-check` **modifies an existing document** rather than creating new output.

Sources: [prompts/fact-check.md:1-64](), [README.md:64]()

## Argument Handling Patterns

```mermaid
graph LR
    subgraph "generate-web-diagram.md"
        GENARGS["$@<br/>All arguments<br/>forwarded to skill"]
    end
    
    subgraph "diff-review.md"
        DIFFARGS["$1<br/>Optional git ref"]
        DIFFSW{{"Scope detection switch"}}
        DIFFBRANCH["Branch name<br/>→ working tree vs branch"]
        DIFFCOMMIT["Commit hash<br/>→ git show hash"]
        DIFFHEAD["HEAD<br/>→ uncommitted only"]
        DIFFPR["#42<br/>→ gh pr diff 42"]
        DIFFRANGE["abc..def<br/>→ range diff"]
        DIFFDEFAULT["No arg<br/>→ default to main"]
    end
    
    subgraph "plan-review.md"
        PLANARGS["$1: plan file path<br/>$2: codebase dir (optional)"]
        PLANREAD["Read plan file<br/>Read codebase files<br/>Cross-reference"]
    end
    
    subgraph "project-recap.md"
        RECAPARGS["$1<br/>Time window"]
        RECAPSW{{"Time pattern match"}}
        RECAPTIME["2w, 30d, 3m<br/>→ parse to --since"]
        RECAPTEXT["Other text<br/>→ treat as context"]
        RECAPDEFAULT["No arg<br/>→ default 2w"]
    end
    
    subgraph "fact-check.md"
        FACTARGS["$1<br/>File path (optional)"]
        FACTSW{{"Target detection"}}
        FACTPATH["Explicit path<br/>→ verify that file"]
        FACTDEFAULT["No arg<br/>→ ls -t ~/.agent/diagrams/*.html | head -1"]
    end
    
    DIFFARGS --> DIFFSW
    DIFFSW --> DIFFBRANCH
    DIFFSW --> DIFFCOMMIT
    DIFFSW --> DIFFHEAD
    DIFFSW --> DIFFPR
    DIFFSW --> DIFFRANGE
    DIFFSW --> DIFFDEFAULT
    
    RECAPARGS --> RECAPSW
    RECAPSW --> RECAPTIME
    RECAPSW --> RECAPTEXT
    RECAPSW --> RECAPDEFAULT
    
    FACTARGS --> FACTSW
    FACTSW --> FACTPATH
    FACTSW --> FACTDEFAULT
```

**Command-Specific Argument Patterns**

Each command uses different argument parsing strategies:

- **`/generate-web-diagram`**: Captures all arguments via `$@` and forwards to skill [generate-web-diagram.md:4]()
- **`/diff-review`**: Parses `$1` through scope detection switch logic [diff-review.md:8-15]()
- **`/plan-review`**: Uses positional `$1` (required plan file) and `$2` (optional codebase) [plan-review.md:8-11]()
- **`/project-recap`**: Pattern-matches `$1` for time window (e.g., `2w`) with fallback parsing [project-recap.md:8-12]()
- **`/fact-check`**: Defaults to most recent diagram if `$1` omitted [fact-check.md:8-11]()

Sources: [prompts/generate-web-diagram.md:4](), [prompts/diff-review.md:8-15](), [prompts/plan-review.md:8-11](), [prompts/project-recap.md:8-12](), [prompts/fact-check.md:8-11]()

## Data Gathering Phase Structure

Commands that analyze code follow a consistent data gathering pattern before HTML generation:

### Git-Based Gathering (`/diff-review`, `/project-recap`)

**`/diff-review`** data gathering [diff-review.md:16-26]():
```
git diff --stat <ref>                    # File-level overview
git diff --name-status <ref>             # New/modified/deleted
git show <ref>:file | wc -l              # Line counts (before)
wc -l file                               # Line counts (after)
grep added lines for public API          # New exports/functions
Check CHANGELOG.md for entry             # Documentation tracking
Read all changed files in full           # Full context for validation
```

**`/project-recap`** data gathering [project-recap.md:14-24]():
```
git log --oneline --since=<window>       # Commit history
git log --stat --since=<window>          # File change scope
git shortlog -sn --since=<window>        # Contributor activity
git status                               # Uncommitted changes
git branch --no-merged                   # Stale branches
grep TODO/FIXME in changed files         # Tech debt markers
Read ~/.agent/memory/{project}/progress.md   # Progress docs
```

Sources: [prompts/diff-review.md:16-26](), [prompts/project-recap.md:14-24]()

### File-Based Gathering (`/plan-review`, `/fact-check`)

**`/plan-review`** data gathering [plan-review.md:12-32]():
```
Read plan file in full                   # Extract all proposals
Read every referenced file               # Current state verification
grep for import paths                    # Dependency mapping
Find test files (*.test.*, *.spec.*)     # Test coverage assessment
Identify config files, types, schemas    # Blast radius mapping
Cross-reference plan vs. code            # Validate assumptions
```

**`/fact-check`** claim extraction [fact-check.md:17-24]():
```
Extract quantitative claims              # Line/file/function counts
Extract naming claims                    # Function/type/module names
Extract behavioral claims                # Code behavior descriptions
Extract structural claims                # Architecture assertions
Extract temporal claims                  # Git history facts
Re-run original git commands             # Verify numbers
Re-read original files                   # Verify existence/behavior
```

Sources: [prompts/plan-review.md:12-32](), [prompts/fact-check.md:17-24]()

## Verification Checkpoint Pattern

Commands that make factual claims about code implement a **verification checkpoint** between data gathering and HTML generation. This prevents hallucination by forcing explicit claim tracking.

The checkpoint pattern [diff-review.md:27-32](), [plan-review.md:33-38](), [project-recap.md:25-30]():

1. **Extract all claims**: Every quantitative figure, function/type name, behavior description, structural assertion
2. **Cite sources**: Link each claim to the git command output or file:line that produced it
3. **Verify against code**: Re-run commands, re-read files to confirm claims match reality
4. **Classify results**: Mark as Confirmed (matches), Corrected (was wrong), or Unverifiable (can't check)
5. **Generate fact sheet**: This becomes the "source of truth" for HTML generation—the agent may not deviate from it

**Example fact sheet structure** (inferred from verification checkpoint descriptions):
```
Claim: "48 files changed"
Source: git diff --stat main
Verified: Confirmed (re-ran command, output matches)

Claim: "processCleanup function added in worker.ts"
Source: git diff main -- src/worker.ts
Verified: Corrected (actual name is runCleanup, not processCleanup)

Claim: "15 new test files"
Source: git diff --name-status main | grep 'A.*test'
Verified: Unverifiable (command shows 14, but user claims 15—need clarification)
```

The fact sheet prevents the agent from making unsourced inferences during HTML generation. If a claim couldn't be verified, it's marked uncertain rather than stated as fact.

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38](), [prompts/project-recap.md:25-30](), [prompts/fact-check.md:26-36]()

## Installation and Setup

### For Pi Agents

```bash
# Clone skill
git clone https://github.com/nicobailon/visual-explainer.git \
  ~/.pi/agent/skills/visual-explainer

# Install prompt templates for slash commands
cp ~/.pi/agent/skills/visual-explainer/prompts/*.md \
  ~/.pi/agent/prompts/

# Restart Pi to load skill
```

After installation, the five commands become available in Pi's command completion [README.md:44-48]().

Sources: [README.md:29-48]()

### For Claude Code Agents

```bash
# Clone skill
git clone https://github.com/nicobailon/visual-explainer.git \
  ~/.claude/skills/visual-explainer

# Install prompt templates
cp ~/.claude/skills/visual-explainer/prompts/*.md \
  ~/.claude/prompts/
```

Sources: [README.md:37-38]()

### For Generic Agents

For agents that don't follow the Agent Skills specification directory structure:
1. Point the agent at the directory containing [SKILL.md]()
2. Or paste [SKILL.md]() contents into the agent's system prompt
3. Manually configure prompt loading for slash commands

Sources: [README.md:40-42]()

## Output Directory and Browser Opening

All commands write HTML output to `~/.agent/diagrams/` and automatically open the file in the default browser. The skill calls platform-specific browser commands:

- **macOS**: `open filename.html`
- **Linux**: `xdg-open filename.html`
- **Windows**: `start filename.html`

The output directory can be customized by editing [SKILL.md]() workflow instructions.

Sources: [README.md:54](), [README.md:100]()

## Proactive Table Rendering Integration

The visual-explainer skill includes automatic activation for complex tables in terminal output. When an agent is about to output a table with 4+ rows or 3+ columns, the skill intercepts and renders HTML instead of ASCII box-drawing characters.

This proactive behavior works for any table-generating task, even without explicit slash command invocation. The system routes table data to [templates/data-table.html]() with sticky headers, KPI cards, and status badges.

For details on the proactive table detection mechanism, see [Proactive Table Rendering](#2.3).

Sources: [README.md:54]()

## Command Selection Decision Tree

```mermaid
graph TD
    START{{"What do you need to visualize?"}}
    
    START -->|"Generic topic or system"| GEN["/generate-web-diagram<br/>General purpose<br/>No data gathering"]
    
    START -->|"Recent code changes"| DIFF["/diff-review<br/>Git-based analysis<br/>10 sections"]
    
    START -->|"Implementation plan"| PLAN["/plan-review<br/>Plan validation<br/>9 sections"]
    
    START -->|"Project after time away"| RECAP["/project-recap<br/>Context rebuilding<br/>8 sections"]
    
    START -->|"Verify existing document"| FACT["/fact-check<br/>Claim verification<br/>Surgical corrections"]
    
    DIFF --> DIFFUSE{{"Scope?"}}
    DIFFUSE -->|"Feature branch vs main"| DIFFDEFAULT["/diff-review<br/>defaults to main"]
    DIFFUSE -->|"Single commit"| DIFFCOMMIT["/diff-review abc123"]
    DIFFUSE -->|"Uncommitted changes"| DIFFHEAD["/diff-review HEAD"]
    DIFFUSE -->|"Pull request"| DIFFPR["/diff-review #42"]
    
    PLAN --> PLANUSE["/plan-review path/to/plan.md<br/>Compares plan vs codebase"]
    
    RECAP --> RECAPUSE{{"Time window?"}}
    RECAPUSE -->|"Last 2 weeks (default)"| RECAPDEFAULT["/project-recap"]
    RECAPUSE -->|"Last 30 days"| RECAP30["/project-recap 30d"]
    RECAPUSE -->|"Last 3 months"| RECAP3M["/project-recap 3m"]
    
    FACT --> FACTUSE{{"Target file?"}}
    FACTUSE -->|"Specific file"| FACTPATH["/fact-check path/to/file.html"]
    FACTUSE -->|"Most recent diagram"| FACTDEFAULT["/fact-check<br/>auto-detects latest"]
```

**Command Selection Guide**

Use this decision tree to choose the appropriate slash command:

- **Creating new visualization**: `/generate-web-diagram` for any topic
- **Reviewing code changes**: `/diff-review` with optional scope specifier
- **Validating plans**: `/plan-review` with plan file path
- **Returning to project**: `/project-recap` with optional time window
- **Verifying accuracy**: `/fact-check` on existing documents

The tree shows common argument patterns for each command's specialized use cases.

Sources: [README.md:56-84](), [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:8-15](), [prompts/plan-review.md:8-11](), [prompts/project-recap.md:8-12](), [prompts/fact-check.md:8-11]()

## Common Output Structure Patterns

While each analysis command produces a different number of sections, they share common structural patterns:

### Section Hierarchy Pattern

All multi-section outputs follow a visual hierarchy [diff-review.md:60](), [plan-review.md:78]():

| Depth Tier | Sections | Treatment | Purpose |
|------------|----------|-----------|---------|
| **Hero** | 1-3 | Larger type (20-24px), accent-tinted background, elevated depth | Visual anchor—should dominate viewport on load |
| **Elevated** | Core content sections | Standard depth with box-shadow | Primary information |
| **Flat/Recessed** | 6+ (reference material) | Compact layout, optional `<details>` collapse | Supporting details |

### Standard Section Types

Common sections across commands:

- **Executive Summary** / **Plan Summary**: Hero-depth intro with intuition (why changes exist) before facts (what changed)
- **KPI Dashboard**: Metrics cards with trend indicators—lines changed, files touched, test coverage
- **Architecture Diagrams**: Mermaid graphs with mandatory zoom controls [diff-review.md:37](), [plan-review.md:46]()
- **Decision Log**: Styled cards with rationale, alternatives, confidence indicators [diff-review.md:48-53]()
- **Code/Plan Review**: Good/Bad/Ugly/Questions structure with color-coded left borders [diff-review.md:42-47]()
- **Re-entry Context** / **Mental Model Essentials**: Gotchas and invariants for future readers

### Overflow Protection Pattern

All commands apply consistent overflow prevention [diff-review.md:38](), [plan-review.md:50](), [project-recap.md:57]():

- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` on text containers
- Absolute positioning for `<li>` markers (never `display: flex` on list items)

These patterns are defined in [references/css-patterns.md]() and enforced across all commands.

Sources: [prompts/diff-review.md:34-60](), [prompts/plan-review.md:40-78](), [prompts/project-recap.md:34-57](), [references/css-patterns.md]()

## Extensibility

New slash commands can be added by creating `.md` files in the agent's `prompts/` directory following the established pattern:

1. **Front matter**: Description for command completion
2. **Skill loading**: `Load the visual-explainer skill`
3. **Argument parsing**: Define `$1`, `$2`, or `$@` placeholders
4. **Data gathering**: Specify git commands, file reads, or other data sources
5. **Verification checkpoint**: For factual claims, define fact sheet generation
6. **Output structure**: Enumerate sections with visual hierarchy notes
7. **Ultrathink directive**: Close with `Ultrathink.` to trigger deep reasoning

The agent will automatically pick up new command files after restart (Pi) or configuration reload (other agents).

Sources: [prompts/generate-web-diagram.md:1-11](), [prompts/diff-review.md:1-69]()

---

# Page: /generate-web-diagram

# /generate-web-diagram

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [prompts/generate-web-diagram.md](prompts/generate-web-diagram.md)

</details>



**Purpose**: This page documents the `/generate-web-diagram` slash command, the general-purpose entrypoint for creating visual HTML diagrams. This command generates standalone HTML files from any topic without requiring data gathering or verification phases. For specialized use cases (git diff analysis, plan validation, project context switching, or document verification), see the other slash commands: [/diff-review](#4.2), [/plan-review](#4.3), [/project-recap](#4.4), and [/fact-check](#4.5).

## Command Syntax

The command accepts a free-form topic description:

```bash
/generate-web-diagram [topic description]
```

The prompt template at [prompts/generate-web-diagram.md:4]() loads the visual-explainer skill and passes the topic to the workflow pipeline.

**Example invocations**:
- `/generate-web-diagram authentication flow for OAuth2`
- `/generate-web-diagram database schema for e-commerce platform`
- `/generate-web-diagram deployment pipeline with staging gates`

Sources: [prompts/generate-web-diagram.md:1-11]()

## Execution Flow

The command follows a linear execution path from topic input through the four-phase workflow to browser-opened HTML output:

```mermaid
graph TB
    INPUT["User invokes:<br/>/generate-web-diagram topic"]
    LOAD["Load visual-explainer skill<br/>from SKILL.md"]
    THINK["Phase 1: Think<br/>Select aesthetic direction<br/>Choose diagram type"]
    STRUCTURE["Phase 2: Structure<br/>Read reference templates<br/>Select output template"]
    STYLE["Phase 3: Style<br/>Apply typography<br/>Build color palette<br/>Add animations"]
    DELIVER["Phase 4: Deliver<br/>Write to ~/.agent/diagrams/<br/>Open in browser"]
    
    INPUT --> LOAD
    LOAD --> THINK
    THINK --> STRUCTURE
    STRUCTURE --> STYLE
    STYLE --> DELIVER
    
    DELIVER --> OUTPUT["HTML file opened<br/>in default browser"]
```

**Execution Flow from User Input to Browser Output**

The command bypasses data gathering and verification checkpoints entirely—it generates directly from the provided topic. This distinguishes it from the other four slash commands, which perform git analysis, file reading, or claim verification before generation.

Sources: [prompts/generate-web-diagram.md:4-10](), [SKILL.md:17-131]()

## Four-Phase Workflow

The command executes the standard workflow pipeline defined in `SKILL.md`. Each phase has specific responsibilities and consults reference files for patterns and configurations.

```mermaid
graph TD
    THINK_PHASE["Think Phase"]
    STRUCT_PHASE["Structure Phase"]
    STYLE_PHASE["Style Phase"]
    DELIVER_PHASE["Deliver Phase"]
    
    THINK_PHASE --> AESTHETIC["Pick aesthetic from 9 directions"]
    THINK_PHASE --> DIAGRAM_TYPE["Determine diagram type from 11 options"]
    THINK_PHASE --> AUDIENCE["Consider audience: dev/PM/team"]
    
    STRUCT_PHASE --> READ_SKILL["Read SKILL.md workflow"]
    STRUCT_PHASE --> CONSULT_CSS["Read css-patterns.md"]
    STRUCT_PHASE --> CONSULT_LIBS["Read libraries.md"]
    STRUCT_PHASE --> CONSULT_NAV["Read responsive-nav.md if 4+ sections"]
    STRUCT_PHASE --> TEMPLATE["Select template:<br/>architecture.html<br/>mermaid-flowchart.html<br/>data-table.html"]
    
    STYLE_PHASE --> TYPOGRAPHY["Load Google Fonts<br/>Never Inter/Roboto/Arial"]
    STYLE_PHASE --> PALETTE["Define CSS custom properties<br/>--bg, --surface, --text, accents"]
    STYLE_PHASE --> DEPTH["Apply depth tiers:<br/>hero/elevated/flat/recessed"]
    STYLE_PHASE --> ANIMATION["Add role-based animations:<br/>fadeUp/fadeScale/drawIn/countUp"]
    
    DELIVER_PHASE --> SURF_CHECK["Check surf-cli availability:<br/>which surf"]
    DELIVER_PHASE --> IMAGE["Optional: Generate AI image<br/>via surf gemini"]
    DELIVER_PHASE --> WRITE["Write to ~/.agent/diagrams/"]
    DELIVER_PHASE --> OPEN["Open in browser:<br/>open or xdg-open"]
```

**Phase Dependencies and Reference File Consultation**

### Phase 1: Think

The Think phase commits to design decisions without writing code. This phase takes approximately 5 seconds, not extended deliberation.

**Aesthetic Selection** (9 options):

| Aesthetic Direction | Characteristics | When to Use |
|---------------------|-----------------|-------------|
| Monochrome terminal | Green/amber on black, monospace fonts | System logs, debugging flows |
| Editorial | Serif headlines, whitespace, muted palette | Documentation, proposals |
| Blueprint | Grid lines, technical drawing feel | Infrastructure, architecture |
| Neon dashboard | Saturated accents on dark, glowing edges | Real-time monitoring, metrics |
| Paper/ink | Warm cream background, sketchy borders | Informal planning, brainstorming |
| Hand-drawn/sketch | Mermaid `handDrawn` mode, wiggly lines | Whiteboard-style explanations |
| IDE-inspired | Dracula/Nord/Catppuccin/Solarized/Gruvbox | Code-centric diagrams |
| Data-dense | Small type, tight spacing | Complex schemas, large tables |
| Gradient mesh | Bold gradients, glassmorphism | Modern SaaS feel, marketing |

The system varies aesthetic choices across invocations to prevent visual monotony. The "swap test" at [SKILL.md:38]() verifies that styling is distinctive—if replacing fonts and colors with generic defaults makes the output indistinguishable, the aesthetic isn't strong enough.

**Diagram Type Selection** (11 types):

| Diagram Type | Implementation | Routing Logic |
|--------------|----------------|---------------|
| Architecture (text-heavy) | CSS Grid cards + flow arrows | Rich card content needs CSS control |
| Architecture (topology-focused) | Mermaid graph | Connections need automatic edge routing |
| Flowchart/pipeline | Mermaid graph TD/LR | Automatic node positioning and edges |
| Sequence diagram | Mermaid sequenceDiagram | Lifelines and activation boxes need layout |
| Data flow | Mermaid graph with edge labels | Data descriptions on connections |
| ER/schema | Mermaid erDiagram | Many entity relationships need auto-routing |
| State machine | Mermaid stateDiagram-v2 | State transitions with labeled edges |
| Mind map | Mermaid mindmap | Hierarchical branching needs radial layout |
| Data table | HTML `<table>` | Semantic markup, accessibility, copy-paste |
| Timeline/roadmap | CSS vertical/horizontal line + cards | Simple linear layout |
| Dashboard | CSS Grid + Chart.js | Card grid with embedded charts |

The choice depends on content structure: connected elements favor Mermaid for automatic layout, text-heavy content favors CSS Grid for control, structured data favors HTML tables for semantics.

Sources: [SKILL.md:19-38](), [SKILL.md:52-66](), [SKILL.md:132-191]()

### Phase 2: Structure

The Structure phase reads reference materials and selects the appropriate HTML template. This consultation happens every time—the workflow does not rely on memorized patterns.

**Reference File Consultation**:

```mermaid
graph LR
    STRUCTURE["Structure Phase"]
    
    STRUCTURE --> SKILL["Read SKILL.md<br/>Full workflow definition"]
    STRUCTURE --> CSS["Read css-patterns.md<br/>Layouts, animations, depth"]
    STRUCTURE --> LIBS["Read libraries.md<br/>Mermaid/Chart.js/anime.js config"]
    STRUCTURE --> NAV["Read responsive-nav.md<br/>Section navigation for 4+ sections"]
    
    SKILL --> TEMPLATE_SELECT
    CSS --> TEMPLATE_SELECT
    LIBS --> TEMPLATE_SELECT
    NAV --> TEMPLATE_SELECT
    
    TEMPLATE_SELECT["Template Selection Logic"]
    
    TEMPLATE_SELECT --> ARCH["templates/architecture.html<br/>Terracotta/Sage palette<br/>CSS Grid cards"]
    TEMPLATE_SELECT --> MERM["templates/mermaid-flowchart.html<br/>Teal/Cyan palette<br/>Mermaid + ELK layout"]
    TEMPLATE_SELECT --> TABLE["templates/data-table.html<br/>Rose/Cranberry palette<br/>HTML tables + Chart.js"]
```

**Reference File Consultation and Template Routing**

**Template Selection Criteria**:

- **architecture.html**: Text-heavy overviews where card content (descriptions, code references, tool lists) matters more than connection topology
- **mermaid-flowchart.html**: Any diagram with connections requiring automatic edge routing (flowcharts, sequences, ER diagrams, state machines, mind maps, data flows)
- **data-table.html**: Structured tabular data (comparisons, audits, feature matrices, dashboards with KPIs)

The templates at [templates/architecture.html](), [templates/mermaid-flowchart.html](), and [templates/data-table.html]() provide starting structures that the workflow adapts to the chosen aesthetic.

**Mermaid Configuration** for mermaid-flowchart.html:
- Theme: Always `theme: 'base'` (only theme with full `themeVariables` customization)
- Layout: `layout: 'elk'` for complex graphs (requires `@mermaid-js/layout-elk` CDN import)
- Look: `look: 'handDrawn'` for sketch aesthetic, `look: 'classic'` for clean lines
- Zoom controls: Mandatory `+/-/reset` buttons, Ctrl+scroll, click-drag pan at [SKILL.md:69]()

Sources: [SKILL.md:40-69](), [prompts/generate-web-diagram.md:6]()

### Phase 3: Style

The Style phase applies the chosen aesthetic through typography, color palette, depth hierarchy, and animations.

**Typography Rules**:
- Load from Google Fonts via `<link>` in `<head>` at [SKILL.md:98]()
- Never use Inter, Roboto, Arial, or system-ui as primary font
- Pairing: Display/heading font + monospace font for technical labels
- Include system font fallback for offline resilience

**Color System**:
```css
:root {
  --bg: /* page background */
  --surface: /* card background */
  --border: /* low-opacity rgba borders */
  --text: /* primary text */
  --text-dim: /* secondary text */
  /* 3-5 accent colors with full and dim variants */
}

@media (prefers-color-scheme: dark) {
  :root {
    /* alternate theme values */
  }
}
```

The color definition order depends on the primary aesthetic: light-first themes (editorial, paper/ink, blueprint) define light values in `:root` and dark values in the media query. Dark-first themes (neon, IDE-inspired, terminal) reverse this at [SKILL.md:100-110]().

**Depth Tiers** (visual hierarchy via shadows and backgrounds):
- **Hero**: Elevated shadows, accent-tinted backgrounds (executive summaries, key metrics)
- **Elevated**: Subtle shadows (primary content cards)
- **Flat**: No shadow (default body content)
- **Recessed**: Inset feel (code blocks, secondary content)

**Animation Choreography**:
- `fadeUp`: Cards and sections
- `fadeScale`: KPIs and status badges  
- `drawIn`: SVG connectors and flow arrows
- `countUp`: Large numbers in hero sections
- Stagger timing via `--i` CSS variable
- Respects `prefers-reduced-motion` at [SKILL.md:120]()

Sources: [SKILL.md:95-121]()

### Phase 4: Deliver

The Deliver phase handles optional AI image generation, writes the HTML file, opens it in a browser, and notifies the user.

**AI Image Generation** (optional):
```mermaid
graph TD
    CHECK["Check surf-cli:<br/>which surf"]
    CHECK -->|Available| GENERATE["surf gemini prompt<br/>--generate-image /tmp/ve-img.png<br/>--aspect-ratio 16:9 or 1:1"]
    CHECK -->|Not available| SKIP["Skip image generation<br/>Graceful degradation"]
    
    GENERATE --> BASE64["Base64 encode:<br/>macOS: base64 -i<br/>Linux: base64 -w 0"]
    BASE64 --> EMBED["Embed as data URI:<br/>img src=data:image/png;base64,..."]
    EMBED --> CLEANUP["rm /tmp/ve-img.png"]
    
    SKIP --> WRITE
    CLEANUP --> WRITE["Write HTML to<br/>~/.agent/diagrams/filename.html"]
    
    WRITE --> OPEN["Open in browser:<br/>macOS: open<br/>Linux: xdg-open"]
    OPEN --> NOTIFY["Display file path to user"]
```

**Delivery Pipeline with Optional Image Generation**

**Image Generation Use Cases**:
- Hero banners establishing visual tone
- Conceptual illustrations for abstract systems (physical infrastructure, user journeys, mental models)
- Educational diagrams benefiting from artistic or photorealistic rendering
- Decorative accents reinforcing the aesthetic

**When to Skip Images**:
- Content that Mermaid or CSS handles well
- Generic decoration without semantic meaning
- Data-heavy pages where images distract
- Always degrade gracefully if surf-cli unavailable

**File Writing**:
- Output directory: `~/.agent/diagrams/` (persists across sessions)
- Filename convention: Descriptive based on content (e.g., `modem-architecture.html`, `pipeline-flow.html`)
- Format: Self-contained HTML with embedded CSS, inline scripts, CDN links

**Browser Opening**:
- macOS: `open ~/.agent/diagrams/filename.html`
- Linux: `xdg-open ~/.agent/diagrams/filename.html`
- User receives file path for re-opening or sharing

Sources: [SKILL.md:71-93](), [SKILL.md:122-130](), [prompts/generate-web-diagram.md:8-9]()

## Parameters and Options

The command accepts a single parameter: the topic description. All other decisions (aesthetic, template, typography, colors) are made automatically by the workflow based on content analysis and variation logic.

| Parameter | Type | Required | Description |
|-----------|------|----------|-------------|
| topic | String | Yes | Free-form description of what to visualize |

**Topic Interpretation**:
The workflow analyzes the topic to determine:
1. **Diagram type**: Keywords like "flow", "sequence", "schema", "architecture", "comparison" influence template selection
2. **Content density**: Text-heavy topics favor CSS Grid, connection-heavy topics favor Mermaid
3. **Audience**: Technical depth adjusts information density and visual complexity

**No Manual Configuration**: Unlike traditional diagramming tools, the command does not expose options for colors, fonts, layout algorithms, or templates. The workflow makes these decisions to ensure visual variety across invocations and reduce user decision burden.

Sources: [prompts/generate-web-diagram.md:4](), [SKILL.md:22-25]()

## Output Structure

Every generated file follows a consistent self-contained structure:

```html
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Descriptive Title</title>
  <link href="https://fonts.googleapis.com/css2?family=..." rel="stylesheet">
  <style>
    /* Inline CSS: custom properties, theme, layout, components */
  </style>
</head>
<body>
  <!-- Semantic HTML: sections, headings, lists, tables, inline SVG -->
  <!-- Optional: <script> for Mermaid, Chart.js, or anime.js -->
</body>
</html>
```

**Self-Containment**: No external assets except CDN links for fonts and optional libraries. AI-generated images embed as base64 data URIs. The file works offline after initial CDN caching.

**Browser Compatibility**: All features use standard web platform APIs. No build step or transpilation required.

Sources: [SKILL.md:193-214]()

## Quality Verification

The workflow performs seven quality checks before delivery. These gates ensure both factual accuracy and presentation quality.

| Check | Purpose | Failure Action |
|-------|---------|----------------|
| Squint test | Visual hierarchy perceivable when blurred | Strengthen visual distinction |
| Swap test | Output distinguishable from generic template | Push aesthetic further |
| Both themes | Light and dark modes both intentional | Fix broken theme |
| Content completeness | Diagram conveys requested information | Add missing content |
| Overflow check | No clipped or escaped content | Apply `min-width: 0`, `overflow-wrap` |
| Mermaid zoom controls | Every diagram has zoom UI | Add `+/-/reset`, Ctrl+scroll, click-drag |
| Clean file opening | No console errors or layout shifts | Debug and fix issues |

**Overflow Protection**: The check at [SKILL.md:223]() verifies that grid and flex children have `min-width: 0`, side-by-side panels use `overflow-wrap: break-word`, and list markers use absolute positioning (never `display: flex` on `<li>`, which creates unshrinkable anonymous flex items).

**Mermaid Zoom Requirement**: Complex Mermaid diagrams render at small sizes and require zoom controls to be readable. The pattern at [SKILL.md:69]() and [SKILL.md:224]() mandates `+/-/reset` buttons, Ctrl/Cmd+scroll zoom, and click-drag panning for every `.mermaid-wrap` container.

Sources: [SKILL.md:217-226]()

## When to Use This Command

Use `/generate-web-diagram` for general-purpose visualization without data gathering requirements. This is the appropriate command when:

**Content Available in Topic Description**:
- System architectures described verbally
- Process flows explained conceptually
- Data schemas defined in the conversation
- Comparison tables provided as structured input

**No Git Analysis Required**:
- Topic doesn't reference specific commits, branches, or PRs
- No need to analyze code changes or diff output

**No File Validation Needed**:
- Not comparing a plan document against actual codebase
- Not verifying implementation matches documentation

**No Historical Context Required**:
- Not rebuilding mental models after context switching
- Not scanning recent git activity or decision logs

**No Verification of Existing Document**:
- Not fact-checking claims in an existing document
- Not correcting inaccuracies surgically

**Comparison with Other Commands**:

```mermaid
graph TD
    DECISION["What are you visualizing?"]
    
    DECISION -->|"General topic,<br/>concept,<br/>architecture"| GENERATE["/generate-web-diagram"]
    DECISION -->|"Git diff,<br/>PR changes,<br/>commit comparison"| DIFF["/diff-review"]
    DECISION -->|"Plan document<br/>vs codebase"| PLAN["/plan-review"]
    DECISION -->|"Recent project<br/>activity for<br/>context switch"| RECAP["/project-recap"]
    DECISION -->|"Verify document<br/>claims"| CHECK["/fact-check"]
    
    GENERATE --> OUTPUT_GEN["Single diagram<br/>No verification checkpoint"]
    DIFF --> OUTPUT_DIFF["9-section review<br/>With verification checkpoint"]
    PLAN --> OUTPUT_PLAN["9-section analysis<br/>With cross-reference check"]
    RECAP --> OUTPUT_RECAP["8-section snapshot<br/>With timeline verification"]
    CHECK --> OUTPUT_CHECK["Corrected document<br/>With claim classification"]
```

**Decision Tree for Command Selection**

If your use case involves data gathering from git, file system, or existing documents, use the specialized commands at [/diff-review](#4.2), [/plan-review](#4.3), [/project-recap](#4.4), or [/fact-check](#4.5). Those commands include verification checkpoints to ensure factual accuracy of gathered data.

Sources: [prompts/generate-web-diagram.md:1-11](), [SKILL.md:2-3]()

## Example Usage Scenarios

**Scenario 1: OAuth2 Authentication Flow**

```bash
/generate-web-diagram OAuth2 authorization code flow with PKCE, showing authorization server, client app, resource server, and token exchange sequence
```

Expected behavior:
- Think phase selects "Blueprint" aesthetic (technical precision matches OAuth security context)
- Structure phase chooses `mermaid-flowchart.html` (sequence diagram for time-based interactions)
- Style phase loads a technical sans-serif font pairing, applies teal/cyan palette
- Deliver phase writes `~/.agent/diagrams/oauth2-pkce-flow.html` and opens in browser

**Scenario 2: Microservices Architecture**

```bash
/generate-web-diagram microservices architecture for e-commerce platform: API gateway, product service, cart service, payment service, inventory service, notification service with message queue
```

Expected behavior:
- Think phase selects "Gradient mesh" aesthetic (modern SaaS feel for distributed system)
- Structure phase chooses `mermaid-flowchart.html` (topology-focused with automatic edge routing)
- Style phase applies glassmorphism effects, uses `layout: 'elk'` for complex graph
- Includes mandatory zoom controls (`+/-/reset` buttons, Ctrl+scroll, drag-pan)

**Scenario 3: Database Schema**

```bash
/generate-web-diagram PostgreSQL schema for blog platform: users, posts, comments, tags, categories with foreign key relationships
```

Expected behavior:
- Think phase selects "Paper/ink" aesthetic (warm, approachable for documentation)
- Structure phase chooses `mermaid-flowchart.html` (ER diagram for entity relationships)
- Uses Mermaid `erDiagram` syntax for entity attributes and relationship cardinality
- Style phase applies cream background, sketchy borders, serif headlines

**Scenario 4: Feature Comparison Table**

```bash
/generate-web-diagram comparison table of cloud providers: AWS vs Azure vs GCP, comparing compute, storage, networking, pricing, and compliance features
```

Expected behavior:
- Think phase selects "Data-dense" aesthetic (maximum information in comparison matrix)
- Structure phase chooses `data-table.html` (HTML table for structured comparison)
- Style phase applies small type, tight spacing, rose/cranberry palette
- Includes sticky header for scrolling, status badges for feature availability

Sources: [SKILL.md:52-66](), [SKILL.md:132-191]()

## File References

This page documents functionality defined in:
- [prompts/generate-web-diagram.md:1-11]() - Slash command prompt template
- [SKILL.md:1-226]() - Complete visual-explainer workflow definition
- [SKILL.md:17-38]() - Think phase aesthetic and diagram type selection
- [SKILL.md:40-93]() - Structure phase reference consultation and template selection
- [SKILL.md:95-121]() - Style phase typography, color, depth, and animation
- [SKILL.md:122-130]() - Deliver phase file writing and browser opening
- [SKILL.md:132-191]() - Diagram type details and implementation approaches
- [SKILL.md:193-214]() - Self-contained HTML file structure
- [SKILL.md:217-226]() - Quality verification gates

For template-specific documentation, see [architecture.html Template](#6.1), [mermaid-flowchart.html Template](#6.2), and [data-table.html Template](#6.3).

For CSS patterns and animations, see [CSS Patterns Reference](#5.1).

For library configuration, see [External Libraries Configuration](#5.2).

---

# Page: /diff-review

# /diff-review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/diff-review.md](prompts/diff-review.md)

</details>



This page documents the `/diff-review` slash command, which generates a comprehensive visual diff review as a self-contained HTML page. The command analyzes code changes between git references, extracts architectural and quantitative metrics, applies a verification checkpoint to ensure factual accuracy, and produces a 10-section HTML document with before/after comparisons, code review analysis, and decision logging.

For general diagram generation without git analysis, see [/generate-web-diagram](#4.1). For validating implementation plans against codebases, see [/plan-review](#4.3). For the verification system used by this command, see [Verification Checkpoint](#8.1).

**Sources:** [prompts/diff-review.md:1-69](), [README.md:58-76]()

---

## Purpose and Scope

The `/diff-review` command transforms git diff output into a structured visual document that addresses three problems with terminal-based diff reviews:

1. **Context loss**: Raw diffs show line changes but not architectural impact or decision rationale
2. **Quantitative opacity**: No aggregated metrics (lines changed, files affected, test coverage delta)
3. **Readability**: ASCII tables and unwrapped text make cross-file comparisons difficult

The command accepts any git reference (branch, commit hash, range, PR number, or no argument) and produces a single `.html` file in `~/.agent/diagrams/` with automatic browser opening.

**Sources:** [prompts/diff-review.md:1-4](), [README.md:66-76]()

---

## Scope Detection

The command determines what to diff based on the `$1` parameter using the following logic:

```mermaid
flowchart TD
    START["$1 parameter"] --> CHECK{Parameter type?}
    
    CHECK -->|"No argument"| DEFAULT["git diff main"]
    CHECK -->|"Branch name<br/>(main, develop)"| BRANCH["git diff <branch>"]
    CHECK -->|"HEAD"| UNCOMMITTED["git diff<br/>+ git diff --staged"]
    CHECK -->|"Commit hash<br/>(abc123)"| SINGLE["git show <hash>"]
    CHECK -->|"Range<br/>(abc123..def456)"| RANGE["git diff <range>"]
    CHECK -->|"PR number<br/>(#42)"| PR["gh pr diff 42"]
    
    DEFAULT --> EXECUTE["Execute git commands"]
    BRANCH --> EXECUTE
    UNCOMMITTED --> EXECUTE
    SINGLE --> EXECUTE
    RANGE --> EXECUTE
    PR --> EXECUTE
    
    EXECUTE --> GATHER["Data Gathering Phase"]
```

**Scope Detection Decision Table**

| Input Pattern | Example | Git Command | Comparison |
|--------------|---------|-------------|------------|
| No argument | (empty) | `git diff main` | Working tree vs `main` |
| Branch name | `main`, `develop` | `git diff <branch>` | Working tree vs specified branch |
| `HEAD` keyword | `HEAD` | `git diff` + `git diff --staged` | Uncommitted changes only |
| Commit hash | `abc123` | `git show <hash>` | Single commit's diff |
| Range syntax | `abc123..def456` | `git diff <range>` | Between two commits |
| PR number | `#42` | `gh pr diff 42` | Pull request diff (requires `gh` CLI) |

**Sources:** [prompts/diff-review.md:8-14]()

---

## Data Gathering Phase

Before generating HTML, the command executes a series of git commands to build a complete factual picture. This phase produces raw data that feeds into the verification checkpoint.

### Data Gathering Command Sequence

```mermaid
sequenceDiagram
    participant Agent
    participant Git
    participant Filesystem
    
    Agent->>Git: git diff --stat <ref>
    Git-->>Agent: File-level overview
    
    Agent->>Git: git diff --name-status <ref> --
    Git-->>Agent: New/Modified/Deleted files
    
    Agent->>Git: git show <ref>:file | wc -l
    Git-->>Agent: Line counts (before)
    
    Agent->>Filesystem: wc -l file
    Filesystem-->>Agent: Line counts (after)
    
    Agent->>Git: git diff <ref> | grep "^+.*export"
    Git-->>Agent: New public API symbols
    
    Agent->>Filesystem: Read all changed files
    Filesystem-->>Agent: Full file contents + context
    
    Agent->>Filesystem: Check CHANGELOG.md
    Filesystem-->>Agent: Entry exists?
    
    Agent->>Filesystem: Check README.md, docs/*.md
    Filesystem-->>Agent: Docs need updates?
    
    Agent->>Git: git log --oneline <ref>
    Git-->>Agent: Commit messages
    
    Agent->>Filesystem: Read progress.md, plan files
    Filesystem-->>Agent: Decision rationale
```

### Specific Commands Executed

| Command | Purpose | Output Used For |
|---------|---------|-----------------|
| `git diff --stat <ref>` | High-level file changes | KPI dashboard file counts |
| `git diff --name-status <ref> --` | Change type per file | Separating source from tests, file map color coding |
| `git show <ref>:file \| wc -l` vs `wc -l file` | Line count comparison | Before/after metrics in KPI dashboard |
| `git diff <ref> \| grep "^+.*export"` | New exported symbols | API surface analysis (adapt pattern to language) |
| `git diff <ref> \| grep "^+.*function\|class"` | New functions/classes | Feature inventory |
| Read all changed files in full | Complete context | Code review analysis, behavior validation |
| Check `CHANGELOG.md` | Entry exists | Housekeeping indicator (green/red badge) |
| Check `README.md`, `docs/*.md` | Documentation gaps | Housekeeping indicator (green/yellow/red) |
| Read commit messages, PR descriptions | Decision rationale | Decision log reconstruction |
| Read `~/.agent/memory/{project}/progress.md` | Session context | Rationale mining for uncommitted work |

**Language-Specific API Pattern Adaptation**

The command adapts API surface detection to the project's language:

- **TypeScript/JavaScript**: `export`, `function`, `class`, `interface`
- **Python**: `def`, `class` (top-level only)
- **Go**: `func`, `type` (capitalized = exported)
- **Rust**: `pub fn`, `pub struct`, `pub enum`
- **Java**: `public class`, `public interface`, `public void`

**Sources:** [prompts/diff-review.md:16-25]()

---

## Verification Checkpoint

Before generating HTML, the command produces a structured fact sheet that serves as the "source of truth" for all claims presented in the final document. This prevents hallucination and inference beyond available data.

### Verification Process Flow

```mermaid
flowchart TD
    GATHER["Data Gathering Phase<br/>Completes"] --> EXTRACT["Extract All Claims"]
    
    EXTRACT --> TYPES["Claim Types:<br/>• Quantitative figures<br/>• Function/type/module names<br/>• Behavior descriptions<br/>• Structural assertions<br/>• Temporal facts"]
    
    TYPES --> VERIFY["Verify Each Claim"]
    
    VERIFY --> SOURCES["Check Sources:<br/>• Re-run git commands<br/>• Re-read files<br/>• Validate existence<br/>• Confirm behavior"]
    
    SOURCES --> CLASSIFY{Verification<br/>Result?}
    
    CLASSIFY -->|"Matches code"| CONFIRMED["✓ Confirmed<br/>Add to fact sheet"]
    CLASSIFY -->|"Contradicts code"| CORRECTED["⚠️ Corrected<br/>Add correction to fact sheet"]
    CLASSIFY -->|"Cannot verify"| UNCERTAIN["❌ Unverifiable<br/>Mark as uncertain"]
    
    CONFIRMED --> FACTSHEET["Fact Sheet:<br/>Source of Truth"]
    CORRECTED --> FACTSHEET
    UNCERTAIN --> FACTSHEET
    
    FACTSHEET --> GENERATE["HTML Generation<br/>(must adhere to fact sheet)"]
```

### Fact Sheet Structure

Each entry in the fact sheet includes:

| Field | Description | Example |
|-------|-------------|---------|
| **Claim** | The factual statement | "Added 347 lines to `src/renderer.ts`" |
| **Source** | Git command or file path | `git diff --stat main -- src/renderer.ts` |
| **Verification Status** | Confirmed / Corrected / Unverifiable | ✓ Confirmed |
| **Citation** | Specific file:line or command output | `src/renderer.ts:45-392` |
| **Correction** (if applicable) | What was wrong | "Actually 342 lines (5 were deletions)" |

### Claim Types Verified

**Quantitative Figures:**
- Line counts (added/removed per file)
- File counts (total changed, new, deleted)
- Function counts (new public functions)
- Test counts (before/after test file counts)

**Code Entity Names:**
- Every function, class, interface, type referenced in analysis
- Module names and import paths
- Configuration field names
- Event type names

**Behavior Descriptions:**
- What code does ("calls cleanup on session switch")
- What changed ("moved from event emitter to Promise-based")
- Before vs. after states ("was synchronous, now async")

**Structural Assertions:**
- Dependency relationships ("renderer depends on overlay")
- Test coverage statements ("new feature has 3 test cases")
- API surface changes ("exported 2 new public functions")

**Sources:** [prompts/diff-review.md:27-32]()

---

## Output Structure

The generated HTML document consists of 10 sections with distinct visual treatments and purposes. The command routes to the appropriate template based on content complexity (see [Template System](#6)).

### Section Breakdown

```mermaid
flowchart TD
    PAGE["diff-review.html"] --> HERO["Section 1: Executive Summary<br/>(Hero Depth)"]
    PAGE --> KPI["Section 2: KPI Dashboard<br/>(Elevated Depth)"]
    PAGE --> ARCH["Section 3: Module Architecture<br/>(Elevated Depth)"]
    
    HERO --> INSIGHT["Core Insight:<br/>Why changes exist"]
    HERO --> SCOPE["Factual Scope:<br/>X files, Y lines, Z modules"]
    
    KPI --> METRICS["Lines added/removed<br/>Files changed<br/>New modules<br/>Test counts"]
    KPI --> HOUSEKEEP["Housekeeping Indicators:<br/>CHANGELOG.md updated?<br/>Docs need changes?"]
    
    ARCH --> MERMAID1["Mermaid dependency graph<br/>(current state)"]
    ARCH --> ZOOM1["Zoom controls required:<br/>+/- buttons<br/>Ctrl+scroll<br/>Click-drag pan"]
    
    PAGE --> FEATURES["Section 4: Major Feature Comparisons<br/>(Flat Depth)"]
    PAGE --> FLOWS["Section 5: Flow Diagrams<br/>(Flat Depth)"]
    PAGE --> FILEMAP["Section 6: File Map<br/>(Recessed Depth)"]
    
    FEATURES --> PANELS["Side-by-side before/after<br/>UI, data flow, API, config"]
    FLOWS --> MERMAID2["Mermaid flowchart/sequence/state<br/>New lifecycle patterns"]
    FILEMAP --> TREE["Full tree, color-coded<br/>New/Modified/Deleted<br/>Collapsible details"]
    
    PAGE --> TESTS["Section 7: Test Coverage<br/>(Recessed Depth)"]
    PAGE --> REVIEW["Section 8: Code Review<br/>(Flat Depth)"]
    PAGE --> DECISIONS["Section 9: Decision Log<br/>(Elevated Depth)"]
    PAGE --> REENTRY["Section 10: Re-entry Context<br/>(Recessed Depth)"]
    
    TESTS --> COVERAGE["Before/after test counts<br/>What's covered"]
    
    REVIEW --> GOOD["Good: green border<br/>Solid choices"]
    REVIEW --> BAD["Bad: red border<br/>Bugs, regressions"]
    REVIEW --> UGLY["Ugly: amber border<br/>Tech debt, maintainability"]
    REVIEW --> QUESTIONS["Questions: blue border<br/>Needs clarification"]
    
    DECISIONS --> CARDS["Decision cards:<br/>Decision summary<br/>Rationale<br/>Alternatives<br/>Confidence level"]
    
    REENTRY --> INVARIANTS["Key invariants<br/>Non-obvious coupling<br/>Gotchas<br/>Don't forget"]
```

### Section 1: Executive Summary

**Visual Treatment:** Hero depth (larger type 20-24px, subtle accent-tinted background, more padding)

**Content:**
- Core insight: Why these changes exist, what problem they solve
- Factual scope: X files, Y lines, Z new modules
- "Aha moment" clarity for readers scanning only this section

**Purpose:** Visual anchor that conveys essence of change, not just before/after

**Sources:** [prompts/diff-review.md:35]()

### Section 2: KPI Dashboard

**Content:**
- Quantitative metrics: lines added/removed, files changed, new modules, test counts
- Housekeeping indicators:
  - `CHANGELOG.md` updated: green (yes) / red (no) badge
  - Documentation status: green (up-to-date) / yellow (minor updates needed) / red (major gaps)

**Sources:** [prompts/diff-review.md:36]()

### Section 3: Module Architecture

**Content:**
- Mermaid dependency graph of current state (after changes)
- Shows how file structure changed
- Wrapped in `.mermaid-wrap` container

**Required Interactive Controls:**
- `+` / `-` / `reset` buttons
- `Ctrl+scroll` (or `Cmd+scroll` on macOS) zoom
- Click-and-drag panning with grab/grabbing cursors

Reference: [CSS Patterns Reference](#5.1) "Mermaid Zoom Controls"

**Sources:** [prompts/diff-review.md:37]()

### Section 4: Major Feature Comparisons

**Visual Treatment:** Side-by-side before/after panels for significant areas

**Content Areas:**
- UI changes
- Data flow modifications
- API surface changes
- Configuration updates
- Other domain-specific changes

**Overflow Protection Requirements:**
- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` on panels
- Never use `display: flex` on `<li>` elements (use absolute positioning for markers)

Reference: [Overflow Protection Techniques](#9.5)

**Sources:** [prompts/diff-review.md:38]()

### Section 5: Flow Diagrams

**Content:**
- Mermaid flowchart, sequence, or state diagrams
- New lifecycle/pipeline/interaction patterns introduced by changes
- Same zoom controls as Section 3

**Sources:** [prompts/diff-review.md:39]()

### Section 6: File Map

**Visual Treatment:** Compact, consider `<details>` collapsed by default

**Content:**
- Full file tree with color-coded indicators:
  - Green: new files
  - Blue: modified files
  - Red: deleted files
- Separates source files from test files

**Sources:** [prompts/diff-review.md:40]()

### Section 7: Test Coverage

**Content:**
- Before/after test file counts
- What's covered by tests (new features, modified logic)
- Gaps in coverage

**Sources:** [prompts/diff-review.md:41]()

### Section 8: Code Review

Structured analysis with left-border accent colors matching diff color language:

| Category | Border Color | Purpose | Required Behavior |
|----------|-------------|---------|-------------------|
| **Good** | Green | Solid choices, improvements, clean patterns | Reference specific files and line ranges |
| **Bad** | Red | Bugs, regressions, missing error handling, logic errors | Concrete issues only |
| **Ugly** | Amber | Tech debt, maintainability concerns, future problems | Subtle problems that work now |
| **Questions** | Blue | Anything unclear or needing author clarification | Non-blocking inquiries |

**Important:** If nothing to flag in a category, display "None found" rather than omitting the section.

**Sources:** [prompts/diff-review.md:42-47]()

### Section 9: Decision Log

Each significant design choice is presented as a styled card with:

**Card Structure:**
- **Decision:** One-line summary (e.g., "Promise-based deferred resolution instead of event emitters for cleanup signaling")
- **Rationale:** Why this approach—constraints, trade-offs, what it enables
- **Alternatives considered:** What was rejected and why (if recoverable)
- **Confidence level:** Source quality of rationale

**Confidence Level Visual Treatment:**

| Confidence | Left Border | Label | Source |
|-----------|-------------|-------|--------|
| **High** | Green | (no label) | Sourced from conversation/docs/commit messages |
| **Medium** | Blue | "inferred" | Inferred from code structure |
| **Low** | Amber | "rationale not recoverable—document before committing" | Couldn't recover reasoning |

Low-confidence cards are **cognitive debt hotspots**—the user should document the reasoning before committing.

**Sources:** [prompts/diff-review.md:48-53]()

### Section 10: Re-entry Context

**Visual Treatment:** Compact, consider `<details>` collapsed by default

**Content:**
- **Key invariants:** Assumptions the code relies on that aren't enforced by types/tests
- **Non-obvious coupling:** Files/behaviors connected in ways not visible from imports
- **Gotchas:** Things that would surprise someone modifying this code in two weeks
- **Don't forget:** Follow-up work (migration, config update, docs)

**Purpose:** "Note from present-you to future-you" for context-switching back to this work

**Sources:** [prompts/diff-review.md:54-58]()

---

## Visual Hierarchy Rules

The command applies specific depth tiers and layout treatments to create a scannable document:

### Hierarchy by Section Importance

```mermaid
flowchart TD
    VIEWPORT["Initial Viewport<br/>(above fold)"] --> HERO["Sections 1-3:<br/>Executive + KPI + Architecture"]
    
    HERO --> TREATMENT1["Hero Depth:<br/>20-24px type<br/>Accent-tinted background<br/>More padding"]
    
    VIEWPORT --> REF["Sections 6+:<br/>File Map, Re-entry, etc."]
    
    REF --> TREATMENT2["Flat or Recessed Depth:<br/>Compact layout<br/>Collapsible details<br/>Reference material feel"]
    
    MIDDLE["Sections 4-5:<br/>Features + Flows"] --> TREATMENT3["Flat Depth:<br/>Standard treatment<br/>No special emphasis"]
```

**Principle:** Top sections dominate viewport on load. Reference material (sections 6+) should feel lighter and more compact.

**Sources:** [prompts/diff-review.md:60]()

### Color Language Consistency

All visual treatments use diff-style color semantics:

| Semantic | Color | Usage |
|----------|-------|-------|
| **Removed / Before** | Red | Old state, deleted code |
| **Added / After** | Green | New state, added code |
| **Modified** | Yellow/Amber | Changed state, warnings |
| **Neutral Context** | Blue | Questions, informational |

**Sources:** [prompts/diff-review.md:64]()

---

## Optional Illustration Generation

If `surf-cli` is available on the system, the command can generate conceptual illustrations via Gemini and embed them as base64 data URIs.

### surf-cli Detection Flow

```mermaid
flowchart TD
    START["Deliver Phase"] --> CHECK["which surf"]
    
    CHECK -->|"Exit code 0"| AVAILABLE["surf-cli available"]
    CHECK -->|"Exit code 1"| SKIP["Skip image generation"]
    
    AVAILABLE --> DECIDE{Would image<br/>enhance page?}
    
    DECIDE -->|"Yes: hero banner or<br/>conceptual illustration"| GEN["surf gemini --generate-image"]
    DECIDE -->|"No: purely structural diff"| SKIP
    
    GEN --> ENCODE["Convert to base64 data URI"]
    ENCODE --> EMBED["Embed in HTML"]
    
    SKIP --> WRITE["Write HTML without images"]
    EMBED --> WRITE
    
    WRITE --> OPEN["Open in browser"]
```

**Decision Criteria for Image Generation:**
- Would a hero banner enhance the page's visual anchor?
- Does the change introduce a conceptual model worth illustrating?
- Skip if the diff is purely structural (dependency updates, config changes)

**Container Styles:** See [CSS Patterns Reference](#5.1) "Generated Images" section

**Sources:** [prompts/diff-review.md:62](), [README.md:50]()

---

## Integration with Workflow

The `/diff-review` command follows the standard 4-phase workflow defined in [The Four-Phase Workflow](#2.1):

### Workflow Integration Map

```mermaid
flowchart TD
    PROMPT["User: /diff-review abc123"] --> LOAD["Load visual-explainer skill"]
    
    LOAD --> THINK["Think Phase"]
    THINK --> AESTHETIC["Pick aesthetic direction<br/>(GitHub-diff-inspired)"]
    AESTHETIC --> PALETTE["Select palette<br/>(vary from previous diagrams)"]
    PALETTE --> FONTS["Choose typography<br/>(avoid Inter/Roboto/Arial)"]
    
    FONTS --> STRUCTURE["Structure Phase"]
    
    STRUCTURE --> READSKILL["Read SKILL.md"]
    READSKILL --> READREFS["Read references:<br/>css-patterns.md<br/>libraries.md<br/>responsive-nav.md"]
    
    READREFS --> SCOPE["Scope Detection:<br/>Parse abc123"]
    SCOPE --> GATHER["Data Gathering Phase:<br/>Execute git commands"]
    GATHER --> VERIFY["Verification Checkpoint:<br/>Generate fact sheet"]
    VERIFY --> SELECT["Select template:<br/>Route to mermaid-flowchart.html<br/>or data-table.html"]
    
    SELECT --> STYLE["Style Phase"]
    STYLE --> THEME["Apply light/dark theme<br/>CSS custom properties"]
    THEME --> DEPTH["Depth tiers:<br/>hero/elevated/flat/recessed"]
    DEPTH --> ANIM["Role-based animations"]
    ANIM --> OVERFLOW["Overflow protection"]
    
    OVERFLOW --> DELIVER["Deliver Phase"]
    DELIVER --> SURFCHECK["Check surf-cli availability"]
    SURFCHECK --> GENERATE["Generate 10-section HTML"]
    GENERATE --> WRITE["Write to ~/.agent/diagrams/"]
    WRITE --> OPEN["Open in browser"]
    OPEN --> NOTIFY["Show file path"]
```

**Key Differences from `/generate-web-diagram`:**
- **Think Phase:** Constrained to GitHub-diff-inspired aesthetic rather than full 9-direction choice
- **Structure Phase:** Adds scope detection, data gathering, and verification checkpoint before template selection
- **Output:** Fixed 10-section structure rather than flexible content

**Sources:** [prompts/diff-review.md:4-6](), [README.md:54]()

---

## Output File Location

All generated HTML files are written to `~/.agent/diagrams/` with automatic filename generation:

```
~/.agent/diagrams/diff-review-{timestamp}.html
~/.agent/diagrams/diff-review-abc123-{timestamp}.html  # if commit hash provided
~/.agent/diagrams/diff-review-pr42-{timestamp}.html    # if PR number provided
```

The file is automatically opened in the default browser via `open` (macOS) or `xdg-open` (Linux). The file path is displayed to the user for future reference.

**Sources:** [prompts/diff-review.md:64](), [README.md:54]()

---

## Command Invocation Examples

### Example 1: Review Changes Against main

```
/diff-review
```

Compares working tree (including uncommitted changes) against `main` branch. Produces 10-section HTML with architecture comparison, KPI dashboard, and decision log.

### Example 2: Review Specific Commit

```
/diff-review abc1234
```

Analyzes single commit `abc1234` using `git show`. Useful for reviewing completed work or investigating historical changes.

### Example 3: Review Uncommitted Changes Only

```
/diff-review HEAD
```

Uses `git diff` + `git diff --staged` to show only uncommitted changes. Excludes committed work on current branch.

### Example 4: Review Pull Request

```
/diff-review #42
```

Requires `gh` CLI. Fetches PR diff via `gh pr diff 42` and generates review. Includes PR description in decision rationale reconstruction.

### Example 5: Review Commit Range

```
/diff-review v1.0.0..v2.0.0
```

Compares two tags/commits to understand cumulative changes across releases.

**Sources:** [prompts/diff-review.md:8-14](), [README.md:66-73]()

---

# Page: /plan-review

# /plan-review

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/plan-review.md](prompts/plan-review.md)

</details>



## Purpose and Scope

The `/plan-review` command generates a visual HTML comparison between a proposed implementation plan and the current codebase. It performs cross-reference verification, blast radius analysis, and risk assessment to identify gaps, discrepancies, and cognitive complexity before implementation begins. The command produces a 9-section HTML document with current vs. planned architecture diagrams, change-by-change breakdowns, and risk cards.

For general diagram generation without plan validation, see [/generate-web-diagram](#4.1). For reviewing actual code changes (commits/branches), see [/diff-review](#4.2). For broader project context recovery, see [/project-recap](#4.4).

**Sources:** [prompts/plan-review.md:1-4](), [README.md:77-81]()

## Command Syntax

```bash
/plan-review <plan-file-path> [codebase-directory]
```

**Parameters:**
- `plan-file-path` (required): Path to a markdown plan, spec, or RFC document
- `codebase-directory` (optional): Root directory of the codebase to validate against. Defaults to current working directory if omitted.

**Examples:**
```bash
/plan-review ~/docs/refactor-plan.md
/plan-review specs/auth-redesign.md ~/projects/backend
```

**Output location:** `~/.agent/diagrams/<generated-filename>.html`, automatically opened in browser.

**Sources:** [prompts/plan-review.md:8-10](), [README.md:77-81]()

## Data Gathering Phase

The command executes a 4-step data gathering phase before generating any HTML. This phase reads both the plan document and the actual codebase to establish a verified fact base.

### Four-Step Process

```mermaid
graph TD
    START["Command invocation:<br/>/plan-review $1 $2"]
    
    STEP1["Step 1: Read Plan File<br/>Extract:<br/>- Problem statement<br/>- Proposed changes<br/>- Rejected alternatives<br/>- Scope boundaries"]
    
    STEP2["Step 2: Read Referenced Files<br/>- All files mentioned in plan<br/>- Files that import those files<br/>- Ripple effects"]
    
    STEP3["Step 3: Map Blast Radius<br/>grep for import paths<br/>Find .test.* / .spec.* files<br/>Identify config/type/schema deps<br/>Identify public API surface"]
    
    STEP4["Step 4: Cross-Reference<br/>Verify file/function/type existence<br/>Match behavior descriptions<br/>Check structural assumptions"]
    
    CHECKPOINT["Verification Checkpoint"]
    
    START --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> CHECKPOINT
    
    STEP1 -.reads.-> PLANFILE[Plan markdown file]
    STEP2 -.reads.-> CODEFILE1[Referenced source files]
    STEP2 -.reads.-> CODEFILE2[Dependent source files]
    STEP3 -.executes.-> GREP[grep import paths]
    STEP3 -.searches.-> TESTFILES[Test files]
    STEP3 -.searches.-> CONFIGS[Config/schema files]
    STEP4 -.verifies.-> EXISTENCE[File/function/type exists]
    STEP4 -.verifies.-> BEHAVIOR[Behavior matches description]
```

**Sources:** [prompts/plan-review.md:12-32]()

### Step 1: Plan File Extraction

Reads the plan file in full and extracts:

| Extracted Element | Purpose |
|-------------------|---------|
| Problem statement and motivation | Provides context for section 1 (Plan Summary) |
| Proposed changes (files to modify/create/delete) | Drives sections 2 (Impact Dashboard) and 5 (Change-by-change Breakdown) |
| Rejected alternatives and reasoning | Populates rationale fields in section 5 and informs section 8 (Plan Review) |
| Explicit scope boundaries or non-goals | Used to identify out-of-scope ripple effects in section 6 |

**Sources:** [prompts/plan-review.md:14-18]()

### Step 2: File Reading

For each file mentioned in the plan:
1. Reads the current version in full (entire file content)
2. Identifies files that import or depend on those files using grep
3. Reads dependent files to capture ripple effects not mentioned in plan

This step ensures the system has actual code to compare against plan descriptions, not just plan assertions.

**Sources:** [prompts/plan-review.md:20]()

### Step 3: Blast Radius Mapping

Constructs a dependency graph by searching the codebase:

```mermaid
graph LR
    PLAN["Files mentioned in plan"]
    
    IMPORT["grep for import paths<br/>Identifies importers"]
    TEST["Search for .test.* / .spec.*<br/>Identifies test files"]
    CONFIG["Search config/types/schemas<br/>Identifies contracts"]
    API["Identify public exports<br/>Identifies API surface"]
    
    CALLERS["Callers & importers"]
    TESTCOV["Test coverage"]
    CONTRACTS["Type/config dependencies"]
    PUBLIC["Public API changes"]
    
    PLAN --> IMPORT
    PLAN --> TEST
    PLAN --> CONFIG
    PLAN --> API
    
    IMPORT --> CALLERS
    TEST --> TESTCOV
    CONFIG --> CONTRACTS
    API --> PUBLIC
```

This mapping identifies code the plan may not explicitly mention but will be affected by the changes. Results populate section 6 (Dependency & Ripple Analysis).

**Sources:** [prompts/plan-review.md:22-26]()

### Step 4: Cross-Reference Verification

For each change the plan proposes, the system verifies three critical assertions:

1. **Existence verification**: Does the file/function/type the plan references actually exist in the current codebase?
2. **Behavior verification**: Does the plan's description of current behavior match what the code actually does?
3. **Assumption verification**: Are there implicit assumptions about code structure that don't hold in reality?

Discrepancies are flagged in section 5 (Change-by-change Breakdown) and section 8 (Plan Review - Bad category).

**Sources:** [prompts/plan-review.md:28-31]()

## Verification Checkpoint

Before HTML generation begins, the system produces a structured **fact sheet** that catalogs every claim that will appear in the review. This checkpoint prevents hallucination and ensures factual accuracy.

### Fact Sheet Structure

```mermaid
graph TB
    GATHER["Data Gathering Phase<br/>Complete"]
    
    EXTRACT["Extract All Claims"]
    
    QUANT["Quantitative Claims:<br/>File counts<br/>Line estimates<br/>Function counts<br/>Test counts"]
    
    NAMES["Code Entity Names:<br/>Functions<br/>Types<br/>Modules<br/>From plan & codebase"]
    
    BEHAVIOR["Behavior Descriptions:<br/>Current behavior<br/>Proposed behavior<br/>Differences"]
    
    VERIFY["Verify Each Claim"]
    
    CITE["Add Source Citation:<br/>Plan section<br/>File:line reference"]
    
    CLASSIFY["Classify Result:<br/>✓ Confirmed - matches code<br/>⚠️ Corrected - plan was wrong<br/>❌ Unverifiable - can't check"]
    
    FACTSHEET["Fact Sheet:<br/>Source of Truth"]
    
    HTML["HTML Generation<br/>Must use Fact Sheet<br/>Cannot deviate"]
    
    GATHER --> EXTRACT
    EXTRACT --> QUANT
    EXTRACT --> NAMES
    EXTRACT --> BEHAVIOR
    
    QUANT --> VERIFY
    NAMES --> VERIFY
    BEHAVIOR --> VERIFY
    
    VERIFY --> CITE
    CITE --> CLASSIFY
    CLASSIFY --> FACTSHEET
    FACTSHEET --> HTML
```

**Sources:** [prompts/plan-review.md:33-38]()

### Claim Categories

| Claim Type | Examples | Verification Method |
|------------|----------|---------------------|
| Quantitative figures | "Modifies 12 files", "Adds ~200 lines", "3 new test files" | Count actual files/lines in plan and codebase |
| Function/type/module names | `processPayment()`, `UserAuthToken`, `auth/middleware` | Check existence in codebase via file search or grep |
| Current behavior descriptions | "Currently authenticates via session cookies" | Read actual implementation code |
| Proposed behavior descriptions | "Will authenticate via JWT tokens" | Extract from plan document |
| Structural assertions | "The handler imports from `utils/validation`" | Verify import statements in actual file |

**Classification rules:**
- **Confirmed**: Claim matches code/plan exactly
- **Corrected**: Claim was inaccurate and has been corrected with actual data
- **Unverifiable**: Cannot be verified from available files (marked as "uncertain" in output rather than omitted)

The fact sheet becomes the single source of truth during HTML generation. The system must not make any assertion that does not appear in the fact sheet.

**Sources:** [prompts/plan-review.md:33-38]()

## Output Structure

The command generates a self-contained HTML file with 9 sections. Each section serves a distinct purpose in the plan validation workflow.

### Section Overview

```mermaid
graph TD
    S1["1. Plan Summary<br/>Hero depth<br/>Problem + approach intuition"]
    S2["2. Impact Dashboard<br/>Elevated depth<br/>Files/lines/tests metrics"]
    S3["3. Current Architecture<br/>Elevated depth<br/>Mermaid diagram + zoom controls"]
    S4["4. Planned Architecture<br/>Elevated depth<br/>Mermaid diagram + zoom controls<br/>Matching layout to Section 3"]
    S5["5. Change-by-change Breakdown<br/>Flat depth<br/>Side-by-side current vs planned<br/>Rationale extraction"]
    S6["6. Dependency & Ripple Analysis<br/>Flat/recessed depth<br/>Collapsible details<br/>Color-coded coverage"]
    S7["7. Risk Assessment<br/>Flat depth<br/>Styled cards by severity"]
    S8["8. Plan Review<br/>Flat depth<br/>Good/Bad/Ugly/Questions"]
    S9["9. Understanding Gaps<br/>Recessed depth<br/>Rationale gaps + cognitive complexity rollup"]
    
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> S9
```

**Visual hierarchy:** Sections 1-4 dominate the viewport on load (hero/elevated depth). Sections 6-9 are reference material with lighter visual weight (flat/recessed depth, optional `<details>` collapsing).

**Sources:** [prompts/plan-review.md:40-78]()

### Section 1: Plan Summary

**Visual treatment:** Hero depth (20-24px type, accent-tinted background, more padding than other sections)

**Content:**
- **Intuition first**: What problem does this plan solve? What's the core insight behind the approach?
- **Scope metrics**: File counts, estimated change scale, new modules/tests planned
- **Design goal**: A reader who only sees this section should understand the plan's essence

**Purpose:** Provides the "why" and "what" at a glance before technical details. Serves as the visual anchor for the entire page.

**Sources:** [prompts/plan-review.md:42]()

### Section 2: Impact Dashboard

**Visual treatment:** Elevated depth

**Metrics displayed:**

| Metric | Source |
|--------|--------|
| Files to modify | Extracted from plan + verified against codebase |
| Files to create | Extracted from plan |
| Files to delete | Extracted from plan |
| Estimated lines added/removed | Calculated from plan or estimated based on scope |
| New test files planned | Extracted from plan |
| Dependencies affected | From blast radius mapping (Step 3) |

**Completeness indicators:**

| Indicator | States | Meaning |
|-----------|--------|---------|
| Tests coverage | Green / Red | Plan explicitly addresses tests / Plan omits test changes |
| Docs updates | Green / Yellow / Red | Plan includes docs / Mentions but vague / Omits entirely |
| Migration/Rollback | Green / Grey (N/A) | Plan includes rollback strategy / Not applicable for this change |

**Sources:** [prompts/plan-review.md:44]()

### Section 3: Current Architecture

**Visual treatment:** Elevated depth, Mermaid diagram with mandatory zoom controls

**Content:** Mermaid diagram showing how the affected subsystem works today. Focus only on parts the plan touches (not entire codebase). Shows:
- Data flow paths
- Dependencies between modules
- Call paths that will change

**Required interactive controls:**
- `+/-/reset` buttons for zoom
- `Ctrl+scroll` or `Cmd+scroll` for zoom
- Click-and-drag panning with `grab`/`grabbing` cursors
- Wrapped in `.mermaid-wrap` container

**Design constraint:** Must use same node names and layout direction as Section 4 (Planned Architecture) to make visual diff obvious.

**Pattern reference:** See [css-patterns.md](#5.1) "Mermaid Zoom Controls" section.

**Sources:** [prompts/plan-review.md:46]()

### Section 4: Planned Architecture

**Visual treatment:** Elevated depth, Mermaid diagram with mandatory zoom controls (same as Section 3)

**Content:** Mermaid diagram showing how the subsystem will work after plan implementation. Uses identical node names and layout direction as Section 3 to emphasize differences.

**Visual differentiation:**
- New nodes: Glow or accent border
- Removed nodes: Strikethrough or reduced opacity
- Changed edges: Different stroke color

**Purpose:** Creates a side-by-side visual comparison (current vs. planned) that reveals structural changes at a glance.

**Sources:** [prompts/plan-review.md:48]()

### Section 5: Change-by-change Breakdown

**Visual treatment:** Flat depth, side-by-side panels with overflow protection

**Structure for each change:**

```mermaid
graph LR
    CHANGE["Change N"]
    
    LEFT["Left Panel: Current<br/>- What code does now<br/>- Function signatures<br/>- Relevant snippets"]
    
    RIGHT["Right Panel: Planned<br/>- What plan proposes<br/>- Plan's code examples<br/>- New behavior"]
    
    RATIONALE["Below panels: Rationale<br/>- Why this approach<br/>- Rejected alternatives<br/>- Inline justifications<br/>- Flag if missing"]
    
    DISCREP["Discrepancy flags<br/>If plan description ≠ actual code"]
    
    CHANGE --> LEFT
    CHANGE --> RIGHT
    LEFT --> RATIONALE
    RIGHT --> RATIONALE
    RATIONALE --> DISCREP
```

**Overflow protection rules (critical for grid/flex layouts):**
- Apply `min-width: 0` on all grid/flex children
- Apply `overflow-wrap: break-word` on panels
- Never use `display: flex` on `<li>` for marker characters
- Use absolute positioning for list markers instead

**Cognitive debt detection:** Flags changes where plan says *what* to do but not *why* (pre-implementation cognitive debt). These are tracked and rolled up in Section 9.

**Sources:** [prompts/plan-review.md:50-54](), [prompts/plan-review.md:63]()

### Section 6: Dependency & Ripple Analysis

**Visual treatment:** Compact, flat/recessed depth, consider `<details>` collapsed by default for pages with many sections

**Content:** Table or Mermaid graph showing:
- What code depends on files being changed
- Callers and importers from blast radius mapping
- Downstream effects plan may not explicitly address

**Color-coding scheme:**

| Color | Meaning |
|-------|---------|
| Green | Covered by plan - explicitly mentioned and addressed |
| Amber | Not mentioned but likely affected - requires attention |
| Red | Definitely missed - plan does not address this dependency |

**Purpose:** Surfaces ripple effects that the plan author may have overlooked, preventing integration issues during implementation.

**Sources:** [prompts/plan-review.md:56]()

### Section 7: Risk Assessment

**Visual treatment:** Flat depth, styled cards with severity indicators

**Risk categories:**

| Risk Type | Description | Example |
|-----------|-------------|---------|
| Edge cases | Scenarios plan doesn't address | "What happens if user has no email?" |
| Assumptions | Claims about codebase requiring verification | "Assumes all handlers use async/await" |
| Ordering risks | Changes requiring specific sequence | "Must migrate data before schema change" |
| Rollback complexity | Difficulty of reverting changes | "Migration is one-way, no automated rollback" |
| Cognitive complexity | Non-obvious coupling, action-at-a-distance, implicit contracts | "New middleware execution order depends on registration sequence not visible in code" |

**Cognitive complexity specifics:**
- Distinct from bug risk (these are "you'll forget how this works in a month" risks)
- Each flag includes mitigation suggestion (e.g., "add comment explaining ordering requirement", "consider runtime assertion validating invariant")
- Cognitive complexity about specific code patterns belongs here
- Broader plan-level concerns (overengineering, lock-in, maintenance burden) belong in Section 8 Ugly category

**Severity indicators:** Low / Medium / High

**Sources:** [prompts/plan-review.md:58-64]()

### Section 8: Plan Review

**Visual treatment:** Flat depth, styled cards with colored left-border accents

**Four-category structured analysis:**

| Category | Accent Color | Content |
|----------|--------------|---------|
| Good | Green | Solid design decisions, correct tradeoffs, things plan gets right |
| Bad | Red | Gaps in plan, missing files, unaddressed edge cases, incorrect assumptions |
| Ugly | Amber | Subtle concerns, introduced complexity, maintenance burden, scale problems |
| Questions | Blue | Ambiguities needing plan author's clarification before implementation |

**Requirements:**
- Each item must reference specific plan sections and code files
- If nothing to flag in a category, display "None found" rather than omitting the section
- Bad items should cite discrepancies found in Step 4 (Cross-Reference Verification)

**Sources:** [prompts/plan-review.md:66-71]()

### Section 9: Understanding Gaps

**Visual treatment:** Recessed depth, closing dashboard

**Content:** Rollup of cognitive debt indicators from earlier sections:

1. **Rationale gap count:**
   - Changes with clear rationale vs. missing rationale
   - Visual bar chart or progress indicator
   - Sources from Section 5 cognitive debt flags

2. **Cognitive complexity flags:**
   - List with severity indicators
   - Sources from Section 7 cognitive complexity risks

3. **Explicit recommendations:**
   - Actionable items to address before implementation
   - Example: "Before implementing, document rationale for changes X and Y—plan doesn't explain why these approaches were chosen"

**Purpose:** Makes cognitive debt visible *before* work starts, when it's cheapest to address. Prevents future maintenance burden.

**Sources:** [prompts/plan-review.md:72-76]()

## Complete Workflow

```mermaid
stateDiagram-v2
    [*] --> ParseInput
    
    state ParseInput {
        [*] --> ValidateArgs
        ValidateArgs --> ExtractPlanPath
        ValidateArgs --> ExtractCodebasePath
        ExtractPlanPath --> [*]
        ExtractCodebasePath --> [*]
    }
    
    ParseInput --> DataGathering
    
    state DataGathering {
        [*] --> ReadPlan
        ReadPlan --> ReadReferencedFiles
        ReadReferencedFiles --> MapBlastRadius
        MapBlastRadius --> CrossReference
        CrossReference --> [*]
        
        note right of ReadPlan
            Extract problem statement,
            changes, alternatives,
            scope boundaries
        end note
        
        note right of MapBlastRadius
            grep imports, find tests,
            identify configs/schemas,
            map public API surface
        end note
    }
    
    DataGathering --> VerificationCheckpoint
    
    state VerificationCheckpoint {
        [*] --> ExtractClaims
        ExtractClaims --> VerifyQuantitative
        ExtractClaims --> VerifyNames
        ExtractClaims --> VerifyBehavior
        
        VerifyQuantitative --> ClassifyClaims
        VerifyNames --> ClassifyClaims
        VerifyBehavior --> ClassifyClaims
        
        ClassifyClaims --> BuildFactSheet
        BuildFactSheet --> [*]
        
        note right of ClassifyClaims
            ✓ Confirmed
            ⚠️ Corrected
            ❌ Unverifiable
        end note
    }
    
    VerificationCheckpoint --> ReadReferences
    
    state ReadReferences {
        [*] --> ReadSKILL
        ReadSKILL --> ReadCSSPatterns
        ReadSKILL --> ReadLibraries
        ReadSKILL --> ReadResponsiveNav
        ReadCSSPatterns --> [*]
        ReadLibraries --> [*]
        ReadResponsiveNav --> [*]
    }
    
    ReadReferences --> SelectAesthetic
    
    state SelectAesthetic {
        [*] --> PickDirection
        PickDirection --> ChooseTemplate
        ChooseTemplate --> [*]
        
        note right of PickDirection
            Blueprint/editorial preferred
            for current vs. planned panels
        end note
    }
    
    SelectAesthetic --> Generate9Sections
    
    state Generate9Sections {
        [*] --> Sec1PlanSummary
        Sec1PlanSummary --> Sec2ImpactDashboard
        Sec2ImpactDashboard --> Sec3CurrentArch
        Sec3CurrentArch --> Sec4PlannedArch
        Sec4PlannedArch --> Sec5ChangeBreakdown
        Sec5ChangeBreakdown --> Sec6DependencyRipple
        Sec6DependencyRipple --> Sec7RiskAssessment
        Sec7RiskAssessment --> Sec8PlanReview
        Sec8PlanReview --> Sec9UnderstandingGaps
        Sec9UnderstandingGaps --> [*]
    }
    
    Generate9Sections --> CheckSurf
    
    state CheckSurf {
        [*] --> SurfAvailable
        SurfAvailable --> GenerateImage: yes
        SurfAvailable --> SkipImage: no
        GenerateImage --> EmbedBase64
        EmbedBase64 --> [*]
        SkipImage --> [*]
    }
    
    CheckSurf --> WriteHTML
    
    state WriteHTML {
        [*] --> WriteFile
        WriteFile --> SaveToDiagrams
        SaveToDiagrams --> [*]
        
        note right of SaveToDiagrams
            ~/.agent/diagrams/
        end note
    }
    
    WriteHTML --> OpenBrowser
    OpenBrowser --> NotifyUser
    NotifyUser --> [*]
```

**Sources:** [prompts/plan-review.md:1-86](), [README.md:86-101]()

## Visual Design Requirements

### Current vs. Planned Visual Language

The page uses a consistent color language throughout:

| Element Type | Color Treatment |
|--------------|-----------------|
| Current state | Blue / Neutral tones |
| Planned additions | Green / Purple accents |
| Areas of concern | Amber warnings |
| Gaps or risks | Red alerts |

**Sources:** [prompts/plan-review.md:82]()

### Depth Tier Hierarchy

| Section Range | Depth Tier | Visual Weight |
|---------------|------------|---------------|
| Section 1 | Hero | 20-24px type, accent background, dominant viewport presence |
| Sections 2-4 | Elevated | Cards with shadows, prominent but not hero |
| Sections 5-8 | Flat | Standard card treatment, even with page background |
| Section 9 | Recessed | Subdued, closing material |

**Pattern reference:** See [CSS Patterns Reference](#5.1) for depth tier implementation details.

**Sources:** [prompts/plan-review.md:78]()

### Responsive Navigation

All multi-section outputs include responsive section navigation:
- **Desktop:** Sticky sidebar TOC with scroll spy
- **Mobile:** Horizontal scrollable bar at top

**Pattern reference:** See [Responsive Navigation Pattern](#5.3) for IntersectionObserver implementation.

**Sources:** [prompts/plan-review.md:82]()

## Optional Features

### AI Illustration Generation

If `surf` CLI is available (checked via `which surf`), the system can generate conceptual illustrations of the planned system using:

```bash
surf gemini --generate-image
```

**Embedding:** Images are embedded as base64 data URIs to maintain self-contained HTML output.

**When to generate:** When visual representation would help reader understand the planned system (particularly for architectural changes, not purely structural refactors).

**Fallback behavior:** If `surf` is not available, generation proceeds without illustrations. No error or warning shown.

**Pattern reference:** See [css-patterns.md](#5.1) "Generated Images" section for container styles.

**Sources:** [prompts/plan-review.md:80](), [README.md:50]()

## Related Commands

- [/generate-web-diagram](#4.1) - General-purpose diagram generation without plan validation
- [/diff-review](#4.2) - Visual review of actual code changes (git diffs)
- [/project-recap](#4.4) - Context recovery for returning to a project
- [/fact-check](#4.5) - Verify accuracy of existing review documents

**Sources:** [README.md:58-64]()

---

# Page: /project-recap

# /project-recap

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/project-recap.md](prompts/project-recap.md)

</details>



This document describes the `/project-recap` slash command, which generates a comprehensive visual HTML recap of a project's current state, recent decisions, and cognitive debt hotspots. The command is designed for context-switching scenarios—rebuilding mental models after days or weeks away from a project.

For general-purpose diagram generation, see [/generate-web-diagram](#4.1). For git-based code review, see [/diff-review](#4.2). For comparing plans against codebases, see [/plan-review](#4.3). For verification of existing documents, see [/fact-check](#4.5).

## Command Purpose and Scope

The `/project-recap` command addresses the cognitive debt problem: when returning to a project after time away, developers must reconstruct mental context about system architecture, recent decisions, active work, and areas of complexity. This command automates context reconstruction by scanning git history, project files, progress documents, and TODO comments to produce an 8-section HTML page that serves as a "snapshot" of the project state.

Unlike `/diff-review` (which compares two git states) or `/plan-review` (which validates plans against code), `/project-recap` focuses on understanding the *current* state and recent trajectory of a project within a specified time window.

**Sources:** [prompts/project-recap.md:1-4](), [README.md:63-64](), [README.md:83-84]()

## Command Invocation Syntax

```bash
/project-recap                  # Default: 2 weeks
/project-recap 2w               # 2 weeks  
/project-recap 30d              # 30 days
/project-recap 3m               # 3 months
/project-recap <freeform text>  # Custom context (uses default window)
```

The command accepts an optional time window parameter that determines the git history recency filter. The system parses shorthand formats (`2w`, `30d`, `3m`) into git's `--since` format (`"2 weeks ago"`, `"30 days ago"`, `"3 months ago"`). If the parameter doesn't match a time pattern, it's treated as freeform context for the generation, and the default 2-week window is used.

**Sources:** [prompts/project-recap.md:8-11]()

## Time Window Parsing Logic

```mermaid
graph TD
    INPUT["User Input: $1"]
    CHECK{"Matches time pattern?"}
    PARSE["Parse to git --since format"]
    DEFAULT["Use default: 2 weeks"]
    CONTEXT["Treat as freeform context"]
    
    INPUT --> CHECK
    CHECK -->|"2w, 30d, 3m"| PARSE
    CHECK -->|"No match"| CONTEXT
    CONTEXT --> DEFAULT
    
    PARSE --> SINCE["--since='2 weeks ago'<br/>--since='30 days ago'<br/>--since='3 months ago'"]
    DEFAULT --> SINCE
    
    SINCE --> GITLOG["git log --since=<value>"]
```

**Diagram: Time Window Parameter Resolution**

The system uses regex matching to identify time patterns. Valid formats include number + unit combinations where unit is `w` (weeks), `d` (days), or `m` (months). The parsing occurs before data gathering begins.

**Sources:** [prompts/project-recap.md:8-11]()

## Data Gathering Phase

The command executes five sequential data gathering steps before entering the verification checkpoint. Each step targets a specific aspect of project understanding:

```mermaid
graph TB
    START["Command Invocation"]
    
    subgraph GATHER["Data Gathering Phase"]
        STEP1["1. Project Identity<br/>README.md, package.json/<br/>Cargo.toml/pyproject.toml/<br/>go.mod, top-level structure"]
        STEP2["2. Recent Activity<br/>git log --oneline --since=<br/>git log --stat --since=<br/>git shortlog -sn --since="]
        STEP3["3. Current State<br/>git status<br/>git branch --no-merged<br/>TODO/FIXME comments<br/>progress.md files"]
        STEP4["4. Decision Context<br/>commit messages<br/>conversation history<br/>plan docs, RFCs, ADRs"]
        STEP5["5. Architecture Scan<br/>entry points, public API,<br/>frequently changed files"]
    end
    
    VERIFY["Verification Checkpoint"]
    GENERATE["HTML Generation"]
    
    START --> STEP1
    STEP1 --> STEP2
    STEP2 --> STEP3
    STEP3 --> STEP4
    STEP4 --> STEP5
    STEP5 --> VERIFY
    VERIFY --> GENERATE
```

**Diagram: Five-Step Data Gathering Pipeline**

### Step 1: Project Identity

Reads project metadata files to establish project name, version, description, and dependency tree. The system checks for multiple manifest formats in this priority order:

| File Type | Purpose |
|-----------|---------|
| `README.md` | Project description and overview |
| `CHANGELOG.md` | Version history |
| `package.json` | Node.js projects |
| `Cargo.toml` | Rust projects |
| `pyproject.toml` | Python projects |
| `go.mod` | Go projects |

The file tree scan identifies top-level directory structure to understand module organization.

**Sources:** [prompts/project-recap.md:15]()

### Step 2: Recent Activity

Executes three git commands to build activity profile:

```bash
git log --oneline --since="<window>"
git log --stat --since="<window>"  
git shortlog -sn --since="<window>"
```

The first command provides commit history, the second shows file-level change scope, and the third identifies contributor activity. The system analyzes which directories and files were most frequently modified.

**Sources:** [prompts/project-recap.md:17]()

### Step 3: Current State

Checks for uncommitted changes and stale branches:

```bash
git status
git branch --no-merged
```

Additionally scans recently changed files for `TODO` and `FIXME` comments. Looks for progress tracking documents in standard locations:
- `~/.agent/memory/{project}/progress.md`
- `~/.pi/agent/memory/{project}/progress.md`
- `.pi/todos/`

**Sources:** [prompts/project-recap.md:19]()

### Step 4: Decision Context

Mines commit messages for rationale keywords. If running in the same conversation session as recent development work, extracts decision context from conversation history. Reads any plan documents (RFCs, ADRs) found in the project directory.

**Sources:** [prompts/project-recap.md:22]()

### Step 5: Architecture Scan

Reads key source files to understand module structure and dependencies. Prioritizes:
- Application entry points (`main.rs`, `index.js`, `__main__.py`)
- Public API surfaces (`lib.rs`, `index.ts`, `__init__.py`)
- Files with highest change frequency from Step 2 analysis

This scan provides semantic understanding, not just file listing.

**Sources:** [prompts/project-recap.md:24]()

## Verification Checkpoint

Before HTML generation, the system produces a structured fact sheet documenting every claim that will appear in the recap. This checkpoint prevents hallucination and ensures factual accuracy.

The fact sheet must include:

| Claim Type | Examples | Verification Method |
|------------|----------|---------------------|
| Quantitative figures | Commit counts, file counts, line counts, branch counts | Re-run git commands |
| Code entities | Module names, function names, type names | Read source files |
| Behavior descriptions | "Module X calls Y", "Function Z validates input" | Check function bodies |
| Architecture assertions | "Service A depends on B" | Trace imports/dependencies |

Each claim requires source citation: the git command output that produced it, or the `file:line` reference where it was read. Claims that cannot be verified must be marked as "uncertain" rather than stated as fact. The fact sheet becomes the single source of truth during HTML generation—no deviation is permitted.

**Sources:** [prompts/project-recap.md:25-30]()

## Eight-Section Output Structure

The generated HTML page consists of eight sections, each with specific content requirements and visual treatments:

```mermaid
graph TB
    HERO["Optional: surf-cli Hero Image<br/>16:9 aspect ratio<br/>base64 data URI"]
    
    S1["1. Project Identity<br/>Current-state summary<br/>version, dependencies, elevator pitch"]
    S2["2. Architecture Snapshot<br/>Mermaid diagram<br/>zoom controls required<br/>hero depth treatment"]
    S3["3. Recent Activity<br/>Narrative grouped by theme<br/>timeline visualization"]
    S4["4. Decision Log<br/>what/why/alternatives<br/>highest-value section"]
    S5["5. State of Things<br/>KPI card pattern<br/>working/in-progress/broken/blocked"]
    S6["6. Mental Model Essentials<br/>invariants, coupling, gotchas<br/>naming conventions"]
    S7["7. Cognitive Debt Hotspots<br/>amber-tinted cards<br/>severity indicators"]
    S8["8. Next Steps<br/>inferred from trajectory<br/>explicit from progress docs"]
    
    OUTPUT["~/.agent/diagrams/<br/>filename.html"]
    BROWSER["Auto-open in browser"]
    
    HERO -.optional.-> S1
    S1 --> S2
    S2 --> S3
    S3 --> S4
    S4 --> S5
    S5 --> S6
    S6 --> S7
    S7 --> S8
    S8 --> OUTPUT
    OUTPUT --> BROWSER
    
    CSS[".hero-img-wrap<br/>.mermaid-wrap<br/>KPI cards<br/>amber severity borders"]
    CSS -.styling.-> S2
    CSS -.styling.-> S5
    CSS -.styling.-> S7
```

**Diagram: Output Section Flow and Dependencies**

### Section 1: Project Identity

Not a README regurgitation. A *current-state* summary answering:
- What does this project do?
- Who uses it?
- What development stage is it at? (early dev, stable, shipping features)
- What version is it at?
- What are the key dependencies?
- One-sentence elevator pitch for someone who forgot the project context.

**Sources:** [prompts/project-recap.md:35]()

### Section 2: Architecture Snapshot (Visual Anchor)

Mermaid diagram showing system modules as they exist today. Focuses on conceptual modules and relationships, not individual files. Node labels describe *what modules do*, not just file names.

**Visual Treatment:** Hero depth elevation—this section is the visual anchor for the entire page. Uses:
- `.mermaid-wrap` container
- Elevated depth tier (larger shadows)
- Larger padding
- Subtle accent-tinted background
- **Mandatory zoom controls:**
  - `+/-/reset` buttons
  - `Ctrl/Cmd+scroll` zoom
  - Click-and-drag panning with `grab`/`grabbing` cursors

See [CSS Patterns Reference](#5.1) for full `.mermaid-wrap` pattern implementation.

**Sources:** [prompts/project-recap.md:36]()

### Section 3: Recent Activity

Not raw git log output. Human-readable narrative grouped by theme:
- Feature work
- Bug fixes
- Refactors
- Infrastructure changes

Includes timeline visualization with most significant changes highlighted. Each theme gets a one-sentence summary of what happened and why it mattered.

**Sources:** [prompts/project-recap.md:37]()

### Section 4: Decision Log

Key design decisions from the time window. Extracted from commit messages, conversation history, plan docs, and progress docs. 

Each entry documents:
- **What was decided**
- **Why** (rationale)
- **What was considered** (alternatives)

This section fights cognitive debt by preserving reasoning that evaporates first.

**Sources:** [prompts/project-recap.md:38]()

### Section 5: State of Things

Dashboard using KPI card pattern from `css-patterns.md`. Large hero numbers with color-coded trend indicators for:

| Status | Meaning | Count Method |
|--------|---------|--------------|
| **Working** | Stable, shipped, tested | Features with passing tests |
| **In Progress** | Uncommitted work, open branches, active TODOs | `git status` + TODO comments |
| **Broken** | Known bugs, failing tests, tech debt | TODO/FIXME comments marked as bugs |
| **Blocked** | Waiting on external input, dependencies, decisions | Explicit "blocked" markers in comments |

**Visual Treatment:** KPI card pattern with large hero numbers and trend indicators.

**Sources:** [prompts/project-recap.md:39-43]()

### Section 6: Mental Model Essentials

The 5-10 things a developer must hold in memory to work effectively:

- **Key invariants and contracts**: What must always be true
- **Non-obvious coupling**: Connections not evident from file tree
- **Gotchas**: Common mistakes, easy-to-forget requirements, silent failure modes
- **Naming conventions**: Patterns the codebase follows

**Sources:** [prompts/project-recap.md:44-48]()

### Section 7: Cognitive Debt Hotspots

Areas where understanding is weakest. Each hotspot includes severity indicator and concrete suggestion.

**Visual Treatment:** Amber-tinted cards with colored left border indicating severity:
- Red border: High severity
- Amber border: Medium severity  
- Blue border: Low severity

Example hotspots:
- Code changed recently but lacking documented rationale
- Complex modules without tests
- Areas with overlapping changes from multiple developers
- Frequently modified files that are poorly understood

Each entry includes actionable suggestion: *"Add doc comment to `buildCoordinationInstructions` explaining the 4 coordination levels—this function is called from 3 places and the behavior is non-obvious."*

**Sources:** [prompts/project-recap.md:49-54]()

### Section 8: Next Steps

Inferred from recent activity, open TODOs, and project trajectory. Not prescriptive—shows where momentum was pointing. Includes explicit next-step notes from progress docs or plan files.

**Sources:** [prompts/project-recap.md:55]()

## Visual Treatment Specifications

### Color Palette

The prompt template specifies "warm editorial or paper/ink aesthetic with muted blues and greens" but requires variation from previous diagrams. The system avoids repeating fonts and palettes.

| Section | Color Usage |
|---------|-------------|
| Architecture | Muted blues and greens |
| Cognitive debt hotspots | Amber callouts |
| State of Things status | Green (working), Blue (in-progress), Amber (blocked), Red (broken) |

**Sources:** [prompts/project-recap.md:6](), [prompts/project-recap.md:56]()

### Responsive Navigation

Includes responsive section navigation pattern: sticky sidebar TOC on desktop that transforms to horizontal scrollable bar on mobile, with `IntersectionObserver` scroll spy. See [Responsive Navigation Pattern](#5.3).

**Sources:** [prompts/project-recap.md:56]()

### Overflow Protection

All side-by-side or grid-based sections require overflow prevention:
- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` for text content
- Never use `display: flex` on `<li>` elements for marker characters
- Use absolute positioning for list markers instead

See [CSS Patterns Reference](#5.1) for overflow protection techniques.

**Sources:** [prompts/project-recap.md:56]()

### Optional Hero Image

If `surf-cli` is available (checked via `which surf`), generate hero banner via:

```bash
surf gemini --generate-image --aspect-ratio 16:9
```

The image visually captures project identity or domain, matching the page's color palette. Embedded as base64 data URI using `.hero-img-wrap` pattern from `css-patterns.md`. Placed above or just below title.

If `surf` is unavailable, the page stands alone without images—this is graceful degradation, not a requirement.

**Sources:** [prompts/project-recap.md:32]()

## File Output and Browser Opening

Generated HTML file is written to `~/.agent/diagrams/` directory with automatic browser opening. The file is self-contained with all dependencies embedded (Mermaid, Chart.js for dashboards, anime.js for animations, Google Fonts).

```mermaid
graph LR
    GENERATE["HTML Generation<br/>Complete"]
    SURF{"surf-cli<br/>available?"}
    IMAGE["Generate 16:9 hero image<br/>surf gemini --generate-image"]
    EMBED["Embed as base64<br/>data URI"]
    WRITE["Write to<br/>~/.agent/diagrams/"]
    OPEN["Auto-open in browser<br/>open/xdg-open"]
    NOTIFY["Notify user<br/>show file path"]
    
    GENERATE --> SURF
    SURF -->|yes| IMAGE
    SURF -->|no| WRITE
    IMAGE --> EMBED
    EMBED --> WRITE
    WRITE --> OPEN
    OPEN --> NOTIFY
```

**Diagram: File Output and Browser Launch Workflow**

**Sources:** [prompts/project-recap.md:56](), [README.md:100]()

## Key Design Principles

The command follows the visual-explainer workflow defined in `SKILL.md`, reading reference templates before generation:
- `css-patterns.md` for layout patterns, animations, depth tiers
- `libraries.md` for Mermaid theming, Chart.js configuration, anime.js setup
- `responsive-nav.md` for TOC pattern

The command emphasizes:
1. **Fighting cognitive debt**: Decision log (#4) and cognitive debt hotspots (#7) preserve reasoning
2. **Visual hierarchy**: Architecture snapshot as hero-depth visual anchor, other sections hang off it
3. **Factual accuracy**: Verification checkpoint prevents hallucination
4. **Actionable insights**: Concrete suggestions for each cognitive debt hotspot
5. **Context reconstruction**: All 8 sections work together to rebuild mental models

**Sources:** [prompts/project-recap.md:4-6](), [prompts/project-recap.md:59]()

---

# Page: /fact-check

# /fact-check

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [prompts/fact-check.md](prompts/fact-check.md)

</details>



## Purpose and Scope

The `/fact-check` command is a verification-focused prompt template that validates factual accuracy of documents against the actual codebase. Unlike the generative commands that produce new content ([`/diff-review`](#4.2), [`/plan-review`](#4.3), [`/project-recap`](#4.4)), `/fact-check` is a post-processing tool that reads existing documents, extracts verifiable claims, checks them against source code and git history, makes surgical corrections, and adds a verification summary.

This command targets three primary document types:

1. **HTML review pages** generated by other visual-explainer commands
2. **Plan/spec markdown files** that reference the codebase
3. **Any text document** making factual claims about code

For conceptual background on how verification fits into the broader quality assurance system, see [Verification and Quality Assurance](#8).

Sources: [prompts/fact-check.md:1-64](), [README.md:64]()

---

## Command Invocation

```bash
/fact-check                           # Verify most recent HTML in ~/.agent/diagrams/
/fact-check path/to/document.html     # Verify specific HTML file
/fact-check path/to/plan.md           # Verify markdown document
```

The command determines the target file through `$1` argument handling:

| Argument | Behavior |
|----------|----------|
| No argument | Finds most recent `.html` in `~/.agent/diagrams/` using `ls -t ~/.agent/diagrams/*.html \| head -1` |
| Explicit path | Verifies specified file (`.html`, `.md`, or any text format) |

The system auto-detects document type and adjusts verification strategy accordingly.

Sources: [prompts/fact-check.md:8-15]()

---

## Verification Workflow

```mermaid
graph TD
    INPUT["Target Document<br/>$1 or auto-detect"]
    
    PHASE1["Phase 1: Extract Claims<br/>Quantitative, Naming,<br/>Behavioral, Structural, Temporal"]
    
    PHASE2["Phase 2: Verify Against Source<br/>Re-read files, re-run git commands<br/>Compare output vs document"]
    
    CLASSIFY["Classify Each Claim<br/>Confirmed / Corrected / Unverifiable"]
    
    PHASE3["Phase 3: Correct In Place<br/>Surgical text replacements<br/>Preserve structure"]
    
    PHASE4["Phase 4: Add Verification Summary<br/>Banner (HTML) or section (Markdown)<br/>Match existing styling"]
    
    PHASE5["Phase 5: Report<br/>Show corrections made<br/>Open file in browser/chat"]
    
    INPUT --> PHASE1
    PHASE1 --> PHASE2
    PHASE2 --> CLASSIFY
    CLASSIFY --> PHASE3
    PHASE3 --> PHASE4
    PHASE4 --> PHASE5
```

The workflow is strictly linear—each phase depends on the complete output of the previous phase. The verification checkpoint (Phase 2 + classification) ensures no claim proceeds to correction without explicit validation against source code or git output.

Sources: [prompts/fact-check.md:17-56]()

---

## Phase 1: Claim Extraction

The system extracts five categories of verifiable factual claims from the target document:

| Claim Type | Examples | Verification Method |
|------------|----------|-------------------|
| **Quantitative** | Line counts, file counts, function counts, test counts, any numeric metrics | Re-run `git diff --stat`, file system queries, code analysis |
| **Naming** | Function names, type names, module names, file paths | File existence checks, AST parsing, grep searches |
| **Behavioral** | "Function X calls Y", "Module does Z", before/after comparisons | Read actual function implementation, trace call graphs |
| **Structural** | Architecture claims, dependency relationships, import chains, module boundaries | Analyze imports, check project structure, verify dependencies |
| **Temporal** | Git history claims, commit attributions, timeline entries | Re-run `git log`, `git show`, commit message verification |

**Explicitly excluded** from extraction: subjective analysis, opinions, design judgments, readability assessments. These are not verifiable facts and remain untouched.

Sources: [prompts/fact-check.md:17-24]()

---

## Phase 2: Source Verification

For each extracted claim, the system goes directly to authoritative sources:

```mermaid
graph LR
    CLAIM["Extracted Claim"]
    
    subgraph "Verification Sources"
        FILEREREAD["Re-read Referenced Files<br/>Check function signatures<br/>type definitions<br/>behavior descriptions"]
        
        GITRERUN["Re-run Git Commands<br/>git diff --stat<br/>git log<br/>git diff --name-status<br/>git show ref:file"]
        
        BEFOREAFTER["Compare Both Versions<br/>git show ref:file vs working tree<br/>Detect before/after swaps"]
        
        EXISTENCE["Existence Checks<br/>Verify files, functions,<br/>types actually exist"]
    end
    
    CLASSIFY["Classify Result<br/>Confirmed / Corrected / Unverifiable"]
    
    CLAIM --> FILEREREAD
    CLAIM --> GITRERUN
    CLAIM --> BEFOREAFTER
    CLAIM --> EXISTENCE
    
    FILEREREAD --> CLASSIFY
    GITRERUN --> CLASSIFY
    BEFOREAFTER --> CLASSIFY
    EXISTENCE --> CLASSIFY
```

**Critical verification rules:**

- **diff-review verification**: Read both `git show <ref>:file` (old version) and working tree (new version) to catch before/after swaps—a common error class where "old behavior" description actually describes new code
- **Plan verification**: Check that every referenced file, function, and type exists and behaves as described in plan
- **Project-recap verification**: Re-run `git log` with same time windows to verify activity narrative matches actual commits

The system never infers or assumes. If a file referenced in the document doesn't exist, the claim is marked **Unverifiable** rather than silently corrected.

Sources: [prompts/fact-check.md:26-36]()

---

## Claim Classification System

Every verified claim receives one of three classifications:

### Confirmed
Claim matches code/git output exactly. No action needed, but classification recorded in verification summary to show thoroughness.

**Example:**
- Document: "Added 3 new functions to `worker.ts`"
- Verification: `git diff --stat` shows `worker.ts | 3 insertions`
- Classification: ✓ Confirmed

### Corrected
Claim was inaccurate. System notes what was wrong and what the correct value is.

**Example:**
- Document: "Function `processCleanup` handles shutdown"
- Verification: Grep shows function is actually named `runCleanup` at [worker.ts:45]()
- Correction: Change `processCleanup` → `runCleanup`
- Classification: ⚠️ Corrected

### Unverifiable
Claim cannot be checked against available sources.

**Example:**
- Document: "Function `calculateMetrics` returns accurate results"
- Issue: Accuracy requires runtime testing, not verifiable via static code reading
- Classification: ❌ Unverifiable (flagged in summary)

The classification taxonomy ensures transparency—the verification summary shows not just what was corrected, but also what was confirmed and what couldn't be checked.

Sources: [prompts/fact-check.md:33-36]()

---

## Phase 3: In-Place Correction

Corrections are **surgical text replacements** that preserve document structure:

```mermaid
graph TD
    CORRECTED["Claims Classified as Corrected"]
    
    NUMERIC["Fix Incorrect Numbers<br/>Line counts, file counts,<br/>metric values"]
    
    NAMING["Fix Incorrect Names<br/>Function names, file paths,<br/>type names"]
    
    BEHAVIORAL["Fix Behavior Descriptions<br/>What code actually does<br/>before/after comparisons"]
    
    STRUCTURAL["Rewrite Fundamentally Wrong Sections<br/>Preserve surrounding structure<br/>Keep layout/CSS/animations"]
    
    PRESERVE["Preservation Rules"]
    
    HTML_PRESERVE["HTML: Keep layout, CSS,<br/>animations, Mermaid diagrams<br/>unless node labels/edges wrong"]
    
    MD_PRESERVE["Markdown: Keep heading structure,<br/>formatting, organization"]
    
    CORRECTED --> NUMERIC
    CORRECTED --> NAMING
    CORRECTED --> BEHAVIORAL
    CORRECTED --> STRUCTURAL
    
    NUMERIC --> PRESERVE
    NAMING --> PRESERVE
    BEHAVIORAL --> PRESERVE
    STRUCTURAL --> PRESERVE
    
    PRESERVE --> HTML_PRESERVE
    PRESERVE --> MD_PRESERVE
```

**Key principles:**

- **Minimal intervention**: Change only what verification proves is wrong
- **Structure preservation**: HTML layout, CSS, animations, heading hierarchies remain intact unless they contain factual errors
- **Mermaid diagram handling**: Node labels and edge descriptions are corrected if they contain incorrect function names or relationships, but diagram structure remains unchanged
- **No opinion injection**: Design judgments, subjective analysis, and organizational decisions are never modified

Sources: [prompts/fact-check.md:38-43]()

---

## Phase 4: Verification Summary

The system adds a verification summary to the corrected document, with format dependent on document type:

### HTML Files

Insert verification section as:
- **Banner at top**: For critical corrections that change interpretation
- **Final section**: For routine verification with minor corrections

The system reads [`references/css-patterns.md`](references/css-patterns.md) to match the existing page's styling when creating the summary card. Styling characteristics:

- Subtle card with muted colors (avoids dominating page)
- Matches depth tier system (typically `flat` tier)
- Responsive to light/dark theme like rest of page

### Markdown Files

Append `## Verification Summary` section at end of document using standard markdown formatting.

### Summary Contents

All verification summaries include:

| Field | Content |
|-------|---------|
| Total claims checked | Numeric count of all extracted claims |
| Claims confirmed | Count + percentage (e.g., "32 confirmed (94%)") |
| Corrections made | Brief list with format: "Changed `processCleanup` to `runCleanup` to match actual function name in `worker.ts:45`" |
| Unverifiable claims | If any, list what couldn't be checked and why |

Sources: [prompts/fact-check.md:45-54]()

---

## Phase 5: Reporting

After writing corrections to the original file, the system reports to the user:

**For HTML files:**
- Show verification summary (claims checked, corrections made)
- Open file in browser via `open` (macOS) or `xdg-open` (Linux)
- Display file path: `~/.agent/diagrams/filename.html`

**For markdown files:**
- Show verification summary in chat
- Display file path (no browser opening)

**If nothing needed correction:**
- Still report that verification was performed
- Confirmation of accuracy has value even when no errors found

The report distinguishes between "verified with corrections" and "verified, no corrections needed"—both outcomes provide information to the user.

Sources: [prompts/fact-check.md:55-56]()

---

## Document Type Handling

The system auto-detects document type and adjusts verification strategy:

```mermaid
graph TD
    DETECT["Auto-detect Document Type"]
    
    HTML_REVIEW["HTML Review Pages<br/>diff-review, plan-review, project-recap"]
    PLAN_DOC["Plan/Spec Documents<br/>Markdown files"]
    OTHER_DOC["Other Documents<br/>Any text with code claims"]
    
    HTML_STRATEGY["Verify Against Original Context<br/>Re-run git commands used in review<br/>Check ref or plan file used<br/>Verify architectural diagrams"]
    
    PLAN_STRATEGY["Verify Against Current Codebase<br/>Check file references exist<br/>Verify function/type names<br/>Validate behavior descriptions<br/>Check architecture claims"]
    
    OTHER_STRATEGY["Extract Whatever Claims Present<br/>Verify against available sources<br/>No assumptions about structure"]
    
    DETECT --> HTML_REVIEW
    DETECT --> PLAN_DOC
    DETECT --> OTHER_DOC
    
    HTML_REVIEW --> HTML_STRATEGY
    PLAN_DOC --> PLAN_STRATEGY
    OTHER_DOC --> OTHER_STRATEGY
```

### HTML Review Page Detection

Identifies review pages by scanning content for characteristic patterns:
- Section headers like "Executive Summary", "Architecture Comparison", "Decision Log"
- Mermaid diagram blocks with architectural nodes
- KPI dashboard elements with metric cards
- Git ref references in page metadata or content

Once detected, system attempts to reconstruct original review context (which git ref, which plan file) to verify claims against same sources the review used.

### Plan Document Strategy

For markdown files in typical plan locations (`~/docs/`, `./planning/`, etc.):
- Verify every file path mentioned exists in codebase
- Check function signatures against actual implementations
- Validate type definitions match current code
- Confirm behavioral descriptions reflect actual code behavior
- Flag gaps where plan references non-existent code

### Fallback Strategy

For documents not matching known patterns, system:
- Extracts whatever factual claims about code are present
- Verifies against current codebase state
- Makes no assumptions about document structure or purpose

Sources: [prompts/fact-check.md:12-15]()

---

## Integration with Other Commands

`/fact-check` is designed as a **quality gate** for other visual-explainer commands:

```mermaid
graph LR
    DIFF["/diff-review<br/>Generate review page"]
    PLAN["/plan-review<br/>Validate plan"]
    RECAP["/project-recap<br/>Context snapshot"]
    
    OUTPUT["Generated HTML<br/>~/.agent/diagrams/"]
    
    FACTCHECK["/fact-check<br/>Verify accuracy"]
    
    VERIFIED["Corrected + Verified<br/>HTML with summary"]
    
    DIFF --> OUTPUT
    PLAN --> OUTPUT
    RECAP --> OUTPUT
    
    OUTPUT --> FACTCHECK
    FACTCHECK --> VERIFIED
```

### Complementary Workflow

1. **Generate review**: Run `/diff-review`, `/plan-review`, or `/project-recap`
2. **Review output**: Examine generated HTML in browser
3. **Verify accuracy**: Run `/fact-check` with no arguments (auto-targets most recent HTML)
4. **See corrections**: Verification summary shows what was wrong and what was fixed

### Common Error Classes Caught

| Error Type | Example | Caught By |
|------------|---------|-----------|
| Before/after swap | "Old code used `async`" but that's actually new code | Re-reading both versions via `git show` |
| Numeric drift | "Added 15 functions" but actual count is 12 | Re-running `git diff --stat` |
| Name hallucination | "Function `process_data` was renamed" but neither name exists | Grep verification |
| Ghost features | "New module `analytics`" but no such directory exists | File system checks |
| Temporal errors | "Committed on March 5" but `git log` shows March 3 | Git log verification |

### When to Use `/fact-check`

**Use when:**
- Sharing review pages with team (ensures no embarrassing errors)
- Making decisions based on generated review (verify data first)
- Plan document is old and codebase has changed
- Suspicious of generated metrics (trust but verify)

**Skip when:**
- Generating exploratory diagrams with `/generate-web-diagram` (no factual claims to verify)
- Visual aesthetics matter more than accuracy (e.g., presentation diagrams)

Sources: [prompts/fact-check.md:1-4](), [README.md:64]()

---

## Limitations and Constraints

The command operates under several constraints:

### What Cannot Be Verified

| Claim Type | Why Unverifiable | Example |
|------------|------------------|---------|
| Runtime behavior | Requires execution, not static analysis | "Function handles errors gracefully" |
| Performance claims | Needs profiling | "Refactor improved speed by 20%" |
| Subjective judgments | No ground truth | "Code is more readable" |
| Future state | Plan hasn't been implemented | "Will add feature X" |

### Preservation vs. Correction Trade-offs

The system **preserves more than it corrects** by design:
- Opinions, analysis, and recommendations remain untouched
- Document organization and structure are never changed
- Visual styling (CSS, animations, themes) is kept unless it contains factual errors in content

This creates tension when subjective analysis is **based on** incorrect facts. The system corrects the facts but leaves analysis unchanged, which may result in conclusions that no longer align with corrected data. This is intentional—correcting analysis would be imposing AI judgment, while correcting facts is objective verification.

### Static Analysis Limitations

Verification relies on:
- File reading (syntax, structure, existence)
- Git command output (history, diffs, statistics)
- Pattern matching (grep, imports, dependencies)

It cannot verify:
- Runtime behavior without execution
- External API interactions
- Database state
- Complex business logic requiring domain knowledge

Sources: [prompts/fact-check.md:24](), [prompts/fact-check.md:57]()

---

## Output Format Examples

### HTML Verification Summary

When inserted into an HTML file, the verification summary matches the page's existing depth tier system ([CSS Patterns Reference](#5.1)):

```html
<div class="verification-summary depth-flat">
  <h2>✓ Verification Summary</h2>
  <div class="stats">
    <span>47 claims checked</span>
    <span class="confirmed">43 confirmed (91%)</span>
    <span class="corrected">4 corrected</span>
  </div>
  <div class="corrections-list">
    <h3>Corrections Made:</h3>
    <ul>
      <li>Changed <code>processCleanup</code> to <code>runCleanup</code> to match actual function name in worker.ts:45</li>
      <li>Updated file count from 8 to 7 files modified (verified via git diff --stat)</li>
      <li>Swapped before/after descriptions for async handling (old version was synchronous)</li>
      <li>Corrected import path from @utils/helpers to @lib/helpers per current structure</li>
    </ul>
  </div>
</div>
```

The summary uses the page's existing CSS custom properties (`--surface`, `--text`, `--accent`) to blend seamlessly with the chosen aesthetic.

### Markdown Verification Summary

For markdown documents, the summary is appended as a final section:

```markdown
## Verification Summary

**Verification completed:** 2024-01-15

- **Total claims checked:** 34
- **Confirmed:** 31 (91%)
- **Corrected:** 3
- **Unverifiable:** 0

### Corrections Made:

1. Changed `processCleanup` to `runCleanup` to match actual function name in `worker.ts:45`
2. Updated file count from 8 to 7 files modified (verified via `git diff --stat`)
3. Corrected import path from `@utils/helpers` to `@lib/helpers` per current project structure

All file references, function names, and behavioral descriptions verified against current codebase state.
```

Sources: [prompts/fact-check.md:45-54]()

---

## Sources Referenced

All content on this page derived from:
- [prompts/fact-check.md:1-64]() - Primary prompt template defining the fact-check workflow
- [README.md:64]() - Context of fact-check within broader command set
- [README.md:54-56]() - Automatic detection and file storage location

---

# Page: Reference System

# Reference System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)
- [references/libraries.md](references/libraries.md)
- [references/responsive-nav.md](references/responsive-nav.md)

</details>



## Purpose and Scope

The reference system is a collection of three markdown documents that the visual-explainer skill consults before every HTML generation. These documents serve as the "single source of truth" for reusable patterns, external library configurations, and navigation components. The agent reads these files during the **Structure phase** (phase 2 of the 4-phase workflow) to ensure consistency and avoid memorizing patterns.

This page provides an overview of the reference system architecture and how the three documents interact. For detailed documentation of the patterns themselves, see:
- [CSS Patterns Reference](#5.1) for theme setup, layouts, animations, and visual components
- [External Libraries Configuration](#5.2) for Mermaid, Chart.js, anime.js, and font imports
- [Responsive Navigation Pattern](#5.3) for the sticky TOC system used in multi-section pages

**Sources:** [SKILL.md:42-49](), [SKILL.md:17-92]()

---

## The Three Reference Documents

The reference system consists of exactly three files located in the `references/` directory. Each has a distinct, non-overlapping responsibility:

| File | Purpose | Consulted For | Key Contents |
|------|---------|---------------|--------------|
| `css-patterns.md` | Visual component library | All templates | Theme setup, node cards, depth tiers, grid layouts, data tables, connectors, animations, overflow protection |
| `libraries.md` | External dependency configuration | Mermaid/Chart.js usage | CDN imports, initialization code, theming strategies, dark mode handling, diagram type examples |
| `responsive-nav.md` | Multi-section navigation | Pages with 4+ sections | Sticky sidebar TOC (desktop), horizontal scrollable bar (mobile), IntersectionObserver scroll spy |

The system is designed for **read-on-demand** rather than memorization. The workflow explicitly instructs the agent to "read the reference template before generating" rather than relying on cached knowledge.

**Sources:** [SKILL.md:42-49](), [references/css-patterns.md:1-4](), [references/libraries.md:1-3](), [references/responsive-nav.md:1-3]()

---

## Workflow Integration

### Diagram: Reference System in the 4-Phase Pipeline

```mermaid
graph TB
    subgraph "Phase 1: Think"
        THINK["Aesthetic Direction<br/>Diagram Type<br/>Audience"]
    end
    
    subgraph "Phase 2: Structure"
        READ_SKILL["Read SKILL.md"]
        READ_CSS["Read css-patterns.md"]
        READ_LIBS["Read libraries.md"]
        READ_NAV["Read responsive-nav.md"]
        SELECT["Select Template:<br/>architecture.html<br/>mermaid-flowchart.html<br/>data-table.html"]
    end
    
    subgraph "Phase 3: Style"
        APPLY["Apply Patterns:<br/>Theme variables<br/>Depth tiers<br/>Animations<br/>Overflow fixes"]
    end
    
    subgraph "Phase 4: Deliver"
        WRITE["Write HTML<br/>Open Browser"]
    end
    
    THINK --> READ_SKILL
    READ_SKILL --> READ_CSS
    READ_SKILL --> READ_LIBS
    READ_SKILL --> READ_NAV
    
    READ_CSS --> SELECT
    READ_LIBS --> SELECT
    READ_NAV --> SELECT
    
    SELECT --> APPLY
    APPLY --> WRITE
    
    READ_CSS -.provides patterns.-> APPLY
    READ_LIBS -.provides init code.-> APPLY
```

The reference documents are consulted during **Phase 2 (Structure)** after the aesthetic direction has been chosen in Phase 1. The workflow reads `SKILL.md` first to understand the overall pipeline, then consults the three reference documents based on the needs of the diagram being generated.

**Sources:** [SKILL.md:40-49](), [SKILL.md:17-19]()

---

## Content Routing and Reference Selection

Not every reference document is consulted for every diagram. The system uses **conditional reading** based on diagram type and complexity:

### Diagram: Reference Document Routing Logic

```mermaid
graph TD
    ANALYZE["Analyze Content Type"]
    
    ANALYZE --> CSS_ALWAYS["css-patterns.md"]
    
    ANALYZE --> MERMAID_CHECK{Uses Mermaid?}
    MERMAID_CHECK -->|Yes| READ_LIBS["libraries.md"]
    MERMAID_CHECK -->|No| SKIP_LIBS["Skip libraries.md"]
    
    ANALYZE --> CHART_CHECK{Uses Chart.js?}
    CHART_CHECK -->|Yes| READ_LIBS
    CHART_CHECK -->|No| SKIP_LIBS
    
    ANALYZE --> ANIME_CHECK{Uses anime.js?}
    ANIME_CHECK -->|Yes| READ_LIBS
    ANIME_CHECK -->|No| SKIP_LIBS
    
    ANALYZE --> SECTION_CHECK{"4+ sections?"}
    SECTION_CHECK -->|Yes| READ_NAV["responsive-nav.md"]
    SECTION_CHECK -->|No| SKIP_NAV["Skip responsive-nav.md"]
    
    CSS_ALWAYS --> TEMPLATE["Select Template"]
    READ_LIBS --> TEMPLATE
    SKIP_LIBS --> TEMPLATE
    READ_NAV --> TEMPLATE
    SKIP_NAV --> TEMPLATE
```

### Routing Rules

**Always consulted:**
- `css-patterns.md` is read for every diagram because all templates use the theme setup, node cards, and base layout patterns defined in [references/css-patterns.md:6-51]()

**Conditionally consulted:**
- `libraries.md` is read only when the diagram uses Mermaid, Chart.js, or anime.js (specified in [SKILL.md:42-68]())
- `responsive-nav.md` is read only for pages with 4+ sections that need a table of contents (specified in [SKILL.md:49]())

**Sources:** [SKILL.md:42-68](), [references/responsive-nav.md:207-209]()

---

## Relationship to Output Templates

The three reference documents feed patterns into the three output templates. Each template consumes different subsets of the reference materials:

| Template | Uses css-patterns.md | Uses libraries.md | Uses responsive-nav.md |
|----------|---------------------|-------------------|------------------------|
| `architecture.html` | ✓ Theme, node cards, grid layouts, connectors | Only if includes Chart.js dashboard | ✓ For multi-section reviews |
| `mermaid-flowchart.html` | ✓ Theme, mermaid-wrap, zoom controls | ✓ Mermaid init, theming, ELK layout | ✓ For multi-section reviews |
| `data-table.html` | ✓ Theme, data tables, KPI cards, status badges | ✓ Chart.js for dashboard sections | ✓ For multi-section audits |

### Diagram: Reference Patterns to Template Mapping

```mermaid
graph LR
    subgraph "css-patterns.md"
        THEME["Theme Setup<br/>:root variables<br/>@media dark"]
        CARDS["Node Cards<br/>.node variants<br/>depth tiers"]
        GRIDS["Grid Layouts<br/>.arch-grid<br/>.pipeline"]
        TABLES["Data Tables<br/>.data-table<br/>sticky headers"]
        ZOOM["Mermaid Zoom<br/>.mermaid-wrap<br/>zoom controls"]
        ANIMS["Animations<br/>fadeUp, fadeScale<br/>drawIn, countUp"]
    end
    
    subgraph "libraries.md"
        MERM_INIT["Mermaid Init<br/>theme: 'base'<br/>themeVariables"]
        CHART_INIT["Chart.js Init<br/>isDark ternaries<br/>font config"]
        ANIME_INIT["anime.js Init<br/>stagger patterns<br/>reduced motion"]
    end
    
    subgraph "responsive-nav.md"
        TOC_HTML[".toc markup<br/>.main wrapper<br/>section IDs"]
        TOC_CSS["TOC styles<br/>sticky desktop<br/>horizontal mobile"]
        TOC_JS["IntersectionObserver<br/>scroll spy<br/>smooth scroll"]
    end
    
    subgraph "Templates"
        ARCH["architecture.html"]
        MERMAID["mermaid-flowchart.html"]
        TABLE["data-table.html"]
    end
    
    THEME --> ARCH
    THEME --> MERMAID
    THEME --> TABLE
    
    CARDS --> ARCH
    GRIDS --> ARCH
    TABLES --> TABLE
    ZOOM --> MERMAID
    ANIMS --> ARCH
    ANIMS --> MERMAID
    ANIMS --> TABLE
    
    MERM_INIT --> MERMAID
    CHART_INIT --> TABLE
    ANIME_INIT --> ARCH
    
    TOC_HTML --> ARCH
    TOC_HTML --> MERMAID
    TOC_HTML --> TABLE
    TOC_CSS --> ARCH
    TOC_CSS --> MERMAID
    TOC_CSS --> TABLE
    TOC_JS --> ARCH
    TOC_JS --> MERMAID
    TOC_JS --> TABLE
```

**Sources:** [SKILL.md:43-46](), [SKILL.md:67-68](), [SKILL.md:49]()

---

## Copy-Paste Architecture

The reference system uses a **copy-paste pattern architecture** rather than an abstraction or templating system. Patterns are provided as complete, standalone CSS/HTML/JavaScript blocks that can be copied directly into generated files.

### Design Principles

1. **Self-contained patterns**: Each pattern in `css-patterns.md` includes all necessary CSS, avoiding dependencies between patterns
2. **No build step**: All patterns use vanilla CSS, HTML, and JavaScript without preprocessors or bundlers
3. **Explicit over implicit**: CSS variable names are semantic (e.g., `--node-a`, `--surface-elevated`) rather than generic (e.g., `--color-1`, `--bg-2`)
4. **Progressive enhancement**: Patterns work without JavaScript when possible (e.g., `<details>` for collapsible sections at [references/css-patterns.md:1019-1073]())

### Example: Theme Setup Pattern

The theme setup pattern at [references/css-patterns.md:6-51]() demonstrates this architecture:

```css
/* From css-patterns.md - copied verbatim into every generated HTML */
:root {
  --font-body: 'Outfit', system-ui, sans-serif;
  --font-mono: 'Space Mono', 'SF Mono', Consolas, monospace;
  --bg: #f8f9fa;
  --surface: #ffffff;
  /* ... complete palette ... */
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    /* ... dark variants ... */
  }
}
```

This pattern is **copied into every generated HTML** rather than being imported from a shared stylesheet. This ensures each HTML file is self-contained and works offline.

**Sources:** [references/css-patterns.md:6-51](), [SKILL.md:194-214]()

---

## Consistency Mechanisms

The reference system enforces consistency across generated outputs through several mechanisms:

### 1. Mandatory Reading

The workflow at [SKILL.md:42]() explicitly instructs: "**Read the reference template** before generating. Don't memorize it — read it each time to absorb the patterns." This prevents drift from outdated memorization.

### 2. Canonical Pattern Definitions

Each pattern has exactly one canonical definition:
- Theme structure is defined only in [references/css-patterns.md:6-51]()
- Mermaid initialization is defined only in [references/libraries.md:38-69]()
- TOC structure is defined only in [references/responsive-nav.md:9-33]()

If a pattern needs to be updated, there is only one place to update it.

### 3. Quality Check Enforcement

The quality checks at [SKILL.md:217-225]() reference specific patterns:
- "Every `.mermaid-wrap` container must have zoom controls" enforces use of the pattern at [references/css-patterns.md:230-382]()
- "Every grid and flex child needs `min-width: 0`" enforces use of the pattern at [references/css-patterns.md:166-179]()

### 4. Cross-Reference Links

The workflow document links to specific patterns for common issues:
- Overflow protection: [SKILL.md:223]() → [references/css-patterns.md:161-229]()
- Mermaid zoom controls: [SKILL.md:69]() → [references/css-patterns.md:230-382]()
- Section navigation: [SKILL.md:49]() → [references/responsive-nav.md]()

**Sources:** [SKILL.md:42](), [SKILL.md:217-225](), [references/css-patterns.md:161-229]()

---

## File Structure and Organization

### Physical File Layout

```
visual-explainer/
├── SKILL.md                    # Main workflow, links to references
├── references/
│   ├── css-patterns.md         # 1180 lines of CSS patterns
│   ├── libraries.md            # 483 lines of CDN imports/config
│   └── responsive-nav.md       # 213 lines of TOC patterns
└── templates/
    ├── architecture.html       # Uses css-patterns + optional nav
    ├── mermaid-flowchart.html  # Uses css-patterns + libraries + optional nav
    └── data-table.html         # Uses css-patterns + optional libraries + optional nav
```

### Diagram: File Dependency Graph

```mermaid
graph TB
    SKILL["SKILL.md<br/>Workflow definition"]
    
    CSS["references/css-patterns.md<br/>Visual components"]
    LIBS["references/libraries.md<br/>External dependencies"]
    NAV["references/responsive-nav.md<br/>Section navigation"]
    
    ARCH["templates/architecture.html<br/>Terracotta/Sage palette"]
    MERM["templates/mermaid-flowchart.html<br/>Teal/Cyan palette"]
    TABLE["templates/data-table.html<br/>Rose/Cranberry palette"]
    
    OUTPUT["~/.agent/diagrams/<br/>Generated HTML files"]
    
    SKILL -->|"links to"| CSS
    SKILL -->|"links to"| LIBS
    SKILL -->|"links to"| NAV
    
    CSS -.patterns.-> ARCH
    CSS -.patterns.-> MERM
    CSS -.patterns.-> TABLE
    
    LIBS -.CDN imports.-> MERM
    LIBS -.CDN imports.-> TABLE
    
    NAV -.TOC patterns.-> ARCH
    NAV -.TOC patterns.-> MERM
    NAV -.TOC patterns.-> TABLE
    
    ARCH --> OUTPUT
    MERM --> OUTPUT
    TABLE --> OUTPUT
```

The templates in `templates/` directory serve as reference implementations but are not directly copied. Instead, the agent reads them to understand the structure, then generates new HTML incorporating patterns from the three reference documents.

**Sources:** [SKILL.md:43-46](), [SKILL.md:49]()

---

## Pattern Coverage by Category

The following table shows which reference document provides patterns for each visual/functional category:

| Category | css-patterns.md | libraries.md | responsive-nav.md |
|----------|----------------|--------------|-------------------|
| **Theme & Color** | ✓ CSS variables, light/dark modes | ✓ Mermaid themeVariables, Chart.js colors | - |
| **Layout** | ✓ Grid, flex, pipeline, card grid | - | ✓ Two-column wrap with TOC |
| **Typography** | ✓ Font stacks, monospace labels | ✓ Google Fonts CDN imports | - |
| **Node Components** | ✓ Cards, depth tiers, hero/elevated/recessed | - | - |
| **Data Tables** | ✓ Sticky headers, row hover, status badges | - | - |
| **Diagrams** | ✓ Zoom controls wrapper | ✓ Mermaid init, ELK layout, handDrawn mode | - |
| **Charts** | ✓ Chart containers | ✓ Chart.js init, theme config | - |
| **Connectors** | ✓ SVG arrows, flow arrows | - | - |
| **Animations** | ✓ Keyframes, stagger patterns | ✓ anime.js init, reduced motion | - |
| **Navigation** | - | - | ✓ TOC markup, CSS, IntersectionObserver |
| **Overflow Protection** | ✓ min-width: 0, overflow-wrap, marker positioning | - | - |
| **Responsive Design** | ✓ Mobile breakpoints | - | ✓ Sticky mobile TOC bar |

**Sources:** [references/css-patterns.md:1-1180](), [references/libraries.md:1-483](), [references/responsive-nav.md:1-213]()

---

## Usage Patterns

### When to Read Each Document

The agent determines which reference documents to read based on a decision tree:

```mermaid
graph TD
    START["Begin Structure Phase"]
    
    START --> READ_SKILL["Always: Read SKILL.md"]
    READ_SKILL --> READ_CSS["Always: Read css-patterns.md"]
    
    READ_CSS --> CHECK_DIAGRAM{"Diagram type?"}
    
    CHECK_DIAGRAM -->|"Mermaid flowchart<br/>sequence, ER, state,<br/>mind map"| READ_MERM["Read libraries.md<br/>Mermaid section"]
    
    CHECK_DIAGRAM -->|"Dashboard with<br/>Chart.js"| READ_CHART["Read libraries.md<br/>Chart.js section"]
    
    CHECK_DIAGRAM -->|"10+ animated<br/>elements"| READ_ANIME["Read libraries.md<br/>anime.js section"]
    
    CHECK_DIAGRAM -->|"Architecture cards<br/>or data table"| SKIP_LIBS["Skip libraries.md"]
    
    READ_MERM --> CHECK_SECTIONS{"4+ sections?"}
    READ_CHART --> CHECK_SECTIONS
    READ_ANIME --> CHECK_SECTIONS
    SKIP_LIBS --> CHECK_SECTIONS
    
    CHECK_SECTIONS -->|Yes| READ_NAV["Read responsive-nav.md"]
    CHECK_SECTIONS -->|No| SKIP_NAV["Skip responsive-nav.md"]
    
    READ_NAV --> GENERATE["Generate HTML"]
    SKIP_NAV --> GENERATE
```

### Common Reading Combinations

| Use Case | References Read | Template Selected |
|----------|----------------|-------------------|
| Simple architecture diagram | css-patterns.md only | architecture.html |
| Flowchart (5 nodes) | css-patterns.md + libraries.md (Mermaid) | mermaid-flowchart.html |
| Diff review (9 sections) | css-patterns.md + responsive-nav.md | architecture.html or data-table.html |
| Diff review with architecture comparison | css-patterns.md + libraries.md (Mermaid) + responsive-nav.md | mermaid-flowchart.html |
| Data comparison table | css-patterns.md only | data-table.html |
| Dashboard with charts | css-patterns.md + libraries.md (Chart.js) | data-table.html |

**Sources:** [SKILL.md:42-68](), [SKILL.md:132-191]()

---

## Pattern Evolution and Updates

The reference system is designed to support pattern evolution without breaking existing generated files:

### Versioning Strategy

1. **Generated files are immutable**: Once written to `~/.agent/diagrams/`, HTML files are self-contained and don't depend on external stylesheets. Changes to reference documents don't affect old files.

2. **Forward-only evolution**: New patterns can be added to reference documents without affecting existing patterns. For example, a new depth tier can be added to [references/css-patterns.md]() without changing existing `.node--elevated` or `.node--recessed` classes.

3. **Deprecation via comments**: Outdated patterns are marked with comments in the reference files rather than removed, ensuring backward compatibility for any generated files that still reference them.

### Example Pattern Addition

When a new animation type is needed:
1. Add keyframes and usage example to [references/css-patterns.md]() in the Animations section
2. Update the animation choreography guidance at [SKILL.md:120]()
3. No changes needed to existing templates or generated files

**Sources:** [SKILL.md:194-214](), [references/css-patterns.md:699-808]()

---

## Summary

The reference system provides a lightweight, maintainable approach to ensuring consistency across generated HTML files:

- **Three focused documents** with clear, non-overlapping responsibilities
- **Read-on-demand** pattern consumption rather than memorization
- **Copy-paste architecture** producing self-contained outputs
- **Conditional reading** based on diagram type and complexity
- **Single source of truth** for each pattern category

This architecture allows the visual-explainer skill to generate diverse, aesthetically distinct diagrams while maintaining consistent quality and avoiding common CSS/layout pitfalls.

**Sources:** [SKILL.md:17-92](), [references/css-patterns.md:1-4](), [references/libraries.md:1-3](), [references/responsive-nav.md:1-3]()

---

# Page: CSS Patterns Reference

# CSS Patterns Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)

</details>



This document catalogs the reusable CSS patterns defined in `references/css-patterns.md` that the visual-explainer skill consults during the Style phase of diagram generation. These patterns provide consistent solutions for theming, layout, visual hierarchy, animations, and common UI components across all generated HTML diagrams.

For library integration (Mermaid.js, Chart.js, anime.js), see [External Libraries Configuration](#5.2). For navigation components, see [Responsive Navigation Pattern](#5.3). For the complete workflow that uses these patterns, see [The Four-Phase Workflow](#2.1).

**Sources:** [references/css-patterns.md:1-1180](), [SKILL.md:94-121]()

---

## CSS Custom Property System

All patterns rely on a foundation of CSS custom properties (CSS variables) that define the color palette, typography, and semantic tokens. The system uses a two-tier architecture: base tokens that define the visual appearance, and semantic tokens that map to diagram elements.

### Theme Structure

The theming system supports both light and dark modes through `prefers-color-scheme` media queries. One theme is defined in `:root`, and the alternate theme overrides variables in the media query.

```mermaid
graph TD
    Root[":root CSS Custom Properties"]
    Media["@media prefers-color-scheme"]
    
    Root --> BaseTokens["Base Tokens"]
    Root --> SemanticTokens["Semantic Tokens"]
    
    BaseTokens --> bg["--bg: page background"]
    BaseTokens --> surface["--surface: card background"]
    BaseTokens --> surfaceElevated["--surface-elevated: raised cards"]
    BaseTokens --> border["--border: low-opacity borders"]
    BaseTokens --> borderBright["--border-bright: visible borders"]
    BaseTokens --> text["--text: primary text"]
    BaseTokens --> textDim["--text-dim: secondary text"]
    
    SemanticTokens --> accent["--accent: primary accent"]
    SemanticTokens --> accentDim["--accent-dim: accent backgrounds"]
    SemanticTokens --> nodeA["--node-a: diagram node type A"]
    SemanticTokens --> nodeADim["--node-a-dim: node A background"]
    SemanticTokens --> nodeB["--node-b: diagram node type B"]
    SemanticTokens --> nodeBDim["--node-b-dim: node B background"]
    SemanticTokens --> nodeC["--node-c: diagram node type C"]
    SemanticTokens --> nodeCDim["--node-c-dim: node C background"]
    
    Media --> Override["Override all variables<br/>for alternate theme"]
    
    style Root fill:#f0f0f0
    style Media fill:#f0f0f0
```

**Diagram: CSS Custom Property Hierarchy**

The base tokens establish the fundamental visual structure (backgrounds, surfaces, text, borders), while semantic tokens map these to specific diagram roles (nodes, accents, status indicators). This separation allows patterns to reference semantic tokens (`var(--node-a)`) without hardcoding colors, ensuring consistency across aesthetics.

**Sources:** [references/css-patterns.md:6-51](), [SKILL.md:100-110]()

### Custom Property Reference Table

| Variable | Purpose | Light Example | Dark Example |
|----------|---------|---------------|--------------|
| `--font-body` | Body text font stack | `'Outfit', system-ui, sans-serif` | Same |
| `--font-mono` | Monospace font stack | `'Space Mono', Consolas, monospace` | Same |
| `--bg` | Page background | `#f8f9fa` | `#0d1117` |
| `--surface` | Default card/container background | `#ffffff` | `#161b22` |
| `--surface-elevated` | Raised card background | `#ffffff` | `#1c2333` |
| `--border` | Subtle borders (6-8% opacity) | `rgba(0,0,0,0.08)` | `rgba(255,255,255,0.06)` |
| `--border-bright` | Visible borders (12-15% opacity) | `rgba(0,0,0,0.15)` | `rgba(255,255,255,0.12)` |
| `--text` | Primary text color | `#1a1a2e` | `#e6edf3` |
| `--text-dim` | Secondary/muted text | `#6b7280` | `#8b949e` |
| `--accent` | Primary accent color | `#0891b2` | `#22d3ee` |
| `--accent-dim` | Accent tinted backgrounds | `rgba(8,145,178,0.1)` | `rgba(34,211,238,0.12)` |
| `--node-a` | First diagram node type | `#0891b2` (cyan) | `#22d3ee` (bright cyan) |
| `--node-a-dim` | Node A background tint | `rgba(8,145,178,0.1)` | `rgba(34,211,238,0.12)` |
| `--node-b` | Second diagram node type | `#059669` (green) | `#34d399` (bright green) |
| `--node-b-dim` | Node B background tint | `rgba(5,150,105,0.1)` | `rgba(52,211,153,0.12)` |
| `--node-c` | Third diagram node type | `#d97706` (orange) | `#fbbf24` (yellow) |
| `--node-c-dim` | Node C background tint | `rgba(217,119,6,0.1)` | `rgba(251,191,36,0.12)` |

**Sources:** [references/css-patterns.md:10-50]()

---

## Visual Hierarchy System

Visual hierarchy is established through three mechanisms: background atmosphere, depth tiers for card surfaces, and purposeful use of whitespace. These patterns work together to guide the viewer's attention through the diagram.

### Background Atmosphere Patterns

Flat solid backgrounds create a void. The atmosphere patterns add subtle visual texture without competing for attention.

```mermaid
graph LR
    Body["body element"]
    
    Body --> RadialGlow["Radial Glow<br/>radial-gradient ellipse<br/>at focal point"]
    Body --> DotGrid["Dot Grid<br/>radial-gradient circles<br/>24px spacing"]
    Body --> DiagonalLines["Diagonal Lines<br/>repeating-linear-gradient<br/>-45deg"]
    Body --> GradientMesh["Gradient Mesh<br/>multiple radial-gradient<br/>positioned at corners"]
    
    RadialGlow --> Use1["Hero sections, dashboards"]
    DotGrid --> Use2["Technical/blueprint aesthetic"]
    DiagonalLines --> Use3["Subtle texture, low visibility"]
    GradientMesh --> Use4["Modern SaaS aesthetic"]
```

**Diagram: Background Atmosphere Pattern Types**

**Sources:** [references/css-patterns.md:53-87](), [SKILL.md:114]()

### Depth Tier System

Cards vary in visual depth to signal importance. The system defines four depth levels through the `.node--*` modifier classes.

```mermaid
graph TB
    BaseNode[".node<br/>Base card styling<br/>background: --surface<br/>border: 1px --border<br/>border-radius: 10px"]
    
    BaseNode --> Flat["Default (Flat)<br/>No modifier<br/>Body content, standard sections<br/>No shadow"]
    BaseNode --> Elevated[".node--elevated<br/>KPIs, key sections<br/>box-shadow: 0 2px 8px<br/>background: --surface-elevated"]
    BaseNode --> Recessed[".node--recessed<br/>Code blocks, detail panels<br/>inset box-shadow<br/>background: mixed --bg + --surface"]
    BaseNode --> Hero[".node--hero<br/>Executive summaries, focal elements<br/>box-shadow: 0 4px 20px<br/>background: --surface + --accent tint<br/>border: --border + --accent tint"]
    BaseNode --> Glass[".node--glass<br/>Special overlay effects<br/>backdrop-filter: blur 12px<br/>transparent background 40%"]
    
    style Hero fill:#f0f0f0
    style Elevated fill:#f8f8f8
    style Flat fill:#ffffff
    style Recessed fill:#e8e8e8
```

**Diagram: Depth Tier Hierarchy**

The depth tiers create a visual stack where hero content dominates the viewport, elevated cards draw attention, flat cards provide body content, and recessed surfaces contain secondary detail. The `.node--glass` variant is reserved for special-occasion overlay effects.

| Depth Tier | Class | Shadow | Background | Use Case |
|------------|-------|--------|------------|----------|
| Hero | `.node--hero` | `0 4px 20px` large | `--surface` + 8% `--accent` tint | Executive summaries, focal elements that demand attention |
| Elevated | `.node--elevated` | `0 2px 8px` medium | `--surface-elevated` | KPIs, key metrics, important sections |
| Flat (default) | `.node` | None | `--surface` | Body content, standard sections, most cards |
| Recessed | `.node--recessed` | `inset 0 1px 3px` | `color-mix(--bg 70%, --surface 30%)` | Code blocks, secondary content, detail panels |
| Glass | `.node--glass` | None | `--surface` 60% + `backdrop-filter: blur(12px)` | Overlay effects (use sparingly) |

**Sources:** [references/css-patterns.md:89-159](), [SKILL.md:116-119]()

### Node Label Pattern

The `.node__label` class provides monospace, uppercase section labels with optional colored dot indicators.

```mermaid
graph LR
    NodeLabel[".node__label"]
    
    NodeLabel --> FontFamily["font-family: --font-mono"]
    NodeLabel --> Size["font-size: 10px"]
    NodeLabel --> Transform["text-transform: uppercase"]
    NodeLabel --> Spacing["letter-spacing: 1.5px"]
    NodeLabel --> Color["color: --node-a or semantic color"]
    
    NodeLabel --> Before[".node__label::before<br/>Colored dot indicator<br/>8px circle<br/>currentColor"]
```

**Diagram: Node Label Composition**

**Sources:** [references/css-patterns.md:138-159]()

---

## Layout Patterns

The patterns define responsive grid systems for different diagram types: architecture overviews, pipelines, card grids, and data tables.

### Layout Pattern Types

```mermaid
graph TD
    Layouts["Layout Patterns"]
    
    Layouts --> ArchGrid[".arch-grid<br/>2-column: 260px sidebar + 1fr main<br/>Use: text-heavy architecture diagrams"]
    Layouts --> Pipeline[".pipeline<br/>Horizontal flex with arrows<br/>overflow-x: auto<br/>Use: sequential processes"]
    Layouts --> CardGrid[".card-grid<br/>auto-fit minmax 240px, 1fr<br/>Use: dashboards, metrics, KPI cards"]
    Layouts --> TableWrap[".table-wrap + .table-scroll<br/>Overflow container for wide tables<br/>Use: data comparisons, audits"]
    
    ArchGrid --> ArchSub[".arch-grid__sidebar<br/>.arch-grid__main<br/>.arch-grid__full"]
    Pipeline --> PipelineSub[".pipeline__step: min-width 130px<br/>.pipeline__arrow: flex-shrink 0<br/>.pipeline__parallel: column flex"]
```

**Diagram: Layout Pattern Architecture**

**Sources:** [references/css-patterns.md:383-441]()

### Data Table Pattern

The `.data-table` class provides a complete table styling system with sticky headers, alternating rows, hover states, and responsive scrolling.

| Component | Class | Purpose |
|-----------|-------|---------|
| Wrapper | `.table-wrap` | Container with border and border-radius |
| Scroll container | `.table-scroll` | Enables horizontal scroll for wide tables |
| Table | `.data-table` | Base table styles, `border-collapse: collapse` |
| Header | `.data-table thead` | Sticky header, `position: sticky; top: 0` |
| Header cell | `.data-table th` | Monospace labels, uppercase, `--text-dim` color |
| Body cell | `.data-table td` | Padding, bottom border, `vertical-align: top` |
| Numeric column | `.data-table td.num` | Right-aligned, `tabular-nums`, monospace |
| Wide column | `.data-table .wide` | `min-width: 200px`, `max-width: 500px` for wrapping |
| Alternating rows | `.data-table tbody tr:nth-child(even)` | Subtle `--accent-dim` background |
| Row hover | `.data-table tbody tr:hover` | `--border` background on hover |

**Sources:** [references/css-patterns.md:443-547]()

### Status Indicators

Status badges use the `.status` and `.status--*` modifier classes to indicate match/gap/warning states.

```mermaid
graph LR
    Status[".status<br/>inline-flex, monospace<br/>padding: 3px 10px<br/>border-radius: 6px"]
    
    Status --> Match[".status--match<br/>Green background + text<br/>--green-dim / --green"]
    Status --> Gap[".status--gap<br/>Red background + text<br/>--red-dim / --red"]
    Status --> Warn[".status--warn<br/>Orange background + text<br/>--orange-dim / --orange"]
    Status --> Info[".status--info<br/>Accent background + text<br/>--accent-dim / --accent"]
    
    Status --> Dot[".status-dot<br/>Compact: 8px circle only<br/>No text, just colored dot"]
```

**Diagram: Status Indicator Variants**

Never use emoji for status indicators—always use styled spans.

**Sources:** [references/css-patterns.md:549-605]()

---

## Component Patterns

Reusable component patterns for common UI elements: KPI cards, badges, lists, before/after panels, and collapsible sections.

### KPI Card Pattern

The `.kpi-card` pattern displays large hero numbers with trend indicators and labels.

```mermaid
graph TB
    KPIRow[".kpi-row<br/>Grid: auto-fit minmax 160px<br/>gap: 16px"]
    
    KPIRow --> KPICard[".kpi-card<br/>--surface-elevated background<br/>box-shadow: 0 2px 8px<br/>border-radius: 10px<br/>padding: 20px"]
    
    KPICard --> Value[".kpi-card__value<br/>font-size: 36px<br/>font-weight: 700<br/>tabular-nums<br/>letter-spacing: -1px"]
    
    KPICard --> Label[".kpi-card__label<br/>--font-mono<br/>uppercase<br/>font-size: 10px<br/>letter-spacing: 1.5px<br/>--text-dim color"]
    
    KPICard --> Trend[".kpi-card__trend<br/>font-size: 12px<br/>--font-mono"]
    
    Trend --> TrendUp[".kpi-card__trend--up<br/>Green color"]
    Trend --> TrendDown[".kpi-card__trend--down<br/>Red color"]
```

**Diagram: KPI Card Component Structure**

**Sources:** [references/css-patterns.md:891-947]()

### Before/After Diff Panel Pattern

The `.diff-panels` pattern creates two-column comparisons with color-coded headers.

```mermaid
graph TD
    DiffPanels[".diff-panels<br/>Grid: 1fr 1fr<br/>gap: 0<br/>border + border-radius<br/>overflow: hidden"]
    
    DiffPanels --> HeaderBefore[".diff-panel__header--before<br/>Red-tinted: --red-dim background<br/>border-bottom: 2px --red"]
    DiffPanels --> HeaderAfter[".diff-panel__header--after<br/>Green-tinted: --green-dim background<br/>border-bottom: 2px --green"]
    
    DiffPanels --> BodyBefore[".diff-panel__body<br/>Previous implementation<br/>--surface background"]
    DiffPanels --> BodyAfter[".diff-panel__body<br/>New implementation<br/>--surface background"]
    
    BodyBefore --> Changed[".diff-changed<br/>Highlight changed items<br/>--accent-dim background<br/>border-radius: 3px"]
    BodyAfter --> Changed
```

**Diagram: Before/After Panel Structure**

**Sources:** [references/css-patterns.md:949-1012]()

### Collapsible Section Pattern

Native `<details>/<summary>` elements styled with the `.collapsible` class provide zero-JavaScript disclosure widgets.

| Element | Purpose | Key Styles |
|---------|---------|-----------|
| `details.collapsible` | Container | Border, border-radius, overflow hidden |
| `details.collapsible summary` | Clickable header | Flex layout, gap, cursor pointer, hover background |
| `summary::before` | Chevron indicator | `content: '▸'`, rotates 90deg when `[open]` |
| `.collapsible__body` | Content area | Border-top, padding, shown when details is open |

**Sources:** [references/css-patterns.md:1014-1073]()

### Badge and Tag Pattern

The `.tag` class provides inline categorical labels for elements.

**Sources:** [references/css-patterns.md:839-853]()

### List Pattern Inside Nodes

The `.node-list` pattern styles lists with custom markers positioned absolutely to prevent overflow issues.

**Sources:** [references/css-patterns.md:855-889]()

---

## Animation System

The animation system uses CSS keyframes with staggered timing controlled by a `--i` CSS variable. Animations are choreographed by element role and respect `prefers-reduced-motion`.

### Animation Types and Choreography

```mermaid
graph TB
    Animations["Animation System"]
    
    Animations --> FadeUp["@keyframes fadeUp<br/>translateY 12px → 0<br/>opacity 0 → 1<br/>Use: Cards, sections, body content"]
    
    Animations --> FadeScale["@keyframes fadeScale<br/>scale 0.92 → 1<br/>opacity 0 → 1<br/>Use: KPI cards, badges, status indicators"]
    
    Animations --> DrawIn["@keyframes drawIn<br/>stroke-dashoffset: --path-length → 0<br/>Use: SVG connectors, progress rings, paths"]
    
    Animations --> CountUp["@keyframes countUp<br/>--count: 0 → --target<br/>Uses @property + counter<br/>Use: Hero numbers, metrics"]
    
    Animations --> HoverLift["Hover transition<br/>translateY -2px<br/>box-shadow increase<br/>Use: Interactive cards"]
    
    Animations --> Stagger["Stagger Control<br/>animation-delay: calc(var(--i) * 0.05s)<br/>Set --i per element in HTML"]
    
    Animations --> ReducedMotion["@media prefers-reduced-motion<br/>animation-duration: 0.01ms<br/>transition-duration: 0.01ms"]
```

**Diagram: Animation Types and Application**

### Stagger Control with `--i` Variable

The stagger system uses a `--i` CSS variable set inline on each element to control animation delay. This approach works regardless of DOM structure or interleaved non-animated elements.

```
animation-delay: calc(var(--i, 0) * 0.05s);
```

Important elements get lower `--i` values to appear first. The pattern avoids `nth-child` selectors which break when siblings aren't uniform.

**Sources:** [references/css-patterns.md:692-807](), [SKILL.md:120-121]()

### Animation Choreography Guidelines

| Element Role | Animation | Delay Factor | Rationale |
|--------------|-----------|--------------|-----------|
| Cards, sections | `fadeUp` | `0.05s` | Default entrance, reliable and subtle |
| KPI cards, badges | `fadeScale` | `0.06s` | Scale draws eye to important numbers |
| SVG connectors | `drawIn` | `0.1s` | Reveals flow direction after cards appear |
| Hero numbers | `countUp` | Single animation | Counting motion signals importance |

**Sources:** [references/css-patterns.md:788-797]()

### CSS Counter Animation (No JavaScript)

The `countUp` animation uses `@property` to animate a CSS custom property as an integer, then displays it via `counter()`. This requires no JavaScript and gracefully falls back to showing the final value immediately in browsers without `@property` support.

**Sources:** [references/css-patterns.md:762-786]()

---

## Overflow Protection System

Grid and flex children default to `min-width: auto`, which prevents them from shrinking below their content width. The overflow protection patterns ensure content wraps correctly rather than breaking layouts.

### Overflow Problem and Solutions

```mermaid
graph TB
    Problem["Overflow Problem<br/>Grid/flex children: min-width: auto<br/>Long text, inline code badges<br/>cannot shrink, blow out containers"]
    
    Problem --> Global["Global Rule<br/>.grid > *, .flex > * min-width: 0<br/>body overflow-wrap: break-word"]
    
    Problem --> Comparison["Side-by-side Panels<br/>.comparison > * min-width: 0<br/>overflow-wrap: break-word"]
    
    Problem --> ListMarker["List Marker Pattern<br/>WRONG: li display: flex creates anonymous flex item<br/>RIGHT: li position: relative + ::before absolute"]
    
    Global --> Solution["Content shrinks and wraps correctly"]
    Comparison --> Solution
    ListMarker --> Solution
```

**Diagram: Overflow Protection Strategies**

### Never Use `display: flex` on `<li>` for Markers

Using `display: flex` on a list item to position a `::before` marker creates an **anonymous flex item** for the remaining text content. That anonymous flex item gets `min-width: auto` and you cannot set `min-width: 0` on anonymous boxes. Lines with many inline `<code>` badges will overflow their container with no CSS fix possible.

**Correct Pattern:**
```
li {
  padding-left: 14px;
  position: relative;
}
li::before {
  content: '›';
  position: absolute;
  left: 0;
}
```

This allows the text content to wrap normally because it's not part of a flex container.

**Sources:** [references/css-patterns.md:161-229](), [SKILL.md:223-224]()

---

## Mermaid Zoom Controls

Every Mermaid diagram container (`.mermaid-wrap`) must include zoom controls because complex diagrams render too small to read comfortably. The pattern provides button controls, Ctrl/Cmd+scroll zoom, and click-and-drag panning when zoomed.

### Zoom Control Architecture

```mermaid
graph TB
    MermaidWrap[".mermaid-wrap<br/>position: relative<br/>overflow: auto<br/>Contains diagram + controls"]
    
    MermaidWrap --> Controls[".zoom-controls<br/>position: absolute<br/>top: 8px, right: 8px<br/>Three buttons"]
    
    MermaidWrap --> Mermaid[".mermaid<br/>transition: transform 0.2s<br/>transform-origin: top center<br/>transform: scale(--zoom)"]
    
    Controls --> BtnPlus["Button: +<br/>zoomDiagram(btn, 1.2)<br/>Zoom in by 20%"]
    Controls --> BtnMinus["Button: −<br/>zoomDiagram(btn, 0.8)<br/>Zoom out by 20%"]
    Controls --> BtnReset["Button: ⟲<br/>resetZoom(btn)<br/>Reset to 1x"]
    
    MermaidWrap --> ScrollZoom["wheel event listener<br/>If Ctrl/Cmd pressed<br/>Factor: deltaY < 0 ? 1.1 : 0.9<br/>Range: 0.3x to 5x"]
    
    MermaidWrap --> ClickDrag["mousedown/move/up listeners<br/>Only when zoom > 1<br/>cursor: grab/grabbing<br/>Scrolls container"]
    
    Mermaid --> DataZoom["data-zoom attribute<br/>Stores current zoom level<br/>Read by all zoom functions"]
```

**Diagram: Mermaid Zoom Control System**

### Zoom Control Functions

| Function | Purpose | Parameters |
|----------|---------|------------|
| `zoomDiagram(btn, factor)` | Multiply current zoom by factor | `btn`: button element, `factor`: 1.2 (in) or 0.8 (out) |
| `resetZoom(btn)` | Reset zoom to 1x | `btn`: button element |
| `updateZoomState(wrap)` | Toggle `.is-zoomed` class | `wrap`: `.mermaid-wrap` element |

The zoom level is stored in `target.dataset.zoom` and applied via `transform: scale()`. The cursor changes to `grab` when zoomed (via `.is-zoomed` class) and `grabbing` during panning (via `.is-panning` class).

**Sources:** [references/css-patterns.md:230-381](), [SKILL.md:224-225]()

---

## Generated Image Patterns

Optional AI-generated illustrations can be embedded as base64 data URIs when `surf-cli` is available. Three container patterns support different layout contexts.

### Image Container Types

```mermaid
graph LR
    Images["Generated Image Patterns"]
    
    Images --> HeroBanner[".hero-img-wrap<br/>Full-width, fixed height 240px<br/>object-fit: cover<br/>Gradient fade ::after overlay<br/>Use: Page headers"]
    
    Images --> InlineIllus[".illus figure<br/>Centered, max-width 480px<br/>Border + shadow<br/>figcaption below<br/>Use: Conceptual illustrations"]
    
    Images --> AccentImg[".accent-img<br/>float: right, max-width 200px<br/>margin: 0 0 16px 24px<br/>Use: Supporting visuals"]
    
    HeroBanner --> AspectRatio1["Generate: --aspect-ratio 16:9"]
    InlineIllus --> AspectRatio2["Generate: --aspect-ratio 1:1 or 4:3"]
    AccentImg --> AspectRatio3["Generate: --aspect-ratio 1:1"]
```

**Diagram: Generated Image Layout Patterns**

**Sources:** [references/css-patterns.md:1075-1180](), [SKILL.md:71-93]()

---

## Pattern Usage Guidelines

### When to Use Each Pattern

| Pattern Category | Use When |
|------------------|----------|
| `.node` base card | Any diagram element that needs containment and borders |
| `.node--hero` | Executive summaries, focal elements that must dominate viewport on load |
| `.node--elevated` | KPIs, key metrics, sections that deserve extra attention |
| `.node--recessed` | Code blocks, secondary content, detail that supports primary content |
| `.arch-grid` | Text-heavy architecture diagrams with sidebar navigation |
| `.pipeline` | Sequential processes that flow horizontally |
| `.card-grid` | Dashboards, metrics grids, collections of similar items |
| `.data-table` | Any tabular data (audits, comparisons, feature matrices) |
| `.kpi-card` | Hero numbers, metrics with trend indicators |
| `.diff-panels` | Before/after comparisons, migration documentation |
| `.collapsible` | Lower-priority content (file maps, decision logs, reference sections) |
| `.mermaid-wrap` + zoom | Every Mermaid diagram without exception |

### Quality Checks Related to CSS Patterns

Before delivering a diagram, verify these pattern-specific requirements:

1. **Overflow Check**: Resize browser to different widths. No content should clip or escape containers. Every grid/flex child needs `min-width: 0`. Side-by-side panels need `overflow-wrap: break-word`. Lists must use absolute positioning for markers, never `display: flex` on `<li>`.

2. **Mermaid Zoom Controls**: Every `.mermaid-wrap` container must have zoom controls (+/−/reset buttons), Ctrl/Cmd+scroll zoom, and click-and-drag panning. Cursor changes to `grab` when zoomed, `grabbing` while dragging.

3. **Both Themes**: Toggle OS between light and dark mode. Both should look intentional, not broken. All custom properties must have values in both `:root` and `@media (prefers-color-scheme)`.

4. **Animation Respect**: Verify `@media (prefers-reduced-motion)` overrides all animations to near-instant duration.

**Sources:** [SKILL.md:217-226]()

---

## Related Patterns and Integration

The CSS patterns integrate with external libraries and navigation components documented in other reference pages:

- For Mermaid.js theming, CDN imports, and initialization: see [External Libraries Configuration](#5.2)
- For Chart.js configuration and data visualization: see [External Libraries Configuration](#5.2)
- For anime.js orchestrated multi-element sequences: see [External Libraries Configuration](#5.2)
- For sticky sidebar TOC and horizontal scrollable navigation: see [Responsive Navigation Pattern](#5.3)
- For how these patterns fit into the generation workflow: see [The Four-Phase Workflow](#2.1)

**Sources:** [SKILL.md:42-50](), [references/css-patterns.md:1-5]()

---

# Page: External Libraries Configuration

# External Libraries Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/libraries.md](references/libraries.md)

</details>



## Purpose and Scope

This document specifies the CDN-loaded external libraries used by the visual-explainer system and their configuration patterns. All libraries are loaded via CDN to maintain a no-build-step architecture and produce self-contained HTML outputs. The reference file at `references/libraries.md` serves as the single source of truth for import URLs, initialization code, and theming strategies.

The four external dependencies are:
- **Mermaid.js v11**: Automatic graph layout for flowcharts, sequences, ER diagrams, state machines, and mind maps
- **Chart.js v4**: Data visualizations for dashboards and metrics
- **anime.js v3.2.2**: Orchestrated multi-element animation sequences
- **Google Fonts API**: Custom typography to avoid default system fonts

For CSS-based patterns that don't require external JavaScript, see [CSS Patterns Reference](#5.1). For navigation component patterns, see [Responsive Navigation Pattern](#5.3).

**Sources:** [references/libraries.md:1-3](), [SKILL.md:194-214]()

---

## Library Selection Strategy

The system follows a **minimalist inclusion policy**: only load libraries that provide functionality impossible or impractical with pure CSS/HTML. Most generated diagrams require zero external JavaScript.

```mermaid
graph TD
    CONTENT["Content Analysis"]
    
    CONTENT --> Q1{"Needs automatic<br/>graph layout?"}
    Q1 -->|"Yes - flowchart,<br/>sequence, ER,<br/>state machine"| MERMAID["Import Mermaid.js"]
    Q1 -->|"No - static cards,<br/>manual layout"| NOCHART
    
    CONTENT --> Q2{"Needs data<br/>visualizations?"}
    Q2 -->|"Yes - bar charts,<br/>line charts, pie"| CHART["Import Chart.js"]
    Q2 -->|"No - can use<br/>CSS/SVG"| NOCHART
    
    CONTENT --> Q3{"Needs orchestrated<br/>animations?"}
    Q3 -->|"Yes - 10+ elements<br/>with stagger"| ANIME["Import anime.js"]
    Q3 -->|"No - CSS animation<br/>sufficient"| NOCHART
    
    CONTENT --> Q4{"Needs distinctive<br/>typography?"}
    Q4 -->|"Always - avoid<br/>system defaults"| FONTS["Import Google Fonts"]
    
    NOCHART["Pure CSS/HTML"]
    
    MERMAID --> OUTPUT["Generated HTML"]
    CHART --> OUTPUT
    ANIME --> OUTPUT
    FONTS --> OUTPUT
    NOCHART --> OUTPUT
```

**Library Usage Decision Matrix**

| Use Case | Mermaid.js | Chart.js | anime.js | Google Fonts |
|----------|-----------|----------|----------|--------------|
| Text-heavy architecture cards | ❌ | ❌ | Optional | ✅ |
| Flowchart with 10+ nodes | ✅ | ❌ | Optional | ✅ |
| Data table with metrics | ❌ | Optional | Optional | ✅ |
| Dashboard with bar charts | ❌ | ✅ | Optional | ✅ |
| Sequence diagram | ✅ | ❌ | Optional | ✅ |
| ER diagram | ✅ | ❌ | Optional | ✅ |
| Simple KPI cards | ❌ | ❌ | Optional | ✅ |

**Sources:** [references/libraries.md:1-9](), [SKILL.md:50-66]()

---

## Mermaid.js Configuration

### CDN Import Patterns

Mermaid v11 uses ES module imports. Two import patterns exist depending on layout requirements:

**Standard Import** (dagre layout only):
```html
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
  mermaid.initialize({ startOnLoad: true, /* ... */ });
</script>
```

**ELK Layout Import** (required for `layout: 'elk'`):
```html
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
  import elkLayouts from 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk/dist/mermaid-layout-elk.esm.min.mjs';
  
  mermaid.registerLayoutLoaders(elkLayouts);
  mermaid.initialize({ startOnLoad: true, layout: 'elk', /* ... */ });
</script>
```

**Critical constraint:** Without the `@mermaid-js/layout-elk` import and `registerLayoutLoaders()` call, `layout: 'elk'` silently falls back to dagre. The ELK package is not bundled in the core Mermaid distribution.

**Sources:** [references/libraries.md:11-31]()

---

### Initialization and Theme System

```mermaid
graph LR
    INIT["mermaid.initialize()"]
    
    INIT --> THEME{"theme: ?"}
    THEME -->|"'base'"| FULL["Full themeVariables<br/>customization"]
    THEME -->|"'default', 'dark',<br/>'forest', 'neutral'"| LIMITED["Most themeVariables<br/>ignored"]
    
    INIT --> LOOK{"look: ?"}
    LOOK -->|"'classic'"| CLEAN["Clean straight lines"]
    LOOK -->|"'handDrawn'"| SKETCHY["Wiggly whiteboard<br/>aesthetic"]
    
    INIT --> LAYOUT{"layout: ?"}
    LAYOUT -->|"'dagre'<br/>(default)"| DAGRE["Standard hierarchical<br/>layout"]
    LAYOUT -->|"'elk'"| ELK["Advanced layout<br/>requires elkLayouts import"]
    
    FULL --> VARS["themeVariables:<br/>primaryColor,<br/>primaryBorderColor,<br/>primaryTextColor,<br/>lineColor, etc."]
    
    VARS --> ISDARK{"isDark?"}
    ISDARK -->|"true"| DARKVALS["Dark palette values"]
    ISDARK -->|"false"| LIGHTVALS["Light palette values"]
    
    DARKVALS --> RENDER["Mermaid renders SVG<br/>with static colors"]
    LIGHTVALS --> RENDER
```

**Mandatory theme configuration:** Always use `theme: 'base'` — it is the only Mermaid theme that respects all `themeVariables` overrides. The built-in themes ignore most customization attempts.

**Example initialization:**
```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({
  startOnLoad: true,
  theme: 'base',
  look: 'classic',
  themeVariables: {
    primaryColor: isDark ? '#2d1b69' : '#ede9fe',
    primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
    primaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
    lineColor: isDark ? '#6b7280' : '#9ca3af',
    fontSize: '16px',
    fontFamily: 'var(--font-body)',
  }
});
```

**Sources:** [references/libraries.md:33-69](), [SKILL.md:67-68]()

---

### CSS Override Strategy

Mermaid generates SVG with its own class names. CSS overrides provide pixel-perfect control beyond what `themeVariables` can express.

```mermaid
graph TD
    MERMAID["Mermaid Renders SVG"]
    
    MERMAID --> THEMEVARS["themeVariables<br/>set at init"]
    THEMEVARS --> STATIC["Static colors baked<br/>into SVG attributes"]
    
    MERMAID --> CSSCLASSES["SVG element classes:<br/>.nodeLabel<br/>.edgeLabel<br/>.node rect<br/>.edge-pattern-solid"]
    
    CSSCLASSES --> CSSOVERRIDE["CSS overrides in<br/><style> block"]
    
    CSSOVERRIDE --> FORCE["!important flags<br/>override SVG attrs"]
    
    FORCE --> DYNAMIC["CSS custom properties<br/>var(--text)<br/>var(--bg)<br/>respond to prefers-color-scheme"]
```

**Critical override for reactive theming:**
```css
/* Without these, classDef color: values hardcode and break in opposite theme */
.mermaid .nodeLabel { 
  color: var(--text) !important; 
}
.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important; 
}
.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}
```

This pattern solves the **static initialization problem**: Mermaid reads `isDark` once at page load and cannot react to theme changes. By forcing node/edge labels to use CSS variables with `!important`, the text colors update when the OS theme changes without requiring a page reload.

**Additional override targets:**
- `.node rect`, `.node circle`, `.node polygon` — shape styling
- `.edge-pattern-solid` — edge line weights
- `.actor` — sequence diagram actors
- `.messageText` — sequence diagram messages
- `.er.entityBox` — ER diagram entities
- `.mindmap-node rect` — mind map nodes

**Sources:** [references/libraries.md:105-173]()

---

### classDef Constraints and Workarounds

Mermaid's `classDef` directive defines node styling inside the diagram source code, but it has severe limitations:

```mermaid
graph TD
    CLASSDEF["classDef directive"]
    
    CLASSDEF --> LIMIT1["Cannot use CSS<br/>custom properties"]
    CLASSDEF --> LIMIT2["Cannot use JS<br/>ternaries"]
    CLASSDEF --> LIMIT3["Cannot reference<br/>page variables"]
    
    LIMIT1 --> STATIC["Only static values:<br/>classDef highlight fill:#abc"]
    LIMIT2 --> STATIC
    LIMIT3 --> STATIC
    
    STATIC --> PROBLEM["Hardcoded color breaks<br/>in opposite theme"]
    
    PROBLEM --> SOLUTION["Two-part solution"]
    
    SOLUTION --> RULE1["Rule 1: Never set<br/>color: in classDef"]
    SOLUTION --> RULE2["Rule 2: Use semi-transparent<br/>fills (8-digit hex)"]
    
    RULE1 --> CSSOVERRIDE["Let CSS !important<br/>handle text color"]
    RULE2 --> ALPHA["fill:#b5761433<br/>stroke:#b57614"]
    
    ALPHA --> LAYERING["Transparent tint layers<br/>over any background"]
```

**Safe classDef pattern:**
```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
classDef muted fill:#7c6f6411,stroke:#7c6f6444,stroke-width:1px
```

The alpha values (`33` = 20%, `44` = 27%, `55` = 33%, `77` = 47%) create tints that work in both light and dark modes. Opaque fills like `fill:#fefce8` render as bright boxes in dark mode.

**Never do this:**
```
classDef bad fill:#f0f9ff,color:#1e40af,stroke:#3b82f6
```

The `color:` hardcodes text to blue, which is unreadable on light backgrounds. The opaque fill only works in light mode.

**Sources:** [references/libraries.md:175-189]()

---

### Dark Mode Handling

Mermaid's static initialization creates a **one-time read, cannot update** constraint:

```mermaid
stateDiagram-v2
    [*] --> PageLoad
    PageLoad --> ReadPreference: window.matchMedia()
    ReadPreference --> SetIsDark: const isDark = matches
    SetIsDark --> InitMermaid: mermaid.initialize()
    InitMermaid --> BakeColors: themeVariables colors<br/>written to SVG
    BakeColors --> Render: SVG elements created
    Render --> UserChangesTheme: OS theme toggle
    UserChangesTheme --> CSSUpdates: CSS custom properties<br/>update automatically
    UserChangesTheme --> MermaidStatic: Mermaid SVG internals<br/>remain static
    MermaidStatic --> Reload: User must reload page<br/>to update Mermaid
    Reload --> PageLoad
```

**Implementation pattern:**
```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({
  startOnLoad: true,
  theme: 'base',
  themeVariables: {
    primaryColor: isDark ? '#2d1b69' : '#ede9fe',
    primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
    // ... more ternaries
  }
});
```

**Hybrid solution:**
1. Read `isDark` once at page load
2. Use JavaScript ternaries for `themeVariables`
3. Use CSS `@media (prefers-color-scheme: dark)` for page styling
4. Force Mermaid text elements to use CSS variables with `!important`

This ensures the page background, containers, and text respond to theme changes, while Mermaid node fills remain static until reload.

**Sources:** [references/libraries.md:325-334]()

---

### Writing Valid Mermaid Syntax

Common parsing failures and their solutions:

**Quote labels with special characters:**
```
✅ A["handleRequest(ctx)"] --> B["DB: query users"]
❌ A[handleRequest(ctx)] --> B[DB: query users]
```

Parentheses, colons, commas, brackets, and ampersands break the parser when unquoted.

**Keep node IDs alphanumeric:**
```
✅ userSvc["User Service"] --> authSvc["Auth Service"]
❌ user-svc["User Service"] --> auth:svc["Auth Service"]
```

Put readable names in labels, not IDs.

**Limit diagram size:**
- Max 15-20 nodes per diagram for readability
- Use `subgraph` blocks to group related nodes
- Split large systems into multiple diagrams

**stateDiagram-v2 label restrictions:**
```
❌ Draft --> Review: submit()<br/>with comment
✅ Draft --> Review: submit_with_comment
```

State diagram labels cannot contain:
- `<br/>` tags (only work in flowcharts)
- Parentheses in label text
- Multiple colons

**Workaround:** Use `flowchart LR` instead of `stateDiagram-v2` for complex labels. Flowcharts support quoted labels (`|"label: with special chars"|`) and `<br/>` line breaks.

**Arrow semantics:**

| Syntax | Meaning | Use Case |
|--------|---------|----------|
| `-->` | Solid | Primary flow |
| `-.->` | Dotted | Async/optional/fallback |
| `==>` | Thick | Critical path |
| `--x` | Cross | Blocked/rejected |
| `-->\|label\|` | Labeled | Decision branches |

**Sources:** [references/libraries.md:190-241]()

---

## Chart.js Configuration

Chart.js provides canvas-based data visualizations for dashboards. Only imported when the diagram contains bar charts, line charts, pie charts, or radar charts.

**CDN import and initialization:**
```html
<script src="https://cdn.jsdelivr.net/npm/chart.js@4/dist/chart.umd.min.js"></script>

<canvas id="myChart" width="600" height="300"></canvas>

<script>
  const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  const textColor = isDark ? '#8b949e' : '#6b7280';
  const gridColor = isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)';
  const fontFamily = getComputedStyle(document.documentElement)
    .getPropertyValue('--font-body').trim() || 'system-ui, sans-serif';

  new Chart(document.getElementById('myChart'), {
    type: 'bar',
    data: { /* ... */ },
    options: {
      responsive: true,
      plugins: {
        legend: { 
          labels: { 
            color: textColor, 
            font: { family: fontFamily } 
          } 
        },
      },
      scales: {
        x: { 
          ticks: { color: textColor, font: { family: fontFamily } }, 
          grid: { color: gridColor } 
        },
        y: { 
          ticks: { color: textColor, font: { family: fontFamily } }, 
          grid: { color: gridColor } 
        },
      }
    }
  });
</script>
```

**Theme integration pattern:**
1. Read `isDark` preference once at page load
2. Use ternaries for all color values in Chart.js config
3. Read `--font-body` CSS variable via `getComputedStyle()` for font consistency
4. Apply theme to: text colors, grid colors, dataset colors, legend colors

**Container styling:**
```css
.chart-container {
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 10px;
  padding: 20px;
  position: relative;
}

.chart-container canvas {
  max-height: 300px;
}
```

**When to use Chart.js vs. pure CSS/SVG:**
- **Use Chart.js:** Interactive charts, animated data transitions, complex multi-dataset comparisons
- **Use pure CSS/SVG:** Simple progress bars, sparklines, static single-metric displays

**Sources:** [references/libraries.md:336-392]()

---

## anime.js Configuration

anime.js orchestrates multi-element animation sequences. Only imported for diagrams with 10+ animated elements requiring staggered timing.

**CDN import and accessibility check:**
```html
<script src="https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"></script>

<script>
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (!prefersReduced) {
    anime({
      targets: '.node',
      opacity: [0, 1],
      translateY: [20, 0],
      delay: anime.stagger(80, { start: 200 }),
      easing: 'easeOutCubic',
      duration: 500,
    });

    anime({
      targets: '.connector path',
      strokeDashoffset: [anime.setDashoffset, 0],
      easing: 'easeInOutCubic',
      duration: 800,
      delay: anime.stagger(150, { start: 600 }),
    });
  }
</script>
```

**Animation role patterns:**

| Role | Animation | Use Case |
|------|-----------|----------|
| Cards/nodes | `fadeUp` (opacity + translateY) | Primary content elements |
| Badges/KPIs | `fadeScale` (opacity + scale) | Metrics and status indicators |
| SVG connectors | `drawIn` (strokeDashoffset) | Lines between nodes |
| Hero numbers | `countUp` (numeric interpolation) | Large statistics |

**CSS setup for animated elements:**
```css
.node { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .node { opacity: 1 !important; }
}
```

Initial opacity at 0 prevents flash of unstyled content before animation. The media query ensures full opacity when animations are disabled.

**Stagger timing strategy:**
- Start delay: 200-400ms (allows page to settle)
- Stagger interval: 50-150ms (faster for small elements, slower for large cards)
- Duration: 400-800ms (snappy but not rushed)

**Sources:** [references/libraries.md:394-444](), [SKILL.md:120-121]()

---

## Google Fonts Integration

Custom typography is **mandatory** for every generated diagram. The system explicitly avoids default fonts (Inter, Roboto, Arial, system-ui).

**CDN import pattern:**
```html
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Mono:wght@400;700&family=Outfit:wght@400;500;600;700&display=swap" rel="stylesheet">
```

**Critical parameters:**
- `display=swap`: Ensures text renders with fallback font immediately, swapping to custom font when loaded
- `preconnect`: Reduces DNS lookup latency for font files

**CSS variable setup:**
```css
:root {
  --font-body: 'Outfit', system-ui, sans-serif;
  --font-mono: 'Space Mono', 'SF Mono', Consolas, monospace;
}
```

Fallback fonts provide offline resilience when CDN is unreachable.

**Rotation strategy:** The system varies font pairings across generated diagrams to prevent visual monotony. Never use the same pairing twice consecutively.

**Font pairing reference table:**

| Body/Headings | Mono/Labels | Aesthetic Feel |
|---------------|-------------|----------------|
| Outfit | Space Mono | Clean geometric, modern |
| Instrument Serif | JetBrains Mono | Editorial, refined |
| Sora | IBM Plex Mono | Technical, precise |
| DM Sans | Fira Code | Friendly, developer-focused |
| Fraunces | Source Code Pro | Warm, distinctive |
| Manrope | Martian Mono | Soft, contemporary |
| Bricolage Grotesque | Fragment Mono | Bold, characterful |
| Geist | Geist Mono | Vercel-inspired, sharp |
| Plus Jakarta Sans | Azeret Mono | Rounded, approachable |

**Font selection by aesthetic direction:**
- **Terminal aesthetic:** Monospace everywhere (Space Mono, JetBrains Mono)
- **Editorial aesthetic:** Serif headings (Instrument Serif, Crimson Pro) + sans body
- **Blueprint aesthetic:** Technical sans (Sora, Manrope) + precise mono
- **Neon dashboard:** Bold display (Bricolage Grotesque, Red Hat Display)
- **Paper/ink aesthetic:** Warm serif (Fraunces, Crimson Pro)

**Sources:** [references/libraries.md:446-483](), [SKILL.md:98-99]()

---

## Integration Patterns Summary

The following table maps library imports to their trigger conditions and required code patterns:

| Library | Import Trigger | Initialization Location | Theme Pattern | Fallback Behavior |
|---------|---------------|------------------------|---------------|-------------------|
| Mermaid.js | Any diagram with graph/sequence/ER/state syntax | `<script type="module">` in `<head>` or before `</body>` | Read `isDark` at init, use ternaries in `themeVariables` | N/A - required for diagram types that use it |
| @mermaid-js/layout-elk | `layout: 'elk'` specified in config | Same as Mermaid, before `initialize()` | N/A - layout only | Silent fallback to dagre if not imported |
| Chart.js | Dashboard/metrics with bar/line/pie charts | `<script>` before chart creation | Read `isDark` at init, use ternaries in config | Use CSS/SVG alternatives |
| anime.js | 10+ elements with staggered animations | `<script>` before animation calls | N/A - timing only | CSS animation-delay fallback |
| Google Fonts | Every diagram | `<link>` in `<head>` with `display=swap` | N/A - static | System font stack fallback |

**Self-containment strategy:**
All libraries load via CDN with version pinning. Generated HTML files remain fully self-contained—no local dependencies or build artifacts. Browser caching ensures offline functionality after first load.

**Sources:** [references/libraries.md:1-483](), [SKILL.md:194-214]()

---

# Page: Responsive Navigation Pattern

# Responsive Navigation Pattern

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/responsive-nav.md](references/responsive-nav.md)

</details>



This document describes the sticky navigation pattern used in multi-section HTML pages generated by the visual-explainer system. The pattern provides a sidebar table of contents (TOC) on desktop that transforms into a horizontal scrollable bar on mobile, with automatic scroll spy highlighting powered by IntersectionObserver.

For general layout patterns and CSS utilities, see [CSS Patterns Reference](#5.1). For JavaScript library configuration, see [External Libraries Configuration](#5.2).

**Sources:** [references/responsive-nav.md:1-213](), [SKILL.md:49]()

---

## When to Use

The responsive navigation pattern is appropriate for pages with **4 or more sections** that benefit from quick navigation. Pages with fewer than 4 sections should omit the TOC to avoid clutter.

Typical use cases include:
- `/diff-review` output (9 sections: Executive Summary, KPI Dashboard, Architecture Compare, Code Review, Decision Log, etc.)
- `/plan-review` output (9 sections: Plan Summary, Impact Dashboard, Current/Planned Architecture, Risk Assessment, etc.)
- `/project-recap` output (8 sections: Project Identity, Architecture Snapshot, Decision Log, Cognitive Debt, etc.)
- Multi-section dashboards or long-form documentation pages

**Sources:** [references/responsive-nav.md:209-210](), [SKILL.md:15](), [SKILL.md:49]()

---

## DOM Structure and Class Hierarchy

The navigation pattern requires a specific DOM hierarchy using a two-column CSS Grid layout.

### Component Structure

```mermaid
graph TD
    body["body element"]
    wrap[".wrap container<br/>(CSS Grid)"]
    toc[".toc navigation<br/>(first child)"]
    main[".main content<br/>(second child)"]
    
    tocTitle[".toc-title<br/>('Contents')"]
    tocLinks["nav a links<br/>(href='#s1', '#s2', etc.)"]
    
    pageTitle["h1 + p.subtitle"]
    sections["section headings<br/>with IDs"]
    s1["div#s1.sec-head"]
    s2["div#s2.sec-head"]
    content["section content"]
    
    body --> wrap
    wrap --> toc
    wrap --> main
    
    toc --> tocTitle
    toc --> tocLinks
    
    main --> pageTitle
    main --> sections
    sections --> s1
    sections --> s2
    sections --> content
    
    tocLinks -.href.-> s1
    tocLinks -.href.-> s2
```

**Key structural requirements:**
- `.wrap` is the outer container with CSS Grid layout
- `.toc` must be the **first child** of `.wrap` for proper grid positioning
- `.main` must be the **second child** containing all page content
- Every section heading requires a unique `id` attribute (`id="s1"`, `id="s2"`, etc.)
- TOC links use `href` attributes matching section IDs
- TOC link text should be kept short (truncate long section names)

**Sources:** [references/responsive-nav.md:5-42]()

---

## Desktop Layout: Sticky Sidebar

### Grid Configuration

On desktop viewports (>1000px), the layout uses a two-column grid with the TOC in a narrow left column:

```css
.wrap {
  max-width: 1400px;
  margin: 0 auto;
  display: grid;
  grid-template-columns: 170px 1fr;
  gap: 0 40px;
}
.main { min-width: 0; }
```

The `.main` container requires `min-width: 0` to prevent grid children from overflowing their track (see [Overflow Protection Techniques](#9.5) for details).

**Sources:** [references/responsive-nav.md:46-55]()

### Sticky Positioning

The `.toc` element uses `position: sticky` to remain visible during scroll:

```mermaid
graph LR
    viewport["Viewport<br/>(scrolling)"]
    toc["nav.toc<br/>position: sticky<br/>top: 24px<br/>align-self: start"]
    content[".main content<br/>(flows normally)"]
    
    viewport --> toc
    viewport --> content
    
    toc -.sticks to.-> top["Viewport top + 24px<br/>(fixed during scroll)"]
    content -.scrolls.-> bottom["Viewport bottom"]
```

Key CSS properties:
- `position: sticky` with `top: 24px` keeps the TOC 24px from viewport top
- `align-self: start` aligns to grid row start (prevents stretching)
- `grid-row: 1 / -1` spans all grid rows to maintain sidebar behavior
- `max-height: calc(100dvh - 48px)` prevents TOC from exceeding viewport height
- `overflow-y: auto` enables scrolling for long TOCs

**Sources:** [references/responsive-nav.md:59-71]()

### Visual Styling

The TOC uses subtle visual cues to indicate the current section:

| Element | Styling | Purpose |
|---------|---------|---------|
| `.toc-title` | 9px mono uppercase, `letter-spacing: 2px` | Visual label, hidden on mobile |
| `.toc a` | 11px, `color: var(--text-dim)` | Default link state |
| `.toc a:hover` | `color: var(--text)`, `background: var(--surface2)` | Hover feedback |
| `.toc a.active` | `color: var(--text)`, `border-left: 2px solid var(--accent)` | Current section indicator |

The `.active` class is dynamically applied by the scroll spy script (see [Scroll Spy Implementation](#scroll-spy-implementation) below).

**Sources:** [references/responsive-nav.md:72-98]()

---

## Mobile Transformation

### Horizontal Scrollable Bar

At viewport widths ≤1000px, the TOC transforms from a vertical sidebar to a horizontal sticky bar:

```mermaid
graph TD
    subgraph Desktop["Desktop (>1000px)"]
        deskLayout["CSS Grid:<br/>170px | 1fr"]
        deskTOC["Vertical sidebar<br/>position: sticky<br/>left column"]
        deskMain["Content<br/>right column"]
        deskLayout --> deskTOC
        deskLayout --> deskMain
    end
    
    subgraph Mobile["Mobile (≤1000px)"]
        mobLayout["CSS Grid:<br/>1fr (single column)"]
        mobTOC["Horizontal bar<br/>display: flex<br/>overflow-x: auto<br/>position: sticky top: 0"]
        mobMain["Content<br/>padding-top: 20px"]
        mobLayout --> mobTOC
        mobLayout --> mobMain
    end
    
    Desktop -.@media.-> Mobile
```

### Layout Reconfiguration

The media query at `@media (max-width: 1000px)` applies these transformations:

| Property | Desktop | Mobile | Reason |
|----------|---------|--------|--------|
| `.wrap` grid | `170px 1fr` | `1fr` | Single column layout |
| `.toc` display | block | `flex` | Horizontal layout |
| `.toc` position | sticky (in grid flow) | sticky (`top: 0`) | Sticks to viewport top |
| `.toc` overflow | `overflow-y: auto` | `overflow-x: auto` | Horizontal scroll |
| `.toc` z-index | auto | `200` | Above page content |
| `.toc-title` | visible | `display: none` | Saves horizontal space |
| `.toc a` border | `border-left` | `border-bottom` | Horizontal indicator |

**Sources:** [references/responsive-nav.md:105-149]()

### Edge-to-Edge Extension

The mobile TOC uses negative margins to bleed to viewport edges while maintaining content padding:

```css
.toc {
  margin: 0 -40px;
  padding-left: 40px;
  padding-right: 40px;
}
```

This ensures the background and border extend full-width while link content aligns with body padding. The margin values should match the page's `body` padding.

**Sources:** [references/responsive-nav.md:122-124]()

### Scroll Target Offset

Mobile requires an additional offset to prevent sticky TOC from covering section headings:

```css
.sec-head { scroll-margin-top: 52px; }
```

This ensures that when a TOC link is clicked and `scrollIntoView` is triggered, the heading clears the sticky bar by 52px.

**Sources:** [references/responsive-nav.md:148]()

---

## Scroll Spy Implementation

### IntersectionObserver Configuration

The scroll spy uses the `IntersectionObserver` API to automatically highlight the current section in the TOC:

```mermaid
graph TB
    script["Scroll Spy Script"]
    
    init["Initialize"]
    getTOC["Get #toc element"]
    getLinks["querySelectorAll('a')"]
    buildSections["Build sections array:<br/>{id, el, link}"]
    
    observer["new IntersectionObserver"]
    callback["Observer callback"]
    rootMargin["rootMargin: '-10% 0px -80% 0px'"]
    
    intersect["entry.isIntersecting?"]
    removeActive["links.forEach<br/>classList.remove('active')"]
    findMatch["find matching section"]
    addActive["link.classList.add('active')"]
    autoScroll["Mobile: scrollIntoView<br/>(behavior: 'smooth'<br/>inline: 'center')"]
    
    observe["sections.forEach<br/>observer.observe"]
    
    script --> init
    init --> getTOC
    getTOC --> getLinks
    getLinks --> buildSections
    
    buildSections --> observer
    observer --> rootMargin
    observer --> callback
    
    callback --> intersect
    intersect -->|yes| removeActive
    removeActive --> findMatch
    findMatch --> addActive
    addActive --> autoScroll
    
    observer --> observe
```

### Key Implementation Details

**Observer Configuration:**
```javascript
const observer = new IntersectionObserver(entries => {
  // callback implementation
}, { rootMargin: '-10% 0px -80% 0px' });
```

The `rootMargin` shrinks the intersection viewport by 10% from top and 80% from bottom, meaning a section is considered "active" when its heading enters the top 10-20% of the viewport. This works well with sticky headers and provides intuitive highlighting.

**Sources:** [references/responsive-nav.md:171-187]()

### Mobile Auto-Scroll

On mobile, when a section becomes active, its TOC link automatically scrolls into view:

```javascript
if (window.innerWidth <= 1000) {
  match.link.scrollIntoView({
    behavior: 'smooth', 
    block: 'nearest', 
    inline: 'center'
  });
}
```

This ensures the active tab is always visible in the horizontal scrollable bar, even when the user scrolls the page without interacting with the TOC.

**Sources:** [references/responsive-nav.md:179-183]()

### Click Handler

TOC links include a click handler for smooth scrolling behavior:

```mermaid
graph LR
    click["link.addEventListener('click')"]
    prevent["e.preventDefault()"]
    getID["getAttribute('href').slice(1)"]
    getEl["document.getElementById(id)"]
    scroll["el.scrollIntoView<br/>(behavior: 'smooth'<br/>block: 'start')"]
    history["history.replaceState<br/>(updates URL hash)"]
    
    click --> prevent
    prevent --> getID
    getID --> getEl
    getEl --> scroll
    scroll --> history
```

This provides smooth scrolling to sections instead of instant jumps, and updates the URL hash for shareability.

**Sources:** [references/responsive-nav.md:191-202]()

---

## Integration with Templates

### Template Inclusion Pattern

The responsive navigation pattern is included in templates when generating multi-section pages. The workflow references `responsive-nav.md` before structure phase:

```mermaid
graph TD
    workflow["Agent Workflow"]
    structure["Structure Phase"]
    check["Page has 4+ sections?"]
    read["Read responsive-nav.md"]
    insert["Insert navigation DOM"]
    css["Apply TOC CSS"]
    js["Include scroll spy script"]
    render["Render page"]
    
    workflow --> structure
    structure --> check
    check -->|yes| read
    check -->|no| render
    read --> insert
    insert --> css
    css --> js
    js --> render
```

The reference file is consulted during the Structure phase, as specified in the workflow definition.

**Sources:** [SKILL.md:49](), [references/responsive-nav.md:206-212]()

### Placement in HTML Structure

The scroll spy script must be placed before `</body>`, after any Mermaid initialization scripts:

```html
<!-- After Mermaid init (if present) -->
<script>
(function() {
  // scroll spy implementation
})();
</script>
</body>
```

This ensures all section elements exist in the DOM before the IntersectionObserver attempts to observe them.

**Sources:** [references/responsive-nav.md:156-204]()

---

## Customization Points

### Adjustable Parameters

The pattern provides several customization points for different page layouts:

| Parameter | Default | Adjustment Guidance |
|-----------|---------|---------------------|
| `grid-template-columns` | `170px 1fr` | Increase to `200px` for longer section names |
| `max-width` | `1400px` | Match page's content width |
| `gap` | `0 40px` | Adjust for tighter/looser spacing |
| `top` | `24px` | Sticky distance from viewport top |
| `rootMargin` | `-10% 0px -80% 0px` | Adjust intersection trigger zone |
| Mobile breakpoint | `1000px` | Match page's responsive breakpoint |
| `scroll-margin-top` | `52px` | Match mobile sticky bar height |

**Sources:** [references/responsive-nav.md:206-212]()

### Accent Color Integration

The active link indicator uses the page's accent color via CSS custom property:

```css
.toc a.active { 
  color: var(--text); 
  border-left-color: var(--accent); 
}
```

Replace `var(--accent)` with the specific accent variable used in the page's theme (e.g., `var(--orange)`, `var(--teal)`, `var(--rose)`) to match the template's color palette.

**Sources:** [references/responsive-nav.md:100]()

### Section ID Conventions

Section IDs follow a simple numeric convention (`s1`, `s2`, `s3`, etc.) that matches TOC link hrefs. This pattern is consistent and avoids encoding issues with special characters in section names.

**Sources:** [references/responsive-nav.md:38-40]()

---

## Technical Constraints

### Browser Compatibility

The pattern uses modern web APIs:
- **CSS Grid**: Required for two-column layout (supported in all modern browsers)
- **CSS `position: sticky`**: Required for sticky behavior (IE11 not supported)
- **IntersectionObserver API**: Required for scroll spy (IE11 not supported)
- **`prefers-color-scheme` media query**: Used for theming (gracefully degrades)

No polyfills are provided; the system targets modern evergreen browsers.

**Sources:** [references/responsive-nav.md:105-149](), [references/responsive-nav.md:171-187]()

### Performance Considerations

The IntersectionObserver is more performant than scroll event listeners because it:
- Runs asynchronously off the main thread
- Batches intersection checks
- Avoids forced synchronous layouts

For pages with many sections (10+), the observer handles all sections efficiently without performance degradation.

**Sources:** [references/responsive-nav.md:171-189]()

---

## Complete Implementation Example

### Minimal Working Structure

```html
<body>
<div class="wrap">
  
  <nav class="toc" id="toc">
    <div class="toc-title">Contents</div>
    <a href="#s1">1. First Section</a>
    <a href="#s2">2. Second Section</a>
  </nav>
  
  <div class="main">
    <h1>Page Title</h1>
    
    <div id="s1" class="sec-head">1 — First Section</div>
    <!-- section content -->
    
    <div id="s2" class="sec-head">2 — Second Section</div>
    <!-- section content -->
  </div>
  
</div>
</body>
```

This minimal structure includes all required class names, ID conventions, and hierarchy relationships necessary for the pattern to function correctly.

**Sources:** [references/responsive-nav.md:9-33]()

---

# Page: Template System

# Template System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



The template system provides three specialized HTML files that serve as the foundation for all generated diagrams. Each template has a distinct color palette, layout strategy, and content specialization. The system automatically routes content to the appropriate template based on semantic analysis of the diagram type and content structure, rather than requiring manual template selection.

For configuration of external libraries loaded by these templates, see [External Libraries Configuration](#5.2). For the CSS patterns used within these templates, see [CSS Patterns Reference](#5.1). For details on individual templates, see [architecture.html Template](#6.1), [mermaid-flowchart.html Template](#6.2), and [data-table.html Template](#6.3).

**Sources:** [SKILL.md:40-45](), [README.md:95-98]()

---

## Template Architecture

The system maintains three HTML template files in the `templates/` directory. Each template is a complete, self-contained HTML document that serves as a reference implementation for a specific category of visual output.

**Template File Structure:**

```mermaid
graph LR
    TEMPLATES["templates/ directory"]
    
    ARCH["architecture.html"]
    MERM["mermaid-flowchart.html"]
    TABLE["data-table.html"]
    
    TEMPLATES --> ARCH
    TEMPLATES --> MERM
    TEMPLATES --> TABLE
    
    ARCH --> ARCHSPEC["CSS Grid layout<br/>Text-heavy cards<br/>Terracotta/Sage palette<br/>Flow arrows"]
    MERM --> MERMSPEC["Mermaid diagrams<br/>Automatic edge routing<br/>Teal/Cyan palette<br/>ELK layout + zoom"]
    TABLE --> TABLESPEC["HTML tables<br/>Structured data<br/>Rose/Cranberry palette<br/>KPI cards + badges"]
```

**Template Design Principles:**

| Template | Primary Specialization | Layout Engine | Color Identity |
|----------|----------------------|---------------|----------------|
| `architecture.html` | Text-heavy architectural overviews | CSS Grid with explicit placement | Terracotta/Sage |
| `mermaid-flowchart.html` | Connected diagrams with relationships | Mermaid.js with ELK algorithm | Teal/Cyan |
| `data-table.html` | Tabular data and comparisons | HTML `<table>` + CSS Grid for KPIs | Rose/Cranberry |

The deliberately different color palettes teach the agent to vary visual output rather than defaulting to a single aesthetic. Each template demonstrates distinct typography, depth tiers, and component patterns.

**Sources:** [SKILL.md:42-45](), [README.md:96-98](), [SKILL.md:52-66]()

---

## Content Routing Logic

The template selection system analyzes content type and information structure to route to the appropriate template. This routing happens in the Structure phase of the workflow (see [The Four-Phase Workflow](#2.1)).

**11 Diagram Types Mapped to 3 Templates:**

```mermaid
graph TD
    ANALYZE["Agent analyzes content"]
    
    ANALYZE --> TYPE1["Flowchart/Pipeline"]
    ANALYZE --> TYPE2["Sequence Diagram"]
    ANALYZE --> TYPE3["ER/Schema"]
    ANALYZE --> TYPE4["State Machine"]
    ANALYZE --> TYPE5["Mind Map"]
    ANALYZE --> TYPE6["Data Flow"]
    ANALYZE --> TYPE7["Architecture<br/>topology-focused"]
    ANALYZE --> TYPE8["Other Connected<br/>Diagrams"]
    ANALYZE --> TYPE9["Architecture<br/>text-heavy"]
    ANALYZE --> TYPE10["Data Table"]
    ANALYZE --> TYPE11["Dashboard"]
    
    TYPE1 --> MERM["mermaid-flowchart.html"]
    TYPE2 --> MERM
    TYPE3 --> MERM
    TYPE4 --> MERM
    TYPE5 --> MERM
    TYPE6 --> MERM
    TYPE7 --> MERM
    TYPE8 --> MERM
    
    TYPE9 --> ARCH["architecture.html"]
    
    TYPE10 --> TBL["data-table.html"]
    TYPE11 --> TBL
```

**Routing Decision Criteria:**

The system evaluates content against specific characteristics:

**Routes to `mermaid-flowchart.html` when:**
- Content requires **automatic edge routing** between connected elements
- Diagram emphasizes **topology and relationships** over detailed descriptions
- Content fits Mermaid diagram types: `graph`, `sequenceDiagram`, `erDiagram`, `stateDiagram-v2`, `mindmap`
- Use cases: processes, flows, time-based interactions, database schemas, state transitions, hierarchical breakdowns, data with labeled edges

**Routes to `architecture.html` when:**
- **Card content matters more than connection topology**
- Nodes need rich descriptions, code references, tool lists, or multi-paragraph explanations
- Content is text-heavy architectural overview where detailed prose is primary
- CSS Grid with explicit placement provides sufficient layout control

**Routes to `data-table.html` when:**
- Content is **structured rows and columns**
- Comparisons, audits, feature matrices, status reports
- Dashboards combining metrics tables with Chart.js visualizations
- HTML `<table>` semantic markup required for accessibility and copy-paste

**Sources:** [SKILL.md:52-66](), [SKILL.md:134-191]()

---

## Template Selection Decision Tree

The agent follows a decision tree during the Structure phase to select the appropriate template:

```mermaid
graph TD
    START["Content Analysis"]
    
    START --> Q1{"Contains connections<br/>or relationships?"}
    
    Q1 -->|"Yes"| Q2{"Card content is<br/>text-heavy with<br/>rich descriptions?"}
    Q1 -->|"No"| Q3{"Structured rows<br/>and columns?"}
    
    Q2 -->|"No, topology matters"| MERM["Read templates/mermaid-flowchart.html<br/>Use Mermaid with ELK layout"]
    Q2 -->|"Yes, prose matters"| Q4{"Can represent<br/>as Mermaid nodes?"}
    
    Q4 -->|"No, too text-heavy"| ARCH["Read templates/architecture.html<br/>Use CSS Grid cards"]
    Q4 -->|"Yes"| MERM
    
    Q3 -->|"Yes"| Q5{"Includes metrics<br/>or Chart.js viz?"}
    Q3 -->|"No"| Q6{"Timeline or<br/>simple hierarchy?"}
    
    Q5 -->|"Yes, dashboard"| TBL["Read templates/data-table.html<br/>Use HTML table + Chart.js"]
    Q5 -->|"No, pure table"| TBL
    
    Q6 -->|"Yes"| CUSTOM["Generate custom CSS<br/>Consult css-patterns.md"]
    Q6 -->|"No, general diagram"| CONSULT["Consult references/<br/>Pick best fit template"]
    
    CONSULT --> MERM
```

**Special Case: Proactive Table Rendering**

The system automatically triggers `data-table.html` generation when detecting imminent ASCII table output in the terminal:

**Trigger Condition:** Table has ≥4 rows OR ≥3 columns

This proactive rendering occurs without user request, converting what would be unreadable box-drawing ASCII into styled HTML.

**Sources:** [SKILL.md:15](), [SKILL.md:162-165]()

---

## Color Palette Separation Strategy

Each template uses a deliberately distinct color palette to prevent the agent from converging on a single visual style. The palettes are baked into the template files and serve as reference implementations.

**Palette Specifications:**

```mermaid
graph LR
    ARCH["architecture.html<br/>Terracotta/Sage"]
    MERM["mermaid-flowchart.html<br/>Teal/Cyan"]
    TBL["data-table.html<br/>Rose/Cranberry"]
    
    ARCH --> ARCHCOLORS["Warm earthy tones<br/>Terracotta accents<br/>Sage greens<br/>Desert-inspired"]
    MERM --> MERMCOLORS["Cool technical tones<br/>Teal primaries<br/>Cyan highlights<br/>Ocean-inspired"]
    TBL --> TBLCOLORS["Bold data tones<br/>Rose accents<br/>Cranberry highlights<br/>Berry-inspired"]
```

| Template | Light Mode Primary | Dark Mode Primary | Accent Range |
|----------|---------------------|-------------------|--------------|
| `architecture.html` | Warm cream/beige | Warm charcoal | Terracotta, sage, sand tones |
| `mermaid-flowchart.html` | Cool white/gray | Deep navy/slate | Teal, cyan, aqua tones |
| `data-table.html` | Neutral white | Rich black | Rose, cranberry, berry tones |

This separation strategy implements the "swap test" principle: if replacing a template's colors with another palette makes outputs indistinguishable, the system has failed to create visual variety.

**Sources:** [SKILL.md:38](), [README.md:96-98]()

---

## Template Reading Strategy

The workflow mandates reading the appropriate template file before generation, rather than memorizing patterns:

**Structure Phase Template Reading:**

```mermaid
sequenceDiagram
    participant Agent
    participant SKILL["SKILL.md workflow"]
    participant Template["templates/*.html"]
    participant Refs["references/*.md"]
    participant Output["Generated HTML"]
    
    Agent->>SKILL: "Read workflow definition"
    SKILL->>Agent: "Enter Structure phase"
    Agent->>Agent: "Determine diagram type"
    Agent->>Template: "Read matching template<br/>(architecture.html OR<br/>mermaid-flowchart.html OR<br/>data-table.html)"
    Agent->>Refs: "Read css-patterns.md<br/>for layout patterns"
    
    alt Multi-section page (4+ sections)
        Agent->>Refs: "Also read responsive-nav.md<br/>for TOC pattern"
    end
    
    Agent->>Output: "Generate HTML with<br/>absorbed patterns"
```

**Why Read Each Time:**

The system intentionally avoids caching or memorization of template patterns. Each generation reads the template fresh to:

1. **Absorb current patterns** rather than outdated memorized versions
2. **Allow template evolution** without retraining the agent
3. **Ensure consistency** with reference implementations
4. **Support customization** by users editing template files directly

Templates serve as executable documentation—the agent learns by reading, not by pre-training.

**Sources:** [SKILL.md:42-49](), [README.md:105]()

---

## Template-Specific Characteristics

Each template demonstrates distinct technical patterns that the agent absorbs and applies:

**`architecture.html` Characteristics:**

- **CSS Grid with explicit `grid-template-rows` and `grid-template-columns`** for precise card placement
- **Flow arrows** rendered as CSS pseudo-elements or inline SVG connectors
- **Depth tiers** via `node--hero`, `node--elevated`, `node--flat`, `node--recessed` classes
- **No automatic layout engine**—positions must be specified explicitly
- **Rich card content:** multi-paragraph descriptions, code blocks, tool lists, nested grids for subsystems

**`mermaid-flowchart.html` Characteristics:**

- **Mermaid.js initialization** with `theme: 'base'` and custom `themeVariables`
- **ELK layout algorithm** via `@mermaid-js/layout-elk` CDN import for complex graphs
- **`look: 'handDrawn'` or `look: 'classic'`** mode selection based on aesthetic direction
- **Mandatory zoom controls:** `+`/`-`/reset buttons, `Ctrl+scroll` zoom, click-drag pan
- **Deep theming via CSS overrides** on `.nodeLabel`, `.edgeLabel`, `.cluster` classes
- **`min-width: 0` on `.mermaid-wrap`** to prevent grid overflow

**`data-table.html` Characteristics:**

- **HTML `<table>` with `<thead>`, `<tbody>`, `<colgroup>`** for semantic structure
- **Sticky `<thead>`** with `position: sticky; top: 0` for scrolling tables
- **KPI card grid** separate from table, using CSS Grid with `repeat(auto-fit, minmax(...))`
- **Status badges** via `<span class="badge badge--success|warning|danger|neutral">`
- **Chart.js integration** for dashboard visualizations
- **`overflow-x: auto` wrapper** for wide tables on narrow viewports

**Sources:** [SKILL.md:134-191](), [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]()

---

## Multi-Section Page Pattern

Pages with 4 or more sections (common for `/diff-review`, `/plan-review`, `/project-recap`) combine template patterns with the responsive navigation system.

**Navigation Integration Across Templates:**

```mermaid
graph TD
    MULTI["Multi-section page<br/>(4+ sections)"]
    
    MULTI --> READ1["Read base template<br/>(architecture.html OR<br/>mermaid-flowchart.html OR<br/>data-table.html)"]
    
    READ1 --> READ2["Also read<br/>references/responsive-nav.md"]
    
    READ2 --> APPLY["Apply patterns:"]
    
    APPLY --> NAV["Add sticky sidebar TOC<br/>(desktop)"]
    APPLY --> MOBILE["Add horizontal scrollable bar<br/>(mobile, ≤768px)"]
    APPLY --> SPY["IntersectionObserver<br/>scroll spy highlighting"]
    APPLY --> OFFSET["scroll-margin-top on sections<br/>for sticky nav clearance"]
```

The responsive navigation pattern is template-agnostic and works with any of the three base templates. It provides section jump links, active section highlighting, and smooth scroll behavior.

**Sources:** [SKILL.md:49](), [references/responsive-nav.md]()

---

## Template Customization

Users can customize templates directly by editing the files in `templates/`. The agent reads these files fresh before each generation, so changes take effect immediately without reinstallation.

**Customization Points:**

| Customization | Files to Edit | Impact |
|---------------|---------------|---------|
| Add new color palette | Any `templates/*.html` | New palette option for that template type |
| Modify layout patterns | `templates/*.html` + `references/css-patterns.md` | Changes layout structure agent learns |
| Add new diagram type | `SKILL.md:52-66` routing table | Routes new type to existing template |
| Create new template | Add `templates/new-template.html` + update `SKILL.md` | Entirely new output category |
| Change output directory | `SKILL.md:124` | Affects `~/.agent/diagrams/` path |

**Template Extension Pattern:**

To add a new template:

1. Create `templates/new-template.html` with distinct color palette
2. Add routing logic to [SKILL.md:52-66]() diagram type table
3. Document specialization and when to use in [SKILL.md:134-191]() section
4. Add reference patterns to `references/css-patterns.md` if needed

The agent will automatically discover and use the new template based on the routing logic.

**Sources:** [README.md:105](), [SKILL.md:42-49]()

---

## Template Selection Examples

**Example 1: Flowchart with connections**
- **Content:** CI/CD pipeline with build → test → deploy steps and error branches
- **Analysis:** Connected process with automatic edge routing needed
- **Selected Template:** `mermaid-flowchart.html`
- **Mermaid Type:** `graph LR` with decision diamonds
- **Reasoning:** Topology and flow matter more than detailed node descriptions

**Example 2: Text-heavy architecture overview**
- **Content:** Microservices architecture with detailed descriptions of each service's responsibilities, tech stack, and API contracts
- **Analysis:** Rich card content with paragraphs, code samples, tool lists
- **Selected Template:** `architecture.html`
- **Layout:** CSS Grid with explicit placement, flow arrows between services
- **Reasoning:** Card content matters more than connection topology

**Example 3: Requirements audit table**
- **Content:** 20 requirements compared against implementation status, with columns for ID, description, status, notes
- **Analysis:** Structured rows and columns, comparison data
- **Selected Template:** `data-table.html`
- **Table Type:** HTML `<table>` with sticky header and status badges
- **Reasoning:** Tabular data requiring semantic markup and scanability

**Example 4: Dashboard with metrics and trends**
- **Content:** Project health KPIs (test coverage, deployment frequency, MTTR) with trend charts
- **Analysis:** Combination of metric cards and Chart.js visualizations
- **Selected Template:** `data-table.html`
- **Components:** KPI card grid + Chart.js bar/line charts + summary table
- **Reasoning:** Dashboard combines structured data with visualizations, both supported by data-table template

**Example 5: State machine with simple labels**
- **Content:** User authentication state transitions (logged out → authenticating → logged in)
- **Analysis:** States with labeled transitions, automatic layout needed
- **Selected Template:** `mermaid-flowchart.html`
- **Mermaid Type:** `stateDiagram-v2` with transition labels
- **Reasoning:** State transitions with automatic layout; simple single-word labels work with stateDiagram

**Example 6: State machine with complex labels**
- **Content:** Order processing with transitions labeled "cancel(orderId)", "curate: true", multi-line descriptions
- **Analysis:** States with labeled transitions requiring special characters
- **Selected Template:** `mermaid-flowchart.html`
- **Mermaid Type:** `flowchart LR` with rounded nodes (NOT `stateDiagram-v2`)
- **Reasoning:** `stateDiagram-v2` parser fails on colons, parentheses, `<br/>`. Flowcharts handle all special characters and support multi-line labels via `<br/>`

**Sources:** [SKILL.md:134-191](), [SKILL.md:154-156]()

---

## Self-Contained Output

All three templates generate **self-contained HTML files** with no external dependencies except CDN-loaded libraries. This design principle ensures diagrams remain functional when shared or archived.

**Embedded Resources:**

```mermaid
graph TD
    HTML["Generated .html file"]
    
    HTML --> INLINE["Inline in <head>"]
    HTML --> CDN["CDN <script>/<link>"]
    HTML --> EMBED["Base64 embedded"]
    
    INLINE --> CSS["All CSS in <style>"]
    INLINE --> FONTS["Google Fonts import"]
    
    CDN --> MERM["Mermaid.js + ELK"]
    CDN --> CHART["Chart.js"]
    CDN --> ANIME["anime.js"]
    
    EMBED --> IMG["AI-generated images<br/>via surf-cli"]
    
    CSS --> CUSTOM["CSS custom properties<br/>Component styles<br/>Animations<br/>Theme definitions"]
```

**No External Assets:**

- **No separate CSS files**—all styles inline in `<style>` tag
- **No separate JavaScript files**—all scripts inline (except CDN libraries)
- **No image files**—AI-generated images embedded as `data:image/png;base64,...` URIs
- **No build step**—templates are direct HTML generation targets

**CDN Dependencies:**

While external, CDN resources are minimal and cached by browsers:

- Mermaid.js v11 + `@mermaid-js/layout-elk` for diagrams
- Chart.js v4 for data visualizations (data-table.html only)
- anime.js v3.2.2 for orchestrated animations (optional)
- Google Fonts API for typography

See [External Libraries Configuration](#5.2) for CDN URLs and initialization patterns.

**Sources:** [SKILL.md:194-214](), [README.md:19]()

---

# Page: architecture.html Template

# architecture.html Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)
- [templates/architecture.html](templates/architecture.html)

</details>



## Purpose and Scope

The `architecture.html` template is the CSS Grid-based output template for **text-heavy architecture overviews** where card content (descriptions, code references, tool lists) matters more than connection topology. It uses a warm terracotta/sage color palette to distinguish it from the teal/cyan [mermaid-flowchart.html](#6.2) template and the rose/cranberry [data-table.html](#6.3) template.

Use this template when:
- Rich textual descriptions are more important than edges between nodes
- Cards need to hold multi-line descriptions, code snippets, or lists
- Manual layout control is preferred over automatic graph layout
- The diagram emphasizes vertical flow with explicit step-by-step progression

For connected diagrams with automatic edge routing, see [mermaid-flowchart.html Template](#6.2). For tabular data and comparisons, see [data-table.html Template](#6.3). For CSS patterns used across all templates, see [CSS Patterns Reference](#5.1).

**Sources:** [SKILL.md:43-45](), [templates/architecture.html:1-23]()

---

## Template Structure Overview

The template follows a single-column vertical flow layout with explicit stacking order. Unlike Mermaid's automatic node positioning, all placement is manual using CSS Grid.

**Template Location and Role**

```mermaid
graph LR
    SKILL["SKILL.md<br/>workflow definition"]
    ANALYZE["Agent analyzes<br/>content type"]
    ARCH["architecture.html<br/>CSS Grid template"]
    OUTPUT["~/.agent/diagrams/<br/>generated file"]
    
    SKILL --> ANALYZE
    ANALYZE -->|"text-heavy<br/>card content"| ARCH
    ARCH --> OUTPUT
    
    ANALYZE -.alternative.-> MERM["mermaid-flowchart.html<br/>for connections"]
    ANALYZE -.alternative.-> TABLE["data-table.html<br/>for tables"]
```

**Sources:** [SKILL.md:40-45](), [templates/architecture.html:1-8]()

---

## Color Palette System

The template uses a **warm terracotta and sage** color scheme designed to be distinctly different from the other two templates. The palette is defined using CSS custom properties with both light and dark mode variants.

**Core Palette Variables**

| Variable | Light Mode | Dark Mode | Usage |
|----------|-----------|-----------|-------|
| `--bg` | `#faf7f5` (warm cream) | `#1a1412` (deep brown) | Page background |
| `--surface` | `#ffffff` | `#231d1a` | Card backgrounds |
| `--surface-elevated` | `#fff9f5` | `#352d28` | Hero sections |
| `--accent` | `#c2410c` (terracotta) | `#fb923c` (orange) | Primary accent |
| `--sage` | `#65a30d` | `#bef264` | Secondary accent |
| `--text` | `#292017` | `#ede5dd` | Body text |

**Sources:** [templates/architecture.html:28-79]()

**Palette Structure in Code**

```mermaid
graph TD
    ROOT[":root CSS selector"]
    LIGHT["Light theme<br/>default values"]
    DARK["@media prefers-color-scheme: dark"]
    
    ROOT --> LIGHT
    ROOT --> DARK
    
    LIGHT --> VAR1["--accent: #c2410c<br/>terracotta"]
    LIGHT --> VAR2["--sage: #65a30d<br/>olive green"]
    LIGHT --> VAR3["--bg: #faf7f5<br/>warm cream"]
    
    DARK --> VAR4["--accent: #fb923c<br/>bright orange"]
    DARK --> VAR5["--sage: #bef264<br/>lime green"]
    DARK --> VAR6["--bg: #1a1412<br/>deep brown"]
```

The template defines six semantic color accents beyond the core palette: `--green`, `--orange`, `--sage`, `--teal`, `--plum`, each with `-dim` variants for backgrounds. These enable multi-colored sections without hardcoding hex values throughout the CSS.

**Sources:** [templates/architecture.html:29-79](), [references/css-patterns.md:10-50]()

---

## Background Atmosphere

The template creates visual depth through a **dual radial gradient** rather than a flat background. This matches the guidance in [CSS Patterns Reference](#5.1) to avoid "flat solid colors."

```mermaid
graph LR
    BODY["body element"]
    BASE["base color<br/>var--bg"]
    GRAD1["radial-gradient<br/>20% 0%<br/>accent-dim"]
    GRAD2["radial-gradient<br/>80% 100%<br/>sage-dim"]
    
    BODY --> BASE
    BODY --> GRAD1
    BODY --> GRAD2
    
    GRAD1 -.softens.-> TOP["top-left corner"]
    GRAD2 -.softens.-> BOTTOM["bottom-right corner"]
```

**Sources:** [templates/architecture.html:84-93](), [references/css-patterns.md:53-87]()

**Implementation:** [templates/architecture.html:86-88]()

---

## Depth Tier System

The template implements a four-tier depth hierarchy to signal importance through visual elevation. This follows the depth tier pattern described in [CSS Patterns Reference](#5.1).

**Depth Tiers and Their Usage**

| CSS Class | Visual Effect | Purpose | Box Shadow |
|-----------|--------------|---------|------------|
| `.section` | Flat, default | Body content, mid-priority sections | None |
| `.section--hero` | Elevated, accent-tinted | Input sources, executive summaries | `0 4px 20px` |
| `.section--elevated` | Subtle lift | Key metrics, important subsections | `0 2px 8px` |
| `.section--recessed` | Inset appearance | Code blocks, callouts, secondary info | `inset 0 1px 3px` |

**Depth Tier Hierarchy**

```mermaid
graph TD
    PAGE["Page viewport"]
    
    HERO[".section--hero<br/>Elevated depth<br/>Tinted background<br/>Accent border mix"]
    DEFAULT[".section<br/>Default depth<br/>Flat surface<br/>Standard border"]
    RECESSED[".section--recessed<br/>Recessed depth<br/>Surface2 background<br/>Inset shadow"]
    
    PAGE --> HERO
    PAGE --> DEFAULT
    PAGE --> RECESSED
    
    HERO -->|"highest visual weight"| USE1["Input sources<br/>KPIs<br/>Executive summaries"]
    DEFAULT -->|"standard weight"| USE2["Gateway Layer<br/>Processing Pipeline<br/>Database"]
    RECESSED -->|"lowest weight"| USE3["Callouts<br/>Implementation notes<br/>Secondary details"]
```

**Sources:** [templates/architecture.html:140-157](), [references/css-patterns.md:107-136]()

**Hero Section Implementation:** [templates/architecture.html:147-152]()

**Recessed Section Implementation:** [templates/architecture.html:154-157]()

The `.section--hero` class combines elevated shadow with a color-mixed border (`color-mix(in srgb, var(--border) 50%, var(--accent) 50%)`) and accent-tinted background (`var(--surface-elevated)`), making it visually dominant on page load.

**Sources:** [templates/architecture.html:147-152]()

---

## Layout Architecture

The template uses a single-column vertical layout with explicit stacking order. All sections flow through a `.diagram` container that centers content and limits maximum width.

**Main Layout Structure**

```mermaid
graph TD
    BODY["body<br/>padding: 40px"]
    DIAG[".diagram container<br/>max-width: 1100px<br/>grid gap: 24px"]
    
    BODY --> H1["h1 + subtitle<br/>centered"]
    BODY --> DIAG
    
    DIAG --> SEC1[".section--hero<br/>--i: 0"]
    DIAG --> ARR1[".flow-arrow<br/>--i: 1"]
    DIAG --> SEC2[".section--accent<br/>--i: 2"]
    DIAG --> ARR2[".flow-arrow<br/>--i: 3"]
    DIAG --> SEC3[".section--green<br/>--i: 4"]
    DIAG --> GRID[".three-col<br/>grid output"]
```

**Sources:** [templates/architecture.html:131-137](), [templates/architecture.html:446-593]()

**Key Layout Classes**

| Class | Layout Type | Use Case |
|-------|-------------|----------|
| `.diagram` | `display: grid`<br/>`grid-template-columns: 1fr` | Top-level container, vertical flow |
| `.inner-grid` | `display: grid`<br/>`grid-template-columns: 1fr 1fr` | Two-column subsections within cards |
| `.three-col` | `display: grid`<br/>`grid-template-columns: 1fr 1fr 1fr` | Three-column output row |
| `.pipeline` | `display: flex` | Horizontal step-by-step flow |

**Sources:** [templates/architecture.html:131-137](), [templates/architecture.html:204-208](), [templates/architecture.html:327-331](), [templates/architecture.html:261-267]()

---

## Section Card Component

The `.section` class is the fundamental building block. Each section represents a system component, layer, or phase with an optional colored label and dot indicator.

**Section Card Anatomy**

```mermaid
graph TD
    SEC[".section card"]
    LABEL[".section-label<br/>UPPERCASE mono<br/>11px"]
    DOT[".dot indicator<br/>8px circle"]
    CONTENT["Content area<br/>paragraphs, lists, grids"]
    
    SEC --> LABEL
    SEC --> CONTENT
    LABEL --> DOT
    LABEL --> TEXT["Label text"]
    
    SEC -.border.-> BORDER["Colored border-color<br/>via modifier class"]
    SEC -.depth.-> DEPTH["Depth tier via<br/>--hero/--recessed"]
```

**Color Modifier Classes**

The template provides six color variants, each setting the section label color, dot color, and border tint:

- `.section--accent` (terracotta)
- `.section--green` (lime)
- `.section--orange` (amber)
- `.section--sage` (olive)
- `.section--teal` (cyan)
- `.section--plum` (rose)

**Sources:** [templates/architecture.html:139-201]()

**Example Usage in Template:** [templates/architecture.html:465-477]()

Each color variant sets three properties simultaneously through scoped selectors:
1. `.section-label` text color
2. `.section-label .dot` background color
3. `.section` border-color (subtle tint via `-dim` variant)

**Sources:** [templates/architecture.html:179-201]()

---

## Inner Grid Pattern

Sections can contain a two-column `.inner-grid` for displaying multiple related components within a single conceptual layer.

**Inner Grid Structure**

```mermaid
graph TD
    SECTION[".section<br/>Gateway Layer"]
    GRID[".inner-grid<br/>2 columns, 12px gap"]
    
    SECTION --> LABEL[".section-label"]
    SECTION --> GRID
    
    GRID --> CARD1[".inner-card<br/>Router"]
    GRID --> CARD2[".inner-card<br/>HTTP Server"]
    
    CARD1 --> TITLE1[".title<br/>13px bold"]
    CARD1 --> DESC1[".desc<br/>12px dim"]
    
    CARD2 --> TITLE2[".title"]
    CARD2 --> DESC2[".desc"]
```

**Sources:** [templates/architecture.html:204-237](), [templates/architecture.html:465-477]()

**CSS Implementation:** [templates/architecture.html:204-237]()

Each `.inner-card` gets a subtle background (`var(--surface2)`) and border to distinguish it from the parent section's surface. Code elements within descriptions use accent-colored badges.

**Sources:** [templates/architecture.html:210-237]()

---

## Flow Arrow Component

The `.flow-arrow` component creates vertical connectors between stacked sections with an inline SVG arrow and optional label text.

**Flow Arrow Pattern**

```mermaid
graph TD
    SEC1[".section A<br/>--i: 2"]
    ARR[".flow-arrow<br/>--i: 3"]
    SEC2[".section B<br/>--i: 4"]
    
    SEC1 --> ARR
    ARR --> SEC2
    
    ARR --> SVG["SVG path<br/>down arrow<br/>20x20"]
    ARR --> LABEL["Label text<br/>12px mono"]
    
    ARR -.animated.-> FADEIN["fadeUp animation<br/>staggered by --i"]
```

**Sources:** [templates/architecture.html:239-258](), [templates/architecture.html:459-462]()

**SVG Arrow Implementation:** [templates/architecture.html:250-258]()

The arrow uses a single `<path>` element with a vertical line and triangular arrowhead. The stroke color is `var(--border-bright)` to make it visible but not dominant.

**Reusable SVG Path:** [templates/architecture.html:665-667]() in css-patterns.md demonstrates the same pattern.

**Sources:** [templates/architecture.html:250-258](), [references/css-patterns.md:652-667]()

---

## Pipeline Component

The `.pipeline` class creates horizontal step-by-step flows with color-coded boxes and arrow separators. Pipelines can include parallel branches using `.pipeline-parallel`.

**Pipeline Structure**

```mermaid
graph LR
    PIPE[".pipeline flexbox<br/>horizontal scroll"]
    
    STEP1[".pipeline-step<br/>--teal<br/>STEP 0"]
    ARROW1[".pipeline-arrow<br/>→"]
    STEP2[".pipeline-step<br/>--sage<br/>STEP 1"]
    ARROW2[".pipeline-arrow<br/>→"]
    PARALLEL[".pipeline-parallel<br/>vertical flex"]
    
    PIPE --> STEP1
    PIPE --> ARROW1
    PIPE --> STEP2
    PIPE --> ARROW2
    PIPE --> PARALLEL
    
    PARALLEL --> STEP3A[".pipeline-step<br/>--orange<br/>STEP 3"]
    PARALLEL --> STEP3B[".pipeline-step<br/>--teal<br/>STEP 5"]
```

**Sources:** [templates/architecture.html:261-324](), [templates/architecture.html:493-530]()

**Pipeline Step Anatomy**

Each `.pipeline-step` contains:
1. `.step-num` — monospace, uppercase, 10px (e.g., "STEP 0")
2. `.step-name` — bold, 12px (e.g., "Pre-filter")
3. `.step-detail` — dim, 10px, multi-line description

**Sources:** [templates/architecture.html:269-296]()

**Color Variants:** Four step color modifiers (`.pipeline-step--teal`, `--sage`, `--orange`, `--green`) apply border tint and colored step numbers.

**Sources:** [templates/architecture.html:298-309]()

**Parallel Branch Pattern:** [templates/architecture.html:320-324]() defines `.pipeline-parallel` as a vertical flex container for simultaneous steps.

---

## Three-Column Output Grid

The `.three-col` class creates an equal-width three-column grid for displaying parallel outputs or destinations.

**Three-Column Grid Structure**

```mermaid
graph TD
    CONTAINER[".three-col<br/>grid 1fr 1fr 1fr<br/>16px gap"]
    
    CONTAINER --> COL1[".section--sage<br/>Agent Tools<br/>--i: 8"]
    CONTAINER --> COL2[".section--plum<br/>Actions<br/>--i: 9"]
    CONTAINER --> COL3[".section--teal<br/>Dashboard<br/>--i: 10"]
    
    COL1 --> LIST1[".node-list<br/>search, clusters, stats"]
    COL2 --> LIST2[".node-list<br/>tickets, notify, notes"]
    COL3 --> LIST3[".node-list<br/>metrics, stream, chat"]
```

**Sources:** [templates/architecture.html:327-331](), [templates/architecture.html:559-584]()

**Responsive Behavior:** On mobile (`max-width: 768px`), the grid collapses to single-column. [templates/architecture.html:435]()

**Sources:** [templates/architecture.html:327-331](), [templates/architecture.html:432-438]()

---

## List Pattern

The `.node-list` class provides styled lists for tool inventories, feature lists, and compact bullet points within section cards.

**Node List Component**

```mermaid
graph TD
    UL[".node-list<br/>list-style: none"]
    
    UL --> LI1["li with ::before<br/>absolute positioned"]
    UL --> LI2["li with ::before"]
    UL --> LI3["li with ::before"]
    
    LI1 --> MARKER1["::before<br/>'›' character<br/>text-dim color"]
    LI1 --> CONTENT1["Text + code badges<br/>padding-left: 14px"]
    
    CONTENT1 --> CODE["code element<br/>accent-colored badge<br/>11px mono"]
```

**Sources:** [templates/architecture.html:334-360](), [references/css-patterns.md:856-889]()

**Key Implementation Detail:** The marker uses **absolute positioning** rather than `display: flex` to avoid overflow issues with inline `<code>` badges. [references/css-patterns.md:200-228]() explains why flexbox on `<li>` creates anonymous flex items that cannot shrink, causing overflow.

**Sources:** [templates/architecture.html:341-351](), [references/css-patterns.md:200-228]()

---

## Callout Component

The `.callout` class creates accent-bordered callouts for implementation notes, constraints, or secondary information. Combined with `.section--recessed`, callouts have a recessed visual treatment.

**Callout Structure**

```mermaid
graph TD
    CALL[".callout<br/>+ .section--recessed"]
    
    CALL --> BORDER["border-left: 3px solid<br/>var--accent"]
    CALL --> BG["background: var--surface2<br/>inset shadow"]
    CALL --> CONTENT["Text content<br/>13px, line-height 1.6"]
    
    CONTENT --> STRONG["strong elements<br/>var--text color"]
    CONTENT --> CODE["code badges<br/>accent-colored"]
```

**Sources:** [templates/architecture.html:362-383](), [templates/architecture.html:587-591]()

**Example Usage:** [templates/architecture.html:587-591]() demonstrates a multi-tenant architecture note styled as a recessed callout.

**Sources:** [templates/architecture.html:362-383](), [templates/architecture.html:587-591]()

---

## Legend Component

The `.legend` class displays a horizontal row of color-coded labels explaining the meaning of visual elements (typically used before pipelines or colored diagrams).

**Legend Pattern**

```mermaid
graph LR
    LEG[".legend<br/>flex wrap<br/>20px gap"]
    
    LEG --> ITEM1[".legend-item<br/>no LLM"]
    LEG --> ITEM2[".legend-item<br/>LLM call"]
    LEG --> ITEM3[".legend-item<br/>embedding"]
    LEG --> ITEM4[".legend-item<br/>DB write"]
    
    ITEM1 --> SWATCH1[".legend-swatch<br/>teal<br/>12x12px"]
    ITEM1 --> TEXT1["11px mono text"]
```

**Sources:** [templates/architecture.html:385-405](), [templates/architecture.html:487-492]()

Each legend item pairs a colored square (`.legend-swatch`) with monospace label text. Swatches use inline `style` attributes to set their `background` color based on the palette.

**Sources:** [templates/architecture.html:385-405](), [templates/architecture.html:488-491]()

---

## Source Pills Component

The `.sources` container with `.source` pills creates a centered horizontal row of input sources or integration badges.

**Source Pills Structure**

```mermaid
graph TD
    SOURCES[".sources<br/>flex center<br/>wrap<br/>12px gap"]
    
    SOURCES --> PILL1[".source<br/>Slack"]
    SOURCES --> PILL2[".source<br/>GitHub"]
    SOURCES --> PILL3[".source<br/>Email"]
    
    PILL1 --> EMOJI1["span emoji"]
    PILL1 --> TEXT1["Label text<br/>13px mono"]
    
    PILL1 -.hover.-> HIGHLIGHT["border-color<br/>var--border-bright"]
```

**Sources:** [templates/architecture.html:407-429](), [templates/architecture.html:449-456]()

Pills use `var(--surface2)` background with subtle borders and a hover state that brightens the border. They're displayed as flexbox with emoji and text aligned horizontally.

**Sources:** [templates/architecture.html:407-429]()

---

## Animation System

The template uses a **staggered fade-in animation** controlled by a `--i` CSS variable set inline on each element. This approach works regardless of DOM nesting or interleaved non-animated elements (unlike `nth-child` which breaks with mixed siblings).

**Animation Control Flow**

```mermaid
graph TD
    KEYFRAME["@keyframes fadeUp<br/>translateY 12px → 0<br/>opacity 0 → 1"]
    
    SELECTOR[".section, .flow-arrow<br/>animation: fadeUp 0.4s"]
    
    DELAY["animation-delay:<br/>calcvar--i * 0.06s"]
    
    KEYFRAME --> SELECTOR
    SELECTOR --> DELAY
    
    DELAY --> EL0["Element --i:0<br/>0ms delay"]
    DELAY --> EL1["Element --i:1<br/>60ms delay"]
    DELAY --> EL2["Element --i:2<br/>120ms delay"]
    DELAY --> EL3["Element --i:3<br/>180ms delay"]
```

**Sources:** [templates/architecture.html:96-104](), [references/css-patterns.md:694-718]()

**Implementation:** [templates/architecture.html:96-104]()

**Setting Stagger Values:** Each animated element receives an inline `style="--i: N"` attribute. Example: [templates/architecture.html:449]() sets `--i:0` on the hero section, [templates/architecture.html:459]() sets `--i:1` on the first flow arrow, [templates/architecture.html:465]() sets `--i:2` on the gateway section.

**Reduced Motion Support:** [templates/architecture.html:106-112]() disables animations for users with `prefers-reduced-motion: reduce`.

**Sources:** [templates/architecture.html:96-112](), [references/css-patterns.md:694-807]()

---

## Typography System

The template uses **IBM Plex Sans** for body text and **IBM Plex Mono** for labels, numbers, and technical references. This follows the [SKILL.md](#2) guidance to avoid Inter, Roboto, and Arial.

**Font Loading and Fallbacks**

```mermaid
graph LR
    LINK["Google Fonts link<br/>preconnect + stylesheet"]
    
    LINK --> PLEX["IBM Plex Sans<br/>400, 500, 600, 700"]
    LINK --> MONO["IBM Plex Mono<br/>400, 500, 600"]
    
    BODY["--font-body<br/>IBM Plex Sans"]
    MONO_VAR["--font-mono<br/>IBM Plex Mono"]
    
    PLEX --> BODY
    MONO --> MONO_VAR
    
    BODY --> FALLBACK1["system-ui<br/>sans-serif"]
    MONO_VAR --> FALLBACK2["SF Mono<br/>Consolas<br/>monospace"]
```

**Sources:** [templates/architecture.html:24-31]()

**Typography Scale**

| Element | Font Size | Weight | Line Height | Usage |
|---------|-----------|--------|-------------|-------|
| `h1` | 38px | 700 | 1.0 | Page title |
| `.subtitle` | 14px | 400 | — | Page subtitle |
| `.section-label` | 11px | 600 | — | Section labels (uppercase, tracked) |
| `.inner-card .title` | 13px | 600 | — | Inner card titles |
| `.inner-card .desc` | 12px | 400 | 1.5 | Descriptions |
| `.node-list` | 12px | 400 | 1.8 | List items |
| `code` | 11px | 400 | — | Inline code badges |

**Sources:** [templates/architecture.html:115-128](), [templates/architecture.html:159-226](), [templates/architecture.html:334-360]()

**Heading Treatment:** [templates/architecture.html:115-121]() defines the `h1` with negative letter-spacing (`-1px`) and `text-wrap: balance` for optimal line breaking.

**Sources:** [templates/architecture.html:24-31](), [templates/architecture.html:115-128]()

---

## Responsive Behavior

The template includes a single breakpoint at `768px` that adapts multi-column layouts to single-column stacks on narrow viewports.

**Responsive Transformations**

```mermaid
graph TD
    DESKTOP["Desktop: width > 768px"]
    MOBILE["Mobile: width ≤ 768px"]
    
    DESKTOP --> GRID2["inner-grid<br/>2 columns"]
    DESKTOP --> GRID3["three-col<br/>3 columns"]
    DESKTOP --> PIPELINE["pipeline<br/>horizontal scroll"]
    DESKTOP --> PAD40["body padding: 40px"]
    
    MOBILE --> GRID2_M["inner-grid<br/>1 column"]
    MOBILE --> GRID3_M["three-col<br/>1 column"]
    MOBILE --> PIPELINE_M["pipeline<br/>wrap<br/>no arrows"]
    MOBILE --> PAD20["body padding: 20px"]
```

**Sources:** [templates/architecture.html:432-438]()

**Mobile Overrides:**
- `.inner-grid` collapses to single column [templates/architecture.html:434]()
- `.three-col` collapses to single column [templates/architecture.html:435]()
- `.pipeline` wraps and hides arrow separators [templates/architecture.html:436-437]()
- `body` padding reduces from 40px to 20px [templates/architecture.html:433]()

The pipeline's flex-wrap behavior combined with hidden arrows creates a vertical stack of steps on mobile, preserving readability without horizontal scrolling.

**Sources:** [templates/architecture.html:432-438]()

---

## Template Usage in Workflow

The agent reads this template file during the **Structure phase** of the four-phase workflow when content analysis determines that card content is more important than connection topology.

**Decision Flow for Template Selection**

```mermaid
graph TD
    ANALYZE["Agent analyzes<br/>content type"]
    
    ANALYZE --> Q1{"Rich card content<br/>descriptions, lists<br/>code references?"}
    ANALYZE --> Q2{"Connections between<br/>components need<br/>auto-routing?"}
    ANALYZE --> Q3{"Structured rows<br/>and columns<br/>tabular data?"}
    
    Q1 -->|"Yes, text-heavy"| ARCH["Read architecture.html<br/>Use CSS Grid cards<br/>Manual layout"]
    Q2 -->|"Yes, topology matters"| MERM["Read mermaid-flowchart.html<br/>Use Mermaid diagrams<br/>Auto layout"]
    Q3 -->|"Yes, tabular"| TABLE["Read data-table.html<br/>Use HTML tables<br/>Sticky headers"]
    
    ARCH --> GENERATE["Generate HTML<br/>~/.agent/diagrams/"]
    MERM --> GENERATE
    TABLE --> GENERATE
```

**Sources:** [SKILL.md:40-65]()

**Reading the Template:** The workflow instruction at [SKILL.md:42-43]() states: "Read the reference template before generating. Don't memorize it — read it each time to absorb the patterns." The agent opens [templates/architecture.html:1-597]() to understand:
1. The terracotta/sage palette (distinct from other templates)
2. Depth tier classes (`.section--hero`, `.section--recessed`)
3. Component patterns (`.inner-grid`, `.pipeline`, `.flow-arrow`)
4. Animation via `--i` variable
5. Typography scale and IBM Plex fonts

**Sources:** [SKILL.md:40-45](), [templates/architecture.html:1-597]()

---

## Quality Checks Specific to This Template

Before delivering a generated file using this template, the agent verifies several quality gates specific to CSS Grid layouts:

**Overflow Protection**

The template demonstrates proper overflow protection patterns:
1. Grid children have implicit `min-width: 0` (CSS Grid default)
2. Lists use absolute positioning for markers (not flexbox) [templates/architecture.html:341-351]()
3. `.inner-grid` and `.three-col` children can shrink below content width

**Visual Hierarchy (Squint Test)**

The depth tier system ensures:
- Hero sections (`.section--hero`) are visually dominant with elevated shadows and accent tints
- Default sections (`.section`) are clearly readable but don't compete with hero elements
- Recessed sections (`.section--recessed`) are visually secondary with inset shadows

**Aesthetic Distinction (Swap Test)**

The warm terracotta/sage palette must be immediately distinguishable from:
- Teal/cyan [mermaid-flowchart.html](#6.2)
- Rose/cranberry [data-table.html](#6.3)

If replacing colors with a generic blue theme would make the output indistinguishable, the aesthetic has failed.

**Both Themes Work**

Both light and dark modes must look intentional:
- Light: warm cream background with terracotta accents
- Dark: deep brown background with bright orange accents

**Sources:** [SKILL.md:217-225](), [templates/architecture.html:29-79]()

---

## File Structure and Self-Containment

Every generated HTML file using this template is **self-contained** with no external dependencies except Google Fonts (CDN). The complete structure:

**Generated File Contents**

```mermaid
graph TD
    HTML["HTML file<br/>~/.agent/diagrams/"]
    
    HTML --> HEAD["head section"]
    HTML --> BODY["body content"]
    
    HEAD --> META["meta charset + viewport"]
    HEAD --> TITLE["descriptive title"]
    HEAD --> FONTS["Google Fonts link<br/>IBM Plex Sans + Mono"]
    HEAD --> STYLE["style block<br/>all CSS inline"]
    
    STYLE --> THEME["CSS variables<br/>light + dark themes"]
    STYLE --> RESET["reset + base styles"]
    STYLE --> ANIM["animation keyframes"]
    STYLE --> TYPO["typography scale"]
    STYLE --> LAYOUT["layout classes"]
    STYLE --> COMP["component styles"]
    STYLE --> RESP["responsive overrides"]
    
    BODY --> CONTENT["semantic HTML<br/>sections, headings, lists"]
```

**Sources:** [SKILL.md:193-214](), [templates/architecture.html:1-597]()

**No External Assets:** Unlike build-system-dependent approaches, this template requires:
- No JavaScript bundling
- No CSS preprocessing
- No local image assets (optional base64-embedded images via [surf-cli](#9.2))
- No separate stylesheet files

The only external request is to Google Fonts, which browsers cache aggressively. The file works offline after first load.

**Output Location:** [SKILL.md:124]() specifies `~/.agent/diagrams/` as the persistent directory for all generated files.

**Sources:** [SKILL.md:124-130](), [SKILL.md:193-214](), [templates/architecture.html:1-597]()

---

# Page: mermaid-flowchart.html Template

# mermaid-flowchart.html Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/libraries.md](references/libraries.md)
- [templates/mermaid-flowchart.html](templates/mermaid-flowchart.html)

</details>



## Purpose and Scope

The `mermaid-flowchart.html` template generates Mermaid-based diagram pages for content requiring automatic node positioning and edge routing. It is one of three output templates in the visual-explainer system, distinguished by a **teal/cyan color palette** and specialized for connected diagrams.

This template handles 8 diagram types: flowcharts, sequence diagrams, ER diagrams, state machines, mind maps, data flows, and architecture diagrams where topology matters more than card content. For text-heavy architectural overviews with rich card descriptions, see [architecture.html Template](#6.1). For data tables and comparisons, see [data-table.html Template](#6.3). For Mermaid configuration details, see [External Libraries Configuration](#5.2).

**Sources:** [templates/mermaid-flowchart.html:1-26](), [SKILL.md:44-46](), [SKILL.md:52-66]()

---

## Content Routing to This Template

The agent selects this template when analyzing content that requires **connected diagrams with automatic layout**. The routing decision is based on diagram type rather than user selection.

```mermaid
graph TD
    ANALYZE["Agent analyzes content"]
    
    ANALYZE --> FLOW["Flowcharts/<br/>Pipelines"]
    ANALYZE --> SEQ["Sequence<br/>Diagrams"]
    ANALYZE --> ER["ER/Schema<br/>Diagrams"]
    ANALYZE --> STATE["State Machines/<br/>Decision Trees"]
    ANALYZE --> MIND["Mind Maps/<br/>Hierarchies"]
    ANALYZE --> DATA["Data Flow<br/>Diagrams"]
    ANALYZE --> ARCHTOPO["Architecture<br/>(topology-focused)"]
    ANALYZE --> OTHER["Other Connected<br/>Diagrams"]
    
    FLOW --> TEMPLATE["templates/mermaid-flowchart.html"]
    SEQ --> TEMPLATE
    ER --> TEMPLATE
    STATE --> TEMPLATE
    MIND --> TEMPLATE
    DATA --> TEMPLATE
    ARCHTOPO --> TEMPLATE
    OTHER --> TEMPLATE
    
    TEMPLATE --> OUTPUT["Teal/Cyan themed<br/>HTML with Mermaid.js<br/>+ zoom controls"]
```

**Routing logic:** If the content emphasizes **connections, processes, flows, relationships, or hierarchies**, this template is selected. If the content emphasizes **card descriptions, tool lists, or detailed textual content**, the architecture template is used instead. If the content is **tabular data**, the data-table template is used.

**Sources:** [SKILL.md:52-66](), [SKILL.md:135-160]()

---

## Template File Structure

The template is a self-contained HTML file organized into distinct sections:

```mermaid
graph TB
    HTML["templates/mermaid-flowchart.html"]
    
    HTML --> HEAD["&lt;head&gt;<br/>Lines 3-27"]
    HTML --> STYLE["&lt;style&gt;<br/>Lines 27-283"]
    HTML --> BODY["&lt;body&gt;<br/>Lines 285-437"]
    
    HEAD --> META["Meta tags + viewport"]
    HEAD --> FONTS["Google Fonts preconnect<br/>Bricolage Grotesque + Fragment Mono"]
    
    STYLE --> THEME["CSS Custom Properties<br/>--bg, --surface, --text<br/>--primary, --secondary, etc.<br/>Lines 28-70"]
    STYLE --> RESET["Reset + Base Styles<br/>Lines 72-83"]
    STYLE --> ANIM["@keyframes fadeUp<br/>Animation classes<br/>Lines 85-103"]
    STYLE --> LAYOUT["Container + Typography<br/>Lines 105-133"]
    STYLE --> MERM["Mermaid Container<br/>.mermaid-wrap styles<br/>Lines 143-209"]
    STYLE --> OVERRIDE["Mermaid SVG Overrides<br/>.nodeLabel, .edgeLabel<br/>Lines 210-230"]
    STYLE --> LEGEND["Legend + Callout<br/>Lines 231-276"]
    STYLE --> RESP["Responsive breakpoints<br/>Lines 277-282"]
    
    BODY --> CONTENT["Page Content<br/>h1, subtitle, description"]
    BODY --> DIAGRAM["Mermaid Diagram<br/>&lt;pre class='mermaid'&gt;"]
    BODY --> SCRIPT["Mermaid Initialization<br/>ESM import + config<br/>Lines 343-373"]
    BODY --> ZOOM["Zoom Control Functions<br/>zoomDiagram(), resetZoom()<br/>Lines 374-434"]
```

**Key structural elements:**

| Section | Lines | Purpose |
|---------|-------|---------|
| Theme variables | 28-70 | CSS custom properties for light/dark palettes |
| Mermaid container | 143-209 | `.mermaid-wrap` with zoom controls, scrollbars, pan cursors |
| SVG overrides | 210-230 | Force Mermaid text to use CSS variables |
| Script module | 343-373 | Import Mermaid + ELK, initialize with `themeVariables` |
| Zoom functions | 374-434 | Button handlers, Ctrl+scroll, drag-to-pan |

**Sources:** [templates/mermaid-flowchart.html:1-437]()

---

## Color Palette: Teal/Cyan

The template uses a **teal/cyan palette** to distinguish it from the terracotta/sage (architecture) and rose/cranberry (data-table) templates. This ensures visual variety across generated diagrams.

```mermaid
graph LR
    ROOT[":root<br/>CSS Variables"]
    
    ROOT --> LIGHT["Light Theme<br/>Default :root"]
    ROOT --> DARK["Dark Theme<br/>@media prefers-color-scheme"]
    
    LIGHT --> LBG["--bg: #f0fdfa<br/>Mint cream"]
    LIGHT --> LSURF["--surface: #ffffff<br/>White cards"]
    LIGHT --> LTEXT["--text: #134e4a<br/>Deep teal"]
    LIGHT --> LPRIM["--primary: #0d9488<br/>Teal-600"]
    
    DARK --> DBG["--bg: #042f2e<br/>Deep teal"]
    DARK --> DSURF["--surface: #0a3d3a<br/>Teal-900"]
    DARK --> DTEXT["--text: #ccfbf1<br/>Teal-100"]
    DARK --> DPRIM["--primary: #2dd4bf<br/>Teal-400"]
```

**Palette breakdown:**

| Variable | Light Mode | Dark Mode | Usage |
|----------|-----------|-----------|-------|
| `--bg` | `#f0fdfa` | `#042f2e` | Page background |
| `--surface` | `#ffffff` | `#0a3d3a` | Card backgrounds, `.mermaid-wrap` |
| `--surface2` | `#e6f7f3` | `#115e59` | Elevated surfaces |
| `--border` | `rgba(0,0,0,0.07)` | `rgba(255,255,255,0.08)` | Card borders, dividers |
| `--text` | `#134e4a` | `#ccfbf1` | Primary text |
| `--text-dim` | `#5f8a85` | `#5eead4` | Secondary text, descriptions |
| `--primary` | `#0d9488` | `#2dd4bf` | Accent color, code badges |
| `--secondary` | `#7c3aed` | `#c4b5fd` | Purple accents |
| `--tertiary` | `#d97706` | `#fbbf24` | Amber/orange accents |
| `--danger` | `#dc2626` | `#f87171` | Error states |

Each accent color includes a `*-dim` variant (8-14% opacity) for subtle backgrounds.

**Sources:** [templates/mermaid-flowchart.html:28-70]()

---

## Mermaid Configuration

### Initialization and Imports

The template uses **ESM module imports** to load Mermaid and the ELK layout engine:

```mermaid
graph TD
    SCRIPT["&lt;script type='module'&gt;<br/>Line 343"]
    
    SCRIPT --> MERM["import mermaid<br/>from mermaid@11 CDN"]
    SCRIPT --> ELK["import elkLayouts<br/>from @mermaid-js/layout-elk"]
    
    MERM --> REG["mermaid.registerLayoutLoaders(elkLayouts)"]
    REG --> INIT["mermaid.initialize(config)"]
    
    INIT --> DETECT["const isDark = window.matchMedia<br/>'prefers-color-scheme: dark'"]
    DETECT --> CONFIG["Build themeVariables<br/>using isDark ternaries"]
    
    CONFIG --> RENDER["startOnLoad: true<br/>Renders all &lt;pre class='mermaid'&gt;"]
```

The initialization reads the system color scheme **once at page load** and configures Mermaid with static theme values. This is a limitation of Mermaid—it cannot reactively switch themes.

**Sources:** [templates/mermaid-flowchart.html:343-373](), [references/libraries.md:20-29]()

### Base Theme and themeVariables

The template always uses `theme: 'base'`, the only Mermaid theme that allows full customization via `themeVariables`:

| themeVariable | Purpose | Light Value | Dark Value |
|---------------|---------|-------------|------------|
| `primaryColor` | Node background (type A) | `#ccfbf1` | `#115e59` |
| `primaryBorderColor` | Node border (type A) | `#0d9488` | `#2dd4bf` |
| `primaryTextColor` | Node text (type A) | `#134e4a` | `#ccfbf1` |
| `secondaryColor` | Node background (type B) | `#ede9fe` | `#1e1b4b` |
| `secondaryBorderColor` | Node border (type B) | `#7c3aed` | `#c4b5fd` |
| `tertiaryColor` | Node background (type C) | `#fffbeb` | `#2e2618` |
| `tertiaryBorderColor` | Node border (type C) | `#d97706` | `#fbbf24` |
| `lineColor` | Edge stroke | `#5f8a85` | `#5eead4` |
| `fontSize` | Global font size | `16px` | `16px` |
| `fontFamily` | Global font | `'Bricolage Grotesque', system-ui` | (same) |

**Ternary pattern:**
```javascript
primaryColor: isDark ? '#115e59' : '#ccfbf1',
```

This pattern repeats for every color variable, using the `isDark` boolean to select appropriate light/dark values.

**Sources:** [templates/mermaid-flowchart.html:355-372](), [references/libraries.md:35-69]()

### ELK Layout Engine

The template imports and registers `@mermaid-js/layout-elk` for better node positioning on complex graphs:

```javascript
import elkLayouts from 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk/dist/mermaid-layout-elk.esm.min.mjs';
mermaid.registerLayoutLoaders(elkLayouts);
mermaid.initialize({
  // ...
  layout: 'elk',
});
```

**Without ELK registration:** `layout: 'elk'` silently falls back to dagre, producing suboptimal layouts. The separate import adds bundle weight, so it should only be included when needed (complex graphs with 15+ nodes).

**Sources:** [templates/mermaid-flowchart.html:344-345](), [templates/mermaid-flowchart.html:349](), [references/libraries.md:20-31]()

### Look Modes: handDrawn vs classic

The template demonstrates `look: 'handDrawn'` for sketchy, whiteboard-style aesthetics:

```javascript
mermaid.initialize({
  // ...
  look: 'handDrawn',  // or 'classic' for clean lines
});
```

**Mode comparison:**

| Mode | Appearance | Use Cases |
|------|------------|-----------|
| `handDrawn` | Wiggly lines, informal feel | Brainstorming, sketches, casual diagrams |
| `classic` | Clean, precise lines | Technical documentation, formal diagrams |

The mode can also be set per-diagram via frontmatter:
```
---
config:
  look: handDrawn
---
graph TD
  A --> B
```

**Sources:** [templates/mermaid-flowchart.html:353](), [references/libraries.md:72-103]()

---

## CSS Overrides for Styling Control

Mermaid renders SVG, and its `themeVariables` have limited reach. **CSS overrides** provide pixel-perfect control over elements that `themeVariables` cannot style.

```mermaid
graph TB
    MERM["Mermaid Renders SVG"]
    
    MERM --> THEME["themeVariables<br/>Sets fill, stroke, fontSize"]
    MERM --> CSS["CSS Overrides<br/>Force text colors + sizes"]
    
    THEME --> LIMIT["Cannot use CSS variables<br/>Cannot react to theme changes<br/>Static at init time"]
    
    CSS --> NODE[".mermaid .nodeLabel<br/>color: var(--text) !important<br/>font-size: 16px !important"]
    CSS --> EDGE[".mermaid .edgeLabel<br/>color: var(--text-dim) !important<br/>font-size: 13px !important"]
    CSS --> SHAPE[".mermaid .node rect/circle/polygon<br/>stroke-width: 1.5px"]
```

### Critical Override: Text Color Forcing

**Problem:** `themeVariables.primaryTextColor` only applies to default nodes. If a `classDef` sets `color:`, it hardcodes a static value that breaks in the opposite color scheme.

**Solution:** Never set `color:` in `classDef`. Always include these CSS overrides to force text to use reactive CSS variables:

```css
.mermaid .nodeLabel { 
  color: var(--text) !important; 
}
.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important; 
}
.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}
```

This ensures text remains readable in both light and dark modes, regardless of Mermaid's static initialization.

**Sources:** [templates/mermaid-flowchart.html:210-230](), [references/libraries.md:120-126]()

### Typography Overrides

The template enforces consistent font sizes via CSS:

| Element | Font Size | Font Family | Purpose |
|---------|-----------|-------------|---------|
| `.nodeLabel` | `16px` | `var(--font-body)` | Node text |
| `.edgeLabel` | `13px` | `var(--font-mono)` | Edge labels |

Node labels are larger (16px) to establish visual hierarchy. For complex diagrams with 20+ nodes, reduce to 14px to improve density.

**Sources:** [templates/mermaid-flowchart.html:211-219](), [references/libraries.md:148-151]()

---

## Zoom Controls System

Every Mermaid diagram requires **mandatory zoom controls** because complex diagrams render at small sizes. The template implements a three-interaction zoom system:

```mermaid
graph TD
    WRAP[".mermaid-wrap container"]
    
    WRAP --> BTN["Zoom Buttons<br/>+, -, reset"]
    WRAP --> SCROLL["Ctrl+Scroll Zoom<br/>Ctrl/Cmd + wheel"]
    WRAP --> PAN["Click-Drag Pan<br/>when zoomed &gt; 1"]
    
    BTN --> SCALE["target.style.transform<br/>= 'scale(' + zoom + ')'"]
    SCROLL --> SCALE
    
    PAN --> CURSOR["Cursor: grab → grabbing"]
    PAN --> SCROLL_POS["wrap.scrollLeft/Top<br/>updated on mousemove"]
    
    SCALE --> STATE["target.dataset.zoom<br/>tracks current zoom level"]
    STATE --> CLASS[".is-zoomed class<br/>enables grab cursor"]
```

### Button Controls

Three buttons overlay the top-right corner of `.mermaid-wrap`:

```html
<div class="zoom-controls">
  <button onclick="zoomDiagram(this, 1.2)">+</button>
  <button onclick="zoomDiagram(this, 0.8)">&minus;</button>
  <button onclick="resetZoom(this)">&#8634;</button>
</div>
```

**`zoomDiagram(btn, factor)` function:**
- Finds the `.mermaid` element inside the button's `.mermaid-wrap` ancestor
- Reads current zoom from `target.dataset.zoom` (default: `'1'`)
- Multiplies by `factor` (1.2 to zoom in, 0.8 to zoom out)
- Clamps to range `[0.3, 5]`
- Applies via `target.style.transform = 'scale(' + next + ')'`
- Stores new zoom in `target.dataset.zoom`
- Calls `updateZoomState(wrap)` to toggle `.is-zoomed` class

**Sources:** [templates/mermaid-flowchart.html:161-172](), [templates/mermaid-flowchart.html:381-389]()

### Ctrl+Scroll Zoom

A `wheel` event listener on `.mermaid-wrap` intercepts Ctrl/Cmd+scroll gestures:

```javascript
wrap.addEventListener('wheel', function(e) {
  if (!e.ctrlKey && !e.metaKey) return;  // Only with Ctrl/Cmd
  e.preventDefault();  // Prevent page zoom
  var factor = e.deltaY < 0 ? 1.1 : 0.9;  // Scroll up = zoom in
  // ... apply factor logic same as button zoom
}, { passive: false });
```

**Key details:**
- Checks `e.ctrlKey` or `e.metaKey` (Cmd on macOS)
- Uses `e.deltaY` to determine zoom direction
- Calls `preventDefault()` to override browser's page zoom
- `{ passive: false }` required for `preventDefault()` to work

**Sources:** [templates/mermaid-flowchart.html:401-411]()

### Click-Drag Pan

When zoomed beyond 1×, clicking and dragging pans the diagram:

```javascript
// On mousedown: capture start position and scroll offsets
wrap.addEventListener('mousedown', function(e) {
  if (e.target.closest('.zoom-controls')) return;  // Ignore button clicks
  var zoom = parseFloat(target.dataset.zoom || '1');
  if (zoom <= 1) return;  // Only pan when zoomed
  wrap.classList.add('is-panning');
  startX = e.clientX;
  startY = e.clientY;
  scrollL = wrap.scrollLeft;
  scrollT = wrap.scrollTop;
});

// On mousemove: update scroll position
window.addEventListener('mousemove', function(e) {
  if (!wrap.classList.contains('is-panning')) return;
  wrap.scrollLeft = scrollL - (e.clientX - startX);
  wrap.scrollTop = scrollT - (e.clientY - startY);
});

// On mouseup: stop panning
window.addEventListener('mouseup', function() {
  wrap.classList.remove('is-panning');
});
```

**Cursor states:**
- Default: `auto`
- When zoomed (`zoom > 1`): `cursor: grab` (via `.is-zoomed` class)
- While dragging: `cursor: grabbing` (via `.is-panning` class)

**Sources:** [templates/mermaid-flowchart.html:413-433](), [templates/mermaid-flowchart.html:207-208]()

---

## Typography and Visual Hierarchy

The template uses **Bricolage Grotesque** (display) and **Fragment Mono** (monospace) fonts loaded from Google Fonts:

```html
<link href="https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@400;500;600;700&family=Fragment+Mono:wght@400&display=swap" rel="stylesheet">
```

**Type scale:**

| Element | Font | Size | Weight | Purpose |
|---------|------|------|--------|---------|
| `h1` | Bricolage Grotesque | 38px | 700 | Page title |
| `.subtitle` | Fragment Mono | 12px | 400 | Metadata line |
| `.description` | Bricolage Grotesque | 14px | 400 | Intro paragraph |
| `.description code` | Fragment Mono | 12px | 400 | Inline code |
| `.nodeLabel` | Bricolage Grotesque | 16px | 400 | Mermaid node text |
| `.edgeLabel` | Fragment Mono | 13px | 400 | Mermaid edge text |

**Visual hierarchy:** The 38px title dominates the viewport on load. Node labels (16px) are larger than edge labels (13px), reinforcing that nodes are primary information and edges are relationships. Mono font on edges reduces visual weight.

**Responsive adjustment:** On mobile (`max-width: 768px`), `h1` reduces to 22px.

**Sources:** [templates/mermaid-flowchart.html:26](), [templates/mermaid-flowchart.html:111-141](), [templates/mermaid-flowchart.html:278-282]()

---

## Animation Choreography

The template uses **staggered fade-in** animations via CSS custom property `--i`:

```mermaid
graph LR
    ELEM["Elements with .animate class"]
    
    ELEM --> DELAY["animation-delay:<br/>calc(var(--i, 0) * 0.06s)"]
    
    DELAY --> E0["style='--i:0'<br/>h1 — 0ms delay"]
    DELAY --> E1["style='--i:1'<br/>subtitle — 60ms delay"]
    DELAY --> E2["style='--i:2'<br/>description — 120ms delay"]
    DELAY --> E3["style='--i:3'<br/>mermaid-wrap — 180ms delay"]
    
    E0 --> KEYFRAME["@keyframes fadeUp<br/>opacity: 0→1<br/>translateY: 12px→0<br/>duration: 0.4s"]
    E1 --> KEYFRAME
    E2 --> KEYFRAME
    E3 --> KEYFRAME
```

### Implementation

**Keyframe definition:**
```css
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
```

**Class application:**
```css
.animate {
  animation: fadeUp 0.4s ease-out both;
  animation-delay: calc(var(--i, 0) * 0.06s);
}
```

**HTML usage:**
```html
<h1 class="animate" style="--i:0">Title</h1>
<p class="subtitle animate" style="--i:1">Metadata</p>
<p class="description animate" style="--i:2">Intro text</p>
<div class="mermaid-wrap animate" style="--i:3">...</div>
```

Each element increments `--i` by 1, creating a 60ms stagger (0.06s × index).

### Accessibility: prefers-reduced-motion

The template respects user motion preferences:

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-delay: 0ms !important;
    transition-duration: 0.01ms !important;
  }
  .mermaid-wrap .mermaid { transition: none; }
}
```

When `prefers-reduced-motion` is enabled, animations and transitions are effectively disabled (set to near-zero duration).

**Sources:** [templates/mermaid-flowchart.html:85-103](), [templates/mermaid-flowchart.html:289-331]()

---

## Theming Implementation: Two-Tier System

The template uses a **hybrid theming approach** due to Mermaid's limitation: it cannot reactively switch themes.

```mermaid
graph TB
    OS["OS Theme Preference<br/>prefers-color-scheme"]
    
    OS --> CSS["CSS Custom Properties<br/>Reactive switching"]
    OS --> MERM["Mermaid themeVariables<br/>Static at init"]
    
    CSS --> VARS[":root variables<br/>--bg, --text, --primary"]
    CSS --> MEDIA["@media dark override<br/>Lines 51-70"]
    MEDIA --> UPDATE["Browser applies instantly<br/>No page reload needed"]
    
    MERM --> ISDARK["const isDark = matchMedia<br/>.matches at page load"]
    ISDARK --> TERN["Ternary operators<br/>isDark ? dark : light"]
    TERN --> STATIC["Mermaid SVG internals<br/>Require page reload to update"]
    
    UPDATE --> OVERRIDE["CSS overrides force<br/>.nodeLabel, .edgeLabel<br/>to use var(--text)"]
    OVERRIDE --> HYBRID["Hybrid result:<br/>Page reactive, SVG needs reload"]
```

### CSS Layer (Reactive)

CSS custom properties automatically switch via `@media (prefers-color-scheme: dark)`:

```css
:root {
  --bg: #f0fdfa;
  --text: #134e4a;
  /* ... light mode values */
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #042f2e;
    --text: #ccfbf1;
    /* ... dark mode values */
  }
}
```

**Elements using CSS variables** (page background, containers, text) **update immediately** when the OS theme changes—no reload required.

**Sources:** [templates/mermaid-flowchart.html:28-70]()

### Mermaid Layer (Static)

Mermaid reads the color scheme once via `matchMedia` and initializes with static colors:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({
  themeVariables: {
    primaryColor: isDark ? '#115e59' : '#ccfbf1',
    // ... all variables use ternaries
  }
});
```

**Limitation:** If the user toggles their OS theme after page load, the page CSS updates, but Mermaid SVG internals remain static until the page is reloaded.

**Sources:** [templates/mermaid-flowchart.html:347](), [references/libraries.md:326-333]()

### Bridging the Gap: CSS Overrides

To make text colors reactive despite Mermaid's static initialization, the template **forces** node and edge labels to use CSS variables:

```css
.mermaid .nodeLabel { color: var(--text) !important; }
.mermaid .edgeLabel { color: var(--text-dim) !important; }
```

This means:
- Node/edge **shapes** (fill, stroke) remain static until reload
- Node/edge **text** updates immediately via CSS variable reference

This hybrid approach ensures readability in both themes, even if the user switches themes mid-session (though full theme fidelity requires reload).

**Sources:** [templates/mermaid-flowchart.html:211-219](), [references/libraries.md:120-126]()

---

## Background Atmosphere

The template uses a **dot-grid pattern** via CSS to create atmospheric depth, distinguishing it from the radial gradient used in the architecture template:

```css
body {
  background-color: var(--bg);
  background-image: radial-gradient(circle, var(--border) 1px, transparent 1px);
  background-size: 24px 24px;
}
```

**Pattern breakdown:**
- `radial-gradient(circle, ...)` creates circular dots
- `var(--border)` for dot color (low opacity, adapts to theme)
- `1px` dot size
- `transparent` space between dots
- `24px 24px` grid spacing

This subtle pattern adds texture without competing with diagram content. The `var(--border)` reference ensures the grid adapts to light/dark modes.

**Sources:** [templates/mermaid-flowchart.html:76-79]()

---

## Responsive Design

The template adapts to mobile viewports via a single breakpoint:

```css
@media (max-width: 768px) {
  body { padding: 16px; }         /* Reduce outer padding */
  h1 { font-size: 22px; }         /* Shrink title */
  .mermaid-wrap { padding: 16px 12px; }  /* Tighten diagram padding */
}
```

**Scroll behavior:** The `.mermaid-wrap` container has `overflow: auto`, enabling horizontal scroll for wide diagrams on narrow screens. Scrollbars are styled to be unobtrusive:

```css
.mermaid-wrap {
  scrollbar-width: thin;
  scrollbar-color: var(--border) transparent;
}
.mermaid-wrap::-webkit-scrollbar { width: 6px; height: 6px; }
.mermaid-wrap::-webkit-scrollbar-thumb { background: var(--border); }
```

**Zoom controls remain functional** on mobile, though Ctrl+scroll zoom is less common (typically requires keyboard). Button controls and touch-based pan (via browser's native scroll) provide mobile-friendly navigation.

**Sources:** [templates/mermaid-flowchart.html:278-282](), [templates/mermaid-flowchart.html:195-205]()

---

## Quality Checklist for Generated Pages

When the agent generates a page using this template, it must verify:

| Check | Requirement | Implementation |
|-------|-------------|----------------|
| **Zoom controls present** | Every `.mermaid-wrap` has `<div class="zoom-controls">` with +/−/reset | [templates/mermaid-flowchart.html:299-303]() |
| **Ctrl+scroll zoom** | Wheel event listener with `ctrlKey` check | [templates/mermaid-flowchart.html:401-411]() |
| **Drag-to-pan** | Mousedown/mousemove/mouseup handlers when zoomed | [templates/mermaid-flowchart.html:413-433]() |
| **ELK imported** | If `layout: 'elk'` used, `elkLayouts` must be imported and registered | [templates/mermaid-flowchart.html:345]() |
| **CSS overrides present** | `.nodeLabel` and `.edgeLabel` color forced to CSS vars | [templates/mermaid-flowchart.html:211-219]() |
| **Both themes functional** | Light and dark modes render without broken colors | [templates/mermaid-flowchart.html:28-70]() |
| **No overflow** | Diagram doesn't escape `.mermaid-wrap` bounds | [templates/mermaid-flowchart.html:150]() |
| **Animations respect motion** | `prefers-reduced-motion` disables/shortens animations | [templates/mermaid-flowchart.html:96-102]() |

**Sources:** [SKILL.md:217-226]()

---

## File Path References

This documentation references the following source files:

- [templates/mermaid-flowchart.html:1-437]() — Complete template implementation
- [SKILL.md:44-46]() — Template selection guidance
- [SKILL.md:52-66]() — Diagram type routing table
- [SKILL.md:135-160]() — Mermaid use cases and patterns
- [SKILL.md:217-226]() — Quality check requirements
- [references/libraries.md:1-483]() — External library documentation
- [references/libraries.md:5-103]() — Mermaid configuration deep dive
- [references/libraries.md:109-198]() — Mermaid CSS overrides and classDef gotchas
- [references/libraries.md:326-333]() — Dark mode handling limitations

---

# Page: data-table.html Template

# data-table.html Template

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)
- [templates/data-table.html](templates/data-table.html)

</details>



## Purpose and Scope

The `data-table.html` template is one of three HTML output templates in the visual-explainer system, specialized for rendering tabular data with semantic HTML `<table>` elements. It uses a **rose/cranberry color palette** to provide visual distinction from the terracotta/sage architecture template ([#6.1](#6.1)) and teal/cyan mermaid template ([#6.2](#6.2)).

This template is used for:
- Requirements audits and compliance matrices
- Feature comparisons and configuration tables
- Status reports and test result summaries
- Dependency lists and permission tables
- Dashboard layouts with KPI cards and data tables
- Any structured data that would otherwise be rendered as ASCII box-drawing in the terminal

The template is **proactively triggered** when the agent detects tabular data with 4+ rows or 3+ columns, automatically generating styled HTML instead of ASCII output ([SKILL.md:15](SKILL.md:15-15)).

For CSS patterns used in this template, see [CSS Patterns Reference](#5.1). For library integrations (Chart.js for dashboards), see [External Libraries Configuration](#5.2).

**Sources:** SKILL.md:1-226, templates/data-table.html:1-541, references/css-patterns.md:442-636

---

## Template Selection and Routing

The content analysis system routes input to `data-table.html` based on semantic content type rather than user selection. The routing logic examines the structure of the data being visualized and selects this template when:

```mermaid
graph TD
    ContentAnalysis["Agent Analyzes Content"]
    
    ContentAnalysis --> TableCheck{"Structured<br/>rows + columns?"}
    ContentAnalysis --> DashboardCheck{"Metrics with<br/>comparisons?"}
    
    TableCheck -->|"Comparisons<br/>Audits<br/>Feature matrices"| DataTableRoute["data-table.html"]
    DashboardCheck -->|"KPIs + tabular data"| DataTableRoute
    
    TableCheck -->|"No structure"| OtherTemplates["Other templates"]
    DashboardCheck -->|"Charts only"| OtherTemplates
    
    DataTableRoute --> Features["HTML <table><br/>Sticky headers<br/>Status badges<br/>KPI cards<br/>Chart.js optional"]
    
    Features --> Output["~/.agent/diagrams/<br/>filename.html"]
```

**Routing Decision Criteria:**

| Content Pattern | Template Choice | Rationale |
|---|---|---|
| Requirement vs. implementation comparison | `data-table.html` | Row-by-row status tracking needs table semantics |
| Feature matrix (product A vs. B vs. C) | `data-table.html` | Column-based comparison requires aligned cells |
| Test results with pass/fail status | `data-table.html` | Status badges and alternating rows improve scanability |
| Metrics dashboard + detail tables | `data-table.html` | KPI cards + tables combine in single layout |
| Architecture with connection topology | `mermaid-flowchart.html` | Edges between nodes need automatic layout |
| Text-heavy system overview | `architecture.html` | Rich card content matters more than structure |

The system applies this routing automatically during the **Structure phase** ([#2.1](#2.1)) after reading SKILL.md workflow instructions.

**Sources:** SKILL.md:42-46, SKILL.md:161-191, Diagram 4 from high-level architecture

---

## Color Palette and Typography

### Rose/Cranberry Palette

The template implements a **rose/cranberry aesthetic** distinct from the other two templates. This palette creates warm, approachable visualizations while maintaining readability for data-heavy content.

```mermaid
graph LR
    subgraph "Light Mode"
        LBG["--bg: #fff5f5<br/>(warm white)"]
        LSurface["--surface: #ffffff"]
        LAccent["--accent: #be123c<br/>(deep rose)"]
        LText["--text: #1c1917<br/>(near black)"]
    end
    
    subgraph "Dark Mode"
        DBG["--bg: #1a0a0a<br/>(deep red-black)"]
        DSurface["--surface: #231414<br/>(dark rose)"]
        DAccent["--accent: #fb7185<br/>(bright pink)"]
        DText["--text: #fde2e2<br/>(pale rose)"]
    end
    
    subgraph "Status Colors"
        StatusMatch["--green: #16a34a / #4ade80"]
        StatusGap["--red: #dc2626 / #f87171"]
        StatusPartial["--orange: #d97706 / #fbbf24"]
    end
    
    LBG --> DBG
    LAccent --> DAccent
    StatusMatch --> Tables["Applied to<br/>status badges"]
    StatusGap --> Tables
    StatusPartial --> Tables
```

The palette is defined via CSS custom properties at [templates/data-table.html:29-71](templates/data-table.html:29-71) with full light/dark theme support via `@media (prefers-color-scheme: dark)`.

### Typography System

**Font Pairing:** Instrument Serif (body/display) + JetBrains Mono (technical labels)

```mermaid
graph TD
    FontSystem["Typography System"]
    
    FontSystem --> Body["--font-body:<br/>Instrument Serif"]
    FontSystem --> Mono["--font-mono:<br/>JetBrains Mono"]
    FontSystem --> Sans["--font-sans:<br/>system-ui"]
    
    Body --> Usage1["Page title<br/>KPI values<br/>Large numbers"]
    Mono --> Usage2["Table headers<br/>Status badges<br/>Code references<br/>Labels"]
    Sans --> Usage3["Body text<br/>Fallback"]
    
    Body -.->|"Google Fonts"| CDN["fonts.googleapis.com"]
    Mono -.->|"Google Fonts"| CDN
```

Font loading occurs via Google Fonts CDN at [templates/data-table.html:26](templates/data-table.html:26). The system deliberately avoids common defaults (Inter, Roboto, Arial) to ensure visual distinction ([SKILL.md:98](SKILL.md:98-98)).

**Sources:** templates/data-table.html:29-71, templates/data-table.html:24-26, SKILL.md:98-99

---

## Component Architecture

The template is composed of five primary component types arranged in a hierarchical layout:

```mermaid
graph TD
    Container[".container<br/>(max-width: 1000px)"]
    
    Container --> Header["Header<br/>h1 + .subtitle"]
    Container --> KPIRow[".kpi-row<br/>(grid of metric cards)"]
    Container --> Legend[".legend<br/>(status key)"]
    Container --> TableWrap[".table-wrap<br/>(scrollable container)"]
    Container --> Collapsible["details.collapsible<br/>(optional sections)"]
    
    Header --> Title["h1<br/>(Instrument Serif, 32px)"]
    Header --> Subtitle[".subtitle<br/>(JetBrains Mono, 12px)"]
    
    KPIRow --> KPICard1[".kpi-card"]
    KPIRow --> KPICard2[".kpi-card"]
    KPIRow --> KPICardN["..."]
    
    KPICard1 --> CardValue[".kpi-card__value<br/>(32px number)"]
    KPICard1 --> CardLabel[".kpi-card__label<br/>(uppercase mono)"]
    
    TableWrap --> TableScroll[".table-scroll<br/>(overflow-x: auto)"]
    TableScroll --> DataTable[".data-table<br/>(HTML table)"]
    
    DataTable --> THead["thead<br/>(sticky)"]
    DataTable --> TBody["tbody<br/>(animated rows)"]
    DataTable --> TFoot["tfoot<br/>(summary row)"]
    
    TBody --> Row1["tr (--i: 4)"]
    TBody --> Row2["tr (--i: 5)"]
    TBody --> RowN["..."]
    
    Row1 --> Cell1["td.wide"]
    Row1 --> Cell2["td.wide"]
    Row1 --> Cell3["td > .status"]
    
    Collapsible --> Summary["summary<br/>(clickable trigger)"]
    Collapsible --> CollBody[".collapsible__body<br/>(expandable content)"]
```

**Component Hierarchy:**

1. **Container** (`.container`): Max-width constraint with centered alignment ([templates/data-table.html:107-110](templates/data-table.html:107-110))
2. **Header**: Title + subtitle with animation stagger
3. **KPI Row**: Grid of elevated metric cards above the table
4. **Legend**: Visual key for status indicators
5. **Table Wrapper**: Scrollable container with sticky header
6. **Collapsible Sections**: Optional `<details>` for secondary content

Each component receives staggered animation via the `--i` CSS variable ([templates/data-table.html:93-96](templates/data-table.html:93-96)).

**Sources:** templates/data-table.html:107-400, templates/data-table.html:404-537

---

## KPI Summary Cards

KPI cards provide elevated, at-a-glance metrics that serve as a **visual hook before the data table**. They appear in a responsive grid layout above the table content.

### CSS Structure

```mermaid
graph LR
    KPIRow[".kpi-row<br/>display: grid<br/>auto-fit minmax(140px, 1fr)"]
    
    KPIRow --> Card1[".kpi-card"]
    KPIRow --> Card2[".kpi-card"]
    KPIRow --> Card3[".kpi-card"]
    KPIRow --> Card4[".kpi-card"]
    
    Card1 --> Value1[".kpi-card__value<br/>32px Instrument Serif<br/>tabular-nums"]
    Card1 --> Label1[".kpi-card__label<br/>10px mono uppercase"]
    Card1 --> Trend1[".kpi-card__trend<br/>(optional)"]
    
    subgraph "Depth Tier: Elevated"
        Card1
    end
    
    Value1 -.->|"color variants"| ColorGreen["--green"]
    Value1 -.->|"color variants"| ColorRed["--red"]
    Value1 -.->|"color variants"| ColorOrange["--orange"]
```

**CSS Classes:**

| Class | Purpose | Styling |
|---|---|---|
| `.kpi-row` | Container grid | `grid-template-columns: repeat(auto-fit, minmax(140px, 1fr))` |
| `.kpi-card` | Individual card | `background: var(--surface-elevated)`, `box-shadow` |
| `.kpi-card__value` | Large numeric value | `font-size: 36px`, `font-variant-numeric: tabular-nums` |
| `.kpi-card__label` | Descriptive label | `font-size: 10px`, `text-transform: uppercase` |
| `.kpi-card__value--green` | Success indicator | `color: var(--green)` |
| `.kpi-card__value--red` | Error/gap indicator | `color: var(--red)` |
| `.kpi-card__value--orange` | Warning indicator | `color: var(--orange)` |

**Example KPI Layout:**

```
┌─────────────────────────────────────────────────────┐
│  14              13            1             93%     │
│  Items Reviewed  Match         Gap          Coverage │
└─────────────────────────────────────────────────────┘
```

This layout is defined at [templates/data-table.html:295-330](templates/data-table.html:295-330) and instantiated at [templates/data-table.html:409-426](templates/data-table.html:409-426).

**Visual Hierarchy:** KPI cards use the **elevated depth tier** (see [#5.1](#5.1)) with `box-shadow` and `var(--surface-elevated)` background. This makes them visually dominant compared to the flat table surface below.

**Sources:** templates/data-table.html:295-330, templates/data-table.html:409-426, references/css-patterns.md:892-947

---

## Data Table Structure

The core table implementation uses semantic HTML `<table>` elements with accessibility, copy-paste behavior, and column alignment built-in ([SKILL.md:63](SKILL.md:63-63)).

### Table Anatomy

```mermaid
graph TD
    TableWrap[".table-wrap<br/>border-radius: 12px<br/>overflow: hidden"]
    
    TableWrap --> TableScroll[".table-scroll<br/>overflow-x: auto<br/>-webkit-overflow-scrolling: touch"]
    
    TableScroll --> Table[".data-table<br/>width: 100%<br/>border-collapse: collapse"]
    
    Table --> THead["<thead><br/>position: sticky<br/>top: 0<br/>z-index: 2"]
    Table --> TBody["<tbody>"]
    Table --> TFoot["<tfoot>"]
    
    THead --> ThRow["<tr>"]
    ThRow --> Th1["<th class='wide'><br/>font-family: mono<br/>text-transform: uppercase<br/>sticky header"]
    ThRow --> Th2["<th class='wide'>"]
    ThRow --> Th3["<th>"]
    
    TBody --> TbRow["<tr style='--i: 4'><br/>animation delay<br/>hover state"]
    TbRow --> Td1["<td class='wide'><br/>min-width: 220px<br/>max-width: 440px"]
    TbRow --> Td2["<td class='wide'>"]
    TbRow --> Td3["<td><br/><span class='status'>"]
    
    TFoot --> TfRow["<tr>"]
    TfRow --> TfCell["<td><br/>font-weight: 600<br/>summary data"]
    
    subgraph "Row Styling"
        TbRow -.->|"nth-child(even)"| AlternatingBg["background:<br/>var(--accent-dim)"]
        TbRow -.->|":hover"| HoverBg["background:<br/>var(--border)"]
    end
```

**Key CSS Classes:**

| Class/Element | Purpose | Key Styles |
|---|---|---|
| `.table-wrap` | Outer container | `border-radius: 12px`, `overflow: hidden` |
| `.table-scroll` | Horizontal scroll | `overflow-x: auto`, `-webkit-overflow-scrolling: touch` |
| `.data-table` | Table element | `width: 100%`, `border-collapse: collapse` |
| `thead` | Sticky header | `position: sticky`, `top: 0`, `z-index: 2` |
| `th` | Header cells | `font-family: var(--font-mono)`, `text-transform: uppercase` |
| `td.wide` | Text-heavy columns | `min-width: 220px`, `max-width: 440px` |
| `tbody tr:nth-child(even)` | Alternating rows | `background: var(--accent-dim)` |
| `tbody tr:hover` | Row hover | `background: var(--border)` |
| `tfoot` | Summary row | `font-weight: 600`, `border-top: 2px solid` |

**Sticky Header Implementation:**

The header remains visible during vertical scroll via `position: sticky` at [templates/data-table.html:174-178](templates/data-table.html:174-178). The `z-index: 2` ensures it appears above row content during scroll.

**Column Width Management:**

```css
/* Text-heavy columns that need wrapping */
.data-table .wide {
  min-width: 220px;
  max-width: 440px;
}
```

This prevents single-line truncation while constraining excessively wide content ([templates/data-table.html:206-209](templates/data-table.html:206-209)).

**Horizontal Scroll:** The `.table-scroll` wrapper enables horizontal scrolling for tables wider than viewport, with touch-optimized scrolling on mobile ([templates/data-table.html:160-163](templates/data-table.html:160-163)).

**Sources:** templates/data-table.html:152-292, references/css-patterns.md:442-547, SKILL.md:161-191

---

## Status Indicators and Badges

Status badges provide semantic, color-coded indicators for row-level states. The system uses **styled `<span>` elements** rather than emoji to ensure consistent cross-platform rendering ([SKILL.md:174-178](SKILL.md:174-178)).

### Badge Variants

```mermaid
graph TD
    StatusBadge[".status<br/>inline-flex<br/>font-family: mono<br/>padding: 3px 10px"]
    
    StatusBadge --> Match[".status--match<br/>background: var(--green-dim)<br/>color: var(--green)"]
    StatusBadge --> Gap[".status--gap<br/>background: var(--red-dim)<br/>color: var(--red)"]
    StatusBadge --> Partial[".status--partial<br/>background: var(--orange-dim)<br/>color: var(--orange)"]
    StatusBadge --> Info[".status--info<br/>background: var(--accent-dim)<br/>color: var(--accent)"]
    
    Match --> Dot1["::before<br/>6px circle<br/>currentColor"]
    Gap --> Dot2["::before<br/>6px circle<br/>currentColor"]
    Partial --> Dot3["::before<br/>6px circle<br/>currentColor"]
    
    subgraph "Usage Context"
        Match -.->|"Requirements met"| UseCase1["Audits<br/>Compliance checks"]
        Gap -.->|"Missing functionality"| UseCase1
        Partial -.->|"Incomplete/warning"| UseCase1
    end
```

**CSS Implementation:**

```css
.status {
  display: inline-flex;
  align-items: center;
  gap: 5px;
  font-family: var(--font-mono);
  font-size: 10px;
  font-weight: 600;
  padding: 3px 10px;
  border-radius: 6px;
  white-space: nowrap;
}

/* Colored dot indicator */
.status::before {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: currentColor;
}
```

Defined at [templates/data-table.html:246-282](templates/data-table.html:246-282).

**HTML Usage:**

```html
<td><span class="status status--match">Match</span></td>
<td><span class="status status--gap">Gap</span></td>
<td><span class="status status--partial">Partial</span></td>
```

**Color Mapping:**

| Status | Background | Foreground | Semantic Meaning |
|---|---|---|---|
| `status--match` | `var(--green-dim)` | `var(--green)` | Requirement satisfied, test passed |
| `status--gap` | `var(--red-dim)` | `var(--red)` | Missing functionality, test failed |
| `status--partial` | `var(--orange-dim)` | `var(--orange)` | Incomplete, needs attention |
| `status--info` | `var(--accent-dim)` | `var(--accent)` | Neutral information |

The `--dim` variants use low-opacity backgrounds ([templates/data-table.html:43-49](templates/data-table.html:43-49)) to maintain subtle contrast while the foreground colors provide readability.

**Alternative: Compact Dot Variant** (documented in [references/css-patterns.md:586-597](references/css-patterns.md:586-597)) provides status indicators without text labels for space-constrained layouts.

**Sources:** templates/data-table.html:246-282, references/css-patterns.md:549-605, SKILL.md:174-178

---

## Collapsible Sections

The template uses native `<details>`/`<summary>` elements for collapsible content, providing **zero-JavaScript expandable sections** with full accessibility support ([references/css-patterns.md:1014-1074](references/css-patterns.md:1014-1074)).

### Component Structure

```mermaid
graph TD
    Details["<details class='collapsible'>"]
    
    Details --> Summary["<summary><br/>padding: 14px 20px<br/>cursor: pointer<br/>display: flex"]
    Details --> Body[".collapsible__body<br/>padding: 16px 20px<br/>border-top: 1px solid"]
    
    Summary --> Chevron["::before<br/>content: '▸'<br/>transform on [open]"]
    Summary --> Text["Label text"]
    
    subgraph "State: Closed"
        Details
        Summary
    end
    
    subgraph "State: [open]"
        DetailsOpen["<details class='collapsible' open>"]
        DetailsOpen --> SummaryOpen["<summary><br/>::before rotated 90deg"]
        DetailsOpen --> BodyOpen[".collapsible__body<br/>(visible)"]
    end
    
    Body --> Content["Expanded content:<br/>Gap analysis<br/>File maps<br/>Decision logs<br/>Reference material"]
```

**CSS Implementation:**

The chevron indicator (`▸`) rotates 90° when expanded:

```css
details.collapsible summary::before {
  content: '▸';
  transition: transform 0.15s ease;
}

details.collapsible[open] summary::before {
  transform: rotate(90deg);
}
```

Defined at [templates/data-table.html:333-392](templates/data-table.html:333-392).

**Use Cases:**

| Content Type | Rationale |
|---|---|
| Gap analysis details | Secondary information that doesn't need immediate visibility |
| File maps (14+ files) | Reference information users can expand on demand |
| Decision log entries | Historical context that's useful but not primary |
| Dependency trees | Technical details for power users |

**Example from Template:**

```html
<details class="collapsible animate" style="--i:19">
  <summary>Gap Analysis Detail</summary>
  <div class="collapsible__body">
    <strong>Gap: <code>stoq:restock-modal:submitted</code> event.</strong>
    Michael explicitly requests firing this event on form submission...
  </div>
</details>
```

At [templates/data-table.html:529-535](templates/data-table.html:529-535).

**Visual Hierarchy:** Collapsible sections appear **after** the primary table, ensuring the most important data is immediately visible. The collapsed state shows only a single-line summary, reducing visual clutter.

**Sources:** templates/data-table.html:333-392, templates/data-table.html:529-535, references/css-patterns.md:1014-1074

---

## Animation System

The template implements **staggered fade-up animations** on page load to guide the reader's eye through the content hierarchy. Animations use the `--i` CSS variable pattern to control stagger timing independently of DOM structure.

### Animation Flow

```mermaid
graph TD
    PageLoad["Page Load"]
    
    PageLoad --> Title["h1 (--i: 0)<br/>delay: 0ms"]
    Title --> Subtitle[".subtitle (--i: 1)<br/>delay: 40ms"]
    Subtitle --> KPIRow[".kpi-row (--i: 2)<br/>delay: 80ms"]
    KPIRow --> Legend[".legend (--i: 3)<br/>delay: 120ms"]
    Legend --> TableWrap[".table-wrap (--i: 4)<br/>delay: 160ms"]
    TableWrap --> Row1["tbody tr (--i: 4)<br/>delay: 160ms"]
    Row1 --> Row2["tbody tr (--i: 5)<br/>delay: 200ms"]
    Row2 --> Row3["tbody tr (--i: 6)<br/>delay: 240ms"]
    Row3 --> RowN["..."]
    RowN --> Collapsible["details (--i: 19)<br/>delay: 760ms"]
    
    subgraph "Animation Keyframe"
        Keyframe["@keyframes fadeUp<br/>from: opacity 0, translateY(10px)<br/>to: opacity 1, translateY(0)"]
    end
    
    Title -.->|"uses"| Keyframe
    Row1 -.->|"uses"| Keyframe
```

**Core Animation CSS:**

```css
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(10px); }
  to { opacity: 1; transform: translateY(0); }
}

.animate {
  animation: fadeUp 0.35s ease-out both;
  animation-delay: calc(var(--i, 0) * 0.04s);
}
```

At [templates/data-table.html:88-96](templates/data-table.html:88-96).

**Stagger Timing Calculation:**

```
delay = var(--i) × 0.04s

Examples:
  --i: 0  → 0ms
  --i: 1  → 40ms
  --i: 5  → 200ms
  --i: 19 → 760ms
```

**Table Row Animation:**

Each `<tbody>` row receives individual animation timing:

```html
<tr style="--i:4">...</tr>
<tr style="--i:5">...</tr>
<tr style="--i:6">...</tr>
```

At [templates/data-table.html:445-517](templates/data-table.html:445-517).

**Reduced Motion Support:**

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-delay: 0ms !important;
    transition-duration: 0.01ms !important;
  }
}
```

At [templates/data-table.html:98-104](templates/data-table.html:98-104). This respects user accessibility preferences by effectively disabling animations.

**Why This Pattern Works:**

1. **DOM-order independence:** The `--i` variable allows manual control over stagger order regardless of HTML structure
2. **Gaps allowed:** Non-animated elements (e.g., `.table-scroll` wrapper) can exist between animated elements without breaking the sequence
3. **Hierarchical timing:** Important elements (title, KPIs) animate first, table rows animate sequentially, secondary content (collapsible) animates last

This pattern is documented in the CSS patterns reference at [references/css-patterns.md:692-718](references/css-patterns.md:692-718).

**Sources:** templates/data-table.html:88-104, templates/data-table.html:219-221, references/css-patterns.md:692-718

---

## Theme System

The template implements a **two-tier theming system** with automatic light/dark mode switching based on OS preference.

### Theme Architecture

```mermaid
graph TD
    OSPreference["OS Theme Preference<br/>(prefers-color-scheme)"]
    
    OSPreference --> LightMode["Light Mode<br/>:root { }"]
    OSPreference --> DarkMode["Dark Mode<br/>@media (prefers-color-scheme: dark)"]
    
    LightMode --> LightVars["--bg: #fff5f5<br/>--surface: #ffffff<br/>--text: #1c1917<br/>--accent: #be123c"]
    DarkMode --> DarkVars["--bg: #1a0a0a<br/>--surface: #231414<br/>--text: #fde2e2<br/>--accent: #fb7185"]
    
    LightVars --> Components["All Components"]
    DarkVars --> Components
    
    Components --> Table[".data-table<br/>background: var(--surface)<br/>color: var(--text)"]
    Components --> KPI[".kpi-card<br/>background: var(--surface-elevated)"]
    Components --> Status[".status--match<br/>background: var(--green-dim)"]
    
    subgraph "Reactive at Runtime"
        Components
        Table
        KPI
        Status
    end
```

**Color Variable Definitions:**

The palette is defined once in `:root` for light mode, then overridden in the `@media` query for dark mode:

```css
:root {
  /* Light mode (default) */
  --bg: #fff5f5;
  --surface: #ffffff;
  --text: #1c1917;
  --accent: #be123c;
  /* ... */
}

@media (prefers-color-scheme: dark) {
  :root {
    /* Dark mode overrides */
    --bg: #1a0a0a;
    --surface: #231414;
    --text: #fde2e2;
    --accent: #fb7185;
    /* ... */
  }
}
```

At [templates/data-table.html:29-71](templates/data-table.html:29-71).

**Depth Tier Variables:**

| Variable | Light Value | Dark Value | Usage |
|---|---|---|---|
| `--surface` | `#ffffff` | `#231414` | Default card background |
| `--surface2` | `#fef0ee` | `#2e1b1b` | Table header, footer |
| `--surface-elevated` | `#fff8f7` | `#351f1f` | KPI cards (with shadow) |

The `--surface-elevated` variant creates visual hierarchy through subtle lightness shifts (2-4% difference) rather than dramatic color changes ([SKILL.md:112](SKILL.md:112-112)).

**Border Transparency:**

Borders use rgba values to adapt to both themes:

```css
--border: rgba(0, 0, 0, 0.07);        /* Light mode */
--border: rgba(255, 255, 255, 0.06);  /* Dark mode */
```

This creates borders that are "visible when you look, invisible when you don't" ([SKILL.md:112-113](SKILL.md:112-113)).

**Status Color Adaptation:**

Status indicators automatically adjust brightness for readability:

| Status | Light Mode | Dark Mode |
|---|---|---|
| Green (match) | `#16a34a` | `#4ade80` (brighter) |
| Red (gap) | `#dc2626` | `#f87171` (softer) |
| Orange (partial) | `#d97706` | `#fbbf24` (warmer) |

This ensures sufficient contrast against both light and dark backgrounds.

**Atmospheric Background:**

The page background uses subtle radial gradients to create depth:

```css
body {
  background: var(--bg);
  background-image:
    radial-gradient(ellipse at 30% 0%, var(--accent-dim) 0%, transparent 50%),
    radial-gradient(ellipse at 70% 100%, var(--green-dim) 0%, transparent 40%);
}
```

At [templates/data-table.html:77-80](templates/data-table.html:77-80). The `--accent-dim` and `--green-dim` variables adapt to the active theme, ensuring the background atmosphere remains cohesive.

**Runtime Switching:** Unlike Mermaid diagrams which require static initialization ([#7](#7)), CSS custom properties react to OS theme changes in real-time without page reload.

**Sources:** templates/data-table.html:29-85, SKILL.md:100-113, references/css-patterns.md:9-51

---

## Integration with Chart.js

While the reference template demonstrates pure HTML tables, the `data-table.html` template can incorporate **Chart.js visualizations** for dashboard use cases ([SKILL.md:190](SKILL.md:190-190)).

### Chart.js Integration Pattern

```mermaid
graph TD
    HTMLOutput["Self-contained HTML"]
    
    HTMLOutput --> CDN["<script src='https://cdn.jsdelivr.net/...'><br/>Chart.js v4"]
    HTMLOutput --> KPICards[".kpi-row<br/>(summary metrics)"]
    HTMLOutput --> DataTable[".data-table<br/>(detailed rows)"]
    HTMLOutput --> ChartContainers["Card Grid with<br/><canvas> elements"]
    
    CDN --> InitScript["<script><br/>const ctx = canvas.getContext('2d');<br/>new Chart(ctx, config);"]
    
    InitScript --> BarChart["Bar Chart<br/>Comparison data"]
    InitScript --> LineChart["Line Chart<br/>Trend over time"]
    InitScript --> DoughnutChart["Doughnut Chart<br/>Distribution"]
    
    subgraph "Theme Integration"
        InitScript -.->|"reads"| IsDark["const isDark =<br/>window.matchMedia('...')"]
        IsDark --> Colors["Chart colors:<br/>isDark ? '#fb7185' : '#be123c'"]
    end
    
    BarChart --> Output["~/.agent/diagrams/<br/>dashboard.html"]
    DataTable --> Output
```

**When to Use Chart.js:**

| Content Type | Approach | Rationale |
|---|---|---|
| Metrics with trends | Chart.js line chart + KPI cards | Visualizes change over time |
| Category comparison | Chart.js bar chart + data table | Shows relative magnitudes at a glance |
| Distribution breakdown | Chart.js doughnut + summary table | Reveals proportional relationships |
| Time-series data | Chart.js line chart + sparklines | Emphasizes temporal patterns |
| Simple inline trends | Pure SVG `<polyline>` | Avoids library overhead for basic needs |

**Configuration Pattern:**

Chart.js is loaded via CDN (see [references/libraries.md](references/libraries.md)) and initialized with JavaScript at page load. Theme-aware configuration uses the same `isDark` detection pattern as Mermaid:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
const chartConfig = {
  type: 'bar',
  data: { /* ... */ },
  options: {
    plugins: {
      legend: {
        labels: { color: isDark ? '#fde2e2' : '#1c1917' }
      }
    },
    scales: {
      x: { ticks: { color: isDark ? '#c9a3a3' : '#78716c' } },
      y: { ticks: { color: isDark ? '#c9a3a3' : '#78716c' } }
    }
  }
};
```

The color values match the CSS variables for text (`--text`) and dim text (`--text-dim`).

**Layout Pattern:**

Dashboards combine KPI cards at the top, Chart.js visualizations in the middle (arranged in `.card-grid`), and detailed data tables at the bottom. This creates a **zoom-out to zoom-in** information hierarchy: summary numbers → visual trends → detailed data.

**Alternative to Chart.js:**

For simple inline visualizations (sparklines, progress bars), pure SVG `<polyline>` elements avoid library overhead:

```html
<svg viewBox="0 0 100 30" style="width:100px;height:30px;">
  <polyline points="0,25 15,20 30,22 45,10 60,15 75,5 90,12 100,8"
    fill="none" stroke="var(--accent)" stroke-width="1.5"/>
</svg>
```

Documented at [references/css-patterns.md:810-824](references/css-patterns.md:810-824).

**Sources:** SKILL.md:190-191, references/libraries.md (for CDN imports), references/css-patterns.md:810-824

---

## Responsive Behavior

The template adapts to narrow viewports with a single breakpoint at 768px.

### Mobile Adaptations

```mermaid
graph TD
    Viewport["Viewport Width"]
    
    Viewport -->|"> 768px"| Desktop["Desktop Layout"]
    Viewport -->|"≤ 768px"| Mobile["Mobile Layout"]
    
    Desktop --> DesktopPadding["body: padding 40px"]
    Desktop --> DesktopTitle["h1: font-size 32px"]
    Desktop --> DesktopTable["table th/td:<br/>padding 14px 16px"]
    Desktop --> DesktopKPI["KPI grid:<br/>minmax(140px, 1fr)"]
    
    Mobile --> MobilePadding["body: padding 16px"]
    Mobile --> MobileTitle["h1: font-size 24px"]
    Mobile --> MobileTable["table th/td:<br/>padding 10px 12px"]
    Mobile --> MobileKPI["KPI grid:<br/>auto-collapse to 1 column<br/>if < 140px"]
    
    subgraph "Always Responsive"
        TableScroll[".table-scroll<br/>overflow-x: auto<br/>Horizontal scroll on all widths"]
    end
```

**CSS Breakpoint:**

```css
@media (max-width: 768px) {
  body { padding: 16px; }
  h1 { font-size: 24px; }
  .data-table th,
  .data-table td { padding: 10px 12px; }
}
```

At [templates/data-table.html:394-399](templates/data-table.html:394-399).

**Horizontal Table Scrolling:**

The `.table-scroll` wrapper enables horizontal scrolling on **all viewport widths** when the table exceeds container width ([templates/data-table.html:160-163](templates/data-table.html:160-163)). This is critical for wide tables with many columns:

```css
.table-scroll {
  overflow-x: auto;
  -webkit-overflow-scrolling: touch;  /* Smooth inertial scrolling on iOS */
}
```

**KPI Grid Behavior:**

The `.kpi-row` uses `auto-fit` with a minimum card width of 140px:

```css
.kpi-row {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(140px, 1fr));
  gap: 14px;
}
```

On narrow viewports, cards automatically wrap to fewer columns or stack vertically when width drops below 140px per card. No explicit breakpoint needed—the grid algorithm handles it.

**Touch Optimization:**

The `-webkit-overflow-scrolling: touch` property provides momentum scrolling on iOS devices, making horizontal table navigation feel native.

**Sources:** templates/data-table.html:394-399, templates/data-table.html:160-163, templates/data-table.html:295-300

---

## Comparison with Other Templates

The three output templates serve distinct use cases with different visual languages:

```mermaid
graph LR
    ContentInput["Input Content"]
    
    ContentInput --> RouteArch["Text-heavy<br/>architecture<br/>overviews"]
    ContentInput --> RouteMerm["Connected<br/>diagrams with<br/>topology"]
    ContentInput --> RouteTable["Tabular data<br/>comparisons<br/>dashboards"]
    
    RouteArch --> ArchTemplate["architecture.html<br/>Terracotta/Sage<br/>CSS Grid cards"]
    RouteMerm --> MermTemplate["mermaid-flowchart.html<br/>Teal/Cyan<br/>Automatic layout"]
    RouteTable --> TableTemplate["data-table.html<br/>Rose/Cranberry<br/>HTML tables"]
    
    ArchTemplate --> ArchFeature["Flow arrows<br/>Nested grids<br/>Rich card content"]
    MermTemplate --> MermFeature["Zoom controls<br/>ELK layout<br/>HandDrawn mode"]
    TableTemplate --> TableFeature["Sticky headers<br/>Status badges<br/>KPI cards"]
```

### Feature Comparison Matrix

| Aspect | architecture.html | mermaid-flowchart.html | data-table.html |
|---|---|---|---|
| **Palette** | Terracotta/Sage | Teal/Cyan | Rose/Cranberry |
| **Primary Use** | System overviews | Flowcharts, sequences, ER | Tables, audits, dashboards |
| **Layout Engine** | CSS Grid (manual) | Mermaid + ELK (automatic) | HTML tables (semantic) |
| **Connection Display** | Flow arrows (CSS/SVG) | Mermaid edges with labels | N/A (no connections) |
| **Text Capacity** | High (rich cards) | Low (constrained nodes) | High (wide columns) |
| **Interaction** | Hover effects | Zoom controls mandatory | Row hover |
| **Data Structure** | Hierarchical sections | Graph topology | Rows × columns |
| **Status Indicators** | Node depth tiers | Node color classes | Status badges |
| **Accessibility** | Semantic HTML | SVG with labels | Native table semantics |

### When to Use Each Template

**Use `data-table.html` when:**
- Content has explicit row-by-row structure (requirements vs. implementation)
- Status indicators are needed for each item (match/gap/partial)
- Comparisons involve 3+ entities in columns
- Metrics dashboard includes summary KPIs + detail tables
- Data needs to be copyable (native table selection)

**Use `architecture.html` when:**
- Card content is more important than connections between cards
- Descriptions, code snippets, or tool lists need to appear in nodes
- Visual topology is simple (vertical flow, nested subsystems)
- Manual control over layout positioning is desired

**Use `mermaid-flowchart.html` when:**
- Connections between elements are the primary focus
- Automatic edge routing is needed (many crossing paths)
- Diagram type is standard (flowchart, sequence, ER, state machine)
- Zoom controls are essential (complex, large-scale diagrams)

The routing decision is made during the **Structure phase** ([#2.1](#2.1)) based on content analysis at [SKILL.md:42-65](SKILL.md:42-65).

**Sources:** SKILL.md:42-65, Diagram 4 from high-level architecture, templates/architecture.html, templates/mermaid-flowchart.html, templates/data-table.html

---

## Quality Checks

Before delivering HTML output using this template, the system applies seven quality gates documented in [#8.2](#8.2). For `data-table.html` specifically:

### Template-Specific Checks

```mermaid
graph TD
    Generate["Generate data-table.html"]
    
    Generate --> Q1["Squint Test:<br/>Visual hierarchy clear?"]
    Q1 -->|Pass| Q2["Swap Test:<br/>Rose palette distinguishable?"]
    Q2 -->|Pass| Q3["Both Themes:<br/>Light & dark intentional?"]
    Q3 -->|Pass| Q4["Content Complete:<br/>All data represented?"]
    Q4 -->|Pass| Q5["Overflow Check:<br/>Table scrolls properly?"]
    Q5 -->|Pass| Q6["Status Badges:<br/>Colors accessible?"]
    Q6 -->|Pass| Q7["Clean Open:<br/>No console errors?"]
    
    Q1 -->|Fail| Fix1["Increase KPI card<br/>visual weight"]
    Q2 -->|Fail| Fix2["Push rose/cranberry<br/>further from pink/purple"]
    Q3 -->|Fail| Fix3["Fix dark mode<br/>contrast issues"]
    Q4 -->|Fail| Fix4["Add missing rows<br/>or columns"]
    Q5 -->|Fail| Fix5["Apply min-width: 0<br/>to table cells"]
    Q6 -->|Fail| Fix6["Adjust status<br/>color contrast"]
    Q7 -->|Fail| Fix7["Debug JS/CSS<br/>issues"]
    
    Q7 -->|Pass| Deliver["Deliver to User"]
```

**Critical Checks for Tables:**

1. **Wide Column Text Wrapping:** Cells with `.wide` class must wrap naturally without truncation. Test by resizing browser to narrow widths ([templates/data-table.html:206-209](templates/data-table.html:206-209)).

2. **Status Badge Contrast:** Verify all three badge types (`--match`, `--gap`, `--partial`) have sufficient contrast against both alternating row backgrounds in both themes.

3. **Sticky Header Persistence:** Scroll the table vertically and confirm `<thead>` remains visible. The `z-index: 2` must appear above row content.

4. **KPI Card Prominence:** KPI cards must feel elevated above the table surface via `box-shadow` and `var(--surface-elevated)` background. The squint test should reveal clear hierarchy.

5. **Horizontal Scroll Indicator:** On narrow viewports, table should indicate scrollability (typically via scrollbar or cut-off content). `-webkit-overflow-scrolling: touch` provides inertial scrolling on mobile.

6. **Footer Row Alignment:** The `<tfoot>` summary row must align with column widths, especially when using `colspan` for aggregate data.

7. **Animation Stagger:** Rows should animate sequentially with visible delay (40ms intervals). If all rows appear simultaneously, `--i` variables may be missing.

**Common Failure Modes:**

| Issue | Symptom | Fix |
|---|---|---|
| Cell overflow | Text escapes container | Add `overflow-wrap: break-word`, verify `min-width: 0` on parent |
| Header not sticky | Header scrolls away | Check `position: sticky` and `z-index` values |
| Badge contrast | Unreadable in dark mode | Adjust `--green-dim` opacity or foreground color |
| No animations | Content appears instantly | Verify `.animate` class and `--i` attributes |
| Horizontal scroll missing | Wide table truncated | Check `.table-scroll` wrapper with `overflow-x: auto` |

**Sources:** SKILL.md:217-226, templates/data-table.html:1-541, references/css-patterns.md:166-229

---

## Code Entity Reference

Key CSS classes and HTML structures used in this template:

### Primary Classes

| Class | File Location | Purpose |
|---|---|---|
| `.container` | [templates/data-table.html:107-110](templates/data-table.html:107-110) | Max-width wrapper (1000px) |
| `.kpi-row` | [templates/data-table.html:295-300](templates/data-table.html:295-300) | Grid container for KPI cards |
| `.kpi-card` | [templates/data-table.html:302-308](templates/data-table.html:302-308) | Individual metric card (elevated) |
| `.kpi-card__value` | [templates/data-table.html:310-316](templates/data-table.html:310-316) | Large numeric value (32px) |
| `.kpi-card__label` | [templates/data-table.html:322-330](templates/data-table.html:322-330) | Uppercase monospace label |
| `.table-wrap` | [templates/data-table.html:152-158](templates/data-table.html:152-158) | Rounded container with border |
| `.table-scroll` | [templates/data-table.html:160-163](templates/data-table.html:160-163) | Horizontal scroll wrapper |
| `.data-table` | [templates/data-table.html:166-171](templates/data-table.html:166-171) | HTML `<table>` element |
| `.data-table thead` | [templates/data-table.html:174-178](templates/data-table.html:174-178) | Sticky header section |
| `.data-table .wide` | [templates/data-table.html:206-209](templates/data-table.html:206-209) | Text-heavy column (220-440px) |
| `.status` | [templates/data-table.html:246-257](templates/data-table.html:246-257) | Status badge base styles |
| `.status--match` | [templates/data-table.html:259-262](templates/data-table.html:259-262) | Green success indicator |
| `.status--gap` | [templates/data-table.html:264-267](templates/data-table.html:264-267) | Red error/gap indicator |
| `.status--partial` | [templates/data-table.html:269-272](templates/data-table.html:269-272) | Orange warning indicator |
| `details.collapsible` | [templates/data-table.html:333-377](templates/data-table.html:333-377) | Native expandable section |
| `.animate` | [templates/data-table.html:93-96](templates/data-table.html:93-96) | Staggered fade-up animation |

### CSS Custom Properties (Rose/Cranberry Palette)

| Variable | Light Value | Dark Value | Usage |
|---|---|---|---|
| `--bg` | `#fff5f5` | `#1a0a0a` | Page background |
| `--surface` | `#ffffff` | `#231414` | Card backgrounds |
| `--surface-elevated` | `#fff8f7` | `#351f1f` | KPI cards |
| `--accent` | `#be123c` | `#fb7185` | Primary accent |
| `--accent-dim` | `rgba(190,18,60,0.06)` | `rgba(251,113,133,0.12)` | Subtle backgrounds |
| `--green` | `#16a34a` | `#4ade80` | Match status |
| `--red` | `#dc2626` | `#f87171` | Gap status |
| `--orange` | `#d97706` | `#fbbf24` | Partial status |

Defined at [templates/data-table.html:29-71](templates/data-table.html:29-71).

### Animation Variables

| Variable | Purpose | Example |
|---|---|---|
| `--i` | Stagger order (integer) | `style="--i: 5"` → 200ms delay |
| `animation-delay` | Calculated from `--i` | `calc(var(--i, 0) * 0.04s)` |

Used throughout template for choreographed entrance animations.

**Sources:** templates/data-table.html:1-541

---

# Page: Theming and Dark Mode

# Theming and Dark Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)
- [references/libraries.md](references/libraries.md)

</details>



This document explains the visual-explainer's theming architecture, which uses a two-tier system to support light and dark color schemes. The CSS layer switches themes reactively via `@media (prefers-color-scheme)`, while external libraries (Mermaid, Chart.js, anime.js) read the user's preference once at page load and require a page reload to switch themes.

For the CSS patterns that apply these themes to specific components, see [CSS Patterns Reference](#5.1). For library-specific configuration details beyond theming, see [External Libraries Configuration](#5.2).

---

## Architecture Overview

The theming system operates on two distinct layers with different capabilities:

```mermaid
graph TB
    subgraph "Browser Environment"
        MEDIA["@media (prefers-color-scheme: dark)"]
        PREF["window.matchMedia()"]
    end
    
    subgraph "Tier 1: Reactive CSS Layer"
        ROOT[":root CSS Variables"]
        MEDIAQ["@media Query Override"]
        COMPUTED["getComputedStyle()"]
        
        ROOT --> MEDIAQ
        MEDIA --> MEDIAQ
    end
    
    subgraph "Tier 2: Static Initialization Layer"
        ISDARK["const isDark = matchMedia.matches"]
        TERN["JavaScript Ternaries"]
        
        PREF --> ISDARK
        ISDARK --> TERN
    end
    
    subgraph "External Library Configs"
        MERM["mermaid.initialize({ themeVariables })"]
        CHART["new Chart({ options })"]
        ANIME["anime({ targets })"]
        
        TERN --> MERM
        TERN --> CHART
        TERN --> ANIME
    end
    
    subgraph "CSS Override Bridge"
        OVERRIDE[".mermaid .nodeLabel { color: var(--text) !important }"]
        
        MEDIAQ -.reads at runtime.-> OVERRIDE
        MERM -.rendered SVG.-> OVERRIDE
    end
    
    MEDIAQ -->|"Reactive switching"| HTML["Page Styles"]
    MERM -->|"Static colors in SVG"| SVG["Mermaid Diagram"]
    CHART -->|"Static colors in canvas"| CANVAS["Chart.js Canvas"]
    ANIME -->|"Respects prefers-reduced-motion"| ANIM["Animations"]
    
    OVERRIDE -->|"Forces reactive colors"| SVG
```

**Sources:** [SKILL.md:100-110](), [references/libraries.md:326-334](), [references/css-patterns.md:6-51]()

---

## Tier 1: CSS Custom Properties (Reactive)

The CSS layer defines all color palettes as custom properties in `:root`, with overrides in an `@media (prefers-color-scheme: dark)` query. This allows immediate theme switching when the user changes their system preference.

### Base Pattern

The system defines both light and dark palettes. The default palette goes in `:root`, and the alternate goes in the media query:

```mermaid
graph LR
    ROOT[":root { --bg: light-value }"]
    DARK["@media (prefers-color-scheme: dark)"]
    OVERRIDE[":root { --bg: dark-value }"]
    ELEM["body { background: var(--bg) }"]
    
    ROOT --> ELEM
    DARK --> OVERRIDE
    OVERRIDE -.overrides.-> ROOT
    OVERRIDE --> ELEM
```

**Sources:** [references/css-patterns.md:9-50](), [SKILL.md:100-110]()

### Variable Categories

The palette defines four categories of variables:

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Base surfaces** | `--bg`, `--surface`, `--surface-elevated` | Page background and card surfaces with depth tiers |
| **Borders** | `--border`, `--border-bright` | Low-opacity borders (8% in light, 6% in dark) |
| **Text** | `--text`, `--text-dim` | Primary and secondary text colors |
| **Semantic accents** | `--node-a`, `--node-b`, `--node-c`, and their `-dim` variants | Diagram element colors with background-safe transparency |

Each accent color has a full variant (e.g., `--node-a`) for borders and foregrounds, and a dim variant (e.g., `--node-a-dim`) for backgrounds and subtle tints.

**Sources:** [references/css-patterns.md:10-50]()

### Implementation Example

[references/css-patterns.md:9-50]() demonstrates the complete pattern:

```css
:root {
  --bg: #f8f9fa;
  --surface: #ffffff;
  --border: rgba(0, 0, 0, 0.08);
  --text: #1a1a2e;
  --accent: #0891b2;
  --accent-dim: rgba(8, 145, 178, 0.1);
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --border: rgba(255, 255, 255, 0.06);
    --text: #e6edf3;
    --accent: #22d3ee;
    --accent-dim: rgba(34, 211, 238, 0.12);
  }
}
```

All page styles reference these variables via `var(--bg)`, `var(--text)`, etc., ensuring automatic updates when the media query activates.

**Sources:** [references/css-patterns.md:9-50]()

---

## Tier 2: External Library Initialization (Static)

External libraries initialize once at page load. They cannot reactively respond to theme changes because their rendering happens in isolated contexts (SVG for Mermaid, canvas for Chart.js).

### Initialization Pattern

All libraries follow the same pattern:

```mermaid
graph TD
    LOAD["Page Load"]
    MATCH["window.matchMedia('(prefers-color-scheme: dark)')"]
    ISDARK["const isDark = mediaQuery.matches"]
    
    LOAD --> MATCH
    MATCH --> ISDARK
    
    ISDARK --> COND{"isDark === true?"}
    
    COND -->|Yes| DVAL["Use dark palette values"]
    COND -->|No| LVAL["Use light palette values"]
    
    DVAL --> INIT["Library initialization"]
    LVAL --> INIT
    
    INIT --> RENDER["Static rendering (SVG/Canvas)"]
    RENDER --> LOCKED["Theme locked until reload"]
```

**Sources:** [references/libraries.md:326-334](), [references/libraries.md:40-68](), [references/libraries.md:346-376]()

### The `isDark` Boolean

Every library-dependent script starts with:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
```

This boolean determines color selection via JavaScript ternaries:

```javascript
primaryColor: isDark ? '#2d1b69' : '#ede9fe'
```

The value is read once and never updated. If the user switches their system theme, the library colors remain unchanged until the page reloads.

**Sources:** [references/libraries.md:40-42](), [references/libraries.md:330-331](), [references/libraries.md:346]()

---

## Mermaid Theming

Mermaid has the most complex theming requirements due to its SVG rendering and extensive customization surface.

### Base Theme Requirement

Mermaid must use `theme: 'base'` — it's the only theme that respects all `themeVariables` overrides. Built-in themes (`default`, `dark`, `forest`, `neutral`) ignore most customization.

```mermaid
graph LR
    INIT["mermaid.initialize()"]
    THEME["theme: 'base'"]
    VARS["themeVariables: { ... }"]
    
    INIT --> THEME
    INIT --> VARS
    
    THEME --> FULL["Full variable control"]
    VARS --> FULL
    
    THEME2["theme: 'default'"] -.blocked.-> IGNORE["Most variables ignored"]
```

**Sources:** [references/libraries.md:35-36](), [SKILL.md:67]()

### themeVariables Configuration

[references/libraries.md:40-68]() shows the complete initialization:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

mermaid.initialize({
  startOnLoad: true,
  theme: 'base',
  look: 'classic',  // or 'handDrawn'
  themeVariables: {
    // Node backgrounds and borders
    primaryColor: isDark ? '#2d1b69' : '#ede9fe',
    primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
    primaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
    
    // Edge colors
    lineColor: isDark ? '#6b7280' : '#9ca3af',
    
    // Global text
    fontSize: '16px',
    fontFamily: 'var(--font-body)',
  }
});
```

These variables set the *default* colors for Mermaid's internal rendering, but they're static once set.

**Sources:** [references/libraries.md:40-68]()

### The CSS Override Bridge

The critical limitation: `themeVariables.primaryTextColor` only affects DEFAULT nodes. Any `classDef` that sets `color:` will hardcode a value that breaks in the opposite color scheme.

The workaround uses CSS overrides to force Mermaid's SVG text elements to use reactive CSS variables:

[references/libraries.md:120-128]():

```css
/* Force node/edge text to follow page's color scheme */
.mermaid .nodeLabel { 
  color: var(--text) !important; 
}

.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important; 
}

.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}
```

This bridges the static `themeVariables` (which set node backgrounds and borders) with the reactive CSS layer (which sets text colors). Without these overrides, Mermaid diagrams have broken text colors in one theme.

**Sources:** [references/libraries.md:120-128]()

### classDef Limitations

Mermaid's `classDef` syntax accepts static text only — no CSS variables or JavaScript ternaries. Two rules prevent theme breakage:

**Rule 1: Never set `color:` in classDef**

```mermaid
graph LR
    WRONG["classDef highlight color:#7c3aed"]
    RIGHT["classDef highlight fill:#b5761433,stroke:#b57614"]
    
    WRONG -.hardcodes.-> BREAK["Breaks in opposite theme"]
    RIGHT -.lets CSS override.-> WORKS["Works in both themes"]
```

The CSS overrides can only fix text color if `classDef` doesn't set it.

**Rule 2: Use semi-transparent fills (8-digit hex)**

Opaque fills like `fill:#fefce8` render as bright boxes in dark mode. Semi-transparent fills (alpha `20`-`77`) tint the underlying surface color, which works in both themes:

```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
```

**Sources:** [references/libraries.md:175-189]()

### Mermaid Theming Flow

```mermaid
sequenceDiagram
    participant Page as Page Load
    participant JS as JavaScript
    participant Merm as mermaid.initialize()
    participant SVG as Rendered SVG
    participant CSS as CSS Overrides
    participant User as User Theme Switch
    
    Page->>JS: Execute <script type="module">
    JS->>JS: const isDark = matchMedia().matches
    JS->>Merm: theme: 'base', themeVariables: { ... }
    Merm->>SVG: Render diagram with static colors
    CSS->>SVG: Apply .nodeLabel { color: var(--text) !important }
    SVG->>User: Display with reactive text colors
    
    User->>User: Switch OS to light/dark mode
    Note over SVG: Node backgrounds/borders stay same
    CSS->>SVG: Text colors update via var(--text)
    SVG->>User: Partially updated theme
```

**Sources:** [references/libraries.md:326-334](), [references/libraries.md:120-128]()

---

## Chart.js Theming

Chart.js follows the same `isDark` pattern but requires manual color configuration for every chart element.

### Initialization Pattern

[references/libraries.md:346-376]() demonstrates the pattern:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

// Define palette based on isDark
const textColor = isDark ? '#8b949e' : '#6b7280';
const gridColor = isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)';

// Read font family from CSS variable
const fontFamily = getComputedStyle(document.documentElement)
  .getPropertyValue('--font-body').trim() || 'system-ui, sans-serif';

new Chart(document.getElementById('myChart'), {
  type: 'bar',
  data: {
    datasets: [{
      backgroundColor: isDark ? 'rgba(129, 140, 248, 0.6)' : 'rgba(79, 70, 229, 0.6)',
      borderColor: isDark ? '#818cf8' : '#4f46e5',
    }]
  },
  options: {
    plugins: {
      legend: { labels: { color: textColor, font: { family: fontFamily } } }
    },
    scales: {
      x: { ticks: { color: textColor }, grid: { color: gridColor } },
      y: { ticks: { color: textColor }, grid: { color: gridColor } }
    }
  }
});
```

Unlike Mermaid, Chart.js has no CSS override mechanism. All colors are locked at initialization. Font family can be read from CSS variables via `getComputedStyle()`, but colors must be set via JavaScript ternaries.

**Sources:** [references/libraries.md:346-376]()

---

## anime.js and Accessibility

anime.js respects `prefers-reduced-motion` to disable animations for users with motion sensitivity:

[references/libraries.md:402-434]() shows the pattern:

```javascript
const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!prefersReduced) {
  anime({
    targets: '.node',
    opacity: [0, 1],
    translateY: [20, 0],
    delay: anime.stagger(80, { start: 200 }),
    easing: 'easeOutCubic',
    duration: 500,
  });
}
```

Corresponding CSS ensures elements are visible if animations don't run:

```css
.node { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .node { opacity: 1 !important; }
}
```

anime.js has minimal theme interaction — it doesn't set colors directly. The system uses the same `isDark` boolean if animations need theme-aware colors (e.g., for `strokeDashoffset` animation colors).

**Sources:** [references/libraries.md:402-444](), [references/css-patterns.md:799-807]()

---

## Workarounds and Limitations

### Limitation: Static Library Colors

Mermaid SVG internals, Chart.js canvases, and anime.js configurations cannot update when the user switches their system theme. Only a page reload re-evaluates `isDark` and reinitializes libraries.

### Workaround: CSS Overrides for Mermaid

The CSS override pattern bridges reactive and static layers for Mermaid text:

```mermaid
graph TB
    VARS["themeVariables (static)"]
    CSS["CSS overrides (reactive)"]
    
    VARS -->|Sets| BG["Node backgrounds"]
    VARS -->|Sets| BORDER["Node borders"]
    VARS -->|Attempts to set| TEXT["Node text"]
    
    CSS -->|Overrides| TEXT
    CSS -->|Updates on theme switch| REACTIVE["var(--text)"]
    
    REACTIVE -.reads from.-> MEDIAQ["@media (prefers-color-scheme: dark)"]
```

This gives Mermaid diagrams *partial* reactivity: text colors update, but node backgrounds and borders remain locked until reload.

**Sources:** [references/libraries.md:120-128](), [Diagram 5 from context]()

### Design Decision: Dark-First vs Light-First

SKILL.md recommends choosing the primary aesthetic for `:root` and putting the alternate in the media query:

| Aesthetic | Primary Palette | Pattern |
|-----------|----------------|---------|
| Editorial, blueprint, paper/ink | Light | `:root` = light, `@media` = dark |
| Neon, terminal, IDE-inspired | Dark | `:root` = dark, `@media` = light |

This ensures the diagram's intended aesthetic appears in the default state, with the alternate theme as a fallback.

**Sources:** [SKILL.md:100-110]()

### Limitation: No Live Theme Switching UI

The system relies on OS-level theme preferences. There's no in-page toggle for theme switching because:

1. CSS variables respond to `@media` automatically (no JS needed)
2. External libraries can't update without full reinitialization
3. Full reinitialization would re-render diagrams (visual disruption)

Users who want to preview both themes must change their OS setting and reload the page.

**Sources:** [references/libraries.md:326-334]()

---

## Theme Definition Checklist

When defining a new theme palette, ensure all variable categories are set:

```mermaid
graph TD
    START["Define New Palette"]
    
    START --> CAT1["Base Surfaces<br/>--bg, --surface, --surface-elevated"]
    START --> CAT2["Borders<br/>--border, --border-bright"]
    START --> CAT3["Text<br/>--text, --text-dim"]
    START --> CAT4["Accents<br/>--node-a/b/c, --accent"]
    START --> CAT5["Accent Backgrounds<br/>-dim variants"]
    
    CAT1 --> TEST1{"2-4% lightness<br/>difference between<br/>surface tiers?"}
    CAT2 --> TEST2{"Borders at<br/>6-8% opacity?"}
    CAT3 --> TEST3{"Sufficient<br/>contrast ratio?"}
    CAT4 --> TEST4{"3-5 accent<br/>colors defined?"}
    CAT5 --> TEST5{"Each accent has<br/>dim variant at<br/>10-12% alpha?"}
    
    TEST1 -->|Yes| LIGHT["Light palette complete"]
    TEST2 -->|Yes| LIGHT
    TEST3 -->|Yes| LIGHT
    TEST4 -->|Yes| LIGHT
    TEST5 -->|Yes| LIGHT
    
    LIGHT --> DARK["Define dark palette<br/>in @media query"]
    
    DARK --> ISDARK["Set isDark ternaries<br/>for external libraries"]
    
    ISDARK --> VERIFY["Verify both themes<br/>in browser"]
```

**Sources:** [references/css-patterns.md:9-50](), [SKILL.md:100-110](), [SKILL.md:221-222]()

---

## Typography Integration

Font family references bridge CSS variables and external library configs:

[references/libraries.md:449-462]() shows the font loading pattern:

```html
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
```

Fonts are defined as CSS variables:

```css
:root {
  --font-body: 'Outfit', system-ui, sans-serif;
  --font-mono: 'Space Mono', 'SF Mono', Consolas, monospace;
}
```

External libraries read these variables at initialization:

```javascript
// Mermaid
mermaid.initialize({
  themeVariables: {
    fontFamily: 'var(--font-body)'
  }
});

// Chart.js
const fontFamily = getComputedStyle(document.documentElement)
  .getPropertyValue('--font-body').trim();
```

This ensures consistent typography across CSS-rendered content and library-rendered diagrams.

**Sources:** [references/libraries.md:61-62](), [references/libraries.md:349-350](), [references/libraries.md:449-462]()

---

## Summary

The visual-explainer theming system splits color management across two tiers:

| Layer | Technology | Reactive? | Coverage |
|-------|-----------|-----------|----------|
| **CSS Variables** | `:root` + `@media` | Yes | Page styles, Mermaid text via overrides |
| **Library Init** | JavaScript ternaries | No | Mermaid node colors, Chart.js, anime.js |

The CSS override bridge for Mermaid (`.nodeLabel { color: var(--text) !important }`) provides partial reactivity, allowing text to update without page reload while node backgrounds remain static.

All external libraries read `window.matchMedia('(prefers-color-scheme: dark)').matches` once at load to select between light and dark palettes via JavaScript ternaries. Theme switching requires a page reload.

**Sources:** [SKILL.md:100-110](), [references/libraries.md:326-334](), [references/css-patterns.md:6-51](), [references/libraries.md:120-128]()

---

# Page: Verification and Quality Assurance

# Verification and Quality Assurance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [prompts/diff-review.md](prompts/diff-review.md)
- [prompts/fact-check.md](prompts/fact-check.md)
- [prompts/plan-review.md](prompts/plan-review.md)

</details>



The visual-explainer system implements a **two-stage validation architecture** that ensures both factual accuracy and presentation quality. The first stage (verification checkpoint) validates data against authoritative sources before HTML generation begins. The second stage (quality check gates) tests the generated output against seven distinct quality criteria. This dual approach prevents both hallucination (generating false information) and presentation failures (broken layouts, missing features).

For detailed information about the verification checkpoint process, see [Verification Checkpoint](#8.1). For the seven quality gates and their remediation strategies, see [Quality Check Gates](#8.2).

---

## Two-Stage Validation Architecture

The system separates **data verification** (Stage 1) from **output quality** (Stage 2), ensuring that even beautifully styled output is rejected if factually incorrect, and factually correct output is refined until presentation meets standards.

### Stage 1: Verification Checkpoint

**When it applies**: Prompt templates that gather data from external sources (`/diff-review`, `/plan-review`, `/project-recap`, `/fact-check`). Does not apply to `/generate-web-diagram`, which generates from a topic without data gathering.

**When it runs**: After data gathering completes but before HTML generation begins. This prevents false information from entering the output.

**Diagram: Verification Checkpoint in the Workflow**

```mermaid
flowchart TD
    User["User invokes prompt template"]
    Gather["Data Gathering Phase<br/>Run git commands<br/>Read files<br/>Parse conversation context"]
    Checkpoint{"Prompt uses<br/>verification?"}
    Extract["Extract All Claims<br/>Quantitative figures<br/>Function/type names<br/>Behavior descriptions<br/>Structural assertions<br/>Temporal facts"]
    Verify["Verify Each Claim<br/>Re-run git commands<br/>Re-read files<br/>Check existence<br/>Validate behavior"]
    Classify["Classify Results<br/>✓ Confirmed<br/>⚠️ Corrected<br/>❌ Unverifiable"]
    FactSheet["Generate Fact Sheet<br/>Source of truth<br/>All claims + citations<br/>No speculation"]
    Generate["HTML Generation<br/>Must use Fact Sheet<br/>Cannot deviate"]
    QualityGates["Quality Check Gates<br/>7-gate validation"]
    Deliver["Deliver to User"]
    
    User --> Gather
    Gather --> Checkpoint
    Checkpoint -->|"diff-review<br/>plan-review<br/>project-recap<br/>fact-check"| Extract
    Checkpoint -->|"generate-web-diagram"| Generate
    Extract --> Verify
    Verify --> Classify
    Classify --> FactSheet
    FactSheet --> Generate
    Generate --> QualityGates
    QualityGates --> Deliver
```

**Sources**: [SKILL.md:1-226](), [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

### Stage 2: Quality Check Gates

**When it applies**: All generated HTML outputs, regardless of prompt template.

**When it runs**: After HTML generation completes, before delivery to user. Each gate must pass before proceeding.

**Diagram: Quality Check Gates Flow**

```mermaid
flowchart TD
    Gen["HTML Generated"]
    Q1["Gate 1: Squint Test<br/>Visual hierarchy clear when blurred?"]
    Q2["Gate 2: Swap Test<br/>Distinguishable from template?"]
    Q3["Gate 3: Both Themes<br/>Light & dark both intentional?"]
    Q4["Gate 4: Content Complete<br/>Conveys what user asked for?"]
    Q5["Gate 5: Overflow Check<br/>Content clips or escapes?"]
    Q6["Gate 6: Mermaid Zoom<br/>Every diagram has zoom controls?"]
    Q7["Gate 7: Clean File<br/>No console errors or layout shifts?"]
    Deliver["Deliver to User"]
    
    Gen --> Q1
    Q1 -->|Pass| Q2
    Q2 -->|Pass| Q3
    Q3 -->|Pass| Q4
    Q4 -->|Pass| Q5
    Q5 -->|Pass| Q6
    Q6 -->|Pass| Q7
    Q7 -->|Pass| Deliver
    
    Q1 -->|Fail| Fix1["Strengthen visual distinction"]
    Q2 -->|Fail| Fix2["Push aesthetic further"]
    Q3 -->|Fail| Fix3["Fix broken theme"]
    Q4 -->|Fail| Fix4["Add missing information"]
    Q5 -->|Fail| Fix5["Apply min-width: 0<br/>overflow-wrap<br/>absolute markers"]
    Q6 -->|Fail| Fix6["Add +/-/reset buttons<br/>Ctrl+scroll<br/>click-drag"]
    Q7 -->|Fail| Fix7["Debug and fix issues"]
    
    Fix1 --> Q1
    Fix2 --> Q2
    Fix3 --> Q3
    Fix4 --> Q4
    Fix5 --> Q5
    Fix6 --> Q6
    Fix7 --> Q7
```

**Sources**: [SKILL.md:217-226]()

---

## The Verification Checkpoint Process

The verification checkpoint creates a **Fact Sheet** that serves as the source of truth during HTML generation. This section provides an overview; see [Verification Checkpoint](#8.1) for detailed mechanics.

### Claim Extraction

The system extracts every verifiable factual claim from gathered data:

| Claim Type | Examples | Verification Method |
|------------|----------|---------------------|
| **Quantitative** | Line counts, file counts, function counts, test counts, any numeric metrics | Re-run git commands, compare output |
| **Naming** | Function names, type names, module names, file paths | Re-read files, verify existence |
| **Behavioral** | Descriptions of what code does, how things work, before/after comparisons | Read code, trace execution paths |
| **Structural** | Architecture claims, dependency relationships, import chains, module boundaries | Parse imports, analyze file structure |
| **Temporal** | Git history claims, commit attributions, timeline entries | Re-run `git log`, `git show`, `git diff` |

**Sources**: [prompts/diff-review.md:27-32](), [prompts/fact-check.md:17-23]()

### Verification Against Source

For each extracted claim, the system goes to the authoritative source:

```mermaid
flowchart LR
    Claim["Extracted Claim"]
    Type{"Claim Type"}
    GitCmd["Re-run git command<br/>git diff --stat<br/>git log<br/>git show"]
    ReadFile["Re-read file<br/>Check function signature<br/>Validate behavior"]
    CheckExist["Check existence<br/>File path<br/>Function/type name"]
    Compare["Compare claim vs. reality"]
    Result["Classification:<br/>Confirmed / Corrected / Unverifiable"]
    
    Claim --> Type
    Type -->|"Quantitative<br/>Temporal"| GitCmd
    Type -->|"Behavioral<br/>Structural"| ReadFile
    Type -->|Naming| CheckExist
    GitCmd --> Compare
    ReadFile --> Compare
    CheckExist --> Compare
    Compare --> Result
```

**Sources**: [prompts/fact-check.md:26-36](), [prompts/diff-review.md:16-26]()

### Classification System

Each claim receives one of three classifications:

| Classification | Meaning | Action in HTML |
|----------------|---------|----------------|
| **✓ Confirmed** | Claim matches code/output exactly | Use as stated |
| **⚠️ Corrected** | Claim was inaccurate | Use corrected value, note in fact sheet |
| **❌ Unverifiable** | Claim cannot be checked (file doesn't exist, requires runtime testing) | Mark as "uncertain" rather than stating as fact |

The system explicitly avoids omitting unverifiable claims—transparency prevents false confidence. If a claim cannot be verified, it is labeled as uncertain rather than treated as confirmed.

**Sources**: [prompts/fact-check.md:33-36](), [prompts/diff-review.md:31-32]()

### The Fact Sheet as Source of Truth

The verification checkpoint produces a **Fact Sheet**—a structured document containing all extracted claims, their classifications, and source citations. During HTML generation, the agent must adhere to the Fact Sheet without deviation. No inference, speculation, or elaboration beyond the verified data is permitted.

**Diagram: Fact Sheet Structure and Usage**

```mermaid
flowchart TD
    subgraph FactSheet["Fact Sheet Structure"]
        Claims["All Extracted Claims"]
        Class["Classification per claim:<br/>Confirmed / Corrected / Unverifiable"]
        Cite["Source citations:<br/>git command output<br/>file:line references"]
        Corrected["Corrected values<br/>for inaccurate claims"]
    end
    
    subgraph Generation["HTML Generation Phase"]
        Read["Read Fact Sheet"]
        NoDeviate["No deviation allowed<br/>No inference<br/>No speculation"]
        UseData["Use only verified data"]
        MarkUncertain["Mark unverifiable claims<br/>as 'uncertain'"]
    end
    
    Claims --> Read
    Class --> Read
    Cite --> Read
    Corrected --> Read
    Read --> NoDeviate
    NoDeviate --> UseData
    NoDeviate --> MarkUncertain
```

**Sources**: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

---

## Quality Check Gates

The seven quality gates test different aspects of the generated HTML. Each gate has specific validation criteria and remediation actions. This section provides an overview; see [Quality Check Gates](#8.2) for detailed validation methods.

### Gate Responsibilities

| Gate | Tests | Failure Indicates | Remediation File Reference |
|------|-------|-------------------|----------------------------|
| **1. Squint Test** | Visual hierarchy perceivable when blurred | Insufficient visual distinction between sections | [SKILL.md:219]() |
| **2. Swap Test** | Output distinguishable after font/color replacement | Over-reliance on template, no unique aesthetic | [SKILL.md:220]() |
| **3. Both Themes** | Light and dark modes both look intentional | Broken color scheme in one theme | [SKILL.md:221]() |
| **4. Content Complete** | Output addresses user request | Missing information, incomplete answer | [SKILL.md:222]() |
| **5. Overflow Check** | No content clipping or container escape | Missing `min-width: 0`, `overflow-wrap`, or marker positioning | [SKILL.md:223]() |
| **6. Mermaid Zoom** | Every Mermaid diagram has interactive zoom controls | Missing `+/-/reset` buttons, `Ctrl+scroll`, or `click-drag` | [SKILL.md:224]() |
| **7. Clean File** | No console errors, broken fonts, or layout shifts | Technical errors, broken dependencies | [SKILL.md:225]() |

**Sources**: [SKILL.md:217-226]()

### Parallel Validation with Sequential Gating

While the diagram in the previous section shows a linear flow, the gates are conceptually **parallel validations**—each tests a distinct aspect (visual hierarchy, theme switching, overflow protection, etc.). However, they are checked **sequentially** to provide clear remediation paths. If a gate fails, the specific remediation action is applied before rechecking.

**Diagram: Gate-Specific Validations Mapped to Code Patterns**

```mermaid
flowchart LR
    subgraph Gates["Quality Gates"]
        G1["Squint Test"]
        G2["Swap Test"]
        G3["Both Themes"]
        G4["Content Complete"]
        G5["Overflow Check"]
        G6["Mermaid Zoom"]
        G7["Clean File"]
    end
    
    subgraph Patterns["CSS Pattern References"]
        CSS1["Visual hierarchy<br/>depth tiers<br/>hero/elevated/flat/recessed"]
        CSS2["Aesthetic variation<br/>9 aesthetic directions"]
        CSS3[":root CSS custom properties<br/>@media prefers-color-scheme"]
        CSS4["Section structure<br/>from prompt template"]
        CSS5["min-width: 0<br/>overflow-wrap<br/>absolute list markers"]
        CSS6[".mermaid-wrap zoom controls<br/>+/-/reset buttons<br/>Ctrl+scroll<br/>click-drag panning"]
        CSS7["CDN imports<br/>script initialization<br/>error handling"]
    end
    
    G1 --> CSS1
    G2 --> CSS2
    G3 --> CSS3
    G4 --> CSS4
    G5 --> CSS5
    G6 --> CSS6
    G7 --> CSS7
```

**Sources**: [SKILL.md:217-226]()

### Critical Gates: Overflow and Mermaid Zoom

Two gates are particularly strict due to common failure modes:

**Gate 5 (Overflow Check)** prevents content from clipping or escaping containers—a frequent issue in CSS Grid and Flexbox layouts where child elements don't automatically constrain their intrinsic size. The required fixes are:
- `min-width: 0` on all grid/flex children
- `overflow-wrap: break-word` on text containers
- Absolute positioning for list markers (never `display: flex` on `<li>`)

**Gate 6 (Mermaid Zoom)** is non-negotiable: every `.mermaid-wrap` container must have zoom controls. Complex Mermaid diagrams render at small sizes and are unreadable without zoom. Required features:
- `+` / `-` / `reset` buttons
- `Ctrl+scroll` or `Cmd+scroll` zoom
- Click-and-drag panning with `cursor: grab` / `cursor: grabbing`

**Sources**: [SKILL.md:223-224]()

---

## Verification in Different Prompt Templates

Each prompt template uses the verification checkpoint differently based on its data gathering strategy.

**Diagram: Verification Usage by Prompt Template**

```mermaid
flowchart TD
    subgraph Templates["Prompt Templates"]
        Gen["/generate-web-diagram<br/>prompts/generate-web-diagram.md"]
        Diff["/diff-review<br/>prompts/diff-review.md"]
        Plan["/plan-review<br/>prompts/plan-review.md"]
        Recap["/project-recap<br/>prompts/project-recap.md"]
        Check["/fact-check<br/>prompts/fact-check.md"]
    end
    
    subgraph Verification["Verification Approach"]
        None["No verification checkpoint<br/>No data gathering"]
        GitVerify["Git command verification<br/>diff --stat, log, show<br/>Re-run to confirm metrics"]
        FileVerify["File cross-reference<br/>Plan vs. codebase<br/>Check all references exist"]
        TimelineVerify["Timeline verification<br/>git log re-run<br/>Confirm activity narrative"]
        FullVerify["Comprehensive re-verification<br/>Re-read all files<br/>Re-run all git commands<br/>Surgical corrections"]
    end
    
    Gen --> None
    Diff --> GitVerify
    Plan --> FileVerify
    Recap --> TimelineVerify
    Check --> FullVerify
```

**Sources**: [prompts/diff-review.md:1-69](), [prompts/plan-review.md:1-86](), [prompts/fact-check.md:1-64]()

### `/diff-review` Verification

**Data gathered**: Git diffs, file changes, line counts, new API surface, feature inventory, commit messages.

**Verification checkpoint** ([prompts/diff-review.md:27-32]()):
- Re-run `git diff --stat`, `git diff --name-status`, `git show` commands
- Verify quantitative figures: line counts, file counts, function counts
- Verify function/type names by re-reading changed files
- Verify behavior descriptions by reading full code paths
- Verify CHANGELOG and docs updates

**Fact Sheet contents**: Every metric in the 9-section output (Executive Summary KPIs, Dashboard figures, File Map indicators, Test Coverage numbers, Code Review findings).

**Sources**: [prompts/diff-review.md:16-32]()

### `/plan-review` Verification

**Data gathered**: Plan document, current codebase files, dependency mappings, blast radius analysis.

**Verification checkpoint** ([prompts/plan-review.md:33-38]()):
- Verify every file/function/type the plan references actually exists
- Verify the plan's description of current behavior matches actual code
- Verify quantitative estimates (file counts, line estimates, test counts)
- Cross-reference plan scope against actual dependencies

**Fact Sheet contents**: Every claim about current state vs. planned state, impact metrics, risk assessments, dependency relationships.

**Sources**: [prompts/plan-review.md:12-38]()

### `/project-recap` Verification

**Data gathered**: Recent git commits, progress documents, TODO comments, conversation context.

**Verification checkpoint**: Re-run `git log` commands to confirm timeline and activity narrative. Verify decision rationale recovery by checking progress files and conversation history.

**Fact Sheet contents**: Timeline entries, commit counts, decision logs with confidence levels (High/Medium/Low).

**Sources**: Referenced in [SKILL.md:3]() prompt description

### `/fact-check` Verification

**Data gathered**: Existing document content (HTML review, markdown plan, or any text document).

**Verification strategy**: Most comprehensive. Re-verifies every claim in the document by re-running git commands and re-reading files. Makes surgical corrections in place.

**Phases** ([prompts/fact-check.md:17-56]()):
1. Extract every verifiable claim from the document
2. Verify each claim against source (git history, code files)
3. Classify as Confirmed / Corrected / Unverifiable
4. Correct inaccuracies in place (surgical text replacement)
5. Add verification summary banner or section

**Output**: The original document with corrections applied and a verification summary appended.

**Sources**: [prompts/fact-check.md:1-64]()

---

## Verification and Generation Independence

The verification checkpoint and HTML generation are **strictly separated**:

1. **Verification produces a Fact Sheet** (structured data, not HTML)
2. **HTML generation reads the Fact Sheet** (cannot gather new data)
3. **No feedback loop**: If HTML generation needs information not in the Fact Sheet, it must mark it as "uncertain" rather than inferring or hallucinating

This separation ensures that the HTML generation phase is **deterministic**—given the same Fact Sheet, it produces the same output. All non-determinism (git command variability, file system changes) is isolated in the verification phase.

**Diagram: Separation of Concerns**

```mermaid
flowchart TD
    subgraph Verification["Verification Phase - Non-deterministic"]
        GatherData["Gather data from<br/>git commands<br/>file system<br/>conversation context"]
        ExtractClaims["Extract claims"]
        VerifyClaims["Verify against source<br/>Re-run commands<br/>Re-read files"]
        FactSheetGen["Generate Fact Sheet<br/>Structured data<br/>All claims classified<br/>All sources cited"]
    end
    
    subgraph Boundary["Strict Boundary"]
        FactSheet["Fact Sheet<br/>Frozen artifact<br/>Source of truth"]
    end
    
    subgraph Generation["HTML Generation Phase - Deterministic"]
        ReadFS["Read Fact Sheet"]
        SelectTemplate["Select template"]
        ApplyStyle["Apply aesthetic"]
        WriteHTML["Write HTML"]
        NoNewData["Cannot gather new data<br/>Cannot infer<br/>Cannot hallucinate"]
    end
    
    GatherData --> ExtractClaims
    ExtractClaims --> VerifyClaims
    VerifyClaims --> FactSheetGen
    FactSheetGen --> FactSheet
    FactSheet --> ReadFS
    ReadFS --> SelectTemplate
    SelectTemplate --> ApplyStyle
    ApplyStyle --> WriteHTML
    NoNewData -.constraint.-> ReadFS
    NoNewData -.constraint.-> SelectTemplate
    NoNewData -.constraint.-> ApplyStyle
    NoNewData -.constraint.-> WriteHTML
```

**Sources**: [prompts/diff-review.md:27-34](), [prompts/plan-review.md:33-38]()

---

## Quality Assurance Without Verification

The `/generate-web-diagram` prompt template does not use the verification checkpoint (it generates from a topic without gathering data), but it still undergoes all seven quality check gates. This demonstrates that **verification** (Stage 1) and **quality assurance** (Stage 2) are independent:

- **Verification** validates data accuracy
- **Quality assurance** validates presentation quality

A diagram generated without verification can still fail quality gates for overflow issues, missing zoom controls, broken themes, or insufficient visual hierarchy.

**Sources**: [SKILL.md:19-40]()

---

## Workflow Integration

The verification and quality assurance system integrates with the four-phase workflow defined in [SKILL.md:17-131]():

1. **Think Phase** (5 seconds): Choose aesthetic, diagram type, audience
2. **Structure Phase**: Read reference templates, select rendering approach
3. **Style Phase**: Apply typography, colors, depth, animations
4. **Deliver Phase**: Generate output, run quality checks, open in browser

**Verification occurs before Structure Phase** (for data-gathering prompts).
**Quality checks occur after Style Phase** (for all prompts).

**Sources**: [SKILL.md:17-131]()

---

# Page: Verification Checkpoint

# Verification Checkpoint

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [prompts/diff-review.md](prompts/diff-review.md)
- [prompts/fact-check.md](prompts/fact-check.md)
- [prompts/plan-review.md](prompts/plan-review.md)

</details>



## Purpose and Scope

The Verification Checkpoint is a data validation stage that executes after data gathering but before HTML generation in prompts that analyze codebases (`/diff-review`, `/plan-review`). Its purpose is to prevent factual inaccuracies by extracting all verifiable claims from gathered data, checking each claim against authoritative sources (git commands, file contents), and producing a Fact Sheet that serves as the sole source of truth during HTML generation.

This page documents the checkpoint's mechanics: claim extraction, verification strategies, and classification. For the quality gates that run after HTML generation, see [Quality Check Gates](#8.2). For the `/fact-check` prompt that applies similar verification logic to existing documents, see [/fact-check](#4.5).

## When the Checkpoint Runs

The verification checkpoint is a mandatory gate in two prompt workflows:

| Prompt | Checkpoint Location | Purpose |
|--------|---------------------|---------|
| `/diff-review` | Between data gathering phase and diagram structure generation | Verify quantitative claims about diffs (line counts, file counts), function/type names, behavior descriptions |
| `/plan-review` | Between cross-reference phase and diagram structure generation | Verify plan references match actual code, current behavior descriptions are accurate |

The checkpoint does **not** run in `/generate-web-diagram` (no data gathering occurs) or `/project-recap` (timeline verification happens inline rather than as a separate checkpoint).

**Verification Checkpoint Placement in Workflow**

```mermaid
graph TB
    subgraph "diff-review and plan-review Workflows"
        GATHER["Data Gathering Phase<br/>(git commands, file reads)"]
        CHECKPOINT["Verification Checkpoint<br/>(extract, verify, classify)"]
        FACTSHEET["Fact Sheet<br/>(source of truth)"]
        GENERATE["HTML Generation<br/>(must adhere to Fact Sheet)"]
        
        GATHER --> CHECKPOINT
        CHECKPOINT --> FACTSHEET
        FACTSHEET --> GENERATE
    end
    
    subgraph "generate-web-diagram Workflow"
        TOPIC["Topic Input"]
        DIRECT["Direct HTML Generation<br/>(no verification)"]
        
        TOPIC --> DIRECT
    end
```

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

## Claim Extraction Process

The checkpoint extracts five categories of verifiable factual claims from gathered data. Subjective analysis (opinions, design judgments, readability assessments) is explicitly excluded.

**Five Claim Categories**

```mermaid
graph LR
    EXTRACT["Claim Extraction<br/>from gathered data"]
    
    QUANT["Quantitative Claims<br/>line counts, file counts,<br/>function counts, test counts,<br/>numeric metrics"]
    
    NAMING["Naming Claims<br/>function names, type names,<br/>module names, file paths"]
    
    BEHAVIORAL["Behavioral Claims<br/>what code does,<br/>how things work,<br/>before/after comparisons"]
    
    STRUCTURAL["Structural Claims<br/>architecture assertions,<br/>dependency relationships,<br/>import chains, boundaries"]
    
    TEMPORAL["Temporal Claims<br/>git history facts,<br/>commit attributions,<br/>timeline entries"]
    
    EXTRACT --> QUANT
    EXTRACT --> NAMING
    EXTRACT --> BEHAVIORAL
    EXTRACT --> STRUCTURAL
    EXTRACT --> TEMPORAL
```

### Quantitative Claims

All numeric metrics that will appear in KPI dashboards, impact dashboards, or executive summaries:

- Line counts (added, removed, changed)
- File counts (modified, created, deleted)
- Function counts, test counts, module counts
- Any other numeric statistics about the codebase

**Example from diff-review**: "42 lines added across 7 files, 3 new test files"

Sources: [prompts/diff-review.md:28](), [prompts/plan-review.md:34](), [prompts/fact-check.md:18]()

### Naming Claims

All code entity identifiers that will be referenced in the HTML output:

- Function names (e.g., `processCleanup`, `runDeferred`)
- Type names (e.g., `CleanupHandler`, `DeferredPromise`)
- Module names (e.g., `worker`, `session-manager`)
- File paths (e.g., `src/core/worker.ts`)

**Example from plan-review**: Plan references `validateConfig` function in `config.ts`, checkpoint verifies function exists at that path.

Sources: [prompts/diff-review.md:29](), [prompts/plan-review.md:35](), [prompts/fact-check.md:19]()

### Behavioral Claims

Descriptions of code functionality that will appear in architecture comparisons, flow diagrams, or change breakdowns:

- What code currently does
- How data flows through a system
- Before/after behavior changes in diffs
- How components interact

**Example from diff-review**: "Feed renderer reads events written by overlay" — checkpoint verifies by reading both files and checking event schema usage.

Sources: [prompts/diff-review.md:30](), [prompts/plan-review.md:36](), [prompts/fact-check.md:20]()

### Structural Claims

Architecture assertions that will appear in Mermaid diagrams or module maps:

- Dependency relationships (e.g., "module A imports module B")
- Call paths (e.g., "renderer invokes handler via callback")
- Module boundaries and public API surfaces
- Import chains and coupling

**Example from plan-review**: Plan claims "auth module has no dependencies on UI layer" — checkpoint verifies by grepping import statements.

Sources: [prompts/plan-review.md:36](), [prompts/fact-check.md:21]()

### Temporal Claims

Git history facts that will appear in timelines, decision logs, or re-entry context:

- When specific changes occurred
- Commit attributions (who made changes)
- Sequence of modifications
- Whether CHANGELOG or documentation was updated

**Example from diff-review**: "Session cleanup logic added in commit abc123" — checkpoint verifies via `git log` and `git show`.

Sources: [prompts/diff-review.md:30](), [prompts/fact-check.md:22]()

## Verification Process

After extraction, each claim is verified against authoritative sources. The checkpoint uses different verification strategies based on claim type.

**Verification Flow by Claim Type**

```mermaid
stateDiagram-v2
    [*] --> ExtractClaim
    
    ExtractClaim --> ClassifyType
    
    ClassifyType --> Quantitative
    ClassifyType --> Naming
    ClassifyType --> Behavioral
    ClassifyType --> Structural
    ClassifyType --> Temporal
    
    Quantitative --> RerunGitCommands: "git diff --stat,<br/>git diff --name-status,<br/>wc -l comparisons"
    Naming --> RereadFiles: "Read file at path,<br/>grep for function/type,<br/>check exports"
    Behavioral --> CompareCodePaths: "Read surrounding code,<br/>trace data flow,<br/>verify interactions"
    Structural --> GrepImports: "grep import statements,<br/>check dependency graph,<br/>validate boundaries"
    Temporal --> QueryGitLog: "git log --grep,<br/>git show <hash>,<br/>check timestamps"
    
    RerunGitCommands --> CompareOutput
    RereadFiles --> CompareOutput
    CompareCodePaths --> CompareOutput
    GrepImports --> CompareOutput
    QueryGitLog --> CompareOutput
    
    CompareOutput --> Matches: Claim matches source
    CompareOutput --> Mismatch: Claim incorrect
    CompareOutput --> CannotCheck: Source unavailable
    
    Matches --> Confirmed
    Mismatch --> Corrected
    CannotCheck --> Unverifiable
    
    Confirmed --> [*]
    Corrected --> [*]
    Unverifiable --> [*]
```

### Verification Strategies

**For diff-review prompts** ([prompts/diff-review.md:27-32]()):
- Re-run `git diff --stat <ref>` to verify file counts
- Re-run `git diff --name-status <ref>` to verify modification types
- Compare line counts: `git show <ref>:file | wc -l` vs `wc -l file`
- Re-read all changed files to verify function names and behavior descriptions
- Check `CHANGELOG.md` for entry existence

**For plan-review prompts** ([prompts/plan-review.md:33-38]()):
- Read every file the plan references to verify existence
- Grep import statements to verify dependency claims
- Read current implementation to verify behavior descriptions match
- Check for test files (`.test.*`, `.spec.*`) to verify test coverage claims
- Validate that function/type names in plan match actual codebase

**Critical requirement**: If a claim cannot be verified (file doesn't exist, git command fails, behavior requires runtime testing), it must be marked as **uncertain** rather than stated as fact.

Sources: [prompts/diff-review.md:16-25](), [prompts/plan-review.md:13-32](), [prompts/fact-check.md:26-31]()

## Classification System

After verification, every claim receives one of three classifications:

| Classification | Meaning | Action | Visual Indicator |
|----------------|---------|--------|-----------------|
| **Confirmed** | Claim matches source exactly | Include in Fact Sheet without modification | ✓ Green checkmark |
| **Corrected** | Claim was inaccurate | Note original claim, corrected value, and source of correction | ⚠️ Amber warning with correction details |
| **Unverifiable** | Claim cannot be checked against available sources | Mark as uncertain, flag for user attention | ❌ Red flag with reason (e.g., "file not found", "requires runtime test") |

### Handling Corrected Claims

When a claim is classified as **Corrected**, the Fact Sheet records:
- **Original claim**: What the gathered data stated
- **Correct value**: What the verification found
- **Source**: File path and line numbers, or git command output

**Example**: 
- Original: "Function `processCleanup` handles deferred resolution"
- Corrected: "Function is named `runCleanup`, not `processCleanup`"
- Source: `src/worker.ts:45` (verified via file read)

### Handling Unverifiable Claims

Claims become **Unverifiable** when:
- File referenced in plan doesn't exist in codebase
- Git ref is invalid or inaccessible
- Behavior requires runtime execution to validate
- External dependency that cannot be inspected

**Example**:
- Claim: "New async handler improves response time by 30%"
- Classification: Unverifiable (performance claim requires benchmarking)
- Action: Flag in Fact Sheet as "Performance claim not verified — requires runtime measurement"

Sources: [prompts/fact-check.md:33-36]()

## Fact Sheet Structure

The Fact Sheet is a structured document that serves as the single source of truth during HTML generation. The agent **must not deviate** from the Fact Sheet when writing HTML content.

**Fact Sheet Template**

```markdown
# Verification Fact Sheet

## Quantitative Claims
- [Confirmed] 42 lines added (Source: git diff --stat main)
- [Corrected] 8 files modified (was: 7, Source: git diff --name-status main)
- [Confirmed] 3 new test files (Source: git diff --name-status main, filtered for .test.)

## Naming Claims
- [Confirmed] Function `runCleanup` exists (Source: src/worker.ts:45)
- [Corrected] Function is `runCleanup`, not `processCleanup` (Source: src/worker.ts:45)
- [Confirmed] Type `CleanupHandler` defined (Source: src/types.ts:12)

## Behavioral Claims
- [Confirmed] Feed renderer reads events from overlay (Source: src/feed.ts:78 reads schema defined in src/overlay.ts:34)
- [Unverifiable] "Async handler improves response time by 30%" (Reason: requires runtime benchmarking)

## Structural Claims
- [Confirmed] auth module does not import from ui layer (Source: grep "from.*ui" src/auth/*.ts returned no results)
- [Confirmed] session-manager depends on worker (Source: src/session-manager.ts:3 imports worker)

## Temporal Claims
- [Confirmed] Session cleanup added in commit abc123 (Source: git log --grep="cleanup")
- [Confirmed] CHANGELOG.md updated (Source: CHANGELOG.md:5 contains entry for v2.1.0)
```

### Fact Sheet Usage During Generation

From [prompts/diff-review.md:32](): 
> "This fact sheet is your source of truth during HTML generation — do not deviate from it."

From [prompts/plan-review.md:38]():
> "This fact sheet is your source of truth during HTML generation — do not deviate from it."

The HTML generation phase reads the Fact Sheet and:
1. Uses only Confirmed claims for factual assertions
2. Includes Corrected claims with corrections noted
3. Flags Unverifiable claims with explanations
4. Does not infer or extrapolate beyond Fact Sheet data

This strict adherence prevents hallucination and ensures factual accuracy.

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

## Integration Points

The verification checkpoint integrates with prompt workflows at specific execution points.

**Prompt Integration Map**

```mermaid
graph TB
    subgraph "Prompts Using Verification Checkpoint"
        DIFFREVIEW["prompts/diff-review.md<br/>Lines 27-32"]
        PLANREVIEW["prompts/plan-review.md<br/>Lines 33-38"]
    end
    
    subgraph "Prompts Without Checkpoint"
        GENWEB["prompts/generate-web-diagram.md<br/>(no data gathering)"]
        PROJRECAP["prompts/project-recap.md<br/>(inline verification)"]
    end
    
    subgraph "Verification Infrastructure"
        CHECKPOINT["Verification Checkpoint<br/>(claim extraction + verification)"]
        FACTSHEET["Fact Sheet Output<br/>(source of truth)"]
    end
    
    subgraph "Related System"
        FACTCHECK["prompts/fact-check.md<br/>(post-generation verification)"]
    end
    
    DIFFREVIEW --> CHECKPOINT
    PLANREVIEW --> CHECKPOINT
    
    CHECKPOINT --> FACTSHEET
    
    GENWEB -.no verification.-> FACTSHEET
    PROJRECAP -.inline verification.-> FACTSHEET
    
    FACTSHEET -.can verify.-> FACTCHECK
```

### diff-review Integration

Location: [prompts/diff-review.md:27-32]()

After the data gathering phase completes (lines 16-25), the checkpoint runs before section 1 (Executive Summary) is generated. The checkpoint verifies:
- Output from `git diff --stat <ref>`
- Output from `git diff --name-status <ref>`
- Line counts from `git show <ref>:file | wc -l` comparisons
- Function/type names from changed files
- Behavior descriptions from code reading
- CHANGELOG.md update status

### plan-review Integration

Location: [prompts/plan-review.md:33-38]()

After the cross-reference phase completes (steps 1-4, lines 14-32), the checkpoint runs before section 1 (Plan Summary) is generated. The checkpoint verifies:
- File counts and estimated scale from blast radius mapping
- Function/type/module names referenced in plan vs. actual code
- Current behavior descriptions vs. what code actually does
- Dependency claims from import analysis
- Test coverage claims from file system checks

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38]()

## Example: Verification Checkpoint Execution

This example traces the checkpoint through a hypothetical `/diff-review` execution.

**Scenario**: User runs `/diff-review main` to review changes in working tree vs. `main` branch.

### Phase 1: Data Gathering

Data gathering phase (lines 16-25 of diff-review.md) collects:
```
git diff --stat main
 src/worker.ts       | 42 +++++++++++++++++++++++++++
 src/session.ts      | 15 +---------
 tests/worker.test.ts| 38 ++++++++++++++++++++++++
 3 files changed, 80 insertions(+), 15 deletions(-)

git diff --name-status main
M src/worker.ts
M src/session.ts
A tests/worker.test.ts
```

Agent reads `src/worker.ts` and notes function name `runCleanup` added at line 45.

### Phase 2: Claim Extraction

Checkpoint extracts claims that will appear in HTML:
- **Quantitative**: "42 lines added to worker.ts", "3 files changed", "80 insertions, 15 deletions", "1 new test file"
- **Naming**: "Function `runCleanup` added to worker.ts"
- **Behavioral**: "Worker now handles cleanup via `runCleanup` function"
- **Structural**: "Session delegates cleanup to worker"
- **Temporal**: "CHANGELOG.md updated with v2.1.0 entry"

### Phase 3: Verification

Checkpoint re-verifies each claim:

**Quantitative claims**:
- Re-run `git diff --stat main` → confirms 42 lines in worker.ts ✓
- Count files from `git diff --name-status main` → confirms 3 files ✓
- Sum insertions/deletions → confirms 80/15 ✓
- Grep for `.test.` files → confirms 1 new test file ✓

**Naming claims**:
- Read `src/worker.ts` line 45 → function is `runCleanup` ✓
- Check function declaration matches `async function runCleanup()` ✓

**Behavioral claims**:
- Read function body of `runCleanup` → confirms cleanup logic ✓
- Read `src/session.ts` → confirms delegation (line 89 calls `worker.runCleanup()`) ✓

**Structural claims**:
- Grep imports in session.ts → confirms `import { runCleanup } from './worker'` ✓

**Temporal claims**:
- Read `CHANGELOG.md` → finds entry for v2.1.0 ✓

### Phase 4: Fact Sheet Generation

```markdown
# Verification Fact Sheet

## Quantitative Claims
- [Confirmed] 42 lines added to src/worker.ts (Source: git diff --stat main)
- [Confirmed] 3 files changed (Source: git diff --name-status main)
- [Confirmed] 80 insertions, 15 deletions (Source: git diff --stat main)
- [Confirmed] 1 new test file (Source: tests/worker.test.ts created)

## Naming Claims
- [Confirmed] Function `runCleanup` added (Source: src/worker.ts:45)

## Behavioral Claims
- [Confirmed] Worker handles cleanup via `runCleanup` (Source: src/worker.ts:45-67)
- [Confirmed] Session delegates to worker (Source: src/session.ts:89)

## Structural Claims
- [Confirmed] Session imports runCleanup from worker (Source: src/session.ts:3)

## Temporal Claims
- [Confirmed] CHANGELOG.md updated (Source: CHANGELOG.md:5)
```

### Phase 5: HTML Generation

HTML generation reads Fact Sheet and uses only confirmed values:
- Executive Summary uses "42 lines added"
- KPI Dashboard displays "3 files changed, 80/15 +/-"
- Code Review section references `runCleanup` function
- Architecture diagram shows delegation from session to worker

**No deviation** from Fact Sheet values is permitted.

Sources: [prompts/diff-review.md:16-32]()

## Checkpoint Output Contract

The verification checkpoint produces a Fact Sheet that satisfies these invariants:

1. **Completeness**: Every factual claim that will appear in HTML is present in Fact Sheet
2. **Sourcing**: Every claim cites its verification source (git command output or file:line reference)
3. **Classification**: Every claim has exactly one classification (Confirmed, Corrected, or Unverifiable)
4. **No Inference**: Fact Sheet contains only verifiable facts, no extrapolation or speculation
5. **Correctness**: All Confirmed claims have been re-verified against authoritative sources

HTML generation reads the Fact Sheet and treats it as immutable. This contract ensures factual accuracy in generated diagrams.

Sources: [prompts/diff-review.md:27-32](), [prompts/plan-review.md:33-38](), [prompts/fact-check.md:1-63]()

---

# Page: Quality Check Gates

# Quality Check Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [SKILL.md](SKILL.md)

</details>



This document describes the 7-gate quality assurance system that validates every generated HTML page before delivery. Each gate tests a specific aspect of presentation quality or correctness. All gates must pass before the system delivers output to the user.

For information about the factual verification checkpoint that precedes these gates (fact sheet generation and claim classification), see [Verification Checkpoint](#8.1). For details on specific CSS patterns referenced by these gates, see [CSS Patterns Reference](#5.1).

**Sources:** [SKILL.md:217-225](), [CHANGELOG.md:23]()

---

## Quality Gate Pipeline

The quality check system implements a sequential validation pipeline. Each gate has binary pass/fail outcomes with specific remediation actions.

**Quality Gate Execution Order**

```mermaid
graph TD
    START["Generated HTML Ready"]
    
    G1["Gate 1: Squint Test"]
    G2["Gate 2: Swap Test"]
    G3["Gate 3: Both Themes Test"]
    G4["Gate 4: Content Completeness"]
    G5["Gate 5: Overflow Check"]
    G6["Gate 6: Mermaid Zoom Controls"]
    G7["Gate 7: Clean File Opening"]
    
    FIX1["Strengthen visual distinction<br/>between hierarchy levels"]
    FIX2["Push aesthetic further<br/>from template defaults"]
    FIX3["Fix broken theme<br/>in light or dark mode"]
    FIX4["Add missing information<br/>to address user request"]
    FIX5["Apply overflow protection:<br/>min-width: 0, overflow-wrap,<br/>absolute list markers"]
    FIX6["Add zoom controls:<br/>+/-/reset buttons,<br/>Ctrl+scroll, click-drag"]
    FIX7["Debug console errors,<br/>fix layout shifts"]
    
    DELIVER["Deliver to User:<br/>write to ~/.agent/diagrams/<br/>open in browser"]
    
    START --> G1
    G1 -->|Pass| G2
    G1 -->|Fail| FIX1
    FIX1 --> G1
    
    G2 -->|Pass| G3
    G2 -->|Fail| FIX2
    FIX2 --> G2
    
    G3 -->|Pass| G4
    G3 -->|Fail| FIX3
    FIX3 --> G3
    
    G4 -->|Pass| G5
    G4 -->|Fail| FIX4
    FIX4 --> G4
    
    G5 -->|Pass| G6
    G5 -->|Fail| FIX5
    FIX5 --> G5
    
    G6 -->|Pass| G7
    G6 -->|Fail| FIX6
    FIX6 --> G6
    
    G7 -->|Pass| DELIVER
    G7 -->|Fail| FIX7
    FIX7 --> G7
```

**Sources:** [SKILL.md:217-225]()

---

## Gate 1: Squint Test

**Validates:** Visual hierarchy remains perceivable when page is blurred or viewed from a distance.

### Test Procedure

Blur the generated HTML page (physically squint eyes or apply CSS blur filter) and verify that distinct visual zones remain distinguishable. Hero sections should dominate the viewport, body content should form clear blocks, and secondary details should recede visually.

### Success Criteria

| Element | Visual Weight Signal |
|---------|---------------------|
| Executive summary / hero metrics | Largest type, most padding, accent-tinted background zone |
| Primary content sections | Medium type, standard card elevation |
| Code blocks / reference sections | Smaller type, recessed depth tier |
| Collapsible details | Minimal visual weight, low-contrast borders |

### Failure Symptoms

- All sections have equal visual treatment
- Hierarchy only communicated through position, not size/weight/depth
- Cannot identify focal points when blurred
- Flat appearance with no depth variation

### Remediation Actions

Strengthen visual distinction by adjusting:
- **Font sizes:** Hero headings should be 2-3x larger than body text
- **Depth tiers:** Apply `node--hero`, default `.node`, or `node--recessed` classes (see `css-patterns.md`)
- **Padding:** Hero sections get 2-3x more vertical padding
- **Background zones:** Tint hero/focus areas with subtle accent color (3-5% opacity)

**Sources:** [SKILL.md:219](), [SKILL.md:116-118]()

---

## Gate 2: Swap Test

**Validates:** Generated output is distinguishable from template when fonts and colors are replaced with generic defaults.

### Test Procedure

Mentally replace the custom typography and color palette with a generic dark theme (system-ui font, blue accents on charcoal). If the result would be indistinguishable from the starting template, the aesthetic has not been applied.

### Success Criteria

The page must demonstrate commitment to one of the 9 aesthetic directions defined in [SKILL.md:27-36]():

| Aesthetic Direction | Distinctive Elements |
|---------------------|---------------------|
| Monochrome terminal | Green/amber on black, monospace everything |
| Editorial | Serif headlines, generous whitespace, muted palette |
| Blueprint | Grid lines, precise technical drawing feel |
| Neon dashboard | Saturated accents on deep dark, glowing edges |
| Paper/ink | Warm cream background, sketchy borders |
| Hand-drawn/sketch | Mermaid `handDrawn` mode, wiggly lines |
| IDE-inspired | Specific color scheme (Dracula, Nord, Catppuccin, etc.) |
| Data-dense | Small type, tight spacing, maximum information |
| Gradient mesh | Bold gradients, glassmorphism |

### Failure Symptoms

- Fonts are Inter, Roboto, Arial, or system-ui
- Colors are generic blue/purple accents on dark gray
- No distinctive visual personality
- Could be any template with minor tweaks

### Remediation Actions

Push the aesthetic further by:
- **Replacing default fonts:** Choose distinctive Google Fonts pairing
- **Establishing color identity:** Define 3-5 accent colors from the chosen aesthetic
- **Adding atmosphere:** Subtle gradients, faint grid patterns, or radial glows in background
- **Applying signature elements:** Grid lines (blueprint), glow effects (neon), hand-drawn borders (paper/ink)

**Sources:** [SKILL.md:220-221](), [SKILL.md:38](), [SKILL.md:98-109]()

---

## Gate 3: Both Themes Test

**Validates:** Both light and dark color schemes render intentionally, with no broken states.

### Test Procedure

Toggle system color scheme preference between light and dark modes. Verify that both states:
- Display legible text contrast
- Show appropriate surface depth variations
- Maintain visual hierarchy
- Have no invisible text or jarring color inversions

### Technical Implementation

The system uses CSS custom properties with `@media (prefers-color-scheme)` to define both palettes:

```css
/* Light-first approach (editorial, paper/ink, blueprint) */
:root {
  --bg: #fafafa;
  --text: #1a1a1a;
  /* ...light values */
}
@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0a0a0a;
    --text: #e0e0e0;
    /* ...dark values */
  }
}
```

### Success Criteria

| Aspect | Light Mode | Dark Mode |
|--------|-----------|-----------|
| Background | High lightness (90-98%) | Low lightness (4-8%) |
| Text contrast | WCAG AA minimum (4.5:1) | WCAG AA minimum (4.5:1) |
| Surface depth | Darker than background | Lighter than background |
| Borders | `rgba(0,0,0,0.08)` | `rgba(255,255,255,0.08)` |

### Failure Symptoms

- Text becomes invisible in one mode
- Borders disappear or become too prominent
- Depth hierarchy inverts incorrectly
- Colors that work in one mode clash in the other

### Remediation Actions

Fix broken theme by:
- **Checking all color variables:** Ensure both palettes are fully defined
- **Testing contrast ratios:** Use browser DevTools to verify WCAG compliance
- **Verifying depth logic:** Light mode uses darker for depth, dark mode uses lighter
- **Adjusting border opacity:** Low-opacity rgba values work in both modes

**Sources:** [SKILL.md:222](), [SKILL.md:100-109]()

---

## Gate 4: Content Completeness

**Validates:** The generated page addresses the user's request and conveys the intended information.

### Test Procedure

Review the page against the original user request or prompt template requirements. Verify that:
- All requested sections are present
- Data visualizations show relevant information
- Explanatory text provides necessary context
- No critical information is omitted

### Prompt-Specific Requirements

| Prompt Template | Required Sections |
|----------------|-------------------|
| `/diff-review` | 9 sections: Executive Summary, KPI Dashboard, Architecture Compare, Code Review, Decision Log, plus 4 more |
| `/plan-review` | 9 sections: Plan Summary, Impact Dashboard, Current/Planned Arch, Risk Assessment, plus 5 more |
| `/project-recap` | 8 sections: Project Identity, Architecture Snapshot, Decision Log, Cognitive Debt, plus 4 more |
| `/generate-web-diagram` | Single diagram addressing the topic |
| `/fact-check` | Original doc with surgical corrections + verification summary |

### Failure Symptoms

- Missing sections from prompt template requirements
- Diagrams show structure but lack explanatory context
- User question answered only partially
- Technical details omitted in favor of aesthetics

### Remediation Actions

Add missing information by:
- **Reviewing prompt template:** Check section requirements in `/prompts/*.md`
- **Reading reference materials:** Consult `SKILL.md` workflow for content expectations
- **Expanding sparse sections:** Add descriptions, code references, or context
- **Verifying against fact sheet:** Ensure all verified claims are represented (for prompts that use verification checkpoint)

**Sources:** [SKILL.md:223]()

---

## Gate 5: Overflow Check

**Validates:** No content clips, escapes containers, or causes horizontal scrolling at any viewport width.

### Test Procedure

Resize browser window to different widths (1920px, 1024px, 768px, 375px). Verify that:
- Grid and flex children shrink properly
- Long text wraps without overflow
- List markers remain visible
- Side-by-side panels stack or scroll appropriately

### Common Overflow Patterns and Fixes

**Pattern: Grid/Flex Children Escape Container**

```css
/* Problem: implicit minimum size prevents shrinking */
.grid-container {
  display: grid;
  grid-template-columns: 1fr 1fr;
}

/* Solution: explicit min-width override */
.grid-container > * {
  min-width: 0;
}
```

**Pattern: Long Text Doesn't Wrap**

```css
/* Problem: unbreakable strings overflow */
.panel {
  /* No overflow-wrap specified */
}

/* Solution: force wrapping */
.panel {
  overflow-wrap: break-word;
  word-break: break-word;
}
```

**Pattern: List Markers Disappear**

```css
/* Problem: display: flex creates anonymous flex items */
li {
  display: flex; /* DON'T */
}

/* Solution: absolute positioning for markers */
li {
  position: relative;
  padding-left: 1.5em;
  list-style: none;
}
li::before {
  content: "▸";
  position: absolute;
  left: 0;
}
```

### Success Criteria

| Viewport Width | Expected Behavior |
|---------------|-------------------|
| 1920px+ | All content visible, optimal layout |
| 1024px | Sidebars may stack, no horizontal scroll |
| 768px | Navigation transforms (see `responsive-nav.md`) |
| 375px | Single column, all text wraps, no clipping |

### Failure Symptoms

- Horizontal scrollbar appears on body
- Grid cells overflow their bounds
- Text with inline `<code>` elements escapes container
- List items with many badges extend beyond parent

### Remediation Actions

Apply overflow protection patterns from `css-patterns.md`:
- **Grid children:** Add `min-width: 0` to all grid items
- **Flex children:** Add `min-width: 0` to all flex items
- **Text containers:** Add `overflow-wrap: break-word`
- **List items:** Never use `display: flex` on `<li>` — use absolute positioning for markers
- **Wide content:** Wrap in container with `overflow-x: auto`

**Sources:** [SKILL.md:224](), [SKILL.md:223]()

---

## Gate 6: Mermaid Zoom Controls

**Validates:** Every Mermaid diagram container includes interactive zoom controls for navigating complex visualizations.

### Test Procedure

Locate all `.mermaid-wrap` containers in the generated page. For each container, verify presence of:
- **Zoom buttons:** `+`, `−`, and reset buttons
- **Scroll zoom:** Ctrl/Cmd + scroll wheel support
- **Pan controls:** Click-and-drag to pan when zoomed
- **Cursor feedback:** `grab` cursor when zoomed in, `grabbing` while dragging

### Required Implementation

Every Mermaid diagram must be wrapped in a container with zoom controls:

```html
<div class="mermaid-wrap" id="unique-id">
  <div class="zoom-controls">
    <button onclick="zoomIn('unique-id')">+</button>
    <button onclick="zoomOut('unique-id')">−</button>
    <button onclick="resetZoom('unique-id')">Reset</button>
  </div>
  <div class="mermaid-container">
    <pre class="mermaid">
      <!-- Mermaid diagram syntax -->
    </pre>
  </div>
</div>
```

### Success Criteria

| Feature | Expected Behavior |
|---------|------------------|
| + button | Increases zoom by 10-20%, centers viewport |
| − button | Decreases zoom by 10-20%, centers viewport |
| Reset button | Returns to 100% zoom, centers diagram |
| Ctrl+scroll | Zooms in/out from cursor position |
| Click-drag | Pans viewport when zoomed in |
| Cursor | Changes to `grab` when zoom > 100% |

### Why This Gate Exists

Mermaid diagrams render at sizes optimized for the layout engine, which often produces very small node text for complex graphs. Without zoom controls, users cannot read fine details. This is especially critical for:
- ELK-layout graphs with 10+ nodes
- Sequence diagrams with many lifelines
- ER diagrams with 5+ entities
- State machines with nested states

### Failure Symptoms

- `.mermaid-wrap` exists but no `.zoom-controls` child
- Zoom buttons exist but JavaScript functions undefined
- Ctrl+scroll has no effect on Mermaid container
- Cursor remains default pointer when zoomed in
- Diagram too small to read without native browser zoom

### Remediation Actions

Add complete zoom control implementation:
- **Define zoom state:** Track current scale and pan offset in JavaScript
- **Implement button handlers:** `zoomIn()`, `zoomOut()`, `resetZoom()` functions
- **Attach scroll listener:** `addEventListener('wheel')` with `event.preventDefault()`
- **Implement drag handlers:** `mousedown`, `mousemove`, `mouseup` for panning
- **Style cursor:** `cursor: grab` when zoomed, `cursor: grabbing` while dragging

Reference pattern: [templates/mermaid-flowchart.html]() (contains complete implementation)

**Sources:** [SKILL.md:225](), [SKILL.md:69](), [CHANGELOG.md:19]()

---

## Gate 7: Clean File Opening

**Validates:** The HTML file opens in a browser without errors, broken resources, or visual glitches.

### Test Procedure

Execute the delivery phase (write file, open browser) and verify:
- Page loads without console errors
- All fonts load successfully
- No layout shifts during page load
- Animations execute smoothly (if not `prefers-reduced-motion`)
- Mermaid diagrams render correctly
- Chart.js canvases display (if present)

### Console Error Checklist

| Error Type | Common Cause | Fix |
|-----------|--------------|-----|
| Font load failure | Incorrect Google Fonts URL | Verify `<link>` syntax |
| Mermaid parse error | Invalid diagram syntax | Check for special characters in labels |
| ReferenceError | Undefined function | Verify all JS functions are defined before use |
| CORS error | Incorrect CDN URL | Use HTTPS CDN URLs from `libraries.md` |
| Layout shift | Missing width/height | Add `aspect-ratio` or explicit dimensions |

### Mermaid-Specific Validation

Mermaid diagrams have silent failure modes that only appear at render time:

```mermaid
graph LR
    SYNTAX["Diagram Syntax"]
    
    CHECK1["Special characters quoted?"]
    CHECK2["Node IDs valid?"]
    CHECK3["Edge labels quoted?"]
    CHECK4["Max node count < 100?"]
    
    RENDER["Mermaid renders"]
    FAIL["Silent failure or error"]
    
    SYNTAX --> CHECK1
    CHECK1 -->|No| FAIL
    CHECK1 -->|Yes| CHECK2
    CHECK2 -->|No| FAIL
    CHECK2 -->|Yes| CHECK3
    CHECK3 -->|No| FAIL
    CHECK3 -->|Yes| CHECK4
    CHECK4 -->|No| FAIL
    CHECK4 -->|Yes| RENDER
```

### Success Criteria

| Aspect | Expected State |
|--------|---------------|
| Console | Zero errors, zero warnings |
| Fonts | All custom fonts visible (not fallback) |
| Layout | No content jumps during page load |
| Animations | Execute once on load, respect `prefers-reduced-motion` |
| Diagrams | All Mermaid/Chart.js visualizations render |

### Failure Symptoms

- Red error messages in browser console
- Fallback fonts appear instead of Google Fonts
- Page layout shifts after initial render
- Mermaid containers show raw syntax instead of diagram
- Chart.js canvases remain blank
- Animations don't execute or execute multiple times

### Remediation Actions

Debug and fix issues:
- **Console errors:** Open DevTools, identify failing resource or script
- **Font issues:** Verify Google Fonts `<link>` in `<head>`, check `font-family` fallback stack
- **Mermaid failures:** Validate diagram syntax, quote all labels, simplify node IDs
- **Animation issues:** Check anime.js CDN import, verify `@keyframes` definitions
- **Layout shifts:** Add explicit dimensions or `aspect-ratio` to images/diagrams

**Sources:** [SKILL.md:226](), [CHANGELOG.md:6-7]()

---

## Gate Execution Context

The quality check gates execute in the **Deliver phase** of the four-phase workflow (Think → Structure → Style → Deliver). The system validates all gates after HTML generation but before writing the file to `~/.agent/diagrams/` and opening in the browser.

**Gate Pipeline Integration**

```mermaid
graph TD
    THINK["Think Phase:<br/>Pick aesthetic direction"]
    STRUCTURE["Structure Phase:<br/>Select template and patterns"]
    STYLE["Style Phase:<br/>Apply theme and animations"]
    GENERATE["Generate HTML:<br/>Write complete page"]
    
    GATES["Quality Check Gates:<br/>7 sequential validations"]
    
    PASS["All gates pass"]
    FAIL["Any gate fails"]
    
    REMEDIATE["Remediate failure:<br/>Apply specific fix"]
    
    WRITE["Write file:<br/>~/.agent/diagrams/filename.html"]
    OPEN["Open browser:<br/>open/xdg-open command"]
    NOTIFY["Notify user:<br/>Display file path"]
    
    THINK --> STRUCTURE
    STRUCTURE --> STYLE
    STYLE --> GENERATE
    GENERATE --> GATES
    
    GATES --> PASS
    GATES --> FAIL
    
    PASS --> WRITE
    FAIL --> REMEDIATE
    REMEDIATE --> GATES
    
    WRITE --> OPEN
    OPEN --> NOTIFY
```

**Sources:** [SKILL.md:122-130](), [SKILL.md:17-226]()

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



## Purpose and Scope

This page introduces advanced customization, extension, and technical deep-dives for users who need to modify the visual-explainer system beyond its default behavior. Coverage includes: extension points in the codebase, when to customize templates versus reference files, and brief introductions to five specialized topics documented in child pages.

For basic usage and slash command documentation, see [Slash Commands](#4). For understanding the core workflow, see [The Four-Phase Workflow](#2.1). For template selection and routing logic, see [Template System](#6).

## Extension Points

The visual-explainer system provides four primary extension points that allow customization without modifying core workflow logic:

**Output Directory**: The default location `~/.agent/diagrams/` can be changed by modifying the path in [SKILL.md:124](). All generated HTML files are written to this directory with descriptive filenames like `modem-architecture.html` or `pipeline-flow.html`.

**Reference Files**: The three files in the `references/` directory ([SKILL.md:90-93]()) are read fresh before each generation. Changes to these files immediately affect subsequent diagram generation without requiring skill reload:
- `css-patterns.md` defines reusable CSS patterns
- `libraries.md` configures CDN imports and library initialization
- `responsive-nav.md` defines navigation component patterns

**Template Files**: The three HTML templates in `templates/` ([SKILL.md:95-98]()) serve as starting points for generation. Each template includes complete HTML structure, CSS patterns, and library initialization specific to its diagram type.

**Aesthetic Directions**: The nine aesthetic options defined in [SKILL.md:27-36]() can be extended by adding new aesthetic descriptions to the "Think" phase.

### Extension Point Architecture

```mermaid
graph TB
    subgraph Core["Core System (Fixed)"]
        WORKFLOW["SKILL.md<br/>workflow definition"]
    end
    
    subgraph Customizable["Customizable Layer"]
        DIR["Output directory<br/>~/.agent/diagrams/"]
        
        subgraph References["references/"]
            CSS["css-patterns.md"]
            LIB["libraries.md"]
            NAV["responsive-nav.md"]
        end
        
        subgraph Templates["templates/"]
            ARCH["architecture.html"]
            MERM["mermaid-flowchart.html"]
            TABLE["data-table.html"]
        end
    end
    
    subgraph Runtime["Runtime Behavior"]
        GEN["HTML Generation"]
        OUTPUT["File Write + Browser Open"]
    end
    
    WORKFLOW -->|"reads fresh<br/>each generation"| CSS
    WORKFLOW -->|"reads fresh<br/>each generation"| LIB
    WORKFLOW -->|"reads fresh<br/>each generation"| NAV
    WORKFLOW -->|"selects one"| ARCH
    WORKFLOW -->|"selects one"| MERM
    WORKFLOW -->|"selects one"| TABLE
    WORKFLOW -->|"configures"| DIR
    
    CSS --> GEN
    LIB --> GEN
    NAV --> GEN
    ARCH --> GEN
    MERM --> GEN
    TABLE --> GEN
    
    GEN --> OUTPUT
    OUTPUT -->|"writes to"| DIR
```

**Extension Point Decision Matrix**

| Modification Goal | Extension Point | Reload Required |
|------------------|----------------|-----------------|
| Change output location | Edit `SKILL.md:124` | No |
| Add new CSS pattern | Add to `references/css-patterns.md` | No |
| Change CDN URL | Edit `references/libraries.md` | No |
| Add new font pairing | Add to `references/libraries.md` | No |
| Modify template structure | Edit `templates/*.html` | No |
| Add new diagram type | Edit `SKILL.md:52-66` table | No |
| Add new aesthetic direction | Edit `SKILL.md:27-36` | No |
| Change browser command | Edit `SKILL.md:126-128` | No |

Sources: [SKILL.md:90-98](), [SKILL.md:124-128](), [README.md:105]()

## Customization Strategy

### When to Modify Reference Files vs. Templates

**Modify `references/css-patterns.md`** when adding reusable patterns that apply across multiple templates: new animation types, additional depth tiers, new badge styles, or layout patterns. This file is consulted during the "Structure" phase ([SKILL.md:47]()) before template selection.

**Modify `references/libraries.md`** when changing library versions, adding new CDN imports, or adjusting theme mappings for Mermaid/Chart.js/anime.js. Changes here affect initialization code in all templates that use those libraries.

**Modify `references/responsive-nav.md`** when adjusting navigation behavior for multi-section pages. This pattern is only used for pages with 4+ sections ([SKILL.md:49]()).

**Modify individual templates** when changing template-specific structure, color palettes, or default layout for that template type. Each template has a distinct palette ([README.md:96-98]()): terracotta/sage for `architecture.html`, teal/cyan for `mermaid-flowchart.html`, rose/cranberry for `data-table.html`.

### Customization Workflow

```mermaid
flowchart TD
    START["Identify modification need"]
    
    SCOPE{"Affects multiple<br/>templates?"}
    PATTERN{"Is it a reusable<br/>CSS pattern?"}
    LIBRARY{"Is it a library<br/>configuration?"}
    NAV{"Is it navigation<br/>behavior?"}
    
    SPECIFIC{"Which diagram<br/>type?"}
    
    CSS["Edit<br/>css-patterns.md"]
    LIB["Edit<br/>libraries.md"]
    RNAV["Edit<br/>responsive-nav.md"]
    
    ARCH["Edit<br/>architecture.html"]
    MERM["Edit<br/>mermaid-flowchart.html"]
    TBLE["Edit<br/>data-table.html"]
    
    TEST["Generate test diagram"]
    VERIFY{"Behavior<br/>correct?"}
    DONE["Customization complete"]
    
    START --> SCOPE
    SCOPE -->|"Yes"| PATTERN
    SCOPE -->|"No"| SPECIFIC
    
    PATTERN -->|"Yes"| CSS
    PATTERN -->|"No"| LIBRARY
    
    LIBRARY -->|"Yes"| LIB
    LIBRARY -->|"No"| NAV
    
    NAV -->|"Yes"| RNAV
    NAV -->|"No"| CSS
    
    SPECIFIC -->|"Text-heavy<br/>architecture"| ARCH
    SPECIFIC -->|"Connected<br/>diagrams"| MERM
    SPECIFIC -->|"Data tables"| TBLE
    
    CSS --> TEST
    LIB --> TEST
    RNAV --> TEST
    ARCH --> TEST
    MERM --> TEST
    TBLE --> TEST
    
    TEST --> VERIFY
    VERIFY -->|"No"| START
    VERIFY -->|"Yes"| DONE
```

Sources: [SKILL.md:41-49](), [README.md:95-98]()

## Advanced Topic Previews

### Customization and Extension

The `templates/` directory contains three base templates that can be modified or supplemented with new templates. Adding a new diagram type requires: (1) adding the type to the routing table at [SKILL.md:52-66](), (2) creating a template file with appropriate structure and palette, and (3) optionally adding specialized CSS patterns to `references/css-patterns.md`.

The output directory path can be customized by editing [SKILL.md:124](). The browser command can be changed at [SKILL.md:126-128]() to use a different browser or command syntax.

For detailed customization procedures, see [Customization and Extension](#9.1).

### AI Image Generation with surf-cli

The optional [surf-cli](https://github.com/nicobailon/surf-cli) integration enables AI-generated illustrations via Gemini Nano Banana Pro. The system checks availability with `which surf` ([SKILL.md:71]()) and degrades gracefully when the tool is not installed.

Image generation workflow: (1) generate to temp file with `surf gemini` command, (2) base64 encode the output, (3) embed as data URI in HTML, (4) delete temp file ([SKILL.md:73-84]()). Images are embedded as `data:image/png;base64,...` to maintain self-contained HTML output.

For complete integration details, see [AI Image Generation with surf-cli](#9.2).

### Mermaid Deep Theming

Mermaid requires `theme: 'base'` for full `themeVariables` customization ([SKILL.md:67]()). Theme configuration is static at initialization—the `isDark` boolean is read once at page load. CSS custom properties provide reactive theme switching for page elements, but Mermaid SVG internals require page reload to update.

The ELK layout algorithm requires separate CDN import of `@mermaid-js/layout-elk` and must be registered before initialization. The `handDrawn` mode provides sketch aesthetic with wiggly lines.

For theming configuration and limitations, see [Mermaid Deep Theming](#9.3).

### Animation Choreography

The animation system uses role-based choreography: `fadeUp` for cards, `fadeScale` for KPIs/badges, `drawIn` for SVG connectors, `countUp` for hero numbers ([SKILL.md:120]()). Stagger timing is controlled via `--i` CSS custom property on each element.

All animations respect `prefers-reduced-motion` media query. The anime.js library (loaded via CDN from `references/libraries.md`) handles orchestrated multi-element sequences.

For animation patterns and timing configuration, see [Animation Choreography](#9.4).

### Overflow Protection Techniques

Grid and flex layouts require explicit overflow protection. Every grid/flex child needs `min-width: 0` to allow shrinking below content size ([SKILL.md:223]()). Side-by-side panels require `overflow-wrap: break-word` for long words.

List items must not use `display: flex` for marker positioning—this creates anonymous flex items that cannot shrink. Use `position: absolute` for markers instead ([SKILL.md:223]()).

For complete overflow protection patterns, see [Overflow Protection Techniques](#9.5).

Sources: [SKILL.md:67-91](), [SKILL.md:120-121](), [SKILL.md:223-224]()

## File and Function Reference

The following table maps advanced topics to specific file locations and code constructs for quick reference:

| Topic | Primary File | Key Sections | Related Files |
|-------|-------------|--------------|---------------|
| Extension points | `SKILL.md` | Lines 90-98, 124-128 | All `references/*.md`, all `templates/*.html` |
| CSS patterns | `references/css-patterns.md` | Entire file | `templates/architecture.html`, `templates/mermaid-flowchart.html`, `templates/data-table.html` |
| Library configuration | `references/libraries.md` | Mermaid section, Chart.js section, anime.js section | All `templates/*.html` |
| Navigation pattern | `references/responsive-nav.md` | Entire file | Templates using 4+ sections |
| surf-cli integration | `SKILL.md` | Lines 71-91 | None (external tool) |
| Mermaid theming | `SKILL.md`, `references/libraries.md` | SKILL.md:67, libraries.md Mermaid section | `templates/mermaid-flowchart.html` |
| Animations | `SKILL.md`, `references/css-patterns.md` | SKILL.md:120-121, css-patterns.md animations section | All templates |
| Overflow protection | `SKILL.md`, `references/css-patterns.md` | SKILL.md:223-224, css-patterns.md overflow section | All templates |

Sources: [SKILL.md](), [README.md:87-101]()

---

# Page: Customization and Extension

# Customization and Extension

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)

</details>



This page documents how to customize the visual-explainer skill's behavior and extend it with new diagram types, CSS patterns, and templates. The system is designed for direct file editing—no build step required. The agent reads reference files and templates fresh on each generation.

For configuring external dependencies like Mermaid.js and Chart.js, see [External Libraries Configuration](#5.2). For understanding the core workflow that determines when customizations are applied, see [The Four-Phase Workflow](#2.1).

---

## Customization Architecture

The system provides four primary extension points, all accessible through direct file editing in the cloned repository directory:

**Diagram: Customization Flow**

```mermaid
graph TD
    USER["User Request"]
    
    subgraph SKILL["SKILL.md Workflow"]
        WF["Think → Structure → Style → Deliver"]
        DT["Diagram Type Table"]
        OD["Output Directory Path"]
        BC["Browser Command"]
    end
    
    subgraph REF["references/ Directory"]
        CSS["css-patterns.md"]
        LIB["libraries.md"]
        NAV["responsive-nav.md"]
    end
    
    subgraph TEMP["templates/ Directory"]
        ARCH["architecture.html"]
        MERM["mermaid-flowchart.html"]
        TABLE["data-table.html"]
        CUSTOM["custom-template.html"]
    end
    
    subgraph OUT["~/.agent/diagrams/"]
        HTML["generated.html"]
    end
    
    USER --> WF
    WF --> DT
    DT -->|"Routes to"| REF
    DT -->|"Selects"| TEMP
    
    CSS -->|"Patterns applied"| HTML
    LIB -->|"CDN imports"| HTML
    NAV -->|"TOC structure"| HTML
    
    ARCH -->|"Template structure"| HTML
    MERM -->|"Template structure"| HTML
    TABLE -->|"Template structure"| HTML
    CUSTOM -->|"Template structure"| HTML
    
    OD -->|"Controls"| OUT
    BC -->|"Opens"| HTML
```

Sources: [SKILL.md:1-226](), [README.md:87-105]()

---

## Output Directory Configuration

### Default Location

The system writes all generated HTML files to `~/.agent/diagrams/` as defined in [SKILL.md:124](). This directory persists across agent sessions and is created automatically if it doesn't exist.

### Customizing the Output Path

To change the output directory, edit the **Deliver** phase section in `SKILL.md`:

| Configuration | File Location | Modification |
|---------------|---------------|--------------|
| Output directory | [SKILL.md:124]() | Replace `~/.agent/diagrams/` with desired path |
| Browser command (macOS) | [SKILL.md:126]() | Replace `open` command or path |
| Browser command (Linux) | [SKILL.md:128]() | Replace `xdg-open` command or path |

**Example modifications:**

```markdown
<!-- Original (SKILL.md:124) -->
**Output location:** Write to `~/.agent/diagrams/`.

<!-- Custom project-specific directory -->
**Output location:** Write to `~/projects/myapp/docs/diagrams/`.

<!-- Custom browser command with specific browser -->
- macOS: `open -a "Google Chrome" ~/projects/myapp/docs/diagrams/filename.html`
```

The agent reads `SKILL.md` fresh on each generation, so changes take effect immediately without restart.

Sources: [SKILL.md:123-130]()

---

## Adding Custom Diagram Types

### Diagram Type Routing Table

The system determines rendering approach using a routing table in [SKILL.md:52-66](). This table maps content characteristics to one of three rendering approaches:

**Diagram: Diagram Type Decision Tree**

```mermaid
graph TD
    ANALYZE["Agent analyzes content"]
    
    ANALYZE --> Q1{"Connections matter<br/>more than card content?"}
    
    Q1 -->|"Yes"| Q2{"What connection type?"}
    Q1 -->|"No"| Q3{"Structured data<br/>or text-heavy?"}
    
    Q2 -->|"Process flow"| FLOW["Mermaid graph TD/LR"]
    Q2 -->|"Time-based"| SEQ["Mermaid sequenceDiagram"]
    Q2 -->|"Data flow"| DFLOW["Mermaid graph with edge labels"]
    Q2 -->|"Database schema"| ER["Mermaid erDiagram"]
    Q2 -->|"State transitions"| STATE["Mermaid stateDiagram-v2"]
    Q2 -->|"Hierarchy"| MIND["Mermaid mindmap"]
    
    Q3 -->|"Tabular data"| TAB["HTML table"]
    Q3 -->|"Text-heavy cards"| GRID["CSS Grid cards"]
    
    FLOW --> MERM["mermaid-flowchart.html"]
    SEQ --> MERM
    DFLOW --> MERM
    ER --> MERM
    STATE --> MERM
    MIND --> MERM
    
    TAB --> DTABLE["data-table.html"]
    GRID --> ARCHTEMP["architecture.html"]
```

Sources: [SKILL.md:50-66](), [SKILL.md:132-192]()

### Adding a New Diagram Type

To add a custom diagram type, modify the routing table in `SKILL.md`:

1. **Add row to the table** at [SKILL.md:52-66]():

```markdown
| Custom visualization | SVG + CSS transforms | Manual control over element positioning |
```

2. **Add implementation guidance** in the **Diagram Types** section [SKILL.md:132-192]():

```markdown
### Custom Visualization Type
Use inline SVG with CSS transforms for manual positioning. Create `<g>` groups for each element.
Style via CSS custom properties. Animate with `transform` transitions or anime.js orchestration.
```

3. **Create reference patterns** in `references/css-patterns.md` (if needed):

```css
/* Custom visualization container */
.custom-viz {
  aspect-ratio: 16/9;
  position: relative;
}

.custom-viz svg {
  width: 100%;
  height: 100%;
}
```

The agent will incorporate the new type into its decision-making on subsequent generations.

Sources: [SKILL.md:52-66](), [SKILL.md:132-192]()

---

## Modifying CSS Patterns

### Pattern Reference Structure

The file `references/css-patterns.md` serves as the pattern library consulted during the **Style** phase [SKILL.md:95-122](). The agent reads this file before applying styles to ensure consistency.

### Pattern Categories

| Pattern Category | Purpose | Typical Selectors |
|------------------|---------|-------------------|
| Theme setup | CSS custom properties for colors | `:root`, `@media (prefers-color-scheme)` |
| Background atmosphere | Page-level gradients and textures | `body::before`, radial gradients |
| Node cards | Component containers with depth | `.node`, `.node--hero`, `.node--recessed` |
| Depth tiers | Visual hierarchy through shadows | `.node--elevated`, `.node--flat` |
| Grid layouts | CSS Grid patterns | `.grid`, `.grid--2col`, `.grid--flow` |
| Data tables | Table styling | `thead`, `th`, `tr:nth-child(even)` |
| Connectors | SVG flow arrows | `.connector`, `.arrow-marker` |
| Animations | Role-based choreography | `@keyframes fadeUp`, `.animate-in` |
| Overflow protection | Content clipping fixes | `min-width: 0`, `overflow-wrap` |
| Zoom controls | Interactive diagram navigation | `.zoom-controls`, `.mermaid-wrap` |

### Adding Custom Patterns

Create new patterns by adding sections to `references/css-patterns.md`. The agent reads this file during [SKILL.md:47]() execution:

```markdown
## Custom Pattern: Glassmorphism Cards

Use for modern SaaS-style interfaces with translucent surfaces:

\`\`\`css
.glass-card {
  background: rgba(255, 255, 255, 0.05);
  backdrop-filter: blur(10px);
  border: 1px solid rgba(255, 255, 255, 0.1);
  border-radius: 16px;
}

@media (prefers-color-scheme: light) {
  .glass-card {
    background: rgba(0, 0, 0, 0.03);
    border-color: rgba(0, 0, 0, 0.08);
  }
}
\`\`\`

Use `.glass-card` for hero sections when the aesthetic is "gradient mesh" or "neon dashboard."
```

The agent will incorporate documented patterns into generated HTML immediately.

Sources: [SKILL.md:47](), [SKILL.md:95-122]()

### Overriding Existing Patterns

To modify behavior of existing patterns, edit the relevant section in `references/css-patterns.md`. For example, to change the depth tier shadows:

```markdown
## Depth Tiers (Modified)

\`\`\`css
.node--elevated {
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.15),
              0 2px 8px rgba(0, 0, 0, 0.1);
  /* Increased shadow for more dramatic depth */
}
\`\`\`
```

Changes apply to all subsequent generations without affecting previously generated files.

Sources: [SKILL.md:118]()

---

## Creating New Templates

### Template Anatomy

Templates are self-contained HTML files in the `templates/` directory. The agent selects a template during the **Structure** phase [SKILL.md:40-50]():

**Diagram: Template Structure and Selection**

```mermaid
graph TB
    subgraph STRUCTURE["Structure Phase (SKILL.md:40-50)"]
        READ["Agent reads reference template"]
        ARCH_CHECK{"Text-heavy architecture?"}
        MERM_CHECK{"Connected diagrams?"}
        TABLE_CHECK{"Data tables?"}
    end
    
    subgraph TEMPLATES["templates/ Directory"]
        ARCH["architecture.html<br/>Terracotta/Sage<br/>CSS Grid + Flow Arrows"]
        MERM["mermaid-flowchart.html<br/>Teal/Cyan<br/>Mermaid + ELK + Zoom"]
        TABLE["data-table.html<br/>Rose/Cranberry<br/>Tables + KPI Cards"]
    end
    
    subgraph COMPONENTS["Template Components"]
        HEAD["<head> Section:<br/>Google Fonts import<br/>CSS custom properties<br/>Theme media queries"]
        BODY["<body> Structure:<br/>Semantic HTML<br/>Role-based classes<br/>Aria attributes"]
        STYLE["<style> Block:<br/>Palette variables<br/>Layout patterns<br/>Animations"]
        SCRIPT["<script> Section:<br/>Mermaid init<br/>Chart.js config<br/>anime.js sequences"]
    end
    
    READ --> ARCH_CHECK
    ARCH_CHECK -->|"Yes"| ARCH
    ARCH_CHECK -->|"No"| MERM_CHECK
    
    MERM_CHECK -->|"Yes"| MERM
    MERM_CHECK -->|"No"| TABLE_CHECK
    
    TABLE_CHECK -->|"Yes"| TABLE
    
    ARCH --> HEAD
    MERM --> HEAD
    TABLE --> HEAD
    
    HEAD --> BODY
    BODY --> STYLE
    STYLE --> SCRIPT
```

Sources: [SKILL.md:40-50](), [SKILL.md:193-214]()

### Template File Structure

Every template follows the structure defined in [SKILL.md:193-214]():

| Section | Required Elements | Purpose |
|---------|-------------------|---------|
| `<head>` | `charset`, `viewport`, `title`, Google Fonts `<link>` | Document metadata and font loading |
| `<style>` | CSS custom properties (`:root`), theme media query, layout rules | All styling inline for self-containment |
| `<body>` | Semantic HTML (`<section>`, `<h1>`-`<h6>`, lists, tables) | Content structure |
| `<script>` | Library initialization (Mermaid, Chart.js, anime.js) | Interactive features (optional) |

### Creating a Custom Template

To add a new template:

1. **Create new file** in `templates/` directory with descriptive name:

```bash
# Example: templates/timeline-roadmap.html
```

2. **Define unique color palette** with CSS custom properties. Avoid reusing existing palettes (terracotta/sage, teal/cyan, rose/cranberry):

```html
<style>
  :root {
    /* Purple/Gold palette for timeline template */
    --bg: #1a0f2e;
    --surface: #251740;
    --border: rgba(168, 85, 247, 0.2);
    --text: #e9d5ff;
    --text-dim: #c084fc;
    --accent-a: #a855f7;
    --accent-b: #fbbf24;
    /* ... additional variables */
  }
  
  @media (prefers-color-scheme: light) {
    :root {
      --bg: #faf5ff;
      --surface: #f3e8ff;
      --border: rgba(168, 85, 247, 0.15);
      --text: #581c87;
      --text-dim: #7c3aed;
      /* ... light theme overrides */
    }
  }
</style>
```

3. **Implement layout patterns** specific to the template's purpose:

```html
<style>
  /* Timeline-specific layout */
  .timeline {
    position: relative;
    padding: 4rem 0;
  }
  
  .timeline::before {
    content: '';
    position: absolute;
    left: 50%;
    top: 0;
    bottom: 0;
    width: 2px;
    background: linear-gradient(to bottom, 
      var(--accent-a), 
      var(--accent-b));
  }
  
  .timeline-event {
    display: grid;
    grid-template-columns: 1fr 3rem 1fr;
    gap: 2rem;
    margin-bottom: 3rem;
  }
  
  /* Alternate left/right placement */
  .timeline-event:nth-child(odd) .event-content {
    grid-column: 1;
    text-align: right;
  }
  
  .timeline-event:nth-child(even) .event-content {
    grid-column: 3;
    text-align: left;
  }
</style>
```

4. **Update SKILL.md routing** to reference new template in [SKILL.md:43-45]():

```markdown
- For timeline and roadmap views: read `./templates/timeline-roadmap.html`
```

5. **Add usage guidance** in [SKILL.md:186-188]():

```markdown
### Timeline / Roadmap Views (Updated)
Use the timeline template at `./templates/timeline-roadmap.html` for temporal sequences.
Vertical layout with central gradient line. Phase markers with dates. Color progression
from past (accent-a) to future (accent-b). Content cards alternate left/right.
```

Sources: [SKILL.md:40-50](), [SKILL.md:193-214](), [README.md:96-98]()

### Template Color Palette Strategy

The three existing templates use deliberately different palettes to encourage visual variety [README.md:103-104]():

| Template | Primary Palette | Secondary Palette | Use Case |
|----------|----------------|-------------------|----------|
| `architecture.html` | Terracotta (#e17055) | Sage (#6c8b7f) | Text-heavy architecture overviews |
| `mermaid-flowchart.html` | Teal (#14b8a6) | Cyan (#06b6d4) | Connected diagrams |
| `data-table.html` | Rose (#f43f5e) | Cranberry (#be123c) | Data tables and dashboards |

New templates should select distinct palette combinations to prevent the agent from defaulting to familiar color schemes.

Sources: [README.md:96-104]()

---

## Extension Points and Integration

### File Reading Behavior

The agent reads reference files fresh on each generation [README.md:105](). This "read-fresh" architecture eliminates caching concerns:

| File Type | Read Timing | Modification Impact |
|-----------|-------------|---------------------|
| `SKILL.md` | Before each workflow execution | Immediate (workflow definition) |
| `references/*.md` | During Structure phase | Immediate (pattern application) |
| `templates/*.html` | During Structure phase | Immediate (template selection) |

No agent restart or reload is required. Edits to reference files or templates apply to the next diagram generation.

### Testing Customizations

To test modifications:

1. **Edit target file** (e.g., `references/css-patterns.md`)
2. **Trigger generation** with slash command or natural language request
3. **Inspect output** in `~/.agent/diagrams/`
4. **Iterate** by editing files and regenerating

The system's self-contained HTML output makes testing isolated and repeatable—each generated file captures a snapshot of the reference materials at generation time.

Sources: [README.md:105](), [SKILL.md:40-50]()

### Integration with Agent Prompts

Custom diagram types and patterns integrate with the agent's decision-making through natural language references in `SKILL.md`:

```markdown
**What type of diagram?** Architecture, flowchart, sequence, data flow, schema/ER, 
state machine, mind map, data table, timeline, custom-visualization-type, or dashboard.
```

Adding descriptive phrases to [SKILL.md:25]() helps the agent recognize when to apply custom types:

```markdown
**What type of diagram?** ... timeline (temporal sequences with date markers), 
custom-network-topology (infrastructure with connection weights), ...
```

The agent's language model interprets these semantic descriptions during the **Think** phase [SKILL.md:19-38]().

Sources: [SKILL.md:19-38](), [SKILL.md:25-26]()

---

## Summary: Customization File Map

**Diagram: File-Level Customization Points**

```mermaid
graph LR
    subgraph REPO["Repository Root"]
        SKILL["SKILL.md"]
    end
    
    subgraph REF["references/"]
        CSS["css-patterns.md"]
        LIB["libraries.md"]
        NAV["responsive-nav.md"]
    end
    
    subgraph TEMP["templates/"]
        T1["architecture.html"]
        T2["mermaid-flowchart.html"]
        T3["data-table.html"]
        TNEW["custom-template.html"]
    end
    
    SKILL -->|"Defines workflow"| REF
    SKILL -->|"Routes to"| TEMP
    
    CSS -->|"Style patterns"| OUT
    LIB -->|"CDN configs"| OUT
    NAV -->|"TOC structure"| OUT
    
    T1 -->|"Template structure"| OUT
    T2 -->|"Template structure"| OUT
    T3 -->|"Template structure"| OUT
    TNEW -->|"Template structure"| OUT
    
    OUT["~/.agent/diagrams/<br/>generated.html"]
    
    SKILL -.->|"Output path<br/>(line 124)"| OUT
    SKILL -.->|"Browser command<br/>(lines 126-128)"| OUT
    SKILL -.->|"Diagram routing<br/>(lines 52-66)"| REF
```

| Customization Goal | Primary File | Secondary Files | Impact Scope |
|--------------------|--------------|-----------------|--------------|
| Change output directory | `SKILL.md` line 124 | None | All generations |
| Change browser command | `SKILL.md` lines 126-128 | None | Delivery phase |
| Add diagram type | `SKILL.md` lines 52-66, 132-192 | `css-patterns.md` (if patterns needed) | Type routing |
| Add CSS pattern | `references/css-patterns.md` | None | Style phase |
| Modify library config | `references/libraries.md` | None | Script initialization |
| Add navigation variant | `references/responsive-nav.md` | None | Multi-section pages |
| Create template | `templates/custom.html` | `SKILL.md` (add routing) | Structure phase |

Sources: [SKILL.md:1-226](), [README.md:87-105]()

---

# Page: AI Image Generation with surf-cli

# AI Image Generation with surf-cli

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [prompts/generate-web-diagram.md](prompts/generate-web-diagram.md)

</details>



This document covers the optional AI image generation integration in visual-explainer. The system can generate illustrations via [surf-cli](https://github.com/nicobailon/surf-cli) and embed them as base64 data URIs in generated HTML pages. Images are used for hero banners, conceptual illustrations, and educational diagrams that complement Mermaid diagrams and CSS-based visualizations.

For information about the core diagram generation workflow without images, see [The Four-Phase Workflow](#2.1). For styling generated image containers with CSS, see [CSS Patterns Reference](#5.1).

## Purpose and Scope

The `surf-cli` integration provides AI-generated illustrations through Gemini Nano Banana Pro, enhancing HTML pages with visual elements that:
- Establish visual tone through hero banners
- Illustrate abstract concepts that Mermaid cannot express
- Provide educational or decorative context

The integration is **optional**—the system gracefully degrades when `surf-cli` is unavailable, ensuring all functionality works without images. Generated images are embedded as base64-encoded data URIs, maintaining the self-contained nature of output HTML files.

## Integration Architecture

```mermaid
graph TB
    subgraph "Deliver Phase"
        START["Start Deliver Phase"]
        CHECK["Check surf-cli Availability<br/>`which surf`"]
    end
    
    subgraph "surf-cli External Tool"
        SURF["surf gemini command"]
        GEMINI["Gemini Nano Banana Pro<br/>AI Model"]
    end
    
    subgraph "Image Processing"
        TEMP["Write to /tmp/ve-img.png"]
        BASE64["Base64 Encode<br/>macOS: base64 -i<br/>Linux: base64 -w 0"]
        EMBED["Embed in HTML<br/>data:image/png;base64"]
        CLEANUP["Delete Temp File"]
    end
    
    subgraph "HTML Generation"
        WRITE["Write Self-Contained HTML"]
        BROWSER["Open in Browser"]
    end
    
    START --> CHECK
    CHECK -->|"Available"| SURF
    CHECK -->|"Not Available"| WRITE
    
    SURF --> GEMINI
    GEMINI --> TEMP
    TEMP --> BASE64
    BASE64 --> EMBED
    EMBED --> CLEANUP
    CLEANUP --> WRITE
    
    WRITE --> BROWSER
```

**Figure 1: surf-cli Integration Flow in Deliver Phase**

The system detects `surf-cli` availability during the **Deliver phase** of the four-phase workflow (Think → Structure → Style → Deliver). Detection occurs after HTML content is prepared but before the file is written to disk.

Sources: [SKILL.md:71-93](), [README.md:50-51]()

## Availability Detection

The system checks for `surf-cli` using shell command substitution:

```bash
which surf
```

This detection occurs conditionally in the **Deliver phase**. If the command returns a path (exit code 0), `surf-cli` is available. If it returns empty or non-zero exit code, the system skips image generation entirely.

The detection pattern is referenced in the workflow at [SKILL.md:71-72]() and in the prompt template at [prompts/generate-web-diagram.md:8]().

Sources: [SKILL.md:71-72](), [prompts/generate-web-diagram.md:8]()

## Image Generation Workflow

```mermaid
stateDiagram-v2
    [*] --> DetectSurf
    
    DetectSurf --> EvaluateNeed: surf available
    DetectSurf --> SkipImages: surf not available
    
    state EvaluateNeed {
        [*] --> CheckContentType
        CheckContentType --> ConsiderImage: Hero banner candidate
        CheckContentType --> ConsiderImage: Abstract concept
        CheckContentType --> ConsiderImage: Educational diagram
        CheckContentType --> SkipImageDecision: Purely structural
        CheckContentType --> SkipImageDecision: Data-driven content
        
        ConsiderImage --> GenerateDecision
        SkipImageDecision --> SkipImages
    }
    
    state GenerateDecision {
        [*] --> CraftPrompt
        CraftPrompt --> SetAspectRatio: Prompt ready
        SetAspectRatio --> [*]
    }
    
    GenerateDecision --> InvokeSurf
    
    state InvokeSurf {
        [*] --> ExecuteCommand
        ExecuteCommand --> WriteTempFile: /tmp/ve-img.png
        WriteTempFile --> [*]
    }
    
    InvokeSurf --> EncodeBase64
    
    state EncodeBase64 {
        [*] --> DetectOS
        DetectOS --> MacOSEncode: macOS
        DetectOS --> LinuxEncode: Linux
        MacOSEncode --> StoreVariable: base64 -i
        LinuxEncode --> StoreVariable: base64 -w 0
        StoreVariable --> [*]
    }
    
    EncodeBase64 --> EmbedHTML
    
    state EmbedHTML {
        [*] --> CreateImgTag
        CreateImgTag --> DataURI: data:image/png;base64
        DataURI --> AddAltText
        AddAltText --> [*]
    }
    
    EmbedHTML --> CleanupTemp
    CleanupTemp --> WriteHTMLFile
    
    SkipImages --> WriteHTMLFile
    
    WriteHTMLFile --> [*]
```

**Figure 2: Decision Flow for Image Generation**

The workflow includes evaluation logic that determines whether an image should be generated based on content type and aesthetic value. Images are only generated when they provide genuine enhancement.

Sources: [SKILL.md:71-93]()

## Command Syntax and Options

The `surf gemini` command generates images through the following syntax:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `surf gemini` | Command prefix | Invokes Gemini model via surf-cli |
| `"prompt text"` | String argument | Descriptive prompt for image generation |
| `--generate-image` | `/tmp/ve-img.png` | Output file path (temporary location) |
| `--aspect-ratio` | `16:9` \| `1:1` | Controls image dimensions |

**Example Commands:**

```bash
# Hero banner (wide format)
surf gemini "isometric illustration of message queue with cyan nodes on dark navy" \
  --generate-image /tmp/ve-img.png \
  --aspect-ratio 16:9

# Inline illustration (square format)
surf gemini "technical diagram of authentication flow with sage accents" \
  --generate-image /tmp/ve-img.png \
  --aspect-ratio 1:1
```

The temporary file path `/tmp/ve-img.png` is used consistently, as the file is deleted after base64 encoding. This pattern is documented at [SKILL.md:74-76]().

Sources: [SKILL.md:74-76](), [SKILL.md:92]()

## Base64 Embedding Process

```mermaid
graph LR
    subgraph "Platform Detection"
        OS{"Detect OS"}
    end
    
    subgraph "Encoding Commands"
        MAC["macOS:<br/>base64 -i /tmp/ve-img.png"]
        LINUX["Linux:<br/>base64 -w 0 /tmp/ve-img.png"]
    end
    
    subgraph "Shell Variable"
        VAR["IMG=$encoded_data"]
    end
    
    subgraph "HTML Embedding"
        TAG["img src=data:image/png;base64,IMG"]
        ALT["Add alt attribute"]
    end
    
    subgraph "Cleanup"
        RM["rm /tmp/ve-img.png"]
    end
    
    OS -->|"macOS"| MAC
    OS -->|"Linux"| LINUX
    
    MAC --> VAR
    LINUX --> VAR
    
    VAR --> TAG
    TAG --> ALT
    ALT --> RM
```

**Figure 3: Base64 Encoding and Embedding Pipeline**

The encoding process differs by platform due to base64 command variations:

**macOS:**
```bash
IMG=$(base64 -i /tmp/ve-img.png)
```

**Linux:**
```bash
IMG=$(base64 -w 0 /tmp/ve-img.png)
```

The `-w 0` flag on Linux prevents line wrapping, producing a single continuous string. The macOS `-i` flag specifies input file. Both commands produce the same output format for embedding.

**HTML Embedding:**
```html
<img src="data:image/png;base64,${IMG}" alt="descriptive alt text">
```

The data URI format (`data:image/png;base64,`) followed by the base64 string creates a self-contained image that requires no external resources. This maintains the single-file output principle.

After embedding, the temporary file is removed:
```bash
rm /tmp/ve-img.png
```

Sources: [SKILL.md:77-83]()

## Usage Guidelines

The system follows specific criteria for when to generate images versus when to skip them:

### When to Use Images

| Use Case | Rationale | Aspect Ratio |
|----------|-----------|--------------|
| Hero banners | Establishes page visual tone | `16:9` |
| Abstract system concepts | Illustrates mental models beyond Mermaid's capability | `1:1` or `16:9` |
| Physical infrastructure | Depicts hardware, networks, data centers | `16:9` |
| User journey visualizations | Shows human-centric flows | `16:9` |
| Educational diagrams | Benefits from artistic or photorealistic rendering | `1:1` |
| Decorative accents | Reinforces aesthetic direction | `1:1` |

### When to Skip Images

| Skip Case | Rationale |
|-----------|-----------|
| Structural diagrams | Mermaid handles flowcharts, sequences, ER diagrams better |
| Data-heavy pages | Images distract from tabular information |
| Generic decoration | Images without semantic meaning add no value |
| CSS-capable patterns | Timelines, grids, simple layouts don't need AI rendering |

The system must **degrade gracefully**—pages should function fully without images if `surf-cli` is unavailable. This requirement is documented at [SKILL.md:90]().

Sources: [SKILL.md:88-90]()

## Prompt Crafting

Effective prompts for image generation follow these patterns:

### Prompt Structure

```
[Style descriptor] + [Subject matter] + [Color palette references] + [Background context]
```

**Examples:**

```
"isometric illustration of a message queue with cyan nodes on dark navy background"

"technical blueprint drawing of microservices architecture with terracotta accents on cream paper"

"3D render of data pipeline with rose and cranberry gradient on deep charcoal"

"watercolor sketch of state machine transitions with sage green nodes on white"
```

### Style Descriptors

The prompt should specify rendering style:
- `isometric illustration`
- `technical illustration`
- `3D render`
- `watercolor`
- `flat vector`
- `technical blueprint drawing`
- `photorealistic`

### Color Palette Integration

Prompts should reference CSS custom properties from the page's chosen aesthetic. For example, if the page uses terracotta/sage palette (architecture.html template), mention "terracotta accents on sage background" in the prompt.

The guidance at [SKILL.md:92]() states: "Match the image to the page's palette and aesthetic direction" and "mention dominant colors from your CSS variables."

### Specificity Over Generality

```
# Good (specific)
"isometric illustration of message queue with cyan nodes on dark navy"

# Bad (generic)
"a diagram of a queue"
```

Specific prompts produce images that integrate cohesively with the page's visual design.

Sources: [SKILL.md:92-93]()

## Aspect Ratio Control

The `--aspect-ratio` flag controls image dimensions:

| Ratio | Use Case | Typical Placement |
|-------|----------|-------------------|
| `16:9` | Hero banners, wide illustrations | Top of page, section headers |
| `1:1` | Inline diagrams, icons, square compositions | Within sections, sidebar |

**Command Examples:**

```bash
# Hero banner at page top
surf gemini "wide technical illustration" \
  --generate-image /tmp/ve-img.png \
  --aspect-ratio 16:9

# Inline conceptual diagram
surf gemini "square icon illustration" \
  --generate-image /tmp/ve-img.png \
  --aspect-ratio 1:1
```

The aspect ratio should match the intended container layout. For image container styling patterns (hero banners, inline illustrations, captions), see the reference at [SKILL.md:86]() which points to `css-patterns.md`.

Sources: [SKILL.md:92]()

## Graceful Degradation

The system implements graceful degradation through conditional execution:

```mermaid
graph TD
    PHASE["Deliver Phase"]
    CHECK["Check: which surf"]
    
    AVAILABLE{"Exit Code"}
    GENERATE["Generate Image"]
    SKIP["Skip Image Generation"]
    
    WRITE["Write HTML with Images"]
    WRITE_NO["Write HTML without Images"]
    
    OPEN["Open in Browser"]
    
    PHASE --> CHECK
    CHECK --> AVAILABLE
    
    AVAILABLE -->|"0 (found)"| GENERATE
    AVAILABLE -->|"Non-zero (not found)"| SKIP
    
    GENERATE --> WRITE
    SKIP --> WRITE_NO
    
    WRITE --> OPEN
    WRITE_NO --> OPEN
```

**Figure 4: Graceful Degradation Pattern**

If `which surf` returns non-zero exit code:
1. No error is raised
2. Image generation steps are skipped
3. HTML generation proceeds without images
4. File opens normally in browser

The page design must work without images. The requirement at [SKILL.md:90-91]() states: "Always degrade gracefully — if surf isn't available, skip images without erroring. The page should stand on its own with CSS and typography alone."

This ensures the skill remains functional across all environments regardless of `surf-cli` installation status.

Sources: [SKILL.md:90-91](), [README.md:50-51]()

## Workflow Integration Point

Image generation occurs in the **Deliver phase**, which is the fourth and final phase of the workflow (Think → Structure → Style → Deliver). The Deliver phase handles:

1. Check `surf-cli` availability
2. Conditionally generate images
3. Base64 encode and embed
4. Write HTML to `~/.agent/diagrams/`
5. Open in browser
6. Notify user of file path

This placement ensures images are generated only after aesthetic direction (Think), template selection (Structure), and styling (Style) are complete. The image generation prompt can reference the page's chosen palette and design direction.

The Deliver phase workflow is documented at [SKILL.md:122-130]().

Sources: [SKILL.md:122-130](), [SKILL.md:71-93]()

---

**Summary:** The `surf-cli` integration provides optional AI image generation through a detection-and-degrade pattern. When available, it enhances HTML output with custom illustrations embedded as base64 data URIs. When unavailable, the system continues functioning without images. All configuration occurs through command-line flags (`--generate-image`, `--aspect-ratio`), and temporary files are cleaned up after encoding.

---

# Page: Mermaid Deep Theming

# Mermaid Deep Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [references/libraries.md](references/libraries.md)

</details>



This page provides an advanced technical guide to Mermaid.js theming within the visual-explainer system. It covers the mandatory `theme: 'base'` requirement, the complete `themeVariables` API, critical CSS override patterns, `classDef` limitations, and dark mode integration strategies.

For general light/dark mode setup using CSS custom properties, see [Theming and Dark Mode](#7). For CDN imports and basic Mermaid configuration, see [External Libraries Configuration](#5.2).

---

## Why `theme: 'base'` is Required

Mermaid ships with four built-in themes (`default`, `dark`, `forest`, `neutral`), but only `theme: 'base'` allows full customization of all `themeVariables`. The built-in themes ignore most variable overrides, making deep color palette customization impossible.

**Sources:** [references/libraries.md:35]()

```mermaid
graph LR
    subgraph "Built-in Themes"
        DEFAULT["default"]
        DARK["dark"]
        FOREST["forest"]
        NEUTRAL["neutral"]
    end
    
    subgraph "Theme Base"
        BASE["theme: 'base'"]
    end
    
    subgraph "Customization Capability"
        PARTIAL["Partial themeVariables support<br/>Most colors hardcoded"]
        FULL["Full themeVariables support<br/>All colors customizable"]
    end
    
    DEFAULT --> PARTIAL
    DARK --> PARTIAL
    FOREST --> PARTIAL
    NEUTRAL --> PARTIAL
    BASE --> FULL
    
    FULL --> OUTPUT["Custom palette in<br/>mermaid.initialize()"]
    PARTIAL -.->|"blocked"| OUTPUT
```

**Diagram: Theme Selection and Customization Capability**

The visual-explainer system always uses `theme: 'base'` in the initialization call within `<script type="module">` blocks. This unlocks the full `themeVariables` API, which maps to specific node/edge/surface colors in rendered SVG.

**Sources:** [references/libraries.md:35-44]()

---

## ThemeVariables Configuration API

The `themeVariables` object in `mermaid.initialize()` controls every color in the rendered diagram. The system uses a three-tier node palette (`primary`, `secondary`, `tertiary`) to support visual variety across nodes.

### Core Variables

| Variable | Controls | Example Usage |
|----------|----------|---------------|
| `primaryColor` | Background fill for default nodes | Container, service, component nodes |
| `primaryBorderColor` | Border color for default nodes | Stroke around primary nodes |
| `primaryTextColor` | Text color inside default nodes | Labels, titles in nodes |
| `secondaryColor` | Background fill for secondary nodes | Database, external system nodes |
| `secondaryBorderColor` | Border color for secondary nodes | Stroke around secondary nodes |
| `secondaryTextColor` | Text color inside secondary nodes | Labels in secondary nodes |
| `tertiaryColor` | Background fill for tertiary nodes | Warning, attention, special nodes |
| `tertiaryBorderColor` | Border color for tertiary nodes | Stroke around tertiary nodes |
| `tertiaryTextColor` | Text color inside tertiary nodes | Labels in tertiary nodes |
| `lineColor` | Edge/arrow stroke color | All connections between nodes |
| `fontSize` | Base font size for labels | Node labels, edge labels |
| `fontFamily` | Base font family for labels | Typically `var(--font-body)` |
| `noteBkgColor` | Background for note boxes | Documentation boxes in diagrams |
| `noteTextColor` | Text color in note boxes | Labels inside notes |
| `noteBorderColor` | Border color for note boxes | Stroke around notes |

**Sources:** [references/libraries.md:46-67]()

### Dark Mode Ternary Pattern

Because Mermaid initializes once at page load and cannot reactively switch themes, the system uses JavaScript ternaries inside `themeVariables` to select colors based on the `isDark` boolean:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
mermaid.initialize({
  startOnLoad: true,
  theme: 'base',
  themeVariables: {
    primaryColor: isDark ? '#2d1b69' : '#ede9fe',
    primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
    // ... 12 more color pairs
  }
});
```

This pattern appears in all three HTML templates: [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html](). The `isDark` boolean is read once during initialization and frozen into the Mermaid SVG internals.

**Sources:** [references/libraries.md:41-68](), [references/libraries.md:326-333]()

---

## CSS Override System: The Critical Bridge

The `themeVariables` configuration has a fundamental limitation: **any `classDef` that sets `color:` hardcodes a single text color value that breaks in the opposite color scheme**. The solution is a two-part strategy:

1. **Never set `color:` in any `classDef` definition**
2. **Always include CSS overrides that force labels to use CSS custom properties**

```mermaid
graph TD
    subgraph "Initialization (Static)"
        INIT["mermaid.initialize()<br/>themeVariables set once"]
        ISDR["isDark boolean<br/>read at page load"]
        INIT --> ISDR
    end
    
    subgraph "Mermaid Rendering"
        RENDER["SVG generated with<br/>hardcoded themeVariables"]
        CLASSDEF["classDef applied<br/>with static values"]
        RENDER --> CLASSDEF
    end
    
    subgraph "CSS Override Layer"
        OVERRIDE[".mermaid .nodeLabel<br/>color: var(--text) !important"]
        EDGEOV[".mermaid .edgeLabel<br/>color: var(--text-dim) !important"]
    end
    
    subgraph "Reactive Layer"
        MEDIA["@media prefers-color-scheme<br/>switches CSS variables"]
        VARS["--text, --text-dim<br/>respond to theme change"]
    end
    
    ISDR --> RENDER
    CLASSDEF --> OVERRIDE
    CLASSDEF --> EDGEOV
    OVERRIDE --> MEDIA
    EDGEOV --> MEDIA
    MEDIA --> VARS
    
    VARS --> DISPLAY["User sees correct colors<br/>in current color scheme"]
```

**Diagram: CSS Override Bridge Between Static and Reactive Theming**

### Critical CSS Overrides

These CSS rules are mandatory in every Mermaid-containing page. Without them, node labels and edge labels will hardcode colors from `themeVariables` or `classDef` and break in the opposite color scheme:

```css
/* Force node text to follow page color scheme */
.mermaid .nodeLabel { 
  color: var(--text) !important; 
}

/* Force edge labels to follow page color scheme */
.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important; 
}

/* Force edge label background rects */
.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}
```

The `!important` flag is necessary because Mermaid's inline SVG styles have higher specificity. These overrides ensure that when the user's OS switches between light and dark mode, the CSS variables update via `@media (prefers-color-scheme)` and the labels immediately reflect the new theme—even though the Mermaid SVG itself remains static.

**Sources:** [references/libraries.md:120-127]()

### Complete Override Reference

| CSS Selector | Purpose | Customization Point |
|--------------|---------|---------------------|
| `.mermaid .nodeLabel` | Node text color | Follow `var(--text)` |
| `.mermaid .edgeLabel` | Edge text color + background | Follow `var(--text-dim)` and `var(--bg)` |
| `.mermaid .edgeLabel rect` | Edge label background box | Follow `var(--bg)` |
| `.mermaid .node rect, circle, polygon` | Node shape stroke width | Visual consistency (1.5px) |
| `.mermaid .edge-pattern-solid` | Edge stroke width | Visual consistency (1.5px) |
| `.mermaid .edgeLabel` | Edge label font | Use `var(--font-mono)`, 13px |
| `.mermaid .nodeLabel` | Node label font | Use `var(--font-body)`, 16px (or 14px for 20+ nodes) |
| `.mermaid .actor` | Sequence diagram actor stroke | Visual consistency (1.5px) |
| `.mermaid .messageText` | Sequence diagram message font | Use `var(--font-mono)`, 12px |
| `.mermaid .er.entityBox` | ER diagram entity stroke | Visual consistency (1.5px) |
| `.mermaid .mindmap-node rect` | Mind map node stroke | Visual consistency (1.5px) |

**Sources:** [references/libraries.md:105-173]()

---

## ClassDef Limitations and Semi-Transparent Fill Strategy

Mermaid's `classDef` directive appears inside `<pre class="mermaid">` blocks and is parsed as static text. This creates two fundamental constraints:

1. **Cannot use CSS variables** – `fill:var(--accent)` will parse as literal text, not resolve to a color
2. **Cannot use JavaScript ternaries** – `color: isDark ? '#fff' : '#000'` is not valid inside diagram source

### The Two Rules

**Rule 1: Never set `color:` in classDef**

If you write `classDef highlight color:#1a1a2e,fill:#fef3c7`, the text color `#1a1a2e` (dark) is hardcoded into the SVG. When the user switches to dark mode, the text remains dark on a now-dark background, becoming unreadable. The CSS override (`.mermaid .nodeLabel { color: var(--text) !important; }`) fixes this by forcing all node text to use the reactive CSS variable.

**Rule 2: Use semi-transparent fills (8-digit hex with alpha channel)**

Instead of opaque fills like `fill:#fef3c7` (light yellow), use semi-transparent fills like `fill:#b5761433` (amber with 20% opacity). The alpha channel (last two hex digits) allows the fill to layer over Mermaid's base background, creating a tint that adapts to both light and dark themes.

**Sources:** [references/libraries.md:175-188]()

### Alpha Channel Reference

| Alpha | Hex Suffix | Opacity | Use Case |
|-------|------------|---------|----------|
| 8-17% | `11`-`22` | Very subtle | Background hints, disabled states |
| 20-26% | `33`-`44` | Subtle | Default node tints, muted categories |
| 33-40% | `55`-`66` | Prominent | Highlighted nodes, active states |
| 47-53% | `77`-`88` | Strong | Warnings, errors, attention nodes |

Example classDef declarations:

```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
classDef muted fill:#7c6f6411,stroke:#7c6f6444,stroke-width:1px
classDef warning fill:#dc262655,stroke:#dc2626,stroke-width:2px
classDef success fill:#05966955,stroke:#059669,stroke-width:2px
```

Note the absence of `color:` in all examples. The node text color is entirely controlled by the CSS override.

**Sources:** [references/libraries.md:180-188]()

---

## Dark Mode Integration Architecture

The Mermaid theming system integrates with the visual-explainer's overall two-tier theming architecture through a hybrid approach: static initialization for Mermaid internals, reactive CSS overrides for labels and page elements.

```mermaid
graph TD
    subgraph "Page Load"
        MATCH["window.matchMedia()<br/>prefers-color-scheme"]
        ISDRK["isDark = .matches"]
        MATCH --> ISDRK
    end
    
    subgraph "Static Configuration"
        INIT["mermaid.initialize()"]
        THEMEVARS["themeVariables:<br/>ternary color selection"]
        INIT --> THEMEVARS
        ISDRK --> THEMEVARS
    end
    
    subgraph "SVG Rendering"
        RENDER["Mermaid renders SVG<br/>with baked-in colors"]
        NODES["Node fills from themeVariables"]
        EDGES["Edge strokes from lineColor"]
        RENDER --> NODES
        RENDER --> EDGES
    end
    
    subgraph "CSS Override Layer"
        OVERSTYLE[".mermaid .nodeLabel<br/>color: var(--text)"]
        OVEREDGE[".mermaid .edgeLabel<br/>color: var(--text-dim)"]
    end
    
    subgraph "Reactive CSS Variables"
        ROOT[":root CSS properties"]
        LIGHT["@media light: --text=#1a1a2e"]
        DARK["@media dark: --text=#e6edf3"]
        ROOT --> LIGHT
        ROOT --> DARK
    end
    
    THEMEVARS --> RENDER
    NODES --> OVERSTYLE
    EDGES --> OVEREDGE
    OVERSTYLE --> ROOT
    OVEREDGE --> ROOT
    
    USER["User switches OS theme"] --> LIGHT
    USER --> DARK
    LIGHT -.->|"Page bg/text update"| DISPLAY
    DARK -.->|"Page bg/text update"| DISPLAY
    LIGHT -.->|"Label colors update"| DISPLAY
    DARK -.->|"Label colors update"| DISPLAY
    
    NODES -.->|"Node fills stay static"| DISPLAY["Final Rendered Diagram"]
    EDGES -.->|"Edge colors stay static"| DISPLAY
```

**Diagram: Hybrid Static-Reactive Theming Architecture**

### Why the Page Requires Reload for Full Theme Switch

The node background fills and edge colors are baked into the SVG during Mermaid's initialization. These cannot update without re-running `mermaid.initialize()` with new `themeVariables`. However, the labels (node text, edge text) use the CSS override system, so they update immediately when the user switches themes.

**Result:** After a theme switch, labels display correctly in the new theme, but node backgrounds and edges retain colors from the old theme. The page must reload to fully switch. This is a documented limitation of Mermaid's architecture.

**Sources:** [references/libraries.md:326-334]()

### Implementation in Templates

All three HTML templates follow this pattern in their `<script type="module">` sections:

1. Read `window.matchMedia('(prefers-color-scheme: dark)').matches`
2. Store result in `const isDark`
3. Pass ternary expressions to `themeVariables` (e.g., `isDark ? '#2d1b69' : '#ede9fe'`)
4. Include CSS overrides in `<style>` block to force label colors to use `var(--text)`

The templates are: [templates/architecture.html](), [templates/mermaid-flowchart.html](), [templates/data-table.html]().

**Sources:** [references/libraries.md:38-68](), [references/libraries.md:326-334]()

---

## Complete Configuration Example

This example demonstrates a full Mermaid initialization with deep theming, including CDN import, ELK layout registration, `theme: 'base'` requirement, complete `themeVariables`, and the CSS override pattern.

### Script Module (Initialization)

```html
<script type="module">
  import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
  import elkLayouts from 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk/dist/mermaid-layout-elk.esm.min.mjs';

  mermaid.registerLayoutLoaders(elkLayouts);

  const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
  
  mermaid.initialize({
    startOnLoad: true,
    theme: 'base',  // Required for full themeVariables support
    look: 'classic',  // or 'handDrawn' for sketch aesthetic
    layout: 'elk',  // Requires elkLayouts registration above
    themeVariables: {
      // Primary nodes (containers, services)
      primaryColor: isDark ? '#2d1b69' : '#ede9fe',
      primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
      primaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
      
      // Secondary nodes (databases, external systems)
      secondaryColor: isDark ? '#1c2333' : '#f0fdf4',
      secondaryBorderColor: isDark ? '#059669' : '#16a34a',
      secondaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
      
      // Tertiary nodes (warnings, special cases)
      tertiaryColor: isDark ? '#27201a' : '#fef3c7',
      tertiaryBorderColor: isDark ? '#d97706' : '#f59e0b',
      tertiaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
      
      // Edges and connections
      lineColor: isDark ? '#6b7280' : '#9ca3af',
      
      // Typography
      fontSize: '16px',
      fontFamily: 'var(--font-body)',
      
      // Note boxes
      noteBkgColor: isDark ? '#1c2333' : '#fefce8',
      noteTextColor: isDark ? '#e6edf3' : '#1a1a2e',
      noteBorderColor: isDark ? '#fbbf24' : '#d97706',
    }
  });
</script>
```

**Sources:** [references/libraries.md:38-90]()

### CSS Overrides (Mandatory)

```css
/* Mermaid container */
.mermaid-wrap {
  position: relative;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: 12px;
  padding: 24px;
  overflow: auto;
}

/* CRITICAL: Force labels to use CSS variables for reactive theming */
.mermaid .nodeLabel { 
  color: var(--text) !important; 
  font-family: var(--font-body) !important;
  font-size: 16px !important;
}

.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important;
  font-family: var(--font-mono) !important;
  font-size: 13px !important;
}

.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}

/* Shape consistency */
.mermaid .node rect,
.mermaid .node circle,
.mermaid .node polygon {
  stroke-width: 1.5px;
}

.mermaid .edge-pattern-solid {
  stroke-width: 1.5px;
}
```

**Sources:** [references/libraries.md:109-151]()

### Diagram with ClassDef (Semi-Transparent Fills)

```html
<pre class="mermaid">
graph TD
  A["API Gateway"] --> B["Auth Service"]
  A --> C["User Service"]
  B --> D["PostgreSQL"]
  C --> D
  
  E["Redis Cache"] -.-> B
  E -.-> C
  
  F["External API"] -.-> A
  
  classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
  classDef database fill:#05966922,stroke:#059669,stroke-width:1.5px
  classDef external fill:#7c6f6411,stroke:#7c6f6444,stroke-width:1px,stroke-dasharray: 5 5
  
  class A highlight
  class D database
  class E database
  class F external
</pre>
```

Note the absence of `color:` in all `classDef` declarations. Text color is controlled entirely by the CSS override on `.mermaid .nodeLabel`.

**Sources:** [references/libraries.md:175-188]()

---

## Integration with Overall Theming System

The Mermaid theming system integrates with the visual-explainer's CSS custom property palette. The CSS variables referenced in overrides (e.g., `var(--text)`, `var(--bg)`, `var(--surface)`) are defined in the page's `:root` block and switch automatically via `@media (prefers-color-scheme)`.

For details on the complete CSS variable palette and light/dark mode switching, see [Theming and Dark Mode](#7).

For the Mermaid CDN imports, initialization patterns, and diagram type examples, see [External Libraries Configuration](#5.2).

**Sources:** [references/libraries.md:105-173](), [CHANGELOG.md:18]()

---

# Page: Animation Choreography

# Animation Choreography

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/css-patterns.md](references/css-patterns.md)
- [references/libraries.md](references/libraries.md)

</details>



This document covers the animation system used to orchestrate element entrances and transitions in generated HTML diagrams. The system supports four role-based animation types (fadeUp, fadeScale, drawIn, countUp), stagger timing via CSS custom properties, and graceful degradation for reduced motion preferences.

For general CSS patterns including hover effects and transitions, see [CSS Patterns Reference](#5.1). For anime.js library configuration, see [External Libraries Configuration](#5.2).

---

## Purpose and Scope

The visual-explainer system uses **role-based animation choreography** to control how elements appear on page load. Each element type (cards, KPIs, connectors, numbers) receives a semantically appropriate animation rather than applying a single effect uniformly. The system provides two implementation strategies:

1. **CSS-based animations** — for simple diagrams with predictable element counts (<10 animated elements)
2. **anime.js-based animations** — for complex diagrams requiring precise timing orchestration (10+ elements)

Both approaches use the same animation vocabulary (fadeUp, fadeScale, drawIn, countUp) and stagger pattern (--i CSS variable), ensuring consistent visual language across all generated outputs.

**Sources:** [references/css-patterns.md:693-808](), [references/libraries.md:394-444]()

---

## Animation Types and Element Role Mapping

The system defines four animation types, each matched to specific element roles based on semantic meaning:

| Animation Type | Element Roles | Purpose | Implementation |
|---|---|---|---|
| `fadeUp` | Node cards, section panels, text blocks | Default entrance; subtle upward motion | CSS keyframe or anime.js translateY |
| `fadeScale` | KPI cards, badges, status indicators | Draw attention via scale change | CSS keyframe or anime.js scale |
| `drawIn` | SVG connectors, flow arrows, progress paths | Reveal directional flow | CSS stroke-dashoffset or anime.js strokeDashoffset |
| `countUp` | Hero numbers, metrics, aggregated counts | Emphasize quantitative importance | CSS @property counter or anime.js value interpolation |

**Selection Logic:** The animation type is determined by the element's role in the diagram, not by visual preference. This ensures semantic consistency — connectors always draw in, KPIs always scale, cards always fade up.

**Sources:** [references/css-patterns.md:791-796]()

---

### Animation Type Decision Tree

```mermaid
graph TD
    START["Element to animate"]
    
    START --> TYPE{Element type?}
    
    TYPE -->|Card, section, panel| CARD["Use fadeUp"]
    TYPE -->|KPI, badge, status| KPI["Use fadeScale"]
    TYPE -->|SVG path, connector| SVG["Use drawIn"]
    TYPE -->|Number, metric| NUM["Use countUp"]
    
    CARD --> CSS1["CSS keyframe: fadeUp"]
    KPI --> CSS2["CSS keyframe: fadeScale"]
    SVG --> CSS3["CSS keyframe: drawIn<br/>with --path-length"]
    NUM --> CSS4["CSS @property countUp<br/>or anime.js"]
    
    CSS1 --> STAGGER["Apply --i variable<br/>for stagger delay"]
    CSS2 --> STAGGER
    CSS3 --> STAGGER
    CSS4 --> STAGGER
    
    STAGGER --> REDUCED["Check prefers-reduced-motion"]
    REDUCED -->|Enabled| INSTANT["Set animation-duration: 0.01ms"]
    REDUCED -->|Disabled| PLAY["Play animation normally"]
```

**Sources:** [references/css-patterns.md:791-796](), [references/libraries.md:402-403]()

---

## Stagger Timing System with `--i` Variable

The stagger system uses a **CSS custom property `--i`** set inline per element to control animation delay. This approach works regardless of DOM structure, nesting, or interleaved non-animated elements (unlike `:nth-child` which breaks when siblings have different types).

### Timing Formula

```
animation-delay: calc(var(--i, 0) * 0.05s)
```

- Base delay: `0.05s` per step for fadeUp/fadeScale (50ms)
- Base delay: `0.06s` per step for countUp (60ms) 
- Base delay: `0.08s-0.15s` per step for drawIn connectors (80-150ms, depends on diagram complexity)

**Priority Rule:** Lower `--i` values appear first. Assign `--i=0` to the most important element (typically hero section or executive summary), incrementing for less critical elements.

**Sources:** [references/css-patterns.md:695-718]()

---

### Stagger Implementation Pattern

```mermaid
graph LR
    HTML["HTML with inline --i values"]
    CSS["CSS animation-delay formula"]
    RENDER["Browser calculates delays"]
    SEQUENCE["Staggered appearance"]
    
    HTML -->|"&lt;div style='--i: 0'&gt;"| CSS
    HTML -->|"&lt;div style='--i: 1'&gt;"| CSS
    HTML -->|"&lt;div style='--i: 2'&gt;"| CSS
    
    CSS -->|"calc(var(--i) * 0.05s)"| RENDER
    
    RENDER -->|"0ms delay"| SEQUENCE
    RENDER -->|"50ms delay"| SEQUENCE
    RENDER -->|"100ms delay"| SEQUENCE
```

**HTML Pattern:**
```html
<div class="node" style="--i: 0">First (no delay)</div>
<div class="connector"><!-- not animated --></div>
<div class="node" style="--i: 1">Second (50ms delay)</div>
<div class="connector"><!-- not animated --></div>
<div class="node" style="--i: 2">Third (100ms delay)</div>
```

**CSS Pattern:**
```css
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}

.node {
  animation: fadeUp 0.4s ease-out both;
  animation-delay: calc(var(--i, 0) * 0.05s);
}
```

**Key Advantage:** The `--i` variable decouples stagger order from DOM order. You can animate elements out of sequence (e.g., animate header first, then footer, then middle) by setting `--i` values accordingly.

**Sources:** [references/css-patterns.md:695-718]()

---

## CSS-Based Animations (Simple Diagrams)

For diagrams with fewer than 10 animated elements, CSS keyframes provide sufficient control without JavaScript dependency. The system defines four keyframe animations in the document's `<style>` block.

### fadeUp Keyframe Definition

Location: [references/css-patterns.md:699-702]()

```css
@keyframes fadeUp {
  from { opacity: 0; transform: translateY(12px); }
  to { opacity: 1; transform: translateY(0); }
}
```

**Applied to:** `.node`, `.section`, `.panel`, `.card`

**Parameters:**
- Duration: `0.4s`
- Easing: `ease-out`
- Fill mode: `both` (maintains initial/final states)

**Initial State Requirement:** Elements must start with `opacity: 0` to prevent flash before animation:

```css
.node { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .node { opacity: 1 !important; }
}
```

**Sources:** [references/css-patterns.md:699-710](), [references/libraries.md:438-444]()

---

### fadeScale Keyframe Definition

Location: [references/css-patterns.md:735-738]()

```css
@keyframes fadeScale {
  from { opacity: 0; transform: scale(0.92); }
  to { opacity: 1; transform: scale(1); }
}
```

**Applied to:** `.kpi-card`, `.status`, `.badge`, `.tag`

**Parameters:**
- Duration: `0.35s` (faster than fadeUp for punchier appearance)
- Easing: `ease-out`
- Stagger multiplier: `0.06s` (slower than fadeUp to sequence KPIs clearly)

**Usage Pattern:**
```css
.kpi-card {
  animation: fadeScale 0.35s ease-out both;
  animation-delay: calc(var(--i, 0) * 0.06s);
}
```

**Sources:** [references/css-patterns.md:735-743]()

---

### drawIn Keyframe Definition

Location: [references/css-patterns.md:749-752]()

```css
@keyframes drawIn {
  from { stroke-dashoffset: var(--path-length); }
  to { stroke-dashoffset: 0; }
}
```

**Applied to:** SVG `<path>` elements representing connectors, arrows, progress indicators

**Required CSS Variable:** `--path-length` must be set to the path's total length. For static paths, calculate manually or via `path.getTotalLength()` in JavaScript and set inline:

```html
<path d="M 150,100 C 150,200 350,100 350,200"
      style="--path-length: 250; --i: 3"
      stroke-dasharray="250"
      class="connector"/>
```

**CSS Setup:**
```css
.connector path {
  stroke-dasharray: var(--path-length);
  animation: drawIn 0.8s ease-in-out both;
  animation-delay: calc(var(--i, 0) * 0.1s);
}
```

**Timing Strategy:** Connectors typically animate **after** their connected nodes appear. Set `--i` values for connectors higher than adjacent node `--i` values to create "nodes first, then connections" sequence.

**Sources:** [references/css-patterns.md:749-760]()

---

### countUp Keyframe Definition (CSS-Only)

Location: [references/css-patterns.md:766-786]()

Uses CSS `@property` to animate a custom property as an integer, displaying it via `counter()`. **No JavaScript required.** Falls back to showing final value immediately in browsers without `@property` support (Safari <15.4, Firefox <110).

```css
@property --count {
  syntax: '<integer>';
  initial-value: 0;
  inherits: false;
}

@keyframes countUp {
  to { --count: var(--target); }
}
```

**Application Pattern:**
```css
.kpi-card__value--animated {
  --target: 247; /* Set inline per element */
  counter-reset: val var(--count);
  animation: countUp 1.2s ease-out forwards;
}

.kpi-card__value--animated::after {
  content: counter(val);
}
```

**HTML:**
```html
<div class="kpi-card__value--animated" style="--target: 247; --i: 1"></div>
```

**Limitation:** Only works with integers. For decimals or formatted numbers (e.g., "24.5%", "$1,234"), use anime.js implementation instead.

**Sources:** [references/css-patterns.md:766-786]()

---

## anime.js-Based Animations (Complex Diagrams)

For diagrams with 10+ animated elements or requiring precise synchronization, the system uses anime.js for programmatic choreography. The library provides finer timing control and supports advanced effects (path morphing, value interpolation with formatting).

### CDN Import and Initialization

Location: [references/libraries.md:394-444]()

```html
<script src="https://cdn.jsdelivr.net/npm/animejs@3.2.2/lib/anime.min.js"></script>

<script>
  const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  if (!prefersReduced) {
    // Animation code here
  }
</script>
```

**Critical Check:** All anime.js animations must be wrapped in `if (!prefersReduced)` to respect accessibility preferences.

**Sources:** [references/libraries.md:398-403]()

---

### anime.js Animation Patterns

#### Pattern 1: Staggered fadeUp

Location: [references/libraries.md:405-412]()

```javascript
anime({
  targets: '.node',
  opacity: [0, 1],
  translateY: [20, 0],
  delay: anime.stagger(80, { start: 200 }),
  easing: 'easeOutCubic',
  duration: 500,
});
```

**Parameters:**
- `targets` — CSS selector for animated elements
- `delay: anime.stagger(80, { start: 200 })` — 80ms between elements, starting after 200ms initial delay
- `easing` — 'easeOutCubic' for natural deceleration

**Equivalent to CSS:** `animation-delay: calc(var(--i) * 0.08s + 0.2s)`

---

#### Pattern 2: SVG Path Drawing

Location: [references/libraries.md:414-420]()

```javascript
anime({
  targets: '.connector path',
  strokeDashoffset: [anime.setDashoffset, 0],
  easing: 'easeInOutCubic',
  duration: 800,
  delay: anime.stagger(150, { start: 600 }),
});
```

**Key Function:** `anime.setDashoffset` automatically calculates path length, eliminating need for manual `--path-length` values.

**Timing:** Starts at 600ms to allow node animations to complete first.

---

#### Pattern 3: Number Count-Up with Formatting

Location: [references/libraries.md:422-432]()

```javascript
document.querySelectorAll('[data-count]').forEach(el => {
  anime({
    targets: { val: 0 },
    val: parseInt(el.dataset.count),
    round: 1,
    duration: 1200,
    delay: 400,
    easing: 'easeOutExpo',
    update: (anim) => { 
      el.textContent = anim.animations[0].currentValue; 
    }
  });
});
```

**HTML Pattern:**
```html
<div class="kpi-card__value" data-count="247">0</div>
```

**Advantage over CSS:** Supports formatted output in `update` callback:
```javascript
update: (anim) => {
  const val = Math.round(anim.animations[0].currentValue);
  el.textContent = val.toLocaleString('en-US'); // Adds commas: "1,234"
}
```

**Sources:** [references/libraries.md:422-432]()

---

## Animation Choreography Strategy

The system applies a **layered reveal pattern** that sequences animations by semantic importance rather than DOM order:

```mermaid
graph TB
    START["Page Load"]
    
    START --> PHASE1["Phase 1: Hero/Executive<br/>0-200ms"]
    PHASE1 --> PHASE2["Phase 2: Primary Cards<br/>200-600ms"]
    PHASE2 --> PHASE3["Phase 3: Connectors<br/>600-1200ms"]
    PHASE3 --> PHASE4["Phase 4: Details/Metrics<br/>1200-1800ms"]
    
    PHASE1 -.->|"--i: 0-2"| HERO["fadeUp hero sections"]
    PHASE2 -.->|"--i: 3-8"| CARDS["fadeUp node cards"]
    PHASE3 -.->|"--i: 9-15"| CONN["drawIn SVG paths"]
    PHASE4 -.->|"--i: 16-25"| KPI["fadeScale KPI cards<br/>countUp numbers"]
    
    style PHASE1 fill:#e0f2fe
    style PHASE2 fill:#dbeafe
    style PHASE3 fill:#bfdbfe
    style PHASE4 fill:#93c5fd
```

**Timing Rationale:**
- **Phase 1 (0-200ms):** Hero content establishes context immediately
- **Phase 2 (200-600ms):** Core diagram structure appears before details
- **Phase 3 (600-1200ms):** Connections reveal after nodes exist
- **Phase 4 (1200-1800ms):** Metrics/details reinforce without blocking primary understanding

**Implementation:** Assign `--i` values in HTML based on semantic priority, not DOM order:

```html
<div class="hero" style="--i: 0">Executive Summary</div>
<div class="node" style="--i: 3">Service A</div>
<div class="node" style="--i: 4">Service B</div>
<svg class="connector" style="--i: 9"><path.../></svg>
<div class="kpi-card" style="--i: 16">247 requests</div>
```

**Sources:** [references/css-patterns.md:791-796]()

---

## Accessibility: Reduced Motion Support

All animations must respect `prefers-reduced-motion: reduce` system preference. The implementation differs between CSS and anime.js approaches.

### CSS Approach

Location: [references/css-patterns.md:799-808]()

```css
@media (prefers-reduced-motion: reduce) {
  *, *::before, *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

**Behavior:** Animations complete instantly (0.01ms is effectively 0 but avoids browser quirks with `0s`). Elements still reach their final animated state, preventing layout shifts or missing content.

**Critical Override:** This rule must appear after all animation definitions to take precedence.

**Sources:** [references/css-patterns.md:799-808]()

---

### anime.js Approach

Location: [references/libraries.md:402-403]()

```javascript
const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!prefersReduced) {
  // All anime() calls here
}
```

**Behavior:** Animation code never executes if reduced motion is preferred. Elements must have their final state defined in CSS to avoid invisible/misplaced elements:

```css
.node {
  opacity: 0; /* Initial state for animation */
}

@media (prefers-reduced-motion: reduce) {
  .node { 
    opacity: 1 !important; /* Final state when animations skipped */
  }
}
```

**Fallback Pattern:** Always provide CSS fallback styles inside `@media (prefers-reduced-motion: reduce)` that replicate the final state anime.js would produce.

**Sources:** [references/libraries.md:402-403](), [references/css-patterns.md:438-444]()

---

## Animation System Architecture

```mermaid
graph TD
    PAGE["Generated HTML Page"]
    
    PAGE --> CHECK{Element count<br/>& complexity?}
    
    CHECK -->|"<10 elements"| CSS_PATH["CSS Animation Path"]
    CHECK -->|"10+ elements"| ANIME_PATH["anime.js Path"]
    
    CSS_PATH --> KEYFRAMES["Define keyframes:<br/>fadeUp, fadeScale,<br/>drawIn, countUp"]
    KEYFRAMES --> CLASSES["Apply to classes:<br/>.node, .kpi-card,<br/>.connector path"]
    CLASSES --> STAGGER_CSS["Set --i inline<br/>per element"]
    STAGGER_CSS --> REDUCED_CSS["@media prefers-reduced-motion<br/>override durations"]
    
    ANIME_PATH --> CDN["Load anime.js CDN"]
    CDN --> MOTION_CHECK["Check prefers-reduced-motion"]
    MOTION_CHECK -->|Reduced| SKIP["Skip animations,<br/>use CSS final states"]
    MOTION_CHECK -->|Normal| ANIME_INIT["Initialize anime()<br/>with stagger()"]
    ANIME_INIT --> TARGETS["Target CSS selectors"]
    
    REDUCED_CSS --> RENDER["Browser renders<br/>with animations"]
    SKIP --> RENDER
    TARGETS --> RENDER
    
    RENDER --> TIMING["Layered reveal:<br/>Hero → Cards → Connectors → Details"]
```

**Decision Logic:**
- **Simple diagrams** (architecture overviews with <10 cards): Use CSS keyframes for zero JavaScript dependency
- **Complex diagrams** (flowcharts with 20+ nodes): Use anime.js for precise synchronization and advanced effects
- **Mixed approach**: CSS for basic card entrances, anime.js only for complex effects (SVG path morphing, formatted number countUp)

**Sources:** [references/css-patterns.md:693-808](), [references/libraries.md:394-444]()

---

## Animation Type Reference Table

| Effect | CSS Keyframe | anime.js Equivalent | Typical Duration | Easing | Stagger Delay |
|--------|--------------|---------------------|------------------|--------|---------------|
| **fadeUp** | `@keyframes fadeUp` [references/css-patterns.md:699-702]() | `opacity: [0,1], translateY: [20,0]` | 400ms | ease-out / easeOutCubic | 50-80ms |
| **fadeScale** | `@keyframes fadeScale` [references/css-patterns.md:735-738]() | `opacity: [0,1], scale: [0.92,1]` | 350ms | ease-out / easeOutCubic | 60ms |
| **drawIn** | `@keyframes drawIn` [references/css-patterns.md:749-752]() | `strokeDashoffset: [setDashoffset,0]` | 800ms | ease-in-out / easeInOutCubic | 100-150ms |
| **countUp** | `@keyframes countUp` [references/css-patterns.md:774-775]() | `val: [0, target]` with update callback | 1200ms | ease-out / easeOutExpo | 60ms |

**Easing Selection:**
- **ease-out / easeOutCubic** — Natural deceleration for entrances (cards, KPIs)
- **ease-in-out / easeInOutCubic** — Smooth path drawing (connectors)
- **easeOutExpo** — Punchy deceleration for numbers (countUp effect)

**Sources:** [references/css-patterns.md:693-808](), [references/libraries.md:394-444]()

---

## Code Entity Mapping

### CSS Keyframe Definitions
- `@keyframes fadeUp` — [references/css-patterns.md:699-702]()
- `@keyframes fadeScale` — [references/css-patterns.md:735-738]()
- `@keyframes drawIn` — [references/css-patterns.md:749-752]()
- `@keyframes countUp` — [references/css-patterns.md:774-775]()

### CSS Classes with Animations
- `.node` — [references/css-patterns.md:94-100](), applies fadeUp
- `.kpi-card` — [references/css-patterns.md:902-908](), applies fadeScale
- `.connector path` — [references/css-patterns.md:755-759](), applies drawIn
- `.kpi-card__value--animated` — [references/css-patterns.md:777-786](), applies countUp

### CSS Custom Properties
- `--i` — Stagger index (integer, 0-based)
- `--path-length` — SVG path total length for drawIn animation
- `--target` — Final value for countUp animation
- `--count` — Animated counter value (CSS @property)

### anime.js Functions
- `anime.stagger(delay, options)` — [references/libraries.md:409](), [references/libraries.md:419]()
- `anime.setDashoffset` — [references/libraries.md:416](), calculates SVG path length
- `anime({ targets, opacity, translateY, delay, easing, duration })` — [references/libraries.md:405-412]()
- `anim.animations[0].currentValue` — [references/libraries.md:430](), retrieves current animated value

### Media Queries
- `@media (prefers-reduced-motion: reduce)` — [references/css-patterns.md:799-808](), [references/css-patterns.md:440-443]()
- `window.matchMedia('(prefers-reduced-motion: reduce)').matches` — [references/libraries.md:402]()

**Sources:** [references/css-patterns.md:693-808](), [references/libraries.md:394-444]()

---

# Page: Overflow Protection Techniques

# Overflow Protection Techniques

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)

</details>



## Purpose and Scope

This document covers CSS techniques for preventing content overflow in Grid and Flexbox layouts used throughout visual-explainer HTML diagrams. These patterns ensure that long text, inline code badges, and nested content wrap properly instead of clipping or escaping containers.

For general CSS layout patterns, see [CSS Patterns Reference](#5.1). For table-specific overflow handling, see [data-table.html Template](#6.3).

---

## The Overflow Problem

CSS Grid and Flexbox children default to `min-width: auto`, which prevents them from shrinking below their content's intrinsic width. Long unbroken strings, inline `<code>` elements, and technical identifiers can force containers wider than their parent, causing horizontal overflow.

### Problem Mechanism Diagram

```mermaid
graph TD
    GridContainer["Grid Container<br/>(fixed width)"]
    GridChild["Grid Child<br/>(min-width: auto)"]
    LongContent["Long Content<br/>(file paths, code, identifiers)"]
    
    GridContainer -->|"contains"| GridChild
    GridChild -->|"cannot shrink below"| LongContent
    LongContent -->|"forces overflow"| Overflow["Horizontal Scroll<br/>or Content Clipping"]
    
    GridChild -.->|"default behavior"| MinWidthAuto["min-width: auto<br/>(CSS default)"]
    MinWidthAuto -.->|"prevents shrinking"| GridChild
```

**Sources:** [references/css-patterns.md:161-179](), [SKILL.md:223]()

---

## Core Protection Techniques

### Technique 1: `min-width: 0` for Grid/Flex Children

Override the default `min-width: auto` to allow children to shrink below their content width. Apply globally to all Grid and Flex children.

**Pattern:**
```css
/* Global rule from css-patterns.md */
.grid > *, .flex > *,
[style*="display: grid"] > *,
[style*="display: flex"] > * {
  min-width: 0;
}
```

**Selectors target:**
- Direct children of elements with `.grid` or `.flex` classes
- Direct children of elements with inline `display: grid` or `display: flex` styles
- Covers both explicit class-based and inline-style layouts

**Sources:** [references/css-patterns.md:167-173]()

### Technique 2: `overflow-wrap: break-word` for Text Content

Allow long words and technical identifiers to break mid-word when no natural break points exist. Applied globally to the document.

**Pattern:**
```css
/* Global rule from css-patterns.md */
body {
  overflow-wrap: break-word;
}
```

**Effect:** Text wraps at character boundaries when word boundaries are insufficient. Preserves readability for file paths like `src/components/visualization/DataTableRenderer.tsx` and function names like `updateZoomStateAndToggleClassification()`.

**Sources:** [references/css-patterns.md:176-178]()

### Technique 3: Absolute Positioning for List Markers

Never use `display: flex` on `<li>` elements for custom markers. Flexbox creates anonymous flex items for text content that cannot receive `min-width: 0`, causing guaranteed overflow.

#### The Problem with Flex-Based Markers

```mermaid
graph TB
    LI["<li> with display: flex"]
    Before["::before pseudo-element<br/>(flex item)"]
    AnonBox["Anonymous Flex Item<br/>(remaining text content)"]
    
    LI -->|"flex item 1"| Before
    LI -->|"flex item 2<br/>(anonymous)"| AnonBox
    
    AnonBox -.->|"cannot apply"| MinWidth0["min-width: 0<br/>(CSS cannot target anonymous boxes)"]
    AnonBox -->|"forces overflow"| Overflow["Text with many <code> badges<br/>overflows container"]
    
    Before -->|"flex-shrink: 0"| Static["Fixed width marker"]
```

**Sources:** [references/css-patterns.md:200-228]()

#### The Solution with Absolute Positioning

**Wrong approach (causes overflow):**
```css
/* From css-patterns.md:207-216 - DO NOT USE */
li {
  display: flex;
  align-items: baseline;
  gap: 6px;
}
li::before {
  content: '›';
  flex-shrink: 0;
}
```

**Correct approach (prevents overflow):**
```css
/* From css-patterns.md:218-228 - USE THIS */
li {
  padding-left: 14px;
  position: relative;
}
li::before {
  content: '›';
  position: absolute;
  left: 0;
}
```

**Diagram: List Marker Positioning Comparison**

```mermaid
graph LR
    subgraph FlexApproach["Flex Approach (WRONG)"]
        FlexLI["<li> display: flex"]
        FlexBefore["::before flex item"]
        FlexAnon["Anonymous text flex item"]
        FlexOverflow["→ Overflow with inline <code>"]
        
        FlexLI --> FlexBefore
        FlexLI --> FlexAnon
        FlexAnon --> FlexOverflow
    end
    
    subgraph AbsoluteApproach["Absolute Positioning (CORRECT)"]
        AbsLI["<li> position: relative<br/>padding-left: 14px"]
        AbsBefore["::before position: absolute<br/>left: 0"]
        AbsText["Normal text flow"]
        AbsWrap["→ Text wraps naturally"]
        
        AbsLI --> AbsBefore
        AbsLI --> AbsText
        AbsText --> AbsWrap
    end
```

**Sources:** [references/css-patterns.md:200-228](), [SKILL.md:223]()

---

## Layout-Specific Patterns

### Side-by-Side Comparison Panels

Two-column layouts for before/after comparisons, current/planned architecture, or diff views. Both techniques required: `min-width: 0` on children and `overflow-wrap: break-word` for text.

**Pattern:**
```css
/* From css-patterns.md:183-198 */
.comparison {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 16px;
}

.comparison > * {
  min-width: 0;
  overflow-wrap: break-word;
}

@media (max-width: 768px) {
  .comparison { grid-template-columns: 1fr; }
}
```

**Used in:**
- `.diff-panels` [references/css-patterns.md:954-1002]()
- Plan review "Current vs Planned" sections
- Architecture comparison diagrams

**Sources:** [references/css-patterns.md:183-198]()

### Architecture Grid Layouts

CSS Grid-based architecture diagrams with sidebar and main content areas. Each grid child must be shrinkable.

**Pattern reference:**
```css
/* From css-patterns.md:386-399 */
.arch-grid {
  display: grid;
  grid-template-columns: 260px 1fr;
  gap: 20px;
}
/* Children automatically receive min-width: 0 from global rule */
```

**Grid areas:**
- `.arch-grid__sidebar` - Left column navigation or legend
- `.arch-grid__main` - Primary content area
- `.arch-grid__full` - Full-width sections spanning both columns

**Sources:** [references/css-patterns.md:386-399](), [references/css-patterns.md:167-173]()

### Data Table Content Cells

Tables with long file paths, function names, or descriptive text. Cells must wrap naturally while maintaining table structure.

**Pattern reference:**
```css
/* From css-patterns.md:461-546 */
.data-table td {
  padding: 12px 16px;
  /* Text wraps via global overflow-wrap: break-word */
}

.data-table .wide {
  min-width: 200px;
  max-width: 500px;
  /* Allows wrapping within bounded range */
}
```

**Wrapping behavior:**
- Short content: Natural width
- Medium content: Wraps at word boundaries
- Long identifiers: Wraps mid-word via `overflow-wrap: break-word`

**Sources:** [references/css-patterns.md:461-546](), [references/css-patterns.md:176-178]()

### Node Lists with Inline Code Badges

List items containing multiple inline `<code>` elements (tool names, file references, dependency lists). This pattern is vulnerable to overflow without absolute positioning.

**Example from node cards:**
```html
<!-- Pattern from css-patterns.md:859-889 -->
<ul class="node-list">
  <li>Dependencies: <code>mermaid.js</code> <code>@mermaid-js/layout-elk</code> <code>anime.js</code></li>
  <li>Templates: <code>architecture.html</code> <code>mermaid-flowchart.html</code></li>
</ul>
```

**Required CSS:**
```css
/* From css-patterns.md:869-879 */
.node-list li {
  padding-left: 14px;
  position: relative;
  /* NOT display: flex */
}

.node-list li::before {
  content: '›';
  position: absolute;
  left: 0;
}
```

**Why this matters:** Lines with 3+ inline `<code>` elements exceed container width without wrapping. Absolute positioning allows text to flow naturally around the marker.

**Sources:** [references/css-patterns.md:859-889](), [references/css-patterns.md:218-228]()

---

## Quality Check Integration

Overflow protection is verified in the **No overflow** quality gate before delivery.

**Check procedure (from SKILL.md):**
1. Resize browser to different widths
2. Verify no content clips or escapes containers
3. Confirm every grid/flex child has `min-width: 0`
4. Verify side-by-side panels use `overflow-wrap: break-word`
5. Check that no `<li>` elements use `display: flex` for markers

**Failure remediation:**
- Apply `min-width: 0` to overflowing grid/flex children
- Add `overflow-wrap: break-word` to text containers
- Convert flex-based list markers to absolute positioning

**Sources:** [SKILL.md:223]()

---

## Protection Hierarchy Diagram

```mermaid
graph TD
    GlobalRules["Global Protection Rules"]
    LayoutSpecific["Layout-Specific Patterns"]
    QualityGate["Quality Check Gate"]
    
    GlobalRules -->|"applies to"| MinWidth["min-width: 0<br/>on .grid > *, .flex > *"]
    GlobalRules -->|"applies to"| OverflowWrap["overflow-wrap: break-word<br/>on body"]
    
    LayoutSpecific -->|"inherits"| GlobalRules
    LayoutSpecific -->|"adds"| ComparisonPanels[".comparison > *<br/>explicit min-width: 0<br/>+ overflow-wrap"]
    LayoutSpecific -->|"adds"| TableCells[".data-table td<br/>bounded max-width"]
    LayoutSpecific -->|"adds"| NodeLists[".node-list li<br/>absolute ::before"]
    
    QualityGate -->|"verifies"| GlobalRules
    QualityGate -->|"verifies"| LayoutSpecific
    QualityGate -->|"tests"| BrowserResize["Resize to 320px-1920px<br/>No clipping or overflow"]
```

**Sources:** [references/css-patterns.md:161-228](), [SKILL.md:223]()

---

## Common Overflow Scenarios

| Scenario | Content Type | Protection Technique | Code Reference |
|----------|--------------|----------------------|----------------|
| File paths in grid cards | `src/components/viz/DataTable.tsx` | `min-width: 0` on parent | [css-patterns.md:167-173]() |
| Long function names | `updateZoomStateAndToggle...` | `overflow-wrap: break-word` | [css-patterns.md:176-178]() |
| Multiple inline code badges | `<code>a</code> <code>b</code> <code>c</code>` | Absolute list markers | [css-patterns.md:218-228]() |
| Side-by-side diffs | Before/after comparison panels | Both techniques combined | [css-patterns.md:183-198]() |
| Table descriptions | Multi-sentence cell content | Bounded `max-width` + wrapping | [css-patterns.md:498-501]() |
| Pipeline step labels | Long step descriptions | `min-width: 0` on flex parent | [css-patterns.md:401-431]() |
| Node card tool lists | `<li>Tool: <code>x</code> <code>y</code></li>` | Absolute `::before` markers | [css-patterns.md:869-879]() |

**Sources:** [references/css-patterns.md:161-228](), [references/css-patterns.md:461-546]()

---

## Implementation Checklist

When creating new HTML diagrams:

- [ ] Apply global `min-width: 0` selector to Grid/Flex children [css-patterns.md:167-173]()
- [ ] Set `overflow-wrap: break-word` on `body` [css-patterns.md:176-178]()
- [ ] For comparison panels: explicit `min-width: 0` and `overflow-wrap` on children [css-patterns.md:189-193]()
- [ ] For lists with custom markers: use absolute positioning, never `display: flex` [css-patterns.md:218-228]()
- [ ] For wide tables: bounded `max-width` on text-heavy columns [css-patterns.md:498-501]()
- [ ] Before delivery: resize test from 320px to 1920px width [SKILL.md:223]()

**Sources:** [references/css-patterns.md:161-228](), [SKILL.md:223]()

---

# Page: Troubleshooting and Limitations

# Troubleshooting and Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [references/libraries.md](references/libraries.md)

</details>



This page documents known limitations of the visual-explainer system, common issues users encounter, and systematic troubleshooting procedures. For general usage patterns, see [Slash Commands](#4). For advanced customization that can work around some limitations, see [Advanced Topics](#9).

## Purpose and Scope

This documentation covers:
- **Architectural constraints** that cannot be changed without major redesign
- **Library-specific limitations** inherited from Mermaid.js, Chart.js, and browser rendering
- **Common failure patterns** and their root causes
- **Diagnostic procedures** following the 7-gate quality check system
- **Workarounds and fixes** for known issues

This is not a general debugging guide for agent behavior—it focuses on the HTML generation and rendering subsystem.

---

## Known System Limitations

### Browser Dependency

The system generates HTML files that require a web browser to view. There is no terminal rendering fallback.

**Implication:** Users working over SSH without X11 forwarding or in pure terminal environments cannot view output directly. The generated files must be copied to a machine with browser access or viewed via a remote desktop protocol.

**Workaround:** Generate the HTML file and transfer it to a browsing-capable environment. All files are self-contained (CDN dependencies excepted) and will render correctly on any device with browser support.

Sources: [README.md:109]()

---

### Theme Switching Requires Page Refresh

The system uses CSS custom properties with `@media (prefers-color-scheme)` for reactive theme switching, but Mermaid.js initializes its theme once at page load and cannot reactively update.

**Diagram: Theme Switching Architecture**

```mermaid
graph TD
    OSTheme["OS Theme Setting<br/>(Light/Dark)"]
    PageLoad["Page Load Event"]
    
    subgraph ReactiveComponents["Reactive Components"]
        CSSVars["CSS Custom Properties<br/>--bg, --text, --surface"]
        MediaQuery["@media (prefers-color-scheme)"]
        PageStyle["Page Background & Text"]
        CardStyle["Card Styling"]
    end
    
    subgraph StaticComponents["Static Components (Require Refresh)"]
        MermaidInit["mermaid.initialize()"]
        ThemeVars["themeVariables Config"]
        SVGRender["SVG Node/Edge Colors"]
    end
    
    subgraph WorkaroundLayer["Workaround Layer"]
        CSSOverrides["CSS !important Overrides<br/>.nodeLabel, .edgeLabel"]
        PartialReactive["Partial Theme Response"]
    end
    
    OSTheme -->|Detected at| PageLoad
    PageLoad --> MermaidInit
    MermaidInit -->|Sets once| ThemeVars
    ThemeVars -->|Baked into| SVGRender
    
    OSTheme -->|Live monitoring| MediaQuery
    MediaQuery -->|Updates instantly| CSSVars
    CSSVars --> PageStyle
    CSSVars --> CardStyle
    
    CSSOverrides -.Partially fixes.-> SVGRender
    CSSOverrides --> PartialReactive
    
    style SVGRender fill:#fee,stroke:#c33
    style MermaidInit fill:#fee,stroke:#c33
    style CSSOverrides fill:#ffc,stroke:#fa0
```

**Root Cause:** Mermaid reads `window.matchMedia('(prefers-color-scheme: dark)').matches` once during initialization and passes the result to `themeVariables` configuration. These values are baked into the SVG DOM.

**Behavior:**
- Page background, text, and card styling: **Updates instantly** when OS theme changes
- Mermaid diagram node/edge colors: **Require page refresh** to update
- Mermaid text labels: **Partially reactive** via CSS overrides (see workaround)

**Workaround:** The system applies CSS overrides to force Mermaid text labels to use CSS variables:

```css
.mermaid .nodeLabel { color: var(--text) !important; }
.mermaid .edgeLabel { color: var(--text-dim) !important; }
```

This makes text respond to theme changes, but node fill colors remain static until refresh.

Sources: [libraries.md:327-334](), [libraries.md:124-127](), [README.md:110]()

---

### Model Capability Variance

The skill provides design guidance and reference templates, but output quality depends on the AI model's ability to follow complex multi-step instructions, understand CSS/HTML patterns, and maintain aesthetic consistency.

**Observable Differences:**
- **Capable models** (Claude 3.5 Sonnet, GPT-4): Follow the 4-phase workflow, vary aesthetics between generations, apply depth tiers correctly
- **Less capable models**: May collapse phases, reuse the same aesthetic repeatedly, or skip quality checks

**Mitigation:** The skill's reference system (`css-patterns.md`, `libraries.md`, `responsive-nav.md`) provides concrete examples rather than abstract principles, reducing the burden on model reasoning. Templates are complete working examples, not specifications to be implemented.

Sources: [README.md:111](), [SKILL.md:1-9]()

---

### Optional surf-cli Dependency

AI image generation via `surf-cli` is optional. The system checks availability with `which surf` and gracefully degrades if not present.

**Diagram: surf-cli Integration Flow**

```mermaid
graph LR
    Generate["HTML Generation Phase"]
    CheckSurf["which surf"]
    
    SurfAvailable{{"surf-cli<br/>Installed?"}}
    
    GenImage["surf gemini 'prompt'<br/>--generate-image /tmp/ve-img.png"]
    Base64["base64 encode"]
    EmbedImg["Embed as data URI<br/>data:image/png;base64,..."]
    
    SkipImage["Skip Image Generation"]
    
    WriteHTML["Write HTML File"]
    OpenBrowser["Open Browser"]
    
    Generate --> CheckSurf
    CheckSurf --> SurfAvailable
    
    SurfAvailable -->|Yes| GenImage
    GenImage --> Base64
    Base64 --> EmbedImg
    EmbedImg --> WriteHTML
    
    SurfAvailable -->|No| SkipImage
    SkipImage --> WriteHTML
    
    WriteHTML --> OpenBrowser
    
    style SkipImage fill:#efe,stroke:#393
    style GenImage fill:#eef,stroke:#339
```

**Limitation:** Images cannot be generated without `surf-cli`. The system will not error—it simply omits images from the output.

**Installation:** See [AI Image Generation with surf-cli](#9.2) for setup instructions.

Sources: [README.md:50](), [SKILL.md:71-92]()

---

## Common Issues and Solutions

### Mermaid Diagram Not Rendering

**Symptoms:**
- Blank space where diagram should appear
- Console error: `"Syntax error in text"`
- Diagram code visible as plain text

**Common Causes and Fixes:**

| Issue | Detection | Solution |
|-------|-----------|----------|
| **Special characters in labels** | Labels contain `:`, `()`, `[]`, `&` without quotes | Wrap labels in double quotes: `A["handleRequest()"]` |
| **Invalid node IDs** | IDs contain spaces or punctuation | Use alphanumeric IDs only: `userSvc["User Service"]` |
| **Missing ELK import** | `layout: 'elk'` in config but no import | Add `@mermaid-js/layout-elk` import (see below) |
| **Unescaped pipes in labels** | Label contains literal `\|` character | Use `#124;` or rephrase: `"send \| receive"` → `"send or receive"` |
| **Mixed diagram syntax** | Using flowchart arrows (`-->`) in sequence diagram | Check diagram type and use correct syntax |
| **classDef color conflicts** | `color:` set in classDef | Remove `color:` from classDef; rely on CSS overrides |

**Diagram: Mermaid Rendering Pipeline and Failure Points**

```mermaid
graph TD
    Parse["Mermaid Parser<br/>(mermaid.min.js)"]
    
    Validate{{"Syntax<br/>Valid?"}}
    
    Layout["Layout Engine<br/>(dagre or elk)"]
    
    LayoutAvail{{"Layout Engine<br/>Available?"}}
    
    Render["SVG Renderer"]
    
    Theme["Apply themeVariables"]
    
    CSSOverride["CSS Overrides<br/>(.nodeLabel, .edgeLabel)"]
    
    Display["Display in .mermaid-wrap"]
    
    ErrorA["Parse Error<br/>Blank space or text visible"]
    ErrorB["Layout Fallback<br/>dagre used instead of elk"]
    ErrorC["Theme Mismatch<br/>Colors don't match page"]
    
    Parse --> Validate
    Validate -->|No| ErrorA
    Validate -->|Yes| Layout
    
    Layout --> LayoutAvail
    LayoutAvail -->|No| ErrorB
    LayoutAvail -->|Yes| Render
    
    Render --> Theme
    Theme --> CSSOverride
    CSSOverride --> Display
    
    Theme -.Missing custom theme.-> ErrorC
    
    style ErrorA fill:#fee,stroke:#c33
    style ErrorB fill:#ffc,stroke:#fa0
    style ErrorC fill:#ffc,stroke:#fa0
```

**ELK Layout Missing:**

If using `layout: 'elk'` without importing the ELK package, Mermaid silently falls back to dagre layout. Complex graphs will have poor positioning.

**Fix:** Add both imports:

```javascript
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
import elkLayouts from 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk/dist/mermaid-layout-elk.esm.min.mjs';

mermaid.registerLayoutLoaders(elkLayouts);
mermaid.initialize({ startOnLoad: true, layout: 'elk', /* ... */ });
```

Sources: [libraries.md:20-31](), [libraries.md:199-240]()

---

### stateDiagram-v2 Label Limitations

State diagram transition labels have a strict parser that breaks on special characters that work fine in flowcharts.

**Forbidden in stateDiagram-v2 Labels:**
- `<br/>` (multi-line breaks)
- Parentheses: `cancel()`, `func(arg)`
- Multiple colons: `status: active`
- HTML entities: `&nbsp;`, `&amp;`

**Error Behavior:** Silent parse failure—the diagram renders but transitions with invalid labels disappear.

**Diagram: State Diagram Label Parsing vs Flowchart**

```mermaid
graph LR
    Input["Transition Label Text"]
    
    SDiagram["stateDiagram-v2 Parser"]
    FChart["flowchart Parser"]
    
    ValidSD{{"Simple<br/>Text Only?"}}
    ValidFC{{"Any<br/>Character?"}}
    
    RenderSD["Render Transition"]
    RenderFC["Render Edge"]
    
    ErrorSD["Silent Failure<br/>Transition Missing"]
    
    Input --> SDiagram
    Input --> FChart
    
    SDiagram --> ValidSD
    ValidSD -->|Yes| RenderSD
    ValidSD -->|No| ErrorSD
    
    FChart --> ValidFC
    ValidFC -->|Yes, if quoted| RenderFC
    
    style ErrorSD fill:#fee,stroke:#c33
    style ValidFC fill:#efe,stroke:#393
```

**Workaround:** Use `flowchart LR` instead of `stateDiagram-v2` when labels need special characters or multi-line text:

```
flowchart LR
    Draft --> Review
    Review -->|"approve()<br/>confidence: 90%"| Approved
    Review -->|"reject(reason)"| Draft
```

Flowcharts support quoted labels with `|"label text"|` syntax and handle `<br/>` correctly.

Sources: [SKILL.md:156](), [libraries.md:190-197]()

---

### Content Overflow and Clipping

**Symptoms:**
- Text extends beyond card boundaries
- Horizontal scrollbars appear unexpectedly
- Flex/grid items wider than parent container
- List markers (`<li>`) disappear or wrap incorrectly

**Root Causes:**

1. **Flex/Grid minimum content size:** By default, flex and grid items cannot shrink below their content's intrinsic width. Long unbreakable strings (file paths, code symbols) cause overflow.

2. **List marker flex wrapping:** Using `display: flex` on `<li>` creates anonymous flex items for the marker, which cannot shrink. Lines with multiple inline `<code>` tags overflow.

**Diagram: Overflow Failure Points in Layout**

```mermaid
graph TD
    GridContainer["CSS Grid Container<br/>.architecture, .section-grid"]
    FlexContainer["Flex Container<br/>.node, .card"]
    ListItem["List Item<br/>&lt;li&gt; with marker"]
    
    LongContent["Long Unbreakable Content<br/>path/to/file, VeryLongFunctionName"]
    
    ImplicitMin["Implicit min-width: auto"]
    FlexMarker["Flex Marker (anonymous item)"]
    
    OverflowA["Horizontal Overflow<br/>Content clips container"]
    OverflowB["List Marker Wrapping<br/>Bullets/numbers misaligned"]
    
    GridContainer --> ImplicitMin
    FlexContainer --> ImplicitMin
    
    ImplicitMin --> LongContent
    LongContent --> OverflowA
    
    ListItem --> FlexMarker
    FlexMarker --> OverflowB
    
    style OverflowA fill:#fee,stroke:#c33
    style OverflowB fill:#fee,stroke:#c33
```

**Fixes:**

Apply these CSS rules to prevent overflow:

```css
/* Fix 1: Allow grid/flex items to shrink below content width */
.grid > *,
.flex > * {
  min-width: 0;
}

/* Fix 2: Break long words and URLs */
.node, .card, .section {
  overflow-wrap: break-word;
  word-wrap: break-word;
  word-break: break-word;
}

/* Fix 3: Never use flex on list items */
li {
  display: block; /* NOT flex */
}

/* Fix 4: Absolute positioning for list markers when needed */
ul.custom-markers {
  list-style: none;
  padding-left: 0;
}

ul.custom-markers li {
  position: relative;
  padding-left: 24px;
}

ul.custom-markers li::before {
  content: '•';
  position: absolute;
  left: 8px;
}
```

**Quality Check Reference:** The "No overflow" gate in the quality check system specifically tests for these issues by resizing the browser window to narrow widths.

Sources: [SKILL.md:223-224](), [css-patterns.md reference via SKILL.md:223]()

---

### Missing Mermaid Zoom Controls

**Symptoms:**
- Diagram renders but is too small to read
- Users cannot zoom or pan
- Console error: zoom-related event listeners not found

**Root Cause:** Complex Mermaid diagrams (15+ nodes) render at small scale to fit the viewport. Without zoom controls, they become illegible.

**Mandatory Pattern:**

Every `.mermaid-wrap` container must include:
1. **Zoom buttons:** `+` (zoom in), `−` (zoom out), `reset`
2. **Keyboard zoom:** `Ctrl`/`Cmd` + scroll wheel
3. **Pan with drag:** Click and drag when zoomed in
4. **Cursor feedback:** `grab` when hoverable, `grabbing` when dragging

**Diagram: Zoom Control Components**

```mermaid
graph TD
    Container[".mermaid-wrap Container"]
    
    Buttons["Zoom Buttons<br/>.zoom-controls"]
    ZoomIn["+ Button<br/>scale *= 1.2"]
    ZoomOut["- Button<br/>scale /= 1.2"]
    Reset["Reset Button<br/>scale = 1"]
    
    KeyZoom["Ctrl/Cmd+Scroll<br/>wheel event"]
    DragPan["Click and Drag<br/>mousedown/move/up"]
    
    Transform["CSS transform: scale()<br/>transform-origin: center"]
    Cursor["cursor: grab/grabbing"]
    
    Container --> Buttons
    Buttons --> ZoomIn
    Buttons --> ZoomOut
    Buttons --> Reset
    
    Container --> KeyZoom
    Container --> DragPan
    
    ZoomIn --> Transform
    ZoomOut --> Transform
    Reset --> Transform
    KeyZoom --> Transform
    
    DragPan --> Cursor
    
    style Buttons fill:#eef,stroke:#339
    style Transform fill:#efe,stroke:#393
```

**Implementation Reference:** See `templates/mermaid-flowchart.html` for complete zoom control implementation including JavaScript event handlers.

Sources: [SKILL.md:69](), [SKILL.md:224-225](), [templates/mermaid-flowchart.html reference via SKILL.md:69]()

---

### classDef Cannot Use CSS Variables

**Symptom:** Attempting to use `var(--accent)` in Mermaid `classDef` produces literal text `"var(--accent)"` in the SVG instead of evaluating the variable.

**Root Cause:** `classDef` values are embedded as static strings in the diagram's `<pre>` block. They are not processed by CSS and cannot access CSS custom properties or JavaScript ternaries.

**Restrictions:**

1. **No `color:` in classDef:** Hardcodes a text color that breaks in the opposite theme. Let CSS overrides handle text color.

2. **Use semi-transparent fills only:** 8-digit hex with alpha channel (e.g., `#b5761433`) layers over Mermaid's base background, producing a tint that works in both light and dark modes.

**Valid classDef Pattern:**

```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
classDef muted fill:#7c6f6411,stroke:#7c6f6444,stroke-width:1px
```

**Invalid Patterns (will break):**

```
classDef bad fill:var(--accent),color:var(--text)
classDef alsobad fill:#fefce8,color:#1a1a2e
```

The second example uses opaque fill that renders as a bright box in dark mode, and hardcoded `color:` breaks theme switching.

**Fix:** Remove `color:` entirely and rely on CSS overrides:

```css
.mermaid .nodeLabel { color: var(--text) !important; }
```

Sources: [libraries.md:175-188]()

---

## Debugging Checklist

The system implements a 7-gate quality check system that runs before delivery. Use this checklist to diagnose issues systematically.

### Quality Gates and Failure Modes

| Gate | Test | Common Failure | Diagnostic Command |
|------|------|----------------|-------------------|
| **1. Squint Test** | Visual hierarchy perceivable when blurred | All elements same size/color/weight | Blur browser window; check contrast ratios |
| **2. Swap Test** | Output distinguishable from template after font/color swap | Generic styling, no aesthetic commitment | Compare to `templates/*.html` side-by-side |
| **3. Both Themes** | Light and dark modes both look intentional | Hard-coded colors, broken variables | Toggle OS theme in System Preferences |
| **4. Content Complete** | Conveys what user requested | Missing sections, incomplete data | Cross-reference with prompt requirements |
| **5. Overflow Check** | No clipping or horizontal scroll | `min-width: auto` on grid/flex items | Resize browser to 400px width |
| **6. Mermaid Zoom** | Every `.mermaid-wrap` has zoom controls | Missing buttons, no keyboard zoom | Inspect `.zoom-controls` elements |
| **7. Clean File** | No console errors or layout shifts | Font 404s, Mermaid syntax errors | Open DevTools Console (F12) |

**Diagram: Quality Gate Pipeline**

```mermaid
graph TD
    Generate["HTML Generation Complete"]
    
    G1["Gate 1: Squint Test"]
    G2["Gate 2: Swap Test"]
    G3["Gate 3: Both Themes"]
    G4["Gate 4: Content Complete"]
    G5["Gate 5: Overflow Check"]
    G6["Gate 6: Mermaid Zoom"]
    G7["Gate 7: Clean File"]
    
    F1["Fix: Strengthen Visual Distinction"]
    F2["Fix: Push Aesthetic Further"]
    F3["Fix: Repair Theme Switching"]
    F4["Fix: Add Missing Information"]
    F5["Fix: Apply Overflow Protection"]
    F6["Fix: Add Zoom Controls"]
    F7["Fix: Debug Errors"]
    
    Deliver["Deliver to User"]
    
    Generate --> G1
    G1 -->|Pass| G2
    G1 -->|Fail| F1
    F1 --> G1
    
    G2 -->|Pass| G3
    G2 -->|Fail| F2
    F2 --> G2
    
    G3 -->|Pass| G4
    G3 -->|Fail| F3
    F3 --> G3
    
    G4 -->|Pass| G5
    G4 -->|Fail| F4
    F4 --> G4
    
    G5 -->|Pass| G6
    G5 -->|Fail| F5
    F5 --> G5
    
    G6 -->|Pass| G7
    G6 -->|Fail| F6
    F6 --> G6
    
    G7 -->|Pass| Deliver
    G7 -->|Fail| F7
    F7 --> G7
    
    style Deliver fill:#efe,stroke:#393
```

Sources: [SKILL.md:217-225]()

---

### Console Error Diagnostics

**Opening DevTools:**
- **Chrome/Edge:** `F12` or `Cmd+Option+I` (macOS)
- **Firefox:** `F12` or `Cmd+Option+K` (macOS)
- **Safari:** Enable Develop menu in Preferences, then `Cmd+Option+C`

**Common Console Errors:**

| Error Message | Cause | Fix |
|---------------|-------|-----|
| `Failed to load resource: 404` (font URL) | Google Fonts URL malformed or font name misspelled | Verify `<link>` href matches Google Fonts API |
| `Syntax error in text` (Mermaid) | Invalid Mermaid diagram syntax | Quote labels, simplify IDs, check diagram type |
| `ReferenceError: mermaid is not defined` | Mermaid script not loaded or executed before use | Check `<script type="module">` order |
| `ReferenceError: Chart is not defined` | Chart.js not loaded | Add `<script src="chart.umd.min.js">` |
| `Cannot read property 'matches' of null` | `matchMedia` called on non-existent media query | Check media query syntax in JavaScript |
| `Maximum call stack size exceeded` (anime.js) | Circular animation target reference | Simplify animation selectors |

---

### Browser-Specific Issues

**Safari:**
- Mermaid `handDrawn` mode may render with slight visual artifacts (known upstream issue)
- CSS `backdrop-filter` requires `-webkit-` prefix
- `prefers-color-scheme` support requires Safari 12.1+

**Firefox:**
- Smooth scrolling on `.mermaid-wrap` overflow may stutter with large diagrams
- Custom scrollbar styling (`::-webkit-scrollbar`) not supported—use default scrollbars

**Chrome/Edge:**
- No known rendering issues
- Best compatibility with all CDN libraries

Sources: [General browser compatibility knowledge; no specific file citations]()

---

## File Location Reference

When troubleshooting, these are the key files to inspect:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Workflow definition | `SKILL.md:1-226` | 4-phase pipeline, quality checks, proactive rendering |
| CSS patterns | `references/css-patterns.md` | Depth tiers, animations, overflow fixes, zoom controls |
| Library config | `references/libraries.md:1-483` | Mermaid theming, Chart.js setup, anime.js choreography |
| Navigation pattern | `references/responsive-nav.md` | Sticky TOC for multi-section pages |
| Architecture template | `templates/architecture.html` | CSS Grid cards (terracotta/sage palette) |
| Mermaid template | `templates/mermaid-flowchart.html` | Diagrams with connections (teal/cyan palette) |
| Table template | `templates/data-table.html` | Data tables, KPIs, dashboards (rose/cranberry palette) |
| Output directory | `~/.agent/diagrams/` | Generated HTML files |

Sources: [SKILL.md:1-9](), [README.md:87-101]()

---

## When to File an Issue

If you encounter a problem not covered in this troubleshooting guide:

1. **Verify it's a skill issue, not model behavior:** Can you reproduce the problem by manually editing the generated HTML?

2. **Check if it's an upstream library issue:** Mermaid.js, Chart.js, and anime.js have their own issue trackers. If the problem reproduces in a minimal HTML file without the skill, file upstream.

3. **Collect diagnostic information:**
   - Generated HTML file
   - Browser console output (screenshots or text)
   - OS and browser versions
   - Steps to reproduce

4. **File at:** `https://github.com/nicobailon/visual-explainer/issues`

For general usage questions or aesthetic feedback, use GitHub Discussions instead of Issues.

Sources: [README.md:5]()