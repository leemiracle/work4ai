# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package.json](package.json)
- [package/package.json](package/package.json)

</details>



This document introduces the Voice UI Kit monorepo, explaining its purpose as a React component library for building voice AI applications with Pipecat AI. It covers the repository structure, core package organization, and integration approaches available to developers.

For information about specific components, see [Core Components](#4). For installation and setup, see [Getting Started](#2). For architecture details, see [Architecture](#3).

## What is Voice UI Kit

Voice UI Kit (`@pipecat-ai/voice-ui-kit`) is a React component library that provides pre-built UI components, hooks, and templates for building real-time voice AI applications. The library is designed to work with [Pipecat AI](https://github.com/pipecat-ai/pipecat), a Python framework for building voice and multimodal AI agents.

The library provides three levels of abstraction for developers:

| Level | Approach | Use Case |
|-------|----------|----------|
| **Templates** | Pre-configured full UIs | Quick prototyping, testing, demos |
| **Connected Components** | Composable UI building blocks | Custom interfaces with integrated state |
| **Headless Components** | State management without UI | Complete control over rendering |

**Sources**: [README.md:1-167](), [package/package.json:1-143](), [CHANGELOG.md:1-112]()

## Repository Purpose

Voice UI Kit serves multiple purposes:

1. **Development Tool**: Provides a debug console (`ConsoleTemplate`) for testing and benchmarking Pipecat AI agents
2. **Component Library**: Offers reusable React components for media controls, conversation display, and audio visualization
3. **Template System**: Delivers drop-in UI templates for rapid application development
4. **Integration Layer**: Abstracts Pipecat Client SDK complexity with React hooks and context providers

The library handles WebRTC transport setup, RTVI event processing, device management, and conversation state synchronization, allowing developers to focus on application logic rather than infrastructure.

**Sources**: [README.md:8-20](), [CHANGELOG.md:1-112]()

## Monorepo Organization

Voice UI Kit is organized as a pnpm workspace monorepo with three primary workspace categories:

```mermaid
graph TB
    subgraph Root["voice-ui-kit-monorepo"]
        RootPkg["package.json<br/>workspace root"]
    end
    
    subgraph Package["Core Package"]
        PkgDir["package/"]
        PkgJson["@pipecat-ai/voice-ui-kit<br/>package.json"]
        PkgSrc["src/<br/>components, hooks, stores"]
        PkgDist["dist/<br/>ESM, CJS, CSS, types"]
    end
    
    subgraph Docs["Documentation"]
        DocsDir["docs/"]
        DocsJson["@pipecat-ai/voice-ui-kit-docs<br/>package.json"]
        DocsNext["Next.js site"]
    end
    
    subgraph Examples["Example Applications"]
        Ex1Dir["examples/01-console/<br/>ConsoleTemplate with Next.js"]
        Ex2Dir["examples/02-components/<br/>Individual components"]
        Ex3Dir["examples/03-tailwind/<br/>PipecatAppBase with styling"]
        Ex4Dir["examples/04-vite/<br/>Vite integration"]
        Ex5Dir["examples/05-themes/<br/>Custom theme implementation"]
    end
    
    RootPkg -->|"workspace:*"| PkgDir
    RootPkg -->|"workspace:*"| DocsDir
    RootPkg -->|"workspace:*"| Ex1Dir
    RootPkg -->|"workspace:*"| Ex2Dir
    RootPkg -->|"workspace:*"| Ex3Dir
    RootPkg -->|"workspace:*"| Ex4Dir
    RootPkg -->|"workspace:*"| Ex5Dir
    
    PkgDir --> PkgJson
    PkgDir --> PkgSrc
    PkgDir --> PkgDist
    
    DocsDir --> DocsJson
    DocsDir --> DocsNext
    
    DocsNext -.->|imports| PkgSrc
    Ex1Dir -.->|imports| PkgSrc
    Ex2Dir -.->|imports| PkgSrc
    Ex3Dir -.->|imports| PkgSrc
    Ex4Dir -.->|imports| PkgSrc
    Ex5Dir -.->|imports| PkgSrc
```

The workspace structure enables local development without publishing. All workspace packages reference the core library using `workspace:*` protocol, resolved by pnpm to the local `package/` directory.

**Workspace Configuration:**

- **Root workspace**: [package.json:6-10]() defines three workspace patterns: `package`, `docs`, `examples/*`
- **Core package**: [package/package.json:1-143]() contains the publishable library
- **Documentation**: [docs/]() contains Next.js documentation site
- **Examples**: Five demonstration applications in [examples/]()

**Build commands** are defined at root level:
- `pnpm build`: Builds the core package [package.json:27]()
- `pnpm dev`: Launches Ladle storybook for component development [package.json:28]()
- `pnpm dev:docs`: Starts documentation site [package.json:29]()

**Sources**: [package.json:1-31](), [CHANGELOG.md:89]()

## Package Structure

The core `@pipecat-ai/voice-ui-kit` package is organized with the following export structure:

```mermaid
graph LR
    subgraph Exports["Package Exports"]
        MainExport["index.js/index.cjs<br/>Main entry point"]
        WebGLExport["webgl.js/webgl.cjs<br/>PlasmaVisualizer"]
        StylesExport["voice-ui-kit.css<br/>Global styles"]
        ScopedExport["voice-ui-kit-scoped.css<br/>Scoped styles"]
        ThemesExport["themes/*.css<br/>Theme variants"]
        UtilsExport["utilities.css<br/>Utility classes"]
    end
    
    subgraph Source["package/src/"]
        Components["components/<br/>UI components"]
        Hooks["hooks/<br/>React hooks"]
        Stores["stores/<br/>Zustand state"]
        Lib["lib/<br/>Utilities"]
        CSS["css/<br/>Style sources"]
    end
    
    subgraph Dist["package/dist/"]
        DistJS["*.js, *.cjs<br/>Compiled modules"]
        DistDTS["*.d.ts<br/>TypeScript types"]
        DistCSS["*.css<br/>Compiled styles"]
    end
    
    Source -->|"TypeScript + Vite"| DistJS
    Source -->|"TypeScript"| DistDTS
    CSS -->|"Tailwind CSS 4 + PostCSS"| DistCSS
    
    DistJS --> MainExport
    DistJS --> WebGLExport
    DistCSS --> StylesExport
    DistCSS --> ScopedExport
    DistCSS --> ThemesExport
    DistCSS --> UtilsExport
```

**Module Exports:**

The package provides multiple entry points via [package/package.json:23-39]():

- **Main module** (`"."`) - Primary component library (ESM/CJS)
- **WebGL module** (`"./webgl"`) - Three.js visualizations (requires optional peer dep)
- **Styles** - Multiple CSS distributions:
  - `./styles` - Global styles with `.vkui` prefix
  - `./styles.scoped` - Scoped styles with `.voice-ui-kit` prefix
  - `./themes/*` - Theme variant files
  - `./utilities` - Standalone utility classes

**Distribution Formats:**

All JavaScript modules are distributed in multiple formats:
- **ES Module** (`.js`) - Modern bundlers and browsers
- **CommonJS** (`.cjs`) - Node.js environments
- **TypeScript types** (`.d.ts`) - Type definitions

**Sources**: [package/package.json:21-39](), [CHANGELOG.md:88-111]()

## Integration with Pipecat AI

Voice UI Kit is built on top of the Pipecat Client SDK and integrates with Pipecat AI backends through WebRTC transports:

```mermaid
graph TB
    subgraph App["Application Layer"]
        UserApp["Developer's React App"]
        VUIComponents["Voice UI Kit Components<br/>ConsoleTemplate, UserAudioControl, etc."]
    end
    
    subgraph VUIKit["@pipecat-ai/voice-ui-kit"]
        PAB["PipecatAppBase<br/>Client lifecycle manager"]
        Hooks["React Hooks<br/>usePipecatConnectionState<br/>usePipecatConversation"]
        Context["PipecatClientProvider<br/>React Context"]
        Store["conversationStore<br/>Zustand state"]
    end
    
    subgraph SDK["Pipecat Client SDK"]
        ClientReact["@pipecat-ai/client-react"]
        ClientJS["@pipecat-ai/client-js<br/>PipecatClient"]
    end
    
    subgraph Transport["Transport Layer"]
        SmallWebRTC["@pipecat-ai/small-webrtc-transport"]
        DailyTransport["@pipecat-ai/daily-transport"]
    end
    
    subgraph Backend["Pipecat Backend"]
        PipecatBot["Pipecat AI Bot<br/>Python backend"]
    end
    
    UserApp --> VUIComponents
    VUIComponents --> PAB
    VUIComponents --> Hooks
    
    PAB --> Context
    Hooks --> Context
    Context --> ClientReact
    
    Hooks --> Store
    
    ClientReact --> ClientJS
    
    ClientJS --> SmallWebRTC
    ClientJS --> DailyTransport
    
    SmallWebRTC -.->|WebRTC + RTVI| PipecatBot
    DailyTransport -.->|WebRTC + RTVI| PipecatBot
    
    PipecatBot -.->|RTVI Events| ClientJS
```

**Dependency Chain:**

Voice UI Kit requires the following peer dependencies [package/package.json:47-56]():

| Package | Version | Status | Purpose |
|---------|---------|--------|---------|
| `@pipecat-ai/client-js` | >=1.4.0 | Required | Core Pipecat client |
| `@pipecat-ai/client-react` | >=1.1.0 | Required | React integration hooks |
| `@pipecat-ai/small-webrtc-transport` | >=1.3.0 | Optional | Lightweight WebRTC |
| `@pipecat-ai/daily-transport` | >=1.2.1 | Optional | Daily.co integration |
| `@daily-co/daily-js` | >=0.84.0 | Required | Daily.co SDK |
| `react` / `react-dom` | >=16.8.0 | Required | React framework |
| `three` | >=0.140.0 | Optional | WebGL visualizations |

One transport package (`small-webrtc-transport` or `daily-transport`) must be installed. The choice determines the WebRTC implementation used for connecting to Pipecat backends.

**Sources**: [package/package.json:47-81](), [README.md:26-36]()

## Integration Approaches

Developers can integrate Voice UI Kit at three different abstraction levels, providing flexibility based on project requirements:

### 1. Template-Based Integration

Uses pre-configured template components like `ConsoleTemplate` or `WidgetTemplate`. Suitable for prototyping, testing, and demos. See [Templates](#4.1).

**Example structure:**
```
App → ThemeProvider → ConsoleTemplate
```

The template handles all client setup, state management, and component composition internally.

**Sources**: [README.md:76-103](), [examples/01-console/README.md:1-44]()

### 2. Component-Based Integration

Uses `PipecatAppBase` to manage client lifecycle while composing custom UIs from individual components like `UserAudioControl`, `Conversation`, `VoiceVisualizer`. See [PipecatAppBase](#4.2).

**Example structure:**
```
App → PipecatAppBase → {
  UserAudioControl,
  VoiceVisualizer,
  ConnectButton
}
```

The render prop pattern provides `handleConnect`, `handleDisconnect`, and `client` to child components.

**Sources**: [README.md:106-155](), [examples/03-tailwind/README.md:1-50]()

### 3. Direct Client Integration

Uses Pipecat Client SDK directly with headless components that accept state as props. Provides maximum control for advanced use cases. See [State Management](#3.2).

**Example structure:**
```
App → PipecatClient → custom state management → headless components
```

Components like `UserAudioComponent`, `TextInputComponent` accept connection state and handlers as props.

**Sources**: [examples/02-components/README.md:1-50](), [CHANGELOG.md:99-105]()

## Build and Distribution

The package uses TypeScript, Vite, and Tailwind CSS 4 for compilation and bundling:

```mermaid
graph LR
    subgraph Sources
        TS["TypeScript files<br/>package/src/**/*.ts(x)"]
        CSS_["CSS files<br/>package/src/css/**/*.css"]
    end
    
    subgraph BuildTools["Build Tools"]
        TSC["TypeScript Compiler<br/>Type checking + .d.ts"]
        Vite["Vite + tsup<br/>Module bundling"]
        TW["Tailwind CSS 4<br/>@tailwindcss/vite"]
        PostCSS["PostCSS<br/>Scoping + prefixing"]
    end
    
    subgraph Outputs
        ESM["dist/index.js"]
        CJS["dist/index.cjs"]
        WebGL["dist/webgl.js"]
        Types["dist/*.d.ts"]
        CSS["dist/voice-ui-kit.css"]
        ScopedCSS["dist/voice-ui-kit-scoped.css"]
        ThemeCSS["dist/themes/*.css"]
        Utils["dist/utilities.css"]
    end
    
    TS --> TSC
    TS --> Vite
    
    TSC --> Types
    Vite --> ESM
    Vite --> CJS
    Vite --> WebGL
    
    CSS_ --> TW
    TW --> PostCSS
    PostCSS --> CSS
    PostCSS --> ScopedCSS
    PostCSS --> ThemeCSS
    PostCSS --> Utils
```

**Build Scripts:**

The package uses `tsup` for module compilation [package/package.json:83]() and a custom CSS build script [package/package.json:85](). The build produces:

- **JavaScript modules**: ESM and CJS formats for different environments
- **TypeScript types**: Complete type definitions for all exports
- **CSS variants**: Global, scoped, themed, and utility stylesheets
- **WebGL module**: Separate entry point for Three.js dependencies

For detailed build configuration and CI/CD pipeline information, see [Build & Deploy](#8).

**Sources**: [package/package.json:82-89](), [CHANGELOG.md:89-111]()

## Example Applications

The repository includes five example applications demonstrating different integration patterns:

| Example | Description | Key Features |
|---------|-------------|--------------|
| [01-console](examples/01-console/) | Full console UI | `ConsoleTemplate`, Next.js, audio-only |
| [02-components](examples/02-components/) | Component composition | Direct client, `PlasmaVisualizer`, `TranscriptOverlay` |
| [03-tailwind](examples/03-tailwind/) | PipecatAppBase pattern | `PipecatAppBase`, custom styling, gradients |
| [04-vite](examples/04-vite/) | Vite integration | Vite build tool, card-based layout |
| [05-themes](examples/05-themes/) | Custom theming | Terminal theme, VT323 font, event stream |

Each example is a complete, runnable application that can be used as a starting point for development. All examples follow the same setup pattern:

1. Build the core package: `pnpm build` from repository root
2. Navigate to example directory: `cd examples/XX-name`
3. Install dependencies: `pnpm install`
4. Start development server: `pnpm dev`

For detailed walkthroughs of each example, see [Examples](#7).

**Sources**: [README.md:158-167](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the workspace organization of the voice-ui-kit monorepo, including the directory layout, workspace dependencies, and how the different packages are configured to work together during development and distribution.

For information about the specific contents and exports of the main package, see [Package Overview](#1.2). For details on building and publishing the monorepo, see [Build & Deploy](#8).

---

## Workspace Organization

The repository is organized as a pnpm monorepo with three primary workspace categories: the core library, documentation, and example applications. The workspace configuration is defined in [package.json:6-10]().

```mermaid
graph TB
    Root["Root Workspace<br/>voice-ui-kit-monorepo"]
    
    subgraph CoreLib["Core Library"]
        Pkg["package/<br/>@pipecat-ai/voice-ui-kit"]
    end
    
    subgraph Docs["Documentation"]
        DocsSite["docs/<br/>@pipecat-ai/voice-ui-kit-docs"]
    end
    
    subgraph Examples["Example Applications"]
        Ex1["examples/01-console"]
        Ex2["examples/02-components"]
        Ex3["examples/03-tailwind"]
        Ex4["examples/04-vite"]
        Ex5["examples/05-themes"]
    end
    
    Root -->|"workspaces: ['package']"| Pkg
    Root -->|"workspaces: ['docs']"| DocsSite
    Root -->|"workspaces: ['examples/*']"| Ex1
    Root -->|"workspaces: ['examples/*']"| Ex2
    Root -->|"workspaces: ['examples/*']"| Ex3
    Root -->|"workspaces: ['examples/*']"| Ex4
    Root -->|"workspaces: ['examples/*']"| Ex5
    
    DocsSite -.->|"workspace:*"| Pkg
    Ex1 -.->|"workspace:*"| Pkg
    Ex2 -.->|"workspace:*"| Pkg
    Ex3 -.->|"workspace:*"| Pkg
    Ex4 -.->|"workspace:*"| Pkg
    Ex5 -.->|"workspace:*"| Pkg
```

**Workspace Configuration Overview**

| Workspace Path | Package Name | Type | Private | Purpose |
|---|---|---|---|---|
| `.` | `voice-ui-kit-monorepo` | Root | Yes | Orchestrates builds and shared dependencies |
| `package/` | `@pipecat-ai/voice-ui-kit` | Library | No | Publishable React component library |
| `docs/` | `@pipecat-ai/voice-ui-kit-docs` | Application | Yes | Next.js documentation site with live examples |
| `examples/01-console` | `01-console` | Application | Yes | Full template example using Next.js |
| `examples/02-components` | `02-components` | Application | Yes | Component composition example |
| `examples/03-tailwind` | `03-tailwind` | Application | Yes | Custom styling demonstration |
| `examples/04-vite` | `04-vite` | Application | Yes | Vite integration example |
| `examples/05-themes` | `05-themes` | Application | Yes | Custom theming example |

**Sources:** [package.json:1-31](), [pnpm-lock.yaml:7-45]()

---

## Root Workspace

The root workspace serves as the monorepo orchestrator and provides shared dependencies that are hoisted to all child workspaces. It is configured with `"private": true` to prevent accidental publication.

### Workspace Declaration

The `workspaces` field uses pnpm's workspace protocol to declare which directories are part of the monorepo:

```json
"workspaces": [
  "package",
  "docs", 
  "examples/*"
]
```

The wildcard pattern `examples/*` automatically includes all subdirectories within the `examples/` directory as separate workspaces.

**Sources:** [package.json:6-10]()

### Shared Dependencies

The root workspace declares common dependencies that are hoisted and shared across all workspaces to reduce duplication:

| Dependency | Version | Used By |
|---|---|---|
| `react` | ^19.2.1 | All workspaces |
| `react-dom` | ^19.2.1 | All workspaces |
| `@pipecat-ai/client-js` | ^1.4.0 | Core package, docs |
| `@pipecat-ai/client-react` | ^1.1.0 | Core package, docs |
| `@daily-co/daily-js` | ^0.84.0 | Core package (peer dependency) |
| `tailwindcss` | ^4.1.13 | Build tooling |

**Sources:** [package.json:11-18]()

### Root Scripts

The root workspace provides convenience scripts that target specific workspaces using pnpm's `--filter` flag:

```bash
pnpm build      # Builds @pipecat-ai/voice-ui-kit
pnpm dev        # Runs development mode for @pipecat-ai/voice-ui-kit
pnpm dev:docs   # Runs documentation site in development
```

**Sources:** [package.json:26-30]()

---

## Core Library Workspace

The `package/` directory contains the publishable `@pipecat-ai/voice-ui-kit` library. This is the only workspace that is published to npm and has `"private": false` in its configuration.

```mermaid
graph LR
    PkgRoot["package/"]
    
    subgraph Structure["Directory Structure"]
        Src["src/<br/>Source code"]
        Dist["dist/<br/>Build output"]
        PkgJson["package.json<br/>Package metadata"]
    end
    
    PkgRoot --> Src
    PkgRoot --> Dist
    PkgRoot --> PkgJson
    
    Src --> Components["components/"]
    Src --> Hooks["hooks/"]
    Src --> Stores["stores/"]
    Src --> Lib["lib/"]
    Src --> Styles["styles/"]
```

The core library workspace is responsible for:

- Building distributable library artifacts (ESM, CJS, WebGL modules)
- Generating TypeScript type definitions
- Processing and bundling CSS (global, scoped, theme variants)
- Exporting React components, hooks, and utilities

**Sources:** [package.json:27](), [pnpm-lock.yaml:355-492]()

---

## Documentation Workspace

The `docs/` workspace contains a Next.js application that serves as the official documentation site. It demonstrates components with live, interactive examples.

### Documentation Dependencies

The documentation site uses the local core library via workspace protocol:

```json
"@pipecat-ai/voice-ui-kit": "workspace:*"
```

This dependency declaration in [docs/package.json:14]() creates a symbolic link to the `package/` workspace during `pnpm install`, enabling real-time updates without republishing.

### Documentation-Specific Packages

| Dependency | Purpose |
|---|---|
| `fumadocs-core`, `fumadocs-mdx`, `fumadocs-ui` | MDX-based documentation framework |
| `@codesandbox/sandpack-react` | Live code editor and preview |
| `react-live` | Interactive code examples |
| `@pipecat-ai/small-webrtc-transport` | Transport for live demos |
| `shiki` | Syntax highlighting |

**Sources:** [docs/package.json:1-36](), [pnpm-lock.yaml:46-111]()

---

## Example Application Workspaces

The five example applications demonstrate different integration patterns and use cases for the voice-ui-kit library. Each example is a standalone application that references the core library via workspace protocol.

### Example Workspace Patterns

```mermaid
graph TB
    subgraph Ex1Pattern["01-console Pattern"]
        Ex1App["Next.js Application"]
        Ex1Dep["workspace:* dependency"]
        Ex1Simple["Minimal dependencies<br/>Focus on template usage"]
    end
    
    subgraph Ex2Pattern["02-components Pattern"]
        Ex2App["Next.js Application"]
        Ex2Dep["workspace:* dependency"]
        Ex2Extra["+ lucide-react<br/>+ tw-animate-css<br/>+ tailwindcss"]
    end
    
    subgraph Ex4Pattern["04-vite Pattern"]
        Ex4App["Vite Application"]
        Ex4Dep["workspace:* dependency"]
        Ex4Build["Alternative build tool"]
    end
    
    subgraph Ex5Pattern["05-themes Pattern"]
        Ex5App["Vite Application"]
        Ex5Dep["workspace:* dependency"]
        Ex5Theme["+ @fontsource/vt323<br/>+ @tailwindcss/vite<br/>Custom theming"]
    end
```

### Example Workspace Details

| Example | Framework | Key Dependencies | Purpose |
|---|---|---|---|
| `01-console` | Next.js 15.3.6 | Voice UI Kit only | Template demonstration with minimal setup |
| `02-components` | Next.js 15.3.6 | + lucide-react, tw-animate-css | Component composition without templates |
| `03-tailwind` | Next.js 15.3.6 | + tailwindcss 4, lucide-react | Advanced styling with Tailwind utilities |
| `04-vite` | Vite 7.0.4 | Voice UI Kit only | Vite build tool integration |
| `05-themes` | Vite 7.0.4 | + @fontsource/vt323, @tailwindcss/vite | Custom theme implementation |

**Sources:** [examples/01-console/package.json:1-26](), [examples/02-components/package.json:1-30](), [examples/03-tailwind/package.json:1-30](), [examples/04-vite/package.json:1-30](), [examples/05-themes/package.json:1-35]()

### Workspace Protocol References

All example applications reference the core library using the workspace protocol:

```json
"@pipecat-ai/voice-ui-kit": "workspace:*"
```

This configuration appears in each example's `package.json`:
- [examples/01-console/package.json:12]()
- [examples/02-components/package.json:12]()
- [examples/03-tailwind/package.json:12]()
- [examples/04-vite/package.json:15]()
- [examples/05-themes/package.json:14]()

The `workspace:*` protocol instructs pnpm to create a symbolic link to the local `package/` workspace, ensuring examples always use the latest local version during development.

**Sources:** [pnpm-lock.yaml:113-353]()

---

## Workspace Dependency Resolution

The pnpm lockfile demonstrates how workspace dependencies are resolved during installation.

```mermaid
graph TB
    subgraph PnpmLock["pnpm-lock.yaml Resolution"]
        Importers["importers:<br/>Workspace sections"]
        
        subgraph DocsImport["docs:"]
            DocsVUIK["@pipecat-ai/voice-ui-kit:<br/>specifier: workspace:*<br/>version: link:../package"]
        end
        
        subgraph Ex1Import["examples/01-console:"]
            Ex1VUIK["@pipecat-ai/voice-ui-kit:<br/>specifier: workspace:*<br/>version: link:../../package"]
        end
        
        Importers --> DocsImport
        Importers --> Ex1Import
    end
```

### Resolution Examples

From [pnpm-lock.yaml:54-56]():
```yaml
'@pipecat-ai/voice-ui-kit':
  specifier: workspace:*
  version: link:../package
```

From [pnpm-lock.yaml:115-117]():
```yaml
'@pipecat-ai/voice-ui-kit':
  specifier: workspace:*
  version: link:../../package
```

The `link:` prefix indicates a symbolic link, with the relative path adjusted based on each workspace's location in the directory hierarchy.

**Sources:** [pnpm-lock.yaml:1-353]()

---

## Development Workflow

The monorepo structure enables efficient local development without requiring npm publication.

### Local Development Flow

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Root as Root Workspace
    participant Pkg as package/
    participant Docs as docs/
    participant Ex as examples/
    
    Dev->>Root: pnpm install
    Root->>Root: Hoist shared dependencies
    Root->>Pkg: Create symlink
    Root->>Docs: Link workspace:* → package/
    Root->>Ex: Link workspace:* → package/
    
    Dev->>Pkg: Make code changes
    Pkg->>Pkg: TypeScript compilation
    Pkg->>Docs: Changes visible via symlink
    Pkg->>Ex: Changes visible via symlink
    
    Dev->>Docs: pnpm dev:docs
    Docs->>Pkg: Import from symlinked package
    Docs->>Docs: Hot reload with changes
```

### Build Commands

| Command | Target | Action |
|---|---|---|
| `pnpm build` | `package/` | Builds the core library (ESM, CJS, CSS) |
| `pnpm dev` | `package/` | Runs Vite dev server for library development |
| `pnpm dev:docs` | `docs/` | Starts Next.js documentation site |

When developing locally:
1. Changes to `package/src` are immediately visible to all workspaces via symlinks
2. No build step required for docs/examples to see source changes
3. TypeScript compilation provides type checking across workspace boundaries

**Sources:** [package.json:26-30]()

---

## Package Manager Configuration

The monorepo uses pnpm with specific configuration for workspace management.

### pnpm-workspace.yaml

While not shown in the provided files, pnpm reads the workspace configuration from [package.json:6-10]() and automatically resolves workspace protocols.

### Lockfile Settings

From [pnpm-lock.yaml:3-5]():
```yaml
settings:
  autoInstallPeers: true
  excludeLinksFromLockfile: false
```

- `autoInstallPeers: true` - Automatically installs peer dependencies
- `excludeLinksFromLockfile: false` - Includes workspace link information in lockfile

**Sources:** [pnpm-lock.yaml:1-5]()

---

## Workspace Isolation

Each workspace maintains its own `package.json` with independent versioning and scripts, while sharing the root lockfile for consistent dependency resolution.

### Workspace Independence

```mermaid
graph TB
    subgraph Shared["Shared via Root"]
        React["react@19.2.1"]
        Pipecat["@pipecat-ai/client-js@1.4.0"]
        Tailwind["tailwindcss@4.1.13"]
    end
    
    subgraph PackageLocal["package/ Local"]
        RadixUI["@radix-ui/*"]
        Zustand["zustand"]
        ChartJS["chart.js"]
    end
    
    subgraph DocsLocal["docs/ Local"]
        Fumadocs["fumadocs-*"]
        Sandpack["@codesandbox/sandpack-react"]
        Shiki["shiki"]
    end
    
    subgraph ExampleLocal["examples/XX Local"]
        LucideReact["lucide-react"]
        TWAnimate["tw-animate-css"]
        Fontsource["@fontsource/vt323"]
    end
```

Each workspace can:
- Define its own dependencies without affecting others
- Use different versions of non-shared packages
- Maintain separate build configurations
- Run independent scripts

**Sources:** [package.json:11-18](), [docs/package.json:11-26](), [examples/02-components/package.json:11-18]()

---

# Page: Package Overview

# Package Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [package/package.json](package/package.json)

</details>



This document describes the `@pipecat-ai/voice-ui-kit` npm package, including its module structure, export patterns, distribution formats, and dependencies. For information about the monorepo workspace structure, see [Monorepo Structure](#1.1). For installation instructions and peer dependencies, see [Installation](#2.1).

## Package Identity

The `@pipecat-ai/voice-ui-kit` package is distributed as a scoped npm package under the `@pipecat-ai` organization. The package follows semantic versioning and is currently at version `0.6.0`.

| Property | Value |
|----------|-------|
| Package Name | `@pipecat-ai/voice-ui-kit` |
| Current Version | `0.6.0` |
| License | BSD-2-Clause |
| Repository | `github:pipecat-ai/voice-ui-kit` |
| Node Requirement | `>=18` |
| Package Manager | `pnpm@10.14.0` |

**Sources**: [package/package.json:1-10](), [package/package.json:139-142]()

## Module Exports

The package provides multiple export paths to support different use cases. All exports are available in both ESM and CommonJS formats where applicable.

### Export Map Structure

```mermaid
graph TB
    Package["@pipecat-ai/voice-ui-kit"]
    
    subgraph "Main Exports"
        MainJS["index.js<br/>(ESM)"]
        MainCJS["index.cjs<br/>(CommonJS)"]
        MainTypes["index.d.ts<br/>(TypeScript)"]
    end
    
    subgraph "WebGL Module"
        WebGLJS["webgl.js<br/>(ESM)"]
        WebGLCJS["webgl.cjs<br/>(CommonJS)"]
        WebGLTypes["webgl.d.ts<br/>(TypeScript)"]
    end
    
    subgraph "Style Exports"
        GlobalCSS["voice-ui-kit.css<br/>(Global Styles)"]
        ScopedCSS["voice-ui-kit-scoped.css<br/>(Scoped Styles)"]
        ThemeCSS["themes/*.css<br/>(Theme Files)"]
        UtilCSS["utilities.css<br/>(Utility Classes)"]
    end
    
    Package -->|"import '@pipecat-ai/voice-ui-kit'"| MainJS
    Package -->|"require('@pipecat-ai/voice-ui-kit')"| MainCJS
    Package -->|"types"| MainTypes
    
    Package -->|"import '@pipecat-ai/voice-ui-kit/webgl'"| WebGLJS
    Package -->|"require('@pipecat-ai/voice-ui-kit/webgl')"| WebGLCJS
    Package -->|"types"| WebGLTypes
    
    Package -->|"import '@pipecat-ai/voice-ui-kit/styles'"| GlobalCSS
    Package -->|"import '@pipecat-ai/voice-ui-kit/styles.scoped'"| ScopedCSS
    Package -->|"import '@pipecat-ai/voice-ui-kit/themes/*'"| ThemeCSS
    Package -->|"import '@pipecat-ai/voice-ui-kit/utilities'"| UtilCSS
```

**Sources**: [package/package.json:21-40]()

### Main Module Export

The primary export path (`"."`) provides access to all core components, hooks, templates, and utilities.

| Import Path | Format | File | Description |
|------------|--------|------|-------------|
| `@pipecat-ai/voice-ui-kit` | ESM | `dist/index.js` | Main JavaScript module |
| `@pipecat-ai/voice-ui-kit` | CJS | `dist/index.cjs` | CommonJS compatibility |
| `@pipecat-ai/voice-ui-kit` | Types | `dist/index.d.ts` | TypeScript definitions |

**Sources**: [package/package.json:24-28]()

### WebGL Module Export

The WebGL export path (`"./webgl"`) contains advanced visualization components that require the `three` peer dependency. This is separated to allow tree-shaking and avoid unnecessary dependencies for applications that don't use WebGL visualizers.

| Import Path | Format | File | Description |
|------------|--------|------|-------------|
| `@pipecat-ai/voice-ui-kit/webgl` | ESM | `dist/webgl.js` | WebGL components module |
| `@pipecat-ai/voice-ui-kit/webgl` | CJS | `dist/webgl.cjs` | CommonJS compatibility |
| `@pipecat-ai/voice-ui-kit/webgl` | Types | `dist/webgl.d.ts` | TypeScript definitions |

Example usage:
```typescript
import { PlasmaVisualizer } from '@pipecat-ai/voice-ui-kit/webgl';
```

**Sources**: [package/package.json:29-33]()

### Style Exports

The package provides multiple style export strategies to accommodate different integration requirements.

| Import Path | File | Description |
|------------|------|-------------|
| `@pipecat-ai/voice-ui-kit/styles` | `dist/voice-ui-kit.css` | Global styles without scoping |
| `@pipecat-ai/voice-ui-kit/styles.scoped` | `dist/voice-ui-kit-scoped.css` | Scoped styles with prefix |
| `@pipecat-ai/voice-ui-kit/themes/*` | `dist/themes/*.css` | Individual theme files |
| `@pipecat-ai/voice-ui-kit/utilities` | `dist/utilities.css` | Tailwind utility classes |

Example usage:
```typescript
// In your application entry point
import '@pipecat-ai/voice-ui-kit/styles';

// Or for style isolation
import '@pipecat-ai/voice-ui-kit/styles.scoped';

// For custom themes
import '@pipecat-ai/voice-ui-kit/themes/dark';
```

**Sources**: [package/package.json:34-39](), [CHANGELOG.md:87-88]()

## Distribution Formats

### Module Format Support

```mermaid
graph LR
    subgraph "Source Code"
        TS["TypeScript Source<br/>package/src/"]
    end
    
    subgraph "Build Process"
        TSC["TypeScript Compiler<br/>(tsc)"]
        TSUP["tsup Bundler<br/>(Vite-based)"]
        TW["Tailwind CSS 4<br/>(@tailwindcss/vite)"]
        PostCSS["PostCSS<br/>(Scoping & Prefixing)"]
    end
    
    subgraph "Distribution Outputs"
        ESM["ESM Modules<br/>dist/*.js"]
        CJS["CommonJS Modules<br/>dist/*.cjs"]
        Types["TypeScript Declarations<br/>dist/*.d.ts"]
        CSS["CSS Files<br/>dist/*.css"]
    end
    
    TS --> TSC
    TS --> TSUP
    TS --> TW
    
    TSC --> Types
    TSUP --> ESM
    TSUP --> CJS
    TW --> CSS
    CSS --> PostCSS
    PostCSS --> CSS
```

**Sources**: [package/package.json:82-86]()

### JavaScript Output Formats

The package supports both modern and legacy module systems:

- **ESM (ES Modules)**: Default format for modern bundlers and Node.js `"type": "module"` projects. Files have `.js` extension.
- **CommonJS**: Compatibility format for older Node.js projects and bundlers. Files have `.cjs` extension.

Both formats are generated from the same TypeScript source using `tsup`, ensuring consistent behavior across module systems.

**Sources**: [package/package.json:21-33](), [package/package.json:4]()

### TypeScript Support

The package includes comprehensive TypeScript definitions:

- **Type Declarations**: All exports include corresponding `.d.ts` files
- **Type-Only Exports**: Component props, hook return types, and utility types are fully typed
- **Type Safety**: Strict null checks and type inference for all public APIs

The `types` field in package.json points to `dist/index.d.ts` as the main type declaration file, with additional type files for the WebGL module.

**Sources**: [package/package.json:22](), [package/package.json:24-33]()

## Dependency Structure

### Peer Dependencies

The package declares several peer dependencies that must be installed by the consuming application. These are categorized into required and optional dependencies.

```mermaid
graph TB
    Package["@pipecat-ai/voice-ui-kit"]
    
    subgraph "Required Peer Dependencies"
        ClientJS["@pipecat-ai/client-js<br/>>=1.4.0"]
        ClientReact["@pipecat-ai/client-react<br/>>=1.1.0"]
        DailyJS["@daily-co/daily-js<br/>>=0.84.0"]
        React["react<br/>>=16.8.0"]
        ReactDOM["react-dom<br/>>=16.8.0"]
    end
    
    subgraph "Optional Peer Dependencies"
        DailyTransport["@pipecat-ai/daily-transport<br/>>=1.2.1"]
        WebRTCTransport["@pipecat-ai/small-webrtc-transport<br/>>=1.3.0"]
        Three["three<br/>>=0.140.0"]
    end
    
    Package -->|"required"| ClientJS
    Package -->|"required"| ClientReact
    Package -->|"required"| DailyJS
    Package -->|"required"| React
    Package -->|"required"| ReactDOM
    
    Package -.->|"optional"| DailyTransport
    Package -.->|"optional"| WebRTCTransport
    Package -.->|"optional"| Three
    
    ClientJS --> WebRTCTransport
    ClientJS --> DailyTransport
    Three --> Package
```

#### Required Peer Dependencies

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `@pipecat-ai/client-js` | `>=1.4.0` | Core Pipecat client SDK |
| `@pipecat-ai/client-react` | `>=1.1.0` | React integration for Pipecat |
| `@daily-co/daily-js` | `>=0.84.0` | WebRTC infrastructure |
| `react` | `>=16.8.0` | React framework (hooks support) |
| `react-dom` | `>=16.8.0` | React DOM renderer |

**Sources**: [package/package.json:47-55](), [package/package.json:58-68]()

#### Optional Peer Dependencies

| Package | Minimum Version | Purpose | Usage |
|---------|----------------|---------|-------|
| `@pipecat-ai/daily-transport` | `>=1.2.1` | Daily.co transport layer | Required only if using Daily.co |
| `@pipecat-ai/small-webrtc-transport` | `>=1.3.0` | Lightweight WebRTC transport | Required only if using SmallWebRTC |
| `three` | `>=0.140.0` | WebGL library | Required only for `PlasmaVisualizer` |

The optional dependencies are marked with `"optional": true` in the `peerDependenciesMeta` field, allowing applications to install only the transport layers they need.

**Sources**: [package/package.json:70-80]()

### Direct Dependencies

The package includes several direct dependencies that are bundled with the distribution:

**UI Framework Dependencies:**
- `@radix-ui/*` packages for accessible UI primitives
- `lucide-react` for icon components
- `react-resizable-panels` for layout management

**State Management:**
- `zustand` for conversation store

**Styling Utilities:**
- `clsx` and `tailwind-merge` for conditional class composition
- `class-variance-authority` for component variants

**Visualization:**
- `chart.js` and `react-chartjs-2` for data visualization
- WebGL visualizers use the optional `three` peer dependency

**Sources**: [package/package.json:90-108]()

## Build Outputs

The package distribution includes multiple output files organized in the `dist/` directory:

### File Structure

```mermaid
graph TB
    Dist["dist/"]
    
    subgraph "JavaScript Modules"
        IndexJS["index.js<br/>(Main ESM)"]
        IndexCJS["index.cjs<br/>(Main CJS)"]
        WebGLJS["webgl.js<br/>(WebGL ESM)"]
        WebGLCJS["webgl.cjs<br/>(WebGL CJS)"]
    end
    
    subgraph "TypeScript Definitions"
        IndexDTS["index.d.ts"]
        WebGLDTS["webgl.d.ts"]
        OtherDTS["*.d.ts<br/>(Supporting types)"]
    end
    
    subgraph "Stylesheets"
        GlobalCSS["voice-ui-kit.css"]
        ScopedCSS["voice-ui-kit-scoped.css"]
        UtilCSS["utilities.css"]
        ThemesDir["themes/<br/>(Theme variants)"]
    end
    
    Dist --> IndexJS
    Dist --> IndexCJS
    Dist --> WebGLJS
    Dist --> WebGLCJS
    
    Dist --> IndexDTS
    Dist --> WebGLDTS
    Dist --> OtherDTS
    
    Dist --> GlobalCSS
    Dist --> ScopedCSS
    Dist --> UtilCSS
    Dist --> ThemesDir
```

### Included Distribution Files

The `files` field in package.json specifies which files are included in the npm package:

| Path | Description |
|------|-------------|
| `dist/` | All compiled outputs (JS, CSS, types) |
| `README.md` | Package documentation |
| `CHANGELOG.md` | Version history and changes |
| `LICENSE` | BSD-2-Clause license |

**Sources**: [package/package.json:41-46]()

### CSS Build Pipeline

The CSS build process generates multiple output variants:

1. **Global Styles** (`voice-ui-kit.css`): Unscoped styles for standard usage
2. **Scoped Styles** (`voice-ui-kit-scoped.css`): Prefixed styles for style isolation
3. **Theme Files** (`themes/*.css`): Individual theme stylesheets
4. **Utilities** (`utilities.css`): Tailwind utility classes for custom styling

The CSS is processed through:
- Tailwind CSS 4 via `@tailwindcss/vite` plugin
- PostCSS with `postcss-prefix-selector` and `postcss-prefixwrap` for scoping

**Sources**: [package/package.json:85](), [CHANGELOG.md:108]()

## Package Metadata

### Authorship and Attribution

| Field | Value |
|-------|-------|
| Author | Daily (https://daily.co) |
| Contributors | Christian Stuff (Regaddi), Jon Taylor (jptaylor) |
| License | BSD-2-Clause |
| Repository | github:pipecat-ai/voice-ui-kit |

**Sources**: [package/package.json:6-19]()

### Version Management

The package follows semantic versioning with the following version tag strategy:

- **`latest` tag**: Stable releases (e.g., `0.6.0`)
- **`dev` tag**: Release candidates and pre-releases (e.g., `0.6.0-rc.1`)

The current version (`0.6.0`) is the last release before `1.0.0`, which will introduce breaking changes including the addition of a component registry via ShadCN.

**Sources**: [CHANGELOG.md:1-8]()

---

**Related Pages:**
- For workspace structure and monorepo organization, see [Monorepo Structure](#1.1)
- For installation and setup instructions, see [Installation](#2.1)
- For styling integration details, see [Tailwind Integration](#6.3)
- For component architecture, see [Core Components](#4)

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



This guide covers the initial setup and first steps for using the `@pipecat-ai/voice-ui-kit` library to build React applications with voice AI capabilities. You'll learn how to install the library, configure basic dependencies, and create your first voice AI interface using the built-in components.

For detailed information about the library's architecture and design patterns, see [Architecture](#3). For comprehensive documentation of individual components, see [Core Components](#4).

## Prerequisites

Before getting started with the voice UI kit, ensure your development environment meets these requirements:

| Requirement | Version | Purpose |
|-------------|---------|---------|
| Node.js | 16+ | Runtime environment |
| React | 16.8+ or 17+ or 18+ | UI framework |
| React DOM | 16.8+ or 17+ or 18+ | DOM rendering |
| Three.js | 0.140.0+ (optional) | WebGL visualizers |

The library is designed to work with modern React applications and requires React Hooks support (React 16.8+).

Sources: [package.json:27-35]()

## Installation

### Core Library Installation

Install the voice UI kit package using your preferred package manager:

```bash
npm install @pipecat-ai/voice-ui-kit
```

```bash
# Alternative: using yarn
yarn add @pipecat-ai/voice-ui-kit

# Alternative: using pnpm  
pnpm add @pipecat-ai/voice-ui-kit
```

### Optional Dependencies

Install recommended fonts for the default theme styling:

```bash
npm install @fontsource-variable/geist @fontsource-variable/geist-mono
```

For WebGL-based visualizers, install Three.js if not already present:

```bash
npm install three
```

Sources: [README.md:24-34](), [package.json:27-35]()

## Package Structure and Exports

The voice UI kit provides multiple export paths for different use cases:

```mermaid
graph TB
    Package["@pipecat-ai/voice-ui-kit"]
    MainExport["Main Export (.)"]
    WebGLExport["WebGL Export (./webgl)"]
    StylesExport["Styles Export (./styles)"]
    
    MainExport --> CoreComponents["Core Components"]
    MainExport --> Templates["Templates"]
    MainExport --> Themes["Theme System"]
    
    WebGLExport --> Visualizers["WebGL Visualizers"]
    WebGLExport --> ThreeJS["Three.js Integration"]
    
    StylesExport --> CSS["voice-ui-kit.css"]
    StylesExport --> TailwindVars["Tailwind Variables"]
    
    Package --> MainExport
    Package --> WebGLExport  
    Package --> StylesExport
```

### Import Patterns

The library supports both named imports and modular imports:

```typescript
// Core components and templates
import { ConsoleTemplate, ThemeProvider } from "@pipecat-ai/voice-ui-kit";

// WebGL visualizers (requires Three.js)
import { VisualizerComponent } from "@pipecat-ai/voice-ui-kit/webgl";

// Styles import
import "@pipecat-ai/voice-ui-kit/styles.css";
```

Sources: [package.json:8-21]()

## Basic Setup

### Step 1: Style Configuration

Import the required stylesheets in your application entry point:

```typescript
// Optional: Import recommended fonts
import "@fontsource-variable/geist";
import "@fontsource-variable/geist-mono";

// Required: Import voice UI kit styles
import "@pipecat-ai/voice-ui-kit/styles.css";
```

### Step 2: Theme Provider Setup

Wrap your application or component tree with the `ThemeProvider`:

```typescript
import { ThemeProvider } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <ThemeProvider>
      {/* Your application content */}
    </ThemeProvider>
  );
}
```

### Step 3: Basic Component Usage

The simplest way to get started is using the `ConsoleTemplate` component:

```mermaid
graph LR
    App["App Component"]
    Provider["ThemeProvider"]
    Container["Full-screen Container"]
    Template["ConsoleTemplate"]
    Connect["onConnect Handler"]
    
    App --> Provider
    Provider --> Container
    Container --> Template
    Template --> Connect
    Connect --> BotService["Bot Service API"]
```

Sources: [examples/01-console/src/app/page.tsx:1-39](), [README.md:38-62]()

## First Voice AI Application

Here's a complete minimal example that demonstrates connecting to a Pipecat bot service:

```typescript
"use client";

import { ConsoleTemplate, ThemeProvider } from "@pipecat-ai/voice-ui-kit";
import "@pipecat-ai/voice-ui-kit/styles.css";

export default function VoiceApp() {
  return (
    <ThemeProvider>
      <div className="w-full h-dvh bg-background">
        <ConsoleTemplate
          transportType="daily"
          onConnect={async () => {
            // Connect to your Pipecat bot service
            const response = await fetch("/api/connect", {
              method: "POST",
              body: JSON.stringify({
                createDailyRoom: true,
              }),
            });
            
            if (!response.ok) {
              throw new Error("Failed to connect to Pipecat");
            }
            
            const data = await response.json();
            if (data.error) {
              throw new Error(data.error);
            }

            return new Response(
              JSON.stringify({
                room_url: data.dailyRoom,
                token: data.dailyToken,
              }),
              { status: 200 }
            );
          }}
        />
      </div>
    </ThemeProvider>
  );
}
```

### Component Integration Flow

```mermaid
sequenceDiagram
    participant User
    participant ConsoleTemplate
    participant onConnect
    participant BotAPI as "/api/connect"
    participant PipecatService as "Pipecat Bot Service"
    
    User->>ConsoleTemplate: "Click Connect"
    ConsoleTemplate->>onConnect: "Execute connection handler"
    onConnect->>BotAPI: "POST /api/connect"
    BotAPI->>PipecatService: "Create bot session"
    PipecatService-->>BotAPI: "Return room URL + token"
    BotAPI-->>onConnect: "Return connection data"
    onConnect-->>ConsoleTemplate: "Return Response object"
    ConsoleTemplate-->>User: "Establish voice connection"
```

Sources: [examples/01-console/src/app/page.tsx:7-39]()

## Core Dependencies and Integration

The voice UI kit integrates with several key libraries to provide voice AI functionality:

| Dependency | Purpose | Integration Point |
|------------|---------|-------------------|
| `@pipecat-ai/client-js` | Core RTVI client | Real-time voice interaction |
| `@pipecat-ai/client-react` | React hooks for RTVI | State management |
| `@pipecat-ai/daily-transport` | Daily.co integration | WebRTC transport |
| `@daily-co/daily-js` | Daily.co SDK | Video conferencing |
| `@radix-ui/*` | UI primitives | Accessible components |
| `tailwindcss` | Styling framework | CSS-in-JS styling |

### Transport Configuration

The library supports multiple transport types for different use cases:

```mermaid
graph TB
    ConsoleTemplate["ConsoleTemplate"]
    TransportConfig["transportType prop"]
    
    TransportConfig --> DailyTransport["daily"]
    TransportConfig --> WebRTCTransport["small-webrtc"]
    
    DailyTransport --> DailySDK["@daily-co/daily-js"]
    DailyTransport --> DailyPipecat["@pipecat-ai/daily-transport"]
    
    WebRTCTransport --> SmallWebRTC["@pipecat-ai/small-webrtc-transport"]
    
    ConsoleTemplate --> TransportConfig
```

Sources: [package.json:42-47](), [examples/01-console/src/app/page.tsx:10]()

## Next Steps

After completing this basic setup, you can explore more advanced features:

1. **Component Customization**: Learn about individual components in [Core Components](#4)
2. **Theme Customization**: Customize colors and styling in [Theme System](#4.2)  
3. **Advanced Templates**: Explore template configuration in [ConsoleTemplate](#4.1)
4. **Real-world Examples**: Study the complete console application in [Console Example Application](#5.1)
5. **Build Integration**: Set up development tooling covered in [Build System](#7)

The voice UI kit provides a complete foundation for building sophisticated voice AI applications with minimal configuration.

Sources: [README.md:5-20]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This page covers the complete installation process for the Voice UI Kit, including the core package, required peer dependencies, transport packages, and optional dependencies. For examples of how to use the installed packages, see [Quick Start Examples](#2.2).

## Package Manager Support

The Voice UI Kit supports installation via npm, yarn, or pnpm. All examples in this documentation use npm, but the commands are equivalent across package managers.

| Package Manager | Version Requirement |
|----------------|---------------------|
| npm | ≥ 8.0.0 |
| yarn | ≥ 1.22.0 |
| pnpm | ≥ 7.0.0 |

**Sources:** [pnpm-lock.yaml:1-6]()

## Core Package Installation

Install the Voice UI Kit package from npm:

```bash
npm install @pipecat-ai/voice-ui-kit
```

The package is distributed in multiple module formats:
- **ESM** (`dist/index.js`) - ES module format for modern bundlers
- **CJS** (`dist/index.cjs`) - CommonJS format for Node.js compatibility
- **WebGL** (`dist/webgl.js`) - Separate WebGL visualizer module to reduce bundle size

**Sources:** [README.md:24-28](), [pnpm-lock.yaml:54-56]()

## Required Peer Dependencies

The Voice UI Kit requires specific peer dependencies to function correctly. These must be installed alongside the core package.

### Pipecat Client SDK

The Voice UI Kit integrates with the Pipecat Client SDK to manage voice AI connections:

```bash
npm install @pipecat-ai/client-js @pipecat-ai/client-react
```

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/client-js` | ^1.4.0 | Core Pipecat client with WebRTC and RTVI protocol support |
| `@pipecat-ai/client-react` | ^1.1.0 | React bindings and hooks for Pipecat client integration |

**Sources:** [pnpm-lock.yaml:14-19](), [README.md:27]()

### React Runtime

The Voice UI Kit is built on React 19 and requires both React and ReactDOM:

```bash
npm install react@^19.2.1 react-dom@^19.2.1
```

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | ^19.2.1 | React runtime library |
| `react-dom` | ^19.2.1 | React DOM rendering for web applications |

**Sources:** [pnpm-lock.yaml:20-25](), [package/package.json:469-474]()

### Dependency Installation Diagram

```mermaid
graph TB
    VoiceUIKit["@pipecat-ai/voice-ui-kit<br/>(Core Package)"]
    
    subgraph "Required Peer Dependencies"
        ClientJS["@pipecat-ai/client-js<br/>^1.4.0"]
        ClientReact["@pipecat-ai/client-react<br/>^1.1.0"]
        React["react<br/>^19.2.1"]
        ReactDOM["react-dom<br/>^19.2.1"]
    end
    
    subgraph "Choose One Transport"
        SmallWebRTC["@pipecat-ai/small-webrtc-transport<br/>^1.5.0"]
        DailyTransport["@pipecat-ai/daily-transport<br/>^1.4.0"]
    end
    
    VoiceUIKit -->|requires| ClientJS
    VoiceUIKit -->|requires| ClientReact
    VoiceUIKit -->|requires| React
    VoiceUIKit -->|requires| ReactDOM
    
    ClientReact -->|depends on| ClientJS
    ClientReact -->|depends on| React
    ClientReact -->|depends on| ReactDOM
    
    ClientJS -->|requires one| SmallWebRTC
    ClientJS -->|requires one| DailyTransport
    
    SmallWebRTC -->|uses| BrowserWebRTC["Browser WebRTC APIs"]
    DailyTransport -->|uses| DailyJS["@daily-co/daily-js<br/>^0.84.0"]
    DailyJS -->|uses| BrowserWebRTC
```

**Sources:** [pnpm-lock.yaml:14-28](), [pnpm-lock.yaml:418-429]()

## Transport Package Selection

The Voice UI Kit requires a WebRTC transport package to establish connections with Pipecat backends. You must install exactly one of the supported transport packages.

### Small WebRTC Transport

Lightweight transport using browser WebRTC APIs directly:

```bash
npm install @pipecat-ai/small-webrtc-transport
```

**Use when:**
- You need minimal bundle size
- You're connecting directly to a Pipecat backend
- You don't need Daily.co platform features

| Property | Value |
|----------|-------|
| Package | `@pipecat-ai/small-webrtc-transport` |
| Version | ^1.5.0 |
| Bundle Impact | Small (~20KB) |
| Platform | Direct WebRTC |

**Sources:** [pnpm-lock.yaml:51-53](), [pnpm-lock.yaml:427-429](), [README.md:35-36]()

### Daily Transport

Transport using Daily.co's managed WebRTC infrastructure:

```bash
npm install @pipecat-ai/daily-transport
```

**Use when:**
- You're using Daily.co for WebRTC infrastructure
- You need Daily.co's reliability and scaling features
- You want Daily.co's dashboard and monitoring

| Property | Value |
|----------|-------|
| Package | `@pipecat-ai/daily-transport` |
| Version | ^1.4.0 |
| Bundle Impact | Larger (~150KB including Daily.co SDK) |
| Platform | Daily.co |
| Additional Dependency | `@daily-co/daily-js` ^0.84.0 (auto-installed) |

**Sources:** [pnpm-lock.yaml:424-426](), [pnpm-lock.yaml:11-13](), [README.md:33-34]()

### Transport Selection Diagram

```mermaid
graph TB
    App["Your Application"]
    
    subgraph "Transport Layer"
        Choice{{"Choose Transport Package"}}
        
        SmallWebRTC["@pipecat-ai/small-webrtc-transport"]
        DailyTransport["@pipecat-ai/daily-transport"]
    end
    
    subgraph "Platform Services"
        DirectWebRTC["Browser WebRTC APIs<br/>(RTCPeerConnection)"]
        DailySDK["@daily-co/daily-js<br/>(Daily.co Platform)"]
    end
    
    Backend["Pipecat Backend<br/>(Bot Logic & LLM)"]
    
    App -->|configures| Choice
    Choice -->|"transportType: 'smallwebrtc'"| SmallWebRTC
    Choice -->|"transportType: 'daily'"| DailyTransport
    
    SmallWebRTC -->|direct connection| DirectWebRTC
    DailyTransport -->|managed connection| DailySDK
    DailySDK -->|uses| DirectWebRTC
    
    DirectWebRTC -->|WebRTC signaling| Backend
    DailySDK -->|via Daily.co| Backend
```

**Sources:** [pnpm-lock.yaml:427-429](), [pnpm-lock.yaml:424-426](), [README.md:94-97]()

## Optional Dependencies

These dependencies enhance functionality but are not required for basic operation.

### Typography

Recommended font packages for the default theme:

```bash
npm install @fontsource-variable/geist @fontsource-variable/geist-mono
```

| Package | Purpose | Used In |
|---------|---------|---------|
| `@fontsource-variable/geist` | Variable sans-serif font for UI text | Default theme |
| `@fontsource-variable/geist-mono` | Variable monospace font for code/logs | Console template, event logs |

**Import in your application:**
```typescript
import '@fontsource-variable/geist';
import '@fontsource-variable/geist-mono';
```

**Sources:** [README.md:38-42](), [README.md:79-81]()

### Styling System

For custom styling beyond the provided CSS:

```bash
npm install tailwindcss@^4
```

| Package | Version | Purpose |
|---------|---------|---------|
| `tailwindcss` | ^4.1.13 | Tailwind CSS 4 for utility classes and custom theming |
| `@tailwindcss/postcss` | ^4.1.13 | PostCSS plugin for Tailwind integration |

The Voice UI Kit is built on Tailwind CSS 4 with CSS variables for theming. While you can use the package without installing Tailwind directly, installing it enables:
- Custom utility classes in your application
- Design token customization
- Theme file modifications

**Sources:** [pnpm-lock.yaml:26-28](), [pnpm-lock.yaml:30-32]()

### Advanced Visualization

For WebGL-based visualizers (used by `PlasmaVisualizer` component):

```bash
npm install three@^0.160.1
```

This is only required if you plan to use the `PlasmaVisualizer` component. The standard `VoiceVisualizer` component does not require Three.js.

**Sources:** [package/package.json:475-477](), [examples/02-components/README.md:25-26]()

## Complete Installation Commands

### Minimal Installation

For basic functionality with SmallWebRTC transport:

```bash
# Core packages
npm install @pipecat-ai/voice-ui-kit \
            @pipecat-ai/client-js \
            @pipecat-ai/client-react \
            react@^19.2.1 \
            react-dom@^19.2.1

# Transport
npm install @pipecat-ai/small-webrtc-transport
```

### Full Installation

With all recommended optional dependencies:

```bash
# Core packages
npm install @pipecat-ai/voice-ui-kit \
            @pipecat-ai/client-js \
            @pipecat-ai/client-react \
            react@^19.2.1 \
            react-dom@^19.2.1

# Transport (choose one)
npm install @pipecat-ai/small-webrtc-transport
# OR
npm install @pipecat-ai/daily-transport

# Optional: Fonts
npm install @fontsource-variable/geist \
            @fontsource-variable/geist-mono

# Optional: Tailwind CSS
npm install tailwindcss@^4 \
            @tailwindcss/postcss@^4

# Optional: Three.js (for PlasmaVisualizer)
npm install three@^0.160.1
```

**Sources:** [README.md:24-42]()

## Installation in Monorepo

If you're working within the Voice UI Kit monorepo itself (for development or contributing), use pnpm workspace dependencies:

```bash
# Install all workspace dependencies
pnpm install

# Build the core package
pnpm build
```

Example workspaces reference the core package using `workspace:*`:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

**Sources:** [examples/01-console/package.json:12](), [examples/02-components/package.json:12](), [pnpm-lock.yaml:115-117]()

## TypeScript Configuration

The Voice UI Kit includes TypeScript type definitions. Ensure your `tsconfig.json` has the following settings:

```json
{
  "compilerOptions": {
    "moduleResolution": "bundler",
    "jsx": "react-jsx",
    "lib": ["ES2022", "DOM", "DOM.Iterable"]
  }
}
```

**Sources:** [package/package.json:436-441]()

## Version Compatibility Matrix

| Voice UI Kit | React | Pipecat Client JS | Pipecat Client React | Transport Packages |
|--------------|-------|-------------------|----------------------|-------------------|
| ^1.0.0 | ^19.2.1 | ^1.4.0 | ^1.1.0 | small-webrtc: ^1.5.0<br/>daily: ^1.4.0 |

**Sources:** [pnpm-lock.yaml:14-28]()

## Verification

After installation, verify the packages are correctly installed:

```bash
# Check installed versions
npm list @pipecat-ai/voice-ui-kit
npm list @pipecat-ai/client-js
npm list @pipecat-ai/client-react

# Verify transport package
npm list @pipecat-ai/small-webrtc-transport
# OR
npm list @pipecat-ai/daily-transport
```

The Voice UI Kit should now be ready to use. Continue to [Quick Start Examples](#2.2) for integration examples.

**Sources:** [README.md:24-42]()

---

# Page: Quick Start Examples

# Quick Start Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [examples/01-console/.gitignore](examples/01-console/.gitignore)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/env.example](examples/01-console/env.example)
- [examples/01-console/eslint.config.mjs](examples/01-console/eslint.config.mjs)
- [examples/01-console/next.config.ts](examples/01-console/next.config.ts)
- [examples/01-console/src/app/page.tsx](examples/01-console/src/app/page.tsx)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



This page demonstrates the three integration approaches supported by the Voice UI Kit. Each approach offers a different balance between speed of implementation and customization control. For installation instructions, see [Installation](#2.1). For detailed component documentation, see [Core Components](#4).

The three approaches are:
1. **Templates** - Pre-built, full-featured UI implementations
2. **PipecatAppBase with Components** - Render-prop wrapper with component composition
3. **Direct Client Usage** - Manual client management with headless components

---

## Integration Strategy Overview

The Voice UI Kit provides three distinct integration patterns that progressively increase developer control while requiring more setup code.

```mermaid
graph TB
    subgraph Templates["Approach 1: Templates"]
        T1["ConsoleTemplate / WidgetTemplate"]
        T2["Props: transportType, connectParams"]
        T3["Built-in: Client lifecycle, UI, State"]
        T1 --> T2
        T2 --> T3
    end
    
    subgraph PipecatAppBase["Approach 2: PipecatAppBase"]
        P1["PipecatAppBase wrapper"]
        P2["Render props: client, handlers"]
        P3["Manual: UI composition"]
        P4["Built-in: Client lifecycle, State"]
        P1 --> P2
        P2 --> P3
        P2 --> P4
    end
    
    subgraph DirectClient["Approach 3: Direct Client"]
        D1["PipecatClient direct instantiation"]
        D2["Manual: initDevices, connect, disconnect"]
        D3["Manual: State management"]
        D4["Manual: UI composition"]
        D1 --> D2
        D2 --> D3
        D2 --> D4
    end
    
    Templates -->|"Less control\nFaster setup"| PipecatAppBase
    PipecatAppBase -->|"More control\nMore code"| DirectClient
    
    Dev1["Quick prototype\nStandard UI"]
    Dev2["Custom UI\nStandard patterns"]
    Dev3["Full customization\nFramework-agnostic"]
    
    Templates -.->|"Use case"| Dev1
    PipecatAppBase -.->|"Use case"| Dev2
    DirectClient -.->|"Use case"| Dev3
```

**Sources**: [README.md:22-154](), [docs/content/docs/index.mdx:79-166]()

---

## Comparison Table

| Feature | Templates | PipecatAppBase | Direct Client |
|---------|-----------|----------------|---------------|
| **Setup Lines** | ~15 | ~30-40 | ~50+ |
| **Client Lifecycle** | Automatic | Automatic | Manual |
| **State Management** | Built-in | Built-in hooks | Manual |
| **UI Composition** | Fixed layout | Full control | Full control |
| **Connected Components** | Yes | Yes | No (headless only) |
| **Custom Styling** | CSS variables + className | CSS variables + className | CSS variables + className |
| **Best For** | Prototypes, demos | Production apps | Framework integration |

**Sources**: [README.md:76-154](), Diagram 4 from system architecture

---

## Approach 1: Using Templates

Templates provide complete, pre-configured UIs with minimal setup code. The `ConsoleTemplate` includes conversation display, media controls, device selection, and connection management.

### Minimal ConsoleTemplate Example

The basic template setup requires only the template component with transport configuration, as shown in [examples/01-console/src/app/page.tsx:1-24]():

```tsx
import {
  ConsoleTemplate,
  FullScreenContainer,
  ThemeProvider,
} from "@pipecat-ai/voice-ui-kit";

export default function Home() {
  return (
    <ThemeProvider>
      <FullScreenContainer>
        <ConsoleTemplate
          transportType="smallwebrtc"
          connectParams={{
            webrtcUrl: "/api/offer",
          }}
          noUserVideo
        />
      </FullScreenContainer>
    </ThemeProvider>
  );
}
```

This implementation is found in [examples/01-console/src/app/page.tsx:3-23]().

### Template Architecture

```mermaid
graph TB
    App["Application Code"]
    
    subgraph ConsoleTemplate["ConsoleTemplate Component"]
        Template["Template Props\n• transportType\n• connectParams\n• UI options"]
        
        subgraph Internal["Internal Components (Automatic)"]
            PAB["PipecatAppBase\nclient lifecycle"]
            Media["MediaPanel\nUserAudioControl\nUserVideoControl\nUserScreenControl"]
            Conv["ConversationPanel\nConversation\nTextInput"]
            Info["InfoPanel\nConnection state\nDevice info"]
            Visual["VoiceVisualizer"]
        end
        
        Template --> PAB
        PAB --> Media
        PAB --> Conv
        PAB --> Info
        PAB --> Visual
    end
    
    App -->|"Props only"| Template
    
    Transport["Transport Layer\nsmallwebrtc / daily"]
    Backend["Pipecat Backend\nWebRTC endpoint"]
    
    PAB --> Transport
    Transport --> Backend
```

### When to Use Templates

- Rapid prototyping or demos
- Standard conversation UI requirements
- Minimal customization needs (styling via CSS variables)
- No need for custom component layout

For template customization options, see [ConsoleTemplate](#4.1.1) and [WidgetTemplate](#4.1.2).

**Sources**: [examples/01-console/src/app/page.tsx:1-24](), [README.md:76-103](), [docs/content/docs/index.mdx:86-104]()

---

## Approach 2: PipecatAppBase with Components

The `PipecatAppBase` component uses a render-prop pattern to provide client access and lifecycle handlers while allowing full UI composition. This approach is demonstrated in [README.md:108-154]().

### PipecatAppBase Example

```tsx
import {
  PipecatAppBase,
  ErrorCard,
  SpinLoader,
  VoiceVisualizer,
  UserAudioControl,
  ConnectButton,
  ControlBar,
  FullScreenContainer,
  type PipecatBaseChildProps,
} from "@pipecat-ai/voice-ui-kit";

export default function Home() {
  return (
    <FullScreenContainer>
      <PipecatAppBase
        transportType="smallwebrtc"
        connectParams={{
          webrtcUrl: "/api/offer",
        }}
      >
        {({
          client,
          handleConnect,
          handleDisconnect,
          error,
        }: PipecatBaseChildProps) =>
          !client ? (
            <SpinLoader />
          ) : error ? (
            <ErrorCard error={error} />
          ) : (
            <>
              <VoiceVisualizer participantType="bot" />
              <ControlBar>
                <UserAudioControl />
                <ConnectButton
                  onConnect={handleConnect}
                  onDisconnect={handleDisconnect}
                />
              </ControlBar>
            </>
          )
        }
      </PipecatAppBase>
    </FullScreenContainer>
  );
}
```

This pattern is shown in [README.md:108-154]() and [docs/content/docs/index.mdx:111-163]().

### PipecatAppBase Data Flow

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PAB as "PipecatAppBase"
    participant Client as "PipecatClient"
    participant Components as "Connected Components"
    participant Provider as "PipecatClientProvider"
    
    App->>PAB: "Mount with config"
    PAB->>Client: "Create & initDevices()"
    PAB->>Provider: "Wrap children"
    PAB->>App: "Render props:\nclient, handleConnect,\nhandleDisconnect, error"
    
    App->>Components: "Render UI"
    Components->>Provider: "Access client context"
    Provider-->>Components: "client instance"
    
    Note over App: "User clicks connect"
    App->>PAB: "Call handleConnect()"
    PAB->>Client: "connect()"
    Client-->>Components: "State update via hooks"
    
    Note over App: "User interacts"
    Components->>Client: "sendText(), toggleMic(), etc."
    Client-->>Components: "RTVI events"
```

### Render Prop Pattern

The `PipecatBaseChildProps` interface exposes:
- `client`: `PipecatClient | null` - Initialized client instance
- `handleConnect`: `() => Promise<void>` - Connection handler
- `handleDisconnect`: `() => Promise<void>` - Disconnection handler  
- `error`: `Error | null` - Connection error state

Connected components (`UserAudioControl`, `Conversation`, etc.) automatically access the client via `PipecatClientProvider` context, as described in [Context Providers](#5.4).

### When to Use PipecatAppBase

- Custom UI layouts with standard components
- Need connection lifecycle management without manual setup
- Want to use connected component variants
- Building production applications with custom designs

For detailed PipecatAppBase documentation, see [PipecatAppBase](#4.2).

**Sources**: [README.md:108-154](), [docs/content/docs/index.mdx:111-163](), [examples/04-vite](), [examples/03-tailwind]()

---

## Approach 3: Direct Client Usage

Direct client instantiation provides maximum control and enables framework-agnostic integration. This approach requires manual lifecycle management and uses headless component variants.

### Direct Client Example

The following pattern demonstrates manual client setup, as implemented in [examples/02-components]():

```typescript
import { PipecatClient } from "@pipecat-ai/client-react";
import { SmallWebRTCTransport } from "@pipecat-ai/small-webrtc-transport";
import {
  UserAudioComponent,  // Headless variant
  ConnectButton,
  PlasmaVisualizer,
  TranscriptOverlay,
  type TransportConnectionParams,
} from "@pipecat-ai/voice-ui-kit";

export default function Home() {
  const [client, setClient] = useState<PipecatClient | null>(null);
  const [isConnected, setIsConnected] = useState(false);

  // Manual client initialization
  useEffect(() => {
    const transport = new SmallWebRTCTransport();
    const pipecatClient = new PipecatClient({
      transport,
      params: { webrtcUrl: "/api/offer" } as TransportConnectionParams,
    });
    
    await pipecatClient.initDevices();
    setClient(pipecatClient);
    
    return () => {
      pipecatClient.disconnect();
    };
  }, []);

  // Manual connection handlers
  const handleConnect = async () => {
    await client?.connect();
    setIsConnected(true);
  };

  const handleDisconnect = async () => {
    await client?.disconnect();
    setIsConnected(false);
  };

  // Headless components require state as props
  return (
    <>
      <PlasmaVisualizer participantType="bot" />
      <TranscriptOverlay />
      <UserAudioComponent
        client={client}
        micEnabled={/* manual state */}
        onToggleMic={/* manual handler */}
      />
      <ConnectButton
        onConnect={handleConnect}
        onDisconnect={handleDisconnect}
      />
    </>
  );
}
```

This approach is demonstrated in [examples/02-components/README.md:1-50]().

### Direct Client Architecture

```mermaid
graph TB
    App["Application Code"]
    
    subgraph Manual["Manual Setup (Developer Code)"]
        State["State Management\nuseState, custom stores"]
        Client["PipecatClient\nnew PipecatClient()"]
        Init["initDevices()\nconnect()\ndisconnect()"]
        Handlers["Event Handlers\nonMessage, onTrack, etc."]
    end
    
    subgraph Headless["Headless Components"]
        UAC["UserAudioComponent\n(state via props)"]
        UVCC["UserVideoComponent\n(state via props)"]
        TIC["TextInputComponent\n(state via props)"]
    end
    
    subgraph Pure["Pure UI Components"]
        Button["Button"]
        Card["Card"]
        Visualizer["VoiceVisualizer"]
    end
    
    App --> State
    App --> Client
    Client --> Init
    Client --> Handlers
    
    State --> UAC
    State --> UVCC
    State --> TIC
    
    Client --> UAC
    Client --> UVCC
    Client --> TIC
    
    App --> Button
    App --> Card
    App --> Visualizer
    
    Transport["Transport\nSmallWebRTCTransport\nDailyTransport"]
    Client --> Transport
```

### Headless vs Connected Components

The Voice UI Kit provides two variants of stateful components:

| Component Type | Naming Pattern | Client Access | State Management |
|---------------|----------------|---------------|------------------|
| **Connected** | `UserAudioControl` | `PipecatClientProvider` context | Internal hooks |
| **Headless** | `UserAudioComponent` | Props: `client={client}` | External (props) |

Headless components require all state passed as props, making them suitable for:
- Non-React frameworks (Vue, Svelte, etc.)
- Custom state management solutions
- Fine-grained control over component behavior

### When to Use Direct Client

- Integration with non-React frameworks
- Custom state management requirements (Redux, MobX, etc.)
- Need to bypass context providers
- Building SDK wrappers or abstractions
- Framework-agnostic component libraries

For client lifecycle details, see [Connection State Hooks](#5.1). For component variants, see [Integration Patterns](#3.1).

**Sources**: [examples/02-components/README.md:1-50](), Diagram 4 from system architecture, [README.md:108-154]()

---

## Choosing an Approach

```mermaid
flowchart TD
    Start["Start: Choose Integration Approach"]
    
    Q1{"Need custom\nUI layout?"}
    Q2{"Framework-agnostic\nrequired?"}
    Q3{"Custom state\nmanagement?"}
    
    Templates["Use Templates\nConsoleTemplate\nWidgetTemplate"]
    PAB["Use PipecatAppBase\n+ Connected Components"]
    Direct["Use Direct Client\n+ Headless Components"]
    
    Start --> Q1
    Q1 -->|"No"| Templates
    Q1 -->|"Yes"| Q2
    Q2 -->|"No"| PAB
    Q2 -->|"Yes"| Q3
    Q3 -->|"No"| PAB
    Q3 -->|"Yes"| Direct
    
    Templates --> E1["✓ Fastest setup\n✓ Standard UI\n✗ Limited layout control"]
    PAB --> E2["✓ Custom UI\n✓ Auto client management\n✓ React hooks\n✗ React-only"]
    Direct --> E3["✓ Full control\n✓ Any framework\n✓ Custom state\n✗ More code"]
```

### Migration Path

Applications can progressively migrate between approaches:

1. **Template → PipecatAppBase**: Extract UI from template, replace with custom components
2. **PipecatAppBase → Direct Client**: Replace `PipecatAppBase` with manual client setup, switch to headless components
3. **Direct Client → PipecatAppBase**: Wrap client setup in `PipecatAppBase`, switch to connected components

Each step requires updating component imports and prop signatures but maintains the same client interface.

**Sources**: [README.md:22-154](), Diagram 4 from system architecture, [docs/content/docs/index.mdx:79-166]()

---

## Environment Configuration

All three approaches require a backend WebRTC endpoint. The examples use a Next.js API proxy to forward requests, as configured in [examples/01-console/next.config.ts:4-11]():

```typescript
async rewrites() {
  return [
    {
      source: "/api/:path*",
      destination: "http://0.0.0.0:7860/api/:path*",
    },
  ];
}
```

Environment variables are defined in [examples/01-console/env.example:1-3]():
- `BOT_START_URL`: Backend endpoint (e.g., `http://localhost:7860/api/offer`)
- `BOT_START_PUBLIC_API_KEY`: API authentication key

For transport configuration details, see [External Dependencies](#3.3).

**Sources**: [examples/01-console/next.config.ts:1-15](), [examples/01-console/env.example:1-3](), [examples/01-console/README.md:14-31]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [package.json](package.json)
- [package/package.json](package/package.json)

</details>



This document describes the high-level architecture of the `@pipecat-ai/voice-ui-kit` library, covering the system design patterns, component organization, and integration mechanisms that enable real-time voice AI applications. The architecture encompasses the component hierarchy, data flow patterns, external service integrations, and build system configuration.

For implementation details of specific components, see [Core Components](#4). For build configuration specifics, see [Build System](#7).

## System Overview

The Voice UI Kit follows a layered architecture pattern with clear separation of concerns between presentation, business logic, and external integrations. The system is designed as a React component library that abstracts the complexity of real-time voice AI interactions.

### High-Level Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ConsoleTemplate["ConsoleTemplate Component"]
    end
    
    subgraph "Voice UI Kit Library"
        Templates["Template Components"]
        Panels["Panel Components"] 
        Elements["Element Components"]
        Primitives["UI Primitives"]
        ThemeProvider["ThemeProvider"]
    end
    
    subgraph "RTVI Client Layer"
        RTVIClient["RTVIClient"]
        RTVIClientProvider["RTVIClientProvider"]
        RTVIClientAudio["RTVIClientAudio"]
        Hooks["RTVI React Hooks"]
    end
    
    subgraph "Transport Layer"
        DailyTransport["DailyTransport"]
        SmallWebRTCTransport["SmallWebRTCTransport"]
    end
    
    subgraph "External Services"
        Daily["Daily.co Platform"]
        PipecatAI["Pipecat AI Service"]
        WebRTC["Small WebRTC"]
    end
    
    App --> ConsoleTemplate
    ConsoleTemplate --> Templates
    Templates --> Panels
    Panels --> Elements
    Elements --> Primitives
    
    ConsoleTemplate --> ThemeProvider
    ConsoleTemplate --> RTVIClientProvider
    RTVIClientProvider --> RTVIClient
    RTVIClient --> RTVIClientAudio
    Elements --> Hooks
    
    RTVIClient --> DailyTransport
    RTVIClient --> SmallWebRTCTransport
    DailyTransport --> Daily
    SmallWebRTCTransport --> WebRTC
    Daily --> PipecatAI
    WebRTC --> PipecatAI
```

**Sources:** [package.json:1-95](), [src/templates/Console/index.tsx:1-479]()

## Component Architecture

The component system follows a hierarchical structure organized into four distinct layers, each with specific responsibilities and clear interfaces.

### Component Hierarchy

```mermaid
graph TD
    subgraph "Template Layer"
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Panel Layer"
        ConversationPanel["ConversationPanel"]
        InfoPanel["InfoPanel"]
        EventsPanel["EventsPanel"]
        BotAudioPanel["BotAudioPanel"]
        BotVideoPanel["BotVideoPanel"]
    end
    
    subgraph "Element Layer"
        UserAudio["UserAudio"]
        UserVideo["UserVideo"]
        AudioOutput["AudioOutput"]
        ClientStatus["ClientStatus"]
        SessionInfo["SessionInfo"]
        Conversation["Conversation"]
        Metrics["Metrics"]
        ConnectButton["ConnectButton"]
        PipecatLogo["PipecatLogo"]
    end
    
    subgraph "UI Primitives"
        Panel["Panel"]
        Button["Button"]
        Tabs["Tabs"]
        Popover["Popover"]
        ResizablePanel["ResizablePanel"]
        Select["Select"]
        DropdownMenu["DropdownMenu"]
    end
    
    subgraph "Theme System"
        ThemeProvider["ThemeProvider"]
        ThemeModeToggle["ThemeModeToggle"]
        useTheme["useTheme"]
    end
    
    ConsoleTemplate --> ConversationPanel
    ConsoleTemplate --> InfoPanel
    ConsoleTemplate --> EventsPanel
    ConsoleTemplate --> BotAudioPanel
    ConsoleTemplate --> BotVideoPanel
    ConsoleTemplate --> ThemeProvider
    ConsoleTemplate --> ThemeModeToggle
    ConsoleTemplate --> ConnectButton
    ConsoleTemplate --> PipecatLogo
    
    ConversationPanel --> Conversation
    ConversationPanel --> Metrics
    ConversationPanel --> Tabs
    
    InfoPanel --> UserAudio
    InfoPanel --> UserVideo
    InfoPanel --> AudioOutput
    InfoPanel --> ClientStatus
    InfoPanel --> SessionInfo
    InfoPanel --> Panel
    
    UserAudio --> DropdownMenu
    UserVideo --> DropdownMenu
    AudioOutput --> Select
    
    ThemeProvider --> useTheme
    ThemeModeToggle --> useTheme
    
    ConsoleTemplate --> ResizablePanel
    ConsoleTemplate --> Popover
```

**Sources:** [src/templates/Console/index.tsx:10-28](), [src/components/panels/ConversationPanel.tsx:1-56](), [src/components/panels/InfoPanel.tsx:1-58]()

### Component Responsibility Matrix

| Layer | Component | Primary Responsibility | Key Props/Configuration |
|-------|-----------|----------------------|------------------------|
| Template | `ConsoleTemplate` | Layout orchestration, RTVI client management | `transportType`, `onConnect`, `clientOptions` |
| Panel | `ConversationPanel` | Conversation and metrics display | `noConversation`, `noMetrics` |
| Panel | `InfoPanel` | Device and session information | `noUserAudio`, `noUserVideo`, `noAudioOutput` |
| Element | `UserAudio` | Audio input device selection | Device enumeration and selection |
| Element | `ClientStatus` | Connection status display | RTVI client state monitoring |
| Theme | `ThemeProvider` | Theme state management | `defaultTheme`, `storageKey` |

**Sources:** [src/templates/Console/index.tsx:49-118](), [src/components/ThemeProvider.tsx:5-16]()

## Data Flow and Integration Patterns

The system implements a unidirectional data flow pattern with React Context for state management and custom hooks for external service integration.

### RTVI Client Integration Flow

```mermaid
graph LR
    subgraph "Application Layer"
        onConnect["onConnect callback"]
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Client Management"
        RTVIClient["RTVIClient instance"]
        customConnectHandler["customConnectHandler"]
        clientRef["clientRef"]
        clientOptions["clientOptions"]
    end
    
    subgraph "Transport Selection"
        DailyTransport["DailyTransport"]
        SmallWebRTCTransport["SmallWebRTCTransport"]
        transportType["transportType prop"]
    end
    
    subgraph "External Services"
        DailyAPI["/api/connect endpoint"]
        DailyPlatform["Daily.co Platform"]
        PipecatService["Pipecat AI Service"]
    end
    
    subgraph "React Context"
        RTVIClientProvider["RTVIClientProvider"]
        RTVIClientAudio["RTVIClientAudio"]
        useRTVIClient["useRTVIClient hook"]
    end
    
    ConsoleTemplate --> onConnect
    ConsoleTemplate --> clientOptions
    ConsoleTemplate --> transportType
    
    transportType --> DailyTransport
    transportType --> SmallWebRTCTransport
    
    clientOptions --> RTVIClient
    onConnect --> customConnectHandler
    customConnectHandler --> RTVIClient
    RTVIClient --> clientRef
    
    RTVIClient --> RTVIClientProvider
    RTVIClientProvider --> RTVIClientAudio
    RTVIClientProvider --> useRTVIClient
    
    DailyTransport --> DailyAPI
    DailyAPI --> PipecatService
    DailyTransport --> DailyPlatform
    DailyPlatform --> PipecatService
    
    SmallWebRTCTransport --> PipecatService
```

**Sources:** [src/templates/Console/index.tsx:163-237](), [src/templates/Console/index.tsx:192-232]()

### Theme System Data Flow

```mermaid
graph TB
    subgraph "Theme Context"
        ThemeProviderContext["ThemeProviderContext"]
        ThemeProviderState["ThemeProviderState"]
    end
    
    subgraph "Theme Management"
        ThemeProvider["ThemeProvider"]
        useTheme["useTheme hook"]
        setTheme["setTheme function"]
    end
    
    subgraph "Storage & Browser"
        localStorage["localStorage"]
        mediaQuery["window.matchMedia"]
        documentElement["document.documentElement"]
    end
    
    subgraph "Components"
        ThemeModeToggle["ThemeModeToggle"]
        ConsoleTemplate["ConsoleTemplate"]
        resolvedTheme["resolvedTheme"]
    end
    
    ThemeProvider --> ThemeProviderContext
    ThemeProviderContext --> ThemeProviderState
    useTheme --> ThemeProviderContext
    
    ThemeProvider --> localStorage
    ThemeProvider --> mediaQuery
    ThemeProvider --> documentElement
    
    setTheme --> localStorage
    setTheme --> documentElement
    
    ThemeModeToggle --> useTheme
    ConsoleTemplate --> useTheme
    useTheme --> resolvedTheme
```

**Sources:** [src/components/ThemeProvider.tsx:1-93](), [src/templates/Console/index.tsx:154-155]()

## Build and Distribution Architecture

The build system uses Vite as the primary bundler with TypeScript compilation and multiple output formats for different consumption patterns.

### Build Pipeline Architecture

```mermaid
graph TD
    subgraph "Source Code"
        srcDir["src/ directory"]
        packageJson["package.json"]
        viteConfig["vite.config.ts"]
        tsconfigJson["tsconfig.json"]
    end
    
    subgraph "Build Tools"
        ViteBuild["vite build"]
        TypeScriptCompiler["tsc -b"]
        VitePluginDTS["vite-plugin-dts"]
        VitePluginReact["@vitejs/plugin-react"]
    end
    
    subgraph "Output Formats"
        ESMOutput["dist/index.mjs"]
        CJSOutput["dist/index.cjs"]
        TypeDefs["dist/index.d.ts"]
        WebGLESM["dist/webgl.mjs"]
        WebGLCJS["dist/webgl.cjs"]
        WebGLTypes["dist/webgl.d.ts"]
        StylesCSS["dist/voice-ui-kit.css"]
    end
    
    subgraph "Package Exports"
        mainExport["main export"]
        webglExport["webgl export"]
        stylesExport["styles export"]
    end
    
    srcDir --> ViteBuild
    packageJson --> ViteBuild
    viteConfig --> ViteBuild
    tsconfigJson --> TypeScriptCompiler
    
    ViteBuild --> VitePluginDTS
    ViteBuild --> VitePluginReact
    TypeScriptCompiler --> ViteBuild
    
    ViteBuild --> ESMOutput
    ViteBuild --> CJSOutput
    VitePluginDTS --> TypeDefs
    ViteBuild --> WebGLESM
    ViteBuild --> WebGLCJS
    VitePluginDTS --> WebGLTypes
    ViteBuild --> StylesCSS
    
    ESMOutput --> mainExport
    CJSOutput --> mainExport
    TypeDefs --> mainExport
    WebGLESM --> webglExport
    WebGLCJS --> webglExport
    WebGLTypes --> webglExport
    StylesCSS --> stylesExport
```

**Sources:** [package.json:8-21](), [package.json:37-38]()

### Dependency Architecture

The system maintains clear separation between runtime dependencies, peer dependencies, and development dependencies to optimize bundle size and compatibility.

| Dependency Type | Key Packages | Purpose |
|----------------|--------------|---------|
| Peer Dependencies | `react`, `react-dom`, `three` | Host application responsibilities |
| Runtime Dependencies | `@pipecat-ai/client-js`, `@pipecat-ai/client-react` | Core RTVI functionality |
| Runtime Dependencies | `@daily-co/daily-js`, `@pipecat-ai/daily-transport` | Daily.co integration |
| Runtime Dependencies | `@radix-ui/*` | UI component primitives |
| Dev Dependencies | `vite`, `typescript`, `@vitejs/plugin-react` | Build toolchain |

**Sources:** [package.json:27-62](), [package.json:63-94]()

## Integration Patterns

The architecture supports multiple integration patterns for different use cases and deployment scenarios.

### Transport Abstraction Pattern

The system abstracts transport-specific implementations behind a common interface, allowing runtime selection between Daily.co and Small WebRTC transports.

```typescript
// Transport selection logic in ConsoleTemplate
let transport: DailyTransport | SmallWebRTCTransport;
switch (transportType) {
  case "smallwebrtc":
    transport = new SmallWebRTCTransport();
    // Codec configuration
    break;
  case "daily":
  default:
    transport = new DailyTransport();
    // Event handling setup
    break;
}
```

**Sources:** [src/templates/Console/index.tsx:173-191]()

### Component Composition Pattern

The template layer implements a composition pattern where panel visibility and configuration are controlled through boolean props, enabling flexible UI configurations.

```typescript
// ConsoleTemplate props pattern
interface ConsoleTemplateProps {
  noBotAudio?: boolean;
  noBotVideo?: boolean;
  noConversation?: boolean;
  noMetrics?: boolean;
  // ... other feature flags
}
```

**Sources:** [src/templates/Console/index.tsx:49-118]()

This architecture provides a scalable foundation for voice AI applications while maintaining clear separation of concerns and enabling flexible customization through component composition and feature flags.

---

# Page: Integration Patterns

# Integration Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package/src/components/PipecatAppBase.tsx](package/src/components/PipecatAppBase.tsx)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/templates/Console/SmallWebRTCCodecSetter.tsx](package/src/templates/Console/SmallWebRTCCodecSetter.tsx)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)

</details>



This document describes the three integration strategies available in the Voice UI Kit and explains the distinction between connected and headless component patterns. Each strategy provides different levels of abstraction and control, allowing developers to choose the approach that best fits their requirements.

For information about the overall architecture and layered structure, see [Architecture](#3). For details on state management and data flow, see [State Management](#3.2).

---

## Overview of Integration Strategies

The Voice UI Kit supports three distinct integration patterns, each targeting different use cases and developer experience levels:

| Strategy | Abstraction Level | Setup Complexity | Customization Flexibility | Best For |
|----------|------------------|------------------|--------------------------|----------|
| **Templates** | Highest | Minimal | Low | Rapid prototyping, demos, standard UIs |
| **PipecatAppBase** | Medium | Low | High | Custom UIs with managed lifecycle |
| **Direct Client** | Lowest | High | Highest | Framework-agnostic, advanced control |

```mermaid
graph TB
    Dev["Developer"]
    
    subgraph "Integration Strategy Selection"
        T["Templates<br/>(ConsoleTemplate, WidgetTemplate)"]
        PAB["PipecatAppBase<br/>+ Connected Components"]
        DC["Direct PipecatClient<br/>+ Headless Components"]
    end
    
    subgraph "Implementation Details"
        T_Impl["Pre-configured UI<br/>Minimal props<br/>Instant setup"]
        PAB_Impl["Render props pattern<br/>Client lifecycle managed<br/>Component composition"]
        DC_Impl["Manual client creation<br/>Manual provider setup<br/>Props-based components"]
    end
    
    subgraph "Developer Control"
        T_Control["Fixed layout<br/>Theme customization only"]
        PAB_Control["Full component choice<br/>Layout control<br/>Client configuration"]
        DC_Control["Complete control<br/>Custom integration<br/>Framework agnostic"]
    end
    
    Dev -->|"Quick start"| T
    Dev -->|"Balanced approach"| PAB
    Dev -->|"Maximum control"| DC
    
    T --> T_Impl --> T_Control
    PAB --> PAB_Impl --> PAB_Control
    DC --> DC_Impl --> DC_Control
```

**Sources:** [README.md:1-167](), [package/src/components/PipecatAppBase.tsx:1-323](), [docs/content/docs/hooks/PipecatAppBase.mdx:1-315]()

---

## Template-Based Integration

### Purpose and Architecture

Templates provide complete, pre-configured user interfaces with minimal setup. The `ConsoleTemplate` and `WidgetTemplate` components encapsulate all necessary providers, client initialization, and UI layout.

```mermaid
graph LR
    App["Application Code"]
    
    subgraph "ConsoleTemplate"
        PAB["PipecatAppBase<br/>(internal)"]
        Layout["Layout Structure"]
        
        subgraph "Integrated Components"
            Media["MediaPanel"]
            Conv["ConversationPanel"]
            Info["InfoPanel"]
        end
    end
    
    App -->|"transportType<br/>connectParams"| ConsoleTemplate
    PAB -->|"manages"| Layout
    Layout --> Media
    Layout --> Conv
    Layout --> Info
```

### Implementation Example

The simplest integration uses `ConsoleTemplate` with minimal configuration:

**ConsoleTemplate Usage:**
```typescript
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{
    webrtcUrl: '/api/offer',
  }}
/>
```

**Sources:** [README.md:76-102](), [examples/01-console/README.md:1-44]()

### Template Components

| Template | Purpose | Layout | Use Case |
|----------|---------|--------|----------|
| `ConsoleTemplate` | Full-featured console UI | Three-panel layout | Development, debugging, full-screen apps |
| `WidgetTemplate` | Compact embeddable widget | Single card with toggle | Chat widgets, embedded interfaces |

**Sources:** [package/src/templates/Widget/index.tsx:1-170]()

### Template Configuration

Templates accept limited configuration through props:

**ConsoleTemplate Props:**
- `transportType`: `"smallwebrtc"` or `"daily"`
- `connectParams`: Connection parameters including URL
- `transportOptions`: Transport-specific configuration
- `clientOptions`: Pipecat client configuration
- `connectOnMount`: Auto-connect on mount
- `initDevicesOnMount`: Initialize devices on mount

**WidgetTemplate Props:**
- Same as ConsoleTemplate, plus:
- `toggleButtonLabel`: Label for widget toggle
- `classNames`: Custom class names for widget parts

**Sources:** [package/src/templates/Widget/index.tsx:21-46]()

---

## PipecatAppBase Integration

### Architecture and Lifecycle Management

`PipecatAppBase` is a higher-order component that manages the Pipecat client lifecycle while allowing full control over UI composition. It handles client initialization, provider setup, and connection management.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant PAB as "PipecatAppBase"
    participant Transport as "Transport Layer"
    participant Client as "PipecatClient"
    participant Providers as "Context Providers"
    participant Children as "Child Components"
    
    App->>PAB: Mount with config
    PAB->>Transport: createTransport(transportType)
    Transport-->>PAB: transport instance
    PAB->>Client: new PipecatClient(transport)
    
    opt initDevicesOnMount
        PAB->>Client: initDevices()
    end
    
    PAB->>Providers: Setup PipecatClientProvider
    PAB->>Providers: Setup ConversationProvider
    PAB->>Providers: Setup ThemeProvider
    
    opt connectOnMount
        PAB->>Client: connect(connectParams)
    end
    
    PAB->>Children: Render with props
    Children->>PAB: Call handleConnect()
    PAB->>Client: connect()
    Client->>Transport: Establish connection
    
    App->>PAB: Unmount
    PAB->>Client: disconnect()
```

**Sources:** [package/src/components/PipecatAppBase.tsx:213-260]()

### Render Prop Pattern

The render prop pattern provides direct access to the client instance and connection handlers:

```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  {({ client, handleConnect, handleDisconnect, error }) => (
    // Custom UI with access to client state
    <div>
      <button onClick={handleConnect}>Connect</button>
      <UserAudioControl />
    </div>
  )}
</PipecatAppBase>
```

**Child Props Interface:**

| Prop | Type | Description |
|------|------|-------------|
| `client` | `PipecatClient \| null` | Client instance (null during initialization) |
| `handleConnect` | `() => void \| Promise<void>` | Initiates connection |
| `handleDisconnect` | `() => void \| Promise<void>` | Terminates connection |
| `error` | `string \| null` | Error message if connection fails |
| `rawStartBotResponse` | `TransportConnectionParams \| unknown` | Raw response from startBot API |
| `transformedStartBotResponse` | `TransportConnectionParams \| unknown` | Transformed connection parameters |

**Sources:** [package/src/components/PipecatAppBase.tsx:70-86](), [docs/content/docs/hooks/PipecatAppBase.mdx:41-71]()

### Direct Children Pattern

For simpler use cases, child components can access the client through context without render props:

```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  <ConnectButton />
  <UserAudioControl />
  <VoiceVisualizer participantType="bot" />
</PipecatAppBase>
```

**Sources:** [docs/content/docs/hooks/PipecatAppBase.mdx:74-102](), [examples/04-vite/README.md:1-46]()

### Configuration Options

`PipecatAppBase` supports extensive configuration through props:

```mermaid
graph TB
    PAB["PipecatAppBase"]
    
    subgraph "Connection Configuration"
        CP["connectParams"]
        SBP["startBotParams"]
        SBRT["startBotResponseTransformer"]
    end
    
    subgraph "Transport Configuration"
        TT["transportType"]
        TO["transportOptions"]
    end
    
    subgraph "Client Configuration"
        CO["clientOptions"]
    end
    
    subgraph "Lifecycle Configuration"
        COM["connectOnMount"]
        IDOM["initDevicesOnMount"]
    end
    
    subgraph "UI Configuration"
        NTP["noThemeProvider"]
        TP["themeProps"]
        NAO["noAudioOutput"]
    end
    
    PAB --> CP
    PAB --> SBP
    PAB --> SBRT
    PAB --> TT
    PAB --> TO
    PAB --> CO
    PAB --> COM
    PAB --> IDOM
    PAB --> NTP
    PAB --> TP
    PAB --> NAO
```

**Key Configuration Props:**

| Prop | Type | Default | Purpose |
|------|------|---------|---------|
| `connectParams` | `TransportConnectionParams` | - | Connection parameters (URL, auth) |
| `startBotParams` | `APIRequest` | - | Parameters for startBot API call |
| `transportType` | `"smallwebrtc" \| "daily"` | - | Transport implementation to use |
| `transportOptions` | Transport-specific | - | Transport constructor options |
| `clientOptions` | `Partial<PipecatClientOptions>` | - | Client configuration |
| `connectOnMount` | `boolean` | `false` | Auto-connect on mount |
| `initDevicesOnMount` | `boolean` | `false` | Initialize devices on mount |
| `noThemeProvider` | `boolean` | `false` | Disable ThemeProvider wrapper |
| `noAudioOutput` | `boolean` | `false` | Disable PipecatClientAudio |

**Sources:** [package/src/components/PipecatAppBase.tsx:29-68](), [docs/content/docs/hooks/PipecatAppBase.mdx:213-282]()

### Provider Setup

`PipecatAppBase` automatically establishes the provider hierarchy:

```mermaid
graph TB
    PAB["PipecatAppBase"]
    
    subgraph "Provider Hierarchy"
        TP["ThemeProvider<br/>(conditional)"]
        PCP["PipecatClientProvider"]
        ConvP["ConversationProvider"]
        PCA["PipecatClientAudio<br/>(conditional)"]
    end
    
    Children["Child Components"]
    
    PAB -->|"noThemeProvider=false"| TP
    PAB -->|"noThemeProvider=true"| PCP
    TP --> PCP
    PCP --> ConvP
    ConvP --> PCA
    ConvP -->|"noAudioOutput=true"| Children
    PCA -->|"noAudioOutput=false"| Children
```

**Sources:** [package/src/components/PipecatAppBase.tsx:307-322]()

---

## Direct Client Integration

### Manual Client Setup

Direct client integration provides complete control over client initialization and lifecycle. This pattern is useful for framework-agnostic implementations or when integrating with existing state management.

```mermaid
graph TB
    App["Application Code"]
    
    subgraph "Manual Setup"
        Transport["createTransport()<br/>or new SmallWebRTCTransport()"]
        Client["new PipecatClient(config)"]
        InitDev["client.initDevices()"]
        Providers["Manual Provider Setup"]
    end
    
    subgraph "Manual Providers"
        PCP["PipecatClientProvider"]
        CP["ConversationProvider"]
        TP["ThemeProvider"]
    end
    
    subgraph "Component Layer"
        HC["Headless Components<br/>(props-based)"]
        CC["Connected Components<br/>(context-based)"]
    end
    
    App --> Transport
    Transport --> Client
    Client --> InitDev
    InitDev --> Providers
    Providers --> PCP
    Providers --> CP
    Providers --> TP
    PCP --> CC
    PCP -.-> HC
    CP --> CC
    CP -.-> HC
```

**Manual Client Creation Example:**

```typescript
// Create transport
const transport = new SmallWebRTCTransport();

// Create client
const client = new PipecatClient({
  transport: transport,
  enableMic: true,
  enableCam: false,
});

// Initialize devices
await client.initDevices();

// Setup providers
<PipecatClientProvider client={client}>
  <ConversationProvider>
    <YourComponents />
  </ConversationProvider>
</PipecatClientProvider>
```

**Sources:** [docs/components/LiveComponent.tsx:103-112](), [examples/02-components/README.md:1-50]()

### Advantages of Direct Integration

| Advantage | Description |
|-----------|-------------|
| **Framework Agnostic** | Can integrate with any state management or framework |
| **Lifecycle Control** | Full control over connection, reconnection, disposal |
| **Custom Error Handling** | Implement custom error recovery strategies |
| **Advanced Configuration** | Access to all transport and client internals |
| **Testing** | Easier to mock and test individual components |

**Sources:** [examples/02-components/README.md:1-50]()

---

## Connected vs Headless Components

### Component Architecture

The Voice UI Kit provides two variants for most components: **connected** and **headless**. This distinction allows developers to choose between automatic context integration or explicit prop-based control.

```mermaid
graph TB
    subgraph "Connected Components"
        UAC["UserAudioControl"]
        UVC["UserVideoControl"]
        Conv["Conversation"]
        TI["TextInput"]
        
        PCP["PipecatClientProvider<br/>(required)"]
        ConvP["ConversationProvider<br/>(required)"]
        
        UAC -.->|"uses hooks"| PCP
        UVC -.->|"uses hooks"| PCP
        Conv -.->|"uses hooks"| PCP
        Conv -.->|"uses hooks"| ConvP
        TI -.->|"uses hooks"| PCP
    end
    
    subgraph "Headless Components"
        UACC["UserAudioComponent"]
        UVCC["UserVideoComponent"]
        TIC["TextInputComponent"]
        
        Props["All state via props"]
        
        UACC -->|"requires"| Props
        UVCC -->|"requires"| Props
        TIC -->|"requires"| Props
    end
```

**Sources:** [package/src/components/elements/UserAudioControl.tsx:54-100]() (referenced in diagram)

### Connected Components

Connected components automatically access the Pipecat client and conversation state through React Context:

**Characteristics:**
- Require `PipecatClientProvider` in ancestor tree
- Use hooks like `usePipecatClient()` internally
- Minimal props required
- Automatic state synchronization
- Cannot be used outside React Context

**Example Usage:**

```typescript
// Connected component requires PipecatClientProvider
<PipecatClientProvider client={client}>
  <UserAudioControl />
  {/* Component automatically accesses client via context */}
</PipecatClientProvider>
```

### Headless Components

Headless components accept all state as props, making them framework-agnostic:

**Characteristics:**
- No React Context dependency
- All state passed explicitly via props
- Can be used in any framework
- More verbose but more flexible
- Useful for custom integrations

**Example Usage:**

```typescript
// Headless component requires explicit props
<UserAudioComponent
  devices={availableDevices}
  selectedDevice={currentDevice}
  onDeviceChange={handleDeviceChange}
  isMuted={isMuted}
  onMuteToggle={handleMuteToggle}
  isEnabled={isEnabled}
/>
```

### Component Variant Mapping

| Connected Component | Headless Counterpart | Context Dependencies |
|---------------------|---------------------|----------------------|
| `UserAudioControl` | `UserAudioComponent` | `PipecatClientProvider` |
| `UserVideoControl` | `UserVideoComponent` | `PipecatClientProvider` |
| `TextInput` | `TextInputComponent` | `PipecatClientProvider`, `ConversationProvider` |
| `Conversation` | N/A (always connected) | `ConversationProvider` |

**Sources:** Based on component structure referenced in high-level diagrams

### When to Use Each Variant

| Scenario | Recommended Variant | Rationale |
|----------|-------------------|-----------|
| Using `PipecatAppBase` | Connected | Providers already setup |
| Using Templates | Connected | Built-in provider hierarchy |
| Custom framework integration | Headless | No React Context dependency |
| Testing | Headless | Easier to mock props |
| React with Context | Connected | Less boilerplate |
| Non-React framework | Headless | Framework agnostic |

---

## Integration Pattern Selection Guide

### Decision Tree

```mermaid
graph TB
    Start["Integration Need"]
    
    Q1{"Need standard UI<br/>with minimal customization?"}
    Q2{"Need full control over<br/>component composition?"}
    Q3{"Using React<br/>Context API?"}
    Q4{"Need framework-agnostic<br/>solution?"}
    
    Templates["Use Templates<br/>(ConsoleTemplate,<br/>WidgetTemplate)"]
    PABConn["Use PipecatAppBase<br/>+ Connected Components"]
    PABHead["Use PipecatAppBase<br/>+ Headless Components"]
    DirectConn["Direct Client<br/>+ Connected Components"]
    DirectHead["Direct Client<br/>+ Headless Components"]
    
    Start --> Q1
    Q1 -->|"Yes"| Templates
    Q1 -->|"No"| Q2
    Q2 -->|"No"| Q4
    Q2 -->|"Yes"| Q3
    Q3 -->|"Yes"| PABConn
    Q3 -->|"No"| PABHead
    Q4 -->|"Yes"| DirectHead
    Q4 -->|"No"| DirectConn
```

### Pattern Comparison Matrix

| Aspect | Templates | PipecatAppBase | Direct Client |
|--------|-----------|----------------|---------------|
| **Setup Time** | < 5 minutes | 10-15 minutes | 30+ minutes |
| **Code Lines** | 10-20 | 50-100 | 100-200 |
| **Flexibility** | Theme only | Full UI control | Complete control |
| **Learning Curve** | Minimal | Low | Moderate |
| **Provider Setup** | Automatic | Automatic | Manual |
| **Client Lifecycle** | Managed | Managed | Manual |
| **Component Choice** | Fixed | Free | Free |
| **Layout Control** | Fixed | Free | Free |
| **Transport Config** | Limited | Full | Full |
| **Error Handling** | Basic | Basic | Custom |

### Migration Path

Developers typically follow this progression as requirements evolve:

```mermaid
graph LR
    Stage1["Stage 1:<br/>Template Integration"]
    Stage2["Stage 2:<br/>PipecatAppBase<br/>+ Custom Layout"]
    Stage3["Stage 3:<br/>Direct Client<br/>+ Custom Integration"]
    
    Stage1 -->|"Need custom layout"| Stage2
    Stage2 -->|"Need custom lifecycle"| Stage3
    
    Stage1 -.->|"Can also jump directly"| Stage3
```

**Migration Example:**

1. **Start with Template** for rapid prototyping:
   - Uses `ConsoleTemplate`
   - 15 lines of code
   - Working UI in minutes

2. **Migrate to PipecatAppBase** when customization needed:
   - Keep managed lifecycle
   - Replace template with custom components
   - 50-75 lines of code

3. **Migrate to Direct Client** when advanced control required:
   - Full lifecycle management
   - Custom error handling
   - Framework-agnostic design
   - 100-150 lines of code

**Sources:** [README.md:1-167](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50]()

---

## Practical Examples

### Example 1: Template Integration

Fastest path to a working voice UI:

```typescript
import { ConsoleTemplate, ThemeProvider } from '@pipecat-ai/voice-ui-kit';
import '@pipecat-ai/voice-ui-kit/styles';

export default function App() {
  return (
    <ThemeProvider>
      <div className="w-full h-dvh bg-background">
        <ConsoleTemplate
          transportType="smallwebrtc"
          connectParams={{ webrtcUrl: '/api/offer' }}
        />
      </div>
    </ThemeProvider>
  );
}
```

**Sources:** [README.md:76-102](), [examples/01-console/README.md:1-44]()

### Example 2: PipecatAppBase with Custom UI

Balanced approach with managed lifecycle and custom components:

```typescript
import {
  PipecatAppBase,
  ConnectButton,
  UserAudioControl,
  VoiceVisualizer,
  ControlBar,
} from '@pipecat-ai/voice-ui-kit';

export default function Home() {
  return (
    <PipecatAppBase
      transportType="smallwebrtc"
      connectParams={{ webrtcUrl: "/api/offer" }}
      initDevicesOnMount={true}
    >
      {({ handleConnect, handleDisconnect, error }) => (
        <div className="container">
          <VoiceVisualizer participantType="bot" />
          <ControlBar>
            <UserAudioControl />
            <ConnectButton
              onConnect={handleConnect}
              onDisconnect={handleDisconnect}
            />
          </ControlBar>
          {error && <div className="error">{error}</div>}
        </div>
      )}
    </PipecatAppBase>
  );
}
```

**Sources:** [README.md:105-155](), [examples/04-vite/README.md:1-46]()

### Example 3: Direct Client Integration

Maximum control with manual setup:

```typescript
import { PipecatClient } from '@pipecat-ai/client-js';
import { PipecatClientProvider } from '@pipecat-ai/client-react';
import { SmallWebRTCTransport } from '@pipecat-ai/small-webrtc-transport';
import { 
  ConversationProvider,
  UserAudioControl,
  PlasmaVisualizer,
} from '@pipecat-ai/voice-ui-kit';
import { useState, useEffect } from 'react';

export default function App() {
  const [client, setClient] = useState<PipecatClient | null>(null);

  useEffect(() => {
    const transport = new SmallWebRTCTransport();
    const pcClient = new PipecatClient({
      transport,
      enableMic: true,
      enableCam: false,
    });
    
    pcClient.initDevices();
    setClient(pcClient);

    return () => {
      pcClient.disconnect();
    };
  }, []);

  if (!client) return <div>Loading...</div>;

  return (
    <PipecatClientProvider client={client}>
      <ConversationProvider>
        <PlasmaVisualizer />
        <UserAudioControl />
      </ConversationProvider>
    </PipecatClientProvider>
  );
}
```

**Sources:** [examples/02-components/README.md:1-50](), [docs/components/LiveComponent.tsx:103-112]()

### Example 4: Codec Configuration with SmallWebRTC

Advanced configuration using transport-specific features:

```typescript
// SmallWebRTC codec configuration example
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  transportOptions={{
    // SmallWebRTC-specific options
  }}
/>

// Internal codec setting (used by ConsoleTemplate)
// See: SmallWebRTCCodecSetter component
```

**Sources:** [package/src/templates/Console/SmallWebRTCCodecSetter.tsx:1-40]()

---

## Summary

The Voice UI Kit provides three distinct integration patterns:

1. **Templates**: Pre-built UIs with minimal configuration for rapid development
2. **PipecatAppBase**: Managed client lifecycle with full UI customization
3. **Direct Client**: Complete control over client initialization and integration

Each pattern serves different use cases, and developers can migrate between patterns as requirements evolve. The distinction between connected and headless components provides additional flexibility for framework-agnostic implementations.

**Key Takeaways:**

| Decision Point | Recommendation |
|----------------|----------------|
| Rapid prototyping | Use Templates |
| Custom UI with React | Use PipecatAppBase + Connected Components |
| Framework-agnostic | Use Direct Client + Headless Components |
| Testing | Use Headless Components |
| Production React app | Use PipecatAppBase + Connected Components |

**Sources:** [README.md:1-167](), [package/src/components/PipecatAppBase.tsx:1-323](), [docs/content/docs/hooks/PipecatAppBase.mdx:1-315](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [examples/04-vite/src/main.tsx](examples/04-vite/src/main.tsx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This document explains the state management architecture in the Voice UI Kit, focusing on conversation state and how it integrates with RTVI events from the Pipecat backend. For information about connection state management, see [Connection State Hooks](#5.1). For theme state management, see [Theme System](#6.1).

---

## Overview

The Voice UI Kit uses a layered state management architecture centered around a Zustand store that tracks conversation messages. RTVI events from the Pipecat backend flow through the `ConversationProvider`, which processes them and updates the store. React components access this state via the `usePipecatConversation` hook, which provides filtered and processed messages optimized for display.

The system handles:
- Real-time streaming text from both LLM and TTS sources
- Message creation, updates, and finalization
- Automatic message merging and filtering
- Dual text mode support (LLM vs TTS display)
- Message injection for programmatic control

**Sources:** [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/hooks/usePipecatConversation.ts:1-130]()

---

## Architecture Overview

```mermaid
graph TB
    subgraph "Backend"
        PipecatBackend["Pipecat Backend"]
    end
    
    subgraph "Transport Layer"
        RTVIEvents["RTVI Events<br/>(BotLlmText, UserTranscript, etc)"]
    end
    
    subgraph "State Management Layer"
        ConversationProvider["ConversationProvider<br/>package/src/components/ConversationProvider.tsx"]
        ConversationStore["useConversationStore<br/>package/src/stores/conversationStore.ts"]
    end
    
    subgraph "Hook Layer"
        usePipecatConversation["usePipecatConversation<br/>package/src/hooks/usePipecatConversation.ts"]
    end
    
    subgraph "Component Layer"
        Conversation["Conversation Component"]
        TextInput["TextInput Component"]
        CustomComponents["Custom Components"]
    end
    
    PipecatBackend -->|emits| RTVIEvents
    RTVIEvents -->|useRTVIClientEvent| ConversationProvider
    ConversationProvider -->|updates| ConversationStore
    ConversationProvider -->|provides| ConversationContext["ConversationContext<br/>(injectMessage)"]
    
    usePipecatConversation -->|reads| ConversationStore
    usePipecatConversation -->|uses| ConversationContext
    
    Conversation -->|uses| usePipecatConversation
    TextInput -->|uses| ConversationContext
    CustomComponents -->|uses| usePipecatConversation
    
    ConversationStore -->|stores| Messages["messages: ConversationMessage[]"]
    ConversationStore -->|stores| LLMStreams["llmTextStreams: Map<string, string>"]
    ConversationStore -->|stores| TTSStreams["ttsTextStreams: Map<string, string>"]
    ConversationStore -->|stores| Callbacks["messageCallbacks: Map<string, Function>"]
```

**Sources:** [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/hooks/usePipecatConversation.ts:1-130]()

---

## Conversation Store

The conversation store is implemented using Zustand and serves as the single source of truth for conversation state. It is defined in [package/src/stores/conversationStore.ts:127-472]().

### State Structure

| State Property | Type | Purpose |
|---------------|------|---------|
| `messages` | `ConversationMessage[]` | Array of conversation messages, sorted chronologically |
| `messageCallbacks` | `Map<string, (message: ConversationMessage) => void>` | Registry of callbacks invoked when messages are added or updated |
| `llmTextStreams` | `Map<string, string>` | Accumulated text from LLM streaming events, keyed by message ID |
| `ttsTextStreams` | `Map<string, string>` | Accumulated text from TTS streaming events, keyed by message ID |

### Store Actions

| Action | Parameters | Purpose |
|--------|-----------|---------|
| `clearMessages` | - | Resets all messages and text streams |
| `addMessage` | `message: Omit<ConversationMessage, "createdAt" \| "updatedAt">` | Adds a new message to the conversation |
| `updateLastMessage` | `role: "user" \| "assistant"`, `updates: Partial<ConversationMessage>` | Updates the most recent message for the given role |
| `finalizeLastMessage` | `role: "user" \| "assistant"` | Marks the last message as final, removing it if empty |
| `removeEmptyLastMessage` | `role: "user" \| "assistant"` | Removes the last message if it contains no content |
| `injectMessage` | `message: { role, parts }` | Programmatically adds a message, bypassing RTVI event flow |
| `upsertUserTranscript` | `text: string \| ReactNode`, `final: boolean` | Creates or updates user transcript messages |
| `updateAssistantText` | `text: string`, `final: boolean`, `source: "llm" \| "tts"` | Appends text to assistant message streams |
| `startAssistantLlmStream` | - | Initializes a new assistant message for LLM streaming |
| `registerMessageCallback` | `id: string`, `callback?: Function` | Registers a callback for message updates |
| `unregisterMessageCallback` | `id: string` | Removes a registered callback |

**Sources:** [package/src/stores/conversationStore.ts:127-472]()

### Message Processing

The store includes helper functions that process messages for display:

```mermaid
graph LR
    RawMessages["Raw Messages"]
    SortedMessages["Sorted Messages<br/>(sortByCreatedAt)"]
    FilteredMessages["Filtered Messages<br/>(filterEmptyMessages)"]
    MergedMessages["Merged Messages<br/>(mergeMessages)"]
    FinalMessages["Final Messages"]
    
    RawMessages --> SortedMessages
    SortedMessages --> FilteredMessages
    FilteredMessages --> MergedMessages
    MergedMessages --> FinalMessages
```

- **`sortByCreatedAt`** [package/src/stores/conversationStore.ts:46-51](): Orders messages chronologically by creation timestamp
- **`filterEmptyMessages`** [package/src/stores/conversationStore.ts:61-74](): Removes empty placeholder messages that have been superseded
- **`mergeMessages`** [package/src/stores/conversationStore.ts:76-111](): Combines consecutive messages from the same role if created within 30 seconds

**Sources:** [package/src/stores/conversationStore.ts:46-111]()

---

## RTVI Event Processing

The `ConversationProvider` subscribes to RTVI events and translates them into store actions. It wraps the application component tree and must be used within a `PipecatClientProvider`.

### Event Subscription Flow

```mermaid
sequenceDiagram
    participant Backend as Pipecat Backend
    participant RTVI as RTVI Client
    participant Provider as ConversationProvider
    participant Store as useConversationStore
    participant Components as UI Components
    
    Backend->>RTVI: RTVIEvent.BotLlmStarted
    RTVI->>Provider: useRTVIClientEvent
    Provider->>Store: startAssistantLlmStream()
    Store->>Components: State update
    
    Backend->>RTVI: RTVIEvent.BotLlmText
    RTVI->>Provider: useRTVIClientEvent(data.text)
    Provider->>Store: updateAssistantText(text, false, "llm")
    Store->>Components: State update
    
    Backend->>RTVI: RTVIEvent.BotLlmStopped
    RTVI->>Provider: useRTVIClientEvent
    Provider->>Store: finalizeLastMessage("assistant")
    Store->>Components: State update
    
    Backend->>RTVI: RTVIEvent.UserTranscript
    RTVI->>Provider: useRTVIClientEvent(data.text, data.final)
    Provider->>Store: upsertUserTranscript(text, final)
    Store->>Components: State update
```

**Sources:** [package/src/components/ConversationProvider.tsx:22-133]()

### Event Handlers

| RTVI Event | Handler Action | Location |
|-----------|----------------|----------|
| `RTVIEvent.Connected` | `clearMessages()` | [package/src/components/ConversationProvider.tsx:38-40]() |
| `RTVIEvent.BotLlmStarted` | `startAssistantLlmStream()` | [package/src/components/ConversationProvider.tsx:42-46]() |
| `RTVIEvent.BotLlmText` | `updateAssistantText(data.text, false, "llm")` | [package/src/components/ConversationProvider.tsx:48-50]() |
| `RTVIEvent.BotLlmStopped` | `finalizeLastMessage("assistant")` | [package/src/components/ConversationProvider.tsx:52-54]() |
| `RTVIEvent.BotTtsStarted` | `addMessage({ role: "assistant", ... })` if needed | [package/src/components/ConversationProvider.tsx:56-74]() |
| `RTVIEvent.BotTtsText` | `updateAssistantText(data.text, false, "tts")` | [package/src/components/ConversationProvider.tsx:76-78]() |
| `RTVIEvent.BotTtsStopped` | `finalizeLastMessage("assistant")` | [package/src/components/ConversationProvider.tsx:80-90]() |
| `RTVIEvent.UserStartedSpeaking` | Clear timeout, cancel cleanup | [package/src/components/ConversationProvider.tsx:92-95]() |
| `RTVIEvent.UserTranscript` | `upsertUserTranscript(data.text, data.final)` | [package/src/components/ConversationProvider.tsx:97-104]() |
| `RTVIEvent.UserStoppedSpeaking` | Schedule cleanup of empty messages | [package/src/components/ConversationProvider.tsx:106-121]() |

**Sources:** [package/src/components/ConversationProvider.tsx:38-121]()

---

## Message Lifecycle

Messages progress through several states from creation to finalization.

```mermaid
stateDiagram-v2
    [*] --> Created: addMessage() or upsertUserTranscript()
    Created --> Streaming: updateAssistantText() or upsertUserTranscript()
    Streaming --> Streaming: More text chunks
    Streaming --> Finalized: finalizeLastMessage()
    Streaming --> Removed: removeEmptyLastMessage()<br/>(if empty)
    Finalized --> Merged: mergeMessages()<br/>(if consecutive same role)
    Finalized --> [*]
    Merged --> [*]
    Removed --> [*]
```

**Sources:** [package/src/stores/conversationStore.ts:154-471]()

### Message Structure

Each message conforms to the `ConversationMessage` interface [package/src/types/conversation.ts:9-15]():

```typescript
interface ConversationMessage {
  role: "user" | "assistant" | "system";
  final?: boolean;
  parts: ConversationMessagePart[];
  createdAt: string;
  updatedAt?: string;
}
```

Each message part [package/src/types/conversation.ts:3-7]():

```typescript
interface ConversationMessagePart {
  text: string | ReactNode;
  final: boolean;
  createdAt: string;
}
```

**Sources:** [package/src/types/conversation.ts:1-21]()

### Creation Patterns

#### User Messages

User messages are created via `upsertUserTranscript` [package/src/stores/conversationStore.ts:289-356]():

1. If the last user message is not finalized, update it with new transcript text
2. Otherwise, create a new user message
3. Set `final: true` when transcript is complete

#### Assistant Messages

Assistant messages are created in two ways:

1. **LLM streaming**: `startAssistantLlmStream()` [package/src/stores/conversationStore.ts:419-471]() creates a new message before LLM text arrives
2. **TTS streaming**: Message created when `BotTtsStarted` fires if no unfinal assistant message exists [package/src/components/ConversationProvider.tsx:56-74]()

#### System/Injected Messages

Messages can be programmatically injected via `injectMessage` [package/src/stores/conversationStore.ts:268-287]():

```typescript
injectMessage({
  role: "system",
  parts: [{ text: "Connection established", final: true, createdAt: new Date().toISOString() }]
});
```

**Sources:** [package/src/stores/conversationStore.ts:154-471](), [package/src/components/ConversationProvider.tsx:22-133]()

---

## Text Mode System

The Voice UI Kit supports two text display modes to handle the fact that LLM text generation and TTS speech output may differ in timing and content.

### Dual Stream Architecture

```mermaid
graph TB
    subgraph "RTVI Events"
        LLMEvent["RTVIEvent.BotLlmText"]
        TTSEvent["RTVIEvent.BotTtsText"]
    end
    
    subgraph "Store State"
        LLMMap["llmTextStreams<br/>Map&lt;messageId, string&gt;"]
        TTSMap["ttsTextStreams<br/>Map&lt;messageId, string&gt;"]
        Messages["messages: ConversationMessage[]"]
    end
    
    subgraph "Hook Processing"
        Hook["usePipecatConversation"]
        TextMode["textMode: 'llm' | 'tts'"]
    end
    
    subgraph "Output"
        DisplayMessages["Processed Messages<br/>with selected text stream"]
    end
    
    LLMEvent -->|updateAssistantText| LLMMap
    TTSEvent -->|updateAssistantText| TTSMap
    
    LLMMap --> Hook
    TTSMap --> Hook
    Messages --> Hook
    TextMode --> Hook
    
    Hook --> DisplayMessages
```

**Sources:** [package/src/stores/conversationStore.ts:10-12](), [package/src/hooks/usePipecatConversation.ts:52-123]()

### Text Stream Storage

Assistant text is accumulated in separate maps based on source:

- **`llmTextStreams`**: Stores text as generated by the LLM [package/src/stores/conversationStore.ts:395-397]()
- **`ttsTextStreams`**: Stores text as spoken by the TTS [package/src/stores/conversationStore.ts:398-406]()

Both maps use the message's `createdAt` timestamp as the key. The store action `updateAssistantText` [package/src/stores/conversationStore.ts:358-417]() appends text to the appropriate stream.

**TTS text handling** [package/src/stores/conversationStore.ts:398-406](): Adds spaces between chunks to ensure proper word separation since TTS text arrives in discrete spoken segments.

**Sources:** [package/src/stores/conversationStore.ts:358-417]()

### Text Mode Selection

The `usePipecatConversation` hook accepts a `textMode` parameter [package/src/hooks/usePipecatConversation.ts:31-32]():

```typescript
const { messages } = usePipecatConversation({ textMode: "llm" }); // or "tts"
```

The hook processes messages [package/src/hooks/usePipecatConversation.ts:85-117]() by:

1. For each assistant message, selecting the appropriate text stream based on `textMode`
2. Converting the text stream into message parts
3. Preserving user and system messages unchanged

This allows components to switch between viewing LLM-generated text (faster, shows thinking) and TTS-spoken text (matches audio output).

**Sources:** [package/src/hooks/usePipecatConversation.ts:52-123]()

### Usage in Components

The `Conversation` component [package/src/components/elements/Conversation.tsx:56-100]() accepts a `textMode` prop and passes it to the hook. The `ConversationPanel` [package/src/components/panels/ConversationPanel.tsx:32-96]() provides UI to toggle between modes.

**Sources:** [package/src/components/elements/Conversation.tsx:92-134](), [package/src/components/panels/ConversationPanel.tsx:45-110]()

---

## React Integration

### Context Provider

The `ConversationProvider` [package/src/components/ConversationProvider.tsx:22-133]() provides a React context that exposes:

```typescript
interface ConversationContextValue {
  messages: ConversationMessage[];
  injectMessage: (message: { role, parts }) => void;
}
```

Components access this context via `useConversationContext()` [package/src/components/ConversationProvider.tsx:135-143]().

**Sources:** [package/src/components/ConversationProvider.tsx:10-143]()

### Primary Hook: usePipecatConversation

The `usePipecatConversation` hook [package/src/hooks/usePipecatConversation.ts:52-123]() provides the main interface for accessing conversation state:

```typescript
interface Props {
  onMessageAdded?: (message: ConversationMessage) => void;
  textMode?: "llm" | "tts";
}

const {
  messages,      // Filtered and processed messages ready for display
  injectMessage  // Function to programmatically add messages
} = usePipecatConversation({ textMode: "llm", onMessageAdded: callback });
```

#### Message Callback System

Components can register callbacks to be notified of message updates [package/src/hooks/usePipecatConversation.ts:63-77]():

1. Each hook instance generates a unique ID via `useId()`
2. The callback is registered with the store on mount
3. The callback is unregistered on unmount
4. All registered callbacks are invoked when messages are added or updated [package/src/stores/conversationStore.ts:113-125]()

**Sources:** [package/src/hooks/usePipecatConversation.ts:52-123](), [package/src/stores/conversationStore.ts:113-125]()

---

## Component Integration

### Conversation Component

The `Conversation` component [package/src/components/elements/Conversation.tsx:92-258]() demonstrates full integration with state management:

```mermaid
graph TB
    ConvComponent["Conversation Component"]
    Hook["usePipecatConversation"]
    TransportState["usePipecatClientTransportState"]
    Store["useConversationStore"]
    
    ConvComponent -->|"{ textMode }"| Hook
    ConvComponent --> TransportState
    Hook -->|reads| Store
    Hook -->|"returns { messages }"| ConvComponent
    
    Store -->|"messages[]"| Hook
    Store -->|"llmTextStreams"| Hook
    Store -->|"ttsTextStreams"| Hook
    
    ConvComponent -->|renders| MessageContainer["MessageContainer<br/>(for each message)"]
    ConvComponent -->|includes| TextInputComp["TextInput<br/>(optional)"]
```

**Sources:** [package/src/components/elements/Conversation.tsx:1-263]()

### TextInput Component

The `TextInput` component [package/src/components/elements/TextInput.tsx:154-211]() integrates with state management by:

1. Using `useConversationContext()` to get `injectMessage` [package/src/components/elements/TextInput.tsx:170]()
2. Injecting user messages before sending to backend [package/src/components/elements/TextInput.tsx:179-191]()
3. Sending text via `client.sendText()` [package/src/components/elements/TextInput.tsx:194]()

The `noInject` prop [package/src/components/elements/TextInput.tsx:165]() allows disabling automatic injection for custom handling.

**Sources:** [package/src/components/elements/TextInput.tsx:154-211]()

---

## State Flow Summary

```mermaid
graph TB
    subgraph "Input Sources"
        RTVIEvents["RTVI Events<br/>(from backend)"]
        UserActions["User Actions<br/>(TextInput, etc)"]
    end
    
    subgraph "Processing Layer"
        Provider["ConversationProvider<br/>Event handlers"]
        StoreActions["Store Actions<br/>(updateAssistantText,<br/>upsertUserTranscript, etc)"]
    end
    
    subgraph "Storage Layer"
        ZustandStore["Zustand Store"]
        Messages["messages[]"]
        LLMStreams["llmTextStreams"]
        TTSStreams["ttsTextStreams"]
        Callbacks["messageCallbacks"]
    end
    
    subgraph "Access Layer"
        Hook["usePipecatConversation"]
        Processing["Message Processing<br/>(sort, filter, merge)"]
        TextModeLogic["Text Mode Logic<br/>(select LLM or TTS)"]
    end
    
    subgraph "Output"
        Components["React Components<br/>(Conversation, etc)"]
    end
    
    RTVIEvents --> Provider
    UserActions --> StoreActions
    Provider --> StoreActions
    
    StoreActions --> ZustandStore
    ZustandStore --> Messages
    ZustandStore --> LLMStreams
    ZustandStore --> TTSStreams
    ZustandStore --> Callbacks
    
    Messages --> Hook
    LLMStreams --> Hook
    TTSStreams --> Hook
    
    Hook --> Processing
    Hook --> TextModeLogic
    Processing --> Components
    TextModeLogic --> Components
    
    Callbacks -->|notify| Components
```

**Sources:** [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/hooks/usePipecatConversation.ts:1-130]()

---

# Page: External Dependencies

# External Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [package.json](package.json)
- [package/src/components/PipecatAppBase.tsx](package/src/components/PipecatAppBase.tsx)
- [package/src/templates/Console/SmallWebRTCCodecSetter.tsx](package/src/templates/Console/SmallWebRTCCodecSetter.tsx)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the external libraries and SDKs that the Voice UI Kit integrates with, focusing on the Pipecat Client SDK, WebRTC transport layers, and their configuration. For information about internal state management, see [State Management](#3.2). For details on the build system dependencies, see [Dependencies & Package Management](#8.4).

---

## Overview

The Voice UI Kit abstracts the complexities of real-time voice AI communication by integrating with the Pipecat Client SDK and transport libraries. The kit acts as a UI layer on top of these external dependencies, providing React components that consume and expose their functionality.

### Core External Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/client-js` | ^1.4.0 | Core Pipecat client for RTVI protocol communication |
| `@pipecat-ai/client-react` | ^1.1.0 | React-specific hooks and providers for Pipecat |
| `@pipecat-ai/small-webrtc-transport` | ^1.5.0 | Lightweight WebRTC transport implementation |
| `@pipecat-ai/daily-transport` | ^1.4.0 | Daily.co-based transport implementation |
| `@daily-co/daily-js` | ^0.84.0 | Daily.co SDK (peer dependency for daily-transport) |

**Sources:** [package.json:11-17](), [pnpm-lock.yaml:14-19](), [package/package.json:418-429]()

---

## Pipecat Client SDK

The Pipecat Client SDK provides the foundation for all voice AI interactions. The Voice UI Kit depends on two packages from this SDK:

### @pipecat-ai/client-js

The core client library that handles:
- **RTVI Protocol**: Real-time Voice Interaction protocol for bidirectional communication
- **Connection Management**: State machine for connection lifecycle (initialized → connecting → connected → disconnected)
- **Event Streaming**: Emits RTVI events such as `BotLlmText`, `UserTranscript`, `BotReady`, `BotStopped`
- **Device Management**: Initializes and manages audio/video devices via `initDevices()`
- **Session Control**: Provides `startBot()` and `connect()` methods for session initiation

The `PipecatClient` class is instantiated in [package/src/components/PipecatAppBase.tsx:227-232]():

```typescript
const pcClient = new PipecatClient({
  enableCam: false,
  enableMic: true,
  transport: transport,
  ...clientOptions,
});
```

**Key Types and Interfaces:**

| Export | Purpose |
|--------|---------|
| `PipecatClient` | Main client class for managing voice AI sessions |
| `PipecatClientOptions` | Configuration interface for client initialization |
| `TransportConnectionParams` | Parameters passed to `connect()` method |
| `APIRequest` | Type for `startBot()` request payload |

**Sources:** [package/src/components/PipecatAppBase.tsx:3-14]()

### @pipecat-ai/client-react

React-specific integration layer that provides:
- **Context Provider**: `PipecatClientProvider` wraps components with client access
- **Audio Playback**: `PipecatClientAudio` component handles bot audio output
- **React Hooks**: Pre-built hooks for common client interactions (consumed by Voice UI Kit's own hooks)

The Voice UI Kit wraps all components with `PipecatClientProvider` in [package/src/components/PipecatAppBase.tsx:309-314]():

```typescript
<PipecatClientProvider client={client!}>
  <ConversationProvider>
    {typeof children === "function" ? children(passedProps) : children}
    {!noAudioOutput && <PipecatClientAudio />}
  </ConversationProvider>
</PipecatClientProvider>
```

**Sources:** [package/src/components/PipecatAppBase.tsx:16-18](), [package/src/components/PipecatAppBase.tsx:309-314]()

---

## Transport Layer

The Voice UI Kit supports two transport implementations, both of which abstract WebRTC connection establishment and media streaming. Applications choose one transport at runtime.

### Transport Architecture

```mermaid
graph TB
    subgraph "Voice UI Kit"
        PAB["PipecatAppBase"]
        CT["createTransport()"]
        LT["loadTransport()"]
    end
    
    subgraph "Transport Packages"
        SWRTC["@pipecat-ai/small-webrtc-transport<br/>SmallWebRTCTransport"]
        DTRAN["@pipecat-ai/daily-transport<br/>DailyTransport"]
    end
    
    subgraph "Platform SDKs"
        DailyJS["@daily-co/daily-js<br/>DailyCall"]
        WebRTC["Browser WebRTC APIs<br/>RTCPeerConnection"]
    end
    
    subgraph "Backend"
        PipecatServer["Pipecat Backend<br/>WebRTC Endpoint"]
        STUNServers["STUN/TURN Servers<br/>ICE Servers"]
    end
    
    PAB -->|"transportType prop"| CT
    CT -->|"dynamic import"| LT
    LT -.->|"if 'smallwebrtc'"| SWRTC
    LT -.->|"if 'daily'"| DTRAN
    
    SWRTC -->|"uses"| WebRTC
    DTRAN -->|"uses"| DailyJS
    DailyJS -->|"wraps"| WebRTC
    
    SWRTC -->|"signaling"| PipecatServer
    DTRAN -->|"signaling"| PipecatServer
    
    WebRTC -->|"ICE candidates"| STUNServers
```

**Diagram: Transport Selection and WebRTC Stack**

**Sources:** [package/src/components/PipecatAppBase.tsx:222-225](), [package/src/lib/transports.ts]()

### Small WebRTC Transport

**Package**: `@pipecat-ai/small-webrtc-transport`

A minimal WebRTC transport that directly uses browser `RTCPeerConnection` APIs. Suitable for applications that need:
- Direct control over WebRTC configuration
- Custom STUN/TURN server configuration
- Minimal bundle size (no additional platform SDKs)

**Configuration Options** (`SmallWebRTCTransportConstructorOptions`):
- `iceServers`: Array of STUN/TURN servers for NAT traversal
- Codec preferences (audio/video)
- Media constraints

The Voice UI Kit dynamically configures ICE servers in [package/src/components/PipecatAppBase.tsx:182-194]():

```typescript
if (transportType === "smallwebrtc") {
  // Check if response has ICEServers
  if (
    typeof response === "object" &&
    response !== null &&
    "iceConfig" in response
  ) {
    const iceConfig = response.iceConfig as {
      iceServers: RTCIceServer[];
    };
    (client.transport as SmallWebRTCTransport).iceServers =
      iceConfig.iceServers;
  }
}
```

**Codec Configuration**: The `SmallWebRTCCodecSetter` component allows runtime codec selection. See [package/src/templates/Console/SmallWebRTCCodecSetter.tsx:12-39]().

**Sources:** [package/src/components/PipecatAppBase.tsx:19-23](), [package/src/components/PipecatAppBase.tsx:182-194](), [package/src/templates/Console/SmallWebRTCCodecSetter.tsx:1-40]()

### Daily Transport

**Package**: `@pipecat-ai/daily-transport`

A transport implementation that uses the Daily.co platform for WebRTC connections. This transport:
- Leverages Daily.co's global infrastructure for reliable connections
- Provides built-in TURN servers (no configuration needed)
- Offers additional features like recording, transcription, and SFU routing

**Configuration Options** (`DailyTransportConstructorOptions`):
- Daily room URL or meeting token
- Daily call object configuration
- Media device preferences

**Peer Dependency**: Requires `@daily-co/daily-js` SDK, which the Voice UI Kit includes as a root workspace dependency [package.json:12]().

**Sources:** [package/src/components/PipecatAppBase.tsx:19](), [package.json:12](), [pnpm-lock.yaml:11-13]()

### Transport Creation Flow

The Voice UI Kit uses dynamic imports to load transports, reducing initial bundle size:

```mermaid
sequenceDiagram
    participant PAB as PipecatAppBase
    participant CT as createTransport()
    participant LT as loadTransport()
    participant Pkg as Transport Package
    participant Client as PipecatClient
    
    PAB->>CT: createTransport(type, options)
    CT->>LT: loadTransport(type)
    
    alt type === "smallwebrtc"
        LT->>Pkg: import('@pipecat-ai/small-webrtc-transport')
        Pkg-->>LT: { SmallWebRTCTransport }
        LT->>LT: new SmallWebRTCTransport(options)
    else type === "daily"
        LT->>Pkg: import('@pipecat-ai/daily-transport')
        Pkg-->>LT: { DailyTransport }
        LT->>LT: new DailyTransport(options)
    end
    
    LT-->>CT: transport instance
    CT-->>PAB: transport instance
    
    PAB->>Client: new PipecatClient({ transport })
    Client-->>PAB: client instance
```

**Diagram: Dynamic Transport Loading Sequence**

**Sources:** [package/src/lib/transports.ts](), [package/src/components/PipecatAppBase.tsx:217-246]()

---

## WebRTC Connection Establishment

The Voice UI Kit orchestrates WebRTC connections through the following lifecycle:

### Connection Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant PAB as PipecatAppBase
    participant Client as PipecatClient
    participant Transport as Transport Layer
    participant Backend as Pipecat Backend
    participant STUN as STUN/TURN Servers
    
    App->>PAB: Mount with transportType
    PAB->>PAB: createTransport()
    PAB->>Client: new PipecatClient({ transport })
    PAB->>Client: initDevices()<br/>(if initDevicesOnMount)
    
    App->>PAB: handleConnect()
    
    alt startBotParams provided
        PAB->>Client: startBot(params)
        Client->>Backend: POST /startBot
        Backend-->>Client: { iceConfig, roomUrl, ... }
        PAB->>Transport: Configure ICE servers
    end
    
    PAB->>Client: connect(params)
    Client->>Transport: establish()
    
    Transport->>STUN: Send STUN binding request
    STUN-->>Transport: External address
    
    Transport->>Backend: WebRTC offer (SDP)
    Backend-->>Transport: WebRTC answer (SDP)
    
    Transport->>Backend: ICE candidates
    Backend-->>Transport: ICE candidates
    
    Transport->>Transport: ICE negotiation
    Transport-->>Client: connection established
    
    Client->>Client: State: connected
    
    loop Media Streaming
        Backend->>Transport: RTP audio/video packets
        Transport-->>Client: Media tracks
        Transport->>Backend: RTP audio packets
    end
```

**Diagram: Complete WebRTC Connection Lifecycle**

**Sources:** [package/src/components/PipecatAppBase.tsx:173-211](), [package/src/components/PipecatAppBase.tsx:267-277]()

### Connection Parameters

**For `startBot()` method** [package/src/components/PipecatAppBase.tsx:176-180]():
- `requestData`: Application-specific data sent to backend
- Additional `APIRequest` fields

**Response handling** [package/src/components/PipecatAppBase.tsx:181-199]():
- Backend returns `TransportConnectionParams` with:
  - `iceConfig.iceServers`: STUN/TURN configuration
  - `roomUrl` or `token`: Transport-specific connection details
- Optional `startBotResponseTransformer` can modify response before connection

**For direct `connect()` method** [package/src/components/PipecatAppBase.tsx:201]():
- Uses `connectParams` prop directly
- Application must provide all required transport parameters

**Sources:** [package/src/components/PipecatAppBase.tsx:30-37](), [package/src/components/PipecatAppBase.tsx:173-211]()

---

## React Integration Dependencies

Beyond the Pipecat SDK, the Voice UI Kit depends on the React ecosystem:

### Core React

| Package | Version | Purpose |
|---------|---------|---------|
| `react` | ^19.2.1 | UI framework |
| `react-dom` | ^19.2.1 | DOM renderer |

**Sources:** [package.json:15-16]()

### State Management

| Package | Version | Purpose |
|---------|---------|---------|
| `zustand` | ^5.0.8 | Conversation state store |

The Voice UI Kit uses Zustand for conversation history. See [State Management](#3.2) for details.

**Sources:** [package/package.json:405-407](), [package/src/stores/conversationStore.ts]()

### UI Primitives

The Voice UI Kit uses Radix UI for accessible, unstyled components:

| Package | Purpose |
|---------|---------|
| `@radix-ui/react-dropdown-menu` | Dropdown menus (device selection) |
| `@radix-ui/react-popover` | Popover overlays |
| `@radix-ui/react-progress` | Progress indicators |
| `@radix-ui/react-select` | Select inputs |
| `@radix-ui/react-slot` | Composition utility |
| `@radix-ui/react-tabs` | Tab navigation |
| `@radix-ui/react-tooltip` | Tooltips |

These are wrapped by the Voice UI Kit's own component API.

**Sources:** [package/package.json:357-380]()

### Styling Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `tailwindcss` | ^4.1.13 | Utility-first CSS framework |
| `tailwind-merge` | ^3.3.1 | Utility class merging |
| `clsx` | ^2.1.1 | Conditional class names |
| `class-variance-authority` | ^0.7.1 | Component variant system |

**Sources:** [package.json:17](), [package/package.json:384-404]()

### Visualization Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `chart.js` | ^4.5.0 | Chart rendering |
| `react-chartjs-2` | ^5.3.0 | React wrapper for Chart.js |
| `three` | ^0.160.1 | 3D graphics (WebGL visualizations) |

Used by `VoiceVisualizer` and `PlasmaVisualizer` components.

**Sources:** [package/package.json:381-398](), [package/package.json:475-477]()

---

## Dependency Version Management

The Voice UI Kit uses a monorepo structure with specific version constraints:

### Peer Dependencies

Applications using the Voice UI Kit must install:
- `@pipecat-ai/client-js`: ^1.4.0
- `@pipecat-ai/client-react`: ^1.1.0
- One transport package (smallwebrtc or daily)
- `react`: ^19.2.1
- `react-dom`: ^19.2.1

These are declared as peer dependencies to avoid version conflicts.

### Workspace Dependencies

Examples reference the core package using `workspace:*`:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

This enables local development without publishing.

**Sources:** [examples/01-console/package.json:12](), [examples/02-components/package.json:12](), [docs/package.json:14]()

### Optional Dependencies

Daily transport is optional. Applications can exclude it if using only Small WebRTC:

```json
{
  "dependencies": {
    "@pipecat-ai/small-webrtc-transport": "^1.5.0"
  },
  "optionalDependencies": {
    "@pipecat-ai/daily-transport": "^1.4.0",
    "@daily-co/daily-js": "^0.84.0"
  }
}
```

**Sources:** [package/package.json:424-429]()

---

## Integration Points in Code

### Client Initialization

**Primary location**: [package/src/components/PipecatAppBase.tsx:217-260]()

Key steps:
1. `createTransport()` dynamically imports transport package
2. `new PipecatClient()` instantiates client with transport
3. `initDevices()` initializes media devices (if `initDevicesOnMount` enabled)
4. `startAndConnect()` or manual `handleConnect()` establishes connection

### Context Propagation

**Provider hierarchy** [package/src/components/PipecatAppBase.tsx:308-321]():

```
ThemeProvider (optional)
└── PipecatClientProvider
    └── ConversationProvider
        └── Application components
            └── PipecatClientAudio (bot audio output)
```

### Hook Access

Components access external dependencies through hooks:
- `usePipecatClient()` - Access `PipecatClient` instance
- `usePipecatConnectionState()` - Read connection state
- Custom hooks wrap client methods

**Sources:** [package/src/hooks/]()

---

## Version Compatibility Matrix

| Voice UI Kit | client-js | client-react | small-webrtc | daily-transport |
|--------------|-----------|--------------|--------------|-----------------|
| 0.7.x        | ^1.4.0    | ^1.1.0       | ^1.5.0       | ^1.4.0          |

The Voice UI Kit maintains compatibility with the latest stable releases of Pipecat packages.

**Sources:** [package/package.json:418-429](), [CHANGELOG.md]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package/package.json](package/package.json)
- [package/src/components/elements/MessageContainer.tsx](package/src/components/elements/MessageContainer.tsx)
- [package/src/components/elements/MessageContent.tsx](package/src/components/elements/MessageContent.tsx)
- [package/src/components/elements/MessageRole.tsx](package/src/components/elements/MessageRole.tsx)
- [package/src/components/elements/index.ts](package/src/components/elements/index.ts)

</details>



This page provides an overview of the Voice UI Kit component library architecture, explaining the categorization system that distinguishes between templates, connected components, headless components, and UI primitives. It describes how these component types serve different integration needs and work together to provide flexible voice UI implementations.

For detailed documentation of individual components, see the subsections: [Templates](#4.1), [PipecatAppBase](#4.2), [Media Device Components](#4.3), [Conversation Components](#4.4), [Panel Components](#4.5), [Visualizers](#4.6), and [UI Primitives](#4.7). For information about the integration patterns that use these components, see [Integration Patterns](#3.1). For styling and theming capabilities, see [Styling & Theming](#6).

## Component Architecture

The Voice UI Kit organizes components into a layered architecture where higher-level abstractions build upon lower-level primitives. This design enables developers to choose their preferred level of abstraction, from complete pre-built templates to granular headless components.

### Layered Component Structure

```mermaid
graph TB
    subgraph "Layer 1: Templates"
        ConsoleTemplate["ConsoleTemplate"]
        WidgetTemplate["WidgetTemplate"]
    end
    
    subgraph "Layer 2: Connected Components"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
        Conversation["Conversation"]
        TextInput["TextInput"]
        TranscriptOverlay["TranscriptOverlay"]
    end
    
    subgraph "Layer 3: Headless Components"
        UserAudioComponent["UserAudioComponent"]
        UserVideoComponent["UserVideoComponent"]
        UserScreenComponent["UserScreenComponent"]
        TextInputComponent["TextInputComponent"]
    end
    
    subgraph "Layer 4: UI Primitives"
        Button["Button"]
        Card["Card"]
        Badge["Badge"]
        Dialog["Dialog"]
        Progress["Progress"]
        LED["LED"]
    end
    
    subgraph "Integration Dependencies"
        PipecatClientProvider["PipecatClientProvider"]
        ConversationStore["conversationStore"]
        Hooks["usePipecatConnectionState<br/>usePipecatConversation"]
    end
    
    ConsoleTemplate --> UserAudioControl
    ConsoleTemplate --> UserVideoControl
    ConsoleTemplate --> Conversation
    ConsoleTemplate --> Button
    ConsoleTemplate --> Card
    
    WidgetTemplate --> UserAudioControl
    WidgetTemplate --> Conversation
    
    UserAudioControl --> PipecatClientProvider
    UserVideoControl --> PipecatClientProvider
    Conversation --> ConversationStore
    Conversation --> Hooks
    
    UserAudioComponent -.->|"state via props"| UserAudioControl
    UserVideoComponent -.->|"state via props"| UserVideoControl
    TextInputComponent -.->|"state via props"| TextInput
    
    UserAudioControl --> Button
    Conversation --> Card
    TextInput --> Button
```

**Sources:** [CHANGELOG.md:1-112](), [package/src/components/elements/index.ts:1-22]()

### Component Categories

The library provides four distinct component categories, each serving a different integration pattern:

| Category | Integration Level | Pipecat Dependency | State Management | Example Components |
|----------|------------------|-------------------|-----------------|-------------------|
| **Templates** | Highest | Required via `PipecatAppBase` | Fully managed | `ConsoleTemplate`, `WidgetTemplate` |
| **Connected Components** | High | Required via `PipecatClientProvider` | Automatic via hooks | `UserAudioControl`, `Conversation`, `TextInput` |
| **Headless Components** | Low | None | Manual via props | `UserAudioComponent`, `UserVideoComponent`, `TextInputComponent` |
| **UI Primitives** | Lowest | None | Self-contained | `Button`, `Card`, `Badge`, `Dialog`, `Progress`, `LED` |

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:62-79]()

## Component Taxonomy

The following diagram maps component categories to their actual exported names in the codebase, showing the complete component taxonomy and file organization.

```mermaid
graph TB
    subgraph "package/src/components"
        subgraph "templates/"
            CT["ConsoleTemplate.tsx"]
            WT["WidgetTemplate.tsx"]
        end
        
        subgraph "elements/"
            subgraph "Media Controls"
                UAC["UserAudioControl.tsx"]
                UVC["UserVideoControl.tsx"]
                USC["UserScreenControl.tsx"]
                UAOC["UserAudioOutputControl.tsx"]
            end
            
            subgraph "Conversation"
                Conv["Conversation.tsx"]
                TI["TextInput.tsx"]
                TO["TranscriptOverlay.tsx"]
                MC["MessageContainer.tsx"]
                MCont["MessageContent.tsx"]
                MR["MessageRole.tsx"]
            end
            
            subgraph "Panels"
                CP["ConversationPanel.tsx"]
                IP["InfoPanel.tsx"]
            end
            
            subgraph "Visualization"
                VV["VoiceVisualizer.tsx"]
            end
            
            subgraph "Support Elements"
                CB["ConnectButton.tsx"]
                CS["ClientStatus.tsx"]
                SI["SessionInfo.tsx"]
                DD["DeviceDropDown.tsx"]
                DS["DeviceSelect.tsx"]
                T["Thinking.tsx"]
            end
        end
        
        subgraph "ui/"
            Button["button.tsx"]
            Card["card.tsx"]
            Badge["badge.tsx"]
            Dialog["dialog.tsx"]
            Progress["progress.tsx"]
            LED["led.tsx"]
            Select["select.tsx"]
            DropDown["dropdown-menu.tsx"]
        end
        
        subgraph "webgl/"
            PV["PlasmaVisualizer.tsx"]
        end
        
        PipecatAppBase["PipecatAppBase.tsx"]
    end
    
    Index["package/src/index.ts"]
    WebGLIndex["package/src/webgl.ts"]
    
    CT --> Index
    WT --> Index
    UAC --> Index
    UVC --> Index
    USC --> Index
    Conv --> Index
    TI --> Index
    TO --> Index
    MC --> Index
    MCont --> Index
    MR --> Index
    VV --> Index
    Button --> Index
    Card --> Index
    Badge --> Index
    PipecatAppBase --> Index
    
    PV --> WebGLIndex
```

**Sources:** [package/src/components/elements/index.ts:1-22](), [package/package.json:23-40]()

## Connected vs Headless Component Pattern

Voice UI Kit implements a dual-component pattern for media controls and input components. Each functional component exists in two variants:

### Connected Components

Connected components automatically integrate with the Pipecat Client SDK through React Context. They require `PipecatClientProvider` to be present in the component tree and directly consume client state via hooks.

**Naming Convention:** Standard component name (e.g., `UserAudioControl`, `TextInput`)

**Key Characteristics:**
- Automatic state management via `usePipecatClient()` hook
- Direct access to RTVI event streams
- Simplified API with minimal required props
- Context dependency via `PipecatClientProvider`

**Example Pattern:**
```typescript
// Connected component internally uses hooks
const UserAudioControl = (props) => {
  const client = usePipecatClient();
  const { isMicEnabled } = usePipecatTracks();
  // Component logic uses client directly
};
```

### Headless Components

Headless components accept all state and handlers as props, making them framework-agnostic and fully controllable. They contain no Pipecat SDK dependencies and can be integrated into any state management system.

**Naming Convention:** Component name with `Component` suffix (e.g., `UserAudioComponent`, `TextInputComponent`)

**Key Characteristics:**
- All state passed via props
- No React Context dependencies
- Complete control over state and behavior
- Suitable for custom integration scenarios

**Example Pattern:**
```typescript
// Headless component accepts state as props
const UserAudioComponent = ({
  isMicEnabled,
  onToggleMic,
  devices,
  selectedDevice,
  // ... all state as props
}) => {
  // Component logic uses only props
};
```

**Sources:** [CHANGELOG.md:62-65](), [CHANGELOG.md:76-78]()

## Component Prop Patterns

### Common Prop Patterns

Voice UI Kit components follow consistent prop naming conventions across the library:

| Prop Pattern | Purpose | Example Components |
|--------------|---------|-------------------|
| `no{Feature}` | Feature suppression flags | `noTextInput`, `noMicrophones`, `noSpeakers`, `noIcon`, `noInject` |
| `{feature}Label` | Customizable text labels | `assistantLabel`, `clientLabel`, `microphoneLabel`, `speakerLabel` |
| `classNames` | Granular styling control | Object with keys for sub-elements |
| `on{Action}` | Event callbacks | `onSend`, `onClick`, `onToggle` |
| `deviceDropDownProps` | Nested component configuration | Pass-through props to child components |
| `activeText` / `inactiveText` | State-dependent labels | Toggle button labels |

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:48-56](), [CHANGELOG.md:76-78]()

### Styling Props Pattern

Most components accept `classNames` as an object for granular styling control of sub-elements:

```typescript
interface ClassNamesPattern {
  container?: string;      // Outer wrapper
  messageContent?: string; // Content area
  role?: string;          // Role label
  thinking?: string;      // Loading state
  time?: string;          // Timestamp
}
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:6-51](), [package/src/components/elements/MessageContent.tsx:9-31]()

## Component Integration Flow

The following diagram illustrates how components integrate with the Pipecat SDK and state management systems, showing the actual hook names and store implementations used in the codebase.

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant Template as "ConsoleTemplate or<br/>WidgetTemplate"
    participant Connected as "Connected Component<br/>(e.g., UserAudioControl)"
    participant Provider as "PipecatClientProvider"
    participant Hooks as "usePipecatClient()<br/>usePipecatTracks()<br/>usePipecatConnectionState()"
    participant Store as "conversationStore<br/>(Zustand)"
    participant Client as "PipecatClient"
    
    App->>Template: "Render with config"
    Template->>Connected: "Compose components"
    Connected->>Provider: "Access via useContext"
    Provider->>Hooks: "Provide client instance"
    Hooks->>Client: "Subscribe to state"
    Client-->>Hooks: "State updates"
    Hooks-->>Connected: "Re-render with new state"
    
    alt Conversation Components
        Connected->>Store: "Subscribe via useConversationStore"
        Client->>Store: "Update on RTVI events"
        Store-->>Connected: "New messages"
    end
    
    Connected->>Client: "User actions<br/>(toggleMic, sendText)"
    Client->>App: "Execute commands"
```

**Sources:** [package/src/components/elements/UserAudioControl.tsx:1-300](), [package/src/components/elements/Conversation.tsx:1-200](), [package/src/components/elements/TextInput.tsx:1-200]()

## Component Module Exports

The Voice UI Kit exports components through multiple entry points, each serving different needs:

### Main Entry Point (`./dist/index.js`)

The primary export includes all core components:

- **Templates:** `ConsoleTemplate`, `WidgetTemplate`
- **Integration:** `PipecatAppBase`
- **Media Controls:** `UserAudioControl`, `UserVideoControl`, `UserScreenControl`, `UserAudioOutputControl`
- **Conversation:** `Conversation`, `TextInput`, `TranscriptOverlay`, `MessageContainer`, `MessageContent`, `MessageRole`
- **Panels:** `ConversationPanel`, `InfoPanel`
- **Visualizers:** `VoiceVisualizer`
- **UI Elements:** `Button`, `Card`, `Badge`, `Dialog`, `Progress`, `LED`, `Select`, `DropdownMenu`, `Tabs`, `Tooltip`
- **Support:** `ConnectButton`, `ClientStatus`, `SessionInfo`, `DeviceDropDown`, `DeviceSelect`, `Thinking`

### WebGL Entry Point (`./dist/webgl.js`)

Separate export for WebGL-dependent components:

- **Advanced Visualizers:** `PlasmaVisualizer`

This separation prevents bundling the `three` library for applications that don't use WebGL features.

**Sources:** [package/package.json:23-40](), [package/src/components/elements/index.ts:1-22]()

## Component Dependencies

### Internal Dependencies

Components depend on each other in a hierarchical structure:

```mermaid
graph LR
    MessageContainer["MessageContainer"] --> MessageRole["MessageRole"]
    MessageContainer --> MessageContent["MessageContent"]
    MessageContent --> Thinking["Thinking"]
    
    Conversation["Conversation"] --> MessageContainer
    
    UserAudioControl["UserAudioControl"] --> DeviceDropDown["DeviceDropDown"]
    UserAudioControl --> Button["Button"]
    UserAudioControl --> VoiceVisualizer["VoiceVisualizer"]
    
    ConsoleTemplate["ConsoleTemplate"] --> ConversationPanel["ConversationPanel"]
    ConsoleTemplate --> InfoPanel["InfoPanel"]
    
    ConversationPanel --> Conversation
    ConversationPanel --> TextInput["TextInput"]
    
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl["UserVideoControl"]
    InfoPanel --> UserScreenControl["UserScreenControl"]
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:1-80](), [package/src/components/elements/MessageContent.tsx:1-62]()

### External Dependencies

Components rely on several external libraries:

| Dependency | Purpose | Used By |
|------------|---------|---------|
| `@pipecat-ai/client-js` | Pipecat Client SDK core | Connected components, hooks |
| `@pipecat-ai/client-react` | React integration hooks | `PipecatAppBase`, connected components |
| `@radix-ui/react-*` | Accessible UI primitives | `Dialog`, `Select`, `DropdownMenu`, `Progress`, `Tooltip`, `Tabs` |
| `zustand` | State management | `conversationStore` |
| `lucide-react` | Icon library | UI components |
| `class-variance-authority` | Style variants | UI primitives |
| `tailwind-merge` | Class merging | `cn()` utility |
| `three` | WebGL rendering | `PlasmaVisualizer` (optional) |

**Sources:** [package/package.json:47-80](), [package/package.json:90-107]()

## Component Feature Flags

Many components support feature flags to control their behavior and appearance:

### UserAudioControl Flags

```typescript
interface UserAudioControlProps {
  noMicrophones?: boolean;    // Hide microphone dropdown section
  noSpeakers?: boolean;        // Hide speaker dropdown section
  noIcon?: boolean;            // Hide microphone icon
  noDropdown?: boolean;        // Hide device selection dropdown
  dropdownMenuLabel?: string;  // Customize main dropdown label
}
```

### Conversation Component Flags

```typescript
interface ConversationProps {
  noTextInput?: boolean;  // Hide text input controls
}
```

### TextInput Flags

```typescript
interface TextInputProps {
  noInject?: boolean;  // Prevent auto-injection into conversation state
}
```

### Template Flags

```typescript
interface ConsoleTemplateProps {
  noTextInput?: boolean;     // Hide text input in conversation
  noAudioOutput?: boolean;   // Disable audio output controls
}
```

**Sources:** [CHANGELOG.md:14-22](), [CHANGELOG.md:48-56]()

## Component Lifecycle

Components follow standard React lifecycle patterns with additional considerations for Pipecat Client integration:

### Initialization Sequence

1. **Provider Setup:** `PipecatClientProvider` wraps component tree
2. **Client Creation:** Pipecat Client instance created (via `PipecatAppBase` or manual setup)
3. **Device Initialization:** Media device enumeration and permission requests
4. **Component Mount:** Connected components subscribe to client state
5. **State Synchronization:** Initial state populated from client

### Cleanup Sequence

1. **Component Unmount:** Unsubscribe from client events
2. **Client Disconnect:** Close transport connections
3. **Device Release:** Release media device handles
4. **State Reset:** Clear conversation and connection state

**Sources:** [CHANGELOG.md:26-27](), [CHANGELOG.md:34-37]()

---

# Page: Templates

# Templates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package/package.json](package/package.json)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



## Purpose

Templates are pre-built, full-featured UI implementations that provide complete voice AI interfaces with minimal configuration. They represent the highest level of abstraction in the Voice UI Kit, composing multiple components, panels, and layout systems into production-ready applications. Templates handle client lifecycle management through `PipecatAppBase`, provide responsive layouts, and expose extensive customization options through props.

For building custom UIs from individual components, see [Media Device Components](#4.3), [Conversation Components](#4.4), and [PipecatAppBase](#4.2). For styling customization, see [Styling & Theming](#6).

---

## Template Architecture

Templates sit at the top of the component hierarchy, acting as orchestration layers that compose the Integration Layer, Component Layer, and Styling System into complete applications.

```mermaid
graph TB
    subgraph "Template Layer"
        CT["ConsoleTemplate"]
        WT["WidgetTemplate"]
    end
    
    subgraph "Integration Foundation"
        PAB["PipecatAppBase<br/>(Client Lifecycle)"]
        TP["ThemeProvider"]
    end
    
    subgraph "Composed Components"
        subgraph "Panel Components"
            CP["ConversationPanel"]
            IP["InfoPanel"]
            BAP["BotAudioPanel"]
            BVP["BotVideoPanel"]
            EP["EventsPanel"]
        end
        
        subgraph "Control Elements"
            CB["ConnectButton"]
            UAC["UserAudioControl"]
            UVC["UserVideoControl"]
            USC["UserScreenControl"]
            CS["ClientStatus"]
            SI["SessionInfo"]
        end
    end
    
    subgraph "Layout System"
        RPG["ResizablePanelGroup<br/>(Desktop)"]
        Tabs["Tabs<br/>(Mobile)"]
    end
    
    CT --> PAB
    WT --> PAB
    
    PAB --> TP
    
    CT --> CP
    CT --> IP
    CT --> BAP
    CT --> BVP
    CT --> EP
    
    CT --> CB
    CT --> UAC
    CT --> UVC
    CT --> USC
    CT --> CS
    CT --> SI
    
    CT --> RPG
    CT --> Tabs
```

**Sources**: [package/src/templates/Console/index.tsx:1-581](), [CHANGELOG.md:1-112]()

---

## Available Templates

| Template | Purpose | File Path | Layout |
|----------|---------|-----------|--------|
| `ConsoleTemplate` | Full-featured development/testing interface with all panels and controls | [package/src/templates/Console/index.tsx]() | Resizable panels (desktop), Tabs (mobile) |
| `WidgetTemplate` | Compact embeddable interface for production deployments | Not yet implemented | Compact, widget-style |

**Sources**: [CHANGELOG.md:1-112](), [package/src/templates/Console/index.tsx:1-581]()

---

## ConsoleTemplate

### Component Structure

The `ConsoleTemplate` provides a complete voice AI playground interface with four main areas:

```mermaid
graph TB
    subgraph "ConsoleTemplate Layout"
        Header["Header<br/>(Logo, Title, Connect Button)"]
        
        subgraph "Desktop Layout"
            subgraph "Upper Panel Group"
                MediaPanel["Media Panel<br/>(Bot Audio/Video)"]
                ConvPanel["Conversation Panel<br/>(Messages + Metrics)"]
                InfoPanel["Info Panel<br/>(Status, Devices, Session)"]
            end
            
            EventsPanel["Events Panel<br/>(RTVI Event Stream)"]
        end
        
        subgraph "Mobile Layout"
            TabsUI["Tabs Component"]
            BotTab["Bot Tab"]
            ConvTab["Conversation Tab"]
            InfoTab["Info Tab"]
            EventsTab["Events Tab"]
        end
    end
    
    Header --> MediaPanel
    Header --> ConvPanel
    Header --> InfoPanel
    
    MediaPanel --> EventsPanel
    ConvPanel --> EventsPanel
    InfoPanel --> EventsPanel
    
    Header --> TabsUI
    TabsUI --> BotTab
    TabsUI --> ConvTab
    TabsUI --> InfoTab
    TabsUI --> EventsTab
```

**Sources**: [package/src/templates/Console/index.tsx:176-580]()

### Core Props Interface

```typescript
interface ConsoleTemplateProps extends Omit<PipecatBaseProps, "children">
```

| Prop Category | Props | Type | Default | Description |
|---------------|-------|------|---------|-------------|
| **Functionality Toggles** | `noRTVI` | `boolean` | `false` | Disables RTVI functionality |
| | `noUserAudio` | `boolean` | `false` | Removes audio input controls |
| | `noUserVideo` | `boolean` | `false` | Removes video input controls |
| | `noScreenControl` | `boolean` | `false` | Removes screen sharing controls |
| | `noTextInput` | `boolean` | `false` | Removes text input from conversation |
| | `noAudioOutput` | `boolean` | `false` | Disables bot audio output |
| | `noBotAudio` | `boolean` | `false` | Removes bot audio visualization |
| | `noBotVideo` | `boolean` | `true` | Removes bot video display |
| | `noConversation` | `boolean` | `false` | Removes conversation panel |
| | `noMetrics` | `boolean` | `false` | Removes metrics panel |
| | `noAutoInitDevices` | `boolean` | `false` | Prevents automatic device initialization |
| **UI Customization** | `theme` | `string` | `"system"` | Default theme to apply |
| | `noThemeSwitch` | `boolean` | `false` | Removes theme toggle button |
| | `noLogo` | `boolean` | `false` | Removes header logo |
| | `noSessionInfo` | `boolean` | `false` | Removes session info display |
| | `noStatusInfo` | `boolean` | `false` | Removes status info display |
| | `titleText` | `string` | `"Pipecat Playground"` | Header title text |
| | `logoComponent` | `React.ReactNode` | - | Custom logo component |
| **Panel Collapse** | `collapseInfoPanel` | `boolean` | `false` | Collapse info panel by default |
| | `collapseMediaPanel` | `boolean` | `false` | Collapse media panel by default |
| **Transport Config** | `audioCodec` | `string` | `"default"` | Audio codec for SmallWebRTC |
| | `videoCodec` | `string` | `"default"` | Video codec for SmallWebRTC |
| **Callbacks** | `onInjectMessage` | `function` | - | Receives `injectMessage` function |
| | `onServerMessage` | `function` | - | Receives server messages |

**Sources**: [package/src/templates/Console/index.tsx:59-166]()

### Integration with PipecatAppBase

The `ConsoleTemplate` wraps `PipecatAppBase` and uses its render props pattern to access the client and connection handlers:

```mermaid
sequenceDiagram
    participant App as "Application Code"
    participant CT as "ConsoleTemplate"
    participant PAB as "PipecatAppBase"
    participant UI as "ConsoleUI"
    
    App->>CT: Mount with props
    CT->>PAB: Pass config props
    PAB->>PAB: Create PipecatClient
    PAB->>PAB: Initialize devices
    PAB->>CT: Render with { client, handleConnect, handleDisconnect, error }
    
    alt Client Ready
        CT->>UI: Render ConsoleUI with handlers
    else Client Loading
        CT->>CT: Render SpinLoader
    end
    
    UI->>PAB: User clicks connect
    PAB->>PAB: handleConnect()
    PAB->>UI: Connection state updates
```

**Sources**: [package/src/templates/Console/index.tsx:176-219]()

### Panel System

The template uses `react-resizable-panels` for a flexible, user-adjustable layout:

| Panel | Component | Collapsible | Default Size | Min Size | Features |
|-------|-----------|-------------|--------------|----------|----------|
| Media Panel | `BotAudioPanel`, `BotVideoPanel` | Yes | 26% / 8% | 10% | Bot audio visualization, bot video display |
| Conversation Panel | `ConversationPanel` | No | 47% / 70% | 30% | Message history, metrics, text input |
| Info Panel | `InfoPanel` | Yes | 27% / 4% | 15% | Status, device controls, session info |
| Events Panel | `EventsPanel` | Yes | 30% | 7% | RTVI event stream display |

**Sources**: [package/src/templates/Console/index.tsx:370-515]()

### Responsive Behavior

The template provides different layouts based on screen size:

```mermaid
graph LR
    subgraph "Desktop (sm and up)"
        RPG1["ResizablePanelGroup<br/>(Vertical)"]
        RPG2["ResizablePanelGroup<br/>(Horizontal)"]
        
        RPG1 --> Upper["Upper Panel<br/>(Media, Conversation, Info)"]
        RPG1 --> Lower["Events Panel"]
        
        Upper --> RPG2
        RPG2 --> Media["Media"]
        RPG2 --> Conversation["Conversation"]
        RPG2 --> Info["Info"]
    end
    
    subgraph "Mobile (below sm)"
        TabsComp["Tabs Component"]
        TabsComp --> BotTab["Bot Tab<br/>(Audio + Video)"]
        TabsComp --> ConvTab["Conversation Tab"]
        TabsComp --> InfoTab["Info Tab"]
        TabsComp --> EventsTab["Events Tab"]
    end
```

| Breakpoint | Layout Strategy | Panel Access |
|------------|----------------|--------------|
| `sm+` (≥640px) | Resizable panels with handles | All panels visible, user-adjustable |
| `<sm` (<640px) | Tab-based navigation | One panel at a time, tab switching |

**Sources**: [package/src/templates/Console/index.tsx:369-516](), [package/src/templates/Console/index.tsx:517-577]()

### Device Control Integration

The template integrates media device controls through the `InfoPanel`:

```mermaid
graph TB
    InfoPanel["InfoPanel"]
    
    subgraph "Conditional Rendering"
        StatusSection["Status Section<br/>(if !noStatusInfo)"]
        DeviceSection["Device Section<br/>(if !noDevices)"]
        SessionSection["Session Section<br/>(if !noSessionInfo)"]
    end
    
    InfoPanel --> StatusSection
    InfoPanel --> DeviceSection
    InfoPanel --> SessionSection
    
    StatusSection --> ClientStatus["ClientStatus<br/>(Connection state)"]
    
    DeviceSection --> UAC["UserAudioControl<br/>(if !noUserAudio)"]
    DeviceSection --> UVC["UserVideoControl<br/>(if !noUserVideo)"]
    DeviceSection --> USC["UserScreenControl<br/>(if !noScreenControl)"]
    
    SessionSection --> SI["SessionInfo<br/>(Participant ID, Session ID)"]
```

**Sources**: [package/src/components/panels/InfoPanel.tsx:1-78](), [package/src/templates/Console/index.tsx:429-501]()

### State Management

The template manages local UI state and subscribes to RTVI events:

| State Variable | Type | Purpose | Updated By |
|----------------|------|---------|------------|
| `isBotAreaCollapsed` | `boolean` | Tracks media panel collapse state | Panel collapse handlers |
| `isInfoPanelCollapsed` | `boolean` | Tracks info panel collapse state | Panel collapse handlers |
| `isEventsPanelCollapsed` | `boolean` | Tracks events panel collapse state | Panel collapse handlers |
| `participantId` | `string` | Stores local participant ID | `RTVIEvent.ParticipantConnected`, `RTVIEvent.TrackStarted` |
| `sessionId` | `string` | Stores session ID from backend | `RTVIEvent.BotStarted` |

**Sources**: [package/src/templates/Console/index.tsx:273-308]()

### Event Subscriptions

The template subscribes to several RTVI events to maintain session information:

```typescript
useRTVIClientEvent(RTVIEvent.ParticipantConnected, (p) => {
  if (p.local) setParticipantId(p.id || "");
});

useRTVIClientEvent(RTVIEvent.TrackStarted, (_track, p) => {
  if (p?.id && p?.local) setParticipantId(p.id);
});

useRTVIClientEvent(RTVIEvent.ServerMessage, (data) => {
  onServerMessage?.(data);
});

useRTVIClientEvent(RTVIEvent.BotStarted, (data) => {
  const sessionData = data as { sessionId?: string };
  if (sessionData?.sessionId) {
    setSessionId(sessionData.sessionId);
  }
});
```

**Sources**: [package/src/templates/Console/index.tsx:294-308]()

---

## WidgetTemplate

The `WidgetTemplate` is mentioned in the CHANGELOG but not yet implemented. It is intended to provide a compact, embeddable interface suitable for production deployments where a full console UI would be excessive.

**Expected Features** (based on naming and library patterns):
- Compact layout optimized for embedding
- Minimal configuration surface
- Essential controls only (audio, basic conversation)
- No development/debugging panels
- Smaller footprint for production environments

**Sources**: [CHANGELOG.md:1-112]()

---

## Template Usage Patterns

### Basic Usage

```typescript
import { ConsoleTemplate } from "@pipecat-ai/voice-ui-kit";
import "@pipecat-ai/voice-ui-kit/styles";

function App() {
  return (
    <ConsoleTemplate
      transportType="smallwebrtc"
      connectParams={{
        baseUrl: "https://your-pipecat-backend.com",
      }}
      titleText="My Voice App"
    />
  );
}
```

### With Feature Flags

```typescript
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ baseUrl: "..." }}
  
  // Disable features
  noUserVideo={true}
  noBotVideo={true}
  noMetrics={true}
  
  // Customize layout
  collapseMediaPanel={true}
  theme="dark"
  noThemeSwitch={true}
/>
```

### With Custom Logo and Callbacks

```typescript
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ baseUrl: "..." }}
  
  logoComponent={<MyCustomLogo />}
  titleText="Custom Voice App"
  
  onInjectMessage={(injectMessage) => {
    // Store reference for programmatic message injection
    window.injectMessage = injectMessage;
  }}
  
  onServerMessage={(data) => {
    console.log("Server message:", data);
  }}
  
  conversationElementProps={{
    assistantLabel: "AI Assistant",
    clientLabel: "You",
  }}
/>
```

**Sources**: [package/src/templates/Console/index.tsx:59-166]()

---

## Template vs Component Composition

Templates provide different trade-offs compared to composing components manually:

| Approach | Pros | Cons | Best For |
|----------|------|------|----------|
| **Templates** | Zero layout code, responsive out-of-box, extensive feature flags, consistent UX | Less layout flexibility, harder to customize deeply | Quick prototypes, testing, demos, standard UX needs |
| **PipecatAppBase + Components** | Full layout control, compose only needed features, custom layouts | Must handle responsive design, more code | Custom UX requirements, specific layouts |
| **Direct Client + Headless** | Maximum control, framework-agnostic, custom state | Must manage all client lifecycle, most code | Advanced integrations, non-React frameworks |

**Sources**: [package/src/templates/Console/index.tsx:1-581](), High-Level System Architecture Diagram 4

---

## Template Configuration Inheritance

Templates inherit configuration from `PipecatAppBase`, allowing access to all base props:

```mermaid
graph TB
    CPBase["ConsoleTemplateProps<br/>extends Omit<PipecatBaseProps, 'children'>"]
    
    PBP["PipecatBaseProps"]
    
    subgraph "Inherited Props"
        TP["transportType"]
        CP["connectParams"]
        SBP["startBotParams"]
        CO["clientOptions"]
        TO["transportOptions"]
        SBRT["startBotResponseTransformer"]
        IDM["initDevicesOnMount"]
        NAO["noAudioOutput"]
        TP2["themeProps"]
    end
    
    subgraph "Template-Specific Props"
        UI["UI toggles (no*, collapse*)"]
        Labels["Label customization"]
        Callbacks["Callbacks (onInjectMessage, etc.)"]
        Codecs["Codec settings"]
    end
    
    CPBase --> PBP
    PBP --> TP
    PBP --> CP
    PBP --> SBP
    PBP --> CO
    PBP --> TO
    PBP --> SBRT
    PBP --> IDM
    PBP --> NAO
    PBP --> TP2
    
    CPBase --> UI
    CPBase --> Labels
    CPBase --> Callbacks
    CPBase --> Codecs
```

**Sources**: [package/src/templates/Console/index.tsx:59-166](), [package/src/templates/Console/index.tsx:189-202]()

---

## SmallWebRTC Codec Configuration

For templates using `transportType="smallwebrtc"`, the `SmallWebRTCCodecSetter` component allows codec selection:

```typescript
<SmallWebRTCCodecSetter
  audioCodec={audioCodec}  // "default", "opus", "pcmu", "pcma"
  videoCodec={videoCodec}  // "default", "vp8", "vp9", "h264"
  transportType={transportType}
/>
```

This component is automatically rendered by `ConsoleTemplate` when `transportType === "smallwebrtc"`.

**Sources**: [package/src/templates/Console/index.tsx:56](), [package/src/templates/Console/index.tsx:312-318]()

---

# Page: ConsoleTemplate

# ConsoleTemplate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/.gitignore](examples/01-console/.gitignore)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/env.example](examples/01-console/env.example)
- [examples/01-console/eslint.config.mjs](examples/01-console/eslint.config.mjs)
- [examples/01-console/next.config.ts](examples/01-console/next.config.ts)
- [examples/01-console/src/app/page.tsx](examples/01-console/src/app/page.tsx)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `ConsoleTemplate` is a pre-built, full-featured UI component that provides a complete debugging and development interface for voice AI applications. It integrates all major features of the Voice UI Kit into a single, configurable component suitable for testing, benchmarking, and showcasing Pipecat applications.

For building custom UIs with individual components, see [Media Device Components](#4.3). For the underlying client lifecycle manager, see [PipecatAppBase](#4.2). For the compact alternative template, see [WidgetTemplate](#4.1.2).

---

## Component Architecture

The `ConsoleTemplate` follows a wrapper-renderer pattern where it wraps `PipecatAppBase` and renders a complete UI based on the connection state.

```mermaid
graph TB
    App["Application Code"]
    CT["ConsoleTemplate"]
    PAB["PipecatAppBase"]
    CUI["ConsoleUI"]
    
    subgraph "Panel Components"
        BotAudioPanel["BotAudioPanel"]
        BotVideoPanel["BotVideoPanel"]
        ConversationPanel["ConversationPanel"]
        InfoPanel["InfoPanel"]
        EventsPanel["EventsPanel"]
    end
    
    subgraph "Media Controls"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
    end
    
    subgraph "UI Elements"
        ConnectButton["ConnectButton"]
        ClientStatus["ClientStatus"]
        SessionInfo["SessionInfo"]
        ThemeModeToggle["ThemeModeToggle"]
    end
    
    App -->|"renders with props"| CT
    CT -->|"wraps and configures"| PAB
    PAB -->|"render props: {client, error, handleConnect, handleDisconnect}"| CUI
    
    CUI --> BotAudioPanel
    CUI --> BotVideoPanel
    CUI --> ConversationPanel
    CUI --> InfoPanel
    CUI --> EventsPanel
    
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl
    InfoPanel --> UserScreenControl
    InfoPanel --> ClientStatus
    InfoPanel --> SessionInfo
    
    CUI --> ConnectButton
    CUI --> ThemeModeToggle
```

**Sources:** [package/src/templates/Console/index.tsx:176-219](), [package/src/templates/Console/index.tsx:228-580]()

---

## Component Structure

### Top-Level Wrapper

The `ConsoleTemplate` component accepts configuration props and passes them to `PipecatAppBase`, which handles client initialization, device management, and connection lifecycle.

```mermaid
graph LR
    ConsoleTemplate["ConsoleTemplate<br/>(lines 176-219)"]
    PipecatAppBase["PipecatAppBase<br/>(lines 190-202)"]
    RenderProp["render function<br/>(lines 203-218)"]
    ConsoleUI["ConsoleUI<br/>(lines 228-580)"]
    SpinLoader["SpinLoader<br/>(loading state)"]
    
    ConsoleTemplate -->|"wraps with config"| PipecatAppBase
    PipecatAppBase -->|"children as function"| RenderProp
    RenderProp -->|"if !client"| SpinLoader
    RenderProp -->|"if client"| ConsoleUI
```

**Sources:** [package/src/templates/Console/index.tsx:176-219]()

### Layout Structure

The `ConsoleUI` component renders different layouts for desktop and mobile devices:

#### Desktop Layout (sm breakpoint and above)

```mermaid
graph TB
    Header["Header<br/>Logo, Title, Theme Toggle, Connect Button"]
    Banner["Error Banner<br/>(conditional)"]
    
    subgraph "Vertical Split (ResizablePanelGroup)"
        Top["Top Panel (70% default)"]
        Bottom["Bottom Panel (EventsPanel)"]
    end
    
    subgraph "Top Panel - Horizontal Split"
        BotArea["Bot Media Panel<br/>BotAudioPanel + BotVideoPanel<br/>(26% default, collapsible)"]
        ConvArea["Conversation Panel<br/>ConversationPanel<br/>(47% default)"]
        InfoArea["Info Panel<br/>InfoPanel<br/>(27% default, collapsible)"]
    end
    
    Header --> Banner
    Banner --> Top
    Top --> Bottom
    Top --> BotArea
    Top --> ConvArea
    Top --> InfoArea
```

#### Mobile Layout (below sm breakpoint)

```mermaid
graph TB
    Header["Header<br/>Logo, Theme Toggle, Connect Button"]
    Banner["Error Banner<br/>(conditional)"]
    
    subgraph "Tabs Component"
        TabsList["Tab Navigation Bar<br/>Bot | Conversation | Info | Events"]
        BotTab["Bot Tab<br/>BotAudioPanel + BotVideoPanel"]
        ConvTab["Conversation Tab<br/>ConversationPanel"]
        InfoTab["Info Tab<br/>InfoPanel"]
        EventsTab["Events Tab<br/>EventsPanel"]
    end
    
    Header --> Banner
    Banner --> TabsList
    TabsList --> BotTab
    TabsList --> ConvTab
    TabsList --> InfoTab
    TabsList --> EventsTab
```

**Sources:** [package/src/templates/Console/index.tsx:369-516]() (desktop), [package/src/templates/Console/index.tsx:517-576]() (mobile)

---

## Props Interface

The `ConsoleTemplateProps` interface extends `PipecatBaseProps` and provides extensive configuration options organized into several categories:

### Core Functionality Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `noRTVI` | `boolean` | `false` | Disables RTVI-related functionality |
| `serverRTVIVersion` | `string \| null` | `null` | Specifies RTVI version used by server |
| `noUserAudio` | `boolean` | `false` | Disables user audio input entirely |
| `noUserVideo` | `boolean` | `false` | Disables user video input entirely |
| `noScreenControl` | `boolean` | `false` | Disables screen sharing control |
| `noTextInput` | `boolean` | `false` | Disables text input in conversation |
| `noAudioOutput` | `boolean` | `false` | Disables audio output for bot |
| `noBotAudio` | `boolean` | `false` | Disables audio visualization for bot |
| `noBotVideo` | `boolean` | `true` | Disables video visualization for bot |
| `noAutoInitDevices` | `boolean` | `false` | Disables automatic device initialization |

**Sources:** [package/src/templates/Console/index.tsx:59-81]()

### UI Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `theme` | `string` | `"system"` | Theme to use for UI |
| `noThemeSwitch` | `boolean` | `false` | Disables theme switcher in header |
| `noLogo` | `boolean` | `false` | Disables logo in header |
| `noSessionInfo` | `boolean` | `false` | Disables session info panel |
| `noStatusInfo` | `boolean` | `false` | Disables status info panel |
| `logoComponent` | `React.ReactNode` | - | Custom logo component for header |

**Sources:** [package/src/templates/Console/index.tsx:82-137]()

### Text Label Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `titleText` | `string` | `"Pipecat Playground"` | Title displayed in header |
| `assistantLabelText` | `string` | `"assistant"` | Label for assistant messages |
| `userLabelText` | `string` | `"user"` | Label for user messages |
| `systemLabelText` | `string` | `"system"` | Label for system messages |

**Sources:** [package/src/templates/Console/index.tsx:93-100]()

### Panel Collapse Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `collapseInfoPanel` | `boolean` | `false` | Collapses info panel by default |
| `collapseMediaPanel` | `boolean` | `false` | Collapses media panel by default |

**Sources:** [package/src/templates/Console/index.tsx:102-105]()

### Advanced Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `audioCodec` | `string` | `"default"` | Audio codec (SmallWebRTC only) |
| `videoCodec` | `string` | `"default"` | Video codec (SmallWebRTC only) |
| `noConversation` | `boolean` | `false` | Disables conversation panel |
| `noMetrics` | `boolean` | `false` | Disables metrics panel |
| `conversationElementProps` | `Partial<ConversationProps>` | - | Props for Conversation component |
| `onInjectMessage` | `function` | - | Callback receiving injectMessage function |
| `onServerMessage` | `function` | - | Callback receiving server messages |

**Sources:** [package/src/templates/Console/index.tsx:107-166]()

---

## Integrated Panels

### BotAudioPanel

Displays bot audio output with voice visualization. Located in the left panel on desktop.

```mermaid
graph LR
    BotAudioPanel["BotAudioPanel"]
    VoiceVisualizer["VoiceVisualizer"]
    BotAudioTrack["bot audio track"]
    
    BotAudioPanel -->|"renders"| VoiceVisualizer
    VoiceVisualizer -->|"visualizes"| BotAudioTrack
```

**Sources:** [package/src/templates/Console/index.tsx:385-392](), [package/src/templates/Console/index.tsx:529]()

### BotVideoPanel

Displays bot video output when enabled. Located in the left panel below audio on desktop.

**Sources:** [package/src/templates/Console/index.tsx:393-400](), [package/src/templates/Console/index.tsx:530]()

### ConversationPanel

Displays message history and optionally metrics, with text input for sending messages.

```mermaid
graph TB
    ConversationPanel["ConversationPanel"]
    Conversation["Conversation<br/>(message display)"]
    TextInput["TextInput<br/>(send messages)"]
    
    ConversationPanel --> Conversation
    ConversationPanel --> TextInput
```

**Sources:** [package/src/templates/Console/index.tsx:414-424](), [package/src/templates/Console/index.tsx:538-542]()

### InfoPanel

Aggregates status, device controls, and session information. Collapsible on desktop, separate tab on mobile.

```mermaid
graph TB
    InfoPanel["InfoPanel"]
    
    subgraph "Status Section"
        ClientStatus["ClientStatus<br/>(connection state)"]
    end
    
    subgraph "Devices Section"
        UserAudioControl["UserAudioControl"]
        UserVideoControl["UserVideoControl"]
        UserScreenControl["UserScreenControl"]
    end
    
    subgraph "Session Section"
        SessionInfo["SessionInfo<br/>(participant & session IDs)"]
    end
    
    InfoPanel --> ClientStatus
    InfoPanel --> UserAudioControl
    InfoPanel --> UserVideoControl
    InfoPanel --> UserScreenControl
    InfoPanel --> SessionInfo
```

**Sources:** [package/src/templates/Console/index.tsx:491-499](), [package/src/components/panels/InfoPanel.tsx:24-76]()

### EventsPanel

Displays real-time RTVI events for debugging. Located in bottom panel on desktop (collapsible), separate tab on mobile.

**Sources:** [package/src/templates/Console/index.tsx:506-514](), [package/src/templates/Console/index.tsx:554-556]()

---

## Responsive Layout Behavior

### Desktop Layout (≥640px)

The desktop layout uses `ResizablePanelGroup` components to create adjustable panel sizes:

```mermaid
graph TB
    Outer["ResizablePanelGroup<br/>direction='vertical'"]
    TopPanel["ResizablePanel<br/>defaultSize=70, minSize=50"]
    BottomPanel["ResizablePanel<br/>(EventsPanel)<br/>collapsible, minSize=7"]
    
    Inner["ResizablePanelGroup<br/>direction='horizontal'"]
    BotMedia["ResizablePanel<br/>defaultSize=26, minSize=10<br/>collapsible, collapsedSize=8"]
    Conversation["ResizablePanel<br/>defaultSize=47, minSize=30"]
    Info["ResizablePanel<br/>defaultSize=27, minSize=15<br/>collapsible, collapsedSize=4"]
    
    Outer --> TopPanel
    Outer --> BottomPanel
    TopPanel --> Inner
    Inner --> BotMedia
    Inner --> Conversation
    Inner --> Info
```

**Collapse Behavior:**
- When `BotMedia` panel collapses, only icons are shown ([package/src/templates/Console/index.tsx:382-383]())
- When `Info` panel collapses, popover buttons provide access to status, devices, and session info ([package/src/templates/Console/index.tsx:441-489]())
- `EventsPanel` can collapse to hide debug information ([package/src/templates/Console/index.tsx:510-511]())

**Sources:** [package/src/templates/Console/index.tsx:369-516]()

### Mobile Layout (<640px)

The mobile layout uses a `Tabs` component to switch between different views:

| Tab Value | Icon | Content |
|-----------|------|---------|
| `"bot"` | `BotIcon` | BotAudioPanel + BotVideoPanel |
| `"conversation"` | `MessagesSquareIcon` | ConversationPanel |
| `"info"` | `InfoIcon` | InfoPanel |
| `"events"` | `ChevronsLeftRightEllipsisIcon` | EventsPanel |

**Default Tab Selection Logic:**
- If `noBotArea` is true: defaults to `"conversation"` or `"info"`
- Otherwise: defaults to `"bot"`

**Sources:** [package/src/templates/Console/index.tsx:517-576]()

---

## Event Handling

The `ConsoleUI` component subscribes to several RTVI events to maintain state:

```mermaid
graph LR
    RTVI["RTVI Event Stream"]
    
    ParticipantConnected["RTVIEvent.ParticipantConnected"]
    TrackStarted["RTVIEvent.TrackStarted"]
    ServerMessage["RTVIEvent.ServerMessage"]
    BotStarted["RTVIEvent.BotStarted"]
    
    State1["participantId state"]
    State2["sessionId state"]
    Callback["onServerMessage callback"]
    
    RTVI --> ParticipantConnected
    RTVI --> TrackStarted
    RTVI --> ServerMessage
    RTVI --> BotStarted
    
    ParticipantConnected -->|"p.local && p.id"| State1
    TrackStarted -->|"p?.local && p?.id"| State1
    ServerMessage --> Callback
    BotStarted -->|"data.sessionId"| State2
```

**Sources:** [package/src/templates/Console/index.tsx:294-308]()

---

## Usage Examples

### Basic Usage

```tsx
import { ConsoleTemplate, ThemeProvider } from '@pipecat-ai/voice-ui-kit';

export default function App() {
  return (
    <ThemeProvider>
      <div className="w-full h-dvh bg-background">
        <ConsoleTemplate
          transportType="smallwebrtc"
          connectParams={{
            webrtcUrl: '/api/offer',
          }}
        />
      </div>
    </ThemeProvider>
  );
}
```

**Sources:** [examples/01-console/src/app/page.tsx:9-23]()

### Audio-Only Configuration

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  noUserVideo
  noBotVideo
/>
```

**Sources:** [examples/01-console/src/app/page.tsx:13-19]()

### Collapsed Panels by Default

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  collapseInfoPanel
  collapseMediaPanel
/>
```

### Custom Branding

```tsx
<ConsoleTemplate
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: '/api/offer' }}
  titleText="My Voice App"
  logoComponent={<MyCustomLogo />}
  noThemeSwitch
/>
```

### Message Injection Callback

```tsx
function App() {
  const handleInjectMessage = (injectMessage) => {
    // Store reference to inject custom messages
    window.injectMessage = injectMessage;
  };

  return (
    <ConsoleTemplate
      transportType="smallwebrtc"
      connectParams={{ webrtcUrl: '/api/offer' }}
      onInjectMessage={handleInjectMessage}
    />
  );
}
```

**Sources:** [package/src/templates/Console/index.tsx:148-153](), [package/src/templates/Console/index.tsx:284-287]()

---

## Conditional Rendering Logic

The component implements several conditional rendering patterns based on props:

### Panel Visibility

```mermaid
graph TD
    CheckBot["noBotAudio && noBotVideo"]
    CheckConv["noConversation && noMetrics"]
    CheckDevices["noUserAudio && noUserVideo && noScreenControl"]
    CheckInfo["noStatusInfo && noDevices && noSessionInfo"]
    
    RenderBot{"Render Bot Area?"}
    RenderConv{"Render Conversation Panel?"}
    RenderInfo{"Render Info Panel?"}
    
    CheckBot -->|"true: noBotArea=true"| RenderBot
    CheckBot -->|"false"| RenderBot
    CheckConv -->|"true: noConversationPanel=true"| RenderConv
    CheckConv -->|"false"| RenderConv
    CheckDevices -->|"true: noDevices=true"| CheckInfo
    CheckInfo -->|"true: noInfoPanel=true"| RenderInfo
    
    RenderBot -->|"false"| ShowBotPanels["Show BotAudioPanel + BotVideoPanel"]
    RenderBot -->|"true"| HideBotPanels["Hide entire bot area"]
    
    RenderConv -->|"false"| ShowConvPanel["Show ConversationPanel"]
    RenderConv -->|"true"| HideConvPanel["Hide conversation panel"]
    
    RenderInfo -->|"false"| ShowInfoPanel["Show InfoPanel"]
    RenderInfo -->|"true"| HideInfoPanel["Hide info panel"]
```

**Sources:** [package/src/templates/Console/index.tsx:289-292]()

### Collapsed State Popovers

When the `InfoPanel` is collapsed on desktop, individual sections are accessible via popovers:

| Section | Icon | Condition | Content |
|---------|------|-----------|---------|
| Status | `ChevronsLeftRightEllipsisIcon` | `!noStatusInfo` | ClientStatus |
| Devices | `MicIcon` | `!noDevices` | UserAudioControl, UserVideoControl, UserScreenControl |
| Session | `InfoIcon` | `!noSessionInfo` | SessionInfo |

**Sources:** [package/src/templates/Console/index.tsx:441-489]()

---

## Transport-Specific Configuration

### SmallWebRTC Codec Settings

When using `transportType="smallwebrtc"`, the component renders a `SmallWebRTCCodecSetter` to configure audio and video codecs:

```tsx
{transportType === "smallwebrtc" && (
  <SmallWebRTCCodecSetter
    audioCodec={audioCodec}
    transportType={transportType}
    videoCodec={videoCodec}
  />
)}
```

**Sources:** [package/src/templates/Console/index.tsx:312-318]()

---

## Default Configuration

The component defines default configurations for client and transport options:

```typescript
const defaultClientOptions: Partial<PipecatClientOptions> = {
  enableCam: false,
  enableMic: true,
};

const defaultTransportOptions: React.ComponentProps<
  typeof PipecatAppBase
>["transportOptions"] = {};
```

**Sources:** [package/src/templates/Console/index.tsx:168-174]()

These defaults are merged with props passed by the user:

```typescript
const {
  clientOptions = defaultClientOptions,
  transportOptions = defaultTransportOptions,
  transportType = "smallwebrtc",
  // ... other props
} = props;
```

**Sources:** [package/src/templates/Console/index.tsx:177-187]()

---

# Page: WidgetTemplate

# WidgetTemplate

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [package/package.json](package/package.json)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)

</details>



The `WidgetTemplate` component provides a compact, embeddable voice UI implementation designed for integration into existing applications. It offers a collapsible widget interface with basic conversation controls, making it suitable for scenarios where a lightweight, unobtrusive voice interface is needed.

For a full-featured UI with comprehensive panels and controls, see [ConsoleTemplate](#4.1.1).

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Purpose and Scope

The `WidgetTemplate` is a pre-configured React component that combines:

- A collapsible toggle button for showing/hiding the widget
- Text input with debounced send functionality
- User audio control for microphone management
- Automatic connection initialization on mount
- Compact card-based layout optimized for corner placement

It handles the complete lifecycle of a Pipecat client session, from initialization through connection management to cleanup, while providing a minimal footprint UI.

**Sources**: [package/src/templates/Widget/index.tsx:21-46]()

---

## Component Architecture

```mermaid
graph TB
    WT["WidgetTemplate"]
    Toggle["Toggle Button<br/>(Card + Button)"]
    PAB["PipecatAppBase<br/>(when open)"]
    WP["WidgetPanel"]
    TI["TextInput"]
    UAC["UserAudioControl"]
    
    WT --> Toggle
    WT --> PAB
    PAB --> WP
    WP --> TI
    WP --> UAC
    
    WT -->|"useState(isOpen)"| Toggle
    PAB -->|"connectOnMount=true"| Connection["Auto-connect on mount"]
    PAB -->|"noThemeProvider=true"| NoTheme["No nested theme provider"]
    PAB -->|"transportType='smallwebrtc'"| Transport["SmallWebRTC Transport"]
    
    TI -->|"debounceTime"| Debounce["Debounced message sending"]
    TI -->|"usePipecatConnectionState"| State["Connection state monitoring"]
    
    style WT fill:#e1f5ff
    style PAB fill:#ffe1e1
    style WP fill:#e1ffe1
```

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Component Structure

### File Organization

The template is defined in a single file with three main components:

| Component | Lines | Purpose |
|-----------|-------|---------|
| `TextInput` | [48-95]() | Internal text input with debounced sending |
| `WidgetPanel` | [97-116]() | Card container with input and audio controls |
| `WidgetTemplate` | [118-169]() | Main exported component with toggle logic |

**Sources**: [package/src/templates/Widget/index.tsx:1-170]()

---

## Props Interface

```mermaid
graph LR
    Props["WidgetTemplateProps"]
    
    Props --> serverUrl["serverUrl?: string<br/>Pipecat server URL"]
    Props --> debounceTime["debounceTime?: number<br/>Default: 300ms"]
    Props --> toggleButtonLabel["toggleButtonLabel?: string<br/>Default: 'Open'"]
    Props --> classNames["classNames?: object<br/>Style overrides"]
    Props --> connectParams["connectParams?: TransportConnectionParams<br/>Connection parameters"]
    
    classNames --> container["container?: string"]
    classNames --> toggleContainer["toggleContainer?: string"]
    classNames --> toggleButton["toggleButton?: string"]
    classNames --> widgetContainer["widgetContainer?: string"]
```

### Props Reference Table

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `serverUrl` | `string` | No | - | URL of the Pipecat server to connect to |
| `debounceTime` | `number` | No | `300` | Debounce delay in milliseconds for text input |
| `toggleButtonLabel` | `string` | No | `"Open"` | Label displayed on the closed toggle button |
| `connectParams` | `TransportConnectionParams` | No | `{}` | Connection parameters passed to PipecatAppBase |
| `classNames.container` | `string` | No | - | CSS classes for the outer container |
| `classNames.toggleContainer` | `string` | No | - | CSS classes for the toggle button container |
| `classNames.toggleButton` | `string` | No | - | CSS classes for the toggle button |
| `classNames.widgetContainer` | `string` | No | - | CSS classes for the widget panel |

**Sources**: [package/src/templates/Widget/index.tsx:21-46]()

---

## State Flow

```mermaid
sequenceDiagram
    participant User
    participant WT as WidgetTemplate
    participant Toggle as Toggle Button
    participant PAB as PipecatAppBase
    participant Client as PipecatClient
    participant TI as TextInput
    
    User->>Toggle: Click toggle button
    Toggle->>WT: setIsOpen(true)
    WT->>PAB: Mount with connectOnMount=true
    PAB->>Client: Create and initialize
    PAB->>Client: initDevices()
    PAB->>Client: connect()
    Client-->>PAB: Connection established
    PAB->>WT: Render children with client
    WT->>TI: Render with connection state
    
    User->>TI: Type message
    TI->>TI: Start debounce timer
    Note over TI: Wait debounceTime (300ms)
    TI->>TI: handleSend()
    
    User->>Toggle: Click toggle button
    Toggle->>WT: setIsOpen(false)
    WT->>PAB: Unmount
    PAB->>Client: disconnect() & dispose()
```

**Sources**: [package/src/templates/Widget/index.tsx:118-169](), [package/src/hooks/usePipecatConnectionState.ts:1-97]()

---

## Usage Examples

### Basic Usage

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <div className="fixed bottom-4 right-4">
      <WidgetTemplate
        connectParams={{
          webrtcUrl: "/api/offer"
        }}
      />
    </div>
  );
}
```

### With Custom Styling

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <WidgetTemplate
      toggleButtonLabel="Chat"
      debounceTime={500}
      classNames={{
        container: "fixed bottom-8 right-8",
        widgetContainer: "max-w-lg",
        toggleButton: "bg-blue-500 hover:bg-blue-600"
      }}
      connectParams={{
        webrtcUrl: "/api/offer"
      }}
    />
  );
}
```

### With Transport Options

```tsx
import { WidgetTemplate } from "@pipecat-ai/voice-ui-kit";

function App() {
  return (
    <WidgetTemplate
      connectParams={{
        webrtcUrl: process.env.NEXT_PUBLIC_PIPECAT_URL,
        headers: {
          "Authorization": `Bearer ${token}`
        }
      }}
    />
  );
}
```

**Sources**: [package/src/templates/Widget/index.tsx:118-169]()

---

## Internal Components

### TextInput Component

The internal `TextInput` component [package/src/templates/Widget/index.tsx:48-95]() provides:

- Input field with placeholder "Type message..."
- Send button with loading state
- Debounced message handling
- Connection state awareness (disabled when not connected)
- Auto-clear after sending

**Key Implementation Details:**

| Feature | Implementation |
|---------|---------------|
| Debouncing | `useEffect` with `setTimeout` clearing on message changes |
| State Management | `useState` for `message` and `isSending` |
| Connection State | `usePipecatConnectionState` hook for enabled/disabled logic |
| Send Handler | `useCallback` to prevent re-renders |

```mermaid
graph LR
    TI["TextInput"]
    Input["Input field"]
    Button["Send Button"]
    
    TI --> Input
    TI --> Button
    
    Input -->|onChange| SetMessage["setMessage(value)"]
    SetMessage -->|triggers| Debounce["useEffect debounce"]
    Debounce -->|after debounceTime| HandleSend["handleSend()"]
    Button -->|onClick| HandleSend
    
    HandleSend -->|"setIsSending(true)"| Send["Send message"]
    Send -->|"setMessage('')"| Clear["Clear input"]
    Send -->|"setIsSending(false)"| Done["Complete"]
    
    State["usePipecatConnectionState()"]
    State -->|state !== 'connected'| Disabled["Disable input & button"]
```

**Sources**: [package/src/templates/Widget/index.tsx:48-95](), [package/src/hooks/usePipecatConnectionState.ts:76-96]()

---

### WidgetPanel Component

The `WidgetPanel` component [package/src/templates/Widget/index.tsx:97-116]() renders:

- A `Card` with gradient border and shadow
- `CardContent` containing:
  - `TextInput` with configurable debounce
  - `Divider` separator
  - `UserAudioControl` for microphone management

**Styling Features:**

| Property | Value | Purpose |
|----------|-------|---------|
| `withGradientBorder` | `true` | Adds visual emphasis |
| `shadow` | `"xlong"` | Creates depth separation |
| `size` | `"lg"` | Larger padding for comfort |
| `rounded` | `"xl"` | Rounded corners for modern look |
| Animation | `animate-in fade-in-0 slide-in-from-bottom-2` | Smooth entrance |

**Sources**: [package/src/templates/Widget/index.tsx:97-116]()

---

## PipecatAppBase Integration

The template uses `PipecatAppBase` with specific configuration:

```mermaid
graph TB
    WT["WidgetTemplate"]
    PAB["PipecatAppBase"]
    
    PAB -->|connectParams| CP["connectParams || {}"]
    PAB -->|transportType| TT["'smallwebrtc'"]
    PAB -->|noThemeProvider| NTP["true"]
    PAB -->|connectOnMount| COM["true"]
    
    PAB -->|render prop| Children["({ client, error }) => JSX"]
    
    Children -->|!client| Loader["SpinLoader"]
    Children -->|error| ErrorCard["ErrorCard"]
    Children -->|success| WP["WidgetPanel"]
    
    style WT fill:#e1f5ff
    style PAB fill:#ffe1e1
```

**Configuration Rationale:**

| Setting | Value | Reason |
|---------|-------|--------|
| `noThemeProvider` | `true` | Assumes parent app manages theming |
| `connectOnMount` | `true` | Automatically connects when widget opens |
| `transportType` | `"smallwebrtc"` | Lightweight WebRTC transport |
| Render Pattern | Function children | Provides loading/error state handling |

**Sources**: [package/src/templates/Widget/index.tsx:123-139](), [docs/content/docs/hooks/PipecatAppBase.mdx:1-315]()

---

## Toggle Mechanism

The widget uses a controlled `isOpen` state to manage visibility:

```mermaid
stateDiagram-v2
    [*] --> Closed
    Closed --> Open: User clicks toggle
    Open --> Closed: User clicks toggle
    
    Closed: Display "Open" button<br/>Shadow: xlong<br/>No widget rendered
    Open: Display chevron icon<br/>Shadow: xshort<br/>Widget rendered with PipecatAppBase
    
    note right of Open
        Widget mounts with<br/>
        PipecatAppBase<br/>
        Auto-connects on mount
    end note
    
    note right of Closed
        Widget unmounts<br/>
        Client disconnects<br/>
        Resources cleaned up
    end note
```

**Toggle Button Styling:**

| State | Button Content | Shadow | Container |
|-------|---------------|--------|-----------|
| Closed | `toggleButtonLabel` text | `shadow-xlong` | Larger presence |
| Open | `<ChevronDownIcon />` | `shadow-xshort` | Subtle presence |

The toggle button is wrapped in a `Card` component that transitions smoothly between states using `transition-all duration-300`.

**Sources**: [package/src/templates/Widget/index.tsx:141-167]()

---

## Styling and Layout

### Default Layout Classes

The widget container uses:
- `relative flex flex-col gap-4` - Vertical stacking with spacing
- Widget panel: `w-full self-end justify-self-end max-w-md z-20` - Right-aligned, max width
- Toggle: `justify-self-end self-end z-20` - Right-aligned with same z-index

### Animation Classes

| Component | Animation |
|-----------|-----------|
| Widget Panel | `animate-in fade-in-0 slide-in-from-bottom-2 duration-300` |
| Toggle Button | `transition-discrete transition-all duration-300` |

### Customization Points

All major elements accept custom classes through the `classNames` prop:

```tsx
<WidgetTemplate
  classNames={{
    container: "custom-container-styles",
    toggleContainer: "custom-toggle-wrapper",
    toggleButton: "custom-button-styles",
    widgetContainer: "custom-widget-styles"
  }}
/>
```

**Sources**: [package/src/templates/Widget/index.tsx:97-169]()

---

## Comparison with ConsoleTemplate

| Feature | WidgetTemplate | ConsoleTemplate |
|---------|----------------|-----------------|
| **Layout** | Compact, single card | Multi-panel with resizable sections |
| **Visibility** | Collapsible with toggle | Always visible |
| **Components** | Text input + audio control | Full conversation history, media panels, info panel |
| **Use Case** | Embedded in existing UI | Standalone application |
| **Theme Provider** | Disabled (`noThemeProvider=true`) | Enabled by default |
| **Screen Space** | Minimal (bottom corner) | Full viewport |
| **Auto-connect** | Yes (`connectOnMount=true`) | Optional |
| **Conversation Display** | Not included | Full conversation component |
| **Visualizers** | Not included | Voice and plasma visualizers |

**Sources**: [package/src/templates/Widget/index.tsx:1-170](), CHANGELOG.md

---

## Implementation Notes

### Performance Optimizations

- Component is wrapped in `React.memo` [package/src/templates/Widget/index.tsx:118]()
- `handleSend` uses `useCallback` to prevent re-renders [package/src/templates/Widget/index.tsx:53]()
- Widget only mounts `PipecatAppBase` when `isOpen` is true [package/src/templates/Widget/index.tsx:145]()

### Lifecycle Management

1. **Mount**: Toggle button rendered
2. **Open**: `PipecatAppBase` mounts, auto-connects, initializes devices
3. **Active**: Widget panel displays with live connection
4. **Close**: `PipecatAppBase` unmounts, disconnects, cleans up resources

### Error Handling

The template uses the render prop pattern to handle error states:
- Shows `SpinLoader` while client initializes
- Shows `ErrorCard` if connection fails
- Delegates error management to `PipecatAppBase`

**Sources**: [package/src/templates/Widget/index.tsx:129-137]()

---

## Related Components

- [ConsoleTemplate](#4.1.1) - Full-featured template alternative
- [PipecatAppBase](#4.2) - Underlying client lifecycle manager
- [UserAudioControl](#4.3.1) - Audio device management component used in the widget
- [TextInput](#4.4.2) - Standalone text input component (different from internal implementation)

**Sources**: [package/src/templates/Widget/index.tsx:1-19]()

---

# Page: PipecatAppBase

# PipecatAppBase

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [package/src/components/PipecatAppBase.tsx](package/src/components/PipecatAppBase.tsx)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/templates/Console/SmallWebRTCCodecSetter.tsx](package/src/templates/Console/SmallWebRTCCodecSetter.tsx)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)

</details>



The `PipecatAppBase` component is a foundational integration helper that simplifies the setup and lifecycle management of a Pipecat Client instance. It abstracts common initialization tasks, provider configuration, and connection management, reducing boilerplate code for voice AI applications.

This component serves as a middle-ground integration pattern between using pre-built templates and managing the Pipecat Client SDK directly. For information about templates that build upon PipecatAppBase, see [Templates](#4.1). For direct client usage without this helper, see [External Dependencies](#3.3).

**Sources**: [package/src/components/PipecatAppBase.tsx:1-322]()

---

## Component Role and Architecture

`PipecatAppBase` acts as a lifecycle manager and provider orchestrator for Pipecat Client applications. It initializes the client, manages transport layer setup, provides React context to child components, and handles connection state transitions.

### Core Responsibilities

The component handles the following initialization and management tasks:

| Responsibility | Implementation |
|---|---|
| **Client Creation** | Instantiates `PipecatClient` with specified transport type and options |
| **Transport Setup** | Creates and configures either `SmallWebRTCTransport` or `DailyTransport` |
| **Context Provision** | Wraps children in `PipecatClientProvider`, `ConversationProvider`, and optionally `ThemeProvider` |
| **Connection Management** | Provides `handleConnect` and `handleDisconnect` functions with error handling |
| **Audio Output** | Conditionally renders `PipecatClientAudio` component for bot audio playback |
| **Lifecycle Cleanup** | Automatically disconnects client and cleans up resources on unmount |
| **Device Initialization** | Optionally calls `client.initDevices()` on mount |
| **Auto-Connect** | Optionally establishes connection automatically on mount |

**Sources**: [package/src/components/PipecatAppBase.tsx:93-105](), [package/src/components/PipecatAppBase.tsx:217-260]()

---

## Component Lifecycle and Data Flow

The following diagram illustrates how `PipecatAppBase` orchestrates the client initialization and provider hierarchy:

```mermaid
graph TB
    Mount["PipecatAppBase Mount"]
    CreateTransport["createTransport()<br/>(lib/transports)"]
    CreateClient["new PipecatClient()"]
    InitDevices{"initDevicesOnMount?"}
    AutoConnect{"connectOnMount?"}
    SetupProviders["Setup Provider Hierarchy"]
    
    ThemeProvider["ThemeProvider<br/>(conditional)"]
    PCProvider["PipecatClientProvider"]
    ConvProvider["ConversationProvider"]
    AudioComp["PipecatClientAudio<br/>(conditional)"]
    Children["Render Children"]
    
    Mount --> CreateTransport
    CreateTransport --> CreateClient
    CreateClient --> InitDevices
    InitDevices -->|true| CallInitDevices["client.initDevices()"]
    InitDevices -->|false| AutoConnect
    CallInitDevices --> AutoConnect
    AutoConnect -->|true| CallConnect["startAndConnect()"]
    AutoConnect -->|false| SetupProviders
    CallConnect --> SetupProviders
    
    SetupProviders --> ThemeProvider
    ThemeProvider --> PCProvider
    PCProvider --> ConvProvider
    ConvProvider --> Children
    ConvProvider --> AudioComp
    
    Unmount["Component Unmount"] --> Cleanup["client.disconnect()<br/>setClient(null)"]
```

**Sources**: [package/src/components/PipecatAppBase.tsx:217-260](), [package/src/components/PipecatAppBase.tsx:307-321]()

---

## Connection State Management

`PipecatAppBase` provides two connection handler functions to child components. These functions manage the complete connection lifecycle, including starting the bot and handling errors.

```mermaid
sequenceDiagram
    participant Child as "Child Component"
    participant PAB as "PipecatAppBase"
    participant Client as "PipecatClient"
    participant Backend as "Pipecat Backend"
    
    Child->>PAB: handleConnect()
    PAB->>PAB: Check client.state<br/>(initialized/disconnected/error)
    PAB->>PAB: setError(null)
    
    alt startBotParams provided
        PAB->>Client: startBot(requestData)
        Client->>Backend: Start bot request
        Backend-->>Client: Response with connection params
        PAB->>PAB: setRawStartBotResponse()
        
        alt transportType === "smallwebrtc"
            PAB->>PAB: Extract iceConfig.iceServers
            PAB->>Client: transport.iceServers = servers
        end
        
        PAB->>PAB: startBotResponseTransformer()
        PAB->>PAB: setTransformedStartBotResponse()
        PAB->>Client: connect(transformedResponse)
    else connectParams provided
        PAB->>Client: connect(connectParams)
    end
    
    Client->>Backend: Establish WebRTC connection
    Backend-->>Client: Connection established
    Client-->>PAB: Connection ready
    
    Child->>PAB: handleDisconnect()
    PAB->>Client: disconnect()
    Client->>Backend: Close connection
```

**Sources**: [package/src/components/PipecatAppBase.tsx:173-211](), [package/src/components/PipecatAppBase.tsx:267-286]()

---

## Props and Configuration

### PipecatBaseProps

| Prop | Type | Required | Default | Description |
|---|---|---|---|---|
| `transportType` | `"smallwebrtc" \| "daily"` | Yes | - | Transport implementation to use |
| `connectParams` | `TransportConnectionParams` | No | - | Connection parameters when not using `startBotParams` |
| `startBotParams` | `APIRequest` | No | - | Parameters for `client.startBot()` call |
| `startBotResponseTransformer` | `(response) => TransportConnectionParams` | No | identity | Transform function for startBot response before connecting |
| `transportOptions` | `SmallWebRTCTransportConstructorOptions \| DailyTransportConstructorOptions` | No | - | Transport-specific configuration |
| `clientOptions` | `Partial<PipecatClientOptions>` | No | - | Pipecat Client configuration |
| `noThemeProvider` | `boolean` | No | `false` | Disable automatic ThemeProvider wrapping |
| `themeProps` | `Partial<ThemeProviderProps>` | No | - | Props to pass to ThemeProvider |
| `connectOnMount` | `boolean` | No | `false` | Auto-connect when component mounts |
| `initDevicesOnMount` | `boolean` | No | `false` | Auto-initialize devices when component mounts |
| `noAudioOutput` | `boolean` | No | `false` | Disable bot audio output (PipecatClientAudio) |
| `children` | `((props: PipecatBaseChildProps) => ReactNode) \| ReactNode` | Yes | - | Render prop function or direct children |

**Sources**: [package/src/components/PipecatAppBase.tsx:29-68]()

### PipecatBaseChildProps

When using the render prop pattern, `PipecatAppBase` passes the following props to the child function:

| Prop | Type | Description |
|---|---|---|
| `client` | `PipecatClient \| null` | Client instance; null during initialization |
| `handleConnect` | `() => void \| Promise<void>` | Function to initiate connection |
| `handleDisconnect` | `() => void \| Promise<void>` | Function to disconnect from session |
| `error` | `string \| null` | Error message if connection fails |
| `rawStartBotResponse` | `TransportConnectionParams \| unknown` | Raw response from startBot API call |
| `transformedStartBotResponse` | `TransportConnectionParams \| unknown` | Transformed response used for connection |

**Sources**: [package/src/components/PipecatAppBase.tsx:70-86](), [package/src/components/PipecatAppBase.tsx:298-305]()

---

## Usage Patterns

### Render Prop Pattern

The render prop pattern provides direct access to client instance, connection handlers, and error state. This is useful for building custom UIs that need explicit control over connection state.

```tsx
// Example from docs/content/docs/index.mdx
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  {({ client, handleConnect, handleDisconnect, error }) =>
    !client ? (
      <SpinLoader />
    ) : error ? (
      <ErrorCard>{error}</ErrorCard>
    ) : (
      <div>
        <ConnectButton 
          onConnect={handleConnect}
          onDisconnect={handleDisconnect}
        />
      </div>
    )
  }
</PipecatAppBase>
```

**Sources**: [docs/content/docs/index.mdx:111-163](), [docs/content/docs/hooks/PipecatAppBase.mdx:38-71]()

### Direct Children Pattern

The direct children pattern is simpler when using connected components that access client state via hooks. The component provides `PipecatClientProvider` context automatically.

```tsx
// Example from docs/content/docs/hooks/PipecatAppBase.mdx
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  <ConnectButton />
  <UserAudioControl />
  <Conversation />
</PipecatAppBase>
```

Child components access client state using hooks from `@pipecat-ai/client-react`:

```tsx
import { usePipecatClient } from "@pipecat-ai/client-react";

function CustomComponent() {
  const client = usePipecatClient();
  // Component has access to client instance
}
```

**Sources**: [docs/content/docs/hooks/PipecatAppBase.mdx:74-102](), [package/src/components/PipecatAppBase.tsx:307-315]()

---

## Transport Configuration

### SmallWebRTC Transport

The `smallwebrtc` transport provides lightweight WebRTC connectivity. When using `startBotParams`, `PipecatAppBase` automatically extracts ICE server configuration from the bot response:

```tsx
<PipecatAppBase
  transportType="smallwebrtc"
  startBotParams={{
    requestData: { /* bot config */ }
  }}
  transportOptions={{
    // SmallWebRTC specific options
  }}
>
  {/* children */}
</PipecatAppBase>
```

The component handles ICE server injection automatically:

```typescript
// From package/src/components/PipecatAppBase.tsx:182-194
if (transportType === "smallwebrtc") {
  if (
    typeof response === "object" &&
    response !== null &&
    "iceConfig" in response
  ) {
    const iceConfig = response.iceConfig as {
      iceServers: RTCIceServer[];
    };
    (client.transport as SmallWebRTCTransport).iceServers =
      iceConfig.iceServers;
  }
}
```

**Sources**: [package/src/components/PipecatAppBase.tsx:182-194](), [package/src/lib/transports.ts]()

### Daily Transport

The `daily` transport integrates with Daily.co infrastructure:

```tsx
<PipecatAppBase
  transportType="daily"
  connectParams={{
    roomUrl: "https://your-domain.daily.co/room-name"
  }}
  transportOptions={{
    // Daily specific options
  }}
>
  {/* children */}
</PipecatAppBase>
```

**Sources**: [package/src/components/PipecatAppBase.tsx:38-43]()

---

## Connection Methods

### Using connectParams

Provide connection parameters directly for simple scenarios:

```tsx
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{
    webrtcUrl: "/api/offer",
    // Additional connection params
  }}
>
  {/* children */}
</PipecatAppBase>
```

The client will call `connect(connectParams)` directly when `handleConnect()` is invoked.

**Sources**: [package/src/components/PipecatAppBase.tsx:200-202]()

### Using startBotParams

For applications that need to start a bot before connecting, use `startBotParams`:

```tsx
<PipecatAppBase
  transportType="smallwebrtc"
  startBotParams={{
    requestData: {
      model: "gpt-4",
      voice: "alloy"
    },
    endpoint: "/api/start-bot"
  }}
>
  {/* children */}
</PipecatAppBase>
```

The component will:
1. Call `client.startBot(startBotParams)`
2. Store the raw response in `rawStartBotResponse`
3. Transform the response using `startBotResponseTransformer`
4. Call `client.connect(transformedResponse)`

**Sources**: [package/src/components/PipecatAppBase.tsx:176-199]()

### Response Transformation

Use `startBotResponseTransformer` to modify the bot response before connecting:

```tsx
<PipecatAppBase
  transportType="smallwebrtc"
  startBotParams={{ /* ... */ }}
  startBotResponseTransformer={(response) => ({
    ...response,
    customParam: "custom-value"
  })}
>
  {/* children */}
</PipecatAppBase>
```

**Sources**: [package/src/components/PipecatAppBase.tsx:34-37](), [package/src/components/PipecatAppBase.tsx:196-198]()

---

## Provider Hierarchy

The component creates a nested provider structure that child components can access:

```mermaid
graph LR
    PAB["PipecatAppBase"]
    TP["ThemeProvider"]
    PCP["PipecatClientProvider"]
    CP["ConversationProvider"]
    PCA["PipecatClientAudio"]
    Children["children"]
    
    PAB --> TP
    TP --> PCP
    PCP --> CP
    CP --> Children
    CP --> PCA
    
    style PAB fill:#f9f9f9
    style TP fill:#f0f0f0
    style PCP fill:#e8e8e8
    style CP fill:#e0e0e0
```

| Provider | Purpose | Conditional |
|---|---|---|
| `ThemeProvider` | Manages theme state and persistence | Skipped if `noThemeProvider={true}` |
| `PipecatClientProvider` | Provides `PipecatClient` instance to hooks | Always included |
| `ConversationProvider` | Provides conversation state management | Always included |
| `PipecatClientAudio` | Renders bot audio output | Skipped if `noAudioOutput={true}` |

**Sources**: [package/src/components/PipecatAppBase.tsx:307-321]()

---

## Lifecycle Hooks and Effects

### Client Initialization Effect

The component creates the client instance in a `useEffect` that depends on transport configuration:

```typescript
// From package/src/components/PipecatAppBase.tsx:217-260
useEffect(() => {
  let currentClient: PipecatClient | null = null;

  (async () => {
    const transport = await createTransport(transportType, transportOptions);
    const pcClient = new PipecatClient({
      enableCam: false,
      enableMic: true,
      transport: transport,
      ...clientOptions,
    });
    currentClient = pcClient;
    setClient(pcClient);

    if (initDevicesOnMount) {
      await pcClient.initDevices();
    }

    if (connectOnMount) {
      await startAndConnect(pcClient);
    }
  })();

  return () => {
    currentClient?.disconnect();
    setClient(null);
    setError(null);
  };
}, [clientOptions, connectOnMount, initDevicesOnMount, startAndConnect, transportOptions, transportType]);
```

This effect:
- Creates a new transport and client when dependencies change
- Optionally initializes devices on mount
- Optionally auto-connects on mount
- Cleans up by disconnecting on unmount or dependency change

**Sources**: [package/src/components/PipecatAppBase.tsx:217-260]()

### State Management

The component maintains three pieces of local state:

| State Variable | Type | Purpose |
|---|---|---|
| `client` | `PipecatClient \| null` | Current client instance |
| `error` | `string \| null` | Connection error message |
| `rawStartBotResponse` | `TransportConnectionParams \| unknown` | Unmodified startBot API response |
| `transformedStartBotResponse` | `TransportConnectionParams \| unknown` | Transformed response used for connection |

**Sources**: [package/src/components/PipecatAppBase.tsx:165-171]()

---

## Conditional Rendering

The component implements a loading pattern that prevents rendering providers until the client is initialized:

```typescript
// From package/src/components/PipecatAppBase.tsx:292-296
if (!client) {
  return typeof children === "function"
    ? children({ client: null, error: null })
    : children;
}
```

This ensures that:
- `PipecatClientProvider` only renders when client is ready
- Render prop functions can handle loading state explicitly
- Direct children are rendered immediately (they should handle loading internally)

**Sources**: [package/src/components/PipecatAppBase.tsx:288-296]()

---

## Integration with Templates

Templates like `ConsoleTemplate` and `WidgetTemplate` use `PipecatAppBase` internally to manage client lifecycle:

```typescript
// From package/src/templates/Widget/index.tsx:123-139
<PipecatAppBase
  connectParams={connectParams || {}}
  transportType="smallwebrtc"
  noThemeProvider
  connectOnMount
>
  {({ client, error }: PipecatBaseChildProps) => {
    return !client ? (
      <SpinLoader />
    ) : error ? (
      <ErrorCard>{error}</ErrorCard>
    ) : (
      <WidgetPanel {...rest} />
    );
  }}
</PipecatAppBase>
```

**Sources**: [package/src/templates/Widget/index.tsx:123-139](), [package/src/templates/Console/index.tsx]()

---

## Error Handling

Connection errors are caught and stored in component state, then passed to children:

```typescript
// From package/src/components/PipecatAppBase.tsx:203-208
catch (err) {
  console.error("Connection error:", err);
  setError(
    `Failed to start session: ${err instanceof Error ? err.message : String(err)}`,
  );
}
```

Child components can display errors using the `error` prop:

```tsx
{({ error }) => error ? (
  <ErrorCard>{error}</ErrorCard>
) : (
  // Normal UI
)}
```

**Sources**: [package/src/components/PipecatAppBase.tsx:203-208](), [package/src/components/PipecatAppBase.tsx:298-305]()

---

## Related Components and Hooks

Components and hooks commonly used with `PipecatAppBase`:

| Component/Hook | Purpose | Reference |
|---|---|---|
| `usePipecatConnectionState` | Access simplified connection state | [Connection State Hooks](#5.1) |
| `usePipecatConversation` | Access conversation state | [Conversation Hooks](#5.2) |
| `PipecatClientProvider` | Context provider (created by PipecatAppBase) | [Context Providers](#5.4) |
| `ConnectButton` | Button component with connection handlers | [UI Primitives](#4.7) |
| `ConsoleTemplate` | Full template using PipecatAppBase | [ConsoleTemplate](#4.1.1) |
| `WidgetTemplate` | Compact template using PipecatAppBase | [WidgetTemplate](#4.1.2) |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97](), [package/src/components/PipecatAppBase.tsx:1-322]()

---

# Page: Media Device Components

# Media Device Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioControl.mdx](docs/content/docs/components/UserAudioControl.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/DeviceDropDown.tsx](package/src/components/elements/DeviceDropDown.tsx)
- [package/src/components/elements/DeviceSelect.stories.tsx](package/src/components/elements/DeviceSelect.stories.tsx)
- [package/src/components/elements/DeviceSelect.tsx](package/src/components/elements/DeviceSelect.tsx)
- [package/src/components/elements/UserAudioControl.stories.tsx](package/src/components/elements/UserAudioControl.stories.tsx)
- [package/src/components/elements/UserAudioControl.tsx](package/src/components/elements/UserAudioControl.tsx)
- [package/src/components/elements/UserAudioOutputControl.tsx](package/src/components/elements/UserAudioOutputControl.tsx)
- [package/src/components/elements/UserVideoControl.stories.tsx](package/src/components/elements/UserVideoControl.stories.tsx)

</details>



This document covers the media device management components in the voice UI kit, which provide user interfaces for controlling audio input, video input, and audio output devices. These components integrate with the RTVI client system to manage microphones, cameras, and speakers during voice AI sessions.

For information about panel components that contain these media components, see [Panel Components](#4.4). For details about the underlying RTVI client integration, see [Architecture](#3).

## Overview

The voice UI kit provides three core media device components that handle device selection and control:

| Component | Purpose | Device Type |
|-----------|---------|-------------|
| `UserAudio` | Microphone control and selection | Audio input |
| `UserVideo` | Camera control and selection | Video input |
| `AudioOutput` | Speaker selection | Audio output |

These components provide consistent interfaces for device management across voice AI applications and integrate seamlessly with the RTVI client system for real-time communication.

## Component Architecture

```mermaid
graph TD
    subgraph "Media Device Components"
        UA["UserAudio"]
        UV["UserVideo"] 
        AO["AudioOutput"]
    end
    
    subgraph "RTVI Client Integration"
        ClientMicToggle["RTVIClientMicToggle"]
        ClientCamToggle["RTVIClientCamToggle"]
        ClientVideo["RTVIClientVideo"]
        MediaDevicesHook["useRTVIClientMediaDevices"]
        ClientHook["useRTVIClient"]
    end
    
    subgraph "UI Components"
        Button["Button"]
        ButtonGroup["ButtonGroup"]
        DropdownMenu["DropdownMenu"]
        Select["Select"]
        VoiceViz["VoiceVisualizer"]
    end
    
    subgraph "Device Management"
        MicDevices["availableMics[]"]
        CamDevices["availableCams[]"]
        SpeakerDevices["availableSpeakers[]"]
    end
    
    UA --> ClientMicToggle
    UA --> MediaDevicesHook
    UA --> ClientHook
    UA --> VoiceViz
    
    UV --> ClientCamToggle
    UV --> ClientVideo
    UV --> MediaDevicesHook
    
    AO --> MediaDevicesHook
    
    UA --> Button
    UA --> ButtonGroup
    UA --> DropdownMenu
    
    UV --> Button
    UV --> ButtonGroup
    UV --> DropdownMenu
    
    AO --> Select
    
    MediaDevicesHook --> MicDevices
    MediaDevicesHook --> CamDevices
    MediaDevicesHook --> SpeakerDevices
```

Sources: [src/components/elements/UserAudio.tsx:1-94](), [src/components/elements/UserVideo.tsx:1-72](), [src/components/elements/AudioOutput.tsx:1-53]()

## UserAudio Component

The `UserAudio` component provides microphone control with device selection and voice activity visualization.

### Features

- **Microphone Toggle**: Enable/disable microphone input
- **Device Selection**: Dropdown menu for selecting from available microphones
- **Voice Visualization**: Real-time audio level display using `VoiceVisualizer`
- **Disabled State**: Graceful handling when audio is disabled in client configuration

### Implementation Details

The component uses several RTVI hooks and components:

```mermaid
graph LR
    subgraph "UserAudio Implementation"
        Component["UserAudio"]
        Toggle["RTVIClientMicToggle"]
        Devices["useRTVIClientMediaDevices"]
        Client["useRTVIClient"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "State Management"
        MicEnabled["isMicEnabled"]
        AvailableMics["availableMics"]
        SelectedMic["selectedMic"]
        UpdateMic["updateMic()"]
    end
    
    subgraph "UI Elements"
        MicButton["Mic Toggle Button"]
        DeviceDropdown["Device Dropdown"]
        VoiceDisplay["Voice Level Display"]
    end
    
    Component --> Toggle
    Component --> Devices
    Component --> Client
    Component --> Visualizer
    
    Toggle --> MicEnabled
    Devices --> AvailableMics
    Devices --> SelectedMic
    Devices --> UpdateMic
    
    MicEnabled --> MicButton
    AvailableMics --> DeviceDropdown
    SelectedMic --> DeviceDropdown
    Visualizer --> VoiceDisplay
```

The component checks if audio is enabled via the client configuration at [src/components/elements/UserAudio.tsx:24-25]() and initializes devices when the client is in idle or disconnected state at [src/components/elements/UserAudio.tsx:27-33]().

Sources: [src/components/elements/UserAudio.tsx:20-94]()

## UserVideo Component

The `UserVideo` component manages camera control and video display with device selection capabilities.

### Features

- **Camera Toggle**: Enable/disable camera input
- **Video Display**: Live video feed from selected camera
- **Device Selection**: Dropdown menu for selecting from available cameras
- **Off State Display**: Shows "Camera is off" message when disabled

### Component Structure

The component integrates camera control with video display:

```mermaid
graph TD
    subgraph "UserVideo Structure"
        Container["Video Container"]
        VideoFeed["RTVIClientVideo"]
        Controls["Camera Controls"]
        OffMessage["Camera Off Message"]
    end
    
    subgraph "Control Elements"
        ToggleBtn["Camera Toggle Button"]
        DeviceBtn["Device Selection Button"]
        DeviceMenu["Device Dropdown Menu"]
    end
    
    subgraph "State Dependent Display"
        EnabledView["Video Feed (enabled)"]
        DisabledView["Off Message (disabled)"]
    end
    
    Container --> VideoFeed
    Container --> Controls
    Container --> OffMessage
    
    Controls --> ToggleBtn
    Controls --> DeviceBtn
    DeviceBtn --> DeviceMenu
    
    VideoFeed --> EnabledView
    OffMessage --> DisabledView
```

The video container adapts its styling based on camera state, using `aspect-video` when enabled and `h-12` when disabled at [src/components/elements/UserVideo.tsx:24-27]().

Sources: [src/components/elements/UserVideo.tsx:17-71]()

## AudioOutput Component

The `AudioOutput` component provides a simple interface for selecting audio output devices (speakers).

### Features

- **Device Selection**: Dropdown select for choosing from available speakers
- **Accessible Labels**: Proper labeling for screen readers
- **Fallback Labels**: Displays device ID prefix when device label is unavailable

### Implementation

The component uses a straightforward select interface:

```mermaid
graph LR
    subgraph "AudioOutput Flow"
        Component["AudioOutput"]
        Hook["useRTVIClientMediaDevices"]
        Select["Select Component"]
        Handler["handleDeviceChange()"]
    end
    
    subgraph "Device Data"
        Available["availableSpeakers[]"]
        Selected["selectedSpeaker"]
        Update["updateSpeaker()"]
    end
    
    subgraph "UI Elements"
        Label["Audio Output Label"]
        Trigger["SelectTrigger"]
        Content["SelectContent"]
        Items["SelectItem[]"]
    end
    
    Component --> Hook
    Component --> Select
    Component --> Handler
    
    Hook --> Available
    Hook --> Selected
    Hook --> Update
    
    Select --> Label
    Select --> Trigger
    Select --> Content
    Available --> Items
    
    Handler --> Update
```

The component generates fallback labels for devices without names at [src/components/elements/AudioOutput.tsx:44](), using the format `Speaker ${deviceId.slice(0, 5)}`.

Sources: [src/components/elements/AudioOutput.tsx:16-51]()

## Device Management Integration

All media device components rely on the `useRTVIClientMediaDevices` hook for device enumeration and control:

### Available Hook Methods

| Method | Purpose | Returned Data |
|--------|---------|---------------|
| `availableMics` | List microphone devices | `MediaDeviceInfo[]` |
| `selectedMic` | Current microphone | `MediaDeviceInfo \| undefined` |
| `updateMic(deviceId)` | Change microphone | `void` |
| `availableCams` | List camera devices | `MediaDeviceInfo[]` |
| `selectedCam` | Current camera | `MediaDeviceInfo \| undefined` |
| `updateCam(deviceId)` | Change camera | `void` |
| `availableSpeakers` | List speaker devices | `MediaDeviceInfo[]` |
| `selectedSpeaker` | Current speaker | `MediaDeviceInfo \| undefined` |
| `updateSpeaker(deviceId)` | Change speaker | `void` |

### Device Initialization Flow

```mermaid
sequenceDiagram
    participant Component as "Media Component"
    participant Hook as "useRTVIClientMediaDevices"
    participant Client as "RTVIClient"
    participant Browser as "Browser MediaDevices"
    
    Component->>Hook: Request device list
    Hook->>Client: Check client state
    
    alt Client idle/disconnected
        Client->>Browser: initDevices()
        Browser->>Client: Device permissions
        Client->>Hook: Device list updated
    end
    
    Hook->>Component: Return available devices
    Component->>Hook: updateDevice(deviceId)
    Hook->>Client: Set active device
    Client->>Browser: Apply device change
```

The device initialization is handled automatically by the RTVI client system, with components triggering initialization when needed at [src/components/elements/UserAudio.tsx:30-32]().

Sources: [src/components/elements/UserAudio.tsx:22](), [src/components/elements/UserVideo.tsx:18](), [src/components/elements/AudioOutput.tsx:17-18]()

---

# Page: UserAudioControl

# UserAudioControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioControl.mdx](docs/content/docs/components/UserAudioControl.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/UserAudioControl.stories.tsx](package/src/components/elements/UserAudioControl.stories.tsx)
- [package/src/components/elements/UserAudioControl.tsx](package/src/components/elements/UserAudioControl.tsx)

</details>



The `UserAudioControl` component provides a comprehensive interface for managing microphone and speaker devices in voice applications. It combines microphone toggle functionality, device selection dropdowns, and optional audio visualization in a single unified control. The component is available in two variants: a connected variant that automatically integrates with the Pipecat Client SDK, and a headless variant that accepts all state and callbacks as props for maximum flexibility.

For camera device management, see [UserVideoControl](#4.3.2). For screen sharing controls, see [UserScreenControl](#4.3.3). For standalone device selection components, see [DeviceDropDown](#4.3.4) and [DeviceSelect](#4.3.4).

---

## Component Architecture

The `UserAudioControl` component is structured as two separate but related components that share a common UI implementation but differ in how they obtain and manage state.

```mermaid
graph TB
    subgraph "UserAudioControl (Connected)"
        UAC[UserAudioControl]
        PipecatHooks[Pipecat SDK Hooks]
        MicToggle[PipecatClientMicToggle]
        
        UAC -->|uses| PipecatHooks
        UAC -->|wraps with| MicToggle
    end
    
    subgraph "UserAudioComponent (Headless)"
        UACC[UserAudioComponent]
        PropState[Props: isMicEnabled, onClick, devices]
    end
    
    subgraph "Shared UI Implementation"
        ButtonComp[Button with Icon]
        Visualizer[VoiceVisualizer]
        DropdownMenu[DropdownMenu]
        DeviceList[Device List Items]
        
        ButtonComp --> Visualizer
        DropdownMenu --> DeviceList
    end
    
    UAC -->|renders| UACC
    UACC -->|renders| ButtonComp
    UACC -->|renders| DropdownMenu
    
    PipecatHooks -->|provides data| UACC
    MicToggle -->|provides toggle| UACC
    PropState -->|provides data| UACC
    
    subgraph "External Components"
        Button["Button (UI Primitive)"]
        ButtonGroup["ButtonGroup"]
        DDM["DropdownMenu Components"]
        VV["VoiceVisualizer"]
    end
    
    ButtonComp -.->|uses| Button
    ButtonComp -.->|wrapped in| ButtonGroup
    DropdownMenu -.->|uses| DDM
    Visualizer -.->|uses| VV
```

**Sources:** [package/src/components/elements/UserAudioControl.tsx:1-388]()

---

## Component Variants

### Connected Variant: UserAudioControl

The `UserAudioControl` component automatically integrates with the Pipecat Client SDK through React hooks and context providers. It must be used within a `PipecatClientProvider` context.

```mermaid
graph LR
    PCP["PipecatClientProvider"]
    UAC["UserAudioControl"]
    Hooks["usePipecatClientMediaDevices<br/>usePipecatClientTransportState"]
    Toggle["PipecatClientMicToggle"]
    UACC["UserAudioComponent"]
    
    PCP -->|provides context| UAC
    UAC -->|calls| Hooks
    UAC -->|wraps with| Toggle
    Hooks -->|device data| UACC
    Toggle -->|toggle callback| UACC
    UAC -->|renders| UACC
```

The connected variant implementation is defined at [package/src/components/elements/UserAudioControl.tsx:346-385](). It:

- Calls `usePipecatClientMediaDevices()` to get microphone and speaker device lists and selection functions
- Calls `usePipecatClientTransportState()` to determine loading state
- Wraps the component in `PipecatClientMicToggle` to get microphone toggle functionality
- Passes all state to `UserAudioComponent` for rendering

**Sources:** [package/src/components/elements/UserAudioControl.tsx:330-385]()

### Headless Variant: UserAudioComponent

The `UserAudioComponent` is a pure React component that accepts all state and callbacks as props. This variant enables usage outside the Pipecat ecosystem or with custom state management solutions.

The headless variant is defined at [package/src/components/elements/UserAudioControl.tsx:138-328](). It accepts device data, selection callbacks, and toggle functionality through the `ComponentProps` interface defined at [package/src/components/elements/UserAudioControl.tsx:100-117]().

**Sources:** [package/src/components/elements/UserAudioControl.tsx:96-328]()

---

## Props Interface

### Base Props (Props Interface)

The `Props` interface ([package/src/components/elements/UserAudioControl.tsx:38-94]()) defines configuration options shared by both variants:

| Prop Category | Props | Description |
|---------------|-------|-------------|
| **Button Styling** | `variant`, `size`, `state` | Control button appearance using button variant system |
| **Custom Classes** | `classNames.button`, `classNames.buttongroup`, `classNames.dropdownMenuTrigger`, etc. | CSS classes for specific component parts |
| **Device Picker** | `noDevicePicker`, `dropdownMenuLabel`, `noMicrophones`, `noSpeakers` | Control device dropdown visibility and content |
| **Device Labels** | `microphoneLabel`, `speakerLabel` | Customize section labels in dropdown |
| **Visualizer** | `noVisualizer`, `visualizerProps` | Control audio visualization display and configuration |
| **Disabled State** | `noAudio`, `noAudioText` | Handle disabled/unavailable audio state |
| **Text Display** | `activeText`, `inactiveText`, `noIcon` | Customize button text and icon display |
| **Pass-through Props** | `buttonProps`, `dropdownButtonProps` | Forward additional props to underlying components |

### Component Props (ComponentProps Interface)

The `ComponentProps` interface ([package/src/components/elements/UserAudioControl.tsx:100-117]()) extends `Props` with state and callback props for the headless variant:

| Prop | Type | Description |
|------|------|-------------|
| `onClick` | `() => void` | Callback invoked when microphone toggle button is clicked |
| `isMicEnabled` | `boolean` | Current microphone enabled state |
| `availableMics` | `MediaDeviceInfo[]` | Array of available microphone devices |
| `selectedMic` | `OptionalMediaDeviceInfo` | Currently selected microphone |
| `updateMic` | `(deviceId: string) => void` | Callback to update selected microphone |
| `availableSpeakers` | `MediaDeviceInfo[]` | Array of available speaker devices |
| `selectedSpeaker` | `OptionalMediaDeviceInfo` | Currently selected speaker |
| `updateSpeaker` | `(deviceId: string) => void` | Callback to update selected speaker |

**Sources:** [package/src/components/elements/UserAudioControl.tsx:38-117]()

---

## Integration with Pipecat Client SDK

The connected `UserAudioControl` variant integrates with three Pipecat Client React SDK constructs:

```mermaid
sequenceDiagram
    participant App as Application
    participant UAC as UserAudioControl
    participant MDHook as usePipecatClientMediaDevices
    participant TSHook as usePipecatClientTransportState
    participant Toggle as PipecatClientMicToggle
    participant UACC as UserAudioComponent
    participant Client as PipecatClient
    
    App->>UAC: Render <UserAudioControl />
    UAC->>MDHook: Call hook
    MDHook->>Client: Get media devices
    Client-->>MDHook: Device arrays + callbacks
    MDHook-->>UAC: availableMics, selectedMic, updateMic,<br/>availableSpeakers, selectedSpeaker, updateSpeaker
    
    UAC->>TSHook: Call hook
    TSHook->>Client: Get transport state
    Client-->>TSHook: "connected" | "disconnected" | etc.
    TSHook-->>UAC: transportState
    
    UAC->>Toggle: Render with children function
    Toggle->>Client: Access mic state
    Client-->>Toggle: isMicEnabled, onClick
    Toggle-->>UAC: Render props
    
    UAC->>UACC: Render with all props
    UACC-->>App: UI rendered
    
    Note over App,Client: User clicks microphone button
    App->>UACC: User interaction
    UACC->>Toggle: onClick()
    Toggle->>Client: Toggle microphone
    Client-->>Toggle: State updated
    Toggle-->>UACC: Re-render with new state
```

The integration points are:

1. **`usePipecatClientMediaDevices`** ([package/src/components/elements/UserAudioControl.tsx:350-357]()): Provides device enumeration and selection
2. **`usePipecatClientTransportState`** ([package/src/components/elements/UserAudioControl.tsx:359-361]()): Determines loading state based on connection status
3. **`PipecatClientMicToggle`** ([package/src/components/elements/UserAudioControl.tsx:364-383]()): Provides render props pattern for microphone toggle functionality

**Sources:** [package/src/components/elements/UserAudioControl.tsx:346-385]()

---

## Component UI Structure

The rendered component consists of a `ButtonGroup` containing a main control button and an optional device picker dropdown:

```mermaid
graph TB
    subgraph "UserAudioComponent Render Output"
        BG["ButtonGroup<br/>(gap-[1px] unless outline variant)"]
        
        subgraph "Main Control Button"
            Btn["Button<br/>(variant, size, state props)"]
            Icon["MicIcon / MicOffIcon<br/>(unless noIcon=true)"]
            Text["activeText / inactiveText<br/>(conditional display)"]
            Viz["VoiceVisualizer<br/>(unless noVisualizer=true)"]
            Children["children prop content"]
            
            Btn --> Icon
            Btn --> Text
            Btn --> Viz
            Btn --> Children
        end
        
        subgraph "Device Picker Dropdown"
            DDM["DropdownMenu<br/>(unless noDevicePicker=true or no devices)"]
            Trigger["DropdownMenuTrigger<br/>(ChevronDownIcon button)"]
            Content["DropdownMenuContent"]
            
            subgraph "Dropdown Content Structure"
                Label["DropdownMenuLabel<br/>(dropdownMenuLabel prop)"]
                Sep1["DropdownMenuSeparator"]
                MicSection["Microphone Section<br/>(unless noMicrophones=true)"]
                MicLabel["DropdownMenuLabel<br/>(microphoneLabel prop)"]
                MicItems["DropdownMenuCheckboxItem<br/>(for each availableMics)"]
                Sep2["DropdownMenuSeparator"]
                SpeakerSection["Speaker Section<br/>(unless noSpeakers=true)"]
                SpeakerLabel["DropdownMenuLabel<br/>(speakerLabel prop)"]
                SpeakerItems["DropdownMenuCheckboxItem<br/>(for each availableSpeakers)"]
            end
            
            DDM --> Trigger
            DDM --> Content
            Content --> Label
            Content --> Sep1
            Content --> MicSection
            MicSection --> MicLabel
            MicSection --> MicItems
            Content --> Sep2
            Content --> SpeakerSection
            SpeakerSection --> SpeakerLabel
            SpeakerSection --> SpeakerItems
        end
        
        BG --> Btn
        BG --> DDM
    end
```

The rendering logic handles three distinct states:

1. **No Audio / Loading State** ([package/src/components/elements/UserAudioControl.tsx:173-194]()): Renders disabled button with `noAudioText` or loading spinner
2. **Audio Enabled State** ([package/src/components/elements/UserAudioControl.tsx:196-320]()): Renders interactive button with optional visualizer and device picker
3. **Dropdown Hidden State**: When `noDevicePicker=true` or both `noMicrophones` and `noSpeakers` are true, dropdown is not rendered

**Sources:** [package/src/components/elements/UserAudioControl.tsx:138-328]()

---

## Device Management

The component supports selection of both microphone and speaker devices through a unified dropdown interface.

### Device Dropdown Structure

The dropdown is conditionally rendered based on multiple factors ([package/src/components/elements/UserAudioControl.tsx:170-248]()):

```mermaid
flowchart TD
    Start["Render UserAudioComponent"]
    CheckNoDevice{"noDevicePicker prop?"}
    CheckDeviceTypes{"noMicrophones AND<br/>noSpeakers?"}
    NoDropdown["noDropdown = true<br/>Skip dropdown render"]
    CheckMics{"availableMics.length > 0<br/>AND !noMicrophones?"}
    CheckSpeakers{"availableSpeakers.length > 0<br/>AND !noSpeakers?"}
    RenderDropdown["Render DropdownMenu"]
    
    Start --> CheckNoDevice
    CheckNoDevice -->|true| NoDropdown
    CheckNoDevice -->|false| CheckDeviceTypes
    CheckDeviceTypes -->|true| NoDropdown
    CheckDeviceTypes -->|false| CheckMics
    CheckMics -->|true| RenderDropdown
    CheckMics -->|false| CheckSpeakers
    CheckSpeakers -->|true| RenderDropdown
    CheckSpeakers -->|false| NoDropdown
```

### Microphone Section

When microphones are available and not disabled ([package/src/components/elements/UserAudioControl.tsx:276-294]()):

- Displays `microphoneLabel` (default: "Microphones") with microphone icon
- Renders `DropdownMenuCheckboxItem` for each device in `availableMics`
- Marks item as checked when `selectedMic.deviceId` matches
- Calls `updateMic(device.deviceId)` on selection
- Shows device label or fallback format: `Microphone ${deviceId.slice(0, 5)}`

### Speaker Section

When speakers are available and not disabled ([package/src/components/elements/UserAudioControl.tsx:298-314]()):

- Displays `speakerLabel` (default: "Speakers") with speaker icon
- Renders `DropdownMenuCheckboxItem` for each device in `availableSpeakers`
- Marks item as checked when `selectedSpeaker.deviceId` matches
- Calls `updateSpeaker(device.deviceId)` on selection
- Shows device label or fallback format: `Speaker ${deviceId.slice(0, 5)}`

**Sources:** [package/src/components/elements/UserAudioControl.tsx:170-320]()

---

## Visual States

The component displays different visual states based on microphone status and configuration:

### State Determination

```mermaid
flowchart TD
    Start["Determine Button State"]
    CheckNoAudio{"noAudio=true OR<br/>buttonProps.isLoading?"}
    Disabled["Render Disabled Button<br/>MicOffIcon, noAudioText"]
    CheckState{"state prop provided?"}
    UseStateProp["Use state prop"]
    CheckMicEnabled{"isMicEnabled?"}
    DefaultState["state = 'default'"]
    InactiveState["state = 'inactive'"]
    
    RenderButton["Render Button with:<br/>- Icon (Mic/MicOff)<br/>- Text (active/inactive)<br/>- Visualizer (if enabled)"]
    
    Start --> CheckNoAudio
    CheckNoAudio -->|true| Disabled
    CheckNoAudio -->|false| CheckState
    CheckState -->|yes| UseStateProp
    CheckState -->|no| CheckMicEnabled
    CheckMicEnabled -->|true| DefaultState
    CheckMicEnabled -->|false| InactiveState
    UseStateProp --> RenderButton
    DefaultState --> RenderButton
    InactiveState --> RenderButton
```

### State-Specific Rendering

| State | Icon | Text Display | Visualizer | Button Styling |
|-------|------|--------------|------------|----------------|
| **Disabled/Loading** | `MicOffIcon` | `noAudioText` (default: "Audio disabled") | Hidden | `disabled` prop set |
| **Active (default)** | `MicIcon` | `activeText` if provided | Shown (unless `noVisualizer`) | Default styling |
| **Inactive** | `MicOffIcon` | `inactiveText` if provided | Hidden | `state="inactive"` styling |

The connected variant automatically sets loading state when `transportState` is "disconnected" or "initializing" ([package/src/components/elements/UserAudioControl.tsx:359-361]()).

**Sources:** [package/src/components/elements/UserAudioControl.tsx:173-247](), [package/src/components/elements/UserAudioControl.tsx:359-379]()

---

## VoiceVisualizer Integration

The component includes optional audio visualization capabilities through the `VoiceVisualizer` component.

### Visualizer Rendering Logic

The visualizer is rendered when ([package/src/components/elements/UserAudioControl.tsx:230-246]()):

1. `noVisualizer` prop is false (default)
2. Audio is not disabled
3. Component is not in loading state

### Visualizer Configuration

Default visualizer props ([package/src/components/elements/UserAudioControl.tsx:232-245]()):

| Prop | Value | Description |
|------|-------|-------------|
| `participantType` | `"local"` | Visualizes local user audio |
| `backgroundColor` | `"transparent"` | Transparent background |
| `barCount` | `10` | Number of frequency bars |
| `barGap` | `2` | Space between bars (px) |
| `barMaxHeight` | Size-dependent: `lg=24`, `xl=36`, default=`20` | Maximum bar height (px) |
| `barOrigin` | `"center"` | Bars grow from center |
| `barWidth` | `3` | Width of each bar (px) |
| `barColor` | `"currentColor"` | Inherits button text color |
| `className` | Button accent color class | Applies variant-specific color |

Additional configuration can be passed via `visualizerProps` prop.

**Sources:** [package/src/components/elements/UserAudioControl.tsx:230-246]()

---

## Customization System

The component provides multiple layers of customization through props:

### CSS Class Customization

The `classNames` prop ([package/src/components/elements/UserAudioControl.tsx:48-63]()) accepts an object with keys for different component parts:

```mermaid
graph TB
    CN["classNames prop"]
    
    subgraph "Button Customization"
        BtnCls["button: Main button classes"]
        BGCls["buttongroup: ButtonGroup wrapper"]
        ATCls["activeText: Active state text"]
        ITCls["inactiveText: Inactive state text"]
    end
    
    subgraph "Dropdown Customization"
        TriggerCls["dropdownMenuTrigger: Dropdown button"]
        ContentCls["dropdownMenuContent: Menu container"]
        ItemCls["dropdownMenuCheckboxItem: Menu items"]
    end
    
    CN --> BtnCls
    CN --> BGCls
    CN --> ATCls
    CN --> ITCls
    CN --> TriggerCls
    CN --> ContentCls
    CN --> ItemCls
```

### Prop Forwarding

Additional props can be forwarded to underlying components:

- **`buttonProps`** ([package/src/components/elements/UserAudioControl.tsx:46]()): Passed to main `Button` component
- **`dropdownButtonProps`** ([package/src/components/elements/UserAudioControl.tsx:65]()): Passed to dropdown trigger `Button`
- **`visualizerProps`** ([package/src/components/elements/UserAudioControl.tsx:81]()): Passed to `VoiceVisualizer` component

### Feature Flags

Boolean props control major component features:

| Flag | Effect | Default |
|------|--------|---------|
| `noDevicePicker` | Hides device selection dropdown | `false` |
| `noMicrophones` | Hides microphone section from dropdown | `false` |
| `noSpeakers` | Hides speaker section from dropdown | `false` |
| `noVisualizer` | Hides audio visualizer | `false` |
| `noAudio` | Shows disabled state | `false` |
| `noIcon` | Hides microphone icon | `false` |

**Sources:** [package/src/components/elements/UserAudioControl.tsx:38-94]()

---

## Usage Patterns

### Pattern 1: Connected Component with Defaults

The simplest usage pattern relies on automatic SDK integration:

```tsx
<PipecatClientProvider client={pipecatClient}>
  <UserAudioControl />
</PipecatClientProvider>
```

This pattern requires:
- `PipecatClientProvider` wrapping the component
- `client.initDevices()` called before rendering

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:32-44]()

### Pattern 2: Connected Component with Customization

Add styling and behavior customization while maintaining SDK integration:

```tsx
<UserAudioControl
  variant="primary"
  size="lg"
  activeText="Recording..."
  inactiveText="Click to record"
  noSpeakers={true}
  visualizerProps={{
    barCount: 15,
    barMaxHeight: 30
  }}
/>
```

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:397-577]()

### Pattern 3: Headless Component with Custom State

Use the headless variant for complete control over state management:

```tsx
const [micEnabled, setMicEnabled] = useState(false);
const [selectedMic, setSelectedMic] = useState<MediaDeviceInfo | null>(null);
const [mics, setMics] = useState<MediaDeviceInfo[]>([]);

<UserAudioComponent
  isMicEnabled={micEnabled}
  onClick={() => setMicEnabled(!micEnabled)}
  availableMics={mics}
  selectedMic={selectedMic}
  updateMic={(deviceId) => {
    const mic = mics.find(m => m.deviceId === deviceId);
    if (mic) setSelectedMic(mic);
  }}
/>
```

This pattern enables:
- Integration with custom state management (Redux, Zustand, etc.)
- Use outside Pipecat ecosystem
- Custom device enumeration logic

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:182-214](), [package/src/components/elements/UserAudioControl.tsx:96-117]()

### Pattern 4: Minimal Microphone Toggle

Hide all extra features for a simple toggle button:

```tsx
<UserAudioControl
  noDevicePicker={true}
  noVisualizer={true}
  activeText="Mic On"
  inactiveText="Mic Off"
/>
```

**Sources:** [docs/content/docs/components/UserAudioControl.mdx:442-452]()

---

## Testing and Stories

The component includes comprehensive Storybook stories at [package/src/components/elements/UserAudioControl.stories.tsx:1-328]() demonstrating:

1. **No Audio Story** ([package/src/components/elements/UserAudioControl.stories.tsx:68-92]()): Disabled state with various sizes and variants
2. **Default Story** ([package/src/components/elements/UserAudioControl.stories.tsx:97-216]()): All button variants with different states
3. **Text Only Story** ([package/src/components/elements/UserAudioControl.stories.tsx:221-258]()): Icon-less variants with state-based text
4. **Connected Story** ([package/src/components/elements/UserAudioControl.stories.tsx:263-327]()): Full SDK integration with device initialization

The stories use Ladle decorators to set up `PipecatClientProvider` context and initialize devices for testing.

**Sources:** [package/src/components/elements/UserAudioControl.stories.tsx:1-328]()

---

# Page: UserVideoControl

# UserVideoControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/DeviceDropDown.tsx](package/src/components/elements/DeviceDropDown.tsx)
- [package/src/components/elements/DeviceSelect.stories.tsx](package/src/components/elements/DeviceSelect.stories.tsx)
- [package/src/components/elements/DeviceSelect.tsx](package/src/components/elements/DeviceSelect.tsx)
- [package/src/components/elements/UserAudioOutputControl.tsx](package/src/components/elements/UserAudioOutputControl.tsx)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.stories.tsx](package/src/components/elements/UserVideoControl.stories.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `UserVideoControl` component provides camera management functionality, including camera toggle, device selection, and optional video preview display. It exists in two forms: a connected variant that integrates with the Pipecat Client SDK, and a headless variant for framework-agnostic usage.

For audio device management, see [UserAudioControl](#4.3.1). For screen sharing functionality, see [UserScreenControl](#4.3.3). For device selection UI patterns, see [Device Selection Components](#4.3.4).

## Component Variants

The UserVideoControl system consists of two components that share the same UI structure but differ in state management:

```mermaid
graph TB
    subgraph "Connected Variant"
        UVC[UserVideoControl]
        UVC --> Hooks["usePipecatClientMediaDevices()<br/>usePipecatClientTransportState()"]
        UVC --> Toggle["PipecatClientCamToggle<br/>(Render Prop)"]
    end
    
    subgraph "Headless Variant"
        UVCC[UserVideoComponent]
        UVCC --> Props["Props:<br/>isCamEnabled<br/>availableCams<br/>selectedCam<br/>updateCam<br/>onClick"]
    end
    
    Toggle --> UVCC
    Hooks --> Toggle
    
    subgraph "Shared UI Structure"
        UVCC --> Container["Container Div"]
        Container --> Video["PipecatClientVideo<br/>(Video Preview)"]
        Container --> ButtonGroup["ButtonGroup"]
        ButtonGroup --> ToggleBtn["Toggle Button"]
        ButtonGroup --> Dropdown["DeviceDropDownComponent"]
    end
    
    subgraph "External SDK"
        SDK["@pipecat-ai/client-react"]
        SDK --> Hooks
        SDK --> Toggle
    end
    
    style UVC fill:#f9f9f9
    style UVCC fill:#f9f9f9
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:1-335]()

### UserVideoControl (Connected)

The connected variant automatically integrates with the Pipecat Client SDK and must be used within a `PipecatClientProvider` context. It retrieves camera state, available devices, and provides toggle functionality through SDK hooks.

```mermaid
graph LR
    UVC[UserVideoControl] --> UPCMD["usePipecatClientMediaDevices()"]
    UVC --> UPCST["usePipecatClientTransportState()"]
    UVC --> PCCT["PipecatClientCamToggle"]
    
    UPCMD --> DeviceData["availableCams<br/>selectedCam<br/>updateCam"]
    UPCST --> LoadingState["transportState"]
    PCCT --> CamControl["isCamEnabled<br/>onClick"]
    
    DeviceData --> UVCC[UserVideoComponent]
    LoadingState --> UVCC
    CamControl --> UVCC
    
    PCCT -.->|"wraps"| UVCC
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:303-333]()

The component determines loading state based on transport state and passes it to the button:

| Transport State | Loading | Button State |
|----------------|---------|--------------|
| `disconnected` | `true` | `default` |
| `initializing` | `true` | `default` |
| `connected` | `false` | Camera-based |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:310-323]()

### UserVideoComponent (Headless)

The headless variant accepts all device data and callbacks as props, enabling usage without the Pipecat SDK. This variant is useful for custom state management or non-React contexts.

**Required props for full functionality:**
- `isCamEnabled` - Current camera state
- `onClick` - Toggle callback
- `availableCams` - Device list for dropdown
- `selectedCam` - Currently selected device
- `updateCam` - Device selection callback

**Sources:** [package/src/components/elements/UserVideoControl.tsx:125-285]()

## UI Structure and Layout

The component renders different layouts depending on the `noVideo` prop:

```mermaid
graph TB
    Root[Container Div]
    
    Root --> WithVideo{noVideo = false?}
    Root --> WithoutVideo{noVideo = true?}
    
    WithVideo --> VideoContainer["aspect-video container<br/>bg-primary rounded-md"]
    VideoContainer --> VideoEl["PipecatClientVideo<br/>(local participant)"]
    VideoContainer --> LoadingSpinner["LoaderCircle<br/>(if isLoading)"]
    VideoContainer --> ButtonWrapper["Absolute positioned<br/>bottom-2 left-2"]
    
    WithoutVideo --> DirectButton["Full-width ButtonGroup"]
    
    ButtonWrapper --> BtnGroup[ButtonGroup]
    DirectButton --> BtnGroup
    
    BtnGroup --> ToggleButton["Button<br/>(VideoIcon/VideoOffIcon)"]
    BtnGroup --> DeviceBtn["DeviceDropDownComponent<br/>(optional)"]
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:183-284]()

The video element positioning adapts based on mode:

| Mode | Container | Button Position | Video Element |
|------|-----------|----------------|---------------|
| With Video | `relative aspect-video` | `absolute bottom-2 left-2` | Visible when enabled |
| Without Video | Default flow | Default flow | Hidden (`noVideo={true}`) |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:184-222]()

## Props Interface

### UserVideoControlBaseProps

Base props shared by both variants:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `ButtonVariant` | `"secondary"` | Button visual style |
| `size` | `ButtonSize` | `"md"` | Button size |
| `state` | `ButtonState` | Computed | Button state override |
| `buttonProps` | `Partial<ButtonProps>` | `{}` | Additional button props |
| `classNames` | Object | `{}` | CSS class overrides |
| `dropdownButtonProps` | `Partial<ButtonProps>` | `{}` | Dropdown button props |
| `deviceDropDownProps` | `Partial<DeviceDropDownComponentProps>` | `{}` | Dropdown config |
| `noDevicePicker` | `boolean` | `false` | Hide device dropdown |
| `noVideo` | `boolean` | `false` | Hide video element |
| `videoProps` | `Partial<PipecatClientVideoProps>` | `{}` | Video element props |
| `noVideoText` | `string \| null` | `"Video disabled"` | Disabled state text |
| `noIcon` | `boolean` | `false` | Hide button icon |
| `activeText` | `string` | `undefined` | Text when active |
| `inactiveText` | `string` | `undefined` | Text when inactive |
| `children` | `React.ReactNode` | `undefined` | Custom button content |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:33-89]()

### UserVideoComponentProps

Additional props for the headless variant:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `onClick` | `() => void` | `undefined` | Toggle callback |
| `isCamEnabled` | `boolean` | `false` | Camera enabled state |
| `availableCams` | `MediaDeviceInfo[]` | `[]` | Available cameras |
| `selectedCam` | `OptionalMediaDeviceInfo` | `undefined` | Selected camera |
| `updateCam` | `(deviceId: string) => void` | `undefined` | Device change callback |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:95-106]()

### ClassNames Structure

The `classNames` prop accepts CSS class overrides for component parts:

```typescript
classNames?: {
  container?: string;              // Main wrapper div
  video?: string;                  // PipecatClientVideo element
  buttongroup?: string;            // ButtonGroup wrapper
  button?: string;                 // Toggle button
  dropdownMenuTrigger?: string;    // Dropdown trigger button
  dropdownMenuContent?: string;    // Dropdown content
  dropdownMenuCheckboxItem?: string; // Dropdown items
  videoOffContainer?: string;      // Video off state container
  videoOffText?: string;           // Video off text
  activeText?: string;             // Active state text
  inactiveText?: string;           // Inactive state text
  buttongroupWrapper?: string;     // Button group container
}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:43-68]()

## Button State Logic

The component determines button state through a computed value:

```mermaid
graph TD
    Start[getButtonContent] --> CheckLoading{buttonProps.isLoading?}
    
    CheckLoading -->|Yes| LoadingContent["Return loading content<br/>(empty or noVideoText)"]
    
    CheckLoading -->|No| CheckState{buttonState?}
    
    CheckState --> Icon["Show VideoIcon or VideoOffIcon<br/>(unless noIcon=true)"]
    
    Icon --> CheckInactive{buttonState === 'inactive'<br/>AND inactiveText?}
    CheckInactive -->|Yes| ShowInactive["Show inactiveText"]
    CheckInactive -->|No| CheckActive{buttonState !== 'inactive'<br/>AND activeText?}
    
    CheckActive -->|Yes| ShowActive["Show activeText"]
    CheckActive -->|No| ShowChildren["Show children"]
    
    ShowInactive --> ShowChildren
    ShowActive --> ShowChildren
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:150-181]()

Button state computation:

```typescript
const buttonState = state || (isCamEnabled ? "active" : "inactive");
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:147]()

## Video Element Configuration

The `PipecatClientVideo` component renders the local camera feed:

| Prop | Value | Purpose |
|------|-------|---------|
| `participant` | `"local"` | Show local participant video |
| `className` | Computed | Responsive sizing and visibility |
| Hidden condition | `!isCamEnabled` | Hide when camera off |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:195-205]()

Video element CSS classes:
- `rounded-md` - Rounded corners
- `w-full h-full` - Fill container
- `object-cover` - Maintain aspect ratio
- `aspect-video` - 16:9 aspect ratio
- `hidden` - Applied when `!isCamEnabled`

**Sources:** [package/src/components/elements/UserVideoControl.tsx:196-202]()

## Device Selection Integration

Device selection uses the `DeviceDropDownComponent` when `noDevicePicker={false}`:

```mermaid
graph LR
    UVC[UserVideoControl] --> DeviceData["availableCams<br/>selectedCam<br/>updateCam"]
    
    DeviceData --> DDDC[DeviceDropDownComponent]
    
    DDDC --> Trigger["Button with ChevronDownIcon"]
    DDDC --> Content["Dropdown Menu"]
    
    Content --> Items["DropdownMenuCheckboxItem<br/>for each camera"]
    
    Items --> UpdateCam["updateCam(deviceId)<br/>on selection"]
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:250-280]()

The dropdown button is styled differently based on video visibility:

| Context | Button Classes | Behavior |
|---------|---------------|----------|
| With Video | `hover:opacity-100! hover:bg-primary hover:text-primary-foreground` | Overlay styling |
| Without Video | `flex-none z-0 rounded-s-none border-l-0` | Attached to toggle |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:263-268]()

## Usage in ConsoleTemplate

The ConsoleTemplate conditionally renders UserVideoControl based on configuration:

```mermaid
graph TB
    CT[ConsoleTemplate] --> Config{noUserVideo?}
    
    Config -->|false| InfoPanel[InfoPanel]
    Config -->|false| MediaPopover[Popover in collapsed state]
    
    InfoPanel --> Render1["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    MediaPopover --> Render2["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    
    Render1 --> CamCheck{isCamEnabled?}
    Render2 --> CamCheck
    
    CamCheck -->|true| ShowVideo["Show video preview"]
    CamCheck -->|false| HideVideo["Hide video element"]
```

**Sources:** [package/src/templates/Console/index.tsx:467-469](), [package/src/templates/Console/index.tsx:547-549]()

The template uses `usePipecatClientCamControl` to determine video visibility:

```typescript
const { isCamEnabled } = usePipecatClientCamControl();

<UserVideoControl noVideo={!isCamEnabled} />
```

**Sources:** [package/src/templates/Console/index.tsx:282](), [package/src/templates/Console/index.tsx:468]()

## Usage in InfoPanel

InfoPanel integrates UserVideoControl with conditional rendering:

```mermaid
graph TB
    IP[InfoPanel] --> DevicesCheck{!noDevices?}
    
    DevicesCheck -->|true| PanelSection["PanelHeader + PanelContent"]
    
    PanelSection --> AudioCheck{!noUserAudio?}
    PanelSection --> VideoCheck{!noUserVideo?}
    PanelSection --> ScreenCheck{!noScreenControl?}
    
    VideoCheck -->|true| UVC["UserVideoControl<br/>noVideo={!isCamEnabled}"]
    
    UVC --> CamState["usePipecatClientCamControl()"]
```

**Sources:** [package/src/components/panels/InfoPanel.tsx:52-62]()

The panel retrieves camera state to control video visibility:

```typescript
const { isCamEnabled } = usePipecatClientCamControl();

{!noUserVideo && <UserVideoControl noVideo={!isCamEnabled} />}
```

**Sources:** [package/src/components/panels/InfoPanel.tsx:36](), [package/src/components/panels/InfoPanel.tsx:59]()

## Visual State Matrix

The component displays different visual states based on camera and loading status:

| Camera State | Loading | Icon | Button State | Video Element |
|-------------|---------|------|--------------|---------------|
| Disabled | No | `VideoOffIcon` | `inactive` | Hidden |
| Disabled | Yes | `LoaderCircle` | `default` | Hidden, shows spinner |
| Enabled | No | `VideoIcon` | `active` | Visible |
| Enabled | Yes | `LoaderCircle` | `default` | Hidden, shows spinner |

**Sources:** [package/src/components/elements/UserVideoControl.tsx:147-181](), [package/src/components/elements/UserVideoControl.tsx:207-211]()

## Integration Flow

The complete integration flow from SDK to UI:

```mermaid
sequenceDiagram
    participant App as Application
    participant UVC as UserVideoControl
    participant Hooks as SDK Hooks
    participant Toggle as PipecatClientCamToggle
    participant UVCC as UserVideoComponent
    participant SDK as PipecatClient
    
    App->>UVC: Mount component
    UVC->>Hooks: usePipecatClientMediaDevices()
    Hooks->>SDK: Get camera devices
    SDK-->>Hooks: availableCams, selectedCam, updateCam
    
    UVC->>Hooks: usePipecatClientTransportState()
    Hooks-->>UVC: transportState
    
    UVC->>Toggle: Render PipecatClientCamToggle
    Toggle->>SDK: Get camera state
    SDK-->>Toggle: isCamEnabled, onClick
    
    Toggle->>UVCC: Render with all props
    UVCC-->>App: Display UI
    
    App->>UVCC: User clicks toggle
    UVCC->>Toggle: onClick()
    Toggle->>SDK: Toggle camera
    SDK-->>Hooks: State update
    Hooks-->>UVCC: Re-render with new state
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:303-333]()

## Styling Customization

Component styling can be customized at multiple levels:

### Button Styling

Button appearance controlled through props:

```typescript
<UserVideoControl
  variant="primary"      // Button variant
  size="lg"             // Button size
  state="active"        // Override state
  buttonProps={{
    className: "custom-class",
    disabled: false
  }}
/>
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:229-247]()

### Container Styling

Container adapts styling based on video visibility:

```typescript
className={cn(
  "relative",
  {
    "aspect-video bg-primary rounded-md": !noVideo,
  },
  classNames.container,
)}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:184-191]()

### Button Group Positioning

Button group positioning changes based on video mode:

```typescript
className={cn(
  {
    "absolute bottom-2 left-2": !noVideo,
  },
  classNames.buttongroupWrapper,
)}
```

**Sources:** [package/src/components/elements/UserVideoControl.tsx:216-221]()

**Sources:** [package/src/components/elements/UserVideoControl.tsx:1-335](), [package/src/templates/Console/index.tsx:1-581](), [package/src/components/panels/InfoPanel.tsx:1-79](), [docs/content/docs/components/UserVideoControl.mdx:1-527]()

---

# Page: UserScreenControl

# UserScreenControl

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



The `UserScreenControl` component provides screen sharing functionality for voice AI applications. It manages screen capture state, displays optional screen share previews, and integrates with the Pipecat Client SDK to control screen sharing in real-time conversations. The component is available in both a connected variant (automatic SDK integration) and a headless variant (manual state management).

For audio device control, see [UserAudioControl](#4.3.1). For camera control, see [UserVideoControl](#4.3.2).

**Sources:** [package/src/components/elements/UserScreenControl.tsx:1-256]()

---

## Component Architecture

The `UserScreenControl` system consists of two primary components that follow the connected/headless pattern used throughout the Voice UI Kit:

```mermaid
graph TB
    subgraph "Connected Component"
        USC["UserScreenControl"]
        Hook1["usePipecatConnectionState"]
        Hook2["PipecatClientScreenShareToggle"]
    end
    
    subgraph "Headless Component"
        USCC["UserScreenComponent"]
    end
    
    subgraph "UI Elements"
        Button["Button<br/>(Toggle)"]
        Video["PipecatClientVideo<br/>(Screen Preview)"]
        Loader["LoaderCircle<br/>(Loading State)"]
    end
    
    subgraph "External SDK"
        SDK["@pipecat-ai/client-react"]
    end
    
    USC --> Hook1
    USC --> Hook2
    Hook2 --> SDK
    Hook1 --> SDK
    
    USC --> USCC
    
    USCC --> Button
    USCC --> Video
    USCC --> Loader
    
    Hook2 -.->|"isScreenShareEnabled<br/>onClick"| USCC
    Hook1 -.->|"isConnected"| USCC
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:215-254]()

### Component Variants

| Variant | Use Case | Provider Required | State Management |
|---------|----------|-------------------|------------------|
| `UserScreenControl` | Standard integration with Pipecat SDK | Yes (`PipecatClientProvider`) | Automatic via hooks |
| `UserScreenComponent` | Custom integrations, non-React frameworks | No | Manual via props |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:83-213, 215-254]()

---

## Props and Configuration

### UserScreenControlBaseProps

Base props interface shared by both component variants:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `variant` | `ButtonVariant` | `"secondary"` | Visual style variant for the button |
| `size` | `ButtonSize` | `"md"` | Size of the control button |
| `state` | `ButtonState` | Auto-calculated | Button state (default, active, inactive) |
| `buttonProps` | `Partial<ButtonProps>` | `{}` | Additional props for the main button |
| `classNames` | `Object` | `{}` | Custom CSS classes for component parts |
| `noScreen` | `boolean` | `false` | Hide the screen preview element |
| `screenProps` | `Partial<PipecatClientVideoProps>` | `{}` | Props for the screen video element |
| `noScreenText` | `string \| null` | `"Screen sharing disabled"` | Text when screen sharing is disabled |
| `noIcon` | `boolean` | `false` | Hide the monitor icon in button |
| `activeText` | `string` | `undefined` | Text displayed when screen sharing is active |
| `inactiveText` | `string` | `undefined` | Text displayed when screen sharing is inactive |
| `children` | `React.ReactNode` | `undefined` | Custom content inside the button |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:18-64]()

### UserScreenComponentProps

Extended props for the headless component variant:

| Additional Prop | Type | Description |
|----------------|------|-------------|
| `onClick` | `() => void` | Callback when toggle button is clicked |
| `isScreenEnabled` | `boolean` | Whether screen sharing is currently enabled |
| `availableScreens` | `MediaDeviceInfo[]` | Available screen sources (currently unused) |
| `selectedScreen` | `OptionalMediaDeviceInfo` | Currently selected screen (currently unused) |
| `updateScreen` | `(deviceId: string) => void` | Callback for screen selection (currently unused) |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:66-81]()

### ClassNames Object Structure

The `classNames` prop allows granular styling control:

```typescript
classNames?: {
  container?: string;       // Main container wrapper
  screen?: string;          // Screen preview video element
  buttongroup?: string;     // Button group wrapper
  button?: string;          // Main toggle button
  screenOffContainer?: string;  // Container when screen is off
  screenOffText?: string;   // Text when screen is off
  activeText?: string;      // Text styling when active
  inactiveText?: string;    // Text styling when inactive
}
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:31-49]()

---

## Component State Flow

```mermaid
stateDiagram-v2
    [*] --> Disconnected
    
    Disconnected --> Connected: Connect to Pipecat
    Connected --> ScreenSharing: Click toggle
    ScreenSharing --> Connected: Click toggle / Stop sharing
    Connected --> Disconnected: Disconnect
    
    state Disconnected {
        [*] --> ButtonDisabled
        ButtonDisabled: Button disabled\nIcon: MonitorOffIcon\nScreen preview hidden
    }
    
    state Connected {
        [*] --> Inactive
        Inactive: Button enabled\nIcon: MonitorOffIcon\nScreen preview hidden\nState: inactive
    }
    
    state ScreenSharing {
        [*] --> Active
        Active: Button enabled\nIcon: MonitorIcon\nScreen preview visible\nState: active
    }
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:231-254]()

---

## Integration with Pipecat SDK

The connected `UserScreenControl` component integrates with two key SDK hooks:

### Hook Integration Pattern

```mermaid
graph LR
    USC["UserScreenControl"] --> Hook1["usePipecatConnectionState"]
    USC --> Hook2["PipecatClientScreenShareToggle"]
    
    Hook1 --> State1["isConnected"]
    
    Hook2 --> State2["isScreenShareEnabled"]
    Hook2 --> CB["onClick callback"]
    
    State1 -.->|"controls button<br/>disabled state"| Button["Button Component"]
    State2 -.->|"controls visual<br/>state"| Button
    CB -.->|"toggles screen<br/>sharing"| Button
    
    Hook2 --> Client["PipecatClient"]
    Client --> WebRTC["WebRTC Transport"]
    WebRTC --> Backend["Pipecat Backend"]
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:231-254]()

### SDK Hook Details

| Hook | Source | Purpose | Returns |
|------|--------|---------|---------|
| `usePipecatConnectionState` | `@/hooks` | Check connection status | `{ isConnected: boolean }` |
| `PipecatClientScreenShareToggle` | `@pipecat-ai/client-react` | Manage screen sharing state | Render props: `{ isScreenShareEnabled, onClick }` |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:9, 13-14, 231-254]()

### Screen Video Display

The component uses `PipecatClientVideo` to display the screen share preview:

```typescript
<PipecatClientVideo
  className="rounded-md w-full h-full object-cover aspect-video"
  participant="local"
  trackType="screenVideo"
  {...screenProps}
/>
```

Key configuration:
- `participant="local"` - Displays the local user's screen
- `trackType="screenVideo"` - Specifies screen sharing track (vs. camera)
- Conditional rendering based on `isScreenEnabled`

**Sources:** [package/src/components/elements/UserScreenControl.tsx:164-175]()

---

## Usage in Templates

### ConsoleTemplate Integration

The component is used in the `ConsoleTemplate` with conditional rendering:

```mermaid
graph TB
    CT["ConsoleTemplate"] --> Props["noScreenControl prop"]
    Props --> Condition{noScreenControl?}
    
    Condition -->|false| InfoPanel["InfoPanel Component"]
    Condition -->|true| Skip["Component not rendered"]
    
    InfoPanel --> Collapsed{Panel Collapsed?}
    
    Collapsed -->|yes| Popover["Popover Menu"]
    Collapsed -->|no| Panel["Panel Content"]
    
    Popover --> USC1["UserScreenControl"]
    Panel --> USC2["UserScreenControl"]
```

**Template Props:**
- `noScreenControl?: boolean` - Disables screen control entirely (line 69-70)

**Usage Locations:**
1. Collapsed info panel popover - [package/src/templates/Console/index.tsx:470]()
2. Expanded info panel section - [package/src/templates/Console/index.tsx:496, 549-550, 560]()

**Sources:** [package/src/templates/Console/index.tsx:57, 69-70, 234, 291, 470, 496, 549-550, 560]()

### InfoPanel Integration

The `InfoPanel` component aggregates screen control with other device controls:

```typescript
{!noScreenControl && <UserScreenControl />}
```

Rendered in the "Devices" section alongside:
- `UserAudioControl` (if not disabled)
- `UserVideoControl` (if not disabled)

**Sources:** [package/src/components/panels/InfoPanel.tsx:4, 19, 29, 33, 60]()

---

## Visual States and Behavior

### Button Content Logic

The component determines button content based on multiple factors:

```mermaid
graph TD
    Start["Render Button Content"] --> Loading{isLoading?}
    
    Loading -->|yes| ShowLoader["Show LoaderCircle"]
    Loading -->|no| CheckEnabled{isScreenEnabled?}
    
    CheckEnabled -->|yes| ShowActive["Icon: MonitorIcon<br/>State: active<br/>Text: activeText (if set)"]
    CheckEnabled -->|no| ShowInactive["Icon: MonitorOffIcon<br/>State: inactive<br/>Text: inactiveText (if set)"]
    
    ShowActive --> AddChildren["+ children prop"]
    ShowInactive --> AddChildren
    ShowLoader --> End
    AddChildren --> End
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:118-150]()

### Container Layout

The component uses conditional layout based on the `noScreen` prop:

| Condition | Layout | Button Position |
|-----------|--------|-----------------|
| `noScreen=false` | Aspect ratio container with preview | Absolute positioned (bottom-left) |
| `noScreen=true` | Inline container | Relative positioned (full width) |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:153-211]()

### Button States

| State | Visual | Condition |
|-------|--------|-----------|
| `disabled` | Grayed out | `!isConnected` (SDK not connected) |
| `inactive` | MonitorOffIcon | Screen sharing disabled |
| `active` | MonitorIcon, active styling | Screen sharing enabled |
| `loading` | LoaderCircle animation | Transport initializing |

**Sources:** [package/src/components/elements/UserScreenControl.tsx:116-117, 191-207, 245-248]()

---

## Comparison with UserVideoControl

Both components share similar architecture but differ in key aspects:

| Feature | UserScreenControl | UserVideoControl |
|---------|------------------|------------------|
| Device picker | ❌ No (browser handles selection) | ✅ Yes (dropdown for camera selection) |
| Preview display | `PipecatClientVideo` with `trackType="screenVideo"` | `PipecatClientVideo` with default track |
| SDK hook | `PipecatClientScreenShareToggle` | `PipecatClientCamToggle` |
| Device list | Not applicable | `usePipecatClientMediaDevices` |
| Button group | Single button | Button + dropdown (when device picker enabled) |

**Sources:** 
- [package/src/components/elements/UserScreenControl.tsx:1-256]()
- [package/src/components/elements/UserVideoControl.tsx:1-335]()

---

## Headless Component Example

The `UserScreenComponent` enables custom state management:

```typescript
// External state management example
const [isSharing, setIsSharing] = useState(false);

<UserScreenComponent
  isScreenEnabled={isSharing}
  onClick={() => setIsSharing(!isSharing)}
  variant="outline"
  size="lg"
  activeText="Screen sharing active"
  inactiveText="Start sharing"
  noScreen={false}
/>
```

This pattern allows:
- Integration with non-React state systems
- Custom business logic before toggling
- Fine-grained control over component behavior
- Use outside of `PipecatClientProvider` context

**Sources:** [package/src/components/elements/UserScreenControl.tsx:83-213]()

---

## Component Dependencies

```mermaid
graph TB
    USC["UserScreenControl.tsx"] --> Button["@/components/ui/button"]
    USC --> Variants["@/components/ui/buttonVariants"]
    USC --> Hook1["@/hooks<br/>usePipecatConnectionState"]
    USC --> Utils["@/lib/utils<br/>cn()"]
    USC --> SDK1["@pipecat-ai/client-react<br/>PipecatClientScreenShareToggle"]
    USC --> SDK2["@pipecat-ai/client-react<br/>PipecatClientVideo"]
    USC --> SDK3["@pipecat-ai/client-react<br/>OptionalMediaDeviceInfo"]
    USC --> Icons["lucide-react<br/>MonitorIcon, MonitorOffIcon,<br/>LoaderCircle"]
```

**Sources:** [package/src/components/elements/UserScreenControl.tsx:1-16]()

---

# Page: Device Selection Components

# Device Selection Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/DeviceDropDown.mdx](docs/content/docs/components/DeviceDropDown.mdx)
- [docs/content/docs/components/DeviceSelect.mdx](docs/content/docs/components/DeviceSelect.mdx)
- [docs/content/docs/components/UserAudioOutputControl.mdx](docs/content/docs/components/UserAudioOutputControl.mdx)
- [docs/content/docs/components/UserVideoControl.mdx](docs/content/docs/components/UserVideoControl.mdx)
- [package/src/components/elements/DeviceDropDown.tsx](package/src/components/elements/DeviceDropDown.tsx)
- [package/src/components/elements/DeviceSelect.stories.tsx](package/src/components/elements/DeviceSelect.stories.tsx)
- [package/src/components/elements/DeviceSelect.tsx](package/src/components/elements/DeviceSelect.tsx)
- [package/src/components/elements/UserAudioOutputControl.tsx](package/src/components/elements/UserAudioOutputControl.tsx)
- [package/src/components/elements/UserVideoControl.stories.tsx](package/src/components/elements/UserVideoControl.stories.tsx)

</details>



This page documents the primitive device selection UI components used to build device selection interfaces for media devices (microphones, speakers, cameras). These components provide the base UI patterns that are integrated into higher-level media control components.

For complete media control components that include device selection, see [UserAudioControl](#4.3.1), [UserVideoControl](#4.3.2), and [UserScreenControl](#4.3.3). This page focuses specifically on the standalone device selection components that can be used independently or composed into custom interfaces.

---

## Component Overview

The Voice UI Kit provides three device selection components, each following the connected/headless pattern:

| Component | Purpose | UI Pattern | Primary Use Case |
|-----------|---------|------------|------------------|
| `DeviceDropDown` | Microphone device selection | Dropdown menu with checkbox items | Compact device picker integrated into buttons |
| `DeviceSelect` | Microphone device selection | Select input with dropdown | Form-style device selection |
| `UserAudioOutputControl` | Speaker device selection | Select input with label | Audio output device configuration |

Each component exists in two variants:
- **Connected variant**: Automatically integrates with Pipecat Client SDK via hooks
- **Headless variant** (suffixed with `Component`): Accepts all state and callbacks as props for framework-agnostic usage

**Sources:** [docs/content/docs/components/DeviceDropDown.mdx:1-271](), [docs/content/docs/components/DeviceSelect.mdx:1-259](), [docs/content/docs/components/UserAudioOutputControl.mdx:1-248]()

---

## Architecture

### Component Hierarchy

```mermaid
graph TB
    subgraph "Parent Components"
        UAC["UserAudioControl"]
        UVC["UserVideoControl"]
    end
    
    subgraph "Device Selection Components"
        subgraph "DeviceDropDown Pattern"
            DDD["DeviceDropDown<br/>(Connected)"]
            DDDC["DeviceDropDownComponent<br/>(Headless)"]
        end
        
        subgraph "DeviceSelect Pattern"
            DS["DeviceSelect<br/>(Connected)"]
            DSC["DeviceSelectComponent<br/>(Headless)"]
        end
        
        subgraph "Audio Output Pattern"
            UAOC["UserAudioOutputControl<br/>(Connected)"]
            UAOCC["UserAudioOutputControlComponent<br/>(Headless)"]
        end
    end
    
    subgraph "Pipecat SDK Integration"
        Hook["usePipecatClientMediaDevices"]
        PCP["PipecatClientProvider"]
    end
    
    subgraph "Shadcn UI Primitives"
        DropdownMenu["DropdownMenu"]
        Select["Select"]
    end
    
    UAC -->|uses| DDD
    UVC -->|uses| DDD
    
    DDD -->|wraps| DDDC
    DS -->|wraps| DSC
    UAOC -->|wraps| UAOCC
    
    DDD -->|uses| Hook
    DS -->|uses| Hook
    UAOC -->|uses| Hook
    
    Hook -->|requires| PCP
    
    DDDC -->|uses| DropdownMenu
    DSC -->|uses| Select
    UAOCC -->|uses| Select
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:1-149](), [package/src/components/elements/DeviceSelect.tsx:1-97](), [package/src/components/elements/UserAudioOutputControl.tsx:1-162]()

---

### Data Flow for Connected Variants

```mermaid
sequenceDiagram
    participant App as Application
    participant PCP as PipecatClientProvider
    participant Comp as DeviceDropDown/DeviceSelect
    participant Hook as usePipecatClientMediaDevices
    participant Client as PipecatClient
    participant Browser as Browser MediaDevices API
    
    App->>PCP: Wrap with provider
    App->>Comp: Render component
    Comp->>Hook: Request device data
    Hook->>Client: Get media devices
    Client->>Browser: enumerateDevices()
    Browser-->>Client: Device list
    Client-->>Hook: availableMics, selectedMic
    Hook-->>Comp: Pass device data
    Comp->>Comp: Render UI with devices
    
    Note over App,Comp: User selects device
    Comp->>Hook: updateMic(deviceId)
    Hook->>Client: Update configuration
    Client->>Browser: Update device constraints
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:113-146](), [package/src/components/elements/DeviceSelect.tsx:82-94]()

---

## DeviceDropDown

The `DeviceDropDown` component provides a dropdown menu interface for device selection, typically used as a secondary control attached to a button. It uses Shadcn's `DropdownMenu` component with checkbox items to show the selected device.

### Component Structure

```mermaid
graph LR
    subgraph "DeviceDropDown"
        Trigger["DropdownMenuTrigger<br/>(children prop)"]
        Content["DropdownMenuContent"]
        Label["DropdownMenuLabel<br/>(menuLabel prop)"]
        Separator["DropdownMenuSeparator"]
        Items["DropdownMenuCheckboxItem[]<br/>(one per device)"]
    end
    
    Trigger --> Content
    Content --> Label
    Label --> Separator
    Separator --> Items
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:75-111]()

### Connected Variant

The `DeviceDropDown` component automatically retrieves device data from the Pipecat Client SDK. It must be used within a `PipecatClientProvider` context.

**Implementation:** [package/src/components/elements/DeviceDropDown.tsx:134-146]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Trigger element that opens the dropdown |
| `menuLabel` | `string` | `"Device select"` | Label text at top of menu |
| `noMenuLabel` | `boolean` | `false` | Hide the menu label |
| `noMenuSeparator` | `boolean` | `false` | Hide separator below label |
| `classNames` | `object` | `undefined` | Custom classes for dropdown parts |

The connected variant uses `usePipecatClientMediaDevices` hook to automatically populate:
- `availableMics`: List of available microphone devices
- `selectedMic`: Currently selected microphone
- `updateMic`: Function to change selected microphone

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:50-53](), [package/src/components/elements/DeviceDropDown.tsx:134-146](), [docs/content/docs/components/DeviceDropDown.mdx:32-80]()

### Headless Variant

The `DeviceDropDownComponent` accepts all device data and callbacks as props, making it suitable for use with any state management solution.

**Implementation:** [package/src/components/elements/DeviceDropDown.tsx:75-111]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Trigger element |
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of available devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected device |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when device selected |
| `menuLabel` | `string` | `"Device select"` | Menu label text |
| `noMenuLabel` | `boolean` | `false` | Hide menu label |
| `noMenuSeparator` | `boolean` | `false` | Hide separator |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:20-44](), [docs/content/docs/components/DeviceDropDown.mdx:82-165]()

### Usage in Parent Components

`DeviceDropDown` is used by `UserAudioControl` and `UserVideoControl` to provide device selection functionality. The parent components pass device-specific props through `deviceDropDownProps`:

**Example from UserVideoControl:** [docs/content/docs/components/UserVideoControl.mdx:85-89]()

```tsx
<UserVideoControl
  deviceDropDownProps={{
    menuLabel: "Select Camera",
    placeholder: "Choose a camera...",
  }}
/>
```

**Sources:** [docs/content/docs/components/UserVideoControl.mdx:434-449]()

---

## DeviceSelect

The `DeviceSelect` component provides a select input interface for device selection, suitable for form-style layouts or settings panels. It uses Shadcn's `Select` component.

### Component Structure

```mermaid
graph LR
    subgraph "DeviceSelect"
        Select1["Select<br/>(value, onValueChange)"]
        Trigger1["SelectTrigger"]
        Guide["SelectGuide<br/>(optional icon/label)"]
        Value["SelectValue<br/>(placeholder)"]
        Content1["SelectContent"]
        Items1["SelectItem[]<br/>(one per device)"]
    end
    
    Select1 --> Trigger1
    Trigger1 --> Guide
    Trigger1 --> Value
    Select1 --> Content1
    Content1 --> Items1
```

**Sources:** [package/src/components/elements/DeviceSelect.tsx:37-79]()

### Connected Variant

The `DeviceSelect` component automatically retrieves microphone devices from the Pipecat Client SDK.

**Implementation:** [package/src/components/elements/DeviceSelect.tsx:82-94]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `placeholder` | `string` | `"Device select"` | Placeholder text when no device selected |
| `guide` | `React.ReactNode` | `undefined` | Optional guide content (icon/label) in trigger |
| `classNames` | `object` | `undefined` | Custom classes for select parts |
| `selectProps` | `SelectProps` | `undefined` | Props passed to Select component |
| `contentProps` | `SelectContentProps` | `undefined` | Props passed to SelectContent |

**Sources:** [package/src/components/elements/DeviceSelect.tsx:18-29](), [docs/content/docs/components/DeviceSelect.mdx:42-82]()

### Headless Variant

The `DeviceSelectComponent` accepts device data and callbacks as props.

**Implementation:** [package/src/components/elements/DeviceSelect.tsx:37-79]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of available devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected device |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when device selected |
| `placeholder` | `string` | `"Device select"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Guide content |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/DeviceSelect.tsx:31-35](), [docs/content/docs/components/DeviceSelect.mdx:84-170]()

### Device Label Formatting

Both `DeviceDropDown` and `DeviceSelect` format device labels consistently:

**DeviceDropDown:** [package/src/components/elements/DeviceDropDown.tsx:105]()
```tsx
{device.label || `Device ${device.deviceId.slice(0, 5)}`}
```

**DeviceSelect:** [package/src/components/elements/DeviceSelect.tsx:74]()
```tsx
{device.label || `Device ${device.deviceId.slice(0, 5)}`}
```

If a device lacks a label (common when permissions haven't been granted), the component displays `"Device"` followed by the first 5 characters of the device ID.

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:105](), [package/src/components/elements/DeviceSelect.tsx:74]()

---

## UserAudioOutputControl

The `UserAudioOutputControl` component provides speaker/audio output device selection. Unlike the microphone-focused components, this component is specifically designed for audio output devices and includes a label for form-style presentation.

### Component Structure

```mermaid
graph TB
    subgraph "UserAudioOutputControl"
        Container["Container div<br/>(flex items-center)"]
        Label1["label<br/>(htmlFor id)"]
        Select2["Select<br/>(value, onValueChange)"]
        Trigger2["SelectTrigger<br/>(variant: ghost)"]
        Guide2["SelectGuide<br/>(optional)"]
        Value2["SelectValue<br/>(placeholder)"]
        Content2["SelectContent<br/>(align: end)"]
        Items2["SelectItem[]<br/>(speakers)"]
    end
    
    Container --> Label1
    Container --> Select2
    Select2 --> Trigger2
    Trigger2 --> Guide2
    Trigger2 --> Value2
    Select2 --> Content2
    Content2 --> Items2
```

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:74-129]()

### Connected Variant

The `UserAudioOutputControl` component retrieves speaker devices from the Pipecat Client SDK.

**Implementation:** [package/src/components/elements/UserAudioOutputControl.tsx:145-159]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `label` | `string` | `"Audio Output"` | Label text displayed next to select |
| `placeholder` | `string` | `"Select a speaker"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Optional guide content |
| `classNames` | `object` | `undefined` | Custom classes |
| `selectProps` | `SelectProps` | `undefined` | Props for Select component |
| `contentProps` | `SelectContentProps` | `undefined` | Props for SelectContent |

The connected variant uses `usePipecatClientMediaDevices` to access:
- `availableSpeakers`: List of audio output devices
- `selectedSpeaker`: Currently selected speaker
- `updateSpeaker`: Function to change speaker

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:23-44](), [package/src/components/elements/UserAudioOutputControl.tsx:145-159](), [docs/content/docs/components/UserAudioOutputControl.mdx:42-88]()

### Headless Variant

The `UserAudioOutputControlComponent` accepts device data as props.

**Implementation:** [package/src/components/elements/UserAudioOutputControl.tsx:74-130]()

**Props:**

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `availableDevices` | `MediaDeviceInfo[]` | `undefined` | Array of speaker devices |
| `selectedDevice` | `OptionalMediaDeviceInfo` | `undefined` | Currently selected speaker |
| `updateDevice` | `(deviceId: string) => void` | `undefined` | Callback when speaker selected |
| `label` | `string` | `"Audio Output"` | Label text |
| `placeholder` | `string` | `"Select a speaker"` | Placeholder text |
| `guide` | `React.ReactNode` | `undefined` | Guide content |
| `classNames` | `object` | `undefined` | Custom classes |

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:50-58](), [docs/content/docs/components/UserAudioOutputControl.mdx:90-181]()

### Speaker Label Formatting

Similar to microphone components, speaker labels are formatted as:

[package/src/components/elements/UserAudioOutputControl.tsx:123]()
```tsx
{device.label || `Speaker ${device.deviceId.slice(0, 5)}`}
```

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:123]()

---

## Styling and Customization

All device selection components support customization through the `classNames` prop, which accepts an object with keys for different component parts.

### DeviceDropDown Styling

```tsx
<DeviceDropDown
  classNames={{
    dropdownMenuContent: "w-64 border-2",
    dropdownMenuCheckboxItem: "text-xs uppercase",
    dropdownMenuLabel: "font-bold tracking-widest",
  }}
/>
```

**Available class targets:**
- `dropdownMenuContent`: The dropdown container
- `dropdownMenuCheckboxItem`: Individual device items
- `dropdownMenuLabel`: The menu label text

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:36-42](), [docs/content/docs/components/DeviceDropDown.mdx:220-239]()

### DeviceSelect Styling

```tsx
<DeviceSelect
  classNames={{
    selectTrigger: "border-2 border-primary",
    selectContent: "shadow-xlong",
    selectItem: "font-mono text-xs",
  }}
/>
```

**Available class targets:**
- `selectTrigger`: The select trigger button
- `selectContent`: The dropdown content container
- `selectItem`: Individual device items

**Sources:** [package/src/components/elements/DeviceSelect.tsx:22-26](), [docs/content/docs/components/DeviceSelect.mdx:216-231]()

### UserAudioOutputControl Styling

```tsx
<UserAudioOutputControl
  classNames={{
    selectTrigger: "border-2",
    selectContent: "shadow-xlong",
    selectItem: "focus:bg-black focus:text-white",
  }}
/>
```

**Available class targets:**
- `selectTrigger`: The select trigger button
- `selectContent`: The dropdown content container
- `selectItem`: Individual speaker items

**Sources:** [package/src/components/elements/UserAudioOutputControl.tsx:32-39](), [docs/content/docs/components/UserAudioOutputControl.mdx:228-247]()

---

## Integration Pattern

### Using with PipecatClientProvider

Connected variants require wrapping in `PipecatClientProvider`:

```tsx
import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider } from "@pipecat-ai/client-react";
import { DeviceSelect } from "@pipecat-ai/voice-ui-kit";

const client = new PipecatClient({ transport });
await client.initDevices();

<PipecatClientProvider client={client}>
  <DeviceSelect placeholder="Choose microphone" />
</PipecatClientProvider>
```

**Sources:** [package/src/components/elements/DeviceSelect.stories.tsx:71-102]()

### Using Headless Variants

Headless variants work with any state management:

```tsx
import { DeviceSelectComponent } from "@pipecat-ai/voice-ui-kit";

const [devices, setDevices] = useState([]);
const [selected, setSelected] = useState(null);

<DeviceSelectComponent
  availableDevices={devices}
  selectedDevice={selected}
  updateDevice={(id) => {
    const device = devices.find(d => d.deviceId === id);
    setSelected(device);
  }}
/>
```

**Sources:** [docs/content/docs/components/DeviceSelect.mdx:88-110]()

---

## Type Definitions

### MediaDeviceInfo

All components work with the browser's native `MediaDeviceInfo` interface:

```typescript
interface MediaDeviceInfo {
  deviceId: string;
  groupId: string;
  kind: "audioinput" | "audiooutput" | "videoinput";
  label: string;
  toJSON(): MediaDeviceInfo;
}
```

**Sources:** [package/src/components/elements/DeviceSelect.stories.tsx:10-38]()

### OptionalMediaDeviceInfo

Used for selected device state, allowing `null` or `undefined` when no device is selected:

```typescript
type OptionalMediaDeviceInfo = MediaDeviceInfo | null | undefined;
```

**Sources:** [package/src/components/elements/DeviceDropDown.tsx:12-14]()

---

## Accessibility

All device selection components include proper accessibility features:

- **ARIA labels**: Select and dropdown components use proper ARIA attributes
- **Keyboard navigation**: Full keyboard support for dropdown and select interactions
- **Focus management**: Proper focus trapping within dropdowns
- **Screen reader support**: Device labels are announced correctly

The components derive from Shadcn UI primitives, which provide comprehensive accessibility features:
- DeviceDropDown uses [DropdownMenu](https://ui.shadcn.com/docs/components/dropdown-menu) (based on Radix UI)
- DeviceSelect uses [Select](https://ui.shadcn.com/docs/components/select) (based on Radix UI)

**Sources:** [docs/content/docs/components/DeviceDropDown.mdx:9](), [package/src/components/elements/DeviceDropDown.tsx:2-8](), [package/src/components/elements/DeviceSelect.tsx:1-11]()

---

# Page: Conversation Components

# Conversation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This page documents the components responsible for displaying and managing conversation state in the Voice UI Kit. These components handle the presentation of real-time voice conversations, including message display, text input, and transcript overlays. They integrate with the Pipecat Client SDK to subscribe to RTVI events and maintain a synchronized conversation history.

For information about the hooks used to access conversation state, see [5.2](#5.2). For state management details, see [3.2](#3.2). For panel components that wrap conversation UI, see [4.5](#4.5).

---

## Architecture Overview

The conversation system consists of three distinct layers: presentation components that render the UI, a state management layer using Zustand, and an integration layer that synchronizes RTVI events with the store.

```mermaid
graph TB
    subgraph "Presentation Layer"
        Conversation["Conversation<br/>(elements/Conversation.tsx)"]
        TextInput["TextInput<br/>(elements/TextInput.tsx)"]
        MessageContainer["MessageContainer<br/>(elements/MessageContainer.tsx)"]
        TranscriptOverlay["TranscriptOverlay<br/>(elements/TranscriptOverlay.tsx)"]
        ConversationPanel["ConversationPanel<br/>(panels/ConversationPanel.tsx)"]
    end
    
    subgraph "Hooks Layer"
        usePipecatConversation["usePipecatConversation<br/>(hooks/usePipecatConversation.ts)"]
        useConversationContext["useConversationContext<br/>(ConversationProvider.tsx)"]
    end
    
    subgraph "State Management"
        ConversationProvider["ConversationProvider<br/>(ConversationProvider.tsx)"]
        useConversationStore["useConversationStore<br/>(stores/conversationStore.ts)"]
    end
    
    subgraph "RTVI Events"
        BotLlmStarted["RTVIEvent.BotLlmStarted"]
        BotLlmText["RTVIEvent.BotLlmText"]
        BotTtsText["RTVIEvent.BotTtsText"]
        UserTranscript["RTVIEvent.UserTranscript"]
        Connected["RTVIEvent.Connected"]
    end
    
    Conversation --> usePipecatConversation
    TextInput --> useConversationContext
    MessageContainer --> usePipecatConversation
    ConversationPanel --> Conversation
    
    usePipecatConversation --> useConversationStore
    useConversationContext --> ConversationProvider
    
    ConversationProvider --> useConversationStore
    
    BotLlmStarted --> ConversationProvider
    BotLlmText --> ConversationProvider
    BotTtsText --> ConversationProvider
    UserTranscript --> ConversationProvider
    Connected --> ConversationProvider
```

**Sources:** [package/src/components/elements/Conversation.tsx:1-264](), [package/src/components/elements/TextInput.tsx:1-212](), [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144]()

---

## Message Data Flow

This sequence diagram illustrates the complete lifecycle of a conversation message, from RTVI event emission through state updates to UI rendering.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant RTVI as "RTVIEvent Stream"
    participant Provider as "ConversationProvider"
    participant Store as "useConversationStore"
    participant Hook as "usePipecatConversation"
    participant UI as "Conversation Component"
    
    Backend->>RTVI: Emit BotLlmStarted
    RTVI->>Provider: useRTVIClientEvent handler
    Provider->>Store: startAssistantLlmStream()
    Note over Store: Creates new assistant message<br/>with empty parts array
    
    loop Text streaming
        Backend->>RTVI: Emit BotLlmText(text)
        RTVI->>Provider: useRTVIClientEvent handler
        Provider->>Store: updateAssistantText(text, false, "llm")
        Note over Store: Appends to llmTextStreams Map<br/>messageId → accumulated text
    end
    
    Backend->>RTVI: Emit BotLlmStopped
    RTVI->>Provider: useRTVIClientEvent handler
    Provider->>Store: finalizeLastMessage("assistant")
    Note over Store: Sets final: true<br/>Removes if empty
    
    Store->>Hook: State update (messages changed)
    Hook->>Hook: Filter and merge messages
    Note over Hook: Apply textMode ("llm" or "tts")<br/>to select appropriate stream
    Hook->>UI: messages array
    UI->>UI: Re-render with new messages
```

**Sources:** [package/src/components/ConversationProvider.tsx:38-90](), [package/src/stores/conversationStore.ts:358-417](), [package/src/stores/conversationStore.ts:419-471](), [package/src/hooks/usePipecatConversation.ts:52-123]()

---

## Core Components

### Conversation

The `Conversation` component is the primary UI for displaying conversation history. It automatically subscribes to conversation state, handles scrolling behavior, and displays connection states.

**Location:** [package/src/components/elements/Conversation.tsx:92-263]()

**Key Features:**

| Feature | Description | Props |
|---------|-------------|-------|
| Auto-scroll | Automatically scrolls to bottom when new messages arrive | `noAutoscroll?: boolean` |
| Text mode selection | Choose between LLM text or TTS text display | `textMode?: "llm" \| "tts"` |
| Connection states | Shows appropriate UI for connecting/disconnected states | N/A |
| Text input integration | Optional integrated text input field | `noTextInput?: boolean` |
| Custom labels | Customize role labels for messages | `assistantLabel?`, `clientLabel?`, `systemLabel?` |

The component uses a ref-based scroll tracking system [package/src/components/elements/Conversation.tsx:104-131]() to determine whether the user has scrolled away from the bottom. Only if the user is at the bottom (`isScrolledToBottom.current === true`) will new messages trigger auto-scroll [package/src/components/elements/Conversation.tsx:111-119]().

**ConversationProps Interface:**

[package/src/components/elements/Conversation.tsx:12-62]() defines the component's configuration, including `classNames` for styling different parts (container, message, messageContent, role, time, thinking), and behavioral flags like `noAutoscroll` and `noTextInput`.

**Sources:** [package/src/components/elements/Conversation.tsx:1-264]()

---

### TextInput

The `TextInput` component provides a text input interface for sending messages to the bot. It exists in two variants: a connected version that integrates with Pipecat Client SDK, and a headless `TextInputComponent` for custom integrations.

**Location:** [package/src/components/elements/TextInput.tsx:1-212]()

**Component Variants:**

| Variant | Purpose | Context Required |
|---------|---------|------------------|
| `TextInput` | Connected to Pipecat Client SDK | `PipecatClientProvider` |
| `TextInputComponent` | Headless, state passed via props | None |

**Key Features:**

- **Debounced input:** Configurable debounce time for input changes [package/src/components/elements/TextInput.tsx:77-93]()
- **Message injection:** Automatically injects sent messages to conversation store [package/src/components/elements/TextInput.tsx:179-191]()
- **Send options:** Supports `SendTextOptions` for controlling bot behavior [package/src/components/elements/TextInput.tsx:149-152]()
- **Multiline mode:** Toggle between single-line input and textarea [package/src/components/elements/TextInput.tsx:38]()
- **Connection awareness:** Automatically disables when not connected [package/src/components/elements/TextInput.tsx:205]()

**TextInputComponentProps Interface:**

[package/src/components/elements/TextInput.tsx:15-31]() defines configuration including `debounceTime`, `onSend` callback, `multiline` flag, `buttonLabel`, `buttonIcon`, and styling via `classNames`.

The connected `TextInput` variant [package/src/components/elements/TextInput.tsx:154-211]() wraps `TextInputComponent` and adds integration with `usePipecatClient()` to send messages via `client.sendText()` [package/src/components/elements/TextInput.tsx:194]().

**Sources:** [package/src/components/elements/TextInput.tsx:1-212](), [docs/content/docs/components/TextInput.mdx:1-442]()

---

### MessageContainer

The `MessageContainer` component renders individual conversation messages. While not directly exported as a standalone component, it is used internally by the `Conversation` component to display each message in the conversation history.

**Location:** [package/src/components/elements/Conversation.tsx:186-201]()

The component receives a `ConversationMessage` object along with optional custom labels and styling classes. It handles the rendering of message parts, role labels, timestamps, and thinking indicators.

**Sources:** [package/src/components/elements/Conversation.tsx:186-201]()

---

### ConversationPanel

The `ConversationPanel` component provides a tabbed interface that wraps the `Conversation` component along with metrics visualization. It includes a text mode toggle for switching between LLM and TTS text display.

**Location:** [package/src/components/panels/ConversationPanel.tsx:1-113]()

**Features:**

- **Tabbed interface:** Switches between conversation and metrics views [package/src/components/panels/ConversationPanel.tsx:57-106]()
- **Text mode toggle:** Button to switch between LLM and TTS modes [package/src/components/panels/ConversationPanel.tsx:74-83]()
- **Configurable tabs:** Can disable conversation or metrics tabs via props [package/src/components/panels/ConversationPanel.tsx:16-21]()

**Sources:** [package/src/components/panels/ConversationPanel.tsx:1-113]()

---

## State Management

The conversation state system uses a Zustand store that maintains message history, text streams, and provides actions for updating conversation state.

### Conversation Store Structure

```mermaid
graph TB
    subgraph "useConversationStore State"
        messages["messages: ConversationMessage[]<br/>Ordered, merged message list"]
        llmTextStreams["llmTextStreams: Map<string, string><br/>messageId → accumulated LLM text"]
        ttsTextStreams["ttsTextStreams: Map<string, string><br/>messageId → accumulated TTS text"]
        messageCallbacks["messageCallbacks: Map<string, callback><br/>Component callbacks"]
    end
    
    subgraph "Store Actions"
        addMessage["addMessage()"]
        updateLastMessage["updateLastMessage()"]
        finalizeLastMessage["finalizeLastMessage()"]
        upsertUserTranscript["upsertUserTranscript()"]
        updateAssistantText["updateAssistantText()"]
        startAssistantLlmStream["startAssistantLlmStream()"]
        clearMessages["clearMessages()"]
        injectMessage["injectMessage()"]
    end
    
    subgraph "Helper Functions"
        sortByCreatedAt["sortByCreatedAt()"]
        isMessageEmpty["isMessageEmpty()"]
        filterEmptyMessages["filterEmptyMessages()"]
        mergeMessages["mergeMessages()"]
    end
    
    addMessage --> messages
    updateLastMessage --> messages
    finalizeLastMessage --> messages
    upsertUserTranscript --> messages
    updateAssistantText --> llmTextStreams
    updateAssistantText --> ttsTextStreams
    injectMessage --> messages
    
    messages --> sortByCreatedAt
    sortByCreatedAt --> filterEmptyMessages
    filterEmptyMessages --> mergeMessages
```

**Sources:** [package/src/stores/conversationStore.ts:7-44](), [package/src/stores/conversationStore.ts:127-472]()

### Message Types

The conversation system uses two core types defined in [package/src/types/conversation.ts:1-21]():

**ConversationMessagePart:**
- `text`: String or ReactNode content
- `final`: Boolean indicating if the part is finalized
- `createdAt`: ISO timestamp

**ConversationMessage:**
- `role`: "user" | "assistant" | "system"
- `final`: Boolean indicating if the entire message is finalized
- `parts`: Array of ConversationMessagePart
- `createdAt`: ISO timestamp
- `updatedAt`: Optional ISO timestamp

**Sources:** [package/src/types/conversation.ts:1-21]()

---

## Text Mode System

The conversation system maintains two separate text streams for assistant messages: one for LLM-generated text and one for TTS-spoken text. This allows UI components to choose which stream to display.

### Text Stream Architecture

```mermaid
graph LR
    subgraph "RTVI Events"
        BotLlmText["RTVIEvent.BotLlmText"]
        BotTtsText["RTVIEvent.BotTtsText"]
    end
    
    subgraph "ConversationProvider Handlers"
        LlmHandler["BotLlmText handler<br/>calls updateAssistantText(text, false, 'llm')"]
        TtsHandler["BotTtsText handler<br/>calls updateAssistantText(text, false, 'tts')"]
    end
    
    subgraph "Store State"
        LlmMap["llmTextStreams: Map<messageId, text>"]
        TtsMap["ttsTextStreams: Map<messageId, text>"]
    end
    
    subgraph "usePipecatConversation Hook"
        TextModeLogic["textMode prop selects stream<br/>Creates parts array from selected stream"]
    end
    
    subgraph "UI Components"
        ConversationComp["Conversation component<br/>textMode='llm' or 'tts'"]
    end
    
    BotLlmText --> LlmHandler
    BotTtsText --> TtsHandler
    
    LlmHandler --> LlmMap
    TtsHandler --> TtsMap
    
    LlmMap --> TextModeLogic
    TtsMap --> TextModeLogic
    
    TextModeLogic --> ConversationComp
```

**Store Implementation:**

The `updateAssistantText` action [package/src/stores/conversationStore.ts:358-417]() receives a `source` parameter ("llm" or "tts") that determines which Map to update:

- For LLM text: Appends to `llmTextStreams.get(messageId)` [package/src/stores/conversationStore.ts:395-397]()
- For TTS text: Appends to `ttsTextStreams.get(messageId)` with space separator handling [package/src/stores/conversationStore.ts:399-406]()

**Hook Implementation:**

The `usePipecatConversation` hook [package/src/hooks/usePipecatConversation.ts:85-117]() processes messages based on the `textMode` parameter:

1. Maps over raw messages
2. For assistant messages, selects the appropriate stream based on `textMode` [package/src/hooks/usePipecatConversation.ts:86-94]()
3. Creates a `parts` array with the selected text stream [package/src/hooks/usePipecatConversation.ts:98-105]()

**Sources:** [package/src/stores/conversationStore.ts:358-417](), [package/src/hooks/usePipecatConversation.ts:85-117](), [package/src/components/ConversationProvider.tsx:48-90]()

---

## Message Lifecycle

Messages in the conversation system progress through several states from creation to finalization. Understanding this lifecycle is essential for implementing custom conversation UI or debugging message display issues.

### Lifecycle States

| State | Description | `final` Flag |
|-------|-------------|--------------|
| **In-progress** | Message is being streamed, content is being appended | `false` |
| **Finalized** | Message is complete, no more updates expected | `true` |
| **Empty** | Message has no content in parts or text streams | N/A (removed) |

### User Message Lifecycle

```mermaid
sequenceDiagram
    participant Event as "UserStartedSpeaking Event"
    participant Provider as "ConversationProvider"
    participant Store as "useConversationStore"
    participant UI as "Conversation UI"
    
    Event->>Provider: User started speaking
    Note over Provider: Clear any pending cleanup timers
    
    Event->>Provider: UserTranscript(text, final=false)
    Provider->>Store: upsertUserTranscript(text, false)
    Note over Store: Create new user message<br/>or update last user message<br/>with final=false
    Store->>UI: Update with interim transcript
    
    Event->>Provider: UserTranscript(text, final=true)
    Provider->>Store: upsertUserTranscript(text, true)
    Note over Store: Update message with final=true
    Store->>UI: Update with final transcript
    
    Event->>Provider: UserStoppedSpeaking
    Provider->>Provider: setTimeout(3000ms)
    Note over Provider: Wait for final transcript
    Provider->>Store: finalizeLastMessage("user")<br/>or removeEmptyLastMessage("user")
```

**Implementation Details:**

The `upsertUserTranscript` action [package/src/stores/conversationStore.ts:289-355]() either updates the last non-final user message or creates a new one:

1. Finds the last user message [package/src/stores/conversationStore.ts:295]()
2. If found and not final, updates its parts [package/src/stores/conversationStore.ts:297-331]()
3. Otherwise, creates a new user message [package/src/stores/conversationStore.ts:335-354]()

The `UserStoppedSpeaking` handler [package/src/components/ConversationProvider.tsx:106-121]() implements a 3-second timeout to finalize or remove empty messages, handling cases where no final transcript arrives.

**Sources:** [package/src/stores/conversationStore.ts:289-355](), [package/src/components/ConversationProvider.tsx:92-121]()

### Assistant Message Lifecycle

```mermaid
sequenceDiagram
    participant Event as "Bot Events"
    participant Provider as "ConversationProvider"
    participant Store as "useConversationStore"
    participant UI as "Conversation UI"
    
    Event->>Provider: BotLlmStarted
    Provider->>Store: startAssistantLlmStream()
    Note over Store: Create new assistant message<br/>or prepare existing one<br/>Initialize llmTextStreams entry
    
    loop Text generation
        Event->>Provider: BotLlmText(text)
        Provider->>Store: updateAssistantText(text, false, "llm")
        Note over Store: Append to llmTextStreams Map
        Store->>UI: Update (via hook with textMode)
    end
    
    Event->>Provider: BotLlmStopped
    Provider->>Store: finalizeLastMessage("assistant")
    Note over Store: Set final=true on message<br/>Remove if empty
    Store->>UI: Final update
    
    Note over Event,UI: Parallel TTS stream follows same pattern<br/>with BotTtsStarted, BotTtsText, BotTtsStopped
```

**Implementation Details:**

The `startAssistantLlmStream` action [package/src/stores/conversationStore.ts:419-471]() handles message creation or preparation:

1. Finds the last assistant message [package/src/stores/conversationStore.ts:426-431]()
2. If no message or last message is final, creates a new one [package/src/stores/conversationStore.ts:434-443]()
3. If last message exists but not final, adds space separator to LLM stream [package/src/stores/conversationStore.ts:444-460]()

**Sources:** [package/src/stores/conversationStore.ts:419-471](), [package/src/components/ConversationProvider.tsx:42-90]()

---

## Message Processing Pipeline

The conversation store applies several processing steps to ensure messages are clean, properly ordered, and ready for display.

### Processing Functions

**sortByCreatedAt:**
[package/src/stores/conversationStore.ts:46-51]() - Sorts messages chronologically by `createdAt` timestamp.

**isMessageEmpty:**
[package/src/stores/conversationStore.ts:53-59]() - Checks if a message has no content (empty parts array or all parts have empty text).

**filterEmptyMessages:**
[package/src/stores/conversationStore.ts:61-74]() - Removes empty messages unless they are the most recent message of their role (preserves placeholders for streaming).

**mergeMessages:**
[package/src/stores/conversationStore.ts:76-111]() - Merges consecutive messages from the same role if they occur within 30 seconds of each other [package/src/stores/conversationStore.ts:92-96](). System messages are never merged.

### Processing Flow

```mermaid
graph LR
    RawMessages["Raw messages<br/>from store actions"]
    Sort["sortByCreatedAt()"]
    Filter["filterEmptyMessages()"]
    Merge["mergeMessages()"]
    Output["Processed messages<br/>for UI display"]
    
    RawMessages --> Sort
    Sort --> Filter
    Filter --> Merge
    Merge --> Output
    
    Note1["Chronological order"]
    Note2["Remove empty placeholders<br/>Keep last empty per role"]
    Note3["Combine consecutive<br/>same-role messages<br/>within 30 seconds"]
    
    Sort -.-> Note1
    Filter -.-> Note2
    Merge -.-> Note3
```

This pipeline is applied consistently across all store actions that modify the messages array [package/src/stores/conversationStore.ts:163-170](), [package/src/stores/conversationStore.ts:189-194](), [package/src/stores/conversationStore.ts:238-242]().

**Sources:** [package/src/stores/conversationStore.ts:46-111](), [package/src/stores/conversationStore.ts:154-195]()

---

## ConversationProvider Integration

The `ConversationProvider` component [package/src/components/ConversationProvider.tsx:22-133]() serves as the bridge between RTVI events and the conversation store. It subscribes to all relevant RTVI events and translates them into store actions.

### Event Handler Mapping

| RTVI Event | Handler Action | Purpose |
|------------|----------------|---------|
| `Connected` | `clearMessages()` | Reset conversation on new connection |
| `BotLlmStarted` | `startAssistantLlmStream()` | Prepare for LLM text streaming |
| `BotLlmText` | `updateAssistantText(text, false, "llm")` | Append LLM text chunk |
| `BotLlmStopped` | `finalizeLastMessage("assistant")` | Mark LLM stream complete |
| `BotTtsStarted` | `addMessage()` (if needed) | Prepare for TTS text streaming |
| `BotTtsText` | `updateAssistantText(text, false, "tts")` | Append TTS text chunk |
| `BotTtsStopped` | `finalizeLastMessage("assistant")` | Mark TTS stream complete |
| `UserStartedSpeaking` | Clear timeouts | Cancel any pending cleanup |
| `UserTranscript` | `upsertUserTranscript(text, final)` | Update user transcript |
| `UserStoppedSpeaking` | Set timeout → `finalizeLastMessage("user")` | Finalize user message after delay |

**Context Value:**

The provider exposes a context value [package/src/components/ConversationProvider.tsx:123-126]() containing:
- `messages`: The current message array
- `injectMessage`: Function to programmatically add messages

**Sources:** [package/src/components/ConversationProvider.tsx:22-144]()

---

## Hook Integration

The `usePipecatConversation` hook provides the primary interface for accessing conversation state from React components.

### Hook Features

**Message Access:**
Returns filtered and processed messages based on `textMode` selection [package/src/hooks/usePipecatConversation.ts:85-117]().

**Callback Registration:**
Supports `onMessageAdded` callback that fires whenever a message is added or updated [package/src/hooks/usePipecatConversation.ts:64-77]().

**Message Injection:**
Exposes `injectMessage` function from context for programmatic message insertion [package/src/hooks/usePipecatConversation.ts:56]().

### Usage Pattern

```typescript
const { messages, injectMessage } = usePipecatConversation({
  textMode: "llm", // or "tts"
  onMessageAdded: (message) => {
    console.log("New message:", message);
  }
});
```

**Sources:** [package/src/hooks/usePipecatConversation.ts:1-130](), [docs/content/docs/hooks/usePipecatConversation.mdx:1-110]()

---

# Page: Conversation

# Conversation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



The `Conversation` component displays real-time conversation history between users and AI assistants. It integrates with the Pipecat Client SDK to automatically render messages as they stream in from RTVI events, handling both LLM text generation and TTS speech output. The component provides built-in auto-scrolling, connection state displays, and an optional text input field.

For information about the underlying state management, see [Conversation Store](#5.3). For the hook that processes conversation data, see [Conversation Hooks](#5.2). For sending text messages, see [TextInput](#4.4.2).

---

## Component Architecture

The `Conversation` component is a connected component that must be used within a `PipecatClientProvider` and `ConversationProvider` context. It subscribes to conversation state updates and renders them in a scrollable container.

```mermaid
graph TB
    subgraph "Component Layer"
        Conversation["Conversation<br/>(package/src/components/elements/Conversation.tsx)"]
        MessageContainer["MessageContainer<br/>(Individual message renderer)"]
        TextInput["TextInput<br/>(Optional text input field)"]
    end
    
    subgraph "Hook Layer"
        usePipecatConversation["usePipecatConversation<br/>(package/src/hooks/usePipecatConversation.ts)"]
        usePipecatClientTransportState["usePipecatClientTransportState<br/>(@pipecat-ai/client-react)"]
    end
    
    subgraph "State Layer"
        ConversationStore["ConversationStore<br/>(package/src/stores/conversationStore.ts)"]
        ConversationProvider["ConversationProvider<br/>(package/src/components/ConversationProvider.tsx)"]
    end
    
    subgraph "SDK Layer"
        RTVIEvents["RTVI Events<br/>(BotLlmText, UserTranscript, etc.)"]
    end
    
    Conversation -->|"uses"| usePipecatConversation
    Conversation -->|"uses"| usePipecatClientTransportState
    Conversation -->|"renders"| MessageContainer
    Conversation -->|"optionally renders"| TextInput
    
    usePipecatConversation -->|"reads from"| ConversationStore
    usePipecatConversation -->|"provides injectMessage"| ConversationProvider
    
    ConversationProvider -->|"listens to"| RTVIEvents
    ConversationProvider -->|"updates"| ConversationStore
```

**Sources:** [package/src/components/elements/Conversation.tsx:1-264](), [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/stores/conversationStore.ts:1-473](), [package/src/components/ConversationProvider.tsx:1-144]()

---

## Props Interface

The `Conversation` component accepts a `ConversationProps` interface that configures its behavior and appearance.

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `classNames` | `object` | `{}` | Custom CSS classes for different parts of the component |
| `classNames.container` | `string` | `undefined` | CSS classes for the main container |
| `classNames.message` | `string` | `undefined` | CSS classes for individual message containers |
| `classNames.messageContent` | `string` | `undefined` | CSS classes for message content area |
| `classNames.role` | `string` | `undefined` | CSS classes for role labels |
| `classNames.time` | `string` | `undefined` | CSS classes for timestamp elements |
| `classNames.thinking` | `string` | `undefined` | CSS classes for thinking indicator |
| `noAutoscroll` | `boolean` | `false` | Disable automatic scrolling to bottom when new messages arrive |
| `assistantLabel` | `string` | `"assistant"` | Custom label for assistant messages |
| `clientLabel` | `string` | `"user"` | Custom label for user/client messages |
| `systemLabel` | `string` | `"system"` | Custom label for system messages |
| `textMode` | `"llm" \| "tts"` | `"llm"` | Text mode for displaying assistant messages |
| `noTextInput` | `boolean` | `false` | Disable the text input field at the bottom of the conversation |

**Sources:** [package/src/components/elements/Conversation.tsx:12-62]()

---

## Text Mode: LLM vs TTS

The `textMode` prop controls which text stream is displayed for assistant messages. This is critical because the Pipecat backend generates two separate text streams:

### LLM Mode (`textMode="llm"`)

Displays text as it is generated by the Large Language Model. This provides the fastest user feedback, showing words as the AI generates them, even before they are spoken.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation Component"
    
    Backend->>Provider: "RTVIEvent.BotLlmStarted"
    Provider->>Store: "startAssistantLlmStream()"
    Store->>Store: "Create/update assistant message"
    
    loop "LLM streaming"
        Backend->>Provider: "RTVIEvent.BotLlmText {text: '...'}"
        Provider->>Store: "updateAssistantText(text, false, 'llm')"
        Store->>Store: "Append to llmTextStreams map"
    end
    
    Backend->>Provider: "RTVIEvent.BotLlmStopped"
    Provider->>Store: "finalizeLastMessage('assistant')"
    
    Hook->>Store: "Read llmTextStreams"
    Hook->>Conversation: "messages with LLM text"
    Conversation->>Conversation: "Render messages"
```

### TTS Mode (`textMode="tts"`)

Displays text as it is spoken by the Text-to-Speech system. This stream may lag behind the LLM stream but shows exactly what the user is hearing.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation Component"
    
    Backend->>Provider: "RTVIEvent.BotTtsStarted"
    Provider->>Store: "addMessage({role: 'assistant', ...})"
    
    loop "TTS streaming"
        Backend->>Provider: "RTVIEvent.BotTtsText {text: '...'}"
        Provider->>Store: "updateAssistantText(text, false, 'tts')"
        Store->>Store: "Append to ttsTextStreams map with separator"
    end
    
    Backend->>Provider: "RTVIEvent.BotTtsStopped"
    Provider->>Store: "finalizeLastMessage('assistant')"
    
    Hook->>Store: "Read ttsTextStreams"
    Hook->>Conversation: "messages with TTS text"
    Conversation->>Conversation: "Render messages"
```

The `ConversationStore` maintains separate maps for each stream: `llmTextStreams` and `ttsTextStreams`. The `usePipecatConversation` hook selects the appropriate stream based on the `textMode` parameter.

**Sources:** [package/src/components/elements/Conversation.tsx:50-56](), [package/src/stores/conversationStore.ts:10-12](), [package/src/hooks/usePipecatConversation.ts:84-117](), [package/src/components/ConversationProvider.tsx:42-90](), [package/src/types/conversation.ts:17-20]()

---

## Message Display

The `Conversation` component renders messages using the `MessageContainer` component. Each message is processed through the conversation store's merging and filtering logic before being displayed.

```mermaid
graph LR
    subgraph "Message Processing Pipeline"
        Raw["Raw Messages<br/>from RTVI events"]
        Sort["sortByCreatedAt<br/>(conversationStore.ts:46-51)"]
        Filter["filterEmptyMessages<br/>(conversationStore.ts:61-74)"]
        Merge["mergeMessages<br/>(conversationStore.ts:76-111)"]
        TextStreams["Add Text Streams<br/>(usePipecatConversation.ts:86-109)"]
        Render["Render via<br/>MessageContainer"]
    end
    
    Raw --> Sort
    Sort --> Filter
    Filter --> Merge
    Merge --> TextStreams
    TextStreams --> Render
```

### Message Structure

Messages conform to the `ConversationMessage` interface:

```typescript
interface ConversationMessage {
  role: "user" | "assistant" | "system";
  final?: boolean;
  parts: ConversationMessagePart[];
  createdAt: string;
  updatedAt?: string;
}

interface ConversationMessagePart {
  text: string | ReactNode;
  final: boolean;
  createdAt: string;
}
```

### Rendering Logic

The component maps over the processed messages and renders each one with the `MessageContainer`:

```typescript
// From Conversation.tsx:186-201
{messages.map((message, index) => (
  <MessageContainer
    key={index}
    message={message}
    assistantLabel={assistantLabel}
    clientLabel={clientLabel}
    systemLabel={systemLabel}
    classNames={{...}}
  />
))}
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-201](), [package/src/types/conversation.ts:3-15](), [package/src/stores/conversationStore.ts:46-111](), [package/src/hooks/usePipecatConversation.ts:84-117]()

---

## Auto-Scroll Behavior

The `Conversation` component implements intelligent auto-scrolling that respects user intent. If a user scrolls up to read previous messages, the component will not interrupt them by auto-scrolling to new messages.

```mermaid
graph TB
    subgraph "Auto-Scroll System"
        ScrollRef["scrollRef<br/>(useRef&lt;HTMLDivElement&gt;)"]
        IsScrolledToBottom["isScrolledToBottom<br/>(useRef&lt;boolean&gt;)"]
        
        UpdateScrollState["updateScrollState()<br/>(Conversation.tsx:125-131)"]
        MaybeScrollToBottom["maybeScrollToBottom()<br/>(Conversation.tsx:111-119)"]
        
        ScrollListener["Scroll Event Listener<br/>(Conversation.tsx:149-160)"]
        MessagesEffect["useEffect on messages<br/>(Conversation.tsx:142-146)"]
    end
    
    ScrollRef -->|"tracks scroll container"| UpdateScrollState
    UpdateScrollState -->|"updates"| IsScrolledToBottom
    
    IsScrolledToBottom -->|"checked by"| MaybeScrollToBottom
    MaybeScrollToBottom -->|"scrolls if true"| ScrollRef
    
    ScrollListener -->|"calls on scroll"| UpdateScrollState
    MessagesEffect -->|"calls when messages change"| MaybeScrollToBottom
```

### Implementation Details

The auto-scroll system uses two refs:

1. **`scrollRef`**: References the scrollable div container
2. **`isScrolledToBottom`**: Tracks whether the user is currently viewing the bottom of the conversation

The `updateScrollState` function calculates if the user is at the bottom:

```typescript
// From Conversation.tsx:125-131
const updateScrollState = useCallback(() => {
  if (!scrollRef.current || noAutoscroll) return;
  isScrolledToBottom.current =
    Math.ceil(
      scrollRef.current.scrollHeight - scrollRef.current.scrollTop,
    ) <= Math.ceil(scrollRef.current.clientHeight);
}, [noAutoscroll]);
```

The `maybeScrollToBottom` function only scrolls if the user is already at the bottom:

```typescript
// From Conversation.tsx:111-119
const maybeScrollToBottom = useCallback(() => {
  if (!scrollRef.current) return;
  if (isScrolledToBottom.current) {
    scrollRef.current.scrollTo({
      top: scrollRef.current.scrollHeight,
      behavior: "smooth",
    });
  }
}, []);
```

### Disabling Auto-Scroll

Set `noAutoscroll={true}` to completely disable auto-scrolling:

```tsx
<Conversation noAutoscroll={true} />
```

**Sources:** [package/src/components/elements/Conversation.tsx:104-160]()

---

## Connection State Display

The `Conversation` component displays different UI states based on the Pipecat client transport state. It prioritizes showing messages over connection states.

```mermaid
stateDiagram-v2
    [*] --> CheckMessages: "Component renders"
    
    CheckMessages --> ShowMessages: "messages.length > 0"
    CheckMessages --> CheckConnecting: "messages.length === 0"
    
    CheckConnecting --> ShowConnecting: "isConnecting === true"
    CheckConnecting --> CheckConnected: "isConnecting === false"
    
    CheckConnected --> ShowNotConnected: "isConnected === false"
    CheckConnected --> ShowWaiting: "isConnected === true"
    
    ShowMessages: "Display message list<br/>+ TextInput"
    ShowConnecting: "Display 'Connecting to agent...'<br/>+ TextInput"
    ShowNotConnected: "Display 'Not connected'<br/>+ TextInput"
    ShowWaiting: "Display 'Waiting for messages...'<br/>+ TextInput"
```

### State Definitions

The component derives connection states from the transport state:

```typescript
// From Conversation.tsx:136-140
const isConnecting =
  transportState === "authenticating" || transportState === "connecting";
const isConnected =
  transportState === "connected" || transportState === "ready";
```

### Priority Order

The component renders UI in this priority order:

1. **Messages exist**: Always show messages if any exist, regardless of connection state [package/src/components/elements/Conversation.tsx:173-207]()
2. **Connecting**: Show "Connecting to agent..." [package/src/components/elements/Conversation.tsx:210-223]()
3. **Not connected**: Show "Not connected to agent" with explanation [package/src/components/elements/Conversation.tsx:225-243]()
4. **Waiting**: Show "Waiting for messages..." [package/src/components/elements/Conversation.tsx:245-256]()

### TextInput Visibility

The optional `TextInput` component is included in all states, allowing users to send messages even when disconnected (though they won't be transmitted until connected).

**Sources:** [package/src/components/elements/Conversation.tsx:102-103](), [package/src/components/elements/Conversation.tsx:136-256]()

---

## Data Flow: RTVI Events to UI

This diagram shows how RTVI events flow from the Pipecat backend through the system to update the Conversation component.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant SDK as "@pipecat-ai/client-js"
    participant Provider as "ConversationProvider"
    participant Store as "ConversationStore<br/>(Zustand)"
    participant Hook as "usePipecatConversation"
    participant Conversation as "Conversation"
    
    Note over Backend,Conversation: "User starts speaking"
    Backend->>SDK: "RTVIEvent.UserStartedSpeaking"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Provider: "clearTimeout(userStoppedTimeout)"
    
    Backend->>SDK: "RTVIEvent.UserTranscript {text, final}"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "upsertUserTranscript(text, final)"
    Store->>Store: "Update/create user message"
    Hook->>Store: "Subscribe to messages"
    Store->>Hook: "Filtered & merged messages"
    Hook->>Conversation: "Re-render with new messages"
    
    Note over Backend,Conversation: "Bot responds"
    Backend->>SDK: "RTVIEvent.BotLlmStarted"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "startAssistantLlmStream()"
    Store->>Store: "Create assistant message placeholder"
    
    Backend->>SDK: "RTVIEvent.BotLlmText {text}"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "updateAssistantText(text, false, 'llm')"
    Store->>Store: "Append to llmTextStreams map"
    Hook->>Store: "Subscribe to llmTextStreams"
    Store->>Hook: "Messages with LLM text stream"
    Hook->>Conversation: "Re-render with streaming text"
    
    Backend->>SDK: "RTVIEvent.BotLlmStopped"
    SDK->>Provider: "useRTVIClientEvent listener"
    Provider->>Store: "finalizeLastMessage('assistant')"
    Store->>Store: "Mark message as final"
    Hook->>Store: "Subscribe to messages"
    Store->>Hook: "Final message state"
    Hook->>Conversation: "Re-render with final message"
```

### Event Handlers

The `ConversationProvider` registers event handlers for all relevant RTVI events:

| Event | Handler | Action |
|-------|---------|--------|
| `RTVIEvent.Connected` | [ConversationProvider.tsx:38-40]() | `clearMessages()` |
| `RTVIEvent.BotLlmStarted` | [ConversationProvider.tsx:42-46]() | `startAssistantLlmStream()` |
| `RTVIEvent.BotLlmText` | [ConversationProvider.tsx:48-50]() | `updateAssistantText(text, false, "llm")` |
| `RTVIEvent.BotLlmStopped` | [ConversationProvider.tsx:52-54]() | `finalizeLastMessage("assistant")` |
| `RTVIEvent.BotTtsStarted` | [ConversationProvider.tsx:56-74]() | `addMessage()` if needed |
| `RTVIEvent.BotTtsText` | [ConversationProvider.tsx:76-78]() | `updateAssistantText(text, false, "tts")` |
| `RTVIEvent.BotTtsStopped` | [ConversationProvider.tsx:80-90]() | `finalizeLastMessage("assistant")` |
| `RTVIEvent.UserStartedSpeaking` | [ConversationProvider.tsx:92-95]() | Clear timeout |
| `RTVIEvent.UserTranscript` | [ConversationProvider.tsx:97-104]() | `upsertUserTranscript(text, final)` |
| `RTVIEvent.UserStoppedSpeaking` | [ConversationProvider.tsx:106-121]() | Finalize or remove empty message |

**Sources:** [package/src/components/ConversationProvider.tsx:38-121](), [package/src/stores/conversationStore.ts:1-473](), [package/src/hooks/usePipecatConversation.ts:52-123]()

---

## Styling and Customization

The `Conversation` component provides extensive styling customization through the `classNames` prop and uses Tailwind CSS for default styling.

### Default Class Structure

```mermaid
graph TB
    Container["Container<br/>className: 'relative h-full flex flex-col'"]
    ScrollContainer["Scroll Container<br/>className: 'relative flex-1 overflow-y-auto p-4'"]
    MessageWrapper["Message Wrapper<br/>className: 'flex flex-col gap-2'"]
    MessageContainer["MessageContainer<br/>(individual message component)"]
    TextInputWrapper["TextInput Wrapper<br/>className: 'p-3 border-t'"]
    TextInput["TextInput<br/>className: 'items-center'"]
    
    Container --> ScrollContainer
    Container --> TextInputWrapper
    ScrollContainer --> MessageWrapper
    MessageWrapper --> MessageContainer
    TextInputWrapper --> TextInput
```

### Customization Example

```tsx
<Conversation
  classNames={{
    container: "bg-gray-50 rounded-lg shadow-lg",
    message: "p-4 hover:bg-gray-100 transition-colors",
    messageContent: "text-base font-medium",
    role: "text-xs uppercase tracking-wide text-gray-500",
    time: "text-xs text-gray-400",
    thinking: "animate-pulse text-blue-500",
  }}
/>
```

### Custom Labels

Customize the role labels displayed for each message type:

```tsx
<Conversation
  assistantLabel="AI Assistant"
  clientLabel="You"
  systemLabel="System Notice"
/>
```

### Disable Text Input

Remove the text input field from the bottom of the conversation:

```tsx
<Conversation noTextInput={true} />
```

**Sources:** [package/src/components/elements/Conversation.tsx:12-29](), [package/src/components/elements/Conversation.tsx:176-204](), [package/src/components/elements/Conversation.tsx:162-170]()

---

## Usage Examples

### Basic Usage

```tsx
import { Conversation } from "@pipecat-ai/voice-ui-kit";

function MyApp() {
  return (
    <div className="h-96 border rounded-lg">
      <Conversation />
    </div>
  );
}
```

### With Custom Labels and Text Mode

```tsx
<Conversation
  assistantLabel="AI Coach"
  clientLabel="User"
  textMode="tts"
/>
```

### Disabled Auto-Scroll

```tsx
<Conversation
  noAutoscroll={true}
  assistantLabel="Bot"
/>
```

### Custom Styling

```tsx
<Conversation
  classNames={{
    container: "bg-gradient-to-b from-white to-gray-50",
    message: "px-6 py-4 border-b border-gray-200",
    messageContent: "prose prose-sm max-w-none",
    role: "font-bold text-primary-600",
    time: "text-xs italic text-gray-400",
  }}
/>
```

### Without Text Input

```tsx
<Conversation
  noTextInput={true}
  assistantLabel="Assistant"
/>
```

### Integration with ConversationPanel

The `ConversationPanel` component wraps `Conversation` with additional features like metrics and text mode toggle:

```tsx
import { ConversationPanel } from "@pipecat-ai/voice-ui-kit";

<ConversationPanel
  textMode="llm"
  conversationElementProps={{
    assistantLabel: "AI",
    clientLabel: "You",
    classNames: {
      container: "h-full",
    },
  }}
/>
```

**Sources:** [package/src/components/elements/Conversation.tsx:71-82](), [package/src/components/panels/ConversationPanel.tsx:1-113]()

---

## Component Lifecycle

The `Conversation` component is memoized using `React.memo` to prevent unnecessary re-renders when parent components update but props haven't changed.

```mermaid
graph TB
    Mount["Component Mount"]
    Subscribe["Subscribe to Hooks"]
    SetupScroll["Setup Scroll Listeners"]
    Render["Initial Render"]
    
    Update["Props/State Update"]
    CheckMemo["React.memo Check"]
    Rerender["Re-render Component"]
    UpdateScroll["Update Scroll Position"]
    
    Unmount["Component Unmount"]
    Cleanup["Cleanup Scroll Listeners"]
    
    Mount --> Subscribe
    Subscribe --> SetupScroll
    SetupScroll --> Render
    
    Render --> Update
    Update --> CheckMemo
    CheckMemo -->|"Props changed"| Rerender
    CheckMemo -->|"Props unchanged"| Update
    Rerender --> UpdateScroll
    UpdateScroll --> Update
    
    Update --> Unmount
    Unmount --> Cleanup
```

### Optimization

The component uses several optimization strategies:

1. **Memoization**: The entire component is wrapped in `React.memo` [package/src/components/elements/Conversation.tsx:92]()
2. **Callback Memoization**: `maybeScrollToBottom` and `updateScrollState` are wrapped in `useCallback` [package/src/components/elements/Conversation.tsx:111-131]()
3. **Ref-based Tracking**: Uses refs instead of state for scroll position to avoid re-renders [package/src/components/elements/Conversation.tsx:104-105]()

**Sources:** [package/src/components/elements/Conversation.tsx:92-258]()

---

# Page: TextInput

# TextInput

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [package/package.json](package/package.json)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)

</details>



The TextInput component provides a user interface for entering and sending text messages to the Pipecat AI bot. It includes both a connected variant that automatically integrates with the Pipecat Client SDK and a headless variant that accepts all state and callbacks as props for framework-agnostic usage.

For information about displaying received messages, see [Conversation](#4.4.1). For information about real-time transcription display, see [TranscriptOverlay](#4.4.3).

---

## Component Architecture

The TextInput system provides two component variants that share common UI implementation but differ in their integration approach.

```mermaid
graph TB
    subgraph "Component Variants"
        TextInput["TextInput<br/>(Connected Variant)"]
        TextInputComponent["TextInputComponent<br/>(Headless Variant)"]
    end
    
    subgraph "Integration Layer"
        usePipecatConnectionState["usePipecatConnectionState<br/>Connection State Hook"]
        usePipecatClient["usePipecatClient<br/>Client Access Hook"]
        ConversationContext["useConversationContext<br/>Message Injection"]
    end
    
    subgraph "UI Layer"
        InputComponent["Input/Textarea<br/>UI Primitives"]
        Button["Button<br/>Send Button"]
        State["Local State<br/>message, isSending"]
    end
    
    subgraph "External Systems"
        PipecatClient["PipecatClient<br/>sendText()"]
        ConversationStore["ConversationStore<br/>injectMessage()"]
    end
    
    TextInput --> usePipecatConnectionState
    TextInput --> usePipecatClient
    TextInput --> ConversationContext
    TextInput --> TextInputComponent
    
    TextInputComponent --> InputComponent
    TextInputComponent --> Button
    TextInputComponent --> State
    
    usePipecatClient --> PipecatClient
    ConversationContext --> ConversationStore
    
    TextInput -.->|"provides onSend callback"| TextInputComponent
    
    style TextInput fill:#f9f9f9
    style TextInputComponent fill:#f9f9f9
```

**Sources**: [package/src/components/elements/TextInput.tsx:1-211]()

---

## Component Variants

### TextInput (Connected Variant)

The `TextInput` component is the connected variant that automatically integrates with the Pipecat Client SDK. It must be used within a `PipecatClientProvider` context.

**Implementation**: [package/src/components/elements/TextInput.tsx:154-211]()

The connected variant performs the following operations:

1. **Connection State Management**: Uses `usePipecatConnectionState` to determine if the client is connected
2. **Client Access**: Retrieves the Pipecat client instance via `usePipecatClient`
3. **Message Injection**: Accesses `injectMessage` from `useConversationContext` to add user messages to the conversation store
4. **Message Sending**: Calls `client.sendText()` with the message and optional `SendTextOptions`

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `debounceTime` | `number` | `300` | Time in milliseconds to debounce input changes |
| `disabled` | `boolean` | `false` | Whether the input is disabled |
| `sendTextOptions` | `SendTextOptions` | `undefined` | Options for the sendText API call |
| `noInject` | `boolean` | `false` | Prevent user text messages from being injected into conversation state |
| `noConnectedPlaceholder` | `string` | `"Connect to send"` | Placeholder text shown when not connected |
| `onSend` | `(message: string) => void` | `undefined` | Optional callback called after successful send |

**Sources**: [package/src/components/elements/TextInput.tsx:154-211](), [CHANGELOG.md:19-20]()

#### SendTextOptions Interface

The `sendTextOptions` prop accepts an object with the following properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `run_immediately` | `boolean` | `true` | Whether to immediately run the bot with the updated context |
| `audio_response` | `boolean` | `true` | Whether the bot should respond with audio (TTS) or text only |

**Sources**: [package/src/components/elements/TextInput.tsx:149-152](), [docs/content/docs/components/TextInput.mdx:123-143]()

### TextInputComponent (Headless Variant)

The `TextInputComponent` is the headless variant that accepts all callbacks and state as props. This allows framework-agnostic usage without requiring Pipecat SDK integration.

**Implementation**: [package/src/components/elements/TextInput.tsx:33-147]()

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `debounceTime` | `number` | `300` | Time in milliseconds to debounce input changes |
| `onSend` | `(message: string) => Promise<void> \| void` | `undefined` | Callback function called when a message is sent |
| `disabled` | `boolean` | `false` | Whether the input is disabled |
| `multiline` | `boolean` | `false` | Whether to use a Textarea instead of Input |
| `buttonLabel` | `React.ReactNode` | `undefined` | Custom label for the send button |
| `buttonIcon` | `React.ReactNode` | `<SendIcon />` | Custom icon for the send button |
| `buttonProps` | `ButtonProps` | `undefined` | Props to pass to the send button |
| `inputProps` | `InputProps` | `undefined` | Props to pass to the input field |
| `classNames` | `object` | `undefined` | Custom CSS classes for container, input, and button |
| `placeholder` | `string` | `"Type message..."` | Placeholder text for the input field |
| `size` | `"sm" \| "md" \| "lg" \| "xl"` | `"md"` | Size of the input and button components |

**Sources**: [package/src/components/elements/TextInput.tsx:15-31](), [package/src/components/elements/TextInput.tsx:33-147]()

---

## Message Flow and State Management

The following diagram illustrates how messages flow from user input through the component to the Pipecat backend and conversation store.

```mermaid
sequenceDiagram
    participant User
    participant TextInput
    participant TextInputComponent
    participant ConversationStore
    participant PipecatClient
    participant Backend
    
    User->>TextInput: Type message
    TextInput->>TextInputComponent: onChange event
    TextInputComponent->>TextInputComponent: Update local state
    
    User->>TextInput: Press Enter
    TextInput->>TextInputComponent: handleKeyDown
    TextInputComponent->>TextInputComponent: Clear debounce timer
    
    TextInputComponent->>TextInput: onSend callback
    
    alt noInject = false
        TextInput->>ConversationStore: injectMessage()<br/>{role: "user", parts: [{text, final: true}]}
        ConversationStore-->>ConversationStore: Update messages array
    end
    
    TextInput->>PipecatClient: sendText(message, options)
    PipecatClient->>Backend: Send text via WebRTC
    Backend-->>PipecatClient: Acknowledgment
    
    TextInput->>TextInput: Optional onSend callback
    TextInput->>TextInputComponent: Clear message state
    TextInputComponent->>TextInputComponent: Refocus input
```

**Sources**: [package/src/components/elements/TextInput.tsx:172-200](), [package/src/components/elements/TextInput.tsx:50-75]()

---

## Input Handling and Debouncing

The TextInputComponent implements debouncing and focus management to optimize user experience.

```mermaid
graph TB
    subgraph "Input Event Handling"
        onChange["onChange Event"]
        updateState["Update message state"]
        startDebounce["Start/Reset debounce timer"]
        
        onChange --> updateState
        updateState --> startDebounce
    end
    
    subgraph "Send Trigger Events"
        enterKey["Enter Key Press"]
        buttonClick["Send Button Click"]
        clearDebounce["Clear debounce timer"]
        
        enterKey --> clearDebounce
        buttonClick --> clearDebounce
    end
    
    subgraph "Send Process"
        validate["Validate:<br/>- Message not empty<br/>- Not already sending<br/>- Not disabled"]
        setSending["Set isSending = true"]
        callOnSend["Call onSend callback"]
        clearMessage["Clear message state"]
        refocus["Refocus input"]
        resetSending["Set isSending = false"]
        
        clearDebounce --> validate
        validate -->|valid| setSending
        setSending --> callOnSend
        callOnSend -->|success| clearMessage
        clearMessage --> resetSending
        resetSending --> refocus
        callOnSend -->|error| resetSending
    end
    
    style validate fill:#f9f9f9
    style callOnSend fill:#f9f9f9
```

**Implementation Details**:

- **Debounce Timer**: A timeout reference is maintained at [package/src/components/elements/TextInput.tsx:47]() and reset on every input change [package/src/components/elements/TextInput.tsx:77-93]()
- **Enter Key Handling**: When Enter is pressed (without Shift in multiline mode), the debounce timer is immediately cleared and the message is sent [package/src/components/elements/TextInput.tsx:101-112]()
- **Focus Management**: After a successful send, the input is automatically refocused [package/src/components/elements/TextInput.tsx:68-75]()
- **Error Handling**: If the send operation fails, the message remains in the input field and the user can retry [package/src/components/elements/TextInput.tsx:58-61]()

**Sources**: [package/src/components/elements/TextInput.tsx:47-112]()

---

## Integration with Pipecat Client SDK

The connected `TextInput` variant integrates with the Pipecat Client SDK through hooks and context providers.

```mermaid
graph TB
    subgraph "TextInput Component"
        TextInput["TextInput"]
        handleSend["handleSend Function"]
    end
    
    subgraph "Hooks"
        usePipecatConnectionState["usePipecatConnectionState<br/>→ isConnected"]
        usePipecatClient["usePipecatClient<br/>→ client"]
        useConversationContext["useConversationContext<br/>→ injectMessage"]
    end
    
    subgraph "Context Providers"
        PipecatClientProvider["PipecatClientProvider<br/>Wraps App"]
        ConversationProvider["ConversationProvider<br/>Provides Conversation State"]
    end
    
    subgraph "External Systems"
        PipecatClient["PipecatClient Instance"]
        ConversationStore["ConversationStore<br/>Zustand Store"]
    end
    
    TextInput --> usePipecatConnectionState
    TextInput --> usePipecatClient
    TextInput --> useConversationContext
    
    usePipecatConnectionState --> PipecatClientProvider
    usePipecatClient --> PipecatClientProvider
    useConversationContext --> ConversationProvider
    
    PipecatClientProvider --> PipecatClient
    ConversationProvider --> ConversationStore
    
    handleSend -->|"1. Validate isConnected"| usePipecatConnectionState
    handleSend -->|"2. Inject message (if !noInject)"| useConversationContext
    handleSend -->|"3. client.sendText()"| usePipecatClient
    handleSend -->|"4. Call onSend callback"| TextInput
```

**Connection State Handling**: The component automatically disables the input when not connected and displays a custom placeholder [package/src/components/elements/TextInput.tsx:205-207]().

**Message Injection**: By default, user messages are injected into the conversation store before being sent to the backend. This can be disabled with the `noInject` prop [package/src/components/elements/TextInput.tsx:180-191]().

**Sources**: [package/src/components/elements/TextInput.tsx:167-200](), [CHANGELOG.md:19]()

---

## UI Components and Rendering

The TextInputComponent renders different UI primitives based on configuration:

```mermaid
graph LR
    subgraph "TextInputComponent"
        Container["Container div<br/>flex flex-row gap-2"]
        InputField["Input Field"]
        SendButton["Send Button"]
    end
    
    subgraph "Input Field Variants"
        Input["Input<br/>(multiline = false)"]
        Textarea["Textarea<br/>(multiline = true)"]
    end
    
    subgraph "Button States"
        ButtonIdle["Icon Only<br/>(default SendIcon)"]
        ButtonLabel["With Label<br/>(custom buttonLabel)"]
        ButtonLoading["Loading State<br/>(isSending = true)"]
    end
    
    Container --> InputField
    Container --> SendButton
    
    InputField -->|"multiline prop"| Input
    InputField -->|"multiline prop"| Textarea
    
    SendButton --> ButtonIdle
    SendButton --> ButtonLabel
    SendButton --> ButtonLoading
    
    Input -->|"size prop"| SizeClasses["sm, md, lg, xl"]
    Textarea -->|"size prop"| SizeClasses
    SendButton -->|"size prop"| SizeClasses
```

**Component Selection**: The input type is dynamically selected based on the `multiline` prop [package/src/components/elements/TextInput.tsx:116]().

**Button Configuration**:
- If no `buttonLabel` is provided, the button renders in icon-only mode with `isIcon={true}` [package/src/components/elements/TextInput.tsx:139]()
- The send icon is hidden when `buttonLabel` is present or when in loading state [package/src/components/elements/TextInput.tsx:142-143]()
- The button is disabled when the message is empty, already sending, or the component is disabled [package/src/components/elements/TextInput.tsx:114]()

**Sources**: [package/src/components/elements/TextInput.tsx:116-145]()

---

## Usage Within Templates

The TextInput component is integrated into the Conversation component and templates.

```mermaid
graph TB
    subgraph "Templates"
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Panels"
        ConversationPanel["ConversationPanel"]
    end
    
    subgraph "Components"
        Conversation["Conversation Component"]
        TextInput["TextInput Component"]
    end
    
    ConsoleTemplate -->|"noTextInput prop"| ConversationPanel
    ConversationPanel -->|"noTextInput prop"| Conversation
    Conversation -->|"conditional render"| TextInput
    
    Conversation -->|"renders if !noTextInput"| TextInputWrapper["div.p-3.border-t"]
    TextInputWrapper --> TextInput
```

**Conditional Rendering**: The Conversation component conditionally renders the TextInput based on the `noTextInput` prop [package/src/components/elements/Conversation.tsx:162-170]().

**Styling**: The TextInput is wrapped in a container with padding and a top border [package/src/components/elements/Conversation.tsx:163-169]().

**Prop Cascading**: The `noTextInput` prop cascades from ConsoleTemplate → ConversationPanel → Conversation [package/src/components/panels/ConversationPanel.tsx:42](), [package/src/components/panels/ConversationPanel.tsx:94-96]().

**Sources**: [package/src/components/elements/Conversation.tsx:162-170](), [package/src/components/panels/ConversationPanel.tsx:42](), [package/src/components/panels/ConversationPanel.tsx:94-96](), [CHANGELOG.md:18]()

---

## Keyboard Interaction

The component implements keyboard shortcuts for efficient message sending:

| Key Combination | Behavior | Mode |
|----------------|----------|------|
| `Enter` | Send message | Single-line input |
| `Enter` | Send message | Multiline input |
| `Shift + Enter` | Insert newline | Multiline input only |

**Implementation**: The `handleKeyDown` function checks for Enter key presses. When Enter is pressed without Shift, it prevents the default behavior and sends the message [package/src/components/elements/TextInput.tsx:101-112]().

**Sources**: [package/src/components/elements/TextInput.tsx:101-112]()

---

## Customization Options

The component provides extensive customization through props:

### CSS Class Customization

```typescript
classNames={{
  container: "custom-container-classes",
  input: "custom-input-classes",
  button: "custom-button-classes"
}}
```

The `classNames` prop accepts custom CSS classes for three elements [package/src/components/elements/TextInput.tsx:24-28]():
- `container`: The outer flex container
- `input`: The input or textarea element
- `button`: The send button

### Button Customization

The send button can be customized in multiple ways:
- **Custom Icon**: Replace the default SendIcon with any React node [package/src/components/elements/TextInput.tsx:40]()
- **Custom Label**: Display text instead of or alongside the icon [package/src/components/elements/TextInput.tsx:39]()
- **Button Props**: Pass additional props to the button via `buttonProps` [package/src/components/elements/TextInput.tsx:22]()

### Size Variants

The component supports four size variants that apply to both the input and button [package/src/components/elements/TextInput.tsx:30]():
- `sm`: Small size
- `md`: Medium size (default)
- `lg`: Large size
- `xl`: Extra large size

**Sources**: [package/src/components/elements/TextInput.tsx:15-31](), [package/src/components/elements/TextInput.tsx:118-145]()

---

## Version History

Key changes to the TextInput component across releases:

| Version | Changes |
|---------|---------|
| 0.6.0 | Added `noInject` prop and `onSend` callback to TextInput |
| 0.3.0 | Added message injection capabilities via `injectMessage` function |
| 0.2.2 | Initial addition of `TextInputComponent` and `TextInput` |

**Sources**: [CHANGELOG.md:19-20](), [CHANGELOG.md:54](), [CHANGELOG.md:63]()

---

# Page: TranscriptOverlay

# TranscriptOverlay

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [package/package.json](package/package.json)

</details>



The `TranscriptOverlay` component displays real-time speech transcription as an overlay on the UI. It captures and renders speech-to-text output from either the user or the remote bot participant during an active voice conversation session.

This component is part of the conversation UI layer. For displaying full conversation history, see [Conversation](#4.4.1). For text input functionality, see [TextInput](#4.4.2).

**Sources**: [CHANGELOG.md:1-112](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

## Component Overview

`TranscriptOverlay` is a presentation component designed to overlay transcription text on top of other UI elements, typically used to show what the bot or user is saying in real-time during a conversation. The component automatically manages the display and animation of transcript text, fading in new transcriptions and fading them out after a configurable duration.

The component integrates with the Pipecat Client SDK through React hooks to receive real-time transcription events from the RTVI event stream.

```mermaid
graph TB
    subgraph "Component Layer"
        TO["TranscriptOverlay"]
    end
    
    subgraph "Integration Layer"
        Hooks["usePipecatConversation<br/>usePipecatEventStream"]
        Context["PipecatClientProvider"]
    end
    
    subgraph "State Management"
        Store["ConversationStore<br/>(Zustand)"]
    end
    
    subgraph "Pipecat SDK"
        Client["PipecatClient"]
        Events["RTVI Events<br/>UserTranscript<br/>BotTranscript"]
    end
    
    TO --> Hooks
    Hooks --> Context
    Context --> Client
    Client --> Events
    Events --> Store
    Store --> Hooks
    
    TO -.->|renders| Display["Animated Text Overlay"]
```

**Sources**: [examples/02-components/src/app/components/App.tsx:1-72](), [CHANGELOG.md:48]()

---

## Props and Configuration

The `TranscriptOverlay` component accepts the following props:

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `participant` | `"local" \| "remote"` | - | Specifies whether to display transcripts from the local user or the remote bot participant |
| `className` | `string` | - | Additional CSS classes for styling the overlay container |
| `inDuration` | `number` | - | Animation duration in milliseconds for text fade-in (configurable as of v0.3.0) |
| `outDuration` | `number` | - | Animation duration in milliseconds for text fade-out (configurable as of v0.3.0) |
| `displayDuration` | `number` | - | Duration in milliseconds to display the transcript before fading out |

**Sources**: [CHANGELOG.md:48](), [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Usage Patterns

### Basic Usage

The simplest usage displays remote participant (bot) transcripts:

```tsx
import { TranscriptOverlay } from "@pipecat-ai/voice-ui-kit";

<TranscriptOverlay participant="remote" />
```

### Positioned Overlay

The component is typically positioned absolutely or fixed within a container to overlay other UI elements:

```tsx
<div className="relative w-full h-full">
  <PlasmaVisualizer />
  <div className="absolute w-full h-full flex items-center justify-center">
    <TranscriptOverlay
      participant="remote"
      className="max-w-md"
    />
  </div>
</div>
```

This pattern is demonstrated in the components example where the overlay is centered on screen above a plasma visualizer background.

**Sources**: [examples/02-components/src/app/components/App.tsx:29-40]()

### Custom Animation Timing

Developers can control animation behavior by specifying custom durations:

```tsx
<TranscriptOverlay
  participant="remote"
  inDuration={300}
  outDuration={500}
  displayDuration={3000}
/>
```

**Sources**: [CHANGELOG.md:48]()

---

## Integration with Pipecat Client

`TranscriptOverlay` is a connected component that requires the `PipecatClientProvider` context to be present in the component tree. It automatically subscribes to transcript events from the Pipecat Client SDK.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Client as "PipecatClient"
    participant Hooks as "React Hooks"
    participant Store as "ConversationStore"
    participant TO as "TranscriptOverlay"
    
    Backend->>Client: "UserTranscript Event"
    Backend->>Client: "BotTranscript Event"
    Client->>Hooks: "Event stream update"
    Hooks->>Store: "Update conversation state"
    Store->>TO: "State change"
    TO->>TO: "Trigger fade-in animation"
    
    Note over TO: Display transcript text
    
    TO->>TO: "After displayDuration"
    TO->>TO: "Trigger fade-out animation"
```

The component must be wrapped in `PipecatAppBase` or have `PipecatClientProvider` available in the component tree:

```tsx
import { PipecatAppBase, TranscriptOverlay } from "@pipecat-ai/voice-ui-kit";

<PipecatAppBase transportType="smallwebrtc" connectParams={{...}}>
  {({ client }) => (
    <div>
      <TranscriptOverlay participant="remote" />
    </div>
  )}
</PipecatAppBase>
```

**Sources**: [examples/02-components/src/app/page.tsx:1-38](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

## Participant Selection

The `participant` prop determines which transcript source to display:

### Remote Participant (Bot)

```tsx
<TranscriptOverlay participant="remote" />
```

Displays transcripts of what the bot is saying. This is typically used to show real-time bot speech output, particularly useful when the bot is speaking and you want users to see what's being said before it completes.

### Local Participant (User)

```tsx
<TranscriptOverlay participant="local" />
```

Displays transcripts of what the user is saying. This provides visual feedback of speech recognition as the user speaks into their microphone.

**Sources**: [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Styling and Customization

### Layout and Positioning

The component accepts standard React `className` props for styling. It's designed to be positioned as an overlay:

```tsx
<TranscriptOverlay
  participant="remote"
  className="max-w-md text-center px-4"
/>
```

Common positioning patterns include:
- Centering within a container using flexbox
- Constraining maximum width for readability
- Adding padding for proper spacing

### Responsive Design

The component works well with responsive utility classes:

```tsx
<TranscriptOverlay
  participant="remote"
  className="max-w-sm md:max-w-md lg:max-w-lg"
/>
```

**Sources**: [examples/02-components/src/app/components/App.tsx:36-40]()

---

## Animation Behavior

The component implements a three-phase animation lifecycle:

```mermaid
stateDiagram-v2
    [*] --> Hidden: "Component mounted"
    Hidden --> FadingIn: "New transcript received"
    FadingIn --> Visible: "inDuration elapsed"
    Visible --> FadingOut: "displayDuration elapsed"
    FadingOut --> Hidden: "outDuration elapsed"
    Hidden --> FadingIn: "New transcript received"
```

1. **Fade In**: New transcript text fades in over `inDuration` milliseconds
2. **Display**: Text remains fully visible for `displayDuration` milliseconds
3. **Fade Out**: Text fades out over `outDuration` milliseconds

These durations became configurable in version 0.3.0, allowing developers to fine-tune the visual behavior to match their application's design requirements.

**Sources**: [CHANGELOG.md:48]()

---

## Integration with Other Components

`TranscriptOverlay` is commonly used in combination with other voice UI components:

### With Visualizers

```tsx
<div className="relative h-full">
  <PlasmaVisualizer />
  <div className="absolute inset-0 flex items-center justify-center">
    <TranscriptOverlay participant="remote" className="max-w-md" />
  </div>
</div>
```

### With Control Bars

```tsx
<main className="flex flex-col h-full">
  <div className="relative flex-1">
    <TranscriptOverlay participant="remote" />
  </div>
  <ControlBar>
    <UserAudioControl />
  </ControlBar>
</main>
```

**Sources**: [examples/02-components/src/app/components/App.tsx:29-52]()

---

## State Management

The component derives its state from the `ConversationStore`, which is updated by RTVI events flowing through the Pipecat Client SDK. The store maintains separate streams for different types of text content, and `TranscriptOverlay` subscribes to the relevant stream based on the `participant` prop.

```mermaid
graph LR
    subgraph "RTVI Events"
        UT["UserTranscript"]
        BT["BotTranscript"]
    end
    
    subgraph "ConversationStore"
        UTStream["User Transcript<br/>Stream"]
        BTStream["Bot Transcript<br/>Stream"]
    end
    
    subgraph "Components"
        TOLocal["TranscriptOverlay<br/>participant='local'"]
        TORemote["TranscriptOverlay<br/>participant='remote'"]
    end
    
    UT --> UTStream
    BT --> BTStream
    
    UTStream --> TOLocal
    BTStream --> TORemote
```

**Sources**: [CHANGELOG.md:48-56]()

---

## Version History

- **v0.3.0**: Added configurable animation durations (`inDuration`, `outDuration`, `displayDuration` props)
- Initial release: Component introduced with fixed animation timings

**Sources**: [CHANGELOG.md:48]()

---

# Page: Message Display Components

# Message Display Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/MessageContainer.tsx](package/src/components/elements/MessageContainer.tsx)
- [package/src/components/elements/MessageContent.tsx](package/src/components/elements/MessageContent.tsx)
- [package/src/components/elements/MessageRole.tsx](package/src/components/elements/MessageRole.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/elements/index.ts](package/src/components/elements/index.ts)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)

</details>



## Purpose and Scope

This document describes the low-level components used to render individual messages within conversation interfaces. These components (`MessageContainer`, `MessageContent`, and `MessageRole`) provide the building blocks for displaying message history with role labels, content, timestamps, and thinking indicators. They are primarily consumed by the `Conversation` component (see [Conversation](#4.4.1)) but can also be used directly for custom message display implementations.

For text input functionality, see [TextInput](#4.4.2). For real-time transcription overlays, see [TranscriptOverlay](#4.4.3).

**Sources:** [package/src/components/elements/MessageContainer.tsx](), [package/src/components/elements/MessageContent.tsx](), [package/src/components/elements/MessageRole.tsx]()

---

## Component Architecture

The message display system consists of three hierarchical components that work together to render a complete message. `MessageContainer` is the top-level component that orchestrates the display, while `MessageRole` and `MessageContent` handle specific rendering responsibilities.

### Component Hierarchy

```mermaid
graph TB
    Conversation["Conversation Component<br/>(from 4.4.1)"]
    
    MessageContainer["MessageContainer<br/>package/src/components/elements/MessageContainer.tsx"]
    MessageRole["MessageRole<br/>package/src/components/elements/MessageRole.tsx"]
    MessageContent["MessageContent<br/>package/src/components/elements/MessageContent.tsx"]
    Thinking["Thinking Component<br/>package/src/components/elements/Thinking.tsx"]
    
    ConversationMessage["ConversationMessage<br/>(from @/types/conversation)"]
    ConversationMessagePart["ConversationMessagePart<br/>(part.text, part.final, part.createdAt)"]
    
    Conversation -->|"maps messages.map((message, index) =>"| MessageContainer
    MessageContainer -->|receives| ConversationMessage
    MessageContainer -->|renders| MessageRole
    MessageContainer -->|renders| MessageContent
    
    MessageRole -->|displays| RoleLabel["Role Label<br/>(user/assistant/system)"]
    MessageContent -->|iterates| ConversationMessagePart
    MessageContent -->|conditionally renders| Thinking
    MessageContent -->|renders| Timestamp["Timestamp<br/>(createdAt)"]
    
    ConversationMessage -.->|contains array of| ConversationMessagePart
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-200](), [package/src/components/elements/MessageContainer.tsx]()

### Data Flow

```mermaid
sequenceDiagram
    participant Store as ConversationStore
    participant Conv as Conversation
    participant MC as MessageContainer
    participant MR as MessageRole
    participant MCont as MessageContent
    participant Think as Thinking
    
    Store->>Conv: messages[]
    Conv->>Conv: messages.map((message, index) => ...)
    
    loop For each message
        Conv->>MC: Render with message, labels, classNames
        MC->>MR: Render with role, assistantLabel, clientLabel, systemLabel
        MR-->>MC: Role label element
        MC->>MCont: Render with message.parts[], classNames
        MCont->>MCont: Iterate message.parts
        
        alt parts.length === 0 OR all parts empty
            MCont->>Think: Render thinking indicator
            Think-->>MCont: Thinking animation
        else parts have content
            MCont-->>MCont: Render text parts
        end
        
        MCont->>MCont: Render timestamp from message.createdAt
        MCont-->>MC: Content element
        MC-->>Conv: Complete message element
    end
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-200](), [package/src/components/elements/MessageContainer.tsx:60-79](), [package/src/components/elements/MessageContent.tsx:33-61]()

---

## MessageContainer

`MessageContainer` serves as the wrapper component that combines role display and message content into a single message element. It accepts a `ConversationMessage` object and delegates rendering to `MessageRole` and `MessageContent`.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `message` | `ConversationMessage` | Yes | - | The message object containing role, parts, and metadata |
| `assistantLabel` | `string` | No | `"assistant"` | Custom label for assistant role |
| `clientLabel` | `string` | No | `"user"` | Custom label for user role |
| `systemLabel` | `string` | No | `"system"` | Custom label for system role |
| `classNames` | `object` | No | `{}` | CSS class overrides for styling |
| `classNames.container` | `string` | No | - | Classes for the container wrapper |
| `classNames.messageContent` | `string` | No | - | Classes passed to MessageContent |
| `classNames.role` | `string` | No | - | Classes passed to MessageRole |
| `classNames.thinking` | `string` | No | - | Classes for thinking indicator |
| `classNames.time` | `string` | No | - | Classes for timestamp display |

**Sources:** [package/src/components/elements/MessageContainer.tsx:6-51]()

### Implementation Structure

The component renders a flexbox container with vertical layout (`flex flex-col gap-2`) that stacks the role label above the content:

```mermaid
graph TB
    Container["div.flex.flex-col.gap-2<br/>(classNames.container)"]
    Role["MessageRole<br/>(role, labels, classNames.role)"]
    Content["MessageContent<br/>(message, classNames)"]
    
    Container --> Role
    Container --> Content
```

**Sources:** [package/src/components/elements/MessageContainer.tsx:60-79]()

### Usage Context

`MessageContainer` is invoked by the `Conversation` component when mapping over the messages array:

```
messages.map((message, index) => (
  <MessageContainer
    key={index}
    message={message}
    assistantLabel={assistantLabel}
    clientLabel={clientLabel}
    systemLabel={systemLabel}
    classNames={{...}}
  />
))
```

**Sources:** [package/src/components/elements/Conversation.tsx:186-201]()

---

## MessageContent

`MessageContent` handles the rendering of message text parts, manages the thinking indicator for empty or pending messages, and displays timestamps. It processes the `message.parts` array to render text content and shows visual feedback when the bot is processing a response.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `message` | `ConversationMessage` | Yes | - | Message object with parts and createdAt |
| `classNames` | `object` | No | `{}` | CSS class overrides |
| `classNames.messageContent` | `string` | No | - | Classes for content wrapper |
| `classNames.thinking` | `string` | No | - | Classes for thinking indicator |
| `classNames.time` | `string` | No | - | Classes for timestamp |

**Sources:** [package/src/components/elements/MessageContent.tsx:9-31]()

### Message Parts Processing

The component iterates over `message.parts` array where each part contains:
- `text`: The text content (string)
- `final`: Whether this part is complete
- `createdAt`: Timestamp for the part

The rendering logic checks if consecutive parts are both text to insert spacing:

```
parts.map((part, idx) => {
  const nextPart = parts?.[idx + 1] ?? null;
  const isText = typeof part.text === "string";
  const nextIsText = nextPart && typeof nextPart.text === "string";
  return (
    <Fragment key={idx}>
      {isText ? part.text : part.text}
      {isText && nextIsText ? " " : null}
    </Fragment>
  );
})
```

**Sources:** [package/src/components/elements/MessageContent.tsx:37-47]()

### Thinking Indicator Logic

A thinking indicator appears when:
1. The parts array is empty (`parts.length === 0`), OR
2. All parts have empty text content

This provides visual feedback that the bot is processing a response:

```
{parts.length === 0 || parts.every(part => typeof part.text === "string" && part.text.trim() === "") ? (
  <Thinking className={classNames.thinking} />
) : null}
```

**Sources:** [package/src/components/elements/MessageContent.tsx:48-53]()

### Timestamp Display

The component displays a formatted timestamp using the message's `createdAt` field with `toLocaleTimeString()`:

```
<div className={cn("self-end text-xs text-gray-500 mb-1", classNames.time)}>
  {new Date(message.createdAt).toLocaleTimeString()}
</div>
```

The timestamp is positioned at the bottom-right of the message content using `self-end` alignment.

**Sources:** [package/src/components/elements/MessageContent.tsx:54-58]()

---

## MessageRole

`MessageRole` displays the role label (user, assistant, or system) for each message with customizable text and styling. It maps role identifiers to display labels and applies role-specific CSS classes.

### Props Interface

| Prop | Type | Required | Default | Description |
|------|------|----------|---------|-------------|
| `role` | `"user" \| "assistant" \| "system"` | Yes | - | The message role to display |
| `assistantLabel` | `string` | No | `"assistant"` | Display label for assistant role |
| `clientLabel` | `string` | No | `"user"` | Display label for user role |
| `systemLabel` | `string` | No | `"system"` | Display label for system role |
| `className` | `string` | No | - | Additional CSS classes |

**Sources:** [package/src/components/elements/MessageRole.tsx:4-28]()

### Role Label Mapping

The component uses a memoized map to convert role identifiers to display labels:

```typescript
const roleLabelMap = useMemo(
  () => ({
    user: clientLabel,
    assistant: assistantLabel,
    system: systemLabel,
  }),
  [assistantLabel, clientLabel, systemLabel]
);
```

This allows customization of role labels without changing the underlying role identifiers in the message data structure.

**Sources:** [package/src/components/elements/MessageRole.tsx:51-58]()

### Role-Based Styling

The component applies conditional CSS classes based on the role type:

| Role | CSS Class | Purpose |
|------|-----------|---------|
| `user` | `text-client` | Client/user message color |
| `assistant` | `text-agent` | Assistant/bot message color |
| `system` | `text-subtle` | System message color (de-emphasized) |

Base styles include `font-semibold font-mono text-xs leading-6 w-max` to create a compact, monospace label.

**Sources:** [package/src/components/elements/MessageRole.tsx:60-74]()

---

## Integration with Conversation Component

The message display components are integrated into the `Conversation` component through a mapping operation over the messages array. This section describes the data flow and rendering process.

### Message Rendering Flow

```mermaid
graph LR
    Store["conversationStore.messages[]"]
    Hook["usePipecatConversation({textMode})"]
    Conv["Conversation Component"]
    Map["messages.map((message, index) => ...)"]
    MC["MessageContainer"]
    
    Store -->|Zustand state| Hook
    Hook -->|returns {messages}| Conv
    Conv -->|iterates| Map
    Map -->|for each message| MC
    
    MC -->|props: message, labels, classNames| Render["Rendered Message DOM"]
```

**Sources:** [package/src/components/elements/Conversation.tsx:133](), [package/src/components/elements/Conversation.tsx:186-201]()

### Props Propagation

The `Conversation` component accepts label customization props and class names, which it forwards to each `MessageContainer` instance:

| Conversation Prop | MessageContainer Prop | MessageRole/MessageContent |
|-------------------|----------------------|---------------------------|
| `assistantLabel` | `assistantLabel` | Passed to `MessageRole` |
| `clientLabel` | `clientLabel` | Passed to `MessageRole` |
| `systemLabel` | `systemLabel` | Passed to `MessageRole` |
| `classNames.message` | `classNames.container` | Container styling |
| `classNames.messageContent` | `classNames.messageContent` | Passed to `MessageContent` |
| `classNames.role` | `classNames.role` | Passed to `MessageRole` |
| `classNames.thinking` | `classNames.thinking` | Passed to `MessageContent` |
| `classNames.time` | `classNames.time` | Passed to `MessageContent` |

**Sources:** [package/src/components/elements/Conversation.tsx:12-62](), [package/src/components/elements/Conversation.tsx:186-201]()

### Export Structure

All message display components are exported from the elements index:

```typescript
export * from "./MessageContainer";
export * from "./MessageContent";
export * from "./MessageRole";
```

This allows consumers to import them individually for custom implementations:

```typescript
import { MessageContainer, MessageContent, MessageRole } from "@pipecat-ai/voice-ui-kit";
```

**Sources:** [package/src/components/elements/index.ts:10-12]()

---

# Page: Panel Components

# Panel Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/elements/UserScreenControl.tsx](package/src/components/elements/UserScreenControl.tsx)
- [package/src/components/elements/UserVideoControl.tsx](package/src/components/elements/UserVideoControl.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/components/panels/InfoPanel.tsx](package/src/components/panels/InfoPanel.tsx)
- [package/src/templates/Console/index.tsx](package/src/templates/Console/index.tsx)

</details>



Panel components provide the main organizational structure for displaying different types of information and controls within voice AI applications. These components serve as containers that group related functionality into cohesive interface sections, each designed for specific aspects of voice interaction management.

This document covers the three core panel components: `ConversationPanel`, `InfoPanel`, and `EventsPanel`. For information about the overall template structure that orchestrates these panels, see [ConsoleTemplate](#4.1). For details about the media device components used within panels, see [Media Device Components](#4.3).

## Panel Architecture Overview

The panel system follows a consistent architectural pattern where each panel component acts as a container for related functionality. All panels inherit from a shared set of UI primitives and integrate with the RTVI client system for real-time voice interaction.

**Panel Component Hierarchy**

```mermaid
graph TD
    subgraph "Panel UI Primitives"
        Panel["Panel"]
        PanelHeader["PanelHeader"]
        PanelContent["PanelContent"]
        PanelTitle["PanelTitle"]
    end
    
    subgraph "Panel Components"
        ConversationPanel["ConversationPanel"]
        InfoPanel["InfoPanel"]
        EventsPanel["EventsPanel"]
    end
    
    subgraph "Child Elements"
        Conversation["Conversation"]
        Metrics["Metrics"]
        ClientStatus["ClientStatus"]
        UserAudio["UserAudio"]
        UserVideo["UserVideo"]
        AudioOutput["AudioOutput"]
        SessionInfo["SessionInfo"]
    end
    
    subgraph "UI Components"
        Tabs["Tabs"]
        TabsList["TabsList"]
        TabsContent["TabsContent"]
        Input["Input"]
    end
    
    Panel --> ConversationPanel
    Panel --> InfoPanel
    Panel --> EventsPanel
    
    PanelHeader --> ConversationPanel
    PanelHeader --> InfoPanel
    PanelHeader --> EventsPanel
    
    PanelContent --> ConversationPanel
    PanelContent --> InfoPanel
    PanelContent --> EventsPanel
    
    ConversationPanel --> Conversation
    ConversationPanel --> Metrics
    ConversationPanel --> Tabs
    
    InfoPanel --> ClientStatus
    InfoPanel --> UserAudio
    InfoPanel --> UserVideo
    InfoPanel --> AudioOutput
    InfoPanel --> SessionInfo
    
    EventsPanel --> Input
    
    Tabs --> TabsList
    Tabs --> TabsContent
```

Sources: [src/components/panels/ConversationPanel.tsx:1-56](), [src/components/panels/InfoPanel.tsx:1-57](), [src/components/panels/EventsPanel.tsx:1-273]()

## ConversationPanel

The `ConversationPanel` component provides a tabbed interface for displaying conversation history and performance metrics. It uses the `Tabs` component to switch between different views of voice interaction data.

**Component Structure**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `noConversation` | `boolean` | `false` | Hides the conversation tab |
| `noMetrics` | `boolean` | `false` | Hides the metrics tab |

**ConversationPanel Implementation Flow**

```mermaid
graph TD
    ConversationPanel[ConversationPanel] --> DefaultValue{"noConversation ? 'metrics' : 'conversation'"}
    DefaultValue --> Tabs[Tabs]
    
    Tabs --> Panel[Panel]
    Panel --> PanelHeader[PanelHeader]
    Panel --> PanelContent[PanelContent]
    
    PanelHeader --> TabsList[TabsList]
    TabsList --> ConversationTrigger["TabsTrigger: 'conversation'"]
    TabsList --> MetricsTrigger["TabsTrigger: 'metrics'"]
    
    ConversationTrigger --> MessagesSquareIcon[MessagesSquareIcon]
    MetricsTrigger --> LineChartIcon[LineChartIcon]
    
    PanelContent --> ConversationTabContent["TabsContent: 'conversation'"]
    PanelContent --> MetricsTabContent["TabsContent: 'metrics'"]
    
    ConversationTabContent --> Conversation[Conversation]
    MetricsTabContent --> Metrics[Metrics]
```

The component automatically selects the appropriate default tab based on the `noConversation` prop. When conversation is disabled, it defaults to the metrics tab [src/components/panels/ConversationPanel.tsx:16]().

Sources: [src/components/panels/ConversationPanel.tsx:12-55]()

## InfoPanel

The `InfoPanel` component displays status information, device controls, and session details. It organizes content into three distinct sections with conditional rendering based on device availability.

**Component Structure**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `noAudioOutput` | `boolean` | `false` | Hides audio output device controls |
| `noUserAudio` | `boolean` | `false` | Hides user audio device controls |
| `noUserVideo` | `boolean` | `false` | Hides user video device controls |
| `participantId` | `string` | `undefined` | Participant identifier for session info |
| `sessionId` | `string` | `undefined` | Session identifier for session info |

**InfoPanel Section Organization**

```mermaid
graph TD
    InfoPanel[InfoPanel] --> StatusSection["Status Section"]
    InfoPanel --> DevicesSection["Devices Section"]
    InfoPanel --> SessionSection["Session Section"]
    
    StatusSection --> StatusHeader["PanelHeader: 'Status'"]
    StatusSection --> StatusContent["PanelContent"]
    StatusContent --> ClientStatus[ClientStatus]
    
    DevicesSection --> DevicesHeader["PanelHeader: 'Devices'"]
    DevicesSection --> DevicesContent["PanelContent"]
    DevicesContent --> UserAudio[UserAudio]
    DevicesContent --> UserVideo[UserVideo]
    DevicesContent --> AudioOutput[AudioOutput]
    
    SessionSection --> SessionHeader["PanelHeader: 'Session'"]
    SessionSection --> SessionContent["PanelContent"]
    SessionContent --> SessionInfo[SessionInfo]
    
    DevicesSection --> NoDevicesCheck{"noAudioOutput && noUserAudio && noUserVideo"}
    NoDevicesCheck -->|true| HideDevices["Hide Devices Section"]
    NoDevicesCheck -->|false| ShowDevices["Show Devices Section"]
```

The devices section is conditionally rendered only when at least one device component is enabled [src/components/panels/InfoPanel.tsx:28-37]().

Sources: [src/components/panels/InfoPanel.tsx:21-56]()

## EventsPanel

The `EventsPanel` component provides real-time monitoring of RTVI client events with filtering capabilities. It automatically subscribes to various RTVI events and displays them in a chronological list with timestamps.

**Component Structure**

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `collapsed` | `boolean` | `false` | Shows collapsed view with header only |

**RTVI Event Integration**

```mermaid
graph TD
    EventsPanel[EventsPanel] --> RTVIClient[useRTVIClient]
    EventsPanel --> TransportState[useRTVIClientTransportState]
    
    subgraph "Event Handlers"
        BotConnected[useRTVIClientEvent BotConnected]
        BotDisconnected[useRTVIClientEvent BotDisconnected]
        BotReady[useRTVIClientEvent BotReady]
        BotStartedSpeaking[useRTVIClientEvent BotStartedSpeaking]
        BotStoppedSpeaking[useRTVIClientEvent BotStoppedSpeaking]
        Connected[useRTVIClientEvent Connected]
        Disconnected[useRTVIClientEvent Disconnected]
        Error[useRTVIClientEvent Error]
        ParticipantConnected[useRTVIClientEvent ParticipantConnected]
        ParticipantLeft[useRTVIClientEvent ParticipantLeft]
        ServerMessage[useRTVIClientEvent ServerMessage]
        TrackStarted[useRTVIClientEvent TrackStarted]
        TrackStopped[useRTVIClientEvent TrackStopped]
        UserStartedSpeaking[useRTVIClientEvent UserStartedSpeaking]
        UserStoppedSpeaking[useRTVIClientEvent UserStoppedSpeaking]
    end
    
    subgraph "Event Processing"
        AddEvent[addEvent callback]
        EventsState[events state array]
        FilteredEvents[filteredEvents]
    end
    
    BotConnected --> AddEvent
    BotDisconnected --> AddEvent
    BotReady --> AddEvent
    BotStartedSpeaking --> AddEvent
    BotStoppedSpeaking --> AddEvent
    Connected --> AddEvent
    Disconnected --> AddEvent
    Error --> AddEvent
    ParticipantConnected --> AddEvent
    ParticipantLeft --> AddEvent
    ServerMessage --> AddEvent
    TrackStarted --> AddEvent
    TrackStopped --> AddEvent
    UserStartedSpeaking --> AddEvent
    UserStoppedSpeaking --> AddEvent
    
    AddEvent --> EventsState
    EventsState --> FilteredEvents
    
    subgraph "UI Components"
        FilterInput[Input filter]
        EventGrid["Grid display"]
        AutoScroll[Auto-scroll behavior]
    end
    
    FilteredEvents --> EventGrid
    FilterInput --> FilteredEvents
    EventsState --> AutoScroll
```

**Event Data Structure**

Each event is stored with the following structure:

```typescript
interface EventData {
  event: RTVIEvent | string;
  message: string;
  time: string;
}
```

The component maintains scroll position awareness and automatically scrolls to show new events when the user is already at the bottom [src/components/panels/EventsPanel.tsx:32-45]().

**Event Filtering**

The panel includes a filter input that searches both event names and messages using case-insensitive matching [src/components/panels/EventsPanel.tsx:218-223]().

Sources: [src/components/panels/EventsPanel.tsx:28-273]()

## Shared Panel UI Primitives

All panel components utilize a common set of UI primitives imported from `@/components/ui/panel`:

| Component | Purpose |
|-----------|---------|
| `Panel` | Base container with consistent styling |
| `PanelHeader` | Header section with title and controls |
| `PanelContent` | Scrollable content area |
| `PanelTitle` | Standardized title formatting |

These primitives ensure visual consistency across all panel implementations and provide responsive behavior for different screen sizes.

**Responsive Panel Behavior**

```mermaid
graph TD
    Panel[Panel] --> ResponsiveStyles["max-sm:border-none"]
    ConversationPanel --> ResponsiveStyles
    
    EventsPanel --> CollapsedState{"collapsed prop"}
    CollapsedState -->|true| CollapsedStyles["bg-secondary opacity-50"]
    CollapsedState -->|false| NormalStyles["bg-secondary/20"]
    
    InfoPanel --> OverflowHandling["overflow-y-auto overflow-x-hidden"]
```

Sources: [src/components/panels/ConversationPanel.tsx:3](), [src/components/panels/InfoPanel.tsx:7-11](), [src/components/panels/EventsPanel.tsx:3-7]()

---

# Page: Visualizers

# Visualizers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [package/src/visualizers/VoiceVisualizer/index.tsx](package/src/visualizers/VoiceVisualizer/index.tsx)

</details>



This document provides an overview of the audio visualization components in the Voice UI Kit. The visualizers system enables real-time visual feedback for voice interactions through canvas-based and WebGL-powered rendering techniques.

The Voice UI Kit provides two main visualizer components: `VoiceVisualizer` (canvas-based, included in main bundle) and `PlasmaVisualizer` (WebGL-based, separate import). These components integrate with the Pipecat SDK to visualize audio streams during voice interactions.

For detailed documentation of each visualizer, see [VoiceVisualizer](#4.6.1) and [PlasmaVisualizer](#4.6.2).

## System Architecture

The visualizers system is organized to optimize bundle size and manage dependencies efficiently:

```mermaid
graph TB
    subgraph "Visualizer Components"
        VV["VoiceVisualizer"]
        PV["PlasmaVisualizer"]
    end
    
    subgraph "Rendering Technologies"
        Canvas["HTML5 Canvas"]
        WebAudio["Web Audio API"]
        WebGL["WebGL / Three.js"]
    end
    
    subgraph "Pipecat Integration"
        Hook["usePipecatClientMediaTrack"]
        MediaTrack["MediaStreamTrack"]
    end
    
    subgraph "Export Bundles"
        MainBundle["@pipecat-ai/voice-ui-kit"]
        WebGLBundle["@pipecat-ai/voice-ui-kit/webgl"]
    end
    
    VV --> Canvas
    VV --> WebAudio
    VV --> Hook
    
    PV --> WebGL
    PV --> Hook
    
    Hook --> MediaTrack
    
    VV --> MainBundle
    PV --> WebGLBundle
```

**Visualizer System Architecture**

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:1-24](), [examples/02-components/src/app/components/App.tsx:10]()
</thinking>

## Visualizer Types

The Voice UI Kit provides two distinct visualizers optimized for different use cases:

| Visualizer | Technology | Bundle | Use Case |
|------------|-----------|--------|----------|
| `VoiceVisualizer` | Canvas + Web Audio API | Main bundle | Real-time audio spectrum with customizable bars |
| `PlasmaVisualizer` | WebGL | Separate webgl bundle | Advanced visual effects and ambient backgrounds |

**VoiceVisualizer** uses HTML5 Canvas and the Web Audio API to render real-time frequency spectrum data as animated bars. It provides extensive customization options for bar appearance, peaks, colors, and layout. This component is included in the main package bundle.

**PlasmaVisualizer** uses WebGL for GPU-accelerated rendering of animated plasma effects. It is exported separately to avoid bundling WebGL dependencies for applications that don't need advanced visual effects.

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:1-454](), [examples/02-components/src/app/components/App.tsx:10]()
</old_str>
<new_str>
# Visualizers

This document provides an overview of the audio visualization components in the Voice UI Kit. The visualizers system enables real-time visual feedback for voice interactions through canvas-based and WebGL-powered rendering techniques.

The Voice UI Kit provides two main visualizer components: `VoiceVisualizer` (canvas-based, included in main bundle) and `PlasmaVisualizer` (WebGL-based, separate import). These components integrate with the Pipecat SDK to visualize audio streams during voice interactions.

For detailed documentation of each visualizer, see [VoiceVisualizer](#4.6.1) and [PlasmaVisualizer](#4.6.2).

## System Architecture

The visualizers system is organized to optimize bundle size and manage dependencies efficiently:

```mermaid
graph TB
    subgraph "Visualizer Components"
        VV["VoiceVisualizer"]
        PV["PlasmaVisualizer"]
    end
    
    subgraph "Rendering Technologies"
        Canvas["HTML5 Canvas"]
        WebAudio["Web Audio API"]
        WebGL["WebGL"]
    end
    
    subgraph "Pipecat Integration"
        Hook["usePipecatClientMediaTrack"]
        MediaTrack["MediaStreamTrack"]
    end
    
    subgraph "Export Bundles"
        MainBundle["@pipecat-ai/voice-ui-kit"]
        WebGLBundle["@pipecat-ai/voice-ui-kit/webgl"]
    end
    
    VV --> Canvas
    VV --> WebAudio
    VV --> Hook
    
    PV --> WebGL
    PV --> Hook
    
    Hook --> MediaTrack
    
    VV --> MainBundle
    PV --> WebGLBundle
```

**Visualizer System Architecture**

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:1-24](), [examples/02-components/src/app/components/App.tsx:10]()

## Visualizer Types

The Voice UI Kit provides two distinct visualizers optimized for different use cases:

| Visualizer | Technology | Bundle | Use Case |
|------------|-----------|--------|----------|
| `VoiceVisualizer` | Canvas + Web Audio API | Main bundle | Real-time audio spectrum with customizable bars |
| `PlasmaVisualizer` | WebGL | Separate webgl bundle | Advanced visual effects and ambient backgrounds |

**VoiceVisualizer** uses HTML5 Canvas and the Web Audio API to render real-time frequency spectrum data as animated bars. It provides extensive customization options for bar appearance, peaks, colors, and layout. This component is included in the main package bundle.

**PlasmaVisualizer** uses WebGL for GPU-accelerated rendering of animated plasma effects. It is exported separately to avoid bundling WebGL dependencies for applications that don't need advanced visual effects.

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:1-454](), [examples/02-components/src/app/components/App.tsx:10]()

## Data Flow and Audio Processing

Both visualizers follow a similar data flow pattern, connecting to audio streams through the Pipecat SDK:

```mermaid
sequenceDiagram
    participant Component as "VoiceVisualizer / PlasmaVisualizer"
    participant Hook as "usePipecatClientMediaTrack"
    participant Client as "PipecatClient"
    participant Track as "MediaStreamTrack"
    participant Audio as "Web Audio API / WebGL"
    participant Canvas as "Canvas / WebGL Context"
    
    Component->>Hook: Request audio track (participantType)
    Hook->>Client: Get media track
    Client-->>Hook: MediaStreamTrack
    Hook-->>Component: Return track
    
    Component->>Audio: Create AudioContext/analyser
    Audio->>Track: Connect to MediaStream
    
    loop Animation Frame
        Audio->>Audio: Get frequency data
        Audio->>Canvas: Render visualization
        Canvas-->>Component: Display update
    end
```

**Audio Visualization Data Flow**

The `VoiceVisualizer` uses the Web Audio API's `AnalyserNode` to extract frequency data from the audio stream, then renders this data as animated bars on an HTML5 canvas. The component implements a Mel scale frequency distribution for perceptually uniform bar spacing.

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:72-75](), [package/src/visualizers/VoiceVisualizer/index.tsx:104-114](), [package/src/visualizers/VoiceVisualizer/index.tsx:119-153]()

## VoiceVisualizer Features

The `VoiceVisualizer` component provides extensive customization options:

| Feature Category | Options | Purpose |
|-----------------|---------|---------|
| **Bar Configuration** | `barCount`, `barWidth`, `barGap`, `barMaxHeight`, `barLineCap`, `barOrigin` | Control bar appearance and layout |
| **Color Customization** | `barColor`, `backgroundColor`, `peakLineColor` | Visual theming with CSS variable support |
| **Peak Lines** | `noPeaks`, `peakLineSpeed`, `peakLineThickness`, `peakOffset`, `peakFadeSpeed` | Animated peak indicators |
| **Frequency Distribution** | Mel scale algorithm | Perceptually uniform frequency bands |

The component supports CSS variables and `currentColor` for theming integration, allowing colors to adapt to the application's theme system.

Sources: [package/src/visualizers/VoiceVisualizer/index.tsx:7-24](), [package/src/visualizers/VoiceVisualizer/index.tsx:49-70]()

## Export Structure

The visualizers use a dual-export strategy to optimize bundle size and manage dependencies:

```mermaid
graph LR
    subgraph "Package Exports"
        MainIndex["./index"]
        WebGLIndex["./webgl"]
        StylesExport["./styles"]
    end
    
    subgraph "Built Outputs"
        IndexMJS["dist/index.mjs"]
        IndexCJS["dist/index.cjs"]
        IndexDTS["dist/index.d.ts"]
        WebGLMJS["dist/webgl.mjs"]
        WebGLCJS["dist/webgl.cjs"]
        WebGLDTS["dist/webgl.d.ts"]
        StylesCSS["dist/voice-ui-kit.css"]
    end
    
    subgraph "Import Patterns"
        StandardImport["import { CircularWaveform } from '@pipecat-ai/voice-ui-kit'"]
        WebGLImport["import { WebGLVisualizer } from '@pipecat-ai/voice-ui-kit/webgl'"]
        StylesImport["import '@pipecat-ai/voice-ui-kit/styles'"]
    end
    
    MainIndex --> IndexMJS
    MainIndex --> IndexCJS
    MainIndex --> IndexDTS
    
    WebGLIndex --> WebGLMJS
    WebGLIndex --> WebGLCJS
    WebGLIndex --> WebGLDTS
    
    StylesExport --> StylesCSS
    
    StandardImport --> MainIndex
    WebGLImport --> WebGLIndex
    StylesImport --> StylesExport
```

**Package Export Configuration**
Sources: [package.json:8-21]()

## Integration with UI Components

Visualizers integrate with the broader component system through standardized interfaces:

```mermaid
graph TB
    subgraph "Template Integration"
        ConsoleTemplate["ConsoleTemplate"]
    end
    
    subgraph "Panel Integration"
        InfoPanel["InfoPanel"]
        ConversationPanel["ConversationPanel"]
        EventsPanel["EventsPanel"]
    end
    
    subgraph "Data Flow"
        RTVIHooks["RTVI React Hooks"]
        AudioAPI["Web Audio API"]
        DeviceState["Device State"]
    end
    
    subgraph "Visualizer Components"
        CoreVisualizers["Core Visualizers"]
        WebGLVisualizers["WebGL Visualizers"]
    end
    
    ConsoleTemplate --> InfoPanel
    ConsoleTemplate --> ConversationPanel
    ConsoleTemplate --> EventsPanel
    
    InfoPanel --> CoreVisualizers
    ConversationPanel --> CoreVisualizers
    EventsPanel --> WebGLVisualizers
    
    RTVIHooks --> CoreVisualizers
    AudioAPI --> CoreVisualizers
    DeviceState --> WebGLVisualizers
    
    style CoreVisualizers fill:#e8f4fd
    style WebGLVisualizers fill:#f0f0f0
```

**Visualizer Integration Patterns**
Sources: [package.json:42-47]()

## Development Considerations

### Bundle Size Optimization

The dual-export strategy ensures that applications only include the visualizers they need:

- **Standard visualizers**: Included in main bundle with Chart.js dependencies
- **WebGL visualizers**: Separate import with optional Three.js dependency
- **Fallback handling**: Applications can conditionally load WebGL features

### Peer Dependency Management

Three.js is marked as optional to prevent installation failures:

```typescript
// Applications can check for Three.js availability
const hasWebGL = typeof window !== 'undefined' && 
                  window.WebGLRenderingContext &&
                  // Check if Three.js is available
```

Sources: [package.json:32-35]()

---

# Page: VoiceVisualizer

# VoiceVisualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/meta.json](docs/content/docs/meta.json)
- [package/package.json](package/package.json)
- [package/src/visualizers/VoiceVisualizer/index.tsx](package/src/visualizers/VoiceVisualizer/index.tsx)

</details>



## Purpose and Scope

The `VoiceVisualizer` component provides real-time audio spectrum visualization for voice AI applications. It analyzes audio frequency data from Pipecat media tracks and renders animated bar graphs on an HTML5 canvas. The visualizer is designed to provide visual feedback during voice conversations, showing the spectral characteristics of either bot or user audio.

For WebGL-based advanced visualizations, see the PlasmaVisualizer component (page [4.6.2](#4.6.2)). For managing audio device input, see UserAudioControl (page [4.3.1](#4.3.1)).

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:1-455](), [CHANGELOG.md:50-56]()

## Component Overview

The `VoiceVisualizer` is a React functional component that combines Web Audio API analysis with canvas rendering. It connects to Pipecat SDK media tracks through the `usePipecatClientMediaTrack` hook and continuously analyzes audio frequencies to produce a smoothed, animated spectrum display.

```mermaid
graph TB
    subgraph "VoiceVisualizer Component"
        Props["Props<br/>(barCount, barColor, etc)"]
        Hook["usePipecatClientMediaTrack<br/>(audio, participantType)"]
        Track["MediaStreamTrack<br/>(audio)"]
        
        subgraph "Audio Analysis Pipeline"
            AudioContext["AudioContext"]
            MediaSource["createMediaStreamSource"]
            Analyser["AnalyserNode<br/>(fftSize: 1024)"]
            FreqData["Uint8Array<br/>frequencyData"]
        end
        
        subgraph "Rendering Pipeline"
            Bands["Frequency Bands<br/>(Mel scale distribution)"]
            Smoothing["Smoothing Logic<br/>(exponential smoothing)"]
            Peaks["Peak Tracking<br/>(optional)"]
            Canvas["Canvas 2D Context<br/>(2x scale factor)"]
        end
    end
    
    Props --> Hook
    Hook --> Track
    Track --> AudioContext
    AudioContext --> MediaSource
    MediaSource --> Analyser
    Analyser --> FreqData
    
    FreqData --> Bands
    Bands --> Smoothing
    Smoothing --> Peaks
    Peaks --> Canvas
    
    Props --> Bands
    Props --> Canvas
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:26-44](), [package/src/visualizers/VoiceVisualizer/index.tsx:72-75]()

## Integration with Pipecat SDK

The visualizer integrates with the Pipecat Client SDK through the `usePipecatClientMediaTrack` hook, which provides access to audio MediaStreamTracks for either the bot or user participant.

```mermaid
graph LR
    subgraph "Pipecat SDK"
        Client["PipecatClient"]
        MediaTracks["Media Tracks<br/>(bot/user audio)"]
    end
    
    subgraph "React Integration"
        Provider["PipecatClientProvider"]
        Hook["usePipecatClientMediaTrack"]
    end
    
    subgraph "VoiceVisualizer"
        Component["VoiceVisualizer"]
        PropParticipant["participantType prop<br/>('bot' | 'user')"]
        Track["MediaStreamTrack | null"]
    end
    
    Client --> MediaTracks
    Client --> Provider
    Provider --> Hook
    
    PropParticipant --> Hook
    Hook --> Track
    Track --> Component
    
    MediaTracks -.-> Hook
```

**Type Definition:**
```typescript
type ParticipantType = Parameters<typeof usePipecatClientMediaTrack>[1];
```

The `participantType` prop accepts values that determine which audio track to visualize. When the track is `null`, the visualizer displays an inactive state with static circles.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:3-5](), [package/src/visualizers/VoiceVisualizer/index.tsx:22](), [package/src/visualizers/VoiceVisualizer/index.tsx:72-75]()

## Frequency Analysis Algorithm

The visualizer uses the Web Audio API's `AnalyserNode` with a Mel scale-inspired frequency distribution to create perceptually uniform frequency bands across the audio spectrum.

```mermaid
graph TB
    subgraph "Frequency Band Creation"
        FFT["FFT Analysis<br/>(fftSize: 1024)"]
        FreqRange["Frequency Range<br/>minFreq: 80-200 Hz<br/>maxFreq: 10,000 Hz"]
        
        subgraph "Mel Scale Distribution"
            MelMin["melMin = 2595 * log10(1 + minFreq/700)"]
            MelMax["melMax = 2595 * log10(1 + maxFreq/700)"]
            MelStep["melStep = (melMax - melMin) / barCount"]
        end
        
        Bands["Frequency Bands<br/>(startFreq, endFreq, smoothValue)"]
    end
    
    subgraph "Per-Frame Analysis"
        GetData["analyser.getByteFrequencyData"]
        SliceData["Slice frequency bins<br/>per band"]
        Average["Average band values"]
        Smooth["Exponential smoothing<br/>(factor: 0.2)"]
        PeakTrack["Peak tracking<br/>(if enabled)"]
    end
    
    FFT --> FreqRange
    FreqRange --> MelMin
    FreqRange --> MelMax
    MelMin --> MelStep
    MelMax --> MelStep
    MelStep --> Bands
    
    Bands --> GetData
    GetData --> SliceData
    SliceData --> Average
    Average --> Smooth
    Smooth --> PeakTrack
```

**Key Implementation Details:**

| Aspect | Value | Location |
|--------|-------|----------|
| FFT Size | 1024 | [package/src/visualizers/VoiceVisualizer/index.tsx:110]() |
| Min Frequency | 80-200 Hz (adaptive) | [package/src/visualizers/VoiceVisualizer/index.tsx:121]() |
| Max Frequency | 10,000 Hz | [package/src/visualizers/VoiceVisualizer/index.tsx:122]() |
| Smoothing Factor | 0.2 | [package/src/visualizers/VoiceVisualizer/index.tsx:195]() |
| Fade Smoothing | 5x base factor | [package/src/visualizers/VoiceVisualizer/index.tsx:200]() |

The Mel scale approach places fewer bars in the very low frequency range and distributes them more uniformly across perceptually important frequencies, making the visualization more useful for voice analysis.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:110-160](), [package/src/visualizers/VoiceVisualizer/index.tsx:188-234]()

## Props Reference

The `VoiceVisualizer` component accepts extensive customization props organized into functional categories:

### Visual Styling Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `backgroundColor` | `string` | `"transparent"` | Canvas background color |
| `barColor` | `string` | `"black"` | Color for frequency bars (supports CSS vars, currentColor) |
| `className` | `string` | `undefined` | CSS class for the canvas element |

### Bar Configuration Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `barCount` | `number` | `5` | Number of frequency bars to display |
| `barWidth` | `number` | `30` | Width of each bar in pixels |
| `barGap` | `number` | `12` | Gap between bars in pixels |
| `barMaxHeight` | `number` | `120` | Maximum height of bars in pixels |
| `barLineCap` | `"round" \| "square"` | `"round"` | Cap style for bar ends |
| `barOrigin` | `"top" \| "bottom" \| "center"` | `"center"` | Origin point for bar growth |

### Peak Line Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `noPeaks` | `boolean` | `true` | Disable peak line rendering |
| `peakLineColor` | `string` | `"red"` | Color for peak indicator lines |
| `peakLineThickness` | `number` | `2` | Thickness of peak lines in pixels |
| `peakLineSpeed` | `number` | `0.2` | Speed at which peaks descend |
| `peakOffset` | `number` | `0` | Offset distance from bar tip |
| `peakFadeSpeed` | `number` | `0.02` | Speed at which peaks fade out |

### Required Props

| Prop | Type | Description |
|------|------|-------------|
| `participantType` | `ParticipantType` | Specifies which media track to visualize ("bot" or "user") |

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:7-24](), [package/src/visualizers/VoiceVisualizer/index.tsx:26-44]()

## Color Resolution System

The visualizer implements a flexible color resolution system that handles CSS variables, `currentColor` references, and standard color values.

```mermaid
graph TB
    ColorInput["Color Prop Value"]
    
    CheckType{"Color Type?"}
    
    CurrentColor["currentColor"]
    CSSVar["CSS Variable<br/>(starts with --)"]
    Standard["Standard Color<br/>(hex, rgb, named)"]
    
    ComputedStyle1["getComputedStyle<br/>(canvas element)"]
    ComputedStyle2["getComputedStyle<br/>(documentElement)"]
    
    ResolvedColor["Resolved Color String"]
    Fallback["Fallback: 'black'"]
    
    ColorInput --> CheckType
    CheckType -->|"currentColor"| CurrentColor
    CheckType -->|"starts with --"| CSSVar
    CheckType -->|"other"| Standard
    
    CurrentColor --> ComputedStyle1
    CSSVar --> ComputedStyle2
    Standard --> ResolvedColor
    
    ComputedStyle1 --> ResolvedColor
    ComputedStyle2 --> ResolvedColor
    
    ComputedStyle1 -.->|"if null"| Fallback
    ComputedStyle2 -.->|"if null"| Fallback
```

This system is particularly useful when integrating with themed applications, as colors can inherit from parent elements or CSS custom properties defined in theme files.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:49-70](), [CHANGELOG.md:56]()

## Canvas Rendering Pipeline

The rendering pipeline operates in a continuous `requestAnimationFrame` loop, updating the visualization approximately 60 times per second.

```mermaid
sequenceDiagram
    participant RAF as "requestAnimationFrame"
    participant Draw as "drawSpectrum()"
    participant Analyser as "AnalyserNode"
    participant Bands as "Frequency Bands"
    participant Canvas as "Canvas Context"
    
    RAF->>Draw: Call frame update
    Draw->>Analyser: getByteFrequencyData()
    Analyser-->>Draw: frequencyData array
    
    loop For each band
        Draw->>Bands: Calculate band value
        Bands-->>Draw: Average frequency
        Draw->>Bands: Apply smoothing
        Draw->>Bands: Update peak (if enabled)
    end
    
    Draw->>Canvas: clearRect()
    Draw->>Canvas: fillRect(background)
    
    loop For each band
        alt Band active
            Draw->>Canvas: Draw bar with strokeStyle
        else Band inactive
            Draw->>Canvas: Draw inactive circle
        end
        
        opt Peaks enabled
            Draw->>Canvas: Draw peak line
        end
    end
    
    Draw->>RAF: requestAnimationFrame(drawSpectrum)
```

**Key Rendering Features:**

1. **Retina Display Support**: Canvas uses a 2x scale factor for high-DPI displays [package/src/visualizers/VoiceVisualizer/index.tsx:85-96]()
2. **Inactive State**: Displays static circles when no audio is detected [package/src/visualizers/VoiceVisualizer/index.tsx:354-412]()
3. **Bar Origin Modes**: Supports top, bottom, and center-aligned growth patterns [package/src/visualizers/VoiceVisualizer/index.tsx:247-270]()
4. **Peak Visualization**: Optional animated peak indicators that follow and fade [package/src/visualizers/VoiceVisualizer/index.tsx:283-351]()

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:162-359](), [package/src/visualizers/VoiceVisualizer/index.tsx:361-412]()

## Peak Line System

When `noPeaks` is `false`, the visualizer tracks and renders peak indicator lines that follow the maximum amplitude reached by each frequency band.

```mermaid
stateDiagram-v2
    [*] --> RisingBar: Audio detected
    RisingBar --> PeakAtTop: Bar reaches maximum
    PeakAtTop --> Descending: Bar amplitude decreases
    Descending --> BarMatchesPeak: Peak catches up to bar
    BarMatchesPeak --> Fading: Bar amplitude near zero
    Fading --> [*]: Peak fully faded
    
    note right of PeakAtTop
        peakValue = smoothValue
        peakOpacity = 1
    end note
    
    note right of Descending
        peakValue decreases at
        peakLineSpeed * 5
    end note
    
    note right of Fading
        peakOpacity decreases at
        peakFadeSpeed when
        smoothValue <= 0.5
    end note
```

**Peak Calculation Logic:**

The peak position is calculated based on the `barOrigin` setting and adjusted to maintain a constant `peakOffset` from the visual bar tip, accounting for line cap extensions:

```typescript
// Visual tip offset due to lineCap (round/square extend by barWidth/2)
const capExtension = (barLineCap === "round" || barLineCap === "square") 
  ? barWidth / 2 
  : 0;

// Enforce constant offset from bar tip in outward direction
if (barOrigin === "top") {
  const desiredY = barTipY + peakOffset;
  peakY = Math.max(peakY, desiredY);
} else {
  const desiredY = barTipY - peakOffset;
  peakY = Math.min(peakY, desiredY);
}
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:210-234](), [package/src/visualizers/VoiceVisualizer/index.tsx:283-351](), [CHANGELOG.md:50]()

## Usage Examples

### Basic Usage with Bot Audio

```tsx
import { VoiceVisualizer } from "@pipecat-ai/voice-ui-kit";

function BotVisualization() {
  return (
    <VoiceVisualizer
      participantType="bot"
      barColor="currentColor"
      className="text-blue-500"
    />
  );
}
```

### Custom Styled Visualization with Peaks

```tsx
function StyledVisualizer() {
  return (
    <VoiceVisualizer
      participantType="user"
      barCount={20}
      barWidth={4}
      barGap={3}
      barMaxHeight={100}
      barOrigin="bottom"
      barColor="#3b82f6"
      noPeaks={false}
      peakLineColor="#ef4444"
      peakLineThickness={2}
      peakOffset={5}
      peakLineSpeed={0.3}
      peakFadeSpeed={0.05}
    />
  );
}
```

### Using CSS Variables for Theming

```tsx
function ThemedVisualizer() {
  return (
    <div style={{ 
      "--visualizer-bar": "#10b981",
      "--visualizer-peak": "#f59e0b" 
    }}>
      <VoiceVisualizer
        participantType="bot"
        barColor="--visualizer-bar"
        peakLineColor="--visualizer-peak"
        noPeaks={false}
      />
    </div>
  );
}
```

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:1-455]()

## Bar Origin Modes

The `barOrigin` prop controls how frequency bars grow on the canvas:

| Mode | Description | Y Coordinate Calculation |
|------|-------------|--------------------------|
| `"center"` | Bars grow from canvas center | `yTop = canvasHeight/2 - barHeight/2`<br/>`yBottom = canvasHeight/2 + barHeight/2` |
| `"top"` | Bars grow downward from top | `yTop = adjustedCircleRadius`<br/>`yBottom = yTop + barHeight` |
| `"bottom"` | Bars grow upward from bottom | `yBottom = canvasHeight - adjustedCircleRadius`<br/>`yTop = yBottom - barHeight` |

```mermaid
graph LR
    subgraph "Center Origin"
        C1["Canvas Center Line"]
        C2["Bar grows up and down"]
    end
    
    subgraph "Top Origin"
        T1["Canvas Top Edge"]
        T2["Bar grows downward"]
    end
    
    subgraph "Bottom Origin"
        B1["Canvas Bottom Edge"]
        B2["Bar grows upward"]
    end
```

The `adjustedCircleRadius` (calculated as `barWidth / 2`) ensures that bars and inactive circles maintain consistent visual alignment regardless of the origin mode.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:247-270](), [package/src/visualizers/VoiceVisualizer/index.tsx:394-406]()

## Performance Characteristics

The `VoiceVisualizer` component is optimized for real-time performance with several key implementation details:

### Resource Management

```mermaid
graph TB
    Mount["Component Mount"]
    Track["MediaStreamTrack available"]
    
    subgraph "Created Resources"
        AudioCtx["AudioContext"]
        Source["MediaStreamSource"]
        Analyser["AnalyserNode"]
        FreqArray["Uint8Array<br/>(frequency data)"]
        RAF["requestAnimationFrame loop"]
    end
    
    Unmount["Component Unmount"]
    Cleanup["Cleanup function"]
    
    Mount --> Track
    Track --> AudioCtx
    AudioCtx --> Source
    Source --> Analyser
    Analyser --> FreqArray
    FreqArray --> RAF
    
    Unmount --> Cleanup
    Cleanup --> CloseCtx["audioContext.close()"]
    Cleanup --> RemoveListener["window.removeEventListener"]
```

The component automatically cleans up all Web Audio API resources and event listeners when unmounted or when the track changes.

### Memory and CPU Considerations

| Aspect | Impact | Mitigation |
|--------|--------|-----------|
| Canvas Size | Higher `barMaxHeight` increases pixel count | Uses 2x scale factor only, CSS sizing handles display |
| Bar Count | More bars = more frequency analysis | Mel scale optimizes distribution for 5-20 bars |
| Animation Loop | Continuous RAF updates | Uses optimized canvas operations, minimal state updates |
| Smoothing | Reduces jitter but adds computation | Simple exponential moving average (O(1)) |

### React Optimization

The component is wrapped in `React.memo()` to prevent unnecessary re-renders, and uses `useRef` for color resolution to avoid prop dependency recalculation on every frame.

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:26](), [package/src/visualizers/VoiceVisualizer/index.tsx:419-422](), [package/src/visualizers/VoiceVisualizer/index.tsx:45-47]()

## Component Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Mounted: Component renders
    Mounted --> ResolveColors: Color resolution effect
    ResolveColors --> WaitForTrack: Track not available
    ResolveColors --> SetupAudio: Track available
    
    WaitForTrack --> SetupAudio: Track becomes available
    
    SetupAudio --> CreateContext: new AudioContext()
    CreateContext --> CreateSource: createMediaStreamSource()
    CreateSource --> CreateAnalyser: createAnalyser()
    CreateAnalyser --> ConnectNodes: source.connect(analyser)
    ConnectNodes --> StartLoop: requestAnimationFrame()
    
    StartLoop --> Rendering: drawSpectrum loop
    Rendering --> Rendering: Continuous updates
    
    Rendering --> Cleanup: Unmount or track change
    Cleanup --> CloseContext: audioContext.close()
    CloseContext --> [*]
```

**Effect Dependencies:**

The main rendering effect depends on all visual props to ensure updates when customization changes:
- `backgroundColor`, `barCount`, `barGap`, `barLineCap`, `barMaxHeight`, `barOrigin`, `barWidth`
- `track`, `barColor`, `noPeaks`, `peakLineSpeed`, `peakLineThickness`, `peakOffset`, `peakFadeSpeed`

**Sources:** [package/src/visualizers/VoiceVisualizer/index.tsx:77-438](), [package/src/visualizers/VoiceVisualizer/index.tsx:423-438]()

---

# Page: PlasmaVisualizer

# PlasmaVisualizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [package/package.json](package/package.json)

</details>



## Purpose and Scope

The `PlasmaVisualizer` component provides a WebGL-based audio visualization with advanced visual effects for voice AI applications. It renders an animated plasma-like visual effect that can respond to audio input. This component is part of the Voice UI Kit's visualizer system and offers a more sophisticated alternative to the canvas-based `VoiceVisualizer` (see [4.6.1](#4.6.1)).

This page covers the component's architecture, package structure, dependencies, and integration patterns. For basic audio visualization needs, refer to [VoiceVisualizer](#4.6.1). For overall visualizer concepts, see [Visualizers](#4.6).

---

## Architecture Overview

The `PlasmaVisualizer` is architecturally distinct from other Voice UI Kit components in several key ways:

**Sources:** [package/package.json:29-33](), [examples/02-components/src/app/components/App.tsx:10-11]()

### Separation from Main Package

```mermaid
graph TB
    subgraph "Package Structure"
        MainExport["Main Export<br/>@pipecat-ai/voice-ui-kit"]
        WebGLExport["WebGL Export<br/>@pipecat-ai/voice-ui-kit/webgl"]
        
        subgraph "Main Components"
            VoiceVis["VoiceVisualizer<br/>(Canvas-based)"]
            UI["UI Primitives"]
            Media["Media Controls"]
        end
        
        subgraph "WebGL Components"
            PlasmaVis["PlasmaVisualizer<br/>(WebGL-based)"]
        end
        
        MainExport --> VoiceVis
        MainExport --> UI
        MainExport --> Media
        
        WebGLExport --> PlasmaVis
    end
    
    subgraph "Dependencies"
        React["react"]
        Three["three.js"]
    end
    
    VoiceVis --> React
    PlasmaVis --> React
    PlasmaVis --> Three
    
    subgraph "Distribution"
        WebGLJS["dist/webgl.js"]
        WebGLCJS["dist/webgl.cjs"]
        WebGLTypes["dist/webgl.d.ts"]
    end
    
    WebGLExport --> WebGLJS
    WebGLExport --> WebGLCJS
    WebGLExport --> WebGLTypes
```

The `PlasmaVisualizer` is exported through a separate entry point (`/webgl`) to isolate the Three.js dependency, which is significantly larger than other package dependencies. This allows applications to tree-shake WebGL components if they are not needed.

**Sources:** [package/package.json:29-33]()

---

## Package Configuration

### Export Structure

The WebGL export is defined in the package manifest with separate module formats:

| Export Path | Module Type | File Location | TypeScript Types |
|-------------|-------------|---------------|------------------|
| `@pipecat-ai/voice-ui-kit/webgl` | ESM | `dist/webgl.js` | `dist/webgl.d.ts` |
| `@pipecat-ai/voice-ui-kit/webgl` | CommonJS | `dist/webgl.cjs` | `dist/webgl.d.ts` |

**Sources:** [package/package.json:29-33]()

### Dependency Requirements

The `PlasmaVisualizer` requires Three.js as a peer dependency:

```json
{
  "peerDependencies": {
    "three": ">=0.140.0"
  },
  "peerDependenciesMeta": {
    "three": {
      "optional": true
    }
  }
}
```

Three.js is marked as **optional** because:
- Not all applications need WebGL visualization
- The Three.js bundle size is substantial (~600KB)
- Applications using only `VoiceVisualizer` can avoid this dependency

**Sources:** [package/package.json:47-81]()

---

## Import and Usage Patterns

### Basic Import

```typescript
import { PlasmaVisualizer } from "@pipecat-ai/voice-ui-kit/webgl";
```

**Note:** This import path differs from standard Voice UI Kit components, which are imported from `@pipecat-ai/voice-ui-kit`.

**Sources:** [examples/02-components/src/app/components/App.tsx:10]()

### Integration Example

```mermaid
sequenceDiagram
    participant App as "Application Component"
    participant PAB as "PipecatAppBase"
    participant PCP as "PipecatClientProvider"
    participant Plasma as "PlasmaVisualizer"
    participant WebGL as "Three.js Renderer"
    participant Audio as "Audio Track"
    
    App->>PAB: "Mount with config"
    PAB->>PCP: "Provide PipecatClient"
    App->>Plasma: "Render component"
    Plasma->>WebGL: "Initialize scene"
    
    loop Audio Streaming
        Audio->>Plasma: "Audio data"
        Plasma->>WebGL: "Update shader uniforms"
        WebGL->>WebGL: "Render frame"
    end
```

**Sources:** [examples/02-components/src/app/components/App.tsx:1-72]()

### Example Implementation

The 02-components example demonstrates a typical integration pattern:

```typescript
<div className="relative bg-background overflow-hidden flex-1">
  <main className="flex flex-col gap-0 h-full relative justify-end items-center">
    <PlasmaVisualizer />
    <div className="absolute w-full h-full flex items-center justify-center">
      <ConnectButton size="xl" onConnect={handleConnect} onDisconnect={handleDisconnect} />
    </div>
    <div className="absolute w-full h-full flex items-center justify-center">
      <TranscriptOverlay participant="remote" className="max-w-md" />
    </div>
    <ControlBar>
      <UserAudioControl />
      <Button size="xl" isIcon={true} variant="outline" onClick={handleDisconnect}>
        <LogOutIcon />
      </Button>
    </ControlBar>
  </main>
</div>
```

The component is typically used as a full-screen background element with other UI components layered on top using absolute positioning.

**Sources:** [examples/02-components/src/app/components/App.tsx:29-52]()

---

## Component Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Mounting
    
    Mounting --> Initializing: "Component mounts"
    Initializing --> WebGLSetup: "Create Three.js scene"
    WebGLSetup --> ShaderCompilation: "Load shader programs"
    ShaderCompilation --> Ready: "Setup complete"
    
    Ready --> Animating: "Connection established"
    Animating --> AudioProcessing: "Audio track available"
    AudioProcessing --> Rendering: "Update uniforms"
    Rendering --> AudioProcessing: "Request animation frame"
    
    Animating --> Paused: "No audio track"
    Paused --> Animating: "Audio track restored"
    
    Ready --> Cleanup: "Component unmounts"
    Animating --> Cleanup: "Component unmounts"
    AudioProcessing --> Cleanup: "Component unmounts"
    Paused --> Cleanup: "Component unmounts"
    
    Cleanup --> [*]: "Dispose resources"
```

**Sources:** [examples/02-components/src/app/components/App.tsx:31]()

---

## Integration with PipecatAppBase

The `PlasmaVisualizer` operates within the context provided by `PipecatAppBase`:

```mermaid
graph TB
    subgraph "Component Hierarchy"
        PAB["PipecatAppBase"]
        PCP["PipecatClientProvider<br/>(Context)"]
        App["Application Component"]
        Plasma["PlasmaVisualizer"]
        
        PAB --> PCP
        PCP --> App
        App --> Plasma
    end
    
    subgraph "Data Flow"
        Client["PipecatClient"]
        Tracks["Audio Tracks"]
        AudioData["Audio Analysis Data"]
        
        PCP -.->|"provides"| Client
        Client --> Tracks
        Tracks --> AudioData
        AudioData -.->|"reactive"| Plasma
    end
    
    subgraph "WebGL Rendering"
        Scene["Three.js Scene"]
        Shader["GLSL Shaders"]
        Uniforms["Shader Uniforms"]
        
        Plasma --> Scene
        Scene --> Shader
        AudioData --> Uniforms
        Uniforms --> Shader
    end
```

**Sources:** [examples/02-components/src/app/page.tsx:16-32](), [examples/02-components/src/app/components/App.tsx:31]()

---

## Comparison with VoiceVisualizer

| Feature | PlasmaVisualizer | VoiceVisualizer |
|---------|------------------|-----------------|
| **Rendering Technology** | WebGL (Three.js) | Canvas 2D |
| **Bundle Size Impact** | Large (~600KB Three.js) | Minimal |
| **Visual Complexity** | High (shader-based effects) | Moderate (bar visualization) |
| **Performance** | GPU-accelerated | CPU-based |
| **Customization** | Shader modifications | Props-based configuration |
| **Import Path** | `/webgl` export | Main package export |
| **Dependency** | Requires Three.js | No external dependencies |
| **Use Case** | Immersive full-screen backgrounds | Compact inline visualizations |

**Sources:** [package/package.json:29-33](), [CHANGELOG.md:50]()

---

## Build and Distribution

### Build Process

```mermaid
graph LR
    subgraph "Source Files"
        TSSource["TypeScript Source<br/>(package/src/webgl/)"]
    end
    
    subgraph "Build Pipeline"
        TSC["TypeScript Compiler<br/>(tsc)"]
        Vite["Vite Build<br/>(Library Mode)"]
    end
    
    subgraph "Output Artifacts"
        ESM["dist/webgl.js<br/>(ES Module)"]
        CJS["dist/webgl.cjs<br/>(CommonJS)"]
        Types["dist/webgl.d.ts<br/>(TypeScript Types)"]
    end
    
    TSSource --> TSC
    TSSource --> Vite
    
    TSC --> Types
    Vite --> ESM
    Vite --> CJS
```

The WebGL components are built separately but as part of the same build process as the main package, using tsup for bundling and TypeScript for type generation.

**Sources:** [package/package.json:82-89]()

---

## Development Considerations

### Performance

- **GPU Acceleration:** WebGL rendering offloads computation to the GPU, making it suitable for complex animations
- **Frame Rate:** Targets 60fps for smooth animation
- **Resource Cleanup:** Must properly dispose Three.js resources on unmount to prevent memory leaks

### Browser Support

The component requires:
- WebGL 1.0 or higher support
- Modern browser with ES2015+ support
- Hardware-accelerated graphics (integrated or dedicated GPU)

### Bundle Optimization

Applications using `PlasmaVisualizer` should consider:

1. **Code Splitting:** Load the WebGL module asynchronously
2. **Conditional Import:** Only import when WebGL visualization is needed
3. **Tree Shaking:** Ensure proper module bundler configuration to exclude when unused

**Sources:** [package/package.json:78-80]()

---

## Example: Complete Setup

The following shows a complete setup using `PipecatAppBase` with `PlasmaVisualizer`:

```mermaid
graph TB
    subgraph "Entry Point (page.tsx)"
        Theme["ThemeProvider"]
        FSC["FullScreenContainer"]
        PAB["PipecatAppBase<br/>transportType: smallwebrtc"]
        
        Theme --> FSC
        FSC --> PAB
    end
    
    subgraph "App Component"
        ErrorCheck["Error Check"]
        MainUI["Main UI<br/>relative container"]
        Plasma["PlasmaVisualizer<br/>full-screen background"]
        Overlays["Absolute Positioned Overlays<br/>ConnectButton, TranscriptOverlay"]
        Controls["ControlBar<br/>UserAudioControl, Disconnect"]
        
        ErrorCheck -->|"no error"| MainUI
        MainUI --> Plasma
        MainUI --> Overlays
        MainUI --> Controls
    end
    
    subgraph "Render Flow"
        PAB -->|"render props"| ErrorCheck
    end
```

**Sources:** [examples/02-components/src/app/page.tsx:12-37](), [examples/02-components/src/app/components/App.tsx:19-72]()

---

## Related Components

- **[VoiceVisualizer](#4.6.1)** - Canvas-based audio visualization for lightweight implementations
- **[Visualizers](#4.6)** - Overview of visualization components
- **[PipecatAppBase](#4.2)** - Client lifecycle management for providing audio tracks
- **[TranscriptOverlay](#4.4.3)** - Often layered over PlasmaVisualizer for displaying transcriptions

**Sources:** [examples/02-components/src/app/components/App.tsx:1-72]()

---

# Page: UI Primitives

# UI Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package/package.json](package/package.json)
- [package/src/components/elements/MessageContainer.tsx](package/src/components/elements/MessageContainer.tsx)
- [package/src/components/elements/MessageContent.tsx](package/src/components/elements/MessageContent.tsx)
- [package/src/components/elements/MessageRole.tsx](package/src/components/elements/MessageRole.tsx)
- [package/src/components/elements/index.ts](package/src/components/elements/index.ts)

</details>



## Purpose and Scope

UI Primitives are basic, reusable interface components that serve as building blocks for more complex features in the Voice UI Kit. These components include foundational elements like buttons, cards, badges, progress indicators, and dialogs. They provide accessible, styled components that integrate seamlessly with the kit's Tailwind CSS 4-based theming system.

UI Primitives are distinct from higher-level components: for conversation-related components, see [Conversation Components](#4.4); for media device controls, see [Media Device Components](#4.3); for templates, see [Templates](#4.1).

**Important**: According to [CHANGELOG.md:8](), most primitive components will be removed in version `1.0.0` when the library transitions to a component registry system via ShadCN. A migration guide will be provided for upgrading.

**Sources**: CHANGELOG.md, package/package.json

---

## Architecture and Dependencies

```mermaid
graph TB
    subgraph "UI Primitive Components"
        Button["Button<br/>(with size variants)"]
        Card["Card<br/>(with variants & decorations)"]
        Badge["Badge"]
        Progress["Progress"]
        LED["LED<br/>(binary status indicator)"]
        Dialog["Dialog"]
        Select["Select/SelectTrigger<br/>(with alignment)"]
        Tabs["Tabs"]
        Tooltip["Tooltip"]
        Divider["Divider"]
        SpinLoader["SpinLoader"]
        StripeLoader["StripeLoader"]
    end
    
    subgraph "Foundation Libraries"
        RadixUI["@radix-ui/*<br/>Accessible Primitives"]
        CVA["class-variance-authority<br/>Variant System"]
        TailwindMerge["tailwind-merge<br/>className Merging"]
        LucideReact["lucide-react<br/>Icon System"]
    end
    
    subgraph "Styling Infrastructure"
        TailwindV4["Tailwind CSS 4"]
        CSSVars["CSS Variables<br/>(theme tokens)"]
        UtilitiesCSS["utilities.css"]
    end
    
    Button --> CVA
    Card --> CVA
    Badge --> CVA
    Progress --> RadixUI
    Select --> RadixUI
    Tabs --> RadixUI
    Tooltip --> RadixUI
    Dialog --> RadixUI
    
    Button --> TailwindMerge
    Card --> TailwindMerge
    Badge --> TailwindMerge
    
    Button --> LucideReact
    
    CVA --> TailwindV4
    TailwindMerge --> TailwindV4
    TailwindV4 --> CSSVars
    TailwindV4 --> UtilitiesCSS
```

**Diagram**: UI Primitive architecture showing dependencies on Radix UI for accessibility, Class Variance Authority for variant management, and Tailwind CSS 4 for styling.

UI Primitives in the Voice UI Kit follow a consistent architectural pattern:

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **Accessibility Base** | Radix UI primitives | Provides WAI-ARIA compliant, keyboard-navigable base components |
| **Variant Management** | `class-variance-authority` | Enables type-safe component variants (sizes, colors, states) |
| **Styling** | Tailwind CSS 4 | Utility-first styling with design tokens |
| **Class Merging** | `tailwind-merge` | Intelligently merges Tailwind classes to prevent conflicts |
| **Icons** | `lucide-react` | Consistent icon system |

The `cn()` utility function (exported from the package) combines `clsx` and `tailwind-merge` for optimal className composition. This function is available for custom theme implementations.

**Sources**: package/package.json, CHANGELOG.md

---

## Available UI Primitives

### Layout and Container Components

#### Card
Card components provide structured containers with multiple variants and decorations. Cards support flexible layout patterns and can be customized with borders, shadows, and padding variations.

**Key Features**:
- Multiple visual variants
- Optional decorative elements
- Flexible padding (removed media query-based padding in v0.2.0 for greater flexibility)
- Supports nested composition

**Sources**: CHANGELOG.md:94, CHANGELOG.md:107

---

#### Divider
A visual separator component for organizing content sections.

**Added**: v0.2.0

**Sources**: CHANGELOG.md:93

---

### Interactive Components

#### Button
Button components with variant support and customizable sizing through Tailwind utilities.

**Key Features**:
- Size variants (via Tailwind utilities added in v0.2.0)
- Multiple visual styles
- Support for icons via `lucide-react`
- Loading states
- Disabled states

The button sizing system uses Tailwind CSS 4 utilities, allowing external themes to override button dimensions consistently.

**Sources**: CHANGELOG.md:98, package/package.json:91-107

---

#### Select and SelectTrigger
Dropdown selection components built on `@radix-ui/react-select`.

**Key Features**:
- `SelectTrigger` supports alignment variant prop (added in v0.2.1)
- Accessible keyboard navigation
- Custom styling support
- Integration with device selection patterns

**Sources**: CHANGELOG.md:69, package/package.json:94

---

#### Dialog
Modal dialog components based on Radix UI for accessible overlays and user confirmations.

**Sources**: CHANGELOG.md:8, package/package.json:91-107

---

#### Tabs
Tab navigation components for organizing related content.

**Dependencies**: `@radix-ui/react-tabs`

**Sources**: package/package.json:96

---

#### Tooltip
Contextual help and information overlays.

**Dependencies**: `@radix-ui/react-tooltip`

**Sources**: package/package.json:97

---

### Status and Feedback Components

#### Badge
Small status indicators for displaying metadata, counts, or states.

**Added**: v0.2.0

**Sources**: CHANGELOG.md:91

---

#### Progress
Progress bar component for indicating task completion or loading states.

**Dependencies**: `@radix-ui/react-progress`

**Added**: v0.2.0

**Sources**: CHANGELOG.md:92, package/package.json:93

---

#### LED
A binary status indicator component that provides visual feedback based on a watched property. Useful for showing real-time state changes (connected/disconnected, active/inactive, etc.).

**Key Features**:
- Binary state visualization
- Customizable appearance
- Real-time property watching

**Added**: v0.2.1

**Usage Example Pattern**:
```tsx
// The LED component watches a property and shows binary feedback
<LED active={isConnected} />
```

**Sources**: CHANGELOG.md:70

---

### Loader Components

#### SpinLoader
A circular spinning loader for indicating loading states.

**Note**: This component was renamed from `LoaderSpinner` in v0.2.0 to establish a naming convention for loader components. It is located in `components/ui/loaders`.

**Sources**: CHANGELOG.md:106

---

#### StripeLoader
An animated stripe loader pattern for indicating progress or loading.

**Added**: v0.2.0

**Sources**: CHANGELOG.md:95

---

### Overlay Components

#### HighlightOverlay
A component that draws user attention to a particular UI element by highlighting it.

**Key Features**:
- Visual emphasis on specific elements
- Customizable styling
- Useful for tutorials or feature discovery

**Added**: v0.2.0

**Sources**: CHANGELOG.md:96

---

## Component Pattern and Structure

```mermaid
graph LR
    subgraph "Typical Primitive Structure"
        Props["Props Interface<br/>(TypeScript)"]
        Variants["Variant Definitions<br/>(CVA)"]
        Component["Component Implementation<br/>(React + Radix UI)"]
        Styles["Styles<br/>(Tailwind + CSS Variables)"]
    end
    
    subgraph "Runtime Behavior"
        Props --> Component
        Variants --> Component
        Component --> cnUtil["cn() utility"]
        Styles --> cnUtil
        cnUtil --> FinalClasses["Final className"]
    end
    
    subgraph "Integration Points"
        CSSVars["CSS Variables<br/>(--color-*, --spacing-*)"]
        TailwindUtilities["Tailwind Utilities<br/>(utilities.css)"]
        CustomThemes["Custom Themes"]
    end
    
    Styles --> CSSVars
    Styles --> TailwindUtilities
    CSSVars --> CustomThemes
    TailwindUtilities --> CustomThemes
```

**Diagram**: Typical structure of a UI primitive component showing how props, variants, and styles combine through the `cn()` utility to produce final classes.

All UI primitives follow a consistent pattern:

1. **TypeScript Props Interface**: Strongly typed props with sensible defaults
2. **Variant System**: Uses `class-variance-authority` for type-safe variants
3. **Base Accessibility**: Built on Radix UI primitives where applicable
4. **Tailwind Integration**: Styled using Tailwind CSS 4 utility classes
5. **CSS Variable Support**: Respects theme tokens for colors, spacing, and other design properties
6. **Class Merging**: Uses `cn()` utility to merge custom classes safely

**Sources**: package/package.json:90-107, CHANGELOG.md

---

## Styling and Customization

### CSS Variable Integration

UI primitives integrate with the Voice UI Kit's CSS variable system for theming. Common variable categories include:

| Variable Prefix | Purpose | Example |
|----------------|---------|---------|
| `--color-*` | Color tokens | `--color-primary`, `--color-border` |
| `--spacing-*` | Spacing scale | `--spacing-2`, `--spacing-4` |
| `--radius-*` | Border radius | `--radius-sm`, `--radius-lg` |
| `--shadow-*` | Shadow utilities | `--shadow-sm`, `--shadow-lg` |

Shadow utilities were added in v0.2.0 specifically to support external theme overrides.

**Sources**: CHANGELOG.md:97, CHANGELOG.md:109

---

### Tailwind Utilities Export

The package exports `utilities.css` ([package/package.json:39]()) as raw CSS for use in application code. This allows developers to leverage Voice UI Kit's utility classes in their own components.

**Import Path**:
```typescript
import "@pipecat-ai/voice-ui-kit/utilities";
```

**Added**: v0.2.1

**Sources**: CHANGELOG.md:79, package/package.json:39

---

### The cn() Function

The Voice UI Kit exports a custom `cn()` function that combines `clsx` and `tailwind-merge` with extensions for custom class names (like shadow utilities):

```typescript
import { cn } from "@pipecat-ai/voice-ui-kit";

// Safely merge classes with conflict resolution
<Button className={cn("bg-blue-500", customClasses)} />
```

The function includes `tailwind-merge` extensions for custom shadow utilities to prevent class conflicts.

**Sources**: CHANGELOG.md:80, CHANGELOG.md:109, package/package.json:101-106

---

### Dark Mode Support

All UI primitives support dark mode through CSS variables that respond to theme changes. The dark mode implementation uses Tailwind's class-based strategy with the `ThemeProvider`. For theme configuration, see [Theme System](#6.1).

**Sources**: CHANGELOG.md:110

---

## Component Composition Examples

```mermaid
graph TB
    subgraph "Template Level"
        ConsoleTemplate["ConsoleTemplate"]
        WidgetTemplate["WidgetTemplate"]
    end
    
    subgraph "Panel Components"
        InfoPanel["InfoPanel"]
        ConversationPanel["ConversationPanel"]
    end
    
    subgraph "Feature Components"
        Conversation["Conversation"]
        UserAudioControl["UserAudioControl"]
        SessionInfo["SessionInfo"]
    end
    
    subgraph "UI Primitives"
        Button["Button"]
        Card["Card"]
        Badge["Badge"]
        Progress["Progress"]
        LED["LED"]
        Dialog["Dialog"]
        Divider["Divider"]
    end
    
    ConsoleTemplate --> InfoPanel
    ConsoleTemplate --> ConversationPanel
    WidgetTemplate --> Card
    
    InfoPanel --> SessionInfo
    InfoPanel --> LED
    InfoPanel --> Badge
    
    ConversationPanel --> Conversation
    ConversationPanel --> Card
    
    Conversation --> Button
    Conversation --> Divider
    
    UserAudioControl --> Button
    UserAudioControl --> Progress
    
    SessionInfo --> Badge
    SessionInfo --> Divider
```

**Diagram**: How UI primitives compose into higher-level components and templates.

UI primitives serve as the foundation for all higher-level components in the kit. They are designed to be:

- **Composable**: Work together to build complex interfaces
- **Themeable**: Respect global theme settings via CSS variables
- **Accessible**: Follow WAI-ARIA guidelines through Radix UI
- **Flexible**: Accept custom classes and props for customization

**Sources**: CHANGELOG.md, package/package.json

---

## Migration to Component Registry (v1.0.0)

According to [CHANGELOG.md:8](), the upcoming v1.0.0 release will introduce breaking changes:

> **IMPORTANT:** This is the last release before `1.0.0`, which will introduce breaking changes. The upcoming major version will add a component registry (via ShadCN) and significantly change the library developer experience. Most primitive components will be removed in `1.0.0`, so please plan your upgrade path accordingly. A migration guide will be provided to assist upgrading.

### What This Means

- **Component Registry**: Primitives will be distributed via a ShadCN-style registry
- **Removal of Built-in Primitives**: Most primitives will no longer ship with the package
- **Developer Experience Changes**: Components will be added to projects on-demand
- **Migration Guide**: Official documentation will be provided for upgrading

### Planning for Migration

For applications heavily dependent on current UI primitives, consider:

1. Auditing primitive component usage in your codebase
2. Understanding which components are essential to your implementation
3. Preparing for the migration guide release
4. Testing pre-release versions when available

**Sources**: CHANGELOG.md:8

---

## Distribution and Exports

UI primitives are included in the main package exports. No separate import path is required:

```typescript
import { Button, Card, Badge, Progress, LED } from "@pipecat-ai/voice-ui-kit";
```

For styling, primitives respect the CSS loaded from:
- `@pipecat-ai/voice-ui-kit/styles` - Global styles
- `@pipecat-ai/voice-ui-kit/styles.scoped` - Scoped styles
- `@pipecat-ai/voice-ui-kit/utilities` - Utility classes

For details on styling imports, see [CSS Architecture](#6.2).

**Sources**: package/package.json:23-40

---

# Page: Hooks & Context

# Hooks & Context

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This document provides an overview of the React hooks and context providers that enable integration with the Pipecat Client SDK and manage application state in the Voice UI Kit. These abstractions simplify access to connection state, conversation data, and theme configuration.

For detailed documentation of individual components, see:
- Connection state management: [Connection State Hooks](#5.1)
- Conversation stream processing: [Conversation Hooks](#5.2)
- State storage implementation: [Conversation Store](#5.3)
- Context provider configuration: [Context Providers](#5.4)
- UI primitive components: [UI Primitives](#4.7)
- Application setup: [PipecatAppBase](#4.2)

## Provider Hierarchy

The Voice UI Kit organizes contexts in a hierarchical structure, with each provider supplying specific functionality to descendant components.

```mermaid
graph TB
    App["Application Root"]
    PAB["PipecatAppBase<br/>(Optional Wrapper)"]
    TP["ThemeProvider<br/>package/src/components/ThemeProvider.tsx"]
    PCP["PipecatClientProvider<br/>@pipecat-ai/client-react"]
    CP["ConversationProvider<br/>package/src/components/ConversationProvider.tsx"]
    Children["Component Tree"]
    
    App --> PAB
    PAB --> TP
    TP --> PCP
    PCP --> CP
    CP --> Children
    
    App -.->|"direct setup<br/>(alternative)"| TP
    
    note1["Provides: theme, setTheme"]
    note2["Provides: PipecatClient instance"]
    note3["Provides: messages, injectMessage<br/>Listens to: RTVI events"]
    
    TP -.-> note1
    PCP -.-> note2
    CP -.-> note3
```

**Provider Hierarchy**: When using `PipecatAppBase`, all required providers are automatically configured. The `ThemeProvider` manages light/dark mode and theme persistence. The `PipecatClientProvider` (from `@pipecat-ai/client-react`) exposes the client instance to descendant components. The `ConversationProvider` subscribes to RTVI events and manages conversation state through the Zustand store.

**Sources**: [package/src/components/PipecatAppBase.tsx](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/components/ThemeProvider.tsx]()

## Hook Categories

The Voice UI Kit provides three categories of hooks for different integration scenarios.

| Hook | Category | Purpose | Data Source | Return Type |
|------|----------|---------|-------------|-------------|
| `usePipecatConnectionState` | Connection | Simplified transport state | `PipecatClient` via `usePipecatClient` | `{ state, isConnected, isConnecting, isDisconnected }` |
| `usePipecatConversation` | Conversation | Processed message stream | `useConversationStore` | `{ messages, injectMessage }` |
| `useConversationStore` | State | Direct store access | Zustand store | Store state + actions |
| `usePipecatClient` | SDK | Client instance access | `PipecatClientProvider` | `PipecatClient \| null` |
| `useRTVIClientEvent` | SDK | Event subscription | `PipecatClient` | `void` |
| `useTheme` | Theme | Theme state | `ThemeProvider` | `{ theme, setTheme }` |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97](), [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/stores/conversationStore.ts:1-473]()

## Data Flow Architecture

The following diagram illustrates how data flows from RTVI events through hooks and stores to UI components.

```mermaid
sequenceDiagram
    participant Backend as "Pipecat Backend"
    participant Client as "PipecatClient"
    participant Provider as "ConversationProvider"
    participant Store as "useConversationStore"
    participant Hook as "usePipecatConversation"
    participant Component as "UI Component"
    
    Backend->>Client: RTVI Event<br/>(BotLlmText)
    Client->>Provider: useRTVIClientEvent
    Provider->>Store: updateAssistantText()
    Store->>Store: Update state<br/>(messages, llmTextStreams)
    
    Component->>Hook: usePipecatConversation()
    Hook->>Store: Subscribe to state
    Store-->>Hook: messages, streams
    Hook->>Hook: Process messages<br/>(merge, filter, apply textMode)
    Hook-->>Component: { messages, injectMessage }
    Component->>Component: Re-render
    
    Note over Provider,Store: ConversationProvider listens to:<br/>- BotLlmStarted/Text/Stopped<br/>- BotTtsStarted/Text/Stopped<br/>- UserTranscript<br/>- UserStarted/StoppedSpeaking
```

**Data Flow**: The `ConversationProvider` subscribes to RTVI events using `useRTVIClientEvent` from `@pipecat-ai/client-react`. Each event triggers an action on the `useConversationStore`, which updates the Zustand state. Components use `usePipecatConversation` to access processed messages, which applies filtering, merging, and text mode selection before returning the final message array.

**Sources**: [package/src/components/ConversationProvider.tsx:22-144](), [package/src/hooks/usePipecatConversation.ts:52-124](), [package/src/stores/conversationStore.ts:127-472]()

## State Management Flow

```mermaid
graph TB
    subgraph "RTVI Event Handlers"
        E1["RTVIEvent.BotLlmText"]
        E2["RTVIEvent.BotTtsText"]
        E3["RTVIEvent.UserTranscript"]
        E4["RTVIEvent.Connected"]
    end
    
    subgraph "ConversationProvider Actions"
        A1["updateAssistantText(text, final, 'llm')"]
        A2["updateAssistantText(text, final, 'tts')"]
        A3["upsertUserTranscript(text, final)"]
        A4["clearMessages()"]
    end
    
    subgraph "useConversationStore State"
        S1["messages: ConversationMessage[]"]
        S2["llmTextStreams: Map<string, string>"]
        S3["ttsTextStreams: Map<string, string>"]
    end
    
    subgraph "Processing Functions"
        P1["filterEmptyMessages()"]
        P2["mergeMessages()"]
        P3["sortByCreatedAt()"]
    end
    
    subgraph "Hook Output"
        H1["usePipecatConversation"]
        H2["textMode: 'llm' | 'tts'"]
        H3["messages (processed)"]
    end
    
    E1 --> A1
    E2 --> A2
    E3 --> A3
    E4 --> A4
    
    A1 --> S1
    A1 --> S2
    A2 --> S1
    A2 --> S3
    A3 --> S1
    A4 --> S1
    A4 --> S2
    A4 --> S3
    
    S1 --> H1
    S2 --> H1
    S3 --> H1
    H2 --> H1
    
    H1 --> P3
    P3 --> P1
    P1 --> P2
    P2 --> H3
```

**State Management**: The `ConversationProvider` maps RTVI events to store actions. The store maintains three key data structures: a `messages` array for conversation history, and two `Map` instances (`llmTextStreams` and `ttsTextStreams`) for accumulating streaming text. The `usePipecatConversation` hook retrieves this state and applies processing functions (`sortByCreatedAt`, `filterEmptyMessages`, `mergeMessages`) to produce a clean message array. The `textMode` parameter determines whether to display LLM-generated or TTS-spoken text.

**Sources**: [package/src/components/ConversationProvider.tsx:38-121](), [package/src/stores/conversationStore.ts:46-111](), [package/src/hooks/usePipecatConversation.ts:84-117]()

## Connection State Mapping

```mermaid
graph LR
    subgraph "TransportState (RTVI)"
        T1["'ready'"]
        T2["'authenticating'"]
        T3["'authenticated'"]
        T4["'connecting'"]
        T5["'connected'"]
        T6["'disconnected'"]
        T7["'error'"]
    end
    
    subgraph "PipecatConnectionState (Simplified)"
        S1["'connected'"]
        S2["'connecting'"]
        S3["'disconnected'"]
    end
    
    subgraph "Boolean Flags"
        B1["isConnected: true"]
        B2["isConnecting: true"]
        B3["isDisconnected: true"]
    end
    
    T1 --> S1
    T2 --> S2
    T3 --> S2
    T4 --> S2
    T5 --> S2
    T6 --> S3
    T7 --> S3
    
    S1 --> B1
    S2 --> B2
    S3 --> B3
```

**Connection State Mapping**: The `usePipecatConnectionState` hook simplifies the complex `TransportState` enum from the Pipecat SDK into three states: `"connected"`, `"connecting"`, and `"disconnected"`. The `deriveState` function at [package/src/hooks/usePipecatConnectionState.ts:30-42]() performs this mapping. The hook also provides boolean flags (`isConnected`, `isConnecting`, `isDisconnected`) for convenient UI control.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:30-96]()

## Hook Integration Patterns

The Voice UI Kit supports multiple integration patterns depending on developer requirements.

### Pattern 1: Using PipecatAppBase

When using `PipecatAppBase`, all providers are automatically configured:

```tsx
// All providers configured automatically
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  <YourComponent />
</PipecatAppBase>

// Inside YourComponent:
const { isConnected } = usePipecatConnectionState();
const { messages } = usePipecatConversation();
```

**Sources**: [package/src/components/PipecatAppBase.tsx](), [docs/content/docs/hooks/PipecatAppBase.mdx:28-102]()

### Pattern 2: Manual Provider Setup

For advanced scenarios requiring custom configuration:

```tsx
// Manual provider hierarchy
<ThemeProvider>
  <PipecatClientProvider client={customClient}>
    <ConversationProvider>
      <YourComponent />
    </ConversationProvider>
  </PipecatClientProvider>
</ThemeProvider>
```

**Sources**: [package/src/components/ConversationProvider.tsx:22-133]()

### Pattern 3: Direct Store Access

For components requiring direct store manipulation:

```tsx
const { messages, addMessage, clearMessages } = useConversationStore();
```

**Sources**: [package/src/stores/conversationStore.ts:127-472]()

## Hook Reference Summary

### usePipecatConnectionState

Provides simplified connection state derived from transport state.

| Export | Description | Location |
|--------|-------------|----------|
| `usePipecatConnectionState()` | Hook function | [package/src/hooks/usePipecatConnectionState.ts:76-96]() |
| `PipecatConnectionState` | Type: `"disconnected" \| "connecting" \| "connected"` | [package/src/hooks/usePipecatConnectionState.ts:11-14]() |
| `PipecatConnectionStateResult` | Return type interface | [package/src/hooks/usePipecatConnectionState.ts:19-28]() |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97]()

### usePipecatConversation

Provides processed conversation messages and message injection capability.

| Export | Description | Location |
|--------|-------------|----------|
| `usePipecatConversation(options?)` | Hook function | [package/src/hooks/usePipecatConversation.ts:52-124]() |
| `TextMode` | Type: `"llm" \| "tts"` | [package/src/hooks/usePipecatConversation.ts:14]() |
| `useConversation` | Deprecated alias | [package/src/hooks/usePipecatConversation.ts:128]() |

**Sources**: [package/src/hooks/usePipecatConversation.ts:1-130]()

### useConversationStore

Zustand store for conversation state management.

| Export | Description | Location |
|--------|-------------|----------|
| `useConversationStore` | Zustand store hook | [package/src/stores/conversationStore.ts:127]() |
| `ConversationState` | State interface | [package/src/stores/conversationStore.ts:7-44]() |
| Helper functions | `sortByCreatedAt`, `isMessageEmpty`, `filterEmptyMessages`, `mergeMessages` | [package/src/stores/conversationStore.ts:46-111]() |

**Sources**: [package/src/stores/conversationStore.ts:1-473]()

## RTVI Event Mapping

The `ConversationProvider` subscribes to RTVI events and maps them to store actions:

| RTVI Event | Store Action | Purpose |
|------------|--------------|---------|
| `RTVIEvent.Connected` | `clearMessages()` | Reset conversation on new connection |
| `RTVIEvent.BotLlmStarted` | `startAssistantLlmStream()` | Initialize new assistant message |
| `RTVIEvent.BotLlmText` | `updateAssistantText(text, false, "llm")` | Accumulate LLM text |
| `RTVIEvent.BotLlmStopped` | `finalizeLastMessage("assistant")` | Mark LLM stream complete |
| `RTVIEvent.BotTtsStarted` | `addMessage()` (if needed) | Initialize TTS message |
| `RTVIEvent.BotTtsText` | `updateAssistantText(text, false, "tts")` | Accumulate TTS text |
| `RTVIEvent.BotTtsStopped` | `finalizeLastMessage("assistant")` | Mark TTS stream complete |
| `RTVIEvent.UserTranscript` | `upsertUserTranscript(text, final)` | Add/update user message |
| `RTVIEvent.UserStartedSpeaking` | Clear timeout | Cancel empty message cleanup |
| `RTVIEvent.UserStoppedSpeaking` | Schedule cleanup | Remove empty placeholders after 3s |

**Sources**: [package/src/components/ConversationProvider.tsx:38-121]()

## Text Mode Behavior

The `usePipecatConversation` hook supports two text modes for displaying assistant messages:

| Text Mode | Source | Use Case |
|-----------|--------|----------|
| `"llm"` (default) | `llmTextStreams` Map | Display text as generated by LLM, shows complete thoughts |
| `"tts"` | `ttsTextStreams` Map | Display text as spoken by TTS, synchronized with audio |

The text mode determines which stream to render for assistant messages at [package/src/hooks/usePipecatConversation.ts:86-106](). Both streams are maintained simultaneously, allowing real-time switching between modes without data loss.

**Sources**: [package/src/hooks/usePipecatConversation.ts:14-117](), [package/src/types/conversation.ts:14-21]()

## Message Callback System

The conversation store implements a callback registration system for components that need to respond to message updates:

```mermaid
graph LR
    C1["Component 1<br/>registerMessageCallback(id, callback)"]
    C2["Component 2<br/>registerMessageCallback(id, callback)"]
    Store["useConversationStore<br/>messageCallbacks: Map"]
    Action["Store Action<br/>(addMessage, updateLastMessage, etc.)"]
    Notify["callAllMessageCallbacks(callbacks, message)"]
    
    C1 --> Store
    C2 --> Store
    Store --> Action
    Action --> Notify
    Notify --> C1
    Notify --> C2
```

**Callback System**: Components register callbacks using a unique ID (generated via React's `useId`). When any store action modifies messages, the `callAllMessageCallbacks` function at [package/src/stores/conversationStore.ts:114-125]() invokes all registered callbacks with the updated message. The `usePipecatConversation` hook automatically handles registration and cleanup at [package/src/hooks/usePipecatConversation.ts:64-77]().

**Sources**: [package/src/stores/conversationStore.ts:9-18](), [package/src/stores/conversationStore.ts:114-125](), [package/src/stores/conversationStore.ts:133-145](), [package/src/hooks/usePipecatConversation.ts:60-77]()

## Integration with Pipecat SDK

The Voice UI Kit hooks integrate with the Pipecat Client SDK through the following dependencies:

| Package | Purpose | Usage in Voice UI Kit |
|---------|---------|----------------------|
| `@pipecat-ai/client-js` | Core client, RTVI types | `RTVIEvent` enum, `TransportState` type |
| `@pipecat-ai/client-react` | React integration | `usePipecatClient`, `useRTVIClientEvent`, `PipecatClientProvider` |

The `usePipecatConnectionState` hook uses `usePipecatClient` to access the client instance at [package/src/hooks/usePipecatConnectionState.ts:77]() and `useRTVIClientEvent` to subscribe to state changes at [package/src/hooks/usePipecatConnectionState.ts:83-88](). The `ConversationProvider` uses `useRTVIClientEvent` throughout [package/src/components/ConversationProvider.tsx:38-121]() to listen for conversation events.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-3](), [package/src/components/ConversationProvider.tsx:1-8]()

## Export Structure

All hooks and context providers are exported from the main package entry point:

```typescript
// From package/src/index.ts
export * from "@/hooks";  // Exports all hooks
export * from "@/components/ConversationProvider";
export * from "@/components/ThemeProvider";
```

Available hooks exported via `@/hooks`:
- `usePipecatConnectionState` from [package/src/hooks/usePipecatConnectionState.ts]()
- `usePipecatConversation` (and deprecated `useConversation` alias) from [package/src/hooks/usePipecatConversation.ts]()

**Sources**: [package/src/index.ts:1-26]()

---

# Page: Connection State Hooks

# Connection State Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/components/LiveComponent.tsx](docs/components/LiveComponent.tsx)
- [docs/content/docs/hooks/PipecatAppBase.mdx](docs/content/docs/hooks/PipecatAppBase.mdx)
- [docs/content/docs/primitives/banner.mdx](docs/content/docs/primitives/banner.mdx)
- [package/src/components/PipecatAppBase.tsx](package/src/components/PipecatAppBase.tsx)
- [package/src/components/ui/buttonVariants.ts](package/src/components/ui/buttonVariants.ts)
- [package/src/hooks/usePipecatConnectionState.ts](package/src/hooks/usePipecatConnectionState.ts)
- [package/src/templates/Console/SmallWebRTCCodecSetter.tsx](package/src/templates/Console/SmallWebRTCCodecSetter.tsx)
- [package/src/templates/Widget/index.tsx](package/src/templates/Widget/index.tsx)

</details>



This page documents the `usePipecatConnectionState` hook, which provides simplified connection state management for UI components. For managing conversation-level state, see [Conversation Hooks](#5.2). For direct access to the Pipecat client instance, see [Context Providers](#5.4).

## Purpose and Scope

The `usePipecatConnectionState` hook abstracts the complex `TransportState` values from the Pipecat Client SDK into three simplified states suitable for UI control: `"disconnected"`, `"connecting"`, and `"connected"`. This simplification enables components to render appropriate UI states (button labels, loading spinners, disabled controls) without managing the full transport state machine.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97]()

---

## Hook API

### Type Definitions

The hook returns a `PipecatConnectionStateResult` object with both a state enum and boolean convenience flags:

```typescript
type PipecatConnectionState = "disconnected" | "connecting" | "connected"

interface PipecatConnectionStateResult {
  state: PipecatConnectionState
  isConnected: boolean
  isConnecting: boolean
  isDisconnected: boolean
}
```

| Property | Type | Description |
|----------|------|-------------|
| `state` | `PipecatConnectionState` | The current simplified connection state |
| `isConnected` | `boolean` | True when connection is established and ready (`state === "connected"`) |
| `isConnecting` | `boolean` | True when attempting to establish connection (`state === "connecting"`) |
| `isDisconnected` | `boolean` | True when disconnected or in error state (`state === "disconnected"`) |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:11-28]()

---

## State Mapping Logic

### Transport State to Connection State

The hook derives simplified states from the underlying Pipecat Client SDK transport states using the `deriveState` function:

```mermaid
flowchart TB
    subgraph TransportStates["Pipecat Transport States"]
        ready["ready"]
        auth["authenticating"]
        authed["authenticated"]
        conn["connecting"]
        connected["connected"]
        init["initialized"]
        disc["disconnected"]
        error["error"]
    end
    
    subgraph DeriveLogic["State Derivation Logic"]
        deriveState["deriveState(state: TransportState)"]
    end
    
    subgraph SimplifiedStates["Simplified Connection States"]
        connected_simple["connected"]
        connecting_simple["connecting"]
        disconnected_simple["disconnected"]
    end
    
    ready --> deriveState
    auth --> deriveState
    authed --> deriveState
    conn --> deriveState
    connected --> deriveState
    init --> deriveState
    disc --> deriveState
    error --> deriveState
    
    deriveState -->|"if state === 'ready'"| connected_simple
    deriveState -->|"if ['authenticating', 'authenticated',<br/>'connecting', 'connected'].includes(state)"| connecting_simple
    deriveState -->|"else (initialized, disconnected, error)"| disconnected_simple
```

**Mapping Rules**

| Transport State(s) | Derived State | Rationale |
|-------------------|---------------|-----------|
| `"ready"` | `"connected"` | Transport is fully established and media can flow |
| `"authenticating"`, `"authenticated"`, `"connecting"`, `"connected"` | `"connecting"` | Connection is in progress but not yet ready for media |
| `"initialized"`, `"disconnected"`, `"error"`, others | `"disconnected"` | No active connection attempt or connection failed |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:30-42]()

---

## Implementation Architecture

### Data Flow Diagram

```mermaid
sequenceDiagram
    participant Component as "Component Using Hook"
    participant Hook as "usePipecatConnectionState"
    participant Client as "PipecatClient (from Context)"
    participant Event as "RTVIEvent.TransportStateChanged"
    participant State as "React State"
    
    Component->>Hook: Call hook
    Hook->>Client: usePipecatClient()
    Client-->>Hook: client instance
    Hook->>State: useState(deriveState(client.state))
    
    Hook->>Event: useRTVIClientEvent(TransportStateChanged)
    
    Note over Hook,State: Initial render
    Hook-->>Component: { state, isConnected, isConnecting, isDisconnected }
    
    Note over Event,Client: Transport state changes
    Client->>Event: Emit TransportStateChanged
    Event->>Hook: Callback with new TransportState
    Hook->>Hook: deriveState(transportState)
    Hook->>State: setConnectionState(derivedState)
    State-->>Hook: State updated
    Hook-->>Component: Re-render with new state
```

### Implementation Details

The hook consists of three main parts:

1. **Client Access**: Uses `usePipecatClient()` from `@pipecat-ai/client-react` to access the current client instance provided by `PipecatClientProvider`.

2. **Initial State**: Derives initial connection state from the client's current state on mount.

3. **Event Subscription**: Listens to `RTVIEvent.TransportStateChanged` events using `useRTVIClientEvent()` and updates state accordingly.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:76-96](), [package/src/hooks/usePipecatConnectionState.ts:1-3]()

---

## Usage Patterns

### Basic Usage

The most common pattern is using the hook to control button states and labels:

```typescript
const { state, isConnected, isConnecting, isDisconnected } = usePipecatConnectionState();

<button 
  disabled={!isConnected}
  onClick={handleConnect}
>
  {isConnected ? "Connected" : 
   isConnecting ? "Connecting..." : "Connect"}
</button>
```

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:62-74]()

### Disabling Controls During Connection

Components commonly disable input controls when not connected:

| Component | Hook Usage | File Reference |
|-----------|------------|----------------|
| `WidgetTemplate` | Disables text input and send button when `state !== "connected"` | [package/src/templates/Widget/index.tsx:51-86]() |
| Button components | Use `isConnecting` to show loading state, `isDisconnected` to disable | Various UI components |

Example from WidgetTemplate:

```typescript
const { state } = usePipecatConnectionState();

<Input
  disabled={state !== "connected"}
  placeholder="Type message..."
/>
<Button
  disabled={state !== "connected"}
  onClick={handleSend}
>
  <SendIcon />
</Button>
```

**Sources**: [package/src/templates/Widget/index.tsx:48-95]()

### Conditional Rendering

Components can conditionally render different UI based on connection state:

```mermaid
flowchart LR
    Hook["usePipecatConnectionState()"]
    
    Hook -->|"isDisconnected"| DisconnectedUI["Show Connect Button"]
    Hook -->|"isConnecting"| ConnectingUI["Show Loading Spinner"]
    Hook -->|"isConnected"| ConnectedUI["Show Media Controls<br/>& Conversation UI"]
```

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:62-74]()

---

## Integration Points

### PipecatClientProvider Requirement

The hook requires a `PipecatClientProvider` ancestor in the component tree. This provider is typically established by:

1. **PipecatAppBase**: Automatically wraps children with `PipecatClientProvider` after creating the client instance.
2. **Manual Setup**: Developers can create their own `PipecatClientProvider` when using headless components.

```mermaid
graph TB
    PipecatAppBase["PipecatAppBase"]
    Provider["PipecatClientProvider"]
    Component["Component"]
    Hook["usePipecatConnectionState()"]
    
    PipecatAppBase -->|"creates & wraps with"| Provider
    Provider -->|"provides context to"| Component
    Component -->|"calls"| Hook
    Hook -->|"accesses client via"| Provider
```

**Sources**: [package/src/components/PipecatAppBase.tsx:308-315](), [package/src/hooks/usePipecatConnectionState.ts:77]()

### Event Source

The hook subscribes to `RTVIEvent.TransportStateChanged` events emitted by the Pipecat Client SDK. These events are triggered whenever the underlying transport changes state:

| Event Trigger | Example Scenarios |
|---------------|------------------|
| Connection initiated | User clicks connect button |
| Authentication completes | WebRTC signaling successful |
| Connection ready | Media tracks negotiated |
| Connection lost | Network error, user disconnects |
| Error state | Connection timeout, authentication failure |

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:83-87](), [package/src/hooks/usePipecatConnectionState.ts:1]()

---

## Common Patterns

### Button State Management

```typescript
const { isConnected, isConnecting } = usePipecatConnectionState();

<Button
  variant={isConnected ? "destructive" : "primary"}
  disabled={isConnecting}
  isLoading={isConnecting}
>
  {isConnected ? "Disconnect" : "Connect"}
</Button>
```

This pattern is used throughout the library to provide consistent button behavior based on connection state.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:62-74]()

### Input Validation

```typescript
const { state } = usePipecatConnectionState();

const handleSubmit = (message: string) => {
  if (state !== "connected") {
    console.warn("Cannot send message while disconnected");
    return;
  }
  // Send message
};
```

Components can guard actions that require an active connection by checking the state before proceeding.

**Sources**: [package/src/templates/Widget/index.tsx:53-58]()

### Loading States

```typescript
const { isConnecting } = usePipecatConnectionState();

if (isConnecting) {
  return <SpinLoader />;
}
```

The `isConnecting` flag is particularly useful for showing loading UI during connection establishment.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:90-95]()

---

## Relationship to PipecatAppBase

While `PipecatAppBase` manages the client lifecycle and provides connection handlers (`handleConnect`, `handleDisconnect`), it does not directly expose simplified connection states. Components that need to react to connection state changes should use `usePipecatConnectionState`:

```mermaid
graph TB
    PipecatAppBase["PipecatAppBase"]
    Client["PipecatClient"]
    Provider["PipecatClientProvider"]
    Hook["usePipecatConnectionState"]
    Component["UI Component"]
    
    PipecatAppBase -->|"creates"| Client
    PipecatAppBase -->|"provides via"| Provider
    Provider -->|"accessible to"| Hook
    Component -->|"uses"| Hook
    Component -->|"may receive from parent"| HandleConnect["handleConnect()<br/>handleDisconnect()"]
    PipecatAppBase -->|"provides to children"| HandleConnect
    
    Client -->|"emits events"| Hook
    Hook -->|"derives state"| Component
```

**Sources**: [package/src/components/PipecatAppBase.tsx:267-286](), [package/src/hooks/usePipecatConnectionState.ts:76-96]()

---

## Summary

The `usePipecatConnectionState` hook provides a simplified interface for UI components to react to connection state changes without managing the complexity of the underlying transport state machine. It maps eight transport states to three UI-relevant states and provides boolean convenience flags for common use cases like disabling controls, showing loading indicators, and conditional rendering.

**Sources**: [package/src/hooks/usePipecatConnectionState.ts:1-97]()

---

# Page: Conversation Hooks

# Conversation Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/components/TextInput.mdx](docs/content/docs/components/TextInput.mdx)
- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/elements/Conversation.tsx](package/src/components/elements/Conversation.tsx)
- [package/src/components/elements/TextInput.tsx](package/src/components/elements/TextInput.tsx)
- [package/src/components/panels/ConversationPanel.tsx](package/src/components/panels/ConversationPanel.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This document describes the `usePipecatConversation` hook, which provides access to processed conversation state and message injection capabilities. The hook subscribes to the conversation store, processes messages based on the selected text mode (LLM vs TTS), and provides callbacks for message events.

For information about the underlying conversation store structure and state management, see [Conversation Store](#5.3). For details on the `ConversationProvider` that initializes the store and handles RTVI events, see [Context Providers](#5.4).

---

## Hook Interface

The `usePipecatConversation` hook is defined in [package/src/hooks/usePipecatConversation.ts:52-123]() and provides the primary interface for consuming conversation state.

### Basic Usage

```typescript
import { usePipecatConversation } from "@pipecat-ai/voice-ui-kit";

function MyComponent() {
  const { messages, injectMessage } = usePipecatConversation();
  
  return (
    <div>
      {messages.map((msg, i) => (
        <div key={i}>{msg.parts[0].text}</div>
      ))}
    </div>
  );
}
```

### Options Interface

The hook accepts an optional configuration object with the following properties:

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `textMode` | `"llm" \| "tts"` | `"llm"` | Determines which text stream to display for assistant messages |
| `onMessageAdded` | `(message: ConversationMessage) => void` | `undefined` | Callback invoked when messages are added or updated |

### Return Values

| Property | Type | Description |
|----------|------|-------------|
| `messages` | `ConversationMessage[]` | Processed array of conversation messages, filtered and merged |
| `injectMessage` | `(message: {...}) => void` | Function to programmatically add messages to the conversation |

**Sources:** [package/src/hooks/usePipecatConversation.ts:1-130]()

---

## Text Mode Processing

The hook supports two text modes for displaying assistant messages, allowing applications to choose between showing LLM-generated text or TTS-spoken text. This distinction is important because LLM text generation and TTS text production occur at different rates and may have different content.

### Text Mode Selection Diagram

```mermaid
graph TB
    subgraph "ConversationStore State"
        Messages["messages: ConversationMessage[]"]
        LLMStreams["llmTextStreams: Map<string, string>"]
        TTSStreams["ttsTextStreams: Map<string, string>"]
    end
    
    subgraph "usePipecatConversation Hook"
        TextMode["textMode parameter<br/>(llm or tts)"]
        Selector["Stream Selection Logic"]
        MessageProcessor["Message Processing"]
    end
    
    subgraph "Output"
        FilteredMessages["Processed messages<br/>with selected text stream"]
    end
    
    Messages --> Selector
    LLMStreams --> Selector
    TTSStreams --> Selector
    TextMode --> Selector
    
    Selector -->|"textMode === 'llm'"| MessageProcessor
    Selector -->|"textMode === 'tts'"| MessageProcessor
    MessageProcessor --> FilteredMessages
```

### LLM Mode

When `textMode="llm"`, the hook displays text as it is generated by the Large Language Model. This provides the fastest display of the assistant's response, showing text tokens as they stream in.

The implementation retrieves text from the `llmTextStreams` map stored in the conversation store:

```typescript
// From package/src/hooks/usePipecatConversation.ts:86-109
const messagesWithTextStreams = messages.map((message) => {
  if (message.role === "assistant") {
    const messageId = message.createdAt;
    const textStream = textMode === "llm"
      ? llmTextStreams.get(messageId) || ""
      : ttsTextStreams.get(messageId) || "";
    
    return {
      ...message,
      parts: textStream ? [{
        text: textStream,
        final: message.final || false,
        createdAt: message.createdAt,
      }] : message.parts,
    };
  }
  return message;
});
```

### TTS Mode

When `textMode="tts"`, the hook displays text as it is spoken by the Text-to-Speech system. This ensures visual synchronization with the audio output, as text appears only when it is being vocalized.

The TTS text stream is accumulated in [package/src/stores/conversationStore.ts:358-417](), where spaces are added between TTS chunks for proper word separation:

```typescript
// From package/src/stores/conversationStore.ts:399-406
const currentText = ttsTextStreams.get(messageId) || "";
const separator = currentText && !currentText.endsWith(" ") && !text.startsWith(" ")
  ? " "
  : "";
ttsTextStreams.set(messageId, currentText + separator + text);
```

**Sources:** [package/src/hooks/usePipecatConversation.ts:85-117](), [package/src/stores/conversationStore.ts:358-417]()

---

## Message Processing Pipeline

The hook applies a multi-stage processing pipeline to raw conversation messages before returning them to components. This ensures the UI displays clean, deduplicated, and properly ordered messages.

### Processing Flow Diagram

```mermaid
graph LR
    subgraph "Store State"
        RawMessages["Raw messages array"]
        LLMMap["llmTextStreams Map"]
        TTSMap["ttsTextStreams Map"]
    end
    
    subgraph "usePipecatConversation Processing"
        TextStreamMerge["Apply text streams<br/>based on textMode"]
        Sort["sortByCreatedAt()"]
        FilterEmpty["filterEmptyMessages()"]
        Merge["mergeMessages()"]
    end
    
    subgraph "Output"
        ProcessedMessages["Filtered and merged<br/>message array"]
    end
    
    RawMessages --> TextStreamMerge
    LLMMap --> TextStreamMerge
    TTSMap --> TextStreamMerge
    TextStreamMerge --> Sort
    Sort --> FilterEmpty
    FilterEmpty --> Merge
    Merge --> ProcessedMessages
```

### Processing Stages

The pipeline consists of four distinct stages implemented in [package/src/hooks/usePipecatConversation.ts:85-117]():

1. **Text Stream Application**: Assistant messages receive their text content from either `llmTextStreams` or `ttsTextStreams` based on the selected `textMode`

2. **Sorting**: Messages are sorted chronologically using `sortByCreatedAt()` from [package/src/stores/conversationStore.ts:46-51]()

3. **Empty Message Filtering**: The `filterEmptyMessages()` function from [package/src/stores/conversationStore.ts:61-74]() removes messages with no text content, except when they represent the most recent message for a given role

4. **Message Merging**: The `mergeMessages()` function from [package/src/stores/conversationStore.ts:76-111]() combines consecutive messages from the same role if they occur within 30 seconds of each other

### Empty Message Handling

Messages are considered empty when all their parts contain only whitespace:

```typescript
// From package/src/stores/conversationStore.ts:53-59
export const isMessageEmpty = (message: ConversationMessage): boolean => {
  const parts = message.parts || [];
  if (parts.length === 0) return true;
  return parts.every((p) =>
    typeof p.text === "string" ? p.text.trim().length === 0 : false
  );
};
```

However, the hook preserves empty messages that have text in the text streams, even if their `parts` array is empty. This handles the case where text is still being accumulated in the stream but hasn't been finalized into parts yet.

**Sources:** [package/src/hooks/usePipecatConversation.ts:85-117](), [package/src/stores/conversationStore.ts:46-111]()

---

## Message Injection

The hook provides an `injectMessage` function that allows programmatic addition of messages to the conversation. This is useful for system notifications, error messages, or manual message insertion.

### Injection Flow

```mermaid
sequenceDiagram
    participant Component as "React Component"
    participant Hook as "usePipecatConversation"
    participant Context as "ConversationContext"
    participant Store as "conversationStore.injectMessage"
    
    Component->>Hook: injectMessage(message)
    Hook->>Context: injectMessage(message)
    Context->>Store: injectMessage(message)
    Store->>Store: Add to messages array
    Store->>Store: Call message callbacks
    Store-->>Hook: State update
    Hook-->>Component: Re-render with new messages
```

### Usage Example

```typescript
const { injectMessage } = usePipecatConversation();

// Inject a system message
injectMessage({
  role: "system",
  parts: [{
    text: "Connection established",
    final: true,
    createdAt: new Date().toISOString()
  }]
});

// Inject a user message
injectMessage({
  role: "user",
  parts: [{
    text: "Hello, how can you help me?",
    final: true,
    createdAt: new Date().toISOString()
  }]
});
```

The injected messages are automatically processed through the store's `injectMessage` action defined in [package/src/stores/conversationStore.ts:268-287](), which:

1. Creates a finalized message with the provided content
2. Adds it to the messages array
3. Applies filtering and merging operations
4. Triggers all registered message callbacks

The `TextInput` component uses this mechanism to inject user-submitted text messages into the conversation before sending them to the Pipecat backend. See [package/src/components/elements/TextInput.tsx:180-191]() for the implementation.

**Sources:** [package/src/hooks/usePipecatConversation.ts:56](), [package/src/components/ConversationProvider.tsx:10-16](), [package/src/stores/conversationStore.ts:268-287]()

---

## Message Callbacks

The hook supports callback registration to receive notifications when messages are added or updated. This enables custom logic such as analytics tracking, scroll management, or external state synchronization.

### Callback Registration System

```mermaid
graph TB
    subgraph "Hook Instance"
        HookA["usePipecatConversation #1<br/>with onMessageAdded"]
        HookB["usePipecatConversation #2<br/>with onMessageAdded"]
        HookC["usePipecatConversation #3<br/>no callback"]
    end
    
    subgraph "conversationStore"
        CallbackMap["messageCallbacks Map<br/>callbackId -> callback function"]
        RegisterAction["registerMessageCallback()"]
        UnregisterAction["unregisterMessageCallback()"]
    end
    
    subgraph "Store Actions"
        AddMessage["addMessage()"]
        UpdateMessage["updateLastMessage()"]
        InjectMessage["injectMessage()"]
        CallAll["callAllMessageCallbacks()"]
    end
    
    HookA -->|"useId() -> 'id-1'"| RegisterAction
    HookB -->|"useId() -> 'id-2'"| RegisterAction
    HookC -.->|"no callback"| RegisterAction
    
    RegisterAction --> CallbackMap
    
    AddMessage --> CallAll
    UpdateMessage --> CallAll
    InjectMessage --> CallAll
    
    CallAll --> CallbackMap
    CallbackMap -->|"callback('id-1')"| HookA
    CallbackMap -->|"callback('id-2')"| HookB
```

### Implementation Details

The hook uses React's `useId()` to generate a unique identifier for each hook instance, then registers its callback with the store:

```typescript
// From package/src/hooks/usePipecatConversation.ts:60-77
const callbackId = useId();

useEffect(() => {
  registerMessageCallback(callbackId, onMessageAdded);
  
  return () => {
    unregisterMessageCallback(callbackId);
  };
}, [callbackId, onMessageAdded, registerMessageCallback, unregisterMessageCallback]);
```

The store maintains a `Map<string, (message: ConversationMessage) => void>` of registered callbacks in [package/src/stores/conversationStore.ts:9]() and invokes all registered callbacks whenever a message is added or updated:

```typescript
// From package/src/stores/conversationStore.ts:114-125
const callAllMessageCallbacks = (
  callbacks: Map<string, (message: ConversationMessage) => void>,
  message: ConversationMessage,
) => {
  callbacks.forEach((callback) => {
    try {
      callback(message);
    } catch (error) {
      console.error("Error in message callback:", error);
    }
  });
};
```

### Usage Example

```typescript
function ConversationWithAnalytics() {
  const { messages } = usePipecatConversation({
    onMessageAdded: (message) => {
      // Track message in analytics
      analytics.track('message_received', {
        role: message.role,
        timestamp: message.createdAt,
        isFinal: message.final
      });
    }
  });
  
  return <div>{/* render messages */}</div>;
}
```

**Sources:** [package/src/hooks/usePipecatConversation.ts:60-77](), [package/src/stores/conversationStore.ts:9](), [package/src/stores/conversationStore.ts:114-125]()

---

## Integration with Store and Provider

The `usePipecatConversation` hook acts as a consumer layer above the conversation store and provider infrastructure. It does not directly listen to RTVI events; instead, it subscribes to processed state from the Zustand store.

### System Architecture

```mermaid
graph TB
    subgraph "RTVI Event Layer"
        Events["RTVI Events<br/>BotLlmText, UserTranscript, etc."]
    end
    
    subgraph "ConversationProvider"
        Provider["ConversationProvider<br/>package/src/components/ConversationProvider.tsx"]
        EventHandlers["useRTVIClientEvent handlers"]
    end
    
    subgraph "State Management"
        Store["conversationStore (Zustand)<br/>package/src/stores/conversationStore.ts"]
        StoreActions["Store Actions:<br/>upsertUserTranscript<br/>updateAssistantText<br/>addMessage<br/>finalizeLastMessage"]
    end
    
    subgraph "Hook Layer"
        Hook["usePipecatConversation<br/>package/src/hooks/usePipecatConversation.ts"]
    end
    
    subgraph "UI Components"
        Conversation["Conversation component"]
        Custom["Custom components"]
    end
    
    Events --> EventHandlers
    EventHandlers --> StoreActions
    StoreActions --> Store
    Store --> Hook
    Hook --> Conversation
    Hook --> Custom
    
    Provider -.->|"provides context"| Store
```

### Separation of Concerns

The architecture maintains clear separation:

1. **ConversationProvider** ([package/src/components/ConversationProvider.tsx:22-133]()) subscribes to RTVI events and translates them into store actions

2. **conversationStore** ([package/src/stores/conversationStore.ts:127-472]()) maintains the raw state including messages, text streams, and callbacks

3. **usePipecatConversation** hook processes the raw state by selecting the appropriate text stream and applying filtering/merging transformations

This separation allows:
- Multiple components to subscribe to conversation state independently
- Different text mode preferences per component
- Custom message processing without affecting the underlying store
- Easy testing of each layer in isolation

**Sources:** [package/src/hooks/usePipecatConversation.ts:1-130](), [package/src/components/ConversationProvider.tsx:1-144](), [package/src/stores/conversationStore.ts:1-473]()

---

## Usage in Components

The `Conversation` component demonstrates typical usage of the hook with text mode support:

```typescript
// From package/src/components/elements/Conversation.tsx:133
const { messages } = usePipecatConversation({ textMode });
```

The component receives a `textMode` prop and passes it to the hook, allowing users to toggle between LLM and TTS text display at runtime. The `ConversationPanel` component in [package/src/components/panels/ConversationPanel.tsx:74-83]() provides a UI toggle for this feature.

**Sources:** [package/src/components/elements/Conversation.tsx:1-264](), [package/src/components/panels/ConversationPanel.tsx:1-113]()

---

# Page: Conversation Store

# Conversation Store

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



The Conversation Store is a Zustand-based state management system that maintains the conversation history for voice AI applications. It provides centralized storage for messages, handles streaming text from both LLM and TTS sources, manages message lifecycle operations, and provides a callback mechanism for subscribing to message updates.

For information about consuming conversation state in components, see [Conversation Hooks](#5.2). For information about the context provider that connects RTVI events to the store, see [Context Providers](#5.4).

## Purpose and Scope

The Conversation Store serves as the single source of truth for conversation state in the Voice UI Kit. It handles:

- **Message storage**: Maintains an ordered list of conversation messages with support for multi-part messages
- **Text stream management**: Tracks separate text streams for LLM and TTS output to support different display modes
- **Message processing**: Automatically merges consecutive messages, filters empty messages, and maintains temporal ordering
- **Event notifications**: Provides a callback system for components to subscribe to message updates
- **Message injection**: Supports programmatic insertion of system messages or user-generated content

**Sources**: [package/src/stores/conversationStore.ts:1-473]()

## Store Architecture

The Conversation Store is implemented using Zustand, a lightweight state management library. The store is exported as `useConversationStore` and can be used as a React hook or accessed imperatively via `useConversationStore.getState()`.

```mermaid
graph TB
    subgraph "Zustand Store"
        Store["useConversationStore"]
        State["State Properties"]
        Actions["Action Methods"]
        
        Store --> State
        Store --> Actions
    end
    
    subgraph "State"
        Messages["messages: ConversationMessage[]"]
        Callbacks["messageCallbacks: Map<string, Function>"]
        LLMStreams["llmTextStreams: Map<string, string>"]
        TTSStreams["ttsTextStreams: Map<string, string>"]
        
        State --> Messages
        State --> Callbacks
        State --> LLMStreams
        State --> TTSStreams
    end
    
    subgraph "Actions"
        AddMsg["addMessage()"]
        UpdateMsg["updateLastMessage()"]
        FinalizeMsg["finalizeLastMessage()"]
        InjectMsg["injectMessage()"]
        UpsertTranscript["upsertUserTranscript()"]
        UpdateText["updateAssistantText()"]
        StartStream["startAssistantLlmStream()"]
        
        Actions --> AddMsg
        Actions --> UpdateMsg
        Actions --> FinalizeMsg
        Actions --> InjectMsg
        Actions --> UpsertTranscript
        Actions --> UpdateText
        Actions --> StartStream
    end
    
    subgraph "Integration"
        Provider["ConversationProvider"]
        Hook["usePipecatConversation"]
        Components["UI Components"]
    end
    
    Provider -->|"calls actions"| Actions
    Hook -->|"subscribes to"| State
    Components -->|"uses"| Hook
```

**Sources**: [package/src/stores/conversationStore.ts:127-472](), [package/src/components/ConversationProvider.tsx:22-133](), [package/src/hooks/usePipecatConversation.ts:52-123]()

## State Structure

The store maintains four primary state properties:

| Property | Type | Description |
|----------|------|-------------|
| `messages` | `ConversationMessage[]` | Ordered array of conversation messages after processing (merging, filtering, sorting) |
| `messageCallbacks` | `Map<string, Function>` | Registry of callbacks invoked when messages are added or updated |
| `llmTextStreams` | `Map<string, string>` | Accumulated LLM text indexed by message creation timestamp |
| `ttsTextStreams` | `Map<string, string>` | Accumulated TTS text indexed by message creation timestamp |

### Message Structure

Each `ConversationMessage` has the following structure as defined in [package/src/types/conversation.ts:9-15]():

```typescript
interface ConversationMessage {
  role: "user" | "assistant" | "system";
  final?: boolean;
  parts: ConversationMessagePart[];
  createdAt: string;
  updatedAt?: string;
}
```

Each message contains one or more `ConversationMessagePart` objects:

```typescript
interface ConversationMessagePart {
  text: string | ReactNode;
  final: boolean;
  createdAt: string;
}
```

**Sources**: [package/src/types/conversation.ts:1-21](), [package/src/stores/conversationStore.ts:7-13]()

## Text Stream Management

The store maintains separate text streams for LLM and TTS sources. This dual-stream approach enables different display modes depending on whether the application wants to show text as it's generated by the language model or as it's spoken by the text-to-speech system.

```mermaid
sequenceDiagram
    participant RTVI as "RTVI Events"
    participant Provider as "ConversationProvider"
    participant Store as "conversationStore"
    participant Streams as "Text Streams"
    participant Hook as "usePipecatConversation"
    
    RTVI->>Provider: "BotLlmStarted"
    Provider->>Store: "startAssistantLlmStream()"
    Store->>Store: "Create/update assistant message"
    
    loop LLM Streaming
        RTVI->>Provider: "BotLlmText { text }"
        Provider->>Store: "updateAssistantText(text, false, 'llm')"
        Store->>Streams: "Append to llmTextStreams[messageId]"
    end
    
    RTVI->>Provider: "BotLlmStopped"
    Provider->>Store: "finalizeLastMessage('assistant')"
    Store->>Store: "Mark message final=true"
    
    loop TTS Streaming
        RTVI->>Provider: "BotTtsText { text }"
        Provider->>Store: "updateAssistantText(text, false, 'tts')"
        Store->>Streams: "Append to ttsTextStreams[messageId]"
    end
    
    Hook->>Store: "Subscribe to messages + streams"
    Store->>Hook: "messages + llmTextStreams + ttsTextStreams"
    Hook->>Hook: "Apply textMode and create message parts"
```

The `updateAssistantText` action [package/src/stores/conversationStore.ts:358-417]() accumulates text in the appropriate stream:

- **LLM stream**: Simple concatenation of text chunks
- **TTS stream**: Adds space separators between chunks for proper word boundaries

**Sources**: [package/src/stores/conversationStore.ts:10-12](), [package/src/stores/conversationStore.ts:358-417](), [package/src/components/ConversationProvider.tsx:42-90]()

## Store Actions

The store provides eleven action methods for manipulating conversation state:

### Callback Management

| Action | Signature | Description |
|--------|-----------|-------------|
| `registerMessageCallback` | `(id: string, callback?: Function) => void` | Register a callback to be invoked when messages are added or updated |
| `unregisterMessageCallback` | `(id: string) => void` | Remove a registered callback by ID |

### Message Lifecycle

| Action | Signature | Description |
|--------|-----------|-------------|
| `clearMessages` | `() => void` | Remove all messages and clear text streams (called on connection) |
| `addMessage` | `(message: Omit<ConversationMessage, timestamps>) => void` | Add a new message with automatic timestamp generation |
| `updateLastMessage` | `(role, updates: Partial<ConversationMessage>) => void` | Update the most recent message with the given role |
| `finalizeLastMessage` | `(role) => void` | Mark the last message with the given role as final, or remove if empty |
| `removeEmptyLastMessage` | `(role) => void` | Remove the last message with the given role if it contains no content |
| `injectMessage` | `(message: { role, parts }) => void` | Insert a new message programmatically (always marked final) |

### Streaming Operations

| Action | Signature | Description |
|--------|-----------|-------------|
| `upsertUserTranscript` | `(text, final: boolean) => void` | Update or create user message from transcript data |
| `updateAssistantText` | `(text, final, source: "llm" \| "tts") => void` | Append text to the appropriate assistant text stream |
| `startAssistantLlmStream` | `() => void` | Initialize a new assistant message or prepare existing one for new LLM stream |

**Sources**: [package/src/stores/conversationStore.ts:14-44](), [package/src/stores/conversationStore.ts:133-471]()

## Message Processing Pipeline

The store applies a series of transformations to ensure messages are consistently formatted and efficiently stored. These processing steps are applied automatically after most actions:

```mermaid
flowchart LR
    Input["Raw Messages Array"]
    Sort["sortByCreatedAt()"]
    Filter["filterEmptyMessages()"]
    Merge["mergeMessages()"]
    Output["Processed Messages"]
    
    Input --> Sort
    Sort --> Filter
    Filter --> Merge
    Merge --> Output
    
    Sort -.->|"Line 50"| SortImpl["Sort by createdAt timestamp"]
    Filter -.->|"Line 61"| FilterImpl["Remove empty messages<br/>with subsequent non-empty<br/>messages of same role"]
    Merge -.->|"Line 76"| MergeImpl["Merge consecutive messages<br/>with same role if within<br/>30 seconds"]
```

### Sorting

The `sortByCreatedAt` helper [package/src/stores/conversationStore.ts:46-51]() ensures messages are chronologically ordered by comparing `createdAt` timestamps.

### Filtering

The `filterEmptyMessages` function [package/src/stores/conversationStore.ts:61-74]() removes messages that have no text content, but preserves the most recent empty message of each role to serve as placeholders for streaming updates. A message is considered empty if all its parts contain empty strings [package/src/stores/conversationStore.ts:53-59]().

### Merging

The `mergeMessages` function [package/src/stores/conversationStore.ts:76-111]() combines consecutive messages with the same role if they are created within 30 seconds of each other. This consolidates rapid-fire messages into a single coherent message. System messages are never merged.

**Sources**: [package/src/stores/conversationStore.ts:46-111](), [package/src/stores/conversationStore.ts:164-170]()

## Integration with RTVI Events

The `ConversationProvider` component listens to RTVI events from the Pipecat Client SDK and translates them into store actions. This creates a reactive pipeline from backend events to UI state:

| RTVI Event | Store Action | Behavior |
|------------|--------------|----------|
| `Connected` | `clearMessages()` | Reset conversation on new connection |
| `BotLlmStarted` | `startAssistantLlmStream()` | Initialize assistant message for LLM streaming |
| `BotLlmText` | `updateAssistantText(text, false, "llm")` | Append LLM text to stream |
| `BotLlmStopped` | `finalizeLastMessage("assistant")` | Mark assistant message as complete |
| `BotTtsStarted` | `addMessage()` (if needed) | Initialize assistant message for TTS streaming |
| `BotTtsText` | `updateAssistantText(text, false, "tts")` | Append TTS text to stream |
| `BotTtsStopped` | `finalizeLastMessage("assistant")` | Mark assistant message as complete |
| `UserStartedSpeaking` | (cleanup timeout) | Clear pending finalization timers |
| `UserTranscript` | `upsertUserTranscript(text, final)` | Update or create user message |
| `UserStoppedSpeaking` | `finalizeLastMessage("user")` (after 3s) | Finalize or remove empty user message |

The provider [package/src/components/ConversationProvider.tsx:38-121]() uses timeout-based cleanup for user transcripts to handle cases where transcription doesn't arrive after speech detection stops.

**Sources**: [package/src/components/ConversationProvider.tsx:38-121]()

## Usage Patterns

### Direct Store Access

Components can subscribe to store state using the Zustand hook pattern:

```typescript
import { useConversationStore } from "@pipecat-ai/voice-ui-kit";

// Subscribe to specific state
const messages = useConversationStore((state) => state.messages);
const llmStreams = useConversationStore((state) => state.llmTextStreams);

// Access actions
const { addMessage, clearMessages } = useConversationStore();
```

### Via usePipecatConversation Hook

The recommended approach is using `usePipecatConversation` [package/src/hooks/usePipecatConversation.ts:52-123](), which:
- Subscribes to store state
- Applies text mode filtering (LLM vs TTS)
- Processes messages for display
- Provides callback registration

```typescript
import { usePipecatConversation } from "@pipecat-ai/voice-ui-kit";

const { messages, injectMessage } = usePipecatConversation({
  textMode: "llm", // or "tts"
  onMessageAdded: (message) => {
    console.log("New message:", message);
  }
});
```

### Message Callbacks

The callback system [package/src/stores/conversationStore.ts:9](), [package/src/stores/conversationStore.ts:113-125]() allows multiple components to receive notifications when messages change:

```typescript
const { registerMessageCallback, unregisterMessageCallback } = useConversationStore();

useEffect(() => {
  const callbackId = "my-component";
  registerMessageCallback(callbackId, (message) => {
    // Handle message update
  });
  return () => unregisterMessageCallback(callbackId);
}, []);
```

The `usePipecatConversation` hook automatically manages callback registration using React's `useId()` for unique identification [package/src/hooks/usePipecatConversation.ts:61-77]().

**Sources**: [package/src/stores/conversationStore.ts:127-472](), [package/src/hooks/usePipecatConversation.ts:52-123](), [package/src/stores/conversationStore.ts:113-125]()

## Imperative Access

For scenarios outside React components, the store can be accessed imperatively:

```typescript
import { useConversationStore } from "@pipecat-ai/voice-ui-kit";

// Get current state
const currentMessages = useConversationStore.getState().messages;

// Call actions
useConversationStore.getState().addMessage({
  role: "system",
  parts: [{ text: "System notification", final: true, createdAt: new Date().toISOString() }]
});
```

This pattern is used by `ConversationProvider` [package/src/components/ConversationProvider.tsx:58-65]() to check message state synchronously when handling events.

**Sources**: [package/src/components/ConversationProvider.tsx:58-65](), [package/src/components/ConversationProvider.tsx:110-116]()

---

# Page: Context Providers

# Context Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/hooks/usePipecatConversation.mdx](docs/content/docs/hooks/usePipecatConversation.mdx)
- [package/src/components/ConversationProvider.tsx](package/src/components/ConversationProvider.tsx)
- [package/src/components/PipecatAppBase.tsx](package/src/components/PipecatAppBase.tsx)
- [package/src/hooks/usePipecatConversation.ts](package/src/hooks/usePipecatConversation.ts)
- [package/src/index.ts](package/src/index.ts)
- [package/src/stores/conversationStore.ts](package/src/stores/conversationStore.ts)
- [package/src/templates/Console/SmallWebRTCCodecSetter.tsx](package/src/templates/Console/SmallWebRTCCodecSetter.tsx)
- [package/src/types/conversation.ts](package/src/types/conversation.ts)

</details>



This document describes the React Context providers used in the voice-ui-kit to manage client instances, conversation state, and theme configuration. These providers make Pipecat client functionality and application state accessible throughout the component tree.

For information about React hooks that consume these providers, see [Connection State Hooks](#5.1) and [Conversation Hooks](#5.2). For details on the underlying conversation state management, see [Conversation Store](#5.3).

---

## Provider Hierarchy

The voice-ui-kit uses three primary context providers that are automatically configured when using `PipecatAppBase`:

```mermaid
graph TB
    App["Application Root"]
    Theme["ThemeProvider<br/>(optional)"]
    Client["PipecatClientProvider<br/>@pipecat-ai/client-react"]
    Conv["ConversationProvider<br/>@pipecat-ai/voice-ui-kit"]
    Audio["PipecatClientAudio<br/>(optional)"]
    Children["Application Components"]
    
    App --> Theme
    Theme --> Client
    Client --> Conv
    Conv --> Audio
    Conv --> Children
    
    Audio -.->|"renders audio element"| Children
```

**Provider Nesting Order (outermost to innermost):**

| Layer | Provider | Source Package | Purpose |
|-------|----------|---------------|---------|
| 1 | `ThemeProvider` | `@pipecat-ai/voice-ui-kit` | Theme configuration and persistence |
| 2 | `PipecatClientProvider` | `@pipecat-ai/client-react` | Pipecat client instance access |
| 3 | `ConversationProvider` | `@pipecat-ai/voice-ui-kit` | Conversation state management |
| 4 | `PipecatClientAudio` | `@pipecat-ai/client-react` | Audio output rendering |

**Sources:** [package/src/components/PipecatAppBase.tsx:308-321]()

---

## PipecatClientProvider

The `PipecatClientProvider` is an external provider from `@pipecat-ai/client-react` that makes the `PipecatClient` instance available to all child components.

### What It Provides

The provider exposes the initialized `PipecatClient` instance, which includes:
- Connection state and lifecycle methods
- Media device management
- Transport layer access
- Event stream subscription

### Accessing the Client

Components can access the client using hooks from `@pipecat-ai/client-react`:

```typescript
import { usePipecatClient } from "@pipecat-ai/client-react";

function MyComponent() {
  const client = usePipecatClient();
  // Access client.state, client.connect(), etc.
}
```

### Automatic Setup

When using `PipecatAppBase`, the provider is automatically configured with a client instance:

```mermaid
graph LR
    PAB["PipecatAppBase"]
    Create["createTransport()"]
    Client["new PipecatClient()"]
    Provider["PipecatClientProvider"]
    
    PAB -->|"1. creates"| Create
    Create -->|"2. initializes"| Client
    Client -->|"3. wrapped in"| Provider
    Provider -->|"4. provides to"| Children["Child Components"]
```

The client is created with the specified transport type and options [package/src/components/PipecatAppBase.tsx:217-260]().

**Sources:** [package/src/components/PipecatAppBase.tsx:308-315](), [package/src/templates/Console/SmallWebRTCCodecSetter.tsx:17]()

---

## ConversationProvider

The `ConversationProvider` is a voice-ui-kit provider that manages conversation state by listening to RTVI events from the Pipecat client and updating a Zustand store.

### Architecture

```mermaid
graph TB
    subgraph "Event Flow"
        Backend["Pipecat Backend"]
        Client["PipecatClient"]
        Events["RTVI Events"]
        
        Backend -->|"emits"| Events
        Events -->|"received by"| Client
    end
    
    subgraph "ConversationProvider"
        Provider["ConversationProvider"]
        Listeners["useRTVIClientEvent hooks"]
        Store["useConversationStore<br/>(Zustand)"]
        
        Client -->|"subscribes via"| Listeners
        Listeners -->|"updates"| Store
    end
    
    subgraph "Consumer Components"
        Hook["usePipecatConversation()"]
        Context["useConversationContext()"]
        
        Store -->|"read by"| Hook
        Provider -->|"exposes"| Context
    end
```

### Event Handling

The provider subscribes to RTVI events and updates conversation state accordingly:

| RTVI Event | Action | Store Method |
|------------|--------|--------------|
| `Connected` | Clear all messages | `clearMessages()` |
| `BotLlmStarted` | Start new assistant message | `startAssistantLlmStream()` |
| `BotLlmText` | Accumulate LLM text | `updateAssistantText(text, false, "llm")` |
| `BotLlmStopped` | Finalize assistant message | `finalizeLastMessage("assistant")` |
| `BotTtsStarted` | Ensure assistant message exists | `addMessage()` if needed |
| `BotTtsText` | Accumulate TTS text | `updateAssistantText(text, false, "tts")` |
| `BotTtsStopped` | Finalize TTS stream | `finalizeLastMessage("assistant")` |
| `UserTranscript` | Update user message | `upsertUserTranscript(text, final)` |
| `UserStartedSpeaking` | Clear cleanup timers | N/A |
| `UserStoppedSpeaking` | Finalize or remove empty message | `finalizeLastMessage("user")` |

**Sources:** [package/src/components/ConversationProvider.tsx:38-121]()

### Context Value

The provider exposes two functions through its context:

```typescript
interface ConversationContextValue {
  messages: ConversationMessage[];
  injectMessage: (message: {
    role: "user" | "assistant" | "system";
    parts: ConversationMessagePart[];
  }) => void;
}
```

**Direct Context Access:**

```typescript
import { useConversationContext } from "@pipecat-ai/voice-ui-kit";

function MyComponent() {
  const { messages, injectMessage } = useConversationContext();
  
  // Inject a custom message
  injectMessage({
    role: "system",
    parts: [{ text: "Custom message", final: true, createdAt: new Date().toISOString() }]
  });
}
```

**Recommended Hook Access:**

The `usePipecatConversation` hook provides a higher-level interface with additional features like text mode selection and message callbacks. See [Conversation Hooks](#5.2) for details.

**Sources:** [package/src/components/ConversationProvider.tsx:10-20](), [package/src/components/ConversationProvider.tsx:123-143]()

### Provider Implementation

The provider component structure:

```typescript
export const ConversationProvider = ({ children }: React.PropsWithChildren) => {
  const {
    messages,
    clearMessages,
    addMessage,
    finalizeLastMessage,
    // ... other store actions
  } = useConversationStore();

  // Subscribe to RTVI events
  useRTVIClientEvent(RTVIEvent.Connected, () => {
    clearMessages();
  });
  
  // ... additional event subscriptions

  const contextValue: ConversationContextValue = {
    messages,
    injectMessage,
  };

  return (
    <ConversationContext.Provider value={contextValue}>
      {children}
    </ConversationContext.Provider>
  );
};
```

**Sources:** [package/src/components/ConversationProvider.tsx:22-133]()

---

## ThemeProvider

The `ThemeProvider` manages theme configuration (light/dark/custom) and persists user preferences to localStorage.

### Configuration

The provider is automatically included by `PipecatAppBase` unless disabled:

```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
  // Disable automatic theme provider
  noThemeProvider={false}
  // Configure theme options
  themeProps={{
    defaultTheme: "system",
    storageKey: "voice-ui-theme"
  }}
>
  <YourApp />
</PipecatAppBase>
```

### When to Disable

Set `noThemeProvider={true}` when:
- Integrating into an application with existing theme management
- Using a custom theme provider
- The application already has `ThemeProvider` at a higher level

**Provider Wrapping Logic:**

```typescript
return noThemeProvider ? (
  clientProvider
) : (
  <ThemeProvider {...themeProps}>{clientProvider}</ThemeProvider>
);
```

**Sources:** [package/src/components/PipecatAppBase.tsx:46-49](), [package/src/components/PipecatAppBase.tsx:317-321]()

For detailed theme configuration and customization, see [Theme System](#6.1).

---

## Automatic Provider Setup

### Using PipecatAppBase

The `PipecatAppBase` component automatically configures all three providers in the correct order:

```mermaid
graph TB
    Input["PipecatAppBase Props"]
    
    subgraph "Initialization Phase"
        Transport["createTransport()<br/>from transportType"]
        Client["new PipecatClient()<br/>with transport"]
    end
    
    subgraph "Provider Setup"
        Theme["ThemeProvider<br/>(if !noThemeProvider)"]
        PCProvider["PipecatClientProvider<br/>client instance"]
        ConvProvider["ConversationProvider<br/>RTVI event handlers"]
    end
    
    subgraph "Application"
        Children["children prop<br/>(render prop or nodes)"]
        Audio["PipecatClientAudio<br/>(if !noAudioOutput)"]
    end
    
    Input --> Transport
    Transport --> Client
    Client --> Theme
    Theme --> PCProvider
    PCProvider --> ConvProvider
    ConvProvider --> Children
    ConvProvider --> Audio
```

The component handles:
1. **Transport creation** based on `transportType` prop
2. **Client initialization** with transport and options
3. **Provider nesting** in the correct order
4. **Device initialization** if `initDevicesOnMount={true}`
5. **Auto-connection** if `connectOnMount={true}`

**Sources:** [package/src/components/PipecatAppBase.tsx:217-321]()

### Render Prop Pattern

`PipecatAppBase` supports two usage patterns:

**Function Children (Render Prop):**

```typescript
<PipecatAppBase {...config}>
  {({ client, handleConnect, handleDisconnect, error }) => (
    <YourComponent
      client={client}
      onConnect={handleConnect}
      onDisconnect={handleDisconnect}
      error={error}
    />
  )}
</PipecatAppBase>
```

**Direct Children:**

```typescript
<PipecatAppBase {...config}>
  <YourComponent />
</PipecatAppBase>
```

With direct children, components access the client via hooks rather than props.

**Sources:** [package/src/components/PipecatAppBase.tsx:57-68](), [package/src/components/PipecatAppBase.tsx:288-321]()

---

## Manual Provider Setup

For advanced use cases requiring manual provider configuration:

### Basic Manual Setup

```typescript
import { PipecatClient } from "@pipecat-ai/client-js";
import { PipecatClientProvider } from "@pipecat-ai/client-react";
import { ConversationProvider, ThemeProvider } from "@pipecat-ai/voice-ui-kit";

function App() {
  const [client, setClient] = useState<PipecatClient | null>(null);

  useEffect(() => {
    // Create transport and client manually
    const transport = await createTransport("smallwebrtc", options);
    const newClient = new PipecatClient({
      transport,
      enableMic: true,
      enableCam: false,
    });
    setClient(newClient);

    return () => newClient.disconnect();
  }, []);

  if (!client) return <div>Loading...</div>;

  return (
    <ThemeProvider>
      <PipecatClientProvider client={client}>
        <ConversationProvider>
          <YourApp />
        </ConversationProvider>
      </PipecatClientProvider>
    </ThemeProvider>
  );
}
```

### Without ConversationProvider

If implementing custom conversation state management:

```typescript
<PipecatClientProvider client={client}>
  {/* Omit ConversationProvider */}
  <CustomConversationManager>
    <YourApp />
  </CustomConversationManager>
</PipecatClientProvider>
```

Components requiring conversation state (like `Conversation`, `TextInput`) will not function without `ConversationProvider`.

**Sources:** [package/src/components/PipecatAppBase.tsx:217-260]()

---

## Provider Dependencies

```mermaid
graph TB
    subgraph "External Dependencies"
        ClientReact["@pipecat-ai/client-react"]
        ClientJS["@pipecat-ai/client-js"]
    end
    
    subgraph "Voice UI Kit Providers"
        Theme["ThemeProvider"]
        Conv["ConversationProvider"]
    end
    
    subgraph "Required By"
        PAB["PipecatAppBase"]
        Hooks["usePipecatConversation<br/>useConversationContext"]
        Components["Conversation<br/>TextInput<br/>UserAudioControl"]
    end
    
    ClientJS --> ClientReact
    ClientReact -->|"provides"| PAB
    Conv -->|"requires"| ClientReact
    
    PAB -->|"configures"| Theme
    PAB -->|"configures"| Conv
    
    Hooks -->|"consume"| Conv
    Components -->|"consume"| ClientReact
    Components -->|"consume"| Conv
```

### Import Map

| Component/Hook | Requires Provider | Import From |
|----------------|------------------|-------------|
| `PipecatAppBase` | None (sets up providers) | `@pipecat-ai/voice-ui-kit` |
| `usePipecatClient` | `PipecatClientProvider` | `@pipecat-ai/client-react` |
| `useConversationContext` | `ConversationProvider` | `@pipecat-ai/voice-ui-kit` |
| `usePipecatConversation` | `ConversationProvider` | `@pipecat-ai/voice-ui-kit` |
| `useTheme` | `ThemeProvider` | `@pipecat-ai/voice-ui-kit` |
| `Conversation` | `ConversationProvider` + `PipecatClientProvider` | `@pipecat-ai/voice-ui-kit` |
| `TextInput` | `ConversationProvider` + `PipecatClientProvider` | `@pipecat-ai/voice-ui-kit` |
| `UserAudioControl` | `PipecatClientProvider` | `@pipecat-ai/voice-ui-kit` |

**Sources:** [package/src/index.ts:1-26](), [package/src/hooks/usePipecatConversation.ts:2](), [package/src/components/ConversationProvider.tsx:1-8]()

---

## Error Handling

### Provider Not Found Errors

If a component attempts to use a context provider that hasn't been mounted, it will throw an error:

```typescript
export const useConversationContext = (): ConversationContextValue => {
  const context = useContext(ConversationContext);
  if (!context) {
    throw new Error(
      "useConversation must be used within a ConversationProvider",
    );
  }
  return context;
};
```

**Common Error Scenarios:**

| Error Message | Cause | Solution |
|---------------|-------|----------|
| "useConversation must be used within a ConversationProvider" | Component using `useConversationContext` is outside `ConversationProvider` | Wrap component tree with `PipecatAppBase` or add `ConversationProvider` manually |
| Pipecat client hooks return `null` | Component is outside `PipecatClientProvider` | Ensure component is inside `PipecatAppBase` or `PipecatClientProvider` |
| Theme hooks return default values | Component is outside `ThemeProvider` | Add `ThemeProvider` or use `PipecatAppBase` with `noThemeProvider={false}` |

**Sources:** [package/src/components/ConversationProvider.tsx:135-143]()

---

## Best Practices

### 1. Use PipecatAppBase for Standard Setup

The simplest and recommended approach is to use `PipecatAppBase`, which handles all provider configuration:

```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  <YourApp />
</PipecatAppBase>
```

### 2. Disable ThemeProvider Only When Necessary

Only set `noThemeProvider={true}` if you have existing theme management. Otherwise, the built-in theme system works well with most applications.

### 3. Access Context via Hooks

Always use provided hooks (`usePipecatClient`, `usePipecatConversation`) rather than accessing contexts directly with `useContext`. Hooks provide better error messages and type safety.

### 4. Provider Order Matters

When setting up providers manually, maintain the correct nesting order:
1. `ThemeProvider` (outermost)
2. `PipecatClientProvider`
3. `ConversationProvider` (innermost)

### 5. Clean Up on Unmount

The `PipecatAppBase` automatically handles client cleanup. If managing providers manually, ensure proper cleanup:

```typescript
useEffect(() => {
  const client = new PipecatClient({ /* ... */ });
  setClient(client);
  
  return () => {
    client.disconnect();
  };
}, []);
```

**Sources:** [package/src/components/PipecatAppBase.tsx:248-252]()

---

# Page: Styling & Theming

# Styling & Theming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [examples/04-vite/src/main.tsx](examples/04-vite/src/main.tsx)

</details>



The Voice UI Kit provides a flexible styling system built on Tailwind CSS 4, CSS custom properties (CSS variables), and React context for theme state management. The system is designed to integrate seamlessly with existing applications while providing powerful customization options through design tokens, theme variants, and scoped styling strategies.

The styling system supports:
- Light/dark mode with system preference detection
- Custom theme creation through CSS variable overrides
- Scoped styles to isolate Voice UI Kit styles from application styles
- Tailwind CSS 4 integration with custom design tokens
- Optional utilities bundle for enhanced styling capabilities

For information about specific UI component styling, see [Core Components](#4). For build system CSS processing, see [Build Configuration](#8.1).
</thinking>

**Sources:** [docs/content/docs/styling.mdx:1-14](), [package/src/index.css:1-98]()

## Stylesheet Distribution

The Voice UI Kit distributes multiple stylesheet variants to support different integration strategies:

| Import Path | Description | Use Case |
|-------------|-------------|----------|
| `@pipecat-ai/voice-ui-kit/styles` | Global styles | Default integration, styles apply globally |
| `@pipecat-ai/voice-ui-kit/styles.scoped` | Scoped styles with `.vkui-root` prefix | Isolate Voice UI Kit styles from application styles |
| `@pipecat-ai/voice-ui-kit/utilities` | Optional utility classes | Additional design tokens and helper classes |
| `@pipecat-ai/voice-ui-kit/themes/terminal` | Terminal theme variant | Pre-built theme with custom color scheme |

### Global Styles Setup

Import the global styles in your application's CSS file or layout component:

```css
/* In global.css */
@import "@pipecat-ai/voice-ui-kit/styles";
```

Or in a React component:

```tsx
// In layout.tsx or app root
import "@pipecat-ai/voice-ui-kit/styles";
```

### Scoped Styles Setup

When you need to isolate Voice UI Kit styles from your application's styles, use the scoped variant:

```css
/* In global.css */
@import "@pipecat-ai/voice-ui-kit/styles.scoped";
```

Then wrap Voice UI Kit components with the `.vkui-root` class:

```tsx
<div className="vkui-root">
  <ConsoleTemplate {...props} />
</div>
```

All Voice UI Kit utility classes are prefixed with `vkui:` when using scoped styles:

```tsx
<span className="vkui:flex">Scoped utility class</span>
```

**Sources:** [docs/content/docs/styling.mdx:17-58](), [docs/content/docs/styling.mdx:344-366]()

## Theme System Architecture

The Voice UI Kit implements a multi-layer theming system built on CSS custom properties, Tailwind CSS 4, and React context for theme state management.

### Theme Management Flow

Title: **Theme State Management and Persistence**

```mermaid
graph TD
    ThemeProvider["ThemeProvider\n(src/components/ThemeProvider.tsx)"] --> ThemeContext["ThemeProviderContext"]
    ThemeContext --> useTheme["useTheme() hook"]
    useTheme --> Components["UI Components"]
    
    ThemeProvider --> localStorage["localStorage\n(voice-ui-kit-theme)"]
    ThemeProvider --> documentElement["document.documentElement"]
    documentElement --> CSSClasses["CSS Classes\n(.light/.dark)"]
    
    SystemTheme["window.matchMedia\n(prefers-color-scheme: dark)"] --> ThemeProvider
    
    CSSVariables["CSS Custom Properties\n(--color-*, --font-*)"] --> TailwindCSS["Tailwind CSS 4"]
    TailwindCSS --> Components
    
    CSSClasses --> CSSVariables
    
    subgraph "Theme States"
        LightTheme["light"]
        DarkTheme["dark"] 
        SystemTheme2["system"]
    end
    
    ThemeProvider --> LightTheme
    ThemeProvider --> DarkTheme
    ThemeProvider --> SystemTheme2
```

**Sources:** [package/src/components/ThemeProvider.tsx:1-93](), [package/src/index.css:1-98]()

### ThemeProvider Component

The `ThemeProvider` component wraps your application to enable theme management. It handles:
- Theme state management using React Context
- localStorage persistence of theme preferences
- System preference detection via `window.matchMedia()`
- Dynamic CSS class application to `document.documentElement`

#### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `children` | `React.ReactNode` | Required | Application children to render |
| `defaultTheme` | `Theme` | `"system"` | Initial theme: "light", "dark", or "system" |
| `storageKey` | `string` | `"voice-ui-kit-theme"` | localStorage key for persistence |
| `disableStorage` | `boolean` | `false` | Disable localStorage persistence |

The system supports three theme modes defined in the `Theme` type:
- `"light"` - Explicit light mode
- `"dark"` - Explicit dark mode  
- `"system"` - Follows browser/OS preference

Title: **ThemeProvider Props and State Flow**

```mermaid
graph LR
    ThemeProviderProps["ThemeProviderProps"] --> ThemeProvider["ThemeProvider"]
    ThemeProvider --> ThemeProviderState["ThemeProviderState"]
    
    subgraph "Input Props"
        children["children"]
        defaultTheme["defaultTheme"]
        storageKey["storageKey"]
        disableStorage["disableStorage"]
    end
    
    subgraph "Exposed State"
        theme["theme: Theme"]
        resolvedTheme["resolvedTheme: 'dark'|'light'"]
        setTheme["setTheme: (theme) => void"]
    end
    
    ThemeProviderProps --> children
    ThemeProviderProps --> defaultTheme
    ThemeProviderProps --> storageKey
    ThemeProviderProps --> disableStorage
    
    ThemeProviderState --> theme
    ThemeProviderState --> resolvedTheme  
    ThemeProviderState --> setTheme
```

**Sources:** [package/src/components/ThemeProvider.tsx:3-15](), [docs/content/docs/styling.mdx:143-188]()

## CSS Variables and Design Tokens

The theming system uses CSS custom properties as design tokens, organized into semantic color categories, typography tokens, and utility variables. These tokens are defined in [package/src/index.css:1-98]().

### Color System Structure

The color system uses semantic naming to support consistent theming across light and dark modes:

| Variable | Purpose | Light Default | Dark Default |
|----------|---------|---------------|--------------|
| `--color-background` | Main background | `oklch(1 0 0)` | `oklch(0.141 0.005 285.823)` |
| `--color-foreground` | Main text | `oklch(0.141 0.005 285.823)` | `oklch(0.985 0 0)` |
| `--color-primary` | Primary actions | `oklch(0.21 0.006 285.885)` | `oklch(0.92 0.004 286.32)` |
| `--color-primary-foreground` | Primary text | `oklch(0.985 0 0)` | `oklch(0.21 0.006 285.885)` |
| `--color-secondary` | Secondary elements | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |
| `--color-muted` | Subdued content | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |
| `--color-border` | Element borders | `oklch(0.92 0.004 286.32)` | `oklch(1 0 0 / 10%)` |
| `--color-input` | Input backgrounds | `oklch(0.967 0.001 286.375)` | `oklch(1 0 0 / 15%)` |
| `--color-ring` | Focus rings | `oklch(0.21 0.006 285.885)` | `oklch(0.92 0.004 286.32)` |
| `--color-accent` | Accent elements | `oklch(0.967 0.001 286.375)` | `oklch(0.274 0.006 286.033)` |

### Typography and Layout Tokens

Title: **Design Token Organization in index.css**

```mermaid
graph TB
    StaticTokens["@theme static\n(line 5-21)"] --> FontTokens["Font Tokens"]
    StaticTokens --> ShadowTokens["Shadow Tokens"]
    StaticTokens --> RadiusTokens["Radius Tokens"]
    
    FontTokens --> fontSans["--font-sans:\nGeist, Inter, system-ui"]
    FontTokens --> fontMono["--font-mono:\nGeist Mono, SF Mono, Consolas"]
    
    ShadowTokens --> shadowXshort["--shadow-xshort"]
    ShadowTokens --> shadowShort["--shadow-short"]
    ShadowTokens --> shadowLong["--shadow-long"]
    ShadowTokens --> shadowXlong["--shadow-xlong"]
    
    RadiusTokens --> radiusLg["--radius-lg: 0.5rem"]
    RadiusTokens --> radiusMd["--radius-md: 0.375rem"]
    RadiusTokens --> radiusSm["--radius-sm: 0.25rem"]
    
    RootTokens[":root\n(line 23-49)"] --> heightPanelHeader["--height-panel-header: 40px"]
    RootTokens --> radiusPanel["--radius-panel: var(--radius-sm)"]
```

Additional layout tokens defined in `:root`:
- `--height-panel-header` - Standard panel header height
- `--radius-panel` - Panel border radius
- `--color-*` variables - Full semantic color palette

**Sources:** [package/src/index.css:5-49]()

### Dark Theme Overrides

Dark theme values are applied via the `.dark` CSS class, which overrides the default light theme variables:

Title: **Dark Theme Variable Override Mechanism**

```mermaid
graph LR
    DarkClass[".dark\n(line 51-79)"] --> ColorOverrides["Color Variable Overrides"]
    
    subgraph "Key Dark Overrides"
        bgDark["--color-background:\noklch(0.141...)"]
        fgDark["--color-foreground:\noklch(0.985...)"] 
        borderDark["--color-border:\noklch(1 0 0 / 10%)"]
        inputDark["--color-input:\noklch(1 0 0 / 15%)"]
        primaryDark["--color-primary:\noklch(0.92...)"]
    end
    
    ColorOverrides --> bgDark
    ColorOverrides --> fgDark
    ColorOverrides --> borderDark
    ColorOverrides --> inputDark
    ColorOverrides --> primaryDark
```

The `.dark` class overrides approximately 20 color variables while preserving typography and layout tokens.

**Sources:** [package/src/index.css:51-79]()

## useTheme Hook

The `useTheme` hook provides access to theme state and controls within any component rendered inside `ThemeProvider`.

### Hook Returns

```mermaid
graph TD
    useTheme["useTheme()\n(src/components/ThemeProvider.tsx:85-92)"] --> Returns["Return Object"]
    
    subgraph "Returned Values"
        theme["theme: Theme\n(current setting)"]
        setTheme["setTheme: (theme) => void\n(update function)"]
        resolvedTheme["resolvedTheme: 'dark'|'light'\n(computed value)"]
    end
    
    Returns --> theme
    Returns --> setTheme
    Returns --> resolvedTheme
    
    ErrorHandling["Error: useTheme must be\nused within ThemeProvider"] --> useTheme
```

The `useTheme` hook provides:
- `theme` - Current theme setting ("light", "dark", or "system")
- `setTheme` - Function to change theme with localStorage persistence
- `resolvedTheme` - Actual computed theme ("light" or "dark"), resolves "system" to actual value

### Usage Example

```tsx
import { useTheme } from "@pipecat-ai/voice-ui-kit";

export function ThemeToggle() {
  const { theme, resolvedTheme, setTheme } = useTheme();
  
  return (
    <div>
      <p>Current: {theme} (resolved: {resolvedTheme})</p>
      <button onClick={() => setTheme("light")}>Light</button>
      <button onClick={() => setTheme("dark")}>Dark</button>
      <button onClick={() => setTheme("system")}>System</button>
    </div>
  );
}
```

**Sources:** [package/src/components/ThemeProvider.tsx:85-92](), [docs/content/docs/styling.mdx:190-209]()

### Theme Persistence and System Detection

The `ThemeProvider` component handles localStorage persistence and system preference detection through two `useEffect` hooks:

Title: **Theme Persistence and System Detection Flow**

```mermaid
graph TB
    Component["ThemeProvider"] --> useEffect1["useEffect 1:\nInitialize from localStorage\n(line 34-41)"]
    Component --> useEffect2["useEffect 2:\nDOM Class Management\n(line 43-76)"]
    
    useEffect1 --> localStorage2["localStorage.getItem\n(storageKey)"]
    localStorage2 --> setTheme2["setTheme(storedTheme)"]
    
    useEffect2 --> resolvedTheme2["Calculate resolvedTheme"]
    resolvedTheme2 --> systemCheck{"theme === 'system'?"}
    
    systemCheck -->|Yes| matchMedia["window.matchMedia\n(prefers-color-scheme: dark)"]
    systemCheck -->|No| useTheme["Use theme value"]
    
    matchMedia --> matches["matches property"]
    matches --> DarkResult["'dark'"]
    matches --> LightResult["'light'"]
    
    DarkResult --> addClass["root.classList.add('dark')"]
    LightResult --> addClass2["root.classList.add('light')"]
    useTheme --> addClass3["root.classList.add(theme)"]
```

**Sources:** [package/src/components/ThemeProvider.tsx:34-76]()

## Tailwind CSS 4 Integration

The Voice UI Kit uses Tailwind CSS 4 with custom design tokens and utility classes to provide a consistent styling foundation.

### Custom Variant Definition

The system defines a custom Tailwind variant for dark mode styling in [package/src/index.css:1-3]():

```css
@custom-variant dark (&:is(.dark *));
```

This creates a `dark:` variant that applies styles when an element is within a `.dark` container, enabling component-level dark mode without requiring global theme changes.

### Custom Utility Classes

The Voice UI Kit defines custom utility classes for common styling patterns not available in standard Tailwind:

| Utility Class | Purpose | Equivalent Tailwind Classes |
|---------------|---------|----------------------------|
| `shadow-xshort` | Extra short shadow | Custom shadow token |
| `shadow-short` | Short shadow | Custom shadow token |
| `shadow-long` | Long shadow | Custom shadow token |
| `shadow-xlong` | Extra long shadow | Custom shadow token |
| `button-sm` | Small button sizing | Custom button size token |
| `button-md` | Medium button sizing | Custom button size token |
| `button-lg` | Large button sizing | Custom button size token |
| `button-xl` | Extra large button sizing | Custom button size token |
| `text-mono-upper` | Monospace uppercase text | `font-mono font-bold text-xs uppercase tracking-wider leading-none` |

### The cn() Utility Function

The Voice UI Kit provides a `cn()` utility function for intelligently merging Tailwind class names, including custom tokens:

```tsx
import { cn } from "@pipecat-ai/voice-ui-kit";

// Properly merges shadow classes
<Card className={cn("shadow-short", className)} />

// Properly merges button sizing
<Button className={cn("button-lg", customClasses)} />
```

The `cn()` function uses `tailwind-merge` internally to handle:
- Custom shadow classes (`shadow-xshort`, `shadow-short`, etc.)
- Custom button sizing classes (`button-sm`, `button-md`, etc.)
- Standard Tailwind utilities
- Custom className props passed to components

This ensures that when developers pass custom classes to components, they merge correctly without conflicts.

**Sources:** [docs/content/docs/styling.mdx:381-408]()

### Base Layer Configuration

Tailwind base styles apply theme variables globally in [package/src/index.css:81-91]():

Title: **Tailwind Base Layer Application**

```mermaid
graph TB
    BaseLayer["@layer base\n(line 81-91)"] --> GlobalStyles["Global Element Styles"]
    GlobalStyles --> AllElements["* selector"]
    GlobalStyles --> RootElement[":root selector"]
    
    AllElements --> borderBorder["@apply border-border"]
    AllElements --> outlineRing["@apply outline-ring/50"]
    
    RootElement --> textForeground["@apply text-foreground"]
    RootElement --> bgBackground["@apply bg-background"]
    RootElement --> fontSans["@apply font-sans"]
    RootElement --> fontSmoothing["antialiased,\n-webkit-font-smoothing,\n-moz-osx-font-smoothing"]
```

**Sources:** [package/src/index.css:81-91]()

### Component Layer Utilities

The system provides component-layer utility classes for text styling in [package/src/index.css:93-97]():

```css
@layer components {
  .text-mono-upper {
    @apply font-mono font-bold text-xs uppercase tracking-wider leading-none;
  }
}
```

**Sources:** [package/src/index.css:93-97]()
</thinking>

### Optional Utilities Bundle

The Voice UI Kit provides an optional `utilities` CSS bundle that includes:
- Additional design tokens for advanced styling
- Helper classes for scanlines, grid/stripe backgrounds
- Sizing shortcuts used by components and examples
- Layout utilities for common composition patterns

Import the utilities bundle after the base styles:

```css
@import "@pipecat-ai/voice-ui-kit/styles";
@import "@pipecat-ai/voice-ui-kit/utilities";
```

**Sources:** [docs/content/docs/styling.mdx:329-342]()

## Custom Themes

The Voice UI Kit supports custom theme creation through CSS variable overrides and custom theme files. The system ships with a minimal default theme designed to be extended.

### Creating a Custom Theme

Custom themes are created by defining a CSS class that overrides the theme's CSS variables:

Title: **Custom Theme Structure**

```mermaid
graph TB
    CustomTheme["Custom Theme File\n(my-theme.css)"] --> CustomVariant["@custom-variant\nmytheme declaration"]
    CustomTheme --> ThemeBlock["@theme block\n(optional)"]
    CustomTheme --> ThemeClass[".mytheme class"]
    
    ThemeBlock --> Keyframes["Local keyframes"]
    ThemeBlock --> Shadows["Custom shadows"]
    
    ThemeClass --> FontVars["Font Variables\n--font-sans, --font-mono"]
    ThemeClass --> ColorVars["Color Variables\n--color-*, --color-*-foreground"]
    ThemeClass --> LayoutVars["Layout Variables\n--radius-*, --shadow-*"]
```

Example custom theme definition:

```css
/* my-theme.css */
@custom-variant mytheme (&:is(.mytheme *));

@theme {
  /* Optional: local keyframes, shadows, etc. */
}

.mytheme {
  --font-sans: system-ui, sans-serif;
  --font-mono: ui-monospace, SFMono-Regular, Menlo, monospace;

  --color-background: #000;
  --color-foreground: #e5e7eb;
  --color-primary: #22c55e;
  --color-secondary: #14532d;
  --color-border: #22c55e;
  --color-input: #0f172a;
  --color-accent: color-mix(in srgb, var(--color-primary) 10%, transparent);
  --color-accent-foreground: var(--color-foreground);
}
```

Apply the theme by adding the class to a container:

```tsx
import "@pipecat-ai/voice-ui-kit/styles";
import "./my-theme.css";

export function App() {
  return (
    <div className="mytheme">
      {/* Your app content */}
    </div>
  );
}
```

**Sources:** [docs/content/docs/styling.mdx:211-248]()

### Pre-Built Theme: Terminal

The Voice UI Kit includes a pre-built "terminal" theme with a retro computing aesthetic:

```css
@import "@pipecat-ai/voice-ui-kit/styles"; 
@import "@pipecat-ai/voice-ui-kit/themes/terminal";
```

Theme files are primarily CSS variable overrides that provide alternative color schemes and styling tokens.

**Sources:** [docs/content/docs/styling.mdx:315-327]()

### Switching Themes at Runtime

Themes can be switched programmatically using the `ThemeProvider` and `useTheme` hook:

#### Global Theme Switching

```tsx
import { ThemeProvider, useTheme } from "@pipecat-ai/voice-ui-kit";

export default function App() {
  return (
    <ThemeProvider defaultTheme="system">
      <ThemeToggle />
      <YourApp />
    </ThemeProvider>
  );
}

function ThemeToggle() {
  const { theme, resolvedTheme, setTheme } = useTheme();
  return (
    <div>
      <span>current: {resolvedTheme}</span>
      <button onClick={() => setTheme("light")}>Light</button>
      <button onClick={() => setTheme("dark")}>Dark</button>
      <button onClick={() => setTheme("system")}>System</button>
    </div>
  );
}
```

#### Scoped Theme Switching

When using scoped styles, apply the theme class to the `.vkui-root` element:

```tsx
import "@pipecat-ai/voice-ui-kit/styles.scoped";
import { ThemeProvider, useTheme } from "@pipecat-ai/voice-ui-kit";

function ScopedRoot() {
  const { resolvedTheme } = useTheme();
  return (
    <div className={`vkui-root ${resolvedTheme}`}>
      <YourApp />
    </div>
  );
}
```

**Sources:** [docs/content/docs/styling.mdx:250-314]()

## Customization Guide

### Application-Level Theme Customization

Applications can extend or override theme variables by importing the base styles and defining custom CSS:

```mermaid
graph TD
    AppLayout["Application Layout"] --> ImportBase["Import @pipecat-ai/voice-ui-kit/styles.css"]
    AppLayout --> CustomCSS["Custom globals.css"]
    
    CustomCSS --> ThemeInline["@theme inline"]
    ThemeInline --> OverrideVars["Override CSS Variables"]
    
    subgraph "Override Examples"
        colorBg["--color-background: var(--background)"]
        colorFg["--color-foreground: var(--foreground)"]
        fontSans2["--font-sans: var(--font-geist-sans)"]
    end
    
    OverrideVars --> colorBg
    OverrideVars --> colorFg
    OverrideVars --> fontSans2
```

**Sources:** [examples/01-console/src/app/layout.tsx:6](), [examples/01-console/src/app/globals.css:8-13]()

### Font Family Customization

Applications can define custom font families using CSS variables:

| Variable | Purpose | Example Override |
|----------|---------|------------------|
| `--font-sans` | Sans-serif font stack | `var(--font-geist-sans)` |
| `--font-mono` | Monospace font stack | `var(--font-geist-mono)` |

### Color Scheme Extensions

Applications can extend the color system by:
1. Defining custom CSS variables in `@theme inline` blocks
2. Using `@media (prefers-color-scheme: dark)` for system-aware defaults
3. Mapping application-specific colors to theme variables

**Sources:** [examples/01-console/src/app/globals.css:15-21]()

## Best Practices

### Theme Provider Setup

Always wrap your application root with `ThemeProvider`:

- Place `ThemeProvider` high in the component tree
- Import the base stylesheet before custom styles
- Use the `useTheme` hook only within `ThemeProvider` context

### CSS Variable Naming

Follow the established naming conventions:
- `--color-*` for color tokens
- `--font-*` for typography tokens  
- `--shadow-*` for shadow definitions
- `--radius-*` for border radius values

### Component Styling

When creating custom components:
- Use Tailwind utility classes that reference theme variables
- Leverage the `dark:` variant for dark mode styles
- Reference semantic color names rather than specific color values

**Sources:** [src/components/ThemeProvider.tsx:1-93](), [src/index.css:1-98]()

---

# Page: Theme System

# Theme System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [examples/04-vite/src/main.tsx](examples/04-vite/src/main.tsx)
- [package/package.json](package/package.json)

</details>



This document describes the theme management system in Voice UI Kit, including the `ThemeProvider` component for theme context, the `useTheme` hook for theme access and control, theme persistence via localStorage, and support for light, dark, and custom themes. For details on the CSS architecture and variable system, see [CSS Architecture](#6.2). For guidance on creating custom themes, see [Custom Themes](#6.4).

---

## Overview

The theme system provides centralized theme management through React Context. It handles theme selection, persistence, and application across all Voice UI Kit components. The system supports three modes:

| Theme Mode | Description | Use Case |
|------------|-------------|----------|
| `light` | Light color scheme | Default, daytime use |
| `dark` | Dark color scheme | Low-light environments |
| Custom | User-defined themes | Brand-specific styling |

The system automatically persists theme preferences to `localStorage` and applies theme classes to the document root, enabling CSS variable-based styling throughout the component tree.

**Sources**: [CHANGELOG.md:71-73]()

---

## ThemeProvider Component

The `ThemeProvider` is a React context provider that manages theme state and provides theme control functions to descendant components. It wraps the application or specific component subtrees to enable theme functionality.

### Component Structure

```mermaid
graph TB
    App["Application Root"]
    TP["ThemeProvider"]
    TC["ThemeContext"]
    LocalStorage["localStorage"]
    DOMRoot["document.documentElement"]
    
    App --> TP
    TP --> TC
    TC -->|"provides"| ThemeState["theme: string<br/>setTheme: function"]
    TP -->|"reads on mount"| LocalStorage
    TP -->|"writes on change"| LocalStorage
    TP -->|"applies class"| DOMRoot
    
    subgraph "Consumer Components"
        PAB["PipecatAppBase"]
        Templates["Templates"]
        Primitives["UI Primitives"]
    end
    
    TC -->|"consumed by"| PAB
    TC -->|"consumed by"| Templates
    TC -->|"consumed by"| Primitives
```

**Sources**: [CHANGELOG.md:71-73](), [examples/04-vite/src/main.tsx:54]()

### Usage Pattern

The `ThemeProvider` is automatically included when using `PipecatAppBase` or templates. For manual integration:

```tsx
import { ThemeProvider } from '@pipecat-ai/voice-ui-kit';

function App() {
  return (
    <ThemeProvider defaultTheme="dark">
      {/* Your components */}
    </ThemeProvider>
  );
}
```

### Props

| Prop | Type | Default | Description |
|------|------|---------|-------------|
| `defaultTheme` | `string` | `"light"` | Initial theme name if none stored |
| `storageKey` | `string` | `"voice-ui-kit-theme"` | localStorage key for persistence |
| `children` | `ReactNode` | Required | Child components |

### Disabling Theme Provider

`PipecatAppBase` accepts a `noThemeProvider` prop to disable automatic theme wrapping, useful when providing your own theme management:

```tsx
<PipecatAppBase
  noThemeProvider
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
>
  {/* Theme provider disabled */}
</PipecatAppBase>
```

**Sources**: [CHANGELOG.md:101](), [examples/04-vite/src/main.tsx:54]()

---

## useTheme Hook

The `useTheme` hook provides access to the current theme state and theme control functions. It must be used within a `ThemeProvider` context.

### Hook Interface

```mermaid
graph LR
    Component["Component using useTheme"]
    Hook["useTheme()"]
    Context["ThemeContext"]
    
    Component -->|"calls"| Hook
    Hook -->|"reads from"| Context
    Hook -->|"returns"| API["&#123; theme, setTheme &#125;"]
    
    API -->|"current theme"| Component
    Component -->|"change theme"| SetTheme["setTheme(newTheme)"]
    SetTheme -->|"updates"| Context
```

**Sources**: [CHANGELOG.md:71]()

### Return Values

| Property | Type | Description |
|----------|------|-------------|
| `theme` | `string` | Current active theme name |
| `setTheme` | `(theme: string) => void` | Function to change theme |

### Example Usage

```tsx
import { useTheme } from '@pipecat-ai/voice-ui-kit';

function ThemeToggle() {
  const { theme, setTheme } = useTheme();
  
  const toggleTheme = () => {
    setTheme(theme === 'light' ? 'dark' : 'light');
  };
  
  return (
    <button onClick={toggleTheme}>
      Current theme: {theme}
    </button>
  );
}
```

### Custom Theme Names

The provider supports arbitrary theme names beyond `light` and `dark`, enabling brand-specific themes:

```tsx
function ThemeSelector() {
  const { theme, setTheme } = useTheme();
  
  return (
    <select value={theme} onChange={e => setTheme(e.target.value)}>
      <option value="light">Light</option>
      <option value="dark">Dark</option>
      <option value="corporate">Corporate Blue</option>
      <option value="neon">Neon</option>
    </select>
  );
}
```

**Sources**: [CHANGELOG.md:71-72]()

---

## Theme Persistence

The theme system automatically persists the selected theme to `localStorage` and restores it on subsequent page loads, ensuring theme consistency across sessions.

### Persistence Flow

```mermaid
sequenceDiagram
    participant User
    participant Component
    participant useTheme
    participant ThemeProvider
    participant LocalStorage
    participant DOM
    
    Note over ThemeProvider,LocalStorage: Initial Load
    ThemeProvider->>LocalStorage: Read stored theme
    LocalStorage-->>ThemeProvider: Return "dark" or null
    ThemeProvider->>DOM: Apply theme class
    
    Note over User,DOM: User Changes Theme
    User->>Component: Click theme toggle
    Component->>useTheme: setTheme("dark")
    useTheme->>ThemeProvider: Update context
    ThemeProvider->>LocalStorage: Write "dark"
    ThemeProvider->>DOM: Update class to "dark"
    DOM-->>User: UI updates with new theme
```

**Sources**: [CHANGELOG.md:71-73]()

### Storage Implementation

| Aspect | Implementation |
|--------|----------------|
| Storage Key | `voice-ui-kit-theme` (configurable) |
| Storage Method | `localStorage.setItem()` / `getItem()` |
| Fallback | Uses `defaultTheme` if no stored value |
| Format | Plain string (theme name) |

### DOM Application

The theme is applied as a class on `document.documentElement`:

```html
<!-- Light theme -->
<html class="light">

<!-- Dark theme -->
<html class="dark">

<!-- Custom theme -->
<html class="corporate">
```

This enables CSS selectors to target theme-specific styles using class-based selectors.

---

## Theme File Distribution

Voice UI Kit distributes pre-built theme CSS files that can be imported individually or bundled with your application.

### Available Theme Files

```mermaid
graph TB
    ThemesDir["dist/themes/"]
    
    Light["light.css<br/>Light theme variables"]
    Dark["dark.css<br/>Dark theme variables"]
    Custom["custom-*.css<br/>Additional themes"]
    
    ThemesDir --> Light
    ThemesDir --> Dark
    ThemesDir --> Custom
    
    Import1["Import Pattern:<br/>import '@pipecat-ai/voice-ui-kit/themes/dark.css'"]
    Import2["Package Export:<br/>@pipecat-ai/voice-ui-kit/themes/*"]
    
    Light -.-> Import1
    Dark -.-> Import1
    ThemesDir -.-> Import2
```

**Sources**: [package/package.json:38]()

### Import Syntax

Theme files are accessible via package exports:

```tsx
// Import specific theme
import '@pipecat-ai/voice-ui-kit/themes/dark.css';
import '@pipecat-ai/voice-ui-kit/themes/light.css';
```

Each theme file contains CSS variable definitions scoped to the theme class:

```css
/* Example theme structure */
.dark {
  --background: 222.2 84% 4.9%;
  --foreground: 210 40% 98%;
  --primary: 217.2 91.2% 59.8%;
  /* ... more variables */
}
```

---

## Integration with PipecatAppBase

`PipecatAppBase` automatically wraps children with `ThemeProvider` unless explicitly disabled. This ensures all Voice UI Kit components have access to theme context without manual setup.

### Default Behavior

```mermaid
graph TB
    PAB["PipecatAppBase"]
    TP["ThemeProvider (auto-wrapped)"]
    Children["Child Components"]
    
    PAB -->|"wraps with"| TP
    TP -->|"provides context to"| Children
    
    Props["noThemeProvider: false (default)"]
    Props -.->|"controls"| PAB
```

### Manual Theme Management

When using `noThemeProvider={true}`, you must provide your own theme management:

```tsx
import { ThemeProvider, PipecatAppBase } from '@pipecat-ai/voice-ui-kit';

function App() {
  return (
    <ThemeProvider defaultTheme="dark">
      <PipecatAppBase noThemeProvider transportType="smallwebrtc">
        {/* Your components */}
      </PipecatAppBase>
    </ThemeProvider>
  );
}
```

**Sources**: [CHANGELOG.md:101](), [examples/04-vite/src/main.tsx:54]()

---

## Theme Demonstration Example

The `05-themes` example demonstrates custom theme implementation with brand-specific styling, custom fonts, and theme selection UI. It showcases how to extend the base theme system with application-specific themes.

**Sources**: [CHANGELOG.md:73]()

---

## Theme System Architecture

The following diagram shows how theme state flows through the system:

```mermaid
graph TB
    subgraph "Theme Management Layer"
        TP["ThemeProvider"]
        TC["ThemeContext"]
        LS["localStorage"]
    end
    
    subgraph "Access Layer"
        UT["useTheme hook"]
    end
    
    subgraph "Application Layer"
        PAB["PipecatAppBase<br/>(auto-wraps with ThemeProvider)"]
        Templates["ConsoleTemplate<br/>WidgetTemplate"]
        Components["UserAudioControl<br/>Conversation<br/>UI Primitives"]
    end
    
    subgraph "Styling Layer"
        DOM["document.documentElement<br/>(theme class applied)"]
        CSS["CSS Variables<br/>(theme-scoped)"]
        ThemeFiles["dist/themes/*.css<br/>(theme definitions)"]
    end
    
    TP --> TC
    TP -->|"persists to"| LS
    TP -->|"applies class to"| DOM
    
    TC -->|"consumed by"| UT
    UT -->|"used in"| Components
    UT -->|"used in"| Templates
    
    PAB -->|"wraps with"| TP
    
    DOM -->|"activates"| CSS
    ThemeFiles -->|"defines"| CSS
    CSS -->|"styles"| Components
    CSS -->|"styles"| Templates
```

**Sources**: [CHANGELOG.md:71-73](), [CHANGELOG.md:101](), [package/package.json:38](), [examples/04-vite/src/main.tsx:54]()

---

# Page: CSS Architecture

# CSS Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [package/package.json](package/package.json)

</details>



This document describes the CSS distribution strategy, variable system, and build pipeline for the Voice UI Kit. It covers how styles are organized, bundled, and made available for different integration scenarios.

For information about using the theme system and switching themes at runtime, see [Theme System](#6.1). For details on Tailwind CSS integration and utility classes, see [Tailwind Integration](#6.3). For creating custom themes, see [Custom Themes](#6.4).

---

## Distribution Strategy

The Voice UI Kit distributes CSS in multiple formats to support different integration patterns. All variants are built from the same source files but processed differently during the build pipeline.

### Export Structure

```mermaid
graph TB
    Source["Source CSS Files<br/>package/src/css/"]
    
    Build["Build Pipeline<br/>Tailwind CSS 4 + PostCSS"]
    
    Global["dist/voice-ui-kit.css<br/>Global Styles"]
    Scoped["dist/voice-ui-kit-scoped.css<br/>Scoped to .vkui-root"]
    Themes["dist/themes/*.css<br/>Theme Variants"]
    Utils["dist/utilities.css<br/>Utility Classes"]
    
    Source --> Build
    Build --> Global
    Build --> Scoped
    Build --> Themes
    Build --> Utils
    
    Export1["@pipecat-ai/voice-ui-kit/styles"]
    Export2["@pipecat-ai/voice-ui-kit/styles.scoped"]
    Export3["@pipecat-ai/voice-ui-kit/themes/*"]
    Export4["@pipecat-ai/voice-ui-kit/utilities"]
    
    Global --> Export1
    Scoped --> Export2
    Themes --> Export3
    Utils --> Export4
```

**Sources:** [package/package.json:34-39]()

### Global vs Scoped Styles

The package provides two main CSS distributions:

| Distribution | Selector Scope | Use Case |
|-------------|----------------|----------|
| `voice-ui-kit.css` | `:root` | App-wide integration, single design system |
| `voice-ui-kit-scoped.css` | `.vkui-root` | Isolated widget, multiple design systems |

**Global styles** apply to the entire document. CSS variables are defined on `:root`, and utility classes work anywhere in the DOM tree:

```css
/* Global import */
@import "@pipecat-ai/voice-ui-kit/styles";

/* Variables available globally */
:root {
  --color-primary: ...;
  --color-background: ...;
}

/* Classes work anywhere */
.dark {
  --color-primary: ...;
}
```

**Scoped styles** require a `.vkui-root` container. All selectors are prefixed with `.vkui-root`, and CSS variables are scoped to that container:

```css
/* Scoped import */
@import "@pipecat-ai/voice-ui-kit/styles.scoped";

/* Variables scoped to container */
.vkui-root {
  --color-primary: ...;
  --color-background: ...;
}

/* Classes only work inside .vkui-root */
.vkui-root.dark {
  --color-primary: ...;
}
```

**Sources:** [docs/content/docs/styling.mdx:343-366](), [CHANGELOG.md:86-87]()

### Integration Patterns

```mermaid
graph LR
    subgraph "Application Layer"
        App["Application Code"]
        AppCSS["App Styles"]
    end
    
    subgraph "Global Integration"
        GlobalImport["import styles"]
        GlobalVars[":root variables"]
        GlobalClasses["Utility classes<br/>everywhere"]
    end
    
    subgraph "Scoped Integration"
        ScopedImport["import styles.scoped"]
        ScopedRoot[".vkui-root container"]
        ScopedVars["Scoped variables"]
        ScopedClasses["Utility classes<br/>inside .vkui-root only"]
    end
    
    App --> GlobalImport
    App --> ScopedImport
    
    GlobalImport --> GlobalVars
    GlobalVars --> GlobalClasses
    
    ScopedImport --> ScopedRoot
    ScopedRoot --> ScopedVars
    ScopedVars --> ScopedClasses
    
    AppCSS -.->|"no conflict"| ScopedVars
    AppCSS -.->|"may conflict"| GlobalVars
```

**Sources:** [docs/content/docs/styling.mdx:18-58](), [docs/content/docs/styling.mdx:343-378]()

---

## CSS Variable System

The Voice UI Kit uses CSS custom properties (variables) as the primary customization mechanism. Variables are organized into semantic categories and can be overridden at different scopes.

### Variable Categories

```mermaid
graph TB
    subgraph "Color System"
        ColorBg["--color-background<br/>--color-foreground"]
        ColorSemantic["--color-primary<br/>--color-secondary<br/>--color-accent<br/>--color-active"]
        ColorUI["--color-border<br/>--color-input<br/>--color-muted"]
    end
    
    subgraph "Typography"
        Fonts["--font-sans<br/>--font-mono"]
        FontSizes["--font-size-*"]
    end
    
    subgraph "Spacing"
        Elements["--element-xs<br/>--element-sm<br/>--element-md<br/>--element-lg<br/>--element-xl<br/>--element-2xl"]
        Radii["--radius-*"]
    end
    
    subgraph "Effects"
        Shadows["--shadow-xshort<br/>--shadow-short<br/>--shadow-long<br/>--shadow-xlong"]
        Transitions["--transition-*"]
    end
    
    subgraph "Component-Specific"
        Buttons["--button-size-sm<br/>--button-size-md<br/>--button-size-lg"]
        Cards["--card-*"]
    end
    
    Root[":root or .vkui-root"]
    Dark[".dark"]
    
    Root --> ColorBg
    Root --> ColorSemantic
    Root --> ColorUI
    Root --> Fonts
    Root --> Elements
    Root --> Shadows
    Root --> Buttons
    
    Dark -.->|"overrides"| ColorBg
    Dark -.->|"overrides"| ColorSemantic
```

**Sources:** [docs/content/docs/styling.mdx:86-116](), [docs/content/docs/styling.mdx:382-390]()

### Design Token Structure

Variables follow a hierarchical naming convention:

```
--{category}-{property}-{variant}
--{category}-{property}
```

Examples:
- `--color-primary` (semantic color)
- `--color-primary-foreground` (foreground for primary)
- `--shadow-short` (custom shadow token)
- `--button-size-lg` (component-specific sizing)

**Foreground pairing:** Many color variables have corresponding `-foreground` variants that ensure proper contrast:

```css
.primary-element {
  background-color: var(--color-primary);
  color: var(--color-primary-foreground); /* Ensures contrast */
}
```

**Sources:** [docs/content/docs/styling.mdx:213-232](), [docs/content/docs/styling.mdx:382-390]()

### Customization Hierarchy

Variables can be overridden at multiple levels, with more specific scopes taking precedence:

```mermaid
graph TB
    Default["Default Theme<br/>:root or .vkui-root"]
    DarkMode["Dark Mode Override<br/>.dark"]
    CustomTheme["Custom Theme<br/>.mytheme"]
    LocalScope["Local Scope<br/>.my-component"]
    InlineStyle["Inline Style<br/>style prop"]
    
    Default --> DarkMode
    DarkMode --> CustomTheme
    CustomTheme --> LocalScope
    LocalScope --> InlineStyle
    
    Note["Specificity increases ↓"]
```

Example override pattern:

```css
/* Base definition */
:root {
  --color-primary: #3b82f6;
}

/* Dark mode override */
.dark {
  --color-primary: #60a5fa;
}

/* Custom theme override */
.mytheme {
  --color-primary: #22c55e;
}

/* Component-specific override */
.my-component {
  --color-primary: #ef4444;
}
```

**Sources:** [docs/content/docs/styling.mdx:86-116](), [docs/content/docs/styling.mdx:213-248]()

---

## Build Pipeline

CSS is processed through a multi-stage build pipeline that compiles Tailwind CSS 4, applies PostCSS transformations, and generates multiple output variants.

### Build Process Flow

```mermaid
graph TB
    subgraph "Source Files"
        IndexCSS["src/css/index.css<br/>Main entry point"]
        ComponentsCSS["src/css/components.css<br/>Component styles"]
        UtilitiesCSS["src/css/utilities.css<br/>Utility classes"]
        ThemesCSS["src/css/themes/*.css<br/>Theme variants"]
    end
    
    subgraph "Build Tools"
        TailwindVite["@tailwindcss/vite<br/>Tailwind CSS 4 compiler"]
        PostCSS["PostCSS<br/>CSS transformations"]
        ScopePlugin["PostCSS Prefix Plugin<br/>Adds .vkui-root scope"]
    end
    
    subgraph "Outputs"
        GlobalCSS["dist/voice-ui-kit.css"]
        ScopedCSS["dist/voice-ui-kit-scoped.css"]
        ThemeOutputs["dist/themes/*.css"]
        UtilOutputs["dist/utilities.css"]
    end
    
    IndexCSS --> TailwindVite
    ComponentsCSS --> TailwindVite
    UtilitiesCSS --> TailwindVite
    ThemesCSS --> TailwindVite
    
    TailwindVite --> PostCSS
    
    PostCSS -->|"no scoping"| GlobalCSS
    PostCSS --> ScopePlugin
    ScopePlugin -->|"with .vkui-root"| ScopedCSS
    
    PostCSS --> ThemeOutputs
    PostCSS --> UtilOutputs
```

**Sources:** [package/package.json:85](), [CHANGELOG.md:108]()

### Tailwind CSS 4 Integration

The build uses Tailwind CSS 4 with the Vite plugin (`@tailwindcss/vite`). This provides:

- CSS-first configuration via `@theme` directive
- Native CSS variable support
- Custom utility generation
- Design token extraction

The `@theme` directive defines custom utilities directly in CSS:

```css
@theme {
  /* Custom shadow utilities */
  --shadow-xshort: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-short: 0 2px 4px rgba(0, 0, 0, 0.1);
  --shadow-long: 0 8px 16px rgba(0, 0, 0, 0.15);
  --shadow-xlong: 0 12px 24px rgba(0, 0, 0, 0.2);
  
  /* Button sizing tokens */
  --button-size-sm: 2rem;
  --button-size-md: 2.5rem;
  --button-size-lg: 3rem;
}
```

**Sources:** [package/package.json:117](), [CHANGELOG.md:97-98](), [docs/content/docs/styling.mdx:382-390]()

### PostCSS Processing

PostCSS applies transformations to generate multiple CSS variants from the same source:

1. **Global build:** Processes CSS as-is with `:root` selectors
2. **Scoped build:** Prefixes all selectors with `.vkui-root` using a PostCSS plugin
3. **Theme build:** Processes individual theme files
4. **Utility build:** Extracts utility classes for standalone use

The scoping transformation converts:

```css
/* Source */
:root {
  --color-primary: #3b82f6;
}

.button {
  background: var(--color-primary);
}
```

To:

```css
/* Scoped output */
.vkui-root {
  --color-primary: #3b82f6;
}

.vkui-root .button {
  background: var(--color-primary);
}
```

**Sources:** [CHANGELOG.md:86-87](), [docs/content/docs/styling.mdx:343-366]()

### Build Script

The CSS build is executed via a Node.js script referenced in `package.json`:

```json
"scripts": {
  "build:css": "node ../scripts/build-css.js"
}
```

This script orchestrates the Tailwind and PostCSS pipeline, generating all CSS variants in a single build pass.

**Sources:** [package/package.json:85]()

---

## File Structure

### Source Organization

The CSS source files are organized by purpose in [package/src/css/]():

```
src/css/
├── index.css           # Main entry, imports all others
├── components.css      # Component-specific styles
├── utilities.css       # Utility classes
└── themes/
    ├── terminal.css    # Terminal theme
    └── [other themes]
```

The main entry point [src/css/index.css]() imports all other CSS files and defines the base theme variables.

**Sources:** [CHANGELOG.md:108]()

### Distribution Organization

Build outputs are organized in [package/dist/]():

```
dist/
├── voice-ui-kit.css          # Global styles
├── voice-ui-kit-scoped.css   # Scoped to .vkui-root
├── utilities.css             # Standalone utilities
└── themes/
    ├── terminal.css          # Theme variants
    └── [other themes]
```

Each file is independently importable via the package exports defined in [package/package.json:34-39]().

**Sources:** [package/package.json:34-39](), [CHANGELOG.md:108]()

### Import Path Mapping

Package exports map logical import paths to physical files:

```mermaid
graph LR
    Import1["@pipecat-ai/voice-ui-kit/styles"]
    Import2["@pipecat-ai/voice-ui-kit/styles.scoped"]
    Import3["@pipecat-ai/voice-ui-kit/utilities"]
    Import4["@pipecat-ai/voice-ui-kit/themes/terminal"]
    
    File1["dist/voice-ui-kit.css"]
    File2["dist/voice-ui-kit-scoped.css"]
    File3["dist/utilities.css"]
    File4["dist/themes/terminal.css"]
    
    Import1 --> File1
    Import2 --> File2
    Import3 --> File3
    Import4 --> File4
```

Both `.css` extension and extensionless imports are supported for each path (e.g., both `/styles` and `/styles.css` resolve to the same file).

**Sources:** [package/package.json:34-39]()

---

## Custom Utilities and Design Tokens

The Voice UI Kit extends Tailwind CSS with custom utility classes for consistent component design. These utilities are built into both the global and scoped CSS distributions.

### Shadow Utilities

Custom shadow classes provide consistent elevation:

- `shadow-xshort`: Minimal shadow (1px spread)
- `shadow-short`: Small shadow (2px spread)
- `shadow-long`: Medium shadow (8px spread)
- `shadow-xlong`: Large shadow (12px spread)

These map to `--shadow-*` CSS variables and are properly handled by the `cn()` class merging utility.

**Sources:** [docs/content/docs/styling.mdx:382-390](), [CHANGELOG.md:97]()

### Button Sizing Utilities

Button-specific sizing classes standardize control dimensions:

- `button-sm`: Small button (2rem height)
- `button-md`: Medium button (2.5rem height)
- `button-lg`: Large button (3rem height)
- `button-xl`: Extra large button (custom height)

Icon-specific variants ensure consistent icon button sizing.

**Sources:** [docs/content/docs/styling.mdx:382-390](), [CHANGELOG.md:98]()

### Element Spacing Tokens

Semantic spacing tokens for consistent component padding and margins:

- `element-xs`, `element-sm`, `element-md`, `element-lg`, `element-xl`, `element-2xl`

These tokens are used throughout component implementations to maintain visual rhythm.

**Sources:** [docs/content/docs/styling.mdx:382-390]()

### Utilities CSS Distribution

The standalone utilities file (`@pipecat-ai/voice-ui-kit/utilities`) includes:

- Design tokens (shadows, sizing, spacing)
- Scanlines effect helper
- Grid/stripe background utilities
- Additional one-off helpers used by examples

Importing utilities ensures custom compositions merge correctly with Voice UI Kit components.

**Sources:** [docs/content/docs/styling.mdx:328-342](), [CHANGELOG.md:79]()

---

## Version History

### Version 0.2.0 - CSS Architecture Overhaul

Version 0.2.0 introduced significant changes to prepare for ShadCN registry integration:

- **Removed prefix:** Utilities and variables no longer use the `vkui` Tailwind prefix
- **Scoped export maintained:** Style isolation still available via scoped distribution
- **Split CSS files:** `components.css` and `utilities.css` separated from `index.css`
- **Custom utilities:** Added Tailwind CSS 4 utilities for shadows, button sizing
- **Theme support:** Out-of-the-box theme files introduced

The prefix removal makes utilities compatible with standard Tailwind workflows while the scoped export preserves isolation capabilities.

**Sources:** [CHANGELOG.md:82-111]()

---

## Summary

The CSS architecture balances three concerns:

1. **Flexibility:** Multiple distribution formats support different integration scenarios
2. **Customization:** CSS variables enable theming without rebuilding
3. **Isolation:** Scoped styles prevent conflicts in shared environments

The build pipeline produces four CSS artifacts from shared source files: global styles, scoped styles, theme variants, and standalone utilities. All use the same variable system and design tokens, ensuring consistency regardless of integration approach.

**Sources:** [package/package.json:34-39](), [CHANGELOG.md:82-111](), [docs/content/docs/styling.mdx:1-412]()

---

# Page: Tailwind Integration

# Tailwind Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/styling.mdx](docs/content/docs/styling.mdx)
- [docs/content/docs/templates/console.mdx](docs/content/docs/templates/console.mdx)
- [package/package.json](package/package.json)

</details>



This document describes how Tailwind CSS 4 is integrated into the Voice UI Kit, including the custom design tokens, utility classes, and the `cn()` helper function for intelligent class merging. This page focuses on the technical implementation details of Tailwind integration.

For general styling and theming concepts, see [Styling & Theming](#6). For information about the CSS variable system and distribution formats, see [CSS Architecture](#6.2). For creating custom themes, see [Custom Themes](#6.4).

---

## Overview

The Voice UI Kit is built on Tailwind CSS 4, leveraging its utility-first approach while extending it with custom design tokens specific to voice UI patterns. The integration uses `@tailwindcss/vite` for the build pipeline and provides a custom `cn()` function to handle class merging with extended utilities.

**Key Features:**
- Tailwind CSS 4 with Vite plugin for optimized builds
- Custom design tokens for shadows, button sizing, and spacing
- Extended `tailwind-merge` configuration for custom class merging
- Optional utilities bundle for additional helpers
- Compatibility with both global and scoped styling approaches
- Full support for standard Tailwind utilities alongside custom extensions

**Sources:** [CHANGELOG.md:86-98](), [docs/content/docs/index.mdx:11](), [docs/content/docs/styling.mdx:9-10]()

---

## Build Pipeline

The Voice UI Kit uses `@tailwindcss/vite` to process Tailwind CSS 4 during the build phase, generating optimized CSS bundles with both standard Tailwind utilities and custom design tokens.

```mermaid
graph TB
    subgraph "Source Files"
        CSSIndex["package/src/css/index.css<br/>Main CSS entry point"]
        CSSComponents["package/src/css/components.css<br/>Component styles"]
        CSSUtilities["package/src/css/utilities.css<br/>Custom utilities"]
        ThemeFiles["package/src/css/themes/*.css<br/>Theme definitions"]
    end
    
    subgraph "Build Process"
        TailwindVite["@tailwindcss/vite<br/>Tailwind CSS 4 plugin"]
        PostCSS["PostCSS<br/>CSS processing"]
        Scoping["PostCSS Scoping<br/>Generate .vkui-root variants"]
    end
    
    subgraph "Output Files"
        GlobalCSS["dist/voice-ui-kit.css<br/>Global styles"]
        ScopedCSS["dist/voice-ui-kit-scoped.css<br/>Scoped to .vkui-root"]
        ThemeCSS["dist/themes/*.css<br/>Individual theme files"]
        UtilCSS["dist/utilities.css<br/>Standalone utilities"]
    end
    
    CSSIndex --> TailwindVite
    CSSComponents --> TailwindVite
    CSSUtilities --> TailwindVite
    ThemeFiles --> TailwindVite
    
    TailwindVite --> PostCSS
    PostCSS --> GlobalCSS
    PostCSS --> Scoping
    Scoping --> ScopedCSS
    PostCSS --> ThemeCSS
    CSSUtilities --> UtilCSS
    
    GlobalCSS -.->|"imported via"| StylesExport["@pipecat-ai/voice-ui-kit/styles"]
    ScopedCSS -.->|"imported via"| ScopedExport["@pipecat-ai/voice-ui-kit/styles.scoped"]
    ThemeCSS -.->|"imported via"| ThemesExport["@pipecat-ai/voice-ui-kit/themes/*"]
    UtilCSS -.->|"imported via"| UtilExport["@pipecat-ai/voice-ui-kit/utilities"]
```

**Build Configuration:**
- `@tailwindcss/vite` version `^4.1.13` processes Tailwind CSS 4 syntax
- PostCSS generates both global and scoped variants
- Utilities are extracted to a separate bundle for optional import
- Theme files are built as standalone CSS modules

**Sources:** [package/package.json:117](), [package/package.json:34-39](), [CHANGELOG.md:108-109]()

---

## Standard Tailwind Utilities

All standard Tailwind CSS 4 utilities work seamlessly with Voice UI Kit components. Components accept `className` props that can include any Tailwind utility class.

**Commonly Used Utilities:**

| Category | Examples | Usage |
|----------|----------|-------|
| Layout | `flex`, `grid`, `block`, `inline-block` | Component layout and positioning |
| Spacing | `p-4`, `m-2`, `gap-4`, `space-x-2` | Padding, margin, gaps between elements |
| Sizing | `w-full`, `h-screen`, `min-h-0`, `max-w-lg` | Width, height, min/max constraints |
| Typography | `text-sm`, `font-bold`, `leading-tight` | Font size, weight, line height |
| Colors | `bg-primary`, `text-foreground`, `border-accent` | Background, text, border colors using CSS variables |
| Effects | `rounded-lg`, `shadow-lg`, `opacity-50` | Border radius, shadows, opacity |
| Interactivity | `hover:bg-accent`, `focus:ring-2`, `transition-all` | Hover, focus, and transition states |

**Example Usage:**

```tsx
import { Card, CardContent, Button } from "@pipecat-ai/voice-ui-kit";

<Card className="max-w-md mx-auto shadow-xlong">
  <CardContent className="flex flex-col gap-4 p-6">
    <Button className="w-full bg-primary hover:bg-primary/90 transition-colors">
      Connect
    </Button>
  </CardContent>
</Card>
```

**Sources:** [docs/content/docs/styling.mdx:69-82](), [docs/content/docs/index.mdx:111-163]()

---

## Custom Design Tokens

The Voice UI Kit extends Tailwind with custom utility classes for common voice UI patterns. These custom utilities maintain consistency across components and reduce the need for repetitive inline class combinations.

### Custom Shadow Classes

Extended shadow utilities for depth hierarchy in voice UI layouts:

| Class | Description | Use Case |
|-------|-------------|----------|
| `shadow-xshort` | Minimal elevation | Subtle depth for inputs, small elements |
| `shadow-short` | Low elevation | Cards, panels at rest |
| `shadow-long` | Medium elevation | Active cards, elevated panels |
| `shadow-xlong` | High elevation | Modals, floating elements, emphasis |

### Custom Button Sizing

Consistent button sizing utilities with proper spacing for voice UI controls:

| Class | Height | Padding | Icon Variant | Use Case |
|-------|--------|---------|--------------|----------|
| `button-sm` | Compact | Tight padding | `button-icon-sm` | Inline actions, compact layouts |
| `button-md` | Default | Standard padding | `button-icon-md` | Primary actions, standard controls |
| `button-lg` | Large | Generous padding | `button-icon-lg` | Prominent CTAs, touch targets |
| `button-xl` | Extra large | Maximum padding | `button-icon-xl` | Hero actions, accessibility |

Icon variants maintain 1:1 aspect ratio for icon-only buttons.

### Custom Spacing Tokens

Element spacing utilities for consistent component sizing:

| Class | Description | Common Usage |
|-------|-------------|--------------|
| `element-xs` | Extra small element size | Icons, badges, indicators |
| `element-sm` | Small element size | Compact controls, small buttons |
| `element-md` | Medium element size | Default controls, standard inputs |
| `element-lg` | Large element size | Primary controls, large buttons |
| `element-xl` | Extra large element size | Hero elements, prominent controls |
| `element-2xl` | 2x extra large element size | Large visualizers, major components |

**Usage Example:**

```tsx
import { Button, Card } from "@pipecat-ai/voice-ui-kit";

// Using custom shadow classes
<Card className="shadow-xlong">
  <CardContent>
    {/* Using custom button sizing */}
    <Button className="button-lg w-full">
      Connect to Voice
    </Button>
    <Button className="button-icon-md">
      <MicIcon />
    </Button>
  </CardContent>
</Card>
```

**Sources:** [docs/content/docs/styling.mdx:382-388](), [CHANGELOG.md:97-98]()

---

## The cn() Helper Function

The `cn()` function is a custom class merging utility that extends `tailwind-merge` to handle Voice UI Kit's custom design tokens. It ensures proper merging when combining component defaults with user-provided class names.

### Purpose

Standard `tailwind-merge` doesn't recognize custom utility classes like `shadow-xlong` or `button-lg`. The `cn()` function extends the merge configuration to handle these custom classes correctly, preventing conflicts and ensuring the last class in the list takes precedence.

```mermaid
graph LR
    subgraph "Without cn()"
        Classes1["className='shadow-short button-md'<br/>className='shadow-xlong button-lg'"]
        Result1["Output:<br/>shadow-short shadow-xlong<br/>button-md button-lg<br/>❌ Both classes applied"]
    end
    
    subgraph "With cn()"
        Classes2["cn('shadow-short', 'shadow-xlong')<br/>cn('button-md', 'button-lg')"]
        Result2["Output:<br/>shadow-xlong<br/>button-lg<br/>✅ Last class wins"]
    end
    
    Classes1 --> Result1
    Classes2 --> Result2
```

### Configuration

The `cn()` function extends `tailwind-merge` with custom class group definitions:

```typescript
// Extended class groups handled by cn()
{
  shadow: ['shadow-xshort', 'shadow-short', 'shadow-long', 'shadow-xlong'],
  buttonSize: ['button-sm', 'button-md', 'button-lg', 'button-xl'],
  buttonIconSize: ['button-icon-sm', 'button-icon-md', 'button-icon-lg', 'button-icon-xl'],
  elementSize: ['element-xs', 'element-sm', 'element-md', 'element-lg', 'element-xl', 'element-2xl']
}
```

### Usage Patterns

**Component Internal Usage:**

```tsx
// Component implementation uses cn() for flexible defaults
export function Button({ className, variant, size, ...props }: ButtonProps) {
  return (
    <button
      className={cn(
        "button-md",      // Default size
        "shadow-short",   // Default shadow
        variant === "primary" && "bg-primary",
        className         // User overrides
      )}
      {...props}
    />
  );
}
```

**Application Code Usage:**

```tsx
import { cn, Button } from "@pipecat-ai/voice-ui-kit";

// Override component defaults
<Button className={cn("shadow-xlong", "button-lg")}>
  Large Button
</Button>

// Combine with conditional classes
<Button 
  className={cn(
    "shadow-short",
    isActive && "shadow-xlong",
    "button-md"
  )}
>
  Toggle
</Button>

// Merge multiple class sources
const baseClasses = "button-lg shadow-xlong";
const conditionalClasses = isError ? "border-destructive" : "border-primary";
<Button className={cn(baseClasses, conditionalClasses, customClasses)}>
  Submit
</Button>
```

**Why Use cn():**
1. Prevents duplicate conflicting classes (e.g., both `shadow-short` and `shadow-xlong`)
2. Ensures last class wins for custom utilities
3. Works with conditional class logic
4. Maintains compatibility with standard Tailwind classes
5. Simplifies component composition and overrides

**Sources:** [docs/content/docs/styling.mdx:393-408](), [CHANGELOG.md:80](), [CHANGELOG.md:109](), [package/package.json:106]()

---

## Utilities CSS Bundle

The Voice UI Kit provides an optional utilities bundle containing additional helper classes used by components and examples. This bundle is separate from the main styles to keep the core package minimal.

### Importing Utilities

```css
/* In your global CSS file */
@import "tailwindcss";
@import "@pipecat-ai/voice-ui-kit/styles";
@import "@pipecat-ai/voice-ui-kit/utilities";
```

### What's Included

The utilities bundle provides:

| Utility Type | Description | Examples |
|-------------|-------------|----------|
| Background Effects | Grid patterns, scanlines, stripes | Visual texture for panels and overlays |
| Sizing Shortcuts | Common dimension combinations | Predefined sizes for common patterns |
| Design Tokens | Extended spacing, color utilities | Additional tokens for specialized layouts |
| Animation Helpers | Transition and animation presets | Smooth state changes and effects |

### When to Use Utilities

**Import utilities if:**
- You're using advanced Voice UI Kit components that reference utility classes
- You want to replicate patterns from the examples
- You need the additional design tokens for custom compositions
- You want to reduce duplication of one-off utility CSS

**Skip utilities if:**
- You only use basic components with custom styling
- You prefer defining all utilities in your own Tailwind configuration
- You want minimal CSS footprint

**Sources:** [docs/content/docs/styling.mdx:328-342](), [package/package.json:39](), [CHANGELOG.md:79]()

---

## Using Tailwind with Components

All Voice UI Kit components accept a `className` prop that can include any combination of Tailwind utilities, custom design tokens, and your own classes.

### Component Integration Patterns

```mermaid
graph TB
    subgraph "Component Props"
        ClassNameProp["className prop<br/>User-provided classes"]
        OtherProps["Other component props<br/>variant, size, etc."]
    end
    
    subgraph "Component Implementation"
        DefaultClasses["Default classes<br/>Component base styles"]
        VariantClasses["Variant classes<br/>From variant prop"]
        CNFunction["cn() function<br/>Merge all classes"]
    end
    
    subgraph "Rendered Output"
        FinalClasses["Final className<br/>Merged and deduplicated"]
        DOMElement["Rendered DOM element<br/>with optimized classes"]
    end
    
    ClassNameProp --> CNFunction
    OtherProps --> VariantClasses
    DefaultClasses --> CNFunction
    VariantClasses --> CNFunction
    
    CNFunction --> FinalClasses
    FinalClasses --> DOMElement
```

### Examples by Component Type

**Template Components:**

```tsx
import { ConsoleTemplate } from "@pipecat-ai/voice-ui-kit";

<ConsoleTemplate
  className="min-h-screen bg-gradient-to-br from-background to-accent/10"
  transportType="smallwebrtc"
  connectParams={{ webrtcUrl: "/api/offer" }}
/>
```

**Layout Components:**

```tsx
import { Card, CardContent } from "@pipecat-ai/voice-ui-kit";

<Card 
  className="shadow-xlong max-w-2xl mx-auto rounded-xl"
  noGradientBorder={false}
>
  <CardContent className="flex flex-col gap-6 p-8">
    {/* Content */}
  </CardContent>
</Card>
```

**Control Components:**

```tsx
import { UserAudioControl, Button } from "@pipecat-ai/voice-ui-kit";

<UserAudioControl 
  className="button-lg w-full hover:scale-105 transition-transform"
/>

<Button 
  className={cn(
    "button-xl shadow-xlong",
    "bg-gradient-to-r from-primary to-primary/80",
    "hover:from-primary/90 hover:to-primary/70"
  )}
>
  Start Conversation
</Button>
```

**Visualizer Components:**

```tsx
import { VoiceVisualizer } from "@pipecat-ai/voice-ui-kit";

<VoiceVisualizer
  participantType="bot"
  className="h-32 rounded-lg bg-accent/20 backdrop-blur-sm"
  barCount={32}
/>
```

**Conversation Components:**

```tsx
import { Conversation, TextInput } from "@pipecat-ai/voice-ui-kit";

<Conversation 
  className="flex-1 overflow-y-auto rounded-lg bg-card/50 p-4"
  showTimestamps={true}
/>

<TextInput 
  className="border-2 border-primary/20 focus-within:border-primary rounded-lg"
  placeholder="Type a message..."
/>
```

**Sources:** [docs/content/docs/index.mdx:111-163](), [docs/content/docs/styling.mdx:69-82]()

---

## Tailwind with Scoped Styles

When using scoped styles (`@pipecat-ai/voice-ui-kit/styles.scoped`), Tailwind utilities are prefixed with the `vkui:` namespace to prevent conflicts with your application's own Tailwind configuration.

### Scoped Utility Syntax

```html
<!-- Global styles (default) -->
<div class="flex gap-4 shadow-xlong">
  <Button className="button-lg" />
</div>

<!-- Scoped styles -->
<div class="vkui-root">
  <div class="vkui:flex vkui:gap-4 vkui:shadow-xlong">
    <Button className="vkui:button-lg" />
  </div>
</div>
```

### Component Usage with Scoped Styles

When using scoped styles, you typically don't need to manually prefix classes in component `className` props—the components handle this internally. However, for custom wrapper elements, use the `vkui:` prefix:

```tsx
import "@pipecat-ai/voice-ui-kit/styles.scoped";
import { ConsoleTemplate } from "@pipecat-ai/voice-ui-kit";

<div className="vkui-root">
  {/* Wrapper uses vkui: prefix */}
  <div className="vkui:min-h-screen vkui:flex vkui:items-center">
    {/* Component className works without prefix */}
    <ConsoleTemplate 
      className="shadow-xlong"
      transportType="smallwebrtc"
      connectParams={{ webrtcUrl: "/api/offer" }}
    />
  </div>
</div>
```

### Mixing Scoped and Global Tailwind

```tsx
import "@pipecat-ai/voice-ui-kit/styles.scoped";
import { Card, CardContent } from "@pipecat-ai/voice-ui-kit";

<div className="my-app-wrapper flex items-center justify-center min-h-screen">
  {/* Your app uses global Tailwind */}
  
  <div className="vkui-root">
    {/* Voice UI Kit uses scoped Tailwind */}
    <Card className="vkui:shadow-xlong vkui:max-w-lg">
      <CardContent className="vkui:p-6">
        {/* Content */}
      </CardContent>
    </Card>
  </div>
</div>
```

**Important:** The `.vkui-root` class must wrap all Voice UI Kit components when using scoped styles. This ensures the scoped Tailwind utilities are properly applied.

**Sources:** [docs/content/docs/styling.mdx:343-366](), [CHANGELOG.md:86-87]()

---

## Best Practices

### Class Organization

**Recommended Order:**
1. Layout utilities (`flex`, `grid`, `block`)
2. Sizing utilities (`w-full`, `h-screen`)
3. Spacing utilities (`p-4`, `m-2`, `gap-4`)
4. Custom design tokens (`shadow-xlong`, `button-lg`)
5. Typography utilities (`text-sm`, `font-bold`)
6. Color utilities (`bg-primary`, `text-foreground`)
7. Effects utilities (`rounded-lg`, `opacity-50`)
8. State utilities (`hover:`, `focus:`, `active:`)

```tsx
// Good: organized and readable
<Button className={cn(
  "flex items-center justify-center",  // Layout
  "w-full",                             // Sizing
  "gap-2 px-4",                         // Spacing
  "button-lg shadow-xlong",             // Custom tokens
  "text-base font-medium",              // Typography
  "bg-primary text-primary-foreground", // Colors
  "rounded-lg",                         // Effects
  "hover:bg-primary/90 transition-colors" // States
)}>
  Connect
</Button>
```

### Prefer Component Props Over Classes

Use component-specific props when available, falling back to `className` for customization:

```tsx
// Good: use props for built-in variants
<Button variant="primary" size="lg">
  Connect
</Button>

// Also good: extend with className
<Button 
  variant="primary" 
  size="lg"
  className="shadow-xlong w-full"
>
  Connect
</Button>

// Avoid: completely overriding with className when props exist
<Button className="bg-primary text-white button-lg rounded-md">
  Connect
</Button>
```

### Always Use cn() for Class Merging

```tsx
// Good: uses cn() for proper merging
const customClasses = "shadow-xlong button-lg";
<Button className={cn("shadow-short", customClasses)} />
// Result: shadow-xlong button-lg (last class wins)

// Bad: string concatenation
<Button className={"shadow-short " + customClasses} />
// Result: shadow-short shadow-xlong button-lg (conflicts)
```

### Leverage CSS Variables with Tailwind

Combine Tailwind utilities with CSS variable colors:

```tsx
<Card className="bg-primary/10 border-primary/20 shadow-xlong">
  <CardContent className="text-primary-foreground">
    {/* Content uses theme colors via CSS variables */}
  </CardContent>
</Card>
```

### Responsive Design

Use Tailwind's responsive utilities with Voice UI Kit components:

```tsx
<ConsoleTemplate
  className="
    min-h-screen
    max-w-full md:max-w-4xl lg:max-w-6xl
    mx-auto
    p-4 md:p-6 lg:p-8
  "
/>

<Button className="
  button-md md:button-lg
  shadow-short md:shadow-xlong
  w-full md:w-auto
">
  Connect
</Button>
```

**Sources:** [docs/content/docs/styling.mdx:69-140](), [docs/content/docs/styling.mdx:393-408]()

---

# Page: Custom Themes

# Custom Themes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [package/package.json](package/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This document provides a guide for creating custom visual themes in the Voice UI Kit. It covers CSS variable overrides, theme file structure, custom font integration, and Tailwind CSS customization patterns. For information about the theme provider system and runtime theme switching, see [Theme System](#6.1). For details on the CSS architecture and distribution formats, see [CSS Architecture](#6.2).

**Sources**: [CHANGELOG.md:73](), [package/package.json:38-39]()

---

## Theme Architecture Overview

The Voice UI Kit theme system is built on three layers that work together to enable customization:

```mermaid
graph TB
    subgraph "Application Layer"
        App["Application Code"]
        ThemeProvider["ThemeProvider Component"]
    end
    
    subgraph "CSS Variable Layer"
        DesignTokens["Design Tokens<br/>(CSS Variables)"]
        BaseVars["Base Variables<br/>--color-*, --radius-*, --font-*"]
        CustomVars["Custom Theme Variables"]
    end
    
    subgraph "Style Distribution Layer"
        GlobalCSS["voice-ui-kit.css<br/>Global Styles"]
        ScopedCSS["voice-ui-kit-scoped.css<br/>Isolated Styles"]
        ThemeCSS["themes/*.css<br/>Pre-built Themes"]
        UtilitiesCSS["utilities.css<br/>Tailwind Utilities"]
    end
    
    subgraph "Tailwind Layer"
        TailwindConfig["Tailwind Configuration"]
        CustomUtilities["Custom Utility Classes"]
        CNHelper["cn() Helper Function"]
    end
    
    App --> ThemeProvider
    ThemeProvider --> DesignTokens
    
    CustomVars --> DesignTokens
    DesignTokens --> BaseVars
    
    BaseVars --> GlobalCSS
    BaseVars --> ScopedCSS
    BaseVars --> ThemeCSS
    
    TailwindConfig --> UtilitiesCSS
    CustomUtilities --> TailwindConfig
    
    GlobalCSS --> App
    UtilitiesCSS --> App
    CNHelper --> App
```

**Diagram**: Theme System Architecture

The system allows customization at multiple levels: CSS variables for design tokens, Tailwind configuration for utilities, and theme files for complete visual overhauls.

**Sources**: [package/package.json:23-40](), [CHANGELOG.md:82-111]()

---

## CSS Variable System

### Core Design Tokens

The Voice UI Kit uses CSS custom properties (variables) as the foundation for theming. These variables control colors, spacing, typography, and other visual properties throughout all components.

| Variable Category | Example Variables | Purpose |
|------------------|-------------------|---------|
| Colors | `--color-background`, `--color-foreground`, `--color-primary` | Base color palette |
| Component Colors | `--color-card`, `--color-popover`, `--color-accent` | Component-specific colors |
| State Colors | `--color-destructive`, `--color-muted`, `--color-border` | Interactive states |
| Typography | `--font-sans`, `--font-mono`, `--font-size-base` | Font families and sizes |
| Spacing | `--radius-sm`, `--radius-md`, `--radius-lg` | Border radius values |
| Effects | `--shadow-sm`, `--shadow-md`, `--shadow-lg` | Shadow definitions |

**Sources**: [CHANGELOG.md:82-97](), [package/package.json:34-39]()

### Variable Hierarchy

```mermaid
graph LR
    subgraph "Global Scope"
        Root[":root CSS Variables"]
    end
    
    subgraph "Theme Scope"
        LightTheme[".light Theme Variables"]
        DarkTheme[".dark Theme Variables"]
        CustomTheme[".custom-theme Variables"]
    end
    
    subgraph "Component Scope"
        Component["Component Styles<br/>Use var(--color-*)"]
    end
    
    Root --> LightTheme
    Root --> DarkTheme
    Root --> CustomTheme
    
    LightTheme --> Component
    DarkTheme --> Component
    CustomTheme --> Component
```

**Diagram**: CSS Variable Hierarchy

Variables cascade from root scope through theme scopes to components. Custom themes override base variables while maintaining compatibility with all components.

**Sources**: [CHANGELOG.md:71-73]()

---

## Creating a Custom Theme

### Theme File Structure

A custom theme consists of a CSS file that overrides design token variables. The Voice UI Kit supports arbitrary theme names through the `ThemeProvider` component.

```mermaid
graph TB
    subgraph "Theme Definition"
        ThemeFile["custom-theme.css"]
        ThemeSelector[".custom-theme selector"]
        VariableOverrides["CSS Variable Overrides<br/>--color-*, --radius-*, etc."]
        
        ThemeFile --> ThemeSelector
        ThemeSelector --> VariableOverrides
    end
    
    subgraph "Theme Application"
        ImportCSS["Import theme CSS in app"]
        SetThemeName["ThemeProvider theme='custom-theme'"]
        RootClass["HTML class='custom-theme'"]
        
        ImportCSS --> SetThemeName
        SetThemeName --> RootClass
    end
    
    subgraph "Component Rendering"
        Components["UI Components"]
        ResolvedVars["Resolved Variables<br/>from .custom-theme scope"]
        
        RootClass --> ResolvedVars
        ResolvedVars --> Components
    end
    
    VariableOverrides -.->|defines| ResolvedVars
```

**Diagram**: Custom Theme Application Flow

**Sources**: [CHANGELOG.md:72-73](), [examples/05-themes/package.json:1-35]()

### Basic Theme Template

A minimal custom theme file structure:

```css
.custom-theme {
  /* Background and foreground */
  --color-background: <value>;
  --color-foreground: <value>;
  
  /* Primary accent */
  --color-primary: <value>;
  --color-primary-foreground: <value>;
  
  /* UI elements */
  --color-card: <value>;
  --color-card-foreground: <value>;
  --color-border: <value>;
  
  /* Typography */
  --font-sans: <font-family>;
  --font-mono: <font-family>;
  
  /* Border radius */
  --radius-sm: <value>;
  --radius-md: <value>;
  --radius-lg: <value>;
}
```

**Sources**: [CHANGELOG.md:82-97]()

### Variable Override Patterns

| Override Type | Pattern | Use Case |
|--------------|---------|----------|
| Complete replacement | `--color-primary: #ff0000;` | Change core colors |
| HSL-based colors | `--color-primary: 220 100% 50%;` | Maintain color relationships |
| Font stacks | `--font-sans: "Custom Font", system-ui;` | Custom typography |
| Relative values | `--radius-lg: calc(var(--radius-md) * 1.5);` | Proportional scaling |
| Theme-specific | `.dark .custom-theme { ... }` | Dark mode overrides |

**Sources**: [CHANGELOG.md:82-97]()

---

## Typography and Custom Fonts

### Font Integration

The `05-themes` example demonstrates custom font integration using the `@fontsource` package system:

```mermaid
graph LR
    subgraph "Font Package"
        FontSource["@fontsource/vt323<br/>NPM Package"]
    end
    
    subgraph "Application Entry"
        ImportFont["import '@fontsource/vt323'"]
        FontFiles["Font files bundled<br/>by build system"]
    end
    
    subgraph "Theme CSS"
        FontVariable["--font-sans: 'VT323'<br/>--font-mono: 'VT323'"]
    end
    
    subgraph "Component Rendering"
        Components["UI Components<br/>Apply font-sans classes"]
        RenderedFont["Rendered with<br/>VT323 font"]
    end
    
    FontSource --> ImportFont
    ImportFont --> FontFiles
    FontFiles --> FontVariable
    FontVariable --> Components
    Components --> RenderedFont
```

**Diagram**: Custom Font Integration Flow

**Sources**: [examples/05-themes/package.json:13]()

### Font Configuration

1. **Install font package**: Add font dependency to `package.json`
2. **Import in application**: Import font CSS at application entry point
3. **Override font variables**: Set `--font-sans` or `--font-mono` in theme CSS
4. **Ensure fallbacks**: Provide system font fallbacks for progressive enhancement

**Sources**: [examples/05-themes/package.json:13]()

---

## Tailwind CSS Integration

### Theme-Specific Utilities

The Voice UI Kit provides access to Tailwind utilities through the `utilities.css` export. Custom themes can extend Tailwind configuration while maintaining compatibility:

```mermaid
graph TB
    subgraph "Tailwind Configuration"
        TailwindConfig["tailwind.config.js"]
        ThemeExtension["theme.extend"]
        CustomColors["Custom color tokens"]
        CustomUtilities["Custom utility classes"]
    end
    
    subgraph "Build Output"
        UtilitiesCSS["utilities.css<br/>Generated utilities"]
    end
    
    subgraph "Theme CSS"
        ThemeVars["CSS Variables<br/>in .custom-theme"]
    end
    
    subgraph "Usage"
        CNFunction["cn() Helper"]
        ClassNames["className combinations"]
        RenderedStyles["Rendered components"]
    end
    
    TailwindConfig --> ThemeExtension
    ThemeExtension --> CustomColors
    ThemeExtension --> CustomUtilities
    CustomColors --> UtilitiesCSS
    CustomUtilities --> UtilitiesCSS
    
    ThemeVars -.->|referenced by| CustomColors
    
    UtilitiesCSS --> CNFunction
    CNFunction --> ClassNames
    ClassNames --> RenderedStyles
```

**Diagram**: Tailwind Integration with Custom Themes

**Sources**: [CHANGELOG.md:79-80](), [package/package.json:39]()

### The cn() Helper Function

The `cn()` function (exported from the package) merges Tailwind classes intelligently, resolving conflicts and handling conditional classes:

| Function | Export Path | Purpose |
|----------|------------|---------|
| `cn()` | `@pipecat-ai/voice-ui-kit` | Tailwind merge with custom theme support |

Usage pattern for custom styled components:
- Import `cn` from the package
- Use to combine base classes with theme-specific overrides
- Handles class precedence automatically

**Sources**: [CHANGELOG.md:80](), [package/package.json:106]()

---

## Scoped vs Global Styling

### Style Distribution Formats

The Voice UI Kit provides two CSS distribution formats to handle different isolation requirements:

| Export | Use Case | Selector Prefix |
|--------|----------|----------------|
| `voice-ui-kit.css` | Standard integration, single app | None (global) |
| `voice-ui-kit-scoped.css` | Multiple instances, iframes, isolation | `.voice-ui-kit` prefix |

**Sources**: [package/package.json:34-37](), [CHANGELOG.md:86-88]()

### Scoped Theme Application

```mermaid
graph TB
    subgraph "Global Approach"
        GlobalCSS["Import voice-ui-kit.css"]
        GlobalTheme["HTML class='custom-theme'"]
        GlobalComponents["All components affected"]
        
        GlobalCSS --> GlobalTheme
        GlobalTheme --> GlobalComponents
    end
    
    subgraph "Scoped Approach"
        ScopedCSS["Import voice-ui-kit-scoped.css"]
        ScopedContainer["<div class='voice-ui-kit custom-theme'>"]
        ScopedComponents["Only children affected"]
        OtherStyles["Other page styles isolated"]
        
        ScopedCSS --> ScopedContainer
        ScopedContainer --> ScopedComponents
        ScopedContainer -.->|doesn't affect| OtherStyles
    end
```

**Diagram**: Global vs Scoped Style Isolation

Use scoped styles when:
- Embedding Voice UI Kit in existing applications with conflicting styles
- Running multiple instances with different themes on the same page
- Integrating in iframes or web components
- Preventing style leakage to surrounding elements

**Sources**: [package/package.json:34-37](), [CHANGELOG.md:86-88]()

---

## Theme Distribution and Loading

### Pre-built Theme Access

The package exports pre-built theme files through a wildcard pattern:

```mermaid
graph LR
    subgraph "Package Exports"
        ThemesExport["./themes/*<br/>Export pattern"]
        ThemeFiles["dist/themes/*.css<br/>Built theme files"]
    end
    
    subgraph "Application Import"
        ImportPath["import '@pipecat-ai/voice-ui-kit/themes/dark.css'"]
        ImportPath2["import '@pipecat-ai/voice-ui-kit/themes/light.css'"]
    end
    
    subgraph "Theme Provider"
        Provider["<ThemeProvider theme='dark'>"]
        AppliedClass["HTML class='dark'"]
    end
    
    ThemesExport --> ThemeFiles
    ThemeFiles --> ImportPath
    ThemeFiles --> ImportPath2
    ImportPath --> Provider
    ImportPath2 --> Provider
    Provider --> AppliedClass
```

**Diagram**: Theme Distribution and Loading

**Sources**: [package/package.json:38]()

### Dynamic Theme Loading

For applications with many themes, consider dynamic imports to reduce initial bundle size:

| Strategy | Implementation | Trade-off |
|----------|----------------|-----------|
| Static import | `import 'package/themes/theme.css'` | All themes in bundle, instant switch |
| Dynamic import | `await import('package/themes/theme.css')` | Smaller bundle, async load |
| Runtime generation | CSS-in-JS with theme object | Maximum flexibility, runtime cost |

**Sources**: [package/package.json:38]()

---

## Example: 05-themes Implementation

### Example Structure

The `05-themes` example demonstrates a complete custom theme implementation with retro styling:

```mermaid
graph TB
    subgraph "05-themes Example"
        PackageJSON["package.json<br/>Dependencies"]
        ViteConfig["vite.config.ts<br/>Build setup"]
        TailwindConfig["Tailwind config<br/>Custom utilities"]
        ThemeCSS["Custom theme CSS<br/>Variable overrides"]
        FontImport["Font import<br/>@fontsource/vt323"]
        AppCode["Application code<br/>ThemeProvider usage"]
    end
    
    subgraph "Key Features"
        CustomFont["Retro monospace font"]
        ColorScheme["Custom color palette"]
        Utilities["Extended Tailwind utilities"]
        Scoping["Optional style scoping"]
    end
    
    PackageJSON --> FontImport
    PackageJSON --> TailwindConfig
    ViteConfig --> TailwindConfig
    
    FontImport --> CustomFont
    ThemeCSS --> ColorScheme
    TailwindConfig --> Utilities
    ViteConfig -.-> Scoping
    
    CustomFont --> AppCode
    ColorScheme --> AppCode
    Utilities --> AppCode
```

**Diagram**: 05-themes Example Structure

**Sources**: [examples/05-themes/package.json:1-35](), [CHANGELOG.md:73]()

### Example Dependencies

The example uses these key dependencies for theming:

| Dependency | Purpose | Version |
|-----------|---------|---------|
| `@pipecat-ai/voice-ui-kit` | Core UI components | workspace:* |
| `@fontsource/vt323` | Custom font package | ^5.2.6 |
| `@tailwindcss/vite` | Vite plugin for Tailwind v4 | ^4.1.12 |
| `tailwindcss` | Tailwind CSS framework | ^4.1.12 |

**Sources**: [examples/05-themes/package.json:12-30]()

### Build Configuration

The example uses Vite with Tailwind CSS 4 integration through the official Vite plugin:

**Build Tool**: Vite 7
**Styling**: Tailwind CSS 4 with `@tailwindcss/vite` plugin
**Framework**: React 19

This configuration enables:
- Modern CSS features (CSS nesting, cascade layers)
- Fast development with HMR
- Optimized production builds
- Native Tailwind v4 integration without PostCSS

**Sources**: [examples/05-themes/package.json:15-33]()

---

## Best Practices

### Theme Design Guidelines

| Guideline | Rationale |
|-----------|-----------|
| Use HSL color format | Enables consistent color manipulation and relationships |
| Provide semantic variable names | Makes theme intent clear (e.g., `--color-destructive` not `--color-red`) |
| Maintain contrast ratios | Ensure accessibility across all theme variants |
| Test with real content | Verify theme works with actual text lengths and layouts |
| Document custom variables | Provide comments explaining non-standard overrides |
| Version theme files | Track theme changes alongside component versions |

**Sources**: [CHANGELOG.md:82-97]()

### Performance Considerations

```mermaid
graph LR
    subgraph "Theme Loading Strategy"
        Critical["Critical theme CSS<br/>Inline in HTML"]
        Additional["Additional themes<br/>Async load"]
        Switch["Theme switch<br/>Class change only"]
    end
    
    subgraph "Performance Impact"
        FastFCP["Fast First Contentful Paint"]
        NoFlash["No flash of unstyled content"]
        InstantSwitch["Instant theme switching"]
    end
    
    Critical --> FastFCP
    Critical --> NoFlash
    Additional -.->|optional| Switch
    Switch --> InstantSwitch
```

**Diagram**: Theme Loading Performance Strategy

**Recommendations**:
1. Include default theme CSS in initial bundle
2. Load alternative themes on-demand if many exist
3. Use CSS variables for runtime switching (no re-render required)
4. Minimize CSS variable count for faster cascade resolution

**Sources**: [CHANGELOG.md:82-111](), [package/package.json:34-39]()

---

## Integration Patterns

### Pattern 1: Single Custom Theme

For applications with one custom brand theme:

**Setup**:
1. Create `theme.css` with variable overrides
2. Import in application root
3. Set `theme` prop on `ThemeProvider`
4. CSS variables cascade to all components

**Sources**: [CHANGELOG.md:72-73]()

### Pattern 2: Multi-Theme Application

For applications offering multiple theme choices:

**Setup**:
1. Create separate CSS files per theme
2. Import all theme files or use dynamic imports
3. Manage theme selection in state
4. Update `ThemeProvider` theme prop reactively

**Sources**: [CHANGELOG.md:72]()

### Pattern 3: Component-Level Theming

For theming specific component instances:

**Setup**:
1. Use scoped CSS distribution
2. Apply theme class to container wrapping specific components
3. Theme variables only affect scoped subtree
4. Useful for widget embeds or multi-tenant UIs

**Sources**: [package/package.json:36-37](), [CHANGELOG.md:86-88]()

---

## Troubleshooting

| Issue | Cause | Solution |
|-------|-------|----------|
| Theme not applying | Missing CSS import | Import theme CSS file in application |
| Variables not resolving | Incorrect selector specificity | Ensure theme class is on HTML or parent element |
| Font not loading | Font not imported | Import font package before theme CSS |
| Styles bleeding | Using global CSS in multi-instance | Switch to scoped CSS distribution |
| Tailwind classes not working | Utilities CSS not imported | Import `@pipecat-ai/voice-ui-kit/utilities` |
| Theme flashing on load | CSS loaded after React | Load CSS before React hydration |

**Sources**: [package/package.json:34-39](), [CHANGELOG.md:79-80]()

---

**Sources**: [CHANGELOG.md:1-112](), [package/package.json:1-144](), [examples/05-themes/package.json:1-35]()

---

# Page: Examples

# Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This section provides detailed walkthroughs of the example applications included in the voice-ui-kit monorepo. Each example demonstrates different integration patterns, from using pre-built templates to composing custom UIs with individual components. These examples serve as reference implementations showing best practices for building voice AI applications with the Voice UI Kit.

For information about the core components used in these examples, see [Core Components](#4). For styling and theming approaches demonstrated, see [Styling & Theming](#6).

---

## Overview of Example Applications

The voice-ui-kit repository includes five example applications, each demonstrating a different integration strategy and level of customization. All examples are located in the `examples/` directory and use `workspace:*` dependencies to reference the core package.

| Example | Directory | Framework | Purpose | Complexity |
|---------|-----------|-----------|---------|------------|
| Console Template | `examples/01-console` | Next.js 15 | Full-featured console interface using `ConsoleTemplate` | Minimal |
| Individual Components | `examples/02-components` | Next.js 15 | Custom UI built with individual components and direct client usage | Advanced |
| Tailwind Styling | `examples/03-tailwind` | Next.js 15 | Custom UI using `PipecatAppBase` with enhanced Tailwind styling | Intermediate |
| Vite Integration | `examples/04-vite` | Vite 7 | Demonstrates integration with Vite instead of Next.js | Intermediate |
| Custom Themes | `examples/05-themes` | Vite 7 | Terminal-inspired custom theme implementation | Intermediate |

**Sources**: [README.md:157-166](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Example Workspace Structure

```mermaid
graph TB
    subgraph "Monorepo Root"
        Package["package/<br/>@pipecat-ai/voice-ui-kit"]
        
        subgraph "examples/"
            Ex1["01-console/<br/>ConsoleTemplate Example"]
            Ex2["02-components/<br/>Direct Client Usage"]
            Ex3["03-tailwind/<br/>PipecatAppBase + Styling"]
            Ex4["04-vite/<br/>Vite Integration"]
            Ex5["05-themes/<br/>Custom Theme"]
        end
    end
    
    Ex1 -->|"workspace:*"| Package
    Ex2 -->|"workspace:*"| Package
    Ex3 -->|"workspace:*"| Package
    Ex4 -->|"workspace:*"| Package
    Ex5 -->|"workspace:*"| Package
    
    Ex1 -.->|"framework"| NextJS["Next.js 15"]
    Ex2 -.->|"framework"| NextJS
    Ex3 -.->|"framework"| NextJS
    Ex4 -.->|"framework"| Vite["Vite 7"]
    Ex5 -.->|"framework"| Vite
    
    Ex2 -.->|"requires"| ThreeJS["three.js<br/>PlasmaVisualizer"]
    Ex3 -.->|"requires"| ThreeJS
    Ex5 -.->|"uses"| VT323["@fontsource/vt323"]
```

**Sources**: [pnpm-lock.yaml:113-353](), [examples/01-console/package.json:1-26](), [examples/02-components/package.json:1-30](), [examples/03-tailwind/package.json:1-30](), [examples/04-vite/package.json:1-30](), [examples/05-themes/package.json:1-36]()

---

## Common Setup Pattern

All examples follow a similar setup workflow. From the monorepo root:

```bash
# Install and build workspace dependencies
pnpm i
pnpm build

# Navigate to specific example
cd examples/01-console

# Install example dependencies
pnpm install

# Start development server
pnpm dev
```

The build step is required because examples depend on the core package via `workspace:*` dependency specification. This ensures examples always use the local development version of `@pipecat-ai/voice-ui-kit`.

**Sources**: [examples/01-console/README.md:14-29](), [examples/02-components/README.md:15-30](), [examples/03-tailwind/README.md:15-30]()

---

## Console Template Example (`01-console`)

### Purpose

Demonstrates the simplest integration path using the `ConsoleTemplate` component. This is a minimal implementation showing how to launch a full-featured voice interface with minimal code.

**Sources**: [examples/01-console/README.md:1-44]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/01-console/src/app/page.tsx` | Main application component rendering `ConsoleTemplate` |
| `examples/01-console/src/app/layout.tsx` | Root layout with font imports and styling |
| `examples/01-console/.env` | Environment configuration (API endpoints) |

### Component Usage

```mermaid
graph LR
    App["page.tsx<br/>Application Root"]
    Theme["ThemeProvider"]
    Container["FullScreenContainer<br/>w-full h-dvh"]
    Console["ConsoleTemplate"]
    
    App --> Theme
    Theme --> Container
    Container --> Console
    
    Console -.->|"props"| TransportType["transportType: 'smallwebrtc'"]
    Console -.->|"props"| ConnectParams["connectParams:<br/>{webrtcUrl: '/api/offer'}"]
```

The implementation renders `ConsoleTemplate` within a `ThemeProvider` and full-screen container. The template receives two key props:

- `transportType`: Specifies the WebRTC transport implementation (`"smallwebrtc"` or `"daily"`)
- `connectParams`: Configuration object passed to the transport, typically containing the connection URL

**Sources**: [README.md:76-102](), [examples/01-console/README.md:33-38]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1"
}
```

This example has minimal dependencies, requiring only the core Voice UI Kit package and Next.js framework dependencies.

**Sources**: [examples/01-console/package.json:11-16]()

### Features Provided by ConsoleTemplate

- Media device panels (audio, video input/output)
- Conversation panel with message history
- Information panel with connection status
- Built-in connection management
- Theme support (light/dark)
- Responsive layout for desktop and mobile

**Sources**: [examples/01-console/README.md:5-10]()

---

## Individual Components Example (`02-components`)

### Purpose

Demonstrates advanced usage by building a custom interface using individual components and direct `PipecatClient` initialization. This approach provides maximum control and is suitable for developers who need custom behavior or non-standard UI layouts.

**Sources**: [examples/02-components/README.md:1-50]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/02-components/src/app/page.tsx` | Main component with manual client setup |
| `examples/02-components/src/app/components/` | Custom wrapper components |
| `examples/02-components/tailwind.config.ts` | Tailwind CSS 4 configuration |

### Component Architecture

```mermaid
graph TB
    Page["page.tsx<br/>Manual Client Setup"]
    
    subgraph "Direct Client Usage"
        Client["PipecatClient<br/>@pipecat-ai/client-js"]
        Provider["PipecatClientProvider"]
        SmallWebRTC["SmallWebRTCTransport"]
    end
    
    subgraph "UI Components"
        Container["FullScreenContainer"]
        Transcript["TranscriptOverlay"]
        Visualizer["PlasmaVisualizer<br/>WebGL"]
        ControlBar["ControlBar"]
        AudioControl["UserAudioControl"]
        Connect["ConnectButton"]
    end
    
    Page --> Client
    Client --> SmallWebRTC
    Client --> Provider
    
    Provider --> Container
    Container --> Transcript
    Container --> Visualizer
    Container --> ControlBar
    ControlBar --> AudioControl
    ControlBar --> Connect
    
    Visualizer -.->|"requires"| Three["three.js"]
```

This example demonstrates:

1. **Manual Client Initialization**: Direct instantiation of `PipecatClient` instead of using helper components
2. **Component Composition**: Building a custom UI by combining individual components
3. **Context Provision**: Wrapping components with `PipecatClientProvider` to enable hook access
4. **WebGL Visualization**: Integration of `PlasmaVisualizer` which requires `three.js`

**Sources**: [examples/02-components/README.md:5-42]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "lucide-react": "^0.511.0",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "tw-animate-css": "^1.3.8"
}
```

Additional dependencies compared to the console example:
- `lucide-react`: Icon library for custom UI elements
- `tw-animate-css`: Animation utilities for Tailwind

Note: `three.js` must be installed separately to use `PlasmaVisualizer` component.

**Sources**: [examples/02-components/package.json:11-18](), [examples/02-components/README.md:25-26]()

### Client Initialization Pattern

This example shows manual client creation:

```typescript
// Direct client instantiation
const client = new PipecatClient({
  transportType: 'smallwebrtc',
  config: {
    // Transport-specific config
  }
});

// Initialize devices
await client.initDevices();

// Connect to backend
await client.connect(connectParams);
```

This contrasts with `PipecatAppBase` (used in other examples) which handles initialization internally.

**Sources**: [examples/02-components/README.md:36]()

---

## Tailwind Styling Example (`03-tailwind`)

### Purpose

Demonstrates intermediate integration using `PipecatAppBase` helper component while showing how to apply custom Tailwind CSS styling. This example balances ease of use with customization, making it suitable for most production applications.

**Sources**: [examples/03-tailwind/README.md:1-50]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/03-tailwind/src/app/page.tsx` | Component using `PipecatAppBase` render prop pattern |
| `examples/03-tailwind/tailwind.config.ts` | Extended Tailwind configuration |
| `examples/03-tailwind/src/app/globals.css` | Custom CSS with gradient utilities |

### Integration Pattern

```mermaid
graph TB
    Page["page.tsx"]
    
    subgraph "PipecatAppBase Pattern"
        Base["PipecatAppBase<br/>Lifecycle Management"]
        RenderProp["Render Prop Function<br/>{client, handleConnect, handleDisconnect}"]
    end
    
    subgraph "Custom UI Layer"
        Container["FullScreenContainer"]
        Overlay["TranscriptOverlay"]
        Plasma["PlasmaVisualizer"]
        ControlBar["ControlBar<br/>Custom Gradient Styling"]
        Audio["UserAudioControl"]
        Button["ConnectButton"]
    end
    
    subgraph "Styling System"
        Tailwind["Tailwind CSS 4"]
        Gradients["Custom Gradient Classes"]
        AnimCSS["tw-animate-css"]
    end
    
    Page --> Base
    Base --> RenderProp
    RenderProp --> Container
    Container --> Overlay
    Container --> Plasma
    Container --> ControlBar
    ControlBar --> Audio
    ControlBar --> Button
    
    ControlBar -.->|"applies"| Gradients
    Page -.->|"uses"| Tailwind
    Page -.->|"uses"| AnimCSS
```

The `PipecatAppBase` component provides:
- Automatic client initialization
- Device management
- Connection lifecycle handling
- Render prop pattern exposing `client`, `handleConnect`, `handleDisconnect`

**Sources**: [examples/03-tailwind/README.md:5-42](), [README.md:120-154]()

### Custom Styling Examples

This example shows how to extend the default styling:

**Enhanced Control Bar with Gradients**:
- Custom background gradients
- Animated transitions
- Tailwind utility class composition

**Theme Integration**:
- Uses `ThemeProvider` for light/dark mode
- Extends base theme variables
- Custom component variants

**Sources**: [examples/03-tailwind/README.md:11]()

### Dependencies

```json
{
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "lucide-react": "^0.511.0",
  "next": "15.3.6",
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "tw-animate-css": "^1.3.8"
}
```

**DevDependencies**:
```json
{
  "@tailwindcss/postcss": "^4",
  "tailwindcss": "^4"
}
```

This example explicitly includes Tailwind CSS 4 as a dependency to demonstrate custom configuration.

**Sources**: [examples/03-tailwind/package.json:11-29]()

---

## Vite Integration Example (`04-vite`)

### Purpose

Demonstrates integration with Vite build tool instead of Next.js, showing that the Voice UI Kit is framework-agnostic and works with any React setup. This example is useful for developers who prefer Vite's development experience or are building standalone React applications.

**Sources**: [examples/04-vite/README.md:1-46]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/04-vite/src/App.tsx` | Main application component |
| `examples/04-vite/src/main.tsx` | Vite entry point |
| `examples/04-vite/vite.config.ts` | Vite configuration |
| `examples/04-vite/index.html` | HTML template |

### Build Configuration

```mermaid
graph LR
    subgraph "Vite Build System"
        Entry["main.tsx"]
        Config["vite.config.ts"]
        React["@vitejs/plugin-react"]
    end
    
    subgraph "Application"
        App["App.tsx"]
        Base["PipecatAppBase"]
        Components["Voice UI Components"]
    end
    
    subgraph "Development Server"
        DevServer["Vite Dev Server<br/>localhost:5173"]
        HMR["Hot Module Replacement"]
    end
    
    Entry --> App
    Config --> React
    React --> Entry
    
    App --> Base
    Base --> Components
    
    Config --> DevServer
    DevServer --> HMR
```

**Key differences from Next.js examples**:

1. **Entry Point**: Uses `main.tsx` with `ReactDOM.createRoot()` instead of Next.js App Router
2. **Build Tool**: Vite instead of Next.js/Webpack
3. **Development Server**: Runs on port 5173 by default
4. **No API Routes**: Backend connection must be handled separately

**Sources**: [examples/04-vite/README.md:1-46]()

### Component Structure

This example uses `PipecatAppBase` for simplified client management, similar to the Tailwind example. The component structure includes:

- `FullScreenContainer`: Layout wrapper
- `Card`: Container component for UI grouping
- `VoiceVisualizer`: Audio visualization
- `UserAudioControl`: Microphone controls
- `ConnectButton`: Connection management

**Sources**: [examples/04-vite/README.md:31-38]()

### Dependencies

```json
{
  "react": "^19.2.1",
  "react-dom": "^19.2.1",
  "@pipecat-ai/voice-ui-kit": "workspace:*"
}
```

**DevDependencies**:
```json
{
  "@vitejs/plugin-react": "^4.6.0",
  "vite": "^7.0.4",
  "typescript": "~5.8.3",
  "eslint": "^9.30.1"
}
```

Notably minimal runtime dependencies, showing the Voice UI Kit has no framework-specific requirements beyond React.

**Sources**: [examples/04-vite/package.json:12-29]()

### Development Commands

| Command | Purpose |
|---------|---------|
| `pnpm dev` | Start Vite development server |
| `pnpm build` | Build for production |
| `pnpm preview` | Preview production build |
| `pnpm lint` | Run ESLint |

**Sources**: [examples/04-vite/package.json:6-10]()

---

## Custom Themes Example (`05-themes`)

### Purpose

Demonstrates how to implement custom themes with the Voice UI Kit. Features a terminal-inspired design with custom fonts, colors, and component styling. This example is essential for developers who need to match the Voice UI Kit to their brand or design system.

**Sources**: [examples/05-themes/README.md:1-47]()

### Key Files

| File Path | Purpose |
|-----------|---------|
| `examples/05-themes/src/App.tsx` | Application with custom theme |
| `examples/05-themes/src/theme.css` | Custom theme CSS variables |
| `examples/05-themes/src/components/EventStreamPanel.tsx` | Custom component showing event stream |
| `examples/05-themes/tailwind.config.js` | Extended Tailwind configuration |

### Theme Architecture

```mermaid
graph TB
    subgraph "Theme System"
        Provider["ThemeProvider"]
        ThemeCSS["theme.css<br/>CSS Variables"]
        Font["VT323 Font<br/>@fontsource/vt323"]
    end
    
    subgraph "Custom Components"
        EventPanel["EventStreamPanel<br/>Real-time Events"]
        CustomButtons["Custom Button Styling"]
        TerminalUI["Terminal-Inspired Design"]
    end
    
    subgraph "Voice UI Kit Components"
        Base["PipecatAppBase"]
        Controls["UserAudioControl"]
        Visualizer["VoiceVisualizer"]
    end
    
    subgraph "Styling Override"
        CSSVars["--color-* variables"]
        TailwindExt["Extended Tailwind Theme"]
    end
    
    Provider --> ThemeCSS
    ThemeCSS --> CSSVars
    Provider --> Font
    
    Base --> Controls
    Base --> Visualizer
    
    CSSVars --> Controls
    CSSVars --> Visualizer
    CSSVars --> CustomButtons
    
    TailwindExt --> TerminalUI
```

**Sources**: [examples/05-themes/README.md:5-38]()

### Custom Theme Implementation

The example demonstrates:

1. **CSS Variable Overrides**: Custom values for design tokens
   - Color scheme (primary, secondary, background, etc.)
   - Typography (font family, sizes, weights)
   - Spacing and border radius values

2. **Custom Font Integration**: VT323 monospace font for terminal aesthetic
   ```typescript
   import '@fontsource/vt323';
   ```

3. **Component Style Customization**: Theme-aware button variants and controls

4. **Event Stream Panel**: Custom component showing real-time RTVI events from the Pipecat backend

**Sources**: [examples/05-themes/README.md:6-38]()

### Dependencies

```json
{
  "@fontsource/vt323": "^5.2.6",
  "@pipecat-ai/voice-ui-kit": "workspace:*",
  "@tailwindcss/vite": "^4.1.12",
  "react": "^19.2.1",
  "react-dom": "^19.2.1"
}
```

**DevDependencies**:
```json
{
  "tailwindcss": "^4.1.12",
  "vite": "^7.0.4",
  "typescript": "~5.8.3"
}
```

This example uses Vite as the build tool and includes custom font dependencies.

**Sources**: [examples/05-themes/package.json:12-34]()

### Theme Customization Points

The Voice UI Kit exposes several customization layers:

| Layer | Method | Scope |
|-------|--------|-------|
| CSS Variables | Override design tokens | Global |
| Tailwind Theme | Extend `tailwind.config.js` | Build-time |
| Component Props | Pass custom className props | Per-component |
| Custom Components | Build from primitives | Full control |

This example demonstrates all four approaches.

**Sources**: [examples/05-themes/README.md:1-47]()

---

## Example Comparison Matrix

```mermaid
graph TB
    subgraph "Integration Complexity Spectrum"
        Simple["Simple<br/>01-console<br/>ConsoleTemplate"]
        Balanced["Balanced<br/>03-tailwind, 04-vite<br/>PipecatAppBase + Components"]
        Advanced["Advanced<br/>02-components<br/>Direct Client + Components"]
        Custom["Custom<br/>05-themes<br/>Custom Theme Implementation"]
    end
    
    Simple -.->|"more control"| Balanced
    Balanced -.->|"more control"| Advanced
    Balanced -.->|"styling focus"| Custom
    
    subgraph "Control vs Convenience Trade-off"
        Convenience["High Convenience<br/>Less Boilerplate<br/>Faster Development"]
        Control["High Control<br/>More Flexibility<br/>Custom Behavior"]
    end
    
    Simple -.-> Convenience
    Advanced -.-> Control
    Balanced -.-> MidPoint["Balanced Approach"]
    Custom -.-> Control
```

### Feature Comparison

| Feature | 01-console | 02-components | 03-tailwind | 04-vite | 05-themes |
|---------|------------|---------------|-------------|---------|-----------|
| Integration | `ConsoleTemplate` | Direct Client | `PipecatAppBase` | `PipecatAppBase` | `PipecatAppBase` |
| Framework | Next.js | Next.js | Next.js | Vite | Vite |
| Custom Styling | Minimal | Advanced | Moderate | Minimal | Advanced |
| WebGL Visualizer | No | Yes | Yes | No | No |
| Custom Theme | No | No | No | No | Yes |
| Complexity | Minimal | Advanced | Intermediate | Intermediate | Intermediate |
| Lines of Code | ~20 | ~150 | ~100 | ~80 | ~120 |

**Sources**: [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Common Patterns Across Examples

### Environment Configuration

All Next.js examples (01, 02, 03) require environment configuration for API routes:

```bash
# .env file structure
NEXT_PUBLIC_PIPECAT_BASE_URL=https://your-backend.com
NEXT_PUBLIC_WEBRTC_ENDPOINT=/api/offer
```

Vite examples (04, 05) may require different environment variable prefixes (`VITE_` instead of `NEXT_PUBLIC_`).

### Workspace Dependency Resolution

All examples use `"workspace:*"` to reference the core package:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

This ensures examples always use the local development version during monorepo development.

**Sources**: [pnpm-lock.yaml:115-117](), [pnpm-lock.yaml:152-154](), [pnpm-lock.yaml:201-203](), [pnpm-lock.yaml:250-252](), [pnpm-lock.yaml:299-301]()

### Transport Configuration

All examples use `transportType` and `connectParams` for WebRTC setup:

```typescript
{
  transportType: "smallwebrtc",
  connectParams: {
    webrtcUrl: "/api/offer"
  }
}
```

The `webrtcUrl` points to an API endpoint that handles WebRTC signaling with the Pipecat backend.

**Sources**: [README.md:93-97](), [examples/01-console/README.md:8]()

### Development Workflow

Standard workflow across all examples:

1. Build core package from root: `pnpm build`
2. Navigate to example: `cd examples/XX-name`
3. Install dependencies: `pnpm install`
4. Start dev server: `pnpm dev`
5. Open browser to indicated port

**Sources**: [examples/01-console/README.md:14-29](), [examples/02-components/README.md:15-30](), [examples/03-tailwind/README.md:15-30](), [examples/04-vite/README.md:14-27](), [examples/05-themes/README.md:14-27]()

---

# Page: Console Example

# Console Example Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/.gitignore](examples/01-console/.gitignore)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/env.example](examples/01-console/env.example)
- [examples/01-console/eslint.config.mjs](examples/01-console/eslint.config.mjs)
- [examples/01-console/next.config.ts](examples/01-console/next.config.ts)
- [examples/01-console/src/app/page.tsx](examples/01-console/src/app/page.tsx)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



This document provides a detailed walkthrough of the `01-console` example application, which demonstrates practical integration of the @pipecat-ai/voice-ui-kit library in a Next.js application. The example shows how to implement voice AI functionality using the `ConsoleTemplate` component, API integration patterns, and Daily.co transport configuration.

For information about the ConsoleTemplate component itself, see [ConsoleTemplate](#4.1). For styling and theme configuration details, see [Theme System](#4.2).

## Application Structure

The console example is a Next.js 15 application that demonstrates a complete voice AI implementation using the voice UI kit. The application consists of a main page component, an API route for bot connection, and basic styling configuration.

```mermaid
graph TD
    subgraph "Next.js Application Structure"
        App["page.tsx"]
        Layout["layout.tsx"]
        Globals["globals.css"]
        ConnectAPI["api/connect/route.ts"]
    end
    
    subgraph "Voice UI Kit Integration"
        ConsoleTemplate["ConsoleTemplate Component"]
        ThemeProvider["ThemeProvider Component"]
        VUIKitStyles["@pipecat-ai/voice-ui-kit/styles.css"]
    end
    
    subgraph "External Services"
        PipecatBot["Pipecat Bot Service"]
        DailyRoom["Daily.co Room"]
    end
    
    App --> ConsoleTemplate
    App --> ThemeProvider
    Layout --> VUIKitStyles
    Layout --> Globals
    App --> ConnectAPI
    ConnectAPI --> PipecatBot
    PipecatBot --> DailyRoom
    ConsoleTemplate --> DailyRoom
    
    style App fill:#e1f5fe
    style ConnectAPI fill:#fff3e0
    style ConsoleTemplate fill:#e8f5e8
```

**Sources:** [examples/01-console/src/app/page.tsx:1-40](), [examples/01-console/src/app/layout.tsx:1-38](), [examples/01-console/src/app/api/connect/route.ts:1-50]()

## Main Application Component

The core application component demonstrates minimal setup required to use the voice UI kit. The component structure follows a simple pattern with theme provider wrapping and console template configuration.

### Component Implementation

The main page component at [examples/01-console/src/app/page.tsx:5-39]() implements the following key elements:

| Element | Purpose | Configuration |
|---------|---------|---------------|
| `ThemeProvider` | Provides theme context | Wraps entire application |
| `ConsoleTemplate` | Main voice UI interface | `transportType="daily"` |
| `onConnect` callback | Handles bot connection | Calls `/api/connect` endpoint |

The `onConnect` callback function [examples/01-console/src/app/page.tsx:11-34]() demonstrates the standard pattern for establishing voice connections:

1. Makes POST request to `/api/connect` with `createDailyRoom: true`
2. Handles error responses and extracts connection data
3. Returns formatted response with `room_url` and `token` properties

```mermaid
graph LR
    subgraph "page.tsx Component Flow"
        UserClick["User Click Connect"]
        OnConnect["onConnect Callback"]
        FetchAPI["fetch('/api/connect')"]
        HandleResponse["Handle Response"]
        ReturnData["Return room_url & token"]
    end
    
    UserClick --> OnConnect
    OnConnect --> FetchAPI
    FetchAPI --> HandleResponse
    HandleResponse --> ReturnData
    
    style OnConnect fill:#e1f5fe
    style FetchAPI fill:#fff3e0
```

**Sources:** [examples/01-console/src/app/page.tsx:11-34]()

## API Connection Route

The `/api/connect` route serves as a server-side proxy between the client application and the Pipecat bot service. This pattern ensures secure API key handling and provides error handling for connection requests.

### Route Implementation

The POST handler at [examples/01-console/src/app/api/connect/route.ts:3-49]() implements the following functionality:

**Environment Variable Validation**
- Checks for required `BOT_START_URL` [examples/01-console/src/app/api/connect/route.ts:5-10]()
- Optionally uses `BOT_START_PUBLIC_API_KEY` for authentication [examples/01-console/src/app/api/connect/route.ts:21-23]()

**Request Processing**
- Forwards client request body to bot service [examples/01-console/src/app/api/connect/route.ts:25-30]()
- Handles CORS and content-type headers [examples/01-console/src/app/api/connect/route.ts:16-18]()
- Processes response and error handling [examples/01-console/src/app/api/connect/route.ts:32-42]()

```mermaid
sequenceDiagram
    participant Client as "ConsoleTemplate"
    participant API as "/api/connect"
    participant Bot as "BOT_START_URL"
    participant Daily as "Daily.co"
    
    Client->>+API: "POST /api/connect"
    Note over API: "Validate BOT_START_URL"
    API->>+Bot: "Forward request with auth"
    Bot->>+Daily: "Create room & token"
    Daily-->>-Bot: "Room URL & token"
    Bot-->>-API: "Connection data"
    API-->>-Client: "{ room_url, token }"
```

**Sources:** [examples/01-console/src/app/api/connect/route.ts:3-49]()

## Styling and Layout Configuration

The application uses a combination of Next.js layout patterns, Tailwind CSS, and the voice UI kit's built-in styles.

### Layout Structure

The root layout [examples/01-console/src/app/layout.tsx:23-37]() configures:
- Google Fonts integration with Geist and Geist_Mono [examples/01-console/src/app/layout.tsx:8-16]()
- Voice UI kit styles import [examples/01-console/src/app/layout.tsx:6]()
- Global CSS configuration [examples/01-console/src/app/layout.tsx:4]()

### Global Styling

The global CSS file [examples/01-console/src/app/globals.css:1-27]() establishes:
- Tailwind CSS import [examples/01-console/src/app/globals.css:1]()
- CSS custom properties for theming [examples/01-console/src/app/globals.css:3-6](), [examples/01-console/src/app/globals.css:15-20]()
- Font family mapping [examples/01-console/src/app/globals.css:11-12]()
- Dark mode support [examples/01-console/src/app/globals.css:15-20]()

**Sources:** [examples/01-console/src/app/layout.tsx:1-38](), [examples/01-console/src/app/globals.css:1-27]()

## Package Dependencies

The console example demonstrates the minimal dependency requirements for voice UI kit integration. The package configuration shows both production and development dependencies required for a complete implementation.

### Core Dependencies

From [examples/01-console/package-lock.json:10-15](), the application requires:

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/voice-ui-kit` | 0.0.1-rc.2 | Main UI library |
| `next` | 15.3.4 | React framework |
| `react` | ^19.0.0 | React library |
| `react-dom` | ^19.0.0 | React DOM bindings |

### Development Dependencies

Development tooling includes TypeScript, ESLint, and Tailwind CSS configuration [examples/01-console/package-lock.json:16-26]().

```mermaid
graph TB
    subgraph "Runtime Dependencies"
        NextJS["next@15.3.4"]
        React["react@19.0.0"]
        ReactDOM["react-dom@19.0.0"]
        VUIKit["@pipecat-ai/voice-ui-kit@0.0.1-rc.2"]
    end
    
    subgraph "Development Dependencies"
        TypeScript["typescript@5"]
        ESLint["eslint@9"]
        Tailwind["tailwindcss@4"]
        Types["@types/*"]
    end
    
    subgraph "Voice UI Kit Internal Dependencies"
        PipecatJS["@pipecat-ai/client-js"]
        PipecatReact["@pipecat-ai/client-react"]
        DailyTransport["@pipecat-ai/daily-transport"]
        RadixUI["@radix-ui/* components"]
    end
    
    VUIKit --> PipecatJS
    VUIKit --> PipecatReact
    VUIKit --> DailyTransport
    VUIKit --> RadixUI
    NextJS --> React
    NextJS --> ReactDOM
    
    style VUIKit fill:#e1f5fe
    style NextJS fill:#e8f5e8
```

**Sources:** [examples/01-console/package-lock.json:7-26]()

## Environment Configuration

The console example requires specific environment variables for proper operation. These variables configure the connection to the Pipecat bot service and optional authentication.

### Required Variables

- `BOT_START_URL`: The endpoint URL for the Pipecat bot service [examples/01-console/src/app/api/connect/route.ts:5]()
- `BOT_START_PUBLIC_API_KEY`: Optional API key for bot service authentication [examples/01-console/src/app/api/connect/route.ts:21]()

The API route validates these variables and provides appropriate error messages when configuration is missing [examples/01-console/src/app/api/connect/route.ts:6-9]().

**Sources:** [examples/01-console/src/app/api/connect/route.ts:5-23]()

---

# Page: Components Example

# Components Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/src/app/api/start/route.ts](examples/01-console/src/app/api/start/route.ts)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/src/app/components/App.tsx](examples/02-components/src/app/components/App.tsx)
- [examples/02-components/src/app/page.tsx](examples/02-components/src/app/page.tsx)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



## Purpose and Scope

This document describes the 02-components example application, which demonstrates how to build a custom voice interface by composing individual Voice UI Kit components rather than using pre-built templates. This example shows a more granular, component-level approach to building voice UIs.

For a template-based approach, see [Console Example](#7.1). For advanced styling techniques, see [Tailwind Example](#7.3). For integration with different build tools, see [Vite Example](#7.4).

**Sources**: [examples/02-components/README.md:1-50]()

---

## Overview

The 02-components example illustrates the intermediate integration pattern described in [Integration Patterns](#3.1). It uses `PipecatAppBase` for client lifecycle management while building a completely custom UI by manually composing individual components. Unlike the console example which uses `ConsoleTemplate`, this example constructs the entire interface from primitives, providing full control over layout and behavior.

The example creates a full-screen voice interface featuring a WebGL plasma visualizer background, centered connection button, real-time transcript overlay, and a bottom control bar with audio controls.

**Key Features:**
- Manual component composition without templates
- Custom full-screen layout
- WebGL plasma visualization background
- Real-time transcript overlay
- Audio device controls
- Connection state management via render props

**Sources**: [examples/02-components/README.md:1-50](), [README.md:163-164]()

---

## File Structure

```mermaid
graph TB
    Root["examples/02-components/"]
    
    subgraph "Application Structure"
        SrcApp["src/app/"]
        PageTsx["page.tsx<br/>Main Entry Point"]
        Components["components/"]
        AppTsx["App.tsx<br/>Custom UI Implementation"]
        API["api/"]
        OfferRoute["offer/route.ts<br/>WebRTC Endpoint"]
    end
    
    subgraph "Configuration"
        PackageJson["package.json<br/>Dependencies"]
        TailwindConfig["tailwind.config.ts<br/>Styling Configuration"]
        NextConfig["next.config.ts<br/>Build Configuration"]
        EnvExample["env.example<br/>Environment Template"]
    end
    
    Root --> SrcApp
    SrcApp --> PageTsx
    SrcApp --> Components
    Components --> AppTsx
    SrcApp --> API
    API --> OfferRoute
    
    Root --> PackageJson
    Root --> TailwindConfig
    Root --> NextConfig
    Root --> EnvExample
    
    style PageTsx fill:#ffe4d4
    style AppTsx fill:#ffe4d4
    style OfferRoute fill:#d4f1d4
```

The example follows Next.js 15 App Router conventions. The main entry point [examples/02-components/src/app/page.tsx:1-37]() establishes providers and `PipecatAppBase`, while [examples/02-components/src/app/components/App.tsx:1-72]() contains the custom UI implementation. The API route handles WebRTC signaling proxying.

**Sources**: [examples/02-components/src/app/page.tsx:1-37](), [examples/02-components/src/app/components/App.tsx:1-72](), [examples/02-components/README.md:1-50]()

---

## Component Architecture

```mermaid
graph TB
    subgraph "Provider Layer"
        TP["ThemeProvider"]
        FSC["FullScreenContainer"]
        PAB["PipecatAppBase"]
    end
    
    subgraph "Render Props Pattern"
        ChildFunc["Render Function"]
        Props["PipecatBaseChildProps<br/>{client, handleConnect,<br/>handleDisconnect, error}"]
    end
    
    subgraph "Loading State"
        SL["SpinLoader"]
    end
    
    subgraph "Custom App Component"
        AppComponent["App Component"]
        
        subgraph "Error State"
            EC["ErrorCard"]
        end
        
        subgraph "Connected State Layout"
            Container["div.w-full.h-screen"]
            FlexCol["div.flex.flex-col.h-full"]
            Background["div.relative.bg-background"]
            Main["main.flex.flex-col"]
            
            PV["PlasmaVisualizer<br/>(WebGL Background)"]
            
            CBtnContainer["div.absolute<br/>(Center Positioned)"]
            CB["ConnectButton<br/>size=xl"]
            
            TOContainer["div.absolute<br/>(Center Positioned)"]
            TO["TranscriptOverlay<br/>participant=remote<br/>className=max-w-md"]
            
            CtrlBar["ControlBar"]
            UAC["UserAudioControl"]
            DisconnBtn["Button<br/>size=xl<br/>variant=outline<br/>onClick=handleDisconnect"]
            
            Footer["footer<br/>PipecatLogo + Text"]
        end
    end
    
    TP --> FSC
    FSC --> PAB
    PAB --> ChildFunc
    ChildFunc --> Props
    
    Props -->|"!client"| SL
    Props -->|"error"| AppComponent
    Props -->|"connected"| AppComponent
    
    AppComponent -->|"if error"| EC
    AppComponent -->|"if no error"| Container
    
    Container --> FlexCol
    FlexCol --> Background
    Background --> Main
    Main --> PV
    Main --> CBtnContainer
    CBtnContainer --> CB
    Main --> TOContainer
    TOContainer --> TO
    Main --> CtrlBar
    CtrlBar --> UAC
    CtrlBar --> DisconnBtn
    FlexCol --> Footer
    
    style PAB fill:#ffd4d4
    style AppComponent fill:#ffe4d4
    style PV fill:#d4f1d4
    style CB fill:#d4e4ff
    style TO fill:#d4e4ff
```

The architecture uses a three-layer structure: providers establish context, `PipecatAppBase` manages client lifecycle through render props, and the `App` component implements custom UI composition.

**Layer 1 - Providers** [examples/02-components/src/app/page.tsx:14-15]():
- `ThemeProvider` enables theme switching
- `FullScreenContainer` provides responsive full-screen layout

**Layer 2 - Client Management** [examples/02-components/src/app/page.tsx:16-33]():
- `PipecatAppBase` initializes `PipecatClient` with transport configuration
- Exposes `client`, `handleConnect`, `handleDisconnect`, and `error` via render props
- Shows `SpinLoader` during initialization [examples/02-components/src/app/page.tsx:23-24]()

**Layer 3 - Custom UI** [examples/02-components/src/app/components/App.tsx:19-71]():
- Receives connection handlers and error state as props
- Composes individual components into custom layout
- Handles error display independently [examples/02-components/src/app/components/App.tsx:20-24]()

**Sources**: [examples/02-components/src/app/page.tsx:1-37](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

## Render Props Integration Pattern

```mermaid
sequenceDiagram
    participant PageTsx as "page.tsx"
    participant PAB as "PipecatAppBase"
    participant RenderFn as "Render Function"
    participant App as "App Component"
    participant Client as "PipecatClient"
    
    PageTsx->>PAB: Mount with config<br/>{transportType: "smallwebrtc",<br/>connectParams: {webrtcUrl: "/api/offer"}}
    
    PAB->>Client: Initialize client
    PAB->>Client: initDevices()
    
    PAB->>RenderFn: Invoke with props<br/>{client, handleConnect,<br/>handleDisconnect, error}
    
    alt Client not ready
        RenderFn->>PageTsx: Return SpinLoader
    else Client ready
        RenderFn->>App: Pass props
        App->>App: Build custom UI
        App->>PageTsx: Return UI components
    end
    
    Note over App: User clicks ConnectButton
    App->>PAB: Call handleConnect()
    PAB->>Client: connect()
    Client-->>PAB: Connection established
    
    Note over App: User clicks Disconnect Button
    App->>PAB: Call handleDisconnect()
    PAB->>Client: disconnect()
    Client-->>PAB: Disconnected
```

The render props pattern in [examples/02-components/src/app/page.tsx:22-31]() provides a clean separation between client lifecycle management and UI composition. `PipecatAppBase` handles all Pipecat SDK interactions and exposes simple handlers to child components.

**Render Props Interface** [examples/02-components/src/app/page.tsx:8]():
```
PipecatBaseChildProps {
  client: PipecatClient | null
  handleConnect: () => void | Promise<void>
  handleDisconnect: () => void | Promise<void>
  error: string | null
}
```

**Initialization Flow**:
1. `PipecatAppBase` receives transport configuration [examples/02-components/src/app/page.tsx:16-20]()
2. Creates and initializes client internally
3. Invokes render function with props [examples/02-components/src/app/page.tsx:22]()
4. Shows `SpinLoader` until client is ready [examples/02-components/src/app/page.tsx:23-24]()
5. Passes handlers to `App` component [examples/02-components/src/app/page.tsx:26-29]()

**Sources**: [examples/02-components/src/app/page.tsx:1-37](), [examples/02-components/src/app/components/App.tsx:13-17]()

---

## Custom UI Implementation

```mermaid
graph TB
    subgraph "Visual Layers (z-index stacking)"
        L1["Layer 1: PlasmaVisualizer<br/>(Background - base layer)"]
        L2["Layer 2: ConnectButton Container<br/>(absolute, centered)"]
        L3["Layer 3: TranscriptOverlay Container<br/>(absolute, centered)"]
        L4["Layer 4: ControlBar<br/>(bottom-positioned)"]
        L5["Layer 5: Footer<br/>(below control bar)"]
    end
    
    subgraph "Component Details"
        subgraph "PlasmaVisualizer"
            PVProps["No props<br/>(uses default WebGL renderer)"]
        end
        
        subgraph "ConnectButton"
            CBProps["size: xl<br/>onConnect: handleConnect<br/>onDisconnect: handleDisconnect"]
        end
        
        subgraph "TranscriptOverlay"
            TOProps["participant: 'remote'<br/>className: 'max-w-md'"]
        end
        
        subgraph "ControlBar Contents"
            CB1["UserAudioControl<br/>(microphone + speaker selection)"]
            CB2["Button (Disconnect)<br/>size: xl<br/>isIcon: true<br/>variant: outline<br/>icon: LogOutIcon"]
        end
    end
    
    L1 -.-> PVProps
    L2 -.-> CBProps
    L3 -.-> TOProps
    L4 -.-> CB1
    L4 -.-> CB2
    
    style L1 fill:#d4f1d4
    style L2 fill:#d4e4ff
    style L3 fill:#d4e4ff
    style L4 fill:#ffe4d4
```

The `App` component [examples/02-components/src/app/components/App.tsx:19-71]() implements a layered full-screen interface using absolute positioning and flexbox.

**Container Structure** [examples/02-components/src/app/components/App.tsx:27-53]():
- Root `div` with `w-full h-screen` creates full viewport
- Flex column layout for vertical stacking
- Background div with `relative` positioning enables absolute children
- Main element with `flex-1` and `overflow-hidden` contains visualizer

**Background Layer** [examples/02-components/src/app/components/App.tsx:31]():
- `PlasmaVisualizer` component from `@pipecat-ai/voice-ui-kit/webgl` module
- Renders WebGL-based audio-reactive plasma effect
- Requires Three.js peer dependency [examples/02-components/README.md:26-27]()

**Center Overlay - Connect Button** [examples/02-components/src/app/components/App.tsx:32-34]():
- Absolute positioned container centered with flexbox
- `ConnectButton` with `size="xl"` prop for large display
- Receives `onConnect` and `onDisconnect` handlers from props [examples/02-components/src/app/components/App.tsx:14-16]()

**Center Overlay - Transcript** [examples/02-components/src/app/components/App.tsx:35-40]():
- Separate absolute container, also centered
- `TranscriptOverlay` with `participant="remote"` shows bot transcription
- `className="max-w-md"` constrains width for readability

**Bottom Control Bar** [examples/02-components/src/app/components/App.tsx:41-51]():
- `ControlBar` component provides pre-styled container
- `UserAudioControl` for microphone and speaker device selection
- Custom `Button` with `LogOutIcon` for manual disconnect
- Button calls `handleDisconnect` prop directly [examples/02-components/src/app/components/App.tsx:47]()

**Footer Section** [examples/02-components/src/app/components/App.tsx:54-65]():
- Fixed padding with responsive values
- `PipecatLogo` component for branding
- Text elements showing "Pipecat AI × Voice UI Kit"

**Sources**: [examples/02-components/src/app/components/App.tsx:1-72](), [examples/02-components/README.md:1-50]()

---

## Component Import Strategy

The example demonstrates selective imports from different Voice UI Kit entry points:

| Import Source | Components | Purpose |
|---------------|-----------|---------|
| `@pipecat-ai/voice-ui-kit` | `Button`, `ConnectButton`, `ControlBar`, `ErrorCard`, `PipecatLogo`, `TranscriptOverlay`, `UserAudioControl` | Core UI and connected components |
| `@pipecat-ai/voice-ui-kit/webgl` | `PlasmaVisualizer` | WebGL-based visualizations (separate bundle) |
| `@pipecat-ai/voice-ui-kit` (page.tsx) | `FullScreenContainer`, `ThemeProvider`, `PipecatAppBase`, `SpinLoader`, `PipecatBaseChildProps` | Provider and layout components |
| `lucide-react` | `LogOutIcon`, `XIcon` | Icons |

**Main App Imports** [examples/02-components/src/app/components/App.tsx:1-11]():
```typescript
import {
  Button,
  ConnectButton,
  ControlBar,
  ErrorCard,
  PipecatLogo,
  TranscriptOverlay,
  UserAudioControl,
} from "@pipecat-ai/voice-ui-kit";
import { PlasmaVisualizer } from "@pipecat-ai/voice-ui-kit/webgl";
```

**Page-Level Imports** [examples/02-components/src/app/page.tsx:3-9]():
```typescript
import { 
  FullScreenContainer, 
  ThemeProvider, 
  PipecatAppBase,
  SpinLoader,
  type PipecatBaseChildProps
} from "@pipecat-ai/voice-ui-kit";
```

The WebGL visualizer is imported separately to enable code-splitting and avoid bundling Three.js for applications that don't need advanced visualizations.

**Sources**: [examples/02-components/src/app/components/App.tsx:1-11](), [examples/02-components/src/app/page.tsx:3-9]()

---

## Error Handling

```mermaid
graph LR
    PAB["PipecatAppBase"]
    RenderFn["Render Function"]
    App["App Component"]
    EC["ErrorCard Component"]
    Layout["Normal UI Layout"]
    
    PAB -->|"error prop"| RenderFn
    RenderFn -->|"pass error"| App
    App -->|"if (error)"| EC
    App -->|"if (!error)"| Layout
    
    EC -->|"displays"| Message["error string<br/>+ custom title"]
    
    style EC fill:#ffd4d4
```

The example implements error handling at the `App` component level [examples/02-components/src/app/components/App.tsx:20-24]():

```typescript
if (error) {
  return (
    <ErrorCard error={error} title="An error occured connecting to agent." />
  );
}
```

When `PipecatAppBase` encounters an error during client initialization or connection, it passes the error string via render props. The `App` component checks for errors before rendering the normal UI layout and displays an `ErrorCard` with a custom title if any error is present.

**Props Interface** [examples/02-components/src/app/components/App.tsx:13-17]():
```typescript
export interface AppProps {
  handleConnect?: () => void | Promise<void>;
  handleDisconnect?: () => void | Promise<void>;
  error?: string | null;
}
```

The error prop is optional (`string | null`), allowing the component to handle both error and success states cleanly.

**Sources**: [examples/02-components/src/app/components/App.tsx:13-24]()

---

## Transport Configuration

The example uses SmallWebRTC transport with Next.js API route proxying:

**Client Configuration** [examples/02-components/src/app/page.tsx:16-21]():
```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{
    webrtcUrl: "/api/offer",
  }}
>
```

The `webrtcUrl` points to a Next.js API route that proxies WebRTC signaling to the Pipecat backend. This pattern keeps backend URLs and authentication tokens server-side.

**API Route Structure**:
- Endpoint: `/api/offer` (implied from reference to similar pattern)
- Method: POST
- Purpose: Proxy WebRTC offer/answer exchange to Pipecat backend
- Authentication: Server-side credential injection

For API route implementation details, see the 01-console example [examples/01-console/src/app/api/start/route.ts:1-39](), which demonstrates the proxy pattern for Daily.co transport. The SmallWebRTC implementation follows the same server-side proxying approach.

**Sources**: [examples/02-components/src/app/page.tsx:16-21](), [examples/02-components/README.md:1-50]()

---

## Setup and Usage

**Installation** [examples/02-components/README.md:15-23]():

```bash
# Build the voice-ui-kit package (workspace dependency)
cd ../..
pnpm i
pnpm build

# Install dependencies
cd examples/02-components
pnpm install

# Install Three.js (required for PlasmaVisualizer)
pnpm add three
```

**Configuration**:
1. Configure backend WebRTC endpoint in API route
2. Set up environment variables for backend authentication
3. Ensure backend Pipecat server is running

**Development Server**:
```bash
pnpm dev
```

Open `http://localhost:3000` to view the example.

**Dependencies** [examples/02-components/README.md:43-49]():
- Next.js 15 with App Router
- React 19
- Tailwind CSS 4
- TypeScript
- Three.js (peer dependency for PlasmaVisualizer)

**Sources**: [examples/02-components/README.md:1-50]()

---

## Comparison with Other Integration Approaches

| Approach | Example | Components | Client Management | Customization |
|----------|---------|-----------|-------------------|---------------|
| **Template** | [01-console](#7.1) | `ConsoleTemplate` | Automatic (internal) | Config props only |
| **Component Composition** | **02-components** | Individual components | `PipecatAppBase` (render props) | Full layout control |
| **Direct Client** | N/A | Headless variants | Manual `PipecatClient` setup | Complete control |

The 02-components example occupies the middle ground:
- More flexible than templates (custom layouts, component selection)
- Simpler than direct client usage (no manual initialization)
- Uses render props pattern for clean separation of concerns
- Ideal for custom UIs with standard connection lifecycle

**When to use this pattern:**
- Building custom UI layouts not covered by templates
- Need control over component composition and styling
- Want client lifecycle abstraction without manual setup
- Prefer declarative component composition over imperative code

**Sources**: [examples/02-components/README.md:1-50](), [README.md:105-155]()

---

## Key Takeaways

**Component Independence**:
- Each Voice UI Kit component is self-contained and composable
- Components automatically integrate with `PipecatClientProvider` context
- Layout and arrangement are fully customizable

**Render Props Pattern**:
- `PipecatAppBase` handles all SDK complexity
- Clean separation between client lifecycle and UI composition
- Props provide connection handlers and state for custom components

**Modular Architecture**:
- WebGL components bundled separately to reduce bundle size
- Selective imports enable tree-shaking
- Custom layouts possible without reimplementing connection logic

**Progressive Complexity**:
- Start with templates for rapid prototyping
- Move to component composition for custom UIs
- Drop to direct client usage for specialized scenarios

For related examples demonstrating other integration patterns, see [Tailwind Example](#7.3) for styling customization, [Vite Example](#7.4) for different build tools, and [Themes Example](#7.5) for custom theming.

**Sources**: [examples/02-components/README.md:1-50](), [examples/02-components/src/app/page.tsx:1-37](), [examples/02-components/src/app/components/App.tsx:1-72]()

---

# Page: Tailwind Example

# Tailwind Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document describes the `03-tailwind` example application, which demonstrates advanced styling techniques with Tailwind CSS 4 utilities and custom design tokens when building voice AI interfaces with the Voice UI Kit.

For basic component usage without custom styling, see [Components Example](#7.2). For custom theme creation with CSS variables, see [Themes Example](#7.5).

**Sources**: [examples/03-tailwind/README.md:1-50]()

---

## Purpose and Scope

The `03-tailwind` example showcases how to:

- Integrate Tailwind CSS 4 with Voice UI Kit components
- Apply custom styling using Tailwind utility classes
- Create enhanced visual effects with gradients and animations
- Use the `PipecatAppBase` helper while maintaining full styling control
- Combine built-in components with custom Tailwind-based layouts

This example represents a middle-ground integration approach: it uses the `PipecatAppBase` helper for simplified client management (unlike the lower-level [Components Example](#7.2)), but implements custom UI composition with extensive Tailwind styling rather than using pre-built templates.

**Sources**: [examples/03-tailwind/README.md:1-11](), [examples/03-tailwind/package.json:1-30]()

---

## Project Overview

The example is built with Next.js 15 and demonstrates several key features:

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| Client Management | `PipecatAppBase` | Simplified connection lifecycle |
| State Management | `usePipecatConnectionState` | Track connection status |
| Visualization | `PlasmaVisualizer` | WebGL-based audio effects |
| Transcription | `TranscriptOverlay` | Real-time speech display |
| Controls | `ControlBar` + `ConnectButton` | User interaction interface |
| Styling | Tailwind CSS 4 utilities | Custom gradients and layouts |

**Sources**: [examples/03-tailwind/README.md:4-11](), [examples/03-tailwind/README.md:33-42]()

---

## Dependency Configuration

### Package Structure

The example's dependencies demonstrate Tailwind CSS 4 integration:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*",
    "lucide-react": "^0.511.0",
    "next": "15.3.6",
    "react": "^19.2.1",
    "react-dom": "^19.2.1",
    "tw-animate-css": "^1.3.8"
  },
  "devDependencies": {
    "@tailwindcss/postcss": "^4",
    "tailwindcss": "^4",
    "typescript": "^5"
  }
}
```

**Key dependencies**:
- `@tailwindcss/postcss` - PostCSS plugin for Tailwind CSS 4
- `tailwindcss` - Tailwind CSS 4 framework
- `tw-animate-css` - Additional animation utilities
- `lucide-react` - Icon library for UI elements

**Sources**: [examples/03-tailwind/package.json:11-29]()

---

## Integration Architecture

### Component Hierarchy

```mermaid
graph TB
    App["App Component<br/>(page.tsx)"]
    PAB["PipecatAppBase<br/>Client Lifecycle Manager"]
    Layout["Custom Layout Container<br/>Tailwind styled div"]
    
    PV["PlasmaVisualizer<br/>WebGL visualization"]
    TO["TranscriptOverlay<br/>Real-time text display"]
    CB["ControlBar<br/>Enhanced with gradients"]
    UAC["UserAudioControl"]
    ConBtn["ConnectButton"]
    
    App --> PAB
    PAB --> Layout
    Layout --> PV
    Layout --> TO
    Layout --> CB
    CB --> UAC
    CB --> ConBtn
    
    subgraph "Tailwind Styling Applied"
        Layout
        CB
    end
    
    subgraph "Voice UI Kit Components"
        PAB
        PV
        TO
        UAC
        ConBtn
    end
```

**Sources**: [examples/03-tailwind/README.md:33-42]()

---

## Styling Patterns

### Tailwind CSS 4 Integration

The example leverages Tailwind CSS 4's modern features:

**PostCSS Configuration**

The project uses `@tailwindcss/postcss` for processing Tailwind directives. This is configured as a dev dependency and integrated with Next.js's built-in PostCSS support.

**Typical Tailwind import pattern**:

```typescript
// Import Tailwind base styles
import '@/app/globals.css'
```

Where `globals.css` typically contains:

```css
@import "tailwindcss";
```

**Sources**: [examples/03-tailwind/package.json:21-22]()

### Enhanced Control Bar with Gradients

The example demonstrates custom Tailwind utility usage for creating visually enhanced control bars:

**Common gradient patterns**:

| Utility Class | Effect | Use Case |
|--------------|--------|----------|
| `bg-gradient-to-r` | Horizontal gradient | Control bar backgrounds |
| `from-primary` | Gradient start color | Brand integration |
| `to-secondary` | Gradient end color | Visual hierarchy |
| `shadow-lg` | Large shadow | Elevated appearance |
| `backdrop-blur-sm` | Background blur | Glassmorphism effects |

**Typical control bar styling**:

```typescript
<ControlBar className="bg-gradient-to-r from-primary/10 to-secondary/10 backdrop-blur-sm shadow-lg border border-border/50">
  {/* Controls */}
</ControlBar>
```

**Sources**: [examples/03-tailwind/README.md:11]()

---

## Component Implementation

### PipecatAppBase Integration

```mermaid
graph LR
    Page["page.tsx"]
    PAB["PipecatAppBase"]
    Config["transportType +<br/>connectParams"]
    RenderProp["Render Prop Function"]
    Children["Child Components"]
    
    Page --> PAB
    Config --> PAB
    PAB --> RenderProp
    RenderProp --> Children
    
    subgraph "Props Passed to Children"
        ClientProp["client: PipecatClient"]
        HandleConnect["handleConnect()"]
        HandleDisconnect["handleDisconnect()"]
        LoadingProp["loading: boolean"]
        ErrorProp["error: Error | null"]
    end
    
    RenderProp -.-> ClientProp
    RenderProp -.-> HandleConnect
    RenderProp -.-> HandleDisconnect
    RenderProp -.-> LoadingProp
    RenderProp -.-> ErrorProp
```

**Typical implementation structure**:

```typescript
<PipecatAppBase
  transportType="smallwebrtc"
  connectParams={{
    webrtcUrl: "/api/offer"
  }}
>
  {({ client, handleConnect, handleDisconnect, loading, error }) => (
    // Custom UI with Tailwind styling
  )}
</PipecatAppBase>
```

**Sources**: [examples/03-tailwind/README.md:35-37]()

---

## Visualization Components

### PlasmaVisualizer Integration

The example uses `PlasmaVisualizer` for WebGL-based audio visualization, which requires Three.js:

**Installation requirement**:

```bash
pnpm add three
```

**Usage pattern**:

```typescript
import { PlasmaVisualizer } from '@pipecat-ai/voice-ui-kit';

// Inside render prop
<div className="relative w-full h-full">
  <PlasmaVisualizer 
    participantType="bot"
    className="absolute inset-0"
  />
</div>
```

**Tailwind styling considerations**:
- Use `relative` positioning for container
- Apply `absolute inset-0` to visualizer for full coverage
- Add `z-index` utilities to layer components properly

**Sources**: [examples/03-tailwind/README.md:9](), [examples/03-tailwind/README.md:24-26](), [examples/03-tailwind/README.md:49]()

### TranscriptOverlay Styling

The `TranscriptOverlay` component can be enhanced with Tailwind utilities:

**Common styling patterns**:

```typescript
<TranscriptOverlay 
  className="absolute bottom-20 left-0 right-0 px-4 text-center text-foreground/90 backdrop-blur-md bg-background/50 rounded-lg mx-auto max-w-2xl"
/>
```

**Key Tailwind utilities used**:
- `absolute` positioning to overlay on visualizer
- `backdrop-blur-md` for glassmorphism effect
- `bg-background/50` for semi-transparent background
- `text-foreground/90` for slightly muted text
- `max-w-2xl` for responsive width constraint

**Sources**: [examples/03-tailwind/README.md:10](), [examples/03-tailwind/README.md:39]()

---

## Connection State Management

### Hook Usage

The example uses connection state hooks to manage UI based on connection status:

```mermaid
graph TB
    Hook["usePipecatConnectionState(client)"]
    State["Connection State Object"]
    
    Hook --> State
    
    subgraph "State Properties"
        isConnected["isConnected: boolean"]
        isConnecting["isConnecting: boolean"]
        isDisconnected["isDisconnected: boolean"]
    end
    
    State --> isConnected
    State --> isConnecting
    State --> isDisconnected
    
    subgraph "UI Behavior"
        isConnected -.->|true| ShowViz["Show PlasmaVisualizer"]
        isConnecting -.->|true| ShowLoader["Show loading state"]
        isDisconnected -.->|true| ShowIdle["Show idle state"]
    end
```

**Implementation pattern**:

```typescript
import { usePipecatConnectionState } from '@pipecat-ai/voice-ui-kit';

const { isConnected, isConnecting } = usePipecatConnectionState(client);

// Conditional rendering with Tailwind
<div className={cn(
  "transition-opacity duration-300",
  isConnected ? "opacity-100" : "opacity-0"
)}>
  <PlasmaVisualizer participantType="bot" />
</div>
```

**Sources**: [examples/03-tailwind/README.md:37]()

---

## Tailwind Utility Patterns

### Layout and Spacing

Common utility combinations used in the example:

| Pattern | Classes | Purpose |
|---------|---------|---------|
| Full-screen container | `w-full h-dvh` | Main app container |
| Centered content | `flex items-center justify-center` | Component centering |
| Responsive padding | `px-4 md:px-8 lg:px-16` | Adaptive spacing |
| Fixed bottom bar | `fixed bottom-0 left-0 right-0` | Control bar positioning |

### Color and Theming

The example integrates with Voice UI Kit's CSS variable system:

**Color utilities**:
- `bg-background` - Main background color
- `text-foreground` - Primary text color
- `bg-primary` - Accent/brand color
- `border-border` - Border color
- `bg-muted` - Subdued background

**Opacity modifiers**:
- `/10`, `/20`, `/50`, `/90` - Opacity levels for layering

**Sources**: [examples/03-tailwind/README.md:45-49](), [pnpm-lock.yaml:192-194]()

---

## Animation and Transitions

### tw-animate-css Integration

The example includes `tw-animate-css` for extended animation utilities:

**Common animations**:

```typescript
// Fade in animation
<div className="animate-fade-in">
  <PlasmaVisualizer />
</div>

// Slide up animation
<ControlBar className="animate-slide-up">
  {/* Controls */}
</ControlBar>

// Pulse animation for connecting state
{isConnecting && (
  <div className="animate-pulse">
    Connecting...
  </div>
)}
```

**Transition utilities**:

```typescript
// Smooth state transitions
<div className="transition-all duration-300 ease-in-out">
  {/* Content */}
</div>

// Conditional transitions
className={cn(
  "transition-opacity duration-500",
  isVisible ? "opacity-100" : "opacity-0"
)}
```

**Sources**: [examples/03-tailwind/package.json:17]()

---

## Setup and Execution

### Installation Steps

```bash
# Navigate to repository root and build dependencies
cd ../..
pnpm i
pnpm build

# Navigate to example directory
cd examples/03-tailwind
pnpm install

# Install Three.js for PlasmaVisualizer
pnpm add three

# Start development server
pnpm dev
```

The application runs at `http://localhost:3000`.

**Sources**: [examples/03-tailwind/README.md:15-29]()

### Build Scripts

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev` | Start development server |
| `build` | `next build` | Production build |
| `start` | `next start` | Serve production build |
| `lint` | `next lint` | Run ESLint checks |

**Sources**: [examples/03-tailwind/package.json:5-10]()

---

## Integration with Voice UI Kit

### Import Pattern

```mermaid
graph LR
    App["Application Code"]
    VUIKit["@pipecat-ai/voice-ui-kit"]
    TW["Tailwind CSS"]
    
    subgraph "Voice UI Kit Imports"
        PAB["PipecatAppBase"]
        Hooks["usePipecatConnectionState"]
        Components["PlasmaVisualizer<br/>TranscriptOverlay<br/>ControlBar<br/>UserAudioControl<br/>ConnectButton"]
    end
    
    subgraph "Styling Layer"
        TWUtils["Utility Classes"]
        CustomCSS["Custom CSS"]
        Animations["tw-animate-css"]
    end
    
    App --> VUIKit
    App --> TW
    
    VUIKit --> PAB
    VUIKit --> Hooks
    VUIKit --> Components
    
    TW --> TWUtils
    TW --> CustomCSS
    TW --> Animations
    
    Components -.->|styled by| TWUtils
```

**Typical import structure**:

```typescript
// Voice UI Kit components and hooks
import {
  PipecatAppBase,
  usePipecatConnectionState,
  PlasmaVisualizer,
  TranscriptOverlay,
  ControlBar,
  UserAudioControl,
  ConnectButton
} from '@pipecat-ai/voice-ui-kit';

// Voice UI Kit base styles
import '@pipecat-ai/voice-ui-kit/styles';

// Utility function for className merging
import { cn } from '@pipecat-ai/voice-ui-kit';
```

**Sources**: [examples/03-tailwind/README.md:33-42]()

---

## Key Differences from Other Examples

### Comparison Matrix

| Feature | 03-tailwind | 01-console | 02-components |
|---------|-------------|------------|---------------|
| Client Setup | `PipecatAppBase` | `ConsoleTemplate` | Manual `PipecatClient` |
| UI Approach | Custom composition | Pre-built template | Individual components |
| Styling Focus | **Tailwind utilities** | Theme variables | Basic styling |
| Visualization | `PlasmaVisualizer` | `VoiceVisualizer` | `PlasmaVisualizer` |
| Complexity | Medium | Low | High |
| Customization | High (styling) | Low | High (architecture) |

**When to use this example**:
- Need custom UI layout with extensive styling control
- Want simplified client management (vs. 02-components)
- Require advanced Tailwind patterns like gradients, animations
- Building a design system on top of Voice UI Kit

**Sources**: [examples/03-tailwind/README.md:1-50](), [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50]()

---

## Framework Configuration

### Next.js Integration

The example uses Next.js 15 with the App Router:

**Project structure**:
- `app/` directory for pages and layouts
- `app/api/` for API routes (WebRTC offer endpoint)
- Built-in PostCSS processing for Tailwind

**Tailwind configuration file**:

Typically includes Voice UI Kit content paths:

```javascript
// tailwind.config.ts
module.exports = {
  content: [
    './app/**/*.{ts,tsx}',
    './components/**/*.{ts,tsx}',
    './node_modules/@pipecat-ai/voice-ui-kit/dist/**/*.js'
  ],
  // Additional configuration
}
```

**Sources**: [examples/03-tailwind/package.json:14](), [examples/03-tailwind/README.md:43-49]()

---

## Best Practices

### Tailwind Utility Usage

1. **Use the `cn()` utility for conditional classes**:
   ```typescript
   import { cn } from '@pipecat-ai/voice-ui-kit';
   
   <div className={cn(
     "base-classes",
     condition && "conditional-classes"
   )} />
   ```

2. **Leverage CSS variables from Voice UI Kit**:
   ```typescript
   // Uses theme colors
   <div className="bg-background text-foreground" />
   ```

3. **Apply responsive utilities**:
   ```typescript
   <div className="px-4 md:px-8 lg:px-16 xl:px-24" />
   ```

4. **Combine with animations**:
   ```typescript
   <div className="transition-all duration-300 animate-fade-in" />
   ```

**Sources**: [examples/03-tailwind/README.md:11](), [examples/03-tailwind/package.json:17]()

---

# Page: Vite Example

# Vite Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/src/main.tsx](examples/04-vite/src/main.tsx)
- [examples/05-themes/README.md](examples/05-themes/README.md)

</details>



This document describes the Vite integration example located at [examples/04-vite/](), which demonstrates how to use the Voice UI Kit with Vite as the build tool instead of Next.js. This example showcases a card-based UI layout using `PipecatAppBase` for simplified client management.

For information about using Next.js with the Voice UI Kit, see [Console Example](#7.1). For custom theming with Vite, see [Themes Example](#7.5). For details about the `PipecatAppBase` component used in this example, see [PipecatAppBase](#4.2).

---

## Purpose and Architecture

The Vite example provides a minimal React application that demonstrates Voice UI Kit integration without a framework-specific backend like Next.js. It uses Vite's fast development server and build system, making it suitable for projects that don't require server-side rendering or API routes.

### Project Structure

```mermaid
graph TB
    subgraph "examples/04-vite"
        Main["src/main.tsx<br/>Application Entry"]
        CSS["src/index.css<br/>Styles"]
        Index["index.html<br/>HTML Template"]
        ViteConfig["vite.config.ts<br/>Build Configuration"]
        Package["package.json<br/>Dependencies"]
    end
    
    subgraph "Core Components"
        PAB["PipecatAppBase<br/>Client Wrapper"]
        App["App Component<br/>UI Layout"]
        Card["Card + CardContent<br/>Container"]
        VV["VoiceVisualizer<br/>Audio Display"]
        UAC["UserAudioControl<br/>Mic Control"]
        CB["ConnectButton<br/>Connection Control"]
    end
    
    subgraph "Support Components"
        FSC["FullScreenContainer<br/>Layout"]
        SL["SpinLoader<br/>Loading State"]
        EC["ErrorCard<br/>Error Display"]
    end
    
    Main --> CSS
    Main --> PAB
    PAB --> App
    App --> Card
    Card --> VV
    Card --> UAC
    Card --> CB
    PAB --> SL
    PAB --> EC
    Main --> FSC
    FSC --> PAB
    
    ViteConfig -.->|configures| Main
    Package -.->|defines deps| Main
```

**Sources**: [examples/04-vite/src/main.tsx](), [examples/04-vite/README.md]()

---

## Key Differences from Next.js Examples

The Vite example differs from Next.js-based examples in several ways:

| Aspect | Vite Example | Next.js Examples |
|--------|--------------|------------------|
| **Build Tool** | Vite 7 | Next.js 15 App Router |
| **Dev Server Port** | 5173 (default Vite) | 3000 (default Next.js) |
| **Entry Point** | `src/main.tsx` with `createRoot` | `app/page.tsx` with server components |
| **Theme Provider** | Uses `noThemeProvider` prop | Wraps with `ThemeProvider` |
| **Backend Integration** | Requires separate backend | Can use Next.js API routes |
| **Module System** | Pure ESM | Next.js module resolution |

**Sources**: [examples/04-vite/README.md:5-11](), [examples/01-console/README.md:39-43]()

---

## Component Architecture

The application follows a render props pattern with `PipecatAppBase` handling client lifecycle management.

### Component Hierarchy

```mermaid
graph TB
    Root["createRoot()<br/>React 19 Root API"]
    StrictMode["StrictMode<br/>Development Checks"]
    FSC["FullScreenContainer<br/>Layout Wrapper"]
    PAB["PipecatAppBase<br/>connectParams, transportType"]
    RenderProp["Render Prop Function<br/>({client, handleConnect, handleDisconnect, error})"]
    
    Conditional{{"Conditional Rendering"}}
    
    NoClient["!client<br/>SpinLoader"]
    HasError["error<br/>ErrorCard"]
    Ready["App Component<br/>Main UI"]
    
    Root --> StrictMode
    StrictMode --> FSC
    FSC --> PAB
    PAB --> RenderProp
    RenderProp --> Conditional
    
    Conditional -->|"client === null"| NoClient
    Conditional -->|"error !== null"| HasError
    Conditional -->|"ready"| Ready
    
    subgraph "App Component Layout"
        Ready --> Card["Card<br/>size='lg' shadow='xlong'"]
        Card --> CardContent["CardContent<br/>flex flex-col gap-4"]
        CardContent --> VV["VoiceVisualizer<br/>participantType='bot'"]
        CardContent --> Divider["Divider<br/>Visual Separator"]
        CardContent --> Controls["Control Group<br/>flex flex-col gap-4"]
        Controls --> UAC["UserAudioControl<br/>size='lg'"]
        Controls --> CB["ConnectButton<br/>size='lg'<br/>onConnect/onDisconnect"]
    end
```

**Sources**: [examples/04-vite/src/main.tsx:45-77]()

---

## Main Entry Point

The application entry point at [examples/04-vite/src/main.tsx]() implements the complete application lifecycle.

### PipecatAppBase Configuration

The `PipecatAppBase` component is configured with specific props:

```
PipecatAppBase props:
├── connectParams: { webrtcUrl: "/api/offer" }
├── initDevicesOnMount: true
├── transportType: "smallwebrtc"
└── noThemeProvider: true
```

The `noThemeProvider` prop is significant—it prevents `PipecatAppBase` from rendering its own `ThemeProvider`, allowing the application to manage theming independently or skip it entirely.

**Sources**: [examples/04-vite/src/main.tsx:48-54]()

### Render Props Pattern

The render function receives props from `PipecatAppBase`:

| Prop | Type | Purpose |
|------|------|---------|
| `client` | `PipecatClient \| null` | Pipecat client instance, null during initialization |
| `handleConnect` | `() => Promise<void>` | Initiates WebRTC connection |
| `handleDisconnect` | `() => Promise<void>` | Closes WebRTC connection |
| `error` | `string \| null` | Error message if connection fails |

**Sources**: [examples/04-vite/src/main.tsx:56-71]()

---

## App Component Implementation

The `App` component at [examples/04-vite/src/main.tsx:20-43]() defines the UI layout using Voice UI Kit components.

### UI Component Composition

```mermaid
graph TB
    App["App Component<br/>Receives PipecatBaseChildProps"]
    
    subgraph "Card Container"
        Card["Card<br/>size='lg' shadow='xlong' rounded='xl'"]
        CardContent["CardContent<br/>flex flex-col gap-4"]
    end
    
    subgraph "Visualizer Section"
        VV["VoiceVisualizer<br/>participantType='bot'<br/>className='bg-accent rounded-lg'"]
    end
    
    subgraph "Divider"
        Div["Divider<br/>Visual Separator"]
    end
    
    subgraph "Controls Section"
        ControlsWrapper["div<br/>flex flex-col gap-4"]
        UAC["UserAudioControl<br/>size='lg'"]
        CB["ConnectButton<br/>size='lg'<br/>onConnect/onDisconnect"]
    end
    
    App --> Card
    Card --> CardContent
    CardContent --> VV
    CardContent --> Div
    CardContent --> ControlsWrapper
    ControlsWrapper --> UAC
    ControlsWrapper --> CB
```

### Component Properties

The `VoiceVisualizer` displays bot audio activity with custom styling:
- `participantType="bot"` - Visualizes bot audio track
- `className="bg-accent rounded-lg"` - Applies accent background and rounded corners

The `UserAudioControl` and `ConnectButton` both use `size="lg"` for consistent large sizing.

**Sources**: [examples/04-vite/src/main.tsx:20-43]()

---

## State Flow

The application state flows through the render props pattern from `PipecatAppBase` to child components.

```mermaid
sequenceDiagram
    participant User
    participant Vite as "Vite Dev Server"
    participant Main as "main.tsx"
    participant PAB as "PipecatAppBase"
    participant Client as "PipecatClient"
    participant App as "App Component"
    participant UI as "UI Components"
    
    User->>Vite: Navigate to localhost:5173
    Vite->>Main: Load application
    Main->>PAB: Mount with config
    PAB->>Client: Create client (null initially)
    PAB->>Main: Render with client=null
    Main->>UI: Render SpinLoader
    
    PAB->>Client: Initialize devices
    Client-->>PAB: Ready
    PAB->>Main: Render with client instance
    Main->>App: Pass handleConnect/handleDisconnect
    App->>UI: Render Card with controls
    
    User->>UI: Click ConnectButton
    UI->>App: Trigger handleConnect
    App->>PAB: handleConnect()
    PAB->>Client: connect()
    Client-->>PAB: Connection established
    PAB->>UI: Update connection state
    
    User->>UI: Interact with audio
    UI->>Client: Media operations
    Client-->>UI: State updates
```

**Sources**: [examples/04-vite/src/main.tsx:45-77]()

---

## Build Configuration

While the Vite configuration file is not included in the provided files, the example uses standard Vite 7 configuration for React applications.

### Development Workflow

The development process follows this sequence:

```bash
# From repository root
pnpm i              # Install all workspace dependencies
pnpm build          # Build @pipecat-ai/voice-ui-kit package

# From examples/04-vite
cd examples/04-vite
pnpm install        # Install example dependencies
pnpm dev            # Start Vite dev server (port 5173)
```

### Dependency Structure

```mermaid
graph LR
    subgraph "Workspace Dependencies"
        VoiceKit["@pipecat-ai/voice-ui-kit<br/>workspace:*"]
    end
    
    subgraph "NPM Dependencies"
        ClientJS["@pipecat-ai/client-js<br/>^0.6.1"]
        ClientReact["@pipecat-ai/client-react<br/>^0.6.1"]
        React["react<br/>^19.0.0"]
        ReactDOM["react-dom<br/>^19.0.0"]
        Transport["@pipecat-ai/small-webrtc-transport"]
    end
    
    subgraph "Dev Dependencies"
        Vite["vite<br/>^7.0.0"]
        TypeScript["typescript<br/>~5.6.2"]
        ESLint["eslint<br/>^9.17.0"]
        Types["@types/react<br/>^19.0.1"]
    end
    
    VoiceKit --> ClientReact
    VoiceKit --> ClientJS
    VoiceKit --> React
    ClientReact --> ClientJS
    
    Vite -.->|builds| VoiceKit
    TypeScript -.->|type checks| VoiceKit
```

**Sources**: [examples/04-vite/README.md:13-29]()

---

## Backend Integration

The example connects to `/api/offer` endpoint for WebRTC signaling, specified in [examples/04-vite/src/main.tsx:50]():

```
connectParams={{
  webrtcUrl: "/api/offer",
}}
```

This endpoint must be provided by a separate backend service, as Vite does not have built-in API routing like Next.js. Common approaches include:

| Approach | Implementation |
|----------|----------------|
| **Vite Proxy** | Configure `server.proxy` in `vite.config.ts` to forward `/api/*` to backend |
| **Separate Backend** | Run backend service (Express, FastAPI, etc.) on different port |
| **Development Proxy** | Use tools like `http-proxy-middleware` for local development |

Unlike the Next.js console example which uses built-in API routes at [examples/01-console/app/api/offer/](), Vite applications require external backend configuration.

**Sources**: [examples/04-vite/src/main.tsx:48-51](), [examples/01-console/README.md]()

---

## Styling Integration

The example imports Voice UI Kit styles at [examples/04-vite/src/main.tsx:18]():

```
import "./index.css";
```

The `index.css` file typically includes:
- Voice UI Kit base styles
- Tailwind CSS directives
- Custom CSS variables for theming

Since the example uses `noThemeProvider={true}`, it manages styling independently and doesn't use the `ThemeProvider` component's automatic theme management.

**Sources**: [examples/04-vite/src/main.tsx:18]()

---

## Comparison with Other Examples

The Vite example serves as a foundation for framework-agnostic integration.

### Integration Complexity

```mermaid
graph LR
    subgraph "Simplest"
        Console["Console Example<br/>ConsoleTemplate<br/>Full UI"]
    end
    
    subgraph "Balanced"
        Vite["Vite Example<br/>PipecatAppBase<br/>Custom UI"]
        Tailwind["Tailwind Example<br/>PipecatAppBase<br/>Advanced Styling"]
    end
    
    subgraph "Most Control"
        Components["Components Example<br/>Direct Client<br/>Manual Setup"]
    end
    
    Console -.->|"add customization"| Vite
    Vite -.->|"add styling"| Tailwind
    Vite -.->|"remove abstraction"| Components
```

### Feature Comparison

| Feature | Vite Example | Console Example | Components Example |
|---------|--------------|-----------------|-------------------|
| **Template** | None | ConsoleTemplate | None |
| **Helper** | PipecatAppBase | ConsoleTemplate | None |
| **Client Management** | Automatic | Automatic | Manual |
| **UI Complexity** | Card-based | Full interface | Custom composition |
| **Framework** | Vite | Next.js | Next.js |
| **Backend** | External | API routes | API routes |

**Sources**: [examples/04-vite/README.md](), [examples/01-console/README.md](), [examples/02-components/README.md]()

---

# Page: Themes Example

# Themes Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/package.json](docs/package.json)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



## Purpose and Scope

This page provides a walkthrough of the `examples/05-themes` application, which demonstrates how to implement a custom theme with custom fonts and a unique design system. The example showcases a terminal-inspired aesthetic using the VT323 monospace font and custom CSS variable overrides.

For general information about the theme system architecture, see [Theme System](#6.1). For guidance on creating custom themes, see [Custom Themes](#6.4). For other example applications, see [Examples](#7) and its sub-pages.

**Sources**: [examples/05-themes/README.md](), [examples/05-themes/package.json]()

---

## Project Structure

The 05-themes example uses Vite as the build tool (rather than Next.js used in other examples) and implements a terminal-style custom theme.

```mermaid
graph TB
    subgraph "examples/05-themes"
        Package["package.json<br/>Dependencies & Scripts"]
        Vite["vite.config.ts<br/>Build Configuration"]
        
        subgraph "Source Files"
            Main["src/main.tsx<br/>Entry Point"]
            App["src/App.tsx<br/>Root Component"]
            Theme["src/theme/<br/>Custom Theme CSS"]
            Components["src/components/<br/>Custom Components"]
        end
        
        subgraph "Theme Assets"
            Font["@fontsource/vt323<br/>Terminal Font"]
            CSS["Custom CSS Variables<br/>Terminal Colors"]
        end
        
        subgraph "Voice UI Kit"
            VUIKit["@pipecat-ai/voice-ui-kit<br/>workspace:*"]
            ThemeProvider["ThemeProvider"]
            BaseComponents["Base Components"]
        end
    end
    
    Package --> Vite
    Package --> Font
    Package --> VUIKit
    
    Main --> App
    App --> ThemeProvider
    App --> Theme
    App --> Components
    
    Theme --> CSS
    Font --> Theme
    
    ThemeProvider --> BaseComponents
    Components --> BaseComponents
    CSS --> Components
    
    style Package fill:#f9f9f9
    style Vite fill:#f9f9f9
    style Theme fill:#e8f4f8
    style Font fill:#fff4e6
```

**Key Dependencies**:

| Package | Version | Purpose |
|---------|---------|---------|
| `@pipecat-ai/voice-ui-kit` | workspace:* | Core voice UI components |
| `@fontsource/vt323` | ^5.2.6 | Terminal-style monospace font |
| `@tailwindcss/vite` | ^4.1.12 | Tailwind CSS 4 Vite plugin |
| `tailwindcss` | ^4.1.12 | Utility-first CSS framework |
| `vite` | ^7.0.4 | Build tool and dev server |

**Sources**: [examples/05-themes/package.json:1-35](), [examples/05-themes/README.md:1-47]()

---

## Custom Theme Implementation

The example implements a terminal-inspired theme by overriding CSS variables defined in the base voice-ui-kit styles.

### CSS Variable Override Pattern

```mermaid
graph LR
    subgraph "Voice UI Kit Base"
        BaseCSS["voice-ui-kit.css<br/>Default Variables"]
        BaseVars["--background<br/>--foreground<br/>--primary<br/>etc."]
    end
    
    subgraph "Custom Theme"
        ThemeCSS["terminal.css<br/>Theme Overrides"]
        ThemeVars["--background: #000<br/>--foreground: #0f0<br/>--primary: #0f0"]
    end
    
    subgraph "Components"
        UIComponents["Button, Card, etc.<br/>Consume Variables"]
    end
    
    BaseCSS --> BaseVars
    ThemeCSS --> ThemeVars
    
    BaseVars -.->|"cascading"| ThemeVars
    ThemeVars --> UIComponents
    
    style BaseCSS fill:#f9f9f9
    style ThemeCSS fill:#e8f4f8
    style UIComponents fill:#fff4e6
```

The custom theme typically defines CSS variables in a `:root` selector or within a scoped class (e.g., `.terminal-theme`) that override the default values:

```css
/* Example terminal theme structure */
:root {
  /* Terminal green background */
  --background: 0 0% 0%;
  --foreground: 120 100% 50%;
  
  /* Primary color in terminal green */
  --primary: 120 100% 50%;
  --primary-foreground: 0 0% 0%;
  
  /* Terminal-style borders and accents */
  --border: 120 100% 25%;
  --muted: 120 100% 10%;
}
```

**Sources**: [examples/05-themes/README.md:6-11]()

---

## Font Integration

The example demonstrates custom font integration using the `@fontsource/vt323` package, which provides the VT323 terminal-style monospace font.

### Font Loading Process

```mermaid
sequenceDiagram
    participant Package as package.json
    participant Main as main.tsx
    participant Font as @fontsource/vt323
    participant CSS as Theme CSS
    participant DOM as Browser DOM
    
    Package->>Font: Install dependency
    Main->>Font: import '@fontsource/vt323'
    Font->>DOM: Load font files
    CSS->>CSS: Define font-family
    CSS->>DOM: Apply to elements
    DOM->>DOM: Render with VT323
```

**Implementation Pattern**:

1. **Install font package**: Listed in [examples/05-themes/package.json:13]()
2. **Import in entry point**: Font is imported at the application entry point to ensure it loads before rendering
3. **Apply via CSS**: The font family is applied through CSS variables:

```css
:root {
  --font-mono: 'VT323', monospace;
}

body {
  font-family: var(--font-mono);
}
```

**Sources**: [examples/05-themes/package.json:13](), [examples/05-themes/README.md:8]()

---

## Theme Provider Configuration

The example uses the `ThemeProvider` component from voice-ui-kit to manage theme state and persistence.

```mermaid
graph TB
    subgraph "Application Root"
        Main["main.tsx<br/>ReactDOM.render"]
        App["App.tsx"]
    end
    
    subgraph "Theme Management"
        ThemeProvider["ThemeProvider<br/>from voice-ui-kit"]
        ThemeState["Theme State<br/>localStorage persistence"]
        ThemeContext["React Context<br/>theme, setTheme"]
    end
    
    subgraph "Child Components"
        Console["ConsoleTemplate<br/>or Custom UI"]
        Controls["Control Components"]
        Panels["Event Stream Panel"]
    end
    
    Main --> App
    App --> ThemeProvider
    ThemeProvider --> ThemeState
    ThemeProvider --> ThemeContext
    
    ThemeContext --> Console
    ThemeContext --> Controls
    ThemeContext --> Panels
    
    Console -.->|"reads theme"| ThemeContext
    Controls -.->|"reads theme"| ThemeContext
    Panels -.->|"reads theme"| ThemeContext
    
    style ThemeProvider fill:#e8f4f8
    style ThemeState fill:#fff4e6
```

**Basic Setup**:

```tsx
// Import theme provider
import { ThemeProvider } from '@pipecat-ai/voice-ui-kit';
import '@pipecat-ai/voice-ui-kit/styles';

// Import custom font
import '@fontsource/vt323';

// Import custom theme CSS
import './theme/terminal.css';

function App() {
  return (
    <ThemeProvider defaultTheme="terminal">
      {/* Application components */}
    </ThemeProvider>
  );
}
```

**Sources**: [examples/05-themes/README.md:32-38]()

---

## Custom Component Examples

The example includes custom-styled components that utilize the terminal theme.

### Event Stream Panel

The example features an `EventStreamPanel` component that displays real-time RTVI events in a terminal-style interface:

```mermaid
graph TB
    subgraph "EventStreamPanel Component"
        Component["EventStreamPanel"]
        Hook["usePipecatEventStream<br/>Hook"]
        State["Event Buffer State"]
        
        subgraph "UI Elements"
            Container["Scrollable Container"]
            EventList["Event List"]
            EventItem["Individual Events<br/>Timestamp + Data"]
        end
    end
    
    Hook --> State
    State --> Component
    Component --> Container
    Container --> EventList
    EventList --> EventItem
    
    EventItem -.->|"styled with"| ThemeVars["--foreground<br/>--muted<br/>--border"]
    
    style Component fill:#e8f4f8
    style Hook fill:#fff4e6
```

The panel demonstrates:
- Real-time event stream visualization
- Terminal-style formatting with monospace font
- Theme-aware colors for different event types
- Auto-scrolling behavior

**Sources**: [examples/05-themes/README.md:9](), [examples/05-themes/README.md:35]()

### Custom Control Components

The example includes custom button variants styled to match the terminal aesthetic:

```mermaid
graph LR
    subgraph "Button Component Styling"
        BaseButton["Button<br/>Base Component"]
        ThemeVars["CSS Variables<br/>--primary, --border"]
        CustomStyles["Terminal Styles<br/>Borders, Colors"]
        
        BaseButton --> ThemeVars
        ThemeVars --> CustomStyles
        CustomStyles --> Rendered["Rendered Button<br/>Terminal Aesthetic"]
    end
    
    style BaseButton fill:#f9f9f9
    style ThemeVars fill:#e8f4f8
    style CustomStyles fill:#fff4e6
```

Custom styling typically involves:
- Overriding default button variants
- Applying terminal green borders
- Using monospace font for button text
- Adding terminal-style focus states

**Sources**: [examples/05-themes/README.md:10](), [examples/05-themes/README.md:36]()

---

## Build Configuration

The example uses Vite with Tailwind CSS 4 integration for building and serving the application.

### Vite Configuration Structure

```mermaid
graph TB
    subgraph "vite.config.ts"
        ViteConfig["Vite Configuration"]
        ReactPlugin["@vitejs/plugin-react<br/>JSX Transform"]
        TailwindPlugin["@tailwindcss/vite<br/>CSS Processing"]
    end
    
    subgraph "Build Process"
        Source["src/**/*.tsx"]
        CSS["src/**/*.css"]
        
        Build["Vite Build"]
        Dist["dist/<br/>Compiled Output"]
    end
    
    ViteConfig --> ReactPlugin
    ViteConfig --> TailwindPlugin
    
    Source --> Build
    CSS --> Build
    
    ReactPlugin --> Build
    TailwindPlugin --> Build
    
    Build --> Dist
    
    style ViteConfig fill:#e8f4f8
    style Build fill:#fff4e6
```

**Configuration Pattern**:

The Vite configuration in [examples/05-themes/vite.config.ts]() includes:
- `@vitejs/plugin-react` for React support
- `@tailwindcss/vite` for Tailwind CSS 4 processing

**Dependencies**:
- `@tailwindcss/vite`: [examples/05-themes/package.json:15]()
- `tailwindcss`: [examples/05-themes/package.json:30]()
- `vite`: [examples/05-themes/package.json:33]()

**Sources**: [examples/05-themes/package.json:21-35]()

---

## Running the Example

### Setup and Development Workflow

```mermaid
graph TB
    subgraph "Workspace Setup"
        Root["Repository Root<br/>pnpm workspace"]
        Build["Build voice-ui-kit<br/>pnpm build"]
    end
    
    subgraph "Example Setup"
        Navigate["cd examples/05-themes"]
        Install["pnpm install"]
        Dev["pnpm dev"]
    end
    
    subgraph "Runtime"
        ViteDev["Vite Dev Server<br/>localhost:5173"]
        HMR["Hot Module Replacement"]
        Browser["Browser Preview"]
    end
    
    Root --> Build
    Build --> Navigate
    Navigate --> Install
    Install --> Dev
    
    Dev --> ViteDev
    ViteDev --> HMR
    ViteDev --> Browser
    
    style Build fill:#e8f4f8
    style Dev fill:#fff4e6
    style ViteDev fill:#ffe8cc
```

**Step-by-Step Instructions**:

1. **Build workspace dependencies**:
   ```bash
   cd ../..
   pnpm i
   pnpm build
   ```

2. **Install example dependencies**:
   ```bash
   cd examples/05-themes
   pnpm install
   ```

3. **Start development server**:
   ```bash
   pnpm dev
   ```

4. **Access application**:
   Open [http://localhost:5173](http://localhost:5173) to view the terminal-themed interface.

**Available Scripts** (from [examples/05-themes/package.json:6-10]()):

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `vite` | Start development server |
| `build` | `tsc -b && vite build` | Type-check and build for production |
| `lint` | `eslint .` | Run ESLint checks |
| `preview` | `vite preview` | Preview production build |

**Sources**: [examples/05-themes/README.md:13-29](), [examples/05-themes/package.json:6-10]()

---

## Key Implementation Concepts

### Theme Customization Approach

```mermaid
graph TB
    subgraph "Customization Layers"
        Base["Base Theme<br/>voice-ui-kit defaults"]
        Override["CSS Variable Overrides<br/>terminal.css"]
        Font["Font Replacement<br/>VT323"]
        Component["Component Variants<br/>Custom styles"]
    end
    
    subgraph "Result"
        Terminal["Terminal Theme<br/>Complete Custom Look"]
    end
    
    Base --> Override
    Override --> Font
    Font --> Component
    Component --> Terminal
    
    style Base fill:#f9f9f9
    style Override fill:#e8f4f8
    style Font fill:#fff4e6
    style Component fill:#ffe8cc
    style Terminal fill:#d4f1d4
```

The example demonstrates a layered approach to theme customization:

1. **Foundation**: Use voice-ui-kit's base components and default theme structure
2. **Override**: Define custom CSS variable values for colors, spacing, and sizing
3. **Typography**: Replace default fonts with custom font families (VT323)
4. **Components**: Create custom variants or styled components that leverage the theme variables
5. **Integration**: Wrap the application in `ThemeProvider` to activate the custom theme

This pattern allows complete visual transformation while maintaining component functionality and accessibility.

**Sources**: [examples/05-themes/README.md:1-47]()

---

## Framework and Tooling Summary

| Technology | Version | Purpose |
|------------|---------|---------|
| Vite | 7.0.4 | Build tool and dev server |
| React | 19.2.1 | UI framework |
| Tailwind CSS | 4.1.12 | Utility-first CSS |
| TypeScript | ~5.8.3 | Type-safe development |
| @fontsource/vt323 | 5.2.6 | Custom font integration |

The example uses Vite instead of Next.js to demonstrate that the voice-ui-kit works with any React build tool. The Tailwind CSS 4 integration provides utility classes while the custom CSS variables enable deep theme customization.

**Sources**: [examples/05-themes/README.md:40-46](), [examples/05-themes/package.json:12-35]()

---

# Page: Build & Deploy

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

# Page: Build Configuration

# Build Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [package/package.json](package/package.json)

</details>



This document covers the build configuration system for the `@pipecat-ai/voice-ui-kit` library, including package setup, build tooling, and output generation. The build system uses Vite as the primary bundler with TypeScript compilation to produce multiple distribution formats.

For information about the automated CI/CD workflows, see [CI/CD Pipeline](#7.2). For details about dependency management and external integrations, see [Dependencies & Package Management](#7.3).

## Build Pipeline Overview

The build configuration orchestrates TypeScript compilation and Vite bundling to generate multiple output formats from the source code.

### Build Pipeline Flow

```mermaid
flowchart TD
    src["src/"] --> tsc["TypeScript Compiler (tsc -b)"]
    tsc --> vite["Vite Build Process"]
    
    subgraph "Vite Plugins"
        react["@vitejs/plugin-react"]
        dts["vite-plugin-dts"]
    end
    
    vite --> react
    vite --> dts
    
    subgraph "Entry Points"
        indexEntry["src/index.ts"]
        webglEntry["src/visualizers/webgl/index.ts"]
    end
    
    indexEntry --> vite
    webglEntry --> vite
    
    subgraph "Output Formats"
        esmIndex["dist/index.mjs"]
        cjsIndex["dist/index.cjs"]
        esmWebgl["dist/webgl.mjs"]
        cjsWebgl["dist/webgl.cjs"]
        types["dist/*.d.ts"]
        styles["dist/voice-ui-kit.css"]
    end
    
    vite --> esmIndex
    vite --> cjsIndex
    vite --> esmWebgl
    vite --> cjsWebgl
    dts --> types
    vite --> styles
```

**Sources:** [package.json:38](), [vite.config.ts:1-53](), [tsconfig.json:1-29]()

## Package Configuration

The [package.json:1-95]() file defines the library's metadata, export structure, and build scripts.

### Core Package Metadata

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `@pipecat-ai/voice-ui-kit` | NPM package identifier |
| `type` | `module` | Uses ES modules by default |
| `main` | `./dist/index.mjs` | Default entry point for imports |
| `types` | `./dist/index.d.ts` | TypeScript definitions entry point |

### Export Configuration

The package provides multiple export paths through the `exports` field:

```mermaid
graph LR
    subgraph "Package Exports"
        root["."]
        webgl["./webgl"]
        styles1["./styles"]
        styles2["./styles.css"]
    end
    
    subgraph "Export Targets"
        rootTypes["./dist/index.d.ts"]
        rootImport["./dist/index.mjs"]
        rootRequire["./dist/index.cjs"]
        
        webglTypes["./dist/webgl.d.ts"]
        webglImport["./dist/webgl.mjs"]
        webglRequire["./dist/webgl.cjs"]
        
        stylesFile["./dist/voice-ui-kit.css"]
    end
    
    root --> rootTypes
    root --> rootImport
    root --> rootRequire
    
    webgl --> webglTypes
    webgl --> webglImport
    webgl --> webglRequire
    
    styles1 --> stylesFile
    styles2 --> stylesFile
```

**Sources:** [package.json:8-21]()

### Build Scripts

The primary build script combines TypeScript compilation with Vite bundling:

- `build`: Executes `tsc -b && vite build` to compile TypeScript then bundle with Vite
- `lint`: Runs ESLint for code quality checks
- `ladle`: Serves the component development environment

**Sources:** [package.json:37-41]()

### Peer Dependencies

The package defines React and Three.js as peer dependencies to avoid bundling conflicts:

| Dependency | Version Range | Optional |
|------------|---------------|----------|
| `react` | `>=16.8.0 \|\| >=17.0.0 \|\| >=18.0.0` | Required |
| `react-dom` | `>=16.8.0 \|\| >=17.0.0 \|\| >=18.0.0` | Required |
| `three` | `>=0.140.0` | Optional |

**Sources:** [package.json:27-36]()

## Vite Build Configuration

The [vite.config.ts:1-53]() file configures Vite for library bundling with TypeScript support.

### Plugin Configuration

Two primary plugins handle React compilation and TypeScript definition generation:

- `@vitejs/plugin-react`: Handles JSX transformation and React-specific optimizations
- `vite-plugin-dts`: Generates TypeScript definition files with rollup support

**Sources:** [vite.config.ts:7-15]()

### Library Build Settings

The build configuration specifies library mode with multiple entry points:

```typescript
lib: {
  entry: {
    index: path.resolve(__dirname, "src/index.ts"),
    webgl: path.resolve(__dirname, "src/visualizers/webgl/index.ts"),
  },
  formats: ["es", "cjs"],
  fileName: (format, entryName) =>
    `${entryName}.${format === "es" ? "mjs" : "cjs"}`,
}
```

**Sources:** [vite.config.ts:24-32]()

### External Dependencies

React and React-DOM are marked as external to prevent bundling in the library output:

```typescript
external: [
  "react",
  "react-dom", 
  "react/jsx-runtime",
]
```

**Sources:** [vite.config.ts:35-40]()

### Path Resolution

A path alias `@` resolves to the `src` directory for cleaner imports throughout the codebase:

**Sources:** [vite.config.ts:17-21]()

## TypeScript Configuration

The [tsconfig.json:1-29]() configures TypeScript compilation for modern JavaScript features.

### Compilation Targets

| Setting | Value | Purpose |
|---------|-------|---------|
| `target` | `ES2022` | Output ECMAScript version |
| `lib` | `["ES2023", "DOM", "DOM.Iterable"]` | Available APIs and features |
| `module` | `ESNext` | Module system format |
| `jsx` | `react-jsx` | JSX transformation strategy |

### Module Resolution

The bundler mode configuration enables modern TypeScript features:

- `moduleResolution: "bundler"`: Uses bundler-specific resolution
- `allowImportingTsExtensions: true`: Allows `.ts` file imports
- `verbatimModuleSyntax: true`: Preserves import/export syntax
- `moduleDetection: "force"`: Forces module detection

**Sources:** [tsconfig.json:12-18]()

### Path Mapping

TypeScript path mapping aligns with Vite's alias configuration:

```json
"paths": {
  "@/*": ["./src/*"]
}
```

**Sources:** [tsconfig.json:4-6]()

## Output Structure and Distribution

The build process generates a structured output in the `dist` directory with multiple formats and entry points.

### Distribution Files

```mermaid
graph TD
    subgraph "dist/ Directory"
        indexMjs["index.mjs"]
        indexCjs["index.cjs"]
        indexDts["index.d.ts"]
        
        webglMjs["webgl.mjs"]
        webglCjs["webgl.cjs"] 
        webglDts["webgl.d.ts"]
        
        cssFile["voice-ui-kit.css"]
    end
    
    subgraph "Import Patterns"
        esImport["import { ConsoleTemplate } from '@pipecat-ai/voice-ui-kit'"]
        cjsRequire["const { ConsoleTemplate } = require('@pipecat-ai/voice-ui-kit')"]
        webglImport["import { WebGLVisualizer } from '@pipecat-ai/voice-ui-kit/webgl'"]
        stylesImport["import '@pipecat-ai/voice-ui-kit/styles'"]
    end
    
    indexMjs --> esImport
    indexCjs --> cjsRequire
    webglMjs --> webglImport
    cssFile --> stylesImport
```

**Sources:** [package.json:22-26](), [vite.config.ts:25-32]()

### Build Features

The build configuration includes several developer-friendly features:

- **Source Maps**: Generated for debugging support
- **No Minification**: Preserves readable output for library consumers
- **Type Definitions**: Complete TypeScript definitions with all exports
- **Dual Format**: Both ES modules and CommonJS for compatibility

**Sources:** [vite.config.ts:50-51](), [vite.config.ts:9-14]()

---

# Page: CI/CD Pipeline

# CI/CD Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)

</details>



The CI/CD pipeline for the voice-ui-kit repository uses GitHub Actions to automate build validation and package publishing. The system runs on every push and pull request to validate builds, and provides a manual workflow for versioning and publishing releases to NPM.

For information about the build configuration itself (Vite, TypeScript setup), see [Build Configuration](#8.1). For details about dependency management and package structure, see [Dependencies & Package Management](#8.4).

## Overview

The CI/CD pipeline consists of two GitHub Actions workflows:

| Workflow | File | Trigger | Purpose |
|----------|------|---------|---------|
| Build Check | `.github/workflows/build.yml` | Push to main, all PRs | Validates that code changes build successfully |
| Bump and Publish | `.github/workflows/publish.yml` | Manual dispatch | Versions, builds, and publishes releases to NPM |

## CI/CD Pipeline Architecture

```mermaid
flowchart TD
    subgraph "Triggers"
        PR["Pull Request"]
        Push["Push to main"]
        Manual["Manual workflow_dispatch"]
    end
    
    subgraph "GitHub Actions"
        BuildYml["build.yml"]
        PublishYml["publish.yml"]
    end
    
    subgraph "Build Steps"
        InstallPnpm["pnpm/action-setup@v4<br/>version: 10.14.0"]
        InstallDeps["pnpm install --frozen-lockfile"]
        BuildCmd["pnpm build"]
        VersionBump["pnpm version"]
    end
    
    subgraph "Publish Steps"
        PnpmPublish["pnpm publish"]
        GitPush["git push<br/>git push --tags"]
        CreateRelease["actions/create-release@v1"]
    end
    
    subgraph "Outputs"
        NPMRegistry["NPM Registry<br/>(@pipecat-ai/voice-ui-kit)"]
        GitTags["Git Tags<br/>(vX.Y.Z)"]
        GitHubRelease["GitHub Release"]
    end
    
    PR --> BuildYml
    Push --> BuildYml
    Manual --> PublishYml
    
    BuildYml --> InstallPnpm
    PublishYml --> InstallPnpm
    
    InstallPnpm --> InstallDeps
    InstallDeps --> BuildCmd
    
    PublishYml --> VersionBump
    VersionBump --> BuildCmd
    BuildCmd --> PnpmPublish
    PnpmPublish --> GitPush
    GitPush --> CreateRelease
    
    PnpmPublish --> NPMRegistry
    GitPush --> GitTags
    CreateRelease --> GitHubRelease
```

**Sources:** [.github/workflows/build.yml:1-29](), [.github/workflows/publish.yml:1-80]()

## Build Validation Workflow

The `build.yml` workflow runs on every push to main and on all pull requests to validate that code changes build successfully. This ensures that no broken code is merged into the main branch.

### Build Check Configuration

```mermaid
flowchart TD
    subgraph "Trigger Events"
        PushMain["on: push<br/>branches: [main]"]
        PullRequest["on: pull_request<br/>branches: ['*']"]
    end
    
    subgraph "Job: build"
        RunsOn["runs-on: ubuntu-latest"]
        Checkout["actions/checkout@v4"]
        InstallPnpm["pnpm/action-setup@v4<br/>version: 10.14.0"]
        SetupNode["actions/setup-node@v4<br/>node-version: '20'<br/>cache: 'pnpm'"]
        Install["pnpm install --frozen-lockfile"]
        Build["pnpm build"]
    end
    
    PushMain --> RunsOn
    PullRequest --> RunsOn
    RunsOn --> Checkout
    Checkout --> InstallPnpm
    InstallPnpm --> SetupNode
    SetupNode --> Install
    Install --> Build
```

**Sources:** [.github/workflows/build.yml:1-34]()

### Build Environment

| Component | Configuration | Purpose |
|-----------|---------------|---------|
| OS | `ubuntu-latest` | Linux build environment |
| pnpm Version | `10.14.0` | Monorepo package manager |
| Node.js Version | `'20'` | LTS runtime version |
| Cache Strategy | `cache: 'pnpm'` | Speeds up dependency installation |
| Install Command | `pnpm install --frozen-lockfile` | Reproducible dependency resolution |
| Build Command | `pnpm build` | Executes build across all workspaces |

The workflow uses pnpm's `--frozen-lockfile` flag to ensure that builds use exact dependency versions from `pnpm-lock.yaml`, preventing unexpected breakages from dependency updates.

**Sources:** [.github/workflows/build.yml:13-34]()

## Publishing Workflow

The `publish.yml` workflow is manually triggered via GitHub's workflow dispatch interface. It handles version bumping, building, publishing to NPM, and creating GitHub releases.

### Manual Trigger Configuration

The workflow accepts a `version_type` input parameter:

```mermaid
flowchart TD
    subgraph "workflow_dispatch Input"
        VersionType["version_type<br/>(choice)"]
        Patch["patch"]
        Minor["minor"]
        Major["major"]
        RC["rc"]
    end
    
    VersionType --> Patch
    VersionType --> Minor
    VersionType --> Major
    VersionType --> RC
```

**Sources:** [.github/workflows/publish.yml:3-16]()

### Publication Process

```mermaid
flowchart TD
    subgraph "Setup Phase"
        Checkout["actions/checkout@v4<br/>fetch-depth: 0"]
        InstallPnpm["pnpm/action-setup@v4<br/>version: 10.14.0"]
        SetupNode["actions/setup-node@v4<br/>node-version: '20'<br/>registry-url: npmjs.org"]
        InstallDeps["pnpm install --frozen-lockfile"]
        ConfigGit["git config<br/>user.name: 'GitHub Actions'<br/>user.email: 'github-actions@github.com'"]
    end
    
    subgraph "Version Management"
        BumpDecision{"version_type == 'rc'?"}
        BumpRC["pnpm version prerelease --preid=rc"]
        BumpStable["pnpm version patch|minor|major"]
        GetVersion["martinbeentjes/npm-get-version-action"]
    end
    
    subgraph "Build and Publish"
        Build["pnpm build<br/>(working-directory: package)"]
        PublishDecision{"version_type == 'rc'?"}
        PublishDev["pnpm publish --tag dev"]
        PublishLatest["pnpm publish --tag latest"]
        PushGit["git push<br/>git push --tags"]
        CreateRelease["actions/create-release@v1<br/>prerelease: conditional"]
    end
    
    Checkout --> InstallPnpm
    InstallPnpm --> SetupNode
    SetupNode --> InstallDeps
    InstallDeps --> ConfigGit
    ConfigGit --> BumpDecision
    
    BumpDecision -->|Yes| BumpRC
    BumpDecision -->|No| BumpStable
    BumpRC --> GetVersion
    BumpStable --> GetVersion
    
    GetVersion --> Build
    Build --> PublishDecision
    
    PublishDecision -->|Yes| PublishDev
    PublishDecision -->|No| PublishLatest
    PublishDev --> PushGit
    PublishLatest --> PushGit
    PushGit --> CreateRelease
```

**Sources:** [.github/workflows/publish.yml:18-90]()

### Version Type Logic

The workflow uses conditional shell logic to handle different version types:

| Version Type | Version Command | Publish Tag | Prerelease Flag | Example |
|--------------|-----------------|-------------|-----------------|---------|
| `patch` | `pnpm version patch` | `latest` | `false` | 0.1.4 → 0.1.5 |
| `minor` | `pnpm version minor` | `latest` | `false` | 0.1.4 → 0.2.0 |
| `major` | `pnpm version major` | `latest` | `false` | 0.1.4 → 1.0.0 |
| `rc` | `pnpm version prerelease --preid=rc` | `dev` | `true` | 0.1.4 → 0.1.5-rc.0 |

The version bump occurs in the `package/` directory and uses conditional bash logic:

```bash
if [ "${{ github.event.inputs.version_type }}" = "rc" ]; then
  pnpm version prerelease --preid=rc
else
  pnpm version ${{ github.event.inputs.version_type }}
fi
```

The publish command similarly uses conditionals:

```bash
if [ "${{ github.event.inputs.version_type }}" = "rc" ]; then
  pnpm publish --tag dev
else
  pnpm publish --tag latest
fi
```

**Sources:** [.github/workflows/publish.yml:46-54](), [.github/workflows/publish.yml:66-74](), [.github/workflows/publish.yml:90]()

### Authentication and Git Configuration

The workflow requires two secrets and configures Git for automated commits:

#### Secrets Configuration

| Secret | Usage | Line Reference |
|--------|-------|----------------|
| `secrets.GITHUB_TOKEN` | Checkout, push, GitHub release creation | [.github/workflows/publish.yml:25]() |
| `secrets.NPM_TOKEN` | NPM package publishing | [.github/workflows/publish.yml:75]() |

#### Git Identity Configuration

The workflow configures Git identity for automated version commits:

```yaml
- name: Configure Git
  run: |
    git config --global user.name 'GitHub Actions'
    git config --global user.email 'github-actions@github.com'
```

This allows the `pnpm version` command to create commits that are attributed to the GitHub Actions bot.

**Sources:** [.github/workflows/publish.yml:41-45]()

## Common Configuration

Both workflows share common configuration patterns:

### Shared Environment Configuration

| Component | Build Workflow | Publish Workflow |
|-----------|----------------|------------------|
| `runs-on` | `ubuntu-latest` | `ubuntu-latest` |
| pnpm Version | `10.14.0` | `10.14.0` |
| Node.js Version | `'20'` | `'20'` |
| Checkout Action | `actions/checkout@v4` | `actions/checkout@v4` |
| Checkout Depth | default (1) | `0` (full history) |
| Install Command | `pnpm install --frozen-lockfile` | `pnpm install --frozen-lockfile` |

The publish workflow uses `fetch-depth: 0` to ensure full git history is available for version tag operations.

**Sources:** [.github/workflows/build.yml:13-30](), [.github/workflows/publish.yml:19-39]()

### NPM Registry Configuration

The publish workflow configures NPM registry authentication:

```mermaid
flowchart TD
    subgraph "Node Setup"
        SetupNode["actions/setup-node@v4<br/>node-version: '20'<br/>registry-url: 'https://registry.npmjs.org'"]
    end
    
    subgraph "Authentication"
        NpmToken["env:<br/>NODE_AUTH_TOKEN: secrets.NPM_TOKEN"]
    end
    
    subgraph "Publish Commands"
        LatestTag["pnpm publish --tag latest<br/>(for patch, minor, major)"]
        DevTag["pnpm publish --tag dev<br/>(for rc)"]
    end
    
    SetupNode --> NpmToken
    NpmToken --> LatestTag
    NpmToken --> DevTag
```

The `registry-url` configuration in the Node.js setup step ensures that the `NODE_AUTH_TOKEN` environment variable is properly recognized during the `pnpm publish` command.

**Sources:** [.github/workflows/publish.yml:32-36](), [.github/workflows/publish.yml:66-75]()

## Release Automation

The publishing workflow creates comprehensive release artifacts:

### Release Artifact Generation

| Artifact Type | Creation Method | Line Reference |
|---------------|-----------------|----------------|
| Git Tag | `npm version` command | [.github/workflows/publish.yml:44-48]() |
| NPM Package | `npm publish` command | [.github/workflows/publish.yml:58-63]() |
| GitHub Release | `actions/create-release@v1` | [.github/workflows/publish.yml:72-80]() |
| Version Metadata | `martinbeentjes/npm-get-version-action` | [.github/workflows/publish.yml:51-52]() |

The workflow ensures that Git tags are pushed back to the repository and creates corresponding GitHub releases with appropriate prerelease flags for release candidates.

**Sources:** [.github/workflows/publish.yml:67-80]()

---

# Page: Publishing Process

# Publishing Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.github/workflows/publish.yml](.github/workflows/publish.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [package/package.json](package/package.json)

</details>



This document describes the versioning strategy and publication workflow for the `@pipecat-ai/voice-ui-kit` package. It covers NPM release mechanics, GitHub Actions automation, and the distinction between stable releases and release candidates.

For information about the build configuration and output formats, see [Build Configuration](#8.1). For CI/CD pipeline details beyond publishing, see [CI/CD Pipeline](#8.2).

---

## Overview

The voice-ui-kit uses a manual publication workflow that combines version bumping, package building, NPM publishing, and GitHub release creation into a single automated process. The workflow is triggered via GitHub Actions and supports both stable releases and release candidates.

The package follows semantic versioning (semver) and publishes to two NPM distribution tags:
- `latest` - stable releases available by default via `npm install`
- `dev` - release candidate versions for testing and early adoption

**Sources**: [.github/workflows/publish.yml:1-90](), [package/package.json:1-143]()

---

## Versioning Strategy

### Semantic Versioning

The package adheres to [Semantic Versioning 2.0.0](https://semver.org/spec/v2.0.0.html) as documented in [CHANGELOG.md:6](). Version numbers follow the `MAJOR.MINOR.PATCH` format:

| Version Component | Increment When | Example |
|-------------------|---------------|---------|
| **MAJOR** | Breaking changes introduced | `0.6.0` → `1.0.0` |
| **MINOR** | New features added (backward-compatible) | `0.5.0` → `0.6.0` |
| **PATCH** | Bug fixes (backward-compatible) | `0.6.0` → `0.6.1` |
| **RC (prerelease)** | Release candidate for testing | `0.6.0` → `0.6.1-rc.0` |

The current version is stored in [package/package.json:3]() and automatically updated during the publishing workflow.

```mermaid
graph TB
    Current["Current Version<br/>(e.g., 0.6.0)"]
    
    Patch["patch<br/>0.6.0 → 0.6.1"]
    Minor["minor<br/>0.6.0 → 0.7.0"]
    Major["major<br/>0.6.0 → 1.0.0"]
    RC["rc<br/>0.6.0 → 0.6.1-rc.0"]
    
    Current --> Patch
    Current --> Minor
    Current --> Major
    Current --> RC
    
    Patch --> Latest["NPM: latest tag"]
    Minor --> Latest
    Major --> Latest
    RC --> Dev["NPM: dev tag"]
    
    Latest --> Release["GitHub Release<br/>(stable)"]
    Dev --> PreRelease["GitHub Pre-Release"]
```

**Sources**: [CHANGELOG.md:6](), [.github/workflows/publish.yml:6-15]()

---

## NPM Distribution Tags

### Tag Strategy

The package uses NPM distribution tags to separate stable and pre-release versions:

| Tag | Purpose | Installation Command | When Published |
|-----|---------|---------------------|----------------|
| `latest` | Stable releases | `npm install @pipecat-ai/voice-ui-kit` | patch, minor, major |
| `dev` | Release candidates | `npm install @pipecat-ai/voice-ui-kit@dev` | rc (prerelease) |

The tag assignment is determined in the publish workflow at [.github/workflows/publish.yml:66-75]():

```yaml
- name: Publish to NPM
  run: |
    if [ "${{ github.event.inputs.version_type }}" = "rc" ]; then
      pnpm publish --tag dev
    else
      pnpm publish --tag latest
    fi
```

### Version Tag Format

Release candidates use the prerelease identifier `rc`. When the `rc` version type is selected, the workflow executes:

```bash
pnpm version prerelease --preid=rc
```

This generates versions like `0.6.1-rc.0`, `0.6.1-rc.1`, etc. Subsequent RC bumps increment the numeric suffix.

**Sources**: [.github/workflows/publish.yml:46-54](), [.github/workflows/publish.yml:66-75]()

---

## Publishing Workflow

### Workflow Trigger

The publishing process is initiated manually via the GitHub Actions interface. The workflow is defined in [.github/workflows/publish.yml]() with the following configuration:

```yaml
on:
  workflow_dispatch:
    inputs:
      version_type:
        description: 'Version type to bump'
        required: true
        default: 'patch'
        type: choice
        options:
          - patch
          - minor
          - major
          - rc
```

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant GH as "GitHub Actions UI"
    participant Workflow as "publish.yml"
    participant Git as "Git Repository"
    participant Build as "Build Process"
    participant NPM as "NPM Registry"
    participant Release as "GitHub Releases"
    
    Dev->>GH: "Trigger workflow_dispatch<br/>(select version type)"
    GH->>Workflow: "Start bump-and-publish job"
    
    Workflow->>Git: "Checkout code<br/>(fetch-depth: 0)"
    Workflow->>Workflow: "Install pnpm 10.14.0"
    Workflow->>Workflow: "Setup Node.js 20"
    Workflow->>Workflow: "pnpm install --frozen-lockfile"
    
    Workflow->>Git: "Configure git user<br/>(GitHub Actions)"
    Workflow->>Workflow: "pnpm version [type]<br/>(update package.json)"
    Workflow->>Workflow: "Extract version number"
    
    Workflow->>Build: "pnpm build<br/>(in package/)"
    Build-->>Workflow: "dist/ output"
    
    alt version_type == 'rc'
        Workflow->>NPM: "pnpm publish --tag dev"
    else version_type != 'rc'
        Workflow->>NPM: "pnpm publish --tag latest"
    end
    
    Workflow->>Git: "git push<br/>git push --tags"
    
    alt version_type == 'rc'
        Workflow->>Release: "Create pre-release<br/>(prerelease: true)"
    else version_type != 'rc'
        Workflow->>Release: "Create release<br/>(prerelease: false)"
    end
    
    Release-->>Dev: "Release published"
```

**Sources**: [.github/workflows/publish.yml:3-16]()

### Workflow Steps

The `bump-and-publish` job executes the following steps in sequence:

#### 1. Environment Setup

[.github/workflows/publish.yml:21-39]()

- Checkout repository with full git history (`fetch-depth: 0`)
- Install pnpm version `10.14.0`
- Setup Node.js version `20` with NPM registry configuration
- Install dependencies with `pnpm install --frozen-lockfile`

#### 2. Version Bumping

[.github/workflows/publish.yml:41-60]()

- Configure git identity for automated commits
- Execute version bump in `package/` directory:
  - For `rc`: `pnpm version prerelease --preid=rc`
  - For other types: `pnpm version [patch|minor|major]`
- Extract new version number using `martinbeentjes/npm-get-version-action`

The version bump modifies [package/package.json:3]() and creates a git commit and tag.

#### 3. Package Build

[.github/workflows/publish.yml:62-64]()

```yaml
- name: Build package
  run: pnpm build
  working-directory: package
```

This invokes the build script defined in [package/package.json:83](), which executes `tsup` to generate:
- ESM module: `dist/index.js`
- CommonJS module: `dist/index.cjs`
- WebGL module: `dist/webgl.js`, `dist/webgl.cjs`
- TypeScript declarations: `dist/*.d.ts`
- CSS files: `dist/voice-ui-kit.css`, `dist/voice-ui-kit-scoped.css`, `dist/themes/*.css`

For details on build outputs, see [Build Configuration](#8.1).

#### 4. NPM Publication

[.github/workflows/publish.yml:66-75]()

The workflow publishes to NPM with authentication via `NODE_AUTH_TOKEN` secret:

```yaml
- name: Publish to NPM
  run: |
    if [ "${{ github.event.inputs.version_type }}" = "rc" ]; then
      pnpm publish --tag dev
    else
      pnpm publish --tag latest
    fi
  env:
    NODE_AUTH_TOKEN: ${{ secrets.NPM_TOKEN }}
```

The published files are defined in [package/package.json:41-46]():

```json
"files": [
  "dist",
  "README.md",
  "CHANGELOG.md",
  "LICENSE"
]
```

#### 5. Git Synchronization

[.github/workflows/publish.yml:77-80]()

```yaml
- name: Push changes
  run: |
    git push
    git push --tags
```

This pushes:
- The version bump commit created by `pnpm version`
- The git tag (e.g., `v0.6.0`, `v0.6.1-rc.0`)

#### 6. GitHub Release Creation

[.github/workflows/publish.yml:82-90]()

```yaml
- name: Create GitHub Release
  uses: actions/create-release@v1
  with:
    tag_name: v${{ steps.package_version.outputs.current-version }}
    release_name: Release v${{ steps.package_version.outputs.current-version }}
    draft: false
    prerelease: ${{ github.event.inputs.version_type == 'rc' }}
```

Release candidates are marked with `prerelease: true`, which displays them as "Pre-release" on GitHub.

**Sources**: [.github/workflows/publish.yml:17-90]()

---

## Release Types and Usage

### When to Use Each Version Type

```mermaid
graph TD
    Start["Determine Change Type"]
    
    Breaking["Breaking changes?<br/>(API changes, removals)"]
    NewFeature["New features?<br/>(backward-compatible)"]
    BugFix["Bug fixes only?"]
    Testing["Need testing first?"]
    
    Major["Select: major<br/>(e.g., 0.6.0 → 1.0.0)"]
    Minor["Select: minor<br/>(e.g., 0.6.0 → 0.7.0)"]
    Patch["Select: patch<br/>(e.g., 0.6.0 → 0.6.1)"]
    RC["Select: rc<br/>(e.g., 0.6.0 → 0.6.1-rc.0)"]
    
    Start --> Breaking
    Breaking -->|Yes| Major
    Breaking -->|No| NewFeature
    
    NewFeature -->|Yes| Testing
    NewFeature -->|No| BugFix
    
    Testing -->|Yes| RC
    Testing -->|No| Minor
    
    BugFix -->|Yes| Patch
```

| Scenario | Version Type | Example | Impact |
|----------|-------------|---------|--------|
| Breaking API changes (e.g., removing components) | `major` | `0.6.0` → `1.0.0` | Requires migration guide |
| New components or features | `minor` | `0.6.0` → `0.7.0` | Backward-compatible |
| Bug fixes, performance improvements | `patch` | `0.6.0` → `0.6.1` | Safe to upgrade |
| Testing new features before stable release | `rc` | `0.6.0` → `0.6.1-rc.0` | Early adopter access |

### Release Candidate Workflow

Release candidates allow testing new features before committing to a stable release:

1. **Create RC**: Select `rc` version type → publishes to `dev` tag
2. **Test**: Users install with `npm install @pipecat-ai/voice-ui-kit@dev`
3. **Iterate**: Fix issues and create additional RCs (`0.6.1-rc.1`, `0.6.1-rc.2`, etc.)
4. **Stabilize**: When ready, select `patch`/`minor`/`major` to publish stable version

Example from [CHANGELOG.md:8]():
> **IMPORTANT:** This is the last release before `1.0.0`, which will introduce breaking changes. The upcoming major version will add a component registry (via ShadCN) and significantly change the library developer experience.

This indicates a major version release would be appropriate for `1.0.0`.

**Sources**: [.github/workflows/publish.yml:6-15](), [CHANGELOG.md:6-8]()

---

## Build Validation

Before publishing, the package is validated by the Build Check workflow ([.github/workflows/build.yml]()), which runs automatically on:
- Pushes to `main` branch
- All pull requests

This workflow executes the same build process as the publish workflow but does not publish to NPM. It ensures:
- TypeScript compilation succeeds
- Vite bundling completes without errors
- All dependencies resolve correctly

```mermaid
graph LR
    subgraph "Continuous Validation"
        PR["Pull Request"] --> BuildCheck["build.yml"]
        Push["Push to main"] --> BuildCheck
        BuildCheck --> TSC["TypeScript Check"]
        BuildCheck --> ViteBuild["Vite Build"]
    end
    
    subgraph "Manual Publishing"
        Trigger["workflow_dispatch"] --> Publish["publish.yml"]
        Publish --> BuildPkg["Build Package"]
        Publish --> NPMPub["NPM Publish"]
        Publish --> GitTag["Git Tag & Push"]
        Publish --> GHRelease["GitHub Release"]
    end
    
    BuildCheck -.->|"validates same process"| BuildPkg
```

**Sources**: [.github/workflows/build.yml:1-34](), [.github/workflows/publish.yml:62-64]()

---

## Package Distribution Metadata

### Package Configuration

The package metadata in [package/package.json]() configures how NPM distributes the package:

| Field | Value | Purpose |
|-------|-------|---------|
| `name` | `@pipecat-ai/voice-ui-kit` | NPM package identifier |
| `version` | `0.6.0` (auto-updated) | Current semver version |
| `type` | `module` | ESM package |
| `license` | `BSD-2-Clause` | Open source license |
| `repository.url` | `github:pipecat-ai/voice-ui-kit` | Source code location |

### Exported Modules

The `exports` field defines package entry points for different import scenarios:

```json
"exports": {
  ".": {
    "types": "./dist/index.d.ts",
    "import": "./dist/index.js",
    "require": "./dist/index.cjs"
  },
  "./webgl": {
    "types": "./dist/webgl.d.ts",
    "import": "./dist/webgl.js",
    "require": "./dist/webgl.cjs"
  },
  "./styles": "./dist/voice-ui-kit.css",
  "./styles.scoped": "./dist/voice-ui-kit-scoped.css",
  "./themes/*": "./dist/themes/*.css",
  "./utilities": "./dist/utilities.css"
}
```

These paths are referenced by consumers as:
- `import { ConsoleTemplate } from '@pipecat-ai/voice-ui-kit'`
- `import { PlasmaVisualizer } from '@pipecat-ai/voice-ui-kit/webgl'`
- `import '@pipecat-ai/voice-ui-kit/styles'`

### Peer Dependencies

Peer dependencies are not bundled and must be installed by the consuming application. They are validated during the build but not included in the published package:

[package/package.json:47-56]()

```json
"peerDependencies": {
  "@pipecat-ai/client-js": ">=1.4.0",
  "@pipecat-ai/client-react": ">=1.1.0",
  "@pipecat-ai/daily-transport": ">=1.2.1",
  "@pipecat-ai/small-webrtc-transport": ">=1.3.0",
  "react": ">=16.8.0 || >=17.0.0 || >=18.0.0",
  "react-dom": ">=16.8.0 || >=17.0.0 || >=18.0.0"
}
```

Transport packages are marked as optional in [package/package.json:70-77](), allowing users to install only the transport they need.

**Sources**: [package/package.json:1-143]()

---

## Changelog Management

The [CHANGELOG.md]() file documents all notable changes following the [Keep a Changelog](https://keepachangelog.com/en/1.0.0/) format. It is manually updated before publishing and included in the NPM package ([package/package.json:44]()).

### Changelog Structure

```markdown
# Changelog

[Unreleased]

[0.6.0]
- Added: Feature descriptions
- Changed: Modifications
- Fixed: Bug fixes

[0.5.0]
...
```

Each release section includes:
- Version number matching the package version
- Categorized changes: `Added`, `Changed`, `Fixed`, `Removed`, `Deprecated`
- User-facing descriptions of changes

**Important notices** are highlighted at the top, such as the note about `1.0.0` breaking changes in [CHANGELOG.md:8]().

**Sources**: [CHANGELOG.md:1-112](), [package/package.json:44]()

---

## Summary

The publishing process for `@pipecat-ai/voice-ui-kit` follows a structured workflow:

1. **Manual Trigger**: Developer initiates workflow via GitHub Actions UI, selecting version type
2. **Version Bump**: Automated semver increment via `pnpm version`
3. **Build**: Package compiled with TypeScript and Vite
4. **Publish**: Released to NPM with appropriate tag (`latest` or `dev`)
5. **Git Sync**: Version commit and tag pushed to repository
6. **Release**: GitHub release created with appropriate prerelease flag

This process ensures consistent, traceable releases with proper versioning and distribution channel separation.

**Sources**: [.github/workflows/publish.yml:1-90](), [package/package.json:1-143](), [CHANGELOG.md:1-112]()

---

# Page: Dependencies & Package Management

# Dependencies & Package Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/package.json](docs/package.json)
- [examples/01-console/package.json](examples/01-console/package.json)
- [examples/02-components/package.json](examples/02-components/package.json)
- [examples/03-tailwind/package.json](examples/03-tailwind/package.json)
- [examples/04-vite/package.json](examples/04-vite/package.json)
- [examples/05-themes/package.json](examples/05-themes/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document covers the dependency management strategy, pnpm workspace configuration, and external library integration for the voice-ui-kit monorepo. It explains how dependencies are organized across workspaces, how the workspace protocol enables local development, and how to manage dependency updates.

For build system configuration details, see [Build Configuration](8.1). For CI/CD pipeline information, see [CI/CD Pipeline](8.2). For publishing details, see [Publishing Process](8.3).

## Monorepo Workspace Configuration

The voice-ui-kit uses pnpm workspaces to manage multiple packages within a single repository. This enables efficient dependency sharing and local development without requiring package publishing.

### Workspace Structure

Title: **Workspace Organization and Dependencies**

```mermaid
graph TB
    subgraph "Root Workspace"
        RootPkg["package.json<br/>voice-ui-kit-monorepo"]
        PnpmLock["pnpm-lock.yaml"]
        PnpmWorkspace["pnpm-workspace.yaml"]
    end
    
    subgraph "Core Package Workspace"
        CorePkg["package/package.json<br/>@pipecat-ai/voice-ui-kit"]
    end
    
    subgraph "Documentation Workspace"
        DocsPkg["docs/package.json<br/>@pipecat-ai/voice-ui-kit-docs"]
    end
    
    subgraph "Example Workspaces"
        Ex01["examples/01-console/package.json"]
        Ex02["examples/02-components/package.json"]
        Ex03["examples/03-tailwind/package.json"]
        Ex04["examples/04-vite/package.json"]
        Ex05["examples/05-themes/package.json"]
    end
    
    RootPkg -->|"workspaces: ['package', 'docs', 'examples/*']"| CorePkg
    RootPkg --> DocsPkg
    RootPkg --> Ex01
    RootPkg --> Ex02
    RootPkg --> Ex03
    RootPkg --> Ex04
    RootPkg --> Ex05
    
    DocsPkg -.->|"workspace:*"| CorePkg
    Ex01 -.->|"workspace:*"| CorePkg
    Ex02 -.->|"workspace:*"| CorePkg
    Ex03 -.->|"workspace:*"| CorePkg
    Ex04 -.->|"workspace:*"| CorePkg
    Ex05 -.->|"workspace:*"| CorePkg
    
    PnpmLock -->|"locks all versions"| RootPkg
```

**Sources:** [package.json:6-10](), [pnpm-lock.yaml:1-5]()

### Workspace Protocol

The monorepo uses the `workspace:*` protocol to reference local packages. This ensures that workspaces always use the local version of dependencies during development:

| Workspace | Dependency Declaration | Resolved Location |
|-----------|----------------------|-------------------|
| `docs/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |
| `examples/01-console/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |
| `examples/02-components/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |
| `examples/03-tailwind/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |
| `examples/04-vite/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |
| `examples/05-themes/` | `"@pipecat-ai/voice-ui-kit": "workspace:*"` | Links to `package/` |

**Sources:** [docs/package.json:14](), [examples/01-console/package.json:12](), [examples/02-components/package.json:12](), [examples/03-tailwind/package.json:12](), [examples/04-vite/package.json:15](), [examples/05-themes/package.json:14]()

### Root Workspace Dependencies

The root workspace declares shared dependencies that are hoisted and available to all child workspaces:

Title: **Root Workspace Dependency Categories**

```mermaid
graph TB
    subgraph "Root Dependencies"
        RootDeps["package.json dependencies"]
        PipecatClient["@pipecat-ai/client-js: ^1.4.0"]
        PipecatReact["@pipecat-ai/client-react: ^1.1.0"]
        DailyJS["@daily-co/daily-js: ^0.84.0"]
        React["react: ^19.2.1"]
        ReactDOM["react-dom: ^19.2.1"]
        Tailwind["tailwindcss: ^4.1.13"]
    end
    
    subgraph "Root DevDependencies"
        RootDevDeps["package.json devDependencies"]
        TailwindPostCSS["@tailwindcss/postcss: ^4.1.13"]
        PostCSS["postcss: ^8.5.6"]
        PostCSSPrefix["postcss-prefix-selector: ^2.1.1"]
        PostCSSWrap["postcss-prefixwrap: ^1.57.0"]
        TypeScript["typescript: ^5.9.3"]
    end
    
    RootDeps --> Hoisted["Hoisted to node_modules/"]
    RootDevDeps --> Hoisted
    
    Hoisted --> AllWorkspaces["Available to All Workspaces"]
```

**Sources:** [package.json:11-25]()

## Core Package Dependencies

The `@pipecat-ai/voice-ui-kit` package in the `package/` workspace contains the library's runtime and development dependencies.

### Dependency Categories

Title: **Core Package Dependency Architecture**

```mermaid
graph TB
    subgraph "Runtime Dependencies (package/package.json)"
        RadixUI["@radix-ui/react-*<br/>UI Primitives"]
        Charts["chart.js: ^4.5.0<br/>react-chartjs-2: ^5.3.0"]
        Utils["clsx: ^2.1.1<br/>class-variance-authority: ^0.7.1<br/>tailwind-merge: ^3.3.1<br/>fast-deep-equal: ^3.1.3"]
        Icons["lucide-react: ^0.511.0"]
        Panels["react-resizable-panels: ^3.0.6"]
        StateManagement["zustand: ^5.0.8"]
    end
    
    subgraph "Peer Dependencies"
        React["react: ^19.2.1"]
        ReactDOM["react-dom: ^19.2.1"]
    end
    
    subgraph "Dev Dependencies (package/package.json)"
        PipecatSDK["@pipecat-ai/client-js: ^1.4.0<br/>@pipecat-ai/client-react: ^1.1.0"]
        Transports["@pipecat-ai/daily-transport: ^1.4.0<br/>@pipecat-ai/small-webrtc-transport: ^1.5.0"]
        Build["vite: ^7.1.7<br/>typescript: ~5.8.3<br/>@vitejs/plugin-react: ^4.7.0<br/>tsup: ^8.5.0"]
        Styling["@tailwindcss/vite: ^4.1.13<br/>tw-animate-css: ^1.4.0"]
        Quality["eslint: ^9.36.0<br/>prettier: ^3.6.2<br/>typescript-eslint: ^8.45.0"]
        Optional["@daily-co/daily-js: ^0.80.0<br/>three: ^0.160.1"]
    end
    
    RadixUI --> CorePackage["@pipecat-ai/voice-ui-kit"]
    Charts --> CorePackage
    Utils --> CorePackage
    Icons --> CorePackage
    Panels --> CorePackage
    StateManagement --> CorePackage
    
    React -.->|"peer"| CorePackage
    ReactDOM -.->|"peer"| CorePackage
    
    PipecatSDK -->|"dev"| CorePackage
    Transports -->|"dev"| CorePackage
    Build -->|"dev"| CorePackage
    Styling -->|"dev"| CorePackage
    Quality -->|"dev"| CorePackage
    Optional -->|"optional dev"| CorePackage
```

**Sources:** [pnpm-lock.yaml:356-492]()

## Peer Dependencies

The core package uses peer dependencies to avoid version conflicts with consuming applications. Peer dependencies must be installed by the application using the library.

### Peer Dependency Strategy

Title: **Peer Dependency Resolution Pattern**

```mermaid
graph TB
    subgraph "Application"
        AppReact["react: 19.x"]
        AppReactDOM["react-dom: 19.x"]
    end
    
    subgraph "Voice UI Kit (package/)"
        PeerReact["peerDependencies:<br/>react ^19.2.1"]
        PeerReactDOM["peerDependencies:<br/>react-dom ^19.2.1"]
    end
    
    subgraph "Internal Components"
        Components["UI Components"]
        Hooks["React Hooks"]
        Contexts["Context Providers"]
    end
    
    AppReact -->|"satisfies"| PeerReact
    AppReactDOM -->|"satisfies"| PeerReactDOM
    
    PeerReact --> Components
    PeerReact --> Hooks
    PeerReact --> Contexts
    
    PeerReactDOM --> Components
```

The peer dependencies ensure that only one copy of React exists in the application's dependency tree, preventing the "multiple copies of React" error.

**Sources:** [pnpm-lock.yaml:469-474]()

### Required vs Optional Peer Dependencies

| Dependency | Version Range | Required | Purpose |
|------------|---------------|----------|---------|
| `react` | ^19.2.1 | Yes | React framework for components |
| `react-dom` | ^19.2.1 | Yes | React DOM rendering |

The library is compatible with React 16.8.0+ (hooks support), though the package.json specifies React 19 for optimal compatibility.

**Sources:** [pnpm-lock.yaml:469-474]()

## Optional Dependencies

Some dependencies are only needed for specific features and are marked as optional or included only in devDependencies.

### Pipecat SDK Dependencies

The Pipecat client SDK packages are included as devDependencies rather than regular dependencies. This is because they are peer dependencies of consuming applications:

| Package | Version | Location | Purpose |
|---------|---------|----------|---------|
| `@pipecat-ai/client-js` | ^1.4.0 | devDependencies | Core Pipecat SDK |
| `@pipecat-ai/client-react` | ^1.1.0 | devDependencies | React hooks for Pipecat |
| `@pipecat-ai/daily-transport` | ^1.4.0 | devDependencies | Daily.co transport |
| `@pipecat-ai/small-webrtc-transport` | ^1.5.0 | devDependencies | WebRTC transport |
| `@daily-co/daily-js` | ^0.80.0 | devDependencies | Daily.co SDK |

These packages are in devDependencies because:
1. They are used for development, testing, and Ladle stories
2. Applications must install them separately based on their needs
3. This prevents version conflicts with application dependencies

**Sources:** [pnpm-lock.yaml:418-429]()

### WebGL Dependencies

WebGL visualizers require Three.js, which is an optional dependency:

| Package | Version | Location | Purpose |
|---------|---------|----------|---------|
| `three` | ^0.160.1 | devDependencies | 3D graphics library |
| `@types/three` | ^0.177.0 | devDependencies | TypeScript types |

Applications only need to install Three.js if they use the `PlasmaVisualizer` or other WebGL components.

**Sources:** [pnpm-lock.yaml:475-477,442-444]()

## Development Dependencies

The core package includes extensive development dependencies for building, testing, and documenting the library.

### Build and Bundling Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `vite` | ^7.1.7 | Build tool and dev server |
| `typescript` | ~5.8.3 | TypeScript compiler |
| `@vitejs/plugin-react` | ^4.7.0 | React plugin for Vite |
| `tsup` | ^8.5.0 | TypeScript bundler |

**Sources:** [pnpm-lock.yaml:490-492,478-480,445-447]()

### Styling and CSS Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `@tailwindcss/vite` | ^4.1.13 | Tailwind CSS v4 Vite plugin |
| `tw-animate-css` | ^1.4.0 | Tailwind animation utilities |

**Sources:** [pnpm-lock.yaml:430-432,481-483]()

### Code Quality Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `eslint` | ^9.36.0 | JavaScript/TypeScript linter |
| `prettier` | ^3.6.2 | Code formatter |
| `eslint-config-prettier` | ^10.1.8 | ESLint/Prettier integration |
| `eslint-plugin-prettier` | ^5.5.4 | Prettier as ESLint rule |
| `typescript-eslint` | ^8.45.0 | TypeScript ESLint plugin |
| `eslint-plugin-react-hooks` | ^5.2.0 | React Hooks linting |
| `eslint-plugin-react-refresh` | ^0.4.22 | React Fast Refresh linting |

**Sources:** [pnpm-lock.yaml:448-462,487-489]()

### Documentation and Testing Tools

| Tool | Version | Purpose |
|------|---------|---------|
| `@ladle/react` | ^5.0.3 | Component documentation and stories |
| `@types/node` | ^22.18.8 | Node.js type definitions |
| `@types/react` | ^19.1.16 | React type definitions |
| `@types/react-dom` | ^19.1.9 | React DOM type definitions |

**Sources:** [pnpm-lock.yaml:415-417,433-441]()

## pnpm Lock File Management

The monorepo uses `pnpm-lock.yaml` instead of `package-lock.json` or `yarn.lock` for dependency resolution and locking.

### Lock File Structure

Title: **pnpm Lock File Organization**

```mermaid
graph TB
    LockFile["pnpm-lock.yaml"]
    
    subgraph "Lock File Metadata"
        Version["lockfileVersion: '9.0'"]
        Settings["settings:<br/>autoInstallPeers: true<br/>excludeLinksFromLockfile: false"]
    end
    
    subgraph "Importers (Workspaces)"
        RootImporter[".: Root workspace"]
        DocsImporter["docs: Documentation"]
        Ex01Importer["examples/01-console"]
        Ex02Importer["examples/02-components"]
        Ex03Importer["examples/03-tailwind"]
        Ex04Importer["examples/04-vite"]
        Ex05Importer["examples/05-themes"]
        PackageImporter["package: Core package"]
    end
    
    subgraph "Packages Registry"
        PackagesSection["packages:<br/>All resolved package versions<br/>with integrity hashes"]
    end
    
    LockFile --> Version
    LockFile --> Settings
    LockFile --> RootImporter
    LockFile --> DocsImporter
    LockFile --> Ex01Importer
    LockFile --> Ex02Importer
    LockFile --> Ex03Importer
    LockFile --> Ex04Importer
    LockFile --> Ex05Importer
    LockFile --> PackageImporter
    LockFile --> PackagesSection
```

**Sources:** [pnpm-lock.yaml:1-6]()

### Lock File Features

The pnpm lock file provides several advantages over npm or yarn:

| Feature | Description |
|---------|-------------|
| `lockfileVersion: '9.0'` | Uses latest pnpm lock format |
| `autoInstallPeers: true` | Automatically installs peer dependencies |
| `excludeLinksFromLockfile: false` | Includes workspace links in lock |
| Importer sections | Separate dependency trees per workspace |
| Content-addressable storage | Efficient disk space usage via hard links |

**Sources:** [pnpm-lock.yaml:1-5]()

### Workspace Link Resolution

Each workspace importer section shows how dependencies are resolved:

```yaml
# Example from pnpm-lock.yaml
docs:
  dependencies:
    '@pipecat-ai/voice-ui-kit':
      specifier: workspace:*
      version: link:../package
```

The `link:../package` notation indicates a symbolic link to the local workspace package, enabling hot-reloading during development.

**Sources:** [pnpm-lock.yaml:46-56]()

## Dependency Update Process

Maintaining up-to-date dependencies is important for security, performance, and compatibility. The monorepo uses pnpm for dependency management.

### Checking for Updates

To check for outdated dependencies across all workspaces:

```bash
# Check all workspaces
pnpm outdated -r

# Check specific workspace
pnpm --filter @pipecat-ai/voice-ui-kit outdated
```

### Updating Dependencies

Title: **Dependency Update Workflow**

```mermaid
graph TB
    CheckOutdated["pnpm outdated -r"]
    
    subgraph "Update Strategies"
        Minor["Update minor/patch<br/>pnpm update"]
        Major["Update major<br/>pnpm update --latest"]
        Selective["Update specific package<br/>pnpm update [pkg] --filter [workspace]"]
    end
    
    subgraph "Verification Steps"
        Install["pnpm install"]
        Build["pnpm run build"]
        Lint["pnpm run lint"]
        Examples["Test example apps"]
    end
    
    subgraph "Update Lock File"
        CommitLock["git add pnpm-lock.yaml"]
        CommitPackages["git add package.json files"]
    end
    
    CheckOutdated --> Minor
    CheckOutdated --> Major
    CheckOutdated --> Selective
    
    Minor --> Install
    Major --> Install
    Selective --> Install
    
    Install --> Build
    Build --> Lint
    Lint --> Examples
    
    Examples --> CommitLock
    Examples --> CommitPackages
```

### Update Commands

| Command | Purpose | Scope |
|---------|---------|-------|
| `pnpm update` | Update within semver range | All workspaces |
| `pnpm update --latest` | Update to latest versions | All workspaces |
| `pnpm update [package]` | Update specific package | All workspaces |
| `pnpm update --filter [workspace]` | Update in specific workspace | Single workspace |
| `pnpm update -r` | Update recursively | All workspaces |

### Critical Dependency Updates

When updating critical dependencies, follow this process:

1. **Update Pipecat SDK packages together**:
   ```bash
   pnpm update @pipecat-ai/client-js @pipecat-ai/client-react -r --latest
   ```

2. **Update transport packages**:
   ```bash
   pnpm update @pipecat-ai/daily-transport @pipecat-ai/small-webrtc-transport -r --latest
   ```

3. **Update React and related packages**:
   ```bash
   pnpm update react react-dom @types/react @types/react-dom -r
   ```

4. **Update Tailwind CSS**:
   ```bash
   pnpm update tailwindcss @tailwindcss/postcss @tailwindcss/vite -r
   ```

5. **Verify builds across all workspaces**:
   ```bash
   pnpm -r build
   ```

**Sources:** Based on standard pnpm monorepo practices

## Installation Patterns

### Consumer Installation

Applications consuming the voice UI kit should install it alongside required peer dependencies:

```bash
npm install @pipecat-ai/voice-ui-kit react react-dom
# Optional: for WebGL visualizers
npm install three
```

### Development Installation

For contributing to the library:

```bash
npm install  # Installs all dependencies and dev dependencies
npm run build  # Builds the library
npm run lint  # Runs code quality checks
```

**Sources:** [package.json:37-40]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/01-console/README.md](examples/01-console/README.md)
- [examples/02-components/README.md](examples/02-components/README.md)
- [examples/03-tailwind/README.md](examples/03-tailwind/README.md)
- [examples/04-vite/README.md](examples/04-vite/README.md)
- [examples/05-themes/README.md](examples/05-themes/README.md)
- [package.json](package.json)

</details>



This guide provides instructions for setting up a development environment, contributing to the voice-ui-kit codebase, and understanding the development workflow. It covers monorepo setup, workspace management, build processes, and code organization conventions.

For information about the monorepo structure and how packages are organized, see [Monorepo Structure](#1.1). For deployment and publishing processes, see [Build & Deploy](#8).

---

## Development Environment Setup

### Prerequisites

The voice-ui-kit requires the following tools:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 18.0+ | JavaScript runtime |
| pnpm | 8.0+ | Package manager |
| Git | 2.0+ | Version control |

### Initial Installation

Clone the repository and install all workspace dependencies:

```bash
git clone https://github.com/pipecat-ai/voice-ui-kit.git
cd voice-ui-kit
pnpm install
```

The `pnpm install` command installs dependencies for all workspaces defined in [package.json:6-10](). The monorepo includes:
- Core library (`package/`)
- Documentation site (`docs/`)
- Example applications (`examples/*`)

After installation, build the core library before running examples or documentation:

```bash
pnpm build
```

This executes the build script defined in [package.json:27](), which runs the Vite build process for `@pipecat-ai/voice-ui-kit`.

**Sources**: [package.json:1-31](), [README.md:46-51]()

---

## Monorepo Workspace Structure

The repository uses pnpm workspaces for managing multiple packages. Understanding the workspace structure is essential for development.

### Workspace Architecture

```mermaid
graph TB
    Root["Root Workspace<br/>package.json"]
    
    subgraph "Core Package"
        CorePkg["package/<br/>@pipecat-ai/voice-ui-kit"]
        CoreSrc["package/src/<br/>Source Code"]
        CoreDist["package/dist/<br/>Build Output"]
    end
    
    subgraph "Documentation"
        DocsPkg["docs/<br/>@pipecat-ai/voice-ui-kit-docs"]
        DocsPages["docs/app/<br/>Next.js Pages"]
    end
    
    subgraph "Example Applications"
        Ex01["examples/01-console/<br/>ConsoleTemplate"]
        Ex02["examples/02-components/<br/>Component Composition"]
        Ex03["examples/03-tailwind/<br/>Tailwind Styling"]
        Ex04["examples/04-vite/<br/>Vite Integration"]
        Ex05["examples/05-themes/<br/>Custom Themes"]
    end
    
    Root -->|"workspace:*"| CorePkg
    Root -->|"workspace:*"| DocsPkg
    Root -->|"workspace:*"| Ex01
    Root -->|"workspace:*"| Ex02
    Root -->|"workspace:*"| Ex03
    Root -->|"workspace:*"| Ex04
    Root -->|"workspace:*"| Ex05
    
    CorePkg --> CoreSrc
    CorePkg --> CoreDist
    
    Ex01 -.->|imports| CoreDist
    Ex02 -.->|imports| CoreDist
    Ex03 -.->|imports| CoreDist
    Ex04 -.->|imports| CoreDist
    Ex05 -.->|imports| CoreDist
    DocsPkg -.->|imports| CoreDist
```

The workspace configuration in [package.json:6-10]() defines three workspace categories. Each example and the documentation site reference the core package via `workspace:*` dependency protocol, enabling local development without publishing to npm.

**Sources**: [package.json:1-31](), [README.md:1-20]()

---

## Development Workflow

### Running Development Servers

The monorepo provides multiple development entry points:

#### Core Package Development (Storybook)

```bash
pnpm dev
```

This command, defined in [package.json:28](), starts the Storybook development server for the core package. Storybook provides an isolated environment for developing and testing individual components.

#### Documentation Site

```bash
pnpm dev:docs
```

Runs the Next.js documentation site defined in [package.json:29](). The documentation site includes live examples and API documentation.

#### Example Applications

Navigate to any example directory and run its development server:

```bash
cd examples/01-console
pnpm dev
```

Each example has its own development script defined in its `package.json`. The examples demonstrate different integration patterns:

| Example | Framework | Purpose | Port |
|---------|-----------|---------|------|
| 01-console | Next.js 15 | ConsoleTemplate usage | 3000 |
| 02-components | Next.js 15 | Component composition | 3000 |
| 03-tailwind | Next.js 15 | Tailwind customization | 3000 |
| 04-vite | Vite 7 | Vite integration | 5173 |
| 05-themes | Vite 7 | Custom theming | 5173 |

**Sources**: [package.json:26-30](), [examples/01-console/README.md:14-31](), [examples/04-vite/README.md:14-29]()

### Building the Core Package

Before running examples or documentation, build the core package:

```bash
pnpm build
```

This compiles TypeScript, bundles JavaScript modules, and processes CSS. The build process is documented in detail in [Build Configuration](#8.1).

The build outputs multiple distribution formats:
- ESM modules (`dist/index.js`)
- CommonJS modules (`dist/index.cjs`)
- WebGL modules (`dist/webgl.js`)
- CSS files (`dist/*.css`)
- TypeScript declarations (`dist/*.d.ts`)

**Sources**: [package.json:27](), [README.md:48-51]()

---

## Code Organization

### Directory Structure

The core package follows a consistent directory structure:

```mermaid
graph TB
    Package["package/"]
    Src["src/"]
    Components["src/components/"]
    Hooks["src/hooks/"]
    Stores["src/stores/"]
    Lib["src/lib/"]
    Styles["src/styles/"]
    
    Templates["components/templates/"]
    Elements["components/elements/"]
    UI["components/ui/"]
    Visualizers["components/visualizers/"]
    
    Package --> Src
    Src --> Components
    Src --> Hooks
    Src --> Stores
    Src --> Lib
    Src --> Styles
    
    Components --> Templates
    Components --> Elements
    Components --> UI
    Components --> Visualizers
    
    Templates -.->|"ConsoleTemplate<br/>WidgetTemplate"| TemplateFiles["*.tsx files"]
    Elements -.->|"UserAudioControl<br/>Conversation<br/>TextInput"| ElementFiles["*.tsx files"]
    UI -.->|"Button<br/>Card<br/>Badge"| UIFiles["*.tsx files"]
    Visualizers -.->|"VoiceVisualizer<br/>PlasmaVisualizer"| VisualizerFiles["*.tsx files"]
```

### Component Organization Conventions

Components are organized into four categories:

| Directory | Purpose | Examples |
|-----------|---------|----------|
| `components/templates/` | Complete, pre-configured UIs | `ConsoleTemplate`, `WidgetTemplate` |
| `components/elements/` | Connected UI components | `UserAudioControl`, `Conversation`, `TextInput` |
| `components/ui/` | Primitive UI components | `Button`, `Card`, `Badge`, `Dialog` |
| `components/visualizers/` | Audio visualization components | `VoiceVisualizer`, `PlasmaVisualizer` |

### Component Naming Conventions

The codebase follows these naming patterns:

**Connected Components**: Components that integrate with `PipecatClientProvider` use the base name (e.g., `UserAudioControl`).

**Headless Components**: Framework-agnostic variants that accept state as props append "Component" to the name (e.g., `UserAudioComponent`).

**UI Primitives**: Base UI components use semantic names without prefixes (e.g., `Button`, `Card`).

**Type Exports**: Component props interfaces follow the pattern `[ComponentName]Props` (e.g., `UserAudioControlProps`).

**Sources**: High-level architectural understanding from Diagram 2 and Diagram 4

---

## Working with Workspaces

### Adding Dependencies

#### Root-Level Dependencies

Shared dependencies used across multiple workspaces are installed at the root:

```bash
pnpm add -w <package-name>
```

The `-w` flag installs to the workspace root. Common shared dependencies in [package.json:11-18]() include `react`, `react-dom`, and `tailwindcss`.

#### Workspace-Specific Dependencies

To add a dependency to a specific workspace:

```bash
pnpm add <package-name> --filter @pipecat-ai/voice-ui-kit
```

Or navigate to the workspace directory and install:

```bash
cd package
pnpm add <package-name>
```

#### Cross-Workspace References

Examples and documentation reference the core package using the `workspace:*` protocol. This automatically resolves to the local package during development:

```json
{
  "dependencies": {
    "@pipecat-ai/voice-ui-kit": "workspace:*"
  }
}
```

**Sources**: [package.json:1-31]()

### Workspace Commands

Execute commands for specific workspaces using the `--filter` flag:

```bash
# Build only the core package
pnpm --filter=@pipecat-ai/voice-ui-kit build

# Run dev server for documentation
pnpm --filter=@pipecat-ai/voice-ui-kit-docs dev

# Install dependencies for all workspaces
pnpm install
```

**Sources**: [package.json:27-29]()

---

## Development Best Practices

### Component Development Workflow

When creating a new component:

1. **Create Component File**: Add the component in the appropriate directory (`components/templates/`, `components/elements/`, etc.)

2. **Export from Index**: Add the component export to the package's main index file to make it available to consumers

3. **Create Connected and Headless Variants**: For components that integrate with Pipecat, provide both connected (using hooks) and headless (props-based) variants

4. **Add TypeScript Types**: Export prop types as `[ComponentName]Props` interfaces

5. **Style with Tailwind**: Use Tailwind classes with the `cn()` utility for conditional styling

6. **Test in Storybook**: Run `pnpm dev` to test the component in isolation

7. **Test in Example**: Create or update an example application to demonstrate real-world usage

### CSS and Styling Workflow

The styling system uses Tailwind CSS 4 with CSS variables. When working with styles:

1. **Use CSS Variables**: Define theme-specific values in `src/styles/themes/` using CSS custom properties

2. **Leverage Tailwind Utilities**: Apply Tailwind classes directly in components

3. **Scope Styles When Needed**: For embedded widgets, use scoped CSS variants to avoid conflicts

4. **Test Both Themes**: Verify components work correctly in light and dark themes

For detailed styling architecture, see [CSS Architecture](#6.2) and [Tailwind Integration](#6.3).

**Sources**: High-level architectural understanding from Diagram 2

---

## Testing Strategy

### Manual Testing Approach

The voice-ui-kit currently relies on manual testing through Storybook and example applications. The testing workflow includes:

1. **Component-Level Testing**: Use Storybook to verify component behavior in isolation
2. **Integration Testing**: Run example applications to test component integration
3. **Cross-Browser Testing**: Verify WebRTC functionality across Chrome, Firefox, and Safari
4. **Device Testing**: Test responsive layouts on desktop, tablet, and mobile viewports

### Running Tests

```bash
# Launch Storybook for component testing
pnpm dev

# Run example applications for integration testing
cd examples/01-console
pnpm dev
```

### Example Application Testing Matrix

Each example serves as a test case for different integration patterns:

| Example | Tests | Key Components |
|---------|-------|----------------|
| 01-console | Template integration, Next.js routing | `ConsoleTemplate`, `ThemeProvider` |
| 02-components | Direct client usage, component composition | `PipecatClient`, individual components |
| 03-tailwind | Tailwind customization, styling | Custom CSS, Tailwind utilities |
| 04-vite | Vite build, non-Next.js integration | Vite configuration, ESM imports |
| 05-themes | Custom theming, CSS variables | `ThemeProvider`, custom theme files |

**Sources**: [examples/01-console/README.md:1-44](), [examples/02-components/README.md:1-50](), [examples/03-tailwind/README.md:1-50](), [examples/04-vite/README.md:1-46](), [examples/05-themes/README.md:1-47]()

---

## Build System Integration

### Local Development Build Flow

```mermaid
graph LR
    SourceEdit["Edit Source<br/>src/**/*.tsx"]
    BuildTrigger["Run pnpm build"]
    TypeScriptCompile["TypeScript<br/>Compilation"]
    ViteBuild["Vite Build<br/>Bundle Modules"]
    TailwindProcess["Tailwind CSS<br/>Process Styles"]
    OutputGenerate["Generate dist/"]
    
    ExampleImport["Example Imports<br/>workspace:*"]
    ExampleRun["Run Example<br/>pnpm dev"]
    
    SourceEdit --> BuildTrigger
    BuildTrigger --> TypeScriptCompile
    BuildTrigger --> ViteBuild
    BuildTrigger --> TailwindProcess
    
    TypeScriptCompile --> OutputGenerate
    ViteBuild --> OutputGenerate
    TailwindProcess --> OutputGenerate
    
    OutputGenerate --> ExampleImport
    ExampleImport --> ExampleRun
```

The build system requires rebuilding the core package after source changes before they're reflected in examples:

```bash
# 1. Make changes to package/src/
# 2. Rebuild the package
pnpm build

# 3. Changes are now available to examples
cd examples/01-console
pnpm dev
```

### Watch Mode

For rapid development, use watch mode in the core package:

```bash
cd package
pnpm dev
```

This runs the build in watch mode, automatically rebuilding when source files change.

For detailed build configuration, see [Build Configuration](#8.1).

**Sources**: [package.json:27-28](), [README.md:46-51]()

---

## Contributing Workflow

### Git Workflow

The repository follows a standard Git workflow:

1. **Fork and Clone**: Fork the repository and clone your fork locally
2. **Create Feature Branch**: Create a branch for your changes
3. **Make Changes**: Implement features or fixes in the appropriate workspace
4. **Build and Test**: Run `pnpm build` and test changes in example applications
5. **Commit Changes**: Write clear, descriptive commit messages
6. **Submit Pull Request**: Open a PR against the main branch

### Commit Message Conventions

Follow conventional commit format:

- `feat:` - New features
- `fix:` - Bug fixes
- `docs:` - Documentation changes
- `style:` - Code style changes (formatting, no logic changes)
- `refactor:` - Code refactoring
- `test:` - Adding or updating tests
- `chore:` - Maintenance tasks

### Pull Request Guidelines

Pull requests should:
- Include a clear description of changes
- Reference any related issues
- Update documentation if adding new features
- Test changes in relevant example applications
- Ensure the build passes (`pnpm build`)

**Sources**: Common Git workflow conventions

---

## Troubleshooting Common Issues

### Build Failures

**Issue**: TypeScript compilation errors after updating dependencies

**Solution**: Clear build cache and rebuild:
```bash
rm -rf package/dist
pnpm build
```

### Workspace Link Issues

**Issue**: Examples not finding the core package

**Solution**: Reinstall workspace dependencies:
```bash
pnpm install
pnpm build
```

### Example Application Errors

**Issue**: Example fails to start after package changes

**Solution**: Rebuild the core package:
```bash
pnpm --filter=@pipecat-ai/voice-ui-kit build
cd examples/01-console
pnpm dev
```

### CSS Not Loading

**Issue**: Styles not appearing in examples

**Solution**: Ensure CSS is imported in the application:
```typescript
import '@pipecat-ai/voice-ui-kit/styles';
```

And verify the build includes CSS outputs in `package/dist/*.css`.

**Sources**: Common development troubleshooting patterns

---

## Development Tools and Extensions

### Recommended IDE Setup

**Visual Studio Code** with the following extensions:
- ESLint - Code linting
- Prettier - Code formatting
- Tailwind CSS IntelliSense - Tailwind class autocomplete
- TypeScript Vue Plugin (Volar) - Enhanced TypeScript support

### Configuration Files

The repository includes configuration for:
- **TypeScript**: `tsconfig.json` in each workspace
- **ESLint**: Linting configuration
- **Prettier**: Code formatting rules
- **Tailwind**: `tailwind.config.ts` for custom configuration

**Sources**: Standard development tooling

---

## Summary

This development guide covers the essential workflows for contributing to voice-ui-kit:

- **Setup**: Install dependencies with `pnpm install` and build with `pnpm build`
- **Development**: Use `pnpm dev` for Storybook, `pnpm dev:docs` for documentation, or navigate to examples for application testing
- **Workspaces**: Use `--filter` flags to target specific packages, leverage `workspace:*` for cross-workspace references
- **Code Organization**: Follow the established directory structure with templates, elements, UI primitives, and visualizers
- **Testing**: Manually test components in Storybook and example applications
- **Building**: Rebuild the core package after changes before testing in examples

For information about publishing and deployment, see [Build & Deploy](#8). For architecture details, see [Architecture](#3).

**Sources**: [package.json:1-31](), [README.md:1-167](), all example READMEs