<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 9 Advanced Topics · fetched 2026-11-19 -->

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

