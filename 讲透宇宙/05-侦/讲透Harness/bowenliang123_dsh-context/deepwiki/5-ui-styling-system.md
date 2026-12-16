<!-- source: DeepWiki mcp.deepwiki.com · repo bowenliang123/dsh-context · page 5 UI Styling System · fetched 2026-11-13 -->

# UI Styling System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/client/styles/base.css](src/client/styles/base.css)
- [src/client/styles/browser.css](src/client/styles/browser.css)
- [src/client/styles/detailSections.css](src/client/styles/detailSections.css)
- [src/client/styles/fileCard.css](src/client/styles/fileCard.css)
- [src/client/styles/jump.css](src/client/styles/jump.css)
- [src/client/styles/settings.css](src/client/styles/settings.css)
- [src/client/styles/stats.css](src/client/styles/stats.css)

</details>



The `dsh-context` styling system is built on a modular CSS architecture designed for high-density information display within the DeepSeek Harness (DSH) ecosystem. It employs a strict `.lc-*` (Logical Context) namespace to prevent collisions with the host environment and utilizes a custom injection pipeline to deliver styles alongside the client-side bundle.

## Architecture Overview

The styling system is divided into a shared base layer and specialized component stylesheets. This hierarchy ensures consistent chrome (cards, toggles, tooltips) while allowing complex visualizations like the Trend Chart or Agent Graph to maintain isolated layout logic.

### Namespace and Variables
All styles use the `lc-` prefix for classes [src/client/styles/base.css:9-15](). The system relies heavily on `dsw-alias-*` CSS variables provided by the DSH host environment to maintain theme compatibility (e.g., `--dsw-alias-bg-layer-1`, `--dsw-alias-border-l2`) [src/client/styles/base.css:11-15]().

### CSS Injection Pipeline
Styles are managed via the `tsdown` build pipeline. During the build process, CSS files are bundled and prepared for injection into the browser DOM when the plugin initializes. The loading order is significant: `base.css` is imported first to establish shared definitions, followed by component-specific sheets that may override or refine these styles [src/client/styles/base.css:1-8]().

## System Mapping

The following diagrams bridge the gap between visual layout concepts and the underlying CSS entities.

### Layout Anatomy Mapping
"How visual containers map to CSS classes"

```mermaid
graph TD
    subgraph "Natural Language Space"
        ROOT["Plugin Root Container"]
        CARD["Information Card"]
        GRID["Responsive Column Grid"]
        TOGGLE["Segmented Control"]
        TIP["Floating Tooltip"]
    end

    subgraph "Code Entity Space (.lc-* Namespace)"
        LC_ROOT[".lc-root"]
        LC_CARD[".lc-card"]
        LC_COLS[".lc-cols / .lc-col"]
        LC_GRAN[".lc-gran / .lc-gran-btn"]
        LC_TIP[".lc-tip"]
    end

    ROOT --> LC_ROOT
    CARD --> LC_CARD
    GRID --> LC_COLS
    TOGGLE --> LC_GRAN
    TIP --> LC_TIP
```
**Sources:** [src/client/styles/base.css:9-33]()

### Component Style Distribution
"Association of UI modules with their specific stylesheets"

```mermaid
graph LR
    subgraph "UI Modules"
        TC["Trend Chart"]
        CB["Context Browser"]
        FC["File Activity Card"]
        RD["Request Detail"]
        ST["Stats & Totals"]
    end

    subgraph "CSS Entities"
        TCCSS["trendChart.css"]
        BRCSS["browser.css"]
        FCCSS["fileCard.css"]
        REQCSS["requestDetail.css"]
        STCSS["stats.css"]
    end

    TC --- TCCSS
    CB --- BRCSS
    FC --- FCCSS
    RD --- REQCSS
    ST --- STCSS
```
**Sources:** [src/client/styles/stats.css:1-10](), [src/client/styles/fileCard.css:1-5](), [src/client/styles/browser.css:1-5]()

## Core Subsystems

### 1. Base Layout and Card System
The foundation of the UI is the `.lc-root` container, which manages padding and scroll behavior [src/client/styles/base.css:9](). Content is organized into `.lc-card` units that use a standardized border and radius [src/client/styles/base.css:15](). 

Key layout features include:
*   **Column Grid:** Uses `.lc-cols` and `.lc-col` to create flexible, wrapping layouts [src/client/styles/base.css:38-41]().
*   **Responsive Reflow:** Employs CSS Container Queries (`container: lc-head-card / inline-size`) to adjust internal card layouts based on available width rather than just viewport size [src/client/styles/base.css:52-59]().
*   **Composer Suppression:** A specific rule using `:has()` selectors to hide the chat composer when the Context view is active, ensuring the plugin owns the full interaction space [src/client/styles/base.css:70]().

For details, see [Base Layout and Card System](#5.1).

### 2. Component-Specific Stylesheets
Each major functional area has a dedicated stylesheet to handle its unique visualization requirements:

*   **Stats & Donut Charts:** `stats.css` defines the 2x4 grid for token/event counts and the interactive donut legend with hover-syncing between the chart and the list [src/client/styles/stats.css:7-16, 49-54]().
*   **Context Browser:** `browser.css` manages the accordion-style category rows, disclosure chevrons, and the token delta pills [src/client/styles/browser.css:10-14, 24-36]().
*   **File Activity:** `fileCard.css` handles the specialized "purpose" badges (read/write/search) and the hierarchical tree-guide rail for operation logs [src/client/styles/fileCard.css:32-37, 49-51]().
*   **Detail Sections:** `detailSections.css` provides styling for tool-call schemas, argument tables, and Markdown overrides to ensure high-density text remains readable [src/client/styles/detailSections.css:3-9, 30-36]().

For details, see [Component-Specific Stylesheets](#5.2).

## Technical Constraints
*   **Color Usage:** The system avoids hardcoded hex colors, preferring `color-mix` with brand variables (e.g., `color-mix(in srgb, var(--dsw-alias-brand-primary) 14%, transparent)`) to maintain legibility in both light and dark modes [src/client/styles/fileCard.css:35-37]().
*   **Transitions:** Standardized transitions use `--ds-transition-duration` and `--ds-ease-in-out` for consistent UI feel [src/client/styles/base.css:24, 33]().

---

**Sources:**
*   [src/client/styles/base.css:1-70]()
*   [src/client/styles/stats.css:1-80]()
*   [src/client/styles/fileCard.css:1-57]()
*   [src/client/styles/browser.css:1-57]()
*   [src/client/styles/detailSections.css:1-65]()
*   [src/client/styles/jump.css:1-5]()
*   [src/client/styles/settings.css:1-17]()

---

