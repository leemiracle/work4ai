<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 10 Troubleshooting and Limitations · fetched 2026-11-19 -->

# Troubleshooting and Limitations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [SKILL.md](SKILL.md)
- [references/libraries.md](references/libraries.md)

</details>



This page documents known limitations of the visual-explainer system, common issues users encounter, and systematic troubleshooting procedures. For general usage patterns, see [Slash Commands](#4). For advanced customization that can work around some limitations, see [Advanced Topics](#9).

## Purpose and Scope

This documentation covers:
- **Architectural constraints** that cannot be changed without major redesign
- **Library-specific limitations** inherited from Mermaid.js, Chart.js, and browser rendering
- **Common failure patterns** and their root causes
- **Diagnostic procedures** following the 7-gate quality check system
- **Workarounds and fixes** for known issues

This is not a general debugging guide for agent behavior—it focuses on the HTML generation and rendering subsystem.

---

## Known System Limitations

### Browser Dependency

The system generates HTML files that require a web browser to view. There is no terminal rendering fallback.

**Implication:** Users working over SSH without X11 forwarding or in pure terminal environments cannot view output directly. The generated files must be copied to a machine with browser access or viewed via a remote desktop protocol.

**Workaround:** Generate the HTML file and transfer it to a browsing-capable environment. All files are self-contained (CDN dependencies excepted) and will render correctly on any device with browser support.

Sources: [README.md:109]()

---

### Theme Switching Requires Page Refresh

The system uses CSS custom properties with `@media (prefers-color-scheme)` for reactive theme switching, but Mermaid.js initializes its theme once at page load and cannot reactively update.

**Diagram: Theme Switching Architecture**

```mermaid
graph TD
    OSTheme["OS Theme Setting<br/>(Light/Dark)"]
    PageLoad["Page Load Event"]
    
    subgraph ReactiveComponents["Reactive Components"]
        CSSVars["CSS Custom Properties<br/>--bg, --text, --surface"]
        MediaQuery["@media (prefers-color-scheme)"]
        PageStyle["Page Background & Text"]
        CardStyle["Card Styling"]
    end
    
    subgraph StaticComponents["Static Components (Require Refresh)"]
        MermaidInit["mermaid.initialize()"]
        ThemeVars["themeVariables Config"]
        SVGRender["SVG Node/Edge Colors"]
    end
    
    subgraph WorkaroundLayer["Workaround Layer"]
        CSSOverrides["CSS !important Overrides<br/>.nodeLabel, .edgeLabel"]
        PartialReactive["Partial Theme Response"]
    end
    
    OSTheme -->|Detected at| PageLoad
    PageLoad --> MermaidInit
    MermaidInit -->|Sets once| ThemeVars
    ThemeVars -->|Baked into| SVGRender
    
    OSTheme -->|Live monitoring| MediaQuery
    MediaQuery -->|Updates instantly| CSSVars
    CSSVars --> PageStyle
    CSSVars --> CardStyle
    
    CSSOverrides -.Partially fixes.-> SVGRender
    CSSOverrides --> PartialReactive
    
    style SVGRender fill:#fee,stroke:#c33
    style MermaidInit fill:#fee,stroke:#c33
    style CSSOverrides fill:#ffc,stroke:#fa0
```

**Root Cause:** Mermaid reads `window.matchMedia('(prefers-color-scheme: dark)').matches` once during initialization and passes the result to `themeVariables` configuration. These values are baked into the SVG DOM.

**Behavior:**
- Page background, text, and card styling: **Updates instantly** when OS theme changes
- Mermaid diagram node/edge colors: **Require page refresh** to update
- Mermaid text labels: **Partially reactive** via CSS overrides (see workaround)

**Workaround:** The system applies CSS overrides to force Mermaid text labels to use CSS variables:

```css
.mermaid .nodeLabel { color: var(--text) !important; }
.mermaid .edgeLabel { color: var(--text-dim) !important; }
```

This makes text respond to theme changes, but node fill colors remain static until refresh.

Sources: [libraries.md:327-334](), [libraries.md:124-127](), [README.md:110]()

---

### Model Capability Variance

The skill provides design guidance and reference templates, but output quality depends on the AI model's ability to follow complex multi-step instructions, understand CSS/HTML patterns, and maintain aesthetic consistency.

**Observable Differences:**
- **Capable models** (Claude 3.5 Sonnet, GPT-4): Follow the 4-phase workflow, vary aesthetics between generations, apply depth tiers correctly
- **Less capable models**: May collapse phases, reuse the same aesthetic repeatedly, or skip quality checks

**Mitigation:** The skill's reference system (`css-patterns.md`, `libraries.md`, `responsive-nav.md`) provides concrete examples rather than abstract principles, reducing the burden on model reasoning. Templates are complete working examples, not specifications to be implemented.

Sources: [README.md:111](), [SKILL.md:1-9]()

---

### Optional surf-cli Dependency

AI image generation via `surf-cli` is optional. The system checks availability with `which surf` and gracefully degrades if not present.

**Diagram: surf-cli Integration Flow**

```mermaid
graph LR
    Generate["HTML Generation Phase"]
    CheckSurf["which surf"]
    
    SurfAvailable{{"surf-cli<br/>Installed?"}}
    
    GenImage["surf gemini 'prompt'<br/>--generate-image /tmp/ve-img.png"]
    Base64["base64 encode"]
    EmbedImg["Embed as data URI<br/>data:image/png;base64,..."]
    
    SkipImage["Skip Image Generation"]
    
    WriteHTML["Write HTML File"]
    OpenBrowser["Open Browser"]
    
    Generate --> CheckSurf
    CheckSurf --> SurfAvailable
    
    SurfAvailable -->|Yes| GenImage
    GenImage --> Base64
    Base64 --> EmbedImg
    EmbedImg --> WriteHTML
    
    SurfAvailable -->|No| SkipImage
    SkipImage --> WriteHTML
    
    WriteHTML --> OpenBrowser
    
    style SkipImage fill:#efe,stroke:#393
    style GenImage fill:#eef,stroke:#339
```

**Limitation:** Images cannot be generated without `surf-cli`. The system will not error—it simply omits images from the output.

**Installation:** See [AI Image Generation with surf-cli](#9.2) for setup instructions.

Sources: [README.md:50](), [SKILL.md:71-92]()

---

## Common Issues and Solutions

### Mermaid Diagram Not Rendering

**Symptoms:**
- Blank space where diagram should appear
- Console error: `"Syntax error in text"`
- Diagram code visible as plain text

**Common Causes and Fixes:**

| Issue | Detection | Solution |
|-------|-----------|----------|
| **Special characters in labels** | Labels contain `:`, `()`, `[]`, `&` without quotes | Wrap labels in double quotes: `A["handleRequest()"]` |
| **Invalid node IDs** | IDs contain spaces or punctuation | Use alphanumeric IDs only: `userSvc["User Service"]` |
| **Missing ELK import** | `layout: 'elk'` in config but no import | Add `@mermaid-js/layout-elk` import (see below) |
| **Unescaped pipes in labels** | Label contains literal `\|` character | Use `#124;` or rephrase: `"send \| receive"` → `"send or receive"` |
| **Mixed diagram syntax** | Using flowchart arrows (`-->`) in sequence diagram | Check diagram type and use correct syntax |
| **classDef color conflicts** | `color:` set in classDef | Remove `color:` from classDef; rely on CSS overrides |

**Diagram: Mermaid Rendering Pipeline and Failure Points**

```mermaid
graph TD
    Parse["Mermaid Parser<br/>(mermaid.min.js)"]
    
    Validate{{"Syntax<br/>Valid?"}}
    
    Layout["Layout Engine<br/>(dagre or elk)"]
    
    LayoutAvail{{"Layout Engine<br/>Available?"}}
    
    Render["SVG Renderer"]
    
    Theme["Apply themeVariables"]
    
    CSSOverride["CSS Overrides<br/>(.nodeLabel, .edgeLabel)"]
    
    Display["Display in .mermaid-wrap"]
    
    ErrorA["Parse Error<br/>Blank space or text visible"]
    ErrorB["Layout Fallback<br/>dagre used instead of elk"]
    ErrorC["Theme Mismatch<br/>Colors don't match page"]
    
    Parse --> Validate
    Validate -->|No| ErrorA
    Validate -->|Yes| Layout
    
    Layout --> LayoutAvail
    LayoutAvail -->|No| ErrorB
    LayoutAvail -->|Yes| Render
    
    Render --> Theme
    Theme --> CSSOverride
    CSSOverride --> Display
    
    Theme -.Missing custom theme.-> ErrorC
    
    style ErrorA fill:#fee,stroke:#c33
    style ErrorB fill:#ffc,stroke:#fa0
    style ErrorC fill:#ffc,stroke:#fa0
```

**ELK Layout Missing:**

If using `layout: 'elk'` without importing the ELK package, Mermaid silently falls back to dagre layout. Complex graphs will have poor positioning.

**Fix:** Add both imports:

```javascript
import mermaid from 'https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.esm.min.mjs';
import elkLayouts from 'https://cdn.jsdelivr.net/npm/@mermaid-js/layout-elk/dist/mermaid-layout-elk.esm.min.mjs';

mermaid.registerLayoutLoaders(elkLayouts);
mermaid.initialize({ startOnLoad: true, layout: 'elk', /* ... */ });
```

Sources: [libraries.md:20-31](), [libraries.md:199-240]()

---

### stateDiagram-v2 Label Limitations

State diagram transition labels have a strict parser that breaks on special characters that work fine in flowcharts.

**Forbidden in stateDiagram-v2 Labels:**
- `<br/>` (multi-line breaks)
- Parentheses: `cancel()`, `func(arg)`
- Multiple colons: `status: active`
- HTML entities: `&nbsp;`, `&amp;`

**Error Behavior:** Silent parse failure—the diagram renders but transitions with invalid labels disappear.

**Diagram: State Diagram Label Parsing vs Flowchart**

```mermaid
graph LR
    Input["Transition Label Text"]
    
    SDiagram["stateDiagram-v2 Parser"]
    FChart["flowchart Parser"]
    
    ValidSD{{"Simple<br/>Text Only?"}}
    ValidFC{{"Any<br/>Character?"}}
    
    RenderSD["Render Transition"]
    RenderFC["Render Edge"]
    
    ErrorSD["Silent Failure<br/>Transition Missing"]
    
    Input --> SDiagram
    Input --> FChart
    
    SDiagram --> ValidSD
    ValidSD -->|Yes| RenderSD
    ValidSD -->|No| ErrorSD
    
    FChart --> ValidFC
    ValidFC -->|Yes, if quoted| RenderFC
    
    style ErrorSD fill:#fee,stroke:#c33
    style ValidFC fill:#efe,stroke:#393
```

**Workaround:** Use `flowchart LR` instead of `stateDiagram-v2` when labels need special characters or multi-line text:

```
flowchart LR
    Draft --> Review
    Review -->|"approve()<br/>confidence: 90%"| Approved
    Review -->|"reject(reason)"| Draft
```

Flowcharts support quoted labels with `|"label text"|` syntax and handle `<br/>` correctly.

Sources: [SKILL.md:156](), [libraries.md:190-197]()

---

### Content Overflow and Clipping

**Symptoms:**
- Text extends beyond card boundaries
- Horizontal scrollbars appear unexpectedly
- Flex/grid items wider than parent container
- List markers (`<li>`) disappear or wrap incorrectly

**Root Causes:**

1. **Flex/Grid minimum content size:** By default, flex and grid items cannot shrink below their content's intrinsic width. Long unbreakable strings (file paths, code symbols) cause overflow.

2. **List marker flex wrapping:** Using `display: flex` on `<li>` creates anonymous flex items for the marker, which cannot shrink. Lines with multiple inline `<code>` tags overflow.

**Diagram: Overflow Failure Points in Layout**

```mermaid
graph TD
    GridContainer["CSS Grid Container<br/>.architecture, .section-grid"]
    FlexContainer["Flex Container<br/>.node, .card"]
    ListItem["List Item<br/>&lt;li&gt; with marker"]
    
    LongContent["Long Unbreakable Content<br/>path/to/file, VeryLongFunctionName"]
    
    ImplicitMin["Implicit min-width: auto"]
    FlexMarker["Flex Marker (anonymous item)"]
    
    OverflowA["Horizontal Overflow<br/>Content clips container"]
    OverflowB["List Marker Wrapping<br/>Bullets/numbers misaligned"]
    
    GridContainer --> ImplicitMin
    FlexContainer --> ImplicitMin
    
    ImplicitMin --> LongContent
    LongContent --> OverflowA
    
    ListItem --> FlexMarker
    FlexMarker --> OverflowB
    
    style OverflowA fill:#fee,stroke:#c33
    style OverflowB fill:#fee,stroke:#c33
```

**Fixes:**

Apply these CSS rules to prevent overflow:

```css
/* Fix 1: Allow grid/flex items to shrink below content width */
.grid > *,
.flex > * {
  min-width: 0;
}

/* Fix 2: Break long words and URLs */
.node, .card, .section {
  overflow-wrap: break-word;
  word-wrap: break-word;
  word-break: break-word;
}

/* Fix 3: Never use flex on list items */
li {
  display: block; /* NOT flex */
}

/* Fix 4: Absolute positioning for list markers when needed */
ul.custom-markers {
  list-style: none;
  padding-left: 0;
}

ul.custom-markers li {
  position: relative;
  padding-left: 24px;
}

ul.custom-markers li::before {
  content: '•';
  position: absolute;
  left: 8px;
}
```

**Quality Check Reference:** The "No overflow" gate in the quality check system specifically tests for these issues by resizing the browser window to narrow widths.

Sources: [SKILL.md:223-224](), [css-patterns.md reference via SKILL.md:223]()

---

### Missing Mermaid Zoom Controls

**Symptoms:**
- Diagram renders but is too small to read
- Users cannot zoom or pan
- Console error: zoom-related event listeners not found

**Root Cause:** Complex Mermaid diagrams (15+ nodes) render at small scale to fit the viewport. Without zoom controls, they become illegible.

**Mandatory Pattern:**

Every `.mermaid-wrap` container must include:
1. **Zoom buttons:** `+` (zoom in), `−` (zoom out), `reset`
2. **Keyboard zoom:** `Ctrl`/`Cmd` + scroll wheel
3. **Pan with drag:** Click and drag when zoomed in
4. **Cursor feedback:** `grab` when hoverable, `grabbing` when dragging

**Diagram: Zoom Control Components**

```mermaid
graph TD
    Container[".mermaid-wrap Container"]
    
    Buttons["Zoom Buttons<br/>.zoom-controls"]
    ZoomIn["+ Button<br/>scale *= 1.2"]
    ZoomOut["- Button<br/>scale /= 1.2"]
    Reset["Reset Button<br/>scale = 1"]
    
    KeyZoom["Ctrl/Cmd+Scroll<br/>wheel event"]
    DragPan["Click and Drag<br/>mousedown/move/up"]
    
    Transform["CSS transform: scale()<br/>transform-origin: center"]
    Cursor["cursor: grab/grabbing"]
    
    Container --> Buttons
    Buttons --> ZoomIn
    Buttons --> ZoomOut
    Buttons --> Reset
    
    Container --> KeyZoom
    Container --> DragPan
    
    ZoomIn --> Transform
    ZoomOut --> Transform
    Reset --> Transform
    KeyZoom --> Transform
    
    DragPan --> Cursor
    
    style Buttons fill:#eef,stroke:#339
    style Transform fill:#efe,stroke:#393
```

**Implementation Reference:** See `templates/mermaid-flowchart.html` for complete zoom control implementation including JavaScript event handlers.

Sources: [SKILL.md:69](), [SKILL.md:224-225](), [templates/mermaid-flowchart.html reference via SKILL.md:69]()

---

### classDef Cannot Use CSS Variables

**Symptom:** Attempting to use `var(--accent)` in Mermaid `classDef` produces literal text `"var(--accent)"` in the SVG instead of evaluating the variable.

**Root Cause:** `classDef` values are embedded as static strings in the diagram's `<pre>` block. They are not processed by CSS and cannot access CSS custom properties or JavaScript ternaries.

**Restrictions:**

1. **No `color:` in classDef:** Hardcodes a text color that breaks in the opposite theme. Let CSS overrides handle text color.

2. **Use semi-transparent fills only:** 8-digit hex with alpha channel (e.g., `#b5761433`) layers over Mermaid's base background, producing a tint that works in both light and dark modes.

**Valid classDef Pattern:**

```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
classDef muted fill:#7c6f6411,stroke:#7c6f6444,stroke-width:1px
```

**Invalid Patterns (will break):**

```
classDef bad fill:var(--accent),color:var(--text)
classDef alsobad fill:#fefce8,color:#1a1a2e
```

The second example uses opaque fill that renders as a bright box in dark mode, and hardcoded `color:` breaks theme switching.

**Fix:** Remove `color:` entirely and rely on CSS overrides:

```css
.mermaid .nodeLabel { color: var(--text) !important; }
```

Sources: [libraries.md:175-188]()

---

## Debugging Checklist

The system implements a 7-gate quality check system that runs before delivery. Use this checklist to diagnose issues systematically.

### Quality Gates and Failure Modes

| Gate | Test | Common Failure | Diagnostic Command |
|------|------|----------------|-------------------|
| **1. Squint Test** | Visual hierarchy perceivable when blurred | All elements same size/color/weight | Blur browser window; check contrast ratios |
| **2. Swap Test** | Output distinguishable from template after font/color swap | Generic styling, no aesthetic commitment | Compare to `templates/*.html` side-by-side |
| **3. Both Themes** | Light and dark modes both look intentional | Hard-coded colors, broken variables | Toggle OS theme in System Preferences |
| **4. Content Complete** | Conveys what user requested | Missing sections, incomplete data | Cross-reference with prompt requirements |
| **5. Overflow Check** | No clipping or horizontal scroll | `min-width: auto` on grid/flex items | Resize browser to 400px width |
| **6. Mermaid Zoom** | Every `.mermaid-wrap` has zoom controls | Missing buttons, no keyboard zoom | Inspect `.zoom-controls` elements |
| **7. Clean File** | No console errors or layout shifts | Font 404s, Mermaid syntax errors | Open DevTools Console (F12) |

**Diagram: Quality Gate Pipeline**

```mermaid
graph TD
    Generate["HTML Generation Complete"]
    
    G1["Gate 1: Squint Test"]
    G2["Gate 2: Swap Test"]
    G3["Gate 3: Both Themes"]
    G4["Gate 4: Content Complete"]
    G5["Gate 5: Overflow Check"]
    G6["Gate 6: Mermaid Zoom"]
    G7["Gate 7: Clean File"]
    
    F1["Fix: Strengthen Visual Distinction"]
    F2["Fix: Push Aesthetic Further"]
    F3["Fix: Repair Theme Switching"]
    F4["Fix: Add Missing Information"]
    F5["Fix: Apply Overflow Protection"]
    F6["Fix: Add Zoom Controls"]
    F7["Fix: Debug Errors"]
    
    Deliver["Deliver to User"]
    
    Generate --> G1
    G1 -->|Pass| G2
    G1 -->|Fail| F1
    F1 --> G1
    
    G2 -->|Pass| G3
    G2 -->|Fail| F2
    F2 --> G2
    
    G3 -->|Pass| G4
    G3 -->|Fail| F3
    F3 --> G3
    
    G4 -->|Pass| G5
    G4 -->|Fail| F4
    F4 --> G4
    
    G5 -->|Pass| G6
    G5 -->|Fail| F5
    F5 --> G5
    
    G6 -->|Pass| G7
    G6 -->|Fail| F6
    F6 --> G6
    
    G7 -->|Pass| Deliver
    G7 -->|Fail| F7
    F7 --> G7
    
    style Deliver fill:#efe,stroke:#393
```

Sources: [SKILL.md:217-225]()

---

### Console Error Diagnostics

**Opening DevTools:**
- **Chrome/Edge:** `F12` or `Cmd+Option+I` (macOS)
- **Firefox:** `F12` or `Cmd+Option+K` (macOS)
- **Safari:** Enable Develop menu in Preferences, then `Cmd+Option+C`

**Common Console Errors:**

| Error Message | Cause | Fix |
|---------------|-------|-----|
| `Failed to load resource: 404` (font URL) | Google Fonts URL malformed or font name misspelled | Verify `<link>` href matches Google Fonts API |
| `Syntax error in text` (Mermaid) | Invalid Mermaid diagram syntax | Quote labels, simplify IDs, check diagram type |
| `ReferenceError: mermaid is not defined` | Mermaid script not loaded or executed before use | Check `<script type="module">` order |
| `ReferenceError: Chart is not defined` | Chart.js not loaded | Add `<script src="chart.umd.min.js">` |
| `Cannot read property 'matches' of null` | `matchMedia` called on non-existent media query | Check media query syntax in JavaScript |
| `Maximum call stack size exceeded` (anime.js) | Circular animation target reference | Simplify animation selectors |

---

### Browser-Specific Issues

**Safari:**
- Mermaid `handDrawn` mode may render with slight visual artifacts (known upstream issue)
- CSS `backdrop-filter` requires `-webkit-` prefix
- `prefers-color-scheme` support requires Safari 12.1+

**Firefox:**
- Smooth scrolling on `.mermaid-wrap` overflow may stutter with large diagrams
- Custom scrollbar styling (`::-webkit-scrollbar`) not supported—use default scrollbars

**Chrome/Edge:**
- No known rendering issues
- Best compatibility with all CDN libraries

Sources: [General browser compatibility knowledge; no specific file citations]()

---

## File Location Reference

When troubleshooting, these are the key files to inspect:

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Workflow definition | `SKILL.md:1-226` | 4-phase pipeline, quality checks, proactive rendering |
| CSS patterns | `references/css-patterns.md` | Depth tiers, animations, overflow fixes, zoom controls |
| Library config | `references/libraries.md:1-483` | Mermaid theming, Chart.js setup, anime.js choreography |
| Navigation pattern | `references/responsive-nav.md` | Sticky TOC for multi-section pages |
| Architecture template | `templates/architecture.html` | CSS Grid cards (terracotta/sage palette) |
| Mermaid template | `templates/mermaid-flowchart.html` | Diagrams with connections (teal/cyan palette) |
| Table template | `templates/data-table.html` | Data tables, KPIs, dashboards (rose/cranberry palette) |
| Output directory | `~/.agent/diagrams/` | Generated HTML files |

Sources: [SKILL.md:1-9](), [README.md:87-101]()

---

## When to File an Issue

If you encounter a problem not covered in this troubleshooting guide:

1. **Verify it's a skill issue, not model behavior:** Can you reproduce the problem by manually editing the generated HTML?

2. **Check if it's an upstream library issue:** Mermaid.js, Chart.js, and anime.js have their own issue trackers. If the problem reproduces in a minimal HTML file without the skill, file upstream.

3. **Collect diagnostic information:**
   - Generated HTML file
   - Browser console output (screenshots or text)
   - OS and browser versions
   - Steps to reproduce

4. **File at:** `https://github.com/nicobailon/visual-explainer/issues`

For general usage questions or aesthetic feedback, use GitHub Discussions instead of Issues.

Sources: [README.md:5]()