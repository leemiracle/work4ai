<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 2 Getting Started · fetched 2026-11-16 -->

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

