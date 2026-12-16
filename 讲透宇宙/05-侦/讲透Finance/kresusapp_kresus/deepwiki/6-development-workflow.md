<!-- source: DeepWiki mcp.deepwiki.com · repo kresusapp/kresus · page 6 Development Workflow · fetched 2026-11-12 -->

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.eslintrc.yml](.eslintrc.yml)
- [client/.eslintrc.yml](client/.eslintrc.yml)
- [server/models/entities/.eslintrc.yml](server/models/entities/.eslintrc.yml)

</details>



This document covers the development tools, code quality standards, and development best practices used in the Kresus codebase. It focuses on the automated code quality enforcement, formatting standards, and the development workflow that ensures consistent code across the project.

For information about deployment and containerization practices, see [Docker Deployment](#7.1). For details about code quality rules and enforcement, see [Code Quality](#6.1).

## Overview

The Kresus development workflow is built around automated code quality enforcement using ESLint and Prettier, with TypeScript for type safety. The project maintains separate configurations for different parts of the codebase (client, server, entities) while ensuring consistent standards across the entire application.

## Code Quality Architecture

The code quality system is structured hierarchically with a main configuration that is extended by specialized configurations for different parts of the codebase.

### ESLint Configuration Hierarchy

```mermaid
graph TD
    ROOT[".eslintrc.yml<br/>Main Configuration"]
    CLIENT["client/.eslintrc.yml<br/>React Extensions"]
    ENTITIES["server/models/entities/.eslintrc.yml<br/>Entity Overrides"]
    
    ROOT --> CLIENT
    ROOT --> ENTITIES
    
    subgraph "Root Rules"
        PRETTIER["prettier/prettier<br/>Code Formatting"]
        TS_RULES["@typescript-eslint/*<br/>TypeScript Rules"]
        IMPORT["import/*<br/>Import Validation"]
    end
    
    subgraph "Client Extensions"
        REACT["react/*<br/>React Component Rules"]
        REACT_HOOKS["react-hooks/*<br/>Hooks Validation"]
        JSX["react/jsx-*<br/>JSX Formatting"]
    end
    
    subgraph "Entity Overrides"
        NO_CYCLE["import/no-cycle: 0<br/>Allow Cyclic Imports"]
        NO_CAP["new-cap: 0<br/>Allow Decorators"]
    end
    
    ROOT --> PRETTIER
    ROOT --> TS_RULES
    ROOT --> IMPORT
    
    CLIENT --> REACT
    CLIENT --> REACT_HOOKS
    CLIENT --> JSX
    
    ENTITIES --> NO_CYCLE
    ENTITIES --> NO_CAP
```

Sources: [.eslintrc.yml:1-655](), [client/.eslintrc.yml:1-157](), [server/models/entities/.eslintrc.yml:1-9]()

### Development Tool Integration

```mermaid
graph LR
    DEV["Developer<br/>Writing Code"]
    
    subgraph "Quality Checks"
        ESLINT["ESLint<br/>Code Analysis"]
        PRETTIER["Prettier<br/>Code Formatting"]
        TS_CHECK["TypeScript<br/>Type Checking"]
    end
    
    subgraph "Configuration Files"
        ESLINT_MAIN[".eslintrc.yml<br/>Main Rules"]
        ESLINT_CLIENT["client/.eslintrc.yml<br/>React Rules"]
        ESLINT_ENTITY["entities/.eslintrc.yml<br/>Entity Rules"]
        TS_CONFIG["tsconfig.json<br/>TypeScript Config"]
    end
    
    DEV --> ESLINT
    DEV --> PRETTIER
    DEV --> TS_CHECK
    
    ESLINT --> ESLINT_MAIN
    ESLINT --> ESLINT_CLIENT
    ESLINT --> ESLINT_ENTITY
    
    TS_CHECK --> TS_CONFIG
    
    PRETTIER --> ESLINT_MAIN
```

Sources: [.eslintrc.yml:48-56](), [.eslintrc.yml:26-34]()

## Code Formatting Standards

### Prettier Configuration

The project uses Prettier for consistent code formatting with the following standards:

| Setting | Value | Purpose |
|---------|-------|---------|
| `printWidth` | 100 | Maximum line length |
| `tabWidth` | 4 | Indentation size |
| `singleQuote` | true | Use single quotes |
| `bracketSameLine` | true | Closing brackets on same line |
| `arrowParens` | "avoid" | Minimal arrow function parentheses |

Sources: [.eslintrc.yml:49-56]()

### ESLint Formatting Rules

Key formatting rules enforced by ESLint:

- **Indentation**: 4 spaces with special handling for switch cases [.eslintrc.yml:365-368]()
- **Line endings**: Unix-style line endings [.eslintrc.yml:379-381]()
- **Quotes**: Single quotes with escape avoidance [.eslintrc.yml:476-479]()
- **Semicolons**: Always required [.eslintrc.yml:485-487]()
- **Trailing spaces**: Not allowed [.eslintrc.yml:447-448]()

Sources: [.eslintrc.yml:320-516]()

## TypeScript Configuration

### TypeScript ESLint Rules

The project uses specific TypeScript rules for enhanced code quality:

```mermaid
graph TD
    TS_CONFIG["TypeScript Configuration"]
    
    subgraph "Core Rules"
        NO_UNUSED["@typescript-eslint/no-unused-vars<br/>Disabled (0)"]
        NO_FLOATING["@typescript-eslint/no-floating-promises<br/>Error (2)"]
        EXPLICIT_TYPES["@typescript-eslint/explicit-module-boundary-types<br/>Disabled (0)"]
        NO_SHADOW["@typescript-eslint/no-shadow<br/>Error (2)"]
        NO_USE_BEFORE["@typescript-eslint/no-use-before-define<br/>Error (2)"]
    end
    
    subgraph "File Patterns"
        TS_FILES["**/*.ts, **/*.tsx<br/>TypeScript Files"]
        TEST_FILES["tests/**/*<br/>Test Files"]
        SERVER_JS["server/**/*.js<br/>Legacy JavaScript"]
    end
    
    TS_CONFIG --> NO_UNUSED
    TS_CONFIG --> NO_FLOATING
    TS_CONFIG --> EXPLICIT_TYPES
    TS_CONFIG --> NO_SHADOW
    TS_CONFIG --> NO_USE_BEFORE
    
    TS_FILES --> TS_CONFIG
    TEST_FILES --> TS_CONFIG
    SERVER_JS --> TS_CONFIG
```

Sources: [.eslintrc.yml:26-42](), [.eslintrc.yml:282-295]()

### Parser Configuration

TypeScript parsing is configured with:
- ECMAScript 2018 features [.eslintrc.yml:23](), [.eslintrc.yml:28]()
- Module source type [.eslintrc.yml:24](), [.eslintrc.yml:29]()
- Project references to both main and client tsconfig files [.eslintrc.yml:30]()

Sources: [.eslintrc.yml:21-30]()

## React Development Standards

### React ESLint Configuration

The client-side code extends the main configuration with React-specific rules:

| Rule Category | Key Rules | Purpose |
|---------------|-----------|---------|
| **Component Rules** | `react/prefer-stateless-function` | Enforce functional components |
| **JSX Rules** | `react/jsx-boolean-value: always` | Explicit boolean attributes |
| **Hook Rules** | `react-hooks/rules-of-hooks` | Enforce hook usage rules |
| **Prop Rules** | `react/forbid-prop-types: any` | Prevent `any` prop types |

Sources: [client/.eslintrc.yml:76-77](), [client/.eslintrc.yml:97-99](), [client/.eslintrc.yml:153-156](), [client/.eslintrc.yml:37-39]()

### JSX Formatting Standards

```mermaid
graph TD
    JSX_CONFIG["JSX Configuration"]
    
    subgraph "Formatting Rules"
        INDENT["react/jsx-indent<br/>4 spaces"]
        BOOLEAN["react/jsx-boolean-value<br/>always explicit"]
        SPACING["react/jsx-tag-spacing<br/>controlled spacing"]
        MULTILINE["react/jsx-wrap-multilines<br/>wrap long JSX"]
    end
    
    subgraph "Validation Rules"
        NO_BIND["react/jsx-no-bind<br/>prevent inline binding"]
        KEY_PROP["react/jsx-key<br/>require keys in lists"]
        NO_UNDEF["react/jsx-no-undef<br/>validate JSX variables"]
    end
    
    JSX_CONFIG --> INDENT
    JSX_CONFIG --> BOOLEAN
    JSX_CONFIG --> SPACING
    JSX_CONFIG --> MULTILINE
    
    JSX_CONFIG --> NO_BIND
    JSX_CONFIG --> KEY_PROP
    JSX_CONFIG --> NO_UNDEF
```

Sources: [client/.eslintrc.yml:113-115](), [client/.eslintrc.yml:97-99](), [client/.eslintrc.yml:138-140](), [client/.eslintrc.yml:145-146](), [client/.eslintrc.yml:122-123](), [client/.eslintrc.yml:118-119](), [client/.eslintrc.yml:132-133]()

## Import and Module Management

### Import Validation Rules

The project enforces strict import standards:

```mermaid
graph TD
    IMPORT_RULES["Import Rules"]
    
    subgraph "Resolution Rules"
        NO_UNRESOLVED["import/no-unresolved<br/>Error (2)"]
        NAMED["import/named<br/>Error (2)"]
        NO_ABSOLUTE["import/no-absolute-path<br/>Error (2)"]
    end
    
    subgraph "Style Rules"
        NO_DUPLICATES["import/no-duplicates<br/>Error (2)"]
        EXTENSIONS["import/extensions<br/>ignorePackages"]
        NO_CYCLE["import/no-cycle<br/>Error (2)"]
    end
    
    subgraph "Special Cases"
        ENTITY_OVERRIDE["entities/.eslintrc.yml<br/>Allows Cyclic Imports"]
        CSS_IMPORTS["Allow CSS imports<br/>**/*.css"]
    end
    
    IMPORT_RULES --> NO_UNRESOLVED
    IMPORT_RULES --> NAMED
    IMPORT_RULES --> NO_ABSOLUTE
    
    IMPORT_RULES --> NO_DUPLICATES
    IMPORT_RULES --> EXTENSIONS
    IMPORT_RULES --> NO_CYCLE
    
    NO_CYCLE -.-> ENTITY_OVERRIDE
    EXTENSIONS -.-> CSS_IMPORTS
```

Sources: [.eslintrc.yml:588-591](), [.eslintrc.yml:631-632](), [.eslintrc.yml:635-638](), [.eslintrc.yml:652-654](), [server/models/entities/.eslintrc.yml:3-5](), [.eslintrc.yml:647-649]()

### File Extension Handling

Import extensions are configured to:
- Ignore extensions for `.js`, `.ts`, `.tsx` files [.eslintrc.yml:638]()
- Always require extensions for `.json` files [.eslintrc.yml:638]()
- Allow specific CSS and locale file imports [.eslintrc.yml:649]()

Sources: [.eslintrc.yml:635-649]()

## Environment-Specific Configurations

### Global Environment Setup

The ESLint configuration supports multiple environments:

| Environment | Purpose | Global Variables |
|-------------|---------|------------------|
| `node: true` | Server-side Node.js code | Node.js globals |
| `browser: true` | Client-side browser code | Browser APIs |
| `es6: true` | Modern JavaScript features | ES6+ syntax |

Additional globals for client code:
- `$: true` - jQuery global [client/.eslintrc.yml:20]()

Sources: [.eslintrc.yml:10-13](), [client/.eslintrc.yml:19-20]()

### Parser Configuration by File Type

```mermaid
graph TD
    CONFIG["ESLint Configuration"]
    
    subgraph "File Overrides"
        TEST_FILES["tests/**/*<br/>Test Files"]
        TS_FILES["**/*.ts, **/*.tsx<br/>TypeScript Files"]
        SERVER_JS["server/**/*.js<br/>Server JavaScript"]
    end
    
    subgraph "Parser Settings"
        TS_PARSER["@typescript-eslint/parser<br/>TypeScript Parser"]
        PROJECT_REFS["tsconfig.json references<br/>Type Information"]
        ECMA_2018["ECMAScript 2018<br/>Modern Features"]
    end
    
    CONFIG --> TEST_FILES
    CONFIG --> TS_FILES
    CONFIG --> SERVER_JS
    
    TEST_FILES --> TS_PARSER
    TS_FILES --> TS_PARSER
    TS_FILES --> PROJECT_REFS
    
    TS_PARSER --> ECMA_2018
```

Sources: [.eslintrc.yml:19-30](), [.eslintrc.yml:43-46]()

This development workflow ensures consistent code quality across the entire Kresus codebase while providing flexibility for different parts of the application to have specialized rules where needed.

---

