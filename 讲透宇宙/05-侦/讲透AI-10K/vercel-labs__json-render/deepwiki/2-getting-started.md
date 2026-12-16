<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 2 Getting Started · fetched 2026-11-19 -->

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

