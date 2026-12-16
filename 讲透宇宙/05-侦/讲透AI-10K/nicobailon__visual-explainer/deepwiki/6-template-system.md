<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 6 Template System · fetched 2026-11-19 -->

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

