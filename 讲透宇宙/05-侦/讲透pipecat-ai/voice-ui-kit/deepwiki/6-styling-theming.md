<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 6 Styling & Theming · fetched 2026-11-25 -->

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [examples/04-vite/src/main.tsx](examples/04-vite/src/main.tsx)

</details>



The Voice UI Kit provides a flexible styling system built on Tailwind CSS 4, CSS custom properties (CSS variables), and React context for theme state management. The system is designed to integrate seamlessly with existing applications while providing powerful customization options through design tokens, theme variants, and scoped styling strategies.

The styling system supports:
- Light/dark mode with system preference detection
- Custom theme creation through CSS variable overrides
- Scoped styles to isolate Voice UI Kit styles from application styles
- Tailwind CSS 4 integration with custom design tokens
- Optional utilities bundle for enhanced styling capabilities

For information about specific UI component styling, see [Core Components](#4). For build system CSS processing, see [Build Configuration](#8.1).
</thinking>

**Sources:** [docs/content/docs/styling.mdx:1-14](), [package/src/index.css:1-98]()

## Stylesheet Distribution

The Voice UI Kit distributes multiple stylesheet variants to support different integration strategies:

| Import Path | Description | Use Case |
|-------------|-------------|----------|
| `@pipecat-ai/voice-ui-kit/styles` | Global styles | Default integration, styles apply globally |
| `@pipecat-ai/voice-ui-kit/styles.scoped` | Scoped styles with `.vkui-root` prefix | Isolate Voice UI Kit styles from application styles |
| `@pipecat-ai/voice-ui-kit/utilities` | Optional utility classes | Additional design tokens and helper classes |
| `@pipecat-ai/voice-ui-kit/themes/terminal` | Terminal theme variant | Pre-built theme with custom color scheme |

### Global Styles Setup

Import the global styles in your application's CSS file or layout component:

```css
/* In global.css */
@import "@pipecat-ai/voice-ui-kit/styles";
```

Or in a React component:

```tsx
// In layout.tsx or app root
import "@pipecat-ai/voice-ui-kit/styles";
```

### Scoped Styles Setup

When you need to isolate Voice UI Kit styles from your application's styles, use the scoped variant:

```css
/* In global.css */
@import "@pipecat-ai/voice-ui-kit/styles.scoped";
```

Then wrap Voice UI Kit components with the `.vkui-root` class:

```tsx
<div className="vkui-root">
  <ConsoleTemplate {...props} />
</div>
```

All Voice UI Kit utility classes are prefixed with `vkui:` when using scoped styles:

```tsx
<span className="vkui:flex">Scoped utility class</span>
```

**Sources:** [docs/content/docs/styling.mdx:17-58](), [docs/content/docs/styling.mdx:344-366]()

## Theme System Architecture

The Voice UI Kit implements a multi-layer theming system built on CSS custom properties, Tailwind CSS 4, and React context for theme state management.

### Theme Management Flow

Title: **Theme State Management and Persistence**

```mermaid
graph TD
    ThemeProvider["ThemeProvider\n(src/components/ThemeProvider.tsx)"] --> ThemeContext["ThemeProviderContext"]
    ThemeContext --> useTheme["useTheme() hook"]
    useTheme --> Components["UI Components"]
    
    ThemeProvider --> localStorage["localStorage\n(voice-ui-kit-theme)"]
    ThemeProvider --> documentElement["document.documentElement"]
    documentElement --> CSSClasses["CSS Classes\n(.light/.dark)"]
    
    SystemTheme["window.matchMedia\n(prefers-color-scheme: dark)"] --> ThemeProvider
    
    CSSVariables["CSS Custom Properties\n(--color-*, --font-*)"] --> TailwindCSS["Tailwind CSS 4"]
    TailwindCSS --> Components
    
    CSSClasses --> CSSVariables
    
    subgraph "Theme States"
        LightTheme["light"]
        DarkTheme["dark"] 
        SystemTheme2["system"]
    end
    
    ThemeProvider --> LightTheme
    ThemeProvider --> DarkTheme
    ThemeProvider --> SystemTheme2
```

**Sources:** [package/src/components/ThemeProvider.tsx:1-93](), [package/src/index.css:1-98]()

### ThemeProvider Component

The `ThemeProvider` component wraps your application to enable theme management. It handles:
- Theme state management using React Context
- localStorage persistence of theme preferences
- System preference detection via `window.matchMedia()`
- Dynamic CSS class application to `document.documentElement`

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Application children to render |
| `defaultTheme` | `Theme` | `"system"` | Initial theme: "light", "dark", or "system" |
| `storageKey` | `string` | `"voice-ui-kit-theme"` | localStorage key for persistence |
| `disableStorage` | `boolean` | `false` | Disable localStorage persistence |

The system supports three theme modes defined in the `Theme` type:
- `"light"` - Explicit light mode
- `"dark"` - Explicit dark mode  
- `"system"` - Follows browser/OS preference

Title: **ThemeProvider Props and State Flow**

```mermaid
graph LR
    ThemeProviderProps["ThemeProviderProps"] --> ThemeProvider["ThemeProvider"]
    ThemeProvider --> ThemeProviderState["ThemeProviderState"]
    
    subgraph "Input Props"
        children["children"]
        defaultTheme["defaultTheme"]
        storageKey["storageKey"]
        disableStorage["disableStorage"]
    end
    
    subgraph "Exposed State"
        theme["theme: Theme"]
        resolvedTheme["resolvedTheme: 'dark'|'light'"]
        setTheme["setTheme: (theme) => void"]
    end
    
    ThemeProviderProps --> children
    ThemeProviderProps --> defaultTheme
    ThemeProviderProps --> storageKey
    ThemeProviderProps --> disableStorage
    
    ThemeProviderState --> theme
    ThemeProviderState --> resolvedTheme  
    ThemeProviderState --> setTheme
```

**Sources:** [package/src/components/ThemeProvider.tsx:3-15](), [docs/content/docs/styling.mdx:143-188]()

## CSS Variables and Design Tokens

The theming system uses CSS custom properties as design tokens, organized into semantic color categories, typography tokens, and utility variables. These tokens are defined in [package/src/index.css:1-98]().

### Color System Structure

The color system uses semantic naming to support consistent theming across light and dark modes:

| Variable | Purpose | Light Default | Dark Default |
|----------|---------|---------------|--------------|
| `--color-background` | Main background | `oklch(1 0 0)` | `oklch(0.141 0.005 285.823)` |
| `--color-foreground` | Main text | `oklch(0.141 0.005 285.823)` | `oklch(0.985 0 0)` |
| `--color-primary` | Primary actions | `oklch(0.21 0.006 285.885)` | `oklch(0.92 0.004 286.32)` |
| `--color-primary-foreground` | Primary text | `oklch(0.985 0 0)` | `oklch(0.21 0.006 285.885)` |
| `--color-secondary` | Secondary elements | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |
| `--color-muted` | Subdued content | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |
| `--color-border` | Element borders | `oklch(0.92 0.004 286.32)` | `oklch(1 0 0 / 10%)` |
| `--color-input` | Input backgrounds | `oklch(0.967 0.001 286.375)` | `oklch(1 0 0 / 15%)` |
| `--color-ring` | Focus rings | `oklch(0.21 0.006 285.885)` | `oklch(0.92 0.004 286.32)` |
| `--color-accent` | Accent elements | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |

### Typography and Layout Tokens

Title: **Design Token Organization in index.css**

```mermaid
graph TB
    StaticTokens["@theme static\n(line 5-21)"] --> FontTokens["Font Tokens"]
    StaticTokens --> ShadowTokens["Shadow Tokens"]
    StaticTokens --> RadiusTokens["Radius Tokens"]
    
    FontTokens --> fontSans["--font-sans:\nGeist, Inter, system-ui"]
    FontTokens --> fontMono["--font-mono:\nGeist Mono, SF Mono, Consolas"]
    
    ShadowTokens --> shadowXshort["--shadow-xshort"]
    ShadowTokens --> shadowShort["--shadow-short"]
    ShadowTokens --> shadowLong["--shadow-long"]
    ShadowTokens --> shadowXlong["--shadow-xlong"]
    
    RadiusTokens --> radiusLg["--radius-lg: 0.5rem"]
    RadiusTokens --> radiusMd["--radius-md: 0.375rem"]
    RadiusTokens --> radiusSm["--radius-sm: 0.25rem"]
    
    RootTokens[":root\n(line 23-49)"] --> heightPanelHeader["--height-panel-header: 40px"]
    RootTokens --> radiusPanel["--radius-panel: var(--radius-sm)"]
```

Additional layout tokens defined in `:root`:
- `--height-panel-header` - Standard panel header height
- `--radius-panel` - Panel border radius
- `--color-*` variables - Full semantic color palette

**Sources:** [package/src/index.css:5-49]()

### Dark Theme Overrides

Dark theme values are applied via the `.dark` CSS class, which overrides the default light theme variables:

Title: **Dark Theme Variable Override Mechanism**

```mermaid
graph LR
    DarkClass[".dark\n(line 51-79)"] --> ColorOverrides["Color Variable Overrides"]
    
    subgraph "Key Dark Overrides"
        bgDark["--color-background:\noklch(0.141...)"]
        fgDark["--color-foreground:\noklch(0.985...)"] 
        borderDark["--color-border:\noklch(1 0 0 / 10%)"]
        inputDark["--color-input:\noklch(1 0 0 / 15%)"]
        primaryDark["--color-primary:\noklch(0.92...)"]
    end
    
    ColorOverrides --> bgDark
    ColorOverrides --> fgDark
    ColorOverrides --> borderDark
    ColorOverrides --> inputDark
    ColorOverrides --> primaryDark
```

The `.dark` class overrides approximately 20 color variables while preserving typography and layout tokens.

**Sources:** [package/src/index.css:51-79]()

## useTheme Hook

The `useTheme` hook provides access to theme state and controls within any component rendered inside `ThemeProvider`.

### Hook Returns

```mermaid
graph TD
    useTheme["useTheme()\n(src/components/ThemeProvider.tsx:85-92)"] --> Returns["Return Object"]
    
    subgraph "Returned Values"
        theme["theme: Theme\n(current setting)"]
        setTheme["setTheme: (theme) => void\n(update function)"]
        resolvedTheme["resolvedTheme: 'dark'|'light'\n(computed value)"]
    end
    
    Returns --> theme
    Returns --> setTheme
    Returns --> resolvedTheme
    
    ErrorHandling["Error: useTheme must be\nused within ThemeProvider"] --> useTheme
```

The `useTheme` hook provides:
- `theme` - Current theme setting ("light", "dark", or "system")
- `setTheme` - Function to change theme with localStorage persistence
- `resolvedTheme` - Actual computed theme ("light" or "dark"), resolves "system" to actual value

### Usage Example

```tsx
import { useTheme } from "@pipecat-ai/voice-ui-kit";

export function ThemeToggle() {
  const { theme, resolvedTheme, setTheme } = useTheme();
  
  return (
    <div>
      <p>Current: {theme} (resolved: {resolvedTheme})</p>
      <button onClick={() => setTheme("light")}>Light</button>
      <button onClick={() => setTheme("dark")}>Dark</button>
      <button onClick={() => setTheme("system")}>System</button>
    </div>
  );
}
```

**Sources:** [package/src/components/ThemeProvider.tsx:85-92](), [docs/content/docs/styling.mdx:190-209]()

### Theme Persistence and System Detection

The `ThemeProvider` component handles localStorage persistence and system preference detection through two `useEffect` hooks:

Title: **Theme Persistence and System Detection Flow**

```mermaid
graph TB
    Component["ThemeProvider"] --> useEffect1["useEffect 1:\nInitialize from localStorage\n(line 34-41)"]
    Component --> useEffect2["useEffect 2:\nDOM Class Management\n(line 43-76)"]
    
    useEffect1 --> localStorage2["localStorage.getItem\n(storageKey)"]
    localStorage2 --> setTheme2["setTheme(storedTheme)"]
    
    useEffect2 --> resolvedTheme2["Calculate resolvedTheme"]
    resolvedTheme2 --> systemCheck{"theme === 'system'?"}
    
    systemCheck -->|Yes| matchMedia["window.matchMedia\n(prefers-color-scheme: dark)"]
    systemCheck -->|No| useTheme["Use theme value"]
    
    matchMedia --> matches["matches property"]
    matches --> DarkResult["'dark'"]
    matches --> LightResult["'light'"]
    
    DarkResult --> addClass["root.classList.add('dark')"]
    LightResult --> addClass2["root.classList.add('light')"]
    useTheme --> addClass3["root.classList.add(theme)"]
```

**Sources:** [package/src/components/ThemeProvider.tsx:34-76]()

## Tailwind CSS 4 Integration

The Voice UI Kit uses Tailwind CSS 4 with custom design tokens and utility classes to provide a consistent styling foundation.

### Custom Variant Definition

The system defines a custom Tailwind variant for dark mode styling in [package/src/index.css:1-3]():

```css
@custom-variant dark (&:is(.dark *));
```

This creates a `dark:` variant that applies styles when an element is within a `.dark` container, enabling component-level dark mode without requiring global theme changes.

### Custom Utility Classes

The Voice UI Kit defines custom utility classes for common styling patterns not available in standard Tailwind:

| Utility Class | Purpose | Equivalent Tailwind Classes |
|---------------|---------|----------------------------|
| `shadow-xshort` | Extra short shadow | Custom shadow token |
| `shadow-short` | Short shadow | Custom shadow token |
| `shadow-long` | Long shadow | Custom shadow token |
| `shadow-xlong` | Extra long shadow | Custom shadow token |
| `button-sm` | Small button sizing | Custom button size token |
| `button-md` | Medium button sizing | Custom button size token |
| `button-lg` | Large button sizing | Custom button size token |
| `button-xl` | Extra large button sizing | Custom button size token |
| `text-mono-upper` | Monospace uppercase text | `font-mono font-bold text-xs uppercase tracking-wider leading-none` |

### The cn() Utility Function

The Voice UI Kit provides a `cn()` utility function for intelligently merging Tailwind class names, including custom tokens:

```tsx
import { cn } from "@pipecat-ai/voice-ui-kit";

// Properly merges shadow classes
<Card className={cn("shadow-short", className)} />

// Properly merges button sizing
<Button className={cn("button-lg", customClasses)} />
```

The `cn()` function uses `tailwind-merge` internally to handle:
- Custom shadow classes (`shadow-xshort`, `shadow-short`, etc.)
- Custom button sizing classes (`button-sm`, `button-md`, etc.)
- Standard Tailwind utilities
- Custom className props passed to components

This ensures that when developers pass custom classes to components, they merge correctly without conflicts.

**Sources:** [docs/content/docs/styling.mdx:381-408]()

### Base Layer Configuration

Tailwind base styles apply theme variables globally in [package/src/index.css:81-91]():

Title: **Tailwind Base Layer Application**

```mermaid
graph TB
    BaseLayer["@layer base\n(line 81-91)"] --> GlobalStyles["Global Element Styles"]
    GlobalStyles --> AllElements["* selector"]
    GlobalStyles --> RootElement[":root selector"]
    
    AllElements --> borderBorder["@apply border-border"]
    AllElements --> outlineRing["@apply outline-ring/50"]
    
    RootElement --> textForeground["@apply text-foreground"]
    RootElement --> bgBackground["@apply bg-background"]
    RootElement --> fontSans["@apply font-sans"]
    RootElement --> fontSmoothing["antialiased,\n-webkit-font-smoothing,\n-moz-osx-font-smoothing"]
```

**Sources:** [package/src/index.css:81-91]()

### Component Layer Utilities

The system provides component-layer utility classes for text styling in [package/src/index.css:93-97]():

```css
@layer components {
  .text-mono-upper {
    @apply font-mono font-bold text-xs uppercase tracking-wider leading-none;
  }
}
```

**Sources:** [package/src/index.css:93-97]()
</thinking>

### Optional Utilities Bundle

The Voice UI Kit provides an optional `utilities` CSS bundle that includes:
- Additional design tokens for advanced styling
- Helper classes for scanlines, grid/stripe backgrounds
- Sizing shortcuts used by components and examples
- Layout utilities for common composition patterns

Import the utilities bundle after the base styles:

```css
@import "@pipecat-ai/voice-ui-kit/styles";
@import "@pipecat-ai/voice-ui-kit/utilities";
```

**Sources:** [docs/content/docs/styling.mdx:329-342]()

## Custom Themes

The Voice UI Kit supports custom theme creation through CSS variable overrides and custom theme files. The system ships with a minimal default theme designed to be extended.

### Creating a Custom Theme

Custom themes are created by defining a CSS class that overrides the theme's CSS variables:

Title: **Custom Theme Structure**

```mermaid
graph TB
    CustomTheme["Custom Theme File\n(my-theme.css)"] --> CustomVariant["@custom-variant\nmytheme declaration"]
    CustomTheme --> ThemeBlock["@theme block\n(optional)"]
    CustomTheme --> ThemeClass[".mytheme class"]
    
    ThemeBlock --> Keyframes["Local keyframes"]
    ThemeBlock --> Shadows["Custom shadows"]
    
    ThemeClass --> FontVars["Font Variables\n--font-sans, --font-mono"]
    ThemeClass --> ColorVars["Color Variables\n--color-*, --color-*-foreground"]
    ThemeClass --> LayoutVars["Layout Variables\n--radius-*, --shadow-*"]
```

Example custom theme definition:

```css
/* my-theme.css */
@custom-variant mytheme (&:is(.mytheme *));

@theme {
  /* Optional: local keyframes, shadows, etc. */
}

.mytheme {
  --font-sans: system-ui, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, monospace;

  --color-background: #000;
  --color-foreground: #e5e7eb;
  --color-primary: #22c55e;
  --color-secondary: #14532d;
  --color-border: #22c55e;
  --color-input: #0f172a;
  --color-accent: color-mix(in srgb, var(--color-primary) 10%, transparent);
  --color-accent-foreground: var(--color-foreground);
}
```

Apply the theme by adding the class to a container:

```tsx
import "@pipecat-ai/voice-ui-kit/styles";
import "./my-theme.css";

export function App() {
  return (
    <div className="mytheme">
      {/* Your app content */}
    </div>
  );
}
```

**Sources:** [docs/content/docs/styling.mdx:211-248]()

### Pre-Built Theme: Terminal

The Voice UI Kit includes a pre-built "terminal" theme with a retro computing aesthetic:

```css
@import "@pipecat-ai/voice-ui-kit/styles"; 
@import "@pipecat-ai/voice-ui-kit/themes/terminal";
```

Theme files are primarily CSS variable overrides that provide alternative color schemes and styling tokens.

**Sources:** [docs/content/docs/styling.mdx:315-327]()

### Switching Themes at Runtime

Themes can be switched programmatically using the `ThemeProvider` and `useTheme` hook:

#### Global Theme Switching

```tsx
import { ThemeProvider, useTheme } from "@pipecat-ai/voice-ui-kit";

export default function App() {
  return (
    <ThemeProvider defaultTheme="system">
      <ThemeToggle />
      <YourApp />
    </ThemeProvider>
  );
}

function ThemeToggle() {
  const { theme, resolvedTheme, setTheme } = useTheme();
  return (
    <div>
      <span>current: {resolvedTheme}</span>
      <button onClick={() => setTheme("light")}>Light</button>
      <button onClick={() => setTheme("dark")}>Dark</button>
      <button onClick={() => setTheme("system")}>System</button>
    </div>
  );
}
```

#### Scoped Theme Switching

When using scoped styles, apply the theme class to the `.vkui-root` element:

```tsx
import "@pipecat-ai/voice-ui-kit/styles.scoped";
import { ThemeProvider, useTheme } from "@pipecat-ai/voice-ui-kit";

function ScopedRoot() {
  const { resolvedTheme } = useTheme();
  return (
    <div className={`vkui-root ${resolvedTheme}`}>
      <YourApp />
    </div>
  );
}
```

**Sources:** [docs/content/docs/styling.mdx:250-314]()

## Customization Guide

### Application-Level Theme Customization

Applications can extend or override theme variables by importing the base styles and defining custom CSS:

```mermaid
graph TD
    AppLayout["Application Layout"] --> ImportBase["Import @pipecat-ai/voice-ui-kit/styles.css"]
    AppLayout --> CustomCSS["Custom globals.css"]
    
    CustomCSS --> ThemeInline["@theme inline"]
    ThemeInline --> OverrideVars["Override CSS Variables"]
    
    subgraph "Override Examples"
        colorBg["--color-background: var(--background)"]
        colorFg["--color-foreground: var(--foreground)"]
        fontSans2["--font-sans: var(--font-geist-sans)"]
    end
    
    OverrideVars --> colorBg
    OverrideVars --> colorFg
    OverrideVars --> fontSans2
```

**Sources:** [examples/01-console/src/app/layout.tsx:6](), [examples/01-console/src/app/globals.css:8-13]()

### Font Family Customization

Applications can define custom font families using CSS variables:

| Variable | Purpose | Example Override |
|----------|---------|------------------|
| `--font-sans` | Sans-serif font stack | `var(--font-geist-sans)` |
| `--font-mono` | Monospace font stack | `var(--font-geist-mono)` |

### Color Scheme Extensions

Applications can extend the color system by:
1. Defining custom CSS variables in `@theme inline` blocks
2. Using `@media (prefers-color-scheme: dark)` for system-aware defaults
3. Mapping application-specific colors to theme variables

**Sources:** [examples/01-console/src/app/globals.css:15-21]()

## Best Practices

### Theme Provider Setup

Always wrap your application root with `ThemeProvider`:

- Place `ThemeProvider` high in the component tree
- Import the base stylesheet before custom styles
- Use the `useTheme` hook only within `ThemeProvider` context

### CSS Variable Naming

Follow the established naming conventions:
- `--color-*` for color tokens
- `--font-*` for typography tokens  
- `--shadow-*` for shadow definitions
- `--radius-*` for border radius values

### Component Styling

When creating custom components:
- Use Tailwind utility classes that reference theme variables
- Leverage the `dark:` variant for dark mode styles
- Reference semantic color names rather than specific color values

**Sources:** [src/components/ThemeProvider.tsx:1-93](), [src/index.css:1-98]()

---

