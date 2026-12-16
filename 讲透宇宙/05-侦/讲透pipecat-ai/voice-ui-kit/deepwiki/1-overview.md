<!-- source: DeepWiki mcp.deepwiki.com · repo pipecat-ai/voice-ui-kit · page 1 Overview · fetched 2026-11-25 -->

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

