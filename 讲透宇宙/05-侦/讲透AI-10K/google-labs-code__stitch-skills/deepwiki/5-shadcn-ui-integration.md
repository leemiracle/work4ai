<!-- source: DeepWiki mcp.deepwiki.com · repo google-labs-code/stitch-skills · page 5 shadcn-ui Integration · fetched 2026-11-19 -->

# shadcn-ui Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [skills/shadcn-ui/README.md](skills/shadcn-ui/README.md)
- [skills/shadcn-ui/SKILL.md](skills/shadcn-ui/SKILL.md)

</details>



## Purpose and Scope

This document describes the `shadcn-ui` skill, which provides expert guidance for integrating shadcn/ui components into React applications. The skill serves as an AI agent's knowledge base for discovering, installing, customizing, and optimizing shadcn/ui components following best practices.

This page covers the skill's architecture, workflow, and integration mechanisms. For detailed setup instructions, see [Getting Started with shadcn-ui](#5.1). For component reference and examples, see [Component Catalog](#5.2) and [Component Examples and Patterns](#5.3). For theming and customization, see [Customization Guide](#5.4). For migrating from other UI libraries, see [Migration Guide](#5.5).

**Sources:** [skills/shadcn-ui/README.md:1-12](), [skills/shadcn-ui/SKILL.md:1-15]()

## What is shadcn/ui?

shadcn/ui is **not a traditional component library**. Unlike packages installed via npm, shadcn/ui copies component source code directly into your project's codebase. This architectural decision provides:

| Characteristic | Description |
|---------------|-------------|
| **Full Ownership** | Components live in your repository, not in `node_modules` |
| **Complete Customization** | Modify styling, behavior, and structure without library constraints |
| **No Version Lock-in** | Update components selectively at your own pace |
| **Zero Runtime Overhead** | No library bundle shipped to production |
| **Primitive Choice** | Select between Radix UI or Base UI as the foundation |

The components are built on three core technologies:
- **Radix UI or Base UI**: Unstyled, accessible component primitives
- **Tailwind CSS**: Utility-first styling framework  
- **TypeScript**: Full type safety and IntelliSense support

**Sources:** [skills/shadcn-ui/README.md:27-38](), [skills/shadcn-ui/SKILL.md:16-24]()

## Skill Architecture

### File Structure

The skill follows the Agent Skills open standard (see [Understanding Agent Skills](#2.1)) with a standardized directory layout:

```mermaid
graph TB
    subgraph "skills/shadcn-ui/"
        SKILL["SKILL.md<br/>Core instructions & workflow"]
        README["README.md<br/>User-facing documentation"]
        
        subgraph "examples/"
            EX1["form-pattern.tsx<br/>Form with validation"]
            EX2["data-table.tsx<br/>Advanced table with sorting"]
            EX3["auth-layout.tsx<br/>Authentication flow"]
        end
        
        subgraph "resources/"
            RES1["setup-guide.md<br/>Project initialization"]
            RES2["component-catalog.md<br/>Component reference"]
            RES3["customization-guide.md<br/>Theming patterns"]
            RES4["migration-guide.md<br/>Migration strategies"]
        end
        
        subgraph "scripts/"
            SCRIPT["verify-setup.sh<br/>Validate configuration"]
        end
    end
    
    subgraph "AI Agent Interaction"
        Agent["Coding Agent"]
        Agent -->|"1. Reads"| SKILL
        Agent -->|"2. Learns from"| examples/
        Agent -->|"3. References"| resources/
        Agent -->|"4. Executes"| scripts/
    end
    
    SKILL -.->|"Defines workflow"| Agent
    examples/ -.->|"Provides patterns"| Agent
    resources/ -.->|"Guides decisions"| Agent
    scripts/ -.->|"Validates output"| Agent
```

**Diagram: shadcn-ui Skill File Structure and Agent Interaction**

**Sources:** [skills/shadcn-ui/README.md:40-57](), [skills/shadcn-ui/SKILL.md:312-326]()

### Allowed Tools

The skill declares specific MCP tools it can utilize in the SKILL.md frontmatter:

| Tool Pattern | Purpose |
|--------------|---------|
| `shadcn*:*` | All shadcn MCP server tools |
| `mcp_shadcn*` | Alternative shadcn tool naming |
| `Read` | File system read operations |
| `Write` | File system write operations |
| `Bash` | CLI command execution |
| `web_fetch` | Fetch external resources |

**Sources:** [skills/shadcn-ui/SKILL.md:1-11]()

## Workflow and Operation

The skill follows a five-stage workflow when activated by an AI agent:

```mermaid
graph LR
    Stage1["1. Discovery & Planning<br/>list_components<br/>get_component_metadata"]
    Stage2["2. Setup & Configuration<br/>verify components.json<br/>check Tailwind config"]
    Stage3["3. Component Integration<br/>get_component<br/>npx shadcn@latest add"]
    Stage4["4. Customization<br/>Apply theme<br/>Create variants"]
    Stage5["5. Quality Assurance<br/>TypeScript validation<br/>Accessibility checks"]
    
    Stage1 --> Stage2
    Stage2 --> Stage3
    Stage3 --> Stage4
    Stage4 --> Stage5
```

**Diagram: shadcn-ui Skill Workflow Pipeline**

### Stage Details

**1. Discovery & Planning**
- Uses `list_components` to browse available components
- Retrieves component metadata to understand props and dependencies
- Plans composition strategy for complex UI patterns

**2. Setup & Configuration**  
- Verifies or initializes `components.json` configuration file
- Validates Tailwind CSS configuration includes component paths
- Checks import aliases in `tsconfig.json` (typically `@/*`)

**3. Component Integration**
- Retrieves component source via `get_component` MCP tool
- Installs components using `npx shadcn@latest add [component-name]`
- Handles peer dependency installation automatically

**4. Customization**
- Applies theme-level customization via CSS variables in `globals.css`
- Creates component variants using `class-variance-authority` (cva)
- Extends components through composition patterns

**5. Quality Assurance**
- Validates TypeScript types with `tsc --noEmit`
- Checks accessibility compliance (ARIA attributes, keyboard handlers)
- Verifies responsive behavior across breakpoints

**Sources:** [skills/shadcn-ui/README.md:59-87](), [skills/shadcn-ui/SKILL.md:26-62]()

## MCP Tool Integration

The skill leverages the shadcn MCP server to provide component discovery and retrieval capabilities. The following tools are referenced throughout the skill workflow:

```mermaid
graph TB
    subgraph "Component Discovery Tools"
        LIST_COMP["list_components<br/>Browse component catalog"]
        GET_META["get_component_metadata<br/>Props, dependencies, usage"]
        GET_DEMO["get_component_demo<br/>Implementation examples"]
    end
    
    subgraph "Component Retrieval Tools"
        GET_COMP["get_component<br/>Retrieve source code"]
        LIST_BLOCKS["list_blocks<br/>Browse UI blocks"]
        GET_BLOCK["get_block<br/>Retrieve block source"]
    end
    
    subgraph "Registry Tools"
        GET_REG["get_project_registries<br/>List available registries"]
        LIST_ITEMS["list_items_in_registries<br/>Registry-specific components"]
        SEARCH_ITEMS["search_items_in_registries<br/>Find specific components"]
        VIEW_ITEMS["view_items_in_registries<br/>Detailed component info"]
    end
    
    subgraph "Target Project"
        COMP_UI["components/ui/<br/>Installed components"]
        COMP_JSON["components.json<br/>Configuration"]
    end
    
    LIST_COMP -->|"Component list"| GET_COMP
    GET_META -->|"Dependency info"| GET_COMP
    GET_COMP -->|"Source code"| COMP_UI
    GET_BLOCK -->|"Block files"| COMP_UI
    GET_REG -->|"Registry list"| LIST_ITEMS
    LIST_ITEMS -->|"Component names"| SEARCH_ITEMS
    SEARCH_ITEMS -->|"Filtered results"| GET_COMP
```

**Diagram: MCP Tool Workflow and Data Flow**

### Tool Categories

**Component Discovery**: Used during the planning phase to identify which components are available and understand their requirements.

**Component Retrieval**: Used during installation to fetch component source code, either for individual components or complete blocks.

**Registry Tools**: Used when working with custom registries defined in `components.json` or exploring the Registry Directory beyond the default shadcn/ui registry.

**Sources:** [skills/shadcn-ui/README.md:190-201](), [skills/shadcn-ui/SKILL.md:26-62]()

## Component Installation Process

### Direct Installation Approach

The recommended installation method uses the shadcn CLI:

```bash
npx shadcn@latest add [component-name]
```

This command performs the following operations:
1. Downloads component source code from the registry
2. Adapts code to project configuration (Radix UI vs Base UI)
3. Places files in `components/ui/` directory
4. Installs required peer dependencies via npm/yarn/pnpm
5. Updates `components.json` configuration

**Sources:** [skills/shadcn-ui/SKILL.md:38-47]()

### Manual Integration Approach

For scenarios requiring manual control:

1. Use `get_component` MCP tool to retrieve source code
2. Create file at `components/ui/[component-name].tsx`
3. Manually install peer dependencies listed in component metadata
4. Adjust import statements if using non-standard aliases

**Sources:** [skills/shadcn-ui/SKILL.md:49-54]()

### Project Initialization

For new projects:
```bash
npx shadcn@latest create
```

For existing projects:
```bash
npx shadcn@latest init
```

Both commands generate `components.json` with configuration options:

| Configuration Key | Options | Purpose |
|------------------|---------|---------|
| `style` | default, new-york, vega, nova, maia, lyra, mira | Visual style preset |
| `baseColor` | slate, gray, zinc, neutral, stone | Base color palette |
| `cssVariables` | true/false | Use CSS variables for theming |
| `tailwind` | Object | Paths to Tailwind configuration files |
| `aliases` | Object | Import path shortcuts (e.g., `@/components`) |
| `rsc` | yes/no | Use React Server Components |
| `rtl` | true/false | Enable right-to-left support |

**Sources:** [skills/shadcn-ui/SKILL.md:64-86](), [skills/shadcn-ui/README.md:96-125]()

## Core Component Architecture

### File Structure Pattern

When components are installed, they follow this structure:

```
src/
├── components/
│   ├── ui/              # shadcn components (do not modify directly)
│   │   ├── button.tsx
│   │   ├── card.tsx
│   │   └── dialog.tsx
│   └── [custom]/        # composed/extended components
│       └── user-card.tsx
├── lib/
│   └── utils.ts         # cn() utility function
└── app/
    └── globals.css      # CSS variable definitions
```

**Sources:** [skills/shadcn-ui/SKILL.md:99-113]()

### The `cn()` Utility

All shadcn/ui components utilize the `cn()` helper function defined in `lib/utils.ts`:

```typescript
import { clsx, type ClassValue } from "clsx"
import { twMerge } from "tailwind-merge"

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}
```

This utility enables:
- Override default styles without class conflicts
- Conditional class application
- Intelligent Tailwind class merging (resolving conflicts like `px-4 px-2` → `px-2`)

**Sources:** [skills/shadcn-ui/SKILL.md:115-132]()

### Component Variant System

Components use `class-variance-authority` (cva) to define variants:

```typescript
import { cva } from "class-variance-authority"

const buttonVariants = cva(
  "inline-flex items-center justify-center rounded-md",
  {
    variants: {
      variant: {
        default: "bg-primary text-primary-foreground",
        outline: "border border-input",
      },
      size: {
        default: "h-10 px-4 py-2",
        sm: "h-9 rounded-md px-3",
      },
    },
    defaultVariants: {
      variant: "default",
      size: "default",
    },
  }
)
```

**Sources:** [skills/shadcn-ui/SKILL.md:158-182](), [skills/shadcn-ui/README.md:159-169]()

## Integration with External Dependencies

The shadcn-ui skill bridges to multiple external technology stacks:

```mermaid
graph TB
    subgraph "shadcn-ui Skill"
        SKILL_MD["SKILL.md<br/>Core instructions"]
        EXAMPLES["examples/<br/>Reference implementations"]
    end
    
    subgraph "Component Primitives"
        RADIX["@radix-ui/*<br/>Accessible primitives"]
        BASE["@base-ui/*<br/>Alternative primitives"]
    end
    
    subgraph "Styling Stack"
        TAILWIND["tailwindcss<br/>Utility-first CSS"]
        CVA["class-variance-authority<br/>Variant styling"]
        CLSX["clsx<br/>Class merging"]
        TWMERGE["tailwind-merge<br/>Class conflict resolution"]
    end
    
    subgraph "Form Ecosystem"
        RHF["react-hook-form<br/>Form state management"]
        ZOD["zod<br/>Schema validation"]
    end
    
    subgraph "Data Display"
        TANSTACK["@tanstack/react-table<br/>Table management"]
    end
    
    subgraph "Theme System"
        NEXT_THEMES["next-themes<br/>Theme switching"]
    end
    
    SKILL_MD -.->|"Guides usage of"| RADIX
    SKILL_MD -.->|"Guides usage of"| BASE
    SKILL_MD -.->|"Requires"| TAILWIND
    SKILL_MD -.->|"Requires"| CVA
    SKILL_MD -.->|"Requires"| CLSX
    SKILL_MD -.->|"Requires"| TWMERGE
    EXAMPLES -.->|"Demonstrates"| RHF
    EXAMPLES -.->|"Demonstrates"| ZOD
    EXAMPLES -.->|"Demonstrates"| TANSTACK
```

**Diagram: External Dependency Integration Points**

### Required Dependencies

The following packages must be present in the target project:

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | 18+ | UI framework |
| `tailwindcss` | 3.0+ | Styling framework |
| `class-variance-authority` | Latest | Variant system |
| `clsx` | Latest | Conditional classes |
| `tailwind-merge` | Latest | Class conflict resolution |

### Optional Dependencies

Additional packages are installed on-demand based on component requirements:

| Package Pattern | Purpose | Example Components |
|----------------|---------|-------------------|
| `@radix-ui/react-*` | Accessible primitives | Dialog, Dropdown Menu, Tooltip |
| `@base-ui/react-*` | Alternative primitives | (same components, different foundation) |
| `react-hook-form` | Form management | Form, Input, Select |
| `zod` | Schema validation | Form validation |
| `@tanstack/react-table` | Table management | Data Table |
| `lucide-react` | Icons | All components |

**Sources:** [skills/shadcn-ui/SKILL.md:88-96](), [skills/shadcn-ui/README.md:88-94]()

## Best Practices and Principles

The skill enforces the following principles through its instruction set:

### 1. Separation of Concerns

**Rule**: Keep `components/ui/` pure—do not modify components directly.

**Rationale**: Components in `components/ui/` are managed by the shadcn CLI. Direct modifications are lost when components are updated.

**Pattern**: Create wrapper components in `components/[custom]/` for extensions.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

### 2. Composition Over Forking

**Rule**: Create higher-level components that compose existing shadcn components.

**Example Pattern**:
```typescript
// components/custom-button.tsx
import { Button } from "@/components/ui/button"
import { Loader2 } from "lucide-react"

export function LoadingButton({ 
  loading, 
  children, 
  ...props 
}: ButtonProps & { loading?: boolean }) {
  return (
    <Button disabled={loading} {...props}>
      {loading && <Loader2 className="mr-2 h-4 w-4 animate-spin" />}
      {children}
    </Button>
  )
}
```

**Sources:** [skills/shadcn-ui/SKILL.md:184-205](), [skills/shadcn-ui/README.md:172-188]()

### 3. Use CLI for Management

**Rule**: Let `npx shadcn@latest add` handle dependencies and updates.

**Rationale**: The CLI automatically resolves peer dependencies, applies configuration, and maintains consistency.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

### 4. Accessibility Preservation

**Rule**: Maintain ARIA attributes and keyboard handlers when customizing.

All shadcn/ui components are built on Radix UI primitives, which provide:
- Keyboard navigation
- Screen reader support
- Focus management
- Proper disabled states

When customizing, the skill guides agents to:
- Keep existing ARIA attributes
- Preserve keyboard event handlers
- Test with screen readers
- Maintain focus indicators

**Sources:** [skills/shadcn-ui/SKILL.md:222-235]()

### 5. Consistent Class Merging

**Rule**: Use the `cn()` utility for all class merging operations.

**Rationale**: Direct string concatenation of Tailwind classes can create conflicts (e.g., `px-4 px-2`). The `cn()` utility intelligently resolves these conflicts.

**Sources:** [skills/shadcn-ui/README.md:203-206]()

## Troubleshooting Patterns

The skill includes troubleshooting guidance for common issues:

### Import Resolution Errors

**Symptom**: "Module not found" errors for `@/components/ui/*`

**Validation**: Check `tsconfig.json` includes path alias:
```json
{
  "compilerOptions": {
    "paths": {
      "@/*": ["./src/*"]
    }
  }
}
```

**Sources:** [skills/shadcn-ui/README.md:213-223](), [skills/shadcn-ui/SKILL.md:273-286]()

### Style Application Failures

**Symptom**: Components appear unstyled or partially styled

**Validation Steps**:
1. Verify `globals.css` is imported in root layout
2. Check Tailwind config includes component paths:
   ```javascript
   content: [
     "./components/**/*.{ts,tsx}",
     "./app/**/*.{ts,tsx}",
   ]
   ```
3. Validate CSS variable definitions match component expectations

**Sources:** [skills/shadcn-ui/README.md:225-229](), [skills/shadcn-ui/SKILL.md:287-291]()

### Dependency Conflicts

**Symptom**: TypeScript errors or missing type definitions

**Resolution**:
1. Install components via CLI to auto-install peer dependencies
2. Manually verify `package.json` includes required Radix UI packages
3. Use `get_component_metadata` to review dependency lists
4. Update React types if necessary

**Sources:** [skills/shadcn-ui/README.md:231-234](), [skills/shadcn-ui/SKILL.md:292-296]()

## Integration with Stitch Skills Ecosystem

The shadcn-ui skill operates within the larger Stitch Agent Skills ecosystem:

### Relationship to react-components Skill

The `react-components` skill (see [react-components Skill](#4.1)) converts Stitch HTML/CSS designs into React components. The `shadcn-ui` skill provides complementary guidance when developers want to:

1. **Enhance generated components** with shadcn/ui primitives
2. **Replace custom components** with standardized shadcn/ui equivalents
3. **Add form validation** using shadcn/ui form components + react-hook-form + zod

The two skills differ in their approach:

| Aspect | react-components | shadcn-ui |
|--------|------------------|-----------|
| **Input** | Stitch HTML/CSS | Developer intent |
| **Output** | Custom React components | shadcn/ui component integration |
| **Focus** | Design fidelity | Best practices & patterns |
| **Validation** | AST checks, ESLint | Accessibility, TypeScript |

**Sources:** High-level architecture diagrams (Diagram 1, Diagram 2)

### Workflow Composition

A typical workflow might combine both skills:

1. Use `enhance-prompt` to optimize UI description
2. Generate design in Stitch platform
3. Use `react-components` to convert Stitch output to React
4. Use `shadcn-ui` to enhance with form validation, data tables, or dialog patterns

**Sources:** High-level architecture diagrams (Diagram 2, Pattern 5)

## Quality Validation

The skill defines a validation checklist executed before component integration is considered complete:

| Validation Step | Tool/Method | Criteria |
|----------------|-------------|----------|
| Type Check | `tsc --noEmit` | No TypeScript errors |
| Linting | ESLint/project linter | Passes configured rules |
| Accessibility | axe DevTools, manual testing | No ARIA violations, keyboard navigable |
| Visual QA | Browser testing | Works in light and dark modes |
| Responsive | DevTools viewport testing | Functional at all breakpoints |

**Sources:** [skills/shadcn-ui/SKILL.md:302-310]()

## Resource Files

The skill includes comprehensive resource documentation:

| Resource File | Purpose |
|--------------|---------|
| `resources/setup-guide.md` | Step-by-step project initialization |
| `resources/component-catalog.md` | Complete component reference with installation commands |
| `resources/customization-guide.md` | Theming, variants, and styling patterns |
| `resources/migration-guide.md` | Migration strategies from Material-UI, Chakra UI, Ant Design, Bootstrap |

These resources are referenced by the AI agent during skill execution to provide context-specific guidance.

**Sources:** [skills/shadcn-ui/SKILL.md:312-318](), [skills/shadcn-ui/README.md:50-54]()

---

