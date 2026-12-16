<!-- source: DeepWiki mcp.deepwiki.com · repo pionxzh/wakaru · page 7 Documentation Site and Website · fetched 2026-11-16 -->

# Documentation Site and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/docs-site.yml](.github/workflows/docs-site.yml)
- [.github/workflows/landing.yml](.github/workflows/landing.yml)
- [docs-site/app/(docs)/[[...slug]]/page.tsx](docs-site/app/(docs)/[[...slug]]/page.tsx)
- [docs-site/app/global.css](docs-site/app/global.css)
- [docs-site/app/layout.tsx](docs-site/app/layout.tsx)
- [docs-site/app/sitemap.ts](docs-site/app/sitemap.ts)
- [docs-site/content/docs/guides/coding-agents.mdx](docs-site/content/docs/guides/coding-agents.mdx)
- [docs-site/content/docs/guides/meta.json](docs-site/content/docs/guides/meta.json)
- [docs-site/content/docs/guides/obfuscated-code.mdx](docs-site/content/docs/guides/obfuscated-code.mdx)
- [docs-site/content/docs/guides/playground.mdx](docs-site/content/docs/guides/playground.mdx)
- [docs-site/content/docs/guides/read-an-unpacked-bundle.mdx](docs-site/content/docs/guides/read-an-unpacked-bundle.mdx)
- [docs-site/content/docs/guides/rewrite-levels.mdx](docs-site/content/docs/guides/rewrite-levels.mdx)
- [docs-site/content/docs/guides/source-maps.mdx](docs-site/content/docs/guides/source-maps.mdx)
- [docs-site/content/docs/guides/unminify-a-file.mdx](docs-site/content/docs/guides/unminify-a-file.mdx)
- [docs-site/content/docs/guides/unpack-a-bundle.mdx](docs-site/content/docs/guides/unpack-a-bundle.mdx)
- [docs-site/content/docs/guides/vue-sfc.mdx](docs-site/content/docs/guides/vue-sfc.mdx)
- [docs-site/content/docs/index.mdx](docs-site/content/docs/index.mdx)
- [docs-site/content/docs/project/faq.mdx](docs-site/content/docs/project/faq.mdx)
- [docs-site/content/docs/project/troubleshooting.mdx](docs-site/content/docs/project/troubleshooting.mdx)
- [docs-site/content/docs/what-is-wakaru.mdx](docs-site/content/docs/what-is-wakaru.mdx)
- [docs-site/lib/layout.shared.tsx](docs-site/lib/layout.shared.tsx)
- [docs-site/lib/public-path.test.ts](docs-site/lib/public-path.test.ts)
- [docs-site/lib/public-path.ts](docs-site/lib/public-path.ts)
- [docs-site/lib/shared.ts](docs-site/lib/shared.ts)
- [docs/docs-site.md](docs/docs-site.md)
- [playground/vercel.json](playground/vercel.json)
- [playground/vite.config.ts](playground/vite.config.ts)
- [website/public/icon.png](website/public/icon.png)
- [website/robots.txt](website/robots.txt)
- [website/sitemap.xml](website/sitemap.xml)
- [website/vercel.json](website/vercel.json)

</details>



## Purpose and Scope

This page outlines the architecture, structure, and deployment pipelines for Wakaru's user-facing documentation site (`docs-site/`) and marketing landing page (`website/`), alongside their relation to the engineering documentation stored under `docs/`. 

```mermaid
graph TD
    UserReq["User Request /docs"] --> VercelProxy["Proxy Routing website/vercel.json"]
    VercelProxy --> DocsApp["Next.js App docs-site/app/layout.tsx"]
    DocsApp --> RootProv["RootProvider docs-site/app/layout.tsx"]
    RootProv --> SearchApi["Search API /docs/api/search"]

    style UserReq fill:none
    style VercelProxy fill:none
    style DocsApp fill:none
    style RootProv fill:none
    style SearchApi fill:none
```

Sources: [website/vercel.json:1-11](), [docs-site/app/layout.tsx:1-44]()

## Site Architecture and Tech Stack

The documentation site is built with Next.js and Fumadocs, chosen for its client-side navigation features and clean layout [docs/docs-site.md:16-22]. Search functionality uses Orama, indexed entirely at build time without external dependencies [docs/docs-site.md:16-22]. Because the site is proxied under `/docs` via the marketing website project, `next.config.mjs` configures `basePath: '/docs'`, requiring careful handling of search API routes, markdown negotiation rewrites, and canonical URLs [docs/docs-site.md:27-50].

```mermaid
graph TD
    MDXContent["MDX Files docs-site/content/docs/"] --> SourceLoader["Source Indexer docs-site/lib/source.ts"]
    SourceLoader --> PageRenderer["Page Component docs-site/app/(docs)/[[...slug]]/page.tsx"]
    PageRenderer --> StaticGen["Static Generation generateStaticParams"]

    style MDXContent fill:none
    style SourceLoader fill:none
    style PageRenderer fill:none
    style StaticGen fill:none
```

Sources: [docs/docs-site.md:16-50](), [docs-site/app/(docs)/[[...slug]]/page.tsx:1-66]()

## Content Boundaries and Audience Split

Wakaru strictly separates user-facing documentation from engineering internals:
- **`docs-site/`**: User guides, CLI reference, troubleshooting, and playground manuals [docs/docs-site.md:8-15].
- **`docs/`**: Engineering notes, internal system architecture, and design specifications [docs/docs-site.md:8-15].

For an inventory of guides and reference manuals, see [Guides and Reference Content](#7.1).
For contribution workflows, review policies, and proposals, see [Contributing](#7.2).

Sources: [docs/docs-site.md:8-15]()

---

