<!-- source: DeepWiki mcp.deepwiki.com · repo janhq/jan · page 15 Documentation Sites · fetched 2026-11-19 -->

# Documentation Sites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/bun.lock](docs/bun.lock)
- [docs/public/assets/images/general/menlo.svg](docs/public/assets/images/general/menlo.svg)
- [docs/public/assets/images/general/og-image-docs.png](docs/public/assets/images/general/og-image-docs.png)
- [docs/public/assets/images/general/og-image.png](docs/public/assets/images/general/og-image.png)
- [docs/src/assets/landing/app-jan.png](docs/src/assets/landing/app-jan.png)
- [docs/src/components/DocSearch/searchIndex.ts](docs/src/components/DocSearch/searchIndex.ts)
- [docs/src/components/FavoriteModels.tsx](docs/src/components/FavoriteModels.tsx)
- [docs/src/components/FooterMenu/index.tsx](docs/src/components/FooterMenu/index.tsx)
- [docs/src/components/Home/index.tsx](docs/src/components/Home/index.tsx)
- [docs/src/components/Navbar.tsx](docs/src/components/Navbar.tsx)
- [docs/src/pages/_meta.json](docs/src/pages/_meta.json)
- [docs/src/pages/changelog/2025-08-28-image-support.mdx](docs/src/pages/changelog/2025-08-28-image-support.mdx)
- [docs/src/pages/docs/_meta.json](docs/src/pages/docs/_meta.json)
- [docs/src/pages/docs/index.mdx](docs/src/pages/docs/index.mdx)
- [docs/src/pages/index.mdx](docs/src/pages/index.mdx)
- [docs/src/pages/privacy.mdx](docs/src/pages/privacy.mdx)
- [docs/theme.config.tsx](docs/theme.config.tsx)

</details>



This page provides an overview of Jan's documentation infrastructure, including the Nextra-based documentation site, blog/changelog content, and agent documentation. The documentation site serves as the primary source of information for users and developers, offering guides, API references, blog posts, and technical documentation.

For detailed information about the documentation build process, Nextra configuration, and deployment procedures, see [Documentation Build System](#15.1). For details on content areas such as desktop guides, integrations, and agent specifications, see [Documentation Content](#15.2).

## Documentation Framework Architecture

Jan's documentation is built using **Nextra**, a documentation framework built on top of Next.js that provides static site generation, MDX support, and a purpose-built documentation theme.

### System to Code Entity Mapping

The following diagram bridges the documentation concepts to specific code entities within the `docs/` workspace.

```mermaid
graph TB
    subgraph "Natural Language Space"
        Landing["Landing Page"]
        Search["Documentation Search"]
        Navigation["Site Navigation"]
        Analytics["User Tracking"]
    end

    subgraph "Code Entity Space"
        HomeComp["docs/src/components/Home/index.tsx"]
        DocSearchIndex["docs/src/components/DocSearch/searchIndex.ts"]
        NavbarComp["docs/src/components/Navbar.tsx"]
        FooterComp["docs/src/components/FooterMenu/index.tsx"]
        ThemeConfig["docs/theme.config.tsx"]
    end

    Landing --- HomeComp
    Search --- DocSearchIndex
    Navigation --- NavbarComp
    Navigation --- FooterComp
    Analytics --- ThemeConfig
```
**Sources:** [docs/src/components/Home/index.tsx:19](), [docs/src/components/Navbar.tsx:20](), [docs/src/components/FooterMenu/index.tsx:17](), [docs/theme.config.tsx:25]()

### Framework Stack

Jan's documentation site is a standalone Next.js application within the monorepo.

```mermaid
graph TB
    subgraph "Documentation Sources"
        MDXFiles["MDX Files<br/>.mdx content"]
        BlogPosts["Blog Posts<br/>Plop Templates"]
        APISpecs["API Specifications<br/>OpenAPI Docs"]
    end

    subgraph "Core Framework"
        Nextra["nextra<br/>Documentation Framework"]
        NextJS["Next.js<br/>Static Site Generator"]
        NextraTheme["nextra-theme-docs<br/>Documentation Theme"]
    end

    subgraph "Content Processing"
        MDXCompiler["@code-hike/mdx<br/>Code Highlighting"]
        MermaidPlugin["@theguild/remark-mermaid<br/>Diagram Rendering"]
    end

    subgraph "Enhancement Layers"
        Analytics["Analytics Tools<br/>posthog-js"]
        SEO["next-seo & next-sitemap<br/>SEO Optimization"]
    end

    subgraph "Output"
        StaticSite["Static Site<br/>HTML/CSS/JS"]
        Sitemap["sitemap.xml<br/>SEO Index"]
    end

    MDXFiles --> Nextra
    BlogPosts --> Nextra
    APISpecs --> Nextra

    Nextra --> NextJS
    NextraTheme --> NextJS

    NextJS --> MDXCompiler
    NextJS --> MermaidPlugin

    NextJS --> Analytics
    NextJS --> SEO

    NextJS --> StaticSite
    SEO --> Sitemap
```

**Sources:** [docs/bun.lock:1-46](), [docs/theme.config.tsx:25]()

## Child Pages Overview

- **[Documentation Build System](#15.1)**: Explains how the documentation is built and deployed, including Nextra/Next.js configuration, theme settings, search index generation, redirects, sitemaps, and the `jan-docs` workflow.
- **[Documentation Content](#15.2)**: Maps the documentation content areas, including desktop install and troubleshooting guides, third-party integrations, agent documentation (quickstart, protocol, permissions, skills, memory), research posts, and blog articles.

Sources: [docs/src/pages/docs/_meta.json:1-18](), [docs/src/pages/_meta.json:1-74]()

---

