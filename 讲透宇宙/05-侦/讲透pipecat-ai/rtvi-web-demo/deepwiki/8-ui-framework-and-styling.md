<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/rtvi-web-demo · page 8 UI Framework and Styling · fetched 2026-11-25 -->

# UI Framework and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [public/color-wash-bg.png](public/color-wash-bg.png)
- [src/components/ui/button.tsx](src/components/ui/button.tsx)
- [src/components/ui/helptip.tsx](src/components/ui/helptip.tsx)
- [src/components/ui/select.tsx](src/components/ui/select.tsx)
- [src/global.css](src/global.css)
- [src/types/stats_aggregator.d.ts](src/types/stats_aggregator.d.ts)
- [src/utils/stats_aggregator.ts](src/utils/stats_aggregator.ts)
- [tailwind.config.js](tailwind.config.js)

</details>



This document outlines the UI framework and styling approach used in the RTVI Web Demo application. It covers the core styling technology, component system, design tokens, and utility functions that form the foundation of the application's visual interface.

## Core Styling Technology

The RTVI Web Demo uses Tailwind CSS as its primary styling framework, combined with a component-based UI architecture. This approach provides a balance between design consistency and developer flexibility.

```mermaid
flowchart TD
    A["Tailwind CSS"] --> B["global.css"]
    A --> C["tailwind.config.js"]
    B --> D["Base Application Styles"]
    C --> E["Theme Customization"]
    E --> F["Colors"]
    E --> G["Typography"]
    E --> H["Component Styles"]
    D --> I["App-wide Styles"]
    I --> J["Layout"]
    I --> K["Animations"]
    B & C --> L["UI Components"]
    L --> M["Button"]
    L --> N["Select"]
    L --> O["HelpTip"]
```

Sources: [src/global.css](), [tailwind.config.js]()

### Tailwind Configuration

The application extends Tailwind's default theme with custom design tokens defined in `tailwind.config.js`. Key customizations include:

- **Colors**: A primary color palette based on gray tones with customized foreground colors
- **Typography**: Custom font families (Inter for sans-serif, Space Mono for monospace)
- **Shadows**: Custom box shadow definitions for different elevation levels
- **Animations**: Custom animation definitions like "wiggle" and "appear"

```mermaid
flowchart LR
    subgraph "tailwind.config.js"
        A["Theme Extension"]
        A --> B["colors"]
        A --> C["fontFamily"]
        A --> D["boxShadow"]
        A --> E["animation"]
        A --> F["backgroundImage"]
        
        B --> B1["primary (gray palette)"]
        B --> B2["ring"]
        
        C --> C1["sans: Inter"]
        C --> C2["mono: Space Mono"]
        
        D --> D1["short"]
        D --> D2["mid"]
        D --> D3["long"]
        D --> D4["stats"]
        
        E --> E1["wiggle"]
        E --> E2["appear"]
        
        F --> F1["colorWash"]
        F --> F2["cardBorder"]
        F --> F3["selectArrow"]
    end
```

Sources: [tailwind.config.js]()

### Global Styles

The `global.css` file establishes base styling for the application and includes:

- CSS variables for responsive sizing (font sizes, padding, layout dimensions)
- Base element styling for HTML, body, and focus states
- App layout styling for root container and main content areas
- Animation keyframes for UI transitions
- Utility classes for special styling needs

Notable CSS variables include:

```
--default-font-size: theme(fontSize.sm);
--app-padding: 12px;
--layout-aside-width: 100%;
```

These variables adapt to different screen sizes using media queries.

Sources: [src/global.css:5-18]()

## Component System

The application uses a component-based UI system built on React with composition patterns and variant support. Components are designed to be reusable, customizable, and follow consistent patterns.

### Component Architecture

```mermaid
flowchart TD
    A["React Components"] --> B["UI Base Components"]
    A --> C["Feature Components"]
    
    B --> D["Button"]
    B --> E["Select"]
    B --> F["HelpTip"]
    B --> G["Tooltip"]
    
    D & E --> H["CVA Variants"]
    
    subgraph "Component Structure"
        I["Props Interface"] --> J["Component Logic"]
        J --> K["Render Function"]
        K --> L["className Composition"]
        L --> M["HTML Elements"]
    end
    
    H --> L
```

Sources: [src/components/ui/button.tsx](), [src/components/ui/select.tsx](), [src/components/ui/helptip.tsx]()

### Component Variants

Components use Class Variance Authority (CVA) to define and manage style variants. This pattern allows components to have different visual styles while maintaining a consistent API. For example, the `Button` component has the following variants:

- **primary**: Default solid button style
- **ghost**: Subtle button with a light border
- **outline**: Button with only an outline
- **light**: Transparent button with hover effect
- **icon**: Icon-only button with no border

It also supports different sizes:
- **default**: Standard size
- **sm**: Small size
- **lg**: Large size
- **icon**: Square icon button
- **iconSm**: Small square icon button

```mermaid
flowchart TD
    A["Button Component"] --> B["Variants"]
    A --> C["Sizes"]
    
    B --> B1["primary"]
    B --> B2["ghost"]
    B --> B3["outline"]
    B --> B4["light"]
    B --> B5["icon"]
    
    C --> C1["default"]
    C --> C2["sm"]
    C --> C3["lg"]
    C --> C4["icon"]
    C --> C5["iconSm"]
    
    A --> D["Props Interface"]
    D --> D1["variant: VariantProps"]
    D --> D2["size: VariantProps"]
    D --> D3["fullWidthMobile?: boolean"]
    D --> D4["asChild?: boolean"]
    D --> D5["...HTMLButtonAttributes"]
```

Sources: [src/components/ui/button.tsx:7-33]()

### Utility Function

The `cn` utility function is imported from `@/utils/tailwind` and used throughout the component system for conditional class name composition. This function allows for merging Tailwind classes with proper precedence handling.

Example usage:
```tsx
className={cn(
  buttonVariants({ variant, size }),
  fullWidthMobile ? "w-full md:w-auto" : "",
  className
)}
```

Sources: [src/components/ui/button.tsx:51-55](), [src/components/ui/select.tsx:43-47](), [src/components/ui/helptip.tsx:19]()

## Theme and Design Tokens

Design tokens are managed through Tailwind's theming system and are accessible through utility classes. The application defines several key design token categories:

### Color System

The primary color palette is based on the gray scale with defined roles:

- **primary**: Base colors derived from gray scale
- **primary.foreground**: White for text on primary backgrounds
- **primary.hairline**: Light gray for subtle dividers
- **ring**: Gray for focus rings

### Typography System

The application uses two main font families:
- **Inter**: Primary sans-serif font for general text
- **Space Mono**: Monospace font for code and technical text

### Spacing and Layout

The layout system uses CSS variables for responsive adjustments:
- Base padding scales from 12px on mobile to 1rem on larger screens
- Sidebar width scales from 100% on mobile to fixed widths on larger screens

### Animations

Custom animations defined in both Tailwind config and CSS:
- **appear**: Fade-in animation for elements entering the view
- **wiggle**: Motion effect for error states or attention

## Usage Examples

### Button Component

The Button component can be used with different variants and sizes:

```tsx
// Primary button (default)
<Button onClick={handleClick}>Submit</Button>

// Ghost button with icon
<Button variant="ghost" size="sm">
  <Icon /> Cancel
</Button>

// Icon-only button
<Button variant="icon" aria-label="Settings">
  <SettingsIcon />
</Button>
```

### Form Elements

The Select component combines Tailwind styling with custom icons:

```tsx
<Select 
  icon={<MicrophoneIcon />} 
  value={selectedDevice} 
  onChange={handleDeviceChange}
>
  <option value="">Select a microphone</option>
  {devices.map(device => (
    <option key={device.id} value={device.id}>
      {device.label}
    </option>
  ))}
</Select>
```

## Best Practices

1. **Use the component system**: Prefer existing UI components over creating new styles
2. **Leverage Tailwind utilities**: Use Tailwind classes directly for one-off styling needs
3. **Follow the variant pattern**: When creating new components, use CVA for consistent variant implementation
4. **Responsive design**: Use the responsive utilities in Tailwind (`md:`, `lg:`, etc.) for adaptive layouts
5. **Maintain theme consistency**: Use the defined design tokens rather than arbitrary values

Sources: [src/components/ui/button.tsx](), [src/components/ui/select.tsx](), [src/global.css]()

---

