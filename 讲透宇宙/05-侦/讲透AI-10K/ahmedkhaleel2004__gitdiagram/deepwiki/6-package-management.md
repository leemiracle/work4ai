<!-- source: DeepWiki mcp.deepwiki.com · repo ahmedkhaleel2004/gitdiagram · page 6 Package Management · fetched 2026-11-19 -->

# Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the package management configuration for GitDiagram, including dependency management, build scripts, and development tooling setup. The package management system is defined in the project's `package.json` file and uses pnpm as the package manager.

For information about deployment configuration and containerization, see [Docker and Deployment](#4.2). For styling dependencies and Tailwind configuration, see [Styling and Design System](#5).

## Package Manager Configuration

GitDiagram uses **pnpm** as its package manager, specified in [package.json:73](). This choice provides efficient disk space usage through content-addressable storage and strict dependency resolution.

The project is configured as a **Next.js 15** application with TypeScript support, using ES modules (`"type": "module"`). The package is marked as private, indicating it's not intended for publication to npm registries.

**Basic Configuration:**
- Package name: `gitdiagram`
- Version: `0.1.0`
- Package manager: `pnpm@9.13.0`
- Module type: ES modules
- Framework: Next.js 15

Sources: [package.json:1-5](), [package.json:73]()

## Dependency Architecture

The project's dependencies are organized into two main categories: production dependencies for runtime functionality and development dependencies for build tooling and development workflows.

### Dependency Categories

```mermaid
graph TB
    subgraph "Production Dependencies"
        subgraph "Core Framework"
            NextJS["next@^15.0.1"]
            React["react@^18.3.1"] 
            ReactDOM["react-dom@^18.3.1"]
        end
        
        subgraph "Database & ORM"
            DrizzleORM["drizzle-orm@^0.33.0"]
            NeonDB["@neondatabase/serverless@^0.10.4"]
            Postgres["postgres@^3.4.4"]
        end
        
        subgraph "UI Components"
            RadixDialog["@radix-ui/react-dialog@^1.1.4"]
            RadixProgress["@radix-ui/react-progress@^1.1.1"] 
            RadixTooltip["@radix-ui/react-tooltip@^1.1.6"]
            RadixSwitch["@radix-ui/react-switch@^1.1.3"]
            RadixSlot["@radix-ui/react-slot@^1.1.1"]
        end
        
        subgraph "Visualization"
            Mermaid["mermaid@^11.4.1"]
            SVGPanZoom["svg-pan-zoom@^3.6.2"]
        end
        
        subgraph "Styling & Utils"
            TailwindMerge["tailwind-merge@^2.5.5"]
            TailwindAnimate["tailwindcss-animate@^1.0.7"]
            CVA["class-variance-authority@^0.7.1"]
            Clsx["clsx@^2.1.1"]
        end
        
        subgraph "Analytics & Icons"
            PostHog["posthog-js@^1.203.1"] 
            LucideReact["lucide-react@^0.468.0"]
            ReactIcons["react-icons@^5.4.0"]
        end
    end
    
    subgraph "Development Dependencies"
        subgraph "TypeScript Tooling"
            TypeScript["typescript@^5.5.3"]
            TSTypes["@types/*"]
            TSESLint["@typescript-eslint/*"]
        end
        
        subgraph "Linting & Formatting"
            ESLint["eslint@^8.57.0"]
            ESLintNext["eslint-config-next@^15.0.1"]
            Prettier["prettier@^3.3.2"]
            PrettierTailwind["prettier-plugin-tailwindcss@^0.6.5"]
        end
        
        subgraph "Build Tools"
            TailwindCSS["tailwindcss@^3.4.3"]
            PostCSS["postcss@^8.4.39"]
            DrizzleKit["drizzle-kit@^0.24.0"]
        end
    end
```

Sources: [package.json:22-49](), [package.json:51-68]()

## Script Configuration

The project defines comprehensive npm scripts for development, building, testing, and maintenance workflows. These scripts are organized into several functional categories.

### Script Categories

| Category | Scripts | Purpose |
|----------|---------|---------|
| **Development** | `dev`, `start`, `preview` | Local development and preview servers |
| **Build** | `build`, `check` | Production builds and pre-build validation |
| **Code Quality** | `lint`, `lint:fix`, `typecheck` | Linting and type checking |
| **Formatting** | `format:write`, `format:check` | Code formatting with Prettier |
| **Database** | `db:generate`, `db:migrate`, `db:push`, `db:studio` | Database schema management |

### Script Workflow

```mermaid
graph TD
    subgraph "Development Workflow"
        DevStart["npm run dev"]
        DevStart --> TurboMode["--turbo flag"]
        DevStart --> LocalServer["Next.js dev server"]
    end
    
    subgraph "Quality Assurance"
        Check["npm run check"] 
        Check --> Lint["next lint"]
        Check --> TypeCheck["tsc --noEmit"]
        
        FormatCheck["npm run format:check"]
        FormatWrite["npm run format:write"]
        FormatCheck --> PrettierCheck["prettier --check"]
        FormatWrite --> PrettierWrite["prettier --write"]
    end
    
    subgraph "Database Operations"
        DBGenerate["npm run db:generate"]
        DBMigrate["npm run db:migrate"] 
        DBPush["npm run db:push"]
        DBStudio["npm run db:studio"]
        
        DBGenerate --> DrizzleGenerate["drizzle-kit generate"]
        DBMigrate --> DrizzleMigrate["drizzle-kit migrate"]
        DBPush --> DrizzlePush["drizzle-kit push"]
        DBStudio --> DrizzleStudio["drizzle-kit studio"]
    end
    
    subgraph "Build & Deploy"
        Build["npm run build"]
        Preview["npm run preview"]
        Start["npm run start"]
        
        Build --> NextBuild["next build"]
        Preview --> NextBuild
        Preview --> NextStart["next start"]
        Start --> NextStart
    end
```

Sources: [package.json:6-21]()

## Core Production Dependencies

### Framework Dependencies

The application is built on **Next.js 15** with React 18, providing server-side rendering, static site generation, and modern React features including concurrent rendering and automatic batching.

- `next@^15.0.1`: Core Next.js framework
- `react@^18.3.1`: React library  
- `react-dom@^18.3.1`: React DOM rendering

### Database Stack

The database layer uses **Drizzle ORM** with **Neon Database** (PostgreSQL-compatible) for data persistence and caching:

- `drizzle-orm@^0.33.0`: Type-safe ORM with excellent TypeScript support
- `@neondatabase/serverless@^0.10.4`: Neon's serverless PostgreSQL driver
- `postgres@^3.4.4`: PostgreSQL client library

### UI Component System

The UI is built with **Radix UI** primitives, providing accessible, unstyled components:

- `@radix-ui/react-dialog@^1.1.4`: Modal dialogs (API key input, private repo settings)
- `@radix-ui/react-tooltip@^1.1.6`: Accessible tooltips
- `@radix-ui/react-progress@^1.1.1`: Progress indicators for diagram generation
- `@radix-ui/react-switch@^1.1.3`: Toggle switches
- `@radix-ui/react-slot@^1.1.1`: Composition utility

### Diagram Visualization

- `mermaid@^11.4.1`: Core diagram rendering engine
- `svg-pan-zoom@^3.6.2`: Interactive pan and zoom functionality for diagrams

Sources: [package.json:22-49]()

## Development Dependencies

### TypeScript Configuration

The project uses a comprehensive TypeScript setup with strict type checking:

- `typescript@^5.5.3`: TypeScript compiler
- `@types/node@^20.14.10`: Node.js type definitions
- `@types/react@^18.3.3`: React type definitions
- `@types/react-dom@^18.3.0`: React DOM type definitions
- `@types/svg-pan-zoom@^3.4.0`: SVG pan-zoom type definitions

### Linting and Code Quality

```mermaid
graph LR
    subgraph "Code Quality Pipeline"
        ESLintCore["eslint@^8.57.0"]
        ESLintNext["eslint-config-next@^15.0.1"]  
        TSESLintPlugin["@typescript-eslint/eslint-plugin@^8.1.0"]
        TSESLintParser["@typescript-eslint/parser@^8.1.0"]
        ESLintDrizzle["eslint-plugin-drizzle@^0.2.3"]
        
        PrettierCore["prettier@^3.3.2"]
        PrettierTailwind["prettier-plugin-tailwindcss@^0.6.5"]
        
        ESLintCore --> TSESLintPlugin
        ESLintCore --> ESLintNext
        ESLintCore --> ESLintDrizzle
        TSESLintPlugin --> TSESLintParser
        
        PrettierCore --> PrettierTailwind
    end
```

### Styling Build Tools

- `tailwindcss@^3.4.3`: Utility-first CSS framework
- `postcss@^8.4.39`: CSS transformation tool
- `tailwind-scrollbar@^4.0.0`: Custom scrollbar utilities
- `prettier-plugin-tailwindcss@^0.6.5`: Automatic Tailwind class sorting

### Database Development Tools

- `drizzle-kit@^0.24.0`: Database schema management and migration tool

Sources: [package.json:51-68]()

## Configuration Metadata

The package includes metadata from the **T3 Stack** initialization:

```json
"ct3aMetadata": {
  "initVersion": "7.38.1"
}
```

This indicates the project was bootstrapped using the T3 Stack template version 7.38.1, which provides a pre-configured setup with Next.js, TypeScript, Tailwind CSS, and tRPC (though tRPC is not used in this project).

Sources: [package.json:70-72]()