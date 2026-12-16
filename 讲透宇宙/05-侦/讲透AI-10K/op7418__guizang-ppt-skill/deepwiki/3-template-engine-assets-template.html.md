<!-- source: DeepWiki mcp.deepwiki.com · repo op7418/guizang-ppt-skill · page 3 Template Engine (assets/template.html) · fetched 2026-11-19 -->

# Template Engine (assets/template.html)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [assets/template.html](assets/template.html)

</details>



The `assets/template.html` file is the core "seed" of the Magazine Web PPT system. It is a standalone, dependency-free HTML file that provides the CSS layout engine, WebGL background system, and JavaScript navigation logic required to render a high-end editorial presentation.

When a new deck is created, this file is copied to the project directory and populated with slide content. It enforces a strict "Electronic Magazine" aesthetic through its internal sub-systems, ensuring visual consistency across all generated decks.

## System Architecture Overview

The template engine is composed of three primary layers that work in orchestration. The following diagram maps the high-level system concepts to their specific code entities within `assets/template.html`.

### System Entity Map
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'Magazine Look'"] 
        B["'Fluid Background'"]
        C["'Slide Deck'"]
    end

    subgraph "Code Entity Space (assets/template.html)"
        A --> L_ENG["CSS Layout Engine"]
        L_ENG --> FRAME[".slide / .frame"]
        L_ENG --> TYPO[".h1-zh / .body-zh / .display"]
        
        B --> W_GL["WebGL Sub-system"]
        W_GL --> C_DARK["canvas#bg-dark"]
        W_GL --> C_LIGHT["canvas#bg-light"]
        W_GL --> B_GL["bootGL()"]
        
        C --> NAV["Navigation JS"]
        NAV --> GO["go(n)"]
        NAV --> WHEEL["wheelAcc / debounce"]
        NAV --> DECK["div#deck"]
    end

    L_ENG -.-> |"Theme Classes"| W_GL
    NAV -.-> |"Update State"| L_ENG
```
**Sources:** [assets/template.html:10-105](), [assets/template.html:150-165](), [assets/template.html:430-500]()

---

## 1. CSS Layout Engine & Grid System

The layout engine uses a "Layout API v2" approach, relying on a set of utility classes to handle complex magazine-style typography and grids. It avoids traditional "PPT boxes" in favor of structured flex and grid containers that respond to the viewport.

*   **The Slide Frame**: Every slide is a `.slide` container that manages padding, flex direction, and background overlays [assets/template.html:43-58]().
*   **Typography Hierarchy**: A rigid set of classes (e.g., `.display-zh`, `.h1-zh`, `.kicker`) defines the "three-level" font system: Serif for titles, Sans-serif for body, and Monospace for metadata [assets/template.html:70-89]().
*   **Grid Ratios**: Layouts are built using predefined grid classes like `.grid-6`, `.split-55`, and `.grid-3` to ensure alignment [assets/template.html:91-99]().
*   **Chrome & Foot**: Standardized regions for slide numbers, titles, and metadata that persist across the deck [assets/template.html:59-65]().

For details, see [CSS Layout Engine & Grid System](#3.1).

**Sources:** [assets/template.html:40-105]()

---

## 2. WebGL Background Sub-system

To achieve the "Fluid/Holographic" aesthetic, the template utilizes two `<canvas>` elements that run fragment shaders in the background.

*   **Dual-Canvas Architecture**: `canvas#bg-dark` and `canvas#bg-light` run separate shaders optimized for the current theme [assets/template.html:33-38]().
*   **Initialization**: The `bootGL()` function initializes the WebGL context and loads the shaders [assets/template.html:150-160]().
*   **Dynamic Opacity**: The background visibility is controlled by the `.hero` class on a slide. Hero slides reduce the overlay opacity to let the WebGL effect "pop," while content slides increase opacity to maintain text legibility [assets/template.html:51-53]().

For details, see [WebGL Background Sub-system](#3.2).

**Sources:** [assets/template.html:33-38](), [assets/template.html:51-57](), [assets/template.html:150-420]()

---

## 3. Navigation & Interaction System

The navigation system transforms a long horizontal `div#deck` into an interactive presentation through JavaScript.

*   **State Management**: The current slide index `idx` is managed by the `go(n)` function, which updates the CSS `transform` on the `#deck` container [assets/template.html:440-460]().
*   **Input Handling**: Supports keyboard (arrows, space, ESC), mouse wheel (with a `wheelAcc` accumulator to prevent over-scrolling), and touch swipes [assets/template.html:470-520]().
*   **Overview Mode**: Triggered by the `ESC` key, this mode uses `cloneNode` to generate a thumbnail index of all slides for rapid jumping [assets/template.html:530-550]().

For details, see [Navigation & Interaction System](#3.3).

### Interaction Flow
```mermaid
sequenceDiagram
    participant User
    participant JS as Navigation JS (go)
    participant DOM as #deck / body
    participant GL as WebGL System

    User->>JS: KeyDown (Right) / Wheel
    JS->>JS: Update idx
    JS->>DOM: Update transform: translateX
    JS->>DOM: Toggle .light-bg on body
    DOM->>GL: Transition opacity (1.2s)
    JS->>DOM: Update Pagination Dots
```
**Sources:** [assets/template.html:430-530](), [assets/template.html:33-38]()

---

## Related Documentation
*   [CSS Layout Engine & Grid System](#3.1)
*   [WebGL Background Sub-system](#3.2)
*   [Navigation & Interaction System](#3.3)
*   [Layout Skeletons (references/layouts.md)](#4.1)

---

