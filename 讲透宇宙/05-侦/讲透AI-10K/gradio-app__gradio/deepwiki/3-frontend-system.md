<!-- source: DeepWiki mcp.deepwiki.com · repo gradio-app/gradio · page 3 Frontend System · fetched 2026-11-19 -->

# Frontend System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/js/CHANGELOG.md](client/js/CHANGELOG.md)
- [client/js/package.json](client/js/package.json)
- [gradio/CHANGELOG.md](gradio/CHANGELOG.md)
- [gradio/package.json](gradio/package.json)
- [js/_website/CHANGELOG.md](js/_website/CHANGELOG.md)
- [js/_website/package.json](js/_website/package.json)
- [js/app/CHANGELOG.md](js/app/CHANGELOG.md)
- [js/app/package.json](js/app/package.json)
- [js/audio/CHANGELOG.md](js/audio/CHANGELOG.md)
- [js/audio/package.json](js/audio/package.json)
- [js/chatbot/CHANGELOG.md](js/chatbot/CHANGELOG.md)
- [js/chatbot/package.json](js/chatbot/package.json)
- [js/dataframe/CHANGELOG.md](js/dataframe/CHANGELOG.md)
- [js/dataframe/package.json](js/dataframe/package.json)
- [js/gallery/CHANGELOG.md](js/gallery/CHANGELOG.md)
- [js/gallery/package.json](js/gallery/package.json)
- [js/image/CHANGELOG.md](js/image/CHANGELOG.md)
- [js/image/package.json](js/image/package.json)
- [js/markdown/package.json](js/markdown/package.json)
- [js/preview/CHANGELOG.md](js/preview/CHANGELOG.md)
- [js/preview/package.json](js/preview/package.json)
- [js/video/CHANGELOG.md](js/video/CHANGELOG.md)
- [js/video/package.json](js/video/package.json)
- [package.json](package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The Gradio frontend is a JavaScript/TypeScript application built with Svelte 5 and SvelteKit, organized as a pnpm workspace monorepo at the repository root. The system consists of a main SvelteKit application (`@self/app` in `js/app/`), 40+ component packages (`@gradio/*` in `js/*/`), a JavaScript client library (`@gradio/client` in `client/js/`), and supporting infrastructure for theming, i18n, and build processes. The frontend communicates with the Python backend via HTTP APIs and Server-Sent Events (SSE) to render interactive machine learning interfaces.

For details on Python-side component implementations, see page 2.3. For the JavaScript client library API, see page 4.2. For component development guidelines, see page 3.4.
</thinking>

Sources: [package.json:1-5](), [pnpm-lock.yaml:1-12](), [js/app/package.json:1-5](), [client/js/package.json:1-6]()

## Frontend Architecture Overview

The Gradio frontend is organized as a pnpm workspace monorepo containing multiple interconnected packages. The architecture separates concerns between the main application, reusable component packages, shared utilities, and the client library.

### High-Level Frontend Architecture

```mermaid
graph TB
    subgraph "Main Application"
        App["@self/app<br/>SvelteKit application<br/>js/app/"]
        Build["@self/build<br/>Build utilities<br/>js/build/"]
    end
    
    subgraph "Component Packages"
        Accordion["@gradio/accordion"]
        Audio["@gradio/audio"]
        Chatbot["@gradio/chatbot"]
        Dataframe["@gradio/dataframe"]
        Image["@gradio/image"]
        Video["@gradio/video"]
        More["40+ other components..."]
    end
    
    subgraph "Shared Utilities"
        Client["@gradio/client<br/>API client library<br/>client/js/"]
        Core["@gradio/core<br/>Core components<br/>js/core/"]
        Theme["@gradio/theme<br/>CSS theming<br/>js/theme/"]
        Utils["@gradio/utils<br/>Shared utilities<br/>js/utils/"]
        Atoms["@gradio/atoms<br/>Base UI primitives<br/>js/atoms/"]
        Icons["@gradio/icons<br/>Icon components<br/>js/icons/"]
    end
    
    subgraph "Supporting Packages"
        Upload["@gradio/upload<br/>File upload handling"]
        StatusTracker["@gradio/statustracker<br/>Progress tracking"]
        MarkdownCode["@gradio/markdown-code<br/>Code highlighting"]
    end
    
    subgraph "Development Tools"
        Preview["@gradio/preview<br/>Component preview<br/>js/preview/"]
        Storybook["Storybook<br/>Component development"]
    end
    
    App --> Core
    App --> Client
    App --> Theme
    
    Core --> Accordion
    Core --> Audio
    Core --> Chatbot
    Core --> Dataframe
    Core --> Image
    Core --> Video
    Core --> More
    
    Accordion --> Atoms
    Audio --> Atoms
    Chatbot --> Atoms
    Dataframe --> Atoms
    
    Chatbot --> Upload
    Chatbot --> StatusTracker
    Dataframe --> Upload
    Audio --> Upload
    
    Chatbot --> MarkdownCode
    
    Atoms --> Icons
    Atoms --> Utils
    
    Client --> Utils
    
    Preview --> Accordion
    Preview --> Audio
    Preview --> Chatbot
    
    Storybook --> Accordion
    Storybook --> Audio
    Storybook --> Chatbot
```

Sources: [package.json:1-175](), [pnpm-lock.yaml:1-100](), [js/app/package.json:1-35]()

### Package Organization

The monorepo contains several types of packages, each serving a specific purpose:

| Package Type | Location | Purpose | Key Packages |
|--------------|----------|---------|--------------|
| **Main App** | `js/app/` | SvelteKit application that renders Gradio UIs | `@self/app` |
| **Component Packages** | `js/*/` | Individual component implementations | `@gradio/chatbot`, `@gradio/dataframe`, `@gradio/image`, etc. |
| **Core Infrastructure** | `js/core/`, `js/client/` | Core rendering logic and API client | `@gradio/core`, `@gradio/client` |
| **Shared UI** | `js/atoms/`, `js/icons/` | Reusable UI primitives and icons | `@gradio/atoms`, `@gradio/icons` |
| **Utilities** | `js/utils/`, `js/theme/` | Shared utilities and theming | `@gradio/utils`, `@gradio/theme` |
| **Build Tools** | `js/build/`, `js/preview/` | Build and development utilities | `@self/build`, `@gradio/preview` |
| **Website** | `js/_website/` | Documentation website | `website` |

Sources: [pnpm-lock.yaml:11-426](), [package.json:93-169]()

### Technology Stack

The frontend uses modern JavaScript technologies with specific version requirements:

| Technology | Version | Purpose | Configuration |
|------------|---------|---------|---------------|
| **Svelte** | ^5.43.4 | Component framework | [package.json:79]() |
| **SvelteKit** | ^2.48.3 | Application framework with SSR | [js/app/package.json:16]() |
| **TypeScript** | ^5.9.3 | Type safety | [package.json:86]() |
| **Vite** | ^7.1.9 | Build tool and dev server | [package.json:88]() |
| **pnpm** | 10.17.0 | Monorepo package manager | [package.json:169]() |
| **Vitest** | ^3.2.4 | Unit testing | [package.json:90]() |
| **Playwright** | ^1.56.0 | E2E testing | [package.json:38]() |
| **Storybook** | ^10.1.11 | Component development | [package.json:162]() |
| **PostCSS** | 8.5.6 | CSS processing | [package.json:70]() |
| **Tailwind CSS** | ^4.1.14 | Utility-first CSS | [package.json:84]() |

**Node.js Requirements:**
- Node.js >= 24.0.0 (specified in [package.json:166]())
- pnpm ^10 (specified in [package.json:167]())

Sources: [package.json:34-90](), [package.json:165-169](), [js/app/package.json:14-23]()

## Main Application (@self/app)

The `@self/app` package is the core SvelteKit application that orchestrates all Gradio UI rendering. It receives configuration from the Python backend and dynamically renders the appropriate components.

### Application Structure

```mermaid
graph TB
    subgraph "SvelteKit Application"
        Routes["Routes<br/>+page.svelte<br/>+layout.svelte"]
        Blocks["Blocks.svelte<br/>js/core/src/Blocks.svelte"]
        Login["Login.svelte<br/>js/core/src/Login.svelte"]
    end
    
    subgraph "Core Functionality"
        Core["@gradio/core<br/>Component orchestration"]
        Client["@gradio/client<br/>API communication"]
        Theme["@gradio/theme<br/>CSS theming"]
    end
    
    subgraph "Build Output"
        AdapterNode["@sveltejs/adapter-node<br/>Node.js server"]
        StaticAssets["Static assets<br/>CSS, JS bundles"]
        ServerBuild["Server-side build<br/>SSR support"]
    end
    
    Routes --> Blocks
    Routes --> Login
    Blocks --> Core
    Blocks --> Client
    Blocks --> Theme
    
    Core --> AdapterNode
    Theme --> StaticAssets
    Blocks --> ServerBuild
```

### Application Entry Points

The main application at `js/app/` provides several key files:

| File | Location | Purpose |
|------|----------|---------|
| `package.json` | `js/app/package.json` | Package configuration with dependencies: `@gradio/client`, `@gradio/core`, `@gradio/theme` |
| `vite.config.ts` | `js/app/vite.config.ts` | Vite build configuration for SvelteKit |
| `svelte.config.js` | `js/app/svelte.config.js` | SvelteKit configuration with `@sveltejs/adapter-node` for Node.js deployment |
| `+page.svelte` | `js/app/src/routes/+page.svelte` | Main route component |
| `+layout.svelte` | `js/app/src/routes/+layout.svelte` | Layout wrapper |
| `after_build.js` | `js/app/after_build.js` | Post-build processing script |
| `cleanup_build.js` | `js/app/cleanup_build.js` | Build cleanup script |

**Build Scripts:**
- `dev`: `vite dev` - Development server with hot module reload
- `build`: `vite build && node after_build.js && node cleanup_build.js` - Production build with post-processing
- `preview`: `vite preview` - Preview production build

Sources: [js/app/package.json:1-35](), [js/app/CHANGELOG.md:1-20]()

### Build Process

The application build process transforms Svelte components into production-ready assets:

**Build Process Flow:**

```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant PNPM as "pnpm (monorepo manager)"
    participant Vite as "Vite 7.2.2"
    participant SvelteKit as "SvelteKit 2.49.0"
    participant Adapter as "@sveltejs/adapter-node"
    participant Output as "build/ directory"
    
    Dev->>PNPM: "pnpm dev"
    PNPM->>Vite: "Start dev server"
    Vite->>SvelteKit: "Load @self/app"
    SvelteKit->>Vite: "HMR (Hot Module Reload)"
    
    Dev->>PNPM: "pnpm build"
    PNPM->>SvelteKit: "css && vite build"
    SvelteKit->>Adapter: "Generate SSR + client bundles"
    Adapter->>Output: "Node.js server bundle"
    SvelteKit->>Output: "Client JS/CSS bundles"
    PNPM->>Output: "after_build.js post-processing"
    PNPM->>Output: "cleanup_build.js cleanup"
```

**Workspace-Level Build Commands:**

Located in root [package.json:5-28]():

| Command | Script | Purpose |
|---------|--------|---------|
| `dev` | `pnpm css && pnpm --filter @gradio/preview build && ... && pnpm --filter @self/app dev` | Start dev server |
| `css` | `pnpm --filter @gradio/theme generate` | Generate theme CSS |
| `build` | `pnpm css && ... && cross-env NODE_OPTIONS='--max-old-space-size=8192' pnpm --filter @self/app build` | Production build with increased memory |
| `format:write` | `prettier --write ...` | Format all code |
| `test` | `vitest dev --config .config/vitest.config.ts` | Run unit tests |
| `test:browser` | `pnpm --filter @self/spa test:browser` | Run browser tests |

**Component Package Build:**

Located in [package.json:27]():
```
pnpm --filter @gradio/* --filter=!@gradio/client --filter=!@gradio/preview exec svelte-package
```

This uses `@sveltejs/package` to build each component from source to `dist/` directory.

Sources: [js/app/package.json:5-12](), [package.json:5-28](), [pnpm-lock.yaml:45-51]()

## Component Packages (@gradio/*)

Each Gradio component is implemented as a separate npm package, allowing for independent versioning and development. Component packages follow a consistent structure with both Python and JavaScript implementations.

### Component Package Structure

Each component package typically contains:

```mermaid
graph TD
    ComponentPackage["@gradio/component<br/>js/component/"] --> SourceFiles["Source Files"]
    ComponentPackage --> PackageFiles["Package Files"]
    ComponentPackage --> BuildOutput["Build Output"]
    
    SourceFiles --> IndexSvelte["Index.svelte<br/>Main component"]
    SourceFiles --> ExampleSvelte["Example.svelte<br/>Example display"]
    SourceFiles --> SharedCode["shared/<br/>Shared utilities"]
    SourceFiles --> TypeScript["TypeScript types"]
    
    PackageFiles --> PackageJson["package.json<br/>Dependencies, exports"]
    PackageFiles --> Changelog["CHANGELOG.md<br/>Version history"]
    PackageFiles --> Readme["README.md<br/>Documentation"]
    
    BuildOutput --> DistFolder["dist/<br/>Built Svelte components"]
    BuildOutput --> TypeDefs["Type definitions"]
```

### Component Package Examples

#### @gradio/chatbot

The chatbot component package (version 0.29.1) demonstrates the typical component structure:

| File | Location | Purpose |
|------|----------|---------|
| `Index.svelte` | `js/chatbot/Index.svelte` | Main chatbot component with message rendering, file display, reasoning tags |
| `Example.svelte` | `js/chatbot/Example.svelte` | Example display for component galleries |
| `package.json` | `js/chatbot/package.json` | Package configuration with `main_changeset: true` |
| `CHANGELOG.md` | `js/chatbot/CHANGELOG.md` | Version history (recent: Svelte 5 migration, audio player UI improvements) |

**Key Dependencies** ([js/chatbot/package.json:9-23]()):
- `@gradio/atoms`: Base UI primitives (BlockLabel, Copy, etc.)
- `@gradio/client`: API communication and file handling
- `@gradio/gallery`: Image/video galleries in messages
- `@gradio/plot`: Plot component rendering
- `@gradio/upload`: File upload handling
- `@gradio/markdown-code`: Code syntax highlighting with Prism
- `@gradio/statustracker`: Progress tracking
- `@types/katex`: KaTeX math rendering types
- `@types/prismjs`: Prism syntax highlighting types
- `dequal`: Deep equality checking

**Package Exports** ([js/chatbot/package.json:32-40]()):
```json
{
  ".": {
    "gradio": "./Index.svelte",
    "svelte": "./dist/Index.svelte", 
    "types": "./dist/Index.svelte.d.ts"
  }
}
```

Sources: [js/chatbot/package.json:1-49](), [js/chatbot/CHANGELOG.md:1-70]()

#### @gradio/dataframe

The dataframe component package (version 0.21.2) includes advanced data table functionality:

**Dataframe Package Structure:**

```mermaid
graph TB
    DataframeRoot["@gradio/dataframe<br/>js/dataframe/"] --> SourceFiles["Source Files"]
    DataframeRoot --> BuildOutputs["Build Outputs"]
    DataframeRoot --> InterimPackage["Interim Package"]
    
    SourceFiles --> IndexSvelte["Index.svelte<br/>Main interactive component"]
    SourceFiles --> ExampleSvelte["Example.svelte<br/>Static example display"]
    SourceFiles --> SharedCode["shared/<br/>Table utilities"]
    
    BuildOutputs --> StandaloneDist["dist/standalone/<br/>Standalone build"]
    BuildOutputs --> RegularDist["dist/<br/>Regular build"]
    
    InterimPackage --> InterimPkg["@gradio/dataframe-interim<br/>Svelte 5 migration helper"]
```

**Key Dependencies** ([js/dataframe/package.json:11-25]()):
- `@gradio/atoms`: UI primitives (BlockLabel, StatusBar)
- `@gradio/button`: Button components for actions
- `@gradio/checkbox`: Boolean column editing
- `@gradio/client`: File upload/download
- `@gradio/upload`: CSV file upload
- `@gradio/markdown-code`: Markdown cell rendering
- `d3-dsv`: CSV/TSV parsing and serialization
- `@types/d3-dsv`: TypeScript types for d3-dsv
- `@types/katex`: KaTeX math rendering
- `dequal`: Deep equality for state comparisons

**Export Configuration** ([js/dataframe/package.json:26-38]()):
```json
{
  ".": {
    "gradio": "./Index.svelte",
    "svelte": "./dist/standalone/Index.svelte",
    "types": "./dist/standalone/Index.svelte.d.ts"
  },
  "./example": {
    "gradio": "./Example.svelte",
    "svelte": "./dist/Example.svelte",
    "types": "./dist/Example.svelte.d.ts"
  }
}
```

**Key Features:**
- Inline cell editing with type validation (number, bool, string, markdown, html)
- Column sorting and filtering
- CSV/TSV import/export via d3-dsv
- Standalone build for independent use (note the `standalone/` path in exports)
- Boolean columns with select-all checkbox (added in v0.19.3)
- Edit events for tracking changes

Sources: [js/dataframe/package.json:1-52](), [js/dataframe/CHANGELOG.md:1-150]()

#### @gradio/audio

The audio component (version 0.22.0) provides comprehensive audio recording, playback, and visualization:

**Key Dependencies** ([js/audio/package.json:9-23]()):
- `extendable-media-recorder@9.0.0`: Advanced recording capabilities
- `extendable-media-recorder-wav-encoder@7.0.76`: WAV encoding for recordings
- `wavesurfer.js@7.11.0`: Waveform visualization and editing
- `hls.js@1.5.13`: HTTP Live Streaming (HLS) support for streaming audio
- `svelte-range-slider-pips@4.1.0`: Range slider for audio trimming
- `resize-observer-polyfill@1.5.1`: Responsive waveform sizing
- `@gradio/button`: Play/pause/record buttons
- `@gradio/upload`: Audio file upload

**Export Configuration** ([js/audio/package.json:28-51]()):
```json
{
  ".": {
    "gradio": "./index.ts",
    "svelte": "./dist/index.js",
    "types": "./dist/index.d.ts"
  },
  "./example": {
    "gradio": "./Example.svelte"
  },
  "./shared": {
    "gradio": "./shared/index.ts"
  },
  "./base": {
    "gradio": "./static/StaticAudio.svelte"
  }
}
```

**Recent Features** (from [js/audio/CHANGELOG.md:1-50]()):
- Audio trim functionality (v0.22.0)
- `playback_position` property for read/write of current position (v0.21.0)
- Custom buttons support (v0.22.0)
- Undo functionality (fixed in v0.20.0-dev.2)
- Improved UI in gr.Chatbot (v0.20.0-dev.4)

Sources: [js/audio/package.json:1-61](), [js/audio/CHANGELOG.md:1-100]()

### Component Package Exports

Component packages use a standardized export structure:

```json
{
  "exports": {
    ".": {
      "gradio": "./Index.svelte",
      "svelte": "./dist/Index.svelte",
      "types": "./dist/Index.svelte.d.ts"
    },
    "./example": {
      "gradio": "./Example.svelte",
      "svelte": "./dist/Example.svelte",
      "types": "./dist/Example.svelte.d.ts"
    },
    "./package.json": "./package.json"
  }
}
```

This structure provides:
- **gradio**: Source files for development
- **svelte**: Built distribution files
- **types**: TypeScript type definitions
- **example**: Example display component for galleries

Sources: [js/chatbot/package.json:31-40](), [js/dataframe/package.json:27-39]()

### Component Development Workflow

Components are developed using the preview and Storybook systems:

```mermaid
sequenceDiagram
    participant Dev["Developer"]
    participant Preview["@gradio/preview"]
    participant Storybook["Storybook"]
    participant Component["Component Package"]
    participant Browser["Browser"]
    
    Dev->>Preview: "pnpm --filter @gradio/preview build"
    Preview->>Component: "Build component in isolation"
    Component->>Browser: "Preview component"
    
    Dev->>Storybook: "pnpm storybook"
    Storybook->>Component: "Load component stories"
    Component->>Browser: "Interactive component showcase"
    
    Dev->>Component: "Make changes to .svelte files"
    Component->>Browser: "Hot reload updates"
```

**Development Commands:**
- `pnpm --filter @gradio/component dev`: Development mode with hot reload
- `pnpm --filter @gradio/component build`: Build component package
- `pnpm storybook`: Launch Storybook for component development

Sources: [js/preview/package.json:1-58](), [package.json:21-22]()

## Shared Utilities and Infrastructure

### @gradio/core

The core package provides the fundamental rendering and orchestration logic:

```mermaid
graph TB
    CorePackage["@gradio/core<br/>js/core/"] --> MainComponents["Main Components"]
    CorePackage --> Utilities["Core Utilities"]
    CorePackage --> Types["Type Definitions"]
    
    MainComponents --> BlocksSvelte["Blocks.svelte<br/>Main orchestration component"]
    MainComponents --> LoginSvelte["Login.svelte<br/>Authentication UI"]
    MainComponents --> NavbarStore["navbar_store.ts<br/>Navbar state management"]
    
    Utilities --> ComponentRegistry["Component Registry<br/>Dynamic component loading"]
    Utilities --> StateManagement["State Management<br/>Component state tracking"]
    Utilities --> EventHandling["Event Handling<br/>User interaction processing"]
    
    Types --> ComponentTypes["Component Types"]
    Types --> ConfigTypes["Configuration Types"]
    Types --> EventTypes["Event Types"]
```

**Key Exports:**
```json
{
  "exports": {
    "./blocks": {
      "gradio": "./src/Blocks.svelte",
      "svelte": "./dist/src/Blocks.svelte",
      "types": "./dist/src/Blocks.svelte.d.ts"
    },
    "./login": {
      "gradio": "./src/Login.svelte",
      "svelte": "./dist/src/Login.svelte",
      "types": "./dist/src/Login.svelte.d.ts"
    },
    "./navbar_store": {
      "gradio": "./src/navbar_store.ts",
      "import": "./src/navbar_store.ts",
      "types": "./src/navbar_store.ts"
    }
  }
}
```

Sources: [js/core/package.json:1-106](), [js/core/CHANGELOG.md:1-100]()

### @gradio/atoms

The atoms package provides reusable UI primitives used across components:

```mermaid
graph LR
    AtomsPackage["@gradio/atoms<br/>js/atoms/"] --> BasicElements["Basic Elements"]
    AtomsPackage --> FormElements["Form Elements"]
    AtomsPackage --> LayoutElements["Layout Elements"]
    
    BasicElements --> BlockLabel["BlockLabel<br/>Component labels"]
    BasicElements --> BlockTitle["BlockTitle<br/>Component titles"]
    BasicElements --> Copy["Copy<br/>Copy-to-clipboard"]
    BasicElements --> Empty["Empty<br/>Empty state display"]
    
    FormElements --> Button["Button<br/>Base button component"]
    FormElements --> TextInput["TextInput<br/>Base text input"]
    FormElements --> SelectDropdown["SelectDropdown<br/>Base dropdown"]
    
    LayoutElements --> Loader["Loader<br/>Loading indicators"]
    LayoutElements --> StatusBar["StatusBar<br/>Status display"]
```

**Dependencies:**
- `@gradio/icons`: Icon components
- `@gradio/markdown-code`: Code highlighting
- `@gradio/utils`: Shared utilities

Sources: [pnpm-lock.yaml:627-641]()

### @gradio/client

The client package (version 2.0.2) provides API communication functionality for both Node.js and browser environments:

**@gradio/client Package Structure:**

```mermaid
graph TB
    ClientRoot["@gradio/client<br/>client/js/"] --> SourceCode["src/ (TypeScript)"]
    ClientRoot --> BuildScripts["Build Scripts"]
    ClientRoot --> Outputs["Build Outputs"]
    
    SourceCode --> IndexTs["index.ts<br/>Main exports"]
    SourceCode --> ClientClass["Client class<br/>API connection"]
    SourceCode --> UtilsModule["utils module<br/>Serialization, file handling"]
    
    BuildScripts --> ViteBuild["vite build --ssr<br/>Node.js bundle"]
    BuildScripts --> BrowserBuild["BROWSER_BUILD=true vite build<br/>Browser bundle"]
    BuildScripts --> TypeGen["tsc<br/>Type definitions"]
    
    Outputs --> NodeBundle["dist/index.js<br/>Node.js entry"]
    Outputs --> BrowserBundle["dist/browser.js<br/>Browser entry"]
    Outputs --> TypeDefs["dist/index.d.ts<br/>TypeScript types"]
```

**Package Exports** ([client/js/package.json:9-18]()):
```json
{
  "exports": {
    ".": {
      "gradio": "./src/index.ts",
      "browser": "./dist/browser.js",
      "import": "./dist/index.js",
      "default": "./dist/index.js"
    },
    "./browser.js": "./dist/browser.js"
  }
}
```

**Key Dependencies** ([client/js/package.json:19-25]()):
- `fetch-event-stream@^0.1.5`: SSE (Server-Sent Events) streaming support
- `msw@^2.11.3` (dev): Mock Service Worker for testing
- `typescript@^5.9.3` (dev): TypeScript compiler

**Build Commands** ([client/js/package.json:26-35]()):
- `bundle`: `vite build --ssr` - Build Node.js bundle
- `bundle:browser`: `BROWSER_BUILD=true vite build` - Build browser bundle  
- `generate_types`: `tsc` - Generate TypeScript definitions
- `build`: `pnpm clean && pnpm bundle && pnpm bundle:browser && pnpm generate_types`
- `test`: `pnpm test:client && pnpm test:client:node`
- `test:client`: `vitest run -c vite.config.js` - Browser tests
- `test:client:node`: `TEST_MODE=node vitest run -c vite.config.js` - Node.js tests

**Recent Changes** (from [client/js/CHANGELOG.md:1-30]()):
- v2.0.0: Major version with pass component props as input, renamed show_api
- v2.0.2: Added generic type parameter to `predict()` method
- v2.0.1: Added `x-gradio-user-header` support

Sources: [client/js/package.json:1-47](), [client/js/CHANGELOG.md:1-100]()

### @gradio/theme

The theme package (version 0.6.0) provides CSS theming and styling with support for light/dark modes:

**Theme Package Structure:**

```mermaid
graph TB
    ThemeRoot["@gradio/theme<br/>js/theme/"] --> Generation["Theme Generation"]
    ThemeRoot --> CSSOutput["CSS Output"]
    ThemeRoot --> Configuration["Configuration"]
    
    Generation --> GenerateScript["generate script<br/>Build-time CSS generation"]
    Generation --> PythonGen["scripts/generate_theme.py<br/>Python theme generator"]
    Generation --> PostCSS["PostCSS processing<br/>Custom media queries"]
    
    CSSOutput --> ThemeCSS["theme.css<br/>Generated CSS variables"]
    CSSOutput --> CustomMedia["Custom media queries<br/>Responsive breakpoints"]
    CSSOutput --> Prefixes["Prefixed selectors<br/>Component isolation"]
    
    Configuration --> ColorScheme["Color Scheme<br/>Primary, secondary, neutral"]
    Configuration --> Typography["Typography<br/>Font families, sizes"]
    Configuration --> Spacing["Spacing System<br/>Padding, margins, gaps"]
```

**CSS Processing Pipeline:**

The theme system uses several PostCSS plugins configured in [package.json:23-27]():
- `@csstools/postcss-global-data@^3.1.0`: Global CSS data handling
- `postcss@8.5.6`: CSS transformation
- `postcss-custom-media@^11.0.6`: Custom media query support
- `postcss-nested@^7.0.2`: Nested CSS rules
- `postcss-prefix-selector@^2.1.1`: Selector prefixing for isolation

**Theme Generation Command:**

Located in workspace scripts [package.json:7]():
```
css: "pnpm --filter @gradio/theme generate"
```

This command must run before building the main app to generate the CSS variables used throughout the application.

**Usage in Main App:**

The main app depends on `@gradio/theme` ([js/app/package.json:28]()):
```json
"@gradio/theme": "workspace:^"
```

And imports it for styling the entire application.

Sources: [package.json:7](), [package.json:23-27](), [js/app/package.json:27-28]()

### @gradio/upload

The upload package handles file upload functionality:

```mermaid
graph TB
    UploadPackage["@gradio/upload<br/>js/upload/"] --> UploadFeatures["Upload Features"]
    UploadPackage --> FileHandling["File Handling"]
    UploadPackage --> ProgressTracking["Progress Tracking"]
    
    UploadFeatures --> DragDrop["Drag & Drop<br/>File drop zones"]
    UploadFeatures --> FileSelect["File Selection<br/>File picker dialog"]
    UploadFeatures --> MultipleFiles["Multiple Files<br/>Batch uploads"]
    
    FileHandling --> Validation["File Validation<br/>Type, size checks"]
    FileHandling --> Preview["File Preview<br/>Image/video thumbnails"]
    FileHandling --> Chunking["Chunked Upload<br/>Large file support"]
    
    ProgressTracking --> ProgressBar["Progress Bar<br/>Upload progress"]
    ProgressTracking --> StatusUpdates["Status Updates<br/>Success/error states"]
```

Sources: [js/chatbot/package.json:17-18](), [js/dataframe/package.json:18-19]()

## Component Integration with Blocks System

### Component Registration and Rendering

Components integrate with the Blocks system through a standardized registration process:

```mermaid
graph TD
    UserCode["User creates component"] --> AutoRender{"Auto-render enabled?"}
    AutoRender -->|Yes| RegisterComponent["Register in BlockContext"]
    AutoRender -->|No| PendingComponent["Component created but not rendered"]
    
    RegisterComponent --> BlocksDict["Add to blocks dict with unique ID"]
    BlocksDict --> ConfigGeneration["Include in config generation"]
    
    PendingComponent --> ManualRender["Manual .render() call"]
    ManualRender --> RegisterComponent
```

The registration process assigns each component:
- **Unique ID**: Used for frontend-backend communication
- **Parent context**: Reference to containing Block or BlockContext
- **Render status**: Tracking whether component is active in the interface

Sources: [gradio/blocks.py:206-231](), [gradio/blocks.py:433-460]()

### Event System Integration

Components participate in the Gradio event system by declaring supported events and handling user interactions:

```mermaid
graph LR
    ComponentEvents["Component Events"] --> SupportedEvents["EVENTS class attribute<br/>• click<br/>• change<br/>• submit<br/>• select"]
    ComponentEvents --> EventListeners["Event listener methods<br/>• .click()<br/>• .change()<br/>• .submit()"]
    ComponentEvents --> EventData["Event data classes<br/>• EventData<br/>• SelectData<br/>• UploadData"]
```

Event integration allows components to:
- **Trigger functions**: User interactions invoke Python callbacks
- **Pass data**: Event objects carry component state and user selections
- **Chain reactions**: Component events can trigger other component updates
- **Conditional execution**: Events can depend on component states

Sources: [gradio/events.py:1-100](), [gradio/components/base.py:250-300]()

---

