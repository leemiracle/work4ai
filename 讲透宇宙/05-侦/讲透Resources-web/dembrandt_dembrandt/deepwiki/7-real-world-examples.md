<!-- source: DeepWiki mcp.deepwiki.com · repo dembrandt/dembrandt · page 7 Real-World Examples · fetched 2026-11-16 -->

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

