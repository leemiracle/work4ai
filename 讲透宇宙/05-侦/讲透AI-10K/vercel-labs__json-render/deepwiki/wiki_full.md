# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [apps/web/package.json](apps/web/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



This document introduces the json-render repository, a Generative UI framework that enables AI-driven interface generation with compile-time guardrails [README.md:3-5](). It covers the repository's purpose, modular architecture, core workflow, and links to detailed child pages for packages and architecture. For detailed package listings and categorization, see [Package Ecosystem](#1.1). For architectural patterns and design principles, see [Architecture Overview](#1.2).

## Purpose and Scope

json-render is a TypeScript monorepo providing a framework for AI-generated user interfaces. The system constrains Large Language Models (LLMs) to generate valid JSON or YAML specifications that conform to developer-defined catalogs, ensuring predictable, type-safe output across multiple rendering platforms [README.md:43-50]().

The framework addresses three primary challenges in AI-generated UI:

1. **Guardrails** - AI output is constrained to a predefined component catalog using Zod schemas [README.md:45]().
2. **Cross-platform rendering** - A single specification renders to web (React, Vue, Svelte, SolidJS), mobile (React Native), documents (PDF, Email), media (video, images, 3D), terminal (Ink), and AI platforms (MCP Apps) [README.md:48](), [apps/web/lib/docs-navigation.ts:71-118]().
3. **Progressive streaming** - JSON Patch or YAML streams enable incremental UI updates as the LLM generates responses [README.md:47]().

Sources: [README.md:1-50](), [apps/web/lib/docs-navigation.ts:71-118]()

## Repository Structure

The repository is organized as a pnpm monorepo containing numerous publishable packages under the `@json-render` scope alongside demo applications and developer skills [README.md:127-150](), [apps/web/app/api/docs-chat/route.ts:19-20](), [pnpm-lock.yaml:15-17]().

### Repository Package Structure

```mermaid
graph TB
    subgraph "Monorepo Root"
        PACKAGES["packages/"]
        APPS["apps/"]
        EXAMPLES["examples/"]
        SKILLS["skills/"]
    end
    
    subgraph "Packages"
        CORE["@json-render/core"]
        REACT["@json-render/react"]
        NEXT["@json-render/next"]
        TSSTART["@json-render/tanstack-start"]
        OTHER["Other Renderers & Adapters"]
    end
    
    PACKAGES --> CORE
    PACKAGES --> REACT
    PACKAGES --> NEXT
    PACKAGES --> TSSTART
    PACKAGES --> OTHER
    
    APPS --> WEB["apps/web (Docs & Playground)"]
    EXAMPLES --> EX_ITEMS["Example Implementations"]
    SKILLS --> SK_ITEMS["AI Agent Skills"]
```

Sources: [README.md:127-150](), [apps/web/lib/docs-navigation.ts:71-118](), [apps/web/app/api/docs-chat/route.ts:19-20](), [pnpm-lock.yaml:15-17]()

## Core Workflow

The end-to-end workflow transitions from catalog definitions to runtime AI generation and platform-native rendering:

### Generative UI Pipeline

```mermaid
graph TB
    subgraph "1. Define Phase"
        DC["defineCatalog()"]
        ZOD["Zod schemas for props"]
    end
    
    subgraph "2. Prompt Generation"
        PROMPT["catalog.prompt()"]
        SYS["System prompt with component definitions"]
    end
    
    subgraph "3. AI Generation"
        LLM["LLM streaming response"]
        WIRE["JSONL or YAML output"]
    end
    
    subgraph "4. Processing"
        COMPILER["Stream compilation"]
        SPEC["Spec object"]
    end
    
    subgraph "5. Rendering"
        REGISTRY["defineRegistry()"]
        RENDERER["Renderer component"]
        UI["Live interactive UI"]
    end
    
    DC --> ZOD
    DC --> PROMPT
    PROMPT --> SYS
    SYS --> LLM
    LLM --> WIRE
    WIRE --> COMPILER
    COMPILER --> SPEC
    SPEC --> REGISTRY
    REGISTRY --> RENDERER
    RENDERER --> UI
```

Sources: [README.md:53-123]()

## Package Ecosystem Overview

The framework provides core primitives, multi-platform renderers, pre-built component libraries, state management adapters, and AI integrations [README.md:127-150](). 

For complete categorization, inter-package dependencies, and details on each package, see [Package Ecosystem](#1.1).

Sources: [README.md:127-150](), [apps/web/lib/docs-navigation.ts:71-118]()

## Architecture Overview

The system architecture relies on platform-agnostic core abstractions, the Catalog-Registry pattern, runtime state management, and stream compilers [README.md:43-50](), [apps/web/lib/page-titles.ts:30-31]().

For detailed information on core abstractions, wire formats, and rendering lifecycles across platforms, see [Architecture Overview](#1.2).

Sources: [README.md:43-50](), [apps/web/lib/page-titles.ts:30-31]()

---

# Page: Package Ecosystem

# Package Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/package.json](packages/codegen/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/remotion/package.json](packages/remotion/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This document catalogs all packages in the json-render monorepo, organized by their functional roles. It provides an overview of the package structure, dependencies, and the purpose of each published npm package under the `@json-render` scope.

## Package Categories

The json-render ecosystem consists of 20+ packages organized into six functional categories:

### Core Foundation
The core packages provide platform-agnostic abstractions and alternative wire formats.

*   **`@json-render/core`**: Foundation package providing schema definitions (`SchemaBuilder`, `defineCatalog`), state management interface (`StateStore`), JSON Pointer utilities (`getByPath`, `setByPath`), JSON Patch streaming utilities (`createSpecStreamCompiler`), AI prompt generation (`catalog.prompt()`), and type inference utilities [packages/core/package.json:2-16]().
*   **`@json-render/yaml`**: YAML wire format support. Includes a streaming YAML parser, `yamlPrompt()` for system prompts, and AI SDK transform (`pipeYamlRender`) as a drop-in alternative to JSONL streaming.

Sources: [packages/core/package.json:1-64]()

### Web Framework Renderers
Platform-specific renderers that transform JSON/YAML specifications into UI components for popular web frameworks.

*   **`@json-render/react`**: React renderer implementing `defineRegistry`, `Renderer` component, streaming hooks (`useUIStream`, `useChatUI`, `useJsonRenderMessage`), and context providers [packages/react/package.json:2-15]().
*   **`@json-render/vue`**: Vue.js 3 renderer providing composition API support and feature parity with the React renderer [packages/vue/package.json:2-15]().
*   **`@json-render/svelte`**: Svelte 5 renderer using runes-based reactivity for high-performance UI updates.
*   **`@json-render/solid`**: SolidJS renderer leveraging fine-grained reactivity and Solid's primitives.
*   **`@json-render/ink`**: Terminal renderer using Ink for interactive CLI interfaces.

Sources: [packages/react/package.json:1-66](), [packages/vue/package.json:1-66]()

### Specialized Renderers
Renderers targeting specific output formats beyond traditional web UIs.

*   **`@json-render/react-native`**: React Native renderer for mobile applications. Includes standard components (`View`, `Text`, etc.) [packages/react-native/package.json:2-16]().
*   **`@json-render/react-pdf`**: PDF document generator providing `renderToBuffer()`, `renderToStream()`, and `renderToFile()` APIs [packages/react-pdf/package.json:2-15]().
*   **`@json-render/react-email`**: HTML email renderer using React Email primitives for generating email-optimized HTML.
*   **`@json-render/remotion`**: Video composition renderer using Remotion for programmatic video generation [packages/remotion/package.json:2-16]().
*   **`@json-render/image`**: SVG and PNG image generation using Satori and resvg-js [packages/image/package.json:2-15]().
*   **`@json-render/react-three-fiber`**: 3D scene renderer using React Three Fiber and three.js for interactive 3D visualizations.

Sources: [packages/react-native/package.json:1-75](), [packages/remotion/package.json:1-69](), [packages/react-pdf/package.json:1-78]()

### Component Libraries
Pre-built component collections designed for specific use cases.

*   **`@json-render/shadcn`**: Integration package providing shadcn/ui components built on Radix UI and Tailwind CSS [packages/shadcn/package.json:2-19]().

Sources: [packages/shadcn/package.json:1-80]()

### Integrations & Tooling
Packages that connect json-render to external platforms and toolchains.

*   **`@json-render/mcp`**: Model Context Protocol integration for deploying json-render UIs as interactive MCP Apps in Claude, ChatGPT, Cursor, and VS Code.
*   **`@json-render/codegen`**: Code generation utilities for converting JSON specifications into executable React/JSX code [packages/codegen/package.json:2-12]().
*   **`@json-render/devtools`**: Framework-agnostic devtools suite for inspecting specifications, state, and streaming data [packages/devtools/package.json:2-15]().
*   **`@json-render/next`**: Next.js renderer for building full multi-page applications with routing and SSR.

Sources: [packages/codegen/package.json:1-51]()

### State Management Adapters
Adapter packages implementing the `StateStore` interface for popular state management libraries.

*   **`@json-render/redux`**: Redux and Redux Toolkit adapter [packages/redux/package.json:2-11]().
*   **`@json-render/zustand`**: Zustand adapter [packages/zustand/package.json:2-11]().
*   **`@json-render/jotai`**: Jotai atomic state adapter [packages/jotai/package.json:2-11]().
*   **`@json-render/xstate`**: XState Store adapter for state machine logic [packages/xstate/package.json:2-12]().

Sources: [packages/redux/package.json:1-64](), [packages/zustand/package.json:1-54](), [packages/jotai/package.json:1-54](), [packages/xstate/package.json:1-55]()

## Package Dependency Architecture

The following diagram illustrates how packages relate to the core foundation, bridging natural language package concepts to code entities.

### System Dependency Map
```mermaid
graph TB
    subgraph "Core_Foundation"
        CORE["@json-render/core"]
    end
    
    subgraph "Web_Framework_Renderers"
        REACT["@json-render/react"]
        VUE["@json-render/vue"]
    end
    
    subgraph "Specialized_Renderers"
        RN["@json-render/react-native"]
        PDF["@json-render/react-pdf"]
        REMOTION["@json-render/remotion"]
    end
    
    subgraph "Component_Libraries"
        SHADCN["@json-render/shadcn"]
    end
    
    subgraph "State_Adapters"
        REDUX["@json-render/redux"]
        ZUSTAND["@json-render/zustand"]
        JOTAI["@json-render/jotai"]
        XSTATE["@json-render/xstate"]
    end

    CORE --> REACT
    CORE --> VUE
    CORE --> RN
    CORE --> PDF
    CORE --> REMOTION
    CORE --> REDUX
    CORE --> ZUSTAND
    CORE --> JOTAI
    CORE --> XSTATE
    
    REACT --> SHADCN
```
**Dependency Pattern**: All packages depend on `@json-render/core` as their foundation [packages/react/package.json:52-54](). Web and specialized renderers consume the core abstractions (catalog, schema, state store interface) and provide platform-specific implementations.

Sources: [packages/react/package.json:52-54](), [packages/remotion/package.json:53-55](), [packages/codegen/package.json:43-45](), [packages/vue/package.json:52-54](), [packages/redux/package.json:42-44](), [packages/zustand/package.json:42-44](), [packages/jotai/package.json:42-44](), [packages/xstate/package.json:43-45]()

## Package Entry Points

Several packages provide multiple entry points through `exports` field configuration for server-safe imports and modular consumption.

### Code Entity Space to Package Entry Points
```mermaid
graph LR
    subgraph "Core_Package_Entities"
        CORE_MAIN["@json-render/core"]
        CORE_STORE["@json-render/core/store-utils"]
    end
    
    subgraph "React_Package_Entities"
        REACT_MAIN["@json-render/react"]
        REACT_SCHEMA["@json-render/react/schema"]
    end
    
    subgraph "Native_Package_Entities"
        RN_MAIN["@json-render/react-native"]
        RN_SCHEMA["@json-render/react-native/schema"]
        RN_CATALOG["@json-render/react-native/catalog"]
    end

    subgraph "Specialized_Package_Entities"
        PDF_SERVER["@json-render/react-pdf/server"]
        REMOTION_SERVER["@json-render/remotion/server"]
        SHADCN_CATALOG["@json-render/shadcn/catalog"]
    end

    CORE_MAIN -- "Exports" --> "index.d.ts"
    CORE_STORE -- "Exports" --> "store-utils.d.ts"
    REACT_SCHEMA -- "Exports" --> "schema.d.ts"
    RN_CATALOG -- "Exports" --> "catalog.d.ts"
    PDF_SERVER -- "Exports" --> "server.d.ts"
    SHADCN_CATALOG -- "Exports" --> "catalog.d.ts"
```

**Server-Safe Imports**: The `/schema`, `/catalog`, and `/server` subpaths export type-safe definitions without heavy runtime dependencies, enabling usage in Next.js API routes and server components [packages/react/package.json:32-43]().

Example import patterns:
- `import { defineSchema } from '@json-render/react/schema'` [packages/react/package.json:38-42]()
- `import { standardComponentDefinitions } from '@json-render/react-native/catalog'` [packages/react-native/package.json:43-47]()
- `import { flattenToPointers } from '@json-render/core/store-utils'` [packages/core/package.json:38-42]()
- `import { shadcnCatalog } from '@json-render/shadcn/catalog'` [packages/shadcn/package.json:41-45]()

Sources: [packages/core/package.json:32-43](), [packages/react/package.json:32-43](), [packages/react-native/package.json:32-48](), [packages/shadcn/package.json:35-46](), [packages/react-pdf/package.json:31-52](), [packages/remotion/package.json:32-43]()

## Complete Package Reference

| Package | Version | Description | Primary Dependency |
| :--- | :--- | :--- | :--- |
| `@json-render/core` | 0.21.1 | Foundation: Schema, Catalog, Streaming | `zod` |
| `@json-render/react` | 0.21.1 | React web renderer & hooks | `@json-render/core` |
| `@json-render/react-native` | 0.21.1 | Mobile renderer | `@json-render/core` |
| `@json-render/remotion` | 0.21.1 | Video composition renderer | `@json-render/core` |
| `@json-render/shadcn` | 0.21.1 | Tailwind-styled components | `@json-render/react` |
| `@json-render/codegen` | 0.21.1 | Code generation from specs | `@json-render/core` |
| `@json-render/vue` | 0.21.1 | Vue 3 renderer & composables | `@json-render/core` |
| `@json-render/zustand` | 0.21.1 | Zustand StateStore adapter | `zustand` |
| `@json-render/jotai` | 0.21.1 | Jotai StateStore adapter | `jotai` |
| `@json-render/redux` | 0.21.1 | Redux StateStore adapter | `redux` |
| `@json-render/xstate` | 0.21.1 | XState Store adapter | `@xstate/store` |

Sources: [packages/core/package.json:2-3](), [packages/react/package.json:2-3](), [packages/react-native/package.json:2-3](), [packages/remotion/package.json:2-3](), [packages/shadcn/package.json:2-3](), [packages/codegen/package.json:2-3](), [packages/vue/package.json:2-3](), [packages/zustand/package.json:2-3](), [packages/jotai/package.json:2-3](), [packages/redux/package.json:2-3](), [packages/xstate/package.json:2-3]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



## Purpose and Scope

This document details the high-level architecture of `json-render`, a Generative UI framework designed to transform AI-generated JSON specifications into fully interactive, type-safe user interfaces across multiple platforms. It covers core abstractions, the platform-agnostic design, AI integration pipelines, the Catalog-Registry pattern, and cross-platform rendering capabilities.

The core design principle of `json-render` is **Generative UI with strict guardrails**: Large Language Models generate UI specifications from natural language prompts, but are hard-constrained by Zod-validated component catalogs and structural validators (`[packages/core/src/schema.ts:83-105]()`, `[packages/core/src/spec-validator.ts:84-87]()`).

---

## Core Architecture Pattern

`json-render` follows a **hub-and-spoke monorepo architecture** rooted in `@json-render/core`. All renderer packages (`@json-render/react`, `@json-render/vue`, `@json-render/svelte`, `@json-render/solid`, `@json-render/ink`, etc.) depend on core abstractions, allowing uniform spec compilation, state management, and event handling across targets.

### Package Dependency Graph

```mermaid
graph TB
    Core["@json-render/core<br/>defineCatalog()<br/>defineSchema()<br/>createSpecStreamCompiler()"]
    React["@json-render/react<br/>defineRegistry()<br/>Renderer"]
    Vue["@json-render/vue<br/>defineRegistry()<br/>Renderer"]
    Svelte["@json-render/svelte<br/>defineRegistry()<br/>Renderer"]
    Solid["@json-render/solid<br/>defineRegistry()<br/>Renderer"]
    Ink["@json-render/ink<br/>Terminal Renderer"]
    RN["@json-render/react-native<br/>Standard Components"]
    PDF["@json-render/react-pdf<br/>renderToBuffer()"]
    Email["@json-render/react-email<br/>renderToHtml()"]
    Remotion["@json-render/remotion<br/>Video Pipeline"]
    
    Core --> React
    Core --> Vue
    Core --> Svelte
    Core --> Solid
    Core --> Ink
    Core --> RN
    Core --> PDF
    Core --> Email
    Core --> Remotion
```

Sources: `[packages/core/src/index.ts:1-228](), [packages/core/src/schema.ts:9-105]()`

---

## Foundation Layer: `@json-render/core`

The `@json-render/core` package establishes the foundational grammar and data structures used across the ecosystem.

| Abstraction | Key Function / Class | Description |
|---|---|---|
| **Schema System** | `defineSchema()` | Defines structural rules (grammar) for specs and catalogs `[packages/core/src/schema.ts:52-60]()` |
| **Catalog System** | `defineCatalog()` | Binds concrete Zod props and actions to schemas `[packages/core/src/schema.ts:83-105]()` |
| **State Container** | `createStateStore()` | Manages application state via JSON Pointer paths `[packages/core/src/state-store.ts]()` |
| **Stream Compiler** | `createSpecStreamCompiler()` | Compiles RFC 6902 JSON Patch streams into specs `[packages/core/src/types.ts:25-26]()` |
| **Structural Validator** | `validateSpec()` | Validates component reachability, schema integrity, and syntax `[packages/core/src/spec-validator.ts:84-87]()` |

Sources: `[packages/core/src/index.ts:1-246](), [packages/core/src/schema.ts:9-105]()`

---

## Platform-Agnostic Catalog System

The **Catalog** serves as the contract between the LLM and the application renderer. It describes available components, their Zod props, slots, and allowed actions.

```mermaid
graph LR
    Schema["defineSchema()<br/>SchemaBuilder API"] --> Catalog["defineCatalog()<br/>Components & Actions"]
    Catalog --> Prompt["catalog.prompt()<br/>System Prompt Generation"]
    Catalog --> JsonSchema["catalog.jsonSchema()<br/>Structured Outputs"]
    Catalog --> Validator["catalog.validate()<br/>Spec Validation"]
```

Using `catalog.prompt()`, developers generate context-aware system prompts for LLMs detailing available component signatures, accepted children slots, and default behavioral rules (`[packages/core/src/schema.ts:95-96]()`).

Sources: `[packages/core/src/schema.ts:83-105](), [packages/core/src/schema.test.ts:86-162]()`

---

## Platform-Specific Registry Pattern

While the `Catalog` defines *what* components exist in the abstract, the **Registry** maps those abstract catalog identifiers to platform-specific code implementations (e.g., React DOM elements, Vue components, or terminal nodes).

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language & LLM Space"]
        Prompt["User Prompt: 'Create login card'"]
        LLM["LLM Generates JSON Spec<br/>using Catalog Definitions"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        CatalogDef["defineCatalog()<br/>in @json-render/core"]
        Registry["defineRegistry()<br/>in @json-render/react"]
        RendererComp["Renderer component<br/>in packages/react/src/renderer.tsx"]
    end

    Prompt --> LLM
    LLM --> RendererComp
    CatalogDef --> Registry
    Registry --> RendererComp
```

In `@json-render/react`, `defineRegistry()` binds catalog definitions to React functional components receiving `ComponentRenderProps` (`[packages/react/src/renderer.tsx:60-78]()`).

Sources: `[packages/react/src/renderer.tsx:60-110](), [packages/react/README.md:52-87]()`

---

## Spec Format and Structure

A **Spec** is a flat, keyed map of UI elements rather than a deeply nested tree. This flat representation makes incremental streaming (via JSON Patch) highly efficient.

```mermaid
graph TB
    Spec["Spec Object"] --> Root["root: string ('card-1')"]
    Spec --> Elements["elements: Record<string, UIElement>"]
    Spec --> State["state?: Record<string, any>"]
    
    Elements --> El1["'card-1'<br/>type: 'Card'<br/>children: ['input-1']"]
    Elements --> El2["'input-1'<br/>type: 'Input'<br/>props: { value: {$bindState: '/email'} }"]
```

### Key Structural Rules
- **Flat Map Storage**: Elements reside in `elements` keyed by unique strings (`[packages/react/src/schema.ts:16-31]()`).
- **Explicit References**: Parent elements reference children via string ID arrays in `children` or named `slots` (`[packages/react/src/schema.ts:24-25]()`).
- **Separation of Concerns**: Metadata such as `visible` conditions and `on` action bindings reside at the element root level, never inside `props` (`[packages/react/src/schema.ts:27-29]()`).

Sources: `[packages/react/src/schema.ts:10-32](), [packages/core/src/spec-validator.ts:120-195]()`

---

## AI Integration and Streaming

`json-render` supports real-time generative UI streaming using **JSON Patch (RFC 6902)** or **YAML** patch streams.

```mermaid
graph LR
    AI["LLM Stream<br/>(Text / JSONL / YAML)"] --> Parser["createMixedStreamParser()<br/>in @json-render/core"]
    Parser --> Transform["createJsonRenderTransform()<br/>AI SDK Transform"]
    Transform --> Compiler["createSpecStreamCompiler()<br/>RFC 6902 Patch Application"]
    Compiler --> Renderer["UI Renderer<br/>Progressive Updates"]
```

The `createSpecStreamCompiler()` utility processes incremental JSONL patches from LLM streams, assembling a valid `Spec` object on the fly while maintaining structural integrity (`[packages/core/src/index.ts:51-54]()`).

Sources: `[packages/core/src/index.ts:48-62](), [packages/core/README.md:83-97]()`

---

## State and Interactivity Architecture

State management bridges declarative specs with user interaction via path-based access (`[packages/core/src/index.ts:61-67]()`).

```mermaid
graph TD
    subgraph CoreLogic["Core State & Expression Engine"]
        Store["StateStore interface<br/>createStateStore()"]
        Resolver["resolvePropValue()<br/>Resolves $state, $bindState, $computed"]
    end

    subgraph RendererLayer["Renderer & Context Providers"]
        StateProv["StateProvider / ActionProvider"]
        Hooks["useStateStore() / useBoundProp()"]
        Comp["Component Implementations"]
    end

    Store --> StateProv
    StateProv --> Hooks
    Hooks --> Comp
    Comp --> Resolver
```

- **Expression Resolution**: Dynamic props support operators like `{$state: "/path"}`, `{$bindState: "/path"}`, `{$item: "field"}`, and `{$computed: "fn"}` (`[packages/react/SKILL.md:143-155]()`).
- **Visibility Evaluation**: Conditional rendering uses strict boolean operators evaluated against state through `evaluateVisibility()` (`[packages/core/src/visibility.ts]()`).
- **Action Dispatch**: Component events invoke bound actions via `executeAction()` which can mutate the underlying `StateStore` (`[packages/core/src/actions.ts]()`).

Sources: `[packages/core/src/index.ts:61-150](), [packages/react/SKILL.md:143-176]()`

---

## Cross-Platform Capabilities

By separating the abstract `Catalog` contract from platform-specific `Registry` implementations, the same AI-generated spec can be rendered across diverse environments:

- **Web DOM**: React, Vue, Svelte, Solid (`[packages/core/CHANGELOG.md]()`)
- **Mobile**: React Native via `@json-render/react-native` (`[README.md]()`)
- **Documents & Media**: React PDF, React Email, Satori PNGs, Remotion Video (`[README.md]()`)
- **3D & Spatial**: React Three Fiber (`[README.md]()`)
- **Terminal UI**: CLI interfaces via `@json-render/ink` (`[README.md]()`)

Sources: `[README.md:120-151](), [packages/core/CHANGELOG.md:7-130]()`

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)

</details>



This page serves as the parent overview for setting up, initializing, and developing applications with `json-render`. It introduces platform installation options, the core quick start lifecycle, and local environment workflows. 

For comprehensive step-by-step instructions, refer to the child pages:
- **Installation**: [Installation](#2.1)
- **Quick Start**: [Quick Start Tutorial](#2.2)
- **Development Setup**: [Development Setup](#2.3)

---

## 2.1 Installation

`json-render` features a modular architecture anchored by `@json-render/core` [apps/web/app/(main)/docs/installation/page.mdx:6-12](). Depending on your target rendering environment—such as React, Vue, Svelte, SolidJS, React Native, Remotion, or React Email—you pair the core package with the corresponding renderer package and peer dependencies like `zod` and framework runtimes [apps/web/app/(main)/docs/installation/page.mdx:8-51]().

Monorepo setups utilizing `pnpm workspaces` can manage shared catalogs and type definitions efficiently across packages. For detailed peer dependency matrices, version constraints, and target-specific installation commands, see [Installation](#2.1).

```mermaid
graph TD
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        PromptReq["User UI Request"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CorePkg["@json-render/core<br/>defineCatalog()"]
        RendererPkg["@json-render/react<br/>defineRegistry()"]
        ZodDep["zod<br/>z.object()"]
    end

    PromptReq -->|Evaluates via| CorePkg
    CorePkg -->|Validates props via| ZodDep
    RendererPkg -->|Renders via| CorePkg
```

**Diagram: Ecosystem Package Bridge**

Sources: [apps/web/app/(main)/docs/installation/page.mdx:6-70]()

---

## 2.2 Quick Start Tutorial

The quick start workflow guides you through defining a component catalog using `defineCatalog()`, mapping those components to platform-safe implementations via `defineRegistry()`, setting up an AI streaming route, and mounting the result with `Renderer` and context providers [apps/web/app/(main)/docs/quick-start/page.mdx:8-164]().

You can operate in **standalone mode** (where the spec contains its own state and layout) or **inline mode** (integrated directly into chat message histories or agent pipelines). For the full walkthrough, code samples, and configuration, see [Quick Start Tutorial](#2.2).

```mermaid
graph LR
    subgraph NaturalLanguageSpace ["Natural Language Space"]
        UserPrompt["User Prompt input('Dashboard for Q3')"]
    end

    subgraph CodeEntitySpace ["Code Entity Space"]
        CatalogDef["defineCatalog()"]
        APIEndpoint["streamText()"]
        UIStream["useUIStream()"]
        RendererComp["Renderer"]
    end

    UserPrompt --> APIEndpoint
    CatalogDef -->|catalog.prompt()| APIEndpoint
    APIEndpoint --> UIStream
    UIStream --> RendererComp
```

**Diagram: Quick Start Execution Pipeline**

Sources: [apps/web/app/(main)/docs/quick-start/page.mdx:8-165]()

---

## 2.3 Development Setup

Developing locally within the `json-render` monorepo or building downstream applications requires configuring environment variables (such as AI gateway keys and rate limits), portless dev servers, and Turborepo-orchestrated task pipelines [apps/web/app/(main)/docs/changelog/page.mdx:94-96](). 

Contributors and app developers should consult the development setup child page for details on workspace scripts, environment files (`.env.example`), and local testing workflows. For details, see [Development Setup](#2.3).

Sources: [apps/web/app/(main)/docs/changelog/page.mdx:94-96]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/package.json](packages/codegen/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/remotion/package.json](packages/remotion/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)

</details>



This page provides technical instructions for installing and setting up the `json-render` ecosystem. The framework is designed as a modular monorepo, allowing you to install only the core logic and the specific renderer required for your target platform (React, Vue, Svelte, Mobile, PDF, Remotion, etc.).

## Purpose and Scope

The installation system is split between platform-agnostic evaluation logic (`@json-render/core`) and framework-specific binding layers (`@json-render/react`, `@json-render/vue`, etc.). This page details peer requirements, workspace configuration via `pnpm`, package ecosystem categorization, and specific installation paths for Next.js, TanStack Start, React Native, and document/media engines.

## Prerequisites

- **Node.js**: Version 24 or later is recommended.
- **pnpm**: Version 11 or later is used for workspace management.
- **TypeScript**: 5.4.5+ is required for full type inference and schema generation [packages/core/package.json:59]().
- **Zod**: `^4.0.0` (or `^4.3.6`) is a required peer dependency for all schema-related packages [packages/core/package.json:53](), [packages/core/package.json:61]().
- **React**: `^19.2.3` is required for `@json-render/react` and its derivatives [packages/react/package.json:64]().

## Package Ecosystem

The architecture separates the "Logic Space" (Schema, AI Prompts, JSONL/YAML parsing) from the "Render Space" (UI components, DOM/Native/PDF output).

### Core & Foundation
| Package | Role | Key Entities |
| :--- | :--- | :--- |
| `@json-render/core` | Platform-agnostic logic | `defineCatalog`, `createSpecStreamCompiler` [packages/core/package.json:2-15]() |
| `@json-render/yaml` | YAML-based wire format | `createYamlStreamCompiler`, `yamlPrompt`, `pipeYamlRender` |
| `@json-render/directives` | Computed value directives | `defineDirective`, `standardDirectives` |
| `@json-render/codegen` | Spec to Code conversion | `generateJSX`, `collectUsedComponents` [packages/codegen/package.json:5-12]() |

### Platform Renderers
| Package | Platform | Peer Dependencies |
| :--- | :--- | :--- |
| `@json-render/react` | Web (React) | `react ^19.2.3`, `zod ^4.0.0` [packages/react/package.json:63-65]() |
| `@json-render/vue` | Web (Vue 3) | `vue ^3.5.0`, `zod ^4.0.0` |
| `@json-render/svelte` | Web (Svelte 5) | `svelte ^5.0.0`, `zod ^4.0.0` |
| `@json-render/solid` | Web (SolidJS) | `solid-js ^1.9.11`, `zod ^4.0.0` |
| `@json-render/react-native` | Mobile (iOS/Android) | `react`, `react-native`, `zod ^4.0.0` [packages/react-native/package.json:70-74]() |
| `@json-render/remotion` | Programmatic Video | `remotion ^4.0.0`, `zod ^4.0.0` [packages/remotion/package.json:64-68]() |
| `@json-render/tanstack-start` | Full-Stack Apps | `@tanstack/start`, `react`, `zod` |

**Sources:** [packages/react/package.json:1-66](), [packages/core/package.json:1-63](), [packages/remotion/package.json:1-69](), [packages/codegen/package.json:1-51](), [packages/react-native/package.json:1-75]()

## Installation by Use Case

### 1. React Web & Next.js
For standard React SPAs, Vite, or Next.js applications:

```bash
npm install @json-render/core @json-render/react zod react
```

*Note on Server-Side Safety:* In Next.js App Router environments, make sure to import schema definitions from the dedicated schema export path to prevent client-side UI code leakage during SSR [packages/react/package.json:38-42]().

### 2. TanStack Start
For full-stack applications with file-based routing and SSR loaders:

```bash
npm install @json-render/core @json-render/react @json-render/tanstack-start
```

### 3. Vue 3 & Svelte 5
Install the core runtime alongside the matching framework renderer:

```bash
# For Vue
npm install @json-render/core @json-render/vue zod vue

# For Svelte 5 (with runes support)
npm install @json-render/core @json-render/svelte zod svelte
```

### 4. React Native (Mobile)
For cross-platform mobile apps targeting iOS and Android:

```bash
npm install @json-render/core @json-render/react-native zod
```

### 5. Remotion Video & Document Renderers
For programmatic video compositions or headless PDF exports:

```bash
# Remotion Video
npm install @json-render/core @json-render/remotion remotion @remotion/player

# PDF Generation
npm install @json-render/core @json-render/react-pdf @react-pdf/renderer
```

**Sources:** [packages/react/package.json:32-43](), [packages/remotion/package.json:37-43](), [packages/react-native/package.json:32-48]()

## System Architecture: Code Entity Mapping

The following diagrams illustrate the mapping between user installation targets and underlying package modules.

### Data Flow: From Installation Intent to Code Entities
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A[""I want to render AI UI in React""]
        B[""I want to build a TanStack Start app""]
        C[""I want to compile video specs with Remotion""]
    end

    subgraph "CodeEntitySpace"
        D["@json-render/react"]
        E["@json-render/core"]
        F["@json-render/tanstack-start"]
        G["@json-render/remotion"]
        
        H["Renderer"]
        I["defineCatalog()"]
        J["createStartApp()"]
        K["renderToMediaStream()"]
    end

    A --> D
    B --> F
    C --> G

    D --> H
    E --> I
    F --> J
    G --> K
    
    I -.->|"Defines Contract"| H
```

**Sources:** [packages/react/package.json:2-15](), [packages/remotion/package.json:2-15]()

### Internal Dependency Graph
All renderer and integration packages resolve downward to `@json-render/core` for contract parsing, schema validation, and stream compilation.

```mermaid
graph BT
    subgraph "FrameworkLayer"
        A["@json-render/react"]
        B["@json-render/vue"]
        C["@json-render/svelte"]
        D["@json-render/solid"]
        E["@json-render/react-native"]
        F["@json-render/tanstack-start"]
        G["@json-render/remotion"]
    end

    subgraph "CoreLayer"
        H["@json-render/core"]
        I["@json-render/yaml"]
        J["@json-render/directives"]
    end

    A --> H
    B --> H
    C --> H
    D --> H
    E --> H
    F --> H
    G --> H
    I --> H
    J --> H
```

**Sources:** [packages/react/package.json:52-54](), [packages/remotion/package.json:53-55](), [packages/react-native/package.json:58-60]()

## Verification

After installation, verify your setup by importing `defineCatalog` from `@json-render/core` and validating component type inference:

```typescript
import { defineCatalog } from "@json-render/core";
import { z } from "zod";

const catalog = defineCatalog({
  components: {
    CustomCard: {
      props: z.object({
        heading: z.string(),
        elevation: z.number().optional()
      }),
      description: "A verified card component"
    }
  },
  actions: {}
});
```

**Sources:** [packages/core/package.json:1-16]()

---
Sources: [packages/react/package.json:1-66](), [packages/core/package.json:1-63](), [packages/remotion/package.json:1-69](), [packages/codegen/package.json:1-51](), [packages/react-native/package.json:1-75]()

---

# Page: Quick Start Tutorial

# Quick Start Tutorial

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [packages/core/src/spec-validator.test.ts](packages/core/src/spec-validator.test.ts)
- [packages/core/src/spec-validator.ts](packages/core/src/spec-validator.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/renderer.tsx](packages/react/src/renderer.tsx)
- [packages/react/src/schema.ts](packages/react/src/schema.ts)
- [skills/react/SKILL.md](skills/react/SKILL.md)

</details>



This tutorial walks through creating your first component catalog, generating a system prompt in standalone or inline mode, streaming AI responses, and rendering the result using `@json-render/react`.

For package installation instructions, see [Installation](#2.1). For setting up the monorepo for local development, see [Development Setup](#2.3). For in-depth architectural concepts, see [Core Concepts](#3).

## Tutorial Overview

Building an AI-driven interface with `json-render` involves four core steps:
1. **Catalog Definition** - Define available components, props, and actions using `defineCatalog` [README.md:56-86]().
2. **Component Registry** - Map catalog definitions to UI implementations using `defineRegistry` [README.md:94-112]().
3. **Streaming Endpoint** - Generate system prompts (standalone or inline) and stream specs via AI SDK.
4. **Context & Rendering** - Wrap the application in providers and render specs using `Renderer` and `useUIStream` [packages/react/src/renderer.tsx:99-110]().

### End-to-End Data Flow Architecture

Title: "End-to-End Generative UI Data Flow"

```mermaid
graph LR
    UserPrompt["User Prompt"] -- "POST /api/generate" --> APIRoute["app/api/generate/route.ts"]
    CatalogDef["defineCatalog()"] -- "catalog.prompt({ mode })" --> APIRoute
    APIRoute -- "streamText()" --> LLM["LLM Provider (Claude/GPT)"]
    LLM -- "JSONL Stream" --> Hook["useUIStream() in packages/react/src/hooks/use-ui-stream.ts"]
    RegistryDef["defineRegistry()"] -- "registry" --> RendererComp["Renderer in packages/react/src/renderer.tsx"]
    Hook -- "spec" --> RendererComp
    RendererComp --> FinalUI["Rendered Interactive UI"]

    subgraph "Code Entity Space"
        CatalogDef["defineCatalog() in README.md"]
        RegistryDef["defineRegistry() in README.md"]
        APIRoute["POST() in app/api/generate/route.ts"]
        Hook["useUIStream()"]
        RendererComp["Renderer in packages/react/src/renderer.tsx"]
    end
```

Sources: [README.md:54-121](), [packages/react/src/renderer.tsx:99-110]()

---

## Step 1: Define Your Catalog (Standalone vs Inline Modes)

The catalog is the contract between your application code and the AI model. It specifies which components the AI can invoke, their prop schemas via Zod, and valid actions.

### Standalone vs Inline Modes
- **Standalone mode (`mode: "standalone"`):** The AI generates a complete standalone JSON spec containing root element pointers, definitions, and an optional initial state object. This is the default mode for chat assistants and standalone generators.
- **Inline mode (`mode: "inline"`):** The AI generates an inline fragment or component subtree embedded within an existing host application state or layout.

### Catalog Definition Code

Create `lib/catalog.ts` [README.md:56-86]():

```typescript
import { defineCatalog } from '@json-render/core';
import { schema } from '@json-render/react/schema';
import { z } from 'zod';

export const catalog = defineCatalog(schema, {
  components: {
    Card: {
      props: z.object({
        title: z.string(),
        description: z.string().nullable(),
      }),
      description: "A card container",
    },
    Metric: {
      props: z.object({
        label: z.string(),
        value: z.string(),
        format: z.enum(["currency", "percent", "number"]).nullable(),
      }),
      description: "Display a metric value",
    },
    Button: {
      props: z.object({
        label: z.string(),
        action: z.string(),
      }),
      description: "Clickable button",
    },
  },
  actions: {
    export_report: { description: "Export dashboard to PDF" },
    refresh_data: { description: "Refresh all metrics" },
  },
});
```

Sources: [README.md:54-86](), [packages/react/src/schema.ts:10-55]()

---

## Step 2: Implement the Component Registry

The registry maps catalog component identifiers to framework-specific rendering code. Using `defineRegistry` ensures type safety between your catalog definitions and React components [packages/react/README.md:54-54]().

### Registry Definition

Create `lib/registry.tsx` [README.md:92-113]():

```tsx
import { defineRegistry, Renderer } from "@json-render/react";
import { catalog } from "./catalog";

const { registry } = defineRegistry(catalog, {
  components: {
    Card: ({ props, children }) => (
      <div className="card">
        <h3>{props.title}</h3>
        {children}
      </div>
    ),
    Metric: ({ props }) => (
      <div className="metric">
        <span>{props.label}</span>
        <span>{props.value}</span>
      </div>
    ),
    Button: ({ props, emit }) => (
      <button onClick={() => emit("press")}>{props.label}</button>
    ),
  },
});
```

Sources: [README.md:89-113](), [packages/react/README.md:54-86]()

---

## Step 3: Set Up Streaming AI Responses

Next, build an API endpoint that handles user requests, compiles the system prompt using `catalog.prompt({ mode })`, and streams the AI output [README.md:46-47]().

### API Route Implementation

Create `app/api/generate/route.ts`:

```typescript
import { streamText } from 'ai';
import { catalog } from '@/lib/catalog';

export async function POST(req: Request) {
  const { prompt } = await req.json();

  // Generate system prompt in standalone mode
  const systemPrompt = catalog.prompt({
    mode: "standalone",
  });

  const result = streamText({
    model: 'anthropic/claude-3-5-sonnet-latest',
    system: systemPrompt,
    prompt: prompt,
  });

  return result.toTextStreamResponse();
}
```

### AI Pipeline Component Mapping

Title: "AI Pipeline and Stream Compiler Architecture"

```mermaid
graph TD
    UserReq["Client Request"] -- "POST /api/generate" --> RouteHandler["app/api/generate/route.ts"]
    CatalogInst["catalog.prompt()"] -- "System Instructions" --> RouteHandler
    RouteHandler -- "streamText()" --> AIModel["LLM Engine"]
    AIModel -- "Text Stream" --> StreamCompiler["createSpecStreamCompiler() in packages/core/src/stream.ts"]
    StreamCompiler -- "Compiled Spec JSON" --> ClientHook["useUIStream() in packages/react/src/hooks/use-ui-stream.ts"]

    subgraph "Code Entity Space"
        RouteHandler["POST() in app/api/generate/route.ts"]
        CatalogInst["Catalog instance in packages/core/src/schema.ts"]
        StreamCompiler["createSpecStreamCompiler"]
        ClientHook["useUIStream hook"]
    end
```

Sources: [README.md:45-47](), [packages/react/README.md:10-15]()

---

## Step 4: Configure Providers and Render the Result

Wrap your application in the mandatory provider stack (`StateProvider`, `VisibilityProvider`, `ActionProvider`, `ValidationProvider`) and render streamed specs via `Renderer` [packages/react/README.md:92-108]().

### Page Component Implementation

Create `app/page.tsx` [packages/react/README.md:92-108]():

```tsx
'use client';
import { Renderer, StateProvider, ActionProvider, VisibilityProvider, ValidationProvider } from '@json-render/react';
import { registry } from '@/lib/registry';

export default function Page({ spec }) {
  return (
    <StateProvider initialState={{ form: { name: "" } }}>
      <VisibilityProvider>
        <ActionProvider handlers={{
          submit: (params) => console.log('Submit', params),
        }}>
          <ValidationProvider>
            <Renderer spec={spec} registry={registry} />
          </ValidationProvider>
        </ActionProvider>
      </VisibilityProvider>
    </StateProvider>
  );
}
```

Sources: [packages/react/README.md:92-108](), [packages/react/src/renderer.tsx:48-53]()

---

## Using Pre-built Components (`@json-render/shadcn`)

To accelerate development without manual component authoring, import pre-built definitions from `@json-render/shadcn` [README.md:49]():

```typescript
import { defineCatalog } from '@json-render/core';
import { schema } from '@json-render/react/schema';
// @json-render/shadcn provides 36 pre-built components
```

Sources: [README.md:49](), [packages/react/README.md:1-10]()

---

# Page: Development Setup

# Development Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.gitignore](.gitignore)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [apps/web/.env.example](apps/web/.env.example)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/dashboard/.env.example](examples/dashboard/.env.example)
- [examples/dashboard/app/api/generate/route.ts](examples/dashboard/app/api/generate/route.ts)
- [package.json](package.json)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)
- [turbo.json](turbo.json)

</details>



This page covers setting up a local development environment for working on the `json-render` monorepo, including prerequisites, environment configuration, workspace package management, portless local domain routing, and the development workflow.

---

## Prerequisites

The `json-render` monorepo requires the following tools installed on your system:

| Tool | Minimum Version | Purpose |
|------|----------------|---------|
| Node.js | 24 or higher | JavaScript runtime [/.node-version:1](), [package.json:55]() |
| pnpm | 11.1.3 | Workspace package manager [package.json:53]() |
| portless | Latest | Local domain routing for dev servers [package.json:15]() |
| Git | Any recent version | Source control |

### Installing pnpm

The project enforces pnpm version 11.1.3 as declared in the `packageManager` field [package.json:53](). Install it globally using npm:

```bash
npm install -g pnpm@11.1.3
```

**Sources:** [package.json:53](), [package.json:56]()

### Installing portless

The monorepo integrates [portless](https://github.com/vercel-labs/portless) to manage local development hostnames dynamically, preventing port collisions across multiple concurrent Next.js, Vite, and Svelte applications [AGENTS.md:48-52]().

Install portless globally:

```bash
npm install -g portless
```

The root `predev` script explicitly asserts that portless is installed before executing Turborepo tasks [package.json:15]().

**Sources:** [package.json:15](), [AGENTS.md:48-64]()

---

## Repository Setup

### Cloning and Workspace Installation

```bash
# Clone the repository
git clone https://github.com/vercel-labs/json-render.git
cd json-render

# Install all workspace dependencies
pnpm install
```

The `workspaces` field in `package.json` configures pnpm workspaces across `apps/*`, `examples/*`, `packages/*`, and `tests/*` [package.json:61-67]().

**Sources:** [package.json:61-67]()

---

## Environment Variables

### Web Application Configuration (`apps/web`)

The core documentation and playground web application (`apps/web`) requires specific environment variables for AI gateway integration and rate limiting. Create a `.env.local` file in `apps/web/` referencing `.env.example`:

| Variable | Purpose | Default |
|----------|---------|---------|
| `AI_GATEWAY_API_KEY` | Authentication key for Vercel AI Gateway [apps/web/.env.example:4]() | — |
| `JEV_AI_GATEWAY_API_KEY` | Dedicated AI Gateway key for experimental Jev composition [apps/web/.env.example:8]() | — |
| `AI_GATEWAY_MODEL` | Default LLM model identifier for UI generation [apps/web/.env.example:13]() | `anthropic/claude-haiku-4.5` [apps/web/.env.example:13]() |
| `KV_REST_API_URL` | Upstash Redis REST URL for rate limiting [apps/web/.env.example:17]() | — |
| `KV_REST_API_TOKEN` | Upstash Redis REST token [apps/web/.env.example:18]() | — |

**Sources:** [apps/web/.env.example:1-22]()

### Global Environment Propagation

Turborepo is configured via `globalEnv` in `turbo.json` to forward critical environment variables (such as API keys, model overrides, and rate limiter settings) to all workspace tasks and development servers [turbo.json:4]().

**Sources:** [turbo.json:1-29]()

---

## Development Servers with Portless

### Local Domain Routing

Development commands execute through Turborepo with high concurrency, launching applications via portless domain assignments [package.json:16](), [AGENTS.md:48-53]():

- **Main Web App (`apps/web`):** Resolves to `json-render.localhost:1355` [AGENTS.md:51]()
- **Example Apps (`examples/*`):** Resolves to `[name]-demo.json-render.localhost:1355` [AGENTS.md:52]()

### Development Flow Architecture

The following diagram bridges natural language development commands to their corresponding Turborepo and portless code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_START["Start Monorepo Dev Servers"] --> ROOT_DEV
        NL_ADD["Add New Example App"] --> SCR_DEV
    end

    subgraph "Code Entity Space"
        ROOT_DEV["pnpm dev"]
        TURBO_DEV["turbo run dev --concurrency 50"]
        PL_WRAP["portless [name]-demo.json-render"]
        SCR_DEV["package.json scripts.dev"]
    end

    ROOT_DEV --> TURBO_DEV
    TURBO_DEV -- "Orchestrates" --> SCR_DEV
    SCR_DEV --> PL_WRAP
```
**Sources:** [package.json:16](), [AGENTS.md:48-64]()

---

## Development Tools and Workflow

### Monorepo Tooling

| Tool | Configuration File | Purpose |
|------|-------------------|---------|
| Turborepo | `turbo.json` | Monorepo task orchestration and caching [turbo.json:1-29]() |
| Prettier | `package.json` | Automated code formatting [package.json:18]() |
| Vitest | `package.json` | Unit and integration testing suite [package.json:21-23]() |
| Husky | `package.json` | Git hooks management [package.json:25]() |

### Build Pipeline and Task Orchestration

Turborepo manages workspace task dependencies via `turbo.json`. Build tasks enforce upstream building (`^build`) so that packages like `@json-render/core` are fully compiled before dependent renderers and applications are built [turbo.json:6-10]().

```mermaid
graph TD
    subgraph "Task Orchestration (turbo.json)"
        TASK_BUILD["turbo run build"]
        TASK_LINT["turbo run lint"]
        TASK_CHECK["turbo run check-types"]
    end

    subgraph "Code Entity Space (packages/ & apps/)"
        PKG_CORE["@json-render/core"]
        PKG_REACT["@json-render/react"]
        APP_WEB["apps/web"]
    end

    TASK_BUILD -- "dependsOn ^build" --> PKG_CORE
    PKG_CORE --> PKG_REACT
    PKG_REACT --> APP_WEB
    
    TASK_CHECK -- "dependsOn ^build" --> APP_WEB
```
**Sources:** [turbo.json:1-29](), [package.json:13-20]()

### Testing, Type Safety, and Release Pipeline

- **Unit Testing:** Execute `pnpm test` to run Vitest unit tests [package.json:21]().
- **End-to-End Testing:** Run `pnpm test:e2e` to trigger E2E test suites [package.json:24]().
- **Type Checking:** Run `pnpm type-check` across packages to ensure strict type safety [AGENTS.md:68]().
- **Version Synchronization:** The script `pnpm run version:sync` synchronizes all workspace package versions with `@json-render/core` [package.json:26](), [AGENTS.md:80-88]().
- **Release Automation:** CI workflow checks version parity and publishes public packages to npm with provenance [package.json:28](), [.github/workflows/release.yml:37-59]().

**Sources:** [package.json:21-28](), [AGENTS.md:68-108](), [.github/workflows/release.yml:37-59]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This page explains the fundamental concepts that underpin the `json-render` framework. These concepts enable **Generative UI**: dynamic, AI-generated interfaces that remain predictable through strict guardrails and type-safe component catalogs.

The core architecture is divided into several specialized subsystems. For details on specific layers, refer to the child sections below:
- [Schema and Catalog System](#3.1)
- [AI Generation Pipeline](#3.2)
- [Streaming and JSONL Protocol](#3.3)
- [Component Registry](#3.4)
- [State Management](#3.5)
- [Dynamic Props and Expressions](#3.6)
- [Event System and Actions](#3.7)
- [Validation System](#3.8)
- [Visibility and Conditional Rendering](#3.9)
- [Multi-Platform Architecture](#3.10)
- [Directives and Computed Functions](#3.11)

---

## The Generative UI Lifecycle

The framework operates in a continuous loop across four distinct phases: definition, AI generation, streaming/compilation, and rendering.

```mermaid
graph LR
    subgraph "Code Entity Space"
        DS["defineSchema()"]
        DC["defineCatalog()"]
        DR["defineRegistry()"]
    end

    subgraph "Natural Language Space"
        CP["Component Descriptions"]
        AP["Action Descriptions"]
    end

    DS --> DC
    DC -->|"provides types to"| DR
    CP -->|"stored in"| DC
    AP -->|"stored in"| DC
    DC -->|"generates"| SP["System Prompt"]
```
**Sources:** [packages/core/src/schema.ts:1-210]()

### 1. Definition Phase
Developers define the structural grammar using `defineSchema` [packages/core/src/schema.ts:193]() and component vocabularies via `defineCatalog` [packages/core/src/schema.ts:210](). Renderer-specific registries map these abstractions to platform-native implementations.

### 2. AI Generation Phase
Catalogs expose prompt generators (`catalog.prompt()`) that feed LLMs structural constraints and TypeScript-like prop definitions. User requests are merged via `buildUserPrompt` [packages/core/src/prompt.ts:98]() alongside selected edit modes [packages/core/src/edit-modes.ts:222]().

### 3. Streaming & Compilation Phase
Model responses are parsed as streams of RFC 6902 JSON Patches or YAML blocks using `createSpecStreamCompiler` [packages/core/src/index.ts:54]() or transport transformers like `pipeJsonRender` [packages/core/src/index.ts:59]().

### 4. Rendering Phase
Renderers traverse the compiled `Spec` [packages/core/src/index.ts:10](), resolve `PropExpression` types [packages/core/src/index.ts:82](), evaluate `VisibilityCondition` rules [packages/core/src/index.ts:11](), and execute bound actions.

```mermaid
graph TD
    subgraph "Code Entity Space"
        Spec["Spec Object"]
        Store["StateStore"]
        RDR["Renderer Component"]
        RE["resolveElementProps()"]
        EV["evaluateVisibility()"]
    end

    Spec -->|"defines structure"| RDR
    Store -->|"provides data to"| RE
    Store -->|"triggers"| EV
    RE -->|"injects props into"| Comp["Platform Component"]
    EV -->|"toggles"| Comp
```
**Sources:** [packages/core/src/index.ts:8-19](), [packages/core/src/index.ts:88-92]()

---

## Core Data Structures

### The Spec
The `Spec` [packages/core/src/index.ts:10]() is the serialized representation of the UI tree, using a flat map structure to optimize incremental updates via JSON Pointers.

| Property | Type | Description |
| :--- | :--- | :--- |
| `root` | `string` | The ID of the top-level element. |
| `elements` | `Record<string, FlatElement>` | Map of all UI components by their unique ID. |
| `state` | `Record<string, unknown>` | Optional initial data model for the UI session. |

**Sources:** [packages/core/src/index.ts:8-10]()

---

## Architectural Subsystems

### 3.1 Schema and Catalog System
The schema builder (`defineSchema`) and catalog factory (`defineCatalog`) establish the structural contract between the LLM and the renderer. Using Zod schemas, developers define strict runtime validation rules and auto-generate prompt documentation. For details, see [Schema and Catalog System](#3.1).

**Sources:** [packages/core/src/schema.ts:1-210]()

### 3.2 AI Generation Pipeline
The pipeline manages the flow from `catalog.prompt()` generation to LLM provider execution, supporting both standalone JSONL generation and conversational inline modes. For details, see [AI Generation Pipeline](#3.2).

**Sources:** [packages/core/src/schema.ts:195-210]()

### 3.3 Streaming and JSONL Protocol
Real-time rendering is driven by RFC 6902 JSON Patches sent over incremental streams. Utilities like `createSpecStreamCompiler` and `pipeJsonRender` handle progressive spec reconstruction. For details, see [Streaming and JSONL Protocol](#3.3).

**Sources:** [packages/core/src/index.ts:48-62]()

### 3.4 Component Registry
Registries map abstract string component types defined in catalogs to concrete platform implementations, ensuring type safety and modular architecture. For details, see [Component Registry](#3.4).

**Sources:** [packages/core/src/index.ts:195-210]()

### 3.5 State Management
State is managed path-wise using RFC 6901 JSON Pointers. The `StateStore` interface abstracts state operations, allowing seamless integration with external stores like Redux, Zustand, Jotai, or XState. For details, see [State Management](#3.5).

**Sources:** [packages/core/src/index.ts:18-19]()

### 3.6 Dynamic Props and Expressions
Props can evaluate expressions dynamically at runtime, including state references (`$state`), list iteration scopes (`$item`, `$index`), computed functions (`$computed`), and template strings (`$template`). For details, see [Dynamic Props and Expressions](#3.6).

**Sources:** [packages/core/src/index.ts:81-92]()

### 3.7 Event System and Actions
Actions handle component interactions through an event emission pattern (`on` / `emit`). Built-in actions manage state mutations, while custom actions execute application logic and support cascading watchers. For details, see [Event System and Actions](#3.7).

**Sources:** [packages/core/src/index.ts:104-150]()

### 3.8 Validation System
Form elements support declarative validation via field registration, custom validation functions, and validation timing triggers (`validateOn`), orchestrated by `ValidationProvider`. For details, see [Validation System](#3.8).

**Sources:** [packages/core/src/index.ts:152-171]()

### 3.9 Visibility and Conditional Rendering
UI elements can be conditionally displayed using structured visibility conditions supporting comparison operators (`eq`, `neq`, `gt`, etc.) and logical combinators evaluated by `VisibilityProvider`. For details, see [Visibility and Conditional Rendering](#3.9).

**Sources:** [packages/core/src/index.ts:11-17](), [packages/core/src/index.ts:68-78]()

### 3.10 Multi-Platform Architecture
Because specs are pure JSON, the exact same generated interface can target web browsers, mobile devices via React Native, PDF documents, emails, terminal apps, or 3D environments. For details, see [Multi-Platform Architecture](#3.10).

**Sources:** [packages/core/src/index.ts:8-10]()

### 3.11 Directives and Computed Functions
The `@json-render/directives` package provides built-in utilities (formatting, math, string manipulation, and internationalization) that plug directly into `$computed` expression handlers. For details, see [Directives and Computed Functions](#3.11).

**Sources:** [packages/core/src/index.ts:94-101]()

---

# Page: Schema and Catalog System

# Schema and Catalog System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



The Schema and Catalog System serves as the type-safe foundation for generative UI in `json-render`. It establishes a declarative contract between AI generation models and UI renderers. Through schema definitions (`defineSchema`), schema building primitives (`SchemaBuilder`), catalog creation (`defineCatalog`), and deep Zod-based type inference, the system ensures that AI-generated specs conform strictly to expected component props, actions, and tree structures.

**Scope:** This page details schema composition, catalog instantiation, component and action prop validation via Zod, type inference helpers, prompt generation logic, and structured JSON Schema export for LLM guardrails.

---

## Architecture Overview

The architecture decouples the structural grammar of specs (`Schema`) from the component vocabulary (`Catalog`), enabling platform-agnostic UI generation across React, Vue, React Native, and server environments.

Title: "Schema and Catalog Architecture"
```mermaid
graph TB
    subgraph "SchemaLayer"
        defineSchema["defineSchema()"]
        SchemaBuilder["SchemaBuilder"]
        Schema["Schema<TDef>"]
    end
    
    subgraph "CatalogLayer"
        defineCatalog["defineCatalog()"]
        ComponentDefs["ComponentDefs<br/>(Zod schemas)"]
        ActionDefs["ActionDefs"]
        Catalog["Catalog<TDef, TCatalog>"]
    end
    
    subgraph "RuntimeOperations"
        prompt["catalog.prompt()"]
        jsonSchema["catalog.jsonSchema()"]
        validate["catalog.validate()"]
        zodSchema["catalog.zodSchema()"]
    end
    
    subgraph "TypeInference"
        InferSpec["InferSpec<TDef, TCatalog>"]
        InferComponents["InferCatalogComponents<C>"]
        InferActions["InferCatalogActions<C>"]
        InferProps["InferComponentProps<C, K>"]
    end
    
    defineSchema --> SchemaBuilder
    SchemaBuilder --> Schema
    Schema --> defineCatalog
    ComponentDefs --> defineCatalog
    ActionDefs --> defineCatalog
    defineCatalog --> Catalog
    
    Catalog --> prompt
    Catalog --> jsonSchema
    Catalog --> validate
    Catalog --> zodSchema
    
    Catalog -.->|TypeScript| InferSpec
    Catalog -.->|TypeScript| InferComponents
    Catalog -.->|TypeScript| InferActions
    Catalog -.->|TypeScript| InferProps
```

Sources:
- [packages/core/src/schema.ts:9-105]()
- [packages/core/src/index.ts:180-207]()

---

## Schema Definition (`defineSchema` and `SchemaBuilder`)

A schema defines the structural grammar of a spec (how nodes, elements, state, and routes are arranged) and specifies what catalog entries are required. 

The `SchemaBuilder` interface provides fluent builder primitives [packages/core/src/schema.ts:9-38]():

| Method | Description | Return Type |
|--------|-------------|-------------|
| `string()` | Primitive string type | `SchemaType<"string">` |
| `number()` | Primitive number type | `SchemaType<"number">` |
| `boolean()` | Primitive boolean type | `SchemaType<"boolean">` |
| `array(item)` | Typed array | `SchemaType<"array", T>` |
| `object(shape)` | Object with fixed shape | `SchemaType<"object", T>` |
| `record(value)` | Dictionary/map with uniform value type | `SchemaType<"record", T>` |
| `any()` | Unconstrained type | `SchemaType<"any">` |
| `zod()` | Placeholder for user-provided Zod schema | `SchemaType<"zod">` |
| `ref(path)` | Reference to a catalog key (e.g. `'catalog.components'`) | `SchemaType<"ref", string>` |
| `propsOf(path)` | Extracts props shape from a catalog reference | `SchemaType<"propsOf", string>` |
| `map(entryShape)` | Named entries map with shared shape | `SchemaType<"map", T>` |
| `optional()` | Optional modifier flag | `{ optional: true }` |

Schemas are instantiated using `defineSchema`, which accepts a callback receiving the `SchemaBuilder` and returning a `SchemaDefinition` containing `spec` and `catalog` descriptors [packages/core/src/schema.ts:52-60]().

Sources:
- [packages/core/src/schema.ts:9-60]()
- [packages/core/src/schema.test.ts:9-32]()

---

## Catalog Creation (`defineCatalog`)

The `Catalog` acts as the vocabulary provider and the contract between the AI generation pipeline and the renderer implementation. 

`defineCatalog` binds concrete Zod schemas, descriptions, slots, and actions to a `Schema` instance, returning a `Catalog` object equipped with validation, serialization, and prompt generation utilities [packages/core/src/schema.ts:83-105]().

Title: "Catalog Definition Flow"
```mermaid
graph LR
    Schema["defineSchema() Output"]
    CatalogData["Catalog Definitions<br/>(Components + Actions)"]
    defineCatalog["defineCatalog()"]
    CatalogInstance["Catalog Object"]
    
    Schema --> defineCatalog
    CatalogData --> defineCatalog
    defineCatalog --> CatalogInstance
    
    CatalogInstance --> prompt["catalog.prompt()"]
    CatalogInstance --> validate["catalog.validate()"]
```

Sources:
- [packages/core/src/schema.ts:83-105]()
- [packages/core/src/schema.test.ts:85-108]()

---

## Type Inference

The system leverages advanced conditional types to infer runtime TypeScript types directly from catalog component prop definitions and schema structures.

| Helper | Code Representation | Description |
|--------|---------------------|-------------|
| `InferSpec` | `InferSpec<TDef, TCatalog>` | Infers the complete `Spec` type [packages/core/src/schema.ts:332-353]() |
| `InferCatalogComponents` | `InferCatalogComponents<C>` | Infers the map of components [packages/core/src/schema.ts:355-361]() |
| `InferComponentProps` | `InferComponentProps<C, K>` | Infers prop types for component key `K` [packages/core/src/schema.ts:363-370]() |
| `InferActionParams` | `InferActionParams<C, K>` | Infers parameter types for action `K` [packages/core/src/schema.ts:372-379]() |

Sources:
- [packages/core/src/schema.ts:232-379]()
- [packages/core/src/index.ts:199-205]()

---

## Prompt Generation and Natural Language Mapping

The method `catalog.prompt()` introspects component Zod schemas via `formatZodType` to construct system prompts that guide LLMs on available components, props, slots, and rules [packages/core/src/schema.ts:96]().

Title: "NaturalLanguageToCodeEntityPromptMapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        P1["AVAILABLE COMPONENTS Section"]
        P2["AVAILABLE ACTIONS Section"]
        P3["RULES Section"]
    end
    
    subgraph "CodeEntitySpace"
        C1["catalog.prompt()"]
        C2["formatZodType()"]
        C3["SchemaDefinition.catalog"]
    end
    
    C1 --> P1
    C1 --> P2
    C1 --> P3
    C3 -.->|defines structure for| C1
    C2 -.->|transforms Zod to| P1
```

Sources:
- [packages/core/src/schema.ts:132-208]()
- [packages/core/src/schema.ts:590-789]()
- [packages/yaml/src/prompt.ts:33-139]()

---

## Validation, Zod, and JSON Schema

Catalogs provide runtime validation and JSON Schema export capabilities to ensure that generated specs adhere strictly to constraints.

- `catalog.validate(spec)`: Performs deep validation against the inferred spec schema and returns a `SpecValidationResult` [packages/core/src/schema.ts:100]().
- `catalog.zodSchema()`: Compiles the full spec structure into a reusable Zod validator [packages/core/src/schema.ts:102]().
- `catalog.jsonSchema(options)`: Exports a JSON Schema representation [packages/core/src/schema.ts:98](). When `strict: true` is provided via `JsonSchemaOptions`, it configures `additionalProperties: false` and forces required property compliance for LLM Structured Output APIs [packages/core/src/schema.ts:110-127]().

Title: "NaturalLanguageToCodeEntitySchemaMapping"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL1["LLM Structured Output API"]
        NL2["Strict JSON Schema Guardrails"]
    end
    
    subgraph "CodeEntitySpace"
        CE1["catalog.jsonSchema()"]
        CE2["JsonSchemaOptions.strict"]
        CE3["catalog.validate()"]
    end
    
    NL1 -.->|enforced by| CE1
    NL2 -.->|configured via| CE2
    CE3 -.->|runtime fallback check| NL2
```

Sources:
- [packages/core/src/schema.ts:97-127]()
- [packages/core/src/schema.ts:937-1175]()
- [packages/core/src/schema.test.ts:484-575]()

---

# Page: AI Generation Pipeline

# AI Generation Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [packages/core/src/prompt.ts](packages/core/src/prompt.ts)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)

</details>



This document details the complete flow from `catalog.prompt()` to LLM generation to spec rendering. It covers system prompt generation, user prompt construction, and how the `json-render` framework constrains LLM output to produce valid, type-safe UI specifications across both standalone and inline modes.

## Pipeline Overview & Data Flow

The AI generation pipeline transforms natural language prompts into structured UI specifications through a multi-stage process. The core of this pipeline is the **Catalog**, which serves as the bridge between high-level UI components and the LLM's understanding of how to compose them.

1. **System Prompt Generation**: The `Catalog` instance generates a comprehensive system prompt containing all available components, their schemas, actions, and constraints using `catalog.prompt()` [packages/core/src/schema.ts:82-104]().
2. **User Prompt Construction**: The user's request is formatted with optional context (current spec, runtime state, edit modes) using `buildUserPrompt()` [packages/core/src/prompt.ts:45-98]().
3. **LLM Invocation**: An LLM (e.g., via Vercel AI SDK `streamText` in [apps/web/app/api/generate/route.ts:111-125]()) generates JSONL patches or YAML blocks constrained by the system prompt.
4. **Stream Processing**: The output stream is parsed line-by-line and progressively applied to build or update the final `Spec` tree [packages/core/src/index.ts:45-59](), [packages/react/src/hooks.ts:167-204]().

### Pipeline Data Flow

The following diagram bridges natural language requirements to the specific code entities responsible for processing them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["User Request (Natural Language)"]
        Context["Runtime Context (State/Spec)"]
    end

    subgraph "CodeEntitySpace"
        CatalogObj["Catalog (packages/core/src/schema.ts)"]
        SchemaObj["SchemaBuilder & Zod (packages/core/src/schema.ts)"]
        BuildUserPrompt["buildUserPrompt (packages/core/src/prompt.ts)"]
        EditModes["buildEditUserPrompt (packages/core/src/edit-modes.ts)"]
    end

    subgraph "LLMInteraction"
        SystemPrompt["System Prompt Generated via catalog.prompt()"]
        UserPrompt["User Prompt Constructed via buildUserPrompt()"]
        LLM["LLM streamText (apps/web/app/api/generate/route.ts)"]
    end

    CatalogObj -->|catalog.prompt| SystemPrompt
    SchemaObj --> CatalogObj
    UserReq --> BuildUserPrompt
    Context --> BuildUserPrompt
    BuildUserPrompt -->|Refinement| EditModes
    BuildUserPrompt --> UserPrompt
    SystemPrompt --> LLM
    UserPrompt --> LLM
    LLM -->|Stream| Output["JSONL Patches / YAML Spec"]
```

Sources: [packages/core/src/schema.ts:82-104](), [packages/core/src/prompt.ts:45-98](), [packages/core/src/edit-modes.ts:1-250](), [apps/web/app/api/generate/route.ts:111-125]()

---

## Generation Modes: Standalone vs. Inline

The pipeline supports two primary interaction patterns: **Standalone** and **Inline**. These modes determine how the LLM formats its response and how the system prompt instructs the model via `PromptOptions`.

| Mode | System Prompt Instruction | Client Processing | Use Case |
| :--- | :--- | :--- | :--- |
| **Standalone** | Output ONLY JSONL patches (no prose). | `useUIStream` / `createSpecStreamCompiler` | Builders, Dashboards [apps/web/app/(main)/docs/ai-sdk/page.mdx:226-227]() |
| **Inline** | Respond conversationally, then output JSONL patches. | `pipeJsonRender` / `useJsonRenderMessage` | Chatbots, Copilots [apps/web/app/(main)/docs/ai-sdk/page.mdx:228-229]() |

### Standalone Mode
The default mode. It instructs the LLM that the entire response is a UI specification without any markdown wrappers or conversational filler [apps/web/app/(main)/docs/generation-modes/page.mdx:12-16](). The LLM outputs one patch per line [apps/web/app/(main)/docs/generation-modes/page.mdx:67-75]().

### Inline Mode
Instructs the AI to provide conversational text first, followed by JSONL patches on their own lines [apps/web/app/(main)/docs/ai-sdk/page.mdx:185-192](). Text-only replies are fully permitted when no UI generation is required [apps/web/app/(main)/docs/generation-modes/page.mdx:77-80]().

#### Diagram: Standalone vs. Inline Generation Modes
```mermaid
graph LR
    subgraph "StandaloneMode"
        UserPromptStandalone["User Prompt: 'Create a login form'"]
        LLMOutputStandalone["LLM Output: JSONL patches only"]
        RenderedUIStandalone["Rendered UI: Login Form"]

        UserPromptStandalone --> LLMOutputStandalone
        LLMOutputStandalone --> RenderedUIStandalone
    end

    subgraph "InlineMode"
        UserPromptInline["User Prompt: 'Show me my schedule'"]
        LLMOutputInline["LLM Output: 'Here's what you've got:' + JSONL patches"]
        RenderedUIInline["Rendered UI: Conversational text + Schedule UI"]

        UserPromptInline --> LLMOutputInline
        LLMOutputInline --> RenderedUIInline
    end
```

Sources: [apps/web/app/(main)/docs/ai-sdk/page.mdx:14-229](), [apps/web/app/(main)/docs/generation-modes/page.mdx:12-218]()

---

## System Prompt Generation

The system prompt is generated via `catalog.prompt(options)` [packages/core/src/schema.ts:82-104]() or `yamlPrompt()` for YAML-based catalogs [apps/web/app/api/generate/route.ts:33-40](). It defines the schema components and runtime actions available to the model.

### Key Sections of the System Prompt
- **Available Components**: A structured list of component names, descriptions, and Zod-derived prop definitions [packages/core/src/schema.ts:170-175]().
- **Available Actions**: Lists custom actions and built-in routines like `setState`, `pushState`, and `removeState` [examples/svelte-chat/src/lib/agent.ts:53-57]().
- **Output Format Rules**: Instructions on formatting patches (RFC 6902 JSON Patch or YAML spec blocks) [packages/core/src/prompt.ts:87-95]().
- **Custom Rules**: Appended guidelines (such as `PLAYGROUND_RULES` in [apps/web/app/api/generate/route.ts:17-28]()) to enforce layout conventions, styling restrictions, or component nesting limits.

Sources: [packages/core/src/schema.ts:82-184](), [apps/web/app/api/generate/route.ts:17-45](), [examples/svelte-chat/src/lib/agent.ts:13-74]()

---

## User Prompt Construction

User prompts are dynamically generated using `buildUserPrompt()` [packages/core/src/prompt.ts:45-98](). This utility handles prompt length truncation, state context injection, and edit mode composition.

### Fresh Generation vs. Refinement
- **Fresh Generation**: When `currentSpec` is absent, the function formats the raw user text and appends rules instructing the LLM to output `/root` first followed by interleaved `/elements` and `/state` patches [packages/core/src/prompt.ts:80-97]().
- **Refinement (Edit Mode)**: When `currentSpec` is provided, it delegates to `buildEditUserPrompt()` to format the existing spec tree and offer diff/patch capabilities [packages/core/src/prompt.ts:63-70]().

### The `buildUserPrompt` Flow

```mermaid
graph LR
    Input["User Options (UserPromptOptions)"]
    CheckSpec{"isNonEmptySpec?"}
    Fresh["Fresh Generation Logic"]
    Edit["buildEditUserPrompt (packages/core/src/edit-modes.ts)"]
    State["Append AVAILABLE STATE"]
    Final["Final User Prompt String"]

    Input --> CheckSpec
    CheckSpec -- No --> Fresh
    CheckSpec -- Yes --> Edit
    Fresh --> State
    Edit --> State
    State --> Final
```

Sources: [packages/core/src/prompt.ts:45-98](), [packages/core/src/edit-modes.ts:1-250]()

---

## Streaming and Compilation Pipeline

The pipeline integrates with streaming model providers (such as the Vercel AI SDK `streamText` [apps/web/app/api/generate/route.ts:111-125]()) to ingest chunked text and compile it into a reactive spec tree using hook utilities like `useUIStream` [packages/react/src/hooks.ts:241-300]().

### Pipeline Processing Sequence

```mermaid
sequenceDiagram
    participant LLM as "LLM Output (JSONL) [apps/web/app/api/generate/route.ts]"
    participant Compiler as "createSpecStreamCompiler / applyPatch [packages/react/src/hooks.ts]"
    participant Spec as "Spec Object [packages/core/src/types.ts]"
    participant Renderer as "Renderer Component [packages/react/src/renderer.tsx]"

    LLM->>Compiler: "Line: {\"op\":\"add\",\"path\":\"/root\",\"value\":\"r1\"}"
    Compiler->>Spec: "applyPatch / setSpecValue"
    Spec->>Renderer: "Initial Render (Loading state)"
    LLM->>Compiler: "Line: {\"op\":\"add\",\"path\":\"/elements/r1\",\"value\":{...}}"
    Compiler->>Spec: "applyPatch / setSpecValue"
    Spec->>Renderer: "Progressive Update (UI Element Visible)"
```

Sources: [apps/web/app/api/generate/route.ts:111-156](), [packages/react/src/hooks.ts:167-204](), [packages/core/src/types.ts:1-100]()

---

# Page: Streaming and JSONL Protocol

# Streaming and JSONL Protocol

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



The purpose of this page is to explain the **SpecStream** protocol, the core mechanism for progressive Generative UI in `json-render`. It details how RFC 6902 JSON Patches stream and incrementally build UI specifications, the differences between standalone and inline generation modes, and the streaming utilities provided for server and client integration, including the YAML wire format alternative.

---

## Protocol Overview

The SpecStream protocol defines a line-delimited JSON format (JSONL) where each line contains an RFC 6902 JSON Patch operation. This allows LLMs to stream UI specifications incrementally, with each patch operation adding or modifying elements, state, or structure.

### JSONL Format
Each line in the stream is a complete JSON object representing a single patch operation:

```json
{"op":"add","path":"/root","value":"card-1"}
{"op":"add","path":"/elements/card-1","value":{"type":"Card","props":{"title":"Hello"},"children":[]}}
{"op":"add","path":"/state/count","value":0}
```

The stream is processed line-by-line, with each patch applied sequentially to build the final `Spec` object.

Sources: [packages/core/src/index.ts:48-51](), [packages/core/src/types.ts:172-180]()

---

## RFC 6902 JSON Patch Operations

The protocol implements a subset of RFC 6902 with support for core operations required to build a UI tree:

| Operation | Description | Example |
|-----------|-------------|---------|
| `add` | Add or replace a value at a path | `{"op":"add","path":"/root","value":"el-1"}` |
| `replace` | Replace an existing value | `{"op":"replace","path":"/elements/el-1/props/title","value":"New Title"}` |
| `remove` | Remove a value at a path | `{"op":"remove","path":"/elements/el-2"}` |

All paths use JSON Pointer notation (RFC 6901). The implementation handles deep path creation for `add` operations and array index manipulation via `applySpecStreamPatch`.

Sources: [packages/core/src/index.ts:48-51](), [packages/core/src/types.ts:21-23](), [packages/core/CHANGELOG.md:181-183]()

---

## Core Architecture and Processing

### Diagram: SpecStream Processing Components
This diagram bridges the natural language concept of streaming patches to the actual code entities responsible for compilation and patch application in `@json-render/core`.

```mermaid
graph TB
    subgraph NaturalLanguage[""Natural Language Processing Space""]
        StreamInput[""Raw Stream Line""]
        StateTracker[""Incremental Spec State""]
    end

    subgraph CodeSpace[""Code Entity Space (@json-render/core)""]
        Parse["parseSpecStreamLine"]
        Apply["applySpecStreamPatch"]
        CompilerFactory["createSpecStreamCompiler"]
        Transform["createJsonRenderTransform"]
        Pipe["pipeJsonRender"]
    end

    StreamInput --> Parse
    Parse --> Apply
    Apply --> StateTracker
    CompilerFactory --> StateTracker
    Pipe --> Transform
    Transform --> Parse
```

Sources: [packages/core/src/index.ts:48-61](), [packages/core/src/types.ts:24-26](), [packages/core/CHANGELOG.md:66-70]()

### Key Functions and Classes

- **`createSpecStreamCompiler`**: Creates a stateful instance that maintains a persistent `Spec` object. It provides methods to feed lines one-by-one as they arrive from the network [packages/core/src/index.ts:54-54]().
- **`applySpecStreamPatch`**: The underlying engine that mutates a `Spec` based on a `SpecStreamLine`. It ensures that adding elements to `/elements/` or state to `/state/` is handled correctly according to RFC 6902 [packages/core/src/index.ts:50-50]().
- **`createJsonRenderTransform`**: A `TransformStream` that parses a raw text stream and identifies lines starting with `{"op":`, separating conversational text from UI patches [packages/core/src/index.ts:58-58]().
- **`pipeJsonRender`**: A high-level utility for piping an AI stream through the transform to extract GenUI patches into Vercel AI SDK data parts [packages/core/src/index.ts:59-59]().

Sources: [packages/core/src/index.ts:48-61](), [packages/core/CHANGELOG.md:181-183]()

---

## Generation Modes

The system supports two primary streaming modes, which change the LLM's system prompt and the expected stream structure.

### 1. Standalone Mode
In **Standalone Mode** (formerly "generate"), the AI outputs **only JSONL patches**. No prose or markdown is allowed. This is ideal for builders where the UI is the entire response.

- **System Prompt**: Generated via `catalog.prompt({ mode: "standalone" })`.
- **Behavior**: LLM is instructed to output only raw JSONL lines.

### 2. Inline Mode
In **Inline Mode** (formerly "chat"), the AI responds **conversationally first**, then outputs JSONL patches on their own lines. This is ideal for chatbots where the UI is an enhancement to a message.

- **System Prompt**: Generated via `catalog.prompt({ mode: "inline" })`.
- **Behavior**: LLM interleaves text with JSONL; `pipeJsonRender` is used to separate them.

Sources: [packages/core/CHANGELOG.md:66-70](), [packages/core/CHANGELOG.md:148-154]()

---

## AI SDK Integration

### Diagram: Inline Mode Data Flow
This sequence diagram bridges the conceptual message flow from the generative model through server transformations to client rendering hooks (`useJsonRenderMessage` / `useChatUI`).

```mermaid
sequenceDiagram
    participant LLM as "LLM (streamText)"
    participant Pipe as "pipeJsonRender (Server)"
    participant SDK as "Vercel AI SDK"
    participant Hook as "useJsonRenderMessage (Client)"

    LLM->>Pipe: "Sure! Here is your UI:\n{\"op\":\"add\", ...}"
    Note over Pipe: Detects JSONL lines via createJsonRenderTransform
    Pipe->>SDK: Text Part: "Sure! Here is your UI:"
    Pipe->>SDK: Data Part: SPEC_DATA_PART { type: "data-spec", patch: {...} }
    SDK->>Hook: message.parts[]
    Hook->>Hook: createMixedStreamParser(parts)
    Hook-->>Hook: returns { spec, text }
```

Sources: [packages/core/src/index.ts:56-61](), [packages/core/CHANGELOG.md:152-166]()

### Server-Side: `pipeJsonRender`
Used in Next.js Route Handlers to transform a raw text stream into a structured stream of `text` and `data-spec` parts compatible with the Vercel AI SDK. It utilizes `SPEC_DATA_PART` constants to tag outgoing data [packages/core/src/index.ts:59-61]().

Sources: [packages/core/src/index.ts:56-61](), [packages/core/CHANGELOG.md:152-153]()

### Client-Side: `useJsonRenderMessage`
A React hook (provided in `@json-render/react`) that extracts patches from AI SDK message parts and maintains a compiled `Spec`. It relies on `createMixedStreamParser` under the hood to handle part aggregation [packages/core/src/index.ts:56-56]().

Sources: [packages/react/CHANGELOG.md:163-165](), [packages/core/src/index.ts:56-56]()

---

## YAML Alternative

As of version 0.14.0, `@json-render/yaml` provides a YAML-based alternative to the JSONL SpecStream. This format uses YAML code fences (e.g., `yaml-spec`, `yaml-patch`) and is often more token-efficient for LLMs.

- **`pipeYamlRender`**: Drop-in alternative to `pipeJsonRender` for YAML streams [packages/core/CHANGELOG.md:41-41]().
- **`yamlPrompt`**: Generates system prompts tailored for YAML output [packages/yaml/src/prompt.ts:9-21]().

Sources: [packages/core/CHANGELOG.md:38-42](), [packages/yaml/src/prompt.ts:1-25]()

---

## Summary of Key Entities

| Code Entity | Location | Role |
| :--- | :--- | :--- |
| `SpecStreamLine` | [packages/core/src/types.ts:25-25]() | Interface for a single RFC 6902 operation. |
| `createSpecStreamCompiler` | [packages/core/src/index.ts:54-54]() | Factory for stateful incremental compilation. |
| `pipeJsonRender` | [packages/core/src/index.ts:59-59]() | Server-side transform to separate text from JSONL. |
| `createJsonRenderTransform` | [packages/core/src/index.ts:58-58]() | Low-level TransformStream for custom pipelines. |
| `SPEC_DATA_PART` | [packages/core/src/index.ts:60-60]() | Constant for identifying GenUI data parts in AI SDK streams. |
| `applySpecStreamPatch` | [packages/core/src/index.ts:50-50]() | Low-level function to apply a patch to a Spec object. |

Sources: [packages/core/src/index.ts:48-61](), [packages/core/src/types.ts:25-33](), [packages/core/CHANGELOG.md:152-166]()

---

# Page: Component Registry

# Component Registry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/render/catalog.ts](apps/web/lib/render/catalog.ts)
- [apps/web/lib/render/registry.tsx](apps/web/lib/render/registry.tsx)
- [packages/core/src/props.test.ts](packages/core/src/props.test.ts)
- [packages/core/src/props.ts](packages/core/src/props.ts)
- [packages/core/src/spec-validator.test.ts](packages/core/src/spec-validator.test.ts)
- [packages/core/src/spec-validator.ts](packages/core/src/spec-validator.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/renderer.tsx](packages/react/src/renderer.tsx)
- [packages/react/src/schema.ts](packages/react/src/schema.ts)
- [skills/react/SKILL.md](skills/react/SKILL.md)

</details>



The Component Registry provides type-safe mappings from abstract catalog component definitions to concrete platform-specific implementations. It bridges the vocabulary defined in a catalog (created via `defineCatalog`) to renderable UI components across different target environments (React, Vue, Svelte, Solid, etc.). The registry system ensures implementations receive correctly typed props derived from the catalog's Zod schemas and standardizes the component execution contract through the component props interface.

Sources: [packages/react/src/renderer.tsx:60-90](), [packages/react/README.md:57-86]()

---

## Catalog and Registry Separation

A core architectural principle of `json-render` is the strict separation between the **Catalog** and the **Registry**:

- **The Catalog**: A server-safe, platform-agnostic definition of the UI grammar and vocabulary. It contains component names, prop schemas (via Zod), named slots, and AI generation hints. It can be safely imported into server-side AI pipelines to build system prompts and validate wire formats without pulling in UI libraries or client-side dependencies.
- **The Registry**: A client-side mapping that binds catalog component names to actual framework implementations (e.g., React components, Vue render functions). 

### Natural Language Space to Code Entity Space: Architecture Mapping

The following diagram illustrates how conceptual requirements map directly to core code entities in the codebase, bridging natural language specifications to concrete registry structures.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Contract["Component Schema Contract"]
        PlatformImpl["Platform-Specific UI Implementation"]
        ActionLogic["Action Handlers & Bindings"]
    end
    
    subgraph "Code Entity Space"
        CatalogDef["defineCatalog()"]
        RegistryDef["defineRegistry()"]
        ComponentMap["ComponentRegistry / ComponentRenderer"]
        ActionProv["ActionProvider / Handlers"]
    end
    
    Contract -.-> CatalogDef
    PlatformImpl -.-> ComponentMap
    ActionLogic -.-> ActionProv
    
    CatalogDef -- "Infer types for" --> RegistryDef
    ComponentMap -- "Registered in" --> RegistryDef
    
    RegistryDef -- "Produces" --> Output["{ registry, handlers, executeAction }"]
```

**Catalog vs Registry Architecture**  
Sources: [packages/react/src/renderer.tsx:83-91](), [packages/react/README.md:57-86]()

---

## The `defineRegistry` Function

The `defineRegistry` function is the primary mechanism for constructing type-safe component registries. It accepts a catalog instance and a component implementation map, performing compile-time type inference to ensure that props passed to each component match the Zod definitions in the catalog.

### Signature and Return Values

When invoked, `defineRegistry` inspects the catalog's component definitions and returns an object containing:
- **`registry`**: A dictionary mapping component names to framework-specific render functions (`ComponentRegistry`), defined in [packages/react/src/renderer.tsx:90]().
- **`handlers`**: Optional action bindings when the catalog declares executable actions.
- **`executeAction`**: An imperative utility for dispatching actions outside normal event flows.

### Implementation Example

```tsx
import { defineRegistry, useBoundProp } from "@json-render/react";
import { catalog } from "./catalog";

export const { registry } = defineRegistry(catalog, {
  components: {
    Card: ({ props, children }) => (
      <div className="card">
        <h3>{props.title}</h3>
        {props.description && <p>{props.description}</p>}
        {children}
      </div>
    ),
    Button: ({ props, emit }) => (
      <button onClick={() => emit("press")}>{props.label}</button>
    ),
  },
});
```

Sources: [packages/react/src/renderer.tsx:83-91](), [packages/react/README.md:57-86]()

---

## Component Render Props (`ComponentRenderProps`)

Every component registered in the registry receives a standardized set of props encapsulated by `ComponentRenderProps` [packages/react/src/renderer.tsx:60-78](). This ensures consistent behavior across custom components, layout containers, and form controls.

| Property | Type | Description |
|----------|------|-------------|
| `element` | `UIElement<string, P>` | The raw element definition from the spec, containing its type, props, and structural flags [packages/react/src/renderer.tsx:62](). |
| `children` | `ReactNode` | Rendered child elements corresponding to the default slot or `children` array [packages/react/src/renderer.tsx:64](). |
| `slots` | `Record<string, ReactNode>` | Named slots mapped to rendered child element trees (e.g., `slots.header`, `slots.footer`) [packages/react/src/renderer.tsx:65](). |
| `emit` | `(event: string) => void` | Fires a named event (e.g., `"press"`, `"change"`), which the renderer resolves to action bindings defined on the element [packages/react/src/renderer.tsx:67](). |
| `on` | `(event: string) => EventHandle` | Returns an event handle with metadata, such as `shouldPreventDefault`, enabling fine-grained event interception [packages/react/src/renderer.tsx:69](). |
| `bindings` | `Record<string, string>` | Maps prop names to absolute state paths when two-way binding expressions (`$bindState`, `$bindItem`) are utilized [packages/react/src/renderer.tsx:75](). |
| `loading` | `boolean` | Indicates whether the parent renderer is currently in a streaming or loading state [packages/react/src/renderer.tsx:77](). |

### Event Handling with `on()` and `emit()`

Components can use `emit` for simple fire-and-forget event triggers or `on()` when they need access to action binding metadata (such as checking `shouldPreventDefault` before calling native DOM event handlers).

```tsx
Link: ({ props, on }) => {
  const linkEvent = on("click");
  return (
    <a 
      href={props.href} 
      onClick={(e) => {
        if (linkEvent.shouldPreventDefault) {
          e.preventDefault();
        }
        linkEvent.emit();
      }}
    >
      {props.label}
    </a>
  );
}
```

Sources: [packages/react/src/renderer.tsx:60-78](), [packages/react/README.md:180-188]()

---

## Two-Way Data Binding and `useBoundProp`

For interactive form elements and inputs, the component registry interacts with the state store via two-way binding expressions (`{ $bindState: "/path" }` or `{ $bindItem: "field" }`). 

When an element prop uses a binding expression:
1. The renderer resolves the current value from the state store and populates the prop.
2. The renderer supplies the absolute state path inside the `bindings` record passed to `ComponentRenderProps`.

### The `useBoundProp` Hook

The `@json-render/react` package provides the `useBoundProp` hook to streamline synchronization between local component state and global JSON Pointer paths.

```tsx
Input: ({ props, bindings }) => {
  const [value, setValue] = useBoundProp(props.value, bindings?.value);
  return (
    <label>
      {props.label}
      <input
        placeholder={props.placeholder ?? ""}
        value={value ?? ""}
        onChange={(e) => setValue(e.target.value)}
      />
    </label>
  );
}
```

Sources: [packages/react/src/renderer.tsx:71-75](), [packages/react/README.md:72-84]()

---

## Renderer Execution and Component Lookup

The `Renderer` component coordinates spec traversal, dynamic expression resolution, and registry lookup to construct the active UI tree [packages/react/src/renderer.tsx:99-110]().

### Natural Language Space to Code Entity Space: Runtime Resolution Flow

The sequence below details how the runtime engine resolves a spec element into a rendered component implementation, linking wire format inputs directly to `ComponentRegistry` lookups.

```mermaid
sequenceDiagram
    participant SpecDoc as "Spec (JSON/YAML)"
    participant RendererComp as "Renderer (renderer.tsx)"
    participant PropResolver as "resolveElementProps()"
    participant ComponentReg as "ComponentRegistry"
    participant FrameworkComp as "Framework Implementation"

    SpecDoc->>RendererComp: UIElement { type: "Input", props: { value: { $bindState: "/name" } } }
    RendererComp->>PropResolver: resolveElementProps(element, context)
    PropResolver-->>RendererComp: Resolved Props & bindings
    RendererComp->>ComponentReg: registry["Input"]
    ComponentReg-->>RendererComp: InputComponent Function
    RendererComp->>FrameworkComp: <InputComponent props={resolvedProps} bindings={bindings} emit={emit} />
```

**Component Resolution and Rendering Flow**  
Sources: [packages/react/src/renderer.tsx:83-110](), [packages/react/src/schema.ts:13-32]()

---

## Summary of Registry Responsibilities

- **Mapping**: Translates string-based component type identifiers from AI-generated specs into executable component functions [packages/react/src/renderer.tsx:88-90]().
- **Type Safety**: Enforces Zod prop schemas defined in the catalog across component implementations at compile time [packages/react/README.md:57-86]().
- **Contextual Wrapping**: Injects standardized utilities (`emit`, `on`, `bindings`, `slots`) into every component via `ComponentRenderProps` [packages/react/src/renderer.tsx:60-78]().
- **Decoupling**: Maintains complete isolation between server-side AI generation contracts and client-side rendering frameworks [packages/react/src/renderer.tsx:83-110]().

Sources: [packages/react/src/renderer.tsx:60-110](), [packages/react/README.md:57-88]()

---

# Page: State Management

# State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/react-state/package.json](packages/react-state/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>



This document covers the state management system in `json-render`, including the `StateStore` interface, internal vs external stores, state adapters for popular libraries, path-based state access, and shared React state providers from `@internal/react-state`.

Sources: [packages/react-state/package.json:1-41](), [packages/zustand/package.json:1-54]()

## StateStore Interface

The `StateStore` interface defines a platform-agnostic contract for state management that all renderers implement. This abstraction enables json-render to work with any state management solution, from the built-in internal store to external libraries like Redux, Zustand, Jotai, and XState.

The interface defines the core operations for reading and writing state using JSON Pointers (RFC 6901).

| Method | Purpose |
|--------|---------|
| `get(path: string)` | Retrieve the value at a JSON Pointer path |
| `set(path: string, value: unknown)` | Set the value at a JSON Pointer path |
| `update(changes: Array<{ path: string; value: unknown }>)` | Apply multiple state changes atomically |
| `subscribe(callback: (changes: Array<{ path: string; value: unknown }>) => void)` | Subscribe to state changes |
| `getAll()` | Retrieve the entire state object |

Sources: [packages/core/package.json:1-50](), [packages/react-state/package.json:1-41]()

## Controlled vs Uncontrolled Modes

Renderers across all platforms (React, Vue, Svelte, Solid, Ink, etc.) support two state management modes:

### Uncontrolled Mode (Default)

When no `store` prop is provided to `StateProvider` or `JSONUIProvider`, the renderer creates an internal store using the `createStateStore()` factory. This is ideal for standalone GenUI components where the AI manages the component's private state.

In this mode, `initialState` seeds the store, and the `onStateChange` callback receives an array of changes whenever state is updated.

```ts
// Internal Store usage
import { createStateStore } from "@json-render/core";
const internalStore = createStateStore({ count: 0 });
```

### Controlled Mode

When a `store` prop implementing the `StateStore` interface is provided, it becomes the single source of truth. In this mode, `initialState` and `onStateChange` props are ignored in favor of the external store's implementation. This allows GenUI components to drive or be driven by your main application state.

Sources: [packages/core/package.json:1-50](), [packages/react-state/package.json:1-41]()

## State Adapters

Json-render provides official adapters for popular state management libraries. These adapters are available as standalone packages and use `createStoreAdapter` internally to map path-based operations to the underlying library.

### Available Adapters

| Package | Factory Function | Peer Dependency |
|---------|------------------|-----------------|
| `@json-render/zustand` | `zustandStateStore` | `zustand >= 5.0.0` [packages/zustand/package.json:46-46]() |
| `@json-render/redux` | `reduxStateStore` | `@reduxjs/toolkit >= 2.0.0`, `redux >= 5.0.0` [packages/redux/package.json:46-48]() |
| `@json-render/jotai` | `jotaiStateStore` | `jotai >= 2.0.0` [packages/jotai/package.json:46-46]() |
| `@json-render/xstate` | `xstateStoreStateStore` | `@xstate/store >= 3.0.0` [packages/xstate/package.json:47-47]() |

### Implementation Mapping (Natural Language to Code)

The following diagram bridges natural language concepts in state adapters to specific code entities and functions in the codebase.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Path["PathBasedAccess"]
        NL_Sync["StateSync"]
        NL_Immut["ImmutableUpdates"]
    end

    subgraph "CodeEntitySpace"
        ZST["zustandStateStore"]
        RDX["reduxStateStore"]
        XST["xstateStoreStateStore"]
        CSA["createStoreAdapter"]
        ISB["immutableSetByPath"]
        FTP["flattenToPointers"]
    end

    NL_Path --> FTP
    NL_Sync --> CSA
    NL_Immut --> ISB
    
    CSA --- ZST
    CSA --- RDX
    CSA --- XST
```
Sources: [packages/zustand/package.json:1-54](), [packages/redux/package.json:1-64](), [packages/jotai/package.json:1-54](), [packages/xstate/package.json:1-55]()

## Path-Based State Access

The UI Spec interacts with the `StateStore` through specific expression keys. These expressions allow components to be data-driven without knowing the underlying store implementation.

### Expression Types

| Key | Purpose | Logic |
|-----|---------|-------|
| `$state` | Read state | Calls `store.get(path)` |
| `$bindState` | Two-way binding | Uses `useBoundProp` to sync `value` and `onChange` |
| `$computed` | Derived state | Calls a registered function with state-resolved args |
| `$template` | String interpolation | Interpolates `${/path}` tokens from state |

### Two-Way Binding Flow

This diagram maps the natural language concept of two-way binding to the concrete code entities (`$bindState`, `useBoundProp`, `useStateStore`, `store.set()`) handling runtime updates.

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL_Input["UserInput"]
        NL_Update["StateUpdate"]
    end

    subgraph "CodeEntitySpace"
        BS["$bindState"]
        UBP["useBoundProp"]
        USS["useStateStore"]
        SET["store.set()"]
        UP["update()"]
    end

    NL_Input --> BS
    BS --> UBP
    UBP --> SET
    SET --> UP
    UP --> NL_Update
```

Sources: [packages/react-state/package.json:1-41](), [packages/core/package.json:1-50]()

## Shared State and `@internal/react-state`

The `@internal/react-state` package (`packages/react-state/package.json`) provides shared React context providers, hooks, and utilities used across renderer packages to wire up `StateStore` instances into the React component tree.

- **`StateProvider`**: Makes a `StateStore` available via React context. If no store is passed, it initializes an internal store using `createStateStore()` [packages/react-state/package.json:1-41]().
- **`useStateStore` / `useStateValue`**: React hooks for accessing the store instance or subscribing to specific state paths [packages/react-state/package.json:1-41]().

Sources: [packages/react-state/package.json:1-41]()

## State Watchers

Elements can react to state changes by triggering actions through the `watch` field. This enables cascading logic, such as updating a city list when a country selection changes.

*   **Trigger**: Fires when a watched state path changes.
*   **Action**: Executes a bound action (e.g., `setState`, `pushState`, or custom handlers).
*   **Placement**: `watch` is a top-level field on elements, sibling to `type` and `props`.
*   **Validation**: The spec validator automatically detects and fixes `watch` configurations placed incorrectly inside `props`.

Sources: [packages/core/package.json:1-50](), [packages/shadcn/package.json:1-80]()

## Framework Implementation

State management is integrated into each renderer's native reactivity system:

*   **React (`@json-render/react`)**: Uses context-based providers (`StateProvider`) and hooks like `useStateStore`, `useStateValue`, and `useBoundProp`. Providers are ordered so `ValidationProvider` wraps `ActionProvider`, allowing form validation to access validation state [packages/react-state/package.json:1-41](), [packages/shadcn/package.json:1-80]().
*   **Vue (`@json-render/vue`)**: Uses Vue 3.5+ reactivity with composables like `useStateStore`, `useStateValue`, and `useStateBinding`, achieving full feature parity with the React renderer [packages/vue/package.json:1-66]().
*   **Svelte (`@json-render/svelte`)**: Implements Svelte 5 runes-based reactivity for fine-grained updates, supporting watchers, repeat scopes, and two-way binding [packages/core/package.json:1-50]().
*   **Solid (`@json-render/solid`)**: Uses fine-grained signals and accessors for state synchronization via `StateProvider` and `ActionProvider` [packages/core/package.json:1-50]().
*   **Ink (`@json-render/ink`)**: Provides focus and action contexts for terminal-based state interaction, including support for `TextInput` and `Select` state binding [packages/core/package.json:1-50]().

Sources: [packages/vue/package.json:1-66](), [packages/react-state/package.json:1-41](), [packages/shadcn/package.json:1-80]()

---

# Page: Dynamic Props and Expressions

# Dynamic Props and Expressions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/render/catalog.ts](apps/web/lib/render/catalog.ts)
- [apps/web/lib/render/registry.tsx](apps/web/lib/render/registry.tsx)
- [packages/core/src/actions.test.ts](packages/core/src/actions.test.ts)
- [packages/core/src/props.test.ts](packages/core/src/props.test.ts)
- [packages/core/src/props.ts](packages/core/src/props.ts)
- [packages/core/src/types.test.ts](packages/core/src/types.test.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)

</details>



This page documents the expression system that enables dynamic, data-driven component props in `json-render`. Expressions allow component properties to reference state values, repeat scope items, computed values, and template strings, creating reactive UIs that automatically update when underlying data changes.

For information about state storage and management, see **3.5 State Management**. For conditional visibility based on expressions, see **3.9 Visibility and Conditional Rendering**.

---

## Purpose and Scope

Component props in `json-render` can be either static values or dynamic expressions. Dynamic expressions are JSON objects with special keys (prefixed with `$`) that instruct the renderer to compute the prop value at runtime by reading from state, accessing repeat scope context, calling functions, or interpolating templates [packages/core/src/props.ts:9-32]().

The expression system uses structured JSON objects that are type-safe and composable. The core logic resides in `packages/core/src/props.ts`, which handles the resolution of these expressions into literal values before they reach the UI components [packages/core/src/props.ts:165-198]().

---

## Expression Types Overview

| Expression Type | Syntax | Purpose | Context |
|----------------|--------|---------|---------|
| `$state` | `{ "$state": "/path" }` | Read a value from the state store via JSON Pointer | Global |
| `$item` | `{ "$item": "field" }` | Access a field on the current repeat scope item | Inside `repeat` |
| `$index` | `{ "$index": true }` | Get the current repeat scope index (0-based) | Inside `repeat` |
| `$computed` | `{ "$computed": "fn", "args": {...} }` | Call a registered function with resolved arguments | Global |
| `$template` | `{ "$template": "Hi ${/name}" }` | Interpolate state and item values into a string | Global/Repeat |
| `$bindState` | `{ "$bindState": "/path" }` | Two-way binding to a state path (read + write) | Global |
| `$bindItem` | `{ "$bindItem": "field" }` | Two-way binding to a repeat scope item field | Inside `repeat` |
| `$cond` | `{ "$cond": {...}, "$then": ..., "$else": ... }` | Conditional branching based on a condition | Global |

**Sources:** [packages/core/src/props.ts:34-47](), [packages/core/src/types.ts:1-53]()

---

## Expression Resolution Flow

The `resolvePropValue` function is the primary entry point for turning JSON definitions into actual values. It recursively traverses objects and arrays to find and resolve expressions [packages/core/src/props.ts:195-230]().

### Resolution Engine Architecture

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserIntent[""Show the user's name from state""]
    end

    subgraph "Code Entity Space"
        Spec[""Spec Object [packages/core/src/types.ts]""]
        RPV[""resolvePropValue [packages/core/src/props.ts]""]
        RDV[""resolveDynamicValue [packages/core/src/types.ts]""]
        EV[""evaluateVisibility [packages/core/src/visibility.ts]""]
        StateModel[""StateModel [packages/core/src/types.ts]""]
    end

    UserIntent -->|Defined in| Spec
    Spec -->|Processed by| RPV
    RPV -->|If $state/$item calls| RDV
    RPV -->|If $cond calls| EV
    RDV -->|Reads from| StateModel
    EV -->|Evaluates against| StateModel
```

**Sources:** [packages/core/src/props.ts:195-210](), [packages/core/src/types.ts:1-183](), [packages/core/src/visibility.ts:1-100]()

---

## State Expressions (`$state`)

State expressions read values from the global state model using JSON Pointer syntax (RFC 6901) [packages/core/src/types.ts:10-10]().

### Syntax
```json
{ "$state": "/user/profile/name" }
```
The path must start with `/`. The system uses `getByPath` to traverse the state object. If a path is missing, it returns `undefined` [packages/core/src/types.test.ts:21-61](), [packages/core/src/props.test.ts:44-63]().

**Sources:** [packages/core/src/props.ts:73-80](), [packages/core/src/types.ts:10-10]()

---

## Repeat Scope: `$item` and `$index`

When an element is rendered within a `repeat` scope, it gains access to the local iteration context via `repeatItem` and `repeatIndex` [packages/core/src/props.ts:14-18]().

### Item Access
- **Specific Field**: `{ "$item": "price" }` resolves to `item.price`.
- **Whole Item**: `{ "$item": "" }` (empty string) returns the entire current item object [packages/core/src/props.ts:14-15]().

### Index Access
- **Syntax**: `{ "$index": true }` returns the current 0-based iteration number. It uses `true` as a sentinel because the index is a scalar [packages/core/src/props.ts:16-18]().

**Sources:** [packages/core/src/props.ts:82-98](), [packages/core/src/props.test.ts:65-132]()

---

## Computed Expressions (`$computed`)

Computed expressions allow logic to be offloaded to registered JavaScript functions. These are useful for formatting or complex derived state [packages/core/src/props.ts:26-27]().

### Syntax
```json
{
  "$computed": "formatCurrency",
  "args": {
    "value": { "$state": "/balance" },
    "currency": "USD"
  }
}
```

### Implementation
Functions are provided via the `PropResolutionContext`. The resolver first resolves all members of the `args` record before passing them to the registered `ComputedFunction` [packages/core/src/props.ts:53-67]().

**Sources:** [packages/core/src/props.ts:132-141](), [packages/core/src/props.test.ts:1-10]()

---

## Template Expressions (`$template`)

Template expressions provide string interpolation using a syntax similar to JavaScript template literals [packages/core/src/props.ts:28-31]().

### Resolution Logic
1. **Absolute Paths**: `${/user/name}` resolves directly against the global `StateModel`.
2. **Relative Names**: `${field}` first checks the current `repeatItem`. If not found, it checks the global state at `/<field>` [packages/core/src/props.ts:28-31]().

**Sources:** [packages/core/src/props.ts:143-150](), [packages/core/src/props.test.ts:1-10]()

---

## Two-Way Binding (`$bindState` and `$bindItem`)

Binding expressions are special: they resolve to a value for the `read` phase and provide an absolute state path for the `write` phase [packages/core/src/props.ts:19-24]().

### Path Resolution
- **$bindState**: The path provided is already absolute.
- **$bindItem**: The path is relative to the `repeatBasePath`. For example, if `repeatBasePath` is `/todos/0`, then `{ "$bindItem": "done" }` resolves to the absolute path `/todos/0/done` [packages/core/src/props.ts:182-192]().

### Binding Data Flow

```mermaid
graph LR
    subgraph "React Renderer [packages/react/src/renderer.tsx]"
        ER[""ElementRenderer""]
        RB[""resolveBindings""]
    end

    subgraph "Core Logic [packages/core/src/props.ts]"
        RPV[""resolvePropValue""]
        SBIP[""resolveBindItemPath""]
    end

    subgraph "State Layer [packages/core/src/types.ts]"
        Store[""StateStore""]
        Path[""/form/email""]
    end

    ER -->|calls| RB
    RB -->|uses| RPV
    RPV -->|calculates| SBIP
    SBIP -->|targets| Path
    Path -->|stored in| Store
```

**Sources:** [packages/core/src/props.ts:182-192](), [packages/core/src/types.ts:197-212](), [packages/react/src/renderer.tsx:1-50]()

---

## Conditional Expressions (`$cond`)

Conditional props use the same evaluation engine as the visibility system, allowing props to change based on complex logic [packages/core/src/props.ts:25-25]().

### Syntax
```json
{
  "$cond": { "$state": "/isAdmin", "eq": true },
  "$then": "Delete All",
  "$else": "View Only"
}
```
The `$cond` key accepts a `VisibilityCondition` which is evaluated by `evaluateVisibility` [packages/core/src/props.ts:3-3](), [packages/core/src/props.ts:42-45]().

**Sources:** [packages/core/src/props.ts:120-130](), [packages/core/src/props.test.ts:134-206]()

---

## Implementation Details

### Core Resolution Functions
- `resolvePropValue(value, ctx)`: The recursive entry point for resolving any prop [packages/core/src/props.ts:3-8]()
- `resolveElementProps(props, ctx)`: Maps over an element's entire `props` object to produce a flat object of literal values [packages/core/src/props.ts:3-8]()
- `resolveBindings(props, ctx)`: Specifically identifies binding expressions to return a map of prop names to absolute state paths for two-way binding [packages/core/src/props.ts:3-8]()

### Data Access Utilities
- `getByPath(data, path)`: Standard RFC 6901 retrieval used by `$state` and `$item` [packages/core/src/types.test.ts:21-61]()
- `setByPath(data, path, value)`: Standard RFC 6901 update used when writing back via bindings [packages/core/src/types.test.ts:98-140]()

**Sources:** [packages/core/src/types.test.ts:21-140](), [packages/core/src/props.ts:1-100]()

---

# Page: Event System and Actions

# Event System and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/actions.ts](packages/core/src/actions.ts)
- [packages/ink/src/contexts/actions.tsx](packages/ink/src/contexts/actions.tsx)
- [packages/react-email/src/contexts/actions.tsx](packages/react-email/src/contexts/actions.tsx)
- [packages/react-native/src/contexts/actions.tsx](packages/react-native/src/contexts/actions.tsx)
- [packages/react-pdf/src/contexts/actions.tsx](packages/react-pdf/src/contexts/actions.tsx)
- [packages/react/src/chained-actions.test.tsx](packages/react/src/chained-actions.test.tsx)
- [packages/react/src/contexts/actions.tsx](packages/react/src/contexts/actions.tsx)
- [packages/solid/src/contexts/actions.tsx](packages/solid/src/contexts/actions.tsx)
- [packages/svelte/src/contexts/ActionProvider.svelte](packages/svelte/src/contexts/ActionProvider.svelte)
- [packages/svelte/src/contexts/actions.test.ts](packages/svelte/src/contexts/actions.test.ts)
- [packages/vue/src/composables/actions.ts](packages/vue/src/composables/actions.ts)

</details>



This document covers the event-driven architecture of `json-render`, explaining how components emit events, how actions are bound to those events in specifications, how parameters are resolved (including chained actions), and how built-in, custom, and watcher-driven actions execute across host renderers.

---

## Event Emission Pattern

Components in `json-render` emit events using the `emit` function provided by the renderer. The `emit` function fires named events that are bound to actions in the element's specification. Components receive `emit` as a prop in their implementation [packages/react/src/renderer.tsx:18-24]().

```typescript
// Component implementation (React)
function Button({ element, emit }: ComponentRenderProps<{ label: string }>) {
  return (
    <button onClick={() => emit("press")}>
      {element.props.label}
    </button>
  );
}
```

In the catalog and specification, events are handled via the `on` field. Note that `on` is a top-level field on the element object, mapping event names to `ActionBinding` or arrays of `ActionBinding` objects [packages/core/src/types.ts:68-69]().

### Event Metadata and preventDefault

Components can also access the raw bindings to check for metadata like `preventDefault`. This is crucial for components like links where the browser's default navigation should be suppressed if a custom action is bound [packages/core/src/actions.ts:50-52]().

**Sources:** [packages/core/src/types.ts:56-69](), [packages/react/src/renderer.tsx:18-24](), [packages/core/src/actions.ts:39-52]()

---

## Action Bindings

Actions are bound to events in the element specification using the `on` object. Each key in `on` corresponds to an event name (e.g., `press`, `change`, `submit`). The value can be a single `ActionBinding` or an array of bindings for sequential execution [packages/core/src/types.ts:68-69]().

```json
{
  "type": "Button",
  "props": { "label": "Save" },
  "on": {
    "press": [
      {
        "action": "setState",
        "params": { "statePath": "/loading", "value": true }
      },
      {
        "action": "saveData",
        "params": { "id": { "$state": "/currentId" } }
      }
    ]
  }
}
```

### Action Binding Schema

| Property | Type | Description |
|----------|------|-------------|
| `action` | `string` | The name of the action to execute [packages/core/src/actions.ts:41-41](). |
| `params` | `Record<string, DynamicValue>` | Parameters passed to the action handler. Supports `$state` references [packages/core/src/actions.ts:43-43](). |
| `confirm` | `ActionConfirm` | Configuration for a confirmation dialog before execution [packages/core/src/actions.ts:45-45](). |
| `onSuccess` | `ActionOnSuccess` | Chained handler for successful execution [packages/core/src/actions.ts:47-47](). |
| `onError` | `ActionOnError` | Chained handler for failed execution [packages/core/src/actions.ts:49-49](). |
| `preventDefault` | `boolean` | Signals the component to prevent default browser behavior [packages/core/src/actions.ts:51-51](). |

**Sources:** [packages/core/src/actions.ts:39-52](), [packages/core/src/actions.ts:90-97](), [packages/core/src/types.ts:68-69]()

---

## Built-in Actions

The core system provides several built-in actions that handle common state and navigation tasks. These are implemented directly within the `ActionProvider` across web, mobile, and desktop renderers [packages/react/src/contexts/actions.tsx:177-212](), [packages/ink/src/contexts/actions.tsx:168-216](), [packages/vue/src/composables/actions.ts:161-224]().

### State Actions

| Action | Parameters | Description |
|--------|------------|-------------|
| `setState` | `statePath`, `value` | Updates a value in the `StateStore` [packages/core/src/actions.ts:1-200](). |
| `pushState` | `statePath`, `value`, `clearStatePath?` | Appends an item to an array. Supports `$id` for unique ID generation and `$state` refs within the value via `deepResolveValue` [packages/react/src/contexts/actions.tsx:188-204](). |
| `removeState` | `statePath`, `index` | Removes an item from an array by its index [packages/react/src/contexts/actions.tsx:207-218](). |

### Navigation Actions

| Action | Parameters | Description |
|--------|------------|-------------|
| `push` | `screen` | Pushes current screen to `/navStack` and sets `/currentScreen` [packages/react-native/src/contexts/actions.tsx:202-212](). |
| `pop` | (none) | Restores the previous screen from `/navStack` [packages/solid/src/contexts/actions.tsx:177-189](). |

### Validation Actions

| Action | Parameters | Description |
|--------|------------|-------------|
| `validateForm` | `statePath?` | Validates all registered fields and writes results to state (default: `/formValidation`) [packages/vue/src/composables/actions.ts:204-223](). |

**Sources:** [packages/core/src/actions.ts:1-285](), [packages/react/src/contexts/actions.tsx:177-218](), [packages/vue/src/composables/actions.ts:161-224]()

---

## Custom Actions

Custom actions are defined in the `Catalog` and implemented in the `Registry` via the `handlers` prop.

1.  **Catalog Definition**: Define the action name and a Zod schema for parameters [packages/core/src/actions.ts:115-120]().
2.  **Registry Implementation**: Provide an `ActionHandler` function mapping action names to executable logic [packages/core/src/actions.ts:107-110]().
3.  **Registration Context**: Handlers are registered and looked up dynamically via `registerHandler` in `ActionProvider` [packages/react/src/contexts/actions.tsx:118-120]().

**Sources:** [packages/core/src/actions.ts:107-120](), [packages/react/src/contexts/actions.tsx:118-120](), [packages/react/src/contexts/actions.tsx:142-157]()

---

## Action Parameter Resolution and Chained Actions

Before an action is executed, its `params` are resolved using `resolveAction`. This resolves `$state` tokens into actual values from the current state model snapshot [packages/core/src/actions.ts:136-146]().

### Chained Actions and Live State Resolution

When multiple actions are chained in an array under an event binding (e.g., `pushState` followed by `setState`), subsequent actions evaluate against the updated state snapshot. Functions like `deepResolveValue` process dynamic references such as `{ $state: "/items" }` recursively at execution time [packages/react/src/contexts/actions.tsx:45-86](), [packages/react/src/chained-actions.test.tsx:50-97]().

Similarly, `onSuccess` and `onError` blocks support nested action triggers or success callbacks passing parameters forward [packages/core/src/actions.ts:19-29](), [packages/react/src/chained-actions.test.tsx:199-239]().

### Data Flow: Event to Action

Title: "Event and Action Data Flow"
```mermaid
sequenceDiagram
    participant C as "Component"
    participant R as "Renderer"
    participant AP as "ActionProvider"
    participant SS as "StateStore"

    C->>R: "emit('press')"
    R->>AP: "execute(ActionBinding)"
    AP->>AP: "resolveAction(binding, stateSnapshot)"
    alt "is Built-in (e.g. setState)"
        AP->>SS: "set(path, value)"
    else "is Custom"
        AP->>AP: "Lookup handler from context.handlers"
        AP->>AP: "await handler(resolvedParams)"
        AP->>AP: "executeAction(onSuccess)"
    end
    SS-->>R: "State Change Notification"
    R-->>C: "Re-render with new resolved props"
```
**Sources:** [packages/react/src/contexts/actions.tsx:159-251](), [packages/core/src/actions.ts:136-165](), [packages/core/src/actions.ts:199-238](), [packages/react/src/chained-actions.test.tsx:50-97]()

---

## State Watchers

Elements can declare a `watch` field to trigger actions automatically when specific state values change. This is implemented by observing the `StateStore` and executing bindings when a watched JSON Pointer path is modified [packages/core/src/types.ts:72-77]().

```json
{
  "type": "Select",
  "props": { "value": { "$bindState": "/form/country" } },
  "watch": {
    "/form/country": { 
      "action": "setState", 
      "params": { "statePath": "/form/city", "value": null } 
    }
  }
}
```

Watchers enable cascading dependencies, such as clearing a "City" selection when the "Country" changes [packages/core/src/types.ts:75-76]().

**Sources:** [packages/core/src/types.ts:72-77](), [packages/react/src/contexts/state.tsx:10]()

---

## Confirmation Dialogs

The `ActionProvider` supports an asynchronous confirmation flow. If an action has a `confirm` property, execution pauses and populates `pendingConfirmation` [packages/react/src/contexts/actions.tsx:91-100]().

| Entity | Role |
|--------|------|
| `PendingConfirmation` | Interface holding the `ResolvedAction` and callbacks (`resolve`/`reject`) [packages/react/src/contexts/actions.tsx:91-100](). |
| `confirm()` | Triggers the `resolve` callback of the pending action [packages/react/src/contexts/actions.tsx:115-115](). |
| `cancel()` | Triggers the `reject` callback and clears the state [packages/react/src/contexts/actions.tsx:116-117](). |

**Sources:** [packages/react/src/contexts/actions.tsx:91-120](), [packages/core/src/actions.ts:8-14]()

---

## System Architecture: Entity Mapping

Title: "Action System Entity Mapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        SpecOn["element.on"]
        SpecWatch["element.watch"]
        ActionName["action: 'setState'"]
        ConfirmMsg["confirm.message"]
    end

    subgraph "CodeEntitySpace"
        ActionProvider["ActionProvider"]
        ResolveAction["resolveAction()"]
        ExecuteAction["executeAction()"]
        Interpolate["interpolateString()"]
        DeepResolve["deepResolveValue()"]
        NotifyDispatch["notifyActionDispatch()"]
    end

    SpecOn --> ActionProvider
    SpecWatch --> ActionProvider
    ActionProvider --> ResolveAction
    ResolveAction --> ExecuteAction
    ConfirmMsg --> Interpolate
    ActionName --> DeepResolve
    ExecuteAction --> NotifyDispatch
```
**Sources:** [packages/core/src/actions.ts:136-165](), [packages/core/src/actions.ts:170-178](), [packages/react/src/contexts/actions.tsx:45-86](), [packages/react/src/contexts/actions.tsx:163-171]()

---

# Page: Validation System

# Validation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/validation.test.ts](packages/core/src/validation.test.ts)
- [packages/core/src/validation.ts](packages/core/src/validation.ts)
- [packages/react/src/contexts/validation.tsx](packages/react/src/contexts/validation.tsx)
- [packages/react/src/contexts/visibility.test.tsx](packages/react/src/contexts/visibility.test.tsx)
- [packages/react/src/dynamic-forms.test.tsx](packages/react/src/dynamic-forms.test.tsx)
- [packages/react/src/hooks.test.ts](packages/react/src/hooks.test.ts)
- [packages/react/src/json325-contract-probe.test.tsx](packages/react/src/json325-contract-probe.test.tsx)
- [packages/react/src/renderer.test.tsx](packages/react/src/renderer.test.tsx)
- [packages/react/src/streaming-render.test.tsx](packages/react/src/streaming-render.test.tsx)
- [packages/vue/src/dynamic-forms.test.ts](packages/vue/src/dynamic-forms.test.ts)

</details>



The validation system provides declarative field-level and form-level validation for input components across all `json-render` renderers. It enables components to register validation rules, tracks validation state, and integrates with the action system to trigger validation at appropriate times (on change, on blur, or on submit).

---

## Architecture Overview

The validation system operates through a layered architecture where the `ValidationProvider` in `[packages/react/src/contexts/validation.tsx]()` maintains a registry of field configurations, tracks field states, and coordinates validation checks through core execution helpers in `[packages/core/src/validation.ts]()`.

Title: Validation System Data Flow
```mermaid
graph TB
    subgraph "Renderer Layer [packages/react/src/contexts/validation.tsx]"
        VP["ValidationProvider"]
        FStates["fieldStates & fieldStatesRef"]
        Reg["registerField()"]
        ValFn["validate() & validateAll()"]
    end
    
    subgraph "Core Logic [packages/core/src/validation.ts]"
        Config["ValidationConfig<br/>checks, validateOn, enabled"]
        RunVal["runValidation()"]
        BuiltIn["builtInValidationFunctions<br/>required, email, matches, etc."]
    end
    
    Reg -- "updates" --> Config
    VP -- "calls" --> RunVal
    RunVal -- "uses" --> BuiltIn
    RunVal -- "outputs" --> FStates
    FStates -- "notifies" --> VP
```

Sources: [packages/react/src/contexts/validation.tsx:130-228](), [packages/core/src/validation.ts:22-47]()

---

## Core Validation Logic

Validation logic is framework-agnostic and resides in `[packages/core/src/validation.ts]()`. It uses `ValidationCheck` objects to define individual rules.

Title: Validation Code Entity Mapping
```mermaid
classDiagram
    class ValidationConfig {
        +ValidationCheck[] checks
        +string validateOn
        +VisibilityCondition enabled
    }
    class ValidationCheck {
        +string type
        +Record args
        +string message
    }
    class ValidationFunction {
        +validate(value, args) boolean
    }
    ValidationConfig "1" *-- "many" ValidationCheck
    ValidationCheck ..> "ValidationFunction" : executes
```

### Built-in Validators
The system provides a comprehensive suite of built-in validation functions defined in `builtInValidationFunctions` [packages/core/src/validation.ts:78-78]().

| Type | Description | Arguments |
| :--- | :--- | :--- |
| `required` | Value must not be null, undefined, or empty string/array [packages/core/src/validation.ts:82-87](). | N/A |
| `email` | Validates email format via regex [packages/core/src/validation.ts:92-95](). | N/A |
| `minLength` | Validates minimum string length [packages/core/src/validation.ts:100-105](). | `{ "min": number }` |
| `maxLength` | Validates maximum string length [packages/core/src/validation.ts:110-115](). | `{ "max": number }` |
| `pattern` | Validates against a custom Regex [packages/core/src/validation.ts:120-129](). | `{ "pattern": "regex_string" }` |
| `min` / `max` | Validates numeric values [packages/core/src/validation.ts:134-149](). | `{ "min": number }` / `{ "max": number }` |
| `numeric` | Checks if value is a number or numeric string [packages/core/src/validation.ts:154-158](). | N/A |
| `url` | Validates value as a valid URL [packages/core/src/validation.ts:163-171](). | N/A |
| `matches` / `equalTo` | Compares value to another field [packages/core/src/validation.ts:176-181](). | `{ "other": { "$state": "/path" } }` |
| `lessThan` / `greaterThan` | Numeric or ISO date comparison [packages/core/src/validation.ts:188-219](). | `{ "other": { "$state": "/path" } }` |
| `requiredIf` | Required only when a specific field/condition is truthy [packages/core/src/validation.ts:227-234](). | `{ "field": { "$state": "/path" } }` |

Sources: [packages/core/src/validation.ts:78-235]()

---

## Structural and Spec Validation

Beyond field-level input validation, the system includes a structural validator in `[packages/core/src/spec-validator.ts]()` to ensure that AI-generated specs are logically sound before rendering.

### `validateSpec` and `autoFixSpec`
The `validateSpec` function checks for common LLM generation errors [packages/core/src/spec-validator.ts:79-82]():
- **Missing Roots:** Ensures `spec.root` exists and points to a valid element [packages/core/src/spec-validator.ts:87-102]().
- **Broken References:** Detects children referencing non-existent elements [packages/core/src/spec-validator.ts:117-128]().
- **Misplaced Props:** Catches `visible`, `on`, `repeat`, or `watch` fields accidentally placed inside `props` instead of the top-level element object [packages/core/src/spec-validator.ts:168-206]().
- **Repeat Logic:** Validates that `repeat` containers have children and point to valid arrays in state [packages/core/src/spec-validator.ts:132-152]().

`autoFixSpec` can programmatically repair many of these issues, such as moving `visible` out of `props` to its correct location [packages/core/src/spec-validator.ts:3-3]().

Sources: [packages/core/src/spec-validator.ts:9-206]()

---

## ValidationProvider and Field Registration

In React, the `ValidationProvider` manages the lifecycle of form validation and tracks states via `ValidationContextValue` [packages/react/src/contexts/validation.tsx:35-50]().

### Configuration and Registration
Input components register their validation rules using `registerField` [packages/react/src/contexts/validation.tsx:146-159](). To avoid infinite re-render loops when callers pass fresh configuration objects on every render, `ValidationProvider` uses structural equality helpers:
- `validationConfigEqual` compares `validateOn` settings and check arrays [packages/react/src/contexts/validation.tsx:102-125]().
- `dynamicArgsEqual` performs shallow comparison on dynamic argument records including `{ $state: string }` bindings [packages/react/src/contexts/validation.tsx:68-97]().

```json
{
  "type": "TextField",
  "props": {
    "value": { "$bindState": "/form/email" },
    "checks": [
      { "type": "required", "message": "Email is required" },
      { "type": "email", "message": "Invalid format" }
    ],
    "validateOn": "blur"
  }
}
```

### Context Methods
The `ValidationContextValue` interface exposes several critical control functions:
- `validate(path, config)`: Reads the current value directly from the state store snapshot and runs validation, updating both state and `fieldStatesRef` synchronously [packages/react/src/contexts/validation.tsx:161-197]().
- `touch(path)`: Marks a specific field path as touched (`touched: true`) [packages/react/src/contexts/validation.tsx:199-210]().
- `clear(path)`: Removes validation state for a given path [packages/react/src/contexts/validation.tsx:212-216]().
- `validateAll()`: Iterates through all registered `fieldConfigs`, executing `validate()` on each and returning whether the entire form is valid (`allValid`) [packages/react/src/contexts/validation.tsx:218-228]().

Sources: [packages/react/src/contexts/validation.tsx:35-228]()

---

## Advanced Validation Features

### Cross-Field Validation
Validation arguments support `$state` expressions, allowing one field to depend on the value of another. This is resolved via `resolvePropValue` during execution [packages/core/src/validation.ts:5-5](). For example, a "Confirm Password" field uses the `matches` validator with an argument pointing to the original password path.

### Custom Validation Functions
Custom validators can be defined in the Catalog and implemented via the `ValidationProvider`:
1. **Catalog Definition:** Define the function name and description in the catalog's functions field using `defineCatalog`.
2. **Implementation:** Pass custom validation functions to `ValidationProvider` via the `customFunctions` prop [packages/react/src/contexts/validation.tsx:130-133](). These must adhere to the `ValidationFunction` signature [packages/react/src/contexts/validation.tsx:15-15]().

### Form-Level Validation
The form-level `validateAll` method allows manual triggering of all registered validations, typically invoked upon form submission or step progression to block invalid data submission.

Sources: [packages/react/src/contexts/validation.tsx:130-228](), [packages/core/src/validation.ts:5-5]()

---

# Page: Visibility and Conditional Rendering

# Visibility and Conditional Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/visibility.test.ts](packages/core/src/visibility.test.ts)
- [packages/core/src/visibility.ts](packages/core/src/visibility.ts)
- [packages/ink/src/hooks.ts](packages/ink/src/hooks.ts)
- [packages/react-native/src/hooks.ts](packages/react-native/src/hooks.ts)
- [packages/react/src/repeat-filter.test.tsx](packages/react/src/repeat-filter.test.tsx)

</details>



This page explains visibility conditions, comparison operators, logical combinators, the `not` flag, and how `VisibilityProvider` and the core evaluation engine evaluate conditions across `json-render` specifications.

---

## Overview

Every element in a `json-render` spec can include an optional `visible` field that controls whether the component renders. When the `visible` condition evaluates to `false`, the element and all its descendant children are excluded from the rendered output. Visibility conditions support global state references, repeat scope item data, iteration indices, comparison operators, logical combinators, and negation flags.

**Sources:** [packages/core/src/visibility.ts:62-71](), [packages/core/src/spec-validator.ts:156-166]()

---

## The `visible` Field and Schemas

The `visible` field is an optional property on the `UIElement` object processed by the renderer before component logic execution. It is validated against `VisibilityConditionStrictSchema` to catch structural errors such as mixing `$state` and `$item` within a single condition object [packages/core/src/visibility.ts:145-154]().

The field accepts:
1. **Boolean** — `true` (always visible) or `false` (never visible) [packages/core/src/visibility.test.ts:10-20]().
2. **Single condition object** — An object referencing `$state`, `$item`, or `$index` [packages/core/src/visibility.ts:51-55]().
3. **Array of conditions** — Implicit `AND` logic; the element renders only if all array elements evaluate to `true` [packages/core/src/visibility.ts:67-67]().
4. **Logical combinator** — Explicit `$and` or `$or` wrappers [packages/core/src/visibility.ts:68-69]().

When omitted, the element defaults to visible [packages/core/src/visibility.test.ts:10-12]().

**Sources:** [packages/core/src/visibility.ts:145-154](), [packages/core/src/visibility.test.ts:1-20](), [packages/core/src/spec-validator.ts:156-166]()

---

## Visibility Expression Types

Visibility conditions reference data using three primary expression types defined in [packages/core/src/visibility.ts:36-55]().

| Expression Type | Token | Description |
|----------------|-------------|-------------|
| **State Reference** | `{ "$state": "/path" }` | Reads from the global state store at the given JSON Pointer path [packages/core/src/visibility.ts:36-39](). |
| **Item Reference** | `{ "$item": "field" }` | Reads from the current repeat scope item by field name [packages/core/src/visibility.ts:41-44](). |
| **Index Reference** | `{ "$index": true }` | References the current repeat scope iteration index [packages/core/src/visibility.ts:46-49](). |

### State References (`$state`)
The `$state` expression reads values from the state model using JSON Pointer syntax. This enables visibility to be driven by user interactions or server data stored in the central store [packages/core/src/visibility.test.ts:24-31]().

### Item and Index References
Inside a `repeat` scope, `$item` and `$index` allow per-item visibility logic. This supports conditional formatting within lists or hiding elements based on their position [packages/core/src/visibility.test.ts:285-300]().

**Sources:** [packages/core/src/visibility.ts:36-55](), [packages/core/src/visibility.test.ts:24-31](), [packages/core/src/visibility.test.ts:285-300]()

---

## Comparison Operators and Negation

The visibility system supports multiple comparison operators. If no operator is provided, the system checks the truthiness of the resolved value [packages/core/src/visibility.test.ts:24-46]().

| Operator | Description |
|----------|-------------|
| `eq` | Strict equality check (`===`) [packages/core/src/visibility.test.ts:136-142](). |
| `neq` | Strict inequality check (`!==`) [packages/core/src/visibility.test.ts:183-189](). |
| `gt` | Greater than [packages/core/src/visibility.test.ts:203-209](). |
| `gte` | Greater than or equal [packages/core/src/visibility.test.ts:230-236](). |
| `lt` | Less than [packages/core/src/visibility.test.ts:257-263](). |
| `lte` | Less than or equal. |

### The `not` Flag
The `not` flag inverts the final result of the condition [packages/core/src/visibility.test.ts:86-102]().

```json
{ "visible": { "$state": "/count", "eq": 0, "not": true } }
```

### Comparison Values
Comparison values (such as operands for `eq` or `gt`) can be literals or dynamic state references using the `{ "$state": "/path" }` syntax [packages/core/src/visibility.ts:182-195]().

**Sources:** [packages/core/src/visibility.ts:182-195](), [packages/core/src/visibility.test.ts:86-263]()

---

## Logical Combinators and Repeat Scope Splitting

### Implicit AND (Array)
An array of condition objects acts as an implicit `AND`. All conditions must evaluate to true for the element to render [packages/core/src/visibility.ts:67-67]().

### Explicit `$and` and `$or`
Explicit combinators allow nested logic trees. `$or` evaluates to true if at least one sub-condition is true [packages/core/src/visibility.ts:68-69]().

### Repeat Scope Splitting
The function `splitRepeatVisibility` partitions a container's visibility condition when a `repeat` property is present [packages/core/src/visibility.ts:116-143](). It splits conditions into:
1. **Container Gate**: Conditions referencing only global `$state`.
2. **Item Filter**: Conditions referencing `$item` or `$index`.

This permits renderers to hide the entire repeat container if a global state condition fails, or filter individual items if an item-scoped condition fails [packages/core/src/visibility.ts:116-143]().

**Sources:** [packages/core/src/visibility.ts:67-69](), [packages/core/src/visibility.ts:116-143]()

---

## Visibility Evaluation Flow

The evaluation logic is centralized in `packages/core/src/visibility.ts` and invoked across renderers.

Title: "Visibility Evaluation Flow"
```mermaid
graph TB
    element["UIElement"] --> checkProp["Check 'visible' property"]
    checkProp -- "Missing/Undefined" --> renderComp["Render Component"]
    checkProp -- "Exists" --> evalVis["evaluateVisibility()"]
    
    subgraph LogicEngine["packages/core/src/visibility.ts"]
        evalVis --> isBool["Is Boolean?"]
        isBool -- "Yes" --> returnValue["Return Value"]
        isBool -- "No" --> isArray["Is Array?"]
        isArray -- "Yes" --> iterateAnd["Iterate: Implicit AND"]
        isArray -- "No" --> resolveCond["resolveConditionValue()"]
        resolveCond --> resolveComp["resolveComparisonValue()"]
        resolveComp --> applyComp["Apply Comparison (eq, gt, etc)"]
        applyComp --> applyNot["Apply 'not' flag"]
    end

    returnValue --> decision["Decision"]
    iterateAnd --> decision
    applyNot --> decision
    
    decision -- "true" --> renderComp2["Render Component"]
    decision -- "false" --> skipRender["Skip Rendering"]
```
**Sources:** [packages/core/src/visibility.ts:178-230](), [packages/core/src/visibility.test.ts:1-20]()

---

## Code Entity Mapping: Visibility System

This diagram bridges conceptual visibility operations to core and renderer code entities.

Title: "Visibility Code Entity Mapping"
```mermaid
graph LR
    subgraph CorePkg["packages/core"]
        evalVisFunc["evaluateVisibility()"]
        splitVisFunc["splitRepeatVisibility()"]
        visSchema["VisibilityConditionSchema"]
    end

    subgraph ValidatorPkg["packages/core/src/spec-validator.ts"]
        validateSpecFunc["validateSpec()"]
        visStrictSchema["VisibilityConditionStrictSchema"]
    end

    subgraph RendererContexts["Renderer Contexts"]
        visProvider["VisibilityProvider"]
        useIsVisHook["useIsVisible()"]
    end

    validateSpecFunc -- "uses" --> visStrictSchema
    useIsVisHook -- "calls" --> evalVisFunc
    evalVisFunc -- "uses" --> getByPathFunc["getByPath()"]
    splitVisFunc -- "calls" --> condUsesItemScopeFunc["conditionUsesItemScope()"]
```
**Sources:** [packages/core/src/visibility.ts:62-143](), [packages/core/src/spec-validator.ts:156-166](), [packages/ink/src/hooks.ts:219-226]()

---

## Validation and Error Handling

The `validateSpec` function checks specs for common visibility errors [packages/core/src/spec-validator.ts:156-177]():
*   **`visible_in_props`**: Detects when the `visible` field is placed inside `props` instead of the element root [packages/core/src/spec-validator.ts:169-177]().
*   **`invalid_visible`**: Validates the condition structure against `VisibilityConditionStrictSchema`, ensuring that exactly one of `$state`, `$item`, or `$index` is used per object [packages/core/src/spec-validator.ts:156-166]().

**Sources:** [packages/core/src/spec-validator.ts:156-177](), [packages/core/src/spec-validator.test.ts:62-76]()

---

# Page: Multi-Platform Architecture

# Multi-Platform Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/image/src/schema.ts](packages/image/src/schema.ts)
- [packages/ink/src/schema.ts](packages/ink/src/schema.ts)
- [packages/react-email/src/schema.ts](packages/react-email/src/schema.ts)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react-native/src/schema.ts](packages/react-native/src/schema.ts)
- [packages/react-pdf/src/schema.ts](packages/react-pdf/src/schema.ts)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)
- [packages/solid/src/schema.ts](packages/solid/src/schema.ts)
- [packages/svelte/src/schema.ts](packages/svelte/src/schema.ts)

</details>



## Purpose and Scope

This page details the multi-platform architecture of `json-render`, explaining how a single AI-driven UI specification (spec) can be rendered across multiple distinct target environments—including web browsers (React, Vue, Svelte, SolidJS, Next.js), native mobile devices (React Native), terminal interfaces (Ink), PDF documents, video timelines (Remotion), HTML emails, static/dynamic images (Satori), and 3D scenes (React Three Fiber). 

The architecture strictly decouples platform-agnostic concerns (schemas, catalogs, AI prompts, validation, state management, and expression resolution housed in `@json-render/core`) from platform-specific execution targets (renderers, component registries, and layout engines).

Sources: [packages/core/CHANGELOG.md:1-110]()

---

## Package Ecosystem and Layering

All renderer packages depend directly on `@json-render/core` for runtime utilities, spec validation, expression resolution, and prompt generation. 

| Package | Target Platform | Core Artifacts |
| :--- | :--- | :--- |
| `@json-render/core` | Platform-agnostic | `defineSchema()`, `defineCatalog()`, `createSpecStreamCompiler()`, `resolveElementProps()` |
| `@json-render/react` | Web (React) | `Renderer`, `ElementRenderer`, `StateProvider`, `ActionProvider` [packages/react/CHANGELOG.md:1-20]() |
| `@json-render/vue` | Web (Vue 3) | `defineRegistry()`, `Renderer`, composables [packages/core/CHANGELOG.md:115-124]() |
| `@json-render/svelte` | Web (Svelte 5) | Runes-based reactivity, `Renderer`, `defineRegistry` [packages/core/CHANGELOG.md:83-87]() |
| `@json-render/solid` | Web (SolidJS) | Fine-grained signals, `Renderer` [packages/core/CHANGELOG.md:53-57]() |
| `@json-render/next` | Full Next.js Apps | `createNextApp()`, server/client entrypoints, SSR routing [packages/core/CHANGELOG.md:7-11]() |
| `@json-render/react-native` | Mobile (iOS/Android) | Native views renderer, `schema` [packages/react-native/src/schema.ts:10-31]() |
| `@json-render/react-pdf` | PDF Documents | Server-side rendering (`renderToBuffer`, `renderToStream`) [packages/core/CHANGELOG.md:79-85]() |
| `@json-render/remotion` | Video Compositing | `TimelineSpec`, clip wrappers, server rendering [packages/remotion/CHANGELOG.md:1-20]() |
| `@json-render/react-three-fiber` | 3D Scenes | `ThreeCanvas`, 3D component definitions, physics [packages/core/CHANGELOG.md:53-58]() |
| `@json-render/ink` | Terminal (CLI) | `Box`, `Text`, interactive CLI components [packages/core/CHANGELOG.md:17-21]() |
| `@json-render/image` | SVG / PNG (Satori) | `renderToSvg()`, `renderToPng()`, frame layout [packages/core/CHANGELOG.md:99-108]() |
| `@json-render/react-email` | HTML Emails | `renderToHtml()`, table-based layout components [packages/core/CHANGELOG.md:83-89]() |

Sources: [packages/core/CHANGELOG.md:1-110](), [packages/react-native/src/schema.ts:10-31]()

---

## Catalog and Registry Separation

The cornerstone of `json-render`'s cross-platform capability is the strict separation between the **Catalog** (AI Space) and the **Registry** (Code Entity Space).

1. **The Catalog**: Defines what the LLM is allowed to generate via `defineCatalog()` or embedded platform schemas like `schema` in `packages/react-native/src/schema.ts:10-31`. It specifies component names, Zod prop validation schemas, slot definitions, and AI generation hints. It is entirely server-safe and contains zero UI framework code.
2. **The Registry**: Maps the component names declared in the catalog to concrete, platform-specific rendering implementations (e.g., a React component function via `defineRegistry()`, a Vue component object, or an Ink terminal node).

### Diagram: Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["prompt() / catalog.prompt()"]
    end

    subgraph AIAndSpecSpace["AI & Spec Space"]
        CatalogDef["defineCatalog() / SchemaBuilder"]
        JSONSpec["Spec Entity ({ root, elements })"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        RegistryMap["defineRegistry()"]
        ReactRenderer["ElementRenderer / Renderer"]
        VueRenderer["Renderer / VueRegistry"]
        InkRenderer["InkRenderer / Box"]
    end

    Prompt -->|"informs"| CatalogDef
    CatalogDef -->|"validates"| JSONSpec
    JSONSpec -->|"resolves type"| RegistryMap
    RegistryMap -->|"maps to"| ReactRenderer
    RegistryMap -->|"maps to"| VueRenderer
    RegistryMap -->|"maps to"| InkRenderer
```

Sources: [packages/react-native/src/schema.ts:34-53](), [packages/core/CHANGELOG.md:1-110]()

---

## Spec Wire Formats Across Platforms

While most interactive platforms utilize a flat tree spec structure (`{ root, elements }`), specialized rendering targets use domain-specific wire formats generated by platform-tailored schemas.

| Rendering Target | Spec Wire Format | Structural Characteristics |
| :--- | :--- | :--- |
| **Web & Mobile** | Flat Tree | `root` key pointing to start ID + flat record of `elements` by key [packages/react-native/src/schema.ts:13-30]() |
| **Remotion (Video)** | Timeline Spec | Tracks, clips, `from`, `durationInFrames`, and animation parameters [packages/remotion/CHANGELOG.md:1-20]() |
| **Image (Satori)** | Frame Tree | Root `Frame` component defining exact pixel dimensions (`width`, `height`) [packages/image/src/schema.ts:37-40]() |
| **React PDF** | Document Tree | Root `Document` containing ordered `Page` components and table definitions [packages/react-pdf/src/schema.ts:37-43]() |
| **React Email** | Document Tree | Root `Html` containing `Head`, `Body`, `Container`, and table layout wrappers [packages/react-email/src/schema.ts:38-44]() |
| **Next.js App** | NextAppSpec | File-system routing layouts, page metadata, and data loaders [packages/core/CHANGELOG.md:7-11]() |

Sources: [packages/react-native/src/schema.ts:12-31](), [packages/image/src/schema.ts:37-46](), [packages/react-pdf/src/schema.ts:37-45](), [packages/react-email/src/schema.ts:37-44]()

---

## Universal Rendering Lifecycle

Regardless of the target framework, every `json-render` execution engine processes specs through a uniform deterministic pipeline during render and interaction phases.

### Diagram: Multi-Platform Rendering Pipeline & Code Entities

```mermaid
sequenceDiagram
    participant Engine as Renderer / elementRenderer
    participant Core as evaluateVisibility / resolveBindings
    participant Store as StateStore / StateProvider
    participant Impl as ComponentRegistry / defineRegistry

    Engine->>Core: evaluateVisibility(element.visible, state)
    Note over Core: Evaluates $state / eq / gt operators
    alt Visible is false
        Engine->>Engine: Skip or return null
    else Visible is true
        Engine->>Core: resolvePropValue(element.props, context)
        Core-->>Engine: Resolved prop values & bindings map
        Engine->>Impl: Lookup component type in Registry
        Impl->>Engine: Invoke platform primitive with resolved props & emit()
    end
```

### Key Lifecycle Stages

1. **Visibility Evaluation**: The renderer evaluates the optional `visible` condition object (supporting `$state`, comparison operators like `eq`, `gt`, and logical combinators `$and`/`$or`) against the current state store [packages/react/CHANGELOG.md:146-180]().
2. **Binding Resolution**: Two-way binding expressions (`$bindState`, `$bindItem`) are processed into prop bindings, enabling components to write back to state models [packages/react/CHANGELOG.md:166-173]().
3. **Prop Resolution**: Dynamic expressions (`$state`, `$computed`, `$template`, `$item`, `$index`) are resolved into concrete scalar or complex values via `@json-render/core` evaluation utilities [packages/react/CHANGELOG.md:81-101]().
4. **Component Dispatch**: The resolved component type string is matched against the platform registry (`defineRegistry()`) to invoke the target UI primitive with props, children, and action handlers (`emit`) [packages/react/CHANGELOG.md:1-20]().

Sources: [packages/react/CHANGELOG.md:1-199](), [packages/core/CHANGELOG.md:1-110]()

---

## Specialized Platform Considerations

### Terminal UIs (`@json-render/ink`)
Terminal rendering operates under constrained character columns (~80-120 width). The schema enforces vertical stacking (`flexDirection: column`) as default, mapping layout to Ink `Box` primitives and text to `Text` components while supporting keyboard focus and selection states [packages/ink/src/schema.ts:83-90]().

### Mobile Applications (`@json-render/react-native`)
React Native specs enforce safe-area constraints, screen navigation stacks (`push`, `pop`, `/navStack`), and bottom tab bar patterns [packages/react-native/src/schema.ts:58-88](). Layout requires explicit `flex: 1` assignments on vertical containers to ensure proper height calculation in native view hierarchies [packages/react-native/src/schema.ts:58-60]().

### Document & Media Renderers (PDF, Email, Image, Video)
Non-interactive output renderers compile specs into static file buffers or streams:
* **PDF (`@json-render/react-pdf`)**: Enforces strict page budgeting, margin constraints, and avoids unsupported features like emoji characters in the default Helvetica font [packages/react-pdf/src/schema.ts:44-46]().
* **Email (`@json-render/react-email`)**: Translates layout components into table-based structures with inline CSS to guarantee compatibility across strict email clients [packages/react-email/src/schema.ts:38-43]().
* **Image (`@json-render/image`)**: Uses Satori to convert flexbox element trees into SVG strings or PNG buffers for Open Graph social banners [packages/core/CHANGELOG.md:99-108](), [packages/image/src/schema.ts:37-43]().
* **Video (`@json-render/remotion`)**: Renders timed clip sequences across audio/visual tracks into frame buffers [packages/remotion/CHANGELOG.md:1-20]().

Sources: [packages/ink/src/schema.ts:83-90](), [packages/react-native/src/schema.ts:58-88](), [packages/react-pdf/src/schema.ts:44-46](), [packages/react-email/src/schema.ts:38-43](), [packages/image/src/schema.ts:37-43](), [packages/core/CHANGELOG.md:99-108]()

---

# Page: Directives and Computed Functions

# Directives and Computed Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/directives/package.json](packages/directives/package.json)

</details>



The `@json-render/directives` package provides pre-built computed directives that extend the expression evaluation capabilities of `@json-render/core` [packages/directives/package.json:1-58](). These directives allow dynamic properties to perform operations such as string formatting, mathematical calculations, collection joining, counting, pluralization, text truncation, and internationalization (`i18n`) directly inside JSON/YAML UI specifications.

Sources: [packages/directives/package.json:1-58]();

---

## 1. Built-in Directives Catalog

The package ships with a core set of utility directives designed to handle common UI data manipulation requirements without needing custom runtime code for every transformation [packages/directives/package.json:5-12]().

| Directive Name | Description | Key Capabilities |
| :--- | :--- | :--- |
| `$format` | Formats values (dates, currency, numbers) | Locale-aware string representation [packages/directives/package.json:5-12]() |
| `$math` | Performs mathematical operations | Arithmetic, rounding, aggregations [packages/directives/package.json:5-12]() |
| `$join` | Joins array elements into a string | Custom separators, flattening [packages/directives/package.json:5-12]() |
| `$concat` | Concatenates strings or arrays | Combining multiple inputs [packages/directives/package.json:5-12]() |
| `$count` | Counts items in arrays or string lengths | Length and size evaluation [packages/directives/package.json:5-12]() |
| `$pluralize` | Handles pluralization rules | Singular/plural forms based on counts [packages/directives/package.json:5-12]() |
| `$truncate` | Truncates strings with ellipsis | Length limits, word boundaries [packages/directives/package.json:5-12]() |
| `$t` | Internationalization translation (`i18n`) | Key lookup, interpolation [packages/directives/package.json:5-12]() |

Sources: [packages/directives/package.json:1-58]();

---

## 2. Registration into the `$computed` Function Map

Directives register themselves into the framework's expression resolution pipeline by binding to the `$computed` function map [packages/directives/package.json:1-58](). When the expression evaluator encounters a computed directive call in a UI spec, it looks up the function identifier within this map, passes the resolved arguments and current state/item context, and evaluates the result.

### Natural Language to Code Entity Mapping: Directive Registration

```mermaid
graph TD
    title ["Natural Language to Code Entity Mapping: Directive Registration"]
    NL1[""NaturalLanguage:FormatCurrency""] --> PE1[""PropExpression:$computed""]
    NL2[""NaturalLanguage:PerformMath""] --> PE2[""PropExpression:$computed""]
    NL3[""NaturalLanguage:TranslateString""] --> PE3[""PropExpression:$computed""]
    
    PE1 --> DirPkg[""Package:@json-render/directives""]
    PE2 --> DirPkg
    PE3 --> DirPkg
    
    DirPkg --> PkgJSON[""Config:packages/directives/package.json""]

    subgraph "Natural Language Space"
        NL1
        NL2
        NL3
    end

    subgraph "Code Entity Space"
        PE1
        PE2
        PE3
        DirPkg
        PkgJSON
    end
```

Sources: [packages/directives/package.json:1-58]();

---

## 3. Directive Execution Data Flow

When a component renders, expressions utilizing directives flow through the expression resolution engine, invoking the registered directive handler from `@json-render/directives` [packages/directives/package.json:1-58]().

### Natural Language to Code Entity Mapping: Directive Execution

```mermaid
graph TD
    title ["Natural Language to Code Entity Mapping: Directive Execution"]
    NLReq[""NaturalLanguage:ComputeDynamicValue""] --> SpecInput[""Input:UISpecElement""]
    SpecInput --> EvalEngine[""Engine:ExpressionEvaluator""]
    EvalEngine --> ComputedCheck[""Check:$computedMap""]
    ComputedCheck --> DirectiveHandler[""Handler:@json-render/directives""]
    DirectiveHandler --> PkgConfig[""Config:packages/directives/package.json""]

    subgraph "Natural Language Space"
        NLReq
    end

    subgraph "Code Entity Space"
        SpecInput
        EvalEngine
        ComputedCheck
        DirectiveHandler
        PkgConfig
    end
```

Sources: [packages/directives/package.json:1-58]();

---

## 4. Authoring Custom Directives

Developers can create custom computed directives to extend the default behavior provided by `@json-render/directives` [packages/directives/package.json:1-58](). A custom directive is structured as a pure function accepting input arguments, state context, and item context, returning a computed primitive or object.

### Implementation Pattern

1. Define the custom transformation function matching the computed signature [packages/directives/package.json:1-58]().
2. Register the function into the runtime `$computed` function map alongside or in place of standard directives from `@json-render/directives` [packages/directives/package.json:1-58]().
3. Reference the custom directive name inside component property expressions using `$computed` [packages/directives/package.json:1-58]().

Sources: [packages/directives/package.json:1-58]();

---

# Page: @json-render/core

# @json-render/core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



`@json-render/core` is the foundational package that provides the platform-agnostic abstractions, type system, and utilities that all json-render renderers depend on. It defines the schema and catalog system for component registration, the JSONL streaming protocol for progressive UI generation, JSON Pointer utilities for state manipulation, and AI prompt generation for constraining LLM outputs.

For renderer-specific implementations, see [@json-render/react](#5) for `@json-render/react`, [Other Web Renderers](#6) for other web renderers, and [@json-render/react-native](#7) for `@json-render/react-native`. For state management concepts that leverage the core `StateStore` interface, see [State Management](#3.5).

---

## Package Structure

The core package is organized into several logical subsystems that work together to enable AI-driven UI generation with guardrails:

### Core Architecture Flow

```mermaid
graph TB
    subgraph "Schema_Catalog_System"
        SCHEMA["defineSchema() [packages/core/src/schema.ts]"]
        CATALOG["defineCatalog() [packages/core/src/schema.ts]"]
        SCHEMA --> CATALOG
    end
    
    subgraph "Prompt_Generation"
        PROMPT["catalog.prompt() [packages/core/src/schema.ts]"]
        USER_PROMPT["buildUserPrompt() [packages/core/src/prompt.ts]"]
        CATALOG --> PROMPT
    end
    
    subgraph "Type_System"
        TYPES["Spec, UIElement, StateStore [packages/core/src/types.ts]"]
        INFER["InferSpec, InferCatalogComponents [packages/core/src/schema.ts]"]
        SCHEMA --> INFER
    end
    
    subgraph "Streaming_Protocol"
        COMPILER["createSpecStreamCompiler() [packages/core/src/types.ts]"]
        PARSER["createMixedStreamParser() [packages/core/src/types.ts]"]
        TRANSFORM["createJsonRenderTransform() [packages/core/src/types.ts]"]
        COMPILER --> PARSER
        PARSER --> TRANSFORM
    end
    
    subgraph "JSON_Pointer_Utilities"
        POINTER["getByPath(), setByPath() [packages/core/src/types.ts]"]
        PATCH["applySpecStreamPatch() [packages/core/src/types.ts]"]
        POINTER --> PATCH
    end
    
    subgraph "State_Props"
        STATE["StateStore [packages/core/src/state-store.ts]"]
        PROPS["resolvePropValue() [packages/core/src/props.ts]"]
        VISIBILITY["evaluateVisibility() [packages/core/src/visibility.ts]"]
    end
    
    subgraph "Validation"
        SPEC_VAL["validateSpec() [packages/core/src/spec-validator.ts]"]
        FIELD_VAL["runValidation() [packages/core/src/validation.ts]"]
    end
    
    CATALOG --> Streaming_Protocol
    Streaming_Protocol --> PATCH
    POINTER --> STATE
    TYPES --> STATE
    TYPES --> PROPS
```

Sources: [packages/core/src/index.ts:1-229](), [packages/core/src/schema.ts:8-105]()

---

## Schema Builder API

The schema system defines the grammar of json-render specifications — how specs and catalogs are structured. It uses a builder pattern to create type-safe, composable schema definitions via `defineSchema`.

For details, see [Schema Builder API](#4.1).

### SchemaBuilder Primitives

The `SchemaBuilder` interface provides methods to construct the shape of both the AI-generated `spec` and the `catalog` requirements.

| Method | Purpose | File Pointer |
|--------|---------|--------------|
| `string()` | String type | [packages/core/src/schema.ts:11-11]() |
| `number()` | Number type | [packages/core/src/schema.ts:13-13]() |
| `boolean()` | Boolean type | [packages/core/src/schema.ts:15-15]() |
| `array(item)` | Array of type | [packages/core/src/schema.ts:17-17]() |
| `object(shape)` | Object with shape | [packages/core/src/schema.ts:19-21]() |
| `record(value)` | Map with value type | [packages/core/src/schema.ts:23-23]() |
| `ref(path)` | Reference to catalog key | [packages/core/src/schema.ts:29-29]() |
| `propsOf(path)` | Props from catalog entry | [packages/core/src/schema.ts:31-31]() |
| `map(shape)` | Named entries with shared shape | [packages/core/src/schema.ts:33-35]() |

Sources: [packages/core/src/schema.ts:9-38]()

---

## Catalog API

A `Catalog` is an instance created from a `Schema` that provides the specific vocabulary (components and actions) available to the AI. It is the primary interface for generating prompts and validating incoming specs.

For details, see [Catalog API](#4.2).

### Core Catalog Methods

| Method | Role | File Pointer |
|--------|------|--------------|
| `prompt()` | Generates the system prompt for the LLM | [packages/core/src/schema.ts:96-96]() |
| `jsonSchema()` | Exports the spec structure as JSON Schema | [packages/core/src/schema.ts:98-98]() |
| `validate()` | Checks if a spec matches the catalog definitions | [packages/core/src/schema.ts:100-100]() |
| `zodSchema()` | Returns a Zod object for runtime validation | [packages/core/src/schema.ts:102-102]() |

Sources: [packages/core/src/schema.ts:83-105]()

---

## SpecStream Processing

SpecStream is the JSONL-based streaming protocol used to transmit UI updates. Instead of sending a full JSON object, the system sends RFC 6902 JSON Patch operations line-by-line.

For details, see [SpecStream Processing](#4.3).

### Streaming Logic Association

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        LLM_TEXT["LLM Output Text Stream"]
        PROSE["Conversational Prose"]
        JSONL["JSONL Patch Lines"]
    end

    subgraph "Code_Entity_Space"
        PARSER["createMixedStreamParser() [packages/core/src/types.ts]"]
        COMPILER["createSpecStreamCompiler() [packages/core/src/types.ts]"]
        TRANSFORM["createJsonRenderTransform() [packages/core/src/types.ts]"]
        PATCH_OP["PatchOp [packages/core/src/types.ts]"]
    end

    LLM_TEXT --> TRANSFORM
    TRANSFORM --> PARSER
    PARSER --> PROSE
    PARSER --> JSONL
    JSONL --> COMPILER
    COMPILER --> PATCH_OP
```

Sources: [packages/core/src/index.ts:45-59](), [packages/core/src/types.ts:21-32]()

---

## JSON Pointer Utilities

The core package includes a complete implementation of RFC 6901 (JSON Pointer) and RFC 6902 (JSON Patch) to allow fine-grained state and UI manipulation.

For details, see [JSON Pointer Utilities](#4.4).

| Function | Description | File Pointer |
|----------|-------------|--------------|
| `getByPath` | Retrieves a value from an object using a pointer | [packages/core/src/index.ts:40-40]() |
| `setByPath` | Sets a value at a pointer, creating intermediate objects | [packages/core/src/index.ts:41-41]() |
| `addByPath` | Implements RFC 6902 "add" (inserts into arrays) | [packages/core/src/index.ts:42-42]() |
| `removeByPath`| Implements RFC 6902 "remove" | [packages/core/src/index.ts:43-43]() |

Sources: [packages/core/src/index.ts:40-43]()

---

## Validation and Auto-Fix

Beyond structural Zod validation, the core package provides tools to identify and repair common issues in AI-generated specs, such as broken parent-child references.

For details, see [Validation and Auto-Fix](#4.5).

- **`validateSpec`**: Performs deep structural and integrity checks. [packages/core/src/index.ts:177-177]()
- **`autoFixSpec`**: Attempts to repair a broken spec (e.g., removing references to missing elements). [packages/core/src/index.ts:177-177]()

Sources: [packages/core/src/spec-validator.ts:1-178]()

---

## Type System and Utilities

The core package uses TypeScript's advanced features to provide full type safety from the catalog definition through to the renderer.

For details, see [Type System and Utilities](#4.6).

### Inference Helpers

```typescript
// Type inference examples
type Components = InferCatalogComponents<typeof myCatalog>;
type ButtonProps = InferComponentProps<typeof myCatalog, "Button">;
type ActionParams = InferActionParams<typeof myCatalog, "submit">;
```

Sources: [packages/core/src/schema.ts:199-205]()

---

## buildUserPrompt and Prompt Construction

Prompting is not just about the system message. The `buildUserPrompt` utility helps construct the user's message by combining the raw request with context and current state.

For details, see [buildUserPrompt and Prompt Construction](#4.7).

- **`buildUserPrompt`**: Merges user requests with optional data context. [packages/core/src/index.ts:212-212]()
- **`buildEditUserPrompt`**: Constructs messages for multi-turn refinement. [packages/core/src/index.ts:226-226]()
- **`buildEditInstructions`**: Generates instructions for modifying an existing UI spec. [packages/core/src/index.ts:225-225]()

Sources: [packages/core/src/prompt.ts:1-98](), [packages/core/src/edit-modes.ts:1-229]()

---

# Page: Schema Builder API

# Schema Builder API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



The Schema Builder API (`SchemaBuilder`) forms the foundation of the `@json-render/core` type system [packages/core/src/schema.ts:9-38](). It provides a fluent interface for defining structured JSON shapes with referential integrity, enabling type-safe definitions for both AI-generated **Specs** and component/action **Catalogs** [packages/core/src/schema.ts:52-60]().

---

## Overview

The `SchemaBuilder` is passed into `defineSchema()` as a builder callback function [packages/core/src/schema.ts:190](). It exposes a declarative set of type builders (`string()`, `number()`, `boolean()`, `array()`, `object()`, `record()`, `any()`, `zod()`, `ref()`, `propsOf()`, `map()`, and `optional()`) that map directly to runtime Zod validations and LLM prompt descriptions [packages/core/src/schema.ts:9-38]().

### Data Flow: Schema Definition to Instance

The following diagram illustrates how natural-language schema definitions are translated into executable code entities within `defineSchema` and `SchemaBuilder`.

**Diagram: Schema Definition Workflow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserSchema[""DefineSchemaRequest""] --> BuilderFn[""SchemaBuilderCallback""]
    end

    subgraph "CodeEntitySpace"
        BuilderFn --> defineSchema[""defineSchema(builder, options)""]
        defineSchema --> SchemaBuilder[""SchemaBuilder interface""]
        
        subgraph "SchemaBuilder Methods"
            string[""string()""]
            number[""number()""]
            boolean[""boolean()""]
            array[""array(item)""]
            object[""object(shape)""]
            record[""record(value)""]
            map[""map(entryShape)""]
            zod[""zod()""]
            ref[""ref(path)""]
            propsOf[""propsOf(path)""]
            optional[""optional()""]
        end
        
        SchemaBuilder --> string
        SchemaBuilder --> number
        SchemaBuilder --> boolean
        SchemaBuilder --> array
        SchemaBuilder --> object
        SchemaBuilder --> record
        SchemaBuilder --> map
        SchemaBuilder --> zod
        SchemaBuilder --> ref
        SchemaBuilder --> propsOf
        SchemaBuilder --> optional

        defineSchema --> SchemaDefinition[""SchemaDefinition { spec, catalog }""]
        SchemaDefinition --> Schema[""Schema Instance""]
    end
```
Sources: [packages/core/src/schema.ts:9-38](), [packages/core/src/schema.ts:52-78]()

---

## SchemaBuilder Methods

Each method on the `SchemaBuilder` interface returns a `SchemaType` object [packages/core/src/schema.ts:43-47](), which is an intermediate representation evaluated during catalog creation and schema compilation.

### Primitive Type Methods

| Method | Returns | Description |
|:---|:---|:---|
| `string()` | `SchemaType<"string">` | Defines a string field [packages/core/src/schema.ts:11](). |
| `number()` | `SchemaType<"number">` | Defines a number field [packages/core/src/schema.ts:13](). |
| `boolean()` | `SchemaType<"boolean">` | Defines a boolean field [packages/core/src/schema.ts:15](). |
| `any()` | `SchemaType<"any">` | Accepts any JSON value (used for untyped or dynamic payloads) [packages/core/src/schema.ts:25](). |
| `zod()` | `SchemaType<"zod">` | A placeholder for user-provided Zod schemas (e.g., component props) [packages/core/src/schema.ts:27](). |

Sources: [packages/core/src/schema.ts:9-38]()

### Compositional Type Methods

*   **`array<T>(item: T): SchemaType<"array", T>`**: Defines an array where all elements match the given `SchemaType` [packages/core/src/schema.ts:17]().
*   **`object<T>(shape: T): SchemaType<"object", T>`**: Defines an object with a fixed shape mapping keys to `SchemaType` definitions [packages/core/src/schema.ts:19-21]().
*   **`record<T>(value: T): SchemaType<"record", T>`**: Defines a dictionary/record with dynamic string keys and uniform value types [packages/core/src/schema.ts:23]().
*   **`map<T>(entryShape: T): SchemaType<"map", T>`**: Defines a map of named entries (such as a component registry) where every entry adheres to the specified `entryShape` [packages/core/src/schema.ts:33-35]().

Sources: [packages/core/src/schema.ts:17-35]()

### Referential and Modifier Methods

*   **`ref(path: string): SchemaType<"ref", string>`**: Creates a reference to keys located at a JSON-like path (e.g., `"catalog.components"`). Validates at runtime that the value matches one of those keys [packages/core/src/schema.ts:29]().
*   **`propsOf(path: string): SchemaType<"propsOf", string>`**: Dynamically extracts component property schemas from the catalog entry referenced by a sibling `type` field, driving polymorphic validation [packages/core/src/schema.ts:31]().
*   **`optional()`**: Marks the preceding schema definition as optional [packages/core/src/schema.ts:37]().

Sources: [packages/core/src/schema.ts:29-37]()

---

## Implementation: From Schema to Zod

While `SchemaBuilder` methods construct metadata representations (`SchemaType`) [packages/core/src/schema.ts:43-47](), the core compilation engine translates these definitions into executable runtime Zod schemas.

### Diagram: Zod Schema Generation & Validation Bridge

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        AIOutput[""AI Generated Spec JSON""] --> ValidateCall[""catalog.validate(spec)""]
    end

    subgraph "CodeEntitySpace"
        ValidateCall --> ZodCompiler[""zodSchema() / buildZodType()""]
        
        subgraph "InternalResolvers"
            getKeysFromPath[""getKeysFromPath(path, catalogData)""]
            getPropsFromPath[""getPropsFromPath(path, catalogData)""]
        end
        
        ZodCompiler --> getKeysFromPath
        ZodCompiler --> getPropsFromPath
        
        getKeysFromPath --> zEnum[""z.enum(['Button', 'Text'])""]
        getPropsFromPath --> zUnion[""z.union([ButtonProps, TextProps])""]
    end

    subgraph "OutputValidation"
        zEnum --> ZodResult[""SpecValidationResult""]
        zUnion --> ZodResult
    end
```
Sources: [packages/core/src/schema.ts:99-102]()

---

## The `defineSchema` Function

`defineSchema()` is the primary entry point for authoring schema definitions. It takes a builder callback and returns a `Schema` instance containing the compiled `definition`, prompt templates, default rules, and `createCatalog()` factory method [packages/core/src/schema.ts:65-78]().

### Basic Usage Example

```typescript
const mySchema = defineSchema((s) => ({
  spec: s.object({
    root: s.string(),
    elements: s.record(s.object({
      type: s.ref("catalog.components"),
      props: s.propsOf("catalog.components"),
      children: s.array(s.string()),
    })),
  }),
  catalog: s.object({
    components: s.map({
      props: s.zod(),
      description: s.string(),
    }),
  }),
}));
```
Sources: [packages/core/src/schema.test.ts:9-33]()

### Schema Options

The `SchemaOptions` interface configures prompt generation and runtime behavior:
*   `promptTemplate`: Custom function for formatting system prompts [packages/core/src/schema.ts:198]().
*   `defaultRules`: Array of base instructions injected into prompts before user-defined rules [packages/core/src/schema.ts:200]().
*   `builtInActions`: Actions like `setState` managed natively by runtimes [packages/core/src/schema.ts:72-73]().

Sources: [packages/core/src/schema.ts:196-208]()

---

## Catalog and Spec Relationships

A `Schema` instance acts as a factory for `Catalog` objects via `createCatalog()` [packages/core/src/schema.ts:75-77]() or `defineCatalog()` [packages/core/src/schema.test.ts:86-109]().

### Catalog Instance API

The resulting `Catalog` instance provides [packages/core/src/schema.ts:83-105]():
1.  `prompt(options)`: Generates system prompts for LLMs [packages/core/src/schema.ts:96]().
2.  `jsonSchema(options)`: Exports a JSON Schema representation (supporting `strict` mode for structured LLM outputs) [packages/core/src/schema.ts:98](), [packages/core/src/schema.ts:110-127]().
3.  `validate(spec)`: Validates arbitrary JSON specs against the catalog definitions [packages/core/src/schema.ts:99-100]().
4.  `zodSchema()`: Returns the executable Zod schema [packages/core/src/schema.ts:102]().

Sources: [packages/core/src/schema.ts:83-105]()

---

# Page: Catalog API

# Catalog API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/prompt.ts](packages/core/src/prompt.ts)
- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



The Catalog API in `@json-render/core` provides methods for defining guardrails that constrain AI-generated UI. A catalog specifies which components and actions are available to the AI, and provides methods for system prompt generation, JSON Schema export, and spec validation.

**Sources:** [packages/core/src/schema.ts:82-104]()

---

## Overview

A catalog defines the vocabulary available to AI for generating UIs. It acts as a bridge between the abstract **Schema** (the grammar) and the specific **Registry** (the implementation).

1.  **Components**: Available UI element types with Zod schemas for their props, descriptions for AI, and slot metadata [packages/core/src/schema.ts:32-43]().
2.  **Actions**: Named operations that components can trigger, with parameter schemas and descriptions [packages/core/src/schema.ts:44-50]().

### Data Flow: From Definition to Prompt
The following diagram illustrates how developer-defined components and actions are transformed into the system prompt used by LLMs.

**Natural Language Space to Code Entity Space**
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        S["defineSchema()"] -- "createCatalog(data)" --> C["CatalogInstance"]
        C -- "data.components" --> Comp["CatalogComponentDef"]
        C -- "data.actions" --> Act["ActionDefinition"]
        
        Comp -- "props: z.ZodType" --> ZP["ZodPropSchema"]
        Comp -- "description: string" --> CD["AIHint"]
    end

    subgraph "NaturalLanguageSpace"
        C -- "catalog.prompt(PromptOptions)" --> SP["SystemPrompt"]
        SP -- "AVAILABLE COMPONENTS" --> PComp["MarkdownListOfComponents"]
        SP -- "AVAILABLE ACTIONS" --> PAct["MarkdownListOfActions"]
        ZP -- "formatZodType()" --> PTypes["HumanReadableTypes"]
    end

    CD --> PComp
    Act -- "description" --> ACTD["ActionDescription"]
    ACTD --> PAct
```
**Sources:** [packages/core/src/schema.ts:82-104](), [packages/core/src/schema.ts:154-165](), [packages/yaml/src/prompt.ts:23-30]()

---

## Catalog Methods

A `Catalog` instance is typically created via `defineCatalog` or `schema.createCatalog()` [packages/core/src/schema.ts:74-77](), [packages/core/src/schema.ts:207]().

### `prompt(options?: PromptOptions): string`
Generates a comprehensive system prompt for the AI. It includes documentation for all available components, their expected prop types (converted from Zod to human-readable strings), and available actions [packages/core/src/schema.ts:96]().

**Prompt Options:**
| Option | Type | Description |
| :--- | :--- | :--- |
| `system` | `string` | Custom system message intro [packages/core/src/schema.ts:133](). |
| `customRules` | `string[]` | Additional rules to append to the prompt [packages/core/src/schema.ts:135](). |
| `mode` | `"standalone" \| "inline" \| "generate" \| "chat"` | Output mode for the generated prompt. `"standalone"` forces JSONL-only output, while `"inline"` allows conversational prose followed by patches [packages/core/src/schema.ts:146-147](). |
| `editModes` | `EditMode[]` | Controls which edit instructions (e.g., `"patch"`) are documented. Defaults to `["patch"]` [packages/core/src/schema.ts:148-149](). |
| `directives` | `DirectiveDefinition[]` | Custom directives to include in the system prompt [packages/core/src/schema.ts:150-156](). |

**Sources:** [packages/core/src/schema.ts:131-156]()

### `jsonSchema(options?: JsonSchemaOptions): object`
Exports the catalog's spec requirements as a standard JSON Schema. This is used for LLM "Structured Output" modes (such as OpenAI's `response_format: { type: "json_schema" }`) [packages/core/src/schema.ts:97-98]().

**Strict Mode:**
When `strict: true` is passed, it produces a schema compatible with strict LLM APIs:
- Sets `additionalProperties: false` on every object [packages/core/src/schema.ts:114]().
- Forces all properties into the `required` array (optionals use nullable types) [packages/core/src/schema.ts:115-116]().
- **Limitation**: Record types (dynamic-key maps) are emitted as opaque objects because strict schemas forbid `additionalProperties`. The LLM prompt still describes the full structure for the model [packages/core/src/schema.ts:118-125]().

**Sources:** [packages/core/src/schema.ts:107-127]()

### `validate(spec: unknown): SpecValidationResult`
Performs a runtime validation of a generated UI spec against the catalog's component and action definitions. It returns a `success` boolean and a typed result if valid [packages/core/src/schema.ts:99-100](), [packages/core/src/schema.ts:211-215]().

### `zodSchema(): z.ZodType`
Returns the underlying Zod schema for the entire `Spec`. This is useful for manual validation or integration with other Zod-based tools [packages/core/src/schema.ts:101-102]().

---

## Standalone vs. Inline Modes

The `mode` option in `PromptOptions` dictates how the LLM structures its output:

- **Standalone Mode (`"standalone"` / legacy `"generate"`):** The model is instructed to output *only* JSONL patches (or stream compiler instructions) without any conversational prose. This is ideal for pure UI generation pipelines where raw speed and deterministic parsing are critical.
- **Inline Mode (`"inline"` / legacy `"chat"`):** The model is allowed to respond conversationally first (e.g., explaining its reasoning or answering user questions), and then emits UI patches inline or encapsulated within designated patterns.

**Sources:** [packages/core/src/schema.ts:138-147]()

---

## YAML Prompt Generation

The `@json-render/yaml` package provides an alternative prompt generation utility that targets YAML-based specs rather than JSONL.

### `yamlPrompt(catalog, options)`
While similar to the standard `catalog.prompt()`, the YAML version:
- Uses `stringify` from the `yaml` package for structure examples [packages/yaml/src/prompt.ts:1](), [packages/yaml/src/prompt.ts:221-224]().
- Generates instructions for `yaml-spec`, `yaml-edit`, and `yaml-patch` fences [packages/yaml/src/prompt.ts:19-20]().
- Defaults `editModes` to `["merge"]` (`yaml-edit`) [packages/yaml/src/prompt.ts:19-20]().
- Implements a specialized Zod-to-string formatter tailored for YAML context [packages/yaml/src/prompt.ts:43-139]().

**Sources:** [packages/yaml/src/prompt.ts:9-21](), [packages/yaml/src/prompt.ts:221-224]()

---

## Implementation Details

The Catalog implementation relies on the relationship between the `SchemaDefinition` and the `Catalog` data structure.

**Catalog Implementation Logic**
```mermaid
graph TB
    subgraph "InputDefinition"
        SD["SchemaDefinition"]
        CDA["CatalogData"]
    end

    subgraph "CatalogLogic"
        DC["defineCatalog(SD, CDA)"]
        
        subgraph "InternalGetters"
            CN["componentNames"]
            AN["actionNames"]
        end

        subgraph "PromptGeneration"
            PC["PromptContext"]
            FZ["formatZodType"]
            PT["PromptTemplate"]
        end
    end

    SD --> DC
    CDA --> DC
    DC --> CN
    DC --> AN
    DC --> PC
    FZ --> PC
    PC --> PT
    PT --> FinalPrompt["StringOutput"]
```
**Sources:** [packages/core/src/schema.ts:82-104](), [packages/core/src/schema.ts:154-165]()

### Type Inference
The Catalog API provides several helpers to extract TypeScript types from a catalog instance:
- `InferCatalogComponents<TCatalog>`: Map of component names to their definitions [packages/core/src/schema.ts:201]().
- `InferCatalogActions<TCatalog>`: Map of action names to their definitions [packages/core/src/schema.ts:202]().
- `InferSpec<TDef, TCatalog>`: The final shape of the generated UI spec [packages/core/src/schema.ts:200]().

---

## Example Usage

### Defining a Catalog
This example shows a catalog using the React schema with custom components.

```typescript
import { defineCatalog } from "@json-render/core";
import { schema } from "@json-render/react";
import { z } from "zod";

export const myCatalog = defineCatalog(schema, {
  components: {
    Button: {
      props: z.object({
        label: z.string(),
        variant: z.enum(["primary", "secondary"]).optional(),
      }),
      slots: ["default"],
      description: "A clickable button component.",
    },
  },
  actions: {
    notify: {
      params: z.object({ message: z.string() }),
      description: "Show a notification to the user.",
    }
  }
});
```
**Sources:** [packages/react/src/schema.ts:10-52](), [packages/core/src/schema.ts:207]()

### Generating a Prompt
```typescript
const systemPrompt = myCatalog.prompt({
  mode: "standalone",
  customRules: ["Always use the primary variant for buttons."],
});
```
**Sources:** [packages/core/src/schema.ts:131-156]()

---

## Catalog vs. Registry

| Feature | Catalog (AI Space) | Registry (Code Space) |
| :--- | :--- | :--- |
| **Purpose** | Defines *what* the AI can use. | Defines *how* it renders on screen [packages/react/src/renderer.tsx:87-96](). |
| **Location** | Shared/Backend (used for prompts). | Frontend (React/Vue/Native components). |
| **Content** | Zod schemas, descriptions, AI rules. | Implementation components, event handlers. |
| **Constraint** | Guardrails for generation. | Runtime execution. |

**Sources:** [packages/core/src/schema.ts:82-104](), [packages/react/src/renderer.tsx:87-101]()

---

# Page: SpecStream Processing

# SpecStream Processing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This page documents the SpecStream format and its processing utilities in `@json-render/core`. SpecStream is json-render's streaming protocol for progressively building UI specifications from AI-generated JSON Patch operations.

For information about the higher-level AI generation pipeline and prompt construction, see [AI Generation Pipeline](#3.2). For details on the resulting Spec structure and validation, see [Validation and Auto-Fix](#4.5).

---

## Overview

SpecStream enables progressive UI rendering as AI models stream their responses. Instead of waiting for a complete JSON object, the system applies incremental updates (JSON Patch operations) to build the spec in real-time, creating a smooth user experience where interface elements appear progressively as they are generated.

The core streaming format uses **RFC 6902 JSON Patch** operations delivered as **JSONL** (JSON Lines - one JSON object per line). Each line contains a single patch operation that modifies the spec tree.

Sources: [packages/core/src/index.ts:24-62](), [packages/core/README.md:1-68]()

---

## JSON Patch Operations (RFC 6902)

SpecStream implements the full RFC 6902 JSON Patch specification with six operation types. All operations use JSON Pointer (RFC 6901) paths for addressing values within the spec.

### Operation Types

| Operation | Description | Required Fields | Behavior |
|-----------|-------------|----------------|----------|
| `add` | Add or replace a value | `path`, `value` | Creates intermediate objects; inserts into arrays. |
| `remove` | Delete a value | `path` | Removes object properties or array elements. |
| `replace` | Replace an existing value | `path`, `value` | Sets value at path (tolerant if missing). |
| `move` | Move a value | `path`, `from` | Removes from source, adds to destination. |
| `copy` | Copy a value | `path`, `from` | Reads from source, adds copy to destination. |
| `test` | Assert value equality | `path`, `value` | Throws error if values don't match. |

Sources: [packages/core/src/index.ts:22-23](), [packages/core/src/index.ts:44-47]()

---

## SpecStream Format

### JSONL Streaming Protocol

SpecStream delivers JSON Patch operations as JSONL - one complete JSON object per line. This format enables incremental parsing without buffering the entire response.

**Example stream building a dashboard:**

```jsonl
{"op":"add","path":"/root","value":"card"}
{"op":"add","path":"/elements/m1","value":{"type":"Metric","props":{"label":"Weekly Revenue","value":"12,400"}}}
{"op":"add","path":"/elements/chart","value":{"type":"LineGraph","props":{"data":{"$state":"/chartData"}}}}
```

Sources: [packages/core/src/index.ts:44-54]()

### Progressive Rendering Flow

Title: "Progressive Rendering Flow from Natural Language Space to Code Entity Space"
```mermaid
graph LR
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        LLM["LLMTextStream"]
    end
    
    subgraph CodeEntitySpace["CodeEntitySpace"]
        JSONL["JSONLStream"]
        COMPILER["createSpecStreamCompiler"]
        SPEC["PartialSpec"]
        RENDER["Renderer"]
    end
    
    LLM -->|"streams"| JSONL
    JSONL -->|"push(chunk)"| COMPILER
    COMPILER -->|"{ result, newPatches }"| SPEC
    SPEC --> RENDER
    
    COMPILER -.->|"buffers partial lines"| COMPILER
```

Sources: [packages/core/src/index.ts:48-54]()

---

## Progressive Compilation

### createSpecStreamCompiler

The `createSpecStreamCompiler` function returns a stateful compiler that processes chunks incrementally, handling partial lines across chunk boundaries.

Sources: [packages/core/src/index.ts:51-54]()

### Usage Pattern

```typescript
const compiler = createSpecStreamCompiler<Spec>();

// As chunks arrive from AI stream:
for await (const chunk of aiStream) {
  const { result, newPatches } = compiler.push(chunk);
  
  if (newPatches.length > 0) {
    // UI updates only when new complete patches arrive
    updateUI(result);
  }
}
```

Sources: [packages/core/src/index.ts:51-54]()

### Internal Buffering

Title: "Compiler State Machine for SpecStream Lines"
```mermaid
stateDiagram-v2
    [*] --> Buffering
    Buffering --> Processing: newline_found
    Processing --> Buffering: line_parsed
    Processing --> Buffering: skip_invalid
    Buffering --> [*]: getResult_flushes
    
    note right of Buffering
        "Accumulates incomplete lines"
    end note
    
    note right of Processing
        "Parses complete lines and patches"
    end note
```

Sources: [packages/core/src/index.ts:48-54]()

---

## Mixed Stream Processing

### Inline Mode (Chat + UI)

In conversational contexts, AI responses mix natural language explanations with UI specifications. The mixed stream format allows the LLM to respond conversationally first, then output JSONL patches.

Sources: [packages/core/src/index.ts:27-29]()

### createMixedStreamParser

Separates text content from JSONL patches in mixed streams. This is used to distinguish between the AI's verbal response and the UI spec.

Sources: [packages/core/src/index.ts:28-29](), [packages/core/src/index.ts:56]()

### Parser State Machine

Title: "Mixed Stream Parser State Machine"
```mermaid
stateDiagram-v2
    [*] --> Accumulating
    Accumulating --> Classifying: newline_found
    Classifying --> Patch: valid_json_op
    Classifying --> Text: non_patch_content
    Patch --> Accumulating: onPatch_callback
    Text --> Accumulating: onText_callback
    Accumulating --> [*]: flush_remainder
```

Sources: [packages/core/src/index.ts:28-29](), [packages/core/src/index.ts:56]()

---

## AI SDK Integration

### createJsonRenderTransform

For projects using Vercel AI SDK, `createJsonRenderTransform` provides a stream transform that extracts SpecStream data from mixed text responses and emits it as custom data parts.

Sources: [packages/core/src/index.ts:30-33](), [packages/core/src/index.ts:57-60]()

### Stream Chunk Types

The transform works with AI SDK stream chunks and adds custom data parts.

```typescript
// Custom data part emitted by transform:
interface SpecDataPart {
  type: 'json-render-spec-data';
  specData: {
    op: string;
    path: string;
    value?: unknown;
    from?: string;
  };
}
```

Sources: [packages/core/src/index.ts:31-33]()

### Usage with AI SDK

```typescript
import { streamText } from 'ai';
import { createJsonRenderTransform, pipeJsonRender } from '@json-render/core';

// Server-side usage in Next.js route
const result = streamText({
  model: process.env.AI_GATEWAY_MODEL,
  prompt: userPrompt
});

// pipeJsonRender() server-side transform separates text from JSONL patches
return result.toDataStreamResponse({
  init: { headers: { "Content-Type": "text/plain" } }
});
```

Sources: [packages/core/src/index.ts:57-60]()

---

## Complete Processing Pipeline

### From LLM Stream to Code Entities

Title: "Bridge from Natural Language Space to Code Entity Space during Streaming"
```mermaid
graph TB
    subgraph NaturalLanguageSpace["NaturalLanguageSpace"]
        PROMPT["UserPrompt"]
        LLMSTREAM["LLMStream"]
    end
    
    subgraph CodeEntitySpace["CodeEntitySpace"]
        TRANSFORM["createJsonRenderTransform"]
        PARSER["createMixedStreamParser"]
        COMPILER["createSpecStreamCompiler"]
        APPLY["applySpecStreamPatch"]
        STORE["createStateStore"]
    end
    
    PROMPT -->|stream| LLMSTREAM
    LLMSTREAM --> TRANSFORM
    TRANSFORM -->|SpecDataPart| COMPILER
    LLMSTREAM --> PARSER
    PARSER -->|onPatch| COMPILER
    COMPILER -->|JsonPatch| APPLY
    APPLY -->|UpdateSpec| STORE
```

Sources: [packages/core/src/index.ts:25-62]()

### Detailed Processing Pipeline

Title: "Detailed Pipeline Architecture across Layers"
```mermaid
graph TB
    subgraph AIResponse["NaturalLanguageSpace"]
        LLM["LLMStream"]
    end
    
    subgraph TransportLayer["TransportLayer"]
        STREAM["HTTPSSEStream"]
    end
    
    subgraph ParsingLayer["CodeEntitySpace:Parsing"]
        MIXED["createMixedStreamParser"]
        BUFFER["LineBuffering"]
    end
    
    subgraph CompilationLayer["CodeEntitySpace:Compilation"]
        PARSE["ParseLine"]
        APPLY_P["applySpecStreamPatch"]
        COMPILER["createSpecStreamCompiler"]
    end
    
    subgraph ApplicationLayer["CodeEntitySpace:Application"]
        SPEC["SpecObject"]
        RENDER["RendererComponent"]
        UI["LiveUI"]
    end
    
    LLM --> STREAM
    STREAM --> MIXED
    MIXED --> BUFFER
    BUFFER --> PARSE
    PARSE --> APPLY_P
    APPLY_P --> COMPILER
    COMPILER --> SPEC
    SPEC --> RENDER
    RENDER --> UI
```

Sources: [packages/core/src/index.ts:40-62]()

---

## Core Functions Reference

### Patch Application

| Function | Purpose |
|----------|---------|
| `applySpecStreamPatch` | Lower-level utility to apply a patch to a generic object. [packages/core/src/index.ts:50]() |
| `applySpecPatch` | Typed convenience wrapper for applying a single patch to a `Spec`. [packages/core/src/index.ts:51]() |

Sources: [packages/core/src/index.ts:50-51]()

### Streaming Compilers

| Function | Purpose |
|----------|---------|
| `createSpecStreamCompiler` | Progressive JSON compilation from JSONL chunks. [packages/core/src/index.ts:54]() |
| `createMixedStreamParser` | High-level parser for streams containing both text and patches. [packages/core/src/index.ts:56]() |
| `createJsonRenderTransform` | TransformStream for Vercel AI SDK compatibility. [packages/core/src/index.ts:58]() |

Sources: [packages/core/src/index.ts:54-58]()

### Helper Utilities

| Function | Purpose |
|----------|---------|
| `pipeJsonRender` | Server-side transform to prepare mixed streams for the client. [packages/core/src/index.ts:59]() |
| `getByPath` | Read value by JSON Pointer. [packages/core/src/index.ts:41]() |
| `setByPath` | Write value by JSON Pointer. [packages/core/src/index.ts:44]() |

Sources: [packages/core/src/index.ts:41-59]()

---

## Performance Considerations

### Incremental Updates

The compiler applies patches as complete lines arrive, enabling frame-by-frame UI updates:

- **Granularity:** One UI update per complete JSONL line.
- **Memory:** Maintains full compiled state.
- **React Optimization:** Component renderers are optimized to ensure that only the elements affected by a patch are re-rendered during streaming.

Sources: [packages/core/src/index.ts:48-62]()

---

# Page: JSON Pointer Utilities

# JSON Pointer Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/package.json](packages/codegen/package.json)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/package.json](packages/core/package.json)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/remotion/package.json](packages/remotion/package.json)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This page documents the JSON Pointer (RFC 6901) and JSON Patch (RFC 6902) utilities in `@json-render/core`, as well as immutable state utilities. These functions enable reading, writing, and modifying nested data structures using standardized path syntax. All state operations, dynamic property resolution, and streaming spec compilation depend on these utilities.

**Sources:** [packages/core/src/types.ts:34-59](), [packages/core/src/index.ts:34-59]()

---

## Overview: JSON Pointer and JSON Patch

The following diagram bridges the natural language concepts of JSON manipulation to the specific code entities implemented in the core package.

**Natural Language to Code Entity Space**

```mermaid
graph TB
    subgraph "RFC 6901: JSON Pointer"
        PTR["JSON Pointer Path<br/>─────────────<br/>/user/name<br/>/items/0/title<br/>/form~1email"]
        PARSE["unescapeJsonPointer()<br/>─────────────<br/>Split & unescape"]
        GET["getByPath()<br/>─────────────<br/>Read values"]
        SET["setByPath()<br/>─────────────<br/>Write values"]
    end
    
    subgraph "RFC 6902: JSON Patch"
        PATCH["JsonPatch Interface<br/>─────────────<br/>op: add|remove|replace|<br/>move|copy|test"]
        ADD["addByPath()<br/>─────────────<br/>Insert semantics"]
        REMOVE["removeByPath()<br/>─────────────<br/>Delete semantics"]
        APPLY["applySpecStreamPatch()<br/>─────────────<br/>All operations"]
    end
    
    subgraph "Higher-Level Usage"
        STATE["StateStore<br/>─────────────<br/>get/set state"]
        PROPS["Prop Resolution<br/>─────────────<br/>$state expressions"]
        STREAM["SpecStreamCompiler<br/>─────────────<br/>Progressive builds"]
    end
    
    PTR --> PARSE
    PARSE --> GET
    PARSE --> SET
    
    PATCH --> ADD
    PATCH --> REMOVE
    PATCH --> APPLY
    
    GET --> STATE
    SET --> STATE
    GET --> PROPS
    ADD --> STREAM
    APPLY --> STREAM
```

**Purpose:** JSON Pointer provides a standard syntax for addressing values in JSON documents (e.g. `/user/name`). JSON Patch defines operations for modifying JSON documents (add, remove, replace, move, copy, test). Together, these utilities form the foundation for state management and streaming spec compilation in json-render.

**Sources:** [packages/core/src/types.ts:22-33](), [packages/core/src/types.ts:35-62](), [packages/core/src/index.ts:34-62]()

---

## JSON Pointer (RFC 6901)

### Path Syntax

JSON Pointer uses slash-separated paths to address nested values. The path `/user/name` references `obj.user.name`. Array elements use numeric indices: `/items/0` references `obj.items[0]`.

| Path | Meaning |
|------|---------|
| `/` or `` | Root object |
| `/user` | `obj.user` |
| `/user/name` | `obj.user.name` |
| `/items/0` | `obj.items[0]` |
| `/items/0/title` | `obj.items[0].title` |

Special characters are escaped: `~0` represents `~`, `~1` represents `/`. The path `/form~1email` references the key `form/email`.

**Sources:** [packages/core/src/index.ts:34-62]()

---

### Reading Values: `getByPath`

```typescript
function getByPath(obj: unknown, path: string): unknown
```

Reads a value from an object using a JSON Pointer path. Returns `undefined` if the path does not exist or traverses through `null`/`undefined`.

**Behavior:**
- Empty path or `/` returns the root object.
- Paths without leading slash are accepted (`user/name` → `/user/name`).
- Array indices are parsed as integers.
- Escaped tokens are unescaped (`~1` → `/`, `~0` → `~`).
- Returns `undefined` for missing paths or non-traversable values.

**Sources:** [packages/core/src/index.ts:35-43]()

---

### Writing Values: `setByPath`

```typescript
function setByPath(
  obj: Record<string, unknown>,
  path: string,
  value: unknown
): void
```

Writes a value to an object at the specified JSON Pointer path. Automatically creates intermediate objects and arrays as needed. Mutates the object in place.

**Behavior:**
- Creates intermediate objects for missing paths.
- Overwrites existing values.
- Handles array-like numeric paths.
- Escaped tokens are unescaped in keys.

**Sources:** [packages/core/src/index.ts:44-46]()

---

## JSON Patch (RFC 6902)

### Patch Operation Types

A `JsonPatch` object has the following shape:

```typescript
interface JsonPatch {
  op: "add" | "remove" | "replace" | "move" | "copy" | "test";
  path: string;           // Target location
  value?: unknown;        // For add, replace, test
  from?: string;          // For move, copy (source location)
}
```

**Sources:** [packages/core/src/types.ts:21-23]()

---

### Adding Values: `addByPath`

```typescript
function addByPath(
  obj: Record<string, unknown>,
  path: string,
  value: unknown
): void
```

Implements RFC 6902 "add" semantics. For objects, creates or replaces the member. For arrays, inserts before the given index. The special index `-` appends to the end of an array.

**Behavior:**
- **Objects:** Create or replace the property.
- **Arrays:** Insert at index, shifting elements right.
- **Arrays with `-`:** Append to end.
- Creates intermediate objects/arrays as needed.

**Sources:** [packages/core/src/index.ts:45]()

---

### Removing Values: `removeByPath`

```typescript
function removeByPath(
  obj: Record<string, unknown>,
  path: string
): void
```

Implements RFC 6902 "remove" semantics. For objects, deletes the property. For arrays, splices out the element at the given index.

**Behavior:**
- **Objects:** Delete the property.
- **Arrays:** Splice out element at index, shifting elements left.

**Sources:** [packages/core/src/index.ts:46]()

---

### Applying Patches: `applySpecStreamPatch`

```typescript
function applySpecStreamPatch<T extends Record<string, unknown>>(
  obj: T,
  patch: SpecStreamLine
): T
```

Applies a single RFC 6902 JSON Patch operation to an object. Supports all six operations: `add`, `remove`, `replace`, `move`, `copy`, `test`. Mutates the object in place and returns it.

**Operations Implementation Flow**

```mermaid
graph LR
    OP["applySpecStreamPatch()"]
    
    OP -- "op: add" --> ADD["addByPath()"]
    OP -- "op: remove" --> REM["removeByPath()"]
    OP -- "op: replace" --> SET["setByPath()"]
    OP -- "op: move" --> MOVE["Get from 'from' -> remove -> add to 'path'"]
    OP -- "op: copy" --> COPY["Get from 'from' -> add to 'path'"]
    OP -- "op: test" --> TEST["Deep equality check"]
```

**Sources:** [packages/core/src/index.ts:48-51]()

---

### Spec Convenience Wrapper: `applySpecPatch`

```typescript
function applySpecPatch(spec: Spec, patch: JsonPatch): Spec
```

This function is a convenience wrapper that applies a `JsonPatch` to a `Spec` object. It handles the specific structure of a `Spec` (root, elements, state) and ensures proper mutation and normalization.

**Behavior:**
- Creates a shallow copy of the `Spec` and its top-level `elements` and `state` objects to ensure immutability at the top level.
- Delegates to target property setters and removers for handling specific paths within the `Spec` structure (e.g., `/root`, `/state`, `/elements/elementKey`).
- After applying the patch, it ensures structural cleanup of any invalid or missing elements/properties.

**Sources:** [packages/core/src/index.ts:51]()

---

## Store Utilities: Immutable Operations

The `store-utils` module (available via `@json-render/core/store-utils`) provides functions for building state adapters that require immutable updates or flat path mapping.

### Immutable Set: `immutableSetByPath`

```typescript
function immutableSetByPath<T>(obj: T, path: string, value: unknown): T
```

Creates a shallow copy of the object and all intermediate objects/arrays along the JSON Pointer path, setting the value at the target. This is essential for React-based state stores where reference equality is used for change detection.

**Sources:** [packages/core/package.json:38-42](), [packages/core/src/index.ts:41]()

### Path Flattening: `flattenToPointers`

```typescript
function flattenToPointers(obj: unknown): Array<{ path: string; value: unknown }>
```

Recursively traverses an object and returns an array of all leaf nodes as JSON Pointer paths and their corresponding values. This is used to synchronize state changes between different store implementations.

**Sources:** [packages/core/package.json:38-42](), [packages/core/src/index.ts:41]()

---

## Escaping Rules (RFC 6901)

### Character Escaping

JSON Pointer reserves `~` as an escape character and `/` as the segment separator.

| Literal Character | Escaped Form | Decoding Order |
|-------------------|--------------|----------------|
| `~` | `~0` | Decode second (after `~1`) |
| `/` | `~1` | Decode first |

**Decoding Order Matters:** `~1` must be decoded before `~0` to handle sequences like `~0~1` correctly. This logic is encapsulated in pointer resolution routines.

**Sources:** [packages/core/src/index.ts:35-46]()

---

## Integration with json-render

The JSON utilities are the primary mechanism for state manipulation and expression resolution.

**System Integration Flow**

```mermaid
graph TB
    subgraph "State Management"
        SS["createStateStore<br/>packages/core/src/state-store.ts"]
        GET_PATH["getByPath()"]
        SET_PATH["setByPath()"]
        IMM_SET["immutableSetByPath()"]
    end
    
    subgraph "Prop Resolution"
        STATE_EXPR["$state expressions<br/>packages/core/src/props.ts"]
        RESOLVE["resolveDynamicValue()"]
    end
    
    subgraph "Streaming Compilation"
        JSONL["SpecStreamLine<br/>packages/core/src/types.ts"]
        APPLY_PATCH["applySpecStreamPatch()"]
    end
    
    SS -- "get" --> GET_PATH
    SS -- "set (internal)" --> SET_PATH
    SS -- "set (external)" --> IMM_SET
    
    STATE_EXPR --> RESOLVE
    RESOLVE -- "lookup" --> GET_PATH
    
    JSONL --> APPLY_PATCH
    APPLY_PATCH -- "mutates" --> SPEC["Spec Object"]
```

**Usage Patterns:**

1.  **StateStore:** `StateStore` implementations use `getByPath` and `setByPath` (or `immutableSetByPath` for external adapters) to manage the state [packages/core/src/index.ts:41-44](), [packages/core/src/state-store.ts:1-67]().
2.  **Dynamic Values:** `resolveDynamicValue` checks for the `{ $state: string }` pattern and uses `getByPath` to fetch the value from the state model [packages/core/src/index.ts:36-41]().
3.  **Spec Streaming:** The `SpecStreamCompiler` uses `applySpecStreamPatch` to incrementally build the UI `Spec` from incoming AI patches [packages/core/src/index.ts:48-54]().

**Sources:** [packages/core/src/index.ts:35-62](), [packages/core/src/state-store.ts:1-67]()

---

# Page: Validation and Auto-Fix

# Validation and Auto-Fix

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/spec-validator.test.ts](packages/core/src/spec-validator.test.ts)
- [packages/core/src/spec-validator.ts](packages/core/src/spec-validator.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/renderer.tsx](packages/react/src/renderer.tsx)
- [packages/react/src/schema.ts](packages/react/src/schema.ts)
- [skills/react/SKILL.md](skills/react/SKILL.md)

</details>



The validation and auto-fix system in `json-render` provides a multi-layered approach to ensuring the integrity of UI specifications. It encompasses **Field Validation** for user input, **Structural Validation** for the spec tree, and **LLM Recovery** for malformed streaming output.

---

## Validation Architecture

The system bridges the gap between raw JSON data (Natural Language Space / AI Output) and valid, renderable code entities.

### Logic Flow: From Spec to Validated UI

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AI["LLM Output (JSONL/Patch)"]
    end

    subgraph "CodeEntitySpace"
        Stream["createSpecStreamCompiler"]
        Fix["autoFixSpec"]
        Validate["validateSpec"]
        Result["SpecValidationIssues"]
        Cat["Catalog"]
        Zod["VisibilityConditionStrictSchema"]
        BuiltIn["builtInValidationFunctions"]
        Render["Renderer (@json-render/react)"]
    end

    AI -->|"Patches"| Stream
    Stream -->|"Raw Spec"| Fix
    Fix -->|"Sanitized Spec"| Validate
    Validate -->|"Uses"| Cat
    Cat -->|"Uses"| Zod
    Validate --> Result
    Result -->|"Success"| Render
    Result -->|"Issues"| Format["formatSpecIssues"]

    style AI stroke-width:2px
    style Render stroke-width:2px
```

Sources: `[packages/core/src/spec-validator.ts:84-87]()`, `[packages/core/src/validation.ts:78-235]()`, `[packages/core/src/index.ts:178-181]()`

---

## Field Validation Layer

Field validation handles the logic for individual input values (e.g., in forms). It uses a combination of built-in functions and custom logic defined in the `Catalog`.

### Validation Interfaces

| Interface | Purpose | File Reference |
|-----------|---------|----------------|
| `ValidationCheck` | Defines a single rule (e.g., `type: "required"`) and its error message. | `[packages/core/src/validation.ts:10-17]()` |
| `ValidationConfig` | Groups multiple checks and defines triggers like `change` or `blur`. | `[packages/core/src/validation.ts:22-30]()` |
| `ValidationFunction` | The implementation logic: `(value, args) => boolean`. | `[packages/core/src/validation.ts:52-55]()` |

### Built-in Validation Functions

The `builtInValidationFunctions` object provides standard logic for common UI requirements.

| Function | Logic Description | File Reference |
|----------|-------------------|----------------|
| `required` | Fails on `null`, `undefined`, `""`, or `[]`. | `[packages/core/src/validation.ts:82-87]()` |
| `email` | Regex check for standard email format. | `[packages/core/src/validation.ts:92-95]()` |
| `minLength` / `maxLength` | Checks string length against `args.min` or `args.max`. | `[packages/core/src/validation.ts:100-115]()` |
| `pattern` | Validates against a custom regex string in `args.pattern`. | `[packages/core/src/validation.ts:120-129]()` |
| `numeric` | Validates if a value is a number or numeric string. | `[packages/core/src/validation.ts:154-158]()` |
| `matches` / `equalTo` | Compares current field value to another value in `args.other`. | `[packages/core/src/validation.ts:176-181]()` |
| `lessThan` / `greaterThan` | Numeric or ISO date comparison against `args.other`. | `[packages/core/src/validation.ts:188-219]()` |
| `requiredIf` | Conditional requirement based on the truthiness of `args.field`. | `[packages/core/src/validation.ts:227-234]()` |

Sources: `[packages/core/src/validation.ts:78-235]()`

---

## Structural Validation and Auto-Fix

While field validation handles *data*, structural validation handles the *spec tree* produced by the AI.

### `validateSpec`

The `validateSpec` function performs a deep check of the `Spec` object to catch common AI-generation errors before they cause runtime crashes.

**Key Checks:**
- **Root Integrity**: Verifies `spec.root` is defined `[packages/core/src/spec-validator.ts:92-99]()` and exists in `spec.elements` `[packages/core/src/spec-validator.ts:101-106]()`.
- **Child References**: Ensures every element ID in a `children` array exists in the elements map `[packages/core/src/spec-validator.ts:122-133]()`.
- **Prop Placement**: Detects if `visible`, `on`, `repeat`, or `watch` were incorrectly placed inside the `props` object instead of at the top level `[packages/core/src/spec-validator.ts:177-218]()`.
- **Repeat Logic**: Rejects `repeat` containers that have no children `[packages/core/src/spec-validator.ts:151-159]()` or reference a non-array state path.
- **Visibility Syntax**: Validates conditions against `VisibilityConditionStrictSchema` to catch malformed logic `[packages/core/src/spec-validator.ts:163-174]()`.

### `autoFixSpec` and Lossy vs. Lossless Fixes

AI models occasionally produce slightly malformed JSON. `autoFixSpec` attempts to resolve these locally to avoid unnecessary round-trips to the LLM.

- **Lossless Fixes**: Structural corrections where the intended meaning is unambiguous and 100% recoverable without data loss. Examples include hoisting `visible`, `on`, `repeat`, or `watch` out of `props` into the top-level element `[packages/core/src/spec-validator.ts:271-320]()`, or promoting a single isolated element to `root` when `spec.root` is missing `[packages/core/src/spec-validator.ts:251-260]()`.
- **Lossy Fixes**: Removals or pruning operations where malformed or unreachable branches (such as orphaned elements when cleanup is enabled) are discarded to preserve overall application stability.

Sources: `[packages/core/src/spec-validator.ts:79-325]()`, `[packages/core/src/spec-validator.test.ts:9-144]()`

---

## LLM Streaming Recovery

During real-time streaming (JSONL), LLMs often output commentary text or produce trailing syntax errors (extra braces).

### `parsePatchLine` Recovery Logic

The framework implements a "stripping" recovery mechanism for malformed JSONL lines. If a line starts with `{` or `[` but fails `JSON.parse`, the system attempts to strip up to trailing characters one by one to find a valid JSON object.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Raw["Raw Line: '{...}}'"]
    end

    subgraph "CodeEntitySpace"
        PPL["parsePatchLine"]
        Strip["Strip Trailing Char"]
        Valid["JSON.parse(attempt)"]
        Success["Return SpecStreamLine"]
    end

    Raw --> PPL
    PPL --> Valid
    Valid -->|Fail| Strip
    Strip --> Valid
    Valid -->|Success| Success
```

Sources: `[packages/core/src/types.ts:200-219]()`

---

## Implementation in Renderers

In `@json-render/react`, validation is managed via hooks like `useUIStream` to allow real-time repair prompts.

- **Mid-stream Validation**: If `validate: true` is passed to `useUIStream`, each JSONL line is validated. If recovery fails, the stream is aborted and a repair prompt is sent.
- **Post-stream Validation**: Structural validation runs after completion. Issues that cannot be auto-fixed trigger an automatic "repair" prompt back to the AI.

### `SpecValidationResult`

```typescript
export interface SpecIssue {
  severity: "error" | "warning";
  message: string;
  elementKey?: string;
  code: string; // e.g., "visible_in_props", "missing_child"
}

export interface SpecValidationIssues {
  valid: boolean;
  issues: SpecIssue[];
}
```

Sources: `[packages/core/src/spec-validator.ts:17-48]()`

---

## Summary Table: Validation Logic vs. Code Entities

| Feature | Code Entity | File |
|---------|-------------|------|
| Built-in Rules | `builtInValidationFunctions` | `packages/core/src/validation.ts` |
| Structural Check | `validateSpec` | `packages/core/src/spec-validator.ts` |
| Automated Repair | `autoFixSpec` | `packages/core/src/spec-validator.ts` |
| Visibility Schema | `VisibilityConditionStrictSchema` | `packages/core/src/visibility.ts` |
| JSONL Recovery | `parseSpecStreamLine` | `packages/core/src/types.ts` |
| Two-way Binding | `useBoundProp` | `[packages/react/src/renderer.tsx:73-75]()`, `[packages/react/README.md:73-73]()` |

Sources: `[packages/core/src/spec-validator.ts:79-240]()`, `[packages/core/src/validation.ts:78-235]()`, `[packages/core/src/visibility.ts:72-72]()`, `[packages/core/src/types.ts:50-50]()`, `[packages/react/src/renderer.tsx:73-75]`, `[packages/react/README.md:73-73]()`

---

# Page: Type System and Utilities

# Type System and Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/actions.test.ts](packages/core/src/actions.test.ts)
- [packages/core/src/types.test.ts](packages/core/src/types.test.ts)
- [packages/core/src/types.ts](packages/core/src/types.ts)

</details>



This page documents the type inference system and utility types provided by `@json-render/core` that enable end-to-end type safety from catalog definitions to rendered components and runtime state manipulation. The type system automatically infers component prop types, action parameter types, and spec structure types, while runtime utilities handle JSON Pointer path resolution and dynamic values.

---

## Type Inference Architecture

The `json-render` type system uses TypeScript's conditional types and template literal types to automatically derive types from catalog definitions and schema structures.

**Type Inference Flow**

```mermaid
graph TD
    SCHEMA["Schema Definition<br/>───────────<br/>defineSchema(s => ({...}))"]
    CATALOG["Catalog Data<br/>───────────<br/>components: {<br/>  Button: { props: z.object({...}) }<br/>}"]
    TYPED_CAT["Typed Catalog<br/>───────────<br/>Catalog&lt;TDef, TCatalog&gt;"]
    
    INFER_COMPS["InferCatalogComponents<br/>───────────<br/>Extract components map"]
    INFER_PROPS["InferComponentProps<br/>───────────<br/>Extract specific prop type"]
    INFER_SPEC["InferSpec<br/>───────────<br/>Derive full spec structure"]
    
    USAGE["Type-Safe Usage<br/>───────────<br/>defineRegistry({<br/>  Button: (props) => {...}<br/>})"]
    
    SCHEMA --> CATALOG
    CATALOG --> TYPED_CAT
    
    TYPED_CAT --> INFER_COMPS
    TYPED_CAT --> INFER_PROPS
    TYPED_SPEC --> INFER_SPEC
    
    INFER_COMPS --> USAGE
    INFER_PROPS --> USAGE
    INFER_SPEC --> USAGE
```

Sources: [packages/core/src/types.ts:1-213]()

---

## Public Type Inference Helpers

The core package provides type inference helpers that extract type information from catalog instances and schema definitions.

### InferComponentProps and Dynamic Values

Components and actions rely on inferred Zod schemas and dynamic value wrappers (`DynamicValue<T>`) which can be literal values or state pointers (`{ $state: string }`).

```typescript
export type DynamicValue<T = unknown> = T | { $state: string };
export type DynamicString = DynamicValue<string>;
export type DynamicNumber = DynamicValue<number>;
export type DynamicBoolean = DynamicValue<boolean>;
```

**Zod Schemas for Dynamic Values**
```typescript
export const DynamicValueSchema = z.union([
  z.string(),
  z.number(),
  z.boolean(),
  z.null(),
  z.object({ $state: z.string() }),
]);
```

Sources: [packages/core/src/types.ts:10-36]()

---

## JSON Pointer and Data Utilities

The type system and runtime execution engine are supported by utilities that handle path-based data access using JSON Pointers (RFC 6901) and repeat state resolution.

### Path-Based Access and Manipulation

The core package provides robust helper functions to read and write data in state models and element trees.

| Function | Purpose | Implementation Details |
|----------|---------|-------------------------|
| `getByPath(obj, path)` | Read value at path | Resolves nested properties using JSON pointer strings [packages/core/src/types.test.ts:125-165]() |
| `setByPath(obj, path, val)` | Write value at path | Creates intermediate objects for deep paths [packages/core/src/types.test.ts:202-221]() |
| `resolveRepeatStatePath(path, itemPath)` | Resolve repeat paths | Handles `$item` relative paths inside repeat scopes [packages/core/src/types.test.ts:167-200]() |

**Data Utility Data Flow**

```mermaid
graph TD
    INPUT["State Model / Spec<br/>───────────<br/>Record&lt;string, unknown&gt;"]
    PATH["JSON Pointer Path<br/>───────────<br/>/user/name or /groups/0"]
    
    GET["getByPath()<br/>───────────<br/>Traverse object graph"]
    SET["setByPath()<br/>───────────<br/>Mutate / set deeply"]
    REPEAT["resolveRepeatStatePath()<br/>───────────<br/>Resolve $item / $index"]
    
    RESULT["Resolved Value / Updated State"]
    
    INPUT --> GET
    INPUT --> SET
    PATH --> GET
    PATH --> SET
    PATH --> REPEAT
    
    GET --> RESULT
    SET --> RESULT
    REPEAT --> RESULT
```

Sources: [packages/core/src/types.ts:53](), [packages/core/src/types.test.ts:125-221]()

---

## Action Resolution and Interpolation

Actions use dynamic parameter resolution and string interpolation to evaluate runtime state before executing handlers.

### String Interpolation

The `interpolateString` helper evaluates `${path}` expressions against data models:

```typescript
describe("interpolateString", () => {
  it("interpolates ${path} expressions", () => {
    const data = { user: { name: "Alice" }, count: 5 };
    expect(interpolateString("Hello ${/user/name}!", data)).toBe("Hello Alice!");
  });
});
```

Sources: [packages/core/src/actions.test.ts:30-56]()

### Action Parameter Resolution

`resolveAction` resolves literal parameters as well as dynamic `$state` object bindings:

```typescript
describe("resolveAction", () => {
  it("resolves dynamic $state params", () => {
    const data = { userId: 123, settings: { theme: "dark" } };
    const resolved = resolveAction(
      {
        action: "updateUser",
        params: {
          id: { $state: "/userId" },
          theme: { $state: "/settings/theme" },
        },
      },
      data,
    );
    expect(resolved.params.id).toBe(123);
    expect(resolved.params.theme).toBe("dark");
  });
});
```

Sources: [packages/core/src/actions.test.ts:73-89]()

---

## Testing the Type System and Utilities

The test suite validates that utility functions correctly handle edge cases such as missing paths, null values, repeat state scoping, and dynamic parameter resolution.

- `getByPath` correctly retrieves nested array indices and object properties [packages/core/src/types.test.ts:125-165]()
- `setByPath` instantiates intermediate structures when updating deep paths [packages/core/src/types.test.ts:202-221]()
- `resolveRepeatStatePath` maps `$item` paths accurately within repeat blocks [packages/core/src/types.test.ts:167-200]()
- `interpolateString` handles missing variables gracefully [packages/core/src/actions.test.ts:46-48]()

Sources: [packages/core/src/actions.test.ts:30-56](), [packages/core/src/types.test.ts:125-221]()

---

# Page: buildUserPrompt and Prompt Construction

# buildUserPrompt and Prompt Construction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/prompt.ts](packages/core/src/prompt.ts)

</details>



This page documents the `buildUserPrompt` utility and the overall construction of user-facing prompts within the `json-render` ecosystem. This utility is responsible for preparing the user's natural language request, integrating existing state context, and handling spec refinement (editing) modes.

## Purpose and Scope

The `buildUserPrompt` function is a core utility in `@json-render/core` that standardizes how user requests are presented to the LLM. It ensures that the model receives necessary context—such as the current UI specification (for edits) or the current application state (for data binding)—in a format consistent with the system prompts generated by the `Catalog`.

Sources: [packages/core/src/prompt.ts:8-23](), [packages/core/src/prompt.ts:45-54]()

## Two-Part Prompt Architecture

The generation pipeline relies on two distinct prompt components that bridge the gap between user intent and the code-defined component library.

Title: Prompt Construction Architecture
```mermaid
graph TD
    subgraph "Code Entity Space (@json-render/core)"
        CATALOG["Catalog Instance"]
        BUP["buildUserPrompt()"]
        BEUP["buildEditUserPrompt()"]
    end

    subgraph "Natural Language Space (User Input)"
        USER_TEXT["User Request String"]
        CURR_SPEC["Current Spec (JSON/YAML)"]
        STATE_CTX["Runtime State Context"]
    end

    subgraph "LLM Input"
        SYS_P["System Prompt"]
        USR_P["User Prompt"]
    end

    CATALOG -- "catalog.prompt()" --> SYS_P
    USER_TEXT --> BUP
    CURR_SPEC --> BUP
    STATE_CTX --> BUP
    
    BUP -- "if currentSpec exists" --> BEUP
    BUP --> USR_P
    BEUP --> USR_P

    SYS_P -.-> LLM["LLM (Claude/GPT)"]
    USR_P -.-> LLM
```
Sources: [packages/core/src/prompt.ts:45-98]()

## The buildUserPrompt Utility

Defined in `packages/core/src/prompt.ts`, this function handles the logic for both fresh generation and iterative updates.

### Function Signature and Options

The function accepts a `UserPromptOptions` object:

| Property | Type | Description |
| :--- | :--- | :--- |
| `prompt` | `string` | The raw natural language input from the user. |
| `currentSpec` | `Spec \| null` | The existing UI specification. If provided, the utility enters "Refinement Mode". |
| `state` | `Record<string, unknown> \| null` | Runtime state to include so the AI can perform `$bindState` or `$state` resolutions. |
| `maxPromptLength` | `number` | Optional truncation limit for the user's input string. |
| `editModes` | `EditMode[]` | Strategies for updating the spec (e.g., `patch`, `merge`, `diff`). Defaults to `["patch"]`. |
| `format` | `"json" \| "yaml"` | The wire format. Default: `"json"`. |
| `serializer` | `(spec: Spec) => string` | Function to serialize the spec for edits. Defaults to `JSON.stringify` for JSON, must be provided for YAML. |

Sources: [packages/core/src/prompt.ts:8-23](), [packages/core/src/prompt.ts:45-54]()

### Implementation Logic

The function follows a specific branch logic based on the presence of an existing specification:

1. **Sanitization**: The input `prompt` is converted to a string and truncated if `maxPromptLength` is defined [packages/core/src/prompt.ts:57-60]().
2. **Refinement Mode**: If `currentSpec` is non-empty (validated via `isNonEmptySpec`), it delegates to `buildEditUserPrompt` [packages/core/src/prompt.ts:64-70](). This wraps the user request with instructions on how to modify the existing UI using the specified `editModes`.
3. **Fresh Generation Mode**: If no spec exists, it constructs a prompt for a full UI build. It appends instructions regarding the streaming protocol (e.g., "Output /root first, then interleave /elements") [packages/core/src/prompt.ts:80-97]().
4. **State Injection**: In both modes, if a `state` object is provided, it is appended under an `AVAILABLE STATE` header to give the AI context for data binding [packages/core/src/prompt.ts:73-75](), [packages/core/src/prompt.ts:83-85]().

Sources: [packages/core/src/prompt.ts:45-98](), [packages/core/src/edit-modes.ts:3-3]()

## Prompt Construction Flow

The following diagram illustrates how the API route coordinates these utilities to interact with the LLM.

Title: API Route Prompt Construction Flow
```mermaid
sequenceDiagram
    participant Client as "Client (Browser)"
    participant Route as "POST /api/generate"
    participant Catalog as "playgroundCatalog"
    participant BUP as "buildUserPrompt()"
    participant AI as "Vercel AI SDK (streamText)"

    Client->>Route: { prompt, context: { previousSpec }, format, editModes }
    
    Note over Route: Get System Prompt
    Route->>Catalog: .prompt({ customRules: PLAYGROUND_RULES, editModes })
    Catalog-->>Route: systemPrompt string

    Note over Route: Build User Prompt
    Route->>BUP: { prompt, currentSpec: previousSpec, editModes, format }
    BUP-->>Route: userPrompt string

    Route->>AI: { system: systemPrompt, prompt: userPrompt, model: AI_GATEWAY_MODEL }
    AI-->>Client: ReadableStream (JSONL/YAML)
```
Sources: [packages/core/src/prompt.ts:45-98]()

## YAML vs JSON Construction

The `json-render` ecosystem supports both JSONL and YAML wire formats. The prompt construction differs slightly to optimize for the chosen format:

### JSON Prompting
By default, `buildUserPrompt` instructs the AI to use a JSON Patch-based streaming approach. It emphasizes interleaving `/elements` and `/state` patches to ensure the UI populates progressively [packages/core/src/prompt.ts:92-94]().

### YAML Prompting
When `format: "yaml"` is selected, the utility instructs the AI to wrap the output in a ` ```yaml-spec ` fence and stream elements one at a time [packages/core/src/prompt.ts:88-90](). The `serializer` option [packages/core/src/prompt.ts:22-22]() becomes crucial here, as it allows providing a YAML stringifier for `currentSpec` when in refinement mode.

Sources: [packages/core/src/prompt.ts:87-95](), [packages/core/src/prompt.ts:22-22]()

## Multi-Turn Refinement and State Context

Prompt construction is designed for multi-turn conversations where the AI needs to know both what the UI looks like and what data is currently held in the client state.

Title: Multi-Turn State Injection
```mermaid
graph LR
    subgraph "Client Runtime"
        STATE["StateStore"]
        SPEC["Current Spec"]
    end

    subgraph "Prompt Construction"
        BUP["buildUserPrompt"]
        REFINEMENT["Refinement Instructions"]
        STATE_HEADER["'AVAILABLE STATE' Header"]
    end

    STATE -- "Object.keys(state)" --> BUP
    SPEC -- "isNonEmptySpec" --> BUP
    BUP --> REFINEMENT
    BUP --> STATE_HEADER
```
Sources: [packages/core/src/prompt.ts:72-76]()

When a `state` object is passed to `buildUserPrompt`, it is serialized and appended to the prompt [packages/core/src/prompt.ts:73-75](). This allows the LLM to write expressions like `{ "$state": "/user/name" }` or `{ "$bindState": "/form/email" }` with confidence that those paths exist in the current application context.

Sources: [packages/core/src/prompt.ts:72-76]()

## Usage Examples

### Fresh UI Generation
When `currentSpec` is `null` or `undefined`, `buildUserPrompt` generates a prompt for initial UI creation [packages/core/src/prompt.ts:36-36]().
```typescript
// Fresh generation
buildUserPrompt({ prompt: "create a todo app", format: "json" })
// Result:
// create a todo app
//
// Remember: Output /root first, then interleave /elements and /state patches so the UI fills in progressively as it streams. Output each state patch right after the elements that use it, one per array item.
```
Sources: [packages/core/src/prompt.ts:36-36](), [packages/core/src/prompt.ts:80-97]()

### UI Refinement
When `currentSpec` is provided, `buildUserPrompt` delegates to `buildEditUserPrompt` to construct a prompt that includes the existing spec and instructions for modification [packages/core/src/prompt.ts:39-39](), [packages/core/src/prompt.ts:63-70]().
```typescript
// Refinement with existing spec
buildUserPrompt({ 
  prompt: "add a dark mode toggle", 
  currentSpec: { root: { component: "Page" } }, 
  editModes: ["patch"] 
})
```
Sources: [packages/core/src/prompt.ts:39-39](), [packages/core/src/prompt.ts:63-70]()

### With Multiple Edit Modes
The `editModes` option allows specifying preferred strategies for the AI to modify the `currentSpec` [packages/core/src/prompt.ts:42-42](), [packages/core/src/prompt.ts:67-67]().
```typescript
// With multiple edit modes
buildUserPrompt({ 
  prompt: "change title", 
  currentSpec: { root: { component: "Page" } }, 
  editModes: ["patch", "merge"] 
})
```
Sources: [packages/core/src/prompt.ts:42-42](), [packages/core/src/prompt.ts:67-67]()

### Contextual Rules
System prompts are often augmented with custom rules to enforce layout constraints or design system patterns. These rules are passed to `catalog.prompt()` to generate the system prompt, which works in conjunction with the user prompt constructed by `buildUserPrompt`.

Sources: [packages/core/src/prompt.ts:45-98]()

---

# Page: @json-render/react

# @json-render/react

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dashboard/components/widget.tsx](examples/dashboard/components/widget.tsx)
- [examples/dashboard/lib/render/registry.tsx](examples/dashboard/lib/render/registry.tsx)
- [examples/dashboard/lib/render/renderer.tsx](examples/dashboard/lib/render/renderer.tsx)
- [packages/react/src/index.ts](packages/react/src/index.ts)

</details>



`@json-render/react` is the primary React renderer for the json-render ecosystem. It provides the runtime components, hooks, and providers needed to render JSON specifications as interactive React component trees. This package implements the rendering layer for web applications, consuming specs produced by the AI generation pipeline and managing state, validation, event handling, and streaming.

For details on specific sub-topics, see:
- [defineRegistry and Renderer](#5.1) — Document `defineRegistry` for React, the `Renderer` component, and basic usage patterns. Cover `ElementRenderer`, `React.memo` optimization, and the rendering lifecycle.
- [Streaming Hooks](#5.2) — Document `useUIStream`, `useChatUI`, `useJsonRenderMessage` hooks for AI integration. Cover Vercel AI SDK integration, message parts handling, and streaming state management.
- [Context Providers](#5.3) — Document `StateProvider`, `ValidationProvider`, `ActionProvider`, `VisibilityProvider`, `JSONUIProvider`. Cover provider composition, controlled vs uncontrolled modes, and the provider tree order.
- [React Hooks](#5.4) — Document `useStateStore`, `useStateValue`, `useActions`, `useAction`, `useIsVisible`, `useFieldValidation`, `useBoundProp`. Cover two-way binding patterns and hook composition.
- [@json-render/shadcn](#5.5) — Document the shadcn/ui component library integration with pre-built components. Cover the catalog vs main entrypoint split, server-safe imports, and component customization.

**Sources:** [packages/react/package.json:2-5](), [packages/react/src/index.ts:1-109]()

---

## Package Architecture

The React renderer bridges the gap between the platform-agnostic `@json-render/core` and the React component model. It uses a provider-based architecture to inject state management and action execution into the component tree.

### Entity Mapping: Natural Language to Code

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ["UI Specification"]
        ["Component Definitions"]
        ["Implementation Mapping"]
        ["Application State"]
        ["Event Handlers"]
    end

    subgraph "CodeEntitySpace (@json-render/react)"
        UI_SPEC["Spec Interface (ReactSpec)"]
        DEF_CAT["defineCatalog()"]
        DEF_REG["defineRegistry()"]
        S_PROV["StateProvider"]
        A_PROV["ActionProvider"]
        RENDER["Renderer Component"]
    end

    ["UI Specification"] -.-> UI_SPEC
    ["Component Definitions"] -.-> DEF_CAT
    ["Implementation Mapping"] -.-> DEF_REG
    ["Application State"] -.-> S_PROV
    ["Event Handlers"] -.-> A_PROV
    RENDER -.-> UI_SPEC
    RENDER -.-> DEF_REG

    style DEF_REG stroke-width:2px
    style RENDER stroke-width:2px
```

**Diagram: Mapping Concepts to Code Entities**

**Sources:** [packages/react/src/renderer.tsx:92-101](), [packages/react/src/schema.ts:47-55]()

---

## Core Rendering API

The rendering process starts with a `Catalog` (the "contract") and a `Registry` (the "implementation").

### defineRegistry and Renderer
The `defineRegistry` function creates a type-safe mapping between the catalog's abstract components and actual React components [packages/react/src/renderer.tsx:77-88](). The `Renderer` component then takes a `Spec` and this `Registry` to build the UI [packages/react/src/renderer.tsx:84-89](). The renderer handles the flat element map format, resolving the `root` element and its children recursively.

For details, see [defineRegistry and Renderer](#5.1).

**Sources:** [packages/react/src/renderer.tsx:75-91]()

---

## State and Logic Providers

`@json-render/react` relies on a nested provider stack to handle the dynamic nature of Generative UI.

### Context Providers
The framework includes several specialized providers to manage different aspects of the UI:
- **`StateProvider`**: Manages the JSON state model using a `StateStore`. It supports an internal store or an external one for controlled mode [packages/react/src/index.ts:2-9]().
- **`ActionProvider`**: Handles event execution and provides handlers for actions, including built-in actions [packages/react/src/index.ts:20-28]().
- **`ValidationProvider`**: Manages form field registration and cross-field validation logic [packages/react/src/index.ts:30-38]().
- **`VisibilityProvider`**: Controls conditional rendering by evaluating visibility conditions against the current state [packages/react/src/index.ts:11-17]().

For details, see [Context Providers](#5.3).

**Sources:** [packages/react/src/index.ts:1-44]()

### React Hooks
A comprehensive set of hooks allows custom components to interact with the renderer's internals:
- **`useStateStore`**: Direct access to the underlying state store for state reading and writing operations [packages/react/src/index.ts:4-5]().
- **`useFieldValidation`**: Connects a component to the validation system for real-time feedback [packages/react/src/index.ts:34]().
- **`useBoundProp`**: Simplifies two-way binding for inputs by managing state synchronization via bindings [packages/react/src/index.ts:97]().

For details, see [React Hooks](#5.4).

**Sources:** [packages/react/src/index.ts:1-109]()

---

## AI and Streaming Integration

One of the core strengths of the React renderer is its first-class support for streaming AI responses using spec patch streams.

### Streaming Hooks
The package provides hooks to handle the complexity of receiving streams and progressively updating the `Spec` in real-time.
- **`useUIStream`**: High-level hook for managing AI UI generation streams [packages/react/src/index.ts:95]().
- **`useChatUI`**: Integrated hook for conversational UI generation workflows [packages/react/src/index.ts:96]().

For details, see [Streaming Hooks](#5.2).

**Sources:** [packages/react/src/index.ts:95-101]()

---

## Execution Flow

The following diagram illustrates how a user interaction triggers an action that updates the state and re-renders the UI within the React ecosystem.

```mermaid
sequenceDiagram
    participant C as "Component (Registry)"
    participant R as "ElementRenderer"
    participant AP as "ActionProvider"
    participant SP as "StateProvider"

    Note over C: User clicks button
    C->>R: emit("press")
    R->>AP: executeAction(ActionBinding)
    Note over AP: Built-in handlers (e.g. setState)
    AP->>SP: store.set("/path", value)
    SP-->>R: useSyncExternalStore (re-render)
    R->>R: resolveElementProps()
    R->>C: Updated Props
```

**Diagram: Interaction and State Update Flow**

**Sources:** [packages/react/src/index.ts:20-28](), [packages/react/src/index.ts:2-9]()

---

# Page: defineRegistry and Renderer

# defineRegistry and Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/spec-validator.test.ts](packages/core/src/spec-validator.test.ts)
- [packages/core/src/spec-validator.ts](packages/core/src/spec-validator.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/renderer.tsx](packages/react/src/renderer.tsx)
- [packages/react/src/schema.ts](packages/react/src/schema.ts)
- [skills/react/SKILL.md](skills/react/SKILL.md)

</details>



This page documents the `defineRegistry` function and `Renderer` component in `@json-render/react`, which together map catalog definitions to React implementations and render specs as component trees.

For information about creating catalogs that define component schemas, see [Schema and Catalog System](3.1). For state management, actions, and visibility providers, see [Context Providers](5.3). For streaming hooks that fetch specs from APIs, see [Streaming Hooks](5.2).

## Overview

The rendering pipeline in `@json-render/react` has three key pieces:

1. **Catalog** - defines what components AI can generate using `defineCatalog` [packages/core/src/index.ts:210-210]().
2. **Registry** - maps catalog component names to React implementations via `defineRegistry`.
3. **Renderer** - traverses the spec and renders components using the registry [packages/react/src/renderer.tsx:101-110]().

### Architecture Flow: Natural Language to Code Entity

This diagram bridges the gap between the conceptual AI generation and the concrete React entities used to render the result.

Title: AI-Driven UI Generation Pipeline
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Prompt["Catalog.prompt()"]
        LLM["LLM (Claude/GPT)"]
    end

    subgraph "CodeEntitySpace"
        CatalogEntity["Catalog (defineCatalog)"]
        RegistryEntity["Registry (ComponentRegistry)"]
        RendererComp["Renderer Component"]
        SpecData["Spec (JSON)"]
    end

    CatalogEntity -- "Generates System Prompt" --> Prompt
    Prompt -- "Context & Rules" --> LLM
    LLM -- "Outputs UI Schema" --> SpecData
    
    CatalogEntity -- "Infers Types for" --> RegistryEntity
    RegistryEntity -- "registry prop" --> RendererComp
    SpecData -- "spec prop" --> RendererComp
    
    RendererComp -- "Instantiates" --> ReactTree["React Component Tree"]
```

Sources: [packages/core/src/index.ts:192-210](), [packages/react/src/renderer.tsx:101-110](), [packages/react/src/schema.ts:34-54]()

## Component Registry

The `ComponentRegistry` is a plain object mapping component types defined in the catalog to React component implementations [packages/react/src/renderer.tsx:88-90]().

### Component Renderer Type

A `ComponentRenderer` receives `ComponentRenderProps`, which includes the resolved element data and utility functions for interaction [packages/react/src/renderer.tsx:60-78]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `element` | `UIElement<string, P>` | The element data with resolved props [packages/react/src/renderer.tsx:60-62](). |
| `children` | `ReactNode` | Rendered React elements for the component's children [packages/react/src/renderer.tsx:60-64](). |
| `slots` | `Record<string, ReactNode>` | Rendered React elements for named slots [packages/react/src/renderer.tsx:60-65](). |
| `emit` | `(event: string) => void` | Fires a named event to trigger bound actions [packages/react/src/renderer.tsx:60-67](). |
| `on` | `(event: string) => EventHandle` | Returns metadata for an event binding [packages/react/src/renderer.tsx:60-69](). |
| `bindings` | `Record<string, string>` | Maps prop names to absolute state paths for two-way binding [packages/react/src/renderer.tsx:60-75](). |
| `loading` | `boolean` | Indicates if the component is in a streaming/loading state [packages/react/src/renderer.tsx:60-77](). |

Sources: [packages/react/src/renderer.tsx:57-86]()

### Two-Way Binding with `bindings`

When a spec uses `{ "$bindState": "/path" }` or `{ "$bindItem": "field" }`, the renderer resolves these to absolute state pointers. These are passed to the component via the `bindings` prop [packages/react/src/renderer.tsx:71-75]().

```tsx
// Example Registry Implementation
const registry: ComponentRegistry = {
  TextInput: ({ props, bindings, emit }) => {
    return (
      <input 
        value={props.value as string} 
        onChange={(e) => emit("change")} 
      />
    );
  }
};
```

Sources: [packages/react/src/renderer.tsx:71-75](), [packages/react/README.md:72-84]()

## The Renderer Component

The `Renderer` is the entry point for turning a JSON spec into a live UI. It handles recursive traversal and coordinates with providers [packages/react/src/renderer.tsx:101-110]().

### Rendering Lifecycle

Title: Element Rendering Logic
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        RendererComp["Renderer(spec, registry)"] --> RootID["Get spec.root"]
        RootID --> Lookup["Find element in spec.elements"]
        Lookup --> MemoRenderer["ElementRenderer (React.memo)"]
        
        subgraph "PerElementProcessing"
            MemoRenderer --> Visibility["evaluateVisibility(element.visible)"]
            Visibility -- "false" --> Null["Return null"]
            Visibility -- "true" --> Resolve["resolveElementProps(element.props)"]
            Resolve --> Bindings["resolveBindings(element.props)"]
            Bindings --> RegistryLookup["registry[element.type]"]
            RegistryLookup --> RenderComp["Component Implementation"]
        end
        
        RenderComp --> Children["Recurse children array"]
        Children --> Lookup
    end
```

Sources: [packages/react/src/renderer.tsx:101-110](), [packages/core/src/index.ts:1-50]()

### ElementRenderer Optimization and Error Boundaries

The `ElementRenderer` is wrapped in `React.memo` to prevent unnecessary re-renders of the entire tree when global state changes. It only re-renders if its specific `element` or `spec` reference changes [packages/react/src/renderer.tsx:189-198]().

The `Renderer` includes an `ElementErrorBoundary`. If a single component fails to render (e.g., due to invalid props or a runtime error), it catches the error and renders `null` for that specific element, preventing the entire UI from crashing [packages/react/src/renderer.tsx:117-162]().

Sources: [packages/react/src/renderer.tsx:117-198]()

## Multi-Platform Consistency

The framework is designed so the same `Catalog` and `Spec` can be rendered across different platforms by providing platform-specific registries.

* **React Native**: Uses `packages/react-native/src/renderer.tsx` and includes standard components like `View` and `Text` [packages/react-native/src/renderer.tsx:1-50]().
* **Remotion**: Uses `packages/remotion/src/components/Renderer.tsx` to map specs to video `Sequence` and `Clip` entities [packages/remotion/src/components/Renderer.tsx:1-50]().
* **React PDF**: Uses `packages/react-pdf/src/renderer.tsx` to generate PDF documents using `react-pdf` primitives [packages/react-pdf/src/renderer.tsx:1-50]().

Sources: [packages/react-native/src/renderer.tsx:1-50](), [packages/remotion/src/components/Renderer.tsx:1-50](), [packages/react-pdf/src/renderer.tsx:1-50]()

---

# Page: Streaming Hooks

# Streaming Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)

</details>



This page documents the streaming hooks provided by `@json-render/react` (`useUIStream`, `useChatUI`, and `useJsonRenderMessage`), detailing their implementation, Vercel AI SDK integration, message parts handling, patch application mechanisms, and streaming state management [packages/react/src/hooks.ts:1-252]().

---

## Overview of Streaming Architecture

The streaming subsystem bridges LLM textual output to structured `Spec` updates on the client. It handles JSONL (JSON Lines) parsing, RFC 6902 JSON patch applications, token usage metadata extraction, and request lifecycle management [packages/react/src/hooks.ts:42-204]().

**Sources**: [packages/react/src/hooks.ts:42-204]()

---

## useUIStream

The `useUIStream` hook is the primary React interface for **Standalone Mode**, where the AI generates a complete UI specification without conversational prose [packages/react/src/hooks.ts:241-245](). It manages network requests, cancellation tokens, incremental spec compilation, and metadata tracking.

### Hook Configuration and Return Types

**`UseUIStreamOptions` Interface** [packages/react/src/hooks.ts:209-216]():
| Property | Type | Required | Description |
|----------|------|----------|-------------|
| `api` | `string` | Yes | The API endpoint URL to fetch the UI stream from. |
| `onComplete` | `(spec: Spec) => void` | No | Callback triggered when the stream finishes successfully. |
| `onError` | `(error: Error) => void` | No | Callback triggered on network or parsing errors. |

**`UseUIStreamReturn` Interface** [packages/react/src/hooks.ts:221-236]():
| Property | Type | Description |
|----------|------|-------------|
| `spec` | `Spec \| null` | The current UI specification, updated progressively as patches arrive. |
| `isStreaming` | `boolean` | Indicates if an active HTTP stream is currently being processed. |
| `error` | `Error \| null` | Error if any occurred during streaming. |
| `usage` | `TokenUsage \| null` | Metadata regarding token consumption (`promptTokens`, `completionTokens`, `totalTokens`). |
| `rawLines` | `string[]` | Raw JSONL lines received from the stream. |
| `send` | `(prompt: string, context?: Record<string, unknown>) => Promise<void>` | Triggers a new generation request. |
| `clear` | `() => void` | Resets the current spec and aborts active requests. |

**Sources**: [packages/react/src/hooks.ts:209-236]()

---

### Data Flow and Patch Application

As the stream delivers chunks of text, `useUIStream` reads lines, filters out comments or empty strings via `parseLine`, and applies RFC 6902 JSON patches via `applyPatch` [packages/react/src/hooks.ts:42-204]().

**Diagram: Standalone Mode Execution Flow**

```mermaid
sequenceDiagram
    participant ReactComponent as "DemoComponent"
    participant Hook as "useUIStream"
    participant APIRoute as "POST(/api/generate)"
    participant LLM as "streamText"

    ReactComponent->>Hook: "send(prompt, context)"
    Hook->>APIRoute: "fetch(api, { body: prompt })"
    APIRoute->>LLM: "streamText(catalog.prompt())"
    
    loop "Chunk Iteration"
        LLM-->>APIRoute: "Text Delta"
        APIRoute-->>Hook: "ReadableStream Chunk"
        Hook->>Hook: "parseLine(line)"
        Hook->>Hook: "applyPatch(spec, patch)"
        Hook->>ReactComponent: "setState(newSpec)"
    end

    APIRoute-->>Hook: "Stream Closed"
    Hook->>ReactComponent: "onComplete(finalSpec)"
```

**Sources**: [packages/react/src/hooks.ts:42-204](), [apps/web/app/api/generate/route.ts:111-155]()

---

### Patch Operations and State Helpers

The helper functions within `packages/react/src/hooks.ts` interpret patch paths for `Spec` structures:
- `setSpecValue`: Manages assignments to `/root`, `/state`, and nested `/elements/` paths [packages/react/src/hooks.ts:71-110]().
- `removeSpecValue`: Handles removal of state keys or element nodes [packages/react/src/hooks.ts:115-148]().
- `applyPatch`: Switches on patch operations (`add`, `replace`, `remove`, `move`, `copy`, `test`) to construct immutable updates on the `Spec` object [packages/react/src/hooks.ts:167-204]().

**Diagram: Code Entity Architecture for Patch Parsing**

```mermaid
classDiagram
    class useUIStream {
        +send(prompt, context)
        +clear()
    }
    class parseLine {
        +parseLine(line: string) ParsedLine
    }
    class applyPatch {
        +applyPatch(spec: Spec, patch: JsonPatch) Spec
    }
    class setSpecValue {
        +setSpecValue(spec: Spec, path: string, value: any)
    }
    class removeSpecValue {
        +removeSpecValue(spec: Spec, path: string)
    }

    useUIStream --> parseLine : "Calls on line arrival"
    parseLine --> applyPatch : "Yields JsonPatch"
    applyPatch --> setSpecValue : "Handles add/replace"
    applyPatch --> removeSpecValue : "Handles remove"
```

**Sources**: [packages/react/src/hooks.ts:42-204]()

---

## Chat and Inline Integration

When embedding UI generation inside conversational chat flows (e.g., using Vercel AI SDK's chat utilities), hooks handle mixed streams containing both prose text and structured UI components.

### useJsonRenderMessage and Message Parts

- **Part Extraction**: Scans message parts for spec data identifiers (such as `SPEC_DATA_PART_TYPE`) to dynamically extract and assemble the `Spec` [packages/react/src/hooks.ts:16-20]().
- **Mixed Stream Parsing**: Uses `createMixedStreamParser` to separate conversational markdown text from JSONL spec patches in real-time [packages/react/src/hooks.ts:16-20]().

**Sources**: [packages/react/src/hooks.ts:16-20]()

---

## Metadata and Observability

Streaming hooks capture telemetry data transmitted alongside UI patches:
- **Token Usage**: Lines containing `__meta: "usage"` are parsed into `TokenUsage` objects containing `promptTokens`, `completionTokens`, and `totalTokens` [packages/react/src/hooks.ts:50-60]().
- **AbortController Management**: Active requests store their controller reference in an `abortControllerRef`, ensuring clean cancellation on unmount or subsequent `send()` calls [packages/react/src/hooks.ts:241-252]().

**Sources**: [packages/react/src/hooks.ts:50-60](), [packages/react/src/hooks.ts:241-252]()

---

# Page: Context Providers

# Context Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react/src/contexts/actions.tsx](packages/react/src/contexts/actions.tsx)
- [packages/react/src/contexts/validation.tsx](packages/react/src/contexts/validation.tsx)
- [packages/react/src/dynamic-forms.test.tsx](packages/react/src/dynamic-forms.test.tsx)
- [packages/react/src/json325-contract-probe.test.tsx](packages/react/src/json325-contract-probe.test.tsx)
- [packages/react/src/streaming-render.test.tsx](packages/react/src/streaming-render.test.tsx)
- [packages/solid/src/contexts/actions.tsx](packages/solid/src/contexts/actions.tsx)
- [packages/svelte/src/contexts/ActionProvider.svelte](packages/svelte/src/contexts/ActionProvider.svelte)
- [packages/vue/src/composables/actions.ts](packages/vue/src/composables/actions.ts)
- [packages/vue/src/dynamic-forms.test.ts](packages/vue/src/dynamic-forms.test.ts)

</details>



This page documents the React context providers in `@json-render/react` (and their counterparts in `@json-render/vue` and `@json-render/solid`) that establish the runtime environment for rendering JSON specifications. These providers manage state, validation, actions, and visibility evaluation.

## Overview

The `@json-render/react` package provides several context providers that work together to create the rendering environment. These are typically wrapped in the `JSONUIProvider` for convenience.

| Provider | Purpose | Context Established |
|----------|---------|-------------------|
| `StateProvider` | State management and storage | Application state, change notifications |
| `ValidationProvider` | Form field validation | Field registration, validation rules, error tracking |
| `ActionProvider` | Event handling and actions | Action handlers, event emission, built-in actions |
| `VisibilityProvider` | Conditional rendering | Visibility condition evaluation |
| `JSONUIProvider` | All-in-one wrapper | Combines all providers above in the correct order |

These providers must be nested in a specific order to enable dependencies between systems. For example, `ActionProvider` can access validation state because `ValidationProvider` wraps it.

Sources: [packages/react/src/renderer.tsx:48-53](), [packages/react/src/renderer.tsx:432-446]()

## Provider Architecture

The following diagram illustrates the relationship between the Natural Language Space (AI instructions/intents) and the Code Entity Space (Providers and Contexts).

### Architecture: Intent to Implementation
Title: Intent to Implementation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space (AI Intents)"
        INTENT_STATE["'Keep track of user input'"]
        INTENT_VALID["'Check if email is valid'"]
        INTENT_ACTION["'Submit form when clicked'"]
        INTENT_VIS["'Hide button if not admin'"]
    end

    subgraph "Code Entity Space (@json-render/react)"
        STATE_P["StateProvider"]
        VALID_P["ValidationProvider"]
        ACTION_P["ActionProvider"]
        VIS_P["VisibilityProvider"]
        
        CORE_STORE["createStateStore (Core)"]
        CORE_VAL["runValidation (Core)"]
        CORE_ACT["executeAction (Core)"]
    end

    INTENT_STATE --> STATE_P
    INTENT_VALID --> VALID_P
    INTENT_ACTION --> ACTION_P
    INTENT_VIS --> VIS_P

    STATE_P --> CORE_STORE
    VALID_P --> CORE_VAL
    ACTION_P --> CORE_ACT
    VIS_P --> STATE_P
```
Sources: [packages/core/src/state-store.ts:63-63](), [packages/react/src/contexts/validation.tsx:129-132](), [packages/react/src/contexts/actions.tsx:138-142](), [packages/core/src/validation.ts:165-165](), [packages/core/src/actions.ts:142-142]()

## StateProvider

The `StateProvider` establishes state management for the component tree. It supports both **controlled mode** (using an external `StateStore`) and **uncontrolled mode** (internal state store).

### Controlled vs Uncontrolled Modes
- **Controlled**: Pass a `store` prop (e.g., from `@json-render/redux`). The provider ignores `initialState` and `onStateChange`.
- **Uncontrolled**: Omit the `store` prop. The provider creates an internal store using `createStateStore(initialState)`.

### Data Flow
Title: State Management Flow
```mermaid
graph LR
    subgraph "State Sources"
        INIT["initialState"]
        EXT["External Store (Redux/Zustand)"]
    end

    subgraph "StateProvider"
        INTERNAL["internalStoreRef (createStateStore)"]
        SYNC["useSyncExternalStore"]
    end

    subgraph "Consumers"
        HOOK["useStateStore()"]
        VAL_P["ValidationProvider"]
        ACT_P["ActionProvider"]
    end

    INIT --> INTERNAL
    EXT --> INTERNAL
    INTERNAL --> SYNC
    SYNC --> HOOK
    HOOK --> VAL_P
    HOOK --> ACT_P
```
Sources: [packages/core/src/state-store.ts:63-63](), [packages/react/src/contexts/state.tsx:10](), [packages/react/src/contexts/validation.tsx:133-133](), [packages/react/src/contexts/actions.tsx:143-143]()

## ValidationProvider

The `ValidationProvider` manages form field validation, tracking registered fields, validation rules, and error state.

### Implementation Details
- **Field Registration**: Components register themselves via `registerField(path, config)`. This is optimized with `validationConfigEqual` to prevent infinite re-renders [packages/react/src/contexts/validation.tsx:145-158]().
- **Synchronous Validation**: The `validate` function reads from the store's snapshot directly via `getSnapshot()` so that validation sees values written in the same synchronous event handler [packages/react/src/contexts/validation.tsx:160-180]().
- **Mutable Mirror**: It maintains a `fieldStatesRef` to allow synchronous reads of validation errors immediately after `validateAll()` is called, bypassing React's batched state updates [packages/react/src/contexts/validation.tsx:140-143]().

Sources: [packages/react/src/contexts/validation.tsx:23-50](), [packages/react/src/contexts/validation.tsx:129-250]()

## ActionProvider

The `ActionProvider` manages event handling and action execution. It handles built-in actions and custom handlers.

### Built-in Actions Implementation
- **setState**: Updates a value in the `StateStore` at a given `statePath` [packages/react/src/contexts/actions.tsx:177-184]().
- **pushState**: Appends an item to an array. It uses `deepResolveValue` to resolve dynamic tokens like `$id` or `{ $state: "/path" }` within the pushed value [packages/react/src/contexts/actions.tsx:188-204](). This `deepResolveValue` function is also present in the Vue and Solid implementations [packages/vue/src/composables/actions.ts:36-78](), [packages/solid/src/contexts/actions.tsx:28-64](), [packages/svelte/src/contexts/ActionProvider.svelte:97-135]().
- **removeState**: Removes an item from an array in state by index [packages/react/src/contexts/actions.tsx:207-218]().
- **push**: Navigates to a new screen by updating state, specifically `/currentScreen` and `/navStack` [packages/react/src/contexts/actions.tsx:220-236](). This is also implemented in Solid [packages/solid/src/contexts/actions.tsx:161-174]().
- **pop**: Navigates back by popping from the `/navStack` and updating `/currentScreen` [packages/react/src/contexts/actions.tsx:239-255](). This is also implemented in Solid [packages/solid/src/contexts/actions.tsx:176-189]().
- **validateForm**: Triggers `validateAll()` from the `ValidationProvider` and writes the resulting `{ valid, errors }` object to state (defaulting to `/formValidation`) [packages/react/src/contexts/actions.tsx:265-279](). This is also implemented in Vue [packages/vue/src/composables/actions.ts:203-223]() and Solid [packages/solid/src/contexts/actions.tsx:191-211]().

### Action Chaining and Resolution
Actions are executed asynchronously. The provider uses `resolveAction` and `executeAction` from `@json-render/core`. It builds a fresh execution context using `getSnapshot()` so that subsequent actions in a chain see the results of previous state mutations [packages/react/src/contexts/actions.tsx:159-171]().

Sources: [packages/react/src/contexts/actions.tsx:138-310](), [packages/react/src/schema.ts:54-75](), [packages/vue/src/composables/actions.ts:145-225](), [packages/solid/src/contexts/actions.tsx:107-215](), [packages/svelte/src/contexts/ActionProvider.svelte:168-227]()

## VisibilityProvider

The `VisibilityProvider` evaluates visibility conditions for conditional rendering. It provides a context containing the `stateModel` and evaluation logic.

### Evaluation Logic
Visibility is determined by `evaluateVisibility` from `@json-render/core`. If an element has a `visible` property, it is evaluated against the current state and repeat context [packages/react/src/renderer.tsx:232-250](). Elements that fail the visibility check return `null` and are not rendered [packages/react/src/renderer.tsx:252-254]().

Sources: [packages/react/src/contexts/visibility.tsx:45-50](), [packages/react/src/renderer.tsx:39-43](), [packages/core/src/visibility.ts:73-75]()

## JSONUIProvider

The `JSONUIProvider` is a convenience wrapper that combines all providers in the required nesting order.

### Nesting Order
Title: JSONUIProvider Hierarchy
```mermaid
graph TD
    JSONUI["JSONUIProvider"] --> STATE["StateProvider"]
    STATE --> VAL["ValidationProvider"]
    VAL --> ACTION["ActionProvider"]
    ACTION --> VIS["VisibilityProvider"]
    VIS --> REPEAT["RepeatScopeProvider"]
    REPEAT --> CONTENT["{children}"]
```
Sources: [packages/react/src/renderer.tsx:432-446](), [packages/react/src/renderer.tsx:48-53]()

### Functions Registry
The `JSONUIProvider` accepts a `functions` prop, which populates the `FunctionsContext`. This allows components to use `$computed` expressions in their props by resolving them via `resolveElementProps` [packages/react/src/renderer.tsx:152-160](), [packages/react/src/dynamic-forms.test.tsx:203-218]().

Sources: [packages/react/src/renderer.tsx:404-451](), [packages/react/src/renderer.tsx:216-228]()

---

# Page: React Hooks

# React Hooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [examples/dashboard/components/widget.tsx](examples/dashboard/components/widget.tsx)
- [examples/dashboard/lib/render/registry.tsx](examples/dashboard/lib/render/registry.tsx)
- [examples/dashboard/lib/render/renderer.tsx](examples/dashboard/lib/render/renderer.tsx)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)
- [packages/react/src/index.ts](packages/react/src/index.ts)

</details>



This document details the React hooks provided by `@json-render/react` for component implementation and application integration. These hooks consume the context providers documented in [Context Providers](5.3) and enable state binding, action handling, visibility evaluation, validation, and component rendering.

For information about the `Renderer` component that orchestrates these hooks, see [5.1. defineRegistry and Renderer](). For streaming setup and API integration patterns, see [5.2. Streaming Hooks]().

---

## Hook Architecture Overview

The following diagram maps natural language hook concepts to their concrete code entities within the `@json-render/react` package architecture.

**React Hook Data Flow Architecture**
```mermaid
graph TB
    subgraph "ContextProviders"
        StateContext["StateProvider"]
        VisContext["VisibilityProvider"]
        ActionContext["ActionProvider"]
        ValContext["ValidationProvider"]
    end
    
    subgraph "packages/react/src/index.ts"
        useStateStore["useStateStore()"]
        useStateValue["useStateValue()"]
        useBoundProp["useBoundProp()"]
        useIsVisible["useIsVisible()"]
        useActions["useActions()"]
        useAction["useAction()"]
        useFieldValidation["useFieldValidation()"]
    end
    
    subgraph "ComponentImplementation"
        InputComponent["Input"]
        ButtonComponent["Button"]
    end
    
    StateContext -->|"provides state"| useStateStore
    StateContext -->|"provides value"| useStateValue
    StateContext -->|"provides binding"| useBoundProp
    VisContext -->|"provides visibility"| useIsVisible
    ActionContext -->|"provides actions"| useActions
    ActionContext -->|"provides action"| useAction
    ValContext -->|"provides validation"| useFieldValidation
    
    useBoundProp -->|"used by"| InputComponent
    useFieldValidation -->|"used by"| InputComponent
    useActions -->|"used by"| ButtonComponent
```
Sources: [packages/react/src/index.ts:1-44]()

---

## State Management Hooks

### useStateStore and useStateValue

The `useStateStore` hook provides access to the application's state model with read and write capabilities, while `useStateValue` provides a simplified accessor for reading a single value at a specific path.

**Return Values & Signatures:**
- `useStateStore()` returns an object containing state inspection and mutation functions (`state`, `get`, `set`, `getSnapshot`).
- `useStateValue(path: string)` subscribes to and returns the value at the specified JSON pointer path.

Sources: [packages/react/src/index.ts:3-9]()

---

## Two-Way Binding Patterns and useBoundProp

### useBoundProp

The `useBoundProp` hook enables two-way data binding for form components using `$bindState` and `$bindItem` expressions. It returns a tuple similar to React's `useState`, automatically synchronizing component value changes back to the underlying state store.

**Signature:**
```typescript
useBoundProp<T>(
  propValue: T | undefined,
  bindingPath: string | undefined
): [value: T | undefined, setValue: (value: T) => void]
```

**Two-Way Binding Execution Flow**
```mermaid
graph TB
    Component["InputComponent"]
    useBoundProp["useBoundProp() in packages/react/src/index.ts"]
    StateStore["useStateStore() in packages/react/src/index.ts"]
    setByPath["setByPath() in packages/react/src/hooks.ts"]
    
    Component -->|"invokes [value, setValue]"| useBoundProp
    useBoundProp -->|"invokes set()"| StateStore
    StateStore -->|"persists via"| setByPath
```
Sources: [packages/react/src/index.ts:97](), [packages/react/src/hooks.ts:1-20]()

---

## Visibility Hooks

### useIsVisible

The `useIsVisible` hook evaluates visibility conditions against the current state model. It returns a boolean indicating whether the associated element should be rendered based on defined rules.

**Signature:**
```typescript
useIsVisible(condition?: VisibilityCondition): boolean
```
Sources: [packages/react/src/index.ts:11-17]()

---

## Action Hooks

### useActions and useAction

Action hooks provide access to action dispatch functionality, executing event handlers defined in component specs.

- `useActions()`: Returns the full action dispatch context, supporting built-in state operations (`setState`, `pushState`, `removeState`, navigation handlers) and custom handlers.
- `useAction(binding)`: Convenience hook for a specific action binding, returning an `execute` function and an `isLoading` indicator.

Sources: [packages/react/src/index.ts:19-28]()

---

## Validation Hooks

### useFieldValidation

The `useFieldValidation` hook provides field-level validation with automatic error tracking, integrating with `ValidationProvider` to manage `FieldValidationState`.

**Signature:**
```typescript
useFieldValidation(
  path: string,
  config?: ValidationConfig
): {
  state: FieldValidationState;
  validate: () => ValidationResult;
  touch: () => void;
  clear: () => void;
  errors: string[];
  isValid: boolean;
}
```
Sources: [packages/react/src/index.ts:30-38]()

---

## Hook Dependencies Reference

| Hook | Required Provider | Definition Export |
|------|------------------|-------------------|
| `useStateStore` / `useStateValue` | `StateProvider` | [packages/react/src/index.ts:3-9]() |
| `useIsVisible` | `VisibilityProvider` | [packages/react/src/index.ts:11-17]() |
| `useActions` / `useAction` | `ActionProvider` | [packages/react/src/index.ts:19-28]() |
| `useFieldValidation` | `ValidationProvider` | [packages/react/src/index.ts:30-38]() |
| `useBoundProp` | `StateProvider` | [packages/react/src/index.ts:97]() |

Sources: [packages/react/src/index.ts:1-109]()

---

# Page: @json-render/shadcn

# @json-render/shadcn

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>





## Purpose and Scope

The `@json-render/shadcn` package provides pre-built component definitions and React implementations based on [shadcn/ui](https://ui.shadcn.com/) (Radix UI + Tailwind CSS). This package serves as both a production-ready component library and a reference implementation for building catalog-based component systems in json-render.

This document covers the package architecture, component catalog structure, integration patterns with `@json-render/react`, and implementation details. For general registry concepts and the `defineRegistry` API, see [5.1 Component Registry](5.1). For React hooks and providers, see [5.2 Streaming Hooks](5.2) and [5.3 Context Providers](5.3).

Sources: [packages/shadcn/package.json:2-18]()

---

## Package Architecture

### Dual Entry Points

The package exports components through two separate entry points to enable server-safe catalog generation without bundling React code. The `/catalog` entry point contains only Zod schemas and metadata, making it safe for server-side prompt generation and metadata extraction.

| Entry Point | Exports | Use For |
|-------------|---------|---------|
| `@json-render/shadcn` | `shadcnComponents` | React implementations (Client-side / Browser) |
| `@json-render/shadcn/catalog` | `shadcnComponentDefinitions` | Catalog schemas (Server-side / AI Prompt generation) |

Sources: [packages/shadcn/package.json:35-46]()

### System Flow Diagram

The following diagram bridges the "Natural Language Space" (AI Prompts) to "Code Entity Space" (Registry and Catalog).

```mermaid
graph TB
    subgraph "Server / Prompt Space"
        CatalogEntry["@json-render/shadcn/catalog"]
        Def["shadcnComponentDefinitions"]
        DefineCat["defineCatalog()"]
        PromptGen["catalog.prompt()"]
    end
    
    subgraph "Client / Runtime Space"
        RegistryEntry["@json-render/shadcn"]
        Impl["shadcnComponents"]
        DefineReg["defineRegistry()"]
        Renderer["Renderer component"]
    end
    
    CatalogEntry --> Def
    Def --> DefineCat
    DefineCat --> PromptGen
    
    RegistryEntry --> Impl
    Impl --> DefineReg
    DefineReg --> Renderer
    
    DefineCat -.->|"Infers Types"| DefineReg
    Renderer -.->|"Renders"| Spec["JSON Spec"]
```

Sources: [packages/shadcn/package.json:35-46]()

---

## Component Catalog Structure

### Component Categories

The standard components are organized into functional categories including Layout, Navigation, Overlay, Content, Feedback, and Input. These components are built on Radix UI primitives and styled with Tailwind CSS.

| Category | Example Components |
|----------|------------|
| **Layout** | `Card`, `Stack`, `Grid`, `Separator` |
| **Navigation** | `Tabs`, `Accordion`, `Collapsible` |
| **Overlay** | `Dialog`, `Drawer`, `Tooltip`, `Popover` |
| **Content** | `Heading`, `Text`, `Image`, `Avatar`, `Badge`, `Alert`, `Carousel`, `Table` |
| **Feedback** | `Progress`, `Skeleton`, `Spinner` |
| **Input** | `Button`, `Link`, `Input`, `Textarea`, `Select`, `Checkbox`, `Switch` |

Sources: [packages/shadcn/package.json:5-18](), [packages/shadcn/package.json:59-65]()

### Component Definition Schema

Each component in `shadcnComponentDefinitions` is defined using Zod schemas for prop validation and natural language descriptions for LLM context. This allows the AI to understand exactly what props are available and how to use them. These components are designed to work with the `zodSchema()` and `jsonSchema()` methods in `@json-render/core`.

Sources: [packages/shadcn/package.json:72-73]()

---

## Integration Pattern

### Creating a Catalog

Select specific components from `shadcnComponentDefinitions` and pass them to `defineCatalog`. This is typically done on the server or in a shared schema file.

```typescript
import { defineCatalog } from "@json-render/core";
import { schema } from "@json-render/react/schema";
import { shadcnComponentDefinitions } from "@json-render/shadcn/catalog";

const catalog = defineCatalog(schema, {
  components: {
    Card: shadcnComponentDefinitions.Card,
    Button: shadcnComponentDefinitions.Button,
    Input: shadcnComponentDefinitions.Input,
  },
  actions: {}, 
});
```

Sources: [packages/shadcn/package.json:41-45]()

### Creating a Registry

Map catalog definitions to implementations using `defineRegistry`. This is done on the client where the React components are rendered.

```typescript
import { defineRegistry } from "@json-render/react";
import { shadcnComponents } from "@json-render/shadcn";

const { registry } = defineRegistry(catalog, {
  components: {
    Card: shadcnComponents.Card,
    Button: shadcnComponents.Button,
    Input: shadcnComponents.Input,
  },
});
```

Sources: [packages/shadcn/package.json:35-40]()

---

## Data Flow and Binding

### Two-Way Binding Architecture

Form components in `@json-render/shadcn` utilize `$bindState` for state synchronization. The `Renderer` resolves these expressions and manages the link between the `StateStore` and the component props via the `useBoundProp` hook.

```mermaid
graph LR
    subgraph "State Store Entity"
        Store["StateStore"]
    end

    subgraph "Component Implementation"
        Hook["useBoundProp()"]
        InputComp["Input / Select / Switch"]
    end

    subgraph "JSON Spec Entity"
        SpecProp["value: { $bindState: '/path' }"]
    end

    SpecProp -->|"Resolved by Renderer"| Hook
    Store <-->|"Read/Write via get/set"| Hook
    Hook <-->|"Value/Setter"| InputComp
```

Sources: [packages/shadcn/package.json:56-66]()

### Validation and Feedback

All form components support validation triggers and integrate with the `ValidationProvider`. This allows for real-time error messages to be displayed within shadcn/ui input structures.

Sources: [packages/shadcn/package.json:5-18]()

---

## Built-in Actions

State actions are built into the core schema and are automatically handled by the framework. Components like `Button` in `@json-render/shadcn` can trigger these actions via event emissions.

| Action | Description |
|--------|-------------|
| `setState` | Set a value at a specific state path |
| `pushState` | Append a value to an array in state |
| `removeState` | Remove an item from an array in state |
| `validateForm` | Trigger validation for all registered fields |

Sources: [packages/shadcn/package.json:5-18]()

---

## Advanced Patterns

### Customizing Styles

Since `@json-render/shadcn` depends on Tailwind CSS, you can customize the appearance of components by modifying your project's Tailwind configuration or using standard styling props if exposed in the catalog definition.

Sources: [packages/shadcn/package.json:56-66]()

### Multi-Framework Consistency

While `@json-render/shadcn` is React-focused, the framework supports alternative renderers like Svelte and Vue. These share similar catalog concepts, allowing the same AI-generated JSON spec to render consistently across different client stacks.

Sources: [packages/shadcn/package.json:2-18]()

### Devtools Integration

Components from `@json-render/shadcn` are fully compatible with devtools suites. Inspecting elements maps back directly to keys in the JSON spec via tracking attributes.

Sources: [packages/shadcn/package.json:56-66]()

Sources: [packages/shadcn/package.json:2-80]()

---

# Page: Other Web Renderers

# Other Web Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/src/schema.ts](packages/image/src/schema.ts)
- [packages/ink/src/schema.ts](packages/ink/src/schema.ts)
- [packages/react-email/src/schema.ts](packages/react-email/src/schema.ts)
- [packages/react-native/src/schema.ts](packages/react-native/src/schema.ts)
- [packages/react-pdf/src/schema.ts](packages/react-pdf/src/schema.ts)
- [packages/solid/src/schema.ts](packages/solid/src/schema.ts)
- [packages/svelte/src/schema.ts](packages/svelte/src/schema.ts)

</details>



This page documents the alternative renderers provided by `json-render` for environments outside of standard React DOM: `@json-render/vue`, `@json-render/svelte`, `@json-render/solid`, and `@json-render/ink`. These packages share the core architecture, catalog contracts, state management, and expression systems of the framework while tailoring their rendering pipelines to framework-specific reactive primitives and output targets.

For details on the primary React renderer, see [@json-render/react](#5).

---

## Overview

While React is the primary web target, the `json-render` ecosystem is platform-agnostic at its core. The framework supports multiple web and terminal environments through dedicated packages:

| Package | Framework / Target | Primary Reactivity Model | Key Code Entity |
|---------|--------------------|--------------------------|-----------------|
| `@json-render/vue` | Vue 3 | Composition API / `ref` / `computed` | `defineRegistry` [packages/vue/src/renderer.ts:82-82]() |
| `@json-render/svelte` | Svelte 5 | Runes (`$state`, `$derived`) | `defineRegistry` [packages/svelte/src/schema.ts:10-54]() |
| `@json-render/solid` | SolidJS | Signals and Accessors (`createSignal`, `createMemo`) | `defineRegistry` [packages/solid/src/schema.ts:10-54]() |
| `@json-render/ink` | Terminal (Node.js TUI) | React Hooks + Ink Primitives (`Box`, `Text`) | `defineRegistry` [packages/ink/src/schema.ts:9-52]() |

All alternative renderers consume the same standardized Spec wire format (`{ root, elements }`) defined in schemas like `[packages/solid/src/schema.ts:10-31]()`, `[packages/svelte/src/schema.ts:10-31]()`, and `[packages/ink/src/schema.ts:11-30]()`.

### Architecture Comparison

```mermaid
graph TB
    subgraph "Core Abstractions"
        CATALOG["defineCatalog (@json-render/core)"]
        SPEC["Spec Wire Format (root, elements)"]
    end
    
    subgraph "Vue Renderer (@json-render/vue)"
        V_REG["defineRegistry"]
        V_RENDER["Renderer.ts"]
    end
    
    subgraph "Svelte Renderer (@json-render/svelte)"
        S_REG["defineRegistry"]
        S_RENDER["Renderer.ts"]
    end
    
    subgraph "Solid Renderer (@json-render/solid)"
        SO_REG["defineRegistry"]
        SO_RENDER["Renderer.tsx"]
    end

    subgraph "Ink Renderer (@json-render/ink)"
        I_REG["defineRegistry"]
        I_RENDER["Renderer.tsx"]
    end

    CATALOG --> V_REG & S_REG & SO_REG & I_REG
    SPEC --> V_RENDER & S_RENDER & SO_RENDER & I_RENDER
```

Sources: [packages/solid/src/schema.ts:10-31](), [packages/svelte/src/schema.ts:10-31](), [packages/ink/src/schema.ts:9-30]()

---

## Multi-Renderer Spec Compatibility

The following diagram bridges natural language interface descriptions to code entities across different target renderers, demonstrating how a single generated spec maps to framework-specific component implementations via shared registries.

```mermaid
flowchart LR
    subgraph "Natural Language Space"
        PROMPT["AI Prompt / LLM Generation"]
    end

    subgraph "Code Entity Space"
        SPEC["Spec JSON / YAML"]
        CORE_SCHEMA["defineSchema (@json-render/core)"]
    end

    subgraph "Target Renderers"
        V_RENDER["Vue Renderer"]
        S_RENDER["Svelte Renderer"]
        SO_RENDER["Solid Renderer"]
        I_RENDER["Ink Renderer"]
    end

    PROMPT --> SPEC
    CORE_SCHEMA --> SPEC
    SPEC --> V_RENDER & S_RENDER & SO_RENDER & I_RENDER
```

Sources: [packages/solid/src/schema.ts:10-98](), [packages/svelte/src/schema.ts:10-98](), [packages/ink/src/schema.ts:9-93]()

---

## 6.1. Vue Renderer

The `@json-render/vue` package implements a Vue 3 renderer that maps JSON component specifications to Vue component trees using the Composition API. It integrates with Vue's reactivity system to handle dynamic props, two-way bindings via `$bindState`, and event emissions.

For detailed configuration, composables (`useStateStore`, `useActions`), and component patterns, see [Vue Renderer](#6.1).

Sources: [packages/vue/src/renderer.ts:1-100]()

---

## 6.2. Svelte Renderer

The `@json-render/svelte` package provides a Svelte renderer built specifically for Svelte 5. It leverages Svelte 5 Runes (`$state` and `$derived`) to manage streaming JSON patches and reactive prop resolution efficiently. It includes integration with `defineRegistry` and supports the standard catalog schema [packages/svelte/src/schema.ts:10-98]().

For detailed Svelte 5 integration patterns and rune-based reactivity models, see [Svelte Renderer](#6.2).

Sources: [packages/svelte/src/schema.ts:10-98]()

---

## 6.3. SolidJS Renderer

The `@json-render/solid` package enables generative UI rendering inside SolidJS applications. Solid utilizes fine-grained reactivity with signals and memos instead of virtual DOM diffing. The package provides `defineRegistry`, reactive accessors via `useStateValue`, and built-in actions like `setState`, `pushState`, `removeState`, and `validateForm` [packages/solid/src/schema.ts:56-76]().

For detailed instructions on Solid providers, signals, and fine-grained updates, see [SolidJS Renderer](#6.3).

Sources: [packages/solid/src/schema.ts:10-98]()

---

## 6.4. @json-render/ink — Terminal Renderer

The `@json-render/ink` package adapts the `json-render` framework for command-line interfaces using `ink`. It translates JSON specifications into terminal elements like `Box`, `Text`, and custom TUI controls. It defines terminal-specific layout rules (such as compact vertical flows and monospace padding constraints) in its schema [packages/ink/src/schema.ts:83-91]() and standard built-in actions [packages/ink/src/schema.ts:54-70]().

For detailed terminal component catalogs, TUI hooks, and interactive CLI patterns, see [@json-render/ink — Terminal Renderer](#6.4).

Sources: [packages/ink/src/schema.ts:9-93]()

---

# Page: Vue Renderer

# Vue Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/vite-renderers/src/spec.ts](examples/vite-renderers/src/spec.ts)
- [examples/vue/src/lib/spec.ts](examples/vue/src/lib/spec.ts)
- [packages/vue/README.md](packages/vue/README.md)
- [packages/vue/src/catalog-types.ts](packages/vue/src/catalog-types.ts)
- [packages/vue/src/hooks.test.ts](packages/vue/src/hooks.test.ts)
- [packages/vue/src/hooks.ts](packages/vue/src/hooks.ts)
- [packages/vue/src/index.ts](packages/vue/src/index.ts)
- [packages/vue/src/renderer.test.ts](packages/vue/src/renderer.test.ts)
- [packages/vue/src/renderer.ts](packages/vue/src/renderer.ts)
- [packages/vue/src/schema.ts](packages/vue/src/schema.ts)
- [skills/vue/SKILL.md](skills/vue/SKILL.md)

</details>



The `@json-render/vue` package provides Vue 3 components, providers, and composables for rendering dynamic UIs from JSON specifications. It leverages Vue's reactivity system (specifically `ShallowRef` and `ComputedRef`) to handle data binding, conditional visibility, and action execution with full feature parity with the React renderer [packages/vue/README.md:1-4]().

Sources: [packages/vue/README.md:1-4]()

---

## Core Components

### Renderer
The `Renderer` is the primary entry point for rendering a UI spec. It requires a `spec` and a `registry` created via `defineRegistry` [packages/vue/src/index.ts:93-99]().

```vue
<Renderer
  :spec="Spec"           // The UI spec to render
  :registry="Registry"   // Component registry (from defineRegistry)
  :loading="boolean"     // Optional loading state
  :fallback="Component"  // Optional fallback for unknown types
/>
```

The `Renderer` performs the following operations:
1. **Resolution**: Resolves props (including `$state`, `$item`, and `$computed` expressions) for each element using `resolveElementProps` [packages/vue/src/renderer.ts:29]().
2. **Visibility**: Evaluates `visible` conditions against the current state via `evaluateVisibility` [packages/vue/src/renderer.ts:34]().
3. **Iteration**: Handles the `repeat` field to render lists of elements using `RepeatScopeProvider` [packages/vue/src/renderer.ts:59-61]().
4. **Error Handling**: Wraps components in an `ElementErrorBoundary` to prevent single-component failures from crashing the entire UI [packages/vue/src/renderer.ts:165-190]().

Sources: [packages/vue/src/index.ts:93-99](), [packages/vue/src/renderer.ts:29-61,165-190]()

### defineRegistry
`defineRegistry` creates a type-safe mapping between catalog definitions and Vue component implementations [packages/vue/src/index.ts:86](). It allows the developer to define components using Vue's `h()` (render function) pattern [packages/vue/README.md:48-74]().

```typescript
import { h } from "vue";
import { defineRegistry } from "@json-render/vue";

const { registry } = defineRegistry(catalog, {
  components: {
    Card: ({ props, children }) =>
      h("div", { class: "card" }, [h("h3", null, props.title), children]),
    Button: ({ props, emit }) =>
      h("button", { onClick: () => emit("press") }, props.label),
  },
  // Actions field is required if the catalog defines actions
  actions: {
    submit: async (params) => { /* ... */ },
  },
});
```

Sources: [packages/vue/src/index.ts:86](), [packages/vue/README.md:48-74](), [apps/web/app/(main)/docs/api/vue/page.mdx:96-121]()

---

## Component Context and Events

Components in the registry receive a `ComponentRenderProps` object containing typed props and utilities for interaction [packages/vue/src/renderer.ts:63-81]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `element` | `UIElement` | The element being rendered [packages/vue/src/renderer.ts:68](). |
| `emit` | `(event: string) => void` | Fires a named event defined in the spec's `on` field [packages/vue/src/renderer.ts:69](). |
| `on` | `(event: string) => EventHandle` | Returns an object with metadata (e.g., `shouldPreventDefault`) [packages/vue/src/renderer.ts:72](). |
| `bindings` | `Record<string, string>` | Maps prop names to absolute state paths for `$bindState` usage [packages/vue/src/renderer.ts:77](). |
| `loading` | `boolean` | Whether the parent is loading [packages/vue/src/renderer.ts:79](). |

### Handling Events with Metadata
For components like links or forms that require `preventDefault`, use the `on` helper to access `EventHandle` metadata [apps/web/app/(main)/docs/api/vue/page.mdx:150-170]():

```typescript
Link: ({ props, on }) => {
  const click = on("click");
  return h("a", {
    href: props.href,
    onClick: (e: MouseEvent) => {
      if (click.shouldPreventDefault) e.preventDefault();
      click.emit();
    },
  }, props.label);
}
```

Sources: [packages/vue/src/renderer.ts:63-81](), [apps/web/app/(main)/docs/api/vue/page.mdx:141-170]()

---

## State Management and Providers

The Vue renderer uses a provider-based architecture to share state, actions, and validation logic.

### StateProvider
Manages the application state. It can operate in **uncontrolled mode** (internal state) or **controlled mode** (via an external `StateStore`) [apps/web/app/(main)/docs/api/vue/page.mdx:10-43]().

```vue
<StateProvider :initial-state="{ count: 0 }">
  <Renderer :spec="spec" :registry="registry" />
</StateProvider>
```

In Vue, the state is exposed as a `ShallowRef<StateModel>`. This ensures that UI updates are triggered whenever the state object is replaced or modified via the store's `set` method [packages/vue/README.md:133-139]().

### ActionProvider
Registers handlers for custom actions and provides the execution context for built-in actions like `setState`, `pushState`, `removeState`, and `validateForm` [packages/vue/src/schema.ts:58-78]().

### Data Flow Diagram
This diagram illustrates how a user interaction in a Vue component flows through the system to update state and trigger a re-render.

Title: User Interaction to State Update Flow
```mermaid
graph TD
    subgraph "VueComponentSpace"
        A["ComponentImplementation"] -- "emit('press')" --> B["ElementRenderer:emit"]
    end

    subgraph "CodeEntitySpace"
        B -- "resolveAction()" --> C["@json-render/core:resolveAction"]
        C -- "execute()" --> D["ActionProvider:execute"]
        D -- "set(path,value)" --> E["StateStore:set"]
    end

    subgraph "ReactivitySpace"
        E -- "triggers" --> F["ShallowRef:state.value"]
        F -- "notifies" --> G["ElementRenderer:resolvedProps"]
        G -- "re-renders" --> A
    end
```

Sources: [packages/vue/src/composables/state.ts:1-50](), [packages/vue/src/composables/actions.ts:145-225](), [packages/vue/src/renderer.ts:240-300](), [packages/vue/src/schema.ts:58-78](), [packages/vue/README.md:133-139]()

---

## Composables

Vue-specific composables allow components to interact with the JSON Render context.

| Composable | Return Type | Description |
| :--- | :--- | :--- |
| `useStateStore()` | `StateContextValue` | Access `state` (ShallowRef), `get`, `set`, and `update` functions [apps/web/app/(main)/docs/api/vue/page.mdx:209-214](). |
| `useStateValue(path)` | `ComputedRef<T>` | Returns a reactive value for a specific JSON Pointer path [packages/vue/src/index.ts:5](). |
| `useAction(binding)` | `{ execute, isLoading }` | Wraps an action binding for manual execution in a component [packages/vue/src/index.ts:18](). |
| `useIsVisible(cond)` | `ComputedRef<boolean>` | Evaluates a visibility condition against the current state [packages/vue/src/index.ts:14](). |
| `useFieldValidation(path, opts)` | `ValidationReturn` | Manages field-level validation state [packages/vue/src/index.ts:33](). |

### useUIStream Implementation
The `useUIStream` hook (often used in parent components) handles parsing JSONL patches from an AI stream and applying them to a local `spec` ref [packages/vue/src/index.ts:67]().

Title: AI Stream to Spec Transformation
```mermaid
graph LR
    subgraph "Network"
        S["Stream(JSONL)"]
    end

    subgraph "Entity:useUIStream"
        P["createSpecStreamCompiler"]
        A["applySpecStreamPatch"]
        SR["shallowRef<Spec>"]
    end

    S -- "rawChunks" --> P
    P -- "JsonPatch" --> A
    A -- "updatedSpec" --> SR
```

Sources: [packages/vue/src/hooks.ts:1-20](), [packages/vue/src/index.ts:5,14,18,33,67](), [apps/web/app/(main)/docs/api/vue/page.mdx:209-214]()

---

## Vue-Specific Patterns

### Two-Way Binding with `useBoundProp`
While the renderer is primarily unidirectional, `$bindState` expressions allow components to write back to state. The `useBoundProp` helper facilitates this by creating a reactive `WritableComputedRef` that bridges the component prop and the state store [packages/vue/README.md:96]().

```typescript
// Inside a component implementation
const internalValue = useBoundProp(props.value, bindings?.value);
// internalValue.value is reactive; setting it calls store.set()
```

Sources: [packages/vue/src/hooks.ts:195-215](), [packages/vue/README.md:96]()

### Named Slots
The Vue renderer supports named slots, which are defined in the catalog and then used in the spec. The `children` property in the spec always refers to the default slot. Named slots are specified in the `slots` object of an element [packages/vue/src/schema.ts:26-27]().

In the registry component, `slots.default?.()` renders the spec's `children`, and other named slots are accessed directly from the `slots` object (e.g., `slots.header?.()`) [packages/vue/README.md:55-58]().

```json
{
  "type": "Layout",
  "props": {},
  "children": ["main-content"],
  "slots": {
    "header": ["page-heading"],
    "footer": ["page-actions"]
  }
}
```

Sources: [packages/vue/src/schema.ts:26-27](), [packages/vue/README.md:55-58](), [packages/vue/src/renderer.test.ts:137-185]()

### Schema Definition
The `@json-render/vue` package defines its own schema using `defineSchema` from `@json-render/core` [packages/vue/src/schema.ts:10](). This schema specifies the structure of the `spec` (root, elements, props, children, slots, visibility, repeat) and the `catalog` (components with props schemas, slots, descriptions, and actions) [packages/vue/src/schema.ts:10-55](). It also includes built-in actions like `setState`, `pushState`, `removeState`, and `validateForm` [packages/vue/src/schema.ts:58-78]().

Sources: [packages/vue/src/schema.ts:10-55,58-78]()

---

# Page: Svelte Renderer

# Svelte Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/shadcn-svelte/package.json](packages/shadcn-svelte/package.json)
- [packages/svelte/package.json](packages/svelte/package.json)
- [packages/svelte/src/renderer.ts](packages/svelte/src/renderer.ts)

</details>



The `@json-render/svelte` package provides a Svelte 5 implementation of the `json-render` framework. It leverages Svelte 5 **runes** for high-performance reactivity and provides a suite of components and context accessors to transform JSON specifications into interactive Svelte interfaces [packages/svelte/package.json:5](), [packages/svelte/README.md:3]().

## Core Concepts and Implementation

The Svelte renderer is built on top of `@json-render/core` [packages/svelte/package.json:57-57]() and maps platform-agnostic UI specifications to Svelte component hierarchies. It supports the full range of `json-render` features, including dynamic state binding, action dispatching, and conditional visibility, all while maintaining Svelte's idiomatic developer experience using runes-based reactivity [packages/svelte/README.md:3]().

### System Architecture

The following diagram illustrates the relationship between the Svelte renderer entities and the core framework abstractions.

**Renderer Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ComponentDefinition"]
        B["StateManagement"]
        C["ActionHandling"]
        D["UIRendering"]
    end

    subgraph "CodeEntitySpace"
        A1["defineRegistry"]
        B1["JsonUIProvider"]
        C1["ActionProvider"]
        D1["Renderer"]
        E1["CatalogRenderer.svelte"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    D --- E1

    A1 -->|"Generates"| REG["ComponentRegistry"]
    D1 -->|"Uses"| REG
    B1 -->|"Manages"| SM["StateStore"]
    C1 -->|"Invokes"| AH["ActionHandlers"]
```
Sources: [packages/svelte/src/renderer.ts:51-84](), [packages/svelte/src/renderer.ts:17-17]()

## defineRegistry

The `defineRegistry` function is the primary utility for connecting a `Catalog` to Svelte component implementations. It ensures type safety by checking that the components provided match the schemas defined in the catalog [packages/svelte/src/renderer.ts:111-122]().

### Registry Composition
The function returns a `DefineRegistryResult` containing:
1.  **registry**: A map of component names to Svelte component functions (`ComponentRegistry`) [packages/svelte/src/renderer.ts:65-68]().
2.  **handlers**: A factory for creating action handlers compatible with `ActionProvider` [packages/svelte/src/renderer.ts:69-75]().
3.  **executeAction**: A utility to imperatively trigger actions by name [packages/svelte/src/renderer.ts:76-84]().

Sources: [packages/svelte/src/renderer.ts:65-84](), [packages/svelte/src/renderer.ts:111-122]()

### Component Props Mapping
Components registered via `defineRegistry` receive `BaseComponentProps`. The renderer automatically maps the internal `UIElement` structure to these props using Svelte getters to maintain reactivity, providing access to:
*   `props`: The resolved properties from the spec [packages/svelte/src/renderer.ts:129-131]().
*   `children`: A Svelte `Snippet` for nested rendering [packages/svelte/src/renderer.ts:132-134]().
*   `emit`: A function to trigger events defined in the catalog [packages/svelte/src/renderer.ts:135-137]().
*   `on`: A function to get an event handle with metadata [packages/svelte/src/renderer.ts:138-140]().
*   `bindings`: Resolved state paths for two-way data binding [packages/svelte/src/renderer.ts:141-143]().
*   `loading`: Boolean indicating if the parent is in a loading state [packages/svelte/src/renderer.ts:144-146]().

Sources: [packages/svelte/src/renderer.ts:22-38](), [packages/svelte/src/renderer.ts:111-193]()

## Renderer Components

The package provides two primary ways to render a specification.

### 1. The Renderer Component
A low-level component that takes a `spec` and a `registry`. It is responsible for traversing the JSON tree and instantiating the corresponding Svelte components from the registry [packages/svelte/README.md:66-74]().

### 2. CatalogRenderer
A higher-level component that simplifies setup by automatically wiring up standard providers. It is typically created using the `createRenderer` factory, which maps a catalog's component definitions to their Svelte implementations [packages/svelte/src/renderer.ts:17-17](), [packages/svelte/src/renderer.ts:239-245]().

**Data Flow in CatalogRenderer**
```mermaid
sequenceDiagram
    participant App as "SvelteApp"
    participant CR as "CatalogRenderer"
    participant Reg as "ComponentRegistry"
    participant Core as "@json-render/core"

    App->>CR: "Pass spec and registry"
    CR->>Core: "Resolve Expressions ($state, $computed)"
    Core-->>CR: "Return resolved props"
    CR->>Reg: "Lookup component by type"
    Reg-->>CR: "Return Svelte Component"
    CR->>Reg: "Render Component(props, children, emit)"
```
Sources: [packages/svelte/src/renderer.ts:17-17](), [packages/svelte/src/renderer.ts:239-253]()

## Provider System

Svelte's `Snippet` system is used to wrap the UI in various providers that manage the lifecycle of the rendering process [packages/svelte/README.md:79-89]().

| Provider | Description |
| :--- | :--- |
| `StateProvider` | Share state across components (JSON Pointer paths). Accepts optional `store` prop for controlled mode. |
| `ActionProvider` | Handle actions dispatched via the event system |
| `ValidationProvider` | Form field validation |
| `VisibilityProvider` | Enable conditional rendering based on state |
| `RepeatScopeProvider` | Repeat scope for list rendering |
| `FunctionsContextProvider` | Register `$computed` functions |
| `JsonUIProvider` | All-in-one provider combining state, actions, visibility, validation, and functions |

Sources: [packages/svelte/README.md:80-89](), [packages/svelte/src/renderer.ts:202-214]()

## shadcn-svelte Integration

The `@json-render/shadcn-svelte` package provides a complete implementation of the shadcn/ui component library for Svelte 5. It transforms JSON specs into Tailwind-styled Svelte components [packages/shadcn-svelte/package.json:5]().

### Two Entry Points
To ensure server-side safety and optimize bundle sizes, the package is split into two entry points:
*   `@json-render/shadcn-svelte/catalog`: Exports component definitions. This contains only the schemas and has no Svelte dependency, making it safe for server-side prompt generation [packages/shadcn-svelte/package.json:44-48]().
*   `@json-render/shadcn-svelte`: Exports the main component implementations [packages/shadcn-svelte/package.json:39-43]().

Sources: [packages/shadcn-svelte/package.json:39-48]()

### Usage Pattern
Developers should explicitly pick the components needed from the standard definitions to keep the catalog and registry lean.

**Component Integration Flow**
```mermaid
graph LR
    subgraph "CatalogDefinition"
        CAT["defineCatalog"]
        DEF["@json-render/shadcn-svelte/catalog"]
    end

    subgraph "RegistryImplementation"
        REG["defineRegistry"]
        IMP["@json-render/shadcn-svelte"]
    end

    DEF -- "Pick: Card, Button" --> CAT
    IMP -- "Pick: Card, Button" --> REG
    CAT -- "Type Contract" --> REG
```
Sources: [packages/shadcn-svelte/package.json:39-48]()

### Validation and Form Components
All form components (Input, Select, Checkbox, etc.) support validation configurations (`checks`) and a `validateOn` prop to control evaluation timing across state changes.

Sources: [packages/shadcn-svelte/package.json:5](), [packages/svelte/README.md:127]()

---

# Page: SolidJS Renderer

# SolidJS Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/solid/package.json](packages/solid/package.json)
- [packages/solid/src/renderer.tsx](packages/solid/src/renderer.tsx)
- [packages/svelte/src/RepeatChildren.svelte](packages/svelte/src/RepeatChildren.svelte)

</details>



The `@json-render/solid` package provides a high-performance renderer for the `json-render` ecosystem, leveraging SolidJS's fine-grained reactivity. It transforms JSON UI specifications into reactive SolidJS component trees, utilizing signals and accessors to ensure that only the specific parts of the DOM affected by state changes are updated [packages/solid/package.json:2-5]().

## Core Concepts and Implementation

The SolidJS renderer maps the platform-agnostic `json-render` spec to Solid's reactive primitives. Unlike Virtual DOM-based renderers, this implementation focuses on maintaining the reactivity of props and state through Solid's execution model [packages/solid/src/renderer.tsx:164-168]().

### defineRegistry
The `defineRegistry` function is used to create a typed component registry and action helpers from a catalog [skills/solid/SKILL.md:80-99](). The core rendering logic resides in the `Renderer` and `ElementRenderer` components [packages/solid/src/renderer.tsx:91-137](). The `ComponentRegistry` is a record mapping string keys to `ComponentRenderer` types [packages/solid/src/renderer.tsx:88]().

### ComponentRenderProps
All components registered in the Solid renderer receive `ComponentRenderProps`. This interface includes:
*   `element`: The `UIElement` being rendered [packages/solid/src/renderer.tsx:61]().
*   `children`: Rendered slot content [packages/solid/src/renderer.tsx:63]().
*   `emit`: A function to trigger actions/events defined in the catalog [packages/solid/src/renderer.tsx:65]().
*   `on`: Returns an `EventHandle` with metadata like `shouldPreventDefault` [packages/solid/src/renderer.tsx:67]().
*   `bindings`: Maps prop names to absolute state paths for two-way binding [packages/solid/src/renderer.tsx:73]().

### Fine-Grained Reactivity
Reactivity is managed through `createMemo` and `createEffect` within the `ElementRenderer`. Visibility is evaluated reactively using `evaluateVisibility` from core, wrapped in a Solid memo [packages/solid/src/renderer.tsx:181-185]().

**Data Flow: Spec to Solid Component**

| Stage | Entity | Role |
| :--- | :--- | :--- |
| **Input** | `Spec` | The JSON object describing UI structure [packages/solid/src/renderer.tsx:16](). |
| **Registry** | `ComponentRegistry` | Maps component names to Solid implementations [packages/solid/src/renderer.tsx:88](). |
| **Context** | `StateProvider` | Provides the `StateStore` to the tree [packages/solid/src/renderer.tsx:51](). |
| **Resolution** | `resolveElementProps` | Resolves `$state` and `$item` expressions into values [packages/solid/src/renderer.tsx:26](). |
| **Interaction** | `emit` | Resolves event names to `ActionBinding` and executes them [packages/solid/src/renderer.tsx:188-210](). |

**System Architecture: SolidJS Rendering Pipeline**

```mermaid
graph TD
    subgraph "Natural_Language_Logic"
        A["Catalog"] -- "Defines_Schema" --> B["Spec_JSON"]
    end

    subgraph "Code_Entity_Space_solid"
        B -- "Passed_to" --> C["Renderer_Component"]
        D["ComponentRegistry"] -- "Provides_Impls" --> C
        E["StateProvider"] -- "Injected_via_Context" --> G["useStateStore"]
        
        C -- "Iterates" --> ER["ElementRenderer"]
        ER -- "Evaluates" --> VIS["evaluateVisibility"]
        ER -- "Resolves" --> PROPS["resolveElementProps"]
        ER -- "Instantiates" --> F["Solid_Components"]
    end

    subgraph "Reactivity"
        F -- "Accesses" --> G
        F -- "Triggers" --> EMIT["emit_function"]
        EMIT -- "Calls" --> EXEC["ActionProvider_execute"]
    end
```
Sources: [packages/solid/src/renderer.tsx:1-210](), [packages/solid/src/contexts/state.tsx:45-46](), [packages/solid/src/contexts/actions.tsx:107-118]()

## Context Providers

The renderer utilizes a provider pattern to inject state, actions, and validation logic.

### State Management
*   **`StateProvider`**: Manages the `StateStore`. It supports an external `store` (controlled mode) or `initialState` (uncontrolled mode) [packages/solid/README.md:147-158]().
*   **`useStateStore`**: Retrieves the current store, providing access to the state model [packages/solid/README.md:164]().
*   **`useStateValue(path)`**: A hook that returns a reactive accessor for a specific state path [packages/solid/README.md:165]().

### Action Management
*   **`ActionProvider`**: Handles action execution logic. It includes built-in handlers for `setState`, `pushState`, `removeState`, and `validateForm` [packages/solid/README.md:176-183]().
*   **`useActions`**: Retrieves the action execution context, including the `execute` function [packages/solid/src/renderer.tsx:156]().

### Visibility and Validation
*   **`VisibilityProvider`**: Manages the visibility context for conditional rendering [packages/solid/src/renderer.tsx:52]().
*   **`ValidationProvider`**: Provides form validation logic and custom validation functions [packages/solid/src/renderer.tsx:53]().

Sources: [packages/solid/src/renderer.tsx:50-54]()

## Component Interaction Patterns

### Action Execution and Watchers
The `ElementRenderer` implements a `createEffect` (inferred from renderer architecture) that monitors specific state paths defined in the element's `watch` configuration. When these paths change in the `StateStore`, the associated actions are automatically triggered.

### Event Resolution
The `emit` function in `ElementRenderer` is responsible for:
1.  Retrieving bindings from the element's `on` field [packages/solid/src/renderer.tsx:189-190]().
2.  Resolving action parameters using a "live" context to ensure sequential actions see updated state [packages/solid/src/renderer.tsx:198-208]().
3.  Executing the actions via the `ActionProvider`'s `execute` function [packages/solid/src/renderer.tsx:209]().

**Component Mapping: Schema to Implementation**

| Code Entity | File Path | Responsibility |
| :--- | :--- | :--- |
| `ElementRenderer` | `packages/solid/src/renderer.tsx` | Core logic for props resolution, visibility, and event handling. |
| `ActionProvider` | `packages/solid/src/contexts/actions.tsx` | Executes actions and manages built-in handlers. |
| `StateProvider` | `packages/solid/src/contexts/state.tsx` | Context wrapper for the signal-based state store. |
| `useDevtoolsActive` | `packages/solid/src/renderer.tsx` | Reactive flag for devtools integration [packages/solid/src/renderer.tsx:143-148](). |

**Action Execution Sequence**

```mermaid
sequenceDiagram
    participant C as "Solid_Component"
    participant ER as "ElementRenderer"
    participant AP as "ActionProvider"
    participant SS as "StateStore"

    C->>ER: "emit('submit')"
    ER->>ER: "resolveActionParam(params, liveCtx)"
    ER->>AP: "execute(binding)"
    alt "is setState"
        AP->>SS: "set(path, value)"
    else "is Custom Action"
        AP->>AP: "handlers[actionName](params)"
    end
    SS-->>ER: "subscribeChanges callback"
    ER->>ER: "Trigger watch actions"
```
Sources: [packages/solid/src/renderer.tsx:188-210](), [packages/solid/README.md:176-183](), [packages/solid/src/renderer.tsx:156-158]()

## Setup and Configuration

The Solid renderer requires the `solid-js` peer dependency (`^1.9.0`) and `zod` (`^4.0.0`) for schema validation [packages/solid/package.json:65-68]().

### Usage Pattern
The `Renderer` component is the main entry point. It requires a `spec` and a `registry` [packages/solid/src/renderer.tsx:93-97](). For convenience, the `JSONUIProvider` can be used to wrap all necessary providers at once [skills/solid/SKILL.md:18-23]().

```tsx
// Example usage with JSONUIProvider
import { Renderer, JSONUIProvider } from "@json-render/solid";
import type { Spec } from "@json-render/solid";
import { registry } from "./registry";

export function App(props: { spec: Spec | null }) {
  return (
    <JSONUIProvider registry={registry} initialState={{}}>
      <Renderer spec={props.spec} registry={registry} />
    </JSONUIProvider>
  );
}
```
Sources: [packages/solid/src/renderer.tsx:91-102](), [skills/solid/SKILL.md:18-23](), [packages/solid/package.json:54-68]()

---

# Page: @json-render/ink — Terminal Renderer

# @json-render/ink — Terminal Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ink-chat/src/app.tsx](examples/ink-chat/src/app.tsx)
- [examples/ink-chat/src/tools.ts](examples/ink-chat/src/tools.ts)
- [packages/core/src/visibility.test.ts](packages/core/src/visibility.test.ts)
- [packages/core/src/visibility.ts](packages/core/src/visibility.ts)
- [packages/ink/README.md](packages/ink/README.md)
- [packages/ink/package.json](packages/ink/package.json)
- [packages/ink/src/catalog.ts](packages/ink/src/catalog.ts)
- [packages/ink/src/components/standard.tsx](packages/ink/src/components/standard.tsx)
- [packages/ink/src/hooks.ts](packages/ink/src/hooks.ts)
- [packages/ink/src/renderer.tsx](packages/ink/src/renderer.tsx)
- [packages/react-native/src/hooks.ts](packages/react-native/src/hooks.ts)
- [skills/ink/SKILL.md](skills/ink/SKILL.md)

</details>



The `@json-render/ink` package provides a terminal UI (TUI) rendering engine for the `json-render` framework [packages/ink/package.json:2-5](). It bridges the platform-agnostic UI Spec to the [Ink](https://github.com/vadimdemedes/ink) library [packages/ink/package.json:76](), allowing AI-generated JSON specs to be rendered as interactive, styled command-line interfaces [packages/ink/package.json:5]().

## Overview and Architecture

The renderer maps JSON UI elements to Ink components, handling terminal-specific constraints such as 16-color palettes, fixed-width layouts, and keyboard-based navigation. It follows the standard `json-render` architecture by providing a registry of terminal-ready components and a set of React hooks for managing terminal state and streaming.

### Core Rendering Flow

The rendering process transforms a `Spec` into an Ink element tree using the `Renderer` component [packages/ink/src/renderer.tsx:74-88]().

1.  **Spec Resolution**: The `Renderer` takes a `Spec` and resolves dynamic expressions (like `$state` or `$item`) against the current `StateStore` [packages/ink/src/renderer.tsx:167-189]().
2.  **Registry Mapping**: Each element type in the spec is looked up in the `ComponentRegistry`. If not found in the custom registry, it falls back to `standardComponents` [packages/ink/src/renderer.tsx:167-173]().
3.  **Event Binding**: Terminal input events (like `submit` or `change`) are mapped to `json-render` actions via the `emit` function, which resolves action bindings from the element's `on` field [packages/ink/src/renderer.tsx:201-230]().

### System Architecture Diagram

This diagram bridges the "Natural Language Space" (User Prompts) to the "Code Entity Space" (Ink Components and Renderer implementation).

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["'Show me a dashboard of crypto prices'"]
        LLM["LLM (Claude/GPT)"]
    end

    subgraph "Code Entity Space"
        Spec["UI Spec (Spec)"]
        RendererEntity["Renderer (renderer.tsx)"]
        Registry["standardComponents (standard.tsx)"]
        InkBox["BoxComponent"]
        InkText["TextComponent"]
        StateStore["StateStore (state.tsx)"]
    end

    UserPrompt --> LLM
    LLM -- "Generates" --> Spec
    Spec --> RendererEntity
    RendererEntity -- "Lookup" --> Registry
    Registry -- "Instantiates" --> InkBox
    Registry -- "Instantiates" --> InkText
    StateStore -- "Provides Data" --> RendererEntity
```

Sources: [packages/ink/src/renderer.tsx:74-88](), [packages/ink/src/components/standard.tsx:14-64](), [packages/ink/src/contexts/state.tsx:1-8]()

## Component Catalog

The package includes a comprehensive set of terminal-optimized components defined in `catalog.ts` and implemented in `standard.tsx`.

### Layout and Typography
| Component | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `Box` | Flexbox container | Wraps Ink's `Box`, filtering out web-only or blocked props like `className` [packages/ink/src/components/standard.tsx:19-58](). |
| `Text` | Styled text | Supports `bold`, `italic`, `dimColor`, and terminal-safe colors [packages/ink/src/components/standard.tsx:60-64](). |
| `Newline` | Vertical spacing | Inserts blank lines using `InkNewline` [packages/ink/src/components/standard.tsx:66-69](). |
| `Spacer` | Flex spacing | Fills available space using `InkSpacer` [packages/ink/src/components/standard.tsx:71-73](). |

### High-Level Data Visualization
| Component | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `Table` | Tabular data | Features explicit column widths, alignment, and border styles (`single`, `double`) [packages/ink/src/components/standard.tsx:323-380](). |
| `BarChart` | Data comparison | Renders horizontal bars using Unicode block characters [packages/ink/src/components/standard.tsx:254-321](). |
| `Sparkline` | Compact trends | Uses Unicode block characters (`▁▂▃▄▅▆▇█`) to visualize numeric arrays [packages/ink/src/components/standard.tsx:226-252](). |
| `Metric` | Key stats | Displays a label, value, and colored trend indicator [packages/ink/src/components/standard.tsx:436-464](). |

### Interactive Inputs
The terminal renderer includes specialized components for keyboard-driven interaction:
*   **TextInput**: Standard text entry with `useInput` for character capture and `submit` events [packages/ink/src/components/standard.tsx:556-618]().
*   **Select**: Single-choice list with arrow-key navigation [packages/ink/src/components/standard.tsx:620-692]().
*   **MultiSelect**: Multi-choice list using `Space` to toggle and `Enter` to submit [packages/ink/src/components/standard.tsx:694-774]().
*   **ConfirmInput**: Simple `Y/N` confirmation mapping to `confirm` and `deny` events [packages/ink/src/components/standard.tsx:776-815]().

Sources: [packages/ink/src/catalog.ts:13-220](), [packages/ink/src/components/standard.tsx:1-815]()

## Hooks and State Management

### `useUIStream`
This hook manages the lifecycle of streaming UI from an AI endpoint to the terminal. It handles JSONL (JSON Lines) parsing and includes an "auto-repair" mechanism for malformed LLM output [packages/ink/src/hooks.ts:137-211]().

*   **JSONL Recovery**: If an LLM outputs extra closing braces, `parsePatchLine` attempts to strip them to recover valid JSON [packages/ink/src/hooks.ts:99-127]().
*   **Validation**: When `validate: true` is passed, the hook performs structural validation mid-stream and post-stream using `validateSpec` and `autoFixSpec` [packages/ink/src/hooks.ts:163-176]().

### `useBoundProp`
Facilitates two-way data binding between terminal components and the `StateStore`. It returns a `[value, setValue]` tuple where `setValue` automatically updates the store path defined in `$bindState` or `$bindItem` [packages/ink/src/hooks.ts:31-43]().

Sources: [packages/ink/src/hooks.ts:1-226]()

## Interactive CLI Patterns: The `ink-chat` Example

The `ink-chat` example demonstrates a full-featured terminal assistant. It uses a "Wizard" pattern for interactive elements and integrates with the Vercel AI SDK [examples/ink-chat/src/app.tsx:1-35]().

### Wizard Logic
Interactive components like `TextInput` or `Select` are stepped through one-at-a-time. The application detects these types using the `WIZARD_TYPES` set [examples/ink-chat/src/app.tsx:19-24](). It uses `getAdvanceEvents` to automatically bind successful inputs to an `advance` action [examples/ink-chat/src/app.tsx:51-68]().

### Component Execution Flow
This diagram bridges user input events to internal state execution handlers in code.

```mermaid
graph LR
    subgraph "Natural Language & User Space"
        Input["UserPressesEnter"]
    end

    subgraph "Code Entity Space"
        Emit["emit('submit')"]
        OnBindings["element.on"]
        ActionContext["ActionProvider.execute()"]
        CustomHandler["lookupHandler()"]
        StateUpdate["StateStore.set()"]
    end

    Input --> Emit
    Emit --> OnBindings
    OnBindings --> ActionContext
    ActionContext --> CustomHandler
    CustomHandler --> StateUpdate
```

Sources: [examples/ink-chat/src/app.tsx:51-68](), [packages/ink/src/renderer.tsx:201-230](), [packages/ink/src/contexts/actions.tsx:159-234]()

### Tools Integration
The `ink-chat` example integrates with public APIs via the Vercel AI SDK. Tools like `webSearch` (via Perplexity), `getWeather` (via Open-Meteo), and `getHackerNewsTop` provide real-time data that the AI formats into the terminal UI Spec [examples/ink-chat/src/tools.ts:18-175]().

Sources: [examples/ink-chat/src/tools.ts:1-210](), [examples/ink-chat/src/app.tsx:13-14]()

---

# Page: @json-render/react-native

# @json-render/react-native

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-native/README.md](packages/react-native/README.md)

</details>



React Native renderer package that converts JSON specs into native mobile component trees for iOS and Android applications. It provides standard components, state management, visibility evaluation, action handling, and dynamic prop resolution optimized for mobile environments using React Native primitives.

This is a **parent page**. For detailed documentation on specific areas, see the child pages:
- [Standard Components](#7.1) — List and document standard React Native components, the catalog entrypoint, and schema definitions.
- [Mobile-Specific Features](#7.2) — Document mobile considerations, Expo integration, navigation, and platform differences.

Sources: [packages/react-native/README.md:1-10]()

## Architecture Overview

The architecture bridges the platform-agnostic `@json-render/core` with the React Native ecosystem, utilizing Zod schemas and a catalog-registry pattern to map AI-generated specs to native components.

### Natural Language to Code Entity Mapping

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserPrompt["UserPrompt: 'Create a mobile profile'"]
        LLM["LLM (GPT-4/Claude)"]
    end

    subgraph "CodeEntitySpaceCore"
        Catalog["defineCatalog"]
        Schema["schema"]
        PromptGen["catalog.prompt"]
    end
    
    subgraph "CodeEntitySpaceReactNative"
        RNCatalog["standardComponentDefinitions"]
        Registry["defineRegistry"]
        Renderer["Renderer"]
        StateProvider["StateProvider"]
    end
    
    UserPrompt --> LLM
    LLM -->|"GeneratesSpecJSON"| Renderer
    PromptGen -->|"SystemInstructions"| LLM
    Catalog --> PromptGen
    Schema --> Catalog
    RNCatalog --> Catalog
    Catalog --> Registry
    Registry --> Renderer
    Renderer --> StateProvider
```

Sources: [packages/react-native/README.md:13-40]()

## Rendering Pipeline

The rendering process transforms a JSON specification into a live React Native component tree, handling dynamic props, visibility rules, and actions.

### Sequence Diagram: Spec to Native UI

```mermaid
sequenceDiagram
    participant App as "ReactNativeApp"
    participant Renderer as "Renderer"
    participant State as "StateProvider"
    participant Action as "ActionProvider"
    participant Component as "NativeComponent"
    
    App->>Renderer: "PassSpecAndRegistry"
    Renderer->>State: "ResolveDynamicPropsAndVisibility"
    State-->>Renderer: "ResolvedValues"
    
    alt "IsVisible"
        Renderer->>Component: "RenderNativePrimitives"
        Component->>Action: "TriggerActionOnPress"
        Action->>State: "UpdateStateStore"
        Component-->>App: "NativeUI"
    end
```

Sources: [packages/react-native/README.md:64-90]()

## Core Features

### Standard Components and Catalog
The package bundles standard definitions across layout, content, input, feedback, and composite categories [packages/react-native/README.md:91-143](). For a comprehensive breakdown, see [Standard Components](#7.1).

### Mobile Considerations & Integration
Covers platform specifics, Expo setup, and navigation structures like tabs and stacks [packages/react-native/README.md:148-205](). For detailed guides, see [Mobile-Specific Features](#7.2).

Sources: [packages/react-native/README.md:91-205]()

## Getting Started

To use the React Native renderer, install the package along with core dependencies:

```bash
npm install @json-render/react-native @json-render/core zod
```

### Basic Implementation

```tsx
import { Renderer, StateProvider, ActionProvider } from "@json-render/react-native";
import { registry } from "./registry";

function App({ spec }) {
  return (
    <StateProvider initialState={{}}>
      <ActionProvider handlers={{}}>
        <Renderer spec={spec} registry={registry} />
      </ActionProvider>
    </StateProvider>
  );
}
```

Sources: [packages/react-native/README.md:5-10](), [packages/react-native/README.md:66-89]()

---

# Page: Standard Components

# Standard Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dashboard/lib/render/catalog.ts](examples/dashboard/lib/render/catalog.ts)
- [examples/react-native/lib/render/catalog.ts](examples/react-native/lib/render/catalog.ts)
- [packages/image/src/schema.ts](packages/image/src/schema.ts)
- [packages/ink/src/schema.ts](packages/ink/src/schema.ts)
- [packages/react-email/src/schema.ts](packages/react-email/src/schema.ts)
- [packages/react-native/src/catalog.ts](packages/react-native/src/catalog.ts)
- [packages/react-native/src/schema.ts](packages/react-native/src/schema.ts)
- [packages/react-pdf/src/schema.ts](packages/react-pdf/src/schema.ts)
- [packages/remotion/src/catalog.ts](packages/remotion/src/catalog.ts)
- [packages/solid/src/schema.ts](packages/solid/src/schema.ts)
- [packages/svelte/src/schema.ts](packages/svelte/src/schema.ts)

</details>



This page documents the standard React Native components provided by `@json-render/react-native`, the catalog entrypoint, and schema definitions [packages/react-native/src/schema.ts:3-10](), [packages/react-native/src/catalog.ts:7-13](). These components form the standard component library for mobile app generation, covering layout, content display, user input, feedback, and composite UI patterns.

## Overview

The standard components are exported in two forms from `@json-render/react-native`:

- **`standardComponentDefinitions`**: Catalog definitions with Zod schemas, descriptions, and slots for AI generation [packages/react-native/src/catalog.ts:7-13]().
- **Component implementations**: React Native primitives and components that are registered via `defineRegistry` [packages/react-native/src/renderer.tsx:40-40]().

These components are designed specifically for mobile platforms (iOS/Android) and use React Native primitives like `View`, `Text`, `TextInput`, `Pressable`, and `ScrollView`.

Sources: [packages/react-native/src/catalog.ts:7-13](), [packages/react-native/src/schema.ts:3-10](), [packages/react-native/src/renderer.tsx:40-41]()

## Component Architecture

The rendering pipeline bridges the gap between the JSON Spec and Native UI by resolving dynamic props and handling events through a centralized `Renderer`.

### Data Flow Diagram

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserPrompt["User Prompt: 'Create a profile screen'"]
        Catalog["Catalog Definitions<br/>(standardComponentDefinitions)"]
    end

    subgraph "Code Entity Space: @json-render/core"
        Spec["UI Spec (JSON)"]
        PropResolver["resolveElementProps()"]
        VisibilityEval["evaluateVisibility()"]
    end

    subgraph "Code Entity Space: @json-render/react-native"
        RN_Renderer["Renderer Component<br/>(renderer.tsx)"]
        Elem_Renderer["ElementRenderer (memoized)"]
        Standard_Registry["standardComponents<br/>(components/standard)"]
        Action_Provider["ActionProvider<br/>(contexts/actions.tsx)"]
    end

    UserPrompt --> Catalog
    Catalog --> Spec
    Spec --> RN_Renderer
    RN_Renderer --> Elem_Renderer
    Elem_Renderer --> PropResolver
    Elem_Renderer --> VisibilityEval
    Elem_Renderer --> Standard_Registry
    Elem_Renderer --> Action_Provider
```

Sources: [packages/react-native/src/renderer.tsx:151-239](), [packages/react-native/src/catalog.ts:7-13]()

## Schema Definitions and Catalog Entrypoint

The package exports a schema definition using `@json-render/core`'s `defineSchema` that structures both the AI-generated `spec` (with elements, properties, children, visibility, and repetition rules) and the `catalog` requirements [packages/react-native/src/schema.ts:10-31]().

```typescript
export const schema = defineSchema(
  (s) => ({
    spec: s.object({
      root: s.string(),
      elements: s.record(
        s.object({
          type: s.ref("catalog.components"),
          props: s.propsOf("catalog.components"),
          children: s.array(s.string()),
          visible: { ...s.any(), ...s.optional() },
          repeat: { ...s.any(), ...s.optional() },
        }),
      ),
    }),
    catalog: s.object({
      components: s.map({
        props: s.zod(),
        slots: s.array(s.string()),
        description: s.string(),
        example: s.any(),
      }),
      actions: s.map({
        params: s.zod(),
        description: s.string(),
      }),
    }),
  }),
  {
    defaultRules: [
      "FIXED BOTTOM BAR PATTERN: When building a screen with a fixed header and/or fixed bottom tab bar, the outermost vertical layout component must have flex:1 so it fills the screen...",
      "CRITICAL INTEGRITY CHECK: Before outputting ANY element that references children, you MUST have already output (or will output) each child as its own element...",
    ],
  }
);
```

Sources: [packages/react-native/src/schema.ts:10-54]()

## Component Categories

Standard components are organized into functional categories to help the AI model select the correct primitive for a given task [packages/react-native/src/catalog.ts:13-160]().

### Layout Components

Components for structuring views, managing scrolling, and creating spatial relationships.

| Component | Purpose | Key Props | Native Primitive |
|-----------|---------|-----------|------------------|
| `Container` | Basic wrapper with styling | `padding`, `backgroundColor`, `borderRadius`, `flex` | `View` |
| `Row` | Horizontal flex layout | `gap`, `alignItems`, `justifyContent`, `flexWrap` | `View` |
| `Column` | Vertical flex layout | `gap`, `alignItems`, `justifyContent`, `padding` | `View` |
| `ScrollContainer` | Scrollable area | `horizontal`, `showsScrollIndicator` | `ScrollView` |
| `SafeArea` | Safe area insets | `backgroundColor` | `SafeAreaView` |
| `Pressable` | Touchable wrapper | `events: ["press", "longPress"]` | `Pressable` |
| `Spacer` | Fixed or flexible spacing | `size`, `flex` | `View` |
| `Divider` | Thin line separator | `direction`, `color`, `thickness` | `View` |

Sources: [packages/react-native/src/catalog.ts:18-133]()

### Content Components

Components for displaying text, images, and decorative elements.

| Component | Purpose | Key Props | Native Primitive |
|-----------|---------|-----------|------------------|
| `Heading` | Styled title text | `text`, `level` (h1-h4), `align`, `color` | `Text` |
| `Paragraph` | Body text | `text`, `align`, `numberOfLines`, `fontSize` | `Text` |
| `Label` | Utility/Caption text | `text`, `bold`, `size` (xs, sm, md) | `Text` |
| `Image` | Image display | `src`, `resizeMode`, `borderRadius` | `Image` |
| `Avatar` | Circular user profile | `src`, `initials`, `size` | `Image` / `View` |
| `Badge` | Status indicator | `label`, `variant` (info, success, warning) | `View` + `Text` |

Sources: [packages/react-native/src/catalog.ts:139-218]()

## Action Integration

Standard components interact with the state model through action bindings and event handling.

### Action Resolution Diagram

```mermaid
sequenceDiagram
    participant UI as Component (e.g. Pressable)
    participant ER as ElementRenderer (emit)
    participant AP as ActionProvider (execute)
    participant SS as StateStore (set)

    UI->>ER: trigger "press" event
    ER->>ER: resolveActionParam()
    ER->>AP: execute(binding)
    AP->>AP: resolveAction(binding, snapshot)
    alt Action is setState
        AP->>SS: set(statePath, value)
    else Action is push
        AP->>SS: update(/navStack and /currentScreen)
    end
```

Sources: [packages/react-native/src/renderer.tsx:186-210]()

## Usage Patterns

### Catalog Setup
When defining a catalog for React Native, you combine `standardComponentDefinitions` and `standardActionDefinitions` with app-specific components like `Icon` [examples/react-native/lib/render/catalog.ts:4-38]().

```typescript
export const catalog = defineCatalog(schema, {
  components: {
    ...standardComponentDefinitions,
    Icon: {
      props: z.object({
        name: z.string(),
        size: z.number().nullable(),
        color: z.string().nullable(),
      }),
      slots: [],
      description: "Icon display using Ionicons.",
    },
  },
  actions: standardActionDefinitions,
});
```

Sources: [examples/react-native/lib/render/catalog.ts:4-54]()

### State Binding
Standard components support two-way binding expressions like `$bindState` to wire inputs directly into the state model [packages/react-native/src/renderer.tsx:218-222]().

Sources: [packages/react-native/src/renderer.tsx:218-236]()

---

# Page: Mobile-Specific Features

# Mobile-Specific Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chat/package.json](examples/chat/package.json)
- [examples/dashboard/package.json](examples/dashboard/package.json)
- [examples/no-ai/package.json](examples/no-ai/package.json)
- [examples/react-native/package.json](examples/react-native/package.json)
- [examples/react-pdf/package.json](examples/react-pdf/package.json)
- [examples/remotion/package.json](examples/remotion/package.json)
- [examples/stripe-app/drawer-app/package.json](examples/stripe-app/drawer-app/package.json)
- [examples/stripe-app/fullpage-app/package.json](examples/stripe-app/fullpage-app/package.json)
- [packages/react-native/src/renderer.tsx](packages/react-native/src/renderer.tsx)
- [packages/react-pdf/README.md](packages/react-pdf/README.md)
- [packages/react-pdf/src/render.tsx](packages/react-pdf/src/render.tsx)
- [packages/react-pdf/src/renderer.tsx](packages/react-pdf/src/renderer.tsx)
- [packages/react-state/src/index.tsx](packages/react-state/src/index.tsx)
- [packages/remotion/src/components/Renderer.tsx](packages/remotion/src/components/Renderer.tsx)

</details>



This document covers mobile-specific capabilities of the `@json-render/react-native` package, including touch interactions, native performance optimizations, Expo integration, navigation structures, and platform differences between iOS and Android.

For general React Native component definitions and the standard component catalog, see [Standard Components](7.1). For the core multi-platform architecture that enables React Native rendering, see [Multi-Platform Architecture](3.10).

---

## Overview

The `@json-render/react-native` package provides a mobile-optimized renderer that leverages React Native's native components and performance characteristics. Unlike web-based rendering, mobile rendering must account for touch interactions, platform-specific UI conventions, safe areas, and native performance constraints. The package uses a specialized schema that includes mobile-specific `defaultRules` to guide AI generation toward native mobile patterns like tab navigation and screen stacks [packages/react-native/src/schema.ts:10-90]().

The renderer implementation in `packages/react-native/src/renderer.tsx` manages element tree traversal, error boundaries (`ElementErrorBoundary`), and memoized node rendering (`ElementRenderer`) [packages/react-native/src/renderer.tsx:100-155]().

Sources: [packages/react-native/README.md:1-3](), [packages/react-native/src/schema.ts:10-90](), [packages/react-native/src/renderer.tsx:100-155]()

---

## Touch Interactions and Event Handling

### Touch Event Model

React Native components receive touch events rather than mouse events. The `json-render` event system (`emit`/`on`) maps to React Native's touch handling primitives via `ElementRenderer` [packages/react-native/src/renderer.tsx:185-212]().

**Touch Event Data Flow (Natural Language to Code Entity Space)**
```mermaid
graph TB
    subgraph "Natural Language Space"
        Touch["User Touch Gesture on Mobile Device"]
    end
    
    subgraph "Code Entity Space"
        RNComponent["React Native Component<br/>Pressable / Button"]
        EmitFn["emit(eventName: string)<br/>packages/react-native/src/renderer.tsx:188"]
        ActionContext["useActions()<br/>packages/react-native/src/renderer.tsx:35"]
        StateStore["useStateStore()<br/>packages/react-native/src/renderer.tsx:36"]
    end
    
    Touch --> RNComponent
    RNComponent --> EmitFn
    EmitFn --> ActionContext
    ActionContext --> StateStore
```
Sources: [packages/react-native/src/renderer.tsx:35-36](), [packages/react-native/src/renderer.tsx:185-212]()

**Key Touch Events in Mobile Catalogs:**
- `press` — Basic tap interaction, used for `Button`, `Pressable`, and `Chip` components.
- `longPress` — Press and hold interaction.
- `remove` — Specific to `Chip` components for deletion interactions.

The React Native schema explicitly instructs the AI to use `Pressable` components with actions like `setState`, `push`, and `pop` to handle navigation and state changes [packages/react-native/src/schema.ts:68-87]().

Sources: [packages/react-native/src/schema.ts:68-87](), [packages/react-native/README.md:148-160]()

---

## Native Performance Characteristics

### Component Rendering Pipeline

React Native components render to native views rather than DOM elements, providing significant performance advantages by offloading layout to the native thread.

**Mobile Rendering Pipeline (Code Entity Space Bridge)**
```mermaid
graph LR
    subgraph "Spec Definition"
        Spec["Spec JSON<br/>packages/react-native/src/renderer.tsx"]
    end
    
    subgraph "Rendering Pipeline"
        Renderer["Renderer & ElementRenderer<br/>packages/react-native/src/renderer.tsx:153"]
        Memo["React.memo Optimization<br/>packages/react-native/src/renderer.tsx:153"]
        Bridge["React Native Bridge"]
    end
    
    subgraph "Native Layer"
        Native["Native Views<br/>UIView / android.view.View"]
    end
    
    Spec --> Renderer
    Renderer --> Memo
    Memo --> Bridge
    Bridge --> Native
```
Sources: [packages/react-native/src/renderer.tsx:153-158]()

**Performance Optimizations:**

1.  **Native Component Reuse** — React Native reuses native view instances when possible.
2.  **Layout with Flexbox** — Layout calculations use the native Yoga engine.
3.  **Thread Separation** — UI thread remains responsive while the JavaScript thread processes spec updates.
4.  **Memoization** — The React Native renderer uses `React.memo` on `ElementRenderer` to prevent unnecessary re-renders during streaming updates [packages/react-native/src/renderer.tsx:153]().
5.  **Layout Rules** — The schema enforces specific layout patterns, such as requiring `flex:1` on the outermost vertical layout to ensure proper screen filling and scroll performance [packages/react-native/src/schema.ts:56-57]().

Sources: [packages/react-native/src/schema.ts:54-58](), [packages/react-native/src/renderer.tsx:153]()

---

## Expo Integration

### Expo Framework Support

The `@json-render/react-native` package is designed to work seamlessly with Expo, the recommended React Native development framework. The `example-react-native` application uses `expo-router/entry` as its main entry point [examples/react-native/package.json:5]().

**Expo Integration Architecture**
```mermaid
graph TB
    subgraph "Expo_Project_Structure"
        App["App Entry<br/>expo-router/entry<br/>examples/react-native/package.json:5"]
        Router["Expo Router<br/>expo-router"]
        JsonRender["json-render Components<br/>@json-render/react-native"]
        ExpoModules["Expo Modules<br/>expo-clipboard / expo-constants"]
    end
    
    App --> Router
    Router --> JsonRender
    JsonRender --> ExpoModules
```
Sources: [examples/react-native/package.json:1-35]()

**Expo Dependencies in Example:**
- `expo` — Core Expo SDK [examples/react-native/package.json:18]()
- `expo-router` — File-based routing [examples/react-native/package.json:21]()
- `expo-clipboard` — Clipboard access [examples/react-native/package.json:19]()
- `expo-constants` — Device constants [examples/react-native/package.json:20]()
- `expo-status-bar` — Status bar styling [examples/react-native/package.json:22]()
- `react-native-safe-area-context` — Safe area handling [examples/react-native/package.json:26]()
- `react-native-screens` — Native navigation primitives [examples/react-native/package.json:27]()
- `@expo/vector-icons` — Icon support [examples/react-native/package.json:14]()

### Development Workflow

The `example-react-native` project uses standard Expo scripts for development and testing:
- `npm run ios` — Starts Expo and opens the iOS simulator [examples/react-native/package.json:8]()
- `npm run android` — Starts Expo and opens the Android emulator [examples/react-native/package.json:9]()

Sources: [examples/react-native/package.json:1-35]()

---

## Navigation Structures

The React Native renderer supports complex navigation patterns through its schema rules. Unlike web routing, mobile navigation often involves tab bars and navigation stacks managed within a single application spec.

### Tab Navigation Pattern
The AI is instructed to use a combination of `Pressable` components, `setState` actions, and `visible` conditions.
- Tab buttons update a central `/activeTab` state path [packages/react-native/src/schema.ts:70-71]().
- Content panels use dynamic visibility based on that state path [packages/react-native/src/schema.ts:71-72]().
- Dynamic props are used to toggle icon names and colors for active states [packages/react-native/src/schema.ts:75-79]().

### Screen Stacks (Push/Pop)
The schema defines a "Screen Navigation" pattern where all screens are defined in the same spec [packages/react-native/src/schema.ts:82-83]().
- **Push**: Uses the `push` action to add a screen to the `/navStack` and update `/currentScreen` [packages/react-native/src/schema.ts:82-84]().
- **Pop**: Uses the `pop` action to return to the previous screen in the stack [packages/react-native/src/schema.ts:82-85]().

Sources: [packages/react-native/src/schema.ts:68-88](), [packages/react-native/README.md:198-205]()

---

## Platform-Specific Considerations

### iOS vs Android Differences

React Native abstracts many platform differences, but some considerations remain:

| Aspect | iOS | Android | json-render Impact |
| :----- | :-- | :------ | :----------------- |
| **Safe Areas** | Notch, Dynamic Island | Varies by device | Use `SafeArea` components [packages/react-native/README.md:101]() |
| **Status Bar** | Height varies | Height fixed | Handled by `expo-status-bar` [examples/react-native/package.json:22]() |
| **Navigation** | `UINavigationController` | Fragment-based | Uses `react-native-screens` [examples/react-native/package.json:27]() |
| **Icons** | SF Symbols (Native) | Material (Native) | Uses `@expo/vector-icons` [examples/react-native/package.json:14]() |

### Safe Area Handling

Mobile devices have non-rectangular screens with safe areas that must be respected. The `SafeArea` component is provided to handle these insets [packages/react-native/README.md:101]().

**Safe Area Architecture**
```mermaid
graph TB
    subgraph "Safe_Area_Architecture"
        Spec["Spec with SafeArea"]
        Renderer["ElementRenderer<br/>packages/react-native/src/renderer.tsx:153"]
        SafeAreaProvider["SafeAreaProvider<br/>from react-native-safe-area-context"]
        SafeAreaView["SafeAreaView"]
        Content["Component Tree"]
    end
    
    Spec --> Renderer
    SafeAreaProvider --> Renderer
    Renderer --> SafeAreaView
    SafeAreaView --> Content
```
Sources: [packages/react-native/README.md:101](), [packages/react-native/src/renderer.tsx:153-158]()

---

## Performance Best Practices

### Optimizing Spec Streaming

Mobile devices have less memory and CPU than desktop, requiring careful streaming optimization:

**Mobile Streaming Optimization**
```mermaid
graph TB
    subgraph "Mobile_Streaming_Optimization"
        Stream["JSONL Stream<br/>from AI"]
        Compiler["createSpecStreamCompiler()<br/>progressive compilation"]
        Memo["React.memo<br/>ElementRenderer<br/>packages/react-native/src/renderer.tsx:153"]
        Bridge["React Native Bridge"]
        Native["Native UI Thread"]
    end
    
    Stream --> Compiler
    Compiler --> Memo
    Memo --> Bridge
    Bridge --> Native
```
Sources: [packages/react-native/src/renderer.tsx:153]()

**Optimization Strategies:**
1.  **Freezing Off-screen Views**: The example uses `react-freeze` to reduce the overhead of components that are not currently visible [examples/react-native/package.json:24]().
2.  **Native Navigation**: Leveraging `react-native-screens` to ensure that navigation transitions use native primitives [examples/react-native/package.json:27]().
3.  **Integrity Checks**: The schema includes "CRITICAL INTEGRITY CHECKS" for the AI to ensure that child elements are output before or during the parent element's definition to avoid flickering or invisible branches [packages/react-native/src/schema.ts:60-62]().

Sources: [packages/react-native/src/schema.ts:60-63](), [examples/react-native/package.json:24-27](), [packages/react-native/src/renderer.tsx:153]()

---

# Page: Document and Media Renderers

# Document and Media Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>



This section provides an overview of the `@json-render` packages designed for generating non-interactive outputs, such as documents, emails, images, and videos. These renderers extend the core `json-render` philosophy of generating UI from JSON specifications to static and time-based media, enabling AI-driven creation of PDFs, emails, images, and videos.

The packages covered are:
- `@json-render/react-pdf`: For generating PDF documents [packages/react-pdf/package.json:5-9]().
- `@json-render/react-email`: For generating HTML emails.
- `@json-render/image`: For generating SVG and PNG images [packages/image/package.json:5-9]().
- `@json-render/remotion`: For generating videos.

Each of these renderers leverages the `json-render` catalog system to define components and their properties, allowing AI models to generate structured specifications that are then rendered into the target output format.

Sources: [packages/react-pdf/package.json:5-9](), [packages/image/package.json:5-9]()

## PDF Rendering API

The `@json-render/react-pdf` package, powered by `@react-pdf/renderer` [packages/react-pdf/package.json:64-64](), enables the generation of high-quality PDF documents from JSON specifications. It is primarily designed for server-side execution, producing static PDF output suitable for reports, invoices, and automated document generation [packages/react-pdf/package.json:5-9]().

This package provides specific server-side rendering APIs exposed via the `./server` entrypoint [packages/react-pdf/package.json:37-41]() for generating PDFs in-memory, as streams, or directly to disk:
- `renderToBuffer(spec)`: Renders a spec to an in-memory PDF buffer.
- `renderToStream(spec)`: Renders to a readable stream, ideal for piping to HTTP responses.
- `renderToFile(spec, path)`: Renders directly to a file on disk.

```mermaid
graph TD
    A["NaturalLanguagePrompt"] --> B["LLMServer"]
    B --> C["JsonSpec"]
    C --> D["renderToBuffer / renderToStream"]
    D --> E["PDFDocumentOutput"]

    classDef default stroke:#000,fill:none;
```

For details, see [PDF Rendering API](#8.1).

Sources: [packages/react-pdf/package.json:5-9](), [packages/react-pdf/package.json:37-41](), [packages/react-pdf/package.json:64-64]()

## PDF Components

The `@json-render/react-pdf` package includes a set of standard components specifically designed for PDF document generation. These components are available via the `./catalog` entrypoint [packages/react-pdf/package.json:42-46]() for schema definitions, allowing AI models to understand and generate valid PDF structures.

The components cover structural elements (`Document`, `Page`), layout components (`View`, `Row`, `Column`), content components (`Heading`, `Text`, `Image`, `Link`), and data/decoration components (`Table`, `List`, `Divider`, `PageNumber`).

For details, see [PDF Components](#8.2).

Sources: [packages/react-pdf/package.json:42-46]()

## Email Rendering API and Components

The `@json-render/react-email` package facilitates the generation of HTML emails from JSON specifications. It integrates with `@react-email` to provide a robust solution for creating cross-client compatible emails using catalog-driven definitions.

Key features include `renderToHtml` for transforming specifications into email-safe HTML strings, server-side entrypoints, and specialized components optimized for the rendering quirks of various email clients.

For details, see [Email Rendering API and Components](#8.3).

Sources: [packages/react-pdf/package.json:37-41]()

## Image Rendering (Satori)

The `@json-render/image` package enables the generation of SVG and PNG images from JSON specifications, leveraging the Satori library [packages/image/package.json:66-66](). This is particularly useful for creating dynamic Open Graph (OG) images, social media cards, or other programmatic image generation needs.

The package offers `renderToSvg` and `renderToPng` APIs, utilizing `resvg` for conversion to raster formats [packages/image/package.json:76-76](), alongside specialized layout catalog components [packages/image/package.json:44-48]().

```mermaid
graph TD
    A["SpecInput"] --> B["renderToSvg"]
    B --> C["SatoriEngine"]
    C --> D["SvgOutput"]
    D --> E["renderToPng"]
    E --> F["ResvgConverter"]
    F --> G["PngBufferOutput"]

    classDef default stroke:#000,fill:none;
```

For details, see [Image Rendering (Satori)](#8.4).

Sources: [packages/image/package.json:5-9](), [packages/image/package.json:44-48](), [packages/image/package.json:66-66](), [packages/image/package.json:76-76]()

## Remotion Video Rendering

The `@json-render/remotion` package extends the `json-render` framework to video generation, integrating with Remotion. This allows for the AI-driven creation of dynamic videos from JSON specifications, enabling complex animations and media compositions.

This package provides video components, a Timeline spec format, `ClipWrapper` utilities, and hooks for managing video state and server-side rendering pipelines.

For details, see [Remotion Video Rendering](#8.5).

Sources: [packages/react-pdf/package.json:5-9]()

---

# Page: PDF Rendering API

# PDF Rendering API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-native/src/renderer.tsx](packages/react-native/src/renderer.tsx)
- [packages/react-native/tsup.config.ts](packages/react-native/tsup.config.ts)
- [packages/react-pdf/README.md](packages/react-pdf/README.md)
- [packages/react-pdf/src/render.tsx](packages/react-pdf/src/render.tsx)
- [packages/react-pdf/src/renderer.tsx](packages/react-pdf/src/renderer.tsx)
- [packages/react-pdf/tsup.config.ts](packages/react-pdf/tsup.config.ts)
- [packages/react-state/src/index.tsx](packages/react-state/src/index.tsx)
- [packages/react/tsup.config.ts](packages/react/tsup.config.ts)
- [packages/remotion/src/components/Renderer.tsx](packages/remotion/src/components/Renderer.tsx)

</details>



This document covers the server-side PDF rendering functions provided by `@json-render/react-pdf`. These functions convert JSON-render specifications into PDF documents using `@react-pdf/renderer` as the underlying rendering engine.

For information about PDF component definitions and the catalog, see [PDF Components](8.2). For general rendering concepts across all platforms, see [Multi-Platform Architecture](3.10).

## Overview

The `@json-render/react-pdf` package provides core rendering functions for converting a JSON-render `Spec` object into PDF format. These functions are primarily used in server-side environments (Node.js) to generate documents, invoices, or reports from the same specifications used in web or mobile interfaces.

| Function | Output Type | Use Case |
|----------|-------------|----------|
| `renderToBuffer` | `Promise<Uint8Array>` | In-memory PDF generation for HTTP responses or cloud storage uploads. |
| `renderToStream` | `Promise<ReadableStream>` | Streaming PDFs directly to HTTP responses to minimize memory footprint. |
| `renderToFile` | `Promise<void>` | Writing PDFs directly to the local filesystem. |

All three functions accept a `Spec` object and optional `RenderOptions`.

Sources: [packages/react-pdf/README.md:138-149](), [packages/react-pdf/src/render.tsx:157-186]()

## Rendering Pipeline Architecture

The PDF rendering pipeline bridges the platform-agnostic `Spec` with the specific constraints of the `@react-pdf/renderer` engine.

**PDF Generation Flow**
```mermaid
graph TD
    subgraph Input["Input Layer"]
        SPEC["Spec Object<br/>@json-render/core"]
        OPTS["RenderOptions<br/>packages/react-pdf/src/render.tsx:23-27"]
    end
    
    subgraph Processing["Processing Layer"]
        BUILD_DOC["buildDocument<br/>packages/react-pdf/src/render.tsx:126-148"]
        RENDER_ELEM["renderElement<br/>packages/react-pdf/src/render.tsx:31-124"]
        RPDF_RENDER["@react-pdf/renderer<br/>(pdfRender, pdfRenderToBuffer, pdfRenderToStream)"]
        VIS["evaluateVisibility<br/>@json-render/core"]
        RES["resolveElementProps<br/>@json-render/core"]
    end
    
    subgraph Output["Output Layer"]
        BUFFER["renderToBuffer<br/>packages/react-pdf/src/render.tsx:157-163"]
        STREAM["renderToStream<br/>packages/react-pdf/src/render.tsx:168-174"]
        FILE["renderToFile<br/>packages/react-pdf/src/render.tsx:177-186"]
    end
    
    SPEC --> BUILD_DOC
    OPTS --> BUILD_DOC
    BUILD_DOC --> RENDER_ELEM
    RENDER_ELEM --> VIS
    RENDER_ELEM --> RES
    BUILD_DOC --> RPDF_RENDER
    
    RPDF_RENDER --> BUFFER
    RPDF_RENDER --> STREAM
    RPDF_RENDER --> FILE
    
    BUFFER --> MEM["In-memory Uint8Array"]
    STREAM --> PIPE["ReadableStream"]
    FILE --> DISK["Local .pdf File"]
```

Sources: [packages/react-pdf/src/render.tsx:31-148](), [packages/react-pdf/src/render.tsx:157-186]()

## Module Entrypoints

The package uses subpath exports defined in `packages/react-pdf/tsup.config.ts` to separate concerns between catalog definitions, standard components, and server-side rendering logic.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Entrypoint Space"
        MAIN["@json-render/react-pdf"]
        SERVER["@json-render/react-pdf/server"]
        CATALOG["@json-render/react-pdf/catalog"]
    end
    
    subgraph "Code Entities"
        DEFINE_REGISTRY["defineRegistry<br/>packages/react-pdf/src/renderer.tsx"]
        RENDER_TO_BUFFER["renderToBuffer<br/>packages/react-pdf/src/render.tsx:157-163"]
        STANDARD_COMPONENTS["standardComponents<br/>packages/react-pdf/src/components/standard.ts"]
        STANDARD_COMPONENT_DEFINITIONS["standardComponentDefinitions<br/>packages/react-pdf/src/catalog.ts"]
        SCHEMA["schema<br/>packages/react-pdf/src/schema.ts"]
    end
    
    MAIN --> DEFINE_REGISTRY
    MAIN --> RENDER_TO_BUFFER
    MAIN --> STANDARD_COMPONENTS
    SERVER --> RENDER_TO_BUFFER
    SERVER --> STANDARD_COMPONENT_DEFINITIONS
    SERVER --> SCHEMA
    CATALOG --> STANDARD_COMPONENT_DEFINITIONS
    CATALOG --> SCHEMA
```

The `/server` export provides server-safe functions for generating buffers or streams, while `/catalog` provides the schemas and definitions needed for AI integration.

Sources: [packages/react-pdf/README.md:173-177](), [packages/react-pdf/src/render.tsx:157-186](), [packages/react-pdf/tsup.config.ts:1-11]()

## Render Functions

The following functions are the primary entrypoints for generating PDF content from a JSON specification. These functions are designed for server-side execution and do not rely on React hooks or contexts, making them suitable for environments like Next.js API routes.

### renderToBuffer()
Renders a `Spec` to an in-memory `Uint8Array` (Buffer). This is suitable for returning PDF files directly from HTTP responses or for uploading to cloud storage.
```typescript
import { renderToBuffer } from "@json-render/react-pdf";
import type { Spec } from "@json-render/core";

const spec: Spec = { /* ... */ };
const buffer = await renderToBuffer(spec);
// Send buffer as HTTP response
```
Sources: [packages/react-pdf/README.md:138-141](), [packages/react-pdf/src/render.tsx:157-163]()

### renderToStream()
Renders a `Spec` to a `ReadableStream`. This method is recommended for large PDF documents to minimize memory usage by streaming the content directly to the client or another stream.
```typescript
import { renderToStream } from "@json-render/react-pdf";
import type { Spec } from "@json-render/core";

const spec: Spec = { /* ... */ };
const stream = await renderToStream(spec);
// Pipe stream to HTTP response
stream.pipe(res);
```
Sources: [packages/react-pdf/README.md:143-146](), [packages/react-pdf/src/render.tsx:168-174]()

### renderToFile()
Renders a `Spec` and saves the resulting PDF directly to a specified file path on the local disk.
```typescript
import { renderToFile } from "@json-render/react-pdf";
import type { Spec } from "@json-render/core";

const spec: Spec = { /* ... */ };
await renderToFile(spec, "./output.pdf");
```
Sources: [packages/react-pdf/README.md:148-149](), [packages/react-pdf/src/render.tsx:177-186]()

## Configuration and Options

### RenderOptions
The `renderToBuffer`, `renderToStream`, and `renderToFile` functions accept an optional `RenderOptions` object to customize the rendering process.

| Option | Type | Description |
|--------|------|-------------|
| `registry` | `RenderComponentRegistry` | A map of custom component types to their React component implementations. These are merged with (and can override) the standard components. |
| `includeStandard` | `boolean` | If `true` (default), the standard PDF components (e.g., `View`, `Text`, `Page`) are included. Set to `false` to use only custom components. |
| `state` | `Record<string, unknown>` | An initial state object used for resolving `$state` and `$computed` expressions within the `Spec`. This state is merged with any `spec.state`. |

Sources: [packages/react-pdf/src/render.tsx:23-27](), [packages/react-pdf/src/render.tsx:131-139]()

### defineRegistry()
For scenarios requiring interactive PDF previews within a React application (e.g., a UI editor), the `defineRegistry` function from `packages/react-pdf/src/renderer.tsx` is used. This function creates a component registry that integrates with the `@json-render/core` context system (state, actions, visibility) for dynamic and interactive rendering.

```typescript
import { defineRegistry } from "@json-render/react-pdf";
import { standardComponentDefinitions } from "@json-render/react-pdf/catalog";
import { View, Text } from "@react-pdf/renderer"; // Example React PDF components

const { registry } = defineRegistry(catalog, {
  components: {
    ...standardComponentDefinitions,
    Badge: ({ element }) => (
      <View style={{ backgroundColor: element.props.color ?? "#e5e7eb" }}>
        <Text>{element.props.label}</Text>
      </View>
    ),
  },
});
```
Sources: [packages/react-pdf/README.md:76-86](), [packages/react-pdf/src/renderer.tsx:1-76]()

## Implementation Details

### `renderElement` Function
The core of the server-side PDF rendering is the `renderElement` function [packages/react-pdf/src/render.tsx:31-124](). This recursive function traverses the `Spec` tree and converts each `UIElement` into a React component from the provided `registry`.

1. **Context Creation**: A `PropResolutionContext` is built for each element, containing the current `stateModel`, `repeatItem`, `repeatIndex`, and `repeatBasePath` [packages/react-pdf/src/render.tsx:43-48]().
2. **Visibility Evaluation**: It checks the `element.visible` property using `evaluateVisibility` from `@json-render/core` to conditionally render elements [packages/react-pdf/src/render.tsx:50-54]().
3. **Prop Resolution**: Dynamic properties (e.g., `$state`, `$item`, `$computed`) are resolved using `resolveElementProps` [packages/react-pdf/src/render.tsx:56-59]().
4. **Component Mapping**: The `resolvedElement.type` is mapped to a React component from the `registry` [packages/react-pdf/src/render.tsx:62-63]().
5. **Repeat Handling**: If an element has a `repeat` property, `renderElement` iterates over the specified data, creating multiple instances of the component and updating the `repeatItem`, `repeatIndex`, and `repeatBasePath` in the context for children [packages/react-pdf/src/render.tsx:65-105]().
6. **Children Rendering**: Recursively calls `renderElement` for all child elements defined in `resolvedElement.children` [packages/react-pdf/src/render.tsx:107-117]().

### `ElementRenderer` Component
In contrast to the server-side `renderElement` function, the `ElementRenderer` component [packages/react-pdf/src/renderer.tsx:153]() is used within a React environment (e.g., for interactive previews). It provides additional features like:

1. **Context Providers**: Integrates with React Contexts for state (`useStateStore`), visibility (`useVisibility`), and actions (`useActions`) [packages/react-pdf/src/renderer.tsx:161-163]().
2. **Event Emission**: Provides an `emit` function to trigger actions defined in the `Spec`'s `on` field. This function resolves action parameters using the current state snapshot [packages/react-pdf/src/renderer.tsx:188-212]().
3. **Error Boundaries**: Each `ElementRenderer` is wrapped in an `ElementErrorBoundary` to prevent individual component rendering errors from crashing the entire UI [packages/react-pdf/src/renderer.tsx:110-139]().
4. **Memoization**: `ElementRenderer` is memoized (`React.memo`) to optimize performance by preventing unnecessary re-renders of sub-trees when state changes do not affect them [packages/react-pdf/src/renderer.tsx:153-153]().

Sources: [packages/react-pdf/src/render.tsx:31-124](), [packages/react-pdf/src/renderer.tsx:110-212]()

---

# Page: PDF Components

# PDF Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/src/schema.ts](packages/image/src/schema.ts)
- [packages/ink/src/schema.ts](packages/ink/src/schema.ts)
- [packages/react-email/src/schema.ts](packages/react-email/src/schema.ts)
- [packages/react-native/src/schema.ts](packages/react-native/src/schema.ts)
- [packages/react-pdf/CHANGELOG.md](packages/react-pdf/CHANGELOG.md)
- [packages/react-pdf/src/schema.ts](packages/react-pdf/src/schema.ts)
- [packages/solid/src/schema.ts](packages/solid/src/schema.ts)
- [packages/svelte/src/schema.ts](packages/svelte/src/schema.ts)

</details>



This document describes the PDF-specific components provided by `@json-render/react-pdf` for generating PDF documents from generative UI specs. These components cover document structure, layout, content rendering, data tables, and page-level features. Each component is available in two forms: a Zod-based catalog definition for AI prompt generation and a React PDF implementation for rendering.

For information about PDF rendering APIs (`renderToBuffer`, `renderToStream`, `renderToFile`), see [PDF Rendering API](8.1). For general catalog and registry concepts, see [Component Registry](3.4).

---

## Component Categories

The `@json-render/react-pdf` package provides standard components organized into functional categories. These components map directly to `@react-pdf/renderer` primitives but are exposed via the JSON spec architecture [packages/react-pdf/tsup.config.ts:11]().

| Category | Components | Purpose |
|----------|------------|---------|
| **Document Structure** | `Document`, `Page` | Top-level document and page containers [apps/web/app/(main)/docs/api/react-pdf/page.mdx:138-166]() |
| **Layout** | `View`, `Row`, `Column` | Flexbox-based layout primitives [apps/web/app/(main)/docs/api/react-pdf/page.mdx:168-219]() |
| **Content** | `Heading`, `Text`, `Image`, `Link` | Text and media content rendering [apps/web/app/(main)/docs/api/react-pdf/page.mdx:221-277]() |
| **Data** | `Table`, `List` | Structured data display [apps/web/app/(main)/docs/api/react-pdf/page.mdx:279-287]() |
| **Decorative** | `Divider`, `Spacer` | Visual separation and spacing |
| **Page-Level** | `PageNumber` | Dynamic page information |

All components support the full `json-render` context system, including state management, visibility conditions, and repeat scopes for list rendering [apps/web/app/(main)/docs/api/react-pdf/page.mdx:71-73]().

**Sources:** [packages/react-pdf/tsup.config.ts:11](), [apps/web/app/(main)/docs/api/react-pdf/page.mdx:136-292]()

---

## Component Architecture and Import Paths

The package is designed with subpath exports to ensure server-side safety and minimize bundle sizes when only generating prompts. This separation allows the AI to understand the component schema without loading the heavy PDF rendering engine.

### Diagram: "PDF Component Architecture"
```mermaid
graph LR
    subgraph "CatalogSpace[Catalog Space (Server-Safe)]"
        CatalogImport["@json-render/react-pdf/catalog<br/>━━━━━━━━━━━━━━━<br/>standardComponentDefinitions<br/>(Zod schemas + AI descriptions)"]
    end
    
    subgraph "ImplementationSpace[Implementation Space]"
        ServerImport["@json-render/react-pdf/server<br/>━━━━━━━━━━━━━━━<br/>standardComponents<br/>(React PDF implementations)"]
        
        MainImport["@json-render/react-pdf<br/>━━━━━━━━━━━━━━━<br/>standardComponents<br/>+ renderToBuffer/Stream/File"]
    end
    
    CatalogImport -->|"Define Catalog"| PromptGen["AI Prompt Generation<br/>(No React PDF dependency)"]
    ServerImport -->|"Map to Registry"| Rendering["PDF Generation<br/>(Server-side)"]
    MainImport -->|"Full API"| Rendering
```

**Key Export Subpaths:**
- **`@json-render/react-pdf/catalog`**: Contains `standardComponentDefinitions`. Use this for `defineCatalog` to avoid importing the heavy `@react-pdf/renderer` logic into your prompt generation layer [packages/react-pdf/tsup.config.ts:4]().
- **`@json-render/react-pdf/server`**: Provides `standardComponents` and rendering utilities optimized for server environments [packages/react-pdf/tsup.config.ts:4]().
- **`@json-render/react-pdf/render`**: Specific entry point for the core rendering functions [packages/react-pdf/tsup.config.ts:4]().

**Sources:** [packages/react-pdf/tsup.config.ts:4](), [apps/web/app/(main)/docs/api/react-pdf/page.mdx:20-27]()

---

## Document Structure Components

### Document
The root container. Every PDF spec must have a `Document` type at its root. It maps to the `@react-pdf/renderer` `Document` component [apps/web/app/(main)/docs/api/react-pdf/page.mdx:140-143]().

**Props [apps/web/app/(main)/docs/api/react-pdf/page.mdx:144-150]():**
- `title`: Document metadata title.
- `author`: Document metadata author.
- `subject`: Document metadata subject.

### Page
Represents a physical page. Must be a direct child of `Document` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:152-154]().

**Props [apps/web/app/(main)/docs/api/react-pdf/page.mdx:156-166]():**
- `size`: Standard sizes like "A4", "A3", "LETTER", or "LEGAL".
- `orientation`: "portrait" or "landscape".
- `marginTop`, `marginBottom`, `marginLeft`, `marginRight`: Numeric margin values.
- `backgroundColor`: Background color for the entire page.

**Sources:** [apps/web/app/(main)/docs/api/react-pdf/page.mdx:140-166]()

---

## Layout Components

PDF layout uses a Flexbox model provided by Yoga (via `@react-pdf/renderer`). Components are styled using standard CSS-like properties that the AI can easily manipulate.

### Diagram: "PDF Layout Tree"
```mermaid
graph TD
    "Document[Root]" --> "Page[Container]"
    "Page[Container]" --> "View[Flexbox]"
    "View[Flexbox]" --> "Row[flexDirection: row]"
    "View[Flexbox]" --> "Column[flexDirection: column]"
    
    "Row[flexDirection: row]" --> Content["Heading, Text, Image, Link"]
    "Column[flexDirection: column]" --> Content
```

### View
The generic container for grouping elements. It supports standard flex properties including `padding`, `margin`, `backgroundColor`, `borderWidth`, `alignItems`, and `justifyContent` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:170-190]().

### Row / Column
Convenience components for directional layouts.
- **`Row`**: Horizontal flex layout with optional `wrap` and `gap` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:192-206]().
- **`Column`**: Vertical flex layout [apps/web/app/(main)/docs/api/react-pdf/page.mdx:208-219]().

**Sources:** [apps/web/app/(main)/docs/api/react-pdf/page.mdx:170-219]()

---

## Content Components

### Heading & Text
- **`Heading`**: Specialized text component for `h1`-`h4` levels with configurable alignment and color [apps/web/app/(main)/docs/api/react-pdf/page.mdx:223-234]().
- **`Text`**: Standard body text. Supports `fontSize`, `fontWeight` ("normal" | "bold"), `fontStyle` ("normal" | "italic"), and `lineHeight` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:236-250]().

### Image
Renders an image from a URL [apps/web/app/(main)/docs/api/react-pdf/page.mdx:252-254]().
- **Props**: `src`, `width`, `height`, and `objectFit` ("contain" | "cover" | "fill" | "none") [apps/web/app/(main)/docs/api/react-pdf/page.mdx:256-263]().

### Link
A clickable hyperlink within the PDF document [apps/web/app/(main)/docs/api/react-pdf/page.mdx:265-267]().
- **Props**: `text` (visible content) and `href` (destination URL) [apps/web/app/(main)/docs/api/react-pdf/page.mdx:269-276]().

**Sources:** [apps/web/app/(main)/docs/api/react-pdf/page.mdx:223-276]()

---

## Data Components

### Table
A high-level component for rendering tabular data. It abstracts the complex nested `View` structure usually required for PDF tables in `@react-pdf/renderer` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:280-282]().
- **Props**: `columns` (array of objects with `header`, `width`, and `align`), `rows` (2D array of strings), `headerBackgroundColor`, and `headerTextColor` [apps/web/app/(main)/docs/api/react-pdf/page.mdx:284-292]().

**Sources:** [apps/web/app/(main)/docs/api/react-pdf/page.mdx:280-292]()

---

## Implementation Flow

The following diagram illustrates how a PDF component travels from a Zod definition to a rendered binary.

### Diagram: "PDF Rendering Pipeline"
```mermaid
graph TB
    subgraph "DefinitionSpace[Definition (Catalog)]"
        SB["SchemaBuilder (core)"] --> Zod["standardComponentDefinitions (react-pdf/catalog)"]
    end

    subgraph "MappingSpace[Mapping (Registry)]"
        Zod --> DR["defineRegistry (react-pdf)"]
        Impl["standardComponents (react-pdf/server)"] --> DR
    end

    subgraph "ExecutionSpace[Execution (Renderer)]"
        DR --> CR["Renderer (react-pdf)"]
        Spec["JSON Spec"] --> CR
        CR --> PDF["@react-pdf/renderer Primitives"]
    end

    PDF --> Output["renderToBuffer / renderToFile"]
```

1.  **`standardComponentDefinitions`**: Zod schemas defining the props LLMs are allowed to use. Exported from `@json-render/react-pdf/catalog` [packages/react-pdf/tsup.config.ts:4]().
2.  **`standardComponents`**: The actual React components that use `@react-pdf/renderer` (e.g., `<View>`, `<Text>`). Exported from `@json-render/react-pdf/server` [packages/react-pdf/tsup.config.ts:4]().
3.  **`defineRegistry`**: Bridges the two, ensuring that the implementations satisfy the Zod schemas [apps/web/app/(main)/docs/api/react-pdf/page.mdx:82-93]().

**Sources:** [packages/react-pdf/tsup.config.ts:4](), [apps/web/app/(main)/docs/api/react-pdf/page.mdx:20-106]()

---

# Page: Email Rendering API and Components

# Email Rendering API and Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/react-email/package.json](examples/react-email/package.json)
- [examples/svelte-chat/package.json](examples/svelte-chat/package.json)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/react-email/package.json](packages/react-email/package.json)

</details>



The `@json-render/react-email` package provides a specialized renderer for converting JSON specifications into responsive, production-ready HTML emails. It leverages the `@react-email/components` library to ensure cross-client compatibility while maintaining the core `json-render` philosophy of AI-driven interface generation.

## Overview and Purpose

The Email Rendering API bridges the gap between dynamic LLM-generated content and the rigid constraints of email clients (such as Outlook, Gmail, and Apple Mail). It provides a set of validated email primitives that map directly to high-quality HTML output.

### Key Features
- **Server-Side Rendering**: Convert specs to static HTML strings using `renderToHtml` [packages/react-email/src/render.tsx:159-165]().
- **Responsive Layouts**: Built-in support for tables, columns, and sections that work across mobile and desktop clients [packages/react-email/README.md:89-96]().
- **AI-Optimized Catalog**: A pre-defined catalog of email components designed for LLM prompting [packages/react-email/package.json:42-46]().
- **Type Safety**: Full Zod-backed schema validation for all email props [packages/react-email/README.md:54-62]().

Sources: [packages/react-email/src/render.tsx:159-165](), [packages/react-email/README.md:89-96](), [packages/react-email/package.json:42-46](), [packages/react-email/README.md:54-62]()

---

## Core Rendering Functions

The package exports specialized entry points for different environments, primarily focusing on server-side HTML generation.

### `renderToHtml`
This is the primary function used to transform a JSON spec into a final HTML string. It handles the internal React rendering cycle and applies the necessary CSS inlining required for email clients. The `renderToHtml` function is designed to be server-safe, resolving the spec tree without React hooks or contexts [packages/react-email/src/render.tsx:159-165]().

The `renderToPlainText` function is also available for generating plain text versions of emails [packages/react-email/src/render.tsx:168-176]().

| Function | Module | Purpose |
| :--- | :--- | :--- |
| `renderToHtml` | `./render` | Converts a `Spec` into a complete HTML document string. |
| `renderToPlainText` | `./render` | Converts a `Spec` into a plain text email string. |
| `emailCatalog` | `./catalog` | The standard catalog containing email-specific component definitions. |

### Data Flow: Spec to HTML
The following diagram illustrates how a JSON specification is processed by the Email Rendering API to produce a final email, bridging natural concepts to code entities.

**Email Generation Pipeline**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NSpec[""JSON Spec (RFC 6902)""]
        NCatalog[""Email Component Catalog""]
    end

    subgraph "CodeEntitySpace"
        BuildDocument[""buildDocument (packages/react-email/src/render.tsx:124)""]
        Registry[""RenderComponentRegistry""]
        RenderToHtml[""renderToHtml (packages/react-email/src/render.tsx:159)""]
        ReactEmailRender[""@react-email/render package""]
    end

    subgraph "OutputSpace"
        HTML[""Final HTML String""]
    end

    NSpec --> BuildDocument
    NCatalog --> Registry
    Registry --> BuildDocument
    BuildDocument --> RenderToHtml
    RenderToHtml --> ReactEmailRender
    ReactEmailRender --> HTML
```
Sources: [packages/react-email/package.json:31-51](), [packages/react-email/package.json:62-66](), [packages/react-email/src/render.tsx:124-150](), [packages/react-email/src/render.tsx:159-165]()

---

## AI Integration and Prompting

To generate emails using an LLM, the `emailCatalog` provides the necessary system prompt instructions. This ensures the AI only uses components that are supported by the email renderer.

### Schema Definition
The email schema is defined using `defineSchema`, establishing a contract for both the `Spec` (the generated output) and the `Catalog` (the available components).

**Email Schema Structure**
```mermaid
classDiagram
    class "ReactEmailSchema" {
        +Spec spec
        +Catalog catalog
    }
    class "Spec" {
        +String root
        +Record elements
    }
    class "Catalog" {
        +Map components
    }
    "ReactEmailSchema" --|> "Spec" : "defines"
    "ReactEmailSchema" --|> "Catalog" : "defines"
```
Sources: [packages/react-email/README.md:51-64]()

### Implementation in Next.js Route
In a typical implementation, the `emailCatalog.prompt()` method is used to generate the system instructions for the LLM.

```typescript
// Example usage in an API route
import { emailCatalog } from "@json-render/react-email/catalog";
import { buildUserPrompt } from "@json-render/core";

const SYSTEM_PROMPT = emailCatalog.prompt();

export async function POST(req: Request) {
  const { prompt, startingSpec } = await req.json();
  
  const userPrompt = buildUserPrompt({
    prompt,
    currentSpec: startingSpec,
  });

  // Call LLM with SYSTEM_PROMPT and userPrompt
}
```
Sources: [packages/react-email/package.json:42-46]()

---

## Email Component System and Layout Rules

The email renderer utilizes a specific set of components that map to `@react-email` primitives. These are strictly defined in the catalog to prevent the AI from generating invalid HTML tags.

### Critical Rules for AI Generation
The schema defines several `defaultRules` that the AI must follow to ensure valid email generation:
- **Root Requirement**: The root element MUST be an `Html` component, containing `Head` and `Body` [packages/react-email/README.md:83-87]().
- **Layout Primitives**: Use `Section`, `Row`, and `Column` for layout, which map to table-based structures [packages/react-email/README.md:89-96]().
- **Styling**: All styles MUST be inline as email clients often strip `<style>` tags.
- **Static Content**: Emails are static; no interactive actions or form inputs are supported.
- **Integrity**: Every element referencing children must have those children defined in the elements map.

### Standard Components
The `@json-render/react-email` package provides a set of standard components that wrap `@react-email/components`. These are available via `standardComponents` [packages/react-email/src/render.tsx:12-15]().

**Document Structure Components**

| Component | Description |
|-----------|-------------|
| `Html` | Top-level email wrapper. Must be the root element. |
| `Head` | Email head section. |
| `Body` | Email body wrapper. |

**Layout Components**

| Component | Description |
|-----------|-------------|
| `Container` | Constrains content width. |
| `Section` | Groups related content. |
| `Row` | Horizontal layout row. |
| `Column` | Column within a Row. |

**Content Components**

| Component | Description |
|-----------|-------------|
| `Heading` | Heading text (h1–h6). |
| `Text` | Body text paragraph. |
| `Link` | Hyperlink. |
| `Button` | Call-to-action button. |
| `Image` | Image from URL. |
| `Hr` | Horizontal rule. |

**Utility Components**

| Component | Description |
|-----------|-------------|
| `Preview` | Inbox preview text. |
| `Markdown` | Markdown content as email-safe HTML. |

Sources: [packages/react-email/README.md:83-115](), [packages/react-email/src/render.tsx:12-15]()

### Component Mapping
**Component Mapping Diagram**
```mermaid
classDiagram
    class "JSONSpecComponent" {
        +String type
        +Object props
    }
    class "standardComponentDefinitions" {
        +defineCatalog()
    }
    class "ReactEmailComponents" {
        +Html
        +Button
        +Text
        +Img
        +Container
        +Section
        +Row
        +Column
        +Heading
        +Link
        +Hr
        +Preview
        +Markdown
    }

    "JSONSpecComponent" --> "standardComponentDefinitions" : "ValidatedBy"
    "standardComponentDefinitions" --> "ReactEmailComponents" : "MapsTo"
```
Sources: [packages/react-email/README.md:51-64](), [packages/react-email/README.md:83-115]()

---

## Package Structure

The package is organized into multiple entry points to support different usage patterns.

| Entry Point | File | Purpose |
| :--- | :--- | :--- |
| `@json-render/react-email` | `index.js` | Main entry point for React-based email components. |
| `@json-render/react-email/server` | `server.js` | Utilities for server-side execution. This entry point provides `schema` and `standardComponentDefinitions` without pulling in React or `@react-email/components` [packages/react-email/README.md:134-138](). |
| `@json-render/react-email/catalog` | `catalog.js` | The component definitions and schemas for AI prompting. |
| `@json-render/react-email/render` | `render.js` | The `renderToHtml` and `renderToPlainText` implementations [packages/react-email/src/render.tsx:159-176](). |

Sources: [packages/react-email/package.json:31-52](), [packages/react-email/README.md:134-138](), [packages/react-email/src/render.tsx:159-176]()

---

# Page: Image Rendering (Satori)

# Image Rendering (Satori)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/image/package.json](examples/image/package.json)
- [packages/image/CHANGELOG.md](packages/image/CHANGELOG.md)

</details>



The `@json-render/image` package provides a server-side image renderer for the `json-render` ecosystem. It enables the conversion of JSON UI specifications into static SVG and PNG images by leveraging **Satori** and **resvg**. This is particularly useful for generating dynamic Open Graph (OG) images, social media cards, or any server-side visual assets derived from the same UI schemas used in web or mobile applications.

## Overview and Integration

The package bridges the gap between the generative UI JSON spec and static image formats. It uses Satori to convert HTML/CSS-like structures into SVGs and optionally uses `resvg-js` to rasterize those SVGs into PNGs.

### Key Capabilities
- **SVG Generation**: `renderToSvg` converts a React element tree (derived from a spec) into a standard SVG string [packages/image/src/render.tsx:177-189]().
- **PNG Generation**: `renderToPng` converts the resulting SVG into a high-quality PNG buffer [packages/image/src/render.tsx:191-216]().
- **Satori Integration**: Uses Vercel's Satori engine for high-performance, layout-accurate rendering [packages/image/package.json:17-17]().

Sources: [packages/image/src/render.tsx:177-216](), [packages/image/package.json:17-17]()

## Core Rendering Functions

The API is exposed via several entry points defined in the package exports, including `/server`, `/catalog`, and `/render` [packages/image/CHANGELOG.md:65-66]().

### Image Generation Flow

The following diagram illustrates the data flow from a JSON Spec to a final Image asset.

**Spec to Image Transformation Pipeline**
```mermaid
graph TD
    subgraph "InputSpace"
        A["JSON Spec"] --> B["buildTree(spec, options)"]
        C["ComponentRegistry"] --> B
    end

    subgraph "ProcessingSpace"
        B -- "React.ReactElement Tree" --> D["renderToSvg(tree, options)"]
        D -- "Layout" --> E["Satori Engine"]
        F["Fonts Buffer"] --> E
        E -- "Output" --> G["SVG String"]
    end

    subgraph "OutputSpace"
        G -- "renderToPng(svg, options)" --> H["@resvg/resvg-js"]
        H -- "Rasterize" --> I["PNG Buffer"]
    end
```
Sources: [packages/image/src/render.tsx:147-169](), [packages/image/src/render.tsx:177-189](), [packages/image/src/render.tsx:191-216]()

## Implementation Details

The core rendering logic resides in `packages/image/src/render.tsx`.

### `renderElement` Function
The `renderElement` function recursively traverses the `Spec` to build a React element tree.
- It resolves element props using `resolveElementProps` [packages/image/src/render.tsx:55-58]().
- It handles conditional visibility via `evaluateVisibility` [packages/image/src/render.tsx:49-53]().
- It supports `repeat` directives, iterating over arrays in the state model and creating multiple instances of a component [packages/image/src/render.tsx:64-104]().
- It uses a `ComponentRegistry` to map component types to their React implementations [packages/image/src/render.tsx:61-61]().

```mermaid
graph TD
    A["renderElement(elementKey, spec, registry, stateModel, ...)"] --> B{"Element exists?"}
    B -- Yes --> C{"Evaluate Visibility?"}
    C -- Hidden --> D["Return null"]
    C -- Visible --> E["Resolve Props"]
    E --> F{"Component in Registry?"}
    F -- No --> D
    F -- Yes --> G{"Has Repeat directive?"}
    G -- Yes --> H["Iterate items in stateModel"]
    H --> I["For each item: render child elements recursively"]
    I --> J["Return React.Fragment with repeated components"]
    G -- No --> K["Render child elements recursively"]
    K --> L["Return React.ReactElement"]
```
Sources: [packages/image/src/render.tsx:30-122]()

### `buildTree` Function
The `buildTree` function orchestrates the creation of the React element tree from the `Spec`.
- It merges the `spec.state` with any `options.state` provided [packages/image/src/render.tsx:157-160]().
- It combines `standardComponents` with any `customRegistry` [packages/image/src/render.tsx:162-165]().
- It calls `renderElement` for the root element of the spec [packages/image/src/render.tsx:167-167]().

Sources: [packages/image/src/render.tsx:147-169]()

### `getDimensions` Function
This utility determines the final image dimensions. It prioritizes `width` and `height` from `RenderOptions`, falling back to the `Frame` component's props in the `Spec`, and finally defaulting to `1200x630` [packages/image/src/render.tsx:130-145]().

Sources: [packages/image/src/render.tsx:130-145]()

### `renderToSvg` Function
This is the primary function for SVG output.
- It calls `buildTree` to get the React element tree [packages/image/src/render.tsx:181-181]().
- It calls `getDimensions` to determine the output size [packages/image/src/render.tsx:182-182]().
- It then invokes `satori` with the React tree, dimensions, and provided fonts [packages/image/src/render.tsx:184-188]().

Sources: [packages/image/src/render.tsx:177-189]()

### `renderToPng` Function
This function handles PNG output.
- It first calls `renderToSvg` to obtain the SVG string [packages/image/src/render.tsx:200-200]().
- It dynamically imports `@resvg/resvg-js` to avoid bundling it if not needed [packages/image/src/render.tsx:203-211]().
- It then uses `Resvg` to rasterize the SVG into a PNG `Uint8Array` [packages/image/src/render.tsx:213-214]().

Sources: [packages/image/src/render.tsx:191-216]()

### Satori and Font Management
Rendering text in Satori requires explicit font data. In production environments, this involves loading `.ttf` or `.otf` files (such as `Geist-Regular.ttf`) as `ArrayBuffer` objects and passing them to the rendering function.

| Entity | Role | Source |
| :--- | :--- | :--- |
| `Satori` | Core layout engine that converts React elements to SVG | [packages/image/package.json:17-17]() |
| `@resvg/resvg-js` | Optional peer dependency for SVG-to-PNG conversion | [packages/image/package.json:16-16]() |
| `renderToSvg` | Primary export for SVG generation | [packages/image/src/render.tsx:177-189]() |
| `renderToPng` | Primary export for PNG generation | [packages/image/src/render.tsx:191-216]()

Sources: [packages/image/package.json:16-17](), [packages/image/src/render.tsx:177-216]()

### Open Graph (OG) Image Generation Pattern
The framework is frequently used to generate OG images dynamically. The package is designed to work within Next.js Edge Runtime or Node.js environments. A common pattern involves a dedicated route (e.g., `app/og/route.tsx`) that calls a rendering utility like `renderToPng` [examples/image/package.json:7-7]().

**Code Entity Association: Rendering API**
```mermaid
graph LR
    subgraph "PackageExports"
        P1["@json-render/image"]
        P2["@json-render/image/server"]
        P3["@json-render/image/render"]
        P4["@json-render/image/catalog"]
    end

    subgraph "Functions"
        F1["renderToSvg"]
        F2["renderToPng"]
    end

    P3 -- "exports" --> F1
    P3 -- "exports" --> F2
    "NextApiRoute[app/og/route.tsx]" -- "calls" --> F1
    "NextApiRoute[app/og/route.tsx]" -- "calls" --> F2
```
Sources: [packages/image/CHANGELOG.md:65-66](), [packages/image/src/render.tsx:177-216](), [examples/image/package.json:7-7]()

## Image Catalog Components

The `@json-render/image` package provides a set of standard components optimized for image rendering. These components are defined in the package source and their schemas in `packages/image/src/schema.ts` [packages/image/CHANGELOG.md:63-64](). They are designed to be compatible with Satori's layout constraints.

The `standardComponentDefinitions` are available for use when defining a custom catalog [packages/image/CHANGELOG.md:64-64]().

### Root Component

| Component | Description |
|-----------|-------------|
| `Frame` | Root image container. Defines `width`, `height`, and `backgroundColor`. Must be the root element. |

### Layout Components

| Component | Description |
|-----------|-------------|
| `Box` | Generic container with `padding`, `margin`, `background`, `border`, and flex alignment. |
| `Row` | Horizontal flex layout with `gap`, `align`, `justify`. |
| `Column` | Vertical flex layout with `gap`, `align`, `justify`. |

### Content Components

| Component | Description |
|-----------|-------------|
| `Heading` | `h1-h4` heading text with `color` and `alignment`. |
| `Text` | Body text with `fontSize`, `color`, `weight`, `style`, and `alignment`. |
| `Image` | Image from a URL with `width`, `height`, and `borderRadius`. |

### Decorative Components

| Component | Description |
|-----------|-------------|
| `Divider` | Horizontal line separator. |
| `Spacer` | Empty vertical space. |

Sources: [packages/image/CHANGELOG.md:63-64]()

## Usage Example

To generate an image from a spec, you typically combine the `@json-render/image` utilities with your catalog and registry.

```typescript
import { renderToPng } from '@json-render/image/render';
import type { Spec } from "@json-render/core";

const spec: Spec = {
  root: "frame",
  elements: {
    frame: {
      type: "Frame",
      props: { width: 1200, height: 630, backgroundColor: "#1a1a2e" },
      children: ["heading", "subtitle"],
    },
    heading: {
      type: "Heading",
      props: { text: "Hello World", level: "h1", color: "#ffffff" },
      children: [],
    },
    subtitle: {
      type: "Text",
      props: { text: "Generated from JSON", fontSize: 24, color: "#a0a0b0" },
      children: [],
    },
  },
};

async function generatePng(spec: Spec) {
  const png = await renderToPng(spec, {
    fonts: [
      {
        name: "Inter",
        data: await fetch("https://example.com/Inter-Regular.ttf").then((r) =>
          r.arrayBuffer()
        ),
        weight: 400,
        style: "normal",
      },
    ],
  });
  return png;
}
```
Sources: [packages/image/src/render.tsx:191-216]()

## Server-Side APIs

The `renderToSvg` and `renderToPng` functions are designed for server-side execution.

```typescript
import { renderToSvg, renderToPng } from "@json-render/image/render";
import type { Spec } from "@json-render/core";

// Render to an SVG string
const svg: Promise<string> = await renderToSvg(spec, { fonts });

// Render to a PNG buffer (requires @resvg/resvg-js)
const png: Promise<Uint8Array> = await renderToPng(spec, { fonts });
```

### `RenderOptions`

| Option | Type | Default | Description |
|--------|------|---------|-------------|
| `fonts` | `SatoriOptions['fonts']` | `[]` | Font data for text rendering |
| `width` | `number` | Frame prop | Override image width |
| `height` | `number` | Frame prop | Override image height |
| `registry` | `Record<string, Component>` | `{}` | Custom component overrides |
| `includeStandard` | `boolean` | `true` | Include standard components |
| `state` | `Record<string, unknown>` | `{}` | Initial state values |

Sources: [packages/image/src/render.tsx:17-26]()

## Server-Safe Import

To import schema and catalog definitions without pulling in React or Satori, use the `/server` entrypoint [packages/image/CHANGELOG.md:65-66]():

```typescript
import { schema, standardComponentDefinitions } from "@json-render/image/server";
```
This is useful for defining catalogs in environments where React is not available or desired, such as during AI prompt generation.

Sources: [packages/image/CHANGELOG.md:65-66]()

## Dependencies and Constraints
- **React Dependency**: The image renderer requires `react` as a peer dependency to process the component tree before passing it to Satori [examples/image/package.json:26-27]().
- **Zod**: Used for prop validation within the image-specific components [examples/image/package.json:33-33]().
- **resvg-js**: This is an optional peer dependency. It must be installed manually if PNG output is required [packages/image/CHANGELOG.md:62]().
- **Layout Limitations**: Because it uses Satori, the supported CSS subset is primarily limited to Flexbox. CSS Grid is not supported by the underlying engine.

Sources: [examples/image/package.json:26-33](), [packages/image/CHANGELOG.md:62]()

---

# Page: Remotion Video Rendering

# Remotion Video Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/remotion/app/api/generate/route.ts](examples/remotion/app/api/generate/route.ts)
- [examples/remotion/app/page.tsx](examples/remotion/app/page.tsx)
- [examples/remotion/lib/catalog.ts](examples/remotion/lib/catalog.ts)
- [packages/remotion/src/components/ClipWrapper.tsx](packages/remotion/src/components/ClipWrapper.tsx)
- [packages/remotion/src/components/hooks.ts](packages/remotion/src/components/hooks.ts)
- [packages/remotion/src/components/index.ts](packages/remotion/src/components/index.ts)
- [packages/remotion/src/components/standard.tsx](packages/remotion/src/components/standard.tsx)
- [packages/remotion/src/components/types.ts](packages/remotion/src/components/types.ts)
- [packages/remotion/src/schema.ts](packages/remotion/src/schema.ts)

</details>



This document covers the `@json-render/remotion` package, which provides generative video capabilities through the Remotion framework. It details video-specific components, the timeline spec format, `ClipWrapper`, animation hooks, catalog integration, and server-side generation.

---

## 1. Package Overview

The `@json-render/remotion` package enables programmatic video generation from JSON specifications. Unlike standard UI renderers that output hierarchical element trees, `@json-render/remotion` builds time-sequenced timeline structures (`TimelineSpec`) [packages/remotion/src/schema.ts:136-169]().

**Key Exports:**
- `Renderer`: The main React component that renders a `TimelineSpec` [packages/remotion/src/components/Renderer.tsx:37]().
- `ClipWrapper`: A higher-order component handling transitions and declarative motion [packages/remotion/src/components/ClipWrapper.tsx:23-50]().
- `useTransition` & `useMotion`: Hooks for calculating frame-based animation styles [packages/remotion/src/components/hooks.ts:16-115]().
- Standard components such as `TitleCard`, `ImageSlide`, `SplitScreen`, `QuoteCard`, and `StatCard` [packages/remotion/src/components/standard.tsx:1-485]().

Sources: [packages/remotion/src/components/index.ts:1-37](), [packages/remotion/src/components/types.ts:1-138]()

---

## 2. Timeline Spec Format & Schema

The Remotion renderer uses a timeline-based schema defined via `defineSchema` [packages/remotion/src/schema.ts:144](). The spec comprises composition metadata, tracks, timed clips, and audio configuration [packages/remotion/src/schema.ts:147-169]().

### Spec Structure
- **`composition`**: Global video settings (`id`, `fps`, `width`, `height`, `durationInFrames`) [packages/remotion/src/schema.ts:148-160]().
- **`tracks`**: Layers for organizing visual elements (`video`, `overlay`, `text`) [packages/remotion/src/schema.ts:162-169]().
- **`clips`**: Individual timed elements referencing catalog components with props, start frames (`from`), durations, transitions, and motion configurations [packages/remotion/src/schema.ts:32-33]().
- **`audio`**: Track definitions for background music or voiceovers [packages/remotion/src/components/types.ts:106]().

Sources: [packages/remotion/src/schema.ts:1-169](), [packages/remotion/src/components/types.ts:96-108]()

---

## 3. Component Architecture & ClipWrapper

The Remotion renderer maps a `TimelineSpec` to a series of Remotion `Sequence` components. Each `Clip` is wrapped in `ClipWrapper` [packages/remotion/src/components/ClipWrapper.tsx:23](), which evaluates frame-based transformations.

### Rendering Pipeline
The following diagram bridges natural language prompt generation and the code entities handling video rendering execution.

Title: "RemotionRenderingPipeline"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        PROMPT["remotionPromptTemplate()"]
        AI["LLMStreamResponse"]
    end

    subgraph "CodeEntitySpace"
        COMPILER["createSpecStreamCompiler()"]
        SPEC["TimelineSpec"]
        WRAP["ClipWrapper"]
        UTRAN["useTransition()"]
        UMOT["useMotion()"]
        STD["TitleCard / ImageSlide"]
    end

    AI -->|stream| COMPILER
    COMPILER -->|compiles| SPEC
    SPEC -->|clips| WRAP
    WRAP -->|calls| UTRAN
    WRAP -->|calls| UMOT
    UTRAN & UMOT -->|combines styles| WRAP
    WRAP -->|renders| STD
```

Sources: [packages/remotion/src/components/ClipWrapper.tsx:23-50](), [packages/remotion/src/schema.ts:9-130](), [packages/remotion/src/components/hooks.ts:16-115]()

---

## 4. Animation Hooks: Transition & Motion Systems

The package provides two core animation hooks inside `[packages/remotion/src/components/hooks.ts]()`:

### `useTransition`
Calculates frame-based styles for `transitionIn` and `transitionOut` properties (e.g., `fade`, `slideLeft`, `slideRight`, `slideUp`, `slideDown`, `zoom`, `wipe`) [packages/remotion/src/components/hooks.ts:16-104]().

### `useMotion`
Manages declarative motion configurations (`motion.enter`, `motion.exit`, `motion.loop`) using Remotion's spring physics engine (`damping`, `stiffness`, `mass`) [packages/remotion/src/components/hooks.ts:115-213]().

Sources: [packages/remotion/src/components/hooks.ts:1-271](), [packages/remotion/src/components/types.ts:1-91]()

---

## 5. AI Catalog Integration & Prompt Generation

To enable AI video generation, `defineCatalog` combines the Remotion schema with component, transition, and effect definitions [examples/remotion/lib/catalog.ts:38-47]().

### Catalog to Prompt Mapping
The custom prompt template `remotionPromptTemplate()` instructs the LLM to output JSONL patch operations (`{"op":"add","path":"..."}`) building up the `TimelineSpec` incrementally [packages/remotion/src/schema.ts:9-35]().

Title: "CatalogPromptGenerationPipeline"
```mermaid
graph TD
    subgraph "CodeEntitySpace"
        CAT["videoCatalog"]
        SCH["schema"]
        SCD["standardComponentDefinitions"]
    end

    subgraph "NaturalLanguageSpace"
        TPL["remotionPromptTemplate()"]
        RULES["customRules"]
        SYS["SystemPrompt"]
    end

    SCH --> CAT
    SCD --> CAT
    CAT -->|passed to context| TPL
    RULES -->|appended rules| TPL
    TPL -->|produces| SYS
```

Sources: [packages/remotion/src/schema.ts:1-130](), [examples/remotion/lib/catalog.ts:1-54]()

---

## 6. Rendering, Preview, and Server-Side Generation

### Client-Side Preview Player
In the browser example application, the `Renderer` integrates with `@remotion/player` [examples/remotion/app/page.tsx:5-6](). Incoming AI streams are processed via `createSpecStreamCompiler<TimelineSpec>()` to progressively update the UI preview [examples/remotion/app/page.tsx:193-205]().

### Server-Side Route
The Next.js API route utilizes `streamText` from the Vercel AI SDK alongside `getVideoPrompt()` to stream timeline JSONL patches back to the client [examples/remotion/app/api/generate/route.ts:9-48]().

Sources: [examples/remotion/app/page.tsx:163-225](), [examples/remotion/app/api/generate/route.ts:1-51]()

---

# Page: 3D and Interactive Renderers

# 3D and Interactive Renderers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/react-three-fiber/package.json](packages/react-three-fiber/package.json)

</details>



This page provides an overview of `@json-render/react-three-fiber`, a package that enables rendering 3D scenes from JSON specifications using React Three Fiber and three.js. It allows for the creation of AI-generated 3D visualizations, interactive environments, and game-like experiences within the `json-render` framework.

For standard web UI rendering, refer to [@json-render/react](#5). For core concepts applicable across all renderers, refer to [Core Concepts](#3).

## Purpose and Scope

The `@json-render/react-three-fiber` package adapts the `json-render` specification format to 3D scene rendering. It translates the same JSON structure used across other renderers into WebGL-rendered 3D graphics. This enables AI-generated 3D visualizations, game environments, and interactive scenes while maintaining the guardrails and type safety of the `json-render` framework. 

Sources: [packages/react-three-fiber/package.json:5-19]()

## Installation

To use the 3D renderer, install the required packages and peer dependencies for React Three Fiber and Three.js integration:

```bash
npm install @json-render/react-three-fiber @json-render/core @json-render/react @react-three/fiber @react-three/drei three zod
```

Sources: [packages/react-three-fiber/package.json:57-79]()

## Architecture Overview

The package follows the standard `json-render` architecture but outputs to a 3D WebGL context instead of DOM elements. The `ThreeCanvas` component wraps React Three Fiber's `Canvas` and integrates `json-render` context providers with the 3D scene graph.

### Mapping Natural Language to 3D Code Entities

```mermaid
graph TD
    subgraph "Natural Language / AI Prompt Space"
        PROMPT[""Create a red box at the center""]
        CATALOG_PROMPT[""catalog.prompt()""]
    end

    subgraph "Code Entity Space (@json-render/react-three-fiber)"
        TC_DEFS[""threeComponentDefinitions""]
        TC_IMPL[""threeComponents""]
        CANVAS[""ThreeCanvas""]
        RENDERER[""ThreeRenderer""]
        
        subgraph "Internal Components"
            BOX[""threeComponents.Box""]
            LIGHT[""threeComponents.AmbientLight""]
            MODEL[""threeComponents.Model""]
        end
    end

    PROMPT --> CATALOG_PROMPT
    CATALOG_PROMPT -- "Uses" --> TC_DEFS
    TC_DEFS -- "Maps to" --> TC_IMPL
    TC_IMPL -- "Rendered by" --> RENDERER
    CANVAS -- "Wraps" --> RENDERER
    RENDERER -- "Instantiates" --> BOX
    RENDERER -- "Instantiates" --> LIGHT
    RENDERER -- "Instantiates" --> MODEL
```

**Diagram: 3D Scene Generation Flow**

Sources: [packages/react-three-fiber/package.json:5-19]()

## Core API Components

The package is split into two main entry points to support server-side generation without heavy WebGL dependencies. For implementation details, see [3D Scene API](#9.1).

| Entry Point | Exports | Use For |
| :--- | :--- | :--- |
| `@json-render/react-three-fiber` | `threeComponents`, `ThreeRenderer`, `ThreeCanvas` | React implementations and rendering |
| `@json-render/react-three-fiber/catalog` | `threeComponentDefinitions` | Catalog schemas (server-safe, no R3F dependency) |

Sources: [packages/react-three-fiber/package.json:37-46]()

### ThreeCanvas
A convenience component that provides a pre-configured `Canvas` with shadows, camera settings, and the `json-render` `ThreeRenderer`.

Sources: [packages/react-three-fiber/package.json:37-46]()

### threeComponentDefinitions
An object containing Zod-based catalog definitions for all standard 3D components, including primitives, lights, and models.

Sources: [packages/react-three-fiber/package.json:42-46]()

### threeComponents
An object containing the actual React Three Fiber component implementations that map to the catalog definitions.

Sources: [packages/react-three-fiber/package.json:37-40]()

## Component Categories

The package provides a variety of pre-built components mapped from catalog definitions to code entities. For a full list of props and physics integration, see [3D Components](#9.2).

```mermaid
graph LR
    subgraph "Natural Language Space"
        NLP_CATALOG[""AI Prompt / catalog.prompt()""]
    end

    subgraph "Code Entity Space (@json-render/react-three-fiber)"
        subgraph "Primitives"
            P[""Box, Sphere, Cylinder, Cone, Torus, Plane, Capsule""]
        end
        
        subgraph "Lights"
            L[""AmbientLight, DirectionalLight, PointLight, SpotLight""]
        end
        
        subgraph "Advanced"
            A[""Model, Text3D, Environment, Fog, GaussianSplat""]
        end
        
        subgraph "Controls"
            C[""OrbitControls, PerspectiveCamera, Group, GridHelper""]
        end
    end

    NLP_CATALOG --> P
    NLP_CATALOG --> L
    NLP_CATALOG --> A
    NLP_CATALOG --> C
```

**Diagram: 3D Component Catalog Structure**

Sources: [packages/react-three-fiber/package.json:37-46]()

## Child Pages

- [3D Scene API](#9.1) — Detailed documentation on `ThreeCanvas`, `threeComponentDefinitions`, `threeComponents`, and setting up a 3D catalog. Includes GaussianSplat support and specialized rendering logic.
- [3D Components](#9.2) — Detailed documentation on available 3D primitives (`Box`, `Sphere`, etc.), lighting, environment, and physics integration via Rapier for interactive game-engine scenarios.

Sources: [packages/react-three-fiber/package.json:5-19]()

## Related Packages

- [@json-render/core](#4): Provides the underlying schema and streaming logic.
- [@json-render/react](#5): Provides the base registry and state management hooks used by the 3D renderer.

Sources: [packages/react-three-fiber/package.json:57-61]()

---

# Page: 3D Scene API

# 3D Scene API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/examples.ts](apps/web/lib/examples.ts)
- [examples/gsplat/app/GaussianSplatViewer.tsx](examples/gsplat/app/GaussianSplatViewer.tsx)
- [examples/gsplat/app/gsplat.d.ts](examples/gsplat/app/gsplat.d.ts)
- [examples/gsplat/app/layout.tsx](examples/gsplat/app/layout.tsx)
- [examples/gsplat/app/page.tsx](examples/gsplat/app/page.tsx)
- [examples/gsplat/app/scenes/_helpers.ts](examples/gsplat/app/scenes/_helpers.ts)
- [examples/gsplat/app/scenes/bicycle.ts](examples/gsplat/app/scenes/bicycle.ts)
- [examples/gsplat/app/scenes/bonsai.ts](examples/gsplat/app/scenes/bonsai.ts)
- [packages/react-three-fiber/README.md](packages/react-three-fiber/README.md)
- [packages/react-three-fiber/src/catalog.ts](packages/react-three-fiber/src/catalog.ts)
- [packages/react-three-fiber/src/components.tsx](packages/react-three-fiber/src/components.tsx)

</details>



The `3D Scene API` provides a specialized renderer for creating interactive 3D environments using JSON specifications. It leverages [React Three Fiber](https://github.com/pmndrs/react-three-fiber) to bridge the gap between the `json-render` core and the Three.js ecosystem, allowing AI models to generate complex 3D scenes with physics, lighting, and controls through a structured component catalog.

## Overview

The `@json-render/react-three-fiber` package facilitates the transformation of JSON specifications into 3D scenes. It provides a pre-defined set of component definitions for the AI catalog and corresponding React implementations for the renderer registry.

### Key Components
- **`ThreeCanvas`**: A convenience component that wraps the rendering logic within a React Three Fiber `<Canvas>`, handling standard Three.js setup including shadows and camera positioning.
- **`ThreeRenderer`**: The core rendering logic that iterates through the JSON spec and maps elements to 3D implementations.
- **`threeComponentDefinitions`**: A collection of Zod-based schemas located in the `/catalog` entry point, safe for server-side use as they contain no Three.js dependencies.
- **`threeComponents`**: The actual React Three Fiber implementations that map to the definitions, utilizing `@react-three/drei` for advanced features like `OrbitControls`, `Environment`, and `Splat`.

### Data Flow: From Prompt to 3D Scene

The following diagram illustrates how natural language is transformed into a rendered 3D scene through the interaction of the Catalog and Registry, bridging natural language input to code entities.

**3D Scene Generation Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        UserPrompt["User Prompt: Add a red box at origin"]
    end

    subgraph "Code_Entity_Space_Core"
        defineCatalog["defineCatalog()"]
        threeComponentDefinitions["threeComponentDefinitions"]
    end

    subgraph "Code_Entity_Space_R3F"
        ThreeCanvas["ThreeCanvas"]
        defineRegistry["defineRegistry()"]
        threeComponents["threeComponents"]
    end

    UserPrompt --> defineCatalog
    threeComponentDefinitions -.->|Provides Schemas| defineCatalog
    defineCatalog -->|Generates Spec| JSONSpec["JSON Spec"]
    JSONSpec --> ThreeCanvas
    defineRegistry -.->|Registers Impls| ThreeCanvas
    threeComponents -.->|Maps via| defineRegistry
    ThreeCanvas -->|Renders| R3FScene["React Three Fiber Scene"]
```
Sources: [packages/react-three-fiber/README.md:15-55](), [packages/react-three-fiber/src/catalog.ts:15-35](), [packages/react-three-fiber/src/components.tsx:97-113]()

## 3D Catalog Setup

To enable 3D scene generation, the `Catalog` must be initialized with `threeComponentDefinitions`. These definitions inform the AI about available 3D primitives and their properties (position, rotation, scale, material, etc.).

### Definition Mapping
Components are organized into logical groups within the catalog to control AI capabilities.

| Component Group | Definitions (`threeComponentDefinitions`) | Key Props |
| :--- | :--- | :--- |
| **Primitives** | `Box`, `Sphere`, `Cylinder`, `Cone`, `Torus`, `Plane`, `Capsule` | `position`, `rotation`, `scale`, `material` |
| **Lights** | `AmbientLight`, `DirectionalLight`, `PointLight`, `SpotLight` | `color`, `intensity`, `castShadow` |
| **Cameras/Controls**| `PerspectiveCamera`, `OrbitControls` | `fov`, `target`, `enableDamping` |
| **Environment** | `Environment`, `Fog`, `GridHelper` | `preset`, `blur`, `near`, `far` |
| **Specialized** | `Model` (GLTF), `Splat` (Gaussian Splat), `Text3D` | `url`, `src`, `text` |

Sources: [packages/react-three-fiber/src/catalog.ts:15-250](), [packages/react-three-fiber/README.md:5-72]()

## Gaussian Splat Support

The framework includes support for **Gaussian Splatting**, a technique for rendering high-fidelity radiance fields. This is implemented via the `Splat` component which uses `@react-three/drei`'s implementation.

### Implementations & Data Flow
1. **R3F Splat**: Included in `threeComponents`, this uses the `DreiSplat` component to integrate 3D scans directly into Three.js scenes.
2. **Standalone Viewer**: The `GaussianSplatViewer` provides a reference for using `gsplat.js` for lightweight implementations without Three.js overhead.

**Gaussian Splat Architecture**
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        NaturalRequest["User Prompt: Load bicycle scan"]
    end

    subgraph "Code_Entity_Space"
        SplatDef["threeComponentDefinitions.Splat"]
        SplatImpl["threeComponents.Splat"]
        GSplatViewer["GaussianSplatViewer"]
    end

    NaturalRequest --> SplatDef
    SplatDef --> SplatImpl
    SplatImpl --> GSplatViewer
```
Sources: [packages/react-three-fiber/src/components.tsx:1-30](), [examples/gsplat/app/GaussianSplatViewer.tsx:137-154]()

## Registry Implementation

The `Registry` maps the abstract definitions in the catalog to the concrete React Three Fiber implementations provided by `threeComponents`. This mapping is typically performed via `defineRegistry` from `@json-render/react`.

**Registry Mapping Diagram**
```mermaid
graph LR
    subgraph "Catalog_Definitions"
        BoxDef["threeComponentDefinitions.Box"]
        SplatDef["threeComponentDefinitions.Splat"]
    end

    subgraph "Registry_Mapping"
        Reg["defineRegistry()"]
    end

    subgraph "Implementation_Components"
        BoxImpl["threeComponents.Box"]
        SplatImpl["threeComponents.Splat"]
    end

    BoxDef --> Reg
    SplatDef --> Reg
    Reg --> BoxImpl
    Reg --> SplatImpl
```
Sources: [packages/react-three-fiber/README.md:36-45](), [packages/react-three-fiber/src/components.tsx:97-300]()

## The ThreeCanvas Component

The `ThreeCanvas` component is the specialized renderer for 3D content. It extends the standard `json-render` renderer logic to work within a WebGL context provided by `@react-three/fiber`.

### Usage Example
```tsx
<ThreeCanvas
  spec={spec}
  registry={registry}
  shadows
  camera={{ position: [5, 5, 5], fov: 50 }}
  style={{ width: "100%", height: "100vh" }}
/>
```

### Properties
The `ThreeCanvas` accepts all standard `@react-three/fiber` `<Canvas>` props in addition to the `json-render` props:
- `spec`: The JSON UI specification generated by the AI.
- `registry`: The registry containing 3D component implementations.
- `shadows`: Boolean to enable shadow maps in the Three.js renderer.
- `camera`: Configuration object for the default scene camera.

Sources: [packages/react-three-fiber/README.md:48-54]()

## Example: react-three-fiber-gsplat
The `react-three-fiber-gsplat` example demonstrates composing Gaussian splats with standard 3D primitives and lights. This allows for hybrid scenes where real-world captures interact with AI-generated geometry and dynamic lighting.

Sources: [apps/web/lib/examples.ts:120-126]()

---

# Page: 3D Components

# 3D Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/game-engine/components/game/character-interaction.tsx](examples/game-engine/components/game/character-interaction.tsx)
- [examples/game-engine/components/game/game-primitives.tsx](examples/game-engine/components/game/game-primitives.tsx)
- [examples/game-engine/components/game/media-plane.tsx](examples/game-engine/components/game/media-plane.tsx)
- [examples/game-engine/components/game/model-wrapper.tsx](examples/game-engine/components/game/model-wrapper.tsx)

</details>



The `json-render` framework extends its Generative UI capabilities into the 3D realm via `@json-render/react-three-fiber` and the game-engine integration. This architecture allows AI models to generate complex 3D scenes, physics-based simulations, and interactive game environments using a structured JSON specification. The system maps high-level component definitions to React Three Fiber (R3F) primitives, incorporates the Rapier physics engine for real-time dynamics, and wires up AI-driven character interactions.

## 3D Primitives and Scene Objects

The core of the 3D rendering system consists of a set of primitive components that map directly to Three.js geometries. These components are designed to be "physics-aware" via wrappers in the `game-engine` example or standard R3F meshes.

### Available Primitives

| Component | Description | Key Props |
| :--- | :--- | :--- |
| `GameBox` | Box mesh (default 1x1x1). | `width`, `height`, `depth`, `material` [examples/game-engine/components/game/game-primitives.tsx:114-130]() |
| `GameSphere` | Sphere mesh. | `radius`, `widthSegments`, `heightSegments` [examples/game-engine/components/game/game-primitives.tsx:154-170]() |
| `GameCylinder` | Cylinder mesh. | `radiusTop`, `radiusBottom`, `height`, `radialSegments` [examples/game-engine/components/game/game-primitives.tsx:196-214]() |
| `GameCone` | Cone mesh. | `radius`, `height`, `radialSegments` [examples/game-engine/components/game/game-primitives.tsx:245-261]() |
| `MediaPlane` | A flat plane that displays images or streams video textures. | `url`, `mediaType` ("image"\|"video"), `loop`, `autoplay`, `muted` [examples/game-engine/components/game/media-plane.tsx:6-20]() |

### Material System
All primitives utilize a `MaterialProps` interface and `buildMaterialProps` helper to transform JSON-defined material parameters into `meshStandardMaterial` props [examples/game-engine/components/game/game-primitives.tsx:22-59](). Supported properties include `color`, `metalness`, `roughness`, `emissive`, `emissiveIntensity`, `opacity`, `transparent`, and `wireframe` [examples/game-engine/components/game/game-primitives.tsx:22-31]().

### Data Flow: Spec to 3D Mesh
The following diagram illustrates how a natural language prompt is compiled into a JSON spec and rendered into a Three.js mesh with material and physics properties.

**3D Component Rendering Pipeline**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM Prompt: \"Create a red bouncing ball\""]
    end

    subgraph "Code Entity Space"
        B["JSON Spec: { type: 'GameSphere', props: { material: { color: 'red' }, physics: { colliderType: 'ball' } } }"]
        C["GameSphere (React Component) [examples/game-engine/components/game/game-primitives.tsx:154-194]()"]
        D["PhysicsWrapper [examples/game-engine/components/game/game-primitives.tsx:61-75]()"]
        E["mesh (Three.js)"]
        F["sphereGeometry"]
        G["meshStandardMaterial"]
        H["buildMaterialProps [examples/game-engine/components/game/game-primitives.tsx:46-59]()"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    E --> G
    G --> H
```
Sources: [examples/game-engine/components/game/game-primitives.tsx:46-194]()

---

## Physics Integration via Rapier

In advanced implementations like the `game-engine` example, physics is powered by `@react-three/rapier`. The `PhysicsWrapper` component acts as a high-level abstraction that conditionally wraps primitive meshes in a physics `RigidBody` when the application enters play mode (`isPlaying`) [examples/game-engine/components/game/game-primitives.tsx:61-112]().

### Physics Properties
The `PhysicsProps` interface defines object dynamics:
- `isStatic`: If true, maps to `type="fixed"`; otherwise `type="dynamic"` [examples/game-engine/components/game/game-primitives.tsx:11-95]().
- `mass`: Object mass (defaults to `1`) [examples/game-engine/components/game/game-primitives.tsx:10-98]().
- `restitution`: Bounciness coefficient [examples/game-engine/components/game/game-primitives.tsx:12-99]().
- `friction`: Surface friction coefficient [examples/game-engine/components/game/game-primitives.tsx:13-100]().
- `colliderType`: Determines the collision geometry (`cuboid`, `ball`, `capsule`, or `none`) [examples/game-engine/components/game/game-primitives.tsx:14-81]().

### Collision and Damage
Collisions can trigger state changes, such as decrementing player health. This is wired through the `onCollisionEnter` event on the `RigidBody`, which invokes `takeDamage` from `useEditorStore` if `damage.enabled` is true [examples/game-engine/components/game/game-primitives.tsx:77-107]().

**Physics and State Interaction**
```mermaid
graph LR
    subgraph "Code Entity Space"
        RB["RigidBody (RapierRigidBody) [examples/game-engine/components/game/game-primitives.tsx:93-110]()"]
        CE["onCollisionEnter [examples/game-engine/components/game/game-primitives.tsx:101-107]()"]
        TD["takeDamage [examples/game-engine/components/game/game-primitives.tsx:77]()"]
        S["useEditorStore [examples/game-engine/components/game/game-primitives.tsx:77-78]()"]
    end

    RB --> CE
    CE --> TD
    TD --> S
```
Sources: [examples/game-engine/components/game/game-primitives.tsx:61-112]()

---

## AI-Driven Character Interactions

The `CharacterInteraction` component coordinates proximity detection between the user camera and AI-generated non-player characters (`type: "character"`) within the 3D scene [examples/game-engine/components/game/character-interaction.tsx:8-114]().

### Proximity Detection and Events
- **Interval Check**: Every 200ms, `CharacterInteraction` computes the distance between `useThree().camera` and all visible scene objects [examples/game-engine/components/game/character-interaction.tsx:13-72]().
- **Threshold**: If a character is within `3` units, it becomes the active `nearbyCharacter` [examples/game-engine/components/game/character-interaction.tsx:48-56]().
- **Custom Events**: Dispatches browser-level `CustomEvent` instances (`character-nearby`, `character-far`, `character-interact`) when the player approaches, leaves, or presses `E` / triggers interaction requests [examples/game-engine/components/game/character-interaction.tsx:60-83]().

**Interaction Logic Flow**
```mermaid
graph TD
    subgraph "Code Entity Space"
        CI["CharacterInteraction [examples/game-engine/components/game/character-interaction.tsx:8-114]()"]
        CAM["useThree().camera [examples/game-engine/components/game/character-interaction.tsx:13]()"]
        STORE["useEditorStore [examples/game-engine/components/game/character-interaction.tsx:14-16]()"]
        KEY_E["Keyboard Event (key 'e') [examples/game-engine/components/game/character-interaction.tsx:87-91]()"]
        REQ_INTERACT["CustomEvent: request-character-interact [examples/game-engine/components/game/character-interaction.tsx:93-100]()"]
        NEARBY_CHAR_STATE["nearbyCharacter (useState) [examples/game-engine/components/game/character-interaction.tsx:9-12]()"]
        CHAR_NEARBY_EV["CustomEvent: character-nearby [examples/game-engine/components/game/character-interaction.tsx:60-64]()"]
        CHAR_INTERACT_EV["CustomEvent: character-interact [examples/game-engine/components/game/character-interaction.tsx:76-83]()"]
    end

    CI -- "Monitors position" --> CAM
    CI -- "Accesses scene objects" --> STORE
    CI -- "Updates" --> NEARBY_CHAR_STATE
    NEARBY_CHAR_STATE -- "Dispatches on change" --> CHAR_NEARBY_EV
    KEY_E -- "Triggers" --> CI
    REQ_INTERACT -- "Triggers" --> CI
    CI -- "If nearby" --> CHAR_INTERACT_EV
```
Sources: [examples/game-engine/components/game/character-interaction.tsx:8-114]()

---

## External Models and Media

### GLTF Model Loading
The `GameModel` component handles asynchronous loading of `.glb` and `.gltf` assets using `@react-three/drei`'s `useGLTF` hook inside a `Suspense` boundary [examples/game-engine/components/game/model-wrapper.tsx:3-123](). It supports custom physics colliders (`ball`, `capsule`, `cuboid`) via `@react-three/rapier` [examples/game-engine/components/game/model-wrapper.tsx:133-158]().

### Dynamic Media Textures
The `MediaPlane` component maps images and video streams onto 3D planes. Videos create an underlying HTML `video` element converted into a `THREE.VideoTexture`, supporting loop, mute, and autoplay flags [examples/game-engine/components/game/media-plane.tsx:37-56]().

Sources: [examples/game-engine/components/game/model-wrapper.tsx:1-159](), [examples/game-engine/components/game/media-plane.tsx:1-93]()

---

# Page: Full-Stack App Frameworks

# Full-Stack App Frameworks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/next/package.json](packages/next/package.json)

</details>



This section provides an overview of how `json-render` integrates with full-stack application frameworks to generate entire applications from JSON specifications. It covers integrations with Next.js, TanStack Start, and Model Context Protocol (MCP) apps, which enable the creation of multi-page applications with routing, server-side rendering, and dynamic content.

These integrations allow AI-generated or statically defined JSON specs to be transformed into fully functional web applications, leveraging the strengths of each framework while maintaining the declarative nature of `json-render`.

Sources: [packages/next/package.json:5-18]()

## createNextApp and Routing

The `@json-render/next` package extends the core `json-render` capabilities to support full-scale Next.js application architectures. It allows developers to define multi-page applications using JSON specifications that include routing, server-side rendering (SSR), dynamic metadata, and layouts [packages/next/package.json:5-18]().

The `createNextApp` utility is the primary entry point for building Next.js applications. It processes a `NextAppSpec` which defines the entire site structure, including static and dynamic routes. This utility handles the mapping of URL paths to specific UI specifications and manages the `[[...slug]]` catch-all pattern, which is common in CMS-like or AI-generated site architectures. It generates the necessary App Router exports like `generateMetadata`, `generateStaticParams`, and the Page components [packages/next/package.json:5-18]().

For details, see [createNextApp and Routing](#10.1).

Sources: [packages/next/package.json:5-18]()

## Next.js Components and Providers

To maintain reactivity and state across page transitions within a Next.js application, `@json-render/next` provides a `NextAppProvider`. This provider integrates with the `@json-render/react` state management system while respecting Next.js's navigation lifecycle. It includes specialized components like `NextErrorBoundary`, `NextLoading`, and `NextNotFound` to handle standard Next.js lifecycle events within the JSON-driven UI [packages/next/package.json:5-18]().

### Next.js App Architecture
```mermaid
graph TD
    A["NextAppSpec"] --> B["createNextApp"]
    B --> C["getPageData"]
    B --> D["generateMetadata"]
    B --> E["generateStaticParams"]
    C --> F["PageRenderer"]
    F --> G["NextAppProvider"]
    G --> H["NextErrorBoundary"]
    G --> I["NextLoading"]
    G --> J["NextNotFound"]
    G --> K["Link"]
```
Sources: [packages/next/package.json:5-18]()

For details, see [Next.js Components and Providers](#10.2).

Sources: [packages/next/package.json:5-18]()

## @json-render/tanstack-start

The `@json-render/tanstack-start` package provides a renderer for TanStack Start, enabling the definition of full JSON-defined applications with routes, layouts, head metadata, SSR loaders, prerender paths, and client navigation [packages/tanstack-start/README.md:3-5]().

It allows you to define a `StartAppSpec` that includes application metadata, routes, layouts, and initial state. The `createStartApp` function on the server generates helpers like `getPageData`, `getHead`, and `getStaticPaths` to integrate with TanStack Router's file-based routing system [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](). On the client, the `PageRenderer` component is used to render the matched route's content, and `StartAppProvider` manages the application's registry and handlers [packages/tanstack-start/README.md:169-175]().

### TanStack Start App Generation Flow
```mermaid
graph TD
    A["StartAppSpec"] --> B["createStartApp"]
    B --> C["getPageData"]
    B --> D["getHead"]
    B --> E["getStaticPaths"]
    C --> F["src/routes/$.tsx"]
    D --> F
    F --> G["PageRenderer"]
    G --> H["StartAppProvider"]
    H --> I["Registry"]
    H --> J["Handlers"]
```
Sources: [packages/tanstack-start/README.md:3-5](), [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](), [packages/tanstack-start/README.md:169-175]()

For details, see [@json-render/tanstack-start](#10.3).

Sources: [packages/tanstack-start/README.md:3-5](), [apps/web/app/(main)/docs/api/tanstack-start/page.mdx:55-67](), [packages/tanstack-start/README.md:169-175]()

## @json-render/mcp — MCP Apps

The `@json-render/mcp` package integrates `json-render` with the Model Context Protocol (MCP), enabling the generation and deployment of full applications to AI platforms like Claude, ChatGPT, Cursor, and VS Code. This integration focuses on building HTML applications from `json-render` specs that can be served and interacted with within these AI environments.

It involves utilities like `buildAppHtml` and `build-app-html-entry.ts` for compiling the application into a deployable HTML format, and mechanisms for `stdio` server integration to facilitate communication between the AI model and the generated application. This allows for AI-driven UI generation and interaction within a constrained, protocol-driven environment.

For details, see [@json-render/mcp — MCP Apps](#10.4).

Sources: [packages/next/package.json:5-18]()

---

# Page: createNextApp and Routing

# createNextApp and Routing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/next/tsup.config.ts](packages/next/tsup.config.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



The `@json-render/next` package extends the core framework to enable the generation of full-scale Next.js applications from JSON specifications. It leverages Next.js App Router features—such as Server Components, metadata generation, and dynamic routing—to transform a multi-page JSON specification into a functional website [packages/next/package.json:5-18]().

## The `createNextApp` Factory

The primary entry point for integration is the `createNextApp` factory function. This utility abstracts the complexity of mapping a multi-page JSON specification to Next.js route handlers and page components.

### `NextAppSpec` Structure
A `NextAppSpec` defines the entire structure of the application, including global settings, layouts, and individual routes. The schema is defined using `defineSchema` to ensure the AI generates valid Next.js structures [packages/next/src/schema.ts:1-2](). The `nextAppPromptTemplate` function provides the AI with instructions on how to structure the `NextAppSpec` [packages/next/src/schema.ts:9-171]().

| Field | Description |
| :--- | :--- |
| `metadata` | Root-level SEO metadata including `title` templates and `description` [packages/next/src/schema.ts:48-50](). |
| `layouts` | Reusable element trees. Each MUST include a `Slot` component for content injection [packages/next/src/schema.ts:51-53](). |
| `routes` | Route definitions keyed by URL pattern (e.g., `/`, `/about`) [packages/next/src/schema.ts:54-54](). |
| `state` | Global initial state shared across all routes [packages/next/src/schema.ts:55-55](). |

### Implementation and Data Flow
The `createNextApp` factory processes the `NextAppSpec` to provide helpers for Next.js file-system based routing files. In JSON Patch operations, forward slashes in route keys are escaped as `~1` (e.g., `/about` becomes `/routes/~1about`) [packages/next/src/schema.ts:66-72]().

1. **Specification Loading**: The spec is typically fetched or streamed via JSONL patches [packages/next/src/schema.ts:20-23]().
2. **Route Matching**: The factory identifies the correct `RouteSpec` based on the Next.js URL pattern [packages/next/src/schema.ts:58-65]().
3. **Data Fetching**: It executes `getPageData` to resolve the `page` element tree and optional `loader` [packages/next/src/schema.ts:74-85]().
4. **Metadata Merging**: It merges route-specific metadata with the root-level `metadata` template [packages/next/src/schema.ts:96-104]().

Sources: [packages/next/src/schema.ts:1-171](), [packages/next/package.json:5-18]()

## Routing Patterns

The framework supports standard Next.js routing patterns, allowing for a mix of static and dynamic content within a single JSON specification [packages/next/src/schema.ts:58-65]().

### Static and Dynamic Routes
* **Static Routes**: Direct mappings like `/about` [packages/next/src/schema.ts:61-61]().
* **Dynamic Segments**: Routes like `/blog/[slug]` [packages/next/src/schema.ts:62-62]().
* **Catch-all Routes**: Routes like `/docs/[...path]` [packages/next/src/schema.ts:63-63]().
* **Optional Catch-all**: The `[[...path]]` pattern used for top-level dynamic site builders [packages/next/src/schema.ts:64-64]().

### `generateStaticParams`
When using Static Site Generation (SSG), the factory provides a `generateStaticParams` implementation that iterates through the `routes` map in the `NextAppSpec` to pre-render pages at build time.

Sources: [packages/next/src/schema.ts:58-72](), [packages/next/package.json:5-18]()

## Server-Side Functions

The `@json-render/next/server` entry point provides utilities that run on the server to handle routing logic [packages/next/package.json:41-45]().

### `getPageData` and `generateMetadata`
* **`getPageData`**: Matches the incoming request path against the `NextAppSpec` routes. It extracts the `page` element tree, which includes the `root` key and `elements` record [packages/next/src/schema.test.ts:11-31]().
* **`generateMetadata`**: Extracts SEO fields such as `openGraph` and `twitter` from the route spec, applying the root `metadata.template` to the page title [packages/next/src/schema.ts:96-104]().

### System Architecture: Routing Logic
The following diagram illustrates how the Next.js server entry points interact with the JSON specification to produce a rendered page.

**Next.js Routing Integration**
```mermaid
graph TD
    subgraph "Next.jsServerSpace"
        Page["page.tsx / layout.tsx"]
        GSP["generateStaticParams()"]
        GM["generateMetadata()"]
        GPD["getPageData()"]
    end

    subgraph "CodeEntitySpace(@json-render/next/server)"
        CNA["createNextApp()"]
        NAS["NextAppSpec"]
        RS["RouteSpec"]
        LDR["Loader(Server-side)"]
    end

    Page --> CNA
    GSP --> NAS
    GM --> RS
    GPD --> RS
    RS --> LDR
    NAS -- "contains" --> RS
    RS -- "defines" --> UI["PageElementTree"]
```
Sources: [packages/next/src/schema.ts:46-85](), [packages/next/package.json:41-45](), [packages/next/src/schema.test.ts:11-31]()

## The `[[...path]]` Catch-all Pattern

For generative UI applications where the AI might create new pages on the fly, the recommended structure is to use an optional catch-all segment `[[...path]]`.

### Implementation Detail
1. **File Path**: `app/[[...path]]/page.tsx`
2. **Resolution**: The `path` array is joined into a string path used as a key to look up the `RouteSpec` within the `NextAppSpec.routes` [packages/next/src/schema.ts:58-65]().
3. **Layout Injection**: The matched `RouteSpec` identifies a `layout` key. The renderer places the page content into the `Slot` component defined within that layout [packages/next/src/schema.ts:87-94]().

**Data Flow: Request to Render**
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        User["'Buildanaboutpage'"]
        AI["nextAppPromptTemplate"]
    end

    subgraph "CodeEntitySpace"
        Patch["JSONLPatch(op:add)"]
        Spec["NextAppSpec"]
        Route["RouteSpec:'/about'"]
        Slot["SlotComponent"]
    end

    User --> AI
    AI -- "generates" --> Patch
    Patch -- "updates" --> Spec
    Spec -- "defines" --> Route
    Route -- "rendersinto" --> Slot
```
Sources: [packages/next/src/schema.ts:4-43](), [packages/next/src/schema.ts:87-94](), [packages/next/package.json:5-18]()

---

# Page: Next.js Components and Providers

# Next.js Components and Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/next/package.json](packages/next/package.json)

</details>



The `@json-render/next` package extends the React renderer to support Next.js-specific features, including App Router integration, Server-Side Rendering (SSR), and multi-page application routing from JSON specs [packages/next/package.json:2-5](). It provides a set of components and providers that bridge the gap between static JSON specifications and dynamic Next.js application behaviors, building on top of `@json-render/core` and `@json-render/react` [packages/next/package.json:56-59]().

## Core Providers

### NextAppProvider
The `NextAppProvider` is the root context provider for Next.js applications built with `json-render`. It manages global state, action handlers, and visibility contexts while ensuring deep compatibility with the Next.js App Router lifecycle.

*   **Implementation**: Wraps the standard context providers from `@json-render/react` [packages/next/package.json:58]() and optimizes them for Next.js server/client hydration boundaries.
*   **Data Flow**: Receives initial spec definitions and route metadata from server components, hydrating the client-side state store.
*   **State Merging**: Handles synchronization between server-side data loaders and client-side reactive state stores.

### NextErrorBoundary
A specialized error boundary component that catches rendering errors within JSON-driven UIs. It enables graceful fallbacks when an AI-generated spec contains invalid structures, malformed expressions, or references to components missing from the component registry.

## Page Rendering and Navigation

### PageRenderer
The `PageRenderer` is the primary entry point for rendering a specific route's specification. It is structured to integrate cleanly with Next.js dynamic routing patterns like catch-all routes (`[[...slug]]`).

*   **Server Entry Point**: Exposed via the `./server` subpath export in package configuration [packages/next/package.json:41-45]().
*   **Client Entry Point**: Main entry point handles client-side rendering execution [packages/next/package.json:35-40]().

### Link Component
The `Link` component wraps standard Next.js navigation primitives to provide seamless client-side routing between JSON-defined pages while integrating with the `json-render` action and event pipeline.

| Feature | Description |
| :--- | :--- |
| **Prefetching** | Leverages Next.js routing prefetch mechanisms for spec-defined routes. |
| **Event Binding** | Supports trigger actions before or after navigation transitions. |
| **State Persistence** | Coordinates state preservation or reset rules across route boundaries. |

## Data Fetching and Loaders

`@json-render/next` supports server-side data loaders defined inside application specifications. These loaders execute during server-side rendering (SSR) or static generation phases.

1.  **Loader Execution**: Server-side routines evaluate required data dependencies based on route parameters.
2.  **State Injection**: Fetched records are injected directly into initial state paths.
3.  **Hydration**: Client providers receive the pre-populated state tree, making data immediately available via `$state` expressions.

### System Architecture: Next.js Integration

The following diagram illustrates the relationship between Next.js execution spaces and the `json-render` package layers.

**Next.js Integration Flow**
```mermaid
graph TD
    subgraph "NextJS_Server_Space"
        A["SlugRoute"] --> B["getPageData"]
        B --> C["NextAppSpec"]
        C --> D["ServerLoaders"]
    end

    subgraph "NextJS_Client_Space"
        E["NextAppProvider"] --> F["StateStore"]
        G["PageRenderer"] --> H["ReactRenderer"]
        H --> I["ComponentRegistry"]
    end

    C --> E
    D --> F
    I --> J["NextjsComponents"]
```
Sources: [packages/next/package.json:2-19](), [packages/next/package.json:35-46](), [packages/next/package.json:56-60]()

## Component Lifecycle and State Merging

During route transitions, the framework reconciles existing client state with incoming page specifications and loader outputs.

**State Reconciliation Logic**
```mermaid
sequenceDiagram
    participant Nav as "LinkComponent"
    participant Store as "StateStore"
    participant Render as "PageRenderer"
    
    Nav->>Render: "TriggerRouteTransition"
    Render->>Store: "FetchRouteData"
    Note over Store: "ReconcileServerState"
    Store->>Store: "MergeLoadedPayloads"
    Render->>Render: "RenderNewSpec"
```
Sources: [packages/next/package.json:56-70]()

## Built-in UI States

The package provides standard fallback components matching Next.js file-system conventions:

*   **NextLoading**: Rendered while the `PageRenderer` awaits asynchronous server data or spec streaming completion.
*   **NextNotFound**: Displayed when requested route slugs fail to resolve against any route defined in the spec.

### Registry Definition for Next.js
When configuring registries for Next.js integration, components can wrap framework primitives like `Link`:

```tsx
// Conceptual Next.js Registry mapping
import { defineRegistry } from '@json-render/react';
import { Link } from '@json-render/next';

const { registry } = defineRegistry(catalog, {
  components: {
    NavLink: ({ element, children, emit }) => (
      <Link href={element.props.href as string} onClick={() => emit('click')}>
        {children}
      </Link>
    ),
  },
});
```
Sources: [packages/next/package.json:35-46](), [packages/next/package.json:56-60]()

## Summary of Components

| Component / Export | Module Path | Role |
| :--- | :--- | :--- |
| `NextAppProvider` | Root (`.`) [packages/next/package.json:36-40]() | Root context provider for Next.js state and actions. |
| `PageRenderer` | Root & Server [packages/next/package.json:35-46]() | Main renderer for slug-based routing specifications. |
| `Link` | Root (`.`) [packages/next/package.json:36-40]() | Next.js-optimized navigation wrapper. |
| `NextErrorBoundary` | Root (`.`) [packages/next/package.json:36-40]() | Error catching boundary for spec rendering failures. |
| `NextLoading` | Root (`.`) [packages/next/package.json:36-40]() | Default fallback state during async data loading. |
| `NextNotFound` | Root (`.`) [packages/next/package.json:36-40]() | Default 404 handler for unmatched route specs. |

Sources: [packages/next/package.json:35-46](), [packages/next/package.json:56-70]()

---

# Page: @json-render/tanstack-start

# @json-render/tanstack-start

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/tanstack-start/CHANGELOG.md](packages/tanstack-start/CHANGELOG.md)
- [packages/tanstack-start/README.md](packages/tanstack-start/README.md)
- [packages/tanstack-start/package.json](packages/tanstack-start/package.json)
- [packages/tanstack-start/src/catalog-types.ts](packages/tanstack-start/src/catalog-types.ts)

</details>



The `@json-render/tanstack-start` package provides a full-stack renderer for building JSON-defined applications using TanStack Start (built on TanStack Router) [packages/tanstack-start/package.json:2-20](). It transforms declarative JSON specs into complete React applications with nested routes, reusable layouts, SSR loaders, head metadata management, pre-rendering support, and client-side navigation [packages/tanstack-start/CHANGELOG.md:7-8]().

Sources: `packages/tanstack-start/package.json:1-79()`, `packages/tanstack-start/CHANGELOG.md:1-10()`, `packages/tanstack-start/README.md:1-6()`

---

## Purpose and Scope

`@json-render/tanstack-start` enables you to define full multi-page applications as JSON specs [packages/tanstack-start/README.md:4-5](). These specs describe routes, layouts, pages, loader-backed state, and metadata all in a declarative, AI-friendly format [packages/tanstack-start/README.md:4-5](). On the server, the helper `createStartApp` binds your spec with named data loaders to provide page data, prerender lists, and router metadata in an SSR-compatible way [packages/tanstack-start/README.md:98-107](). On the client, the `PageRenderer` React component consumes the loaded data and renders the route’s React tree using the shared registry of components [packages/tanstack-start/README.md:115-138]().

Sources: `packages/tanstack-start/README.md:1-10()`, `packages/tanstack-start/README.md:98-138()`

---

## Key Components and Files

### 1. `createStartApp` (Server)

- Entry point for server-side integration [packages/tanstack-start/README.md:98-107]().
- Accepts:
  - `spec`: a static or async multi-page `StartAppSpec` [packages/tanstack-start/README.md:42-44]()
  - `loaders`: a map of named data loader functions referenced by routes [packages/tanstack-start/README.md:104-106]()
- Provides three essential SSR helpers:
  - `getPageData({ pathname })`: Matches the URL, runs associated route data loader(s), and merges page, layout, and application state into serializable data [packages/tanstack-start/README.md:124-128]()
  - `getHead({ pathname })`: Returns metadata descriptors for TanStack Router head management, derived from matched route metadata [packages/tanstack-start/README.md:129-129]()
  - `getStaticPaths()`: Produces all concrete static paths for prerendering based on static routes and route-level `staticParams` [packages/tanstack-start/README.md:226-230]()

Sources: `packages/tanstack-start/README.md:98-108()`, `packages/tanstack-start/README.md:226-231()`

### 2. `PageRenderer` (Client)

- React component that renders the resolved route page [packages/tanstack-start/README.md:136-138]().
- Accepts the route loader data and renders components using the registered registry and handlers [packages/tanstack-start/README.md:115-138]().
- Provides implementations for core built-in components like `Slot` (layout insertion point) and `Link` (internal navigation) [packages/tanstack-start/README.md:16-18]().
- Supports boundary components like `StartErrorBoundary`, `StartLoading`, and `StartNotFound` [packages/tanstack-startv/README.md:115-134]().

Sources: `packages/tanstack-start/README.md:15-19()`, `packages/tanstack-start/README.md:115-139()`

### 3. `catalog-types.ts`

- Re-exports catalog-aware types from `@json-render/react` for use with TanStack Start [packages/tanstack-start/src/catalog-types.ts:1-12]().
- Types include `EventHandle`, `BaseComponentProps`, `SetState`, `StateModel`, `ComponentContext`, `ComponentFn`, `Components`, `ActionFn`, and `Actions` [packages/tanstack-start/src/catalog-types.ts:2-12]().

Sources: `packages/tanstack-start/src/catalog-types.ts:1-13()`

---

## Data Flow and Architecture

### Application Spec & Catalog Architecture

```mermaid
graph TD
  StartAppSpec["StartAppSpec"] -->|defines| Metadata["Metadata"]
  StartAppSpec -->|defines| Layouts["Layouts"]
  StartAppSpec -->|defines| Routes["Routes"]
  Routes -->|uses loader| LoaderFn["LoaderFn"]
  catalog["defineCatalog"] -->|registers| Components["Components & startComponentDefinitions"]
  createStartApp["createStartApp"] -->|consumes| StartAppSpec
  createStartApp -->|returns| getPageData["getPageData()"]
  createStartApp -->|returns| getHead["getHead()"]
  createStartApp -->|returns| getStaticPaths["getStaticPaths()"]
```

Sources: `packages/tanstack-start/README.md:41-93()`, `packages/tanstack-start/README.md:98-108()`

### Natural Language to Full Application SSR Flow

```mermaid
graph LR
  NL["Natural Language Prompt"] --> AI["AI Generation Pipeline"]
  AI --> Spec["StartAppSpec (JSON)"]
  Spec --> Server["createStartApp (Server)"]
  Server --> GetPageData["getPageData({pathname})"]
  GetPageData --> Loaders["Route Loaders"]
  Loaders --> Serialized["Serialized Loader Data & State"]
  Serialized --> ClientRouter["TanStack Router ($ file route)"]
  ClientRouter --> PageRenderer["PageRenderer"]
  PageRenderer --> RenderedApp["Rendered React App"]
```

Sources: `packages/tanstack-start/README.md:41-139()`

---

## Detailed API and Integration Notes

### Server Setup and Loaders

The server integration relies on `createStartApp` to expose helper functions (`getPageData`, `getHead`, and `getStaticPaths`) [packages/tanstack-start/README.md:98-108](). These functions enable TanStack Start loaders to fetch server-side data, decode splat parameters (`_splat`), and synchronize route metadata [packages/tanstack-start/README.md:123-134]().

Initial state merging follows a precise precedence order: application state, layout state, page state, and finally loader data (where later sources override earlier ones) [packages/tanstack-start/README.md:222-224]().

Sources: `packages/tanstack-start/README.md:98-108()`, `packages/tanstack-start/README.md:222-224()`

### Client Routing and Splat Route Wiring

TanStack Router uses catch-all routes (`/$`) to intercept navigation, invoke `getPageData`, and render the resulting tree via `PageRenderer` [packages/tanstack-start/README.md:123-138](). Root providers such as `StartAppProvider` bind the component registry, action handlers, and custom compute functions into the client tree [packages/tanstack-start/README.md:169-203]().

Sources: `packages/tanstack-start/README.md:113-139()`, `packages/tanstack-start/README.md:169-203()`

---

# Page: @json-render/mcp — MCP Apps

# @json-render/mcp — MCP Apps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/mcp/route.ts](apps/web/app/api/mcp/route.ts)
- [apps/web/scripts/test-routes.mjs](apps/web/scripts/test-routes.mjs)
- [apps/web/source.config.ts](apps/web/source.config.ts)
- [examples/mcp/vite.config.ts](examples/mcp/vite.config.ts)
- [packages/mcp/package.json](packages/mcp/package.json)
- [packages/mcp/src/build-app-html-entry.ts](packages/mcp/src/build-app-html-entry.ts)
- [packages/mcp/tsup.config.ts](packages/mcp/tsup.config.ts)
- [packages/react-email/package.json](packages/react-email/package.json)

</details>



This document explains the architecture of Model Context Protocol (MCP) Apps built with `@json-render/mcp`, covering the `buildAppHtml` utility, server-side entry points, stdio server integration, and deployment workflows for AI platforms like Claude, ChatGPT, Cursor, and VS Code.

## 1. Overview and Architecture

MCP Apps are interactive HTML applications embedded directly within AI platforms using the Model Context Protocol (MCP) Apps extension. Rather than rendering plain text or static markdown, AI assistants can serve fully interactive `json-render` user interfaces inside secure `iframe` containers.

The `@json-render/mcp` package bridges the Model Context Protocol SDKs (`@modelcontextprotocol/sdk` and `@modelcontextprotocol/ext-apps`) with the `@json-render/core` and `@json-render/react` rendering pipelines [packages/mcp/package.json:60-64]().

### Natural Language Space to Code Entity Space

```mermaid
graph TB
    subgraph "Natural Language Space"
        AI["AI Assistant<br/>(Claude, ChatGPT, Cursor)"]
        IFRAME["iframe Container"]
    end
    
    subgraph "Code Entity Space"
        HTML["index.html"]
        RUNTIME["@json-render/react Runtime"]
        APP_COMP["App Component<br/>(src/app.ts)"]
        CATALOG["User Catalog"]
        REGISTRY["User Registry"]
        STATE["StateProvider"]
    end
    
    subgraph "Node.js Environment"
        SERVER["server.ts"]
        BUILDER["buildAppHtml()<br/>(src/build-app-html-entry.ts)"]
    end
    
    AI -->|"requests UI"| SERVER
    SERVER -->|"generates HTML"| BUILDER
    BUILDER --> HTML
    HTML --> RUNTIME
    RUNTIME --> APP_COMP
    APP_COMP --> CATALOG
    APP_COMP --> REGISTRY
    APP_COMP --> STATE
    
    AI -->|"injects HTML"| IFRAME
    IFRAME <-->|"MCP Apps Protocol"| APP_COMP
```

Sources: [packages/mcp/package.json:60-64](), [packages/mcp/src/build-app-html-entry.ts:1-11](), [packages/mcp/tsup.config.ts:1-17]()

---

## 2. Server-Side Integration and `buildAppHtml`

The core server-side capability of `@json-render/mcp` is exposed via the `./build-app-html` subpath entry point (`packages/mcp/src/build-app-html-entry.ts`) [packages/mcp/package.json:46-50](). 

### Node.js Safety

The module `src/build-app-html-entry.ts` explicitly avoids importing React or DOM-dependent runtimes. It is completely safe to execute in Node.js server environments, tool handlers, and stdio MCP servers [packages/mcp/src/build-app-html-entry.ts:1-8](). It exports `buildAppHtml` along with its options type `BuildAppHtmlOptions` [packages/mcp/src/build-app-html-entry.ts:10-11]().

### Build Process Flow

```mermaid
graph LR
    subgraph "Input Data"
        SPEC["Spec Object"]
        CAT["Catalog Definition"]
        REG["Registry Definition"]
        OPTS["BuildAppHtmlOptions"]
    end
    
    subgraph "buildAppHtml Execution"
        LOAD["Load Template"]
        INJECT["Inject Runtime Config"]
        SERIALIZE["Serialize Catalog & Registry"]
        EMBED["Assemble HTML String"]
    end
    
    subgraph "Output Artifact"
        HTML["Self-Contained HTML"]
    end
    
    SPEC --> LOAD
    CAT --> SERIALIZE
    REG --> SERIALIZE
    OPTS --> INJECT
    LOAD --> INJECT
    SERIALIZE --> EMBED
    INJECT --> EMBED
    EMBED --> HTML
```

Sources: [packages/mcp/src/build-app-html-entry.ts:1-11](), [packages/mcp/tsup.config.ts:1-17]()

---

## 3. App Bundle Structure and Bundling

MCP Apps require all dependencies to be bundled into a single self-contained HTML artifact so that they can be safely loaded inside sandboxed `iframe` environments without external network dependency issues.

### Bundling Configuration

The package relies on `tsup` for building library distributions [packages/mcp/package.json:55-56](), with multiple entry points defined in `packages/mcp/tsup.config.ts`:
- `src/index.ts`: Main library exports [packages/mcp/tsup.config.ts:4-4]()
- `src/app.ts`: Client-side React application shell [packages/mcp/tsup.config.ts:4-4]()
- `src/build-app-html-entry.ts`: Server-side HTML generation utility [packages/mcp/tsup.config.ts:4-4]()

External dependencies such as React, `@json-render/core`, `@json-render/react`, and the MCP SDKs are marked as external during library compilation to ensure correct resolution in consuming environments [packages/mcp/tsup.config.ts:9-16](). Example applications combine these using plugins like `vite-plugin-singlefile` to emit a single cohesive index file [examples/mcp/vite.config.ts:1-18]().

Sources: [packages/mcp/package.json:55-57](), [packages/mcp/tsup.config.ts:1-17](), [examples/mcp/vite.config.ts:1-18]()

---

## 4. Runtime Architecture and MCP Protocol Communication

When loaded inside an AI platform's `iframe`, the application mounts the `@json-render/react` runtime and establishes a bidirectional communication channel via the Model Context Protocol Apps extension (`@modelcontextprotocol/ext-apps`) [packages/mcp/package.json:62-63]().

### Runtime and Protocol Communication

```mermaid
sequenceDiagram
    participant AI as "AI Platform"
    participant IFRAME as "App iframe"
    participant APP as "App Component (src/app.ts)"
    participant MCP as "MCP Server"
    
    AI->>MCP: "Request UI Tool Call"
    MCP->>MCP: "buildAppHtml()"
    MCP->>AI: "Return HTML Payload"
    AI->>IFRAME: "Inject HTML"
    IFRAME->>APP: "Mount React Root"
    APP->>IFRAME: "Render json-render Spec"
    
    loop User Interaction
        IFRAME->>APP: "Trigger Action / Event"
        APP->>MCP: "JSON-RPC Tool Call over MCP Apps"
        MCP->>MCP: "Execute Handler"
        MCP->>APP: "Return Action Result"
        APP->>APP: "Update StateStore & Re-render"
    end
```

Sources: [packages/mcp/package.json:60-64](), [packages/mcp/src/build-app-html-entry.ts:1-11]()

---

## 5. Deployment to Claude, ChatGPT, Cursor, and VS Code

`@json-render/mcp` servers communicate over `stdio` transports or standard JSON-RPC streams supported by modern AI developer tooling and desktop clients.

### Deployment Topology

```mermaid
graph TB
    subgraph "Development & Build"
        CODE["Catalog & Registry Definition"]
        BUILD["tsup & Vite Singlefile Build"]
    end
    
    subgraph "MCP Server Process"
        SERVER["Node.js stdio Server"]
        HTML_BUILDER["buildAppHtml()"]
    end
    
    subgraph "AI Clients"
        CLAUDE["Claude Desktop"]
        CHATGPT["ChatGPT Desktop"]
        CURSOR["Cursor IDE"]
        VSCODE["VS Code Extension"]
    end
    
    CODE --> BUILD
    BUILD --> HTML_BUILDER
    SERVER --> HTML_BUILDER
    
    HTML_BUILDER -->|"stdio / JSON-RPC"| CLAUDE
    HTML_BUILDER -->|"stdio / JSON-RPC"| CHATGPT
    HTML_BUILDER -->|"stdio / JSON-RPC"| CURSOR
    HTML_BUILDER -->|"stdio / JSON-RPC"| VSCODE
```

Sources: [packages/mcp/package.json:1-83](), [packages/mcp/src/build-app-html-entry.ts:1-11](), [packages/mcp/tsup.config.ts:1-17]()

---

# Page: @json-render/codegen

# @json-render/codegen

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/package.json](packages/codegen/package.json)
- [packages/core/package.json](packages/core/package.json)
- [packages/react-native/package.json](packages/react-native/package.json)
- [packages/react/package.json](packages/react/package.json)
- [packages/remotion/package.json](packages/remotion/package.json)

</details>



The `@json-render/codegen` package provides utilities for generating static code from `json-render` UI specs. It enables the conversion of dynamically rendered specs into executable, standalone projects with component implementations, allowing users to export AI-generated UIs as deployable applications.

For information about the core rendering system that produces specs, see [Core Concepts](#3). For the React renderer that displays specs dynamically, see [@json-render/react](#5).

---

## Overview

The codegen package bridges the gap between dynamic JSON-driven interfaces and static source code. While the `json-render` system excels at dynamic rendering from JSON specs, production applications often require static code for deployment, customization, and version control. The codegen utilities analyze a spec's structure and facilitate the generation of a complete Next.js project with:

- Component implementation files (TypeScript/React)
- Project configuration (`package.json`, `tsconfig.json`, `next.config.js`)
- Style configuration (Tailwind CSS)
- App structure following Next.js App Router conventions

**Sources:** [packages/codegen/package.json:1-51]()

---

## Core Utilities

The package exports primary functions for analyzing specs and serializing data into code-compatible formats. These are used extensively in the web playground to facilitate the "Export" feature.

### Spec Analysis and Serialization

| Function | Purpose |
|----------|---------|
| `collectUsedComponents` | Analyzes a `Spec` object to return a set of all unique component types referenced in the element tree. |
| `serializeProps` | Converts a JavaScript props object into a JSX-compatible attribute string, handling strings, numbers, and complex objects. |

The `serializeProps` utility handles type-appropriate serialization for JSX templates:

| Value Type | Output Format | Example |
|------------|---------------|---------|
| String | `key="value"` | `title="Team Performance"` |
| Number | `key={number}` | `value={72}` |
| Boolean | `key={boolean}` | `centered={true}` |
| Object/Array | `key={JSON}` | `data={{"$state": "/chartData"}}` |

**Sources:** [packages/codegen/package.json:1-51]()

---

## Code Generation Workflow

The following diagram maps the transformation from a `Spec` object to a complete Next.js project, showing how `@json-render/codegen` utilities integrate with generation logic.

**Spec-to-Code Transformation Pipeline**

```mermaid
graph TB
    SpecObj["Spec"]
    
    subgraph Analysis["@json-render/codegen Analysis"]
        CollectComps["collectUsedComponents"]
    end
    
    subgraph Serialization["Code Serialization"]
        SerProps["serializeProps"]
    end
    
    GenJSX["generateJSX"]
    
    subgraph Output["Generated Project"]
        PKG["package.json"]
        PAGE["app/page.tsx"]
        COMP["components/ui"]
    end
    
    SpecObj --> Analysis
    SpecObj --> GenJSX
    GenJSX --> Serialization
    Analysis --> Output
    Serialization --> PAGE
```

**Key Code Entities:**
- `collectUsedComponents`: Analyzes `spec.elements` to determine required component files.
- `serializeProps`: Formats props for JSX string injection.
- `Spec`: The wire format defined in `@json-render/core` containing the UI tree. [packages/core/package.json:1-64]()

**Sources:** [packages/codegen/package.json:1-51](), [packages/core/package.json:1-64]()

---

## Detailed Documentation

The following child pages provide deep dives into specific areas of the code generation system:

### [Code Generation API](#11.1)
This page documents the programmatic API for exporting projects. It covers `collectUsedComponents`, `serializeProps`, `generateJSX`, and the logic used in the web playground to generate `package.json`, `tsconfig.json`, and Tailwind configurations for Next.js exports. For details, see [Code Generation API](#11.1).

### [Spec Traversal](#11.2)
This page covers the low-level utilities for walking the UI tree. It documents the `traverseSpec` utility, the `TreeVisitor` interface, and patterns for depth-first search (DFS) across the element map. For details, see [Spec Traversal](#11.2).

**Sources:** [packages/codegen/package.json:1-51]()

---

## Integration with Demo Application

The `Demo` component in the web application provides a practical implementation of these utilities. When a user views the "Export" modal, the system uses codegen utilities to transform the active `Spec` into a downloadable file structure.

**Natural Language to Code Entity Space Mapping**

```mermaid
graph LR
    subgraph NaturalLanguageSpace["Natural Language Space"]
        Prompt["Prompt"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        Spec["Spec Object"]
        Util1["collectUsedComponents"]
        Util2["serializeProps"]
        Registry["Registry Implementation"]
        Output["Generated Files"]
    end

    Prompt --> Spec
    Spec --> Util1
    Spec --> Util2
    Util1 --> Registry
    Registry --> Output
    Util2 --> Output
```

**Sources:** [packages/codegen/package.json:1-51](), [packages/react/package.json:1-66]()

---

# Page: Code Generation API

# Code Generation API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)

</details>



**Purpose**: This page documents the `@json-render/codegen` package and the export subsystem within the web application. These utilities enable the transformation of dynamic JSON UI specifications (`Spec`) into executable source code, specifically targeting standalone Next.js projects and static JSX snippets.

**Scope**: It covers core functions like `collectUsedComponents`, `serializeProps`, and `generateJSX`, as well as the recursive implementation of code generation used in the playground's export feature.

---

## Overview

The `@json-render/codegen` package provides the foundational utilities for analyzing and serializing `Spec` objects. It is designed to bridge the gap between a data-driven UI representation and human-readable source code.

**Key Capabilities**:
- **Tree Analysis**: Identifying used components and state dependencies. [apps/web/components/demo.tsx:12-12]()
- **Serialization**: Converting JSON prop objects into JSX-compatible attribute strings. [apps/web/components/demo.tsx:12-12]()
- **Traversal**: Implementing standard patterns for walking the UI element tree.

The package is a primary dependency for the **Static Export** feature in the web playground, which converts dynamic specs into complete, downloadable Next.js projects. [apps/web/components/demo.tsx:12-12]()

Sources: [apps/web/components/demo.tsx:12-12]()

---

## Core API Functions

### Tree Analysis

These functions analyze a `Spec` to extract metadata required for generating imports and file structures. [apps/web/components/demo.tsx:12-12]()

| Function | Return Type | Description |
|:---|:---|:---|
| `collectUsedComponents(spec)` | `Set<string>` | Returns all unique component types (e.g., `Card`, `Metric`) used in the spec. |
| `collectStatePaths(spec)` | `Set<string>` | Returns all state paths referenced in props (e.g., `/chartData`). |
| `collectActions(spec)` | `Set<string>` | Returns all unique action names defined in `on` handlers. |

**Implementation Detail**: `collectUsedComponents` starts from `spec.root` and recursively follows the `children` array of each `UIElement` to ensure every active node is inspected. This is conceptually similar to how `specToNested` traverses the spec to build a hierarchical view. [apps/web/components/demo.tsx:171-210]()

Sources: [apps/web/components/demo.tsx:12-12](), [apps/web/components/demo.tsx:171-210]()

### Serialization Utilities

#### `serializeProps`
Converts a props object into a JSX attribute string. This function handles the conversion of JSON types into their React equivalents. [apps/web/components/demo.tsx:12-12]()

```typescript
function serializeProps(
  props: Record<string, unknown>,
  options?: SerializeOptions
): string
```

**Formatting Rules**:
- **Strings**: Serialized as `prop="value"`.
- **Numbers/Booleans**: Wrapped in braces, e.g., `columns={3}` or `centered={true}`.
- **Objects/Arrays**: JSON stringified and wrapped in braces, e.g., `items={[1, 2]}`.
- **Dynamic Expressions**: Resolves `$state`, `$bindState`, or `$template` expressions into appropriate React hooks or variable references in the generated code. For example, `data: { $state: "/chartData" }` [apps/web/components/demo.tsx:53-53]() would be serialized to `data={chartData}` if `chartData` is a state variable.

Sources: [apps/web/components/demo.tsx:12-12](), [apps/web/components/demo.tsx:51-54]()

---

## Tree Traversal API

The `traverseSpec` function implements a depth-first search (DFS) over the `UIElement` tree. It is used to analyze or transform the spec without manual recursion logic.

### `TreeVisitor` Interface
The visitor function provides context for each node:
```typescript
interface TreeVisitor {
  (
    element: UIElement, 
    key: string, 
    depth: number, 
    parent: UIElement | null
  ): void;
}
```

Sources: [apps/web/components/demo.tsx:12-12]()

---

## Code Generation Implementation

The system bridges the gap between the "Natural Language Space" (AI-generated specs) and "Code Entity Space" (JSX files) through a recursive transformation pipeline.

### Entity Mapping Diagram

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        Prompt["User_Prompt: 'Show a team performance dashboard'"]
    end

    subgraph "Code_Entity_Space"
        Spec["Spec_Object_spec.elements"]
        CollectFn["collectUsedComponents()"]
        SerializeFn["serializeProps()"]
        JSXGen["generateJSX()"]
        Catalog["playgroundCatalog"]
    end

    subgraph "Output_Files"
        Page["app/page.tsx"]
        UIComp["components/ui/Card.tsx"]
        Registry["PlaygroundRenderer"]
    end

    Prompt -->|Simulation| Spec
    Spec -->|Analysis| CollectFn
    CollectFn -->|Filter| UIComp
    Spec -->|Serialization| SerializeFn
    SerializeFn -->|Recursive_Build| JSXGen
    JSXGen -->|Write| Page
    Catalog -->|Defines_Contract| Spec
```

Sources: [apps/web/components/demo.tsx:12-21](), [apps/web/components/demo.tsx:171-210](), [apps/web/components/demo.tsx:68-155]()

### Recursive JSX Builder Logic

The generation logic (modeled in `specToNested`) recursively walks the element tree to build a structured representation. [apps/web/components/demo.tsx:171-210]()

```mermaid
flowchart TD
    Start["generateJSX(elementKey)"] --> GetNode["spec.elements[elementKey]"]
    GetNode --> Props["Extract_props_visible_on_repeat"]
    Props --> Ser["serializeProps(props)"]
    Ser --> Children{"element.children.length > 0?"}
    
    Children -- "No" --> SelfCustom["Return <Component_propsStr/>"]
    Children -- "Yes" --> OpenTag["Append <Component_propsStr>"]
    
    OpenTag --> Loop["Map children.map(child => generateJSX(child))"]
    Loop --> CloseTag["Append </Component>"]
    CloseTag --> Final["Return_joined_string"]
```

Sources: [apps/web/components/demo.tsx:171-210]()

---

## Next.js Project Export

The web application's export subsystem uses the codegen API to package a spec into a downloadable Next.js project. This feature is available in the playground. [apps/web/components/playground.tsx:41-41]()

### Export Process Sequence

```mermaid
sequenceDiagram
    participant UI as Playground_Component
    participant CG as @json-render/codegen
    participant TPL as Component_Templates
    participant ZIP as Project_Packager

    UI->>CG: collectUsedComponents(spec)
    CG-->>UI: Set_{Card_Metric_LineGraph}
    
    UI->>UI: generateJSX(spec.root)
    Note right of UI: Builds app/page.tsx content
    
    UI->>TPL: Filter templates by UsedComponents
    TPL-->>UI: Source code for Card, Metric, etc.
    
    UI->>ZIP: Add package.json, tailwind.config.ts
    UI->>ZIP: Add generated app/page.tsx
    UI->>ZIP: Add components/ui/*.tsx
    
    ZIP-->>UI: Blob (project.zip)
```

Sources: [apps/web/components/playground.tsx:6-6](), [apps/web/components/playground.tsx:41-41]()

### Exported File Structure
The generated project includes all necessary configurations to run standalone:

| File Path | Generation Logic |
|:---|:---|
| `package.json` | Static template with `@json-render/react` and `zod`. |
| `app/page.tsx` | Assembled from `generateJSX` output and `collectUsedComponents` imports. |
| `components/ui/*.tsx` | Copied from internal registry based on `collectUsedComponents`. |
| `lib/utils.ts` | Standard utility for tailwind class merging. |

Sources: [apps/web/components/playground.tsx:6-6]()

---

## Types and Interfaces

### `SimulationStage`
Used in the demo to represent a step in the code generation/streaming process. [apps/web/components/demo.tsx:23-26]()

```typescript
interface SimulationStage {
  tree: Spec;
  stream: string;
}
```

### `Spec`
The core data structure representing the UI tree before codegen. [apps/web/components/demo.tsx:11-11]()

Sources: [apps/web/components/demo.tsx:11-11](), [apps/web/components/demo.tsx:23-26]()

---

# Page: Spec Traversal

# Spec Traversal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)

</details>



Spec Traversal refers to the programmatic method of walking the UI element tree generated by `json-render`. This is primarily facilitated by the `@json-render/codegen` package, which provides utilities for visiting every node in a spec to perform tasks like code generation, component usage collection, or structural analysis [packages/codegen/src/traverse.ts:54-63]().

## Overview

The traversal system allows developers to iterate over the `root` and `elements` of a UI spec. Because `json-render` specs can exist in both "nested" (standard tree) and "flat" (normalized map) formats, traversal utilities abstract these differences to provide a consistent way to navigate the hierarchy.

### Key Concepts
*   `TreeVisitor`: An interface defining a callback function for elements encountered during traversal [packages/codegen/src/traverse.ts:6-13]().
*   `traverseSpec`: The primary entry point for walking a spec [packages/codegen/src/traverse.ts:18-51]().
*   **Spec Structure**: `traverseSpec` handles the resolution of component keys into full element objects. In flat specs, children are stored as arrays of keys; traversal resolves these keys against the `elements` map [packages/codegen/src/traverse.ts:35-47]().

Sources:
* [packages/codegen/src/traverse.ts:6-13]()
* [packages/codegen/src/traverse.ts:18-51]()
* [packages/codegen/src/traverse.ts:35-47]()
* [packages/codegen/src/traverse.ts:54-63]()

## TreeVisitor Interface

The `TreeVisitor` is a functional interface used to hook into the traversal process. It allows logic to be executed as the walker encounters UI elements [packages/codegen/src/traverse.ts:6-13]().

The visitor function receives:
*   `element`: The current `UIElement` being visited [packages/codegen/src/traverse.ts:8]().
*   `key`: The unique identifier of the element within the `spec.elements` map [packages/codegen/src/traverse.ts:9]().
*   `depth`: The current depth of the element in the UI tree, starting from 0 for the root [packages/codegen/src/traverse.ts:10]().
*   `parent`: The parent `UIElement` of the current element, or `null` if it's the root [packages/codegen/src/traverse.ts:11]().

Sources:
* [packages/codegen/src/traverse.ts:6-13]()

## Implementation Flow

The `traverseSpec` utility serves as the engine for the traversal. It takes a `Spec` object (containing `root` and `elements`) and a `TreeVisitor` function [packages/codegen/src/traverse.ts:18-51]().

The `traverseSpec` function initiates a depth-first traversal starting from the `spec.root` element. It recursively calls an inner `visit` function, which invokes the provided `visitor` for each element and then iterates through its `children` and `slots` to continue the traversal [packages/codegen/src/traverse.ts:18-51]().

### Data Flow Diagram: Spec Traversal Engine

```mermaid
graph TD
    InputSpec["Spec"] --> TraverseEngine["traverseSpec(spec, visitor)"]
    TraverseEngine --> VisitFunc["visit(key, depth, parent)"]
    VisitFunc --> Lookup["element = spec.elements[key]"]
    Lookup --> VisitorCb["visitor(element, key, depth, parent)"]
    VisitorCb --> CheckChildren{"element.children?"}
    VisitorCb --> CheckSlots{"element.slots?"}
    CheckChildren -- "Yes" --> LoopChildren["Loop childKeys in element.children"]
    LoopChildren --> VisitFunc
    CheckSlots -- "Yes" --> LoopSlots["Loop childKeys in element.slots"]
    LoopSlots --> VisitFunc
```

Sources:
* [packages/codegen/src/traverse.ts:18-51]()

## Common Traversal Patterns

Traversal is used internally and externally for several critical tasks:

### 1. Component Collection
The `collectUsedComponents` utility uses `traverseSpec` to build a unique set of all component types present in a given `Spec` [packages/codegen/src/traverse.ts:54-63](). This is useful for optimizing bundles or ensuring all required components are registered.

### 2. State Path Collection
The `collectStatePaths` function identifies all state paths referenced within a `Spec`. This includes paths specified directly in `props` (e.g., `statePath`, `bindPath`) and those within `$state` expressions or `visible` conditions [packages/codegen/src/traverse.ts:66-104]().

### 3. Action Collection
The `collectActions` function gathers all action names invoked within a `Spec`. This includes actions specified directly in `props` or within `on` event bindings [packages/codegen/src/traverse.ts:158-207]().

Sources:
* [packages/codegen/src/traverse.ts:54-63]()
* [packages/codegen/src/traverse.ts:66-104]()
* [packages/codegen/src/traverse.ts:158-207]()

### Mapping Traversal to Code Entities

```mermaid
graph LR
    ReqWalk["Walk the UI Tree"] --> EntTraverseSpec["traverseSpec"]
    ReqCollectComponents["Find all Used Components"] --> EntCollectComp["collectUsedComponents"]
    ReqCollectState["Identify all State Paths"] --> EntCollectState["collectStatePaths"]
    ReqCollectActions["List all Triggered Actions"] --> EntCollectAct["collectActions"]

    EntCollectComp -.-> EntTraverseSpec
    EntCollectState -.-> EntTraverseSpec
    EntCollectAct -.-> EntTraverseSpec
    EntTraverseSpec -.-> EntVisitor["TreeVisitor"]
```

Sources:
* [packages/codegen/src/traverse.ts:6-13]()
* [packages/codegen/src/traverse.ts:18-51]()
* [packages/codegen/src/traverse.ts:54-63]()
* [packages/codegen/src/traverse.ts:66-104]()
* [packages/codegen/src/traverse.ts:158-207]()

## Related Utilities

While `traverseSpec` is the primary tool for walking the tree, it is often used alongside other utilities:

*   `setSpecValue`, `removeSpecValue`, `getSpecValue`: These functions allow direct manipulation of `Spec` properties using JSON Pointers [apps/web/lib/spec-patch.ts:4-100]().
*   `applySpecPatch`: This function applies a `JsonPatch` (RFC 6902) to a `Spec`, leveraging low-level path helpers to perform atomic operations [apps/web/lib/spec-patch.ts:128-159]().

Sources:
* [apps/web/lib/spec-patch.ts:4-100]()
* [apps/web/lib/spec-patch.ts:128-159]()

---

# Page: @json-render/devtools

# @json-render/devtools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/devtools-react/package.json](packages/devtools-react/package.json)
- [packages/devtools-solid/package.json](packages/devtools-solid/package.json)
- [packages/devtools-svelte/package.json](packages/devtools-svelte/package.json)
- [packages/devtools-vue/package.json](packages/devtools-vue/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)

</details>



The `@json-render/devtools` suite provides a framework-agnostic toolkit for inspecting, debugging, and profiling `json-render` applications. It allows developers to visualize the `Spec` tree, monitor state changes, track AI streaming patches, and browse component catalogs through a drop-in UI panel [packages/devtools/package.json:5-5]().

The suite is divided into a core logic package and several framework-specific adapters (React, Vue, Svelte, Solid) that provide a seamless `<JsonRenderDevtools />` component experience [packages/devtools-react/package.json:5-5](), [packages/devtools-vue/package.json:5-5](), [packages/devtools-svelte/package.json:5-5](), [packages/devtools-solid/package.json:5-5]().

### Core Architecture

The devtools architecture centers around a centralized event store that captures the lifecycle of a Generative UI session. It uses a push-based model where various parts of the system (renderers, state stores, and AI streams) emit events into a ring buffer managed by `createEventStore()` [packages/devtools/package.json:5-5]().

**Devtools Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph "ApplicationSpace"
        Renderer["Renderer"] -- "renders" --> DOM_Elements["DOM_Elements"]
        StateStore["StateStore"] -- "emits" --> StateSet["state-set event"]
        ActionProvider["ActionProvider"] -- "emits" --> ActionDispatched["action-dispatched event"]
        AI_Stream -- "tapped by" --> tapJsonRenderStream["tapJsonRenderStream()"]
    end

    subgraph "DevtoolsCoreSpace"
        tapJsonRenderStream -- "pushes" --> createEventStore["createEventStore()"]
        StateSet -- "pushes" --> createEventStore
        ActionDispatched -- "pushes" --> createEventStore
        
        createEventStore -- "populates" --> createPanel["createPanel()"]
        createPanel -- "manages" --> PanelTabs["Panel_Tabs"]
        
        PanelTabs --> specTab["specTab"]
        PanelTabs --> stateTab["stateTab"]
        PanelTabs --> streamTab["streamTab"]
        
        startPicker["startPicker()"] -- "inspects" --> DOM_Elements
        startPicker -- "links to" --> specTab
    end

    JsonRenderDevtools_Adapter["JsonRenderDevtools Component"] -- "instantiates" --> createPanel
```
Sources: [packages/devtools/package.json:1-52]()

### Key Capabilities

The devtools suite provides several specialized tabs for deep inspection of the `json-render` lifecycle.

| Feature | Description | Code Entity |
|:---|:---|:---|
| **Spec Inspection** | Interactive tree view of the `Spec` with prop details and validation errors. | `specTab` |
| **State Debugging** | View of the `StateStore` with path-based inspection via `flattenToPointers`. | `stateTab` |
| **Action Timeline** | Log of all dispatched actions tracked via the action observer. | `actionsTab` |
| **Stream Monitoring** | Real-time visualization of JSON patches and text chunks. | `streamTab` |
| **Catalog Browser** | Reference for all components and actions available to the AI. | `catalogTab` |
| **DOM Picking** | Visual "Point and Click" to find elements in the Spec tree via `data-jr-key`. | `pickerTab` |

Sources: [packages/devtools/package.json:5-5]()

### Production Guard and Safety

A core design principle of the devtools is **production safety**. The suite is designed to be tree-shaken out of production bundles to prevent leaking internal schemas or state to end-users.

*   **Production Guard**: Utility checks against `process.env.NODE_ENV` to ensure zero runtime overhead in production builds.
*   **Shadow DOM Isolation**: The panel is mounted within a Shadow DOM to ensure styles do not conflict with host application stylesheets.
*   **Capped Event Store**: `createEventStore` uses a buffer size limit (default 500) to prevent memory accumulation during long-running sessions.

Sources: [packages/devtools/package.json:39-43]()

### Sub-Packages

The devtools suite is distributed across several modular packages to minimize dependency bloat:

#### [Devtools Core Package](#12.1)
The `@json-render/devtools` package contains the framework-agnostic logic, including `createEventStore` for ring-buffered events, the `createPanel` factory for UI construction, the DOM picker (`startPicker`), and stream tap utilities like `tapJsonRenderStream` [packages/devtools/package.json:5-5]().
For details, see [Devtools Core Package](#12.1).

#### [Framework Adapters](#12.2)
Adapters provide high-level components for specific frameworks. These components handle the mounting lifecycle and automatically wire up the devtools to the framework's renderer and state providers [packages/devtools-react/package.json:5-5](), [packages/devtools-vue/package.json:5-5](), [packages/devtools-svelte/package.json:5-5](), [packages/devtools-solid/package.json:5-5]().
For details, see [Framework Adapters](#12.2).

**System Integration Diagram**
```mermaid
graph LR
    subgraph "CorePackage"
        A["@json-render/devtools"]
    end

    subgraph "FrameworkAdapters"
        B["@json-render/devtools-react"] --> A
        C["@json-render/devtools-vue"] --> A
        D["@json-render/devtools-svelte"] --> A
        E["@json-render/devtools-solid"] --> A
    end

    subgraph "ConsumerApps"
        F["ReactApp"] --> B
        G["VueApp"] --> C
        H["SvelteApp"] --> D
        I["SolidApp"] --> E
    end
```
Sources: [packages/devtools-react/package.json:45-49](), [packages/devtools-vue/package.json:45-49](), [packages/devtools-svelte/package.json:48-52](), [packages/devtools-solid/package.json:46-50]()

---

# Page: Devtools Core Package

# Devtools Core Package

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/devtools-react/package.json](packages/devtools-react/package.json)
- [packages/devtools-solid/package.json](packages/devtools-solid/package.json)
- [packages/devtools-svelte/package.json](packages/devtools-svelte/package.json)
- [packages/devtools-vue/package.json](packages/devtools-vue/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)

</details>



The `@json-render/devtools` package provides a framework-agnostic core for inspecting and debugging `json-render` applications [packages/devtools/package.json:5](). It includes a vanilla TypeScript panel UI, a ring-buffered event store, DOM picking utilities, and stream tap helpers to monitor AI generation in real-time.

## Overview and Architecture

The devtools system is designed to be production-safe and isolated. It uses a Shadow DOM to prevent CSS leakage between the host application and the inspector panel [apps/web/app/(main)/docs/api/devtools/page.mdx:4-8](). In production environments (`NODE_ENV === "production"`), core utilities and framework adapters are designed to tree-shake or render as `null` to ensure zero runtime overhead [apps/web/app/(main)/docs/devtools/page.mdx:158-160]().

### Data Flow Architecture

The following diagram illustrates how telemetry data from various sources flows into the central event repository managed by `createEventStore` and is consumed by `createPanel` and `startPicker`.

**Devtools Telemetry Flow**
```mermaid
graph TD
    subgraph "EventSources"
        State["StateStoreChanges"]
        Actions["ActionDispatcher"]
        Stream["StreamTaps-JSON/YAML"]
        Messages["AISDKMessages"]
    end

    subgraph "DevtoolsCore"
        Store["createEventStore"]
        Panel["createPanel"]
        Picker["startPicker"]
    end

    State -- "state-set" --> Store
    Actions -- "action-dispatched" --> Store
    Stream -- "stream-patch" --> Store
    Messages -- "scanMessageParts" --> Store

    Store -- "subscribe" --> Panel
    Panel -- "onPick" --> Picker
    Picker -- "highlightElement" --> DOM["ApplicationDOM"]
```
Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:14-28](), [apps/web/app/(main)/docs/api/devtools/page.mdx:102-111](), [apps/web/app/(main)/docs/api/devtools/page.mdx:129-138]()

## Core Entities

### Event Store (`createEventStore`)

The `EventStore` is a ring-buffered pub/sub system that captures `DevtoolsEvent` objects. It maintains a fixed-size history of application events to prevent memory leaks while providing a rich timeline for the UI [apps/web/app/(main)/docs/api/devtools/page.mdx:14-28]().

| Method | Description |
| :--- | :--- |
| `push(event)` | Adds a new `DevtoolsEvent` to the buffer [apps/web/app/(main)/docs/api/devtools/page.mdx:20-20](). |
| `snapshot()` | Returns the current array of events in the buffer [apps/web/app/(main)/docs/api/devtools/page.mdx:21-21](). |
| `subscribe(fn)` | Registers a listener that fires whenever a new event is pushed [apps/web/app/(main)/docs/api/devtools/page.mdx:22-22](). |
| `clear()` | Flushes the event buffer [apps/web/app/(main)/docs/api/devtools/page.mdx:23-23](). |

Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:14-26]()

### The Panel UI (`createPanel`)

The `createPanel` function initializes the inspector interface. It manages the drawer state (open/closed), rendering tabs, and mounting the UI into a host document [apps/web/app/(main)/docs/api/devtools/page.mdx:32-45]().

**Panel to Code Mapping**
```mermaid
classDiagram
    class PanelHandle {
        +open()
        +close()
        +toggle()
        +isOpen() bool
        +refresh()
        +destroy()
    }
    class TabDef {
        <<interface>>
        +id string
        +label string
        +render()
    }
    PanelHandle *-- TabDef : "contains"
    
    TabDef <|-- specTab : "SpecTree"
    TabDef <|-- stateTab : "StateEditor"
    TabDef <|-- actionsTab : "ActionLog"
    TabDef <|-- streamTab : "AIStream"
    TabDef <|-- catalogTab : "Catalog"
    TabDef <|-- pickerTab : "DOMPicker"
```
Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:32-45](), [apps/web/app/(main)/docs/api/devtools/page.mdx:51-62]()

## Panel Tabs

The panel is divided into specialized tabs, each targeting a specific part of the `json-render` lifecycle:

*   **Spec**: Displays the element tree rooted at `spec.root`. It allows inspecting individual element props, visibility conditions, event bindings, and validation issues reported by `validateSpec` [apps/web/app/(main)/docs/devtools/page.mdx:74-76]().
*   **State**: Lists all leaf paths in the state model using `flattenToPointers`. Supports inline editing that writes back to the `StateStore` via `store.set` [apps/web/app/(main)/docs/devtools/page.mdx:78-80]().
*   **Actions**: A chronological timeline of dispatched actions, showing parameters, results, errors, and execution duration [apps/web/app/(main)/docs/devtools/page.mdx:82-84]().
*   **Stream**: Captures patches, text chunks, and token usage from the AI generation stream. It groups events by generation session [apps/web/app/(main)/docs/devtools/page.mdx:86-88]().
*   **Catalog**: Browses the available components and actions defined in the `Catalog`, including prop schemas and type hints [apps/web/app/(main)/docs/devtools/page.mdx:90-92]().
*   **Pick**: Activates the DOM picker. Clicking an element in the application UI navigates the Spec tab to that element's key [apps/web/app/(main)/docs/devtools/page.mdx:94-96]().

Sources: [apps/web/app/(main)/docs/devtools/page.mdx:68-98]()

## Stream Tap Utilities

To monitor AI generation, devtools provides utilities to "tap" into the streaming response.

### `tapJsonRenderStream` & `tapYamlStream`
These functions wrap a `ReadableStream<StreamChunk>` and mirror every chunk into the provided `EventStore`. They return the original stream unchanged, allowing for non-invasive telemetry [apps/web/app/(main)/docs/api/devtools/page.mdx:66-86]().

### `scanMessageParts`
Specifically for client-side chat integrations (like the Vercel AI SDK), this helper scans the `parts` array of a message for spec data and pushes it into the store. It uses a `WeakSet` to ensure it only processes each message part once, making it safe to call on every render [apps/web/app/(main)/docs/api/devtools/page.mdx:88-99]().

Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:66-99]()

## DOM Picker and Highlighting

The picker system bridges the rendered HTML and the JSON spec.

1.  **Element Tagging**: When devtools is active, the renderer automatically adds a `data-jr-key` attribute to DOM elements [apps/web/app/(main)/docs/devtools/page.mdx:95-96]().
2.  **`startPicker`**: Initiates a session where hovering over tagged elements draws an outline. Clicking invokes the `onPick` callback with the element's spec key [apps/web/app/(main)/docs/api/devtools/page.mdx:102-111]().
3.  **`highlightElement`**: Programmatically draws a brief outline around a specific spec key in the DOM to help the user locate it [apps/web/app/(main)/docs/api/devtools/page.mdx:119-119]().
4.  **`findElementByKey`**: Looks up the live DOM node for a specific spec element key [apps/web/app/(main)/docs/api/devtools/page.mdx:118-118]().

Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:102-123](), [apps/web/app/(main)/docs/devtools/page.mdx:94-96]()

## Shadow-DOM Isolation and Production Guard

To prevent devtools styles and elements from interfering with the application layout, the UI is mounted within a Shadow DOM root [apps/web/app/(main)/docs/api/devtools/page.mdx:4-8](). Furthermore, to prevent devtools from leaking into production bundles, the core package exports `isProduction()`. Framework adapters use this check to return a null render if `process.env.NODE_ENV === "production"` [apps/web/app/(main)/docs/api/devtools/page.mdx:142-146](). This enables bundlers to perform dead-code elimination (tree-shaking) on the devtools logic [apps/web/app/(main)/docs/devtools/page.mdx:158-160]().

The `package.json` files for the devtools adapters (`@json-render/devtools-react`, `@json-render/devtools-vue`, `@json-render/devtools-svelte`, `@json-render/devtools-solid`) all declare `@json-render/devtools` as a workspace dependency [packages/devtools-react/package.json:48](), [packages/devtools-vue/package.json:47](), [packages/devtools-svelte/package.json:50](), [packages/devtools-solid/package.json:48](), ensuring that the core telemetry and inspection APIs are shared cleanly across all supported framework integrations.

Sources: [apps/web/app/(main)/docs/api/devtools/page.mdx:142-146](), [apps/web/app/(main)/docs/devtools/page.mdx:158-160](), [packages/devtools-react/package.json:48](), [packages/devtools-vue/package.json:47](), [packages/devtools-svelte/package.json:50](), [packages/devtools-solid/package.json:48]()

---

# Page: Framework Adapters

# Framework Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chat/README.md](examples/chat/README.md)
- [examples/dashboard/README.md](examples/dashboard/README.md)
- [examples/game-engine/README.md](examples/game-engine/README.md)
- [examples/no-ai/README.md](examples/no-ai/README.md)
- [packages/devtools-react/package.json](packages/devtools-react/package.json)
- [packages/devtools-solid/package.json](packages/devtools-solid/package.json)
- [packages/devtools-svelte/package.json](packages/devtools-svelte/package.json)
- [packages/devtools-vue/package.json](packages/devtools-vue/package.json)
- [packages/devtools/package.json](packages/devtools/package.json)

</details>



Framework adapters provide drop-in components and hooks to integrate the `json-render` devtools suite into specific web frameworks. These adapters act as a bridge between the framework-agnostic core logic in `@json-render/devtools` [packages/devtools/package.json:1-52]() and the component lifecycles of React, Vue, Svelte, and SolidJS.

## Overview

The primary goal of these adapters is to provide a seamless debugging experience by exposing the `<JsonRenderDevtools />` component. This component renders a floating inspector panel that allows developers to inspect the UI `Spec`, live `State`, dispatched `Actions`, and the AI `Stream` in real-time.

### Implementation Pattern
All adapters follow a consistent implementation pattern:
1.  **Production Guard**: They use `isProduction()` from `@json-render/devtools` to return a null render in production environments, ensuring zero bundle overhead for end-users.
2.  **Core Integration**: They wrap the `createPanel` and `createEventStore` functions from the core package.
3.  **Data Sync**: They synchronize framework-specific state with the devtools `EventStore`.

### System Data Flow

The following diagram illustrates how the adapters bridge the framework space with the Devtools Core, mapping natural language responsibilities to concrete code entities.

**Framework to Devtools Core Bridge**
```mermaid
graph LR
    subgraph "Framework_Space"
        A["JsonRenderDevtoolsComponent"] -- "props: spec, catalog, messages" --> B["AdapterInternalLogic"]
        C["useJsonRenderDevtools()"] -- "imperative calls" --> B
    end

    subgraph "Devtools_Core_Space"
        B -- "createEventStore()" --> D["EventStoreRingBuffer"]
        B -- "createPanel()" --> E["PanelHandleDOMUI"]
        F["scanMessageParts()"] -- "extracts patches" --> D
    end

    D -- "provides data" --> E
    E -- "renders" --> G["ShadowDOMInspector"]
```
Sources: [packages/devtools/package.json:1-52](), [packages/devtools-react/package.json:1-59]()

---

## The `JsonRenderDevtools` Component

The central entity in every adapter is the `<JsonRenderDevtools />` component. It is designed to be placed inside the framework's provider tree (e.g., `<JSONUIProvider>`) to gain access to the rendering context.

### Common Props
All adapters support a unified prop interface:

| Prop | Type | Description |
| :--- | :--- | :--- |
| `spec` | `Spec \| null` | The current UI specification being rendered. |
| `catalog` | `Catalog \| null` | Required for the **Catalog** tab to display available components/actions. |
| `messages` | `UIMessage[]` | AI SDK messages; used to capture patches from the AI stream. |
| `initialOpen` | `boolean` | Whether the panel starts expanded. Defaults to `false`. |
| `position` | `string` | Floating toggle position: `bottom-right`, `bottom-left`, or `right`. |
| `hotkey` | `string \| false` | Keyboard shortcut (default: `mod+shift+j`). |
| `bufferSize` | `number` | Max events in the ring buffer (default: `500`). |
| `onEvent` | `Function` | Callback for every recorded `DevtoolsEvent`. |

### Chat App Integration (`messages` prop)
For applications using the Vercel AI SDK (`useChat`), the `messages` prop is critical. The adapters use `scanMessageParts` from the core package to scan `UIMessage` objects for spec data parts and push matching events into the store. This ensures that the **Stream** tab captures spec patches as they arrive during an AI generation session.

Sources: [packages/devtools/package.json:1-52]()

---

## Framework Specifics

### React (`@json-render/devtools-react`)
The React adapter provides the `useJsonRenderDevtools` hook for imperative control from anywhere in the React tree. It depends on `@json-render/react` and `react` as a peer dependency [packages/devtools-react/package.json:48-58]().

```tsx
import { JsonRenderDevtools, useJsonRenderDevtools } from "@json-render/devtools-react";

// Usage in a component
const devtools = useJsonRenderDevtools();
const openPanel = () => devtools?.open();
```
Sources: [packages/devtools-react/package.json:1-59]()

### Vue (`@json-render/devtools-vue`)
Uses Vue's `setup` script and template syntax. It is compatible with Vue 3.5+ and depends on `@json-render/vue` for context integration [packages/devtools-vue/package.json:48-58]().

```vue
<script setup>
import { JsonRenderDevtools } from "@json-render/devtools-vue";
</script>

<template>
  <JsonRenderDevtools :spec="spec" :catalog="catalog" :messages="messages" />
</template>
```
Sources: [packages/devtools-vue/package.json:1-59]()

### Svelte (`@json-render/devtools-svelte`)
Built for Svelte 5, leveraging runes-based reactivity for the inspector UI [packages/devtools-svelte/package.json:6-10](). It depends on `@json-render/svelte` and `svelte` as a peer dependency [packages/devtools-svelte/package.json:49-63]().

```svelte
<script>
  import { JsonRenderDevtools } from "@json-render/devtools-svelte";
</script>

<JSONUIProvider {registry}>
  <Renderer {spec} {registry} />
  <JsonRenderDevtools {spec} {catalog} {messages} />
</JSONUIProvider>
```
Sources: [packages/devtools-svelte/package.json:1-64]()

### SolidJS (`@json-render/devtools-solid`)
Utilizes Solid's fine-grained signals for efficient updates of the spec and state panels [packages/devtools-solid/package.json:5-15](). It depends on `@json-render/solid` and `solid-js` as a peer dependency [packages/devtools-solid/package.json:49-59]().

```tsx
import { JsonRenderDevtools } from "@json-render/devtools-solid";

<JsonRenderDevtools
  spec={spec()}
  catalog={catalog}
  messages={messages()}
/>
```
Sources: [packages/devtools-solid/package.json:1-61]()

---

## The `data-jr-key` Attribute and DOM Picker

A key feature of the devtools is the **Pick** panel. This allows developers to click an element in the browser and jump directly to its definition in the `Spec` tree.

This works because the renderers automatically inject a `data-jr-key` attribute into the DOM for every component rendered from a spec. The devtools core uses `startPicker` to listen for clicks on elements with this attribute and `highlightElement` to provide visual feedback.

**Picker Interaction Flow**
```mermaid
sequenceDiagram
    participant User as "User"
    participant DomElem as "DOMElement"
    participant Picker as "startPicker()"
    participant Tab as "specTab"

    User->>DomElem: "Hovers over Element"
    DomElem-->>Picker: "Element has [data-jr-key]"
    Picker->>DomElem: "highlightElement()"
    User->>DomElem: "Clicks Element"
    Picker->>Tab: "onPick(key)"
    Tab->>Tab: "Scrolls and expands spec key"
```
Sources: [packages/devtools/package.json:1-52]()

---

## Development and Examples

### Devtools Example App
The repository includes example chat and playground applications that demonstrate integration across frameworks.

### Production Safety Implementation
The `isProduction()` utility ensures that the heavy devtools logic is tree-shaken. In Next.js or other SSR environments, it is recommended to use dynamic imports to prevent the devtools from loading on the server and to ensure they only initialize on the client.

```tsx
// Recommended React/Next.js pattern
import dynamic from "next/dynamic";

const JsonRenderDevtools = dynamic(
  () =>
    import("@json-render/devtools-react").then((m) => ({
      default: m.JsonRenderDevtools,
    })),
  { ssr: false, loading: () => null },
);
```
Sources: [packages/devtools-react/package.json:1-59]()

---

# Page: State Management Adapters

# State Management Adapters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/image/package.json](packages/image/package.json)
- [packages/jotai/package.json](packages/jotai/package.json)
- [packages/react-pdf/package.json](packages/react-pdf/package.json)
- [packages/redux/package.json](packages/redux/package.json)
- [packages/shadcn/package.json](packages/shadcn/package.json)
- [packages/vue/package.json](packages/vue/package.json)
- [packages/xstate/package.json](packages/xstate/package.json)
- [packages/zustand/package.json](packages/zustand/package.json)

</details>



State management adapters enable integration between json-render's internal state system and external state management libraries. By implementing the `StateStore` interface, adapters allow Redux, Zustand, Jotai, XState, and other state management solutions to serve as the single source of truth for UI state in json-render applications.

For information about the core state management concepts and the `StateStore` interface, see [State Management](#3.5). For details on using state in specific renderers, see [@json-render/react](#5), [Other Web Renderers](#6), or other renderer packages.

---

## Overview

The json-render ecosystem provides official state management adapters that bridge popular state libraries to the `StateStore` interface:

| Package | State Library | Adapter Factory |
|---------|---------------|-----------------|
| `@json-render/redux` | Redux / Redux Toolkit | `reduxStateStore` |
| `@json-render/zustand` | Zustand | `zustandStateStore` |
| `@json-render/jotai` | Jotai | `jotaiStateStore` |
| `@json-render/xstate` | XState Store | `xstateStoreStateStore` |

Each adapter implements the same `StateStore` interface, enabling **controlled mode** where the external store becomes the authoritative state container. When a `store` is provided to a renderer or provider (such as `StateProvider`), the `initialState` and `onStateChange` props are ignored, and all state operations flow through the external store.

Sources: [packages/redux/package.json:2-5](), [packages/zustand/package.json:2-5](), [packages/jotai/package.json:2-5](), [packages/xstate/package.json:2-5]()

---

## Redux Adapter

The `@json-render/redux` package provides integration with Redux and Redux Toolkit (RTK) stores. It uses the `reduxStateStore` factory to create a `StateStore` that interacts with a Redux slice.

### Key Features
- **Slice Configuration**: Allows mapping json-render state updates to specific Redux actions via the `dispatch` option.
- **RTK Integration**: Seamlessly works with `configureStore` and `createSlice` [packages/redux/package.json:58-62]().
- **Time Travel**: Redux DevTools integration works automatically as all updates go through the Redux dispatcher.

For implementation details and configuration options, see [Redux Adapter](#13.1).

Sources: [packages/redux/package.json:2-5](), [packages/redux/package.json:58-62]()

---

## Zustand Adapter

The `@json-render/zustand` package provides integration with Zustand stores. It uses the `zustandStateStore` factory to wrap vanilla stores.

### Key Features
- **Vanilla Store Support**: Requires Zustand v5+ and works with the vanilla store implementation [packages/zustand/package.json:45-47]().
- **Selectors and Updaters**: Supports a `selector` to pick a nested slice and an `updater` to apply changes back to the store.
- **Reactivity**: Automatically subscribes to store changes to trigger json-render UI updates.

For implementation details and configuration options, see [Zustand Adapter](#13.2).

Sources: [packages/zustand/package.json:2-5](), [packages/zustand/package.json:45-47]()

---

## Jotai Adapter

The `@json-render/jotai` package provides integration with Jotai atoms. It uses the `jotaiStateStore` factory to bridge a Jotai `store` and a specific `atom` to the json-render lifecycle.

### Key Features
- **Atom-Based State**: Maps a single `WritableAtom` to the json-render state tree.
- **Store Injection**: Allows passing a custom Jotai `store` instance to share state with a standard Jotai `<Provider>`.
- **Fine-grained Updates**: Leverages Jotai's subscription model for efficient rendering.

For implementation details and configuration options, see [Jotai Adapter](#13.3).

Sources: [packages/jotai/package.json:2-5](), [packages/jotai/package.json:45-47]()

---

## XState Adapter

The `@json-render/xstate` package provides integration with XState Store (specifically `@xstate/store` v3+). It uses the `xstateStoreStateStore` factory to integrate event-driven state logic with json-render.

### Key Features
- **XState v5 Integration**: Built for the latest XState ecosystem [packages/xstate/package.json:8-11]().
- **Actor-Based State**: Maps json-render state updates to an `@xstate/store` atom [packages/xstate/package.json:46-48]().
- **Type Safety**: Inherits `StateModel` types from the XState store definition.

For implementation details and configuration options, see [XState Adapter](#13.4).

Sources: [packages/xstate/package.json:8-11](), [packages/xstate/package.json:46-48]()

---

## Adapter Architecture

The following diagram illustrates how adapters bridge the "Natural Language Space" (user actions/AI generation) to the "Code Entity Space" (specific store implementations).

### System Data Flow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        AI["AI Generation / User Prompt"]
        ACTION["User Interaction (e.g. click)"]
    end

    subgraph "json-render Core"
        SPEC["UI Spec"]
        CORE_STORE["StateStore Interface"]
    end

    subgraph "CodeEntitySpace"
        REDUX_ADAPTER["@json-render/redux<br/>reduxStateStore()"]
        ZUSTAND_ADAPTER["@json-render/zustand<br/>zustandStateStore()"]
        JOTAI_ADAPTER["@json-render/jotai<br/>jotaiStateStore()"]
        XSTATE_ADAPTER["@json-render/xstate<br/>xstateStoreStateStore()"]
    end

    AI --> SPEC
    ACTION --> CORE_STORE
    CORE_STORE -.-> REDUX_ADAPTER
    CORE_STORE -.-> ZUSTAND_ADAPTER
    CORE_STORE -.-> JOTAI_ADAPTER
    CORE_STORE -.-> XSTATE_ADAPTER

    REDUX_ADAPTER --> REDUX_STORE["Redux Store"]
    ZUSTAND_ADAPTER --> ZUSTAND_STORE["Zustand StoreApi"]
    JOTAI_ADAPTER --> JOTAI_ATOM["Jotai WritableAtom"]
    XSTATE_ADAPTER --> XSTATE_STORE["XState Store Atom"]
```

Sources: [packages/redux/package.json:2-5](), [packages/zustand/package.json:2-5](), [packages/jotai/package.json:2-5](), [packages/xstate/package.json:2-5]()

---

## Platform Availability

Adapters are platform-agnostic and can be used across various renderers. Whether rendering to a web browser, a mobile app via React Native, or a static PDF, the same state adapter can be used to provide data.

### Cross-Platform State Integration
```mermaid
graph LR
    subgraph "Adapters"
        ADAPT["StateStore Adapters"]
    end

    subgraph "WebRenderers"
        REACT["@json-render/react"]
        VUE["@json-render/vue"]
    end

    subgraph "NativeAndDocument"
        RN["@json-render/react-native"]
        PDF["@json-render/react-pdf"]
        IMG["@json-render/image"]
    end

    ADAPT --> REACT
    ADAPT --> VUE
    ADAPT --> RN
    ADAPT --> PDF
    ADAPT --> IMG
```

Sources: [packages/vue/package.json:52-54](), [packages/react-pdf/package.json:62-64](), [packages/image/package.json:64-66](), [packages/jotai/package.json:42-44]()

---

# Page: Redux Adapter

# Redux Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/redux/CHANGELOG.md](packages/redux/CHANGELOG.md)

</details>



The `@json-render/redux` package provides a specialized adapter to bridge the `json-render` state management system with Redux and Redux Toolkit [packages/redux/CHANGELOG.md:75-90](). It implements the `StateStore` interface defined in `@json-render/core`, allowing a Redux slice to serve as the single source of truth for UI state, expressions, and data binding [packages/redux/CHANGELOG.md:75-87]().

Sources: [packages/redux/CHANGELOG.md:75-90]()

## Redux State Store Factory

The core of the adapter is the `reduxStateStore` factory. This utility creates an object compatible with the `StateStore` interface, which can then be passed to the `StateProvider`, `JSONUIProvider`, or renderer components to enable **controlled mode** [packages/redux/CHANGELOG.md:80-83]().

### Implementation and Data Flow

When using the Redux adapter, the `json-render` engine offloads all state operations—including getting, setting, and subscribing—directly to the Redux store. This enables developers to use Redux DevTools to inspect state changes triggered by AI-generated UIs or user interactions.

### Diagram: Redux Adapter Integration Flow
```mermaid
graph TD
    subgraph "React Layer"
        A["Renderer / JSONUIProvider"] -- "uses" --> B["StateProvider"]
    end

    subgraph "Adapter Layer"
        B -- "store prop" --> C["reduxStateStore"]
        C -- "dispatches" --> D["Redux Actions"]
        E["Redux Selectors"] -- "updates" --> C
    end

    subgraph "Redux State Layer"
        D --> F["Redux Slice / Reducer"]
        F --> G["Redux Store State"]
        G --> E
    end

    subgraph "json-render Core"
        C -- "implements" --> H["StateStore Interface"]
    end
```
Sources: [packages/redux/CHANGELOG.md:80-87]()

## Redux Toolkit Integration

The adapter is designed to work seamlessly with Redux Toolkit (RTK) [packages/redux/CHANGELOG.md:90](). Typically, a dedicated slice is created to hold the `json-render` state model. The adapter requires configuration of the store instance, a selector for the slice, and a dispatch wrapper [apps/web/app/(main)/docs/api/redux/page.mdx:64-80]().

### Configuration Options

The `reduxStateStore` function accepts an options object to configure its binding behavior [apps/web/app/(main)/docs/api/redux/page.mdx:20-21]().

| Option | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `store` | `Store` | Yes | The Redux store instance. |
| `selector` | `(state: S) => StateModel` | No | Select the `json-render` slice from the Redux state tree. Defaults to `(state) => state`. |
| `dispatch` | `(nextState: StateModel, store: Store) => void` | Yes | Dispatch an action that replaces the selected slice with the next state. |

Sources: [apps/web/app/(main)/docs/api/redux/page.mdx:24-53]()

### Diagram: Code Entity Mapping Redux to json-render
```mermaid
graph LR
    subgraph "Redux Toolkit Entities"
        RTK_S["createSlice()"]
        RTK_A["slice.actions.replaceUiState"]
        RTK_D["configureStore()"]
    end

    subgraph "json-render Redux Adapter Entities"
        JR_RSS["reduxStateStore"]
        JR_SP["StateProvider"]
    end

    RTK_S -.->|"defines state for"| JR_RSS
    RTK_A -.->|"wrapped by dispatch() in"| JR_RSS
    RTK_D -.->|"passed as store to"| JR_RSS
    JR_RSS -.->|"passed to"| JR_SP
```
Sources: [apps/web/app/(main)/docs/api/redux/page.mdx:64-80]()

## Slice Configuration and Synchronization

When configuring a Redux slice for `json-render`, the state structure should accommodate the dynamic nature of generated UIs. Because `json-render` uses path-based strings (such as `user.profile.name`) to bind inputs and resolve expressions, the Redux reducer typically handles a "replace state" pattern where the adapter provides the entire next state tree [apps/web/app/(main)/docs/api/redux/page.mdx:64-70]().

### Controlled Mode and State Synchronization

In controlled mode, the `StateStore` created by `reduxStateStore` becomes the single source of truth. Internal `initialState` or `onStateChange` props on the `StateProvider` are superseded by the Redux store's state and the adapter's `dispatch` mechanism [packages/redux/CHANGELOG.md:80-83](). Note that the global `onStateChange` callback pattern receives a single array of changed entries rather than being called per-path [packages/redux/CHANGELOG.md:94-103]():

```ts
// Array-based change notification structure
onStateChange?: (changes: Array<{ path: string; value: unknown }>) => void
```[packages/redux/CHANGELOG.md:101-103]()

The Redux adapter leverages the core `StateStore` interface to ensure that any state updates initiated by the UI (such as `$bindState` in a form) are correctly dispatched as Redux actions, maintaining synchronization between the React component tree and the global Redux state.

Sources: [packages/redux/CHANGELOG.md:75-87](), [packages/redux/CHANGELOG.md:94-103](), [apps/web/app/(main)/docs/api/redux/page.mdx:64-70]()

## Benefits of the Redux Adapter

1. **Global Persistence**: UI state generated by the AI can be persisted across sessions using standard Redux persistence middleware [packages/redux/CHANGELOG.md:75-87]().
2. **Middleware Support**: Leverage Redux middleware (like Sagas or Observables) to trigger side effects when the AI-generated UI updates its state [packages/redux/CHANGELOG.md:75-87]().
3. **Time-Travel Debugging**: Use Redux DevTools to step through state changes made by `$bindState` or programmatic state setters [packages/redux/CHANGELOG.md:75-87]().
4. **Ecosystem Integration**: Optimized for `@reduxjs/toolkit` and standard Redux application boundaries [apps/web/app/(main)/docs/api/redux/page.mdx:12-14]().

Sources: [packages/redux/CHANGELOG.md:75-87](), [apps/web/app/(main)/docs/api/redux/page.mdx:12-14]()

---

# Page: Zustand Adapter

# Zustand Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/zustand/CHANGELOG.md](packages/zustand/CHANGELOG.md)

</details>



The `@json-render/zustand` package provides a specialized adapter to integrate **Zustand** state management with the `json-render` ecosystem. It allows developers to use a Zustand store as the single source of truth for UI state, replacing the default internal state management of the renderer [packages/zustand/package.json:5-10]().

## Overview

The adapter implements the `StateStore` interface defined in `@json-render/core` [packages/zustand/CHANGELOG.md:80-81](). By using this adapter, the AI-generated UI components can read from and write to a Zustand store, enabling seamless integration between Generative UI and existing application state [apps/web/app/(main)/docs/api/zustand/page.mdx:4-6]().

### Key Features
*   **Controlled Mode**: Pass a Zustand-backed store to `StateProvider` or `JSONUIProvider` to enable controlled state management [apps/web/app/(main)/docs/api/zustand/page.mdx:72-76](). This is part of the broader external state store feature introduced in `0.9.0` [packages/zustand/CHANGELOG.md:78-86]().
*   **Vanilla Integration**: Specifically designed to wrap Zustand vanilla stores (from `zustand/vanilla`) [apps/web/app/(main)/docs/api/zustand/page.mdx:18-22]().
*   **Path-based Updates**: Supports JSON Pointer-based state updates required by the `json-render` action system through the `updater` configuration [apps/web/app/(main)/docs/api/zustand/page.mdx:49-53]().
*   **Subscription Patterns**: Automatically synchronizes the renderer with Zustand store changes using the store's internal subscription mechanism.

Sources: [packages/zustand/package.json:1-54](), [apps/web/app/(main)/docs/api/zustand/page.mdx:1-108](), [packages/zustand/CHANGELOG.md:78-92]()

## Technical Architecture

The adapter bridges the gap between the `json-render` functional state requirements and Zustand's store-based reactivity. It requires **Zustand v5+** due to breaking API changes in the vanilla store interface in previous versions [apps/web/app/(main)/docs/api/zustand/page.mdx:8-9]().

### Data Flow Diagram

This diagram illustrates how a user action in the UI triggers a state change in the Zustand store via the adapter.

"Zustand Adapter Data Flow"
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInteraction --> ActionIntent
    end

    subgraph "Code Entity Space"
        ActionIntent -- "triggers" --> RendererActions
        RendererActions -- "calls" --> StateStore_setState
        
        subgraph "@json-render/zustand"
            StateStore_setState -- "executes" --> updater_function
            updater_function -- "updates" --> StoreApi
            StoreApi -- "notifies" --> StateStore_subscribe
        end

        StateStore_subscribe -- "re-renders" --> ReactRenderer
    end
```
Sources: [apps/web/app/(main)/docs/api/zustand/page.mdx:24-55](), [packages/zustand/package.json:42-47]()

### Implementation Details: zustandStateStore

The `zustandStateStore` factory function creates an object that maps the Zustand `StoreApi` to the `StateStore` interface [apps/web/app/(main)/docs/api/zustand/page.mdx:16-22](). This factory is part of the new external state store adapters introduced in version `0.9.0` [packages/zustand/CHANGELOG.md:89]().

| Option | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| `store` | `StoreApi<S>` | Yes | A Zustand vanilla store instance (from `createStore` in `zustand/vanilla`) [apps/web/app/(main)/docs/api/zustand/page.mdx:37-41](). |
| `selector` | `(state: S) => StateModel` | No | Selects a specific slice of the store for json-render. Defaults to the entire state [apps/web/app/(main)/docs/api/zustand/page.mdx:43-47](). |
| `updater` | `(next: StateModel, store: StoreApi<S>) => void` | No | Defines how to apply the next state back to the store. Defaults to a shallow merge [apps/web/app/(main)/docs/api/zustand/page.mdx:49-53](). |

Sources: [apps/web/app/(main)/docs/api/zustand/page.mdx:24-55](), [packages/zustand/CHANGELOG.md:89]()

## Integration Patterns

### Nested State Slices
When the `json-render` state is only a part of a larger application store, the `selector` and `updater` functions are used to map the path [apps/web/app/(main)/docs/api/zustand/page.mdx:78-91]().

```typescript
const store = zustandStateStore({
  store: appStore,
  selector: (s) => s.ui,
  updater: (next, s) => s.setState({ ui: next }),
});
```
[apps/web/app/(main)/docs/api/zustand/page.mdx:86-90]()

### Entity Relationship Diagram

This diagram shows how the Zustand adapter connects the core state interface to the React rendering layer.

"System Entity Mapping"
```mermaid
graph LR
    subgraph "Core Abstractions"
        StateStore
    end

    subgraph "@json-render/zustand"
        zustandStateStore -- "implements" --> StateStore
        zustandStateStore -- "wraps" --> StoreApi
    end

    subgraph "@json-render/react"
        StateProvider -- "consumes" --> StateStore
        Renderer -- "reads from" --> StateProvider
    end
```
Sources: [apps/web/app/(main)/docs/api/zustand/page.mdx:57-76](), [packages/zustand/package.json:42-44]()

### Dependency Requirements

The adapter requires `zustand` version 5.0.0 or higher [packages/zustand/package.json:46-47](). The `@json-render/core` dependency has been consistently updated across versions, as seen in the changelog [packages/zustand/CHANGELOG.md:7-71]().

| Dependency | Purpose |
| :--- | :--- |
| `zustand` | State management engine (v5+ required) [packages/zustand/package.json:46-47](). |
| `@json-render/core` | Provides `StateStore` interface and base types [packages/zustand/package.json:42-44](). |
| `@json-render/react` | Used to provide the store to the component tree via `StateProvider` [apps/web/app/(main)/docs/api/zustand/page.mdx:13-13](). |

Sources: [packages/zustand/package.json:42-53](), [apps/web/app/(main)/docs/api/zustand/page.mdx:10-14](), [packages/zustand/CHANGELOG.md:7-71]()

---

# Page: Jotai Adapter

# Jotai Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/jotai/CHANGELOG.md](packages/jotai/CHANGELOG.md)

</details>



The `@json-render/jotai` package provides a specialized adapter for integrating **Jotai** atom-based state management into the `json-render` ecosystem. It allows developers to use Jotai as the external source of truth for UI state, enabling seamless synchronization between AI-generated interfaces and global application atoms [packages/jotai/CHANGELOG.md:89-91]().

## Overview

By default, `json-render` uses an internal state store. The Jotai adapter implements the `StateStore` interface, allowing the renderer to read from and write to Jotai atoms [packages/jotai/CHANGELOG.md:76-80](). This is particularly useful for "controlled mode," where the UI state must persist or be shared across different parts of a React application outside the immediate `json-render` component tree [packages/jotai/CHANGELOG.md:80-83]().

### Key Features
*   **Atom Integration**: Maps `json-render` state paths to Jotai atom values [packages/jotai/CHANGELOG.md:89-91]().
*   **Controlled Mode**: Provides a single source of truth for the `StateProvider` or `JSONUIProvider` [packages/jotai/CHANGELOG.md:80-83]().
*   **Shared Store Support**: Allows passing an existing Jotai `Store` instance to coordinate state between the AI renderer and standard React components using `useAtom` [packages/jotai/CHANGELOG.md:80-83]().

Sources: [packages/jotai/CHANGELOG.md:76-92]()

## Technical Architecture

The adapter acts as a bridge between the hierarchical JSON pointer-based state used by `json-render` and the atom-based storage of Jotai.

### Data Flow Diagram

This diagram illustrates how a state update initiated by a generated UI component flows through the Jotai adapter into the Jotai Store.

**State Update Flow: Component to Jotai**
```mermaid
graph TD
    subgraph "UI_Space"
        A["Component_Action"] -- "setState('/user/name', 'Alice')" --> B["StateStore_Interface"]
    end

    subgraph "Adapter_Space_(@json-render/jotai)"
        B --> C["jotaiStateStore"]
        C -- "Update_WritableAtom" --> D["Jotai_Store_/_Atoms"]
    end

    subgraph "Reactivity_Loop"
        D -- "Notify_Subscribers" --> E["useStateValue('/user/name')"]
        E --> F["Re-render_Component"]
    end
```
Sources: [packages/jotai/CHANGELOG.md:89-91]()

### Entity Mapping

The following diagram bridges the natural language concepts of state management to the specific code entities found in the `@json-render/jotai` package and its dependencies.

**Code Entity Mapping**
```mermaid
graph LR
    subgraph "Natural_Language"
        State["UI_State_Model"]
        Storage["Atom_Storage"]
        Bridge["Adapter_Factory"]
    end

    subgraph "Code_Entity_Space"
        State --- Pointer["JSON_Pointer_(RFC_6901)"]
        Storage --- Atom["WritableAtom"]
        Bridge --- Factory["jotaiStateStore()"]
        Factory --- Interface["StateStore_(@json-render/core)"]
    end
```
Sources: [packages/jotai/CHANGELOG.md:76-92]()

## Implementation Details

### The `jotaiStateStore` Factory

The primary entry point for this package is the `jotaiStateStore` factory. It creates a `StateStore` instance that communicates with a specific Jotai atom [packages/jotai/CHANGELOG.md:91]().

| Option | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| **`atom`** | `WritableAtom<StateModel, [StateModel], void>` | Yes | A writable atom holding the state model. This serves as the primary data container for the UI state. |
| **`store`** | `Jotai Store` | No | The Jotai store instance. Defaults to a new store created internally. Pass your own to share state with `<Provider>`. |

### Usage Pattern

To use Jotai as the state backend, the store instance created by the adapter must be passed to the `StateProvider` [packages/jotai/CHANGELOG.md:80-83]().

1.  **Define the Atom**: Create a standard Jotai atom (usually a `Record<string, unknown>`) to hold the UI state.
2.  **Initialize Adapter**: Wrap the atom using `jotaiStateStore({ atom: uiAtom })`.
3.  **Inject Store**: Pass the resulting store to the `json-render` provider.

Sources: [packages/jotai/CHANGELOG.md:80-83]()

## Shared Jotai Store

If your application already uses a Jotai `<Provider>` with a custom store instance, you must pass that same instance to `jotaiStateStore`. This ensures that `json-render` internal state updates and your manual `useAtom()` calls stay in sync [packages/jotai/CHANGELOG.md:80-83]().

```typescript
const jStore = createStore();
const uiAtom = atom<Record<string, unknown>>({ count: 0 });
const store = jotaiStateStore({ atom: uiAtom, store: jStore });
```
Sources: [packages/jotai/CHANGELOG.md:80-83]()

## Comparison with Other Adapters

`json-render` provides several adapters for different state management paradigms, all implementing the same `StateStore` interface from `@json-render/core` [packages/jotai/CHANGELOG.md:76-80]().

| Package | Backend | Best For |
| :--- | :--- | :--- |
| `@json-render/jotai` | Jotai Atoms | Atomic, fine-grained state updates [packages/jotai/CHANGELOG.md:91]() |
| `@json-render/zustand` | Zustand Store | Simple, high-performance vanilla store integration [packages/jotai/CHANGELOG.md:90]() |
| `@json-render/redux` | Redux / RTK | Centralized, dispatch-based enterprise state [packages/jotai/CHANGELOG.md:90]() |
| `@json-render/xstate` | XState Store | Finite state machine-backed UI logic |

Sources: [packages/jotai/CHANGELOG.md:76-92]()

---

# Page: XState Adapter

# XState Adapter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/xstate/CHANGELOG.md](packages/xstate/CHANGELOG.md)

</details>



The `@json-render/xstate` package provides an adapter to integrate **XState v5** (specifically `@xstate/store`) with the `json-render` state management system. It allows developers to use an XState store as the source of truth for UI state, data binding, and reactive expressions within a `json-render` application.

## Overview

The primary purpose of this adapter is to map the `StateStore` interface defined in `@json-render/core` to an XState `atom`. This enables features like `$state` expressions, `$bindState` props, and state-driven visibility conditions to be powered by XState's predictable state container.

| Feature | Description |
| :--- | :--- |
| **Compatibility** | Requires `@xstate/store` version 3.0.0 and above. |
| **Interface** | Implements the `StateStore` interface from `@json-render/core`. |
| **Reactivity** | Leverages XState's subscription model to notify `json-render` of state changes. |

Sources: [packages/xstate/CHANGELOG.md:75-80]()

## Implementation

The adapter is centered around a factory function that wraps an XState store.

### Key Entities and Data Flow

The following diagram illustrates how the `@json-render/xstate` adapter bridges the XState state machine/store logic with the `json-render` rendering pipeline.

**XState Adapter Data Flow**
```mermaid
graph TD
    subgraph "XState Space"
        Store["createAtom()"]
        State["StateModel"]
    end

    subgraph "Adapter Layer (@json-render/xstate)"
        XSS["xstateStoreStateStore()"]
        SS_IF["StateStore Interface"]
    end

    subgraph "json-render Core (@json-render/core)"
        Renderer["Renderer / Hooks"]
        Expressions["$state / $bindState"]
        PointerUtils["JSON Pointer Utils"]
    end

    Store -->|"Provides State"| XSS
    XSS -->|"Implements"| SS_IF
    SS_IF -->|"getState()"| Renderer
    SS_IF -->|"subscribe()"| Renderer
    Renderer -->|"setState()"| SS_IF
    SS_IF -->|"Updates Path"| Store
    Store --> State
    State --> Expressions
    Expressions --> PointerUtils
```
Sources: [packages/xstate/CHANGELOG.md:75-80]()

### xstateStoreStateStore

The `xstateStoreStateStore` function is the main entry point. It accepts an object containing an XState `atom` and returns a `StateStore` compatible object.

| Function | Parameter | Description |
| :--- | :--- | :--- |
| `xstateStoreStateStore` | `{ atom: Atom<StateModel> }` | Creates a `StateStore` instance that reads from and writes to the provided XState atom. |

Sources: [packages/xstate/CHANGELOG.md:78-79]()

**Technical Behavior:**
1.  **`getState()`**: When called by the renderer, it retrieves the current snapshot from the XState atom using its internal state accessor.
2.  **`setState(path, value)`**: When a user interacts with a bound component (e.g., an input with `$bindState`), the adapter sends an update to the XState atom to modify the value at the specified JSON pointer path.
3.  **`subscribe(listener)`**: It uses XState's internal subscription mechanism to notify the `json-render` `StateProvider` whenever the atom's state changes, triggering a re-render of affected components.

Sources: [packages/xstate/CHANGELOG.md:75-80]()

## Integration with Renderers

To use the XState adapter, you must provide the created store to the `Renderer` via the `StateProvider`.

### React Integration Example

In a React environment, the adapter is typically initialized once and passed into the `StateProvider`.

```typescript
import { createAtom } from "@xstate/store";
import { xstateStoreStateStore } from "@json-render/xstate";
import { StateProvider, Renderer } from "@json-render/react";

// 1. Create your XState store (atom)
const uiAtom = createAtom({ count: 0 });

// 2. Wrap it in the adapter
const store = xstateStoreStateStore({ atom: uiAtom });

// 3. Provide it to json-render
function App() {
  return (
    <StateProvider store={store}>
      {/* json-render reads/writes go through @xstate/store */}
      <Renderer spec={mySpec} />
    </StateProvider>
  );
}
```
Sources: [packages/xstate/CHANGELOG.md:75-80]()

### Vue Integration Example

For Vue, the adapter is used within the `StateProvider` component. The `@json-render/vue` package provides full feature parity for state management using its own `StateProvider`.

```typescript
import { createAtom } from "@xstate/store";
import { xstateStoreStateStore } from "@json-render/xstate";
import { StateProvider, Renderer } from "@json-render/vue";

const uiAtom = createAtom({ count: 0 });
const store = xstateStoreStateStore({ atom: uiAtom });

// In Vue Template
// <StateProvider :store="store">
//   <Renderer :spec="spec" />
// </StateProvider>
```
Sources: [packages/xstate/CHANGELOG.md:63-80]()

## Comparison with Other Adapters

The XState adapter is part of a broader ecosystem of state management integrations. It specifically targets the `@xstate/store` (v3+) lightweight atom pattern.

| Package | Backend | Best For |
| :--- | :--- | :--- |
| `@json-render/xstate` | XState Store | State machines and logic-heavy UIs using XState v5. |
| `@json-render/redux` | Redux / RTK | Applications using Redux slices and dispatch patterns. |
| `@json-render/zustand` | Zustand | High-performance vanilla stores (Zustand v5+). |
| `@json-render/jotai` | Jotai | Atomic state management with writable atoms. |

Sources: [packages/xstate/CHANGELOG.md:63-80]()

---

# Page: Web Application

# Web Application

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/README.md](apps/web/README.md)
- [apps/web/app/layout.tsx](apps/web/app/layout.tsx)
- [apps/web/lib/jev/README.md](apps/web/lib/jev/README.md)
- [apps/web/lib/jev/compose.test.ts](apps/web/lib/jev/compose.test.ts)
- [apps/web/package.json](apps/web/package.json)
- [pnpm-lock.yaml](pnpm-lock.yaml)

</details>



The `apps/web` application is the primary documentation and demonstration site for **json-render**, hosted at [https://json-render.dev](https://json-render.dev). It serves as both a comprehensive documentation portal and a live interactive playground where users can experiment with AI-generated UI components in real-time. The application showcases the framework's capabilities through working examples, API endpoints for UI generation, and an AI-powered documentation assistant [apps/web/app/layout.tsx:33-34]().

For detailed information about specific subsystems, see:
- [Demo and Playground](#14.1) — Document the `Demo` component, `useUIStream` integration, simulation mode, code export, version history, and YAML/JSON format switching.
- [Documentation System](#14.2) — Document docs navigation structure, `DocsChat` AI assistant, MDX pages, sidebar/mobile nav, and docs architecture.
- [API Routes](#14.3) — Document `/api/generate` and `/api/docs-chat` endpoints, rate limiting, AI streaming, `PLAYGROUND_RULES`, and the experimental Jev composition pipeline.
- [UI Components](#14.4) — Document `Header`, `CodeBlock`, `Code`, `CopyButton`, `Toaster`, OG image generation, and the web app layout.

## Application Architecture

The web application is built with Next.js 16 using the App Router architecture [apps/web/package.json:47](). It integrates the core `@json-render` packages to provide a seamless "Prompt-to-UI" experience.

### System Entry Points and Routing

```mermaid
graph TB
    subgraph "Next.js App Router [apps/web/app]"
        Layout["RootLayout<br/>layout.tsx"]
        
        subgraph "Routes"
            Home["Home Page<br/>(main)/page.tsx"]
            Playground["Playground<br/>playground/page.tsx"]
            Docs["Docs Pages<br/>(main)/docs/**/*.mdx"]
        end
        
        subgraph "API Endpoints"
            GenAPI["POST /api/generate<br/>api/generate/route.ts"]
            ChatAPI["POST /api/docs-chat<br/>api/docs-chat/route.ts"]
        end
    end
    
    subgraph "Core Integration"
        DemoComp["Demo Component<br/>components/demo.tsx"]
        PlaygroundCatalog["playgroundCatalog<br/>lib/render/catalog.ts"]
        PlaygroundRegistry["PlaygroundRenderer<br/>lib/render/renderer.ts"]
    end

    Layout --> Home
    Layout --> Playground
    Layout --> Docs
    
    Home --> DemoComp
    Playground --> DemoComp
    
    DemoComp -- "POST /api/generate" --> GenAPI
    GenAPI -- "uses" --> PlaygroundCatalog
    DemoComp -- "renders via" --> PlaygroundRegistry
```

The root layout sets up global metadata, fonts, theme providers, and integrates analytics and speed insights from Vercel [apps/web/app/layout.tsx:7-12, 119-128](). It also conditionally renders the `DocsChat` component based on user cookies [apps/web/app/layout.tsx:86-91, 125]().

**Sources:** [apps/web/package.json:47](), [apps/web/app/layout.tsx:7-12, 86-91, 119-128]()

## Page Layout and Styling

The web application utilizes a monochrome design system defined via CSS variables and Tailwind CSS 4 [apps/web/package.json:46,66]().

### Theme and Styling Primitives

The application implements a dual-theme (light/dark) system using modern color values for high-fidelity color reproduction. It uses the `Geist` font family for both sans-serif and monospace text [apps/web/app/layout.tsx:17-24](), along with `GeistPixelSquare` for specific elements [apps/web/app/layout.tsx:3]().

| Feature | Implementation |
|---------|----------------|
| **Framework** | Next.js 16 with Turbopack [apps/web/package.json:9,47]() |
| **Styling** | Tailwind CSS 4 + `tw-animate-css` [apps/web/package.json:66,74]() |
| **Code Display** | Shiki highlighter with custom Vercel themes [apps/web/package.json:54]() |
| **Icons** | `lucide-react` [apps/web/package.json:46]() |
| **Notifications** | `sonner` [apps/web/package.json:55]() |

**Sources:** [apps/web/package.json:9, 46-47, 54-55, 66, 74](), [apps/web/app/layout.tsx:3, 17-24]()

## Core Rendering Infrastructure

The playground and demo sections use a specialized catalog and registry to ensure the AI generates components that look good within the web application's specific layout constraints.

### Playground Catalog and Simulation

The `Demo` component manages a sophisticated simulation mode that visualizes how the framework handles streaming JSON patches. The playground also supports an experimental Jev composition mode, which uses `experimental_composeSpec` and `experimental_createEvaluator` from `@json-render/core` to compose UI trees from a set of predefined candidates [apps/web/README.md:20-21](). This mode is detailed in [apps/web/lib/jev/README.md]().

### Data Binding and State

```mermaid
graph LR
    subgraph "Natural Language Space"
        UserPrompt["'Show a team performance dashboard'"]
        JevPrompt["'Create account preferences with a name field and Save button'"]
    end

    subgraph "Code Entity Space"
        Catalog["playgroundCatalog<br/>lib/render/catalog.ts"]
        Demo["Demo Component<br/>components/demo.tsx"]
        UIStream["useUIStream<br/>@json-render/react"]
        Registry["PlaygroundRenderer<br/>lib/render/renderer.ts"]
        Codegen["collectUsedComponents<br/>@json-render/codegen"]
        JevComposer["experimental_composeSpec<br/>@json-render/core"]
        JevEvaluator["experimental_createEvaluator<br/>@json-render/core"]
        JevCandidates["grammar.ts<br/>lib/jev/grammar.ts"]
    end

    UserPrompt --> Demo
    Demo -- "invokes" --> UIStream
    UIStream -- "constrained by" --> Catalog
    Demo -- "renders via" --> Registry
    Demo -- "exports via" --> Codegen

    JevPrompt --> Demo
    Demo -- "invokes (Jev mode)" --> JevComposer
    JevComposer -- "uses" --> JevEvaluator
    JevComposer -- "constrained by" --> Catalog
    JevComposer -- "selects from" --> JevCandidates
    JevComposer -- "streams spec to" --> Demo
```

**Sources:** [apps/web/README.md:20-21](), [apps/web/lib/jev/README.md]()

## Shared UI Components

The web app provides several internal components to support documentation and code visualization:

*   **CodeBlock:** A client-side Shiki highlighter that supports `json`, `tsx`, `typescript`, and `yaml`.
*   **Code:** An asynchronous server-side highlighter for MDX and static pages.
*   **CopyButton:** A utility for copying code snippets to the clipboard.
*   **Toaster:** Provides toast notifications using `sonner` [apps/web/package.json:55]().

For details on these elements, see [UI Components](#14.4).

**Sources:** [apps/web/package.json:55]()

---

# Page: Demo and Playground

# Demo and Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/generation-modes-diagram.tsx](apps/web/components/generation-modes-diagram.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [examples/chat/lib/agent.ts](examples/chat/lib/agent.ts)
- [examples/svelte-chat/src/lib/agent.ts](examples/svelte-chat/src/lib/agent.ts)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)

</details>



The Demo and Playground is the primary interactive component of the web application that demonstrates `json-render`'s capabilities. It provides both a simulated progressive UI generation experience and an interactive mode where users can generate UIs from natural language prompts. The component orchestrates the entire flow from prompt input to live UI preview, code visualization, and export.

For information about the API endpoints that power the demo, see [14.3 API Routes](). For details about the rendering system, see [5.1 defineRegistry and Renderer]().

---

## Component Architecture

The Demo component integrates multiple subsystems to provide a complete playground experience. The application uses a `Playground` component for the main route [apps/web/components/playground.tsx:3-3]() and a `Demo` component for embedded or landing page contexts [apps/web/components/demo.tsx:228-231]().

### System Mapping: UI to Code Entities

The following diagram maps high-level playground features to the specific code entities that implement them in the web application.

```mermaid
graph TB
    subgraph "UI Component Layer"
        Playground["Playground Component<br/>(apps/web/components/playground.tsx)"]
        DemoComp["Demo Component<br/>(apps/web/components/demo.tsx)"]
        CodeView["CodeBlock / Code<br/>(apps/web/components/code-block.tsx)"]
    end

    subgraph "Logic & Hooks"
        PStream["usePlaygroundStream<br/>(apps/web/lib/use-playground-stream.ts)"]
        UIStream["useUIStream<br/>(@json-render/react)"]
        CodeGen["serializeProps / collectUsedComponents<br/>(@json-render/codegen)"]
    end

    subgraph "Registry & Catalog"
        PRenderer["PlaygroundRenderer<br/>(apps/web/lib/render/renderer.tsx)"]
        PCatalog["playgroundCatalog<br/>(apps/web/lib/render/catalog.ts)"]
        Registry["registry / executeAction<br/>(apps/web/lib/render/registry.tsx)"]
    end

    Playground --> PStream
    DemoComp --> UIStream
    Playground --> PRenderer
    DemoComp --> PRenderer
    PRenderer --> Registry
    Playground --> PCatalog
    CodeView --> CodeGen
```

Sources: [apps/web/components/playground.tsx:1-31](), [apps/web/components/demo.tsx:1-20](), [apps/web/components/playground.tsx:27-29](), [apps/web/components/demo.tsx:17-18]()

---

## Simulation Mode

The simulation mode in `Demo` provides a visual demonstration of progressive UI generation without requiring API calls. It automatically types a prompt and streams pre-defined JSON patches to build a dashboard.

### Simulation Stages

The simulation progresses through five stages defined in `SIMULATION_STAGES` [apps/web/components/demo.tsx:68-155](), each adding an element to the UI via JSON Patch operations:

| Stage | Element Added | Operation (Simplified) |
|-------|--------------|-----------|
| 0 | Card container | `{"op":"add","path":"/root","value":"card"}` |
| 1 | Metric (Revenue) | Adds `Metric` component with sample data |
| 2 | LineGraph | Adds `LineGraph` using `$state` binding to `/chartData` |
| 3 | Separator & Progress | Adds `Separator` and `Progress` for "Deals Closed" |
| 4 | Second Progress | Adds `Progress` for "Retention" |

**Implementation Details:**

The simulation logic in `apps/web/components/demo.tsx` handles the transition from a "typing" phase to a "streaming" phase. The typing effect is driven by a `useEffect` interval that increments a character counter for the `SIMULATION_PROMPT` [apps/web/components/demo.tsx:21-21]().

The streaming simulation advances through the `SIMULATION_STAGES` array [apps/web/components/demo.tsx:68-155]() using a timer that updates the `simulationTree` and `streamLines` buffer.

Sources: [apps/web/components/demo.tsx:21-156](), [apps/web/components/demo.tsx:223-235]()

---

## Interactive Mode and Playground

The `Playground` component provides a more robust environment than the basic `Demo`, supporting multiple versions of generated specs and format switching.

### Versioning and Multi-format Support

The playground tracks a history of generations using a `Version` interface [apps/web/components/playground.tsx:51-62](). It supports switching between `jsonl` and `yaml` stream formats [apps/web/components/playground.tsx:182-196]() and different edit modes such as `patch`, `merge`, and `diff` [apps/web/components/playground.tsx:198-204]().

### Generation Flow

The generation is managed by `usePlaygroundStream`, which communicates with the `/api/generate` endpoint [apps/web/app/api/generate/route.ts:71-156](). The endpoint applies `PLAYGROUND_RULES` [apps/web/app/api/generate/route.ts:17-28]() to ensure the AI generates specs compatible with the playground container.

```mermaid
sequenceDiagram
    participant User
    participant Playground["Playground Component<br/>(apps/web/components/playground.tsx)"]
    participant usePlaygroundStream["usePlaygroundStream<br/>(apps/web/lib/use-playground-stream.ts)"]
    participant API as "/api/generate<br/>(apps/web/app/api/generate/route.ts)"
    
    User->>Playground: Input Prompt
    Playground->>usePlaygroundStream: send(prompt, options)
    usePlaygroundStream->>API: POST (format, editModes, previousSpec)
    
    Note over API: Applies PLAYGROUND_RULES (apps/web/app/api/generate/route.ts:17-28)
    
    loop Streaming Patches
        API-->>usePlaygroundStream: Streamed Chunk (JSONL/YAML)
        usePlaygroundStream-->>Playground: Update apiSpec
        Playground-->>User: Update Preview
    end
    
    API-->>usePlaygroundStream: Stream End (__meta: usage)
    usePlaygroundStream-->>Playground: Finalize Version
```

Sources: [apps/web/components/playground.tsx:201-225](), [apps/web/components/playground.tsx:182-204](), [apps/web/app/api/generate/route.ts:17-28](), [apps/web/app/api/generate/route.ts:71-156]()

---

## Tab System and Visualization

The playground provides multiple views of the generated specification to aid debugging and development.

### Specification Views

1.  **Spec Tab**: Displays the raw, flat `Spec` object (the "wire format").
2.  **Nested Tab**: Uses `specToNested()` to transform the flat elements dictionary into a hierarchical tree structure [apps/web/components/demo.tsx:171-219]().
3.  **Stream Tab**: Shows the raw JSONL or YAML patch lines received during the stream [apps/web/components/playground.tsx:39-48]().
4.  **Catalog Tab**: Displays available components and actions defined in `playgroundCatalog` [apps/web/components/demo.tsx:18-18]().
5.  **Visual Tab**: Provides a GUI for editing the JSON spec directly using `@visual-json/react` [apps/web/components/playground.tsx:33-35]().

### Spec Transformation Logic

The `specToNested` function recursively resolves element keys into inline objects for human readability [apps/web/components/demo.tsx:171-219](). This is used in both the `Demo` and `Playground` components to make the flat dictionary format of the `Spec` easier to inspect.

Sources: [apps/web/components/playground.tsx:33-48](), [apps/web/components/demo.tsx:171-219](), [apps/web/components/playground.tsx:33-35](), [apps/web/components/demo.tsx:18-18]()

---

## Code Export System

The playground can generate a complete, standalone Next.js project from the current spec.

### Project Generation Logic

The export process utilizes `@json-render/codegen` to transform the dynamic spec into static React code:

1.  **Component Discovery**: `collectUsedComponents(spec)` identifies all unique component types used in the UI tree [apps/web/components/demo.tsx:12-12]().
2.  **Prop Serialization**: `serializeProps(props)` handles the conversion of JSON props into JSX attribute syntax [apps/web/components/demo.tsx:12-12]().

### Exported File Structure

The system generates a virtual file system (often viewed in the Export Modal) containing:
- `package.json`: Includes necessary dependencies for the UI.
- `app/page.tsx`: The main entry point containing the generated JSX.
- `components/ui/*.tsx`: Standalone implementations of the components used in the spec.

Sources: [apps/web/components/demo.tsx:12-12](), [apps/web/components/playground.tsx:6-6]()

---

## Rendering and Registry

The playground uses a custom registry specifically designed for the web environment, implementing components from the `playgroundCatalog`.

### Component Implementation

The registry is utilized via `PlaygroundRenderer` [apps/web/components/demo.tsx:17-17](). It maps catalog definitions to React components. The system supports:
- **Layout Components**: Card, Stack, Grid, Tabs.
- **Data Display**: Table, Heading, Text, Icon, Metric, LineGraph.
- **Form Elements**: Button, Input, Textarea, Checkbox.

### Prop Resolution and Binding

Components within the registry resolve dynamic expressions such as `$state`, `$item`, and `$bindState`. In the `Demo` simulation, the `LineGraph` uses a `$state` binding to access the `chartData` path [apps/web/components/demo.tsx:51-54]().

Sources: [apps/web/components/demo.tsx:17-18](), [apps/web/components/demo.tsx:51-54](), [apps/web/components/playground.tsx:35-36]()

---

## UI Utilities

The playground experience is enhanced by several shared UI components:

-   **CopyButton**: A reusable button that uses the Clipboard API and provides visual feedback [apps/web/components/copy-button.tsx]().
-   **Toaster**: Integration with `sonner` for displaying generation errors or success messages [apps/web/components/ui/sonner.tsx]().
-   **Resizable Panels**: Uses `ResizablePanelGroup` to allow users to adjust the ratio between code views and the live preview [apps/web/components/ui/resizable.tsx]().
-   **CodeBlock**: Uses Shiki for syntax highlighting of generated JSON and YAML specs [apps/web/components/code-block.tsx]().

Sources: [apps/web/components/playground.tsx:18-21](), [apps/web/components/demo.tsx:13-16](), [apps/web/components/code-block.tsx](), [apps/web/components/copy-button.tsx]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/components/code-tabs.tsx](apps/web/components/code-tabs.tsx)
- [apps/web/components/docs-chat.tsx](apps/web/components/docs-chat.tsx)
- [apps/web/components/docs-mobile-nav.tsx](apps/web/components/docs-mobile-nav.tsx)
- [apps/web/components/docs-sidebar.tsx](apps/web/components/docs-sidebar.tsx)
- [apps/web/components/package-install.tsx](apps/web/components/package-install.tsx)
- [apps/web/components/ui/sheet.tsx](apps/web/components/ui/sheet.tsx)
- [apps/web/content/docs/changelog.mdx](apps/web/content/docs/changelog.mdx)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [apps/web/lib/rate-limit.ts](apps/web/lib/rate-limit.ts)
- [apps/web/next.config.js](apps/web/next.config.js)
- [apps/web/tests/fixtures/docs-baseline.json](apps/web/tests/fixtures/docs-baseline.json)
- [examples/chat/lib/render/catalog.ts](examples/chat/lib/render/catalog.ts)
- [examples/chat/lib/render/registry.tsx](examples/chat/lib/render/registry.tsx)

</details>



## Purpose and Scope

This page documents the documentation infrastructure for the `json-render` web application located at `apps/web`, encompassing MDX-based content pages, the navigation structure, the AI-powered `DocsChat` assistant, and the overall documentation architecture. The system provides a seamless transition between reading static documentation and interacting with an AI agent (`DocsChat`) that has full context of the codebase and its usage patterns via tool-based file access.

The documentation system consists of:
- **MDX documentation pages** with server-side routing and centralized metadata [apps/web/next.config.js:2-9]().
- **Navigation Registry** for desktop sidebar (`DocsSidebar`) and mobile sheet views (`DocsMobileNav`) [apps/web/components/docs-sidebar.tsx:8](), [apps/web/components/docs-mobile-nav.tsx:15]().
- **DocsChat AI assistant** for interactive documentation exploration via a virtual filesystem and `createBashTool` [apps/web/app/api/docs-chat/route.ts:84]().
- **AI Agent Skills** which provide specialized instructions for coding agents to implement `json-render` packages [README.md:1-150]().

Sources: [apps/web/next.config.js:1-49](), [apps/web/components/docs-sidebar.tsx:1-63](), [apps/web/components/docs-mobile-nav.tsx:1-85](), [apps/web/app/api/docs-chat/route.ts:1-106]().

---

## Navigation and Page Structure

The documentation site uses a centralized navigation configuration to ensure consistency across the sidebar, mobile navigation, and the AI assistant's search index.

### Navigation Configuration
The `docsNavigation` constant in `apps/web/lib/docs-navigation.ts` is the single source of truth for the documentation hierarchy. It categorizes pages into sections such as "Getting Started", "Core", "Rendering", and "API Reference" [apps/web/lib/docs-navigation.ts:12-119](). The `allDocsPages` helper flattens these sections to build lookup maps [apps/web/lib/docs-navigation.ts:122-124]().

### Mobile and Sidebar Components
- **`DocsSidebar`**: A client component (`apps/web/components/docs-sidebar.tsx`) that renders the nested list of links. It uses `usePathname` to highlight the active route [apps/web/components/docs-sidebar.tsx:8-63]().
- **`DocsMobileNav`**: Renders a sticky trigger at the top of the viewport on small screens (`apps/web/components/docs-mobile-nav.tsx`). When tapped, it opens a `Sheet` (Radix UI Dialog) containing the table of contents [apps/web/components/docs-mobile-nav.tsx:25-85](). It uses `allDocsPages` to identify the current page title based on the URL pathname [apps/web/components/docs-mobile-nav.tsx:19-22]().

### Page Title Registry
The `PAGE_TITLES` map in `apps/web/lib/page-titles.ts` associates URL slugs with display titles [apps/web/lib/page-titles.ts:8-76](). The `getPageTitle` function queries this map for metadata exports and social preview cards [apps/web/lib/page-titles.ts:82-84]().

Sources: [apps/web/lib/docs-navigation.ts:1-124](), [apps/web/lib/page-titles.ts:1-84](), [apps/web/components/docs-mobile-nav.tsx:1-85](), [apps/web/components/docs-sidebar.tsx:1-63]().

---

## MDX Documentation Architecture

Documentation content is authored in MDX and follows the Next.js App Router structure within `apps/web/app/(main)/docs/`.

### Multi-Platform Coverage
The documentation covers the framework's modular ecosystem, ranging from core logic to platform-specific renderers [README.md:127-150]().

| Package | Purpose | Target |
| :--- | :--- | :--- |
| `@json-render/core` | Schemas, catalogs, AI prompts, dynamic props, SpecStream utilities | Platform-agnostic [README.md:131]() |
| `@json-render/react` | React renderer, contexts, hooks | Web [README.md:132]() |
| `@json-render/shadcn` | 36 pre-built shadcn/ui components (Radix UI + Tailwind CSS) | Web (Tailwind/Radix) [README.md:136]() |
| `@json-render/next` | Next.js renderer — JSON becomes full apps with routes, layouts, SSR | Full SSR Apps [README.md:140]() |
| `@json-render/tanstack-start` | TanStack Start renderer — full apps with routes, layouts, SSR, and head metadata | Full SSR Apps [README.md:141]() |
| `@json-render/react-native` | React Native renderer with standard mobile components | iOS/Android [README.md:139]() |
| `@json-render/ink` | Ink terminal renderer with built-in components for interactive TUIs. | CLI [README.md:145]() |
| `@json-render/react-three-fiber`| React Three Fiber renderer for 3D scenes (20 built-in components, including GaussianSplat) | WebGL [README.md:138]() |

Sources: [README.md:1-150](), [apps/web/next.config.js:1-49]().

---

## DocsChat AI Assistant

The `DocsChat` system allows users to query the documentation using a Retrieval-Augmented Generation (RAG) pattern where the AI model (`anthropic/claude-haiku-4.5`) has direct access to documentation files via virtual tools [apps/web/app/api/docs-chat/route.ts:10-89]().

### Architecture: Natural Language to Documentation Context

The following diagram illustrates how the `DocsChat` component bridges user natural language queries to the underlying MDX content using `createBashTool` and the Vercel AI SDK `streamText` function.

Title: "DocsChat Natural Language to Code Entity Architecture"
```mermaid
graph TD
    subgraph "ClientSpace_Browser"
        User["UserQuery"]
        UI["DocsChatComponent apps/web/components/docs-chat.tsx"]
        UseChat["useChatHook ai-sdk/react"]
    end

    subgraph "APISpace_NextjsRoute"
        Route["POSTHandler apps/web/app/api/docs-chat/route.ts"]
        LoadDocs["loadDocsFiles()"]
        VFS["VirtualFileSystem Record<string, string>"]
        BashTool["createBashTool({files}) bash-tool"]
    end

    subgraph "LLMSpace_Anthropic"
        Claude["ModelAnthropicHaiku anthropic/claude-haiku-4.5"]
        ReadTool["ToolReadFile readFile"]
        ListTool["ToolBash bash ls/grep"]
    end

    User -->|"Input"| UI
    UI -->|"sendMessage()"| UseChat
    UseChat -->|"UIMessageStream"| Route
    Route --> LoadDocs
    LoadDocs -->|"loadAllDocsSources()"| VFS
    VFS --> BashTool
    BashTool -->|"InjectTools"| Claude
    Claude -->|"ToolCall readFile('/docs/catalog.md')"| BashTool
    BashTool -->|"ReturnContent"| Claude
    Claude -->|"StreamText"| UseChat
    UseChat -->|"RenderMarkdown"| UI
```
Sources: [apps/web/app/api/docs-chat/route.ts:33-106](), [apps/web/components/docs-chat.tsx:148-152]().

### Implementation Details

**1. Virtual Filesystem (VFS) Generation**
The `loadDocsFiles` function iterates through `loadAllDocsSources()`, maps each page to its markdown content, and constructs a virtual file dictionary (e.g., `/docs/index.md`, `/docs/catalog.md`) passed into the sandbox tool [apps/web/app/api/docs-chat/route.ts:33-41]().

**2. Tool-Enabled LLM**
The API route utilizes `createBashTool` to expose `bash` and `readFile` capabilities to the model [apps/web/app/api/docs-chat/route.ts:86-90]().
- **`bash` tool**: Enables `ls` and `grep` operations over `/workspace/docs/` [apps/web/app/api/docs-chat/route.ts:24]().
- **`readFile` tool**: Enables reading specific markdown files when requested [apps/web/app/api/docs-chat/route.ts:25]().

**3. Client-Side Experience and Tool Display**
The `DocsChat` component manages open state, persistence in cookies, and renders running tool states via `ToolCallDisplay`, showing users live feedback such as `Reading /docs/streaming` [apps/web/components/docs-chat.tsx:52-118]().

**4. Rate Limiting**
Rate limiting is enforced via `minuteRateLimit` and `dailyRateLimit` backed by Upstash Redis (`KV_REST_API_URL`), returning HTTP 429 when limits are exceeded [apps/web/app/api/docs-chat/route.ts:63-82](), [apps/web/lib/rate-limit.ts:8-56]().

Sources: [apps/web/app/api/docs-chat/route.ts:1-106](), [apps/web/components/docs-chat.tsx:1-212](), [apps/web/lib/rate-limit.ts:1-57]().

---

## AI Agent Skills System

The documentation system includes agent skills that teach external coding agents (Cursor, Claude Code) how to correctly consume `json-render` packages.

### Skill Distribution and Architecture

Title: "Agent Skills to Codebase Entities Mapping"
```mermaid
graph LR
    subgraph "External_AI_Agents"
        Cursor["CursorAgent"]
        ClaudeCode["ClaudeCodeAgent"]
    end

    subgraph "Skill_Definitions_Files"
        CoreSkill["skills/core/SKILL.md"]
        ReactSkill["skills/react/SKILL.md"]
        ShadcnSkill["skills/shadcn/SKILL.md"]
        TanstackStartSkill["skills/tanstack-start/SKILL.md"]
    end

    subgraph "Codebase_Entities"
        DC["defineCatalog()"]
        DR["defineRegistry()"]
        SCS["@json-render/shadcn"]
        TSA["@json-render/tanstack-start"]
    end

    Cursor --> CoreSkill
    ClaudeCode --> ReactSkill
    
    CoreSkill -.->|"Instructs"| DC
    ReactSkill -.->|"Instructs"| DR
    ShadcnSkill -.->|"Instructs"| SCS
    TanstackStartSkill -.->|"Instructs"| TSA
```
Sources: [README.md:1-150](), [apps/web/app/api/docs-chat/route.ts:17]().

### Available Skills
Skills can be installed using `npx skills add vercel-labs/json-render --skill <name>` [apps/web/app/api/docs-chat/route.ts:17](). Key skills include:
- **`core`**: Teaches foundational primitives like `defineCatalog`, `defineSchema`, and prompt builders [apps/web/app/api/docs-chat/route.ts:17]().
- **`react`**: Teaches React renderer usage and component binding hooks [apps/web/app/api/docs-chat/route.ts:17]().
- **`tanstack-start`**: Guides agents in building full-stack SSR apps with routing and metadata [apps/web/app/api/docs-chat/route.ts:17]().
- **`shadcn`**: Instructs on configuring the 36 pre-built shadcn/ui components [apps/web/app/api/docs-chat/route.ts:17]().
- **State Adapters**: Covers `redux`, `zustand`, `jotai`, and `xstate` store integrations [apps/web/app/api/docs-chat/route.ts:17]().

Sources: [README.md:1-150](), [apps/web/app/api/docs-chat/route.ts:12-31]().

---

# Page: API Routes

# API Routes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/README.md](apps/web/README.md)
- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/api/mcp/route.ts](apps/web/app/api/mcp/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [apps/web/lib/jev/README.md](apps/web/lib/jev/README.md)
- [apps/web/lib/jev/compose.test.ts](apps/web/lib/jev/compose.test.ts)
- [apps/web/scripts/test-routes.mjs](apps/web/scripts/test-routes.mjs)
- [apps/web/source.config.ts](apps/web/source.config.ts)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)

</details>



## Purpose and Scope

This page documents the API routes in the `apps/web` application and the `examples/dashboard` project that power AI-driven UI generation and documentation assistance. It covers the `/api/generate` and `/api/docs-chat` endpoints, detailing their implementation of streaming AI responses, rate limiting via Upstash Redis (Vercel KV), and the integration of system prompts and RAG (Retrieval-Augmented Generation) context.

---

## Overview

The web application exposes two primary endpoints for AI interaction. Both utilize the Vercel AI SDK for streaming and implement guardrails through custom rules and rate limits.

| Route | Purpose | Method | Features |
|-------|---------|--------|----------|
| `/api/generate` | AI-powered UI generation | POST | Rate limiting, YAML/JSON support, Multi-turn edits, Usage metadata, Experimental Jev composition |
| `/api/docs-chat` | Documentation assistant | POST | RAG-based chat, tool calling (`readFile`, `bash`), persistent history |

**Sources:** [apps/web/app/api/generate/route.ts:70-152](), [apps/web/lib/rate-limit.ts:28-57]()

---

## Request Flow Architecture

The following diagram illustrates the flow from a user prompt to a rendered UI component or a documentation answer, bridging the "Natural Language Space" to the "Code Entity Space".

### UI Generation Flow

```mermaid
graph TD
    User["User Prompt"]
    
    subgraph "Next.js Route Handler"
        POST["POST /api/generate"]
        RateLimit["minuteRateLimit / dailyRateLimit"]
        JevCheck{"model === 'typesafe-ai/jev'?"}
        CreateCompResp["createCompositionResponse()"]
        GetSys["getSystemPrompt()"]
        BuildUser["buildUserPrompt() / buildYamlUserPrompt()"]
    end

    subgraph "Core Logic Entities"
        PlaygroundCatalog["playgroundCatalog (Catalog)"]
        YamlPrompt["yamlPrompt()"]
        CoreBuild["buildUserPrompt (Utility)"]
        EditBuild["buildEditUserPrompt (Utility)"]
    end

    subgraph "AI SDK & Provider"
        StreamText["streamText (Vercel AI SDK)"]
        Model["AI_GATEWAY_MODEL"]
    end

    User --> POST
    POST --> RateLimit
    RateLimit -->|"Success"| JevCheck
    RateLimit -->|"Exceeded"| Error["429 Response"]
    
    JevCheck -->|"Yes"| CreateCompResp
    JevCheck -->|"No"| GetSys
    
    GetSys -->|"isYaml=false"| PlaygroundCatalog
    GetSys -->|"isYaml=true"| YamlPrompt
    
    POST --> BuildUser
    BuildUser --> CoreBuild
    BuildUser --> EditBuild
    
    PlaygroundCatalog --> StreamText
    YamlPrompt --> StreamText
    CoreBuild --> StreamText
    EditBuild --> StreamText
    
    StreamText --> Model
    Model -->|"Text Stream"| POST
    CreateCompResp -->|"Composition Stream"| POST
    POST -->|"ReadableStream"| Client["useUIStream / useChatUI"]
```

**Sources:** [apps/web/app/api/generate/route.ts:32-44](), [apps/web/app/api/generate/route.ts:98-121](), [apps/web/lib/rate-limit.ts:28-57](), [apps/web/app/api/generate/route.ts:97-98]()

---

## /api/generate Endpoint

### Route Configuration

The route is configured for a 60-second timeout to accommodate LLM generation latencies.

[apps/web/app/api/generate/route.ts:15-15]()

```typescript
export const maxDuration = 60;
```

### Rate Limiting Implementation

The API uses `@upstash/ratelimit` with Vercel KV (Redis) to prevent abuse. It implements two tiers of limits:
1.  **Minute Limit**: Sliding window (default 10 req/min). [apps/web/lib/rate-limit.ts:28-41]()
2.  **Daily Limit**: Fixed window (default 100 req/day). [apps/web/lib/rate-limit.ts:44-57]()

If Redis environment variables (`KV_REST_API_URL`, `KV_REST_API_TOKEN`) are missing, the system falls back to a `noopRateLimiter` that always returns `success: true`. [apps/web/lib/rate-limit.ts:5-22]()

**Sources:** [apps/web/lib/rate-limit.ts:5-22](), [apps/web/app/api/generate/route.ts:74-93]()

### Prompt Construction and PLAYGROUND_RULES

The endpoint dynamically builds prompts based on the requested format (`json` vs `yaml`) and the presence of a `previousSpec` for multi-turn editing.

#### Playground Guardrails
The `PLAYGROUND_RULES` array defines strict constraints for the LLM to ensure generated UIs fit the web demo's container and design system. Key rules include:
*   **No Viewport Heights**: `NEVER use viewport height classes (min-h-screen, h-screen) - the UI renders inside a fixed-size container.` [apps/web/app/api/generate/route.ts:17-17]()
*   **Icon Usage**: `NEVER use emoji characters. Use the Icon component with Lucide icon names instead.` [apps/web/app/api/generate/route.ts:24-24]()
*   **Table Requirement**: `For any tabular or list data... ALWAYS use the Table component.` [apps/web/app/api/generate/route.ts:26-26]()
*   **Data Quality**: `Use realistic, professional sample data. Include 3-5 items with varied content.` [apps/web/app/api/generate/route.ts:22-22]()

#### System Prompt
The system prompt is derived from the `playgroundCatalog`. It includes these rules to enforce specific UI constraints.
[apps/web/app/api/generate/route.ts:32-44]()

#### User Prompt (YAML vs JSON)
- **YAML Mode**: Uses `buildEditUserPrompt` if a `previousSpec` exists, supporting `merge` edit modes. [apps/web/app/api/generate/route.ts:51-60]()
- **JSON Mode**: Uses the standard `buildUserPrompt` from `@json-render/core`. [apps/web/app/api/generate/route.ts:101-106]()

**Sources:** [apps/web/app/api/generate/route.ts:16-27](), [apps/web/app/api/generate/route.ts:98-106]()

### Experimental Jev Composition Pipeline

The `/api/generate` endpoint includes an experimental integration with the Jev composition pipeline. If the `model` parameter in the request is `typesafe-ai/jev`, the request is routed to `createCompositionResponse`.
[apps/web/app/api/generate/route.ts:97-98]()

This pipeline uses `experimental_composeSpec` and `experimental_createEvaluator` from `@json-render/core` to generate UI by composing and editing elements from a predefined set of candidates, rather than free-form text generation.
[apps/web/README.md:20-21]()

#### Jev Workflow
1.  **Candidate Definition**: The system provides atomic element candidates (component names, props, state bindings, actions). [apps/web/lib/jev/README.md:35-41]()
2.  **Evaluation**: Jev, a decision model from TypeSafe AI, selects which candidates to include, their order, and placement. [apps/web/lib/jev/README.md:21-25]()
3.  **Batched Composition**: New UI trees are composed in batches, first selecting root and independent components, then arranging them. This minimizes network round trips. [apps/web/lib/jev/README.md:22-26]()
4.  **Sequential Edits**: For follow-up requests, Jev uses a sequential edit protocol (add, replace, remove, move/reorder) on the `initialSpec`. [apps/web/lib/jev/README.md:26-27]()

#### Environment Variable
The Jev pipeline requires a dedicated API key: `JEV_AI_GATEWAY_API_KEY`.
[apps/web/README.md:7-7]()

**Sources:** [apps/web/app/api/generate/route.ts:97-98](), [apps/web/README.md:20-21](), [apps/web/lib/jev/README.md:1-63]()

---

## /api/docs-chat Endpoint

The `/api/docs-chat` endpoint powers the RAG-based documentation assistant.

### Documentation Assistant Architecture

```mermaid
graph LR
    Client["DocsChat (Component)"]
    Transport["DefaultChatTransport (AI SDK)"]
    Route["/api/docs-chat (Route)"]
    
    subgraph "Tools (Code Entities)"
        ReadFile["readFile (Tool)"]
        Bash["bash (Tool)"]
    end

    Client --> Transport
    Transport --> Route
    Route --> ReadFile
    Route --> Bash
    ReadFile --> MDX["Docs MDX Files"]
    MDX --> Route
    Route --> Client
```

### Features
*   **Tool Calling**: The assistant can use `readFile` to fetch content from the `/docs` directory and `bash` for technical queries.
*   **Persistence**: Messages are persisted locally.
*   **Contextual Links**: Tool outputs like `readFile` results are parsed to provide direct links to relevant documentation pages.

**Sources:** [apps/web/source.config.ts:1-23]()

---

## AI Streaming and Metadata

The generation endpoint uses the Vercel AI SDK `streamText` function. It manually constructs a `ReadableStream` to append token usage metadata at the end of the text stream.

### Metadata Payload
The metadata is appended as a JSON string on a new line once the stream finishes:
[apps/web/app/api/generate/route.ts:133-145]()
```json
{
  "__meta": "usage",
  "promptTokens": 120,
  "completionTokens": 450,
  "totalTokens": 570,
  "cachedTokens": 0,
  "cacheWriteTokens": 0
}
```

**Sources:** [apps/web/app/api/generate/route.ts:126-147]()

---

## Environment Variables

The system relies on several environment variables for AI model selection and rate limiting configuration.

| Variable | Description | Default |
|----------|-------------|---------|
| `AI_GATEWAY_MODEL` | The LLM model ID to use for generation | `anthropic/claude-haiku-4.5` |
| `AI_GATEWAY_API_KEY` | API key for the Vercel AI Gateway (for default model) | - |
| `JEV_AI_GATEWAY_API_KEY` | Dedicated API key for the experimental Jev playground option | - |
| `KV_REST_API_URL` | Upstash Redis URL for rate limiting | - |
| `KV_REST_API_TOKEN` | Upstash Redis Token for rate limiting | - |
| `RATE_LIMIT_PER_MINUTE` | Max requests per minute per IP | `10` |
| `RATE_LIMIT_PER_DAY` | Max requests per day per IP | `100` |

**Sources:** [apps/web/README.md:1-40](), [apps/web/lib/rate-limit.ts:1-57]()

---

# Page: UI Components

# UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/(main)/layout.tsx](apps/web/app/(main)/layout.tsx)
- [apps/web/app/(main)/page.tsx](apps/web/app/(main)/page.tsx)
- [apps/web/app/globals.css](apps/web/app/globals.css)
- [apps/web/app/og/og-image.tsx](apps/web/app/og/og-image.tsx)
- [apps/web/app/og/route.tsx](apps/web/app/og/route.tsx)
- [apps/web/components/code-block.tsx](apps/web/components/code-block.tsx)
- [apps/web/components/code.tsx](apps/web/components/code.tsx)
- [apps/web/components/copy-button.tsx](apps/web/components/copy-button.tsx)
- [apps/web/components/header.tsx](apps/web/components/header.tsx)
- [apps/web/components/ui/sonner.tsx](apps/web/components/ui/sonner.tsx)
- [apps/web/lib/github.ts](apps/web/lib/github.ts)
- [apps/web/public/Geist-Regular.ttf](apps/web/public/Geist-Regular.ttf)
- [apps/web/public/GeistPixel-Square.ttf](apps/web/public/GeistPixel-Square.ttf)

</details>



This document covers the reusable UI components used throughout the `apps/web` application. These include navigation, code display, theming, toast notifications, and the integration of metadata systems like OG image generation and GitHub statistics.

## Component Ecosystem

The web application uses a collection of UI components built with React, Radix UI primitives, and Tailwind CSS. Components fall into several categories: layout/navigation (`Header`), code display (`CodeBlock`, `Code`, `CopyButton`), user feedback (`Toaster`), and low-level UI primitives (`Sheet`).

### Component Relationships

The following diagram maps natural language component roles to their corresponding code entities and file paths.

**Natural Language to Code Entity Space: Component Mapping**
```mermaid
graph TB
    subgraph "Layout & Navigation"
        Header["Header Component<br/>(header.tsx)"]
        GitHubLink["GitHubLink<br/>(header.tsx)"]
        Search["Search Utility<br/>(search.tsx)"]
    end
    
    subgraph "Code Display"
        CodeBlock["CodeBlock<br/>(code-block.tsx)<br/>Client component"]
        Code["Code<br/>(code.tsx)<br/>Server component"]
        CopyButton["CopyButton<br/>(copy-button.tsx)"]
        ExpandableCode["ExpandableCode<br/>(expandable-code.tsx)"]
    end
    
    subgraph "Feedback Systems"
        Toaster["Toaster<br/>(ui/sonner.tsx)<br/>Toast notifications"]
    end
    
    subgraph "UI Primitives"
        Sheet["Sheet Components<br/>(ui/sheet.tsx)<br/>Radix Dialog wrapper"]
    end
    
    subgraph "Styling System"
        GlobalCSS["globals.css<br/>Theme variables<br/>OKLCH colors"]
        ThemeToggle["ThemeToggle<br/>(theme-toggle.tsx)"]
    end
    
    Header --> ThemeToggle
    Header --> Search
    Header --> GitHubLink
    Header --> GlobalCSS
    
    CodeBlock --> CopyButton
    Code --> CopyButton
    Code --> ExpandableCode
    Code --> GlobalCSS
    CodeBlock --> GlobalCSS
    
    Toaster --> GlobalCSS
    Toaster --> ThemeToggle
    
    Sheet -.->|"@radix-ui/react-dialog"| RadixUI["Radix UI"]
    Toaster -.->|sonner| SonnerLib["sonner library"]
```

**Sources:** [apps/web/components/header.tsx:1-191](), [apps/web/components/code-block.tsx:1-209](), [apps/web/components/code.tsx:1-170](), [apps/web/components/copy-button.tsx:1-55](), [apps/web/components/ui/sonner.tsx:1-40](), [apps/web/app/globals.css:1-197]()

## Theme System

The application implements a monochrome theme system using the OKLCH color space for perceptually uniform colors across light and dark modes. All theme colors are defined as CSS custom properties in [apps/web/app/globals.css:15-64]().

### Color Variables

The theme uses a semantic naming convention where colors are assigned functional roles:

| Variable | Light Mode (Root) | Dark Mode (.dark-theme) | Purpose |
|----------|-----------|-----------|---------|
| `--background` | `oklch(1.0 0 0)` | `oklch(0.0 0 0)` | Page background |
| `--foreground` | `oklch(0.1 0 0)` | `oklch(0.98 0 0)` | Primary text |
| `--card` | `oklch(0.98 0 0)` | `oklch(0.08 0 0)` | Card backgrounds |
| `--primary` | `oklch(0.1 0 0)` | `oklch(0.98 0 0)` | Primary actions |
| `--muted` | `oklch(0.92 0 0)` | `oklch(0.15 0 0)` | Muted backgrounds |
| `--muted-foreground` | `oklch(0.45 0 0)` | `oklch(0.6 0 0)` | Secondary text |
| `--border` | `oklch(0.85 0 0)` | `oklch(0.25 0 0)` | Border colors |
| `--destructive` | `oklch(0.55 0.2 25)` | `oklch(0.65 0.2 25)` | Error states |

The root theme is defined at [apps/web/app/globals.css:15-39]() and dark mode overrides at [apps/web/app/globals.css:41-64]().

### Shiki Code Theme Integration

The theme system extends to code syntax highlighting through Shiki's dual-theme support. Custom Vercel-inspired themes `vercelLightTheme` and `vercelDarkTheme` are defined in both `CodeBlock` ([apps/web/components/code-block.tsx:7-139]()) and `Code` ([apps/web/components/code.tsx:5-137]()) components.

**Shiki Theme Variable Mapping**
```mermaid
graph LR
    subgraph "Theme Definitions"
        VLT["vercelLightTheme<br/>(Light Mode)"]
        VDT["vercelDarkTheme<br/>(Dark Mode)"]
    end
    
    subgraph "CSS Variable Switch"
        ShikiCSS["globals.css:193-203<br/>.shiki span color switch"]
    end
    
    VLT -->|codeToHtml themes| ShikiCSS
    VDT -->|codeToHtml themes| ShikiCSS
    
    ShikiCSS -->|"Light"| LVar["--shiki-light<br/>--shiki-light-bg"]
    ShikiCSS -->|"Dark"| DVar["--shiki-dark<br/>--shiki-dark-bg"]
```

**Sources:** [apps/web/app/globals.css:15-204](), [apps/web/components/code-block.tsx:7-139](), [apps/web/components/code.tsx:5-137]()

## Layout and Header

The web app layout is structured to support a sticky header and a flexible main content area. The `MainLayout` wraps page content inside `apps/web/app/(main)/layout.tsx:1-7]().

### Header Component

The `Header` component ([apps/web/components/header.tsx:52-191]()) provides global navigation and theme control. It renders a sticky top bar with the application logo, navigation links, and a `GitHubLink` containing the star count.

- **Navigation Logic**: Uses `usePathname` to determine active states for Playground, Examples, and Docs [apps/web/components/header.tsx:53-67]().
- **GitHub Integration**: The `GitHubLink` sub-component renders the GitHub logo and formatted star count [apps/web/components/header.tsx:22-50]().
- **Mobile Navigation**: Uses a `Sheet` (Radix Dialog) to provide a slide-out menu on smaller screens [apps/web/components/header.tsx:136-187]().

### GitHub Star Count

The star count is retrieved via `getStarCount` ([apps/web/lib/github.ts:4-20]()).
- **API**: Fetches from `https://api.github.com/repos/vercel-labs/json-render` [apps/web/lib/github.ts:6]().
- **Caching**: Uses Next.js `fetch` with a revalidation period of 86400 seconds (24 hours) [apps/web/lib/github.ts:2-8]().
- **Formatting**: Converts large numbers to "k" format (e.g., 1200 becomes 1.2k) [apps/web/lib/github.ts:14-15]().

**Sources:** [apps/web/app/(main)/layout.tsx:1-7](), [apps/web/components/header.tsx:1-191](), [apps/web/lib/github.ts:1-20]()

## Code Display Components

The application provides two primary code display components: `CodeBlock` for client-side rendering and `Code` for server-side rendering.

### CodeBlock: Client-Side Rendering

`CodeBlock` ([apps/web/components/code-block.tsx:166-209]()) is a client component optimized for performance by preloading the Shiki highlighter.

- **Highlighter Singleton**: A module-level `highlighterPromise` ensures only one instance of the highlighter is created [apps/web/components/code-block.tsx:142-152]().
- **Dynamic Rendering**: Highlighting occurs in a `useEffect` hook whenever the `code` or `lang` props change [apps/web/components/code-block.tsx:174-187]().
- **Copy Button**: A `CopyButton` is absolute-positioned and appears on hover via `group-hover:opacity-100` [apps/web/components/code-block.tsx:195-202]().

### Code: Server Component

`Code` ([apps/web/components/code.tsx:144-170]()) is an async server component that performs highlighting at build or request time, reducing client-side JS bundle size.

- **Implementation**: Uses `codeToHtml` directly from Shiki with the same custom Vercel themes [apps/web/components/code.tsx:145-152]().
- **Expandable Wrapper**: Uses `ExpandableCode` to handle large code blocks, preventing them from dominating the page height [apps/web/components/code.tsx:162-167]().

**Sources:** [apps/web/components/code-block.tsx:1-209](), [apps/web/components/code.tsx:1-170]()

## Shared UI Components

### CopyButton

The `CopyButton` ([apps/web/components/copy-button.tsx:10-55]()) provides clipboard functionality with visual feedback.
- **Clipboard API**: Uses `navigator.clipboard.writeText` [apps/web/components/copy-button.tsx:14]().
- **Feedback State**: Sets a `copied` state to `true` for 2 seconds to swap the icon from a "copy" icon to a "checkmark" [apps/web/components/copy-button.tsx:11-17]().

### Toaster

The `Toaster` component ([apps/web/components/ui/sonner.tsx:13-40]()) is a wrapper around the `sonner` library.
- **Theme Integration**: Consumes the current theme via `useTheme()` from `next-themes` [apps/web/components/ui/sonner.tsx:10-18]().
- **Custom Icons**: Maps Lucide icons (`CircleCheckIcon`, `Loader2Icon`, etc.) to specific toast types [apps/web/components/ui/sonner.tsx:3-26]().

**Sources:** [apps/web/components/copy-button.tsx:1-55](), [apps/web/components/ui/sonner.tsx:1-40]()

## Metadata and OG Images

The application dynamically generates Open Graph (OG) images for social sharing using Next.js `ImageResponse`.

### OG Image Generation Pipeline

The generation process combines metadata from the documentation system with specialized rendering logic to produce social preview images.

**Natural Language to Code Entity Space: OG Generation**
```mermaid
graph TD
    Route["GET /og<br/>(og/route.tsx)"]
    GetTitle["getPageTitle<br/>(og-image.tsx)"]
    RenderOg["renderOgImage<br/>(og-image.tsx)"]
    LoadFonts["loadFonts<br/>(og-image.tsx)"]
    ImageResponse["Next.js ImageResponse<br/>(next/og)"]

    Route --> GetTitle
    Route --> RenderOg
    RenderOg --> LoadFonts
    LoadFonts -->|"readFile"| Geist["Geist-Regular.ttf"]
    LoadFonts -->|"readFile"| GeistPixel["GeistPixel-Square.ttf"]
    RenderOg --> ImageResponse
```

- **Route Handler**: The `/og` route handles GET requests, fetching the appropriate title for the page and passing it to the renderer [apps/web/app/og/route.tsx:3-6]().
- **Rendering Logic**: `renderOgImage` ([apps/web/app/og/og-image.tsx:20-112]()) constructs a JSX-based layout using `ImageResponse`. It features a dark background, the Vercel/json-render branding, and centered page titles [apps/web/app/og/og-image.tsx:24-91]().
- **Font Management**: Custom fonts are loaded from the filesystem and cached in memory to optimize subsequent requests [apps/web/app/og/og-image.tsx:7-18](). It uses `Geist-Regular.ttf` and `GeistPixel-Square.ttf` [apps/web/public/GeistPixel-Square.ttf:1-11]().

**Sources:** [apps/web/app/og/route.tsx:1-6](), [apps/web/app/og/og-image.tsx:1-112](), [apps/web/public/GeistPixel-Square.ttf:1-11]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/chat/README.md](examples/chat/README.md)
- [examples/chat/package.json](examples/chat/package.json)
- [examples/dashboard/README.md](examples/dashboard/README.md)
- [examples/dashboard/package.json](examples/dashboard/package.json)
- [examples/game-engine/README.md](examples/game-engine/README.md)
- [examples/no-ai/README.md](examples/no-ai/README.md)
- [examples/no-ai/package.json](examples/no-ai/package.json)
- [examples/react-native/package.json](examples/react-native/package.json)
- [examples/react-pdf/package.json](examples/react-pdf/package.json)
- [examples/remotion/package.json](examples/remotion/package.json)
- [examples/stripe-app/drawer-app/package.json](examples/stripe-app/drawer-app/package.json)
- [examples/stripe-app/fullpage-app/package.json](examples/stripe-app/fullpage-app/package.json)

</details>





This page documents the reference implementation examples provided in the `json-render` monorepo. These examples demonstrate practical applications of the framework across different platforms and use cases, from full-stack dashboards to mobile apps, 3D game engines, and terminal interfaces. Each example is a complete, runnable application that showcases specific features and integration patterns.

For information about the main web application (documentation site and playground), see [Web Application](#14). For details on individual platform packages, see [@json-render/react-native](#7), [Document and Media Renderers](#8), and [Remotion Video Rendering](#8.5).

---

## Overview of Example Applications

The repository includes numerous distinct example applications, categorized by platform and rendering engine. This page provides a high-level overview, with detailed documentation available on child pages.

---

## Dashboard Example

The dashboard example demonstrates a full-stack application combining AI-generated UI with traditional backend technologies. It showcases database integration via `drizzle-orm` [examples/dashboard/package.json:30](), real-time data visualization with `recharts` [examples/dashboard/package.json:38](), and AI-powered analytics generation using `useUIStream` [examples/dashboard/README.md:7-8](). It also features drag-and-drop functionality with `@dnd-kit` [examples/dashboard/package.json:21-23]() and persistence of widgets to a PostgreSQL database [examples/dashboard/README.md:9]().

For details, see [Dashboard Example](#15.1).

### Architecture Overview

```mermaid
graph TB
    subgraph "Data_and_Persistence"
        Postgres["PostgreSQL"]
        Drizzle["drizzle-orm"]
        Seed["scripts/seed.ts"]
    end
    
    subgraph "Core_Logic"
        NextJS["Next.js 16.1.1"]
        APIGen["app/api/generate/route.ts"]
        Catalog["dashboardCatalog<br/>lib/render/catalog.ts"]
    end
    
    subgraph "UI_Rendering"
        Renderer["DashboardRenderer<br/>lib/render/renderer.tsx"]
        Charts["recharts"]
        Dnd["@dnd-kit/core"]
    end
    
    Postgres --> Drizzle
    Drizzle --> APIGen
    APIGen --> Catalog
    Catalog --> Renderer
    Renderer --> Charts
    Renderer --> Dnd
    Seed --> Postgres
```

**Sources:** [examples/dashboard/package.json:30-38](), [examples/dashboard/package.json:8-17](), [examples/dashboard/README.md:54-56]()

---

## Chat Examples

This category includes several examples showcasing conversational interfaces. The `example-chat` integrates 3D graphics via `@react-three/fiber` [examples/chat/package.json:21]() and markdown streaming using `streamdown` [examples/chat/package.json:34](). The `example-no-ai` demonstrates using the framework as a standalone declarative UI engine for forms, layouts, and custom actions like `confetti` using `react-confetti-explosion` [examples/no-ai/package.json:25](). The `svelte-chat` and `devtools` examples further explore conversational UIs and debugging.

For details, see [Chat Examples](#15.2).

**Sources:** [examples/chat/package.json:20-23](), [examples/no-ai/package.json:25](), [examples/no-ai/README.md:1-12]()

---

## Harness Chat Example

The `harness-chat` example focuses on multi-agent orchestration, demonstrating how `json-render` can be used to build complex, agent-driven generative UIs. It involves `lib/agent.ts` and `lib/agents.ts` for agent definitions, the `/api/agent` route for agent interaction, and the wiring of catalogs, registries, and renderers to support agent-driven UI generation.

For details, see [Harness Chat Example](#15.3).

---

## Mobile, Video, PDF, Email and Image Examples

These examples demonstrate `json-render`'s versatility across various output targets beyond traditional web applications.

### React Native Example
The `react-native` example demonstrates mobile application development using `expo` [examples/react-native/package.json:18](). It showcases how the same catalog-based approach can generate native mobile UIs for iOS and Android using `@json-render/react-native` [examples/react-native/package.json:16]().

### Remotion Example
Uses `@json-render/remotion` [examples/remotion/package.json:16]() to create AI-generated video compositions. It integrates the `@remotion/player` and `@remotion/renderer` [examples/remotion/package.json:18-19]() for browser-based preview and server-side rendering.

### React PDF Example
Generates high-fidelity PDF documents from JSON specs using `@json-render/react-pdf` [examples/react-pdf/package.json:16]().

### React Email and Image Examples
These examples showcase rendering for email clients and generating dynamic images (e.g., for social media cards) from `json-render` specs.

For details, see [Mobile, Video, PDF, Email and Image Examples](#15.4).

### Mobile Architecture

```mermaid
graph LR
    subgraph "Native_App"
        Expo["expo 54.0.33"]
        Router["expo-router"]
        RN["react-native 0.81.4"]
    end
    
    subgraph "json_render_Mobile"
        RNRendering["@json-render/react-native"]
        NativeRegistry["defineRegistry"]
    end
    
    AI["ai SDK"] --> RNRendering
    RNRendering --> NativeRegistry
    NativeRegistry --> RN
    Router --> Expo
```

**Sources:** [examples/react-native/package.json:15-28]()

---

## Vue, Svelte, Solid and Multi-Renderer Examples

This category highlights the cross-framework compatibility of `json-render`. It includes examples for Vue, Svelte, and SolidJS, demonstrating how the same `json-render` spec can be rendered across different frontend frameworks. The `vite-renderers` example specifically shows how a single spec can be hot-swapped between multiple frameworks.

For details, see [Vue, Svelte, Solid and Multi-Renderer Examples](#15.5).

---

## Stripe App Example

The `stripe-app` example documents Stripe UI extension examples, including both drawer and full-page applications. It demonstrates how to embed Generative UI within the Stripe Dashboard using `@stripe/ui-extension-sdk` [examples/stripe-app/drawer-app/package.json:11]() and integrate with an API backend within this constrained rendering environment.

For details, see [Stripe App Example](#15.6).

**Sources:** [examples/stripe-app/drawer-app/package.json:11](), [examples/stripe-app/fullpage-app/package.json:11]()

---

## 3D, Game Engine and GSplat Examples

This section covers advanced interactive and 3D rendering capabilities.

### Game Engine Example
A sophisticated 3D environment using `@json-render/react-three-fiber` with Rapier physics and AI-driven character interactions [examples/game-engine/README.md:3](). It features an editor that streams YAML patches to update the scene graph in real-time, in-game AI, and GLB model uploads.

### React Three Fiber and GSplat Examples
These examples further explore 3D rendering, including direct integration with `react-three-fiber` and specialized rendering for Gaussian splat scenes.

For details, see [3D, Game Engine and GSplat Examples](#15.7).

**Sources:** [examples/game-engine/README.md:3]()

---

## CLI, MCP and Website Builder Examples

This category showcases `json-render`'s application in non-browser environments and for generating entire applications.

### Ink Chat Terminal Example
Demonstrates the `ink-chat` terminal UI example using `@json-render/ink` for interactive, AI-driven command-line interfaces.

### MCP Server Example
Covers the Model Context Protocol (MCP) server integration, allowing AI platforms like Claude, ChatGPT, or Cursor to render UIs directly.

### Next.js Website Builder Example
Demonstrates `next-website-builder` for AI-driven multi-page website generation with routing, layouts, and metadata.

For details, see [CLI, MCP and Website Builder Examples](#15.8).

---

## Running Examples Locally

All examples follow a consistent development workflow using `pnpm` and `portless` [examples/dashboard/package.json:7-8]():

```bash
# Install dependencies (from monorepo root)
pnpm install

# Run a specific example (e.g., dashboard)
cd examples/dashboard
pnpm dev
```

**Sources:** [examples/dashboard/package.json:7-8](), [examples/chat/package.json:7-8](), [examples/react-native/package.json:7]()

---

# Page: Dashboard Example

# Dashboard Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/dashboard/app/layout.tsx](examples/dashboard/app/layout.tsx)
- [examples/dashboard/app/page.tsx](examples/dashboard/app/page.tsx)
- [examples/dashboard/components/header.tsx](examples/dashboard/components/header.tsx)
- [examples/dashboard/components/ui/alert.tsx](examples/dashboard/components/ui/alert.tsx)
- [examples/dashboard/components/ui/badge.tsx](examples/dashboard/components/ui/badge.tsx)
- [examples/dashboard/components/ui/button.tsx](examples/dashboard/components/ui/button.tsx)
- [examples/dashboard/components/ui/card.tsx](examples/dashboard/components/ui/card.tsx)
- [examples/dashboard/components/ui/chart.tsx](examples/dashboard/components/ui/chart.tsx)
- [examples/dashboard/components/ui/select.tsx](examples/dashboard/components/ui/select.tsx)
- [examples/dashboard/components/widget.tsx](examples/dashboard/components/widget.tsx)
- [examples/dashboard/lib/render/registry.tsx](examples/dashboard/lib/render/registry.tsx)
- [examples/dashboard/lib/render/renderer.tsx](examples/dashboard/lib/render/renderer.tsx)
- [packages/react/src/index.ts](packages/react/src/index.ts)

</details>



The purpose of this page is to document the dashboard example (`examples/dashboard`), explaining its implementation with Drizzle ORM + PostgreSQL, charts, drag-and-drop, and data-driven UIs.

---

## Overview

The dashboard is a Next.js application that demonstrates:

- **PostgreSQL Database Integration**: Persistent storage for generated widgets using Drizzle ORM.
- **Data Visualization**: Integration with the Recharts library for dynamic charting.
- **Drag-and-Drop Functionality**: Interactive dashboard layout using `@dnd-kit` [examples/dashboard/app/page.tsx:4-18]().
- **AI Generation Pipeline**: Streaming UI generation from natural language prompts using the `useUIStream` hook.
- **Custom Component Registry**: Mapping catalog definitions to a rich set of shadcn/ui and custom components.

**Sources**: [examples/dashboard/app/page.tsx:4-18]()

---

## Database Architecture

The dashboard uses a relational database to persist "Saved Widgets," allowing users to generate a UI and keep it across sessions.

### Schema and Persistence Flow

Title: "Dashboard Data Persistence Flow"
```mermaid
graph TD
    subgraph "Client (Next.js App)"
        WidgetComp["Widget (examples/dashboard/components/widget.tsx)"]
        UIStream["useUIStream()"]
        DashPage["DashboardContent (examples/dashboard/app/page.tsx)"]
    end

    subgraph "Server (Next.js API Routes)"
        WidgetAPI["/api/v1/widgets"]
        ReorderAPI["/api/v1/widgets/reorder"]
    end

    subgraph "Database Layer"
        Drizzle["Drizzle ORM"]
        DB[("PostgreSQL")]
    end

    UIStream -->|"Streams Spec"| WidgetComp
    WidgetComp -->|"POST/PATCH spec"| WidgetAPI
    WidgetAPI -->|"Drizzle Push"| Drizzle
    Drizzle --> DB
    DashPage -->|"GET widgets"| WidgetAPI
    WidgetAPI -->|"Query"| Drizzle
    DashPage -->|"POST order"| ReorderAPI
    ReorderAPI -->|"Update positions"| Drizzle
```

**Sources**: [examples/dashboard/app/page.tsx:37-51](), [examples/dashboard/components/widget.tsx:84-121]()

### Key Database Operations

1. **Loading Widgets**: On mount, `DashboardContent` fetches saved widgets from `/api/v1/widgets` [examples/dashboard/app/page.tsx:37-51]().
2. **Saving Generation**: When `useUIStream` completes, the system persists the completed spec and prompt to the database via `examples/dashboard/components/widget.tsx` [examples/dashboard/components/widget.tsx:84-121]().
3. **Reordering**: The dashboard uses `SortableContext` from `@dnd-kit` [examples/dashboard/app/page.tsx:13-18](). When a drag operation ends via `handleDragEnd`, the new order is sent to `/api/v1/widgets/reorder` [examples/dashboard/app/page.tsx:80-99]().

---

## Rendering System

The dashboard uses a specialized renderer configuration that wraps the core `Renderer` with necessary providers in `DashboardRenderer` [examples/dashboard/lib/render/renderer.tsx:36-76]().

### Provider Stack

The dashboard environment configures several providers for generated components:

- **`StateProvider`**: Manages the local state of the widget (e.g., form inputs) [examples/dashboard/lib/render/renderer.tsx:63]()
- **`VisibilityProvider`**: Handles conditional rendering logic defined in the spec [examples/dashboard/lib/render/renderer.tsx:64]()
- **`ActionProvider`**: Maps event triggers (like `press`) to logic [examples/dashboard/lib/render/renderer.tsx:65]()

### Registry and Handlers

The registry connects the abstract catalog definitions to concrete React implementations via `defineRegistry` [examples/dashboard/lib/render/registry.tsx:105-110]().

Title: "Catalog-to-Registry Mapping"
```mermaid
graph LR
    subgraph "Natural Language Space"
        Prompt["'Create a revenue chart'"]
    end

    subgraph "Code Entity Space"
        Catalog["dashboardCatalog (examples/dashboard/lib/render/catalog.ts)"]
        Registry["registry (examples/dashboard/lib/render/registry.tsx)"]
        Renderer["DashboardRenderer (examples/dashboard/lib/render/renderer.tsx)"]
    end

    Prompt -->|"Processed by AI"| Catalog
    Catalog -->|"Defines Schema"| Registry
    Registry -->|"Used by"| Renderer
    
    subgraph "React Implementations"
        B["Button (examples/dashboard/components/ui/button.tsx)"]
        C["ChartContainer (examples/dashboard/components/ui/chart.tsx)"]
        S["Select (examples/dashboard/components/ui/select.tsx)"]
        Badge["Badge (examples/dashboard/components/ui/badge.tsx)"]
        Alert["Alert (examples/dashboard/components/ui/alert.tsx)"]
    end
    
    Registry --> B
    Registry --> C
    Registry --> S
    Registry --> Badge
    Registry --> Alert
```

**Sources**: [examples/dashboard/lib/render/registry.tsx:105-110](), [examples/dashboard/lib/render/renderer.tsx:36-76](), [examples/dashboard/components/ui/select.tsx:9-13](), [examples/dashboard/components/ui/button.tsx:41-62](), [examples/dashboard/components/ui/chart.tsx:37-70](), [examples/dashboard/components/ui/badge.tsx:29-46](), [examples/dashboard/components/ui/alert.tsx:22-35]()

---

## Data-Driven Components

The dashboard example highlights how to bridge JSON specs with interactive UI components.

### Chart Integration (Recharts)

The registry implements chart components that map spec props directly to Recharts primitives. The `ChartContainer` provides the necessary context and styling for these charts [examples/dashboard/components/ui/chart.tsx:37-70]().

| Spec Prop | Component | Description |
| :--- | :--- | :--- |
| `data` | `RechartsBarChart` | The raw data array passed to the chart [examples/dashboard/lib/render/registry.tsx:8-13](). |
| `index` | `XAxis` | The key for the X-axis [examples/dashboard/lib/render/registry.tsx:12](). |
| `categories` | `Bar` / `Line` | Maps to data series [examples/dashboard/lib/render/registry.tsx:7-11](). |

**Sources**: [examples/dashboard/components/ui/chart.tsx:37-70](), [examples/dashboard/lib/render/registry.tsx:7-13]()

### Form Binding

For interactive elements like `Input` and `Select`, the dashboard uses two-way binding to synchronize component state with the global `StateProvider`.

The `Select` component uses `radix-ui` primitives, providing accessible dropdowns for the AI to configure [examples/dashboard/components/ui/select.tsx:9-13]().

```typescript
// From examples/dashboard/components/ui/select.tsx
function SelectTrigger({
  className,
  size = "default",
  children,
  ...props
}: React.ComponentProps<typeof SelectPrimitive.Trigger> & {
  size?: "sm" | "default";
}) {
  return (
    <SelectPrimitive.Trigger
      data-slot="select-trigger"
      data-size={size}
      className={cn(...)}
      {...props}
    >
      {children}
      <SelectPrimitive.Icon asChild>
        <ChevronDownIcon className="size-4 opacity-50" />
      </SelectPrimitive.Icon>
    </SelectPrimitive.Trigger>
  );
}
```

**Sources**: [examples/dashboard/components/ui/select.tsx:9-51]()

---

## AI Generation Pipeline

The generation process is handled by the `Widget` component using the `useUIStream` hook [examples/dashboard/components/widget.tsx:84-121]().

1. **Trigger**: User enters a prompt, which invokes the streaming generation via `handleGenerate` [examples/dashboard/components/widget.tsx:128-137]().
2. **Context**: The current `state` of the widget is passed to the AI to ensure the generated UI matches existing data [examples/dashboard/components/widget.tsx:133]().
3. **Refinement**: If the user provides feedback via `handleEditSubmit`, the `previousSpec` is sent to the AI, allowing for incremental edits [examples/dashboard/components/widget.tsx:163-171]().
4. **Streaming**: The UI renders progressively as chunks of the JSON spec arrive from the generation endpoint (`/api/generate`) [examples/dashboard/components/widget.tsx:84-121]().

**Sources**: [examples/dashboard/components/widget.tsx:84-171]()

---

## Implementation Summary

| File | Role |
| :--- | :--- |
| `examples/dashboard/app/page.tsx` | Main dashboard layout, `DndContext` for drag-and-drop, and widget state management [examples/dashboard/app/page.tsx:1-153](). |
| `examples/dashboard/components/header.tsx` | Application header with navigation and theme toggle [examples/dashboard/components/header.tsx:5-78](). |
| `examples/dashboard/components/widget.tsx` | Individual widget wrapper handling `useUIStream` and CRUD actions [examples/dashboard/components/widget.tsx:49-221](). |
| `examples/dashboard/lib/render/renderer.tsx` | Provider composition wrapper (`DashboardRenderer`) for the spec renderer [examples/dashboard/lib/render/renderer.tsx:36-76](). |
| `examples/dashboard/lib/render/registry.tsx` | Component mapping and action handlers connecting catalog specs to React elements [examples/dashboard/lib/render/registry.tsx:105-120](). |
| `examples/dashboard/components/ui/select.tsx` | Custom select implementation using `radix-ui` primitives [examples/dashboard/components/ui/select.tsx:9-51](). |
| `examples/dashboard/components/ui/chart.tsx` | Chart container and tooltip components for Recharts integration [examples/dashboard/components/ui/chart.tsx:37-70](). |
| `examples/dashboard/components/ui/badge.tsx` | Reusable badge component with variant styling [examples/dashboard/components/ui/badge.tsx:29-46](). |
| `examples/dashboard/components/ui/button.tsx` | Reusable button component with variant and size options [examples/dashboard/components/ui/button.tsx:41-62](). |
| `examples/dashboard/app/layout.tsx` | Root layout with font configuration and `ThemeProvider` [examples/dashboard/app/layout.tsx:22-39](). |

**Sources**: [examples/dashboard/app/page.tsx:1-153](), [examples/dashboard/components/header.tsx:5-78](), [examples/dashboard/components/widget.tsx:49-221](), [examples/dashboard/lib/render/renderer.tsx:36-76](), [examples/dashboard/lib/render/registry.tsx:105-120](), [examples/dashboard/components/ui/select.tsx:9-51](), [examples/dashboard/components/ui/chart.tsx:37-70](), [examples/dashboard/components/ui/badge.tsx:29-46](), [examples/dashboard/components/ui/button.tsx:41-62](), [examples/dashboard/app/layout.tsx:22-39]()

---

# Page: Chat Examples

# Chat Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/CHANGELOG.md](apps/web/CHANGELOG.md)
- [examples/chat/CHANGELOG.md](examples/chat/CHANGELOG.md)
- [examples/chat/README.md](examples/chat/README.md)
- [examples/dashboard/CHANGELOG.md](examples/dashboard/CHANGELOG.md)
- [examples/dashboard/README.md](examples/dashboard/README.md)
- [examples/game-engine/README.md](examples/game-engine/README.md)
- [examples/no-ai/CHANGELOG.md](examples/no-ai/CHANGELOG.md)
- [examples/no-ai/README.md](examples/no-ai/README.md)
- [examples/react-email/package.json](examples/react-email/package.json)
- [examples/react-native/CHANGELOG.md](examples/react-native/CHANGELOG.md)
- [examples/react-pdf/CHANGELOG.md](examples/react-pdf/CHANGELOG.md)
- [examples/svelte-chat/package.json](examples/svelte-chat/package.json)

</details>



This document covers conversational and interactive example applications in the `json-render` monorepo: `example-chat`, `no-ai`, `svelte-chat`, and the `devtools` example. These projects demonstrate generative UI workflows within chat interfaces, static rendering without AI, Svelte 5 reactivity, and runtime debugging.

Sources: [examples/chat/README.md:1-11](), [examples/no-ai/README.md:1-13](), [examples/svelte-chat/package.json:1-39]()

## Overview

The chat examples showcase two distinct approaches to building conversational interfaces with `json-render`: **Inline Mode** and **Standalone Mode**.

| Example | Framework | Mode | Purpose |
|---------|-----------|------|---------|
| `example-chat` | React (Next.js) | Inline | AI-powered generative UI where components are embedded in chat messages. |
| `no-ai` | React (Next.js) | Static | Demonstrating pre-built specs in conversational format without AI services. |
| `svelte-chat` | Svelte 5 | Inline | Showcasing Svelte 5 runes-based reactivity for generative chat interfaces. |
| `devtools` example | React | Mixed | Demonstrating how to debug chat streams and state using the devtools suite. |

Sources: [examples/chat/README.md:1-11](), [examples/no-ai/README.md:1-13](), [examples/svelte-chat/package.json:1-39]()

## Generation Modes in Chat

The primary distinction in these examples is the **Generation Mode**, which determines how the AI formats its output and how the client processes the stream.

### Inline Mode (Chatbots & Copilots)
Used in `example-chat` and `svelte-chat`, the AI responds conversationally first, then outputs JSONL patches on their own lines. Text-only replies are allowed when no UI is needed. `pipeJsonRender` is utilized on the server to merge the AI SDK UI stream with `json-render` spec patches so text, tool-call indicators, and rendered UI all appear in the correct order within a single message bubble.

Sources: [examples/chat/README.md:1-20](), [examples/svelte-chat/package.json:34]()

### Standalone Mode (Builders & Dashboards)
The AI outputs **only JSONL patches** with no prose. The entire response is a UI spec. This is used in the `dashboard` example for widget generation and the `game-engine` example's scene editing to simulate full-page UI generation.

Sources: [examples/dashboard/README.md:1-12](), [examples/game-engine/README.md:1-13]()

## Example-Chat Architecture (React)

The `example-chat` application demonstrates a full AI-powered conversational UI using the Vercel AI SDK. It features a `ToolLoopAgent` that gathers data (weather, crypto, GitHub, Hacker News, web search) before generating UI.

### Data Flow: Natural Language to Code Entity

This diagram maps how a user's natural language prompt is transformed into rendered code entities via the `catalog` and `registry` system.

**Chat Generation Flow**
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USER_PROMPT[""Create a crypto dashboard""]
        AI_PROSE[""Sure! Here is the data:""]
    end

    subgraph "AIPipelineServer"
        CATALOG["explorerCatalog.prompt()"]
        PIPE["pipeJsonRender()"]
        ROUTE["/api/generate Route"]
        AGENT["ToolLoopAgent"]
    end

    subgraph "CodeEntitySpaceClient"
        HOOK["useJsonRenderMessage()"]
        REGISTRY["chatRegistry"]
        RENDERER["ExplorerRenderer"]
        SPEC["Compiled Spec RFC 6902 Patches"]
    end

    USER_PROMPT --> ROUTE
    ROUTE --> AGENT
    AGENT --> CATALOG
    AGENT --> PIPE
    PIPE --> AI_PROSE
    PIPE --> SPEC
    SPEC --> HOOK
    HOOK --> RENDERER
    REGISTRY --> RENDERER
```
Sources: [examples/chat/README.md:43-50](), [examples/chat/lib/agent.ts:46-47](), [examples/chat/lib/render/registry.tsx:1-10](), [examples/chat/lib/render/renderer.tsx:48]()

### Implementation Details

1. **Server-Side**: The `ToolLoopAgent` uses `explorerCatalog.prompt()` to generate a system prompt. `pipeJsonRender` is used in the API route to handle the interleaved stream of text and UI patches.
2. **Client-Side**: The `ExplorerRenderer` wraps the standard `Renderer` with `StateProvider`, `VisibilityProvider`, and `ActionProvider`.
3. **Components**: Integrates `@json-render/shadcn`, `recharts` for charts, and `@react-three/fiber` for 3D scenes.

Sources: [examples/chat/README.md:43-50](), [examples/chat/lib/agent.ts:46-47](), [examples/chat/lib/render/catalog.ts:1-10](), [examples/chat/lib/render/registry.tsx:1-10]()

## Example-No-AI: Static Chat

The `no-ai` application demonstrates how to build chat-style interfaces using pre-defined JSON specifications. Hand-authored specs are rendered client-side with `JSONUIProvider` and `Renderer`.

### Key Features
* **Interactive Forms**: Demonstrates `$bindState` for two-way input binding, `$cond` for conditional visibility, `checks` for field validation, and a `validateForm` action.
* **Computed functions**: Uses `$computed` with custom functions like `formatAddress` and `citiesForCountry` for derived values.
* **Watch and cascading state**: `watch` triggers `setState` actions when a value changes, enabling cascading select patterns.
* **Templates**: `$template` for string interpolation with state values.
* **Custom actions**: A `confetti` action wired to `react-confetti-explosion`.

Sources: [examples/no-ai/README.md:1-13]()

## Svelte-Chat Architecture

The `svelte-chat` example showcases `json-render` integration with Svelte 5, leveraging its runes-based reactivity system. It provides a similar chat experience to `example-chat` but implemented with Svelte.

### Svelte Chat Flow
```mermaid
graph TD
    subgraph "SvelteClient"
        SVELTE_PAGE["+page.svelte Chat UI"]
        SVELTE_RENDERER["Renderer @json-render/svelte"]
        SVELTE_REGISTRY["registry.ts defineRegistry"]
        SVELTE_CATALOG["catalog.ts defineCatalog"]
    end

    subgraph "NextjsServer"
        API_ROUTE["/api/chat/route.ts AI Streaming"]
    end

    SVELTE_PAGE --> API_ROUTE
    API_ROUTE --> SVELTE_PAGE
    SVELTE_PAGE --> SVELTE_RENDERER
    SVELTE_RENDERER --> SVELTE_REGISTRY
    SVELTE_REGISTRY --> SVELTE_CATALOG
```
Sources: [examples/svelte-chat/src/routes/+page.svelte:1-100](), [examples/svelte-chat/src/lib/registry.ts:1-10](), [examples/svelte-chat/src/lib/catalog.ts:1-10]()

### Implementation Details
1. **Svelte 5 Runes**: The example is built with Svelte 5, demonstrating compatibility and reactivity with the new runes API.
2. **Catalog and Registry**: Similar to React examples, it defines a `catalog` for AI to generate components and a `registry` to map them to Svelte components.
3. **API Route**: A Next.js API route (`/api/chat`) handles AI streaming using `pipeJsonRender` for interleaved text and UI.

Sources: [examples/svelte-chat/src/routes/+page.svelte:1-100](), [examples/svelte-chat/src/lib/catalog.ts:1-10](), [examples/svelte-chat/src/lib/registry.ts:1-10](), [examples/svelte-chat/src/routes/api/chat/+server.ts:1-30]()

## Devtools Example

The `devtools` example showcases the integration of the `@json-render/devtools` suite into a Next.js application with an AI chat endpoint for debugging and inspecting `json-render` applications.

### Devtools Integration Flow
```mermaid
graph TD
    subgraph "Application"
        APP_ROOT["RootLayoutPage"]
        JSON_RENDER_DEVTOOLS["JsonRenderDevtools"]
        RENDERER_COMP["RendererComponent"]
        CHAT_UI["ChatInterface"]
    end

    subgraph "DevtoolsPanelShadowDOM"
        SPEC_TAB["SpecTab"]
        STATE_TAB["StateTab"]
        ACTIONS_TAB["ActionsTab"]
        STREAM_TAB["StreamTab"]
        CATALOG_TAB["CatalogTab"]
        PICK_TAB["PickTab"]
    end

    APP_ROOT --> JSON_RENDER_DEVTOOLS
    APP_ROOT --> RENDERER_COMP
    APP_ROOT --> CHAT_UI

    RENDERER_COMP --> JSON_RENDER_DEVTOOLS
    CHAT_UI --> JSON_RENDER_DEVTOOLS

    JSON_RENDER_DEVTOOLS --> SPEC_TAB
    JSON_RENDER_DEVTOOLS --> STATE_TAB
    JSON_RENDER_DEVTOOLS --> ACTIONS_TAB
    JSON_RENDER_DEVTOOLS --> STREAM_TAB
    JSON_RENDER_DEVTOOLS --> CATALOG_TAB
    JSON_RENDER_DEVTOOLS --> PICK_TAB
```
Sources: [apps/web/app/(main)/docs/changelog/page.mdx:134-156]()

### Debugging Capabilities
* **Stream Tap**: Intercepts and visualizes raw JSONL patches or YAML streams.
* **State Inspection**: Inspect the `StateStore` of components generated within the chat.
* **DOM Picker**: A picker to select components in the UI and view their corresponding Spec entry via `data-jr-key`.
* **Action Observer**: `@json-render/core` exposes an action observer that framework adapters use to mirror actions and stream events into the panel.

Sources: [apps/web/app/(main)/docs/changelog/page.mdx:134-163]()

## Development Commands

All examples utilize `portless` to manage local subdomains for development.

* **Example-Chat**: `portless chat-demo.json-render next dev --turbopack`
* **No-AI**: `portless no-ai-demo.json-render next dev --turbopack`
* **Svelte-Chat**: `portless svelte-chat-demo.json-render vite dev`
* **Devtools Example**: `portless devtools-demo.json-render next dev --turbopack`

Sources: [examples/chat/package.json:8](), [examples/no-ai/package.json:8](), [examples/svelte-chat/package.json:8]()

---

# Page: Harness Chat Example

# Harness Chat Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/harness-chat/README.md](examples/harness-chat/README.md)
- [examples/harness-chat/app/api/agent/route.ts](examples/harness-chat/app/api/agent/route.ts)
- [examples/harness-chat/app/favicon.ico](examples/harness-chat/app/favicon.ico)
- [examples/harness-chat/app/globals.css](examples/harness-chat/app/globals.css)
- [examples/harness-chat/app/layout.tsx](examples/harness-chat/app/layout.tsx)
- [examples/harness-chat/app/page.tsx](examples/harness-chat/app/page.tsx)
- [examples/harness-chat/eslint.config.js](examples/harness-chat/eslint.config.js)
- [examples/harness-chat/lib/agent.ts](examples/harness-chat/lib/agent.ts)
- [examples/harness-chat/lib/agents.ts](examples/harness-chat/lib/agents.ts)
- [examples/harness-chat/lib/render/catalog.ts](examples/harness-chat/lib/render/catalog.ts)
- [examples/harness-chat/lib/render/registry.tsx](examples/harness-chat/lib/render/registry.tsx)
- [examples/harness-chat/lib/render/renderer.tsx](examples/harness-chat/lib/render/renderer.tsx)
- [examples/harness-chat/package.json](examples/harness-chat/package.json)

</details>



This page documents the `harness-chat` example application, which showcases how `json-render` can be used to build generative UIs for multi-agent orchestration. The example integrates with the AI SDK's `HarnessAgent` to allow coding agents (like Claude Code, Codex, or Pi) to report their work as structured, rendered UI rather than plain text.

The core components of this example include:
*   **Multi-agent orchestration**: Defined in `examples/harness-chat/lib/agent.ts` and `examples/harness-chat/lib/agents.ts`, managing different AI agents and their sessions.
*   **`/api/agent` route**: The Next.js API endpoint defined in `examples/harness-chat/app/api/agent/route.ts` that handles communication with the AI agents and processes their responses.
*   **Catalog/Registry/Renderer wiring**: How the agent's output, which is a `json-render` spec, is defined in `examples/harness-chat/lib/render/catalog.ts`, implemented in `examples/harness-chat/lib/render/registry.tsx`, and rendered via `examples/harness-chat/lib/render/renderer.tsx`.

Sourcess:
* [examples/harness-chat/README.md:2-5]()
* [examples/harness-chat/app/api/agent/route.ts:1-64]()
* [examples/harness-chat/lib/agent.ts:1-161]()
* [examples/harness-chat/lib/agents.ts:1-21]()
* [examples/harness-chat/lib/render/catalog.ts:1-226]()
* [examples/harness-chat/lib/render/registry.tsx:1-93]()
* [examples/harness-chat/lib/render/renderer.tsx:1-42]()

## Agent Orchestration

The `harness-chat` example orchestrates multiple AI agents, each capable of performing coding tasks within a sandboxed environment.

### Agent Definitions

The available agents are defined in `examples/harness-chat/lib/agents.ts` as a client-safe catalog. This catalog, `AGENTS`, maps an `AgentId` (e.g., "claude-code", "codex", "pi") to a human-readable label. This separation ensures that client-side components can import agent metadata without pulling in server-only dependencies like the harness or sandbox SDKs [examples/harness-chat/lib/agents.ts:1-6]().

```typescript
export const AGENTS = {
  "claude-code": { label: "Claude Code" },
  codex: { label: "Codex" },
  pi: { label: "Pi" },
} as const;

export type AgentId = keyof typeof AGENTS;
```

Sourcess:
* [examples/harness-chat/lib/agents.ts:1-11]()

### HarnessAgent Creation and Management

The `examples/harness-chat/lib/agent.ts` file is responsible for creating and managing `HarnessAgent` instances and their sessions.

The `createAgent` function [examples/harness-chat/lib/agent.ts:57-100]() initializes a `HarnessAgent` for a given `AgentId`. Each agent runs within its own fresh Node.js sandbox provided by `createVercelSandbox` [examples/harness-chat/lib/agent.ts:49](). The `HarnessAgent` is configured with an `HarnessAgentAdapter` (e.g., `createClaudeCode`, `createCodex`, `createPi`) and a set of `instructions` [examples/harness-chat/lib/agent.ts:64-71]().

A crucial part of the `instructions` is the embedded `agentReportCatalog.prompt({ mode: "inline" })` [examples/harness-chat/lib/agent.ts:36-44](). This teaches the AI agent to format its output as a `json-render` spec wrapped in a ` ```spec ` fence, enabling the generative UI.

The `getAgent` function [examples/harness-chat/lib/agent.ts:103-111]() ensures that only one `HarnessAgent` instance is created per `AgentId` and reused across requests.

#### Agent Session Management

The `getSession` function [examples/harness-chat/lib/agent.ts:133-153]() manages `HarnessAgentSession` instances. Each chat session maintains its own sandbox and conversation history, ensuring continuity for follow-up messages. Sessions are stored in memory and expire after a defined idle period (`SESSION_IDLE_MS`) [examples/harness-chat/lib/agent.ts:130-130](). The `dropSession` function [examples/harness-chat/lib/agent.ts:155-161]() explicitly destroys a session.

Sourcess:
* [examples/harness-chat/lib/agent.ts:1-161]()
* [examples/harness-chat/lib/agents.ts:1-6]()

### Agent Orchestration Flow

The following diagram illustrates the interaction between the client (`examples/harness-chat/app/page.tsx`), the `/api/agent` route (`examples/harness-chat/app/api/agent/route.ts`), and the `HarnessAgent` instances managed via `examples/harness-chat/lib/agent.ts`.

```mermaid
graph TD
    A["app/page.tsx"] --> B["POST /api/agent"]
    B --> C["app/api/agent/route.ts"]
    C --> D["getSession(chatId, agentId)"]
    D --> E["lib/agent.ts"]
    E --> F["createAgent(agentId)"]
    F --> G["HarnessAgent"]
    G --> H["Vercel Sandbox"]
    H -- "bash, edit, test" --> G
    G -- "prose + ```spec fence" --> C
    C --> I["pipeJsonRender"]
    I -- "text, tool calls, data-spec parts" --> A
```
Title: "Agent Orchestration Data Flow"
Sourcess:
* [examples/harness-chat/README.md:13-29]()
* [examples/harness-chat/app/api/agent/route.ts:28-56]()
* [examples/harness-chat/lib/agent.ts:103-111]()
* [examples/harness-chat/lib/agent.ts:133-153]()

## `/api/agent` Route

The `examples/harness-chat/app/api/agent/route.ts` file defines the Next.js API route that serves as the backend for the chat interface.

### Request Handling

The `POST` handler [examples/harness-chat/app/api/agent/route.ts:28-57]() receives chat messages from the client. It extracts the `chatId` and the latest user prompt via `lastUserText` [examples/harness-chat/app/api/agent/route.ts:14-26](). The agent to be used is determined from the request body or defaults to `DEFAULT_AGENT_ID` [examples/harness-chat/app/api/agent/route.ts:43]().

The route then retrieves or creates a `HarnessAgentSession` using `getSession` [examples/harness-chat/app/api/agent/route.ts:47](). This ensures that subsequent messages in the same chat continue with the same agent and sandbox state.

### AI Response Processing and Streaming

The core of the response handling involves calling `agent.stream({ prompt, session })` [examples/harness-chat/app/api/agent/route.ts:48](). This initiates the agent's work within the sandbox. The agent's output, which includes conversational prose and the `json-render` spec, is then piped through `pipeJsonRender` [examples/harness-chat/app/api/agent/route.ts:52]().

`pipeJsonRender` is a crucial utility from `@json-render/core` that extracts the ` ```spec ` fence content into typed `data-spec` parts while allowing other text and tool calls to pass through untouched. This enables the client to receive both the agent's natural language response and the structured UI spec in a single stream. The processed stream is then returned to the client using `createUIMessageStreamResponse` [examples/harness-chat/app/api/agent/route.ts:56]().

The `DELETE` handler [examples/harness-chat/app/api/agent/route.ts:59-64]() allows clients to terminate a chat session and destroy the associated sandbox by calling `dropSession`.

Sourcess:
* [examples/harness-chat/app/api/agent/route.ts:1-64]()
* [examples/harness-chat/README.md:40-47]()

## Catalog, Registry, and Renderer Wiring

The `harness-chat` example leverages `json-render`'s catalog, registry, and renderer system to transform the agent's structured output into a dynamic UI.

### Agent Report Catalog

The `examples/harness-chat/lib/render/catalog.ts` file defines the `agentReportCatalog` [examples/harness-chat/lib/render/catalog.ts:12](). This catalog specifies the set of UI components that the AI agent is allowed to generate. Each component definition includes:
*   `props`: A Zod schema defining the component's properties [examples/harness-chat/lib/render/catalog.ts:15-19]().
*   `slots`: An array defining available content slots [examples/harness-chat/lib/render/catalog.ts:20-20]().
*   `description`: A human-readable description that guides the AI in generating appropriate components [examples/harness-chat/lib/render/catalog.ts:21-21]().
*   `example`: An example of how the component should be used [examples/harness-chat/lib/render/catalog.ts:22-22]().

Examples of components in this catalog include `Stack`, `Grid`, `Card`, `Heading`, `Text`, `Badge`, `Callout`, `Metric`, `Steps`, `FileChange`, `CodeBlock`, `Terminal`, `TestResults`, `BarChart`, and `LineChart` [examples/harness-chat/lib/render/catalog.ts:14-224](). These components are specifically designed to report on agent activities like execution steps, file modifications, command outputs, and performance metrics.

The `agentReportCatalog.prompt({ mode: "inline" })` [examples/harness-chat/lib/agent.ts:36-44]() is embedded in the agent's instructions, providing the AI with a clear contract for the UI it can generate.

Sourcess:
* [examples/harness-chat/lib/render/catalog.ts:1-226]()

### React Component Registry

The `examples/harness-chat/lib/render/registry.tsx` file defines the `registry` [examples/harness-chat/lib/render/registry.tsx:91]() for the React renderer. This registry maps the component definitions from `agentReportCatalog` to actual React component implementations.

For instance, the `Stack` component in the catalog is implemented as a `div` with flexbox styling [examples/harness-chat/lib/render/registry.tsx:94-104](). Similarly, `Card` renders a styled container [examples/harness-chat/lib/render/registry.tsx:115-129](), and `Metric` displays key numbers with labels [examples/harness-chat/lib/render/registry.tsx:179-192]().

The registry also includes helper functions and constants for styling, such as `toneStyles` for badges and callouts [examples/harness-chat/lib/render/registry.tsx:20-34](), and `stepIcons` for visual indicators in `Steps` components [examples/harness-chat/lib/render/registry.tsx:44-48]().

Sourcess:
* [examples/harness-chat/lib/render/registry.tsx:1-475]()

### Report Renderer

The `examples/harness-chat/lib/render/renderer.tsx` file exports the `ReportRenderer` component [examples/harness-chat/lib/render/renderer.tsx:19-42](). This component is responsible for taking a `json-render` `Spec` and rendering it using the defined `registry`.

The `ReportRenderer` wraps the core `Renderer` component from `@json-render/react` with several providers:
*   `StateProvider`: Manages the component state [examples/harness-chat/lib/render/renderer.tsx:29-29]().
*   `VisibilityProvider`: Handles conditional rendering based on visibility rules [examples/harness-chat/lib/render/renderer.tsx:30-30]().
*   `ActionProvider`: Provides context for handling actions [examples/harness-chat/lib/render/renderer.tsx:31-31]().

It also defines a `fallback` component [examples/harness-chat/lib/render/renderer.tsx:15-17]() to gracefully handle any unknown component types in the spec.

Sourcess:
* [examples/harness-chat/lib/render/renderer.tsx:1-42]()

### Client-Side Rendering

On the client side, `examples/harness-chat/app/page.tsx` integrates the `ReportRenderer` to display the agent's output. The `useChat` hook from `@ai-sdk/react` manages the chat state [examples/harness-chat/app/page.tsx:4-4](). The `useJsonRenderMessage` hook from `@json-render/react` is used to extract and process the `data-spec` parts from the AI messages [examples/harness-chat/app/page.tsx:11-11]().

The `Streamdown` component [examples/harness-chat/app/page.tsx:32-32]() is used to render markdown content, while the `ReportRenderer` handles the structured UI components generated by the agent. This allows for a rich, mixed-content chat experience where both natural language and generative UI are seamlessly integrated.

Sourcess:
* [examples/harness-chat/app/page.tsx:1-583]()

### Wiring Diagram

```mermaid
graph TD
    A["HarnessAgent"] --> B["Generates Text + ```spec fence"]
    B --> C["pipeJsonRender"]
    C --> D["UIMessageStream (text, tool calls, data-spec parts)"]
    D --> E["useJsonRenderMessage"]
    E --> F["ReportRenderer"]
    F --> G["Renderer (from @json-render/react)"]
    G --> H["registry (lib/render/registry.tsx)"]
    H --> I["React Components (e.g., Card, Steps)"]
    I --> J["Rendered UI"]

    subgraph ServerSide["Server-side"]
        A
        B
        C
        D
    end

    subgraph ClientSide["Client-side (app/page.tsx)"]
        E
        F
        G
        H
        I
        J
    end
```
Title: "Generative UI Data Flow from Agent to Rendered Output"
Sourcess:
* [examples/harness-chat/README.md:40-47]()
* [examples/harness-chat/app/api/agent/route.ts:52-52]()
* [examples/harness-chat/app/page.tsx:11-11]()
* [examples/harness-chat/lib/render/renderer.tsx:19-42]()
* [examples/harness-chat/lib/render/registry.tsx:91-91]()

---

# Page: Mobile, Video, PDF, Email and Image Examples

# Mobile, Video, PDF, Email and Image Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/image/next.config.ts](examples/image/next.config.ts)
- [examples/image/package.json](examples/image/package.json)
- [examples/remotion/app/api/generate/route.ts](examples/remotion/app/api/generate/route.ts)
- [examples/remotion/app/page.tsx](examples/remotion/app/page.tsx)
- [examples/remotion/lib/catalog.ts](examples/remotion/lib/catalog.ts)
- [examples/remotion/next.config.js](examples/remotion/next.config.js)
- [packages/remotion/src/components/ClipWrapper.tsx](packages/remotion/src/components/ClipWrapper.tsx)
- [packages/remotion/src/components/hooks.ts](packages/remotion/src/components/hooks.ts)
- [packages/remotion/src/components/index.ts](packages/remotion/src/components/index.ts)
- [packages/remotion/src/components/standard.tsx](packages/remotion/src/components/standard.tsx)
- [packages/remotion/src/components/types.ts](packages/remotion/src/components/types.ts)

</details>



This page documents the `json-render` examples for various non-web platforms and media types: React Native (Expo), Remotion (video), React-PDF (PDF documents), React-Email (email templates), and Satori (images). These examples showcase how the `json-render` framework's platform-agnostic design allows the same underlying `Spec` to be rendered into diverse output formats.

## React Native Example

This section covers the React Native example application located in `examples/react-native`, which demonstrates how to build a mobile AI-powered UI application using `@json-render/react-native` with Expo. This example shows streaming UI generation, native component usage, and mobile-specific interaction patterns.

### Overview

The React Native example is a full-featured mobile application that demonstrates:
- AI-powered UI generation on mobile devices.
- Streaming JSONL specs from an API endpoint.
- Native React Native component rendering using `0.81.4` [examples/react-native/package.json:25]().
- Touch interactions and mobile gestures via `Pressable` and `Chip` components [packages/react-native/src/catalog.ts:116-123](), [packages/react-native/src/catalog.ts:224-234]().
- Expo Router for navigation and API route handling [examples/react-native/package.json:21]().
- Integration with the Vercel AI SDK [examples/react-native/package.json:17]().

The application uses Expo 54 and React Native 0.81, with `expo-router` for file-based routing and standard Expo modules for clipboard access, constants, and status bar management.

Sources: [examples/react-native/package.json:5-28](), [packages/react-native/src/catalog.ts:116-123]()

### Project Structure

The React Native example follows a standard Expo + `expo-router` structure. Component definitions are centralized in a catalog, while React Native implementations are registered in a registry.

#### Architecture Diagram

Title: "ReactNativeExampleProjectArchitecture"
```mermaid
graph TB
    subgraph "examples/react-native"
        App["app/_layout.tsx<br/>━━━━━━━━━━━━━━━<br/>Root layout<br/>Expo Router setup"]
        
        Index["app/index.tsx<br/>━━━━━━━━━━━━━━━<br/>Main screen<br/>UI generation demo"]
        
        API["app/api/generate.ts<br/>━━━━━━━━━━━━━━━<br/>Edge API route<br/>streamText() with AI"]
        
        CatalogFile["lib/render/catalog.ts<br/>━━━━━━━━━━━━━━━<br/>defineCatalog()<br/>Mobile component defs"]
        
        Registry["lib/render/registry.tsx<br/>━━━━━━━━━━━━━━━<br/>defineRegistry()<br/>standardComponents"]
    end
    
    subgraph "Dependencies"
        Core["@json-render/core<br/>━━━━━━━━━━━━━━━<br/>Schema, catalog,<br/>SpecStream compiler"]
        
        RN["@json-render/react-native<br/>━━━━━━━━━━━━━━━<br/>standardComponents<br/>Renderer"]
        
        Expo["expo + expo-router<br/>━━━━━━━━━━━━━━━<br/>Native runtime<br/>File-based routing"]
        
        AI["ai + @ai-sdk/gateway<br/>━━━━━━━━━━━━━━━<br/>streamText()<br/>LLM integration"]
    end
    
    Index --> CatalogFile
    Index --> Registry
    Index --> API
    
    CatalogFile --> Core
    Registry --> RN
    Registry --> CatalogFile
    
    API --> AI
    API --> CatalogFile
    
    Index --> Expo
```

Sources: [examples/react-native/package.json:5-22](), [examples/react-native/lib/render/catalog.ts:38-54]()

### Dependencies and Setup

#### Core Dependencies

The example uses the following key packages:

| Package | Version | Purpose |
|---------|---------|---------|
| `@json-render/core` | workspace:* | Schema, catalog, spec streaming [examples/react-native/package.json:15]() |
| `@json-render/react-native` | workspace:* | Native renderer and components [examples/react-native/package.json:16]() |
| `expo` | ~54.0.33 | Native runtime and tooling [examples/react-native/package.json:18]() |
| `expo-router` | ~6.0.23 | File-based navigation [examples/react-native/package.json:21]() |
| `react-native` | 0.81.4 | React Native framework [examples/react-native/package.json:25]() |
| `ai` | ^6.0.77 | Vercel AI SDK for streaming [examples/react-native/package.json:17]() |
| `@ai-sdk/gateway` | ^3.0.39 | AI Gateway for model access [examples/react-native/package.json:13]() |
| `zod` | ^4.3.6 | Schema validation [examples/react-native/package.json:28]() |

Sources: [examples/react-native/package.json:12-29]()

#### Expo Modules

| Module | Purpose |
|--------|---------|
| `expo-clipboard` | Copy to clipboard functionality [examples/react-native/package.json:19]() |
| `expo-constants` | Access app constants and environment [examples/react-native/package.json:20]() |
| `expo-status-bar` | Control status bar appearance [examples/react-native/package.json:22]() |
| `react-native-safe-area-context` | Safe area management [examples/react-native/package.json:26]() |
| `react-native-screens` | Native screen primitives [examples/react-native/package.json:27]() |
| `@expo/vector-icons` | Ionicons support for the `Icon` component [examples/react-native/package.json:14]() |

Sources: [examples/react-native/package.json:14-27](), [examples/react-native/lib/render/catalog.ts:41-51]()

### Application Architecture

The application follows the standard `json-render` pattern adapted for mobile:
1. User enters a prompt in the mobile UI.
2. `useUIStream()` sends a POST request to the Edge API route.
3. The API generates a system prompt using `catalog.prompt()` and streams from the LLM.
4. JSONL patches stream back to the client, progressively building the spec.
5. The `Renderer` converts the spec to native React Native components.

#### Data Flow Diagram

Title: "MobileUIGenerationFlow"
```mermaid
graph LR
    subgraph "Mobile UI Layer"
        Screen["Screen Component<br/>━━━━━━━━━━━━━━━<br/>Text input<br/>Generate button"]
        
        Renderer["Renderer<br/>━━━━━━━━━━━━━━━<br/>from @json-render/react-native<br/>Spec → Native Views"]
    end
    
    subgraph "State Management"
        Hook["useUIStream()<br/>━━━━━━━━━━━━━━━<br/>spec (updating)<br/>isStreaming"]
    end
    
    subgraph "API Layer"
        EdgeFunc["Edge API Route<br/>━━━━━━━━━━━━━━━<br/>/api/generate<br/>POST handler"]
        
        Stream["streamText()<br/>━━━━━━━━━━━━━━━<br/>AI Gateway"]
        
        Prompt["catalog.prompt()<br/>━━━━━━━━━━━━━━━<br/>System Prompt Gen"]
    end
    
    Screen --> Hook
    Hook -->|POST /api/generate| EdgeFunc
    
    EdgeFunc --> Prompt
    EdgeFunc --> Stream
    
    Stream -->|JSONL patches| Hook
    Hook -->|spec updates| Renderer
```

Sources: [examples/react-native/package.json:15-17](), [examples/react-native/lib/render/catalog.ts:38-54]()

### Catalog and Registry Setup

#### Mobile Catalog Definition

The mobile catalog is defined using `defineCatalog` [examples/react-native/lib/render/catalog.ts:38](). It incorporates `standardComponentDefinitions` and `standardActionDefinitions` from `@json-render/react-native` [examples/react-native/lib/render/catalog.ts:4-7]().

**Custom Components:**
The example extends the standard set with an `Icon` component that uses `Ionicons` via `@expo/vector-icons` [examples/react-native/lib/render/catalog.ts:41-51]().

**AI Guardrails:**
Custom rules are provided to ensure the AI uses specific placeholder image services like Picsum [examples/react-native/lib/render/catalog.ts:21-24]() and avoids emoji characters in favor of the `Icon` component [examples/react-native/lib/render/catalog.ts:27-29]().

**Standard Components Available:**
- **Layout:** `Container`, `Row`, `Column`, `ScrollContainer`, `SafeArea`, `Spacer`, `Divider` [packages/react-native/src/catalog.ts:18-133]()
- **Content:** `Heading`, `Paragraph`, `Label`, `Image`, `Avatar`, `Badge`, `Chip` [packages/react-native/src/catalog.ts:139-234]()
- **Interactions:** `Pressable` [packages/react-native/src/catalog.ts:116-123]()

Sources: [packages/react-native/src/catalog.ts:13-234](), [examples/react-native/lib/render/catalog.ts:38-54]()

### Integration with Expo Router

The example uses `expo-router` for navigation and API routes [examples/react-native/package.json:5]().

Title: "ExpoRouterIntegration"
```mermaid
graph TB
    subgraph "File Structure"
        Layout["app/_layout.tsx<br/>━━━━━━━━━━━━━━━<br/>Root Stack<br/>Providers setup"]
        
        Index["app/index.tsx<br/>━━━━━━━━━━━━━━━<br/>Home screen<br/>UI generation demo"]
        
        APIRoute["app/api/generate+api.ts<br/>━━━━━━━━━━━━━━━<br/>Edge function<br/>Returns JSONL stream"]
    end
    
    subgraph "Expo Router Features"
        NavStack["Stack Navigator<br/>━━━━━━━━━━━━━━━<br/>Native navigation"]
        
        FileRouting["File-based routing<br/>━━━━━━━━━━━━━━━<br/>app/* → routes"]
        
        EdgeAPI["API routes<br/>━━━━━━━━━━━━━━━<br/>+api.ts suffix"]
    end
    
    Layout --> NavStack
    Index --> FileRouting
    APIRoute --> EdgeAPI
```

Sources: [examples/react-native/package.json:5](), [examples/react-native/package.json:21]()

### Running the Example

#### Development Commands

From the repository root or the `examples/react-native` directory:

```bash
# Start the development server
pnpm start

# Run on iOS
pnpm ios

# Run on Android
pnpm android
```

Sources: [examples/react-native/package.json:7-10]()

#### Environment Variables

The example requires AI Gateway configuration to communicate with LLMs:

| Variable | Purpose |
|----------|---------|
| `AI_GATEWAY_MODEL` | Model identifier (e.g. claude-3-5-sonnet) |
| `AI_GATEWAY_API_KEY` | API Key for the gateway |

Sources: [examples/react-native/package.json:13]()

### Key Differences from Web Example

| Aspect | Web (@json-render/react) | Mobile (@json-render/react-native) |
|--------|--------------------------|-------------------------------------|
| Components | shadcn/ui (Radix + Tailwind) | Native views (StyleSheet) |
| Styling | CSS classes / Tailwind | React Native `style` props (flex, gap, padding) |
| Events | `onClick`, `onChange` | `onPress`, `onChangeText`, `longPress` |
| Navigation | Next.js router | Expo Router |
| Engine | DOM | Native (Yoga) |

Sources: [examples/react-native/package.json:23-25](), [apps/web/package.json:42-46](), [packages/react-native/src/catalog.ts:18-58]()

---

## Remotion Video Example

The `examples/remotion` application demonstrates how to generate video content using `json-render` and Remotion. This example showcases server-side video rendering based on AI-generated `Spec`s.

### Overview

The Remotion example allows users to describe a video, and an AI generates a `Spec` that is then rendered into a video using Remotion. Key features include:
- AI-driven video content generation.
- Server-side rendering of Remotion compositions.
- Integration with `@json-render/remotion` for video-specific components.
- Uses Next.js for the frontend and API routes.

Sources: [examples/remotion/package.json:16](), [examples/remotion/app/api/generate/route.ts:1-2]()

### Project Structure

The Remotion example is a Next.js application. The core logic resides in the API route for AI generation and the Remotion composition for rendering.

#### Architecture Diagram

Title: "RemotionVideoGenerationArchitecture"
```mermaid
graph TD
    subgraph "Client (Next.js Frontend)"
        UI["Web UI<br/>━━━━━━━━━━━━━━━<br/>Prompt input<br/>Video player"]
    end

    subgraph "Server (Next.js API)"
        APIRoute["/api/generate<br/>━━━━━━━━━━━━━━━<br/>POST handler"]
        Catalog["lib/catalog.ts<br/>━━━━━━━━━━━━━━━<br/>getVideoPrompt()"]
        AIStream["streamText()<br/>━━━━━━━━━━━━━━━<br/>AI Gateway"]
    end

    subgraph "Video Rendering (Remotion)"
        RemotionPackage["@json-render/remotion<br/>━━━━━━━━━━━━━━━<br/>Video components<br/>ClipWrapper"]
        RemotionRenderer["@remotion/renderer<br/>━━━━━━━━━━━━━━━<br/>Server-side video rendering"]
        RemotionPlayer["@remotion/player<br/>━━━━━━━━━━━━━━━<br/>Client-side video playback"]
        RemotionComposition["src/video/Composition.tsx<br/>━━━━━━━━━━━━━━━<br/>Main Remotion composition"]
    end

    UI --> APIRoute
    APIRoute --> Catalog
    APIRoute --> AIStream
    AIStream -->|JSONL Spec| UI
    UI --> RemotionPlayer
    RemotionPackage --> RemotionComposition
    RemotionRenderer --> RemotionComposition
```

Sources: [examples/remotion/package.json:16-19](), [examples/remotion/app/api/generate/route.ts:1-9](), [examples/remotion/lib/catalog.ts]()

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@json-render/core` | workspace:* | Core `json-render` functionalities [examples/remotion/package.json:15]() |
| `@json-render/remotion` | workspace:* | Remotion-specific components and utilities [examples/remotion/package.json:16]() |
| `remotion` | 4.0.418 | Remotion framework for video creation [examples/remotion/package.json:27]() |
| `@remotion/bundler` | 4.0.418 | Bundling Remotion compositions [examples/remotion/package.json:17]() |
| `@remotion/player` | 4.0.418 | Client-side video playback [examples/remotion/package.json:18]() |
| `@remotion/renderer` | 4.0.418 | Server-side video rendering [examples/remotion/package.json:19]() |
| `ai` | ^6.0.70 | Vercel AI SDK for streaming [examples/remotion/package.json:20]() |
| `@ai-sdk/gateway` | ^3.0.13 | AI Gateway for model access [examples/remotion/package.json:14]() |

Sources: [examples/remotion/package.json:13-32]()

### Rendering Pipeline

1. **Prompt Submission:** The user submits a text prompt describing the desired video content from the Next.js frontend [examples/remotion/app/page.tsx]().
2. **API Call:** The prompt is sent to the `/api/generate` endpoint [examples/remotion/app/api/generate/route.ts:39]().
3. **System Prompt Generation:** The API route uses `getVideoPrompt()` from `lib/catalog.ts` to generate a system prompt for the LLM. This prompt includes the schema for Remotion components [examples/remotion/app/api/generate/route.ts:9]().
4. **AI Generation:** `streamText()` from the Vercel AI SDK is used to interact with the LLM, which generates a `json-render` `Spec` for the video [examples/remotion/app/api/generate/route.ts:43-48]().
5. **Spec Streaming:** The generated `Spec` is streamed back to the client as JSONL patches.
6. **Client-side Playback:** The client-side `Renderer` (or a custom Remotion player) receives the `Spec` and uses `@json-render/remotion` components to render the video composition. The `ClipWrapper` component [packages/remotion/src/components/ClipWrapper.tsx]() is crucial for integrating `json-render` specs into Remotion's timeline.
7. **Server-side Rendering (Optional):** For final video output, `@remotion/renderer` can be used to render the `Spec` into a video file on the server.

Sources: [examples/remotion/app/api/generate/route.ts:1-51](), [examples/remotion/lib/catalog.ts](), [packages/remotion/src/components/ClipWrapper.tsx]()

### Remotion Catalog Components

The `@json-render/remotion` package provides a set of components tailored for video creation:
- `Composition`: The root component for a Remotion video.
- `Sequence`: Defines a sequence of clips within a composition.
- `AbsoluteFill`: A layout component that fills the entire screen.
- `Text`: Renders text.
- `Image`: Renders images.
- `Video`: Renders video clips.
- `Audio`: Renders audio clips.
- `Loop`: Loops a sequence of components.
- `Transition`: Applies transitions between clips.
- `ClipWrapper`: A key component that wraps `json-render` components and integrates them into Remotion's timeline, handling `start`, `duration`, and `fps` properties [packages/remotion/src/components/ClipWrapper.tsx]().

These components are defined in `packages/remotion/src/components/types.ts` and implemented in `packages/remotion/src/components/index.ts` and `packages/remotion/src/components/standard.tsx`. The `useCurrentFrame` and `useVideoConfig` hooks [packages/remotion/src/components/hooks.ts]() are also exposed for advanced usage within custom Remotion components.

Sources: [packages/remotion/src/components/types.ts](), [packages/remotion/src/components/index.ts](), [packages/remotion/src/components/standard.tsx](), [packages/remotion/src/components/ClipWrapper.tsx](), [packages/remotion/src/components/hooks.ts]()

### Running the Example

To run the Remotion example, navigate to `examples/remotion` and use the following commands:

```bash
# Start the development server
pnpm dev

# Build the Next.js application
pnpm build

# Start the production server
pnpm start
```

Sources: [examples/remotion/package.json:7-10]()

---

## React-PDF Example

The `examples/react-pdf` application demonstrates how to generate PDF documents using `json-render` and `@react-pdf/renderer`. This example focuses on server-side PDF generation from AI-generated `Spec`s.

### Overview

The React-PDF example allows users to describe a document, and an AI generates a `Spec` that is then rendered into a PDF. Key features include:
- AI-driven PDF document generation.
- Server-side rendering of PDF documents.
- Integration with `@json-render/react-pdf` for PDF-specific components.
- Uses Next.js for the frontend and API routes.

Sources: [examples/react-pdf/package.json:16]()

### Project Structure

The React-PDF example is a Next.js application. The core logic involves an API route for AI generation and a rendering mechanism for PDF output.

#### Architecture Diagram

Title: "ReactPDFDocumentGenerationArchitecture"
```mermaid
graph TD
    subgraph "Client (Next.js Frontend)"
        UI["Web UI<br/>━━━━━━━━━━━━━━━<br/>Prompt input<br/>PDF Viewer"]
    end

    subgraph "Server (Next.js API)"
        APIRoute["/api/generate<br/>━━━━━━━━━━━━━━━<br/>POST handler"]
        Catalog["lib/catalog.ts<br/>━━━━━━━━━━━━━━━<br/>getPDFPrompt()"]
        AIStream["streamText()<br/>━━━━━━━━━━━━━━━<br/>AI Gateway"]
        PDFRenderer["@json-render/react-pdf/server<br/>━━━━━━━━━━━━━━━<br/>renderToBuffer/Stream/File"]
    end

    subgraph "PDF Rendering (@react-pdf/renderer)"
        ReactPDFPackage["@json-render/react-pdf<br/>━━━━━━━━━━━━━━━<br/>PDF components"]
        ReactPDFCore["@react-pdf/renderer<br/>━━━━━━━━━━━━━━━<br/>PDF rendering engine"]
    end

    UI --> APIRoute
    APIRoute --> Catalog
    APIRoute --> AIStream
    AIStream -->|JSONL Spec| APIRoute
    APIRoute --> PDFRenderer
    PDFRenderer -->|PDF Buffer/Stream| UI
    ReactPDFPackage --> ReactPDFCore
```

Sources: [examples/react-pdf/package.json:16]()

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@json-render/core` | workspace:* | Core `json-render` functionalities [examples/react-pdf/package.json:15]() |
| `@json-render/react-pdf` | workspace:* | React-PDF specific components and utilities [examples/react-pdf/package.json:16]() |
| `ai` | 6.0.94 | Vercel AI SDK for streaming [examples/react-pdf/package.json:18]() |
| `@ai-sdk/gateway` | ^3.0.52 | AI Gateway for model access [examples/react-pdf/package.json:14]() |
| `next` | 16.1.6 | Next.js framework [examples/react-pdf/package.json:22]() |

Sources: [examples/react-pdf/package.json:13-31]()

### Rendering Pipeline

1. **Prompt Submission:** The user submits a text prompt describing the desired PDF content from the Next.js frontend.
2. **API Call:** The prompt is sent to an API endpoint (e.g., `/api/generate`).
3. **System Prompt Generation:** The API route uses a catalog to generate a system prompt for the LLM, including the schema for PDF components.
4. **AI Generation:** `streamText()` is used to interact with the LLM, which generates a `json-render` `Spec` for the PDF.
5. **Spec Processing:** The generated `Spec` is received by the server.
6. **PDF Rendering:** The `@json-render/react-pdf/server` module provides functions like `renderToBuffer`, `renderToStream`, and `renderToFile` to convert the `Spec` into a PDF document using `@react-pdf/renderer`.
7. **PDF Delivery:** The generated PDF (as a buffer or stream) is sent back to the client for display or download.

Sources: [examples/react-pdf/package.json:16]()

### React-PDF Catalog Components

The `@json-render/react-pdf` package provides components that map directly to `@react-pdf/renderer` primitives:
- `Document`: The root component for a PDF document.
- `Page`: Represents a single page within the document.
- `View`: A flexible container for layout.
- `Text`: Renders text content.
- `Image`: Renders images.
- `Link`: Creates clickable links.
- `Note`: Adds annotations.
- `Canvas`: For custom drawing.
- `Svg`: Renders SVG graphics.
- `Path`, `Rect`, `Circle`, `Line`, `Polyline`, `Polygon`, `Ellipse`: SVG primitives.

These components are designed to handle PDF-specific layout constraints and styling.

Sources: [examples/react-pdf/package.json:16]()

### Running the Example

To run the React-PDF example, navigate to `examples/react-pdf` and use the following commands:

```bash
# Start the development server
pnpm dev

# Build the Next.js application
pnpm build

# Start the production server
pnpm start
```

Sources: [examples/react-pdf/package.json:7-10]()

---

## React-Email Example

The `examples/react-email` application demonstrates how to generate email templates using `json-render` and React Email. This example focuses on server-side HTML email generation from AI-generated `Spec`s.

### Overview

The React-Email example allows users to describe an email, and an AI generates a `Spec` that is then rendered into a production-ready HTML email template. Key features include:
- AI-driven email template generation.
- Server-side rendering of HTML emails.
- Integration with `@json-render/react-email` for email-specific components.
- Uses Next.js for the frontend and API routes.

Sources: [examples/react-email/package.json:15]()

### Project Structure

The React-Email example is a Next.js application. The core logic involves an API route for AI generation and a rendering mechanism for HTML email output.

#### Architecture Diagram

Title: "ReactEmailTemplateGenerationArchitecture"
```mermaid
graph TD
    subgraph "Client (Next.js Frontend)"
        UI["Web UI<br/>━━━━━━━━━━━━━━━<br/>Prompt input<br/>Email preview"]
    end

    subgraph "Server (Next.js API)"
        APIRoute["/api/generate<br/>━━━━━━━━━━━━━━━<br/>POST handler"]
        Catalog["lib/catalog.ts<br/>━━━━━━━━━━━━━━━<br/>getEmailPrompt()"]
        AIStream["streamText()<br/>━━━━━━━━━━━━━━━<br/>AI Gateway"]
        EmailRenderer["@json-render/react-email/server<br/>━━━━━━━━━━━━━━━<br/>renderToHtml"]
    end

    subgraph "Email Rendering (React Email)"
        ReactEmailPackage["@json-render/react-email<br/>━━━━━━━━━━━━━━━<br/>Email components"]
        ReactEmailCore["react-email<br/>━━━━━━━━━━━━━━━<br/>HTML email rendering engine"]
    end

    UI --> APIRoute
    APIRoute --> Catalog
    APIRoute --> AIStream
    AIStream -->|JSONL Spec| APIRoute
    APIRoute --> EmailRenderer
    EmailRenderer -->|HTML String| UI
    ReactEmailPackage --> ReactEmailCore
```

Sources: [examples/react-email/package.json:15]()

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@json-render/core` | workspace:* | Core `json-render` functionalities [examples/react-email/package.json:14]() |
| `@json-render/react-email` | workspace:* | React-Email specific components and utilities [examples/react-email/package.json:15]() |
| `ai` | 6.0.94 | Vercel AI SDK for streaming [examples/react-email/package.json:17]() |
| `@ai-sdk/gateway` | ^3.0.52 | AI Gateway for model access [examples/react-email/package.json:13]() |
| `next` | 16.1.6 | Next.js framework [examples/react-email/package.json:21]() |

Sources: [examples/react-email/package.json:12-30]()

### Rendering Pipeline

1. **Prompt Submission:** The user submits a text prompt describing the desired email content from the Next.js frontend.
2. **API Call:** The prompt is sent to an API endpoint (e.g., `/api/generate`).
3. **System Prompt Generation:** The API route uses a catalog to generate a system prompt for the LLM, including the schema for email components.
4. **AI Generation:** `streamText()` is used to interact with the LLM, which generates a `json-render` `Spec` for the email.
5. **Spec Processing:** The generated `Spec` is received by the server.
6. **Email Rendering:** The `@json-render/react-email/server` module provides the `renderToHtml` function to convert the `Spec` into a production-ready HTML string using React Email.
7. **HTML Delivery:** The generated HTML string is sent back to the client for preview or further processing (e.g., sending via an email service).

Sources: [examples/react-email/package.json:15]()

### React-Email Catalog Components

The `@json-render/react-email` package provides components that map directly to React Email primitives, ensuring cross-client compatibility for email rendering:
- `Html`: The root component for an email.
- `Head`: Contains metadata for the email.
- `Body`: The main content area of the email.
- `Container`: A responsive container for email content.
- `Section`: Divides content into sections.
- `Row`, `Column`: For table-based layouts.
- `Text`: Renders text.
- `Link`: Creates clickable links.
- `Img`: Renders images.
- `Button`: Renders a styled button.
- `Hr`: Horizontal rule.
- `Preview`: Sets the email preview text.
- `Font`: Embeds custom fonts.

These components are designed to handle the unique layout and styling challenges of HTML email clients.

Sources: [examples/react-email/package.json:15]()

### Running the Example

To run the React-Email example, navigate to `examples/react-email` and use the following commands:

```bash
# Start the development server
pnpm dev

# Build the Next.js application
pnpm build

# Start the production server
pnpm start
```

Sources: [examples/react-email/package.json:7-10]()

---

## Image Rendering Example (Satori)

The `examples/image` application demonstrates how to generate dynamic images (e.g., Open Graph images) using `json-render` and Satori. This example focuses on server-side SVG/PNG image generation from AI-generated `Spec`s.

### Overview

The Image example allows users to describe an image, and an AI generates a `Spec` that is then rendered into an SVG or PNG image. Key features include:
- AI-driven image generation for dynamic content.
- Server-side rendering using Satori for SVG and Resvg for PNG conversion.
- Integration with `@json-render/image` for image-specific components.
- Uses Next.js for the frontend and API routes, particularly for `/api/image`.

Sources: [examples/image/next.config.ts:4]()

### Project Structure

The Image example is a Next.js application. The core logic involves an API route (`/api/image`) for image generation and a rendering mechanism using Satori.

#### Architecture Diagram

Title: "ImageGenerationArchitectureSatori"
```mermaid
graph TD
    subgraph "Client (Next.js Frontend)"
        UI["Web UI<br/>━━━━━━━━━━━━━━━<br/>Prompt input<br/>Image preview"]
    end

    subgraph "Server (Next.js API)"
        APIRoute["/api/image<br/>━━━━━━━━━━━━━━━<br/>GET/POST handler"]
        Catalog["lib/catalog.ts<br/>━━━━━━━━━━━━━━━<br/>getImagePrompt()"]
        AIStream["streamText()<br/>━━━━━━━━━━━━━━━<br/>AI Gateway (optional)"]
        ImageRenderer["@json-render/image/server<br/>━━━━━━━━━━━━━━━<br/>renderToSvg/renderToPng"]
    end

    subgraph "Image Rendering (Satori/Resvg)"
        ImagePackage["@json-render/image<br/>━━━━━━━━━━━━━━━<br/>Image components"]
        Satori["satori<br/>━━━━━━━━━━━━━━━<br/>HTML/CSS to SVG"]
        Resvg["@resvg/resvg-js<br/>━━━━━━━━━━━━━━━<br/>SVG to PNG"]
    end

    UI --> APIRoute
    APIRoute --> Catalog
    APIRoute --> AIStream
    AIStream -->|JSONL Spec| APIRoute
    APIRoute --> ImageRenderer
    ImageRenderer --> Satori
    Satori --> Resvg
    Resvg -->|PNG Buffer| UI
    ImagePackage --> Satori
```

Sources: [examples/image/next.config.ts:4-9]()

### Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `@json-render/core` | workspace:* | Core `json-render` functionalities [examples/image/package.json:14]() |
| `@json-render/image` | workspace:* | Satori-specific components and utilities [examples/image/package.json:15]() |
| `satori` | ^0.19.2 | Converts HTML/CSS to SVG [examples/image/package.json:17]() |
| `@resvg/resvg-js` | ^2.6.2 | Converts SVG to PNG [examples/image/package.json:16]() |
| `next` | 16.1.6 | Next.js framework [examples/image/package.json:24]() |

Sources: [examples/image/package.json:13-34](), [examples/image/next.config.ts:4]()

### Rendering Pipeline

1. **Prompt Submission (Optional):** For dynamic OG images, a prompt might be used to generate the `Spec`. For static images, a pre-defined `Spec` can be used.
2. **API Call:** A request is made to the `/api/image` endpoint. This endpoint might receive a `Spec` directly or generate one via AI.
3. **System Prompt Generation (if AI-driven):** If AI is involved, a catalog generates a system prompt for the LLM, including the schema for image components.
4. **AI Generation (if AI-driven):** `streamText()` generates a `json-render` `Spec` for the image.
5. **Spec Processing:** The `Spec` is processed on the server.
6. **SVG Rendering:** The `@json-render/image/server` module's `renderToSvg` function uses Satori to convert the `Spec` (which is essentially a React tree representing HTML/CSS) into an SVG string.
7. **PNG Conversion (Optional):** If a PNG is requested, `renderToPng` uses `@resvg/resvg-js` to convert the generated SVG into a PNG buffer.
8. **Image Delivery:** The SVG or PNG image is sent back as the response, typically with appropriate `Content-Type` headers.

Sources: [examples/image/next.config.ts:4](), [examples/image/package.json:13-34]()

### Image Catalog Components

The `@json-render/image` package provides components compatible with Satori's rendering capabilities, which are largely based on a subset of HTML and CSS:
- `div`: A flexible container.
- `span`: Inline text container.
- `img`: Renders images.
- `p`: Paragraph text.
- `h1`, `h2`, etc.: Heading elements.

These components support styling via `style` props that map to CSS properties understood by Satori. The `next.config.ts` file also shows how to include fonts for Satori rendering [examples/image/next.config.ts:5-9]().

Sources: [examples/image/next.config.ts:5-9](), [examples/image/package.json:13-34]()

### Running the Example

To run the Image example, navigate to `examples/image` and use the standard Next.js commands:

```bash
# Start the development server
pnpm dev

# Build the Next.js application
pnpm build

# Start the production server
pnpm start
```

Sources: [examples/image/package.json:6-9]()

---

# Page: Vue, Svelte, Solid and Multi-Renderer Examples

# Vue, Svelte, Solid and Multi-Renderer Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/solid/index.html](examples/solid/index.html)
- [examples/solid/package.json](examples/solid/package.json)
- [examples/solid/src/App.tsx](examples/solid/src/App.tsx)
- [examples/solid/src/DemoRenderer.tsx](examples/solid/src/DemoRenderer.tsx)
- [examples/solid/src/app.css](examples/solid/src/app.css)
- [examples/solid/src/index.tsx](examples/solid/src/index.tsx)
- [examples/solid/src/lib/catalog.ts](examples/solid/src/lib/catalog.ts)
- [examples/solid/src/lib/components/Badge.tsx](examples/solid/src/lib/components/Badge.tsx)
- [examples/solid/src/lib/components/Button.tsx](examples/solid/src/lib/components/Button.tsx)
- [examples/solid/src/lib/components/Card.tsx](examples/solid/src/lib/components/Card.tsx)
- [examples/solid/src/lib/components/Input.tsx](examples/solid/src/lib/components/Input.tsx)
- [examples/vite-renderers/package.json](examples/vite-renderers/package.json)
- [examples/vite-renderers/src/spec.ts](examples/vite-renderers/src/spec.ts)
- [examples/vue/package.json](examples/vue/package.json)
- [examples/vue/src/lib/spec.ts](examples/vue/src/lib/spec.ts)
- [packages/vue/src/hooks.ts](packages/vue/src/hooks.ts)
- [packages/vue/src/index.ts](packages/vue/src/index.ts)

</details>



This page documents example applications showcasing `json-render`'s cross-framework spec compatibility. It covers standalone examples for Vue, Svelte, and SolidJS, as well as a multi-framework Vite example demonstrating how an identical JSON specification renders seamlessly across multiple frontend frameworks.

## Vue Example

The Vue example (`examples/vue`) is a standalone application demonstrating `@json-render/vue` integration with Vue 3.5 and Vite. It shows how to construct framework-specific UI bindings while adhering to the core catalog-registry contract.

### Project Structure and Dependencies

The project is configured as a Vite-based Vue application with TypeScript support, relying on `@json-render/core` and `@json-render/vue`.

| Package | Version | Purpose |
| :--- | :--- | :--- |
| `@json-render/core` | `workspace:*` | Core schema and streaming logic [examples/vue/package.json:12-12]() |
| `@json-render/vue` | `workspace:*` | Vue-specific renderer and composables [examples/vue/package.json:13-13]() |
| `vue` | `^3.5.0` | Frontend framework [examples/vue/package.json:14-14]() |
| `zod` | `4.3.6` | Schema validation for components [examples/vue/package.json:15-15]() |
| `@vitejs/plugin-vue` | `^6.0.4` | Vite integration for Vue [examples/vue/package.json:18-18]() |
| `vue-tsc` | `^3.2.5` | Type checking for Vue files [examples/vue/package.json:21-21]() |

Sources: [examples/vue/package.json:11-22]()

### Development Workflow

The example uses `portless` for development port management, binding the development server to the `vue.json-render` local domain.

| Script | Command | Purpose |
| :--- | :--- | :--- |
| `predev` | `command -v portless...` | Validates `portless` installation [examples/vue/package.json:6-6]() |
| `dev` | `portless vue.json-render vite` | Starts Vite dev server via portless [examples/vue/package.json:7-7]() |
| `build` | `vite build` | Compiles the production bundle [examples/vue/package.json:8-8]() |

Sources: [examples/vue/package.json:5-10]()

---

## SolidJS Example

The SolidJS example (`examples/solid`) demonstrates the use of `@json-render/solid` to build fine-grained, highly reactive user interfaces driven entirely by JSON specifications.

### Component Implementation

SolidJS components receive `BaseComponentProps<T>` containing a reactive `props` object and an `emit` function for event dispatching:

*   **Button Component**: Renders a themed button that triggers the `press` event via `renderProps.emit("press")` [examples/solid/src/lib/components/Button.tsx:33-33]() using variant styles resolved through the `variant()` accessor [examples/solid/src/lib/components/Button.tsx:28-28]().
*   **Card Component**: Manages layout containers with optional `title` and `subtitle` props alongside nested `renderProps.children` [examples/solid/src/lib/components/Card.tsx:19-42]().
*   **Input Component**: Implements two-way data binding via the `useBoundProp` hook, synchronizing local input values with the global state store [examples/solid/src/lib/components/Input.tsx:10-13]().

### Catalog and Action Handling

The catalog defines component definitions for `Stack`, `Card`, `Text`, `Button`, `Badge`, `ListItem`, and `Input` along with their Zod-validated props [examples/solid/src/lib/catalog.ts:4-69](). Actions like `increment`, `decrement`, `reset`, and `toggleItem` are defined with their expected parameters [examples/solid/src/lib/catalog.ts:70-89]().

In `DemoRenderer.tsx`, actions are implemented using `useStateStore` [examples/solid/src/DemoRenderer.tsx:12-40]():
*   **increment**: Updates the `/count` path in the state store by incrementing the current value [examples/solid/src/DemoRenderer.tsx:15-17]().
*   **toggleItem**: Maps over `/todos` and toggles the completion status of an item at a given index [examples/solid/src/DemoRenderer.tsx:27-39]().

### Provider Tree

The root component wraps the application in a `StateProvider` initialized with `demoSpec.state` [examples/solid/src/App.tsx:5-13](). The renderer layer (`DemoRenderer`) further composes `ActionProvider`, `VisibilityProvider`, and `ValidationProvider` [examples/solid/src/DemoRenderer.tsx:43-49]().

Sources: [examples/solid/src/lib/catalog.ts:4-90](), [examples/solid/src/DemoRenderer.tsx:11-51](), [examples/solid/src/lib/components/Button.tsx:27-47](), [examples/solid/src/App.tsx:5-13]()

---

## Vite-Renderers Multi-Framework Example

The `vite-renderers` example showcases cross-framework spec compatibility by taking an identical JSON specification (`demoSpec`) and rendering it across React, Vue, Svelte, and SolidJS within a single Vite workspace.

### Multi-Renderer Architecture

This architecture decouples the platform-agnostic UI spec and catalog definitions from the framework-specific rendering registries.

Diagram: Multi-Renderer Architecture Mapping

```mermaid
graph TD
    subgraph "PlatformAgnosticSpace"
        CATALOG["defineCatalog()"]
        SPEC["demoSpec (examples/vite-renderers/src/spec.ts)"]
    end

    subgraph "FrameworkRegistries"
        REG_REACT["@json-render/react: defineRegistry()"]
        REG_VUE["@json-render/vue: defineRegistry()"]
        REG_SVELTE["@json-render/svelte: defineRegistry()"]
        REG_SOLID["@json-render/solid: defineRegistry()"]
    end

    subgraph "VitePlugins"
        V_REACT["@vitejs/plugin-react"]
        V_VUE["@vitejs/plugin-vue"]
        V_SVELTE["@sveltejs/vite-plugin-svelte"]
        V_SOLID["vite-plugin-solid"]
    end

    CATALOG --> SPEC
    SPEC --> REG_REACT
    SPEC --> REG_VUE
    SPEC --> REG_SVELTE
    SPEC --> REG_SOLID

    REG_REACT --> V_REACT
    REG_VUE --> V_VUE
    REG_SVELTE --> V_SVELTE
    REG_SOLID --> V_SOLID
```

Sources: [examples/vite-renderers/package.json:12-34](), [examples/vite-renderers/src/spec.ts:4-129]()

### Dependencies Overview

The `vite-renderers` project incorporates dependencies for all four supported web frameworks side-by-side.

| Framework | Core Package | Renderer Package | Vite Plugin |
| :--- | :--- | :--- | :--- |
| **React** | `react` ^19.2.4 [examples/vite-renderers/package.json:18-18]() | `@json-render/react` [examples/vite-renderers/package.json:14-14]() | `@vitejs/plugin-react` [examples/vite-renderers/package.json:29-29]() |
| **Vue** | `vue` ^3.5.29 [examples/vite-renderers/package.json:22-22]() | `@json-render/vue` [examples/vite-renderers/package.json:17-17]() | `@vitejs/plugin-vue` [examples/vite-renderers/package.json:30-30]() |
| **Svelte** | `svelte` ^5.49.2 [examples/vite-renderers/package.json:21-21]() | `@json-render/svelte` [examples/vite-renderers/package.json:16-16]() | `@sveltejs/vite-plugin-svelte` [examples/vite-renderers/package.json:26-26]() |
| **SolidJS** | `solid-js` ^1.9.11 [examples/vite-renderers/package.json:20-20]() | `@json-render/solid` [examples/vite-renderers/package.json:15-15]() | `vite-plugin-solid` [examples/vite-renderers/package.json:33-33]() |

Sources: [examples/vite-renderers/package.json:12-34]()

### Data Flow: Specification to Multi-Framework Output

The single specification `demoSpec` defines tree nodes (`Stack`, `Text`, `Button`, `Card`, `Badge`, `ListItem`), initial state values (`renderer`, `count`, `todos`), and actions (`increment`, `decrement`, `reset`, `toggleItem`) [examples/vite-renderers/src/spec.ts:4-129](). Each target framework consumes this identical specification via its respective `<Renderer>` component.

Diagram: Cross-Framework Spec Execution Flow

```mermaid
sequenceDiagram
    participant DemoSpec as "demoSpec (examples/vite-renderers/src/spec.ts)"
    participant ReactRenderer as "@json-render/react Renderer"
    participant VueRenderer as "@json-render/vue Renderer"
    participant SvelteRenderer as "@json-render/svelte Renderer"
    participant SolidRenderer as "@json-render/solid Renderer"

    Note over DemoSpec: "Spec Object with Root, Elements, and State"

    DemoSpec->>ReactRenderer: Pass spec to <Renderer />
    ReactRenderer->>ReactRenderer: Resolve via React defineRegistry()
    ReactRenderer-->>DemoSpec: Render React Output

    DemoSpec->>VueRenderer: Pass spec to <Renderer />
    VueRenderer->>VueRenderer: Resolve via Vue defineRegistry()
    VueRenderer-->>DemoSpec: Render Vue Output

    DemoSpec->>SvelteRenderer: Pass spec to <Renderer />
    SvelteRenderer->>SvelteRenderer: Resolve via Svelte defineRegistry()
    SvelteRenderer-->>DemoSpec: Render Svelte Output

    DemoSpec->>SolidRenderer: Pass spec to <Renderer />
    SolidRenderer->>SolidRenderer: Resolve via Solid defineRegistry()
    SolidRenderer-->>DemoSpec: Render Solid Output
```

Sources: [examples/vite-renderers/package.json:12-34](), [examples/vite-renderers/src/spec.ts:4-129]()

---

# Page: Stripe App Example

# Stripe App Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/stripe-app/api/package.json](examples/stripe-app/api/package.json)
- [examples/stripe-app/drawer-app/CHANGELOG.md](examples/stripe-app/drawer-app/CHANGELOG.md)
- [examples/stripe-app/drawer-app/src/lib/config.ts](examples/stripe-app/drawer-app/src/lib/config.ts)
- [examples/stripe-app/fullpage-app/CHANGELOG.md](examples/stripe-app/fullpage-app/CHANGELOG.md)
- [examples/stripe-app/fullpage-app/src/lib/config.ts](examples/stripe-app/fullpage-app/src/lib/config.ts)

</details>



## Purpose and Scope

This document describes the Stripe App example applications that demonstrate `json-render` integration with Stripe's UI Extensions platform. The example consists of two UI extension applications (`drawer-app` and `fullpage-app`) and a shared API backend (`stripe-app-api`) that provides AI-powered UI generation. These examples show how `json-render` builds dynamic, AI-generated interfaces within Stripe's constrained extension environment using `@stripe/ui-extension-sdk` compatible components.

Sources: [examples/stripe-app/api/package.json:1-24](), [examples/stripe-app/drawer-app/src/lib/config.ts:1-2]()

## Architecture Overview

The Stripe App example implements a client-server architecture where Stripe UI Extensions act as rendering clients and a Next.js API server provides AI-generated specifications via HTTP.

Title: Stripe App System Architecture
```mermaid
graph TB
    subgraph "StripeDashboardEnvironment"
        DrawerApp["drawer-app"]
        FullpageApp["fullpage-app"]
    end
    
    subgraph "APIBackend"
        StripeApi["stripe-app-api"]
        GenerateRoute["/api/generate"]
    end
    
    subgraph "JsonRenderCore"
        Core["@json-render/core"]
        ReactRenderer["@json-render/react"]
    end
    
    subgraph "ExternalServices"
        AIGateway["AI Gateway"]
    end
    
    DrawerApp -->|"HTTP Request"| StripeApi
    FullpageApp -->|"HTTP Request"| StripeApi
    
    StripeApi --> GenerateRoute
    GenerateRoute --> AIGateway
    GenerateRoute --> Core
    
    DrawerApp --> ReactRenderer
    FullpageApp --> ReactRenderer
    ReactRenderer --> Core
```

Sources: [examples/stripe-app/api/package.json:1-24](), [examples/stripe-app/drawer-app/src/lib/config.ts:1-2](), [examples/stripe-app/fullpage-app/src/lib/config.ts:1-2]()

## Component Catalog and Constrained Environment

Both the drawer and fullpage applications utilize the `json-render` core and react packages to bridge the gap between AI-generated specs and the Stripe UI Extension SDK. Stripe UI Extensions execute in a sandboxed environment where standard DOM elements are unavailable. The `@json-render/react` registry maps AI-generated components to primitives provided by `@stripe/ui-extension-sdk`.

| Package | Version | Role |
|---------|---------|------|
| `@json-render/core` | `0.16.0` | Spec validation and schema management |
| `@json-render/react` | `0.16.0` | React rendering logic and context providers |
| `@stripe/ui-extension-sdk` | `9.2.0-alpha.0` | Stripe UI primitives (Button, Box, etc.) |

Sources: [examples/stripe-app/drawer-app/CHANGELOG.md:7-9](), [examples/stripe-app/drawer-app/package.json:9-11](), [examples/stripe-app/fullpage-app/package.json:9-11]()

## API Backend Implementation

The API backend is a Next.js application that serves as the AI generation endpoint. It utilizes `@ai-sdk/gateway` and `ai` to stream UI specifications back to the Stripe extensions.

Title: Natural Language to Code Entity Space Mapping for Generation
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"]
        LLMOutput["LLM Stream"]
    end

    subgraph "CodeEntitySpace"
        ApiRoute["/api/generate"]
        NextServer["next"]
        AiSdk["ai"]
        Gateway["@ai-sdk/gateway"]
    end

    UserPrompt --> ApiRoute
    ApiRoute --> NextServer
    NextServer --> AiSdk
    AiSdk --> Gateway
    Gateway --> LLMOutput
```

**Configuration:**
- **Hostname:** `stripe-api-demo.json-render.localhost` [examples/stripe-app/drawer-app/src/lib/config.ts:2]()
- **Port (Dev):** Managed by `portless` on port `1355` [examples/stripe-app/api/package.json:8]().
- **Port (Production):** `3001` [examples/stripe-app/api/package.json:10]().

Sources: [examples/stripe-app/api/package.json:1-18](), [examples/stripe-app/drawer-app/src/lib/config.ts:1-2](), [examples/stripe-app/fullpage-app/src/lib/config.ts:1-2]()

## Integration Flow

The data flow between the Stripe Dashboard and the `json-render` backend utilizes `API_GENERATE_URL` for communicating with the Next.js server.

Title: Stripe Extension Request Lifecycle
```mermaid
sequenceDiagram
    participant User
    participant Ext as "stripe-extension"
    participant API as "stripe-app-api"
    participant AI as "AI Gateway"
    
    User->>Ext: "Trigger Action"
    Ext->>API: "POST /api/generate"
    Note right of Ext: Uses API_GENERATE_URL
    API->>AI: "Request UI Spec"
    AI-->>API: "Stream JSONL Patches"
    API-->>Ext: "Stream UI Updates"
    Ext->>Ext: "Render via @json-render/react"
```

Sources: [examples/stripe-app/drawer-app/src/lib/config.ts:1-2](), [examples/stripe-app/fullpage-app/src/lib/config.ts:1-2](), [examples/stripe-app/api/package.json:7-10]()

## Development Workflow

### Portless Integration
The project uses `portless` to provide a consistent local development URL (`stripe-api-demo.json-render.localhost`). This satisfies requirements for Stripe UI extensions communicating with local backends over custom domains within the Stripe Dashboard sandbox.

```bash
# examples/stripe-app/api/package.json
"dev": "portless stripe-api-demo.json-render next dev"
```

### Setup and Deployment
1. **Prerequisites**: Install `portless` globally (`npm i -g portless`) [examples/stripe-app/api/package.json:7]().
2. **Start API**: Run `pnpm dev` in the `examples/stripe-app/api` directory [examples/stripe-app/api/package.json:8]().
3. **Configure Extensions**: The `API_GENERATE_URL` in `src/lib/config.ts` points to the `portless` address [examples/stripe-app/drawer-app/src/lib/config.ts:1-2]().
4. **Stripe CLI**: Use the Stripe CLI to preview the drawer or fullpage app within the Stripe Dashboard.

Sources: [examples/stripe-app/api/package.json:7-10](), [examples/stripe-app/drawer-app/src/lib/config.ts:1-2](), [examples/stripe-app/fullpage-app/src/lib/config.ts:1-2]()

## Technical Dependencies

| Package | Role | Version |
|---------|------|---------|
| `next` | API Framework | `^16.1.6` |
| `ai` | AI Streaming | `^6.0.91` |
| `@ai-sdk/gateway` | LLM Orchestration | `^3.0.50` |
| `@json-render/core` | Spec Engine | `0.16.0` |
| `@json-render/react` | Rendering Layer | `0.16.0` |
| `@stripe/ui-extension-sdk` | Stripe UI Kit | `9.2.0-alpha.0` |

Sources: [examples/stripe-app/api/package.json:13-15](), [examples/stripe-app/drawer-app/CHANGELOG.md:7-9](), [examples/stripe-app/fullpage-app/package.json:9-11]()

---

# Page: 3D, Game Engine and GSplat Examples

# 3D, Game Engine and GSplat Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/examples.ts](apps/web/lib/examples.ts)
- [examples/game-engine/components/game/game-primitives.tsx](examples/game-engine/components/game/game-primitives.tsx)
- [examples/game-engine/components/game/media-plane.tsx](examples/game-engine/components/game/media-plane.tsx)
- [examples/gsplat/app/GaussianSplatViewer.tsx](examples/gsplat/app/GaussianSplatViewer.tsx)
- [examples/gsplat/app/gsplat.d.ts](examples/gsplat/app/gsplat.d.ts)
- [examples/gsplat/app/layout.tsx](examples/gsplat/app/layout.tsx)
- [examples/gsplat/app/page.tsx](examples/gsplat/app/page.tsx)
- [examples/gsplat/app/scenes/_helpers.ts](examples/gsplat/app/scenes/_helpers.ts)
- [examples/gsplat/app/scenes/bicycle.ts](examples/gsplat/app/scenes/bicycle.ts)
- [examples/gsplat/app/scenes/bonsai.ts](examples/gsplat/app/scenes/bonsai.ts)
- [packages/react-three-fiber/README.md](packages/react-three-fiber/README.md)
- [packages/react-three-fiber/src/catalog.ts](packages/react-three-fiber/src/catalog.ts)
- [packages/react-three-fiber/src/components.tsx](packages/react-three-fiber/src/components.tsx)

</details>



This page documents the 3D rendering capabilities within `json-render`, focusing on the `game-engine`, `react-three-fiber`, `react-three-fiber-gsplat`, and `gsplat` examples. These examples showcase how `json-render` can be used to define and render complex 3D scenes, integrate physics, manage AI-driven characters, handle model uploads, and display Gaussian splat scenes [apps/web/lib/examples.ts:103-126]().

Sources: [apps/web/lib/examples.ts:103-126]()

## `@json-render/react-three-fiber`

The `@json-render/react-three-fiber` package provides a renderer for React Three Fiber, allowing JSON specifications to define 3D scenes. It includes 19 built-in components for meshes, lights, models, environments, text, cameras, and controls [packages/react-three-fiber/README.md:1-5]().

### Installation & Usage

To use the React Three Fiber renderer, install the required dependencies:
```bash
npm install @json-render/react-three-fiber @json-render/core @json-render/react @react-three/fiber @react-three/drei three zod
```
Sources: [packages/react-three-fiber/README.md:9-11]()

The core workflow involves defining a catalog with `threeComponentDefinitions` and registering their implementations via `threeComponents` [packages/react-three-fiber/README.md:16-45]().

**React Three Fiber Rendering Flow**
```mermaid
graph TD
    CatalogDef["threeComponentDefinitions"] -- "defines schemas" --> Catalog["defineCatalog()"]
    R3FImpl["threeComponents"] -- "provides components" --> Registry["defineRegistry()"]
    Catalog -- "spec schema" --> Renderer["ThreeCanvas"]
    Registry -- "component map" --> Renderer
    Spec["JSONSpec"] -- "rendered by" --> Renderer
    Renderer -- "outputs" --> ThreeDScene["3DScene"]
```
Sources: [packages/react-three-fiber/README.md:16-54](), [packages/react-three-fiber/src/catalog.ts:15-235]()

### Components and Primitives

The package provides primitives, lights, containers, models, environment tools, and camera controls [packages/react-three-fiber/README.md:57-71]().

| Component | Description | Key Props |
| :--- | :--- | :--- |
| `Box` | Box mesh (default 1x1x1) | `width`, `height`, `depth`, `material` |
| `Sphere` | Sphere mesh | `radius`, `widthSegments`, `heightSegments`, `material` |
| `Cylinder` | Cylinder mesh | `radiusTop`, `radiusBottom`, `height`, `material` |
| `Cone` | Cone mesh | `radius`, `height`, `material` |
| `Torus` | Torus (donut) mesh | `radius`, `tube`, `material` |
| `Plane` | Flat plane mesh | `width`, `height`, `material` |
| `Capsule` | Capsule mesh | `radius`, `length`, `material` |
Sources: [packages/react-three-fiber/src/catalog.ts:20-140](), [packages/react-three-fiber/src/components.tsx:100-221]()

Sources: [packages/react-three-fiber/README.md:1-75](), [packages/react-three-fiber/src/catalog.ts:1-235](), [packages/react-three-fiber/src/components.tsx:1-221]()

## Game Engine Example

The Game Engine example demonstrates an advanced integration of `@json-render/react-three-fiber` with real-time physics via `@react-three/rapier` [examples/game-engine/components/game/game-primitives.tsx:5-6](), LLM-driven editing, and asset management [apps/web/lib/examples.ts:103-110]().

### Physics and Game Primitives

The `game-engine` project defines specialized game primitives (`GameBox`, `GameSphere`, `GameCylinder`, `GameCone`) wrapped in `PhysicsWrapper` components [examples/game-engine/components/game/game-primitives.tsx:61-112]().

- **PhysicsWrapper**: Checks `isPlaying` and `physics.colliderType` from `useEditorStore` to conditionally wrap meshes in `RigidBody` components [examples/game-engine/components/game/game-primitives.tsx:77-111]().
- **Material Builder**: `buildMaterialProps` translates simplified material objects into standard Three.js material configurations [examples/game-engine/components/game/game-primitives.tsx:46-59]().
- **Damage System**: Collisions trigger damage events against `useEditorStore` if damage properties are active [examples/game-engine/components/game/game-primitives.tsx:101-107]().

**Natural Language to Physics Entity Flow**
```mermaid
graph TD
    UserPrompt["UserPrompt"] -- "API Generation" --> AIStream["useUIStream()"]
    AIStream -- "patches" --> EditorStore["useEditorStore()"]
    EditorStore -- "renders component" --> GameSphere["GameSphere"]
    GameSphere -- "wraps in" --> PhysicsWrapper["PhysicsWrapper"]
    PhysicsWrapper -- "instantiates" --> RigidBody["RigidBody"]
```
Sources: [examples/game-engine/components/game/game-primitives.tsx:7-111]()

### Media Plane Integration

The `MediaPlane` component enables rendering images and video textures directly onto 3D surfaces in the game world [examples/game-engine/components/game/media-plane.tsx:22-33]().

- **Video & Image Textures**: Instantiates `THREE.VideoTexture` or `THREE.TextureLoader` depending on the `mediaType` prop [examples/game-engine/components/game/media-plane.tsx:40-63]().
- **Lifecycle Management**: Cleans up video elements and disposes of textures on unmount [examples/game-engine/components/game/media-plane.tsx:52-56]().

Sources: [examples/game-engine/components/game/game-primitives.tsx:1-261](), [examples/game-engine/components/game/media-plane.tsx:1-93]()

## Gaussian Splatting Examples (`gsplat` & `react-three-fiber-gsplat`)

The Gaussian splatting examples explore high-fidelity neural radiance field rendering using Hugging Face's standalone `gsplat.js` library [examples/gsplat/app/GaussianSplatViewer.tsx:4-136]() and its React Three Fiber composition (`react-three-fiber-gsplat`).

### Standalone Gaussian Splat Viewer

The `gsplat` example implements `GaussianSplatViewer` which manages WebGL contexts, camera parameters, orbit controls, and progress indicators for loading `.splat` assets [examples/gsplat/app/GaussianSplatViewer.tsx:137-224]().

- **Splat Scene Definition**: Scenes are configured via helper objects containing viewer settings and URL sources [examples/gsplat/app/scenes/_helpers.ts:1-24](), such as the `bicycle` [examples/gsplat/app/scenes/bicycle.ts:3-40]() and `bonsai` [examples/gsplat/app/scenes/bonsai.ts:3-40]() scenes.
- **Focal Length Conversion**: Converts vertical field of view (`fov`) degrees into camera focal lengths (`fx`, `fy`) for correct projection [examples/gsplat/app/GaussianSplatViewer.tsx:106-108](), [examples/gsplat/app/GaussianSplatViewer.tsx:190-194]().

**Gaussian Splat Initialization Flow**
```mermaid
graph TD
    SceneConfig["bicycle.ts"] -- "passes splat URL" --> GaussianSplatViewer["GaussianSplatViewer"]
    GaussianSplatViewer -- "creates" --> SplatScene["Splat.Scene()"]
    GaussianSplatViewer -- "creates" --> SplatCamera["Splat.Camera()"]
    GaussianSplatViewer -- "creates" --> SplatRenderer["Splat.WebGLRenderer()"]
    SplatRenderer -- "mounts canvas" --> DOMContainer["containerRef"]
    GaussianSplatViewer -- "attaches" --> OrbitControls["Splat.OrbitControls()"]
```
Sources: [examples/gsplat/app/GaussianSplatViewer.tsx:161-223](), [examples/gsplat/app/scenes/bicycle.ts:3-40]()

Sources: [examples/gsplat/app/GaussianSplatViewer.tsx:1-421](), [examples/gsplat/app/scenes/_helpers.ts:1-24](), [examples/gsplat/app/scenes/bicycle.ts:1-41](), [examples/gsplat/app/scenes/bonsai.ts:1-41]()

---

# Page: CLI, MCP and Website Builder Examples

# CLI, MCP and Website Builder Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/ink-chat/src/app.tsx](examples/ink-chat/src/app.tsx)
- [examples/ink-chat/src/tools.ts](examples/ink-chat/src/tools.ts)
- [examples/mcp/CHANGELOG.md](examples/mcp/CHANGELOG.md)
- [examples/mcp/package.json](examples/mcp/package.json)
- [packages/ink/README.md](packages/ink/README.md)
- [packages/ink/src/catalog.ts](packages/ink/src/catalog.ts)
- [packages/ink/src/components/standard.tsx](packages/ink/src/components/standard.tsx)
- [packages/ink/src/renderer.tsx](packages/ink/src/renderer.tsx)
- [packages/next/package.json](packages/next/package.json)
- [skills/ink/SKILL.md](skills/ink/SKILL.md)

</details>



This page documents three distinct examples within the `json-render` repository that showcase its versatility across different application types: a Command Line Interface (CLI) chat application (`examples/ink-chat`), a Model Context Protocol (MCP) server (`examples/mcp`), and a Next.js website builder (`@json-render/next`).

Sources: [packages/next/package.json:1-70](), [examples/mcp/package.json:1-34](), [examples/ink-chat/src/app.tsx:1-50]()

---

## Ink CLI Example

The **Ink CLI Example** (found in `examples/ink-chat`) demonstrates a terminal-based AI chat agent that renders rich, interactive user interfaces directly in the command line using `@json-render/ink`. It leverages the **AI SDK Gateway** to stream UI patches that update a terminal view in real-time.

### Overview

The application combines `ink` (a React-based terminal UI library) with the `json-render` ecosystem to create a "Terminal Generative UI" experience. Unlike traditional CLI tools that output static text, this example allows the AI to generate complex layouts like tables, progress bars, and interactive forms that users can navigate with keyboard inputs.

### Key Features
* **Streaming UI Patches**: Uses `createMixedStreamParser` from `@json-render/core` to parse LLM output containing both text and UI specifications [examples/ink-chat/src/app.tsx:6-10]().
* **Interactive Components**: Supports terminal-native inputs like `TextInput`, `Select`, `MultiSelect`, and `ConfirmInput` [examples/ink-chat/src/app.tsx:19-24]().
* **Tool Integration**: Includes tools for web search, weather, and Hacker News, which the AI then renders using rich components like `Table`, `Metric`, or `Sparkline` [examples/ink-chat/src/tools.ts:18-165]().
* **Wizard Mode**: A specialized rendering logic that steps through interactive components one-at-a-time to ensure a clean CLI user experience [examples/ink-chat/src/app.tsx:17-24]().

Sources: [examples/ink-chat/src/app.tsx:1-50](), [examples/ink-chat/src/tools.ts:1-165]()

### Architecture and Data Flow

The application follows a unidirectional data flow where the AI streams JSON patches, which are applied to a local `Spec` state and rendered via the `@json-render/ink` `Renderer`.

Title: Ink Chat Data Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        UserPrompt["User Input (useInput)"]
        LLM["AI Model (Claude via gateway)"]
    end

    subgraph "Code Entity Space"
        Catalog["catalog.ts (Definitions)"]
        StreamParser["createMixedStreamParser"]
        StateStore["createStateStore"]
        InkRenderer["@json-render/ink Renderer"]
        AppLogic["app.tsx (Main Loop)"]
    end

    UserPrompt -->|text| LLM
    Catalog -->|System Prompt| LLM
    LLM -->|Streamed JSONL| StreamParser
    StreamParser -->|applySpecPatch| StateStore
    StateStore -->|Spec Object| InkRenderer
    AppLogic -->|parsePatchLine| StreamParser
    InkRenderer -->|Terminal Output| UserPrompt
    InkRenderer -->|Action: advance/submit| AppLogic
```
Sources: [examples/ink-chat/src/app.tsx:92-110](), [packages/ink/src/renderer.tsx:165-230](), [examples/ink-chat/src/app.tsx:6-12]()

### Implementation Details

#### Interactive Component Wizard
To prevent the terminal from becoming cluttered with multiple interactive inputs at once, the example defines `WIZARD_TYPES`. The application logic filters the spec to show only one interactive element at a time, providing "hints" for navigation via `getStepHint` [examples/ink-chat/src/app.tsx:71-85]().

| Component Type | Event Trigger | Advance Action |
| :--- | :--- | :--- |
| `Select` | `change` | Auto-advance to next step [examples/ink-chat/src/app.tsx:55-56]() |
| `TextInput` | `submit` | Advance on Enter [examples/ink-chat/src/app.tsx:57-59]() |
| `MultiSelect` | `submit` | Advance on Enter [examples/ink-chat/src/app.tsx:58-60]() |
| `ConfirmInput` | `confirm`/`deny` | Advance on selection [examples/ink-chat/src/app.tsx:61-64]() |

Sources: [examples/ink-chat/src/app.tsx:51-68](), [examples/ink-chat/src/app.tsx:71-85]()

#### Rendering Pipeline
The `ElementRenderer` in `@json-render/ink` is responsible for transforming a `UIElement` into an Ink component. It handles:
1. **Visibility**: Evaluates `element.visible` conditions [packages/ink/src/renderer.tsx:192-195]().
2. **Prop Resolution**: Resolves expressions like `$state` or `$item` into concrete values [packages/ink/src/renderer.tsx:237-240]().
3. **Event Binding**: Maps events (like `change`) to action bindings that call `execute` from the `ActionProvider` [packages/ink/src/renderer.tsx:201-230]().

Sources: [packages/ink/src/renderer.tsx:165-250]()

### Component Mapping

Title: Ink Component Mapping
```mermaid
classDiagram
    class Layout {
        Box
        Spacer
        Newline
    }
    class Content {
        Text
        Heading
        Badge
        Spinner
        ProgressBar
        Metric
    }
    class DataDisplay {
        Table
        KeyValue
        Sparkline
        BarChart
        Timeline
    }
    class Interactive {
        TextInput
        Select
        MultiSelect
        ConfirmInput
        Tabs
    }

    Layout <|-- Box
    Content <|-- Heading
    DataDisplay <|-- Table
    Interactive <|-- Select
```
Sources: [packages/ink/src/catalog.ts:13-214](), [packages/ink/src/components/standard.tsx:15-240]()

---

## MCP Server Example

The **MCP Server Example** (found in `examples/mcp`) demonstrates how to integrate `json-render` with the Model Context Protocol (MCP) to build AI-powered applications that can run within various AI environments like Claude, ChatGPT, Cursor, or VS Code. This example uses `@json-render/mcp` to generate a single-file HTML application.

### Overview

The MCP example showcases a server-side application that generates a full HTML page containing a `json-render` application. This HTML is then served to an MCP client, allowing the AI to interact with and render rich UIs.

### Key Features
* **Single-File HTML Output**: The application is bundled into a single HTML file using `vite-plugin-singlefile` [examples/mcp/package.json:32](), making it easy to deploy to MCP environments.
* **`@json-render/mcp` Integration**: Utilizes the `@json-render/mcp` package to build the HTML application, which includes the `json-render` runtime and the specified UI catalog [examples/mcp/package.json:14]().
* **Vite Build Process**: Uses Vite for bundling, allowing for efficient development and production builds [examples/mcp/package.json:7]().
* **Standard `json-render` Components**: Leverages `@json-render/react` and `@json-render/shadcn` for UI components within the generated application [examples/mcp/package.json:15-16]().

Sources: [examples/mcp/package.json:1-34]()

### Implementation Architecture

Title: MCP Server Architecture Flow
```mermaid
graph TD
    subgraph "Natural Language Space"
        ClientReq["MCP Client Request (Cursor / Claude)"]
    end

    subgraph "Code Entity Space"
        ServerScript["server.ts (tsx script)"]
        ViteBuilder["vite build (singlefile)"]
        HtmlOutput["Single-File HTML App"]
        McpPackage["@json-render/mcp runtime"]
    end

    ClientReq -->|stdio / HTTP| ServerScript
    ServerScript -->|Bundles| ViteBuilder
    ViteBuilder -->|Generates| HtmlOutput
    HtmlOutput -->|Embeds| McpPackage
    McpPackage -->|Renders UI| ClientReq
```
Sources: [examples/mcp/package.json:7-14](), [examples/mcp/CHANGELOG.md:1-12]()

---

## Next.js Website Builder Example

The `@json-render/next` package (used in examples like `next-website-builder`) enables the generation of full Next.js applications, including routes, layouts, metadata, and server-side rendering (SSR), directly from `json-render` specifications.

### Overview

The `@json-render/next` package transforms `json-render` specs into a complete Next.js application. This allows AI models to generate multi-page websites with dynamic content and routing, leveraging Next.js's capabilities for performance and SEO.

### Key Features
* **Full Next.js Application Generation**: Generates entire Next.js applications, not just individual components [packages/next/package.json:5]().
* **Routing and Pages**: Supports defining routes and pages within the `json-render` spec, which are then translated into Next.js routing structures.
* **Metadata and SSR**: Integrates with Next.js features like `generateMetadata` and server-side rendering for rich, dynamic web experiences.
* **Component Reusability**: Builds upon `@json-render/react` to render React components within the Next.js framework [packages/next/package.json:58]().

Sources: [packages/next/package.json:1-70]()

### Implementation Details

The `@json-render/next` package provides a `server` entry point [packages/next/package.json:41-45]() used for server-side operations such as generating the Next.js application structure or handling data fetching for SSR. The main entry point [packages/next/package.json:35-40]() provides client-side rendering capabilities.

The package's architecture relies on mapping declarative UI specifications into Next.js's file-system-based routing and component hierarchy, facilitating full-stack app composition from generated JSON specs.

Sources: [packages/next/package.json:5](), [packages/next/package.json:35-45]()

---

# Page: Component Development

# Component Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/render/catalog.ts](apps/web/lib/render/catalog.ts)
- [apps/web/lib/render/registry.tsx](apps/web/lib/render/registry.tsx)
- [packages/core/src/props.test.ts](packages/core/src/props.test.ts)
- [packages/core/src/props.ts](packages/core/src/props.ts)

</details>



This page serves as a high-level guide for creating custom components in `json-render`, covering the separation between the catalog definition and registry implementation. 

For detailed tutorials on defining schemas and implementing registry components, see [Creating Custom Components](#16.1). For guidelines on prop design, AI-facing descriptions, and performance, see [Component Best Practices](#16.2).

---

## Component Development Lifecycle

Components in `json-render` follow a two-phase architecture: the **catalog** (which defines the schema, descriptions, and contract for the AI) and the **registry** (which maps those definitions to concrete framework implementations) [packages/core/README.md:49-75]().

The following diagram bridges the gap between the natural language requirements used by the AI and the code entities defined in the registry.

Title: "Component Development Flow (Natural Language to Code)"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        DESC[""description string""]
        RULES[""PLAYGROUND_RULES""]
        PROMPT_GEN[""catalog.prompt()""]
    end

    subgraph "CodeEntitySpace"
        CAT[""defineCatalog()""]
        REG[""defineRegistry()""]
        Z_SCHEMA[""Zod Schema""]
        COMP_IMPL[""ComponentRenderer""]
        EMIT[""emit(event)""]
        BOUND[""useBoundProp()""]
    end
    
    CAT --> Z_SCHEMA
    CAT --> DESC
    DESC --> PROMPT_GEN
    RULES --> PROMPT_GEN
    
    REG --> COMP_IMPL
    Z_SCHEMA -.->|"Type Inference"| COMP_IMPL
    
    COMP_IMPL -->|"Interaction"| EMIT
    COMP_IMPL -->|"Two-way Binding"| BOUND
    
    subgraph "RuntimePipeline"
        SPEC[""Spec Object""]
        RENDERER[""Renderer Component""]
        UI[""Final UI""]
    end
    
    PROMPT_GEN -.->|"LLM Output"| SPEC
    SPEC --> RENDERER
    REG --> RENDERER
    RENDERER --> UI
```

Sources: [packages/core/README.md:49-75](), [apps/web/lib/render/registry.tsx:114-115](), [apps/web/app/api/generate/route.ts:16-27]()

---

## Defining Components in the Catalog

The catalog establishes the strict contract between the AI model and your application [apps/web/lib/render/catalog.ts:1-14](). Each component entry requires a Zod schema for props validation and a clear natural language description to guide the LLM [apps/web/lib/render/catalog.ts:17-28](). Optional metadata such as `slots`, `events`, and `example` payloads can also be provided [apps/web/lib/render/catalog.ts:24-27]().

For a complete tutorial on writing Zod schemas, designing slots, and declaring events, see [Creating Custom Components](#16.1).

Sources: [apps/web/lib/render/catalog.ts:14-28](), [packages/react/README.md:13-50]()

---

## Implementing Components in the Registry

The registry connects catalog definitions to executable code using type inference via `defineRegistry` [apps/web/lib/render/registry.tsx:114-115](). Components receive resolved props, children elements, and an `emit` callback for action handling [packages/core/src/props.ts:33-47](), [skills/react/SKILL.md:150-156]().

For guidelines on using hooks like `useBoundProp` and type-safe component binding, see [Creating Custom Components](#16.1).

Sources: [apps/web/lib/render/registry.tsx:114-152](), [packages/core/src/props.ts:33-47](), [skills/react/SKILL.md:150-167]()

---

## Platform-Specific Implementation

Because `json-render` separates the abstract `Spec` from concrete renderers, the same catalog definitions can target completely different rendering engines [packages/core/README.md:13-16]().

Title: "Cross-Platform Component Mapping"
```mermaid
graph LR
    subgraph "SharedCatalog"
        CAT[""Catalog (Zod + Descriptions)""]
    end

    subgraph "WebRegistry"
        W_REG[""@json-render/react""]
        W_COMP[""HTML/Tailwind (shadcn)""]
    end

    subgraph "TerminalRegistry"
        I_REG[""@json-render/ink""]
        I_COMP[""Ink (Yoga Layout)""]
    end

    subgraph "VideoRegistry"
        R_REG[""@json-render/remotion""]
        R_COMP[""Remotion Sequences""]
    end

    CAT --> W_REG
    W_REG --> W_COMP
    
    CAT --> I_REG
    I_REG --> I_COMP
    
    CAT --> R_REG
    R_REG --> R_COMP
```

Sources: [apps/web/lib/render/registry.tsx:114-234](), [packages/core/README.md:13-16]()

---

## Performance and Optimization

Optimizing component rendering involves memoization strategies and leveraging the core expression resolution engine before props reach the UI layer [packages/core/src/props.ts:165-192](), [packages/react/README.md:52-88](). 

For full guidelines on prop schema complexity, AI description tuning, and render performance best practices, see [Component Best Practices](#16.2).

Sources: [packages/core/src/props.ts:165-192](), [packages/react/README.md:52-88]()

---

## Child Pages

- **[Creating Custom Components](#16.1)**: Tutorial on defining components in the catalog and implementing them in the registry: Zod schemas, AI descriptions, slots, and events.
- **[Component Best Practices](#16.2)**: Guidelines for component design, prop schemas, AI-facing descriptions, example props, and render performance.

---

# Page: Creating Custom Components

# Creating Custom Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/lib/render/catalog.ts](apps/web/lib/render/catalog.ts)
- [apps/web/lib/render/registry.tsx](apps/web/lib/render/registry.tsx)
- [examples/dashboard/lib/render/catalog.ts](examples/dashboard/lib/render/catalog.ts)
- [examples/react-native/lib/render/catalog.ts](examples/react-native/lib/render/catalog.ts)
- [packages/core/src/props.test.ts](packages/core/src/props.test.ts)
- [packages/core/src/props.ts](packages/core/src/props.ts)
- [packages/react-native/src/catalog.ts](packages/react-native/src/catalog.ts)
- [packages/remotion/src/catalog.ts](packages/remotion/src/catalog.ts)

</details>



This page explains how to implement custom components by defining them in a `Catalog` and implementing them in a `Registry`. It covers Zod schema definitions, writing descriptions for AI optimization, slot definitions, and the data flow from spec to implementation.

---

## The Catalog-Registry Pattern

Custom components are split into two distinct entities to maintain a separation between the AI's understanding of the UI and the platform-specific implementation:

1.  **Catalog**: The "Contract". Defines the schema, descriptions, and examples for the AI. This is server-safe and used for prompt generation [apps/web/lib/render/catalog.ts:1-13]().
2.  **Registry**: The "Implementation". Maps the component names defined in the catalog to actual UI code (React, Vue, etc.) [apps/web/lib/render/registry.tsx:114-115]().

### Data Flow: Spec to Component

```mermaid
graph TB
    subgraph "Natural Language Space (AI)"
        UserPrompt["'Create a user card'"]
        CatalogDef["Catalog Definition<br/>(apps/web/lib/render/catalog.ts)"]
    end
    
    subgraph "Code Entity Space (Pipeline)"
        Spec["JSON Spec<br/>{ type: 'Card', props: {...} }"]
        REP["resolvePropValue()<br/>(packages/core/src/props.ts)"]
        Registry["defineRegistry()<br/>(apps/web/lib/render/registry.tsx)"]
    end
    
    subgraph "Implementation Space (UI)"
        Comp["React Component Implementation"]
    end
    
    UserPrompt --> CatalogDef
    CatalogDef --> Spec
    Spec --> REP
    REP --> Registry
    Registry --> Comp
```

**Sources:** [apps/web/lib/render/catalog.ts:1-13](), [packages/core/src/props.ts:165-196](), [apps/web/lib/render/registry.tsx:114-115]()

---

## 1. Defining the Catalog

The catalog uses Zod to define the "vocabulary" available to the AI.

### Zod Schema Definition
Schemas should be kept simple to ensure high AI reliability. Use `nullable()` for optional fields to satisfy strict JSON Schema requirements, as `additionalProperties: false` is enforced in strict mode [apps/web/lib/render/catalog.ts:11-23]().

```typescript
// Example from apps/web/lib/render/catalog.ts
export const playgroundCatalog = defineCatalog(schema, {
  components: {
    Card: {
      props: z.object({
        title: z.string().nullable(),
        description: z.string().nullable(),
        maxWidth: z.enum(["sm", "md", "lg", "full"]).nullable(),
        centered: z.boolean().nullable(),
      }),
      slots: ["default"],
      description: "Container card for content sections. Use for forms/content boxes, NOT for page headers.",
      example: { title: "Overview", description: "Your account summary" },
    },
  }
});
```
**Sources:** [apps/web/lib/render/catalog.ts:11-28]()

### AI Descriptions and Examples
*   **Descriptions**: The `description` field is critical. It serves as the primary instruction for the LLM during prompt generation [apps/web/lib/render/catalog.ts:25-26](). It should include usage constraints and behavioral context.
*   **Examples**: The `example` field provides a reference for the LLM [apps/web/lib/render/catalog.ts:27-27](). If omitted, the system attempts to auto-generate examples from the Zod schema.
*   **Zod Introspection**: The catalog introspection functions analyze Zod types to build human-readable prop lists and rules for the AI.

**Sources:** [apps/web/lib/render/catalog.ts:25-27]()

### Slot and Event Definitions
*   **Slots**: Defines areas where children can be nested (e.g. `slots: ["default"]`) [apps/web/lib/render/catalog.ts:24-24]().
*   **Events**: Declares supported interactions (e.g., `events: ["change"]`) that the AI can bind to actions [apps/web/lib/render/catalog.ts:72-72]().

**Sources:** [apps/web/lib/render/catalog.ts:24-24](), [apps/web/lib/render/catalog.ts:72-72]()

---

## 2. Implementing the Registry

The registry maps catalog keys to framework-specific components using `defineRegistry` [apps/web/lib/render/registry.tsx:114-115]().

### Prop Resolution
Before props reach your component, they are resolved by the property resolution engine [packages/core/src/props.ts:34-48](). This handles:
*   `$state`: Values from the global store via path evaluation [packages/core/src/props.test.ts:45-50]().
*   `$item`: Data from a repeat scope [packages/core/src/props.test.ts:66-73]().
*   `$template`: String interpolation [packages/core/src/props.ts:28-31]().

### Component Implementation Structure

```mermaid
graph LR
    subgraph "Registry Entry"
        Registry["defineRegistry(catalog, { ... })<br/>(apps/web/lib/render/registry.tsx)"]
    end
    
    subgraph "Component Logic"
        Props["Resolved Props<br/>(packages/core/src/props.ts)"]
        Context["ComponentRenderProps<br/>(apps/web/lib/render/registry.tsx)"]
        Binding["useBoundProp()<br/>(apps/web/lib/render/registry.tsx)"]
    end
    
    Registry --> Props
    Registry --> Context
    Props --> Binding
```

**Sources:** [packages/core/src/props.ts:34-48](), [apps/web/lib/render/registry.tsx:6-9](), [apps/web/lib/render/registry.tsx:114-115]()

**Example Implementation:**
```tsx
// apps/web/lib/render/registry.tsx
Card: ({ props, children }) => {
  const maxWidthClass = props.maxWidth === "sm" ? "max-w-xs sm:min-w-[280px]" : "w-full";
  const centeredClass = props.centered ? "mx-auto" : "";
  return (
    <div className={`border border-border rounded-xl p-5 bg-card text-card-foreground shadow-sm overflow-hidden h-full flex flex-col ${maxWidthClass} ${centeredClass}`}>
      {(props.title || props.description) && (
        <div className="mb-4">
          {props.title && (
            <h3 className="font-semibold text-lg tracking-tight">
              {props.title}
            </h3>
          )}
          {props.description && (
            <p className="text-sm text-muted-foreground mt-1">
              {props.description}
            </p>
          )}
        </div>
      )}
      <div className="flex-1 flex flex-col gap-4 [&>:last-child]:mt-auto">
        {children}
      </div>
    </div>
  );
},
```

**Sources:** [apps/web/lib/render/registry.tsx:114-115](), [apps/web/lib/render/registry.tsx:118-152]()

---

## 3. Events and Two-Way Binding

### Event Handling
Components receive event emission and handling utilities via component render props [apps/web/lib/render/registry.tsx:114-115]().

```tsx
Button: ({ props, emit }) => (
  <Button onClick={() => emit("press")}>
    {props.label}
  </Button>
),
```

**Sources:** [apps/web/lib/render/registry.tsx:114-115]()

### Two-Way Binding
To sync UI state back to the global store, components use hooks like `useBoundProp` and `useFieldValidation` [apps/web/lib/render/registry.tsx:6-9]().

| Expression | Purpose | Target Prop |
| :--- | :--- | :--- |
| `$bindState` | Sync to global path | `value`, `checked` [packages/core/src/props.ts:39-40]() |
| `$bindItem` | Sync to array item field | Inside repeat scopes [packages/core/src/props.ts:40-41]() |

**Example with Validation:**
```tsx
Input: ({ props, bindings }) => {
  const [value, setValue] = useBoundProp(props.value, bindings?.value);
  const { error } = useFieldValidation(bindings?.value);

  return (
    <div>
      <Input value={value ?? ""} onChange={(e) => setValue(e.target.value)} />
      {error && <p className="text-red-500">{error}</p>}
    </div>
  );
},
```

**Sources:** [apps/web/lib/render/registry.tsx:6-9](), [packages/core/src/props.ts:34-48]()

---

# Page: Component Best Practices

# Component Best Practices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/spec-validator.test.ts](packages/core/src/spec-validator.test.ts)
- [packages/core/src/spec-validator.ts](packages/core/src/spec-validator.ts)
- [packages/react/README.md](packages/react/README.md)
- [packages/react/src/renderer.tsx](packages/react/src/renderer.tsx)
- [packages/react/src/schema.ts](packages/react/src/schema.ts)
- [skills/codegen/SKILL.md](skills/codegen/SKILL.md)
- [skills/image/SKILL.md](skills/image/SKILL.md)
- [skills/jotai/SKILL.md](skills/jotai/SKILL.md)
- [skills/mcp/SKILL.md](skills/mcp/SKILL.md)
- [skills/react-email/SKILL.md](skills/react-email/SKILL.md)
- [skills/react-native/SKILL.md](skills/react-native/SKILL.md)
- [skills/react-pdf/SKILL.md](skills/react-pdf/SKILL.md)
- [skills/react/SKILL.md](skills/react/SKILL.md)
- [skills/redux/SKILL.md](skills/redux/SKILL.md)
- [skills/svelte/SKILL.md](skills/svelte/SKILL.md)

</details>



This document provides guidelines and technical patterns for developing custom components within the `json-render` framework. It covers the design of prop schemas, implementation of registries, optimization for AI generation, and performance tuning.

## Purpose and Scope

High-quality component design is critical for ensuring that AI models (LLMs) can reliably generate functional interfaces. This page details:
- **Catalog Design**: Writing schemas and descriptions that LLMs understand.
- **Registry Implementation**: Technical details of the React rendering pipeline and mapping definitions to code.
- **AI Guardrails**: Implementing strict rules and schema constraints to guide AI output.
- **Performance**: Leveraging `React.memo`, `stabilizeRecord`, and efficient prop resolution.

Sources: [packages/react/src/schema.ts:1-101](), [packages/react/src/renderer.tsx:1-110]()

---

## Catalog Design and AI Optimization

The `Catalog` serves as the contract between the AI and the renderer. A well-designed catalog ensures the LLM selects the correct component and provides valid props.

### Description Quality and Example Props
Descriptions are injected into the system prompt to guide the LLM. They should include usage constraints and formatting hints [packages/react/src/schema.ts:35-54]().

| Feature | Best Practice | Example |
| :--- | :--- | :--- |
| **Component Description** | Define purpose and negative constraints (what NOT to use it for). | `"A card container. Use for forms/content boxes, NOT for page headers."` [packages/react/src/schema.ts:43]() |
| **Prop Descriptions** | Explain format, especially for complex objects like tables or arrays. | `'Data table. columns: header labels. rows: 2D array of cell strings...'` [packages/react/src/schema.ts:38-46]() |
| **Example Props** | Provide a "gold standard" object to help the LLM with few-shot learning. | `{ columns: ["Name", "Role"], rows: [["Alice", "Admin"]] }` [packages/react/src/schema.ts:45]() |

### Prop Schemas
Keep Zod schemas simple. Avoid deep unions or complex transformations within the catalog; handle that complexity inside the registry implementation instead [packages/react/src/schema.ts:38-39](). Use `.nullable()` for optional props to allow the LLM to omit them cleanly [packages/react/src/schema.ts:38-45]().

Sources: [packages/react/src/schema.ts:33-55](), [packages/react/README.md:15-50]()

---

## AI Guardrails and Validation Rules

To ensure generated UIs fit within specific application layouts and maintain data integrity, `json-render` integrates default rules and structural validation (`validateSpec`) [packages/core/src/spec-validator.ts:67-87]().

Key validation checks and guardrails enforced during generation and parsing:
- **Element Integrity**: Every child referenced in `children` or named `slots` must exist in the flat `elements` map [packages/core/src/spec-validator.ts:120-147]().
- **Field Placement**: Guard against placing `visible`, `on`, or `repeat` inside `props` instead of making them top-level element properties [packages/core/src/spec-validator.ts:176-202]().
- **Repeat Containers**: Elements using `repeat` must include at least one child element to serve as the repeated template [packages/core/src/spec-validator.ts:151-160]().

Sources: [packages/core/src/spec-validator.ts:1-202](), [packages/react/src/schema.ts:79-101]()

---

## Registry Implementation Patterns

The `Registry` maps catalog definitions to actual framework-agnostic or React component implementations [packages/react/README.md:57-87]().

### Implementation vs. Definition

Title: Catalog-Registry Bridge
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        P["User Prompt: 'Create a dashboard card'"]
        SB["System Prompt (catalog.prompt)"]
    end

    subgraph "CodeEntitySpace"
        DR["defineRegistry(catalog, ...)"]
        RE["Renderer (spec, registry)"]
        CC["Card Implementation Component"]
    end

    P --> SB
    SB -->|"LLM generates"| Spec["Spec (JSON)"]
    Spec --> RE
    RE --> DR
    DR --> CC
```

Sources: [packages/react/README.md:57-87](), [packages/react/src/schema.ts:33-55]()

### Handling Layout Props
In the registry, translate abstract enum props (like `sm`, `md`, `lg`) into platform-specific styles or layout classes [packages/react/README.md:60-87]().

```tsx
// Example: Translating abstract props in a React registry implementation
Card: ({ props, children }) => {
  const maxWidthClass =
    props.maxWidth === "sm" ? "max-w-xs" : props.maxWidth === "md" ? "max-w-sm" : "w-full";

  return (
    <div className={`border rounded-xl p-5 ${maxWidthClass}`}>
      {children}
    </div>
  );
}
```
Sources: [packages/react/README.md:60-87]()

---

## Performance and Optimization

### React.memo and ElementRenderer
The internal rendering engine uses `ElementRenderer` to process nodes efficiently and avoid unnecessary re-renders across the entire component tree when specific state values update [packages/react/src/renderer.tsx:189-221]().

Title: Rendering Lifecycle and Memoization
```mermaid
graph LR
    subgraph "StateManagement"
        Store["StateStore (Context)"]
        Watch["useStateStore()"]
    end

    subgraph "RenderingEngine"
        R["Renderer (spec)"]
        ER["ElementRenderer (memo)"]
        PRC["PropResolutionContext"]
    end

    Store --> Watch
    Watch --> ER
    R --> ER
    ER -->|"resolveElementProps"| PRC
    PRC -->|"Render"| Implementation["Component Implementation"]
```

The `stabilizeRecord` utility [packages/react/src/renderer.tsx:200-221]() is used internally to ensure that prop objects passed to memoized components remain referentially stable if their contents are shallowly equal, helping `React.memo` skip redundant re-renders.

Sources: [packages/react/src/renderer.tsx:189-221]()

### Efficient Prop Resolution
Prop resolution evaluates expressions right before component execution:
1.  **Context Construction**: A `PropResolutionContext` is assembled containing visibility states, repeat scopes (`$item`, `$index`), and `$computed` function maps [packages/react/src/renderer.tsx:23-37]().
2.  **Dynamic Resolution**: Functions like `resolveElementProps` handle `$state`, `$template`, and `$cond` expressions [packages/react/src/renderer.tsx:24-30]().

Sources: [packages/react/src/renderer.tsx:23-37]()

---

## Validation and Two-Way Binding

### useBoundProp and Two-Way Bindings
For interactive form elements, use `useBoundProp` to bind local component values to the global `StateStore` via absolute JSON Pointer paths provided in `bindings` [packages/react/src/renderer.tsx:71-75]().

```tsx
// Example of two-way binding with useBoundProp inside an input component
Input: ({ props, bindings }) => {
  const [value, setValue] = useBoundProp(props.value, bindings?.value);
  return (
    <label>
      {props.label}
      <input
        value={value ?? ""}
        onChange={(e) => setValue(e.target.value)}
      />
    </label>
  );
}
```
Sources: [packages/react/README.md:72-84]()

---

## Error Resilience

### Error Handling with ElementErrorBoundary
To prevent a single malformed component (e.g., resulting from unexpected LLM output) from crashing the entire application, the React renderer wraps element execution in error boundaries [packages/react/src/renderer.tsx:117-162]().

The `ElementErrorBoundary` class component catches rendering errors within individual elements and silently unmounts or skips the crashing node rather than propagating unhandled exceptions up the React tree [packages/react/src/renderer.tsx:127-162]().

Sources: [packages/react/src/renderer.tsx:117-162]()

---

# Page: Integrations

# Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)

</details>



The purpose of this page is to provide a high-level overview of how `json-render` integrates with external AI ecosystems, streaming protocols, and UI standards. Because the core engine is schema-agnostic, it can be adapted to process and render various external protocols by defining matching catalogs, registries, and streaming transforms. 

For deep technical details, implementations, and advanced usage, refer to the child pages:
- For Vercel AI SDK hooks and streaming pipelines, see [Vercel AI SDK Integration](#17.1).
- For third-party UI standards and protocols, see [Protocol Integrations](#17.2).

---

## Vercel AI SDK

The primary streaming integration for `json-render` is with the **Vercel AI SDK**. This integration enables seamless streaming of Generative UI directly from Large Language Models (LLMs) to the browser or edge runtime.

`json-render` supports two distinct generation modes when used with the AI SDK:

*   **Standalone Mode**: The AI outputs only JSONL patches (RFC 6902). The entire response is a structured UI specification with no prose. This is ideal for full-page generators and dashboard builders [apps/web/app/(main)/docs/page.mdx:94-94]().
*   **Inline Mode**: The AI responds conversationally and includes JSONL patches inline within text fences. This is designed for chatbots and copilots where UI components are embedded inside a conversational flow [apps/web/app/(main)/docs/page.mdx:94-94]().

Key utilities like `useUIStream`, `pipeJsonRender`, `useJsonRenderMessage`, and `createJsonRenderTransform` handle stream parsing, chunking, and incremental compilation on both client and server. For complete code examples and architecture, see [Vercel AI SDK Integration](#17.1).

### AI SDK Pipeline Architecture

The following diagram illustrates how natural language prompts map to code entities in the Vercel AI SDK and `json-render` pipeline.

```mermaid
graph TD
  subgraph "Natural Language Space"
    Prompt["User Intent (Natural Language)"]
    SystemPrompt["System Instructions"]
  end

  subgraph "Code Entity Space (Vercel AI SDK + json-render)"
    Catalog["catalog.prompt()"]
    StreamText["streamText() (ai)"]
    Pipe["pipeJsonRender()"]
    UIStream["useUIStream()"]
    Renderer["Renderer component"]
  end

  Prompt --> StreamText
  Catalog -- "Generates" --> SystemPrompt
  SystemPrompt --> StreamText
  StreamText -- "Raw Stream" --> Pipe
  Pipe -- "JSONL Patches" --> UIStream
  UIStream -- "Compiled Spec" --> Renderer
```
Sources: [apps/web/app/(main)/docs/page.mdx:29-42](), [apps/web/app/(main)/docs/page.mdx:75-83]()

---

## Protocol Integrations

`json-render` can serve as a unified rendering engine for several external UI protocols and standards. By mapping a protocol's data structure or event stream to a `Catalog` and `Registry`, `json-render` provides a type-safe way to render these formats across multiple targets (Web, Mobile, PDF, etc.).

*   **AG-UI (CopilotKit)**: An open protocol for connecting AI agents to user interfaces. `json-render` integrates by defining schemas for event types like `TOOL_CALL_ARGS` and `STATE_DELTA`, allowing agent-driven state updates to be rendered natively [apps/web/app/(main)/docs/ag-ui/page.mdx:16-18]().
*   **Adaptive Cards (Microsoft)**: A platform-agnostic snippet format supported by mirroring Adaptive Card elements like `TextBlock`, `Image`, and `ColumnSet` inside a catalog [apps/web/app/(main)/docs/adaptive-cards/page.mdx:113-116]().
*   **A2UI**: Uses an adjacency list model for UI components. Supported natively because `@json-render/core` is schema-agnostic and allows custom traversal of flat lists [apps/web/app/(main)/docs/a2ui/page.mdx:14-16]().
*   **OpenAPI**: Dynamically generates forms and interfaces from OpenAPI/Swagger specifications by walking `components/schemas` to enforce API contracts [apps/web/app/(main)/docs/openapi/page.mdx:97-106]().

For detailed catalog definitions and protocol translation workflows, see [Protocol Integrations](#17.2).

### Protocol Mapping Diagram

This diagram shows how external protocol definitions are bridged into the `json-render` execution environment via `SchemaBuilder` and catalog contracts.

```mermaid
graph LR
  subgraph "External Protocols"
    AdaptiveJSON["Adaptive Card JSON"]
    OpenAPISchema["OpenAPI Spec"]
    AGUIEvents["AG-UI Event Stream"]
    A2UIMessage["A2UI Message"]
  end

  subgraph "Code Entity Space"
    SB["SchemaBuilder"]
    DC["defineCatalog()"]
    DR["defineRegistry()"]
    Spec["UI Spec (RFC 6902)"]
  end

  AdaptiveJSON --> DC
  OpenAPISchema --> DC
  AGUIEvents --> Spec
  A2UIMessage --> Spec
  
  DC -- "Defines Contract" --> SB
  DR -- "Implements" --> DC
  Spec -- "Renders via" --> DR
```
Sources: [apps/web/app/(main)/docs/adaptive-cards/page.mdx:113-134](), [apps/web/app/(main)/docs/openapi/page.mdx:102-106](), [apps/web/app/(main)/docs/a2ui/page.mdx:69-88](), [apps/web/app/(main)/docs/ag-ui/page.mdx:157-225](), [apps/web/app/(main)/docs/page.mdx:29-42]()

---

## Summary Table

| Integration | Primary Package | Use Case |
| :--- | :--- | :--- |
| **Vercel AI SDK** | `@json-render/core`, `@json-render/react` | Real-time streaming of AI-generated UI in React/Next.js apps. |
| **AG-UI** | `@json-render/core` | Standardized agent-to-UI communication for Copilots. |
| **Adaptive Cards** | `@json-render/core` | Rendering Microsoft-style portable UI snippets. |
| **A2UI** | `@json-render/core` | High-performance adjacency-list based UI updates. |
| **OpenAPI** | `@json-render/core` | Auto-generating forms from backend API definitions. |

Sources: [apps/web/app/(main)/docs/page.mdx:6-8](), [apps/web/app/(main)/docs/ag-ui/page.mdx:6-7](), [apps/web/app/(main)/docs/adaptive-cards/page.mdx:4-6](), [apps/web/app/(main)/docs/a2ui/page.mdx:4-6](), [apps/web/app/(main)/docs/openapi/page.mdx:4-6]()

---

# Page: Vercel AI SDK Integration

# Vercel AI SDK Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/web/app/api/generate/route.ts](apps/web/app/api/generate/route.ts)
- [apps/web/app/playground/layout.tsx](apps/web/app/playground/layout.tsx)
- [apps/web/components/demo.tsx](apps/web/components/demo.tsx)
- [apps/web/components/playground.tsx](apps/web/components/playground.tsx)
- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/react/src/hooks.ts](packages/react/src/hooks.ts)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)

</details>



The `json-render` framework provides first-class integration with the Vercel AI SDK (`ai`) to enable seamless streaming of Generative UI. This integration bridges the gap between raw LLM text streams and structured UI specifications using a streaming patch protocol based on RFC 6902. It supports two primary architectural patterns: **Standalone Mode** (UI-only responses) and **Inline Mode** (UI embedded within conversational text) [apps/web/app/(main)/docs/ai-sdk/page.mdx:4-6]().

---

## Architecture and Data Flow

The integration orchestrates data flow from natural language intents down to concrete rendering constructs (`Spec`, `JsonPatch`, and UI components). 

### Natural Language to Code Entity Mapping

The following diagram bridges the high-level natural language intents to the underlying code entities responsible for processing streams in `@json-render/core` and `@json-render/react`.

**Generation Mode Mapping**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        A[""Generate a dashboard""]
        B[""Explain crypto and show prices""]
    end

    subgraph "Code_Entity_Space"
        direction LR
        C["catalog.prompt{mode:standalone}"]
        D["catalog.prompt{mode:inline}"]
        E["useUIStream()"]
        F["pipeJsonRender()"]
        G["useJsonRenderMessage()"]
        H["createJsonRenderTransform()"]
    end

    A -->|"Default Intent"| C
    C -->|"Consumes JSONL"| E
    B -->|"Chat Intent"| D
    D -->|"Transforms Stream"| F
    F -->|"Uses Transform"| H
    F -->|"Extracts Spec"| G
```
Sources: [apps/web/app/(main)/docs/ai-sdk/page.mdx:14-115](), [packages/core/CHANGELOG.md:68-70](), [packages/core/CHANGELOG.md:150-165]()

---

## Standalone Mode

Standalone mode is the default generation pattern where the AI outputs **only JSONL patches** [apps/web/app/(main)/docs/generation-modes/page.mdx:14-14](). There is no conversational prose; the entire response body represents a UI specification [apps/web/app/(main)/docs/ai-sdk/page.mdx:16-16]().

### API Route Implementation

Server-side API routes use `streamText` from the Vercel AI SDK [apps/web/app/api/generate/route.ts:1-1](). The `catalog.prompt()` method generates a strict system prompt constraining the LLM to output valid JSONL patches [apps/web/app/(main)/docs/ai-sdk/page.mdx:28-28]().

```typescript
// apps/web/app/api/generate/route.ts
import { streamText } from "ai";
import { playgroundCatalog } from "@/lib/render/catalog";
import { buildUserPrompt } from "@json-render/core";

export async function POST(req: Request) {
  const { prompt, context } = await req.json();
  const systemPrompt = playgroundCatalog.prompt();
  const userPrompt = buildUserPrompt({ prompt, currentSpec: context?.previousSpec });

  const result = streamText({
    model: process.env.AI_GATEWAY_MODEL || "anthropic/claude-haiku-4.5",
    system: systemPrompt,
    prompt: userPrompt,
  });

  return result.toTextStreamResponse();
}
```
Sources: [apps/web/app/api/generate/route.ts:111-156](), [apps/web/app/(main)/docs/ai-sdk/page.mdx:20-42]()

### Client Integration: `useUIStream`

On the client, `useUIStream` from `@json-render/react` manages the fetch request, parses incoming JSONL patch lines, and progressively compiles them into a live `Spec` object [packages/react/src/hooks.ts:241-248]().

```tsx
// apps/web/components/demo.tsx
import { useUIStream } from "@json-render/react";

function GenerativeUI() {
  const { spec, isStreaming, error, send } = useUIStream({
    api: "/api/generate",
  });
  // Render spec with Renderer component
}
```
Sources: [apps/web/components/demo.tsx:10-10](), [packages/react/src/hooks.ts:241-248]()

### Standalone Data Flow
```mermaid
sequenceDiagram
    participant C as "Client(useUIStream)"
    participant S as "Server(streamText)"
    participant L as "LLM"
    C->>S: "POST /api/generate"
    S->>L: "Request with catalog.prompt()"
    L-->>S: "Stream: JSONL Patches"
    S-->>C: "Raw Text Stream (JSONL)"
    Note over C: "Compiler applies patches to local Spec"
    C->>C: "Render <Renderer spec={spec} />"
```
Sources: [apps/web/app/(main)/docs/ai-sdk/page.mdx:20-74](), [packages/react/src/hooks.ts:167-204]()

---

## Inline Mode (Chat GenUI)

Inline mode allows the AI to respond conversationally while embedding UI components directly within message streams [packages/core/CHANGELOG.md:150-150]().

### Server Pipeline: `pipeJsonRender` & `createJsonRenderTransform`

The server splits natural language text from JSONL spec patches using `pipeJsonRender()` or the low-level `createJsonRenderTransform()` transform stream [packages/core/CHANGELOG.md:150-154]().

**Inline Mode Architecture**
```mermaid
graph TD
    subgraph "Server_Pipeline"
        A["streamText()"] -->|"TextStream"| B["pipeJsonRender()"]
        B -->|"TransformStream"| C["createJsonRenderTransform()"]
        C -->|"Data Parts"| D["createUIMessageStreamResponse()"]
    end
    
    subgraph "Client_Pipeline"
        D --> E["useChat()"]
        E --> F["message.parts"]
        F --> G["useJsonRenderMessage()"]
        G --> H["Renderer"]
    end
```
Sources: [packages/core/CHANGELOG.md:150-165](), [apps/web/app/(main)/docs/ai-sdk/page.mdx:85-111]()

### Client Hooks: `useChatUI` and `useJsonRenderMessage`

The `@json-render/react` package provides `useChatUI` and `useJsonRenderMessage` to parse mixed AI SDK message parts (`data-spec`) into fully rendered UI components [packages/core/CHANGELOG.md:163-165]().

```tsx
import { useJsonRenderMessage, Renderer } from "@json-render/react";

function ChatMessage({ message }: { message: { parts: Array<{ type: string; text?: string; data?: unknown }> } }) {
  const { spec, text, hasSpec } = useJsonRenderMessage(message.parts);

  return (
    <div>
      {text && <p>{text}</p>}
      {hasSpec && spec && (
        <Renderer spec={spec} registry={registry} />
      )}
    </div>
  );
}
```
Sources: [packages/core/CHANGELOG.md:163-165](), [apps/web/app/(main)/docs/ai-sdk/page.mdx:115-159]()

---

## Streaming Utilities & Wire Formats

### Spec Data Parts
The framework defines `SpecDataPart`, `SPEC_DATA_PART`, and `SPEC_DATA_PART_TYPE` constants for type-safe filtering of Vercel AI SDK custom data stream parts [packages/core/CHANGELOG.md:158-160]().

### YAML Wire Format Support
Alongside JSONL, `@json-render/yaml` provides `pipeYamlRender` and `createYamlTransform` as drop-in streaming alternatives using YAML fence blocks (`yaml-spec`, `yaml-edit`, `yaml-patch`) [packages/core/CHANGELOG.md:38-41]().

Sources: [packages/core/CHANGELOG.md:38-41](), [packages/core/CHANGELOG.md:158-160]()

---

# Page: Protocol Integrations

# Protocol Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



`json-render` is designed as a schema-agnostic core capable of supporting diverse UI protocols. By decoupling the grammar (how a UI tree is structured) from the vocabulary (the specific components and actions available), `json-render` can natively integrate with external standards like Microsoft Adaptive Cards, CopilotKit's AG-UI, A2UI, and OpenAPI.

## Core Abstraction for Integrations

The integration strategy relies on `defineSchema` and `defineCatalog`. Instead of a conversion layer that translates external protocols into a `json-render` format, you define a `Catalog` [packages/core/src/schema.ts:83-105]() that matches the external protocol's specification. This allows the system to treat external protocol specs as native `json-render` specs once the catalog is defined via `SchemaBuilder` [packages/core/src/schema.ts:9-38]().

### Data Flow: External Protocol to Rendered UI

The following diagram illustrates how an external protocol flows through the `json-render` system, bridging natural language instructions to code-level implementations using `defineCatalog` [packages/core/src/schema.ts:83-105]() and `defineRegistry`.

**Protocol Integration Data Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace" [Natural Language Space]
        A["LLM Prompt"]
    end

    subgraph "CodeEntitySpace" [Code Entity Space]
        B["Catalog.prompt()"]
        C["External Spec (JSON/YAML)"]
        D["defineCatalog()"]
        E["defineRegistry()"]
        F["Renderer Component"]
    end

    A -->|"Uses rules from"| B
    B -->|"Informed by"| D
    A -->|"Generates"| C
    C -->|"Validated by"| D
    D -->|"Maps to"| E
    E -->|"Implements"| F
    C -->|"Rendered by"| F
```
Sources: [packages/core/src/schema.ts:83-105](), [packages/core/src/schema.ts:9-38]()

---

## AG-UI (CopilotKit)

AG-UI (Agent User Interaction Protocol) is an open protocol for connecting AI agents to user interfaces via streaming events. `json-render` integrates with AG-UI by defining a `Catalog` that mirrors AG-UI component expectations and using Zod schemas to handle various event payload types.

### Implementation Details
*   **Event Handling**: Use Zod to define schemas for `TEXT_MESSAGE_CONTENT`, `TOOL_CALL_ARGS`, and `STATE_DELTA` payloads.
*   **Catalog Definition**: The `aguiCatalog` defines components like `Metric`, `Alert`, and `Container` that the agent can invoke via structured tool calls.
*   **Action Mapping**: AG-UI actions are mapped to `catalog.actionNames` [packages/core/src/schema.ts:93-94](), allowing the UI to trigger callbacks back to the agent runtime.

Sources: [packages/core/src/schema.ts:83-105]()

---

## Adaptive Cards (Microsoft)

Microsoft Adaptive Cards use a JSON-based format for platform-agnostic UI snippets. `json-render` supports this by creating an `adaptiveCardsCatalog` where the component keys match the Adaptive Card `type` (e.g., `TextBlock`, `Image`, `ColumnSet`).

### Key Mappings
| Adaptive Card Type | Catalog Component | Prop Schema Highlights |
| :--- | :--- | :--- |
| `TextBlock` | `TextBlock` | `size`, `weight`, `wrap`, `isSubtle` |
| `Input.Text` | `Input.Text` | `id`, `placeholder`, `isMultiline` |
| `Action.Submit` | `Action.Submit` | `title`, `data` |

**Entity Mapping: Adaptive Cards to json-render**
```mermaid
classDiagram
    class "AdaptiveCardJSON" {
        +String type
        +Object body
        +Object actions
    }
    class "adaptiveCardsCatalog" {
        +defineCatalog()
    }
    class "RegistryImplementation" {
        +defineRegistry()
    }
    "AdaptiveCardJSON" ..> "adaptiveCardsCatalog" : "Validated by"
    "adaptiveCardsCatalog" ..> "RegistryImplementation" : "Resolved by"
```
Sources: [packages/core/src/schema.ts:83-105]()

---

## A2UI Integration

A2UI uses an adjacency list model where components are flat lists with ID references.

### Adjacency List Processing
Because `json-render`'s core is schema-agnostic, you can define a schema that supports A2UI's `surfaceUpdate` structure. The renderer then resolves `BoundValue` objects (which can be literal values or a path to state) using custom logic that mirrors path-based state resolution in the runtime store.

Sources: [packages/core/src/schema.ts:52-60]()

---

## OpenAPI Integration

OpenAPI schemas describe API endpoints and request/body shapes. `json-render` uses these schemas to generate dynamic forms and UIs directly from API definitions.

### Mapping OpenAPI to Catalog
The `openapiCatalog` provides components that map directly to OpenAPI primitives:
*   **`StringField`**: Maps to `type: string` with support for `format` (email, uri) and `pattern` constraints.
*   **`NumberField`**: Maps to `type: integer` or `number` with `minimum`/`maximum` constraints.
*   **`EnumField`**: Maps to OpenAPI `enum` arrays.
*   **`ObjectField`**: Handles nested objects and grouping schemas.

### Validation Sync
OpenAPI constraints (like `minLength` or `minimum`) are mapped to `json-render` validation checks. This ensures that the generated UI enforces the same contract as the API backend. Components use the `checks` prop to carry these constraints into form validation hooks.

**Validation Data Flow**
```mermaid
graph LR
    subgraph "OpenAPISpec" [OpenAPI Spec]
        OS["minLength: 8"]
    end
    subgraph "CatalogDefinition" [Catalog Definition]
        CD["defineCatalog()"]
    end
    subgraph "Runtime" [Runtime Validation]
        RV["useFieldValidation()"]
        ST["StateStore"]
    end
    OS --> CD
    CD --> RV
    RV -->|"Checks"| ST
```
Sources: [packages/core/src/schema.ts:83-105](), [packages/core/src/schema.ts:9-38]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [package.json](package.json)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)

</details>



This guide provides an overview for contributors and maintainers of the `json-render` monorepo. It outlines the workspace layout, build and test orchestration, automated CI/CD release pipelines, code quality standards, and developer workflows.

For detailed information on specific topics, refer to the child pages:
- [Monorepo Structure](#18.1) — Explain workspace organization, pnpm workspaces, internal packages (`typescript-config`, `eslint-config`, `ui`, `react-state`), and conventions.
- [Build and Testing](#18.2) — Document Turborepo orchestration, tsup package builds, Vitest tests, and the tests/e2e suite (`state-store`, `ink`).
- [CI/CD and Release Pipeline](#18.3) — Document version sync scripts, npm publishing with provenance, GitHub release note extraction, and `ci.yml`/`release.yml` workflows.
- [Environment Configuration](#18.4) — Document environment variables (`AI_GATEWAY_*`, `KV_REST_API_*`, `RATE_LIMIT_*`), portless dev setup, and `.env.example` files.
- [Code Quality and Git Workflow](#18.5) — Document ESLint, Prettier, TypeScript configs, Husky hooks, lint-staged, commit conventions, and `AGENTS.md` constraints.
- [Skills System](#18.6) — Document the `skills/` directory: AI agent instruction files per package, installation via `npx`, `remotion-best-practices` rules, and skill-creator tooling.

---

## Monorepo Architecture

The `json-render` repository is structured as a `pnpm` workspace-based monorepo, orchestrated via Turborepo [package.json:14, 61-67](). Internal package dependencies use workspace protocol references.

**System Layer to Code Entity Mapping**
```mermaid
graph TB
    subgraph "Core Logic"
        core["@json-render/core<br/>(packages/core)"]
        yaml["@json-render/yaml<br/>(packages/yaml)"]
    end
    
    subgraph "Renderers & UI"
        react["@json-render/react<br/>(packages/react)"]
        shad["@json-render/shadcn<br/>(packages/shadcn)"]
        vue["@json-render/vue<br/>(packages/vue)"]
        ink["@json-render/ink<br/>(packages/ink)"]
        devtools["@json-render/devtools<br/>(packages/devtools)"]
    end
    
    subgraph "Applications & Examples"
        web["apps/web<br/>(Next.js App)"]
        demo["examples/dashboard"]
        mcp["examples/mcp"]
        dt_ex["examples/devtools"]
    end
    
    core --> react
    core --> vue
    core --> yaml
    core --> ink
    core --> devtools
    react --> shad
    
    shad --> web
    core --> web
    yaml --> web
    devtools --> dt_ex
```
Sources: [package.json:61-67]()

For comprehensive details on workspace organization and internal configuration packages, see [Monorepo Structure](#18.1).

---

## Build System and Testing

Task orchestration is handled by `turbo` [package.json:14-20](), while individual package bundling leverages `tsup`. Testing across packages and end-to-end suites uses `vitest` [package.json:21-24]().

**Task Execution Flow**
```mermaid
graph LR
    subgraph "pnpm-scripts"
        build["'pnpm build'<br/>(turbo run build)"]
        lint["'pnpm lint'<br/>(turbo run lint)"]
        check["'pnpm type-check'<br/>(turbo run check-types)"]
        test["'pnpm test'<br/>(vitest run)"]
    end

    subgraph "Internal-Tools"
        tsup["'tsup'<br/>(Library Bundling)"]
        nextBuild["'next build'<br/>(App Compilation)"]
        vitest_runner["'vitest'<br/>(Unit Testing)"]
    end

    build --> tsup
    build --> nextBuild
    lint --> check
    test --> vitest_runner
```
Sources: [package.json:13-21]()

For more details on Turborepo pipelines, package compilation, and test execution, see [Build and Testing](#18.2).

---

## CI/CD and Release Pipeline

Releases and continuous integration are managed via GitHub Actions workflows [.github/workflows/ci.yml:1-88](), [.github/workflows/release.yml:1-166](). Version synchronization across all packages is enforced by canonical version checks against `@json-render/core` [scripts/check-version-sync.js:7-12]().

**Release Process Diagram**
```mermaid
graph TD
    A["Maintainer Bumps Version in packages/core/package.json"] --> B["Run pnpm run version:sync"];
    B --> C["All @json-render/* packages updated via scripts/sync-version.js"];
    C --> D["Push to main"];
    D --> E["CI Workflow check-release in .github/workflows/release.yml"];
    E -- "Version changed" --> F["CI Workflow publish to npm"];
    E -- "Version unchanged, GitHub release missing" --> G["CI Workflow github-release"];
    F --> H["Packages published to npm with provenance"];
    H --> G;
    G --> I["GitHub Release created from CHANGELOG.md"];
```
Sources: [.github/workflows/release.yml:1-166](), [scripts/sync-version.js:1-35](), [scripts/check-version-sync.js:1-38]()

For details on automated publishing, provenance flags, and workflow configuration, see [CI/CD and Release Pipeline](#18.3).

---

## Environment Configuration and Development Setup

Local development relies on `portless` to manage `.localhost` routing for applications and examples without hardcoded ports [AGENTS.md:46-52](). Node.js `24+` and `pnpm@11.1.3` are strictly required [package.json:53-55](), [.node-version:1]().

For details on required environment variables (`AI_GATEWAY_*`, `KV_REST_API_*`, etc.) and portless setup, see [Environment Configuration](#18.4).

---

## Code Quality and Git Workflow

Code quality is enforced through ESLint, Prettier, TypeScript configurations [package.json:18-20, 41-49](), Husky hooks, and `lint-staged` [package.json:25, 39, 58-60](). AI coding assistants and contributors must strictly adhere to constraints outlined in `AGENTS.md` [AGENTS.md:1-132]().

For details on linting rules, commit hooks, and agent instructions, see [Code Quality and Git Workflow](#18.5).

---

## Skills System

The repository includes a dedicated `skills/` directory containing AI agent instruction files for each package, installation utilities via `npx`, Remotion best practices, and tooling for skill creation.

For details on leveraging and authoring AI skills, see [Skills System](#18.6).

Sources: [AGENTS.md:75](), [package.json:1-68]()

---

# Page: Monorepo Structure

# Monorepo Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [package.json](package.json)
- [packages/react-state/package.json](packages/react-state/package.json)
- [pnpm-workspace.yaml](pnpm-workspace.yaml)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)

</details>



This document describes the physical organization of the `json-render` codebase as a pnpm workspace monorepo managed by Turborepo. It details workspace package layout, dependency relationships, shared configuration and internal packages (`@internal/typescript-config`, `@internal/eslint-config`, `@internal/ui`, `@internal/react-state`), script orchestration, and canonical versioning conventions.

---

## Workspace Organization

The repository is structured as a pnpm workspace defined in [pnpm-workspace.yaml:12-17]() with workspace globs covering applications, examples, packages, and tests.

```yaml
packages:
  - "apps/*"
  - "examples/*"
  - "examples/stripe-app/*"
  - "packages/*"
  - "tests/*"
```

The workspace houses over 30 packages, including core generation engines, platform renderers, state adapters, integrations, and shared internal configurations. Node execution requires Node.js `>=24` and `pnpm >=11` as specified in [package.json:54-57]().

### Monorepo Architecture and Workspace Layout

The following diagram maps the workspace directories and package names to their physical file system locations and code entity counterparts:

```mermaid
graph TB
    Root["Root directory (package.json)"]
    
    subgraph Workspaces["pnpm Workspaces"]
        Pkgs["packages/*"]
        Apps["apps/*"]
        Examples["examples/*"]
        Tests["tests/*"]
    end
    
    subgraph InternalPackages["Internal Packages"]
        TSConfig["@internal/typescript-config"]
        ESLintConfig["@internal/eslint-config"]
        UI["@internal/ui"]
        ReactState["@internal/react-state"]
    end
    
    subgraph CorePackages["Core & Renderers"]
        Core["@json-render/core"]
        ReactRenderer["@json-render/react"]
        YAML["@json-render/yaml"]
    end

    Root --> Workspaces
    Pkgs --> InternalPackages
    Pkgs --> CorePackages
    Workspaces --> WebApp["apps/web (Next.js)"]
    ReactState --> Core
```
Sources: [package.json:61-67](), [pnpm-workspace.yaml:12-17]()

---

## Internal Packages

The monorepo utilizes several internal, private packages (`private: true`) to share configuration, styles, and state management logic across public packages and applications without publishing them as standalone user-facing modules.

| Package Name | Directory | Purpose |
|---|---|---|
| `@internal/typescript-config` | `packages/typescript-config` | Centralized TypeScript compiler options and strict type checking rules. |
| `@internal/eslint-config` | `packages/eslint-config` | Shared ESLint rules and style configurations. |
| `@internal/ui` | `packages/ui` | Reusable UI primitives and styling blocks. |
| `@internal/react-state` | `packages/react-state` | Shared React state context (`StateStore` bridge) utilized by renderer packages [packages/react-state/package.json:6](). |

The `@internal/react-state` package depends directly on `@json-render/core` [packages/react-state/package.json:27]() to manage state access and propagation across React-based rendering components.

Sources: [packages/react-state/package.json:1-41]()

---

## Build Orchestration and Workspace Scripts

Build tasks, linting, and type checking are orchestrated across the monorepo using Turborepo and root-level scripts defined in [package.json:13-30]().

### Task Orchestration Flow

```mermaid
graph LR
    User["Developer / CI"] --> RootBuild["pnpm build"]
    RootBuild --> Turbo["turbo run build"]
    Turbo --> CoreBuild["packages/core build"]
    Turbo --> PackagesBuild["packages/* build"]
    Turbo --> WebBuild["apps/web build"]
```
Sources: [package.json:14-20]()

Key workspace scripts include:
- `build`: Executes `turbo run build` across workspace DAG dependencies [package.json:14]().
- `dev`: Runs `turbo run dev --concurrency 50` leveraging [portless](https://github.com/vercel-labs/portless) for dynamic `.localhost` binding [package.json:15-16]().
- `type-check`: Runs `turbo run check-types` for workspace-wide type verification [package.json:19]().
- `version:sync`: Invokes `node scripts/sync-version.js` to propagate version changes [package.json:26]().
- `version:check`: Invokes `node scripts/check-version-sync.js` to verify synchronization during CI checks [package.json:27]() and [.github/workflows/ci.yml:16-26]().

Sources: [package.json:13-30](), [.github/workflows/ci.yml:16-26]()

---

## Version Synchronization and Release Pipeline

All public packages under the `@json-render/*` scope share a single canonical version number. The source of truth for the workspace version resides in `packages/core/package.json`.

### Version Check and Sync Implementation

When publishing or validating CI workflows, two scripts maintain synchronization across all package manifests:
1. `scripts/check-version-sync.js`: Reads the canonical version from `packages/core/package.json` [scripts/check-version-sync.js:7-10]() and iterates over all directories in `packages/` to ensure matching package versions [scripts/check-version-sync.js:14-27](). If mismatches occur, it exits with code `1` [scripts/check-version-sync.js:29-36]().
2. `scripts/sync-version.js`: Automatically updates all `@json-render/*` package manifests to match the version defined in `packages/core/package.json` [scripts/sync-version.js:1-35]().

```mermaid
graph TB
    CorePkg["packages/core/package.json<br/>(Canonical Version)"] --> SyncScript["scripts/sync-version.js"]
    SyncScript --> PackageFiles["packages/*/package.json"]
    
    CI["CI Pipeline / Release Workflow"] --> CheckScript["scripts/check-version-sync.js"]
    CheckScript --> Verify["Verify @json-render/* parity"]
    Verify --> Publish["pnpm ci:publish"]
```
Sources: [scripts/check-version-sync.js:1-38](), [scripts/sync-version.js:1-35](), [.github/workflows/release.yml:64-123]()

Sources: [scripts/check-version-sync.js:1-38](), [scripts/sync-version.js:1-35](), [.github/workflows/release.yml:64-123]()

---

# Page: Build and Testing

# Build and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/web/.env.example](apps/web/.env.example)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/dashboard/.env.example](examples/dashboard/.env.example)
- [examples/dashboard/app/api/generate/route.ts](examples/dashboard/app/api/generate/route.ts)
- [packages/core/src/validation.test.ts](packages/core/src/validation.test.ts)
- [packages/core/src/validation.ts](packages/core/src/validation.ts)
- [packages/react-native/tsup.config.ts](packages/react-native/tsup.config.ts)
- [packages/react-pdf/tsup.config.ts](packages/react-pdf/tsup.config.ts)
- [packages/react/src/contexts/visibility.test.tsx](packages/react/src/contexts/visibility.test.tsx)
- [packages/react/src/hooks.test.ts](packages/react/src/hooks.test.ts)
- [packages/react/src/renderer.test.tsx](packages/react/src/renderer.test.tsx)
- [packages/react/tsup.config.ts](packages/react/tsup.config.ts)
- [turbo.json](turbo.json)

</details>



## Purpose and Scope

This page documents the build system and testing infrastructure for the `json-render` monorepo. It details Turborepo orchestration via `turbo.json`, package compilation using `tsup` configurations across core and renderer packages, unit and integration testing with Vitest, and the end-to-end (`tests/e2e`) verification suite covering state stores and terminal rendering (`@json-render/ink`).

Sources: [turbo.json:1-49](), [packages/react/tsup.config.ts:1-11]()

---

## Turborepo Orchestration

The repository relies on **Turborepo** to manage task dependencies, caching, and parallel execution across workspaces [turbo.json:1-49](). Task execution rules and environment variables are declared centrally in `turbo.json` [turbo.json:1-49]().

### Task Definitions and Caching

Turborepo configures specific input/output caching behaviors and upstream dependencies (`^build`) for tasks such as `build`, `lint`, `check-types`, and `dev` [turbo.json:19-48](). For example, the `build` task depends on upstream package builds (`^build`), tracks environment variables like `VERCEL_ENV`, and caches build artifacts (`dist/**`, `.next/**`, `.svelte-kit/**`) while explicitly excluding temporary caches like `.next/cache/**` [turbo.json:20-25](). Specific apps like `svelte-chat#build` disable caching to properly handle framework-specific build outputs [turbo.json:26-31]().

```mermaid
graph TB
    subgraph "TurborepoConfig"
        TurboJson["turbo.json"]
        GlobalEnv["globalEnv: AI_GATEWAY_API_KEY, VERCEL_ENV"]
    end
    
    subgraph "Tasks"
        BuildTask["build task"]
        LintTask["lint task"]
        TypeTask["check-types task"]
        DevTask["dev task"]
    end
    
    subgraph "Outputs"
        DistOutputs["dist/**"]
        NextOutputs[".next/**"]
        SvelteOutputs[".svelte-kit/**"]
    end

    TurboJson --> BuildTask
    TurboJson --> LintTask
    TurboJson --> TypeTask
    TurboJson --> DevTask
    
    BuildTask -->|"dependsOn ^build"| DistOutputs
    BuildTask --> NextOutputs
    SvelteOutputs -.->|"cache: false"| BuildTask
```

Sources: [turbo.json:1-49]()

---

## tsup Package Builds

Packages within the `packages/*` directory utilize **tsup** for rapid bundling into dual CommonJS and ESM formats with TypeScript declaration generation.

### Build Configurations Across Packages

Each package defines a `tsup.config.ts` specifying entry points, external dependencies, and internal monorepo state handling:
*   **`@json-render/react`**: Builds entry points `src/index.ts` and `src/schema.ts`, bundling `@internal/react-state` internally while keeping `react`, `react-dom`, and `@json-render/core` external [packages/react/tsup.config.ts:1-11]().
*   **`@json-render/react-pdf`**: Compiles multiple entry points (`src/index.ts`, `src/server.ts`, `src/catalog.ts`, `src/render.tsx`) into `cjs` and `esm` outputs with sourcemaps enabled and automatic cleaning of `dist/` [packages/react-pdf/tsup.config.ts:1-11]().
*   **`@json-render/react-native`**: Targets `src/index.ts`, `src/schema.ts`, and `src/catalog.ts`, marking `react`, `react-native`, `@json-render/core`, and `zod` as external [packages/react-native/tsup.config.ts:1-11]().

```mermaid
graph LR
    subgraph "CodeEntitySpace"
        ReactTsup["packages/react/tsup.config.ts"]
        PdfTsup["packages/react-pdf/tsup.config.ts"]
        NativeTsup["packages/react-native/tsup.config.ts"]
    end
    
    subgraph "BuildOutputs"
        ReactDist["packages/react/dist/"]
        PdfDist["packages/react-pdf/dist/"]
        NativeDist["packages/react-native/dist/"]
    end

    ReactTsup -->|"tsup defineConfig"| ReactDist
    PdfTsup -->|"tsup defineConfig"| PdfDist
    NativeTsup -->|"tsup defineConfig"| NativeDist
```

Sources: [packages/react/tsup.config.ts:1-11](), [packages/react-pdf/tsup.config.ts:1-11](), [packages/react-native/tsup.config.ts:1-11]()

---

## Vitest Testing Framework

Unit and integration tests across packages are executed using **Vitest**, verifying core schema logic, validation rules, component renderers, and hooks.

### Test Suites and Implementation

*   **Core Validation Tests**: Located in `packages/core/src/validation.test.ts`, these tests validate built-in validation functions (`required`, `email`, `minLength`, `maxLength`, `pattern`, `min`, `max`, `numeric`, `url`, etc.) against edge cases [packages/core/src/validation.test.ts:1-193]() (referencing functions defined in [packages/core/src/validation.ts:78-228]()).
*   **Renderer and Hook Tests**: Located in `packages/react/src/renderer.test.tsx` and `packages/react/src/hooks.test.ts`, these test suites use `@testing-library/react` to verify React renderer behavior, slot resolution, state path evaluation, and flat-to-tree structure conversions [packages/react/src/renderer.test.tsx:1-200](), [packages/react/src/hooks.test.ts:1-229]().

```mermaid
graph TD
    subgraph "TestExecution"
        VitestRunner["vitest run"]
    end
    
    subgraph "TestFiles"
        ValidationTest["packages/core/src/validation.test.ts"]
        RendererTest["packages/react/src/renderer.test.tsx"]
        HooksTest["packages/react/src/hooks.test.ts"]
    end
    
    VitestRunner --> ValidationTest
    VitestRunner --> RendererTest
    VitestRunner --> HooksTest
    
    ValidationTest -->|"tests"| ValidationImpl["packages/core/src/validation.ts"]
    RendererTest -->|"tests"| RendererImpl["packages/react/src/renderer.tsx"]
    HooksTest -->|"tests"| HooksImpl["packages/react/src/hooks.ts"]
```

Sources: [packages/core/src/validation.test.ts:1-193](), [packages/react/src/renderer.test.tsx:1-200](), [packages/react/src/hooks.test.ts:1-229]()

---

## End-to-End (e2e) Test Suite

The repository maintains a dedicated end-to-end testing suite located in the `tests/e2e` workspace, designed to test cross-package integration and runtime behavior.

### Key E2E Areas

*   **State Store E2E**: Validates reactive state bindings, atomic updates, and external adapter synchronization across complex generative UI component trees.
*   **Ink E2E**: Tests the `@json-render/ink` terminal renderer package to ensure interactive CLI components render correctly and handle keyboard events or stream patches properly.
*   **Execution**: Triggered via root scripts targeting the e2e filter workspace [package.json:24]().

Sources: [package.json:21-24]()

---

# Page: CI/CD and Release Pipeline

# CI/CD and Release Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [package.json](package.json)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)

</details>



This document describes the continuous integration and continuous deployment infrastructure for the `json-render` monorepo. It covers automated testing, linting, type checking, the manual release workflow, and version synchronization scripts.

## Overview

The `json-render` monorepo uses a manual, single-PR release strategy that centralizes version control in the core package and automates publishing and GitHub release generation based on version diffs between the local codebase and the NPM registry [AGENTS.md:78-81]().

### CI/CD Architecture

```mermaid
graph TD
    subgraph "Local_Development"
        ["husky"] -- "pre-commit" --> ["lint-staged"]
        ["scripts/sync-version.js"] -- "Updates" --> ["package.json (All Packages)"]
    end

    subgraph "GitHub_Actions_CI"
        ["ci.yml"] --> ["Job:version-sync"]
        ["ci.yml"] --> ["Job:lint"]
        ["ci.yml"] --> ["Job:test"]
        ["ci.yml"] --> ["Job:typecheck"]
    end

    subgraph "GitHub_Actions_Release"
        ["release.yml"] --> ["Job:check-release"]
        ["Job:check-release"] -- "should_release=true" --> ["Job:publish"]
        ["Job:publish"] -- "publish_pkg function" --> ["NPM_Registry"]
        ["Job:publish"] --> ["Job:github-release"]
    end

    subgraph "External_Registries"
        ["NPM_Registry"]
        ["GHR:GitHub_Release"] -- "gh release create" --> ["GitHub_Releases"]
    end
```

Sources: [.github/workflows/ci.yml:1-67](), [.github/workflows/release.yml:1-166](), [AGENTS.md:78-101](), [package.json:25-28]()

## Continuous Integration (CI)

The CI workflow ([.github/workflows/ci.yml]()) validates every pull request and push to the `main` branch.

### Workflow Jobs

The CI pipeline consists of parallel jobs handling validation, linting, testing, and documentation builds:

1.  **Version Sync Check**: Executes `node scripts/check-version-sync.js` to ensure all `@json-render/*` packages match the canonical version in `@json-render/core` [.github/workflows/ci.yml:16-26]().
2.  **Lint**: Runs `pnpm lint` (which executes `turbo run lint`) to enforce code style across the monorepo [.github/workflows/ci.yml:28-39](), [package.json:17]().
3.  **Test**: Builds packages using `turbo run build --filter='./packages/*'` and executes the test suite via `vitest` [.github/workflows/ci.yml:41-54]().
4.  **Docs**: Builds the web application for production and preview environments and runs route verification tests [.github/workflows/ci.yml:56-76]().
5.  **Type Check**: Runs `pnpm type-check` (which triggers `turbo run check-types`) to verify TypeScript integrity across all workspace packages [.github/workflows/ci.yml:77-88](), [package.json:19-20]().

### Testing Infrastructure

The repository uses `vitest` for unit and integration testing [package.json:21-23](). E2E tests for specific features like the state-store and Ink renderer are filtered via `pnpm --filter e2e-tests test` [package.json:24]().

Sources: [.github/workflows/ci.yml:1-88](), [package.json:13-30]()

## Versioning Strategy

All public `@json-render/*` packages share a synchronized version number. The canonical version is defined in `packages/core/package.json` [AGENTS.md:80-81]().

### Version Synchronization Scripts

The repository provides two Node.js scripts to maintain version consistency:

-   **`scripts/sync-version.js`**: Reads the `version` from `packages/core/package.json` and propagates it to all other packages in the `packages/` directory that start with the `@json-render/` scope [scripts/sync-version.js:7-28]().
-   **`scripts/check-version-sync.js`**: Compares the version of every package starting with `@json-render/` against the core version. It exits with a non-zero code if a mismatch is found, serving as a CI gate [scripts/check-version-sync.js:24-35]().

Sources: [scripts/sync-version.js:1-35](), [scripts/check-version-sync.js:1-38](), [AGENTS.md:103-106]()

## Automated Release Pipeline

The release process is triggered by pushes to the `main` branch or manual `workflow_dispatch` [.github/workflows/release.yml:3-7]().

### Release Workflow Stages

| Job | Description | Key Logic/Command |
| :--- | :--- | :--- |
| **check-release** | Compares `LOCAL_VERSION` from core to `NPM_VERSION` using `npm view`. | `node -p "require('./packages/core/package.json').version"` [.github/workflows/release.yml:37-40]() |
| **publish** | Iterates through `packages/*/`, checks registry version, and publishes via `npm publish --provenance`. | `publish_pkg` shell function using `pnpm pack` [.github/workflows/release.yml:99-117]() |
| **github-release** | Extracts changelog notes and creates a GitHub release tag. | `awk '/<!-- release:start -->/{found=1; next} ...' CHANGELOG.md` [.github/workflows/release.yml:142-143]() |

### Release Data Flow

```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CL["CHANGELOG.md"]
        Markers["release:start / release:end"]
    end

    subgraph "Code_Entity_Space"
        CorePkg["packages/core/package.json"]
        SyncScript["scripts/sync-version.js"]
        PublishJob["publish (Job)"]
        CheckRelease["check-release (Job)"]
        PublishScript["pnpm run ci:publish"]
        PublishFunction["publish_pkg()"]
    end

    subgraph "Registry_Space"
        NPM["NPM (@json-render/*)"]
        GHR["GitHub Release (vX.Y.Z)"]
    end

    CL -- "awk extracts content" --> GHR
    CorePkg -- "Canonical Version" --> SyncScript
    SyncScript -- "Updates workspace" --> CorePkg
    CheckRelease -- "Compares Local vs NPM" --> PublishJob
    PublishJob -- "Calls" --> PublishFunction
    PublishFunction -- "npm publish --provenance" --> NPM
    PublishJob -- "Depends on" --> CheckRelease
    GHR -- "Depends on" --> PublishJob
```

Sources: [.github/workflows/release.yml:16-166](), [AGENTS.md:77-101](), [scripts/sync-version.js:1-10]()

## Release Preparation Workflow

To prepare a new release, developers follow a manual protocol defined in the codebase guidelines:

1.  **Version Bump**: Update the `version` field in `packages/core/package.json` [AGENTS.md:87]().
2.  **Sync**: Run `pnpm run version:sync` to align all workspace packages to the new core version [AGENTS.md:88](), [package.json:26]().
3.  **Changelog**: Write the entry in `CHANGELOG.md`, ensuring it is wrapped in `<!-- release:start -->` and `<!-- release:end -->` markers [AGENTS.md:89]().
4.  **Documentation & Artifacts**: Verify package READMEs, API reference docs, navigation items, and skills are updated [AGENTS.md:90-99]().
5.  **Verification**: Run `pnpm type-check` to ensure no breaking changes were introduced [AGENTS.md:100]().
6.  **Merge**: Open a PR and merge to `main`. The `release.yml` workflow will detect the version mismatch with NPM and execute the publish [AGENTS.md:101-103]().

Sources: [AGENTS.md:82-103](), [.github/workflows/release.yml:139-164]()

---

# Page: Environment Configuration

# Environment Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [apps/web/.env.example](apps/web/.env.example)
- [apps/web/.gitignore](apps/web/.gitignore)
- [apps/web/components/docs-chat.tsx](apps/web/components/docs-chat.tsx)
- [apps/web/lib/rate-limit.ts](apps/web/lib/rate-limit.ts)
- [apps/web/tsconfig.json](apps/web/tsconfig.json)
- [examples/dashboard/.env.example](examples/dashboard/.env.example)
- [examples/dashboard/app/api/generate/route.ts](examples/dashboard/app/api/generate/route.ts)
- [turbo.json](turbo.json)

</details>



This document describes all environment variables used across the `json-render` monorepo, their purposes, configuration locations, and how they are consumed by different packages and applications.

For information about the CI/CD pipeline and deployment workflows, see [CI/CD and Release Pipeline](). For local development setup beyond environment configuration, see [Development Setup]().

## Overview

The `json-render` monorepo uses environment variables for:
- **AI Gateway Integration**: Authentication and model selection for LLM-based UI generation via Vercel AI SDK.
- **Rate Limiting Infrastructure**: Vercel KV (Upstash Redis) configuration for request throttling in API routes.
- **Database Connections**: PostgreSQL URLs for examples with persistent data (e.g., Dashboard).
- **Build-time Configuration**: Turborepo cache and task orchestration.
- **Development Tooling**: Portless integration for local development servers.

Environment variables are configured via `.env` files (gitignored) following the `.env.example` template pattern. Turborepo's `globalEnv` field ensures these variables are properly cached and invalidated across the monorepo.

Sources: [turbo.json:4-18](), [apps/web/.env.example:1-22]()

## Environment Variable Architecture

```mermaid
graph TB
    subgraph "Configuration Files"
        WEB_ENV[".env (apps/web)<br/>────────<br/>AI_GATEWAY_API_KEY<br/>JEV_AI_GATEWAY_API_KEY<br/>AI_GATEWAY_MODEL<br/>KV_REST_API_URL<br/>KV_REST_API_TOKEN<br/>RATE_LIMIT_PER_MINUTE<br/>RATE_LIMIT_PER_DAY"]
        DASH_ENV[".env (examples/dashboard)<br/>────────<br/>DATABASE_URL<br/>AI_GATEWAY_API_KEY<br/>AI_GATEWAY_MODEL"]
    end

    subgraph "Runtime Consumers"
        API_GENERATE["/api/generate (route.ts)<br/>────────<br/>AI_GATEWAY_API_KEY<br/>JEV_AI_GATEWAY_API_KEY<br/>AI_GATEWAY_MODEL<br/>streamText()"]
        RATE_LIMIT["rate-limit.ts<br/>────────<br/>KV_REST_API_URL<br/>KV_REST_API_TOKEN<br/>RATE_LIMIT_PER_MINUTE<br/>RATE_LIMIT_PER_DAY"]
        DASHBOARD["Dashboard API<br/>────────<br/>DATABASE_URL"]
    end

    subgraph "Dev Tooling"
        PORTLESS["portless (Global CLI)<br/>────────<br/>Automatic Port Assignment<br/>.localhost URLs"]
    end

    WEB_ENV --> API_GENERATE
    WEB_ENV --> RATE_LIMIT
    DASH_ENV --> DASHBOARD
    DASH_ENV --> API_GENERATE

    API_GENERATE -->|"identifies model as string"| AI_SDK["Vercel AI SDK"]

    style PORTLESS stroke-dasharray: 5 5
```

**Environment Variable Flow**: Configuration files provide values to server-side logic. API routes like `apps/web/app/api/generate/route.ts` and `examples/dashboard/app/api/generate/route.ts` consume `AI_GATEWAY_MODEL` to configure the `streamText` function from the AI SDK.

Sources: [apps/web/lib/rate-limit.ts:8-17](), [examples/dashboard/app/api/generate/route.ts:46]()

## Portless Development Setup

Local development avoids hardcoded ports by using `portless`. This is enforced via monorepo dev tasks.

- **Requirement**: `portless` must be installed globally (`npm i -g portless`).
- **Mechanism**: The `dev` script runs `turbo run dev`, which executes workspace-specific dev scripts wrapped in `portless`.
- **Naming Convention**:
    - Main web app: `json-render.localhost:1355`
    - Examples: `[name]-demo.json-render.localhost:1355`

Sources: [turbo.json:43-47]()

## Web Application Variables

### AI Gateway Configuration

The web application (`apps/web`) uses Vercel's AI Gateway for LLM integration, requiring two primary variables:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `AI_GATEWAY_API_KEY` | Authentication token for Vercel AI Gateway | None | Yes (local dev only) |
| `JEV_AI_GATEWAY_API_KEY` | Dedicated AI Gateway key for the experimental Jev playground option | None | Yes (for Jev locally and on Vercel) |
| `AI_GATEWAY_MODEL` | Model identifier for UI generation | `anthropic/claude-haiku-4.5` | No |

The `AI_GATEWAY_API_KEY` is automatically provided when deployed on Vercel. For local development, obtain a key from [https://vercel.com/ai-gateway](https://vercel.com/ai-gateway). The `JEV_AI_GATEWAY_API_KEY` is required both locally and on Vercel for the experimental Jev feature and does not fall back to `AI_GATEWAY_API_KEY`. [apps/web/.env.example:1-8]()

**Implementation Note**: When using the AI SDK with the gateway, models must be passed as plain string identifiers (e.g., `"anthropic/claude-haiku-4.5"`) rather than importing provider constructors. The `AI_GATEWAY_MODEL` environment variable is used to set the model for `streamText` calls. [examples/dashboard/app/api/generate/route.ts:46]()

Sources: [apps/web/.env.example:1-13](), [examples/dashboard/app/api/generate/route.ts:46]()

### Rate Limiting Configuration

Rate limiting uses Vercel KV (Redis) via the `@upstash/ratelimit` package:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `KV_REST_API_URL` | Vercel KV REST API endpoint | None | No (disables rate limiting) |
| `KV_REST_API_TOKEN` | Authentication token for KV | None | No (disables rate limiting) |
| `RATE_LIMIT_PER_MINUTE` | Requests allowed per minute per IP | `10` | No |
| `RATE_LIMIT_PER_DAY` | Requests allowed per day per IP | `100` | No |

The rate limiting implementation in `apps/web/lib/rate-limit.ts` gracefully degrades when KV credentials are not configured, returning a `noopRateLimiter` that always allows requests. [apps/web/lib/rate-limit.ts:19-22]()

```mermaid
graph LR
    subgraph "Rate Limit Logic (apps/web/lib/rate-limit.ts)"
        ENV_CHECK["getRedis()<br/>────────<br/>Check KV_REST_API_URL<br/>Check KV_REST_API_TOKEN"]
        REDIS_INIT["new Redis()<br/>────────<br/>url: KV_REST_API_URL<br/>token: KV_REST_API_TOKEN"]
        NOOP["noopRateLimiter<br/>────────<br/>Always returns success"]
    end

    subgraph "Rate Limiters"
        MINUTE["minuteRateLimit<br/>────────<br/>Ratelimit.slidingWindow()<br/>limit: RATE_LIMIT_PER_MINUTE<br/>window: 1 m"]
        DAILY["dailyRateLimit<br/>────────<br/>Ratelimit.fixedWindow()<br/>limit: RATE_LIMIT_PER_DAY<br/>window: 1 d"]
    end

    ENV_CHECK -->|"vars present"| REDIS_INIT
    ENV_CHECK -->|"vars missing"| NOOP
    REDIS_INIT --> MINUTE
    REDIS_INIT --> DAILY
```

Sources: [apps/web/lib/rate-limit.ts:8-57](), [apps/web/.env.example:15-22]()

## Dashboard Example Variables

The dashboard example (`examples/dashboard`) demonstrates database integration:

| Variable | Purpose | Default | Required |
|----------|---------|---------|----------|
| `DATABASE_URL` | PostgreSQL connection string | `postgresql://postgres:postgres@localhost:5432/json_render_dashboard_example` | Yes |
| `AI_GATEWAY_API_KEY` | Optional AI generation support | None | No |
| `AI_GATEWAY_MODEL` | Optional model selection | `anthropic/claude-haiku-4.5` | No |

The `DATABASE_URL` is used by Drizzle ORM for persistent storage of dashboard layouts and data. [examples/dashboard/.env.example:2]() The AI-related variables are used in `examples/dashboard/app/api/generate/route.ts` to enable AI generation for the dashboard. [examples/dashboard/app/api/generate/route.ts:46]()

Sources: [examples/dashboard/.env.example:1-13](), [examples/dashboard/app/api/generate/route.ts:46]()

## Build and CI Environment

Turborepo manages global environment variables to ensure cache consistency. The `globalEnv` array in `turbo.json` includes all critical variables that affect build outputs or task execution.

| Variable | Scope | Purpose |
|----------|-------|---------|
| `AI_GATEWAY_API_KEY` | Global | Auth for AI generation tasks |
| `JEV_AI_GATEWAY_API_KEY` | Global | Auth for Jev AI generation tasks |
| `ANTHROPIC_API_KEY` | Global | Anthropic API key (if not using AI Gateway) |
| `CLAUDE_CODE_MODEL` | Global | Specific Claude model for code generation |
| `OPENAI_API_KEY` | Global | OpenAI API key (if not using AI Gateway) |
| `CODEX_MODEL` | Global | Specific Codex model |
| `PI_MODEL` | Global | Specific Pi model |
| `AI_GATEWAY_MODEL` | Global | Model selection for generation |
| `ELEVENLABS_API_KEY` | Global | Voice generation (Game Engine example) |
| `KV_REST_API_URL` | Global | Rate limiting storage endpoint |
| `KV_REST_API_TOKEN` | Global | Rate limiting storage auth |
| `RATE_LIMIT_PER_MINUTE` | Global | Rate limit configuration |
| `RATE_LIMIT_PER_DAY` | Global | Rate limit configuration |

Sources: [turbo.json:4-18]()

## Configuration Hierarchy

```mermaid
graph TB
    subgraph "Workspace Root"
        ROOT_GI[".gitignore<br/>────────<br/>.env*<br/>!.env.example"]
    end

    subgraph "Apps & Examples"
        WEB_EXAMPLE["apps/web/.env.example"]
        DASH_EXAMPLE["examples/dashboard/.env.example"]
        WEB_ENV["apps/web/.env<br/>(Gitignored)"]
        DASH_ENV["examples/dashboard/.env<br/>(Gitignored)"]
    end

    subgraph "Deployment"
        VERCEL_ENV["Vercel Project Settings<br/>────────<br/>Injected into Runtime"]
    end

    ROOT_GI -.->|"ignores"| WEB_ENV
    ROOT_GI -.->|"ignores"| DASH_ENV

    WEB_EXAMPLE -->|"template for"| WEB_ENV
    DASH_EXAMPLE -->|"template for"| DASH_ENV
```

Sources: [apps/web/.env.example:1-22](), [examples/dashboard/.env.example:1-13](), [.gitignore:9-11]()

## Best Practices

### Lazy Initialization Pattern

Server-side utilities should use lazy initialization to avoid crashing when optional environment variables are missing. This is implemented in the rate limiting system:

```typescript
// apps/web/lib/rate-limit.ts
function getRedis(): Redis | null {
  const url = process.env.KV_REST_API_URL;
  const token = process.env.KV_REST_API_TOKEN;

  if (!url || !token) {
    return null; // Graceful degradation
  }

  return new Redis({ url, token });
}
```

Sources: [apps/web/lib/rate-limit.ts:8-17]()

### Default Value Pattern

Variables with sensible defaults use the `Number()` conversion and logical OR operator to ensure the application starts even if the environment is partially configured:

```typescript
// apps/web/lib/rate-limit.ts
const MINUTE_LIMIT = Number(process.env.RATE_LIMIT_PER_MINUTE) || 10;
const DAILY_LIMIT = Number(process.env.RATE_LIMIT_PER_DAY) || 100;
```

Sources: [apps/web/lib/rate-limit.ts:24-25]()

---

# Page: Code Quality and Git Workflow

# Code Quality and Git Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.node-version](.node-version)
- [AGENTS.md](AGENTS.md)
- [package.json](package.json)
- [scripts/check-version-sync.js](scripts/check-version-sync.js)
- [scripts/sync-version.js](scripts/sync-version.js)

</details>



This page documents the code quality tools, automated checks, static analysis configurations, git workflow practices, and AI agent constraints used across the `json-render` monorepo. It covers ESLint, Prettier code formatting, TypeScript type checking, Husky hooks, `lint-staged`, Vitest testing, version synchronization scripts, and the guidelines set forth in `AGENTS.md`.

---

## 1. Quality Tooling and Automation Flow

The `json-render` repository enforces code quality through multiple automated layers, ranging from pre-commit hooks on developer workstations to parallelized CI checks in GitHub Actions.

### System Flow: Natural Language to Code Entities

The following diagram maps high-level code quality concepts to the underlying configuration files, scripts, and automation hooks that implement them.

**Quality Implementation Map**
```mermaid
graph TD
    subgraph "Quality_Concept"
        FORMAT["Code Formatting"]
        LINT["Static Analysis"]
        TYPE["Type Safety"]
        TEST["Unit Testing"]
        HOOK["Git Hooks"]
        RELEASE["Release Workflow"]
    end

    subgraph "Code_Entity_Space"
        P_JSON["package.json"]
        H_DIR[".husky/"]
        L_STAGED["lint-staged"]
        AGENTS["AGENTS.md"]
        SYNC_S["scripts/sync-version.js"]
        CHECK_S["scripts/check-version-sync.js"]
    end

    subgraph "Scripts_And_Functions"
        F_SCRIPT["pnpm format"]
        L_SCRIPT["pnpm lint"]
        T_SCRIPT["pnpm test"]
        TC_SCRIPT["pnpm type-check"]
        V_SYNC["pnpm run version:sync"]
        V_CHECK["pnpm run version:check"]
    end

    FORMAT --> F_SCRIPT
    LINT --> L_SCRIPT
    TYPE --> TC_SCRIPT
    TEST --> T_SCRIPT
    RELEASE --> V_SYNC
    RELEASE --> V_CHECK
    RELEASE --> AGENTS

    F_SCRIPT -.-> P_JSON
    L_SCRIPT -.-> P_JSON
    T_SCRIPT -.-> P_JSON
    TC_SCRIPT -.-> P_JSON
    V_SYNC -.-> SYNC_S
    V_CHECK -.-> CHECK_S

    HOOK --> H_DIR
    H_DIR --> L_STAGED
    L_STAGED --> F_SCRIPT
```
**Sources:** [package.json:13-30](), [AGENTS.md:76-108](), [scripts/sync-version.js:1-12](), [scripts/check-version-sync.js:1-12]()

---

## 2. ESLint, Prettier, and lint-staged

### ESLint Configuration
Static analysis is orchestrated across the monorepo packages using ESLint. The root script delegates execution to Turborepo.

*   **Command:** `pnpm lint` executes `turbo run lint` [package.json:17]().
*   **CI Enforcement:** The `lint` job runs on every push and pull request targeting the `main` branch [.github/workflows/ci.yml:28-40]().

### Prettier Code Formatting
**Prettier 3.7.4** governs code styling for all TypeScript, TSX, and configuration files [package.json:42]().

*   **Manual Formatting:** Developers run `pnpm format` which executes `prettier --write "**/*.{ts,tsx}"` [package.json:18]().
*   **Staged File Formatting:** `lint-staged 16.2.7` automatically runs Prettier on staged files during git commit operations [package.json:41](), [package.json:58-60]().

**Sources:** [package.json:17-18,41-42,58-60](), [.github/workflows/ci.yml:28-40]()

---

## 3. TypeScript Type Checking and Turborepo Orchestration

The repository standardizes on **TypeScript 5.9.2** [package.json:49](). Type checking is executed as an explicit build-verification step separate from package transpilation.

*   **Command:** `pnpm type-check` (or `pnpm check-types`) invokes `turbo run check-types` [package.json:19-20]().
*   **Turborepo Integration:** Monorepo builds are managed via Turbo, where `pnpm build` runs `turbo run build` [package.json:14]().
*   **CI Validation:** The `typecheck` workflow job ensures strict type safety across packages before merging [.github/workflows/ci.yml:77-88]().

**Sources:** [package.json:14,19-20,49](), [.github/workflows/ci.yml:77-88]()

---

## 4. Git Hooks and Husky

**Husky 9.1.7** manages client-side git hooks [package.json:39](). It is initialized automatically via the package manager `prepare` lifecycle script.

*   **Initialization Hook:** `"prepare": "husky"` runs upon initial dependency installation [package.json:25]().
*   **Pre-Commit Flow:** When executing a commit, Husky triggers `lint-staged`, which formats modified TypeScript files with Prettier before completing the write.

**Pre-Commit Execution Flow**
```mermaid
sequenceDiagram
    participant Dev as "Developer"
    participant Git as "Git Process"
    participant Husky as "Husky (.husky/pre-commit)"
    participant LS as "lint-staged"
    participant P as "Prettier"

    Dev->>Git: "git commit"
    Git->>Husky: "Trigger pre-commit"
    Husky->>LS: "Run lint-staged"
    LS->>P: "prettier --write [staged_files]"
    P-->>LS: "Format complete"
    LS-->>Git: "Exit 0"
    Git->>Git: "Complete Commit"
```
**Sources:** [package.json:25,39,41,58-60]()

---

## 5. Testing Infrastructure with Vitest

Unit and integration tests across packages utilize **Vitest 4.0.17** [package.json:51]().

### Test Environment & Utilities
*   DOM simulation is powered by `jsdom 27.4.0` [package.json:40]().
*   Component testing relies on framework-specific testing libraries including `@testing-library/react` [package.json:36](), `@testing-library/svelte` [package.json:37](), and `@solidjs/testing-library` [package.json:33]().

### Test Scripts Reference
| Script | Command | Purpose |
| :--- | :--- | :--- |
| `test` | `vitest run` | Execute entire test suite once [package.json:21]() |
| `test:watch` | `vitest` | Run tests in interactive watch mode [package.json:22]() |
| `test:coverage` | `vitest run --coverage` | Generate code coverage reports [package.json:23]() |
| `test:e2e` | `pnpm --filter e2e-tests test` | Execute end-to-end test suite [package.json:24]() |

**Sources:** [package.json:21-24,33,36-37,40,51](), [.github/workflows/ci.yml:41-55]()

---

## 6. AI Agent Constraints (`AGENTS.md`)

The `AGENTS.md` configuration file establishes explicit operating instructions and guardrails for AI coding assistants contributing to the codebase.

*   **Dependency Management:** Always verify the latest package version on npm prior to installation using `npm view <package-name> version` [AGENTS.md:7-23]().
*   **Code Style & Formatting:** Emojis are prohibited in code or UI [AGENTS.md:27](). Component addition must use the shadcn CLI (`pnpm dlx shadcn@latest add <component>`) [AGENTS.md:28]().
*   **Documentation Rules:** In web app docs (`apps/web/`), Markdown table syntax is forbidden; standard HTML `<table>` elements with `<thead>`, `<tbody>`, `<tr>`, `<th>`, and `<td>` must be used [AGENTS.md:29]().
*   **AI Gateway Integration:** When using the Vercel AI SDK (`ai`), pass model identifiers as plain strings (e.g. `model: "anthropic/claude-haiku-4.5"`) rather than importing provider constructors [AGENTS.md:31-45]().
*   **Portless Dev Servers:** Development servers must use `portless` to assign dynamic `.localhost` domains without hardcoded ports [AGENTS.md:47-65]().

**Sources:** [AGENTS.md:1-132]()

---

## 7. Release Workflow and Version Synchronization

`json-render` follows a manual, single-PR release model where maintainers oversee version increments and changelog curation [AGENTS.md:78]().

### Version Synchronization Mechanics
All public `@json-render/*` packages share a synchronized version number. The canonical version is defined in `packages/core/package.json` [AGENTS.md:80](), [scripts/sync-version.js:7-10]().

*   **`pnpm run version:sync`**: Reads the version from `@json-render/core` and updates all other workspace packages [scripts/sync-version.js:1-35]().
*   **`pnpm run version:check`**: Validates version parity across workspace packages, failing if discrepancies are found [scripts/check-version-sync.js:1-38]().

### Release Pipeline (`release.yml`)
The GitHub Actions release workflow automates publication upon merging to `main`:
1.  **Version Check Job:** Compares local package versions against npm registry state [.github/workflows/release.yml:17-63]().
2.  **Publish Job:** Builds packages and publishes public modules with provenance to npm [.github/workflows/release.yml:64-123]().
3.  **GitHub Release Job:** Extracts release notes from `CHANGELOG.md` between `<!-- release:start -->` and `<!-- release:end -->` tags and creates a GitHub release [.github/workflows/release.yml:124-166]().

**Sources:** [AGENTS.md:78-108](), [.github/workflows/release.yml:1-166](), [scripts/sync-version.js:1-35](), [scripts/check-version-sync.js:1-38]()

---

# Page: Skills System

# Skills System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [skills/codegen/SKILL.md](skills/codegen/SKILL.md)
- [skills/core/SKILL.md](skills/core/SKILL.md)
- [skills/image/SKILL.md](skills/image/SKILL.md)
- [skills/jotai/SKILL.md](skills/jotai/SKILL.md)
- [skills/mcp/SKILL.md](skills/mcp/SKILL.md)
- [skills/react-email/SKILL.md](skills/react-email/SKILL.md)
- [skills/react-native/SKILL.md](skills/react-native/SKILL.md)
- [skills/react-pdf/SKILL.md](skills/react-pdf/SKILL.md)
- [skills/redux/SKILL.md](skills/redux/SKILL.md)
- [skills/svelte/SKILL.md](skills/svelte/SKILL.md)

</details>



The **Skills System** in `json-render` provides a structured collection of AI instruction sets located in the `skills/` directory. These instruction files equip coding assistants (such as Cursor, Claude, and GitHub Copilot) with package-specific context, architectural constraints, and API usage patterns, ensuring that generated code adheres to framework rules and version requirements [apps/web/app/api/docs-chat/route.ts:15-20](), [skills/core/SKILL.md:1-4]().

## System Overview

Each package within the monorepo maintains a corresponding skill directory containing a `SKILL.md` file [apps/web/app/(main)/docs/skills/page.mdx:123](). These files define metadata, core concepts, and code generation instructions for LLMs [skills/core/SKILL.md:1-16](). 

### Natural Language to Code Entity Mapping

The following diagram maps high-level agent prompts and skill definitions (Natural Language Space) to concrete programmatic exports and runtime functions (Code Entity Space).

**Diagram: Skill-to-Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (AI Agents)"
        A["AgentInstructions"] -- "Reads" --> B["SKILL.md"]
        B -- "Package: core" --> C["CoreLogic"]
        B -- "Package: react" --> D["UIRendering"]
        B -- "Package: adapters" --> E["StateManagement"]
    end

    subgraph "Code Entity Space (Implementation)"
        C -- "Uses" --> C1["defineSchema"]
        C -- "Uses" --> C2["defineCatalog"]
        C -- "Uses" --> C3["createSpecStreamCompiler"]
        C -- "Uses" --> C4["buildUserPrompt"]

        D -- "Uses" --> D1["defineRegistry"]
        D -- "Uses" --> D2["Renderer"]
        D -- "Uses" --> D3["useBoundProp"]

        E -- "Uses" --> E1["reduxStateStore"]
        E -- "Uses" --> E2["jotaiStateStore"]
        E -- "Uses" --> E3["zustandStateStore"]
    end
```
Sources: [skills/core/SKILL.md:12-22](), [skills/core/SKILL.md:157-160](), [skills/react/SKILL.md:13-25](), [apps/web/app/(main)/docs/skills/page.mdx:105-119]()

---

## Installation via npx

Skills can be dynamically integrated into external project configurations using the `skills` CLI runner. This provisions the AI assistant with local context for specific `json-render` packages [apps/web/app/(main)/docs/skills/page.mdx:7-8]().

```bash
npx skills add vercel-labs/json-render --skill core
npx skills add vercel-labs/json-render --skill react
npx skills add vercel-labs/json-render --skill shadcn
```
Sources: [apps/web/app/(main)/docs/skills/page.mdx:31-49]()

---

## Available Skills by Package

### Foundational Skills
* **core**: Instructions for defining schemas via `defineSchema`, creating catalogs via `defineCatalog`, and handling `createSpecStreamCompiler` [skills/core/SKILL.md:6-16](). It also outlines `buildUserPrompt` parameters for multi-turn editing [skills/core/SKILL.md:152-167]().
* **codegen**: Rules for building custom exporters that transform UI specs into framework source code [skills/codegen/SKILL.md:6-9](). Covers tree walking functions like `traverseSpec`, `collectUsedComponents`, `collectStatePaths`, and `collectActions` [skills/codegen/SKILL.md:18-42](), alongside serialization helpers [skills/codegen/SKILL.md:48-63]().
* **mcp**: Directives for building Model Context Protocol apps using `createMcpApp()`, `registerJsonRenderTool()`, and `registerJsonRenderResource()` on the server, and `useJsonRenderApp()` on the client [skills/mcp/SKILL.md:14-71]().

### Renderer and Output Skills
* **react / vue / svelte / solid**: Framework-specific rendering patterns, defining type-safe registries with `defineRegistry`, and managing state binding via `useBoundProp` [skills/react/SKILL.md:138-139](), [skills/svelte/SKILL.md:218-230]().
* **react-pdf**: PDF document generation rules via `@react-pdf/renderer`, detailing `renderToBuffer`, `renderToStream`, and `renderToFile` [skills/react-pdf/SKILL.md:59-69]() alongside structural components like `Document`, `Page`, and `Table` [skills/react-pdf/SKILL.md:78-91]().
* **react-email**: Transactional email generation rules utilizing `@react-email/components`, covering `renderToHtml` and `renderToPlainText` [skills/react-email/SKILL.md:89-93]().
* **image**: Satori-based image generation rules for OG cards, covering `renderToSvg` and `renderToPng` [skills/image/SKILL.md:83-84]().
* **react-native**: Mobile component mapping, layout wrappers, and interactive patterns combining `Pressable` with `setState` [skills/react-native/SKILL.md:58-111]().
* **remotion**: Video timeline spec generation rules and frame rendering constraints [apps/web/app/(main)/docs/skills/page.mdx:81-83]().

### State Adapter Skills
These skills instruct agents on bridging external state containers into the `StateStore` contract:

| Adapter | Factory Function | Source |
| :--- | :--- | :--- |
| **Redux** | `reduxStateStore()` | [skills/redux/SKILL.md:6-8](), [skills/redux/SKILL.md:54-64]() |
| **Zustand** | `zustandStateStore()` | [apps/web/app/(main)/docs/skills/page.mdx:109-111]() |
| **Jotai** | `jotaiStateStore()` | [skills/jotai/SKILL.md:6-8](), [skills/jotai/SKILL.md:59-66]() |
| **XState** | `xstateStateStore()` | [apps/web/app/(main)/docs/skills/page.mdx:117-119]() |

Sources: [apps/web/app/(main)/docs/skills/page.mdx:57-119]()

---

## Implementation Details: Skill-Creator Tooling

The Skills system operates through metadata-driven instruction injection, guiding LLMs to construct valid schemas and validate types [skills/core/SKILL.md:39-55](), [skills/react/SKILL.md:12-25]().

**Diagram: SkillDrivenCodeGenerationFlow**
```mermaid
graph LR
    subgraph "AgentRuntime"
        U["UserPrompt"] --> AG["AIAgent"]
        SK["SKILL.md"] -- "SystemContext" --> AG
    end

    subgraph "LogicGeneration"
        AG -- "Generates" --> C["CatalogDefinition"]
        AG -- "Generates" --> R["RegistryImplementation"]
    end

    subgraph "Validation"
        C -- "CheckedBy" --> Z["ZodSchema"]
        R -- "TypeSafeVia" --> T["TypeScript"]
    end
```
Sources: [skills/core/SKILL.md:39-55](), [skills/react/SKILL.md:12-25]()

### Prop Expressions and State Handling
Skills instruct agents to utilize dynamic expressions instead of static literal values where reactivity is required:
* `$state`: One-way read from state paths [skills/core/SKILL.md:84]().
* `$bindState`: Two-way binding for form inputs, applied to the component's value prop [skills/core/SKILL.md:85](), [skills/react/SKILL.md:136-137](), [skills/react-native/SKILL.md:117-118]().
* `$bindItem`: Two-way binding for repeat item fields within collection scopes [skills/react-native/SKILL.md:119](), [skills/svelte/SKILL.md:213]().
* `$cond`: Conditional evaluation for rendering branches [skills/core/SKILL.md:87]().

Sources: [skills/core/SKILL.md:80-111](), [skills/react/SKILL.md:114-146](), [skills/react-native/SKILL.md:115-122](), [skills/svelte/SKILL.md:211-216]()

---

# Page: YAML Wire Format

# YAML Wire Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/yaml/package.json](packages/yaml/package.json)

</details>



The `YAML Wire Format` (implemented in `@json-render/yaml`) provides a high-performance, human-readable alternative to the standard JSONL patch protocol. It is designed specifically for Large Language Models (LLMs) that exhibit higher token efficiency and lower error rates when generating YAML compared to dense JSON structures. This package enables streaming UI generation, multi-turn refinement through specialized edit modes, and seamless integration with the Vercel AI SDK [packages/yaml/package.json:1-15]().

## Overview

While `json-render` defaults to [Streaming and JSONL Protocol](#3.3), the YAML wire format offers several advantages for complex Generative UI tasks:
- **Token Efficiency**: YAML's lack of repetitive quotes and braces reduces the total token count for UI specs [packages/yaml/package.json:5-15]().
- **Edit Semantics**: It supports advanced `merge`, `patch`, and `diff` modes, allowing the AI to update existing UI components without re-sending the entire specification [packages/yaml/package.json:5-15]().
- **Fenced Parsing**: Uses Markdown-style code fences (e.g., `yaml-spec`, `yaml-edit`, `yaml-patch`) to isolate UI definitions from conversational prose [packages/yaml/package.json:5-15]().

### System Architecture

The following diagram illustrates how the YAML wire format bridges the gap between the LLM's natural language output and the executable code registry.

**YAML Generation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserPrompt["User Prompt"] -- "Triggers" --> LLM_Generation["LLM Generation"]
        LLM_Generation -- "Outputs" --> ConversationalProse["Conversational Prose"]
        LLM_Generation -- "Outputs" --> YAML_Fences["YAML Fences (e.g., yaml-spec)"]
    end

    subgraph "CodeEntitySpace_yaml"
        YAML_Fences -- "Parsed by" --> createYamlTransform["createYamlTransform"]
        createYamlTransform -- "Compiles to" --> SpecObject["Spec Object"]
        SpecObject -- "Fed to" --> RendererComponent["Renderer Component"]
    end

    subgraph "RegistryAndCatalog"
        Catalog["Catalog"] -- "Generates" --> yamlPrompt["yamlPrompt"]
        yamlPrompt -- "Informs" --> LLM_Generation
        RendererComponent -- "Uses" --> ComponentRegistry["ComponentRegistry"]
    end
```
Sources: [packages/yaml/package.json:1-15]()

## YAML Prompt Generation

The `@json-render/yaml` package provides the `yamlPrompt` utility to generate system instructions tailored for YAML output. This utility extracts component definitions from the `Catalog` and formats them into a schema the LLM can follow by introspecting Zod types [packages/yaml/package.json:1-58]().

- **Standalone Mode**: The AI is instructed to output the full spec within a `yaml-spec` fence without any conversational text [packages/yaml/package.json:1-15]().
- **Edit Modes**: If a previous UI state exists, prompt builders provide the AI with the current spec (serialized as YAML) and instructions on how to apply updates using `yaml-patch` or `yaml-merge` [packages/yaml/package.json:5-15]().
- **Zod Introspection**: The prompt generator includes parsing logic to convert complex TypeScript types into human-readable YAML examples for the LLM [packages/yaml/package.json:47-58]().

For details, see [YAML Prompt Generation](#19.1).

Sources: [packages/yaml/package.json:1-58]()

## YAML Streaming and Edit Modes

Streaming YAML requires specialized parsers that can handle partial blocks and incremental updates. The library provides compilation and stream transformation functions to integrate with standard web streams and the Vercel AI SDK [packages/yaml/package.json:1-15]().

### Multi-Turn Refinement
One of the primary strengths of the YAML format is its support for `EditMode`. This allows the AI to perform surgical updates to a UI rather than regenerating the entire tree [packages/yaml/package.json:5-15]():
- **`merge`**: Deep merges new properties into the existing spec.
- **`patch`**: Applies RFC 6902-style operations expressed in YAML syntax.
- **`diff`**: Calculates the difference between the current state and the desired state to minimize token usage.

**Edit Mode Resolution Logic**
```mermaid
graph LR
    subgraph "InputProcessing"
        LLM_textStream["LLM Text Stream"] --> createYamlTransform["createYamlTransform"]
    end

    subgraph "ModeDetection"
        createYamlTransform --> FenceTypeCheck["Fence Type Check"]
        FenceTypeCheck -- "yaml-spec" --> FullReplace["Full Replace"]
        FenceTypeCheck -- "yaml-edit / yaml-merge" --> DeepMerge["Deep Merge"]
        FenceTypeCheck -- "yaml-patch" --> JSON_Patch["JSON Patch (RFC 6902)"]
    end

    subgraph "StateUpdate"
        FullReplace --> applySpecPatch_full["applySpecPatch"]
        DeepMerge --> deepMergeSpec["deepMergeSpec"]
        JSON_Patch --> applySpecPatch_patch["applySpecPatch"]
    end
```
Sources: [packages/yaml/package.json:1-15]()

For details, see [YAML Streaming and Edit Modes](#19.2).

## AI SDK Integration

Integrating YAML mode with the Vercel AI SDK involves wrapping text streams in transforms that identify and extract the YAML blocks. The package provides integration utilities to handle this pipeline automatically, ensuring that UI updates are processed as they arrive from the model [packages/yaml/package.json:1-15]().

| Feature | JSONL (Standard) | YAML Wire Format |
| :--- | :--- | :--- |
| **Primary Use** | High-speed progressive rendering | Complex UI refinement & editing |
| **Readability** | Low (dense patches) | High (structured blocks) |
| **LLM Token Usage** | Higher (syntax overhead) | Lower (cleaner structure) |
| **Edit Support** | Append-only patches | Merge, Patch, and Diff modes |

Sources: [packages/yaml/package.json:1-15]()

---

# Page: YAML Prompt Generation

# YAML Prompt Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)

</details>



## Purpose and Scope

YAML Prompt Generation is a specialized mode of operation within the `json-render` framework provided by the `@json-render/yaml` package. It offers an alternative to the default JSONL (JSON Lines) streaming protocol, optimized for language models that perform effectively with block-based YAML syntax and for complex multi-turn UI refinement workflows.

Sources: [packages/yaml/package.json:2-14](), [packages/yaml/src/prompt.ts:9-21]()

## Overview of YAML Mode

While the core framework relies on line-delimited JSON patches (RFC 6902) for high-performance incremental streaming, YAML mode prioritizes readability and native multi-line structural representation for both human developers and LLMs.

| Feature | JSONL Mode | YAML Mode |
| :--- | :--- | :--- |
| **Protocol** | Line-delimited JSON patches (RFC 6902) | Block-based YAML specifications |
| **Streaming** | Progressive element-by-element patching | Block-level parsing within fences |
| **Readability** | Optimized for machine parsing | Optimized for LLM instruction following |
| **Edit Logic** | State-heavy patching | Support for `merge`, `patch`, and `diff` modes |

Sources: [packages/yaml/package.json:2-14](), [packages/core/src/schema.ts:148-150]()

## The `yamlPrompt` Function and Introspection

The `yamlPrompt` function acts as the primary entry point for generating system prompts tailored to YAML output. It inspects a `Catalog` definition to produce a detailed system prompt describing available components, props, and rules.

Title: YAML Prompt Generation Flow
```mermaid
graph TD
    CatalogInput["CatalogDefinition"] --> yamlPromptFunc["yamlPrompt() [packages/yaml/src/prompt.ts]"]
    yamlPromptFunc --> formatZodTypeFunc["formatZodType() [packages/yaml/src/prompt.ts]"]
    yamlPromptFunc --> getExamplePropsFunc["getExampleProps() [packages/yaml/src/prompt.ts]"]
    formatZodTypeFunc --> SystemPrompt["SystemPromptString"]
    getExamplePropsFunc --> SystemPrompt
    SystemPrompt --> SpecFence["yaml-spec Fence"]
    SystemPrompt --> EditFence["yaml-edit Fence"]
    SystemPrompt --> PatchFence["yaml-patch Fence"]
```
Sources: [packages/yaml/src/prompt.ts:9-165]()

### Zod Introspection Logic
The function `formatZodType` traverses Zod schema definitions to emit TypeScript-like type signatures (e.g., `ZodOptional` becomes `?`, `ZodArray` becomes `Array<T>`). It supports `ZodString`, `ZodNumber`, `ZodBoolean`, `ZodLiteral`, `ZodEnum`, `ZodArray`, `ZodObject`, `ZodOptional`, `ZodNullable`, `ZodUnion`, `ZodRecord`, and `ZodDefault`.
[packages/yaml/src/prompt.ts:43-139]()

Additionally, `getExampleProps` extracts sample property objects from object schemas to guide the LLM on valid property configurations.
[packages/yaml/src/prompt.ts:141-210]()

Sources: [packages/yaml/src/prompt.ts:43-210]()

## YAML Fences

YAML mode utilizes specific Markdown code fences to encapsulate different specifications and edit operations.

### 1. `yaml-spec`
Used for **standalone** generation, where the LLM outputs the complete UI specification from scratch.
*   **Usage**: Initial UI generation when `YamlPromptOptions.mode` is set to `"standalone"`.
[packages/yaml/src/prompt.ts:9-16]()

### 2. `yaml-edit`
Used for **refinement** and **updates**. The LLM provides partial YAML blocks to update the current spec.
*   **Default Mode**: Defaults to `merge` logic, where partial objects are deep-merged into the existing specification tree.
[packages/yaml/src/prompt.ts:19]()

### 3. `yaml-patch`
A specialized edit fence used when patch-oriented edit modes are active.
[packages/core/src/schema.ts:148-150]()

Sources: [packages/yaml/src/prompt.ts:9-21](), [packages/core/src/schema.ts:148-150]()

## User Prompt Construction and Edit Modes

User prompt construction in YAML mode adapts depending on whether an existing UI specification is present. Functions in `@json-render/core` such as `buildEditUserPrompt` format existing state and instruct the model on how to apply changes using `patch`, `merge`, or `diff` strategies.

Title: YAML Refinement Sequence
```mermaid
sequenceDiagram
    participant AppLogic as "ApplicationLogic"
    participant YamlPkg as "yamlPrompt() [packages/yaml/src/prompt.ts]"
    participant CorePkg as "buildEditUserPrompt() [packages/core/src/schema.ts]"
    
    AppLogic->>YamlPkg: "yamlPrompt(catalog, options)"
    YamlPkg-->>AppLogic: "SystemPromptString"
    
    alt "Refinement Phase"
        AppLogic->>CorePkg: "buildEditUserPrompt({ currentSpec, format: 'yaml' })"
        CorePkg-->>AppLogic: "UserPromptWithContext"
    else "Initial Generation"
        AppLogic->>AppLogic: "ConstructInitialUserPrompt()"
    end
```
Sources: [packages/yaml/src/prompt.ts:9-21](), [packages/core/src/schema.ts:148-150]()

## Configuration, Prompt Context, and Rules

Developers can pass `YamlPromptOptions` to customize the system prompt generation:
1.  **System Intro**: Configured via `YamlPromptOptions.system`.
[packages/yaml/src/prompt.ts:11]()
2.  **Custom Rules**: Appended via `YamlPromptOptions.customRules`.
[packages/yaml/src/prompt.ts:17-18]()
3.  **Edit Modes**: Defined via `YamlPromptOptions.editModes`.
[packages/yaml/src/prompt.ts:19-20]()

Sources: [packages/yaml/src/prompt.ts:9-21](), [packages/core/src/schema.ts:196-208]()

---

# Page: YAML Streaming and Edit Modes

# YAML Streaming and Edit Modes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)
- [packages/yaml/package.json](packages/yaml/package.json)

</details>



This page documents the high-level streaming utilities and multi-turn edit modes provided by `@json-render/core` and the `@json-render/yaml` package [packages/core/CHANGELOG.md:38-42](). These features allow for progressive UI rendering and sophisticated "edit" behaviors where an AI can refine, patch, or merge updates into an existing UI specification rather than regenerating it from scratch.

## Overview of Streaming and Edit Modes

The framework supports two primary paradigms for delivering UI updates from an LLM: **Standalone Mode** (spec-only) and **Inline Mode** (conversational text interleaved with specs/patches). To support these, the core library provides compilers that transform raw text streams into live-updating UI specs.

Beyond simple generation, `json-render` supports **Universal Edit Modes** which define how the AI should interact with an existing spec [packages/core/CHANGELOG.md:38-42](). By default, the system uses the `patch` mode (RFC 6902), but it can also be configured for `merge` or `diff` behaviors to handle multi-turn refinement [packages/core/CHANGELOG.md:42-43]().

### Natural Language to Code Entity Space: Streaming Flow

The following diagram maps the conceptual flow of an AI response to the specific code entities in `@json-render/core` and `@json-render/yaml` that process it.

Natural Language Space to Code Entity Space (Streaming)
```mermaid
graph TD
    subgraph "NaturalLanguageSpace (LLM Output)"
        A["AI Text Stream"] --> B["Prose/Explanation"]
        A --> C["YAML/JSONL Blocks"]
    end

    subgraph "CodeEntitySpace (@json-render/core & @json-render/yaml)"
        D["pipeYamlRender / pipeJsonRender"]
        E["createMixedStreamParser"]
        F["createYamlStreamCompiler"]
        G["applySpecStreamPatch"]
        H["SpecDataPart"]
    end

    A -- "Raw Stream" --> D
    D -- "Filters Text" --> B
    D -- "Identifies Fences" --> E
    E -- "Parses Block" --> F
    F -- "Validates RFC 6902" --> G
    G -- "Updates Spec" --> H
```
Sources: [packages/yaml/package.json:5-14]()

## YAML Streaming and Wire Format

The `@json-render/yaml` package introduces YAML as a wire format alternative to JSONL, offering better readability for LLMs and potentially lower token usage for structural updates [packages/yaml/package.json:5-14](). It includes a streaming YAML parser, `yamlPrompt()` for system prompts, and an AI SDK transform (`pipeYamlRender`) as a drop-in alternative to JSONL streaming [packages/core/CHANGELOG.md:38-42](). It supports four fence types: `yaml-spec`, `yaml-edit`, `yaml-patch`, and `diff` [packages/core/CHANGELOG.md:40-41]().

### createYamlStreamCompiler
The `createYamlStreamCompiler` function is the YAML equivalent to the JSONL compiler. It processes YAML-fenced blocks from a stream and maintains an internal `Spec` state.

### pipeYamlRender
This is a drop-in replacement for `pipeJsonRender` designed for the **Vercel AI SDK**. It parses a mixed stream containing YAML blocks (using fences like `yaml-spec`, `yaml-edit`, or `yaml-patch`) and emits them as structured data parts while passing conversational text through [packages/core/CHANGELOG.md:40-41]().

### createYamlTransform
A low-level `TransformStream` utility that extracts YAML spec data from a text stream, enabling custom streaming pipelines outside of the Vercel AI SDK.

Sources: [packages/yaml/package.json:5-14](), [packages/yaml/package.json:47-51](), [packages/core/CHANGELOG.md:38-42]()

## Universal Edit Modes

Edit modes allow the system to instruct the AI on how to modify an existing UI. This is critical for multi-turn refinement where a user might say "make the header blue" or "add a delete button to the table." These universal edit modes are implemented in `@json-render/core` [packages/core/CHANGELOG.md:42-43]().

### Supported Edit Modes
The system supports three primary strategies for surgical spec refinement:

| Mode | Description | Key Utility |
| :--- | :--- | :--- |
| `patch` | **Default**. AI emits RFC 6902 patches (`add`, `remove`, `replace`). High precision. | `diffToPatches` |
| `merge` | AI emits a partial object that is deeply merged into the existing spec (RFC 7396). | `deepMergeSpec` |
| `diff` | AI emits a unified diff. The system converts this diff into patches internally. | `diffToPatches` |

These modes are available via the `editModes` option on `buildUserPrompt()` and `PromptOptions` [packages/core/CHANGELOG.md:43-44]().

### Multi-turn Data Flow
When a user requests a change, the `buildUserPrompt` function can be configured with specific `editModes` to include instructions for these refinement strategies.

Natural Language Space to Code Entity Space (Edit Modes)
```mermaid
graph LR
    subgraph "NaturalLanguageSpace (User Intent)"
        UI["'Add a logout button'"]
    end

    subgraph "CodeEntitySpace (Refinement)"
        CP["Catalog.prompt()"]
        BI["buildEditInstructions"]
        BEP["buildUserPrompt"]
        DMS["deepMergeSpec"]
        DTP["diffToPatches"]
    end

    UI --> BEP
    CP -- "Configures editModes" --> BI
    BI -- "Injected Rules" --> BEP
    BEP -- "Sent to LLM" --> LLM["LLM"]
    LLM -- "YAML Merge Block" --> DMS
    LLM -- "YAML Patch Block" --> DTP
```
Sources: [packages/yaml/package.json:47-51](), [packages/core/CHANGELOG.md:42-44]()

## Key Functions and Implementation

### buildEditInstructions
This utility generates the specific system prompt text that tells the LLM how to format its edits (e.g., using `yaml-patch` or `yaml-merge` fences) based on the selected `EditMode`. This is one of the new helpers introduced for universal edit modes [packages/core/CHANGELOG.md:44]().

### buildUserPrompt
The `buildUserPrompt` function facilitates multi-turn refinement by automatically attaching the current spec state to the user's message. It supports `format` and `serializer` options, enabling YAML as a wire format alongside JSON [packages/core/CHANGELOG.md:29-32]().

### buildEditUserPrompt
A specialized wrapper for `buildUserPrompt` that focuses on the refinement lifecycle, ensuring the LLM receives the correct `currentTree` and instructions for the active edit mode. This is a new helper for universal edit modes [packages/core/CHANGELOG.md:44]().

### deepMergeSpec
Implements RFC 7396 logic to merge partial spec updates into the main spec tree. This is used when the AI provides a "merge" style update instead of explicit path-based patches. This is a new helper for universal edit modes [packages/core/CHANGELOG.md:44]().

Sources: [packages/yaml/package.json:47-51](), [packages/core/CHANGELOG.md:29-32](), [packages/core/CHANGELOG.md:42-44]()

---

# Page: Migration and Changelog

# Migration and Changelog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [apps/web/content/docs/changelog.mdx](apps/web/content/docs/changelog.mdx)
- [apps/web/tests/fixtures/docs-baseline.json](apps/web/tests/fixtures/docs-baseline.json)
- [packages/codegen/CHANGELOG.md](packages/codegen/CHANGELOG.md)
- [packages/core/CHANGELOG.md](packages/core/CHANGELOG.md)
- [packages/react-native/CHANGELOG.md](packages/react-native/CHANGELOG.md)
- [packages/react/CHANGELOG.md](packages/react/CHANGELOG.md)
- [packages/remotion/CHANGELOG.md](packages/remotion/CHANGELOG.md)
- [packages/shadcn/CHANGELOG.md](packages/shadcn/CHANGELOG.md)

</details>



This page documents breaking changes, migration guides, and version history across packages in the `json-render` monorepo. It details the evolution from early string-token patterns to structured expressions, external state management adapters, and multi-platform generative UI rendering.

**Sources:** [CHANGELOG.md:1-30](), [packages/core/CHANGELOG.md:1-50]()

---

## Current Version

The latest stable release series is **v0.21.x**, featuring synchronized package versioning across the monorepo [CHANGELOG.md:3-12](). 

- **v0.21.1**: Fixed dotted form values, strict numeric validation, and Zod 4 `s.any()` type inference [CHANGELOG.md:3-25]().
- **v0.21.0**: Introduced the `@json-render/tanstack-start` renderer and experimental `experimental_composeSpec` Jev composition APIs [CHANGELOG.md:27-44]().
- **v0.20.0**: Added named slots for React components and item-relative nested repeats (`repeat.statePath`) [CHANGELOG.md:45-73]().
- **v0.19.0**: Added `defineDirective` and the `@json-render/directives` package for `$math`, `$format`, and `$t` [CHANGELOG.md:74-88]().
- **v0.18.0**: Introduced the Devtools suite (`@json-render/devtools` and framework adapters) [CHANGELOG.md:89-109]().

**Sources:** [CHANGELOG.md:3-110](), [packages/core/CHANGELOG.md:1-20]()

---

## Version Timeline and Code Entities

The following diagram bridges natural language feature names to their corresponding code entities and package modules across version milestones.

Title: Version Evolution and Code Entities
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        N21["TanStackStartRenderer"]
        N20["NamedSlots"]
        N19["CustomDirectives"]
        N18["DevtoolsSuite"]
    end
    subgraph "CodeEntitySpace"
        C21["TanStackStart @json-render/tanstack-start"]
        C20["defineRegistry @json-render/react"]
        C19["defineDirective @json-render/core"]
        C18["JsonRenderDevtools @json-render/devtools-react"]
    end
    N21 --> C21
    N20 --> C20
    N19 --> C19
    N18 --> C18
```
**Sources:** [CHANGELOG.md:1-110](), [packages/core/CHANGELOG.md:1-60]()

---

## Breaking Changes by Version

### v0.20.0

#### Custom Renderer Bridge `executeAction` Signature Change
Custom renderer bridges implementing the core `executeAction` callback must now accept an `ActionBinding` object instead of a bare action name string [CHANGELOG.md:63-66]().

**Migration:**
Update custom renderer bridge implementations to accept `ActionBinding`:
```typescript
// Before (conceptual)
executeAction(actionName: string, params: Record<string, unknown>)

// After (conceptual)
executeAction(binding: ActionBinding)
```
**Sources:** [CHANGELOG.md:63-66]()

### v0.12.1

#### Generation Mode Names Renamed
Generation modes were renamed from `"generate"` / `"chat"` to `"standalone"` / `"inline"` [packages/core/CHANGELOG.md:66-70]().

| Old Name | New Name | Description |
|----------|----------|-------------|
| `"generate"` | `"standalone"` | JSONL-only output stream [packages/core/CHANGELOG.md:68-69]() |
| `"chat"` | `"inline"` | Mixed text and JSONL output stream [packages/core/CHANGELOG.md:68-69]() |

**Sources:** [packages/core/CHANGELOG.md:66-70]()

### v0.9.0

#### `onStateChange` Signature Changed
The `onStateChange` callback now receives an array of change entries instead of being invoked once per individual path update [packages/codegen/CHANGELOG.md:93-104]().

**Migration:**
```typescript
// Before
onStateChange?: (path: string, value: unknown) => void

// After
onStateChange?: (changes: Array<{ path: string; value: unknown }>) => void
```

#### Server-Safe Schema Imports
To support Next.js App Router (RSC), catalog schema definitions must be imported from the `/schema` subpath to prevent client-side context initialization errors [packages/codegen/CHANGELOG.md:105-108]().

**Sources:** [packages/codegen/CHANGELOG.md:76-109](), [packages/react/CHANGELOG.md:142-179]()

---

## State Management Architecture

The following diagram maps the external state store abstractions (`StateStore`) to their respective framework implementations and adapter functions.

Title: State Store Architecture and Code Entities
```mermaid
classDiagram
    class StateProvider {
        +StateStore store
        +Record initialState
        +onStateChange(changes)
    }
    class StateStore {
        <<interface>>
        +get(path)
        +set(path, value)
        +update(updates)
        +subscribe(fn)
    }
    class ZustandAdapter {
        +zustandStateStore(config)
    }
    class ReduxAdapter {
        +reduxStateStore(config)
    }
    
    StateProvider o-- StateStore : "uses"
    ZustandAdapter ..|> StateStore : "implements"
    ReduxAdapter ..|> StateStore : "implements"
```
**Sources:** [packages/codegen/CHANGELOG.md:76-92](), [packages/react/CHANGELOG.md:146-162]()

---

## New Features and Improvements

- **v0.21.0**: Added `@json-render/tanstack-start` for JSON-defined full-stack applications with SSR loaders and file routes [CHANGELOG.md:27-32]().
- **v0.20.0**: Added named slots support (`header`, `footer`, `default`) across React and multi-platform renderers [CHANGELOG.md:45-50]().
- **v0.19.0**: Introduced `defineDirective` and `@json-render/directives` for computed expressions like `$math`, `$format`, and `$t` [CHANGELOG.md:74-79]().
- **v0.18.0**: Introduced `@json-render/devtools` and associated framework adapters with shadow-DOM isolation and element picking via `data-jr-key` [CHANGELOG.md:89-95]().

**Sources:** [CHANGELOG.md:27-110](), [packages/core/CHANGELOG.md:1-50]()

---

## Package Compatibility Matrix

| Package | Peer Dependencies | Supported Versions |
|---------|-------------------|--------------------|
| `@json-render/react` | `react`, `zod` | `^19.0.0`, `^4.0.0` |
| `@json-render/vue` | `vue`, `zod` | `^3.5.0`, `^4.0.0` |
| `@json-render/svelte` | `svelte`, `zod` | `^5.0.0`, `^4.0.0` |

**Sources:** [CHANGELOG.md:1-30](), [packages/core/CHANGELOG.md:1-20]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [apps/web/app/api/docs-chat/route.ts](apps/web/app/api/docs-chat/route.ts)
- [apps/web/lib/docs-navigation.ts](apps/web/lib/docs-navigation.ts)
- [apps/web/lib/page-titles.ts](apps/web/lib/page-titles.ts)
- [packages/core/README.md](packages/core/README.md)
- [packages/core/src/index.ts](packages/core/src/index.ts)
- [packages/core/src/schema.test.ts](packages/core/src/schema.test.ts)
- [packages/core/src/schema.ts](packages/core/src/schema.ts)
- [packages/core/tsconfig.check.json](packages/core/tsconfig.check.json)
- [packages/next/src/schema.test.ts](packages/next/src/schema.test.ts)
- [packages/next/src/schema.ts](packages/next/src/schema.ts)
- [packages/yaml/src/prompt.ts](packages/yaml/src/prompt.ts)
- [skills/core/SKILL.md](skills/core/SKILL.md)

</details>



This glossary defines the core terminology, technical abstractions, and domain-specific concepts used throughout the `json-render` framework. It serves as a reference for engineers to understand the mapping between high-level Generative UI concepts and their specific implementations in the codebase.

## Core Concepts

### Catalog
A **Catalog** is the central definition of "what" the AI can generate. It acts as a contract between the LLM and the application, defining available components, their property schemas (via Zod), and allowed actions.
*   **Implementation**: Defined using `defineCatalog` [packages/core/src/schema.ts:83-105]() in `@json-render/core`.
*   **Role**: Used to generate system prompts for LLMs via `catalog.prompt()` [packages/core/src/schema.ts:96]() and to provide type-safe validation for incoming specs via `catalog.validate()` [packages/core/src/schema.ts:99]().
*   **Sources**: [README.md:47-78](), [packages/core/src/schema.ts:82-104]()

### Spec (UI Specification)
A **Spec** is the JSON (or YAML) data structure that represents a UI tree. It follows a flat format to optimize for streaming and random access.
*   **Structure**: Contains a `root` element ID and an `elements` map where keys are IDs and values are element definitions (type, props, children). [packages/core/src/schema.test.ts:10-22]()
*   **Sources**: [README.md:152-166](), [packages/core/src/index.ts:7-10]()

### Registry
While the Catalog defines the *interface*, the **Registry** defines the *implementation*. It maps component names from the Catalog to actual platform-specific components (e.g., React components, Vue components).
*   **Implementation**: Created via `defineRegistry` in platform renderer packages [README.md:89-94]().
*   **Sources**: [README.md:83-104]()

### StateStore
An interface that abstracts state management, allowing `json-render` to work with internal state or external libraries (Redux, Zustand, etc.).
*   **Interface**: Manages state mutations, subscriptions, and snapshots. [packages/core/src/index.ts:18-19]()
*   **Adapters**: Created via `createStateStore` [packages/core/src/index.ts:65-66]() and provided in packages like `@json-render/redux`, `@json-render/zustand`, and `@json-render/xstate`.
*   **Sources**: [packages/core/src/index.ts:18-19](), [packages/core/src/index.ts:65-66]()

### Generative UI
The overarching concept behind `json-render`. It refers to the process where AI generates user interfaces from natural language prompts, constrained by predefined components and actions. This ensures predictable and safe output within guardrails.
*   **Purpose**: To enable dynamic, personalized UI generation without sacrificing reliability.
*   **Sources**: [README.md:3-5](), [README.md:41-43]()

---

## Technical Mapping: Logic to Code

The following diagram bridges the natural language concepts of the Generative UI pipeline to the specific code entities in the repository.

### Pipeline Data Flow
```mermaid
graph TD
    UserPrompt[""UserPrompt""] --> UserPromptBuilder[""buildUserPrompt()""]
    CatalogDef[""defineCatalog()""] --> PromptGen[""catalog.prompt()""]
    PromptGen --> AIResponse[""AIResponse""]
    AIResponse --> UIStreamHook[""useUIStream()""]
    UIStreamHook --> SpecStreamCompiler[""createSpecStreamCompiler()""]
    SpecStreamCompiler --> SpecObject[""SpecObject""]
    SpecObject --> RendererComponent[""Renderer""]
    RegistryDef[""defineRegistry()""] --> RendererComponent
```
Sources: [README.md:47-114](), [packages/core/src/index.ts:51-62](), [packages/core/src/index.ts:212-216](), [packages/core/src/schema.ts:83-105]()

---

## Expressions and Bindings

### PropExpression
Special objects in a Spec that allow props or visibility to be dynamic rather than static. These are resolved at runtime.
*   **`$state`**: Resolves a value from the `StateStore` using a JSON pointer. [packages/core/src/index.ts:81-85]()
*   **`$item` / `$index`**: Used within repeat scopes to access the current iteration's data or index. [packages/core/src/index.ts:81-85]()
*   **`$computed`**: Executes a registered computed function at runtime. [packages/core/src/index.ts:81-85]()
*   **`$template`**: String interpolation for state values. [packages/core/src/index.ts:81-85]()
*   **Sources**: [packages/core/src/index.ts:81-85](), [skills/core/SKILL.md:100-102]()

### Two-Way Binding
Allows UI components to write values back to the state automatically.
*   **`$bindState`**: Maps a component's internal change event directly to a state path for two-way binding. [skills/core/SKILL.md:100-102]()
*   **`$bindItem`**: Similar to `$bindState` but specifically for binding to a field of an item within a `repeat` scope. [skills/core/SKILL.md:100-102]()
*   **Implementation**: Resolved by property resolution helpers like `resolveBoundProp` or `resolveBindings`. [packages/core/src/index.ts:87-92]()
*   **Sources**: [packages/core/src/index.ts:87-92](), [skills/core/SKILL.md:100-102]()

### Directives
Pre-built or custom functions that can be used within `$computed` expressions to perform common data transformations or logic.
*   **Package**: `@json-render/directives` provides built-in directives like `$format`, `$math`, `$concat`, `$count`, `$truncate`, `$pluralize`, `$join`, and `$t`. [README.md:147]()
*   **Implementation**: Registered via `createDirectiveRegistry` and evaluated using `defineDirective`. [packages/core/src/index.ts:94-101]()
*   **Sources**: [README.md:147](), [packages/core/src/index.ts:94-101]()

---

## Streaming and Wire Formats

### JSONL (JSON Lines) / SpecStream
The default streaming protocol where the AI outputs a sequence of JSON objects representing RFC 6902 JSON Patches that modify the Spec incrementally.
*   **Implementation**: Handled by `createSpecStreamCompiler` and `applySpecStreamPatch`. [packages/core/src/index.ts:48-62]()
*   **Sources**: [packages/core/src/index.ts:24-33](), [packages/core/src/index.ts:48-62]()

### YAML Wire Format
An alternative to JSONL that uses YAML fences (`yaml-spec`, `yaml-patch`, `yaml-edit`) for better LLM readability and surgical refinement.
*   **Package**: `@json-render/yaml` and prompt generators. [apps/web/lib/docs-navigation.ts:116](), [packages/yaml/src/prompt.ts:9-21]()
*   **Sources**: [apps/web/lib/docs-navigation.ts:116](), [packages/yaml/src/prompt.ts:9-21]()

### Generation Modes
| Mode | Description |
| :--- | :--- |
| **Standalone** | The LLM outputs only the UI Spec/Patches. [packages/core/src/schema.ts:141-147]() |
| **Inline** | The LLM outputs a mix of natural language text and UI Specs. [packages/core/src/schema.ts:141-147]() |
*   **Sources**: [packages/core/src/schema.ts:141-147]()

---

## Architecture Entity Mapping

This diagram associates system behaviors with specific functions and files in the monorepo.

### System Architecture
```mermaid
graph LR
    SchemaDef[""defineSchema()""] --> SpecValidator[""validateSpec()""]
    EditModeLogic[""buildEditInstructions()""] --> SchemaDef
    PromptBuilder[""buildUserPrompt()""] --> ReactRenderer[""Renderer""]
    StateManagement[""createStateStore()""] --> ReactRenderer
    StreamProcess[""createSpecStreamCompiler()""] --> ReactRenderer
    PropResolution[""resolveElementProps()""] --> ReactRenderer
```
Sources: [README.md:119-151](), [packages/core/src/schema.ts:1-77](), [packages/core/src/index.ts:179-212](), [packages/core/src/index.ts:218-231](), [packages/core/src/index.ts:88-92](), [packages/core/src/index.ts:65-66]()

---

## Validation and Guardrails

### Auto-Fix
A mechanism that detects common LLM errors in the generated Spec and corrects them before rendering.
*   **Implementation**: `autoFixSpec` in `@json-render/core`. [packages/core/src/index.ts:179-181]()
*   **Sources**: [packages/core/src/index.ts:179-181]()

### Field Validation
Component-level validation logic that runs on triggers like `blur`, `change`, or `submit`.
*   **Functions**: Configured via `ValidationConfig` and validation check functions. [packages/core/src/index.ts:153-171]()
*   **Sources**: [packages/core/src/index.ts:153-171]()

### Watchers
Elements can watch specific state paths and trigger defined actions when values change.
*   **Structure**: Defined alongside element definitions in schema specifications. [packages/core/src/schema.test.ts:10-22]()
*   **Sources**: [packages/core/src/schema.test.ts:10-22]()

### Edit Modes
Strategies for multi-turn spec refinement, allowing the AI to modify existing UIs surgically.
*   **Strategies**: `patch` (RFC 6902), `merge` (RFC 7396), and `diff`. [packages/core/src/schema.ts:2()]-[packages/core/src/schema.ts:3()], [packages/core/src/index.ts:221-231]()
*   **Sources**: [packages/core/src/schema.ts:2-3](), [packages/core/src/index.ts:221-231]()