<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 4 Templates, Output & Animation · fetched 2026-11-19 -->

# Templates, Output & Animation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lint-render.py](scripts/lint-render.py)
- [skills/diagram-design/assets/template-dark.html](skills/diagram-design/assets/template-dark.html)
- [skills/diagram-design/assets/template-full.html](skills/diagram-design/assets/template-full.html)
- [skills/diagram-design/assets/template-motion.html](skills/diagram-design/assets/template-motion.html)
- [skills/diagram-design/assets/template-terminal.html](skills/diagram-design/assets/template-terminal.html)
- [skills/diagram-design/assets/template.html](skills/diagram-design/assets/template.html)
- [skills/diagram-design/references/export.md](skills/diagram-design/references/export.md)
- [skills/diagram-design/references/output-spec.md](skills/diagram-design/references/output-spec.md)

</details>



This section provides an overview of the three output variants supported by the `diagram-design` system: **Minimal Light**, **Minimal Dark**, and **Full Editorial**. Each variant is powered by a dedicated HTML template that serves as the foundation for the generated diagram files. The system also introduces an optional animation system for interactive diagrams.

The system uses these templates to ensure that every diagram—regardless of its type—inherits the core visual language, typography, and spacing rules defined in the [Design System](#2).

### Output Variants Overview

The choice of template determines the "frame" in which the SVG diagram resides. While the internal SVG logic for nodes and connections remains consistent across variants, the surrounding HTML structure and CSS variables change to match the target use case.

| Variant | Template File | Primary Use Case |
| :--- | :--- | :--- |
| **Minimal Light** | `assets/template.html` | Standard documentation, clean white-paper feel. |
| **Minimal Dark** | `assets/template-dark.html` | Developer tools, dark-mode IDEs, or high-contrast presentations. |
| **Full Editorial** | `assets/template-full.html` | Deep-dive technical blogs, system overviews with complex annotations. |
| **Terminal** | `assets/template-terminal.html` | Code/output blocks, terminal-style diagrams. |

### System Mapping: From Code to Visuals

The following diagram illustrates how the codebase entities (HTML templates) map to the final rendered output variants.

**Template to Variant Mapping**
```mermaid
graph TD
    subgraph "Code Entity Space (assets/)"
        T1["template.html"]
        T2["template-dark.html"]
        T3["template-full.html"]
        T4["template-terminal.html"]
    end

    subgraph "Natural Language / Output Space"
        V1["Minimal Light Variant"]
        V2["Minimal Dark Variant"]
        V3["Full Editorial Variant"]
        V4["Terminal Variant"]
    end

    T1 --> V1
    T2 --> V2
    T3 --> V3
    T4 --> V4

    style T1 stroke-dasharray: 5 5
    style T2 stroke-dasharray: 5 5
    style T3 stroke-dasharray: 5 5
    style T4 stroke-dasharray: 5 5
```
**Sources:** [skills/diagram-design/assets/template.html:1-100](), [skills/diagram-design/assets/template-dark.html:1-99](), [skills/diagram-design/assets/template-full.html:1-421](), [skills/diagram-design/assets/template-terminal.html:1-188]()

---

## HTML Templates

The core of the output system is a set of base templates located in the `assets/` directory. These templates contain the CSS boilerplate, font imports (Instrument Serif, Geist, Geist Mono), and the SVG `<defs>` required for consistent rendering.

*   **Minimal Templates**: Both `template.html` and `template-dark.html` provide a centered `.frame` for the diagram with a simple eyebrow and title [skills/diagram-design/assets/template.html:31-55](). They define standard SVG markers for arrows (`#arrow`, `#arrow-accent`, `#arrow-link`) and the signature dot-pattern background [skills/diagram-design/assets/template.html:78-88]().
*   **Full Editorial**: The `template-full.html` is significantly more robust. It introduces a `.diagram-container` with a secondary paper color, a grid of `.cards` for summary information, and a footer colophon [skills/diagram-design/assets/template-full.html:70-170]().
*   **Terminal Template**: The `template-terminal.html` provides a specialized dark-themed output with a terminal-style frame, titlebar, and prompt, designed for displaying code or command-line output alongside diagrams [skills/diagram-design/assets/template-terminal.html:42-127]().

For a detailed walkthrough of the template structures and instructions on how to customize them for new diagrams, see [HTML Templates](#4.1).

**Sources:** [skills/diagram-design/assets/template.html:7-18](), [skills/diagram-design/assets/template-dark.html:10-18](), [skills/diagram-design/assets/template-full.html:12-26](), [skills/diagram-design/assets/template-terminal.html:6-10]()

---

## Output Specification: Format, Size, Detail & Audience

Every generated or imported diagram is governed by four "dials" defined in `references/output-spec.md`: **Format**, **Size**, **Detail level**, and **Audience**. These dials determine the final characteristics of the output, from the file type to the level of information presented and the language used.

*   **Format**: Specifies the output file type (e.g., `html`, `svg`, `png`, `html+png`) [skills/diagram-design/references/output-spec.md:17-24](). The `svg` and `png` formats are produced from the `html` output via `scripts/export_svg.py` [skills/diagram-design/references/export.md:33-34]().
*   **Size**: Dictates the SVG `viewBox` dimensions and scales typography, with presets like `doc-inline`, `slide-16x9`, and `social-og` [skills/diagram-design/references/output-spec.md:41-54](). The `min-width` of the SVG is set to the `viewBox` width to prevent the type ramp from scaling down on narrow screens [skills/diagram-design/references/output-spec.md:59-61]().
*   **Detail level**: Controls the complexity of the diagram by setting limits on nodes and edges (e.g., `faithful` for ≤24 nodes, `balanced` for ≤12, `simplified` for ≤7) [skills/diagram-design/references/output-spec.md:88-92](). This includes a "degrade ladder" for systematically reducing complexity when a source diagram exceeds the budget [skills/diagram-design/references/output-spec.md:102-112]().
*   **Audience**: Adjusts the wording and terminology to suit different target audiences (e.g., `engineer`, `mixed`, `executive`) [skills/diagram-design/references/output-spec.md:120-124]().

These dials are crucial for tailoring diagrams to specific contexts and ensuring they remain effective and readable. For a comprehensive reference on these configuration options, see [Output Spec: Format, Size, Detail & Audience](#4.2).

**Sources:** [skills/diagram-design/references/output-spec.md:1-11](), [skills/diagram-design/references/output-spec.md:16-131](), [skills/diagram-design/references/export.md:33-34]()

---

## Animation & Motion

The system supports optional accessible motion for diagrams, enhancing clarity and engagement without compromising static readability. This is primarily managed through `assets/template-motion.html` and `references/animation.md`.

Key aspects of the animation system include:
*   **Motion Modes**: Four modes are supported: `none`, `reveal`, `step`, and `loop`.
*   **Static-First Contract**: Diagrams are designed to be fully understandable even without motion, adhering to a static-first enhancement principle.
*   **DOM Structure**: Motion is controlled via `data-motion-root` and `data-motion-item` attributes in the DOM [skills/diagram-design/assets/template-motion.html:36](), [skills/diagram-design/assets/template-motion.html:55]().
*   **URL Parameter API**: Motion can be controlled via URL parameters like `?motion=static` or `?step=N`.
*   **Accessibility**: Support for `prefers-reduced-motion` ensures a comfortable experience for all users [skills/diagram-design/assets/template-motion.html:158-164]().
*   **Pinned Controller**: A pinned motion controller is a requirement (ADR 0001).
*   **Autoplay Rule**: `reveal` is the only sanctioned autoplay mode (ADR 0003).

For detailed information on implementing and controlling motion in diagrams, see [Animation & Motion](#4.3).

**Sources:** [skills/diagram-design/assets/template-motion.html:36](), [skills/diagram-design/assets/template-motion.html:55](), [skills/diagram-design/assets/template-motion.html:158-164]()

---

## Example Gallery

The repository includes a comprehensive gallery of example HTML files in `assets/` that demonstrate the various diagram types and output variants. This gallery serves as a living reference for the design system and its capabilities.

*   **Extensive Coverage**: The gallery contains examples for all 28 diagram types, each rendered in multiple variants (e.g., light, dark, full editorial), totaling 84+ files. It also includes animated semantic pattern examples like `example-queue-animated.html` and `example-paved-road-animated.html`.
*   **Interactive Index**: The `assets/index.html` file provides an interactive gallery page with type and variant tabs, allowing users to easily browse and compare different diagram outputs.
*   **Reference Implementation**: These examples illustrate how the reference specifications (e.g., `output-spec.md`) are applied in practice.
*   **Skin Baseline Exemption**: Older examples may have exemptions from the latest skin baselines.

For a full catalog of the available examples and details on the gallery's architecture, see [Example Gallery](#4.4).

**Sources:** No new sources provided for this section.

---

## Template Relationship Diagram

The following diagram shows how the templates utilize shared CSS variables and SVG definitions to maintain consistency across the different output formats.

**Shared Infrastructure across Templates**
```mermaid
graph LR
    subgraph "Shared CSS Variables"
        P["--color-paper"]
        I["--color-ink"]
        A["--color-accent"]
        M["--color-muted"]
    end

    subgraph "SVG Definitions (defs)"
        D["pattern #dots"]
        M1["marker #arrow"]
        M2["marker #arrow-accent"]
        M3["marker #arrow-link"]
    end

    subgraph "Templates"
        TL["template.html"]
        TD["template-dark.html"]
        TF["template-full.html"]
        TT["template-terminal.html"]
    end

    P & I & A & M --> TL & TD & TF & TT
    D & M1 & M2 & M3 --> TL & TD & TF & TT
```
**Sources:** [skills/diagram-design/assets/template.html:10-18](), [skills/diagram-design/assets/template.html:78-88](), [skills/diagram-design/assets/template-full.html:12-26](), [skills/diagram-design/assets/template-full.html:191-200](), [skills/diagram-design/assets/template-dark.html:10-18](), [skills/diagram-design/assets/template-dark.html:78-88](), [skills/diagram-design/assets/template-terminal.html:19-30](), [skills/diagram-design/assets/template-terminal.html:149-170]()

---

