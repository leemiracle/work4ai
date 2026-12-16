<!-- source: DeepWiki mcp.deepwiki.com · repo BoringBoredom/UEFI-Editor · page 5 Development Guide · fetched 2026-11-16 -->

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [eslint.config.js](eslint.config.js)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [vite.config.ts](vite.config.ts)

</details>



This document provides essential information for developers who want to contribute to or modify the UEFI Editor codebase. It covers the development environment setup, build system configuration, code quality tools, and development workflows.

For detailed information about specific technologies and dependencies, see [Dependencies and Technology Stack](#5.1). For build configuration details, see [Build System and Configuration](#5.2). For application bootstrapping, see [Application Entry Points](#5.3). For deployment processes, see [Deployment and CI/CD](#5.4).

## Technology Stack Overview

The UEFI Editor is built using modern web development technologies optimized for client-side UEFI file processing and manipulation.

### Core Framework Stack

```mermaid
graph TD
    React["React 19"] --> TypeScript["TypeScript 5.7.2"]
    TypeScript --> Vite["Vite 6.x"]
    React --> MantineCore["@mantine/core 7.17.2"]
    React --> MantineHooks["@mantine/hooks 7.17.2"]
    Vite --> ReactPlugin["@vitejs/plugin-react 4.2.1"]
    Vite --> CheckerPlugin["vite-plugin-checker 0.9"]
    
    subgraph "State Management"
        Immer["immer 10.0.3"]
        UseImmer["use-immer 0.11"]
    end
    
    subgraph "File Processing"
        CryptoJS["crypto-js 4.1.1"]
        FileSaver["file-saver 2.0.5"]
    end
    
    subgraph "UI Components"
        TablerIcons["@tabler/icons-react 3.0.0"]
    end
    
    React --> Immer
    React --> UseImmer
    React --> CryptoJS
    React --> FileSaver
    React --> TablerIcons
```

Sources: [package.json:1-44]()

### Development Tools Configuration

```mermaid
graph LR
    subgraph "Code Quality"
        ESLint["eslint 9.x"]
        TypeScriptESLint["typescript-eslint 8.24.1"]
        ReactHooks["eslint-plugin-react-hooks 5.x"]
        ReactRefresh["eslint-plugin-react-refresh 0.4.5"]
        ReactX["eslint-plugin-react-x 1.40.1"]
        ReactDom["eslint-plugin-react-dom 1.40.1"]
    end
    
    subgraph "CSS Processing"
        PostCSS["postcss 8.4.33"]
        MantinePreset["postcss-preset-mantine 1.12.3"]
        SimpleVars["postcss-simple-vars 7.0.1"]
    end
    
    subgraph "Type Definitions"
        ReactTypes["@types/react 19.x"]
        ReactDomTypes["@types/react-dom 19.x"]
        CryptoTypes["@types/crypto-js 4.2.1"]
        FileSaverTypes["@types/file-saver 2.0.5"]
    end
    
    ESLint --> TypeScriptESLint
    ESLint --> ReactHooks
    ESLint --> ReactRefresh
    ESLint --> ReactX
    ESLint --> ReactDom
```

Sources: [package.json:23-43](), [eslint.config.js:1-44]()

## Development Environment Setup

### Prerequisites

- Node.js 18.18.0 or higher (required by ESLint and build tools)
- npm (comes with Node.js)

### Installation Process

1. Clone the repository
2. Install dependencies using `npm install`
3. Start development server with `npm run dev`

The `package.json` scripts provide the following commands:

| Command | Purpose | Implementation |
|---------|---------|----------------|
| `dev` | Start development server | `vite` |
| `build` | Build for production | `tsc -b && vite build` |
| `lint` | Run ESLint checks | `eslint .` |
| `preview` | Preview production build | `vite preview` |

Sources: [package.json:6-11]()

## Build System Architecture

The build system uses Vite as the primary bundler with TypeScript compilation and development tooling integration.

### Vite Configuration Structure

```mermaid
graph TD
    ViteConfig["vite.config.ts"] --> Plugins["plugins array"]
    Plugins --> ReactPlugin["react()"]
    Plugins --> CheckerPlugin["checker()"]
    
    CheckerPlugin --> TypeScriptCheck["typescript: true"]
    CheckerPlugin --> ESLintCheck["eslint config"]
    
    ESLintCheck --> LintCommand["eslint ./src/**/*.{ts,tsx}"]
    ESLintCheck --> FlatConfig["useFlatConfig: true"]
    
    ViteConfig --> BaseConfig["base: /UEFI-Editor/"]
    
    subgraph "Plugin Functions"
        ReactPlugin --> JSXTransform["JSX transformation"]
        ReactPlugin --> HMR["Hot Module Replacement"]
        CheckerPlugin --> TypeCheck["Real-time type checking"]
        CheckerPlugin --> LintCheck["Real-time linting"]
    end
```

Sources: [vite.config.ts:1-19]()

### TypeScript Build Process

The build process follows a two-stage approach as defined in [package.json:8]():

1. **TypeScript Compilation**: `tsc -b` compiles TypeScript files with project references
2. **Vite Bundling**: `vite build` creates optimized production bundles

The TypeScript configuration uses project references with separate configs for app and Node.js code, as referenced in [eslint.config.js:22-23]().

## ESLint Configuration System

### Rule Set Architecture

```mermaid
graph TD
    ESLintConfig["eslint.config.js"] --> TSConfig["tseslint.config()"]
    TSConfig --> Ignores["ignores: ['dist']"]
    TSConfig --> MainConfig["main configuration object"]
    
    MainConfig --> Extends["extends array"]
    MainConfig --> Files["files: **/*.{ts,tsx}"]
    MainConfig --> LanguageOptions["languageOptions"]
    MainConfig --> Plugins["plugins object"]
    MainConfig --> Rules["rules object"]
    
    Extends --> JSRecommended["js.configs.recommended"]
    Extends --> TSStrictTypeChecked["tseslint.configs.strictTypeChecked"]
    Extends --> TSStyleistic["tseslint.configs.stylisticTypeChecked"]
    
    Plugins --> ReactHooksPlugin["react-hooks"]
    Plugins --> ReactRefreshPlugin["react-refresh"] 
    Plugins --> ReactXPlugin["react-x"]
    Plugins --> ReactDomPlugin["react-dom"]
    
    Rules --> ReactHooksRules["reactHooks.configs.recommended.rules"]
    Rules --> ReactRefreshRules["react-refresh/only-export-components"]
    Rules --> ReactXRules["reactX.configs.recommended-typescript.rules"]
    Rules --> ReactDomRules["reactDom.configs.recommended.rules"]
```

Sources: [eslint.config.js:1-44]()

### Language Options Configuration

The ESLint setup configures TypeScript parsing with project references:

- **ECMAScript Version**: 2020 [eslint.config.js:19]()
- **Globals**: Browser environment [eslint.config.js:20]()
- **TypeScript Projects**: References both `tsconfig.node.json` and `tsconfig.app.json` [eslint.config.js:22]()
- **React Version**: Auto-detected [eslint.config.js:26]()

## Development Workflow

### File Watching and Hot Reload

The development server provides real-time feedback through multiple watchers:

1. **Vite HMR**: Hot module replacement for React components
2. **TypeScript Checker**: Real-time type checking via `vite-plugin-checker`
3. **ESLint Integration**: Live linting with flat config support

### Code Quality Gates

Before committing changes, developers should run:

```bash
npm run lint    # Check ESLint rules
npm run build   # Verify TypeScript compilation
```

The build process enforces strict TypeScript checking with both type and stylistic rules from `typescript-eslint`.

### Plugin Integration Points

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Vite as "Vite Dev Server"
    participant React as "@vitejs/plugin-react"
    participant Checker as "vite-plugin-checker"
    participant TS as "TypeScript"
    participant ESLint as "ESLint"
    
    Dev->>Vite: "npm run dev"
    Vite->>React: "Initialize React plugin"
    Vite->>Checker: "Initialize checker plugin"
    
    Dev->>Vite: "Edit .tsx file"
    React->>Vite: "Transform JSX"
    Checker->>TS: "Type check file"
    Checker->>ESLint: "Lint file"
    
    TS-->>Checker: "Type errors (if any)"
    ESLint-->>Checker: "Lint errors (if any)"
    Checker-->>Vite: "Report issues"
    Vite-->>Dev: "Display in browser/console"
```

Sources: [vite.config.ts:7-16](), [eslint.config.js:9-43]()

## PostCSS and Styling Configuration

The project uses PostCSS for CSS processing with Mantine-specific presets:

- **postcss-preset-mantine**: Mantine component styling optimization
- **postcss-simple-vars**: CSS variable support

This configuration integrates with Vite's CSS processing pipeline to provide optimized styles for the Mantine UI component library used throughout the application.

Sources: [package.json:36-38]()

---

