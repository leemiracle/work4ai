<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 5 Reference System · fetched 2026-11-19 -->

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

