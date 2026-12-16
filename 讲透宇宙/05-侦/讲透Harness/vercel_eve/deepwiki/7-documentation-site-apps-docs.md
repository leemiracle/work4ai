<!-- source: DeepWiki mcp.deepwiki.com · repo vercel/eve · page 7 Documentation Site (apps/docs) · fetched 2026-11-13 -->

# Documentation Site (apps/docs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/docs/.gitignore](apps/docs/.gitignore)
- [apps/docs/AGENTS.md](apps/docs/AGENTS.md)
- [apps/docs/app/(nights)/layout.tsx](apps/docs/app/(nights)/layout.tsx)
- [apps/docs/app/(nights)/nights/nights-galaxy.tsx](apps/docs/app/(nights)/nights/nights-galaxy.tsx)
- [apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts](apps/docs/app/(nights)/nights/rasterize-svg-to-texture.ts)
- [apps/docs/app/(nights)/nights/rgb-logo.ts](apps/docs/app/(nights)/nights/rgb-logo.ts)
- [apps/docs/app/[lang]/(home)/page.tsx](apps/docs/app/[lang]/(home)/page.tsx)
- [apps/docs/app/[lang]/benchmarks/opengraph-image.tsx](apps/docs/app/[lang]/benchmarks/opengraph-image.tsx)
- [apps/docs/app/[lang]/benchmarks/page.tsx](apps/docs/app/[lang]/benchmarks/page.tsx)
- [apps/docs/app/[lang]/benchmarks/results-table.tsx](apps/docs/app/[lang]/benchmarks/results-table.tsx)
- [apps/docs/app/[lang]/benchmarks/twitter-image.tsx](apps/docs/app/[lang]/benchmarks/twitter-image.tsx)
- [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx](apps/docs/app/[lang]/docs/[[...slug]]/page.tsx)
- [apps/docs/app/[lang]/layout.tsx](apps/docs/app/[lang]/layout.tsx)
- [apps/docs/app/[lang]/resources/page.tsx](apps/docs/app/[lang]/resources/page.tsx)
- [apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx](apps/docs/app/[lang]/templates/[slug]/opengraph-image.tsx)
- [apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx](apps/docs/app/[lang]/templates/[slug]/twitter-image.tsx)
- [apps/docs/app/robots.ts](apps/docs/app/robots.ts)
- [apps/docs/app/sitemap.ts](apps/docs/app/sitemap.ts)
- [apps/docs/app/styles/geistdocs.css](apps/docs/app/styles/geistdocs.css)
- [apps/docs/components/geistdocs/docs-layout.tsx](apps/docs/components/geistdocs/docs-layout.tsx)
- [apps/docs/components/geistdocs/edit-on-github.tsx](apps/docs/components/geistdocs/edit-on-github.tsx)
- [apps/docs/geistdocs.tsx](apps/docs/geistdocs.tsx)
- [apps/docs/lib/geistdocs/canonical.test.ts](apps/docs/lib/geistdocs/canonical.test.ts)
- [apps/docs/lib/geistdocs/canonical.ts](apps/docs/lib/geistdocs/canonical.ts)
- [apps/docs/lib/geistdocs/og.ts](apps/docs/lib/geistdocs/og.ts)
- [apps/docs/lib/geistdocs/page-title.test.ts](apps/docs/lib/geistdocs/page-title.test.ts)
- [apps/docs/lib/geistdocs/page-title.ts](apps/docs/lib/geistdocs/page-title.ts)
- [apps/docs/lib/geistdocs/redirects.test.ts](apps/docs/lib/geistdocs/redirects.test.ts)
- [apps/docs/lib/geistdocs/redirects.ts](apps/docs/lib/geistdocs/redirects.ts)
- [apps/docs/lib/geistdocs/sitemap.test.ts](apps/docs/lib/geistdocs/sitemap.test.ts)
- [apps/docs/lib/geistdocs/sitemap.ts](apps/docs/lib/geistdocs/sitemap.ts)
- [apps/docs/lib/templates/og-image.tsx](apps/docs/lib/templates/og-image.tsx)
- [apps/docs/public/eve-nights-og.png](apps/docs/public/eve-nights-og.png)
- [apps/docs/scripts/validate-memory-registry.ts](apps/docs/scripts/validate-memory-registry.ts)
- [apps/docs/vitest.config.ts](apps/docs/vitest.config.ts)
- [docs/concepts/default-harness.md](docs/concepts/default-harness.md)
- [docs/meta.json](docs/meta.json)
- [docs/responsible-use.md](docs/responsible-use.md)
- [scripts/check-docs.mjs](scripts/check-docs.mjs)

</details>



The `apps/docs` directory hosts the official documentation website for the Eve framework. It is a Next.js 15 (App Router) application built with a focus on performance, internationalization, and AI optimization. The site features a modular, component-driven architecture powered by the `GeistDocs` component system and the Markdown engine `Fumadocs`, serving rich technical content including guides, API references, integrations, templates, and AI-powered interaction.

---

## System Architecture Overview

The docs site uses Next.js with a customized enhanced framework named `GeistDocs`, which provides a consistent design language, layout components, and tooling optimized for documentation needs. Internationalization (i18n) is implemented through a `[lang]` dynamic route segment, enabling localized content under different language prefixes [apps/docs/app/[lang]/layout.tsx:1-53]().

Central configuration and content source setup is handled with the `geistdocsSource` abstraction, which integrates `Fumadocs` for MDX rendering and handles site routing, frontmatter schemas, and page metadata [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:13-65]().

### Natural Language to Code Mapping

This diagram highlights how key user-facing documentation features relate to code files and configuration entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Documentation Home & Concepts"]
        B["Technical Guides & API Reference"]
        C["Integrations Gallery"]
        D["Templates Gallery"]
        E["AI-Powered Search & Chat"]
        F["Sitemap, Robots & Redirects"]
    end

    subgraph "Code Entity Space"
        A1["apps/docs/app/[lang]/(home)/page.tsx"]
        B1["apps/docs/app/[lang]/docs/[[...slug]]/page.tsx"]
        C1["apps/docs/lib/integrations/data.ts"]
        D1["apps/docs/lib/templates/manifest.ts"]
        E1["apps/docs/geistdocs.tsx"]
        F1["apps/docs/app/sitemap.ts"]
        F2["apps/docs/lib/geistdocs/redirects.ts"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1
    F --- F1
    F --- F2
```

Sources:  
[apps/docs/app/[lang]/(home)/page.tsx:1-8](),  
[apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](),  
[apps/docs/lib/integrations/data.ts](),  
[apps/docs/lib/templates/manifest.ts](),  
[apps/docs/geistdocs.tsx:1-84](),  
[apps/docs/app/sitemap.ts:1-56](),  
[apps/docs/lib/geistdocs/redirects.ts:1-154]()

---

## Key Components & Configuration

The site is configured primarily via the `apps/docs/geistdocs.tsx` file, which defines the framework identity, navigation links, LLM instructions, AI assistant prompt, and critical integration points like the AI-powered helper agent endpoint [apps/docs/geistdocs.tsx:8-84]().

GeistDocs provides the UI components, such as navigation bars, footers, and mobile-specific controls, while styles are managed with global CSS found in `apps/docs/app/styles/geistdocs.css` to ensure consistent theming and responsive design across devices.

| Feature                | Implementation Details                                   |
|------------------------|----------------------------------------------------------|
| **Framework**          | Next.js 15 App Router with React Server Components      |
| **Content Engine**     | `Fumadocs` via `geistdocsSource` abstraction            |
| **Styling / UI**       | `@vercel/geistdocs` shared components and CSS           |
| **Routing**            | `[lang]` dynamic param for i18n, supporting localized docs |
| **AI-Powered Search** | Enabled by `eveAgent` at `https://help-ash.vercel.sh` with prompt instructions |
| **Redirects / SEO**    | Managed by `apps/docs/lib/geistdocs/redirects.ts` and sitemap generation |

---

## Site Structure & Routing

The docs site uses Next.js dynamic routing that organizes content under language-specific prefixes (`/[lang]`), allowing multiple locales. The `[lang]` segment wraps all pages and layout components [apps/docs/app/[lang]/layout.tsx:33-53](). 

Content pages are generated from Markdown (`.md`, `.mdx`) files using `createDocsPage` from `@vercel/geistdocs/pages/docs`, which handles content hydration, metadata (titles, OpenGraph, Twitter cards), and MDX component injection [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66]().

Redirect logic is extensively configured to maintain backward compatibility, preserve markdown extension negotiation, and route legacy or alias paths to canonical destinations [apps/docs/lib/geistdocs/redirects.ts:3-154](). Sitemap generation aggregates all pages and integrations for search engine indexing [apps/docs/app/sitemap.ts:1-56]().

For full details on routing, localized page routing, changelog and agent routes, and other integrations with Fumadocs or GeistDocs source configs, see the child page **[Docs Site Structure & Routing](#7.1)**.

---

## Integrations Gallery

The integrations gallery consumes data from the canonical `@eve/catalog` package, ensuring integration definitions are authoritative and build-time validated. These are presented with rich UI overlays and connection setup workflows powered by code generation helpers for configuring integration connections [apps/docs/next.config.ts:20-30](), [apps/docs/lib/integrations/data.ts]().

The gallery includes discovery and details pages with tabs for documentation, setup steps, and interaction testing. Validation scripts are included in the repo to keep registry JSON schemas in sync.

For an in-depth look at integration authoring, gallery mechanics, and connection overlay UI, see **[Integrations Gallery & Catalog](#7.2)**.

---

## Templates Gallery & Registry Assets

Complementing integrations, the templates gallery showcases starter project templates located under `apps/templates`. A manifest and pipeline compose and synchronize these templates for feature completeness and up-to-date detail pages [apps/docs/lib/templates/manifest.ts](), [apps/docs/app/[lang]/templates/[slug]/page.tsx]().

Templates detail pages include automated OpenGraph social card generation and integration with the AI-powered registry channel components hosted under `apps/docs/registry`.

See **[Templates Gallery & Registry Assets](#7.3)** for a detailed discussion on template pipeline processes, manifest handling, and registry channel component usage.

---

## AI-Powered Search & Chat

The documentation site is uniquely optimized for AI consumption and interaction. The `apps/docs/geistdocs.tsx` defines an in-site AI assistant prompt and instructions, guiding LLMs on how to use task-oriented documentation indexes (e.g., `/llms.txt`) and how to query individual MDX content for focused context [apps/docs/geistdocs.tsx:63-78]().

This AI assistant is accessible through the `eveAgent` endpoint and integrated into the search UI, providing semantic search capabilities enhanced with domain knowledge specific to Eve agents and their constructs.

The AI interaction capability is a core part of the site's mission to assist developers efficiently in building lasting AI agents.

---

## Summary Diagram of Request Flow

```mermaid
sequenceDiagram
    participant User as "User or AI LLM"
    participant Proxy as "Site Proxy (proxy.ts)"
    participant Router as "Next.js Router ([lang])"
    participant Source as "geistdocsSource / Fumadocs"
    participant Renderer as "MDX Content Renderer"

    User->>Proxy: Request /docs/getting-started
    Proxy->>Router: Rewrite to /[lang]/docs/getting-started
    Router->>Source: Query page data by slug
    Source->>Renderer: Load Markdown + Frontmatter
    Renderer-->>Source: Rendered HTML + Metadata
    Source-->>Router: Page result and metadata
    Router-->>User: Serve static HTML with GeistDocs components
```

Sources: [apps/docs/proxy.ts](), [apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](), [apps/docs/lib/geistdocs/config.tsx]()

---

## Child Pages for Further Detail

- **[Docs Site Structure & Routing](#7.1)**  
  Covers the full internationalized routing scheme, canonical slugs, changelog and agent routes, OpenGraph image generation, sitemap and robots.txt, and integration with the Fumadocs and GeistDocs content source.

- **[Integrations Gallery & Catalog](#7.2)**  
  Details the @eve/catalog integration data, registry validation tooling, gallery UI, connection setup flows, and interactive tabs for integrations.

- **[Templates Gallery & Registry Assets](#7.3)**  
  Explains the starter template repository, manifest and sync pipeline, template detail pages with social cards, and registry-enabled web chat channel components.

---

This page serves as a high-level introduction to the architecture and components of the Eve documentation site. For deep technical details, please refer to the linked child pages above.

---

Sources:  
[apps/docs/geistdocs.tsx:1-84](),  
[apps/docs/app/[lang]/layout.tsx:1-53](),  
[apps/docs/app/[lang]/docs/[[...slug]]/page.tsx:15-66](),  
[apps/docs/lib/geistdocs/redirects.ts:1-154](),  
[apps/docs/app/sitemap.ts:1-56]()

---

