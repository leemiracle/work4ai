<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 5 Advanced Features · fetched 2026-11-16 -->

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

