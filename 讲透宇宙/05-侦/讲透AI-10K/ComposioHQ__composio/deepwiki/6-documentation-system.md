<!-- source: DeepWiki mcp.deepwiki.com · repo ComposioHQ/composio · page 6 Documentation System · fetched 2026-11-19 -->

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/agent-guidance/context/pipelines.md](docs/agent-guidance/context/pipelines.md)
- [docs/app/api/og/route.tsx](docs/app/api/og/route.tsx)
- [docs/app/layout.tsx](docs/app/layout.tsx)
- [docs/bun.lock](docs/bun.lock)
- [docs/components/toolkits/faq-section.tsx](docs/components/toolkits/faq-section.tsx)
- [docs/content/docs/auth-configuration/connected-accounts.mdx](docs/content/docs/auth-configuration/connected-accounts.mdx)
- [docs/content/docs/auth-configuration/custom-auth-params.mdx](docs/content/docs/auth-configuration/custom-auth-params.mdx)
- [docs/content/docs/how-composio-works.mdx](docs/content/docs/how-composio-works.mdx)
- [docs/content/docs/index.mdx](docs/content/docs/index.mdx)
- [docs/content/docs/quickstart.mdx](docs/content/docs/quickstart.mdx)
- [docs/content/docs/sandbox/remote.mdx](docs/content/docs/sandbox/remote.mdx)
- [docs/content/docs/tools-direct/executing-tools.mdx](docs/content/docs/tools-direct/executing-tools.mdx)
- [docs/content/docs/tools-direct/fetching-tools.mdx](docs/content/docs/tools-direct/fetching-tools.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/after-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/before-execution-modifiers.mdx)
- [docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx](docs/content/docs/tools-direct/modify-tool-behavior/schema-modifiers.mdx)
- [docs/content/docs/tools-direct/toolkit-versioning.mdx](docs/content/docs/tools-direct/toolkit-versioning.mdx)
- [docs/lib/llm-guardrails/direct-execution.ts](docs/lib/llm-guardrails/direct-execution.ts)
- [docs/lib/llm-guardrails/session.ts](docs/lib/llm-guardrails/session.ts)
- [docs/lib/llm-guardrails/terminology.ts](docs/lib/llm-guardrails/terminology.ts)
- [docs/lib/source.ts](docs/lib/source.ts)
- [docs/lib/utils.ts](docs/lib/utils.ts)
- [docs/mdx-components.tsx](docs/mdx-components.tsx)
- [docs/package.json](docs/package.json)
- [docs/scripts/validate-sdk-doc-links.ts](docs/scripts/validate-sdk-doc-links.ts)
- [docs/tests/static/content.test.ts](docs/tests/static/content.test.ts)
- [docs/tests/static/execute-version.test.ts](docs/tests/static/execute-version.test.ts)
- [docs/tests/static/og-image.test.ts](docs/tests/static/og-image.test.ts)
- [docs/tests/static/sdk-doc-links.test.ts](docs/tests/static/sdk-doc-links.test.ts)

</details>



The Documentation System is a Next.js application (`@composio/docs`) located in `docs/package.json:1-154` that powers [https://docs.composio.dev](https://docs.composio.dev). It integrates the Fumadocs documentation framework, processes multi-source content (MDX files, OpenAPI specs, toolkit metadata, and a knowledge base), and serves a dual audience: human readers via an interactive Next.js web UI, and AI coding agents via structured LLM-optimized endpoints (`/llms.txt`, `/llms-full.txt`).

For deep technical details, see the child pages:
- [Content Loading & Processing](#6.1)
- [Toolkits Catalog & Meta Tools Generation](#6.2)
- [API & SDK Reference Generation](#6.3)
- [Site Configuration, Navigation & Styling](#6.4)
- [AI Integration (LLM Context, Search & Ask AI)](#6.5)
- [Knowledge Base, Changelog & Migration Guides](#6.6)

---

## System Purpose and Scope

The documentation system is designed to fulfill several critical roles in the Composio monorepo:
- **Multi-Source Content Ingestion**: Loads core documentation, API references, toolkits catalogs, code examples, and knowledge base articles from local MDX collections and external OpenAPI specifications `[docs/lib/source.ts:1-194]()`.
- **Build-Time Generation**: Executes prebuild and postinstall scripts (e.g., KB generation, agent index building, content freshness tracking) defined in `[docs/package.json:8-23]()`.
- **Dual-Audience Delivery**: Renders rich interactive React components for humans while generating clean markdown and LLM context files for AI agents.
- **Search & Discovery**: Integrates Algolia search and custom search dialogs `[docs/app/layout.tsx:145-151]()` alongside semantic KB searches `[docs/package.json:11-16]()`.

---

## Architecture Overview

The system architecture coordinates content loading, transformations, and routing across Next.js and Fumadocs loaders:

```mermaid
graph TB
    subgraph "Content Sources"
        MDX["MDX Files<br/>/content/docs/**/*.mdx"]
        OpenAPI["OpenAPI Spec<br/>/public/openapi.json"]
        ToolkitsData["Toolkit Metadata<br/>/public/toolkits.json"]
        KBData["Knowledge Base<br/>/content/kb/**/*.mdx"]
    end
    
    subgraph "Fumadocs Loaders"
        DocsLoader["source<br/>loader({baseUrl: '/docs'})"]
        RefLoader["getReferenceSource()"]
        ToolkitsLoader["toolkitsSource"]
        KBSource["knowledgeBaseSource"]
    end
    
    subgraph "Next.js & App Routes"
        DocsPages["/docs/[...slug]"]
        RefPages["/reference/[...slug]"]
        ToolkitPages["/toolkits/[...slug]"]
        LLMIndex["/llms.txt & /llms-full.txt"]
    end
    
    subgraph "Output Audiences"
        WebUI["Human Readers<br/>Interactive Web UI & Search"]
        LLMAgents["AI Agents<br/>LLM Context & Agent Skills"]
    end
    
    MDX --> DocsLoader
    OpenAPI --> RefLoader
    ToolkitsData --> ToolkitsLoader
    KBData --> KBSource
    
    DocsLoader --> DocsPages
    RefLoader --> RefPages
    ToolkitsLoader --> ToolkitPages
    
    DocsPages --> WebUI
    RefPages --> WebUI
    ToolkitPages --> WebUI
    DocsLoader --> LLMIndex
    LLMIndex --> LLMAgents
```

Sources: `[docs/lib/source.ts:44-190]`, `[docs/package.json:8-47]`

---

## Sub-Topics Overview

### 1. Content Loading & Processing
The docs app uses the Fumadocs loader system (`loader`, `multiple`) configured in `[docs/lib/source.ts:14-16]()` to manage distinct content collections (`docs`, `reference`, `examples`, `toolkits`, `knowledgeBase`, and `changelog`). MDX files are parsed with custom MDX components (`[docs/mdx-components.tsx:96-189]()`), and build scripts validate links and clean markdown transformations.
- For details, see [Content Loading & Processing](#6.1).
- Sources: `[docs/lib/source.ts:1-194]`, `[docs/mdx-components.tsx:1-190]`

### 2. Toolkits Catalog & Meta Tools Generation
Toolkits and meta tools are compiled into static assets (`toolkits.json`, `meta-tools.json`) via build scripts (`[docs/package.json:33-35]()`). These assets power the toolkit catalog landing pages `[docs/mdx-components.tsx:132-133]()` and runtime meta-tool discovery for agents `[docs/content/docs/how-composio-works.mdx:109-116]()`.
- For details, see [Toolkits Catalog & Meta Tools Generation](#6.2).
- Sources: `[docs/package.json:33-35]`, `[docs/mdx-components.tsx:1-190]`

### 3. API & SDK Reference Generation
OpenAPI specifications (v3.0 and v3.1) are loaded and parsed using `fumadocs-openapi` server plugins `[docs/lib/source.ts:18-19]()`. The reference generation pipeline handles operation ordering, tag filtering, deprecation badges, and custom schema UI components.
- For details, see [API & SDK Reference Generation](#6.3).
- Sources: `[docs/lib/source.ts:1-190]`

### 4. Site Configuration, Navigation & Styling
Next.js routing, redirects, and product layout switching are managed via `next.config.mjs` and `[docs/app/layout.tsx:78-159]()`. The UI theme integrates Tailwind CSS, custom fonts (`ABCDiatype`, `JetBrains_Mono`), and Fumadocs UI provider configurations `[docs/app/layout.tsx:136-152]()`.
- For details, see [Site Configuration, Navigation & Styling](#6.4).
- Sources: `[docs/app/layout.tsx:1-160]`, `[docs/package.json:73-85]`

### 5. AI Integration (LLM Context, Search & Ask AI)
To support autonomous coding agents and interactive queries, the docs system exposes specialized text endpoints (`/llms.txt`, `/llms-full.txt`), integrates Algolia search synchronization `[docs/package.json:28-29]()`, and provides the `CustomSearchDialog` component `[docs/app/layout.tsx:9]()`.
- For details, see [AI Integration (LLM Context, Search & Ask AI)](#6.5).
- Sources: `[docs/package.json:28-29]`, `[docs/app/layout.tsx:1-160]`

### 6. Knowledge Base, Changelog & Migration Guides
The system maintains a semantic knowledge base (`kb/`) pipeline (`[docs/package.json:11-16]`), changelog notification workflows, framework migration guides, and agent-guidance documentation to ensure that both users and developers stay synchronized with SDK updates.
- For details, see [Knowledge Base, Changelog & Migration Guides](#6.6).
- Sources: `[docs/package.json:8-47]`, `[docs/lib/source.ts:173-194]`

---

