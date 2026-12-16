<!-- source: DeepWiki mcp.deepwiki.com · repo QwenLM/qwen-code-docs · page 1 Overview · fetched 2026-11-18 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [translator/nextra-template/next.config.mjs](translator/nextra-template/next.config.mjs)
- [website/.gitignore](website/.gitignore)
- [website/app/[lang]/[[...mdxPath]]/index.css](website/app/[lang]/[[...mdxPath]]/index.css)
- [website/app/[lang]/[[...mdxPath]]/page.jsx](website/app/[lang]/[[...mdxPath]]/page.jsx)
- [website/app/[lang]/layout.tsx](website/app/[lang]/layout.tsx)
- [website/next.config.mjs](website/next.config.mjs)
- [website/package-lock.json](website/package-lock.json)
- [website/package.json](website/package.json)

</details>



## Purpose and Scope

This document provides an overview of the **Qwen Code Documentation Website** repository, a Next.js-based static documentation site that documents the Qwen Code CLI tool and its associated packages. The website supports six languages (English, Chinese, German, French, Russian, Japanese) and is deployed to GitHub Pages.

This page covers the high-level architecture, technology stack, and core components of the documentation website itself. For detailed information about specific subsystems:
- For architecture details, see [Architecture Overview](#2)
- For styling and theming, see [Styling and Theming System](#3)
- For multi-language implementation, see [Multi-Language Content System](#4)
- For React components, see [Component Library](#5)
- For build and deployment details, see [Build and Deployment](#6)

## Technology Stack

The documentation website is built using the following core technologies:

| Technology | Version | Purpose |
|------------|---------|---------|
| Next.js | ^14.0.0 | React framework with App Router and static site generation |
| Nextra | ^4.3.0 | Documentation theme and MDX processing |
| React | ^18.0.0 | UI library |
| Tailwind CSS | ^4.1.10 | Utility-first CSS framework |
| TypeScript | ^5.0.0 | Type-safe JavaScript |
| Pagefind | ^1.4.0 | Client-side search indexing |

**Sources:** [website/package.json:1-67]()

## Project Structure

```mermaid
graph TB
    subgraph "Repository Root"
        Website["website/<br/>Main Next.js application"]
        Translator["translator/<br/>Translation tooling"]
        GHWorkflows[".github/workflows/<br/>CI/CD pipelines"]
    end
    
    subgraph "website/ Directory"
        App["app/<br/>Next.js App Router"]
        Content["content/<br/>MDX documentation files"]
        Src["src/<br/>React components"]
        Public["public/<br/>Static assets"]
        Config["Configuration files<br/>(next.config.mjs, package.json)"]
    end
    
    subgraph "app/ Structure"
        LangRoute["[lang]/<br/>Language routing"]
        MdxRoute["[[...mdxPath]]/<br/>Dynamic MDX pages"]
        RootLayout["layout.tsx<br/>Root layout"]
    end
    
    subgraph "content/ Structure"
        En["en/<br/>English docs"]
        Zh["zh/<br/>Chinese docs"]
        De["de/<br/>German docs"]
        Fr["fr/<br/>French docs"]
        Ru["ru/<br/>Russian docs"]
        Ja["ja/<br/>Japanese docs"]
    end
    
    Website --> App
    Website --> Content
    Website --> Src
    Website --> Public
    Website --> Config
    
    App --> LangRoute
    LangRoute --> MdxRoute
    LangRoute --> RootLayout
    
    Content --> En
    Content --> Zh
    Content --> De
    Content --> Fr
    Content --> Ru
    Content --> Ja
```

**Directory Structure Mapping**

The website follows a standard Next.js App Router structure with Nextra integration:

- `website/app/[lang]/layout.tsx` - Language-specific layout wrapper implementing the `LanguageLayout` component
- `website/app/[lang]/[[...mdxPath]]/page.jsx` - Catch-all route handler for MDX documentation pages
- `website/content/{lang}/` - Six language directories containing MDX documentation files
- `website/src/components/` - Shared React components including navigation and UI elements
- `website/next.config.mjs` - Next.js configuration with Nextra integration

**Sources:** [website/app/[lang]/layout.tsx:1-90](), [website/app/[lang]/[[...mdxPath]]/page.jsx:1-40](), [website/next.config.mjs:1-32]()

## Core Architecture

### Request Flow and Page Generation

```mermaid
graph LR
    subgraph "User Request"
        URL["URL: /[lang]/[[...mdxPath]]"]
    end
    
    subgraph "Next.js App Router"
        LangParam["Extract lang parameter<br/>(en, zh, de, fr, ru, ja)"]
        MdxParam["Extract mdxPath parameter<br/>(e.g., ['cli', 'commands'])"]
    end
    
    subgraph "Layout Rendering<br/>website/app/[lang]/layout.tsx"
        LanguageLayout["LanguageLayout component<br/>Line 17"]
        GetPageMap["getPageMap() function<br/>Line 21<br/>Fetches navigation metadata"]
        NextraLayout["Nextra Layout component<br/>Line 64<br/>Provides theme and sidebar"]
    end
    
    subgraph "Page Rendering<br/>website/app/[lang]/[[...mdxPath]]/page.jsx"
        GenerateStaticParams["generateStaticParams()<br/>Line 5<br/>Pre-generates all routes"]
        ImportPage["importPage() function<br/>Line 29<br/>Loads MDX content"]
        MDXContent["MDXContent component<br/>Line 34<br/>Renders documentation"]
        Wrapper["Wrapper component<br/>Line 25<br/>Adds TOC and metadata"]
    end
    
    subgraph "Static Output"
        HTML["Static HTML files<br/>in out/ directory"]
    end
    
    URL --> LangParam
    URL --> MdxParam
    
    LangParam --> LanguageLayout
    LanguageLayout --> GetPageMap
    GetPageMap --> NextraLayout
    
    MdxParam --> GenerateStaticParams
    GenerateStaticParams --> ImportPage
    ImportPage --> MDXContent
    MDXContent --> Wrapper
    
    NextraLayout --> HTML
    Wrapper --> HTML
```

**Sources:** [website/app/[lang]/layout.tsx:17-87](), [website/app/[lang]/[[...mdxPath]]/page.jsx:5-37]()

### Multi-Language Support

The site implements internationalization through:

1. **Dynamic Route Parameters**: The `[lang]` directory in the App Router handles language routing
2. **Nextra Middleware**: Automatically processes language detection and routing
3. **Content Organization**: Separate MDX files for each language in `content/{lang}/` directories
4. **Configuration**: i18n settings in `next.config.mjs` define supported locales

```typescript
// next.config.mjs configuration
i18n: {
  locales: ["en", "zh", "de", "fr", "ru", "ja"],
  defaultLocale: "en",
}
```

The `LanguageLayout` component passes the current language to the Nextra `Layout` component, which handles rendering the appropriate navigation and content:

```typescript
// website/app/[lang]/layout.tsx:69-76
i18n={[
  { locale: "en", name: "English" },
  { locale: "zh", name: "中文" },
  { locale: "de", name: "Deutsch" },
  { locale: "fr", name: "Français" },
  { locale: "ru", name: "Русский" },
  { locale: "ja", name: "日本語" },
]}
```

**Sources:** [website/next.config.mjs:19-22](), [website/app/[lang]/layout.tsx:17-87]()

## Build and Deployment Pipeline

```mermaid
graph TD
    subgraph "Source Code"
        TSX["TypeScript/React<br/>*.tsx, *.ts files"]
        MDX["MDX Documentation<br/>content/{lang}/**/*.md"]
        Config["next.config.mjs"]
        PackageJson["package.json"]
    end
    
    subgraph "Build Process"
        NPMInstall["npm install<br/>Install dependencies"]
        NextBuild["npm run build<br/>Executes: next build"]
        StaticGen["Next.js Static Export<br/>output: 'export'<br/>Generates static HTML"]
        Pagefind["npm run postbuild<br/>pagefind --site out"]
    end
    
    subgraph "GitHub Actions<br/>.github/workflows/deploy-docs.yml"
        Checkout["actions/checkout@v4<br/>Line 17"]
        SetupNode["actions/setup-node@v3<br/>Node.js 18<br/>Line 20"]
        Deploy["peaceiris/actions-gh-pages@v3<br/>Line 34"]
    end
    
    subgraph "Output"
        OutDir["out/ directory<br/>Static HTML/CSS/JS"]
        PagefindIndex["out/_pagefind/<br/>Search index"]
        GHPages["GitHub Pages<br/>qwenlm.github.io/qwen-code-docs/"]
    end
    
    TSX --> NextBuild
    MDX --> NextBuild
    Config --> NextBuild
    PackageJson --> NPMInstall
    
    NPMInstall --> NextBuild
    NextBuild --> StaticGen
    StaticGen --> OutDir
    OutDir --> Pagefind
    Pagefind --> PagefindIndex
    
    Checkout --> SetupNode
    SetupNode --> NPMInstall
    PagefindIndex --> Deploy
    Deploy --> GHPages
```

**Build Scripts**

The build process is defined in `package.json`:

| Script | Command | Purpose |
|--------|---------|---------|
| `dev` | `next dev` | Local development server |
| `build` | `next build` | Build static site |
| `postbuild` | `pagefind --site out --output-path out/_pagefind` | Generate search index |

**Static Site Generation**

The configuration in `next.config.mjs` enables static export:

```javascript
// next.config.mjs:26-27
output: "export",
trailingSlash: true,
```

This instructs Next.js to pre-render all pages at build time, creating a fully static site suitable for GitHub Pages deployment.

**Asset Prefix Configuration**

For GitHub Pages deployment, the site uses a base path:

```javascript
// next.config.mjs:12-18
const isProduction = process.env.NODE_ENV === "production";
const assetPrefix = isProduction ? "/qwen-code-docs" : "";

export default withNextra({
  basePath: assetPrefix,
  assetPrefix: assetPrefix,
  // ...
});
```

**Sources:** [website/package.json:5-8](), [website/next.config.mjs:12-31](), [.github/workflows/deploy-docs.yml:1-38]()

## Key Configuration Files

| File | Purpose | Key Settings |
|------|---------|--------------|
| `next.config.mjs` | Next.js configuration | Nextra integration, i18n, static export, asset prefix |
| `package.json` | Dependencies and scripts | Next.js ^14.0.0, Nextra ^4.3.0, build scripts |
| `tsconfig.json` | TypeScript configuration | Compiler options for type checking |
| `.github/workflows/deploy-docs.yml` | CI/CD pipeline | Automated build and GitHub Pages deployment |

**Nextra Integration**

The `next.config.mjs` file wraps the Next.js configuration with Nextra:

```javascript
// next.config.mjs:3-10
const withNextra = nextra({
  latex: true,
  search: {
    codeblocks: false,
  },
  contentDirBasePath: "/",
  unstable_shouldAddLocaleToLinks: true,
});
```

This enables:
- LaTeX math rendering support
- Client-side search (enhanced by Pagefind)
- Content directory mapping
- Automatic locale link prefixing

**Sources:** [website/next.config.mjs:1-32](), [website/package.json:1-67](), [.github/workflows/deploy-docs.yml:1-38]()

## Deployment Target

The documentation website is deployed to **GitHub Pages** at:
```
https://qwenlm.github.io/qwen-code-docs/
```

The deployment process is fully automated through GitHub Actions:

1. Push to `main` branch triggers the workflow
2. GitHub Actions installs dependencies and builds the site
3. The `out/` directory is deployed to the `gh-pages` branch
4. GitHub Pages serves the static files

The workflow runs on every push to the `main` branch and uses Node.js 18 as specified in the workflow configuration.

**Sources:** [.github/workflows/deploy-docs.yml:3-6](), [.github/workflows/deploy-docs.yml:16-37]()

## Summary

The Qwen Code Documentation Website is a modern, statically-generated documentation site built with Next.js 14 and Nextra. It features:

- **Six-language support** with dedicated content directories and automatic routing
- **Static site generation** for fast loading and easy deployment
- **GitHub Pages deployment** with automated CI/CD
- **Client-side search** powered by Pagefind
- **Modern styling** using Tailwind CSS v4
- **TypeScript** for type safety throughout the codebase

The architecture leverages Next.js App Router for flexible routing, Nextra for documentation-specific features, and GitHub Actions for continuous deployment, creating a maintainable and scalable documentation platform.

---

