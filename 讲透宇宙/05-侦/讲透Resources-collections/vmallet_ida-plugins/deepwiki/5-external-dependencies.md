<!-- source: DeepWiki mcp.deepwiki.com · repo vmallet/ida-plugins · page 5 External Dependencies · fetched 2026-11-16 -->

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lib/DEPENDENCIES.md](lib/DEPENDENCIES.md)
- [lib/tabulator.min.css](lib/tabulator.min.css)
- [lib/tabulator.min.js](lib/tabulator.min.js)

</details>



This document covers the third-party libraries and external dependencies used by the ida-plugins repository system. These dependencies primarily support the interactive web interface hosted on GitHub Pages, providing table functionality, DOM manipulation, and date formatting capabilities.

For information about how these dependencies are integrated into the interactive web interface, see [Interactive Web Interface](#3.1). For styling and theming systems that work with these libraries, see [Styling and Themes](#5.3).

## Overview

The ida-plugins system relies on three core external JavaScript libraries to power its interactive web interface. These dependencies are stored in the `lib/` directory and provide essential functionality for the GitHub Pages hosted plugin browser.

## Dependency Architecture

```mermaid
graph TB
    subgraph "External Dependencies"
        TAB["tabulator.min.js<br/>tabulator.min.css<br/>tabulator_midnight.min.css"]
        JQ["jquery-3.6.0.slim.min.js"]
        MOM["moment.min.js"]
    end
    
    subgraph "Application Layer"
        MAIN["main.js<br/>Application Logic"]
        HTML["index.html<br/>Page Structure"]
    end
    
    subgraph "Core Functionality"
        TABLE["Interactive Table<br/>Filtering & Sorting"]
        DOM["DOM Manipulation<br/>Event Handling"]
        DATE["Date Formatting<br/>Relative Time Display"]
    end
    
    TAB --> TABLE
    JQ --> DOM
    MOM --> DATE
    
    TABLE --> MAIN
    DOM --> MAIN
    DATE --> MAIN
    
    MAIN --> HTML
    
    style TAB fill:#e1f5fe
    style JQ fill:#e8f5e8
    style MOM fill:#fff3e0
```

Sources: [lib/DEPENDENCIES.md:1-20](), [lib/tabulator.min.js:1-2](), [lib/tabulator.min.css:1-2]()

## Integration Points

The external dependencies integrate with the system through specific loading patterns and initialization sequences in the interactive web interface.

```mermaid
flowchart LR
    subgraph "Dependency Loading"
        A["index.html<br/>Script Tags"]
        B["lib/jquery-3.6.0.slim.min.js"]
        C["lib/moment.min.js"] 
        D["lib/tabulator.min.js"]
        E["lib/tabulator.min.css"]
    end
    
    subgraph "Initialization"
        F["main.js<br/>$(document).ready()"]
        G["new Tabulator()"]
        H["moment().format()"]
    end
    
    subgraph "Runtime Functions"
        I["Table Rendering"]
        J["Data Filtering"]
        K["Date Processing"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    
    B --> F
    C --> H
    D --> G
    
    F --> I
    G --> J
    H --> K
```

Sources: [lib/DEPENDENCIES.md:3-19]()

## Core Dependencies

### Tabulator (v5.1.8)
Primary table library providing interactive data grid functionality with advanced filtering, sorting, and rendering capabilities.

**Files:**
- `tabulator.min.js` - Core JavaScript library
- `tabulator.min.css` - Base styling
- `tabulator_midnight.min.css` - Dark theme variant

**License:** MIT
**Repository:** [olifolkerd/tabulator](https://github.com/olifolkerd/tabulator)
**Commit:** 28180b8

### jQuery (v3.6.0)
DOM manipulation and event handling library used for application initialization and utility functions.

**Files:**
- `jquery-3.6.0.slim.min.js` - Slim build without AJAX components

**License:** MIT
**Repository:** [jquery/jquery](https://github.com/jquery/jquery)

### moment.js (v2.9.3)
Date and time manipulation library for formatting timestamps and relative date displays.

**Files:**
- `moment.min.js` - Core library

**License:** MIT
**Repository:** [moment/moment](https://github.com/moment/moment)
**Commit:** 57c9062

Sources: [lib/DEPENDENCIES.md:3-19]()

## File Organization

| Library | File Path | Purpose | Size |
|---------|-----------|---------|------|
| Tabulator | `lib/tabulator.min.js` | Core table functionality | ~284KB |
| Tabulator | `lib/tabulator.min.css` | Base table styling | ~32KB |
| Tabulator | `lib/tabulator_midnight.min.css` | Dark theme styling | ~32KB |
| jQuery | `lib/jquery-3.6.0.slim.min.js` | DOM manipulation | ~85KB |
| moment.js | `lib/moment.min.js` | Date formatting | ~52KB |

Sources: [lib/DEPENDENCIES.md:6-13](), [lib/DEPENDENCIES.md:15-19]()

---

