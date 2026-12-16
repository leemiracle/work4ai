<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 1 Overview · fetched 2026-11-19 -->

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

