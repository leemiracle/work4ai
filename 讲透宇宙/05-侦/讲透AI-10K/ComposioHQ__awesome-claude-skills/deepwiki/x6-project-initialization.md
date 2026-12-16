<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/awesome-claude-skills · extra page Project Initialization · fetched 2026-11-19 -->

# Project Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [artifacts-builder/SKILL.md](artifacts-builder/SKILL.md)
- [artifacts-builder/scripts/init-artifact.sh](artifacts-builder/scripts/init-artifact.sh)

</details>



This document details the `init-artifact.sh` script that scaffolds new React + TypeScript projects for creating claude.ai HTML artifacts. The script automates environment setup, dependency installation, configuration file generation, and component library extraction to provide a complete development environment with modern frontend tooling.

For information about the bundling process that produces single-file artifacts, see [Bundling Process](#4.1.3). For details about the pre-packaged component library, see [Component Library](#4.1.4).

---

## Overview

The initialization script [`artifacts-builder/scripts/init-artifact.sh`](artifacts-builder/scripts/init-artifact.sh:1-323)() creates a fully-configured Vite-based React project with the following capabilities:

- React 18 with TypeScript
- Tailwind CSS 3.4.1 with shadcn/ui theming system
- 40+ pre-installed shadcn/ui components
- Path alias resolution (`@/` → `./src/`)
- Node.js version compatibility handling (18+)
- Parcel bundler configuration

The script is invoked with a single argument specifying the project name:

```bash
bash scripts/init-artifact.sh <project-name>
```

**Sources:** [artifacts-builder/SKILL.md:24-40](), [artifacts-builder/scripts/init-artifact.sh:1-56]()

---

## Initialization Workflow

The following diagram illustrates the sequential execution stages of the initialization process:

```mermaid
flowchart TD
    START["init-artifact.sh invoked"] --> NODE_DETECT["Node version detection"]
    NODE_DETECT --> NODE_CHECK{"Node >= 18?"}
    NODE_CHECK -->|No| ERROR_EXIT["Exit with error"]
    NODE_CHECK -->|Yes| VITE_SELECT["Select Vite version<br/>Node 18: 5.4.11<br/>Node 20+: latest"]
    
    VITE_SELECT --> OS_DETECT["OS detection for sed syntax"]
    OS_DETECT --> PNPM_CHECK{"pnpm installed?"}
    PNPM_CHECK -->|No| PNPM_INSTALL["npm install -g pnpm"]
    PNPM_CHECK -->|Yes| ARG_CHECK{"Project name<br/>provided?"}
    PNPM_INSTALL --> ARG_CHECK
    
    ARG_CHECK -->|No| USAGE_EXIT["Exit with usage message"]
    ARG_CHECK -->|Yes| TARBALL_CHECK{"shadcn-components.tar.gz<br/>exists?"}
    TARBALL_CHECK -->|No| TARBALL_EXIT["Exit with error"]
    
    TARBALL_CHECK -->|Yes| VITE_CREATE["pnpm create vite<br/>--template react-ts"]
    VITE_CREATE --> CLEANUP["Remove Vite icon<br/>Update page title"]
    CLEANUP --> BASE_DEPS["pnpm install base deps"]
    
    BASE_DEPS --> VITE_PIN{"Node < 20?"}
    VITE_PIN -->|Yes| PIN_VITE["pnpm add -D vite@5.4.11"]
    VITE_PIN -->|No| TAILWIND_INSTALL
    PIN_VITE --> TAILWIND_INSTALL["Install Tailwind CSS<br/>+ plugins"]
    
    TAILWIND_INSTALL --> POSTCSS_GEN["Generate postcss.config.js"]
    POSTCSS_GEN --> TAILWIND_GEN["Generate tailwind.config.js<br/>with shadcn theme"]
    TAILWIND_GEN --> CSS_GEN["Generate src/index.css<br/>with CSS variables"]
    
    CSS_GEN --> TSCONFIG_ALIAS["Update tsconfig.json<br/>+ tsconfig.app.json<br/>with path aliases"]
    TSCONFIG_ALIAS --> VITE_CONFIG["Generate vite.config.ts<br/>with path resolver"]
    
    VITE_CONFIG --> SHADCN_DEPS["Install Radix UI deps<br/>+ form/validation libs"]
    SHADCN_DEPS --> EXTRACT_COMPONENTS["Extract 40+ components<br/>from tarball to src/"]
    
    EXTRACT_COMPONENTS --> COMPONENTS_JSON["Generate components.json"]
    COMPONENTS_JSON --> SUCCESS["Output success message"]
```

**Execution Stages:**

| Stage | Purpose | Key Operations |
|-------|---------|----------------|
| Environment Validation | Verify prerequisites | Node version check, pnpm availability, tarball presence |
| Project Scaffolding | Create base structure | `pnpm create vite`, template cleanup |
| Dependency Installation | Install packages | Base deps, Tailwind, Radix UI libraries |
| Configuration Generation | Create config files | PostCSS, Tailwind, TypeScript, Vite configs |
| Component Extraction | Unpack UI library | Extract tarball to `src/components/` and `src/lib/` |

**Sources:** [artifacts-builder/scripts/init-artifact.sh:1-323]()

---

## Node.js Version Compatibility

The script implements version-aware Vite installation to ensure compatibility across Node.js environments. This addresses breaking changes in Vite 6.x that require Node.js 20+.

### Version Detection Logic

```mermaid
flowchart LR
    NODE_V["node -v"] --> PARSE["Parse major version<br/>cut -d'v' -f2 | cut -d'.' -f1"]
    PARSE --> COMPARE{"version >= 18?"}
    COMPARE -->|No| FAIL["Exit: Node 18+ required"]
    COMPARE -->|Yes| SELECT{"version >= 20?"}
    SELECT -->|Yes| LATEST["VITE_VERSION=latest"]
    SELECT -->|No| PINNED["VITE_VERSION=5.4.11"]
    
    LATEST --> INSTALL["pnpm add -D vite@latest"]
    PINNED --> INSTALL_PIN["pnpm add -D vite@5.4.11"]
```

**Implementation Details:**

The version detection occurs at [init-artifact.sh:6-24]():

1. **Major version extraction:** `node -v | cut -d'v' -f2 | cut -d'.' -f1` parses `v18.17.0` → `18`
2. **Minimum requirement check:** Exit if Node < 18 (line 11-15)
3. **Vite version selection:** 
   - Node 20+: Use `latest` (Vite 6.x)
   - Node 18-19: Pin to `5.4.11` (last Node 18-compatible release)
4. **Deferred pinning:** Vite version is pinned after base installation (line 72-75) to ensure `create-vite` works correctly

**Rationale:** Vite 6.0+ requires Node 20+ due to native ESM and module resolution changes. Node 18 users need Vite 5.4.11 for project compatibility.

**Sources:** [artifacts-builder/scripts/init-artifact.sh:6-24](), [artifacts-builder/scripts/init-artifact.sh:71-75](), [artifacts-builder/SKILL.md:39]()

---

## Project Scaffolding

The script generates a Vite React TypeScript project and performs template cleanup to remove default branding.

### Vite Project Creation

The base project is created using the official Vite template at [init-artifact.sh:59]():

```bash
pnpm create vite "$PROJECT_NAME" --template react-ts
```

This generates the following structure:

```
<project-name>/
├── index.html              # Entry HTML file
├── package.json            # Package manifest
├── tsconfig.json           # TypeScript base config
├── tsconfig.app.json       # TypeScript app config
├── vite.config.ts          # Vite configuration
└── src/
    ├── App.tsx             # Root component
    ├── App.css             # Component styles
    ├── main.tsx            # React entry point
    └── index.css           # Global styles
```

### Template Cleanup

The script removes Vite-specific branding at [init-artifact.sh:64-66]():

1. **Remove Vite favicon:** Deletes `<link rel="icon">` tag referencing `vite.svg`
2. **Update page title:** Replaces default title with `$PROJECT_NAME`

OS-specific `sed` syntax is handled via the `$SED_INPLACE` variable (set at line 27-30).

**Sources:** [artifacts-builder/scripts/init-artifact.sh:56-66]()

---

## Dependency Installation

The initialization installs three categories of dependencies: base packages, Tailwind ecosystem, and shadcn/ui requirements.

```mermaid
graph TB
    subgraph BASE["Base Dependencies"]
        VITE_PKG["vite@latest or 5.4.11"]
        REACT["react + react-dom"]
        TS["typescript + @types/react"]
    end
    
    subgraph TAILWIND["Tailwind Ecosystem"]
        TW["tailwindcss@3.4.1"]
        POST["postcss + autoprefixer"]
        TW_ANIM["tailwindcss-animate"]
        CVA["class-variance-authority"]
        CLSX["clsx + tailwind-merge"]
        LUCIDE["lucide-react"]
        THEMES["next-themes"]
    end
    
    subgraph SHADCN["shadcn/ui Dependencies"]
        RADIX["26x @radix-ui/react-* packages"]
        SONNER["sonner (toast notifications)"]
        CMDK["cmdk (command menu)"]
        VAUL["vaul (drawer)"]
        CAROUSEL["embla-carousel-react"]
        PICKER["react-day-picker + date-fns"]
        FORM["react-hook-form + @hookform/resolvers + zod"]
        PANELS["react-resizable-panels"]
    end
    
    BASE --> TAILWIND
    TAILWIND --> SHADCN
```

### Installation Sequence

| Step | Command | Purpose | Line Reference |
|------|---------|---------|----------------|
| 1 | `pnpm install` | Install Vite base dependencies | [69]() |
| 2 | `pnpm add -D vite@5.4.11` | Pin Vite for Node 18 (conditional) | [74]() |
| 3 | `pnpm install -D tailwindcss@3.4.1 ...` | Install Tailwind + plugins | [78]() |
| 4 | `pnpm install class-variance-authority ...` | Install utility libraries | [79]() |
| 5 | `pnpm install @radix-ui/react-* ...` | Install 26 Radix UI primitives | [272]() |
| 6 | `pnpm install sonner cmdk vaul ...` | Install additional UI libraries | [273]() |

**Key Dependencies:**

- **tailwindcss@3.4.1:** Pinned version for consistency with shadcn/ui theme system
- **@types/node:** Required for path resolution in TypeScript configs
- **tailwindcss-animate:** Provides animation utilities for shadcn components
- **class-variance-authority (CVA):** Enables variant-based styling in components
- **clsx + tailwind-merge:** Utilities for conditional className composition
- **Radix UI primitives:** Unstyled, accessible component foundations (accordion, dialog, popover, etc.)
- **zod + @hookform/resolvers:** Form validation and schema resolution

**Sources:** [artifacts-builder/scripts/init-artifact.sh:68-79](), [artifacts-builder/scripts/init-artifact.sh:270-273]()

---

## Configuration File Generation

The script generates five configuration files that define the build system, styling, and module resolution behavior.

### PostCSS Configuration

Generated at [init-artifact.sh:82-89]() as `postcss.config.js`:

```javascript
export default {
  plugins: {
    tailwindcss: {},
    autoprefixer: {},
  },
}
```

**Purpose:** Configures PostCSS to process Tailwind directives and add vendor prefixes.

### Tailwind Configuration

Generated at [init-artifact.sh:92-160]() as `tailwind.config.js`. Key features:

```mermaid
graph LR
    TW_CONFIG["tailwind.config.js"] --> DARK["darkMode: class"]
    TW_CONFIG --> CONTENT["content: index.html + src/**/*"]
    TW_CONFIG --> THEME["theme.extend"]
    
    THEME --> COLORS["CSS variable colors<br/>border, input, ring, etc."]
    THEME --> RADIUS["borderRadius from --radius"]
    THEME --> KEYFRAMES["accordion animations"]
    
    TW_CONFIG --> PLUGINS["plugins: tailwindcss-animate"]
```

**Configuration Structure:**

| Section | Purpose | Notable Values |
|---------|---------|----------------|
| `darkMode` | Dark mode strategy | `"class"` (manual toggle) |
| `content` | File scanning paths | `./index.html`, `./src/**/*.{js,ts,jsx,tsx}` |
| `theme.extend.colors` | Design token colors | 13 semantic colors (border, input, primary, secondary, etc.) |
| `theme.extend.borderRadius` | Radius tokens | `lg`, `md`, `sm` computed from `--radius` |
| `theme.extend.animation` | Component animations | `accordion-down`, `accordion-up` |
| `plugins` | Tailwind plugins | `tailwindcss-animate` |

**Color System:** All colors use HSL CSS variables (e.g., `hsl(var(--primary))`) for runtime theming support.

### CSS Variables and Tailwind Directives

Generated at [init-artifact.sh:163-224]() as `src/index.css`. The file contains:

1. **Tailwind directives** (lines 1-3): `@tailwind base/components/utilities`
2. **Light theme variables** (`:root` block): 19 HSL color definitions + `--radius: 0.5rem`
3. **Dark theme variables** (`.dark` block): Override colors for dark mode
4. **Base layer utilities**: Apply border color to all elements, set body background/text

**Example Variables:**

```css
:root {
  --background: 0 0% 100%;        /* hsl(0, 0%, 100%) - white */
  --foreground: 0 0% 3.9%;        /* hsl(0, 0%, 3.9%) - near-black */
  --primary: 0 0% 9%;             /* hsl(0, 0%, 9%) - dark gray */
  --primary-foreground: 0 0% 98%; /* hsl(0, 0%, 98%) - near-white */
  --radius: 0.5rem;               /* 8px border radius */
}
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:82-224]()

---

## Path Alias Configuration

The script configures TypeScript path aliases (`@/` → `./src/`) across three configuration files to enable clean imports.

### Alias Resolution System

```mermaid
flowchart TD
    IMPORT["import { Button } from '@/components/ui/button'"] --> TS_RESOLVE["TypeScript Compiler"]
    TS_RESOLVE --> TSCONFIG["tsconfig.json<br/>baseUrl: .<br/>paths: @/* → ./src/*"]
    TS_RESOLVE --> TSCONFIG_APP["tsconfig.app.json<br/>(inherits from tsconfig.json)"]
    
    IMPORT --> VITE_RESOLVE["Vite Dev Server"]
    VITE_RESOLVE --> VITE_CONFIG["vite.config.ts<br/>resolve.alias: @ → ./src"]
    
    TSCONFIG --> TYPE_CHECK["Type checking passes"]
    VITE_CONFIG --> DEV_SERVER["Module resolution succeeds"]
    
    TYPE_CHECK --> SUCCESS["Clean imports work"]
    DEV_SERVER --> SUCCESS
```

### Configuration Updates

**1. tsconfig.json** - Updated at [init-artifact.sh:228-235]() using Node.js inline script:

```json
{
  "compilerOptions": {
    "baseUrl": ".",
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**2. tsconfig.app.json** - Updated at [init-artifact.sh:239-251]() with comment-stripping logic:

- Reads file with comments (e.g., `// This is the base config`)
- Filters out `//` comment lines
- Removes `/* */` block comments using regex
- Parses JSON and adds same `baseUrl`/`paths` configuration
- Writes back to file

**3. vite.config.ts** - Regenerated at [init-artifact.sh:255-268]():

```typescript
import path from "path";
import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
});
```

### Import Examples

After configuration, the following import patterns are valid:

```typescript
import { Button } from "@/components/ui/button"           // ✅ Works
import { Card, CardHeader } from "@/components/ui/card"   // ✅ Works
import { cn } from "@/lib/utils"                          // ✅ Works

// Equivalent to:
import { Button } from "./src/components/ui/button"       // ❌ Verbose
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:226-268](), [artifacts-builder/SKILL.md:35]()

---

## Component Library Extraction

The final initialization step extracts pre-packaged shadcn/ui components from a tarball archive. This approach ensures offline repeatability and consistent component versions.

### Extraction Process

```mermaid
flowchart LR
    TARBALL["shadcn-components.tar.gz"] --> VALIDATE{"Tarball exists?"}
    VALIDATE -->|No| EXIT["Exit with error"]
    VALIDATE -->|Yes| EXTRACT["tar -xzf $COMPONENTS_TARBALL -C src/"]
    
    EXTRACT --> COMPONENTS["src/components/ui/<br/>40+ component files"]
    EXTRACT --> LIB["src/lib/utils.ts"]
    
    COMPONENTS --> ACCORDION["accordion.tsx"]
    COMPONENTS --> BUTTON["button.tsx"]
    COMPONENTS --> DIALOG["dialog.tsx"]
    COMPONENTS --> MORE["...37 more components"]
    
    LIB --> CN["cn() function<br/>clsx + tailwind-merge"]
```

### Component Structure

The tarball extracts to the following directory layout:

```
src/
├── components/
│   └── ui/
│       ├── accordion.tsx
│       ├── alert-dialog.tsx
│       ├── alert.tsx
│       ├── aspect-ratio.tsx
│       ├── avatar.tsx
│       ├── badge.tsx
│       ├── breadcrumb.tsx
│       ├── button.tsx
│       ├── calendar.tsx
│       ├── card.tsx
│       ├── carousel.tsx
│       ├── checkbox.tsx
│       ├── collapsible.tsx
│       ├── command.tsx
│       ├── context-menu.tsx
│       ├── dialog.tsx
│       ├── drawer.tsx
│       ├── dropdown-menu.tsx
│       ├── form.tsx
│       ├── hover-card.tsx
│       ├── input-otp.tsx
│       ├── input.tsx
│       ├── label.tsx
│       ├── menubar.tsx
│       ├── navigation-menu.tsx
│       ├── pagination.tsx
│       ├── popover.tsx
│       ├── progress.tsx
│       ├── radio-group.tsx
│       ├── resizable.tsx
│       ├── scroll-area.tsx
│       ├── select.tsx
│       ├── separator.tsx
│       ├── sheet.tsx
│       ├── skeleton.tsx
│       ├── slider.tsx
│       ├── sonner.tsx
│       ├── switch.tsx
│       ├── table.tsx
│       ├── tabs.tsx
│       ├── textarea.tsx
│       ├── toast.tsx
│       ├── toaster.tsx
│       ├── toggle-group.tsx
│       ├── toggle.tsx
│       └── tooltip.tsx
└── lib/
    └── utils.ts
```

### Component Usage

After extraction, components are imported using path aliases:

```typescript
import { Button } from "@/components/ui/button"
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card"
import { Dialog, DialogContent, DialogTrigger } from "@/components/ui/dialog"
```

Each component is a self-contained module that:
- Uses Radix UI primitives for accessibility
- Applies Tailwind CSS classes for styling
- Supports CSS variable-based theming
- Exports TypeScript types for props

**Components.json Reference:** The script generates `components.json` at [init-artifact.sh:281-302]() for reference, documenting the configuration used to generate components:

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
    "cssVariables": true
  },
  "aliases": {
    "components": "@/components",
    "utils": "@/lib/utils",
    "ui": "@/components/ui"
  }
}
```

**Sources:** [artifacts-builder/scripts/init-artifact.sh:46-54](), [artifacts-builder/scripts/init-artifact.sh:275-302](), [artifacts-builder/SKILL.md:36](), [artifacts-builder/SKILL.md:306-313]()

---

## Validation and Error Handling

The script implements defensive validation at multiple stages:

| Check | Location | Failure Behavior |
|-------|----------|------------------|
| Node version >= 18 | [Line 11-15]() | Exit with error message showing current version |
| pnpm availability | [Line 34-37]() | Auto-install via `npm install -g pnpm` |
| Project name argument | [Line 40-43]() | Exit with usage instructions |
| Components tarball exists | [Line 50-54]() | Exit with error showing expected path |
| Script execution errors | [Line 4]() | `set -e` causes immediate exit on any command failure |

**Sources:** [artifacts-builder/scripts/init-artifact.sh:4](), [artifacts-builder/scripts/init-artifact.sh:11-54]()

---

## Output and Verification

Upon successful completion, the script outputs a summary at [init-artifact.sh:304-322]():

```
✅ Setup complete! You can now use Tailwind CSS and shadcn/ui in your project.

📦 Included components (40+ total):
  - accordion, alert, aspect-ratio, avatar, badge, breadcrumb
  - button, calendar, card, carousel, checkbox, collapsible
  - command, context-menu, dialog, drawer, dropdown-menu
  - form, hover-card, input, label, menubar, navigation-menu
  - popover, progress, radio-group, resizable, scroll-area
  - select, separator, sheet, skeleton, slider, sonner
  - switch, table, tabs, textarea, toast, toggle, toggle-group, tooltip

To start developing:
  cd <project-name>
  pnpm dev

📚 Import components like:
  import { Button } from '@/components/ui/button'
  import { Card, CardHeader, CardTitle, CardContent } from '@/components/ui/card'
  import { Dialog, DialogContent, DialogTrigger } from '@/components/ui/dialog'
```

**Verification Steps:**

1. **Check project structure:** Verify `src/components/ui/` contains 40+ `.tsx` files
2. **Verify dependencies:** Run `pnpm list` to confirm all packages installed
3. **Test dev server:** Run `pnpm dev` to start Vite development server
4. **Test imports:** Create a test component importing `@/components/ui/button` to verify path resolution

**Sources:** [artifacts-builder/scripts/init-artifact.sh:304-322]()

---

