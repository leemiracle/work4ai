<!-- source: DeepWiki mcp.deepwiki.com · repo cathrynlavery/diagram-design · page 2 Design System · fetched 2026-11-19 -->

# Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lint-skin.py](scripts/lint-skin.py)
- [scripts/test-lint-a11y.py](scripts/test-lint-a11y.py)
- [scripts/verify-geometry.py](scripts/verify-geometry.py)
- [skills/diagram-design/references/layout-budget.md](skills/diagram-design/references/layout-budget.md)
- [skills/diagram-design/references/primitives-core.md](skills/diagram-design/references/primitives-core.md)
- [skills/diagram-design/references/style-guide.md](skills/diagram-design/references/style-guide.md)

</details>



The `diagram-design` system is built on a shared visual language that ensures consistency across all 42 supported visual types [SKILL.md:3](). It moves away from "AI slop" aesthetics—such as neon glows and generic monospace fonts—in favor of a refined, editorial style characterized by confident restraint and semantic clarity [SKILL.md:35-40]().

The system is designed to be **skinnable**. All diagrams inherit their visual properties from a single source of truth, allowing for rapid brand alignment without modifying the underlying diagram logic [references/style-guide.md:3-5]().

## Semantic Tokens

Rather than using hardcoded hex values, the codebase utilizes **semantic roles**. This abstraction allows the entire system to switch between light and dark modes or adopt new brand identities by simply updating the token definitions in `references/style-guide.md` [references/style-guide.md:3-5](). For details, see [Style Guide & Tokens](#2.1).

### Color Palette
The default palette uses a cool editorial base—white-smoke paper, jet-black ink, and atomic-tangerine accent [references/style-guide.md:5]().

| Role | Purpose | Default (Light) | Default (Dark) |
| :--- | :--- | :--- | :--- |
| `paper` | Page background, default node fill | `#f5f5f5` | `#2d3142` |
| `ink` | Primary text, primary stroke | `#2d3142` | `#f5f5f5` |
| `muted` | Secondary text, default arrow stroke | `#4f5d75` | `#bfc0c0` |
| `accent` | Focal points (limit 1–2 per diagram) | `#eb6c36` | `#f08a59` |
| `rule` | Hairline borders | `rgba(45,49,66,0.12)` | `rgba(245,245,245,0.12)` |

Sources: [references/style-guide.md:17-29]()

### Typography Hierarchy
The system uses a strict three-family font stack to distinguish between editorial, structural, and technical content [references/style-guide.md:72-82]().

*   **Instrument Serif**: Used for page titles (`title`) and editorial asides (`callout`).
*   **Geist (Sans)**: Used for primary human-readable labels (`node-name`).
*   **Geist Mono**: Reserved strictly for technical metadata like ports, protocols, URLs, and field types (`sublabel`, `eyebrow`, `arrow-label`) [references/style-guide.md:78-81]().

Sources: [references/style-guide.md:72-81]()

## System Architecture: From Tokens to SVG

The following diagram illustrates how the `SKILL.md` orchestrator uses the `style-guide.md` to drive the visual rendering of SVG primitives.

**Design System Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Prompt"]
        StyleIntent["Brand/Style Intent"]
    end

    subgraph "Code Entity Space"
        SKILL["SKILL.md (Orchestrator)"]
        StyleGuide["references/style-guide.md (Tokens)"]
        Onboarding["references/onboarding.md (Logic)"]
        
        subgraph "SVG Primitives"
            NodeBox["Node treatment (focal/backend/store)"]
            Arrows["Arrow Markers (default/accent/link)"]
            Terminal["primitive-terminal.md (Opt-in)"]
        end
    end

    UserPrompt --> SKILL
    StyleIntent --> Onboarding
    Onboarding -->|"writes tokens"| StyleGuide
    StyleGuide -->|"provides roles"| SKILL
    SKILL -->|"applies styles"| NodeBox
    SKILL -->|"applies styles"| Arrows
    SKILL -->|"applies styles"| Terminal
```
Sources: [SKILL.md:13-14](), [references/style-guide.md:1-7](), [references/onboarding.md:1-5]()

## Core Constraints

To maintain high visual quality, the design system enforces several "hard rules":
*   **The 4px Grid**: Every coordinate, size, and gap must be divisible by 4 [references/layout-budget.md:9]().
*   **Focal Rule**: The `accent` color is an editorial tool, not a status flag. It should be applied to a maximum of 1–2 elements per diagram [SKILL.md:43]().
*   **Density Limit**: Target a density of 4/10. If a diagram exceeds 9 nodes, it should likely be split into multiple views [SKILL.md:46-47]().
*   **Deletion Preference**: The schematic isn't done when everything is added; it's done when nothing can be removed [SKILL.md:44]().

Sources: [references/layout-budget.md:9](), [SKILL.md:43-47]()

## Component Relationships

The design system is implemented through a series of specialized reference files.

**Component Hierarchy**
```mermaid
graph BT
    subgraph "Visual Implementation"
        PR["references/primitives-core.md"]
        AN["references/primitive-annotation.md"]
        SK["references/primitive-sketchy.md"]
        TM["references/primitive-terminal.md"]
    end

    subgraph "Core Configuration"
        SG["references/style-guide.md"]
        OB["references/onboarding.md"]
        IC["references/primitive-icons.md"]
    end

    PR --> SG
    AN --> SG
    SK --> SG
    TM --> SG
    OB --> SG
    IC --> SG
```
Sources: [references/style-guide.md:3-5](), [references/onboarding.md:1-5](), [references/primitive-icons.md:1-5](), [references/primitives-core.md:1-5]()

## Detailed Documentation

The design system is further detailed in the following child pages:

*   **[Style Guide & Tokens](#2.1)**: Deep dive into semantic color roles (paper, ink, muted, accent, link, rule), series palette, terminal skin, light/dark defaults and the inversion rule, typography families and localized Noto fallbacks, stroke widths, radii, and customization constraints. This is primarily informed by `references/style-guide.md` [references/style-guide.md:1-198]().
*   **[Brand Onboarding & Profiles](#2.2)**: Instructions for skinning the skill to a brand via `references/onboarding.md` (URL-to-tokens pipeline, confidence flags, WCAG checks, failure modes) and persisting skins with named client profiles (`references/profiles.md`, `commands/profile.md`, ADR 0006 marker-first resolution).
*   **[SVG Primitives & Layout Rules](#2.3)**: Technical specifications for the universal building blocks from `references/primitives-core.md` and `layout-budget.md`: dot background, arrow markers, node box layers, label masking, legend strip, type ramp, 4px grid, complexity budgets, orthogonal connectors, fan attach points, z-order, and the full-editorial page layout. The `scripts/verify-geometry.py` script enforces rules like "A label mask must not overlap a node drawn after it" [scripts/verify-geometry.py:76]().
*   **[Optional Primitives: Annotations, Sketchy Filter & Terminal](#2.4)**: Documentation for the three optional visual primitives: annotation callouts, the `feTurbulence`/`feDisplacementMap` sketchy filter (filter shapes not text), and the terminal window primitive used by `loop-terminal` and similar examples.
*   **[Icon Library](#2.5)**: Reference for the primitive icon set for IT and cloud diagrams: build pipeline (`scripts/build-icons.py`), vendor sources and cache (`scripts/vendor/icons`), normalization (`currentColor`, stroked vs filled), generated artifacts (`assets/icons.html`, `references/primitive-icons.md`), and attribution.

---

