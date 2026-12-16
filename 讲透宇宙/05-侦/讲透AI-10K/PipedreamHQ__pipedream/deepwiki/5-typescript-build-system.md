<!-- source: DeepWiki mcp.deepwiki.com · repo PipedreamHQ/pipedream · page 5 TypeScript Build System · fetched 2026-11-19 -->

# TypeScript Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tsconfig.json](tsconfig.json)

</details>



## Purpose and Scope

This document provides an overview of the TypeScript compilation system used in the Pipedream monorepo to manage 60+ component projects and multiple packages. The system uses TypeScript's **composite project** feature to enable incremental compilation and parallel builds across the repository.

For detailed information about specific aspects:
- TypeScript configuration structure and compiler options: see [TypeScript Configuration](#5.1)
- Composite project mechanics and incremental builds: see [Composite Projects and Incremental Builds](#5.2)
- Build execution and output directory structure: see [Build Process and Output Mapping](#5.3)

## Overview

The Pipedream monorepo contains over 1,000 integration components, with approximately 60 written in TypeScript. Without optimization, compiling this many projects would require building each independently, leading to long build times and redundant work. The TypeScript build system solves this by implementing a **composite project architecture** where a root configuration orchestrates compilation across all TypeScript-enabled components.

Key characteristics:
- **Root orchestrator**: [tsconfig.json:1-209]() at repository root with `composite: true` and project references
- **Distributed configurations**: Each TypeScript component has its own `tsconfig.json`
- **Incremental compilation**: Only changed projects and their dependents are rebuilt
- **Parallel builds**: Independent projects compile simultaneously
- **Output mapping**: Source `.ts` files map to compiled `.mjs` files in `dist/` directories

## Composite Project Architecture

The system uses a parent-child relationship between configuration files, where the root `tsconfig.json` references all component-level configurations.

### Configuration Hierarchy

```mermaid
graph TD
    ROOT["tsconfig.json<br/>(root)"]
    
    RSS["components/rss/<br/>tsconfig.json"]
    TOOKAN["components/tookan/<br/>tsconfig.json"]
    NECTAR["components/nectar_crm/<br/>tsconfig.json"]
    DIALPAD["components/dialpad/<br/>tsconfig.json"]
    BEEHIIV["components/beehiiv/<br/>tsconfig.json"]
    LEMON["components/lemon_squeezy/<br/>tsconfig.json"]
    RESEND["components/resend/<br/>tsconfig.json"]
    MORE["...53 more component<br/>tsconfig.json files"]
    
    ROOT -->|"references"| RSS
    ROOT -->|"references"| TOOKAN
    ROOT -->|"references"| NECTAR
    ROOT -->|"references"| DIALPAD
    ROOT -->|"references"| BEEHIIV
    ROOT -->|"references"| LEMON
    ROOT -->|"references"| RESEND
    ROOT -->|"references"| MORE
    
    RSS_SRC["components/rss/<br/>*.ts source files"]
    RSS_DIST["components/rss/dist/<br/>*.mjs output files"]
    
    RSS --> RSS_SRC
    RSS_SRC -->|"compiles to"| RSS_DIST
```

**Sources**: [tsconfig.json:1-209]()

The root configuration at [tsconfig.json:21-207]() contains an array of `references`, each pointing to a component's TypeScript configuration. For example:

```json
"references": [
  { "path": "components/rss" },
  { "path": "components/tookan" },
  { "path": "components/nectar_crm" },
  ...
]
```

### Root Configuration Settings

The root [tsconfig.json:2-13]() defines compiler options that serve as defaults for the entire project:

| Setting | Value | Purpose |
|---------|-------|---------|
| `composite` | `true` | Enables composite project mode for incremental builds |
| `module` | `"es2020"` | Uses ECMAScript modules (ESM) for output |
| `outDir` | `"dist"` | Default output directory for compiled files |
| `moduleResolution` | `"node"` | Uses Node.js module resolution algorithm |
| `baseUrl` | `"."` | Sets base directory for module resolution |
| `lib` | `["es2020", "dom"]` | Includes ES2020 and DOM type definitions |
| `allowJs` | `true` | Allows `.js` files in the project |

The configuration at [tsconfig.json:14-18]() includes a peculiarity where `components` appears in both `exclude` and `include` arrays. This pattern works with the `references` system: the root doesn't directly compile component files, but delegates to the referenced child projects.

**Sources**: [tsconfig.json:1-20]()

## Build Flow

The TypeScript compiler operates in build mode when working with composite projects, using the `tsc --build` command. This enables dependency tracking and incremental compilation.

### Compilation Process

```mermaid
graph TB
    CMD["tsc --build"]
    
    READ_ROOT["Read tsconfig.json<br/>(root)"]
    PARSE_REFS["Parse references array<br/>(60 component paths)"]
    
    CHECK_CACHE["Check .tsbuildinfo files<br/>(incremental cache)"]
    
    ANALYZE["Analyze changed files<br/>in each project"]
    
    DETERMINE["Determine build order<br/>(dependency graph)"]
    
    BUILD_CHANGED["Build changed projects<br/>(parallel execution)"]
    
    OUTPUT["Write compiled .mjs<br/>to dist/ directories"]
    
    UPDATE_CACHE["Update .tsbuildinfo<br/>cache files"]
    
    CMD --> READ_ROOT
    READ_ROOT --> PARSE_REFS
    PARSE_REFS --> CHECK_CACHE
    CHECK_CACHE --> ANALYZE
    ANALYZE --> DETERMINE
    DETERMINE --> BUILD_CHANGED
    BUILD_CHANGED --> OUTPUT
    OUTPUT --> UPDATE_CACHE
```

**Build steps**:

1. **Read root configuration**: Compiler loads [tsconfig.json:1-209]() to discover all referenced projects
2. **Parse references**: Extracts paths from [tsconfig.json:21-207]() to locate component configurations
3. **Check cache**: Reads `.tsbuildinfo` files to identify unchanged projects
4. **Analyze changes**: Detects modified source files in each component directory
5. **Determine build order**: Constructs dependency graph (currently flat - components don't depend on each other)
6. **Build changed projects**: Compiles only modified components, leveraging parallelization
7. **Write output**: Generates `.mjs` files in each component's `dist/` directory
8. **Update cache**: Persists compilation metadata to `.tsbuildinfo` files

**Sources**: [tsconfig.json:1-209]()

## Integration with CI/CD Pipeline

The TypeScript build system integrates with GitHub Actions workflows for validation and publishing.

### Build in Pull Request Validation

```mermaid
graph LR
    PR["Pull Request"]
    
    GH_ACTION["GitHub Actions<br/>Workflow"]
    
    TS_CHECK["TypeScript Build Check<br/>tsc --build --dry"]
    
    COMP_FILTER["Filter changed<br/>components"]
    
    BUILD_SUBSET["Build affected<br/>TypeScript components"]
    
    FAIL["Report build errors"]
    PASS["PR checks pass"]
    
    PR --> GH_ACTION
    GH_ACTION --> COMP_FILTER
    COMP_FILTER --> TS_CHECK
    TS_CHECK --> BUILD_SUBSET
    BUILD_SUBSET -->|"compilation errors"| FAIL
    BUILD_SUBSET -->|"success"| PASS
```

During pull request validation:
- Changed files are identified
- TypeScript components in the changeset are extracted
- Build command runs in dry-run mode to validate compilation
- Errors block merge if compilation fails

**Sources**: [tsconfig.json:1-209]()

### Build for Publishing

```mermaid
graph TB
    PUSH["Push to master"]
    
    DETECT["Detect changed<br/>TypeScript components"]
    
    BUILD["tsc --build<br/>(full compilation)"]
    
    OUTPUT["components/*/dist/<br/>*.mjs files"]
    
    MAP["Map source .ts files<br/>to compiled .mjs"]
    
    PUBLISH["Publish to<br/>Pipedream Registry"]
    
    PUSH --> DETECT
    DETECT --> BUILD
    BUILD --> OUTPUT
    OUTPUT --> MAP
    MAP --> PUBLISH
```

When changes merge to master:
- Full build executes using `tsc --build` on the root configuration
- Compiled `.mjs` files are written to `dist/` directories
- Publishing workflow maps source `.ts` file paths to their corresponding `dist/*.mjs` outputs
- Compiled files are published to the Pipedream Registry

This mapping is critical because the registry needs to serve the compiled JavaScript files, not the TypeScript source.

**Sources**: [tsconfig.json:1-209]()

## Key Benefits

### Incremental Compilation

The composite project system maintains a `.tsbuildinfo` file for each project, storing:
- Hashes of source files
- Compilation timestamps
- Dependency information

When running subsequent builds, the compiler:
- Compares current file hashes against cached values
- Skips projects with no changes
- Only rebuilds affected projects

For a repository with 60 TypeScript components, this can reduce build times from several minutes to seconds when only a few components change.

### Parallel Compilation

Because component projects don't currently depend on each other (they may depend on `@pipedream/platform`, but that's a JavaScript package), the TypeScript compiler can build them in parallel. This leverages multiple CPU cores during compilation.

### Dependency Tracking

If the system is extended to include inter-component dependencies (one TypeScript component importing from another), the composite project system automatically:
- Detects the dependency relationship
- Builds dependencies before dependents
- Rebuilds dependents when dependencies change

### Build Isolation

Each component has its own configuration, allowing:
- Component-specific compiler options (if needed)
- Independent version control of TypeScript settings
- Isolated compilation failures (one broken component doesn't block others)

**Sources**: [tsconfig.json:1-209]()

## Component Coverage

The root configuration currently references 60 TypeScript-enabled components, representing approximately 6% of the 1,000+ total components in the repository. The referenced components include:

| Component | Path |
|-----------|------|
| RSS | `components/rss` |
| Tookan | `components/tookan` |
| Nectar CRM | `components/nectar_crm` |
| ServerAvatar | `components/serveravatar` |
| Dialpad | `components/dialpad` |
| Beehiiv | `components/beehiiv` |
| Lemon Squeezy | `components/lemon_squeezy` |
| Resend | `components/resend` |
| ...and 52 more | See [tsconfig.json:21-207]() |

The majority of components remain JavaScript-based (`.mjs` files), which don't require compilation. These components are published directly from their source files without involving the TypeScript build system.

**Sources**: [tsconfig.json:21-207]()

---

