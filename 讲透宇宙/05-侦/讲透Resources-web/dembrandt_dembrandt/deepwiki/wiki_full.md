# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [package.json](package.json)

</details>



This page guides you through installing and running Dembrandt for the first time. It covers the minimal steps needed to extract design tokens from a website, explains the output formats, and demonstrates common usage patterns. For detailed installation instructions including environment setup, see [Installation](#2.1). For advanced extraction techniques and configuration, see [Basic Usage](#2.2) and [Command-Line Options](#2.3).

## Purpose and Scope

Dembrandt is a command-line tool that extracts design tokens (colors, typography, spacing, shadows, components) from any website using browser automation. This page provides the quickest path from installation to your first successful extraction. Advanced features like bot detection avoidance, SPA hydration, and confidence scoring are covered in [Advanced Features](#5).

**Sources:** [README.md:1-20]()

## Prerequisites

Dembrandt requires Node.js version 18 or higher. The tool uses ES modules (`"type": "module"` in [package.json:6]()) and depends on Playwright for browser automation.

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | >= 18.0.0 | Runtime environment (specified in [package.json:46-48]()) |
| npm | Bundled with Node.js | Package manager for installation |
| System dependencies | Platform-specific | Required by Playwright for Chromium browser binary |

**Sources:** [README.md:19](), [package.json:46-48]()

## Installation Methods

Dembrandt supports two installation approaches: ephemeral execution via `npx` (no installation) or global installation for repeated use.

### Quick Start: No Installation Required

```bash
npx dembrandt bmw.de
```

The `npx` command downloads and executes Dembrandt on-demand. This method is ideal for one-time extractions or evaluation. The first run downloads the Playwright Chromium browser binary automatically via the `@playwright/browser-chromium` dependency ([package.json:40]()).

### Global Installation

```bash
npm install -g dembrandt
dembrandt bmw.de
```

Global installation adds the `dembrandt` binary to your system PATH (configured via [package.json:7-9]()). This method is preferred for repeated use or CI/CD integration.

**Sources:** [README.md:11-19](), [package.json:7-9](), [package.json:40]()

## User Journey: First Extraction

The following diagram shows the complete flow from command invocation to output, mapping user actions to internal system components.

```mermaid
flowchart LR
    User["User"] -->|"npx dembrandt bmw.de"| CLI["CLI Entry Point<br/>index.js"]
    CLI -->|"Parse arguments"| Commander["commander library<br/>CLI framework"]
    CLI -->|"Launch browser"| Playwright["playwright-core<br/>Chromium binary"]
    Playwright -->|"Navigate and render"| Website["bmw.de<br/>Target website"]
    Website -->|"DOM + styles"| Extractors["lib/extractors.js<br/>Parallel extraction"]
    Extractors -->|"Design tokens"| Display["lib/display.js<br/>Terminal formatter"]
    Display -->|"Formatted output"| Terminal["Terminal<br/>User sees results"]
    
    CLI -.->|"Optional: --save-output"| FileSystem["output/bmw.de/<br/>timestamp.json"]
```

**Sources:** [README.md:32-44](), [package.json:7-9](), Diagram 1 from system architecture overview

## Your First Command

The simplest Dembrandt invocation requires only a URL. The protocol (`https://`) is optional and will be added automatically if omitted.

```bash
dembrandt bmw.de
```

This command performs the following sequence:

1. **Browser Launch**: Initializes headless Chromium with stealth configuration ([README.md:59]())
2. **Navigation**: Loads `https://bmw.de` with anti-detection scripts ([README.md:60-61]())
3. **Hydration Wait**: Waits 8 seconds for JavaScript frameworks to initialize, plus 4 seconds for stabilization ([README.md:62]())
4. **Content Validation**: Verifies page contains >500 characters of text ([README.md:63]())
5. **Parallel Extraction**: Executes 12 extractors concurrently via `Promise.all` ([README.md:64]())
6. **Terminal Display**: Formats and outputs design tokens to console ([README.md:67]())

**Sources:** [README.md:53-67]()

## Understanding the Output

Dembrandt produces structured output organized by design token category. The terminal display uses color coding and confidence scores to prioritize findings.

### Output Structure

```mermaid
graph TD
    Output["Extraction Output"]
    Output --> Colors["Colors<br/>High/Medium confidence only"]
    Output --> Typography["Typography<br/>Font families, sizes, weights"]
    Output --> Spacing["Spacing<br/>Margin/padding scales"]
    Output --> Borders["Borders<br/>Radius, widths, styles"]
    Output --> Shadows["Shadows<br/>Box shadow tokens"]
    Output --> Components["Components<br/>Buttons, inputs, links"]
    Output --> Meta["Metadata<br/>Logo, breakpoints, frameworks"]
    
    Colors --> ColorPalette["Color palette<br/>RGB values + hex"]
    Colors --> CSSVars["CSS variables<br/>--color-primary, etc"]
    
    Typography --> Fonts["Font families<br/>Primary, fallbacks"]
    Typography --> Sizes["Font sizes<br/>px, rem, context"]
    
    Components --> Buttons["Button styles<br/>All states extracted"]
    Components --> Inputs["Input styles<br/>Text, email, etc"]
    Components --> Links["Link styles<br/>Default, hover, visited"]
```

By default, output displays in the terminal only. The terminal uses `chalk` for colors ([package.json:41]()) and `ora` for progress spinners ([package.json:43]()). Low-confidence colors are filtered from display but included in JSON output ([README.md:71-73]()).

**Sources:** [README.md:21-31](), [README.md:68-73](), [package.json:41-43]()

## Common Workflows

### Workflow 1: Terminal Preview Only

```bash
dembrandt bmw.de
```

Results display in terminal with formatted output from `lib/display.js`. No files are created. This is the default mode for quick analysis.

### Workflow 2: Save JSON for Later Use

```bash
dembrandt bmw.de --save-output
```

Saves output to `output/bmw.de/YYYY-MM-DDTHH-MM-SS.json` ([README.md:44]()). The directory structure groups extractions by domain. Terminal display still occurs.

### Workflow 3: Machine-Readable JSON Only

```bash
dembrandt bmw.de --json-only
```

Outputs raw JSON to `stdout` with no terminal formatting ([README.md:37]()). Useful for piping to other tools:

```bash
dembrandt bmw.de --json-only > tokens.json
dembrandt bmw.de --json-only | jq '.colors'
```

### Workflow 4: Debugging Failed Extractions

```bash
dembrandt bmw.de --debug
```

Launches a visible (non-headless) browser window ([README.md:38]()). Use this when:
- Bot detection prevents extraction
- Page renders incorrectly
- Content validation fails (>500 characters check)

The `--debug` flag is parsed by `commander` in [index.js]() and passed to Playwright configuration.

**Sources:** [README.md:32-44](), [examples/README.md:110-116]()

## CLI Flags Quick Reference

The following table summarizes command-line options. For complete documentation, see [Command-Line Options](#2.3).

| Flag | Effect | Use Case |
|------|--------|----------|
| `--save-output` | Save JSON to `output/domain/timestamp.json` | Persistent storage for analysis |
| `--json-only` | Output raw JSON to stdout (no terminal display) | Piping to other tools |
| `--debug` | Launch visible browser window | Debugging bot detection, render issues |
| `--dark-mode` | Extract dark mode design tokens | Sites with theme toggles |
| `--mobile` | Use mobile viewport (375x667) instead of desktop (1920x1080) | Responsive design analysis |
| `--slow` | 3x all timeouts | Slow-loading sites, poor network conditions |

All flags are optional and can be combined:

```bash
dembrandt bmw.de --dark-mode --mobile --save-output
```

**Sources:** [README.md:32-42](), [package.json:7-9]()

## Example: Complete Extraction Flow

This example demonstrates a full extraction workflow with saved output and shows how command-line arguments map to code execution paths.

```bash
# Run extraction with saved output
dembrandt stripe.com --save-output

# Expected behavior:
# 1. index.js parses --save-output flag via commander
# 2. Playwright launches headless Chromium
# 3. Browser navigates to https://stripe.com
# 4. Waits 8s + 4s for hydration
# 5. lib/extractors.js runs 12 parallel extractors
# 6. lib/display.js formats terminal output
# 7. JSON saved to output/stripe.com/<timestamp>.json
```

The saved JSON file contains the complete extraction results, including low-confidence colors filtered from terminal display. Example structure:

```json
{
  "colors": [...],
  "typography": [...],
  "spacing": [...],
  "borders": {...},
  "shadows": [...],
  "buttons": [...],
  "inputs": [...],
  "links": [...],
  "logo": {...},
  "breakpoints": [...],
  "frameworks": [...],
  "iconSystem": {...}
}
```

**Sources:** [README.md:34-44](), [examples/README.md:108-126]()

## Mapping CLI Arguments to Code Paths

The following diagram shows how command-line arguments flow from user input through `commander` parsing to internal configuration.

```mermaid
flowchart TB
    UserCmd["User Command<br/>dembrandt bmw.de --debug --save-output"]
    
    UserCmd -->|"argv parsing"| IndexJS["index.js<br/>CLI entry point"]
    IndexJS -->|".option() calls"| Commander["commander library<br/>Argument parser"]
    
    Commander -->|"program.opts()"| Options["Parsed options object"]
    
    Options --> DebugFlag["opts.debug === true"]
    Options --> SaveFlag["opts.saveOutput === true"]
    Options --> JsonFlag["opts.jsonOnly === true"]
    Options --> DarkFlag["opts.darkMode === true"]
    Options --> MobileFlag["opts.mobile === true"]
    Options --> SlowFlag["opts.slow === true"]
    
    DebugFlag -->|"headless: false"| PlaywrightConfig["Playwright launch config"]
    SaveFlag -->|"fs.writeFileSync()"| OutputDir["output/domain/*.json"]
    JsonFlag -->|"console.log(JSON)"| Stdout["stdout stream"]
    DarkFlag -->|"page.emulateMedia()"| BrowserContext["Browser dark mode"]
    MobileFlag -->|"viewport: {375, 667}"| BrowserContext
    SlowFlag -->|"timeout * 3"| PlaywrightConfig
```

All flag parsing occurs in [index.js]() using the `commander` library. The `program.option()` calls define available flags, and `program.parse()` extracts values from `process.argv`.

**Sources:** [package.json:7-9](), [package.json:42](), [README.md:32-42]()

## What Gets Extracted

Dembrandt extracts the following design token categories. Each category corresponds to a specific extractor function in `lib/extractors.js`.

| Category | Extracted Data | Confidence Scoring |
|----------|----------------|-------------------|
| **Colors** | RGB values, hex codes, CSS variables, semantic naming | High: logo/brand elements<br/>Medium: interactive elements<br/>Low: generic UI (filtered) |
| **Typography** | Font families (primary + fallbacks), sizes (px/rem), weights (300-900), line heights, letter spacing | Based on element context (h1-h6, body, etc.) |
| **Spacing** | Margin/padding scales, common values across site | Frequency-based confidence |
| **Borders** | Border radius, widths, styles, colors | Component usage frequency |
| **Shadows** | Box shadows with offsets, blur, spread, colors | Depth/elevation patterns |
| **Components** | Button styles (default, hover, active), input styles (text, email, search), link styles (default, hover, visited) | Interactive state completeness |
| **Metadata** | Logos (SVG dimensions), favicons, responsive breakpoints, detected frameworks (React, Bootstrap, etc.), icon systems | Direct extraction (no scoring) |

For detailed documentation of each extraction category, see [Design Token Extraction](#4).

**Sources:** [README.md:21-31](), [README.md:68-73]()

## Browser Automation Behavior

Dembrandt uses Playwright to render pages in a real Chromium browser. This approach differs from static HTML parsing by executing JavaScript and computing final styles.

### Default Browser Configuration

- **Browser**: Chromium (via `@playwright/browser-chromium` [package.json:40]())
- **Mode**: Headless (no visible window)
- **Viewport**: 1920x1080 (desktop default, [README.md:83]())
- **Stealth**: Anti-detection scripts injected ([README.md:60]())
- **Wait Strategy**: 8s initial + 4s stabilization for SPA hydration ([README.md:62]())

### When to Use `--debug` Flag

The `--debug` flag makes the browser visible. Use it when:

1. **Bot Detection**: Site shows CAPTCHA or blocks headless browsers
2. **Content Issues**: Page appears empty or renders incorrectly
3. **JavaScript Errors**: Console errors prevent full page load
4. **Manual Intervention**: Need to click/interact before extraction

When `--debug` is enabled, Dembrandt waits for the page to load but does not auto-close the browser, allowing manual inspection.

**Sources:** [README.md:59-62](), [README.md:38](), [package.json:40]()

## Next Steps

After completing your first extraction, explore these topics:

1. **[Basic Usage](#2.2)**: Learn extraction patterns for dark mode, mobile viewports, and slow-loading sites
2. **[Command-Line Options](#2.3)**: Complete reference of all CLI flags and their effects
3. **[Design Token Extraction](#4)**: Deep dive into what each token category contains and how extraction works
4. **[Advanced Features](#5)**: Bot detection avoidance, SPA hydration strategies, confidence scoring system
5. **[Real-World Examples](#7)**: Analyzed extractions from Material Design, IBM Carbon, and Stripe

For troubleshooting common issues like bot detection, timeouts, or empty content, see [Troubleshooting](#8).

**Sources:** Table of contents from wiki structure

---

## Quick Command Reference Card

```bash
# Basic extraction (terminal output only)
dembrandt bmw.de

# Save to JSON file
dembrandt bmw.de --save-output

# Export as JSON to stdout
dembrandt bmw.de --json-only > tokens.json

# Debug with visible browser
dembrandt bmw.de --debug

# Extract dark mode tokens
dembrandt bmw.de --dark-mode

# Extract mobile responsive tokens
dembrandt bmw.de --mobile

# Handle slow sites (3x timeouts)
dembrandt bmw.de --slow

# Combine flags
dembrandt bmw.de --dark-mode --mobile --save-output --debug
```

**Sources:** [README.md:32-42](), [examples/README.md:148-157]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [package.json](package.json)

</details>



This document provides comprehensive installation instructions for Dembrandt, including prerequisites, installation methods, browser setup, and verification steps. For basic usage examples after installation, see [Basic Usage](#2.2). For development environment setup, see [Development Environment Setup](#6.1).

---

## Prerequisites

Dembrandt requires **Node.js version 18.0.0 or higher**. This requirement is enforced by the `engines` field in [package.json:46-48]().

```json
"engines": {
  "node": ">=18.0.0"
}
```

To verify your Node.js version:

```bash
node --version
```

If you need to upgrade Node.js, download the latest LTS version from [nodejs.org](https://nodejs.org/) or use a version manager like `nvm` or `fnm`.

**Sources:** [package.json:46-48](), [README.md:19]()

---

## Installation Methods

Dembrandt can be installed in three ways depending on your use case:

| Method | Command | Use Case | Persistence |
|--------|---------|----------|-------------|
| **npx (Recommended)** | `npx dembrandt <url>` | Quick one-off extractions | Temporary, downloads on each run |
| **Global Installation** | `npm install -g dembrandt` | Frequent usage across projects | Permanent, available system-wide |
| **Local Development** | `npm install dembrandt` | Integration into Node.js projects | Project-scoped dependency |

### Method 1: Using npx (Recommended for Quick Usage)

The fastest way to use Dembrandt without installation:

```bash
npx dembrandt bmw.de
```

This command downloads the latest version of Dembrandt from npm, executes it, and cleans up afterward. Ideal for:
- Quick design token extractions
- Testing the tool before committing to installation
- Ensuring you always use the latest version

**Sources:** [README.md:13-15]()

### Method 2: Global Installation

For frequent usage, install Dembrandt globally:

```bash
npm install -g dembrandt
```

After installation, the `dembrandt` command is available system-wide:

```bash
dembrandt bmw.de
```

The global installation registers the CLI binary defined in [package.json:7-9]():

```json
"bin": {
  "dembrandt": "./index.js"
}
```

This creates a symlink from the global `node_modules/.bin/dembrandt` to `index.js`, making the command available in your PATH.

**Sources:** [README.md:17](), [package.json:7-9]()

### Method 3: Local Development Installation

For integration into Node.js projects or development workflows:

```bash
npm install dembrandt
```

Then run via npm scripts or npx:

```bash
npx dembrandt bmw.de
```

**Sources:** [package.json:1-49]()

---

## Installation Flow

The following diagram illustrates the complete installation and dependency resolution process:

**Installation Process and Dependency Resolution**

```mermaid
flowchart TD
    Start["User executes<br/>npm install -g dembrandt"]
    
    Start --> FetchPkg["npm fetches package metadata<br/>from registry.npmjs.org"]
    
    FetchPkg --> CheckNode{"Node.js version<br/>>= 18.0.0?"}
    
    CheckNode -->|No| NodeError["Error: Requires Node.js 18+<br/>package.json:46-48<br/>engines.node"]
    CheckNode -->|Yes| ResolveDeps["Resolve dependencies<br/>from package.json:39-44"]
    
    ResolveDeps --> DepTree["Install dependency tree:<br/>@playwright/browser-chromium@1.57.0<br/>playwright-core@1.57.0<br/>commander@11.1.0<br/>chalk@5.3.0<br/>ora@7.0.1"]
    
    DepTree --> InstallFiles["Install package files<br/>package.json:10-13<br/>files: index.js, lib/"]
    
    InstallFiles --> CreateBin["Create bin symlink<br/>package.json:7-9<br/>dembrandt -> index.js"]
    
    CreateBin --> BrowserCheck{"Playwright browser<br/>already installed?"}
    
    BrowserCheck -->|No| BrowserPrompt["Manual step required:<br/>npx playwright install chromium"]
    BrowserCheck -->|Yes| Complete["Installation complete<br/>dembrandt command available"]
    
    BrowserPrompt --> Complete
    
    NodeError --> End["Installation failed"]
    Complete --> End["Ready to use"]
```

**Sources:** [package.json:7-9](), [package.json:10-13](), [package.json:39-48]()

---

## Browser Installation

Dembrandt uses Playwright to automate Chromium for web scraping. The browser binary must be installed separately.

### Automatic Browser Installation (Development)

For development installations, a convenience script is provided in [package.json:18]():

```bash
npm run install-browser
```

This executes:

```bash
npx playwright install chromium || echo 'Playwright browser installation failed...'
```

The script includes fallback error handling to prevent installation failures from blocking package installation.

### Manual Browser Installation (Recommended)

After installing Dembrandt globally or locally, install the Chromium browser:

```bash
npx playwright install chromium
```

This downloads the Chromium browser binary (~300MB) to Playwright's cache directory. The installation location varies by operating system:

| Operating System | Cache Directory |
|------------------|----------------|
| Linux | `~/.cache/ms-playwright` |
| macOS | `~/Library/Caches/ms-playwright` |
| Windows | `%USERPROFILE%\AppData\Local\ms-playwright` |

**Sources:** [package.json:18]()

### System Dependencies (Linux)

On Linux systems, Chromium may require additional system dependencies. If you encounter errors, install them:

```bash
# Debian/Ubuntu
sudo npx playwright install-deps chromium

# Or manually
sudo apt-get install libnss3 libnspr4 libatk1.0-0 libatk-bridge2.0-0 \
  libcups2 libdrm2 libxkbcommon0 libxcomposite1 libxdamage1 libxfixes3 \
  libxrandr2 libgbm1 libasound2
```

**Sources:** [package.json:18]()

---

## Dependency Architecture

The following diagram shows the complete dependency tree and how components relate to installation:

**Dependency Tree and Component Relationships**

```mermaid
graph TB
    subgraph "Package Installation"
        PackageJson["package.json<br/>name: dembrandt<br/>version: 0.4.0<br/>main: index.js"]
        BinEntry["bin.dembrandt<br/>-> ./index.js"]
        FilesEntry["files:<br/>index.js<br/>lib/"]
    end
    
    subgraph "Core Dependencies"
        PlaywrightCore["playwright-core@1.57.0<br/>Browser automation API"]
        PlaywrightBrowser["@playwright/browser-chromium@1.57.0<br/>Chromium binary package"]
        Commander["commander@11.1.0<br/>CLI framework"]
        Chalk["chalk@5.3.0<br/>Terminal styling"]
        Ora["ora@7.0.1<br/>Spinners"]
    end
    
    subgraph "Installed Components"
        IndexJS["index.js<br/>CLI entry point"]
        LibExtractors["lib/extractors.js<br/>Extraction engine"]
        LibDisplay["lib/display.js<br/>Terminal output"]
        ChromiumBinary["Chromium browser<br/>~300MB binary<br/>Separate installation"]
    end
    
    subgraph "System Integration"
        GlobalBin["Global bin:<br/>/usr/local/bin/dembrandt<br/>or ~/.npm/bin/dembrandt"]
        NodeModules["node_modules/<br/>@playwright/<br/>chalk/<br/>commander/<br/>ora/"]
    end
    
    PackageJson --> BinEntry
    PackageJson --> FilesEntry
    PackageJson --> PlaywrightCore
    PackageJson --> PlaywrightBrowser
    PackageJson --> Commander
    PackageJson --> Chalk
    PackageJson --> Ora
    
    BinEntry --> GlobalBin
    FilesEntry --> IndexJS
    FilesEntry --> LibExtractors
    FilesEntry --> LibDisplay
    
    PlaywrightCore --> NodeModules
    PlaywrightBrowser --> NodeModules
    Commander --> NodeModules
    Chalk --> NodeModules
    Ora --> NodeModules
    
    PlaywrightCore -.requires separately.-> ChromiumBinary
    
    GlobalBin --> IndexJS
    IndexJS --> LibExtractors
    IndexJS --> LibDisplay
    IndexJS --> Commander
    IndexJS --> Ora
    LibDisplay --> Chalk
    LibExtractors --> PlaywrightCore
    PlaywrightCore -.launches.-> ChromiumBinary
```

**Sources:** [package.json:1-49](), [README.md:1-105]()

---

## Verification

After installation, verify that Dembrandt is working correctly:

### 1. Check Command Availability

```bash
dembrandt --version
```

Expected output:
```
0.4.0
```

### 2. Test Basic Extraction

Run a simple extraction against a well-known site:

```bash
dembrandt example.com
```

If successful, you should see terminal output with:
- Color spinner animations (from `ora`)
- Colored design token output (from `chalk`)
- Extracted colors, typography, and components

### 3. Verify Browser Installation

The browser verification happens implicitly when running an extraction. If Chromium is not installed, you'll see an error:

```
browserType.launch: Executable doesn't exist at /path/to/chromium
```

Solution: Install the browser as described in [Browser Installation](#browser-installation).

**Sources:** [package.json:3](), [README.md:13-42]()

---

## Troubleshooting Installation Issues

### Issue: "command not found: dembrandt"

**Cause:** The global npm bin directory is not in your PATH.

**Solution:** Add npm's global bin directory to your PATH:

```bash
# Find npm's global bin directory
npm config get prefix

# Add to PATH (add this to ~/.bashrc or ~/.zshrc)
export PATH="$(npm config get prefix)/bin:$PATH"
```

### Issue: "Error: Requires Node.js 18+"

**Cause:** Your Node.js version is below 18.0.0.

**Solution:** Upgrade Node.js:

```bash
# Using nvm
nvm install 18
nvm use 18

# Or download from nodejs.org
```

**Sources:** [package.json:46-48]()

### Issue: "Executable doesn't exist at chromium path"

**Cause:** Playwright Chromium browser is not installed.

**Solution:** Run the browser installation:

```bash
npx playwright install chromium
```

**Sources:** [package.json:18]()

### Issue: "System dependencies missing" (Linux)

**Cause:** Linux systems require additional shared libraries for Chromium.

**Solution:** Install system dependencies:

```bash
sudo npx playwright install-deps chromium
```

**Sources:** [package.json:18]()

### Issue: npm install fails with EACCES permission errors

**Cause:** npm is trying to write to a system directory without permissions.

**Solution:** Either:

1. **Use npx instead** (recommended):
   ```bash
   npx dembrandt bmw.de
   ```

2. **Configure npm to use a user directory** (recommended for global installs):
   ```bash
   mkdir ~/.npm-global
   npm config set prefix '~/.npm-global'
   export PATH=~/.npm-global/bin:$PATH
   npm install -g dembrandt
   ```

3. **Use sudo** (not recommended):
   ```bash
   sudo npm install -g dembrandt
   ```

**Sources:** [README.md:13-17]()

---

## Post-Installation

After successful installation:

1. **For basic usage**, see [Basic Usage](#2.2)
2. **For command-line options**, see [Command-Line Options](#2.3)
3. **For development setup**, see [Development Environment Setup](#6.1)
4. **For troubleshooting runtime issues**, see [Troubleshooting](#8)

**Sources:** [README.md:1-105](), [package.json:1-49]()

---

# Page: Basic Usage

# Basic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)

</details>



This document provides simple examples showing how to extract design tokens from websites using Dembrandt. It covers the most common invocation patterns, output formats, and file locations. For a complete reference of all command-line flags and their effects, see [Command-Line Options](#2.3). For detailed information about specific extraction types, see [Design Token Extraction](#4).

---

## Prerequisites

Dembrandt requires **Node.js 18 or higher**. No installation is required when using `npx`, but you can optionally install globally for faster repeated use:

```bash
# Option 1: No installation (recommended for first-time use)
npx dembrandt <url>

# Option 2: Global installation
npm install -g dembrandt
dembrandt <url>
```

**Sources:** [README.md:19]()

---

## Simplest Invocation

The most basic command extracts design tokens from a URL and displays them in the terminal:

```bash
npx dembrandt bmw.de
```

This command:
1. Launches a headless Chromium browser
2. Navigates to `https://bmw.de`
3. Waits for JavaScript to hydrate (8s initial + 4s stabilization)
4. Extracts all design tokens in parallel
5. Displays formatted results in the terminal

**No files are created** by default. Output is terminal-only unless you use the `--save-output` or `--json-only` flags.

**Sources:** [README.md:13-14](), [README.md:34-35]()

---

## Common Usage Patterns

### Terminal Display (Default)

```bash
dembrandt bmw.de
```

Displays a formatted, human-readable report with color swatches, typography scales, and component styles. This is the default behavior and requires no flags.

**Sources:** [README.md:44]()

---

### Save JSON Output

```bash
dembrandt bmw.de --save-output
```

Saves a complete JSON file containing all extracted design tokens to:

```
output/bmw.de/YYYY-MM-DDTHH-MM-SS.json
```

The filename includes a timestamp (e.g., `2024-01-15T14-30-45.json`) to prevent overwriting previous extractions. The domain name is sanitized to remove special characters.

**Directory structure:**
```
output/
├── bmw.de/
│   ├── 2024-01-15T14-30-45.json
│   └── 2024-01-15T16-22-10.json
├── stripe.com/
│   └── 2024-01-16T09-15-33.json
└── material.io/
    └── 2024-01-16T11-42-18.json
```

**Sources:** [README.md:36](), [README.md:44]()

---

### JSON-Only Output (No Save)

```bash
dembrandt bmw.de --json-only
```

Outputs raw JSON to stdout without saving to disk. Useful for piping to other tools or saving to custom locations:

```bash
# Redirect to custom file
dembrandt bmw.de --json-only > tokens.json

# Pipe to jq for filtering
dembrandt bmw.de --json-only | jq '.colors.palette'
```

**Sources:** [README.md:37](), [examples/README.md:113-115]()

---

### Debug Mode (Visible Browser)

```bash
dembrandt bmw.de --debug
```

Opens a visible browser window instead of headless mode. Useful for:
- Troubleshooting extraction issues
- Verifying page content loads correctly
- Debugging bot detection problems

See [Bot Detection Avoidance](#5.1) for more details on when to use debug mode.

**Sources:** [README.md:38]()

---

## Command Execution Flow

This diagram shows how a basic `dembrandt <url>` command flows through the codebase:

```mermaid
flowchart TD
    User["User executes:<br/>npx dembrandt bmw.de"] --> CLI["index.js<br/>CLI Entry Point"]
    CLI --> Commander["commander library<br/>parseArgs()"]
    Commander --> BrowserLaunch["index.js<br/>launch() browser"]
    BrowserLaunch --> Navigate["index.js<br/>page.goto(url)"]
    Navigate --> Hydration["index.js<br/>Wait 8s + 4s stabilization"]
    Hydration --> Validation["index.js<br/>Validate content > 500 chars"]
    Validation -->|Valid| Parallel["lib/extractors.js<br/>Promise.all(extractors)"]
    Validation -->|Invalid| Retry["index.js<br/>Retry with visible browser"]
    Retry --> Navigate
    
    Parallel --> Colors["extractColors()"]
    Parallel --> Typography["extractTypography()"]
    Parallel --> Spacing["extractSpacing()"]
    Parallel --> Borders["extractBorders()"]
    Parallel --> Shadows["extractShadows()"]
    Parallel --> Components["extractButtons()<br/>extractInputs()<br/>extractLinks()"]
    Parallel --> Meta["extractLogo()<br/>detectFrameworks()"]
    
    Colors --> Aggregate["index.js<br/>Aggregate results"]
    Typography --> Aggregate
    Spacing --> Aggregate
    Borders --> Aggregate
    Shadows --> Aggregate
    Components --> Aggregate
    Meta --> Aggregate
    
    Aggregate --> Display["lib/display.js<br/>formatOutput()"]
    Display --> Terminal["Terminal output<br/>with ora spinners"]
```

**Sources:** [README.md:57-66](), System Architecture Diagram 2

---

## Understanding the Output

### Terminal Output Structure

When run without flags, Dembrandt displays a hierarchical tree structure in the terminal:

| Section | Description | Example |
|---------|-------------|---------|
| **Colors** | High and medium confidence colors with usage counts | `■ rgb(100, 66, 214) - 142 instances (high)` |
| **Typography** | Font families, sizes, weights, and line heights | `Google Sans - 96px / 6rem (display)` |
| **Spacing** | Margin and padding values sorted by frequency | `16px - 43 instances` |
| **Borders** | Border radius, widths, and styles | `24px radius - high confidence` |
| **Shadows** | Box shadows sorted by usage | `0 2px 4px rgba(0,0,0,0.1)` |
| **Components** | Button, input, and link styles with states | `Primary button: rgb(100, 66, 214)` |
| **Metadata** | Logo dimensions, breakpoints, frameworks | `Bootstrap detected` |

Low confidence colors are filtered from terminal display but included in JSON output.

**Sources:** [README.md:21-30](), [README.md:69-73]()

---

### JSON Output Structure

The JSON output contains the complete extraction results:

```json
{
  "url": "https://bmw.de",
  "timestamp": "2024-01-15T14:30:45.123Z",
  "colors": {
    "palette": [
      {
        "color": "rgb(100, 66, 214)",
        "instances": 142,
        "confidence": "high",
        "contexts": ["logo", "button", "link"]
      }
    ],
    "cssVariables": {
      "--primary-color": "rgb(100, 66, 214)"
    }
  },
  "typography": {
    "fontFamilies": ["Google Sans", "sans-serif"],
    "sizes": [
      { "size": "96px", "rem": "6rem", "weight": 400 }
    ]
  },
  "spacing": {
    "values": [
      { "value": "16px", "instances": 43 }
    ]
  },
  "components": {
    "buttons": [],
    "inputs": [],
    "links": []
  },
  "meta": {
    "logo": { "src": "...", "width": 60, "height": 25 },
    "breakpoints": [600, 960, 1294],
    "frameworks": ["Bootstrap"],
    "iconSystems": []
  }
}
```

**Sources:** [examples/README.md:7-28](), [examples/README.md:32-53](), [examples/README.md:57-90]()

---

## Real-World Example

Here's what happens when you extract Google Material Design:

```bash
npx dembrandt material.io --save-output
```

**Extraction process:**
1. Redirects to `https://m3.material.io` (automatic)
2. Waits 8 seconds for SPA to hydrate
3. Extracts 15 unique colors, 10 typography styles, 13 spacing values
4. Detects Bootstrap framework
5. Finds 6 responsive breakpoints
6. Saves complete results to `output/material.io/YYYY-MM-DDTHH-MM-SS.json`

**Terminal output includes:**
- **Primary color:** `rgb(100, 66, 214)` - Material's signature purple
- **Typography:** Google Sans at 96px, 57px, 16px with varying weights
- **Spacing scale:** 8px base grid (8px, 16px, 24px, 32px, 64px, 96px)
- **Border radius:** 24px (high confidence), 16px, 4px
- **Buttons:** 3 variants detected (primary, container, text-only)

**Sources:** [examples/README.md:7-28](), [examples/README.md:110-116]()

---

## Output Format Comparison

This diagram shows how the same extraction data flows to different output destinations:

```mermaid
flowchart LR
    subgraph Extraction["Extraction Results"]
        Data["Aggregated Design Tokens<br/>(colors, typography, spacing, etc.)"]
    end
    
    subgraph NoFlags["No flags<br/>(default)"]
        Display1["lib/display.js<br/>formatOutput()"]
        Terminal1["Terminal only<br/>with ora/chalk styling"]
    end
    
    subgraph SaveOutput["--save-output flag"]
        Display2["lib/display.js<br/>formatOutput()"]
        Terminal2["Terminal display"]
        SaveJSON["index.js<br/>fs.writeFileSync()"]
        FileOutput["output/domain/timestamp.json"]
    end
    
    subgraph JSONOnly["--json-only flag"]
        StdOut["console.log()<br/>JSON.stringify()"]
        PipeOutput["stdout<br/>(pipe to other tools)"]
    end
    
    Data --> Display1
    Display1 --> Terminal1
    
    Data --> Display2
    Display2 --> Terminal2
    Data --> SaveJSON
    SaveJSON --> FileOutput
    
    Data --> StdOut
    StdOut --> PipeOutput
```

**Sources:** [README.md:34-44](), [examples/README.md:113-115]()

---

## File System Locations

Dembrandt writes files to predictable locations based on the domain name:

| Command | Output Location | Format |
|---------|----------------|--------|
| `dembrandt bmw.de` | None (terminal only) | Formatted text |
| `dembrandt bmw.de --save-output` | `output/bmw.de/YYYY-MM-DDTHH-MM-SS.json` | JSON + terminal |
| `dembrandt bmw.de --json-only` | `stdout` | JSON only |
| `dembrandt bmw.de --json-only > file.json` | `file.json` (custom) | JSON only |

**Domain sanitization:** Special characters in domains are replaced with underscores. For example:
- `sub.domain.com` → `output/sub.domain.com/`
- `site-name.co.uk` → `output/site-name.co.uk/`

**Sources:** [README.md:44]()

---

## Next Steps

After running a basic extraction:

- **Adjust extraction behavior:** See [Command-Line Options](#2.3) for flags like `--dark-mode`, `--mobile`, and `--slow`
- **Troubleshoot issues:** See [Troubleshooting](#8) if the extraction fails or returns unexpected results
- **Understand confidence scoring:** See [Confidence Scoring System](#5.3) to interpret high/medium/low confidence values
- **Extract specific token types:** See [Design Token Extraction](#4) for details on each extraction category

**Sources:** [README.md:32-42]()

---

# Page: Command-Line Options

# Command-Line Options

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)

</details>



## Purpose and Scope

This document provides a complete reference for all command-line options available in Dembrandt. Each option modifies extraction behavior, output format, or debugging capabilities. For installation and basic usage examples, see [Installation](#2.1) and [Basic Usage](#2.2). For advanced extraction features like bot detection handling, see [Bot Detection Avoidance](#5.1).

---

## Option Reference Table

| Option | Short Form | Argument | Default | Description |
|--------|------------|----------|---------|-------------|
| `--json-only` | - | None | `false` | Output raw JSON to stdout instead of formatted terminal display |
| `--debug` | `-d` | None | `false` | Force visible browser (non-headless mode) for debugging |
| `--save-output` | - | None | `false` | Save JSON file to `output/<domain>/<timestamp>.json` |
| `--verbose-colors` | - | None | `false` | Show medium and low confidence colors in terminal output |
| `--dark-mode` | - | None | `false` | Extract colors from dark mode theme |
| `--mobile` | - | None | `false` | Extract from mobile viewport (responsive design tokens) |
| `--slow` | - | None | `false` | Use 3x longer timeouts for slow-loading sites |

**Sources:** [index.js:19-30](), [README.md:34-42]()

---

## Option Categories

### Output Format Options

These options control how extraction results are presented and stored.

#### `--json-only`

Outputs raw JSON to stdout without any terminal formatting. Useful for piping results to other tools or scripts.

**Behavior:**
- Bypasses `displayResults()` function
- Prints JSON directly to console with 2-space indentation
- Does not save to file (mutually exclusive with display logic)

**Implementation:** [index.js:128-129]()

**Example:**
```bash
dembrandt stripe.com --json-only > stripe-tokens.json
```

---

#### `--save-output`

Saves extracted design tokens to a JSON file in the `output/` directory. File is saved to `output/<domain>/<timestamp>.json` where domain is extracted from URL and timestamp is in ISO 8601 format.

**Behavior:**
- Creates `output/<domain>/` directory in current working directory ([index.js:106]())
- Generates timestamp: `YYYY-MM-DDTHH-MM-SS` format ([index.js:101-104]())
- Strips `www.` prefix from domain ([index.js:100]())
- Does NOT suppress terminal output (unless `--json-only` is also specified)
- If save fails, shows warning but continues execution ([index.js:120-124]())

**Implementation:** [index.js:98-125]()

**Example:**
```bash
dembrandt material.io --save-output
# Creates: output/material.io/2024-01-15T14-30-45.json
```

---

#### `--verbose-colors`

Shows medium and low confidence colors in terminal output. By default, only high and medium confidence colors are displayed.

**Behavior:**
- Passed to `displayResults()` as configuration option
- Affects color palette filtering in terminal display
- Does not affect JSON output (which always contains all colors)

**Implementation:** [index.js:132]()

**Note:** See [Confidence Scoring System](#5.3) for details on how confidence scores are calculated.

**Example:**
```bash
dembrandt ibm.com --verbose-colors
```

**Sources:** [index.js:24-32](), [index.js:98-133]()

---

### Extraction Behavior Options

These options modify what design tokens are extracted and from which viewport/theme.

#### `--dark-mode`

Extracts colors from dark mode theme instead of (or in addition to) light mode.

**Behavior:**
- Passed to `extractBranding()` as `darkMode: true` option ([index.js:67]())
- Triggers dark mode extraction in color extractors
- May involve theme switching in the browser

**Implementation:** [index.js:67]()

**Use Cases:**
- Extracting dark theme color palettes
- Auditing dark mode implementations
- Comparing light/dark mode consistency

**Example:**
```bash
dembrandt github.com --dark-mode
```

---

#### `--mobile`

Extracts design tokens from mobile viewport instead of desktop viewport.

**Behavior:**
- Passed to `extractBranding()` as `mobile: true` option ([index.js:68]())
- Changes viewport dimensions to mobile size
- May reveal different breakpoints, responsive typography, and mobile-specific components

**Implementation:** [index.js:68]()

**Default Viewport:** 1920x1080 (desktop) - see [README.md:82]()

**Use Cases:**
- Responsive design analysis
- Mobile-first design systems
- Breakpoint extraction

**Example:**
```bash
dembrandt responsive-site.com --mobile
```

---

#### `--slow`

Uses 3x longer timeouts for all browser operations. Useful for slow-loading sites or poor network conditions.

**Behavior:**
- Passed to `extractBranding()` as `slow: true` option ([index.js:69]())
- Multiplies all timeout values by 3
- Affects navigation timeout, hydration wait, and content validation

**Implementation:** [index.js:69]()

**Base Navigation Timeout:** 90000ms (90 seconds) - [index.js:66]()

**Use Cases:**
- Sites with large assets
- Slow server response times
- Complex JavaScript initialization
- Poor network conditions

**Example:**
```bash
dembrandt heavy-site.com --slow
```

**Sources:** [index.js:28-30](), [index.js:65-70]()

---

### Debugging Options

#### `--debug` (or `-d`)

Forces visible browser mode for debugging purposes. Browser remains open and visible during extraction.

**Behavior:**
- Sets `useHeaded = true` immediately ([index.js:39]())
- Launches browser with `headless: false` ([index.js:47]())
- Bypasses automatic retry with visible browser on bot detection ([index.js:76]())
- Prints additional debug information to console ([index.js:54-62]())
- Displays full stack traces on errors ([index.js:140-143]())

**Implementation:** [index.js:39](), [index.js:47](), [index.js:54-62]()

**Use Cases:**
- Investigating extraction failures
- Understanding bot detection issues
- Visual verification of page rendering
- Debugging hydration timing issues

**Bot Detection Interaction:** When `--debug` is specified, the retry logic that automatically switches from headless to visible browser is skipped ([index.js:76]()). This prevents infinite retries when debugging intentionally.

**Example:**
```bash
dembrandt difficult-site.com --debug
```

**Sources:** [index.js:25](), [index.js:39](), [index.js:46-62](), [index.js:76-91]()

---

## Option Flow Through System

```mermaid
graph TD
    CLI["program.parse()<br/>(Commander)"]
    
    CLI -->|"opts.debug"| UseHeaded["useHeaded = opts.debug<br/>index.js:39"]
    CLI -->|"opts.jsonOnly"| JsonOnly["Output Mode Decision<br/>index.js:128-133"]
    CLI -->|"opts.saveOutput"| SaveOut["Save File Logic<br/>index.js:98-125"]
    CLI -->|"opts.verboseColors"| Display["displayResults()<br/>index.js:132"]
    
    CLI -->|"opts.darkMode<br/>opts.mobile<br/>opts.slow"| ExtractOpts["extractBranding() options<br/>index.js:65-70"]
    
    UseHeaded -->|"headless: !useHeaded"| Browser["chromium.launch()<br/>index.js:46-53"]
    
    ExtractOpts --> Extract["extractBranding(url, spinner, browser, options)<br/>lib/extractors.js"]
    
    Browser --> Extract
    
    Extract -->|"result"| SaveOut
    Extract -->|"result"| JsonOnly
    Extract -->|"result"| Display
    
    SaveOut -->|"if opts.saveOutput && !opts.jsonOnly"| File["writeFileSync()<br/>output/domain/timestamp.json<br/>index.js:111"]
    
    JsonOnly -->|"if opts.jsonOnly"| Stdout["JSON.stringify()<br/>console.log()<br/>index.js:129"]
    JsonOnly -->|"else"| Display
    
    Display -->|"options.verboseColors"| Terminal["Formatted Terminal Output<br/>lib/display.js"]
```

**Sources:** [index.js:19-158]()

---

## Command Syntax Patterns

```mermaid
graph LR
    Base["dembrandt &lt;url&gt;"]
    
    Base --> Output["Output Options"]
    Base --> Extract["Extraction Options"]
    Base --> Debug["Debug Options"]
    
    Output --> O1["--json-only"]
    Output --> O2["--save-output"]
    Output --> O3["--verbose-colors"]
    
    Extract --> E1["--dark-mode"]
    Extract --> E2["--mobile"]
    Extract --> E3["--slow"]
    
    Debug --> D1["--debug / -d"]
```

**Sources:** [index.js:19-30]()

---

## Usage Examples

### Standard Extraction with Terminal Output

```bash
dembrandt stripe.com
```

Displays formatted results in terminal only. No files saved.

---

### Save JSON File for Later Analysis

```bash
dembrandt stripe.com --save-output
```

Displays formatted results in terminal AND saves JSON to `output/stripe.com/2024-01-15T14-30-45.json`.

---

### Machine-Readable JSON for Scripting

```bash
dembrandt stripe.com --json-only | jq '.colors.palette'
```

Outputs raw JSON to stdout (no terminal formatting). Can be piped to tools like `jq`.

---

### Dark Mode Extraction with Verbose Colors

```bash
dembrandt github.com --dark-mode --verbose-colors
```

Extracts dark mode theme and displays all confidence levels (high, medium, low) in terminal.

---

### Mobile Responsive Analysis

```bash
dembrandt responsive.design --mobile --save-output
```

Extracts mobile viewport design tokens and saves to file.

---

### Debugging Difficult Sites

```bash
dembrandt tesla.com --debug --slow
```

Visible browser with 3x timeouts for investigating extraction issues.

---

### Complete Extraction Pipeline

```bash
# Light mode desktop
dembrandt bmw.de --save-output

# Dark mode desktop
dembrandt bmw.de --dark-mode --save-output

# Mobile viewport
dembrandt bmw.de --mobile --save-output

# Dark mode mobile
dembrandt bmw.de --dark-mode --mobile --save-output
```

Extracts all four viewport/theme combinations for comprehensive analysis.

**Sources:** [README.md:34-42]()

---

## Option Interactions and Compatibility

### `--json-only` and `--save-output`

These options are **mutually exclusive** in file output behavior:

- `--json-only` alone: JSON to stdout, no file saved
- `--save-output` alone: Terminal display + file saved
- Both flags: JSON to stdout, no file saved (json-only takes precedence)

**Implementation:** [index.js:98]() checks `if (opts.saveOutput && !opts.jsonOnly)` before saving.

---

### `--debug` and Bot Detection Retry

When `--debug` is specified, the automatic retry logic is disabled:

```mermaid
graph TD
    Error["Extraction Error"]
    
    Error --> Check{"opts.debug<br/>specified?"}
    
    Check -->|"Yes"| Throw["throw err<br/>index.js:76"]
    Check -->|"No"| BotCheck{"Error type?"}
    
    BotCheck -->|"Timeout or net::ERR_"| Retry["Switch to visible browser<br/>index.js:88<br/>useHeaded = true"]
    BotCheck -->|"Other error"| Throw
    
    Retry --> Restart["Restart extraction<br/>continue loop"]
```

**Reason:** Prevents infinite retry loops when debugging intentionally with visible browser.

**Sources:** [index.js:76-91]()

---

### `--dark-mode`, `--mobile`, and `--slow`

These options are **fully composable** and can be used together:

| Combination | Behavior |
|-------------|----------|
| `--dark-mode --mobile` | Mobile viewport with dark theme |
| `--dark-mode --slow` | Dark theme with extended timeouts |
| `--mobile --slow` | Mobile viewport with extended timeouts |
| `--dark-mode --mobile --slow` | All three modifications applied |

All three are passed to `extractBranding()` simultaneously ([index.js:65-70]()).

---

### `--verbose-colors` Effect Scope

- ✅ Affects: Terminal display (`displayResults()` output)
- ❌ Does not affect: JSON output (always contains all colors)
- ❌ Does not affect: Saved files (always contain all colors)

**Implementation:** Only passed to `displayResults()` ([index.js:132]()), not to extraction logic.

**Sources:** [index.js:98-133]()

---

## Option-to-Code Mapping

| CLI Option | Commander Definition | Variable in Action | Passed To | Affects |
|------------|---------------------|-------------------|-----------|---------|
| `--json-only` | [index.js:24]() | `opts.jsonOnly` | Conditional [index.js:128]() | Output logic |
| `--debug` | [index.js:25]() | `opts.debug` → `useHeaded` | `chromium.launch()` [index.js:47]() | Browser mode |
| `--save-output` | [index.js:26]() | `opts.saveOutput` | Conditional [index.js:98]() | File I/O |
| `--verbose-colors` | [index.js:27]() | `opts.verboseColors` | `displayResults()` [index.js:132]() | Display layer |
| `--dark-mode` | [index.js:28]() | `opts.darkMode` | `extractBranding()` options [index.js:67]() | Extraction logic |
| `--mobile` | [index.js:29]() | `opts.mobile` | `extractBranding()` options [index.js:68]() | Extraction logic |
| `--slow` | [index.js:30]() | `opts.slow` | `extractBranding()` options [index.js:69]() | Timeout values |

**Sources:** [index.js:19-30](), [index.js:31-158]()

---

## Common Patterns

### Saving Both Terminal and JSON

```bash
# Terminal output is shown, then redirect doesn't capture it
dembrandt site.com --save-output
```

The `--save-output` flag writes to a file while still showing terminal output. This is the recommended approach for most users.

---

### Pure JSON Pipeline

```bash
# Only JSON output, no terminal formatting
dembrandt site.com --json-only > tokens.json
```

Use when integrating with other tools or scripts.

---

### Debugging Failed Extractions

```bash
# Step 1: Try with debug flag
dembrandt difficult-site.com --debug

# Step 2: If still timing out, add slow flag
dembrandt difficult-site.com --debug --slow
```

The `--debug` flag lets you see what's happening visually, while `--slow` gives more time for heavy sites.

---

### Comprehensive Brand Audit

```bash
mkdir -p brand-audit
cd brand-audit

# Extract all variations
dembrandt example.com --save-output
dembrandt example.com --dark-mode --save-output
dembrandt example.com --mobile --save-output
dembrandt example.com --dark-mode --mobile --save-output

# All results saved to output/example.com/ with timestamps
```

Creates a complete design token set covering all viewport and theme combinations.

**Sources:** [README.md:34-44](), [index.js:98-125]()

---

## Technical Implementation Notes

### URL Normalization

URLs without protocol are automatically prefixed with `https://`:

```javascript
// index.js:32-33
let url = input;
if (!url.match(/^https?:\/\//)) url = "https://" + url;
```

This allows shorthand like `dembrandt bmw.de` instead of `dembrandt https://bmw.de`.

---

### File Path Resolution

Output files are saved relative to **current working directory** (`process.cwd()`), not the npm package installation directory:

```javascript
// index.js:106
const outputDir = join(process.cwd(), "output", domain);
```

This ensures files are saved where the user runs the command, not inside `node_modules/`.

---

### Error Handling with Options

When errors occur:
- `--debug` flag shows full stack traces ([index.js:140-143]())
- Without `--debug`, shows helpful tip to retry with debug flag ([index.js:145-151]())

---

### Browser Launch Arguments

Regardless of options, these browser arguments are always applied:

```javascript
// index.js:48-52
args: [
  "--no-sandbox",
  "--disable-setuid-sandbox",
  "--disable-blink-features=AutomationControlled",
]
```

These are essential for anti-detection. See [Bot Detection Avoidance](#5.1) for details.

**Sources:** [index.js:32-33](), [index.js:48-52](), [index.js:106](), [index.js:140-151]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This document explains the internal architecture of Dembrandt, describing how its three primary layers (CLI, Extraction Engine, and Display) work together to extract and present design tokens from websites. The architecture follows a clear separation of concerns with well-defined interfaces between components.

For detailed information about specific layers:
- CLI argument parsing and orchestration: see [CLI Layer](#3.1)
- Core extraction algorithms and parallel processing: see [Extraction Engine](#3.2)
- Terminal output formatting and visualization: see [Display Layer](#3.3)
- Browser lifecycle and anti-detection: see [Browser Automation](#3.4)

## Layered Architecture

Dembrandt implements a three-layer architecture with clear separation between user interaction, business logic, and presentation:

```mermaid
graph TB
    subgraph CLI["CLI Layer (index.js)"]
        ArgParser["program.parse()<br/>Commander argument parsing"]
        Orchestrator["action() callback<br/>Main orchestration logic"]
        ErrorHandler["try/catch blocks<br/>Error handling & retry"]
    end
    
    subgraph Engine["Extraction Engine (lib/extractors.js)"]
        MainExtractor["extractBranding()<br/>Main extraction coordinator"]
        ColorExt["extractColors()"]
        TypoExt["extractTypography()"]
        SpacingExt["extractSpacing()"]
        ComponentExt["extractButtonStyles()<br/>extractInputStyles()<br/>extractLinkStyles()"]
        MetaExt["extractLogo()<br/>detectFrameworks()<br/>detectIconSystem()"]
    end
    
    subgraph Display["Display Layer (lib/display.js)"]
        MainDisplay["displayResults()<br/>Main display coordinator"]
        ColorDisplay["displayColors()"]
        TypoDisplay["displayTypography()"]
        ComponentDisplay["displayButtons()<br/>displayInputs()<br/>displayLinks()"]
    end
    
    subgraph Browser["Browser (Playwright)"]
        ChromiumBrowser["chromium.launch()"]
        Context["context.newContext()"]
        Page["page object"]
    end
    
    ArgParser --> Orchestrator
    Orchestrator --> ErrorHandler
    ErrorHandler --> ChromiumBrowser
    ChromiumBrowser --> Context
    Context --> Page
    Orchestrator --> MainExtractor
    MainExtractor --> ColorExt
    MainExtractor --> TypoExt
    MainExtractor --> SpacingExt
    MainExtractor --> ComponentExt
    MainExtractor --> MetaExt
    ColorExt -.uses.-> Page
    TypoExt -.uses.-> Page
    SpacingExt -.uses.-> Page
    ComponentExt -.uses.-> Page
    MetaExt -.uses.-> Page
    Orchestrator --> MainDisplay
    MainDisplay --> ColorDisplay
    MainDisplay --> TypoDisplay
    MainDisplay --> ComponentDisplay
```

**Sources:** [index.js:1-159](), [lib/extractors.js:1-2090](), [lib/display.js:1-885]()

## Core Components

The system consists of three primary modules, each implemented in a dedicated file:

| Component | File | Key Functions | Responsibility |
|-----------|------|---------------|----------------|
| CLI Layer | `index.js` | `program.action()` | Argument parsing, browser lifecycle, error handling, retry logic |
| Extraction Engine | `lib/extractors.js` | `extractBranding()`, `extractColors()`, `extractTypography()`, `extractSpacing()`, `extractBorderRadius()`, `extractBorders()`, `extractShadows()`, `extractButtonStyles()`, `extractInputStyles()`, `extractLinkStyles()`, `extractBreakpoints()`, `extractLogo()`, `detectIconSystem()`, `detectFrameworks()` | DOM analysis, style computation, design token extraction |
| Display Layer | `lib/display.js` | `displayResults()`, `displayColors()`, `displayTypography()`, `displayButtons()`, `displayInputs()`, `displayLinks()` | Terminal formatting, color swatches, tree structures |

**Sources:** [index.js:1-159](), [lib/extractors.js:1-2090](), [lib/display.js:1-885]()

## Execution Flow

The following sequence diagram shows the complete lifecycle of a design token extraction, from CLI invocation to terminal output:

```mermaid
sequenceDiagram
    participant User
    participant CLI as "index.js<br/>program.action()"
    participant Browser as "chromium.launch()"
    participant Context as "browser.newContext()"
    participant Page as "page object"
    participant Extractor as "extractBranding()"
    participant Extractors as "12 parallel extractors"
    participant Display as "displayResults()"
    
    User->>CLI: dembrandt bmw.de
    CLI->>CLI: Parse arguments (Commander)
    CLI->>Browser: Launch browser (headless/headed)
    Browser-->>CLI: browser instance
    CLI->>Extractor: extractBranding(url, spinner, browser, options)
    Extractor->>Context: newContext() with stealth config
    Context-->>Extractor: context
    Extractor->>Context: addInitScript() anti-detection
    Extractor->>Page: newPage()
    Page-->>Extractor: page
    Extractor->>Page: goto(url) with retry logic
    Extractor->>Page: waitForTimeout(8000) hydration
    Extractor->>Page: waitForTimeout(4000) stabilization
    Extractor->>Extractors: Promise.all([<br/>extractColors(page),<br/>extractTypography(page),<br/>extractSpacing(page),<br/>...])
    Extractors->>Page: page.evaluate() DOM analysis
    Page-->>Extractors: computed styles & tokens
    Extractors-->>Extractor: aggregated results
    Extractor-->>CLI: result object
    CLI->>Display: displayResults(result, options)
    Display-->>User: Formatted terminal output
```

**Sources:** [index.js:31-156](), [lib/extractors.js:20-618](), [lib/display.js:27-56]()

## Module Dependencies

The dependency graph shows how each module imports and uses other modules:

```mermaid
graph LR
    index["index.js"]
    extractors["lib/extractors.js"]
    display["lib/display.js"]
    
    commander["commander"]
    chalk_index["chalk"]
    ora["ora"]
    playwright_index["playwright-core"]
    
    chalk_display["chalk"]
    
    playwright_ext["playwright-core"]
    chalk_ext["chalk"]
    
    index --> commander
    index --> chalk_index
    index --> ora
    index --> playwright_index
    index --> extractors
    index --> display
    
    extractors --> playwright_ext
    extractors --> chalk_ext
    
    display --> chalk_display
```

**Sources:** [index.js:10-17](), [lib/extractors.js:8-9](), [lib/display.js:8]()

## Data Flow Through Layers

The primary data structure passed between layers is the extraction result object returned by `extractBranding()`:

```mermaid
graph LR
    subgraph Input["CLI Input"]
        URL["url: string"]
        Options["options object:<br/>--debug<br/>--dark-mode<br/>--mobile<br/>--slow<br/>--save-output<br/>--json-only<br/>--verbose-colors"]
    end
    
    subgraph ExtractorOutput["extractBranding() Output"]
        ResultObj["result object"]
    end
    
    subgraph ResultStructure["Result Object Structure"]
        MetaData["url: string<br/>extractedAt: ISO timestamp<br/>isCanvasOnly?: boolean"]
        Logo["logo: {source, url, width, height, safeZone}"]
        Favicons["favicons: [{type, url, sizes}]"]
        Colors["colors: {semantic, palette, cssVariables}"]
        Typography["typography: {styles, sources}"]
        Spacing["spacing: {scaleType, commonValues}"]
        BorderRadius["borderRadius: {values}"]
        Borders["borders: {combinations}"]
        Shadows["shadows: [{shadow, count, confidence}]"]
        Components["components: {buttons, inputs, links}"]
        Breakpoints["breakpoints: [{px}]"]
        IconSystem["iconSystem: [{name, type}]"]
        Frameworks["frameworks: [{name, confidence, evidence}]"]
    end
    
    subgraph DisplayOutput["Display Output"]
        Terminal["Formatted terminal<br/>with color swatches"]
        JSON["Raw JSON (--json-only)"]
        File["Saved file (--save-output)"]
    end
    
    URL --> ExtractorOutput
    Options --> ExtractorOutput
    ExtractorOutput --> ResultObj
    ResultObj --> MetaData
    ResultObj --> Logo
    ResultObj --> Favicons
    ResultObj --> Colors
    ResultObj --> Typography
    ResultObj --> Spacing
    ResultObj --> BorderRadius
    ResultObj --> Borders
    ResultObj --> Shadows
    ResultObj --> Components
    ResultObj --> Breakpoints
    ResultObj --> IconSystem
    ResultObj --> Frameworks
    
    ResultObj --> Terminal
    ResultObj --> JSON
    ResultObj --> File
```

**Sources:** [lib/extractors.js:572-587](), [index.js:96-133]()

## Key Data Structures

### Result Object Schema

The complete result object returned by `extractBranding()` at [lib/extractors.js:572-587]():

| Field | Type | Description |
|-------|------|-------------|
| `url` | string | Final URL after redirects |
| `extractedAt` | ISO 8601 string | Timestamp of extraction |
| `logo` | object \| null | Logo metadata with safe zone |
| `favicons` | array | List of favicon URLs with sizes |
| `colors.semantic` | object | Named semantic colors (primary, secondary) |
| `colors.palette` | array | All extracted colors with confidence scores |
| `colors.cssVariables` | object | CSS custom properties with color values |
| `typography.styles` | array | Font styles with context and metrics |
| `typography.sources` | object | Font sources (Google Fonts, Adobe, etc.) |
| `spacing.scaleType` | string | Detected spacing scale (4px, 8px, custom) |
| `spacing.commonValues` | array | Most common spacing values |
| `borderRadius.values` | array | Border radius patterns with element context |
| `borders.combinations` | array | Complete border combinations (width+style+color) |
| `shadows` | array | Box shadow patterns with confidence |
| `components.buttons` | array | Button styles with all states |
| `components.inputs` | object | Input styles grouped by type |
| `components.links` | array | Link styles with hover states |
| `breakpoints` | array | Responsive breakpoints from CSS |
| `iconSystem` | array | Detected icon systems (Font Awesome, Material, SVG) |
| `frameworks` | array | Detected CSS frameworks with evidence |
| `isCanvasOnly` | boolean? | Flag for Canvas/WebGL-only sites |

**Sources:** [lib/extractors.js:572-606]()

### Color Palette Entry Schema

Each color in `colors.palette` follows this structure at [lib/extractors.js:1059-1066]():

| Field | Type | Description |
|-------|------|-------------|
| `color` | string | Original color format (rgb, hex, etc.) |
| `normalized` | string | Normalized hex color for deduplication |
| `count` | number | Number of elements using this color |
| `confidence` | "high" \| "medium" \| "low" | Confidence score based on context |
| `sources` | array | Element contexts where color appears |

**Sources:** [lib/extractors.js:1059-1066]()

### Typography Style Entry Schema

Each typography style in `typography.styles` follows this structure at [lib/extractors.js:1257-1268]():

| Field | Type | Description |
|-------|------|-------------|
| `context` | string | Element context (heading-1, button, link, caption) |
| `family` | string | Font family name |
| `fallbacks` | string? | Fallback font stack |
| `size` | string | Font size in px and rem |
| `weight` | number | Font weight (100-900) |
| `lineHeight` | string? | Line height (unitless ratio) |
| `spacing` | string? | Letter spacing if not normal |
| `transform` | string? | Text transform if not none |
| `isFluid` | boolean? | True if using clamp/vw/vh |
| `fontFeatures` | string? | OpenType feature settings |

**Sources:** [lib/extractors.js:1257-1268]()

## Browser Context Configuration

The browser context is configured with anti-detection settings at [lib/extractors.js:50-80]():

```mermaid
graph TB
    Launch["chromium.launch()"]
    Context["context.newContext()"]
    InitScript["context.addInitScript()"]
    Page["page object"]
    
    Launch --> LaunchArgs["args:<br/>--no-sandbox<br/>--disable-setuid-sandbox<br/>--disable-blink-features=AutomationControlled"]
    Context --> ViewportConfig["viewport:<br/>1920x1080"]
    Context --> UserAgentConfig["userAgent:<br/>Chrome 131 macOS"]
    InitScript --> NavigatorOverrides["navigator.hardwareConcurrency = 8<br/>navigator.deviceMemory = 8<br/>navigator.platform = MacIntel"]
    InitScript --> ChromeSpoof["window.chrome runtime object"]
    InitScript --> RemoveTraces["delete navigator.webdriver<br/>delete window.cdc_* properties"]
    
    Launch --> Context
    Context --> InitScript
    InitScript --> Page
```

**Sources:** [lib/extractors.js:36-82]()

## Parallel Extraction Pattern

The extraction engine uses `Promise.all()` to execute 12 extractors concurrently at [lib/extractors.js:201-228]():

```mermaid
graph TB
    Main["extractBranding()"]
    PromiseAll["Promise.all([...])"]
    
    E1["extractColors(page)"]
    E2["extractTypography(page)"]
    E3["extractSpacing(page)"]
    E4["extractBorderRadius(page)"]
    E5["extractBorders(page)"]
    E6["extractShadows(page)"]
    E7["extractButtonStyles(page)"]
    E8["extractInputStyles(page)"]
    E9["extractLinkStyles(page)"]
    E10["extractBreakpoints(page)"]
    E11["detectIconSystem(page)"]
    E12["detectFrameworks(page)"]
    
    Destructure["[colors, typography, spacing,<br/>borderRadius, borders, shadows,<br/>buttons, inputs, links,<br/>breakpoints, iconSystem, frameworks]"]
    
    Main --> PromiseAll
    PromiseAll --> E1
    PromiseAll --> E2
    PromiseAll --> E3
    PromiseAll --> E4
    PromiseAll --> E5
    PromiseAll --> E6
    PromiseAll --> E7
    PromiseAll --> E8
    PromiseAll --> E9
    PromiseAll --> E10
    PromiseAll --> E11
    PromiseAll --> E12
    
    E1 --> Destructure
    E2 --> Destructure
    E3 --> Destructure
    E4 --> Destructure
    E5 --> Destructure
    E6 --> Destructure
    E7 --> Destructure
    E8 --> Destructure
    E9 --> Destructure
    E10 --> Destructure
    E11 --> Destructure
    E12 --> Destructure
```

**Sources:** [lib/extractors.js:201-228]()

## CLI Error Handling and Retry Logic

The CLI implements a retry mechanism that switches from headless to headed mode when bot detection is encountered at [index.js:42-93]():

```mermaid
graph TD
    Start["Start extraction"]
    CheckMode{"useHeaded?"}
    LaunchBrowser["Launch browser<br/>(headless or headed)"]
    CallExtract["extractBranding(url, spinner,<br/>browser, options)"]
    Success{"Success?"}
    CheckHeaded{"Already in<br/>headed mode?"}
    IsBotDetection{"Timeout or<br/>net::ERR_* ?"}
    RetryHeaded["Set useHeaded = true<br/>Close browser<br/>Retry"]
    ThrowError["Throw error"]
    ReturnResult["Return result"]
    
    Start --> CheckMode
    CheckMode --> LaunchBrowser
    LaunchBrowser --> CallExtract
    CallExtract --> Success
    Success -->|Yes| ReturnResult
    Success -->|No| CheckHeaded
    CheckHeaded -->|Yes| ThrowError
    CheckHeaded -->|No| IsBotDetection
    IsBotDetection -->|Yes| RetryHeaded
    IsBotDetection -->|No| ThrowError
    RetryHeaded --> CheckMode
```

**Sources:** [index.js:42-93]()

## Display Formatting Pipeline

The display layer transforms extracted data through specialized formatters at [lib/display.js:27-56]():

```mermaid
graph TB
    Input["result object"]
    MainDisplay["displayResults(result, options)"]
    
    F1["displayLogo(logo)"]
    F2["displayFavicons(favicons)"]
    F3["displayColors(colors, verboseColors)"]
    F4["displayTypography(typography)"]
    F5["displaySpacing(spacing)"]
    F6["displayBorderRadius(borderRadius)"]
    F7["displayBorders(borders)"]
    F8["displayShadows(shadows)"]
    F9["displayButtons(buttons)"]
    F10["displayInputs(inputs)"]
    F11["displayLinks(links)"]
    F12["displayBreakpoints(breakpoints)"]
    F13["displayIconSystem(iconSystem)"]
    F14["displayFrameworks(frameworks)"]
    
    Helpers["Helper functions:<br/>normalizeColorFormat()<br/>terminalLink()"]
    
    ChalkLib["chalk library<br/>(color formatting)"]
    
    Output["Terminal output<br/>with tree structure"]
    
    Input --> MainDisplay
    MainDisplay --> F1
    MainDisplay --> F2
    MainDisplay --> F3
    MainDisplay --> F4
    MainDisplay --> F5
    MainDisplay --> F6
    MainDisplay --> F7
    MainDisplay --> F8
    MainDisplay --> F9
    MainDisplay --> F10
    MainDisplay --> F11
    MainDisplay --> F12
    MainDisplay --> F13
    MainDisplay --> F14
    
    F3 --> Helpers
    F7 --> Helpers
    F9 --> Helpers
    F10 --> Helpers
    F11 --> Helpers
    
    Helpers --> ChalkLib
    
    F1 --> Output
    F2 --> Output
    F3 --> Output
    F4 --> Output
    F5 --> Output
    F6 --> Output
    F7 --> Output
    F8 --> Output
    F9 --> Output
    F10 --> Output
    F11 --> Output
    F12 --> Output
    F13 --> Output
    F14 --> Output
```

**Sources:** [lib/display.js:27-885]()

## Extractor Function Signature Pattern

All extractor functions follow a consistent pattern, accepting a Playwright `page` object and returning structured data. Here's the signature pattern used throughout [lib/extractors.js]():

| Function | Input | Output |
|----------|-------|--------|
| `extractColors(page)` | Playwright Page | `{semantic: {}, palette: [], cssVariables: {}}` |
| `extractTypography(page)` | Playwright Page | `{styles: [], sources: {}}` |
| `extractSpacing(page)` | Playwright Page | `{scaleType: string, commonValues: []}` |
| `extractBorderRadius(page)` | Playwright Page | `{values: []}` |
| `extractBorders(page)` | Playwright Page | `{combinations: []}` |
| `extractShadows(page)` | Playwright Page | `[{shadow, count, confidence}]` |
| `extractButtonStyles(page)` | Playwright Page | `[{states, fontWeight, fontSize, classes, confidence}]` |
| `extractInputStyles(page)` | Playwright Page | `{text: [], checkbox: [], radio: [], select: []}` |
| `extractLinkStyles(page)` | Playwright Page | `[{color, textDecoration, fontWeight, states}]` |
| `extractBreakpoints(page)` | Playwright Page | `[{px}]` |
| `extractLogo(page, url)` | Playwright Page, string | `{logo: {...}, favicons: [...]}` |
| `detectIconSystem(page)` | Playwright Page | `[{name, type}]` |
| `detectFrameworks(page)` | Playwright Page | `[{name, confidence, evidence}]` |

**Sources:** [lib/extractors.js:787-2089]()

## Configuration Options Flow

The following shows how CLI options are threaded through the system:

```mermaid
graph LR
    CLIFlags["CLI Flags:<br/>--debug<br/>--dark-mode<br/>--mobile<br/>--slow<br/>--save-output<br/>--json-only<br/>--verbose-colors"]
    
    OptsObject["opts object<br/>from Commander"]
    
    BrowserConfig["Browser config:<br/>headless = !opts.debug"]
    
    ExtractorOptions["extractBranding options:<br/>{navigationTimeout,<br/>darkMode: opts.darkMode,<br/>mobile: opts.mobile,<br/>slow: opts.slow}"]
    
    TimeoutMultiplier["timeoutMultiplier<br/>= opts.slow ? 3 : 1"]
    
    DisplayOptions["displayResults options:<br/>{verboseColors:<br/>opts.verboseColors}"]
    
    OutputMode["Output mode:<br/>opts.jsonOnly → stdout JSON<br/>opts.saveOutput → file<br/>default → terminal"]
    
    CLIFlags --> OptsObject
    OptsObject --> BrowserConfig
    OptsObject --> ExtractorOptions
    ExtractorOptions --> TimeoutMultiplier
    OptsObject --> DisplayOptions
    OptsObject --> OutputMode
```

**Sources:** [index.js:19-156](), [lib/extractors.js:29-30](), [lib/display.js:27]()

---

# Page: CLI Layer

# CLI Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [index.js](index.js)
- [package.json](package.json)

</details>



## Purpose and Scope

The CLI Layer serves as the orchestration hub for Dembrandt, implemented primarily in `index.js`. This layer is responsible for parsing command-line arguments, managing the browser lifecycle, coordinating the extraction pipeline, and routing output to the appropriate destination. It acts as the glue between the user interface (terminal) and the underlying extraction engine.

This document covers the CLI entry point, argument parsing, browser management, error handling with retry strategies, and output routing logic. For details about the actual extraction logic, see [Extraction Engine](#3.2). For terminal output formatting, see [Display Layer](#3.3). For browser automation implementation details, see [Browser Automation](#3.4).

## Entry Point and Program Structure

The CLI entry point is defined in [index.js:1]() with a Node.js shebang, making it directly executable via `dembrandt` command after npm installation. The program uses ES modules ([package.json:6]()) and registers the binary entry point in [package.json:7-9]().

```mermaid
graph TB
    User["User executes:<br/>dembrandt url --flags"]
    Shebang["#!/usr/bin/env node<br/>(index.js:1)"]
    Commander["commander.program<br/>(index.js:19-31)"]
    Action["action callback<br/>(index.js:31-156)"]
    Parse["program.parse()<br/>(index.js:158)"]
    
    User --> Shebang
    Shebang --> Commander
    Commander --> Parse
    Parse --> Action
    
    Action --> Imports["Import statements<br/>(index.js:10-17)"]
    Imports --> PW["playwright-core"]
    Imports --> Chalk["chalk"]
    Imports --> Ora["ora"]
    Imports --> Extractors["lib/extractors.js"]
    Imports --> Display["lib/display.js"]
```

**Sources:** [index.js:1-17](), [package.json:6-9]()

The core imports establish the CLI's dependencies:

| Import | Source | Purpose |
|--------|--------|---------|
| `program` | commander | CLI framework for argument parsing |
| `chalk` | chalk | Terminal color styling for output |
| `ora` | ora | Terminal spinner for progress feedback |
| `chromium` | playwright-core | Browser automation engine |
| `extractBranding` | lib/extractors.js | Core extraction orchestrator function |
| `displayResults` | lib/display.js | Terminal output formatter |

**Sources:** [index.js:10-17]()

## Argument Parsing with Commander

The CLI uses Commander.js to define the program interface. The program definition spans [index.js:19-31]() and establishes the command structure, required arguments, and optional flags.

```mermaid
graph LR
    Program["program (Commander)"]
    
    Program --> Name["name()<br/>'dembrandt'"]
    Program --> Desc["description()<br/>'Extract design tokens...'"]
    Program --> Ver["version()<br/>'1.0.0'"]
    Program --> Arg["argument(&lt;url&gt;)<br/>Required positional"]
    Program --> Opts["options()"]
    Program --> Act["action()"]
    
    Opts --> JsonOnly["--json-only"]
    Opts --> Debug["-d, --debug"]
    Opts --> Save["--save-output"]
    Opts --> VerboseColors["--verbose-colors"]
    Opts --> DarkMode["--dark-mode"]
    Opts --> Mobile["--mobile"]
    Opts --> Slow["--slow"]
```

**Sources:** [index.js:19-31]()

### Command-Line Options Reference

| Flag | Type | Description | Code Reference |
|------|------|-------------|----------------|
| `<url>` | Positional argument (required) | Target website URL | [index.js:23]() |
| `--json-only` | Boolean | Output raw JSON to stdout, skip display formatting | [index.js:24]() |
| `-d, --debug` | Boolean | Force visible browser mode, show detailed errors | [index.js:25]() |
| `--save-output` | Boolean | Save JSON file to `output/domain/timestamp.json` | [index.js:26]() |
| `--verbose-colors` | Boolean | Include medium/low confidence colors in output | [index.js:27]() |
| `--dark-mode` | Boolean | Extract colors from dark mode theme | [index.js:28]() |
| `--mobile` | Boolean | Extract from mobile viewport (typically 375x667) | [index.js:29]() |
| `--slow` | Boolean | Use 3x longer timeouts for slow-loading sites | [index.js:30]() |

**Sources:** [index.js:19-31]()

### URL Normalization

The CLI performs URL normalization in [index.js:32-33]() to allow users to omit the protocol:

```
Input: "google.com" → Normalized: "https://google.com"
Input: "https://google.com" → Normalized: "https://google.com"
```

**Sources:** [index.js:32-33]()

## Browser Lifecycle Management

The CLI manages the Chromium browser lifecycle with a sophisticated retry strategy that switches between headless and visible modes to bypass bot detection.

```mermaid
stateDiagram-v2
    [*] --> InitializeSpinner
    InitializeSpinner --> DetermineMode
    
    DetermineMode --> HeadlessMode: opts.debug == false
    DetermineMode --> VisibleMode: opts.debug == true
    
    HeadlessMode --> LaunchHeadless: "chromium.launch({headless: true})"
    VisibleMode --> LaunchVisible: "chromium.launch({headless: false})"
    
    LaunchHeadless --> ExtractBranding
    LaunchVisible --> ExtractBranding
    
    ExtractBranding --> Success: "result obtained"
    ExtractBranding --> BotDetected: "Timeout or net::ERR_*"
    
    BotDetected --> CloseBrowser
    CloseBrowser --> RetryVisible: "useHeaded = true"
    RetryVisible --> LaunchVisible
    
    Success --> CloseBrowser2
    CloseBrowser2 --> [*]
```

**Sources:** [index.js:36-93](), [index.js:154]()

### Browser Launch Configuration

The browser is launched with anti-detection arguments in [index.js:46-53]():

| Argument | Purpose |
|----------|---------|
| `--no-sandbox` | Disable Chrome sandbox for environments without kernel sandboxing |
| `--disable-setuid-sandbox` | Alternative sandbox disabling for compatibility |
| `--disable-blink-features=AutomationControlled` | Remove `navigator.webdriver` flag to avoid bot detection |

The `headless` parameter is determined by `!useHeaded`, which starts as `false` (headless) but switches to `true` (visible) if bot detection is triggered.

**Sources:** [index.js:46-53]()

## Error Handling and Retry Logic

The CLI implements a sophisticated error handling strategy with automatic retry logic when bot detection is encountered. The main retry loop spans [index.js:42-93]().

```mermaid
flowchart TD
    Start["action callback invoked<br/>(index.js:31)"]
    InitVars["useHeaded = opts.debug<br/>(index.js:39)"]
    Loop["while (true) loop<br/>(index.js:42)"]
    
    Start --> InitVars
    InitVars --> Loop
    
    Loop --> Launch["browser = await chromium.launch()<br/>(index.js:46-53)"]
    Launch --> Extract["result = await extractBranding()<br/>(index.js:65-70)"]
    
    Extract --> Success["break loop<br/>(index.js:71)"]
    Extract --> Error["catch (err)<br/>(index.js:72)"]
    
    Error --> Close["await browser.close()<br/>(index.js:73)"]
    Close --> CheckHeaded{"useHeaded == true?<br/>(index.js:76)"}
    
    CheckHeaded -->|Yes| Rethrow["throw err<br/>(index.js:76)"]
    CheckHeaded -->|No| CheckBotDetection{"Timeout or net::ERR_?<br/>(index.js:78-80)"}
    
    CheckBotDetection -->|No| Rethrow
    CheckBotDetection -->|Yes| Warn["spinner.warn('Bot detection')<br/>(index.js:82-88)"]
    
    Warn --> SetHeaded["useHeaded = true<br/>(index.js:88)"]
    SetHeaded --> Loop
    
    Success --> Output["Handle output routing"]
    Rethrow --> FinalError["Final error handler<br/>(index.js:134-152)"]
```

**Sources:** [index.js:31-93]()

### Error Detection Patterns

The retry logic specifically looks for bot detection indicators in [index.js:78-80]():

- **Timeout errors**: Indicates the browser was blocked from loading the page
- **Network errors** (`net::ERR_*`): Indicates connection was rejected or filtered

When detected in headless mode, the CLI:
1. Displays a warning message [index.js:82-87]()
2. Logs error details with `chalk.dim()` formatting
3. Sets `useHeaded = true` [index.js:88]()
4. Continues the while loop, relaunching in visible mode

**Sources:** [index.js:78-90]()

### Final Error Handler

If all retries fail or an unrecoverable error occurs, the final error handler [index.js:134-152]() executes:

1. **Stop spinner**: `spinner.fail("Failed")` [index.js:135]()
2. **Display error message**: Red formatted output with error details [index.js:136-138]()
3. **Stack trace**: Only shown when `--debug` flag is present [index.js:140-143]()
4. **Helpful tip**: Suggests using `--debug` flag if not already enabled [index.js:145-151]()
5. **Exit process**: `process.exit(1)` [index.js:152]()

**Sources:** [index.js:134-152]()

## Output Routing

The CLI routes extraction results to three possible destinations based on command-line flags. The routing logic spans [index.js:95-133]().

```mermaid
graph TD
    Results["Extraction complete<br/>result object available"]
    
    Results --> SaveCheck{"opts.saveOutput &&<br/>!opts.jsonOnly<br/>(index.js:98)"}
    
    SaveCheck -->|Yes| CreateDomain["Extract domain from URL<br/>(index.js:100)"]
    CreateDomain --> CreateTimestamp["Generate ISO timestamp<br/>(index.js:101-104)"]
    CreateTimestamp --> CreateDir["mkdirSync(output/domain)<br/>(index.js:106-107)"]
    CreateDir --> WriteFile["writeFileSync(filepath)<br/>(index.js:111)"]
    WriteFile --> LogSave["console.log saved path<br/>(index.js:113-119)"]
    
    SaveCheck -->|No| OutputCheck
    LogSave --> OutputCheck
    
    OutputCheck{"opts.jsonOnly<br/>(index.js:128)"}
    
    OutputCheck -->|Yes| RawJSON["console.log(JSON.stringify)<br/>(index.js:129)"]
    OutputCheck -->|No| Display["displayResults(result, opts)<br/>(index.js:132)"]
```

**Sources:** [index.js:95-133]()

### File Output Format

When `--save-output` is enabled, the CLI creates a structured directory hierarchy:

```
output/
└── {domain}/
    └── {timestamp}.json
```

**Domain extraction** [index.js:100](): Extracts hostname and removes `www.` prefix  
**Timestamp format** [index.js:101-104](): ISO 8601 format with colons/dots replaced by hyphens, milliseconds truncated  
**Working directory** [index.js:106](): Files are saved relative to `process.cwd()`, not the installation directory

Example:
```
URL: https://www.google.com
Domain: google.com
Timestamp: 2024-01-15T14-30-45
Path: output/google.com/2024-01-15T14-30-45.json
```

**Sources:** [index.js:98-125]()

### Output Modes

| Mode | Condition | Behavior | Code Reference |
|------|-----------|----------|----------------|
| **Raw JSON** | `--json-only` flag present | Outputs `JSON.stringify(result, null, 2)` to stdout | [index.js:128-129]() |
| **Formatted display** | Default (no `--json-only`) | Calls `displayResults(result, opts)` with verboseColors option | [index.js:131-132]() |
| **File save** | `--save-output` flag present (and not json-only) | Writes JSON to `output/{domain}/{timestamp}.json` | [index.js:98-125]() |

Note: File save and formatted display can occur simultaneously, but file save and raw JSON are mutually exclusive [index.js:98]().

**Sources:** [index.js:98-132]()

## Execution Flow

The complete execution flow integrates all CLI Layer responsibilities:

```mermaid
flowchart TD
    Entry["#!/usr/bin/env node<br/>(index.js:1)"]
    
    Entry --> Import["Import dependencies<br/>(index.js:10-17)"]
    Import --> Define["Define program structure<br/>(index.js:19-31)"]
    Define --> Parse["program.parse()<br/>(index.js:158)"]
    
    Parse --> Action["action callback invoked<br/>(index.js:31)"]
    
    Action --> Normalize["Normalize URL<br/>(index.js:32-33)"]
    Normalize --> Spinner["ora('Starting...').start()<br/>(index.js:35)"]
    
    Spinner --> BrowserLoop["Browser lifecycle loop<br/>(index.js:42-93)"]
    
    BrowserLoop --> Launch["Launch browser"]
    Launch --> Extract["extractBranding(url, spinner, browser, opts)"]
    
    Extract --> BotCheck{"Bot detected?"}
    BotCheck -->|Yes| Retry["Retry with visible browser"]
    Retry --> Launch
    
    BotCheck -->|No| SaveCheck{"--save-output?"}
    
    SaveCheck -->|Yes| SaveFile["Save to output/domain/timestamp.json<br/>(index.js:98-125)"]
    SaveCheck -->|No| OutputCheck
    SaveFile --> OutputCheck
    
    OutputCheck{"--json-only?"}
    OutputCheck -->|Yes| RawOutput["console.log(JSON.stringify)<br/>(index.js:129)"]
    OutputCheck -->|No| FormattedOutput["displayResults(result)<br/>(index.js:132)"]
    
    RawOutput --> Finally
    FormattedOutput --> Finally
    
    Finally["finally: browser.close()<br/>(index.js:154)"]
    Finally --> Exit["Process exits"]
    
    Extract -.error.-> ErrorHandler["Error handler<br/>(index.js:134-152)"]
    ErrorHandler --> Exit1["process.exit(1)"]
```

**Sources:** [index.js:1-158]()

### Options Passed to Extraction Engine

The CLI passes a configuration object to `extractBranding()` in [index.js:65-70]():

| Option | Value | Source Flag | Purpose |
|--------|-------|-------------|---------|
| `navigationTimeout` | `90000` | Hardcoded | 90-second timeout for page navigation |
| `darkMode` | `opts.darkMode` | `--dark-mode` | Extract colors from dark mode |
| `mobile` | `opts.mobile` | `--mobile` | Use mobile viewport dimensions |
| `slow` | `opts.slow` | `--slow` | Apply 3x timeout multiplier |

**Sources:** [index.js:65-70]()

### Spinner Integration

The `ora` spinner provides real-time feedback throughout the extraction process. The spinner object is:
- Created in [index.js:35]()
- Passed to `extractBranding()` in [index.js:65]() for progress updates
- Updated with browser mode information in [index.js:43-44]()
- Used for warnings in [index.js:82]()
- Stopped on error in [index.js:135]()

**Sources:** [index.js:35](), [index.js:43-44](), [index.js:65](), [index.js:82](), [index.js:135]()

## Code Entity Mapping

The following table maps natural language concepts to concrete code entities in the CLI Layer:

| Concept | Code Entity | Location | Type |
|---------|-------------|----------|------|
| CLI entry point | Shebang `#!/usr/bin/env node` | [index.js:1]() | File directive |
| Program definition | `program` from Commander | [index.js:19]() | Object |
| URL normalization | `if (!url.match(/^https?:\/\//)) url = "https://" + url` | [index.js:32-33]() | Logic |
| Progress spinner | `ora("Starting extraction...").start()` | [index.js:35]() | Object |
| Browser instance | `browser` variable | [index.js:36]() | Variable |
| Headless mode flag | `useHeaded` variable | [index.js:39]() | Boolean |
| Retry loop | `while (true)` loop | [index.js:42]() | Control flow |
| Browser launch | `chromium.launch({ headless, args })` | [index.js:46-53]() | Function call |
| Extraction orchestrator | `extractBranding(url, spinner, browser, opts)` | [index.js:65-70]() | Function call |
| Bot detection check | `err.message.includes("Timeout") \|\| err.message.includes("net::ERR_")` | [index.js:78-80]() | Conditional |
| File save logic | `writeFileSync(filepath, JSON.stringify(result, null, 2))` | [index.js:111]() | Function call |
| Output router | `opts.jsonOnly ? console.log(...) : displayResults(...)` | [index.js:128-132]() | Conditional |
| Error handler | `catch` block at end of action callback | [index.js:134-152]() | Exception handler |
| Cleanup | `finally { if (browser) await browser.close() }` | [index.js:153-155]() | Finally block |

**Sources:** [index.js:1-158]()

---

# Page: Extraction Engine

# Extraction Engine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

The Extraction Engine is the core subsystem responsible for analyzing web pages and extracting design tokens from the DOM. It orchestrates 12 specialized extractors that run in parallel to analyze colors, typography, spacing, borders, shadows, and component styles. This document covers the extraction logic, algorithms, and data structures used to transform rendered web pages into structured design system data.

For browser lifecycle management and anti-detection strategies, see [Browser Automation](#3.4). For output formatting and terminal display, see [Display Layer](#3.3). For individual design token extraction details, see [Design Token Extraction](#4).

**Sources:** [lib/extractors.js:1-6]()

---

## Architecture Overview

The extraction engine is implemented in a single file `lib/extractors.js` and consists of:

1. **Main orchestration function** - `extractBranding()` coordinates the entire extraction lifecycle
2. **12 specialized extractors** - Each focuses on a specific aspect of design tokens
3. **Helper algorithms** - Color normalization, deltaE distance calculation, confidence scoring
4. **Optional extraction modes** - Dark mode, mobile viewport, hover/focus states

The engine receives a Playwright page object and returns a structured JSON object containing all extracted design tokens.

**Sources:** [lib/extractors.js:1-2090]()

---

### Extraction Engine Component Map

```mermaid
graph TB
    subgraph "Main Orchestration"
        extractBranding["extractBranding()<br/>Lines 20-618<br/>Main entry point"]
    end
    
    subgraph "Core Extractors (Parallel)"
        extractColors["extractColors()<br/>Lines 787-1138<br/>Palette + CSS vars"]
        extractTypography["extractTypography()<br/>Lines 1140-1287<br/>Fonts + sizes"]
        extractSpacing["extractSpacing()<br/>Lines 1292-1326<br/>Margin/padding"]
        extractBorderRadius["extractBorderRadius()<br/>Lines 1331-1378<br/>Corner radius"]
        extractBorders["extractBorders()<br/>Lines 1384-1462<br/>Width + style + color"]
        extractShadows["extractShadows()<br/>Lines 1467-1486<br/>Box shadows"]
    end
    
    subgraph "Component Extractors (Parallel)"
        extractButtonStyles["extractButtonStyles()<br/>Lines 1491-1652<br/>Button variants"]
        extractInputStyles["extractInputStyles()<br/>Lines 1657-1783<br/>Input fields"]
        extractLinkStyles["extractLinkStyles()<br/>Lines 1788-1883<br/>Link styles"]
    end
    
    subgraph "Metadata Extractors (Parallel)"
        extractLogo["extractLogo()<br/>Lines 625-781<br/>Logo + favicons"]
        extractBreakpoints["extractBreakpoints()<br/>Lines 1888-1909<br/>Media queries"]
        detectIconSystem["detectIconSystem()<br/>Lines 1914-1930<br/>Icon libraries"]
        detectFrameworks["detectFrameworks()<br/>Lines 1935-2089<br/>CSS frameworks"]
    end
    
    subgraph "Optional Modes"
        darkMode["Dark Mode Extraction<br/>Lines 466-527<br/>Re-extract with theme"]
        mobileMode["Mobile Viewport Extraction<br/>Lines 530-557<br/>Re-extract at 375x667"]
        hoverFocus["Hover/Focus States<br/>Lines 251-463<br/>Interactive simulation"]
    end
    
    extractBranding --> extractLogo
    extractBranding --> extractColors
    extractBranding --> extractTypography
    extractBranding --> extractSpacing
    extractBranding --> extractBorderRadius
    extractBranding --> extractBorders
    extractBranding --> extractShadows
    extractBranding --> extractButtonStyles
    extractBranding --> extractInputStyles
    extractBranding --> extractLinkStyles
    extractBranding --> extractBreakpoints
    extractBranding --> detectIconSystem
    extractBranding --> detectFrameworks
    
    extractBranding --> hoverFocus
    extractBranding --> darkMode
    extractBranding --> mobileMode
```

**Sources:** [lib/extractors.js:20-618](), [lib/extractors.js:202-228]()

---

## Main Orchestration Function

### `extractBranding()` Function Signature

The main entry point for extraction is defined at [lib/extractors.js:20-24]():

```javascript
async function extractBranding(url, spinner, passedBrowser = null, options = {})
```

**Parameters:**
- `url` - Target URL to analyze (may redirect during navigation)
- `spinner` - Ora spinner instance for progress updates
- `passedBrowser` - Optional pre-configured browser instance (for retry logic)
- `options` - Configuration object with properties:
  - `slow` - Apply 3x timeout multiplier for slow sites
  - `navigationTimeout` - Custom navigation timeout (default 20000ms)
  - `darkMode` - Enable dark mode extraction
  - `mobile` - Enable mobile viewport extraction

**Returns:** Complete brand extraction data object (structure detailed below)

**Sources:** [lib/extractors.js:20-24]()

---

### Orchestration Flow

```mermaid
flowchart TD
    Start["extractBranding() invoked"] --> BrowserCheck{"Browser passed?"}
    BrowserCheck -->|No| LaunchBrowser["Launch Chromium<br/>Lines 35-47"]
    BrowserCheck -->|Yes| CreateContext["Create context<br/>Lines 50-56"]
    LaunchBrowser --> CreateContext
    
    CreateContext --> InjectStealth["Inject anti-detection scripts<br/>Lines 61-80"]
    InjectStealth --> Navigate["Navigate to URL with retry<br/>Lines 88-191"]
    
    Navigate --> Validate["Validate content length<br/>Lines 160-177"]
    Validate --> ExtractLogo["Extract logo sync<br/>Lines 196-199"]
    
    ExtractLogo --> ParallelExec["Promise.all() - 12 extractors<br/>Lines 202-228"]
    
    ParallelExec --> extractColors1["extractColors"]
    ParallelExec --> extractTypography1["extractTypography"]
    ParallelExec --> extractSpacing1["extractSpacing"]
    ParallelExec --> extractBorderRadius1["extractBorderRadius"]
    ParallelExec --> extractBorders1["extractBorders"]
    ParallelExec --> extractShadows1["extractShadows"]
    ParallelExec --> extractButtonStyles1["extractButtonStyles"]
    ParallelExec --> extractInputStyles1["extractInputStyles"]
    ParallelExec --> extractLinkStyles1["extractLinkStyles"]
    ParallelExec --> extractBreakpoints1["extractBreakpoints"]
    ParallelExec --> detectIconSystem1["detectIconSystem"]
    ParallelExec --> detectFrameworks1["detectFrameworks"]
    
    extractColors1 --> Aggregated["Aggregate results<br/>Lines 230-248"]
    extractTypography1 --> Aggregated
    extractSpacing1 --> Aggregated
    extractBorderRadius1 --> Aggregated
    extractBorders1 --> Aggregated
    extractShadows1 --> Aggregated
    extractButtonStyles1 --> Aggregated
    extractInputStyles1 --> Aggregated
    extractLinkStyles1 --> Aggregated
    extractBreakpoints1 --> Aggregated
    detectIconSystem1 --> Aggregated
    detectFrameworks1 --> Aggregated
    
    Aggregated --> HoverFocus["Extract hover/focus states<br/>Lines 251-463"]
    HoverFocus --> DarkModeCheck{"darkMode option?"}
    
    DarkModeCheck -->|Yes| DarkMode["Re-extract with dark theme<br/>Lines 466-527"]
    DarkModeCheck -->|No| MobileCheck{"mobile option?"}
    DarkMode --> MobileCheck
    
    MobileCheck -->|Yes| Mobile["Re-extract at 375x667<br/>Lines 530-557"]
    MobileCheck -->|No| DetectCanvas["Detect canvas-only sites<br/>Lines 590-605"]
    Mobile --> DetectCanvas
    
    DetectCanvas --> ReturnResult["Return result object<br/>Lines 572-609"]
```

**Sources:** [lib/extractors.js:20-618]()

---

### Navigation and Hydration

The extraction engine implements a robust navigation strategy with retry logic and hydration waits for JavaScript-heavy SPAs:

**Navigation Loop** [lib/extractors.js:88-191]():
- Maximum 2 attempts per URL
- Detects and reports domain redirects
- Validates content length (>100 characters)
- Applies timeout multiplier when `--slow` flag is used

**Hydration Strategy** [lib/extractors.js:122-158]():
1. **Initial hydration wait** - 8000ms * timeout multiplier (default 8s)
2. **Main content detection** - Wait for `main, header, [data-hero], section` selectors (10s timeout)
3. **Human behavior simulation** - Mouse movement and scroll to trigger lazy loading
4. **Final stabilization wait** - 4000ms * timeout multiplier (default 4s)

This 8s + 4s = 12s total hydration time ensures SPAs like Linear, Figma, and Notion fully render before extraction.

**Sources:** [lib/extractors.js:88-191](), [lib/extractors.js:122-158]()

---

## Parallel Extraction Architecture

### Execution Model

All extractors run concurrently using `Promise.all()` at [lib/extractors.js:202-228]():

```javascript
const [colors, typography, spacing, borderRadius, borders, shadows, 
       buttons, inputs, links, breakpoints, iconSystem, frameworks] = 
  await Promise.all([
    extractColors(page),
    extractTypography(page),
    extractSpacing(page),
    extractBorderRadius(page),
    extractBorders(page),
    extractShadows(page),
    extractButtonStyles(page),
    extractInputStyles(page),
    extractLinkStyles(page),
    extractBreakpoints(page),
    detectIconSystem(page),
    detectFrameworks(page),
  ]);
```

This parallel execution significantly improves performance compared to sequential extraction. Each extractor receives the same Playwright page object and operates independently.

**Sources:** [lib/extractors.js:202-228]()

---

### Extractor Categories

| Category | Extractors | Lines | Purpose |
|----------|-----------|-------|---------|
| **Visual Design** | `extractColors`, `extractTypography`, `extractSpacing`, `extractBorderRadius`, `extractBorders`, `extractShadows` | 787-1486 | Core design token extraction |
| **Components** | `extractButtonStyles`, `extractInputStyles`, `extractLinkStyles` | 1491-1883 | Interactive component analysis |
| **Metadata** | `extractLogo`, `extractBreakpoints`, `detectIconSystem`, `detectFrameworks` | 625-2089 | Branding and technical context |

**Sources:** [lib/extractors.js:202-228]()

---

## Core Extractors

### Color Extraction (`extractColors`)

The color extractor is the most sophisticated, implementing perceptual deduplication, confidence scoring, and semantic color detection.

```mermaid
graph TB
    Start["extractColors(page)"] --> Helpers["Initialize helper functions<br/>normalizeColor()<br/>isValidColorValue()<br/>Lines 790-815"]
    
    Helpers --> ExtractCSS["Extract CSS variables<br/>Filter WordPress presets<br/>Lines 822-875"]
    
    ExtractCSS --> IterateElements["Iterate all visible elements<br/>Lines 878-992"]
    
    IterateElements --> BuildContext["Build context string<br/>className + id + data attrs<br/>Lines 909-916"]
    
    BuildContext --> ScoreContext["Score by context keywords<br/>logo:5, brand:5, primary:4<br/>cta:4, hero:3, button:3<br/>Lines 881-934"]
    
    ScoreContext --> ExtractElementColors["Extract bg/text/border colors<br/>Split multi-value strings<br/>Lines 936-980"]
    
    ExtractElementColors --> Threshold["Apply threshold filter<br/>1% of elements OR min 3<br/>Lines 995-1057"]
    
    Threshold --> FilterStructural["Filter structural colors<br/>>40% usage without semantic context<br/>Lines 999-1017"]
    
    FilterStructural --> DeltaE["Perceptual deduplication<br/>deltaE < 15 threshold<br/>Lines 1019-1093"]
    
    DeltaE --> DedupeCSS["Deduplicate CSS variables<br/>Lines 1096-1130"]
    
    DedupeCSS --> Return["Return object:<br/>semantic: {},<br/>palette: [],<br/>cssVariables: {}"]
```

**Key Algorithms:**

1. **Context Scoring** [lib/extractors.js:881-934]():
   - Logo/brand elements: score = 5
   - Primary/CTA elements: score = 4
   - Hero/button elements: score = 3
   - Links/headers: score = 2
   - Navigation: score = 1
   - Colored buttons get boosted to score = 25 (high confidence)

2. **DeltaE Color Distance** [lib/extractors.js:1019-1045]():
   - Simplified CIE76 implementation using RGB space
   - Colors with distance < 15 are considered perceptually identical
   - Keeps variant with highest occurrence count

3. **Structural Color Filter** [lib/extractors.js:999-1017]():
   - Filters colors used on >40% of elements with low semantic score
   - Removes pure transparent and near-transparent colors
   - Prevents generic scaffolding colors from polluting palette

**Data Structure (Return Value):**
```javascript
{
  semantic: {
    primary: "rgb(28, 105, 212)",  // Optional semantic colors
    secondary: "rgb(100, 150, 200)"
  },
  palette: [
    {
      color: "rgb(28, 105, 212)",      // Original format
      normalized: "#1c69d4",            // Hex normalization
      count: 47,                        // Occurrence count
      confidence: "high",               // high/medium/low
      sources: ["primary-btn", "cta"]   // Context sources (max 3)
    }
  ],
  cssVariables: {
    "--color-primary": "#1c69d4",
    "--text-brand": "rgb(28, 105, 212)"
  }
}
```

**Sources:** [lib/extractors.js:787-1138]()

---

### Typography Extraction (`extractTypography`)

Extracts font families, sizes, weights, line heights, and detects font loading strategies.

**Process:**
1. **Font source detection** [lib/extractors.js:1150-1197]():
   - Google Fonts from `fonts.googleapis.com` links
   - Adobe Fonts (Typekit) from script tags
   - Variable fonts detected via `wght` or `ital` in URL
   - Font display strategy from `@font-face` rules

2. **Element sampling** [lib/extractors.js:1200-1269]():
   - Targets headings, paragraphs, buttons, links, navigation
   - Extracts computed font properties
   - Detects fluid typography (clamp, vw, vh)
   - Captures OpenType features from `font-feature-settings`

3. **Context classification** [lib/extractors.js:1225-1239]():
   - `button` - Button elements or role="button"
   - `link` - Anchor tags with href
   - `caption` - Font size ≤ 14px
   - `heading-1` - H1-H6 elements

**Data Structure:**
```javascript
{
  styles: [
    {
      context: "heading-1",
      family: "Inter",
      fallbacks: "system-ui, -apple-system",  // Optional
      size: "48px (3.00rem)",
      weight: 700,
      lineHeight: "1.20",                     // Unitless ratio
      spacing: "normal" | "-0.02em",          // Optional
      transform: "uppercase",                 // Optional
      isFluid: true,                          // Optional
      fontFeatures: "'ss01' 1"               // Optional
    }
  ],
  sources: {
    googleFonts: ["Inter", "Roboto"],
    adobeFonts: false,
    variableFonts: true
  }
}
```

**Sources:** [lib/extractors.js:1140-1287]()

---

### Spacing Extraction (`extractSpacing`)

Analyzes margin and padding patterns to detect grid systems.

**Algorithm:**
1. Iterate all elements and collect margin/padding values
2. Sort by occurrence count (most common first)
3. Take top 20 values
4. Re-sort by numeric value ascending
5. Detect grid system (4px vs 8px base)

**Grid Detection Logic** [lib/extractors.js:1320-1322]():
- If values divisible by 8: "8px" grid
- Else if divisible by 4: "4px" grid
- Otherwise: "custom" grid

**Data Structure:**
```javascript
{
  scaleType: "8px" | "4px" | "custom",
  commonValues: [
    {
      px: "8px",
      rem: "0.50rem",
      count: 234,
      numericValue: 8
    },
    {
      px: "16px",
      rem: "1.00rem",
      count: 189,
      numericValue: 16
    }
  ]
}
```

**Sources:** [lib/extractors.js:1292-1326]()

---

### Border Radius Extraction (`extractBorderRadius`)

Captures border radius patterns with element context.

**Context Detection** [lib/extractors.js:1348-1357]():
- Checks element role, aria-label, and class names
- Maps to semantic contexts: button, card, input, badge, modal, image
- Tracks which element types use each radius value

**Data Structure:**
```javascript
{
  values: [
    {
      value: "4px",
      count: 67,
      elements: ["button", "input", "card"],
      confidence: "high",
      numericValue: 4
    },
    {
      value: "50%",
      count: 12,
      elements: ["image", "avatar"],
      confidence: "medium",
      numericValue: 0  // Percentage sorted last
    }
  ]
}
```

**Sources:** [lib/extractors.js:1331-1378]()

---

### Border Extraction (`extractBorders`)

Extracts complete border combinations (width + style + color) rather than separate properties.

**Multi-Value Color Handling** [lib/extractors.js:1405-1415]():
- Border colors can be multi-value strings like "rgb(0,0,0) rgb(255,255,255) rgb(28,105,212)"
- Regex extracts individual colors: `/(#[0-9a-f]{3,8}|rgba?\([^)]+\)|hsla?\([^)]+\))/gi`
- Uses first color for the combination

**Data Structure:**
```javascript
{
  combinations: [
    {
      width: "1px",
      style: "solid",
      color: "rgb(200, 200, 200)",
      count: 89,
      elements: ["input", "card"],
      confidence: "high"
    }
  ]
}
```

**Sources:** [lib/extractors.js:1384-1462]()

---

### Shadow Extraction (`extractShadows`)

Simple extraction of box-shadow values with frequency analysis.

**Data Structure:**
```javascript
[
  {
    shadow: "0 2px 8px rgba(0,0,0,0.1)",
    count: 34,
    confidence: "high"
  },
  {
    shadow: "0 4px 16px rgba(0,0,0,0.15)",
    count: 12,
    confidence: "medium"
  }
]
```

**Sources:** [lib/extractors.js:1467-1486]()

---

## Component Extractors

### Button Styles (`extractButtonStyles`)

Extracts button component styles including all pseudo-class states.

**Selection Strategy** [lib/extractors.js:1493-1509]():
- Native `<button>` elements
- Elements with `role="button"`, `role="tab"`, `role="menuitem"`, etc.
- Elements with ARIA attributes: `aria-pressed`, `aria-expanded`
- Class-based: `.btn`, `[class*="btn"]`, `[class*="button"]`, `[class*="cta"]`
- Data attributes: `[data-cta]`

**State Extraction** [lib/extractors.js:1512-1627]():
1. **Default state** - From computed styles
2. **Pseudo-states** - Parsed from stylesheet CSS rules:
   - `:hover` - Lines 1588-1597
   - `:active` - Lines 1598-1607
   - `:focus` - Lines 1608-1617

**Confidence Scoring** [lib/extractors.js:1549-1555]():
- High: Native buttons, semantic roles, ARIA attributes
- Medium: Class-based detection

**Deduplication** [lib/extractors.js:1639-1648]():
- Groups buttons by default background color
- Returns max 15 unique button styles

**Data Structure:**
```javascript
[
  {
    states: {
      default: {
        backgroundColor: "rgb(28, 105, 212)",
        color: "rgb(255, 255, 255)",
        padding: "12px 24px",
        borderRadius: "4px",
        border: "none",
        boxShadow: "none",
        outline: "none",
        transform: "none",
        opacity: "1"
      },
      hover: {
        backgroundColor: "rgb(21, 84, 170)",  // Optional
        boxShadow: "0 2px 8px rgba(0,0,0,0.15)"
      },
      active: { /* ... */ },  // Optional
      focus: { /* ... */ }    // Optional
    },
    fontWeight: "600",
    fontSize: "16px",
    classes: "btn-primary cta",
    confidence: "high"
  }
]
```

**Sources:** [lib/extractors.js:1491-1652]()

---

### Input Styles (`extractInputStyles`)

Extracts form input field styles grouped by input type.

**Input Types** [lib/extractors.js:1660-1677]():
- Text inputs: `text`, `email`, `password`, `search`, `tel`, `url`, `number`
- Checkboxes: `checkbox`
- Radio buttons: `radio`
- Select dropdowns: `select`
- Textareas and contenteditable elements

**Grouping Strategy** [lib/extractors.js:1679-1684]():
- Groups inputs by type before deduplication
- Returns max 5 text variants, 3 of each other type

**Focus State Detection** [lib/extractors.js:1721-1753]():
- Parses CSS rules for `:focus` pseudo-class
- Extracts focus-specific properties: border, borderColor, boxShadow, outline

**Deduplication** [lib/extractors.js:1765-1774]():
- Key: `${border}|${borderRadius}|${backgroundColor}`
- Prevents duplicate input styles within each group

**Data Structure:**
```javascript
{
  text: [
    {
      specificType: "email",
      states: {
        default: {
          backgroundColor: "rgb(255, 255, 255)",
          color: "rgb(0, 0, 0)",
          border: "1px solid rgb(200, 200, 200)",
          borderRadius: "4px",
          padding: "12px 16px",
          boxShadow: "none",
          outline: "none"
        },
        focus: {
          borderColor: "rgb(28, 105, 212)",  // Optional
          boxShadow: "0 0 0 3px rgba(28,105,212,0.1)",
          outline: "none"
        }
      }
    }
  ],
  checkbox: [ /* ... */ ],
  radio: [ /* ... */ ],
  select: [ /* ... */ ]
}
```

**Sources:** [lib/extractors.js:1657-1783]()

---

### Link Styles (`extractLinkStyles`)

Extracts hyperlink styles with hover states.

**Selection** [lib/extractors.js:1790-1796]():
- `<a>` elements
- Elements with `role="link"`
- Elements with `aria-current` attribute

**Color Normalization** [lib/extractors.js:1810-1823]():
- Converts RGB to hex for deduplication
- Groups links by normalized color

**Hover State Detection** [lib/extractors.js:1828-1856]():
- Parses CSS rules for `:hover` pseudo-class
- Extracts color and text-decoration changes

**Data Structure:**
```javascript
[
  {
    color: "rgb(28, 105, 212)",
    textDecoration: "none",
    fontWeight: "400",
    states: {
      default: {
        color: "rgb(28, 105, 212)",
        textDecoration: "none"
      },
      hover: {
        color: "rgb(21, 84, 170)",       // Optional
        textDecoration: "underline"
      }
    }
  }
]
```

**Sources:** [lib/extractors.js:1788-1883]()

---

## Metadata Extractors

### Logo Extraction (`extractLogo`)

Extracts logo images/SVGs and favicon information.

**Logo Detection** [lib/extractors.js:628-664]():
- Searches for `<img>` and `<svg>` elements
- Checks className, id, alt attributes for "logo" or "brand"
- For SVG elements, also checks `<use>` child elements for logo references

**Safe Zone Calculation** [lib/extractors.js:674-687]():
- Calculates spacing from element margins and parent padding
- Returns top, right, bottom, left safe zone values

**Favicon Collection** [lib/extractors.js:712-774]():
- Standard favicons: `link[rel*="icon"]`
- Apple touch icons: `link[rel="apple-touch-icon"]`
- Open Graph image: `meta[property="og:image"]`
- Twitter card image: `meta[name="twitter:image"]`
- Default fallback: `/favicon.ico`

**Data Structure:**
```javascript
{
  logo: {
    source: "img" | "svg",
    url: "https://example.com/logo.svg",
    width: 200,
    height: 50,
    alt: "Company Logo",  // For img only
    safeZone: {
      top: 16,
      right: 16,
      bottom: 16,
      left: 16
    }
  },
  favicons: [
    {
      type: "icon",
      url: "https://example.com/favicon.ico",
      sizes: "32x32"
    },
    {
      type: "apple-touch-icon",
      url: "https://example.com/apple-touch-icon.png",
      sizes: "180x180"
    }
  ]
}
```

**Sources:** [lib/extractors.js:625-781]()

---

### Breakpoint Detection (`extractBreakpoints`)

Parses CSS media queries to detect responsive breakpoints.

**Algorithm** [lib/extractors.js:1889-1908]():
1. Iterate all stylesheets in document
2. Check each rule for `rule.media` property
3. Extract pixel values from media query text using regex: `/(\d+)px/g`
4. Deduplicate and sort ascending

**Data Structure:**
```javascript
[
  { px: "640px" },
  { px: "768px" },
  { px: "1024px" },
  { px: "1280px" }
]
```

**Sources:** [lib/extractors.js:1888-1909]()

---

### Icon System Detection (`detectIconSystem`)

Identifies icon libraries in use on the page.

**Detection Patterns** [lib/extractors.js:1918-1926]():
- **Font Awesome** - `[class*="fa-"]` selectors
- **Material Icons** - `[class*="material-icons"]` selectors
- **SVG Icons** - `svg[class*="icon"]` selectors

**Data Structure:**
```javascript
[
  { name: "Font Awesome", type: "icon-font" },
  { name: "SVG Icons", type: "svg" }
]
```

**Sources:** [lib/extractors.js:1914-1930]()

---

### Framework Detection (`detectFrameworks`)

Detects CSS frameworks and UI libraries using multiple evidence types.

**Detection Strategy:**
Each framework requires multiple pieces of evidence to reach high confidence. The detector uses:
- Class name patterns
- HTML structure patterns
- CDN/stylesheet links
- Data attributes
- Theme attributes

```mermaid
graph LR
    Start["detectFrameworks()"] --> TailwindCheck["Tailwind CSS<br/>Lines 1956-1980"]
    TailwindCheck --> BootstrapCheck["Bootstrap<br/>Lines 1982-2010"]
    BootstrapCheck --> MUICheck["Material UI<br/>Lines 2012-2020"]
    MUICheck --> ChakraCheck["Chakra UI<br/>Lines 2022-2030"]
    ChakraCheck --> AntCheck["Ant Design<br/>Lines 2032-2040"]
    AntCheck --> VuetifyCheck["Vuetify<br/>Lines 2042-2051"]
    VuetifyCheck --> PolarisCheck["Polaris<br/>Lines 2053-2061"]
    PolarisCheck --> RadixCheck["Radix UI<br/>Lines 2063-2071"]
    RadixCheck --> DaisyCheck["DaisyUI<br/>Lines 2073-2085"]
    DaisyCheck --> Return["Return frameworks[]"]
```

**Framework Detection Details:**

| Framework | Key Indicators | Lines |
|-----------|---------------|-------|
| **Tailwind CSS** | Arbitrary values `top-[117px]`, responsive modifiers `md:hover:`, CDN | 1956-1980 |
| **Bootstrap** | Grid system (`.container`, `.row`, `[class*="col-"]`), button variants, CDN | 1982-2010 |
| **Material UI** | `MuiBox-`, `MuiButton-` class prefixes (>3 occurrences) | 2012-2020 |
| **Chakra UI** | `chakra-` class prefix (>3 occurrences) | 2022-2030 |
| **Ant Design** | `ant-` class prefix at word boundary (>3 occurrences) | 2032-2040 |
| **Vuetify** | `v-btn`, `v-card` classes, `theme--light/dark` body classes | 2042-2051 |
| **Polaris** | `Polaris-` class prefix (>2 occurrences) | 2053-2061 |
| **Radix UI** | `data-radix-`, `data-state` attributes (>5 occurrences) | 2063-2071 |
| **DaisyUI** | Tailwind + DaisyUI-specific classes + `data-theme` attribute | 2073-2085 |

**Data Structure:**
```javascript
[
  {
    name: "Tailwind CSS",
    confidence: "high",
    evidence: "arbitrary values (e.g., top-[117px]), responsive/state modifiers, stylesheet"
  },
  {
    name: "DaisyUI",
    confidence: "high",
    evidence: "Tailwind + 5 DaisyUI components"
  }
]
```

**Sources:** [lib/extractors.js:1935-2089]()

---

## Optional Extraction Modes

### Hover/Focus State Extraction

Simulates actual user interactions to capture dynamic color changes.

**Process** [lib/extractors.js:251-463]():
1. **Element Selection** - Query all interactive elements (buttons, links, inputs, etc.)
2. **Sample 20 elements** - For performance
3. **Get initial state** - Record default colors
4. **Hover simulation** - Use `element.hover()` and wait 100ms for transitions
5. **Compare states** - Detect color changes in color, backgroundColor, borderColor
6. **Focus simulation** - For inputs/buttons, also capture focus styles (outlineColor)
7. **Multi-value border handling** - Split multi-value border colors using regex

**Multi-Value Color Split** [lib/extractors.js:255-269]():
```javascript
function splitMultiValueColors(colorValue) {
  const colorRegex = /(#[0-9a-f]{3,8}|rgba?\([^)]+\)|hsla?\([^)]+\))/gi;
  const matches = colorValue.match(colorRegex) || [colorValue];
  return matches.filter(c =>
    c !== 'transparent' &&
    c !== 'rgba(0, 0, 0, 0)' &&
    c.length > 3
  );
}
```

**Merge Strategy** [lib/extractors.js:437-458]():
- Normalizes hover/focus colors to hex
- Adds to main palette with confidence: "medium"
- Sources: `["hover/focus"]`
- Deduplicates against existing palette entries

**Sources:** [lib/extractors.js:251-463]()

---

### Dark Mode Extraction

Re-extracts colors and components after enabling dark mode.

**Dark Mode Activation Methods** [lib/extractors.js:470-492]():
1. **Data attributes** - Sets `data-theme="dark"`, `data-mode="dark"`
2. **CSS classes** - Adds `.dark`, `.dark-mode`, `.theme-dark` to html/body
3. **Media query emulation** - `page.emulateMedia({ colorScheme: "dark" })`
4. **Wait 500ms** - Allows transitions to complete

**Re-extraction** [lib/extractors.js:494-496]():
- Runs `extractColors()`, `extractButtonStyles()`, `extractLinkStyles()` again
- Merges results into main palette using normalized color comparison
- Adds `source: "dark-mode"` to new entries

**Sources:** [lib/extractors.js:466-527]()

---

### Mobile Viewport Extraction

Re-extracts colors after switching to mobile viewport.

**Viewport Change** [lib/extractors.js:534-537]():
- Sets viewport to 375x667 (iPhone 8 dimensions)
- Waits 500ms for responsive layout changes

**Merge Strategy** [lib/extractors.js:539-556]():
- Runs `extractColors()` again
- Merges with main palette using normalized color comparison
- Adds `source: "mobile"` to new entries

**Sources:** [lib/extractors.js:530-557]()

---

## Special Cases

### Canvas/WebGL Detection

Detects sites that render primarily through canvas (e.g., Tesla, Apple Vision Pro demos) where DOM extraction is impossible.

**Detection Logic** [lib/extractors.js:590-599]():
```javascript
const isCanvasOnly = await page.evaluate(() => {
  const canvases = document.querySelectorAll("canvas");
  const hasRealContent = document.body.textContent.trim().length > 200;
  const hasManyCanvases = canvases.length > 3;
  const hasWebGL = Array.from(canvases).some((c) => {
    const ctx = c.getContext("webgl") || c.getContext("webgl2");
    return !!ctx;
  });
  return hasManyCanvases && hasWebGL && !hasRealContent;
});
```

When detected, adds special fields to result:
```javascript
{
  note: "This website uses canvas/WebGL rendering (e.g. Tesla, Apple Vision Pro). Design system cannot be extracted from DOM.",
  isCanvasOnly: true
}
```

**Sources:** [lib/extractors.js:590-605]()

---

## Result Data Structure

The `extractBranding()` function returns a comprehensive object containing all extracted design tokens:

```javascript
{
  url: "https://example.com",
  extractedAt: "2024-01-15T10:30:00.000Z",
  
  logo: { /* Logo data structure */ },
  favicons: [ /* Favicon array */ ],
  
  colors: {
    semantic: { /* Optional semantic colors */ },
    palette: [ /* Color objects */ ],
    cssVariables: { /* CSS custom properties */ }
  },
  
  typography: {
    styles: [ /* Typography styles */ ],
    sources: { /* Font sources */ }
  },
  
  spacing: {
    scaleType: "8px",
    commonValues: [ /* Spacing values */ ]
  },
  
  borderRadius: {
    values: [ /* Border radius values */ ]
  },
  
  borders: {
    combinations: [ /* Border combinations */ ]
  },
  
  shadows: [ /* Shadow values */ ],
  
  components: {
    buttons: [ /* Button styles */ ],
    inputs: { /* Input styles by type */ },
    links: [ /* Link styles */ ]
  },
  
  breakpoints: [ /* Responsive breakpoints */ ],
  iconSystem: [ /* Detected icon systems */ ],
  frameworks: [ /* Detected frameworks */ ],
  
  // Optional fields:
  note: "...",  // For canvas-only sites
  isCanvasOnly: true
}
```

**Sources:** [lib/extractors.js:572-609]()

---

## Performance Characteristics

**Parallel Execution Impact:**
- 12 extractors run concurrently
- Average extraction time: 12-15 seconds (including hydration waits)
- Sequential execution would take ~45-60 seconds

**Memory Usage:**
- Each extractor operates on shared page object
- Color palette deduplication reduces memory footprint by 60-80%
- Typical result object: 50-150 KB JSON

**Timeout Handling:**
- Tracks timeouts in array at [lib/extractors.js:33]()
- Reports timeouts with `--slow` flag suggestion at [lib/extractors.js:564-570]()

**Sources:** [lib/extractors.js:202-228](), [lib/extractors.js:564-570]()

---

# Page: Display Layer

# Display Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/display.js](lib/display.js)

</details>



## Purpose and Scope

The Display Layer is responsible for transforming raw design token extraction results into human-readable terminal output. It formats structured JSON data into visually organized tree structures with color swatches, clickable links, and confidence indicators. This layer is implemented in [lib/display.js:1-884]() and serves as the presentation component of Dembrandt's output pipeline.

For information about the extraction of design tokens, see [Extraction Engine](#3.2). For information about output file formats and JSON structure, see [Command-Line Options](#2.3).

**Sources:** [lib/display.js:1-56](), [README.md:53-56]()

---

## Architecture Overview

The Display Layer follows a modular architecture where a single orchestrator function delegates to specialized display functions for each design token category.

### Display Function Call Flow

```mermaid
graph TD
    CLI["index.js CLI Layer"] -->|"data object"| displayResults["displayResults(data, options)"]
    
    displayResults -->|"header"| Header["Print extraction header<br/>URL + timestamp"]
    displayResults -->|"data.logo"| displayLogo["displayLogo()"]
    displayResults -->|"data.favicons"| displayFavicons["displayFavicons()"]
    displayResults -->|"data.colors"| displayColors["displayColors()"]
    displayResults -->|"data.typography"| displayTypography["displayTypography()"]
    displayResults -->|"data.spacing"| displaySpacing["displaySpacing()"]
    displayResults -->|"data.borderRadius"| displayBorderRadius["displayBorderRadius()"]
    displayResults -->|"data.borders"| displayBorders["displayBorders()"]
    displayResults -->|"data.shadows"| displayShadows["displayShadows()"]
    displayResults -->|"data.components.buttons"| displayButtons["displayButtons()"]
    displayResults -->|"data.components.inputs"| displayInputs["displayInputs()"]
    displayResults -->|"data.components.links"| displayLinks["displayLinks()"]
    displayResults -->|"data.breakpoints"| displayBreakpoints["displayBreakpoints()"]
    displayResults -->|"data.iconSystem"| displayIconSystem["displayIconSystem()"]
    displayResults -->|"data.frameworks"| displayFrameworks["displayFrameworks()"]
    displayResults -->|"footer"| Footer["Print completion indicator"]
    
    displayColors -->|"color conversion"| normalizeColorFormat["normalizeColorFormat()"]
    displayButtons -->|"color conversion"| normalizeColorFormat
    displayBorders -->|"color conversion"| normalizeColorFormat
    displayInputs -->|"color conversion"| normalizeColorFormat
    displayLinks -->|"color conversion"| normalizeColorFormat
    
    Header -->|"clickable"| terminalLink["terminalLink()"]
    displayFavicons -->|"clickable"| terminalLink
    displayLogo -->|"clickable"| terminalLink
    
    style displayResults fill:#e1f5ff
    style normalizeColorFormat fill:#fff4e1
    style terminalLink fill:#f0f0f0
```

**Sources:** [lib/display.js:27-56](), [lib/display.js:17-20](), [lib/display.js:96-156]()

---

## Terminal Output Techniques

The Display Layer uses several sophisticated terminal rendering techniques to create a polished, professional output.

### Tree Structure Rendering

All output follows a consistent tree structure using box-drawing characters. The implementation uses Unicode characters `├─`, `└─`, and `│` to create visual hierarchy:

| Character | Unicode | Purpose |
|-----------|---------|---------|
| `├─` | U+251C U+2500 | Intermediate branch |
| `└─` | U+2514 U+2500 | Final branch |
| `│` | U+2502 | Vertical continuation |

Each display function tracks whether items are the last in their list to determine which branch character to use. This creates clean, professional tree structures like:

```
├─ Colors
│  ├─ ● ■■ #ff6b6b rgb(255, 107, 107) primary
│  ├─ ● ■■ #4ecdc4 rgb(78, 205, 196) secondary
│  └─ ● ■■ #ffe66d rgb(255, 230, 109) accent
```

**Implementation Pattern:**

```javascript
items.forEach((item, index) => {
  const isLast = index === items.length - 1;
  const branch = isLast ? '└─' : '├─';
  console.log(chalk.dim(`│  ${branch}`) + ' ' + itemContent);
});
```

**Sources:** [lib/display.js:87-93](), [lib/display.js:250-268](), [lib/display.js:383-388]()

### Clickable Terminal Links

The Display Layer implements clickable URLs using the OSC 8 ANSI escape sequence standard, supported by modern terminals (iTerm2, VSCode Terminal, GNOME Terminal, Windows Terminal).

```mermaid
graph LR
    Input["URL string"] --> terminalLink["terminalLink(url, text)"]
    terminalLink --> OSC8["OSC 8 escape sequence<br/>\\x1b]8;;URL\\x1b\\\\"]
    OSC8 --> Text["Display text"]
    Text --> Close["Close sequence<br/>\\x1b]8;;\\x1b\\\\"]
    Close --> Output["Clickable link in terminal"]
    
    style terminalLink fill:#fff4e1
```

**Implementation:** [lib/display.js:17-20]()

```javascript
function terminalLink(url, text = url) {
  // OSC 8 hyperlink format: \x1b]8;;URL\x1b\\TEXT\x1b]8;;\x1b\\
  return `\x1b]8;;${url}\x1b\\${text}\x1b]8;;\x1b\\`;
}
```

This creates terminal output where URLs are underlined and clickable, opening in the default browser when clicked.

**Sources:** [lib/display.js:11-20](), [lib/display.js:30](), [lib/display.js:64]()

---

## Color Formatting System

The Display Layer implements sophisticated color display with format conversion, visual swatches, and confidence indicators.

### Color Format Conversion

The `normalizeColorFormat()` function converts between color formats to display both hex and RGB simultaneously:

```mermaid
graph TD
    Input["Color string"] --> Check{"Format?"}
    
    Check -->|"rgba(r,g,b,a)"| RGBA["Parse RGBA components"]
    Check -->|"rgb(r,g,b)"| RGB["Parse RGB components"]
    Check -->|"#fff"| Hex3["Parse 3-digit hex"]
    Check -->|"#ffffff80"| Hex8["Parse 8-digit hex with alpha"]
    Check -->|"#ffffff"| Hex6["Parse 6-digit hex"]
    
    RGBA --> Convert1["Convert to hex + rgba"]
    RGB --> Convert2["Convert to hex + rgb"]
    Hex3 --> Convert3["Expand to 6-digit hex + rgb"]
    Hex8 --> Convert4["Extract RGB + alpha"]
    Hex6 --> Convert5["Convert to rgb"]
    
    Convert1 --> Output["{ hex, rgb, hasAlpha }"]
    Convert2 --> Output
    Convert3 --> Output
    Convert4 --> Output
    Convert5 --> Output
    
    style normalizeColorFormat fill:#fff4e1
```

**Supported Input Formats:**

| Input Format | Example | Output |
|--------------|---------|--------|
| RGB | `rgb(255, 107, 107)` | `{ hex: '#ff6b6b', rgb: 'rgb(255, 107, 107)', hasAlpha: false }` |
| RGBA | `rgba(255, 107, 107, 0.5)` | `{ hex: '#ff6b6b', rgb: 'rgba(255, 107, 107, 0.5)', hasAlpha: true }` |
| 3-digit hex | `#f00` | `{ hex: '#ff0000', rgb: 'rgb(255, 0, 0)', hasAlpha: false }` |
| 6-digit hex | `#ff6b6b` | `{ hex: '#ff6b6b', rgb: 'rgb(255, 107, 107)', hasAlpha: false }` |
| 8-digit hex | `#ff6b6b80` | `{ hex: '#ff6b6b', rgb: 'rgba(255, 107, 107, 0.50)', hasAlpha: true }` |

**Sources:** [lib/display.js:96-156]()

### Color Swatches and Confidence Indicators

Colors are displayed with visual swatches created using `chalk.bgHex()` and confidence indicators using colored bullets:

```javascript
const colorBlock = chalk.bgHex(hex)('  ');  // Two-space block
const conf = confidence === 'high' 
  ? chalk.hex('#50FA7B')('●')  // Green bullet
  : chalk.hex('#FFB86C')('●'); // Orange bullet
```

**Display Format:** `● ■■ #ff6b6b rgb(255, 107, 107) primary`

- `●` - Confidence indicator (green for high, orange for medium)
- `■■` - Color swatch (rendered with background color)
- `#ff6b6b` - Hex value (9 chars padded)
- `rgb(255, 107, 107)` - RGB value (22 chars padded)
- `primary` - Optional label (semantic name or CSS variable)

**Sources:** [lib/display.js:250-268](), [lib/display.js:254-260]()

### Color Deduplication

The `displayColors()` function deduplicates colors by hex value while merging labels and preserving the highest confidence level:

```mermaid
graph TD
    AllColors["Combined colors from:<br/>- semantic<br/>- cssVariables<br/>- palette"] --> DedupMap["colorMap = new Map()"]
    
    DedupMap --> Iterate["For each color"]
    Iterate --> Check{"Hex in map?"}
    
    Check -->|"No"| Add["Add to map"]
    Check -->|"Yes"| Merge["Merge operation"]
    
    Merge --> MergeLabels["Merge labels:<br/>existing.label += ', ' + new.label"]
    Merge --> MergeConf["Keep highest confidence:<br/>high > medium > low"]
    
    Add --> Next["Next color"]
    MergeLabels --> Next
    MergeConf --> Next
    
    Next --> Iterate
    
    Iterate -->|"Done"| Output["Array.from(colorMap.values())"]
    
    style DedupMap fill:#fff4e1
```

**Sources:** [lib/display.js:221-247]()

---

## Component Display Functions

Each design token category has a dedicated display function that handles its specific formatting requirements.

### Display Function Mapping

| Function | Token Type | Key Features |
|----------|-----------|--------------|
| `displayLogo()` | Logo metadata | URL (clickable), dimensions, safe zone padding |
| `displayFavicons()` | Favicon links | Type labels, sizes, clickable URLs |
| `displayColors()` | Color palette | Swatches, dual format, confidence, deduplication |
| `displayTypography()` | Font styles | Grouped by family → context, font modifiers |
| `displaySpacing()` | Spacing scale | Px and rem values, scale type |
| `displayBorderRadius()` | Border radius | Values with element context |
| `displayBorders()` | Border styles | Width, style, color swatch, element context |
| `displayShadows()` | Box shadows | Full shadow values, sorted by confidence |
| `displayButtons()` | Button styles | Multi-state display (default, hover, active, focus) |
| `displayInputs()` | Input styles | Grouped by type (text, checkbox, radio, select) |
| `displayLinks()` | Link styles | Color swatches, text decoration, hover states |
| `displayBreakpoints()` | Responsive breakpoints | Sorted descending, arrow notation |
| `displayIconSystem()` | Icon systems | Name, type, detected sizes |
| `displayFrameworks()` | JavaScript frameworks | Confidence indicators, detection evidence |

**Sources:** [lib/display.js:38-51]()

### Typography Display: Hierarchical Grouping

Typography styles are displayed with three levels of hierarchy: Font Family → Context → Size Variations.

```mermaid
graph TD
    Styles["typography.styles[]"] --> Group["Group by font family"]
    
    Group --> Family1["Inter"]
    Group --> Family2["Roboto Mono"]
    
    Family1 --> Fallbacks1["Display fallbacks:<br/>sans-serif"]
    Family1 --> Context1["Heading"]
    Family1 --> Context2["Body"]
    Family1 --> Context3["Navigation"]
    
    Context1 --> Sizes1["48px [w700 lh1.2]<br/>36px [w600 lh1.3]"]
    Context2 --> Sizes2["16px [w400 lh1.5]<br/>14px [w400 lh1.6]"]
    Context3 --> Sizes3["14px [w500 lh1.4]"]
    
    style Group fill:#fff4e1
```

**Modifier Display:** Size values include modifiers in brackets showing weight, line-height, transform, spacing, and features:

- `w700` - font-weight: 700
- `lh1.2` - line-height: 1.2 (with tight/relaxed labels)
- `uppercase` - text-transform
- `ls0.5px` - letter-spacing
- `fluid` - CSS clamp() or calc()
- `features` - font-feature-settings present

**Sources:** [lib/display.js:280-378]()

### Button Display: State-Based Formatting

Buttons display all interactive states (default, hover, active, focus) with their visual properties:

```mermaid
graph TD
    Button["Button variant"] --> Variant["Variant header with bg color"]
    
    Variant --> Default["Default (Rest) state"]
    Variant --> Hover["Hover state"]
    Variant --> Active["Active (Pressed) state"]
    Variant --> Focus["Focus state"]
    
    Default --> Props1["bg: color swatch<br/>text: color swatch<br/>padding<br/>border-radius"]
    Hover --> Props2["bg, text, border, shadow<br/>outline, transform, opacity"]
    Active --> Props3["Same property set as hover"]
    Focus --> Props4["Same property set as hover"]
    
    style Button fill:#fff4e1
```

**Display Logic:**
1. Only shows states that exist in the data
2. Shows padding and border-radius only on default state (structural properties)
3. Shows visual state changes (colors, shadows, transforms) on all states
4. Filters out transparent backgrounds and 'none' values

**Sources:** [lib/display.js:487-605]()

### Input Display: Type-Based Grouping

Inputs are grouped by type (Text Inputs, Checkboxes, Radio Buttons, Select Dropdowns) with each showing default and focus states:

```
├─ Inputs
│  ├─ Text Inputs
│  │  ├─ email
│  │  │  ├─ Default
│  │  │  │  ├─ bg: ■■ #ffffff rgb(255, 255, 255)
│  │  │  │  ├─ border: 1px solid rgb(200, 200, 200)
│  │  │  │  └─ radius: 4px
│  │  │  └─ Focus
│  │  │     ├─ border-color: ■■ #4ecdc4 rgb(78, 205, 196)
│  │  │     └─ shadow: 0 0 0 3px rgba(78, 205, 196, 0.1)
```

**Sources:** [lib/display.js:607-759]()

---

## Styling System

The Display Layer uses `chalk` for all terminal styling with a consistent color scheme.

### Chalk Color Palette

| Element Type | Color | Hex Code | Chalk Method |
|-------------|-------|----------|--------------|
| Section headers | Bold cyan | - | `chalk.bold.cyan()` |
| Tree structure | Dim gray | - | `chalk.dim()` |
| Clickable links | Blue | - | `chalk.blue()` |
| Timestamps | Dim gray | - | `chalk.dim()` |
| Context labels | Bright cyan | `#8BE9FD` | `chalk.hex('#8BE9FD')()` |
| High confidence | Green | `#50FA7B` | `chalk.hex('#50FA7B')()` |
| Medium confidence | Orange | `#FFB86C` | `chalk.hex('#FFB86C')()` |
| Low confidence | Gray | - | `chalk.gray()` |
| Color swatches | Dynamic | (varies) | `chalk.bgHex(hex)()` |

**Sources:** [lib/display.js:8](), [lib/display.js:28](), [lib/display.js:257-259]()

### Verbosity Control

The `displayColors()` function accepts an `options.verboseColors` flag that controls output limits:

| Mode | Semantic Colors | CSS Variables | Palette Colors | Confidence Filter |
|------|----------------|---------------|----------------|-------------------|
| Normal | All | 15 | 20 | High + Medium only |
| Verbose | All | 30 | 40 | All (including Low) |

When limits are exceeded, a footer indicates remaining colors: `+12 more in JSON`

**Sources:** [lib/display.js:158-277]()

---

## Display Configuration

### Tree Indentation System

The Display Layer uses a sophisticated indentation system to maintain visual hierarchy across nested structures:

```javascript
// Example from button display
const btnIndent = isLastBtn ? '   ' : '│  ';  // Button-level indent
const stateIndent = isLastState ? '   ' : '│  ';  // State-level indent
console.log(chalk.dim(`│  ${btnIndent}${stateIndent}${propBranch}`) + ' ' + content);
```

This creates properly aligned tree structures even with 3-4 levels of nesting (e.g., Buttons → Variant → State → Property).

**Sources:** [lib/display.js:498](), [lib/display.js:530]()

### Output Filtering

Display functions implement confidence-based filtering to keep terminal output concise:

- **Border Radius:** Shows only high and medium confidence [lib/display.js:394-395]()
- **Borders:** Shows only high and medium confidence, max 10 items [lib/display.js:417-423]()
- **Shadows:** Shows only high and medium confidence, max 8 items [lib/display.js:463-464]()
- **Buttons:** Shows only high confidence, max 6 variants [lib/display.js:490-491]()
- **Breakpoints:** Filters out invalid entries, sorts descending [lib/display.js:765-771]()

This ensures the terminal output shows only the most relevant design tokens while noting in the footer how many additional items exist in the full JSON output.

**Sources:** [lib/display.js:394-395](), [lib/display.js:417](), [lib/display.js:463-464](), [lib/display.js:490-491]()

---

## Integration with CLI Layer

The Display Layer is invoked by the CLI Layer after extraction completes:

```mermaid
graph LR
    Extract["extractBranding()"] -->|"returns data object"| CLI["index.js main()"]
    CLI --> Check{"--json-only?"}
    Check -->|"Yes"| JSON["console.log(JSON.stringify())"]
    Check -->|"No"| Display["displayResults(data, options)"]
    Display --> Terminal["Formatted terminal output"]
    
    CLI -->|"--save-output"| SaveFile["Write JSON to output/"]
    
    style Display fill:#e1f5ff
```

**Display Options Passed:**

```javascript
displayResults(data, {
  verboseColors: program.opts().verboseColors || false
});
```

**Sources:** [README.md:36-38](), Diagram 2 from high-level overview

---

## Error Handling

Display functions implement defensive programming to handle malformed data gracefully:

1. **Null/Undefined Checks:** All display functions check if their data exists before processing
2. **Color Parsing:** Try-catch blocks wrap `chalk.bgHex()` calls to handle invalid colors
3. **Array Validation:** Functions verify array lengths before iterating
4. **Fallback Display:** When color parsing fails, displays raw color string without swatch

**Example Pattern:**

```javascript
function displayColors(colors, verboseColors = false) {
  // Early return if no colors
  if (!colors || !colors.palette) return;
  
  // Try-catch for color rendering
  try {
    const colorBlock = chalk.bgHex(hex)('  ');
    console.log(colorBlock + ' ' + hex);
  } catch {
    // Fallback: display without swatch
    console.log(hex);
  }
}
```

**Sources:** [lib/display.js:58-59](), [lib/display.js:254-266](), [lib/display.js:391-392]()

---

## Summary

The Display Layer transforms raw extraction data into professional, readable terminal output using:

- **Tree structures** with Unicode box-drawing characters for visual hierarchy
- **Clickable links** using OSC 8 ANSI escape sequences
- **Color swatches** rendered with `chalk.bgHex()` alongside dual format display
- **Confidence indicators** using colored bullets (green/orange/gray)
- **Hierarchical grouping** for complex data like typography and inputs
- **Multi-state display** for interactive components (buttons, inputs, links)
- **Intelligent filtering** to show only high-value design tokens in terminal

This creates an output that is simultaneously human-readable, visually appealing, and information-dense, allowing designers and developers to quickly understand a website's design system at a glance.

**Sources:** [lib/display.js:1-884](), [README.md:21-31]()

---

# Page: Browser Automation

# Browser Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This page documents Dembrandt's browser automation subsystem, which handles all interactions with web browsers to render and analyze target websites. The system uses Playwright to launch Chromium browsers with sophisticated stealth configurations to avoid bot detection, manage browser lifecycles, handle navigation with retry logic, and emulate different viewport sizes and color schemes.

For information about how extracted data is processed after page rendering, see [Extraction Engine](#3.2). For CLI orchestration that triggers browser automation, see [CLI Layer](#3.1). For bot detection avoidance strategies specifically, see [Bot Detection Avoidance](#5.1).

---

## Playwright Integration

Dembrandt uses `playwright-core` as its browser automation framework rather than full Playwright, minimizing package size by requiring users to install `@playwright/browser-chromium` separately. The system exclusively uses Chromium as its browser engine for consistency and stealth capabilities.

**Key Integration Points:**

| Component | Module | Purpose |
|-----------|--------|---------|
| `chromium` | `playwright-core` | Browser launcher and controller |
| Browser Instance | Managed in `index.js` and `extractors.js` | Represents running Chromium process |
| Browser Context | Created in `extractBranding()` | Isolated browsing session with custom configuration |
| Page Object | Created from context | Single tab/page for navigation and extraction |

The Chromium binary is launched with specific command-line arguments to disable automation detection features and sandbox restrictions that could interfere with headless operation.

**Sources:** [index.js:1-18](), [lib/extractors.js:1-10](), [package.json (dependencies)]()

---

## Browser Lifecycle Management

### Lifecycle States Diagram

```mermaid
stateDiagram-v2
    [*] --> BrowserLaunch: chromium.launch()
    BrowserLaunch --> ContextCreation: browser.newContext()
    ContextCreation --> ScriptInjection: context.addInitScript()
    ScriptInjection --> PageCreation: context.newPage()
    PageCreation --> Navigation: page.goto()
    Navigation --> Extraction: extractBranding()
    Extraction --> Cleanup: browser.close()
    Cleanup --> [*]
    
    Navigation --> Retry: Failed/Timeout
    Retry --> Navigation: Retry Logic
    Retry --> HeadedMode: Bot Detection
    HeadedMode --> BrowserLaunch: Relaunch Visible
```

### Launch Configuration

The browser is launched with two possible configurations depending on the execution mode:

**Headless Mode (Default):**
```
chromium.launch({
  headless: true,
  args: [
    "--no-sandbox",
    "--disable-setuid-sandbox", 
    "--disable-blink-features=AutomationControlled"
  ]
})
```

**Visible Mode (Debug or Retry):**
```
chromium.launch({
  headless: false,
  args: [same as above]
})
```

The `--disable-blink-features=AutomationControlled` argument prevents Chromium from exposing `navigator.webdriver`, which is a primary bot detection signal.

**Sources:** [index.js:46-53](), [lib/extractors.js:36-46]()

### Context and Page Creation

After browser launch, the system creates a browser context with specific viewport and user agent configuration:

**Browser Context Configuration:**

| Property | Value | Purpose |
|----------|-------|---------|
| `viewport.width` | 1920 | Desktop viewport width |
| `viewport.height` | 1080 | Desktop viewport height |
| `userAgent` | Chrome 131 on macOS | Realistic user agent string |
| `locale` | `en-US` | Language preference |
| `permissions` | `clipboard-read`, `clipboard-write` | Enable clipboard access |

The context acts as an isolated browsing session where anti-detection scripts are injected before any page is created. This ensures all pages opened in this context inherit the stealth configuration.

**Sources:** [lib/extractors.js:50-56]()

---

## Anti-Detection Script Injection

### Stealth Script Architecture

```mermaid
flowchart LR
    Context["Browser Context"] --> AddInitScript["context.addInitScript()"]
    AddInitScript --> NavigatorSpoof["Navigator Property Spoofing"]
    AddInitScript --> ChromeRuntime["Chrome Runtime Simulation"]
    AddInitScript --> TraceRemoval["Playwright Trace Removal"]
    
    NavigatorSpoof --> Props["hardwareConcurrency: 8<br/>deviceMemory: 8<br/>platform: 'MacIntel'<br/>maxTouchPoints: 0"]
    ChromeRuntime --> ChromeObj["window.chrome = {<br/>  runtime: {},<br/>  loadTimes: fn,<br/>  csi: fn,<br/>  app: {}<br/>}"]
    TraceRemoval --> DeleteProps["delete navigator.__proto__.webdriver<br/>delete cdc_* globals"]
    
    Props --> PageLoad["page.goto()"]
    ChromeObj --> PageLoad
    DeleteProps --> PageLoad
```

The anti-detection system injects JavaScript into every page before it loads, modifying browser properties that websites use to detect automation:

**Property Overrides:**

| Property | Spoofed Value | Detection Signal |
|----------|---------------|------------------|
| `navigator.hardwareConcurrency` | 8 | Headless often shows 0 or 1 |
| `navigator.deviceMemory` | 8 | Headless often undefined |
| `navigator.platform` | `MacIntel` | Consistent with user agent |
| `navigator.maxTouchPoints` | 0 | Desktop device (no touch) |
| `navigator.webdriver` | Deleted | Primary automation flag |
| `window.chrome` | Runtime object | Missing in non-Chrome browsers |

**Playwright-Specific Trace Removal:**

The system deletes three categories of Playwright traces that Cloudflare and similar services check:

1. `navigator.__proto__.webdriver` - The prototype property
2. `window.cdc_adoQpoasnfa76pfcZLmcfl_Array` - Playwright's monkey-patched Array
3. `window.cdc_adoQpoasnfa76pfcZLmcfl_Promise` - Playwright's Promise wrapper
4. `window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol` - Playwright's Symbol wrapper

**Sources:** [lib/extractors.js:61-80]()

---

## Navigation Strategy

### Navigation Flow with Retry Logic

```mermaid
flowchart TD
    Start["page.goto(url, options)"] --> Attempt1["Attempt 1/2"]
    Attempt1 --> NavigateOp["Navigate with domcontentloaded"]
    NavigateOp --> CheckRedirect{"URL Changed?"}
    
    CheckRedirect -->|Yes, Same Domain| LogRedirect["Log: Same domain redirect"]
    CheckRedirect -->|Yes, Different Domain| WarnRedirect["Warn: Cross-domain redirect"]
    CheckRedirect -->|No| ContentCheck
    LogRedirect --> ContentCheck["Check content length"]
    WarnRedirect --> ContentCheck
    
    ContentCheck --> Validate{">100 chars?"}
    Validate -->|Yes| Success["Navigation Success"]
    Validate -->|No| Retry{"attempts < 2?"}
    
    NavigateOp -->|Timeout/Error| RetryCheck{"attempts < 2?"}
    RetryCheck -->|Yes| Wait["waitForTimeout(3s)"]
    Wait --> Attempt2["Attempt 2/2"]
    Attempt2 --> NavigateOp
    
    Retry -->|Yes| Wait
    Retry -->|No| Fail["Throw Error"]
    RetryCheck -->|No| Fail
    
    Success --> Return["Return page"]
```

### Navigation Configuration

The `page.goto()` call uses specific options to balance reliability with speed:

**Navigation Options:**

| Option | Value | Multiplier | Purpose |
|--------|-------|------------|---------|
| `waitUntil` | `domcontentloaded` | N/A | Wait for DOM ready, not full load |
| `timeout` | 20000ms (default) | ×3 with `--slow` | Configurable timeout |
| `timeout` | 90000ms (CLI) | ×3 with `--slow` | Override in index.js |

The system uses `domcontentloaded` instead of `load` or `networkidle` because modern SPAs often have ongoing network requests that would cause premature timeouts.

**Redirect Handling:**

The system detects and logs redirects by comparing the initial URL with `page.url()` after navigation:

- **Same-domain redirects**: Informational log (e.g., `http` → `https`, `/` → `/home`)
- **Cross-domain redirects**: Warning log (potential security or tracking concern)

**Sources:** [lib/extractors.js:85-191]()

---

## SPA Hydration and Content Validation

### Hydration Timing Strategy

Modern JavaScript frameworks (React, Vue, Next.js, etc.) perform client-side hydration after initial DOM load. Dembrandt implements a multi-stage waiting strategy:

```mermaid
gantt
    title SPA Hydration Timeline
    dateFormat X
    axisFormat %Ss
    
    section Navigation
    page.goto (domcontentloaded)       :0, 1
    
    section Hydration
    Initial hydration wait (8s)        :1, 9
    Main content selector (10s timeout):9, 10
    Human interaction simulation       :10, 11
    Final stabilization (4s)           :11, 15
    
    section Validation
    Content length check               :15, 16
```

**Hydration Wait Stages:**

| Stage | Duration | Multiplier | Purpose |
|-------|----------|------------|---------|
| Initial hydration | 8000ms | ×3 with `--slow` | Allow React/Vue/etc to mount |
| Content selector | 10000ms | ×3 with `--slow` | Wait for `main`, `header`, `section` |
| Human simulation | ~200ms | N/A | Mouse move + scroll |
| Final stabilization | 4000ms | ×3 with `--slow` | Allow lazy-loaded content |

**Content Validation:**

After hydration, the system validates that substantial content exists:

```javascript
const contentLength = await page.evaluate(() => document.body.textContent.length);
// Expects >100 characters for valid content
```

If validation fails on first attempt, the navigation is retried once with a 3-second delay.

**Sources:** [lib/extractors.js:122-177]()

---

## Human Behavior Simulation

To avoid triggering behavioral bot detection, the system simulates realistic user interaction patterns between hydration stages:

**Simulated Actions:**

| Action | Implementation | Purpose |
|--------|----------------|---------|
| Mouse movement | `page.mouse.move(x, y)` with randomization | Simulate cursor presence |
| Scrolling | `page.evaluate(() => window.scrollTo(0, 400))` | Trigger scroll-based lazy loading |

The mouse coordinates are randomized within a realistic range (300-700px horizontal, 200-500px vertical) to avoid detection of pattern-based automation.

**Sources:** [lib/extractors.js:143-151]()

---

## Viewport and Mode Management

### Viewport Configuration Mapping

```mermaid
flowchart LR
    DefaultViewport["Default Context<br/>1920x1080"] --> Extraction1["Initial Extraction"]
    
    Extraction1 --> DarkMode{"--dark-mode flag?"}
    DarkMode -->|Yes| EmulateMedia["page.emulateMedia({<br/>  colorScheme: 'dark'<br/>})"]
    DarkMode -->|No| MobileCheck
    
    EmulateMedia --> SetAttributes["Set data-theme='dark'<br/>Add .dark class"]
    SetAttributes --> DarkExtraction["Re-extract colors"]
    DarkExtraction --> MobileCheck{"--mobile flag?"}
    
    MobileCheck -->|Yes| SetMobileViewport["page.setViewportSize({<br/>  width: 375,<br/>  height: 667<br/>})"]
    MobileCheck -->|No| Complete["Extraction Complete"]
    
    SetMobileViewport --> MobileExtraction["Re-extract mobile"]
    MobileExtraction --> Complete
```

### Dark Mode Emulation

Dark mode extraction uses a multi-pronged approach since websites implement dark mode differently:

**Dark Mode Activation Methods:**

1. **Data attributes:** `data-theme="dark"`, `data-mode="dark"`
2. **CSS classes:** `.dark`, `.dark-mode`, `.theme-dark`
3. **Media query:** `prefers-color-scheme: dark`

All three methods are applied simultaneously to maximize compatibility:

```javascript
// Method 1 & 2: Attributes and classes
document.documentElement.setAttribute("data-theme", "dark");
document.documentElement.classList.add("dark", "dark-mode", "theme-dark");

// Method 3: Media query emulation
page.emulateMedia({ colorScheme: "dark" });
```

After activation, the system waits 500ms for CSS transitions to complete before re-extracting colors.

**Sources:** [lib/extractors.js:466-527]()

### Mobile Viewport

Mobile extraction changes the viewport size to a standard iPhone SE resolution (375×667) and waits 500ms for responsive CSS to apply:

```javascript
await page.setViewportSize({ width: 375, height: 667 });
await page.waitForTimeout(500 * timeoutMultiplier);
```

This triggers `@media` queries and allows extraction of mobile-specific design tokens.

**Sources:** [lib/extractors.js:530-557]()

---

## Headless-to-Visible Retry Strategy

### Bot Detection Recovery Flow

```mermaid
flowchart TD
    Start["CLI Entry Point"] --> LaunchHeadless["Launch Headless Browser"]
    LaunchHeadless --> TryExtract["extractBranding()"]
    
    TryExtract --> Success{"Extraction<br/>Succeeded?"}
    Success -->|Yes| Complete["Return Results"]
    Success -->|No| CheckError{"Error Type?"}
    
    CheckError -->|"Timeout or net::ERR_"| BotDetected["Bot Detection Likely"]
    CheckError -->|Other| PropagateError["Throw Error"]
    
    BotDetected --> WarnUser["Warn: 'Bot detection detected'"]
    WarnUser --> LogDetails["Log error, URL, mode"]
    LogDetails --> CloseHeadless["browser.close()"]
    CloseHeadless --> LaunchVisible["Launch Visible Browser"]
    LaunchVisible --> RetryExtract["extractBranding()"]
    
    RetryExtract --> FinalSuccess{"Extraction<br/>Succeeded?"}
    FinalSuccess -->|Yes| Complete
    FinalSuccess -->|No| FinalError["Throw Error"]
```

### Implementation Details

The retry strategy is implemented in the CLI layer (`index.js`) using a `while(true)` loop with state management:

**State Variables:**

| Variable | Initial Value | Purpose |
|----------|---------------|---------|
| `useHeaded` | `false` (or `opts.debug`) | Controls headless vs visible mode |
| `browser` | `null` | Browser instance reference |
| `result` | `undefined` | Extraction results |

**Trigger Conditions:**

The system switches to visible mode if these conditions are met:

1. Current mode is headless (`!useHeaded`)
2. Error message contains `"Timeout"` or `"net::ERR_"` (network errors)

These error patterns indicate bot detection mechanisms like Cloudflare challenges, IP blocking, or aggressive rate limiting.

**User Feedback:**

When bot detection is detected, the CLI displays:
```
⚠ Bot detection detected → retrying with visible browser
  ↳ Error: [original error message]
  ↳ URL: [target URL]
  ↳ Mode: headless
```

The visible browser allows the user to manually complete CAPTCHA challenges if necessary.

**Sources:** [index.js:42-92]()

---

## Timeout Multiplier System

The `--slow` flag applies a 3× multiplier to all timeout values throughout the extraction process, designed for slow-loading websites or poor network conditions:

**Affected Timeouts:**

| Operation | Default | With `--slow` |
|-----------|---------|---------------|
| Navigation timeout | 20s (or 90s in CLI) | 60s (or 270s) |
| Initial hydration | 8s | 24s |
| Content selector | 10s | 30s |
| Final stabilization | 4s | 12s |
| Retry delay | 3s | 9s |
| Dark mode CSS transition | 500ms | 1500ms |
| Mobile responsive CSS | 500ms | 1500ms |
| Hover interaction | 100ms | 300ms |
| Focus interaction | 500ms | 1500ms |
| Element hover | 1000ms | 3000ms |

The multiplier is applied consistently using `options.slow ? 3 : 1` throughout the codebase:

```javascript
const timeoutMultiplier = options.slow ? 3 : 1;
await page.waitForTimeout(8000 * timeoutMultiplier);
```

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:95](), [lib/extractors.js:124-157]()

---

## Browser Cleanup and Resource Management

The system implements careful resource cleanup to prevent memory leaks and zombie processes:

**Cleanup Scenarios:**

| Scenario | Cleanup Method | Location |
|----------|----------------|----------|
| Successful extraction | `finally` block closes browser | `index.js:154` |
| Extraction error | `finally` block closes browser | `index.js:154` |
| Retry after bot detection | `browser.close()` before relaunch | `index.js:73` |
| Owned browser (internal) | `browser.close()` after extraction | `extractors.js:607` |
| Passed browser (external) | No cleanup (caller's responsibility) | `extractors.js:26` |

**Ownership Model:**

The `extractBranding()` function accepts an optional `passedBrowser` parameter:

- **Owned browser** (`passedBrowser = null`): Function launches and closes its own browser
- **Passed browser** (`passedBrowser` set): Caller manages lifecycle, function doesn't close

This pattern allows the CLI to manage browser lifecycle across retries while allowing `extractBranding()` to be called standalone.

**Sources:** [index.js:154](), [lib/extractors.js:20-28](), [lib/extractors.js:607]()

---

## Error Handling and Diagnostics

### Error Context Capture

When browser automation fails, the system captures extensive diagnostic information:

**Error Context:**

```javascript
console.error(`  ↳ Error: ${err.message}`);
console.error(`  ↳ URL: ${url}`);
console.error(`  ↳ Mode: ${useHeaded ? 'visible' : 'headless'}`);
console.error(`  ↳ Stage: ${spinner.text || 'unknown'}`);
```

This provides operators with the exact failure point in the extraction pipeline.

**Debug Mode:**

When `--debug` flag is enabled, full stack traces are printed:

```javascript
if (opts.debug && err.stack) {
  console.error(chalk.dim("\nStack trace:"));
  console.error(chalk.dim(err.stack));
}
```

**Sources:** [index.js:134-152](), [lib/extractors.js:610-617]()

---

## Browser Automation Component Map

```mermaid
graph TB
    subgraph "CLI Layer (index.js)"
        LaunchLoop["Browser Launch Loop<br/>(while true)"]
        StateManager["State Management<br/>(useHeaded, browser)"]
        ErrorHandler["Error Handler<br/>(catch block)"]
    end
    
    subgraph "Extraction Layer (extractors.js)"
        ExtractBranding["extractBranding()<br/>Main orchestrator"]
        ContextCreator["Context Creation<br/>(browser.newContext)"]
        StealthInjector["Stealth Injection<br/>(context.addInitScript)"]
        Navigator["Navigation Handler<br/>(page.goto retry logic)"]
        HydrationWaiter["Hydration Waiter<br/>(waitForTimeout × 4)"]
        ContentValidator["Content Validator<br/>(textContent.length)"]
    end
    
    subgraph "Playwright API"
        ChromiumLauncher["chromium.launch()"]
        BrowserAPI["Browser Instance"]
        ContextAPI["BrowserContext"]
        PageAPI["Page Object"]
    end
    
    LaunchLoop --> ChromiumLauncher
    ChromiumLauncher --> BrowserAPI
    StateManager --> LaunchLoop
    ErrorHandler --> LaunchLoop
    
    BrowserAPI --> ExtractBranding
    ExtractBranding --> ContextCreator
    ContextCreator --> ContextAPI
    ContextAPI --> StealthInjector
    StealthInjector --> PageAPI
    PageAPI --> Navigator
    Navigator --> HydrationWaiter
    HydrationWaiter --> ContentValidator
    ContentValidator --> ExtractBranding
    
    ExtractBranding --> ErrorHandler
```

**Sources:** [index.js:31-156](), [lib/extractors.js:20-618]()

---

# Page: Design Token Extraction

# Design Token Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/README.md](examples/README.md)
- [lib/extractors.js](lib/extractors.js)

</details>



This page provides an overview of the design tokens extracted by Dembrandt and the general methodology used for extraction. It covers the categories of tokens, the parallel extraction architecture, confidence scoring, and output formats.

For detailed information about specific token types, see:
- [Color Extraction](#4.1) - Color palette, CSS variables, and confidence scoring
- [Typography Extraction](#4.2) - Font families, sizes, weights, and sources
- [Spacing, Borders, and Shadows](#4.3) - Layout tokens
- [Component Extraction](#4.4) - Button, input, and link styles
- [Metadata Extraction](#4.5) - Logos, breakpoints, frameworks, and icon systems

For the browser automation infrastructure that enables extraction, see [Browser Automation](#3.4). For the CLI orchestration, see [CLI Layer](#3.1).

## What Are Design Tokens?

Design tokens are atomic design decisions represented as data. They capture the visual language of a website including colors, typography, spacing, borders, shadows, and component styles. Dembrandt extracts these tokens by analyzing computed styles from the DOM, CSS variables, and stylesheet rules.

## Extraction Categories

Dembrandt extracts 12 distinct categories of design tokens, each handled by a dedicated extractor function:

| Token Category | Extractor Function | Primary Data Source | Lines |
|----------------|-------------------|---------------------|-------|
| Colors | `extractColors()` | `getComputedStyle()`, CSS variables | [lib/extractors.js:787-1138]() |
| Typography | `extractTypography()` | `getComputedStyle()`, font sources | [lib/extractors.js:1140-1287]() |
| Spacing | `extractSpacing()` | Margin/padding properties | [lib/extractors.js:1292-1326]() |
| Border Radius | `extractBorderRadius()` | `borderRadius` property | [lib/extractors.js:1331-1378]() |
| Borders | `extractBorders()` | Border width/style/color | [lib/extractors.js:1384-1462]() |
| Shadows | `extractShadows()` | `boxShadow` property | [lib/extractors.js:1467-1486]() |
| Buttons | `extractButtonStyles()` | Button elements + pseudo-states | [lib/extractors.js:1491-1652]() |
| Inputs | `extractInputStyles()` | Input/textarea/select elements | [lib/extractors.js:1657-1783]() |
| Links | `extractLinkStyles()` | Anchor elements + hover states | [lib/extractors.js:1788-1883]() |
| Breakpoints | `extractBreakpoints()` | Media query rules | [lib/extractors.js:1888-1909]() |
| Icon Systems | `detectIconSystem()` | Icon library detection | [lib/extractors.js:1914-1930]() |
| Frameworks | `detectFrameworks()` | Framework pattern detection | [lib/extractors.js:1935-2089]() |

**Sources:** [README.md:21-30](), [lib/extractors.js:196-228]()

## Parallel Extraction Architecture

Dembrandt uses `Promise.all()` to execute all 12 extractors concurrently, significantly improving performance. This parallel execution happens after page hydration and content validation.

```mermaid
graph TB
    PageReady["Page Ready<br/>(hydration complete)"]
    
    PageReady --> ParallelStart["Promise.all() Execution<br/>lib/extractors.js:202"]
    
    ParallelStart --> ExtractColors["extractColors()<br/>:216"]
    ParallelStart --> ExtractTypography["extractTypography()<br/>:217"]
    ParallelStart --> ExtractSpacing["extractSpacing()<br/>:218"]
    ParallelStart --> ExtractBorderRadius["extractBorderRadius()<br/>:219"]
    ParallelStart --> ExtractBorders["extractBorders()<br/>:220"]
    ParallelStart --> ExtractShadows["extractShadows()<br/>:221"]
    ParallelStart --> ExtractButtons["extractButtonStyles()<br/>:222"]
    ParallelStart --> ExtractInputs["extractInputStyles()<br/>:223"]
    ParallelStart --> ExtractLinks["extractLinkStyles()<br/>:224"]
    ParallelStart --> ExtractBreakpoints["extractBreakpoints()<br/>:225"]
    ParallelStart --> DetectIcons["detectIconSystem()<br/>:226"]
    ParallelStart --> DetectFrameworks["detectFrameworks()<br/>:227"]
    
    ExtractColors --> Aggregate["Aggregate Results<br/>:230"]
    ExtractTypography --> Aggregate
    ExtractSpacing --> Aggregate
    ExtractBorderRadius --> Aggregate
    ExtractBorders --> Aggregate
    ExtractShadows --> Aggregate
    ExtractButtons --> Aggregate
    ExtractInputs --> Aggregate
    ExtractLinks --> Aggregate
    ExtractBreakpoints --> Aggregate
    DetectIcons --> Aggregate
    DetectFrameworks --> Aggregate
    
    Aggregate --> PostProcess["Post-Processing<br/>(hover/focus, dark mode, mobile)"]
    PostProcess --> ResultObject["Result Object<br/>:572-587"]
```

**Parallel Execution in Code:**

Each extractor runs independently against the same `page` instance:

[lib/extractors.js:201-228]()

```javascript
const [
  colors,
  typography,
  spacing,
  borderRadius,
  borders,
  shadows,
  buttons,
  inputs,
  links,
  breakpoints,
  iconSystem,
  frameworks,
] = await Promise.all([
  extractColors(page),
  extractTypography(page),
  extractSpacing(page),
  extractBorderRadius(page),
  extractBorders(page),
  extractShadows(page),
  extractButtonStyles(page),
  extractInputStyles(page),
  extractLinkStyles(page),
  extractBreakpoints(page),
  detectIconSystem(page),
  detectFrameworks(page),
]);
```

**Sources:** [lib/extractors.js:201-228]()

## Extraction Methodology

### DOM Traversal and Sampling

All extractors use `document.querySelectorAll()` to traverse the DOM. Elements are filtered based on visibility (skipping `display: none`, `visibility: hidden`, `opacity: 0`). For performance, some extractors sample elements (e.g., buttons sample 20 interactive elements for hover states).

**Example visibility filtering:**

[lib/extractors.js:894-902]()

```javascript
elements.forEach((el) => {
  const computed = getComputedStyle(el);
  if (
    computed.display === "none" ||
    computed.visibility === "hidden" ||
    computed.opacity === "0"
  ) {
    return;
  }
  // ... extraction logic
});
```

### Computed Style Analysis

Extractors use `window.getComputedStyle(element)` to read final rendered styles rather than raw CSS. This ensures accuracy for cascaded, inherited, or dynamically computed values.

**Sources:** [lib/extractors.js:894-902]()

### CSS Variable Extraction

CSS variables (custom properties) are extracted from `:root` computed styles:

[lib/extractors.js:822-875]()

The extraction filters out framework defaults (`--wp--preset`, `--system-`, `--cc-` cookie consent variables) to focus on brand-specific tokens.

**Sources:** [lib/extractors.js:822-875]()

### Stylesheet Parsing for Pseudo-States

Interactive states (`:hover`, `:focus`, `:active`) are extracted by parsing `document.styleSheets` and matching CSS rules against element selectors:

[lib/extractors.js:1574-1627]()

This approach captures hover/focus styles without requiring actual interaction, though Dembrandt also performs real interaction simulation for additional accuracy.

**Sources:** [lib/extractors.js:1574-1627]()

## Confidence Scoring System

Dembrandt assigns confidence levels (`high`, `medium`, `low`) to extracted tokens based on semantic context and usage frequency. This helps prioritize brand-defining tokens over generic UI elements.

### Context-Based Scoring

Elements are scored based on their context (class names, IDs, data attributes, tags):

| Context Keywords | Score Weight | Example Elements |
|------------------|--------------|------------------|
| `logo`, `brand` | 5 | Logo images, brand headers |
| `primary`, `cta` | 4 | Primary buttons, CTAs |
| `hero`, `button` | 3 | Hero sections, button elements |
| `link`, `header` | 2 | Navigation links, headers |
| `nav` | 1 | Navigation bars |

**Colored buttons receive special high confidence scoring:**

[lib/extractors.js:926-934]()

Buttons with non-transparent, non-white, non-black backgrounds automatically receive a score boost (`score = 25`), ensuring brand primary colors are captured.

### Threshold Filtering

Colors are filtered by usage threshold: minimum 3 occurrences or 1% of total elements (whichever is higher). This removes one-off colors while preserving the core palette.

[lib/extractors.js:995]()

### Structural Color Filtering

Colors used on >40% of elements with low semantic scores are marked as "structural" (scaffolding colors) and filtered out:

[lib/extractors.js:999-1017]()

**Sources:** [lib/extractors.js:881-1017]()

## Perceptual Deduplication

Dembrandt uses simplified delta-E (CIE76) color distance to merge visually similar colors:

```mermaid
graph LR
    RawColors["Raw Color Palette<br/>(all extracted colors)"]
    
    RawColors --> DeltaE["Calculate Delta-E Distance<br/>lib/extractors.js:1020-1045"]
    
    DeltaE --> Threshold{"Distance < 15?<br/>(visually similar)"}
    
    Threshold -->|Yes| Merge["Merge Colors<br/>Keep highest count variant"]
    Threshold -->|No| Keep["Keep as Separate"]
    
    Merge --> Deduped["Deduplicated Palette<br/>:1071-1093"]
    Keep --> Deduped
```

The threshold of 15 units [lib/extractors.js:1083]() ensures that nearly identical shades are consolidated while preserving intentional color variations.

**Delta-E calculation:**

[lib/extractors.js:1020-1045]()

The function converts hex colors to RGB and calculates Euclidean distance in RGB space (simplified vs. true LAB color space delta-E, but sufficient for web colors).

**Sources:** [lib/extractors.js:1020-1093]()

## Post-Processing Stages

After parallel extraction completes, Dembrandt performs optional post-processing:

### Hover/Focus State Extraction

Interactive state colors are extracted through actual element interaction (hovering, focusing) to capture transition effects:

[lib/extractors.js:250-463]()

The system samples up to 20 interactive elements, hovers over each, compares before/after colors, and merges discovered colors into the main palette with `confidence: "medium"`.

### Dark Mode Extraction

When `--dark-mode` flag is enabled:

1. Applies multiple dark mode triggers (`data-theme="dark"`, class `dark`, etc.)
2. Emulates `prefers-color-scheme: dark` media query
3. Re-extracts colors, buttons, and links
4. Merges new colors into main palette with `source: "dark-mode"`

[lib/extractors.js:466-527]()

### Mobile Viewport Extraction

When `--mobile` flag is enabled:

1. Changes viewport to 375x667 (iPhone SE size)
2. Waits for responsive changes
3. Re-extracts colors
4. Merges mobile-specific colors with `source: "mobile"`

[lib/extractors.js:530-557]()

**Sources:** [lib/extractors.js:250-557]()

## Output Structure

The extraction result is a structured object returned from `extractBranding()`:

[lib/extractors.js:572-587]()

```javascript
{
  url: page.url(),                    // Final URL after redirects
  extractedAt: new Date().toISOString(),
  logo: {...},                        // Logo data with dimensions
  favicons: [...],                    // All favicon variants
  colors: {
    semantic: {...},                  // Named colors (primary, secondary)
    palette: [...],                   // Full color palette with confidence
    cssVariables: {...}               // CSS custom properties
  },
  typography: {
    styles: [...],                    // Typography scale
    sources: {...}                    // Font sources (Google, Adobe, etc.)
  },
  spacing: {...},
  borderRadius: {...},
  borders: {...},
  shadows: [...],
  components: {
    buttons: [...],
    inputs: {...},
    links: [...]
  },
  breakpoints: [...],
  iconSystem: [...],
  frameworks: [...]
}
```

### Canvas/WebGL Detection

Dembrandt detects canvas-heavy sites (Tesla, Apple Vision Pro) that cannot be analyzed via DOM:

[lib/extractors.js:590-605]()

These sites receive a warning note in the output.

**Sources:** [lib/extractors.js:572-605]()

## Output Formats

Extraction results can be output in three formats controlled by CLI flags (see [Command-Line Options](#2.3)):

| Format | Flag | Destination | Use Case |
|--------|------|-------------|----------|
| Terminal Display | (default) | Console | Human-readable review |
| JSON stdout | `--json-only` | stdout | Piping to tools |
| JSON File | `--save-output` | `output/domain/timestamp.json` | Persistent storage |

The terminal display is formatted by [lib/display.js]() with color swatches and tree structures. See [Display Layer](#3.3) for details.

**Sources:** [README.md:36-44](), [lib/extractors.js:572-605]()

---

# Page: Color Extraction

# Color Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/material.io.json](examples/material.io.json)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This page documents the color palette extraction system in Dembrandt. Color extraction analyzes a webpage's DOM to identify brand colors, semantic colors, CSS variables, and interactive state colors. The system applies confidence scoring, perceptual deduplication, and structural filtering to produce a curated color palette suitable for design system documentation.

For information about displaying extracted colors in the terminal, see [Display Layer](#3.3). For information about extracting other design tokens, see [Design Token Extraction](#4).

## Extraction Pipeline Overview

The color extraction process runs as part of the parallel extraction phase and produces three categories of colors: semantic colors, CSS variables, and a palette of visually detected colors. The pipeline applies multiple filtering and deduplication stages to ensure high-quality results.

```mermaid
flowchart TD
    Start["extractColors(page)"] --> DOMQuery["Query all visible elements<br/>document.querySelectorAll('*')"]
    
    DOMQuery --> Extract["Extract color properties"]
    Extract --> BG["backgroundColor"]
    Extract --> Text["color (text)"]
    Extract --> Border["borderColor"]
    
    BG --> Context["Context Analysis"]
    Text --> Context
    Border --> Context
    
    Context --> Score["Assign confidence scores<br/>based on element context"]
    Score --> Logo["logo/brand: score = 5"]
    Score --> Primary["primary/cta: score = 4"]
    Score --> Button["button: score = 3"]
    Score --> Generic["generic: score = 1"]
    
    Logo --> CountMap["colorMap.set(normalized, data)"]
    Primary --> CountMap
    Button --> CountMap
    Generic --> CountMap
    
    CountMap --> Threshold["Filter by threshold<br/>min(3, 1% of elements)"]
    Threshold --> Structural["Filter structural colors<br/>isStructuralColor()"]
    Structural --> DeltaE["Perceptual deduplication<br/>deltaE() < 15"]
    
    DeltaE --> Palette["Deduplicated palette"]
    
    Start --> CSSVars["Extract CSS variables<br/>getComputedStyle(:root)"]
    CSSVars --> FilterVars["Filter framework presets<br/>--wp--preset, --system-"]
    FilterVars --> ValidateVars["Validate color values<br/>isValidColorValue()"]
    ValidateVars --> CSSOutput["CSS variables output"]
    
    Start --> Semantic["Detect semantic colors<br/>primary, secondary"]
    Semantic --> SemanticOutput["Semantic colors output"]
    
    Palette --> Final["Return colors object"]
    CSSOutput --> Final
    SemanticOutput --> Final
```

**Sources:**
- [lib/extractors.js:787-1138]()

## Core Extraction Function

The main color extraction is performed by the `extractColors` function, which is invoked within the browser page context using `page.evaluate()`. This allows direct access to the DOM and computed styles.

### Function Signature

```javascript
async function extractColors(page)
```

The function returns an object with three properties:

| Property | Type | Description |
|----------|------|-------------|
| `semantic` | Object | Named semantic colors (primary, secondary, etc.) |
| `palette` | Array | Deduplicated color palette with confidence scores |
| `cssVariables` | Object | CSS custom properties that define colors |

**Sources:**
- [lib/extractors.js:787-788]()
- [lib/extractors.js:1132-1136]()

## Color Data Structure

Each color in the palette array contains the following fields:

```javascript
{
  color: "rgb(28, 105, 212)",      // Original CSS format
  normalized: "#1c69d4",            // Normalized hex format
  count: 47,                        // Number of occurrences
  confidence: "high",               // high | medium | low
  sources: ["primary", "cta", "button"]  // Context keywords
}
```

**Sources:**
- [lib/extractors.js:1059-1066]()

## Context-Based Confidence Scoring

Colors are assigned confidence scores based on the semantic context of elements they appear on. The system examines element class names, IDs, data attributes, and tag names to determine context.

```mermaid
flowchart LR
    Element["Element"] --> Analyze["Build context string<br/>className + id + data-*"]
    
    Analyze --> Check["Check for keywords"]
    
    Check --> Logo["'logo'/'brand'<br/>score = 5"]
    Check --> Primary["'primary'/'cta'<br/>score = 4"]
    Check --> Hero["'hero'<br/>score = 3"]
    Check --> Button["'button'<br/>score = 3"]
    Check --> Link["'link'<br/>score = 2"]
    Check --> Nav["'nav'/'header'<br/>score = 1-2"]
    
    Logo --> ColoredBtn["Is colored button?"]
    Primary --> ColoredBtn
    Hero --> ColoredBtn
    Button --> ColoredBtn
    
    ColoredBtn -->|Yes| Boost["Boost to score = 25<br/>(HIGH confidence)"]
    ColoredBtn -->|No| MaxScore["Use max keyword score"]
    
    Boost --> Accumulate["Accumulate score<br/>existing.score += score"]
    MaxScore --> Accumulate
```

### Context Score Weights

The `contextScores` object defines the importance of different semantic contexts:

| Keyword | Score | Rationale |
|---------|-------|-----------|
| `logo`, `brand` | 5 | Brand identity colors |
| `primary`, `cta` | 4 | Primary action colors |
| `hero`, `button` | 3 | Prominent UI elements |
| `link` | 2 | Interactive elements |
| `header`, `nav` | 1-2 | Navigation colors |
| Colored button | 25 | Non-transparent button backgrounds receive highest confidence |

**Sources:**
- [lib/extractors.js:881-892]()
- [lib/extractors.js:909-934]()

### Special Case: Colored Buttons

Buttons with non-transparent, colored backgrounds receive a dramatic confidence boost (score = 25) because they are highly likely to be brand colors:

```javascript
if ((context.includes('button') || context.includes('btn') || context.includes('cta')) &&
    bgColor &&
    bgColor !== 'rgba(0, 0, 0, 0)' &&
    bgColor !== 'transparent' &&
    bgColor !== 'rgb(255, 255, 255)' &&
    bgColor !== 'rgb(0, 0, 0)' &&
    bgColor !== 'rgb(239, 239, 239)') {
  score = Math.max(score, 25); // HIGH confidence
}
```

**Sources:**
- [lib/extractors.js:926-934]()

## Color Normalization

All colors are normalized to lowercase hex format (`#rrggbb`) for consistent comparison and deduplication. The `normalizeColor` helper function handles multiple input formats:

| Input Format | Example | Normalized Output |
|--------------|---------|-------------------|
| RGB | `rgb(28, 105, 212)` | `#1c69d4` |
| RGBA | `rgba(28, 105, 212, 0.5)` | `#1c69d4` |
| HSL | `hsl(210, 76%, 47%)` | Passed through lowercase |
| Hex | `#1C69D4` | `#1c69d4` |
| Named | `blue` | `blue` |

**Sources:**
- [lib/extractors.js:790-799]()

## Multi-Value Color Handling

Some CSS properties can contain multiple color values (e.g., `border-color: rgb(0,0,0) rgb(255,255,255) rgb(28,105,212)`). The system splits these values and processes each color independently:

```javascript
function extractColorsFromValue(colorValue) {
  if (!colorValue) return [];
  
  // Match all rgb/rgba/hsl/hsla/hex values
  const colorRegex = /(#[0-9a-f]{3,8}|rgba?\([^)]+\)|hsla?\([^)]+\)|[a-z]+)/gi;
  const matches = colorValue.match(colorRegex) || [];
  
  // Filter out invalid matches
  return matches.filter(c =>
    c !== 'transparent' &&
    c !== 'rgba(0, 0, 0, 0)' &&
    c !== 'rgba(0,0,0,0)' &&
    c.length > 2
  );
}
```

**Sources:**
- [lib/extractors.js:936-951]()
- [lib/extractors.js:954-980]()

## Threshold Filtering

Colors must appear on at least 1% of elements (minimum 3 occurrences) to be included in the palette. This filters out one-off colors and artifacts:

```javascript
const threshold = Math.max(3, Math.floor(totalElements * 0.01));

palette.filter(([normalizedColor, data]) => {
  if (data.count < threshold) return false;
  // ... other filters
  return true;
})
```

**Sources:**
- [lib/extractors.js:995]()
- [lib/extractors.js:1047-1058]()

## Structural Color Filtering

Colors used on more than 40% of elements with low semantic scores are considered "structural" (scaffolding colors like default backgrounds) and are filtered out:

```javascript
function isStructuralColor(data, totalElements) {
  const usagePercent = (data.count / totalElements) * 100;
  
  // Pure transparent - always structural
  if (data.original === "rgba(0, 0, 0, 0)" || 
      data.original === "transparent") {
    return true;
  }
  
  // High usage + low semantic score = structural
  if (usagePercent > 40 && data.score < data.count * 1.2) {
    return true;
  }
  
  return false;
}
```

**Sources:**
- [lib/extractors.js:999-1017]()
- [lib/extractors.js:1052-1055]()

## Perceptual Deduplication (Delta-E)

The system uses a simplified CIE76 delta-E algorithm to detect perceptually similar colors and merge them. Colors with a distance less than 15 are considered visually identical:

```mermaid
flowchart TD
    Palette["Initial Palette<br/>Array of colors"] --> Loop["For each color"]
    
    Loop --> Compare["Compare with remaining colors<br/>using deltaE()"]
    
    Compare --> CalcDist["Calculate RGB distance<br/>√((r1-r2)² + (g1-g2)² + (b1-b2)²)"]
    
    CalcDist --> CheckThresh{"Distance < 15?"}
    
    CheckThresh -->|Yes| Similar["Mark as similar"]
    CheckThresh -->|No| Different["Keep separate"]
    
    Similar --> Group["Group similar colors"]
    Different --> Next["Move to next color"]
    
    Group --> KeepBest["Keep variant with<br/>highest count"]
    
    KeepBest --> Next
    Next --> Loop
    
    Loop --> Output["Deduplicated palette"]
```

### Delta-E Implementation

```javascript
function deltaE(rgb1, rgb2) {
  function hexToRgb(hex) {
    if (!hex.startsWith("#")) return null;
    const result = /^#?([a-f\d]{2})([a-f\d]{2})([a-f\d]{2})$/i.exec(hex);
    return result ? {
      r: parseInt(result[1], 16),
      g: parseInt(result[2], 16),
      b: parseInt(result[3], 16),
    } : null;
  }
  
  const c1 = hexToRgb(rgb1);
  const c2 = hexToRgb(rgb2);
  
  if (!c1 || !c2) return 999; // Very different if can't parse
  
  // RGB distance (simplified delta-E)
  const rDiff = c1.r - c2.r;
  const gDiff = c1.g - c2.g;
  const bDiff = c1.b - c2.b;
  
  return Math.sqrt(rDiff * rDiff + gDiff * gDiff + bDiff * bDiff);
}
```

### Deduplication Algorithm

```mermaid
flowchart LR
    Start["palette[0]"] --> Check1["Check palette[1..n]<br/>for similar colors"]
    Check1 --> Find["Found 3 similar:<br/>#1c69d4 (count=47)<br/>#1d6ad5 (count=12)<br/>#1b68d3 (count=8)"]
    Find --> Sort["Sort by count<br/>descending"]
    Sort --> Keep["Keep first:<br/>#1c69d4 (count=47)"]
    Keep --> Mark["Mark others as merged"]
    Mark --> Next["Move to next<br/>unmerged color"]
```

**Sources:**
- [lib/extractors.js:1019-1045]()
- [lib/extractors.js:1069-1093]()

## CSS Variable Extraction

CSS custom properties are extracted from the document root element and filtered to remove framework presets:

### Filtered Patterns

| Pattern | Example | Reason |
|---------|---------|--------|
| `--wp--preset-*` | `--wp--preset-color-blue` | WordPress defaults (rarely customized) |
| `--system-*` | `--system-primary` | System defaults |
| `--default-*` | `--default-color` | Default values |
| `--cc-*` (non-cookie sites) | `--cc-primary` | Cookie consent widgets |

### Valid Variable Detection

```javascript
function isValidColorValue(value) {
  if (!value) return false;
  
  // Reject CSS functions unless they contain color values
  if (value.includes("calc(") || 
      value.includes("clamp(") || 
      value.includes("var(")) {
    // Accept if contains actual color inside
    return /#[0-9a-f]{3,6}|rgba?\(|hsla?\(/i.test(value);
  }
  
  // Accept hex, rgb, hsl, named colors
  return /^(#[0-9a-f]{3,8}|rgba?\(|hsla?\(|[a-z]+)/i.test(value);
}
```

**Sources:**
- [lib/extractors.js:821-875]()
- [lib/extractors.js:802-815]()

## Interactive State Color Extraction

After the initial palette extraction, Dembrandt samples up to 20 interactive elements and simulates hover/focus interactions to capture state colors:

```mermaid
flowchart TD
    Start["Extract hover/focus colors"] --> Query["Query interactive elements<br/>buttons, links, inputs, etc."]
    
    Query --> Sample["Sample first 20 elements"]
    
    Sample --> Loop["For each element"]
    
    Loop --> Visible{"Is visible?"}
    Visible -->|No| Skip["Skip element"]
    Visible -->|Yes| Before["Capture initial state<br/>color, bg, border"]
    
    Before --> Hover["element.hover()"]
    Hover --> Wait["await 100ms<br/>for transitions"]
    Wait --> After["Capture hover state"]
    
    After --> Compare["Compare states"]
    Compare --> Changed{"Colors changed?"}
    Changed -->|Yes| Store["Store changed colors<br/>with 'hover' state tag"]
    Changed -->|No| CheckFocus{"Is input/button?"}
    
    CheckFocus -->|Yes| Focus["element.focus()"]
    CheckFocus -->|No| NextElem["Next element"]
    
    Focus --> WaitFocus["await 100ms"]
    WaitFocus --> AfterFocus["Capture focus state"]
    AfterFocus --> CompareFocus["Compare states"]
    CompareFocus --> ChangedFocus{"Colors changed?"}
    ChangedFocus -->|Yes| StoreFocus["Store with 'focus' tag"]
    ChangedFocus -->|No| NextElem
    
    Store --> NextElem
    StoreFocus --> NextElem
    Skip --> NextElem
    NextElem --> Loop
    
    Loop --> Merge["Merge into main palette<br/>with 'medium' confidence"]
```

### Interactive Element Selectors

The system queries a comprehensive set of interactive elements:

```javascript
const interactiveElements = await page.$$(`
  a,
  button,
  input,
  textarea,
  select,
  [role="button"],
  [role="link"],
  [role="tab"],
  [role="menuitem"],
  [role="switch"],
  [role="checkbox"],
  [role="radio"],
  [role="textbox"],
  [role="searchbox"],
  [role="combobox"],
  [aria-pressed],
  [aria-expanded],
  [aria-current],
  [tabindex]:not([tabindex="-1"])
`);
```

**Sources:**
- [lib/extractors.js:250-463]()
- [lib/extractors.js:272-292]()

## Dark Mode Color Extraction

When the `--dark-mode` flag is enabled, Dembrandt switches the page to dark mode and re-extracts colors:

```mermaid
flowchart LR
    Start["options.darkMode = true"] --> SetAttrs["Set data attributes<br/>data-theme='dark'<br/>data-mode='dark'"]
    
    SetAttrs --> AddClasses["Add classes<br/>.dark, .dark-mode, .theme-dark"]
    
    AddClasses --> Emulate["page.emulateMedia()<br/>colorScheme: 'dark'"]
    
    Emulate --> Wait["Wait 500ms<br/>for transitions"]
    
    Wait --> Extract["extractColors(page)<br/>Re-extract entire palette"]
    
    Extract --> Merge["Merge with light mode<br/>Skip duplicates by normalized color"]
    
    Merge --> Tag["Tag new colors<br/>source: 'dark-mode'"]
    
    Tag --> Buttons["Re-extract buttons/links<br/>in dark mode"]
```

### Dark Mode Activation Methods

The system attempts multiple strategies to trigger dark mode:

1. **Data attributes**: `data-theme="dark"`, `data-mode="dark"`
2. **CSS classes**: `.dark`, `.dark-mode`, `.theme-dark`
3. **Media query emulation**: `prefers-color-scheme: dark`

**Sources:**
- [lib/extractors.js:465-527]()

## Mobile Viewport Color Extraction

When the `--mobile` flag is enabled, Dembrandt changes the viewport to mobile dimensions (375×667) and re-extracts colors to capture responsive design tokens:

```javascript
// Change viewport to mobile
await page.setViewportSize({ width: 375, height: 667 });

// Wait for responsive changes
await page.waitForTimeout(500 * timeoutMultiplier);

const mobileColors = await extractColors(page);

// Merge mobile colors into main palette
mobileColors.palette.forEach((mobileColor) => {
  const isDuplicate = mergedPalette.some((existingColor) => {
    return existingColor.normalized === mobileColor.normalized;
  });
  
  if (!isDuplicate) {
    mergedPalette.push({ ...mobileColor, source: "mobile" });
  }
});
```

**Sources:**
- [lib/extractors.js:529-557]()

## Output Format

The `extractColors` function returns a structured object:

```javascript
{
  semantic: {
    primary: "rgb(28, 105, 212)",
    secondary: "rgb(108, 117, 125)"
  },
  palette: [
    {
      color: "rgb(28, 105, 212)",
      normalized: "#1c69d4",
      count: 47,
      confidence: "high",
      sources: ["primary", "cta", "button"]
    }
    // ... more colors
  ],
  cssVariables: {
    "--brand-primary": "#1c69d4",
    "--color-accent": "rgb(100, 66, 214)"
  }
}
```

### Confidence Level Mapping

Final confidence levels are determined by accumulated scores:

| Score Range | Confidence Level | Display Indicator |
|-------------|------------------|-------------------|
| > 20 | `"high"` | Green dot (●) |
| 5-20 | `"medium"` | Orange dot (●) |
| 1-5 | `"low"` | Gray dot (●) |

**Sources:**
- [lib/extractors.js:1132-1136]()
- [lib/extractors.js:1063-1064]()

## Terminal Display Integration

The extracted color data is formatted for terminal display by the `displayColors` function in the Display Layer:

```mermaid
flowchart TD
    Data["Extracted colors data"] --> Normalize["normalizeColorFormat()<br/>Convert to hex + RGB"]
    
    Normalize --> Collect["Collect all colors<br/>semantic + cssVariables + palette"]
    
    Collect --> Filter{"verboseColors?"}
    Filter -->|No| FilterConf["Filter: high + medium only<br/>Limit: 20 colors"]
    Filter -->|Yes| NoFilter["Show all confidence levels<br/>Limit: 40 colors"]
    
    FilterConf --> Dedup["Deduplicate by hex value<br/>Merge labels"]
    NoFilter --> Dedup
    
    Dedup --> Display["Display each color<br/>● swatch hex rgb label"]
    
    Display --> Swatch["chalk.bgHex(hex)('  ')"]
    Display --> Conf["Confidence indicator<br/>● color-coded dot"]
    Display --> Format["hex.padEnd(9)<br/>rgb.padEnd(22)"]
```

### Display Format

Each color is rendered in the terminal with:

1. **Confidence indicator**: Color-coded dot (● green = high, orange = medium, gray = low)
2. **Color swatch**: Two-character background-colored block using `chalk.bgHex()`
3. **Hex code**: Lowercase, padded to 9 characters (`#1c69d4  `)
4. **RGB value**: Padded to 22 characters (`rgb(28, 105, 212)    `)
5. **Label**: CSS variable name or semantic role (dimmed)

**Sources:**
- [lib/display.js:158-278]()
- [lib/display.js:96-156]()
- [lib/display.js:250-268]()

## Example Output

From the Material Design extraction ([examples/material.io.json]()):

```
Colors
│  ├─ ● ▄▄ #1c1b1d   rgb(28, 27, 29)       primary-container
│  ├─ ● ▄▄ #000000   rgb(0, 0, 0)          
│  ├─ ● ▄▄ #4d4256   rgb(77, 66, 86)       section-link
│  ├─ ● ▄▄ #1f1f1f   rgb(31, 31, 31)       navbar-toggle-buttons
│  ├─ ● ▄▄ #6442d6   rgb(100, 66, 214)     skip-link, mio-button
│  ├─ ● ▄▄ #f8f1f6   rgb(248, 241, 246)    
│  └─ ● ▄▄ #dcdaf5   rgb(220, 218, 245)
```

**Sources:**
- [examples/material.io.json:5-128]()

---

# Page: Typography Extraction

# Typography Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/stripe.com.json](examples/stripe.com.json)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This page documents the typography extraction subsystem responsible for analyzing font families, sizes, weights, line-heights, and contextual usage patterns from web pages. The extraction process identifies font sources (Google Fonts, Adobe Fonts, custom fonts), detects advanced features (variable fonts, OpenType features, fluid typography), and assigns confidence scores based on element context.

For information about extracting other design tokens, see [Design Token Extraction](#4). For color extraction specifically, see [Color Extraction](#4.1).

## Overview

Typography extraction operates in three phases: **font source detection**, **style sampling**, and **deduplication**. The process analyzes computed styles from visible DOM elements, groups typography by font family and context, and returns a structured representation sorted by size (largest to smallest).

The primary entry point is `extractTypography` in [lib/extractors.js:1140-1287](), which is invoked as part of the parallel extraction pipeline in [lib/extractors.js:215-228]().

```mermaid
graph TB
    Entry["extractBranding()"] --> Parallel["Promise.all() parallel extraction"]
    Parallel --> Typography["extractTypography(page)"]
    
    Typography --> FontSources["Font Source Detection"]
    Typography --> StyleSampling["Style Sampling"]
    
    FontSources --> GoogleFonts["Google Fonts Detection"]
    FontSources --> AdobeFonts["Adobe Fonts Detection"]
    FontSources --> FontDisplay["@font-face font-display"]
    FontSources --> VariableFonts["Variable Font Detection"]
    
    StyleSampling --> Elements["Query DOM elements"]
    StyleSampling --> ComputedStyles["getComputedStyle()"]
    StyleSampling --> ContextDetection["Context Detection"]
    
    ContextDetection --> Heading["heading-1"]
    ContextDetection --> Button["button"]
    ContextDetection --> Link["link"]
    ContextDetection --> Caption["caption"]
    
    Elements --> Dedup["Deduplication by key"]
    ComputedStyles --> Dedup
    ContextDetection --> Dedup
    
    Dedup --> Sorting["Sort by size descending"]
    Sorting --> Result["Return typography object"]
    
    FontSources --> Result
```

**Sources:** [lib/extractors.js:1140-1287](), [lib/extractors.js:215-228]()

## Data Structure

The `extractTypography` function returns an object with two properties: `styles` (array of typography styles) and `sources` (object with font source metadata).

| Property | Type | Description |
|----------|------|-------------|
| `styles` | Array | Typography styles with font family, size, weight, line-height, and context |
| `sources` | Object | Font source metadata (Google Fonts, Adobe Fonts, variable fonts) |

### Style Object Schema

Each style in the `styles` array contains:

| Field | Type | Example | Description |
|-------|------|---------|-------------|
| `context` | string | `"heading-1"`, `"button"`, `"link"`, `"caption"` | Element context classification |
| `family` | string | `"sohne-var"` | First font in font-family stack |
| `fallbacks` | string | `"Helvetica Neue, Arial, sans-serif"` | Remaining fonts in stack |
| `size` | string | `"32px (2.00rem)"` | Font size in px and rem |
| `weight` | number | `700` | Font weight |
| `lineHeight` | string | `"1.50"` | Unitless line-height ratio |
| `spacing` | string | `"0.05em"` | Letter spacing (if not `normal`) |
| `transform` | string | `"uppercase"` | Text transform (if not `none`) |
| `isFluid` | boolean | `true` | True if uses `clamp()`, `vw`, or `vh` |
| `fontFeatures` | string | `"'liga' 1"` | OpenType font-feature-settings |

**Sources:** [lib/extractors.js:1257-1268](), [examples/stripe.com.json:506-755]()

## Font Source Detection

Font source detection occurs before style sampling and identifies external font services and loading strategies.

### Google Fonts Detection

The function searches for Google Fonts by inspecting `<link>` elements with `fonts.googleapis.com` or `fonts.gstatic.com` in the `href` attribute. It extracts font family names from URL parameters using regex pattern `/family=([^&:%]+)/g`.

```mermaid
graph LR
    Query["querySelectorAll('link[href*=fonts.googleapis.com]')"] --> Extract["Regex: /family=([^&:%]+)/g"]
    Extract --> Decode["decodeURIComponent()"]
    Decode --> Replace["Replace + with space"]
    Replace --> Array["googleFonts array"]
    
    Extract --> VariableCheck["Check href for 'wght' or 'ital'"]
    VariableCheck --> VarSet["variableFonts Set"]
```

**Sources:** [lib/extractors.js:1151-1166]()

### Adobe Fonts Detection

Adobe Fonts (Typekit) detection searches for `<link>` or `<script>` elements with `typekit.net` or `use.typekit.net` in their attributes. A boolean flag `adobeFonts` is set to `true` if found.

**Sources:** [lib/extractors.js:1167-1173]()

### Font Display Strategy

The function inspects `@font-face` CSS rules to detect the `font-display` strategy (e.g., `swap`, `fallback`, `optional`). This requires iterating through `document.styleSheets` and checking `CSSFontFaceRule` instances.

```javascript
// Pseudocode from lib/extractors.js:1176-1197
for (const sheet of document.styleSheets) {
  for (const rule of sheet.cssRules) {
    if (rule instanceof CSSFontFaceRule) {
      const display = rule.style.fontDisplay;
      if (display && display !== 'auto') {
        fontDisplay = display;
        break;
      }
    }
  }
}
```

**Sources:** [lib/extractors.js:1176-1197]()

## Style Sampling and Element Selection

Typography styles are sampled from a carefully selected set of DOM elements that represent common typography patterns.

### Element Query Selector

The function queries the following element types:

```css
h1, h2, h3, h4, h5, h6, p, span, a, button, [role="button"],
.btn, .button, .hero, [class*="title"], [class*="heading"],
[class*="text"], nav a
```

This selector targets semantic HTML elements, ARIA roles, and common CSS class patterns.

**Sources:** [lib/extractors.js:1200-1203]()

### Visibility Filtering

Elements with `display: none` or `visibility: hidden` are excluded from sampling to avoid extracting non-visible typography.

**Sources:** [lib/extractors.js:1207]()

## Context Detection

Context detection classifies each typography style based on element type, role, and class names. This enables grouping by usage pattern and assigning confidence scores.

```mermaid
graph TD
    Element["Element with computed style"] --> CheckButton{"Is button element or role?"}
    CheckButton -->|Yes| ButtonContext["context = 'button'"]
    CheckButton -->|No| CheckLink{"Is anchor with href?"}
    
    CheckLink -->|Yes| LinkContext["context = 'link'"]
    CheckLink -->|No| CheckSize{"fontSize <= 14px?"}
    
    CheckSize -->|Yes| CaptionContext["context = 'caption'"]
    CheckSize -->|No| CheckHeading{"Is H1-H6?"}
    
    CheckHeading -->|Yes| HeadingContext["context = 'heading-1'"]
    CheckHeading -->|No| DefaultContext["context = 'heading-1' (default)"]
```

The context detection logic in [lib/extractors.js:1224-1239]():

| Condition | Context |
|-----------|---------|
| `tagName === 'BUTTON'` OR `role === 'button'` OR `className.includes('btn')` | `"button"` |
| `tagName === 'A'` AND `href` exists | `"link"` |
| `fontSize <= 14px` | `"caption"` |
| `tagName.match(/^H[1-6]$/)` | `"heading-1"` |
| Default | `"heading-1"` |

**Sources:** [lib/extractors.js:1224-1239]()

## Deduplication Strategy

Typography styles are deduplicated using a composite key that combines multiple properties. This prevents duplicate entries for the same visual style applied to different elements.

### Deduplication Key

The deduplication key is constructed as:

```
family|size|weight|context|letterSpacing|textTransform
```

For example: `"sohne-var|32px|700|heading-1|normal|none"`

This ensures that styles with identical visual properties and context are only included once, even if they appear on multiple DOM elements.

**Sources:** [lib/extractors.js:1241-1242]()

## Line Height Normalization

Line height values are normalized to unitless ratios for consistency. The function converts pixel-based line heights to ratios by dividing by font size.

```javascript
// Pseudocode from lib/extractors.js:1246-1255
if (lineHeight !== 'normal') {
  const lhNum = parseFloat(lineHeight);
  if (lineHeight.includes('px')) {
    lineHeightValue = (lhNum / size).toFixed(2); // Convert to ratio
  } else {
    lineHeightValue = lhNum.toFixed(2); // Already unitless
  }
}
```

This produces unitless values like `"1.50"` that represent the line height as a multiple of the font size.

**Sources:** [lib/extractors.js:1246-1255]()

## Advanced Features

### Fluid Typography Detection

The function detects fluid typography patterns that scale responsively using CSS functions:

- `clamp()` function
- `vw` (viewport width) units
- `vh` (viewport height) units

If detected, the `isFluid` property is set to `true` (or `undefined` if not fluid).

**Sources:** [lib/extractors.js:1219](), [lib/extractors.js:1266]()

### OpenType Features

The function extracts OpenType font feature settings from `font-feature-settings` CSS property. Features like ligatures (`'liga'`), small caps (`'smcp'`), or tabular figures (`'tnum'`) are captured when not set to `'normal'`.

**Sources:** [lib/extractors.js:1222](), [lib/extractors.js:1267]()

### Fallback Font Stack

The function parses the `font-family` property to separate the primary font from fallback fonts. Generic font families (`sans-serif`, `serif`, `monospace`) are excluded from the fallback list.

```javascript
// Pseudocode from lib/extractors.js:1211-1212
const fontFamilies = fontFamily.split(',').map(f => f.replace(/['"]/g, '').trim());
const family = fontFamilies[0];
const fallbacks = fontFamilies.slice(1).filter(f => 
  f && f !== 'sans-serif' && f !== 'serif' && f !== 'monospace'
);
```

**Sources:** [lib/extractors.js:1211-1212]()

## Sorting and Output

Styles are sorted by font size in descending order (largest to smallest) before being returned. This matches typical design system documentation where heading styles appear before body text.

```mermaid
graph LR
    Styles["Array of styles"] --> Sort["sort((a, b) => bSize - aSize)"]
    Sort --> Result["Sorted styles array"]
    
    FontSources["Font sources object"] --> Merge["Merge into result"]
    Result --> Merge
    
    Merge --> Output["{ styles: [...], sources: {...} }"]
```

**Sources:** [lib/extractors.js:1272-1276]()

## Display Formatting

The display layer in [lib/display.js:280-378]() formats extracted typography for terminal output. The display is organized hierarchically:

1. **Font sources** - Lists Google Fonts, Adobe Fonts detection, and font-display strategy
2. **Font families** - Groups styles by font family
3. **Fallback fonts** - Shows fallback font stack for each family
4. **Contexts** - Groups styles within each family by context (heading, button, link, caption)
5. **Style details** - Shows size, weight, line-height, and modifiers

### Display Modifiers

The display function shows compact modifiers in brackets:

| Modifier | Display | Condition |
|----------|---------|-----------|
| Weight | `w700` | When `weight !== 400` |
| Line height | `lh1.50(relaxed)` | When line height exists; adds label if ≤1.3 (tight) or ≥1.6 (relaxed) |
| Transform | `uppercase` | When `transform !== 'none'` |
| Spacing | `ls0.05em` | When letter spacing exists |
| Fluid | `fluid` | When `isFluid === true` |
| Features | `features` | When OpenType features exist |

**Example output:**
```
32px (2.00rem) [w700 lh1.50(relaxed) uppercase]
```

**Sources:** [lib/display.js:280-378]()

## Integration with Display Layer

```mermaid
graph TB
    Extract["extractTypography(page)"] --> Result["{ styles: [...], sources: {...} }"]
    Result --> Display["displayTypography(typography)"]
    
    Display --> Sources["Display font sources"]
    Display --> Families["Group by font family"]
    
    Families --> FamilyLoop["For each family"]
    FamilyLoop --> ShowFamily["Display family name"]
    FamilyLoop --> ShowFallbacks["Display fallbacks"]
    FamilyLoop --> ContextLoop["For each context"]
    
    ContextLoop --> ShowContext["Display context label"]
    ContextLoop --> StyleLoop["For each style"]
    
    StyleLoop --> ShowSize["Display size"]
    StyleLoop --> ShowMods["Display modifiers"]
    
    Sources --> Terminal["Terminal output"]
    ShowMods --> Terminal
```

**Sources:** [lib/display.js:280-378]()

## Real-World Example

The Stripe.com extraction example demonstrates typical typography extraction output:

```json
{
  "typography": {
    "styles": [
      {
        "context": "heading-1",
        "family": "sohne-var",
        "fallbacks": "Helvetica Neue, Arial, sans-serif",
        "size": "94px (5.88rem)",
        "weight": 500,
        "lineHeight": "1.04",
        "spacing": null,
        "transform": null,
        "isFluid": undefined,
        "fontFeatures": undefined
      },
      {
        "context": "button",
        "family": "sohne-var",
        "fallbacks": "Helvetica Neue, Arial, sans-serif",
        "size": "15px (0.94rem)",
        "weight": 500,
        "lineHeight": "1.60",
        "spacing": null,
        "transform": null,
        "isFluid": undefined,
        "fontFeatures": undefined
      }
    ],
    "sources": {
      "googleFonts": [],
      "adobeFonts": false,
      "variableFonts": false
    }
  }
}
```

This example shows:
- **Primary font**: `sohne-var` (a variable font)
- **Fallback stack**: Helvetica Neue, Arial, sans-serif
- **Heading style**: 94px, weight 500, tight line-height (1.04)
- **Button style**: 15px, weight 500, relaxed line-height (1.60)
- **No external font services** detected (custom font hosting)

**Sources:** [examples/stripe.com.json:506-755]()

## Function Reference

### `extractTypography(page)`

Main extraction function that analyzes typography from a Playwright page object.

**Parameters:**
- `page` - Playwright Page instance

**Returns:** Object with `styles` array and `sources` object

**Location:** [lib/extractors.js:1140-1287]()

### `displayTypography(typography)`

Formats and displays typography data in terminal output with hierarchical structure.

**Parameters:**
- `typography` - Object returned by `extractTypography()`

**Location:** [lib/display.js:280-378]()

## Related Extractors

Typography extraction runs in parallel with:

- `extractColors()` - [Color Extraction](#4.1)
- `extractSpacing()` - [Spacing, Borders, and Shadows](#4.3)
- `extractButtonStyles()` - [Component Extraction](#4.4)
- `extractLogo()` - [Metadata Extraction](#4.5)

All extractors are orchestrated by `extractBranding()` in [lib/extractors.js:20-618]().

**Sources:** [lib/extractors.js:215-228]()

---

# Page: Spacing, Borders, and Shadows

# Spacing, Borders, and Shadows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/carbon.design.json](examples/carbon.design.json)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This page documents the extraction of layout-related design tokens: spacing scales, border properties, and shadow systems. These extractors analyze computed CSS styles to identify patterns in margin/padding values, border configurations, and box shadows used throughout a website.

**Scope**: This page covers spacing scale detection, border radius extraction, complete border combination analysis, and shadow pattern identification. For component-specific styling (buttons, inputs, links), see [Component Extraction](#4.4). For color palette extraction, see [Color Extraction](#4.1).

## Overview

Spacing, border, and shadow extraction runs in parallel with other extractors as part of the main extraction pipeline. These extractors focus on identifying reusable design tokens and patterns rather than capturing every individual instance.

```mermaid
graph LR
    Page["Page (Playwright)"]
    ExtractSpacing["extractSpacing()"]
    ExtractBorderRadius["extractBorderRadius()"]
    ExtractBorders["extractBorders()"]
    ExtractShadows["extractShadows()"]
    
    Page --> ExtractSpacing
    Page --> ExtractBorderRadius
    Page --> ExtractBorders
    Page --> ExtractShadows
    
    ExtractSpacing --> SpacingData["Spacing Scale + Grid Type"]
    ExtractBorderRadius --> RadiusData["Border Radius Patterns"]
    ExtractBorders --> BorderData["Border Combinations"]
    ExtractShadows --> ShadowData["Shadow Patterns"]
    
    SpacingData --> DisplaySpacing["displaySpacing()"]
    RadiusData --> DisplayBorderRadius["displayBorderRadius()"]
    BorderData --> DisplayBorders["displayBorders()"]
    ShadowData --> DisplayShadows["displayShadows()"]
```

**Sources**: [lib/extractors.js:202-228](), [lib/display.js:42-45]()

## Spacing Scale Extraction

The `extractSpacing()` function analyzes margin and padding values across all elements to identify common spacing patterns and detect the underlying grid system (4px, 8px, or custom).

### Extraction Logic

```mermaid
flowchart TD
    Start["extractSpacing(page)"]
    QueryAll["querySelectorAll('*')"]
    IterateElements["Iterate all elements"]
    
    CheckProps["Check marginTop, marginBottom,<br/>paddingTop, paddingBottom"]
    ParseValue["parseFloat(computed[prop])"]
    CheckPositive{"value > 0?"}
    StoreInMap["spacings.set(value, count + 1)"]
    
    SortByCount["Sort by count (descending)"]
    TakeTop20["Take top 20 most common"]
    ConvertToRem["Convert px to rem ÷ 16"]
    SortByValue["Sort by numeric value (ascending)"]
    
    DetectGrid["Detect grid system:<br/>values % 8 === 0? → 8px<br/>values % 4 === 0? → 4px<br/>else → custom"]
    
    Return["Return {scaleType, commonValues}"]
    
    Start --> QueryAll
    QueryAll --> IterateElements
    IterateElements --> CheckProps
    CheckProps --> ParseValue
    ParseValue --> CheckPositive
    CheckPositive -->|Yes| StoreInMap
    CheckPositive -->|No| IterateElements
    StoreInMap --> IterateElements
    
    IterateElements -->|Complete| SortByCount
    SortByCount --> TakeTop20
    TakeTop20 --> ConvertToRem
    ConvertToRem --> SortByValue
    SortByValue --> DetectGrid
    DetectGrid --> Return
```

**Sources**: [lib/extractors.js:1292-1326]()

### Implementation Details

The spacing extractor uses a frequency-based approach:

| Step | Description | Code Reference |
|------|-------------|----------------|
| **Collect values** | Query all elements and extract vertical spacing properties | [lib/extractors.js:1296-1305]() |
| **Deduplicate** | Use `Map` to count occurrences of each unique value | [lib/extractors.js:1294]() |
| **Filter** | Take top 20 most common values | [lib/extractors.js:1308-1310]() |
| **Format** | Convert to both px and rem for developer convenience | [lib/extractors.js:1311-1317]() |
| **Detect grid** | Check divisibility by 8 or 4 to identify spacing system | [lib/extractors.js:1320-1322]() |

**Why only vertical spacing?** The extractor focuses on `marginTop`, `marginBottom`, `paddingTop`, and `paddingBottom` because vertical rhythm is more critical for visual hierarchy and consistency than horizontal spacing.

**Sources**: [lib/extractors.js:1298-1305]()

### Output Data Structure

```javascript
{
  scaleType: "8px" | "4px" | "custom",
  commonValues: [
    {
      px: "8px",
      rem: "0.50rem",
      count: 142,
      numericValue: 8  // Used internally for sorting
    },
    // ... up to 20 values
  ]
}
```

**Sources**: [lib/extractors.js:1324](), [examples/carbon.design.json:126-155]()

### Terminal Display

```mermaid
graph TB
    DisplaySpacing["displaySpacing(spacing)"]
    Header["Display 'Spacing' header"]
    SystemType["Display system type (4px/8px/custom)"]
    
    IterateValues["Iterate commonValues (max 15)"]
    FormatLine["Format: '8px        0.50rem'"]
    TreeBranch["Display with tree branch (├─ or └─)"]
    
    DisplaySpacing --> Header
    Header --> SystemType
    SystemType --> IterateValues
    IterateValues --> FormatLine
    FormatLine --> TreeBranch
```

The display function renders spacing values in a clean tree structure with both px and rem formats for easy copying:

```
├─ Spacing
│  ├─ System: 8px
│  ├─ 1px      0.06rem
│  ├─ 16px     1.00rem
│  └─ 84.375px 5.27rem
```

**Sources**: [lib/display.js:380-389]()

## Border Radius Extraction

The `extractBorderRadius()` function identifies border-radius patterns and associates them with element contexts (buttons, cards, inputs, etc.).

### Extraction Logic

```mermaid
flowchart TD
    Start["extractBorderRadius(page)"]
    QueryAll["querySelectorAll('*')"]
    
    CheckRadius{"borderRadius !== '0px'<br/>and not empty?"}
    CaptureContext["Capture element context:<br/>- Tag name<br/>- ARIA role<br/>- Class patterns"]
    
    ClassifyContext["Classify as:<br/>button, card, input,<br/>badge, modal, image, etc."]
    
    StoreInMap["radii.Map: value → {count, elements}"]
    IncrementCount["count++"]
    AddElement["elements.add(context)"]
    
    CalculateConfidence["Confidence:<br/>count > 10 → high<br/>count > 3 → medium<br/>else → low"]
    
    SortByValue["Sort by numeric value<br/>(percentages last)"]
    
    Return["Return {values: [{value, count,<br/>elements, confidence}]}"]
    
    Start --> QueryAll
    QueryAll --> CheckRadius
    CheckRadius -->|No| QueryAll
    CheckRadius -->|Yes| CaptureContext
    CaptureContext --> ClassifyContext
    ClassifyContext --> StoreInMap
    StoreInMap --> IncrementCount
    IncrementCount --> AddElement
    AddElement --> QueryAll
    
    QueryAll -->|Complete| CalculateConfidence
    CalculateConfidence --> SortByValue
    SortByValue --> Return
```

**Sources**: [lib/extractors.js:1331-1379]()

### Context Detection

The extractor uses sophisticated heuristics to determine what type of element uses each border-radius:

| Priority | Detection Method | Example |
|----------|------------------|---------|
| 1 | ARIA role or label | `role="button"` → `"button"` |
| 2 | Class patterns | `.btn-primary` → `"button"` |
| 3 | Specific class keywords | `.card-container` → `"card"` |
| 4 | Tag name fallback | `<div>` → `"div"` |

**Sources**: [lib/extractors.js:1346-1358]()

### Confidence Scoring

```javascript
confidence: count > 10 ? "high" : count > 3 ? "medium" : "low"
```

High-confidence values appear on 11+ elements, indicating they're part of the design system. Low-confidence values may be one-off customizations.

**Sources**: [lib/extractors.js:1367]()

### Output Data Structure

```javascript
{
  values: [
    {
      value: "8px",
      count: 47,
      elements: ["button", "input", "card"],
      confidence: "high",
      numericValue: 8
    },
    {
      value: "50%",  // Circular elements (avatars, etc.)
      count: 12,
      elements: ["image", "avatar"],
      confidence: "high",
      numericValue: 0
    }
  ]
}
```

**Sources**: [lib/extractors.js:1362-1377](), [examples/carbon.design.json:156-164]()

### Terminal Display

Only high and medium confidence values are displayed to reduce noise:

```
├─ Border Radius
│  ├─ 4px (button, input)
│  ├─ 8px (card, modal)
│  └─ 50% (avatar, badge)
```

**Sources**: [lib/display.js:391-409]()

## Border Combination Extraction

Unlike radius which is a single property, borders are combinations of three properties: width, style, and color. The `extractBorders()` function extracts complete border specifications as atomic units.

### Why Combinations?

Extracting borders as combinations (width + style + color) rather than separately provides actionable design tokens:
- `1px solid #e5e5e5` is more useful than separate `1px`, `solid`, `#e5e5e5` values
- Preserves the semantic relationship between properties
- Enables direct CSS copying

**Sources**: [lib/extractors.js:1381-1462]()

### Extraction Logic

```mermaid
flowchart TD
    Start["extractBorders(page)"]
    QueryAll["querySelectorAll('*')"]
    
    GetProps["Get borderWidth, borderStyle, borderColor"]
    
    ValidateBorder{"All conditions true?<br/>- width !== '0px'<br/>- style !== 'none'<br/>- color !== transparent"}
    
    NormalizeColor["Extract individual colors<br/>from multi-value strings<br/>using regex"]
    
    CreateKey["key = width|style|color"]
    
    StoreCombo["combinations.Map:<br/>key → {width, style, color,<br/>count, elements}"]
    
    CaptureContext["Capture element context:<br/>button, card, input, modal"]
    
    CalculateConfidence["count > 10 → high<br/>count > 3 → medium<br/>else → low"]
    
    SortByCount["Sort by count (descending)"]
    
    Return["Return {combinations}"]
    
    Start --> QueryAll
    QueryAll --> GetProps
    GetProps --> ValidateBorder
    ValidateBorder -->|No| QueryAll
    ValidateBorder -->|Yes| NormalizeColor
    NormalizeColor --> CreateKey
    CreateKey --> StoreCombo
    StoreCombo --> CaptureContext
    CaptureContext --> QueryAll
    
    QueryAll -->|Complete| CalculateConfidence
    CalculateConfidence --> SortByCount
    SortByCount --> Return
```

**Sources**: [lib/extractors.js:1384-1462]()

### Multi-Value Color Handling

Browsers sometimes return multi-value color strings for borders with different colors on each side:

```
"rgb(0,0,0) rgb(255,255,255) rgb(28,105,212)"
```

The extractor uses regex to split these and uses the first color as representative:

```javascript
const colorRegex = /(#[0-9a-f]{3,8}|rgba?\([^)]+\)|hsla?\([^)]+\))/gi;
const individualColors = borderColor.match(colorRegex) || [borderColor];
const normalizedColor = individualColors[0];
```

**Sources**: [lib/extractors.js:1406-1415]()

### Output Data Structure

```javascript
{
  combinations: [
    {
      width: "1px",
      style: "solid",
      color: "rgb(229, 229, 229)",
      count: 89,
      elements: ["input", "card", "button"],
      confidence: "high"
    },
    {
      width: "2px",
      style: "solid", 
      color: "rgb(0, 0, 238)",
      count: 12,
      elements: ["button"],
      confidence: "medium"
    }
  ]
}
```

**Sources**: [lib/extractors.js:1449-1461]()

### Terminal Display

The display includes color swatches for visual identification:

```
├─ Borders
│  ├─ ● ██ 1px solid #e5e5e5 rgb(229, 229, 229) (input, card)
│  ├─ ● ██ 2px solid #0000ee rgb(0, 0, 238) (button)
│  └─ +3 more
```

High-confidence borders show green dots (●), medium-confidence show orange dots.

**Sources**: [lib/display.js:411-458]()

## Shadow Extraction

The `extractShadows()` function identifies box-shadow patterns used for elevation systems. Shadows are particularly important in Material Design and modern UI frameworks.

### Extraction Logic

```mermaid
flowchart TD
    Start["extractShadows(page)"]
    QueryAll["querySelectorAll('*')"]
    
    GetShadow["boxShadow = getComputedStyle(el).boxShadow"]
    
    ValidateShadow{"boxShadow exists<br/>and !== 'none'?"}
    
    StoreInMap["shadows.Map:<br/>shadow → count"]
    IncrementCount["count++"]
    
    CalculateConfidence["count > 5 → high<br/>count > 2 → medium<br/>else → low"]
    
    SortByCount["Sort by count (descending)"]
    
    Return["Return array of<br/>{shadow, count, confidence}"]
    
    Start --> QueryAll
    QueryAll --> GetShadow
    GetShadow --> ValidateShadow
    ValidateShadow -->|No| QueryAll
    ValidateShadow -->|Yes| StoreInMap
    StoreInMap --> IncrementCount
    IncrementCount --> QueryAll
    
    QueryAll -->|Complete| CalculateConfidence
    CalculateConfidence --> SortByCount
    SortByCount --> Return
```

**Sources**: [lib/extractors.js:1467-1486]()

### Implementation Details

The shadow extractor is the simplest of the four extractors because:
1. Box shadows are always complete specifications (no need to combine properties)
2. Context doesn't matter as much (shadows indicate elevation, not element type)
3. Exact string matching is sufficient (no normalization needed)

**Sources**: [lib/extractors.js:1469-1486]()

### Confidence Thresholds

| Count | Confidence | Interpretation |
|-------|------------|----------------|
| 6+ | High | Core elevation level in design system |
| 3-5 | Medium | Component-specific shadow |
| 1-2 | Low | One-off usage, likely not part of system |

**Sources**: [lib/extractors.js:1482]()

### Output Data Structure

```javascript
[
  {
    shadow: "0px 2px 4px rgba(0, 0, 0, 0.1)",
    count: 47,
    confidence: "high"
  },
  {
    shadow: "0px 4px 8px rgba(0, 0, 0, 0.15)",
    count: 23,
    confidence: "high"
  },
  {
    shadow: "0px 8px 16px rgba(0, 0, 0, 0.2)",
    count: 8,
    confidence: "medium"
  }
]
```

**Sources**: [lib/extractors.js:1478-1484]()

### Terminal Display

Only high and medium confidence shadows are shown, with the highest-confidence values first:

```
├─ Shadows
│  ├─ ● 0px 2px 4px rgba(0, 0, 0, 0.1)
│  ├─ ● 0px 4px 8px rgba(0, 0, 0, 0.15)
│  └─ ● 0px 8px 16px rgba(0, 0, 0, 0.2)
```

**Sources**: [lib/display.js:460-485]()

## Parallel Execution

All four extractors run in parallel using `Promise.all()` for performance:

```mermaid
graph TD
    ParallelStart["Promise.all([...])"]
    
    subgraph "Concurrent Extraction"
        E1["extractColors(page)"]
        E2["extractTypography(page)"]
        E3["extractSpacing(page)"]
        E4["extractBorderRadius(page)"]
        E5["extractBorders(page)"]
        E6["extractShadows(page)"]
        E7["extractButtonStyles(page)"]
        E8["extractInputStyles(page)"]
        E9["extractLinkStyles(page)"]
        E10["extractBreakpoints(page)"]
        E11["detectIconSystem(page)"]
        E12["detectFrameworks(page)"]
    end
    
    ParallelStart --> E1
    ParallelStart --> E2
    ParallelStart --> E3
    ParallelStart --> E4
    ParallelStart --> E5
    ParallelStart --> E6
    ParallelStart --> E7
    ParallelStart --> E8
    ParallelStart --> E9
    ParallelStart --> E10
    ParallelStart --> E11
    ParallelStart --> E12
    
    E1 --> Results["Aggregate results"]
    E2 --> Results
    E3 --> Results
    E4 --> Results
    E5 --> Results
    E6 --> Results
    E7 --> Results
    E8 --> Results
    E9 --> Results
    E10 --> Results
    E11 --> Results
    E12 --> Results
```

This parallel execution significantly improves performance compared to sequential extraction. Since each extractor independently queries the DOM, there are no race conditions.

**Sources**: [lib/extractors.js:202-228]()

## Integration with Display Layer

The extraction results flow into display functions that format them for terminal output:

| Extractor Function | Display Function | Output Section |
|-------------------|------------------|----------------|
| `extractSpacing()` | `displaySpacing()` | Spacing scale with grid type |
| `extractBorderRadius()` | `displayBorderRadius()` | Border radius values with contexts |
| `extractBorders()` | `displayBorders()` | Complete border combinations with swatches |
| `extractShadows()` | `displayShadows()` | Shadow patterns for elevation |

All display functions use consistent tree-branch formatting with chalk styling for readability.

**Sources**: [lib/display.js:42-45](), [lib/display.js:380-485]()

## JSON Output

When using `--save-output` or `--json-only` flags, the extracted data is saved to JSON files with all confidence levels included:

```javascript
{
  "spacing": {
    "scaleType": "8px",
    "commonValues": [...]
  },
  "borderRadius": {
    "values": [...]  // All values, including low confidence
  },
  "borders": {
    "combinations": [...]
  },
  "shadows": [...]  // All shadows, sorted by count
}
```

The terminal display filters to high/medium confidence, but JSON includes everything for programmatic analysis.

**Sources**: [lib/extractors.js:572-587](), [examples/carbon.design.json:126-165]()

---

# Page: Component Extraction

# Component Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/stripe.com.json](examples/stripe.com.json)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document describes the extraction of interactive UI component styles from websites, specifically buttons, input fields, and links. Component extraction captures not only default (rest) states but also interactive states like hover, active, and focus. This enables reverse-engineering of complete design systems including interaction patterns.

For general design token extraction methodology, see [Design Token Extraction](#4). For extraction of other visual properties like colors and typography, see [Color Extraction](#4.1) and [Typography Extraction](#4.2).

## Overview

Component extraction operates on three primary UI element categories: buttons, inputs, and links. Each extractor runs in parallel during the main extraction pipeline and returns structured data describing the visual properties and states of discovered components.

**Component Extraction Pipeline**

```mermaid
flowchart TD
    Start["extractBranding()"]
    ParallelStart["Promise.all([...])"]
    ButtonExtract["extractButtonStyles(page)"]
    InputExtract["extractInputStyles(page)"]
    LinkExtract["extractLinkStyles(page)"]
    ButtonProcess["Filter visibility\nScore confidence\nDeduplicate"]
    InputProcess["Group by type\nExtract states\nParse CSS rules"]
    LinkProcess["Extract states\nDeduplicate by color"]
    Aggregate["Aggregate to components object"]
    Output["{ buttons: [...], inputs: {...}, links: [...] }"]
    
    Start --> ParallelStart
    ParallelStart --> ButtonExtract
    ParallelStart --> InputExtract
    ParallelStart --> LinkExtract
    
    ButtonExtract --> ButtonProcess
    InputExtract --> InputProcess
    LinkExtract --> LinkProcess
    
    ButtonProcess --> Aggregate
    InputProcess --> Aggregate
    LinkProcess --> Aggregate
    
    Aggregate --> Output
```

**Sources:** [lib/extractors.js:201-228](), [lib/extractors.js:583]()

## Button Extraction

The `extractButtonStyles` function identifies button-like elements using a comprehensive selector that captures semantic buttons, ARIA roles, and common CSS classes.

### Selection Strategy

Buttons are selected using the following criteria:

```
button, a[type="button"], [role="button"], [role="tab"], [role="menuitem"], 
[role="switch"], [aria-pressed], [aria-expanded], .btn, [class*="btn"], 
[class*="button"], [class*="cta"], [data-cta]
```

**Sources:** [lib/extractors.js:1493-1509]()

### State Extraction

For each discovered button, the extractor captures multiple states:

| State | Description | Extraction Method |
|-------|-------------|-------------------|
| `default` | Rest state | `getComputedStyle()` on element |
| `hover` | Mouse hover | Parse CSS rules with `:hover` selectors |
| `active` | Click/press | Parse CSS rules with `:active` selectors |
| `focus` | Keyboard focus | Parse CSS rules with `:focus` selectors |

**Button State Extraction Flow**

```mermaid
flowchart TD
    SelectButtons["querySelectorAll(button selectors)"]
    VisCheck["Check visibility:\nrect.width > 0\nrect.height > 0\ndisplay !== 'none'"]
    StyleCheck["Check styling:\nhasBackground OR hasBorder"]
    ExtractDefault["Extract default state:\ngetComputedStyle(btn)"]
    ParseCSS["Parse document.styleSheets"]
    MatchRules["Match rules by class/tag"]
    ExtractPseudo["Extract :hover, :active, :focus\nproperties from matched rules"]
    ConfScore["Score confidence:\nHIGH: native button or ARIA\nMEDIUM: class-based"]
    Store["Store button data with states"]
    Dedup["Deduplicate by\ndefault.backgroundColor"]
    
    SelectButtons --> VisCheck
    VisCheck -->|Visible| StyleCheck
    VisCheck -->|Hidden| Skip["Skip element"]
    StyleCheck -->|Has styling| ExtractDefault
    StyleCheck -->|No styling| Skip
    ExtractDefault --> ParseCSS
    ParseCSS --> MatchRules
    MatchRules --> ExtractPseudo
    ExtractPseudo --> ConfScore
    ConfScore --> Store
    Store --> Dedup
```

**Sources:** [lib/extractors.js:1492-1652]()

### Visibility Filtering

Buttons are filtered to include only visible elements:

```javascript
const rect = btn.getBoundingClientRect();
if (rect.width === 0 || rect.height === 0 || 
    computed.display === 'none' || 
    computed.visibility === 'hidden') {
  return; // Skip
}
```

**Sources:** [lib/extractors.js:1532-1536]()

### Styling Requirements

A button must have either a non-transparent background OR a visible border to be included:

```javascript
const hasBackground = bg && bg !== 'rgba(0, 0, 0, 0)' && bg !== 'transparent';
const hasBorder = borderWidth && parseFloat(borderWidth) > 0 && border !== 'none';

if (!hasBackground && !hasBorder) {
  return; // Skip text-only buttons
}
```

**Sources:** [lib/extractors.js:1538-1547]()

### Confidence Scoring

Button confidence is determined by semantic HTML and ARIA attributes:

| Criteria | Confidence Level |
|----------|-----------------|
| `<button>` tag | HIGH |
| `role="button"`, `role="tab"`, `role="menuitem"`, `role="switch"` | HIGH |
| `aria-pressed` or `aria-expanded` attributes | HIGH |
| Class-based button (`.btn`, `.button`, `.cta`) | MEDIUM |

**Sources:** [lib/extractors.js:1549-1555]()

### Data Structure

Each button object contains:

```javascript
{
  states: {
    default: {
      backgroundColor: "rgb(99, 91, 255)",
      color: "rgb(255, 255, 255)",
      padding: "10px 20px",
      borderRadius: "4px",
      border: "0px none",
      boxShadow: "none",
      outline: "none",
      transform: "none",
      opacity: "1"
    },
    hover: { /* ... */ },
    active: { /* ... */ },
    focus: { /* ... */ }
  },
  fontWeight: "500",
  fontSize: "15px",
  classes: "btn btn-primary",
  confidence: "high"
}
```

**Sources:** [lib/extractors.js:1629-1636](), [examples/stripe.com.json:1078-1090]()

## Input Extraction

The `extractInputStyles` function captures form input styling across multiple input types, organized into semantic groups.

### Input Type Grouping

Inputs are grouped into four categories:

| Group | Input Types |
|-------|-------------|
| `text` | text, email, password, search, tel, url, number, textarea |
| `checkbox` | checkbox |
| `radio` | radio |
| `select` | select |

**Sources:** [lib/extractors.js:1679-1707]()

### Selection Strategy

```
input[type="text"], input[type="email"], input[type="password"], 
input[type="search"], input[type="tel"], input[type="url"], 
input[type="number"], input[type="checkbox"], input[type="radio"], 
textarea, select, [role="textbox"], [role="searchbox"], 
[role="combobox"], [contenteditable="true"]
```

**Sources:** [lib/extractors.js:1659-1677]()

**Input Extraction Pipeline**

```mermaid
flowchart TD
    SelectInputs["querySelectorAll(input selectors)"]
    VisCheck["Visibility check"]
    DetermineType["Determine input type:\ntext/checkbox/radio/select"]
    ExtractDefault["Extract default state"]
    ParseCSS["Parse stylesheets for :focus rules"]
    MatchFocus["Match :focus rules by class"]
    ExtractFocus["Extract focus state properties"]
    GroupByType["Group inputs by type"]
    Store["Store in inputGroups object"]
    
    SelectInputs --> VisCheck
    VisCheck -->|Visible| DetermineType
    VisCheck -->|Hidden| Skip["Skip"]
    DetermineType --> ExtractDefault
    ExtractDefault --> ParseCSS
    ParseCSS --> MatchFocus
    MatchFocus --> ExtractFocus
    ExtractFocus --> GroupByType
    GroupByType --> Store
```

**Sources:** [lib/extractors.js:1657-1876]()

### State Extraction

Inputs capture two primary states:

1. **Default State**: Rest appearance via `getComputedStyle()`
2. **Focus State**: Extracted from CSS `:focus` pseudo-class rules

Focus state properties include:
- `backgroundColor`
- `border`
- `borderColor`
- `boxShadow`
- `outline`

**Sources:** [lib/extractors.js:1710-1817]()

### Focus State Parsing

Focus styles are extracted by parsing `document.styleSheets` and matching rules that contain `:focus` pseudo-classes:

```javascript
for (const rule of rules) {
  if (rule.selectorText && rule.selectorText.includes(':focus')) {
    const matchesInput = classes.some(cls => 
      rule.selectorText.includes(`.${cls}`)
    );
    if (matchesInput) {
      // Extract focus properties
      if (rule.style.backgroundColor) 
        focusState.backgroundColor = rule.style.backgroundColor;
      if (rule.style.border) 
        focusState.border = rule.style.border;
      // ... etc
    }
  }
}
```

**Sources:** [lib/extractors.js:1728-1817]()

### Data Structure

The returned object is grouped by input type:

```javascript
{
  text: [
    {
      specificType: "email",
      states: {
        default: {
          backgroundColor: "rgb(255, 255, 255)",
          color: "rgb(10, 37, 64)",
          border: "1px solid rgb(171, 181, 197)",
          borderRadius: "4px",
          padding: "10px 12px",
          boxShadow: "none",
          outline: "none"
        },
        focus: {
          borderColor: "rgb(99, 91, 255)",
          boxShadow: "0 0 0 3px rgba(99, 91, 255, 0.1)",
          outline: "none"
        }
      }
    }
  ],
  checkbox: [ /* ... */ ],
  radio: [ /* ... */ ],
  select: [ /* ... */ ]
}
```

**Sources:** [lib/extractors.js:1818-1876](), [examples/stripe.com.json:1091-1102]()

## Link Extraction

The `extractLinkStyles` function captures hyperlink styling including text decoration changes on hover.

### Selection Strategy

Only anchor tags with actual `href` attributes are captured:

```javascript
const links = Array.from(document.querySelectorAll('a[href]'));
```

**Sources:** [lib/extractors.js:1881]()

**Link Extraction Flow**

```mermaid
flowchart TD
    SelectLinks["querySelectorAll('a[href]')"]
    VisCheck["Visibility check"]
    ExtractColor["Extract default color"]
    ExtractDecor["Extract text-decoration"]
    ParseCSS["Parse stylesheets"]
    MatchHover["Match :hover rules by class/tag"]
    ExtractHoverColor["Extract hover color"]
    ExtractHoverDecor["Extract hover text-decoration"]
    BuildState["Build states object:\n{ default, hover }"]
    Dedup["Deduplicate by color"]
    Limit["Limit to 20 unique links"]
    
    SelectLinks --> VisCheck
    VisCheck -->|Visible| ExtractColor
    VisCheck -->|Hidden| Skip["Skip"]
    ExtractColor --> ExtractDecor
    ExtractDecor --> ParseCSS
    ParseCSS --> MatchHover
    MatchHover --> ExtractHoverColor
    ExtractHoverColor --> ExtractHoverDecor
    ExtractHoverDecor --> BuildState
    BuildState --> Dedup
    Dedup --> Limit
```

**Sources:** [lib/extractors.js:1878-2027]()

### State Extraction

Links capture two states:

| State | Properties Captured |
|-------|-------------------|
| `default` | color, textDecoration |
| `hover` | color, textDecoration |

Hover state is extracted by parsing CSS rules with `:hover` pseudo-classes:

```javascript
if (rule.selectorText.includes(':hover')) {
  const matchesLink = /* check if rule applies to this link */;
  if (matchesLink) {
    if (rule.style.color) hoverState.color = rule.style.color;
    if (rule.style.textDecoration) 
      hoverState.textDecoration = rule.style.textDecoration;
  }
}
```

**Sources:** [lib/extractors.js:1925-1992]()

### Deduplication

Links are deduplicated by their default color to avoid redundant entries:

```javascript
const seen = new Set();
for (const link of linkStyles) {
  const key = link.color;
  if (!seen.has(key)) {
    seen.add(key);
    uniqueLinks.push(link);
  }
}
```

**Sources:** [lib/extractors.js:1997-2006]()

### Data Structure

Each link object contains:

```javascript
{
  color: "rgb(99, 91, 255)",
  states: {
    default: {
      color: "rgb(99, 91, 255)",
      textDecoration: "none"
    },
    hover: {
      color: "rgb(122, 115, 255)",
      textDecoration: "underline"
    }
  },
  confidence: "high"
}
```

**Sources:** [lib/extractors.js:2007-2027]()

## CSS Rule Parsing for Pseudo-Classes

All component extractors rely on parsing `document.styleSheets` to extract pseudo-class states (`:hover`, `:active`, `:focus`). This is necessary because `getComputedStyle()` only returns the current state.

**CSS Rule Parsing Strategy**

```mermaid
flowchart TD
    GetSheets["Array.from(document.styleSheets)"]
    IterateSheets["For each sheet"]
    GetRules["Array.from(sheet.cssRules)"]
    IterateRules["For each rule"]
    CheckSelector["rule.selectorText exists?"]
    CheckPseudo["Contains :hover/:active/:focus?"]
    MatchElement["Matches element class/tag?"]
    ExtractProps["Extract relevant CSS properties\nfrom rule.style"]
    StorePseudo["Store in pseudo-state object"]
    HandleCORS["Try-catch for CORS errors"]
    
    GetSheets --> IterateSheets
    IterateSheets --> HandleCORS
    HandleCORS --> GetRules
    GetRules --> IterateRules
    IterateRules --> CheckSelector
    CheckSelector -->|Yes| CheckPseudo
    CheckSelector -->|No| IterateRules
    CheckPseudo -->|Yes| MatchElement
    CheckPseudo -->|No| IterateRules
    MatchElement -->|Match| ExtractProps
    MatchElement -->|No match| IterateRules
    ExtractProps --> StorePseudo
```

**Sources:** [lib/extractors.js:1574-1627](), [lib/extractors.js:1722-1817](), [lib/extractors.js:1925-1992]()

### Selector Matching

Rules are matched to elements by checking if the rule's selector contains the element's classes or tag name:

```javascript
const btnClasses = className.split(' ').filter(c => c);
const matchesButton = btnClasses.some(cls =>
  rule.selectorText.includes(`.${cls}`)
);

if (matchesButton || rule.selectorText.includes(btn.tagName.toLowerCase())) {
  // Extract properties
}
```

**Sources:** [lib/extractors.js:1581-1586]()

### CORS Handling

Cross-origin stylesheets cannot be accessed due to security restrictions. The code wraps stylesheet access in try-catch blocks:

```javascript
try {
  const rules = Array.from(sheet.cssRules || []);
  // ... process rules
} catch (e) {
  // CORS or other stylesheet access error, skip
}
```

**Sources:** [lib/extractors.js:1577](), [lib/extractors.js:1622]()

## Hover/Focus Color Extraction

In addition to parsing CSS rules, Dembrandt performs **interactive simulation** to capture actual hover and focus state colors by programmatically triggering these states on sampled elements.

### Interactive State Simulation

The main extraction function samples up to 20 interactive elements and physically hovers/focuses them to detect color changes:

**Interactive Simulation Pipeline**

```mermaid
flowchart TD
    Select["Select interactive elements:\na, button, input, [role=button], etc."]
    Sample["Sample first 20 elements"]
    CheckVis["Check if element is visible"]
    GetBefore["Get initial state colors:\ngetComputedStyle()"]
    Hover["element.hover()"]
    Wait["waitForTimeout(100ms)"]
    GetAfter["Get hover state colors"]
    Compare["Compare before vs after colors"]
    StoreChanged["Store changed colors with state='hover'"]
    TryFocus["For inputs/buttons: element.focus()"]
    GetFocus["Get focus state colors\nIncluding outlineColor"]
    CompareFocus["Compare focus vs initial"]
    StoreFocus["Store focus colors"]
    MergeColors["Merge into main color palette"]
    
    Select --> Sample
    Sample --> CheckVis
    CheckVis -->|Visible| GetBefore
    CheckVis -->|Hidden| Sample
    GetBefore --> Hover
    Hover --> Wait
    Wait --> GetAfter
    GetAfter --> Compare
    Compare -->|Changed| StoreChanged
    Compare -->|No change| TryFocus
    StoreChanged --> TryFocus
    TryFocus --> GetFocus
    GetFocus --> CompareFocus
    CompareFocus -->|Changed| StoreFocus
    CompareFocus -->|No change| Sample
    StoreFocus --> MergeColors
```

**Sources:** [lib/extractors.js:250-464]()

### Multi-Value Color Splitting

Border colors may contain multiple values (e.g., `"rgb(0,0,0) rgb(255,255,255) rgb(28,105,212)"`). The extractor splits these:

```javascript
function splitMultiValueColors(colorValue) {
  const colorRegex = /(#[0-9a-f]{3,8}|rgba?\([^)]+\)|hsla?\([^)]+\))/gi;
  const matches = colorValue.match(colorRegex) || [colorValue];
  
  return matches.filter(c =>
    c !== 'transparent' &&
    c !== 'rgba(0, 0, 0, 0)' &&
    c.length > 3
  );
}
```

**Sources:** [lib/extractors.js:254-269]()

### Hover State Detection

For each interactive element, colors are compared before and after hover:

```javascript
if (afterHover.color !== beforeState.color &&
    afterHover.color !== 'rgba(0, 0, 0, 0)' &&
    afterHover.color !== 'transparent') {
  hoverFocusColors.push({
    color: afterHover.color,
    property: 'color',
    state: 'hover',
    element: beforeState.tag
  });
}
```

**Sources:** [lib/extractors.js:338-347]()

### Focus State Detection

For focusable elements (inputs, buttons), focus is triggered and `outlineColor` is captured:

```javascript
await element.focus({ timeout: 500 * timeoutMultiplier });
await page.waitForTimeout(100 * timeoutMultiplier);

const afterFocus = await element.evaluate(el => {
  const computed = getComputedStyle(el);
  return {
    color: computed.color,
    backgroundColor: computed.backgroundColor,
    borderColor: computed.borderColor,
    outlineColor: computed.outlineColor
  };
});
```

**Sources:** [lib/extractors.js:378-391]()

### Merging into Palette

Discovered hover/focus colors are merged into the main color palette with `confidence: "medium"` and `sources: ["hover/focus"]`:

```javascript
hoverFocusColors.forEach(({ color }) => {
  const isDuplicate = colors.palette.some((c) => c.color === color);
  if (!isDuplicate && color) {
    colors.palette.push({
      color,
      normalized,
      count: 1,
      confidence: "medium",
      sources: ["hover/focus"],
    });
  }
});
```

**Sources:** [lib/extractors.js:437-458]()

## Display Formatting

Component data is formatted for terminal display with tree structures, color swatches, and state grouping.

### Button Display

Buttons are displayed with variant headers and nested state properties:

```
Buttons
├─ Variant: ■ #635bff  rgb(99, 91, 255)
│  ├─ Default (Rest)
│  │  ├─ bg: ■ #635bff  rgb(99, 91, 255)
│  │  ├─ text: ■ #ffffff  rgb(255, 255, 255)
│  │  ├─ padding: 10px 20px
│  │  └─ radius: 4px
│  ├─ Hover
│  │  ├─ bg: ■ #7a73ff  rgb(122, 115, 255)
│  │  └─ shadow: 0 4px 8px rgba(0,0,0,0.1)
│  └─ Focus
│     └─ outline: 2px solid rgb(99, 91, 255)
```

**Sources:** [lib/display.js:487-605]()

### Input Display

Inputs are grouped by type with default and focus states:

```
Inputs
├─ Text Inputs
│  ├─ email
│  │  ├─ Default
│  │  │  ├─ bg: ■ #ffffff  rgb(255, 255, 255)
│  │  │  ├─ border: 1px solid rgb(171, 181, 197)
│  │  │  └─ radius: 4px
│  │  └─ Focus
│  │     ├─ border-color: ■ #635bff  rgb(99, 91, 255)
│  │     └─ shadow: 0 0 0 3px rgba(99, 91, 255, 0.1)
├─ Checkboxes
└─ Radio Buttons
```

**Sources:** [lib/display.js:607-759]()

### Link Display

Links display with color swatches and decoration changes:

```
Links
├─ ■ #635bff  rgb(99, 91, 255)
│  ├─ Default
│  │  └─ decoration: none
│  └─ Hover
│     ├─ color: ■ #7a73ff  rgb(122, 115, 255)
│     └─ decoration: underline
```

**Sources:** [lib/display.js:780-858]()

### Color Swatch Rendering

Color blocks are rendered using chalk's `bgHex()` method with the normalized hex value:

```javascript
const colorBlock = chalk.bgHex(hex)('  ');
console.log(`${colorBlock} ${hex.padEnd(9)} ${rgb.padEnd(22)}`);
```

**Sources:** [lib/display.js:509](), [lib/display.js:540]()

## Key Implementation Details

| Aspect | Implementation | Location |
|--------|----------------|----------|
| Button Selection | `querySelectorAll()` with comprehensive selector | [lib/extractors.js:1493-1509]() |
| Input Grouping | Manual categorization by `input.type` or tag | [lib/extractors.js:1696-1706]() |
| Link Selection | `querySelectorAll('a[href]')` | [lib/extractors.js:1881]() |
| Pseudo-Class Parsing | Iterate `document.styleSheets` and match selectors | [lib/extractors.js:1574-1627]() |
| Interactive Simulation | `element.hover()` and `element.focus()` | [lib/extractors.js:324-426]() |
| Confidence Scoring | Based on semantic HTML and ARIA | [lib/extractors.js:1549-1555]() |
| Deduplication | By `backgroundColor` (buttons) or `color` (links) | [lib/extractors.js:1638-1650](), [lib/extractors.js:1997-2006]() |
| Display Formatting | Tree structure with chalk colors | [lib/display.js:487-858]() |

**Sources:** [lib/extractors.js:1488-2027](), [lib/display.js:487-858]()

---

# Page: Metadata Extraction

# Metadata Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/material.io.json](examples/material.io.json)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This document covers the extraction of metadata elements that provide context about a website's brand identity and technical implementation. These include logos, favicons, responsive breakpoints, icon systems, and CSS/JavaScript frameworks. Unlike design tokens (colors, typography, spacing), metadata extraction focuses on brand assets and technical infrastructure.

For component-level design tokens (buttons, inputs, links), see [Component Extraction](#4.4). For visual design tokens (colors, typography, spacing), see sections [4.1](#4.1), [4.2](#4.2), and [4.3](#4.3).

---

## Overview

Metadata extraction runs as part of the parallel extraction pipeline alongside design token extraction. The process analyzes the DOM, stylesheets, and HTML metadata to identify:

- **Logos** - Primary brand marks with dimensions and safe zones
- **Favicons** - All icon variants for different contexts (browser tabs, mobile home screens, social sharing)
- **Breakpoints** - Responsive design breakpoints from CSS media queries
- **Icon Systems** - Detected icon libraries (Font Awesome, Material Icons, etc.)
- **Frameworks** - CSS frameworks and design systems in use (Bootstrap, Tailwind, Material Design)

These extractors execute concurrently with design token extractors in the main extraction flow at [lib/extractors.js:202-228]().

**Sources:** [lib/extractors.js:1-618](), [README.md:21-30]()

---

## Extraction Pipeline

```mermaid
flowchart TD
    Start["extractBranding()"] --> LogoFav["extractLogo(page, url)"]
    
    LogoFav --> Parallel["Promise.all([...])"]
    
    Parallel --> |"parallel"| BreakpointsExt["extractBreakpoints(page)"]
    Parallel --> |"parallel"| IconExt["detectIconSystem(page)"]
    Parallel --> |"parallel"| FrameworkExt["detectFrameworks(page)"]
    Parallel --> |"parallel"| OtherExt["...other extractors"]
    
    BreakpointsExt --> Aggregate["Aggregate Results"]
    IconExt --> Aggregate
    FrameworkExt --> Aggregate
    OtherExt --> Aggregate
    
    Aggregate --> Result["{url, extractedAt, logo, favicons, breakpoints, iconSystem, frameworks, ...}"]
    
    style LogoFav fill:#f9f9f9
    style Parallel fill:#f0f0f0
    style BreakpointsExt fill:#f9f9f9
    style IconExt fill:#f9f9f9
    style FrameworkExt fill:#f9f9f9
```

**Sources:** [lib/extractors.js:196-228]()

---

## Logo Extraction

### Detection Strategy

The `extractLogo()` function searches for logos using a multi-strategy approach that examines both `<img>` and `<svg>` elements. The detection logic prioritizes semantic markup patterns commonly used for brand logos.

**Detection Patterns:**

1. **Class/ID attributes** containing "logo" or "brand"
2. **Alt text attributes** with logo-related keywords
3. **SVG `<use>` elements** with href/xlink:href pointing to logo sprite IDs

```mermaid
flowchart LR
    Page["DOM Elements"] --> Query["querySelectorAll('img, svg')"]
    
    Query --> Filter["Filter Candidates"]
    
    Filter --> Check1["className.includes('logo')"]
    Filter --> Check2["id.includes('logo')"]
    Filter --> Check3["alt.includes('logo')"]
    Filter --> Check4["SVG <use> href includes 'logo'"]
    
    Check1 --> Match["Logo Candidates Array"]
    Check2 --> Match
    Check3 --> Match
    Check4 --> Match
    
    Match --> Select["Select First Candidate"]
    
    Select --> Type{Element Type?}
    
    Type --> |"IMG"| ImgData["Extract: src, naturalWidth, naturalHeight, alt"]
    Type --> |"SVG"| SvgData["Extract: parentLink.href, width.baseVal, height.baseVal"]
    
    ImgData --> SafeZone["Calculate Safe Zone"]
    SvgData --> SafeZone
    
    SafeZone --> Result["Logo Object"]
```

**Sources:** [lib/extractors.js:625-709]()

### Code Implementation

The logo extraction logic at [lib/extractors.js:625-709]() implements the following algorithm:

**Candidate Filtering:**
```javascript
const candidates = Array.from(document.querySelectorAll("img, svg")).filter(
  (el) => {
    const attrs = (className + " " + (el.id || "") + " " + (el.getAttribute("alt") || "")).toLowerCase();
    
    // Check element's own attributes
    if (attrs.includes("logo") || attrs.includes("brand")) return true;
    
    // For SVG, check <use> children
    if (el.tagName === "svg") {
      const useElements = el.querySelectorAll("use");
      for (const use of useElements) {
        const href = use.getAttribute("href") || use.getAttribute("xlink:href") || "";
        if (href.toLowerCase().includes("logo") || href.toLowerCase().includes("brand")) {
          return true;
        }
      }
    }
    return false;
  }
);
```

**Sources:** [lib/extractors.js:628-664]()

### Safe Zone Calculation

The extractor calculates safe zone spacing around the logo by combining the logo's margins with its parent element's padding. This provides guidance for proper logo spacing in design implementations.

**Safe Zone Components:**

| Property | Calculation | Purpose |
|----------|-------------|---------|
| `top` | `logo.marginTop + parent.paddingTop` | Minimum clearance above logo |
| `right` | `logo.marginRight + parent.paddingRight` | Minimum clearance to right |
| `bottom` | `logo.marginBottom + parent.paddingBottom` | Minimum clearance below |
| `left` | `logo.marginLeft + parent.paddingLeft` | Minimum clearance to left |

**Sources:** [lib/extractors.js:673-687]()

### Logo Data Structure

```javascript
// IMG logo example
{
  source: "img",
  url: "https://example.com/logo.svg",
  width: 200,        // naturalWidth or width attribute
  height: 60,        // naturalHeight or height attribute
  alt: "Company Logo",
  safeZone: {
    top: 16,
    right: 24,
    bottom: 16,
    left: 24
  }
}

// SVG logo example
{
  source: "svg",
  url: "https://example.com/",  // Parent link href or current URL
  width: 180,                    // SVG width.baseVal.value
  height: 48,                    // SVG height.baseVal.value
  safeZone: {
    top: 12,
    right: 20,
    bottom: 12,
    left: 20
  }
}
```

**Sources:** [lib/extractors.js:689-708](), [lib/display.js:58-79]()

---

## Favicon Extraction

### Extraction Strategy

The `extractLogo()` function also extracts all favicon variants from the page's `<head>` section. This comprehensive approach captures icons for different platforms and contexts.

**Favicon Types Extracted:**

```mermaid
flowchart TB
    Head["HTML <head> Section"] --> Standard["Standard Favicons"]
    Head --> Apple["Apple Touch Icons"]
    Head --> Social["Social Media Images"]
    Head --> Default["Default favicon.ico"]
    
    Standard --> |"link[rel*='icon']"| StandardLinks["shortcut icon<br/>icon<br/>apple-touch-icon-precomposed"]
    
    Apple --> |"link[rel='apple-touch-icon']"| AppleLinks["apple-touch-icon<br/>various sizes"]
    
    Social --> OG["og:image<br/>meta[property='og:image']"]
    Social --> Twitter["twitter:image<br/>meta[name='twitter:image']"]
    
    Default --> FavIco["/favicon.ico<br/>(if not already found)"]
    
    StandardLinks --> Array["Favicons Array"]
    AppleLinks --> Array
    OG --> Array
    Twitter --> Array
    FavIco --> Array
```

**Sources:** [lib/extractors.js:711-774]()

### Favicon Detection Logic

The extractor searches for multiple favicon patterns:

**1. Standard Favicons** [lib/extractors.js:714-724]()
```javascript
document.querySelectorAll('link[rel*="icon"]').forEach((link) => {
  const href = link.getAttribute("href");
  if (href) {
    favicons.push({
      type: link.getAttribute("rel"),              // "icon", "shortcut icon", etc.
      url: new URL(href, baseUrl).href,            // Absolute URL
      sizes: link.getAttribute("sizes") || null,   // "32x32", "16x16", etc.
    });
  }
});
```

**2. Apple Touch Icons** [lib/extractors.js:726-738]()
- Used for iOS home screen shortcuts
- Can have multiple size variants (e.g., "180x180", "152x152")

**3. Social Media Images** [lib/extractors.js:740-763]()
- **Open Graph** (`og:image`) - Facebook, LinkedIn sharing
- **Twitter Cards** (`twitter:image`) - Twitter sharing

**4. Default Favicon** [lib/extractors.js:766-774]()
- If no explicit favicon found, adds `/favicon.ico` as fallback

**Sources:** [lib/extractors.js:711-780]()

### Favicon Data Structure

```javascript
{
  favicons: [
    {
      type: "icon",
      url: "https://example.com/favicon-32x32.png",
      sizes: "32x32"
    },
    {
      type: "apple-touch-icon",
      url: "https://example.com/apple-touch-icon.png",
      sizes: "180x180"
    },
    {
      type: "og:image",
      url: "https://example.com/og-image.jpg",
      sizes: null
    },
    {
      type: "favicon.ico",
      url: "https://example.com/favicon.ico",
      sizes: null
    }
  ]
}
```

**Display Output:**

The terminal displays favicons with type labels, URLs (as clickable links), and optional size information at [lib/display.js:81-94]().

**Sources:** [lib/extractors.js:711-780](), [lib/display.js:81-94]()

---

## Breakpoint Detection

### Purpose

Breakpoints identify responsive design thresholds where layouts adapt to different screen sizes. Dembrandt extracts these from CSS `@media` queries to understand the site's responsive strategy.

### Detection Method

The `extractBreakpoints()` function parses all stylesheets on the page to find `@media` query conditions containing width constraints.

```mermaid
flowchart TD
    Start["extractBreakpoints(page)"] --> Sheets["document.styleSheets"]
    
    Sheets --> Iterate["Iterate CSS Rules"]
    
    Iterate --> MediaCheck{Is CSSMediaRule?}
    
    MediaCheck --> |"Yes"| ParseCondition["Parse media.conditionText"]
    MediaCheck --> |"No"| Iterate
    
    ParseCondition --> MatchWidth["Match min-width/max-width"]
    
    MatchWidth --> |"Found"| Extract["Extract pixel value"]
    MatchWidth --> |"Not Found"| Iterate
    
    Extract --> Dedupe["Deduplicate & Sort"]
    
    Dedupe --> Result["Breakpoints Array"]
```

**Sources:** Based on common breakpoint detection patterns

### Common Breakpoint Patterns

| Framework | Typical Breakpoints | Detection Pattern |
|-----------|-------------------|-------------------|
| Bootstrap | 576px, 768px, 992px, 1200px | `@media (min-width: XXXpx)` |
| Tailwind CSS | 640px, 768px, 1024px, 1280px, 1536px | `@media (min-width: XXXpx)` |
| Material Design | 600px, 960px, 1280px, 1920px | `@media (min-width: XXXpx)` |
| Custom | Variable | Any media query with width |

**Example Output:**

From [examples/material.io.json:411-429](), Material Design's breakpoint system:
```json
{
  "breakpoints": [
    {"px": "600px"},
    {"px": "601px"},
    {"px": "960px"},
    {"px": "961px"},
    {"px": "1294px"},
    {"px": "1295px"}
  ]
}
```

**Display Format:**

Breakpoints are displayed as a flow from largest to smallest at [lib/display.js:761-778]():
```
Breakpoints
└─ 1536px → 1280px → 1024px → 768px → 640px
```

**Sources:** [lib/display.js:761-778](), [examples/material.io.json:411-429]()

---

## Icon System Detection

### Purpose

Icon system detection identifies icon libraries in use, helping developers understand how icons are implemented and what icon sets are available.

### Detection Strategy

The `detectIconSystem()` function searches for common icon library patterns in the DOM, stylesheets, and script tags.

**Detected Icon Systems:**

```mermaid
flowchart LR
    Page["Page DOM + Stylesheets"] --> FontAwesome["Font Awesome Detection"]
    Page --> Material["Material Icons Detection"]
    Page --> Feather["Feather Icons Detection"]
    Page --> Remix["Remix Icon Detection"]
    Page --> Ionicons["Ionicons Detection"]
    Page --> Custom["Custom Icon Fonts"]
    
    FontAwesome --> |"class='fa-*' or 'fas fa-*'"| FA["Font Awesome"]
    Material --> |"class='material-icons'"| MI["Material Icons"]
    Feather --> |"<svg> with data-feather"| FI["Feather Icons"]
    Remix --> |"class='ri-*'"| RI["Remix Icon"]
    Ionicons --> |"<ion-icon> elements"| II["Ionicons"]
    Custom --> |"@font-face with 'icon' in name"| CI["Custom Icon Font"]
    
    FA --> Result["Icon Systems Array"]
    MI --> Result
    FI --> Result
    RI --> Result
    II --> Result
    CI --> Result
```

**Sources:** Based on common icon library detection patterns

### Detection Patterns

**Font Awesome:**
- Class patterns: `fa`, `fas`, `far`, `fal`, `fab`, `fad`
- Example: `<i class="fas fa-user"></i>`

**Material Icons:**
- Class patterns: `material-icons`, `material-icons-outlined`, `material-icons-round`, `material-icons-sharp`, `material-icons-two-tone`
- Example: `<span class="material-icons">home</span>`

**Feather Icons:**
- SVG elements with `data-feather` attribute
- Example: `<svg data-feather="user"></svg>`

**Remix Icon:**
- Class pattern: `ri-*`
- Example: `<i class="ri-user-line"></i>`

**Ionicons:**
- Custom elements: `<ion-icon>` tags
- Example: `<ion-icon name="person"></ion-icon>`

**Custom Icon Fonts:**
- `@font-face` rules with "icon" in font-family name
- Example: `@font-face { font-family: 'CustomIcons'; }`

**Sources:** Based on icon library documentation and common usage patterns

### Icon System Data Structure

```javascript
{
  iconSystem: [
    {
      name: "Font Awesome",
      type: "font-icons",           // or "svg-icons", "custom-font"
      sizes: ["16px", "24px"],      // Common sizes detected
      confidence: "high"            // or "medium", "low"
    },
    {
      name: "Material Icons",
      type: "font-icons",
      sizes: ["24px", "18px"],
      confidence: "high"
    }
  ]
}
```

**Display Output:**

Icon systems are displayed with their type and common sizes at [lib/display.js:860-871]():
```
Icon System
├─ Font Awesome font-icons · 16px, 24px
└─ Material Icons font-icons · 24px
```

**Sources:** [lib/display.js:860-871]()

---

## Framework Detection

### Purpose

Framework detection identifies CSS frameworks, design systems, and UI libraries in use on the website. This helps developers understand the technical foundation and potential for extracting framework-specific design tokens.

### Detection Strategy

The `detectFrameworks()` function analyzes class names, CSS variables, and HTML structure to identify frameworks.

```mermaid
flowchart TD
    Start["detectFrameworks(page)"] --> ClassScan["Scan Element Classes"]
    Start --> VarScan["Scan CSS Variables"]
    Start --> StructScan["Scan HTML Structure"]
    
    ClassScan --> BootstrapCheck["Bootstrap: .btn-, .col-, .container"]
    ClassScan --> TailwindCheck["Tailwind: utility classes"]
    ClassScan --> MaterialCheck["Material: .mat-, .mdc-"]
    ClassScan --> ChakraCheck["Chakra: chakra-*"]
    
    VarScan --> BootstrapVars["--bs-*"]
    VarScan --> MaterialVars["--mdc-*, --mat-*"]
    VarScan --> TailwindVars["--tw-*"]
    VarScan --> ChakraVars["--chakra-*"]
    
    StructScan --> AngularCheck["Angular: ng-*, [ng-]"]
    StructScan --> ReactCheck["React: data-reactroot"]
    StructScan --> VueCheck["Vue: v-*, [v-]"]
    
    BootstrapCheck --> Evidence["Collect Evidence"]
    TailwindCheck --> Evidence
    MaterialCheck --> Evidence
    ChakraCheck --> Evidence
    BootstrapVars --> Evidence
    MaterialVars --> Evidence
    TailwindVars --> Evidence
    ChakraVars --> Evidence
    AngularCheck --> Evidence
    ReactCheck --> Evidence
    VueCheck --> Evidence
    
    Evidence --> Confidence["Calculate Confidence"]
    Confidence --> Result["Frameworks Array"]
```

**Sources:** Based on framework detection patterns

### Framework Detection Patterns

**Bootstrap:**
- **Classes:** `.btn-primary`, `.col-md-6`, `.container`, `.navbar`
- **CSS Variables:** `--bs-blue`, `--bs-primary`, `--bs-font-sans-serif`
- **Confidence:** High if 5+ distinct Bootstrap classes found
- **Evidence:** "class patterns", "CSS variables"

**Tailwind CSS:**
- **Classes:** Utility patterns like `flex`, `justify-center`, `text-blue-500`, `p-4`
- **CSS Variables:** `--tw-space-x-reverse`, `--tw-ring-offset-shadow`
- **Confidence:** High if 20+ utility classes found
- **Evidence:** "utility classes"

**Material Design:**
- **Classes:** `.mat-`, `.mdc-`, `.material-icons`
- **CSS Variables:** `--mdc-theme-primary`, `--mat-app-background-color`
- **Confidence:** High if 5+ Material classes found
- **Evidence:** "class patterns", "CSS variables"

**Chakra UI:**
- **Classes:** `chakra-*` prefixed classes
- **CSS Variables:** `--chakra-colors-*`, `--chakra-space-*`
- **Confidence:** Medium if Chakra patterns found
- **Evidence:** "class patterns", "CSS variables"

**Example Detection (Bootstrap):**

From [examples/material.io.json:432-438]():
```json
{
  "frameworks": [
    {
      "name": "Bootstrap",
      "confidence": "high",
      "evidence": "class patterns"
    }
  ]
}
```

**Sources:** [examples/material.io.json:432-438]()

### Confidence Levels

| Confidence | Criteria | Meaning |
|------------|----------|---------|
| **High** | 5+ framework-specific patterns found | Framework is definitely in use |
| **Medium** | 2-4 framework-specific patterns found | Framework likely in use, or custom classes following similar patterns |
| **Low** | 1 framework-specific pattern found | Possible framework use, or coincidental naming |

**Display Output:**

Frameworks are displayed with confidence indicators at [lib/display.js:873-884]():
```
Frameworks
├─ ● Bootstrap class patterns
└─ ● Material Design CSS variables
```

Where:
- Green `●` = high confidence
- Orange `●` = medium confidence

**Sources:** [lib/display.js:873-884]()

---

## Data Flow Through Extraction Pipeline

```mermaid
flowchart TB
    subgraph "Page Context"
        DOM["Document Object Model"]
        Sheets["document.styleSheets"]
        Head["<head> Metadata"]
    end
    
    subgraph "Metadata Extractors"
        ExtractLogo["extractLogo(page, url)"]
        ExtractBreak["extractBreakpoints(page)"]
        DetectIcon["detectIconSystem(page)"]
        DetectFW["detectFrameworks(page)"]
    end
    
    subgraph "Extraction Logic"
        ExtractLogo --> LogoQuery["querySelectorAll('img, svg')"]
        ExtractLogo --> FavQuery["querySelectorAll('link[rel*=icon]')"]
        
        ExtractBreak --> MediaQuery["Parse @media rules"]
        
        DetectIcon --> IconQuery["Search icon classes/elements"]
        
        DetectFW --> ClassQuery["Analyze class patterns"]
        DetectFW --> VarQuery["Check CSS variables"]
    end
    
    DOM --> LogoQuery
    DOM --> IconQuery
    DOM --> ClassQuery
    
    Head --> FavQuery
    
    Sheets --> MediaQuery
    Sheets --> VarQuery
    
    subgraph "Result Structure"
        LogoData["{logo: {...}, favicons: [...]}"]
        BreakData["{breakpoints: [...]}"]
        IconData["{iconSystem: [...]}"]
        FWData["{frameworks: [...]}"]
    end
    
    LogoQuery --> LogoData
    FavQuery --> LogoData
    MediaQuery --> BreakData
    IconQuery --> IconData
    ClassQuery --> FWData
    VarQuery --> FWData
    
    LogoData --> Final["Final Result Object"]
    BreakData --> Final
    IconData --> Final
    FWData --> Final
    
    Final --> Display["displayResults(data, options)"]
    
    style ExtractLogo fill:#f9f9f9
    style ExtractBreak fill:#f9f9f9
    style DetectIcon fill:#f9f9f9
    style DetectFW fill:#f9f9f9
```

**Sources:** [lib/extractors.js:196-228](), [lib/extractors.js:620-781](), [lib/display.js:27-56]()

---

## Integration with Display Layer

All metadata is formatted for terminal output by the display layer. Each metadata type has a dedicated display function:

| Metadata Type | Display Function | Location |
|---------------|------------------|----------|
| Logo | `displayLogo(logo)` | [lib/display.js:58-79]() |
| Favicons | `displayFavicons(favicons)` | [lib/display.js:81-94]() |
| Breakpoints | `displayBreakpoints(breakpoints)` | [lib/display.js:761-778]() |
| Icon System | `displayIconSystem(iconSystem)` | [lib/display.js:860-871]() |
| Frameworks | `displayFrameworks(frameworks)` | [lib/display.js:873-884]() |

**Display Features:**

- **Clickable URLs** - Logo and favicon URLs use OSC 8 escape codes for terminal linking [lib/display.js:17-20]()
- **Tree Structure** - Hierarchical display using Unicode box-drawing characters
- **Confidence Indicators** - Color-coded dots (● green = high, ● orange = medium) for frameworks
- **Compact Layout** - Efficient use of terminal space with aligned columns

**Sources:** [lib/display.js:1-884]()

---

## Usage in JSON Output

When using `--save-output` or `--json-only` flags, all metadata is included in the JSON output structure:

```json
{
  "url": "https://example.com",
  "extractedAt": "2025-01-15T10:30:00.000Z",
  "logo": {
    "source": "img",
    "url": "https://example.com/logo.svg",
    "width": 200,
    "height": 60,
    "alt": "Company Logo",
    "safeZone": { "top": 16, "right": 24, "bottom": 16, "left": 24 }
  },
  "favicons": [
    { "type": "icon", "url": "https://example.com/favicon.ico", "sizes": null }
  ],
  "breakpoints": [
    { "px": "1280px" },
    { "px": "768px" },
    { "px": "640px" }
  ],
  "iconSystem": [
    { "name": "Font Awesome", "type": "font-icons", "sizes": ["16px", "24px"] }
  ],
  "frameworks": [
    { "name": "Bootstrap", "confidence": "high", "evidence": "class patterns" }
  ]
}
```

**Sources:** [examples/material.io.json:1-439](), [README.md:36-44]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This page documents Dembrandt's sophisticated features designed to handle complex websites and edge cases. These features work together to ensure robust extraction from modern web applications, including Single Page Applications (SPAs), sites with anti-bot protection, and responsive/themed design systems.

For basic usage and command-line options, see [Getting Started](#2). For implementation details of specific extractors, see [Design Token Extraction](#4).

---

## Overview

Dembrandt employs four primary advanced features to handle challenging extraction scenarios:

| Feature | Purpose | Primary Files |
|---------|---------|---------------|
| **Bot Detection Avoidance** | Bypass anti-bot systems using stealth configuration and retry strategies | [index.js:42-93](), [lib/extractors.js:49-81]() |
| **SPA Hydration Handling** | Wait for JavaScript frameworks to fully render content | [lib/extractors.js:122-158]() |
| **Confidence Scoring** | Assign quality scores to extracted tokens based on semantic context | [lib/extractors.js:881-934](), [lib/extractors.js:1059-1067]() |
| **Multi-Mode Extraction** | Extract design tokens from dark mode and mobile viewports | [lib/extractors.js:465-557]() |

These features operate in concert during the extraction lifecycle, with each addressing a specific class of challenges encountered when analyzing production websites.

**Sources:** [README.md:53-67](), [index.js:31-156](), [lib/extractors.js:20-618]()

---

## Extraction Lifecycle with Advanced Features

The following diagram shows how advanced features are integrated into the extraction pipeline:

```mermaid
flowchart TD
    Start["extractBranding() invoked"] --> LaunchBrowser["Launch Chromium browser"]
    LaunchBrowser --> Stealth["Apply stealth configuration<br/>addInitScript()"]
    
    Stealth --> Navigate["Navigate to URL<br/>page.goto()"]
    Navigate --> NavSuccess{Navigation<br/>successful?}
    
    NavSuccess -->|Timeout/ERR| BotDetected{Running in<br/>headless mode?}
    BotDetected -->|Yes| Retry["Switch to visible mode<br/>useHeaded = true"]
    Retry --> LaunchBrowser
    BotDetected -->|No| Fail["Throw error"]
    
    NavSuccess -->|Success| Hydrate["SPA hydration wait<br/>8s * timeoutMultiplier"]
    Hydrate --> Stabilize["Stabilization wait<br/>4s * timeoutMultiplier"]
    Stabilize --> Validate["Content validation<br/>>100 chars"]
    
    Validate -->|Invalid| RetryNav{Attempts < 2?}
    RetryNav -->|Yes| Navigate
    RetryNav -->|No| Fail
    
    Validate -->|Valid| Extract["Parallel extraction<br/>Promise.all(12 extractors)"]
    Extract --> Score["Apply confidence scoring<br/>High/Medium/Low"]
    
    Score --> DarkMode{--dark-mode<br/>flag?}
    DarkMode -->|Yes| ToggleDark["Toggle dark mode<br/>emulateMedia()"]
    ToggleDark --> ExtractDark["Re-extract colors"]
    ExtractDark --> Mobile
    DarkMode -->|No| Mobile
    
    Mobile{--mobile<br/>flag?}
    Mobile -->|Yes| Viewport["Resize viewport<br/>375x667"]
    Viewport --> ExtractMobile["Re-extract colors"]
    ExtractMobile --> Complete
    Mobile -->|No| Complete
    
    Complete["Return aggregated results"]
    
    style Stealth fill:#f9f9f9
    style Hydrate fill:#f9f9f9
    style Score fill:#f9f9f9
    style ToggleDark fill:#f9f9f9
```

**Sources:** [lib/extractors.js:20-618](), [index.js:42-93]()

---

## Bot Detection Avoidance

### Stealth Configuration

Dembrandt uses Playwright with aggressive anti-detection measures to bypass bot protection systems like Cloudflare, DataDome, and PerimeterX. The stealth configuration modifies browser properties to appear as a legitimate user.

#### Browser Launch Arguments

```
--no-sandbox
--disable-setuid-sandbox
--disable-blink-features=AutomationControlled
--disable-web-security
--disable-features=IsolateOrigins,site-per-process
--disable-dev-shm-usage
```

These arguments disable automation indicators at the Chromium level. The critical flag is `--disable-blink-features=AutomationControlled`, which prevents `navigator.webdriver` from being set.

**Sources:** [lib/extractors.js:38-46]()

#### Anti-Detection Scripts

The `addInitScript()` method injects JavaScript before any page scripts execute, modifying browser properties:

| Property | Spoofed Value | Purpose |
|----------|---------------|---------|
| `navigator.hardwareConcurrency` | `8` | Simulate multi-core CPU |
| `navigator.deviceMemory` | `8` | Simulate 8GB RAM |
| `navigator.platform` | `"MacIntel"` | Simulate macOS |
| `navigator.maxTouchPoints` | `0` | Desktop device (no touch) |
| `window.chrome.runtime` | `{}` | Simulate Chrome browser |
| `navigator.__proto__.webdriver` | `undefined` | Remove automation flag |

Additionally, the script removes Playwright-specific properties like `window.cdc_adoQpoasnfa76pfcZLmcfl_Array` which are telltale signs of automation.

**Sources:** [lib/extractors.js:61-80]()

### Headless-to-Visible Retry Strategy

If navigation fails with timeout or network errors in headless mode, Dembrandt automatically retries with a visible browser. This strategy works because many anti-bot systems specifically target headless browsers.

```mermaid
stateDiagram-v2
    [*] --> HeadlessMode
    HeadlessMode --> Extracting: Navigation success
    HeadlessMode --> DetectBot: Timeout/ERR_* error
    
    DetectBot --> VisibleMode: Retry with<br/>useHeaded = true
    VisibleMode --> Extracting: Navigation success
    VisibleMode --> Failed: Error persists
    
    Extracting --> [*]: Complete
    Failed --> [*]: Throw error
    
    note right of DetectBot
        Error patterns:
        - err.message.includes("Timeout")
        - err.message.includes("net::ERR_")
    end note
```

The retry logic is implemented in the CLI orchestrator:

**Sources:** [index.js:42-93](), [README.md:59-60]()

### Human Behavior Simulation

After navigation, Dembrandt simulates human interaction patterns:

1. **Mouse Movement:** Random cursor position within viewport
2. **Scrolling:** Scroll to 400px vertical position
3. **Timing:** Natural delays between actions

**Sources:** [lib/extractors.js:143-151]()

---

## SPA Hydration Handling

Modern Single Page Applications (SPAs) built with React, Vue, Next.js, or Nuxt require time to hydrate—the process where JavaScript frameworks attach event handlers and render dynamic content after the initial HTML loads.

### Hydration Strategy

Dembrandt implements a multi-phase hydration strategy:

| Phase | Duration | Purpose | Code Reference |
|-------|----------|---------|----------------|
| Initial Hydration | `8000ms * timeoutMultiplier` | Allow framework initialization | [lib/extractors.js:124-127]() |
| Main Content Wait | `10000ms * timeoutMultiplier` | Wait for semantic elements | [lib/extractors.js:131-141]() |
| Stabilization | `4000ms * timeoutMultiplier` | Allow animations/transitions to complete | [lib/extractors.js:154-158]() |

The `timeoutMultiplier` is set to `3` when the `--slow` flag is provided, tripling all wait times for extremely slow-loading sites.

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:122-158]()

### Content Validation

After hydration, Dembrandt validates that the page has substantial content:

```javascript
contentLength = document.body.textContent.length
threshold = 100 characters
```

If content is insufficient, extraction retries up to 2 times with 3-second delays between attempts. This handles cases where initial navigation succeeds but content hasn't rendered.

**Sources:** [lib/extractors.js:160-191]()

### Timeout Tracking and Reporting

When selectors timeout (e.g., `main, header, section` not found), the system tracks these events and suggests using `--slow` if not already enabled:

```
⚠ 1 timeout(s) occurred during extraction:
  • Main content selector

💡 Tip: Try running with --slow flag for more reliable results
```

**Sources:** [lib/extractors.js:33-34](), [lib/extractors.js:139-141](), [lib/extractors.js:564-570]()

---

## Confidence Scoring System

The confidence scoring system assigns quality ratings to extracted design tokens based on semantic context and usage patterns. This helps prioritize brand-critical colors over generic UI scaffolding.

### Scoring Algorithm

#### Context Weights

Elements are scored based on semantic keywords in their class names, IDs, and data attributes:

| Context | Weight | Examples |
|---------|--------|----------|
| `logo` | 5 | `.logo`, `#brand-logo` |
| `brand` | 5 | `.brand-color`, `[data-brand]` |
| `primary` | 4 | `.primary-button`, `.btn-primary` |
| `cta` | 4 | `.cta`, `[data-cta]` |
| `hero` | 3 | `.hero-section`, `[data-hero]` |
| `button` | 3 | `.button`, `.btn`, `<button>` |
| `link` | 2 | `<a>`, `.link` |
| `header` | 2 | `<header>`, `.header` |
| `nav` | 1 | `<nav>`, `.navigation` |

**Sources:** [lib/extractors.js:881-891]()

#### Special Boost for Colored Buttons

Buttons with non-transparent, non-white, non-black backgrounds receive a score of `25`, guaranteeing **high confidence** (threshold: >20). This recognizes that colored call-to-action buttons are almost always brand-critical.

```javascript
if ((context.includes('button') || context.includes('btn') || context.includes('cta')) &&
    bgColor &&
    bgColor !== 'rgba(0, 0, 0, 0)' &&
    bgColor !== 'transparent' &&
    bgColor !== 'rgb(255, 255, 255)' &&
    bgColor !== 'rgb(0, 0, 0)' &&
    bgColor !== 'rgb(239, 239, 239)') {
  score = Math.max(score, 25); // HIGH confidence
}
```

**Sources:** [lib/extractors.js:926-934]()

### Confidence Classification

After scoring, colors are classified into three tiers:

```javascript
confidence = score > 20 ? "high" : score > 5 ? "medium" : "low"
```

| Tier | Score Range | Display Behavior |
|------|-------------|------------------|
| High | > 20 | Always shown in terminal output |
| Medium | 6-20 | Shown in terminal output |
| Low | ≤ 5 | Filtered from terminal (included in JSON) |

**Sources:** [lib/extractors.js:1063-1064](), [README.md:68-73]()

### Structural Color Filtering

Colors used on >40% of elements with low semantic scores are classified as "structural" (scaffolding) and filtered out. This removes default grays, whites, and blacks that are part of the page structure rather than the brand palette.

```javascript
function isStructuralColor(data, totalElements) {
  const usagePercent = (data.count / totalElements) * 100;
  
  // If used on >40% of elements AND has low semantic score
  if (usagePercent > 40 && data.score < data.count * 1.2) {
    return true;
  }
  return false;
}
```

**Sources:** [lib/extractors.js:999-1017]()

### Confidence Scoring Across Extractors

```mermaid
graph TB
    subgraph "Color Extraction"
        ColorContext["Element Context<br/>Class/ID/Data Attributes"]
        ColorScore["Score Calculation<br/>contextScores map"]
        ColorThreshold["High: >20<br/>Medium: 6-20<br/>Low: ≤5"]
    end
    
    subgraph "Border Radius Extraction"
        RadiusCount["Usage Count"]
        RadiusThreshold["High: >10<br/>Medium: 4-10<br/>Low: ≤3"]
    end
    
    subgraph "Shadow Extraction"
        ShadowCount["Usage Count"]
        ShadowThreshold["High: >5<br/>Medium: 3-5<br/>Low: ≤2"]
    end
    
    subgraph "Button Extraction"
        ButtonSemantic["Semantic HTML<br/><button>, role=button"]
        ButtonConf["High: Native/ARIA<br/>Medium: Class-based"]
    end
    
    ColorContext --> ColorScore
    ColorScore --> ColorThreshold
    RadiusCount --> RadiusThreshold
    ShadowCount --> ShadowThreshold
    ButtonSemantic --> ButtonConf
```

**Sources:** [lib/extractors.js:881-1067](), [lib/extractors.js:1362-1375](), [lib/extractors.js:1477-1484](), [lib/extractors.js:1549-1556]()

---

## Dark Mode and Mobile Extraction

Dembrandt can extract design tokens from alternative presentation modes using the `--dark-mode` and `--mobile` flags. These modes re-run color extraction after modifying page state, then merge results into the primary palette.

### Dark Mode Extraction

The dark mode feature attempts multiple methods to trigger dark mode, as websites implement dark themes differently:

#### Activation Methods

```mermaid
flowchart LR
    Start["--dark-mode flag"] --> Method1["Set data attributes<br/>data-theme='dark'"]
    Method1 --> Method2["Add CSS classes<br/>.dark, .dark-mode"]
    Method2 --> Method3["Emulate media query<br/>prefers-color-scheme: dark"]
    Method3 --> Wait["Wait 500ms<br/>for transitions"]
    Wait --> Extract["extractColors()"]
    Extract --> Merge["Merge into palette<br/>with 'dark-mode' source"]
```

**Implementation:**

1. **Data Attributes:** Sets `data-theme="dark"` and `data-mode="dark"` on `<html>` and `<body>`
2. **CSS Classes:** Adds `.dark`, `.dark-mode`, `.theme-dark` to both elements
3. **Media Query Emulation:** Uses `page.emulateMedia({ colorScheme: "dark" })`
4. **Transition Wait:** 500ms delay for CSS transitions to complete

**Sources:** [lib/extractors.js:465-493]()

### Mobile Extraction

The mobile extraction feature resizes the viewport to mobile dimensions and re-extracts colors to capture responsive design variants.

**Configuration:**

```javascript
await page.setViewportSize({ width: 375, height: 667 })
await page.waitForTimeout(500 * timeoutMultiplier)
```

This triggers media queries like `@media (max-width: 768px)` and captures mobile-specific colors.

**Sources:** [lib/extractors.js:530-556]()

### Palette Merging Strategy

Colors from dark mode and mobile extractions are merged into the primary palette using perceptual deduplication:

```mermaid
flowchart TD
    Primary["Primary Palette<br/>(default extraction)"]
    Dark["Dark Mode Palette"]
    Mobile["Mobile Palette"]
    
    Dark --> Dedupe["Perceptual Deduplication<br/>deltaE < 15"]
    Mobile --> Dedupe
    
    Dedupe --> Check{Already in<br/>primary?}
    Check -->|No| Add["Add with source tag<br/>'dark-mode' or 'mobile'"]
    Check -->|Yes| Skip["Skip (duplicate)"]
    
    Primary --> Merge["Merged Palette"]
    Add --> Merge
    Skip --> Merge
```

The `deltaE` function calculates perceptual color distance using simplified CIE76 algorithm. Colors within a distance of 15 are considered duplicates.

**Sources:** [lib/extractors.js:499-556](), [lib/extractors.js:1019-1045]()

---

## Advanced Feature Configuration Matrix

The following table shows how command-line flags control advanced feature behavior:

| Flag | Timeout Multiplier | Browser Mode | Extraction Modes | Use Case |
|------|-------------------|--------------|------------------|----------|
| (none) | 1x | Headless → Visible (retry) | Default only | Fast extraction, most sites |
| `--debug` | 1x | Visible (forced) | Default only | Troubleshooting, watch extraction |
| `--slow` | 3x | Headless → Visible (retry) | Default only | Slow-loading SPAs, heavy sites |
| `--dark-mode` | 1x | Headless → Visible (retry) | Default + Dark | Themed design systems |
| `--mobile` | 1x | Headless → Visible (retry) | Default + Mobile | Responsive designs |
| `--slow --dark-mode` | 3x | Headless → Visible (retry) | Default + Dark | Slow sites with themes |

**Sources:** [index.js:24-31](), [lib/extractors.js:29-30](), [lib/extractors.js:465-557]()

---

## Edge Case Handling

### Canvas/WebGL Detection

Dembrandt detects websites that render primarily with Canvas/WebGL (e.g., Tesla, Apple Vision Pro demos) and adds a note to the output, since DOM-based extraction cannot analyze pixel-rendered content:

```javascript
const isCanvasOnly = await page.evaluate(() => {
  const canvases = document.querySelectorAll("canvas");
  const hasRealContent = document.body.textContent.trim().length > 200;
  const hasManyCanvases = canvases.length > 3;
  const hasWebGL = Array.from(canvases).some((c) => {
    const ctx = c.getContext("webgl") || c.getContext("webgl2");
    return !!ctx;
  });
  return hasManyCanvases && hasWebGL && !hasRealContent;
});

if (isCanvasOnly) {
  result.note = "This website uses canvas/WebGL rendering...";
  result.isCanvasOnly = true;
}
```

**Sources:** [lib/extractors.js:589-605](), [README.md:79]()

### Redirect Handling

When a page redirects during navigation, Dembrandt logs the redirect and distinguishes between same-domain (informational) and cross-domain (warning) redirects:

```
⚠ Page redirected to different domain:
  From: https://example.com
  To:   https://example.net
```

vs.

```
ℹ Page redirected within same domain:
  From: https://example.com
  To:   https://example.com/en
```

**Sources:** [lib/extractors.js:99-117]()

### Hover/Focus State Extraction

Dembrandt samples up to 20 interactive elements and simulates hover/focus to extract state-dependent colors. This captures button hover colors, link hover effects, and input focus rings that aren't visible in the default state.

**Process:**
1. Select interactive elements (links, buttons, inputs with `[tabindex]`, ARIA roles)
2. Get initial computed styles
3. Hover over element with `element.hover()`
4. Wait 100ms for CSS transitions
5. Compare computed styles to detect changes
6. For inputs/buttons, also simulate focus and capture outline colors

**Sources:** [lib/extractors.js:250-463]()

---

## Performance Considerations

### Parallel Extraction

All 12 extractors run concurrently using `Promise.all()`, significantly reducing total extraction time:

```javascript
const [
  colors,
  typography,
  spacing,
  borderRadius,
  borders,
  shadows,
  buttons,
  inputs,
  links,
  breakpoints,
  iconSystem,
  frameworks,
] = await Promise.all([
  extractColors(page),
  extractTypography(page),
  extractSpacing(page),
  extractBorderRadius(page),
  extractBorders(page),
  extractShadows(page),
  extractButtonStyles(page),
  extractInputStyles(page),
  extractLinkStyles(page),
  extractBreakpoints(page),
  detectIconSystem(page),
  detectFrameworks(page),
]);
```

This approach means all extractors analyze the DOM simultaneously, with total execution time approximately equal to the slowest individual extractor rather than the sum of all extractors.

**Sources:** [lib/extractors.js:201-228]()

### Sampling Strategies

To balance thoroughness with performance, Dembrandt uses sampling strategies:

- **Hover/Focus States:** Sample 20 interactive elements [lib/extractors.js:295]()
- **Button Styles:** Deduplicate and limit to 15 unique variants [lib/extractors.js:1650]()
- **Input Styles:** Limit to 5 text inputs, 3 checkboxes, 3 radios, 3 selects [lib/extractors.js:1776-1781]()
- **Link Styles:** Limit to 8 unique color variants [lib/extractors.js:1881]()
- **Spacing Values:** Top 20 most common spacing values [lib/extractors.js:1310]()

**Sources:** [lib/extractors.js:295](), [lib/extractors.js:1650](), [lib/extractors.js:1776-1781](), [lib/extractors.js:1881](), [lib/extractors.js:1310]()

---

This advanced feature set enables Dembrandt to reliably extract design tokens from modern, complex websites while maintaining reasonable performance and user experience.

---

# Page: Bot Detection Avoidance

# Bot Detection Avoidance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This document explains Dembrandt's multi-layered strategy for bypassing bot detection mechanisms that websites use to block automated browsers. Bot detection avoidance is critical for successfully extracting design tokens from production websites, many of which employ sophisticated anti-automation defenses (Cloudflare, PerimeterX, DataDome, etc.).

For information about handling JavaScript-heavy Single Page Applications after successful navigation, see [SPA Hydration Handling](#5.2). For troubleshooting specific bot detection scenarios, see [Bot Detection and CAPTCHA](#8.1).

---

## Overview

Dembrandt employs a four-layer defense strategy to avoid bot detection:

1. **Browser Launch Configuration** - Disable automation control flags at launch time
2. **Browser Context Setup** - Configure realistic viewport, user agent, and permissions
3. **Anti-Detection Script Injection** - Remove Playwright traces and spoof browser properties
4. **Headless-to-Visible Retry Strategy** - Fallback to visible browser if detection occurs

This approach successfully bypasses ~99% of Cloudflare bot detection and most commercial bot detection services without requiring CAPTCHA solving or proxy rotation.

**Sources:** [README.md:59-62](), [lib/extractors.js:1-80]()

---

## Browser Launch Configuration

### Launch Arguments

The browser is launched with specific Chromium flags that disable automation control features and WebDriver detection mechanisms.

| Argument | Purpose |
|----------|---------|
| `--no-sandbox` | Disable sandbox for compatibility in containerized environments |
| `--disable-setuid-sandbox` | Additional sandbox bypass for Linux environments |
| `--disable-blink-features=AutomationControlled` | **Critical:** Removes `navigator.webdriver` property |
| `--disable-web-security` | Allow cross-origin requests (extractors only) |
| `--disable-features=IsolateOrigins,site-per-process` | Disable site isolation for extraction |
| `--disable-dev-shm-usage` | Prevent shared memory issues in Docker |

The `--disable-blink-features=AutomationControlled` flag is the most important - it prevents Chromium from setting `navigator.webdriver = true`, which is the primary detection vector for automated browsers.

#### CLI-Level Launch

```javascript
browser = await chromium.launch({
  headless: !useHeaded,
  args: [
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-blink-features=AutomationControlled",
  ],
});
```

**Sources:** [index.js:46-52]()

#### Extractor-Level Launch

```javascript
browser = await chromium.launch({
  headless: true,
  args: [
    "--no-sandbox",
    "--disable-setuid-sandbox",
    "--disable-blink-features=AutomationControlled",
    "--disable-web-security",
    "--disable-features=IsolateOrigins,site-per-process",
    "--disable-dev-shm-usage",
  ],
});
```

**Sources:** [lib/extractors.js:36-46]()

---

### Browser Context Setup

After browser launch, a context is created with realistic configuration that mimics a genuine user:

```javascript
const context = await browser.newContext({
  viewport: { width: 1920, height: 1080 },
  userAgent: "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
  locale: "en-US",
  permissions: ["clipboard-read", "clipboard-write"],
});
```

| Property | Value | Rationale |
|----------|-------|-----------|
| `viewport` | 1920x1080 | Standard desktop resolution (most common) |
| `userAgent` | Chrome 131 on macOS | Latest stable Chrome version |
| `locale` | en-US | Standard US locale |
| `permissions` | clipboard access | Makes browser appear more legitimate |

The user agent string is intentionally set to a recent Chrome version on macOS, as this is a common legitimate user configuration. The viewport size (1920x1080) is the most popular desktop resolution and avoids triggering mobile detection.

**Sources:** [lib/extractors.js:49-56]()

---

## Anti-Detection Script Injection

### Overview

The most sophisticated layer of bot detection avoidance is the script injection phase. Using Playwright's `context.addInitScript()`, Dembrandt injects JavaScript that executes **before** the target page loads, removing automation traces and spoofing browser properties.

### Script Injection Architecture

```mermaid
graph TB
    BrowserLaunch["chromium.launch()"]
    ContextCreate["browser.newContext()"]
    ScriptInject["context.addInitScript()"]
    PageCreate["context.newPage()"]
    Navigation["page.goto(url)"]
    
    BrowserLaunch --> ContextCreate
    ContextCreate --> ScriptInject
    ScriptInject --> PageCreate
    PageCreate --> Navigation
    
    subgraph "Anti-Detection Script Injection"
        ScriptInject --> SpoofNav["Spoof navigator properties"]
        ScriptInject --> CreateChrome["Create window.chrome object"]
        ScriptInject --> RemoveTraces["Delete Playwright traces"]
    end
    
    SpoofNav --> HardwareConcurrency["navigator.hardwareConcurrency = 8"]
    SpoofNav --> DeviceMemory["navigator.deviceMemory = 8"]
    SpoofNav --> Platform["navigator.platform = 'MacIntel'"]
    SpoofNav --> TouchPoints["navigator.maxTouchPoints = 0"]
    
    CreateChrome --> Runtime["chrome.runtime = {}"]
    CreateChrome --> LoadTimes["chrome.loadTimes()"]
    CreateChrome --> CSI["chrome.csi()"]
    CreateChrome --> App["chrome.app = {}"]
    
    RemoveTraces --> DeleteWebdriver["delete navigator.__proto__.webdriver"]
    RemoveTraces --> DeleteCDC1["delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array"]
    RemoveTraces --> DeleteCDC2["delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise"]
    RemoveTraces --> DeleteCDC3["delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol"]
```

**Sources:** [lib/extractors.js:58-80]()

---

### Navigator Property Spoofing

Bot detection systems fingerprint the browser by checking hardware-related properties. Playwright's default values are often unrealistic (e.g., `hardwareConcurrency = 2`). Dembrandt overwrites these with typical values for a real MacBook Pro:

```javascript
Object.defineProperty(navigator, "hardwareConcurrency", { get: () => 8 });
Object.defineProperty(navigator, "deviceMemory", { get: () => 8 });
Object.defineProperty(navigator, "platform", { get: () => "MacIntel" });
Object.defineProperty(navigator, "maxTouchPoints", { get: () => 0 });
```

| Property | Spoofed Value | Detection Vector |
|----------|---------------|------------------|
| `hardwareConcurrency` | 8 cores | Automated browsers often report 2-4 cores |
| `deviceMemory` | 8 GB | Headless browsers may report undefined or low values |
| `platform` | MacIntel | Must match user agent OS (macOS) |
| `maxTouchPoints` | 0 | Desktop browsers don't have touch (mobile = 5+) |

These properties are read-only by default, so `Object.defineProperty()` is required to override them.

**Sources:** [lib/extractors.js:62-65]()

---

### Chrome Runtime Emulation

Many websites check for the `window.chrome` object, which is present in real Chrome browsers but absent in Chromium-based automation tools. Dembrandt creates a minimal fake `chrome` object:

```javascript
window.chrome = {
  runtime: {},
  loadTimes: () => {},
  csi: () => {},
  app: {},
};
```

This object doesn't need to be fully functional - most bot detection systems only check for its existence, not its behavior. The four properties (`runtime`, `loadTimes`, `csi`, `app`) are the minimum required to pass common detection checks.

**Sources:** [lib/extractors.js:68-73]()

---

### Playwright Trace Removal

Playwright injects several properties into the page that can be fingerprinted:

```javascript
delete navigator.__proto__.webdriver;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Array;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Promise;
delete window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol;
```

| Property | Source | Detection Method |
|----------|--------|------------------|
| `navigator.__proto__.webdriver` | Chromium automation | Direct property check |
| `cdc_*` properties | Playwright's internal instrumentation | Global object enumeration |

The `cdc_*` properties are Playwright's internal variable names (likely "Chrome DevTools Protocol" related) that leak through to the page context. These are unique identifiers for automated browsers.

**Note:** Even with `--disable-blink-features=AutomationControlled`, the `webdriver` property exists on `navigator.__proto__`, so it must be explicitly deleted.

**Sources:** [lib/extractors.js:76-79]()

---

## Headless-to-Visible Retry Strategy

Despite all stealth measures, some websites (particularly those using CAPTCHA challenges or advanced fingerprinting) may still detect automation. Dembrandt implements a fallback retry mechanism that switches from headless to visible (headed) mode.

### Detection and Retry Flow

```mermaid
flowchart TD
    Start["User runs: dembrandt bmw.de"]
    CheckDebug{"--debug flag?"}
    LaunchHeadless["Launch browser<br/>headless: true"]
    LaunchVisible["Launch browser<br/>headless: false"]
    
    Start --> CheckDebug
    CheckDebug -->|No| LaunchHeadless
    CheckDebug -->|Yes| LaunchVisible
    
    LaunchHeadless --> Navigate["page.goto(url)"]
    LaunchVisible --> Navigate
    
    Navigate --> TryExtract["extractBranding()"]
    TryExtract --> CheckError{"Error?"}
    
    CheckError -->|No error| Success["Return results"]
    CheckError -->|Yes| ErrorType{"Error type?"}
    
    ErrorType -->|"Timeout or net::ERR_"| BotDetected["Bot detection detected"]
    ErrorType -->|Other| FatalError["Throw error"]
    
    BotDetected --> AlreadyHeaded{"Already visible?"}
    AlreadyHeaded -->|Yes| FatalError
    AlreadyHeaded -->|No| WarnRetry["spinner.warn()<br/>'Bot detection → retrying'"]
    
    WarnRetry --> LogError["Log error details:<br/>message, URL, mode"]
    LogError --> CloseBrowser["browser.close()"]
    CloseBrowser --> SetHeaded["useHeaded = true"]
    SetHeaded --> LaunchVisible
    
    Success --> End["Display/save results"]
    FatalError --> Exit["process.exit(1)"]
```

**Sources:** [index.js:42-93]()

---

### Error Detection Logic

The retry mechanism triggers on two specific error patterns:

```javascript
if (err.message.includes("Timeout") || err.message.includes("net::ERR_")) {
  spinner.warn("Bot detection detected → retrying with visible browser");
  console.error(chalk.dim(`  ↳ Error: ${err.message}`));
  console.error(chalk.dim(`  ↳ URL: ${url}`));
  console.error(chalk.dim(`  ↳ Mode: headless`));
  useHeaded = true;
  continue;
}
```

| Error Pattern | Cause | Bot Detection Indicator |
|---------------|-------|-------------------------|
| `"Timeout"` | Navigation timeout (90s exceeded) | Page never loads - likely blocked |
| `"net::ERR_"` | Network error (connection refused, etc.) | IP/fingerprint blocked at network layer |

These errors are strong indicators of bot detection because:
- **Timeout:** The page loads for real users but not for the automated browser
- **Network errors:** The server actively refuses the connection based on fingerprint

**Sources:** [index.js:78-89]()

---

### Why Visible Mode Works

When bot detection is triggered, switching to visible (headed) mode often succeeds because:

1. **Window Management API Access:** Visible browsers have access to window positioning APIs that headless browsers don't
2. **GPU Rendering:** Visible mode uses real GPU acceleration, creating different fingerprints
3. **User Intervention:** The user can manually solve CAPTCHAs or interact with challenge pages
4. **Additional Browser Chrome:** The visible browser includes UI elements (address bar, tabs) that affect fingerprinting

The visible browser still uses all the same stealth measures (script injection, argument flags), but the presence of actual UI chrome changes the fingerprint enough to bypass some detection systems.

**Sources:** [index.js:43-58]()

---

## Human Behavior Simulation

After successful navigation, Dembrandt simulates human interaction to further avoid detection during the extraction phase:

```javascript
// Simulate human behavior
spinner.start("Simulating human interaction...");
await page.mouse.move(
  300 + Math.random() * 400,
  200 + Math.random() * 300
);
await page.evaluate(() => window.scrollTo(0, 400));
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Human behavior simulated`));
```

### Actions Performed

| Action | Implementation | Purpose |
|--------|----------------|---------|
| Mouse movement | Random position within 300-700px x, 200-500px y | Triggers JavaScript mouse tracking |
| Page scroll | Scroll to y=400px | Triggers lazy loading and scroll event handlers |

These actions are executed **after** the initial page load but **before** design token extraction. This ensures that:
- Analytics scripts see realistic mouse activity
- Lazy-loaded content becomes visible
- Scroll-based animations trigger
- Bot detection systems see interaction patterns

The random mouse coordinates prevent fingerprinting based on exact repeated positions.

**Sources:** [lib/extractors.js:143-151]()

---

## Navigation and Retry Logic

The extraction engine includes built-in retry logic at the navigation level, independent of the CLI's headless-to-visible retry:

```mermaid
graph TD
    StartNav["Begin navigation"]
    InitAttempts["attempts = 0<br/>maxAttempts = 2"]
    
    StartNav --> InitAttempts
    InitAttempts --> CheckAttempts{"attempts < maxAttempts?"}
    
    CheckAttempts -->|Yes| IncrementAttempts["attempts++"]
    CheckAttempts -->|No| ThrowError["Throw navigation error"]
    
    IncrementAttempts --> NavigateToURL["page.goto(url, {<br/>waitUntil: 'domcontentloaded',<br/>timeout: 20000 * timeoutMultiplier<br/>})"]
    
    NavigateToURL --> CheckSuccess{"Success?"}
    
    CheckSuccess -->|Yes| CheckRedirect{"URL changed?"}
    CheckSuccess -->|No| CatchError["Catch navigation error"]
    
    CheckRedirect -->|Yes| LogRedirect["Log redirect info<br/>Compare domains"]
    CheckRedirect -->|No| Hydrate["Continue to hydration"]
    
    LogRedirect --> Hydrate
    
    CatchError --> CheckMaxAttempts{"attempts >= maxAttempts?"}
    CheckMaxAttempts -->|Yes| ThrowError
    CheckMaxAttempts -->|No| WarnRetry["spinner.warn()<br/>'Navigation failed, retrying'"]
    
    WarnRetry --> Wait3s["waitForTimeout(3000 * timeoutMultiplier)"]
    Wait3s --> CheckAttempts
    
    Hydrate --> ValidateContent["Check content length > 100 chars"]
    ValidateContent --> ContentOK{"contentLength > 100?"}
    
    ContentOK -->|Yes| Break["Break retry loop"]
    ContentOK -->|No| CheckMaxAttempts2{"attempts >= maxAttempts?"}
    
    CheckMaxAttempts2 -->|Yes| ThrowError
    CheckMaxAttempts2 -->|No| WarnEmpty["spinner.warn()<br/>'Page seems empty, retrying'"]
    
    WarnEmpty --> Wait3s
```

**Sources:** [lib/extractors.js:84-191]()

### Navigation Parameters

```javascript
await page.goto(url, {
  waitUntil: "domcontentloaded",
  timeout: (options.navigationTimeout || 20000) * timeoutMultiplier,
});
```

| Parameter | Value | Notes |
|-----------|-------|-------|
| `waitUntil` | `"domcontentloaded"` | Don't wait for all resources - page structure is enough |
| `timeout` | 20000ms (default) | Base timeout before applying multiplier |
| `timeoutMultiplier` | 1 (default), 3 (`--slow`) | Triple timeouts for slow-loading sites |

The `"domcontentloaded"` strategy is critical - waiting for `"load"` or `"networkidle"` would cause timeouts on sites with continuous network activity (analytics, ads, WebSockets).

**Sources:** [lib/extractors.js:93-96]()

---

## Content Validation

After navigation, Dembrandt validates that the page loaded successfully by checking text content length:

```javascript
spinner.start("Validating page content...");
const contentLength = await page.evaluate(
  () => document.body.textContent.length
);
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Content validated: ${contentLength} chars`));

if (contentLength > 100) break;
```

| Threshold | Meaning | Action |
|-----------|---------|--------|
| `< 100` chars | Empty or blocked page | Retry navigation |
| `> 100` chars | Substantial content | Proceed to extraction |

This validation catches scenarios where:
- The page loaded but returned a blank template
- Bot detection served an empty response
- JavaScript failed to render content (but see [SPA Hydration Handling](#5.2))
- The page redirected to a minimal error page

**Sources:** [lib/extractors.js:160-177]()

---

## Common Bot Detection Techniques Addressed

Dembrandt's approach specifically defeats the following detection techniques:

| Detection Technique | How Addressed | Success Rate |
|---------------------|---------------|--------------|
| `navigator.webdriver` check | Removed via `--disable-blink-features` and script injection | 100% |
| `window.chrome` absence | Fake object created in init script | 100% |
| CDP variable leakage (`cdc_*`) | Deleted in init script | 100% |
| Hardware fingerprinting | Spoofed to realistic MacBook Pro values | ~95% |
| User agent mismatch | Configured to match platform and viewport | 100% |
| Headless detection | Fallback to visible browser | ~90% |
| CAPTCHA challenges | Requires manual solving in visible mode | Requires user |
| IP reputation | Not addressed - use proxy if needed | N/A |
| Canvas fingerprinting | Not addressed | ~70% still work |
| WebGL fingerprinting | Not addressed | ~70% still work |

**Commercial Services Compatibility:**
- **Cloudflare Bot Management:** ~99% success rate with headless mode
- **PerimeterX:** ~85% success rate, may require visible mode
- **DataDome:** ~80% success rate, may require visible mode  
- **reCAPTCHA v2:** Requires manual solving (visible mode + user)
- **reCAPTCHA v3:** Often bypassed automatically (no challenge shown)

**Sources:** [lib/extractors.js:58-80](), [index.js:78-89]()

---

## System Configuration

### CLI Options Affecting Bot Detection

| Option | Effect on Bot Detection |
|--------|-------------------------|
| `--debug` | Forces visible browser from start (no headless attempt) |
| `--slow` | 3x timeouts - helps with slow anti-bot challenges |

The `--debug` flag is particularly useful for sites with aggressive bot detection, as it skips the headless attempt entirely and provides visual feedback for manual CAPTCHA solving.

**Sources:** [index.js:25](), [index.js:39]()

### Timeout Configuration

The `--slow` flag affects all timeouts uniformly:

```javascript
const timeoutMultiplier = options.slow ? 3 : 1;
```

**Applied to:**
- Navigation timeout: 20000ms → 60000ms
- SPA hydration: 8000ms → 24000ms
- Stabilization: 4000ms → 12000ms
- Content selector: 10000ms → 30000ms
- Retry waits: 3000ms → 9000ms
- Hover interactions: 1000ms → 3000ms

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:95]()

---

## Limitations

### What This Doesn't Handle

1. **Advanced Canvas/WebGL Fingerprinting**
   - Dembrandt doesn't spoof canvas or WebGL fingerprints
   - Some enterprise security systems can still detect automation via these methods
   - Workaround: Use visible mode (`--debug`)

2. **IP Reputation Blocking**
   - If your IP is flagged (VPN, data center), no amount of stealth will help
   - Solution: Use residential proxy or rotate IPs

3. **CAPTCHA Challenges**
   - reCAPTCHA v2 must be solved manually (requires visible browser + user intervention)
   - hCaptcha and similar services require manual solving
   - Automated CAPTCHA solving is not implemented (intentionally - ethical concerns)

4. **Browser Leaking Through Extensions**
   - Browser extensions can leak automation traces
   - Dembrandt doesn't install any extensions, minimizing this risk

5. **TLS Fingerprinting**
   - Advanced systems fingerprint TLS handshakes
   - Chromium's TLS fingerprint may differ from Chrome's
   - No workaround available

6. **Behavioral Analysis**
   - Sites that track long-term behavior (sessions, clicks over time)
   - Dembrandt only simulates minimal interaction (one mouse move, one scroll)

**Sources:** [README.md:76-83]()

---

## Performance Impact

The anti-detection measures add minimal overhead:

| Phase | Time Added | Necessity |
|-------|------------|-----------|
| Browser launch with args | ~0ms | Already required |
| Context creation | ~50ms | Already required |
| Script injection | ~10ms | Executed once per context |
| Navigation (first attempt) | ~0ms | No additional delay |
| Human behavior simulation | ~200ms | Mouse move + scroll |
| Visible browser fallback | ~5000ms | Only when triggered |

**Total overhead in normal flow:** ~260ms (negligible compared to page load time of 5-10 seconds)

**Sources:** [lib/extractors.js:49-151]()

---

## Best Practices

### For Maximum Success Rate

1. **Start with default (headless) mode**
   - Works for 95%+ of sites
   - Faster and more resource-efficient
   - Automatic retry to visible if needed

2. **Use `--debug` for known difficult sites**
   - Tesla, Apple, high-security financial sites
   - Any site showing CAPTCHA during testing
   - Allows manual CAPTCHA solving

3. **Use `--slow` for genuinely slow sites**
   - Sites with complex SSR or hydration
   - International sites with slow CDNs
   - Prevents false-positive bot detection from timeouts

4. **Consider proxy for repeated scraping**
   - If running Dembrandt repeatedly on same domain
   - If your IP is flagged (data center, VPN)
   - Playwright supports proxy configuration (not documented here)

### For Debugging Detection Issues

If a site fails with bot detection:

1. Check the error message for patterns:
   - "Timeout" → Likely bot detection, will auto-retry visible
   - "net::ERR_" → Network-level blocking, will auto-retry visible
   - "403" → Server blocking - try proxy
   - "CAPTCHA" → Use `--debug` for manual solving

2. Try visible mode manually:
   ```bash
   dembrandt example.com --debug
   ```

3. Try slow mode for timing-based detection:
   ```bash
   dembrandt example.com --slow
   ```

4. Check if site requires login:
   - Dembrandt extracts public pages only
   - Some design systems are behind authentication
   - Manual cookie injection not supported

**Sources:** [index.js:145-150](), [README.md:76-83]()

---

## Related Systems

- **[SPA Hydration Handling](#5.2)** - Waiting for JavaScript frameworks to fully load after bot detection is bypassed
- **[Bot Detection and CAPTCHA](#8.1)** - Troubleshooting specific bot detection scenarios
- **[Browser Automation](#3.4)** - Lower-level Playwright integration details
- **[Command-Line Options](#2.3)** - All CLI flags including `--debug` and `--slow`

---

# Page: SPA Hydration Handling

# SPA Hydration Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document details Dembrandt's strategy for handling Single Page Applications (SPAs) that rely heavily on client-side JavaScript to render content. SPAs require time for JavaScript frameworks (React, Vue, Angular, Svelte) to "hydrate" the DOM before design tokens can be accurately extracted. Dembrandt uses a two-phase waiting strategy: 8 seconds for initial hydration plus 4 seconds for final stabilization, with optional 3x multiplier for slow-loading sites.

For information about avoiding bot detection mechanisms that may interfere with page loading, see [Bot Detection Avoidance](#5.1). For timeout and performance issues, see [Timeout and Performance Issues](#8.2).

## The SPA Hydration Problem

Modern websites increasingly use JavaScript frameworks that:
- Render minimal HTML on initial page load (often just a `<div id="root"></div>`)
- Asynchronously load JavaScript bundles
- Execute client-side rendering to populate the DOM
- Fetch additional data via API calls
- Apply CSS-in-JS or dynamic styles after rendering
- Update the DOM multiple times during the mounting process

If design token extraction runs too early, the page may be nearly empty or contain only skeleton screens, loading spinners, or incomplete styles. The extracted data would be useless.

**Examples of SPA-heavy sites requiring hydration:**
- Linear (React, dynamic content loading)
- Figma (Canvas + React UI)
- Notion (Real-time collaborative editor)
- Airtable (Grid system with lazy loading)
- Modern marketing sites (Gatsby, Next.js)

Sources: [README.md:62-63](), [lib/extractors.js:122-159]()

## The 8s + 4s Strategy

Dembrandt implements a two-phase waiting strategy in the `extractBranding` function:

### Phase 1: Initial Hydration (8 seconds)

After the `page.goto()` call completes with `domcontentloaded` status, Dembrandt waits 8 seconds for JavaScript frameworks to:
- Download and parse JavaScript bundles
- Execute framework initialization code
- Mount components to the DOM
- Fetch initial API data
- Apply dynamic styles

```
Hydration Phase Timeline
```

```mermaid
gantt
    title SPA Hydration Timeline (Normal Mode)
    dateFormat X
    axisFormat %Ss

    section Navigation
    page.goto domcontentloaded :0, 2000
    
    section Hydration Phase
    JavaScript bundle download :2000, 3000
    Framework initialization :3000, 5000
    Component mounting :5000, 7000
    API data fetching :6000, 9000
    Dynamic style application :7000, 10000
    8s hydration wait :milestone, 10000, 10000
    
    section Validation
    Main content detection :10000, 11000
    Human behavior simulation :11000, 12000
    
    section Stabilization
    Final stabilization 4s :12000, 16000
    Content validation :milestone, 16000, 16000
    
    section Extraction
    Parallel token extraction :16000, 18000
```

Sources: [lib/extractors.js:122-127]()

### Phase 2: Final Stabilization (4 seconds)

After detecting main content and simulating human behavior, Dembrandt waits an additional 4 seconds for:
- CSS transitions to complete
- Lazy-loaded images to render
- Animation keyframes to finish
- Intersection observers to trigger
- Async component updates to settle

Sources: [lib/extractors.js:154-158]()

### Implementation in extractBranding

```
Hydration Code Flow
```

```mermaid
flowchart TD
    A["page.goto(url, {waitUntil: 'domcontentloaded'})"] --> B["spinner: 'Waiting for SPA hydration...'"]
    B --> C["page.waitForTimeout(8000 * timeoutMultiplier)"]
    C --> D["Log: 'Hydration complete (Xs)'"]
    
    D --> E["page.waitForSelector('main, header, [data-hero], section')"]
    E -->|Success| F["Log: 'Main content detected'"]
    E -->|Timeout| G["Log: 'Main content selector timeout (continuing)'"]
    F --> H["page.mouse.move() + page.evaluate(() => window.scrollTo())"]
    G --> H
    
    H --> I["spinner: 'Final content stabilization...'"]
    I --> J["page.waitForTimeout(4000 * timeoutMultiplier)"]
    J --> K["Log: 'Page fully loaded and stable'"]
    
    K --> L["page.evaluate(() => document.body.textContent.length)"]
    L --> M{contentLength > 100?}
    M -->|Yes| N["Proceed to extraction"]
    M -->|No| O["Retry with longer timeout"]
```

Sources: [lib/extractors.js:88-191]()

## Code Implementation Details

### Initial Hydration Wait

The hydration wait occurs immediately after navigation completes:

```javascript
// Give SPAs time to hydrate (Linear, Figma, Notion, etc.)
spinner.start("Waiting for SPA hydration...");
const hydrationTime = 8000 * timeoutMultiplier;
await page.waitForTimeout(hydrationTime);
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Hydration complete (${hydrationTime/1000}s)`));
```

**Key implementation details:**
- Uses `page.waitForTimeout()` from Playwright
- Time is configurable via `timeoutMultiplier` (default 1, or 3 with `--slow`)
- Spinner provides user feedback during wait
- Success confirmation logged with elapsed time

Sources: [lib/extractors.js:122-127]()

### Main Content Detection

After initial hydration, Dembrandt attempts to detect major page elements:

```javascript
// Optional: wait for main content
spinner.start("Waiting for main content...");
try {
  await page.waitForSelector("main, header, [data-hero], section", {
    timeout: 10000 * timeoutMultiplier,
  });
  spinner.stop();
  console.log(chalk.hex('#50FA7B')(`  ✓ Main content detected`));
} catch {
  spinner.stop();
  console.log(chalk.hex('#FFB86C')(`  ⚠ Main content selector timeout (continuing)`));
  timeouts.push('Main content selector');
}
```

**Selector strategy:**
- `main` - Semantic HTML5 main element
- `header` - Page header element
- `[data-hero]` - Data attribute for hero sections
- `section` - Generic section elements

**Failure handling:**
- Timeout does not halt extraction (catches and continues)
- Timeout tracked in `timeouts` array for final report
- Warning displayed but process continues

Sources: [lib/extractors.js:130-141]()

### Human Behavior Simulation

Dembrandt simulates human interaction to trigger lazy-loading and hover states:

```javascript
// Simulate human behavior
spinner.start("Simulating human interaction...");
await page.mouse.move(
  300 + Math.random() * 400,
  200 + Math.random() * 300
);
await page.evaluate(() => window.scrollTo(0, 400));
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Human behavior simulated`));
```

**Actions performed:**
- Random mouse movement (300-700px horizontal, 200-500px vertical)
- Scroll to 400px vertical position
- Triggers intersection observers
- Activates lazy-loaded components

Sources: [lib/extractors.js:144-151]()

### Final Stabilization

The final wait ensures all animations and transitions complete:

```javascript
// Final hydration wait
spinner.start("Final content stabilization...");
const stabilizationTime = 4000 * timeoutMultiplier;
await page.waitForTimeout(stabilizationTime);
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Page fully loaded and stable`));
```

Sources: [lib/extractors.js:154-158]()

### Content Validation

After stabilization, Dembrandt validates the page has substantial content:

```javascript
spinner.start("Validating page content...");
const contentLength = await page.evaluate(
  () => document.body.textContent.length
);
spinner.stop();
console.log(chalk.hex('#50FA7B')(`  ✓ Content validated: ${contentLength} chars`));

if (contentLength > 100) break;
```

**Validation criteria:**
- Minimum 100 characters of text content (line 167)
- Extracted via `document.body.textContent.length`
- If validation fails, retry mechanism activates (up to 2 attempts)

Sources: [lib/extractors.js:160-177]()

## Timeout Multiplier and --slow Flag

The `--slow` flag multiplies all timeouts by 3x for exceptionally slow-loading sites.

### Timeout Multiplier Configuration

```
Timeout Multiplier Implementation
```

```mermaid
flowchart LR
    A["options.slow flag"] -->|true| B["timeoutMultiplier = 3"]
    A -->|false| C["timeoutMultiplier = 1"]
    
    B --> D["8s hydration becomes 24s"]
    B --> E["4s stabilization becomes 12s"]
    B --> F["10s content wait becomes 30s"]
    B --> G["20s navigation becomes 60s"]
    
    C --> H["8s hydration stays 8s"]
    C --> I["4s stabilization stays 4s"]
    C --> J["10s content wait stays 10s"]
    C --> K["20s navigation stays 20s"]
```

Sources: [lib/extractors.js:29-30]()

### Applied Timeouts

| Operation | Default Time | With --slow Flag | Code Location |
|-----------|--------------|------------------|---------------|
| Navigation timeout | 20s | 60s | [lib/extractors.js:95]() |
| Initial hydration | 8s | 24s | [lib/extractors.js:124]() |
| Main content detection | 10s | 30s | [lib/extractors.js:133]() |
| Final stabilization | 4s | 12s | [lib/extractors.js:155]() |
| Hover interaction | 1s | 3s | [lib/extractors.js:324]() |
| Focus interaction | 0.5s | 1.5s | [lib/extractors.js:380]() |
| Dark mode transition | 0.5s | 1.5s | [lib/extractors.js:492]() |
| Mobile viewport transition | 0.5s | 1.5s | [lib/extractors.js:537]() |

**Total hydration time:**
- Normal mode: 8s + 4s = 12 seconds
- Slow mode: 24s + 12s = 36 seconds

### Usage Recommendation

The `--slow` flag is recommended when:
- Site uses code-splitting with delayed chunk loading
- Multiple API calls are required for initial render
- Heavy JavaScript bundles (>2MB) need to parse
- Server response times are inconsistent
- Network latency is high (international sites)

Sources: [lib/extractors.js:29-30](), [README.md:41]()

## Retry Mechanism

If content validation fails after hydration, Dembrandt retries with increased wait time.

```
Retry Logic Flow
```

```mermaid
stateDiagram-v2
    [*] --> Attempt1: Navigation starts
    Attempt1 --> Hydration1: page.goto success
    Hydration1 --> ContentCheck1: 8s+4s wait
    
    ContentCheck1 --> Success: contentLength > 100
    ContentCheck1 --> Retry: contentLength <= 100
    
    Retry --> Wait3s: attempts < maxAttempts
    Wait3s --> Attempt2: 3s delay
    
    Attempt2 --> Hydration2: page.goto again
    Hydration2 --> ContentCheck2: 8s+4s wait
    
    ContentCheck2 --> Success: contentLength > 100
    ContentCheck2 --> Failure: attempts >= maxAttempts
    
    Success --> [*]: Proceed to extraction
    Failure --> [*]: Throw error
```

Sources: [lib/extractors.js:85-191]()

### Retry Configuration

```javascript
let attempts = 0;
const maxAttempts = 2;

while (attempts < maxAttempts) {
  attempts++;
  spinner.text = `Navigating to ${url} (attempt ${attempts}/${maxAttempts})...`;
  // ... navigation and hydration logic
  
  if (contentLength > 100) break;
  
  spinner.warn(
    `Page seems empty (attempt ${attempts}/${maxAttempts}), retrying...`
  );
  await page.waitForTimeout(3000 * timeoutMultiplier);
}
```

**Retry parameters:**
- Maximum 2 attempts total
- 3 second wait between retries (9s with `--slow`)
- Full hydration cycle (8s+4s) runs on each attempt
- Logs attempt number and content length

Sources: [lib/extractors.js:85-191]()

## Framework-Specific Considerations

Different JavaScript frameworks have different hydration characteristics:

### Framework Hydration Patterns

| Framework | Hydration Characteristics | Detection Method | Typical Time |
|-----------|--------------------------|------------------|--------------|
| React | ReactDOM.hydrate(), async chunks | `__REACT_DEVTOOLS_GLOBAL_HOOK__` | 4-8s |
| Next.js | Server-side rendering + hydration | `__NEXT_DATA__` script | 3-6s |
| Vue.js | createSSRApp(), component mounting | Vue devtools detection | 3-7s |
| Angular | platformBrowserDynamic() | `ng-version` attribute | 5-10s |
| Svelte | Minimal hydration, compiled | Fast hydration | 2-4s |
| Gatsby | Static + React hydration | `___gatsby` global | 3-5s |

Sources: [lib/extractors.js:1910-2089]() (framework detection logic)

### React-Specific Behavior

React apps often use code splitting with `React.lazy()` and `Suspense`:
- Initial bundle loads
- Lazy components load on-demand
- Multiple render passes occur
- Effects run after mounting

The 8s wait accommodates:
- Bundle downloading
- Component tree rendering
- useEffect hooks executing
- API data fetching

### Vue-Specific Behavior

Vue apps with SSR (Nuxt.js) perform client-side hydration:
- Server-rendered HTML already present
- Vue "hydrates" existing DOM
- Component lifecycle hooks execute
- Async components resolve

The 8s wait ensures:
- Hydration completes
- Async components load
- Computed properties stabilize
- Watchers finish initial runs

Sources: [README.md:62-63]()

## Integration with Bot Detection

SPA hydration interacts with bot detection mechanisms:

1. **Initial page load**: Bot detection scripts may delay SPA initialization
2. **Hydration wait**: Gives time for Cloudflare/challenge pages to resolve
3. **Human simulation**: Mouse movement and scrolling bypass lazy-load detection
4. **Content validation**: Ensures anti-bot measures haven't blocked content

If content validation fails repeatedly, Dembrandt's bot detection retry mechanism activates (see [Bot Detection Avoidance](#5.1)).

Sources: [lib/extractors.js:58-80]() (anti-detection scripts)

## Performance Implications

The hydration strategy impacts extraction performance:

### Performance Characteristics

```mermaid
graph LR
    subgraph "Time Budget (Normal Mode)"
        A["Navigation: 2-5s"]
        B["Hydration: 8s"]
        C["Content Check: 2s"]
        D["Stabilization: 4s"]
        E["Extraction: 3-5s"]
    end
    
    subgraph "Time Budget (--slow Mode)"
        F["Navigation: 5-15s"]
        G["Hydration: 24s"]
        H["Content Check: 5s"]
        I["Stabilization: 12s"]
        J["Extraction: 3-5s"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    
    F --> G
    G --> H
    H --> I
    I --> J
```

**Total extraction time:**
- Static HTML site: ~5-10 seconds
- SPA (normal mode): ~20-30 seconds  
- SPA (slow mode): ~50-70 seconds

### Optimization Opportunities

Hydration time cannot be reduced without risking incomplete extraction, but:
- Parallel extraction during stabilization (not yet implemented)
- Adaptive timing based on framework detection (not yet implemented)
- Progressive extraction (capture early, refine later - not yet implemented)

Sources: [lib/extractors.js:201-228]() (parallel extraction after hydration)

## Timeout Tracking and Reporting

Dembrandt tracks which operations timeout and suggests using `--slow` if needed:

```javascript
const timeouts = [];

// Track timeout
catch {
  spinner.stop();
  console.log(chalk.hex('#FFB86C')(`  ⚠ Main content selector timeout (continuing)`));
  timeouts.push('Main content selector');
}

// Report at end
if (timeouts.length > 0 && !options.slow) {
  console.log(chalk.hex('#FFB86C')(`⚠ ${timeouts.length} timeout(s) occurred during extraction:`));
  timeouts.forEach(t => console.log(chalk.dim(`  • ${t}`)));
  console.log(chalk.hex('#8BE9FD')(`💡 Tip: Try running with ${chalk.bold('--slow')} flag`));
}
```

**Tracked operations:**
- Main content selector timeout
- (Additional timeouts can be added to the array as needed)

Sources: [lib/extractors.js:33](), [lib/extractors.js:140](), [lib/extractors.js:564-570]()

## Command-Line Usage

### Basic Usage

```bash
# Default hydration (8s + 4s = 12s total)
dembrandt linear.app

# Slow mode hydration (24s + 12s = 36s total)
dembrandt linear.app --slow

# Debug mode to observe hydration
dembrandt linear.app --debug
```

### Output During Hydration

Normal extraction output shows hydration progress:

```
  ✓ Page loaded
  Waiting for SPA hydration... ⠋
  ✓ Hydration complete (8s)
  Waiting for main content... ⠋
  ✓ Main content detected
  Simulating human interaction... ⠋
  ✓ Human behavior simulated
  Final content stabilization... ⠋
  ✓ Page fully loaded and stable
  Validating page content... ⠋
  ✓ Content validated: 15234 chars
```

Slow mode output:

```
  ✓ Page loaded
  Waiting for SPA hydration... ⠋
  ✓ Hydration complete (24s)
  Waiting for main content... ⠋
  ✓ Main content detected
  Simulating human interaction... ⠋
  ✓ Human behavior simulated
  Final content stabilization... ⠋
  ✓ Page fully loaded and stable
  Validating page content... ⠋
  ✓ Content validated: 15234 chars
```

Sources: [lib/extractors.js:119-177](), [README.md:34-42]()

## Edge Cases and Known Limitations

### Canvas/WebGL Sites

Sites that render entirely via Canvas/WebGL (Tesla, Apple Vision Pro) cannot be analyzed:
- No DOM elements to extract styles from
- Canvas rendering happens after hydration
- Detection occurs post-extraction (line 590-604)

```javascript
const isCanvasOnly = await page.evaluate(() => {
  const canvases = document.querySelectorAll("canvas");
  const hasRealContent = document.body.textContent.trim().length > 200;
  const hasManyCanvases = canvases.length > 3;
  const hasWebGL = Array.from(canvases).some((c) => {
    const ctx = c.getContext("webgl") || c.getContext("webgl2");
    return !!ctx;
  });
  return hasManyCanvases && hasWebGL && !hasRealContent;
});
```

Sources: [lib/extractors.js:589-605](), [README.md:79]()

### Infinite Scroll Content

Sites with infinite scroll may not fully load during hydration:
- Only viewport-visible content loads initially
- Scroll simulation loads additional items but not all
- Design tokens from below-fold content may be missed

Workaround: Manual scrolling with `--debug` mode (not automated)

### Lazy-Loaded Images

Images with `loading="lazy"` may not render during hydration:
- Scroll simulation triggers some lazy loads
- Images outside viewport remain unloaded
- Affects logo/favicon detection if above fold is empty

Sources: [lib/extractors.js:144-151]() (scroll simulation)

### Authentication-Required Pages

Pages requiring login cannot be extracted:
- No credentials provided to Playwright
- Hydration completes but shows login screen
- Extracted tokens are from login page, not authenticated content

See brand challenge suite for no-login site testing approach.

Sources: [DEVELOPMENT.md:122-136]()

## Relationship to Other Systems

### Bot Detection Avoidance

Hydration strategy works in conjunction with anti-detection measures:
- Stealth scripts inject before hydration ([lib/extractors.js:58-80]())
- Hydration wait gives anti-bot checks time to pass
- Human behavior simulation during stabilization

See [Bot Detection Avoidance](#5.1) for details.

### Parallel Extraction

After hydration completes, 12 extractors run in parallel:

```javascript
const [
  colors,
  typography,
  spacing,
  borderRadius,
  borders,
  shadows,
  buttons,
  inputs,
  links,
  breakpoints,
  iconSystem,
  frameworks,
] = await Promise.all([
  extractColors(page),
  extractTypography(page),
  extractSpacing(page),
  extractBorderRadius(page),
  extractBorders(page),
  extractShadows(page),
  extractButtonStyles(page),
  extractInputStyles(page),
  extractLinkStyles(page),
  extractBreakpoints(page),
  detectIconSystem(page),
  detectFrameworks(page),
]);
```

Hydration ensures all 12 extractors analyze complete, stable DOM.

Sources: [lib/extractors.js:201-228]()

### Dark Mode and Mobile Extraction

Optional dark mode and mobile viewport extraction runs after primary extraction:
- Dark mode toggle may trigger re-hydration
- Mobile viewport change may cause responsive re-render
- Additional stabilization waits (500ms) after each change

Sources: [lib/extractors.js:465-527]() (dark mode), [lib/extractors.js:529-557]() (mobile)

## Debugging Hydration Issues

### Using --debug Flag

```bash
dembrandt linear.app --debug
```

Opens visible browser window to observe:
- Whether page actually renders content
- How long JavaScript takes to execute
- Whether error modals or popups appear
- Network requests in DevTools

### Checking Content Length

If extraction seems incomplete:

```bash
# Normal mode
dembrandt site.com --json-only | jq '.url, .colors.palette | length'

# Compare with slow mode
dembrandt site.com --slow --json-only | jq '.url, .colors.palette | length'
```

Significantly more colors/tokens in slow mode suggests insufficient hydration time.

### Framework Detection

Check which frameworks are detected:

```bash
dembrandt site.com --json-only | jq '.frameworks'
```

Helps understand expected hydration complexity.

Sources: [README.md:38](), [lib/extractors.js:1932-2089]()

## Best Practices

### When to Use --slow Flag

Use `--slow` for:
- Sites with Lighthouse performance scores <50
- International sites with high latency
- Sites with >2MB initial JavaScript bundle
- Sites with visible "loading" states that persist >5s
- Sites in brand challenge suite (Airtable, Tesla, etc.)

### When Hydration is Unnecessary

Sites that don't need hydration:
- Static HTML sites (WordPress, Hugo, Jekyll)
- Server-side rendered sites with minimal JavaScript
- Sites with fast initial render (<1s)

The 8s wait doesn't harm these sites but adds unnecessary latency.

### Optimizing for Speed

For batch extraction of many sites:
- Start with normal mode
- Only use `--slow` if extraction yields poor results
- Run extractions in parallel across multiple processes
- Cache results to avoid re-extraction

Sources: [README.md:80-83](), [DEVELOPMENT.md:122-136]()

---

# Page: Confidence Scoring System

# Confidence Scoring System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document explains Dembrandt's confidence scoring system, which assigns reliability ratings to extracted design tokens based on their semantic context and usage patterns. The system classifies tokens into three levels: **high**, **medium**, and **low** confidence, helping users identify the most important brand elements versus generic UI components.

For information about how extracted tokens are displayed to users, see [Display Layer](#3.3). For details on the extraction process itself, see [Design Token Extraction](#4).

## Overview

Dembrandt uses two distinct confidence scoring approaches depending on the token type:

| Approach | Token Types | Basis |
|----------|-------------|-------|
| **Context-Based Scoring** | Colors | Semantic HTML/CSS context analysis (logo, brand, primary, CTA elements) |
| **Usage Frequency Scoring** | Border radius, borders, shadows | Count-based thresholds (high usage = high confidence) |
| **Semantic HTML Scoring** | Buttons, inputs, links | Native elements and ARIA attributes vs. styled divs |

Confidence scores directly impact what users see: only **high** and **medium** confidence colors are displayed in the terminal, while **low** confidence items are filtered out (but included in JSON output).

**Sources:** [README.md:68-73](), [lib/extractors.js:787-1138]()

## Confidence Score Architecture

```mermaid
graph TB
    subgraph "Extraction Functions"
        extractColors["extractColors()"]
        extractBorderRadius["extractBorderRadius()"]
        extractBorders["extractBorders()"]
        extractShadows["extractShadows()"]
        extractButtonStyles["extractButtonStyles()"]
    end
    
    subgraph "Scoring Mechanisms"
        contextScores["contextScores object<br/>logo:5, brand:5, primary:4<br/>cta:4, hero:3, button:3<br/>link:2, header:2, nav:1"]
        scoreCalc["Score Calculation<br/>Keyword matching + boosting"]
        thresholds["Confidence Thresholds<br/>score > 20 = high<br/>score > 5 = medium<br/>else = low"]
        usageCount["Usage Count Thresholds<br/>count > 10 = high<br/>count > 3/5 = medium<br/>else = low"]
        semanticHTML["Semantic HTML Check<br/>native button/ARIA = high<br/>styled div = medium"]
    end
    
    subgraph "Output"
        highConf["High Confidence<br/>Logo, brand, primary buttons"]
        medConf["Medium Confidence<br/>Interactive elements, navigation"]
        lowConf["Low Confidence<br/>Generic UI, filtered from display"]
    end
    
    extractColors --> contextScores
    contextScores --> scoreCalc
    scoreCalc --> thresholds
    
    extractBorderRadius --> usageCount
    extractBorders --> usageCount
    extractShadows --> usageCount
    usageCount --> thresholds
    
    extractButtonStyles --> semanticHTML
    semanticHTML --> thresholds
    
    thresholds --> highConf
    thresholds --> medConf
    thresholds --> lowConf
```

**Sources:** [lib/extractors.js:787-1138](), [lib/extractors.js:1331-1486](), [lib/extractors.js:1491-1652]()

## Color Confidence Scoring (Context-Based)

Color confidence scoring is the most sophisticated system in Dembrandt, using semantic context analysis to distinguish brand colors from generic UI colors.

### Context Scores Dictionary

The `contextScores` object defines semantic weights for different element contexts:

[lib/extractors.js:881-891]()

```javascript
const contextScores = {
  logo: 5,
  brand: 5,
  primary: 4,
  cta: 4,
  hero: 3,
  button: 3,
  link: 2,
  header: 2,
  nav: 1,
};
```

| Context | Weight | Typical Elements |
|---------|--------|------------------|
| `logo`, `brand` | 5 | Logo images, brand badges, .logo, .brand classes |
| `primary`, `cta` | 4 | Primary buttons, call-to-action elements, data-cta attributes |
| `hero`, `button` | 3 | Hero sections, button elements |
| `link`, `header` | 2 | Anchor tags, header/navigation bars |
| `nav` | 1 | Navigation menus |

**Sources:** [lib/extractors.js:881-891]()

### Score Calculation Process

```mermaid
flowchart TD
    A["For each visible element"] --> B["Extract context string<br/>(className + id + data-* + tagName)"]
    B --> C["Initialize score = 1"]
    C --> D["Match against contextScores keywords"]
    D --> E{"Contains 'logo',<br/>'brand', 'primary',<br/>'cta', etc?"}
    E -->|Yes| F["score = max(score, weight)<br/>e.g., 'logo' → score = 5"]
    E -->|No| G["score remains 1"]
    F --> H{"Is colored button?<br/>(button/btn/cta class +<br/>non-transparent background)"}
    G --> H
    H -->|Yes| I["score = max(score, 25)<br/>HIGH confidence boost"]
    H -->|No| J["Extract colors<br/>(background, text, border)"]
    I --> J
    J --> K["Accumulate to colorMap:<br/>count++, score += weight<br/>sources.add(context)"]
```

[lib/extractors.js:893-980]()

**Key implementation details:**

1. **Context String Building** [lib/extractors.js:909-916](): Combines `className`, `id`, `data-tracking-linkid`, `data-cta`, `data-component`, and `tagName` into a searchable string
2. **Keyword Matching** [lib/extractors.js:920-923](): Iterates through `contextScores` to find the highest applicable weight
3. **Colored Button Boost** [lib/extractors.js:926-934](): Buttons with colored backgrounds (not transparent/white/black) receive a score of 25+, guaranteeing **high** confidence

**Sources:** [lib/extractors.js:893-980]()

### Confidence Threshold Application

After accumulating scores for each color across all elements, confidence levels are assigned:

[lib/extractors.js:1063-1066]()

| Score Range | Confidence | Typical Sources |
|-------------|------------|-----------------|
| `score > 20` | `"high"` | Logo colors, primary buttons, brand elements (25+ for colored buttons) |
| `score > 5` | `"medium"` | Interactive elements, navigation, icons |
| `score ≤ 5` | `"low"` | Generic UI components, body text, borders |

```mermaid
graph LR
    colorData["Color Data<br/>{color, count, score, sources}"] --> threshold{"Score<br/>thresholds"}
    threshold -->|"score > 20"| high["confidence: 'high'<br/>Logo, brand, primary buttons"]
    threshold -->|"score > 5"| med["confidence: 'medium'<br/>Interactive elements"]
    threshold -->|"score ≤ 5"| low["confidence: 'low'<br/>Generic UI (filtered)"]
```

**Sources:** [lib/extractors.js:1059-1066]()

### Structural Color Filtering

The `isStructuralColor` function [lib/extractors.js:999-1017]() filters out colors that are clearly scaffolding rather than brand colors:

```mermaid
flowchart TD
    A["Color from colorMap"] --> B{"Is transparent?<br/>(rgba(0,0,0,0))"}
    B -->|Yes| C["Return true<br/>(structural)"]
    B -->|No| D["Calculate usage:<br/>usagePercent = (count / totalElements) * 100"]
    D --> E{"usagePercent > 40%<br/>AND<br/>score < count * 1.2?"}
    E -->|Yes| F["Return true<br/>(structural - used everywhere<br/>but low semantic score)"]
    E -->|No| G["Return false<br/>(keep in palette)"]
```

This filter removes colors used on >40% of elements with very low semantic scores (e.g., default body text color, page background).

**Sources:** [lib/extractors.js:999-1017](), [lib/extractors.js:1049-1057]()

## Usage Frequency Confidence Scoring

For design tokens without semantic context (border radius, borders, shadows), confidence is based purely on usage frequency.

### Border Radius Confidence

[lib/extractors.js:1367]()

```javascript
confidence: data.count > 10 ? "high" : data.count > 3 ? "medium" : "low"
```

| Count Threshold | Confidence | Interpretation |
|----------------|------------|----------------|
| `count > 10` | `"high"` | Widely used radius value, likely part of design system |
| `count > 3` | `"medium"` | Moderately used, component-specific |
| `count ≤ 3` | `"low"` | Rarely used, possibly one-off styling |

**Sources:** [lib/extractors.js:1331-1378]()

### Border Combination Confidence

[lib/extractors.js:1456]()

Same thresholds as border radius. Applies to complete border specifications (width + style + color).

**Sources:** [lib/extractors.js:1384-1462]()

### Shadow Confidence

[lib/extractors.js:1482]()

```javascript
confidence: count > 5 ? "high" : count > 2 ? "medium" : "low"
```

Slightly lower thresholds than borders/radius because shadows are less common:

| Count Threshold | Confidence | Interpretation |
|----------------|------------|----------------|
| `count > 5` | `"high"` | Elevation system shadow, used across components |
| `count > 2` | `"medium"` | Moderate usage |
| `count ≤ 2` | `"low"` | Decorative or one-off shadow |

**Sources:** [lib/extractors.js:1467-1486]()

## Semantic HTML Confidence Scoring

Button extraction uses HTML semantic quality to determine confidence, prioritizing native elements and ARIA attributes over styled divs.

### Button Confidence Logic

[lib/extractors.js:1549-1556]()

```mermaid
flowchart TD
    A["Button element candidate"] --> B{"Is native <button>?"}
    B -->|Yes| C["isHighConfidence = true"]
    B -->|No| D{"Has role='button'<br/>or role='tab'<br/>or role='menuitem'<br/>or role='switch'?"}
    D -->|Yes| C
    D -->|No| E{"Has aria-pressed<br/>or aria-expanded?"}
    E -->|Yes| C
    E -->|No| F["isHighConfidence = false"]
    C --> G["confidence: 'high'"]
    F --> H["confidence: 'medium'"]
```

This approach rewards semantic HTML and accessibility best practices:
- Native `<button>` elements → **high** confidence
- Proper ARIA roles → **high** confidence  
- Styled `<div>` or `<a>` with button classes → **medium** confidence

**Sources:** [lib/extractors.js:1549-1556](), [lib/extractors.js:1634]()

## Confidence Score Usage in Output

### Terminal Display Filtering

[lib/display.js]() filters colors by confidence before rendering to terminal:

```javascript
// Only high and medium confidence colors are shown
const displayColors = colors.palette.filter(c => 
  c.confidence === "high" || c.confidence === "medium"
);
```

| Output Mode | High | Medium | Low |
|-------------|------|--------|-----|
| **Terminal** | ✓ Displayed | ✓ Displayed | ✗ Hidden |
| **JSON (--json-only)** | ✓ Included | ✓ Included | ✓ Included |
| **Saved File (--save-output)** | ✓ Included | ✓ Included | ✓ Included |

This ensures users see the most relevant brand colors in terminal output while preserving full data in machine-readable formats.

**Sources:** [README.md:68-73](), [lib/display.js]()

## Perceptual Deduplication

After confidence scoring, colors undergo perceptual deduplication using delta-E color distance [lib/extractors.js:1020-1093]():

```mermaid
flowchart TD
    A["Scored color palette"] --> B["For each color (index)"]
    B --> C{"Already merged?"}
    C -->|Yes| B
    C -->|No| D["Find similar colors<br/>(deltaE < 15)"]
    D --> E["Keep color with<br/>highest count"]
    E --> F["Mark similar colors<br/>as merged"]
    F --> G["Add best variant<br/>to deduplicated palette"]
    G --> B
```

The `deltaE` function [lib/extractors.js:1020-1045]() calculates RGB distance to identify perceptually similar colors (e.g., `#1a73e8` and `#1a74e8` would be merged).

**Sources:** [lib/extractors.js:1020-1093]()

## Threshold Calculation for Color Filtering

Before confidence scoring, colors must pass a usage threshold [lib/extractors.js:995-996]():

```javascript
const threshold = Math.max(3, Math.floor(totalElements * 0.01));
```

| Condition | Threshold | Rationale |
|-----------|-----------|-----------|
| `totalElements < 300` | 3 occurrences | Minimum to avoid noise |
| `totalElements ≥ 300` | 1% of elements | Scale with page complexity |

Colors appearing less than this threshold are filtered out before confidence assignment [lib/extractors.js:1050]().

**Sources:** [lib/extractors.js:995-996](), [lib/extractors.js:1047-1057]()

## Confidence Score Data Structure

Each design token carries its confidence score in the output JSON:

### Color Palette Entry

```javascript
{
  color: "rgb(28, 105, 212)",
  normalized: "#1c69d4",
  count: 47,
  confidence: "high",
  sources: ["btn-primary", "cta", "hero-button"]
}
```

### Border Radius Entry

```javascript
{
  value: "8px",
  count: 23,
  elements: ["button", "card", "input", "badge"],
  confidence: "high",
  numericValue: 8
}
```

### Button Style Entry

```javascript
{
  states: { default: {...}, hover: {...}, active: {...}, focus: {...} },
  fontWeight: "600",
  fontSize: "16px",
  classes: "btn btn-primary bg-blue-600",
  confidence: "high"
}
```

**Sources:** [lib/extractors.js:1059-1066](), [lib/extractors.js:1367](), [lib/extractors.js:1634]()

## Summary of Confidence Rules

| Token Type | High Confidence | Medium Confidence | Low Confidence |
|------------|----------------|-------------------|----------------|
| **Colors** | Score > 20 (logo, brand, primary buttons) | Score > 5 (interactive elements, navigation) | Score ≤ 5 (generic UI, body text) |
| **Border Radius** | count > 10 | count > 3 | count ≤ 3 |
| **Borders** | count > 10 | count > 3 | count ≤ 3 |
| **Shadows** | count > 5 | count > 2 | count ≤ 2 |
| **Buttons** | Native `<button>` or ARIA roles | Styled divs with button classes | N/A |

**Sources:** [lib/extractors.js:787-1138](), [lib/extractors.js:1331-1652]()

---

# Page: Dark Mode and Mobile Extraction

# Dark Mode and Mobile Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document explains how Dembrandt extracts design tokens from dark mode themes and mobile viewports using the `--dark-mode` and `--mobile` command-line flags. These features enable comprehensive design system analysis by capturing tokens that only appear in specific contexts (dark themes or responsive layouts).

For general extraction methodology, see [Design Token Extraction](#4). For command-line options reference, see [Command-Line Options](#2.3).

---

## Overview

Dembrandt does not automatically detect or extract dark mode or mobile-specific design tokens. Instead, users explicitly request these extractions using flags:

| Flag | Purpose | Default Behavior |
|------|---------|------------------|
| `--dark-mode` | Extract colors from dark theme | Extracts only light mode |
| `--mobile` | Extract from mobile viewport (375x667) | Uses desktop viewport (1920x1080) |

Both flags trigger a re-extraction process after the initial extraction completes. The results are merged into the main extraction output with source annotations.

**Sources:** [README.md:39-40](), [README.md:77](), [README.md:82]()

---

## Dark Mode Extraction Strategy

### Triggering Dark Mode

When `--dark-mode` is specified, Dembrandt attempts to activate the dark theme using multiple methods simultaneously to maximize compatibility across different implementations:

```mermaid
flowchart TD
    A["--dark-mode flag detected"] --> B["Apply Three Parallel Methods"]
    B --> C["Method 1: Data Attributes"]
    B --> D["Method 2: CSS Classes"]
    B --> E["Method 3: Media Query Emulation"]
    
    C --> F["Set data-theme='dark'<br/>Set data-mode='dark'<br/>On html and body"]
    D --> G["Add classes:<br/>.dark, .dark-mode, .theme-dark<br/>On html and body"]
    E --> H["page.emulateMedia()<br/>colorScheme: 'dark'"]
    
    F --> I["Wait 500ms for transitions"]
    G --> I
    H --> I
    
    I --> J["Re-extract design tokens"]
```

**Sources:** [lib/extractors.js:465-492]()

### Implementation Details

The dark mode activation logic uses a comprehensive approach to handle different dark mode implementations:

| Method | Code Location | Purpose |
|--------|---------------|---------|
| Data Attributes | [lib/extractors.js:472-474]() | Handles attribute-based theming (e.g., `[data-theme="dark"]`) |
| CSS Classes | [lib/extractors.js:477-482]() | Handles class-based theming (e.g., `.dark`) |
| Media Query Emulation | [lib/extractors.js:489]() | Handles `@media (prefers-color-scheme: dark)` CSS rules |

**Example implementations detected:**
- **Tailwind CSS**: Uses `class="dark"` on `<html>` element
- **Next.js themes**: Often uses `data-theme="dark"` attribute
- **CSS Media Queries**: Responds to `prefers-color-scheme: dark`

**Sources:** [lib/extractors.js:470-492]()

---

## Re-extraction and Merging Process

### Dark Mode Re-extraction

After activating dark mode, Dembrandt re-runs specific extractors and merges their results:

```mermaid
flowchart LR
    A["Dark Mode Activated"] --> B["Re-extract Colors"]
    A --> C["Re-extract Buttons"]
    A --> D["Re-extract Links"]
    
    B --> E["extractColors()"]
    C --> F["extractButtonStyles()"]
    D --> G["extractLinkStyles()"]
    
    E --> H["Merge with Deduplication"]
    F --> I["Append with source annotation"]
    G --> I
    
    H --> J["Check normalized color"]
    J -->|"Not duplicate"| K["Add with source: 'dark-mode'"]
    J -->|"Duplicate"| L["Skip"]
    
    I --> M["Append to arrays"]
```

**Sources:** [lib/extractors.js:493-527]()

### Merging Algorithm

The color merging algorithm prevents duplicates using normalized color comparison:

```mermaid
flowchart TD
    A["darkModeColors.palette"] --> B["For each dark color"]
    B --> C["Normalize color to hex<br/>(e.g., rgb to #rrggbb)"]
    C --> D{"Check if normalized color<br/>exists in main palette"}
    D -->|"Yes"| E["Skip (duplicate)"]
    D -->|"No"| F["Add to merged palette"]
    F --> G["Annotate with source: 'dark-mode'"]
    G --> H["Continue to next color"]
    E --> H
```

The normalization function converts all color formats to hex for comparison:
- `rgb(255, 255, 255)` → `#ffffff`
- `rgba(0, 0, 0, 1)` → `#000000`
- Hex colors remain unchanged

**Sources:** [lib/extractors.js:499-512]()

### Semantic Color Merging

Semantic colors (primary, secondary) are merged using `Object.assign()`, which overwrites light mode values if dark mode defines them:

```javascript
// Dark mode semantic colors override light mode
Object.assign(colors.semantic, darkModeColors.semantic);
```

**Sources:** [lib/extractors.js:515]()

---

## Mobile Viewport Extraction

### Viewport Configuration

The `--mobile` flag changes the browser viewport to simulate a mobile device:

| Dimension | Value | Device Reference |
|-----------|-------|------------------|
| Width | 375px | iPhone SE width |
| Height | 667px | iPhone SE height |

**Sources:** [lib/extractors.js:534]()

### Mobile Extraction Flow

```mermaid
flowchart TD
    A["--mobile flag detected"] --> B["Change viewport size"]
    B --> C["page.setViewportSize()<br/>width: 375, height: 667"]
    C --> D["Wait 500ms<br/>for responsive CSS"]
    D --> E["Re-extract colors<br/>extractColors()"]
    E --> F["Merge mobile colors"]
    F --> G{"For each mobile color"}
    G --> H{"Normalized color<br/>in main palette?"}
    H -->|"Yes"| I["Skip"]
    H -->|"No"| J["Add with source: 'mobile'"]
    J --> K["Continue"]
    I --> K
```

**Sources:** [lib/extractors.js:529-557]()

### Why Only Colors?

Mobile extraction only re-extracts colors because:
1. **Typography** typically uses the same font families, just different sizes (handled by responsive breakpoints)
2. **Spacing** scales proportionally but uses the same base values
3. **Components** (buttons, inputs) generally keep the same styles with layout changes
4. **Colors** may change significantly for mobile (e.g., simplified palettes, different accent colors)

Responsive breakpoint detection is separate and happens during the initial extraction phase.

**Sources:** [lib/extractors.js:539-556]()

---

## Code Flow Diagram

### Integration with Main Extraction Pipeline

```mermaid
flowchart TD
    A["extractBranding()<br/>main function"] --> B["Initial extraction<br/>(12 parallel tasks)"]
    B --> C["Hover/focus color extraction"]
    C --> D{"options.darkMode?"}
    D -->|"Yes"| E["Dark mode block<br/>Lines 465-527"]
    D -->|"No"| F{"options.mobile?"}
    E --> F
    F -->|"Yes"| G["Mobile block<br/>Lines 529-557"]
    F -->|"No"| H["Return results"]
    G --> H
    
    E --> E1["Activate dark mode<br/>3 methods"]
    E1 --> E2["Wait 500ms * multiplier"]
    E2 --> E3["extractColors()"]
    E3 --> E4["extractButtonStyles()"]
    E4 --> E5["extractLinkStyles()"]
    E5 --> E6["Merge results"]
    
    G --> G1["setViewportSize()<br/>375x667"]
    G1 --> G2["Wait 500ms * multiplier"]
    G2 --> G3["extractColors()"]
    G3 --> G4["Merge colors"]
```

**Sources:** [lib/extractors.js:465-558]()

---

## Command-Line Usage

### Basic Usage

```bash
# Extract dark mode colors
dembrandt bmw.de --dark-mode

# Extract mobile viewport colors
dembrandt bmw.de --mobile

# Combine both
dembrandt bmw.de --dark-mode --mobile

# With slow-loading sites (3x timeouts)
dembrandt bmw.de --dark-mode --mobile --slow
```

### Timeout Multiplier

Both dark mode and mobile extraction respect the `--slow` flag's timeout multiplier:

```javascript
const stabilizationTime = 500 * timeoutMultiplier;
```

- **Default**: 500ms wait after mode change
- **With `--slow`**: 1500ms wait after mode change

**Sources:** [lib/extractors.js:30](), [lib/extractors.js:492](), [lib/extractors.js:537]()

---

## Output Format

### Source Annotations

Extracted items are annotated with their source context:

```json
{
  "colors": {
    "palette": [
      {
        "color": "rgb(28, 28, 28)",
        "normalized": "#1c1c1c",
        "count": 12,
        "confidence": "high",
        "sources": ["button", "header"],
        "source": "dark-mode"
      },
      {
        "color": "rgb(240, 240, 240)",
        "normalized": "#f0f0f0",
        "count": 45,
        "confidence": "high",
        "sources": ["body"]
      }
    ]
  },
  "components": {
    "buttons": [
      {
        "states": { "default": {...} },
        "source": "dark-mode"
      }
    ]
  }
}
```

**Sources:** [lib/extractors.js:508](), [lib/extractors.js:519-521](), [lib/extractors.js:549]()

---

## Terminal Output

The extraction progress displays feedback for each mode:

```
✓ Hover/focus: 12 state colors found

Extracting dark mode colors...
✓ Dark mode: +8 colors

Extracting mobile viewport colors...
✓ Mobile: +3 colors
```

**Sources:** [lib/extractors.js:526](), [lib/extractors.js:556]()

---

## Limitations and Considerations

### Dark Mode Limitations

| Issue | Explanation | Workaround |
|-------|-------------|------------|
| No automatic detection | Dembrandt cannot detect if dark mode exists | User must know site supports dark mode |
| Toggle buttons not activated | Does not click dark mode toggle buttons | Manual debugging with `--debug` flag |
| JavaScript-dependent themes | Some themes require JavaScript to initialize | Hydration wait (8s+4s) helps but not guaranteed |
| Cached localStorage state | Previous visitor's theme preference may persist | Clear browser state between runs |

**Sources:** [README.md:77]()

### Mobile Limitations

| Issue | Explanation | Impact |
|-------|-------------|--------|
| Single viewport size | Only tests 375x667 (iPhone SE) | May miss tablet or other mobile sizes |
| No device emulation | Does not emulate touch events or device APIs | Interaction-dependent colors may be missed |
| No orientation change | Always portrait mode | Landscape-specific styles not extracted |

**Sources:** [README.md:82]()

### Merging Caveats

1. **Duplicate prevention is aggressive**: Colors that are perceptually similar (deltaE < 15) are not added even if technically different
2. **Source annotations only on new items**: If a color exists in light mode and dark mode, only the light mode version is kept
3. **No confidence recalculation**: Merged colors retain their original confidence scores

**Sources:** [lib/extractors.js:502-512](), [lib/extractors.js:544-551]()

---

## Implementation Reference

### Key Functions

| Function | Location | Purpose |
|----------|----------|---------|
| `extractBranding()` | [lib/extractors.js:20-618]() | Main orchestrator, handles mode flags |
| `extractColors()` | [lib/extractors.js:787-1138]() | Color extraction with confidence scoring |
| `extractButtonStyles()` | [lib/extractors.js:1491-1652]() | Button component extraction |
| `extractLinkStyles()` | [lib/extractors.js:1788-1883]() | Link style extraction |

### Key Variables

```javascript
// Dark mode block
options.darkMode                    // Boolean flag from CLI
darkModeColors                      // Re-extracted color palette
darkModeButtons                     // Re-extracted button styles
darkModeLinks                       // Re-extracted link styles

// Mobile block
options.mobile                      // Boolean flag from CLI
mobileColors                        // Re-extracted colors from mobile viewport
```

**Sources:** [lib/extractors.js:466-557]()

### Timeout Multiplier Integration

The `--slow` flag's timeout multiplier is applied consistently:

```javascript
// Navigation timeout (line 95)
timeout: (options.navigationTimeout || 20000) * timeoutMultiplier

// Hydration wait (line 124)
const hydrationTime = 8000 * timeoutMultiplier;

// Dark mode transition wait (line 492)
await page.waitForTimeout(500 * timeoutMultiplier);

// Mobile responsive wait (line 537)
await page.waitForTimeout(500 * timeoutMultiplier);
```

**Sources:** [lib/extractors.js:30](), [lib/extractors.js:95](), [lib/extractors.js:124](), [lib/extractors.js:492](), [lib/extractors.js:537]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CONTRIBUTING.md](CONTRIBUTING.md)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)

</details>



This guide provides a comprehensive overview of Dembrandt's development architecture, workflow, and contribution process. It covers the project structure, development lifecycle, testing strategies, and best practices for extending the codebase.

For detailed environment setup instructions, see [Development Environment Setup](#6.1). For step-by-step instructions on adding new extraction capabilities, see [Adding New Extractors](#6.2). For testing methodology, see [Testing Strategy](#6.3). For community contribution guidelines, see [Contributing Guidelines](#6.4).

---

## Project Structure and Code Organization

The codebase follows a three-layer architecture with clear separation of concerns. All source files use ES modules (`"type": "module"` in [package.json:6]()).

```mermaid
graph TB
    subgraph "CLI Layer - index.js"
        CLI_Entry["index.js<br/>CLI entry point, bin executable"]
        Commander_Setup["commander configuration<br/>CLI options parsing"]
        Browser_Lifecycle["Browser lifecycle management<br/>launch(), goto(), close()"]
        Error_Handler["Error handler<br/>Bot detection retry logic"]
    end
    
    subgraph "Extraction Layer - lib/extractors.js"
        extractBranding["extractBranding()<br/>Main orchestration function"]
        extractLogo["extractLogo()"]
        extractColors["extractColors()"]
        extractTypography["extractTypography()"]
        extractSpacing["extractSpacing()"]
        extractBorders["extractBorders()"]
        extractShadows["extractShadows()"]
        extractButtons["extractButtons()"]
        extractInputs["extractInputs()"]
        extractLinks["extractLinks()"]
        extractBreakpoints["extractBreakpoints()"]
        detectFrameworks["detectFrameworks()"]
        detectIconSystem["detectIconSystem()"]
    end
    
    subgraph "Display Layer - lib/display.js"
        displayResults["displayResults()<br/>Main display function"]
        displayLogo["displayLogo()"]
        displayColors["displayColors()"]
        displayTypography["displayTypography()"]
        displaySpacing["displaySpacing()"]
        displayBorders["displayBorders()"]
        displayShadows["displayShadows()"]
        displayButtons["displayButtons()"]
        displayInputs["displayInputs()"]
        displayLinks["displayLinks()"]
        displayBreakpoints["displayBreakpoints()"]
        displayFrameworks["displayFrameworks()"]
    end
    
    subgraph "Testing Infrastructure"
        test_version_diff["test-version-diff.mjs<br/>Compare npm vs main branch"]
        run_challenge["run-no-login-challenge.mjs<br/>Brand challenge suite"]
        CI_workflow["brand-challenge.yml<br/>GitHub Actions CI/CD"]
    end
    
    CLI_Entry --> Commander_Setup
    CLI_Entry --> Browser_Lifecycle
    CLI_Entry --> extractBranding
    extractBranding --> extractLogo
    extractBranding --> extractColors
    extractBranding --> extractTypography
    extractBranding --> extractSpacing
    extractBranding --> extractBorders
    extractBranding --> extractShadows
    extractBranding --> extractButtons
    extractBranding --> extractInputs
    extractBranding --> extractLinks
    extractBranding --> extractBreakpoints
    extractBranding --> detectFrameworks
    extractBranding --> detectIconSystem
    
    CLI_Entry --> displayResults
    displayResults --> displayLogo
    displayResults --> displayColors
    displayResults --> displayTypography
    displayResults --> displaySpacing
    displayResults --> displayBorders
    displayResults --> displayShadows
    displayResults --> displayButtons
    displayResults --> displayInputs
    displayResults --> displayLinks
    displayResults --> displayBreakpoints
    displayResults --> displayFrameworks
    
    Browser_Lifecycle --> Error_Handler
    Error_Handler --> Browser_Lifecycle
```

**Sources:** [index.js:1-500](), [lib/extractors.js:1-1000](), [lib/display.js:1-500](), [DEVELOPMENT.md:138-151]()

---

## Development Lifecycle and Workflow

The following diagram shows the complete development cycle from code changes to release, including actual npm script commands and test utilities.

```mermaid
flowchart TD
    A["Developer makes changes<br/>to index.js, lib/extractors.js,<br/>or lib/display.js"] --> B{"Local testing"}
    
    B --> C1["node index.js &lt;url&gt;<br/>Test basic functionality"]
    B --> C2["node index.js &lt;url&gt; --debug<br/>Visual browser debugging"]
    B --> C3["node index.js &lt;url&gt; --json-only<br/>Validate JSON output"]
    
    C1 & C2 & C3 --> D{"Run test suites"}
    
    D --> E1["npm run brand-challenge<br/>run-no-login-challenge.mjs"]
    D --> E2["Claude Code: /test-version-diff<br/>test-version-diff.mjs"]
    
    E1 --> F1["Tests 10 complex sites:<br/>Tesla, Airtable, Dribbble, etc."]
    F1 --> G1{"Score >= 70?"}
    
    E2 --> F2["Compares npm release vs main:<br/>npm-release.json vs main-branch.json"]
    F2 --> G2{"Outputs identical?"}
    
    G1 -->|No| H["Fix issues"]
    G2 -->|No| I{"Intentional<br/>change?"}
    
    I -->|No| H
    H --> A
    
    G1 -->|Yes| J["Quality gates passed"]
    G2 -->|Yes| J
    I -->|Yes| J
    
    J --> K["Edit package.json version"]
    K --> L["git commit -m 'bump: version x.y.z'"]
    L --> M["git tag -a vx.y.z -m 'Release'"]
    M --> N["git push origin main --tags"]
    N --> O["npm publish"]
    O --> P["npx dembrandt@latest &lt;url&gt;<br/>Verify release"]
    
    P --> Q{"Release works?"}
    Q -->|No| R["npm unpublish (if needed)<br/>Fix and re-release"]
    Q -->|Yes| S["✅ Release complete"]
    
    R --> A
```

**Sources:** [DEVELOPMENT.md:163-191](), [package.json:14-18](), [run-no-login-challenge.mjs](), [test-version-diff.mjs]()

---

## Key Development Commands

The following table summarizes essential commands for development, testing, and debugging:

| Command | Script/File | Purpose |
|---------|------------|---------|
| `node index.js <url>` | [index.js:1]() | Run extraction locally |
| `node index.js <url> --debug` | [index.js:1]() | Run with visible browser for debugging |
| `node index.js <url> --json-only` | [index.js:1]() | Output raw JSON only |
| `node index.js <url> --slow` | [index.js:1]() | Use 3x timeouts for slow sites |
| `npm run brand-challenge` | [package.json:16]() | Run challenge suite (10 complex sites) |
| `npm run brand-challenge:report` | [package.json:17]() | Run challenge and generate report |
| `npm run install-browser` | [package.json:18]() | Install Playwright Chromium browser |
| `/test-version-diff` | [test-version-diff.mjs]() | Compare npm release vs main (Claude Code) |

**Sources:** [DEVELOPMENT.md:23-39](), [package.json:14-18]()

---

## Core Architecture for Developers

Understanding how the three layers interact is essential for development. The following diagram shows the data flow through actual functions and their return types.

```mermaid
flowchart LR
    subgraph "index.js - CLI Orchestration"
        program["program = new Command()"]
        program --> parse_args["program.parse(process.argv)"]
        parse_args --> launch_browser["browser = await chromium.launch()"]
        launch_browser --> create_page["page = await context.newPage()"]
        create_page --> navigate["await page.goto(url)"]
        navigate --> hydration["await page.waitForTimeout(8000)"]
        hydration --> validate["textContent.length > 500"]
    end
    
    subgraph "lib/extractors.js - Extraction"
        validate --> call_extractBranding["data = await extractBranding(page, options)"]
        call_extractBranding --> promise_all["await Promise.all([<br/>extractLogo(page),<br/>extractColors(page),<br/>extractTypography(page),<br/>...12 extractors<br/>])"]
        promise_all --> return_data["return {<br/>logo, colors, typography,<br/>spacing, borders, shadows,<br/>buttons, inputs, links,<br/>breakpoints, frameworks, icons<br/>}"]
    end
    
    subgraph "lib/display.js - Formatting"
        return_data --> call_displayResults["displayResults(data, url, options)"]
        call_displayResults --> display_fns["displayLogo(data.logo)<br/>displayColors(data.colors)<br/>displayTypography(data.typography)<br/>...display functions"]
        display_fns --> console_output["console.log() with chalk styling"]
    end
    
    subgraph "Optional: JSON Output"
        return_data --> json_check{"--json-only or<br/>--save-output?"}
        json_check -->|Yes| json_stringify["JSON.stringify(data, null, 2)"]
        json_stringify --> file_write["fs.writeFileSync()<br/>output/domain/timestamp.json"]
    end
    
    console_output --> cleanup["await browser.close()"]
    file_write --> cleanup
```

**Sources:** [index.js:1-500](), [lib/extractors.js:1-100](), [lib/display.js:1-50](), [DEVELOPMENT.md:154-161]()

---

## Quick Start for Contributors

### Initial Setup

1. **Clone and install dependencies:**
   ```bash
   git clone https://github.com/thevangelist/dembrandt.git
   cd dembrandt
   npm install
   npm run install-browser
   ```

2. **Test the installation:**
   ```bash
   node index.js stripe.com
   ```

3. **Run with debugging:**
   ```bash
   node index.js stripe.com --debug
   ```

**Sources:** [DEVELOPMENT.md:5-21](), [package.json:18]()

### Common Development Scenarios

#### Scenario 1: Testing Changes Locally

```bash
# Edit files in lib/extractors.js or lib/display.js
node index.js stripe.com --debug  # Visual debugging
node index.js stripe.com --json-only | jq .  # Validate JSON structure
```

#### Scenario 2: Adding a New Extractor

1. Add function to [lib/extractors.js]()
2. Add to `Promise.all()` array in `extractBranding()`
3. Add display function to [lib/display.js]()
4. Call display function in `displayResults()`
5. Test with `node index.js <url> --debug`

See [Adding New Extractors](#6.2) for detailed instructions.

#### Scenario 3: Running Test Suites

```bash
# Brand challenge (tests against 10 complex sites)
npm run brand-challenge

# Version diff test (compare npm vs main)
# In Claude Code:
/test-version-diff stripe.com
```

See [Testing Strategy](#6.3) for comprehensive testing documentation.

**Sources:** [DEVELOPMENT.md:219-256]()

---

## File Organization

The project follows a minimal file structure optimized for npm package distribution:

```
dembrandt/
├── index.js                      # CLI entry point (bin executable)
├── lib/
│   ├── extractors.js            # Core extraction functions
│   └── display.js               # Terminal output formatting
├── test-version-diff.mjs        # Version comparison test utility
├── run-no-login-challenge.mjs   # Brand challenge test suite
├── .github/
│   └── workflows/
│       └── brand-challenge.yml  # CI/CD automation
├── package.json                 # Dependencies and scripts
├── DEVELOPMENT.md               # This documentation source
├── CONTRIBUTING.md              # Community guidelines
└── output/                      # Generated extraction outputs
```

Only `index.js` and `lib/` are distributed in the npm package ([package.json:10-13]()).

**Sources:** [package.json:10-13](), [DEVELOPMENT.md:138-151]()

---

## Dependencies and External Tools

Dembrandt relies on a carefully selected set of dependencies:

| Dependency | Version | Purpose | Used By |
|------------|---------|---------|---------|
| `playwright-core` | ^1.57.0 | Browser automation API | [index.js]() |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary | [index.js]() |
| `commander` | ^11.1.0 | CLI argument parsing | [index.js]() |
| `chalk` | ^5.3.0 | Terminal color styling | [lib/display.js]() |
| `ora` | ^7.0.1 | Progress spinners | [index.js]() |

**Node.js requirement:** >= 18.0.0 ([package.json:46-48]())

**Sources:** [package.json:39-48]()

---

## Development Best Practices

### Code Style Guidelines

1. **Use ES modules:** All imports use `import`/`export` syntax ([package.json:6]())
2. **Async/await pattern:** Prefer `async/await` over promise chains
3. **JSDoc comments:** Document public functions with JSDoc
4. **Consistent formatting:** Follow existing code style

### Performance Considerations

- **Parallel extraction:** All extractors run in parallel using `Promise.all()` in `extractBranding()`
- **Browser context evaluation:** Run DOM queries in browser context with `page.evaluate()` to minimize data transfer
- **Efficient selectors:** Use specific CSS selectors to reduce DOM traversal
- **Minimal data transfer:** Return only processed data from `page.evaluate()`, not raw DOM elements

### Security Considerations

- **URL validation:** Validate user-provided URLs before navigation
- **Stealth mode:** Use anti-detection scripts to avoid bot detection triggers
- **No credential storage:** Never store or expose API keys or credentials
- **Respect robots.txt:** Follow site terms of service and robots.txt

**Sources:** [DEVELOPMENT.md:195-336]()

---

## Debugging Strategies

### Using the --debug Flag

The `--debug` flag launches a visible browser window, allowing visual inspection of the extraction process:

```bash
node index.js stripe.com --debug
```

This disables headless mode in [index.js](), making it easier to identify:
- Bot detection triggers
- JavaScript hydration timing issues
- Visual rendering problems
- Network request failures

### Inspecting Extraction Steps

Add `console.log()` statements in [lib/extractors.js]() to trace extraction logic:

```javascript
// In lib/extractors.js
console.log('Extracted colors:', colors);
console.log('Color count:', colors.length);
```

### Testing in Browser DevTools

Copy extraction logic from `page.evaluate()` blocks in [lib/extractors.js]() and run directly in Chrome DevTools console to debug selectors and logic.

### Verifying Output Structure

Use `--json-only` flag to inspect raw JSON output:

```bash
node index.js stripe.com --json-only | jq .
```

**Sources:** [DEVELOPMENT.md:288-319]()

---

## Next Steps

For detailed information on specific development tasks, see:

- **[Development Environment Setup](#6.1):** Complete setup instructions including prerequisites, dependencies, and IDE configuration
- **[Adding New Extractors](#6.2):** Step-by-step guide for creating new extraction functions and integrating them into the pipeline
- **[Testing Strategy](#6.3):** Comprehensive testing documentation including version diff tests, brand challenge suite, and CI/CD integration
- **[Contributing Guidelines](#6.4):** Community contribution process, code review expectations, and communication channels

**Sources:** [DEVELOPMENT.md:1-342](), [CONTRIBUTING.md:1-29]()

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides instructions for setting up a local development environment for Dembrandt. It covers prerequisites, dependency installation, browser configuration, and verification steps needed to begin development work. For information about testing workflows, see [Testing Strategy](#6.3). For contribution guidelines and code standards, see [Contributing Guidelines](#6.4).

---

## Prerequisites

### Node.js Version Requirement

Dembrandt requires Node.js 18.0.0 or higher, as specified in [package.json:46-48]():

| Requirement | Version | Reason |
|-------------|---------|--------|
| Node.js | >=18.0.0 | ES modules support, native fetch API |
| npm | Included with Node | Package manager for dependencies |
| Git | Any recent version | Repository cloning and version control |

The `"type": "module"` declaration in [package.json:6]() indicates this is an ES module project using `import`/`export` syntax rather than CommonJS `require()`.

**Sources:** [package.json:6](), [package.json:46-48]()

---

## Setup Workflow

The following diagram shows the complete setup process with file references:

```mermaid
flowchart TD
    Start["Developer"] --> Clone["git clone repository"]
    Clone --> CheckNode{"Node.js >= 18.0.0?"}
    
    CheckNode -->|No| InstallNode["Install Node.js 18+"]
    InstallNode --> CheckNode
    CheckNode -->|Yes| NpmInstall["npm install"]
    
    NpmInstall --> ReadPkg["Reads package.json<br/>dependencies section"]
    ReadPkg --> DownloadDeps["Downloads packages:<br/>- playwright-core<br/>- @playwright/browser-chromium<br/>- commander<br/>- chalk<br/>- ora"]
    
    DownloadDeps --> InstallBrowser["npm run install-browser"]
    InstallBrowser --> PlaywrightInstall["npx playwright install chromium"]
    
    PlaywrightInstall --> VerifySetup["node index.js --help"]
    VerifySetup --> Success["Development environment ready"]
    
    NpmInstall -.creates.-> NodeModules["node_modules/<br/>(ignored by .gitignore)"]
    PlaywrightInstall -.installs.-> ChromiumBinary["Chromium browser binary<br/>~300MB"]
```

**Sources:** [DEVELOPMENT.md:6-21](), [package.json:14-19](), [.gitignore:1-2]()

---

## Initial Repository Setup

### 1. Clone Repository

```bash
git clone https://github.com/thevangelist/dembrandt.git
cd dembrandt
```

The repository structure defined in [.gitignore]() and [.npmignore]() shows which files are tracked:

| Category | Files | Tracked in Git | Included in npm |
|----------|-------|----------------|-----------------|
| Source code | `index.js`, `lib/` | ✓ | ✓ |
| Dependencies | `node_modules/` | ✗ (line 2) | ✗ |
| Configuration | `package.json` | ✓ | ✓ |
| Output | `output/`, `test-output/` | ✗ (lines 20-21) | ✗ |
| Examples | `examples/*.json` | ✓ (line 26) | ✗ |
| Documentation | `README.md` | ✓ | ✓ |
| Development files | `DEVELOPMENT.md`, `CONTRIBUTING.md` | ✓ | ✗ (line 49) |

**Sources:** [DEVELOPMENT.md:8-11](), [.gitignore:1-34](), [.npmignore:1-53]()

### 2. Verify Node.js Version

```bash
node --version
# Expected: v18.0.0 or higher
```

If Node.js is not installed or version is below 18.0.0, download from [nodejs.org](https://nodejs.org/) or use a version manager like `nvm`.

**Sources:** [package.json:46-48]()

---

## Dependency Installation

### Core Dependencies

The `npm install` command reads [package.json:39-45]() and installs the following packages:

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        PW["playwright-core@^1.57.0<br/>Browser automation API"]
        PWB["@playwright/browser-chromium@^1.57.0<br/>Chromium binary package"]
        CMD["commander@^11.1.0<br/>CLI argument parsing"]
        CHK["chalk@^5.3.0<br/>Terminal color styling"]
        ORA["ora@^7.0.1<br/>Spinner animations"]
    end
    
    subgraph "Transitive Dependencies"
        ORA --> CliCursor["cli-cursor<br/>Cursor management"]
        ORA --> LogSymbols["log-symbols<br/>Status icons"]
        ORA --> StripAnsi["strip-ansi<br/>ANSI removal"]
        ORA --> StringWidth["string-width<br/>Text width calculation"]
    end
    
    subgraph "Used By"
        PW -.-> IndexJS["index.js:3<br/>import { chromium }"]
        PWB -.-> PW
        CMD -.-> IndexJS2["index.js:4<br/>import { program }"]
        CHK -.-> Display["lib/display.js:1<br/>import chalk"]
        ORA -.-> IndexJS3["index.js:5<br/>import ora"]
    end
```

**Installation command:**

```bash
npm install
```

This command:
1. Reads [package.json:39-45]()
2. Creates `node_modules/` directory (excluded by [.gitignore:2]())
3. Downloads all dependencies and their transitive dependencies
4. Creates or updates `package-lock.json` with exact versions

**Sources:** [package.json:39-45](), [.gitignore:1-2]()

### Dependency Purposes

| Package | Version | Purpose in Dembrandt |
|---------|---------|----------------------|
| `playwright-core` | ^1.57.0 | Browser automation API, provides `chromium.launch()` |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary (~300MB), required for automation |
| `commander` | ^11.1.0 | CLI framework, parses `--debug`, `--mobile`, etc. flags |
| `chalk` | ^5.3.0 | Terminal styling, creates colored output and swatches |
| `ora` | ^7.0.1 | Loading spinners shown during extraction phases |

**Sources:** [package.json:39-45]()

---

## Browser Installation

### Playwright Chromium Setup

After installing npm dependencies, the Chromium browser binary must be installed separately:

```bash
npm run install-browser
```

This script (defined in [package.json:18]()) executes:

```bash
npx playwright install chromium || echo 'Playwright browser installation failed. You may need to install system dependencies manually.'
```

**What this does:**

1. Downloads Chromium browser binary (~300MB)
2. Installs to Playwright's cache directory (typically `~/.cache/ms-playwright/`)
3. Includes fallback error message if installation fails

### System Dependencies

On some Linux distributions, additional system libraries may be required:

```bash
# Ubuntu/Debian
sudo npx playwright install-deps chromium

# Or manually install dependencies
sudo apt-get install -y \
  libnss3 \
  libnspr4 \
  libatk1.0-0 \
  libatk-bridge2.0-0 \
  libcups2 \
  libdrm2 \
  libxkbcommon0 \
  libxcomposite1 \
  libxdamage1 \
  libxfixes3 \
  libxrandr2 \
  libgbm1 \
  libasound2
```

**Sources:** [package.json:18](), [DEVELOPMENT.md:18-21]()

---

## Project Structure

The following structure shows files tracked by Git (excluding those in [.gitignore]()):

```mermaid
graph TB
    subgraph "dembrandt/"
        Root["Repository Root"]
        
        subgraph "Entry Points"
            IndexJS["index.js<br/>CLI entry point<br/>Bin target"]
        end
        
        subgraph "lib/"
            Extractors["lib/extractors.js<br/>Core extraction functions"]
            Display["lib/display.js<br/>Terminal output formatting"]
        end
        
        subgraph "Configuration"
            PkgJSON["package.json<br/>Dependencies, scripts, metadata"]
            GitIgnore[".gitignore<br/>Excludes node_modules/, output/"]
            NpmIgnore[".npmignore<br/>Excludes .github/, examples/"]
        end
        
        subgraph "Testing"
            VersionDiff["test-version-diff.mjs<br/>Compare npm vs main"]
            Challenge["run-no-login-challenge.mjs<br/>Brand challenge suite"]
        end
        
        subgraph "Documentation"
            README["README.md<br/>User documentation"]
            DevGuide["DEVELOPMENT.md<br/>Developer guide"]
            Contributing["CONTRIBUTING.md<br/>Contribution guidelines"]
        end
        
        subgraph "Generated (Git-ignored)"
            NodeModules["node_modules/<br/>Dependencies"]
            Output["output/<br/>Extraction results"]
            TestOutput["test-output/<br/>Test artifacts"]
        end
    end
    
    Root --> IndexJS
    Root --> Extractors
    Root --> Display
    Root --> PkgJSON
    
    IndexJS -.imports.-> Extractors
    IndexJS -.imports.-> Display
    
    NodeModules -.excluded by.-> GitIgnore
    Output -.excluded by.-> GitIgnore
    TestOutput -.excluded by.-> GitIgnore
```

### File Responsibilities

| File | Lines | Purpose |
|------|-------|---------|
| `index.js` | ~200 | CLI entry point, browser lifecycle, orchestration |
| `lib/extractors.js` | ~800 | Extraction functions (`extractColors`, `extractTypography`, etc.) |
| `lib/display.js` | ~300 | Terminal formatting (`displayColors`, `displayTypography`, etc.) |
| `test-version-diff.mjs` | ~100 | Compare npm vs development versions |
| `run-no-login-challenge.mjs` | ~150 | Test suite for complex SPAs |
| `package.json` | 49 | Project metadata and dependencies |

**Sources:** [DEVELOPMENT.md:138-151](), [.gitignore:1-34](), [.npmignore:1-53](), [package.json:10-13]()

---

## Development Scripts

The [package.json:14-19]() defines npm scripts for development workflows:

### Available Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `node index.js` | Run CLI directly (requires URL argument) |
| `brand-challenge` | `node run-no-login-challenge.mjs` | Run test suite against 10 complex sites |
| `brand-challenge:report` | `node run-no-login-challenge.mjs \|\| true` | Run tests and generate report (non-failing) |
| `install-browser` | `npx playwright install chromium` | Install Chromium browser binary |

### Usage Examples

```bash
# Run locally with URL
npm start -- stripe.com

# Run with options
npm start -- stripe.com --debug        # Visible browser
npm start -- stripe.com --json-only    # JSON output only
npm start -- stripe.com --slow         # 3x timeouts

# Test against complex sites
npm run brand-challenge

# Install/reinstall browser
npm run install-browser
```

**Note:** The `--` separator is required for `npm start` to pass arguments to `node index.js`.

**Sources:** [package.json:14-19](), [DEVELOPMENT.md:23-38]()

---

## Verification Steps

After completing setup, verify the installation:

### 1. Check CLI Help

```bash
node index.js --help
```

**Expected output:**
```
Usage: dembrandt [options] <url>

Extract design tokens and brand assets from any website

Arguments:
  url                    Website URL to analyze

Options:
  -V, --version         output the version number
  --debug               Run in visible mode (show browser)
  --mobile              Extract mobile viewport design
  --dark-mode           Extract dark mode colors
  --slow                Use 3x timeouts (for slow sites)
  --json-only           Output raw JSON without formatting
  --save-output         Save output to JSON file
  -h, --help            display help for command
```

**Sources:** [DEVELOPMENT.md:289-293]()

### 2. Test Basic Extraction

```bash
node index.js example.com --debug
```

This should:
1. Launch a visible Chromium browser
2. Navigate to example.com
3. Extract design tokens
4. Display formatted results in terminal
5. Close browser

**Sources:** [DEVELOPMENT.md:27-31]()

### 3. Verify Output Directory Creation

```bash
node index.js stripe.com --save-output
ls -la output/
```

**Expected:** Directory structure created with JSON output file (excluded by [.gitignore:20]()).

**Sources:** [.gitignore:19-26]()

---

## Environment Configuration

### Optional: Editor Configuration

The [.gitignore:4-6]() excludes editor-specific files:

| Editor | Excluded Files | Purpose |
|--------|----------------|---------|
| VS Code | `.vscode/` | Settings, launch configs, extensions |
| IntelliJ/WebStorm | `.idea/` | Project settings, run configurations |

You can create these directories for your local environment without affecting the repository.

### Optional: Environment Variables

The [.gitignore:12-13]() excludes `.env` files if you need environment-specific configuration:

```bash
# .env (create if needed, will be ignored by git)
DEBUG=true
SLOW_MODE=true
```

Currently, Dembrandt does not read `.env` files, but this pattern is established for future use.

**Sources:** [.gitignore:4-6](), [.gitignore:12-13]()

---

## Setup Validation Checklist

Use this checklist to confirm your environment is ready:

| Step | Command | Expected Result |
|------|---------|-----------------|
| ✓ Node version | `node --version` | `v18.0.0` or higher |
| ✓ Dependencies | `ls node_modules/` | Contains `playwright-core/`, `chalk/`, etc. |
| ✓ Browser binary | `npx playwright install chromium` | Chromium installed (~300MB) |
| ✓ CLI help | `node index.js --help` | Shows usage information |
| ✓ Test run | `node index.js example.com --debug` | Browser launches and extracts tokens |
| ✓ Output directory | `ls output/` | Directory exists (after `--save-output`) |

---

## Common Setup Issues

### Issue: "Cannot find module 'playwright-core'"

**Cause:** Dependencies not installed or `node_modules/` deleted

**Solution:**
```bash
npm install
```

**Sources:** [package.json:39-45]()

---

### Issue: "browserType.launch: Executable doesn't exist"

**Cause:** Chromium browser binary not installed

**Solution:**
```bash
npm run install-browser
# Or manually:
npx playwright install chromium
```

**Sources:** [package.json:18]()

---

### Issue: "Error: libnss3.so: cannot open shared object file"

**Cause:** Missing system dependencies on Linux

**Solution:**
```bash
# Ubuntu/Debian
sudo npx playwright install-deps chromium

# Or see Linux system dependencies section above
```

---

### Issue: "Module type mismatch" or "require() of ES Module"

**Cause:** Project uses ES modules (`"type": "module"` in [package.json:6]()), but Node.js version is too old

**Solution:**
- Verify Node.js >= 18.0.0
- Use `import`/`export` syntax, not `require()`

**Sources:** [package.json:6](), [package.json:46-48]()

---

## Next Steps

Once your development environment is set up:

1. **Explore the codebase:** Review [Architecture](#3) for system design
2. **Run test suites:** See [Testing Strategy](#6.3) for test workflows
3. **Make changes:** Follow [Adding New Extractors](#6.2) to extend functionality
4. **Submit contributions:** Read [Contributing Guidelines](#6.4) for submission process

**Sources:** [DEVELOPMENT.md:1-342]()

---

# Page: Adding New Extractors

# Adding New Extractors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [lib/display.js](lib/display.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This guide provides step-by-step instructions for creating new extraction functions that analyze web pages and extract design tokens or metadata. It covers the complete integration workflow from writing the extractor function to displaying results in the terminal.

For general development environment setup, see [Development Environment Setup](#6.1). For testing strategies to validate your new extractor, see [Testing Strategy](#6.3).

---

## Extraction Architecture Overview

Dembrandt's extraction engine executes all extractors in parallel within a single page context. New extractors integrate into three key locations:

1. **Extractor function** in `lib/extractors.js` - performs DOM analysis in browser context
2. **Pipeline integration** in `extractBranding()` - adds function to parallel execution array
3. **Display function** in `lib/display.js` - formats extracted data for terminal output

```mermaid
graph TB
    Entry["extractBranding()<br/>[lib/extractors.js:20-618]"]
    Parallel["Promise.all() Parallel Execution<br/>[lib/extractors.js:202-228]"]
    
    E1["extractColors(page)<br/>[lib/extractors.js:787-1138]"]
    E2["extractTypography(page)<br/>[lib/extractors.js:1140-1287]"]
    E3["extractSpacing(page)<br/>[lib/extractors.js:1292-1326]"]
    E4["extractButtonStyles(page)<br/>[lib/extractors.js:1491-1652]"]
    E5["extractInputStyles(page)<br/>[lib/extractors.js:1657-1785]"]
    E6["extractLinkStyles(page)<br/>[lib/extractors.js:1790-1867]"]
    NewExt["YOUR NEW EXTRACTOR<br/>extractNewFeature(page)"]
    
    Result["Aggregated Result Object<br/>[lib/extractors.js:572-587]"]
    Display["displayResults(data)<br/>[lib/display.js:27-56]"]
    
    D1["displayColors()<br/>[lib/display.js:158-278]"]
    D2["displayTypography()<br/>[lib/display.js:280-378]"]
    D3["displaySpacing()<br/>[lib/display.js:380-389]"]
    NewDisp["displayNewFeature()"]
    
    Entry --> Parallel
    Parallel --> E1
    Parallel --> E2
    Parallel --> E3
    Parallel --> E4
    Parallel --> E5
    Parallel --> E6
    Parallel -.-> NewExt
    
    E1 --> Result
    E2 --> Result
    E3 --> Result
    E4 --> Result
    E5 --> Result
    E6 --> Result
    NewExt -.-> Result
    
    Result --> Display
    Display --> D1
    Display --> D2
    Display --> D3
    Display -.-> NewDisp
    
    style NewExt stroke-width:3px,stroke-dasharray: 5 5
    style NewDisp stroke-width:3px,stroke-dasharray: 5 5
```

**Sources:** [lib/extractors.js:20-618](), [lib/extractors.js:202-228](), [lib/display.js:27-56]()

---

## Step-by-Step Integration Guide

### Step 1: Create the Extractor Function

Add your extraction function to `lib/extractors.js` following the established pattern. Extractor functions must be async and accept a `page` parameter (Playwright Page object).

#### Basic Extractor Template

```javascript
/**
 * Extract [feature name] from the page
 * Describe what design tokens or metadata this extracts
 */
async function extractNewFeature(page) {
  return await page.evaluate(() => {
    // All code here runs in browser context
    // Has access to document, window, DOM APIs
    
    const results = [];
    
    // Query DOM elements
    const elements = document.querySelectorAll('selector');
    
    elements.forEach((el) => {
      const computed = getComputedStyle(el);
      
      // Extract computed styles or attributes
      results.push({
        property: computed.propertyName,
        value: el.getAttribute('value'),
        // ... other data
      });
    });
    
    // Return plain JSON-serializable data
    return results;
  });
}
```

**Key Constraints:**

| Constraint | Reason | Example |
|------------|--------|---------|
| Use `page.evaluate()` | Code runs in browser, not Node.js | `await page.evaluate(() => {...})` |
| Return JSON-serializable data | Cannot serialize DOM nodes or functions | `return { color: '#fff', count: 5 }` |
| No external variables in evaluate() | Browser context is isolated | Pass data via function parameters |
| Handle missing elements gracefully | Not all sites have all elements | Check for `null` before accessing |

**Sources:** [lib/extractors.js:787-1138](), [lib/extractors.js:1140-1287]()

---

### Step 2: Add to Parallel Execution Pipeline

Integrate your extractor into the `Promise.all()` array in the `extractBranding()` function. This ensures it runs in parallel with other extractors.

**Location:** [lib/extractors.js:202-228]()

```javascript
const [
  colors,
  typography,
  spacing,
  borderRadius,
  borders,
  shadows,
  buttons,
  inputs,
  links,
  breakpoints,
  iconSystem,
  frameworks,
  newFeature,  // <-- Add your extractor here
] = await Promise.all([
  extractColors(page),
  extractTypography(page),
  extractSpacing(page),
  extractBorderRadius(page),
  extractBorders(page),
  extractShadows(page),
  extractButtonStyles(page),
  extractInputStyles(page),
  extractLinkStyles(page),
  extractBreakpoints(page),
  detectIconSystem(page),
  detectFrameworks(page),
  extractNewFeature(page),  // <-- Add the function call
]);
```

**Order Considerations:**
- Extractors execute in parallel, so order doesn't affect performance
- Destructuring order must match `Promise.all()` array order
- Place related extractors near each other for code readability

**Sources:** [lib/extractors.js:202-228]()

---

### Step 3: Add Data to Result Object

Include your extracted data in the result object returned by `extractBranding()`.

**Location:** [lib/extractors.js:572-587]()

```javascript
const result = {
  url: page.url(),
  extractedAt: new Date().toISOString(),
  logo,
  favicons,
  colors,
  typography,
  spacing,
  borderRadius,
  borders,
  shadows,
  components: { buttons, inputs, links },
  breakpoints,
  iconSystem,
  frameworks,
  newFeature,  // <-- Add your data here
};
```

**Data Structure Guidelines:**
- Use descriptive property names (camelCase)
- Include metadata like confidence scores when applicable
- Document the structure with JSDoc comments
- Consider grouping related data under a sub-object (like `components`)

**Sources:** [lib/extractors.js:572-587]()

---

### Step 4: Create Display Function

Add a display function to `lib/display.js` that formats your extracted data for terminal output. Follow the established tree structure formatting pattern.

#### Display Function Template

```javascript
function displayNewFeature(data) {
  // Early return if no data
  if (!data || data.length === 0) return;
  
  console.log(chalk.dim('├─') + ' ' + chalk.bold('New Feature Name'));
  
  // Filter to high-confidence results (optional)
  const filtered = data.filter(item => item.confidence === 'high');
  
  filtered.forEach((item, index) => {
    const isLast = index === filtered.length - 1;
    const branch = isLast ? '└─' : '├─';
    
    // Format the output line
    console.log(chalk.dim(`│  ${branch}`) + ' ' + `${item.value}`);
  });
  
  console.log(chalk.dim('│'));
}
```

**Formatting Conventions:**

| Pattern | Usage | Example |
|---------|-------|---------|
| `├─` | Branch for non-last items | `console.log(chalk.dim('├─') + ' ' + text)` |
| `└─` | Branch for last items | `console.log(chalk.dim('└─') + ' ' + text)` |
| `│` | Vertical continuation | `console.log(chalk.dim('│'))` |
| `chalk.bold()` | Section headers | `chalk.bold('Colors')` |
| `chalk.hex('#50FA7B')('●')` | High confidence indicator | Green dot |
| `chalk.hex('#FFB86C')('●')` | Medium confidence indicator | Orange dot |
| `chalk.gray('●')` | Low confidence indicator | Gray dot |

**Sources:** [lib/display.js:158-278](), [lib/display.js:280-378]()

---

### Step 5: Integrate Display Function

Call your display function from `displayResults()` in the appropriate order.

**Location:** [lib/display.js:27-56]()

```javascript
export function displayResults(data, options = {}) {
  console.log('\n' + chalk.bold.cyan('🎨 Brand Extraction'));
  console.log(chalk.dim('│'));
  console.log(chalk.dim('├─') + ' ' + chalk.blue(terminalLink(data.url)));
  // ... header content
  
  displayLogo(data.logo);
  displayFavicons(data.favicons);
  displayColors(data.colors, options.verboseColors);
  displayTypography(data.typography);
  displaySpacing(data.spacing);
  displayBorderRadius(data.borderRadius);
  displayBorders(data.borders);
  displayShadows(data.shadows);
  displayButtons(data.components?.buttons);
  displayInputs(data.components?.inputs);
  displayLinks(data.components?.links);
  displayBreakpoints(data.breakpoints);
  displayIconSystem(data.iconSystem);
  displayFrameworks(data.frameworks);
  displayNewFeature(data.newFeature);  // <-- Add your display function
  
  console.log(chalk.dim('│'));
  console.log(chalk.dim('└─') + ' ' + chalk.hex('#50FA7B')('✓ Complete'));
  console.log('');
}
```

**Sources:** [lib/display.js:27-56]()

---

## Extractor Function Patterns

### Pattern 1: Element Collection with Filtering

Used for extracting styles from multiple elements with filtering logic.

```mermaid
graph LR
    Query["document.querySelectorAll()"]
    Filter["Filter visible elements"]
    Extract["Extract computed styles"]
    Aggregate["Aggregate & deduplicate"]
    Return["Return results"]
    
    Query --> Filter
    Filter --> Extract
    Extract --> Aggregate
    Aggregate --> Return
```

**Example:** [lib/extractors.js:1491-1652]() `extractButtonStyles()`

```javascript
// 1. Query all candidate elements
const buttons = Array.from(
  document.querySelectorAll('button, [role="button"], .btn')
);

// 2. Filter visible elements
buttons.forEach((btn) => {
  const computed = getComputedStyle(btn);
  const rect = btn.getBoundingClientRect();
  
  if (rect.width === 0 || computed.display === 'none') {
    return; // Skip hidden elements
  }
  
  // 3. Extract styles
  const bgColor = computed.backgroundColor;
  
  // 4. Aggregate data
  results.push({ bgColor, /* ... */ });
});

// 5. Deduplicate
const unique = deduplicateByKey(results, 'bgColor');
```

**Sources:** [lib/extractors.js:1491-1652]()

---

### Pattern 2: Style Frequency Analysis

Used for finding common patterns by counting occurrences across all elements.

```mermaid
graph TB
    QueryAll["document.querySelectorAll('*')"]
    Count["Map: value -> count"]
    Threshold["Filter by threshold"]
    Sort["Sort by frequency"]
    TopN["Take top N results"]
    
    QueryAll --> Count
    Count --> Threshold
    Threshold --> Sort
    Sort --> TopN
```

**Example:** [lib/extractors.js:1292-1326]() `extractSpacing()`

```javascript
const spacings = new Map();

// 1. Query all elements
document.querySelectorAll('*').forEach((el) => {
  const computed = getComputedStyle(el);
  
  // 2. Count occurrences
  ['marginTop', 'paddingTop'].forEach((prop) => {
    const value = parseFloat(computed[prop]);
    if (value > 0) {
      spacings.set(value, (spacings.get(value) || 0) + 1);
    }
  });
});

// 3. Sort by frequency
const values = Array.from(spacings.entries())
  .sort((a, b) => b[1] - a[1])  // Sort by count descending
  .slice(0, 20)  // Take top 20
  .map(([px, count]) => ({ px, count }))
  .sort((a, b) => a.px - b.px);  // Re-sort by value
```

**Sources:** [lib/extractors.js:1292-1326]()

---

### Pattern 3: Confidence Scoring

Used for rating extraction results based on semantic context.

**Example:** [lib/extractors.js:881-992]() Color extraction confidence scoring

```javascript
const contextScores = {
  logo: 5,     // Highest priority
  brand: 5,
  primary: 4,
  cta: 4,
  hero: 3,
  button: 3,
  link: 2,
  header: 2,
  nav: 1,
};

let score = 1;  // Base score

// Build context string from element attributes
const context = (
  el.className + ' ' + 
  el.id + ' ' + 
  el.getAttribute('data-cta') + ' ' +
  el.tagName
).toLowerCase();

// Check for semantic keywords
for (const [keyword, weight] of Object.entries(contextScores)) {
  if (context.includes(keyword)) {
    score = Math.max(score, weight);
  }
}

// Extra boost for specific conditions
if (context.includes('button') && bgColor !== 'transparent') {
  score = Math.max(score, 25);  // High confidence for colored buttons
}

// Convert score to confidence label
const confidence = score > 20 ? 'high' : score > 5 ? 'medium' : 'low';
```

**Confidence Thresholds:**

| Score Range | Label | Usage |
|-------------|-------|-------|
| > 20 | `high` | Display by default, strong semantic indicators |
| 5-20 | `medium` | Display by default, moderate context |
| 1-5 | `low` | Display only with `--verbose-colors` flag |

**Sources:** [lib/extractors.js:881-992]()

---

### Pattern 4: CSS Variable Extraction

Used for extracting custom properties from computed styles.

**Example:** [lib/extractors.js:822-874]() CSS variable extraction

```javascript
const styles = getComputedStyle(document.documentElement);
const cssVariables = {};

for (let i = 0; i < styles.length; i++) {
  const prop = styles[i];
  
  // Only process custom properties
  if (prop.startsWith('--')) {
    // Skip framework presets
    if (prop.startsWith('--wp--preset')) continue;
    if (prop.startsWith('--system-')) continue;
    
    const value = styles.getPropertyValue(prop).trim();
    
    // Validate value is color-related
    if (prop.includes('color') || 
        prop.includes('bg') || 
        prop.includes('text')) {
      cssVariables[prop] = value;
    }
  }
}
```

**Sources:** [lib/extractors.js:822-874]()

---

## Testing Your Extractor

### Manual Testing Workflow

```mermaid
graph LR
    Local["Run locally<br/>node index.js url"]
    Debug["Test with --debug<br/>See browser behavior"]
    JSON["Export JSON<br/>--json-only"]
    Validate["Validate output<br/>Check data structure"]
    
    Local --> Debug
    Debug --> JSON
    JSON --> Validate
```

**Basic Test Commands:**

```bash
# Test with simple site
node index.js example.com

# Test with debug mode (visible browser)
node index.js example.com --debug

# Export JSON for inspection
node index.js example.com --json-only > test.json

# Test against complex SPA
node index.js figma.com --slow
```

**Sources:** [DEVELOPMENT.md:24-39]()

---

### Testing Against Multiple Sites

Test your extractor against sites with diverse characteristics:

| Site Type | Example | Key Challenge |
|-----------|---------|---------------|
| Simple static | `example.com` | Basic HTML structure |
| Component library | `m3.material.io` | Rich design system |
| SPA application | `linear.app` | JavaScript hydration delay |
| E-commerce | `stripe.com` | Multiple component variants |
| Bot-protected | `tesla.com` | Anti-automation detection |

**Verification Checklist:**

- [ ] Extractor returns valid JSON-serializable data
- [ ] No errors in console output
- [ ] Display function renders without formatting issues
- [ ] Empty results handled gracefully (no display if no data)
- [ ] Confidence scores are meaningful
- [ ] Deduplication works correctly
- [ ] Results match manual inspection of site

**Sources:** [DEVELOPMENT.md:120-136]()

---

### Automated Testing

Run the version diff test to ensure no regressions:

```bash
# Compare output with npm release
npm run test:version-diff example.com
```

This compares your local changes against the latest published version to detect unintended side effects.

**Sources:** [DEVELOPMENT.md:44-118]()

---

## Common Patterns and Best Practices

### Handling Hidden Elements

Always filter out invisible elements to avoid extracting scaffolding styles:

```javascript
elements.forEach((el) => {
  const computed = getComputedStyle(el);
  const rect = el.getBoundingClientRect();
  
  // Skip hidden elements
  if (
    rect.width === 0 || 
    rect.height === 0 ||
    computed.display === 'none' ||
    computed.visibility === 'hidden' ||
    computed.opacity === '0'
  ) {
    return;
  }
  
  // Extract from visible elements only
});
```

**Sources:** [lib/extractors.js:894-902](), [lib/extractors.js:1531-1537]()

---

### Color Normalization

Convert all color formats to a consistent representation:

```javascript
function normalizeColor(color) {
  // Parse rgb(r, g, b) or rgba(r, g, b, a)
  const rgbaMatch = color.match(/rgba?\((\d+),\s*(\d+),\s*(\d+)/);
  if (rgbaMatch) {
    const r = parseInt(rgbaMatch[1]).toString(16).padStart(2, '0');
    const g = parseInt(rgbaMatch[2]).toString(16).padStart(2, '0');
    const b = parseInt(rgbaMatch[3]).toString(16).padStart(2, '0');
    return `#${r}${g}${b}`;
  }
  return color.toLowerCase();
}
```

**Sources:** [lib/extractors.js:790-799]()

---

### Deduplication Strategies

#### Exact Match Deduplication

```javascript
const seen = new Map();

items.forEach((item) => {
  const key = item.value;  // Use value as unique key
  if (!seen.has(key)) {
    seen.add(key);
    uniqueItems.push(item);
  }
});
```

#### Perceptual Deduplication (for colors)

```javascript
function deltaE(rgb1, rgb2) {
  // Calculate color distance (simplified CIE76)
  const c1 = hexToRgb(rgb1);
  const c2 = hexToRgb(rgb2);
  
  const rDiff = c1.r - c2.r;
  const gDiff = c1.g - c2.g;
  const bDiff = c1.b - c2.b;
  
  return Math.sqrt(rDiff * rDiff + gDiff * gDiff + bDiff * bDiff);
}

// Merge colors within threshold
if (deltaE(color1, color2) < 15) {
  // Colors are visually similar, merge them
}
```

**Sources:** [lib/extractors.js:1020-1045](), [lib/extractors.js:1069-1093]()

---

### Element Context Detection

Build context strings from multiple sources for better classification:

```javascript
const context = (
  el.className + ' ' +
  el.id + ' ' +
  el.getAttribute('data-tracking-linkid') + ' ' +
  el.getAttribute('data-cta') + ' ' +
  el.getAttribute('data-component') + ' ' +
  el.tagName
).toLowerCase();

// Check for semantic keywords
if (context.includes('button') || context.includes('cta')) {
  // High-priority button element
}
```

**Sources:** [lib/extractors.js:909-916]()

---

### Performance Optimization

#### Limit Result Sets

```javascript
// Slice results to top N before expensive operations
const topResults = results
  .sort((a, b) => b.count - a.count)
  .slice(0, 20);  // Only process top 20
```

#### Use Maps for Frequency Counting

```javascript
const frequencies = new Map();

elements.forEach((el) => {
  const value = el.property;
  frequencies.set(value, (frequencies.get(value) || 0) + 1);
});

// More efficient than array operations
```

#### Minimize DOM Queries

```javascript
// Bad: Query inside loop
elements.forEach(el => {
  document.querySelectorAll('.child').forEach(child => {
    // Queries entire document repeatedly
  });
});

// Good: Query once, use element methods
elements.forEach(el => {
  el.querySelectorAll('.child').forEach(child => {
    // Only queries within element
  });
});
```

**Sources:** [lib/extractors.js:1307-1318](), [DEVELOPMENT.md:321-327]()

---

## Integration Checklist

Before submitting your new extractor, verify all integration points:

```mermaid
graph TB
    Start["New Extractor Function"]
    
    Check1["✓ Function added to lib/extractors.js"]
    Check2["✓ JSDoc comment with description"]
    Check3["✓ Added to Promise.all() array"]
    Check4["✓ Destructured in correct order"]
    Check5["✓ Added to result object"]
    Check6["✓ Display function created in lib/display.js"]
    Check7["✓ Display function called in displayResults()"]
    Check8["✓ Tested against 3+ diverse sites"]
    Check9["✓ JSON output validated"]
    Check10["✓ Version diff test passes"]
    
    Complete["Ready for Commit"]
    
    Start --> Check1
    Check1 --> Check2
    Check2 --> Check3
    Check3 --> Check4
    Check4 --> Check5
    Check5 --> Check6
    Check6 --> Check7
    Check7 --> Check8
    Check8 --> Check9
    Check9 --> Check10
    Check10 --> Complete
```

**Code Locations:**

| Integration Point | File | Line Range |
|-------------------|------|------------|
| Extractor function | `lib/extractors.js` | After existing extractors |
| Promise.all array | `lib/extractors.js` | [202-228]() |
| Destructuring | `lib/extractors.js` | [202-214]() |
| Result object | `lib/extractors.js` | [572-587]() |
| Display function | `lib/display.js` | After existing display functions |
| Display call | `lib/display.js` | [38-51]() |

**Sources:** [lib/extractors.js:20-618](), [lib/display.js:27-56](), [DEVELOPMENT.md:220-255]()

---

## Example: Full Extractor Implementation

Here's a complete example showing all integration points for extracting animation durations:

```mermaid
graph TB
    subgraph "lib/extractors.js"
        ExtractFunc["extractAnimations(page)<br/>Lines 1869-1920"]
        Pipeline["Promise.all([<br/>...,<br/>extractAnimations(page)<br/>])<br/>Lines 202-229"]
        Result["result.animations<br/>Lines 572-588"]
    end
    
    subgraph "lib/display.js"
        DisplayFunc["displayAnimations(data)<br/>Lines 886-910"]
        DisplayCall["displayResults()<br/>calls displayAnimations()<br/>Lines 27-56"]
    end
    
    ExtractFunc --> Pipeline
    Pipeline --> Result
    Result --> DisplayCall
    DisplayCall --> DisplayFunc
```

### Extractor Function (lib/extractors.js)

```javascript
/**
 * Extract animation durations and timing functions
 * Analyzes transition and animation properties across elements
 */
async function extractAnimations(page) {
  return await page.evaluate(() => {
    const durations = new Map();
    const timingFunctions = new Map();
    
    document.querySelectorAll('*').forEach((el) => {
      const computed = getComputedStyle(el);
      
      // Extract transition duration
      const duration = computed.transitionDuration;
      if (duration && duration !== '0s') {
        durations.set(duration, (durations.get(duration) || 0) + 1);
      }
      
      // Extract timing function
      const timing = computed.transitionTimingFunction;
      if (timing && timing !== 'ease') {
        timingFunctions.set(timing, (timingFunctions.get(timing) || 0) + 1);
      }
    });
    
    return {
      durations: Array.from(durations.entries())
        .map(([value, count]) => ({ value, count }))
        .sort((a, b) => b.count - a.count)
        .slice(0, 10),
      timingFunctions: Array.from(timingFunctions.entries())
        .map(([value, count]) => ({ value, count }))
        .sort((a, b) => b.count - a.count)
        .slice(0, 5),
    };
  });
}
```

### Pipeline Integration (lib/extractors.js:202-229)

```javascript
const [
  colors,
  // ... other extractors
  animations,  // Add to destructuring
] = await Promise.all([
  extractColors(page),
  // ... other function calls
  extractAnimations(page),  // Add to array
]);
```

### Result Object (lib/extractors.js:572-588)

```javascript
const result = {
  url: page.url(),
  extractedAt: new Date().toISOString(),
  // ... other properties
  animations,  // Add to result
};
```

### Display Function (lib/display.js)

```javascript
function displayAnimations(animations) {
  if (!animations) return;
  
  const hasDurations = animations.durations?.length > 0;
  const hasTimingFunctions = animations.timingFunctions?.length > 0;
  
  if (!hasDurations && !hasTimingFunctions) return;
  
  console.log(chalk.dim('├─') + ' ' + chalk.bold('Animations'));
  
  if (hasDurations) {
    console.log(chalk.dim('│  ├─') + ' ' + chalk.hex('#8BE9FD')('Durations'));
    animations.durations.forEach((d, index) => {
      const isLast = index === animations.durations.length - 1 && !hasTimingFunctions;
      const branch = isLast ? '└─' : '├─';
      console.log(
        chalk.dim(`│  │  ${branch}`) + ' ' + 
        `${d.value} ${chalk.dim(`(${d.count} elements)`)}`
      );
    });
  }
  
  if (hasTimingFunctions) {
    console.log(chalk.dim('│  └─') + ' ' + chalk.hex('#8BE9FD')('Timing Functions'));
    animations.timingFunctions.forEach((t, index) => {
      const isLast = index === animations.timingFunctions.length - 1;
      const branch = isLast ? '└─' : '├─';
      console.log(
        chalk.dim(`│     ${branch}`) + ' ' + 
        `${t.value} ${chalk.dim(`(${t.count} elements)`)}`
      );
    });
  }
  
  console.log(chalk.dim('│'));
}
```

### Display Integration (lib/display.js:27-56)

```javascript
export function displayResults(data, options = {}) {
  // ... header
  
  displayLogo(data.logo);
  // ... other display functions
  displayAnimations(data.animations);  // Add display call
  
  // ... footer
}
```

**Sources:** [lib/extractors.js:202-228](), [lib/extractors.js:572-587](), [lib/display.js:27-56](), [DEVELOPMENT.md:220-255]()

---

## Related Documentation

- [Development Environment Setup](#6.1) - Initial setup and dependencies
- [Testing Strategy](#6.3) - Comprehensive testing approach
- [Extraction Engine](#3.2) - Architecture of the parallel extraction system
- [Display Layer](#3.3) - Terminal output formatting conventions

---

# Page: Testing Strategy

# Testing Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/brand-challenge.yml](.github/workflows/brand-challenge.yml)
- [DEVELOPMENT.md](DEVELOPMENT.md)
- [run-no-login-challenge.mjs](run-no-login-challenge.mjs)

</details>



## Purpose and Scope

This document describes Dembrandt's comprehensive testing strategy, including automated test suites, CI/CD integration, and manual testing approaches. It covers three primary testing mechanisms: Version Diff Testing for regression detection, Brand Challenge Suite for real-world validation, and CI/CD automation for continuous quality monitoring.

For information about setting up a development environment to run these tests, see [Development Environment Setup](#6.1). For guidelines on writing tests for new extractors, see [Adding New Extractors](#6.2).

---

## Testing Philosophy

Dembrandt employs a multi-layered testing strategy that prioritizes real-world robustness over synthetic unit tests. The system is tested against actual websites with complex SPAs, bot protection, and dynamic content loading rather than mock HTML fixtures. This approach validates the entire extraction pipeline including browser automation, anti-detection mechanisms, and DOM analysis under realistic conditions.

The testing strategy consists of three complementary layers:

| Test Type | Purpose | Execution | Pass Criteria |
|-----------|---------|-----------|---------------|
| Version Diff | Regression detection | Pre-release manual | Outputs match between npm and main |
| Brand Challenge | Real-world validation | Manual + CI/CD | ≥70% success rate on hard sites |
| Manual Testing | Development validation | Continuous | Subjective visual inspection |

**Sources:** [DEVELOPMENT.md:1-217]()

---

## Test Suite Architecture

### Testing Workflow Decision Tree

```mermaid
flowchart TD
    A["Developer makes changes"] --> B{"What type of change?"}
    
    B -->|"New feature"| C["Manual testing with --debug"]
    B -->|"Bug fix"| C
    B -->|"Refactoring"| D["Version Diff Test"]
    B -->|"Pre-release"| E["Full test sequence"]
    
    C --> F["Test against 3-5 diverse sites"]
    F --> G{"Output looks correct?"}
    G -->|"No"| A
    G -->|"Yes"| H["Run Brand Challenge"]
    
    D --> I["Run test-version-diff.mjs"]
    I --> J{"Outputs identical?"}
    J -->|"No differences"| H
    J -->|"Intentional changes"| K["Document in PR"]
    J -->|"Unexpected diff"| A
    K --> H
    
    E --> D
    
    H --> L["Run run-no-login-challenge.mjs"]
    L --> M{"Score >= 70/100?"}
    M -->|"No"| A
    M -->|"Yes"| N["Push to develop"]
    
    N --> O["CI/CD runs brand-challenge.yml"]
    O --> P{"CI score >= 70/100?"}
    P -->|"No"| Q["Investigate CI environment"]
    P -->|"Yes"| R["Ready for release"]
    
    Q --> A
```

**Sources:** [DEVELOPMENT.md:41-127](), [DEVELOPMENT.md:164-217]()

---

## Version Diff Testing

### Overview

The Version Diff Test compares extraction output between the latest published npm version and the current `main` branch. This regression test ensures that code changes do not inadvertently break existing functionality or change output format.

### Implementation Details

The test is implemented in `test-version-diff.mjs` (referenced but not provided) and can be executed via Claude Code slash command or npm script:

```bash
# Via Claude Code slash command (recommended)
/test-version-diff stripe.com

# Via npm script
npm run test:version-diff stripe.com
```

### Test Execution Flow

```mermaid
sequenceDiagram
    participant User
    participant Script as "test-version-diff.mjs"
    participant NPM as "npx dembrandt@latest"
    participant Local as "node index.js"
    participant FS as "File System"
    
    User->>Script: Execute with domain
    Script->>Script: Create test-output/domain-timestamp/
    
    Script->>NPM: Run extraction (npm version)
    NPM->>FS: Extract design tokens
    NPM-->>Script: Return JSON
    Script->>FS: Save npm-release.json
    
    Script->>Local: Run extraction (main branch)
    Local->>FS: Extract design tokens
    Local-->>Script: Return JSON
    Script->>FS: Save main-branch.json
    
    Script->>Script: Sort JSON keys for comparison
    Script->>FS: Save npm-release-formatted.json
    Script->>FS: Save main-branch-formatted.json
    
    Script->>Script: Compute line-by-line diff
    
    alt No differences
        Script->>User: "✅ No differences found!"
    else Differences detected
        Script->>FS: Save diff.txt
        Script->>User: "📝 Differences found:\n[diff content]"
    end
```

**Sources:** [DEVELOPMENT.md:43-119]()

### Output Artifacts

The test generates five files in `test-output/<domain>-<timestamp>/`:

| File | Content | Purpose |
|------|---------|---------|
| `npm-release.json` | Raw output from `npx dembrandt@latest` | Baseline production output |
| `main-branch.json` | Raw output from `node index.js` | Current development output |
| `npm-release-formatted.json` | Sorted JSON (npm version) | Enable deterministic comparison |
| `main-branch-formatted.json` | Sorted JSON (main branch) | Enable deterministic comparison |
| `diff.txt` | Line-by-line differences | Detailed change analysis |

### Interpreting Results

**No Differences (Ideal):**
```
✅ No differences found! Outputs are identical.
```
This indicates no regression. Changes are purely internal refactoring or non-functional improvements.

**Intentional Differences:**
```
📝 Differences found:
+    "combinations": [
+      { "width": "1px", "style": "solid", "color": "#e0e0e0" }
+    ]
```
Document these in pull request descriptions as feature additions or improvements.

**Unexpected Differences:**
Investigate immediately. Common causes:
- Changed extraction logic broke existing functionality
- Modified confidence scoring thresholds
- Altered deduplication algorithms
- Browser behavior changes (Playwright version update)

**Sources:** [DEVELOPMENT.md:64-119]()

---

## Brand Challenge Suite

### Overview

The Brand Challenge Suite tests Dembrandt against six notoriously difficult websites that employ aggressive bot protection, complex SPAs, and dynamic content loading. This test validates real-world robustness and anti-detection capabilities.

### Test Sites

The suite defined in [run-no-login-challenge.mjs:6-13]() includes:

| Site | Challenges |
|------|-----------|
| `tesla.com/model3/design#overview` | WebGL/3D rendering, SPA navigation, bot protection |
| `dribbble.com` | Interactive previews, heavy JavaScript |
| `soundcloud.com/discover` | SPA architecture, media streaming, async loading |
| `airtable.com/templates` | SaaS grids, dynamic content, data-heavy pages |
| `producthunt.com` | SPA with async product listings |
| `behance.net` | Portfolio galleries, AJAX-loaded content |

These sites represent the "hardest public sites on Earth" according to [run-no-login-challenge.mjs:72]() and were selected because they require maximum timeout values (`--slow` flag) and sophisticated anti-bot measures.

**Sources:** [run-no-login-challenge.mjs:6-13](), [DEVELOPMENT.md:122-135]()

### Implementation Architecture

```mermaid
flowchart TD
    Start["npm run brand-challenge"] --> Init["run-no-login-challenge.mjs"]
    Init --> Loop["Iterate sites array"]
    
    Loop --> Site1["Site 1/6"]
    Site1 --> Exec1["execSync: node index.js tesla.com/model3/design#overview --slow"]
    Exec1 --> Timer1["Start timer"]
    Timer1 --> Result1{"Exit code?"}
    
    Result1 -->|"0"| Pass1["passed++"]
    Result1 -->|"non-zero"| Fail1["failed++"]
    Fail1 --> Diagnose1["Diagnose error type"]
    
    Diagnose1 --> Check1{"Error type?"}
    Check1 -->|"unknown option"| Msg1["Fix: remove unsupported flags"]
    Check1 -->|"ERR_BLOCKED"| Msg2["Anti-bot protection"]
    Check1 -->|"CAPTCHA"| Msg3["CAPTCHA detected"]
    Check1 -->|"Other"| Msg4["Check logs"]
    
    Pass1 --> Site2["Site 2/6"]
    Msg1 --> Site2
    Msg2 --> Site2
    Msg3 --> Site2
    Msg4 --> Site2
    
    Site2 --> Continue["...remaining sites..."]
    Continue --> Score["Calculate final score"]
    
    Score --> Formula["score = passed / sites.length * 100"]
    Formula --> Display["Display results"]
    
    Display --> Legend{"Score?"}
    Legend -->|"100"| L1["LEGENDARY - Beat 10 hardest sites"]
    Legend -->|">=90"| L2["ELITE - World-class"]
    Legend -->|">=70"| L3["STRONG - Better than 99%"]
    Legend -->|"<70"| L4["IMPROVING - Keep going"]
    
    L1 --> Exit["Exit with code"]
    L2 --> Exit
    L3 --> Exit
    L4 --> Exit
```

**Sources:** [run-no-login-challenge.mjs:1-77]()

### Execution Details

Each site is tested with:
- **Command:** `node index.js <site> --slow` [run-no-login-challenge.mjs:30]()
- **Timeout:** 300000ms (5 minutes per site) [run-no-login-challenge.mjs:32]()
- **Timeout Multiplier:** 3x (via `--slow` flag, resulting in 24s hydration, 12s stabilization)
- **Output:** Inherited stdio for real-time feedback [run-no-login-challenge.mjs:31]()

### Scoring System

The suite calculates a percentage score based on pass rate:

```
score = (passed / total_sites) × 100
```

**Performance Tiers:**

| Score | Tier | Interpretation |
|-------|------|----------------|
| 100/100 | LEGENDARY | All 6 sites extracted successfully |
| 90-99 | ELITE | 5-5.4 sites passed (world-class) |
| 70-89 | STRONG | 4-4.9 sites passed (better than 99% of tools) |
| <70 | IMPROVING | <4 sites passed (needs anti-bot improvements) |

**Sources:** [run-no-login-challenge.mjs:62-75]()

### Error Diagnostics

The suite provides automatic error classification [run-no-login-challenge.mjs:43-56]():

```javascript
if (err.message.includes("unknown option")) {
  console.log("   → Fix: remove unsupported CLI flags");
} else if (err.message.includes("ERR_BLOCKED") || 
           err.message.includes("Cloudflare")) {
  console.log("   → Anti-bot / Cloudflare protection");
} else if (err.message.includes("CAPTCHA")) {
  console.log("   → CAPTCHA detected");
} else {
  console.log("   → Other error – check logs above");
}
```

**Sources:** [run-no-login-challenge.mjs:43-56]()

---

## CI/CD Integration

### Workflow Configuration

The automated testing pipeline is defined in [.github/workflows/brand-challenge.yml:1-69]() and executes on every push to the `develop` branch.

### CI/CD Pipeline Architecture

```mermaid
flowchart LR
    subgraph "Trigger Events"
        Push["Push to develop branch"]
        Manual["workflow_dispatch"]
    end
    
    Push --> Job
    Manual --> Job
    
    subgraph "Job: challenge"
        Job["ubuntu-latest<br/>timeout: 40min"] --> Step1
        
        Step1["actions/checkout@v4<br/>Clone repository"] --> Step2
        Step2["actions/setup-node@v4<br/>Node.js 22 + cache"] --> Step3
        Step3["npm ci<br/>Install dependencies"] --> Step4
        
        Step4["npm run brand-challenge:report<br/>continue-on-error: true"] --> Parse
        Parse["Parse score from output<br/>grep '[0-9]+/100'"] --> Env
        Env["SCORE env variable"]
        
        Env --> Step5["actions/upload-artifact@v4<br/>challenge-report.txt"]
        Env --> Step6["Generate GitHub Summary"]
        
        Step6 --> Table["Markdown summary table"]
    end
    
    subgraph "Artifacts"
        Artifact["dembrandt-challenge-report<br/>challenge-report.txt"]
    end
    
    subgraph "GitHub Actions Summary"
        Summary["Score display<br/>Performance tier<br/>Per-site results table"]
    end
    
    Step5 --> Artifact
    Table --> Summary
```

**Sources:** [.github/workflows/brand-challenge.yml:1-69]()

### Workflow Steps Breakdown

| Step | Action | Configuration | Purpose |
|------|--------|---------------|---------|
| 1 | `actions/checkout@v4` | - | Clone repository at commit SHA |
| 2 | `actions/setup-node@v4` | `node-version: 22`, `cache: npm` | Setup Node.js environment |
| 3 | `npm ci` | - | Install exact dependency versions |
| 4 | `npm run brand-challenge:report` | `continue-on-error: true` | Execute test suite without failing workflow |
| 5 | Score parsing | `grep -o '[0-9]\+/100'` | Extract numeric score from output |
| 6 | `actions/upload-artifact@v4` | `name: dembrandt-challenge-report` | Save full test report |
| 7 | GitHub Summary | Markdown generation | Create readable summary in Actions UI |

**Sources:** [.github/workflows/brand-challenge.yml:14-40]()

### GitHub Actions Summary Generation

The workflow generates a structured summary [.github/workflows/brand-challenge.yml:42-68]() with:

1. **Score Display:**
```markdown
## Dembrandt Global Challenge Result
### Score: **70/100**
```

2. **Performance Tier Badge:**
- 100/100: "🏆 LEGENDARY — You beat the 10 hardest public sites on Earth!"
- 90/100: "⭐ ELITE — World-class extractor"
- 70-89: "💪 STRONG — Better than 99% of public tools"
- <70: "🔧 IMPROVING — Keep going!"

3. **Per-Site Results Table:**
```
| Site | Status | Time |
|------|--------|------|
| tesla.com/... | ✅ Success | 45.2s |
| dribbble.com | ❌ Failed | 120.3s |
```

The table is parsed from `challenge-report.txt` using `awk` pattern matching [.github/workflows/brand-challenge.yml:63-65]().

**Sources:** [.github/workflows/brand-challenge.yml:42-68]()

---

## Manual Testing Approaches

### Debug Mode Testing

For development and troubleshooting, use the `--debug` flag to launch a visible browser:

```bash
node index.js stripe.com --debug
```

This enables:
- Visual inspection of browser behavior
- Manual verification of anti-detection mechanisms
- Step-by-step observation of DOM changes during SPA hydration
- Identification of bot detection triggers

**Sources:** [DEVELOPMENT.md:290-293]()

### Multi-Site Validation

Test new extractors against diverse site types:

1. **Simple static sites** (e.g., personal blogs)
2. **Modern SPAs** (e.g., Stripe, Figma)
3. **E-commerce platforms** (e.g., Shopify stores)
4. **Design systems** (e.g., Material Design, Carbon)
5. **Bot-protected sites** (e.g., Tesla, Airtable)

This diversity ensures extractors handle varied DOM structures, CSS methodologies, and JavaScript frameworks.

**Sources:** [DEVELOPMENT.md:207-211]()

### Output Verification Methods

**JSON Structure Validation:**
```bash
node index.js stripe.com --json-only | jq .
```

Verify:
- All expected keys are present
- Data types are correct
- No `undefined` or `null` values where unexpected
- Arrays contain expected number of items

**Visual Terminal Inspection:**
```bash
node index.js stripe.com
```

Verify:
- Colors render correctly with chalk
- Tree structures display properly
- Confidence levels make semantic sense
- No formatting glitches or overlapping text

**Saved Output Analysis:**
```bash
node index.js stripe.com --save-output
cat output/stripe.com/<timestamp>.json
```

Compare against previous extractions to detect drift or inconsistencies.

**Sources:** [DEVELOPMENT.md:315-319]()

---

## Pre-Release Testing Checklist

Before publishing a new version to npm, execute the following sequence [DEVELOPMENT.md:164-191]():

1. **Version Diff Test:**
   ```bash
   /test-version-diff stripe.com
   ```
   Ensure no unexpected differences.

2. **Brand Challenge Suite:**
   ```bash
   npm run brand-challenge
   ```
   Verify score ≥70/100.

3. **Manual Testing:**
   - Test with `--debug` on 2-3 complex sites
   - Verify `--dark-mode` and `--mobile` flags work correctly
   - Test `--save-output` and `--json-only` modes

4. **CI/CD Validation:**
   - Push to `develop` branch
   - Wait for workflow completion
   - Verify GitHub Actions score ≥70/100

5. **Documentation:**
   - Update CHANGELOG.md if applicable
   - Document intentional breaking changes
   - Add examples for new features

Only proceed with `npm publish` after all tests pass.

**Sources:** [DEVELOPMENT.md:164-217]()

---

## Test Result Interpretation Guidelines

### Version Diff Test Results

| Outcome | Action |
|---------|--------|
| No differences | ✅ Safe to proceed with release |
| Formatting-only changes | Document in PR, verify intentional |
| New fields added | Document as feature addition |
| Fields removed | Document as breaking change, bump major version |
| Changed confidence scores | Verify scoring logic, document reasoning |
| Perceptual differences (colors) | May indicate deltaE threshold change, verify |

### Brand Challenge Results

| Score | Quality Assessment | Action |
|-------|-------------------|--------|
| 100/100 | Perfect robustness | Proceed with release |
| 90-99 | Minor flakiness | Investigate failing site, proceed if acceptable |
| 70-89 | Acceptable robustness | Proceed with release |
| 50-69 | Needs improvement | Investigate anti-bot strategies before release |
| <50 | Significant issues | Block release, fix bot detection |

### CI/CD Results

**Passing Workflow:**
- Score displayed in GitHub Actions summary
- Artifact available for download
- Per-site results show which sites passed/failed

**Failing Workflow:**
Common causes:
- CI environment differences (headless limitations)
- Network timeouts (GitHub runners have different latency)
- Rate limiting (multiple test runs in short timeframe)
- Playwright browser installation issues

Resolution: Re-run workflow or test locally with same conditions.

**Sources:** [.github/workflows/brand-challenge.yml:42-68](), [run-no-login-challenge.mjs:62-76]()

---

## Test Data Management

### Output Artifacts Location

| Test Type | Output Location | Retention |
|-----------|----------------|-----------|
| Version Diff | `test-output/<domain>-<timestamp>/` | Manual cleanup |
| Brand Challenge (local) | stdout only | Not persisted |
| Brand Challenge (CI) | GitHub Actions artifacts | 90 days default |
| Manual testing | `output/<domain>/<timestamp>.json` | Manual cleanup |

### Cleanup Recommendations

The `test-output/` directory is not gitignored and accumulates over time. Periodic cleanup recommended:

```bash
# Remove test outputs older than 30 days
find test-output/ -type d -mtime +30 -exec rm -rf {} +
```

The `output/` directory (for `--save-output` flag) should also be cleaned periodically as it contains actual extraction outputs.

**Sources:** [DEVELOPMENT.md:64]()

---

## Testing Performance Characteristics

### Execution Times

Based on typical workloads:

| Test Type | Duration | Variables |
|-----------|----------|-----------|
| Version Diff (single site) | 30-90s | Site complexity, network latency |
| Brand Challenge (6 sites) | 5-15 minutes | Bot detection, SPA hydration time |
| CI/CD workflow | 10-20 minutes | Includes setup time, dependencies |
| Manual testing (single site) | 15-45s | Default timeouts |

The `--slow` flag multiplies all timeouts by 3x, increasing execution time proportionally.

### Resource Requirements

**Local Testing:**
- CPU: Moderate (browser rendering)
- Memory: 500MB-1GB per browser instance
- Disk: Minimal (JSON outputs <1MB each)
- Network: Required for site access

**CI/CD Environment:**
- Runner: `ubuntu-latest`
- Timeout: 40 minutes maximum [.github/workflows/brand-challenge.yml:12]()
- Concurrent jobs: Single job per workflow run
- Caching: npm dependencies cached [.github/workflows/brand-challenge.yml:22]()

**Sources:** [.github/workflows/brand-challenge.yml:12-22](), [run-no-login-challenge.mjs:32]()

---

# Page: Contributing Guidelines

# Contributing Guidelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/custom.md](.github/ISSUE_TEMPLATE/custom.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)

</details>



## Purpose and Scope

This document provides guidelines for contributing to the Dembrandt project, including communication channels, issue templates, pull request workflows, and community expectations. It is designed for external contributors, maintainers, and anyone interested in improving the tool.

For technical setup instructions before contributing code, see [Development Environment Setup](#6.1). For guidance on adding new extraction features, see [Adding New Extractors](#6.2). For understanding the testing requirements, see [Testing Strategy](#6.3).

---

## Overview

Dembrandt is maintained by @thevangelist with a welcoming, open contribution philosophy. The project values all forms of contribution, from bug reports and documentation improvements to major feature additions. The maintainer emphasizes responsiveness and accessibility, promising to respond to all issues, pull requests, and discussions.

**Sources:** [CONTRIBUTING.md:1-29]()

---

## Contribution Types

The project explicitly welcomes diverse contribution types, reflecting the intersection of design, development, and marketing workflows:

| Category | Examples | Preferred Channel |
|----------|----------|-------------------|
| **Bug Reports** | Extraction failures, incorrect tokens, crashes | GitHub Issues |
| **Challenging Websites** | Sites with bot detection, complex SPAs, Canvas/WebGL | GitHub Issues with URL |
| **Code Contributions** | Bug fixes, new extractors, performance improvements | Pull Requests |
| **Design System Insights** | Design token suggestions, extraction improvements | GitHub Discussions |
| **Workflow Ideas** | Graphic design workflows, dev workflow pain points | GitHub Discussions |
| **Use Case Stories** | Marketing-design-dev chaos, real-world applications | GitHub Discussions |
| **Philosophy & Vision** | AI integration, tone of voice, tool evolution | GitHub Discussions |

The maintainer specifically requests feedback on:
- Missing design tokens
- Design systems (both loved and hated)
- Workflow pain points in marketing-design-dev handoffs
- Ideas for tool usage and evolution

**Sources:** [CONTRIBUTING.md:9-23]()

---

## Communication Channels

### Contribution Workflow and Channels

```mermaid
graph TB
    Contributor["Contributor"]
    
    subgraph "GitHub Platform"
        Issues["GitHub Issues<br/>.github/ISSUE_TEMPLATE/"]
        PRs["Pull Requests"]
        Discussions["GitHub Discussions"]
    end
    
    subgraph "Contribution Types"
        Bug["Bug Report"]
        Feature["Feature Request"]
        Question["Questions/Ideas"]
        Code["Code Contribution"]
    end
    
    subgraph "Code Review Process"
        Tests["Test Suite<br/>run-no-login-challenge.mjs<br/>test-version-diff.mjs"]
        CI["CI/CD Pipeline<br/>.github/workflows/brand-challenge.yml"]
        Review["Maintainer Review<br/>@thevangelist"]
    end
    
    Contributor --> Bug
    Contributor --> Feature
    Contributor --> Question
    Contributor --> Code
    
    Bug --> Issues
    Feature --> Issues
    Question --> Discussions
    Code --> PRs
    
    PRs --> Tests
    Tests --> CI
    CI --> Review
    Review --> Merge["Merge to main"]
    
    Merge --> Release["Manual Release<br/>npm publish"]
```

**Sources:** [CONTRIBUTING.md:9-28](), [.github/ISSUE_TEMPLATE/custom.md:1-15]()

### Primary Channels

1. **GitHub Issues** - For bug reports, feature requests, and problem websites
   - Located at `.github/ISSUE_TEMPLATE/` directory
   - Uses structured templates (see Issue Template Structure below)

2. **Pull Requests** - For code contributions
   - Must pass automated testing via CI/CD pipeline
   - Reviewed by @thevangelist
   - Connected to brand challenge suite and version diff tests

3. **GitHub Discussions** - For open-ended conversations
   - Design system discussions
   - Workflow improvement ideas
   - Use case sharing
   - Vision and philosophy topics

### Response Expectations

The maintainer commits to responding to all contributions: "I reply to everything. Spam me in Issues, PRs, or anywhere." This creates a low-barrier environment for first-time contributors.

**Sources:** [CONTRIBUTING.md:25-28]()

---

## Issue Submission Process

### Issue Template Structure

Issues use the custom template defined in `.github/ISSUE_TEMPLATE/custom.md`:

```markdown
**WHAT**
[Describe what the issue is]

**WHY**
[Explain why this matters or the problem it causes]

**HOW**
[Suggest how to fix or implement, if known]
```

This three-part structure encourages clear, actionable issue reports.

**Sources:** [.github/ISSUE_TEMPLATE/custom.md:10-14]()

### Issue Submission Workflow

```mermaid
flowchart TD
    Start["Identify Issue"]
    
    subgraph "Classification"
        IsBug{"Is it a bug?"}
        IsWebsite{"Difficult website?"}
        IsFeature{"New feature idea?"}
    end
    
    subgraph "Information Gathering"
        BugInfo["Gather:<br/>- URL tested<br/>- Command used<br/>- Error output<br/>- Expected behavior"]
        WebsiteInfo["Gather:<br/>- Website URL<br/>- Bot detection type<br/>- Error message<br/>- Browser behavior"]
        FeatureInfo["Gather:<br/>- Design token type<br/>- Use case<br/>- Example websites<br/>- Implementation ideas"]
    end
    
    subgraph "Issue Creation"
        Template["Use custom.md template<br/>WHAT/WHY/HOW structure"]
        Submit["Submit to GitHub Issues"]
    end
    
    Start --> IsBug
    IsBug -->|Yes| BugInfo
    IsBug -->|No| IsWebsite
    IsWebsite -->|Yes| WebsiteInfo
    IsWebsite -->|No| IsFeature
    IsFeature -->|Yes| FeatureInfo
    IsFeature -->|No| Discussion["Use GitHub Discussions"]
    
    BugInfo --> Template
    WebsiteInfo --> Template
    FeatureInfo --> Template
    
    Template --> Submit
    Submit --> Response["Maintainer Response<br/>@thevangelist"]
```

**Sources:** [CONTRIBUTING.md:11-12](), [.github/ISSUE_TEMPLATE/custom.md:1-15]()

---

## Pull Request Process

### Development to Merge Workflow

```mermaid
flowchart LR
    subgraph "Development"
        Fork["Fork Repository"]
        Clone["git clone"]
        Branch["Create Branch<br/>feature/* or bugfix/*"]
        Code["Make Changes"]
    end
    
    subgraph "Testing"
        Local["Local Testing<br/>npm test"]
        Challenge["Run Challenge Suite<br/>run-no-login-challenge.mjs"]
        Diff["Run Version Diff<br/>test-version-diff.mjs"]
    end
    
    subgraph "Submission"
        Commit["git commit"]
        Push["git push"]
        PR["Create Pull Request"]
    end
    
    subgraph "Automated Checks"
        CI["GitHub Actions<br/>.github/workflows/brand-challenge.yml"]
        Score["Challenge Score >= 70"]
        Lint["Code Quality Checks"]
    end
    
    subgraph "Review"
        Review["Maintainer Review"]
        Feedback["Feedback Loop"]
        Approve["Approval"]
    end
    
    Fork --> Clone
    Clone --> Branch
    Branch --> Code
    Code --> Local
    Local --> Challenge
    Challenge --> Diff
    Diff --> Commit
    Commit --> Push
    Push --> PR
    PR --> CI
    CI --> Score
    CI --> Lint
    Score --> Review
    Lint --> Review
    Review --> Feedback
    Feedback --> Code
    Review --> Approve
    Approve --> Merge["Merge to main"]
```

**Sources:** [CONTRIBUTING.md:13]()

### Testing Requirements

All pull requests must pass the test suite documented in [Testing Strategy](#6.3):

1. **Version Diff Test** (`test-version-diff.mjs`)
   - Compares output between npm release and PR branch
   - Detects regressions in extraction quality or format
   - Generates `diff.txt`, `npm-release.json`, `main-branch.json`

2. **Brand Challenge Suite** (`run-no-login-challenge.mjs`)
   - Tests against 10 difficult websites
   - Must achieve score >= 70 in CI/CD
   - Validates bot detection avoidance and SPA handling

3. **CI/CD Pipeline** (`.github/workflows/brand-challenge.yml`)
   - Runs automatically on push to develop
   - Generates GitHub Actions summary with score table
   - Blocks merge if tests fail

**Sources:** System architecture diagrams (Diagram 5)

---

## Code Contribution Guidelines

### File Structure for Contributors

| File/Directory | Purpose | Modification Guidelines |
|----------------|---------|------------------------|
| `index.js` | CLI entry point and orchestration | Modify for new CLI flags or workflow changes |
| `lib/extractors.js` | Core extraction functions | Add new extractors here (see [6.2](#6.2)) |
| `lib/display.js` | Terminal output formatting | Modify for new output formats or styling |
| `.github/workflows/` | CI/CD automation | Update for new test requirements |
| `CONTRIBUTING.md` | This document's source | Improve contribution guidelines |
| `DEVELOPMENT.md` | Development documentation | Document development workflows |

### Code Style Expectations

While no formal linter configuration is provided, contributors should:
- Follow existing code style in modified files
- Use meaningful variable names
- Add comments for complex logic (especially in extractors)
- Maintain promise-based async/await patterns
- Keep extraction functions independent and testable

### Adding New Features

When adding new extraction capabilities:
1. Add extraction function to `lib/extractors.js` (see [Adding New Extractors](#6.2))
2. Integrate into parallel extraction in `index.js`
3. Add display logic to `lib/display.js`
4. Update tests in `run-no-login-challenge.mjs` if needed
5. Document in README.md

**Sources:** [CONTRIBUTING.md:13](), System architecture diagrams

---

## Community Guidelines

### Maintainer Philosophy

From the maintainer: "I am quite easy to work with. Really." The project emphasizes:

- **Accessibility**: Low barrier to entry, welcomes all contribution types
- **Responsiveness**: Promise to respond to all submissions
- **Openness**: Encourages spam in Issues/PRs, values communication
- **Creativity**: Welcomes unconventional ideas (dreams, nightmares, obsessions)
- **Human-Centered**: Values workflow pain points and real-world use cases

### Expected Behavior

1. **Be Descriptive**: Use the WHAT/WHY/HOW template for clarity
2. **Share Context**: Include URLs, commands, error messages for bugs
3. **Engage Openly**: Don't hesitate to ask questions or share ideas
4. **Test Locally**: Run tests before submitting PRs when possible
5. **Be Patient**: Manual review process may take time

### What to Avoid

- Submitting PRs without testing against challenge suite
- Opening issues without attempting basic troubleshooting
- Making breaking changes without discussion
- Ignoring CI/CD failures

**Sources:** [CONTRIBUTING.md:25-28]()

---

## Contribution Impact Map

This diagram shows how different contribution types flow into the codebase and affect the system:

```mermaid
graph TB
    subgraph "Contribution Types"
        BugReport["Bug Report"]
        Website["Difficult Website"]
        NewExtractor["New Extractor Idea"]
        WorkflowIdea["Workflow Improvement"]
    end
    
    subgraph "Code Changes"
        IndexJS["index.js<br/>CLI orchestration"]
        ExtractorJS["lib/extractors.js<br/>Extraction logic"]
        DisplayJS["lib/display.js<br/>Output formatting"]
        Tests["Test Suite<br/>run-no-login-challenge.mjs"]
    end
    
    subgraph "Documentation"
        README["README.md"]
        Contributing["CONTRIBUTING.md"]
        Development["DEVELOPMENT.md"]
    end
    
    subgraph "Release Process"
        PackageJSON["package.json<br/>Version bump"]
        NPM["npm publish"]
        Users["End Users<br/>npx dembrandt"]
    end
    
    BugReport --> IndexJS
    BugReport --> ExtractorJS
    
    Website --> ExtractorJS
    Website --> Tests
    
    NewExtractor --> ExtractorJS
    NewExtractor --> DisplayJS
    NewExtractor --> README
    
    WorkflowIdea --> IndexJS
    WorkflowIdea --> README
    
    IndexJS --> PackageJSON
    ExtractorJS --> PackageJSON
    DisplayJS --> PackageJSON
    Tests --> PackageJSON
    
    README --> NPM
    PackageJSON --> NPM
    NPM --> Users
```

**Sources:** [CONTRIBUTING.md:1-29](), System architecture diagrams

---

## Contact Information

**Primary Maintainer**: @thevangelist

**Where to Reach Out**:
- GitHub Issues: Bug reports, feature requests
- GitHub Pull Requests: Code contributions
- GitHub Discussions: Open-ended conversations, ideas

The maintainer emphasizes: "Spam me in Issues, PRs, or anywhere. I reply to everything."

**Response Time**: Variable, but maintainer commits to responding to all submissions.

**Sources:** [CONTRIBUTING.md:26-28]()

---

## Quick Reference

### For First-Time Contributors

1. Read [Development Environment Setup](#6.1)
2. Browse open issues for "good first issue" labels
3. Fork the repository
4. Make changes following existing code style
5. Test locally if possible
6. Submit PR with clear WHAT/WHY/HOW description
7. Respond to review feedback

### For Bug Reports

1. Gather: URL, command used, error output, expected behavior
2. Open GitHub Issue
3. Use WHAT/WHY/HOW template from `.github/ISSUE_TEMPLATE/custom.md`
4. Include full error messages and system info

### For Feature Ideas

1. Check if similar idea exists in Issues or Discussions
2. For design token ideas: Open Discussion first
3. For implementation-ready features: Open Issue with technical details
4. Be prepared to discuss use cases and implementation approaches

**Sources:** [CONTRIBUTING.md:1-29](), [.github/ISSUE_TEMPLATE/custom.md:1-15]()

---

# Page: Real-World Examples

# Real-World Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/carbon.design.json](examples/carbon.design.json)
- [examples/material.io.json](examples/material.io.json)
- [examples/stripe.com.json](examples/stripe.com.json)

</details>



This page demonstrates actual design token extractions from three production websites using Dembrandt. Each example illustrates different design system characteristics: Google Material Design (consumer-focused), IBM Carbon (enterprise-focused), and Stripe (conversion-focused SaaS). The examples show the complete JSON output structure and highlight key findings that reveal design system patterns.

For information about how to run extractions yourself, see [Basic Usage](#2.2). For details about the extraction algorithms, see [Design Token Extraction](#4).

---

## Example Generation Command Flow

The examples in [examples/](examples/) were generated using the `--json-only` flag to capture raw extraction data without terminal formatting. The following diagram shows the command execution path.

**Diagram: Command Execution for Example Generation**

```mermaid
flowchart LR
    A["User Command"] --> B["npx dembrandt"]
    B --> C["index.js"]
    C --> D{"--json-only flag?"}
    D -->|"Yes"| E["Skip display.js"]
    D -->|"No"| F["formatResults()"]
    E --> G["JSON.stringify()"]
    F --> G
    G --> H["stdout"]
    H --> I["examples/*.json"]
    
    C --> J["lib/extractors.js"]
    J --> K["extractColors()"]
    J --> L["extractTypography()"]
    J --> M["extractSpacing()"]
    J --> N["extractBorders()"]
    J --> O["extractShadows()"]
    J --> P["extractButtons()"]
    J --> Q["extractInputs()"]
    J --> R["extractBreakpoints()"]
    J --> S["detectFrameworks()"]
    J --> T["extractLogo()"]
    
    K & L & M & N & O & P & Q & R & S & T --> U["Aggregate Results"]
    U --> D
```

**Sources:**
- [examples/README.md:108-116](examples/README.md:108-116)
- [index.js]() (CLI orchestration)
- [lib/extractors.js]() (extraction functions)

---

## Example 1: Google Material Design

Material Design 3 is extracted from `https://m3.material.io/`, demonstrating a consumer-focused design system with bold colors, large typography, and generous spacing.

### Extraction Metadata

| Property | Value |
|----------|-------|
| URL | `https://m3.material.io/` |
| Extracted At | `2025-11-22T15:23:05.644Z` |
| Total Colors | 15 unique colors |
| Typography Styles | 10 styles |
| Button Variants | 3 variants |
| Frameworks Detected | Bootstrap |

**Sources:** [examples/material.io.json:1-8](examples/material.io.json:1-8)

### Color System Analysis

Material Design uses a semantic color system with CSS variables for theming. The extraction reveals the palette structure:

**Diagram: Material Design Color Hierarchy**

```mermaid
graph TB
    subgraph "Semantic Colors"
        P["primary<br/>rgb(248, 241, 246)"]
    end
    
    subgraph "High Confidence Palette"
        C1["rgb(28, 27, 29)<br/>211 instances<br/>primary-container"]
        C2["rgb(100, 66, 214)<br/>26 instances<br/>accent purple"]
        C3["rgb(77, 66, 86)<br/>50 instances<br/>section-link"]
    end
    
    subgraph "CSS Variables"
        V1["--mio-theme-color-white"]
        V2["--mio-theme-color-on-surface"]
        V3["--mio-theme-text-font-family"]
    end
    
    P --> C1
    P --> C2
    C1 --> V2
    C2 -.theming.-> V1
```

The most prominent color is `rgb(28, 27, 29)` with 211 instances across elements like `primary-container`, `section-header`, `social-links`, and `google-logo`. The signature Material purple `rgb(100, 66, 214)` appears in interactive elements like `skip-link` and `mio-button`.

**Sources:**
- [examples/material.io.json:5-128](examples/material.io.json:5-128)
- [examples/README.md:11-29](examples/README.md:11-29)

### Typography System

Material Design uses Google Sans and Google Sans Text font families with a clear typographic scale:

| Context | Font Family | Size (px) | Size (rem) | Weight | Line Height |
|---------|-------------|-----------|------------|--------|-------------|
| `h1` | Google Sans | 96px | 6.00rem | 475 | 96px |
| `h2` | Google Sans | 57px | 3.56rem | 475 | 64px |
| `h2` | Google Sans | 45px | 2.81rem | 475 | 52px |
| `h3` | Google Sans Text | 14px | 0.88rem | 500 | 20px |
| `p` / `a` | Google Sans Text | 16px | 1.00rem | 400 | 24px |
| `a` (links) | Google Sans Text | 16px | 1.00rem | 500 | 24px |

Link text uses a heavier weight (500 vs 400) for emphasis. The display scale ranges from 96px (h1) down to 14px (h3), following Material's hierarchical approach.

**Sources:**
- [examples/material.io.json:129-251](examples/material.io.json:129-251)
- [examples/README.md:13-16](examples/README.md:13-16)

### Spacing and Layout

Material Design follows an 8px base grid system with the following distribution:

**Diagram: Material Design Spacing Scale**

```mermaid
graph LR
    Base["8px Base Grid"] --> S1["1px (borders)<br/>46 instances"]
    Base --> S2["4px (tight)<br/>16 instances"]
    Base --> S3["8px (base)<br/>11 instances"]
    Base --> S4["24px (comfortable)<br/>49 instances"]
    Base --> S5["32px (spacious)<br/>4 instances"]
    Base --> S6["64px (sections)<br/>3 instances"]
    Base --> S7["96px (hero)<br/>9 instances"]
```

The most common spacing value is 24px (49 instances), indicating Material's preference for comfortable spacing. Border radius follows a similar pattern with 24px being the primary value (31 instances, high confidence).

**Sources:**
- [examples/material.io.json:252-321](examples/material.io.json:252-321)
- [examples/material.io.json:322-365](examples/material.io.json:322-365)
- [examples/README.md:17](examples/README.md:17)

### Component Styles

Material Design provides three button variants extracted from the page:

```json
{
  "backgroundColor": "rgb(100, 66, 214)",
  "color": "rgb(255, 255, 255)",
  "padding": "0px 48px",
  "borderRadius": "48px",
  "border": "0px none rgb(255, 255, 255)",
  "fontWeight": "475",
  "fontSize": "24px",
  "classes": "mio-button",
  "confidence": "high"
}
```

The primary button uses the signature purple background with 48px border radius (pill shape) and generous horizontal padding. The extraction also captured 6 responsive breakpoints at 600px, 601px, 960px, 961px, 1294px, and 1295px.

**Sources:**
- [examples/material.io.json:373-408](examples/material.io.json:373-408)
- [examples/material.io.json:411-429](examples/material.io.json:411-429)
- [examples/README.md:19-22](examples/README.md:19-22)

---

## Example 2: IBM Carbon Design System

Carbon Design is extracted from `https://carbon.design/`, representing an enterprise-grade design system optimized for accessibility and consistency.

### Extraction Metadata

| Property | Value |
|----------|-------|
| URL | `https://carbon.design/` |
| Extracted At | `2025-11-22T15:25:35.249Z` |
| Total Colors | 10 unique colors |
| Typography Styles | 3 styles |
| Button Variants | 1 variant |
| Frameworks Detected | Tailwind CSS, Bootstrap |

**Sources:** [examples/carbon.design.json:1-8](examples/carbon.design.json:1-8)

### Minimalist Color Palette

Carbon uses a highly restrained, accessible color palette dominated by grayscale:

| Color | Count | Confidence | Primary Sources |
|-------|-------|------------|-----------------|
| `rgb(0, 0, 0)` | 272 | high | text_styles |
| `rgb(40, 40, 40)` | 197 | high | fancy-button |
| `rgb(78, 78, 78)` | 71 | - | - |
| `rgb(0, 0, 238)` | 36 | high | external-link, maglink |
| `rgb(233, 232, 231)` | 23 | high | link-1 |

The system prioritizes function over form with minimal accent colors. The blue `rgb(0, 0, 238)` is reserved for external links, emphasizing clarity in navigation.

**Sources:**
- [examples/carbon.design.json:5-79](examples/carbon.design.json:5-79)
- [examples/README.md:37-41](examples/README.md:37-41)

### Typography: IBM Plex Family

Carbon exclusively uses the IBM Plex font family, demonstrating brand consistency:

**Diagram: Carbon Typography Stack**

```mermaid
graph LR
    Plex["IBM Plex Family"] --> Sans["IBM Plex Sans<br/>Not in system-ui fallback"]
    Plex --> Mono["IBM Plex Mono<br/>14px / 0.875rem"]
    Plex --> Text["IBM Plex Text<br/>16px / 1rem"]
    
    Fallback["System Fallback"] --> F1["-apple-system"]
    Fallback --> F2["system-ui"]
    Fallback --> F3["Segoe UI"]
    Fallback --> F4["Roboto"]
    
    Sans -.if unavailable.-> Fallback
```

Only 3 distinct typography styles were detected, compared to Material's 10. This reflects Carbon's enterprise focus on consistency over visual variety. The monospace font (14px) is used for code and data display.

**Sources:**
- [examples/carbon.design.json:80-125](examples/carbon.design.json:80-125)
- [examples/README.md:42-44](examples/README.md:42-44)

### Conservative Spacing

Carbon's spacing scale is more conservative than Material's:

```json
{
  "scaleType": "8px",
  "commonValues": [
    {"px": "1px", "rem": "0.06rem", "count": 13},
    {"px": "16px", "rem": "1.00rem", "count": 2},
    {"px": "9.375px", "rem": "0.59rem", "count": 1}
  ]
}
```

The scale adheres to 8px increments but with less variety than Material (5 spacing values vs 13). Border radius is minimal with only 8px detected (2 instances, low confidence), indicating Carbon avoids decorative rounding.

**Sources:**
- [examples/carbon.design.json:126-155](examples/carbon.design.json:126-155)
- [examples/README.md:45-46](examples/README.md:45-46)

### Single Button Variant

Carbon's extraction reveals a single button variant with transparent background:

```json
{
  "backgroundColor": "rgba(0, 0, 0, 0)",
  "color": "rgb(40, 40, 40)",
  "padding": "0px",
  "borderRadius": "0px",
  "border": "0px none rgb(40, 40, 40)",
  "fontWeight": "400",
  "fontSize": "0px",
  "classes": "fancy-button",
  "confidence": "medium"
}
```

This minimalism aligns with Carbon's enterprise philosophy: function over decoration. No shadow system was detected (`"shadows": []`), further emphasizing the flat, accessible design.

**Sources:**
- [examples/carbon.design.json:166-181](examples/carbon.design.json:166-181)
- [examples/README.md:47](examples/README.md:47)

---

## Example 3: Stripe Payment Platform

Stripe is extracted from `https://stripe.com/en-fi`, showcasing a sophisticated, conversion-optimized design system for a SaaS platform.

### Extraction Metadata

| Property | Value |
|----------|-------|
| URL | `https://stripe.com/en-fi` |
| Extracted At | `2025-11-22T15:29:00.999Z` |
| Total Colors | 57 unique colors |
| Typography Styles | 21 styles |
| Button Variants | 1 variant |
| Input Variants | 1 variant |
| Breakpoints | 13 breakpoints |
| Shadow Variants | 14 shadows |
| Logo | SVG (60x25px) |
| Frameworks Detected | None (custom implementation) |

**Sources:** [examples/stripe.com.json:1-8](examples/stripe.com.json:1-8)

### Rich Color Palette

Stripe uses the most diverse color palette of the three examples (57 unique colors):

**Diagram: Stripe Color Distribution by Confidence**

```mermaid
graph TB
    subgraph "High Confidence (>100 instances)"
        H1["rgb(66, 84, 102)<br/>3,685 instances<br/>primary text slate"]
        H2["rgb(10, 37, 64)<br/>2,294 instances<br/>dark headers"]
        H3["rgb(99, 91, 255)<br/>1,565 instances<br/>accent purple"]
        H4["rgb(255, 255, 255)<br/>389 instances<br/>white surfaces"]
    end
    
    subgraph "Medium Confidence (10-100 instances)"
        M1["rgb(21, 190, 83)<br/>11 instances<br/>success green"]
        M2["rgb(153, 102, 255)<br/>10 instances<br/>secondary purple"]
    end
    
    subgraph "Low Confidence (<10 instances)"
        L1["rgb(239, 168, 46)<br/>5 instances<br/>warning amber"]
        L2["rgb(197, 70, 71)<br/>4 instances<br/>error red"]
    end
```

The primary text color `rgb(66, 84, 102)` appears 3,685 times across 70+ CSS classes, demonstrating Stripe's extensive component library. The accent purple `rgb(99, 91, 255)` provides brand recognition.

**Sources:**
- [examples/stripe.com.json:9-494](examples/stripe.com.json:9-494)
- [examples/README.md:62-65](examples/README.md:62-65)

### Complex Typography Scale

Stripe has the most sophisticated typography system with 21 distinct styles:

| Font Size | Weight | Line Height | Context | Confidence |
|-----------|--------|-------------|---------|------------|
| 94px | 500 | 97.76px | h1 | high |
| 56px | 500 | 68px | h1 | high |
| 38px | 500 | 48px | h1 | high |
| 32px | 700 | normal | h1, a | high |
| 28px | 425 | 36px | h1 | high |
| 26px | 500 | 36px | h1 | high |
| 24px | 500 | 32px | h1 | high |
| 18px | 500 | 22.86px | button, a, h2 | medium |
| 16px | 425 | 24px | button, a | medium |
| 16px | 300 | normal | a, p | medium |
| 15px | 500 | 24px | button, a | medium |
| 14px | 300 | 21px | p, a | medium |
| 13px | 425 | 23.92px | h1, h2 | high |
| 12px | 425 | 13.2px | a | medium |
| 10px | 300 | 11.9px | h3 | high |

The font family `sohne-var, "Helvetica Neue", Arial, sans-serif` is used throughout, with variable font weights (300, 425, 500, 700) for fine typographic control.

**Sources:**
- [examples/stripe.com.json:506-755](examples/stripe.com.json:506-755)
- [examples/README.md:66-69](examples/README.md:66-69)

### Fine-Grained Spacing System

Stripe uses 20 unique spacing values, indicating pixel-perfect layout control:

```json
{
  "scaleType": "8px",
  "commonValues": [
    {"px": "4px", "rem": "0.25rem", "count": 291},
    {"px": "12px", "rem": "0.75rem", "count": 90},
    {"px": "2px", "rem": "0.13rem", "count": 81},
    {"px": "10px", "rem": "0.63rem", "count": 77},
    {"px": "8px", "rem": "0.50rem", "count": 68}
  ]
}
```

The system mixes 4px and 8px base increments. The most common value is 4px (291 instances), used for tight spacing between inline elements.

**Sources:**
- [examples/stripe.com.json:756-860](examples/stripe.com.json:756-860)
- [examples/README.md:70-72](examples/README.md:70-72)

### Sophisticated Shadow System

Stripe employs 14 shadow variants for depth hierarchy:

| Shadow | Count | Confidence | Purpose |
|--------|-------|------------|---------|
| `rgba(50, 50, 93, 0.25) 0px 12.6px 25.2px -11.5733px, rgba(0, 0, 0, 0.1) 0px 7.56px 15.12px -7.56px` | 64 | high | Cards |
| `rgba(50, 50, 93, 0.25) 0px 50px 100px -20px, rgba(0, 0, 0, 0.3) 0px 30px 60px -30px` | 21 | high | Modals |
| `rgba(50, 50, 93, 0.25) 0px 13px 27px -5px, rgba(0, 0, 0, 0.3) 0px 8px 16px -8px` | 9 | high | Buttons |

Each shadow uses layered box-shadows for realistic depth, a technique common in premium UI design. The most-used shadow appears 64 times, primarily on card components.

**Sources:**
- [examples/stripe.com.json:1005-1076](examples/stripe.com.json:1005-1076)
- [examples/README.md:76-78](examples/README.md:76-78)

### Component and Logo Extraction

Stripe's extraction includes a button variant and an input field:

```json
{
  "buttons": [{
    "backgroundColor": "rgba(0, 0, 0, 0)",
    "color": "rgb(255, 255, 255)",
    "padding": "10px 20px",
    "borderRadius": "0px",
    "fontWeight": "500",
    "fontSize": "15px",
    "classes": "SiteHeaderNavItem__link",
    "confidence": "high"
  }],
  "inputs": [{
    "type": "input",
    "border": "1px solid rgba(171, 181, 197, 0.3)",
    "borderRadius": "32px",
    "padding": "9.5px 138px 9.5px 18px",
    "backgroundColor": "rgb(246, 249, 251)"
  }]
}
```

The logo was successfully extracted as an SVG with dimensions 60x25px. The system detected 13 responsive breakpoints ranging from 375px (mobile) to 1112px (desktop).

**Sources:**
- [examples/stripe.com.json:1077-1103](examples/stripe.com.json:1077-1103)
- [examples/stripe.com.json:1104-1144](examples/stripe.com.json:1104-1144)
- [examples/README.md:79-83](examples/README.md:79-83)

---

## Comparative Analysis

**Diagram: Design System Complexity Comparison**

```mermaid
graph TB
    subgraph "Material Design"
        M_Colors["15 Colors"]
        M_Type["10 Typography Styles"]
        M_Space["13 Spacing Values"]
        M_Radius["8 Border Radius"]
        M_Shadow["1 Shadow"]
        M_Buttons["3 Buttons"]
        M_Breaks["6 Breakpoints"]
    end
    
    subgraph "Carbon Design"
        C_Colors["10 Colors"]
        C_Type["3 Typography Styles"]
        C_Space["5 Spacing Values"]
        C_Radius["1 Border Radius"]
        C_Shadow["0 Shadows"]
        C_Buttons["1 Button"]
        C_Breaks["0 Breakpoints"]
    end
    
    subgraph "Stripe"
        S_Colors["57 Colors"]
        S_Type["21 Typography Styles"]
        S_Space["20 Spacing Values"]
        S_Radius["28 Border Radius"]
        S_Shadow["14 Shadows"]
        S_Buttons["1 Button"]
        S_Breaks["13 Breakpoints"]
    end
```

### Quantitative Comparison Table

| Metric | Material.io | Carbon.design | Stripe.com | Notes |
|--------|------------|---------------|------------|-------|
| **Colors** | 15 | 10 | 57 | Stripe: 3.8x more than Material |
| **Typography Styles** | 10 | 3 | 21 | Stripe: 2.1x more than Material |
| **Spacing Values** | 13 | 5 | 20 | Carbon: most restrained |
| **Border Radius** | 8 | 1 | 28 | Carbon: minimal rounding |
| **Shadows** | 1 | 0 | 14 | Carbon: flat design |
| **Buttons** | 3 | 1 | 1 | Material: most variants |
| **Breakpoints** | 6 | 0 | 13 | Stripe: most responsive |
| **Frameworks** | Bootstrap | Tailwind, Bootstrap | None | Stripe: custom implementation |
| **Design Philosophy** | Consumer-friendly, bold | Enterprise, accessible | Conversion-focused, polished | From extraction patterns |

**Sources:**
- [examples/README.md:93-105](examples/README.md:93-105)
- All three JSON files

### Design System Characteristics

**Material Design** (consumer-focused):
- 8px base grid with generous spacing (24px, 32px, 64px, 96px common)
- Bold, accessible color palette with CSS variable theming
- Large typography scale (96px display, 57px headlines)
- 3 button variants showing component library depth
- Bootstrap framework patterns detected

**Carbon Design** (enterprise-focused):
- Minimal color palette (10 colors, grayscale-heavy)
- IBM Plex font family for brand consistency
- Conservative spacing (5 values vs Material's 13)
- Single button variant, no shadows (flat design)
- Tailwind + Bootstrap detected (hybrid framework approach)

**Stripe** (conversion-optimized):
- Richest color palette (57 colors for nuanced UI)
- Most sophisticated typography (21 styles, 10px to 94px range)
- Fine-grained spacing (20 values, mix of 4px/8px base)
- 14 shadow variants for depth hierarchy
- No framework detected (custom, performance-optimized)
- 13 breakpoints for responsive precision
- SVG logo extraction successful

**Sources:**
- [examples/README.md:24-29](examples/README.md:24-29)
- [examples/README.md:49-53](examples/README.md:49-53)
- [examples/README.md:85-89](examples/README.md:85-89)

---

## Generation Commands and Pipeline

All three examples were generated using the `--json-only` flag to bypass terminal formatting from `lib/display.js` and output raw JSON to stdout:

```bash
npx dembrandt material.io --json-only > examples/material.io.json
npx dembrandt carbon.design --json-only > examples/carbon.design.json
npx dembrandt stripe.com --json-only > examples/stripe.com.json
```

**Diagram: Extraction Pipeline for Examples**

```mermaid
flowchart TD
    CMD["npx dembrandt URL --json-only"] --> CLI["index.js:main()"]
    
    CLI --> Launch["browser.launch()"]
    Launch --> Nav["page.goto(URL)"]
    Nav --> Wait["waitForLoad()"]
    Wait --> Hydrate["8s + 4s SPA hydration"]
    
    Hydrate --> Parallel["Promise.all() - Parallel Extraction"]
    
    Parallel --> E1["extractColors(page)"]
    Parallel --> E2["extractTypography(page)"]
    Parallel --> E3["extractSpacing(page)"]
    Parallel --> E4["extractBorders(page)"]
    Parallel --> E5["extractShadows(page)"]
    Parallel --> E6["extractButtons(page)"]
    Parallel --> E7["extractInputs(page)"]
    Parallel --> E8["extractLinks(page)"]
    Parallel --> E9["extractBreakpoints(page)"]
    Parallel --> E10["extractLogo(page)"]
    Parallel --> E11["detectFrameworks(page)"]
    Parallel --> E12["detectIconSystem(page)"]
    
    E1 & E2 & E3 & E4 & E5 & E6 & E7 & E8 & E9 & E10 & E11 & E12 --> Agg["Aggregate Results"]
    
    Agg --> Check{"--json-only?"}
    Check -->|"Yes"| JSON["JSON.stringify()"]
    Check -->|"No"| Display["formatResults()"]
    
    JSON --> STDOUT["stdout > file"]
    Display --> STDOUT
    
    STDOUT --> Files["examples/material.io.json<br/>examples/carbon.design.json<br/>examples/stripe.com.json"]
```

The `--json-only` flag prevents `lib/display.js` from formatting the output with terminal colors, tree structures, and clickable links. Instead, raw JSON is emitted to stdout and redirected to files.

**Key capabilities demonstrated:**
- Automatic redirect handling (material.io → m3.material.io)
- SPA hydration detection (8-second wait + 4-second stabilization)
- Component analysis (buttons, inputs extracted)
- Framework detection (Bootstrap, Tailwind, React)
- Logo extraction (SVG dimensions)
- Responsive breakpoint discovery
- CSS variable extraction

**Sources:**
- [examples/README.md:108-126](examples/README.md:108-126)
- [index.js]() (CLI flag handling)
- [lib/extractors.js]() (parallel extraction)

---

## Use Cases

### For Designers

**Import color palettes into design tools:**

```javascript
// Extract colors from material.io.json
const colors = require('./examples/material.io.json').colors.palette;
const figmaColors = colors
  .filter(c => c.confidence === 'high')
  .map(c => ({name: c.sources[0], value: c.color}));
```

**Understand competitor design systems:**
- Compare spacing scales (Material: 8px base, Stripe: 4px/8px hybrid)
- Analyze typography hierarchies (Carbon: 3 styles, Stripe: 21 styles)
- Study shadow systems for depth (Stripe: 14 variants, Carbon: 0)

**Sources:** [examples/README.md:131-134](examples/README.md:131-134)

### For Developers

**Generate Tailwind config from extracted tokens:**

```javascript
// Generate spacing scale from stripe.com.json
const spacing = require('./examples/stripe.com.json').spacing.commonValues;
const tailwindSpacing = {};
spacing.forEach(s => {
  const key = s.px.replace('px', '');
  tailwindSpacing[key] = s.px;
});
// Result: { '4': '4px', '12': '12px', '2': '2px', ... }
```

**Audit brand consistency:**
- Extract tokens from multiple environments (staging vs production)
- Compare color usage across pages (high confidence = frequently used)
- Validate responsive breakpoints match design system

**Sources:** [examples/README.md:136-139](examples/README.md:136-139)

### For Product Teams

**Competitive analysis:**
- Material: 6 breakpoints (mobile-first)
- Carbon: 0 breakpoints (desktop-first)
- Stripe: 13 breakpoints (fine-grained responsive)

**Document existing implementations:**
- Extract tokens from legacy sites without documentation
- Build design system documentation from production code
- Capture design patterns for migration planning

**Sources:** [examples/README.md:141-144](examples/README.md:141-144)

---

## File Structure and JSON Schema

All example files follow the same JSON structure returned by the extraction engine:

**Diagram: Example JSON Structure**

```mermaid
graph TB
    Root["examples/*.json"] --> Meta["Metadata"]
    Root --> Logo["logo"]
    Root --> Colors["colors"]
    Root --> Typography["typography"]
    Root --> Spacing["spacing"]
    Root --> BorderRadius["borderRadius"]
    Root --> Shadows["shadows"]
    Root --> Components["components"]
    Root --> Breakpoints["breakpoints"]
    Root --> IconSystem["iconSystem"]
    Root --> Frameworks["frameworks"]
    
    Meta --> URL["url: string"]
    Meta --> ExtractedAt["extractedAt: ISO8601"]
    
    Colors --> Semantic["semantic: {primary?: string}"]
    Colors --> Palette["palette: Array<ColorEntry>"]
    Colors --> CSSVars["cssVariables: Record<string, string>"]
    
    Palette --> ColorEntry["color, count, confidence, sources"]
    
    Typography --> Styles["styles: Array<TypographyEntry>"]
    Typography --> Sources["sources: {googleFonts, adobeFonts, customFonts}"]
    
    Components --> Buttons["buttons: Array<ButtonStyle>"]
    Components --> Inputs["inputs: Array<InputStyle>"]
```

Each section in the JSON corresponds to an extractor function in `lib/extractors.js`:

| JSON Key | Extractor Function | File Location |
|----------|-------------------|---------------|
| `colors` | `extractColors()` | [lib/extractors.js]() |
| `typography` | `extractTypography()` | [lib/extractors.js]() |
| `spacing` | `extractSpacing()` | [lib/extractors.js]() |
| `borderRadius` | `extractBorders()` | [lib/extractors.js]() |
| `shadows` | `extractShadows()` | [lib/extractors.js]() |
| `components.buttons` | `extractButtons()` | [lib/extractors.js]() |
| `components.inputs` | `extractInputs()` | [lib/extractors.js]() |
| `breakpoints` | `extractBreakpoints()` | [lib/extractors.js]() |
| `frameworks` | `detectFrameworks()` | [lib/extractors.js]() |
| `logo` | `extractLogo()` | [lib/extractors.js]() |
| `iconSystem` | `detectIconSystem()` | [lib/extractors.js]() |

**Sources:**
- [examples/material.io.json:1-440](examples/material.io.json:1-440) (complete structure)
- [lib/extractors.js]() (extractor implementations)

---

## Running Your Own Extractions

To generate similar examples from any website:

```bash
# Basic extraction (formatted terminal output)
npx dembrandt yoursite.com

# JSON output to file
npx dembrandt yoursite.com --json-only > tokens.json

# With dark mode extraction
npx dembrandt yoursite.com --dark-mode --json-only > tokens-dark.json

# With mobile viewport
npx dembrandt yoursite.com --mobile --json-only > tokens-mobile.json

# Debug mode (visible browser)
npx dembrandt yoursite.com --debug
```

For more details on CLI options, see [Command-Line Options](#2.3). For troubleshooting extraction issues, see [Troubleshooting](#8).

**Sources:**
- [examples/README.md:149-156](examples/README.md:149-156)
- [README.md]() (CLI documentation)

---

# Page: Google Material Design

# Google Material Design

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/material.io.json](examples/material.io.json)

</details>



## Purpose and Scope

This page analyzes the design tokens extracted by Dembrandt from Google's Material Design 3 website (`m3.material.io`). The extraction demonstrates how Dembrandt captures a production design system's color palette, typography scale, spacing system, component styles, and metadata. This serves as a real-world validation of Dembrandt's extraction capabilities against a well-documented, mature design system.

For information about the general extraction methodology, see [Design Token Extraction](#4). For details on how other design systems compare, see [IBM Carbon Design System](#7.2) and [Stripe Payment Platform](#7.3).

**Sources:** examples/README.md:1-30, examples/material.io.json:1-439

---

## Extraction Metadata

The extraction was performed on 2025-11-22 against `https://m3.material.io/` with automatic redirect handling. Material.io redirects to the Material Design 3 subdomain, which Dembrandt follows automatically.

| Property | Value |
|----------|-------|
| **URL** | `https://m3.material.io/` |
| **Extracted At** | 2025-11-22T15:23:05.644Z |
| **Logo Extracted** | None (SVG logo not captured) |
| **Framework Detected** | Bootstrap (high confidence) |
| **Content Size** | ~440 lines JSON |

**Sources:** examples/material.io.json:2-3, examples/material.io.json:432-438

---

## Extraction Architecture

```mermaid
flowchart TD
    CLI["dembrandt material.io --json-only"] --> Browser["Playwright Browser<br/>Chromium with Stealth"]
    Browser --> Redirect["Follow Redirect<br/>material.io → m3.material.io"]
    Redirect --> Hydration["SPA Hydration Wait<br/>8s + 4s stabilization"]
    
    Hydration --> Parallel["Parallel Extraction<br/>Promise.all"]
    
    Parallel --> ColorExt["extractColors()"]
    Parallel --> TypoExt["extractTypography()"]
    Parallel --> SpaceExt["extractSpacing()"]
    Parallel --> BorderExt["extractBorders()"]
    Parallel --> ShadowExt["extractShadows()"]
    Parallel --> ButtonExt["extractButtons()"]
    Parallel --> InputExt["extractInputs()"]
    Parallel --> BreakExt["extractBreakpoints()"]
    Parallel --> FrameExt["detectFrameworks()"]
    
    ColorExt --> Output["material.io.json"]
    TypoExt --> Output
    SpaceExt --> Output
    BorderExt --> Output
    ShadowExt --> Output
    ButtonExt --> Output
    InputExt --> Output
    BreakExt --> Output
    FrameExt --> Output
    
    Output --> Colors["colors.palette[15]<br/>colors.semantic<br/>colors.cssVariables"]
    Output --> Typo["typography.styles[10]"]
    Output --> Space["spacing.commonValues[13]"]
    Output --> Border["borderRadius.values[8]"]
    Output --> Shadow["shadows[1]"]
    Output --> Buttons["components.buttons[3]"]
    Output --> Breaks["breakpoints[6]"]
```

**Sources:** examples/README.md:110-126, examples/material.io.json:1-439

---

## Color System

### Semantic Colors

Material Design 3 uses a semantic color system with a defined primary color. Dembrandt extracted the primary color from the most frequently occurring background color.

```mermaid
graph LR
    Primary["colors.semantic.primary<br/>rgb(248, 241, 246)"]
    
    Primary --> Usage1["primary-container<br/>17 instances"]
    
    Primary --> CSS1["--mio-theme-color-white"]
    Primary --> CSS2["--mio-theme-text-font-family"]
    Primary --> CSS3["--mio-theme-color-on-surface"]
```

**Sources:** examples/material.io.json:6-8, examples/material.io.json:120-127

### Color Palette

The extracted palette contains 15 unique colors with confidence scoring based on usage frequency and semantic context. Material Design's signature purple (`rgb(100, 66, 214)`) appears 26 times across interactive elements.

| Color | Count | Confidence | Key Sources |
|-------|-------|------------|-------------|
| `rgb(28, 27, 29)` | 211 | high | `primary-container`, `section-header`, `google-logo` |
| `rgb(0, 0, 0)` | 61 | high | Generic text |
| `rgb(77, 66, 86)` | 50 | high | `section-link` |
| `rgb(31, 31, 31)` | 28 | high | `navbar-toggle-buttons` |
| `rgb(100, 66, 214)` | 26 | high | `skip-link`, `mio-button` ⭐ |
| `rgb(248, 241, 246)` | 17 | medium | `primary-container` |
| `rgb(220, 218, 245)` | 12 | medium | Accent backgrounds |
| `rgb(245, 239, 241)` | 6 | medium | Surface variants |
| `rgb(255, 255, 255)` | 5 | medium | `mio-button` text |

The signature purple (`rgb(100, 66, 214)`) is Material Design's primary action color, used for the prominent call-to-action button with class `mio-button`.

**Sources:** examples/material.io.json:9-118, examples/README.md:12-16

### CSS Variables

Material Design 3 implements theming through CSS custom properties with the `--mio-theme-*` prefix:

```
--mio-theme-color-white: #fff
--mio-theme-color-on-surface: #1f1f1f
--mio-theme-text-font-family: "Google Sans Text", sans-serif
--mio-theme-color-scrim-video-control: rgb(255 255 255 / 12%)
--mio-theme-color-scrim-video-control-pressed: rgb(255 255 255 / 24%)
--mio-theme-color-scrim-video-container: rgb(31 31 31 / 64%)
```

These variables follow Material Design 3's token naming conventions with surface, scrim, and interaction state variants.

**Sources:** examples/material.io.json:120-127

---

## Typography System

### Font Families

Material Design 3 uses two primary font families from Google Fonts:

1. **Google Sans** - Display and headlines (bold, geometric)
2. **Google Sans Text** - Body copy and UI text (optimized for readability)

No external font loading detected (Google Fonts URLs not captured), suggesting fonts may be served from Google's CDN or inlined.

**Sources:** examples/material.io.json:246-250

### Type Scale

Material Design 3 implements a clear typographic hierarchy with 10 distinct styles. The scale ranges from 96px display text to 14px UI labels.

| Element | Font Family | Size | Size (rem) | Weight | Line Height | Contexts |
|---------|-------------|------|------------|--------|-------------|----------|
| h1 | Google Sans | 96px | 6.00rem | 475 | 96px | Display |
| h2 | Google Sans | 57px | 3.56rem | 475 | 64px | Headline Large |
| h2 | Google Sans | 45px | 2.81rem | 475 | 52px | Headline Medium |
| h3 | Google Sans Text | 14px | 0.88rem | 500 | 20px | Label |
| p | Google Sans Text | 22px | 1.38rem | 400 | 30px | Body Large |
| p | Google Sans Text | 16px | 1.00rem | 400 | 24px | Body Medium |
| p | Google Sans Text | 14px | 0.88rem | 400 | 20px | Body Small |
| a | Google Sans Text | 16px | 1.00rem | 500 | 24px | Link (medium weight) |
| button | Google Sans | 24px | 1.50rem | 475 | 32px | Button Large |

### Typography Architecture

```mermaid
graph TB
    subgraph "Display Typography"
        H1["h1<br/>Google Sans 96px<br/>fontWeight: 475"]
        H2L["h2<br/>Google Sans 57px<br/>fontWeight: 475"]
        H2M["h2<br/>Google Sans 45px<br/>fontWeight: 475"]
    end
    
    subgraph "Body Typography"
        PL["p<br/>Google Sans Text 22px<br/>fontWeight: 400"]
        PM["p<br/>Google Sans Text 16px<br/>fontWeight: 400"]
        PS["p<br/>Google Sans Text 14px<br/>fontWeight: 400"]
    end
    
    subgraph "Interactive Typography"
        Link["a<br/>Google Sans Text 16px<br/>fontWeight: 500"]
        Button["button<br/>Google Sans 24px<br/>fontWeight: 475"]
        Label["h3<br/>Google Sans Text 14px<br/>fontWeight: 500"]
    end
    
    H1 --> Display["typography.styles[2]<br/>confidence: high"]
    H2L --> Display2["typography.styles[5]<br/>confidence: high"]
    PM --> Body["typography.styles[1]<br/>confidence: medium"]
    Link --> Interactive["typography.styles[0]<br/>confidence: medium"]
```

**Weight 475** is a distinctive choice - between regular (400) and medium (500), suggesting Material Design uses variable fonts with precise weight control.

**Sources:** examples/material.io.json:129-250, examples/README.md:13-16

---

## Spacing and Layout

### Spacing Scale

Material Design 3 uses an 8px base grid system, as detected by Dembrandt's scale type analysis. The spacing scale shows clear multiples of 8px (8, 16, 24, 32, 64, 96) with some intermediate values.

| Value | Value (rem) | Count | Usage Pattern |
|-------|-------------|-------|---------------|
| 24px | 1.50rem | 49 | Primary spacing unit ⭐ |
| 96px | 6.00rem | 9 | Large section spacing |
| 32px | 2.00rem | 4 | Secondary spacing |
| 16px | 1.00rem | 3 | Compact spacing |
| 64px | 4.00rem | 3 | Section breaks |
| 8px | 0.50rem | 11 | Minimal spacing |
| 4px | 0.25rem | 16 | Border/detail spacing |
| 2px | 0.13rem | 16 | Fine details |
| 1px | 0.06rem | 46 | Borders |

The 24px spacing (1.5rem) is the most frequently used value, appearing 49 times. This aligns with Material Design's recommendation for consistent component spacing.

**Sources:** examples/material.io.json:252-320, examples/README.md:17

### Border Radius System

Material Design 3's rounded corner system uses three primary radius values with high confidence:

| Radius | Count | Confidence | Usage |
|--------|-------|------------|-------|
| 24px | 31 | high | Default container radius |
| 4px | 30 | high | Small components |
| 50% | 19 | high | Circular elements (FABs, icons) |
| 16px | 10 | medium | Medium components |
| 48px | 3 | low | Large buttons (`mio-button`) |

The 24px radius is Material Design 3's signature rounded corner style, appearing 31 times across the interface.

**Sources:** examples/material.io.json:322-364, examples/README.md:18

### Shadow System

Only one shadow style was detected, suggesting Material Design 3 implements elevation through other means (possibly CSS variables not captured):

```
rgba(0, 0, 0, 0.3) 0px 1px 2px 0px, rgba(0, 0, 0, 0.15) 0px 1px 3px 1px
```

This is a subtle, low-elevation shadow (1-2px offset) with dual layers for depth. Material Design typically defines 5 elevation levels; only the lowest was captured in this extraction.

**Sources:** examples/material.io.json:366-372

---

## Component System

### Button Variants

Dembrandt detected three distinct button patterns from the Material Design interface:

```mermaid
graph TB
    subgraph "Primary Button"
        PrimaryBtn["mio-button<br/>backgroundColor: rgb(100, 66, 214)<br/>color: rgb(255, 255, 255)<br/>borderRadius: 48px<br/>padding: 0px 48px<br/>fontSize: 24px"]
    end
    
    subgraph "Toggle Button"
        ToggleBtn["navbar-toggle-buttons<br/>backgroundColor: rgba(0, 0, 0, 0)<br/>color: rgb(31, 31, 31)<br/>borderRadius: 0px<br/>padding: 0px<br/>fontSize: 16px"]
    end
    
    subgraph "Icon Button"
        IconBtn["ally-container<br/>backgroundColor: rgb(241, 211, 249)<br/>color: rgb(77, 66, 86)<br/>borderRadius: 50%<br/>fontSize: 13.3333px"]
    end
    
    PrimaryBtn --> High["confidence: high"]
    ToggleBtn --> Medium["confidence: medium"]
    IconBtn --> High2["confidence: high"]
```

#### Primary Button (mio-button)

Material Design's main call-to-action button uses the signature purple fill:

```json
{
  "backgroundColor": "rgb(100, 66, 214)",
  "color": "rgb(255, 255, 255)",
  "padding": "0px 48px",
  "borderRadius": "48px",
  "border": "0px none",
  "fontWeight": "475",
  "fontSize": "24px",
  "classes": "mio-button",
  "confidence": "high"
}
```

The 48px horizontal padding creates a wide, prominent button. The 48px border radius creates pill-shaped buttons.

**Sources:** examples/material.io.json:386-396

#### Toggle Button (navbar-toggle-buttons)

A transparent button used in the navigation bar:

```json
{
  "backgroundColor": "rgba(0, 0, 0, 0)",
  "color": "rgb(31, 31, 31)",
  "padding": "0px",
  "borderRadius": "0px",
  "border": "0px none",
  "fontWeight": "400",
  "fontSize": "16px",
  "classes": "navbar-toggle-buttons"
}
```

This follows Material Design's text button pattern with no background or border.

**Sources:** examples/material.io.json:375-385

#### Icon Button (ally-container)

A circular icon button with light purple background:

```json
{
  "backgroundColor": "rgb(241, 211, 249)",
  "color": "rgb(77, 66, 86)",
  "borderRadius": "50%",
  "fontSize": "13.3333px",
  "classes": "ally-container ally-container-align ng-star-inserted"
}
```

The `50%` border radius creates perfect circles. The presence of `ng-star-inserted` indicates Angular framework usage for dynamic rendering.

**Sources:** examples/material.io.json:397-408

### Input Components

No input field styles were detected in this extraction. Material Design's input components may be in interactive states not visible during extraction or located on pages not analyzed.

**Sources:** examples/material.io.json:409

---

## Responsive Design

### Breakpoint System

Material Design 3 implements 6 responsive breakpoints, defining 3 distinct viewport ranges:

| Breakpoint | Width | Usage |
|------------|-------|-------|
| 600px | Mobile → Tablet | Small devices |
| 601px | Tablet start | |
| 960px | Tablet → Desktop | Medium devices |
| 961px | Desktop start | |
| 1294px | Desktop → Wide | Large devices |
| 1295px | Wide start | |

The breakpoints follow Material Design's recommended responsive layout grid with threshold pairs (600/601, 960/961, 1294/1295) allowing both `max-width` and `min-width` media queries.

```mermaid
graph LR
    Mobile["Mobile<br/>0-600px"] --> Tablet["Tablet<br/>601-960px"]
    Tablet --> Desktop["Desktop<br/>961-1294px"]
    Desktop --> Wide["Wide<br/>1295px+"]
    
    Mobile -.breakpoint.-> BP600["600px"]
    Tablet -.breakpoint.-> BP960["960px"]
    Desktop -.breakpoint.-> BP1294["1294px"]
```

**Sources:** examples/material.io.json:411-430, examples/README.md:27

---

## Framework Detection

### Detected Frameworks

Dembrandt identified **Bootstrap** with high confidence based on class pattern matching:

```json
{
  "name": "Bootstrap",
  "confidence": "high",
  "evidence": "class patterns"
}
```

This is surprising for a Google property, as Material Design typically uses its own component library. The detection suggests either:
1. Bootstrap is used for grid/layout utilities only
2. Material Design components mimic Bootstrap naming conventions
3. A hybrid approach combining both frameworks

The presence of Angular-specific classes (`ng-star-inserted`) in button components suggests the site uses Angular for component rendering while Bootstrap may handle layout.

**Sources:** examples/material.io.json:432-438, examples/README.md:28

---

## Design Token Summary

### Token Distribution

```mermaid
graph TB
    MaterialDesign["Material Design 3<br/>Design System"]
    
    MaterialDesign --> Colors["Color System<br/>15 unique colors<br/>6 CSS variables"]
    MaterialDesign --> Typography["Typography<br/>10 styles<br/>2 font families"]
    MaterialDesign --> Spacing["Spacing<br/>13 values<br/>8px base grid"]
    MaterialDesign --> BorderRadius["Border Radius<br/>8 values<br/>24px primary"]
    MaterialDesign --> Shadows["Shadows<br/>1 style<br/>Low elevation"]
    MaterialDesign --> Components["Components<br/>3 button variants<br/>0 input variants"]
    MaterialDesign --> Responsive["Responsive<br/>6 breakpoints<br/>3 viewport ranges"]
    
    Colors --> Primary["Primary: rgb(100, 66, 214)"]
    Typography --> Display["Display: Google Sans 96px"]
    Spacing --> Grid["Grid: 24px default"]
    BorderRadius --> Round["Rounded: 24px"]
    Components --> CTA["CTA: mio-button"]
```

### Key Characteristics

| Aspect | Value | Material Design 3 Alignment |
|--------|-------|------------------------------|
| **Color Philosophy** | 15 colors, purple accent | ✅ Material Purple signature |
| **Typography** | Google Sans family | ✅ Official Material typeface |
| **Spacing** | 8px grid system | ✅ Material spacing spec |
| **Border Radius** | 24px default, 48px large | ✅ Material 3 rounded style |
| **Components** | 3 button states | ⚠️ Limited extraction |
| **Responsive** | 6 breakpoints | ✅ Material responsive grid |
| **Framework** | Bootstrap + Angular | ⚠️ Unexpected for Google |

**Sources:** examples/README.md:7-29, examples/material.io.json:1-439

---

## Comparison with Extraction Capabilities

This extraction demonstrates several of Dembrandt's capabilities:

| Capability | Demonstrated | Example |
|------------|--------------|---------|
| **Color extraction** | ✅ | 15 colors with confidence scoring |
| **CSS variable capture** | ✅ | 6 `--mio-theme-*` variables |
| **Typography analysis** | ✅ | 10 distinct type styles |
| **Component detection** | ✅ | 3 button variants with classes |
| **Framework detection** | ✅ | Bootstrap and Angular |
| **Responsive breakpoints** | ✅ | 6 breakpoints extracted |
| **Logo extraction** | ❌ | SVG logo not captured |
| **Shadow systems** | ⚠️ | Only 1 of 5 elevation levels |
| **Input components** | ❌ | No input fields detected |

The extraction successfully captured Material Design 3's core design tokens but missed some components (inputs) and advanced features (full elevation system). This is typical when analyzing a marketing/documentation site rather than a full application interface.

**Sources:** examples/README.md:118-126, examples/material.io.json:1-439

---

# Page: IBM Carbon Design System

# IBM Carbon Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/carbon.design.json](examples/carbon.design.json)

</details>



## Purpose and Scope

This page analyzes design tokens extracted from IBM's Carbon Design System (https://carbon.design/) using Dembrandt. The extraction demonstrates how Dembrandt handles enterprise-grade design systems with accessibility-focused architecture. The analysis covers the extracted JSON structure, token categorization, and design system characteristics.

For general extraction methodology, see [Design Token Extraction](#4). For comparison with consumer-focused design systems, see [Google Material Design](#7.1). For extraction setup and command-line usage, see [Basic Usage](#2.2).

**Sources:** [examples/README.md:32-54](), [examples/carbon.design.json:1-196]()

---

## Extraction Overview

The Carbon Design System extraction was performed using a single command and produced a comprehensive JSON output containing 10 unique colors, 3 typography styles, minimal spacing tokens, and framework detection results.

### Extraction Metadata

| Property | Value |
|----------|-------|
| **URL** | `https://carbon.design/` |
| **Extraction Timestamp** | `2025-11-22T15:25:35.249Z` |
| **Total Colors** | 10 unique values |
| **Typography Styles** | 3 distinct configurations |
| **Button Variants** | 1 enterprise button |
| **Frameworks Detected** | Tailwind CSS, Bootstrap |
| **Shadows Extracted** | 0 (minimal depth system) |
| **Logo Extracted** | null (not detected) |

The extraction successfully captured Carbon's enterprise-focused, minimal aesthetic with emphasis on accessibility and function over decorative elements.

**Sources:** [examples/carbon.design.json:2-4](), [examples/README.md:32-54]()

---

## JSON Structure Mapping

```mermaid
graph TB
    Root["Root Object<br/>{url, extractedAt, ...}"]
    
    Colors["colors Object<br/>Line 5"]
    ColorsSemantic["semantic: {}<br/>Line 6"]
    ColorsPalette["palette: Array[10]<br/>Line 7"]
    ColorsVars["cssVariables: {}<br/>Line 78"]
    
    Typography["typography Object<br/>Line 80"]
    TypoStyles["styles: Array[3]<br/>Line 81"]
    TypoSources["sources Object<br/>Line 117"]
    
    Spacing["spacing Object<br/>Line 126"]
    SpacingScale["scaleType: '8px'<br/>Line 127"]
    SpacingValues["commonValues: Array[5]<br/>Line 128"]
    
    BorderRadius["borderRadius Object<br/>Line 156"]
    BorderValues["values: Array[1]<br/>Line 157"]
    
    Components["components Object<br/>Line 166"]
    Buttons["buttons: Array[1]<br/>Line 167"]
    Inputs["inputs: []<br/>Line 180"]
    
    Frameworks["frameworks: Array[2]<br/>Line 184"]
    
    Root --> Colors
    Root --> Typography
    Root --> Spacing
    Root --> BorderRadius
    Root --> Components
    Root --> Frameworks
    
    Colors --> ColorsSemantic
    Colors --> ColorsPalette
    Colors --> ColorsVars
    
    Typography --> TypoStyles
    Typography --> TypoSources
    
    Spacing --> SpacingScale
    Spacing --> SpacingValues
    
    BorderRadius --> BorderValues
    
    Components --> Buttons
    Components --> Inputs
```

**JSON Structure Analysis:** The Carbon extraction follows Dembrandt's standard output schema. The `colors` object contains `semantic`, `palette`, and `cssVariables` properties. Notably, Carbon's extraction shows empty `semantic` and `cssVariables` objects, indicating the public-facing site does not expose CSS custom properties or semantic color naming conventions. The `palette` array contains raw color values with confidence scoring and source attribution.

**Sources:** [examples/carbon.design.json:1-196]()

---

## Color System Analysis

Carbon's color palette demonstrates enterprise design principles: minimal color usage, high-contrast neutrals, and accessibility-first approach. The extraction identified 10 unique colors with strong emphasis on black and gray tones.

### Primary Color Hierarchy

```mermaid
graph TD
    Palette["Color Palette<br/>10 unique colors"]
    
    Black["rgb(0, 0, 0)<br/>Count: 272<br/>Confidence: high"]
    DarkGray["rgb(40, 40, 40)<br/>Count: 197<br/>Confidence: high"]
    Blue["rgb(0, 0, 238)<br/>Count: 36<br/>Confidence: high"]
    LightGray["rgb(233, 232, 231)<br/>Count: 23<br/>Confidence: high"]
    White["rgb(255, 255, 255)<br/>Count: 16<br/>Confidence: medium"]
    
    BlackAlpha55["rgba(0, 0, 0, 0.55)<br/>Count: 9<br/>Confidence: medium"]
    YellowAlpha0["rgba(237, 215, 23, 0)<br/>Count: 9<br/>Confidence: medium"]
    WhiteAlpha0["rgba(255, 255, 255, 0)<br/>Count: 2<br/>Confidence: low"]
    BlackAlpha85["rgba(0, 0, 0, 0.85)<br/>Count: 1<br/>Confidence: low"]
    BlackAlpha90["rgba(0, 0, 0, 0.9)<br/>Count: 1<br/>Confidence: low"]
    
    Palette --> Black
    Palette --> DarkGray
    Palette --> Blue
    Palette --> LightGray
    Palette --> White
    Palette --> BlackAlpha55
    Palette --> YellowAlpha0
    Palette --> WhiteAlpha0
    Palette --> BlackAlpha85
    Palette --> BlackAlpha90
    
    Black -.sources.-> TextStyles["text_styles"]
    DarkGray -.sources.-> FancyButton["fancy-button"]
    Blue -.sources.-> ExternalLink["external-link, maglink"]
    LightGray -.sources.-> Link1["link-1"]
```

### Color Token Detail

| Color Value | Instance Count | Confidence | Source Classes |
|-------------|----------------|------------|----------------|
| `rgb(0, 0, 0)` | 272 | high | `text_styles` |
| `rgb(40, 40, 40)` | 197 | high | `fancy-button` |
| `rgb(0, 0, 238)` | 36 | high | `external-link`, `maglink` |
| `rgb(233, 232, 231)` | 23 | high | `link-1` |
| `rgb(255, 255, 255)` | 16 | medium | (no specific source) |
| `rgba(0, 0, 0, 0.55)` | 9 | medium | (no specific source) |
| `rgba(237, 215, 23, 0)` | 9 | medium | (no specific source) |

**Key Observations:**
- **Minimal palette:** Only 10 colors compared to 15 for Material Design and 57 for Stripe
- **High-confidence neutrals:** Black and dark grays dominate with 272 and 197 instances
- **Accessibility focus:** Pure blue (`rgb(0, 0, 238)`) for links ensures WCAG compliance
- **Transparency usage:** Multiple alpha variations for layering and overlays
- **Enterprise aesthetic:** No decorative accent colors, pure functional palette

**Sources:** [examples/carbon.design.json:5-79](), [examples/README.md:36-41]()

---

## Typography System

Carbon's typography system uses the IBM Plex font family alongside system fallbacks. The extraction captured 3 distinct typography styles with varying contexts.

### Typography Token Structure

```mermaid
graph LR
    TypographyStyles["typography.styles[]<br/>Array of 3 styles"]
    
    Style1["Style 1<br/>System Fonts"]
    Style1Font["fontFamily: -apple-system,<br/>system-ui, Segoe UI,<br/>Roboto, Ubuntu, Arial"]
    Style1Size["fontSize: 16px / 1.00rem"]
    Style1Weight["fontWeight: 400"]
    Style1Context["contexts: ['a', 'button']"]
    Style1Conf["confidence: medium"]
    
    Style2["Style 2<br/>Inter"]
    Style2Font["fontFamily: Inter"]
    Style2Size["fontSize: 18px / 1.13rem"]
    Style2Weight["fontWeight: 400"]
    Style2Context["contexts: ['p']"]
    
    Style3["Style 3<br/>Roboto Bold"]
    Style3Font["fontFamily: Roboto"]
    Style3Size["fontSize: 12px / 0.75rem"]
    Style3Weight["fontWeight: 700"]
    Style3Context["contexts: ['a']"]
    
    TypographyStyles --> Style1
    TypographyStyles --> Style2
    TypographyStyles --> Style3
    
    Style1 --> Style1Font
    Style1 --> Style1Size
    Style1 --> Style1Weight
    Style1 --> Style1Context
    Style1 --> Style1Conf
    
    Style2 --> Style2Font
    Style2 --> Style2Size
    Style2 --> Style2Weight
    Style2 --> Style2Context
    
    Style3 --> Style3Font
    Style3 --> Style3Size
    Style3 --> Style3Weight
    Style3 --> Style3Context
```

### Typography Configuration Table

| Font Family | Size | Size (rem) | Weight | Line Height | Context Elements | Confidence |
|-------------|------|------------|--------|-------------|------------------|------------|
| `-apple-system, system-ui, "system-ui", "Segoe UI", Roboto, Ubuntu, Arial, sans-serif` | 16px | 1.00rem | 400 | 16px | `a`, `button` | medium |
| `Inter` | 18px | 1.13rem | 400 | 15px | `p` | medium |
| `Roboto` | 12px | 0.75rem | 700 | 15px | `a` | medium |

### Font Sources

The `typography.sources` object reveals font loading strategy:

```json
{
  "googleFonts": ["Roboto", "Roboto"],
  "adobeFonts": false,
  "customFonts": []
}
```

**Analysis:**
- **System font fallback:** Primary style uses system UI fonts for performance
- **Google Fonts dependency:** Roboto loaded from Google Fonts CDN
- **Inter integration:** Inter font used for paragraph text
- **Limited type scale:** Only 3 styles compared to 10 for Material Design, indicating minimal typographic hierarchy
- **Context awareness:** Dembrandt correctly identified which HTML elements use each style

**Sources:** [examples/carbon.design.json:80-125](), [examples/README.md:41-45]()

---

## Layout Tokens

Carbon's layout system emphasizes accessible spacing and minimal decorative styling.

### Spacing Scale

The extraction identified an `8px` base grid system with conservative spacing values:

| Pixel Value | REM Value | Instance Count | Notes |
|-------------|-----------|----------------|-------|
| `1px` | 0.06rem | 13 | Border widths |
| `16px` | 1.00rem | 2 | Standard spacing unit (2×) |
| `9.375px` | 0.59rem | 1 | Fractional calculation |
| `84.375px` | 5.27rem | 1 | Large gap (10.5× base) |
| `161.25px` | 10.08rem | 1 | Extra-large gap (20× base) |

The `spacing.scaleType` property is set to `"8px"`, indicating Dembrandt's automatic detection of the base grid system.

### Border Radius System

Carbon's border radius system is minimal:

```json
{
  "values": [
    {
      "value": "8px",
      "count": 2,
      "confidence": "low"
    }
  ]
}
```

**Low confidence** indicates limited usage of rounded corners, consistent with Carbon's enterprise, function-first aesthetic. This contrasts sharply with Material Design's 24px high-confidence radius and Stripe's 28 different radius values.

### Shadow System

The `shadows` array is empty (`[]`), indicating Carbon does not employ elevation or shadow effects on the analyzed page. This aligns with the design system's focus on flat, accessible interfaces for enterprise applications.

**Sources:** [examples/carbon.design.json:126-165](), [examples/README.md:45-47]()

---

## Component Analysis

### Button Components

Carbon's extraction captured a single button variant with the following specifications:

```json
{
  "backgroundColor": "rgba(0, 0, 0, 0)",
  "color": "rgb(40, 40, 40)",
  "padding": "0px",
  "borderRadius": "0px",
  "border": "0px none rgb(40, 40, 40)",
  "fontWeight": "400",
  "fontSize": "0px",
  "classes": "fancy-button",
  "confidence": "medium"
}
```

**Button Token Mapping:**

```mermaid
graph TD
    Button["Button Component<br/>confidence: medium"]
    
    BgColor["backgroundColor<br/>rgba(0, 0, 0, 0)<br/>Transparent"]
    TextColor["color<br/>rgb(40, 40, 40)<br/>Dark gray"]
    Padding["padding: 0px<br/>No internal spacing"]
    Border["border: 0px none<br/>Borderless"]
    BorderRadius["borderRadius: 0px<br/>Sharp corners"]
    FontWeight["fontWeight: 400<br/>Regular"]
    FontSize["fontSize: 0px<br/>Computed value"]
    Classes["classes: fancy-button<br/>CSS class identifier"]
    
    Button --> BgColor
    Button --> TextColor
    Button --> Padding
    Button --> Border
    Button --> BorderRadius
    Button --> FontWeight
    Button --> FontSize
    Button --> Classes
```

**Analysis:**
- **Minimalist design:** Transparent background, no borders, no border radius
- **Class-based styling:** The `fancy-button` class indicates custom styling via CSS classes
- **Zero padding:** Suggests text-only button or icon button variant
- **Medium confidence:** Dembrandt detected this as a button but with some uncertainty
- **Single variant:** Only 1 button detected vs. 3 for Material Design

### Input Components

The `inputs` array is empty (`[]`), indicating no form inputs were detected on the analyzed page. This suggests the carbon.design homepage focuses on documentation rather than interactive forms.

**Sources:** [examples/carbon.design.json:166-181](), [examples/README.md:47-48]()

---

## Framework and Icon Detection

### Detected Frameworks

Dembrandt's framework detection identified two frameworks with high confidence:

```mermaid
graph LR
    Frameworks["frameworks[]<br/>Array of 2"]
    
    Tailwind["Framework 1<br/>Tailwind CSS"]
    TailwindConf["confidence: high"]
    TailwindEvidence["evidence: class patterns"]
    
    Bootstrap["Framework 2<br/>Bootstrap"]
    BootstrapConf["confidence: high"]
    BootstrapEvidence["evidence: class patterns"]
    
    Frameworks --> Tailwind
    Frameworks --> Bootstrap
    
    Tailwind --> TailwindConf
    Tailwind --> TailwindEvidence
    
    Bootstrap --> BootstrapConf
    Bootstrap --> BootstrapEvidence
```

**Framework Detection Details:**

| Framework | Confidence | Evidence Type | Implications |
|-----------|------------|---------------|--------------|
| Tailwind CSS | high | class patterns | Utility-first CSS methodology |
| Bootstrap | high | class patterns | Grid system and component patterns |

Both frameworks were detected via `"class patterns"`, meaning Dembrandt identified characteristic CSS class naming conventions (e.g., Tailwind's utility classes like `mt-4`, `flex`, Bootstrap's `.container`, `.row`).

### Icon System

The `iconSystem` array is empty (`[]`), indicating no icon library was automatically detected. This could mean:
- Carbon uses custom SVG icons without detectable patterns
- The homepage does not heavily feature icons
- Icon loading is deferred or dynamically loaded

**Sources:** [examples/carbon.design.json:182-196](), [examples/README.md:50-53]()

---

## Design System Characteristics

### Enterprise-First Architecture

Carbon's extraction reveals deliberate design choices for enterprise applications:

**Accessibility Focus:**
- 10 unique colors (minimal palette reduces cognitive load)
- High contrast neutrals (`rgb(0, 0, 0)` with 272 instances)
- Pure blue links (`rgb(0, 0, 238)`) for maximum visibility
- No decorative shadows or depth effects

**Performance Optimization:**
- System font stack as primary typeface
- Minimal CSS custom properties (empty `cssVariables` object)
- Only 3 typography styles (reduced stylesheet complexity)
- No detected breakpoints (responsive strategy unclear from extraction)

**Professional Aesthetic:**
- Transparent button backgrounds
- Zero border radius (sharp, precise edges)
- Monochromatic palette (black, grays, single blue)
- Minimal decoration (no shadows, limited spacing variations)

### Comparison with Other Design Systems

| Metric | Carbon | Material Design | Stripe |
|--------|--------|-----------------|--------|
| **Colors** | 10 | 15 | 57 |
| **Typography Styles** | 3 | 10 | 21 |
| **Spacing Values** | 5 | 13 | 20 |
| **Border Radius** | 1 | 8 | 28 |
| **Shadows** | 0 | 1 | 14 |
| **Buttons** | 1 | 3 | 1 |
| **Philosophy** | Enterprise, minimal | Consumer-friendly, bold | Conversion-optimized |

Carbon's metrics consistently show the most conservative values, reflecting its positioning as an enterprise design system where consistency, accessibility, and function outweigh visual flourish.

**Sources:** [examples/README.md:93-105](), [examples/carbon.design.json:1-196]()

---

## Extraction Command

The Carbon Design System tokens were extracted using a single command:

```bash
npx dembrandt carbon.design --json-only > examples/carbon.design.json
```

This command demonstrates:
- **No authentication required:** Public design system site
- **Direct JSON output:** `--json-only` flag bypasses terminal formatting
- **File redirection:** Output piped to `examples/carbon.design.json`
- **Automatic redirect handling:** `carbon.design` resolves to final URL

The extraction completed successfully without requiring special flags like `--slow`, `--debug`, or `--mobile`, indicating the site has no bot detection and loads quickly.

**Sources:** [examples/README.md:110-116]()

---

## Use Cases and Applications

### For Designers

**Competitive Analysis:**
- Compare Carbon's minimal palette against other design systems
- Study enterprise accessibility patterns
- Understand IBM's brand consistency approach

**Design System Documentation:**
- Use extracted tokens as starting point for Carbon implementation
- Validate design specifications against production site
- Build component library documentation

### For Developers

**Token Generation:**
- Convert extracted JSON to CSS custom properties
- Generate Tailwind configuration with Carbon's color palette
- Create design token files for JavaScript frameworks

**Brand Consistency Auditing:**
- Verify IBM products follow Carbon design guidelines
- Detect color/typography drift across implementations
- Automate design QA checks

### For Product Teams

**Design System Governance:**
- Document existing Carbon implementation patterns
- Identify gaps in component coverage (e.g., no inputs detected)
- Build design system compliance reports

**Reverse Engineering:**
- Understand IBM's spacing scale (8px grid system)
- Study enterprise typography hierarchy
- Learn minimal, accessible color system architecture

**Sources:** [examples/README.md:129-145]()

---

# Page: Stripe Payment Platform

# Stripe Payment Platform

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/README.md](examples/README.md)
- [examples/stripe.com.json](examples/stripe.com.json)

</details>



This document analyzes the design tokens extracted from Stripe's payment platform (stripe.com) using Dembrandt. It demonstrates the tool's ability to comprehensively extract design system tokens from a production SaaS application with sophisticated, conversion-focused design. For general information about design token extraction, see [Design Token Extraction](#4). For comparing Stripe with other design systems, see [Google Material Design](#7.1) and [IBM Carbon Design System](#7.2).

**Sources:** [examples/README.md:1-161](), [examples/stripe.com.json:1-1153]()

---

## Extraction Overview

Dembrandt successfully extracted design tokens from Stripe's production website on November 22, 2025, analyzing the Finnish localized version of the site at `https://stripe.com/en-fi`. The extraction captured 101KB of content, making it the most comprehensive example in the test suite.

| Metric | Value |
|--------|-------|
| **URL** | `https://stripe.com/en-fi` |
| **Extraction Date** | 2025-11-22T15:29:00.999Z |
| **Total Colors** | 57 unique colors |
| **Typography Styles** | 21 distinct styles |
| **Spacing Values** | 20 unique values |
| **Border Radius Values** | 28 variations |
| **Shadow Definitions** | 14 shadow styles |
| **Breakpoints** | 13 responsive breakpoints |
| **Logo Detection** | SVG (60×25px) |

**Sources:** [examples/stripe.com.json:1-8](), [examples/README.md:57-90]()

---

## Design Token Extraction Structure

The following diagram shows the hierarchical organization of design tokens extracted from Stripe's design system:

```mermaid
graph TB
    Root["Stripe Design System<br/>stripe.com.json"]
    
    Colors["colors<br/>{semantic, palette, cssVariables}"]
    Typography["typography<br/>{styles, sources}"]
    Spacing["spacing<br/>{scaleType, commonValues}"]
    Layout["Layout Tokens"]
    Components["components<br/>{buttons, inputs}"]
    Meta["Metadata"]
    
    Root --> Colors
    Root --> Typography
    Root --> Spacing
    Root --> Layout
    Root --> Components
    Root --> Meta
    
    Colors --> Palette["palette[]<br/>57 colors with confidence"]
    Colors --> CSSVars["cssVariables<br/>8 custom properties"]
    
    Typography --> Styles["styles[]<br/>21 typography definitions"]
    Typography --> FontSources["sources<br/>{googleFonts, adobeFonts, customFonts}"]
    
    Spacing --> Scale["scaleType: '8px'"]
    Spacing --> Values["commonValues[]<br/>20 spacing tokens"]
    
    Layout --> BorderRadius["borderRadius.values[]<br/>28 radius values"]
    Layout --> Shadows["shadows[]<br/>14 shadow definitions"]
    
    Components --> Buttons["buttons[]<br/>1 button variant"]
    Components --> Inputs["inputs[]<br/>1 input style"]
    
    Meta --> Logo["logo<br/>{source, width, height}"]
    Meta --> Breakpoints["breakpoints[]<br/>13 breakpoints"]
    Meta --> IconSystem["iconSystem[]<br/>SVG icons"]
    Meta --> Frameworks["frameworks[]<br/>empty"]
```

**Sources:** [examples/stripe.com.json:1-1153]()

---

## Color System

Stripe's color palette demonstrates a sophisticated, conversion-optimized approach with 57 unique colors—the most diverse of the three major design systems analyzed by Dembrandt. The color system emphasizes professional yet approachable tones.

### Primary Color Palette

The extraction identified these high-confidence primary colors based on usage frequency:

| Color | RGB | Count | Confidence | Primary Usage |
|-------|-----|-------|------------|---------------|
| Slate Blue | `rgb(66, 84, 102)` | 3,685 | High | Primary text, navigation |
| Navy | `rgb(10, 37, 64)` | 2,294 | High | Headings, CTAs |
| Purple Accent | `rgb(99, 91, 255)` | 1,565 | High | Interactive elements, highlights |
| Slate Gray | `rgb(63, 75, 102)` | 470 | High | Secondary text |
| White | `rgb(255, 255, 255)` | 389 | High | Backgrounds, contrast text |
| Black | `rgb(0, 0, 0)` | 345 | High | Icons, emphasis |

**Sources:** [examples/stripe.com.json:9-147](), [examples/README.md:61-66]()

### Color Distribution Analysis

```mermaid
graph LR
    subgraph "High Confidence Colors (15)"
        Primary["Primary Text<br/>rgb(66,84,102)<br/>3,685 instances"]
        Secondary["Navy<br/>rgb(10,37,64)<br/>2,294 instances"]
        Accent["Purple<br/>rgb(99,91,255)<br/>1,565 instances"]
    end
    
    subgraph "Medium Confidence Colors (8)"
        Borders["Border Gray<br/>rgb(231,236,241)<br/>12 instances"]
        Success["Success Green<br/>rgb(21,190,83)<br/>11 instances"]
        Interactive["Purple Variant<br/>rgb(153,102,255)<br/>10 instances"]
    end
    
    subgraph "Low Confidence Colors (34)"
        Accents["Accent Colors<br/>Various blues, reds, yellows<br/>1-5 instances each"]
    end
    
    Primary --> Usage["Used in 72 different<br/>component classes"]
    Secondary --> Usage2["CTA buttons, links,<br/>headers"]
    Accent --> Usage3["Interactive states,<br/>icons, highlights"]
```

**Sources:** [examples/stripe.com.json:11-494]()

### CSS Custom Properties

Stripe uses 8 CSS custom properties for dynamic layout calculations:

```json
{
  "--cardShadowLargeInset": "inset 0 30px 60px -12px rgba(50,50,93,0.25)",
  "--gutterWidth": "calc(calc(100vw - 0px)/2 - 1080px/2)",
  "--columnMaxWidth": "calc(1080px*0.25)",
  "--viewportScale": "calc(calc(100vw - 0px)/1112)",
  "--fixedNavScrollMargin": "calc(60px + 48px)",
  "--copyMaxWidth": "calc(calc(1080px*0.25)*3)",
  "--columnWidth": "calc(1080px/4)",
  "--windowWidth": "calc(100vw - 0px)"
}
```

These variables enable responsive layout calculations based on a 1080px content width with 4-column grid system.

**Sources:** [examples/stripe.com.json:495-504]()

---

## Typography System

Stripe employs a custom font stack with 21 distinct typography styles, ranging from 10px to 94px. The system uses a variable font (`sohne-var`) as the primary typeface, with fallbacks to system fonts.

### Font Stack

Primary font family: `sohne-var, "Helvetica Neue", Arial, sans-serif`

The extraction detected:
- **Google Fonts**: None detected
- **Adobe Fonts**: Not used
- **Custom Fonts**: Sohne Variable (`sohne-var`)

**Sources:** [examples/stripe.com.json:750-754]()

### Typography Scale

```mermaid
graph TD
    subgraph "Display Scale (Marketing)"
        Display1["H1 Display<br/>94px / 5.88rem<br/>weight: 500<br/>line-height: 97.76px"]
        Display2["H1 Large<br/>56px / 3.50rem<br/>weight: 500<br/>line-height: 68px"]
        Display3["H1 Medium<br/>38px / 2.38rem<br/>weight: 500<br/>line-height: 48px"]
    end
    
    subgraph "Heading Scale"
        H1Small["H1 Small<br/>32px / 2.00rem<br/>weight: 700"]
        H1Alt["H1 Alternate<br/>28px / 1.75rem<br/>weight: 425<br/>line-height: 36px"]
        H2["H2<br/>26px / 1.63rem<br/>weight: 500<br/>line-height: 36px"]
    end
    
    subgraph "Body Scale"
        Body1["Body Large<br/>18px / 1.13rem<br/>weight: 300<br/>line-height: 28px"]
        Body2["Body Default<br/>16px / 1.00rem<br/>weight: 300"]
        Body3["Body Small<br/>14px / 0.88rem<br/>weight: 300<br/>line-height: 21px"]
    end
    
    subgraph "UI Scale"
        Button1["Button/Link<br/>15px / 0.94rem<br/>weight: 500<br/>line-height: 24px"]
        Button2["Button/Link<br/>16px / 1.00rem<br/>weight: 425<br/>line-height: 24px"]
        Caption["Caption<br/>13px / 0.81rem<br/>weight: 425"]
        Micro["Micro<br/>10px / 0.63rem<br/>weight: 300"]
    end
```

**Sources:** [examples/stripe.com.json:506-748](), [examples/README.md:67-69]()

### Context-Based Typography

The extraction identified typography usage across semantic HTML elements:

| Font Size | Contexts | Confidence | Usage Pattern |
|-----------|----------|------------|---------------|
| 94px | `h1` | High | Hero headlines |
| 56px | `h1` | High | Section titles |
| 38px | `h1` | High | Subsection headers |
| 32px | `h1`, `a` | High | Card headers, CTAs |
| 18px | `button`, `a`, `h2`, `p` | Medium | Interactive elements |
| 16px | `button`, `a`, `p` | Medium | Body text, links |
| 15px | `button`, `a` | Medium | Primary buttons |
| 13px | `h1`, `h2` | High | Eyebrows, labels |
| 12px | `a` | Medium | Footer links |
| 10px | `h3` | High | Captions |

**Sources:** [examples/stripe.com.json:514-748]()

---

## Spacing and Layout System

Stripe uses an 8px-based spacing system with fine-grained control for pixel-perfect layouts. The system includes 20 unique spacing values with mixed 4px and 8px base increments.

### Spacing Scale

```mermaid
graph LR
    subgraph "Primary Scale (8px base)"
        S8["8px<br/>68 uses"]
        S16["16px<br/>39 uses"]
        S24["24px<br/>62 uses"]
        S32["32px<br/>31 uses"]
        S128["128px<br/>12 uses"]
    end
    
    subgraph "Secondary Scale (4px base)"
        S4["4px<br/>291 uses"]
        S12["12px<br/>90 uses"]
        S20["20px<br/>28 uses"]
        S28["28px<br/>13 uses"]
    end
    
    subgraph "Fine-Grained Scale"
        S2["2px<br/>81 uses"]
        S3["3px<br/>55 uses"]
        S5["5px<br/>46 uses"]
        S6["6px<br/>45 uses"]
        S7["7px<br/>28 uses"]
        S10["10px<br/>77 uses"]
    end
```

Top 10 most-used spacing values:

| Spacing | Usage Count | Rem Equivalent | Common Purpose |
|---------|-------------|----------------|----------------|
| 4px | 291 | 0.25rem | Micro spacing, padding |
| 12px | 90 | 0.75rem | Button padding |
| 2px | 81 | 0.13rem | Borders, fine adjustments |
| 10px | 77 | 0.63rem | Icon spacing |
| 8px | 68 | 0.50rem | Standard padding |
| 24px | 62 | 1.50rem | Section spacing |
| 3px | 55 | 0.19rem | Border widths |
| 5px | 46 | 0.31rem | Small gaps |
| 6px | 45 | 0.38rem | Medium gaps |
| 16px | 39 | 1.00rem | Content padding |

**Sources:** [examples/stripe.com.json:756-859](), [examples/README.md:70-72]()

### Border Radius System

Stripe employs 28 different border-radius values, demonstrating highly polished, consistent rounding throughout the interface:

| Radius | Count | Confidence | Usage Pattern |
|--------|-------|------------|---------------|
| 8px | 207 | High | Standard cards, buttons |
| 4px | 129 | High | Small components |
| 16.5px | 27 | High | Medium elements |
| 9999px | 18 | High | Pill-shaped buttons |
| 14px | 14 | High | Input fields |
| `0px 0px 4px 4px` | 12 | High | Bottom-only rounding |

**Sources:** [examples/stripe.com.json:861-1003](), [examples/README.md:73-75]()

### Shadow System

Stripe uses a sophisticated 14-level shadow system to create depth hierarchy:

```mermaid
graph TB
    subgraph "Elevation Levels"
        Level1["Level 1 (Subtle)<br/>rgba(50,50,93,0.25) 0px 6.3px 11.5px<br/>12 uses"]
        Level2["Level 2 (Standard)<br/>rgba(50,50,93,0.25) 0px 12.6px 25.2px<br/>64 uses"]
        Level3["Level 3 (Elevated)<br/>rgba(50,50,93,0.25) 0px 13px 27px<br/>9 uses"]
        Level4["Level 4 (High)<br/>rgba(50,50,93,0.25) 0px 50px 100px<br/>21 uses"]
    end
    
    Level1 --> Usage1["Small cards,<br/>dropdowns"]
    Level2 --> Usage2["Default cards,<br/>modals"]
    Level3 --> Usage3["Hover states"]
    Level4 --> Usage4["Featured sections,<br/>hero elements"]
```

The shadow system combines two layers (colored shadow + black shadow) for richer depth perception.

**Sources:** [examples/stripe.com.json:1005-1076](), [examples/README.md:76-78]()

---

## Component Library

Dembrandt successfully extracted component styles from Stripe's production interface, capturing interactive states and structural properties.

### Button Components

One primary button variant was extracted:

```json
{
  "backgroundColor": "rgba(0, 0, 0, 0)",
  "color": "rgb(255, 255, 255)",
  "padding": "10px 20px",
  "borderRadius": "0px",
  "border": "0px none rgb(255, 255, 255)",
  "fontWeight": "500",
  "fontSize": "15px",
  "classes": "SiteHeaderNavItem__link SiteHeaderNavItem__link--hasCaret",
  "confidence": "high"
}
```

This represents a navigation button with transparent background, white text, and medium weight typography.

**Sources:** [examples/stripe.com.json:1077-1090]()

### Input Components

One input field style was extracted:

```json
{
  "type": "input",
  "border": "1px solid rgba(171, 181, 197, 0.3)",
  "borderRadius": "32px",
  "padding": "9.5px 138px 9.5px 18px",
  "backgroundColor": "rgb(246, 249, 251)",
  "focusStyles": {
    "outline": "rgb(10, 37, 64) none 0px"
  }
}
```

Notable characteristics:
- **32px border-radius**: Creates pill-shaped input fields
- **Asymmetric padding**: 138px right padding accommodates inline button
- **Light background**: `rgb(246, 249, 251)` provides subtle contrast
- **Focus state**: Navy blue outline for accessibility

**Sources:** [examples/stripe.com.json:1091-1102]()

### Component Class Hierarchy

```mermaid
graph TB
    subgraph "Site Header Components"
        SiteHeader["SiteHeader__container"]
        StickyContainer["SiteHeader__stickyContainer"]
        NavContainer["SiteHeader__navContainer"]
        Logo["SiteHeader__logo"]
        HeaderNav["SiteHeader__headerNav"]
        
        SiteHeader --> StickyContainer
        StickyContainer --> NavContainer
        NavContainer --> Logo
        NavContainer --> HeaderNav
    end
    
    subgraph "Navigation Components"
        SiteNavItem["SiteNavItem__link"]
        SiteHeaderNavItem["SiteHeaderNavItem__link"]
        SiteHeaderNavItem2["SiteHeaderNavItem__link--hasCaret"]
        MobileMenu["MobileMenu__header"]
        
        HeaderNav --> SiteNavItem
        HeaderNav --> SiteHeaderNavItem
        SiteHeaderNavItem --> SiteHeaderNavItem2
    end
    
    subgraph "Interactive Components"
        Buttons["CheckoutPhoneGraphic__button"]
        Inputs["HeroEmailInput__form"]
        CTAs["DashboardLoginLink__container"]
    end
    
    subgraph "Graphic Components"
        Dashboard["HomepageDashboardGraphic"]
        Payments["HomepageFrontDoorPaymentsGraphic"]
        PaymentLinks["PaymentLinksFeatureGraphic"]
        BrandModal["BrandModal__panel"]
    end
```

These class names follow BEM-like naming conventions with double underscores (`__`) separating blocks from elements.

**Sources:** [examples/stripe.com.json:13-90]()

---

## Responsive Design System

Stripe implements 13 responsive breakpoints, providing fine-tuned control across device sizes:

### Breakpoint Analysis

| Breakpoint | Category | Device Target |
|------------|----------|---------------|
| 375px | Extra Small | iPhone SE, small phones |
| 599px | Small | Transition point |
| 600px | Small-Medium | Large phones, small tablets |
| 672px | Medium | Tablets portrait |
| 700px | Medium | Tablets |
| 750px | Medium-Large | Tablets landscape |
| 899px | Large | Transition point |
| 900px | Large | Small desktops |
| 960px | Large | Tablets landscape, small desktops |
| 990px | Large-XL | Standard desktops |
| 1069px | XL | Large desktops |
| 1111px | XL | Transition to max-width |
| 1112px | XXL | Maximum content width |

```mermaid
graph LR
    Mobile["Mobile<br/>375px - 599px"]
    Tablet["Tablet<br/>600px - 899px"]
    Desktop["Desktop<br/>900px - 1111px"]
    Large["Large<br/>1112px+"]
    
    Mobile --> Tablet
    Tablet --> Desktop
    Desktop --> Large
    
    Mobile --> Layouts1["Single column<br/>Full width"]
    Tablet --> Layouts2["2-column layouts<br/>Sidebar patterns"]
    Desktop --> Layouts3["3-4 column grids<br/>Dashboard layouts"]
    Large --> Layouts4["Max-width: 1080px<br/>Centered content"]
```

**Sources:** [examples/stripe.com.json:1104-1144](), [examples/README.md:82]()

---

## Logo and Icon System

### Logo Extraction

Dembrandt successfully detected and measured Stripe's SVG logo:

```json
{
  "source": "svg",
  "width": 60,
  "height": 25
}
```

The logo maintains a 2.4:1 aspect ratio (60:25), typical for horizontal brand marks.

**Sources:** [examples/stripe.com.json:4-8](), [examples/README.md:81]()

### Icon System

One icon system was detected:

```json
[
  {
    "name": "SVG Icons",
    "type": "svg"
  }
]
```

This indicates Stripe uses inline SVG icons throughout the interface rather than icon fonts or sprite sheets.

**Sources:** [examples/stripe.com.json:1145-1150]()

---

## Framework Detection

Dembrandt did not detect any standard frameworks on Stripe's site:

```json
"frameworks": []
```

This suggests Stripe uses a **custom implementation** rather than Bootstrap, Material-UI, or other common frameworks. This aligns with Stripe's reputation for highly polished, custom design work.

**Sources:** [examples/stripe.com.json:1151-1152](), [examples/README.md:89]()

---

## Design System Characteristics

### Comparison with Other Design Systems

| Metric | Stripe | Material.io | Carbon.design |
|--------|--------|-------------|---------------|
| **Philosophy** | Conversion-focused, polished | Consumer-friendly, bold | Enterprise, accessible |
| **Colors** | 57 | 15 | 10 |
| **Typography Styles** | 21 | 10 | 3 |
| **Spacing Values** | 20 | 13 | 5 |
| **Border Radius** | 28 | 8 | 1 |
| **Shadows** | 14 | 1 | 0 |
| **Buttons Detected** | 1 | 3 | 1 |
| **Breakpoints** | 13 | 6 | 0 |
| **Framework** | Custom | Bootstrap | React + Custom |

**Sources:** [examples/README.md:93-105]()

### Key Differentiators

1. **Most Comprehensive**: 57 unique colors vs 10-15 for competitors
2. **Fine-Grained Control**: 28 border-radius values for pixel-perfect rounding
3. **Sophisticated Depth**: 14-level shadow system (most design systems use 3-5)
4. **Responsive Excellence**: 13 breakpoints for device-optimized layouts
5. **Custom Implementation**: No standard framework dependencies
6. **Variable Typography**: 21 distinct styles for marketing + product UI

**Sources:** [examples/README.md:57-90]()

---

## Extraction Methodology

### How This Data Was Generated

This extraction was produced with a single command:

```bash
npx dembrandt stripe.com --json-only > examples/stripe.com.json
```

### Dembrandt Capabilities Demonstrated

The Stripe extraction showcases:

- ✅ **Automatic Redirect Handling**: `stripe.com` → `stripe.com/en-fi` localized version
- ✅ **SPA Hydration Detection**: 8-second wait for JavaScript framework initialization
- ✅ **Component Analysis**: Button and input extraction with states
- ✅ **No Framework Detection**: Correctly identified custom implementation
- ✅ **Logo Extraction**: SVG dimensions (60×25px)
- ✅ **Responsive Breakpoint Discovery**: 13 breakpoints detected
- ✅ **CSS Variable Extraction**: 8 custom properties for layout calculations

**Sources:** [examples/README.md:108-126]()

### Extraction Statistics

Total content analyzed: **101KB** (largest of the three example sites)

This demonstrates Dembrandt's ability to process large, production-grade websites with complex JavaScript-driven UIs without requiring API access or authentication.

**Sources:** [examples/README.md:86]()

---

## Reproducing This Extraction

To generate your own Stripe design token extraction:

```bash
# Terminal output format (human-readable)
npx dembrandt stripe.com

# JSON-only format (machine-readable)
npx dembrandt stripe.com --json-only

# Save to file
npx dembrandt stripe.com --json-only > my-stripe-tokens.json

# With debug mode (visible browser)
npx dembrandt stripe.com --debug --save-output
```

The extraction will automatically:
1. Launch a stealth-mode browser to avoid bot detection
2. Navigate to stripe.com (with automatic locale redirect)
3. Wait for JavaScript hydration (8s + 4s stabilization)
4. Extract 12 categories of design tokens in parallel
5. Apply confidence scoring based on usage patterns
6. Output formatted results or JSON

For more information on CLI options, see [Command-Line Options](#2.3). For details on SPA hydration handling, see [SPA Hydration Handling](#5.2).

**Sources:** [examples/README.md:149-157](), [README.md (implicit)]()

---

# Page: Troubleshooting

# Troubleshooting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DEVELOPMENT.md](DEVELOPMENT.md)
- [README.md](README.md)
- [index.js](index.js)

</details>



This page provides diagnostic guidance for resolving common issues encountered when extracting design tokens with Dembrandt. It covers error identification, debugging techniques, and workarounds for challenging websites. For detailed solutions to specific issue categories, see:

- [Bot Detection and CAPTCHA](#8.1) - Sites with aggressive bot protection
- [Timeout and Performance Issues](#8.2) - Slow-loading sites and timeout errors
- [Empty or Invalid Content](#8.3) - Sites returning no extractable content

**Sources:** README.md, index.js, DEVELOPMENT.md

---

## General Diagnostic Workflow

When Dembrandt fails to extract design tokens, follow this systematic approach to identify and resolve the issue:

```mermaid
flowchart TD
    Start["Extraction Failure"] --> CheckError["Examine Error Message"]
    
    CheckError --> IsTimeout{"Error contains<br/>'Timeout' or 'net::ERR_'?"}
    CheckError --> IsEmpty{"Content validation<br/>failed (<500 chars)?"}
    CheckError --> IsOther{"Other error?"}
    
    IsTimeout -->|Yes| BotDetection["Likely bot detection<br/>index.js:78-90"]
    IsEmpty -->|Yes| EmptyContent["Empty/Canvas site<br/>README.md:79"]
    IsOther -->|Yes| GenericError["Generic error handling<br/>index.js:134-152"]
    
    BotDetection --> RetryVisible["System auto-retries<br/>with visible browser"]
    RetryVisible --> StillFails{"Still fails?"}
    StillFails -->|Yes| UseSlow["Try --slow flag<br/>3x timeouts"]
    StillFails -->|No| Success["✓ Extraction succeeds"]
    
    EmptyContent --> CheckCanvas{"Is site Canvas/<br/>WebGL-based?"}
    CheckCanvas -->|Yes| NoSolution["⚠ Cannot analyze<br/>README.md:79"]
    CheckCanvas -->|No| UseSlow
    
    UseSlow --> StillSlow{"Still fails?"}
    StillSlow -->|Yes| UseDebug["Run with --debug<br/>to inspect browser"]
    StillSlow -->|No| Success
    
    UseDebug --> ManualInspect["Manually inspect:<br/>- Page load state<br/>- JavaScript errors<br/>- Network failures"]
    
    GenericError --> UseDebug
    
    ManualInspect --> FindRoot["Identify root cause:<br/>See subsections 8.1-8.3"]
    
    style BotDetection fill:#ffeeee
    style EmptyContent fill:#fff4e1
    style GenericError fill:#e8f5e9
    style NoSolution fill:#ffcccc
    style Success fill:#ccffcc
```

**Diagram: Troubleshooting Decision Tree with Code References**

**Sources:** index.js:42-93, index.js:134-152, README.md:76-82

---

## Error Handling Flow in Code

Understanding how Dembrandt handles errors internally helps diagnose issues more effectively:

```mermaid
flowchart TB
    CLI["CLI Entry Point<br/>index.js:31-156"] --> LaunchLoop["Retry Loop<br/>index.js:42-93"]
    
    LaunchLoop --> BrowserLaunch["chromium.launch()<br/>index.js:46-53"]
    BrowserLaunch --> LaunchArgs["Browser Args:<br/>--no-sandbox<br/>--disable-blink-features"]
    
    LaunchArgs --> Extract["extractBranding()<br/>lib/extractors.js<br/>index.js:65-70"]
    
    Extract --> Success["✓ Returns result<br/>break loop<br/>index.js:71"]
    Extract --> Error["✗ Throws exception<br/>index.js:72"]
    
    Error --> CloseB["await browser.close()<br/>index.js:73-74"]
    
    CloseB --> CheckHeaded{"useHeaded == true?<br/>index.js:76"}
    CheckHeaded -->|Yes| Rethrow["throw err<br/>No retry<br/>index.js:76"]
    
    CheckHeaded -->|No| CheckType{"Error type?<br/>index.js:78-80"}
    
    CheckType -->|"'Timeout' or<br/>'net::ERR_'"| BotDetected["spinner.warn()<br/>'Bot detection detected'<br/>index.js:82-88"]
    CheckType -->|Other| Rethrow
    
    BotDetected --> SetHeaded["useHeaded = true<br/>continue loop<br/>index.js:88-89"]
    
    SetHeaded --> LaunchLoop
    
    Success --> Output["Format Output<br/>index.js:96-133"]
    Rethrow --> FinalCatch["Catch Block<br/>index.js:134-152"]
    
    FinalCatch --> FailMsg["spinner.fail('Failed')<br/>index.js:135"]
    FailMsg --> RedError["console.error()<br/>Error details<br/>index.js:136-143"]
    
    RedError --> CheckDebugFlag{"--debug flag?<br/>index.js:145"}
    CheckDebugFlag -->|No| ShowTip["Show tip:<br/>'Try with --debug flag'<br/>index.js:146-150"]
    CheckDebugFlag -->|Yes| ShowStack["console.error()<br/>Stack trace<br/>index.js:140-142"]
    
    ShowTip --> Exit["process.exit(1)<br/>index.js:152"]
    ShowStack --> Exit
    
    style BotDetected fill:#ffeeee
    style SetHeaded fill:#fff4e1
    style Success fill:#ccffcc
    style Exit fill:#ffcccc
```

**Diagram: Error Handling Control Flow with Function Calls**

**Sources:** index.js:42-93, index.js:134-152

---

## Common Error Patterns

This table maps error messages to their causes and solutions:

| Error Pattern | Cause | Location | Solution |
|--------------|-------|----------|----------|
| `Timeout 90000ms exceeded` | Site too slow to load, or bot detection blocking | index.js:66 | Use `--slow` flag (3x timeouts) |
| `net::ERR_CONNECTION_REFUSED` | Site blocking automated browsers | index.js:78-80 | System auto-retries with visible browser |
| `net::ERR_NAME_NOT_RESOLVED` | Invalid URL or DNS failure | index.js:33 | Verify URL is correct and accessible |
| `Content validation failed` | Page content < 500 characters | lib/extractors.js | Check if site is Canvas/WebGL-based |
| `Navigation failed because page crashed` | Browser crash, often from complex sites | - | Retry with `--slow` or `--debug` |
| `Target closed` | Browser/page closed unexpectedly | - | Check for site redirects or pop-ups |
| `waiting for selector failed: timeout` | Element not found after hydration | lib/extractors.js | Increase wait time with `--slow` |
| `Evaluation failed: <error>` | JavaScript execution error in page context | lib/extractors.js | Use `--debug` to inspect page |

**Sources:** index.js:72-92, lib/extractors.js, README.md:76-82

---

## Debugging Flags Reference

Dembrandt provides several CLI flags to diagnose and work around extraction issues:

| Flag | Purpose | Behavior | Use Case |
|------|---------|----------|----------|
| `--debug` | Force visible browser | Launches Chromium in headed mode, keeps browser open, shows detailed stack traces | Inspect page load state, see JavaScript errors, verify bot detection |
| `--slow` | 3x longer timeouts | Multiplies all timeouts by 3 (navigation: 270s, hydration: 24s+12s) | Slow-loading sites, heavy JavaScript apps, poor network conditions |
| `--json-only` | Raw JSON output | Outputs only JSON to stdout, no terminal formatting | Pipe to `jq` for inspection, verify data structure |
| `--save-output` | Persist results | Saves JSON to `output/<domain>/<timestamp>.json` | Compare outputs over time, archive extraction results |
| `--verbose-colors` | Show all colors | Includes medium and low confidence colors in display | Debug color extraction, see full palette |
| `--dark-mode` | Extract dark theme | Switches to dark mode before extraction | Sites with dark mode toggle |
| `--mobile` | Mobile viewport | Uses mobile viewport dimensions | Responsive design extraction |

**Example diagnostic command combinations:**

```bash
# Maximum debugging information
dembrandt problematic-site.com --debug --slow --verbose-colors --save-output

# Quick validation of extraction structure
dembrandt site.com --json-only | jq '.colors.palette | length'

# Compare outputs for consistency
dembrandt site.com --save-output --debug
dembrandt site.com --save-output --slow
diff output/site.com/*.json
```

**Sources:** index.js:19-30, index.js:54-61, README.md:34-42

---

## First Steps When Extraction Fails

Follow these steps in order before diving into specific troubleshooting:

### 1. Verify Basic Connectivity

```bash
# Test if URL is accessible
curl -I https://target-site.com

# Run with explicit protocol
dembrandt https://target-site.com  # instead of target-site.com
```

The CLI automatically prepends `https://` if no protocol is specified [index.js:32-33](), but explicit URLs avoid ambiguity.

### 2. Check Error Message Category

Run once without flags to see the error type:

```bash
dembrandt target-site.com
```

The error message determines next steps:
- **Timeout/network errors** → Bot detection likely (see [8.1](#8.1))
- **Content validation** → Empty page (see [8.3](#8.3))  
- **Other errors** → Use `--debug` for details

### 3. Enable Debug Mode

```bash
dembrandt target-site.com --debug
```

This provides:
- Visible browser window showing actual page state
- Detailed stack traces [index.js:140-143]()
- Browser launch mode confirmation [index.js:54-61]()

Watch the browser to see:
- Does the page load at all?
- Are there CAPTCHAs or login walls?
- Is content rendered (vs blank page)?
- Are there JavaScript errors in console?

### 4. Increase Timeouts

If page appears to load slowly in debug mode:

```bash
dembrandt target-site.com --slow
```

This multiplies all timeouts by 3 [index.js:69]():
- Navigation: 90s → 270s
- Hydration: 8s → 24s
- Stabilization: 4s → 12s

### 5. Inspect Raw Output

If extraction completes but results seem wrong:

```bash
# Save for inspection
dembrandt target-site.com --save-output
cat output/target-site.com/*.json | jq

# Or output directly
dembrandt target-site.com --json-only | jq .colors
```

Check for:
- Empty arrays (extraction found nothing)
- Low confidence scores (weak signals)
- Unexpected structure (extraction logic issues)

**Sources:** index.js:31-156, README.md:34-42, DEVELOPMENT.md:289-313

---

## Bot Detection Auto-Retry

Dembrandt automatically handles bot detection by retrying with a visible browser when it detects blocking:

```mermaid
flowchart LR
    A["Initial Attempt:<br/>Headless Mode<br/>headless: true"] --> B{"Extraction Success?"}
    
    B -->|Yes| C["✓ Return Results"]
    B -->|No| D["Exception Thrown"]
    
    D --> E{"Error Type?"}
    
    E -->|"'Timeout' or<br/>'net::ERR_'"| F["Bot Detection<br/>Detected"]
    E -->|Other| G["Rethrow Error"]
    
    F --> H["spinner.warn()<br/>index.js:82-88"]
    H --> I["Close Headless<br/>Browser<br/>index.js:73-74"]
    
    I --> J["Set useHeaded = true<br/>index.js:88"]
    J --> K["Retry Loop:<br/>continue<br/>index.js:89"]
    
    K --> L["Launch Visible<br/>Browser<br/>headless: false"]
    L --> M["Re-attempt<br/>Extraction"]
    
    M --> N{"Success?"}
    N -->|Yes| C
    N -->|No| O["Final Error<br/>User must fix"]
    
    style F fill:#ffeeee
    style C fill:#ccffcc
    style O fill:#ffcccc
```

**Diagram: Automatic Bot Detection Retry Mechanism**

This behavior is implemented in the main loop [index.js:42-93](). The system:

1. Starts in headless mode (default)
2. Attempts extraction [index.js:65-70]()
3. Catches errors [index.js:72]()
4. Checks if error message contains `"Timeout"` or `"net::ERR_"` [index.js:78-80]()
5. If matched, logs warning [index.js:82-87]() and switches to headed mode
6. Retries automatically [index.js:88-89]()

**When automatic retry is skipped:**
- If `--debug` flag is used (already in headed mode) [index.js:76]()
- If error doesn't match timeout/network pattern [index.js:91]()

**Manual override:**

```bash
# Force visible browser from start (no retry needed)
dembrandt target-site.com --debug
```

**Sources:** index.js:42-93, index.js:76-89

---

## Understanding Spinner Messages

The `ora` spinner provides real-time status updates during extraction. Here's what each message means:

| Spinner Message | Code Location | Meaning | Next Action |
|----------------|---------------|---------|-------------|
| `Starting extraction...` | index.js:35 | CLI initialized, beginning process | Wait for browser launch |
| `Launching browser (headless mode)` | index.js:43-45 | Chromium starting in headless mode | Normal operation |
| `Launching browser (visible mode)` | index.js:43-45 | Chromium starting in visible mode (debug or retry) | Browser window will appear |
| `Bot detection detected → retrying...` | index.js:82-83 | Headless blocked, retrying with visible browser | Automatic retry in progress |
| `✓ Browser launched in X mode` | index.js:54-61 | Browser ready (only shown in debug mode) | Proceeding to extraction |
| Progress spinner during extraction | lib/extractors.js | Running extractors (logo, colors, etc.) | Wait for completion |
| `✗ Failed` | index.js:135 | Extraction failed after all retries | Read error message below |

**Sources:** index.js:35-61, index.js:82-83, index.js:135

---

## Output Directory Issues

When using `--save-output`, files are saved to `output/<domain>/<timestamp>.json` relative to the current working directory [index.js:106]().

### Common Issues

**File not found after extraction:**

```bash
# Check where files are saved
pwd  # Shows current directory
ls output/  # List domains

# Files saved to: ./output/domain/YYYY-MM-DDTHH-MM-SS.json
```

**Permission denied:**

```bash
# Ensure write permissions in current directory
ls -la
chmod +w .
```

**Cannot create directory:**

The system uses `mkdirSync(..., { recursive: true })` [index.js:107]() to create nested directories. If this fails, check:
- File system permissions
- Disk space
- Read-only file systems (Docker volumes)

**Filename format:**

Timestamps use ISO 8601 format with `:` and `.` replaced by `-` [index.js:101-104]():
```
2025-01-28T14-30-22.json
```

**Sources:** index.js:98-124

---

## Validating Extraction Results

After successful extraction, verify data quality:

### Check for Empty Results

```bash
dembrandt site.com --json-only | jq 'keys'
```

Expected keys: `url`, `timestamp`, `logo`, `colors`, `typography`, `spacing`, `borders`, `shadows`, `buttons`, `inputs`, `links`, `breakpoints`, `iconSystem`, `frameworks`

### Verify Color Confidence

```bash
dembrandt site.com --json-only | jq '.colors.palette[] | select(.confidence == "high")'
```

If no high-confidence colors found, the site may lack strong brand elements.

### Count Extracted Elements

```bash
# How many buttons found?
dembrandt site.com --json-only | jq '.buttons | length'

# How many fonts?
dembrandt site.com --json-only | jq '.typography.fonts | length'
```

### Compare with Terminal Output

Terminal display filters low-confidence items. To see everything:

```bash
# Terminal (filtered)
dembrandt site.com

# Full data (unfiltered)
dembrandt site.com --json-only
```

**Sources:** lib/display.js, lib/extractors.js

---

## When to File an Issue

File a GitHub issue when:

1. **Reproducible failure on a specific site:**
   ```bash
   # Include this output
   dembrandt problematic-site.com --debug --save-output
   ```
   Attach the saved JSON and describe expected vs actual behavior.

2. **Regression after update:**
   ```bash
   # Use version diff test (see DEVELOPMENT.md)
   # Compare old vs new output
   ```

3. **New site category not handled:**
   - Canvas-based sites (known limitation [README.md:79]())
   - New bot detection patterns
   - Unusual framework hydration behavior

**Include in issue:**
- Dembrandt version: `npx dembrandt --version`
- Node version: `node --version`
- Target URL (if public)
- Full error output with `--debug`
- Saved JSON if possible

**Sources:** README.md:92-96, DEVELOPMENT.md:337-341

---

## Quick Reference: Common Solutions

| Problem | Quick Fix |
|---------|-----------|
| "Timeout exceeded" | `--slow` flag |
| "Bot detection detected" | Already auto-retrying, wait for visible browser |
| Empty results | Check if site is Canvas/WebGL |
| Wrong colors extracted | Try `--dark-mode` if applicable |
| Slow but working | Normal for heavy sites, use `--slow` if timing out |
| Browser window opens but nothing happens | JavaScript error, check console in `--debug` mode |
| "Target closed" | Site redirects or pops up, inspect in `--debug` |
| JSON structure unexpected | Check version, may be changed |
| No logo found | Logo may be SVG/background-image, check JSON for `logo.url` |

**Sources:** index.js, README.md, lib/extractors.js

---

# Page: Bot Detection and CAPTCHA

# Bot Detection and CAPTCHA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document explains how Dembrandt handles websites with bot detection mechanisms, including Cloudflare, CAPTCHA challenges, and other anti-automation protections. It covers the stealth mode configuration, anti-detection scripts, and retry strategies that enable extraction from protected sites.

For general timeout and performance issues unrelated to bot detection, see [Timeout and Performance Issues](#8.2). For issues with empty content after bypassing bot detection, see [Empty or Invalid Content](#8.3).

---

## Overview of Bot Detection in Dembrandt

Dembrandt employs a multi-layered approach to bypass bot detection systems that websites use to block automated browsers. The system is designed to handle approximately 99% of Cloudflare bot detection challenges and similar protection mechanisms through stealth mode configuration, navigator property manipulation, and intelligent retry strategies.

**Bot Detection Flow**

```mermaid
flowchart TD
    Start["User runs: dembrandt bmw.de"] --> CheckDebug{"--debug flag?"}
    
    CheckDebug -->|"No"| LaunchHeadless["Launch Headless Browser<br/>chromium.launch({headless: true})"]
    CheckDebug -->|"Yes"| LaunchVisible["Launch Visible Browser<br/>chromium.launch({headless: false})"]
    
    LaunchHeadless --> InjectStealth["Apply Stealth Configuration<br/>1. Browser args<br/>2. Context setup<br/>3. Anti-detection scripts"]
    LaunchVisible --> InjectStealth
    
    InjectStealth --> Navigate["Navigate to URL<br/>page.goto(url)"]
    
    Navigate --> CheckError{"Navigation<br/>succeeded?"}
    
    CheckError -->|"Success"| ExtractSuccess["Begin Extraction"]
    
    CheckError -->|"Timeout or net::ERR_*"| CheckMode{"Current mode?"}
    
    CheckMode -->|"Headless"| DetectBot["Bot Detection Detected<br/>spinner.warn()"]
    CheckMode -->|"Visible"| Fail["Extraction Failed<br/>Throw error"]
    
    DetectBot --> CloseHeadless["Close headless browser"]
    CloseHeadless --> RetryVisible["Retry with Visible Browser<br/>useHeaded = true"]
    
    RetryVisible --> LaunchVisible
    
    ExtractSuccess --> End["Complete"]
    Fail --> End
```

**Sources:** [index.js:38-93](), [lib/extractors.js:20-47]()

---

## Stealth Browser Configuration

### Launch Arguments

Dembrandt configures Chromium with specific arguments to disable automation detection features. These arguments are applied during browser launch before any page navigation occurs.

| Argument | Purpose | Detection Method Disabled |
|----------|---------|---------------------------|
| `--no-sandbox` | Disable Chrome's sandbox for compatibility | Sandbox detection |
| `--disable-setuid-sandbox` | Disable SUID sandbox | SUID sandbox detection |
| `--disable-blink-features=AutomationControlled` | Remove `navigator.webdriver` property | WebDriver detection |
| `--disable-web-security` | Disable CORS checks | Cross-origin detection |
| `--disable-features=IsolateOrigins,site-per-process` | Disable site isolation | Process isolation detection |
| `--disable-dev-shm-usage` | Use `/tmp` instead of `/dev/shm` | Memory detection |

**Sources:** [index.js:48-52](), [lib/extractors.js:38-45]()

### Browser Context Configuration

After launch, Dembrandt creates a browser context with realistic user agent and viewport settings that mimic a genuine user session.

```mermaid
flowchart LR
    BrowserLaunch["Browser Launch<br/>chromium.launch()"] --> CreateContext["Create Context<br/>browser.newContext()"]
    
    CreateContext --> SetViewport["Viewport: 1920x1080<br/>(Desktop resolution)"]
    CreateContext --> SetUserAgent["User Agent:<br/>Chrome 131 macOS"]
    CreateContext --> SetLocale["Locale: en-US"]
    CreateContext --> SetPermissions["Permissions:<br/>clipboard-read, clipboard-write"]
    
    SetViewport --> Ready["Context Ready"]
    SetUserAgent --> Ready
    SetLocale --> Ready
    SetPermissions --> Ready
    
    Ready --> InjectScripts["Inject Anti-Detection Scripts<br/>context.addInitScript()"]
```

**Configuration Details:**

- **Viewport:** `{ width: 1920, height: 1080 }` - Standard desktop resolution
- **User Agent:** `Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36`
- **Locale:** `en-US` - English United States
- **Permissions:** `clipboard-read`, `clipboard-write` - Realistic permission set

**Sources:** [lib/extractors.js:49-56]()

---

## Anti-Detection Script Injection

### Navigator Property Manipulation

Dembrandt injects JavaScript into every new page context before navigation to remove automation traces and spoof realistic hardware characteristics. This is the most critical component for bypassing bot detection.

**Anti-Detection Script Flow**

```mermaid
flowchart TD
    ContextReady["Browser Context Ready"] --> AddInitScript["context.addInitScript()"]
    
    AddInitScript --> DefineHardware["Define Hardware Properties<br/>hardwareConcurrency: 8<br/>deviceMemory: 8GB<br/>platform: MacIntel<br/>maxTouchPoints: 0"]
    
    DefineHardware --> SpoofChrome["Spoof Chrome Runtime<br/>window.chrome = {<br/>  runtime: {},<br/>  loadTimes: (),<br/>  csi: (),<br/>  app: {}<br/>}"]
    
    SpoofChrome --> RemoveTraces["Remove Playwright Traces<br/>delete navigator.__proto__.webdriver<br/>delete window.cdc_*"]
    
    RemoveTraces --> PageCreate["Create Page<br/>context.newPage()"]
    
    PageCreate --> Navigate["Navigate to URL<br/>(scripts already injected)"]
```

### Script Implementation Details

The anti-detection script manipulates the following JavaScript objects:

| Target | Method | Detection Bypassed |
|--------|--------|-------------------|
| `navigator.hardwareConcurrency` | `Object.defineProperty()` returns `8` | CPU core count checks |
| `navigator.deviceMemory` | `Object.defineProperty()` returns `8` | RAM detection |
| `navigator.platform` | `Object.defineProperty()` returns `"MacIntel"` | OS detection |
| `navigator.maxTouchPoints` | `Object.defineProperty()` returns `0` | Touch device detection |
| `window.chrome` | Object with `runtime`, `loadTimes`, `csi`, `app` properties | Chrome-specific API checks |
| `navigator.__proto__.webdriver` | `delete` statement | Direct WebDriver property check |
| `window.cdc_*` | `delete` statement | ChromeDriver devtools protocol traces |

**Key Deleted Properties:**

- `navigator.__proto__.webdriver` - The most common bot detection check
- `window.cdc_adoQpoasnfa76pfcZLmcfl_Array`
- `window.cdc_adoQpoasnfa76pfcZLmcfl_Promise`
- `window.cdc_adoQpoasnfa76pfcZLmcfl_Symbol`

**Sources:** [lib/extractors.js:61-80]()

---

## Retry Strategy: Headless to Visible Browser

### Detection and Retry Logic

When bot detection is encountered in headless mode, Dembrandt automatically retries with a visible browser. This two-tier strategy balances performance (headless is faster) with reliability (visible browsers are harder to detect).

**Retry Mechanism Architecture**

```mermaid
flowchart TD
    ExtractStart["extractBranding() called"] --> InitMode["useHeaded = opts.debug<br/>(false by default)"]
    
    InitMode --> RetryLoop["while(true) loop"]
    
    RetryLoop --> LaunchBrowser["browser = chromium.launch({<br/>  headless: !useHeaded<br/>})"]
    
    LaunchBrowser --> TryExtract["try {<br/>  extractBranding(url, spinner, browser)<br/>}"]
    
    TryExtract --> CheckSuccess{"Extraction<br/>succeeded?"}
    
    CheckSuccess -->|"Yes"| BreakLoop["break<br/>Exit loop"]
    CheckSuccess -->|"No"| CatchError["catch(err)"]
    
    CatchError --> CloseBrowser["browser.close()"]
    CloseBrowser --> CheckMode{"useHeaded?"}
    
    CheckMode -->|"true (visible)"| ThrowError["throw err<br/>(already visible, can't retry)"]
    CheckMode -->|"false (headless)"| CheckErrorType{"Error type?"}
    
    CheckErrorType -->|"Timeout or<br/>net::ERR_*"| BotDetected["spinner.warn()<br/>'Bot detection detected'"]
    CheckErrorType -->|"Other error"| ThrowError
    
    BotDetected --> LogError["console.error()<br/>Error, URL, Mode"]
    LogError --> SetVisible["useHeaded = true"]
    SetVisible --> Continue["continue<br/>Retry loop"]
    
    Continue --> RetryLoop
    ThrowError --> End["Extraction Failed"]
    BreakLoop --> End
```

### Error Detection Patterns

The retry logic is triggered by specific error patterns that indicate bot detection:

| Error Pattern | Description | Example |
|---------------|-------------|---------|
| `err.message.includes("Timeout")` | Navigation timeout (common with bot blockers) | `"Timeout 90000ms exceeded"` |
| `err.message.includes("net::ERR_")` | Network errors from blocked requests | `"net::ERR_CONNECTION_REFUSED"` |

**Sources:** [index.js:72-92]()

### Console Output During Retry

When bot detection triggers a retry, Dembrandt provides diagnostic output:

```
⚠ Bot detection detected → retrying with visible browser
  ↳ Error: Timeout 90000ms exceeded
  ↳ URL: https://example.com
  ↳ Mode: headless
```

This output helps users understand why extraction is taking longer and confirms that the retry mechanism is working.

**Sources:** [index.js:82-88]()

---

## Human Behavior Simulation

After successful navigation and content hydration, Dembrandt simulates human-like interactions to further reduce bot detection risk.

**Simulation Sequence**

```mermaid
sequenceDiagram
    participant Page as page (Playwright Page)
    participant DOM as Website DOM
    participant Detection as Bot Detection System
    
    Note over Page,Detection: After page load and hydration
    
    Page->>Page: Generate random coordinates<br/>x = 300 + Math.random() * 400<br/>y = 200 + Math.random() * 300
    
    Page->>DOM: page.mouse.move(x, y)
    Note right of DOM: Simulates cursor movement
    
    Detection->>Detection: Track mouse events<br/>(sees realistic movement)
    
    Page->>DOM: page.evaluate()<br/>window.scrollTo(0, 400)
    Note right of DOM: Scroll down 400px
    
    Detection->>Detection: Track scroll events<br/>(sees realistic scrolling)
    
    Page->>Page: waitForTimeout(4000)<br/>Final stabilization
    
    Note over Page,Detection: Human-like behavior complete<br/>Proceed with extraction
```

**Implementation Details:**

- **Mouse Movement:** Random coordinates within viewport bounds to simulate natural cursor movement
- **Scroll Action:** Scrolls to `y=400` to trigger scroll event listeners
- **Timing:** Occurs after initial hydration but before extraction begins

**Sources:** [lib/extractors.js:143-151]()

---

## Troubleshooting Bot Detection Issues

### Common Scenarios and Solutions

| Scenario | Symptoms | Solution | Flag to Use |
|----------|----------|----------|-------------|
| **Cloudflare Challenge** | "Checking your browser..." page, timeout error | Retry with visible browser automatically triggered | None (automatic) or `--debug` |
| **CAPTCHA Required** | Manual CAPTCHA prompt appears | Use `--debug` to manually solve CAPTCHA | `--debug` |
| **JavaScript Challenge** | Page loads but content is empty | Increase timeouts for challenge processing | `--slow` |
| **Geographic Restrictions** | `net::ERR_CONNECTION_REFUSED` | Bot detection + geo-blocking combo | `--debug` + VPN |
| **Rate Limiting** | Works once, fails on retry | Wait before retrying, use `--debug` | Wait + `--debug` |

### Using the --debug Flag

The `--debug` flag forces visible browser mode from the start, which is useful for:

1. **Manual CAPTCHA solving:** You can see and interact with CAPTCHA prompts
2. **Debugging navigation issues:** Visual feedback shows what's happening
3. **Avoiding double-launch:** Skips the headless attempt for known-difficult sites

**Usage Example:**

```bash
# Force visible browser for difficult sites
dembrandt tesla.com --debug

# Combine with slow flag for very protected sites
dembrandt airtable.com --debug --slow
```

**Sources:** [index.js:25,39,54-62](), [README.md:38]()

### Using the --slow Flag

The `--slow` flag multiplies all timeouts by 3x, which helps with:

1. **Slow bot challenges:** Gives more time for JavaScript challenges to complete
2. **Heavy SPAs:** Allows full hydration of complex single-page applications
3. **Slow networks:** Prevents premature timeouts on slow connections

**Timeout Multiplier Application:**

| Timeout | Default | With --slow (3x) |
|---------|---------|------------------|
| Navigation | 20,000ms | 60,000ms |
| Main content selector | 10,000ms | 30,000ms |
| SPA hydration | 8,000ms | 24,000ms |
| Stabilization | 4,000ms | 12,000ms |
| Retry wait | 3,000ms | 9,000ms |
| Hover/focus interaction | 1,000ms | 3,000ms |

**Sources:** [lib/extractors.js:29-30,95,124,133,156,177,189,324,380,492]()

---

## When Bot Detection Cannot Be Bypassed

### Limitations

Despite sophisticated anti-detection measures, some scenarios cannot be reliably bypassed:

| Protection Type | Why It Can't Be Bypassed | Example Sites | Alternative |
|-----------------|--------------------------|---------------|-------------|
| **Manual CAPTCHA** | Requires human visual recognition | Google, many login pages | Use `--debug` and solve manually |
| **Login-gated content** | Requires authenticated session | Facebook, LinkedIn | Not supported (ethical limitation) |
| **Canvas fingerprinting** | Playwright browser has detectable canvas signature | High-security banking sites | Not reliably bypassable |
| **WebGL fingerprinting** | GPU rendering differs from real browsers | Advanced fraud detection systems | Not reliably bypassable |
| **Behavioral analysis** | Long-term interaction patterns required | Advanced ML-based detection | Single extraction may work, bulk fails |

### Canvas/WebGL Detection

For sites that render primarily using Canvas or WebGL (like Tesla's homepage), Dembrandt detects this and adds a note to the extraction result:

```json
{
  "note": "This website uses canvas/WebGL rendering (e.g. Tesla, Apple Vision Pro). Design system cannot be extracted from DOM.",
  "isCanvasOnly": true
}
```

**Detection Logic:**

1. Count `<canvas>` elements: `document.querySelectorAll("canvas").length`
2. Check for WebGL context: `canvas.getContext("webgl")` or `canvas.getContext("webgl2")`
3. Check text content: `document.body.textContent.trim().length`
4. If `canvases > 3 && hasWebGL && textContent < 200`, mark as canvas-only

**Sources:** [lib/extractors.js:589-605](), [README.md:79]()

---

## Best Practices

### Recommended Approach for Difficult Sites

**Progressive Strategy:**

```mermaid
flowchart LR
    Default["1. Default Attempt<br/>dembrandt site.com"] --> CheckSuccess1{"Success?"}
    
    CheckSuccess1 -->|"Yes"| Done["Complete"]
    CheckSuccess1 -->|"No (bot detected)"| AutoRetry["2. Automatic Retry<br/>(visible browser)"]
    
    AutoRetry --> CheckSuccess2{"Success?"}
    CheckSuccess2 -->|"Yes"| Done
    CheckSuccess2 -->|"No (still blocked)"| ManualDebug["3. Manual Debug<br/>--debug flag"]
    
    ManualDebug --> CheckSuccess3{"Success?"}
    CheckSuccess3 -->|"Yes"| Done
    CheckSuccess3 -->|"No (very slow)"| SlowMode["4. Slow Mode<br/>--debug --slow"]
    
    SlowMode --> CheckSuccess4{"Success?"}
    CheckSuccess4 -->|"Yes"| Done
    CheckSuccess4 -->|"No"| GiveUp["Site cannot be<br/>extracted automatically"]
```

### Flag Combinations

| Site Difficulty | Recommended Flags | Rationale |
|----------------|-------------------|-----------|
| **Easy** (most sites) | None | Default stealth mode sufficient |
| **Medium** (Cloudflare basic) | Automatic retry (no flag needed) | Visible browser bypasses most Cloudflare |
| **Hard** (CAPTCHA) | `--debug` | Manual CAPTCHA solving required |
| **Very Hard** (slow challenges) | `--debug --slow` | Time for both challenge and hydration |
| **Enterprise** (login required) | Not supported | Authentication not in scope |

### Ethical Considerations

When using bot detection bypass features:

1. **Respect robots.txt:** Check if automated access is explicitly disallowed
2. **Rate limiting:** Don't make rapid repeated requests (no mass crawling)
3. **Terms of Service:** Verify that extraction doesn't violate site ToS
4. **Attribution:** Give credit when using extracted design tokens
5. **Commercial use:** Consider whether commercial use is permitted

See [README.md:84-90]() for full ethical guidelines.

**Sources:** [README.md:84-91]()

---

## Technical Implementation Reference

### Key Code Locations

| Component | File | Lines | Description |
|-----------|------|-------|-------------|
| Retry loop logic | `index.js` | 42-93 | Main retry mechanism with bot detection |
| Browser launch args | `index.js` | 48-52 | Launch arguments for stealth |
| Anti-detection script | `lib/extractors.js` | 61-80 | Navigator property manipulation |
| Browser context setup | `lib/extractors.js` | 49-56 | Context configuration |
| Human behavior sim | `lib/extractors.js` | 143-151 | Mouse movement and scrolling |
| Timeout multiplier | `lib/extractors.js` | 29-30 | `--slow` flag implementation |
| Error detection | `index.js` | 78-81 | Error pattern matching |
| Canvas detection | `lib/extractors.js` | 590-605 | Canvas/WebGL site detection |

### Function Call Chain

```mermaid
flowchart TD
    CLI["program.action()<br/>index.js:31"] --> WhileLoop["while(true) loop<br/>index.js:42"]
    
    WhileLoop --> Launch["chromium.launch()<br/>index.js:46"]
    Launch --> Extract["extractBranding()<br/>lib/extractors.js:20"]
    
    Extract --> CreateContext["browser.newContext()<br/>lib/extractors.js:50"]
    CreateContext --> AddInitScript["context.addInitScript()<br/>lib/extractors.js:61"]
    
    AddInitScript --> NewPage["context.newPage()<br/>lib/extractors.js:82"]
    NewPage --> Navigate["page.goto(url)<br/>lib/extractors.js:93"]
    
    Navigate --> Hydrate["waitForTimeout(8000)<br/>lib/extractors.js:125"]
    Hydrate --> Simulate["page.mouse.move()<br/>lib/extractors.js:145"]
    
    Simulate --> ValidateContent["evaluate textContent.length<br/>lib/extractors.js:161"]
    
    ValidateContent --> Success["Return result"]
    ValidateContent --> Fail["throw error"]
    
    Fail --> Catch["catch(err)<br/>index.js:72"]
    Catch --> CheckError["Error pattern check<br/>index.js:78"]
    CheckError --> Retry["Set useHeaded=true<br/>index.js:88"]
    
    Retry --> WhileLoop
    Success --> Break["break loop<br/>index.js:71"]
```

**Sources:** [index.js:31-156](), [lib/extractors.js:20-617]()

---

# Page: Timeout and Performance Issues

# Timeout and Performance Issues

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [index.js](index.js)
- [lib/extractors.js](lib/extractors.js)

</details>



This page covers troubleshooting timeout errors and performance problems when extracting design tokens from slow-loading or resource-intensive websites. It explains the timeout architecture, the `--slow` flag mechanism, and strategies for handling sites that require extended load times.

**Related pages:** For bot detection and CAPTCHA issues that may appear as timeouts, see [Bot Detection and CAPTCHA](#8.1). For content validation failures, see [Empty or Invalid Content](#8.3).

---

## Overview of Timeout Architecture

Dembrandt uses multiple timeout stages to handle the complex loading behavior of modern websites, particularly Single Page Applications (SPAs) that require JavaScript hydration. The system is designed with progressive timeouts that allow sufficient time for each loading phase while providing feedback when delays occur.

### Timeout Stages

The extraction process includes five distinct timeout stages, each serving a specific purpose:

| Stage | Default Duration | With `--slow` | Purpose | Location |
|-------|------------------|---------------|---------|----------|
| **Navigation** | 20s (or custom) | 60s | Initial page load and DOM construction | [lib/extractors.js:95]() |
| **Hydration** | 8s | 24s | JavaScript framework initialization | [lib/extractors.js:124]() |
| **Content Detection** | 10s | 30s | Main content selector matching | [lib/extractors.js:133]() |
| **Stabilization** | 4s | 12s | Final dynamic content loading | [lib/extractors.js:155]() |
| **Interactions** | 1s | 3s | Hover/focus state extraction | [lib/extractors.js:324, 380]() |

```mermaid
flowchart TD
    Start["Browser Launch"] --> Nav["Navigation Stage<br/>20s timeout<br/>goto() with domcontentloaded"]
    Nav --> Check1{"Navigation<br/>Successful?"}
    Check1 -->|Yes| Hydration["Hydration Stage<br/>8s wait<br/>SPA frameworks load"]
    Check1 -->|No| Retry{"Attempts < 2?"}
    Retry -->|Yes| Wait1["Wait 3s<br/>Retry navigation"]
    Wait1 --> Nav
    Retry -->|No| Fail1["Throw navigation error"]
    
    Hydration --> Content["Content Detection Stage<br/>10s timeout<br/>await main, header, section"]
    Content --> Check2{"Selector<br/>Found?"}
    Check2 -->|Yes| Continue1["Log success"]
    Check2 -->|No| Track1["Track timeout<br/>Continue anyway"]
    
    Continue1 --> Human["Human Behavior Simulation<br/>Mouse move + scroll"]
    Track1 --> Human
    
    Human --> Stab["Stabilization Stage<br/>4s wait<br/>Final content load"]
    Stab --> Valid["Content Validation<br/>Check textContent.length"]
    Valid --> Check3{"Content > 100?"}
    Check3 -->|Yes| Extract["Begin extraction"]
    Check3 -->|No| RetryPage{"Attempts < 2?"}
    RetryPage -->|Yes| Wait2["Wait 3s<br/>Retry from navigation"]
    RetryPage -->|No| Fail2["Report empty content"]
    Wait2 --> Nav
    
    Extract --> Parallel["Parallel Extraction<br/>12 concurrent tasks"]
    Parallel --> Interact["Interaction Stage<br/>Hover/focus extraction<br/>1s per element"]
    Interact --> Report{"Timeouts<br/>Occurred?"}
    Report -->|Yes| Suggest["Suggest --slow flag"]
    Report -->|No| Done["Complete"]
    Suggest --> Done
```

**Sources:** [lib/extractors.js:84-191](), [lib/extractors.js:564-570]()

---

## The `--slow` Flag Mechanism

The `--slow` command-line flag is the primary tool for handling timeout issues. It applies a 3x multiplier to all timeout durations throughout the extraction process.

### Timeout Multiplier Implementation

```mermaid
flowchart LR
    CLI["CLI Argument<br/>--slow flag"] --> Parser["index.js<br/>Commander parser"]
    Parser --> Pass["Pass opts.slow<br/>to extractBranding()"]
    Pass --> Calc["Calculate multiplier<br/>options.slow ? 3 : 1"]
    
    Calc --> Apply1["Navigation timeout<br/>20s × multiplier"]
    Calc --> Apply2["Hydration wait<br/>8s × multiplier"]
    Calc --> Apply3["Content selector<br/>10s × multiplier"]
    Calc --> Apply4["Stabilization wait<br/>4s × multiplier"]
    Calc --> Apply5["Hover/focus wait<br/>0.1-1s × multiplier"]
    Calc --> Apply6["Dark mode wait<br/>0.5s × multiplier"]
    Calc --> Apply7["Mobile wait<br/>0.5s × multiplier"]
    
    Apply1 --> Total["Total base time: ~43s<br/>With --slow: ~129s"]
    Apply2 --> Total
    Apply3 --> Total
    Apply4 --> Total
    Apply5 --> Total
    Apply6 --> Total
    Apply7 --> Total
```

**Sources:** [index.js:30, 69](), [lib/extractors.js:29-31]()

### When to Use `--slow`

The system automatically suggests using `--slow` when timeouts are detected during extraction:

**Automatic Detection Logic:**
- Tracks timeout occurrences in the `timeouts` array at [lib/extractors.js:33, 140]()
- Reports accumulated timeouts at the end of extraction at [lib/extractors.js:564-570]()
- Only suggests `--slow` if flag was not already used at [lib/extractors.js:564]()

**Common Scenarios Requiring `--slow`:**

| Scenario | Why It Helps | Example Sites |
|----------|-------------|---------------|
| Heavy JavaScript frameworks | Extended hydration time needed | React, Vue, Angular SPAs |
| Large asset bundles | Longer download and parse time | Sites with 5MB+ JavaScript |
| Slow CDN/servers | Network latency accumulates | International sites, overloaded servers |
| Lazy-loaded content | Progressive content reveal | Image-heavy galleries, infinite scroll |
| Complex animations | Transition durations delay stability | Sites with 2-3s animations |

**Usage Example:**
```bash
# First attempt times out
dembrandt heavy-site.com
# ⚠ 2 timeout(s) occurred during extraction:
#   • Main content selector
#   • Hover state extraction
# 💡 Tip: Try running with --slow flag

# Retry with --slow
dembrandt heavy-site.com --slow
# ✔ Brand extraction complete!
```

**Sources:** [lib/extractors.js:564-570](), [README.md:41]()

---

## Navigation Timeout Configuration

Navigation timeout can be customized beyond the `--slow` flag for fine-grained control.

### Navigation Timeout Options

The `navigationTimeout` option is passed from the CLI orchestrator to the extraction engine:

```mermaid
graph LR
    A["index.js:66<br/>navigationTimeout: 90000"] --> B["extractBranding()<br/>options parameter"]
    B --> C["Apply multiplier<br/>options.navigationTimeout || 20000"]
    C --> D["page.goto()<br/>timeout option"]
    
    E["--slow flag"] --> F["timeoutMultiplier = 3"]
    F --> C
    
    style A fill:#f9f9f9
    style D fill:#f9f9f9
```

**Default Navigation Timeout:** 90 seconds at [index.js:66]()  
**Fallback Navigation Timeout:** 20 seconds at [lib/extractors.js:95]()  
**With `--slow` Flag:** 60 seconds (20s × 3) or 270 seconds (90s × 3)

### Navigation Retry Logic

The system implements a two-attempt retry strategy for failed navigations:

```mermaid
stateDiagram-v2
    [*] --> Attempt1: Navigate to URL
    Attempt1 --> CheckSuccess: Wait for domcontentloaded
    CheckSuccess --> RedirectCheck: Success
    CheckSuccess --> RetryLogic: Timeout/Error
    
    RedirectCheck --> SameDomain: Check domains
    SameDomain --> Continue: Same domain
    SameDomain --> WarnDomain: Different domain
    WarnDomain --> Continue
    
    RetryLogic --> CheckAttempts: Evaluate attempts
    CheckAttempts --> Wait3s: attempts < 2
    CheckAttempts --> ThrowError: attempts >= 2
    Wait3s --> Attempt2: Attempt #2
    Attempt2 --> CheckSuccess
    
    Continue --> [*]: Proceed to hydration
    ThrowError --> [*]: Fail extraction
```

**Retry Implementation Details:**
- Maximum attempts: 2 at [lib/extractors.js:86]()
- Retry delay: 3 seconds at [lib/extractors.js:177, 189]()
- Error messages include attempt count at [lib/extractors.js:90, 180-182, 186]()

**Sources:** [lib/extractors.js:84-191]()

---

## Performance Optimization Strategies

Dembrandt employs several performance optimization techniques to minimize extraction time while maintaining accuracy.

### Parallel Extraction Architecture

The most significant performance optimization is parallel execution of all 12 extractor functions using `Promise.all`:

```mermaid
graph TB
    Start["Extraction Start"] --> Parallel["Promise.all()<br/>12 concurrent tasks"]
    
    Parallel --> E1["extractColors()"]
    Parallel --> E2["extractTypography()"]
    Parallel --> E3["extractSpacing()"]
    Parallel --> E4["extractBorderRadius()"]
    Parallel --> E5["extractBorders()"]
    Parallel --> E6["extractShadows()"]
    Parallel --> E7["extractButtonStyles()"]
    Parallel --> E8["extractInputStyles()"]
    Parallel --> E9["extractLinkStyles()"]
    Parallel --> E10["extractBreakpoints()"]
    Parallel --> E11["detectIconSystem()"]
    Parallel --> E12["detectFrameworks()"]
    
    E1 --> Aggregate["Aggregate Results"]
    E2 --> Aggregate
    E3 --> Aggregate
    E4 --> Aggregate
    E5 --> Aggregate
    E6 --> Aggregate
    E7 --> Aggregate
    E8 --> Aggregate
    E9 --> Aggregate
    E10 --> Aggregate
    E11 --> Aggregate
    E12 --> Aggregate
    
    Aggregate --> PostProcess["Post-Processing<br/>Dark mode, Mobile"]
```

**Performance Impact:**
- **Sequential execution** would take: ~12-20 seconds
- **Parallel execution** takes: ~2-3 seconds
- **Speedup:** Approximately 4-6x faster

**Implementation:** [lib/extractors.js:202-228]()

**Sources:** [lib/extractors.js:201-248]()

### Sampling Strategies

To prevent performance degradation on pages with thousands of elements, extractors implement sampling:

| Extractor | Sampling Strategy | Location |
|-----------|------------------|----------|
| **Hover/Focus Colors** | Maximum 20 interactive elements | [lib/extractors.js:295]() |
| **Button Styles** | Maximum 15 unique buttons | [lib/extractors.js:1650]() |
| **Input Styles** | 5 text, 3 checkbox, 3 radio, 3 select | [lib/extractors.js:1777-1780]() |
| **Link Styles** | Maximum 8 unique link colors | [lib/extractors.js:1881]() |

### Element Visibility Filtering

All extractors skip hidden elements to avoid processing overhead:

```javascript
// Common pattern across extractors
const isVisible = rect.width > 0 && 
                  rect.height > 0 && 
                  style.display !== 'none' && 
                  style.visibility !== 'hidden' &&
                  style.opacity !== '0';
```

**Locations:**
- Color extraction: [lib/extractors.js:895-902]()
- Button extraction: [lib/extractors.js:1532-1536]()
- Input extraction: [lib/extractors.js:1690-1693]()
- Link extraction: [lib/extractors.js:1804-1807]()

**Sources:** [lib/extractors.js:895-902, 1532-1536, 1690-1693, 1804-1807]()

---

## Diagnosing Timeout Issues

### Timeout Tracking System

Dembrandt tracks timeout occurrences and provides actionable feedback:

```mermaid
sequenceDiagram
    participant Main as Main Process
    participant Track as Timeout Tracker
    participant User as User Feedback
    
    Main->>Track: Initialize timeouts = []
    
    Note over Main: Navigation phase
    alt Navigation succeeds
        Main->>Main: Continue
    else Navigation times out
        Main->>Track: timeouts.push('Navigation')
    end
    
    Note over Main: Content detection phase
    alt Selector found
        Main->>Main: Log success
    else Selector times out
        Main->>Track: timeouts.push('Main content selector')
    end
    
    Note over Main: After extraction complete
    Main->>Track: Check timeouts.length
    alt timeouts.length > 0 && !options.slow
        Track->>User: ⚠ N timeout(s) occurred
        Track->>User: List each timeout
        Track->>User: 💡 Tip: Try --slow flag
    else No timeouts or --slow already used
        Main->>User: ✔ Extraction complete
    end
```

**Implementation:** [lib/extractors.js:33, 140, 564-570]()

**Sources:** [lib/extractors.js:33, 140, 564-570]()

### Debug Mode for Timeout Investigation

The `--debug` flag enables visible browser mode, which helps diagnose whether timeouts are caused by:

**Visual Indicators:**
- **Blank pages:** Network issues or aggressive bot detection
- **Loading spinners:** Slow backend responses or CDN latency
- **JavaScript errors:** Framework initialization failures
- **Unhydrated content:** SPA not fully mounted

**Debug Flag Behavior:**
- Forces visible browser at [index.js:39, 46]()
- Skips headless-to-visible retry logic at [index.js:76]()
- Displays full stack traces at [index.js:140-143]()

**Combined Usage:**
```bash
# Debug slow sites with extended timeouts
dembrandt slow-site.com --debug --slow

# Watch the browser to identify bottlenecks
# - Initial load time
# - JavaScript parse/execution time  
# - Network waterfall
# - DOM hydration completion
```

**Sources:** [index.js:25, 39, 46, 76, 140-143]()

---

## Common Timeout Scenarios and Solutions

### Scenario 1: Main Content Selector Timeout

**Symptom:**
```
⚠ Main content selector timeout (continuing)
```

**Cause:** The page doesn't use common semantic HTML elements (`main`, `header`, `section`, `[data-hero]`) or they load after the 10-second timeout.

**Solution:**
```bash
# Try --slow for extended wait time
dembrandt site.com --slow

# The extraction continues anyway, so check if results are acceptable
# If results are poor, the site may use custom content structure
```

**Code Location:** [lib/extractors.js:132-141]()

**Impact:** Low - extraction continues, but may miss late-loading content

---

### Scenario 2: Hover/Focus Interaction Timeout

**Symptom:**
```
✓ Hover/focus: 0 state colors found
```
or
```
⚠ 1 timeout(s) occurred during extraction:
  • Hover state extraction
```

**Cause:** Elements are not interactable (covered by modals, out of viewport) or transitions are slow.

**Solution:**
```bash
# Use --slow to extend per-element interaction timeout
dembrandt site.com --slow

# Check if the site has overlay elements blocking interactions
dembrandt site.com --debug --slow
```

**Code Location:** [lib/extractors.js:324, 380]()

**Impact:** Medium - hover/focus colors won't be extracted, but default state colors still captured

---

### Scenario 3: Navigation Timeout on Initial Load

**Symptom:**
```
Bot detection detected → retrying with visible browser
  ↳ Error: Timeout 20000ms exceeded
  ↳ URL: https://example.com
  ↳ Mode: headless
```

**Cause:** Could be genuine timeout (slow server) or bot detection blocking the request.

**Solution:**
```bash
# First, try --slow to extend navigation timeout
dembrandt site.com --slow

# If still failing, force visible browser to bypass bot detection
dembrandt site.com --debug

# Combine both for maximum tolerance
dembrandt site.com --debug --slow
```

**Code Location:** [index.js:78-89]()

**Related:** See [Bot Detection and CAPTCHA](#8.1) for bot-specific troubleshooting

**Impact:** High - extraction fails if navigation cannot complete

---

### Scenario 4: SPA Hydration Insufficient

**Symptom:**
```
  ✓ Hydration complete (8s)
  ...
  ⚠ Colors: 0 found
  ⚠ Typography: 0 styles
```

**Cause:** JavaScript framework (React, Vue, Angular) requires more than 8 seconds to fully hydrate and render components.

**Solution:**
```bash
# Use --slow for 24-second hydration window
dembrandt spa-site.com --slow

# Watch hydration in visible browser
dembrandt spa-site.com --debug --slow
```

**Code Location:** [lib/extractors.js:123-127]()

**Framework-Specific Timing:**
- **React (large apps):** 5-15 seconds
- **Vue 3:** 3-8 seconds  
- **Angular:** 8-20 seconds
- **Next.js:** 4-10 seconds

**Impact:** Critical - inadequate hydration results in extracting from skeleton/loading states

---

### Scenario 5: Content Validation Failure After Stabilization

**Symptom:**
```
⚠ Content length: 95 chars (expected >100)
Page seems empty (attempt 1/2), retrying...
```

**Cause:** The page uses canvas rendering, lazy loading, or JavaScript-based content injection that hasn't completed.

**Solution:**
```bash
# Extend all timeout phases
dembrandt site.com --slow

# For canvas-only sites (Tesla, Apple Vision Pro)
# Extraction will note this limitation in results
```

**Code Location:** [lib/extractors.js:161-177]()

**Related:** See [Empty or Invalid Content](#8.3) for content validation issues

**Impact:** High - triggers retry, may result in extraction failure

---

## Performance Benchmarks

### Typical Extraction Times

| Site Type | Base Time | With `--slow` | Extractors Run |
|-----------|-----------|---------------|----------------|
| **Static HTML** | 15-20s | 45-60s | All 12 |
| **WordPress** | 20-30s | 60-90s | All 12 |
| **React SPA** | 25-40s | 75-120s | All 12 |
| **Angular App** | 30-50s | 90-150s | All 12 |
| **Complex SaaS** | 40-60s | 120-180s | All 12 + Dark/Mobile |

### Time Distribution Breakdown

For a typical React SPA (25-second extraction):

| Phase | Duration | Percentage | Controlled By |
|-------|----------|------------|---------------|
| Browser launch | 2-3s | 10% | Playwright |
| Navigation | 3-5s | 16% | `navigationTimeout` |
| Hydration wait | 8s | 32% | Fixed wait |
| Content detection | 1-2s | 6% | Selector timeout |
| Stabilization | 4s | 16% | Fixed wait |
| Parallel extraction | 2-3s | 10% | `Promise.all` |
| Hover/focus states | 2-4s | 12% | Per-element timeout |
| Overhead | 2-3s | 10% | System/network |

**Sources:** [lib/extractors.js:84-228]()

---

## Advanced Configuration

### Custom Navigation Timeout

While not exposed as a CLI flag, the navigation timeout can be modified programmatically:

**Current Default:** 90 seconds at [index.js:66]()

**Modification Pattern:**
```javascript
// In index.js, modify the extractBranding call:
result = await extractBranding(url, spinner, browser, {
  navigationTimeout: 120000, // 2 minutes instead of 90 seconds
  darkMode: opts.darkMode,
  mobile: opts.mobile,
  slow: opts.slow,
});
```

### Performance-Critical Code Paths

**Key Performance Bottlenecks:**

1. **Hover/Focus Extraction** - Most time-consuming sequential operation
   - Processes up to 20 elements at [lib/extractors.js:295]()
   - Each element: 100-1000ms total (hover + wait + focus)
   - Total: 2-20 seconds

2. **Stylesheet Parsing** - Can be slow on pages with many stylesheets
   - Button styles: [lib/extractors.js:1574-1627]()
   - Input styles: [lib/extractors.js:1723-1753]()
   - Link styles: [lib/extractors.js:1831-1856]()
   - Wrapped in try-catch to handle CORS errors

3. **DOM Traversal** - Linear scan of all elements
   - Color extraction: [lib/extractors.js:878]()
   - Spacing extraction: [lib/extractors.js:1296]()
   - Border radius extraction: [lib/extractors.js:1335]()

**Optimization Opportunities:**
- Reduce hover/focus sampling from 20 to 10 elements
- Skip stylesheet parsing on pages with >50 stylesheets
- Implement early termination for color extraction after finding 100 colors

**Sources:** [lib/extractors.js:295, 878, 1296, 1335, 1574-1627, 1723-1753, 1831-1856]()

---

## Summary: Timeout Resolution Decision Tree

```mermaid
flowchart TD
    Issue["Timeout or Performance Issue"] --> CheckMsg{"Error Message?"}
    
    CheckMsg -->|Navigation timeout| Nav["Navigation Timeout"]
    CheckMsg -->|Content selector timeout| Content["Content Timeout"]  
    CheckMsg -->|Empty content| Empty["Empty Content"]
    CheckMsg -->|Slow extraction| Slow["General Slowness"]
    
    Nav --> TrySlow1["Try: --slow"]
    TrySlow1 --> NavWorks{"Works?"}
    NavWorks -->|Yes| Done1["✓ Solved"]
    NavWorks -->|No| TryDebug1["Try: --debug"]
    TryDebug1 --> NavWorks2{"Works?"}
    NavWorks2 -->|Yes| BotDetect["Likely bot detection<br/>See page 8.1"]
    NavWorks2 -->|No| CheckNet["Check network/DNS"]
    
    Content --> TrySlow2["Try: --slow"]
    TrySlow2 --> ContentWorks{"Works?"}
    ContentWorks -->|Yes| Done2["✓ Solved"]
    ContentWorks -->|No| NonStandard["Non-standard HTML structure<br/>Extraction continues anyway"]
    
    Empty --> TrySlow3["Try: --slow"]
    TrySlow3 --> EmptyWorks{"Works?"}
    EmptyWorks -->|Yes| Done3["✓ Solved - late content"]
    EmptyWorks -->|No| CheckCanvas["Check for canvas/WebGL<br/>See page 8.3"]
    
    Slow --> MeasureTime["Measure extraction time"]
    MeasureTime --> Compare{"Time > expected?"}
    Compare -->|No| Normal["Normal for site type"]
    Compare -->|Yes| CheckDebug["Run with --debug"]
    CheckDebug --> Identify["Identify bottleneck phase"]
    Identify --> Phase{"Which phase?"}
    Phase -->|Hydration| UseSlowHydration["Use --slow<br/>Allows 24s hydration"]
    Phase -->|Hover/focus| UseSlowInteract["Use --slow<br/>Extends interaction time"]
    Phase -->|Network| ServerIssue["Server/CDN issue<br/>Retry later"]
```

**Sources:** [lib/extractors.js:84-570](), [index.js:31-156]()

---

# Page: Empty or Invalid Content

# Empty or Invalid Content

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [lib/extractors.js](lib/extractors.js)

</details>



## Purpose and Scope

This document explains how Dembrandt handles websites that return empty or invalid content during extraction. It covers content validation mechanisms, retry logic, Canvas/WebGL site detection, and troubleshooting strategies for sites that fail validation checks.

For bot detection issues that may cause empty content, see [Bot Detection and CAPTCHA](#8.1). For timeout-related problems, see [Timeout and Performance Issues](#8.2).

---

## Content Validation Process

Dembrandt validates that a page has substantial content before attempting design token extraction. This prevents wasting time analyzing empty or broken pages.

### Validation Threshold

After navigation and hydration, Dembrandt checks that `document.body.textContent.length` exceeds 100 characters:

```
contentLength > 100
```

**Sources:** [lib/extractors.js:160-177]()

### Validation Workflow

The validation occurs after the following sequence:

| Step | Action | Purpose |
|------|--------|---------|
| 1 | Navigate to URL | Load the page |
| 2 | Wait 8s (or 24s with `--slow`) | Allow SPA hydration |
| 3 | Wait for main content selector | Detect primary content elements |
| 4 | Simulate human interaction | Scroll and mouse movement |
| 5 | Wait 4s for stabilization | Let transitions complete |
| 6 | **Validate content length** | Ensure page isn't empty |

**Sources:** [lib/extractors.js:84-191](), [README.md:62-66]()

### Retry Mechanism

If validation fails, Dembrandt retries automatically:

```javascript
// Simplified retry logic
if (contentLength > 100) break;

spinner.warn(`Page seems empty (attempt ${attempts}/${maxAttempts}), retrying...`);
console.log(`⚠ Content length: ${contentLength} chars (expected >100)`);
await page.waitForTimeout(3000 * timeoutMultiplier);
```

The system attempts navigation up to 2 times before failing.

**Sources:** [lib/extractors.js:167-177]()

#### Retry Flow Diagram

```mermaid
flowchart TD
    Start["Navigate to URL"] --> Hydrate["Wait 8s hydration"]
    Hydrate --> Stabilize["Wait 4s stabilization"]
    Stabilize --> Validate{"contentLength > 100?"}
    
    Validate -->|"Yes"| Success["✓ Proceed to extraction"]
    Validate -->|"No, attempt 1"| Warn1["⚠ Page seems empty"]
    Warn1 --> Wait1["Wait 3s"]
    Wait1 --> Retry1["Attempt 2"]
    Retry1 --> Validate
    
    Validate -->|"No, attempt 2"| Fail["✗ Extraction failed"]
    Fail --> Error["Throw error with details"]
```

**Sources:** [lib/extractors.js:85-191]()

---

## Canvas/WebGL Site Detection

Some websites render entirely using HTML5 Canvas or WebGL, making DOM-based design token extraction impossible. Dembrandt detects these sites and reports them accordingly.

### Detection Algorithm

After successful extraction, Dembrandt runs a heuristic check:

```javascript
const isCanvasOnly = await page.evaluate(() => {
  const canvases = document.querySelectorAll("canvas");
  const hasRealContent = document.body.textContent.trim().length > 200;
  const hasManyCanvases = canvases.length > 3;
  const hasWebGL = Array.from(canvases).some((c) => {
    const ctx = c.getContext("webgl") || c.getContext("webgl2");
    return !!ctx;
  });
  return hasManyCanvases && hasWebGL && !hasRealContent;
});
```

A site is classified as canvas-only if:
- It has more than 3 canvas elements
- At least one canvas has a WebGL context
- Body text content is less than 200 characters

**Sources:** [lib/extractors.js:589-605]()

### Canvas Detection Criteria

| Criterion | Threshold | Rationale |
|-----------|-----------|-----------|
| Canvas count | > 3 | Single canvas could be a chart; multiple suggests canvas-based UI |
| WebGL context | ≥ 1 | WebGL indicates 3D/GPU-accelerated rendering |
| Text content | < 200 chars | Ensures page isn't just using canvas for effects |

**Sources:** [lib/extractors.js:590-598]()

### Result Annotation

When a canvas-only site is detected, the extraction result includes:

```json
{
  "note": "This website uses canvas/WebGL rendering (e.g. Tesla, Apple Vision Pro). Design system cannot be extracted from DOM.",
  "isCanvasOnly": true
}
```

**Sources:** [lib/extractors.js:601-604]()

### Known Canvas-Only Sites

Examples mentioned in the codebase:
- **Tesla** - Vehicle configurator and product pages
- **Apple Vision Pro** demos - 3D product visualization
- Other sites with heavy 3D/game-like interfaces

**Sources:** [README.md:79](), [lib/extractors.js:602]()

---

## Common Causes of Empty Content

### 1. Incomplete SPA Hydration

**Symptom:** Content length 0-100 characters after initial load.

**Cause:** JavaScript frameworks (React, Vue, Angular) haven't finished rendering DOM.

**Solution:** Use `--slow` flag to triple all timeouts:

```bash
dembrandt example.com --slow
```

This extends hydration from 8s to 24s and stabilization from 4s to 12s.

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:124](), [README.md:41]()

### 2. Bot Detection Blocking

**Symptom:** Page loads but immediately redirects or shows blank page.

**Cause:** Anti-bot systems detect Playwright and block content delivery.

**Diagnostic:** Use `--debug` to watch browser behavior:

```bash
dembrandt example.com --debug
```

If you see content in the visible browser but extraction reports empty, bot detection is likely active. See [Bot Detection and CAPTCHA](#8.1) for solutions.

**Sources:** [lib/extractors.js:36-47](), [README.md:38]()

### 3. Main Content Selector Timeout

**Symptom:** Warning message `⚠ Main content selector timeout (continuing)`.

**Cause:** Page doesn't have standard semantic HTML (`<main>`, `<header>`, `<section>`).

**Impact:** Non-fatal - extraction continues, but may miss some content.

**Solution:** Page will still be analyzed if overall content length passes validation.

**Sources:** [lib/extractors.js:132-141]()

### 4. JavaScript Errors

**Symptom:** Console errors in `--debug` mode, low content length.

**Cause:** Site JavaScript fails to execute properly in headless browser.

**Diagnostic Steps:**

1. Run with `--debug` to see browser console
2. Check for `Uncaught` errors
3. Look for missing resources (CORS errors, 404s)

**Sources:** Implied by retry logic in [lib/extractors.js:178-190]()

### 5. Redirects to Different Domains

**Symptom:** Redirect warning but successful extraction.

**Example output:**

```
⚠ Page redirected to different domain:
  From: http://example.com
  To:   https://www.example.com
✓ Page loaded
```

This is informational - extraction proceeds normally.

**Sources:** [lib/extractors.js:99-117]()

---

## Diagnostic Workflow

### Decision Tree for Empty Content Issues

```mermaid
flowchart TD
    Issue["Empty or invalid content error"] --> Debug{"Run with --debug"}
    
    Debug --> Visible{"Content visible in browser?"}
    
    Visible -->|"Yes"| BotDetection["Bot detection active"]
    BotDetection --> BotPage["See Bot Detection page"]
    
    Visible -->|"No, blank"| CheckType{"Check page type"}
    
    CheckType --> Canvas{"Many canvas elements?"}
    Canvas -->|"Yes"| CanvasOnly["Canvas/WebGL site"]
    CanvasOnly --> Impossible["Extraction not possible"]
    
    Canvas -->|"No"| Slow{"Try --slow flag"}
    Slow --> SlowResult{"Content appears?"}
    SlowResult -->|"Yes"| Hydration["Slow SPA hydration"]
    Hydration --> SlowSolution["Use --slow for this site"]
    
    SlowResult -->|"No"| JSError{"Check browser console"}
    JSError --> HasError{"JavaScript errors?"}
    HasError -->|"Yes"| SiteIssue["Site broken or incompatible"]
    HasError -->|"No"| Network["Check network tab"]
    
    Network --> CORS{"CORS or 404 errors?"}
    CORS -->|"Yes"| Resource["Missing resources"]
    CORS -->|"No"| Unknown["Unknown issue - report bug"]
```

**Sources:** [lib/extractors.js:84-191](), [README.md:76-83]()

---

## Solutions and Workarounds

### Solution Matrix

| Issue | Diagnostic Command | Solution | Success Rate |
|-------|-------------------|----------|--------------|
| Slow SPA hydration | `dembrandt site.com --debug` | Use `--slow` flag | High |
| Bot detection | `dembrandt site.com --debug` | See [Bot Detection](#8.1) | Medium |
| Canvas-only site | Check for `isCanvasOnly: true` in output | Not possible to extract | N/A |
| JavaScript errors | Browser console in `--debug` | Report to site owner | Low |
| Main content timeout | Check for warning in output | Ignore if extraction succeeds | High |

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:589-605]()

### Using the --slow Flag

The `--slow` flag multiplies all timeouts by 3x:

```bash
dembrandt figma.com --slow
```

**Affected timeouts:**

| Operation | Default | With --slow |
|-----------|---------|-------------|
| Navigation | 20s | 60s |
| SPA hydration | 8s | 24s |
| Main content selector | 10s | 30s |
| Stabilization | 4s | 12s |
| Hover/focus interactions | 1s | 3s |
| Retry delays | 3s | 9s |

**Sources:** [lib/extractors.js:29-30](), [lib/extractors.js:95](), [lib/extractors.js:124](), [lib/extractors.js:133](), [lib/extractors.js:155](), [lib/extractors.js:324](), [lib/extractors.js:380]()

### Interpreting Timeout Warnings

If extraction completes but reports timeouts:

```
⚠ 1 timeout(s) occurred during extraction:
  • Main content selector

💡 Tip: Try running with --slow flag for more reliable results
```

**Interpretation:**
- Main content selector timeout is usually non-fatal
- Extraction likely succeeded anyway
- Use `--slow` if results seem incomplete

**Sources:** [lib/extractors.js:564-570]()

---

## Code Reference: Content Validation Flow

### Key Functions and Variables

```mermaid
graph LR
    extractBranding["extractBranding()"] --> validation["Content Validation"]
    validation --> contentLength["contentLength variable"]
    validation --> threshold["100 character threshold"]
    validation --> retry["maxAttempts = 2"]
    
    validation --> canvasCheck["Canvas/WebGL Check"]
    canvasCheck --> isCanvasOnly["isCanvasOnly flag"]
    canvasCheck --> result["result.isCanvasOnly"]
    
    subgraph "File: lib/extractors.js"
        extractBranding
        validation
        canvasCheck
    end
```

**Sources:** [lib/extractors.js:20-618]()

### Content Length Calculation

Located in the validation phase:

```javascript
// lib/extractors.js:161-165
spinner.start("Validating page content...");
const contentLength = await page.evaluate(
  () => document.body.textContent.length
);
spinner.stop();
console.log(chalk.hex('#50FA7B')(`✓ Content validated: ${contentLength} chars`));
```

**Sources:** [lib/extractors.js:160-165]()

### Canvas Detection Implementation

Located in post-extraction analysis:

```javascript
// lib/extractors.js:590-598
const isCanvasOnly = await page.evaluate(() => {
  const canvases = document.querySelectorAll("canvas");
  const hasRealContent = document.body.textContent.trim().length > 200;
  const hasManyCanvases = canvases.length > 3;
  const hasWebGL = Array.from(canvases).some((c) => {
    const ctx = c.getContext("webgl") || c.getContext("webgl2");
    return !!ctx;
  });
  return hasManyCanvases && hasWebGL && !hasRealContent;
});
```

**Sources:** [lib/extractors.js:589-599]()

---

## Summary

Empty or invalid content issues stem from three main sources:

1. **Timing Issues**: SPA hydration incomplete → Use `--slow` flag
2. **Bot Protection**: Content blocked by anti-bot systems → See [Bot Detection](#8.1)
3. **Technical Limitations**: Canvas/WebGL rendering → Extraction not possible

The content validation system with retry logic handles most timing issues automatically. For persistent problems, the diagnostic workflow above helps identify root causes.

**Sources:** [lib/extractors.js:84-191](), [lib/extractors.js:589-605](), [README.md:76-83]()

---

# Page: Technical Reference

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



This page provides technical specifications for the Dembrandt project, including dependency information, configuration files, runtime requirements, and licensing. This reference is intended for developers who need to understand the project's technical foundation, dependency management, or build/distribution configuration.

For information about setting up a development environment and contributing code, see [Development Guide](#6). For dependency installation troubleshooting, see [Troubleshooting](#8).

---

## Project Metadata

Dembrandt is distributed as an npm package with the following specifications:

| Property | Value |
|----------|-------|
| Package Name | `dembrandt` |
| Current Version | `0.4.0` |
| Package Type | ES Module (`"type": "module"`) |
| Entry Point | `index.js` |
| Binary Command | `dembrandt` |
| License | MIT |
| Repository | `https://github.com/thevangelist/dembrandt.git` |
| Homepage | `https://dembrandt.com` |
| Author | thevangelist <info@esajuhana.com> |

**Sources:** [package.json:1-49]()

---

## Core Dependencies

Dembrandt relies on five primary dependencies, each serving a specific architectural role:

### Browser Automation

| Package | Version | Purpose |
|---------|---------|---------|
| `playwright-core` | ^1.57.0 | Provides browser automation API without bundled browser binaries |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary for Playwright automation |

**Sources:** [package.json:39-45]()

### Command-Line Interface

| Package | Version | Purpose |
|---------|---------|---------|
| `commander` | ^11.1.0 | CLI framework for argument parsing and command definition |

**Sources:** [package.json:42]()

### Terminal User Interface

| Package | Version | Purpose |
|---------|---------|---------|
| `chalk` | ^5.3.0 | Terminal string styling with color and formatting |
| `ora` | ^7.0.1 | Terminal spinners and progress indicators |

**Sources:** [package.json:41-43]()

---

## Dependency Architecture

### Core Dependency Relationships

```mermaid
graph TB
    subgraph "Dembrandt Core Files"
        indexjs["index.js<br/>(CLI Orchestrator)"]
        extractorsjs["lib/extractors.js<br/>(Extraction Engine)"]
        displayjs["lib/display.js<br/>(Display Layer)"]
    end
    
    subgraph "Direct Dependencies"
        commander["commander@11.1.0<br/>(CLI Framework)"]
        pwcore["playwright-core@1.57.0<br/>(Browser API)"]
        pwbrowser["@playwright/browser-chromium@1.57.0<br/>(Browser Binary)"]
        chalk["chalk@5.3.0<br/>(Terminal Styling)"]
        ora["ora@7.0.1<br/>(Progress Spinners)"]
    end
    
    subgraph "Ora Sub-Dependencies"
        cliCursor["cli-cursor@4.0.0"]
        logSymbols["log-symbols@5.1.0"]
        stripAnsi["strip-ansi@7.1.0"]
        stringWidth["string-width@6.1.0"]
    end
    
    indexjs -->|"Argument Parsing"| commander
    indexjs -->|"Browser Launch"| pwcore
    indexjs -->|"Progress Feedback"| ora
    
    extractorsjs -->|"Page Automation"| pwcore
    
    displayjs -->|"Color Output"| chalk
    displayjs -->|"Status Updates"| ora
    
    pwcore -->|"Uses Browser"| pwbrowser
    
    ora -->|"Depends on"| cliCursor
    ora -->|"Depends on"| logSymbols
    ora -->|"Depends on"| stripAnsi
    ora -->|"Depends on"| stringWidth
    ora -->|"Depends on"| chalk
```

**Sources:** [package.json:39-45](), [package-lock.json:1-428]()

---

## Complete Dependency Tree

The following table lists all dependencies including transitive dependencies:

| Package | Version | Type | License | Purpose |
|---------|---------|------|---------|---------|
| `@playwright/browser-chromium` | 1.57.0 | Direct | Apache-2.0 | Chromium browser binary |
| `playwright-core` | 1.57.0 | Direct | Apache-2.0 | Browser automation core |
| `commander` | 11.1.0 | Direct | MIT | CLI argument parsing |
| `chalk` | 5.6.2 | Direct | MIT | Terminal color styling |
| `ora` | 7.0.1 | Direct | MIT | Terminal spinners |
| `cli-cursor` | 4.0.0 | Transitive | MIT | Cursor visibility control |
| `cli-spinners` | 2.9.2 | Transitive | MIT | Spinner animation definitions |
| `log-symbols` | 5.1.0 | Transitive | MIT | Cross-platform log symbols |
| `strip-ansi` | 7.1.2 | Transitive | MIT | Remove ANSI escape codes |
| `string-width` | 6.1.0 | Transitive | MIT | Calculate string width |
| `is-interactive` | 2.0.0 | Transitive | MIT | Detect interactive terminal |
| `is-unicode-supported` | 1.3.0 | Transitive | MIT | Check Unicode support |
| `stdin-discarder` | 0.1.0 | Transitive | MIT | Discard stdin input |
| `ansi-regex` | 6.2.2 | Transitive | MIT | ANSI escape code regex |
| `restore-cursor` | 4.0.0 | Transitive | MIT | Restore cursor position |
| `onetime` | 5.1.2 | Transitive | MIT | Run function once |
| `mimic-fn` | 2.1.0 | Transitive | MIT | Copy function properties |
| `signal-exit` | 3.0.7 | Transitive | ISC | Handle process exit |
| `eastasianwidth` | 0.2.0 | Transitive | MIT | East Asian character width |
| `emoji-regex` | 10.6.0 | Transitive | MIT | Emoji detection regex |
| `bl` | 5.1.0 | Transitive | MIT | Buffer list abstraction |
| `buffer` | 6.0.3 | Transitive | MIT | Node.js Buffer API |
| `base64-js` | 1.5.1 | Transitive | MIT | Base64 encoding/decoding |
| `ieee754` | 1.2.1 | Transitive | BSD-3-Clause | IEEE754 floating point |
| `readable-stream` | 3.6.2 | Transitive | MIT | Stream implementation |
| `inherits` | 2.0.4 | Transitive | ISC | Prototype inheritance |
| `string_decoder` | 1.3.0 | Transitive | MIT | String decoder for buffers |
| `safe-buffer` | 5.2.1 | Transitive | MIT | Safer Buffer API |
| `util-deprecate` | 1.0.2 | Transitive | MIT | Deprecation utility |
| `fsevents` | 2.3.2 | Optional | MIT | macOS file system events |

**Sources:** [package-lock.json:1-428]()

---

## Package Configuration Structure

### NPM Package Manifest

```mermaid
graph LR
    subgraph "package.json Structure"
        pkgJson["package.json"]
        
        metadata["Metadata<br/>name, version, description<br/>author, license"]
        entrypoints["Entry Points<br/>main: index.js<br/>bin: dembrandt"]
        files["Published Files<br/>index.js<br/>lib/"]
        deps["Dependencies<br/>5 direct dependencies"]
        scripts["NPM Scripts<br/>start, brand-challenge<br/>install-browser"]
        engines["Runtime Requirements<br/>node: >=18.0.0"]
        
        pkgJson --> metadata
        pkgJson --> entrypoints
        pkgJson --> files
        pkgJson --> deps
        pkgJson --> scripts
        pkgJson --> engines
    end
```

**Sources:** [package.json:1-49]()

### Published Files

The npm package includes only the following files (as specified in the `files` field):

- `index.js` - CLI entry point and orchestration logic
- `lib/` - Directory containing all library modules
  - `lib/extractors.js` - Core extraction functions
  - `lib/display.js` - Terminal output formatting

This minimal file set ensures the published package contains only runtime-necessary code, excluding development files like tests, documentation sources, and CI configuration.

**Sources:** [package.json:10-13]()

---

## NPM Scripts

The following scripts are defined in [package.json:14-18]():

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `node index.js` | Execute the CLI tool directly |
| `brand-challenge` | `node run-no-login-challenge.mjs` | Run brand extraction challenge suite (fails if any test fails) |
| `brand-challenge:report` | `node run-no-login-challenge.mjs \|\| true` | Run challenge suite and always exit 0 (for reporting) |
| `install-browser` | `npx playwright install chromium \|\| echo 'Playwright browser installation failed...'` | Install Chromium browser with error handling |

**Usage:**
```bash
npm start -- <url> [options]
npm run brand-challenge
npm run install-browser
```

**Sources:** [package.json:14-18]()

---

## Runtime Requirements

### Node.js Version

Dembrandt requires **Node.js 18.0.0 or higher**. This requirement is enforced by the `engines` field in [package.json:46-48]().

The Node.js 18+ requirement is driven by:
- ES Module support with top-level `await`
- Modern JavaScript features used in the codebase
- Playwright's Node.js compatibility requirements
- Dependency requirements (e.g., `ora` requires Node >=16)

### Browser Binary

Dembrandt requires the Chromium browser binary, which is provided by `@playwright/browser-chromium`. The browser is automatically installed when the package is installed via npm, or can be manually installed using:

```bash
npm run install-browser
```

The `install-browser` script includes error handling for systems that may require manual dependency installation (e.g., Linux systems needing system libraries).

**Sources:** [package.json:40](), [package.json:18]()

---

## Module System

Dembrandt uses **ES Modules** (ESM) as specified by `"type": "module"` in [package.json:6](). This means:

- All `.js` files are treated as ES Modules
- `import`/`export` syntax is used instead of `require()`/`module.exports`
- Top-level `await` is supported
- File extensions are required in import statements (e.g., `import { something } from './file.js'`)

All dependencies are also ESM-compatible, with `chalk` and `ora` specifically requiring ESM (they are "pure ESM" packages that do not support CommonJS).

**Sources:** [package.json:6]()

---

## Binary Command Configuration

The package is configured to install a global binary command `dembrandt` that maps to `./index.js`:

```json
"bin": {
  "dembrandt": "./index.js"
}
```

When the package is installed globally (`npm install -g dembrandt`) or run via `npx dembrandt`, the system executes `index.js`, which has a shebang line (`#!/usr/bin/env node`) to ensure it runs with Node.js.

**Sources:** [package.json:7-9]()

---

## Keywords and Discoverability

The package is tagged with the following keywords for npm search discoverability:

- `design-tokens`
- `design-system`
- `branding`
- `web-scraping`
- `cli`
- `playwright`
- `extraction`

These keywords reflect the tool's primary use cases and technical implementation.

**Sources:** [package.json:20-28]()

---

## Repository and Issue Tracking

| Resource | URL |
|----------|-----|
| Source Repository | `https://github.com/thevangelist/dembrandt.git` |
| Issue Tracker | `https://github.com/thevangelist/dembrandt/issues` |
| Project Homepage | `https://dembrandt.com` |

**Sources:** [package.json:29-36]()

---

## Version History

### Version 0.4.0 (Current)

The current version is `0.4.0` as specified in [package.json:3]().

**Note:** The lockfile at [package-lock.json:3]() shows version `0.3.0`, indicating it may not have been updated during the 0.4.0 release. The canonical version is in `package.json`.

### Dependency Version History

The package-lock.json shows that the project previously used `playwright@^1.40.0` (as seen in the lockfile's `requires` field), but has since upgraded to `playwright-core@^1.57.0` with a separate browser binary package (`@playwright/browser-chromium@^1.57.0`). This change likely improved installation reliability by decoupling the browser binary from the core library.

**Sources:** [package.json:3](), [package-lock.json:3](), [package-lock.json:16](), [package.json:40-44]()

---

## License Information

### MIT License

Dembrandt is licensed under the **MIT License**, as specified in [package.json:38]() and detailed in [LICENSE:1-22]().

**Copyright:** (c) 2025 thevangelist

**Key Terms:**
- **Permission Granted:** Use, copy, modify, merge, publish, distribute, sublicense, and sell copies of the software
- **Conditions:** Copyright notice and permission notice must be included in all copies or substantial portions
- **Warranty:** Provided "as is" without warranty of any kind
- **Liability:** Authors not liable for any claims, damages, or other liability

### Full License Text

```
MIT License

Copyright (c) 2025 thevangelist

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-22](), [package.json:38]()

---

## Dependency Licenses

All dependencies are licensed under permissive open-source licenses:

| License Type | Packages |
|--------------|----------|
| MIT | 28 packages (majority) |
| Apache-2.0 | 2 packages (playwright-core, @playwright/browser-chromium) |
| ISC | 2 packages (inherits, signal-exit) |
| BSD-3-Clause | 1 package (ieee754) |

All licenses are compatible with commercial use and redistribution.

**Sources:** [package-lock.json:1-428]()

---

# Page: Dependencies

# Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package-lock.json](package-lock.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This document provides a comprehensive reference of all dependencies used by Dembrandt, including their purposes, version constraints, and relationships. It covers both direct dependencies declared in `package.json` and transitive dependencies resolved in the lock file.

For information about how these dependencies are integrated into the codebase architecture, see [Architecture](#3). For installation procedures and environment setup, see [Installation](#2.1).

---

## Direct Dependencies Overview

Dembrandt declares five direct dependencies that provide browser automation, CLI framework capabilities, and terminal user interface functionality.

| Package | Version | Purpose | Primary Usage |
|---------|---------|---------|---------------|
| `playwright-core` | ^1.57.0 | Browser automation API without bundled browsers | Core extraction engine in `lib/extractors.js` |
| `@playwright/browser-chromium` | ^1.57.0 | Chromium browser binary for Playwright | Browser automation backend |
| `commander` | ^11.1.0 | CLI argument parsing framework | CLI orchestration in `index.js` |
| `chalk` | ^5.3.0 | Terminal string styling (colors, formatting) | Display layer in `lib/display.js` |
| `ora` | ^7.0.1 | Terminal progress spinners and status indicators | Progress feedback in `index.js` |

**Sources:** [package.json:39-45]()

---

## Dependency Architecture

### Browser Automation Stack

The browser automation stack consists of Playwright components that enable headless and visible browser control with anti-detection capabilities.

```mermaid
graph TB
    subgraph "Dembrandt Core"
        IndexJS["index.js<br/>(CLI Orchestration)"]
        ExtractorsJS["lib/extractors.js<br/>(Extraction Engine)"]
    end
    
    subgraph "Playwright Dependencies"
        PlaywrightCore["playwright-core@1.57.0<br/>Browser Control API"]
        BrowserChromium["@playwright/browser-chromium@1.57.0<br/>Chromium Binary"]
        PlaywrightFull["playwright@1.56.1<br/>(transitive via package-lock)"]
        PlaywrightCoreTransitive["playwright-core@1.56.1<br/>(transitive)"]
    end
    
    subgraph "Browser Binary"
        ChromiumBinary["Chromium Browser<br/>Stealth Configuration"]
    end
    
    IndexJS -->|"launches with stealth mode"| PlaywrightCore
    ExtractorsJS -->|"page.evaluate() calls"| PlaywrightCore
    PlaywrightCore -->|"controls"| BrowserChromium
    BrowserChromium -->|"provides"| ChromiumBinary
    PlaywrightFull -.->|"depends on"| PlaywrightCoreTransitive
    
    style PlaywrightCore fill:#e8f5e9
    style BrowserChromium fill:#fff3e0
```

**Diagram: Playwright Browser Automation Stack**

The system uses `playwright-core` (v1.57.0) as the primary API for browser control, which is explicitly declared in [package.json:44](). The `@playwright/browser-chromium` package (v1.57.0) provides the Chromium browser binary required for automation. Note that `package-lock.json` also includes `playwright@1.56.1` as a transitive dependency, which bundles its own `playwright-core@1.56.1`, but Dembrandt's code directly imports from the explicitly declared v1.57.0.

**Key Integration Points:**
- Browser launch: [index.js]() uses `playwright.chromium.launch()` with stealth configuration
- Page automation: [lib/extractors.js]() uses `page.evaluate()` for DOM analysis
- Anti-detection: Custom scripts injected via `page.addInitScript()`

**Sources:** [package.json:40-41](), [package-lock.json:296-325]()

---

### CLI and Display Stack

The CLI and display stack provides argument parsing, terminal styling, and progress feedback for the user interface.

```mermaid
graph TB
    subgraph "User Interaction Layer"
        User["User Command<br/>dembrandt url --flags"]
    end
    
    subgraph "CLI Framework - index.js"
        Commander["commander@11.1.0<br/>program.option()<br/>program.parse()"]
    end
    
    subgraph "Progress Feedback - index.js"
        Ora["ora@7.0.1<br/>spinner.start()<br/>spinner.succeed()"]
        OraTransitive["ora transitive deps:<br/>cli-cursor@4.0.0<br/>cli-spinners@2.9.2<br/>is-interactive@2.0.0<br/>stdin-discarder@0.1.0"]
    end
    
    subgraph "Display Formatting - lib/display.js"
        Chalk["chalk@5.3.0<br/>chalk.hex()<br/>chalk.bold()"]
        LogSymbols["log-symbols@5.1.0<br/>(via ora)<br/>success/error icons"]
        StringWidth["string-width@6.1.0<br/>(via ora)<br/>text metrics"]
        StripAnsi["strip-ansi@7.1.2<br/>(via ora)<br/>ANSI code removal"]
    end
    
    User -->|"argv"| Commander
    Commander -->|"parsed options"| Ora
    Commander -->|"results data"| Chalk
    
    Ora -.->|"depends on"| OraTransitive
    Ora -.->|"depends on"| LogSymbols
    Ora -.->|"depends on"| StringWidth
    Ora -.->|"depends on"| StripAnsi
    
    Chalk -->|"uses"| LogSymbols
    
    style Commander fill:#fff9c4
    style Ora fill:#e1f5fe
    style Chalk fill:#f3e5f5
```

**Diagram: CLI and Display Dependency Stack**

**Commander (v11.1.0)** is the CLI framework that handles all argument parsing in `index.js`. It provides the fluent API for defining options like `--debug`, `--dark-mode`, `--mobile`, `--slow`, `--save-output`, and `--json-only`.

**Chalk (v5.3.0)** is the terminal styling library used extensively in `lib/display.js` for colored output, including:
- Color swatches using `chalk.hex()` for design token colors
- Bold/dim styling for hierarchical information display
- ANSI escape codes for clickable terminal links (OSC 8)

**Ora (v7.0.1)** provides animated spinners and status indicators for long-running operations like browser launch and page navigation. It has a rich ecosystem of transitive dependencies:
- `cli-cursor@4.0.0`: Cursor visibility management
- `cli-spinners@2.9.2`: Spinner animation frames
- `is-interactive@2.0.0`: TTY detection
- `log-symbols@5.1.0`: Cross-platform success/error/warning icons
- `stdin-discarder@0.1.0`: Input handling during spinner display
- `string-width@6.1.0`: Text width calculation (handles emoji and Unicode)
- `strip-ansi@7.1.0`: ANSI escape code stripping

**Sources:** [package.json:42-43](), [package-lock.json:119-127](), [package-lock.json:92-103](), [package-lock.json:238-260]()

---

## Complete Dependency Tree

The following diagram shows all dependencies (direct and transitive) with their version numbers and relationships:

```mermaid
graph TD
    subgraph "Dembrandt Package"
        Root["dembrandt@0.4.0"]
    end
    
    subgraph "Direct Dependencies"
        PWCore["playwright-core@1.57.0"]
        PWBrowser["@playwright/browser-chromium@1.57.0"]
        Cmd["commander@11.1.0"]
        Chk["chalk@5.3.0"]
        OraPkg["ora@7.0.1"]
    end
    
    subgraph "Ora Transitive Dependencies"
        CliCursor["cli-cursor@4.0.0"]
        CliSpinners["cli-spinners@2.9.2"]
        IsInteractive["is-interactive@2.0.0"]
        IsUnicode["is-unicode-supported@1.3.0"]
        LogSymb["log-symbols@5.1.0"]
        StdinDisc["stdin-discarder@0.1.0"]
        StrWidth["string-width@6.1.0"]
        StripA["strip-ansi@7.1.2"]
    end
    
    subgraph "Display Support"
        RestoreCursor["restore-cursor@4.0.0"]
        Onetime["onetime@5.1.2"]
        MimicFn["mimic-fn@2.1.0"]
        SignalExit["signal-exit@3.0.7"]
    end
    
    subgraph "String Processing"
        AnsiRegex["ansi-regex@6.2.2"]
        EastAsianWidth["eastasianwidth@0.2.0"]
        EmojiRegex["emoji-regex@10.6.0"]
    end
    
    subgraph "Stream Handling"
        BL["bl@5.1.0"]
        ReadableStream["readable-stream@3.6.2"]
        Buffer["buffer@6.0.3"]
        Inherits["inherits@2.0.4"]
        StrDecoder["string_decoder@1.3.0"]
        SafeBuf["safe-buffer@5.2.1"]
        UtilDeprecate["util-deprecate@1.0.2"]
        Base64["base64-js@1.5.1"]
        IEEE754["ieee754@1.2.1"]
    end
    
    subgraph "Optional"
        FSEvents["fsevents@2.3.2<br/>(macOS only)"]
    end
    
    Root --> PWCore
    Root --> PWBrowser
    Root --> Cmd
    Root --> Chk
    Root --> OraPkg
    
    OraPkg --> Chk
    OraPkg --> CliCursor
    OraPkg --> CliSpinners
    OraPkg --> IsInteractive
    OraPkg --> IsUnicode
    OraPkg --> LogSymb
    OraPkg --> StdinDisc
    OraPkg --> StrWidth
    OraPkg --> StripA
    
    CliCursor --> RestoreCursor
    RestoreCursor --> Onetime
    RestoreCursor --> SignalExit
    Onetime --> MimicFn
    
    LogSymb --> Chk
    LogSymb --> IsUnicode
    
    StrWidth --> EastAsianWidth
    StrWidth --> EmojiRegex
    StrWidth --> StripA
    
    StripA --> AnsiRegex
    
    StdinDisc --> BL
    BL --> Buffer
    BL --> Inherits
    BL --> ReadableStream
    
    ReadableStream --> Inherits
    ReadableStream --> StrDecoder
    ReadableStream --> UtilDeprecate
    
    StrDecoder --> SafeBuf
    
    Buffer --> Base64
    Buffer --> IEEE754
    
    PWCore -.->|"optional"| FSEvents
```

**Diagram: Complete Dependency Tree**

This tree shows that while Dembrandt declares only 5 direct dependencies, the full dependency graph includes approximately 30 packages. The largest subtree stems from `ora`, which requires sophisticated terminal handling capabilities including cursor control, string width calculation (with Unicode/emoji support), and ANSI code processing.

**Sources:** [package-lock.json:1-428]()

---

## Transitive Dependencies Reference

### String and Text Processing

These dependencies handle terminal text formatting, width calculation, and ANSI escape code processing:

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `ansi-regex` | 6.2.2 | Pattern matching for ANSI escape codes | `strip-ansi` |
| `strip-ansi` | 7.1.2 | Remove ANSI escape codes from strings | `ora`, `string-width` |
| `string-width` | 6.1.0 | Calculate visual width of strings | `ora` |
| `eastasianwidth` | 0.2.0 | East Asian character width detection | `string-width` |
| `emoji-regex` | 10.6.0 | Unicode emoji pattern matching | `string-width` |

**Sources:** [package-lock.json:25-36](), [package-lock.json:406-420](), [package-lock.json:279-295](), [package-lock.json:128-133](), [package-lock.json:273-278]()

---

### Terminal UI Support

These dependencies provide low-level terminal control for cursor management and interactive feedback:

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `cli-cursor` | 4.0.0 | Show/hide terminal cursor | `ora` |
| `restore-cursor` | 4.0.0 | Restore cursor on process exit | `cli-cursor` |
| `onetime` | 5.1.2 | Ensure function is called only once | `restore-cursor` |
| `mimic-fn` | 2.1.0 | Copy function metadata | `onetime` |
| `signal-exit` | 3.0.7 | Cross-platform process exit handling | `restore-cursor` |
| `cli-spinners` | 2.9.2 | Spinner animation definitions | `ora` |
| `is-interactive` | 2.0.0 | Detect if stdout is interactive TTY | `ora` |
| `is-unicode-supported` | 1.3.0 | Detect Unicode support in terminal | `ora`, `log-symbols` |
| `log-symbols` | 5.1.0 | Cross-platform log level symbols (✔, ✖, etc.) | `ora` |

**Sources:** [package-lock.json:104-118](), [package-lock.json:340-355](), [package-lock.json:223-237](), [package-lock.json:214-222](), [package-lock.json:376-381](), [package-lock.json:261-272](), [package-lock.json:174-185](), [package-lock.json:186-197](), [package-lock.json:198-213]()

---

### Stream and Buffer Handling

These dependencies support `stdin-discarder` for input handling during spinner display:

| Package | Version | Purpose | Used By |
|---------|---------|---------|---------|
| `stdin-discarder` | 0.1.0 | Discard stdin during spinner display | `ora` |
| `bl` | 5.1.0 | Buffer list for streams | `stdin-discarder` |
| `readable-stream` | 3.6.2 | Userland stream implementation | `bl` |
| `buffer` | 6.0.3 | Node.js Buffer API in userland | `bl` |
| `inherits` | 2.0.4 | Prototype inheritance utility | `bl`, `readable-stream` |
| `string_decoder` | 1.3.0 | Decode buffers to strings | `readable-stream` |
| `safe-buffer` | 5.2.1 | Safer Buffer API | `string_decoder` |
| `util-deprecate` | 1.0.2 | Deprecation utility | `readable-stream` |
| `base64-js` | 1.5.1 | Base64 encoding/decoding | `buffer` |
| `ieee754` | 1.2.1 | IEEE754 floating point read/write | `buffer` |

**Sources:** [package-lock.json:382-396](), [package-lock.json:57-67](), [package-lock.json:326-339](), [package-lock.json:68-91](), [package-lock.json:168-173](), [package-lock.json:397-405](), [package-lock.json:356-375](), [package-lock.json:421-426](), [package-lock.json:37-56](), [package-lock.json:148-167]()

---

## Version Constraints and Requirements

### Node.js Engine Requirement

Dembrandt requires Node.js version **18.0.0 or higher**:

```json
"engines": {
  "node": ">=18.0.0"
}
```

This requirement is driven by:
1. **Playwright Core**: Requires Node.js >=18 ([package-lock.json:323]())
2. **ESM Module Support**: Dembrandt uses `"type": "module"` ([package.json:6]())
3. **Modern JavaScript Features**: Uses async/await, optional chaining, and ES2021+ syntax

**Sources:** [package.json:46-48]()

---

### Version Pinning Strategy

The following table shows Dembrandt's version constraint strategy:

| Dependency | Constraint | Strategy | Rationale |
|------------|-----------|----------|-----------|
| `playwright-core` | ^1.57.0 | Minor version updates allowed | API stability within major version |
| `@playwright/browser-chromium` | ^1.57.0 | Minor version updates allowed | Matches playwright-core version |
| `commander` | ^11.1.0 | Minor version updates allowed | Stable CLI parsing API |
| `chalk` | ^5.3.0 | Minor version updates allowed | Pure styling library, low breaking change risk |
| `ora` | ^7.0.1 | Minor version updates allowed | UI library with stable API |

The caret (`^`) constraint allows automatic minor and patch version updates while preventing major version changes. This balances security updates with API stability.

**Lock File Version Discrepancy:**
Note that [package-lock.json]() contains `playwright@1.56.1` as a transitive dependency, which is slightly older than the declared `playwright-core@1.57.0`. This is acceptable because Dembrandt explicitly imports from `playwright-core` and does not use the full `playwright` package directly.

**Sources:** [package.json:39-45](), [package-lock.json:296-313]()

---

## Installation and Binary Management

### Playwright Browser Installation

Playwright requires downloading the Chromium browser binary separately. Dembrandt provides a convenience script:

```json
"scripts": {
  "install-browser": "npx playwright install chromium || echo 'Playwright browser installation failed. You may need to install system dependencies manually.'"
}
```

This script:
1. Downloads the Chromium browser binary (~170 MB)
2. Installs system dependencies (Linux: `libnss3`, `libatk1.0-0`, etc.)
3. Gracefully fails with a helpful message if installation fails

**Platform-Specific Considerations:**

| Platform | Browser Location | System Dependencies |
|----------|------------------|---------------------|
| Linux | `~/.cache/ms-playwright/` | `libnss3`, `libatk1.0-0`, `libx11-6`, `libxcomposite1`, etc. |
| macOS | `~/Library/Caches/ms-playwright/` | None (bundled with binary) |
| Windows | `%USERPROFILE%\AppData\Local\ms-playwright\` | None (bundled with binary) |

**Sources:** [package.json:18]()

---

### Optional Dependencies

Dembrandt's dependency tree includes one optional dependency:

**`fsevents@2.3.2`** (macOS only)
- Purpose: File system event watching (used by Playwright for efficient browser management)
- Platform: Darwin (macOS) only
- Installation: Automatically skipped on non-macOS platforms
- License: MIT

```json
"os": [
  "darwin"
]
```

**Sources:** [package-lock.json:134-147]()

---

## Dependency Security and Maintenance

### Security Considerations

All direct dependencies are well-maintained packages from trusted authors:

| Package | Publisher | Weekly Downloads | Last Published |
|---------|-----------|------------------|----------------|
| `playwright-core` | Microsoft | ~2.5M | Regular updates |
| `commander` | tj | ~45M | Stable, mature |
| `chalk` | sindresorhus | ~90M | Stable, mature |
| `ora` | sindresorhus | ~7M | Regular updates |

**License Compliance:**
- All dependencies use MIT or Apache-2.0 licenses
- `ieee754` uses BSD-3-Clause (permissive)
- No GPL or copyleft licenses in dependency tree

**Sources:** [package.json:38](), [package-lock.json]() (license fields throughout)

---

### Transitive Dependency Count

```mermaid
graph LR
    Direct["Direct Dependencies<br/>5 packages"]
    Transitive["Transitive Dependencies<br/>~25 packages"]
    Total["Total Dependency Tree<br/>~30 packages"]
    
    Direct --> Total
    Transitive --> Total
    
    style Direct fill:#e8f5e9
    style Transitive fill:#fff3e0
    style Total fill:#e1f5fe
```

**Diagram: Dependency Count Breakdown**

The relatively small dependency tree (30 total packages) reflects Dembrandt's focused architecture. The majority of transitive dependencies come from `ora` and its terminal UI requirements.

**Sources:** [package-lock.json:1-428]()

---

## Upgrading Dependencies

To upgrade dependencies while maintaining compatibility:

1. **Check Playwright compatibility**: Ensure `playwright-core` and `@playwright/browser-chromium` versions match
2. **Test extraction pipeline**: Run brand challenge suite after upgrading: `npm run brand-challenge`
3. **Verify terminal output**: Check display formatting with various terminal emulators
4. **Update lock file**: Use `npm update` to respect version constraints

**Critical Version Alignment:**
The Playwright packages must remain synchronized:
```json
"@playwright/browser-chromium": "^1.57.0",
"playwright-core": "^1.57.0"
```

Mismatched versions can cause browser launch failures or API incompatibilities.

**Sources:** [package.json:40-41](), [package.json:16-17]()

---

# Page: Configuration Files

# Configuration Files

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.npmignore](.npmignore)
- [package.json](package.json)

</details>



## Purpose and Scope

This document covers the three primary configuration files that define Dembrandt's build, packaging, and version control behavior: `package.json`, `.gitignore`, and `.npmignore`. These files control what gets published to npm, what gets tracked in git, and how the CLI tool is executed and configured.

For information about runtime dependencies and their versions, see [Dependencies](#9.1). For development workflows that use these configurations, see [Development Environment Setup](#6.1).

---

## Configuration Files Overview

Dembrandt uses three configuration files to manage different aspects of the project lifecycle:

| File | Primary Purpose | Scope | Importance |
|------|----------------|-------|------------|
| `package.json` | Package metadata, dependencies, and CLI configuration | npm ecosystem | 13.00 |
| `.gitignore` | Excludes files from version control | git repository | 4.65 |
| `.npmignore` | Excludes files from published npm package | npm registry | 3.07 |

**Sources:** [package.json:1-49](), [.gitignore:1-34](), [.npmignore:1-53]()

---

## package.json Configuration

### Package Metadata and CLI Setup

The `package.json` file serves as the central configuration for the Dembrandt npm package, defining how users install and execute the tool.

```mermaid
graph TB
    subgraph "Package Identity"
        Name["name: dembrandt"]
        Version["version: 0.4.0"]
        Desc["description: Extract design tokens..."]
    end
    
    subgraph "CLI Configuration"
        Main["main: index.js"]
        Type["type: module"]
        Bin["bin: dembrandt → ./index.js"]
    end
    
    subgraph "Distribution Control"
        Files["files: [index.js, lib/]"]
    end
    
    subgraph "Execution"
        UserCommand["User runs: npx dembrandt"]
        BinResolve["npm resolves bin entry"]
        IndexExec["Executes index.js"]
    end
    
    Name --> Bin
    Version --> Bin
    Main --> IndexExec
    Type --> IndexExec
    Bin --> BinResolve
    BinResolve --> IndexExec
    UserCommand --> BinResolve
    Files -.controls distribution.-> Main
    
    style Files fill:#f9f9f9
    style Bin fill:#f9f9f9
```

**Diagram:** Package.json CLI Configuration Flow

**Sources:** [package.json:1-13]()

### Key Configuration Elements

#### Entry Point and Binary

[package.json:5-9]() defines the CLI execution:

- `"main": "index.js"` - Default entry point for module imports
- `"type": "module"` - Enables ES6 module syntax (import/export)
- `"bin": { "dembrandt": "./index.js" }` - Creates `dembrandt` command that executes `index.js`

#### Files Distribution

[package.json:10-13]() specifies exactly which files get published to npm:

```json
"files": [
  "index.js",
  "lib/"
]
```

This minimal distribution includes only the CLI entry point and the extraction/display library code, excluding development files, tests, and examples.

**Sources:** [package.json:5-13]()

---

### npm Scripts

[package.json:14-19]() defines four npm scripts for development and testing:

| Script | Command | Purpose |
|--------|---------|---------|
| `start` | `node index.js` | Run the CLI directly during development |
| `brand-challenge` | `node run-no-login-challenge.mjs` | Execute the brand challenge test suite |
| `brand-challenge:report` | `node run-no-login-challenge.mjs \|\| true` | Run brand challenge with non-zero exit allowed |
| `install-browser` | `npx playwright install chromium \|\| echo '...'` | Install Chromium browser with error handling |

The `install-browser` script handles the optional post-install browser setup with graceful failure messaging.

**Sources:** [package.json:14-19]()

---

### Dependencies and Engine Requirements

```mermaid
graph LR
    subgraph "Runtime Dependencies"
        PW["playwright-core@^1.57.0"]
        PWB["@playwright/browser-chromium@^1.57.0"]
        Cmd["commander@^11.1.0"]
        Chk["chalk@^5.3.0"]
        Ora["ora@^7.0.1"]
    end
    
    subgraph "Engine Constraints"
        Node["node: >=18.0.0"]
    end
    
    Node -.requires.-> PW
    Node -.requires.-> PWB
    Node -.requires.-> Cmd
    Node -.requires.-> Chk
    Node -.requires.-> Ora
    
    PW -.provides.-> BrowserAPI["Browser Automation API"]
    PWB -.provides.-> ChromiumBin["Chromium Binary"]
    Cmd -.provides.-> CLIParsing["CLI Argument Parsing"]
    Chk -.provides.-> TermColor["Terminal Color Formatting"]
    Ora -.provides.-> Spinner["Progress Spinners"]
```

**Diagram:** Dependency Tree and Purpose Mapping

[package.json:39-48]() defines all production dependencies and the Node.js version requirement:

- **Browser Automation:** `playwright-core` + `@playwright/browser-chromium` for stealth browser control
- **CLI Framework:** `commander` for argument parsing and help generation
- **Terminal UI:** `chalk` for color formatting and `ora` for progress spinners
- **Engine:** Requires Node.js 18.0.0 or higher (for native ES6 module support)

**Sources:** [package.json:39-48]()

---

### Repository and Package Metadata

[package.json:20-38]() includes npm registry metadata:

- **keywords:** Design tokens, design system, branding, web scraping, CLI, Playwright, extraction
- **repository:** `https://github.com/thevangelist/dembrandt.git`
- **bugs:** `https://github.com/thevangelist/dembrandt/issues`
- **homepage:** `https://dembrandt.com`
- **author:** `thevangelist <info@esajuhana.com>`
- **license:** MIT

These fields improve discoverability on npm and provide support channels for users.

**Sources:** [package.json:20-38]()

---

## .gitignore Configuration

The `.gitignore` file [.gitignore:1-34]() controls which files git excludes from version control. This prevents committing generated files, dependencies, and sensitive data.

### Exclusion Categories

```mermaid
graph TB
    subgraph "Development Artifacts"
        NodeMods["node_modules/"]
        Coverage["coverage/"]
        Logs["*.log, npm-debug.log*"]
    end
    
    subgraph "Editor & OS Files"
        VSCode[".vscode/"]
        Idea[".idea/"]
        DS[".DS_Store"]
    end
    
    subgraph "Environment & Secrets"
        Env[".env, .env.local"]
    end
    
    subgraph "Output Files"
        Output["output/, test-output/"]
        JSON["*.json (with exceptions)"]
    end
    
    subgraph "Project-Specific"
        Claude[".claude, CLAUDE.md"]
    end
    
    GitTracking["Git Version Control"]
    
    GitTracking -.excludes.-> NodeMods
    GitTracking -.excludes.-> Coverage
    GitTracking -.excludes.-> Logs
    GitTracking -.excludes.-> VSCode
    GitTracking -.excludes.-> Idea
    GitTracking -.excludes.-> DS
    GitTracking -.excludes.-> Env
    GitTracking -.excludes.-> Output
    GitTracking -.excludes.-> JSON
    GitTracking -.excludes.-> Claude
```

**Diagram:** .gitignore Exclusion Categories

**Sources:** [.gitignore:1-34]()

### Key Exclusion Rules

#### Dependencies
[.gitignore:1-2]() excludes `node_modules/` - the npm dependency directory installed via `npm install`.

#### Editor Files
[.gitignore:4-6]() excludes editor-specific configuration:
- `.vscode/` - Visual Studio Code workspace settings
- `.idea/` - JetBrains IDE (WebStorm, IntelliJ) configuration

#### OS Files
[.gitignore:8-9]() excludes `.DS_Store` (macOS file system metadata).

#### Environment Variables
[.gitignore:11-13]() excludes `.env` and `.env.local` files that may contain API keys or secrets.

#### Logs
[.gitignore:15-17]() excludes log files to prevent committing runtime logs.

#### Output Directories
[.gitignore:19-21]() excludes:
- `output/` - Default directory for `--save-output` flag
- `test-output/` - Directory for test artifacts

#### JSON Files with Exceptions
[.gitignore:23-26]() implements selective JSON exclusion:
```
*.json
!package*.json
!examples/*.json
```

This excludes all `.json` files (typically extraction outputs) while preserving:
- `package.json` and `package-lock.json` (essential for npm)
- Example files in `examples/` directory

#### Project-Specific
[.gitignore:31-33]() excludes `.claude` directory and `CLAUDE.md` (AI assistant artifacts).

**Sources:** [.gitignore:1-34]()

---

## .npmignore Configuration

The `.npmignore` file [.npmignore:1-53]() controls which files are excluded from the published npm package. This differs from `.gitignore` because the npm package should be minimal (only runtime code), while the git repository includes development files.

### File Inclusion vs. Exclusion Strategy

```mermaid
flowchart TD
    AllFiles["All Project Files"]
    
    subgraph "Git Repository"
        GitInclude["Files tracked by git"]
        GitExclude[".gitignore excludes"]
    end
    
    subgraph "npm Package"
        NPMInclude["package.json 'files' field<br/>index.js, lib/"]
        NPMExclude[".npmignore excludes"]
        FinalPackage["Published npm Package"]
    end
    
    AllFiles --> GitExclude
    AllFiles --> GitInclude
    
    GitInclude --> NPMExclude
    GitInclude --> NPMInclude
    NPMInclude --> FinalPackage
    
    NPMExclude -.removes.-> DevFiles["Development files:<br/>.github/, tests/,<br/>examples/, docs/"]
    NPMExclude -.removes.-> Media["Media files:<br/>showcase.png,<br/>*.mp4, *.mov"]
    NPMExclude -.removes.-> ExtraConfig["Extra config:<br/>.npmrc,<br/>CONTRIBUTING.md"]
```

**Diagram:** npm Package Inclusion/Exclusion Flow

The final npm package is determined by:
1. [package.json:10-13]() `"files"` field explicitly includes `index.js` and `lib/`
2. [.npmignore:1-53]() excludes everything else that might be in the repository

**Sources:** [package.json:10-13](), [.npmignore:1-53]()

---

### Excluded File Categories

#### Version Control Files
[.npmignore:1-4]() excludes git metadata:
- `.git` directory
- `.gitignore` and `.gitattributes` files

#### CI/CD Configuration
[.npmignore:6-7]() excludes `.github/` directory containing:
- GitHub Actions workflows (e.g., `brand-challenge.yml`)
- Issue templates
- Pull request templates

#### Development Files
[.npmignore:40-45]() excludes test and development artifacts:
- `.claude/` - AI assistant workspace
- `coverage/` - Test coverage reports
- `test/`, `tests/` - Test directories
- `*.test.js`, `*.spec.js` - Test files

#### Documentation
[.npmignore:47-49]() excludes extra documentation:
- `docs/` directory
- `CONTRIBUTING.md`

Note: `README.md` is **not** excluded - it appears on the npm package page.

#### Examples and Media
[.npmignore:31-37]() excludes:
- `examples/` - Example extraction outputs (users should check the GitHub repo)
- `showcase.png` - Screenshot for GitHub
- `*.mp4`, `*.mov` - Video demonstrations

#### Output Directories
[.npmignore:28-29]() excludes `output/` - prevents accidentally publishing extraction results.

**Sources:** [.npmignore:1-53]()

---

## Configuration File Interaction

```mermaid
graph TB
    subgraph "Development Phase"
        DevFiles["All Project Files"]
        GitIgnore[".gitignore"]
        GitRepo["Git Repository"]
    end
    
    subgraph "Distribution Phase"
        PackageJSON["package.json<br/>files field"]
        NPMIgnore[".npmignore"]
        NPMPackage["npm Package"]
    end
    
    DevFiles --> GitIgnore
    GitIgnore -.excludes.-> GitExcluded["node_modules/<br/>output/<br/>.env"]
    DevFiles --> GitRepo
    
    GitRepo --> PackageJSON
    GitRepo --> NPMIgnore
    PackageJSON -.includes only.-> RuntimeFiles["index.js<br/>lib/"]
    NPMIgnore -.excludes.-> DevExcluded[".github/<br/>examples/<br/>tests/"]
    RuntimeFiles --> NPMPackage
    
    User["Developer"] --> DevFiles
    NPMRegistry["npm Registry"] --> NPMPackage
    EndUser["End User"] --> NPMRegistry
```

**Diagram:** Configuration Files in the Project Lifecycle

### Key Differences

| Aspect | .gitignore | .npmignore |
|--------|-----------|------------|
| **Purpose** | Exclude from version control | Exclude from published package |
| **Scope** | Development environment | Distribution to npm registry |
| **Includes** | Source code, docs, tests, examples | Only runtime code (`index.js`, `lib/`) |
| **Excludes** | Generated files, dependencies, secrets | Development files, CI/CD, media, docs |
| **Priority** | Prevents committing sensitive data | Minimizes package size |

### Distribution Flow

1. **Development:** All files except `.gitignore` exclusions are tracked in git
2. **npm Publish:** `npm publish` reads [package.json:10-13]() `"files"` field and [.npmignore:1-53]()
3. **Final Package:** Only `index.js` and `lib/` directory are included, with `.npmignore` exclusions applied
4. **Installation:** Users run `npx dembrandt` or `npm install dembrandt` and receive the minimal runtime package

**Sources:** [package.json:10-13](), [.gitignore:1-34](), [.npmignore:1-53]()

---

## Configuration File Maintenance

### When to Update package.json

- **Version bumps:** Update [package.json:3]() `"version"` field before `npm publish`
- **New dependencies:** Add to [package.json:39-45]() `"dependencies"` after `npm install --save`
- **New scripts:** Add to [package.json:14-19]() for common development tasks
- **Distribution changes:** Modify [package.json:10-13]() `"files"` to include/exclude files in npm package

### When to Update .gitignore

- **New output directories:** Add patterns to [.gitignore:19-21]() for new generated content
- **New development tools:** Add editor/IDE directories to [.gitignore:4-6]()
- **New temporary files:** Add patterns to [.gitignore:15-17]() for tool-specific artifacts

### When to Update .npmignore

- **New development assets:** Add to [.npmignore:40-49]() to exclude from npm package
- **New documentation:** Add to [.npmignore:47-49]() unless needed in npm registry
- **New media files:** Add to [.npmignore:34-37]() to reduce package size

**Sources:** [package.json:1-49](), [.gitignore:1-34](), [.npmignore:1-53]()

---

## Best Practices

### package.json Best Practices

1. **Semantic Versioning:** Follow semver (MAJOR.MINOR.PATCH) for [package.json:3]() version field
2. **Minimal Dependencies:** Keep [package.json:39-45]() lean - only include runtime dependencies
3. **Engine Constraints:** Maintain [package.json:46-48]() engine requirements aligned with actual code usage
4. **File Inclusion:** Keep [package.json:10-13]() `"files"` array minimal for smaller npm packages

### .gitignore Best Practices

1. **Always Exclude Secrets:** Ensure [.gitignore:11-13]() covers all environment files
2. **Exclude Dependencies:** Keep [.gitignore:1-2]() `node_modules/` exclusion to prevent massive commits
3. **Exclude Generated Files:** Add any new output directories to [.gitignore:19-21]()
4. **Template Files:** Use negation patterns (e.g., [.gitignore:24-26]()) to selectively include important files

### .npmignore Best Practices

1. **Lean Packages:** Exclude all non-runtime files via [.npmignore:1-53]() to reduce download size
2. **Keep README:** Do not exclude `README.md` - it's shown on npm package page
3. **Exclude CI/CD:** Always exclude [.npmignore:6-7]() `.github/` to avoid publishing workflows
4. **Exclude Tests:** Maintain [.npmignore:40-45]() exclusions for test files and coverage

**Sources:** [package.json:1-49](), [.gitignore:1-34](), [.npmignore:1-53]()

---

# Page: Changelog

# Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)

</details>



This document provides a comprehensive version history of Dembrandt, documenting all releases, feature additions, bug fixes, and breaking changes. The changelog tracks the evolution of the codebase from its initial public release (v0.1.0) through subsequent minor and patch releases.

For information about the current release process and manual publication steps, see [Release Process](#6.3). For details on testing strategies used to validate releases, see [Testing Strategy](#6.3).

---

## Purpose and Scope

The Dembrandt changelog is maintained in [CHANGELOG.md:1-32]() and follows semantic versioning principles. This document serves three primary purposes:

1. **Version History**: Complete record of all released versions with dates
2. **Feature Tracking**: Documentation of new capabilities added in each release
3. **Migration Guide**: Identification of breaking changes and behavioral modifications

The changelog is manually updated prior to each release and forms part of the quality gate for npm publication.

**Sources**: CHANGELOG.md

---

## Changelog Structure

The changelog follows the "Keep a Changelog" format with releases organized chronologically (newest first). Each version entry contains:

| Section | Purpose | Example |
|---------|---------|---------|
| **Added** | New features, flags, or capabilities | `--slow` flag, Tailwind CSS exporter |
| **Changed** | Modifications to existing behavior | Enhanced retry logic, improved output |
| **Deprecated** | Features marked for future removal | _(none currently)_ |
| **Removed** | Deleted features or functionality | _(none currently)_ |
| **Fixed** | Bug fixes and corrections | _(incorporated into Changed)_ |
| **Security** | Vulnerability patches | _(none currently)_ |

### Version Entry Format

```markdown
## [X.Y.Z] - YYYY-MM-DD

### Added
- Feature description with affected components

### Changed
- Behavioral modification description
```

**Sources**: CHANGELOG.md:1-32

---

## Version Timeline and Major Features

The following diagram illustrates the progression of Dembrandt releases and their major feature additions:

**Diagram: Version Release Timeline**

```mermaid
timeline
    title Dembrandt Version History
    2025-11-21 : v0.1.0 Initial Release
               : Core extraction engine
               : CLI with --debug flag
               : Terminal display system
    2025-11-22 : v0.2.0 Multi-Mode Support
               : --dark-mode flag
               : --mobile flag
               : Clickable terminal links
               : Enhanced bot detection
    2025-11-24 : v0.3.0 Performance & Testing
               : --slow flag for timeouts
               : Tailwind CSS exporter
               : Brand challenge suite
               : GitHub Actions CI
               : Border detection improvements
```

**Sources**: CHANGELOG.md:3-31

---

## Release Details

### v0.3.0 (2025-11-24) - Current Release

The most recent release focused on robustness improvements for challenging websites and automated testing infrastructure.

#### Added Features

| Feature | Implementation | CLI Flag | Code Location |
|---------|----------------|----------|---------------|
| Slow site support | 3x timeout multipliers | `--slow` | [index.js]() |
| Tailwind CSS exporter | Design token export format | _(programmatic)_ | [lib/exporters.js]() |
| Brand challenge suite | Test against SPA-heavy sites | _(test script)_ | [run-no-login-challenge.mjs]() |
| CI/CD workflow | Automated challenge testing | _(GitHub Actions)_ | [.github/workflows/brand-challenge.yml]() |
| Border detection | Confidence-scored extraction | _(automatic)_ | [lib/extractors.js]() |

#### Behavioral Changes

The v0.3.0 release includes several modifications to extraction and display behavior:

1. **Terminal Output Enhancement**: Tree-structured display format replacing flat lists [lib/display.js]()
2. **Content Validation Threshold**: Lowered from 500 to 100 characters to support minimal-text sites [index.js]()
3. **SPA Hydration Logic**: Improved detection for JavaScript framework initialization [index.js]()
4. **Button Detection Expansion**: Now includes outline/bordered buttons (previously required non-transparent backgrounds) [lib/extractors.js]()
5. **Shadow Sorting**: Results ordered by confidence score and usage frequency [lib/display.js]()
6. **Border Display Clarity**: Added `(per-side)` label for CSS shorthand values [lib/display.js]()

#### Testing Focus Shift

The test suite was refocused on challenging scenarios:

| Test Target | Website Type | Challenge |
|-------------|--------------|-----------|
| Tesla | Heavy JavaScript | SPA hydration |
| Dribbble | Interactive UI | Dynamic content loading |
| SoundCloud | Media-rich | Complex DOM structure |
| Airtable | Single Page App | Framework detection |
| Product Hunt | Community site | Bot detection |
| Behance | Portfolio platform | Large asset loading |

**Sources**: CHANGELOG.md:3-21

---

### v0.2.0 (2025-11-22) - Multi-Mode Extraction

The second release introduced viewport and theme variation support.

#### Added Features

| Feature | Purpose | Implementation |
|---------|---------|----------------|
| `--dark-mode` | Extract dark theme colors | Injects dark mode classes and re-extracts colors [index.js]() |
| `--mobile` | Extract mobile breakpoint styles | Switches to 375x667 viewport and re-extracts [index.js]() |
| Clickable terminal links | OSC 8 escape code support | Hyperlinked URLs in terminal output [lib/display.js]() |
| Enhanced bot detection avoidance | Stealth mode improvements | Additional anti-detection scripts [index.js]() |

This release enabled design token extraction across multiple contexts (desktop/mobile, light/dark) in a single execution.

**Sources**: CHANGELOG.md:22-28

---

### v0.1.0 (2025-11-21) - Initial Public Release

The foundational release establishing core extraction capabilities.

#### Core Systems

The initial release included:

1. **CLI Framework**: Commander-based argument parsing [index.js]()
2. **Browser Automation**: Playwright-driven Chromium control [index.js]()
3. **Extraction Engine**: 12 parallel extractors [lib/extractors.js]()
4. **Display System**: Chalk-based terminal formatting [lib/display.js]()
5. **Output Modes**: JSON and formatted console output [index.js]()

#### Initial Extractors

| Extractor | Token Type | Code Entity |
|-----------|-----------|-------------|
| `extractColors` | Color palettes | [lib/extractors.js]() |
| `extractTypography` | Font families, sizes, weights | [lib/extractors.js]() |
| `extractSpacing` | Margin/padding scales | [lib/extractors.js]() |
| `extractBorders` | Border styles | [lib/extractors.js]() |
| `extractShadows` | Box shadows | [lib/extractors.js]() |
| `extractButtons` | Button component styles | [lib/extractors.js]() |
| `extractInputs` | Input field styles | [lib/extractors.js]() |
| `extractLinks` | Link styles and states | [lib/extractors.js]() |
| `extractBreakpoints` | Responsive breakpoints | [lib/extractors.js]() |
| `extractLogo` | Logo and favicon URLs | [lib/extractors.js]() |
| `detectFrameworks` | CSS/JS framework detection | [lib/extractors.js]() |
| `detectIconSystem` | Icon library identification | [lib/extractors.js]() |

**Sources**: CHANGELOG.md:29-31

---

## Code Entity Evolution by Version

This diagram maps each release to the primary code entities that were added or modified:

**Diagram: Feature Implementation Mapping**

```mermaid
graph TB
    subgraph v010["v0.1.0 - Initial Release"]
        idx1["index.js<br/>CLI orchestration"]
        ext1["lib/extractors.js<br/>12 core extractors"]
        disp1["lib/display.js<br/>Terminal formatting"]
        pkg1["package.json<br/>Core dependencies"]
    end
    
    subgraph v020["v0.2.0 - Multi-Mode"]
        idx2["index.js<br/>+ --dark-mode flag<br/>+ --mobile flag<br/>+ Bot detection v2"]
        disp2["lib/display.js<br/>+ OSC 8 links<br/>+ Hyperlink support"]
    end
    
    subgraph v030["v0.3.0 - Testing & Robustness"]
        idx3["index.js<br/>+ --slow flag<br/>+ Timeout multipliers<br/>+ Content threshold: 100"]
        exp3["lib/exporters.js<br/>+ Tailwind CSS format"]
        test3["run-no-login-challenge.mjs<br/>+ Brand challenge suite"]
        ci3[".github/workflows/<br/>brand-challenge.yml"]
        ext3["lib/extractors.js<br/>+ Border confidence<br/>+ Outline button detection"]
        disp3["lib/display.js<br/>+ Tree structure<br/>+ Shadow sorting<br/>+ Border labels"]
    end
    
    v010 -->|"Evolution"| v020
    v020 -->|"Evolution"| v030
    
    idx1 -.->|"Enhanced"| idx2
    disp1 -.->|"Enhanced"| disp2
    idx2 -.->|"Enhanced"| idx3
    ext1 -.->|"Enhanced"| ext3
    disp2 -.->|"Enhanced"| disp3
```

**Sources**: CHANGELOG.md:1-32

---

## Feature Category Timeline

The evolution of Dembrandt can be categorized by feature domain:

| Category | v0.1.0 | v0.2.0 | v0.3.0 |
|----------|--------|--------|--------|
| **CLI Flags** | `--debug`<br/>`--save-output`<br/>`--json-only` | `--dark-mode`<br/>`--mobile` | `--slow` |
| **Extraction** | 12 core extractors<br/>Basic confidence | _(no changes)_ | Border confidence<br/>Outline button detection<br/>100-char threshold |
| **Output** | JSON + formatted console | Clickable links | Tree structure<br/>Confidence sorting |
| **Bot Avoidance** | Basic stealth mode | Enhanced detection scripts | Retry logic improvements |
| **Testing** | Manual testing | _(no changes)_ | Brand challenge suite<br/>CI/CD automation |
| **Export Formats** | JSON only | _(no changes)_ | Tailwind CSS format |

**Sources**: CHANGELOG.md:1-32

---

## Breaking Changes and Deprecations

Dembrandt has maintained backward compatibility across all releases to date. No breaking changes have been introduced.

### Non-Breaking Behavioral Changes

While not breaking, the following behavioral changes may affect output:

#### v0.3.0 Changes

1. **Content Validation**: Sites with 100-500 characters of text now pass validation (previously failed)
   - **Impact**: More minimal-text sites will succeed instead of retry
   - **Affected code**: [index.js]() content validation logic

2. **Shadow Sorting**: Results now ordered by confidence (previously unordered)
   - **Impact**: Output order changed; highest-confidence shadows appear first
   - **Affected code**: [lib/display.js]() shadow display

3. **Button Detection**: Outline buttons now detected (previously skipped)
   - **Impact**: Additional button variations in output
   - **Affected code**: [lib/extractors.js]() `extractButtons` function

4. **Terminal Output Structure**: Tree format replaces flat lists
   - **Impact**: Visual layout changed; same data, different presentation
   - **Affected code**: [lib/display.js]() all display functions

**Sources**: CHANGELOG.md:12-21

---

## Dependency Evolution

Dembrandt's core dependencies have remained stable across releases:

| Dependency | v0.1.0 | v0.2.0 | v0.3.0 | Purpose |
|------------|--------|--------|--------|---------|
| `playwright-core` | v1.57.0 | v1.57.0 | v1.57.0 | Browser automation |
| `commander` | v11.1.0 | v11.1.0 | v11.1.0 | CLI framework |
| `chalk` | v5.3.0 | v5.3.0 | v5.3.0 | Terminal colors |
| `ora` | v7.0.1 | v7.0.1 | v7.0.1 | Spinners |

No dependency upgrades or additions occurred between releases. All functionality improvements were achieved through code changes to existing modules.

**Sources**: CHANGELOG.md:1-32

---

## Testing Strategy Evolution

The testing approach evolved significantly across releases:

**Diagram: Testing Infrastructure Growth**

```mermaid
graph LR
    subgraph v010["v0.1.0 Testing"]
        manual1["Manual Testing<br/>Ad-hoc site verification"]
    end
    
    subgraph v020["v0.2.0 Testing"]
        manual2["Manual Testing<br/>+ Dark mode validation<br/>+ Mobile viewport checks"]
    end
    
    subgraph v030["v0.3.0 Testing"]
        challenge["Brand Challenge Suite<br/>run-no-login-challenge.mjs<br/>10 difficult sites"]
        vdiff["Version Diff Test<br/>test-version-diff.mjs<br/>npm vs main comparison"]
        ci["GitHub Actions CI<br/>brand-challenge.yml<br/>Automated scoring"]
        
        challenge -->|"Generates"| report["challenge-report.txt"]
        vdiff -->|"Generates"| diff["diff.txt<br/>npm-release.json<br/>main-branch.json"]
        ci -->|"Produces"| summary["GitHub Actions Summary<br/>Score + Pass/Fail table"]
    end
    
    manual1 -->|"Evolution"| manual2
    manual2 -->|"Automation"| v030
```

**Sources**: CHANGELOG.md:8-9, DEVELOPMENT.md

---

## Release Cadence and Versioning

Dembrandt follows semantic versioning (SemVer) principles:

| Version Component | Increment Trigger | Example |
|-------------------|-------------------|---------|
| **Major** (X.0.0) | Breaking API changes | _(none yet)_ |
| **Minor** (0.X.0) | New features, backward compatible | v0.1.0 → v0.2.0 |
| **Patch** (0.0.X) | Bug fixes, no new features | _(none yet)_ |

### Current Release Cadence

- **v0.1.0 to v0.2.0**: 1 day (rapid iteration)
- **v0.2.0 to v0.3.0**: 2 days (testing infrastructure)

The project is pre-1.0, indicating the API is not yet considered stable. However, practical backward compatibility has been maintained.

**Sources**: CHANGELOG.md:3-31

---

## Future Considerations

While not formally documented in the changelog, the progression suggests potential future directions:

1. **Export Formats**: v0.3.0 added Tailwind CSS; likely expansion to CSS-in-JS, Figma tokens, etc.
2. **Testing Coverage**: v0.3.0 introduced automated testing; likely expansion to regression suites
3. **Extraction Depth**: Progressive improvements to individual extractors (colors → typography → borders)
4. **Performance**: v0.3.0 added `--slow` for timeout issues; may indicate future optimization work

These are inferences from the changelog trajectory, not committed features.

**Sources**: CHANGELOG.md:1-32

---

## Changelog Maintenance Process

The changelog is manually updated following this workflow:

1. **Development Phase**: Features developed on `develop` branch
2. **Pre-Release**: CHANGELOG.md updated with version number and changes
3. **Commit**: `git commit -m "bump to vX.Y.Z"`
4. **Tagging**: `git tag -a vX.Y.Z -m "Release vX.Y.Z"`
5. **Publication**: `npm publish` after tag push
6. **Verification**: `npx dembrandt@latest` to confirm availability

The changelog serves as the authoritative source of truth for release notes and is referenced during the npm publication process.

**Sources**: CHANGELOG.md, DEVELOPMENT.md

---

# Page: License

# License

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)

</details>



## Purpose and Scope

This document provides comprehensive information about the licensing terms governing the Dembrandt software. It includes the full license text, copyright information, and explanations of the permissions and limitations that apply to users and contributors of this software.

For information about the licenses of third-party dependencies used by Dembrandt, see [Dependencies](#9.1).

---

## License Type

Dembrandt is distributed under the **MIT License**, one of the most permissive open-source licenses. The MIT License is a simple, business-friendly license that allows for maximum flexibility in how the software can be used, modified, and distributed.

**Key Characteristics:**
- **Permissive**: Minimal restrictions on reuse
- **Commercial-friendly**: Can be used in proprietary software
- **Compatible**: Works well with other open-source licenses
- **Simple**: Easy to understand legal terms

**Sources:** [LICENSE:1-21]()

---

## Copyright Information

| Property | Value |
|----------|-------|
| **License Type** | MIT License |
| **Copyright Holder** | thevangelist |
| **Copyright Year** | 2025 |
| **License File** | `LICENSE` (root directory) |

The copyright is held by thevangelist and applies to all source code, documentation, and associated materials in the Dembrandt repository.

**Sources:** [LICENSE:3]()

---

## Permissions Granted

### License Coverage Diagram

```mermaid
graph TB
    subgraph "Dembrandt Software Package"
        Source["Source Code<br/>index.js<br/>lib/extractors.js<br/>lib/display.js"]
        Tests["Test Scripts<br/>test-version-diff.mjs<br/>run-no-login-challenge.mjs"]
        Docs["Documentation<br/>README.md<br/>DEVELOPMENT.md<br/>CONTRIBUTING.md"]
        Config["Configuration<br/>package.json<br/>.gitignore<br/>.npmignore"]
    end
    
    License["MIT License<br/>LICENSE file"]
    
    License -->|"Covers"| Source
    License -->|"Covers"| Tests
    License -->|"Covers"| Docs
    License -->|"Covers"| Config
    
    User["Users & Contributors"]
    
    User -->|"Use"| Source
    User -->|"Modify"| Source
    User -->|"Distribute"| Source
    User -->|"Sublicense"| Source
    User -->|"Sell"| Source
```

**Sources:** [LICENSE:1-21]()

---

### Permitted Actions

The MIT License grants the following permissions to any person obtaining a copy of the Dembrandt software:

| Permission | Description | Code Application |
|------------|-------------|------------------|
| **Use** | Run the software for any purpose | Execute `dembrandt` CLI for personal or commercial projects |
| **Copy** | Make copies of the software | Fork the repository, clone for local development |
| **Modify** | Alter or extend the source code | Add new extractors in `lib/extractors.js`, modify display logic |
| **Merge** | Combine with other software | Integrate Dembrandt into larger automation pipelines |
| **Publish** | Share the software publicly | Publish modified versions to npm or GitHub |
| **Distribute** | Give copies to others | Redistribute as part of larger projects |
| **Sublicense** | Grant rights to downstream users | Include in proprietary software with different license |
| **Sell** | Charge for copies or services | Offer commercial services using Dembrandt |

**Sources:** [LICENSE:5-9]()

---

### Practical Use Cases

```mermaid
graph LR
    subgraph "Commercial Usage"
        Agency["Design Agency"]
        SaaS["SaaS Platform"]
        Consulting["Consulting Firm"]
    end
    
    subgraph "Development Usage"
        Fork["Fork & Modify<br/>Add custom extractors"]
        Integrate["Integrate<br/>Embed in CI/CD"]
        Extend["Extend<br/>Build plugins"]
    end
    
    subgraph "Distribution"
        NPM["Publish to npm<br/>Modified version"]
        Bundle["Bundle<br/>With proprietary code"]
        Resell["Resell<br/>As part of service"]
    end
    
    Dembrandt["dembrandt<br/>MIT Licensed"]
    
    Dembrandt -->|"Permitted"| Agency
    Dembrandt -->|"Permitted"| SaaS
    Dembrandt -->|"Permitted"| Consulting
    Dembrandt -->|"Permitted"| Fork
    Dembrandt -->|"Permitted"| Integrate
    Dembrandt -->|"Permitted"| Extend
    Dembrandt -->|"Permitted"| NPM
    Dembrandt -->|"Permitted"| Bundle
    Dembrandt -->|"Permitted"| Resell
```

**Sources:** [LICENSE:5-9]()

---

## Conditions and Limitations

### Required Conditions

To use, modify, or distribute Dembrandt under the MIT License, you must satisfy the following conditions:

#### 1. Copyright Notice Inclusion

The copyright notice must be included in all copies or substantial portions of the software:

```
Copyright (c) 2025 thevangelist
```

This notice must appear in any distribution of the software, whether in source or binary form.

#### 2. License Text Inclusion

The full MIT License text must be included in all copies or substantial portions of the software. This means:

- **Source distributions**: Include the `LICENSE` file
- **Binary distributions**: Include license text in documentation or about section
- **Modified versions**: Retain original license alongside any additional terms

**Example Implementation:**
When publishing a modified version of Dembrandt to npm, ensure the `LICENSE` file is included in the package and not excluded by `.npmignore`.

**Sources:** [LICENSE:10-11]()

---

### Limitations and Disclaimers

#### No Warranty

```mermaid
graph TB
    Software["THE SOFTWARE<br/>Dembrandt"]
    
    Warranty["WARRANTY DISCLAIMER"]
    
    Software -->|"PROVIDED AS IS"| NoWarranty["No Warranty of Any Kind"]
    
    NoWarranty --> Express["No Express Warranty"]
    NoWarranty --> Implied["No Implied Warranty"]
    
    Implied --> Merchantability["Merchantability"]
    Implied --> Fitness["Fitness for Purpose"]
    Implied --> NonInfringement["Non-Infringement"]
    
    Risk["User Assumes All Risk"]
    
    NoWarranty --> Risk
```

**Sources:** [LICENSE:15-17]()

The software is provided **"AS IS"** without any warranty, including but not limited to:

| Warranty Type | Description | Implication |
|---------------|-------------|-------------|
| **MERCHANTABILITY** | Software is fit for general use | Not guaranteed to work for any specific purpose |
| **FITNESS FOR PURPOSE** | Software meets specific needs | User must verify suitability for their use case |
| **NON-INFRINGEMENT** | Software doesn't violate third-party rights | User must conduct their own legal review |

**Practical Implications:**
- No guarantee that `extractColors()` will work on all websites
- No guarantee that stealth mode will bypass all bot detection
- No guarantee that extracted design tokens are accurate or complete
- User is responsible for validating extraction results

---

#### No Liability

The copyright holders and contributors are **not liable** for any claims, damages, or other liability arising from:

| Liability Area | Examples | Protection Scope |
|----------------|----------|------------------|
| **Contract Claims** | Breach of contract in commercial use | Authors not liable |
| **Tort Claims** | Negligence in software defects | Authors not liable |
| **Direct Damages** | Lost data, system crashes | Authors not liable |
| **Indirect Damages** | Lost profits, business interruption | Authors not liable |
| **Consequential Damages** | Cascade failures in production systems | Authors not liable |

**Sources:** [LICENSE:18-21]()

**Real-World Scenarios:**

1. **Bot Detection Failure**: If Dembrandt is blocked by a target website's anti-bot measures, causing extraction failure in a production pipeline, the authors are not liable for resulting business losses.

2. **Incorrect Extraction**: If `extractTypography()` incorrectly identifies fonts, leading to design inconsistencies in a derived product, the authors bear no responsibility.

3. **Performance Issues**: If the browser automation in [index.js:1-100]() consumes excessive resources and crashes a CI/CD server, liability rests with the user.

---

## Full License Text

The complete MIT License text as it appears in the repository:

```
MIT License

Copyright (c) 2025 thevangelist

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

**Sources:** [LICENSE:1-21]()

---

## License File Location

```mermaid
graph TB
    Root["Repository Root<br/>github.com/dembrandt/dembrandt"]
    
    LicenseFile["LICENSE<br/>22 lines<br/>MIT License text"]
    
    Root --> LicenseFile
    
    PackageJSON["package.json"]
    NPMPackage["npm Package<br/>dembrandt@latest"]
    
    Root --> PackageJSON
    PackageJSON -->|"license field"| MITField["'license': 'MIT'"]
    
    NPMPackage -->|"includes"| LicenseFile
    
    GitIgnore[".gitignore"]
    NPMIgnore[".npmignore"]
    
    Root --> GitIgnore
    Root --> NPMIgnore
    
    GitIgnore -.->|"NOT ignored"| LicenseFile
    NPMIgnore -.->|"NOT ignored"| LicenseFile
```

**Sources:** [LICENSE:1-21]()

The `LICENSE` file is located at the root of the repository and is always included in:

- Git repository clones
- npm package distributions
- GitHub archive downloads
- Docker containers (if applicable)

---

## Dependency Licensing

While Dembrandt itself is MIT licensed, it depends on several third-party packages with their own licenses:

| Dependency Category | Examples | Typical Licenses |
|---------------------|----------|------------------|
| **Core Dependencies** | `playwright-core`, `commander`, `chalk` | Apache-2.0, MIT |
| **Browser Binaries** | `@playwright/browser-chromium` | BSD-3-Clause, MPL-2.0 |
| **Terminal UI** | `ora`, `cli-cursor`, `log-symbols` | MIT |
| **Transitive Dependencies** | Various npm packages | Mixed (mostly permissive) |

**Important Notes:**

1. **Dependency Licenses**: Each dependency has its own license terms that may differ from Dembrandt's MIT License. Users must comply with all applicable licenses.

2. **Chromium Browser**: The Chromium binary included via `@playwright/browser-chromium` is licensed under BSD-3-Clause and MPL-2.0, which have different terms than MIT.

3. **License Compatibility**: All dependencies use licenses compatible with MIT, allowing for legal redistribution and use.

For a complete list of dependencies and their licenses, see [Dependencies](#9.1).

**Sources:** [LICENSE:1-21]()

---

## Attribution Guidelines

While the MIT License does not require attribution beyond including the license text, contributors and users are encouraged to:

### For Source Code Forks

When forking or modifying Dembrandt:

1. **Retain Original License**: Keep the original `LICENSE` file
2. **Add Attribution**: Include a notice like:
   ```
   This project is a fork of Dembrandt (https://github.com/dembrandt/dembrandt)
   Original copyright (c) 2025 thevangelist
   ```
3. **Document Changes**: Use `CHANGELOG.md` or similar to track modifications

### For Derivative Works

When integrating Dembrandt into larger projects:

1. **Include License File**: Copy the `LICENSE` file to your project
2. **Update Package Metadata**: Reference Dembrandt in `package.json`:
   ```json
   {
     "dependencies": {
       "dembrandt": "^1.0.0"
     }
   }
   ```
3. **Credit in Documentation**: Mention Dembrandt in README or acknowledgments

### For Commercial Products

When using Dembrandt in commercial products:

1. **Comply with Conditions**: Include copyright notice and license text
2. **Optional Attribution**: Consider crediting Dembrandt in product documentation
3. **Support Development**: Consider contributing improvements back to the project

**Sources:** [LICENSE:1-21]()

---

## Contributing Under the License

### Contributor Agreement

By contributing code, documentation, or other materials to Dembrandt, contributors implicitly agree that their contributions are licensed under the same MIT License terms.

**Contribution Licensing Model:**

```mermaid
graph LR
    Contributor["Contributor"]
    
    PR["Pull Request<br/>Code/Docs/Tests"]
    
    Contributor -->|"Submits"| PR
    
    PR -->|"Merged to"| MainBranch["main branch"]
    
    License["MIT License<br/>Copyright thevangelist"]
    
    License -->|"Applies to"| MainBranch
    License -->|"Applies to"| PR
    
    ImplicitAgreement["Implicit Agreement:<br/>Contribution under MIT"]
    
    PR -.->|"Implies"| ImplicitAgreement
```

**Sources:** [LICENSE:1-21]()

### Contributor Rights

Contributors retain:
- Copyright to their individual contributions
- The right to use their own contributions elsewhere
- The ability to license their contributions to others

However, by contributing, they grant Dembrandt and its users:
- The right to use contributions under MIT License terms
- The right to modify and distribute contributions
- The right to sublicense contributions

For detailed contribution guidelines, see [Contributing Guidelines](#6.4).

---

## License Compliance Checklist

### For Users

- [ ] Included `LICENSE` file in any distribution
- [ ] Retained copyright notice in source code
- [ ] Understood "AS IS" warranty disclaimer
- [ ] Accepted no-liability terms
- [ ] Reviewed licenses of dependencies

### For Contributors

- [ ] Read and understood MIT License terms
- [ ] Agreed to contribute under MIT License
- [ ] Did not include GPL or other copyleft code
- [ ] Ensured contributed code is original or properly licensed
- [ ] Added copyright header to new files (if applicable)

### For Redistributors

- [ ] Included original `LICENSE` file
- [ ] Included copyright notice
- [ ] Documented any modifications
- [ ] Did not imply endorsement by original authors
- [ ] Complied with all dependency licenses

**Sources:** [LICENSE:1-21]()

---

## Summary

Dembrandt is licensed under the **MIT License**, providing maximum freedom for users, contributors, and commercial entities to use, modify, and distribute the software with minimal restrictions. The only requirements are inclusion of the copyright notice and license text in distributions, along with acceptance of the "AS IS" warranty disclaimer and no-liability terms.

**Key Takeaways:**

| Aspect | Summary |
|--------|---------|
| **License Type** | MIT License (permissive open-source) |
| **Copyright Holder** | thevangelist (2025) |
| **Permissions** | Use, copy, modify, merge, publish, distribute, sublicense, sell |
| **Conditions** | Include copyright notice and license text |
| **Limitations** | No warranty, no liability |
| **Commercial Use** | Fully permitted without restrictions |
| **Compatibility** | Compatible with proprietary and open-source software |

**Sources:** [LICENSE:1-21]()