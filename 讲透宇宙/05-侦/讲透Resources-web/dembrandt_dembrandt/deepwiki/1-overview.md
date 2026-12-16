<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 1 Overview · fetched 2026-11-16 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)
- [showcase.png](showcase.png)

</details>



This document provides a high-level introduction to Dembrandt, explaining what it is, what problems it solves, and how its core systems work together. For installation and basic usage, see [Getting Started](#2). For detailed architecture documentation, see [Architecture](#3). For information about specific extraction capabilities, see [Design Token Extraction](#4).

## Purpose and Scope

This page covers:
- What Dembrandt is and the problem it solves
- Core capabilities and design token types extracted
- High-level system architecture and data flow
- Technology stack and key dependencies
- Entry points and main code entities

## What is Dembrandt?

Dembrandt is a command-line tool that extracts design tokens and brand assets from any website by analyzing its rendered DOM and computed styles. It uses browser automation to load pages, execute JavaScript, and extract actionable design system information that can be used for brand audits, competitive analysis, design system documentation, or reverse engineering.

**Primary Use Cases:**
- Brand audits and competitive analysis
- Design system documentation and token extraction
- Multi-site brand consolidation
- Reverse engineering design systems from production sites

**Core Value Proposition:** One command (`npx dembrandt <url>`) extracts colors, typography, spacing, components, and other design tokens in seconds without requiring access to source code or design files.

Sources: [README.md:7-8](), [README.md:46-51](), [package.json:4]()

## Design Tokens Extracted

Dembrandt extracts the following categories of design tokens from target websites:

| Token Category | Extracted Elements | Confidence Scoring |
|----------------|-------------------|-------------------|
| **Colors** | Semantic colors, color palettes, CSS variables | High/Medium/Low based on context |
| **Typography** | Font families, sizes, weights, line heights, sources | Context-based detection |
| **Spacing** | Margin/padding scales, consistent patterns | Usage frequency analysis |
| **Borders** | Border radius, widths, styles, colors | Component-level extraction |
| **Shadows** | Box shadows, text shadows | Pattern detection |
| **Components** | Buttons (all states), inputs (all types), links | Interactive state extraction |
| **Breakpoints** | Responsive viewport thresholds | Media query analysis |
| **Metadata** | Logos, favicons, icon systems, frameworks | Asset detection |

Sources: [README.md:21-30]()

## System Architecture

The following diagram shows Dembrandt's primary code entities and how they interact:

```mermaid
graph TB
    User[User] -->|"CLI command"| IndexJS["index.js<br/>(CLI Entry Point)"]
    
    IndexJS -->|"parses arguments"| Commander["commander library<br/>(Argument Parser)"]
    IndexJS -->|"launches browser"| PlaywrightCore["playwright-core<br/>(Browser Automation)"]
    IndexJS -->|"orchestrates"| LibExtractors["lib/extractors.js<br/>(Extraction Functions)"]
    IndexJS -->|"displays results"| LibDisplay["lib/display.js<br/>(Terminal Output)"]
    
    PlaywrightCore -->|"controls"| ChromiumBrowser["@playwright/browser-chromium<br/>(Chromium Binary)"]
    
    LibExtractors -->|"executes in browser"| ExtractorFunctions["Extractor Functions:<br/>extractColors()<br/>extractTypography()<br/>extractSpacing()<br/>extractBorders()<br/>extractShadows()<br/>extractButtons()<br/>extractInputs()<br/>extractLinks()<br/>extractBreakpoints()<br/>extractLogo()<br/>detectFrameworks()<br/>detectIconSystem()"]
    
    ExtractorFunctions -->|"analyzes"| WebsiteDOM["Target Website DOM<br/>(Computed Styles)"]
    
    ExtractorFunctions -->|"returns"| DesignTokens["Design Tokens<br/>(JSON Object)"]
    
    DesignTokens -->|"formatted by"| LibDisplay
    DesignTokens -->|"optionally saved"| OutputFiles["output/<domain>/<timestamp>.json"]
    
    LibDisplay -->|"uses"| Chalk["chalk<br/>(Terminal Colors)"]
    LibDisplay -->|"uses"| Ora["ora<br/>(Progress Spinners)"]
    
    LibDisplay -->|"outputs to"| Terminal["Terminal<br/>(stdout)"]
```

**Key Code Entities:**

- **`index.js`** - Primary entry point and orchestration layer. Handles CLI argument parsing, browser lifecycle management, and coordinates all extraction operations. [index.js:1-end]()

- **`lib/extractors.js`** - Core extraction engine containing 12+ specialized extraction functions. Each function targets a specific design token category. [lib/extractors.js:1-end]()

- **`lib/display.js`** - Terminal output formatting layer. Transforms extracted design tokens into human-readable terminal output with color swatches, tree structures, and clickable links. [lib/display.js:1-end]()

Sources: [README.md:53-67](), [package.json:10-12](), [package.json:39-44]()

## Extraction Workflow

The following diagram illustrates the data transformation pipeline from URL input to design token output:

```mermaid
flowchart LR
    A["User invokes:<br/>dembrandt bmw.de"] --> B["index.js<br/>main()"]
    
    B --> C["commander<br/>program.parse()"]
    C --> D["Browser Launch<br/>playwright.chromium.launch()"]
    
    D --> E["Anti-Detection<br/>page.addInitScript()"]
    E --> F["Navigate<br/>page.goto(url)"]
    
    F --> G["Hydration Wait<br/>page.waitForTimeout(8000)"]
    G --> H["Content Validation<br/>bodyText.length > 500"]
    
    H --> I["Parallel Extraction<br/>Promise.all()"]
    
    I --> J1["extractColors()"]
    I --> J2["extractTypography()"]
    I --> J3["extractSpacing()"]
    I --> J4["extractBorders()"]
    I --> J5["extractShadows()"]
    I --> J6["extractButtons()"]
    I --> J7["extractInputs()"]
    I --> J8["extractLinks()"]
    I --> J9["extractBreakpoints()"]
    I --> J10["extractLogo()"]
    I --> J11["detectFrameworks()"]
    I --> J12["detectIconSystem()"]
    
    J1 & J2 & J3 & J4 & J5 & J6 & J7 & J8 & J9 & J10 & J11 & J12 --> K["Aggregated Results<br/>(brandData object)"]
    
    K --> L{"Output Mode"}
    L -->|"--json-only"| M["JSON to stdout"]
    L -->|"--save-output"| N["Save to output/<domain>/*.json"]
    L -->|"default"| O["displayResults()<br/>(lib/display.js)"]
    
    O --> P["Terminal Output<br/>(formatted with chalk)"]
```

**Pipeline Stages:**

1. **Initialization** - `index.js` parses CLI arguments via `commander` library
2. **Browser Launch** - Playwright launches Chromium with stealth configuration
3. **Anti-Detection** - Scripts injected to bypass bot detection mechanisms
4. **Navigation** - Page loads with retry logic for handling failures
5. **Hydration** - 8-second wait plus 4-second stabilization for SPA frameworks
6. **Validation** - Content check ensures page loaded successfully (>500 characters)
7. **Parallel Extraction** - All 12 extractor functions execute concurrently via `Promise.all()`
8. **Aggregation** - Results combined into single `brandData` object
9. **Output** - Results displayed in terminal, saved to JSON, or both

Sources: [README.md:57-67]()

## Extractor Function Mapping

This diagram maps each design token category to its corresponding extractor function in the codebase:

```mermaid
graph LR
    subgraph "lib/extractors.js Functions"
        EXT1["extractColors()"]
        EXT2["extractTypography()"]
        EXT3["extractSpacing()"]
        EXT4["extractBorders()"]
        EXT5["extractShadows()"]
        EXT6["extractButtons()"]
        EXT7["extractInputs()"]
        EXT8["extractLinks()"]
        EXT9["extractBreakpoints()"]
        EXT10["extractLogo()"]
        EXT11["detectFrameworks()"]
        EXT12["detectIconSystem()"]
    end
    
    subgraph "Design Token Output"
        OUT1["colors object:<br/>palette, semantic, cssVariables"]
        OUT2["typography object:<br/>fonts, sizes, weights, lineHeights"]
        OUT3["spacing object:<br/>margins, paddings, gaps"]
        OUT4["borders object:<br/>radius, widths, styles, colors"]
        OUT5["shadows object:<br/>boxShadows, textShadows"]
        OUT6["components.buttons object:<br/>styles by state"]
        OUT7["components.inputs object:<br/>styles by type"]
        OUT8["components.links object:<br/>styles by state"]
        OUT9["breakpoints array:<br/>viewport thresholds"]
        OUT10["logo object:<br/>urls and sources"]
        OUT11["frameworks array:<br/>detected libraries"]
        OUT12["iconSystem object:<br/>detected icon library"]
    end
    
    EXT1 --> OUT1
    EXT2 --> OUT2
    EXT3 --> OUT3
    EXT4 --> OUT4
    EXT5 --> OUT5
    EXT6 --> OUT6
    EXT7 --> OUT7
    EXT8 --> OUT8
    EXT9 --> OUT9
    EXT10 --> OUT10
    EXT11 --> OUT11
    EXT12 --> OUT12
```

Each extractor function operates independently and returns a structured object that gets merged into the final `brandData` result. Functions are executed in parallel for performance.

Sources: [README.md:21-30]()

## Technology Stack

Dembrandt is built on the following core technologies and libraries:

| Dependency | Version | Purpose |
|------------|---------|---------|
| **Node.js** | >= 18.0.0 | Runtime environment (required) |
| **playwright-core** | ^1.57.0 | Browser automation API |
| **@playwright/browser-chromium** | ^1.57.0 | Chromium browser binary |
| **commander** | ^11.1.0 | CLI argument parsing framework |
| **chalk** | ^5.3.0 | Terminal string styling (colors) |
| **ora** | ^7.0.1 | Terminal progress spinners |

**Key Architectural Decisions:**

- **playwright-core** chosen over Puppeteer for superior stealth capabilities and anti-bot detection features
- **commander** provides robust CLI argument parsing with minimal configuration
- **chalk** and **ora** deliver rich terminal UX with colored output and progress indicators
- **ES Modules** (`"type": "module"`) used throughout for modern JavaScript syntax
- **Chromium-only** - no Firefox/WebKit support reduces complexity and installation size

Sources: [package.json:39-48](), [README.md:19]()

## Entry Points and Key Concepts

### CLI Entry Point

The primary entry point is [index.js:1](), which exports a single executable that serves as the `dembrandt` command. The file structure follows this pattern:

```
index.js (#!/usr/bin/env node shebang)
  ↓
commander.program.parse(process.argv)
  ↓
main(url, options) function
  ↓
Browser launch → Extract → Display/Save
```

### Output Modes

Dembrandt supports three output modes controlled by CLI flags:

1. **Terminal Display (default)** - Formatted output via `lib/display.js` functions
2. **JSON-only (`--json-only`)** - Raw JSON to stdout, no file saving
3. **Save Output (`--save-output`)** - Saves JSON to `output/<domain>/<timestamp>.json`

### Confidence Scoring

Extracted colors receive confidence scores based on their context:

- **High** - Logo elements, primary brand colors, hero sections
- **Medium** - Interactive elements (buttons, links), navigation, icons
- **Low** - Generic UI components (scrollbars, borders, backgrounds)

Only high and medium confidence colors appear in terminal output. The full palette including low-confidence colors is available in JSON output. See [Confidence Scoring System](#5.3) for implementation details.

Sources: [README.md:68-73](), [README.md:44]()

## Limitations and Constraints

Dembrandt operates within the following technical constraints:

| Limitation | Reason | Workaround |
|------------|--------|------------|
| Canvas/WebGL sites cannot be analyzed | DOM-based extraction only | No current solution |
| Dark mode requires explicit flag | Not auto-detected | Use `--dark-mode` flag |
| Hover/focus states are CSS-based | Not fully interactive simulation | Extracted from stylesheets |
| 8s+4s hydration delay | SPA frameworks need time to render | Use `--slow` for 3x timeouts |
| Default 1920x1080 viewport | Desktop-first analysis | Use `--mobile` flag |

Sources: [README.md:75-82]()

## Next Steps

- For installation and basic usage instructions, see [Getting Started](#2)
- For detailed architecture documentation, see [Architecture](#3)
- For information about specific extraction methods, see [Design Token Extraction](#4)
- For advanced features like bot detection avoidance, see [Advanced Features](#5)
- For troubleshooting common issues, see [Troubleshooting](#8)

---

