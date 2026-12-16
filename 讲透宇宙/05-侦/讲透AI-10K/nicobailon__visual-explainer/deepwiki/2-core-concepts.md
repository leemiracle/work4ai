<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 2 Core Concepts · fetched 2026-11-19 -->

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

