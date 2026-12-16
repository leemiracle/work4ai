<!-- source: DeepWiki mcp.deepwiki.com · repo onlook-dev/onlook · page 7 Documentation Site · fetched 2026-11-19 -->

# Documentation Site

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [README.md](README.md)
- [docs/content/docs/self-hosting/admin-dashboard.mdx](docs/content/docs/self-hosting/admin-dashboard.mdx)
- [docs/content/docs/self-hosting/index.mdx](docs/content/docs/self-hosting/index.mdx)
- [docs/content/docs/self-hosting/meta.json](docs/content/docs/self-hosting/meta.json)
- [packages/ui/src/components/command.tsx](packages/ui/src/components/command.tsx)
- [packages/ui/src/components/form.tsx](packages/ui/src/components/form.tsx)
- [packages/ui/src/components/sidebar.tsx](packages/ui/src/components/sidebar.tsx)

</details>



The Documentation Site is a separate Next.js application built on the Fumadocs framework that provides user-facing documentation for Onlook. It processes MDX (Markdown with JSX) files to generate static documentation pages with features like automatic table of contents, syntax highlighting, and SEO optimization.

For information about the main web client application, see [Web Client Application](#3). For deployment options including the documentation site, see [Deployment & Self-Hosting](#8).

## Overview

The documentation site is located in the `docs/` workspace and operates as a standalone Next.js application. It uses Fumadocs to transform MDX content into styled documentation pages with navigation, search, and other documentation-specific features.

```mermaid
graph TB
    subgraph "Build Pipeline"
        MDX["MDX Content Files<br/>content/docs/**/*.mdx"]
        FUMADOCS["fumadocs-mdx<br/>Preprocessor"]
        SOURCE[".source/index.ts<br/>Generated Source"]
        NEXTBUILD["next build<br/>Static Generation"]
    end
    
    subgraph "Runtime Components"
        PAGE["[[...slug]]/page.tsx<br/>Dynamic Route"]
        DOCSPAGE["DocsPage Component<br/>fumadocs-ui"]
        DOCSBODY["DocsBody Component<br/>fumadocs-ui"]
        MDX_COMP["MDX Components<br/>Custom Renderers"]
    end
    
    subgraph "Output"
        STATIC["Static HTML Pages<br/>.next/"]
        SITEMAP["sitemap.xml<br/>SEO Metadata"]
        OG["OG Images<br/>/docs-og/*/image.png"]
    end
    
    MDX --> FUMADOCS
    FUMADOCS --> SOURCE
    SOURCE --> NEXTBUILD
    SOURCE --> PAGE
    PAGE --> DOCSPAGE
    DOCSPAGE --> DOCSBODY
    DOCSBODY --> MDX_COMP
    NEXTBUILD --> STATIC
    NEXTBUILD --> SITEMAP
    NEXTBUILD --> OG
```

**Sources:** [docs/package.json:1-38](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

## Package Configuration

The documentation site is configured as a standalone Next.js workspace with Fumadocs-specific dependencies:

| Dependency | Version | Purpose |
|------------|---------|---------|
| `fumadocs-core` | 16.0.2 | Core documentation utilities |
| `fumadocs-mdx` | 13.0.0 | MDX processing and transformation |
| `fumadocs-ui` | 16.0.2 | UI components for documentation |
| `next` | 16.0.7 | Next.js framework |
| `next-sitemap` | 4.2.3 | Sitemap generation |
| `@onlook/ui` | * | Shared UI components |

**Key Scripts:**

- `dev`: Starts development server with `next dev --turbo`
- `build`: Builds production site with `next build`
- `postinstall`: Runs `fumadocs-mdx` to process MDX files
- `postbuild`: Runs `next-sitemap` to generate sitemaps

**Sources:** [docs/package.json:1-38]()

## Content Structure

Documentation content is organized in MDX files within the `content/docs/` directory. The sitemap reveals the following structure:

```mermaid
graph TB
    ROOT["docs.onlook.dev<br/>Root Index"]
    
    GETTING["getting-started/<br/>User Onboarding"]
    FIRST["first-project"]
    UI["ui-overview"]
    FEATURES["core-features"]
    
    DEVS["developers/<br/>Development Guides"]
    ARCH["architecture"]
    LOCAL["running-locally"]
    TROUBLE["troubleshooting"]
    APPEND["appendix"]
    
    HOSTING["self-hosting/<br/>Deployment Guides"]
    DOCKER["docker-compose"]
    SINGLE["single-machine"]
    CLOUD["cloud-deployment"]
    ADMIN["admin-dashboard"]
    OAUTH["oauth-setup"]
    EXTERNAL["external-services"]
    
    TUTORIALS["tutorials/<br/>How-To Guides"]
    FIGMA["figma-to-onlook"]
    IMPORT["importing-templates"]
    
    MIGRATIONS["migrations/<br/>Migration Guides"]
    ELECTRON["electron-to-web-migration"]
    
    FAQ["faq<br/>Frequently Asked Questions"]
    ENTERPRISE["enterprise<br/>Enterprise Features"]
    
    ROOT --> GETTING
    ROOT --> DEVS
    ROOT --> HOSTING
    ROOT --> TUTORIALS
    ROOT --> MIGRATIONS
    ROOT --> FAQ
    ROOT --> ENTERPRISE
    
    GETTING --> FIRST
    GETTING --> UI
    GETTING --> FEATURES
    
    DEVS --> ARCH
    DEVS --> LOCAL
    DEVS --> TROUBLE
    DEVS --> APPEND
    
    HOSTING --> DOCKER
    HOSTING --> SINGLE
    HOSTING --> CLOUD
    HOSTING --> ADMIN
    HOSTING --> OAUTH
    HOSTING --> EXTERNAL
    
    TUTORIALS --> FIGMA
    TUTORIALS --> IMPORT
    
    MIGRATIONS --> ELECTRON
```

**Sources:** [docs/public/sitemap-0.xml:1-25]()

## MDX Processing Pipeline

Fumadocs processes MDX files through a multi-stage pipeline that converts markdown content into React components:

```mermaid
sequenceDiagram
    participant User
    participant Build as "bun install"
    participant Fumadocs as "fumadocs-mdx"
    participant Source as ".source/index.ts"
    participant Next as "next build"
    participant Output as "Static Files"
    
    User->>Build: Install dependencies
    Build->>Fumadocs: Run postinstall hook
    Fumadocs->>Fumadocs: Scan content/docs/**/*.mdx
    Fumadocs->>Fumadocs: Parse frontmatter (title, description)
    Fumadocs->>Fumadocs: Process MDX to React components
    Fumadocs->>Fumadocs: Generate table of contents
    Fumadocs->>Source: Write generated source code
    User->>Next: Build for production
    Next->>Source: Import page data
    Next->>Next: generateStaticParams()
    Next->>Next: Render each page
    Next->>Output: Generate HTML + metadata
    Output->>Output: Create OG images
    Output->>Output: Generate sitemap
```

The `postinstall` script in [docs/package.json:10]() ensures that `fumadocs-mdx` runs automatically after dependency installation, generating the source code needed for the build process.

**Sources:** [docs/package.json:6-14](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

## Page Rendering

The documentation site uses a catch-all dynamic route to render all documentation pages:

```mermaid
graph TB
    REQUEST["Request: /getting-started/first-project"]
    SLUG["params.slug = ['getting-started', 'first-project']"]
    SOURCE["source.getPage(slug)<br/>Fetch from .source"]
    PAGE_DATA["Page Data Object<br/>{data: {title, description, body, toc}}"]
    NOTFOUND["notFound()<br/>404 Page"]
    MDXCONTENT["MDX Component<br/>page.data.body"]
    COMPONENTS["getMDXComponents()<br/>Custom Renderers"]
    DOCSPAGE["DocsPage<br/>Layout + TOC"]
    DOCSBODY["DocsBody<br/>Content Container"]
    EDITGH["EditGitHub Button<br/>Link to Source"]
    RESPONSE["Rendered HTML Response"]
    
    REQUEST --> SLUG
    SLUG --> SOURCE
    SOURCE -->|Found| PAGE_DATA
    SOURCE -->|Not Found| NOTFOUND
    PAGE_DATA --> MDXCONTENT
    MDXCONTENT --> COMPONENTS
    COMPONENTS --> DOCSPAGE
    DOCSPAGE --> DOCSBODY
    DOCSPAGE --> EDITGH
    DOCSBODY --> RESPONSE
```

The `Page` component at [docs/src/app/[[...slug]]/page.tsx:11-35]() handles the rendering flow:

1. **Route Resolution**: Receives `params.slug` array from Next.js dynamic route
2. **Content Fetching**: Calls `source.getPage(params.slug)` to retrieve MDX data
3. **404 Handling**: Returns `notFound()` if page doesn't exist
4. **Component Rendering**: Passes `MDXContent` with custom components to `DocsBody`
5. **TOC Integration**: Provides `page.data.toc` to `DocsPage` for sidebar navigation

**Sources:** [docs/src/app/[[...slug]]/page.tsx:11-35]()

## Static Generation

The site uses Next.js static site generation (SSG) to pre-render all documentation pages at build time:

```typescript
// Generate static params for all documentation pages
export async function generateStaticParams() {
    return source.generateParams();
}
```

This function at [docs/src/app/[[...slug]]/page.tsx:37-39]() tells Next.js to generate static HTML for every page in the documentation. The `source.generateParams()` method returns all valid slug combinations from the processed MDX files.

**Static Asset Types Generated:**

| Asset Type | Location | Purpose |
|------------|----------|---------|
| HTML Pages | `.next/server/app/` | Pre-rendered page content |
| OG Images | `/docs-og/[...slug]/image.png` | Social media previews |
| Sitemap | `/sitemap.xml` | SEO and discoverability |
| JSON Metadata | `.next/` | Build manifest and routing data |

**Sources:** [docs/src/app/[[...slug]]/page.tsx:37-39](), [docs/src/app/[[...slug]]/page.tsx:41-62]()

## Metadata Generation

The site generates comprehensive metadata for each page, including OpenGraph images:

```mermaid
graph LR
    PARAMS["params.slug"]
    PAGE["source.getPage()"]
    TITLE["page.data.title"]
    DESC["page.data.description"]
    OG_PATH["Compute OG Image Path"]
    OG_URL["/docs-og/[...slug]/image.png"]
    METADATA["Return Metadata Object<br/>{title, description, openGraph, twitter}"]
    
    PARAMS --> PAGE
    PAGE --> TITLE
    PAGE --> DESC
    PAGE --> OG_PATH
    OG_PATH --> OG_URL
    TITLE --> METADATA
    DESC --> METADATA
    OG_URL --> METADATA
```

The `generateMetadata` function at [docs/src/app/[[...slug]]/page.tsx:41-62]() constructs the OG image URL by joining the slug array: `/docs-og/getting-started/first-project/image.png`.

**Sources:** [docs/src/app/[[...slug]]/page.tsx:41-62]()

## TypeScript Configuration

The documentation site uses TypeScript with Next.js-specific path mapping:

```json
{
  "paths": {
    "@/.source": ["./.source/index.ts"],
    "@/*": ["./src/*"]
  }
}
```

This configuration at [docs/tsconfig.json:22-28]() enables:
- `@/.source` - Import the generated Fumadocs source code
- `@/*` - Import components and utilities from `src/`

**Sources:** [docs/tsconfig.json:1-46]()

## SEO and Sitemap

The site uses `next-sitemap` to generate XML sitemaps for search engines:

**Configuration** ([docs/next-sitemap.config.js:1-6]()):
```javascript
{
  siteUrl: 'https://docs.onlook.dev',
  generateRobotsTxt: false,  // Handled by route handler
  generateIndexSitemap: true
}
```

The `postbuild` script at [docs/package.json:11]() automatically runs sitemap generation after each build, creating entries for all documentation pages with:
- `loc`: Full page URL
- `lastmod`: Last modification timestamp
- `changefreq`: Update frequency hint (daily)
- `priority`: Page importance (0.7)

**Sources:** [docs/next-sitemap.config.js:1-6](), [docs/public/sitemap-0.xml:1-25]()

## Custom Components

The site uses custom MDX components through `getMDXComponents()`:

```mermaid
graph TB
    MDX["MDX Content<br/># Title<br/>[Link](./other.mdx)"]
    GET_COMP["getMDXComponents({<br/>a: createRelativeLink()<br/>})"]
    RELATIVE["createRelativeLink()<br/>fumadocs-ui/mdx"]
    SOURCE["source Object<br/>Page Metadata"]
    RENDER["Rendered Components<br/><a> with correct href"]
    
    MDX --> GET_COMP
    GET_COMP --> RELATIVE
    RELATIVE --> SOURCE
    SOURCE --> RELATIVE
    RELATIVE --> RENDER
```

The `createRelativeLink(source, page)` utility at [docs/src/app/[[...slug]]/page.tsx:28]() ensures that relative links in MDX files (e.g., `[Next Page](./other-page.mdx)`) resolve correctly to the final URL structure.

**Sources:** [docs/src/app/[[...slug]]/page.tsx:25-30]()

## Build and Deployment

The documentation site follows a standard Next.js build process:

```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as Git Repository
    participant CI as CI/CD Pipeline
    participant Build as Build Process
    participant CDN as CDN/Hosting
    
    Dev->>Git: Push MDX content changes
    Git->>CI: Trigger build
    CI->>Build: bun install
    Build->>Build: fumadocs-mdx (postinstall)
    Build->>Build: next build
    Build->>Build: next-sitemap (postbuild)
    Build->>CDN: Deploy static files
    CDN->>CDN: Invalidate cache
```

**Build Steps:**
1. **Install**: `bun install` installs dependencies and triggers `fumadocs-mdx`
2. **Build**: `next build` generates static pages
3. **Sitemap**: `next-sitemap` creates XML sitemaps
4. **Deploy**: Static files deployed to hosting platform

**Sources:** [docs/package.json:6-11]()

## Directory Structure

```
docs/
├── content/
│   └── docs/           # MDX documentation files
│       ├── getting-started/
│       ├── developers/
│       ├── self-hosting/
│       ├── tutorials/
│       └── migrations/
├── src/
│   ├── app/
│   │   └── [[...slug]]/
│   │       └── page.tsx   # Dynamic page renderer
│   └── lib/
│       └── source.ts      # Fumadocs source configuration
├── public/
│   └── sitemap-0.xml     # Generated sitemap
├── .source/              # Generated by fumadocs-mdx
│   └── index.ts          # Page metadata and components
├── package.json          # Dependencies and scripts
├── tsconfig.json         # TypeScript configuration
└── next-sitemap.config.js # Sitemap configuration
```

**Sources:** [docs/package.json:1-38](), [docs/tsconfig.json:1-46](), [docs/src/app/[[...slug]]/page.tsx:1-63]()

---

