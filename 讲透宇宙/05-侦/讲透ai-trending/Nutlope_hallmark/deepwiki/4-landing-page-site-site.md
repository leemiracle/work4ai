<!-- source: DeepWiki mcp.deepwiki.com · repo Nutlope/hallmark · page 4 Landing Page Site (site/) · fetched 2026-11-19 -->

# Landing Page Site (site/)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [site/css/base.css](site/css/base.css)
- [site/css/components.css](site/css/components.css)
- [site/css/sections.css](site/css/sections.css)
- [site/css/tokens.css](site/css/tokens.css)
- [site/index.html](site/index.html)
- [site/js/main.js](site/js/main.js)

</details>



The `site/` directory contains the marketing and demonstration website for Hallmark. It functions as a high-fidelity Single Page Application (SPA) designed to "dogfood" the design principles encoded in the skill. The site demonstrates Hallmark's core value proposition: generating distinct, high-quality designs from the same content through a robust theme and archetype system [site/js/main.js:125-128]().

### System Architecture Overview

The site architecture is built on a "Logic-in-CSS" philosophy where the DOM structure remains relatively stable while the visual identity and structural layout are driven by the `data-theme` attribute on the `<html>` element [site/index.html:2]().

#### Structural Hierarchy
1.  **Banner**: A sticky global header containing the theme switcher and GitHub star count [site/index.html:104-123]().
2.  **Slots**: Dynamic regions (`.slot--hero`, `.slot--foot`) that are re-populated with different HTML templates whenever the theme changes [site/js/main.js:66-91]().
3.  **Sections**: Static content blocks that use theme-aware CSS to alter their internal layout (e.g., switching from single-column to multi-column) [site/css/sections.css:23-44]().

### Theme Engine & Component Archetypes

The site implements 20 named themes (e.g., `hum`, `specimen`, `riso`, `cobalt`) [site/js/main.js:42-63](). Unlike traditional "skinning," switching a theme in Hallmark triggers a structural transformation through the **Archetype Tuple Map** [site/js/main.js:66-70]().

| Entity | Role | Code Reference |
| :--- | :--- | :--- |
| `THEMES` | Registry of all 20 available design directions. | [site/js/main.js:42-63]() |
| `ARCHETYPES` | Maps each theme to a specific Hero and Footer layout template. | [site/js/main.js:70-91]() |
| `COPY` | Provides theme-specific voice and fixtures (eyebrows, ledes, stats). | [site/js/main.js:135-155]() |
| `applyTheme()` | The primary orchestration function for state updates. | [site/js/main.js:358-382]() |

For technical details on the swap pipeline and keyboard shortcuts, see **[Theme Engine & JavaScript (main.js)](#4.2)**.

### CSS Layering Strategy

The site uses a four-file CSS stack to manage the complexity of 20+ themes without creating a monolithic, unmaintainable stylesheet.

*   **`tokens.css`**: The source of truth for all design variables. It defines the OKLCH color palettes, typography scales, and spacing for every theme [site/css/tokens.css:1-8]().
*   **`base.css`**: Handles the reset, global typography primitives, and standard transitions [site/css/base.css:6-34]().
*   **`sections.css`**: Manages the high-level layout engine, including the "Full-Bleed Rail" and the grid-based section headers [site/css/sections.css:1-20]().
*   **`components.css`**: Contains theme-aware overrides for specific UI elements like the `.banner`, `.wordmark`, and interactive cards [site/css/components.css:1-30]().

For a deep dive into the token taxonomy and layout rules, see **[CSS Architecture (tokens, base, sections, components)](#4.1)**.

### Data Flow: Theme Selection to Render

The following diagram illustrates how a user interaction (like pressing 'T' to shuffle) flows through the system to update the DOM.

**Theme Update Pipeline**
```mermaid
graph TD
    User["User Interaction (Shuffle/Select)"] --> Trigger["main.js Event Listener"]
    Trigger --> State["Update data-theme on html"]
    State --> CSS["tokens.css Variables Swap"]
    State --> Archetype["Lookup ARCHETYPES[theme]"]
    Archetype --> Template["Select <template id='hero-...'>"]
    Template --> Inject["Populate .slot--hero"]
    Inject --> Copy["Interpolate COPY[theme] into DOM"]
    Copy --> Paint["Browser Repaint (with transitions)"]

    subgraph "Code Entities"
        State -- "document.documentElement.dataset.theme" --- [site/js/main.js:364]()
        Archetype -- "ARCHETYPES map" --- [site/js/main.js:70]()
        Copy -- "interpolate() function" --- [site/js/main.js:329]()
    end
```
Sources: [site/js/main.js:329-382](), [site/css/tokens.css:1-15]()

### Archetype Slot System

To demonstrate structural variety, the site uses a `<template>` based slot system. This allows the "Hero" section to transform from a `marquee` (centered, large text) to a `split` (image left, text right) or `letter` (asymmetric editorial) without reloading the page [site/js/main.js:71-90]().

*   **Slot Containers**: Elements marked with `.slot` act as empty vessels for the engine [site/css/sections.css:17-20]().
*   **Entrance Animations**: The system uses a `data-fonts-ready` gate to prevent Flash of Unstyled Text (FOUT) during the initial load [site/index.html:35-51]().

For details on specific hero and footer archetypes, see **[DOM Archetypes & Slot System](#4.3)**.

### Interaction Layer

The site includes several advanced micro-interactions that serve as reference implementations for the Hallmark skill:
*   **Hover-to-Play Video**: Videos render as static frames on desktop but play on hover to reduce visual noise [site/js/main.js:11-37]().
*   **Stale-While-Revalidate GitHub Stars**: Fetches and caches the star count in `localStorage` to avoid API rate limits [site/js/main.js:466-500]().
*   **CSS-Only Toggle Panels**: The "Without/With" comparison section uses hidden radio buttons to avoid JS layout shifts [site/css/sections.css:219-227]().

**Component Interaction Map**
```mermaid
graph LR
    subgraph "Input Handlers"
        KBD["Keyboard Shortcut (T/R)"]
        PICK["Theme Dropdown"]
    end

    subgraph "State Logic (main.js)"
        SWAP["swapArchetypes()"]
        APPLY["applyTheme()"]
        STORE["localStorage.setItem()"]
    end

    subgraph "DOM Targets"
        HERO[".slot--hero"]
        FOOT[".slot--foot"]
        HTML["html[data-theme]"]
    end

    KBD --> APPLY
    PICK --> APPLY
    APPLY --> HTML
    APPLY --> SWAP
    APPLY --> STORE
    SWAP --> HERO
    SWAP --> FOOT
```
Sources: [site/js/main.js:358-450](), [site/index.html:123-135]()

---

