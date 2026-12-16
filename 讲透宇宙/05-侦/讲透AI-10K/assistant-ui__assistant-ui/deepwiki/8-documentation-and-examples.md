<!-- source: DeepWiki mcp.deepwiki.com · repo assistant-ui/assistant-ui · page 8 Documentation and Examples · fetched 2026-11-19 -->

# Documentation and Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/app/(home)/layout.tsx](apps/docs/app/(home)/layout.tsx)
- [apps/docs/app/(home)/page.tsx](apps/docs/app/(home)/page.tsx)
- [apps/docs/app/layout.tsx](apps/docs/app/layout.tsx)
- [apps/docs/components/docs/layout/docs-header.tsx](apps/docs/components/docs/layout/docs-header.tsx)
- [apps/docs/components/home/hero.tsx](apps/docs/components/home/hero.tsx)
- [apps/docs/components/shared/footer.tsx](apps/docs/components/shared/footer.tsx)
- [apps/docs/components/shared/header.tsx](apps/docs/components/shared/header.tsx)
- [apps/docs/components/shared/more-dropdown.tsx](apps/docs/components/shared/more-dropdown.tsx)
- [apps/docs/components/shared/nav-items.tsx](apps/docs/components/shared/nav-items.tsx)
- [apps/docs/components/shared/sub-project-layout.tsx](apps/docs/components/shared/sub-project-layout.tsx)
- [apps/docs/lib/constants.ts](apps/docs/lib/constants.ts)
- [apps/docs/package.json](apps/docs/package.json)
- [apps/registry/package.json](apps/registry/package.json)
- [examples/with-cloud/package.json](examples/with-cloud/package.json)
- [examples/with-external-store/package.json](examples/with-external-store/package.json)
- [examples/with-ffmpeg/package.json](examples/with-ffmpeg/package.json)
- [examples/with-langgraph/package.json](examples/with-langgraph/package.json)
- [examples/with-react-hook-form/package.json](examples/with-react-hook-form/package.json)
- [package.json](package.json)

</details>



## Purpose and Scope

This page provides an overview of the documentation infrastructure and example projects included in the `assistant-ui` repository. It covers the Next.js and Fumadocs-based documentation site, the interactive example showcase, and the catalog of projects demonstrating various integration patterns across web, mobile, and terminal environments.

The documentation is organized into two primary sections:
1.  **Docs**: Technical guides, API references, and conceptual overviews.
2.  **Examples**: Interactive demonstrations and code samples for specific use cases.

For details on the documentation site's technical implementation, see [Documentation Site Architecture](#8.1). For an in-depth catalog of example projects, see [Example Projects](#8.2).

---

## Documentation Infrastructure

The documentation site is a Next.js application located in `apps/docs` [apps/docs/package.json:2](). It serves as the primary hub for the ecosystem, featuring comprehensive guides and an integrated AI assistant to help developers navigate the library.

### Site Architecture and Navigation
The site utilizes `Fumadocs` for content management and navigation [apps/docs/package.json:61-63](). The build process involves generating reference documentation and source snapshots via specialized scripts including `generate:type-docs` (via `tsx ./scripts/generate-type-docs.mts`) and `generate:source-snapshot` (via `tsx ./scripts/generate-source-snapshot.mts`) [apps/docs/package.json:8-11](). The site is structured using the Next.js App Router, supporting dynamic MDX rendering and page tree navigation.

The site includes a landing page with feature highlights and an `ExampleShowcase` [apps/docs/app/(home)/page.tsx:12,24](). A persistent header provides access to site-wide search and an "Ask AI" assistant powered by the library's own components [apps/docs/components/shared/header.tsx:143-157]().

**Core Documentation Stack:**
| Component / Tool | Role |
|---------|------|
| `Fumadocs` | MDX processing, page tree generation, and UI components [apps/docs/package.json:61-63]() |
| `Next.js` | Application framework [apps/docs/package.json:70]() |
| `Tailwind CSS` | Styling system [apps/docs/package.json:116]() |
| `AI SDK` | Backend for the docs assistant and examples [apps/docs/package.json:17-19,48]() |

### AI-Powered Docs Assistant
The documentation features a specialized `AskAIButton` integrated into the `DocsHeader` [apps/docs/components/docs/layout/docs-header.tsx:35-53](). This is supported by a `source-snapshot.json` generated during the build process to provide the LLM with context about the repository [apps/docs/package.json:11](). The site also exposes a documentation index for AI agents at `/llms.txt` [apps/docs/app/layout.tsx:104-111](). 

**Documentation Site Architecture**

The diagram below bridges the physical file structure to the logical documentation rendering pipeline and the site's structural layout.

```mermaid
graph TD
    subgraph "Natural Language & Content Space"
        ["Docs Content<br/>(apps/docs/content)"]
        ["Reference Docs<br/>(apps/docs/generated)"]
    end

    subgraph "Code Entity Space"
        ["generate-type-docs.mts<br/>(apps/docs/scripts)"]
        ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"]
        ["Layout<br/>(apps/docs/app/layout.tsx)"]
        ["AskAIButton<br/>(apps/docs/components/docs/layout/docs-header.tsx)"]
        ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"]
    end

    subgraph "Next.js App Runtime"
        ["Docs Page Router<br/>(apps/docs/app/docs)"]
        ["pnpm build<br/>(apps/docs/package.json)"]
        ["fumadocs-core<br/>(node_modules)"]
    end

    ["Docs Content<br/>(apps/docs/content)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["pnpm build<br/>(apps/docs/package.json)"] --> ["generate-type-docs.mts<br/>(apps/docs/scripts)"]
    ["pnpm build<br/>(apps/docs/package.json)"] --> ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"]
    ["generate-type-docs.mts<br/>(apps/docs/scripts)"] --> ["Reference Docs<br/>(apps/docs/generated)"]
    ["Reference Docs<br/>(apps/docs/generated)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["generate-source-snapshot.mts<br/>(apps/docs/scripts)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
    ["AskAIButton<br/>(apps/docs/components/docs/layout/docs-header.tsx)"] --> ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"]
    ["useAssistantPanel<br/>(apps/docs/components/docs/assistant/context)"] --> ["Layout<br/>(apps/docs/app/layout.tsx)"]
    ["fumadocs-core<br/>(node_modules)"] --> ["Docs Page Router<br/>(apps/docs/app/docs)"]
```
**Sources:** [apps/docs/package.json:8-13](), [apps/docs/app/layout.tsx:104-112](), [apps/docs/components/docs/layout/docs-header.tsx:35-53]()

---

## Example Projects

The `assistant-ui` monorepo includes a wide variety of example applications located in the `examples/*` directory. These serve as reference implementations and templates for developers.

### Catalog of Integration Examples

| Example | Integration Target | Key Feature |
|-----------|-------------------|------------------|
| `with-ai-sdk` | Vercel AI SDK | Standard integration using `@assistant-ui/react-ai-sdk` [apps/docs/package.json:23]() |
| `with-langgraph` | LangGraph | Agentic workflows using `@assistant-ui/react-langchain` [examples/with-langgraph/package.json:13-17]() |
| `with-react-hook-form` | React Hook Form | Connecting AI chat to form state via `@assistant-ui/react-hook-form` [examples/with-react-hook-form/package.json:15]() |
| `with-external-store` | Custom State | Synchronizing with non-library state using `useExternalStoreRuntime` [examples/with-external-store/package.json:12]() |
| `with-ffmpeg` | WASM / FFmpeg | Client-side media processing tool execution [examples/with-ffmpeg/package.json:17-18]() |

For a complete list including `with-expo`, `with-livekit`, `with-pi`, and `with-eve`, see [Example Projects](#8.2).

### Example Runtime Integration

This diagram illustrates how an example project bridges high-level UI components to the library runtimes and external AI frameworks.

```mermaid
graph LR
    subgraph "Example App Space"
        ["Example App<br/>(examples/with-*)"]
        ["UI Components<br/>(@assistant-ui/ui)"]
    end

    subgraph "Package Entity Space"
        ["@assistant-ui/react"]
        ["@assistant-ui/react-ai-sdk"]
        ["@assistant-ui/react-langchain"]
    end

    subgraph "External Providers"
        ["ai (Vercel AI SDK)"]
        ["@langchain/langgraph-sdk"]
    end

    ["Example App<br/>(examples/with-*)"] --> ["UI Components<br/>(@assistant-ui/ui)"]
    ["UI Components<br/>(@assistant-ui/ui)"] --> ["@assistant-ui/react"]
    ["Example App<br/>(examples/with-*)"] --> ["@assistant-ui/react-ai-sdk"]
    ["Example App<br/>(examples/with-*)"] --> ["@assistant-ui/react-langchain"]
    ["@assistant-ui/react-ai-sdk"] --> ["ai (Vercel AI SDK)"]
    ["@assistant-ui/react-langchain"] --> ["@langchain/langgraph-sdk"]
```
**Sources:** [examples/with-langgraph/package.json:12-17](), [examples/with-react-hook-form/package.json:13-17](), [apps/registry/package.json:16-20]()

---

## Showcase and Discovery

The repository provides multiple entry points for discovery:
- **Registry**: Pre-built components are distributed via a registry system in `apps/registry` that allows for easy installation into existing projects using `tsx ./scripts/build-registry.ts` [apps/registry/package.json:7-8]().
- **Monorepo Scripts**: The root `package.json` provides scripts to manage the documentation and templates, including `docs:dev` (Turborepo filtered) and `sync-templates` [package.json:9,22]().
- **Global Build**: Turborepo orchestrates the build process across all packages, examples, and documentation to ensure type safety and consistency [package.json:12,38]().

**Sources:** [package.json:7-29](), [apps/registry/package.json:1-8](), [apps/docs/app/(home)/page.tsx:12-28]()

---

