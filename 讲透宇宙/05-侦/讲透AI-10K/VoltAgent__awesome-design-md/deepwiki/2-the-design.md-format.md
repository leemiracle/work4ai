<!-- source: DeepWiki mcp.deepwiki.com · repo VoltAgent/awesome-design-md · page 2 The DESIGN.md Format · fetched 2026-11-19 -->

# The DESIGN.md Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [design-md/airtable/DESIGN.md](design-md/airtable/DESIGN.md)

</details>



The `DESIGN.md` file is the core primitive of this collection. It serves as a standardized, plain-text design system document specifically optimized for consumption by Large Language Models (LLMs) and AI coding agents [README.md:34-38](). By providing a structured markdown representation of a brand's visual identity, it enables agents to generate UI that adheres to specific aesthetic constraints without requiring Figma access or complex JSON schemas [README.md:36-38]().

Every entry in the `awesome-design-md` repository follows a strict nine-section specification to ensure consistency and machine-readability across all 54+ design systems [README.md:19-51]().

### Structure Overview

The following diagram illustrates how the `DESIGN.md` format bridges the gap between high-level brand concepts and the specific code entities used to implement them.

**Design System Mapping: Concept to Code**
```mermaid
graph TD
    subgraph "Natural Language Space (DESIGN.md)"
        A["Visual Theme & Atmosphere"] --> B["Color Palette & Roles"]
        B --> C["Typography Rules"]
        C --> D["Component Stylings"]
    end

    subgraph "Code Entity Space (Implementation)"
        E["--theme_primary"]
        F["--theme_text-weak"]
        G[".btn-primary"]
        H["font-family: 'Haas'"]
        I["box-shadow: ..."]
    end

    B -.->|"Maps to"| E
    B -.->|"Maps to"| F
    C -.->|"Defines"| H
    D -.->|"Applies"| G
    D -.->|"Uses"| I
```
Sources: [README.md:53-63](), [design-md/airtable/DESIGN.md:14-27]()

---

### [Nine-Section Structure](#2.1)

Each `DESIGN.md` file is divided into nine mandatory sections that capture the full spectrum of a site's visual language. This ranges from the abstract "Atmosphere" (Section 1) to concrete "Responsive Behavior" (Section 8) and an "Agent Prompt Guide" (Section 9) [README.md:53-63]().

The structure ensures that an AI agent understands not just *what* color to use, but *why* and *where* it belongs in the hierarchy. For example, Section 2 (Color Palette & Roles) defines semantic names like `--theme_text-weak` alongside their hex values, while Section 4 (Component Stylings) explains how those colors apply to button states and card borders [design-md/airtable/DESIGN.md:16-38](), [design-md/airtable/DESIGN.md:60-69]().

For a detailed breakdown of what belongs in each section, see **[Nine-Section Structure](#2.1)**.

### [Design Tokens and CSS Variables](#2.2)

A critical feature of the `DESIGN.md` format is the translation of design values into functional design tokens. These tokens are typically expressed as CSS custom properties (variables) within the documentation [design-md/airtable/DESIGN.md:14-14]().

The collection utilizes specific naming conventions such as `--theme_*` or `--cds-*` to categorize tokens by their functional role [design-md/airtable/DESIGN.md:22-27](). This allows AI agents to write styles that are theme-aware, making it trivial to swap a `DESIGN.md` file and see the entire UI update instantly.

**Token Flow Diagram**
```mermaid
flowchart LR
    subgraph "DESIGN.md Definitions"
        Token["'Airtable Blue' (#1b61c9)"]
        Role["'Primary CTA'"]
    end

    subgraph "CSS Implementation"
        Var["--theme_button-bg: #1b61c9;"]
        Class[".btn { background: var(--theme_button-bg); }"]
    end

    Token --> Var
    Role --> Var
    Var --> Class
```
Sources: [design-md/airtable/DESIGN.md:18-20](), [design-md/airtable/DESIGN.md:63-63]()

For details on naming conventions and token pipelines, see **[Design Tokens and CSS Variables](#2.2)**.

### [Preview HTML Catalogs](#2.3)

To complement the markdown documentation, every design system includes a `preview.html` and, where applicable, a `preview-dark.html` file [README.md:67-71](). These serve as "living style guides" that provide visual validation of the `DESIGN.md` rules.

These files are self-contained and demonstrate:
* **Color Swatches**: Visual representation of the primary, semantic, and neutral palettes [design-md/airtable/DESIGN.md:18-34]().
* **Typography Scales**: Examples of the font hierarchy from Display Hero to Caption [design-md/airtable/DESIGN.md:47-58]().
* **Component Gallery**: Realized versions of buttons, cards, and inputs defined in the text [design-md/airtable/DESIGN.md:60-69]().
* **Spacing & Elevation**: Visualizing the 8px grid and shadow systems [design-md/airtable/DESIGN.md:70-76]().

For more information on the structure and requirements of these catalogs, see **[Preview HTML Catalogs](#2.3)**.

---
**Sources:**
* [README.md:34-71]()
* [design-md/airtable/DESIGN.md:1-90]()

---

