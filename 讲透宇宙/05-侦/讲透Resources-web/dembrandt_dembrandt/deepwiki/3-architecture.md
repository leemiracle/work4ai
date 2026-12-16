<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 3 Architecture · fetched 2026-11-16 -->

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

