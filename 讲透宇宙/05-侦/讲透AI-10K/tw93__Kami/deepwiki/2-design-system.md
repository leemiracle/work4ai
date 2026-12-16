<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 2 Design System · fetched 2026-11-19 -->

# Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHEATSHEET.md](CHEATSHEET.md)
- [index-en.html](index-en.html)
- [index.html](index.html)
- [references/design.md](references/design.md)
- [styles.css](styles.css)

</details>



The Kami design system is an aesthetic constraint system optimized for high-quality printed matter and professional documents. Unlike typical UI frameworks that prioritize interaction, Kami focuses on **editorial authority**, **legibility**, and **warmth**. It is built on a foundation of "Parchment and Ink," moving away from the clinical coldness of modern digital interfaces toward a literary, print-first experience.

### The Nine Iron Rules

The system is governed by nine invariants that ensure consistency across all document types.

1.  **Canvas**: Page background is Parchment `#f5f4ed`, never pure white [index.html:96-96]().
2.  **Accent**: Single accent color is Ink Blue `#1B365D`; no second chromatic hue [references/design.md:12-12]().
3.  **Neutrality**: All grays must be warm (yellow-brown undertone); no cool blue-grays [references/design.md:13-13]().
4.  **Bilingual Logic**: English uses Serif for all; Chinese uses Serif for headlines and Sans for body [index.html:99-99]().
5.  **Serif Weight**: Fixed at `500`. Bold (`700+`) is forbidden for Serif fonts [references/design.md:15-15]().
6.  **Line-Height**: Strictly tiered (1.1–1.55). Never exceed `1.6` [references/design.md:16-16]().
7.  **Solid Tags**: Tag backgrounds must use solid hex codes to avoid WeasyPrint rendering bugs [index.html:102-102]().
8.  **Shadow Model**: Only "Ring" or "Whisper" shadows; no hard drop shadows [references/design.md:19-19]().
9.  **No Italics**: The system prohibits `font-style: italic` entirely [references/design.md:20-20]().

### System Architecture: From Intent to Code

The following diagram illustrates how the abstract design manifesto is realized through CSS variables and component classes within the codebase.

**Design-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Intent"
        A["'Warm Literature'"]
        B["'Editorial Restraint'"]
        C["'Print Authority'"]
    end

    subgraph "Code Entity Space (styles.css)"
        direction TB
        D[":root { --parchment; --brand; }"]
        E[".page { font-family: var(--serif); }"]
        F[".card / .btn-primary"]
    end

    A -->|"Sets --parchment"| D
    B -->|"Limits --brand to 5%"| D
    C -->|"Locks weight-500"| E
    D -->|"Provides colors to"| F
    E -->|"Layout constraints for"| F
```
Sources: [references/design.md:3-22](), [styles.css:18-42]()

---

### Core Sub-systems

The Design System is partitioned into four primary areas of concern:

#### 1. Color Palette & Design Tokens
Kami utilizes a restricted palette of "Ink Blue" and warm neutrals. The system defines specific solid hex values for elements like tags to prevent alpha-compositing artifacts during PDF generation (the "double-rectangle" bug).
*   **Primary Accent**: `--brand: #1B365D` [styles.css:25-25]().
*   **Base Surface**: `--parchment: #f5f4ed` [styles.css:19-19]().
*   **Text Hierarchy**: From `--near-black` (`#141413`) to `--stone` (`#6b6a64`) [styles.css:28-31]().

For details, see [Color Palette & Design Tokens](#2.1).

#### 2. Typography System
The typography is "Serif-led," prioritizing fonts like Charter and TsangerJinKai02. It uses a `pt` (point) based scale for print and a `px` scale for screen, maintaining a fixed weight-500 for headings to preserve the "literary" feel.
*   **Headlines**: Serif, 500 weight, 1.1–1.3 line-height [references/design.md:159-159]().
*   **Body**: 10pt (print) / 14px (screen), 1.5–1.55 line-height [styles.css:119-120]().

For details, see [Typography System](#2.2).

#### 3. Spacing, Radii & Shadow Model
The system operates on a **4pt base grid**. Spacing follows a semantic scale from `xs` (2-3pt) to `3xl` (80-120pt). Depth is achieved through "Ring Shadows" (thin borders) or "Whisper Shadows" rather than traditional heavy drop shadows.
*   **Radii**: Progressive scale from 4pt (tight) to 32pt (hero) [references/design.md:239-239]().
*   **Shadows**: Ring shadow via `--border` or whisper shadow for cards [CHEATSHEET.md:150-163]().

For details, see [Spacing, Radii & Shadow Model](#2.3).

#### 4. CSS Component Library
A standardized set of utility classes and components that implement the manifesto rules. These include cards, metrics, and tags that are reused across all templates (Resume, One-Pager, etc.).
*   **Components**: `.card`, `.btn-primary`, `.tag`, `.section-title`, `.metrics` [CHEATSHEET.md:150-205]().

For details, see [CSS Component Library](#2.4).

---

### Component Relationship Diagram

This diagram shows how specific CSS classes defined in `styles.css` relate to the structural elements of the Kami document archetypes.

**Component Entity Map**
```mermaid
graph LR
    subgraph "Structural Classes (styles.css)"
        PAGE[".page"]
        SEC[".section-head"]
        GRID[".demo-grid / .body-grid"]
    end

    subgraph "Content Classes (styles.css)"
        CARD[".card / .demo-card"]
        TAG[".tag"]
        METRIC[".metrics / .hero-tokens"]
    end

    PAGE --> SEC
    PAGE --> GRID
    GRID --> CARD
    CARD --> TAG
    CARD --> METRIC
    SEC -->|".section-title"| TEXT["Typography Tokens"]
```
Sources: [index.html:43-71](), [styles.css:136-245]()

### Related Pages
*   [Color Palette & Design Tokens](#2.1)
*   [Typography System](#2.2)
*   [Spacing, Radii & Shadow Model](#2.3)
*   [CSS Component Library](#2.4)

---

