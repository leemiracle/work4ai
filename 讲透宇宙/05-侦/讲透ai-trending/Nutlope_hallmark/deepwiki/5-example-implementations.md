<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 5 Example Implementations · fetched 2026-11-19 -->

# Example Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/examples/cobalt-01/index.html](site/examples/cobalt-01/index.html)
- [site/examples/garden-01/index.html](site/examples/garden-01/index.html)
- [site/examples/hum-07/index.html](site/examples/hum-07/index.html)
- [site/examples/hum-07/script.js](site/examples/hum-07/script.js)
- [site/examples/hum-07/styles.css](site/examples/hum-07/styles.css)
- [site/examples/hum-07/tokens.css](site/examples/hum-07/tokens.css)
- [site/examples/scroll-demos.json](site/examples/scroll-demos.json)

</details>



This page provides an overview of the standalone reference implementations and theme demos located in the `site/examples/` directory. These examples serve as the "ground truth" for the Hallmark design system, demonstrating how catalog themes and custom design paths manifest in production-ready code. They are also used as the source material for the Remotion-based scroll-capture pipeline that generates the video previews seen on the Hallmark landing page.

## Overview of the Example Gallery

The `site/examples/` directory contains two distinct categories of implementations:
1.  **Catalog Themes**: Standardized implementations of the 20 named Hallmark themes (e.g., Garden, Cobalt, Hum).
2.  **Custom Themes**: "Made-to-measure" examples that demonstrate the system's flexibility beyond the standard catalog.

Each example is a self-contained project following a strict three-file architecture:
*   `index.html`: The semantic structure and [Macrostructures](#2.3) definition.
*   `tokens.css`: The theme-specific variables (Paper, Ink, Accent, Typography).
*   `styles.css`: The layout logic and structural fingerprints.
*   `script.js`: Optional interaction logic (e.g., scroll-morphing navs).

### Implementation Workflow

```mermaid
graph TD
    subgraph "Source Space"
        A["index.html (Macrostructure)"]
        B["tokens.css (Theme Tokens)"]
        C["styles.css (Structural Fingerprint)"]
    end

    subgraph "Remotion Capture Pipeline"
        D["scroll-demos.json"] --> E["Remotion Composition"]
        E --> F["Puppeteer Headless Browser"]
        F --> G[".mp4 Scroll Preview"]
    end

    A & B & C --> D
    G --> H["site/_tests/_thumbs/"]
```
Sources: [site/examples/scroll-demos.json:1-17]()

---

## Reference Implementation: Hum-07

The `hum-07` example (Bubble) is a canonical reference for the **Narrative Workflow** macrostructure. It demonstrates the use of a multi-accent palette on a cream background, featuring the `N10` floating-on-scroll morphing navigation.

### Key Technical Entities
| Entity | Role | Code Pointer |
| :--- | :--- | :--- |
| `data-theme="hum"` | Single source of truth for CSS variable swaps. | [site/examples/hum-07/index.html:2-2]() |
| `.nav.is-floating` | Class toggled via JS to morph the header into a pill. | [site/examples/hum-07/script.js:11-11]() |
| `--color-mint` | The lead accent carrying primary CTAs. | [site/examples/hum-07/tokens.css:30-31]() |
| `.stage` | IntersectionObserver-tracked elements for scroll reveals. | [site/examples/hum-07/script.js:52-56]() |

Sources: [site/examples/hum-07/index.html:1-36](), [site/examples/hum-07/tokens.css:11-43](), [site/examples/hum-07/script.js:5-18]()

---

## Capture Pipeline (scroll-demos.json)

The `scroll-demos.json` file acts as the manifest for automated visual validation and marketing asset generation. It defines the viewport, frames per second (FPS), and duration for each demo to be processed by Remotion.

| Slug | Group | Theme | Purpose |
| :--- | :--- | :--- | :--- |
| `cobalt-01` | theme | Cobalt | Content extraction API (Distil) |
| `hum-07` | theme | Hum | Guided sourdough app (Bubble) |
| `custom-03` | custom | N/A | Tea menu as a periodic table |

Sources: [site/examples/scroll-demos.json:5-16]()

---

## Sub-Topic Detail

### Catalog Theme Examples
These examples demonstrate the standard Hallmark themes applied to specific briefs. They validate the "Paper Band" classification and ensure that themes like `Garden` (Newspaper/Editorial) or `Cobalt` (Developer/Modern) maintain their distinct visual fingerprints when implemented from scratch.
For details, see [Catalog Theme Examples](#5.1).

### Custom Theme Examples
The `custom-01` through `custom-05` examples showcase the "made-to-measure" path. These bypass the standard theme catalog to create unique identities, such as the `custom-01` letterpress poem or the `custom-04` repair-café manifesto. These are governed by the `anti-patterns.md` ruleset to ensure they remain "Hallmark-quality" despite their unique styles.
For details, see [Custom Theme Examples](#5.2).

---

## Code Entity Map

The following diagram bridges the high-level design concepts to the specific file entities found in the examples.

```mermaid
graph LR
    subgraph "Natural Language (Design Intent)"
        Direction1["'A clean dev-tool API page'"]
        Direction2["'A rustic, editorial honey shop'"]
    end

    subgraph "Code Entity Space (site/examples/)"
        direction LR
        Entity1["cobalt-01/index.html"]
        Entity2["garden-01/index.html"]
        
        Token1["cobalt-01/tokens.css"]
        Token2["garden-01/tokens.css"]
        
        Style1["cobalt-01/styles.css"]
        Style2["garden-01/styles.css"]
    end

    Direction1 --> Entity1
    Direction1 --> Token1
    Direction1 --> Style1

    Direction2 --> Entity2
    Direction2 --> Token2
    Direction2 --> Style2
```
Sources: [site/examples/cobalt-01/index.html:1-16](), [site/examples/garden-01/index.html:1-15]()

---

