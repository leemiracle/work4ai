<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 1 Overview · fetched 2026-11-19 -->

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

