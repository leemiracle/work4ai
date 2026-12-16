<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 8 Build & Deploy · fetched 2026-11-25 -->

# Build & Deploy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [package.json](package.json)

</details>



This document provides an overview of the build, distribution, and deployment system for the `@pipecat-ai/voice-ui-kit` library. The system transforms TypeScript source code and styles into multiple output formats, automates releases through GitHub Actions, and distributes packages via NPM. For detailed build configuration specifics, see [Build Configuration](#8.1). For information about automated workflows, see [CI/CD Pipeline](#8.2). For versioning and publishing details, see [Publishing Process](#8.3). For dependency management, see [Dependencies & Package Management](#8.4).

## Build and Deployment Pipeline

The build and deployment pipeline automates the process from source code to published package. The system uses GitHub Actions for continuous integration and deployment, with separate workflows for validation and releases.

### Pipeline Overview

```mermaid
graph LR
    subgraph "Development"
        DevBranch["Feature Branch"]
        MainBranch["main Branch"]
    end
    
    subgraph "CI Validation"
        BuildCheck["Build Check Workflow<br/>.github/workflows/build.yml"]
        InstallDeps["pnpm install"]
        RunBuild["pnpm build"]
    end
    
    subgraph "Release Process"
        PublishWorkflow["Bump and Publish Workflow<br/>.github/workflows/publish.yml"]
        BumpVersion["pnpm version"]
        BuildPackage["pnpm build"]
        PublishNPM["pnpm publish"]
        CreateRelease["GitHub Release"]
    end
    
    subgraph "Distribution"
        NPMRegistry["NPM Registry<br/>@pipecat-ai/voice-ui-kit"]
        GitHubReleases["GitHub Releases<br/>Tagged Versions"]
    end
    
    DevBranch -->|"Pull Request"| BuildCheck
    MainBranch -->|"Push"| BuildCheck
    
    BuildCheck --> InstallDeps
    InstallDeps --> RunBuild
    
    MainBranch -->|"Manual Trigger"| PublishWorkflow
    PublishWorkflow --> BumpVersion
    BumpVersion --> BuildPackage
    BuildPackage --> PublishNPM
    PublishNPM --> CreateRelease
    
    PublishNPM --> NPMRegistry
    CreateRelease --> GitHubReleases
```

The pipeline consists of two primary workflows:

1. **Build Check** (`.github/workflows/build.yml`) - Validates every push and pull request
2. **Bump and Publish** (`.github/workflows/publish.yml`) - Manually triggered for releases

Sources: [.github/workflows/build.yml:1-34](), [.github/workflows/publish.yml:1-90]()

## Build System Overview

The build system uses Vite as the primary bundler with TypeScript compilation and plugin-based CSS processing. The system generates multiple output formats to support different module systems and consumption patterns.

### Build Tools

| Tool | Purpose | Configuration |
|------|---------|---------------|
| **Vite** | Primary bundler and development server | `vite.config.ts` |
| **TypeScript** | Type checking and compilation | `tsconfig.json` |
| **Tailwind CSS 4** | CSS framework and utility generation | Integrated via Vite plugin |
| **PostCSS** | CSS processing and transformation | `postcss.config.js` |
| **vite-plugin-dts** | TypeScript declaration file generation | `vite.config.ts` |
| **@vitejs/plugin-react** | React JSX transformation | `vite.config.ts` |

### Build Process

The build process executes through the `build` script in [package.json:27]():

```bash
pnpm --filter=@pipecat-ai/voice-ui-kit build
```

This runs TypeScript compilation followed by Vite bundling in the `package/` workspace. The build system externalizes peer dependencies (`react`, `react-dom`, `@pipecat-ai/client-js`, `@pipecat-ai/client-react`) to avoid bundling conflicts.

For detailed build configuration, see [Build Configuration](#8.1).

Sources: [package.json:1-31](), [package.json:26-30]()

## Output Formats

The build system produces multiple entry points and formats to support different import patterns and module systems. Each entry point is available as both ES Module (`.mjs`) and CommonJS (`.cjs`) format.

### Distribution Files

| Export Path | ES Module | CommonJS | Type Definitions | Purpose |
|-------------|-----------|----------|------------------|---------|
| `.` | `dist/index.mjs` | `dist/index.cjs` | `dist/index.d.ts` | Main library components |
| `./webgl` | `dist/webgl.mjs` | `dist/webgl.cjs` | `dist/webgl.d.ts` | WebGL visualizers |
| `./styles` | `dist/voice-ui-kit.css` | `dist/voice-ui-kit.css` | N/A | CSS stylesheet |

### Module Export Architecture

```mermaid
graph TB
    subgraph "Source Files"
        SrcMain["src/index.ts<br/>(Main Entry)"]
        SrcWebGL["src/visualizers/webgl/index.ts<br/>(WebGL Entry)"]
        SrcStyles["src/styles/**"]
    end
    
    subgraph "Build Process"
        ViteBuild["vite build"]
        TSCompile["tsc -b"]
    end
    
    subgraph "Output Files"
        DistESM["dist/index.mjs"]
        DistCJS["dist/index.cjs"]
        DistTypes["dist/index.d.ts"]
        DistWebGLESM["dist/webgl.mjs"]
        DistWebGLCJS["dist/webgl.cjs"]
        DistWebGLTypes["dist/webgl.d.ts"]
        DistCSS["dist/voice-ui-kit.css"]
    end
    
    SrcMain --> ViteBuild
    SrcWebGL --> ViteBuild
    SrcStyles --> ViteBuild
    
    SrcMain --> TSCompile
    SrcWebGL --> TSCompile
    
    ViteBuild --> DistESM
    ViteBuild --> DistCJS
    ViteBuild --> DistWebGLESM
    ViteBuild --> DistWebGLCJS
    ViteBuild --> DistCSS
    
    TSCompile --> DistTypes
    TSCompile --> DistWebGLTypes
```

The dual-entry approach separates core components from optional WebGL functionality, allowing applications to import only what they need and reduce bundle size.

Sources: [package.json:1-31]()

## Build Tools and Configuration

The build system uses several key tools coordinated through Vite:

### Primary Build Tools

- **Vite**: Primary bundler and development server configured in [vite.config.ts:6-53]()
- **TypeScript Compiler**: Type checking and compilation configured in [tsconfig.json:2-25]()
- **vite-plugin-dts**: TypeScript declaration file generation configured in [vite.config.ts:9-14]()
- **@vitejs/plugin-react**: React JSX transformation configured in [vite.config.ts:8]()

### Build Script Configuration

The build process is orchestrated through the `build` script which runs TypeScript compilation followed by Vite bundling:

```bash
tsc -b && vite build
```

Sources: [package.json:38]()

### External Dependencies

The build system externalizes peer dependencies to avoid bundling conflicts:

- `react` and `react-dom` are marked as external in [vite.config.ts:35-40]()
- `three` is an optional peer dependency for WebGL visualizers in [package.json:32-35]()

## Module Export Strategy

The library uses a dual-entry approach to separate core components from optional WebGL functionality:

### Main Entry Point (`src/index.ts`)
Exports all core components, templates, and theme system. This is the primary entry point for most consumers.

### WebGL Entry Point (`src/visualizers/webgl/index.ts`)
Exports WebGL-based visualizers separately to allow conditional loading and reduce bundle size for applications not using WebGL features.

The build configuration generates both ES modules (`.mjs`) and CommonJS (`.cjs`) formats for each entry point using the `fileName` function in [vite.config.ts:30-31]().

Sources: [vite.config.ts:25-28](), [package.json:8-17]()

## Distribution Files

The `files` field in `package.json` specifies which files are included in the NPM package:

- `dist/` - All build outputs
- `README.md` - Documentation
- `LICENSE` - License file

The build system excludes test files and stories from type generation using the `exclude` pattern in [vite.config.ts:11]().

Sources: [package.json:22-25](), [vite.config.ts:11]()

---

