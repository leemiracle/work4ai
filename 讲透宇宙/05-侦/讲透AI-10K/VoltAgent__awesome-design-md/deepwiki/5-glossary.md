<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-design-md · page 5 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)
- [design-md/airtable/preview.html](design-md/airtable/preview.html)
- [design-md/cal/DESIGN.md](design-md/cal/DESIGN.md)
- [design-md/cal/preview.html](design-md/cal/preview.html)
- [design-md/framer/DESIGN.md](design-md/framer/DESIGN.md)

</details>



This glossary defines the technical terms, design tokens, and domain-specific jargon used throughout the `awesome-design-md` repository. It serves as a foundational reference for engineers and AI agents to ensure architectural consistency when implementing design systems from this collection.

## Core Concepts

| Term | Definition |
|:---|:---|
| **DESIGN.md** | A standardized Markdown file that serves as a plain-text design system. It is optimized for consumption by LLMs (Large Language Models) to generate consistent UI code [README.md:36-38](). |
| **Agent Prompt Guide** | Section 9 of a `DESIGN.md` file. It contains condensed color references and pre-baked instructions for AI agents to follow during code generation [README.md:63-63](). |
| **Visual Catalog** | The `preview.html` and `preview-dark.html` files. These are self-contained style guides that visually demonstrate the tokens defined in the `DESIGN.md` [README.md:70-71](). |
| **Semantic Tokens** | Variable names that describe a color or value's *purpose* (e.g., `--theme_button-bg`) rather than its *appearance* (e.g., `--blue-500`) [design-md/airtable/DESIGN.md:14-14](). |
| **Void Canvas** | A design philosophy using pure black (`#000000`) as the primary background to create high contrast and a "cinematic" feel [design-md/framer/DESIGN.md:5-5](). |

Sources: [README.md:36-71](), [design-md/airtable/DESIGN.md:14-14](), [design-md/framer/DESIGN.md:5-5]()

## Technical Terms & Jargon

### Typography & Spacing
*   **Negative Tracking**: The practice of reducing letter-spacing (often expressed in `px` or `em`) to create dense, high-impact headlines. Common in "cinematic" systems like Framer [design-md/framer/DESIGN.md:13-13]().
*   **Positive Tracking**: Increasing letter-spacing to improve readability, especially in enterprise-focused systems like Airtable [design-md/airtable/DESIGN.md:11-11]().
*   **8px Base Grid**: A layout principle where all spacing, padding, and margins are multiples of 8px (e.g., 8, 16, 24, 32, 48) [design-md/airtable/DESIGN.md:71-71]().
*   **OpenType Features**: Specific CSS font-feature-settings (e.g., `cv01`, `ss03`) used to access alternate glyphs in professional fonts like Inter [design-md/framer/DESIGN.md:7-7]().

### Visual Effects
*   **Ring Shadow**: A box-shadow technique using a 0-blur spread (e.g., `0px 0px 0px 1px`) to simulate a border without affecting layout box-model calculations [design-md/cal/DESIGN.md:9-9]().
*   **Frosted Glass**: A UI treatment using semi-transparent backgrounds (`rgba(255, 255, 255, 0.1)`) combined with `backdrop-filter: blur()` [design-md/framer/DESIGN.md:17-17]().
*   **Blue-Tinted Shadows**: Multi-layered shadows that use a translucent blue instead of pure black/gray to create a "cleaner" depth effect [design-md/airtable/DESIGN.md:13-13]().

Sources: [design-md/framer/DESIGN.md:7-17](), [design-md/airtable/DESIGN.md:11-71](), [design-md/cal/DESIGN.md:9-9]()

## System Architecture Diagrams

### From Natural Language to Code Entities
The following diagram illustrates how abstract design concepts in a `DESIGN.md` file map directly to concrete CSS entities within the `preview.html` file.

**Mapping Design Intent to Implementation**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["'Visual Theme & Atmosphere'"] -- defines --> B["Mood & Canvas Style"]
        C["'Color Palette & Roles'"] -- defines --> D["Semantic Role Mapping"]
        E["'Typography Rules'"] -- defines --> F["Type Hierarchy & Tracking"]
    end

    subgraph "Code Entity Space (preview.html)"
        B --> G[":root CSS Variables"]
        D --> H["CSS Classes (e.g., .btn-blue, .nav-cta)"]
        F --> I["Font-Family & Letter-Spacing rules"]
    end

    G["--white: #ffffff"] --- B
    H[".btn-blue { background: var(--blue); }"] --- D
    I["letter-spacing: 0.08px;"] --- F
```
Sources: [design-md/airtable/DESIGN.md:3-16](), [design-md/airtable/preview.html:10-20]()

### Component Anatomy: The Button Pattern
This diagram breaks down how a component's technical specification in Markdown translates into a rendered code object, using the "Pill" button common in modern systems.

**Component Data Flow**
```mermaid
graph LR
    subgraph "Markdown Spec (DESIGN.md)"
        J["'Component Stylings'"]
        K["Radius: 9999px (Pill)"]
        L["Hover: Opacity 0.7"]
    end

    subgraph "Implementation (preview.html)"
        M["HTML: button class='btn-pill'"]
        N["CSS: .btn-pill { border-radius: 9999px; }"]
        O["CSS: .btn-pill:hover { opacity: 0.7; }"]
    end

    J --> M
    K --> N
    L --> O
```
Sources: [design-md/cal/DESIGN.md:91-94](), [design-md/cal/preview.html:214-224]()

## Token Naming Conventions

The repository utilizes specific prefixes for CSS variables to ensure clarity for AI agents:

| Prefix | Usage | Example |
|:---|:---|:---|
| `--theme_*` | Semantic theme tokens used for functional UI roles. | `--theme_button-text-spotlight` [design-md/airtable/DESIGN.md:22-22]() |
| `--font-*` | Typography-specific tokens defining family and fallback. | `--font-display: 'Cal Sans'` [design-md/cal/preview.html:21-21]() |
| `--shadow-*` | Depth and elevation system definitions. | `--shadow-ring: rgba(34, 42, 53, 0.08)` [design-md/cal/preview.html:18-18]() |

Sources: [design-md/airtable/DESIGN.md:22-22](), [design-md/cal/preview.html:18-21]()