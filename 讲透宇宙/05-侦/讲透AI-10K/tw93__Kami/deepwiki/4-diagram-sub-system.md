<!-- source: DeepWiki mcp.deepwiki.com · repo tw93/Kami · page 4 Diagram Sub-system · fetched 2026-11-19 -->

# Diagram Sub-system

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [assets/diagrams/architecture.html](assets/diagrams/architecture.html)
- [references/diagrams.md](references/diagrams.md)
- [references/writing.md](references/writing.md)

</details>



The Kami diagram sub-system is a minimalist, inline-SVG approach to technical visualization. It deliberately avoids heavy JavaScript libraries like Mermaid.js or D3 in favor of raw, semantic SVG blocks that inherit the document's design tokens (Parchment, Ink-Blue, and Warm Grays) [[references/diagrams.md:3-5]]().

This system provides a standardized set of diagram archetypes designed to enhance long-form technical documents, portfolios, and slide decks without introducing a second design language [[references/diagrams.md:3-3]]().

### Diagram Architecture Overview

The sub-system bridges the gap between natural language descriptions and structured visual logic by providing templates that map directly to the design system's CSS variables.

**System Logic Bridge**
```mermaid
graph TD
  subgraph "Natural Language Space"
    [writing.md] --> |"Claim Paragraph"| [LogicSelection]
    [LogicSelection] --> |"Focal Rule"| [VisualFocal]
  end

  subgraph "Code Entity Space"
    [VisualFocal] --> |"Embed SVG"| [architecture.html]
    [VisualFocal] --> |"Embed SVG"| [flowchart.html]
    [VisualFocal] --> |"Embed SVG"| [quadrant.html]
  end

  [architecture.html] --> |"figure/figcaption"| [long-doc.html]
  [flowchart.html] --> |"figure/figcaption"| [portfolio.html]
```
Sources: [[references/diagrams.md:11-15]](), [[references/diagrams.md:52-60]](), [[references/writing.md:86-88]]()

---

## Core Principles

### 1. Complexity Budget
Kami enforces a **target density of 4/10**. Diagrams are intended to be technically complete but immediately readable without a legend [[references/diagrams.md:41-42]]().
- **Node Limit**: If a diagram exceeds 9 nodes, it must be split into two separate figures [[references/diagrams.md:44-44]]().
- **Focal Rule**: Exactly 1–2 elements should use the focal brand colors (`#1B365D` stroke and `#EEF2F7` fill). All other elements must remain neutral [[references/diagrams.md:49-50]]().

### 2. Implementation Strategy
Every diagram is a **self-contained HTML + inline SVG** block [[references/diagrams.md:5-5]](). 
- **No Build Step**: Diagrams are edited directly in the SVG code.
- **Embedding**: Users extract only the `<svg>` block from the template and wrap it in a `<figure>` element within the target document [[references/diagrams.md:59-69]]().

Sources: [[references/diagrams.md:40-51]](), [[references/diagrams.md:59-69]]()

---

## Diagram Types

Kami supports 14 diagram types, though Architecture, Flowchart, and Quadrant serve as the primary structural primitives [[references/diagrams.md:11-26]]().

| Type | Purpose | Code Template |
| :--- | :--- | :--- |
| **Architecture** | System components and connections | `assets/diagrams/architecture.html` |
| **Flowchart** | Decision branches and logic | `assets/diagrams/flowchart.html` |
| **Quadrant** | Two-axis positioning and prioritization | `assets/diagrams/quadrant.html` |

For a guide on choosing the right format and applying the Focal Rule, see [Diagram Types & Selection Guide (#4.1)]().

**Code Entity Relationship**
```mermaid
graph LR
  subgraph "Diagram Templates"
    [architecture.html]
    [flowchart.html]
    [quadrant.html]
  end

  subgraph "Design Tokens"
    [tokens.json] --> |"Fill/Stroke"| [architecture.html]
    [tokens.json] --> |"Typography"| [flowchart.html]
  end

  [architecture.html] --> |"rect/text"| [SVG_ViewBox]
  [flowchart.html] --> |"path/polygon"| [SVG_ViewBox]
```
Sources: [[references/diagrams.md:11-15]](), [[assets/diagrams/architecture.html:15-28]](), [[assets/diagrams/flowchart.html:15-28]]()

---

## Geometry & Embedding Pipeline

The system relies on strict geometric rules to avoid "AI-slop" (the appearance of imprecise, machine-generated layouts).

- **The 4-Divisible Rule**: All coordinates, widths, and gaps must be divisible by 4 [[references/diagrams.md:78-78]]().
- **Standardized Nodes**: Nodes are restricted to specific widths (128, 144, or 160) and heights (32 for pills, 64 for standard blocks) [[references/diagrams.md:79-80]]().
- **Arrow Construction**: Kami uses manual chevron paths (`M2 1 L8 5 L2 9`) instead of SVG markers, as WeasyPrint does not support `orient="auto"` for markers [[references/diagrams.md:86-86]]().

For detailed technical specifications on Q-curve construction, node tiers, and the WeasyPrint pipeline, see [SVG Geometry Rules & Embedding Pipeline (#4.2)]().

Sources: [[references/diagrams.md:74-86]]()

---

