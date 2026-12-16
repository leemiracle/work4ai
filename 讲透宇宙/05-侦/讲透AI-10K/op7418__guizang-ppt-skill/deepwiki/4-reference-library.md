<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 4 Reference Library · fetched 2026-11-19 -->

# Reference Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [references/checklist.md](references/checklist.md)
- [references/components.md](references/components.md)
- [references/layouts.md](references/layouts.md)
- [references/themes.md](references/themes.md)

</details>



The `references/` directory contains four critical documents that serve as the "guardrails" for the AI agent. These files constrain the design space to ensure every generated deck adheres to the "Electronic Magazine × Electronic Ink" aesthetic. Instead of providing infinite choice, this library enforces specific layouts, color palettes, and UI components that have been pre-tested for visual harmony and technical stability.

### System Architecture Overview

The reference library bridges high-level user requirements to the low-level CSS/JS implementation in `assets/template.html`.

**Reference Library to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserReq["User Requirements"]
        StyleReq["'Professional' or 'Artistic'"]
    end

    subgraph "Reference Library (Constraints)"
        L_Skel["Layout Skeletons (layouts.md)"]
        T_Pre["Theme Presets (themes.md)"]
        C_Lib["Component Library (components.md)"]
        Q_Check["Quality Checklist (checklist.md)"]
    end

    subgraph "Code Entity Space (assets/template.html)"
        CSS_Var[":root CSS Variables"]
        Slide_Class[".slide .light .dark .hero"]
        Grid_Sys[".grid-2-7-5 .grid-6 .grid-3"]
        UI_Comp[".stat-card .callout .pillar"]
    end

    UserReq --> L_Skel
    StyleReq --> T_Pre
    L_Skel --> Slide_Class
    L_Skel --> Grid_Sys
    T_Pre --> CSS_Var
    C_Lib --> UI_Comp
    Q_Check --> CSS_Var
    Q_Check --> UI_Comp
```
Sources: [references/layouts.md:1-13](), [references/themes.md:1-14](), [references/components.md:1-3]()

---

## 4.1 Layout Skeletons
The Layout Skeleton library provides 10 pre-defined HTML structures. Each layout is designed to handle specific content types, such as data visualization, narrative storytelling, or process flows.

*   **Key Concept**: "Theme Rhythm." The library mandates a specific alternation between `light` and `dark` themes and `hero` vs. non-hero slides to prevent visual fatigue [references/layouts.md:84-109]().
*   **Standard Layouts**: Includes Hero Covers, Act Dividers, Big Numbers Grids, Image Grids, and the "Pipeline" process view [references/layouts.md:127-220]().
*   **Grid System**: Leverages specific CSS grid ratios like `.grid-2-7-5` (20% sidebar, 70% main, 5% gutter) defined in the template [references/layouts.md:11-13]().

For implementation details and copy-paste code blocks, see **[Layout Skeletons (references/layouts.md)](#4.1)**.

Sources: [references/layouts.md:1-125]()

---

## 4.2 Theme Presets
To maintain the "Electronic Ink" aesthetic, the system forbids custom hex values. Instead, it provides 5 curated CSS variable presets.

*   **Presets**: Ink Classic (Default), Indigo Porcelain (Tech/Data), Forest Ink (Culture), Kraft Paper (Humanities), and Dune (Art/Design) [references/themes.md:17-93]().
*   **Variable Injection**: Themes are applied by replacing the `:root` block in `assets/template.html` with the specific variables for `--ink`, `--paper`, and their respective RGB/tint variants [references/themes.md:7-14]().
*   **Constraints**: Users must choose one theme for the entire deck; mixing themes or providing external hex codes is prohibited [references/themes.md:109-120]().

For the full list of color values and selection logic, see **[Theme Presets (references/themes.md)](#4.2)**.

Sources: [references/themes.md:1-123]()

---

## 4.3 Component Library
The Component Library catalogs the atomic UI primitives used within the layout skeletons. These components ensure typography and spacing remain consistent.

*   **Typography Hierarchy**: Strict rules for Serif (titles/quotes) vs. Sans-Serif (body/descriptions) vs. Monospace (metadata) [references/components.md:44-63]().
*   **UI Primitives**: Includes `.stat-card` for data, `.callout` for quotes, `.pillar` for conceptual blocks, and `.rowline` for table-like lists [references/components.md:99-203]().
*   **Visual Assets**: Guidelines for using Lucide icons via `<i data-lucide="...">` and strict image container rules using `<figure class="frame-img">` to prevent layout breaking [references/components.md:205-253]().

For the complete component API and usage examples, see **[Component Library (references/components.md)](#4.3)**.

Sources: [references/components.md:1-253]()

---

## 4.4 Quality Checklist
The Quality Checklist is a tiered system (P0–P3) used for self-inspection before a deck is considered "finished."

*   **P0 (Blockers)**: Critical checks like verifying class definitions in `template.html` before generation and ensuring no emojis are used as icons [references/checklist.md:9-35]().
*   **P1 (Rhythm)**: Rules regarding the alternation of hero slides and consistency in terminology [references/checklist.md:144-171]().
*   **P2/P3 (Polish)**: Fine-tuning WebGL mask opacities and ensuring relative file paths for images [references/checklist.md:175-212]().

For the full self-check protocol, see **[Quality Checklist (references/checklist.md)](#4.4)**.

Sources: [references/checklist.md:1-227]()

---

### Code Entity Integration

The following diagram illustrates how the Reference Library constraints manifest as specific code entities within a generated `index.html`.

**Constraint to Code Entity Mapping**
```mermaid
graph LR
    subgraph "Constraint (Reference Library)"
        Theme["Theme: Indigo Porcelain"]
        Layout["Layout 4: Left-Text Right-Image"]
        Comp["Component: Stat Matrix"]
    end

    subgraph "Implementation (Code Entities)"
        Root[":root { --ink: #0a1f3d; }"]
        Sect["section class='slide light'"]
        Grid["div class='frame grid-2-7-5'"]
        Stat["div class='stat-card'"]
    end

    Theme -- "Defines" --> Root
    Layout -- "Applies to" --> Sect
    Layout -- "Uses" --> Grid
    Comp -- "Populates" --> Stat
    Grid -- "Contains" --> Stat
```
Sources: [references/themes.md:39-45](), [references/layouts.md:37-40](), [references/components.md:117-130]()

---

