<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · extra page Component Library · fetched 2026-11-13 -->

# Component Library

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/init-artifact.sh](artifacts-builder/scripts/init-artifact.sh)
- [artifacts-builder/scripts/shadcn-components.tar.gz](artifacts-builder/scripts/shadcn-components.tar.gz)

</details>



This document describes the pre-packaged component library used by artifacts-builder to provide a complete set of UI components for Claude artifact development. The component library consists of 40+ shadcn/ui components bundled in a tarball archive and extracted during project initialization.

For information about the overall artifacts-builder workflow, see [Overview and Design Philosophy](#4.1.1). For details on how these components are installed during project setup, see [Project Initialization](#4.1.2).

## Archive Structure

### shadcn-components.tar.gz

The component library is distributed as a compressed tarball archive located at `artifacts-builder/scripts/shadcn-components.tar.gz`. This archive contains a complete directory structure of pre-configured shadcn/ui components that are extracted into the `src/` directory during project initialization.

**Purpose**: The tarball approach ensures:
- **Offline installation**: No network calls to shadcn CLI during project creation
- **Version consistency**: All developers use identical component implementations
- **Reproducibility**: Component code is locked to a specific snapshot
- **Performance**: Avoids individual component downloads from shadcn registry

The archive is extracted by [init-artifact.sh:276-277]() using the command:

```bash
tar -xzf "$COMPONENTS_TARBALL" -C src/
```

**Archive Format**: The tarball uses gzip compression (`.tar.gz`) and contains the standard shadcn/ui component structure with TypeScript React components organized in `src/components/ui/` and utility functions in `src/lib/`.

Sources: [artifacts-builder/scripts/shadcn-components.tar.gz](), [artifacts-builder/scripts/init-artifact.sh:47-53](), [artifacts-builder/scripts/init-artifact.sh:275-277]()

## Component Inventory

### Included Components

The component library includes 40+ shadcn/ui components pre-installed and ready for import. These components are based on Radix UI primitives and styled with Tailwind CSS.

#### Component Extraction and Installation Flow

```mermaid
graph TB
    TARBALL["shadcn-components.tar.gz<br/>(Binary Archive)"]
    INIT["init-artifact.sh<br/>Initialization Script"]
    EXTRACT["tar -xzf extraction<br/>Line 277"]
    SRC_DIR["src/components/ui/<br/>(Component Files)"]
    LIB_DIR["src/lib/<br/>(Utility Functions)"]
    
    TARBALL --> INIT
    INIT --> EXTRACT
    EXTRACT --> SRC_DIR
    EXTRACT --> LIB_DIR
    
    subgraph "Extracted Structure"
        SRC_DIR
        LIB_DIR
    end
```

Sources: [artifacts-builder/scripts/init-artifact.sh:275-277]()

### Complete Component List

The following table enumerates all components included in the tarball, as documented in [init-artifact.sh:306-312]():

| Component Category | Components |
|-------------------|------------|
| **Navigation** | accordion, breadcrumb, menubar, navigation-menu, tabs |
| **Input Controls** | button, checkbox, input, radio-group, select, slider, switch, textarea, toggle, toggle-group |
| **Data Display** | avatar, badge, card, table, skeleton |
| **Feedback** | alert, progress, toast, sonner |
| **Overlays** | dialog, drawer, dropdown-menu, hover-card, popover, sheet, tooltip, context-menu |
| **Layout** | aspect-ratio, collapsible, resizable, scroll-area, separator |
| **Advanced** | calendar, carousel, command, form |

**Total Components**: 40+ discrete UI components

Sources: [artifacts-builder/SKILL.md:36](), [artifacts-builder/scripts/init-artifact.sh:306-312]()

## Dependency Architecture

### Radix UI Foundation

The component library is built on Radix UI primitives, which provide unstyled, accessible component behaviors. The [init-artifact.sh:272]() script installs all required Radix UI packages:

```bash
pnpm install @radix-ui/react-accordion @radix-ui/react-aspect-ratio \
  @radix-ui/react-avatar @radix-ui/react-checkbox @radix-ui/react-collapsible \
  @radix-ui/react-context-menu @radix-ui/react-dialog @radix-ui/react-dropdown-menu \
  @radix-ui/react-hover-card @radix-ui/react-label @radix-ui/react-menubar \
  @radix-ui/react-navigation-menu @radix-ui/react-popover @radix-ui/react-progress \
  @radix-ui/react-radio-group @radix-ui/react-scroll-area @radix-ui/react-select \
  @radix-ui/react-separator @radix-ui/react-slider @radix-ui/react-slot \
  @radix-ui/react-switch @radix-ui/react-tabs @radix-ui/react-toast \
  @radix-ui/react-toggle @radix-ui/react-toggle-group @radix-ui/react-tooltip
```

### Additional Dependencies

Specialized components require additional packages, installed at [init-artifact.sh:273]():

| Dependency | Purpose | Used By |
|-----------|---------|---------|
| `sonner` | Toast notifications | Toast component |
| `cmdk` | Command palette | Command component |
| `vaul` | Bottom drawer | Drawer component |
| `embla-carousel-react` | Carousel functionality | Carousel component |
| `react-day-picker` | Date selection | Calendar component |
| `react-resizable-panels` | Resizable panels | Resizable component |
| `date-fns` | Date formatting | Calendar component |
| `react-hook-form` | Form state management | Form component |
| `@hookform/resolvers` | Form validation | Form component |
| `zod` | Schema validation | Form component |

Sources: [artifacts-builder/scripts/init-artifact.sh:272-273]()

### Dependency Installation Diagram

```mermaid
graph TB
    subgraph "Base Dependencies"
        REACT["React 18 + TypeScript"]
        TAILWIND["Tailwind CSS 3.4.1"]
        CVA["class-variance-authority"]
        CLSX["clsx"]
        TM["tailwind-merge"]
        LR["lucide-react"]
        NT["next-themes"]
    end
    
    subgraph "Radix UI Primitives (26 packages)"
        RADIX_ACCORDION["@radix-ui/react-accordion"]
        RADIX_DIALOG["@radix-ui/react-dialog"]
        RADIX_SELECT["@radix-ui/react-select"]
        RADIX_TOOLTIP["@radix-ui/react-tooltip"]
        RADIX_OTHERS["... 22 more Radix packages"]
    end
    
    subgraph "Specialized Libraries"
        SONNER["sonner (Toasts)"]
        CMDK["cmdk (Command)"]
        VAUL["vaul (Drawer)"]
        EMBLA["embla-carousel-react"]
        RDP["react-day-picker"]
        RRP["react-resizable-panels"]
        RHF["react-hook-form + zod"]
    end
    
    subgraph "shadcn Components (40+)"
        COMPONENTS["src/components/ui/*"]
    end
    
    REACT --> COMPONENTS
    TAILWIND --> COMPONENTS
    CVA --> COMPONENTS
    CLSX --> COMPONENTS
    TM --> COMPONENTS
    LR --> COMPONENTS
    NT --> COMPONENTS
    
    RADIX_ACCORDION --> COMPONENTS
    RADIX_DIALOG --> COMPONENTS
    RADIX_SELECT --> COMPONENTS
    RADIX_TOOLTIP --> COMPONENTS
    RADIX_OTHERS --> COMPONENTS
    
    SONNER --> COMPONENTS
    CMDK --> COMPONENTS
    VAUL --> COMPONENTS
    EMBLA --> COMPONENTS
    RDP --> COMPONENTS
    RRP --> COMPONENTS
    RHF --> COMPONENTS
```

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79](), [artifacts-builder/scripts/init-artifact.sh:272-273]()

## Configuration Files

### components.json

The [init-artifact.sh:280-302]() script creates a `components.json` configuration file that defines the shadcn/ui setup for the project:

```json
{
  "$schema": "https://ui.shadcn.com/schema.json",
  "style": "default",
  "rsc": false,
  "tsx": true,
  "tailwind": {
    "config": "tailwind.config.js",
    "css": "src/index.css",
    "baseColor": "slate",
    "cssVariables": true,
    "prefix": ""
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui",
    "lib": "@/lib",
    "hooks": "@/hooks"
  }
}
```

**Configuration Fields**:

| Field | Value | Purpose |
|-------|-------|---------|
| `style` | `"default"` | Uses default shadcn/ui design system |
| `rsc` | `false` | No React Server Components (client-side artifacts) |
| `tsx` | `true` | TypeScript components enabled |
| `baseColor` | `"slate"` | Default color scheme |
| `cssVariables` | `true` | Uses CSS variables for theming |
| `aliases` | Path mappings | Enables `@/` import syntax |

**Path Aliases**: The `aliases` field enables clean imports throughout the project:
- `@/components/ui/button` → `src/components/ui/button.tsx`
- `@/lib/utils` → `src/lib/utils.ts`

Sources: [artifacts-builder/scripts/init-artifact.sh:280-302]()

### Tailwind Theme Configuration

The component library relies on Tailwind CSS custom properties defined in [init-artifact.sh:162-224](). The `src/index.css` file includes CSS variables for theming:

**Light Mode Variables** (lines 170-191):
- Background colors: `--background`, `--foreground`, `--card`, `--popover`
- Interactive colors: `--primary`, `--secondary`, `--accent`, `--muted`
- Semantic colors: `--destructive`, `--border`, `--input`, `--ring`
- Border radius: `--radius: 0.5rem`

**Dark Mode Variables** (lines 193-213):
- Complete dark mode color palette
- Automatically applied when `.dark` class is present

The `tailwind.config.js` at [init-artifact.sh:92-160]() maps these CSS variables to Tailwind utilities, enabling usage like:

```tsx
<div className="bg-background text-foreground border-border">
  <Button className="bg-primary text-primary-foreground">
    Click me
  </Button>
</div>
```

Sources: [artifacts-builder/scripts/init-artifact.sh:92-160](), [artifacts-builder/scripts/init-artifact.sh:162-224]()

## Component Usage

### Import Patterns

Once extracted, components are imported using the `@/` path alias:

```tsx
import { Button } from '@/components/ui/button'
import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
import { Dialog, DialogContent, DialogTrigger } from '@/components/ui/dialog'
```

The path alias configuration is set up in both `tsconfig.json` and `vite.config.ts` during initialization at [init-artifact.sh:227-268]().

### Component Composition

```mermaid
graph LR
    subgraph "Developer Code"
        APP["App.tsx<br/>(User Application)"]
    end
    
    subgraph "Component Library"
        BUTTON["Button<br/>@/components/ui/button"]
        CARD["Card<br/>@/components/ui/card"]
        DIALOG["Dialog<br/>@/components/ui/dialog"]
        UTILS["cn()<br/>@/lib/utils"]
    end
    
    subgraph "Radix Primitives"
        RADIX_BTN["@radix-ui/react-slot"]
        RADIX_CARD["HTML div + Tailwind"]
        RADIX_DLG["@radix-ui/react-dialog"]
    end
    
    subgraph "Styling"
        CVA["class-variance-authority<br/>(Variant System)"]
        TM["tailwind-merge<br/>(Class Merging)"]
    end
    
    APP -->|"import { Button }"| BUTTON
    APP -->|"import { Card }"| CARD
    APP -->|"import { Dialog }"| DIALOG
    
    BUTTON --> RADIX_BTN
    BUTTON --> CVA
    BUTTON --> UTILS
    
    CARD --> RADIX_CARD
    CARD --> UTILS
    
    DIALOG --> RADIX_DLG
    DIALOG --> UTILS
    
    UTILS --> TM
```

Sources: [artifacts-builder/SKILL.md:318-322](), [artifacts-builder/scripts/init-artifact.sh:227-268]()

## Component Lifecycle in Artifacts

### Extraction to Bundle Flow

```mermaid
flowchart TD
    START["Project Initialization"]
    
    EXTRACT["Extract shadcn-components.tar.gz<br/>init-artifact.sh:277"]
    INSTALL["Install Dependencies<br/>pnpm install (lines 272-273)"]
    SETUP["Configure Path Aliases<br/>tsconfig.json, vite.config.ts"]
    
    DEV["Development Phase<br/>Import and use components"]
    
    BUILD["Bundle Phase<br/>bundle-artifact.sh"]
    PARCEL["Parcel Build<br/>Compile React + CSS"]
    INLINE["html-inline<br/>Embed all assets"]
    BUNDLE["bundle.html<br/>(Single-file artifact)"]
    
    START --> EXTRACT
    EXTRACT --> INSTALL
    INSTALL --> SETUP
    SETUP --> DEV
    
    DEV --> BUILD
    BUILD --> PARCEL
    PARCEL --> INLINE
    INLINE --> BUNDLE
    
    style EXTRACT fill:#e1f5ff
    style BUNDLE fill:#90EE90
```

**Key Points**:
1. **Extraction**: Components are unpacked from tarball into `src/components/ui/`
2. **Development**: Developers import and compose components using `@/` aliases
3. **Bundling**: All component code is compiled and inlined into `bundle.html`
4. **Portability**: The final artifact is self-contained with no external dependencies

For details on the bundling process, see [Bundling Process](#4.1.3).

Sources: [artifacts-builder/scripts/init-artifact.sh:275-277](), [artifacts-builder/SKILL.md:47-61]()

## Technical Implementation

### File System Layout

After extraction, the component library creates the following directory structure:

```
<project-name>/
├── src/
│   ├── components/
│   │   └── ui/
│   │       ├── accordion.tsx
│   │       ├── alert.tsx
│   │       ├── avatar.tsx
│   │       ├── button.tsx
│   │       ├── card.tsx
│   │       ├── dialog.tsx
│   │       └── ... (40+ components)
│   ├── lib/
│   │   └── utils.ts
│   └── index.css
└── components.json
```

**Key Directories**:
- `src/components/ui/`: All shadcn/ui component implementations
- `src/lib/`: Utility functions (primarily `cn()` for class merging)
- `components.json`: Configuration metadata for shadcn tooling

### Utility Functions

The component library includes utility functions in `src/lib/utils.ts`. The primary utility is `cn()`, which combines `clsx` and `tailwind-merge`:

```typescript
import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

**Purpose**: The `cn()` function merges Tailwind CSS class names intelligently, resolving conflicts (e.g., `px-2 px-4` becomes `px-4`).

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79]()

### Component Variant System

Components use `class-variance-authority` for type-safe variant management. Example pattern from Button component:

```typescript
import { cva, type VariantProps } from "class-variance-authority"

const buttonVariants = cva(
  "inline-flex items-center justify-center ...",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        destructive: "bg-destructive text-destructive-foreground",
        outline: "border border-input",
        // ... more variants
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 px-3",
        lg: "h-11 px-8",
        // ... more sizes
      }
    }
  }
)
```

This pattern is consistent across all components in the library, providing type-safe props with IntelliSense support.

Sources: [artifacts-builder/scripts/init-artifact.sh:78-79]()

## Integration with Build Pipeline

### Node.js Compatibility

The component library is installed with Node.js version awareness. The [init-artifact.sh:6-24]() script detects the Node version and adjusts Vite compatibility:

| Node Version | Vite Version | Rationale |
|-------------|-------------|-----------|
| Node 18.x | Vite 5.4.11 | Pinned for compatibility |
| Node 20+ | Vite latest | Full ES2022 support |

This ensures the component library works correctly across different development environments.

### Path Resolution

The component library uses TypeScript path aliases configured in three locations:

1. **tsconfig.json** [init-artifact.sh:227-235]():
   ```json
   {
     "compilerOptions": {
       "baseUrl": ".",
       "paths": { "@/*": ["./src/*"] }
     }
   }
   ```

2. **tsconfig.app.json** [init-artifact.sh:237-251]()

3. **vite.config.ts** [init-artifact.sh:254-268]():
   ```typescript
   import path from "path"
   export default defineConfig({
     resolve: {
       alias: {
         "@": path.resolve(__dirname, "./src"),
       },
     },
   })
   ```

During bundling, Parcel uses `parcel-resolver-tspaths` to resolve these aliases when creating the final `bundle.html`.

Sources: [artifacts-builder/scripts/init-artifact.sh:227-268](), [artifacts-builder/SKILL.md:56-60]()

## Design Considerations

### Tarball Approach vs. CLI Installation

The tarball-based distribution differs from the standard shadcn/ui workflow (using `npx shadcn-ui@latest add`):

**Advantages**:
- **Speed**: Single extraction vs. multiple network requests
- **Reliability**: No dependency on shadcn API availability
- **Reproducibility**: Guaranteed consistent component versions
- **Offline**: Works without internet connection

**Trade-offs**:
- **Updates**: Components are frozen at tarball creation time
- **Customization**: No per-project component selection
- **Size**: All 40+ components included regardless of usage

This design prioritizes reliability and reproducibility over flexibility, aligning with artifacts-builder's goal of creating consistent, portable Claude artifacts.

### Theming System

The component library uses CSS custom properties for theming [init-artifact.sh:162-224](), enabling:

1. **Runtime theme switching**: JavaScript can modify CSS variables
2. **Dark mode support**: `.dark` class toggles entire color scheme
3. **Customization**: Users can override variables in `index.css`
4. **No rebuild required**: Theme changes don't require recompilation

This approach is compatible with the bundling process, as CSS variables are preserved in the final `bundle.html`.

Sources: [artifacts-builder/scripts/init-artifact.sh:162-224](), [artifacts-builder/scripts/init-artifact.sh:92-160]()

---

