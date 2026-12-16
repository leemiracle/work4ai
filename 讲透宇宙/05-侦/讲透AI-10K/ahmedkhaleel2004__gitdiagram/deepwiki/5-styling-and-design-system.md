<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 5 Styling and Design System · fetched 2026-11-19 -->

# Styling and Design System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/components/footer.tsx](src/components/footer.tsx)
- [src/components/ui/button.tsx](src/components/ui/button.tsx)
- [src/components/ui/input.tsx](src/components/ui/input.tsx)
- [src/components/ui/progress.tsx](src/components/ui/progress.tsx)
- [src/styles/globals.css](src/styles/globals.css)
- [tailwind.config.ts](tailwind.config.ts)

</details>



This document covers the styling and design system architecture for GitDiagram, including Tailwind CSS configuration, design tokens, color schemes, typography, animations, and the component styling framework. The system provides a cohesive visual language and consistent styling patterns across the application.

For information about specific UI components and their functionality, see the individual component documentation in [User Interface Components](#3.5) and [Export and Customization](#3.7).

## Tailwind CSS Configuration

GitDiagram uses Tailwind CSS as its primary styling framework with extensive customization through [tailwind.config.ts](). The configuration extends the default Tailwind theme with custom design tokens, animations, and component variants.

### Core Configuration Structure

```mermaid
graph TD
    TailwindConfig["tailwind.config.ts"] --> ThemeExtend["theme.extend"]
    TailwindConfig --> ContentPaths["content: ['./src/**/*.tsx']"]
    TailwindConfig --> Plugins["plugins: [tailwindcss-animate, tailwind-scrollbar]"]
    
    ThemeExtend --> Keyframes["keyframes"]
    ThemeExtend --> Animation["animation"]
    ThemeExtend --> FontFamily["fontFamily"]
    ThemeExtend --> BorderRadius["borderRadius"]
    ThemeExtend --> Colors["colors"]
    
    Keyframes --> FadeInUp["fadeInUp"]
    Keyframes --> FadeIn["fadeIn"]
    Keyframes --> DotAnimations["dot1, dot2, dot3"]
    
    Animation --> FadeInUpAnim["fade-in-up"]
    Animation --> FadeInAnim["fade-in"]
    
    Colors --> DesignTokens["CSS Variable References"]
    BorderRadius --> RadiusVar["var(--radius)"]
    FontFamily --> GeistSans["var(--font-geist-sans)"]
```

The configuration supports dark mode through the `class` strategy and includes custom plugins for animations and scrollbar styling.

**Sources:** [tailwind.config.ts:1-90]()

### Animation System

The design system includes custom keyframe animations for loading states and user interactions:

| Animation | Purpose | Duration | Behavior |
|-----------|---------|----------|----------|
| `fadeInUp` | Loading indicators | 3s infinite | Fade in, move up, fade out |
| `fadeIn` | Component entrance | 1s forwards | Simple fade in |
| `dot1`, `dot2`, `dot3` | Sequential loading dots | Staggered | Cascading opacity changes |

These animations are applied to loading components and progress indicators throughout the application.

**Sources:** [tailwind.config.ts:9-36]()

## Design Tokens and CSS Variables

The design system uses CSS custom properties (variables) to maintain consistency and enable theming. These variables are defined in [src/styles/globals.css]() and referenced throughout the Tailwind configuration.

### CSS Variable Architecture

```mermaid
graph LR
    GlobalCSS["globals.css"] --> RootVars[":root variables"]
    GlobalCSS --> DarkVars[".dark variables"]
    
    RootVars --> PrimaryColors["Primary Colors"]
    RootVars --> SemanticColors["Semantic Colors"]
    RootVars --> ComponentColors["Component Colors"]
    RootVars --> ChartColors["Chart Colors"]
    
    TailwindConfig["tailwind.config.ts"] --> ColorReferences["hsl(var(--variable))"]
    ColorReferences --> ComponentStyles["Component Classes"]
    
    PrimaryColors --> Background["--background: 269 100% 95%"]
    PrimaryColors --> Foreground["--foreground: 0 0% 3.9%"]
    
    SemanticColors --> Destructive["--destructive: 0 84.2% 60.2%"]
    SemanticColors --> Primary["--primary: 0 0% 9%"]
    
    ComponentColors --> Card["--card: 0 0% 100%"]
    ComponentColors --> Popover["--popover: 0 0% 100%"]
```

The system uses HSL color space with separate hue, saturation, and lightness values to enable dynamic color manipulation.

**Sources:** [src/styles/globals.css:4-57]()

## Color System

### Light Theme Color Palette

The default light theme uses a purple-tinted background with high contrast text:

| Token | HSL Value | Usage |
|-------|-----------|--------|
| `--background` | `269 100% 95%` | Main background |
| `--foreground` | `0 0% 3.9%` | Primary text |
| `--primary` | `0 0% 9%` | Primary actions |
| `--secondary` | `0 0% 96.1%` | Secondary surfaces |
| `--destructive` | `0 84.2% 60.2%` | Error states |
| `--border` | `0 0% 89.8%` | Element borders |

### Dark Theme Support

The system provides comprehensive dark theme support with automatic color inversions:

```mermaid
graph TD
    LightTheme["Light Theme"] --> DarkTheme["Dark Theme"]
    
    LightTheme --> LightBg["background: 269 100% 95%"]
    LightTheme --> LightFg["foreground: 0 0% 3.9%"]
    
    DarkTheme --> DarkBg["background: 0 0% 3.9%"]
    DarkTheme --> DarkFg["foreground: 0 0% 98%"]
    
    ThemeToggle["theme switching"] --> ClassStrategy["darkMode: ['class']"]
    ClassStrategy --> DarkSelector[".dark CSS selector"]
```

Dark mode is controlled by applying the `.dark` class to the root element, which triggers the alternative color scheme.

**Sources:** [src/styles/globals.css:32-57](), [tailwind.config.ts:5]()

## Typography and Fonts

The design system uses the Geist font family with fallbacks to system fonts:

```css
fontFamily: {
  sans: ["var(--font-geist-sans)", ...fontFamily.sans],
}
```

The font is loaded through Next.js font optimization and referenced via CSS variables for consistent application across components.

**Sources:** [tailwind.config.ts:37-39]()

## Component Styling Architecture

### Variant-Based Component System

The UI components use `class-variance-authority` (cva) to create type-safe style variants. The Button component exemplifies this pattern:

```mermaid
graph TD
    CVA["class-variance-authority"] --> ButtonVariants["buttonVariants"]
    ButtonVariants --> BaseClasses["Base Classes"]
    ButtonVariants --> VariantObject["variants object"]
    
    VariantObject --> VariantTypes["variant types"]
    VariantObject --> SizeTypes["size types"]
    
    VariantTypes --> Default["default"]
    VariantTypes --> Destructive["destructive"]
    VariantTypes --> Outline["outline"]
    VariantTypes --> Secondary["secondary"]
    VariantTypes --> Ghost["ghost"]
    VariantTypes --> Link["link"]
    
    SizeTypes --> DefaultSize["default: h-10 px-4 py-2"]
    SizeTypes --> Small["sm: h-9 px-3"]
    SizeTypes --> Large["lg: h-11 px-8"]
    SizeTypes --> Icon["icon: h-10 w-10"]
    
    ButtonComponent["Button Component"] --> CVAProps["VariantProps<typeof buttonVariants>"]
    ButtonComponent --> CNUtil["cn() utility"]
```

This architecture ensures consistent styling while providing flexibility for different use cases.

**Sources:** [src/components/ui/button.tsx:7-34]()

### Utility Function Integration

Components use the `cn()` utility function to merge Tailwind classes with conditional styling:

```typescript
className={cn(
  "base-classes",
  conditionalClasses,
  className
)}
```

This pattern is consistent across all UI components and enables runtime class composition.

**Sources:** [src/components/ui/button.tsx:47](), [src/components/ui/input.tsx:10](), [src/components/ui/progress.tsx:14]()

## UI Component Library

### Radix UI Integration

The component library integrates Radix UI primitives for accessibility and behavior, styled with Tailwind classes:

```mermaid
graph LR
    RadixPrimitives["@radix-ui/react-*"] --> BaseComponent["Primitive Component"]
    BaseComponent --> TailwindStyling["Tailwind Classes"]
    TailwindStyling --> CustomComponent["Custom UI Component"]
    
    ProgressPrimitive["ProgressPrimitive.Root"] --> ProgressCustom["Progress Component"]
    ProgressCustom --> ProgressStyles["bg-black, bg-green-500"]
    
    SlotPrimitive["@radix-ui/react-slot"] --> ButtonCustom["Button Component"]
    ButtonCustom --> ButtonVariants["CVA Variants"]
```

This combination provides robust accessibility features with customizable visual design.

**Sources:** [src/components/ui/progress.tsx:4-24](), [src/components/ui/button.tsx:2-3]()

### Component Styling Patterns

The UI components follow consistent styling patterns:

| Component | Base Classes | Variant Support | Custom Features |
|-----------|--------------|-----------------|-----------------|
| Button | `inline-flex items-center justify-center` | Yes (variant, size) | Focus rings, disabled states |
| Input | `flex h-10 w-full rounded-md border` | No | Placeholder styling, focus states |
| Progress | `relative h-4 w-full overflow-hidden` | No | Animated indicator, custom colors |

**Sources:** [src/components/ui/button.tsx:8](), [src/components/ui/input.tsx:11](), [src/components/ui/progress.tsx:15]()

## Global Styles and Base Layer

The global stylesheet applies foundational styles through Tailwind's layer system:

### Base Layer Implementation

```css
@layer base {
  * {
    @apply border-border;
  }
  body {
    @apply bg-background text-foreground;
  }
}
```

This ensures consistent border colors and applies the design system's background and foreground colors to the body element.

### Tailwind Directive Structure

```mermaid
graph TD
    GlobalCSS["globals.css"] --> TailwindBase["@tailwind base"]
    GlobalCSS --> TailwindComponents["@tailwind components"]
    GlobalCSS --> TailwindUtilities["@tailwind utilities"]
    
    BaseLayer["@layer base"] --> CSSVariables["CSS Variables"]
    BaseLayer --> GlobalReset["Global Element Styles"]
    
    CSSVariables --> RootScope[":root scope"]
    CSSVariables --> DarkScope[".dark scope"]
    
    GlobalReset --> UniversalBorder["* { @apply border-border }"]
    GlobalReset --> BodyStyles["body { @apply bg-background text-foreground }"]
```

This structure provides a foundation for consistent styling across the entire application.

**Sources:** [src/styles/globals.css:1-66]()

## Application-Specific Styling

### Layout and Spacing

The Footer component demonstrates the application's layout patterns:

```typescript
className="mt-auto border-t-[3px] border-black py-4 lg:px-8"
```

This shows the use of:
- Flexbox utilities (`mt-auto`)
- Custom border widths (`border-t-[3px]`)
- Responsive padding (`py-4 lg:px-8`)
- Direct color usage (`border-black`)

### Brand Colors

The application uses specific brand colors for key elements:
- Purple links: `text-purple-600 hover:underline`
- Green progress indicators: `bg-green-500`
- Black borders and text: `border-black`, `text-black`

**Sources:** [src/components/footer.tsx:6-12](), [src/components/ui/progress.tsx:21]()

---

