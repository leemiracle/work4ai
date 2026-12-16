<!-- source: DeepWiki mcp.deepwiki.com · repo vercel-labs/json-render · page 14 Web Application · fetched 2026-11-19 -->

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

