<!-- source: DeepWiki mcp.deepwiki.com · repo nicobailon/visual-explainer · page 7 Theming and Dark Mode · fetched 2026-11-19 -->

# Theming and Dark Mode

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [SKILL.md](SKILL.md)
- [references/css-patterns.md](references/css-patterns.md)
- [references/libraries.md](references/libraries.md)

</details>



This document explains the visual-explainer's theming architecture, which uses a two-tier system to support light and dark color schemes. The CSS layer switches themes reactively via `@media (prefers-color-scheme)`, while external libraries (Mermaid, Chart.js, anime.js) read the user's preference once at page load and require a page reload to switch themes.

For the CSS patterns that apply these themes to specific components, see [CSS Patterns Reference](#5.1). For library-specific configuration details beyond theming, see [External Libraries Configuration](#5.2).

---

## Architecture Overview

The theming system operates on two distinct layers with different capabilities:

```mermaid
graph TB
    subgraph "Browser Environment"
        MEDIA["@media (prefers-color-scheme: dark)"]
        PREF["window.matchMedia()"]
    end
    
    subgraph "Tier 1: Reactive CSS Layer"
        ROOT[":root CSS Variables"]
        MEDIAQ["@media Query Override"]
        COMPUTED["getComputedStyle()"]
        
        ROOT --> MEDIAQ
        MEDIA --> MEDIAQ
    end
    
    subgraph "Tier 2: Static Initialization Layer"
        ISDARK["const isDark = matchMedia.matches"]
        TERN["JavaScript Ternaries"]
        
        PREF --> ISDARK
        ISDARK --> TERN
    end
    
    subgraph "External Library Configs"
        MERM["mermaid.initialize({ themeVariables })"]
        CHART["new Chart({ options })"]
        ANIME["anime({ targets })"]
        
        TERN --> MERM
        TERN --> CHART
        TERN --> ANIME
    end
    
    subgraph "CSS Override Bridge"
        OVERRIDE[".mermaid .nodeLabel { color: var(--text) !important }"]
        
        MEDIAQ -.reads at runtime.-> OVERRIDE
        MERM -.rendered SVG.-> OVERRIDE
    end
    
    MEDIAQ -->|"Reactive switching"| HTML["Page Styles"]
    MERM -->|"Static colors in SVG"| SVG["Mermaid Diagram"]
    CHART -->|"Static colors in canvas"| CANVAS["Chart.js Canvas"]
    ANIME -->|"Respects prefers-reduced-motion"| ANIM["Animations"]
    
    OVERRIDE -->|"Forces reactive colors"| SVG
```

**Sources:** [SKILL.md:100-110](), [references/libraries.md:326-334](), [references/css-patterns.md:6-51]()

---

## Tier 1: CSS Custom Properties (Reactive)

The CSS layer defines all color palettes as custom properties in `:root`, with overrides in an `@media (prefers-color-scheme: dark)` query. This allows immediate theme switching when the user changes their system preference.

### Base Pattern

The system defines both light and dark palettes. The default palette goes in `:root`, and the alternate goes in the media query:

```mermaid
graph LR
    ROOT[":root { --bg: light-value }"]
    DARK["@media (prefers-color-scheme: dark)"]
    OVERRIDE[":root { --bg: dark-value }"]
    ELEM["body { background: var(--bg) }"]
    
    ROOT --> ELEM
    DARK --> OVERRIDE
    OVERRIDE -.overrides.-> ROOT
    OVERRIDE --> ELEM
```

**Sources:** [references/css-patterns.md:9-50](), [SKILL.md:100-110]()

### Variable Categories

The palette defines four categories of variables:

| Category | Variables | Purpose |
|----------|-----------|---------|
| **Base surfaces** | `--bg`, `--surface`, `--surface-elevated` | Page background and card surfaces with depth tiers |
| **Borders** | `--border`, `--border-bright` | Low-opacity borders (8% in light, 6% in dark) |
| **Text** | `--text`, `--text-dim` | Primary and secondary text colors |
| **Semantic accents** | `--node-a`, `--node-b`, `--node-c`, and their `-dim` variants | Diagram element colors with background-safe transparency |

Each accent color has a full variant (e.g., `--node-a`) for borders and foregrounds, and a dim variant (e.g., `--node-a-dim`) for backgrounds and subtle tints.

**Sources:** [references/css-patterns.md:10-50]()

### Implementation Example

[references/css-patterns.md:9-50]() demonstrates the complete pattern:

```css
:root {
  --bg: #f8f9fa;
  --surface: #ffffff;
  --border: rgba(0, 0, 0, 0.08);
  --text: #1a1a2e;
  --accent: #0891b2;
  --accent-dim: rgba(8, 145, 178, 0.1);
}

@media (prefers-color-scheme: dark) {
  :root {
    --bg: #0d1117;
    --surface: #161b22;
    --border: rgba(255, 255, 255, 0.06);
    --text: #e6edf3;
    --accent: #22d3ee;
    --accent-dim: rgba(34, 211, 238, 0.12);
  }
}
```

All page styles reference these variables via `var(--bg)`, `var(--text)`, etc., ensuring automatic updates when the media query activates.

**Sources:** [references/css-patterns.md:9-50]()

---

## Tier 2: External Library Initialization (Static)

External libraries initialize once at page load. They cannot reactively respond to theme changes because their rendering happens in isolated contexts (SVG for Mermaid, canvas for Chart.js).

### Initialization Pattern

All libraries follow the same pattern:

```mermaid
graph TD
    LOAD["Page Load"]
    MATCH["window.matchMedia('(prefers-color-scheme: dark)')"]
    ISDARK["const isDark = mediaQuery.matches"]
    
    LOAD --> MATCH
    MATCH --> ISDARK
    
    ISDARK --> COND{"isDark === true?"}
    
    COND -->|Yes| DVAL["Use dark palette values"]
    COND -->|No| LVAL["Use light palette values"]
    
    DVAL --> INIT["Library initialization"]
    LVAL --> INIT
    
    INIT --> RENDER["Static rendering (SVG/Canvas)"]
    RENDER --> LOCKED["Theme locked until reload"]
```

**Sources:** [references/libraries.md:326-334](), [references/libraries.md:40-68](), [references/libraries.md:346-376]()

### The `isDark` Boolean

Every library-dependent script starts with:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;
```

This boolean determines color selection via JavaScript ternaries:

```javascript
primaryColor: isDark ? '#2d1b69' : '#ede9fe'
```

The value is read once and never updated. If the user switches their system theme, the library colors remain unchanged until the page reloads.

**Sources:** [references/libraries.md:40-42](), [references/libraries.md:330-331](), [references/libraries.md:346]()

---

## Mermaid Theming

Mermaid has the most complex theming requirements due to its SVG rendering and extensive customization surface.

### Base Theme Requirement

Mermaid must use `theme: 'base'` — it's the only theme that respects all `themeVariables` overrides. Built-in themes (`default`, `dark`, `forest`, `neutral`) ignore most customization.

```mermaid
graph LR
    INIT["mermaid.initialize()"]
    THEME["theme: 'base'"]
    VARS["themeVariables: { ... }"]
    
    INIT --> THEME
    INIT --> VARS
    
    THEME --> FULL["Full variable control"]
    VARS --> FULL
    
    THEME2["theme: 'default'"] -.blocked.-> IGNORE["Most variables ignored"]
```

**Sources:** [references/libraries.md:35-36](), [SKILL.md:67]()

### themeVariables Configuration

[references/libraries.md:40-68]() shows the complete initialization:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

mermaid.initialize({
  startOnLoad: true,
  theme: 'base',
  look: 'classic',  // or 'handDrawn'
  themeVariables: {
    // Node backgrounds and borders
    primaryColor: isDark ? '#2d1b69' : '#ede9fe',
    primaryBorderColor: isDark ? '#7c3aed' : '#8b5cf6',
    primaryTextColor: isDark ? '#e6edf3' : '#1a1a2e',
    
    // Edge colors
    lineColor: isDark ? '#6b7280' : '#9ca3af',
    
    // Global text
    fontSize: '16px',
    fontFamily: 'var(--font-body)',
  }
});
```

These variables set the *default* colors for Mermaid's internal rendering, but they're static once set.

**Sources:** [references/libraries.md:40-68]()

### The CSS Override Bridge

The critical limitation: `themeVariables.primaryTextColor` only affects DEFAULT nodes. Any `classDef` that sets `color:` will hardcode a value that breaks in the opposite color scheme.

The workaround uses CSS overrides to force Mermaid's SVG text elements to use reactive CSS variables:

[references/libraries.md:120-128]():

```css
/* Force node/edge text to follow page's color scheme */
.mermaid .nodeLabel { 
  color: var(--text) !important; 
}

.mermaid .edgeLabel { 
  color: var(--text-dim) !important; 
  background-color: var(--bg) !important; 
}

.mermaid .edgeLabel rect { 
  fill: var(--bg) !important; 
}
```

This bridges the static `themeVariables` (which set node backgrounds and borders) with the reactive CSS layer (which sets text colors). Without these overrides, Mermaid diagrams have broken text colors in one theme.

**Sources:** [references/libraries.md:120-128]()

### classDef Limitations

Mermaid's `classDef` syntax accepts static text only — no CSS variables or JavaScript ternaries. Two rules prevent theme breakage:

**Rule 1: Never set `color:` in classDef**

```mermaid
graph LR
    WRONG["classDef highlight color:#7c3aed"]
    RIGHT["classDef highlight fill:#b5761433,stroke:#b57614"]
    
    WRONG -.hardcodes.-> BREAK["Breaks in opposite theme"]
    RIGHT -.lets CSS override.-> WORKS["Works in both themes"]
```

The CSS overrides can only fix text color if `classDef` doesn't set it.

**Rule 2: Use semi-transparent fills (8-digit hex)**

Opaque fills like `fill:#fefce8` render as bright boxes in dark mode. Semi-transparent fills (alpha `20`-`77`) tint the underlying surface color, which works in both themes:

```
classDef highlight fill:#b5761433,stroke:#b57614,stroke-width:2px
```

**Sources:** [references/libraries.md:175-189]()

### Mermaid Theming Flow

```mermaid
sequenceDiagram
    participant Page as Page Load
    participant JS as JavaScript
    participant Merm as mermaid.initialize()
    participant SVG as Rendered SVG
    participant CSS as CSS Overrides
    participant User as User Theme Switch
    
    Page->>JS: Execute <script type="module">
    JS->>JS: const isDark = matchMedia().matches
    JS->>Merm: theme: 'base', themeVariables: { ... }
    Merm->>SVG: Render diagram with static colors
    CSS->>SVG: Apply .nodeLabel { color: var(--text) !important }
    SVG->>User: Display with reactive text colors
    
    User->>User: Switch OS to light/dark mode
    Note over SVG: Node backgrounds/borders stay same
    CSS->>SVG: Text colors update via var(--text)
    SVG->>User: Partially updated theme
```

**Sources:** [references/libraries.md:326-334](), [references/libraries.md:120-128]()

---

## Chart.js Theming

Chart.js follows the same `isDark` pattern but requires manual color configuration for every chart element.

### Initialization Pattern

[references/libraries.md:346-376]() demonstrates the pattern:

```javascript
const isDark = window.matchMedia('(prefers-color-scheme: dark)').matches;

// Define palette based on isDark
const textColor = isDark ? '#8b949e' : '#6b7280';
const gridColor = isDark ? 'rgba(255,255,255,0.06)' : 'rgba(0,0,0,0.06)';

// Read font family from CSS variable
const fontFamily = getComputedStyle(document.documentElement)
  .getPropertyValue('--font-body').trim() || 'system-ui, sans-serif';

new Chart(document.getElementById('myChart'), {
  type: 'bar',
  data: {
    datasets: [{
      backgroundColor: isDark ? 'rgba(129, 140, 248, 0.6)' : 'rgba(79, 70, 229, 0.6)',
      borderColor: isDark ? '#818cf8' : '#4f46e5',
    }]
  },
  options: {
    plugins: {
      legend: { labels: { color: textColor, font: { family: fontFamily } } }
    },
    scales: {
      x: { ticks: { color: textColor }, grid: { color: gridColor } },
      y: { ticks: { color: textColor }, grid: { color: gridColor } }
    }
  }
});
```

Unlike Mermaid, Chart.js has no CSS override mechanism. All colors are locked at initialization. Font family can be read from CSS variables via `getComputedStyle()`, but colors must be set via JavaScript ternaries.

**Sources:** [references/libraries.md:346-376]()

---

## anime.js and Accessibility

anime.js respects `prefers-reduced-motion` to disable animations for users with motion sensitivity:

[references/libraries.md:402-434]() shows the pattern:

```javascript
const prefersReduced = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

if (!prefersReduced) {
  anime({
    targets: '.node',
    opacity: [0, 1],
    translateY: [20, 0],
    delay: anime.stagger(80, { start: 200 }),
    easing: 'easeOutCubic',
    duration: 500,
  });
}
```

Corresponding CSS ensures elements are visible if animations don't run:

```css
.node { opacity: 0; }

@media (prefers-reduced-motion: reduce) {
  .node { opacity: 1 !important; }
}
```

anime.js has minimal theme interaction — it doesn't set colors directly. The system uses the same `isDark` boolean if animations need theme-aware colors (e.g., for `strokeDashoffset` animation colors).

**Sources:** [references/libraries.md:402-444](), [references/css-patterns.md:799-807]()

---

## Workarounds and Limitations

### Limitation: Static Library Colors

Mermaid SVG internals, Chart.js canvases, and anime.js configurations cannot update when the user switches their system theme. Only a page reload re-evaluates `isDark` and reinitializes libraries.

### Workaround: CSS Overrides for Mermaid

The CSS override pattern bridges reactive and static layers for Mermaid text:

```mermaid
graph TB
    VARS["themeVariables (static)"]
    CSS["CSS overrides (reactive)"]
    
    VARS -->|Sets| BG["Node backgrounds"]
    VARS -->|Sets| BORDER["Node borders"]
    VARS -->|Attempts to set| TEXT["Node text"]
    
    CSS -->|Overrides| TEXT
    CSS -->|Updates on theme switch| REACTIVE["var(--text)"]
    
    REACTIVE -.reads from.-> MEDIAQ["@media (prefers-color-scheme: dark)"]
```

This gives Mermaid diagrams *partial* reactivity: text colors update, but node backgrounds and borders remain locked until reload.

**Sources:** [references/libraries.md:120-128](), [Diagram 5 from context]()

### Design Decision: Dark-First vs Light-First

SKILL.md recommends choosing the primary aesthetic for `:root` and putting the alternate in the media query:

| Aesthetic | Primary Palette | Pattern |
|-----------|----------------|---------|
| Editorial, blueprint, paper/ink | Light | `:root` = light, `@media` = dark |
| Neon, terminal, IDE-inspired | Dark | `:root` = dark, `@media` = light |

This ensures the diagram's intended aesthetic appears in the default state, with the alternate theme as a fallback.

**Sources:** [SKILL.md:100-110]()

### Limitation: No Live Theme Switching UI

The system relies on OS-level theme preferences. There's no in-page toggle for theme switching because:

1. CSS variables respond to `@media` automatically (no JS needed)
2. External libraries can't update without full reinitialization
3. Full reinitialization would re-render diagrams (visual disruption)

Users who want to preview both themes must change their OS setting and reload the page.

**Sources:** [references/libraries.md:326-334]()

---

## Theme Definition Checklist

When defining a new theme palette, ensure all variable categories are set:

```mermaid
graph TD
    START["Define New Palette"]
    
    START --> CAT1["Base Surfaces<br/>--bg, --surface, --surface-elevated"]
    START --> CAT2["Borders<br/>--border, --border-bright"]
    START --> CAT3["Text<br/>--text, --text-dim"]
    START --> CAT4["Accents<br/>--node-a/b/c, --accent"]
    START --> CAT5["Accent Backgrounds<br/>-dim variants"]
    
    CAT1 --> TEST1{"2-4% lightness<br/>difference between<br/>surface tiers?"}
    CAT2 --> TEST2{"Borders at<br/>6-8% opacity?"}
    CAT3 --> TEST3{"Sufficient<br/>contrast ratio?"}
    CAT4 --> TEST4{"3-5 accent<br/>colors defined?"}
    CAT5 --> TEST5{"Each accent has<br/>dim variant at<br/>10-12% alpha?"}
    
    TEST1 -->|Yes| LIGHT["Light palette complete"]
    TEST2 -->|Yes| LIGHT
    TEST3 -->|Yes| LIGHT
    TEST4 -->|Yes| LIGHT
    TEST5 -->|Yes| LIGHT
    
    LIGHT --> DARK["Define dark palette<br/>in @media query"]
    
    DARK --> ISDARK["Set isDark ternaries<br/>for external libraries"]
    
    ISDARK --> VERIFY["Verify both themes<br/>in browser"]
```

**Sources:** [references/css-patterns.md:9-50](), [SKILL.md:100-110](), [SKILL.md:221-222]()

---

## Typography Integration

Font family references bridge CSS variables and external library configs:

[references/libraries.md:449-462]() shows the font loading pattern:

```html
<link href="https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;700&family=Space+Mono:wght@400;700&display=swap" rel="stylesheet">
```

Fonts are defined as CSS variables:

```css
:root {
  --font-body: 'Outfit', system-ui, sans-serif;
  --font-mono: 'Space Mono', 'SF Mono', Consolas, monospace;
}
```

External libraries read these variables at initialization:

```javascript
// Mermaid
mermaid.initialize({
  themeVariables: {
    fontFamily: 'var(--font-body)'
  }
});

// Chart.js
const fontFamily = getComputedStyle(document.documentElement)
  .getPropertyValue('--font-body').trim();
```

This ensures consistent typography across CSS-rendered content and library-rendered diagrams.

**Sources:** [references/libraries.md:61-62](), [references/libraries.md:349-350](), [references/libraries.md:449-462]()

---

## Summary

The visual-explainer theming system splits color management across two tiers:

| Layer | Technology | Reactive? | Coverage |
|-------|-----------|-----------|----------|
| **CSS Variables** | `:root` + `@media` | Yes | Page styles, Mermaid text via overrides |
| **Library Init** | JavaScript ternaries | No | Mermaid node colors, Chart.js, anime.js |

The CSS override bridge for Mermaid (`.nodeLabel { color: var(--text) !important }`) provides partial reactivity, allowing text to update without page reload while node backgrounds remain static.

All external libraries read `window.matchMedia('(prefers-color-scheme: dark)').matches` once at load to select between light and dark palettes via JavaScript ternaries. Theme switching requires a page reload.

**Sources:** [SKILL.md:100-110](), [references/libraries.md:326-334](), [references/css-patterns.md:6-51](), [references/libraries.md:120-128]()

---

