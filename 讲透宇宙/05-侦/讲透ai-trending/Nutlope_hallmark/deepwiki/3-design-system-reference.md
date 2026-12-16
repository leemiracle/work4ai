<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 3 Design System Reference · fetched 2026-11-19 -->

# Design System Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [skills/hallmark/references/contract.md](skills/hallmark/references/contract.md)
- [skills/hallmark/references/export-formats.md](skills/hallmark/references/export-formats.md)

</details>



The Hallmark design system is a semantic, token-driven framework designed to bridge the gap between high-level design intent and production-ready code. It utilizes a strict taxonomy of "Paper," "Ink," "Rule," and "Accent" to ensure consistency across diverse visual genres.

The system is defined by a "source of truth" in CSS variables that are subsequently mapped to various framework-specific formats. This page provides a high-level overview of the architectural pillars of the system.

## Token Architecture & Export Formats

Hallmark's design language is codified into a specific token taxonomy. Rather than using value-based names (e.g., `--blue-500`), Hallmark uses **semantic roles** like `--color-paper` (backgrounds) and `--color-ink` (typography). This allows the entire visual identity of a site to be swapped by simply changing the values assigned to these variables.

The system supports four canonical export formats:
1.  **`tokens.css`**: The plain CSS custom property source of truth [skills/hallmark/references/export-formats.md:5-5]().
2.  **Tailwind v4 `@theme`**: Automatic utility generation for Tailwind-based projects [skills/hallmark/references/export-formats.md:6-6]().
3.  **DTCG `tokens.json`**: Standardized JSON for design tool integration [skills/hallmark/references/export-formats.md:7-7]().
4.  **shadcn/ui CSS variables**: Direct compatibility with the shadcn component ecosystem [skills/hallmark/references/export-formats.md:8-8]().

For details, see [Token Architecture & Export Formats](#3.1).

### Design Token Mapping
The following diagram illustrates how Hallmark's internal semantic names map to actual CSS variables and external framework exports.

**Diagram: Token Handoff Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Warm Editorial Tone'"] --> B["Theme: Specimen"]
    end

    subgraph "Code Entity Space (tokens.css)"
        B --> C["--color-paper"]
        B --> D["--color-ink"]
        B --> E["--font-display"]
    end

    subgraph "Export Formats"
        C --> F["Tailwind: bg-paper"]
        D --> G["shadcn: --foreground"]
        E --> H["DTCG: tokens.json"]
    end
```
Sources: [skills/hallmark/references/export-formats.md:14-41](), [site/css/tokens.css:14-34]()

---

## Typography System

Hallmark follows a **2+1 rule**: a primary display face, a functional body face, and an optional "outlier" (usually a mono or serif variant for labels and emphasis). The system enforces a strict 1.25 (major-third) ratio scale for font sizes to ensure mathematical harmony across headings [skills/hallmark/references/export-formats.md:36-36]().

Key principles include:
*   **The Measure Rule**: Paragraphs are capped at a maximum width of `62ch` to maintain readability [site/css/tokens.css:78-78]().
*   **Optical Sizing**: Automated use of `font-optical-sizing` and variable font settings for high-end display type [site/css/base.css:117-121]().
*   **Line-height Discipline**: Specific scales ranging from `--lh-tight` (1.02) for large headers to `--lh-relaxed` (1.6) for body copy [site/css/tokens.css:51-54]().

For details, see [Typography System](#3.2).

---

## Color System (OKLCH)

Hallmark uses the **OKLCH** color space for all palette definitions. OKLCH is preferred over RGB or HEX because it allows for perceptually uniform adjustments to lightness and chroma, making it easier to maintain accessible contrast ratios (APCA/WCAG) across different themes [site/css/tokens.css:3-7]().

The system is organized into functional tiers:
*   **Paper**: The canvas (levels 1–3) [site/css/tokens.css:16-18]().
*   **Ink**: The content (levels 1–2) [site/css/tokens.css:23-24]().
*   **Rule**: Structural dividers and borders [site/css/tokens.css:19-20]().
*   **Accent**: High-chroma focal points [site/css/tokens.css:25-25]().

For details, see [Color System (OKLCH)](#3.3).

---

## Layout, Space & Structure

Layout in Hallmark is governed by a **4pt spacing scale** (e.g., `0.25rem`, `0.5rem`, `1rem`) and a set of structural "fingerprints." The system relies heavily on CSS Grid for macro-layouts, particularly the `.page` scaffold which manages consistent gutters and section gaps [site/css/sections.css:4-14]().

**Structural Components:**
*   **The Rail**: A full-bleed horizontal scrolling pattern that escapes the page gutter [site/css/sections.css:190-209]().
*   **Z-Index Scale**: A named hierarchy (Base, Raised, Dropdown, Sticky, Modal) to prevent "z-index wars" [site/css/tokens.css:101-108]().
*   **Shadows**: Subtle depth markers categorized as "Whisper" or "Hairline" depending on the theme.

For details, see [Layout, Space & Structure](#3.4).

---

## Interaction, States & Responsiveness

Hallmark enforces an **8-state discipline** for interactive elements, ensuring that every button, input, and link has defined styles for hover, focus, active, and disabled states. A mandatory `overflow-x: clip` rule is applied to the root to prevent accidental horizontal scrolling on mobile while preserving sticky positioning [site/css/base.css:72-75]().

**Responsive Logic:**
*   **Fluid Scaling**: Use of `clamp()` for typography and gutters to transition smoothly between mobile and desktop [site/css/tokens.css:48-49]().
*   **Hit Targets**: Minimum 44x44px targets for all mobile interactions.
*   **Focus Rings**: Standardized `:focus-visible` styles using `--color-focus` and an offset for high visibility [site/css/base.css:29-33]().

For details, see [Interaction, States & Responsiveness](#3.5).

---

## Component Cookbook & Hero Enrichment

The "Cookbook" is a library of pre-defined component archetypes (H1–H9 heroes, N1–N13 navs, etc.). These are not just visual styles but functional templates that Hallmark selects based on the project's macrostructure.

**Enrichment Tiers:**
*   **Tier A**: Pure CSS art and geometry.
*   **Tier C**: Interactive SVG or canvas-based elements.
*   **Tier E**: Complex Lottie animations or video backgrounds.

For details, see [Component Cookbook & Hero Enrichment](#3.6).

### System Component Architecture
This diagram bridges the visual archetypes to their implementation in the codebase.

**Diagram: Archetype Implementation**
```mermaid
graph LR
    subgraph "Design Language"
        A["'Bento Grid'"]
        B["'Marquee Hero'"]
    end

    subgraph "Code Entities (sections.css / components.css)"
        A --> C[".section--bento"]
        B --> D[".hero--marquee"]
        C --> E[".fig-corners"]
        D --> F[".pulse"]
    end
```
Sources: [site/css/sections.css:23-27](), [site/css/sections.css:190-209]()

---

